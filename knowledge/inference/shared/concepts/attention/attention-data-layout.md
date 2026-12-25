---
type: Concept
title: Attention Data Layout
description: 注意力 KV 数据布局：5D 逻辑张量与 NHD/HND/vectorized_5d 寻址公式、page/head 折叠与对齐约束、K/V 融合与请求表；SGLang v0522 池布局与 forward 元数据源码定位。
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
- key: sglang-buffers
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool.py#L2386-L2405
  locator: python/sglang/srt/mem_cache/memory_pool.py#L2386-L2405
  role: primary
- key: sglang-buffers-normal
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool.py#L2532-L2610
  locator: python/sglang/srt/mem_cache/memory_pool.py#L2532-L2610
  role: primary
- key: sglang-hnd-limits
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool.py#L2710-L2755
  locator: python/sglang/srt/mem_cache/memory_pool.py#L2710-L2755
  role: primary
- key: sglang-mla-pool
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool.py#L4700-L4760
  locator: python/sglang/srt/mem_cache/memory_pool.py#L4700-L4760
  role: primary
- key: sglang-req-table
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool.py#L399-L413
  locator: python/sglang/srt/mem_cache/memory_pool.py#L399-L413
  role: primary
- key: sglang-forward-meta
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/forward_batch_info.py#L530-L542
  locator: python/sglang/srt/model_executor/forward_batch_info.py#L530-L542
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/attention.py
  role: evidence
  locator: attention_data_layout
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/attention/attention-data-layout.md
  locator: knowledge/generic/mechanisms/attention/attention-data-layout.md
  role: reference
aliases:
- mechanism.attention.layout
- KV cache layout
- NHD
- HND
- block table
- slot mapping
- MLA latent layout
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: layout-address-model
  kind: doc
  section: 第一性原理与布局公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: attention_data_layout
  note: 5D 逻辑张量与 NHD/HND 地址公式、对齐约束及请求表 padding 行；数值算例由脚本断言。
- id: layout-sglang-pool
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-layout
  - sglang-buffers
  - sglang-buffers-normal
  - sglang-hnd-limits
  - sglang-mla-pool
  locator: memory_pool.py:2245-2325,2386-2405,2532-2610,2710-2755,4700-4760
  note: 布局由池解析为 nhd/hnd/vectorized_5d 并校验对齐；HND 有 PD/offload 限制；MLA 池按压缩维度存。
- id: layout-forward-meta
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-req-table
  - sglang-forward-meta
  - derivation
  locator: memory_pool.py:399-413; forward_batch_info.py:530-542
  note: 请求表预留 row 0 与逻辑/物理写槽分离；布局错配导致 decode/图填充故障。
---
## 问题与边界

注意力核要求特定的 KV 物理布局：同一逻辑 KV 可以是 token-major（NHD）、head-major（HND）或硬件专用向量化 5D；布局不匹配会表现为 prefill 正确而 decode 垃圾、GQA 头数下错误、连接器传输双倍字节或图填充破坏请求 0。本卡给出 5D 逻辑张量与地址公式、布局约束和 SGLang v0522 的布局选择/融合/元数据定位。

## 第一性原理与布局公式

分页 KV 的逻辑形状：

\[
[L,\ B,\ H,\ N,\ C]
\]

\(L\) 层、\(B\) 页(block)、\(H\) KV 头、\(N\) 每页 token 数、\(C\) 内容维字节：MHA/GQA 通常 \(C=2\cdot d_{head}\cdot b\)（若 K/V 融合）或分别 K、V；MLA 为压缩潜变量加 RoPE 维。物理布局是轴排列：

- **NHD**（token-major within page）：\([L,B,N,H,C]\)，同一 token 的不同头相邻。
- **HND**（head-major，把 `(page, head)` 折叠为独立分页索引）：\([L,B,H,N,C]\)，同一 head 的页内 token 连续，适合按 head 分页表的后端；要求 `(size + page_size) % page_size == 0`。
- **vectorized_5d**（硬件专用）：例如 bf16 时内向量 \(X=16/b=8\)，K/V 各有不同 5D 形状，page_size 与 head dim 都必须被 \(X\) 整除；无对应消费者内核时不可使用。
- **K/V 融合**：同形状且非 HIP 等条件下可分配一个 `[2, rows, ...]` 缓冲并用视图区分 K/V；否则分开缓冲。连接器若把融合块当连续字节搬运，需知总字节含 K+V 两份。

**地址偏移**：对元素 `(layer l, block index blk, head h, page offset off)`，
\[
off_{NHD}=((((l B + blk) N + off) H + h)\, C)
\]
\[
off_{HND}=((((l B + blk) H + h) N + off)\, C)
\]
只有当 \(H=1\) 或 \(N=1\) 时两式等价；否则同一逻辑位置字节偏移不同，内核必须严格匹配解释方式。

