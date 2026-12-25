---
type: Guide
title: SGLang 预填充准入：请求槽、分块与等待队列扫描顺序
description: 按固定 0522 源码梳理 SGLang prefill 准入的前置门、并发槽位、PrefillAdder 构造与队列扫描收尾边界。
tags:
- task.optimization
- task.implementation
- topic.model_serving
- topic.architecture
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: sched-gates
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L3961-L4017
  locator: python/sglang/srt/managers/scheduler.py#L3961-L4017
  role: implementation
- key: sched-slots
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L3915-L3932
  locator: python/sglang/srt/managers/scheduler.py#L3915-L3932
  role: implementation
- key: sched-adder
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4019-L4081
  locator: python/sglang/srt/managers/scheduler.py#L4019-L4081
  role: implementation
- key: sched-loop
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4083-L4186
  locator: python/sglang/srt/managers/scheduler.py#L4083-L4186
  role: implementation
- key: sched-finish
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4188-L4240
  locator: python/sglang/srt/managers/scheduler.py#L4188-L4240
  role: implementation
aliases:
- SGLang 预填充准入
- sglang-prefill-admission
- prefill admission gates
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: early-gates
  kind: code
  section: 准入前门
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - sched-gates
  note: 当 (batch_is_full 或等待队列为空) 且无 chunked_req 时直接跳过；另外若可分配请求槽 <=0、无 chunked_req 且未启用优先级抢占，也会置 batch_is_full 并返回 None；语法就绪请求先回等待队列；batch_is_full 在优先级抢占或混合 SWA、以及空 batch 时重置。
- id: slot-budget
  kind: code
  section: 请求槽与并发
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - sched-slots
  - sched-loop
  note: 可分配请求数取 PP 微批余量与 req_to_token_pool 可用槽的较小值，再按 beam 宽度折算；PD prefill 模式还把可用槽与已选请求数直接比较。
- id: adder-chunked
  kind: code
  section: 分块与优先级
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - sched-adder
  note: 先 calc_priority；动态分块仅在已有 chunked_req 且 dynamic_chunk_sizer 就绪时覆盖静态 chunked_prefill_size；构造 PrefillAdder 后，chunked_req 先 init_next_round_input，并把 adder.chunked_req_limit 设为 shortest_prefill_chunk_limit(...) 的返回值，再调用 add_chunked_req。
- id: loop-finish
  kind: code
  section: 队列扫描与收尾
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - sched-loop
  - sched-finish
  note: 等待队列依次跳过 LoRA 不允许、pooling 模式不兼容、hicache/lmcache 预取未完成请求；init_next_round_input 后若 hicache storage 的 _prefetch_after_device_hit_loss 为真或 buffer_pipeline.prepare_staged_prefetch 未就绪也跳过；非 CONTINUE 立即 break；空 can_run_list 时重排抢占请求并返回 None；只有单请求 chunked batch 的 contains_last_prefill_chunk 为假。
---
# SGLang 预填充准入：请求槽、分块与等待队列扫描顺序

本卡只描述 `release/v0.5.22`（v0522，提交 `dab23465`）的调度准入路径；所有行号指向该固定提交。

## 准入前门

每轮 prefill 先检查语法队列：`grammar_manager.has_waiting_grammars()` 为真时把就绪语法请求重新加入等待队列（[scheduler.py:3966-3970](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L3966-L3970)）。若启用优先级抢占或混合 SWA，或 running batch 为空，会先复位 `batch_is_full`（[scheduler.py:3972-3978](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L3972-L3978)）。`(batch_is_full 或等待队列为空)` 且 `chunked_req is None` 时直接返回 `None`；`min_free_slots_delayer` 只在没有 `chunked_req` 时延迟新 prefill；若 `get_num_allocatable_reqs` 结果 <= 0 且没有 `chunked_req`、也未启用优先级抢占，则置 `batch_is_full` 并返回 `None`（[scheduler.py:3980-4010](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L3980-L4010)）。

## 请求槽与并发

