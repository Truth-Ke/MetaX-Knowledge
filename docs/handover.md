# 维护指南

- 知识正文在 `knowledge/`。先查[导航](navigation.md)，更正或新增知识按[贡献流程](../CONTRIBUTING.md)操作。
- 厂商归属与新芯片接入见[多厂商解耦架构](multi_vendor_architecture.md)与 [`governance/registries/vendors.yaml`](../governance/registries/vendors.yaml)；全库硬件强相关卡为 `vendor: metax / vendor_specific`，跨芯片通用卡为 `vendor: shared / hardware_agnostic`。
- 来源版本、定位和观测保留在 `sources/`。版本变更时按[版本扫描](../recipes/version-scan.md)找出受影响的卡片，逐条复核。
- 范围门禁与独立核验：运行 `python3 scripts/knowledge_scope_gate.py --json` 校验领域边界；运行 `python3 scripts/knowledge_verify.py --card <id> --evidence <path...> [--run-cmd <cmd>] --json` 执行交叉核验或上机/消融门禁。
- 检索质量看 `evals/stable_cases.yaml`。运行 `python3 evals/run_retrieval.py --json` 对照候选、命中、引用和反例（含 `Recall@5`、`MRR`、`Precision@k*`、`Neg-DCG` 与硬负样本拒答率）。缺少索引时先运行 `python3 scripts/knowledge_index.py build`。
- 本地检查与合并见[发布与回退](release.md)。使用方式见[安装](installation.md)与[兼容接口](compatibility.md)。
