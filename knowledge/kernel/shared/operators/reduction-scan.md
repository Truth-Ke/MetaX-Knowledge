---
type: Operator
title: Cumulative scan (cumsum/cumprod) on TileOPs-MACA
description: TileOPs-MACA 累积 scan（cumsum/cumprod）：3 个契约、2 个变体（segmented C500 失败/deprecated 与 pre-segment baseline）、多段扫描在 C500 的差分失败、单段范围限制与验证边界。
tags:
- task.debugging
- task.validation
- topic.operators
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/reduction-scan.md#L1-L270
  locator: wiki/kernels/reduction-scan.md
  role: reference
- key: commit-tileops-metax-73995db72b31
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/73995db72b31.md#L1-L53
  locator: sources/commits/tileops-metax/73995db72b31.md
  role: reference
- key: exp-c500-tileops-scan-segments
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-tileops-scan-segments.md#L1-L110
  locator: sources/experiments/exp-c500-tileops-scan-segments.md
  role: evidence
- key: scan-artifact-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/tileops/scan_segments_c500/README.md#L1-L20
  locator: artifacts/examples/tileops/scan_segments_c500/README.md
  role: example
- key: scan-artifact-results
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/tileops/scan_segments_c500/results.txt#L1-L22
  locator: artifacts/examples/tileops/scan_segments_c500/results.txt
  role: evidence
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: local-scan-tileops-segmented-c500
  snapshot: kernel-tileops-73995db7
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/73995db72b31d13ef871e34c321573471c6a86a8/src/tileops/_kernels/reduction/cumulative.py#L1-L777
  locator: src/tileops/_kernels/reduction/cumulative.py
  role: implementation
- key: local-scan-tileops-pre-segment
  snapshot: kernel-tileops-2c3d069a
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/2c3d069ab0c8b9d2c0ccea4fb268003c4905e81b/src/tileops/_kernels/reduction/cumulative.py#L1-L733
  locator: src/tileops/_kernels/reduction/cumulative.py
  role: implementation
aliases:
- kernel-reduction-scan
- debugging
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: cumprod-row-fp32
  operator: cumprod
  match:
    dtype: fp32
    layout: row-major
    segments: single
    inclusive: true
  pending:
  - row_width
  - multiplication_order
  boundary: Standalone task contract. Existing TileOPs measurements apply to different implementations.
  semantics: Inclusive forward row-wise prefix product in FP32.
  fields:
    reference: y[t,h] is the product of x[t,0:h+1]. Round-10 inputs range from 0.995 to 1.005.
  evidence:
  - wiki
- id: scan-single-segment
  operator: segmented-scan
  match:
    segments: single
    layout: row-major-last-dim
    dtype:
    - fp16
    - bf16
    - fp32
  pending:
  - N
  - dtype
  - row_stride
  - nonfinite_input
  boundary: Single-segment rows only. The measured control is (2,8192) cumsum/cumprod; other N values are unverified.
  semantics: inclusive cumsum/cumprod along dim=-1 with torch semantics; rows are independent
  fields:
    shape: x [..., N]; N is the scan axis
    segments: one segment per row; N <= 8192 uses the older single-block scan
    reference: torch.cumsum / torch.cumprod on the same input
  variants:
  - scan-tileops-segmented-c500
  - scan-tileops-pre-segment
  evidence:
  - exp-c500-tileops-scan-segments
  - commit-tileops-metax-73995db72b31
- id: scan-multi-segment
  operator: segmented-scan
  match:
    segments: multi
    layout: row-major-last-dim
    dtype:
    - fp16
    - bf16
    - fp32
  pending:
  - shape
  - segment_length
  - dtype
  - row_stride
  - nonfinite_input
  boundary: 'scan-tileops-segmented-c500 is failed/deprecated: multi-segment cumsum/cumprod is wrong on C500 and untested on C550. scan-tileops-pre-segment is correct only for the measured (2,65536) cumsum and (2,16384) cumprod shapes; do not generalize. C550 is family-inherited; no C550 run exists.'
  semantics: inclusive cumsum/cumprod over a row split into seeded segments; segment carries combine into the next segment
  fields:
    shape: long rows selected by segments_row (row bytes >= 64 KiB; m*4096 <= row_bytes)
    segments: two-launch _segment_totals_kernel + _row_scan_kernel path
    reference: torch.cumsum / torch.cumprod compared position by position
  variants:
  - scan-tileops-segmented-c500
  - scan-tileops-pre-segment
  evidence:
  - exp-c500-tileops-scan-segments
  - commit-tileops-metax-73995db72b31
