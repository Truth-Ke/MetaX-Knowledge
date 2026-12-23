"""PR 02 governance, lint, verified/deprecation rules, sources, and navigation checks."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402
from metax_knowledge.lint import lint_repo  # noqa: E402
from metax_knowledge.loader import load_repo  # noqa: E402

TAGS = ["task.validation", "topic.precision"]


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = H.synthetic_repo(Path(self.td.name) / "repo")
        H.sync(self.root)

    def copy_real_card(self, rel: str) -> None:
        dst = self.root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(H.ROOT / rel, dst)
        H.sync(self.root)

    def tearDown(self):
        self.td.cleanup()

    def codes(self):
        return {e["code"] for e in lint_repo(self.root)}

    def test_real_repo_lint_clean_and_sync_indexes_check(self):
        self.assertEqual(lint_repo(H.ROOT), [])
        p = H.run_cli("knowledge_ingest.py", H.ROOT, ["sync-indexes", "--check", "--json"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        # single-card lint scope
        p = H.run_cli("knowledge_lint.py", H.ROOT, ["--json", "--path", "knowledge/inference/sglang/capabilities/normal-int8-flag.md"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_illegal_status_and_unknown_field(self):
        rel = "knowledge/inference/sglang/guides/illegal-status.md"
        p = H.write_card(self.root, rel, H.base_card(), "## 说明\n\nbody\n")
        H.sync(self.root)
        text = p.read_text(encoding="utf-8").replace("status: draft", 'status: "supported"', 1)
        p.write_text(text, encoding="utf-8")
        self.assertIn("schema.enum", self.codes())
        # unknown field
        text2 = p.read_text(encoding="utf-8").replace("status: \"supported\"", "status: draft\nsurprise_field: 1", 1)
        p.write_text(text2, encoding="utf-8")
        self.assertIn("schema.unknown_field", self.codes())

    def test_dangling_anchor_evidence_and_duplicate_yaml_key(self):
        rel = "knowledge/kernel/shared/operators/grouped-gemm.md"
        self.copy_real_card(rel)
        p = self.root / rel
        original = p.read_text(encoding="utf-8")
        mutated = original.replace("section: 契约", "section: 不存在", 1)
        mutated = mutated.replace("  - wiki", "  - missing_key")
        p.write_text(mutated, encoding="utf-8")
        codes = self.codes()
        self.assertIn("claim.anchor", codes)
        self.assertIn("claim.dangling_evidence", codes)
        # duplicate YAML key in frontmatter
        p.write_text(original.replace("title: ", "title: dup\ntitle: ", 1), encoding="utf-8")
        self.assertIn("yaml.invalid", self.codes())

    def test_unquoted_date_and_numeric_branch_rejected(self):
        rel = "knowledge/inference/sglang/capabilities/normal-int8-flag.md"
        self.copy_real_card(rel)
        p = self.root / rel
        original = p.read_text(encoding="utf-8")
        p.write_text(original.replace("created_at: '2026-12-17'", "created_at: 2026-12-17", 1).replace('created_at: "2026-12-17"', "created_at: 2026-12-17", 1), encoding="utf-8")
        self.assertIn("yaml.invalid", self.codes())
        p.write_text(original, encoding="utf-8")
        # unquoted branch 0522 parses as int 338 -> schema.type
        p.write_text(original.replace("branch: v0522", "branch: 0522", 1), encoding="utf-8")
        self.assertIn("schema.type", self.codes())

    def test_stable_status_without_events_still_enforces_evidence(self):
        self.assertFalse((self.root / "logs" / "reviews").exists())
        fm = H.base_card(status="stable", tags=TAGS)
        fm["claims"][0]["evidence"] = []
        H.write_card(self.root, "knowledge/inference/sglang/guides/bad-stable.md", fm, "## 说明\n\nbody\n")
        H.sync(self.root)
        codes = self.codes()
        self.assertIn("claim.empty_evidence", codes)
        self.assertNotIn("review.approval_missing", codes)
        # Valid stable card needs no approval events; workflow_stage equals status.
        H.write_card(self.root, "knowledge/inference/sglang/guides/good.md",
                     H.base_card(status="stable", tags=TAGS), "## 说明\n\nbody\n")
        H.sync(self.root)
        (self.root / "knowledge/inference/sglang/guides/bad-stable.md").unlink()
        H.sync(self.root)
        self.assertEqual(lint_repo(self.root), [])
        card = load_repo(self.root).cards_by_id["inference/sglang/guides/good"]
        self.assertEqual(card["workflow_stage"], "stable")

    def test_verified_optional_format_validation_and_deprecation(self):
        rel = "knowledge/inference/sglang/guides/verified.md"
        # Optional: stable card without verified is valid without any event log.
        H.write_card(self.root, rel, H.base_card(status="stable", tags=TAGS), "## 说明\n\nbody\n")
        H.sync(self.root)
        self.assertEqual(lint_repo(self.root), [])
        # Valid canonical actor + UTC timestamp is accepted.
        fm = H.base_card(status="stable", tags=TAGS,
                         verified={"by": "process:codex-source-review", "at": "2026-12-16T10:00:00Z"})
        H.write_card(self.root, rel, fm, "## 说明\n\nbody\n")
        H.sync(self.root)
        self.assertEqual(lint_repo(self.root), [])
        # Forged actor format / malformed timestamp rejected (no sync: strict loader would also reject).
        for forged in ({"by": "hand", "at": "2026-12-16T10:00:00Z"},
                       {"by": "human:reviewer", "at": "2026-12-16 10:00"}):
            fm["verified"] = forged
            H.write_card(self.root, rel, fm, "## 说明\n\nbody\n")
            self.assertIn("review.forged_verified", self.codes())
        # Deprecated cards need no retire event, but replaced_by must be valid.
        fm_dep = H.base_card(status="deprecated", tags=TAGS)
        H.write_card(self.root, rel, fm_dep, "## 说明\n\nbody\n")
        H.sync(self.root)
        self.assertEqual(lint_repo(self.root), [])
        fm_dep["replaced_by"] = "inference/sglang/guides/verified"
        H.write_card(self.root, rel, fm_dep, "## 说明\n\nbody\n")
        H.sync(self.root)
        self.assertIn("review.replaced_by_self", self.codes())
        fm_dep["replaced_by"] = "inference/sglang/guides/missing"
        H.write_card(self.root, rel, fm_dep, "## 说明\n\nbody\n")
        H.sync(self.root)
        self.assertIn("review.replaced_by_missing", self.codes())
        # local_only deprecated card retains explicit deprecation reason gate.
        fm_loc = H.base_card(status="deprecated", tags=TAGS, local_only=True,
                             deprecated_reason="historical conjecture retired as local-only")
        H.write_card(self.root, rel, fm_loc, "## 说明\n\nbody\n")
        H.sync(self.root)
        self.assertEqual(lint_repo(self.root), [])
        del fm_loc["deprecated_reason"]
        H.write_card(self.root, rel, fm_loc, "## 说明\n\nbody\n")
        H.sync(self.root)
        self.assertIn("review.local_only_retire_reason", self.codes())

    def test_source_sha_mismatch_and_unsafe_local_path(self):
        fm = H.base_card()
        fm["sources"][0]["resource"] = "https://github.com/MetaX-MACA/sglang/blob/0000000000000000000000000000000000000000/python/sglang/srt/environ.py"
        H.write_card(self.root, "knowledge/inference/sglang/guides/bad-src.md", fm, "## 说明\n\nbody\n")
        fm2 = H.base_card()
        fm2["sources"][0]["resource"] = "../outside.yaml"
        H.write_card(self.root, "knowledge/inference/sglang/guides/bad-path.md", fm2, "## 说明\n\nbody\n")
        H.sync(self.root)
        codes = self.codes()
        self.assertIn("source.sha_mismatch", codes)
        self.assertIn("source.local_path", codes)

    def test_route_profile_and_navigation_drift_preserve_intro(self):
        bad = H.write_card(self.root, "knowledge/kernel/mctlass/operators/bad-route.md", H.base_card(type="Operator"), "body\n")
        self.assertIn("path.route", self.codes())
        bad.unlink()
        idx = self.root / "knowledge/index.md"
        intro = "手写导语：只读导航。\n\n"
        text = idx.read_text(encoding="utf-8")
        idx.write_text(intro + text, encoding="utf-8")
        # sync index preserves intro
        H.sync(self.root)
        self.assertTrue(idx.read_text(encoding="utf-8").startswith(intro + "---\nokf_version"))
        # hand edit generated summary -> check fails; explicit sync repairs and keeps intro
        idx.write_text(idx.read_text(encoding="utf-8").replace("## 直属知识卡", "## 手改标题"), encoding="utf-8")
        p = H.run_cli("knowledge_ingest.py", self.root, ["sync-indexes", "--check", "--json"])
        self.assertNotEqual(p.returncode, 0)
        H.sync(self.root)
        self.assertTrue(idx.read_text(encoding="utf-8").startswith(intro + "---"))
        self.assertIn("## 直属知识卡", idx.read_text(encoding="utf-8"))

    def test_links_ignore_fenced_code(self):
        fm = H.base_card()
        body = "## 说明\n\n[bad](missing.md)\n\n```md\n[ignored](missing2.md)\n```\n\n`[inline](missing3.md)`\n"
        H.write_card(self.root, "knowledge/inference/sglang/guides/link-card.md", fm, body)
        H.sync(self.root)
        errs = [e for e in lint_repo(self.root) if e["code"] == "link.unresolved"]
        self.assertEqual(len(errs), 1)
        self.assertIn("missing.md", errs[0]["message"])


if __name__ == "__main__":
    unittest.main()
