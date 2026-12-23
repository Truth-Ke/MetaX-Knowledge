"""Native Chinese retrieval scoring tests (general fragments, noise, scopes, model declarations)."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import helpers as H  # noqa: E402
from metax_knowledge.loader import KnowledgeError  # noqa: E402
import metax_knowledge.query as Q  # noqa: E402

RUNTIME_APIS = "runtime/maca/apis/"
MODEL_GUIDES = {
    "inference/models/guides/qwen3-5-vllm-metax": (
        "qwen-static-declaration",
        "Qwen3.5 vLLM-MetaX 部署 GDN MTP",
        [
            "qwen-sg-radix",
            "qwen-sg-override",
        ],
        ["qwen-combo-fields", "qwen-deploy-example", "qwen-gdn-architecture",
         "qwen-mtp-quant-patch", "qwen-fa-kv-rules", "qwen-sglang-radix", "qwen-status-gaps"],
    ),
    "inference/models/guides/glm-5-3-flash-vllm-metax": (
        "glm-static-declaration",
        "GLM-5.3-Flash Glm5Next vLLM-MetaX K-pool DSA 门控",
        [
            "glm-spec-cache",
            "glm-sg-dsa-dtype",
            "glm-sg-dsa-resolve",
            "glm-sg-kv-check",
            "glm-sg-radix",
        ],
        ["glm-combo-fields", "glm-weights-quant", "glm-kpool-cache",
         "glm-execution-contracts", "glm-sglang-overrides", "glm-sglang-radix",
         "glm-sglang-env", "glm-failures-gaps"],
    ),
    "inference/models/guides/kimi-k3-vllm-metax-sglang": (
        "kimi-static-declaration",
        "Kimi K3 vLLM-MetaX SGLang patch INT8 KV radix 边界",
        [
            "kimi-sg-model-header",
            "kimi-sg-model-classes",
            "kimi-sg-model-wrapper",
            "kimi-sg-config",
            "kimi-sg-kv-check",
            "kimi-sg-override",
            "kimi-sg-k31-override",
        ],
        ["kimi-model-combo", "kimi-vllm-metax-patches", "kimi-int8-kv-rules",
         "kimi-dcp-dspark", "kimi-radix-env", "kimi-failures-gaps"],
    ),
}


class ChineseSearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Ranking needs the full live catalog: read the current index read-only
        # through one batch session instead of copying the whole repository.
        cls.root = H.ROOT
        cls._batch = Q.QueryBatch(cls.root)
        cls._repo = cls._batch.repo
        compat_path = (
            cls.root / ".agents/skills/knowledge-query/scripts/knowledge_query.py"
        )
        spec = importlib.util.spec_from_file_location("compat_knowledge_query", compat_path)
        cls._compat = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls._compat)
        # Cache the repository state probe once per root instead of spawning git
        # for every compatibility search call.
        compat = cls._compat.compat
        cls._orig_repository_state = compat.repository_state
        states = {}

        def cached_repository_state(root):
            key = str(Path(root).resolve())
            if key not in states:
                states[key] = cls._orig_repository_state(root)
            return states[key]

        compat.repository_state = cached_repository_state
        cls._compat_meta, cls._compat_cards = compat.load_index_cards(cls.root)

    @classmethod
    def tearDownClass(cls):
        cls._compat.compat.repository_state = cls._orig_repository_state
        cls._batch.__exit__(None, None, None)

    def search(self, query: str, *, limit: int = 5, **filters):
        raw = {"query": query, "status": "stable", **filters}
        norm = Q.normalize_filters(raw, self._repo)
        return self._batch.search(norm, limit=limit)

    def ids(self, query: str, *, limit: int = 5, **filters) -> list[str]:
        return [h["id"] for h in self.search(query, limit=limit, **filters)["hits"]]

    def compat_search(self, query: str, *, limit: int = 5, platform: str = "c500") -> dict:
        parser = self._compat.build_parser()
        args = parser.parse_args([
            "search", "--query", query, "--status", "stable",
            "--match", "text", "--platform", platform,
            "-k", str(limit), "--json",
        ])
        args.platform = [value.lower() for value in args.platform]
        return self._compat.search_payload(
            self.root, self._compat_cards, self._compat_meta, args
        )

    def compat_ids(self, query: str, *, limit: int = 5, platform: str = "c500") -> list[str]:
        return [h["path"] for h in self.compat_search(query, limit=limit, platform=platform)["results"]]

    def test_natural_chinese_runtime_question_recall(self):
        cases = [
            ("查询设备数量和属性的 API 是什么", RUNTIME_APIS + "device-management", "device-attribute-query"),
            ("设备显存分配和释放的 API 是什么", RUNTIME_APIS + "memory-management", "malloc-free-contract"),
            ("stream 创建、同步和销毁的 API 是什么", RUNTIME_APIS + "stream", "stream-create-destroy-contract"),
            ("event 记录和等待的 API 是什么", RUNTIME_APIS + "event", "event-record-and-stream-wait"),
            ("CUDA Runtime API 到 MACA 的对应关系", "kernel/shared/interoperability/cuda-to-maca", "cuda-to-maca-runtime-symbol-map"),
            ("kernel 启动 API 和参数怎么传", RUNTIME_APIS + "launch", "mcLaunchKernel-contract"),
            ("查询 device attribute 的接口是什么", RUNTIME_APIS + "device-management", "device-attribute-query"),
            ("运行时异常回调接口怎么注册", RUNTIME_APIS + "stream-callback", "stream-callback-contract"),
        ]
        for query, expected_id, claim_id in cases:
            with self.subTest(query=query):
                hits = self.search(query, platform="c500")["hits"]
                ids = [h["id"] for h in hits]
                self.assertIn(expected_id, ids)
                hit = next(h for h in hits if h["id"] == expected_id)
                self.assertIn(claim_id, hit["matched_claims"])

    def test_short_chinese_terms(self):
        self.assertEqual(self.ids("回调", platform="c500")[0], RUNTIME_APIS + "stream-callback")
        self.assertEqual(self.ids("卡死", platform="c500")[0], "kernel/shared/runbooks/hang-and-runtime-log-diagnosis")
        self.assertIn(RUNTIME_APIS + "memory-management", self.ids("显存", platform="c500"))

    def test_unrelated_counterexample_has_no_hits(self):
        d = self.search("红烧肉烹饪菜谱", platform="c500")
        self.assertEqual(d["total"], 0)
        self.assertEqual(d["hits"], [])

    def test_generic_question_words_and_single_char_noise(self):
        self.assertEqual(self.search("是什么", platform="c500")["total"], 0)
        self.assertEqual(self.search("的", platform="c500")["total"], 0)
        # A single CJK char added to an exact symbol must not displace the exact hit.
        self.assertEqual(self.ids("mcGetDeviceCount 设", platform="c500")[0], RUNTIME_APIS + "device-management")
        self.assertEqual(self.ids("mcStreamAddCallback 的", platform="c500")[0], RUNTIME_APIS + "stream-callback")

    def test_long_chinese_needs_covering_fragment_evidence(self):
        for query in ("我要准备一个周末旅行计划", "如何", "为什么", "怎么办"):
            with self.subTest(query=query):
                d = self.search(query, platform="c500")
                self.assertEqual(d["total"], 0)
                self.assertEqual(d["hits"], [])
        # A generic ASCII token must not turn unmatched mixed-language content into noise.
        mixed = self.search("Python 递归深度超限怎么解决", platform="c500", limit=1000)
        self.assertEqual(mixed["total"], 0)
        self.assertEqual(mixed["hits"], [])
        self.assertEqual(
            self.compat_search("Python 递归深度超限怎么解决", platform="c500", limit=1000)["count"],
            0,
        )

    def test_dual_entry_generic_noise_unknown_api_and_cross_stack(self):
        cases = (
            "Python 递归深度超限怎么解决",
            "mctlass::gemm_unified_v9 API 的用法",
            "quantum flux capacitor operator",
            "AscendC DataCopyPad 怎么用",
            "Triton-Ascend 的编译限制有哪些",
            "HCCL AllReduce 的配置方法",
            "TORCH_NPU_ALLOC_CONF 怎么设置",
            "在 C500 上运行 CANN aclnn 算子",
            "Ascend 950 的 UB 容量是多少",
        )
        for query in cases:
            with self.subTest(query=query):
                self.assertEqual(self.search(query, platform="c500")["total"], 0)
                self.assertEqual(
                    self.compat_search(query, platform="c500")["count"],
                    0,
                )

    def test_dual_entry_precision_fault_migration_short_and_mixed(self):
        entries = (("native", self.ids), ("compat", self.compat_ids))
        for label, entry_ids in entries:
            with self.subTest(entry=label):
                bf16 = entry_ids("BF16 精度不一致怎么定位", platform="c500")
                self.assertIn("inference/shared/guides/fp8-bf16-conversion-deepseek", bf16)
                self.assertIn("inference/shared/guides/precision-regression-msprobe-triage", bf16)
                self.assertNotEqual(bf16[0], "kernel/shared/guides/host-side-operator-checklist")
                self.assertEqual(
                    entry_ids("kernel hang 或同步死锁怎么排查", platform="c500")[0],
                    "kernel/shared/runbooks/hang-and-runtime-log-diagnosis",
                )
                self.assertEqual(
                    entry_ids("显存 OOM 怎么排查和缓解", platform="c500")[0],
                    "inference/shared/guides/serving-runtime-failure-triage",
                )
                self.assertEqual(
                    entry_ids("CUDA kernel 迁移到 MACA 有哪些注意事项", platform="c500")[0],
                    "kernel/shared/interoperability/cuda-to-maca",
                )
                self.assertEqual(
                    entry_ids("SGLang SamplingParams", platform="c500")[0],
                    "inference/sglang/concepts/sampling-params/params-normalization",
                )
                self.assertEqual(
                    entry_ids("C550 带宽", platform="c550")[0],
                    "metax/hardware/guides/c550",
                )
                self.assertEqual(entry_ids("RoPE", platform="c500")[0], "kernel/shared/operators/rope")
                self.assertEqual(
                    entry_ids("mx-smi", platform="c500")[0],
                    "metax/hardware/guides/mx-smi-command-reference",
                )
                self.assertEqual(
                    entry_ids("BF16", platform="c500")[0],
                    "inference/shared/guides/fp8-bf16-conversion-deepseek",
                )
                self.assertEqual(entry_ids("mcTriton", platform="c500")[0], "kernel/shared/guides/mctriton")

    def test_dual_entry_gemm_hardware_combo_phrase(self):
        query = (
            "MACA 执行模型 AP PEU VPG wave 资源归属 C500 GEMM stage shared "
            "驻留 64KiB C600-U xcore1500 xcore1600 设备名门控 AP 报告"
        )
        expected = "metax/hardware/guides/c500-gemm-hardware-envelope"
        for label, entry_ids in (("native", self.ids), ("compat", self.compat_ids)):
            with self.subTest(entry=label):
                ids = entry_ids(query, platform="c500")
                self.assertEqual(len(ids), 5)
                self.assertEqual(ids[0], "metax/hardware/guides/maca-execution-model")
                self.assertIn(expected, ids)

    def test_valid_chinese_with_question_framing_remains_effective(self):
        precision = self.search("精度问题怎么办", platform="c500")
        self.assertEqual(precision["hits"][0]["id"], "inference/shared/guides/precision-regression-msprobe-triage")
        self.assertLess(precision["total"], self.search("精度", platform="c500")["total"])
        self.assertEqual(self.ids("卡死", platform="c500")[0], "kernel/shared/runbooks/hang-and-runtime-log-diagnosis")
        runtime = self.search("运行时流回调接口怎么注册", platform="c500")
        self.assertEqual(runtime["hits"][0]["id"], RUNTIME_APIS + "stream-callback")
        self.assertIn("stream-callback-contract", runtime["hits"][0]["matched_claims"])
        async_boundary = self.search("流回调如何感知异步错误", platform="c500")
        self.assertEqual(async_boundary["hits"][0]["id"], RUNTIME_APIS + "stream-callback")
        self.assertIn("stream-callback-contract", async_boundary["hits"][0]["matched_claims"])
        self.assertIn("error-state-and-async-propagation", async_boundary["hits"][0]["matched_claims"])
        host_boundary = self.search("流回调与主机函数有什么区别", platform="c500")
        self.assertEqual(host_boundary["hits"][0]["id"], RUNTIME_APIS + "stream-callback")
        self.assertIn("host-function-contrast", host_boundary["hits"][0]["matched_claims"])
        for label, entry_ids in (("native", self.ids), ("compat", self.compat_ids)):
            with self.subTest(entry=label):
                self.assertEqual(entry_ids("运行时流回调接口怎么注册", platform="c500")[0], RUNTIME_APIS + "stream-callback")
                self.assertEqual(entry_ids("流回调如何感知异步错误", platform="c500")[0], RUNTIME_APIS + "stream-callback")
        self.assertEqual(self.ids("怎么查显存", platform="c500")[0], "inference/shared/concepts/weight-memory/gpu-memory-planning")
        self.assertEqual(self.ids("如何查询设备数量", platform="c500")[0], RUNTIME_APIS + "device-management")

    def test_fragment_evidence_and_question_guard_units(self):
        def bundle(*, title="", body="", aliases=()):
            return {
                "fm": {
                    "title": title,
                    "description": "",
                    "aliases": list(aliases),
                    "constraints": [],
                    "public_api": [],
                },
                "claims": [],
                "contracts": [],
                "variants": [],
                "card": {"id": "test/card", "body": body, "search_text": body},
            }

        # Pure question words must not take the early alias/title return.
        self.assertEqual(Q._text_score(bundle(title="如何", body="如何", aliases=["如何"]), "如何")[0], 0.0)
        self.assertEqual(Q._text_score(bundle(title="为什么", body="为什么", aliases=["为什么"]), "为什么")[0], 0.0)
        # Sparse long-token fragments are insufficient; meaningful matches on both sides of a stopword are enough.
        self.assertEqual(Q._text_score(bundle(body="计划 准备"), "我要准备一个周末旅行计划")[0], 0.0)
        self.assertGreater(Q._text_score(bundle(body="显存 排查"), "显存怎么排查")[0], 0.0)
        # Exact aliases remain exact.
        self.assertEqual(Q._text_score(bundle(aliases=["SGLang SamplingParams"]), "SGLang SamplingParams")[:2], (100.0, "alias"))
        self.assertEqual(Q._text_score(bundle(aliases=["显存规划"]), "显存规划")[:2], (100.0, "alias"))

    def test_exact_id_alias_and_sdk_platform_preserved(self):
        self.assertEqual(self.ids("device-management", platform="c500")[0], RUNTIME_APIS + "device-management")
        self.assertEqual(self.ids("mcGetDeviceCount", platform="c500")[0], RUNTIME_APIS + "device-management")
        self.assertEqual(self.ids("device attribute 单属性查询", platform="c500")[0], RUNTIME_APIS + "device-management")

        hit = self.search("mcGetDeviceCount", platform="c500", sdk="3.10.1.11")["hits"][0]
        self.assertEqual(hit["id"], RUNTIME_APIS + "device-management")
        self.assertIn("device-attribute-query", hit["matched_claims"])

        old_sdk = self.ids("mcGetDeviceCount", platform="c500", sdk="3.8.2.6")
        self.assertNotIn(RUNTIME_APIS + "device-management", old_sdk)
        other_platform = self.ids("mcGetDeviceCount", platform="c550")
        self.assertNotIn(RUNTIME_APIS + "device-management", other_platform)

        with self.assertRaises(KnowledgeError) as ctx:
            Q.normalize_filters(
                {"query": "mcGetDeviceCount", "platform": "c500", "sdk": "3.9.0"},
                self._repo,
            )
        self.assertEqual(ctx.exception.code, "arg.unknown_sdk")

    def test_model_static_declaration_platform_c500_matcher_exact_claim_only(self):
        for card_id, (decl_id, query, decl_evidence, other_claims) in MODEL_GUIDES.items():
            with self.subTest(card=card_id):
                hits = self.search(query, platform="c500")["hits"]
                hit = next((h for h in hits if h["id"] == card_id), None)
                self.assertIsNotNone(hit, (card_id, [h["id"] for h in hits]))
                self.assertEqual(hit["matched_claims"], [decl_id])
                for other in other_claims:
                    self.assertNotIn(other, hit["matched_claims"])
                self.assertEqual(set(hit["evidence_keys"]), set(decl_evidence))

                fm = yaml.safe_load((self.root / "knowledge" / (card_id + ".md")).read_text(encoding="utf-8").split("---", 2)[1])
                all_claims = [c["id"] for c in fm.get("claims") or []]
                self.assertIn(decl_id, all_claims)
                self.assertEqual(set(hit["matched_claims"]), {decl_id})
                self.assertTrue(set(all_claims) - {decl_id} <= set(other_claims))
                self.assertFalse((set(all_claims) - {decl_id}) & set(hit["matched_claims"]))


if __name__ == "__main__":
    unittest.main()
