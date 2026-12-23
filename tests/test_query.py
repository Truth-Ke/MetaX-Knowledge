"""Index/query tests on a small synthetic catalog: variants, matrix, aliases, scope, stale, visibility."""

from __future__ import annotations

import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402
from metax_knowledge.index import build_index  # noqa: E402
from metax_knowledge.loader import load_repo  # noqa: E402
import knowledge_query as KQ  # noqa: E402

GROUPED = "knowledge/kernel/shared/operators/grouped-gemm.md"
API = "knowledge/kernel/mctlass/apis/contiguous-grouped-gemm.md"
PUBLIC_CORE = "knowledge/kernel/mctlass/apis/mctlass-public-core.md"
DEEPEP = "knowledge/inference/sglang/capabilities/deepep-normal-contract.md"
NORMAL_FLAG = "knowledge/inference/sglang/capabilities/normal-int8-flag.md"
STABLE = "knowledge/inference/sglang/guides/stable-guide.md"


def _grouped_card() -> dict:
    return H.base_card(
        type="Operator",
        title="Grouped GEMM",
        description="Grouped GEMM contract and variants.",
        aliases=["kernel-grouped-gemm"],
        contracts=[{
            "id": "grouped-gemm-contiguous",
            "operator": "grouped-gemm",
            "match": {"grouping": "contiguous", "dtype": "int8"},
            "pending": ["alignment"],
            "variants": ["grouped-mcoplib-mctlass-int8", "grouped-mcoplib-tn-config"],
        }],
        variants=[
            {"id": "grouped-mcoplib-mctlass-int8", "contract": "grouped-gemm-contiguous",
             "applicability": {"chips": ["c500"], "dtypes": ["int8"]}},
            {"id": "grouped-mcoplib-tn-config", "contract": "grouped-gemm-contiguous",
             "applicability": {"chips": ["c600u"], "dtypes": ["bf16"]}},
        ],
        claims=[
            {"id": "c1", "kind": "code", "section": "说明",
             "scope": {"platforms": ["c500"]}, "evidence": ["env"]},
            {"id": "contract-grouped-gemm-contiguous", "kind": "contract", "section": "契约",
             "scope": {"platforms": ["c500", "c550"]}, "evidence": ["env"]},
            {"id": "variant-grouped-mcoplib-mctlass-int8", "kind": "code", "section": "变体",
             "scope": {"platforms": ["c500"]}, "evidence": ["env"]},
            {"id": "variant-grouped-mcoplib-tn-config", "kind": "code", "section": "变体",
             "scope": {"platforms": ["c500"]}, "evidence": ["env"]},
        ],
    )


def _build_template(root: Path) -> None:
    H.write_card(root, GROUPED, _grouped_card(), "## 说明\n\nGrouped GEMM body.\n")
    H.write_card(root, API, H.base_card(
        type="API", title="MCTlassEx Contiguous Grouped GEMM",
        description="MCTlassEx contiguous grouped GEMM API.",
        aliases=["mctlass-grouped"],
        claims=[{"id": "api-claim", "kind": "code", "section": "说明",
                 "scope": {"platforms": ["c500"], "branch": "v0522"}, "evidence": ["env"]}],
    ), "## 说明\n\n[Grouped GEMM](../../shared/operators/grouped-gemm.md)\n")
    H.write_card(root, PUBLIC_CORE, H.base_card(
        type="API", title="mcTlass public header SDK",
        description="mcTlass public header SDK metadata.",
        aliases=["mctlass-public-core"],
        claims=[{"id": "legacy-card", "kind": "code", "section": "说明",
                 "scope": {"platforms": ["c500"], "sdk": "3.8.2.6"}, "evidence": ["env"]}],
    ), "## 说明\n\nmcTlass public header SDK usage.\n")
    H.write_card(root, DEEPEP, H.base_card(
        type="Capability", title="DeepEP normal W4A8 contract",
        description="DeepEP normal W4A8 forward path predicate.",
        aliases=["cap-deepep-normal"],
        support_status="supported",
        public_api=["SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT"],
        constraints=["SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT"],
        claims=[
            {"id": "cr1-normal-w4a8-path", "kind": "code", "section": "路径",
             "scope": {"framework": "sglang", "branch": "cr1", "platforms": ["c500", "c550", "c600u"]},
             "evidence": ["env"],
             "operator_usages": [{"operator": "grouped-gemm", "relation": "calls"}]},
            {"id": "v0522-w4a8-kernel-contract", "kind": "code", "section": "路径",
             "scope": {"framework": "sglang", "branch": "v0522", "platforms": ["c500"]},
             "evidence": ["env"],
             "operator_usages": [{"operator": "grouped-gemm", "relation": "calls"}]},
            {"id": "missing-evidence-claim", "kind": "code", "section": "缺口",
             "scope": {"platforms": ["c500"]}, "evidence": ["missing-key"]},
        ],
    ), "## 说明\n\nDeepEP normal W4A8 grouped_gemm_triton ContinuousGroupedGEMM path.\n")
    H.write_card(root, NORMAL_FLAG, H.base_card(
        type="Capability", title="Normal INT8 flag",
        description="Normal INT8 flag capability.",
        aliases=["cap-deepep-normal"],
        support_status="unknown",
        public_api=["SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT"],
        constraints=["SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT"],
        gaps=["needs observation"],
        claims=[{"id": "normal-int8", "kind": "code", "section": "说明",
                 "scope": {"framework": "sglang", "branch": "v0522", "platforms": ["c550"]},
                 "evidence": ["env"]}],
    ), "## 说明\n\nNormal INT8 flag body.\n")
    H.write_card(root, STABLE, H.base_card(
        status="stable", title="Stable fixture guide",
        description="Stable fixture guide for visibility.",
        aliases=["stable-alias"],
    ), "## 说明\n\n稳定卡正文。\n")


