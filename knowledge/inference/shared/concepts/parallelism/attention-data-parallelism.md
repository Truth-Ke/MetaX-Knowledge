---
type: Concept
title: 注意力数据并行（Attention Data Parallelism）
description: 在 TP 组内部把注意力按数据并行拆成多个调度组、FFN 仍走 TP：用组内注意力换取更宽的并行，但每步必须同步/重排全局 token。
tags:
- task.design
- topic.parallelism
- topic.attention
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_attention-data-parallelism
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] attention-data-parallelism
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### attention-data-parallelism
- key: sg-parallel-attn-dp
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/parallel.py#L79-L103
  locator: python/sglang/srt/arg_groups/fields/parallel.py:L79-L103
- key: sg-runtime-attn-tp
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/runtime_context.py#L72-L106
  locator: python/sglang/srt/runtime_context.py:L72-L106
- key: sg-dp-padding
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/dp_attention.py#L133-L190
  locator: python/sglang/srt/layers/dp_attention.py:L133-L190
- key: sg-mlp-sync
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/dp_attn.py#L194-L271
  locator: python/sglang/srt/managers/scheduler_components/dp_attn.py:L194-L271
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/attention-data-parallelism.md
  locator: knowledge/generic/mechanisms/parallelism/attention-data-parallelism.md
aliases:
- mechanism.parallelism.dpa
- DPA
- Attention Data Parallelism
- Attention 数据并行
- DP Attention
- DPA 注意力数据并行
- 注意力数据并行（Attention Data Parallelism）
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
  locator: derive_checks.py:check_attention-data-parallelism
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_attention-data-parallelism
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-parallel-attn-dp
  - sg-runtime-attn-tp
  - sg-dp-padding
  - sg-mlp-sync
  locator: python/sglang/srt/arg_groups/fields/parallel.py:L79-L103; python/sglang/srt/runtime_context.py:L72-L106; python/sglang/srt/layers/dp_attention.py:L133-L190
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: doc
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - pin-audit
  locator: pin_catalog.md:### attention-data-parallelism
  note: 在 vLLM-metax pin 未找到对应插件实现；该 pin 仅含插件，不存在上游 core 对照断言。
gaps: []
---
## 第一性原理与推导

普通 TP 把注意力的头数与 KV 头按整个 TP 宽度切分。当 TP 很大时，每个 rank 分到的注意力头很少，而 FFN 权重又必须继续切；Attention DP（DPA）改为在 TP 组内划出 `attn_dp_size` 个数据并行注意力组，每组有独立 scheduler，注意力 TP 宽度变成 `attn_tp = tp_size / (attn_dp_size × attn_cp_size)`，FFN 仍按完整 TP 组做张量并行。

- 推导算例（与 `derive_checks.py` 一致）：`tp=8, attn_dp=4, attn_cp=1` → `attn_tp=2`。模型 32 个注意力头时，每个 rank 在所属 DP 组内承担 `32/2=16` 个注意力头；同时每个 DP 组只处理约 1/4 请求。
- 代价：FFN 仍是完整 TP，需要把各 DP 组的 token 聚合后再做 MLP（每步 all-gather/all-reduce 与 padding）。若某步各 DP 组 token 数为 `[100,150,50,200]`，`sum=500, max=200, gather_width=4`：MAX_LEN 填充产生 `4×200=800` token 槽位（多 300），SUM_LEN 仅 500；SGLang 的 `DpPaddingMode` 会按通信成本条件选择。
- 收益直觉：每个检查点/权重副本不变，但多个 scheduler 并行处理请求、注意力头数更均衡；是否更快取决于 FFN 同步/填充开销与注意力/FFN 占比，不能仅凭 head 数判断。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：`attn_dp_size` 定义为“TP 组内的 data-parallel attention 组数量，每组一个 scheduler，FFN 保持 tensor parallel” （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L79-L103`）；rank 布局为 `(dp, cp, tp)` 且 tp 最快，`attn_tp = tp/(attn_dp×attn_cp)` （SGLang pin，`python/sglang/srt/runtime_context.py:L72-L106`）。
- **假设 [已核对-源码]**：padding 模式并非固定：涉及 pplx A2A 或强制 DeepEP v2 时用 MAX_LEN；`is_extend_in_batch` 且 gather_width>1 时默认 SUM_LEN（有 idle rank 的特殊模型走 MAX_LEN）；其余按 `sum_len*2 >= max_len*width` 选择 MAX_LEN，否则 SUM_LEN （SGLang pin，`python/sglang/srt/layers/dp_attention.py:L133-L190`）。推导算例的 2× 阈值分支结果为 MAX_LEN。
- **反例（同步成本）**：`MLPSyncBatchInfo.all_gather` 需要跨 DP rank 聚合元数据/同步等待，并记录 `sync_wait_seconds`；当负载不均或 token 分布差异大时，聚合开销可能抵消 attention 并行收益 （SGLang pin，`python/sglang/srt/managers/scheduler_components/dp_attn.py:L194-L271`）。
- **反例（功能组合）**：SGLang 固定 pin 的 adaptive speculative 明确不支持 attention DP（tier 决策未跨 DP 同步），TBO 也会与自适应状态切换冲突（见 adaptive-speculation 卡）。因此 DPA 不是所有优化都兼容。
- **未验证边界**：本卡未在 MetaX 多卡上测 DPA；不声明 DPA 在 C500/C550/C600U 上的性能或正确性。

## 机制与数据流

1. 启动时按 `tp_size` 划分 attention DP/CP/TP 子组：`tp_rank = (attn_dp_rank·attn_cp_size + attn_cp_rank)·attn_tp_size + attn_tp_rank`。
2. 请求进入各 DP 组自己的 scheduler，组内完成注意力/采样相关的本地 batch。
3. MLP/FFN 仍按 TP 切分，因此在每步需要把各 DP 组 token gather 成全局 buffer（或 reduce），按 padding 模式对齐长度，再经过 TP 线性层并回传结果。
4. 负载统计与 padding 长度来自各 DP 组；同步等待和 token 计数进入 scheduler 指标。调度器可能通过 prefill delayer 等策略减少某些 DP rank 空转（属额外策略，非本卡核心）。

## SGLang 实现证据（pin dab23465）

- 字段说明直接给出 DPA 定义与 CLI 别名 `--attention-data-parallel-size` （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L79-L103`）。
- `derive_attn_tp_size`/`derive_attention_ranks` 给出 `attn_tp` 公式与 `(dp, cp, tp)` rank 映射 （SGLang pin，`python/sglang/srt/runtime_context.py:L72-L106`）。
- `DpPaddingMode.get_dp_padding_mode` 实现 MAX_LEN/SUM_LEN 选择条件及特殊后端强制分支 （SGLang pin，`python/sglang/srt/layers/dp_attention.py:L133-L190`）。
- `MLPSyncBatchInfo` 的 `all_gather` 路径聚合各 DP rank 的 token/图模式投票并记录同步等待时间 （SGLang pin，`python/sglang/srt/managers/scheduler_components/dp_attn.py:L194-L271`）。
- 以上是 0.5.22-rc1 fork 的实现事实；未运行多卡 DPA。

