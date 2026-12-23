"""Tests for declarative subscriptions, SQLite async queue, unified search, worker, and auditable curation."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from metax_knowledge.curation import (
    curate_online_entry,
    deprecate_offline_card,
    enqueue_from_version_scan,
    list_audits,
    rollback_online_audit,
)
from metax_knowledge.events import (
    claim_batch,
    emit_stage,
    enqueue_curation,
    finish_task,
    list_subscriptions,
    queue_status,
    retry_task,
    task_state,
    validate_subscription,
)
from metax_knowledge.loader import REPO_ROOT, KnowledgeError, load_yaml_file, validate_schema
from metax_knowledge.online import (
    _apply_result_budget,
    connect_online_db,
    get_entry,
    list_entries,
    make_entry_id,
    search_online,
    unified_search,
    upsert_entry,
)

import knowledge_worker


def _round_fixture(
    *,
    round_no: int = 1,
    workload: str = "server-count64",
    baseline_throughput: float = 100.0,
    candidate_settings: dict | None = None,
    candidate_throughput: float = 110.0,
    candidate_exact: bool | None = False,
    gate: dict | None = None,
    failure_class: str | None = None,
) -> dict:
    candidate_settings = candidate_settings or {"max_num_seqs": 24, "max_num_batched_tokens": 4096}
    gate_value = gate if gate is not None else {
        "schema_version": 1,
        "key": f"trial-{round_no}",
        "speedup": candidate_throughput / baseline_throughput,
        "exact": candidate_exact,
        "promotable": False,
        "verdict": "improved" if candidate_exact and candidate_throughput > baseline_throughput else "reject",
    }
    if failure_class:
        gate_value = {**gate_value, "failure_class": failure_class}
    evaluate = {
        "schema_version": 1,
        "key": f"trial-{round_no}",
        "settings": candidate_settings,
        "pid": 1,
        "elapsed": [0.9, 0.9, 0.9],
        "throughput": candidate_throughput,
        "exact": bool(candidate_exact),
        "sha256": "b" * 64,
    }
    baseline = {
        "schema_version": 1,
        "key": "base",
        "settings": {"max_num_seqs": 16, "max_num_batched_tokens": 8192},
        "pid": 1,
        "elapsed": [1.0, 1.0, 1.0],
        "throughput": baseline_throughput,
        "exact": True,
        "sha256": "a" * 64,
    }
    return {
        "round": round_no,
        "passed": True,
        "nodes": {
            "freeze": {"passed": True, "value": {"workload": workload, "baseline": baseline}},
            "evaluate": {"passed": True, "value": evaluate},
            "gate": {"passed": True, "value": gate_value},
        },
        "output": {"state": {"workload": workload}},
    }


class TestOnlineLoopAndCuration(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.home = self.tmp / "kh"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _emit_recipe(
        self,
        workdir: Path,
        *,
        run_id: str = "run-1",
        round_no: int = 1,
        stage_id: str = "round_report",
        instance: dict | None = None,
        context: dict | None = None,
        home: Path | None = None,
    ) -> dict:
        context = context or {
            "run_id": run_id,
            "environment": {"platform": "c500", "framework": "vllm"},
            "platform": "c500",
            "framework": "vllm",
        }
        instance = instance or {
            "round": round_no,
            "node": "report",
            "call_id": "",
            "attempt": 1,
        }
        return emit_stage(
            "recipe-tuning",
            stage_id,
            workdir,
            run_id=run_id,
            knowledge_root=REPO_ROOT,
            knowledge_home=home or self.home,
            extra_metadata={
                "round": round_no,
                "node": instance.get("node", "report"),
                "call_id": instance.get("call_id", ""),
                "attempt": instance.get("attempt", 1),
            },
            instance=instance,
            context=context,
        )

    def test_all_registered_subscriptions_match_schema(self) -> None:
        schema = json.loads((REPO_ROOT / "governance/schemas/subscription.schema.json").read_text(encoding="utf-8"))
        subs = list_subscriptions(REPO_ROOT)
        self.assertGreaterEqual(len(subs), 6)
        for p in sorted((REPO_ROOT / "governance/subscriptions").glob("*.yaml")):
            data = load_yaml_file(p)
            errs = validate_schema(data, schema)
            self.assertEqual(errs, [], f"{p.name} failed schema validation: {errs}")

    def test_probe1_event_identity_distinguishes_rounds_and_instances(self) -> None:
        r1 = self.tmp / "run1-round1"
        r2 = self.tmp / "run1-round2"
        r1.mkdir()
        r2.mkdir()
        result = {
            "passed": True,
            "workload": "server-count64",
            "environment": {"platform": "c500", "framework": "vllm"},
            "value": {"key": "trial-1", "throughput": 100.0},
        }
        (r1 / "result.json").write_text(json.dumps(result), encoding="utf-8")
        (r2 / "result.json").write_text(json.dumps(result), encoding="utf-8")
        e1 = self._emit_recipe(r1, run_id="same-run", stage_id="node_result", round_no=1)
        e2 = self._emit_recipe(r2, run_id="same-run", stage_id="node_result", round_no=2)
        self.assertEqual(e1["status"], "enqueued")
        self.assertEqual(e2["status"], "enqueued")
        self.assertNotEqual(e1["event_id"], e2["event_id"])
        # Re-emitting the exact same instance is a duplicate.
        dup = self._emit_recipe(r1, run_id="same-run", stage_id="node_result", round_no=1)
        self.assertEqual(dup["status"], "duplicate")
        self.assertEqual(dup["event_id"], e1["event_id"])
        # call_id and attempt are part of instance identity too.
        c1 = self._emit_recipe(
            r1, run_id="same-run", stage_id="node_result", round_no=1,
            instance={"round": 1, "node": "worker-01", "call_id": "01", "attempt": 1},
        )
        c2 = self._emit_recipe(
            r1, run_id="same-run", stage_id="node_result", round_no=1,
            instance={"round": 1, "node": "worker-02", "call_id": "02", "attempt": 1},
        )
        a2 = self._emit_recipe(
            r1, run_id="same-run", stage_id="node_result", round_no=1,
            instance={"round": 1, "node": "worker-01", "call_id": "01", "attempt": 2},
        )
        self.assertNotEqual(c1["event_id"], c2["event_id"])
        self.assertNotEqual(c1["event_id"], a2["event_id"])

    def test_emit_dedup_env_anomaly_and_third_flow_yaml(self) -> None:
        workdir = self.tmp / "run1"
        workdir.mkdir()
        (workdir / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=1)), encoding="utf-8"
        )
        r1 = self._emit_recipe(workdir, run_id="r1", round_no=1)
        self.assertEqual(r1["status"], "enqueued")
        r2 = self._emit_recipe(workdir, run_id="r1", round_no=1)
        self.assertEqual(r2["status"], "duplicate")
        self.assertEqual(r1["event_id"], r2["event_id"])

        env_dir = self.tmp / "run_env"
        env_dir.mkdir()
        (env_dir / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=2, failure_class="env_anomaly")),
            encoding="utf-8",
        )
        r_env = self._emit_recipe(env_dir, run_id="r2", round_no=2)
        self.assertEqual(r_env["status"], "skipped_env_anomaly")

        custom_yaml = self.tmp / "custom-flow.yaml"
        custom_yaml.write_text(
            "\n".join(
                [
                    'schema_version: "metax.subscription.v1"',
                    'flow_id: "custom-triage"',
                    'domain: "metax"',
                    'technology: "maca"',
                    "stages:",
                    '  - id: "done"',
                    "    artifacts:",
                    '      - name: "obs"',
                    '        path: "obs.json"',
                    '        format: "json"',
                    "        required: true",
                    "    extract:",
                    '      profile: "ops"',
                    "      mapping:",
                    '        summary: "obs.note"',
                    "    contribute:",
                    '      - "observation"',
                ]
            ),
            encoding="utf-8",
        )
        obs_dir = self.tmp / "obs_work"
        obs_dir.mkdir()
        (obs_dir / "obs.json").write_text(json.dumps({"note": "c500 shared mem limit observed"}), encoding="utf-8")
        r3 = emit_stage(
            "custom-triage",
            "done",
            obs_dir,
            run_id="r3",
            subscription_path=custom_yaml,
            knowledge_home=self.home,
        )
        self.assertEqual(r3["status"], "enqueued")
        st = queue_status(knowledge_home=self.home)
        self.assertEqual(st["queue"]["distill"]["queued"], 2)

    def test_probe3_evidence_gate_rejects_fabricated_and_passed_only_candidates(self) -> None:
        workdir = self.tmp / "round_bad"
        workdir.mkdir()
        fixture = _round_fixture(
            round_no=1,
            candidate_exact=True,
            gate={"passed": True},
        )
        (workdir / "iter_output.json").write_text(json.dumps(fixture), encoding="utf-8")
        em = self._emit_recipe(workdir, run_id="bad-1", round_no=1)
        self.assertEqual(em["status"], "enqueued")

        def fake_agent(kind: str, prompt: str) -> dict:
            self.assertEqual(kind, "distill")
            event = json.loads(prompt.split("New contribution events:", 1)[1])[0]
            return {
                "entries": [
                    {
                        "contribution_kind": "optimization",
                        "title": "fabricated source",
                        "observed_fact": "Trial improved throughput.",
                        "hypothesis": "Keep it.",
                        "source_event_ids": ["evt-fabricated"],
                    },
                    {
                        "contribution_kind": "optimization",
                        "title": "passed only",
                        "observed_fact": "Trial passed.",
                        "hypothesis": "Keep it.",
                        "source_event_ids": [event["event_id"]],
                    },
                    {
                        "contribution_kind": "optimization",
                        "title": "empty source",
                        "observed_fact": "Trial passed.",
                        "hypothesis": "Keep it.",
                        "source_event_ids": [],
                    },
                    {
                        "contribution_kind": "hardware_fact",
                        "title": "disallowed kind",
                        "observed_fact": "Trial passed.",
                        "hypothesis": "",
                        "source_event_ids": [event["event_id"]],
                    },
                ]
            }

        res = knowledge_worker.process_once(
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
            mode="distill",
            agent="claude",
            run_id="bad-1",
            agent_runner=fake_agent,
        )
        self.assertEqual(res["distilled"], 0)
        self.assertEqual(res["rejected"], 4)
        reasons = [item["reason"] for item in res["rejections"]]
        self.assertTrue(any(r.startswith("fabricated_source_event_ids") for r in reasons))
        self.assertTrue(any("evidence_gate:optimization_requires_verified_comparison" in r for r in reasons))
        self.assertIn("missing_source_event_ids", reasons)
        self.assertTrue(any(r.startswith("contribution_kind_not_allowed") for r in reasons))
        # Zero visible optimization entries.
        self.assertEqual(list_entries(knowledge_home=self.home), [])
        state = task_state(em["event_id"], knowledge_home=self.home)
        self.assertEqual(state["status"], "done")
        self.assertEqual(state["result"]["outcome"], "rejected")
        self.assertEqual(len(state["result"]["rejected_candidates"]), 4)
        self.assertTrue(state["result"]["rejected_candidates"][0]["reason"])

    def test_worker_derives_scope_metrics_and_publishes_valid_failure(self) -> None:
        workdir = self.tmp / "round_failure"
        workdir.mkdir()
        (workdir / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=1, candidate_exact=False)), encoding="utf-8"
        )
        em = self._emit_recipe(workdir, run_id="fail-1", round_no=1)

        def fake_agent(_kind: str, prompt: str) -> dict:
            event = json.loads(prompt.split("New contribution events:", 1)[1])[0]
            return {
                "entries": [
                    {
                        "contribution_kind": "failure",
                        "title": "max_num_batched_tokens=4096 quality loss",
                        "observed_fact": "server-count64 with max_num_batched_tokens=4096 failed exact output check on c500.",
                        "hypothesis": "Keep max_num_batched_tokens>=8192.",
                        # Model claims are ignored; scope and metrics are deterministic.
                        "platform": "c999",
                        "metrics": {"throughput": 999999.0},
                        "source_event_ids": [event["event_id"]],
                    }
                ]
            }

        res = knowledge_worker.process_once(
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
            mode="distill",
            agent_runner=fake_agent,
        )
        self.assertEqual(res["distilled"], 1)
        entry = get_entry(res["distilled_entry_ids"][0], knowledge_home=self.home)
        self.assertEqual(entry["status"], "active")
        self.assertEqual(entry["contribution_kind"], "failure")
        self.assertEqual(entry["platform"], "c500")
        self.assertEqual(entry["framework"], "vllm")
        self.assertEqual(entry["revision"], 1)
        self.assertEqual(entry["source_event_ids"], [em["event_id"]])
        self.assertEqual(entry["metrics"]["throughput"], 110.0)
        self.assertNotEqual(entry["metrics"]["throughput"], 999999.0)
        self.assertIn("verification", entry["metrics"])
        self.assertEqual(entry["metrics"]["verification"]["verdict"], "reject")
        self.assertEqual(entry["conditions"]["scope"], {"platform": "c500", "framework": "vllm"})
        self.assertTrue(entry["evidence_refs"])
        # Re-publishing with a renamed title reuses the stable entry_id and bumps revision.
        renamed = upsert_entry(
            knowledge_key=entry["knowledge_key"],
            comparison_id=entry["comparison_id"],
            domain=entry["domain"],
            technology=entry["technology"],
            contribution_kind=entry["contribution_kind"],
            title="renamed title",
            observed_fact="server-count64 quality loss recorded.",
            hypothesis="Keep max_num_batched_tokens>=8192.",
            platform=entry["platform"],
            sdk=entry["sdk"],
            framework=entry["framework"],
            branch=entry["branch"],
            strategy=entry["strategy"],
            knowledge_home=self.home,
        )
        self.assertEqual(renamed["entry_id"], entry["entry_id"])
        self.assertEqual(renamed["revision"], 2)
        self.assertEqual(renamed["title"], "renamed title")

    def test_worker_publish_is_atomic_on_transaction_failure(self) -> None:
        workdir = self.tmp / "round_atomic"
        workdir.mkdir()
        (workdir / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=1)), encoding="utf-8"
        )
        em = self._emit_recipe(workdir, run_id="atomic-1", round_no=1)

        def fake_agent(_kind: str, prompt: str) -> dict:
            event = json.loads(prompt.split("New contribution events:", 1)[1])[0]
            return {
                "entries": [
                    {
                        "contribution_kind": "failure",
                        "title": "atomic failure",
                        "observed_fact": "server-count64 failed quality check.",
                        "hypothesis": "Retry.",
                        "source_event_ids": [event["event_id"]],
                    }
                ]
            }

        original_upsert = knowledge_worker.upsert_entry

        def failing_upsert(**kwargs):
            original_upsert(**kwargs)
            raise RuntimeError("simulated failure after entry insert")

        with mock.patch.object(knowledge_worker, "upsert_entry", side_effect=failing_upsert):
            res = knowledge_worker.process_once(
                knowledge_root=REPO_ROOT,
                knowledge_home=self.home,
                mode="distill",
                agent_runner=fake_agent,
                max_attempts=1,
            )
        self.assertEqual(res["distilled"], 0)
        self.assertEqual(len(res["errors"]), 1)
        self.assertEqual(list_entries(knowledge_home=self.home), [])
        state = task_state(em["event_id"], knowledge_home=self.home)
        self.assertEqual(state["status"], "failed")
        self.assertIn("simulated failure", state["error_message"])

    def test_process_event_consumes_only_one_event(self) -> None:
        dirs = []
        for round_no in (1, 2):
            workdir = self.tmp / f"single-round-{round_no}"
            workdir.mkdir()
            (workdir / "iter_output.json").write_text(
                json.dumps(_round_fixture(round_no=round_no)), encoding="utf-8"
            )
            dirs.append(self._emit_recipe(workdir, run_id="single", round_no=round_no))
        calls: list[str] = []

        def fake_agent(_kind: str, prompt: str) -> dict:
            event = json.loads(prompt.split("New contribution events:", 1)[1])[0]
            calls.append(event["event_id"])
            return {
                "entries": [
                    {
                        "contribution_kind": "failure",
                        "title": f"failure {event['event_id']}",
                        "observed_fact": "server-count64 failure on c500.",
                        "hypothesis": "Retry.",
                        "source_event_ids": [event["event_id"]],
                    }
                ]
            }

        res = knowledge_worker.process_event(
            dirs[0]["event_id"],
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
            agent_runner=fake_agent,
        )
        self.assertEqual(res["status"], "done")
        self.assertEqual(res["claimed"], 1)
        self.assertEqual(calls, [dirs[0]["event_id"]])
        states = [task_state(d["event_id"], knowledge_home=self.home)["status"] for d in dirs]
        self.assertEqual(states, ["done", "queued"])
        # Consuming an already-finished event is a no-op.
        again = knowledge_worker.process_event(
            dirs[0]["event_id"],
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
            agent_runner=fake_agent,
        )
        self.assertEqual(again["claimed"], 0)
        self.assertEqual(again["status"], "done")
        self.assertEqual(calls, [dirs[0]["event_id"]])

    def test_probe4_scope_exclusion_approximate_and_no_truncation(self) -> None:
        upsert_entry(
            knowledge_key="inference:server-count64:c550",
            comparison_id="cmp-1",
            domain="inference",
            technology="vllm",
            contribution_kind="failure",
            title="shared title cuda graph OOM",
            observed_fact="server-count64 max_num_batched_tokens=4096 failed on a conflicting platform.",
            platform="c550",
            framework="vllm",
            knowledge_home=self.home,
        )
        self.assertEqual(
            search_online(
                "shared title cuda graph OOM",
                platform="c500",
                framework="vllm",
                knowledge_home=self.home,
            ),
            [],
        )
        approx = search_online(
            "shared title cuda graph OOM",
            platform="c500",
            framework="vllm",
            allow_approximate=True,
            knowledge_home=self.home,
        )
        self.assertEqual(len(approx), 1)
        self.assertEqual(approx[0]["scope_match"], "cross_scope")
        self.assertEqual(
            approx[0]["scope_difference"]["platform"],
            {"requested": "c500", "source": "c550"},
        )
        self.assertTrue(approx[0]["approximate_scope"])
        uni = unified_search(
            REPO_ROOT,
            query="shared title cuda graph OOM",
            platform="c500",
            include_offline=False,
            allow_approximate=True,
            knowledge_home=self.home,
        )
        self.assertEqual(uni["counts"]["online"], 1)
        # More than 200 newer non-matching entries must not truncate an older exact match.
        old = upsert_entry(
            knowledge_key="inference:server-count64:c500",
            comparison_id="cmp-old",
            domain="inference",
            technology="vllm",
            contribution_kind="failure",
            title="unique needle marker",
            observed_fact="needle marker observation for c500.",
            platform="c500",
            framework="vllm",
            knowledge_home=self.home,
        )
        for i in range(230):
            upsert_entry(
                knowledge_key=f"inference:filler-{i}:c500",
                comparison_id="cmp-filler",
                domain="inference",
                technology="vllm",
                contribution_kind="failure",
                title=f"recent filler {i}",
                observed_fact="unrelated filler observation.",
                platform="c500",
                framework="vllm",
                knowledge_home=self.home,
            )
        hits = search_online(
            "needle marker",
            platform="c500",
            framework="vllm",
            limit=5,
            knowledge_home=self.home,
        )
        self.assertEqual([hit["entry_id"] for hit in hits], [old["entry_id"]])

    def test_m4_worker_cli_model_passthrough_prompt_only(self) -> None:
        calls = []

        class Proc:
            returncode = 0
            stdout = '{"entries": []}'
            stderr = ""

        def fake_run(cmd, **kwargs):
            calls.append((cmd, kwargs))
            return Proc()

        clean_env = {
            "METAX_WORKER_CLAUDE_MODEL": "",
            "METAX_WORKER_CODEX_MODEL": "",
        }
        with mock.patch.object(knowledge_worker.subprocess, "run", fake_run), mock.patch.dict(
            os.environ, clean_env
        ):
            out = knowledge_worker.invoke_cli_agent(
                "claude",
                "prompt-body",
                cwd=self.tmp,
                model="deepseek-v41-flash-1214[1m]",
            )
            self.assertEqual(out, {"entries": []})
            cmd, kwargs = calls[-1]
            self.assertEqual(
                cmd,
                [
                    "claude",
                    "-p",
                    "--output-format",
                    "text",
                    "--model",
                    "deepseek-v41-flash-1214[1m]",
                ],
            )
            self.assertNotIn("--allow-dangerously-skip-permissions", cmd)
            self.assertEqual(kwargs["input"], "prompt-body")
            self.assertTrue(kwargs["text"])
            self.assertTrue(kwargs["capture_output"])

            with mock.patch.dict(
                os.environ, {"METAX_WORKER_CLAUDE_MODEL": "env-claude-model"}
            ):
                knowledge_worker.invoke_cli_agent("claude", "p2", cwd=self.tmp)
                self.assertEqual(
                    calls[-1][0],
                    ["claude", "-p", "--output-format", "text", "--model", "env-claude-model"],
                )
                knowledge_worker.invoke_cli_agent(
                    "claude", "p3", cwd=self.tmp, model="explicit-wins"
                )
                self.assertIn("--model", calls[-1][0])
                self.assertIn("explicit-wins", calls[-1][0])

            with mock.patch.dict(os.environ, {"METAX_WORKER_CODEX_MODEL": "env-codex-model"}):
                knowledge_worker.invoke_cli_agent("codex", "p4", cwd=self.tmp)
                self.assertEqual(
                    calls[-1][0],
                    ["codex", "exec", "--model", "env-codex-model", "-"],
                )

        parsed = knowledge_worker.build_parser().parse_args(
            ["--agent", "claude", "--model", "cli-model"]
        )
        self.assertEqual(parsed.model, "cli-model")

    def test_read_paths_never_create_home_or_tables(self) -> None:
        missing = self.tmp / "never-created-home"
        self.assertEqual(search_online("x", platform="c500", knowledge_home=missing), [])
        self.assertEqual(list_entries(knowledge_home=missing), [])
        self.assertIsNone(get_entry("onl-missing", knowledge_home=missing))
        uni = unified_search(
            REPO_ROOT, query="anything", include_offline=False, knowledge_home=missing
        )
        self.assertEqual(uni["counts"], {"offline": 0, "online": 0})
        self.assertFalse(missing.exists())
        with mock.patch.dict(os.environ, {"METAX_KNOWLEDGE_HOME": str(missing)}):
            self.assertEqual(search_online("x"), [])
            self.assertIsNone(get_entry("onl-missing"))
        self.assertFalse(missing.exists())
        # An existing empty database file is read-only and gets no tables created.
        empty_home = self.tmp / "empty-db-home"
        empty_home.mkdir()
        db_path = empty_home / "online.sqlite3"
        sqlite3.connect(str(db_path)).close()
        self.assertEqual(list_entries(knowledge_home=empty_home), [])
        self.assertIsNone(get_entry("onl-missing", knowledge_home=empty_home))
        con = sqlite3.connect(str(db_path))
        try:
            tables = con.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        finally:
            con.close()
        self.assertEqual(tables, [])

    def test_stable_entry_id_depends_on_scope_kind_strategy_not_title(self) -> None:
        base = dict(
            knowledge_key="inference:server-count64:c500",
            comparison_id="cmp-1",
            domain="inference",
            technology="vllm",
            contribution_kind="failure",
            observed_fact="max_num_batched_tokens=4096 failed.",
            platform="c500",
            framework="vllm",
            strategy="cfg-aaa",
            knowledge_home=self.home,
        )
        first = upsert_entry(title="Title one", **base)
        second = upsert_entry(title="Title two", **base)
        self.assertEqual(first["entry_id"], second["entry_id"])
        self.assertEqual(second["revision"], 2)
        self.assertEqual(second["title"], "Title two")
        other_strategy = upsert_entry(title="Title one", **{**base, "strategy": "cfg-bbb"})
        other_scope = upsert_entry(title="Title one", **{**base, "platform": "c550"})
        other_kind = upsert_entry(title="Title one", **{**base, "contribution_kind": "observation", "strategy": "cfg-ccc"})
        self.assertNotEqual(first["entry_id"], other_strategy["entry_id"])
        self.assertNotEqual(first["entry_id"], other_scope["entry_id"])
        self.assertNotEqual(first["entry_id"], other_kind["entry_id"])
        self.assertEqual(
            make_entry_id(
                "inference:server-count64:c500",
                "failure",
                platform="c500",
                framework="vllm",
                strategy="cfg-aaa",
            ),
            first["entry_id"],
        )

    def test_probe5_version_scan_enqueue_reads_card_id_and_preserves_pins(self) -> None:
        report = {
            "old_pin": {"revision": "1111111111111111111111111111111111111111"},
            "new_pin": {"revision": "2222222222222222222222222222222222222222"},
            "comparable": True,
            "changed_files": [
                {"path": "src/environ.py", "change": "changed", "old": "a", "new": "b"},
            ],
            "direct_hits": [
                {"card_id": "inference/vllm/guides/example", "files": ["src/environ.py"]},
                {"id": "legacy/card/id", "files": ["src/other.py"]},
            ],
            "potential_impacts": [{"card_id": "neighbor/card"}],
        }
        enq = enqueue_from_version_scan(report, knowledge_home=self.home)
        self.assertEqual(enq["status"], "enqueued")
        state = task_state(enq["event_id"], knowledge_home=self.home)
        self.assertEqual(
            state["payload"]["target_ids"],
            ["inference/vllm/guides/example", "legacy/card/id"],
        )
        self.assertIn("2 direct hits", state["payload"]["summary"])
        self.assertEqual(state["payload"]["payload"]["old_pin"], report["old_pin"])
        self.assertEqual(state["payload"]["payload"]["new_pin"], report["new_pin"])
        self.assertIs(state["payload"]["payload"]["comparable"], True)
        self.assertEqual(state["payload"]["payload"]["changed_files"], report["changed_files"])

    def test_worker_distill_unified_search_and_curation_rollback(self) -> None:
        workdir = self.tmp / "round1"
        workdir.mkdir()
        (workdir / "iter_output.json").write_text(
            json.dumps(
                _round_fixture(
                    round_no=1,
                    workload="qwen3-8b-decode",
                    candidate_settings={"enable_cuda_graph": True, "max_batch": 64},
                    candidate_throughput=88.0,
                    candidate_exact=False,
                )
            ),
            encoding="utf-8",
        )
        em = self._emit_recipe(
            workdir,
            run_id="rsi-1",
            round_no=1,
            context={
                "run_id": "rsi-1",
                "environment": {"platform": "c500", "framework": "vllm"},
            },
        )
        self.assertEqual(em["status"], "enqueued")

        entry_id_box: list[str] = []

        def fake_agent(kind: str, prompt: str) -> dict:
            if kind == "distill":
                event = json.loads(prompt.split("New contribution events:", 1)[1])[0]
                return {
                    "entries": [
                        {
                            "contribution_kind": "failure",
                            "title": "c500 cuda graph OOM at max_batch 64",
                            "observed_fact": "qwen3-8b-decode with enable_cuda_graph=True and max_batch=64 failed on c500.",
                            "hypothesis": "Reduce max_batch to <=32 or disable graph capture when KV cache is tight.",
                            "platform": "c500",
                            "framework": "vllm",
                            "source_event_ids": [event["event_id"]],
                        }
                    ]
                }
            return {
                "online_actions": [
                    {
                        "entry_id": entry_id_box[0],
                        "action": "supersede",
                        "rationale": "Newer SDK resolved OOM at max_batch=64",
                        "superseded_by": "onl-newer",
                    }
                ]
            }

        res = knowledge_worker.process_once(
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
            mode="distill",
            agent="claude",
            run_id="rsi-1",
            agent_runner=fake_agent,
        )
        self.assertEqual(res["distilled"], 1)
        entry_id_box.append(res["distilled_entry_ids"][0])

        uni = unified_search(
            REPO_ROOT,
            query="c500 cuda graph OOM",
            platform="c500",
            framework="vllm",
            include_offline=True,
            include_online=True,
            knowledge_home=self.home,
        )
        self.assertEqual(uni["counts"]["online"], 1)
        self.assertEqual(uni["online"][0]["trust"], "reference_only")
        self.assertEqual(uni["online"][0]["scope_match"], "exact")

        enq = enqueue_from_version_scan(
            {
                "direct_hits": [{"card_id": "inference/vllm/guides/example"}],
                "potential_impacts": [],
                "changed_files": [{"path": "src/environ.py"}],
            },
            knowledge_home=self.home,
        )
        self.assertEqual(enq["status"], "enqueued")

        cur_res = knowledge_worker.process_once(
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
            mode="curate",
            agent="codex",
            agent_runner=fake_agent,
        )
        self.assertEqual(cur_res["curated"], 1)
        audit_id = cur_res["audit_ids"][0]
        self.assertEqual(get_entry(entry_id_box[0], knowledge_home=self.home)["status"], "superseded")
        self.assertEqual(search_online("c500 cuda graph OOM", knowledge_home=self.home), [])

        audits = list_audits(target_id=entry_id_box[0], knowledge_home=self.home)
        self.assertEqual(len(audits), 1)
        rb = rollback_online_audit(audit_id, knowledge_home=self.home)
        self.assertEqual(rb["entry"]["status"], "active")
        self.assertEqual(len(list_audits(target_id=entry_id_box[0], knowledge_home=self.home)), 2)

    def test_offline_card_deprecation_archives_and_logs(self) -> None:
        fake_root = self.tmp / "fake_kb"
        (fake_root / "knowledge/metax/maca/concepts").mkdir(parents=True)
        (fake_root / "governance").mkdir(parents=True)
        card_rel = "metax/maca/concepts/demo-card"
        card_path = fake_root / "knowledge" / f"{card_rel}.md"
        card_path.write_text(
            "---\n"
            "type: Concept\n"
            "title: Demo Card\n"
            "status: stable\n"
            'updated_at: "2026-12-01"\n'
            "---\n\n"
            "# Demo\n\nOld claim.\n",
            encoding="utf-8",
        )
        res = deprecate_offline_card(
            fake_root,
            card_rel,
            reason="Outdated after SDK 3.10.2.6",
            replaced_by="metax/maca/concepts/new-card",
            actor="agent:claude",
            trigger_event_ids=["cur-123"],
            knowledge_home=self.home,
        )
        updated = card_path.read_text(encoding="utf-8")
        self.assertIn("status: deprecated", updated)
        self.assertIn("Outdated after SDK 3.10.2.6", updated)
        self.assertTrue(Path(res["daily_log"]).is_file())
        self.assertTrue(Path(res["audit"]["archive_file"]).is_file())

    def _subscription(self, flow_id: str, filename: str | None = None) -> Path:
        spec = {
            "schema_version": "metax.subscription.v1",
            "flow_id": flow_id,
            "domain": "inference",
            "technology": "vllm",
            "stages": [
                {
                    "id": "done",
                    "trigger": "stage_completed",
                    "artifacts": [
                        {"name": "result", "path": "result.json", "format": "json", "required": True}
                    ],
                    "extract": {
                        "profile": "general",
                        "mapping": {
                            "environment": "context.environment",
                            "workload": "result.workload",
                            "accepted": "result.accepted",
                            "count": "result.count",
                            "comparison_group": ["result.workload"],
                            "knowledge_key_fields": ["result.workload"],
                        },
                    },
                    "contribute": ["observation"],
                }
            ],
        }
        path = self.tmp / (filename or f"{flow_id}.yaml")
        path.write_text(json.dumps(spec), encoding="utf-8")
        return path

    def test_m2_subscription_validation_trigger_matching_and_falsy_values(self) -> None:
        def spec_with(**overrides):
            stage = {
                "id": "done",
                "trigger": "stage_completed",
                "artifacts": [{"name": "result", "path": "result.json", "format": "json"}],
                "extract": {"profile": "general", "mapping": {"summary": "result.summary"}},
                "contribute": ["observation"],
            }
            stage.update(overrides)
            return {
                "schema_version": "metax.subscription.v1",
                "flow_id": "validation-flow",
                "domain": "inference",
                "technology": "vllm",
                "stages": [stage],
            }

        duplicate = spec_with()
        duplicate["stages"].append(dict(duplicate["stages"][0], id="done"))
        with self.assertRaises(KnowledgeError) as ctx:
            validate_subscription(duplicate)
        self.assertEqual(ctx.exception.code, "subscription.invalid")

        scheduled = spec_with(trigger="scheduled")
        with self.assertRaises(KnowledgeError) as ctx:
            validate_subscription(scheduled)
        self.assertEqual(ctx.exception.code, "subscription.trigger_unsupported")

        bad_formats = spec_with(
            artifacts=[{"name": "result", "path": "result.json", "format": "xml"}]
        )
        with self.assertRaises(KnowledgeError):
            validate_subscription(bad_formats)

        for bad_path in ("/etc/passwd", "../secret.json", "a/../b.json", "a\\b.json", "a b.json"):
            with self.subTest(path=bad_path):
                bad = spec_with(
                    artifacts=[{"name": "result", "path": bad_path, "format": "json"}]
                )
                with self.assertRaises(KnowledgeError):
                    validate_subscription(bad)

        bad_alias = spec_with(extract={"profile": "general", "mapping": {"bad alias": "result.x"}})
        with self.assertRaises(KnowledgeError):
            validate_subscription(bad_alias)
        bad_mapping_path = spec_with(
            extract={"profile": "general", "mapping": {"summary": "result..x"}}
        )
        with self.assertRaises(KnowledgeError):
            validate_subscription(bad_mapping_path)

        missing_home = self.tmp / "never-created-home"
        missing_work = self.tmp / "missing-workdir"
        cases = [
            ("unknown-flow", "done", "stage_completed", {}),
            ("recipe-tuning", "missing-stage", "stage_completed", {}),
            ("recipe-tuning", "round_report", "task_completed", {}),
            ("akh-kernel", "round_verified", "stage_completed", {}),
        ]
        for flow_id, stage_id, trigger, extra in cases:
            with self.subTest(flow=flow_id, stage=stage_id, trigger=trigger):
                res = emit_stage(
                    flow_id,
                    stage_id,
                    missing_work,
                    run_id="unsubscribed",
                    trigger=trigger,
                    knowledge_root=REPO_ROOT,
                    knowledge_home=missing_home,
                    **extra,
                )
                self.assertEqual(res["status"], "skipped_unsubscribed")
                self.assertFalse(missing_home.exists())

        falsy_spec = {
            "schema_version": "metax.subscription.v1",
            "flow_id": "m2-falsy",
            "domain": "inference",
            "technology": "vllm",
            "stages": [
                {
                    "id": "done",
                    "trigger": "stage_completed",
                    "artifacts": [
                        {"name": "obs", "path": "obs.json", "format": "json", "required": True}
                    ],
                    "extract": {
                        "profile": "general",
                        "mapping": {
                            "environment": "context.environment",
                            "accepted": "obs.accepted",
                            "count": "obs.count",
                            "flag": "obs.flag",
                            "workload": "obs.workload",
                            "comparison_group": [
                                "obs.workload",
                                "context.environment.platform",
                            ],
                            "knowledge_key_fields": ["obs.workload", "obs.flag"],
                        },
                    },
                    "contribute": ["observation"],
                }
            ],
        }
        sub_path = self.tmp / "falsy.yaml"
        sub_path.write_text(json.dumps(falsy_spec), encoding="utf-8")
        isolated_ids = []
        for idx in (1, 2):
            work = self.tmp / f"falsy-{idx}"
            work.mkdir()
            (work / "obs.json").write_text(
                json.dumps(
                    {
                        "accepted": False,
                        "count": 0,
                        "flag": False,
                        "workload": f"workload-{idx}",
                    }
                ),
                encoding="utf-8",
            )
            res = emit_stage(
                "m2-falsy",
                "done",
                work,
                run_id=f"falsy-{idx}",
                subscription_path=sub_path,
                knowledge_home=self.home,
                context={"environment": {"platform": "unknown"}},
            )
            self.assertEqual(res["status"], "enqueued")
            state = task_state(res["event_id"], knowledge_home=self.home)
            data = state["payload"]["data"]
            self.assertIs(data["accepted"], False)
            self.assertIs(type(data["count"]), int)
            self.assertEqual(data["count"], 0)
            self.assertIs(data["flag"], False)
            self.assertEqual(state["comparison_id"], "cmp-isolated-" + state["event_id"])
            isolated_ids.append(state["comparison_id"])
        self.assertNotEqual(isolated_ids[0], isolated_ids[1])

        comparable_dir = self.tmp / "falsy-comparable"
        comparable_dir.mkdir()
        (comparable_dir / "obs.json").write_text(
            json.dumps({"accepted": False, "count": 0, "flag": False, "workload": "shared"}),
            encoding="utf-8",
        )
        comparable = emit_stage(
            "m2-falsy",
            "done",
            comparable_dir,
            run_id="falsy-comparable",
            subscription_path=sub_path,
            knowledge_home=self.home,
            context={"environment": {"platform": "c500"}},
        )
        self.assertTrue(comparable["comparison_id"].startswith("cmp-"))
        self.assertFalse(comparable["comparison_id"].startswith("cmp-isolated-"))

    def test_m2_explicit_runtime_artifacts_sha_format_and_single_read(self) -> None:
        sub_path = self._subscription("m2-explicit")
        payload = json.dumps(
            {"workload": "explicit-work", "accepted": False, "count": 0},
            sort_keys=True,
        ).encode("utf-8")
        digest = hashlib.sha256(payload).hexdigest()
        work = self.tmp / "explicit-work"
        work.mkdir()
        inline = emit_stage(
            "m2-explicit",
            "done",
            work,
            run_id="explicit-inline",
            subscription_path=sub_path,
            knowledge_home=self.home,
            artifacts=[
                {
                    "name": "result",
                    "path": "custom/result.json",
                    "format": "json",
                    "bytes": payload,
                    "sha256": digest,
                }
            ],
            context={"environment": {"platform": "c500"}},
        )
        self.assertEqual(inline["status"], "enqueued")
        state = task_state(inline["event_id"], knowledge_home=self.home)
        self.assertIs(state["payload"]["data"]["accepted"], False)
        self.assertEqual(state["payload"]["data"]["count"], 0)
        self.assertEqual(state["evidence_refs"][0]["rel_path"], "custom/result.json")
        self.assertEqual(state["evidence_refs"][0]["sha256"], digest)

        file_name = "once-result.json"
        (work / file_name).write_bytes(payload)
        original_read_bytes = Path.read_bytes
        reads: list[str] = []

        def counting_read_bytes(path):
            if path.name == file_name:
                reads.append(path.name)
            return original_read_bytes(path)

        with mock.patch.object(Path, "read_bytes", counting_read_bytes):
            from_file = emit_stage(
                "m2-explicit",
                "done",
                work,
                run_id="explicit-file",
                subscription_path=sub_path,
                knowledge_home=self.home,
                artifacts=[
                    {
                        "name": "result",
                        "path": file_name,
                        "format": "json",
                        "sha256": digest,
                    }
                ],
                context={"environment": {"platform": "c500"}},
            )
        self.assertEqual(from_file["status"], "enqueued")
        self.assertEqual(reads, [file_name])

        with self.assertRaises(KnowledgeError):
            emit_stage(
                "m2-explicit",
                "done",
                work,
                run_id="explicit-bad-digest",
                subscription_path=sub_path,
                knowledge_home=self.home,
                artifacts=[
                    {
                        "name": "result",
                        "path": "custom/result.json",
                        "format": "json",
                        "bytes": payload,
                        "sha256": "0" * 64,
                    }
                ],
                best_effort=False,
            )
        with self.assertRaises(KnowledgeError):
            emit_stage(
                "m2-explicit",
                "done",
                work,
                run_id="explicit-escape",
                subscription_path=sub_path,
                knowledge_home=self.home,
                artifacts=[
                    {
                        "name": "result",
                        "path": "../escape.json",
                        "format": "json",
                        "bytes": payload,
                    }
                ],
                best_effort=False,
            )
        with self.assertRaises(KnowledgeError):
            emit_stage(
                "m2-explicit",
                "done",
                work,
                run_id="explicit-format",
                subscription_path=sub_path,
                knowledge_home=self.home,
                artifacts=[
                    {
                        "name": "result",
                        "path": "custom/result.json",
                        "format": "markdown",
                        "bytes": payload,
                    }
                ],
                best_effort=False,
            )

    def test_m2_lease_token_stale_commit_bounded_retry_and_isolation(self) -> None:
        first_dir = self.tmp / "lease-round-1"
        first_dir.mkdir()
        (first_dir / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=1)), encoding="utf-8"
        )
        em = self._emit_recipe(first_dir, run_id="lease-run", round_no=1)
        first_claim = claim_batch(event_id=em["event_id"], knowledge_home=self.home)
        self.assertEqual(len(first_claim), 1)
        stale_token = first_claim[0]["lease_token"]
        self.assertTrue(stale_token)
        con = sqlite3.connect(str(self.home / "online.sqlite3"))
        try:
            con.execute(
                "UPDATE event_queue SET lease_until='2020-01-01T00:00:00Z' WHERE event_id=?",
                (em["event_id"],),
            )
            con.commit()
        finally:
            con.close()
        second_claim = claim_batch(event_id=em["event_id"], knowledge_home=self.home)
        self.assertEqual(len(second_claim), 1)
        fresh_token = second_claim[0]["lease_token"]
        self.assertNotEqual(stale_token, fresh_token)
        self.assertEqual(second_claim[0]["attempts"], 2)
        self.assertFalse(
            finish_task(
                em["event_id"],
                status="done",
                result={"stale": True},
                lease_token=stale_token,
                knowledge_home=self.home,
            )
        )
        self.assertFalse(
            finish_task(
                em["event_id"],
                status="done",
                result={"no-token": True},
                knowledge_home=self.home,
            )
        )
        state = task_state(em["event_id"], knowledge_home=self.home)
        self.assertEqual(state["status"], "processing")
        self.assertEqual(state["lease_token"], fresh_token)
        self.assertTrue(
            finish_task(
                em["event_id"],
                status="done",
                result={"fresh": True},
                lease_token=fresh_token,
                knowledge_home=self.home,
            )
        )
        self.assertEqual(task_state(em["event_id"], knowledge_home=self.home)["status"], "done")

        bad_dir = self.tmp / "retry-bad"
        good_dir = self.tmp / "retry-good"
        bad_dir.mkdir()
        good_dir.mkdir()
        (bad_dir / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=1, workload="bad-workload")),
            encoding="utf-8",
        )
        (good_dir / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=2, workload="good-workload")),
            encoding="utf-8",
        )
        bad = self._emit_recipe(bad_dir, run_id="retry-run", round_no=1)
        good = self._emit_recipe(good_dir, run_id="retry-run", round_no=2)

        def mixed_agent(_kind: str, prompt: str) -> dict:
            event = json.loads(prompt.split("New contribution events:", 1)[1])[0]
            if "bad-workload" in event["knowledge_key"]:
                raise RuntimeError("transient backend error")
            return {
                "entries": [
                    {
                        "contribution_kind": "failure",
                        "title": "good workload failure",
                        "observed_fact": "good-workload failed on c500.",
                        "hypothesis": "Retry.",
                        "source_event_ids": [event["event_id"]],
                    }
                ]
            }

        mixed = knowledge_worker.process_once(
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
            mode="distill",
            agent_runner=mixed_agent,
        )
        self.assertEqual(mixed["claimed"], 2)
        self.assertEqual(mixed["distilled"], 1)
        self.assertEqual(mixed["requeued"], 1)
        self.assertEqual(task_state(good["event_id"], knowledge_home=self.home)["status"], "done")
        bad_state = task_state(bad["event_id"], knowledge_home=self.home)
        self.assertEqual(bad_state["status"], "queued")
        self.assertEqual(bad_state["attempts"], 1)
        self.assertEqual(len(list_entries(knowledge_home=self.home)), 1)

        def always_fail(_kind: str, _prompt: str) -> dict:
            raise RuntimeError("persistent backend error")

        knowledge_worker.process_once(
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
            mode="distill",
            agent_runner=always_fail,
        )
        knowledge_worker.process_once(
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
            mode="distill",
            agent_runner=always_fail,
        )
        final_state = task_state(bad["event_id"], knowledge_home=self.home)
        self.assertEqual(final_state["status"], "failed")
        self.assertEqual(final_state["attempts"], 3)
        retried = retry_task(bad["event_id"], knowledge_home=self.home)
        self.assertEqual(retried["status"], "requeued")
        self.assertEqual(task_state(bad["event_id"], knowledge_home=self.home)["status"], "queued")
        self.assertEqual(task_state(bad["event_id"], knowledge_home=self.home)["attempts"], 0)

        def good_agent(_kind: str, prompt: str) -> dict:
            event = json.loads(prompt.split("New contribution events:", 1)[1])[0]
            return {
                "entries": [
                    {
                        "contribution_kind": "failure",
                        "title": "bad workload failure retried",
                        "observed_fact": "bad-workload failed on c500.",
                        "hypothesis": "Retry with safer schedule.",
                        "source_event_ids": [event["event_id"]],
                    }
                ]
            }

        recovered = knowledge_worker.process_once(
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
            mode="distill",
            agent_runner=good_agent,
        )
        self.assertEqual(recovered["distilled"], 1)
        self.assertEqual(task_state(bad["event_id"], knowledge_home=self.home)["status"], "done")
        active = list_entries(knowledge_home=self.home)
        self.assertEqual(len(active), 2)
        self.assertEqual(
            sorted(source for entry in active for source in entry["source_event_ids"]),
            sorted([bad["event_id"], good["event_id"]]),
        )

    def test_m2_interrupted_retry_publishes_single_entry(self) -> None:
        workdir = self.tmp / "interrupted-retry"
        workdir.mkdir()
        (workdir / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=1)), encoding="utf-8"
        )
        em = self._emit_recipe(workdir, run_id="interrupted-run", round_no=1)

        def fake_agent(_kind: str, prompt: str) -> dict:
            event = json.loads(prompt.split("New contribution events:", 1)[1])[0]
            return {
                "entries": [
                    {
                        "contribution_kind": "failure",
                        "title": "interrupted failure",
                        "observed_fact": "server-count64 failed quality check.",
                        "hypothesis": "Retry.",
                        "source_event_ids": [event["event_id"]],
                    }
                ]
            }

        original_upsert = knowledge_worker.upsert_entry

        def fail_once(**kwargs):
            original_upsert(**kwargs)
            raise RuntimeError("process died before commit")

        with mock.patch.object(knowledge_worker, "upsert_entry", side_effect=fail_once):
            failed = knowledge_worker.process_once(
                knowledge_root=REPO_ROOT,
                knowledge_home=self.home,
                mode="distill",
                agent_runner=fake_agent,
            )
        self.assertEqual(failed["distilled"], 0)
        self.assertEqual(task_state(em["event_id"], knowledge_home=self.home)["status"], "queued")
        self.assertEqual(list_entries(knowledge_home=self.home), [])
        recovered = knowledge_worker.process_once(
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
            mode="distill",
            agent_runner=fake_agent,
        )
        self.assertEqual(recovered["distilled"], 1)
        active = list_entries(knowledge_home=self.home)
        self.assertEqual(len(active), 1)
        self.assertEqual(active[0]["source_event_ids"], [em["event_id"]])
        state = task_state(em["event_id"], knowledge_home=self.home)
        self.assertEqual(state["status"], "done")
        self.assertEqual(state["attempts"], 2)

    def test_m2_legacy_schema_migration_marks_unverifiable_entries_for_review(self) -> None:
        legacy_home = self.tmp / "legacy-home"
        legacy_home.mkdir()
        db_path = legacy_home / "online.sqlite3"
        con = sqlite3.connect(str(db_path))
        con.executescript(
            """
            CREATE TABLE event_queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_kind TEXT NOT NULL,
                event_id TEXT NOT NULL UNIQUE,
                flow_id TEXT NOT NULL,
                run_id TEXT NOT NULL,
                stage_id TEXT NOT NULL,
                comparison_id TEXT NOT NULL,
                knowledge_key TEXT NOT NULL,
                profile TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'queued',
                payload_json TEXT NOT NULL,
                evidence_json TEXT NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0,
                lease_until TEXT,
                error_message TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE online_entries (
                entry_id TEXT PRIMARY KEY,
                knowledge_key TEXT NOT NULL,
                comparison_id TEXT NOT NULL,
                domain TEXT NOT NULL,
                technology TEXT NOT NULL,
                contribution_kind TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                platform TEXT,
                sdk TEXT,
                framework TEXT,
                branch TEXT,
                title TEXT NOT NULL,
                observed_fact TEXT NOT NULL,
                hypothesis TEXT,
                metrics_json TEXT NOT NULL DEFAULT '{}',
                evidence_json TEXT NOT NULL DEFAULT '[]',
                source_event_ids TEXT NOT NULL DEFAULT '[]',
                promoted_card_id TEXT,
                superseded_by TEXT,
                invalidated_reason TEXT,
                valid_from TEXT NOT NULL,
                superseded_at TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
        now = "2026-01-01T00:00:00Z"
        rows = [
            (
                "onl-good",
                "inference:legacy:good",
                "cmp-1",
                "failure",
                "active",
                "Good legacy",
                "Verified legacy observation.",
                json.dumps({"verification": {"verdict": "pass", "passed": True}}),
                json.dumps([{"name": "obs", "sha256": "a" * 64}]),
                json.dumps(["evt-good"]),
            ),
            (
                "onl-legacy",
                "inference:legacy:unverified",
                "cmp-2",
                "failure",
                "active",
                "Old legacy",
                "Unverified legacy observation.",
                "{}",
                "[]",
                json.dumps(["evt-legacy"]),
            ),
            (
                "onl-archived",
                "inference:legacy:archived",
                "cmp-3",
                "failure",
                "superseded",
                "Archived legacy",
                "Archived observation.",
                "{}",
                "[]",
                "[]",
            ),
        ]
        for row in rows:
            con.execute(
                """
                INSERT INTO online_entries (
                    entry_id, knowledge_key, comparison_id, domain, technology,
                    contribution_kind, status, platform, framework, title,
                    observed_fact, hypothesis, metrics_json, evidence_json,
                    source_event_ids, valid_from, created_at, updated_at
                ) VALUES (?, ?, ?, 'inference', 'vllm', ?, ?, 'c500', 'vllm',
                          ?, ?, '', ?, ?, ?, ?, ?, ?)
                """,
                (*row[:6], *row[6:], now, now, now),
            )
        con.commit()
        con.close()

        con = connect_online_db(legacy_home)
        try:
            queue_columns = {
                row[1] for row in con.execute("PRAGMA table_info(event_queue)").fetchall()
            }
            online_columns = {
                row[1] for row in con.execute("PRAGMA table_info(online_entries)").fetchall()
            }
            self.assertTrue({"result_json", "lease_token", "max_attempts"} <= queue_columns)
            self.assertTrue(
                {
                    "revision",
                    "strategy",
                    "review_status",
                    "conditions_json",
                    "counterexamples_json",
                }
                <= online_columns
            )
        finally:
            con.close()
        good = get_entry("onl-good", knowledge_home=legacy_home)
        self.assertEqual(good["status"], "active")
        self.assertEqual(good["review_status"], "legacy_reviewed")
        self.assertEqual(good["revision"], 1)
        self.assertEqual(good["conditions"], {})
        self.assertEqual(good["counterexamples"], [])
        legacy = get_entry("onl-legacy", knowledge_home=legacy_home)
        self.assertEqual(legacy["status"], "pending_review")
        self.assertEqual(legacy["review_status"], "needs_review")
        self.assertEqual(legacy["invalidated_reason"], "legacy_entry_needs_review")
        self.assertEqual(
            [entry["entry_id"] for entry in list_entries(knowledge_home=legacy_home)],
            ["onl-good"],
        )
        self.assertEqual(
            [
                entry["entry_id"]
                for entry in list_entries(status="pending_review", knowledge_home=legacy_home)
            ],
            ["onl-legacy"],
        )
        connect_online_db(legacy_home).close()
        self.assertEqual(
            get_entry("onl-legacy", knowledge_home=legacy_home)["status"], "pending_review"
        )
        upgraded = upsert_entry(
            entry_id="onl-legacy",
            knowledge_key="inference:legacy:unverified",
            comparison_id="cmp-2",
            domain="inference",
            technology="vllm",
            contribution_kind="failure",
            title="Reviewed legacy",
            observed_fact="Verified after manual review.",
            platform="c500",
            framework="vllm",
            knowledge_home=legacy_home,
        )
        self.assertEqual(upgraded["entry_id"], "onl-legacy-v2")
        self.assertEqual(upgraded["status"], "active")
        self.assertEqual(upgraded["review_status"], "verified")
        self.assertEqual(
            get_entry("onl-legacy", knowledge_home=legacy_home)["status"], "pending_review"
        )

        empty_home = self.tmp / "empty-schema-home"
        empty = connect_online_db(empty_home)
        try:
            empty_columns = {
                row[1]
                for row in empty.execute("PRAGMA table_info(online_entries)").fetchall()
            }
            self.assertTrue({"revision", "strategy", "review_status"} <= empty_columns)
        finally:
            empty.close()
        connect_online_db(empty_home).close()

    def test_m2_unified_search_budget_and_fallback_preserves_filters(self) -> None:
        for index in range(4):
            upsert_entry(
                knowledge_key=f"inference:budget-{index}:c500",
                comparison_id="cmp-budget",
                domain="inference",
                technology="vllm",
                contribution_kind="observation",
                title=f"budget marker {index}",
                observed_fact="budget marker observation on c500.",
                platform="c500",
                framework="vllm",
                knowledge_home=self.home,
            )
        full = unified_search(
            REPO_ROOT,
            query="budget marker",
            platform="c500",
            framework="vllm",
            include_offline=False,
            include_online=True,
            limit=3,
            max_total_chars=None,
            knowledge_home=self.home,
        )
        self.assertEqual(full["counts"]["online"], 3)
        costs = [
            len(json.dumps(item, ensure_ascii=False, sort_keys=True))
            for item in full["online"]
        ]
        limit_chars = costs[0] + costs[1]
        bounded = unified_search(
            REPO_ROOT,
            query="budget marker",
            platform="c500",
            framework="vllm",
            include_offline=False,
            include_online=True,
            limit=5,
            max_total_chars=limit_chars,
            knowledge_home=self.home,
        )
        self.assertLessEqual(bounded["budget"]["used_chars"], limit_chars)
        self.assertTrue(bounded["budget"]["truncated"])
        bounded_costs = sum(
            len(json.dumps(item, ensure_ascii=False, sort_keys=True))
            for item in bounded["online"]
        )
        self.assertLessEqual(bounded_costs, limit_chars)
        self.assertLessEqual(bounded["counts"]["online"], 2)

        offline_items = [
            {"layer": "offline", "id": "off-1", "pad": "x" * 30},
            {"layer": "offline", "id": "off-2", "pad": "y" * 30},
        ]
        online_items = [
            {"layer": "online", "entry_id": "onl-1", "pad": "z" * 30},
            {"layer": "online", "entry_id": "onl-2", "pad": "w" * 30},
        ]
        selected_off, selected_on, budget = _apply_result_budget(
            offline_items, online_items, limit=3, max_total_chars=None
        )
        self.assertEqual((len(selected_off), len(selected_on)), (2, 1))
        self.assertEqual(budget["limit"], 3)
        one_cost = len(json.dumps(offline_items[0], ensure_ascii=False, sort_keys=True))
        selected_off, selected_on, budget = _apply_result_budget(
            offline_items, online_items, limit=4, max_total_chars=one_cost
        )
        self.assertEqual(len(selected_off) + len(selected_on), 1)
        self.assertTrue(budget["truncated"])
        self.assertLessEqual(budget["used_chars"], one_cost)

        upsert_entry(
            knowledge_key="inference:fallback:c500",
            comparison_id="cmp-fallback",
            domain="inference",
            technology="vllm",
            contribution_kind="observation",
            title="foo bar",
            observed_fact="foo bar observation on c500.",
            platform="c500",
            framework="vllm",
            knowledge_home=self.home,
        )
        upsert_entry(
            knowledge_key="inference:fallback:c550",
            comparison_id="cmp-fallback",
            domain="inference",
            technology="vllm",
            contribution_kind="observation",
            title="foo bar",
            observed_fact="foo bar observation on c550.",
            platform="c550",
            framework="vllm",
            knowledge_home=self.home,
        )
        fallback = unified_search(
            REPO_ROOT,
            query="foo_bar",
            platform="c500",
            framework="vllm",
            include_offline=False,
            include_online=True,
            knowledge_home=self.home,
        )
        self.assertEqual(fallback["counts"]["online"], 1)
        self.assertEqual(fallback["online"][0]["platform"], "c500")
        self.assertIn("foo", fallback["fallback_queries"])
        self.assertIn(fallback["online"][0].get("fallback_query"), fallback["fallback_queries"])

    def test_m2_evidence_gate_blocks_incomplete_facts_and_migration_optimization(self) -> None:
        from metax_knowledge.evidence import validate_candidate

        roof_event = {
            "event_id": "evt-roof",
            "flow_id": "roofline",
            "stage_id": "report_verified",
            "domain": "metax",
            "technology": "maca",
            "comparison_id": "cmp-r",
            "knowledge_key": "metax:roofline:incomplete",
            "contribute": ["hardware_fact", "constraint", "observation"],
            "data": {"verification": {"verdict": "incomplete"}, "metrics": {}},
            "evidence_refs": [],
        }
        for kind in ("hardware_fact", "constraint"):
            record, reason = validate_candidate(
                {
                    "contribution_kind": kind,
                    "title": "incomplete claim",
                    "observed_fact": "Claim derived from incomplete review.",
                    "source_event_ids": ["evt-roof"],
                },
                {"evt-roof": roof_event},
            )
            self.assertIsNone(record)
            self.assertTrue(reason and reason.startswith("evidence_gate:"))

        migration_event = {
            "event_id": "evt-migration",
            "flow_id": "migration",
            "stage_id": "task_close",
            "domain": "inference",
            "technology": "vllm",
            "comparison_id": "cmp-m",
            "knowledge_key": "inference:migration:kb",
            "contribute": ["optimization", "observation"],
            "data": {
                "verification": {"status": "pass"},
                "metrics": {},
                "comparison": {"median_speedup": 1.5},
                "accepted": True,
            },
            "evidence_refs": [],
        }
        record, reason = validate_candidate(
            {
                "contribution_kind": "optimization",
                "title": "migration speedup",
                "observed_fact": "Migration claimed unmeasured speedup.",
                "source_event_ids": ["evt-migration"],
            },
            {"evt-migration": migration_event},
        )
        self.assertIsNone(record)
        self.assertTrue(
            reason
            and reason.startswith(
                "evidence_gate:optimization_requires_verified_comparison:"
            )
        )

        akh_event = {
            "event_id": "evt-akh",
            "flow_id": "akh-kernel",
            "stage_id": "round_verified",
            "domain": "kernel",
            "technology": "maca",
            "comparison_id": "cmp-a",
            "knowledge_key": "kernel:op:cpu",
            "contribute": ["optimization"],
            "data": {
                "verification": {"approved": True, "issues": []},
                "metrics": {"cases": [{"id": "small", "correct": True}], "target": "cpu"},
                "comparison": 1.5,
                "accepted": True,
            },
            "evidence_refs": [{"name": "outbox", "rel_path": "round-1.json", "sha256": "a" * 64}],
        }
        record, reason = validate_candidate(
            {
                "contribution_kind": "optimization",
                "title": "accepted akh",
                "observed_fact": "Accepted AKH candidate was faster.",
                "source_event_ids": ["evt-akh"],
            },
            {"evt-akh": akh_event},
        )
        self.assertIsNone(reason)
        self.assertIsNotNone(record)
        self.assertTrue(record["metrics"]["verification"]["passed"])
        no_ev_akh = {**akh_event, "evidence_refs": []}
        rec_no_ev, reason_no_ev = validate_candidate(
            {
                "contribution_kind": "optimization",
                "title": "accepted akh without evidence",
                "observed_fact": "Missing evidence refs must be blocked.",
                "source_event_ids": ["evt-akh"],
            },
            {"evt-akh": no_ev_akh},
        )
        self.assertIsNone(rec_no_ev)
        self.assertIn("requires_evidence", reason_no_ev or "")

    def test_edge_branches_lease_recovery_sanitizer_versioning_and_real_card_lint(self) -> None:
        from metax_knowledge.index import build_index
        from metax_knowledge.lint import lint_repo

        empty_dir = self.tmp / "empty_work"
        empty_dir.mkdir()
        err_res = emit_stage(
            "recipe-tuning", "round_report", empty_dir, run_id="e1",
            knowledge_root=REPO_ROOT, knowledge_home=self.home, best_effort=True,
        )
        self.assertEqual(err_res["status"], "error")
        self.assertTrue((self.home / "logs" / "emit_errors.jsonl").is_file())

        deep_dir = self.tmp / "deep_work"
        deep_dir.mkdir()
        (deep_dir / "result.json").write_text(
            json.dumps(
                {
                    "workload_id": "deep-test",
                    "target": {"chip": "c500", "framework": "sglang"},
                    "final_stack": {"api_key": "sk-secret123456", "log_dir": "/tmp/user/run"},
                    "final_report": {"best": {"metrics": {"latency": {"p99_ms": 18.4}}}},
                    "accepted": True,
                }
            ),
            encoding="utf-8",
        )
        em = emit_stage(
            "inference-deployment",
            "task_close",
            deep_dir,
            run_id="deep-1",
            trigger="task_completed",
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
        )
        self.assertEqual(em["status"], "enqueued")

        def failing_agent(_kind: str, _prompt: str) -> dict:
            raise RuntimeError("simulated CLI crash")

        fail_res = knowledge_worker.process_once(
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
            mode="distill",
            agent_runner=failing_agent,
            max_attempts=1,
        )
        self.assertEqual(len(fail_res["errors"]), 1)
        st = queue_status(knowledge_home=self.home)
        self.assertEqual(st["queue"]["distill"]["failed"], 1)

        con = connect_online_db(self.home)
        try:
            con.execute(
                "UPDATE event_queue SET status='processing', lease_until='2020-01-01T00:00:00Z' WHERE event_id=?",
                (em["event_id"],),
            )
            con.commit()
        finally:
            con.close()

        captured_payloads: list[dict] = []

        def recovering_agent(_kind: str, prompt: str) -> dict:
            event = json.loads(prompt.split("New contribution events:", 1)[1])[0]
            raw = knowledge_worker.extract_json_payload(
                "Here is the output:\n```json\n"
                + json.dumps(
                    {
                        "entries": [
                            {
                                "contribution_kind": "observation",
                                "title": "Deep metric test",
                                "observed_fact": "p99_ms=18.4 verified on c500.",
                                "hypothesis": "Keep config.",
                                "platform": "c500",
                                "framework": "sglang",
                                "source_event_ids": [event["event_id"]],
                            }
                        ]
                    }
                )
                + "\n```"
            )
            captured_payloads.append({"prompt": prompt})
            return raw

        rec = knowledge_worker.process_once(
            knowledge_root=REPO_ROOT, knowledge_home=self.home, mode="distill", agent_runner=recovering_agent
        )
        self.assertEqual(rec["distilled"], 1)
        self.assertIn("18.4", captured_payloads[0]["prompt"])
        self.assertNotIn("sk-secret123456", captured_payloads[0]["prompt"])
        self.assertIn("<REDACTED>", captured_payloads[0]["prompt"])

        old_entry = get_entry(rec["distilled_entry_ids"][0], knowledge_home=self.home)
        old_id = old_entry["entry_id"]
        curate_online_entry(old_id, "supersede", actor="agent:claude", rationale="old", knowledge_home=self.home)
        v2 = upsert_entry(
            knowledge_key="inference:deep-test:c500",
            comparison_id="cmp-v2",
            domain="inference",
            technology="sglang",
            contribution_kind=old_entry["contribution_kind"],
            title="Deep metric test",
            observed_fact="Re-verified on newer SDK: p99_ms=15.0.",
            platform=old_entry["platform"],
            framework=old_entry["framework"],
            strategy=old_entry["strategy"],
            knowledge_home=self.home,
        )
        self.assertEqual(v2["entry_id"], f"{old_id}-v2")
        self.assertEqual(v2["status"], "active")
        self.assertEqual(get_entry(old_id, knowledge_home=self.home)["status"], "superseded")

        import sys

        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import helpers as H

        fixture_root = self.tmp / "real_card_kb"
        H.synthetic_repo(fixture_root)
        target_card = "metax/maca/guides/observations/c500-mcoplib-rmsnorm-bf16"
        source_card = REPO_ROOT / "knowledge" / f"{target_card}.md"
        card_path = fixture_root / "knowledge" / f"{target_card}.md"
        card_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_card, card_path)
        evidence_dir = "sources/evidence/c500-mcoplib-rmsnorm-rope-20261218"
        shutil.copytree(REPO_ROOT / evidence_dir, fixture_root / evidence_dir)
        dep = deprecate_offline_card(
            fixture_root,
            target_card,
            reason="Simulated deprecation audit test",
            actor="agent:claude",
            knowledge_home=self.home,
        )
        self.assertEqual(dep["card_id"], target_card)
        self.assertTrue(Path(dep["audit"]["archive_file"]).is_file())
        audit_record = json.loads(
            Path(dep["audit"]["archive_file"]).read_text(encoding="utf-8")
        )
        self.assertEqual(
            (audit_record["target_id"], audit_record["action"]),
            (target_card, "deprecate"),
        )
        self.assertEqual(
            audit_record["before_snapshot"], source_card.read_text(encoding="utf-8")
        )
        updated = card_path.read_text(encoding="utf-8")
        self.assertIn("status: deprecated", updated)
        self.assertIn("deprecated_reason: Simulated deprecation audit test", updated)
        self.assertTrue(Path(dep["daily_log"]).is_file())
        H.sync(fixture_root)
        lint_res = lint_repo(fixture_root)
        self.assertEqual(lint_res, [], f"Minimal real-card fixture failed lint_repo: {lint_res}")
        idx_res = build_index(fixture_root)
        self.assertTrue(idx_res.get("fingerprint"))
        self.assertEqual(idx_res["card_count"], 1)
        con = sqlite3.connect(idx_res["path"])
        try:
            indexed_cards = con.execute("SELECT id, status FROM cards").fetchall()
        finally:
            con.close()
        self.assertEqual(indexed_cards, [(target_card, "deprecated")])


    def test_wave1_event_security_single_string_falsy_sanitize_and_paths(self) -> None:
        import os

        spec = {
            "schema_version": "metax.subscription.v1",
            "flow_id": "wave1-sec",
            "domain": "inference",
            "technology": "vllm",
            "stages": [
                {
                    "id": "done",
                    "artifacts": [{"name": "obs", "path": "obs.json", "format": "json", "required": True}],
                    "extract": {
                        "profile": "general",
                        "mapping": {
                            "summary": ["obs.empty", "obs.real"],
                            "empty_val": "obs.empty",
                            "flag": "obs.flag",
                            "count": "obs.count",
                            "workload": "obs.workload",
                            "comparison_group": "obs.workload",
                            "knowledge_key_fields": "obs.workload",
                        },
                    },
                    "contribute": [],
                }
            ],
        }
        normalized = validate_subscription(dict(spec))
        mapping = normalized["stages"][0]["extract"]["mapping"]
        self.assertEqual(mapping["comparison_group"], ["obs.workload"])
        self.assertEqual(mapping["knowledge_key_fields"], ["obs.workload"])
        bad_root = json.loads(json.dumps(spec))
        bad_root["stages"][0]["extract"]["mapping"]["summary"] = "bogus.path"
        with self.assertRaises(KnowledgeError):
            validate_subscription(bad_root)

        sub_path = self.tmp / "wave1-sec.yaml"
        sub_path.write_text(json.dumps(spec), encoding="utf-8")
        work = self.tmp / "sec-work"
        work.mkdir()
        (work / "obs.json").write_text(
            json.dumps({"empty": "", "real": "fallback-ok", "flag": False, "count": 0, "workload": "alpha"}),
            encoding="utf-8",
        )
        em = emit_stage(
            "wave1-sec",
            "done",
            work,
            run_id="r1",
            subscription_path=sub_path,
            knowledge_home=self.home,
            context={"environment": {"platform": "c500"}},
        )
        self.assertEqual(em["status"], "enqueued")
        self.assertFalse(em["comparison_id"].startswith("cmp-isolated-"))
        self.assertEqual(em["knowledge_key"], "inference:alpha")
        state = task_state(em["event_id"], knowledge_home=self.home)
        self.assertEqual(state["payload"]["data"]["summary"], "fallback-ok")
        self.assertIs(state["payload"]["data"]["flag"], False)
        self.assertEqual(state["payload"]["data"]["count"], 0)
        self.assertEqual(state["payload"]["contribute"], [])

        # Sensitive value must be sanitized before comparison_id/knowledge_key are built.
        secret_path = "/" + "home" + "/alice/secret-workload"
        (work / "obs.json").write_text(
            json.dumps({"empty": "", "real": "ok", "flag": False, "count": 0, "workload": secret_path}),
            encoding="utf-8",
        )
        em2 = emit_stage(
            "wave1-sec",
            "done",
            work,
            run_id="r2",
            subscription_path=sub_path,
            knowledge_home=self.home,
            context={"environment": {"platform": "c500"}},
        )
        home_prefix = "/" + "home/"
        self.assertNotIn(home_prefix, em2["comparison_id"])
        self.assertNotIn(home_prefix, em2["knowledge_key"])
        self.assertNotIn("alice", em2["knowledge_key"])
        state2 = task_state(em2["event_id"], knowledge_home=self.home)
        self.assertNotIn("alice", json.dumps(state2["payload"], ensure_ascii=False))

        # Explicit artifact path mismatch must not fall back to bare filename.
        other = work / "other"
        other.mkdir()
        (other / "obs.json").write_text(json.dumps({"workload": "wrong"}), encoding="utf-8")
        with self.assertRaises(KnowledgeError):
            emit_stage(
                "wave1-sec",
                "done",
                work,
                run_id="explicit-path",
                subscription_path=sub_path,
                knowledge_home=self.home,
                artifacts=[{"path": "other/obs.json", "format": "json", "content": {"workload": "wrong"}}],
                best_effort=False,
            )

        # Glob-discovered symlink escape is rejected.
        sym_work = self.tmp / "sym-work"
        sym_work.mkdir()
        outside = self.tmp / "outside-secret.json"
        outside.write_text(json.dumps({"workload": "secret"}), encoding="utf-8")
        os.symlink(outside, sym_work / "obs.json")
        sym_res = emit_stage(
            "wave1-sec",
            "done",
            sym_work,
            run_id="sym",
            subscription_path=sub_path,
            knowledge_home=self.home,
            best_effort=True,
        )
        self.assertEqual(sym_res["status"], "error")
        self.assertIn("symlink", sym_res["error"])

        # flow_id traversal and subscription symlink escape are rejected.
        with self.assertRaises(KnowledgeError):
            from metax_knowledge.events import load_subscription

            load_subscription("../escape", knowledge_root=REPO_ROOT)
        fake_root = self.tmp / "fake-kb-sub"
        sub_dir = fake_root / "governance" / "subscriptions"
        sub_dir.mkdir(parents=True)
        outside_sub = self.tmp / "outside-sub.yaml"
        outside_sub.write_text(json.dumps({**spec, "flow_id": "escape"}), encoding="utf-8")
        os.symlink(outside_sub, sub_dir / "escape.yaml")
        with self.assertRaises(KnowledgeError):
            load_subscription("escape", knowledge_root=fake_root)

        missing = self.tmp / "queue-status-missing"
        self.assertEqual(queue_status(knowledge_home=missing)["curation_audits"], 0)
        self.assertFalse(missing.exists())

    def test_wave1_queue_corrupt_json_and_exhausted_lease(self) -> None:
        home = self.tmp / "q-reliable"
        con = connect_online_db(home)
        now = "2026-01-01T00:00:00Z"
        try:
            for event_id, status, attempts, max_attempts, payload, lease in [
                ("evt-corrupt", "queued", 0, 3, "not-json", None),
                ("evt-expired", "processing", 2, 2, "{}", "2020-01-01T00:00:00Z"),
                ("evt-healthy", "queued", 0, 3, '{"ok": true}', None),
            ]:
                con.execute(
                    """
                    INSERT INTO event_queue (
                        task_kind, event_id, flow_id, run_id, stage_id,
                        comparison_id, knowledge_key, profile, status,
                        payload_json, evidence_json, attempts, lease_until,
                        max_attempts, created_at, updated_at
                    ) VALUES ('curate', ?, 'curation', 'r', 'sig', 'cmp', 'key', 'general', ?, ?, '[]', ?, ?, ?, ?, ?)
                    """,
                    (event_id, status, payload, attempts, lease, max_attempts, now, now),
                )
            con.commit()
        finally:
            con.close()
        claimed = claim_batch(limit=1, knowledge_home=home)
        self.assertEqual([c["event_id"] for c in claimed], ["evt-healthy"])
        con = connect_online_db(home)
        try:
            rows = {
                r["event_id"]: dict(r)
                for r in con.execute("SELECT event_id, status, error_message FROM event_queue").fetchall()
            }
        finally:
            con.close()
        self.assertEqual(rows["evt-corrupt"]["status"], "failed")
        self.assertEqual(rows["evt-corrupt"]["error_message"], "corrupt_json_payload")
        self.assertEqual(rows["evt-expired"]["status"], "failed")
        self.assertEqual(rows["evt-expired"]["error_message"], "max_attempts_exhausted")

    def test_wave1_same_instance_change_supersedes_and_pending_review(self) -> None:
        spec = {
            "schema_version": "metax.subscription.v1",
            "flow_id": "wave1-instance",
            "domain": "kernel",
            "technology": "maca",
            "stages": [
                {
                    "id": "done",
                    "artifacts": [{"name": "out", "path": "out.json", "format": "json", "required": True}],
                    "extract": {"profile": "general", "mapping": {"metrics": "out.metrics"}},
                    "contribute": ["observation"],
                }
            ],
        }
        sub_path = self.tmp / "wave1-instance.yaml"
        sub_path.write_text(json.dumps(spec), encoding="utf-8")
        work = self.tmp / "inst-work"
        work.mkdir()
        (work / "out.json").write_text(json.dumps({"metrics": {"v": 1}}), encoding="utf-8")
        e1 = emit_stage(
            "wave1-instance", "done", work, run_id="run",
            subscription_path=sub_path, knowledge_home=self.home,
            instance={"trial_id": "trial-1"},
        )
        entry = upsert_entry(
            knowledge_key=e1["knowledge_key"],
            comparison_id=e1["comparison_id"],
            domain="kernel",
            technology="maca",
            contribution_kind="observation",
            title="Instance observation",
            observed_fact="v=1",
            evidence_refs=[{"name": "out", "rel_path": "out.json", "sha256": "a" * 64}],
            source_event_ids=[e1["event_id"]],
            knowledge_home=self.home,
        )
        (work / "out.json").write_text(json.dumps({"metrics": {"v": 2}}), encoding="utf-8")
        e2 = emit_stage(
            "wave1-instance", "done", work, run_id="run",
            subscription_path=sub_path, knowledge_home=self.home,
            instance={"trial_id": "trial-1"},
        )
        self.assertEqual(e2["supersedes_event_id"], e1["event_id"])
        state2 = task_state(e2["event_id"], knowledge_home=self.home)
        self.assertEqual(state2["supersedes_event_id"], e1["event_id"])
        self.assertEqual(state2["instance_json"], '{"trial_id":"trial-1"}')
        self.assertTrue(state2["artifact_digest"])
        updated = get_entry(entry["entry_id"], knowledge_home=self.home)
        self.assertEqual(updated["status"], "pending_review")
        self.assertEqual(updated["review_status"], "needs_review")
        # A different trial identity is not a revision of trial-1.
        (work / "out.json").write_text(json.dumps({"metrics": {"v": 3}}), encoding="utf-8")
        e3 = emit_stage(
            "wave1-instance", "done", work, run_id="run",
            subscription_path=sub_path, knowledge_home=self.home,
            instance={"trial_id": "trial-2"},
        )
        self.assertIsNone(e3["supersedes_event_id"])
        # approve only works for pending_review, never resurrects withdrawn/rejected.
        approved = curate_online_entry(
            entry["entry_id"], "approve", actor="human:t", rationale="ok",
            knowledge_home=self.home,
        )
        self.assertEqual(approved["entry"]["status"], "active")
        with self.assertRaises(KnowledgeError):
            curate_online_entry(
                entry["entry_id"], "approve", actor="human:t", rationale="again",
                knowledge_home=self.home,
            )

    def test_wave1_upsert_resurrection_strip_version_reuse_and_idempotent(self) -> None:
        def create(key: str, event_id: str, title: str = "Entry") -> dict:
            return upsert_entry(
                knowledge_key=f"inference:{key}:c500",
                comparison_id=f"cmp-{key}",
                domain="inference",
                technology="vllm",
                contribution_kind="failure",
                title=title,
                observed_fact="fact",
                platform="c500",
                framework="vllm",
                evidence_refs=[{"name": "e", "rel_path": "e.json", "sha256": "b" * 64}],
                source_event_ids=[event_id],
                knowledge_home=self.home,
            )

        base = create("mixed", "evt-old-bad")
        curate_online_entry(
            base["entry_id"], "reject", actor="human:t", rationale="bad",
            knowledge_home=self.home,
        )
        fresh = upsert_entry(
            knowledge_key="inference:mixed:c500",
            comparison_id="cmp-mixed-new",
            domain="inference",
            technology="vllm",
            contribution_kind="failure",
            title="Fresh mixed",
            observed_fact="new fact",
            platform="c500",
            framework="vllm",
            evidence_refs=[{"name": "e2", "rel_path": "e2.json", "sha256": "c" * 64}],
            source_event_ids=["evt-old-bad", "evt-new-good"],
            knowledge_home=self.home,
        )
        self.assertEqual(fresh["status"], "active")
        self.assertEqual(fresh["source_event_ids"], ["evt-new-good"])
        self.assertEqual(fresh["stripped_source_event_ids"], ["evt-old-bad"])
        self.assertEqual(get_entry(base["entry_id"], knowledge_home=self.home)["status"], "rejected")

        # Cross-entry: an archived event on another logical base must not block this entry.
        other = create("other-base", "evt-cross-shared")
        curate_online_entry(
            other["entry_id"], "reject", actor="human:t", rationale="bad other",
            knowledge_home=self.home,
        )
        cross = upsert_entry(
            knowledge_key="inference:cross-target:c500",
            comparison_id="cmp-cross",
            domain="inference",
            technology="vllm",
            contribution_kind="failure",
            title="Cross target",
            observed_fact="fact",
            platform="c500",
            framework="vllm",
            evidence_refs=[{"name": "e", "rel_path": "e.json", "sha256": "b" * 64}],
            source_event_ids=["evt-cross-shared"],
            knowledge_home=self.home,
        )
        self.assertEqual(cross["status"], "active")

        # Reuse existing active version row rather than minting -v3/-v4 duplicates.
        ver_base = create("version", "evt-v1")
        curate_online_entry(
            ver_base["entry_id"], "supersede", actor="human:t", rationale="new",
            knowledge_home=self.home,
        )
        v2 = upsert_entry(
            knowledge_key="inference:version:c500",
            comparison_id="cmp-v2",
            domain="inference",
            technology="vllm",
            contribution_kind="failure",
            title="v2",
            observed_fact="v2 fact",
            platform="c500",
            framework="vllm",
            evidence_refs=[{"name": "e", "rel_path": "e.json", "sha256": "b" * 64}],
            source_event_ids=["evt-v2"],
            knowledge_home=self.home,
        )
        self.assertEqual(v2["entry_id"], f"{ver_base['entry_id']}-v2")
        v2_again = upsert_entry(
            knowledge_key="inference:version:c500",
            comparison_id="cmp-v3",
            domain="inference",
            technology="vllm",
            contribution_kind="failure",
            title="v2 updated",
            observed_fact="v3 fact",
            platform="c500",
            framework="vllm",
            evidence_refs=[{"name": "e3", "rel_path": "e3.json", "sha256": "d" * 64}],
            source_event_ids=["evt-v3"],
            knowledge_home=self.home,
        )
        self.assertEqual(v2_again["entry_id"], v2["entry_id"])
        active_versions = [
            e for e in list_entries(status="active", knowledge_key="inference:version:c500", knowledge_home=self.home)
        ]
        self.assertEqual([e["entry_id"] for e in active_versions], [v2["entry_id"]])

        # Idempotent re-upsert with identical events/core fields does not bump revision.
        idem = create("idem", "evt-idem", "Same title")
        same_args = dict(
            knowledge_key="inference:idem:c500",
            comparison_id="cmp-idem",
            domain="inference",
            technology="vllm",
            contribution_kind="failure",
            title="Same title",
            observed_fact="fact",
            platform="c500",
            framework="vllm",
            evidence_refs=[{"name": "e", "rel_path": "e.json", "sha256": "b" * 64}],
            source_event_ids=["evt-idem"],
            knowledge_home=self.home,
        )
        again = upsert_entry(**same_args)
        self.assertEqual(again["revision"], idem["revision"])
        changed = upsert_entry(**{**same_args, "title": "Changed title"})
        self.assertEqual(changed["revision"], idem["revision"] + 1)

    def test_wave1_online_strict_scope_case_budget_and_cli_access(self) -> None:
        opt = upsert_entry(
            knowledge_key="Inference:StrictCase",
            comparison_id="cmp-opt",
            domain="inference",
            technology="vllm",
            contribution_kind="optimization",
            title="strict marker opt",
            observed_fact="strict marker observation.",
            framework=None,
            knowledge_home=self.home,
        )
        obs = upsert_entry(
            knowledge_key="inference:strictcase",
            comparison_id="cmp-obs",
            domain="inference",
            technology="vllm",
            contribution_kind="observation",
            title="strict marker obs",
            observed_fact="strict marker observation.",
            framework=None,
            knowledge_home=self.home,
        )
        hits = search_online("strict marker", platform="c500", knowledge_home=self.home)
        self.assertEqual([h["entry_id"] for h in hits], [obs["entry_id"]])
        self.assertEqual(search_online(None, knowledge_key="INFERENCE:STRICTCASE", knowledge_home=self.home)[0]["entry_id"] in {opt["entry_id"], obs["entry_id"]}, True)
        # Explicit framework filters are strict for NULL framework rows.
        self.assertEqual(search_online("strict marker", framework="vllm", knowledge_home=self.home), [])
        # Oversized item 0 must not hide a smaller item behind it.
        selected_off, selected_on, budget = _apply_result_budget(
            [
                {"layer": "offline", "id": "huge", "pad": "x" * 1000},
                {"layer": "offline", "id": "small", "pad": "y"},
            ],
            [],
            limit=1,
            max_total_chars=120,
        )
        self.assertEqual([i["id"] for i in selected_off], ["small"])
        self.assertEqual(selected_on, [])
        self.assertTrue(budget["truncated"])

        import contextlib
        import io
        import knowledge_query

        buf = io.StringIO()
        with mock.patch.object(knowledge_query, "resolve_knowledge_root", side_effect=AssertionError("root resolved")):
            with contextlib.redirect_stdout(buf):
                rc = knowledge_query.main(
                    [
                        "unified",
                        "strict marker",
                        "--no-offline",
                        "--knowledge-home",
                        str(self.home),
                        "--json",
                    ]
                )
        self.assertEqual(rc, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["data"]["budget"]["max_total_chars"], 12000)
        self.assertEqual(payload["data"]["counts"]["online"], 2)

        # --no-online must not open Online DB at all (including exclusions).
        buf2 = io.StringIO()
        with mock.patch("metax_knowledge.online.open_online_db_readonly", side_effect=AssertionError("online opened")):
            with contextlib.redirect_stdout(buf2):
                rc2 = knowledge_query.main(
                    [
                        "unified",
                        "anything",
                        "--no-online",
                        "--knowledge-home",
                        str(self.home),
                        "--json",
                    ]
                )
        self.assertEqual(rc2, 0)
        out2 = json.loads(buf2.getvalue())["data"]
        self.assertEqual(out2["online"], [])

    def test_wave1_evidence_all_kinds_metrics_and_60_cases(self) -> None:
        from metax_knowledge.evidence import derive_verification, validate_candidate

        def base_event(eid: str, contributes, data, comparison_id="cmp-good"):
            return {
                "event_id": eid,
                "flow_id": "wave1",
                "stage_id": "done",
                "domain": "inference",
                "technology": "vllm",
                "comparison_id": comparison_id,
                "knowledge_key": "inference:wave1:c500",
                "contribute": contributes,
                "data": data,
                "evidence_refs": [{"name": "ev", "rel_path": "ev.json", "sha256": "a" * 64}],
            }

        def candidate(kind: str, ids, fact="Verified claim."):
            return {"contribution_kind": kind, "title": "t", "observed_fact": fact, "source_event_ids": ids}

        passed_data = {"verification": {"verdict": "pass", "exact": True}, "comparison": 1.5, "metrics": {}, "baseline": {}}
        isolated = base_event("evt-iso", ["optimization"], passed_data, comparison_id="cmp-isolated-abc")
        rec, reason = validate_candidate(candidate("optimization", ["evt-iso"]), {"evt-iso": isolated})
        self.assertIsNone(rec)
        self.assertIn("isolated", reason)

        good = base_event("evt-good", ["optimization"], passed_data, comparison_id="cmp-1")
        bad_iso = base_event("evt-second-bad", ["optimization"], passed_data, comparison_id="cmp-isolated-2")
        rec, reason = validate_candidate(
            candidate("optimization", ["evt-good", "evt-second-bad"]),
            {"evt-good": good, "evt-second-bad": bad_iso},
        )
        self.assertIsNone(rec)
        self.assertIn("isolated", reason)

        # failure/hypothesis_refuted require actual failure evidence.
        passing_event = base_event("evt-pass-f", ["failure", "hypothesis_refuted"], passed_data)
        for kind in ("failure", "hypothesis_refuted"):
            rec, reason = validate_candidate(candidate(kind, ["evt-pass-f"]), {"evt-pass-f": passing_event})
            self.assertIsNone(rec)
            self.assertIn("requires_failure_evidence", reason)
        failing_event = base_event(
            "evt-fail",
            ["failure", "hypothesis_refuted"],
            {"verification": {"verdict": "reject", "exact": False}, "comparison": 0.5, "metrics": {}},
        )
        for kind in ("failure", "hypothesis_refuted"):
            rec, reason = validate_candidate(candidate(kind, ["evt-fail"]), {"evt-fail": failing_event})
            self.assertIsNotNone(rec, reason)

        # hardware_fact/constraint verdict allowlist and observation gates.
        for kind in ("hardware_fact", "constraint"):
            for bad_verdict in (None, "incomplete", "cancelled", "skipped", "stop", "escalate", "error", "timeout"):
                data = {"verification": {"verdict": bad_verdict} if bad_verdict is not None else {}, "metrics": {}}
                ev = base_event(f"evt-{kind}-{bad_verdict}", [kind], data)
                rec, reason = validate_candidate(candidate(kind, [ev["event_id"]]), {ev["event_id"]: ev})
                self.assertIsNone(rec, f"{kind} should reject {bad_verdict}")
                self.assertTrue(reason.startswith("evidence_gate:"))
            ok_ev = base_event(
                f"evt-{kind}-ok",
                [kind],
                {"verification": {"verdict": "verified", "exact": True}, "metrics": {}},
            )
            rec, reason = validate_candidate(candidate(kind, [ok_ev["event_id"]]), {ok_ev["event_id"]: ok_ev})
            self.assertIsNotNone(rec, reason)
        for kind in ("observation", "api_behavior", "env_behavior"):
            for state in ("cancelled", "skipped"):
                ev = base_event(
                    f"evt-{kind}-{state}", [kind],
                    {"verification": {"verdict": state}, "metrics": {}},
                )
                rec, reason = validate_candidate(candidate(kind, [ev["event_id"]]), {ev["event_id"]: ev})
                self.assertIsNone(rec)
            empty_ev = base_event(f"evt-{kind}-empty", [kind], {"verification": {"verdict": "pass"}, "metrics": {}})
            empty_ev["evidence_refs"] = []
            rec, reason = validate_candidate(candidate(kind, [empty_ev["event_id"]]), {empty_ev["event_id"]: empty_ev})
            self.assertIsNone(rec)
            ok_obs = base_event(f"evt-{kind}-ok", [kind], {"verification": {"verdict": "pass"}, "metrics": {}})
            rec, reason = validate_candidate(candidate(kind, [ok_obs["event_id"]]), {ok_obs["event_id"]: ok_obs})
            self.assertIsNotNone(rec, reason)

        # Lower-is-better metric speedup direction and cross-metric division rejection.
        lat_reg = base_event(
            "evt-lat-reg", ["optimization"],
            {"verification": {"verdict": "pass", "exact": True}, "metrics": {"latency_ms": 200.0}, "baseline": {"latency_ms": 100.0}},
        )
        rec, reason = validate_candidate(candidate("optimization", ["evt-lat-reg"]), {"evt-lat-reg": lat_reg})
        self.assertIsNone(rec)
        self.assertIn("no_verified_gain", reason)
        lat_ok = base_event(
            "evt-lat-ok", ["optimization"],
            {"verification": {"verdict": "pass", "exact": True}, "metrics": {"latency_ms": 50.0}, "baseline": {"latency_ms": 100.0}},
        )
        rec, reason = validate_candidate(candidate("optimization", ["evt-lat-ok"]), {"evt-lat-ok": lat_ok})
        self.assertIsNotNone(rec, reason)
        self.assertEqual(rec["metrics"]["verification"]["speedup"], 2.0)
        cross = base_event(
            "evt-cross-metric", ["optimization"],
            {"verification": {"verdict": "pass", "exact": True}, "metrics": {"elapsed": 0.9}, "baseline": {"throughput": 100.0}, "comparison": 1.5},
        )
        rec, reason = validate_candidate(candidate("optimization", ["evt-cross-metric"]), {"evt-cross-metric": cross})
        self.assertIsNone(rec)
        self.assertIn("comparison_metric_mismatch", reason)

        # 60-case AKH failing case #55 must preserve every case and stay exact=False.
        cases = [{"id": f"case-{i}", "correct": i != 54} for i in range(60)]
        akh = base_event(
            "evt-akh60", ["optimization"],
            {"verification": {"approved": True, "issues": []}, "metrics": {"cases": cases}, "comparison": 1.5, "accepted": True},
        )
        facts = derive_verification(akh)
        self.assertEqual(facts["exact"], False)
        rec, reason = validate_candidate(candidate("optimization", ["evt-akh60"]), {"evt-akh60": akh})
        self.assertIsNone(rec)
        self.assertIn("optimization_requires_verified_comparison", reason)

        # End-to-end emit must not truncate the cases list before evidence gating.
        spec = {
            "schema_version": "metax.subscription.v1",
            "flow_id": "wave1-akh",
            "domain": "kernel",
            "technology": "maca",
            "stages": [
                {
                    "id": "done",
                    "artifacts": [{"name": "out", "path": "out.json", "format": "json", "required": True}],
                    "extract": {
                        "profile": "general",
                        "mapping": {
                            "metrics": "out.metrics",
                            "verification": "out.verification",
                            "comparison": "out.comparison",
                            "accepted": "out.accepted",
                            "comparison_group": "out.operator",
                            "knowledge_key_fields": "out.operator",
                        },
                    },
                    "contribute": ["optimization"],
                }
            ],
        }
        sub_path = self.tmp / "wave1-akh.yaml"
        sub_path.write_text(json.dumps(spec), encoding="utf-8")
        work = self.tmp / "akh-work"
        work.mkdir()
        (work / "out.json").write_text(
            json.dumps({"metrics": {"cases": cases}, "verification": {"approved": True}, "comparison": 1.5, "accepted": True, "operator": "gemm"}),
            encoding="utf-8",
        )
        em = emit_stage(
            "wave1-akh", "done", work, run_id="akh",
            subscription_path=sub_path, knowledge_home=self.home,
        )
        event = task_state(em["event_id"], knowledge_home=self.home)["payload"]
        self.assertEqual(len(event["data"]["metrics"]["cases"]), 60)
        rec, reason = validate_candidate(
            candidate("optimization", [em["event_id"]]),
            {em["event_id"]: event},
        )
        self.assertIsNone(rec)
        self.assertIn("correctness_failed", reason)

    def test_wave1_worker_supersede_enqueue_isolation_json_and_daemon(self) -> None:
        # LLM supersede_online must enqueue a curate task, not mutate the entry directly.
        entry = upsert_entry(
            knowledge_key="inference:super:c500",
            comparison_id="cmp-super",
            domain="inference",
            technology="vllm",
            contribution_kind="failure",
            title="supersede target",
            observed_fact="fact",
            platform="c500",
            framework="vllm",
            evidence_refs=[{"name": "e", "rel_path": "e.json", "sha256": "a" * 64}],
            source_event_ids=["evt-super"],
            knowledge_home=self.home,
        )
        work = self.tmp / "super-work"
        work.mkdir()
        (work / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=1, candidate_exact=False)), encoding="utf-8"
        )
        em = self._emit_recipe(work, run_id="super-run", round_no=1)

        def super_agent(_kind, _prompt):
            return {
                "entries": [],
                "supersede_online": [
                    {"entry_id": entry["entry_id"], "reason": "newer observation"}
                ],
            }

        res = knowledge_worker.process_once(
            knowledge_root=REPO_ROOT, knowledge_home=self.home, mode="distill",
            agent_runner=super_agent,
        )
        self.assertEqual(res["distilled"], 0)
        self.assertEqual(get_entry(entry["entry_id"], knowledge_home=self.home)["status"], "active")
        con = connect_online_db(self.home)
        try:
            rows = con.execute(
                "SELECT event_id, status, payload_json FROM event_queue WHERE task_kind = 'curate'"
            ).fetchall()
        finally:
            con.close()
        self.assertTrue(any("supersede_online" in row["payload_json"] for row in rows))
        self.assertEqual(task_state(em["event_id"], knowledge_home=self.home)["status"], "done")

        # One failing record must not roll back healthy siblings in the same comparison group.
        work2 = self.tmp / "isolate-work"
        work2.mkdir()
        (work2 / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=2, candidate_exact=False)), encoding="utf-8"
        )
        self._emit_recipe(work2, run_id="isolate-run", round_no=2)

        def two_agent(_kind, prompt):
            event = json.loads(prompt.split("New contribution events:", 1)[1])[0]
            return {
                "entries": [
                    {
                        "contribution_kind": "failure",
                        "title": "bad sibling",
                        "observed_fact": "bad sibling fact",
                        "source_event_ids": [event["event_id"]],
                    },
                    {
                        "contribution_kind": "failure",
                        "title": "good sibling",
                        "observed_fact": "good sibling fact",
                        "source_event_ids": [event["event_id"]],
                    },
                ]
            }

        original_upsert = knowledge_worker.upsert_entry

        def flaky_upsert(**kwargs):
            if kwargs.get("title") == "bad sibling":
                raise RuntimeError("bad sibling db error")
            return original_upsert(**kwargs)

        with mock.patch.object(knowledge_worker, "upsert_entry", side_effect=flaky_upsert):
            isolated = knowledge_worker.process_once(
                knowledge_root=REPO_ROOT, knowledge_home=self.home, mode="distill",
                agent_runner=two_agent,
            )
        self.assertEqual(isolated["distilled"], 1)
        self.assertTrue(any("upsert_error" in r["reason"] for r in isolated["rejections"]))
        self.assertTrue(any(e["title"] == "good sibling" for e in list_entries(knowledge_home=self.home)))

        # Multiple fenced blocks: pick the payload block rather than unrelated/invalid earlier fence.
        raw = (
            "notes\n```json\nnot-json\n```\n"
            "```json\n{\"sample\": 1}\n```\n"
            "```json\n{\"entries\": [{\"title\": \"ok\"}]}\n```\n"
        )
        parsed = knowledge_worker.extract_json_payload(raw)
        self.assertIn("entries", parsed)

        # Daemon loop catches transient exceptions and logs to stderr.
        import contextlib
        import io

        err = io.StringIO()
        with mock.patch.object(knowledge_worker, "process_once", side_effect=[RuntimeError("boom"), KeyboardInterrupt()]), \
                mock.patch.object(knowledge_worker.time, "sleep", return_value=None):
            with contextlib.redirect_stderr(err):
                with self.assertRaises(KeyboardInterrupt):
                    knowledge_worker.main(["--daemon", "--knowledge-home", str(self.home)])
        self.assertIn("boom", err.getvalue())

    def test_ponytail_review_regressions_scope_evidence_counterexamples_and_reemit(self) -> None:
        from metax_knowledge.evidence import derive_verification, validate_candidate
        from metax_knowledge.scope import canonical_scope_value, normalize_scope

        # 1. Nested environment/scope dicts are flattened, never dropped to global {}.
        self.assertEqual(
            normalize_scope({"environment": {"platform": "C500", "branch": "Release/v0.5.22"}}),
            {"platform": "c500", "branch": "v0522"},
        )
        self.assertEqual(canonical_scope_value("branch", "Release/v0.5.22"), "v0522")

        # 2. Evidence gate: p99_ms regression, batch_size fallback, NaN/Inf, 3% regression tolerance,
        # and conflicting exact/cases signals must all fail optimization verification.
        v_p99 = derive_verification(
            {
                "data": {
                    "verification": {"verdict": "pass", "exact": True},
                    "baseline": {"p99_ms": 100.0},
                    "metrics": {"p99_ms": 200.0},
                }
            }
        )
        self.assertFalse(v_p99["passed"])
        self.assertIn("no_verified_gain", v_p99["reasons"])

        v_batch = derive_verification(
            {
                "data": {
                    "verification": {"verdict": "pass", "exact": True},
                    "baseline": {"batch_size": 16, "p50_ms": 100.0},
                    "metrics": {"batch_size": 32, "p50_ms": 120.0},
                }
            }
        )
        self.assertFalse(v_batch["passed"])

        v_reg = derive_verification(
            {
                "data": {
                    "verification": {"verdict": "pass", "exact": True},
                    "baseline": {"throughput": 100.0},
                    "metrics": {"throughput": 97.0},
                    "comparison": {"speedup": 1.02},
                }
            }
        )
        self.assertFalse(v_reg["passed"])
        self.assertIn("no_verified_gain", v_reg["reasons"])

        v_nan = derive_verification(
            {
                "data": {
                    "verification": {"verdict": "pass", "exact": True},
                    "baseline": {"throughput": float("nan")},
                    "metrics": {"throughput": 120.0},
                    "comparison": float("inf"),
                }
            }
        )
        self.assertFalse(v_nan["passed"])

        v_conflict = derive_verification(
            {
                "data": {
                    "verification": {"verdict": "pass", "exact": False},
                    "metrics": {
                        "exact": True,
                        "cases": [{"id": "c1", "correct": False}],
                        "throughput": 150.0,
                    },
                    "baseline": {"throughput": 100.0},
                }
            }
        )
        self.assertFalse(v_conflict["exact"])
        self.assertFalse(v_conflict["passed"])

        # 3. Curated counterexamples survive incremental upsert_entry (and validate_candidate passes None).
        ev = {
            "event_id": "evt-ce-1",
            "flow_id": "recipe-tuning",
            "stage_id": "round_report",
            "domain": "inference",
            "technology": "vllm",
            "comparison_id": "cmp-ce",
            "knowledge_key": "inference:ce:c500",
            "contribute": ["observation"],
            "data": {"environment": {"platform": "c500", "framework": "vllm"}, "metrics": {"tps": 120.0}},
            "evidence_refs": [{"name": "iter", "rel_path": "iter_output.json", "sha256": "b" * 64}],
        }
        rec, reason = validate_candidate(
            {
                "contribution_kind": "observation",
                "title": "ce test",
                "observed_fact": "Observed tps=120.",
                "source_event_ids": ["evt-ce-1"],
            },
            {"evt-ce-1": ev},
        )
        self.assertIsNone(reason)
        self.assertIsNone(rec["counterexamples"])
        created = upsert_entry(
            **{k: rec[k] for k in (
                "knowledge_key", "comparison_id", "domain", "technology", "contribution_kind",
                "title", "observed_fact", "hypothesis", "platform", "sdk", "framework", "branch",
                "strategy", "metrics", "conditions", "evidence_refs", "source_event_ids",
            )},
            counterexamples=["fails when max_num_seqs > 128"],
            knowledge_home=self.home,
        )
        updated = upsert_entry(
            **{k: rec[k] for k in (
                "knowledge_key", "comparison_id", "domain", "technology", "contribution_kind",
                "title", "observed_fact", "hypothesis", "platform", "sdk", "framework", "branch",
                "strategy", "metrics", "conditions", "counterexamples", "evidence_refs", "source_event_ids",
            )},
            knowledge_home=self.home,
        )
        self.assertEqual(updated["entry_id"], created["entry_id"])
        self.assertEqual(updated["counterexamples"], ["fails when max_num_seqs > 128"])

        # 4. Duplicate re-emit after human approve must NOT re-invalidate the approved entry.
        workdir = self.tmp / "reemit_round"
        workdir.mkdir()
        (workdir / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=1, candidate_exact=True)), encoding="utf-8"
        )
        e1 = self._emit_recipe(workdir, run_id="reemit-run", round_no=1)
        derived = upsert_entry(
            knowledge_key="inference:reemit:c500",
            comparison_id="cmp-reemit",
            domain="inference",
            technology="vllm",
            contribution_kind="observation",
            title="reemit entry",
            observed_fact="fact from e1 + other",
            platform="c500",
            framework="vllm",
            source_event_ids=[e1["event_id"], "evt-other"],
            knowledge_home=self.home,
        )
        f2 = _round_fixture(round_no=1, candidate_exact=True)
        f2["nodes"]["evaluate"]["value"]["throughput"] = 155.0
        (workdir / "iter_output.json").write_text(json.dumps(f2), encoding="utf-8")
        e2 = self._emit_recipe(workdir, run_id="reemit-run", round_no=1)
        self.assertEqual(e2["supersedes_event_id"], e1["event_id"])
        self.assertEqual(get_entry(derived["entry_id"], knowledge_home=self.home)["status"], "pending_review")
        curate_online_entry(
            derived["entry_id"], "approve", actor="human", rationale="verified", knowledge_home=self.home
        )
        self.assertEqual(get_entry(derived["entry_id"], knowledge_home=self.home)["status"], "active")
        # Duplicate re-emit of e2 must stay duplicate and leave approved entry active.
        e2_dup = self._emit_recipe(workdir, run_id="reemit-run", round_no=1)
        self.assertEqual(e2_dup["status"], "duplicate")
        self.assertEqual(get_entry(derived["entry_id"], knowledge_home=self.home)["status"], "active")

        # 5. NaN in JSON artifact is rejected cleanly with KnowledgeError.
        nan_dir = self.tmp / "nan_round"
        nan_dir.mkdir()
        (nan_dir / "iter_output.json").write_text('{"x": NaN}', encoding="utf-8")
        with self.assertRaises(KnowledgeError) as cm:
            emit_stage(
                "recipe-tuning", "round_report", nan_dir, run_id="nan-1",
                knowledge_root=REPO_ROOT, knowledge_home=self.home, best_effort=False,
            )
        self.assertEqual(cm.exception.code, "collect.invalid_json")

    def test_independent_review_m1_m2_m3_m4_and_s2_regressions(self) -> None:
        from metax_knowledge.events import claim_batch, enqueue_curation
        from metax_knowledge.evidence import validate_candidate

        def make_ev(eid: str, data: dict, cmp_id: str = "cmp-rev") -> dict:
            return {
                "event_id": eid,
                "flow_id": "recipe-tuning",
                "stage_id": "round_report",
                "domain": "inference",
                "technology": "vllm",
                "comparison_id": cmp_id,
                "knowledge_key": "inference:demo:c500",
                "contribute": ["optimization", "failure", "observation"],
                "data": data,
                "evidence_refs": [{"name": "iter", "rel_path": "iter_output.json", "sha256": "c" * 64}],
            }

        cand = lambda ids: {
            "contribution_kind": "optimization",
            "title": "opt",
            "observed_fact": "Faster.",
            "source_event_ids": ids,
        }

        # M1.1: metrics.exact=True with failing case followed by incomplete case {}.
        e_m1a = make_ev(
            "evt-m1a",
            {
                "verification": {"verdict": "improved"},
                "baseline": {"throughput": 100.0},
                "metrics": {"throughput": 120.0, "exact": True, "cases": [{"exact": False}, {}]},
            },
        )
        self.assertIsNone(validate_candidate(cand(["evt-m1a"]), {"evt-m1a": e_m1a})[0])

        # M1.2: verification.cases has failing case while metrics.exact=True.
        e_m1b = make_ev(
            "evt-m1b",
            {
                "verification": {"verdict": "improved", "cases": [{"passed": False}]},
                "baseline": {"throughput": 100.0},
                "metrics": {"throughput": 120.0, "exact": True},
            },
        )
        self.assertIsNone(validate_candidate(cand(["evt-m1b"]), {"evt-m1b": e_m1b})[0])

        # M1.3: verdict=improved conflicts with approved=False.
        e_m1c = make_ev(
            "evt-m1c",
            {
                "verification": {"verdict": "improved", "approved": False},
                "baseline": {"throughput": 100.0},
                "metrics": {"throughput": 120.0, "exact": True},
            },
        )
        self.assertIsNone(validate_candidate(cand(["evt-m1c"]), {"evt-m1c": e_m1c})[0])

        # M1.4: JSON overflow 1e309 rejected by emit_stage AND by derive_verification.
        over_dir = self.tmp / "overflow_round"
        over_dir.mkdir()
        (over_dir / "iter_output.json").write_text('{"throughput": 1e309}', encoding="utf-8")
        with self.assertRaises(KnowledgeError) as cm_over:
            emit_stage(
                "recipe-tuning", "round_report", over_dir, run_id="over-1",
                knowledge_root=REPO_ROOT, knowledge_home=self.home, best_effort=False,
            )
        self.assertEqual(cm_over.exception.code, "collect.invalid_json")
        e_m1d = make_ev(
            "evt-m1d",
            {
                "verification": {"verdict": "improved", "exact": True},
                "baseline": {"throughput": 100.0},
                "metrics": {"throughput": float("inf")},
                "comparison": {"speedup": 1.2},
            },
        )
        self.assertIsNone(validate_candidate(cand(["evt-m1d"]), {"evt-m1d": e_m1d})[0])

        # M2: Different baselines cannot be merged into one candidate; different baseline configs
        # get distinct comparison_ids; upsert_entry preserves observations across different baselines.
        e_base60 = make_ev(
            "evt-b60",
            {
                "verification": {"verdict": "improved", "exact": True},
                "baseline": {"throughput": 60.0},
                "metrics": {"throughput": 120.0, "exact": True},
                "configuration": {"max_num_seqs": 32},
            },
            cmp_id="cmp-same",
        )
        e_base100 = make_ev(
            "evt-b100",
            {
                "verification": {"verdict": "improved", "exact": True},
                "baseline": {"throughput": 100.0},
                "metrics": {"throughput": 120.0, "exact": True},
                "configuration": {"max_num_seqs": 32},
            },
            cmp_id="cmp-same",
        )
        rec_mix, reason_mix = validate_candidate(
            cand(["evt-b60", "evt-b100"]), {"evt-b60": e_base60, "evt-b100": e_base100}
        )
        self.assertIsNone(rec_mix)
        self.assertEqual(reason_mix, "cross_event_baseline_conflict")

        up1 = upsert_entry(
            knowledge_key="inference:m2obs:c500",
            comparison_id="cmp-a",
            domain="inference",
            technology="vllm",
            contribution_kind="optimization",
            title="m2 obs",
            observed_fact="Gain 2.0x on baseline 60.",
            platform="c500",
            framework="vllm",
            strategy="cfg-1",
            metrics={"baseline": {"throughput": 60.0}, "verification": {"speedup": 2.0}},
            source_event_ids=["evt-b60"],
            knowledge_home=self.home,
        )
        up2 = upsert_entry(
            knowledge_key="inference:m2obs:c500",
            comparison_id="cmp-b",
            domain="inference",
            technology="vllm",
            contribution_kind="optimization",
            title="m2 obs",
            observed_fact="Gain 1.2x on baseline 100.",
            platform="c500",
            framework="vllm",
            strategy="cfg-1",
            metrics={"baseline": {"throughput": 100.0}, "verification": {"speedup": 1.2}},
            source_event_ids=["evt-b100"],
            knowledge_home=self.home,
        )
        self.assertEqual(up1["entry_id"], up2["entry_id"])
        self.assertEqual(len(up2["conditions"].get("observations") or []), 2)

        # M3: Superseded queued AND in-flight processing old events cannot publish active entries.
        sup_dir = self.tmp / "sup_round"
        sup_dir.mkdir()
        (sup_dir / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=1, candidate_exact=True, candidate_throughput=120.0)),
            encoding="utf-8",
        )
        ev_old = self._emit_recipe(sup_dir, run_id="sup-run-1", round_no=1)
        # Claim old event so it is in-flight 'processing', then emit superseding failure B.
        claimed_old = claim_batch(event_id=ev_old["event_id"], limit=1, knowledge_home=self.home)
        self.assertEqual(len(claimed_old), 1)
        (sup_dir / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=1, candidate_exact=False, candidate_throughput=80.0)),
            encoding="utf-8",
        )
        ev_new = self._emit_recipe(sup_dir, run_id="sup-run-1", round_no=1)
        self.assertEqual(ev_new["supersedes_event_id"], ev_old["event_id"])
        # Now finish processing claimed_old: worker must reject publishing active entry from superseded A.
        res_old = knowledge_worker._process_claimed(
            claimed_old,
            root=REPO_ROOT,
            knowledge_home=self.home,
            agent="claude",
            allow_offline_write=False,
            agent_runner=lambda _k, _p: {
                "entries": [
                    {
                        "contribution_kind": "optimization",
                        "title": "stale opt from A",
                        "observed_fact": "120 tps",
                        "source_event_ids": [ev_old["event_id"]],
                    }
                ]
            },
        )
        self.assertEqual(res_old["distilled"], 0)
        self.assertTrue(any("event_superseded" in r["reason"] for r in res_old["rejections"]))
        self.assertEqual(task_state(ev_old["event_id"], knowledge_home=self.home)["result"]["outcome"], "superseded")

        # Queued old event is immediately marked superseded when newer event arrives.
        sup_dir2 = self.tmp / "sup_round_q"
        sup_dir2.mkdir()
        (sup_dir2 / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=1, candidate_exact=True, candidate_throughput=120.0)),
            encoding="utf-8",
        )
        ev_q1 = self._emit_recipe(sup_dir2, run_id="sup-run-q", round_no=1)
        (sup_dir2 / "iter_output.json").write_text(
            json.dumps(_round_fixture(round_no=1, candidate_exact=False, candidate_throughput=80.0)),
            encoding="utf-8",
        )
        ev_q2 = self._emit_recipe(sup_dir2, run_id="sup-run-q", round_no=1)
        self.assertEqual(task_state(ev_q1["event_id"], knowledge_home=self.home)["status"], "done")
        self.assertEqual(
            task_state(ev_q1["event_id"], knowledge_home=self.home)["result"]["superseded_by"],
            ev_q2["event_id"],
        )

        # M4: Worker cannot update unauthorized entry B, cannot forge metrics/evidence on A,
        # and cannot overwrite a concurrent human revision bump on A.
        entry_a = upsert_entry(
            knowledge_key="inference:m4a:c500",
            comparison_id="cmp-m4a",
            domain="inference",
            technology="vllm",
            contribution_kind="optimization",
            title="Entry A",
            observed_fact="Verified A fact",
            platform="c500",
            framework="vllm",
            metrics={"speedup": 1.15},
            counterexamples=["ce-existing"],
            evidence_refs=[{"name": "ev", "rel_path": "a.json", "sha256": "d" * 64}],
            knowledge_home=self.home,
        )
        entry_b = upsert_entry(
            knowledge_key="inference:m4b:c500",
            comparison_id="cmp-m4b",
            domain="inference",
            technology="vllm",
            contribution_kind="optimization",
            title="Entry B",
            observed_fact="Verified B fact",
            platform="c500",
            framework="vllm",
            metrics={"speedup": 1.10},
            evidence_refs=[{"name": "ev", "rel_path": "b.json", "sha256": "e" * 64}],
            knowledge_home=self.home,
        )
        enqueue_curation(
            "stale", summary="curate only A", target_ids=[entry_a["entry_id"]], knowledge_home=self.home
        )
        m4_res = knowledge_worker.process_once(
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
            mode="curate",
            agent_runner=lambda _k, _p: {
                "online_actions": [
                    {
                        "entry_id": entry_b["entry_id"],
                        "action": "update",
                        "updates": {"metrics": {"speedup": 99}, "evidence_refs": []},
                    },
                    {
                        "entry_id": entry_a["entry_id"],
                        "action": "update",
                        "updates": {"metrics": {"speedup": 99}, "evidence_refs": []},
                    },
                    {
                        "entry_id": entry_a["entry_id"],
                        "action": "update",
                        "updates": {"counterexamples": ["ce-new"]},
                        "rationale": "append new boundary",
                    },
                ]
            },
        )
        err_codes = {e["code"] for e in m4_res["curation_errors"]}
        self.assertIn("curation.target_unauthorized", err_codes)
        self.assertIn("curation.worker_update_forbidden", err_codes)
        # Entry B completely untouched; Entry A preserved metrics/evidence and appended counterexample.
        b_after = get_entry(entry_b["entry_id"], knowledge_home=self.home)
        self.assertEqual(b_after["metrics"], {"speedup": 1.10})
        self.assertEqual(len(b_after["evidence_refs"]), 1)
        a_after = get_entry(entry_a["entry_id"], knowledge_home=self.home)
        self.assertEqual(a_after["metrics"], {"speedup": 1.15})
        self.assertEqual(a_after["counterexamples"], ["ce-existing", "ce-new"])

        # S2: unified_search enriches Offline hits with description, scope, and snippet.
        uni_off = unified_search(
            REPO_ROOT,
            query="vllm profiling",
            include_offline=True,
            include_online=False,
            limit=3,
            knowledge_home=self.home,
        )
        self.assertTrue(uni_off["offline"])
        hit0 = uni_off["offline"][0]
        self.assertTrue(hit0.get("description") or hit0.get("snippet"))
        self.assertIsInstance(hit0.get("matched_claims"), list)

    def test_e2e_distill_schema_and_large_online_metrics_budget(self):
        # E2E fix 1: claude distillation uses --output-format json --json-schema and extracts structured_output.
        calls: list[list[str]] = []

        class _JsonProc:
            returncode = 0
            stderr = ""
            stdout = (
                '[claude-code:unrecognized_model] {"model":"deepseek-v41-flash-1214[1m]"}\n'
                + json.dumps(
                    {
                        "type": "result",
                        "is_error": False,
                        "structured_output": {
                            "entries": [
                                {
                                    "source_event_ids": ["evt-1"],
                                    "contribution_kind": "optimization",
                                    "title": "Test",
                                    "observed_fact": "Fact",
                                    "hypothesis": "Hyp",
                                }
                            ],
                            "supersede_online": [],
                            "refute_offline": [],
                        },
                    }
                )
            )

        def _fake_run(cmd, **kwargs):
            calls.append(list(cmd))
            return _JsonProc()

        with mock.patch.object(knowledge_worker.subprocess, "run", _fake_run):
            parsed = knowledge_worker.invoke_cli_agent(
                "claude",
                "prompt",
                cwd=self.tmp,
                model="deepseek-v41-flash-1214[1m]",
                json_schema=knowledge_worker.DISTILL_OUTPUT_SCHEMA,
            )
        self.assertEqual(parsed["entries"][0]["source_event_ids"], ["evt-1"])
        self.assertIn("--json-schema", calls[-1])
        self.assertIn("json", calls[-1])

        # E2E fix 2: oversized raw metrics (>12k chars, e.g. sglang startup_evidence) must NOT be dropped from unified_search.
        huge_metrics = {
            "speedup": 1.25,
            "baseline": {
                "failure": "service exited before ready (rc=-9)",
                "startup_evidence": {"worker-0": {"cuda_graph_config": "x" * 22000}},
            },
        }
        big = upsert_entry(
            knowledge_key="inference:sglang-big-metrics:c500",
            comparison_id="cmp-big-metrics",
            domain="inference",
            technology="sglang",
            contribution_kind="failure",
            title="SGLang C500 huge metrics entry",
            observed_fact="SGLang deployment baseline failed with rc=-9 on C500",
            platform="c500",
            framework="sglang",
            metrics=huge_metrics,
            evidence_refs=[{"event_id": "evt-big", "artifact": "result.json", "sha256": "a" * 64}],
            source_event_ids=["evt-big"],
            knowledge_home=self.home,
        )
        uni = unified_search(
            REPO_ROOT,
            query="sglang huge metrics rc=-9",
            platform="c500",
            framework="sglang",
            include_offline=True,
            include_online=True,
            limit=8,
            knowledge_home=self.home,
        )
        online_ids = [item["entry_id"] for item in uni["online"]]
        self.assertIn(big["entry_id"], online_ids)
        # Compacted in unified response, full raw metrics preserved in SQLite get_entry().
        hit = next(item for item in uni["online"] if item["entry_id"] == big["entry_id"])
        self.assertTrue(hit["metrics"].get("_truncated"))
        raw = get_entry(big["entry_id"], knowledge_home=self.home)
        self.assertEqual(len(raw["metrics"]["baseline"]["startup_evidence"]["worker-0"]["cuda_graph_config"]), 22000)

        # G1: inference-deployment isolates distinct models sharing the same workload_id.
        base_res = {
            "workload_id": "qwen3-8b-metax-sglang-test",
            "workload_fingerprint": "wf-shared",
            "accepted": False,
            "final_report": {"status": "baseline_failed"},
        }
        ev_sage = emit_stage(
            flow_id="inference-deployment",
            run_id="run-g1-sage",
            stage_id="task_close",
            trigger="task_completed",
            instance={"attempt": 1},
            artifacts=[{"name": "result", "path": "result.json", "format": "json", "bytes": json.dumps(base_res).encode()}],
            context={
                "run_id": "run-g1-sage",
                "workload_id": "qwen3-8b-metax-sglang-test",
                "model_name": "Sage-A1.5-modelscope",
                "model_config_sha256": "sha-sage",
                "environment": {"platform": "c500", "framework": "sglang"},
            },
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
        )
        ev_qwen = emit_stage(
            flow_id="inference-deployment",
            run_id="run-g1-qwen",
            stage_id="task_close",
            trigger="task_completed",
            instance={"attempt": 1},
            artifacts=[{"name": "result", "path": "result.json", "format": "json", "bytes": json.dumps(base_res).encode()}],
            context={
                "run_id": "run-g1-qwen",
                "workload_id": "qwen3-8b-metax-sglang-test",
                "model_name": "Qwen3-8B",
                "model_config_sha256": "sha-qwen",
                "environment": {"platform": "c500", "framework": "sglang"},
            },
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
        )
        self.assertNotEqual(ev_sage["comparison_id"], ev_qwen["comparison_id"])
        self.assertNotEqual(ev_sage["knowledge_key"], ev_qwen["knowledge_key"])
        self.assertIn("sage-a1.5-modelscope", ev_sage["knowledge_key"].lower())
        self.assertIn("qwen3-8b", ev_qwen["knowledge_key"].lower())

        # Parameter exploration: trial_evaluated stage accepts observation/failure and rejects optimization.
        from metax_knowledge.evidence import validate_candidate

        trial_ok = {
            "stage": "topology",
            "candidate": "candidate-4",
            "parameters": {"workers": [{"args": ["--tp-size", "1", "--dp-size", "2"]}]},
            "metrics": {"scenarios": [{"scenario": "long-comparison-1k", "output_throughput": 386.9, "median_ttft_ms": 243.4, "sla_passed": True}]},
            "verification": {"verdict": "passed", "passed": True, "exact": None, "failure": None},
            "summary": "stage=topology candidate=candidate-4 verdict=passed",
        }
        ev_trial = emit_stage(
            flow_id="inference-deployment",
            run_id="run-g1-qwen",
            stage_id="trial_evaluated",
            trigger="candidate_verified",
            instance={"node": "topology", "trial_id": "candidate-4"},
            artifacts=[{"name": "trial", "path": "trial_knowledge.json", "format": "json", "bytes": json.dumps(trial_ok).encode()}],
            context={
                "run_id": "run-g1-qwen",
                "workload_id": "qwen3-8b-metax-sglang-test",
                "workload_fingerprint": "wf-shared",
                "model_name": "Qwen3-8B",
                "model_config_sha256": "sha-qwen",
                "environment": {"platform": "c500", "framework": "sglang"},
            },
            knowledge_root=REPO_ROOT,
            knowledge_home=self.home,
        )
        self.assertEqual(ev_trial["status"], "enqueued")
        st = task_state(ev_trial["event_id"], knowledge_home=self.home)
        rec_obs, err_obs = validate_candidate(
            {
                "source_event_ids": [ev_trial["event_id"]],
                "contribution_kind": "observation",
                "title": "Qwen3-8B C500 DP=2 TP=1 TTFT observation",
                "observed_fact": "Measured TTFT 243.4ms with --tp-size 1 --dp-size 2.",
                "hypothesis": "Eliminates TP allreduce at cost of decode throughput.",
            },
            {ev_trial["event_id"]: st["payload"]},
        )
        self.assertIsNone(err_obs)
        self.assertIsNotNone(rec_obs)
        rec_opt, err_opt = validate_candidate(
            {
                "source_event_ids": [ev_trial["event_id"]],
                "contribution_kind": "optimization",
                "title": "Should be rejected on probe trial",
                "observed_fact": "L2 probe only.",
                "hypothesis": "",
            },
            {ev_trial["event_id"]: st["payload"]},
        )
        self.assertIsNone(rec_opt)
        self.assertIn("contribution_kind_not_allowed", str(err_opt))


if __name__ == "__main__":
    unittest.main()
