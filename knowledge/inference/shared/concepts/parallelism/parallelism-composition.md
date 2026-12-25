---
type: Concept
title: 并行组合（Parallelism Composition）
description: 同一组卡上组合 TP/PP/DP/EP/CP/DPA 时，rank 网格、子组划分与约束必须一致；组合不是各维度收益简单相加。
tags:
- task.design
- task.validation
- topic.parallelism
- topic.deployment
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_parallelism-composition
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] parallelism-composition
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### parallelism-composition
- key: sg-spawn-ranks
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/runtime_context.py#L105-L145
  locator: python/sglang/srt/runtime_context.py:L105-L145
- key: sg-parallel-hook
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/parallel_hook.py#L153-L184
  locator: python/sglang/srt/arg_groups/parallel_hook.py:L153-L184
- key: sg-validation
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/validation_hook.py#L195-L207
  locator: python/sglang/srt/arg_groups/validation_hook.py:L195-L207
- key: vllm-parallel-state
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/parallel_state.py#L9-L28
  locator: vllm_metax/patch/bugfix/parallel_state.py:L9-L28
- key: vllm-pcp-attn
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/deepseek_v41/attention.py#L832-L846
  locator: vllm_metax/models/deepseek_v41/attention.py:L832-L846
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/parallelism-composition.md
  locator: knowledge/generic/mechanisms/parallelism/parallelism-composition.md
aliases:
- mechanism.parallelism.composition
- Hybrid Parallelism
- 混合并行
- TP x PP x DP x EP
- 混合并行组合
- Parallelism Composition
- 并行组合（Parallelism Composition）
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
  locator: derive_checks.py:check_parallelism-composition
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_parallelism-composition
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-spawn-ranks
  - sg-parallel-hook
  - sg-validation
  locator: python/sglang/srt/runtime_context.py:L105-L145; python/sglang/srt/arg_groups/parallel_hook.py:L153-L184; python/sglang/srt/arg_groups/validation_hook.py:L195-L207
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-parallel-state
  - vllm-pcp-attn
  - pin-audit
  locator: vllm_metax/patch/bugfix/parallel_state.py:L9-L28; vllm_metax/models/deepseek_v41/attention.py:L832-L846
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

并行组合先确定进程/GPU 网格及各维度子组，再把每层的切分/通信映射到子组。若一个 TP×PP 副本内有 `tp_size×pp_size` 个 rank，SGLang pin 的进程生成秩为 `world_rank = ep_join_rank_offset + tp_size·pp_rank + tp_rank`（TP 组连续、PP 按 tp_size 跨步）；外层 DP 副本是独立的世界/调度副本。

- 推导算例（与 `derive_checks.py` 一致）：`TP=4, PP=2, 外层 DP 副本=2` 时总 GPU 数 `2×4×2=16`；每个副本内 world 秩 0..7，其中 `(pp=0,tp=0) -> 0`、`(pp=0,tp=3) -> 3`、`(pp=1,tp=0) -> 4`、`(pp=1,tp=3) -> 7`。若在 TP 内再设 `attn_dp=2`，则 `attn_tp=4/2=2`，`tp_rank 0..3` 分解为 `(attn_dp=0,attn_tp=0/1)` 与 `(attn_dp=1,attn_tp=0/1)`。
- 任一维度变化都会改变子组大小与通信域；显存/吞吐/通信必须按组合后的实际子组重算，而不是把单维度公式直接相乘。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：`derive_spawn_ranks` 定义 TP/PP 与 attention/MoE 子秩的推导公式（attention CP、MoE DP/EP/TP 秩由 tp_rank 计算） （SGLang pin，`python/sglang/srt/runtime_context.py:L105-L145`）。
- **假设 [已核对-源码]**：SGLang 并行校验要求 `tp_size % (attn_dp_size × attn_cp_size) == 0`；当 `moe_dp_size>1` 时要求 `ep_size×moe_dp_size <= tp_size`（且 `pp_size==1`，EP>1 时需等号），并禁止 CP 与其他不兼容融合项同开 （SGLang pin，`python/sglang/srt/arg_groups/parallel_hook.py:L153-L184`）。
- **假设 [已核对-源码]**：该 pin 中 `dp_size>1` 且 `nnodes!=1` 被明确拒绝（提示改用 attention DP 跨节点） （SGLang pin，`python/sglang/srt/arg_groups/validation_hook.py:L195-L207`）；因此“多节点纯 DP 副本”不是本 pin 支持组合。
- **反例（组合约束/兼容性）**：PP 与某些 speculative、CP、min_free_slots_delay 组合在 SGLang 被限制（见 pipeline-parallelism 卡）；DPA 与 adaptive spec/TBO 不兼容；这些不是性能选择而是启动约束。
- **反例（通信域冲突）**：把 TP 放在跨节点慢链路上、或让 EP 跨多个慢域，可能使组合后的通信显著变慢；rank 映射需与拓扑和并行维度匹配（见 topology-aware-parallelism）。
- **未验证边界**：本卡不给出任意组合的性能/可行表；具体模型、量化、attention/MoE 后端还有额外约束。

## 机制与数据流

