"""Installer tests: real CLI checks in temporary projects, both clients and modes."""

from __future__ import annotations

import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
_ACTIVE_ROOT: Path | None = None
QUERY_SKILLS = {
    "knowledge-query", "kernel-knowledge-query", "mctlass-knowledge-query",
    "mctriton-knowledge-query", "maca-knowledge-query", "sglang-knowledge-query",
    "vllm-knowledge-query", "model-knowledge-query",
}
CONTRIB_SKILLS = {"knowledge-ingest", "knowledge-lint", "source-ingest", "model-knowledge-ingest"}


def run_cmd(cmd, *, cwd=None):
    env = dict(os.environ)
    for key in ("METAX_KNOWLEDGE_ROOT", "CANNBOT_KNOWLEDGE_ROOT", "CANNBOT_KNOWLEDGE_PLATFORM"):
        env.pop(key, None)
    return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)


def run_installer(client, project, mode=None, *, uninstall=False, install_sh=None, extra=()):
    install_sh = Path(install_sh) if install_sh else (_ACTIVE_ROOT / "install.sh")
    cmd = ["bash", str(install_sh), client, str(project)]
    if mode:
        cmd.append(mode)
    if uninstall:
        cmd.append("--uninstall")
    cmd.extend(extra)
    cmd.append("--json")
    p = run_cmd(cmd)
    try:
        data = json.loads(p.stdout)
    except json.JSONDecodeError:
        data = None
    return p, data


def run_project_cli(project, *args, script="knowledge_query.py"):
    return run_cmd([sys.executable, str(project / ".metax-knowledge/bin" / script), *args], cwd=project)


def snapshot(root: Path):
    out = {}
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.is_symlink():
            out[rel] = ("link", os.readlink(p))
        elif p.is_dir():
            out[rel] = ("dir",)
        else:
            out[rel] = ("file", p.read_bytes(), stat.S_IMODE(p.stat().st_mode))
    return out


def card_files(root: Path) -> list[Path]:
    return [
        p for p in (root / "knowledge").rglob("*.md")
        if p.name != "index.md"
    ]


def frontmatter_of(text: str) -> str:
    if not text.startswith("---"):
        return ""
    rest = text[3:]
    if rest.startswith("\n"):
        rest = rest[1:]
    end = re.search(r"(?m)^---\s*$", rest)
    return rest[:end.start()] if end else rest


def card_statuses(root: Path) -> dict[str, int]:
    counts: dict[str, int] = {}
    for p in card_files(root):
        fm = frontmatter_of(p.read_text(encoding="utf-8"))
        if fm:
            match = re.search(r"^status:\s*([A-Za-z_-]+)\s*$", fm, re.M)
            if match:
                key = match.group(1).strip("'\"")
                counts[key] = counts.get(key, 0) + 1
    return counts


def card_records(root: Path) -> list[dict]:
    records = []
    for p in sorted(card_files(root)):
        fm_text = frontmatter_of(p.read_text(encoding="utf-8"))
        if not fm_text:
            continue
        fm = yaml.safe_load(fm_text) or {}
        rel = p.relative_to(root).as_posix()
        title = " ".join(str(fm.get("title") or "").split())
        records.append({
            "path": rel,
            "id": rel[len("knowledge/"):-3],
            "status": str(fm.get("status") or ""),
            "title": title,
            "fm": fm,
        })
    return records


def _claim_platform_values(claim: dict) -> list[str] | None:
    scope = claim.get("scope") if isinstance(claim, dict) else None
    if not isinstance(scope, dict) or "platforms" not in scope:
        return None
    value = scope.get("platforms")
    if isinstance(value, str):
        return [value.lower()]
    if isinstance(value, list):
        return [str(item).lower() for item in value]
    return None


def is_explicit_platform_probe(fm: dict, platform: str = "c500", excluded: str = "c600u") -> bool:
    """True when the card matches c500 explicitly and must not match excluded platform."""
    claims = [c for c in (fm.get("claims") or []) if isinstance(c, dict)]
    if claims:
        matched = False
        for claim in claims:
            values = _claim_platform_values(claim)
            if values is None:
                return False
            if any(v in {"any", "agnostic", "unknown"} for v in values):
                return False
            if excluded in values:
                return False
            if platform in values:
                matched = True
        return matched
    platforms = fm.get("platforms")
    if isinstance(platforms, str):
        values = [platforms.lower()]
    elif isinstance(platforms, list):
        values = [str(item).lower() for item in platforms]
    else:
        values = []
    if any(v in {"any", "agnostic", "unknown"} for v in values) or excluded in values:
        return False
    return platform in values


def _write_fixture_card(path: Path, title: str, description: str, status: str) -> None:
    fm = {
        "type": "Guide",
        "title": title,
        "description": description,
        "tags": ["task.validation", "topic.precision"],
        "status": status,
        "created_at": "2026-12-17",
        "updated_at": "2026-12-17",
        "sources": [{"key": "env", "resource": "evidence/fixture.md"}],
        "platforms": ["c500"],
        "claims": [{
            "id": "c1",
            "kind": "code",
            "section": "说明",
            "scope": {"framework": "sglang", "branch": "v0522", "platforms": ["c500"]},
            "evidence": ["env"],
        }],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "---\n" + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=1000) + "---\n"
        + "## 说明\n\n" + description + "\n",
        encoding="utf-8",
    )


