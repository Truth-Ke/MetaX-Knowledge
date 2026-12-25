---
type: Concept
title: Memory Access
description: 访存模式：合并访问/sector 浪费、向量宽度、共享内存 bank 冲突与 swizzle、页拷贝/跨步拷贝；SGLang v0522 KV 写入/页拷贝/跨步拷贝源码与 KernelWiki 参考。
tags:
- task.optimization
- topic.data_movement
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-kvcache
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/kvcache.py#L26-L80
  locator: python/sglang/kernels/ops/kvcache/kvcache.py#L26-L80
  role: primary
- key: sglang-copy-pages
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/copy_pages.py#L11-L60
  locator: python/sglang/kernels/ops/kvcache/copy_pages.py#L11-L60
  role: primary
- key: sglang-memcpy
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/memory/memcpy_triton.py#L13-L70
  locator: python/sglang/kernels/ops/memory/memcpy_triton.py#L13-L70
  role: primary
- key: kernelwiki-vector
  snapshot: general-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/vectorized-loads.md#L1-L20
  locator: wiki/techniques/vectorized-loads.md#L1-L20
  role: reference
- key: kernelwiki-tiling
  snapshot: general-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/shared-memory-tiling.md#L1-L20
  locator: wiki/techniques/shared-memory-tiling.md#L1-L20
  role: reference
- key: kernelwiki-swizzle
  snapshot: general-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/swizzling.md#L1-L20
  locator: wiki/techniques/swizzling.md#L1-L20
  role: reference
- key: derivation
  resource: sources/evidence/general/scripts/graph_kernel.py
  role: evidence
  locator: memory_access
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kernel-gpu/memory-access.md
  locator: knowledge/generic/mechanisms/kernel-gpu/memory-access.md
  role: reference
aliases:
- mechanism.kernel-gpu.memory-access
- Coalesced Access
- Vectorized Load
- Shared Memory Swizzle
- Bank Conflict
- TMA
- 访存优化
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: memaccess-model
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: memory_access
  note: 合并/sector、向量宽度与共享内存 bank 冲突公式；算例由脚本断言。
- id: memaccess-sglang
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-kvcache
  - sglang-copy-pages
  - sglang-memcpy
  locator: kvcache.py:26-80; copy_pages.py:11-60; memcpy_triton.py:13-70
  note: KV 写入核、整页拷贝与跨步设备拷贝路径可定位。
- id: memaccess-kernelwiki
  kind: doc
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
  evidence:
  - kernelwiki-vector
  - kernelwiki-tiling
  - kernelwiki-swizzle
  locator: vectorized-loads.md:1-20; shared-memory-tiling.md:1-20; swizzling.md:1-20
  note: KernelWiki MACA 文档口径（64 线程 wave、128B 线、32x4B bank、swizzle）为 source-reported 参考。
---
## 问题与边界

访存效率由合并度（coalescing）、对齐与向量化、共享内存 bank 映射和页/行拷贝粒度决定。典型症状：达到带宽远低于峰值（跨步/非合并访问使每个 32-byte sector 只用 4 字节，浪费 7/8）；仅某后端 KV 写慢（NHD vs 洗牌 5D 布局或 head dim 不可向量化）；页移动退化成逐 token gather。本卡给出合并/bank 公式、向量与 swizzle 机制，并定位 SGLang v0522 实际实现。

## 第一性原理与公式

- **合并访问**：warp 32 lane 应访问连续且自然对齐的段；若一个 32 B sector 只为 4 B 有用数据付出传输，利用率 \(4/32=12.5\%\)（浪费 87.5%）。
- **向量宽度**：单线程 128-bit（16 B）是可移植上限；256-bit 读写需编译器与架构同时支持并门控。32 lane ×16 B 连续存取=512 B，需按 sector 对齐拆分为多个事务。
- **共享内存 bank**：通常 32 bank ×4 B；若 stride（单位 4 B）与 32 不互素，多个 lane 映射同一 bank 而串行化。stride=32 → \(\gcd(32,32)=32\)（32 路冲突）；stride=33 与 32 互素 → 无冲突。Swizzle 以行号 XOR 列索引打散映射，保持 tile 视图不变而消除冲突。
- **页级拷贝**：对整页/整行连续块一次拷贝，避免 per-token gather；跨步拷贝用带 offset 的 strided copy 核处理非连续行。

## 数值算例

32 B sector 仅 4 B 有用 → 浪费 \(1-4/32=87.5\%\)。Warp 以 128-bit 每线程连续访问 32 lane → 512 B。共享内存 stride=32 floats 时冲突度 32（同一 bank 全 lane 串行）；stride=33 时 \(\gcd(33,32)=1\)，32 lane 分布于不同 bank。数值由 `graph_kernel.py::memory_access` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- KV 写入/缓存核 `kvcache.py` 提供按行字节/线程特化的 `store_cache` 等路径：`python/sglang/kernels/ops/kvcache/kvcache.py:26-80`。
- 页拷贝 `copy_pages` 以整页为单位移动（用于压缩/回收），避免 per-token gather：`python/sglang/kernels/ops/kvcache/copy_pages.py:11-60`。
- 跨步拷贝 `memcpy_triton` 提供带 offset 的二维/跨步设备拷贝，用于不完全连续的页/行移动：`python/sglang/kernels/ops/memory/memcpy_triton.py:13-70`。

补充参考（MACA 文档口径，source-reported 非实测）：KernelWiki 记录 C500/C600 wave 为 64 线程、L2 线 128 B、向量化加载需自然对齐：`wiki/techniques/vectorized-loads.md:1-20`；共享内存 32 bank×4 B 与 swizzle 冲突消除：`wiki/techniques/shared-memory-tiling.md:1-20`、`wiki/techniques/swizzling.md:1-20`。这些是文档声明，不是本卡硬件验证；旧 Wiki 引用的 `shuffle_5d_cache.py`、`page_pack.py` 在固定 dab23465 树中不存在，故不作为证据。

## 失效模式与反例

- **带宽远低于峰值**：跨步/非合并访问；按实测事务数而非请求字节定位，检查对齐与 stride。
- **仅某后端 KV 写慢**：布局不匹配（NHD vs 向量化/洗牌布局）或 head dim 不满足向量化对齐；检查 writer 选择与布局。
- **共享内存 bank 冲突**：stride 与 bank 数有公因子；用 padding 或 XOR swizzle 打散。
- **页移动慢**：按 token gather 而非整页拷贝；改成页级连续拷贝或跨步 memcpy。
- **向量化尾部越界**：非对齐尾部/非整除宽度未走标量回退；测试边界长度。

## 未验证项与限制

本卡未测硬件带宽或 bank 冲突；KernelWiki 条目为 source-reported 文档口径，不等同于实测/本仓验证。固定树缺失的旧引用路径（shuffle_5d/page_pack）不纳入证据；MACA 具体实现支持需在对应仓库核对。

## 相关概念

- [Memory Hierarchy](../memory-hierarchy.md)
- [KV Layout and Addressing](../kv-cache-state/kv-layout-addressing.md)
- [GEMM and GEMV](gemm-gemv.md)
- [Kernel Fusion](kernel-fusion.md)
- [GPU Kernel Metrics](../observability/gpu-kernel-metrics.md)
- [Numerical Quality](../quantization/numerical-quality.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kernel-gpu.memory-access`（`knowledge/generic/mechanisms/kernel-gpu/memory-access.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
