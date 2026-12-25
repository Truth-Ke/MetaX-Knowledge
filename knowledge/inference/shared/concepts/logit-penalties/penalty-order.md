---
type: Concept
title: Logit 惩罚器：加法/乘法顺序、逐 token 累积与投机展开
description: 按 SGLang v0522 源码整理重复、存在、频率与 min_new_tokens 四类 logit 惩罚的语义、应用顺序、批内增量维护与投机解码展开。
tags:
- task.design
- task.implementation
- topic.model_serving
- topic.speculative_decoding
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: penalty-orch
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/orchestrator.py#L13-L164
  locator: python/sglang/srt/sampling/penaltylib/orchestrator.py#L13-L164
  role: implementation
- key: penalty-rep
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/repetition_penalty.py#L10-L64
  locator: python/sglang/srt/sampling/penaltylib/repetition_penalty.py#L10-L64
  role: implementation
- key: penalty-pres
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/presence_penalty.py#L12-L47
  locator: python/sglang/srt/sampling/penaltylib/presence_penalty.py#L12-L47
  role: implementation
- key: penalty-freq
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/frequency_penalty.py#L12-L47
  locator: python/sglang/srt/sampling/penaltylib/frequency_penalty.py#L12-L47
  role: implementation
- key: penalty-min
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/min_new_tokens.py#L12-L90
  locator: python/sglang/srt/sampling/penaltylib/min_new_tokens.py#L12-L90
  role: implementation
- key: penalty-batch
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_batch_info.py#L409-L464
  locator: python/sglang/srt/sampling/sampling_batch_info.py#L409-L464
  role: implementation
- key: penalty-model
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/model_runner.py#L2031-L2057
  locator: python/sglang/srt/model_executor/model_runner.py#L2031-L2057
  role: implementation
- key: penalty-preprocess
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/sampler.py#L169-L176
  locator: python/sglang/srt/layers/sampler.py#L169-L176
  role: implementation
- key: penalty-forward
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/sampler.py#L215-L330
  locator: python/sglang/srt/layers/sampler.py#L215-L330
  role: implementation
- key: penalty-sched
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L3548-L3561
  locator: python/sglang/srt/managers/schedule_batch.py#L3548-L3561
  role: implementation
- key: penalty-sched2
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L3594-L3595
  locator: python/sglang/srt/managers/schedule_batch.py#L3594-L3595
  role: implementation
- key: penalty-overlap
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_batch_info.py#L679-L682
  locator: python/sglang/srt/sampling/sampling_batch_info.py#L679-L682
  role: implementation
- key: penalty-spec
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L3579-L3587
  locator: python/sglang/srt/managers/schedule_batch.py#L3579-L3587
  role: implementation
- key: penalty-observer
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/model_runner.py#L2117-L2137
  locator: python/sglang/srt/model_executor/model_runner.py#L2117-L2137
  role: implementation
- key: penalty-isolation-def
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4452-L4481
  locator: python/sglang/srt/managers/scheduler.py#L4452-L4481
  role: implementation
- key: penalty-isolation-call
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4655-L4715
  locator: python/sglang/srt/managers/scheduler.py#L4655-L4715
  role: implementation
aliases:
- Logit 惩罚器顺序
- logit-penalty-order
- repetition presence frequency min_new_tokens
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: transform-order
  kind: code
  section: 变换顺序
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - penalty-model
  - penalty-batch
  - penalty-preprocess
  - penalty-forward
  - penalty-observer
  note: SGLang v0522 中，logit 惩罚先于 grammar/结构约束掩码与 logit_bias 应用，三者都在 temperature 缩放与 softmax（贪心路径直接 argmax）之前；grammar 掩码位于惩罚与 logit_bias 之间。
- id: repetition
  kind: code
  section: 重复惩罚
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - penalty-rep
  note: SGLang v0522 中，重复惩罚是乘法式惩罚；对已计入惩罚状态的 token，logits<0 时乘 repetition_penalty，否则除 repetition_penalty；同一 token 多次出现仍使用固定系数，不按次数累乘。
- id: presence-frequency
  kind: code
  section: 存在与频率惩罚
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - penalty-pres
  - penalty-freq
  note: SGLang v0522 中，存在惩罚对被计入惩罚状态的每个 token 固定减一次 presence_penalty（与次数无关）；频率惩罚按出现次数累加，每次出现减 frequency_penalty。