1. 解析并行配置与模型/后端约束，计算派生宽度（attn_tp、moe_tp 等）并校验整除/互斥。
2. 启动进程并建立子组：TP、PP、attention DP/CP/TP、MoE DP/EP/TP、DCP 等。
3. 模型层按对应子组切分权重/计算：attention 用 attention 子组，MoE 用 MoE 子组，PP 按 stage 传中间张量。
4. 调度层按组合选择控制器（DP controller/PP loop/attention-DP 同步）与负载均衡；运行时指标需按 rank/子组解读。

## SGLang 实现证据（pin dab23465）

- `derive_spawn_ranks`/`derive_parallel_widths` 给出 TP/PP 与 attention/MoE 子秩与宽度推导 （SGLang pin，`python/sglang/srt/runtime_context.py:L105-L145`）。
- `parallel_hook.py` 对 attention DP/CP、moe_dp/ep、PP 做整除与互斥断言 （SGLang pin，`python/sglang/srt/arg_groups/parallel_hook.py:L153-L184`）。
- `validation_hook.py` 明确拒绝多节点 `dp_size>1`（建议跨节点使用 attention DP）并检查 `(tp_size*pp_size) % nnodes == 0` 等约束 （SGLang pin，`python/sglang/srt/arg_groups/validation_hook.py:L195-L207`）。
- 以上为 pin 源码约束；未运行复杂组合。

## vLLM-metax 实现证据（pin 2b99eff7）

- 插件 `patch/bugfix/parallel_state.py` 全局替换 `GroupCoordinator._should_use_all_gather` 返回 False，针对 MACA 上记录的 PP send/recv all-gather 陷阱；该替换对所有使用该通信路径的模型生效 （vLLM-metax pin，`vllm_metax/patch/bugfix/parallel_state.py:L9-L28`）。
- PCP 模型路径在 attention 中显式调用 `get_pcp_group().all_gather` 交换 KV/latent （vLLM-metax pin，`vllm_metax/models/deepseek_v41/attention.py:L832-L846`）；这说明组合维度会直接改变模型代码中的通信点。
- 该 pin 不包含上游 vLLM 并行配置解析/校验核心；不声明上游组合公式或限制。

## 配置与对照

- SGLang 关键维度：`tp_size`、`pp_size`、`dp_size`（外层副本）、`attn_dp_size`、`attn_cp_size`、`dcp_size`、`ep_size`（MoE）、`moe_dp_size`、`dwdp_size` 等；校验关系见 （SGLang pin，`python/sglang/srt/arg_groups/parallel_hook.py:L153-L184`）。
- 组合示例：TP 负责单层内矩阵切分、PP 负责层分组、外层 DP 负责副本吞吐、EP 负责专家分片、CP/DCP 负责上下文序列切分、DPA 在 TP 内拆注意力调度。
- 规划顺序建议：先满足显存/单层切分（TP/EP），再加层间/副本扩展（PP/DP），最后评估上下文/注意力并行（CP/DCP/DPA）；每一步核对约束与通信域。

## 诊断与限制

- 症状：并行参数启动失败 → 先查整除/互斥断言（attn_dp×attn_cp 整除 tp、ep×moe_dp 与 tp 关系、pp 与 CP/spec、多节点 DP 限制）。
- 症状：组合后性能低于单维度预期 → 检查 rank 是否落在慢链路、padding/同步是否放大、是否触发 fallback。
- 限制：不声称任何组合在 MetaX 上可用或加速；约束随版本/模型/后端变化，需以固定 pin 源码为准。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.parallelism.composition`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/parallelism-composition.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `parallelism` / `composition`
- 旧结构化字段（历史）：`domain=parallelism`；`family=tensor-parallel`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/72c62eae5f010e45e027f51593d68798f84ee789>
- <https://github.com/vllm-project/vllm/commit/5e51c0ca1041168de7aa9e096982aebaeebabd38>
- <https://github.com/vllm-project/vllm/commit/2b009fc6d1493a9a1ad19f4d0c7230b7e6b7e63a>
- <https://github.com/vllm-project/vllm/commit/8486f1ebfe6e39a5513a8636e7f07ed9746f8be5>
- <https://github.com/vllm-project/vllm/commit/631b64c5e3a0a8fea7faeafe4031960b913d33f5>
- <https://github.com/sgl-project/sglang/commit/e879d8b7a83bd471f1123a54abe1856502d84dbf>
- <https://github.com/sgl-project/sglang/commit/289cbcf482f3704bc48975e8627646da566cc423>
- <https://github.com/sgl-project/sglang/commit/4f56795ec5485b9bf1c72aea23dd153c3ee07e50>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `parallelism-composition` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-spawn-ranks`：SGLang `python/sglang/srt/runtime_context.py:L105-L145`（WORLD = ep_join_offset + tp_size*pp_rank + tp_rank; attention/MoE rank decomposition）。
- `sg-parallel-hook`：SGLang `python/sglang/srt/arg_groups/parallel_hook.py:L153-L184`（TP divisible by attn_dp*attn_cp; EP/moe_dp constraints）。
- `sg-validation`：SGLang `python/sglang/srt/arg_groups/validation_hook.py:L195-L207`（dp > 1 restricted to single node in this pin; suggests attention DP across nodes）。
- `vllm-parallel-state`：vLLM-metax `vllm_metax/patch/bugfix/parallel_state.py:L9-L28`（MACA PP GroupCoordinator workaround disables send/recv all-gather path）。
- `vllm-pcp-attn`：vLLM-metax `vllm_metax/models/deepseek_v41/attention.py:L832-L846`（PCP uses explicit PCP group all-gather in model attention）。
