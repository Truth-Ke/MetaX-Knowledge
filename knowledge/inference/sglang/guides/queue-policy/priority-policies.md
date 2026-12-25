---
type: Guide
title: SGLang 等待队列调度策略：前缀感知、批内去重、HRRN 与短预填充优先
description: 基于固定 0522 源码梳理 CacheAware/CacheAgnostic 策略集合、降级条件、批内前缀去重与 HRRN/最短预填充排序规则。
tags:
- task.design
- task.optimization
- topic.model_serving
- topic.performance
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: policy-enums
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L168-L207
  locator: python/sglang/srt/managers/schedule_policy.py#L168-L207
  role: implementation
- key: policy-dispatch
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L209-L340
  locator: python/sglang/srt/managers/schedule_policy.py#L209-L340
  role: implementation
- key: policy-constants
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L102-L135
  locator: python/sglang/srt/managers/schedule_policy.py#L102-L135
  role: implementation
- key: policy-prefix
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L342-L392
  locator: python/sglang/srt/managers/schedule_policy.py#L342-L392
  role: implementation
- key: policy-shortest
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L394-L434
  locator: python/sglang/srt/managers/schedule_policy.py#L394-L434
  role: implementation
- key: policy-order
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L437-L560
  locator: python/sglang/srt/managers/schedule_policy.py#L437-L560
  role: implementation
aliases:
- SGLang 等待队列策略
- sglang-queue-policy
- LPM HRRN shortest-prefill-first
platforms:
- any
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: policy-set
  kind: code
  section: 策略集合
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - policy-enums
  note: CacheAware 策略为 lpm、dfs-weight、hrrn、shortest-prefill-first；CacheAgnostic 策略为 fcfs、lof、random、routing-key；priority_sign 由 schedule_low_priority_values_first 决定为 +1 或 -1。
- id: policy-switch
  kind: code
  section: 策略切换与降级
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - policy-dispatch
  - policy-constants
  note: lpm/hrrn 在等待队列超过 WAITING_QUEUE_PREFIX_MATCH_MAX=128 时降级为 FCFS，此时因 calc_priority 检查 self.policy==FCFS，降级路径只做 pass 不执行优先级+到达时间排序；前缀树禁用时 CacheAware 策略退回 FCFS，shortest-prefill-first 抛 ValueError 但被 except ValueError 捕获后重抛为 Unknown schedule_policy；LOF 按 max_new_tokens 降序，启用优先级调度时先按优先级。
- id: prefix-dedup
  kind: code
  section: 批内前缀去重
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - policy-constants
  - policy-prefix
  note: 只有 prefix_len<=32 的请求进入模拟等待队列前缀树匹配；若批内匹配 device_prefix_len>=32 则标记 temporary_deprioritized，否则把其 key 插入模拟树；每轮 CacheAware calc_priority 重置模拟树；_touch_waiting_prefixes 仅在非 CacheAware、非 decode、SGLANG_ENABLE_WAITING_PREFIX_REFRESH 开启、LRU、不支持 fast-match 且支持 prefix sharing 时运行，每 32 次调用按逆序 touch 前 128 个等待请求前缀（计数器先判断再递增，首次调用即触发）。
- id: shortest-hrrn
  kind: code
  section: 短预填充与 HRRN
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - policy-shortest
  - policy-order
  note: shortest-prefill-first 以未缓存工作 max(1,input+output-matched) 升序并延迟重复前缀；shortest_prefill_chunk_limit 仅在策略匹配且 budget>=2*page_size 时生效，remaining 按 full_untruncated_fill_ids-prefix_len 计算，遇到 work>=remaining 或 reserved+charge>budget-page_size 即停（预留一页边界），返回页对齐预算，无保留返回 None；HRRN 用 processed_tokens aging：uncached=max(0, len(origin_input_ids)-matched)（不含 output_ids），waited_tokens=max(0, processed_tokens-arrival_processed_tokens)，uncached<=0 立即排前，ratio_delta=waited_tokens/uncached，temporary_deprioritized 排后。
---
# SGLang 等待队列调度策略：前缀感知、批内去重、HRRN 与短预填充优先

## 策略集合

`CacheAwarePolicy` 包含 `lpm`（最长前缀匹配）、`dfs-weight`（树深度优先权重）、`hrrn`（基于 token 处理进度的 aging）和 `shortest-prefill-first`；`CacheAgnosticPolicy` 包含 `fcfs`、`lof`（longest output first）、`random`、`routing-key`（按 running batch 中 routing key 频次）（[schedule_policy.py:168-184](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L168-L184)）。初始化时 `priority_sign` 由 `schedule_low_priority_values_first` 决定为 `1` 或 `-1`，并创建只用于批内前缀检查的模拟 `RadixCache`（[schedule_policy.py:189-207](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L189-L207)）。

## 策略切换与降级

