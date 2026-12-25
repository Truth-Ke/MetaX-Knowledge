---
type: Concept
title: Radix 前缀树驱逐不变量：叶子堆、锁引用与优先级传播
description: 前缀 KV 树按策略堆只驱逐可驱逐叶子并向上提升父节点，锁引用沿祖先链保护在用前缀，匹配/插入更新访问时间与优先级；附 SGLang 实现。
tags:
- task.design
- task.optimization
- topic.kv_cache
- topic.memory
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: radix-node
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L250-L352
  locator: python/sglang/srt/mem_cache/radix_cache.py#L250-L352
  role: implementation
- key: radix-match
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L364-L448
  locator: python/sglang/srt/mem_cache/radix_cache.py#L364-L448
  role: implementation
- key: radix-helper
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L651-L760
  locator: python/sglang/srt/mem_cache/radix_cache.py#L651-L760
  role: implementation
- key: radix-evict
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L552-L616
  locator: python/sglang/srt/mem_cache/radix_cache.py#L552-L616
  role: implementation
- key: radix-leaf
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L780-L803
  locator: python/sglang/srt/mem_cache/radix_cache.py#L780-L803
  role: implementation
- key: evict-policy
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/evict_policy.py#L10-L100
  locator: python/sglang/srt/mem_cache/evict_policy.py#L10-L100
  role: implementation
aliases:
- Radix 前缀树驱逐
- radix-eviction-invariants
- prefix tree leaf eviction lock ref
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: generic-invariant
  kind: code
  section: 通用不变量
  scope:
    framework: none
    platforms: any
  evidence:
  - radix-evict
  - radix-leaf
  note: 前缀 KV 树只驱逐无锁且没有未驱逐子节点的叶子；锁引用沿祖先链保护在用前缀，最后一个锁引用释放后才重新可驱逐；叶子释放后父节点在无子节点且无锁时按策略堆键重新参与驱逐；策略优先级只决定可驱逐叶子的弹出顺序，不改变只能从叶子向上驱逐的结构约束。
- id: tree-state
  kind: code
  section: 节点状态
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - radix-node
  note: 前缀树节点维护 children/parent/key/value、lock_ref、last_access_time、creation_time、hit_count 与 priority；value 为 None 即 evicted；根节点 priority=-sys.maxsize 且 lock_ref=1，重置时清空 evictable_leaves 与保护/可驱逐计数。
- id: match-insert
  kind: code
  section: 匹配与插入
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - radix-match
  - radix-helper
  note: 匹配按页对齐 key（空或禁用返回空结果），按 token id、extra_key 与 cache_salt 区分命名空间，沿路径刷新 last_access_time；匹配落在某段中间会 split 节点一次暴露边界。插入沿路径取 max 传播 priority，遇到部分重合段会 split 并继承优先级/命中计数；按 inserted_len 排除本请求此前已计入的 token 后再累加 hit_count，新分配段增加 evictable_size 并更新叶子集合。
- id: leaf-eviction
  kind: code
  section: 叶子驱逐
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - radix-evict
  - radix-leaf
  note: evict(num_tokens) 把 evictable_leaves 放入以策略 priority 为键的堆，逐个弹出、释放 KV 段、删除叶子并记录事件；若父节点已无子节点且 lock_ref==0，则把父节点按策略优先级重新入堆，因此驱逐可从叶向根连锁推进，直到达到目标 token 数或堆空。
- id: lock-ref
  kind: code
  section: 锁引用保护
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - radix-evict
  - radix-leaf
  note: 节点仅在未被驱逐、lock_ref==0 且所有非驱逐子节点为空时才属于 evictable_leaves；inc/dec_lock_ref 沿节点到根（不含根）逐级增减 lock_ref，第一次上锁把路径 token 从 evictable_size 移到 protected_size，最后一次解锁移回；上锁/解锁沿途都会更新叶子状态。
- id: policy-order
  kind: code
  section: 策略优先级
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - evict-policy
  note: 驱逐策略实现 get_priority(node)：LRU 用 last_access_time，LFU 用 (hit_count, last_access_time)，FIFO 用 creation_time，MRU/FILO 取负，Priority 用 (priority, last_access_time)，T-LRU 把超预算可丢弃节点置为更早，SLRU 以 hit_count 分保护段；堆是最小堆，优先级小者先驱逐。
---
# Radix 前缀树驱逐不变量：叶子堆、锁引用与优先级传播

## 通用不变量

前缀 KV 树可以抽象为一组通用驱逐不变量：驱逐只发生在当前可驱逐的叶子（无锁且没有未驱逐子节点）；锁引用沿祖先链保护在用的前缀，释放最后一个锁引用后才重新可驱逐；驱逐一个叶子后，若其父节点已无子节点且无锁，父节点按策略优先级重新参与驱逐；策略优先级只决定可驱逐叶子的弹出顺序，不改变“只能从叶子向上驱逐”的结构约束。以下各节是 SGLang v0522 的具体实现，不把实现细节外推为跨平台结论。

## 节点状态

