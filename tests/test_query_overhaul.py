"""Phase 1 query engine overhaul tests (BM25F, CJK proximity, identifiers, cutoffs, tags/scope/exclusions, eval metrics)."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import math
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402
from metax_knowledge import scope as scope_mod  # noqa: E402
from metax_knowledge import textmatch as tm  # noqa: E402
from metax_knowledge.index import build_index, index_path  # noqa: E402
from metax_knowledge.loader import KnowledgeError, load_repo  # noqa: E402
from metax_knowledge.online import connect_online_db, unified_search  # noqa: E402
from metax_knowledge.query import (  # noqa: E402
    QueryBatch,
    _bundle_fields,
    _text_score,
    cmd_search,
    normalize_filters,
)
import knowledge_query as KQ  # noqa: E402


ROOT = H.ROOT
COMPAT_PATH = ROOT / ".agents/skills/knowledge-query/scripts/knowledge_query.py"
EVAL_PATH = ROOT / "evals" / "run_retrieval.py"


def _load_compat():
    spec = importlib.util.spec_from_file_location("compat_knowledge_query_overhaul", COMPAT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_eval_module():
    spec = importlib.util.spec_from_file_location("run_retrieval_overhaul", EVAL_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _stable_card(title, description, *, aliases=(), tags=None, body="", claims=None, **extra):
    fm = H.base_card(
        title=title,
        description=description,
        aliases=list(aliases),
        tags=list(tags) if tags is not None else ["task.lookup", "topic.runtime"],
        status="stable",
        **extra,
    )
    if claims is not None:
        fm["claims"] = claims
    return fm


class BM25FAndFilteredStatsTests(unittest.TestCase):
    def test_field_weights_slopes_and_non_negative_idf(self):
        self.assertEqual(tm.FIELD_WEIGHTS["symbol"], 4.5)
        self.assertEqual(tm.FIELD_WEIGHTS["alias_exact"], 4.5)
        self.assertEqual(tm.FIELD_WEIGHTS["alias"], 3.6)
        self.assertEqual(tm.FIELD_WEIGHTS["title"], 2.8)
        self.assertEqual(tm.FIELD_WEIGHTS["tags"], 2.0)
        self.assertEqual(tm.FIELD_WEIGHTS["constraints"], 1.6)
        self.assertEqual(tm.FIELD_WEIGHTS["description"], 1.6)
        self.assertEqual(tm.FIELD_WEIGHTS["id"], 1.4)
        self.assertEqual(tm.FIELD_WEIGHTS["body"], 1.0)
        self.assertLess(tm.FIELD_WEIGHTS["body"], tm.FIELD_WEIGHTS["description"])
        self.assertLess(tm.FIELD_WEIGHTS["body"], tm.FIELD_WEIGHTS["title"])
        self.assertEqual(tm.FIELD_B["symbol"], 0.10)
        self.assertEqual(tm.FIELD_B["alias_exact"], 0.10)
        self.assertEqual(tm.FIELD_B["alias"], 0.15)
        self.assertEqual(tm.FIELD_B["title"], 0.20)
        self.assertEqual(tm.FIELD_B["tags"], 0.25)
        self.assertEqual(tm.FIELD_B["constraints"], 0.25)
        self.assertEqual(tm.FIELD_B["description"], 0.30)
        self.assertEqual(tm.FIELD_B["id"], 0.15)
        self.assertTrue(0.70 <= tm.FIELD_B["body"] <= 0.85)
        # Lucene non-negative IDF: strictly positive floor, monotonic decreasing in df.
        idf0 = tm.idf_from_df(0, 100)
        idf10 = tm.idf_from_df(10, 100)
        idf90 = tm.idf_from_df(90, 100)
        idf100 = tm.idf_from_df(100, 100)
        self.assertGreater(idf0, idf10)
        self.assertGreater(idf10, tm.idf_from_df(50, 100))
        self.assertGreater(tm.idf_from_df(50, 100), idf90)
        self.assertGreaterEqual(idf90, tm.IDF_FLOOR)
        self.assertGreaterEqual(idf100, tm.IDF_FLOOR)
        self.assertGreaterEqual(idf0, tm.IDF_FLOOR)

    def test_pre_saturated_length_normalization_and_body_weight_bound(self):
        corpus = [
            "alpha " * 8 + "short alpha note",
            "alpha " + "filler " * 200 + "alpha",
        ] + [f"unrelated guide {i}" for i in range(20)]
        plan = tm.QueryPlan("alpha", corpus)
        base = {k: "" for k in tm.FIELD_ORDER}
        short_body = dict(base, body="alpha note", id="c")
        long_body = dict(base, body="alpha " + "filler " * 300 + "alpha", id="d")
        title_only = dict(base, title="alpha guide", id="e")
        desc_only = dict(base, description="alpha guide", id="f")
        body_only = dict(base, body="alpha guide", id="g")
        alias_only = dict(base, alias="alpha", id="h")
        s_short, lvl_short, basis_short = tm.score_fields_detailed(plan, short_body)
        s_long, lvl_long, _ = tm.score_fields_detailed(plan, long_body)
        s_title, lvl_title, basis_title = tm.score_fields_detailed(plan, title_only)
        s_desc, _, _ = tm.score_fields_detailed(plan, desc_only)
        s_body, lvl_body, basis_body = tm.score_fields_detailed(plan, body_only)
        s_alias, lvl_alias, basis_alias = tm.score_fields_detailed(plan, alias_only)
        self.assertGreater(s_short, s_long)
        self.assertGreater(s_title, s_body)
        self.assertGreater(s_desc, s_body)
        self.assertGreater(s_alias, s_title)
        self.assertEqual(lvl_short, "body")
        self.assertIn("body", basis_short)
        self.assertEqual(lvl_title, "title")
        self.assertIn("title", basis_title)
        self.assertEqual(lvl_body, "body")
        self.assertEqual(lvl_alias, "alias")
        self.assertIn("alias", basis_alias)

    def test_filtered_subset_stats_in_native_search_discover_and_compat(self):
        with tempfile.TemporaryDirectory() as td:
            root = H.synthetic_repo(Path(td) / "repo")
            stable_a = "knowledge/inference/sglang/guides/subset-stable.md"
            stable_b = "knowledge/inference/sglang/guides/subset-stable-b.md"
            draft = "knowledge/inference/sglang/guides/subset-draft.md"
            H.write_card(root, stable_a, _stable_card("Subset Stable Alpha", "subsetmark stable alpha card"), "## 说明\n\nsubsetmark stable body.\n")
            H.write_card(root, stable_b, _stable_card("Subset Stable Beta", "unrelated second stable card"), "## 说明\n\nsecond stable body.\n")
            H.write_card(root, draft, H.base_card(title="Draft Hidden Alpha", description="subsetmark draft only"), "## 说明\n\ndraftonlytoken subsetmark.\n")
            build_index(root)
            captured = []
            real_plan = tm.QueryPlan

            def capture_plan(query, texts=None, *, field_docs=None, field_lengths=None):
                captured.append({
                    "texts": list(texts) if texts is not None else None,
                    "field_docs": list(field_docs) if field_docs is not None else None,
                    "field_lengths": list(field_lengths) if field_lengths is not None else None,
                })
                return real_plan(query, texts, field_docs=field_docs, field_lengths=field_lengths)

            with QueryBatch(root) as batch:
                with mock.patch("metax_knowledge.query.QueryPlan", side_effect=capture_plan):
                    batch.search({"query": "subsetmark", "status": "stable", "platform": "c500"}, limit=5)
                    batch.discover({"query": "subsetmark", "status": "stable"})
                search_plan = captured[0]
                discover_plan = captured[1]
                # Only the two visible stable cards enter corpus statistics.
                self.assertEqual(len(search_plan["texts"]), 2)
                self.assertEqual(len(search_plan["field_lengths"]), 2)
                self.assertTrue(any("subsetmark" in text for text in search_plan["texts"]))
                self.assertFalse(any("draftonlytoken" in text for text in search_plan["texts"]))
                self.assertEqual(len(discover_plan["texts"]), 2)
                self.assertEqual(len(discover_plan["field_lengths"]), 2)
                self.assertFalse(any("draftonlytoken" in text for text in discover_plan["texts"]))

            compat = _load_compat()
            meta, cards = compat.compat.load_index_cards(root)
            parser = compat.build_parser()
            args = parser.parse_args([
                "search", "--query", "subsetmark", "--status", "stable",
                "--match", "text", "--platform", "c500", "-k", "5", "--json",
            ])
            args.platform = ["c500"]
            compat_captured = []

            def compat_capture(query, texts=None, *, field_docs=None, field_lengths=None):
                compat_captured.append({
                    "texts": list(texts) if texts is not None else None,
                    "field_docs": list(field_docs) if field_docs is not None else None,
                })
                return real_plan(query, texts, field_docs=field_docs, field_lengths=field_lengths)

            with mock.patch.object(compat, "QueryPlan", side_effect=compat_capture):
                payload = compat.search_payload(root, cards, meta, args)
            self.assertEqual(len(compat_captured), 1)
            self.assertEqual(len(compat_captured[0]["texts"]), 2)
            self.assertEqual(len(compat_captured[0]["field_docs"]), 2)
            self.assertTrue(any(hit["path"] == "inference/sglang/guides/subset-stable" for hit in payload["results"]))
            self.assertNotIn("inference/sglang/guides/subset-draft", {hit["path"] for hit in payload["results"]})


class CjkAndIdentifierTests(unittest.TestCase):
    def test_cjk_fragment_idf_weighting_and_same_field_gate(self):
        corpus = ["量子", "计算", "计算", "计算", "计算"] + [f"filler doc {i}" for i in range(15)]
        plan = tm.QueryPlan("量子计算", corpus)
        self.assertEqual(plan.cjk_units[0].kind, "long")
        frags = {frag: idf for _off, frag, idf in plan.cjk_units[0].fragments}
        self.assertGreater(frags["量子"], frags["计算"])
        base = {k: "" for k in tm.FIELD_ORDER}
        rare = tm.score_fields_detailed(plan, dict(base, body="量子", id="a"))
        common = tm.score_fields_detailed(plan, dict(base, body="计算", id="b"))
        self.assertGreater(rare[0], common[0])

        # Same-field rule: fragments split across title and body must not stitch.
        plan2 = tm.QueryPlan("精度问题怎么办", ["精度问题", "precision note"])
        split_fields = {k: "" for k in tm.FIELD_ORDER}
        split_fields.update(title="精度", body="问题", id="x")
        self.assertEqual(tm.score_fields_detailed(plan2, split_fields)[0], 0.0)
        same_fields = dict(split_fields, title="", body="精度问题")
        self.assertGreater(tm.score_fields_detailed(plan2, same_fields)[0], 0.0)

    def test_cjk_body_proximity_rejects_far_scatter_and_accepts_dense_phrase(self):
        dense_text = "甲乙丙丁 dense phrase"
        far_text = "甲乙" + ("填充" * 3000) + "丙丁"
        corpus = [dense_text, far_text, "unrelated"]
        plan = tm.QueryPlan("甲乙丙丁", corpus)
        base = {k: "" for k in tm.FIELD_ORDER}
        dense = tm.score_fields_detailed(plan, dict(base, body=dense_text, id="dense"))
        far = tm.score_fields_detailed(plan, dict(base, body=far_text, id="far"))
        self.assertGreater(dense[0], 0.0)
        self.assertEqual(far[0], 0.0)

    def test_split_code_identifier_and_boundaries(self):
        self.assertEqual(tm.split_code_identifier("mcGetDeviceCount"), ["mcgetdevicecount", "mc", "get", "device", "count"])
        self.assertEqual(tm.split_code_identifier("grouped_gemm_triton"), ["grouped_gemm_triton", "grouped", "gemm", "triton"])
        self.assertEqual(tm.split_code_identifier("ContinuousGroupedGEMM"), ["continuousgroupedgemm", "continuous", "grouped", "gemm"])
        self.assertEqual(tm.split_code_identifier("C500"), ["c500"])
        w4a8 = tm.split_code_identifier("W4A8")
        self.assertEqual(w4a8[0], "w4a8")
        self.assertNotIn("w", w4a8)
        self.assertNotIn("4", w4a8)
        self.assertEqual(tm.split_code_identifier("mctlass::gemm_unified_v9")[0], "mctlass::gemm_unified_v9")
        self.assertEqual(tm.TEXT_TOKEN_RE.findall("C500显存 RoPE算子 64KiB"), ["C500", "显存", "RoPE", "算子", "64KiB"])

    def test_dual_identifier_matching_and_unknown_guard(self):
        with tempfile.TemporaryDirectory() as td:
            root = H.synthetic_repo(Path(td) / "repo")
            H.write_card(
                root, "knowledge/kernel/mctlass/guides/continuous-grouped.md",
                _stable_card(
                    "MCTlass Grouped Dispatch",
                    "ContinuousGroupedGEMM dispatches grouped_gemm_triton kernels.",
                    aliases=["grouped-dispatch"],
                ),
                "## 说明\n\n`ContinuousGroupedGEMM` and `grouped_gemm_triton` are live paths.\n",
            )
            H.write_card(
                root, "knowledge/runtime/maca/guides/device-count.md",
                _stable_card(
                    "Device Count Query",
                    "mcGetDeviceCount returns visible device count.",
                    aliases=["device-count-guide"],
                    public_api=["mcGetDeviceCount"],
                ),
                "## 说明\n\nmcGetDeviceCount attributes and device count lookup.\n",
            )
            H.write_card(
                root, "knowledge/kernel/mctlass/guides/unknown-trap.md",
                _stable_card(
                    "mctlass gemm unrelated trap",
                    "mctlass gemm API usage notes.",
                    aliases=["trap"],
                ),
                "## 说明\n\nmctlass gemm API usage examples.\n",
            )
            build_index(root)
            with QueryBatch(root) as batch:
                grouped_ids = [h["id"] for h in batch.search({"query": "ContinuousGroupedGEMM", "status": "stable", "platform": "c500"}, limit=5)["hits"]]
                self.assertEqual(grouped_ids[0], "kernel/mctlass/guides/continuous-grouped")
                natural = batch.search({"query": "grouped gemm", "status": "stable", "platform": "c500"}, limit=5)
                self.assertIn("kernel/mctlass/guides/continuous-grouped", [h["id"] for h in natural["hits"]])
                device = batch.search({"query": "device count", "status": "stable", "platform": "c500"}, limit=5)
                self.assertEqual(device["hits"][0]["id"], "runtime/maca/guides/device-count")
                self.assertEqual(
                    batch.search({"query": "mcGetDeviceCount", "status": "stable", "platform": "c500"}, limit=5)["hits"][0]["id"],
                    "runtime/maca/guides/device-count",
                )
                # Unknown compound identifier must stay rejected even when its
                # split parts (mctlass/gemm/API) exist in visible cards.
                self.assertEqual(
                    batch.search({"query": "mctlass::gemm_unified_v9 API 用法", "status": "stable", "platform": "c500"}, limit=5)["total"],
                    0,
                )
                self.assertEqual(
                    batch.search({"query": "Triton-Ascend 编译限制", "status": "stable", "platform": "c500"}, limit=5)["total"],
                    0,
                )
                self.assertEqual(
                    batch.search({"query": "quantum flux capacitor operator", "status": "stable", "platform": "c500"}, limit=5)["total"],
                    0,
                )
            # Mixed CJK/ASCII boundaries.
            H.write_card(
                root, "knowledge/runtime/maca/guides/mixed-boundary.md",
                _stable_card("Mixed Boundary", "C500 显存 说明 RoPE 算子", aliases=["mixed-boundary"]),
                "## 说明\n\nC500显存 与 RoPE算子 说明。\n",
            )
            build_index(root)
            with QueryBatch(root) as batch:
                mixed = batch.search({"query": "C500显存", "status": "stable", "platform": "c500"}, limit=5)
                self.assertIn("runtime/maca/guides/mixed-boundary", [h["id"] for h in mixed["hits"]])


class FusionCoverageAndScoreTests(unittest.TestCase):
    def test_evidence_basis_match_level_and_exact_band(self):
        with tempfile.TemporaryDirectory() as td:
            root = H.synthetic_repo(Path(td) / "repo")
            H.write_card(
                root, "knowledge/inference/sglang/guides/exact-alias.md",
                _stable_card(
                    "Exact Alias Card",
                    "Contains the exact alias token.",
                    aliases=["exact-alias-token", "kernel-target"],
                ),
                "## 说明\n\nexact-alias-token body.\n",
            )
            H.write_card(
                root, "knowledge/inference/sglang/guides/lexical-body.md",
                _stable_card(
                    "Description Target",
                    "description-tier-token appears in description",
                    aliases=["other-card"],
                ),
                "## 说明\n\nbody mentions description-tier-token once.\n",
            )
            build_index(root)
            bundle = {
                "fm": {"title": "T", "description": "", "aliases": ["exact-alias-token"], "constraints": [], "public_api": []},
                "claims": [], "contracts": [], "variants": [],
                "card": {"id": "test/card", "body": "", "search_text": ""},
            }
            self.assertEqual(_text_score(bundle, "exact-alias-token")[:2], (100.0, "alias"))
            with QueryBatch(root) as batch:
                exact = batch.search({"query": "exact-alias-token", "status": "stable", "platform": "c500"}, limit=5)["hits"][0]
                self.assertEqual(exact["match_level"], "alias")
                self.assertTrue(exact["match_basis"])
                self.assertIn("alias", exact["match_basis"])
                self.assertTrue(0.85 < exact["score"] <= 1.0)
                desc = batch.search({"query": "description-tier-token", "status": "stable", "platform": "c500"}, limit=5)["hits"]
                target = next(h for h in desc if h["id"] == "inference/sglang/guides/lexical-body")
                self.assertEqual(target["match_level"], "description")
                self.assertIn("description", target["match_basis"])
                self.assertIn("body", target["match_basis"])
                self.assertEqual(target["match_basis"][0], "description")
                self.assertTrue(0.0 <= target["score"] <= 0.85)

    def test_coverage_tightening_rejects_single_body_word(self):
        corpus = ["alpha beta gamma", "alpha only", "beta gamma"] + [f"other {i}" for i in range(20)]
        plan = tm.QueryPlan("alpha beta gamma", corpus)
        base = {k: "" for k in tm.FIELD_ORDER}
        only_one = tm.score_fields_detailed(plan, dict(base, body="gamma appears once", id="x"))
        self.assertEqual(only_one[0], 0.0)
        full = tm.score_fields_detailed(plan, dict(base, title="alpha beta gamma", id="y"))
        self.assertGreater(full[0], 0.0)
        self.assertEqual(full[1], "title")
        self.assertIn("title", full[2])

    def test_bilingual_structural_anchor_fallback(self):
        corpus = ["flashmla operator"] + [f"other filler {i}" for i in range(30)]
        plan = tm.QueryPlan("FlashMLA 稀疏解码 分区", corpus)
        base = {k: "" for k in tm.FIELD_ORDER}
        # A high-IDF bilingual anchor in a structural field can carry the
        # narrow fallback even when the Chinese paraphrase is absent.
        anchored = dict(base, title="flashmla operator", symbol="flashmla", id="f")
        score, level, basis = tm.score_fields_detailed(plan, anchored)
        self.assertGreater(score, 0.0)
        self.assertIn("title", basis)
        # The same term in body only cannot use the structural anchor fallback.
        body_only = dict(base, body="flashmla operator", id="b")
        self.assertEqual(tm.score_fields_detailed(plan, body_only)[0], 0.0)

    def test_prune_absolute_floor_relative_cutoff_and_cliff(self):
        self.assertEqual(tm.prune_ranked_scores([{"id": "weak", "score": 0.05}], lambda x: x["score"]), [])
        self.assertEqual(
            tm.prune_ranked_scores([{"id": "weak", "score": tm.ABS_MIN_SCORE / 2}], lambda x: x["score"], exact_fn=lambda x: False),
            [],
        )
        exact = [{"id": "exact", "score": 0.98, "exact": True}, {"id": "lex", "score": 0.50, "exact": False}]
        self.assertEqual(len(tm.prune_ranked_scores(exact, lambda x: x["score"], exact_fn=lambda x: x["exact"])), 2)
        items = [
            {"id": "r1", "score": 0.80},
            {"id": "r2", "score": 0.70},
            {"id": "r3", "score": 0.60},
            {"id": "r4", "score": 0.55},
            {"id": "r5", "score": 0.50},
            {"id": "r6", "score": 0.30},  # < 0.48 * 0.80 at rank #6
            {"id": "r7", "score": 0.29},
        ]
        self.assertEqual([x["id"] for x in tm.prune_ranked_scores(items, lambda x: x["score"])], ["r1", "r2", "r3", "r4", "r5"])
        cliff = [
            {"id": "a", "score": 0.90},
            {"id": "b", "score": 0.85},
            {"id": "c", "score": 0.80},
            {"id": "d", "score": 0.78},
            {"id": "e", "score": 0.35},  # ratio 0.449 < 0.52 and 0.35 < 0.45
            {"id": "f", "score": 0.34},
        ]
        self.assertEqual([x["id"] for x in tm.prune_ranked_scores(cliff, lambda x: x["score"])], ["a", "b", "c", "d"])

    def test_native_and_compat_expose_normalized_score_and_basis(self):
        with tempfile.TemporaryDirectory() as td:
            root = H.synthetic_repo(Path(td) / "repo")
            H.write_card(
                root, "knowledge/inference/sglang/guides/normalized-score.md",
                _stable_card("Normalized Score Target", "normalized-score marker description", aliases=["normalized-alias"]),
                "## 说明\n\nnormalized body content.\n",
            )
            build_index(root)
            proc = H.run_cli_json("knowledge_query.py", root, ["search", "Normalized Score", "--platform", "c500", "--json"])
            rc, payload, out, err = proc
            self.assertEqual(rc, 0, err)
            hit = payload["data"]["hits"][0]
            self.assertTrue(0.0 <= hit["score"] <= 1.0)
            self.assertIsInstance(hit["match_basis"], list)

            compat = _load_compat()
            meta, cards = compat.compat.load_index_cards(root)
            args = compat.build_parser().parse_args([
                "search", "--query", "normalized", "--status", "stable", "--platform", "c500", "-k", "5", "--json",
            ])
            cpayload = compat.search_payload(root, cards, meta, args)
            self.assertTrue(cpayload["results"])
            for chit in cpayload["results"]:
                self.assertTrue(0.0 <= chit["score"] <= 1.0)
                self.assertIsInstance(chit["match_basis"], list)
                self.assertIn("match_level", chit)


class TagsScopeExclusionAndRoutesTests(unittest.TestCase):
    def _tagged_root(self, td: Path) -> Path:
        root = H.synthetic_repo(td / "repo")
        H.write_card(
            root, "knowledge/inference/sglang/guides/tag-alpha.md",
            _stable_card("Tag Alpha", "attention tagged card", aliases=["tag-alpha"], tags=["task.lookup", "topic.attention"]),
            "## 说明\n\ntag alpha body.\n",
        )
        H.write_card(
            root, "knowledge/inference/sglang/guides/tag-beta.md",
            _stable_card("Tag Beta", "memory tagged card", aliases=["tag-beta"], tags=["task.optimization", "topic.memory"]),
            "## 说明\n\ntag beta body.\n",
        )
        build_index(root)
        return root

    def test_tags_v3_index_schema_and_tag_validation(self):
        with tempfile.TemporaryDirectory() as td:
            root = self._tagged_root(Path(td))
            con = sqlite3.connect(f"file:{index_path(root)}?mode=ro", uri=True)
            try:
                cols = {row[1] for row in con.execute("PRAGMA table_info(cards)")}
                self.assertIn("tags_json", cols)
                self.assertEqual(
                    con.execute("SELECT value FROM metadata WHERE key='index_format_version'").fetchone()[0],
                    "4",
                )
                tags = {row[0] for row in con.execute("SELECT tag FROM card_tags WHERE card_id='inference/sglang/guides/tag-alpha'")}
                self.assertEqual(tags, {"task.lookup", "topic.attention"})
                search_text = con.execute("SELECT search_text FROM cards WHERE id='inference/sglang/guides/tag-alpha'").fetchone()[0]
                self.assertIn("topic.attention", search_text)
            finally:
                con.close()
            with QueryBatch(root) as batch:
                repo = batch.repo
                norm = normalize_filters({"tags": ["topic.attention"], "status": "stable"}, repo)
                self.assertEqual(norm["tags"], ["topic.attention"])
                only = batch.search(norm, limit=10)
                self.assertEqual([h["id"] for h in only["hits"]], ["inference/sglang/guides/tag-alpha"])
                both = batch.search({"query": "tag", "tags": ["task.lookup", "topic.attention"], "status": "stable"}, limit=10)
                self.assertEqual([h["id"] for h in both["hits"]], ["inference/sglang/guides/tag-alpha"])
                with self.assertRaises(KnowledgeError) as ctx:
                    normalize_filters({"tags": ["unknown.tag"], "status": "stable"}, repo)
                self.assertEqual(ctx.exception.code, "arg.unknown_tag")
                self.assertEqual(ctx.exception.exit_code, 2)

            buf, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
                rc = KQ.main(["--knowledge-root", str(root), "search", "--tag", "topic.memory", "--platform", "c500", "--json"])
            self.assertEqual(rc, 0, err.getvalue())
            payload = json.loads(buf.getvalue())
            self.assertEqual([h["id"] for h in payload["data"]["hits"]], ["inference/sglang/guides/tag-beta"])
            self.assertEqual(payload["filters"]["tags"], ["topic.memory"])
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                rc_bad = KQ.main(["--knowledge-root", str(root), "search", "--tag", "unknown.tag", "--platform", "c500", "--json"])
            self.assertEqual(rc_bad, 2)
            buf, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
                rc_disc = KQ.main(["--knowledge-root", str(root), "discover", "--tag", "topic.attention", "--json"])
            self.assertEqual(rc_disc, 0, err.getvalue())
            self.assertEqual(json.loads(buf.getvalue())["data"]["cards"], 1)
            # Unified search forwards tags to offline batch.
            with tempfile.TemporaryDirectory() as home_td:
                uni = unified_search(
                    root, query="tag", tags=["topic.memory"], platform="c500",
                    include_online=False, knowledge_home=Path(home_td) / "missing",
                )
                self.assertEqual([h["id"] for h in uni["offline"]], ["inference/sglang/guides/tag-beta"])

    def test_evaluate_scope_states_match_conflict_unknown_all_dims(self):
        gov = {"values": {"branches": {"v0522": ["release/v0.5.22", "0522"]}}}
        source = {
            "platforms": ["c500"], "framework": "sglang",
            "branch": "release/v0.5.22", "sdk": "3.10.2.6", "commit": "dab234654b0630d30c7041d0239154188b20c35c",
        }
        matched = scope_mod.evaluate_scope_states(
            source,
            {"platform": "c500", "framework": "sglang", "branch": "v0522", "sdk": "3.10.2.6", "commit": "dab23465"},
            gov=gov,
        )
        self.assertEqual(matched["state"], "match")
        self.assertEqual(matched["exact_hits"], 5)
        conflict = scope_mod.evaluate_scope_states(
            source,
            {"platform": "c550", "framework": "sglang", "branch": "cr1"},
            gov=gov,
        )
        self.assertEqual(conflict["state"], "conflict")
        self.assertEqual(conflict["dimensions"]["platform"]["state"], "conflict")
        self.assertEqual(conflict["dimensions"]["branch"]["state"], "conflict")
        unknown = scope_mod.evaluate_scope_states({"platforms": "unknown"}, {"platform": "c500"}, gov=gov)
        self.assertEqual(unknown["state"], "unknown")
        self.assertIn("platform", unknown["missing"])
        wildcard = scope_mod.evaluate_scope_states({"platforms": "any", "framework": "any"}, {"platform": "c500", "framework": "vllm"}, gov=gov)
        self.assertEqual(wildcard["state"], "match")
        branch_any = scope_mod.evaluate_scope_states({"branch": "any"}, {"branch": "v0522"}, gov=gov)
        self.assertEqual(branch_any["state"], "unknown")
        matched_ok, label, difference, missing, exact_hits = scope_mod.query_scope_match(
            {"platforms": ["c500"], "framework": "sglang"},
            {"platform": "c500", "framework": "sglang"},
        )
        self.assertTrue(matched_ok)
        self.assertEqual(label, "exact")
        self.assertEqual((difference, missing, exact_hits), ({}, [], 2))
        cross_ok, cross_label, cross_diff, _, _ = scope_mod.query_scope_match(
            {"platforms": ["c550"], "framework": "sglang"}, {"platform": "c500", "framework": "sglang"}
        )
        self.assertFalse(cross_ok)
        self.assertEqual(cross_label, "cross_scope")
        self.assertEqual(cross_diff["platform"]["source"], "c550")
        approx_ok, approx_label, _, _, _ = scope_mod.query_scope_match(
            {"platforms": ["c550"], "framework": "sglang"},
            {"platform": "c500", "framework": "sglang"},
            allow_approximate=True,
        )
        self.assertTrue(approx_ok)
        self.assertEqual(approx_label, "cross_scope")
        generic_ok, generic_label, _, _, _ = scope_mod.query_scope_match(
            {"platforms": ["c500"], "framework": "unknown"}, {"platform": "c500", "framework": "sglang"}
        )
        self.assertFalse(generic_ok)
        self.assertEqual(generic_label, "generic")

    def test_scope_commit_filter_uses_unified_three_state(self):
        with tempfile.TemporaryDirectory() as td:
            root = H.synthetic_repo(Path(td) / "repo")
            claims_yes = [{
                "id": "c1", "kind": "code", "section": "说明",
                "scope": {"platforms": ["c500"], "commit": "dab234654b0630d30c7041d0239154188b20c35c"},
                "evidence": ["env"],
            }]
            claims_unknown = [{
                "id": "c2", "kind": "code", "section": "说明",
                "scope": {"platforms": ["c500"], "commit": "unknown"},
                "evidence": ["env"],
            }]
            H.write_card(root, "knowledge/inference/sglang/guides/commit-yes.md",
                _stable_card("Commit Yes", "commit scoped card", aliases=["commit-yes"], claims=claims_yes),
                "## 说明\n\ncommit yes body.\n")
            H.write_card(root, "knowledge/inference/sglang/guides/commit-unknown.md",
                _stable_card("Commit Unknown", "commit scoped card", aliases=["commit-unknown"], claims=claims_unknown),
                "## 说明\n\ncommit unknown body.\n")
            build_index(root)
            with QueryBatch(root) as batch:
                hits = batch.search({"query": "commit scoped", "status": "stable", "platform": "c500", "commit": "dab23465"}, limit=10)["hits"]
                ids = {h["id"] for h in hits}
                self.assertIn("inference/sglang/guides/commit-yes", ids)
                self.assertNotIn("inference/sglang/guides/commit-unknown", ids)

    def test_routes_pairwise_conflict_validation(self):
        with tempfile.TemporaryDirectory() as td:
            root = H.synthetic_repo(Path(td) / "repo")
            repo = load_repo(root)
            with self.assertRaises(KnowledgeError) as ctx:
                normalize_filters({"query": "x", "domain": "inference", "technology": "maca"}, repo)
            self.assertEqual(ctx.exception.code, "arg.illegal_route_filter")
            self.assertEqual(ctx.exception.exit_code, 2)
            with self.assertRaises(KnowledgeError) as ctx2:
                normalize_filters({"query": "x", "technology": "vllm", "profile": "apis"}, repo)
            self.assertEqual(ctx2.exception.code, "arg.illegal_route_filter")
            with self.assertRaises(KnowledgeError) as ctx3:
                normalize_filters({"query": "x", "domain": "inference", "technology": "vllm", "profile": "capabilities"}, repo)
            self.assertEqual(ctx3.exception.code, "arg.illegal_route_filter")
            ok = normalize_filters({"query": "x", "domain": "kernel", "technology": "mctlass"}, repo)
            self.assertEqual((ok["domain"], ok["technology"]), ("kernel", "mctlass"))
            ok2 = normalize_filters({"query": "x", "technology": "vllm", "profile": "guides"}, repo)
            self.assertEqual((ok2["technology"], ok2["profile"]), ("vllm", "guides"))

    def test_offline_exclusions_wired_into_offline_search_and_unified(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            root = H.synthetic_repo(base / "repo")
            H.write_card(root, "knowledge/inference/sglang/guides/exc-alpha.md",
                _stable_card("Exclusion Alpha", "exclusionmark alpha stable card", aliases=["exc-alpha"]),
                "## 说明\n\nexclusionmark stable fact.\n")
            H.write_card(root, "knowledge/inference/sglang/guides/exc-beta.md",
                _stable_card("Exclusion Beta", "exclusionmark beta stable card", aliases=["exc-beta"]),
                "## 说明\n\nexclusionmark beta.\n")
            build_index(root)
            home = base / "home"
            with QueryBatch(root) as batch:
                alpha = batch._rows_by_id["inference/sglang/guides/exc-alpha"]
                sha = alpha["sha256"]
            con = connect_online_db(home)
            try:
                con.execute(
                    """INSERT INTO offline_exclusions
                    (exclusion_id, card_id, card_sha256, scope_json, rationale, audit_id, status, actor, trigger_event_ids, created_at)
                    VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    ("exc-test-1", "inference/sglang/guides/exc-alpha", sha,
                     json.dumps({"platform": "c550"}), "confirmed wrong", "aud-test", "active", "human:tester", "[]",
                     "2026-12-24T00:00:00Z"),
                )
                con.commit()
            finally:
                con.close()
            # Scope-mismatched exclusion does not hide the card.
            other_platform = cmd_search(root, {"query": "exclusionmark", "platform": "c500"}, knowledge_home=home)
            self.assertEqual(other_platform["excluded_offline"], [])
            self.assertIn("inference/sglang/guides/exc-alpha", {h["id"] for h in other_platform["hits"]})
            con = connect_online_db(home)
            try:
                con.execute(
                    "UPDATE offline_exclusions SET scope_json=? WHERE exclusion_id=?",
                    (json.dumps({"platform": "c500"}), "exc-test-1"),
                )
                con.commit()
            finally:
                con.close()

            excluded = cmd_search(root, {"query": "exclusionmark", "platform": "c500"}, knowledge_home=home)
            self.assertEqual([h["id"] for h in excluded["hits"]], ["inference/sglang/guides/exc-beta"])
            self.assertEqual(len(excluded["excluded_offline"]), 1)
            self.assertEqual(excluded["excluded_offline"][0]["card_id"], "inference/sglang/guides/exc-alpha")
            self.assertTrue(any("offline_excluded" in w for w in excluded["warnings"]))
            included = cmd_search(root, {"query": "exclusionmark", "platform": "c500"}, knowledge_home=home, apply_exclusions=False)
            self.assertEqual(included["excluded_offline"], [])
            self.assertIn("inference/sglang/guides/exc-alpha", {h["id"] for h in included["hits"]})

            missing_home = base / "missing-home"
            no_db = cmd_search(root, {"query": "exclusionmark", "platform": "c500"}, knowledge_home=missing_home)
            self.assertIn("inference/sglang/guides/exc-alpha", {h["id"] for h in no_db["hits"]})
            self.assertFalse(missing_home.exists())

            proc = H.run_cli_json("knowledge_query.py", root, [
                "search", "exclusionmark", "--platform", "c500", "--knowledge-home", str(home), "--json",
            ])
            rc, payload, out, err = proc
            self.assertEqual(rc, 0, err)
            self.assertEqual([h["id"] for h in payload["data"]["hits"]], ["inference/sglang/guides/exc-beta"])
            self.assertEqual(len(payload["data"]["excluded_offline"]), 1)
            proc_inc = H.run_cli_json("knowledge_query.py", root, [
                "search", "exclusionmark", "--platform", "c500", "--knowledge-home", str(home), "--include-excluded", "--json",
            ])
            rc_inc, payload_inc, _, err_inc = proc_inc
            self.assertEqual(rc_inc, 0, err_inc)
            self.assertIn("inference/sglang/guides/exc-alpha", {h["id"] for h in payload_inc["data"]["hits"]})
            self.assertEqual(payload_inc["data"]["excluded_offline"], [])

            uni = unified_search(
                root, query="exclusionmark", platform="c500",
                include_online=False, knowledge_home=home, apply_exclusions=True,
            )
            self.assertEqual([h["id"] for h in uni["offline"]], ["inference/sglang/guides/exc-beta"])
            self.assertEqual(len(uni["excluded_offline"]), 1)
            self.assertTrue(any("offline_excluded" in w for w in uni["warnings"]))
            uni_all = unified_search(
                root, query="exclusionmark", platform="c500",
                include_online=False, knowledge_home=home, apply_exclusions=False,
            )
            self.assertIn("inference/sglang/guides/exc-alpha", {h["id"] for h in uni_all["offline"]})
            self.assertEqual(uni_all["excluded_offline"], [])