`_determine_active_policy` 在策略为 `lpm` 或 `hrrn` 且等待队列长度超过 `WAITING_QUEUE_PREFIX_MATCH_MAX = 128` 时，退回 `FCFS`，避免大队列前缀匹配开销（[schedule_policy.py:102-135](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L102-L135)、[schedule_policy.py:300-311](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L300-L311)）。构造时 `_validate_and_adjust_policy` 若发现 `tree_cache.disable` 为真：`shortest-prefill-first` 抛出的 ValueError 会被外层 `except ValueError` 捕获并重抛为 `Unknown schedule_policy`，其它 CacheAware 策略退回 FCFS；未知字符串也抛 ValueError；`lpm`/`hrrn` 在队列超过 128 时由 `_determine_active_policy` 降级为 FCFS，但 `calc_priority` 用 `self.policy == FCFS` 判断，降级路径不走优先级+到达时间排序（[schedule_policy.py:300-340](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L300-L340)、[schedule_policy.py:227-231](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L227-L231)）。FCFS 在启用优先级调度时按 `(priority*priority_sign, wait_queue_entry_time)` 排序；LOF 按 `-max_new_tokens` 排序（启用优先级调度时优先级优先）；RANDOM 直接 shuffle；ROUTING_KEY 按 running batch 中同名 routing key 出现次数降序（[schedule_policy.py:227-274](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L227-L274)、[schedule_policy.py:500-560](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L500-L560)）。

## 批内前缀去重

`calc_priority` 对 CacheAware 策略调用 `_compute_prefix_matches`，每轮先 `reset()` 模拟等待队列树。遍历等待队列时，先对真实 `tree_cache` 做 `match_kv_cache`；仅当请求 `prefix_len <= IN_BATCH_PREFIX_CACHING_CHECK_THRESHOLD`（默认 32）时，再匹配模拟等待队列树：若 `device_prefix_len >= IN_BATCH_PREFIX_CACHING_DEPRIORITIZE_THRESHOLD`（默认 32）则把 `rid` 加入 `temporary_deprioritized`（暂缓重复前缀请求以提升缓存命中），否则把该请求 key 插入模拟树；`SGLANG_RADIX_FORCE_MISS` 打开时可把匹配结果强制归零（[schedule_policy.py:102-115](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L102-L115)、[schedule_policy.py:342-392](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L342-L392)）。非 CacheAware 策略在支持快速前缀匹配且非 decode 段时也会匹配真实前缀以更新负载快照；`_touch_waiting_prefixes` 仅在非 CacheAware、非 decode、`SGLANG_ENABLE_WAITING_PREFIX_REFRESH` 开启、LRU、不支持 fast-match 且支持 prefix sharing 时运行，每 32 次调用按逆序 touch 前 128 个等待请求前缀；计数器先判断 `call%32==0` 再递增，因此首次调用就触发（[schedule_policy.py:217-225](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L217-L225)、[schedule_policy.py:278-298](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L278-L298)）。

## 短预填充与 HRRN

`shortest_prefill_first` 的排序键为 `(是否 temporary_deprioritized, shortest_prefill_work, wait_queue_entry_time)`，其中工作量为 `max(1, len(origin_input_ids)+len(output_ids)-num_matched_prefix_tokens)`（[schedule_policy.py:394-412](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L394-L412)）。`shortest_prefill_chunk_limit` 只对 `shortest-prefill-first` 且 `budget >= 2*page_size` 生效：以 `remaining = len(full_untruncated_fill_ids) - prefix_len` 为当前剩余 chunk，按页向上取整计算更短等待请求的保留 token；遇到 `work >= remaining` 或 `reserved + charge > budget - page_size`（预留一页边界）即停，最后返回 `(budget - reserved) // page_size * page_size`；无保留则返回 `None`（[schedule_policy.py:414-434](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L414-L434)）。HRRN 使用 `uncached = max(0, len(origin_input_ids) - num_matched_prefix_tokens)`（不含 `output_ids`），`waited_tokens = max(0, processed_tokens - arrival_processed_tokens)`，以 `ratio_delta = waited_tokens / uncached` 的负值排序；`uncached <= 0` 的请求立即排前，`temporary_deprioritized` 请求以正无穷排后（[schedule_policy.py:449-489](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L449-L489)）。

## 边界

- 仅静态核对 dab23465；未做负载实验，策略收益与尾延迟未实测。
- 未验证 waiting_queue_radix_tree 与统一前缀缓存树在特殊 extra_key/cache_salt 下的组合行为。

## 相关卡

- [预填充准入](../prefill-admission/admission-gates.md)
- [Radix 前缀树驱逐不变量](../../../shared/concepts/radix-eviction/leaf-eviction.md)
- [连续批处理](../../../shared/concepts/scheduling/continuous-batching.md)
- [调度策略](../../../shared/concepts/scheduling/scheduling-policies.md)
