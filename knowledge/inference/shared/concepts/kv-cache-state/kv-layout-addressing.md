---
type: Concept
title: KV Layout and Addressing
description: KV 布局与寻址：逻辑 [L,B,H,N,C] 与 NHD/HND 地址、页连续性/连续段与块表寻址；SGLang v0522 layout 选择、索引翻译空间与 transfer 索引翻译源码定位。
tags:
- task.design
- topic.kv_cache
- topic.data_movement
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-layout
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool.py#L2245-L2325
  locator: python/sglang/srt/mem_cache/memory_pool.py#L2245-L2325
  role: primary
- key: sglang-translator
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_index_translator.py#L27-L115
  locator: python/sglang/srt/mem_cache/kv_index_translator.py#L27-L115
  role: primary
- key: sglang-alloc-translate
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/allocator/base.py#L224-L235
  locator: python/sglang/srt/mem_cache/allocator/base.py#L224-L235
  role: primary
- key: sglang-alloc-page
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/allocator/base.py#L252-L310
  locator: python/sglang/srt/mem_cache/allocator/base.py#L252-L310
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/kv_cache.py
  role: evidence
  locator: kv_layout_addressing
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kv-cache-state/kv-layout-addressing.md
  locator: knowledge/generic/mechanisms/kv-cache-state/kv-layout-addressing.md
  role: reference
aliases:
- mechanism.kv-cache-state.layout
- NHD/HND
- page-major layout
- block table addressing
- slot mapping
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: layout-address-formula
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: kv_layout_addressing
  note: NHD/HND 地址、连续段与页字节公式；算例由脚本断言。
- id: layout-sglang-translator
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-layout
  - sglang-translator
  - sglang-alloc-translate
  - sglang-alloc-page
  locator: memory_pool.py:2245-2325; kv_index_translator.py:27-115; allocator/base.py:224-235,252-310
  note: 布局选择、子池索引翻译空间与页对齐分配可定位。
- id: layout-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: kv_layout_addressing
  note: 块表/翻译错位、布局不匹配、连续段过短与页对齐约束是边界。
---
## 问题与边界

同样的逻辑 KV 可按不同物理布局存储与寻址：NHD（页内 token-major）、HND（head-major，把 page/head 折叠进分页索引）、硬件专用 5D 等。布局决定内层连续段长度（合并访存/向量化/大块拷贝效率）、页是否可作为单一拷贝描述符、以及连接器传输字节。地址/布局与内核假设不一致会导致正确 prefill 但 decode 垃圾、传输拷贝错字节、带宽远低峰值。本卡给出逻辑张量/地址/连续段公式与 SGLang v0522 布局、索引翻译源码定位。

## 第一性原理与公式

逻辑 KV 形状 \([L,B,H,N,C]\)：层、页、KV 头、每页 token、内容字节。物理布局是轴排列：

- NHD：\([L,B,N,H,C]\)，同一 token 的 H 个头连续。
- HND：\([L,B,H,N,C]\)，同一 head 在页内 N 个 token 连续；要求 `(size+page_size)%page_size==0`。
- 元素 `(l, blk, h, off)` 偏移：
\[
off_{NHD}=((((lB+blk)N+off)H+h)C),\quad off_{HND}=((((lB+blk)H+h)N+off)C)
\]
连续段（内层 C 固定时）：NHD 单 token 连续 \(H\cdot C\) 字节；HND 单 head 整页连续 \(N\cdot C\) 字节。页总字节 \(N\cdot H\cdot C\)。块表 `req_to_token[req,pos]` 把逻辑位置映射到物理槽/页 id；页 id 经页大小换算物理基址。若用逻辑页交错/分片（DCP/CP），分配、前缀匹配与块边界仍以物理页为准，读写路径经翻译表/translator 转成各子池物理 id。

## 数值算例

\(L=32,B=128,H=8,N=64,C=512\) B：偏移 `(l=3,blk=7,h=2,off=5)` NHD 为 102,519,808 B，HND 为 102,566,400 B，相差 46,592 B（页内 token/head 顺序互换）。内层连续段 NHD=\(8\times512=4096\) B（单 token 全部头），HND=\(64\times512=32768\) B（单 head 整页）；整页 262,144 B=256 KiB。数值由 `kv_cache.py::kv_layout_addressing` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `MHATokenToKVPool` 布局选择（默认 NHD；`SGLANG_USE_HND_KVCACHE` 选 HND 并计算 num_pages；AITER 下可选 vectorized_5d；HND 与 vectorized_5d 互斥）：`python/sglang/srt/mem_cache/memory_pool.py:2245-2325`。
- 索引翻译 `kv_index_translator` 模块说明：每个子池有自己的物理 id 与 `IdSpace`；写路径每子池经 `KVLocPlan` 翻译一次，读路径经 readers 翻译一次，后端不自行翻译；`entry_page_size` 表示一个 entry 覆盖 token（1）或页（N）：`python/sglang/srt/mem_cache/kv_index_translator.py:27-115`。
- 分配器层 `translate_kv_indices_for_transfer` 钩子（默认返回原索引，供分片/DCP 等覆盖）：`python/sglang/srt/mem_cache/allocator/base.py:224-235`。
- 页内/页对齐与连续段由分配器 `page_size` 与 `BaseTokenToKVPoolAllocator` 处理：`python/sglang/srt/mem_cache/allocator/base.py:252-310`。

## 失效模式与反例

- **内核读到别请求 KV**：块表宽度、slot map 组或逻辑/物理页混淆；dump 表行与实际 slot。
- **传输拷贝错字节**：规范布局与工作进程布局不同，或未按连接器 layout flag/translator 转换。
- **带宽远低峰值**：内层连续段过短或跨步访问（应选 HND/向量化 5D 或调整 tile）；对照连续段长度。
- **页无法零拷贝传输**：页不在连续区域或 K/V 融合使描述符跨两份缓冲；核对页连续性/融合布局。
- **HND 启动/运行失败**：不满足 `(size+page_size)%page_size==0` 或与 PD/CPU offload 等组合不支持；检查源码限制。
- **DCP/分片下索引错位**：allocator 页大小是 `page_size*dcp_size`，按 tree 页大小分支会算错；使用真实 allocator 页大小。

## 未验证项与限制

本卡未测不同布局的带宽或传输性能，数值为地址算术；不同后端可消费布局集合不同（如 AITER vectorized_5d 专用），不能外推。旧 Wiki 引用行号已漂移，以本卡固定提交定位为准。

## 相关概念

- [Attention Data Layout](../attention/attention-data-layout.md)
- [Paged KV Allocation](paged-kv-allocation.md)
- [KV Transfer and Connector](kv-transfer-connector.md)
- [KV Offload and Tiering](cache-offload-tiering.md)
- [Decode Context Parallelism](../parallelism/decode-context-parallelism.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kv-cache-state.layout`（`knowledge/generic/mechanisms/kv-cache-state/kv-layout-addressing.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
