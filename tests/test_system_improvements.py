"""Regression tests for status=all, draft hints, alias cardinality, and scope wrapper."""

from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402
from metax_knowledge import lint as lint_mod  # noqa: E402
from metax_knowledge import query as query_mod  # noqa: E402
from metax_knowledge import scope_gate, textmatch  # noqa: E402
from metax_knowledge.index import build_index  # noqa: E402
from metax_knowledge.lint import lint_repo  # noqa: E402
from metax_knowledge.online import _merge_draft_hints, unified_search  # noqa: E402
from metax_knowledge.query import QueryBatch, cmd_discover, cmd_matrix, cmd_search  # noqa: E402
import knowledge_query as KQ  # noqa: E402

COMPAT_QUERY = H.ROOT / ".agents/skills/knowledge-query/scripts/knowledge_query.py"


def _stable(title, description, *, aliases=(), body=None, **extra):
    fm = H.base_card(
        title=title,
        description=description,
        aliases=list(aliases),
        status="stable",
        **extra,
    )
    return fm


class StatusAllAndDraftHintTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = H.synthetic_repo(Path(self.td.name) / "repo")
        base = "inference/sglang/guides/status-harmony"
        shared = {
            "title": "Status Harmony Topic",
            "description": "allstatus-topic shared relevance fixture",
            "aliases": ["allstatus-topic"],
        }
        self.stable_id = f"{base}/stable"
        self.draft_id = f"{base}/draft"
        self.deprecated_id = f"{base}/deprecated"
        H.make_stable(
            self.root, f"knowledge/{base}/stable.md",
            _stable(**shared), "## 说明\n\nallstatus-topic stable body.\n",
        )
        H.write_card(
            self.root, f"knowledge/{base}/draft.md",
            H.base_card(status="draft", **shared),
            "## 说明\n\nallstatus-topic draft body.\n",
        )
        H.make_deprecated(
            self.root, f"knowledge/{base}/deprecated.md",
            _stable(**shared), "## 说明\n\nallstatus-topic deprecated body.\n",
        )
        build_index(self.root)

    def tearDown(self):
        self.td.cleanup()

    def q(self, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            rc = KQ.main(["--knowledge-root", str(self.root)] + list(args) + ["--json"])
        return rc, json.loads(buf.getvalue())

    def test_status_all_includes_stable_and_draft_but_not_deprecated(self):
        rc, payload = self.q("search", "allstatus-topic", "--status", "all", "--json")
        self.assertEqual(rc, 0, payload)
        hits = payload["data"]["hits"]
        ids = [h["id"] for h in hits]
        self.assertIn(self.stable_id, ids)
        self.assertIn(self.draft_id, ids)
        self.assertNotIn(self.deprecated_id, ids)
        # Equal relevance: stable outranks draft after the 0.85x draft multiplier.
        self.assertLess(ids.index(self.stable_id), ids.index(self.draft_id))
        by_id = {h["id"]: h for h in hits}
        self.assertEqual(by_id[self.stable_id]["status"], "stable")
        self.assertEqual(by_id[self.draft_id]["status"], "draft")
        for hit in hits:
            self.assertIn("verification_level", hit)
            self.assertIn("unverified", hit)
        self.assertEqual(payload["data"]["status_view"], "all")

        rc, payload = self.q("discover", "--status", "all", "--json")
        self.assertEqual(rc, 0, payload)
        self.assertEqual(payload["data"]["cards"], 2)
        self.assertEqual(payload["data"]["statuses"], {"draft": 1, "stable": 1})

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            rc = KQ.main([
                "--knowledge-root", str(self.root), "read", self.draft_id,
                "--status", "all", "--json",
            ])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(buf.getvalue())["data"]["status"], "draft")

    def test_invalid_status_still_exits_two(self):
        rc, payload = self.q("search", "allstatus-topic", "--status", "bogus", "--json")
        self.assertEqual(rc, 2)
        self.assertEqual(payload["error"]["code"], "arg.unknown_status")

    def test_default_stable_never_leaks_draft_and_hints_when_only_draft_matches(self):
        rc, payload = self.q("search", "allstatus-topic", "--json")
        self.assertEqual(rc, 0, payload)
        # Strong stable match: no draft leaks and no hints emitted.
        self.assertEqual([h["id"] for h in payload["data"]["hits"]], [self.stable_id])
        self.assertEqual(payload["data"]["draft_hints"], [])
        self.assertFalse(any("matching draft cards exist" in w for w in payload["data"]["warnings"]))

        # Draft-only token: stable hits stay empty, hints point at the draft card.
        base = "inference/sglang/guides/draft-only"
        draft_id = f"{base}/draft"
        H.write_card(
            self.root, f"knowledge/{base}/draft.md",
            H.base_card(
                status="draft",
                title="Draft Only Hint",
                description="drafthint-token unique draft fixture",
                aliases=["drafthint-token"],
            ),
            "## 说明\n\ndrafthint-token body.\n",
        )
        build_index(self.root)
        rc, payload = self.q("search", "drafthint-token", "--json")
        self.assertEqual(rc, 0, payload)
        self.assertEqual(payload["data"]["hits"], [])
        hints = payload["data"]["draft_hints"]
        self.assertEqual(len(hints), 1)
        self.assertEqual(set(hints[0]), {"id", "title", "score", "local_only"})
        self.assertEqual(hints[0]["id"], draft_id)
        self.assertTrue(any("matching draft cards exist" in w for w in payload["data"]["warnings"]))

    def test_draft_hints_capped_at_three_and_weak_stable_top_triggers(self):
        base = "inference/sglang/guides/draft-many"
        for i in range(4):
            H.write_card(
                self.root, f"knowledge/{base}/draft-{i}.md",
                H.base_card(
                    status="draft",
                    title=f"Common Draft Token {i}",
                    description="commondraft-token draft fixture",
                    aliases=["commondraft-token"],
                ),
                "## 说明\n\ncommondraft-token body.\n",
            )
        build_index(self.root)
        result = cmd_search(self.root, {"query": "commondraft-token", "status": "stable", "platform": "c500"})
        self.assertEqual(result["hits"], [])
        self.assertEqual(len(result["draft_hints"]), 3)
        self.assertTrue(all(h["score"] >= 0.20 for h in result["draft_hints"]))
        self.assertTrue(any("matching draft cards exist" in w for w in result["warnings"]))

        # Weak stable top (<0.25) plus a strong draft match still emits a hint.
        base2 = "inference/sglang/guides/weak-stable"
        H.make_stable(
            self.root, f"knowledge/{base2}/stable.md",
            _stable(
                "Weak Stable Card",
                "weaktoken appears quietly in description",
                aliases=["weak-stable"],
            ),
            "## 说明\n\nweaktoken appears in a long body paragraph. " + ("filler " * 80) + "\n",
        )
        H.write_card(
            self.root, f"knowledge/{base2}/draft.md",
            H.base_card(
                status="draft",
                title="Strong Draft Card",
                description="weaktoken draft fixture",
                aliases=["weaktoken"],
            ),
            "## 说明\n\nweaktoken draft body.\n",
        )
        build_index(self.root)
        with QueryBatch(self.root) as batch:
            weak = batch.search({"query": "weaktoken", "status": "stable", "platform": "c500"}, limit=5)
        self.assertTrue(weak["hits"])
        self.assertLess(weak["hits"][0]["score"], 0.25)
        self.assertEqual([h["id"] for h in weak["draft_hints"]], [f"{base2}/draft"])
        self.assertTrue(any("matching draft cards exist" in w for w in weak["warnings"]))