`TreeNode` 保存 `children`、`parent`、`key`、`value`、`lock_ref`、`last_access_time`、`creation_time`、`hit_count` 与 `priority`；`evicted` 属性定义为 `value is None`。`RadixCache.reset()` 创建根节点时把 `priority` 设为 `-sys.maxsize`、`lock_ref=1`，并清空 `evictable_leaves`、`evictable_size_`、`protected_size_`（[radix_cache.py:250-278](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L250-L278)、[radix_cache.py:343-352](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L343-L352)）。`eviction_strategy` 在禁用时退回 `lru`，否则按 `params.eviction_policy.lower()` 构造（[radix_cache.py:288-317](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L288-L317)）。

## 匹配与插入

`match_prefix` 支持由 token id 与 `extra_key` 组成的逻辑命名空间（不同 `extra_key`（如 LoRA/adapter）或 `cache_salt` 不会共享节点），先将 key 按 `page_size` 截断对齐；禁用或空 key 返回空结果。匹配沿树刷新路径节点的 `last_access_time`；若匹配结束在某节点段中间，`_split_node` 会把该节点拆成前缀父节点与剩余子节点，克隆对应 value 片段并继承 `priority`、`hit_count` 与 `lock_ref`（[radix_cache.py:364-417](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L364-L417)、[radix_cache.py:651-700](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L651-L700)）。`insert` 先对 key/value 做分页对齐与截断；`_insert_helper` 沿路径刷新 `last_access_time` 并用 `max(node.priority, priority)` 传播高优先级，遇到部分匹配会 split 并同样继承/抬升优先级；只有当 `total_prefix_length > inserted_len`（或新节点 `total_prefix_length + len(key) > inserted_len`）时才增加 `hit_count`，新尾巴节点把 token 数加入 `evictable_size_` 并更新父子叶状态（[radix_cache.py:428-448](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L428-L448)、[radix_cache.py:705-760](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L705-L760)）。

## 叶子驱逐

`evict(EvictParams(num_tokens))` 先把 `evictable_leaves` 转成 `(strategy.get_priority(node), node)` 的最小堆。循环直到驱逐 token 数达标或堆空：弹出节点 `x`，对其 `value` 调 `free_segment(x.value, start_pos=0)`，累加 `len(x.value)`，`_delete_leaf(x)` 删除父节点对应 child 并从 `evictable_leaves` 移除、更新父节点叶子状态；如果父节点此时没有子节点且 `lock_ref == 0`，将其按当前策略优先级压入堆，因而驱逐会沿无锁分支向上传播；每个节点还记录 KV remove 事件（[radix_cache.py:552-580](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L552-L580)、[radix_cache.py:780-788](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L780-L788)）。

## 锁引用保护

`_update_leaf_status` 决定一个节点是否可驱逐：如果节点已驱逐或 `lock_ref > 0`，从集合移除；如果仍有任一非驱逐子节点，也从集合移除；否则加入 `evictable_leaves`（[radix_cache.py:790-803](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L790-L803)）。`inc_lock_ref(node)` 沿节点到根（不含根）递增每级 `lock_ref`，在 `lock_ref` 从 0 变 1 时把该节点 `len(key)` 从 `evictable_size_` 移到 `protected_size_`；`dec_lock_ref` 方向相反，在从 1 变 0 时移回，并在途中校验节点确实属于本树。锁引用沿祖先链共享，所以锁定一个叶子同时保护其整条前缀路径（[radix_cache.py:582-616](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L582-L616)）。

## 策略优先级

驱逐策略只实现 `get_priority(node)`，堆按返回键升序弹出（[evict_policy.py:10-100](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/evict_policy.py#L10-L100)）：

- `LRUStrategy`：`last_access_time`；`LFUStrategy`：`(hit_count, last_access_time)`；`FIFOStrategy`：`creation_time`；`MRUStrategy`/`FILOStrategy`：取负时间（最近/最新优先）。
- `PriorityStrategy`：`(priority, last_access_time)`，priority 小者先驱逐；T-LRU 把“TEL-safe”可丢弃节点优先级置为 -1 使其先于普通节点；SLRU 用 `(is_protected, last_access_time)` 先驱逐 probation 段。

实现把“热点/共享前缀”与“叶子整段”作为两个正交维度：优先级在插入/拆分时传播并影响堆键，而结构上只允许驱逐无锁叶子，从而既维持树完整性又支持不同替换策略。

## 边界

- 仅静态核对 SGLang dab23465；不同策略（T-LRU/SLRU）的 workload 收益未实测。
- 未展开 UnifiedRadixCache、HiCache 多级树或 SWA/Mamba 混合组件对同一驱逐接口的覆写差异。

## 相关卡

- [前缀缓存与 Radix 树](../../../shared/concepts/kv-cache-state/prefix-cache.md)
- [分页 KV 分配](../../../shared/concepts/kv-cache-state/paged-kv-allocation.md)
- [SGLang 等待队列策略](../../../sglang/guides/queue-policy/priority-policies.md)
- [SGLang 预填充准入](../../../sglang/guides/prefill-admission/admission-gates.md)
