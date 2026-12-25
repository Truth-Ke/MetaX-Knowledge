---
type: Concept
title: SGLang LoRA Drainer：适配器饥饿检测、排空与调度门
description: 按固定 0522 源码说明 LoRA Drainer 的启用条件、适配器统计、饥饿排空选择与 can_schedule 容忍度边界。
tags:
- task.design
- task.optimization
- topic.model_serving
- topic.architecture
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: drainer-init
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L2301-L2308
  locator: python/sglang/srt/managers/scheduler.py#L2301-L2308
  role: implementation
- key: drainer-call
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4070-L4090
  locator: python/sglang/srt/managers/scheduler.py#L4070-L4090
  role: implementation
- key: drainer-gate
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4299-L4325
  locator: python/sglang/srt/managers/scheduler.py#L4299-L4325
  role: implementation
- key: drainer-stats
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/lora_drainer.py#L25-L99
  locator: python/sglang/srt/lora/lora_drainer.py#L25-L99
  role: implementation
- key: drainer-drain
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/lora_drainer.py#L101-L175
  locator: python/sglang/srt/lora/lora_drainer.py#L101-L175
  role: implementation
- key: drainer-can
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/lora_drainer.py#L176-L191
  locator: python/sglang/srt/lora/lora_drainer.py#L176-L191
  role: implementation
aliases:
- SGLang LoRA Drainer
- sglang-lora-drainer
- LoRA 适配器排空
platforms:
- any
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: enable-threshold
  kind: code
  section: 启用与统计
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - drainer-init
  - drainer-call
  - drainer-stats
  note: 仅当 lora_drain_wait_threshold > 0 时创建 LoRADrainer(max_loras_per_batch, threshold)；每轮 prefill 准入前用 waiting_queue 与 running_batch.reqs 更新统计；AdapterStats 统计等待数、最大等待时间、运行请求最大剩余 token（重置统计字段不清除 is_draining_for）。
- id: starvation-drain
  kind: code
  section: 饥饿与排空
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - drainer-stats
  - drainer-drain
  note: is_starving 要求 max_wait_time_secs > threshold 且有等待请求；只有 running 适配器数量达到 max_loras_per_batch 才开始排空；未在排空的饥饿适配器按等待时间降序，选择 max_remaining_tokens 最小的可排空运行适配器标记 is_draining_for；当该被排空运行适配器在 running 请求中消失后清除其 is_draining_for。
- id: schedule-gate
  kind: code
  section: 调度门
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - drainer-gate
  - drainer-can
  note: 仅当 lora_drainer 存在时 can_schedule_lora_req 先过 lora_drainer.can_schedule：未排空的适配器直接允许，排空中的适配器只允许 max_new_tokens <= max_remaining_tokens * 1.2；随后若适配器已在 running_loras 直接允许，否则按 overlap loading 或 validate_lora_batch 检查。
---
# SGLang LoRA Drainer：适配器饥饿检测、排空与调度门

## 启用与统计

`init_lora_drainer` 只在 `get_lora().lora_drain_wait_threshold > 0.0` 时创建 `LoRADrainer(max_loras_per_batch, lora_drain_wait_threshold)`，否则 `lora_drainer=None`（[scheduler.py:2301-2308](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L2301-L2308)）。在 prefill 准入中，先由 running batch 中未完成请求和 `adder.can_run_list` 收集 `running_loras`，再调用 `lora_drainer.update_draining_state(waiting_queue, running_batch.reqs)`（[scheduler.py:4070-4081](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4070-L4081)）。`update_draining_state` 每轮重置每个适配器的 `AdapterStats` 统计字段（不清除 `is_draining_for`）：等待队列统计 `num_waiting_reqs` 与 `max_wait_time_secs`，运行请求统计 `max_remaining_tokens = max(max_new_tokens - len(output_ids))`（[lora_drainer.py:25-99](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/lora_drainer.py#L25-L99)）。

## 饥饿与排空

`is_starving` 定义为 `max_wait_time_secs > drain_wait_threshold and num_waiting_reqs > 0`。`_update_draining_loras` 发现当前运行的不同适配器数量小于 `max_loras_per_batch` 时直接返回，不做排空；否则收集饥饿适配器并排除已经有人为其排空的适配器，按等待时间降序为每个新饥饿适配器选择 `max_remaining_tokens` 最小的可排空运行适配器，标记 `is_draining_for = starving_adapter`（[lora_drainer.py:40-44](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/lora_drainer.py#L40-L44)、[lora_drainer.py:101-159](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/lora_drainer.py#L101-L159)）。`_update_fully_drained_loras` 在某个被标记排空的适配器已无运行请求时清除其 `is_draining_for`（[lora_drainer.py:160-175](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/lora_drainer.py#L160-L175)）。

## 调度门

`can_schedule` 对未处于排空状态的适配器直接返回 True；若适配器正在为别人排空，则仅当 `req.sampling_params.max_new_tokens <= stats.max_remaining_tokens * DRAIN_SCHEDULE_TOLERANCE`（常量 `DRAIN_SCHEDULE_TOLERANCE = 1.2`）时允许调度（[lora_drainer.py:25](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/lora_drainer.py#L25-L25)、[lora_drainer.py:176-191](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/lora_drainer.py#L176-L191)）。完整门控 `can_schedule_lora_req` 在 `lora_drainer` 存在时先过 `can_schedule` 检查，再放行已在 `running_loras` 中的适配器；新适配器在开启 overlap loading 时走 `try_overlap_load_lora`，否则用 `{req.lora_id} | running_loras` 调 `lora_manager.validate_lora_batch`（[scheduler.py:4299-4325](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4299-L4325)）。该门在 prefill 扫描中失败时只 `continue` 跳过当前请求，不终止整个队列（[scheduler.py:4088-4090](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4088-L4090)）。

## 边界

- 仅静态核对 dab23465；未运行 LoRA 多适配器负载，阈值参数默认值未核实。
- 未展开 LoRAOverlapLoader 与 lora_manager.validate_lora_batch 的容量细节。

## 相关卡

- [预填充准入](../../guides/prefill-admission/admission-gates.md)
- [等待队列策略](../../guides/queue-policy/priority-policies.md)
- [连续批处理](../../../shared/concepts/scheduling/continuous-batching.md)