## vLLM-metax 实现证据（pin 2b99eff7）

- `pin_catalog.md` 对 `attention data parallelism` 的插件关键词探测未找到 DPA scheduler/attention-DP 实现；插件主要提供 DP/EP all2all 管理器、量化与 attention backend 注册。
- vLLM-metax pin 不含上游 vLLM core 的 `data_parallel_size`/attention-DP 实现；因此不对上游 vLLM 的 DPA 行为做行号断言。

## 配置与对照

- SGLang 相关配置：`attn_dp_size`（CLI `--attention-data-parallel-size`）（SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L79-L103`）；注意力并行宽度由 `tp_size/(attn_dp_size×attn_cp_size)` 自动推导 （SGLang pin，`python/sglang/srt/runtime_context.py:L72-L106`）。
- 选择经验：当注意力头数/TP 切分过细、且请求并发足以让多个 DP 组独立工作时考虑 DPA；若模型 FFN 占主导、token 分布极不均或使用不兼容的 speculative/TBO 组合，应先核算同步与 padding 成本。
- 对照：普通 DP（多副本）复制完整模型与 scheduler、无每步 MLP gather；DPA 共享 TP 组 FFN，属于偏 TP 内部的并行重构，二者不要混称。

## 诊断与限制

- 症状：DPA 下 TPOT 抖动随 batch 组成变化 → 检查各 DP 组 token 不均导致的 padding/同步等待；用 `sync_wait_seconds` 与 per-rank token 统计定位。
- 症状：启动报 tp 整除或模式约束 → 核对 `tp_size % (attn_dp_size×attn_cp_size)==0` 及模型/后端限制。
- 限制：本卡只用算术与 pin 源码说明机制；不给 DPA 收益数字，不把其他框架/版本的约束外推到本 pin。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.parallelism.dpa`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/attention-data-parallelism.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `parallelism` / `dpa`
- 旧结构化字段（历史）：`domain=parallelism`；`family=attention-data-parallel`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/72c62eae5f010e45e027f51593d68798f84ee789>
- <https://github.com/vllm-project/vllm/commit/aef368aa08572505b820db01da82e2fbb3d43a72>
- <https://github.com/sgl-project/sglang/commit/8b6ce52e92ab390952e75e2fc68c90d4e3f7928c>
- <https://github.com/sgl-project/sglang/commit/3196999f63dcab1ddbe9af86183241ae0a2281b7>
- <https://github.com/sgl-project/sglang/commit/72dfa96aebcdcd3178687b94923974287057683c>
- <https://github.com/sgl-project/sglang/commit/25c83fff6a80d9e3d2749f2ead122f96fdc127e9>
- <https://github.com/sgl-project/sglang/commit/4f56795ec5485b9bf1c72aea23dd153c3ee07e50>
- <https://github.com/sgl-project/sglang/commit/cad9eaf27d7468c07cd5e61b8c347e7881a3895a>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `attention-data-parallelism` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-parallel-attn-dp`：SGLang `python/sglang/srt/arg_groups/fields/parallel.py:L79-L103`（attn_dp_size: DP attention groups inside TP group; FFN stays TP）。
- `sg-runtime-attn-tp`：SGLang `python/sglang/srt/runtime_context.py:L72-L106`（attn_tp = tp_size // attn_dp_size // attn_cp_size; rank layout (dp,cp,tp)）。
- `sg-dp-padding`：SGLang `python/sglang/srt/layers/dp_attention.py:L133-L190`（MAX_LEN vs SUM_LEN padding choice to minimize collective cost）。
- `sg-mlp-sync`：SGLang `python/sglang/srt/managers/scheduler_components/dp_attn.py:L194-L271`（DP attention gathers token counts/metadata across DP ranks per step）。
