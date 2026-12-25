---
type: Concept
title: Eviction and Admission
description: KV 驱逐与准入：LRU/LFU/FIFO/MRU/FILO/priority/TLRU/SLRU 优先级语义、锁引用与可驱逐叶节点、低水位准入与容量守恒；SGLang v0522 evict_policy 与 radix_cache evict 源码定位。
tags:
- task.design
- topic.kv_cache
- topic.memory
- task.optimization
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-evict-policy
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/evict_policy.py#L10-L100
  locator: python/sglang/srt/mem_cache/evict_policy.py#L10-L100
  role: primary
- key: sglang-evict-args
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/memory.py#L25-L60
  locator: python/sglang/srt/arg_groups/fields/memory.py#L25-L60
  role: primary
- key: sglang-evict-choices
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/choices.py#L187-L187
  locator: python/sglang/srt/arg_groups/choices.py#L187-L187
  role: primary
- key: sglang-radix-node
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L250-L290
  locator: python/sglang/srt/mem_cache/radix_cache.py#L250-L290
  role: primary
- key: sglang-radix-evict
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L552-L615
  locator: python/sglang/srt/mem_cache/radix_cache.py#L552-L615
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/kv_cache.py
  role: evidence
  locator: eviction_admission
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kv-cache-state/eviction-admission.md
  locator: knowledge/generic/mechanisms/kv-cache-state/eviction-admission.md
  role: reference
aliases:
- mechanism.kv-cache-state.eviction
- Cache eviction
- admission control
- retention
- LRU/SLRU/TLRU
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: evict-semantics
  kind: doc
  section: 第一性原理与不变量
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: eviction_admission
  note: 锁定/叶节点可驱逐条件、容量守恒、策略打分与准入低水位；小 trace 算例由脚本核对。
- id: evict-sglang-policy
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-evict-policy
  - sglang-evict-args
  - sglang-evict-choices
  locator: evict_policy.py:10-100; fields/memory.py:25-60; choices.py:187
  note: 各驱逐策略类、默认 lru 与策略配置、可选值清单可定位。
- id: evict-sglang-loop
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-radix-node
  - sglang-radix-evict
  locator: radix_cache.py:250-290; radix_cache.py:552-615
  note: TreeNode 的 lock_ref/priority 字段与基于堆的 evict 循环可定位。
- id: evict-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: eviction_admission
  note: 扫描污染、LFU 僵化、配置错配与低水位抖动。
---
## 问题与边界

活跃请求与新到达的预填充共享同一个 KV 池；当空闲页不足时必须驱逐前缀缓存中未被锁定的页或拒绝/排队新请求。驱逐策略决定哪些可复用前缀被牺牲：只看最近使用的时间局部性（LRU）对一次性扫描污染脆弱；频次（LFU）会积累历史热点；优先级/SLRU/TLRU 试图分离保护段与试用段。本卡给出可驱逐条件、策略语义、准入水位与反例，并定位 SGLang v0522 实现。

## 第一性原理与不变量

- **可驱逐条件**：节点必须 `lock_ref == 0` 且为叶节点（或无活跃子节点可回收）；正在解码/传输/被其他请求引用的前缀不可驱逐。释放一个子树时按叶到根折叠，只有父节点也变为无锁叶时才重新进入候选堆。
- **容量守恒**：`free = total - active - locked_prefix - evictable_prefix - reserved`。准入需要 `need <= free` 或提前驱逐足够页；若仍不足则排队或抢占活跃请求。
- **策略是对节点的打分函数** \(s(n)\)，堆按最小/最大优先顺序弹出，直到释放达到请求的 token 数。策略只决定顺序，不改变锁语义。
- **准入控制**：低水位（low watermark）避免池长期贴边导致每步都触发驱逐；大请求可先驱逐/拒绝，防止小请求饿死或工作集抖动。

常见策略语义：

