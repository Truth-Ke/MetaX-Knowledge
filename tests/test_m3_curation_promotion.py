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
    get_proposal,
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
        self.assertEqual(rb["entry"]["revision"], 3)

        second = curate_online_entry(
            eid,
            "update",
            actor="human:tester",
            rationale="second correction",
            updates={"observed_fact": "Second correction."},
            knowledge_home=self.home,
        )
        self.assertEqual(second["entry"]["revision"], 4)
        third = curate_online_entry(
            eid,
            "update",
            actor="human:tester",
            rationale="newer correction",
            updates={"observed_fact": "Third correction."},
            knowledge_home=self.home,
        )
        self.assertEqual(third["entry"]["revision"], 5)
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


    def test_wave1_issue_scan_dedup_skip_and_curate_cli(self) -> None:
        import contextlib
        import io

        import knowledge_curate
        from metax_knowledge.curation import (
            apply_curation_proposal,
            create_curation_proposal,
            record_audit,
        )
        from metax_knowledge.events import connect_online_db, enqueue_curation

        root, card_id = self._repo("wave1issue")
        report = triage(
            text="错误结论：wave1issue 的事实不准确，预期 expected A，实际 actual B",
            card_id=card_id,
            root=root,
        )
        report["out"] = "artifacts/report-a.json"
        first = enqueue_from_issue(report, knowledge_home=self.home)
        self.assertEqual(first["status"], "enqueued")
        report2 = dict(report)
        report2["created_at"] = "2026-12-23T00:00:09Z"
        report2["out"] = "artifacts/report-b.json"
        second = enqueue_from_issue(report2, knowledge_home=self.home)
        self.assertEqual(second["status"], "duplicate")
        self.assertEqual(first["event_id"], second["event_id"])

        # Canonicalize materials.card_id to resolved related_cards[0]["id"].
        custom = {
            "issue_id": "issue-wave1-custom",
            "signature": "sig-wave1-custom",
            "classification": "knowledge_error",
            "status": "draft-ready",
            "materials": {"card_id": "wrong/card"},
            "related_cards": [{"id": card_id}],
            "missing": [],
        }
        resolved = enqueue_from_issue(custom, knowledge_home=self.home)
        self.assertEqual(resolved["status"], "enqueued")
        state = task_state(resolved["event_id"], knowledge_home=self.home)
        self.assertEqual(state["payload"]["payload"]["target_card_id"], card_id)
        self.assertEqual(state["payload"]["payload"]["materials"]["card_id"], card_id)

        for classification in ("duplicate", "tool_defect", "governance_suggestion"):
            rep = dict(custom)
            rep["issue_id"] = f"issue-wave1-{classification}"
            rep["signature"] = f"sig-wave1-{classification}"
            rep["classification"] = classification
            rep["duplicate_of"] = "issue-wave1-custom" if classification == "duplicate" else None
            skipped = enqueue_from_issue(rep, knowledge_home=self.home)
            self.assertTrue(skipped["status"].startswith("skipped"))
            self.assertIsNone(skipped["event_id"])
            if classification == "duplicate":
                self.assertEqual(skipped["duplicate_of"], "issue-wave1-custom")

        with self.assertRaises(KnowledgeError):
            enqueue_from_version_scan({"potential_impacts": []}, knowledge_home=self.home)
        con = connect_online_db(self.home)
        try:
            before = con.execute("SELECT COUNT(*) FROM event_queue").fetchone()[0]
        finally:
            con.close()
        empty = enqueue_from_version_scan(
            {"direct_hits": [], "potential_impacts": [], "changed_files": []},
            knowledge_home=self.home,
        )
        self.assertEqual(empty["status"], "skipped_no_impact")
        self.assertIsNone(empty["event_id"])
        con = connect_online_db(self.home)
        try:
            after = con.execute("SELECT COUNT(*) FROM event_queue").fetchone()[0]
        finally:
            con.close()
        self.assertEqual(before, after)

        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = knowledge_curate.main(
                [
                    "confirm-offline-error",
                    "--knowledge-root", str(root),
                    "--knowledge-home", str(self.home),
                    "--card", card_id,
                    "--reason", "wave1 cli exclusion",
                    "--scope", "platform=c500",
                ]
            )
        self.assertEqual(rc, 0)
        excls = list_offline_exclusions(knowledge_home=self.home)
        self.assertEqual(len(excls), 1)
        self.assertEqual(excls[0]["scope"]["platform"], "c500")
        out2, err2 = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out2), contextlib.redirect_stderr(err2):
            rc_bad = knowledge_curate.main(
                [
                    "confirm-offline-error",
                    "--knowledge-root", str(root),
                    "--knowledge-home", str(self.home),
                    "--card", card_id,
                    "--reason", "bad scope",
                    "--scope", "not-a-scope",
                ]
            )
        self.assertEqual(rc_bad, 2)
        self.assertIn("scope_invalid", err2.getvalue())
        self.assertEqual(len(list_offline_exclusions(knowledge_home=self.home)), 1)
        out3, err3 = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out3), contextlib.redirect_stderr(err3):
            rc_clear = knowledge_curate.main(
                [
                    "clear-offline-exclusion",
                    "--knowledge-home", str(self.home),
                ]
            )
        self.assertEqual(rc_clear, 2)
        self.assertIn("exclusion_filter_required", err3.getvalue())
        out4, err4 = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out4), contextlib.redirect_stderr(err4):
            rc_clear_ok = knowledge_curate.main(
                [
                    "clear-offline-exclusion",
                    "--knowledge-home", str(self.home),
                    "--exclusion-id", excls[0]["exclusion_id"],
                ]
            )
        self.assertEqual(rc_clear_ok, 0)
        audits = list_audits(target_id=card_id, knowledge_home=self.home)
        self.assertTrue(any(a["action"] == "clear_offline_exclusion" for a in audits))

    def test_wave1_rollback_audit_unique_repeat_and_incomplete_snapshot(self) -> None:
        from metax_knowledge.curation import record_audit

        ids = [
            record_audit(
                "online", "rapid-target", "noop", "tester", "rapid",
                before_snapshot={"revision": 1}, after_snapshot={"revision": 1},
                knowledge_home=self.home,
            )
            for _ in range(20)
        ]
        self.assertEqual(len({item["audit_id"] for item in ids}), 20)
        self.assertTrue(all(Path(item["archive_file"]).is_file() for item in ids))

        entry = upsert_entry(
            knowledge_key="inference:wave1-rb:c500",
            comparison_id="cmp-rb",
            domain="inference",
            technology="vllm",
            contribution_kind="constraint",
            title="Rollback entry",
            observed_fact="Original",
            platform="c500",
            framework="vllm",
            evidence_refs=[{"name": "e", "rel_path": "e.json", "sha256": "a" * 64}],
            source_event_ids=["evt-rb"],
            knowledge_home=self.home,
        )
        eid = entry["entry_id"]
        upd = curate_online_entry(
            eid, "update", actor="human:t", rationale="update",
            updates={"observed_fact": "Updated"},
            knowledge_home=self.home,
        )
        aid = upd["audit"]["audit_id"]
        rb = rollback_online_audit(aid, knowledge_home=self.home)
        self.assertEqual(rb["entry"]["revision"], 3)
        self.assertEqual(rb["audit"]["rolled_back_audit_id"], aid)
        with self.assertRaises(KnowledgeError) as ctx:
            rollback_online_audit(aid, knowledge_home=self.home)
        self.assertEqual(ctx.exception.code, "curation.rollback_conflict")
        rb_rows = [a for a in list_audits(target_id=eid, knowledge_home=self.home) if a["action"] == "rollback"]
        self.assertEqual(rb_rows[0]["rolled_back_audit_id"], aid)

        upd2 = curate_online_entry(
            eid, "update", actor="human:t", rationale="update2",
            updates={"observed_fact": "Updated again"},
            knowledge_home=self.home,
        )
        archive = Path(upd2["audit"]["archive_file"])
        archived = json.loads(archive.read_text(encoding="utf-8"))
        archived["before_snapshot"].pop("title", None)
        archive.write_text(json.dumps(archived, ensure_ascii=False), encoding="utf-8")
        with self.assertRaises(KnowledgeError) as ctx2:
            rollback_online_audit(upd2["audit"]["audit_id"], knowledge_home=self.home)
        self.assertEqual(ctx2.exception.code, "curation.rollback_incomplete_snapshot")
        self.assertEqual(get_entry(eid, knowledge_home=self.home)["observed_fact"], "Updated again")

    def test_wave1_branch_alias_exclusion_unknown_scope_and_clear_requires_filter(self) -> None:
        root, card_id = self._repo("wave1branch")
        confirmed = confirm_offline_error(
            root,
            card_id,
            rationale="branch alias leak",
            scope={"branch": "release/v0.5.22"},
            knowledge_home=self.home,
        )
        self.assertEqual(confirmed["scope"]["branch"], "v0522")
        for branch in ("v0522", "release/v0.5.22"):
            uni = unified_search(
                root,
                query="wave1branch stable fact",
                platform="c500",
                branch=branch,
                knowledge_home=self.home,
            )
            self.assertEqual(uni["offline"], [])
            self.assertEqual(len(uni["excluded_offline"]), 1)
        other_branch = unified_search(
            root,
            query="wave1branch stable fact",
            platform="c500",
            branch="cr1",
            knowledge_home=self.home,
        )
        self.assertEqual(other_branch["excluded_offline"], [])

        with self.assertRaises(KnowledgeError):
            confirm_offline_error(
                root,
                card_id,
                rationale="bad scope key",
                scope={"claim_id": "c1"},
                knowledge_home=self.home,
            )
        self.assertEqual(len(list_offline_exclusions(knowledge_home=self.home)), 1)

        with self.assertRaises(KnowledgeError):
            clear_offline_exclusion(knowledge_home=self.home)
        with self.assertRaises(KnowledgeError):
            clear_offline_exclusion(card_sha256=confirmed["card_sha256"], knowledge_home=self.home)
        cleared = clear_offline_exclusion(
            confirmed["exclusion_id"], rationale="clear", knowledge_home=self.home
        )
        self.assertEqual(cleared["cleared"], 1)
        self.assertTrue(cleared["audit_id"])
        audits = list_audits(target_id=card_id, knowledge_home=self.home)
        self.assertTrue(any(a["action"] == "clear_offline_exclusion" for a in audits))
        restored = unified_search(
            root,
            query="wave1branch stable fact",
            platform="c500",
            branch="v0522",
            knowledge_home=self.home,
        )
        self.assertEqual([h["id"] for h in restored["offline"]], [card_id])

    def test_wave1_apply_proposal_guards_dedup_lint_and_sync(self) -> None:
        from unittest import mock

        from metax_knowledge.curation import apply_curation_proposal, create_curation_proposal

        root, card_id = self._repo("wave1prop")
        card_rel = f"knowledge/{card_id}.md"
        card_path = root / card_rel
        original_text = card_path.read_text(encoding="utf-8")

        prose = create_curation_proposal(
            card_id,
            knowledge_root=root,
            rationale="prose patch",
            suggested_action="add_version",
            suggested_patch="plain prose only",
            knowledge_home=self.home,
        )
        with self.assertRaises(KnowledgeError):
            apply_curation_proposal(prose["proposal_id"], knowledge_root=root, knowledge_home=self.home)
        self.assertEqual(card_path.read_text(encoding="utf-8"), original_text)
        self.assertEqual(get_proposal(prose["proposal_id"], knowledge_home=self.home)["status"], "pending")

        dedup_one = create_curation_proposal(
            card_id,
            knowledge_root=root,
            rationale="dedup one",
            suggested_action="add_version",
            suggested_patch="patch one",
            knowledge_home=self.home,
        )
        dedup_two = create_curation_proposal(
            card_id,
            knowledge_root=root,
            rationale="dedup two",
            suggested_action="add_version",
            suggested_patch="patch two",
            knowledge_home=self.home,
        )
        self.assertEqual(dedup_one["proposal_id"], dedup_two["proposal_id"])
        self.assertEqual(
            len([
                p for p in list_proposals(status="pending", knowledge_home=self.home)
                if p["card_id"] == card_id and p["suggested_action"] == "add_version"
            ]),
            1,
        )

        fm = yaml.safe_load(original_text.split("---", 2)[1])
        noop = create_curation_proposal(
            card_id,
            knowledge_root=root,
            rationale="noop",
            suggested_action="revise",
            suggested_patch={"title": fm["title"]},
            knowledge_home=self.home,
        )
        with self.assertRaises(KnowledgeError):
            apply_curation_proposal(noop["proposal_id"], knowledge_root=root, knowledge_home=self.home)
        self.assertEqual(card_path.read_text(encoding="utf-8"), original_text)

        for forbidden_patch in ({"status": "stable"}, {"verified": True}):
            prop = create_curation_proposal(
                card_id,
                knowledge_root=root,
                rationale="forbidden",
                suggested_action="revise",
                suggested_patch=forbidden_patch,
                knowledge_home=self.home,
            )
            with self.assertRaises(KnowledgeError):
                apply_curation_proposal(prop["proposal_id"], knowledge_root=root, knowledge_home=self.home)
            self.assertEqual(card_path.read_text(encoding="utf-8"), original_text)

        valid = create_curation_proposal(
            card_id,
            knowledge_root=root,
            rationale="valid update",
            suggested_action="revise",
            suggested_patch={"body": "## 说明\n\nwave1patched stable fact.\n"},
            knowledge_home=self.home,
        )
        card_path.write_text(original_text + "\n", encoding="utf-8")
        with self.assertRaises(KnowledgeError) as ctx:
            apply_curation_proposal(valid["proposal_id"], knowledge_root=root, knowledge_home=self.home)
        self.assertEqual(ctx.exception.code, "curation.card_version_mismatch")
        card_path.write_text(original_text, encoding="utf-8")

        with mock.patch(
            "metax_knowledge.lint.lint_repo",
            return_value=[{"path": card_rel, "code": "lint.fake", "message": "broken"}],
        ):
            with self.assertRaises(KnowledgeError) as ctx_lint:
                apply_curation_proposal(valid["proposal_id"], knowledge_root=root, knowledge_home=self.home)
        self.assertEqual(ctx_lint.exception.code, "curation.lint_failed")
        self.assertEqual(card_path.read_text(encoding="utf-8"), original_text)

        with mock.patch("metax_knowledge.ingest.sync_indexes", side_effect=RuntimeError("sync exploded")):
            with self.assertRaises(RuntimeError):
                apply_curation_proposal(valid["proposal_id"], knowledge_root=root, knowledge_home=self.home)
        self.assertEqual(card_path.read_text(encoding="utf-8"), original_text)

        applied = apply_curation_proposal(
            valid["proposal_id"], knowledge_root=root, actor="human:t", knowledge_home=self.home
        )
        self.assertEqual(applied["status"], "applied")
        self.assertIn("wave1patched", card_path.read_text(encoding="utf-8"))
        self.assertEqual(get_proposal(valid["proposal_id"], knowledge_home=self.home)["status"], "applied")

    def test_wave1_promotion_observation_verified_symlink_finalize_gates_and_dedup(self) -> None:
        import os
        from unittest import mock

        from metax_knowledge.curation import confirm_offline_error
        from metax_knowledge.loader import load_governance, validate_schema
        from metax_knowledge.query import cmd_read
        from metax_knowledge.online import connect_online_db

        root, _existing = self._repo("wave1promo")
        evidence_rel = "sources/evidence/wave1-promotion-evidence.md"
        evidence_path = root / evidence_rel
        evidence_path.parent.mkdir(parents=True, exist_ok=True)
        evidence_text = "# wave1 evidence\n\nindependent payload\n"
        evidence_path.write_text(evidence_text, encoding="utf-8")
        entry = upsert_entry(
            knowledge_key="inference:wave1-promoted:c500",
            comparison_id="cmp-wave1-promote",
            domain="inference",
            technology="sglang",
            contribution_kind="failure",
            title="Wave1 promoted failure boundary",
            observed_fact="wave1promomarker failure on c500.",
            hypothesis="Retry with smaller batch.",
            platform="c500",
            framework="sglang",
            sdk="3.10.2.6",
            branch="v0522",
            metrics={"failure_class": "oom"},
            conditions={"failure_class": "oom"},
            evidence_refs=[{"kind": "artifact", "path": evidence_rel}],
            source_event_ids=["evt-wave1-promote"],
            knowledge_home=self.home,
        )
        eid = entry["entry_id"]
        card_id = "inference/sglang/guides/wave1-online-promoted-draft"

        outside = self.tmp / "outside-evidence.md"
        outside.write_text("outside", encoding="utf-8")
        link = root / "sources" / "evidence" / "wave1-link.md"
        os.symlink(outside, link)
        with self.assertRaises(KnowledgeError):
            promote_online_to_offline_draft(
                root, eid, card_id=card_id, source_id="local-c500-observation",
                evidence_path="sources/evidence/wave1-link.md", knowledge_home=self.home,
            )
        evidence_dir = root / "sources" / "evidence" / "wave1-dir"
        evidence_dir.mkdir(parents=True, exist_ok=True)
        with self.assertRaises(KnowledgeError):
            promote_online_to_offline_draft(
                root, eid, card_id=card_id, source_id="local-c500-observation",
                evidence_path="sources/evidence/wave1-dir", knowledge_home=self.home,
            )
        self.assertFalse((root / "knowledge" / f"{card_id}.md").exists())

        draft = promote_online_to_offline_draft(
            root, eid, card_id=card_id, source_id="local-c500-observation",
            evidence_path=evidence_rel, actor="human:t", knowledge_home=self.home,
        )
        self.assertIn("observation_id", draft)
        obs_path = root / draft["observation_path"]
        self.assertTrue(obs_path.is_file())
        obs_doc = yaml.safe_load(obs_path.read_text(encoding="utf-8"))
        gov = load_governance(root)
        self.assertEqual(validate_schema(obs_doc, gov["schemas"]["observation"], draft["observation_path"]), [])
        self.assertEqual(obs_doc["verification_status"], "verified")
        self.assertEqual(obs_doc["original_material"]["resource"], evidence_rel)
        self.assertEqual(
            obs_doc["original_material"]["sha256"],
            hashlib.sha256(evidence_text.encode("utf-8")).hexdigest(),
        )
        card_path = root / "knowledge" / f"{card_id}.md"
        card_fm = yaml.safe_load(card_path.read_text(encoding="utf-8").split("---", 2)[1])
        self.assertEqual(card_fm["sources"][0]["observation"], draft["observation_id"])
        build_index(root)
        read_draft = cmd_read(root, card_id, status="draft")
        self.assertEqual(read_draft["matched_claims"], ["c1"])
        self.assertEqual(read_draft["unmatched_claims"], [])
        self.assertEqual(read_draft["claims"][0]["evidence_status"], "verified")
        self.assertFalse(any("evidence_blocked" in w for w in read_draft["warnings"]))

        # Make card stable and indexed before testing finalize gates.
        fm, body = card_fm, card_path.read_text(encoding="utf-8").split("---", 2)[2]
        fm["status"] = "stable"
        card_path.write_text(H.card_text(fm, body), encoding="utf-8")
        H.sync(root)
        build_index(root)

        with mock.patch(
            "metax_knowledge.lint.lint_repo",
            return_value=[{"path": f"knowledge/{card_id}.md", "code": "lint.bad", "message": "bad"}],
        ):
            with self.assertRaises(KnowledgeError) as ctx_lint:
                finalize_online_promotion(root, eid, card_id, knowledge_home=self.home)
        self.assertEqual(ctx_lint.exception.code, "promotion.lint_failed")
        self.assertEqual(get_entry(eid, knowledge_home=self.home)["status"], "active")

        excl = confirm_offline_error(
            root, card_id, rationale="wave1 exclude", scope={"platform": "c500"},
            knowledge_home=self.home,
        )
        with self.assertRaises(KnowledgeError) as ctx_ex:
            finalize_online_promotion(root, eid, card_id, knowledge_home=self.home)
        self.assertEqual(ctx_ex.exception.code, "promotion.card_excluded")
        clear_offline_exclusion(excl["exclusion_id"], knowledge_home=self.home)

        with mock.patch("metax_knowledge.query.cmd_search", return_value={"hits": []}):
            with self.assertRaises(KnowledgeError) as ctx_search:
                finalize_online_promotion(root, eid, card_id, knowledge_home=self.home)
        self.assertEqual(ctx_search.exception.code, "promotion.card_not_searchable")
        with mock.patch(
            "metax_knowledge.online.unified_search",
            return_value={"offline": [], "online": [], "counts": {"offline": 0, "online": 0}},
        ):
            with self.assertRaises(KnowledgeError) as ctx_search2:
                finalize_online_promotion(root, eid, card_id, knowledge_home=self.home)
        self.assertEqual(ctx_search2.exception.code, "promotion.card_not_searchable")
        self.assertEqual(get_entry(eid, knowledge_home=self.home)["status"], "active")

        finalized = finalize_online_promotion(
            root, eid, card_id, actor="human:t", knowledge_home=self.home
        )
        self.assertEqual(finalized["entry"]["status"], "promoted")
        self.assertEqual(finalized["promoted_card_id"], card_id)

        # promoted_card_id dedup when both layers return the same logical card.
        dedup_entry = upsert_entry(
            knowledge_key="inference:wave1-dedup:c500",
            comparison_id="cmp-wave1-dedup",
            domain="inference",
            technology="sglang",
            contribution_kind="observation",
            title="Wave1 promoted failure boundary",
            observed_fact="Wave1 promoted failure boundary dedup observation.",
            platform="c500",
            framework="sglang",
            knowledge_home=self.home,
        )
        con = connect_online_db(self.home)
        try:
            con.execute(
                "UPDATE online_entries SET promoted_card_id = ? WHERE entry_id = ?",
                (card_id, dedup_entry["entry_id"]),
            )
            con.commit()
        finally:
            con.close()
        unified = unified_search(
            root,
            query="Wave1 promoted failure boundary",
            platform="c500",
            include_offline=True,
            include_online=True,
            knowledge_home=self.home,
        )
        self.assertIn(card_id, [h["id"] for h in unified["offline"]])
        self.assertNotIn(dedup_entry["entry_id"], [e["entry_id"] for e in unified["online"]])

    def test_wave1_worker_curate_isolation_attribution_and_rel_path_refs(self) -> None:
        from unittest import mock

        from metax_knowledge.events import enqueue_curation, task_state

        root, _card_id = self._repo("wave1cur")
        task_a = enqueue_curation(
            "stale",
            summary="task alpha",
            target_ids=["missing/card/alpha"],
            payload={"signal_type": "stale", "card_id": "missing/card/alpha"},
            evidence_refs=[{"rel_path": "artifacts/task-alpha.json"}],
            knowledge_home=self.home,
        )
        task_b = enqueue_curation(
            "refutation",
            summary="task beta",
            target_ids=["missing/card/beta"],
            payload={"signal_type": "refutation", "card_id": "missing/card/beta"},
            evidence_refs=[{"rel_path": "artifacts/task-beta.json"}],
            knowledge_home=self.home,
        )

        def agent(_kind, _prompt):
            return {
                "online_actions": [
                    {"entry_id": "onl-missing-entry", "action": "supersede", "rationale": "missing"}
                ],
                "offline_proposals": [
                    {
                        "card_id": "missing/card/alpha",
                        "rationale": "alpha proposal",
                        "scope": {"platform": "c500"},
                        "evidence": [],
                        "suggested_action": "revise",
                        "suggested_patch": "patch text",
                    },
                    {
                        "card_id": "missing/card/beta",
                        "rationale": "beta proposal",
                        "scope": {"platform": "c500"},
                        "evidence": [],
                        "suggested_action": "revise",
                        "suggested_patch": "patch text",
                    },
                ],
            }

        original_create = knowledge_worker.create_curation_proposal

        def flaky_create(**kwargs):
            if kwargs.get("target_card_id") == "missing/card/beta":
                raise KnowledgeError("curation.proposal_bad", "beta rejected", exit_code=2)
            return original_create(**kwargs)

        with mock.patch.object(knowledge_worker, "create_curation_proposal", side_effect=flaky_create):
            res = knowledge_worker.process_once(
                knowledge_root=root,
                knowledge_home=self.home,
                mode="curate",
                agent_runner=agent,
                allow_offline_write=False,
            )
        self.assertEqual(len(res["proposal_ids"]), 1)
        self.assertEqual(len(res["proposal_errors"]), 1)
        self.assertEqual(res["proposal_errors"][0]["target"], "missing/card/beta")
        self.assertEqual(len(res["curation_errors"]), 1)
        proposal = get_proposal(res["proposal_ids"][0], knowledge_home=self.home)
        self.assertEqual(proposal["card_id"], "missing/card/alpha")
        self.assertEqual(proposal["source_signal_type"], "stale")
        self.assertEqual(proposal["source_event_id"], task_a["event_id"])
        self.assertIn("artifacts/task-alpha.json", proposal["evidence"])
        self.assertEqual(task_state(task_a["event_id"], knowledge_home=self.home)["status"], "done")
        self.assertEqual(task_state(task_b["event_id"], knowledge_home=self.home)["status"], "done")

    def test_ponytail_review_curation_security_and_edge_fixes(self) -> None:
        from metax_knowledge.curation import apply_curation_proposal, create_curation_proposal
        from metax_knowledge.events import enqueue_curation

        root, card_id = self._repo("ponytailmark")
        card_path = root / "knowledge" / f"{card_id}.md"
        orig_sha = hashlib.sha256(card_path.read_bytes()).hexdigest()

        # 1. Nested environment scope in confirm_offline_error must stay platform-scoped, not global.
        ex = confirm_offline_error(
            root,
            card_id,
            rationale="nested scope error on c500",
            scope={"environment": {"platform": "C500"}},
            knowledge_home=self.home,
        )
        self.assertEqual(ex["scope"], {"platform": "c500"})
        # Normalized path-form card_id works in list_offline_exclusions too.
        listed = list_offline_exclusions(card_id=f"knowledge/{card_id}.md", knowledge_home=self.home)
        self.assertEqual(len(listed), 1)

        # 2. Path traversal in promote_online_to_offline_draft and create_curation_proposal is blocked.
        ev_file = root / "logs" / "ev-check.txt"
        ev_file.parent.mkdir(parents=True, exist_ok=True)
        ev_file.write_text("verified evidence\n", encoding="utf-8")
        entry = upsert_entry(
            knowledge_key="inference:trav:c500",
            comparison_id="cmp-trav",
            domain="inference",
            technology="sglang",
            contribution_kind="observation",
            title="trav test",
            observed_fact="Observed fact.",
            platform="c500",
            framework="sglang",
            branch="Release/v0.5.22",
            knowledge_home=self.home,
        )
        with self.assertRaises(KnowledgeError) as cm_trav:
            promote_online_to_offline_draft(
                root,
                entry["entry_id"],
                card_id="inference/sglang/guides/../../../../tmp/pwned-test",
                source_id="local-c500-observation",
                evidence_path="logs/ev-check.txt",
                knowledge_home=self.home,
            )
        self.assertEqual(cm_trav.exception.code, "curation.card_id")
        with self.assertRaises(KnowledgeError):
            create_curation_proposal(
                card_id,
                proposal_id="../../evil-prop",
                knowledge_root=root,
                rationale="traversal",
                knowledge_home=self.home,
            )

        # 3. Full-card frontmatter patch on an already-stable card succeeds when keeping status: stable.
        before_text = card_path.read_text(encoding="utf-8")
        patched_full = before_text.replace("ponytailmark stable fact", "ponytailmark revised stable fact")
        prop = create_curation_proposal(
            card_id,
            knowledge_root=root,
            rationale="fix wording on stable card",
            suggested_action="revise",
            suggested_patch=patched_full,
            card_sha256=orig_sha,
            knowledge_home=self.home,
        )
        applied = apply_curation_proposal(
            prop["proposal_id"], knowledge_root=root, actor="human", knowledge_home=self.home
        )
        self.assertEqual(applied["status"], "applied")
        self.assertIn("ponytailmark revised stable fact", card_path.read_text(encoding="utf-8"))

        # 4. Incomparable scan with empty direct_hits/potential_impacts is enqueued, not skipped_no_impact.
        incomp = enqueue_from_version_scan(
            {
                "comparable": False,
                "status": "blocked",
                "blocked_reason": "remote_only",
                "direct_hits": [],
                "potential_impacts": [],
            },
            knowledge_home=self.home,
        )
        self.assertEqual(incomp["status"], "enqueued")
        self.assertTrue(incomp["needs_evidence"])

        # 5. Worker agent cannot execute disallowed 'promote' or 'approve' online actions.
        cur_task = enqueue_curation(
            "stale", summary="check online", target_ids=[entry["entry_id"]], knowledge_home=self.home
        )
        self.assertEqual(cur_task["status"], "enqueued")
        res = knowledge_worker.process_once(
            knowledge_root=root,
            knowledge_home=self.home,
            mode="curate",
            agent_runner=lambda _k, _p: {
                "online_actions": [
                    {"entry_id": entry["entry_id"], "action": "promote", "rationale": "bypass"},
                    {"entry_id": entry["entry_id"], "action": "approve", "rationale": "bypass"},
                ]
            },
        )
        self.assertEqual(len(res["curation_errors"]), 2)
        self.assertEqual(get_entry(entry["entry_id"], knowledge_home=self.home)["status"], "active")
        with self.assertRaises(KnowledgeError):
            curate_online_entry(
                entry["entry_id"], "promote", actor="human", rationale="empty card", knowledge_home=self.home
            )

    def test_independent_review_m5_m6_m7_and_s3_regressions(self) -> None:
        import os
        from unittest import mock

        from metax_knowledge import proposals as proposals_mod
        from metax_knowledge.curation import apply_curation_proposal, create_curation_proposal
        from metax_knowledge.curation_common import card_file

        root, card_id = self._repo("indrevmark")
        card_path = root / "knowledge" / f"{card_id}.md"

        # M5: Rollback must reject creating two simultaneously active sibling versions.
        e1 = upsert_entry(
            knowledge_key="inference:m5sib:c500",
            comparison_id="cmp-m5-1",
            domain="inference",
            technology="sglang",
            contribution_kind="observation",
            title="m5 sibling",
            observed_fact="Original fact",
            platform="c500",
            framework="sglang",
            source_event_ids=["evt-m5-1"],
            knowledge_home=self.home,
        )
        wd = curate_online_entry(
            e1["entry_id"], "withdraw", actor="human", rationale="withdraw v1", knowledge_home=self.home
        )
        e2 = upsert_entry(
            knowledge_key="inference:m5sib:c500",
            comparison_id="cmp-m5-2",
            domain="inference",
            technology="sglang",
            contribution_kind="observation",
            title="m5 sibling",
            observed_fact="Newer verified fact",
            platform="c500",
            framework="sglang",
            source_event_ids=["evt-m5-2"],
            knowledge_home=self.home,
        )
        self.assertEqual(e2["entry_id"], f"{e1['entry_id']}-v2")
        with self.assertRaises(KnowledgeError) as cm_m5:
            rollback_online_audit(wd["audit"]["audit_id"], knowledge_home=self.home)
        self.assertEqual(cm_m5.exception.code, "curation.active_sibling_exists")
        self.assertEqual(get_entry(e1["entry_id"], knowledge_home=self.home)["status"], "withdrawn")
        self.assertEqual(get_entry(e2["entry_id"], knowledge_home=self.home)["status"], "active")

        # M6.1: Audit failure in apply_curation_proposal must restore card file and leave proposal pending.
        orig_text = card_path.read_text(encoding="utf-8")
        orig_sha = hashlib.sha256(orig_text.encode("utf-8")).hexdigest()
        prop = create_curation_proposal(
            card_id,
            knowledge_root=root,
            rationale="deprecate with audit fault",
            suggested_action="deprecate",
            card_sha256=orig_sha,
            knowledge_home=self.home,
        )
        with mock.patch.object(proposals_mod, "record_audit", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                apply_curation_proposal(
                    prop["proposal_id"], knowledge_root=root, actor="human", knowledge_home=self.home
                )
        self.assertEqual(card_path.read_text(encoding="utf-8"), orig_text)
        self.assertEqual(get_proposal(prop["proposal_id"], knowledge_home=self.home)["status"], "pending")

        # M6.2: Concurrent draft creation hitting FileExistsError must NOT delete pre-existing card.
        ev_file = root / "logs" / "m62-ev.txt"
        ev_file.parent.mkdir(parents=True, exist_ok=True)
        ev_file.write_text("evidence\n", encoding="utf-8")
        target_cid = "inference/sglang/guides/m62-concurrent-card"
        target_path = root / "knowledge" / f"{target_cid}.md"
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text("pre-existing winner card\n", encoding="utf-8")
        # Force past the upfront exists() check to simulate concurrent writer creating target_path.
        from metax_knowledge import promotion as promotion_mod

        orig_write = promotion_mod._write_new_text

        def racing_write(path: Path, text: str) -> None:
            if path == target_path:
                raise FileExistsError(str(path))
            orig_write(path, text)

        with mock.patch.object(Path, "exists", return_value=False), mock.patch.object(
            promotion_mod, "_write_new_text", side_effect=racing_write
        ):
            with self.assertRaises(FileExistsError):
                promote_online_to_offline_draft(
                    root,
                    e2["entry_id"],
                    card_id=target_cid,
                    source_id="local-c500-observation",
                    evidence_path="logs/m62-ev.txt",
                    knowledge_home=self.home,
                )
        self.assertEqual(target_path.read_text(encoding="utf-8"), "pre-existing winner card\n")
        target_path.unlink()

        # M6.3: card_file rejects parent-directory symlink escaping knowledge/.
        outside = self.tmp / "outside-dir"
        outside.mkdir()
        sym_parent = root / "knowledge" / "symlinked-dir"
        sym_parent.symlink_to(outside)
        with self.assertRaises(KnowledgeError) as cm_sym:
            card_file(root, "symlinked-dir/escape-card")
        self.assertEqual(cm_sym.exception.code, "curation.card_symlink")

        # M7: finalize_online_promotion rejects wrong card and stale revision after entry update.
        draft_cid = "inference/sglang/guides/m7-promoted-card"
        draft = promote_online_to_offline_draft(
            root,
            e2["entry_id"],
            card_id=draft_cid,
            source_id="local-c500-observation",
            evidence_path="logs/m62-ev.txt",
            knowledge_home=self.home,
        )
        draft_path = Path(draft["card_path"])
        draft_path.write_text(
            draft_path.read_text(encoding="utf-8").replace("status: draft", "status: stable", 1),
            encoding="utf-8",
        )
        build_index(root)
        # Wrong existing stable card cannot finalize e2.
        with self.assertRaises(KnowledgeError) as cm_m7_wrong:
            finalize_online_promotion(root, e2["entry_id"], card_id, knowledge_home=self.home)
        self.assertEqual(cm_m7_wrong.exception.code, "promotion.identity_mismatch")
        # Updating e2 to revision 2 invalidates finalizing with the revision-1 stable card.
        curate_online_entry(
            e2["entry_id"],
            "update",
            actor="human",
            rationale="bump rev to 2",
            updates={"hypothesis": "refined"},
            knowledge_home=self.home,
        )
        with self.assertRaises(KnowledgeError) as cm_m7_rev:
            finalize_online_promotion(root, e2["entry_id"], draft_cid, knowledge_home=self.home)
        self.assertEqual(cm_m7_rev.exception.code, "promotion.identity_mismatch")

        # S3: enqueue_from_refutation resolves METAX_KNOWLEDGE_HOME env var when knowledge_home=None.
        prev_env = os.environ.get("METAX_KNOWLEDGE_HOME")
        os.environ["METAX_KNOWLEDGE_HOME"] = str(self.home)
        try:
            ref_res = enqueue_from_refutation(
                event_id="evt-s3-c550",
                entry_id=e2["entry_id"],
                observed_scope={"platform": "c550", "framework": "sglang"},
                summary="c550 behaves differently",
            )
            self.assertEqual(ref_res["scope_relation"], "scope_split")
            self.assertFalse(ref_res["same_scope"])
        finally:
            if prev_env is None:
                os.environ.pop("METAX_KNOWLEDGE_HOME", None)
            else:
                os.environ["METAX_KNOWLEDGE_HOME"] = prev_env


if __name__ == "__main__":
    unittest.main()
