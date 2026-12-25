---
type: Concept
title: 连续批处理（Continuous Batching）
description: 调度器每步动态接纳新请求、移除已完成请求，而非等整批最长请求结束；可显著提高槽位利用率，但需要每步调度、KV 管理与形状/图处理。
tags:
- task.design
- task.optimization
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_continuous-batching
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] continuous-batching
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### continuous-batching
- key: sg-event-loop-normal
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L1939-L1973
  locator: python/sglang/srt/managers/scheduler.py:L1939-L1973
- key: sg-next-batch
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L3765-L3917
  locator: python/sglang/srt/managers/scheduler.py:L3765-L3917
- key: sg-update-running
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4340-L4377
  locator: python/sglang/srt/managers/scheduler.py:L4340-L4377
- key: vllm-pp-balance
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/performance/pp_batch_balance.py#L4-L74
  locator: vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L4-L74
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/continuous-batching.md
  locator: knowledge/generic/mechanisms/scheduling/continuous-batching.md
aliases:
- mechanism.scheduling.continuous-batching
- in-flight batching
- 连续批处理
- iteration-level scheduling
- 迭代级批处理
- Continuous Batching
- 连续批处理（Continuous Batching）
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
  locator: derive_checks.py:check_continuous-batching
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_continuous-batching
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-event-loop-normal
  - sg-next-batch
  - sg-update-running
  locator: python/sglang/srt/managers/scheduler.py:L1939-L1973; python/sglang/srt/managers/scheduler.py:L3765-L3917; python/sglang/srt/managers/scheduler.py:L4340-L4377
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-pp-balance
  - pin-audit
  locator: vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L4-L74
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

静态批处理把一批请求一起执行到最长者结束，短请求结束后槽位空转。连续（迭代级）批处理每步重新组批：完成的请求退出、等待请求补入。