- LRU：按最后访问时间，最久未用先出。LFU：按访问次数，最小先出；旧热点难淘汰。FIFO/FILO：按插入顺序/反向插入。MRU：优先淘汰最近使用，适合 "循环扫描大于容量" 的工作负载但会破坏时间局部性。priority：数值低/高按实现约定优先；SGLang 将节点 `priority` 纳入优先级。SLRU：分为 protected 与 probation 段，试用段命中达阈值晋升，保护段满时降级。TLRU：时间感知 LRU，结合阈值与分支历史长度估算淘汰收益。

## 数值算例

容量 2，访问序列 `A B A C A B D A B C`：标准 LRU 仅命中 2 次（A 在位置 3、5 后被后续扫描冲掉）；LFU（同频次按插入顺序打破平局）命中 3 次（A 保留更久）；SLRU（保护段容量 1、试用段容量 2、命中 2 次晋升）命中 5 次。该例说明策略收益依赖访问模式而非单调优劣；序列改变时 LRU 可反超。准入：空闲 10 页、低水位 2、请求 4 页时 `evictions=max(0, 4-(10-2))=0`；空闲仅 3 页时需先腾出 3 页才满足低水位。数值由 `kv_cache.py::eviction_admission` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 策略实现：`python/sglang/srt/mem_cache/evict_policy.py:10-100` 定义 `EvictionStrategy` 及 `LRUStrategy`（last_access_time）、`LFUStrategy`（(hit_count, last_access_time)）、`FIFOStrategy`（creation_time）、`MRUStrategy`/`FILOStrategy`（负时间）、`PriorityStrategy`（低 priority 先出，同优先级按 LRU）、`TLRUStrategy`（按历史长度/下一提示估计给出 TEL-safe 标记）与 `SLRUStrategy`（按 hit_count 是否达到 `protected_threshold` 分保护/试用段，段内 LRU）；各策略暴露 `get_priority(node)` 供堆比较。
- 配置项：`python/sglang/srt/arg_groups/fields/memory.py:25-60` 定义 `radix_eviction_policy`（默认 `lru`）与 `radix_eviction_policy_config`（如 SLRU 的 `protected_threshold`、TLRU 的阈值参数）；可选值清单在 `arg_groups/choices.py:187`（`lru|lfu|slru|priority|tlru`）。
- 节点字段：`python/sglang/srt/mem_cache/radix_cache.py:250-290` 的 `TreeNode` 保存 `lock_ref`、`priority` 等字段，并有驱逐相关方法。
- 驱逐循环：`radix_cache.py:552-615` 的 `evict()` 从 `evictable_leaves` 建堆，循环弹出节点释放页，并在父节点成为无锁叶后重新入堆，直到达到 `num_tokens`。

## 失效模式与反例

- **驱逐活跃前缀**：忽略 `lock_ref` 或父节点仍被共享就释放，导致在途请求读到被覆写页。
- **扫描污染**：一次大预填充扫描驱逐全部热点前缀，随后大量重算；可用 SLRU/准入限流/优先级缓解。
- **LFU 历史僵化**：曾经的热点长期占位，工作集转移后命中率下降；需老化或滑动窗口。
- **策略配置错配**：为 `slru`/`tlru` 传入不匹配的 `radix_eviction_policy_config` 会启动失败或退回非预期行为；应核对参数键。
- **低水位过于激进**：水位过高导致常态驱逐与抖动；过低则在突发长请求时集中驱逐/抢占。
- **只驱逐一棵树**：统一缓存中多种组件（Full/SWA/Mamba）各有存储，单组件驱逐后其他组件仍占页，需按组件协调释放。

## 未验证项与限制

本卡未运行真实 trace 回放或 SGLang 调度压测；小例子仅用于展示策略差异，不代表生产命中率。`evict_policy.py` 中 TLRU 等细节以固定提交源码为准，本卡不给出跨硬件性能结论。

## 相关概念

- [Prefix Cache and Radix Tree](prefix-cache.md)
- [KV Lifecycle](kv-lifecycle.md)
- [Cache Offload and Tiering](cache-offload-tiering.md)
- [Paged KV Allocation](paged-kv-allocation.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kv-cache-state.eviction-admission`（`knowledge/generic/mechanisms/kv-cache-state/eviction-admission.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