variants:
- id: scan-tileops-segmented-c500
  contract: scan-single-segment
  repository: tileops-metax
  source_commit: 73995db72b31d13ef871e34c321573471c6a86a8
  code_path: src/tileops/_kernels/reduction/cumulative.py
  code_sha256: 0d81be3f64f7024a96950e3e64f5acb0629b9eb26388f738d17b5a7f8a2a089b
  backend: maca
  language: tilelang
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    - fp32
    shape_constraints:
    - CumsumFwdOp/CumprodFwdOp follow torch semantics along dim=-1
    - segments_row selects the two-launch segmented path for long rows (row bytes >= 64 KiB; m*4096 <= row_bytes)
    - single-segment rows N <= 8192 take the older scan; measured exact for (2,8192) cumsum and cumprod, other shapes not run
    - arch gate [80, 86, 89, 90] admits C500; C550 is family-inherited and untested
  correctness:
    status: failed
    test_sources:
    - tests/ops/test_cumulative.py
    tolerance: torch reference; review compared exact last elements and a cumprod element
    notes: 'C500 raw differential: multi-segment cumsum/cumprod wrong, first segment correct; parent 2c3d069a matches torch (cumprod within 0.0026%). New tests are smoke-only; no C500 run in the commit.'
  performance:
    status: unmeasured
    claims: []
    benchmark_source: commit body reports H200 device_busy numbers; no MACA measurement
  selection:
    status: deprecated
    preferred_for: []
    supersedes: []
    notes: Do not use on C500/C550 until the fold is fixed and rerun. Single-segment rows were measured exact only for (2,8192) cumsum/cumprod.
  evidence:
  - wiki
- id: scan-tileops-pre-segment
  contract: scan-single-segment
  repository: tileops-metax
  source_commit: 2c3d069ab0c8b9d2c0ccea4fb268003c4905e81b
  code_path: src/tileops/_kernels/reduction/cumulative.py
  code_sha256: cd55a2e08a06f6e6c41662c0bc72a1c80ef1954bf68f761d9221346b3de0da8d
  backend: maca
  language: tilelang
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    - fp32
    shape_constraints:
    - parent of the segmented-scan change; compiler reduction path
    - review measured exact cumsum/cumprod for the test shapes on C500
  correctness:
    status: partial
    test_sources: []
    tolerance: torch reference, two shapes only
    notes: 'C500 raw differential: matches torch on (2,65536) ones cumsum; cumprod (2,16384) 1.001 differs by 0.0026% after 8,190 multiplies. Not a full-suite run.'
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none on MACA
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Correct baseline for the two measured shapes; the long-row path it uses was replaced for H200 performance.
  evidence:
  - wiki
claims:
- id: contract-cumprod-row-fp32
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/reduction-scan.md#L30
  note: '契约 cumprod-row-fp32（operator=cumprod）：semantics=Inclusive forward row-wise prefix product in FP32.；match={"dtype": "fp32", "inclusive": true, "layout": "row-major", "segments": "single"}；pending=[''row_width'', ''multiplication_order'']；boundary=Standalone task contract. Existing TileOPs measurements apply to different implementations.。仅适用于满足该边界与字段约束的调用；pending 未清不得外推。'
- id: contract-scan-single-segment
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/reduction-scan.md#L40
  note: '契约 scan-single-segment（operator=segmented-scan）：semantics=inclusive cumsum/cumprod along dim=-1 with torch semantics; rows are independent；match={"dtype": ["fp16", "bf16", "fp32"], "layout": "row-major-last-dim", "segments": "single"}；pending=[''N'', ''dtype'', ''row_stride'', ''nonfinite_input'']；boundary=Single-segment rows only. The measured control is (2,8192) cumsum/cumprod; other N values are unverified.。仅适用于满足该边界与字段约束的调用；pending 未清不得外推。'