def create_knowledge_root(dst: Path, *, include_index: bool = True, sync_index: bool = True) -> Path:
    """Build a small synthetic knowledge root with read-only tool links."""
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "install.sh", dst / "install.sh")
    scripts = dst / "scripts"
    scripts.mkdir()
    for name in (
        "install.py", "knowledge_query.py", "knowledge_index.py",
        "knowledge_lint.py", "knowledge_ingest.py", "resources.py",
    ):
        shutil.copy2(ROOT / "scripts" / name, scripts / name)
    (scripts / "metax_knowledge").symlink_to(ROOT / "scripts" / "metax_knowledge", target_is_directory=True)
    (dst / "governance").symlink_to(ROOT / "governance", target_is_directory=True)
    (dst / ".agents").mkdir()
    (dst / ".agents/skills").symlink_to(ROOT / ".agents/skills", target_is_directory=True)
    (dst / "logs").mkdir()
    (dst / "sources").mkdir()
    (dst / "evidence").mkdir()
    (dst / "evidence/fixture.md").write_text("Synthetic fixture evidence.\n", encoding="utf-8")
    (dst / "knowledge").mkdir()
    _write_fixture_card(
        dst / "knowledge/kernel/shared/guides/synthetic-draft-guide.md",
        "Synthetic Draft Guide",
        "Synthetic Draft Guide grouped-gemm installer fixture.",
        "draft",
    )
    _write_fixture_card(
        dst / "knowledge/inference/sglang/guides/synthetic-stable-guide.md",
        "Synthetic Stable SGLang Guide",
        "Synthetic Stable SGLang Guide installer fixture.",
        "stable",
    )
    if sync_index:
        proc = run_cmd([
            sys.executable, str(scripts / "knowledge_ingest.py"),
            "--knowledge-root", str(dst), "sync-indexes", "--json",
        ])
        assert proc.returncode == 0, proc.stdout + proc.stderr
    if include_index:
        proc = run_cmd([
            sys.executable, str(scripts / "knowledge_index.py"),
            "--knowledge-root", str(dst), "build", "--json",
        ])
        assert proc.returncode == 0, proc.stdout + proc.stderr
    return dst


def copy_knowledge_root(dst: Path, *, include_index: bool = True) -> Path:
    return create_knowledge_root(dst, include_index=include_index)