class GenericAliasCardinalityTests(unittest.TestCase):
    def test_exact_alias_boost_only_for_specific_aliases(self):
        fields = {"alias_exact": "shared-alias", "symbol": "", "title": "", "tags": ""}
        self.assertIsNone(
            textmatch.exact_match_kind("shared-alias", fields, alias_df={"shared-alias": 4})
        )
        self.assertEqual(
            textmatch.exact_match_kind("shared-alias", fields, alias_df={"shared-alias": 3}),
            "alias",
        )

    def test_generic_alias_is_demoted_in_search_scores(self):
        with tempfile.TemporaryDirectory() as td:
            root = H.synthetic_repo(Path(td) / "repo")
            base = "inference/sglang/guides/alias-df"
            for i in range(4):
                H.write_card(
                    root, f"knowledge/{base}/generic-{i}.md",
                    _stable(
                        f"Generic Card {i}",
                        f"generic-alias-token fixture {i}",
                        aliases=["generic-alias-token"],
                    ),
                    f"## 说明\n\ngeneric-alias-token body {i}.\n",
                )
            H.write_card(
                root, f"knowledge/{base}/specific.md",
                _stable(
                    "Specific Card",
                    "specific-alias-token fixture",
                    aliases=["specific-alias-token"],
                ),
                "## 说明\n\nspecific-alias-token body.\n",
            )
            build_index(root)
            with QueryBatch(root) as batch:
                generic = batch.search(
                    {"query": "generic-alias-token", "status": "stable", "platform": "c500"},
                    limit=10,
                )["hits"]
                specific = batch.search(
                    {"query": "specific-alias-token", "status": "stable", "platform": "c500"},
                    limit=5,
                )["hits"]
            self.assertEqual(len(generic), 4)
            self.assertTrue(all(h["score"] <= 0.85 for h in generic))
            self.assertEqual(specific[0]["match_level"], "alias")
            self.assertGreater(specific[0]["score"], 0.90)