- id: contract-scan-multi-segment
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/reduction-scan.md#L57
  note: '契约 scan-multi-segment（operator=segmented-scan）：semantics=inclusive cumsum/cumprod over a row split into seeded segments; segment carries combine into the next segment；match={"dtype": ["fp16", "bf16", "fp32"], "layout": "row-major-last-dim", "segments": "multi"}；pending=[''shape'', ''segment_length'', ''dtype'', ''row_stride'', ''nonfinite_input'']；boundary=scan-tileops-segmented-c500 is failed/deprecated: multi-segment cumsum/cumprod is wrong on C500 and untested on C550. scan-tileops-pre-segment is correct only for the measured (2,65536) cumsum and (2,16384) cumprod shapes; do not generalize. C550 is family-inherited; no C550 run exists.。仅适用于满足该边界与字段约束的调用；pending 未清不得外推。'
- id: variant-scan-tileops-segmented-c500
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-scan-tileops-segmented-c500
  locator: tileops-metax@73995db72b31d13ef871e34c321573471c6a86a8:src/tileops/_kernels/reduction/cumulative.py (sha256 0d81be3f64f7024a...)
  note: 'scan-tileops-segmented-c500（contract=scan-single-segment）：tileops-metax@73995db72b31:src/tileops/_kernels/reduction/cumulative.py，sha256=0d81be3f64f7024a...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'', ''fp32'']；形状约束：CumsumFwdOp/CumprodFwdOp follow torch semantics along dim=-1；segments_row selects the two-launch segmented path for long rows (row bytes >= 64 KiB; m*4096 <= row_bytes)；正确性=failed（C500 raw differential: multi-segment cumsum/cumprod wrong, first segment correct; parent 2c3d069a matches torch (cumprod within 0.0026%). New tests are smoke-only; no C500 run in the commit.）；性能=unmeasured（不推断）；选择=deprecated（Do not use on C500/C550 until the fold is fixed and rerun. Single-segment rows were measured exact only for (2,8192) cumsum/cumprod.）。'
- id: variant-scan-tileops-pre-segment
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-scan-tileops-pre-segment
  locator: tileops-metax@2c3d069ab0c8b9d2c0ccea4fb268003c4905e81b:src/tileops/_kernels/reduction/cumulative.py (sha256 cd55a2e08a06f6e6...)
  note: 'scan-tileops-pre-segment（contract=scan-single-segment）：tileops-metax@2c3d069ab0c8:src/tileops/_kernels/reduction/cumulative.py，sha256=cd55a2e08a06f6e6...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'', ''fp32'']；形状约束：parent of the segmented-scan change; compiler reduction path；review measured exact cumsum/cumprod for the test shapes on C500；正确性=partial（C500 raw differential: matches torch on (2,65536) ones cumsum; cumprod (2,16384) 1.001 differs by 0.0026% after 8,190 multiplies. Not a full-suite run.）；性能=unmeasured（不推断）；选择=experimental（Correct baseline for the two measured shapes; the long-row path it uses was replaced for H200 performance.）。'
- id: local-variant-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - local-scan-tileops-segmented-c500
  - local-scan-tileops-pre-segment
  - wiki
  locator: frontmatter variants + kernel-* snapshots
  note: 本地 git show 在固定 commit 校验 2/2 个变体文件存在且 code_sha256 与声明一致。此核对只证明源码文件身份，不代表硬件支持、数值正确性或性能；无 preferred。
- id: scan-segmented-failure
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-scan-tileops-segmented-c500
  - local-scan-tileops-pre-segment
  - scan-artifact-results
  locator: artifacts/examples/tileops/scan_segments_c500/results.txt
  note: C500 原始差分：segmented C500 (73995db7) 多段 cumsum/cumprod 错误且首段正确；parent pre-segment (2c3d069a) 在 (2,65536) ones cumsum 匹配 torch，cumprod (2,16384) 1.001 经 8190 次乘法差 0.0026%；新测试 smoke-only 且在提交时无 C500 run。scan-tileops-segmented-c500 为 failed/deprecated。
