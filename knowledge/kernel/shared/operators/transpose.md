---
type: Operator
title: Standalone tiled 2D transpose
description: 独立 tiled 2D transpose：row-major、BF16、rank2、非原位输出契约，shared tile 同步/交换索引与 bank-conflict 避免、partial tile guard、矩形 stride 与 1-row/1-col 边界，以及旧 Wiki Round-6 位精确记录边界。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.data_movement
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/transpose.md#L1-L40
  locator: wiki/kernels/transpose.md
  role: reference
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
aliases:
- kernel-transpose
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: transpose-2d-bf16
  operator: transpose
  match:
    layout: row-major
    dtype: bf16
    rank: 2
    mutation: none
  pending:
  - input_shape
  - vector_alignment
  boundary: Out-of-place BF16, contiguous 2D. Partial or unaligned tiles use a bounds-checked path.
  semantics: Materialize y[c,r] = x[r,c] in a separate contiguous output.
  fields:
    reference: Compare the complete output with x.T.copy() bit for bit.
  evidence:
  - wiki
variants: []
claims:
- id: contract-transpose-2d-bf16
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
  evidence:
  - wiki
  - sdk-maca-3-8-2-6
  locator: wiki/kernels/transpose.md#L19
  note: 契约 transpose-2d-bf16：out-of-place BF16 contiguous 2D，y[c,r]=x[r,c]，参考 x.T.copy() 逐位；partial/unaligned tile 用 bounds-checked 路径；pending input_shape/vector_alignment；无注册 variants。
- id: transpose-history-boundary
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
  evidence:
  - wiki
  - sdk-maca-3-8-2-6
  locator: wiki/kernels/transpose.md#L1-L40
  note: 旧 Wiki 记录 Round-6 transpose-2d/run_001（metax-eval commit 2b6e7d50，5 workloads bit-for-bit，64x64 tile/16B vector，fallback padded tile）；本仓未重跑/无外部 commit 源码，C550 未验证，无性能数据/无 preferred。
---
# Standalone tiled 2D transpose

## 核心结论

- 契约 `transpose-2d-bf16`：out-of-place BF16 contiguous 2D，语义 y[c,r]=x[r,c] 写入独立 contiguous 输出；参考为 `x.T.copy()` 逐位比较；partial/unaligned tile 使用 bounds-checked 路径；pending input_shape、vector_alignment。
- 实现策略：把行加载进 shared tile，同步后在 store 时交换 row/column 索引；对 tile padding 或 swizzle 以避免 contiguous global writes 的 shared-bank conflict；partial tile 需独立 guard 读与写；矩形输入输出 row stride 不同；1-row 或 1-column 是 copy 特例。
- 旧 Wiki 记录 Round-6 `transpose-2d/run_001` 在 metax-eval commit `2b6e7d508b1be7a29ac9dfcdab5bc0fc6f289560` 上逐位检查 5 个 workloads；快路径用 64×64 tiles 与 aligned 16-byte vectors，fallback 使用 padded tile。该记录为旧 Wiki 固定来源，本仓未重跑。
- variants=[]；无注册 variant 源码文件；产物/日志需回旧 Wiki 固定来源、不能在本卡伪造新观测。

## 适用条件与反例

- 该契约仅 out-of-place BF16 contiguous 2D；in-place、其它 dtype/rank、非连续 stride 不在契约内。
- 矩形输入必须使用输出 row stride；1-row/1-col 退化情况需正确 copy。partial tile 需要独立读/写 guard，否则越界或漏写。
- shared tile 未同步或未做 padding/swizzle 会产生 bank conflict 或错误转置；64×64/16B vector 快路径需满足对齐，否则走 padded fallback。
- C500-only 记录；Round-6 位精确结果来自历史 metax-eval commit（未在本仓重跑），不外推性能、不给 preferred。

## 契约与变体核对

| contract | operator | match / pending / boundary | 说明 |
|---|---|---|---|
| `transpose-2d-bf16` | `transpose` | `match={"dtype": "bf16", "layout": "row-major", "mutation": "none", "rank": 2}`; `pending=['input_shape', 'vector_alignment']`; boundary=Out-of-place BF16, contiguous 2D. Partial or unaligned tiles use a bounds-checked path. | Materialize y[c,r] = x[r,c] in a separate contiguous output. |

## 证据与验证边界

- 旧 Wiki `wiki/kernels/transpose.md` 记录契约、实现策略与 Round-6 `transpose-2d/run_001` 结果（metax-eval commit 2b6e7d50...，5 workloads bit for bit）；本仓未重跑或保留该外部 commit 源码。
- 合同与边界来自旧 Wiki 结构化字段；无本地源码 variant 文件可哈希核对。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/transpose.md#L1-L40)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：无注册 variants；未在本仓编译/运行 transpose kernel；旧 metax-eval commit 2b6e7d50 未本地核验；input_shape、vector_alignment pending 未清；partial tile/矩形/1-row/1-col 边界未在当前设备重测；C550 无验证；无性能数据，不给 preferred。

## 详细技术参考（固定旧 Wiki 快照）

Load rows into a shared tile, synchronize, then exchange row and column indexing
on store. Pad or swizzle the tile so contiguous global writes avoid shared-bank
conflicts. Guard reads and writes independently on partial tiles. A rectangular
input has a different output row stride. A one-row or one-column case is a copy.

Round-6 `transpose-2d/run_001` at metax-eval commit
`2b6e7d508b1be7a29ac9dfcdab5bc0fc6f289560` checked five workloads bit for bit.
Its fast path uses 64×64 tiles and aligned 16-byte vectors. Its fallback uses a
padded tile. See [archetype](../examples/kernel-archetypes.md#transpose-and-layout).

## 相关卡与参考

- [template-kernel-archetypes](../examples/kernel-archetypes.md)
- [technique-swizzling](../optimizations/swizzling.md)
- 旧 Wiki 固定来源：`wiki/kernels/transpose.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, swizzling, cuda-cpp。