class ScopeGateWrapperTests(unittest.TestCase):
    def test_check_card_scope_in_and_out_of_scope(self):
        in_fm = {
            "type": "Operator",
            "title": "C500 RMSNorm kernel",
            "description": "MACA RMSNorm operator on MetaX C500",
            "tags": ["task.implementation", "topic.operators"],
            "status": "stable",
            "platforms": ["c500"],
        }
        in_res = scope_gate.check_card_scope(
            "knowledge/kernel/shared/operators/rmsnorm-demo.md", in_fm,
            "## 说明\n\nC500 RMSNorm kernel details.\n",
        )
        self.assertEqual(in_res, {"ok": True, "reasons": []})

        out_fm = {
            "type": "Guide",
            "title": "Hyperloom agent orchestrator",
            "description": "Hyperloom tuner round ledger and coordinator.py",
            "tags": ["task.optimization"],
            "status": "stable",
        }
        out_res = scope_gate.check_card_scope(
            "knowledge/inference/sglang/guides/hyperloom-demo.md", out_fm,
            "## 说明\n\nhyperloom coordinator.py round ledger.\n",
        )
        self.assertFalse(out_res["ok"])
        self.assertTrue(out_res["reasons"])
        self.assertTrue(any("hyperloom" in reason.lower() for reason in out_res["reasons"]))


def _write_draft_hint_fixture(root: Path, *, fillers: int = 20) -> str:
    """Stable filler + draft-only token target + many draft fillers."""
    base = "inference/sglang/guides/hint-plan"
    token = "drafthint-unique-token"
    H.make_stable(
        root, f"knowledge/{base}/stable.md",
        _stable("Stable Hint Filler", "stable hint filler fixture", aliases=["stable-hint-filler"]),
        "## 说明\n\nstable hint filler body.\n",
    )
    H.write_card(
        root, f"knowledge/{base}/target.md",
        H.base_card(
            status="draft",
            title=token,
            description="draft hint target fixture",
            aliases=[token],
        ),
        "## 说明\n\ndrafthint-unique-token body.\n",
    )
    for i in range(fillers):
        H.write_card(
            root, f"knowledge/{base}/filler-{i}.md",
            H.base_card(
                status="draft",
                title=f"Draft Hint Filler {i}",
                description=f"draft hint filler fixture {i}",
                aliases=[f"draft-hint-filler-{i}"],
            ),
            f"## 说明\n\ndraft hint filler body {i}.\n",
        )
    build_index(root)
    return f"{base}/target"