- id: scan-single-range
  kind: doc
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - scan-artifact-readme
  - scan-artifact-results
  locator: artifacts/examples/tileops/scan_segments_c500/README.md
  note: 单段 scan 仅在 (2,8192) cumsum/cumprod 测量 exact；其它 N、dtype、row_stride、nonfinite 未验证；cumprod-row-fp32 与 multi-segment 的 pending 未清；pre-segment 仅对两测量 shape 正确，不可泛化。
- id: scan-boundary
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - exp-c500-tileops-scan-segments
  - sdk-maca-3-8-2-6
  locator: wiki/kernels/reduction-scan.md#L210-L230
  note: 结果来自旧 Wiki 固定 artifact（未重跑）；C550/C600 未验证；无性能数据/无 preferred。
---
# Cumulative scan (cumsum/cumprod) on TileOPs-MACA

## 核心结论

- 3 个契约：`cumprod-row-fp32`（row-wise inclusive prefix product FP32，pending row_width/multiplication_order）；`scan-single-segment`（inclusive cumsum/cumprod dim=-1，torch 语义，rows 独立，仅单段；pending N/dtype/row_stride/nonfinite_input）；`scan-multi-segment`（每行 seeded 分段并跨段进位；明确标注 scan-tileops-segmented-c500 failed/deprecated）。
- C500 差分结果（旧 Wiki 原始记录）：segmented C500 变体（commit 73995db7）在多段 cumsum/cumprod 上错误，第一段正确；parent pre-segment（commit 2c3d069a）在 (2,65536) ones cumsum 与 torch 匹配，cumprod (2,16384) 1.001 在 8,190 次乘法后相差 0.0026%；新测试为 smoke-only，提交时无 C500 运行。
- 单段测量范围仅覆盖 control (2,8192) cumsum/cumprod exact；其它 N 值未验证。分段路径选择条件（row bytes>=64 KiB, m*4096<=row_bytes）并非通用阈值保证。
- 变体选择：scan-tileops-segmented-c500 为 failed/deprecated；scan-tileops-pre-segment 仅对上述两个测量 shape 正确，不能推广为通用多段扫描实现。

## 适用条件与反例

- 多段 cumsum/cumprod 在 C500 上当前不可用：segmented 路径错误（首段正确），pre-segment 仅两个测量 shape 正确且 cumprod 有 0.0026% 误差；不要声称 multi-segment 通用正确。
- 单段 scan 仅 (2,8192) cumsum/cumprod 有 exact 测量；N、dtype、row_stride、nonfinite 输入与其它 shape 未验证。
- 不要把其它 cumsum/cumprod shape 或 C550/C600 结果外推；C550 无主机验证。
- 无性能数据，不给 preferred；不要将 segmentation 修复前的旧路径用于生产。

## 契约与变体核对

| contract | operator | match / pending / boundary | 说明 |
|---|---|---|---|
| `cumprod-row-fp32` | `cumprod` | `match={"dtype": "fp32", "inclusive": true, "layout": "row-major", "segments": "single"}`; `pending=['row_width', 'multiplication_order']`; boundary=Standalone task contract. Existing TileOPs measurements apply to different implementations. | Inclusive forward row-wise prefix product in FP32. |
| `scan-single-segment` | `segmented-scan` | `match={"dtype": ["fp16", "bf16", "fp32"], "layout": "row-major-last-dim", "segments": "single"}`; `pending=['N', 'dtype', 'row_stride', 'nonfinite_input']`; boundary=Single-segment rows only. The measured control is (2,8192) cumsum/cumprod; other N values are unverified. | inclusive cumsum/cumprod along dim=-1 with torch semantics; rows are independent |
| `scan-multi-segment` | `segmented-scan` | `match={"dtype": ["fp16", "bf16", "fp32"], "layout": "row-major-last-dim", "segments": "multi"}`; `pending=['shape', 'segment_length', 'dtype', 'row_stride', 'nonfinite_input']`; boundary=scan-tileops-segmented-c500 is failed/deprecated: multi-segment cumsum/cumprod is wrong on C500 and untested on C550. scan-tileops-pre-segment is correct only for the measured (2,65536) cumsum and (2,16384) cumprod shapes; do not generalize. C550 is family-inherited; no C550 run exists. | inclusive cumsum/cumprod over a row split into seeded segments; segment carries combine into the next segment |