class QueryTests(unittest.TestCase):
    """Core query regressions on a small synthetic catalog (no legacy fixture)."""

    @classmethod
    def setUpClass(cls):
        cls._template_td = tempfile.TemporaryDirectory()
        cls._template = H.synthetic_repo(Path(cls._template_td.name) / "repo")
        _build_template(cls._template)
        build_index(cls._template)

    @classmethod
    def tearDownClass(cls):
        cls._template_td.cleanup()

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = Path(self.td.name) / "repo"
        shutil.copytree(self._template, self.root)

    def tearDown(self):
        self.td.cleanup()

    def q(self, *args):
        buf, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
            rc = KQ.main(["--knowledge-root", str(self.root)] + list(args) + ["--json"])
        return rc, json.loads(buf.getvalue()), buf.getvalue(), err.getvalue()

    def test_status_discover_search_read_draft_vs_stable(self):
        rc, d, out, err = self.q("status")
        self.assertEqual(rc, 0); self.assertFalse(d["data"]["stale"])
        repo0 = load_repo(self.root)
        draft_count = sum(1 for c in repo0.cards if c["fm"].get("status") == "draft")
        stable_count = sum(1 for c in repo0.cards if c["fm"].get("status") == "stable" and c.get("workflow_stage") == "stable")
        rc, d, _, _ = self.q("discover", "--status", "draft")
        self.assertEqual(d["data"]["cards"], draft_count)
        self.assertGreaterEqual(d["data"]["platforms"].get("c500", 0), 1)
        rc, d, _, _ = self.q("discover")
        self.assertEqual(d["data"]["cards"], stable_count)
        rc, d, _, _ = self.q("search", "grouped-gemm")
        self.assertEqual(rc, 0)
        self.assertNotIn("kernel/shared/operators/grouped-gemm", {h["id"] for h in d["data"]["hits"]})
        rc, d, _, _ = self.q("search", "grouped-gemm", "--status", "draft")
        self.assertTrue(any(h["id"] == "kernel/shared/operators/grouped-gemm" for h in d["data"]["hits"]))
        rc, d, _, _ = self.q("read", "kernel/shared/operators/grouped-gemm")
        self.assertEqual(rc, 4); self.assertEqual(d["error"]["code"], "not_found")
        rc, d, _, _ = self.q("read", "kernel/shared/operators/grouped-gemm", "--status", "draft")
        self.assertEqual(rc, 0); self.assertEqual(d["data"]["workflow_stage"], "draft")
        rc, d, _, _ = self.q("search", "Stable fixture")
        self.assertIn("inference/sglang/guides/stable-guide", [h["id"] for h in d["data"]["hits"]])
        self.assertNotIn("kernel/shared/operators/grouped-gemm", {h["id"] for h in d["data"]["hits"]})
        rc, d, _, _ = self.q("search", "Stable fixture", "--status", "draft")
        self.assertNotIn("inference/sglang/guides/stable-guide", [h["id"] for h in d["data"]["hits"]])

    def test_variants_same_contract_and_strict(self):
        rc, d, _, _ = self.q("search", "--operator", "grouped-gemm", "--contract", "grouping=contiguous", "--contract", "dtype=int8", "--status", "draft")
        self.assertEqual(rc, 0)
        hit = d["data"]["hits"][0]
        self.assertEqual(hit["id"], "kernel/shared/operators/grouped-gemm")
        self.assertEqual(hit["match_level"], "exact")
        self.assertEqual(hit["matched_contracts"], ["grouped-gemm-contiguous"])
        self.assertEqual(hit["variant_ids"], ["grouped-mcoplib-mctlass-int8"])
        self.assertEqual(set(hit["pending"]), {"alignment"})
        rc, d, _, _ = self.q("search", "--operator", "grouped-gemm", "--contract", "grouping=contiguous", "--contract", "alignment=16", "--status", "draft")
        self.assertEqual(d["data"]["hits"][0]["match_level"], "candidate")
        rc, d, _, _ = self.q("search", "--operator", "grouped-gemm", "--contract", "grouping=contiguous", "--contract", "alignment=16", "--status", "draft", "--strict")
        self.assertEqual(d["data"]["hits"], [])
        # non-contract search still filters variant applicability by platform
        rc, d, _, _ = self.q("search", "grouped-gemm", "--platform", "c500", "--status", "draft")
        hit = next(h for h in d["data"]["hits"] if h["id"] == "kernel/shared/operators/grouped-gemm")
        self.assertEqual(hit["variant_ids"], ["grouped-mcoplib-mctlass-int8"])

    def test_operator_usage_hits_are_explicit_scoped_and_separate(self):
        rc, d, _, _ = self.q(
            "search", "DeepEP normal W4A8 grouped_gemm_triton ContinuousGroupedGEMM",
            "--operator", "grouped-gemm", "--branch", "cr1", "--platform", "c500", "--status", "draft",
        )
        self.assertEqual(rc, 0)
        hits = d["data"]["hits"]
        self.assertIn("inference/sglang/capabilities/deepep-normal-contract", [h["id"] for h in hits[:5]])
        hit = next(h for h in hits if h["id"] == "inference/sglang/capabilities/deepep-normal-contract")
        self.assertEqual(hit["match_level"], "operator_usage")
        self.assertTrue(hit["operator_usage_only"])
        self.assertEqual(hit["matched_contracts"], [])
        self.assertEqual(hit["variant_ids"], [])
        self.assertEqual(hit["matched_claims"], ["cr1-normal-w4a8-path"])
        self.assertEqual(d["data"]["usage_hit_ids"], ["inference/sglang/capabilities/deepep-normal-contract"])
        usage = hit["matched_operator_usages"][0]
        self.assertEqual(usage["claim_id"], "cr1-normal-w4a8-path")
        self.assertEqual(usage["scope"], {"framework": "sglang", "branch": "cr1", "platforms": ["c500", "c550", "c600u"]})
        self.assertEqual(hit["evidence_keys"], ["env"])
        rc, rd, _, _ = self.q("read", "inference/sglang/capabilities/deepep-normal-contract", "--status", "draft")
        self.assertEqual(rc, 0)
        fm = rd["data"]["frontmatter"]
        self.assertNotIn("contracts", fm)
        self.assertNotIn("variants", fm)
        claim = next(c for c in fm["claims"] if c["id"] == "cr1-normal-w4a8-path")
        self.assertEqual(claim["operator_usages"][0]["relation"], "calls")
        rc, d, _, _ = self.q("search", "--operator", "grouped-gemm", "--branch", "v0522", "--platform", "c500", "--status", "draft")
        self.assertEqual(rc, 0)
        v_hit = next(h for h in d["data"]["hits"] if h["id"] == "inference/sglang/capabilities/deepep-normal-contract")
        self.assertEqual(v_hit["matched_claims"], ["v0522-w4a8-kernel-contract"])
        self.assertEqual(v_hit["matched_operator_usages"][0]["scope"]["branch"], "v0522")
        rc, d, _, _ = self.q("search", "--operator", "grouped-gemm", "--contract", "grouping=contiguous",
                             "--branch", "cr1", "--platform", "c500", "--status", "draft")
        self.assertEqual(rc, 0)
        self.assertNotIn("inference/sglang/capabilities/deepep-normal-contract", {h["id"] for h in d["data"]["hits"]})
        rc, d, _, _ = self.q("search", "--operator", "grouped-gemm", "--branch", "cr1", "--platform", "c500",
                             "--strict", "--status", "draft")
        self.assertEqual(d["data"]["hits"], [])
        rc, d, _, _ = self.q("search", "--operator", "grouped-gemm", "--status", "draft")
        by_id = {h["id"]: h for h in d["data"]["hits"]}
        self.assertFalse(by_id["kernel/shared/operators/grouped-gemm"]["operator_usage_only"])
        self.assertTrue(by_id["kernel/shared/operators/grouped-gemm"]["matched_contracts"])
        self.assertTrue(by_id["inference/sglang/capabilities/deepep-normal-contract"]["operator_usage_only"])
        self.assertEqual(d["data"]["usage_hit_ids"], ["inference/sglang/capabilities/deepep-normal-contract"])

    def test_sdk_scope_uses_explicit_versioned_metadata_only(self):
        rc, d, _, _ = self.q("search", "mcTlass public header SDK", "--platform", "c500", "--sdk", "3.8.2.6", "--status", "draft")
        self.assertEqual(rc, 0)
        self.assertIn("kernel/mctlass/apis/mctlass-public-core", [h["id"] for h in d["data"]["hits"][:5]])
        rc, rd, _, _ = self.q("read", "kernel/mctlass/apis/mctlass-public-core", "--status", "draft")
        claim = next(c for c in rd["data"]["frontmatter"]["claims"] if c["id"] == "legacy-card")
        self.assertEqual(claim["scope"].get("sdk"), "3.8.2.6")
        rc, d, _, _ = self.q("search", "mcTlass public header SDK", "--platform", "c500", "--sdk", "3.10.2.6", "--status", "draft")
        self.assertNotIn("kernel/mctlass/apis/mctlass-public-core", {h["id"] for h in d["data"]["hits"]})
        rc, d, _, _ = self.q("search", "mcTlass public header SDK", "--platform", "c600u", "--sdk", "3.8.2.6", "--status", "draft")
        self.assertEqual(d["data"]["total"], 0)
        rc, d, _, _ = self.q("search", "--operator", "grouped-gemm", "--contract", "grouping=contiguous",
                             "--platform", "c500", "--sdk", "3.8.2.6", "--status", "draft")
        self.assertNotIn("kernel/shared/operators/grouped-gemm", {h["id"] for h in d["data"]["hits"]})

    def test_matrix_projection(self):
        rc, d, _, _ = self.q("matrix", "--status", "draft")
        self.assertEqual(rc, 0)
        rows = {r["id"]: r for r in d["data"]["rows"]}
        flag = rows["inference/sglang/capabilities/normal-int8-flag"]
        self.assertEqual(flag["support_status"], "unknown")
        self.assertEqual(flag["public_api"], ["SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT"])
        self.assertTrue(flag["gaps"])
        deepep = rows["inference/sglang/capabilities/deepep-normal-contract"]
        self.assertEqual(deepep["support_status"], "supported")
        self.assertTrue(any("SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT" in c for c in deepep["constraints"]))

    def test_aliases_and_branch_alias(self):
        rc, d, _, _ = self.q("read", "kernel-grouped-gemm", "--status", "draft")
        self.assertEqual(rc, 0); self.assertEqual(d["data"]["id"], "kernel/shared/operators/grouped-gemm")
        rc, d, _, _ = self.q("search", "kernel-grouped-gemm", "--status", "draft")
        self.assertEqual(d["data"]["hits"][0]["id"], "kernel/shared/operators/grouped-gemm")
        self.assertEqual(d["data"]["hits"][0]["match_level"], "alias")
        rc, d, _, _ = self.q("read", "cap-deepep-normal", "--status", "draft")
        self.assertEqual(rc, 5); self.assertEqual(d["error"]["code"], "alias_ambiguous")
        self.assertEqual(len(d["error"]["details"]["candidates"]), 2)
        rc, d, _, _ = self.q("search", "--branch", "0522", "--status", "draft")
        self.assertEqual(d["filters"]["branch"], "v0522")
        self.assertIn("inference/sglang/capabilities/normal-int8-flag", {h["id"] for h in d["data"]["hits"]})
        rc, d, _, _ = self.q("search", "--branch", "v9999", "--status", "draft")
        self.assertEqual(rc, 2); self.assertEqual(d["error"]["code"], "arg.unknown_branch")

    def test_scope_platform_branch_and_unknown(self):
        rc, d, _, _ = self.q("search", "SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT", "--status", "draft")
        self.assertIn("inference/sglang/capabilities/normal-int8-flag", {h["id"] for h in d["data"]["hits"]})
        rc, d, _, _ = self.q("search", "SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT", "--platform", "c500", "--status", "draft")
        self.assertNotIn("inference/sglang/capabilities/normal-int8-flag", {h["id"] for h in d["data"]["hits"]})
        rc, d, _, _ = self.q("search", "DeepEP normal W4A8", "--branch", "cr1", "--platform", "c500", "--status", "draft")
        ids = {h["id"] for h in d["data"]["hits"]}
        self.assertIn("inference/sglang/capabilities/deepep-normal-contract", ids)
        hit = next(h for h in d["data"]["hits"] if h["id"] == "inference/sglang/capabilities/deepep-normal-contract")
        self.assertIn("cr1-normal-w4a8-path", hit["matched_claims"])
        self.assertFalse(any(p.startswith("evidence_blocked:") for p in hit["pending"]))
        self.assertEqual(hit["evidence_keys"], ["env"])
        self.assertNotIn("inference/sglang/capabilities/normal-int8-flag", ids)
        rc, d, _, _ = self.q("search", "grouped-gemm", "--platform", "c600u", "--status", "draft")
        self.assertNotIn("kernel/shared/operators/grouped-gemm", {h["id"] for h in d["data"]["hits"]})
        rc, d, _, _ = self.q("search", "x", "--platform", "c999", "--status", "draft")
        self.assertEqual(rc, 2); self.assertEqual(d["error"]["code"], "arg.unknown_platform")
        rc, d, _, _ = self.q("read", "inference/sglang/capabilities/deepep-normal-contract", "--status", "draft")
        self.assertIn("v0522-w4a8-kernel-contract", d["data"]["matched_claims"])
        self.assertIn("cr1-normal-w4a8-path", d["data"]["matched_claims"])
        self.assertNotIn("cr1-normal-w4a8-path", d["data"]["unmatched_claims"])
        self.assertIn("missing-evidence-claim", d["data"]["unmatched_claims"])
        cr1_claim = next(c for c in d["data"]["claims"] if c["id"] == "cr1-normal-w4a8-path")
        self.assertEqual(cr1_claim["evidence_status"], "verified")

    def test_sources_related_expect_sha_and_errors(self):
        rc, d, _, _ = self.q("sources", "inference/sglang/capabilities/deepep-normal-contract", "--status", "draft")
        srcs = {s["key"]: s for s in d["data"]["sources"]}
        self.assertEqual(srcs["env"]["verification"], "verified")
        self.assertTrue(srcs["env"]["accessible"])
        self.assertFalse(srcs["env"]["online_checked"])
        rc, d, _, _ = self.q("related", "kernel/mctlass/apis/contiguous-grouped-gemm", "--status", "draft")
        directions = {(e["direction"], e["target"]) for e in d["data"]["related"]}
        self.assertIn(("outgoing", "kernel/shared/operators/grouped-gemm"), directions)
        rc, d, _, _ = self.q("related", "kernel/shared/operators/grouped-gemm", "--status", "draft")
        directions = {(e["direction"], e["target"]) for e in d["data"]["related"]}
        self.assertIn(("incoming", "kernel/mctlass/apis/contiguous-grouped-gemm"), directions)
        rc, d, _, _ = self.q("read", "kernel/shared/operators/grouped-gemm", "--status", "draft")
        sha = d["data"]["card_sha256"]
        rc, d, _, _ = self.q("read", "kernel/shared/operators/grouped-gemm", "--status", "draft", "--expect-sha256", "0" * 64)
        self.assertEqual(rc, 6); self.assertEqual(d["error"]["code"], "snapshot_changed")
        rc, d, _, _ = self.q("read", "kernel/shared/operators/grouped-gemm", "--status", "draft", "--expect-sha256", sha)
        self.assertEqual(rc, 0)
        rc, d, _, _ = self.q("read", "does-not-exist", "--status", "draft")
        self.assertEqual(rc, 4); self.assertEqual(d["error"]["code"], "not_found")
        rc, d, _, _ = self.q("search")
        self.assertEqual(rc, 2); self.assertEqual(d["error"]["code"], "arg.empty_query")
        rc, d, _, _ = self.q("search", "--operator", "grouped-gemm", "--contract", "grouping=contiguous",
                             "--platform", "c600u", "--status", "draft")
        self.assertEqual(rc, 0); self.assertEqual(d["data"]["hits"], [])
        self.assertEqual(d["filters"]["platform"], "c600u")
        self.assertEqual(d["filters"]["contracts"], {"grouping": "contiguous"})
        rc, d, _, _ = self.q("search", "x", "--domain", "inference", "--technology", "vllm", "--profile", "capabilities", "--status", "draft")
        self.assertEqual(rc, 2); self.assertEqual(d["error"]["code"], "arg.illegal_route_filter")

    def test_stale_components_and_corrupt_missing_index(self):
        snapshot = self.root / "sources/snapshots/sglang-metax-dab23465.yaml"
        snapshot.write_text(snapshot.read_text(encoding="utf-8") + "# changed\n", encoding="utf-8")
        rc, d, _, _ = self.q("status")
        self.assertEqual(rc, 0)
        self.assertTrue(d["data"]["stale"])
        self.assertEqual(d["data"]["changed_components"], ["sources"])
        rc, d, _, _ = self.q("search", "grouped-gemm", "--status", "draft")
        self.assertEqual(rc, 3); self.assertEqual(d["error"]["code"], "index_stale")
        self.assertIn("knowledge_index.py build", d["error"]["hint"])
        build_index(self.root)
        (self.root / "README.md").write_text("notes\n", encoding="utf-8")
        rc, d, _, _ = self.q("status")
        self.assertFalse(d["data"]["stale"])
        gov = self.root / "governance/profiles/cards.yaml"
        gov.write_text(gov.read_text(encoding="utf-8") + "\n# rule change\n", encoding="utf-8")
        rc, d, _, _ = self.q("status")
        self.assertEqual(d["data"]["changed_components"], ["governance"])
        build_index(self.root)
        card = self.root / GROUPED
        parts = card.read_text(encoding="utf-8").split("---", 2)
        fm = yaml.safe_load(parts[1])
        fm["aliases"] = list(fm.get("aliases") or []) + ["alias-new"]
        card.write_text("---\n" + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=1000) + "---" + parts[2] + "\nextra line\n", encoding="utf-8")
        rc, d, _, _ = self.q("status")
        self.assertIn("cards", d["data"]["changed_components"])
        self.assertIn("aliases", d["data"]["changed_components"])
        build_index(self.root)
        idx = self.root / "artifacts/index/knowledge.sqlite3"
        idx.write_bytes(b"not a sqlite database")
        rc, d, _, _ = self.q("search", "grouped-gemm", "--status", "draft")
        self.assertEqual(rc, 3); self.assertEqual(d["error"]["code"], "index_corrupt")
        idx.unlink()
        rc, d, _, _ = self.q("status")
        self.assertEqual(rc, 0); self.assertFalse(d["data"]["index_exists"]); self.assertTrue(d["data"]["stale"])
        self.assertIn("build", d["data"]["rebuild_command"])
        rc, d, _, _ = self.q("search", "grouped-gemm", "--status", "draft")
        self.assertEqual(rc, 3); self.assertEqual(d["error"]["code"], "index_missing")

    def test_concurrent_rebuild_remains_valid(self):
        cmd = [sys.executable, str(H.SCRIPTS / "knowledge_index.py"), "--knowledge-root", str(self.root), "build", "--json"]
        p1 = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        p2 = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        o1, e1 = p1.communicate(); o2, e2 = p2.communicate()
        self.assertEqual(p1.returncode, 0, o1 + e1)
        self.assertEqual(p2.returncode, 0, o2 + e2)
        p = H.run_cli("knowledge_index.py", self.root, ["verify", "--json"])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)