**请求表**：`req_to_token[req_idx, pos]` 存物理 KV 槽；表常为 `[size+1, row_width]`，第 0 行保留给 CUDA Graph 填充/空请求，`row_width` 需覆盖上下文加投机解码过读；缺少 padding 行会让图填充批写坏请求 0 或越界。

## 数值算例

取 \(L=32,B=64,N=16,H=8,C=512\) 字节，元素 `(l=5, blk 层内=5, h=2, off=5)`（token 37 的页内偏移 5）：

- NHD 偏移 \(=((((5\times64+5)\times16+5)\times8+2)\times512)=21{,}320{,}704\)；
- HND 偏移 \(=((((5\times64+5)\times8+2)\times16+5)\times512)=21{,}318{,}144\)；
- 两者相差 2560 B（恰为 \(5\times512\)，即页内 token 顺序与 head 顺序交换造成的索引差）。

对齐检查：HND 要求 `(size+page_size)%page_size==0`，如 size=1000、page=16 不满足（1008%16=8），size=1008 满足；vectorized_5d 在 bf16 下 \(X=8\)，page_size=16 满足整除、page_size=1 不满足。数值由 `attention.py::attention_data_layout` 断言核对。

## 机制与边界

- **布局是池类的属性**：由配置/环境显式解析为 `nhd`/`hnd`/`vectorized_5d` 标签；HND 与 vectorized_5d 互斥且 HND 优先；显式 `kv_cache_layout` 选择会关闭 HND 自动开关。某些布局是另一池子类（如 page-granularity envelope）而非此处分支。
- **逻辑 vs 物理写槽**：forward 元数据区分 `out_cache_loc`（写槽位）、`out_cache_loc_virtual`（分配器 id）、`out_cache_loc_is_physical`（空间标记）与 `out_cache_loc_dsv4`（特定模型描述符），不能混用。
- **量化池缩放布局**：FP4/FP8 等池需保持 per-token/per-head scale 的布局与主数据一致；容量计算还要加索引 K 缓存（稀疏模型）。
- **HND 限制**：固定源码中 HND 与 PD 分离/CPU offload 有显式不支持检查，启用前需核对。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `MHATokenToKVPool` 布局选择：NHD 默认；`SGLANG_USE_HND_KVCACHE` 选 HND（校验 `(size+page_size)%page_size==0` 并计算 `num_pages`）；AITER 下可选 `vectorized_5d` 并校验 \(X=16/\text{itemsize}\) 整除 page_size/head_dim；HND 与 vectorized_5d 互斥：`python/sglang/srt/mem_cache/memory_pool.py:2245-2325`。
- 缓冲创建 `_create_buffers`/`_create_buffers_normal` 与 K/V 列表：`python/sglang/srt/mem_cache/memory_pool.py:2386-2405`、`python/sglang/srt/mem_cache/memory_pool.py:2532-2610`；HND 与 PD/CPU offload 的不支持检查：`python/sglang/srt/mem_cache/memory_pool.py:2710-2755`。
- `MLATokenToKVPool` 存 `kv_lora_rank`、`qk_rope_head_dim` 与可选 DSA/INT8 覆盖维度：`python/sglang/srt/mem_cache/memory_pool.py:4700-4760`。
- 请求表含第 0 个 padding 行注释：`python/sglang/srt/mem_cache/memory_pool.py:399-413`；forward 元数据逻辑/物理槽字段：`python/sglang/srt/model_executor/forward_batch_info.py:530-542`。

## 失效模式与反例

- **prefill 对、decode 垃圾**：内核按不同 NHD/HND 顺序解释；对比池 `kv_cache_layout` 与内核页视图。
- **仅 GQA 头数下错误**：K/V 融合或 head stride 推导错误；禁用融合/HND 复测。
- **启动 page-size 断言**：池 page size 违反后端/HND/vectorized 对齐约束；打印解析后的 page size 与后端要求。
- **连接器传输 2 倍字节**：把 K/V 融合块当单份或其他布局假设；核对连续缓冲信息与布局描述。
- **图填充批写坏请求 0**：请求表缺 padding 行或图填充索引越界；检查表形状与 row 0。
- **`torch.compile` 下布局异常**：静态布局假设与编译路径/缓冲区别名冲突；对照未编译路径。

## 未验证项与限制

本卡未实测不同布局的带宽差异，算例只做地址算术验证；不同 GPU 后端可消费的布局集合不同，不能把 AITER 专用 vectorized_5d 结论外推到其他平台。旧 Wiki 引用行号已漂移的以本卡固定提交定位为准。

## 相关概念

- [Attention Architectures](attention-architectures.md)
- [Attention Kernel Families](attention-kernels.md)
- [KV Layout and Addressing](../kv-cache-state/kv-layout-addressing.md)
- [Paged KV Allocation](../kv-cache-state/paged-kv-allocation.md)
- [Prefix Cache and Radix Tree](../kv-cache-state/prefix-cache.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.attention.layout`（`knowledge/generic/mechanisms/attention/attention-data-layout.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