| variant | contract | repo@commit | path | correctness | performance | selection | 本地源码核对 |
|---|---|---|---|---|---|---|---|
| `scan-tileops-segmented-c500` | `scan-single-segment` | tileops-metax@`73995db72b31` | `src/tileops/_kernels/reduction/cumulative.py` | failed | unmeasured | deprecated | 本地 git show 哈希一致 |
| `scan-tileops-pre-segment` | `scan-single-segment` | tileops-metax@`2c3d069ab0c8` | `src/tileops/_kernels/reduction/cumulative.py` | partial | unmeasured | experimental | 本地 git show 哈希一致 |

## 证据与验证边界

- 本地 git show 核对 TileOPs `73995db7` 与 `2c3d069a` 的 `src/tileops/_kernels/reduction/cumulative.py` 存在且 sha256 一致；旧 Wiki `artifacts/examples/tileops/scan_segments_c500/results.txt` 与 `sources/experiments/exp-c500-tileops-scan-segments.md` 记录 C500 差分原始输出（固定 artifact，未在本仓重跑）。
- contracts 与旧 Wiki 失败/弃用标记来自 frontmatter/页面；本仓未运行 scan 测试。
- 两变体 performance=unmeasured。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/reduction-scan.md#L1-L270)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：未在本仓重新运行 C500 差分；结果来自旧 Wiki 固定 artifact（2026-11-30 前后）；multi-segment 路径在 C500 失败/仅两个 shape 正确；单段其它 shape、multi-segment 修复与检测策略未验证；C550/C600 无验证；无性能数据/无 preferred。

## 详细技术参考（固定旧 Wiki 快照）

> **Verdict.** Do not use `scan-tileops-segmented-c500` on C500/C550:
> multi-segment cumsum/cumprod is wrong, while the parent commit
> `scan-tileops-pre-segment` matches torch for cumsum and is within fp32
> accumulation for cumprod on the two measured long-row shapes.
> Single-segment rows are correct at `(2, 8192)`. The 32-lane fold versus the
> 64-thread C500 wave is a bounded explanation, not a disassembly proof. C550
> has no run.

## Contract routing

| Caller condition | Contract | Candidate variants | Check before use |
|---|---|---|---|
| one segment per row, torch cumsum/cumprod along `dim=-1` | `scan-single-segment` | `scan-tileops-segmented-c500`, `scan-tileops-pre-segment` | only `(2,8192)` measured; other N unverified |
| long/multi-segment row, segmented two-launch path | `scan-multi-segment` | `scan-tileops-pre-segment` (experimental); never the child | shape, segment length, dtype, torch per-position diff |
| cumprod producing `inf` or extreme values | compare against torch in the same process | child is wrong; parent is within fp32 accumulation | decide whether `inf` is reference overflow or candidate error |
| non-scan reduction | not this page | `kernel-moe`, reductions in other kernel pages | different operator |

`query.py --operator segmented-scan --contract segments=multi` returns this
page with both variants and the pending fields `shape`, `segment_length`,
`dtype`, `row_stride`, and `nonfinite_input`.

TileOPs implements `CumsumFwdOp` and `CumprodFwdOp` as TileLang scans over the
last dimension. The 2026-11-01 change `73995db7` replaced compiler reductions
with a hand-written segmented fold and is **broken on C500** for multi-segment
rows.

## Operator contract

- `cumsum(x, dim=-1)`, `cumprod(x, dim=-1)` with torch semantics.
- Row length is the scan axis; batch/outer dimensions are independent.
- `segments_row` selects the segmented two-launch path for long rows; short
  rows use the original single-block scan.

## Verbatim anchor

`src/tileops/_kernels/reduction/cumulative.py:43-53` at `73995db7`:

```python
@T.macro
def _warp_combine(value, other, combine: Callable):
    """Combine *value* (a one-element local) across the lanes of its warp, into every lane.

    A butterfly of shuffles: each lane ends with the combine of all of them, the operands
    of each step in an order that differs between the two lanes it pairs, so *combine*
    must be commutative. *other* is a one-element local it uses as scratch.
    """
    for step in T.unroll(WARP_LANES.bit_length() - 1):
        other[0] = T.shfl_xor(value[0], T.shift_right(T.int32(WARP_LANES // 2), step))
        value[0] = combine(value[0], other[0])
```