class StatusVisibilityTests(unittest.TestCase):
    """Synthetic per-status visibility driven by card status, independent of events."""

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = H.synthetic_repo(Path(self.td.name) / "repo")
        base = "knowledge/inference/sglang/guides/synth-vis"
        H.write_card(self.root, f"{base}/draft.md", H.base_card(
            title="Synthetic Draft Visibility", aliases=["synthetic-draft"]), "## 说明\n\ndraft body\n")
        H.make_stable(self.root, f"{base}/stable.md", H.base_card(
            title="Synthetic Stable Visibility", aliases=["synthetic-stable"]), "## 说明\n\nstable body\n")
        H.make_deprecated(self.root, f"{base}/deprecated.md", H.base_card(
            title="Synthetic Deprecated Visibility", aliases=["synthetic-deprecated"]), "## 说明\n\ndeprecated body\n")
        self.assertFalse((self.root / "logs" / "reviews").exists())
        H.sync(self.root)
        build_index(self.root)

    def tearDown(self):
        self.td.cleanup()

    def q(self, *args):
        buf, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
            rc = KQ.main(["--knowledge-root", str(self.root)] + list(args) + ["--json"])
        return rc, json.loads(buf.getvalue())

    def test_per_status_discover_search_read_visibility(self):
        base_id = "inference/sglang/guides/synth-vis"
        draft_id = f"{base_id}/draft"
        stable_id = f"{base_id}/stable"
        deprecated_id = f"{base_id}/deprecated"

        rc, d = self.q("discover", "--status", "draft")
        self.assertEqual(rc, 0); self.assertEqual(d["data"]["cards"], 1)
        rc, d = self.q("discover", "--status", "stable")
        self.assertEqual(d["data"]["cards"], 1)
        rc, d = self.q("discover")
        self.assertEqual(d["data"]["cards"], 1)
        rc, d = self.q("discover", "--status", "deprecated")
        self.assertEqual(d["data"]["cards"], 1)

        def ids(query, status=None):
            args = ["search", query]
            if status:
                args += ["--status", status]
            rc2, dd = self.q(*args)
            self.assertEqual(rc2, 0, dd)
            return {h["id"] for h in dd["data"]["hits"]}

        self.assertIn(draft_id, ids("synthetic-draft", "draft"))
        self.assertNotIn(draft_id, ids("synthetic-draft", "stable"))
        self.assertNotIn(draft_id, ids("synthetic-draft", "deprecated"))
        self.assertNotIn(draft_id, ids("synthetic-draft"))
        self.assertIn(stable_id, ids("synthetic-stable", "stable"))
        self.assertIn(stable_id, ids("synthetic-stable"))
        self.assertNotIn(stable_id, ids("synthetic-stable", "draft"))
        self.assertNotIn(stable_id, ids("synthetic-stable", "deprecated"))
        self.assertIn(deprecated_id, ids("synthetic-deprecated", "deprecated"))
        self.assertNotIn(deprecated_id, ids("synthetic-deprecated"))

        rc, d = self.q("read", draft_id, "--status", "draft")
        self.assertEqual(rc, 0); self.assertEqual(d["data"]["status"], "draft")
        self.assertEqual(d["data"]["workflow_stage"], "draft")
        rc, d = self.q("read", stable_id, "--status", "stable")
        self.assertEqual(rc, 0); self.assertEqual(d["data"]["workflow_stage"], "stable")
        rc, d = self.q("read", deprecated_id, "--status", "deprecated")
        self.assertEqual(rc, 0); self.assertEqual(d["data"]["status"], "deprecated")
        self.assertEqual(d["data"]["workflow_stage"], "deprecated")
        rc, d = self.q("read", stable_id, "--status", "draft")
        self.assertEqual(rc, 4); self.assertEqual(d["error"]["code"], "not_found")
        # Default stable view is explicit; draft/deprecated never leak in.
        rc, d = self.q("discover")
        self.assertEqual(d["data"]["cards"], 1)
        self.assertEqual(d["data"]["workflow_stages"], {"stable": 1})


if __name__ == "__main__":
    unittest.main()
