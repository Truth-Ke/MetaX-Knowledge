"""Governance contribution, tags, sources, stable blockers, and review CLI tests."""

from __future__ import annotations

import copy
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402
from metax_knowledge.lint import lint_repo  # noqa: E402
from metax_knowledge.loader import card_digest, load_repo  # noqa: E402

TAGS = ["task.validation", "topic.precision"]


def minimal_repo(base: Path) -> Path:
    """Synthetic repo with no live cards, review events, or local observation data."""
    root = Path(base)
    root.mkdir(parents=True, exist_ok=True)
    shutil.copytree(H.ROOT / "governance", root / "governance")
    # Keep immutable source metadata needed by fixtures, but not live local
    # observations/evidence or review events (they belong to the live cards).
    shutil.copytree(
        H.ROOT / "sources" / "registry",
        root / "sources" / "registry",
        ignore=shutil.ignore_patterns("local-c500-observation.yaml"),
    )
    shutil.copytree(H.ROOT / "sources" / "snapshots", root / "sources" / "snapshots")
    # Fixture for restricted-source/local_only cases; do not depend on live KB metadata.
    (root / "sources" / "registry" / "metax-sglang-wiki.yaml").write_text(yaml.safe_dump({
        "kind": "wiki", "canonical_uri": "https://github.com/Truth-Ke/metax-sglang-wiki",
        "owner": "Truth-Ke", "access": "unknown", "license": "unknown",
    }, sort_keys=False), encoding="utf-8")
    (root / "sources" / "observations").mkdir(parents=True, exist_ok=True)
    (root / "knowledge").mkdir(exist_ok=True)
    (root / "artifacts").mkdir(exist_ok=True)
    H.sync(root)
    return root


def promote(root: Path, rel: str, fm: dict, body: str = "## 说明\n\nbody\n", *,
            actor: str = "process:codex-source-review", verified: bool = False,
            at: str = "2026-12-16T10:00:00Z", **_ignored) -> None:
    """Write a stable card directly; status alone drives visibility."""
    fm = copy.deepcopy(fm)
    fm["status"] = "stable"
    if verified:
        fm["verified"] = {"by": actor, "at": at}
    else:
        fm.pop("verified", None)
    H.write_card(root, rel, fm, body)
    H.sync(root)


class GovernanceDesignTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.base = Path(self.td.name)

    def tearDown(self):
        self.td.cleanup()

    def repo(self, name="repo"):
        return minimal_repo(self.base / name)

    def codes(self, root, rel_suffix=None):
        errs = lint_repo(root)
        if rel_suffix:
            errs = [e for e in errs if e["path"].endswith(rel_suffix)]
        return {e["code"] for e in errs}

    def test_controlled_tags_for_stable_and_legacy_drafts_allowed(self):
        root = self.repo()
        H.write_card(root, "knowledge/inference/sglang/guides/legacy-draft.md", H.base_card(), "## 说明\n\nbody\n")
        H.sync(root)
        self.assertEqual(lint_repo(root), [])
        promote(root, "knowledge/inference/sglang/guides/legacy-stable.md", H.base_card(tags=["sglang", "fixture"]))
        codes = self.codes(root, "legacy-stable.md")
        self.assertTrue({"tag.unknown", "tag.task", "tag.topic"} <= codes, codes)

    def test_status_separate_from_optional_verified_and_process_reviewer(self):
        root = self.repo()
        rel = "knowledge/inference/sglang/guides/good.md"
        fm = H.base_card(tags=TAGS)
        promote(root, rel, fm, actor="process:codex-source-review", verified=False)
        self.assertEqual(lint_repo(root), [])
        card = load_repo(root).cards_by_id["inference/sglang/guides/good"]
        self.assertEqual(card["fm"]["status"], "stable")
        self.assertNotIn("verified", card["fm"])
        self.assertEqual(card["workflow_stage"], "stable")
        # Explicit verified is optional; canonical actor + UTC timestamp accepted.
        p = root / rel
        text = p.read_text(encoding="utf-8").replace(
            "status: stable\n", "status: stable\nverified:\n  by: process:codex-source-review\n  at: '2026-12-16T10:00:00Z'\n", 1
        )
        p.write_text(text, encoding="utf-8")
        H.sync(root)
        self.assertEqual(lint_repo(root), [])
        # Forged actor format / malformed date rejected.
        p.write_text(text.replace("by: process:codex-source-review", "by: someone_else", 1), encoding="utf-8")
        self.assertIn("review.forged_verified", self.codes(root, "good.md"))
        p.write_text(text.replace("2026-12-16T10:00:00Z", "not-a-date", 1), encoding="utf-8")
        self.assertIn("review.forged_verified", self.codes(root, "good.md"))

    def test_source_roles_and_local_material_relative_paths(self):
        root = self.repo()
        (root / "sources/evidence").mkdir(parents=True)
        (root / "sources/evidence/note.md").write_text("local note\n", encoding="utf-8")
        (root / "evidence").mkdir()
        (root / "evidence/observation.txt").write_text("evidence\n", encoding="utf-8")
        fm = H.base_card(tags=TAGS)
        fm["sources"] = [
            {"key": "mat1", "resource": "sources/evidence/note.md", "role": "reference"},
            {"key": "mat2", "resource": "evidence/observation.txt", "role": "primary"},
        ]
        fm["claims"][0]["evidence"] = ["mat1", "mat2"]
        H.write_card(root, "knowledge/inference/sglang/guides/local.md", fm, "## 说明\n\nbody\n")
        H.sync(root)
        self.assertEqual(lint_repo(root), [])
        # Bad role is rejected; remote URL still requires snapshot/observation.
        fm_bad = H.base_card(tags=TAGS)
        fm_bad["sources"] = [{"key": "mat", "resource": "evidence/observation.txt", "role": "made_up"}]
        fm_bad["claims"][0]["evidence"] = ["mat"]
        H.write_card(root, "knowledge/inference/sglang/guides/bad-role.md", fm_bad, "## 说明\n\nbody\n")
        fm_remote = H.base_card(tags=TAGS)
        fm_remote["sources"] = [{"key": "env", "resource": "https://example.invalid/raw.txt"}]
        H.write_card(root, "knowledge/inference/sglang/guides/bad-remote.md", fm_remote, "## 说明\n\nbody\n")
        self.assertIn("schema.enum", self.codes(root, "bad-role.md"))
        self.assertIn("source.target", self.codes(root, "bad-remote.md"))

    def test_stable_blocks_migration_only_and_gaps(self):
        root = self.repo()
        mig = H.base_card(tags=TAGS, claims=[{
            "id": "m1", "kind": "migration", "section": "说明",
            "scope": {"platforms": "unknown"}, "evidence": ["env"],
        }])
        promote(root, "knowledge/inference/sglang/guides/mig.md", mig)
        self.assertIn("stable.migration_only", self.codes(root, "mig.md"))
        gaps = H.base_card(tags=TAGS, gaps=["待核实"])
        promote(root, "knowledge/inference/sglang/guides/gaps.md", gaps)
        self.assertIn("stable.gaps", self.codes(root, "gaps.md"))

    def test_local_only_stable_requires_first_party_evidence(self):
        root = self.repo("no-reason")
        fm = H.base_card(tags=TAGS, local_only=True)
        promote(root, "knowledge/inference/sglang/guides/local-no-reason.md", fm)
        self.assertEqual(lint_repo(root), [])
        # Wiki-only migration evidence cannot be a first-party rubberstamp.
        root2 = self.repo("weak-source")
        wiki = {
            "key": "wiki",
            "snapshot": "sglang-wiki-1a77feb1",
            "resource": "https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/hypotheses/hyp-c550-fp4.yaml",
        }
        fm2 = H.base_card(tags=TAGS, local_only=True, sources=[wiki])
        fm2["claims"] = [{
            "id": "c1", "kind": "code", "section": "说明",
            "scope": {"platforms": ["c500"]}, "evidence": ["wiki"],
        }]
        promote(root2, "knowledge/inference/sglang/guides/local-weak.md", fm2)
        codes2 = self.codes(root2, "local-weak.md")
        self.assertIn("stable.local_only_evidence", codes2)
        self.assertNotIn("stable.migration_only", codes2)
        # First-party snapshot is eligible (narrow scope).
        root3 = self.repo("eligible")
        fm3 = H.base_card(tags=TAGS, local_only=True)
        promote(root3, "knowledge/inference/sglang/guides/local-ok.md", fm3)
        self.assertEqual(lint_repo(root3), [])
        # Distribution metadata must not be deleted to unlock restricted-source cards.
        root4 = self.repo("metadata")
        fm4 = H.base_card(tags=TAGS, local_only=True, sources=[wiki])
        fm4["claims"] = [{"id": "c1", "kind": "code", "section": "说明",
                          "scope": {"platforms": ["c500"]}, "evidence": ["wiki"]}]
        H.write_card(root4, "knowledge/inference/sglang/guides/meta.md", fm4, "## 说明\n\nbody\n")
        H.sync(root4)
        self.assertEqual(lint_repo(root4), [])
        del fm4["local_only"]
        H.write_card(root4, "knowledge/inference/sglang/guides/meta.md", fm4, "## 说明\n\nbody\n")
        H.sync(root4)
        self.assertIn("local_only.required", self.codes(root4, "meta.md"))

    def test_local_only_retired_historical_conjecture_requires_deprecation_reason(self):
        root = self.repo()
        wiki = {
            "key": "wiki",
            "snapshot": "sglang-wiki-1a77feb1",
            "resource": "https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/hypotheses/hyp-c550-fp4.yaml",
        }
        fm = H.base_card(tags=["hypothesis"], local_only=True, gaps=["历史假设待核实"], sources=[wiki],
                         type="Concept", status="deprecated",
                         deprecated_reason="historical conjecture retired as local-only")
        fm["title"] = "Historical conjecture"
        fm["claims"] = [{
            "id": "m1", "kind": "migration", "section": "说明",
            "scope": {"platforms": "unknown"}, "evidence": ["wiki"],
        }]
        H.write_card(root, "knowledge/metax/maca/concepts/hyp-test.md", fm, "## 说明\n\nbody\n")
        H.sync(root)
        self.assertEqual(lint_repo(root), [])
        card = load_repo(root).cards_by_id["metax/maca/concepts/hyp-test"]
        self.assertEqual(card["fm"]["status"], "deprecated")
        self.assertTrue(card["fm"]["local_only"])
        self.assertEqual(card["workflow_stage"], "deprecated")
        # A local_only deprecated record needs an explicit reason when no note exists.
        H.write_card(root, "knowledge/metax/maca/concepts/hyp-test.md", H.base_card(
            tags=["hypothesis"], local_only=True, gaps=["历史假设待核实"], sources=[wiki],
            type="Concept", status="deprecated"), "## 说明\n\nbody\n")
        H.sync(root)
        self.assertIn("review.local_only_retire_reason", {e["code"] for e in lint_repo(root)})

    def test_experimental_stable_requires_matched_complete_observation_and_hash(self):
        body = "## 说明\n\nbody\n"
        obs_base = {
            "kind": "experiment", "title": "c500 run", "source_id": "metax-sglang",
            "observed_at": "2026-12-17", "environment": {"chip": "c500"},
            "original_material": {"resource": "sources/evidence/result.txt"},
            "verification_status": "verified", "gaps": [],
        }

        def setup(name, obs_over=None):
            root = self.repo(name)
            (root / "sources/evidence").mkdir(parents=True, exist_ok=True)
            data = b"result=1\n"
            (root / "sources/evidence/result.txt").write_bytes(data)
            obs = copy.deepcopy(obs_base)
            obs["original_material"]["sha256"] = hashlib.sha256(data).hexdigest()
            if obs_over:
                obs_over(obs)
            (root / "sources/observations/obs-test.yaml").write_text(yaml.safe_dump(obs, sort_keys=False), encoding="utf-8")
            fm = H.base_card(tags=TAGS, support_status="experimental")
            fm["sources"] = [{"key": "obs", "observation": "obs-test", "resource": "sources/observations/obs-test.yaml"}]
            fm["claims"] = [{
                "id": "c1", "kind": "experiment", "section": "说明",
                "scope": {"platforms": ["c500"]}, "evidence": ["obs"],
            }]
            promote(root, "knowledge/inference/sglang/guides/exp.md", fm, body)
            return root

        ok = setup("ok")
        self.assertEqual(lint_repo(ok), [])
        mismatch = setup("platform", lambda o: o["environment"].update({"chip": "c550"}))
        self.assertIn("stable.experimental_observation", self.codes(mismatch, "exp.md"))
        partial = setup("partial", lambda o: o.update({"verification_status": "partial"}))
        self.assertIn("stable.experimental_observation", self.codes(partial, "exp.md"))
        gapped = setup("gaps", lambda o: o.update({"gaps": ["only one shape"]}))
        self.assertIn("stable.experimental_observation", self.codes(gapped, "exp.md"))
        bad_hash = setup("hash", lambda o: o["original_material"].update({"sha256": "0" * 64}))
        codes = self.codes(bad_hash, "exp.md")
        self.assertTrue({"stable.experimental_observation", "stable.experimental_original_hash"} <= codes, codes)

    def test_no_review_events_required_and_legacy_logs_are_ignored(self):
        root = self.repo("clean")
        rel = "knowledge/inference/sglang/guides/card.md"
        promote(root, rel, H.base_card(tags=TAGS))
        self.assertFalse((root / "logs" / "reviews").exists())
        self.assertEqual(lint_repo(root), [])
        # Legacy/bogus event files do not affect status, visibility, or lint.
        d = root / "logs" / "reviews"
        d.mkdir(parents=True)
        (d / "approve-bogus.yaml").write_text(yaml.safe_dump({
            "event_id": "approve-bogus", "action": "approve", "card_id": "inference/sglang/guides/card",
            "digest": "0" * 64, "actor": "hand", "at": "not-a-date",
        }, sort_keys=False), encoding="utf-8")
        (d / "broken.yaml").write_text("not: [valid: yaml\n", encoding="utf-8")
        repo = load_repo(root)
        card = repo.cards_by_id["inference/sglang/guides/card"]
        self.assertEqual(card["workflow_stage"], "stable")
        self.assertEqual(lint_repo(root), [])
        # Draft status remains draft and is not injected into stable by events.
        H.write_card(root, "knowledge/inference/sglang/guides/draft.md", H.base_card(), "## 说明\n\nbody\n")
        H.sync(root)
        self.assertEqual(load_repo(root).cards_by_id["inference/sglang/guides/draft"]["workflow_stage"], "draft")

    def test_repository_lint_clean(self):
        # Status drives lint; legacy review logs are read-only history.
        self.assertEqual(lint_repo(H.ROOT), [])


class ReviewCliTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = minimal_repo(Path(self.td.name) / "repo")

    def tearDown(self):
        self.td.cleanup()

    def run_review(self, *args):
        p = H.run_cli("knowledge_review.py", self.root, list(args))
        try:
            data = json.loads(p.stdout)
        except json.JSONDecodeError:
            data = None
        return p.returncode, data, p.stdout, p.stderr

    def add_card(self, rel, **over):
        fm = H.base_card(tags=TAGS, **over)
        H.write_card(self.root, rel, fm, "## 说明\n\nbody\n")
        H.sync(self.root)
        return rel[len("knowledge/"):-3]

    def snapshot_tree(self):
        return {
            p.relative_to(self.root).as_posix(): p.read_bytes()
            for p in sorted(self.root.rglob("*")) if p.is_file() and "artifacts" not in p.parts
        }

    def test_legacy_write_commands_refuse_and_write_nothing(self):
        cid = self.add_card("knowledge/inference/sglang/guides/good.md")
        before = self.snapshot_tree()
        cmds = [
            ["submit", cid, "--actor", "process:codex-author", "--reason", "draft ready", "--json"],
            ["approve", cid, "--actor", "process:codex-source-review", "--reason", "review", "--json"],
            ["reject", cid, "--actor", "process:codex-source-review", "--reason", "no", "--json"],
            ["retire", cid, "--actor", "process:codex-source-review", "--reason", "old", "--replaced-by", cid, "--json"],
        ]
        for cmd in cmds:
            rc, d, out, err = self.run_review(*cmd)
            self.assertNotEqual(rc, 0, (cmd, out, err))
            self.assertFalse(d["ok"])
            self.assertEqual(d["error"]["code"], "review.pr_flow_required")
            self.assertIn("PR", d["error"]["hint"] + d["error"]["message"])
        # Non-JSON invocation also prints a clear PR-flow error and exits non-zero.
        rc, d, out, err = self.run_review("submit", cid, "--actor", "process:codex-author", "--reason", "ready")
        self.assertNotEqual(rc, 0)
        self.assertIn("PR", err)
        self.assertEqual(self.snapshot_tree(), before)
        self.assertFalse((self.root / "logs" / "reviews").exists())
        self.assertEqual(load_repo(self.root).cards_by_id[cid]["fm"]["status"], "draft")

    def test_history_read_only_compatibility(self):
        cid = self.add_card("knowledge/inference/sglang/guides/history.md")
        repo = load_repo(self.root)
        digest = card_digest(repo, repo.cards_by_id[cid])
        d = self.root / "logs" / "reviews"
        d.mkdir(parents=True)
        events = [
            {"event_id": "submit-1", "action": "submit", "card_id": cid, "digest": digest,
             "actor": "process:codex-author", "at": "2026-12-16T09:00:00Z", "reason": "draft ready"},
            {"event_id": "approve-1", "action": "approve", "card_id": cid, "digest": digest,
             "actor": "process:codex-source-review", "at": "2026-12-16T10:00:00Z", "reason": "reviewed"},
        ]
        for ev in events:
            (d / f"{ev['event_id']}.yaml").write_text(yaml.safe_dump(ev, sort_keys=False), encoding="utf-8")
        before = self.snapshot_tree()
        rc, data, out, err = self.run_review("history", cid, "--json")
        self.assertEqual(rc, 0, out + err)
        self.assertTrue(data["ok"])
        self.assertEqual([e["action"] for e in data["events"]], ["submit", "approve"])
        self.assertTrue(all(e["current_digest_matches"] for e in data["events"]))
        self.assertEqual(data["status"], "draft")
        self.assertEqual(data["workflow_stage"], "draft")
        rc, data, out, err = self.run_review("history", "--json")
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(data["count"], 2)
        rc, data, out, err = self.run_review("history", "inference/sglang/guides/missing", "--json")
        self.assertEqual(rc, 4)
        self.assertEqual(data["error"]["code"], "review.unknown_card")
        self.assertEqual(self.snapshot_tree(), before)


if __name__ == "__main__":
    unittest.main()
