"""Compatibility checks for cannbot-knowledge public CLI and installer use."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402

ROOT = H.ROOT
QUERY = ROOT / ".agents/skills/knowledge-query/scripts/knowledge_query.py"
INDEX = ROOT / ".agents/skills/knowledge-query/scripts/knowledge_index.py"
LINT = ROOT / ".agents/skills/knowledge-lint/scripts/knowledge_lint.py"
INGEST = ROOT / ".agents/skills/knowledge-ingest/scripts/knowledge_ingest.py"


def clean_env(**extra):
    env = dict(os.environ)
    for key in ("METAX_KNOWLEDGE_ROOT", "CANNBOT_KNOWLEDGE_ROOT", "CANNBOT_KNOWLEDGE_PLATFORM"):
        env.pop(key, None)
    env.update(extra)
    return env


def run(cmd, *, cwd=None, env=None):
    return subprocess.run(cmd, cwd=cwd, env=env or clean_env(), capture_output=True, text=True)


def card_files(root: Path) -> list[Path]:
    return [p for p in (root / "knowledge").rglob("*.md") if p.name != "index.md"]


def card_statuses(root: Path) -> dict[str, int]:
    counts: dict[str, int] = {}
    for p in card_files(root):
        text = p.read_text(encoding="utf-8")
        if not text.startswith("---"):
            continue
        rest = text[3:].split("\n", 1)[1]
        end = re.search(r"(?m)^---\s*$", rest)
        fm = rest[:end.start()] if end else rest
        match = re.search(r"^status:\s*([A-Za-z_-]+)\s*$", fm, re.M)
        if match:
            key = match.group(1).strip("'\"")
            counts[key] = counts.get(key, 0) + 1
    return counts


def base_card(**over) -> dict:
    fm = {
        "type": "Guide",
        "title": "Stable fixture guide",
        "description": "A stable fixture card for query tests.",
        "tags": ["sglang", "fixture"],
        "status": "draft",
        "created_at": "2026-12-17",
        "updated_at": "2026-12-17",
        "sources": [{"key": "env", "resource": "evidence/fixture.md"}],
        "claims": [{
            "id": "c1",
            "kind": "code",
            "section": "说明",
            "scope": {"framework": "sglang", "branch": "v0522", "platforms": ["c500"]},
            "evidence": ["env"],
        }],
    }
    fm.update(over)
    return fm


def fixture_fm(
    title: str,
    description: str,
    *,
    status: str = "draft",
    platforms=None,
    claims=None,
    **over,
) -> dict:
    fm = base_card(
        title=title,
        description=description,
        platforms=["c500"] if platforms is None else platforms,
        claims=claims if claims is not None else [{
            "id": "c1",
            "kind": "code",
            "section": "说明",
            "scope": {"framework": "sglang", "platforms": ["c500"]},
            "evidence": ["env"],
        }],
        **over,
    )
    fm["status"] = status
    if status == "stable":
        if "tags" not in over:
            # Stable synthetic fixtures must follow the controlled tag registry
            # (at least one task.* and one topic.* tag, all registered).
            fm["tags"] = ["task.validation", "topic.precision"]
        fm["verified"] = {"by": "human:reviewer", "at": "2026-12-16T10:00:00Z"}
    return fm


def minimal_root(tmp: Path, cards=()) -> Path:
    """Create a synthetic root using read-only governance links and local evidence."""
    root = Path(tmp)
    root.mkdir(parents=True, exist_ok=True)
    (root / "governance").symlink_to(ROOT / "governance", target_is_directory=True)
    for name in ("knowledge", "sources", "logs", "artifacts", "evidence"):
        (root / name).mkdir(exist_ok=True)
    (root / "evidence/fixture.md").write_text("Synthetic fixture evidence.\n", encoding="utf-8")
    for rel, fm, body in cards:
        H.write_card(root, rel, fm, body)
    return root


def make_stable_fixture(root: Path, rel: str, fm: dict, body: str, *, slug: str = "") -> None:
    stable_fm = dict(fm)
    stable_fm["status"] = "stable"
    H.write_card(root, rel, stable_fm, body)
    H.sync(root)


def synthetic_draft_card() -> tuple[str, dict, str]:
    return (
        "knowledge/kernel/shared/guides/grouped-gemm.md",
        fixture_fm("Grouped GEMM Draft Fixture", "grouped-gemm draft compatibility fixture."),
        "## 说明\n\ngrouped-gemm draft fixture body.\n",
    )


def synthetic_stable_card() -> tuple[str, dict, str]:
    return (
        "knowledge/inference/sglang/guides/stable-compat-guide.md",
        fixture_fm(
            "Stable compatibility fixture",
            "Stable compatibility fixture card.",
            status="stable",
        ),
        "## 说明\n\n稳定兼容测试卡。\n",
    )


def build_temp_root(tmp: Path, *, stable_card: bool = False) -> Path:
    cards = [synthetic_draft_card()]
    if stable_card:
        cards.append(synthetic_stable_card())
    return minimal_root(tmp, cards)


def make_install_root(dst: Path, *, include_index: bool = True) -> Path:
    """Create a small synthetic knowledge root for installer tests (no full-repo copy)."""
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "install.sh", dst / "install.sh")
    scripts = dst / "scripts"
    scripts.mkdir()
    for name in (
        "install.py", "knowledge_query.py", "knowledge_index.py",
        "knowledge_lint.py", "knowledge_ingest.py", "resources.py",
    ):
        shutil.copy2(ROOT / "scripts" / name, scripts / name)
    (scripts / "metax_knowledge").symlink_to(ROOT / "scripts/metax_knowledge", target_is_directory=True)
    (dst / "governance").symlink_to(ROOT / "governance", target_is_directory=True)
    (dst / ".agents").mkdir()
    (dst / ".agents/skills").symlink_to(ROOT / ".agents/skills", target_is_directory=True)
    for name in ("knowledge", "sources", "logs", "evidence"):
        (dst / name).mkdir()
    (dst / "evidence/fixture.md").write_text("Synthetic fixture evidence.\n", encoding="utf-8")
    H.write_card(
        dst,
        "knowledge/inference/sglang/guides/fixture-draft-grouped-gemm.md",
        fixture_fm(
            "Fixture Draft Grouped GEMM",
            "grouped-gemm synthetic draft fixture for installer tests.",
        ),
        "## 说明\n\nFixture draft card.\n",
    )
    H.write_card(
        dst,
        "knowledge/inference/sglang/guides/fixture-stable-sglang.md",
        fixture_fm(
            "Fixture Stable SGLang",
            "SGLang synthetic stable fixture for installer tests.",
            status="stable",
        ),
        "## 说明\n\nFixture stable card.\n",
    )
    sync = run([
        sys.executable, str(scripts / "knowledge_ingest.py"),
        "--knowledge-root", str(dst), "sync-indexes", "--json",
    ])
    assert sync.returncode == 0, sync.stdout + sync.stderr
    if include_index:
        build = run([
            sys.executable, str(scripts / "knowledge_index.py"),
            "--knowledge-root", str(dst), "build", "--json",
        ])
        assert build.returncode == 0, build.stdout + build.stderr
    return dst



class CompatibilityQueryTests(unittest.TestCase):
    def test_old_pilot_defaults_stable_and_explicit_draft(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            draft_rel, draft_fm, draft_body = synthetic_draft_card()
            stable_rel, stable_fm_value, stable_body = synthetic_stable_card()
            root = minimal_root(base / "repo", [(draft_rel, draft_fm, draft_body)])
            make_stable_fixture(root, stable_rel, stable_fm_value, stable_body, slug="old-pilot-stable")
            build = run([sys.executable, str(INDEX), "--knowledge-root", str(root), "build", "--json"])
            self.assertEqual(build.returncode, 0, build.stderr)
            expected = card_statuses(root)
            self.assertEqual(expected, {"draft": 1, "stable": 1})
            discover = run([sys.executable, str(QUERY), "--knowledge-root", str(root), "discover", "--json"])
            self.assertEqual(discover.returncode, 0, discover.stderr)
            data = json.loads(discover.stdout)
            self.assertEqual(data["schema_version"], "knowledge-discovery.v1")
            self.assertEqual(data["cards"], len(card_files(root)))
            self.assertEqual(data["statuses"], expected)
            self.assertIn("index", data)
            # Default search is stable, not a forced draft view.
            stable = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "Stable compatibility fixture", "--platform", "c500", "--json",
            ])
            self.assertEqual(stable.returncode, 0, stable.stderr)
            stable_payload = json.loads(stable.stdout)
            self.assertEqual(stable_payload["schema_version"], "knowledge-search.v5")
            self.assertEqual(stable_payload["filters"]["status"], "stable")
            self.assertEqual(stable_payload["count"], expected.get("stable", 0))
            self.assertEqual(stable_payload["results"][0]["path"], "inference/sglang/guides/stable-compat-guide")
            self.assertEqual(stable_payload["results"][0]["status"], "stable")
            # Explicit draft still works and preserves core JSON fields.
            draft = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "grouped-gemm", "--platform", "C500", "--status", "draft",
                "--match", "text", "-k", "3", "--json",
            ])
            self.assertEqual(draft.returncode, 0, draft.stderr)
            payload = json.loads(draft.stdout)
            self.assertEqual(payload["results"], payload["hits"])
            self.assertEqual(payload["request"]["platforms"], ["c500"])
            self.assertGreater(payload["count"], 0)
            hit = payload["results"][0]
            for key in (
                "rank", "score", "match_basis", "path", "local_path", "card_lines",
                "card_sha256", "title", "description", "domain", "technology",
                "type", "profile", "status", "trust_tier", "platforms", "tags",
                "sources", "created_at", "updated_at", "local_only",
            ):
                self.assertIn(key, hit)
            self.assertTrue(Path(hit["local_path"]).is_file())
            self.assertEqual(hit["status"], "draft")
            self.assertTrue(any(h["path"] == "kernel/shared/guides/grouped-gemm" for h in payload["results"]))
            # Literal search requires the complete query phrase.
            literal = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "grouped-gemm", "--platform", "c500", "--status", "draft",
                "--match", "literal", "--json",
            ])
            self.assertEqual(literal.returncode, 0, literal.stderr)
            self.assertGreater(json.loads(literal.stdout)["count"], 0)
            # Bilingual dual search returns v6 fusion metadata.
            bilingual = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "grouped gemm", "--alt-query", "grouped-gemm",
                "--platform", "c500", "--status", "draft", "-k", "2", "--json",
            ])
            self.assertEqual(bilingual.returncode, 0, bilingual.stderr)
            bi = json.loads(bilingual.stdout)
            self.assertEqual(bi["schema_version"], "knowledge-search.v6")
            self.assertEqual(bi["fusion"]["method"], "rank-interleave")
            self.assertIn("bilingual", bi["results"][0])
            # Text mode and zero hits.
            text_out = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "absent-token-xyz", "--platform", "c500", "--status", "draft", "--text",
            ])
            self.assertEqual(text_out.returncode, 0, text_out.stderr)
            self.assertEqual(text_out.stdout, "no matches\n")
            # Errors return exit 2 with identical JSON on stdout and stderr.
            for args in (
                ["search", "--query", "x"],
                ["search", "--query", "x", "--platform", "not_a_platform"],
                ["search", "--query", "x", "--platform", "c500", "--status", "bogus"],
                ["search", "--query", "x", "--platform", "c500", "--unknown"],
            ):
                bad = run([sys.executable, str(QUERY), "--knowledge-root", str(root), *args])
                self.assertEqual(bad.returncode, 2, bad.stderr)
                self.assertEqual(json.loads(bad.stdout), json.loads(bad.stderr))
                self.assertEqual(json.loads(bad.stdout)["error"]["type"], "ValueError")
            # Receipt creation refuses overwrite.
            receipt = base / "receipt.json"
            first = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "grouped-gemm", "--platform", "c500", "--status", "draft",
                "--decision", "compat", "--receipt", str(receipt), "--json",
            ])
            self.assertEqual(first.returncode, 0, first.stderr)
            receipt_data = json.loads(receipt.read_text(encoding="utf-8"))
            self.assertEqual(receipt_data["schema_version"], "cannbot-knowledge-search.v3")
            second = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "grouped-gemm", "--platform", "c500", "--status", "draft",
                "--receipt", str(receipt), "--json",
            ])
            self.assertEqual(second.returncode, 2)
            # Stale index fails closed after a card edit; rebuild restores.
            card = root / draft_rel
            card.write_text(card.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            stale = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "grouped-gemm", "--platform", "c500", "--status", "draft", "--json",
            ])
            self.assertEqual(stale.returncode, 2)
            self.assertIn("stale", stale.stdout)
            verified = run([sys.executable, str(INDEX), "--knowledge-root", str(root), "verify", "--level", "full", "--json"])
            self.assertEqual(verified.returncode, 2)

    def test_mixed_and_stable_only_fixtures_without_hardcoded_counts(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            draft_rel, draft_fm, draft_body = synthetic_draft_card()
            stable_rel, stable_fm_value, stable_body = synthetic_stable_card()
            mixed = minimal_root(base / "mixed", [(draft_rel, draft_fm, draft_body)])
            make_stable_fixture(mixed, stable_rel, stable_fm_value, stable_body, slug="mixed-stable")
            build = run([sys.executable, str(INDEX), "--knowledge-root", str(mixed), "build", "--json"])
            self.assertEqual(build.returncode, 0, build.stderr)
            statuses = card_statuses(mixed)
            self.assertGreater(statuses.get("stable", 0), 0)
            self.assertGreater(statuses.get("draft", 0), 0)
            stable_view = run([
                sys.executable, str(QUERY), "--knowledge-root", str(mixed), "search",
                "--query", "Stable compatibility fixture", "--platform", "c500", "--json",
            ])
            self.assertEqual(stable_view.returncode, 0, stable_view.stderr)
            stable_payload = json.loads(stable_view.stdout)
            self.assertEqual(
                [hit["path"] for hit in stable_payload["results"]],
                ["inference/sglang/guides/stable-compat-guide"],
            )
            self.assertEqual(stable_payload["results"][0]["status"], "stable")
            draft_view = run([
                sys.executable, str(QUERY), "--knowledge-root", str(mixed), "search",
                "--query", "grouped-gemm", "--platform", "c500", "--status", "draft",
                "-k", "1", "--json",
            ])
            self.assertEqual(draft_view.returncode, 0, draft_view.stderr)
            self.assertGreater(json.loads(draft_view.stdout)["count"], 0)
            # Stable-only root: default stable sees the card, explicit draft is empty.
            root = minimal_root(base / "stable-only", [(stable_rel, stable_fm_value, stable_body)])
            build = run([sys.executable, str(INDEX), "--knowledge-root", str(root), "build", "--json"])
            self.assertEqual(build.returncode, 0, build.stderr)
            discover = run([sys.executable, str(QUERY), "--knowledge-root", str(root), "discover", "--json"])
            data = json.loads(discover.stdout)
            self.assertEqual(data["cards"], 1)
            self.assertEqual(data["statuses"], {"stable": 1})
            stable = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "Stable compatibility fixture", "--platform", "c500", "--json",
            ])
            self.assertEqual(stable.returncode, 0, stable.stderr)
            self.assertEqual(json.loads(stable.stdout)["count"], 1)
            draft = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "Stable compatibility fixture", "--platform", "c500", "--status", "draft", "--json",
            ])
            self.assertEqual(draft.returncode, 0, draft.stderr)
            self.assertEqual(json.loads(draft.stdout)["count"], 0)

    def test_root_resolution_env_project_file_and_default_platform(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            root = build_temp_root(base / "root with space")
            build = run([sys.executable, str(INDEX), "--knowledge-root", str(root), "build", "--json"])
            self.assertEqual(build.returncode, 0, build.stderr)
            project = base / "project with space"
            (project / ".cannbot").mkdir(parents=True)
            env_file = project / ".cannbot/knowledge.env"
            env_file.write_text(
                f"export CANNBOT_KNOWLEDGE_ROOT='{root}'\nexport CANNBOT_KNOWLEDGE_PLATFORM=c500\n",
                encoding="utf-8",
            )
            query = project / ".agents/skills/knowledge-query"
            query.parent.mkdir(parents=True)
            query.symlink_to(ROOT / ".agents/skills/knowledge-query", target_is_directory=True)
            linked = project / ".agents/skills/knowledge-query/scripts/knowledge_query.py"
            discover = run([sys.executable, str(linked), "discover", "--json"], cwd=project)
            self.assertEqual(discover.returncode, 0, discover.stderr)
            self.assertEqual(json.loads(discover.stdout)["root"], str(root.resolve()))
            defaulted = run([
                sys.executable, str(linked), "search", "--query", "grouped-gemm",
                "--status", "draft", "-k", "1", "--json",
            ], cwd=project)
            self.assertEqual(defaulted.returncode, 0, defaulted.stderr)
            defaulted_payload = json.loads(defaulted.stdout)
            self.assertEqual(defaulted_payload["request"]["platforms"], ["c500"])
            self.assertGreater(defaulted_payload["count"], 0)
            # Process environment overrides project env.
            env = clean_env(CANNBOT_KNOWLEDGE_ROOT=str(root), CANNBOT_KNOWLEDGE_PLATFORM="c600u")
            env_result = run([
                sys.executable, str(QUERY), "search", "--query", "grouped-gemm",
                "--status", "draft", "--json",
            ], cwd=project, env=env)
            self.assertEqual(env_result.returncode, 0, env_result.stderr)
            self.assertEqual(json.loads(env_result.stdout)["request"]["platforms"], ["c600u"])

    def test_lint_and_ingest_compatibility_cli(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            draft_rel, draft_fm, draft_body = synthetic_draft_card()
            root = minimal_root(base / "repo", [(draft_rel, draft_fm, draft_body)])
            H.sync(root)
            build = run([sys.executable, str(INDEX), "--knowledge-root", str(root), "build", "--json"])
            self.assertEqual(build.returncode, 0, build.stderr)
            clean = run([sys.executable, str(LINT), "--knowledge-root", str(root), "--json"])
            self.assertEqual(clean.returncode, 0, clean.stderr + clean.stdout)
            lint_data = json.loads(clean.stdout)
            self.assertEqual(lint_data["findings"], [])
            self.assertGreater(lint_data["checked"], 0)
            self.assertEqual(lint_data["root"], str(root.resolve()))
            sync = run([sys.executable, str(INGEST), "--knowledge-root", str(root), "sync-indexes", "--check"])
            self.assertEqual(sync.returncode, 0, sync.stderr)
            self.assertIn("stale 0", sync.stdout)
            graph = run([sys.executable, str(INGEST), "--knowledge-root", str(root), "build-graph"])
            self.assertEqual(graph.returncode, 0, graph.stderr)
            self.assertTrue((root / "artifacts/graphs/graph.json").is_file())
            # Create a draft card via the compatible CLI; stable is refused.
            body = base / "body.md"
            body.write_text("## 说明\n\n兼容 create 测试卡。\n", encoding="utf-8")
            common = [
                "--path", "knowledge/inference/shared/guides/compat-guide.md",
                "--title", "Compat guide", "--description", "Created by compatibility CLI.",
                "--tag", "compat", "--platform", "c500", "--body-file", str(body),
            ]
            stable = run([sys.executable, str(INGEST), "--knowledge-root", str(root), "create", *common, "--status", "stable"])
            self.assertEqual(stable.returncode, 2)
            dry = run([sys.executable, str(INGEST), "--knowledge-root", str(root), "create", *common, "--dry-run"])
            self.assertEqual(dry.returncode, 0, dry.stderr)
            self.assertIn("status: draft", dry.stdout)
            created = run([sys.executable, str(INGEST), "--knowledge-root", str(root), "create", *common])
            self.assertEqual(created.returncode, 0, created.stderr)
            card = root / "knowledge/inference/shared/guides/compat-guide.md"
            self.assertTrue(card.is_file())
            self.assertIn("status: draft", card.read_text(encoding="utf-8"))
            again = run([sys.executable, str(INGEST), "--knowledge-root", str(root), "create", *common])
            self.assertEqual(again.returncode, 2)
            stale_nav = run([sys.executable, str(INGEST), "--knowledge-root", str(root), "sync-indexes", "--check"])
            self.assertEqual(stale_nav.returncode, 1)
            synced = run([sys.executable, str(INGEST), "--knowledge-root", str(root), "sync-indexes"])
            self.assertEqual(synced.returncode, 0, synced.stderr)
            # Broken card link is reported by compatible lint with exit 1.
            target = root / draft_rel
            target.write_text(target.read_text(encoding="utf-8") + "\n[broken](missing-target.md)\n", encoding="utf-8")
            broken = run([sys.executable, str(LINT), "--knowledge-root", str(root), "--json"])
            self.assertEqual(broken.returncode, 1)
            findings = json.loads(broken.stdout)["findings"]
            self.assertTrue(any(item["code"] == "link.unresolved" for item in findings))
            # unsupported scope dimensions fail clearly instead of being ignored.
            build_again = run([sys.executable, str(INDEX), "--knowledge-root", str(root), "build", "--json"])
            self.assertEqual(build_again.returncode, 0, build_again.stderr)
            scoped = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "grouped-gemm", "--platform", "c500", "--status", "draft",
                "--scope-json", '{"phase":["decode"]}', "--json",
            ])
            self.assertEqual(scoped.returncode, 2)
            self.assertIn("unsupported scope dimension", scoped.stdout)
            self.assertIn("phase", scoped.stdout)
            empty_scope = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "grouped-gemm", "--platform", "c500", "--status", "draft",
                "--scope-json", "{}", "--json",
            ])
            self.assertEqual(empty_scope.returncode, 2)
            self.assertIn("scope must define at least one", empty_scope.stdout)

    def test_mixed_status_topics_claim_platforms_and_scope_same_claim(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            root = minimal_root(base / "mixed root")
            stable_meta = {
                "status": "stable",
                "tags": ["task.validation", "topic.precision"],
                "verified": {"by": "human:reviewer", "at": "2026-12-16T10:00:00Z"},
            }
            def claim(scope, cid="c1"):
                return [{
                    "id": cid,
                    "kind": "code",
                    "section": "说明",
                    "scope": scope,
                    "evidence": ["env"],
                }]
            H.write_card(
                root,
                "knowledge/inference/sglang/guides/sglang-sampling-params.md",
                base_card(
                    type="Guide",
                    title="SGLang SamplingParams",
                    description="SGLang SamplingParams compatibility stable fixture.",
                    aliases=["sampling-params-compat"],
                    platforms=["c500"],
                    claims=claim({"framework": "sglang", "branch": "v0522", "platforms": ["c500"]}),
                    **stable_meta,
                ),
                "## 说明\n\nSGLang SamplingParams 稳定卡。\n",
            )
            H.write_card(
                root,
                "knowledge/inference/vllm/guides/vllm-plugin.md",
                base_card(
                    type="Guide",
                    title="vLLM plugin",
                    description="vLLM plugin compatibility stable fixture.",
                    aliases=["vllm-plugin-alias"],
                    platforms=["c500"],
                    claims=claim({"framework": "vllm", "platforms": ["c500"]}),
                    **stable_meta,
                ),
                "## 说明\n\nvLLM plugin 稳定卡。\n",
            )
            H.write_card(
                root,
                "knowledge/kernel/shared/guides/c500-rmsnorm.md",
                base_card(
                    type="Guide",
                    title="C500 RMSNorm",
                    description="C500 RMSNorm compatibility stable fixture.",
                    aliases=["c500-rmsnorm-alias"],
                    platforms=["c500"],
                    claims=claim({"framework": "sglang", "platforms": ["c500"]}),
                    **stable_meta,
                ),
                "## 说明\n\nC500 RMSNorm 稳定卡。\n",
            )
            H.write_card(
                root,
                "knowledge/inference/sglang/guides/any-claim-guide.md",
                base_card(
                    type="Guide",
                    title="Any Claim Platform Guide",
                    description="Genuine any claim must match c500.",
                    platforms=["unknown"],
                    claims=claim({"platforms": "any"}),
                    **stable_meta,
                ),
                "## 说明\n\nany 平台 claim 稳定卡。\n",
            )
            H.write_card(
                root,
                "knowledge/inference/sglang/guides/unknown-claim-guide.md",
                base_card(
                    type="Guide",
                    title="Unknown Claim Platform Guide",
                    description="Unknown claim must not match explicit c500.",
                    platforms=["c500"],
                    claims=claim({"platforms": "unknown"}),
                    **stable_meta,
                ),
                "## 说明\n\nunknown 平台 claim 稳定卡。\n",
            )
            H.write_card(
                root,
                "knowledge/inference/sglang/guides/scope-same-claim.md",
                base_card(
                    type="Guide",
                    title="Scope Same Claim Guide",
                    description="Scope constraints must match one claim.",
                    platforms=["c500", "c550"],
                    claims=claim(
                        {"framework": "sglang", "branch": "cr1", "platforms": ["c500"], "sdk": "3.8.2.6"},
                        "claim-a",
                    ) + claim(
                        {"framework": "vllm", "branch": "v0522", "platforms": ["c550"], "sdk": "3.10.2.6"},
                        "claim-b",
                    ),
                    **stable_meta,
                ),
                "## 说明\n\n同一 claim scope 稳定卡。\n",
            )
            H.write_card(
                root,
                "knowledge/inference/sglang/guides/draft-status-fixture.md",
                fixture_fm(
                    title="Draft Status Fixture",
                    description="Draft card ensures the synthetic fixture is mixed status.",
                    claims=claim({"framework": "sglang", "platforms": ["c500"]}),
                ),
                "## 说明\n\n混合状态测试用 draft 卡。\n",
            )
            build = run([sys.executable, str(INDEX), "--knowledge-root", str(root), "build", "--json"])
            self.assertEqual(build.returncode, 0, build.stderr)
            statuses = card_statuses(root)
            self.assertGreaterEqual(statuses.get("stable", 0), 6)
            self.assertEqual(statuses.get("draft", 0), 1)

            def search(*args):
                proc = run([sys.executable, str(QUERY), "--knowledge-root", str(root), "search", *args, "--json"])
                return proc, json.loads(proc.stdout) if proc.returncode == 0 else None

            for query, expected_path in (
                ("SGLang SamplingParams", "inference/sglang/guides/sglang-sampling-params"),
                ("vLLM plugin", "inference/vllm/guides/vllm-plugin"),
                ("C500 RMSNorm", "kernel/shared/guides/c500-rmsnorm"),
                ("vllm-plugin-alias", "inference/vllm/guides/vllm-plugin"),
                ("Any Claim Platform Guide", "inference/sglang/guides/any-claim-guide"),
            ):
                with self.subTest(query=query):
                    proc, payload = search("--query", query, "--platform", "c500")
                    self.assertEqual(proc.returncode, 0, proc.stderr)
                    self.assertEqual(payload["filters"]["status"], "stable")
                    hits = {hit["path"]: hit for hit in payload["results"]}
                    self.assertIn(expected_path, hits)
                    self.assertEqual(hits[expected_path]["status"], "stable")
            # Explicit c500 excludes unknown claim even when card top-level platforms says c500.
            proc, payload = search(
                "--query", "Unknown Claim Platform Guide", "--platform", "c500",
                "--match", "literal", "-k", "20",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertNotIn(
                "inference/sglang/guides/unknown-claim-guide",
                {hit["path"] for hit in payload["results"]},
            )
            # Requested platform must be supported or genuinely 'any'.
            proc, payload = search("--query", "Any Claim Platform Guide", "--platform", "c550")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("inference/sglang/guides/any-claim-guide", {h["path"] for h in payload["results"]})
            # Same-claim scope: matching dimensions on different claims must not combine.
            proc, payload = search(
                "--query", "Scope Same Claim Guide", "--platform", "c500",
                "--match", "literal",
                "--scope-json", '{"framework":"sglang","branch":"cr1"}',
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual([h["path"] for h in payload["results"]], ["inference/sglang/guides/scope-same-claim"])
            self.assertEqual(payload["request"]["scope"], {"framework": "sglang", "branch": "cr1"})
            self.assertTrue(payload["scope_filter"]["enabled"])
            self.assertEqual(payload["results"][0]["scope_match"]["state"], "match")
            self.assertEqual(payload["results"][0]["scope_match"]["matched_claim_ids"], ["claim-a"])
            proc, payload = search(
                "--query", "Scope Same Claim Guide", "--platform", "c500",
                "--match", "literal",
                "--scope-json", '{"framework":"sglang","branch":"v0522"}',
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(payload["count"], 0)
            proc, payload = search(
                "--query", "Scope Same Claim Guide", "--platform", "c500",
                "--match", "literal",
                "--scope-json", '{"sdk":"3.10.2.6"}',
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(payload["count"], 0)
            proc, payload = search(
                "--query", "Scope Same Claim Guide", "--platform", "c550",
                "--match", "literal",
                "--scope-json", '{"framework":"vllm","sdk":"3.10.2.6","branch":"0522"}',
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual([h["path"] for h in payload["results"]], ["inference/sglang/guides/scope-same-claim"])
            self.assertEqual(payload["request"]["scope"]["branch"], "v0522")
            self.assertEqual(payload["results"][0]["scope_match"]["matched_claim_ids"], ["claim-b"])
            # Explicit platform + scope platform must hold in the same claim too.
            proc, payload = search(
                "--query", "Scope Same Claim Guide", "--platform", "c500",
                "--match", "literal",
                "--scope-json", '{"platforms":["c550"]}',
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(payload["count"], 0)
            # Scope file JSON/YAML input works and echoes normalized scope.
            scope_file = base / "scope.yaml"
            scope_file.write_text("framework: sglang\nsdk: 3.8.2.6\nplatforms: [c500]\n", encoding="utf-8")
            proc, payload = search(
                "--query", "Scope Same Claim Guide", "--platform", "c500",
                "--match", "literal",
                "--scope-file", str(scope_file),
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual([h["path"] for h in payload["results"]], ["inference/sglang/guides/scope-same-claim"])
            self.assertEqual(payload["request"]["filters"]["scope"]["sdk"], "3.8.2.6")
            # Unsupported reference scope dimensions are rejected explicitly.
            proc = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "Scope Same Claim Guide", "--platform", "c500", "--json",
                "--scope-json", '{"schema":"model.inference.v1","any_of":[{"all_of":{"phase":["decode"]}}]}',
            ])
            self.assertEqual(proc.returncode, 2)
            self.assertIn("unsupported scope dimension", proc.stdout)
            self.assertIn("phase", proc.stdout)
            # Invalid MetaX values report clear errors.
            proc = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "Scope Same Claim Guide", "--platform", "c500", "--json",
                "--scope-json", '{"branch":"bogus"}',
            ])
            self.assertEqual(proc.returncode, 2)
            self.assertIn("unknown branch", proc.stdout)


class LocalOnlyVisibilityTests(unittest.TestCase):
    def test_local_only_explicit_and_restricted_warning_in_both_frontends(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            local_rel = "knowledge/inference/sglang/guides/local-only-stable.md"
            normal_rel = "knowledge/inference/sglang/guides/normal-stable.md"
            root = minimal_root(base / "local only root")
            make_stable_fixture(
                root,
                local_rel,
                fixture_fm(
                    "RareLocalOnlyToken",
                    "RareLocalOnlyToken stable local_only technical fixture for internal use.",
                    status="stable",
                    local_only=True,
                ),
                "## 说明\n\nstable local_only technical fixture body.\n",
                slug="local-only-stable",
            )
            make_stable_fixture(
                root,
                normal_rel,
                fixture_fm(
                    "RareNormalToken",
                    "RareNormalToken normal distributable stable fixture.",
                    status="stable",
                ),
                "## 说明\n\nnormal fixture body.\n",
                slug="normal-stable",
            )
            build = run([sys.executable, str(INDEX), "--knowledge-root", str(root), "build", "--json"])
            self.assertEqual(build.returncode, 0, build.stderr)
            local_id = "inference/sglang/guides/local-only-stable"
            normal_id = "inference/sglang/guides/normal-stable"

            # Compatible Skill frontend: discover count, JSON flags/warnings, text marker.
            disc = run([sys.executable, str(QUERY), "--knowledge-root", str(root), "discover", "--json"])
            self.assertEqual(disc.returncode, 0, disc.stderr)
            self.assertEqual(json.loads(disc.stdout)["local_only_cards"], 1)
            search = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "RareLocalOnlyToken", "--platform", "c500", "--json",
            ])
            self.assertEqual(search.returncode, 0, search.stderr)
            payload = json.loads(search.stdout)
            self.assertEqual(payload["count"], 1)
            hit = payload["results"][0]
            self.assertEqual(hit["path"], local_id)
            self.assertTrue(hit["local_only"])
            self.assertEqual(hit["distribution_scope"], "local_only")
            self.assertEqual(payload["local_only_hit_ids"], [local_id])
            self.assertTrue(any("source license/access metadata" in w for w in payload["warnings"]))
            self.assertTrue(any("许可/访问元数据" in w for w in payload["warnings"]))
            text_search = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "RareLocalOnlyToken", "--platform", "c500", "--text",
            ])
            self.assertEqual(text_search.returncode, 0, text_search.stderr)
            self.assertIn("local_only: true", text_search.stdout)
            self.assertIn("source license/access metadata", text_search.stderr)
            normal = run([
                sys.executable, str(QUERY), "--knowledge-root", str(root), "search",
                "--query", "RareNormalToken", "--platform", "c500", "--json",
            ])
            normal_payload = json.loads(normal.stdout)
            self.assertEqual(normal_payload["count"], 1)
            self.assertFalse(normal_payload["results"][0]["local_only"])
            self.assertEqual(normal_payload["warnings"], [])
            self.assertEqual(normal_payload["local_only_hit_ids"], [])

            # MetaX CLI frontend: JSON search/read/sources plus discover and text warnings.
            meta_search = run([
                sys.executable, str(ROOT / "scripts/knowledge_query.py"),
                "--knowledge-root", str(root), "search", "--query", "RareLocalOnlyToken",
                "--platform", "c500", "--json",
            ])
            self.assertEqual(meta_search.returncode, 0, meta_search.stderr)
            meta_payload = json.loads(meta_search.stdout)
            meta_hit = meta_payload["data"]["hits"][0]
            self.assertEqual(meta_hit["id"], local_id)
            self.assertEqual(meta_hit["status"], "stable")
            self.assertTrue(meta_hit["local_only"])
            self.assertEqual(meta_hit["distribution_scope"], "local_only")
            self.assertEqual(meta_payload["data"]["local_only_hit_ids"], [local_id])
            self.assertTrue(any("source license/access metadata" in w for w in meta_payload["data"]["warnings"]))
            self.assertTrue(any("source license/access metadata" in w for w in meta_payload["warnings"]))
            meta_text = run([
                sys.executable, str(ROOT / "scripts/knowledge_query.py"),
                "--knowledge-root", str(root), "search", "--query", "RareLocalOnlyToken",
                "--platform", "c500",
            ])
            self.assertEqual(meta_text.returncode, 0, meta_text.stderr)
            self.assertIn("local_only=true", meta_text.stdout)
            self.assertIn("source license/access metadata", meta_text.stderr)
            meta_discover = run([
                sys.executable, str(ROOT / "scripts/knowledge_query.py"),
                "--knowledge-root", str(root), "discover", "--json",
            ])
            self.assertEqual(meta_discover.returncode, 0, meta_discover.stderr)
            self.assertEqual(json.loads(meta_discover.stdout)["data"]["local_only_cards"], 1)
            meta_read = run([
                sys.executable, str(ROOT / "scripts/knowledge_query.py"),
                "--knowledge-root", str(root), "read", local_id, "--json",
            ])
            self.assertEqual(meta_read.returncode, 0, meta_read.stderr)
            read_data = json.loads(meta_read.stdout)
            self.assertTrue(read_data["data"]["local_only"])
            self.assertEqual(read_data["data"]["distribution_scope"], "local_only")
            self.assertTrue(any("source license/access metadata" in w for w in read_data["warnings"]))
            meta_read_text = run([
                sys.executable, str(ROOT / "scripts/knowledge_query.py"),
                "--knowledge-root", str(root), "read", local_id,
            ])
            self.assertEqual(meta_read_text.returncode, 0, meta_read_text.stderr)
            self.assertIn("local_only: true (local_only)", meta_read_text.stdout)
            self.assertIn("source license/access metadata", meta_read_text.stderr)
            meta_sources = run([
                sys.executable, str(ROOT / "scripts/knowledge_query.py"),
                "--knowledge-root", str(root), "sources", local_id, "--json",
            ])
            self.assertEqual(meta_sources.returncode, 0, meta_sources.stderr)
            sources_data = json.loads(meta_sources.stdout)
            self.assertTrue(sources_data["data"]["local_only"])
            self.assertEqual(sources_data["data"]["status"], "stable")
            self.assertTrue(any("source license/access metadata" in w for w in sources_data["warnings"]))
            normal_read = run([
                sys.executable, str(ROOT / "scripts/knowledge_query.py"),
                "--knowledge-root", str(root), "read", normal_id, "--json",
            ])
            normal_data = json.loads(normal_read.stdout)
            self.assertFalse(normal_data["data"]["local_only"])
            self.assertEqual(normal_data["warnings"], [])


class CompatibilityInstallTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.td = tempfile.TemporaryDirectory()
        cls.base = Path(cls.td.name)
        cls.root = make_install_root(cls.base / "knowledge root with space").resolve()
        cls.fixture_draft_id = "inference/sglang/guides/fixture-draft-grouped-gemm"
        cls.fixture_stable_id = "inference/sglang/guides/fixture-stable-sglang"
        cls.statuses = card_statuses(cls.root)
        cls.total = len(card_files(cls.root))

    @classmethod
    def tearDownClass(cls):
        cls.td.cleanup()

    def install(self, client, project, mode=None, *extra, env=None):
        cmd = ["bash", str(self.root / "install.sh"), client, str(project)]
        if mode:
            cmd.append(mode)
        cmd.extend(extra)
        return run(cmd, cwd=self.base, env=env)

    def test_common_claude_consumer_install_and_linked_skills_from_spaces(self):
        project = self.base / "external project with space"
        project.mkdir()
        claude_md = project / "CLAUDE.md"
        original = "# User rules\nkeep this\n"
        claude_md.write_text(original, encoding="utf-8")
        result = self.install("claude", project, "consumer", "--skip-resources", "--skip-repository-update")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(str(project.resolve()), result.stdout)
        self.assertIn(str(self.root), result.stdout)
        env_file = project / ".cannbot/knowledge.env"
        self.assertTrue(env_file.is_file())
        env_content = env_file.read_text(encoding="utf-8")
        self.assertIn("export CANNBOT_KNOWLEDGE_ROOT=", env_content)
        self.assertIn(str(self.root), env_content)
        sourced = run(["bash", "-c", f"source '{env_file}'; printf '%s' \"$CANNBOT_KNOWLEDGE_ROOT\""], cwd=project)
        self.assertEqual(sourced.stdout, str(self.root))
        self.assertTrue((project / ".agents/skills/knowledge-query").is_symlink())
        adapter = project / ".claude/skills/knowledge-query"
        self.assertTrue(adapter.is_symlink())
        self.assertEqual(adapter.resolve(), (self.root / ".agents/skills/knowledge-query").resolve())
        self.assertTrue(claude_md.read_text(encoding="utf-8").startswith(original))
        # Linked Skill commands work from the external project, without --knowledge-root.
        skill_query = project / ".claude/skills/knowledge-query/scripts/knowledge_query.py"
        discover = run([sys.executable, str(skill_query), "discover", "--json"], cwd=project)
        self.assertEqual(discover.returncode, 0, discover.stderr)
        data = json.loads(discover.stdout)
        self.assertEqual(data["cards"], self.total)
        self.assertEqual(data["statuses"], self.statuses)
        stable = run([
            sys.executable, str(skill_query), "search", "--query", "Fixture Stable SGLang",
            "--platform", "c500", "--json",
        ], cwd=project)
        self.assertEqual(stable.returncode, 0, stable.stderr)
        stable_payload = json.loads(stable.stdout)
        self.assertIn(self.fixture_stable_id, {h["path"] for h in stable_payload["results"]})
        self.assertEqual(
            next(h for h in stable_payload["results"] if h["path"] == self.fixture_stable_id)["status"],
            "stable",
        )
        draft = run([
            sys.executable, str(skill_query), "search", "--query", "Fixture Draft Grouped GEMM",
            "--platform", "c500", "--status", "draft", "-k", "5", "--json",
        ], cwd=project)
        self.assertEqual(draft.returncode, 0, draft.stderr)
        draft_payload = json.loads(draft.stdout)
        self.assertGreater(draft_payload["count"], 0)
        self.assertIn(self.fixture_draft_id, {h["path"] for h in draft_payload["results"]})
        skill_index = project / ".claude/skills/knowledge-query/scripts/knowledge_index.py"
        verify = run([sys.executable, str(skill_index), "verify", "--level", "full", "--json"], cwd=project)
        self.assertEqual(verify.returncode, 0, verify.stderr)
        # Uninstall restores user file and removes managed artifacts.
        uninstall = self.install("claude", project, None, "--uninstall")
        self.assertEqual(uninstall.returncode, 0, uninstall.stdout + uninstall.stderr)
        self.assertEqual(claude_md.read_text(encoding="utf-8"), original)
        self.assertFalse((project / ".metax-knowledge").exists())
        self.assertFalse((project / ".agents").exists())
        self.assertFalse((project / ".claude").exists())
        self.assertFalse((project / ".cannbot").exists())

    def test_project_default_platform_and_explicit_override(self):
        project = self.base / "default platform project"
        project.mkdir()
        installed = self.install("codex", project, "consumer", "--platform", "c500")
        self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
        env_text = (project / ".cannbot/knowledge.env").read_text(encoding="utf-8")
        self.assertIn("export CANNBOT_KNOWLEDGE_PLATFORM=c500", env_text)
        skill_query = project / ".agents/skills/knowledge-query/scripts/knowledge_query.py"
        defaulted = run([
            sys.executable, str(skill_query), "search", "--query", "Fixture Draft Grouped GEMM",
            "--status", "draft", "-k", "5", "--json",
        ], cwd=project)
        self.assertEqual(defaulted.returncode, 0, defaulted.stderr)
        defaulted_payload = json.loads(defaulted.stdout)
        self.assertEqual(defaulted_payload["request"]["platforms"], ["c500"])
        self.assertIn(self.fixture_draft_id, {h["path"] for h in defaulted_payload["results"]})
        # MetaX bin also honors the project default platform.
        meta = run([
            sys.executable, str(project / ".metax-knowledge/bin/knowledge_query.py"),
            "search", "Fixture Draft Grouped GEMM", "--status", "draft", "--json",
        ], cwd=project)
        self.assertEqual(meta.returncode, 0, meta.stderr)
        meta_payload = json.loads(meta.stdout)
        self.assertEqual(meta_payload["filters"].get("platform"), "c500")
        self.assertIn(self.fixture_draft_id, {h["id"] for h in meta_payload["data"]["hits"]})
        explicit = run([
            sys.executable, str(skill_query), "search", "--query", "Fixture Draft Grouped GEMM",
            "--platform", "c600u", "--status", "draft", "-k", "5", "--json",
        ], cwd=project)
        self.assertEqual(explicit.returncode, 0, explicit.stderr)
        payload = json.loads(explicit.stdout)
        self.assertEqual(payload["request"]["platforms"], ["c600u"])
        self.assertNotIn(self.fixture_draft_id, {h["path"] for h in payload["results"]})
        # Reinstall without --platform keeps the saved platform line verbatim.
        saved = env_text
        reinstall = self.install("codex", project, "consumer")
        self.assertEqual(reinstall.returncode, 0, reinstall.stdout + reinstall.stderr)
        self.assertEqual((project / ".cannbot/knowledge.env").read_text(encoding="utf-8"), saved)
        # Invalid platform fails with reference-style code 2 without changes.
        bad = self.install("codex", project, "consumer", "--platform", "unknown_platform")
        self.assertEqual(bad.returncode, 2)
        self.assertIn("unknown platform: unknown_platform", bad.stderr)
        self.assertEqual((project / ".cannbot/knowledge.env").read_text(encoding="utf-8"), saved)
        self.install("codex", project, None, "--uninstall")

    def test_clean_checkout_consumer_install_builds_missing_index(self):
        clean_root = make_install_root(self.base / "clean checkout root", include_index=False)
        self.assertFalse((clean_root / "artifacts").exists())
        project = self.base / "clean checkout project"
        project.mkdir()
        result = run(
            ["bash", str(clean_root / "install.sh"), "claude", str(project), "consumer"],
            cwd=self.base,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((clean_root / "artifacts/index/knowledge.sqlite3").is_file())
        linked = project / ".agents/skills/knowledge-query/scripts/knowledge_query.py"
        discover = run([sys.executable, str(linked), "discover", "--json"], cwd=project)
        self.assertEqual(discover.returncode, 0, discover.stderr)
        clean_discover = json.loads(discover.stdout)
        self.assertEqual(clean_discover["cards"], len(card_files(clean_root)))
        self.assertEqual(clean_discover["statuses"], card_statuses(clean_root))
        self.install_from = clean_root
        uninstall = run(
            ["bash", str(clean_root / "install.sh"), "claude", str(project), "--uninstall"],
            cwd=self.base,
        )
        self.assertEqual(uninstall.returncode, 0, uninstall.stdout + uninstall.stderr)

    def test_repository_url_ref_rejected_and_conflicting_roots_preserved(self):
        project = self.base / "repo option project"
        project.mkdir()
        before = sorted(str(p.relative_to(project)) for p in project.rglob("*"))
        rejected = run([
            "bash", str(self.root / "install.sh"), "codex", str(project), "consumer",
            "--repository-url", "https://example.invalid/repo", "--repository-ref", "main",
        ], cwd=self.base)
        self.assertEqual(rejected.returncode, 2)
        self.assertIn("not supported", rejected.stderr)
        self.assertEqual(sorted(str(p.relative_to(project)) for p in project.rglob("*")), before)
        env = clean_env(CANNBOT_KNOWLEDGE_REPOSITORY_URL="https://example.invalid/repo")
        rejected_env = run([
            "bash", str(self.root / "install.sh"), "codex", str(project), "consumer",
        ], cwd=self.base, env=env)
        self.assertEqual(rejected_env.returncode, 2)
        self.assertIn("CANNBOT_KNOWLEDGE_REPOSITORY_URL", rejected_env.stderr)
        self.assertEqual(sorted(str(p.relative_to(project)) for p in project.rglob("*")), before)
        # Another client with a different knowledge root must not override shared config.
        project2 = self.base / "conflicting roots project"
        project2.mkdir()
        installed = self.install("codex", project2, "consumer")
        self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
        env_before = (project2 / ".cannbot/knowledge.env").read_bytes()
        cfg_before = (project2 / ".metax-knowledge/config.json").read_bytes()
        root_b = make_install_root(self.base / "second knowledge root", include_index=False)
        conflict = run([
            "bash", str(root_b / "install.sh"), "claude", str(project2), "consumer",
        ], cwd=self.base)
        self.assertEqual(conflict.returncode, 2)
        self.assertIn("different knowledge root", conflict.stderr)
        self.assertEqual((project2 / ".cannbot/knowledge.env").read_bytes(), env_before)
        self.assertEqual((project2 / ".metax-knowledge/config.json").read_bytes(), cfg_before)
        self.assertFalse((project2 / ".claude").exists())
        uninstall = self.install("codex", project2, None, "--uninstall")
        self.assertEqual(uninstall.returncode, 0, uninstall.stdout + uninstall.stderr)

    def test_unmanaged_cannbot_conflicts_and_user_files_preserved(self):
        # Existing cannbot-like skill link conflicts without overwrite.
        project = self.base / "cannbot conflicting project"
        (project / ".agents/skills").mkdir(parents=True)
        foreign_skill = self.base / "foreign skill"
        foreign_skill.mkdir()
        (foreign_skill / "SKILL.md").write_text("cannbot skill\n", encoding="utf-8")
        (project / ".agents/skills/knowledge-query").symlink_to(foreign_skill, target_is_directory=True)
        before = sorted(str(p.relative_to(project)) for p in project.rglob("*"))
        result = self.install("codex", project, "consumer")
        self.assertEqual(result.returncode, 2)
        self.assertIn("refusing to overwrite", result.stderr)
        self.assertEqual(sorted(str(p.relative_to(project)) for p in project.rglob("*")), before)
        self.assertEqual(os.readlink(project / ".agents/skills/knowledge-query"), str(foreign_skill))
        # Existing unmanaged .cannbot/knowledge.env is also preserved.
        project2 = self.base / "cannbot env project"
        (project2 / ".cannbot").mkdir(parents=True)
        env_file = project2 / ".cannbot/knowledge.env"
        env_file.write_text("export CANNBOT_KNOWLEDGE_ROOT=/cannbot/root\n", encoding="utf-8")
        result2 = self.install("claude", project2, "consumer")
        self.assertEqual(result2.returncode, 2)
        self.assertIn("refusing to overwrite", result2.stderr)
        self.assertEqual(env_file.read_text(encoding="utf-8"), "export CANNBOT_KNOWLEDGE_ROOT=/cannbot/root\n")
        self.assertFalse((project2 / ".agents").exists())
        # User text and cannbot prompt markers survive our install/uninstall cycle.
        project3 = self.base / "user and cannbot prompts"
        project3.mkdir()
        agents = project3 / "AGENTS.md"
        original = "# User\n\n<!-- cannbot-knowledge:start -->\ncannbot prompt\n<!-- cannbot-knowledge:end -->\n"
        agents.write_text(original, encoding="utf-8")
        installed = self.install("codex", project3, "contributor")
        self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
        text = agents.read_text(encoding="utf-8")
        self.assertIn("<!-- cannbot-knowledge:start -->", text)
        self.assertIn("cannbot prompt", text)
        self.assertIn("(codex, contributor)", text)
        lint = run([sys.executable, str(project3 / ".agents/skills/knowledge-lint/scripts/knowledge_lint.py"), "--json"], cwd=project3)
        self.assertEqual(lint.returncode, 0, lint.stderr + lint.stdout)
        sync = run([sys.executable, str(project3 / ".agents/skills/knowledge-ingest/scripts/knowledge_ingest.py"), "sync-indexes", "--check"], cwd=project3)
        self.assertEqual(sync.returncode, 0, sync.stderr)
        uninstall = self.install("codex", project3, None, "--uninstall")
        self.assertEqual(uninstall.returncode, 0, uninstall.stdout + uninstall.stderr)
        self.assertEqual(agents.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()
