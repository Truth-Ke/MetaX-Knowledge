"""M3 acceptance: signal mapping, grounded proposals/exclusions, rollback, no resurrection, promotion."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402
from metax_knowledge.curation import (  # noqa: E402
    clear_offline_exclusion,
    confirm_offline_error,
    curate_online_entry,
    enqueue_from_issue,
    enqueue_from_refutation,
    enqueue_from_version_scan,
    finalize_online_promotion,
    list_audits,
    list_offline_exclusions,
    list_proposals,
    promote_online_to_offline_draft,
    rollback_online_audit,
)
from metax_knowledge.events import task_state  # noqa: E402
from metax_knowledge.index import build_index  # noqa: E402
from metax_knowledge.issue import triage  # noqa: E402
from metax_knowledge.lint import lint_repo  # noqa: E402
from metax_knowledge.loader import KnowledgeError  # noqa: E402
from metax_knowledge.online import (  # noqa: E402
    get_entry,
    list_entries,
    search_online,
    unified_search,
    upsert_entry,
)
from metax_knowledge.query import cmd_search  # noqa: E402
from metax_knowledge.scan import scan  # noqa: E402

import knowledge_worker  # noqa: E402

TAGS = ["task.validation", "topic.performance"]


def _card_fm(*, title: str, description: str, status: str = "stable", claims=None, sources=None) -> dict:
    fm = H.base_card(
        title=title,
        description=description,
        tags=list(TAGS),
        status=status,
        claims=claims or [
            {
                "id": "c1",
                "kind": "code",
                "section": "说明",
                "scope": {"framework": "sglang", "branch": "v0522", "platforms": ["c500"]},
                "evidence": ["env"],
            }
        ],
        sources=sources or [
            {
                "key": "env",
                "snapshot": "sglang-metax-dab23465",
                "resource": (
                    "https://github.com/MetaX-MACA/sglang/blob/"
                    "dab234654b0630d30c7041d0239154188b20c35c/"
                    "python/sglang/srt/environ.py#L1077"
                ),
            }
        ],
    )
    return fm


class TestM3CurationPromotion(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.home = self.tmp / "kh"
        self.counter = 0

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _repo(self, marker: str = "marker") -> tuple[Path, str]:
        self.counter += 1
        root = H.synthetic_repo(self.tmp / f"kb-{self.counter}")
        card_id = "inference/sglang/guides/m3-fixture"
        fm = _card_fm(
            title=f"M3 fixture {marker}",
            description=f"M3 fixture card {marker}.",
        )
        rel = f"knowledge/{card_id}.md"
        H.write_card(root, rel, fm, f"## 说明\n\n{marker} stable fact.\n")
        H.sync(root)
        build_index(root)
        return root, card_id

    def test_m3_version_scan_grounded_context_and_persistent_proposal(self) -> None:
        root, _card_id = self._repo("versionmarker")
        old_rel = "artifacts/old-manifest.json"
        new_rel = "artifacts/new-manifest.json"
        (root / old_rel).write_text(
            json.dumps(
                {
                    "source_id": "metax-sglang",
                    "revision": "1" * 40,
                    "ref": "old",
                    "retrieval_status": "local_manifest",
                    "files": [
                        {"path": "python/sglang/srt/environ.py", "sha256": "a" * 64}
                    ],
                }
            ),
            encoding="utf-8",
        )
        (root / new_rel).write_text(
            json.dumps(
                {
                    "source_id": "metax-sglang",
                    "revision": "2" * 40,
                    "ref": "new",
                    "retrieval_status": "local_manifest",
                    "files": [
                        {"path": "python/sglang/srt/environ.py", "sha256": "b" * 64}
                    ],
                }
            ),
            encoding="utf-8",
        )
        report = scan(old_rel, new_rel, root=root)
        self.assertTrue(report["comparable"])
        self.assertEqual(report["direct_hits"][0]["card_id"], "inference/sglang/guides/m3-fixture")
        enq = enqueue_from_version_scan(report, knowledge_home=self.home)
        state = task_state(enq["event_id"], knowledge_home=self.home)
        payload = state["payload"]["payload"]
        self.assertEqual(payload["direct_hits"][0]["card_id"], "inference/sglang/guides/m3-fixture")
        self.assertEqual(payload["old_pin"]["revision"], report["old_pin"]["revision"])
        self.assertEqual(payload["new_pin"]["revision"], report["new_pin"]["revision"])
        self.assertEqual(payload["old_pin"]["source_id"], report["old_pin"]["source_id"])
        self.assertEqual(payload["new_pin"]["ref"], report["new_pin"]["ref"])
        self.assertEqual(payload["changed_files"], report["changed_files"])
        self.assertTrue(payload["old_version_conclusions_retained"])
        self.assertFalse(payload["needs_evidence"])

        # A non-comparable scan must remain queued as needing evidence while keeping old-pin context.
        inc = enqueue_from_version_scan(
            {
                "old_pin": {"revision": "old", "ref": "old"},
                "new_pin": {"revision": "new", "ref": "new", "retrieval_status": "pending"},
                "comparable": False,
                "incomparable": [{"scope": "manifest", "side": "new", "reason": "pending"}],
                "direct_hits": [{"card_id": "inference/sglang/guides/m3-fixture"}],
                "potential_impacts": [{"card_id": "neighbor/card", "requires_review": False}],
                "changed_files": [],
            },
            knowledge_home=self.home,
        )
        self.assertTrue(inc["needs_evidence"])
        inc_state = task_state(inc["event_id"], knowledge_home=self.home)
        self.assertTrue(inc_state["payload"]["payload"]["needs_evidence"])
        self.assertEqual(inc_state["payload"]["payload"]["old_pin"]["revision"], "old")
        self.assertEqual(
            inc_state["payload"]["payload"]["potential_impacts"][0]["card_id"],
            "neighbor/card",
        )

        captured: list[str] = []

        def fake_agent(kind: str, prompt: str) -> dict:
            self.assertEqual(kind, "curate")
            captured.append(prompt)
            return {
                "offline_proposals": [
                    {
                        "card_id": "inference/sglang/guides/m3-fixture",
                        "rationale": "Source file changed; needs version-scoped review and evidence",
                        "scope": {"platform": "c500", "sdk": "3.10.2.6"},
                        "evidence": ["python/sglang/srt/environ.py"],
                        "suggested_action": "add_version",
                        "suggested_patch": "document new SDK scope",
                    }
                ]
            }

        cur_res = knowledge_worker.process_once(
            knowledge_root=root,
            knowledge_home=self.home,
            mode="curate",
            agent="claude",
            agent_runner=fake_agent,
            allow_offline_write=False,
        )
        self.assertEqual(cur_res["errors"], [])
        self.assertEqual(len(captured), 1)
        prompt = captured[0]
        self.assertIn("versionmarker stable fact", prompt)
        self.assertIn("c1", prompt)
        self.assertIn("sglang-metax-dab23465", prompt)
        self.assertIn("python/sglang/srt/environ.py", prompt)
        self.assertIn("a" * 64, prompt)
        self.assertIn("b" * 64, prompt)
        self.assertIn("Grounded Offline card context", prompt)

        proposals = list_proposals(status="pending", knowledge_home=self.home)
        self.assertEqual(len(proposals), 1)
        prop = proposals[0]
        self.assertEqual(prop["card_id"], "inference/sglang/guides/m3-fixture")
        self.assertEqual(prop["suggested_action"], "add_version")
        self.assertEqual(prop["scope"]["platform"], "c500")
        self.assertEqual(prop["evidence"], ["python/sglang/srt/environ.py"])
        self.assertEqual(
            prop["card_sha256"],
            hashlib.sha256(
                (root / "knowledge/inference/sglang/guides/m3-fixture.md").read_bytes()
            ).hexdigest(),
        )
        self.assertTrue(Path(prop["archive_file"]).is_file())
        archive = json.loads(Path(prop["archive_file"]).read_text(encoding="utf-8"))
        self.assertEqual(archive["card_id"], prop["card_id"])
        self.assertEqual(archive["status"], "pending")
        # Offline card file must not be modified when allow_offline_write=False.
        self.assertIn("versionmarker stable fact", (root / "knowledge/inference/sglang/guides/m3-fixture.md").read_text(encoding="utf-8"))

    def test_m3_issue_signal_mapping_dedup_and_needs_evidence(self) -> None:
        root, card_id = self._repo("issuemark")
        report = triage(
            text="错误结论：issuemark 的事实不准确，预期 expected A，实际 actual B",
            card_id=card_id,
            root=root,
        )
        self.assertEqual(report["classification"], "knowledge_error")
        self.assertEqual(report["materials"]["card_id"], card_id)
        first = enqueue_from_issue(report, knowledge_home=self.home)
        self.assertEqual(first["status"], "enqueued")
        self.assertEqual(first["target_card_id"], card_id)
        state = task_state(first["event_id"], knowledge_home=self.home)
        payload = state["payload"]["payload"]
        self.assertEqual(payload["materials"]["card_id"], card_id)
        self.assertEqual(payload["classification"], report["classification"])
        self.assertEqual(payload["suggested_action"], report["suggested_action"])
        self.assertIn(card_id, payload["related_card_ids"])
        self.assertFalse(payload["needs_evidence"])

        # Deduplicate even when a re-triage report has a new created_at timestamp.
        report2 = dict(report)
        report2["created_at"] = "2026-12-23T00:00:01Z"
        second = enqueue_from_issue(report2, knowledge_home=self.home)
        self.assertEqual(second["status"], "duplicate")
        self.assertEqual(first["event_id"], second["event_id"])

        # Insufficient material is marked as needing evidence.
        needs = dict(report)
        needs["created_at"] = "2026-12-23T00:00:02Z"
        needs["status"] = "needs-info"
        needs["needs_info"] = True
        needs["missing"] = ["evidence_or_expected_behavior"]
        inc = enqueue_from_issue(needs, knowledge_home=self.home)
        inc_state = task_state(inc["event_id"], knowledge_home=self.home)
        self.assertTrue(inc_state["payload"]["payload"]["needs_evidence"])
        self.assertTrue(inc_state["payload"]["payload"]["needs_info"])

    def test_m3_refutation_scope_split_exclusion_stale_sha_and_replacement(self) -> None:
        root, card_id = self._repo("exclusionmark")
        card_rel = f"knowledge/{card_id}.md"

        # Single unconfirmed suspicion/refutation does not hide the stable card.
        split = enqueue_from_refutation(
            "evt-refute-split",
            [card_id],
            "New SDK behaves differently",
            card_id=card_id,
            claim_id="c1",
            verification_artifact="artifacts/verification-new.json",
            comparison_scope={
                "refuted": {"platform": "c500", "sdk": "3.8.2.6"},
                "observed": {"platform": "c500", "sdk": "3.10.2.6"},
            },
            knowledge_root=root,
            knowledge_home=self.home,
        )
        split_state = task_state(split["event_id"], knowledge_home=self.home)["payload"]["payload"]
        self.assertFalse(split_state["same_scope"])
        self.assertEqual(split_state["scope_relation"], "scope_split")
        self.assertTrue(split_state["requires_scope_split"])
        self.assertFalse(split_state["invalidate_existing"])
        self.assertEqual(split_state["claim_id"], "c1")
        self.assertEqual(split_state["verification_artifact"], "artifacts/verification-new.json")
        self.assertEqual(split_state["comparison_scope"]["different_fields"], ["sdk"])
        self.assertTrue(
            any(t.get("card_id") == card_id and t.get("claim_id") == "c1" for t in split_state["targets"])
        )

        same = enqueue_from_refutation(
            "evt-refute-same",
            [card_id],
            "Same-scope contradiction",
            card_id=card_id,
            claim_id="c1",
            verification_artifact="artifacts/verification-same.json",
            comparison_scope={
                "refuted": {"platform": "c500", "sdk": "3.8.2.6"},
                "observed": {"platform": "c500", "sdk": "3.8.2.6"},
            },
            knowledge_home=self.home,
        )
        same_state = task_state(same["event_id"], knowledge_home=self.home)["payload"]["payload"]
        self.assertTrue(same_state["same_scope"])
        self.assertEqual(same_state["scope_relation"], "same_scope_contradiction")
        self.assertTrue(same_state["invalidate_existing"])

        online_entry = upsert_entry(
            knowledge_key="inference:m3-refute:c500",
            comparison_id="cmp-refute",
            domain="inference",
            technology="sglang",
            contribution_kind="observation",
            title="Refute binding entry",
            observed_fact="Online observation for refutation binding.",
            platform="c500",
            framework="sglang",
            evidence_refs=[{"kind": "artifact", "path": "artifacts/refute.json"}],
            source_event_ids=["evt-online-refute"],
            knowledge_home=self.home,
        )
        entry_refute = enqueue_from_refutation(
            event_id="evt-entry-refute",
            entry_id=online_entry["entry_id"],
            summary="Entry refuted",
            knowledge_home=self.home,
        )
        entry_payload = task_state(entry_refute["event_id"], knowledge_home=self.home)["payload"]["payload"]
        self.assertEqual(entry_payload["entry_id"], online_entry["entry_id"])
        self.assertEqual(entry_payload["entry_revision"], 1)

        # Suspicion alone does not hide from unified_search or plain offline search.
        uni = unified_search(
            root,
            query="exclusionmark stable fact",
            platform="c500",
            knowledge_home=self.home,
        )
        self.assertEqual([h["id"] for h in uni["offline"]], [card_id])
        plain = cmd_search(root, {"query": "exclusionmark stable fact", "platform": "c500"})
        self.assertEqual([h["id"] for h in plain["hits"]], [card_id])

        # Confirmed error excludes exact card_sha256+scope in unified_search only.
        conf = confirm_offline_error(
            root,
            card_id,
            rationale="Confirmed wrong conclusion on c500",
            scope={"platform": "c500"},
            knowledge_home=self.home,
        )
        self.assertEqual(conf["card_id"], card_id)
        self.assertTrue(conf["audit_id"])
        self.assertEqual(len(list_offline_exclusions(knowledge_home=self.home)), 1)
        uni_ex = unified_search(
            root,
            query="exclusionmark stable fact",
            platform="c500",
            knowledge_home=self.home,
        )
        self.assertEqual(uni_ex["offline"], [])
        self.assertEqual(len(uni_ex["excluded_offline"]), 1)
        self.assertEqual(uni_ex["excluded_offline"][0]["card_id"], card_id)
        self.assertEqual(uni_ex["excluded_offline"][0]["exclusion_id"], conf["exclusion_id"])
        self.assertTrue(any("offline_excluded" in w for w in uni_ex["warnings"]))
        # Plain offline CLI search uses Git release untouched.
        plain2 = cmd_search(root, {"query": "exclusionmark stable fact", "platform": "c500"})
        self.assertEqual([h["id"] for h in plain2["hits"]], [card_id])

        # Fixing the card changes sha256 -> stale exclusion is automatically lifted.
        p = root / card_rel
        text = p.read_text(encoding="utf-8").replace("exclusionmark stable fact", "exclusionmark fixed fact")
        p.write_text(text, encoding="utf-8")
        H.sync(root)
        build_index(root)
        uni_fixed = unified_search(
            root,
            query="exclusionmark fixed fact",
            platform="c500",
            knowledge_home=self.home,
        )
        self.assertEqual([h["id"] for h in uni_fixed["offline"]], [card_id])
        self.assertEqual(uni_fixed["excluded_offline"], [])

        # Clearing exclusion explicitly also works.
        cleared = clear_offline_exclusion(conf["exclusion_id"], knowledge_home=self.home)
        self.assertEqual(cleared["cleared"], 1)

        # Deprecated card with replaced_by exposes replacement cleanly; stale exclusion does not hide it.
        replacement_id = "inference/sglang/guides/m3-replacement"
        replacement_rel = f"knowledge/{replacement_id}.md"
        rep_fm = _card_fm(
            title="Replacement card",
            description="Replacement for deprecated fixture.",
        )
        H.write_card(root, replacement_rel, rep_fm, "## 说明\n\nexclusionmark replacement fact.\n")
        # Confirm an exclusion on the old (now fixed) card version, then deprecate it with replaced_by.
        old_sha = hashlib.sha256((root / card_rel).read_bytes()).hexdigest()
        confirm_offline_error(
            root,
            card_id,
            rationale="Old card superseded",
            scope={"platform": "c500"},
            card_sha256=old_sha,
            knowledge_home=self.home,
        )
        from metax_knowledge.curation import deprecate_offline_card

        deprecate_offline_card(
            root,
            card_id,
            reason="Superseded by replacement",
            replaced_by=replacement_id,
            knowledge_home=self.home,
        )
        H.sync(root)
        build_index(root)
        uni_rep = unified_search(
            root,
            query="exclusionmark replacement fact",
            platform="c500",
            knowledge_home=self.home,
        )
        self.assertEqual([h["id"] for h in uni_rep["offline"]], [replacement_id])
        self.assertEqual(uni_rep["excluded_offline"], [])

    def test_m3_online_rollback_revision_match_and_conflict(self) -> None:
        entry = upsert_entry(
            knowledge_key="inference:m3-rollback:c500",
            comparison_id="cmp-rb",
            domain="inference",
            technology="sglang",
            contribution_kind="constraint",
            title="Original title",
            observed_fact="Original observed fact.",
            platform="c500",
            framework="sglang",
            evidence_refs=[{"kind": "artifact", "path": "artifacts/rb.json"}],
            source_event_ids=["evt-rb"],
            knowledge_home=self.home,
        )
        eid = entry["entry_id"]
        first = curate_online_entry(
            eid,
            "update",
            actor="human:tester",
            rationale="first correction",
            updates={"observed_fact": "Corrected observed fact."},
            knowledge_home=self.home,
        )
        self.assertEqual(first["entry"]["revision"], 2)
        self.assertEqual(first["audit"]["before_revision"], 1)
        self.assertEqual(first["audit"]["after_revision"], 2)
        archived = json.loads(Path(first["audit"]["archive_file"]).read_text(encoding="utf-8"))
        self.assertEqual(archived["before_revision"], 1)
        self.assertEqual(archived["after_revision"], 2)
        audit_rows = list_audits(target_id=eid, knowledge_home=self.home)
        self.assertEqual(audit_rows[0]["before_revision"], 1)
        self.assertEqual(audit_rows[0]["after_revision"], 2)

        rb = rollback_online_audit(first["audit"]["audit_id"], knowledge_home=self.home)
        self.assertEqual(rb["entry"]["observed_fact"], "Original observed fact.")
        self.assertEqual(rb["entry"]["revision"], 1)

        second = curate_online_entry(
            eid,
            "update",
            actor="human:tester",
            rationale="second correction",
            updates={"observed_fact": "Second correction."},
            knowledge_home=self.home,
        )
        self.assertEqual(second["entry"]["revision"], 2)
        third = curate_online_entry(
            eid,
            "update",
            actor="human:tester",
            rationale="newer correction",
            updates={"observed_fact": "Third correction."},
            knowledge_home=self.home,
        )
        self.assertEqual(third["entry"]["revision"], 3)
        with self.assertRaises(KnowledgeError) as ctx:
            rollback_online_audit(second["audit"]["audit_id"], knowledge_home=self.home)
        self.assertEqual(ctx.exception.code, "curation.rollback_conflict")
        self.assertEqual(get_entry(eid, knowledge_home=self.home)["observed_fact"], "Third correction.")

    def test_m3_online_withdrawn_rejected_no_resurrection_and_new_event(self) -> None:
        def create(key: str, event_id: str) -> dict:
            return upsert_entry(
                knowledge_key=f"inference:{key}:c500",
                comparison_id=f"cmp-{key}",
                domain="inference",
                technology="sglang",
                contribution_kind="failure",
                title=f"Entry {key}",
                observed_fact=f"Observed {key}.",
                platform="c500",
                framework="sglang",
                evidence_refs=[{"kind": "artifact", "path": f"artifacts/{key}.json"}],
                source_event_ids=[event_id],
                knowledge_home=self.home,
            )

        withdrawn = create("withdrawn", "evt-old-w")
        curate_online_entry(
            withdrawn["entry_id"],
            "withdraw",
            actor="human:tester",
            rationale="withdraw bad entry",
            knowledge_home=self.home,
        )
        self.assertEqual(get_entry(withdrawn["entry_id"], knowledge_home=self.home)["status"], "withdrawn")
        replay = upsert_entry(
            knowledge_key="inference:withdrawn:c500",
            comparison_id="cmp-withdrawn-replay",
            domain="inference",
            technology="sglang",
            contribution_kind="failure",
            title="Replayed old event",
            observed_fact="Replayed old event must not resurrect.",
            platform="c500",
            framework="sglang",
            evidence_refs=[{"kind": "artifact", "path": "artifacts/old.json"}],
            source_event_ids=["evt-old-w"],
            knowledge_home=self.home,
        )
        self.assertTrue(replay.get("resurrect_blocked"))
        self.assertEqual(replay["status"], "withdrawn")
        self.assertEqual(get_entry(withdrawn["entry_id"], knowledge_home=self.home)["status"], "withdrawn")
        active_ids = {e["entry_id"] for e in list_entries(status="active", knowledge_home=self.home)}
        self.assertNotIn(withdrawn["entry_id"], active_ids)

        fresh = upsert_entry(
            knowledge_key="inference:withdrawn:c500",
            comparison_id="cmp-withdrawn-new",
            domain="inference",
            technology="sglang",
            contribution_kind="failure",
            title="New verified event",
            observed_fact="New verified event publishes a fresh active revision.",
            platform="c500",
            framework="sglang",
            evidence_refs=[{"kind": "artifact", "path": "artifacts/new.json"}],
            source_event_ids=["evt-new-w"],
            knowledge_home=self.home,
        )
        self.assertEqual(fresh["status"], "active")
        self.assertNotEqual(fresh["entry_id"], withdrawn["entry_id"])
        self.assertEqual(fresh["source_event_ids"], ["evt-new-w"])
        self.assertEqual(get_entry(withdrawn["entry_id"], knowledge_home=self.home)["status"], "withdrawn")

        rejected = create("rejected", "evt-old-r")
        curate_online_entry(
            rejected["entry_id"],
            "reject",
            actor="human:tester",
            rationale="reject bad entry",
            knowledge_home=self.home,
        )
        replay_r = upsert_entry(
            knowledge_key="inference:rejected:c500",
            comparison_id="cmp-rejected-replay",
            domain="inference",
            technology="sglang",
            contribution_kind="failure",
            title="Replayed rejected",
            observed_fact="Replayed old event must not resurrect rejected entry.",
            platform="c500",
            framework="sglang",
            evidence_refs=[{"kind": "artifact", "path": "artifacts/oldr.json"}],
            source_event_ids=["evt-old-r"],
            knowledge_home=self.home,
        )
        self.assertTrue(replay_r.get("resurrect_blocked"))
        self.assertEqual(get_entry(rejected["entry_id"], knowledge_home=self.home)["status"], "rejected")
        fresh_r = upsert_entry(
            knowledge_key="inference:rejected:c500",
            comparison_id="cmp-rejected-new",
            domain="inference",
            technology="sglang",
            contribution_kind="failure",
            title="New event after rejection",
            observed_fact="New verified event after rejection is active.",
            platform="c500",
            framework="sglang",
            evidence_refs=[{"kind": "artifact", "path": "artifacts/newr.json"}],
            source_event_ids=["evt-new-r"],
            knowledge_home=self.home,
        )
        self.assertEqual(fresh_r["status"], "active")
        self.assertNotEqual(fresh_r["entry_id"], rejected["entry_id"])

    def test_m3_promotion_draft_stable_finalize_and_dedup(self) -> None:
        root, _existing_card = self._repo("basepromotion")
        evidence_rel = "sources/evidence/m3-promotion-evidence.md"
        evidence_path = root / evidence_rel
        evidence_path.parent.mkdir(parents=True, exist_ok=True)
        evidence_path.write_text("# Independent evidence\n\nverification artifact payload\n", encoding="utf-8")
        entry = upsert_entry(
            knowledge_key="inference:m3-promoted:c500",
            comparison_id="cmp-promote",
            domain="inference",
            technology="sglang",
            contribution_kind="failure",
            title="Promoted failure boundary",
            observed_fact="promotedm3marker failure on c500 with max_batch=64.",
            hypothesis="Retry with max_batch <= 32; boundary depends on SDK.",
            platform="c500",
            framework="sglang",
            sdk="3.10.2.6",
            branch="v0522",
            metrics={"failure_class": "oom"},
            conditions={"failure_class": "oom", "workload": "promotion-trial"},
            counterexamples=["SDK 3.8.2.6 succeeded under the same workload"],
            evidence_refs=[{"kind": "artifact", "path": evidence_rel}],
            source_event_ids=["evt-promote"],
            knowledge_home=self.home,
        )
        eid = entry["entry_id"]
        card_id = "inference/sglang/guides/m3-online-promoted-draft"

        with self.assertRaises(KnowledgeError):
            promote_online_to_offline_draft(
                root,
                eid,
                card_id=card_id,
                source_id="local-c500-observation",
                evidence_path="sources/evidence/does-not-exist.md",
                knowledge_home=self.home,
            )

        draft = promote_online_to_offline_draft(
            root,
            eid,
            card_id=card_id,
            source_id="local-c500-observation",
            evidence_path=evidence_rel,
            actor="human:tester",
            knowledge_home=self.home,
        )
        self.assertEqual(draft["status"], "draft")
        self.assertEqual(draft["card_id"], card_id)
        card_path = root / "knowledge" / f"{card_id}.md"
        self.assertTrue(card_path.is_file())
        card_text = card_path.read_text(encoding="utf-8")
        self.assertIn("status: draft", card_text)
        self.assertIn("promotedm3marker", card_text)
        self.assertIn("SDK 3.8.2.6 succeeded", card_text)
        self.assertIn("max_batch <= 32", card_text)
        self.assertEqual(lint_repo(root), [])
        # Draft card does not link promoted_card_id and Online entry stays active/visible.
        self.assertEqual(get_entry(eid, knowledge_home=self.home)["status"], "active")
        self.assertIsNone(get_entry(eid, knowledge_home=self.home)["promoted_card_id"])
        build_index(root)
        uni_draft = unified_search(
            root,
            query="promotedm3marker",
            platform="c500",
            knowledge_home=self.home,
        )
        self.assertEqual(uni_draft["offline"], [])
        self.assertEqual([e["entry_id"] for e in uni_draft["online"]], [eid])

        # finalize rejects while the card is still draft.
        with self.assertRaises(KnowledgeError) as ctx:
            finalize_online_promotion(root, eid, card_id, knowledge_home=self.home)
        self.assertEqual(ctx.exception.code, "promotion.card_not_stable")
        self.assertEqual(get_entry(eid, knowledge_home=self.home)["status"], "active")

        # Promote to stable, sync nav and rebuild valid index.
        fm, body = yaml.safe_load(card_text.split("---", 2)[1]), card_text.split("---", 2)[2]
        fm["status"] = "stable"
        card_path.write_text(H.card_text(fm, body), encoding="utf-8")
        H.sync(root)
        build_index(root)
        self.assertEqual(lint_repo(root), [])
        finalized = finalize_online_promotion(
            root,
            eid,
            card_id,
            actor="human:tester",
            knowledge_home=self.home,
        )
        self.assertEqual(finalized["entry"]["status"], "promoted")
        self.assertEqual(finalized["entry"]["promoted_card_id"], card_id)
        self.assertEqual(finalized["promoted_card_id"], card_id)
        uni_final = unified_search(
            root,
            query="promotedm3marker",
            platform="c500",
            knowledge_home=self.home,
        )
        self.assertEqual([h["id"] for h in uni_final["offline"]], [card_id])
        self.assertEqual(uni_final["online"], [])
        self.assertEqual(uni_final["counts"], {"offline": 1, "online": 0})


if __name__ == "__main__":
    unittest.main()
