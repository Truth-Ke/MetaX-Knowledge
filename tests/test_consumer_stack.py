"""PR07 consumer stack tests: skills/docs, graph, API/operator candidates, audit, root config."""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402
from metax_knowledge.index import build_index, index_path  # noqa: E402
import knowledge_query as KQ  # noqa: E402

ROOT = H.ROOT
GRAPH = ROOT / ".agents/skills/knowledge-ingest/scripts/knowledge_graph.py"
CANDIDATES = ROOT / ".agents/skills/knowledge-ingest/scripts/api_operator_links.py"
STATE = ROOT / ".agents/skills/knowledge-query/scripts/retrieval_state.py"
OUTCOME = ROOT / ".agents/skills/knowledge-query/scripts/retrieval_outcome.py"

AUDIT_DIR = STATE.parent
if str(AUDIT_DIR) not in sys.path:
    sys.path.insert(0, str(AUDIT_DIR))


def _load_script(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


GRAPH_MOD = _load_script("test_knowledge_graph_module", GRAPH)
CANDIDATES_MOD = _load_script("test_api_operator_module", CANDIDATES)
STATE_MOD = _load_script("test_retrieval_state_module", STATE)
OUTCOME_MOD = _load_script("test_retrieval_outcome_module", OUTCOME)


def run_main(module, argv: list[str]):
    """Run a script's main() in-process, avoiding repeated Python CLI startup."""
    buf, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
        rc = module.main(argv)
    return types.SimpleNamespace(returncode=rc, stdout=buf.getvalue(), stderr=err.getvalue())

QUERY_SKILLS = {
    "knowledge-query", "kernel-knowledge-query", "mctlass-knowledge-query",
    "mctriton-knowledge-query", "maca-knowledge-query", "sglang-knowledge-query",
    "vllm-knowledge-query", "model-knowledge-query",
}
CONTRIB_SKILLS = {"knowledge-ingest", "knowledge-lint", "source-ingest", "model-knowledge-ingest"}


class SkillsAndDocsTests(unittest.TestCase):
    def test_skills_required_sections_and_client_links(self):
        root = ROOT / ".agents/skills"
        names = {p.name for p in root.iterdir() if p.is_dir()}
        self.assertTrue(QUERY_SKILLS | CONTRIB_SKILLS <= names)
        for name in sorted(QUERY_SKILLS | CONTRIB_SKILLS):
            text = (root / name / "SKILL.md").read_text(encoding="utf-8")
            fm = yaml.safe_load(text.split("---", 2)[1])
            self.assertEqual(fm["name"], name)
            self.assertTrue(fm.get("description"))
            for marker in ("触发例", "调用命令", "停止条件", "正例任务", "反例任务"):
                self.assertIn(marker, text, name)
        for name in QUERY_SKILLS:
            text = (root / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("--status draft", text, name)
            self.assertIn("stable", text, name)
        self.assertTrue((ROOT / ".claude/skills").is_symlink())
        self.assertEqual((ROOT / ".claude/skills").resolve(), root.resolve())
        self.assertTrue((ROOT / "CLAUDE.md").is_symlink())
        self.assertEqual((ROOT / "CLAUDE.md").resolve(), (ROOT / "AGENTS.md").resolve())
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        for word in ("draft", "stable", "local_only", "graph", "审计可选", "install.sh"):
            self.assertIn(word, agents)
        doc = (ROOT / "docs/installation.md").read_text(encoding="utf-8")
        for word in ("--status draft", "default stable", "0", "--uninstall", "consumer", "contributor", "codex", "claude", "local_only", "来源许可/访问元数据"):
            self.assertIn(word, doc)
        compat_doc = (ROOT / "docs/compatibility.md").read_text(encoding="utf-8")
        for word in ("local_only", "local_only_cards", "local_only_hit_ids", "warnings", "source license/access metadata", "来源许可/访问元数据"):
            self.assertIn(word, compat_doc)
        query_skill = (root / "knowledge-query" / "SKILL.md").read_text(encoding="utf-8")
        for word in ("local_only_cards", "local_only_hit_ids", "warnings", "来源许可/访问元数据"):
            self.assertIn(word, query_skill)
        for name in ("knowledge-query.md", "retrieval-audit.md", "knowledge-contribution.md"):
            self.assertTrue((ROOT / "recipes" / name).is_file())


class GraphTests(unittest.TestCase):
    def test_graph_regenerates_forward_reverse_and_ignores_code_fence(self):
        with tempfile.TemporaryDirectory() as td:
            out1 = Path(td) / "g1.json"
            out2 = Path(td) / "g2.json"
            p1 = run_main(GRAPH_MOD, ["--knowledge-root", str(ROOT), "--out", str(out1), "--json"])
            self.assertEqual(p1.returncode, 0, p1.stderr)
            p2 = run_main(GRAPH_MOD, ["--knowledge-root", str(ROOT), "--out", str(out2), "--json"])
            self.assertEqual(p2.returncode, 0, p2.stderr)
            self.assertEqual(out1.read_bytes(), out2.read_bytes())
            pcheck = run_main(GRAPH_MOD, ["--knowledge-root", str(ROOT), "--out", str(out1), "--check", "--json"])
            self.assertEqual(pcheck.returncode, 0, pcheck.stdout)
            tampered = Path(td) / "tampered.json"
            card_count = sum(
                1 for p in (ROOT / "knowledge").rglob("*.md") if p.name != "index.md"
            )
            tampered.write_text(
                out1.read_text(encoding="utf-8").replace(
                    f'"node_count": {card_count}', f'"node_count": {card_count - 1}'
                ),
                encoding="utf-8",
            )
            pdiff = run_main(GRAPH_MOD, ["--knowledge-root", str(ROOT), "--out", str(tampered), "--check", "--json"])
            self.assertEqual(pdiff.returncode, 1)
            self.assertFalse(json.loads(pdiff.stdout)["ok"])
            g = json.loads(out1.read_text(encoding="utf-8"))
            self.assertEqual(g["node_count"], card_count)
            self.assertGreater(g["edge_count"], 1000)
            fwd_pairs = {(a, e["to"], e["anchor"], e["label"]) for a, es in g["forward"].items() for e in es}
            rev_pairs = {(e["from"], b, e["anchor"], e["label"]) for b, es in g["reverse"].items() for e in es}
            self.assertEqual(fwd_pairs, rev_pairs)
            # small synthetic repo: edit Markdown link vs fenced fake link
            tmp_root = H.synthetic_repo(Path(td) / "repo")
            H.write_card(
                tmp_root, "knowledge/kernel/shared/operators/graph-anchor.md",
                H.base_card(type="Operator", title="Graph anchor", description="Graph anchor card."),
                "## 说明\n\n[Target](graph-target.md)\n",
            )
            H.write_card(
                tmp_root, "knowledge/kernel/shared/operators/graph-target.md",
                H.base_card(type="Operator", title="Graph target", description="Graph target card."),
                "## 说明\n\ngraph target body\n",
            )
            card = tmp_root / "knowledge/kernel/shared/operators/graph-anchor.md"
            base_out = Path(td) / "base.json"
            self.assertEqual(run_main(GRAPH_MOD, ["--knowledge-root", str(tmp_root), "--out", str(base_out), "--json"]).returncode, 0)
            base_edges = json.loads(base_out.read_text())["edge_count"]
            self.assertEqual(base_edges, 1)
            text = card.read_text(encoding="utf-8") + "\n```md\n[ignored](graph-target.md)\n```\n"
            card.write_text(text, encoding="utf-8")
            code_out = Path(td) / "code.json"
            self.assertEqual(run_main(GRAPH_MOD, ["--knowledge-root", str(tmp_root), "--out", str(code_out), "--json"]).returncode, 0)
            self.assertEqual(json.loads(code_out.read_text())["edge_count"], base_edges)
            card.write_text(text + "\n[Target Again](graph-target.md)\n", encoding="utf-8")
            changed_out = Path(td) / "changed.json"
            self.assertEqual(run_main(GRAPH_MOD, ["--knowledge-root", str(tmp_root), "--out", str(changed_out), "--json"]).returncode, 0)
            self.assertEqual(json.loads(changed_out.read_text())["edge_count"], base_edges + 1)

    def test_api_operator_candidates_are_never_verified_edges(self):
        def knowledge_digest():
            h = hashlib.sha256()
            for f in sorted((ROOT / "knowledge").rglob("*")):
                if f.is_file():
                    h.update(f.relative_to(ROOT).as_posix().encode())
                    h.update(f.read_bytes())
            return h.hexdigest()

        before_digest = knowledge_digest()
        p = run_main(CANDIDATES_MOD, ["--knowledge-root", str(ROOT), "--json"])
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        self.assertEqual(data, CANDIDATES_MOD.discover(ROOT))
        self.assertEqual(data["verified_call_edges"], [])
        self.assertGreater(data["candidate_count"], 0)
        pairs = {(c["api"], c["operator"]) for c in data["candidates"]}
        self.assertIn(("kernel/mctlass/apis/contiguous-grouped-gemm", "kernel/shared/operators/grouped-gemm"), pairs)
        for c in data["candidates"]:
            self.assertEqual(c["status"], "candidate")
            self.assertFalse(c["reviewed"])
            self.assertIn("not a verified call edge", c["note"])
            self.assertTrue(c["evidence"])
        self.assertEqual(knowledge_digest(), before_digest)


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._template_td = tempfile.TemporaryDirectory()
        cls._template = H.synthetic_repo(Path(cls._template_td.name) / "repo")
        for name, title in (
            ("grouped-gemm", "Grouped GEMM audit fixture"),
            ("rmsnorm", "RMSNorm audit fixture"),
        ):
            H.write_card(
                cls._template,
                f"knowledge/kernel/shared/operators/{name}.md",
                H.base_card(
                    type="Operator",
                    title=title,
                    description=f"{title} in synthetic draft audit root.",
                    platforms=["c500"],
                ),
                f"## 说明\n\n{name} audit fixture.\n",
            )
        build_index(cls._template)

    @classmethod
    def tearDownClass(cls):
        cls._template_td.cleanup()

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.dir = Path(self.td.name)
        # Small synthetic draft-only copy so audit tests do not depend on live card statuses.
        self.root = self.dir / "audit root"
        shutil.copytree(self._template, self.root)
        self.grouped = self.root / "knowledge/kernel/shared/operators/grouped-gemm.md"
        self.rmsnorm = self.root / "knowledge/kernel/shared/operators/rmsnorm.md"

    def tearDown(self):
        self.td.cleanup()

    def run_script(self, script: Path, args: list[str]):
        module = STATE_MOD if script == STATE else OUTCOME_MOD
        return run_main(module, ["--knowledge-root", str(self.root), *args])

    def make_receipt(self, name="receipt.json", query="/home/alice/private sk-abcdef123456 grouped-gemm", candidates=None):
        out = self.dir / name
        args = ["receipt", "--out", str(out), "--query", query, "--filter", "platform=c500", "--filter", "status=draft", "--json"]
        for cid in candidates or ["kernel/shared/operators/grouped-gemm"]:
            args += ["--candidate", cid]
        p = self.run_script(STATE, args)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return out, json.loads(out.read_text(encoding="utf-8"))

    def make_state(self, receipt: Path, name="state.json", read=None, groups=None):
        out = self.dir / name
        args = ["state", "--receipt", str(receipt), "--out", str(out), "--json"]
        for cid in read or ["kernel/shared/operators/grouped-gemm"]:
            args += ["--read", cid]
        for g in groups or ["core=kernel/shared/operators/grouped-gemm"]:
            args += ["--required-group", g]
        p = self.run_script(STATE, args)
        return p, out, (json.loads(p.stdout) if p.stdout.strip().startswith("{") else None)

    def test_receipt_redaction_exclusive_and_no_symlink_follow(self):
        receipt, data = self.make_receipt()
        raw = receipt.read_text(encoding="utf-8")
        self.assertNotIn("/home/alice", raw)
        self.assertNotIn("sk-abcdef123456", raw)
        self.assertIn("<PATH>", raw)
        self.assertIn("<REDACTED>", raw)
        self.assertRegex(data["index_fingerprint"], r"^[0-9a-f]{64}$")
        self.assertEqual(data["candidates"][0]["id"], "kernel/shared/operators/grouped-gemm")
        # existing target rejected
        p = self.run_script(STATE, ["receipt", "--out", str(receipt), "--candidate", "kernel/shared/operators/grouped-gemm", "--json"])
        self.assertEqual(p.returncode, 6)
        self.assertEqual(json.loads(p.stdout)["error"]["code"], "audit.exists")
        # symlink target rejected without following
        victim = self.dir / "victim.json"
        victim.write_text("keep\n", encoding="utf-8")
        link = self.dir / "link.json"
        link.symlink_to(victim)
        p = self.run_script(STATE, ["receipt", "--out", str(link), "--json"])
        self.assertEqual(p.returncode, 6)
        self.assertEqual(victim.read_text(encoding="utf-8"), "keep\n")

    def test_state_outcome_happy_path_and_card_untouched(self):
        card = self.grouped
        before = hashlib.sha256(card.read_bytes()).hexdigest()
        receipt, _ = self.make_receipt()
        p, state, sdata = self.make_state(receipt)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(sdata["ok"])
        outcome = self.dir / "outcome.json"
        po = self.run_script(OUTCOME, ["--state", str(state), "--out", str(outcome), "--result", "verified", "--cite", "kernel/shared/operators/grouped-gemm", "--json"])
        self.assertEqual(po.returncode, 0, po.stdout + po.stderr)
        odata = json.loads(outcome.read_text(encoding="utf-8"))
        self.assertEqual(odata["result"], "verified")
        self.assertEqual(odata["citations"], ["kernel/shared/operators/grouped-gemm"])
        self.assertFalse(odata["knowledge_card_writes"])
        self.assertEqual(odata["state_sha256"], sdata["state_sha256"])
        self.assertEqual(hashlib.sha256(card.read_bytes()).hexdigest(), before)
        fm = yaml.safe_load(card.read_text(encoding="utf-8").split("---", 2)[1])
        self.assertEqual(fm["status"], "draft")
        self.assertNotIn("verified", fm)
        self.assertNotIn("reviewed", fm)

    def test_tamper_unread_missing_group_and_citations_fail(self):
        card = self.grouped
        before = hashlib.sha256(card.read_bytes()).hexdigest()
        receipt, _ = self.make_receipt()
        p, state, _ = self.make_state(receipt)
        self.assertEqual(p.returncode, 0)
        # unread citation
        po = self.run_script(OUTCOME, ["--state", str(state), "--out", str(self.dir / "o1.json"), "--result", "verified", "--cite", "kernel/shared/operators/rmsnorm", "--json"])
        self.assertEqual(po.returncode, 6)
        self.assertEqual(json.loads(po.stdout)["error"]["code"], "audit.unread_citation")
        # verified without citation
        po = self.run_script(OUTCOME, ["--state", str(state), "--out", str(self.dir / "o2.json"), "--result", "verified", "--json"])
        self.assertEqual(po.returncode, 6)
        self.assertEqual(json.loads(po.stdout)["error"]["code"], "audit.citations_required")
        # missing required group fails outcome
        p2, state2, s2 = self.make_state(receipt, name="state2.json", read=["kernel/shared/operators/grouped-gemm"], groups=["missing=kernel/shared/operators/rmsnorm"])
        self.assertEqual(p2.returncode, 0)
        self.assertEqual(s2["missing_required_groups"], ["missing"])
        po = self.run_script(OUTCOME, ["--state", str(state2), "--out", str(self.dir / "o3.json"), "--result", "inconclusive", "--json"])
        self.assertEqual(po.returncode, 6)
        self.assertEqual(json.loads(po.stdout)["error"]["code"], "audit.missing_required_groups")
        # tamper state
        tampered = self.dir / "state_tampered.json"
        sd = json.loads(state.read_text(encoding="utf-8"))
        sd["read_cards"]["kernel/shared/operators/rmsnorm"] = "0" * 64
        tampered.write_text(json.dumps(sd), encoding="utf-8")
        po = self.run_script(OUTCOME, ["--state", str(tampered), "--out", str(self.dir / "o4.json"), "--result", "inconclusive", "--json"])
        self.assertEqual(po.returncode, 6)
        self.assertEqual(json.loads(po.stdout)["error"]["code"], "audit.state_tampered")
        # tamper receipt after state
        receipt.write_text(receipt.read_text(encoding="utf-8") + " ", encoding="utf-8")
        po = self.run_script(OUTCOME, ["--state", str(state), "--out", str(self.dir / "o5.json"), "--result", "inconclusive", "--json"])
        self.assertEqual(po.returncode, 6)
        self.assertEqual(json.loads(po.stdout)["error"]["code"], "audit.receipt_tampered")
        self.assertEqual(hashlib.sha256(card.read_bytes()).hexdigest(), before)

    def test_outcome_exclusive_and_concurrent_same_path(self):
        receipt, _ = self.make_receipt()
        p, state, _ = self.make_state(receipt)
        self.assertEqual(p.returncode, 0)
        out = self.dir / "race.json"
        cmd = [sys.executable, str(OUTCOME), "--knowledge-root", str(self.root), "--state", str(state), "--out", str(out), "--result", "verified", "--cite", "kernel/shared/operators/grouped-gemm", "--json"]
        procs = [subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(2)]
        results = []
        for proc in procs:
            stdout, stderr = proc.communicate(timeout=30)
            results.append((proc.returncode, stdout, stderr))
        codes = sorted(r[0] for r in results)
        self.assertEqual(codes, [0, 6])
        final = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(final["result"], "verified")


class RootResolutionTests(unittest.TestCase):
    def test_project_config_priority_and_invalid_root_conflict(self):
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td) / "project with space"
            proj.mkdir()
            (proj / ".metax-knowledge").mkdir()
            cfg = proj / ".metax-knowledge/config.json"
            cfg.write_text(json.dumps({"schema_version": 1, "knowledge_root": str(ROOT)}), encoding="utf-8")
            old_env = os.environ.pop("METAX_KNOWLEDGE_ROOT", None)
            try:
                with contextlib.chdir(proj):
                    p = run_main(KQ, ["status", "--json"])
                self.assertEqual(p.returncode, 0, p.stderr)
                data = json.loads(p.stdout)["data"]
                self.assertEqual(data["root_source"], "project")
                self.assertEqual(Path(data["knowledge_root"]).resolve(), ROOT.resolve())
                # config pointing at missing root fails explicitly instead of falling back to script root
                cfg.write_text(json.dumps({"schema_version": 1, "knowledge_root": str(Path(td) / "missing-root")}), encoding="utf-8")
                with contextlib.chdir(proj):
                    p = run_main(KQ, ["discover", "--status", "draft", "--json"])
                self.assertEqual(p.returncode, 3)
                self.assertEqual(json.loads(p.stdout)["error"]["code"], "root.not_found")
                # explicit flag overrides broken config
                with contextlib.chdir(proj):
                    p = run_main(KQ, ["--knowledge-root", str(ROOT), "discover", "--status", "draft", "--json"])
                self.assertEqual(p.returncode, 0)
                con = sqlite3.connect(f"file:{index_path(ROOT)}?mode=ro", uri=True)
                try:
                    draft_count = con.execute("SELECT count(*) FROM cards WHERE status='draft'").fetchone()[0]
                finally:
                    con.close()
                self.assertEqual(json.loads(p.stdout)["data"]["cards"], draft_count)
            finally:
                if old_env is not None:
                    os.environ["METAX_KNOWLEDGE_ROOT"] = old_env


if __name__ == "__main__":
    unittest.main()