def block_of(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    start = "<!-- BEGIN METAX-KNOWLEDGE MANAGED -->"
    end = "<!-- END METAX-KNOWLEDGE MANAGED -->"
    i = text.index(start)
    j = text.index(end) + len(end)
    return text[i:j]


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.base = Path(self.td.name)
        self.root = create_knowledge_root(self.base / "knowledge root with space")
        global _ACTIVE_ROOT
        _ACTIVE_ROOT = self.root
        self.card_count = len(card_files(self.root))
        self.statuses = card_statuses(self.root)
        self.draft_count = self.statuses.get("draft", 0)
        self.stable_count = self.statuses.get("stable", 0)
        self.records = card_records(self.root)
        self.draft_probe = next(
            (r for r in self.records if r["status"] == "draft" and r["title"]),
            None,
        )
        self.platform_probe = next(
            (
                r
                for r in self.records
                if r["status"] in {"stable", "draft", "deprecated"}
                and r["title"]
                and is_explicit_platform_probe(r["fm"])
            ),
            None,
        )

    def tearDown(self):
        global _ACTIVE_ROOT
        _ACTIVE_ROOT = None
        self.td.cleanup()

    def expected_note(self, stable_count: int, draft_count: int = 0) -> str:
        if stable_count == 0 and draft_count > 0:
            return "Default stable view has 0 card(s); use --status draft only when draft content is explicitly requested."
        if stable_count == 0:
            return "Default stable view has 0 card(s)."
        if draft_count > 0:
            return f"Default stable view has {stable_count} card(s); draft cards ({draft_count}) require explicit --status draft."
        return f"Default stable view has {stable_count} card(s)."

    def test_two_clients_two_modes_real_cli_and_uninstall(self):
        for client in ("codex", "claude"):
            for mode in ("consumer", "contributor"):
                with self.subTest(client=client, mode=mode):
                    project = self.base / f"project with space {client} {mode}"
                    project.mkdir()
                    instr = project / ("AGENTS.md" if client == "codex" else "CLAUDE.md")
                    original = b"# User rules\nKeep this line.\n"
                    instr.write_bytes(original)
                    os.chmod(instr, 0o640)
                    p, data = run_installer(client, project, mode)
                    self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
                    self.assertTrue(data["ok"])
                    self.assertEqual(data["mode"], mode)
                    smoke = data["smoke"]
                    self.assertEqual(smoke["draft_discover_cards"], self.draft_count)
                    self.assertEqual(smoke["default_stable_cards"], self.stable_count)
                    expected_note = self.expected_note(self.stable_count, self.draft_count)
                    self.assertEqual(smoke["default_stable_note"], expected_note)
                    self.assertEqual(data["stable_note"], expected_note)
                    if self.draft_count:
                        self.assertGreater(smoke["draft_search_hits"], 0)
                        self.assertTrue(smoke["draft_read_id"])
                    expected = QUERY_SKILLS | (CONTRIB_SKILLS if mode == "contributor" else set())
                    self.assertEqual(set(data["skills"]), expected)
                    canonical_dir = project / ".agents/skills"
                    self.assertEqual({d.name for d in canonical_dir.iterdir()}, expected)
                    for name in expected:
                        link = canonical_dir / name
                        self.assertTrue(link.is_symlink(), name)
                        self.assertEqual(link.resolve(), (self.root / ".agents/skills" / name).resolve())
                    if client == "claude":
                        adapter_dir = project / ".claude/skills"
                        self.assertEqual({d.name for d in adapter_dir.iterdir()}, expected)
                        for name in expected:
                            link = adapter_dir / name
                            self.assertTrue(link.is_symlink(), name)
                            self.assertEqual(link.resolve(), (self.root / ".agents/skills" / name).resolve())
                    else:
                        self.assertFalse((project / ".claude").exists())
                    env_text = (project / ".cannbot/knowledge.env").read_text(encoding="utf-8")
                    self.assertIn("export CANNBOT_KNOWLEDGE_ROOT=", env_text)
                    self.assertIn(f"export CANNBOT_KNOWLEDGE_PROFILE={mode}", env_text)
                    self.assertIn(str(self.root.resolve()), env_text)
                    bins = {b.name for b in (project / ".metax-knowledge/bin").iterdir()}
                    self.assertEqual(bins, {"knowledge_query.py"} if mode == "consumer" else {"knowledge_query.py", "knowledge_index.py", "knowledge_lint.py", "knowledge_ingest.py", "resources.py"})
                    self.assertEqual(instr.read_bytes()[:len(original)], original)
                    self.assertEqual(stat.S_IMODE(instr.stat().st_mode), 0o640)
                    block = block_of(instr)
                    self.assertIn(f"({client}, {mode})", block)
                    self.assertIn(str(self.root.resolve()), block)
                    self.assertIn("--status draft", block)
                    if mode == "contributor":
                        self.assertIn("Contributor mode adds", block)
                    else:
                        self.assertNotIn("Contributor mode adds", block)
                    # Real CLI checks from project CWD, no --knowledge-root.
                    st = run_project_cli(project, "status", "--json")
                    self.assertEqual(st.returncode, 0, st.stderr)
                    sdata = json.loads(st.stdout)["data"]
                    self.assertEqual(sdata["root_source"], "project")
                    self.assertEqual(Path(sdata["knowledge_root"]).resolve(), self.root.resolve())
                    self.assertEqual(sdata["card_count"], self.card_count)
                    disc = run_project_cli(project, "discover", "--status", "draft", "--json")
                    self.assertEqual(disc.returncode, 0, disc.stderr)
                    ddata = json.loads(disc.stdout)["data"]
                    self.assertEqual(ddata["cards"], self.draft_count)
                    self.assertEqual(ddata["statuses"], {"draft": self.draft_count} if self.draft_count else {})
                    stable = run_project_cli(project, "discover", "--json")
                    self.assertEqual(stable.returncode, 0, stable.stderr)
                    sdata2 = json.loads(stable.stdout)["data"]
                    self.assertEqual(sdata2["status_view"], "stable")
                    if self.draft_probe:
                        srch = run_project_cli(
                            project, "search", self.draft_probe["title"].lower(),
                            "--status", "draft", "--json",
                        )
                        self.assertEqual(srch.returncode, 0, srch.stderr)
                        hits = json.loads(srch.stdout)["data"]["hits"]
                        self.assertTrue(hits)
                        hit_ids = {h["id"] for h in hits}
                        self.assertIn(self.draft_probe["id"], hit_ids)
                        rd = run_project_cli(
                            project, "read", self.draft_probe["id"], "--status", "draft", "--json",
                        )
                        self.assertEqual(rd.returncode, 0, rd.stderr)
                        rd_data = json.loads(rd.stdout)["data"]
                        self.assertEqual(rd_data["id"], self.draft_probe["id"])
                        self.assertEqual(rd_data["status"], "draft")
                    else:
                        srch = run_project_cli(
                            project, "search", "absent-draft-probe", "--status", "draft", "--json",
                        )
                        self.assertEqual(srch.returncode, 0, srch.stderr)
                        self.assertEqual(json.loads(srch.stdout)["data"]["hits"], [])
                    if mode == "contributor":
                        lint = run_project_cli(project, "--json", script="knowledge_lint.py")
                        self.assertEqual(lint.returncode, 0, lint.stderr + lint.stdout)
                        self.assertTrue(json.loads(lint.stdout)["ok"])
                        idx = run_project_cli(project, "status", "--json", script="knowledge_index.py")
                        self.assertEqual(idx.returncode, 0, idx.stderr + idx.stdout)
                    else:
                        self.assertFalse((project / ".metax-knowledge/bin/knowledge_lint.py").exists())
                    cfg = json.loads((project / ".metax-knowledge/config.json").read_text(encoding="utf-8"))
                    self.assertEqual(Path(cfg["knowledge_root"]).resolve(), self.root.resolve())
                    # Uninstall restores original bytes/mode and is idempotent.
                    up, udata = run_installer(client, project, uninstall=True)
                    self.assertEqual(up.returncode, 0, up.stdout + up.stderr)
                    self.assertEqual(set(udata["removed_skills"]), expected)
                    self.assertEqual(udata["warnings"], [])
                    self.assertEqual(instr.read_bytes(), original)
                    self.assertEqual(stat.S_IMODE(instr.stat().st_mode), 0o640)
                    self.assertFalse((project / ".metax-knowledge").exists())
                    self.assertFalse((project / ".agents").exists())
                    self.assertFalse((project / ".claude").exists())
                    self.assertFalse((project / ".cannbot").exists())
                    again, adata = run_installer(client, project, uninstall=True)
                    self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
                    self.assertTrue(adata["ok"])
                    self.assertEqual(adata["warnings"], ["not installed; nothing to remove"])

    def test_created_instruction_file_and_repeat_install(self):
        project = self.base / "project no instructions"
        project.mkdir()
        p, data = run_installer("claude", project, "consumer")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        instr = project / "CLAUDE.md"
        self.assertTrue(instr.is_file())
        first = instr.read_bytes()
        env_first = (project / ".cannbot/knowledge.env").read_bytes()
        link_inode = (project / ".agents/skills/knowledge-query").lstat().st_ino
        p2, _ = run_installer("claude", project, "consumer")
        self.assertEqual(p2.returncode, 0, p2.stdout + p2.stderr)
        text = instr.read_text(encoding="utf-8")
        self.assertEqual(text.count("<!-- BEGIN METAX-KNOWLEDGE MANAGED -->"), 1)
        self.assertEqual(text.count("<!-- END METAX-KNOWLEDGE MANAGED -->"), 1)
        self.assertEqual(instr.read_bytes(), first)
        self.assertEqual((project / ".cannbot/knowledge.env").read_bytes(), env_first)
        self.assertEqual(link_inode, (project / ".agents/skills/knowledge-query").lstat().st_ino)
        up, udata = run_installer("claude", project, uninstall=True)
        self.assertEqual(up.returncode, 0, up.stdout + up.stderr)
        self.assertEqual(udata["warnings"], [])
        self.assertFalse(instr.exists())
        self.assertFalse((project / ".claude").exists())
        self.assertFalse((project / ".agents").exists())
        self.assertFalse((project / ".metax-knowledge").exists())
        self.assertFalse((project / ".cannbot").exists())

    def test_uninstall_preserves_preexisting_empty_dirs(self):
        project = self.base / "preexisting empty dirs"
        (project / ".claude/skills").mkdir(parents=True)
        (project / ".metax-knowledge/bin").mkdir(parents=True)
        p, data = run_installer("claude", project, "consumer")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        up, udata = run_installer("claude", project, uninstall=True)
        self.assertEqual(up.returncode, 0, up.stdout + up.stderr)
        self.assertEqual(udata["warnings"], [])
        self.assertTrue((project / ".claude/skills").is_dir())
        self.assertTrue((project / ".metax-knowledge/bin").is_dir())
        self.assertEqual(list((project / ".claude/skills").iterdir()), [])
        self.assertEqual(list((project / ".metax-knowledge/bin").iterdir()), [])
        self.assertFalse((project / ".metax-knowledge/config.json").exists())
        self.assertFalse((project / ".metax-knowledge/claude.json").exists())
        self.assertFalse((project / ".agents").exists())
        self.assertFalse((project / ".cannbot").exists())

    def test_coexist_downgrade_and_partial_uninstall(self):
        project = self.base / "coexist project"
        project.mkdir()
        agents = project / "AGENTS.md"
        claude = project / "CLAUDE.md"
        agents_orig = b"# Codex rules\nkeep agents\n"
        claude_orig = b"claude user rules without newline"
        agents.write_bytes(agents_orig)
        claude.write_bytes(claude_orig)
        p, data = run_installer("codex", project, "contributor")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        p, data = run_installer("claude", project, "consumer")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(claude.read_bytes()[:len(claude_orig)], claude_orig)
        self.assertIn("(claude, consumer)", block_of(claude))
        self.assertIn("(codex, contributor)", block_of(agents))
        self.assertEqual({d.name for d in (project / ".agents/skills").iterdir()}, QUERY_SKILLS | CONTRIB_SKILLS)
        self.assertEqual({d.name for d in (project / ".claude/skills").iterdir()}, QUERY_SKILLS)
        bins = {b.name for b in (project / ".metax-knowledge/bin").iterdir()}
        self.assertEqual(bins, {"knowledge_query.py", "knowledge_index.py", "knowledge_lint.py", "knowledge_ingest.py", "resources.py"})
        # Downgrade codex contributor -> consumer; claude consumer stays.
        p, data = run_installer("codex", project, "consumer")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(data["mode"], "consumer")
        codex_skills = {d.name for d in (project / ".agents/skills").iterdir()}
        self.assertEqual(codex_skills, QUERY_SKILLS)
        self.assertIn("(codex, consumer)", block_of(agents))
        self.assertNotIn("Contributor mode adds", block_of(agents))
        self.assertEqual({b.name for b in (project / ".metax-knowledge/bin").iterdir()}, {"knowledge_query.py"})
        # Uninstall claude only; codex must remain functional.
        up, udata = run_installer("claude", project, uninstall=True)
        self.assertEqual(up.returncode, 0, up.stdout + up.stderr)
        self.assertEqual(set(udata["removed_skills"]), QUERY_SKILLS)
        self.assertEqual(udata["warnings"], [])
        self.assertEqual(claude.read_bytes(), claude_orig)
        self.assertFalse((project / ".claude").exists())
        self.assertTrue((project / ".metax-knowledge/bin/knowledge_query.py").is_symlink())
        self.assertTrue((project / ".metax-knowledge/codex.json").is_file())
        self.assertTrue((project / ".cannbot/knowledge.env").is_file())
        self.assertEqual({d.name for d in (project / ".agents/skills").iterdir()}, QUERY_SKILLS)
        self.assertIn("(codex, consumer)", block_of(agents))
        st = run_project_cli(project, "status", "--json")
        self.assertEqual(st.returncode, 0, st.stderr)
        self.assertEqual(json.loads(st.stdout)["data"]["root_source"], "project")
        # Now uninstall codex.
        up, udata = run_installer("codex", project, uninstall=True)
        self.assertEqual(up.returncode, 0, up.stdout + up.stderr)
        self.assertEqual(udata["warnings"], [])
        self.assertEqual(agents.read_bytes(), agents_orig)
        self.assertFalse((project / ".metax-knowledge").exists())
        self.assertFalse((project / ".agents").exists())
        self.assertFalse((project / ".cannbot").exists())

    def test_conflicts_and_modified_content_are_preserved(self):
        # Same-name non-managed Skill
        project = self.base / "conflict skill"
        (project / ".agents/skills/knowledge-query").mkdir(parents=True)
        (project / ".agents/skills/knowledge-query/SKILL.md").write_text("user skill\n", encoding="utf-8")
        before = snapshot(project)
        p, data = run_installer("codex", project, "consumer")
        self.assertEqual(p.returncode, 6)
        self.assertEqual(data["error"]["code"], "install.skill_conflict")
        self.assertEqual(snapshot(project), before)
        # Same-name broken symlink Skill
        project = self.base / "broken skill symlink"
        (project / ".agents/skills").mkdir(parents=True)
        (project / ".agents/skills/knowledge-query").symlink_to(self.base / "missing-target")
        before = snapshot(project)
        p, data = run_installer("codex", project, "consumer")
        self.assertEqual(p.returncode, 6)
        self.assertEqual(data["error"]["code"], "install.skill_conflict")
        self.assertEqual(snapshot(project), before)
        # Unsafe parent symlink
        outside = self.base / "outside dir"
        outside.mkdir()
        project = self.base / "unsafe parent"
        project.mkdir()
        (project / ".agents").symlink_to(outside)
        before = snapshot(project)
        p, data = run_installer("codex", project, "consumer")
        self.assertEqual(p.returncode, 6)
        self.assertEqual(data["error"]["code"], "install.unsafe_path")
        self.assertEqual(snapshot(project), before)
        self.assertEqual(list(outside.iterdir()), [])
        # Unmanaged bin file conflict
        project = self.base / "bin conflict"
        (project / ".metax-knowledge/bin").mkdir(parents=True)
        (project / ".metax-knowledge/bin/knowledge_query.py").write_text("user bin\n", encoding="utf-8")
        before = snapshot(project)
        p, data = run_installer("codex", project, "consumer")
        self.assertEqual(p.returncode, 6)
        self.assertEqual(data["error"]["code"], "install.bin_conflict")
        self.assertEqual(snapshot(project), before)
        # Unmanaged cannbot-style env config is preserved
        project = self.base / "env conflict"
        (project / ".cannbot").mkdir(parents=True)
        env_file = project / ".cannbot/knowledge.env"
        env_file.write_text("export CANNBOT_KNOWLEDGE_ROOT=/elsewhere\n", encoding="utf-8")
        before = snapshot(project)
        p, data = run_installer("claude", project, "consumer")
        self.assertEqual(p.returncode, 6)
        self.assertEqual(data["error"]["code"], "install.env_conflict")
        self.assertEqual(snapshot(project), before)
        self.assertEqual(env_file.read_text(encoding="utf-8"), "export CANNBOT_KNOWLEDGE_ROOT=/elsewhere\n")
        # Unsafe .cannbot symlink parent
        project = self.base / "unsafe env parent"
        project.mkdir()
        (project / ".cannbot").symlink_to(outside)
        before = snapshot(project)
        p, data = run_installer("claude", project, "consumer")
        self.assertEqual(p.returncode, 6)
        self.assertEqual(data["error"]["code"], "install.unsafe_path")
        self.assertEqual(snapshot(project), before)
        # Foreign / malformed markers without manifest
        project = self.base / "foreign markers"
        project.mkdir()
        f = project / "AGENTS.md"
        f.write_text("user\n<!-- BEGIN METAX-KNOWLEDGE MANAGED -->\nold\n<!-- END METAX-KNOWLEDGE MANAGED -->\n", encoding="utf-8")
        before = snapshot(project)
        p, data = run_installer("codex", project, "consumer")
        self.assertEqual(p.returncode, 6)
        self.assertEqual(data["error"]["code"], "install.block_foreign")
        self.assertEqual(snapshot(project), before)
        f.write_text("user\n<!-- BEGIN METAX-KNOWLEDGE MANAGED -->\n", encoding="utf-8")
        before = snapshot(project)
        p, data = run_installer("codex", project, "consumer")
        self.assertEqual(p.returncode, 6)
        self.assertEqual(data["error"]["code"], "install.block_malformed")
        self.assertEqual(snapshot(project), before)
        # Modified managed block: reinstall fails, uninstall preserves modified block.
        project = self.base / "modified block"
        project.mkdir()
        instr = project / "AGENTS.md"
        original = b"base user text\n"
        instr.write_bytes(original)
        p, _ = run_installer("codex", project, "consumer")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        edited = instr.read_text(encoding="utf-8").replace(
            "<!-- END METAX-KNOWLEDGE MANAGED -->",
            "User edit inside block\n<!-- END METAX-KNOWLEDGE MANAGED -->",
        )
        instr.write_text(edited, encoding="utf-8")
        before = snapshot(project)
        p, data = run_installer("codex", project, "consumer")
        self.assertEqual(p.returncode, 6)
        self.assertEqual(data["error"]["code"], "install.block_modified")
        self.assertEqual(snapshot(project), before)
        up, udata = run_installer("codex", project, uninstall=True)
        self.assertEqual(up.returncode, 0, up.stdout + up.stderr)
        self.assertTrue(any("modified; preserved as-is" in w for w in udata["warnings"]))
        self.assertEqual(instr.read_text(encoding="utf-8"), edited)
        self.assertFalse((project / ".metax-knowledge").exists())
        self.assertFalse((project / ".agents").exists())
        self.assertFalse((project / ".cannbot").exists())
        # Modified Skill path: reinstall and uninstall preserve it with warning.
        project = self.base / "modified skill link"
        project.mkdir()
        p, _ = run_installer("codex", project, "consumer")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        link = project / ".agents/skills/knowledge-query"
        custom = project / "local-skill"
        custom.mkdir()
        (custom / "SKILL.md").write_text("local replacement\n", encoding="utf-8")
        link.unlink()
        link.symlink_to(custom)
        p, data = run_installer("codex", project, "consumer")
        self.assertEqual(p.returncode, 6)
        self.assertEqual(data["error"]["code"], "install.skill_modified")
        self.assertEqual(os.readlink(link), str(custom))
        up, udata = run_installer("codex", project, uninstall=True)
        self.assertEqual(up.returncode, 0, up.stdout + up.stderr)
        self.assertTrue(any("preserved modified skill path" in w for w in udata["warnings"]))
        self.assertEqual(os.readlink(link), str(custom))

    def test_preflight_failure_index_preparation_and_rollback(self):
        project = self.base / "rollback project"
        project.mkdir()
        instr = project / "AGENTS.md"
        original = b"user rules\n"
        instr.write_bytes(original)
        os.chmod(instr, 0o600)
        (project / ".metax-knowledge/bin").mkdir(parents=True)
        (project / ".agents/skills").mkdir(parents=True)
        (project / ".agents/skills/keep.txt").write_text("keep\n", encoding="utf-8")
        before = snapshot(project)
        # Missing project path rejected without creating it.
        missing = self.base / "does not exist"
        p, data = run_installer("codex", missing, "consumer")
        self.assertEqual(p.returncode, 3)
        self.assertEqual(data["error"]["code"], "install.project_missing")
        self.assertFalse(missing.exists())
        # Smoke failure rolls back mutations after preflight.
        broken_root = copy_knowledge_root(self.base / "broken root with space")
        (broken_root / "scripts/knowledge_query.py").write_text(
            "import sys\nsys.stderr.write('synthetic smoke failure\\n')\nsys.exit(1)\n",
            encoding="utf-8",
        )
        p, data = run_installer("codex", project, "consumer", install_sh=broken_root / "install.sh")
        self.assertEqual(p.returncode, 6, p.stdout + p.stderr)
        self.assertEqual(data["error"]["code"], "install.smoke_failed")
        self.assertEqual(snapshot(project), before)
        self.assertEqual(instr.read_bytes(), original)
        self.assertEqual(stat.S_IMODE(instr.stat().st_mode), 0o600)
        # Stale index is rebuilt in the local root.
        stale_root = copy_knowledge_root(self.base / "stale root")
        stale_card = card_files(stale_root)[0]
        with stale_card.open("a", encoding="utf-8") as fh:
            fh.write("\n<!-- stale change -->\n")
        project2 = self.base / "preflight rebuild project"
        project2.mkdir()
        instr2 = project2 / "CLAUDE.md"
        instr2.write_bytes(b"claude rules\n")
        p, data = run_installer("claude", project2, "consumer", install_sh=stale_root / "install.sh")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(data["ok"])
        check = run_cmd([sys.executable, str(stale_root / ".agents/skills/knowledge-query/scripts/knowledge_index.py"), "--knowledge-root", str(stale_root), "verify", "--level", "full", "--json"])
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        # Clean checkout without artifacts/index builds the missing index.
        clean_root = copy_knowledge_root(self.base / "clean checkout root", include_index=False)
        self.assertFalse((clean_root / "artifacts").exists())
        project3 = self.base / "clean checkout project"
        project3.mkdir()
        p, data = run_installer("claude", project3, "consumer", install_sh=clean_root / "install.sh")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(data["ok"])
        self.assertTrue((clean_root / "artifacts/index/knowledge.sqlite3").is_file())

    def test_moved_knowledge_root_is_reported_and_reinstall_repairs(self):
        root_a = copy_knowledge_root(self.base / "root A with space")
        project = self.base / "moved root project"
        project.mkdir()
        instr = project / "AGENTS.md"
        original = b"# Project\nkeep me\n"
        instr.write_bytes(original)
        os.chmod(instr, 0o640)
        p, data = run_installer("codex", project, "contributor", install_sh=root_a / "install.sh")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(data["smoke"]["draft_discover_cards"], self.draft_count)
        self.assertEqual(data["smoke"]["default_stable_cards"], self.stable_count)
        cfg = json.loads((project / ".metax-knowledge/config.json").read_text(encoding="utf-8"))
        self.assertEqual(Path(cfg["knowledge_root"]).resolve(), root_a.resolve())
        self.assertIn(str(root_a.resolve()), (project / ".cannbot/knowledge.env").read_text(encoding="utf-8"))
        root_b = self.base / "root B moved with space"
        root_a.rename(root_b)
        # Old project config fails explicitly; no silent fallback to script checkout.
        q = run_cmd([sys.executable, str(self.root / "scripts/knowledge_query.py"), "discover", "--status", "draft", "--json"], cwd=project)
        self.assertEqual(q.returncode, 3, q.stdout + q.stderr)
        self.assertEqual(json.loads(q.stdout)["error"]["code"], "root.not_found")
        # Reinstall from moved root repairs config, symlinks, instructions, env and smoke.
        p, data = run_installer("codex", project, "contributor", install_sh=root_b / "install.sh")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(data["skills"])
        cfg = json.loads((project / ".metax-knowledge/config.json").read_text(encoding="utf-8"))
        self.assertEqual(Path(cfg["knowledge_root"]).resolve(), root_b.resolve())
        for link in (project / ".agents/skills").iterdir():
            self.assertEqual(Path(os.readlink(link)).resolve(), (root_b / ".agents/skills" / link.name).resolve())
        self.assertEqual(Path(os.readlink(project / ".metax-knowledge/bin/knowledge_query.py")).resolve(), (root_b / "scripts/knowledge_query.py").resolve())
        self.assertIn(str(root_b.resolve()), block_of(instr))
        self.assertIn(str(root_b.resolve()), instr.read_text(encoding="utf-8"))
        self.assertIn(str(root_b.resolve()), (project / ".cannbot/knowledge.env").read_text(encoding="utf-8"))
        st = run_project_cli(project, "status", "--json")
        self.assertEqual(st.returncode, 0, st.stderr)
        sdata = json.loads(st.stdout)["data"]
        self.assertEqual(sdata["root_source"], "project")
        self.assertEqual(Path(sdata["knowledge_root"]).resolve(), root_b.resolve())
        self.assertEqual(sdata["card_count"], self.card_count)
        up, udata = run_installer("codex", project, uninstall=True, install_sh=root_b / "install.sh")
        self.assertEqual(up.returncode, 0, up.stdout + up.stderr)
        self.assertEqual(udata["warnings"], [])
        self.assertEqual(instr.read_bytes(), original)
        self.assertEqual(stat.S_IMODE(instr.stat().st_mode), 0o640)
        self.assertFalse((project / ".metax-knowledge").exists())
        self.assertFalse((project / ".agents").exists())
        self.assertFalse((project / ".cannbot").exists())

    def test_reference_install_options_platform_and_prompt_actions(self):
        project = self.base / "reference options project with space"
        project.mkdir()
        instr = project / "CLAUDE.md"
        cannbot_block = "<!-- cannbot-knowledge:start -->\nkept cannbot prompt\n<!-- cannbot-knowledge:end -->\n"
        instr.write_text("# User\n\n" + cannbot_block, encoding="utf-8")
        # Default mode is consumer; skip options are accepted offline.
        p, data = run_installer(
            "claude", project, None,
            extra=("--platform", "c500", "--skip-resources", "--skip-repository-update"),
        )
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(data["mode"], "consumer")
        self.assertEqual(data["default_platform"], "c500")
        env_text = (project / ".cannbot/knowledge.env").read_text(encoding="utf-8")
        self.assertIn("export CANNBOT_KNOWLEDGE_PLATFORM=c500", env_text)
        self.assertIn("export CANNBOT_KNOWLEDGE_PROFILE=consumer", env_text)
        self.assertIn(cannbot_block, instr.read_text(encoding="utf-8"))
        self.assertIn("(claude, consumer)", block_of(instr))
        cfg = json.loads((project / ".metax-knowledge/config.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg.get("default_platform"), "c500")
        # Linked skill applies project default platform when --platform is omitted.
        query = project / ".claude/skills/knowledge-query/scripts/knowledge_query.py"
        if self.platform_probe:
            probe = self.platform_probe
            defaulted = run_cmd([
                sys.executable, str(query), "search", "--query", probe["title"].lower(),
                "--match", "literal", "--status", probe["status"], "-k", "20", "--json",
            ], cwd=project)
            self.assertEqual(defaulted.returncode, 0, defaulted.stderr)
            payload = json.loads(defaulted.stdout)
            self.assertEqual(payload["request"]["platforms"], ["c500"])
            self.assertGreater(payload["count"], 0)
            self.assertIn(probe["id"], {h["path"] for h in payload["results"]})
            # Explicit platform overrides default and excludes non-matching claims.
            explicit = run_cmd([
                sys.executable, str(query), "search", "--query", probe["title"].lower(),
                "--match", "literal", "--platform", "c600u", "--status", probe["status"],
                "-k", "20", "--json",
            ], cwd=project)
            self.assertEqual(explicit.returncode, 0, explicit.stderr)
            exp_payload = json.loads(explicit.stdout)
            self.assertEqual(exp_payload["request"]["platforms"], ["c600u"])
            self.assertNotIn(probe["id"], {h["path"] for h in exp_payload["results"]})
        else:
            defaulted = run_cmd([
                sys.executable, str(query), "search", "--query", "platform-probe",
                "--status", "all", "-k", "1", "--json",
            ], cwd=project)
            self.assertEqual(defaulted.returncode, 0, defaulted.stderr)
            self.assertEqual(json.loads(defaulted.stdout)["request"]["platforms"], ["c500"])
            explicit = run_cmd([
                sys.executable, str(query), "search", "--query", "platform-probe",
                "--platform", "c600u", "--status", "all", "-k", "1", "--json",
            ], cwd=project)
            self.assertEqual(explicit.returncode, 0, explicit.stderr)
            self.assertEqual(json.loads(explicit.stdout)["request"]["platforms"], ["c600u"])
        # Reinstall without --platform preserves the saved platform and env bytes.
        saved_env = (project / ".cannbot/knowledge.env").read_bytes()
        p, data = run_installer("claude", project, "consumer")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual((project / ".cannbot/knowledge.env").read_bytes(), saved_env)
        self.assertEqual(data["default_platform"], "c500")
        # Invalid platform does not modify existing installation.
        before = snapshot(project)
        bad, bad_data = run_installer("claude", project, "consumer", extra=("--platform", "not_registered"))
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(bad_data["error"]["code"], "install.unknown_platform")
        self.assertEqual(snapshot(project), before)
        empty, empty_data = run_installer("claude", project, "consumer", extra=("--platform=",))
        self.assertEqual(empty.returncode, 2)
        self.assertIn("--platform requires a non-empty value", empty_data["error"]["message"])
        self.assertEqual(snapshot(project), before)
        # --with-mcp is rejected without touching .mcp.json or project state.
        mcp, mcp_data = run_installer("claude", project, "consumer", extra=("--with-mcp",))
        self.assertEqual(mcp.returncode, 2)
        self.assertEqual(mcp_data["error"]["code"], "install.unsupported_option")
        self.assertEqual(snapshot(project), before)
        self.assertFalse((project / ".mcp.json").exists())
        # --prompt-action uninstall removes only our managed block and keeps skills/config.
        p = run_cmd(["bash", str(self.root / "install.sh"), "claude", str(project), "--prompt-action", "uninstall"])
        self.assertEqual(p.returncode, 0, p.stderr)
        text = instr.read_text(encoding="utf-8")
        self.assertNotIn("BEGIN METAX-KNOWLEDGE MANAGED", text)
        self.assertIn(cannbot_block, text)
        self.assertTrue((project / ".agents/skills/knowledge-query").is_symlink())
        self.assertTrue((project / ".cannbot/knowledge.env").is_file())
        # --prompt-action reinstall refreshes the managed block without reinstalling links.
        p = run_cmd(["bash", str(self.root / "install.sh"), "claude", str(project), "--prompt-action", "reinstall"])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("BEGIN METAX-KNOWLEDGE MANAGED", instr.read_text(encoding="utf-8"))
        self.assertIn("(claude, consumer)", block_of(instr))
        # Plain (non-JSON) error output uses reference-style failure exit code 2.
        plain = run_cmd(["bash", str(self.root / "install.sh"), "claude", str(project), "consumer", "--platform", "not_registered"])
        self.assertEqual(plain.returncode, 2)
        self.assertIn("unknown platform: not_registered", plain.stderr)
        # Uninstall restores user + cannbot content and removes managed artifacts.
        up, udata = run_installer("claude", project, uninstall=True)
        self.assertEqual(up.returncode, 0, up.stdout + up.stderr)
        self.assertEqual(udata["warnings"], [])
        self.assertEqual(instr.read_text(encoding="utf-8"), "# User\n\n" + cannbot_block)
        self.assertFalse((project / ".metax-knowledge").exists())
        self.assertFalse((project / ".agents").exists())
        self.assertFalse((project / ".claude").exists())
        self.assertFalse((project / ".cannbot").exists())

    def test_user_lines_in_created_env_are_preserved_on_uninstall(self):
        project = self.base / "env user lines"
        project.mkdir()
        p, _ = run_installer("codex", project, "consumer")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        env_file = project / ".cannbot/knowledge.env"
        env_file.write_text(env_file.read_text(encoding="utf-8") + "# user note\nexport USER_FLAG=1\n", encoding="utf-8")
        p2, _ = run_installer("codex", project, "consumer")
        self.assertEqual(p2.returncode, 0, p2.stdout + p2.stderr)
        content_after_reinstall = env_file.read_text(encoding="utf-8")
        self.assertIn("# user note", content_after_reinstall)
        self.assertIn("export USER_FLAG=1", content_after_reinstall)
        up, udata = run_installer("codex", project, uninstall=True)
        self.assertEqual(up.returncode, 0, up.stdout + up.stderr)
        self.assertTrue(any("preserved user lines" in w for w in udata["warnings"]))
        self.assertTrue(env_file.is_file())
        content = env_file.read_text(encoding="utf-8")
        self.assertIn("export USER_FLAG=1", content)
        self.assertNotIn("CANNBOT_KNOWLEDGE_ROOT", content)


if __name__ == "__main__":
    unittest.main()
