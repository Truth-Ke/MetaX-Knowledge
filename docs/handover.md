# 维护指南

- 知识正文在 `knowledge/`。先查[导航](navigation.md)，更正或新增知识按[贡献流程](../CONTRIBUTING.md)操作。
- 来源版本、定位和观测保留在 `sources/`。版本变更时按[版本扫描](../recipes/version-scan.md)找出受影响的卡片，逐条复核。
- 检索质量看 `evals/stable_cases.yaml`。运行 `python3 evals/run_retrieval.py --json` 对照候选、命中、引用和反例。缺少索引时先运行 `python3 scripts/knowledge_index.py build`。
- 本地检查与合并见[发布与回退](release.md)。使用方式见[安装](installation.md)与[兼容接口](compatibility.md)。