`get_num_allocatable_reqs` 先算 PP 微批余量 `pp_max_micro_batch_size - running_bs`，再算 `req_to_token_pool.available_size()` 减去 pending beam 成员行，取两者较小值；若传入 beam 宽度，再用 `available // beam_width` 收紧（[scheduler.py:3915-3932](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L3915-L3932)）。扫描等待队列时，已选请求数达到该上限或达到 `req_to_token_pool.available_size()`（仅 `DisaggregationMode.PREFILL` 额外检查，因为预分配/传输队列也占槽）就把 `batch_is_full` 置真；此时若未启用优先级抢占或 `adder.preempt_to_schedule(req)` 失败则停止准入（[scheduler.py:4101-4121](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4101-L4121)）。

## 分块与优先级

进入 prefill 前先调用 `policy.calc_priority(waiting_queue, running_batch, processed_tokens=processed_tokens_counter)`（[scheduler.py:4012-4017](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4012-L4017)）。若已有 `chunked_req` 且 `dynamic_chunk_sizer` 存在，则用 `prefix_len` 预测本步 `chunked_prefill_size`，预测失败保留静态值（[scheduler.py:4025-4031](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4025-L4031)）。`PrefillAdder` 由 `get_prefill_adder_class()` 构造，参数包括页大小、前缀树、KV 分配器、running batch、`new_token_ratio_tracker.current`、`max_prefill_tokens`、当前分块大小、混合分块占用（`running_bs if is_mixed_chunk else 0`）、抢占阈值、`max_prefill_bs`、`max_running_requests`、`prefill_max_requests`、`prefill_delayer_single_pass`、`dllm_config`、`waiting_queue_len` 与 `prefill_tile_block_m`（取 `attn_backend.extend_attention_block_m`，缺失时回退 64）（[scheduler.py:4035-4058](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4035-L4058)）。构造后若有 chunked 请求，先 `init_next_round_input()`，再把 `adder.chunked_req_limit` 设为 `policy.shortest_prefill_chunk_limit(...)` 的返回值，最后调用 `adder.add_chunked_req`（[scheduler.py:4060-4068](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4060-L4068)）。

## 队列扫描与收尾

等待队列按顺序扫描：LoRA 调度检查失败或 pooling 模式（`token_indices_to_pool` 是否为空）与首请求不一致时跳过；启用 hicache storage/lmcache 且 `check_prefetch_progress` 未完成的请求也跳过；通过后先 `init_next_round_input(tree_cache)`，随后在 hicache storage 路径中若 `_prefetch_after_device_hit_loss(req)` 为真则跳过，若存在 `buffer_pipeline` 且 `prepare_staged_prefetch(req)` 未就绪也跳过，最后才调用 `adder.add_one_req(...)`（[scheduler.py:4088-4157](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4088-L4157)）。返回非 `CONTINUE` 即 break：`NO_TOKEN` 根据 `can_run_list` 与 running batch 是否非空设置 `batch_is_full`；未成功加入的请求清理延迟 Mamba COW/clear 标记，并在非 session 情况下释放新分配的 Mamba 槽（[scheduler.py:4162-4183](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4162-L4183)）。收尾阶段若 `can_run_list` 为空，会把 `preempt_list` 放回等待队列后返回 `None`；否则从等待队列移除已准入请求、归还抢占请求、更新 `new_chunked_req` 并累加 `inflight_middle_chunks`，创建 `ScheduleBatch` 且设置 `contains_last_prefill_chunk = (chunked_req is None or len(can_run_list) != 1)`（[scheduler.py:4188-4240](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4188-L4240)）。

## 边界

- 仅阅读固定提交 dab23465 的静态源码，未在 MACA 上运行，也不代表硬件实测。
- 未展开 PrefillAdder 内部按页/token 计费与 prefill_delayer 状态机，需与相关契约卡交叉核对。

## 相关卡

- [分块预填充](../../../shared/concepts/scheduling/chunked-prefill.md)
- [抢占与重算](../../../shared/concepts/scheduling/preemption.md)
- [等待队列策略](../queue-policy/priority-policies.md)
- [KV 预算与容量](../kv-capacity/kv-budget.md)
- [动态分块二次模型](../../../shared/concepts/dynamic-chunk-sizing/quadratic-model.md)