class DraftHintPlanTests(unittest.TestCase):
    """BUG-1: draft_hints must build its QueryPlan over the draft subset."""

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = H.synthetic_repo(Path(self.td.name) / "repo")
        self.target = _write_draft_hint_fixture(self.root)

    def tearDown(self):
        self.td.cleanup()

    def test_native_draft_hints_use_draft_corpus_statistics(self):
        result = cmd_search(
            self.root, {"query": "drafthint-unique-token 量子纠缠", "status": "stable"}
        )
        self.assertEqual(result["hits"], [])
        self.assertEqual([h["id"] for h in result["draft_hints"]], [self.target])

    def test_compat_draft_hints_use_draft_corpus_statistics(self):
        proc = subprocess.run(
            [
                sys.executable, str(COMPAT_QUERY),
                "--knowledge-root", str(self.root),
                "search", "--query", "drafthint-unique-token 量子纠缠",
                "--platform", "c500", "--json",
            ],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["results"], [])
        self.assertEqual([h["id"] for h in payload["draft_hints"]], [self.target])


class CompoundOperatorMatchingTests(unittest.TestCase):
    """BUG-4: --operator is case-insensitive and understands compound operators."""

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = H.synthetic_repo(Path(self.td.name) / "repo")
        rel = "knowledge/kernel/shared/operators/compound-operators.md"
        self.card_id = "kernel/shared/operators/compound-operators"
        H.write_card(
            self.root, rel,
            H.base_card(
                type="Operator",
                title="Compound Operator Contract",
                description="compound operator contract fixture",
                aliases=["compound-operators"],
                contracts=[
                    {"id": "c-csr", "operator": "csr2csc|csr2gebsr", "match": {"dtype": "fp32"}, "pending": []},
                    {"id": "c-rms", "operator": "rmsnorm", "match": {"dtype": "bf16"}, "pending": []},
                    {"id": "c-gemm", "operator": "gemm", "match": {"dtype": "bf16"}, "pending": []},
                    {"id": "c-topk", "operator": "stable_topk_a / stable_topk_b", "match": {"dtype": "bf16"}, "pending": []},
                ],
                claims=[{
                    "id": "c1", "kind": "code", "section": "说明",
                    "scope": {"platforms": ["c500"]}, "evidence": ["env"],
                }],
            ),
            "## 说明\n\ncompound operator contract body.\n",
        )
        build_index(self.root)

    def tearDown(self):
        self.td.cleanup()

    def test_case_insensitive_and_compound_operator_filters(self):
        cases = [
            ("RMSNorm", "c-rms"),
            ("gemm", "c-gemm"),
            ("csr2csc", "c-csr"),
            ("CSR2GEBSR", "c-csr"),
            ("stable_topk_b", "c-topk"),
        ]
        for operator, contract_id in cases:
            with self.subTest(operator=operator):
                result = cmd_search(
                    self.root, {"operator": operator, "status": "draft"}
                )
                ids = [h["id"] for h in result["hits"]]
                self.assertIn(self.card_id, ids)
                hit = next(h for h in result["hits"] if h["id"] == self.card_id)
                self.assertEqual(hit["matched_contracts"], [contract_id])
                self.assertEqual(hit["match_level"], "exact")


class MatrixAndDiscoverScoringParityTests(unittest.TestCase):
    """BUG-5: matrix/discover compute alias_df and match _search_core field lengths."""

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = H.synthetic_repo(Path(self.td.name) / "repo")
        base = "inference/sglang/capabilities/shared-scoring"
        for i in range(4):
            H.write_card(
                self.root, f"knowledge/{base}/cap-{i}.md",
                H.base_card(
                    type="Capability",
                    title=f"Shared Scoring Capability {i}",
                    description=f"shared-scoring-alias capability fixture {i}",
                    aliases=["shared-scoring-alias"],
                    support_status="unknown",
                    public_api=[f"SHARED_SCORING_API_{i}"],
                    constraints=[f"SHARED_SCORING_API_{i}"],
                ),
                f"## 说明\n\nshared-scoring-alias body {i}.\n",
            )
        build_index(self.root)

    def tearDown(self):
        self.td.cleanup()

    def test_matrix_uses_alias_df_and_field_lengths(self):
        created = {}
        seen_alias_df = []
        real_plan = query_mod.QueryPlan
        real_score = query_mod._text_score_detailed

        def recording_plan(*args, **kwargs):
            created.update(kwargs)
            return real_plan(*args, **kwargs)

        def recording_score(*args, **kwargs):
            seen_alias_df.append(kwargs.get("alias_df"))
            return real_score(*args, **kwargs)

        with mock.patch.object(query_mod, "QueryPlan", recording_plan), \
                mock.patch.object(query_mod, "_text_score_detailed", recording_score):
            result = cmd_matrix(
                self.root, {"query": "shared-scoring-alias", "status": "draft"}
            )
        self.assertEqual(result["total"], 4)
        self.assertIn("field_lengths", created)
        self.assertNotIn("field_docs", created)
        self.assertTrue(seen_alias_df)
        self.assertTrue(all(df and df.get("shared-scoring-alias") == 4 for df in seen_alias_df))

    def test_discover_uses_alias_df(self):
        seen_alias_df = []
        real_score = query_mod._text_score_detailed

        def recording_score(*args, **kwargs):
            seen_alias_df.append(kwargs.get("alias_df"))
            return real_score(*args, **kwargs)

        with mock.patch.object(query_mod, "_text_score_detailed", recording_score):
            result = cmd_discover(
                self.root, {"query": "shared-scoring-alias", "status": "draft"}
            )
        self.assertEqual(result["cards"], 4)
        self.assertTrue(seen_alias_df)
        self.assertTrue(all(df and df.get("shared-scoring-alias") == 4 for df in seen_alias_df))