- 推导算例（与 `derive_checks.py` 一致）：长度 `[10,50,100,200]`。静态 batch 需运行 200 步，计算槽位 `4×200=800`，有效 token `10+50+100+200=360`，利用率 `360/800=45%`；迭代级批处理中，长度 10 的请求在第 10 步即可完成并释放槽位（静态要到第 200 步）。
- 理论上 ICU 模型下利用率随批大小/到达流提高；实际受 padding、每步固定开销、KV 与调度限制。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 普通 event loop 每轮接收输入 → `get_next_batch_to_run` → `run_batch` → `process_batch_result`，体现迭代级推进 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L1939-L1973`）。
- **假设 [已核对-源码]**：`get_next_batch_to_run` 会把上一轮新建 prefill 合并进 running batch，并在 prefill 与 decode 间选择下一步批次 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L3765-L3917`）；`update_running_batch` 每步过滤已完成请求，并在 KV 满时触发撤回 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L4340-L4377`）。
- **假设 [已核对-源码]**：vLLM-metax 的 `pp_batch_balance.py` 补丁挂钩上游 scheduler 的 running/waiting 分配循环以做 PP 批平衡 （vLLM-metax pin，`vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L4-L74`）；这不是通用连续批处理核心，核心在上游 vLLM。
- **反例（算例忽略 padding/开销）**：真实 batch 每步有固定 launch/调度/采样开销，长度差异会造成 padding（尤其未用 ragged/paged attention 时）；连续批处理也需新请求持续到达才能填满释放的槽位，低负载时优势有限。
- **反例（连续批处理≠低单请求延迟）**：更多并发提升吞吐但共享 GPU/带宽，单请求可能因批内竞争而延迟上升；结合 chunked prefill/调度策略控制尾延迟。
- **反例（组批/图捕获约束）**：每步 batch 组成/shape 变化对 CUDA graph 捕获与重放不友好；需 padding/离散图或特定策略，带来开销/限制（不同框架实现不同）。
- **未验证边界**：未测 MetaX 上连续批处理吞吐/延迟；算例不含 KV/prefill 混批/投机等交互。

## 机制与数据流

1. 循环：接收新请求进 waiting 队列；调度器根据预算/策略选出本步 prefill 与 decode。
2. 运行批管理：将新 prefill 合并入 running；每步 decode 后移除 finished/aborted 请求并释放 KV；必要时撤回以腾出 KV。
3. 前向/采样/后处理结果更新请求状态，生成下一个 token 或结束；循环到下步重新组批。
4. 可选 overlap 调度隐藏 CPU 组批时间（见 cpu-scheduler-path 卡）；prefill 与 decode 的优先级/分块由调度策略控制。
5. 观测：running/waiting 数、每步 token 数/padding、KV 占用、TTFT/TPOT/吞吐、撤回与完成率。

## SGLang 实现证据（pin dab23465）

- event loop 每轮调度/执行/处理流程 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L1939-L1973`）。
- `get_next_batch_to_run` 合并/选择批次，`update_running_batch` 过滤完成与 KV 不足撤回 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L3765-L3917`） （SGLang pin，`python/sglang/srt/managers/scheduler.py:L4340-L4377`）。
- 以上为 pin 源码；未压测连续批处理吞吐。

## vLLM-metax 实现证据（pin 2b99eff7）

- `pp_batch_balance.py` 补丁挂钩上游 scheduler 的 running/waiting 分配循环（PP 批平衡用途） （vLLM-metax pin，`vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L4-L74`）；上游连续批处理/调度器不在本 pin。
- 不把该 PP 补丁说成插件自研通用连续批处理引擎。

## 配置与对照

- SGLang：`max_running_requests`/`max_queued_requests`、prefill/chunk 预算、调度策略、overlap 开关等共同影响连续批处理行为（见相关卡）。
- 对照：静态 batch 简单但槽位浪费；连续批处理提高利用率但需动态 KV/调度与图处理；chunked prefill 解决长 prefill 对批的阻塞；投机解码改变每步每请求产出 token 数。
- 容量评估要区分“更多并发提高吞吐”与“单请求延迟变差”的权衡。

## 诊断与限制

- 症状：GPU 利用率低、槽位空转 → 检查请求到达率、静态/动态组批、padding 与最大并发限制。
- 症状：吞吐升但 TPOT 抖动/尾延迟高 → 检查长 prefill 是否阻塞 decode（chunked/mixed）、调度策略与运行批大小。
- 限制：算例忽略 padding/开销/到达过程；不声明 MetaX 性能或最佳并发数。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [microbatch-overlap](microbatch-overlap.md)
- [preemption](preemption.md)
- [paged-kv-allocation](../kv-cache-state/paged-kv-allocation.md)
- [chunked-prefill](chunked-prefill.md)
- [slo-aware-scheduling](slo-aware-scheduling.md)
- [scheduling-policies](scheduling-policies.md)
- [Scheduling Policies](scheduling-policies.md)
- [Paged KV Allocation](../kv-cache-state/paged-kv-allocation.md)
- [Chunked Prefill](chunked-prefill.md)
- [Preemption](preemption.md)
- [End-to-end Metrics](../observability/end-to-end-metrics.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.scheduling.continuous-batching`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/continuous-batching.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `scheduling` / `continuous` / `batching`
- 旧结构化字段（历史）：`domain=scheduling`；`family=continuous-batching`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/0c6f5023c390075e842bb7c70bb8f5aa433c584c>
- <https://github.com/vllm-project/vllm/commit/4a0f7888a3f0de1d460d90f43b8f3e1826b68dbb>
- <https://github.com/vllm-project/vllm/commit/2a777ce26e8315fa503ac5e88b595235d1c2b928>
- <https://github.com/vllm-project/vllm/commit/42dbe4578c7bbeceadc28bd8c6a3826949163f5c>
- <https://github.com/vllm-project/vllm/commit/8b847d4a22182c8b5b3cbc9576126e0e71dcad92>
- <https://github.com/vllm-project/vllm/commit/711edaf0d089a15df5fa2b99248c516e53929bd2>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `continuous-batching` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-event-loop-normal`：SGLang `python/sglang/srt/managers/scheduler.py:L1939-L1973`（per-iteration loop: ingest -> get_next_batch_to_run -> run -> process result）。
- `sg-next-batch`：SGLang `python/sglang/srt/managers/scheduler.py:L3765-L3917`（merges last prefill into running batch; chooses prefill before decode）。
- `sg-update-running`：SGLang `python/sglang/srt/managers/scheduler.py:L4340-L4377`（filters finished reqs each decode step and retracts if KV full）。
- `vllm-pp-balance`：vLLM-metax `vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L4-L74`（plugin patch hooks upstream scheduler running/waiting allocation loops）。
