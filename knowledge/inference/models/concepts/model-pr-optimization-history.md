---
type: Concept
title: 模型 PR 优化历史知识库（sglang/vllm 通用核心）：证据边界与使用方式
description: 说明固定源仓中 model-pr-optimization-history 文档库的定位与证据边界：PR 审计记录而非实测报告、PR 标题百分比未在本仓复现、vllm_metax 覆盖偏薄；使用时应按模型 slug 读取对应框架历史并只提取实现文件/符号/热路径主题与验证风险，不把历史状态当当前上游或 MetaX 已测支持。
tags:
- task.lookup
- task.optimization
- topic.model_architecture
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-24'
sources:
- key: local-manifest
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: manifest.tsv
  role: evidence
- key: mp-readme
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/README.md#L1-L40
  role: primary
- key: mp-skill
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/SKILL.md#L1-L84
  role: primary
- key: mp-vllm-metax-readme
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/README.md#L1-L39
  role: reference
- key: mp-deepseek-v4-head
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L1-L94
  role: example
- key: mp-perf-directions
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/model-pr-performance-directions.md#L1-L47
  role: reference
aliases:
- model-pr-optimization-history
- 模型 PR 优化历史知识库
- PR 历史库结构与查询
- model-pr-history structural overview
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: evidence-boundary-usage
  kind: doc
  section: 证据边界与使用方式
  scope:
    platforms: any
  evidence:
  - local-manifest
  - mp-readme
  - mp-skill
  - mp-vllm-metax-readme
  - mp-deepseek-v4-head
  - mp-perf-directions
  locator: SKILL.md#L35-L84; vllm_metax/README.md#L36-L39; model-pr-performance-directions.md#L1-L47; vllm/deepseek-v4/README.zh.md#L1-L94
  note: 这些历史文档是 PR 审计记录而非实测报告：sglang/vllm 文档头声明 2026-05-19 按上游快照与 PR files API 复核，vllm_metax 文档生成时间 2026-05-31 且大量条目只有标题/文件/测试命中证据，不含运行时测量或复现命令；上游 PR 标题内出现的百分比（如 0.5%、6% speedup）只是上游标题声明，本地未复现。vllm_metax 覆盖偏薄，不能外推为独立算子/内核 patch 或性能收益。使用时应先按模型识别 slug、SGLang 补丁先读 sglang 历史、vLLM 作为对照时读 vllm 历史，只提取实现文件/符号、热路径 PR、融合/量化/并行/缓存/采样器/loader 主题与验证风险；不得把历史状态当作当前上游或 MetaX 平台的已测支持。
---
## 证据边界与使用方式

固定源仓 `metax_agent4kernel_all-master` 下 `vllm_opt_skill/skills/model-pr-optimization-history/` 是一套按服务框架分区的 PR 历史文档库，不是运行时实测报告。

- **doc 级证据**：历史文档是 PR 审计资料；sglang/vllm 文档头声明 2026-05-19 按上游快照与 PR files API 复核，vllm_metax 文档生成时间为 2026-05-31 且以本地 v0.17.0 邻近历史为基线。文档不含运行时测量、复现命令或硬件观测；PR 标题中的百分比只是上游标题声明，本地未复现。
- **vllm_metax 覆盖偏薄**：许多 vllm_metax 条目只有标题、文件名或测试覆盖证据（如 glm45 仅记录 `tests/models/multimodal/processing/test_glm4_1v.py` 在 #216 被修改），不能外推为独立算子/内核 patch 或性能收益。
- **使用顺序**：先按模型 id/路径推断 slug，SGLang 补丁先读 `sglang/<slug>`，vLLM 作为对照或迁移来源时读 `vllm/<slug>`；只提取实现文件与符号、热路径 PR、融合/量化/并行/缓存/采样器/loader 主题、开放 PR 与验证风险。
- **不是实时镜像**：不得把文档中的历史状态当作当前上游或 MetaX 平台的已测支持；涉及 MetaX 具体版本组合应另查固定版本材料与实机证据。
- **何时跳转其他卡**：需要把历史 PR 线索落到源码入口与模型 override 判读时，跳转 [vLLM-MetaX 参数覆盖与源码判读速查](../../vllm/guides/model-support-and-overrides.md)；需要固定版本的 Qwen3.5、GLM-5.3-Flash 或 Kimi-K3 源码接口与适用条件时，分别跳转 [Qwen3.5 指南](../guides/qwen3-5-vllm-metax.md)、[GLM-5.3-Flash 指南](../guides/glm-5-3-flash-vllm-metax.md)、[Kimi-K3 指南](../guides/kimi-k3-vllm-metax-sglang.md)。

## 相关卡

- [DeepSeek 系模型上游优化历史](../optimizations/deepseek-family-history.md)
- [GLM 系模型上游优化历史](../optimizations/glm-family-history.md)
- [Kimi 系模型上游优化历史](../optimizations/kimi-family-history.md)
- [Qwen 系模型上游优化历史](../optimizations/qwen-family-history.md)
- [长尾与多模态模型族上游优化历史](../optimizations/minimax-step35-multimodal-history.md)
- [vLLM-MetaX 参数覆盖与源码判读速查](../../vllm/guides/model-support-and-overrides.md)
- [Qwen3.5 在 vLLM-MetaX 上的部署组合与约束](../guides/qwen3-5-vllm-metax.md)
