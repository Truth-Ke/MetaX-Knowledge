---
type: Concept
title: 投机运行时（Speculative Runtime）
description: 投机解码的运行期需要 draft KV/内存池、ragged verify 布局、图捕获形状与规划器（如 DSpark confidence/SPS）协同；draft 池占用与配置覆盖都会影响显存与正确性。
tags:
- task.implementation
- task.debugging
- topic.speculative_decoding
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_speculative-runtime
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] speculative-runtime
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### speculative-runtime
- key: sg-draft-kv-doc
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/spec.py#L149-L179
  locator: python/sglang/srt/arg_groups/fields/spec.py:L149-L179
- key: sg-eagle-draft-pool
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/eagle_worker_v2.py#L221-L265
  locator: python/sglang/srt/speculative/eagle_worker_v2.py:L221-L265
- key: sg-ragged-verify
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/ragged_verify.py#L44-L91
  locator: python/sglang/srt/speculative/ragged_verify.py:L44-L91
- key: sg-dspark-planner
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/dspark_components/dspark_planner.py#L44-L119
  locator: python/sglang/srt/speculative/dspark_components/dspark_planner.py:L44-L119
- key: vllm-draft-overrides
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/draft_config_overrides.py#L3-L105
  locator: vllm_metax/patch/bugfix/draft_config_overrides.py:L3-L105
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/speculative-decoding/speculative-runtime.md
  locator: knowledge/generic/mechanisms/speculative-decoding/speculative-runtime.md
aliases:
- mechanism.speculative-decoding.runtime
- Speculative State
- Draft KV
- Speculative Scheduling
- Speculative CUDA Graph
- Draft Placement
- 投机运行时
- Draft KV 与 ragged verify
- Speculative Runtime Integration
- 投机运行时（Speculative Runtime）
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: principle
  kind: doc
  section: 第一性原理与推导
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_speculative-runtime
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_speculative-runtime
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-draft-kv-doc
  - sg-eagle-draft-pool
  - sg-ragged-verify
  - sg-dspark-planner
  locator: python/sglang/srt/arg_groups/fields/spec.py:L149-L179; python/sglang/srt/speculative/eagle_worker_v2.py:L221-L265; python/sglang/srt/speculative/ragged_verify.py:L44-L91
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-draft-overrides
  - pin-audit
  locator: vllm_metax/patch/bugfix/draft_config_overrides.py:L3-L105
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

draft 模型若有 KV cache，其每 token KV 字节 `2 × L_d × H_kv,d × head_dim × bytes`（K/V 两份）；若共享目标模型 token slot 空间，仍会占用各自形状/槽位。ragged verify 让不同请求的候选长度不同，避免统一 pad 到最大长度但在 kernel/图中仍需对齐/填充。

- 推导算例（与 `derive_checks.py` 一致，SGLang 文档示例）：5 层、4 KV head、d=128、bf16(2B) draft 每 token KV `2×5×4×128×2 = 10240 B`；目标示意 64 层、8 KV head 的 per-token KV `2×64×8×128×2=262144 B`；draft 占目标约 `3.91%`。虽然比例小，但 token 槽位/shared slot indexing 仍按请求 token 消耗；长上下文/大 batch 会累积。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 文档说明 `speculative_draft_kv_cache_dtype` 等 draft 池配置，draft pool 共享目标 token slot 空间且示例给出 5 层 DFLASH draft 10240 bytes/token（bf16） （SGLang pin，`python/sglang/srt/arg_groups/fields/spec.py:L149-L179`）。
- **假设 [已核对-源码]**：EAGLE worker v2 自行分配 draft 侧内存池/KV （SGLang pin，`python/sglang/srt/speculative/eagle_worker_v2.py:L221-L265`）；ragged verify 按每请求 verify 长度构造布局并处理图捕获 token padding （SGLang pin，`python/sglang/srt/speculative/ragged_verify.py:L44-L91`）；DSpark planner 使用 confidence head 与 SPS 成本表规划 ragged verify （SGLang pin，`python/sglang/srt/speculative/dspark_components/dspark_planner.py:L44-L119`）。
- **假设 [已核对-源码]**：vLLM-metax 补丁修复 draft config overrides：传播字典式 HF overrides 并保留 DSpark/JoyAI draft identity （vLLM-metax pin，`vllm_metax/patch/bugfix/draft_config_overrides.py:L3-L105`）。
- **反例（draft KV 可忽略）**：多 draft 层/大 batch/长上下文/多候选树时 draft KV 与 verify 中间张量会显著增加显存/带宽；即使每 token 比例小，共享 slot 仍受总 token 数限制。
- **反例（ragged verify 无 padding 成本）**：图捕获需要固定/分桶形状，ragged 长度需 padding 到对齐/graph 形状；padding token 仍占计算/内存（kernel 可 mask，但图/张量分配按形状）。
- **反例（配置覆盖无风险）**：draft 模型 HF 配置/模型类型/路径若被错误覆盖或丢失身份，可能加载错误模型或静默改变行为（补丁专门修复此类问题）。
- **未验证边界**：目标 64 层形状是示意；未测 MetaX 上 draft 池/planner 性能或所有算法的 ragged verify 正确性；不确定所有算法共享/独立池的具体实现。

