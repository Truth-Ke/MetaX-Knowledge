---
type: Concept
title: Prefix Cache and Radix Tree
description: 前缀缓存与基数树：精确 token 前缀命中条件、节省计算/KV 与哈希碰撞/命名空间风险；SGLang v0522 RadixKey/RadixCache match_prefix/insert/evict/lock_ref 源码定位。
tags:
- task.design
- topic.kv_cache
- topic.attention
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-radix-key
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L59-L145
  locator: python/sglang/srt/mem_cache/radix_cache.py#L59-L145
  role: primary
- key: sglang-radix-hash
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L223-L247
  locator: python/sglang/srt/mem_cache/radix_cache.py#L223-L247
  role: primary
- key: sglang-treenode
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L250-L290
  locator: python/sglang/srt/mem_cache/radix_cache.py#L250-L290
  role: primary
- key: sglang-match
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L364-L460
  locator: python/sglang/srt/mem_cache/radix_cache.py#L364-L460
  role: primary
- key: sglang-evict-lock
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L552-L615
  locator: python/sglang/srt/mem_cache/radix_cache.py#L552-L615
  role: primary
- key: sglang-split
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L651-L700
  locator: python/sglang/srt/mem_cache/radix_cache.py#L651-L700
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/kv_cache.py
  role: evidence
  locator: prefix_cache
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kv-cache-state/prefix-cache.md
  locator: knowledge/generic/mechanisms/kv-cache-state/prefix-cache.md
  role: reference
aliases:
- mechanism.kv-cache-state.prefix-cache
- Prefix caching
- RadixAttention
- block hash cache
- APC
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: prefix-hit-math
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: prefix_cache
  note: 命中节省 FLOPs/KV、精确键维度与哈希碰撞近似；算例由脚本断言。
- id: prefix-sglang-radix
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-radix-key
  - sglang-radix-hash
  - sglang-treenode
  - sglang-match
  - sglang-evict-lock
  - sglang-split
  locator: radix_cache.py:59-145,223-247,250-290,364-460,552-615,651-700
  note: RadixKey 命名空间、TreeNode 锁引用、match/insert/evict/split 实现可定位。
- id: prefix-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: prefix_cache
  note: 陈旧键、命名空间漏项、哈希碰撞、锁保护与容量挤占是边界。
---
## 问题与边界

重复的系统提示、多轮对话前缀、共享 RAG 文档与分支请求会重复计算同一前缀 KV。精确前缀缓存按 token 序列找最长匹配并复用其 KV，跳过对应位置预填充。命中必须**精确**而非语义：除 token 相同外，产生 KV 的模型状态必须相同（权重、适配器 LoRA、多模态输入、租户/引擎 salt、模板版本）。哈希碰撞或遗漏命名空间会复用错误 KV，属于正确性事故而非性能问题。本卡推导节省与碰撞边界并定位 SGLang v0522 基数树实现。

## 第一性原理与公式

命中 \(h\) 个 token 节省该前缀的注意力+MLP 预填充约 \(2P_{model}h\) FLOPs（稠密近似），并省去相应 KV 写入/读取 \(h\cdot KV_{token}\)。未命中则需计算并插入满块。缓存容量与活跃 KV 竞争：命中率 \(H_{rate}\) 与并发之间存在权衡。键的正确性要求：

\[
K=\mathrm{identity}(tokens_{prefix}, weights,\ adapter,\ mm,\ salt,\ template)
\]

仅用固定宽度哈希作唯一索引在块数很大时可能出现碰撞：若用 \(b\)-bit 哈希且未比较原文，\(n\) 个块的碰撞概率近似

\[
P_{coll}\approx 1-\exp\!\left(-\frac{n(n-1)}{2\cdot 2^b}\right)
\]

因此实现必须在哈希命中后比较 token/完整键，或直接以 token id 精确匹配。命名空间 `extra_key`/`cache_salt` 必须参与匹配，否则不同适配器/租户可共享前缀。

## 数值算例

重复提示 4096 token，命中前 2048（50%）：7B 模型节省 FLOPs \(2\times7e9\times2048=28.672\times10^{12}\)，假设 300 TFLOP/s 约 95.57 ms；KV 节省 \(2048\times128\text{ KiB}=256\) MiB。若仅用未校验的 64 位哈希且 \(n=10^9\) 个块，碰撞概率约 2.67%（生日近似）——说明精确 token 比较或足够宽的键不可省略。若 LoRA/`cache_salt` 不同，即便 token 完全相同命中也为 0。数值由 `kv_cache.py::prefix_cache` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `RadixKey` 含 `token_ids`、`extra_key`（适配器/LoRA 命名空间）、`cache_salt`（引擎/salt 命名空间）、`is_bigram` 与 `limit`；两个键比较要求 `extra_key` 与 `cache_salt` 匹配，否则报错/不共享：`python/sglang/srt/mem_cache/radix_cache.py:59-145`。`hash_value` 将 `(extra_key, cache_salt)` 并入键：`python/sglang/srt/mem_cache/radix_cache.py:223-247`。
- `TreeNode` 含 children/parent、`lock_ref`、`priority` 等；`RadixCache.match_prefix` 按 token 序列与可选 `extra_key` 匹配，`insert` 插入并按满块切分，`evict` 优先驱逐无锁叶子，`_split_node` 在部分匹配处分裂节点：`python/sglang/srt/mem_cache/radix_cache.py:250-290`、`python/sglang/srt/mem_cache/radix_cache.py:364-460`、`python/sglang/srt/mem_cache/radix_cache.py:552-615`、`python/sglang/srt/mem_cache/radix_cache.py:651-700`。
- `inc_lock_ref`/`dec_lock_ref` 维护在途请求对节点的保护，沿祖先链更新：`python/sglang/srt/mem_cache/radix_cache.py:582-615`。

## 失效模式与反例

- **模型/适配器更新后输出错误**：旧 KV 仍被命中（键漏版本/权重/模板）；更新后重置前缀缓存或更换 salt。
- **重复提示命中率近零**：哈希粒度、块对齐、LoRA/盐或模板不一致；记录每块 extra 键与页对齐。
- **哈希碰撞复用错 KV**：仅哈希未比较 token；实现需精确匹配（SGLang 键含 token_ids 比较）。
- **在途请求的共享前缀被驱逐**：lock_ref 未递增/未沿祖先保护；导致读到已回收页。
- **显存被前缀缓存挤占**：缓存命中率低但缓存占用高；需容量配比、驱逐策略或关闭/salt 隔离。
- **部分匹配/分裂错误**：共享节点拆分后页映射与锁计数未同步；校验 split 路径与租约。

## 未验证项与限制

本卡未运行命中率/性能测试，数值为解析推导；具体命中所省时间取决于前缀长度、后端与内存带宽。哈希碰撞概率为简化生日近似，实际实现可能使用多级哈希/精确比较，不能据此说 SGLang 存在碰撞漏洞。

## 相关概念

- [Paged KV Allocation](paged-kv-allocation.md)
- [Eviction and Admission](eviction-admission.md)
- [KV Lifecycle](kv-lifecycle.md)
- [Semantic Cache](../input-reduction-adjacent/semantic-cache.md)
- [Cache-Aware Routing](../routing-control-plane/cache-aware-routing.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kv-cache-state.prefix-cache`（`knowledge/generic/mechanisms/kv-cache-state/prefix-cache.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