class LintHardeningTests(unittest.TestCase):
    """BUG-3/BUG-6: duplicate card ids, conflict markers, conflicting verify tags."""

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = H.synthetic_repo(Path(self.td.name) / "repo")

    def tearDown(self):
        self.td.cleanup()

    def test_duplicate_card_id_is_reported(self):
        rel1 = "knowledge/inference/sglang/guides/dup-a.md"
        rel2 = "knowledge/inference/sglang/guides/dup-b.md"
        H.write_card(self.root, rel1, H.base_card(), "## 说明\n\ndup a.\n")
        H.write_card(self.root, rel2, H.base_card(), "## 说明\n\ndup b.\n")
        real_route = lint_mod.route_for_rel

        def duplicate_route(rel, gov):
            route = real_route(rel, gov)
            if route is not None and rel in (rel1, rel2):
                return {**route, "id": "inference/sglang/guides/duplicate"}
            return route

        with mock.patch.object(lint_mod, "route_for_rel", duplicate_route):
            errs = lint_repo(self.root)
        dups = [e for e in errs if e["code"] == "card.duplicate_id"]
        self.assertEqual([e["path"] for e in dups], [rel2])

    def test_conflict_markers_in_card_and_source_yaml(self):
        rel_bad = "knowledge/inference/sglang/guides/conflict-body.md"
        H.write_card(
            self.root, rel_bad, H.base_card(),
            "## 说明\n\n<<<<<<< HEAD\nleft\n=======\nright\n>>>>>>> branch\n",
        )
        rel_fenced = "knowledge/inference/sglang/guides/conflict-fenced.md"
        H.write_card(
            self.root, rel_fenced, H.base_card(),
            "## 说明\n\n```text\n<<<<<<< HEAD\n=======\n>>>>>>> branch\n```\n",
        )
        src_rel = "sources/registry/conflict-marker-test.yaml"
        (self.root / src_rel).write_text(
            "schema: reasonix.source-registry.v1\n<<<<<<< HEAD\n=======\n>>>>>>> branch\n",
            encoding="utf-8",
        )
        errs = lint_repo(self.root)
        pairs = {(e["code"], e["path"]) for e in errs}
        self.assertIn(("git.conflict_marker", rel_bad), pairs)
        self.assertNotIn(("git.conflict_marker", rel_fenced), pairs)
        self.assertIn(("git.conflict_marker", src_rel), pairs)

    def test_verify_tag_conflict_only_for_non_deprecated(self):
        rel = "knowledge/inference/sglang/guides/verify-conflict.md"
        H.write_card(
            self.root, rel,
            H.base_card(tags=["sglang", "fixture", "verify.unverified", "verify.hardware_tested"]),
            "## 说明\n\nconflicting verify tags body.\n",
        )
        deprecated_rel = "knowledge/inference/sglang/guides/deprecated-verify-conflict.md"
        H.write_card(
            self.root, deprecated_rel,
            H.base_card(
                status="deprecated",
                tags=["sglang", "fixture", "verify.unverified", "verify.hardware_tested"],
            ),
            "## 说明\n\ndeprecated card body.\n",
        )
        errs = lint_repo(self.root)
        conflicts = [e["path"] for e in errs if e["code"] == "tag.verify_conflict"]
        self.assertEqual(conflicts, [rel])