## 机制与数据流

1. 初始化：按投机算法加载 draft 模型/配置；分配 draft KV/内存池（共享 token slot 或独立池，按算法/实现）；应用 draft config overrides。
2. 规划：确定每请求/每步候选长度（如 DSpark planner 用 confidence head + SPS 成本表），构造 ragged verify 长度与图捕获 padding 布局。
3. 执行：draft 前向/生成候选 → 目标 verify（ragged/树/块） → 接受/拒绝与 KV 写入/回滚。
4. 图/内存管理：draft 池与目标池的槽位映射/生命周期；verify 中间缓冲/图形状；统计与自适应（见 adaptive-speculation 卡）。
5. 观测：draft KV/显存占用、ragged 长度与 padding 率、图捕获形状/回退、planner 决策、配置覆盖生效。

## SGLang 实现证据（pin dab23465）

- draft KV 文档/共享 token slot 说明与示例字节数 （SGLang pin，`python/sglang/srt/arg_groups/fields/spec.py:L149-L179`）；EAGLE draft 独立内存池分配 （SGLang pin，`python/sglang/srt/speculative/eagle_worker_v2.py:L221-L265`）。
- ragged verify 布局/图 padding 与 DSpark planner（confidence + SPS） （SGLang pin，`python/sglang/srt/speculative/ragged_verify.py:L44-L91`） （SGLang pin，`python/sglang/srt/speculative/dspark_components/dspark_planner.py:L44-L119`）。
- 以上为 pin 源码；未运行投机服务。

## vLLM-metax 实现证据（pin 2b99eff7）

- `patch/bugfix/draft_config_overrides.py` 传播字典式 HF overrides 并保留 DSpark/JoyAI draft identity （vLLM-metax pin，`vllm_metax/patch/bugfix/draft_config_overrides.py:L3-L105`）。
- 上游 vLLM 投机运行时/图捕获核心不在本 pin；不声明其实现。

## 配置与对照

- SGLang：draft KV dtype/池配置、投机算法与 verify 长度/树参数、图捕获相关开关（见 （SGLang pin，`python/sglang/srt/arg_groups/fields/spec.py:L149-L179`） （SGLang pin，`python/sglang/srt/speculative/ragged_verify.py:L44-L91`））；draft config overrides 需与模型配置一致。
- vLLM-metax：draft overrides 补丁修复配置传播/身份保留 （vLLM-metax pin，`vllm_metax/patch/bugfix/draft_config_overrides.py:L3-L105`）；其他运行时配置属上游。
- 对照：draft 共享池节省管理复杂度但受 token slot 竞争；独立池隔离但需额外内存规划；ragged verify 降浪费但受图/padding 对齐约束。

## 诊断与限制

- 症状：投机开启后 OOM/吞吐差 → 查 draft KV/池占用、ragged padding、batch/上下文长度与图形状。
- 症状：draft 模型加载/行为异常 → 检查 config overrides（dict HF 配置）、DSpark/JoyAI 身份与路径、兼容性。
- 限制：不声明 MetaX 显存数据/性能；目标形状算例仅示意；不发明各算法未核对的池/规划细节。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.speculative-decoding.runtime`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/speculative-decoding/speculative-runtime.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `speculative` / `decoding` / `runtime`
- 旧结构化字段（历史）：`domain=speculative-decoding`；`family=spec-runtime`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/d608dfabfdba7e1496e5fef7c66d27c131f59432>
- <https://github.com/vllm-project/vllm/commit/663daccfb9e1f39f9f9f93034bf87bc709d91c06>
- <https://github.com/vllm-project/vllm/commit/d64414d044a898c6db646dcecd122213accd1732>
- <https://github.com/vllm-project/vllm/commit/165156b59ba013a6353b70237e11366900cb99d3>
- <https://github.com/sgl-project/sglang/commit/20a6c0a63d643825e4be5c809fa685490a25ec0d>
- <https://github.com/sgl-project/sglang/commit/56222658ecf7828f0cbacebbfbe1764142270858>
- <https://github.com/sgl-project/sglang/commit/709b8b3c79467c67bff11397b62ebe251a62559e>
- <https://github.com/vllm-project/vllm/commit/778f0fe600242a17229611011d51cf7c7ca63661>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `speculative-runtime` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-draft-kv-doc`：SGLang `python/sglang/srt/arg_groups/fields/spec.py:L149-L179`（draft pool shares target token slot space; 5-layer DFLASH draft 10240 bytes/token bf16）。
- `sg-eagle-draft-pool`：SGLang `python/sglang/srt/speculative/eagle_worker_v2.py:L221-L265`（draft worker allocates its own memory pool/KV）。
- `sg-ragged-verify`：SGLang `python/sglang/srt/speculative/ragged_verify.py:L44-L91`（ragged per-request verify lengths and graph token padding layout）。
- `sg-dspark-planner`：SGLang `python/sglang/srt/speculative/dspark_components/dspark_planner.py:L44-L119`（DSpark ragged verify planner uses confidence head and SPS cost table）。
- `vllm-draft-overrides`：vLLM-metax `vllm_metax/patch/bugfix/draft_config_overrides.py:L3-L105`（plugin propagates dictionary HF overrides and preserves DSpark/JoyAI draft identity）。