`WARP_LANES` is 32 in `src/tileops/_utils/utils.py:8`. On a 64-thread wave this
butterfly covers only half the wave; the excerpt shows the mechanism, not the
proven lane mapping.

## MACA implementation

The segmented path is two launches:

1. `_segment_totals_kernel` combines each segment's elements into a total
   (`_identity_and_combine`, `_warp_combine`).
2. `_row_scan_kernel` scans each segment seeded with the combine of totals
   ahead of it.

At `73995db7`, the fold uses `WARP_LANES = 32`
(`src/tileops/_utils/utils.py:8`), a shared `warp_parts` array and a thread-0
serial combine. The C500 hardware wave is 64 threads. The arch gate is
`[80, 86, 89, 90]`, which admits C500; C550 inherits the same family facts and
is untested.

## Measured scope (raw logs)

C500 differential from `exp-c500-tileops-scan-segments`, rerun with the
installed `tilelang 0.1.9+maca` wheel. Raw stdout, stderr and exit codes are in
`artifacts/examples/tileops/scan_segments_c500/run-*`:

| Case | `73995db7` | parent `2c3d069a` | torch |
|---|---|---|---|
| cumsum last, `(2, 65536)` | 1,065,353,728 | 65,536 | 65,536 |
| cumprod `[0, 8190]`, `(2, 16384)`, 1.001 | `inf` | 3,594.9617 | 3,594.8687 |
| cumsum last, `(2, 8192)` | 8,192 | 8,192 | 8,192 |

The first segment of every row is correct; later segments are wrong, isolating
the new segment-total fold. The parent matches torch for cumsum and differs by
about 0.0026% for cumprod after 8,190 multiplications. It is not bitwise
equality.

Not covered: TileLang 0.1.11 and 0.1.15 (not installed), C550 (no host), the
`(2, 8192)` cumprod rerun, per-position first-difference and non-finite counts
for the wider shape matrix.

## Re-verification checklist

1. Repeat the same child/parent differential on the target TileLang 0.1.11 and
   0.1.15 wheels; record the actual wheel, MACA suffix and build target.
2. Add both cumsum and cumprod, single and multi-segment, and shapes on both
   sides of the segment-length boundary and the row tail.
3. Compare every position with torch; record first difference, max error,
   non-finite count and segment boundaries. Keep stdout, stderr and exit code
   for each process.
4. If a fix commit exists, run it as a third group under the same inputs; only
   update the variant status when the same scope passes.
5. Repeat on C550 and record the actual chip and compile target separately.

## Performance

The commit body reports H200 `device_busy` gains (e.g. `(8, 65536)` f32
557.34 -> 4.99 us). Those are NVIDIA numbers and are not a MACA claim. No MACA
benchmark exists for either variant.

## Variant selection

- **Do not use `scan-tileops-segmented-c500` on C500/C550.** It is
  `failed`/`deprecated` until the fold is fixed.
- `scan-tileops-pre-segment` is the correct baseline for the two measured
  shapes; choose it if you must run a long scan today and verify your shapes.
- For new work, use a scan whose lane width is read from the backend
  (`warpSize` 64 on MACA), or a shared-memory tree reduction with an explicit
  barrier. See `pattern-warp-lane-assumption`.

## Known issues

- No C500/C550 test in the commit; the new test is a smoke test only.
- The exact lane-mapping failure is not proven by disassembly; the empirical
  attribution is parent-correct / child-wrong in the new fold.
- C550 has no run; the family-inherited status is not a measurement.

## Sources

- `commit-tileops-metax-73995db72b31` — segmented scan change, full path list.
- `exp-c500-tileops-scan-segments` — C500 differential run and artifact bundle.

## 相关卡与参考

- [pattern-warp-lane-assumption](../runbooks/warp-lane-assumption.md)
- [pattern-wave64-partial-mask](../runbooks/wave64-partial-mask.md)
- [technique-wave-reduction](../optimizations/wave-reduction.md)
- [hw-maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)
- 旧 Wiki 固定来源：`wiki/kernels/reduction-scan.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, reduction, scan, numerical-mismatch, wave64, debugging, test。