class HighIdfAnchorPenaltyTests(unittest.TestCase):
    """BUG-2: cards missing every high-IDF env-var anchor are penalized."""

    def test_missing_env_var_anchor_is_penalized(self):
        query = "NCCL_IB_HCA RoCE RDMA"
        texts = (
            ["nccl_ib_hca roce rdma anchor doc"]
            + ["roce doc"]
            + ["rdma doc"]
            + [f"filler doc {i}" for i in range(27)]
        )
        plan = textmatch.QueryPlan(query, texts)
        base = {key: "" for key in textmatch.FIELD_ORDER}
        decoy = dict(
            base,
            title="RoCE RDMA", symbol="roce rdma", alias_exact="roce rdma",
            alias="roce rdma", description="roce rdma", body="roce rdma", id="decoy",
        )
        target = dict(
            base,
            title="node diagnostics", alias="roce rdma",
            body="nccl_ib_hca roce rdma", id="target",
        )
        decoy_score = textmatch.score_fields_detailed(plan, decoy)[0]
        target_score = textmatch.score_fields_detailed(plan, target)[0]
        self.assertGreater(target_score, decoy_score)
        # Without the anchor the decoy's generic terms would outrank the target.
        unpenalized_plan = textmatch.QueryPlan("nccl_ib_hca RoCE RDMA", texts)
        unpenalized_decoy = textmatch.score_fields_detailed(unpenalized_plan, decoy)[0]
        unpenalized_target = textmatch.score_fields_detailed(unpenalized_plan, target)[0]
        self.assertGreater(unpenalized_decoy, unpenalized_target)
        # Penalty is exactly MISSING_ANCHOR_PENALTY when the uppercase anchor is missing.
        self.assertAlmostEqual(
            decoy_score,
            unpenalized_decoy * textmatch.MISSING_ANCHOR_PENALTY,
            places=6,
        )


class UnifiedSearchDraftHintsTests(unittest.TestCase):
    """BUG-7: unified_search exposes deduplicated draft hints."""

    def test_unified_search_exposes_deduped_capped_draft_hints(self):
        with tempfile.TemporaryDirectory() as td:
            root = H.synthetic_repo(Path(td) / "repo")
            base = "inference/sglang/guides/uni-hints"
            H.make_stable(
                root, f"knowledge/{base}/stable.md",
                _stable("Unified Stable Filler", "stable filler fixture", aliases=["unified-stable-filler"]),
                "## 说明\n\nstable filler body.\n",
            )
            for i in range(4):
                H.write_card(
                    root, f"knowledge/{base}/draft-{i}.md",
                    H.base_card(
                        status="draft",
                        title=f"Unified Draft Hint {i}",
                        description="unifieddraft-token draft fixture",
                        aliases=["unifieddraft-token"],
                    ),
                    "## 说明\n\nunifieddraft-token body.\n",
                )
            build_index(root)
            home = Path(td) / "missing-home"
            result = unified_search(
                root, query="unifieddraft-token", include_online=False, knowledge_home=home
            )
            for key in (
                "schema_version", "offline", "online", "counts",
                "unverified_offline_ids", "budget", "fallback_queries",
                "warnings", "excluded_offline", "draft_hints",
            ):
                self.assertIn(key, result)
            self.assertEqual(result["offline"], [])
            hints = result["draft_hints"]
            self.assertEqual(len(hints), 3)
            ids = [h["id"] for h in hints]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertTrue(all(hid.startswith(base + "/draft-") for hid in ids))

    def test_merge_draft_hints_deduplicates_and_caps(self):
        target: list[dict] = []
        _merge_draft_hints(
            target,
            [{"id": "a"}, {"id": "b"}, {"id": "a"}, {"id": "c"}, {"id": "d"}],
        )
        self.assertEqual([h["id"] for h in target], ["a", "b", "c"])


if __name__ == "__main__":
    unittest.main()
