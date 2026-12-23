"""Targeted tests for the optional minimal doc claim in compat ingest create."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402

ROOT = H.ROOT
INGEST = ROOT / ".agents/skills/knowledge-ingest/scripts/knowledge_ingest.py"
LINT = ROOT / ".agents/skills/knowledge-lint/scripts/knowledge_lint.py"
INDEX = ROOT / "scripts/knowledge_index.py"
QUERY = ROOT / "scripts/knowledge_query.py"
COMPAT_QUERY = ROOT / ".agents/skills/knowledge-query/scripts/knowledge_query.py"


def run(root: Path, args: list[str]):
    return subprocess.run(
        [sys.executable, str(INGEST), "--knowledge-root", str(root), *args],
        capture_output=True,
        text=True,
    )


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n")
    return yaml.safe_load(text.split("---\n", 2)[1])


class SimpleAuthoringTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.base = Path(self.td.name)
        self.root = H.synthetic_repo(self.base / "repo")
        (self.root / "sources/evidence").mkdir(parents=True, exist_ok=True)
        (self.root / "sources/evidence/doc-source.md").write_text("fixed doc material\n", encoding="utf-8")
        (self.root / "sources/evidence/doc-source-2.md").write_text("second fixed doc material\n", encoding="utf-8")
        self.body = self.base / "body.md"
        self.body.write_text("## 核心说明\n\n单一来源与单一范围的简短正文。\n", encoding="utf-8")

    def tearDown(self):
        self.td.cleanup()

    def create(self, rel: str, *extra: str):
        return run(self.root, [
            "create", "--path", rel, "--title", "Simple card",
            "--description", "Simple authoring fixture.", "--tag", "example",
            "--body-file", str(self.body), *extra,
        ])

    def test_concept_and_guide_generate_minimal_doc_claim(self):
        for rel, typ in (
            ("knowledge/inference/shared/concepts/simple-concept.md", "Concept"),
            ("knowledge/inference/shared/guides/simple-guide.md", "Guide"),
        ):
            dry = self.create(rel, "--platform", "c500", "--source", "sources/evidence/doc-source.md", "--doc-claim", "--dry-run")
            self.assertEqual(dry.returncode, 0, dry.stderr)
            self.assertFalse((self.root / rel).exists())
            self.assertIn("draft doc claim for review", dry.stderr)
            fm = yaml.safe_load(dry.stdout.split("---\n", 2)[1])
            self.assertEqual(fm["type"], typ)
            self.assertEqual(fm["status"], "draft")
            self.assertEqual(fm["platforms"], ["c500"])
            self.assertEqual(fm["sources"], [{"key": "source-1", "resource": "sources/evidence/doc-source.md"}])
            self.assertEqual(fm["claims"], [{
                "id": "doc-1",
                "kind": "doc",
                "section": "核心说明",
                "scope": {"platforms": ["c500"]},
                "evidence": ["source-1"],
            }])
            made = self.create(rel, "--platform", "c500", "--source", "sources/evidence/doc-source.md", "--doc-claim")
            self.assertEqual(made.returncode, 0, made.stderr)
            self.assertEqual(frontmatter(self.root / rel)["claims"], fm["claims"])

    def test_missing_scope_stays_unknown_not_any(self):
        rel = "knowledge/inference/shared/guides/unknown-scope.md"
        result = self.create(rel, "--source", "sources/evidence/doc-source.md", "--doc-claim", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        fm = yaml.safe_load(result.stdout.split("---\n", 2)[1])
        self.assertEqual(fm["platforms"], ["unknown"])
        self.assertEqual(fm["claims"][0]["scope"], {"platforms": "unknown"})
        self.assertNotEqual(fm["claims"][0]["scope"]["platforms"], "any")

    def test_single_scope_file_is_reused_but_multibranch_scope_is_refused(self):
        scope = self.base / "scope.yaml"
        scope.write_text("platforms: [c500]\nbranch: v0522\n", encoding="utf-8")
        rel = "knowledge/inference/sglang/guides/single-branch.md"
        ok = self.create(rel, "--scope-file", str(scope), "--source", "sources/evidence/doc-source.md", "--doc-claim", "--dry-run")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        fm = yaml.safe_load(ok.stdout.split("---\n", 2)[1])
        self.assertEqual(fm["claims"][0]["scope"], {"platforms": ["c500"], "branch": "v0522"})
        self.assertEqual(fm["platforms"], ["c500"])
        self.assertNotIn("scope", fm)

        scope.write_text("platforms: [c500]\nbranches: [v0522, cr1]\n", encoding="utf-8")
        bad_rel = "knowledge/inference/sglang/guides/multi-branch.md"
        bad = self.create(bad_rel, "--scope-file", str(scope), "--source", "sources/evidence/doc-source.md", "--doc-claim")
        self.assertEqual(bad.returncode, 2)
        self.assertIn("schema.unknown_field", bad.stderr)
        self.assertFalse((self.root / bad_rel).exists())

    def test_single_source_and_heading_are_required(self):
        rel = "knowledge/inference/shared/concepts/needs-source.md"
        no_source = self.create(rel, "--platform", "c500", "--doc-claim", "--dry-run")
        self.assertEqual(no_source.returncode, 2)
        self.assertIn("at least one --source", no_source.stderr)
        two_sources = self.create(
            rel, "--platform", "c500", "--source", "sources/evidence/doc-source.md",
            "--source", "sources/evidence/doc-source.md", "--doc-claim", "--dry-run",
        )
        self.assertEqual(two_sources.returncode, 2)
        self.assertIn("--doc-claim-evidence", two_sources.stderr)
        self.assertFalse((self.root / rel).exists())
        self.body.write_text("没有标题的正文。\n", encoding="utf-8")
        no_heading = self.create(rel, "--platform", "c500", "--source", "sources/evidence/doc-source.md", "--doc-claim", "--dry-run")
        self.assertEqual(no_heading.returncode, 2)
        self.assertIn("Markdown heading", no_heading.stderr)

    def test_multisource_requires_explicit_evidence_selection(self):
        rel = "knowledge/inference/shared/concepts/multi-source.md"
        source1 = "sources/evidence/doc-source.md"
        source2 = "sources/evidence/doc-source-2.md"
        base = [
            "--platform", "c500", "--source", source1, "--source", source2,
            "--doc-claim",
        ]
        missing = self.create(rel, *base, "--dry-run")
        self.assertEqual(missing.returncode, 2)
        self.assertIn("--doc-claim-evidence", missing.stderr)
        self.assertFalse((self.root / rel).exists())
        for bad in ("3", "0", "source-2", "", "1,,2"):
            with self.subTest(selector=bad):
                result = self.create(rel, *base, "--doc-claim-evidence", bad, "--dry-run")
                self.assertEqual(result.returncode, 2)
                self.assertIn("--doc-claim-evidence", result.stderr)
                self.assertFalse((self.root / rel).exists())
        subset = self.create(rel, *base, "--doc-claim-evidence", "2", "--dry-run")
        self.assertEqual(subset.returncode, 0, subset.stderr)
        fm = yaml.safe_load(subset.stdout.split("---\n", 2)[1])
        self.assertEqual(fm["sources"], [
            {"key": "source-1", "resource": source1},
            {"key": "source-2", "resource": source2},
        ])
        self.assertEqual(fm["claims"], [{
            "id": "doc-1",
            "kind": "doc",
            "section": "核心说明",
            "scope": {"platforms": ["c500"]},
            "evidence": ["source-2"],
        }])
        self.assertNotIn("scope", fm)
        repeated = self.create(
            rel, *base, "--doc-claim-evidence", "2", "--doc-claim-evidence", "1",
            "--dry-run",
        )
        self.assertEqual(repeated.returncode, 0, repeated.stderr)
        fm = yaml.safe_load(repeated.stdout.split("---\n", 2)[1])
        self.assertEqual(fm["claims"][0]["evidence"], ["source-1", "source-2"])
        made = self.create(rel, *base, "--doc-claim-evidence", "1,2")
        self.assertEqual(made.returncode, 0, made.stderr)
        self.assertEqual(
            frontmatter(self.root / rel)["claims"][0]["evidence"],
            ["source-1", "source-2"],
        )

    def test_multisource_scope_file_keeps_single_scope(self):
        scope = self.base / "multi-scope.yaml"
        scope.write_text("platforms: [c500]\nbranch: v0522\n", encoding="utf-8")
        rel = "knowledge/inference/sglang/guides/multi-source-branch.md"
        result = self.create(
            rel, "--scope-file", str(scope),
            "--source", "sources/evidence/doc-source.md",
            "--source", "sources/evidence/doc-source-2.md",
            "--doc-claim", "--doc-claim-evidence", "1", "--dry-run",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        fm = yaml.safe_load(result.stdout.split("---\n", 2)[1])
        self.assertEqual(fm["platforms"], ["c500"])
        self.assertNotIn("scope", fm)
        self.assertEqual(fm["claims"], [{
            "id": "doc-1",
            "kind": "doc",
            "section": "核心说明",
            "scope": {"platforms": ["c500"], "branch": "v0522"},
            "evidence": ["source-1"],
        }])

    def test_multisource_doc_claim_read_path_compatible(self):
        rel = "knowledge/inference/shared/concepts/read-path-concept.md"
        self.body.write_text(
            "## 读路径验证\n\nMultisourceReadPathToken 的单一范围说明。\n",
            encoding="utf-8",
        )
        made = self.create(
            rel, "--platform", "c500",
            "--source", "sources/evidence/doc-source.md",
            "--source", "sources/evidence/doc-source-2.md",
            "--doc-claim", "--doc-claim-evidence", "1,2",
        )
        self.assertEqual(made.returncode, 0, made.stderr)
        sync = run(self.root, ["sync-indexes"])
        self.assertEqual(sync.returncode, 0, sync.stderr)
        lint = subprocess.run(
            [sys.executable, str(LINT), "--knowledge-root", str(self.root), "--json"],
            capture_output=True, text=True,
        )
        self.assertEqual(lint.returncode, 0, lint.stdout + lint.stderr)
        build = subprocess.run(
            [sys.executable, str(INDEX), "--knowledge-root", str(self.root), "build", "--json"],
            capture_output=True, text=True,
        )
        self.assertEqual(build.returncode, 0, build.stdout + build.stderr)
        card_id = "inference/shared/concepts/read-path-concept"
        search = subprocess.run(
            [
                sys.executable, str(QUERY), "--knowledge-root", str(self.root),
                "search", "MultisourceReadPathToken", "--platform", "c500",
                "--status", "draft", "--json",
            ],
            capture_output=True, text=True,
        )
        self.assertEqual(search.returncode, 0, search.stderr)
        hits = json.loads(search.stdout)["data"]["hits"]
        hit = next(item for item in hits if item["id"] == card_id)
        self.assertEqual(hit["matched_claims"], ["doc-1"])
        self.assertEqual(hit["evidence_keys"], ["source-1", "source-2"])
        read = subprocess.run(
            [
                sys.executable, str(QUERY), "--knowledge-root", str(self.root),
                "read", card_id, "--status", "draft", "--json",
            ],
            capture_output=True, text=True,
        )
        self.assertEqual(read.returncode, 0, read.stderr)
        read_data = json.loads(read.stdout)["data"]
        self.assertEqual(read_data["claims"][0]["evidence"], ["source-1", "source-2"])
        compat = subprocess.run(
            [
                sys.executable, str(COMPAT_QUERY), "--knowledge-root", str(self.root),
                "search", "--query", "MultisourceReadPathToken", "--platform", "c500",
                "--status", "draft", "--json",
            ],
            capture_output=True, text=True,
        )
        self.assertEqual(compat.returncode, 0, compat.stderr)
        compat_hits = json.loads(compat.stdout)["results"]
        self.assertIn(card_id, [item["path"] for item in compat_hits])

    def test_complex_pilots_are_refused(self):
        source = "sources/evidence/doc-source.md"
        obs_dir = self.root / "sources/observations"
        obs_dir.mkdir(parents=True, exist_ok=True)
        obs = obs_dir / "obs-simple-device.yaml"
        obs.write_text("kind: experiment\ntitle: device observation\n", encoding="utf-8")
        cases = [
            # multi-branch example card type
            ("knowledge/kernel/shared/examples/multi-branch-example.md", [source], []),
            # device/hardware observation (observation source and path)
            ("knowledge/metax/maca/guides/device-observation.md", ["sources/observations/obs-simple-device.yaml"], []),
            # operator contract profile
            ("knowledge/kernel/shared/operators/simple-contract.md", [source], []),
            # API card type
            ("knowledge/kernel/mctlass/apis/simple-api.md", [source], []),
            # observation source in a multi-source card is refused even when not selected as evidence
            (
                "knowledge/inference/shared/concepts/observation-not-evidence.md",
                [source, "sources/observations/obs-simple-device.yaml"],
                ["--doc-claim-evidence", "1"],
            ),
        ]
        for rel, sources, extra in cases:
            args = ["--platform", "c500"]
            for item in sources:
                args += ["--source", item]
            result = self.create(rel, *args, "--doc-claim", *extra)
            self.assertEqual(result.returncode, 2, rel)
            self.assertFalse((self.root / rel).exists(), rel)
        # experiment-kind material outside observations/ is not guessed as doc evidence
        exp = self.root / "sources/evidence/exp-data.yaml"
        exp.write_text("kind: experiment\ntitle: hidden experiment\n", encoding="utf-8")
        rel = "knowledge/inference/shared/concepts/exp-as-doc.md"
        hidden = self.create(rel, "--platform", "c500", "--source", "sources/evidence/exp-data.yaml", "--doc-claim")
        self.assertEqual(hidden.returncode, 2)
        self.assertIn("observation/experiment", hidden.stderr)
        self.assertFalse((self.root / rel).exists())

    def test_default_create_behavior_and_review_error_text_are_compatible(self):
        rel = "knowledge/inference/shared/guides/default-guide.md"
        default = self.create(rel, "--platform", "c500", "--source", "sources/evidence/doc-source.md")
        self.assertEqual(default.returncode, 0, default.stderr)
        self.assertEqual(frontmatter(self.root / rel)["claims"], [])
        stable = self.create("knowledge/inference/shared/guides/nope.md", "--platform", "c500", "--status", "stable")
        self.assertEqual(stable.returncode, 2)
        self.assertIn("maintainer PR review", stable.stderr)
        self.assertNotIn("review events", stable.stderr)
        verified = self.create("knowledge/inference/shared/guides/nope2.md", "--platform", "c500", "--verified-by", "human:x")
        self.assertEqual(verified.returncode, 2)
        self.assertIn("optional", verified.stderr)
        self.assertNotIn("approve events", verified.stderr)
        stray = self.create(
            "knowledge/inference/shared/guides/stray.md", "--platform", "c500",
            "--source", "sources/evidence/doc-source.md",
            "--doc-claim-evidence", "1",
        )
        self.assertEqual(stray.returncode, 2)
        self.assertIn("--doc-claim-evidence requires --doc-claim", stray.stderr)
        self.assertFalse((self.root / "knowledge/inference/shared/guides/stray.md").exists())

    def test_generated_card_passes_lint_after_sync(self):
        rel = "knowledge/inference/shared/concepts/lintable-concept.md"
        made = self.create(rel, "--platform", "c500", "--source", "sources/evidence/doc-source.md", "--doc-claim")
        self.assertEqual(made.returncode, 0, made.stderr)
        sync = run(self.root, ["sync-indexes"])
        self.assertEqual(sync.returncode, 0, sync.stderr)
        lint = subprocess.run(
            [sys.executable, str(LINT), "--knowledge-root", str(self.root), "--json"],
            capture_output=True, text=True,
        )
        self.assertEqual(lint.returncode, 0, lint.stdout + lint.stderr)
        self.assertEqual(json.loads(lint.stdout)["findings"], [])


if __name__ == "__main__":
    unittest.main()
