"""Tests for independent card verification, verify.* tagging, and search ranking quality."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from metax_knowledge import promotion, scope_gate, textmatch, verify  # noqa: E402


class VerificationWorkflowTests(unittest.TestCase):
    def test_card_verification_level_precedence(self) -> None:
        self.assertEqual(
            verify.card_verification_level(
                {"tags": ["verify.unverified"], "verification": {"level": "hardware_tested"}}
            ),
            "hardware_tested",
        )
        self.assertEqual(
            verify.card_verification_level({"tags": ["task.validation", "verify.unverified"]}),
            "unverified",
        )
        self.assertEqual(
            verify.card_verification_level({"tags": ["verify.cross_checked"]}),
            "cross_checked",
        )
        self.assertEqual(
            verify.card_verification_level({"tags": ["verify.hardware_tested"]}),
            "hardware_tested",
        )
        # Legacy fallback without explicit verify.* tag or verification block.
        self.assertEqual(
            verify.card_verification_level(
                {
                    "status": "stable",
                    "sources": [{"key": "obs1", "observation": "obs-demo"}],
                    "claims": [{"id": "c1", "kind": "experiment"}],
                }
            ),
            "hardware_tested",
        )
        self.assertEqual(
            verify.card_verification_level({"status": "draft", "claims": []}),
            "unverified",
        )

    def test_infer_verification_mode_routes_by_knowledge_kind(self) -> None:
        self.assertEqual(
            verify.infer_verification_mode(
                {"type": "Guide", "title": "C500 硬件架构说明", "claims": [{"kind": "doc"}]},
                "knowledge/metax/hardware/guides/c500.md",
            ),
            "cross_check",
        )
        self.assertEqual(
            verify.infer_verification_mode(
                {"type": "Guide", "title": "C500 性能剖析方法学", "tags": ["task.optimization", "topic.performance"]},
                "knowledge/metax/hardware/guides/c500-measured-observations-and-methodology.md",
            ),
            "cross_check",
        )
        self.assertEqual(
            verify.infer_verification_mode(
                {"type": "Guide", "title": "C500 vLLM 调优配方", "tags": ["task.optimization", "topic.performance"]},
                "knowledge/inference/vllm/guides/c500-serving-tuning-recipes.md",
            ),
            "ablation",
        )
        self.assertEqual(
            verify.infer_verification_mode(
                {"type": "Optimization", "title": "C500 算子融合", "tags": ["task.optimization"]},
                "knowledge/kernel/shared/optimizations/c500-whole-model-kernel-fusion.md",
            ),
            "ablation",
        )
        self.assertEqual(
            verify.infer_verification_mode(
                {"type": "Guide", "title": "C500 实机观测", "claims": [{"kind": "experiment"}]},
                "knowledge/metax/maca/guides/observations/demo.md",
            ),
            "hardware_test",
        )

    def test_deterministic_verdict_gate_blocks_rubber_stamping(self) -> None:
        base_verdict = {
            "claim_verdicts": [{"claim_id": "c1", "verdict": "supported", "reason": "matched"}],
            "scope_audit": {"tight": True, "overclaimed_dimensions": [], "note": "ok"},
            "hardware_ablation_check": {
                "required": True,
                "present": False,
                "has_same_round_baseline": False,
                "has_correctness_gate": False,
                "has_ablation_or_noise_check": False,
                "missing": ["on-device run"],
            },
            "overall_verdict": "hardware_tested",
            "summary": "looks good",
        }
        # Missing hardware proof in ablation/hardware_test mode must downgrade to needs_hardware_test.
        gated_hw = verify._enforce_verdict_gate(base_verdict, mode="ablation", cmd_rc=None)
        self.assertEqual(gated_hw["overall_verdict"], "needs_hardware_test")

        # Present hardware + correctness without same-round baseline still fails ablation mode.
        no_baseline = json.loads(json.dumps(base_verdict))
        no_baseline["hardware_ablation_check"]["present"] = True
        no_baseline["hardware_ablation_check"]["has_correctness_gate"] = True
        gated_ab = verify._enforce_verdict_gate(no_baseline, mode="ablation", cmd_rc=0)
        self.assertEqual(gated_ab["overall_verdict"], "needs_hardware_test")

        # Full hardware + correctness + same-round baseline passes ablation mode when missing is empty.
        full_hw = json.loads(json.dumps(no_baseline))
        full_hw["hardware_ablation_check"]["has_same_round_baseline"] = True
        full_hw["hardware_ablation_check"]["missing"] = []
        gated_pass = verify._enforce_verdict_gate(full_hw, mode="ablation", cmd_rc=0, has_exec_artifact=True)
        self.assertEqual(gated_pass["overall_verdict"], "hardware_tested")

        # Markdown-only prose dossier (no --run-cmd and no raw log/json artifact) cannot pass ablation mode.
        gated_md_only = verify._enforce_verdict_gate(full_hw, mode="ablation", cmd_rc=None, has_exec_artifact=False)
        self.assertEqual(gated_md_only["overall_verdict"], "needs_hardware_test")

        # Non-empty hardware_ablation_check.missing also downgrades to needs_hardware_test.
        with_missing = json.loads(json.dumps(full_hw))
        with_missing["hardware_ablation_check"]["missing"] = ["raw-log reproduction"]
        gated_missing = verify._enforce_verdict_gate(with_missing, mode="ablation", cmd_rc=None, has_exec_artifact=True)
        self.assertEqual(gated_missing["overall_verdict"], "needs_hardware_test")

        # Non-zero --run-cmd always rejects.
        gated_fail_cmd = verify._enforce_verdict_gate(full_hw, mode="hardware_test", cmd_rc=1)
        self.assertEqual(gated_fail_cmd["overall_verdict"], "rejected")

        # Contradicted claim rejects even in cross_check mode.
        contradicted = json.loads(json.dumps(base_verdict))
        contradicted["claim_verdicts"][0]["verdict"] = "contradicted"
        gated_contra = verify._enforce_verdict_gate(contradicted, mode="cross_check", cmd_rc=None)
        self.assertEqual(gated_contra["overall_verdict"], "rejected")

        # Overclaimed scope downgrades to unverified.
        overclaimed = json.loads(json.dumps(base_verdict))
        overclaimed["scope_audit"]["tight"] = False
        overclaimed["scope_audit"]["overclaimed_dimensions"] = ["platforms"]
        gated_scope = verify._enforce_verdict_gate(overclaimed, mode="cross_check", cmd_rc=None)
        self.assertEqual(gated_scope["overall_verdict"], "unverified")

    def test_execution_artifact_filter_and_path_sanitization(self) -> None:
        # Plain config YAML is not execution evidence; observation YAML and raw logs are.
        self.assertFalse(verify._has_execution_artifact([{"name": "config.yaml", "is_observation_yaml": False}], None))
        self.assertTrue(verify._has_execution_artifact([{"name": "obs-demo.yaml", "is_observation_yaml": True}], None))
        self.assertTrue(verify._has_execution_artifact([{"name": "raw-output.txt"}], None))
        self.assertTrue(verify._has_execution_artifact([{"name": "notes.md"}], 0))
        sample = "ran " + "/" + "home/alice/tmp/run.sh and " + "/" + "mnt2/models/demo"
        redacted = verify._sanitize_host_paths(sample)
        self.assertNotIn("/" + "home/", redacted)
        self.assertNotIn("/" + "mnt2/", redacted)
        self.assertIn("<redacted-local-path>", redacted)

    def test_promotion_tags_auto_mark_unverified(self) -> None:
        for kind in ("optimization", "pitfall", "unknown_kind"):
            tags = promotion._promotion_tags(kind)
            self.assertIn("verify.unverified", tags)

    def test_ingest_create_dry_run_auto_tags_unverified(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            body = Path(tmp) / "body.md"
            body.write_text("# Demo Draft\n\nBody text.\n", encoding="utf-8")
            cmd = [
                sys.executable,
                str(ROOT / ".agents/skills/knowledge-ingest/scripts/knowledge_ingest.py"),
                "create",
                "--path", "knowledge/metax/maca/guides/demo-unverified-draft.md",
                "--title", "Demo Unverified Draft",
                "--description", "Check auto verify.unverified tag",
                "--tag", "task.validation",
                "--platform", "c500",
                "--body-file", str(body),
                "--dry-run",
            ]
            proc = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=True)
            self.assertIn("verify.unverified", proc.stdout)

    def test_apply_verification_preserves_status_and_updates_tags(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            card = Path(tmp) / "demo-card.md"
            card.write_text(
                "---\n"
                "type: Guide\n"
                "title: Demo Card\n"
                "description: Demo\n"
                "tags:\n"
                "- task.validation\n"
                "- verify.unverified\n"
                "status: draft\n"
                "created_at: '2026-12-24'\n"
                "updated_at: '2026-12-24'\n"
                "platforms:\n"
                "- c500\n"
                "---\n\n# Demo Card\n\nBody.\n",
                encoding="utf-8",
            )
            applied = verify._apply_verification_to_card(
                card,
                verdict={
                    "overall_verdict": "cross_checked",
                    "scope_audit": {"tight": True},
                    "summary": "All claims supported by external dossier.",
                },
                mode="cross_check",
                agent="claude",
                dossier_label="external-doc.md",
                dossier_sha256="a" * 64,
            )
            self.assertEqual(applied["tag"], "verify.cross_checked")
            updated_text = card.read_text(encoding="utf-8")
            self.assertIn("status: draft", updated_text)
            self.assertIn("verify.cross_checked", updated_text)
            self.assertNotIn("verify.unverified", updated_text)
            self.assertIn("evidence_dossier: external-doc.md", updated_text)

    def test_query_surfaces_unverified_warning_and_level(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts/knowledge_query.py"),
                "search",
                "GLM-5.3-Flash FP8 调优",
                "--platform",
                "c500",
                "--json",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=True,
        )
        data = json.loads(proc.stdout)["data"]
        hits = data["hits"]
        self.assertTrue(hits)
        target = next((h for h in hits if h["id"] == "inference/vllm/guides/c500-serving-tuning-recipes"), None)
        self.assertIsNotNone(target)
        self.assertEqual(target["verification_level"], "unverified")
        self.assertTrue(target["unverified"])
        self.assertIn("inference/vllm/guides/c500-serving-tuning-recipes", data["unverified_hit_ids"])
        self.assertTrue(any("unverified" in w.lower() for w in data["warnings"]))

        # Compat CLI must surface the same verification_level/unverified contract.
        cproc = subprocess.run(
            [
                sys.executable,
                str(ROOT / ".agents/skills/knowledge-query/scripts/knowledge_query.py"),
                "search",
                "--query",
                "GLM-5.3-Flash FP8 调优",
                "--platform",
                "c500",
                "--json",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=True,
        )
        cdata = json.loads(cproc.stdout)
        ctarget = next((h for h in cdata["results"] if h["path"] == "inference/vllm/guides/c500-serving-tuning-recipes"), None)
        self.assertIsNotNone(ctarget)
        self.assertEqual(ctarget["verification_level"], "unverified")
        self.assertTrue(ctarget["unverified"])
        self.assertIn("inference/vllm/guides/c500-serving-tuning-recipes", cdata["unverified_hit_ids"])
        self.assertTrue(any("unverified" in w.lower() for w in cdata["warnings"]))


class SearchRankingQualityTests(unittest.TestCase):
    def test_bm25_tf_saturation_prefers_dense_match_while_alias_dominates(self) -> None:
        corpus = [
            "rmsnorm kernel optimization",
            "rmsnorm " * 8 + " fused reduction",
        ] + [f"unrelated hardware guide {i}" for i in range(25)]
        plan = textmatch.QueryPlan("RMSNorm", corpus)
        sparse = {"title": "guide", "description": "", "body": "mentions rmsnorm once", "tags": "", "alias": "", "alias_exact": "", "symbol": "", "constraints": "", "id": "a"}
        dense = {"title": "guide", "description": "", "body": "rmsnorm kernel rmsnorm fusion rmsnorm block rmsnorm warp rmsnorm", "tags": "", "alias": "", "alias_exact": "", "symbol": "", "constraints": "", "id": "b"}
        aliased = {"title": "memory api", "description": "", "body": "unrelated text", "tags": "", "alias": "rmsnorm", "alias_exact": "rmsnorm", "symbol": "", "constraints": "", "id": "c"}
        title_plus_dense = {"title": "rmsnorm guide", "description": "", "body": dense["body"], "tags": "", "alias": "", "alias_exact": "", "symbol": "", "constraints": "", "id": "d"}

        s_sparse, _ = textmatch.score_fields(plan, sparse)
        s_dense, _ = textmatch.score_fields(plan, dense)
        s_alias, _ = textmatch.score_fields(plan, aliased)
        s_title_dense, _ = textmatch.score_fields(plan, title_plus_dense)

        self.assertGreater(s_dense, s_sparse)
        self.assertGreater(s_alias, s_title_dense)

    def test_prune_ranked_scores_cuts_noise_tail_and_preserves_exact_anchor(self) -> None:
        # Exact symbol hit (90.0) followed by strong lexical hit (18.0), second hit (12.0), and weak tail (2.0).
        items = [
            {"id": "exact", "score": 90.0, "exact": True},
            {"id": "lex1", "score": 18.0, "exact": False},
            {"id": "lex2", "score": 12.0, "exact": False},
            {"id": "lex3", "score": 10.0, "exact": False},
            {"id": "noise1", "score": 2.0, "exact": False},
            {"id": "noise2", "score": 1.5, "exact": False},
        ]
        pruned = textmatch.prune_ranked_scores(
            items,
            lambda x: x["score"],
            exact_fn=lambda x: x["exact"],
            single_unit=False,
        )
        ids = [x["id"] for x in pruned]
        self.assertEqual(ids, ["exact", "lex1", "lex2", "lex3"])

    def test_prune_ranked_scores_cuts_sharp_score_cliff(self) -> None:
        items = [
            {"id": "a", "score": 20.0},
            {"id": "b", "score": 18.0},
            {"id": "c", "score": 16.0},
            {"id": "d", "score": 15.0},
            {"id": "cliff", "score": 6.5},  # 6.5/15=0.433 < 0.52 and 6.5/20=0.325 < 0.50
            {"id": "tail", "score": 6.0},
        ]
        pruned = textmatch.prune_ranked_scores(items, lambda x: x["score"], single_unit=False)
        self.assertEqual([x["id"] for x in pruned], ["a", "b", "c", "d"])

    def test_clean_body_and_progressive_tail_pruning(self) -> None:
        cleaned = textmatch._clean_body_for_match(
            "See [RoPE](../../../operators/rmsnorm.md) and sources/evidence/c500-rmsnorm-20261218/repro.py."
        )
        self.assertIn("RoPE", cleaned)
        self.assertNotIn("rmsnorm", cleaned)
        # Progressive floor keeps ranks #1-#5 at >=0.28*top, but prunes rank #6 below 0.48*top.
        items = [
            {"id": "r1", "score": 20.0},
            {"id": "r2", "score": 18.0},
            {"id": "r3", "score": 16.0},
            {"id": "r4", "score": 14.0},
            {"id": "r5", "score": 10.0},  # 0.50*top -> kept
            {"id": "r6", "score": 8.0},   # 0.40*top < 0.48*top -> pruned at rank #6
            {"id": "r7", "score": 7.5},
        ]
        pruned = textmatch.prune_ranked_scores(items, lambda x: x["score"], single_unit=False)
        self.assertEqual([x["id"] for x in pruned], ["r1", "r2", "r3", "r4", "r5"])


class DomainScopeGateTests(unittest.TestCase):
    def test_accepts_chip_operator_and_inference_framework_cards(self) -> None:
        in_scope_cases = (
            (
                {"title": "C500 Wave64 归约与共享内存约束", "description": "MetaX C500 MACA-C kernel 流水"},
                "C500 AP/PEU/VPG 与 64-bit ballot mask 及 double-buffering 流水线。",
                "knowledge/kernel/shared/optimizations/demo-wave64.md",
            ),
            (
                {"title": "LMDeploy 与 vLLM KV Cache 量化配置", "description": "推理框架 FP8 KV Cache 调度"},
                "SGLang/vLLM/LMDeploy 推理服务批处理、MTP 投机解码与显存预算。",
                "knowledge/inference/vllm/guides/demo-serving.md",
            ),
            (
                {"title": "mcTriton 算子融合技巧", "description": "MACA 算子编程语言优化"},
                "使用 mcTriton 与 mctlass 融合 RMSNorm + RoPE 算子减少 HBM 读写。",
                "knowledge/kernel/shared/guides/demo-mctriton.md",
            ),
        )
        for fm, body, rel in in_scope_cases:
            res = scope_gate.evaluate_card_scope(fm, body, rel)
            self.assertTrue(res["ok"], f"expected in-scope pass for {rel}: {res['violations']}")

    def test_rejects_hyperloom_tuner_harness_ai4s_and_non_metax_dossiers(self) -> None:
        out_of_scope_cases = (
            (
                "agent_orchestrator.hyperloom",
                {"title": "Hyperloom 调优编排", "description": "vLLM 调优 coordinator.py 与 kept_inert"},
                "Hyperloom coordinator.py:664 和 intent_router.py:445 控制 vLLM 调优。",
                "knowledge/inference/shared/guides/demo-hyperloom.md",
            ),
            (
                "agent_orchestrator.tuner_harness",
                {"title": "AKH 轮次账本", "description": "C500 算子 sealed JSON 与 op_plan.json"},
                "measured_pass ≠ promoted，输出 round_summary.json 与 op_plan.json。",
                "knowledge/kernel/shared/guides/demo-akh.md",
            ),
            (
                "generic_harness.llm_report_or_ci",
                {"title": "LLM 剖析报告模板", "description": "C500 profiling 报告格式"},
                "## 9. LLM Follow-up Diagnosis\n必须写入 REPORT_<tag>.md 并跑 report_check.py。",
                "knowledge/kernel/shared/guides/demo-report.md",
            ),
            (
                "unrelated_domain.ai4s_or_cpu_generic",
                {"title": "C500 AI4S 分子动力学", "description": "alame anisotropic_subcell 算子"},
                "C500 上的 alame subcell_reconstruction 与 CPU 整数和精确性门槛。",
                "knowledge/kernel/shared/optimizations/demo-ai4s.md",
            ),
            (
                "unrelated_domain.non_metax_vendor_dossier",
                {"title": "跨芯片经验：DCU BW1000 / H200 / MLU590", "description": "H200 与 昇腾 910B2 调优汇总"},
                "H200 FlashMLA 与 MLU590 NRAM 调优经验。",
                "knowledge/inference/shared/guides/demo-foreign.md",
            ),
            (
                "domain.missing_technical_anchor",
                {"title": "团队代码评审清单", "description": "通用 PR 评审规范"},
                "每个 PR 需要两位同事审批并通过拼写检查。",
                "knowledge/inference/shared/guides/demo-pm.md",
            ),
        )
        for expected_rule, fm, body, rel in out_of_scope_cases:
            res = scope_gate.evaluate_card_scope(fm, body, rel)
            self.assertFalse(res["ok"], f"expected rejection for {expected_rule}")
            rules = [v["rule"] for v in res["violations"]]
            self.assertIn(expected_rule, rules)

    def test_ingest_create_blocks_hyperloom_draft(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            body = Path(tmp) / "body.md"
            body.write_text("# Hyperloom\n\nHyperloom coordinator.py controls vLLM tuning.\n", encoding="utf-8")
            cmd = [
                sys.executable,
                str(ROOT / ".agents/skills/knowledge-ingest/scripts/knowledge_ingest.py"),
                "create",
                "--path", "knowledge/inference/shared/guides/bad-hyperloom.md",
                "--title", "Hyperloom Guide",
                "--description", "Hyperloom coordinator.py for vLLM",
                "--tag", "task.optimization",
                "--platform", "c500",
                "--body-file", str(body),
                "--dry-run",
            ]
            proc = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("scope_gate.agent_orchestrator.hyperloom", proc.stderr)

    def test_catches_frontmatter_steps_bypass_and_report_workflow_tokens(self) -> None:
        # Putting Hyperloom inside runbook steps[] must still be caught.
        steps_bypass = scope_gate.evaluate_card_scope(
            {"title": "C500 调试", "description": "C500 排障", "steps": ["调用 Hyperloom coordinator.py"]},
            "C500 kernel 排障步骤。",
            "knowledge/kernel/shared/runbooks/demo.md",
        )
        self.assertFalse(steps_bypass["ok"])
        self.assertIn("agent_orchestrator.hyperloom", [v["rule"] for v in steps_bypass["violations"]])

        # Report workflow tokens (TR-REP-004, finalize-run --diagnosis-file, Next Concrete Edit) must be caught.
        rep_bypass = scope_gate.evaluate_card_scope(
            {"title": "C500 剖析", "description": "C500 trace"},
            "运行 finalize-run --diagnosis-file 修复 TR-REP-004 并填写 Next Concrete Edit。",
            "knowledge/kernel/shared/guides/demo-rep.md",
        )
        self.assertFalse(rep_bypass["ok"])
        self.assertIn("generic_harness.llm_report_or_ci", [v["rule"] for v in rep_bypass["violations"]])

        # Missing card_ref in scan_repo_scope must raise instead of returning ok=True.
        with self.assertRaises(Exception):
            scope_gate.scan_repo_scope(ROOT, card_ref="does/not/exist")


if __name__ == "__main__":
    unittest.main()