- id: min-new-tokens
  kind: code
  section: 最小新 token 惩罚
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - penalty-min
  note: SGLang v0522 中，已生成 token 数小于 min_new_tokens 时，将停止 token 的 logits 屏蔽为 -inf；达到 min_new_tokens 后停止屏蔽。
- id: tensor-impl
  kind: code
  section: SGLang 张量实现
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - penalty-rep
  - penalty-pres
  - penalty-freq
  - penalty-min
  note: SGLang v0522 用 [bs, vocab] 张量维护惩罚：重复惩罚用 scatter_ 把输出 token 列设为固定系数并按 logits 符号乘/除；存在惩罚用 scatter_ 覆盖一次，频率惩罚用 scatter_add_ 累计；min_new_tokens 用 scatter_add_ 构造 -inf 掩码并在应用时用 torch.where 避免布尔索引触发设备到主机同步，且 len_output_tokens 每次 cumulate 调用加 1。
- id: batch-lifecycle
  kind: code
  section: 批内增量与生命周期
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - penalty-orch
  - penalty-batch
  - penalty-sched
  - penalty-sched2
  - penalty-overlap
  - penalty-spec
  - penalty-isolation-def
  - penalty-isolation-call
  note: Orchestrator 仅在至少一个 penalizer 需要时才准备/分配张量；支持 filter/merge 与空批 release；apply(logits, repeat=None) 的 repeat 分支是 API 支持（当前提交未检索到树内传入 repeat 的调用点），该分支显式先加法后乘法；非投机（non-speculative）decode 在 prepare_for_decode 分配 KV 前把最新输出 token 喂给 penalizers，投机路径在 spec_prepare_for_decode 后提前返回；非 overlap 且 repeat=None 的普通 Orchestrator.apply 按由 set 构建的 penalizers 字典迭代，多个惩罚器之间的先后顺序不作保证；copy_for_forward 通过 update_penalties 预计算 acc_additive_penalties/acc_scaling_penalties 并移除 orchestrator 引用，_forward_isolation 在 overlap 与非 overlap（含投机 verify 路径）都调用 copy_for_forward，应用时先加法后乘法。
---
# Logit 惩罚器：加法/乘法顺序、逐 token 累积与投机展开

本卡只按 SGLang v0522（提交 dab23465）源码梳理 logit 惩罚的语义与实现；其他引擎或其他版本未核对，不作外推。

## 变换顺序