class RetrievalEvalMetricsTests(unittest.TestCase):
    def test_case_retrieval_metrics_math(self):
        mod = _load_eval_module()
        metrics = mod.case_retrieval_metrics(["a", "x", "b", "y"], {"a", "b"})
        self.assertEqual(metrics["k_star"], 4)
        self.assertEqual(metrics["relevant_hits"], 2)
        self.assertAlmostEqual(metrics["precision_at_k_star"], 0.5, places=4)
        self.assertAlmostEqual(metrics["noise_at_k_star"], 0.5, places=4)
        expected_dcg = 1.0 / math.log2(2) - 1.0 / math.log2(3) + 1.0 / math.log2(4) - 1.0 / math.log2(5)
        self.assertAlmostEqual(metrics["neg_dcg"], round(expected_dcg, 4), places=4)
        expected_dcg5 = expected_dcg
        self.assertAlmostEqual(metrics["neg_dcg_at_5"], round(expected_dcg5, 4), places=4)
        perfect = mod.case_retrieval_metrics(["a", "b"], {"a", "b"})
        self.assertEqual(perfect["precision_at_k_star"], 1.0)
        self.assertEqual(perfect["noise_at_k_star"], 0.0)
        empty = mod.case_retrieval_metrics([], {"a"})
        self.assertEqual(empty["precision_at_k_star"], 0.0)
        self.assertEqual(empty["neg_dcg"], 0.0)

    def test_eval_report_emits_new_summary_and_case_metrics(self):
        from metax_knowledge.index import build_index as build

        with tempfile.TemporaryDirectory() as td:
            root = H.synthetic_repo(Path(td) / "repo")
            rel = "knowledge/inference/sglang/guides/eval-metric/stable.md"
            cid = "inference/sglang/guides/eval-metric/stable"
            H.write_card(root, rel, _stable_card(
                "Eval Metric Fixture", "eval metric fixture card", aliases=["eval-metric-alias"],
            ), "## 说明\n\neval metric body.\n")
            build(root)
            mod = _load_eval_module()
            cases = {
                "cases": [
                    {
                        "id": "positive", "category": "fixture", "language": "en",
                        "question": "Exact alias positive", "query": "eval-metric-alias",
                        "filters": {"framework": "sglang", "branch": "v0522"},
                        "expected_ids": [cid],
                    },
                    {
                        "id": "negative", "category": "hard_negative", "language": "zh",
                        "question": "Empty query fixture", "query": "完全不存在的内容xyz",
                        "filters": {"platform": "c500"}, "expect_empty": True,
                    },
                ],
                "required_languages": ["en", "zh"],
                "required_stable_ids": [cid],
            }
            report = mod.run_cases(root, cases)
            summary = report["summary"]
            self.assertTrue(report["release_ok"], report["release_gate"])
            self.assertEqual(summary["hard_negative_cases"], 1)
            self.assertEqual(summary["hard_negative_rejection_rate"], 1.0)
            self.assertEqual(summary["precision_at_k_star"], 1.0)
            self.assertEqual(summary["noise_at_k_star"], 0.0)
            self.assertIn("neg_dcg", summary)
            self.assertIn("neg_dcg_at_5", summary)
            pos = next(r for r in report["cases"] if r["id"] == "positive")
            self.assertEqual(pos["precision_at_k_star"], 1.0)
            self.assertEqual(pos["noise_at_k_star"], 0.0)
            neg = next(r for r in report["cases"] if r["id"] == "negative")
            self.assertTrue(neg["hard_negative_rejected"])

    def test_stable_cases_include_hard_negatives_and_operator_contracts(self):
        data = yaml.safe_load((ROOT / "evals/stable_cases.yaml").read_text(encoding="utf-8"))
        by_id = {case["id"]: case for case in data["cases"]}
        hard_negatives = [case for case in data["cases"] if case.get("expect_empty")]
        self.assertGreaterEqual(len(hard_negatives), 6)
        for cid in (
            "hard_neg_ascend_950_ub",
            "hard_neg_triton_ascend_limits",
            "hard_neg_hyperloom_orchestrator",
            "hard_neg_quantum_flux_capacitor",
            "hard_neg_mctlass_unknown_api",
            "hard_neg_braised_pork_recipe",
        ):
            self.assertIn(cid, by_id)
            self.assertTrue(by_id[cid]["expect_empty"])
        contract_cases = [
            ("stable_contract_grouped_gemm_contiguous_int8", "grouped-gemm", "grouping", "contiguous"),
            ("stable_contract_masked_grouped_gemm", "masked-grouped-gemm", "grouping", "masked"),
            ("stable_contract_scaled_gemm_tnt", "scaled-gemm-w8a8", "layout", "TNT"),
            ("stable_contract_layernorm_fused_add", "layernorm-fused-add", "fused_add", "true"),
            ("stable_contract_gemm_bf16", "gemm", "dtype", "bf16"),
        ]
        stable_visible = _visible_stable_ids(ROOT)
        for cid, operator, key, value in contract_cases:
            self.assertIn(cid, by_id)
            case = by_id[cid]
            self.assertEqual(case["filters"]["operator"], operator)
            self.assertEqual(str(case["filters"]["contract"][key]).lower(), value.lower())
            self.assertTrue(case.get("expected_ids"))
            for expected in case["expected_ids"]:
                self.assertIn(expected, stable_visible, (cid, expected))


def _visible_stable_ids(root: Path) -> set[str]:
    repo = load_repo(root)
    return {
        card["id"] for card in repo.cards
        if card["fm"].get("status") == "stable" and card.get("workflow_stage") == "stable"
    }


if __name__ == "__main__":
    unittest.main()
