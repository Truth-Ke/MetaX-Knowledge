---
type: Concept
title: Paged KV Allocation
description: 分页 KV 分配：连续预留 vs 分页容量、尾部碎片与块表间接寻址；SGLang v0522 PagedTokenToKVPoolAllocator、页对齐分配、请求槽写入与分配接口源码定位。
tags:
- task.design
- topic.kv_cache
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-alloc-base
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/allocator/base.py#L41-L60
  locator: python/sglang/srt/mem_cache/allocator/base.py#L41-L60
  role: primary
- key: sglang-alloc-free
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/allocator/base.py#L181-L225
  locator: python/sglang/srt/mem_cache/allocator/base.py#L181-L225
  role: primary
- key: sglang-alloc-page
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/allocator/base.py#L252-L310
  locator: python/sglang/srt/mem_cache/allocator/base.py#L252-L310
  role: primary
- key: sglang-paged-alloc
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/allocator/paged.py#L136-L200
  locator: python/sglang/srt/mem_cache/allocator/paged.py#L136-L200
  role: primary
- key: sglang-assign
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/allocation.py#L685-L730
  locator: python/sglang/srt/mem_cache/allocation.py#L685-L730
  role: primary
- key: sglang-reqpool
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool.py#L375-L470
  locator: python/sglang/srt/mem_cache/memory_pool.py#L375-L470
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/kv_cache.py
  role: evidence
  locator: paged_kv_allocation
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kv-cache-state/paged-kv-allocation.md
  locator: knowledge/generic/mechanisms/kv-cache-state/paged-kv-allocation.md
  role: reference
aliases:
- mechanism.kv-cache-state.paged-kv
- PagedAttention
- block allocator
- page allocator
- block table
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: paged-capacity-frag
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: paged_kv_allocation
  note: KV 字节、连续 vs 分页容量、尾页碎片与块表间接寻址；算例由脚本断言。
- id: paged-sglang-allocator
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-alloc-base
  - sglang-alloc-free
  - sglang-alloc-page
  - sglang-paged-alloc
  - sglang-assign
  - sglang-reqpool
  locator: allocator/base.py:41-60,181-225,252-310; allocator/paged.py:136-200; allocation.py:685-730; memory_pool.py:375-470
  note: 页大小/空闲页管理、分页分配与 req_to_token 写入路径可定位。
- id: paged-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: paged_kv_allocation
  note: 页释放竞态、块表越界、页大小权衡与后端约束是边界。
---
## 问题与边界

连续预留按 `batch × max_model_len × KV_token` 付费，长上下文/高并发下迅速耗尽显存；分页按 `ceil(len/block_size)` 个块分配，外部碎片为零、每请求最多浪费一个尾页，但引入块表间接寻址与每步读表/写槽开销。页越大，块表越小但尾部浪费与不可共享粒度越大；页越小越省尾页但表更大、后端可能要求特定页大小（如 64）。本卡给出容量/碎片/间接寻址公式与 SGLang v0522 实现定位。

## 第一性原理与公式

\[
KV_{token}^{dense}=2 L H_{kv} D b,\qquad KV_{token}^{MLA}=L(D_c+D_{rope})b
\]

连续：\(Bytes_{contig}=B_{batch}\cdot L_{max}\cdot KV_{token}\)。分页（页大小 \(P\) token）：

\[
Bytes_{paged}=\sum_{r=1}^{B} \left\lceil\frac{len_r}{P}\right\rceil P\cdot KV_{token}
\]

单请求尾部浪费 \(\in[0,P-1]\)，比例最多 \((P-1)/len\)；外部碎片 0，因为任何空闲页可分配给任何请求。间接寻址：每请求块表长度 \(\lceil len/P\rceil\)，注意力每步读取块表（或由 GPU kernel 间接 gather）；每 token 写需槽映射 `req_to_token[req, pos] -> slot`。表项开销随 \(1/P\) 下降，但内核按页/对齐读取的粒度成本上升。

## 数值算例

批 32、最大长度 8192、每 token 128 KiB：连续预留 \(32\times8192\times128\text{ KiB}=32\) GiB。若平均实际长度 1000、页大小 16：每请求 \( \lceil1000/16\rceil=63\) 页 → 1008 token，占用 \(32\times1008\times128\text{ KiB}=3.9375\) GiB，尾页浪费 \(8/1008=0.794\%\)；每请求块表 63 项，批共 2016 项。对齐长度 1024 时 64 页无浪费。可见分页把容量从"按最大长度预留"降为"按实际长度+尾页"。数值由 `kv_cache.py::paged_kv_allocation` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 分配器基类 `BaseTokenToKVPoolAllocator` 定义 `page_size`、`free_pages`/`release_pages`、`alloc`/`free`、`available_size()`（按页数×page_size 计算）与页对齐检查：`python/sglang/srt/mem_cache/allocator/base.py:41-60`、`python/sglang/srt/mem_cache/allocator/base.py:181-225`、`python/sglang/srt/mem_cache/allocator/base.py:252-310`。
- 分页分配器 `PagedTokenToKVPoolAllocator`：按 `num_pages` 从空闲页切片分配，支持批量/staged 页与合并排序空闲页：`python/sglang/srt/mem_cache/allocator/paged.py:136-200`、`python/sglang/srt/mem_cache/allocator/paged.py:171-177`。
- 请求槽写入 `assign_req_to_token_pool` 将分配结果写入 `req_to_token` 表：`python/sglang/srt/mem_cache/allocation.py:685-730`。
- 请求槽池（含第 0 padding 行）：`python/sglang/srt/mem_cache/memory_pool.py:375-470`。

## 失效模式与反例

- **"No free blocks" 但 HBM 看似有空**：水位/预留或连接器占用未计入；比较 `get_num_free_blocks` 与用量。
- **抢占后输出垃圾**：页在在途步读取时被释放；释放需跟随前向完成或拒绝草稿回滚。
- **前缀命中退化**：页边界/对齐或 `extra_key` 不一致；检查页对齐与前缀匹配粒度。
- **块表越界/错读**：块表宽或 slot 映射组不匹配；dump 表行与计算 slot。
- **页过大浪费短请求**：短请求尾页比例高；减小 page_size 或使用页交错/共享；但过小增加表与内核开销。
- **后端页约束冲突**：如 FlashMLA/DSA indexer 要求 64；容量/内核须共同选页大小。

## 未验证项与限制

本卡未运行分配/碎片基准，数值为解析推导；页大小还受注意力后端、共享内存布局与传输对齐约束，实际最优需按工作负载分布与后端要求选择。旧 Wiki 中部分行号已漂移，以本卡固定提交定位为准。

## 相关概念

- [Request KV Lifecycle](kv-lifecycle.md)
- [Prefix Cache and Radix Tree](prefix-cache.md)
- [KV Layout and Addressing](kv-layout-addressing.md)
- [Memory Hierarchy](../memory-hierarchy.md)
- [KV Quantization](kv-quantization.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kv-cache-state.paged-kv`（`knowledge/generic/mechanisms/kv-cache-state/paged-kv-allocation.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