在 SGLang v0522 中，先应用 logit 惩罚，再应用 grammar/结构约束掩码，最后加 `logit_bias`；这三步都发生在按 temperature 缩放与 softmax（贪心路径直接 argmax）之前。也就是说，grammar 掩码位于惩罚与 logit_bias 之间，而 temperature/softmax 在它们之后。该阶段顺序只描述惩罚与 grammar/logit_bias/temperature 的相对位置，不声明多个惩罚器之间的相对顺序；`model_runner._preprocess_logits` 先 `update_regex_vocab_mask` 再 `apply_logits_bias`，存在 observer 时改走 `apply_logits_bias_with_observer`：它在 grammar 掩码前调用 `observer.before_grammar`（没有 after_grammar 回调），采样完成后在 `model_runner.sample` 中调用 `observer.after_sample`（[model_runner.py:2031-2057](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/model_runner.py#L2031-L2057)、[sampling_batch_info.py:439-464](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_batch_info.py#L439-L464)、[model_runner.py:2117-2137](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/model_runner.py#L2117-L2137)、[sampler.py:169-176](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/sampler.py#L169-L176)、[sampler.py:215-330](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/sampler.py#L215-L330)）。

## 重复惩罚

SGLang v0522 中，重复惩罚是乘法式惩罚；对被计入惩罚状态的 token，若其 logit < 0 则乘以 `repetition_penalty`，否则除以 `repetition_penalty`。同一 token 多次出现仍使用同一个固定系数，不会按出现次数累乘（[repetition_penalty.py:10-64](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/repetition_penalty.py#L10-L64)）。

## 存在与频率惩罚

SGLang v0522 中，存在惩罚对被计入惩罚状态的每个 token 的 logit 固定减去一次 `presence_penalty`，与出现次数无关；频率惩罚按出现次数累加，每次出现减 `frequency_penalty`，总减量为出现次数乘以 `frequency_penalty`（[presence_penalty.py:12-47](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/presence_penalty.py#L12-L47)、[frequency_penalty.py:12-47](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/frequency_penalty.py#L12-L47)）。

## 最小新 token 惩罚

SGLang v0522 中，当已生成 token 数小于 `min_new_tokens` 时，把停止 token（EOS 等）的 logits 屏蔽为 `-inf` 以禁止提前停止；达到 `min_new_tokens` 后不再屏蔽（[min_new_tokens.py:12-90](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/min_new_tokens.py#L12-L90)）。

## SGLang 张量实现

SGLang v0522 在 `[bs, vocab]` 的 FP32 张量上维护惩罚状态：重复惩罚用 `scatter_` 把每个输出 token 对应列设为固定系数，应用时 `logits < 0` 乘系数、否则除系数；存在惩罚用 `scatter_` 覆盖为 `presence_penalty`，频率惩罚用 `scatter_add_` 累加 `frequency_penalty`，二者都从 logits 减去；最小新 token 惩罚在准备阶段用 `scatter_add_` 构造 `stop_token_penalties`（`-inf` 掩码），应用时用 `torch.where` 避免布尔索引触发设备到主机同步；`len_output_tokens` 在每次 `_cumulate_output_tokens` 调用时加 1（[repetition_penalty.py:10-64](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/repetition_penalty.py#L10-L64)、[presence_penalty.py:12-47](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/presence_penalty.py#L12-L47)、[frequency_penalty.py:12-47](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/frequency_penalty.py#L12-L47)、[min_new_tokens.py:12-90](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/min_new_tokens.py#L12-L90)）。这些张量操作依赖设备与上述 SGLang 实现，不作为跨平台设备支持声明。

## 批内增量与生命周期

SGLang v0522 的 `BatchedPenalizerOrchestrator` 仅在至少一个 penalizer 需要时才准备/分配张量，提供 `cumulate_output_tokens`、`apply(logits, repeat=None)`、`filter(keep_indices)`、`merge(their)` 与 `release()`；`apply` 的 `repeat` 分支是 API 层支持（当前提交未检索到树内传入 `repeat` 的调用点），该分支显式先加法后乘法：把每请求加法惩罚汇总到 `[bs, vocab]` 后 `repeat_interleave` 展开相加，再累乘并展开乘法惩罚。非投机（non-speculative）decode 在 `prepare_for_decode` 分配 KV 前把最新输出 token 送入 penalizers，投机路径在 `spec_prepare_for_decode` 后提前返回；非 overlap 且 `repeat=None` 的普通 `Orchestrator.apply` 按由 set 构建的 penalizers 字典迭代，多个惩罚器之间的顺序不作保证。`copy_for_forward` 通过 `update_penalties` 把惩罚预算进 `acc_additive_penalties`/`acc_scaling_penalties` 并移除 orchestrator 引用；`_forward_isolation` 在 overlap 与非 overlap（含投机 verify 路径）中都会调用 `copy_for_forward`，该预计算路径应用时先加法后乘法（[orchestrator.py:13-164](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/orchestrator.py#L13-L164)、[orchestrator.py:55-86](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/penaltylib/orchestrator.py#L55-L86)、[sampling_batch_info.py:409-464](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_batch_info.py#L409-L464)、[sampling_batch_info.py:679-682](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_batch_info.py#L679-L682)、[scheduler.py:4452-4481](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4452-L4481)、[scheduler.py:4655-4715](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4655-L4715)、[schedule_batch.py:3548-3561](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L3548-L3561)、[schedule_batch.py:3579-3587](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L3579-L3587)、[schedule_batch.py:3594-3595](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L3594-L3595)）。

## 边界

- 本卡只按 SGLang dab23465 静态源码核对上述语义与实现示例，未运行数值边界实验（如 repetition_penalty 极值、-inf 掩码与 NaN 交互）。
- 其他引擎的惩罚组合顺序、停止 token 集合与 `min_new_tokens` 语义可能不同，本卡未做跨框架比对。

## 相关卡

- [SGLang SamplingParams 校验](../../../sglang/concepts/sampling-params/params-normalization.md)
- [采样](../sampling-structured-output/sampling.md)
- [流式 usage 统计](../streaming-usage-accounting/usage-chunks.md)
