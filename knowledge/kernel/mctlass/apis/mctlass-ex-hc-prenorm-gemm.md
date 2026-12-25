---
type: API
title: MCTlassEx HC prenorm GEMM
description: MCTlassEx HC prenorm GEMM：融合 sqr_sum reduction 与 GEMM 的专用 Ex API，W32A16（bf16 A / fp32 B,C）TN 布局与 ScaleAvBv epilogue；记录 split-K 1/4/16 约束与本地 vLLM 消费者核对。
tags:
- task.lookup
- topic.operators
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-hc-prenorm-gemm.md#L1-L265
  locator: wiki/api/mctlass-ex-hc-prenorm-gemm.md
  role: reference
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: repo-vllm-metax-hc-prenorm
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/vllm-metax/hc-prenorm.md#L1-L19
  locator: sources/repos/vllm-metax/hc-prenorm.md
  role: reference
- key: sdk-header-manifest
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/header-manifest.sha256#L1-L653
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  role: header
- key: pub-mctlass-core
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/mctlass.h#L1-L209
  locator: include/mctlass/mctlass.h
  role: reference
- key: local-vllm-mhc
  snapshot: kernel-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/kernels/mhc/tilelang_kernels.py#L1-L1980
  locator: vllm_metax/model_executor/kernels/mhc/tilelang_kernels.py
  role: implementation
aliases:
- api-mctlass-ex-hc-prenorm-gemm
- hc-prenorm-gemm
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
constraints:
- Call signature is (gemm_shapes, A, B, C, sqr_sum, num_splits); A is bf16 (M,K) row-major, B is fp32 (K,N) column-major, C is fp32 (M,N) row-major.
- C may be (M,N) or (num_splits,M,N); sqr_sum is fp32 (M,1) or (num_splits,M,1). The wrapper passes only base pointers plus a split count, so the split dimension is implicit.
- num_splits=None is converted to 1 by the pybind wrapper; only split-K buckets 1, 4 and 16 are verified by the vLLM-MetaX consumer, and other values can trap.
- The Python wrapper performs one unconditional pybind call; it does not validate dtype, shape or split-K. The closed C API checks the descriptor types/orders it is given, but the wrapper hardcodes those, so a wrong tensor dtype is silently misread.
- 'The kernel family is W32A16 TN: bf16 A, fp32 B, fp32 C, float accumulation, ScaleAvBv epilogue (A per-row, B per-column). N<=32 selects a 128x32x32 tile; N>=33 selects 128x128x32.'
public_api:
- mctlassEx.HcPrenormGEMM
claims:
- id: manifest-public-match
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-header-manifest
  - pub-mctlass-core
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  note: manifest 唯一 mctlassEx 文件为 mctlassEx/mctlassEx.h（存在）；public mcTlass 3d125cdd 无 mctlassEx 目录，也无 frontend_op/HcPrenormGEMM.py；SDK 专有文件未离线提供。
- id: hc-prenorm-contract
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-maca-3-8-2-6
  - sdk-header-manifest
  locator: wiki/api/mctlass-ex-hc-prenorm-gemm.md#L36-L53
  note: HcPrenormGEMM 为专用 Ex API，融合 sqr_sum reduction 与 GEMM；仅 W32A16（A bf16、B/C fp32）TN 与 ScaleAvBv epilogue；Python wrapper 仅做一次 pybind 调用，kwargs 无效；C API 为 mctlassExHcPrenormGemmBasic。SDK headers/库未离线。
- id: hc-prenorm-splitk
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - local-vllm-mhc
  - wiki
  locator: vllm_metax/model_executor/kernels/mhc/tilelang_kernels.py#L44-L61 (2b99eff7)
  note: 本地核对 vLLM-MetaX 2b99eff7 tilelang_kernels.py:44-61：compute_mhc_pre_num_splits 将 SM 启发式夹到 {1,4,16}，注释说明如 28 会在 MacaHcPrenormGemm trap；split-K 合法集合不在 HcPrenormGEMM 签名中。C550/C600 未验证，无性能数据。
---
# MCTlassEx HC prenorm GEMM

## 核心结论

- `HcPrenormGEMM` 是专用 Ex API，而非 Base 模板组合：fuses pre-normalization 风格 reduction（`sqr_sum`）与 GEMM。安装包只编译一个类型族 W32A16：bf16 activation A、fp32 weight B、fp32 output C、float 累加，TN 布局和 `ScaleAvBv` epilogue（纠正“全部 bf16”的旧假设）。
- Python wrapper `__call__` 解包 M,N,K、计算并丢弃 layout/dtype locals、获取当前 stream、调用 `_update_config(**kwargs)`（无效果），最后发起一次 pybind 调用 `mctlass_hc_prenorm_gemm(A,B,C,M,N,K,sqr_sum,num_splits,stream)`。
- C API entry 为 `mctlassExHcPrenormGemmBasic`（`mctlassEx.h:356-367`），使用 descriptor attributes 18/19（SPLIT_K/NORM_POINTER）与 BF16/FP32 枚举；binary 符号显示 `mctlassHcPrenormGemm<__maca_bfloat16, RowMajor, float, ColumnMajor, float, RowMajor, float, Sm80|Sm86, ScaleBiasKind 11, Kind 4>` 与 128x128x32/128x32x32 tiles、4 stages。
- split-K 不是任意值可用：本地 vLLM-MetaX `2b99eff7` `tilelang_kernels.py:56-61` 将 SM 启发式结果强制夹到 1/4/16，并注释其他值（如 K=20480 的 28）会在 `MacaHcPrenormGemm` 触发 trap；`HcPrenormGEMM` Python 签名本身不表达合法 split 集合。
- 旧 Wiki confidence 为 source-reported；C550 family-inherited，C600/xcore1500 编译但无测试；无 C500/C550 数值运行。

## 适用条件与反例

- 不要把 `HcPrenormGEMM` 当作通用 GEMM：仅 W32A16 TN 类型族与 ScaleAvBv epilogue，A 为 bf16、B/C 为 fp32；其它 dtype/layout 不在已读契约内。
- split-K 必须从已验证桶 {1,4,16} 或自带测试取值，不能直接把 SM-count 启发式传入；vLLM consumer 注释记录 28 一类局部值会触发 MacaHcPrenormGemm trap（本仓未上机复核）。
- kwargs 与 Python 层 dtype/layout 计算不参与实际调用；不要以为传入 options 能改变 dispatch，必须按 binary/consumer 支持能力检查。
- C550/C600 无主机验证；无性能或数值结果，不给 preferred。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 本地 manifest 确认 `mctlassEx/mctlassEx.h` 存在（653 项中唯一 mctlassEx 头文件）；旧 Wiki `wiki/api/mctlass-ex-hc-prenorm-gemm.md` 记录 wheel 0.1.1 读取与 libmctlassEx.so 符号表（2026-11-30），SDK headers/闭源库未随仓分发。
- 本地 vLLM-MetaX 2b99eff7 `vllm_metax/model_executor/kernels/mhc/tilelang_kernels.py:44-61` 已核对 split-K 夹取 1/4/16 与 trap 注释；`HcPrenormGemmTileLangKernel` 类在 :1203 定义。
- 未运行任何数值/性能测试；旧 Wiki 无 recorded numeric run。
- 路径约定：文中 `SDK-3.8.2.6/...` 指旧 Wiki 记录的本机 MACA SDK 3.8.2.6 树（专有 headers/binaries 未随仓分发；文件存在性/哈希以固定 header manifest 为准）；`public-mcTlass-3d125cdd/...` 指本地 public mcTlass 3d125cdd；`old-source:` 指本仓本地不可用的旧来源路径；这些不等同于当前设备 MACA 3.10.1.11。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-hc-prenorm-gemm.md#L1-L265)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：SDK 3.8.2.6 mctlassEx.h 与闭源 libmctlassEx.so 未离线提供；W32A16 类型、tiles、split-K trap 等行级依据只来自旧 Wiki 与 manifest；未做 C500/C550/C600 运行或正确性测试；split-K 合法集合之外的行为只由 consumer 注释/旧 wiki 记录；Python wrapper 与 vLLM consumer 在本地只有 2b99eff7 核对；旧 pin 02de88f4 的源码文件本地未直接对比（相邻 commit 但不等同复核）。

## 详细技术参考（固定旧 Wiki 快照）

`HcPrenormGEMM` fuses a pre-normalization-style reduction (`sqr_sum`) with a
GEMM. It is a specialized Ex API, not a Base template composition. The
installed package compiles a single type family — **W32A16**: bf16 activations,
fp32 weights, fp32 output, float accumulation — with a TN layout and a
`ScaleAvBv` epilogue. This corrects the earlier assumption that all operands
are bf16: only A is bf16.

## Signature

```python
from mctlassEx import HcPrenormGEMM

gemm = HcPrenormGEMM()
gemm([M, N, K], A, B, C, sqr_sum, num_splits)
```

`__call__` takes `gemm_shapes`, `A`, `B`, `C`, `sqr_sum`, `num_splits`, and
`**kwargs`. It derives (and discards) layout strings, obtains the current CUDA
stream, calls `_update_config(**kwargs)` (a no-op), converts dtypes for no
consumer, and calls
`mctlass_hc_prenorm_gemm(A, B, C, M, N, K, sqr_sum, num_splits, stream)`
unconditionally at `HcPrenormGEMM.py:35`. There is no Python dtype, shape,
device or split-K validation. `num_splits` accepts `None`;
the pybind wrapper's `std::optional<int>` is set to `1` when empty (binary).

## Line-level map

| Symbol | Path:line | Tree | Role |
|---|---|---|---|
| `HcPrenormGEMM` | `SDK-3.8.2.6/wheel/site-packages/mctlassEx/HcPrenormGEMM.py:5` | wheel | class |
| `__init__` | `HcPrenormGEMM.py:7-8` | wheel | creates internal handle wrapper |
| `_update_config` | `HcPrenormGEMM.py:10-11` | wheel | `pass`; kwargs have no effect |
| `dtype_to_string` | `HcPrenormGEMM.py:13-16` | wheel | unused by `__call__` |
| `__call__` | `HcPrenormGEMM.py:18-35` | wheel | unpack M,N,K; dead layout/dtype locals; one pybind call |
| stream acquisition | `HcPrenormGEMM.py:23` | wheel | `torch.cuda.current_stream().cuda_stream` |
| dead layout/dtype block | `HcPrenormGEMM.py:26-33` | wheel | computed, never passed |
| pybind call | `HcPrenormGEMM.py:35` | wheel | `mctlass_hc_prenorm_gemm(A,B,C,M,N,K,sqr_sum,num_splits,stream)` |
| `mctlassExHcPrenormGemmBasic` | `SDK-3.8.2.6/include/mctlassEx/mctlassEx.h:356-367` | SDK | C API entry (A,B,C layouts, algo, workspace, size, stream) |
| `MCTLASS_EX_DESC_SPLIT_K` / `NORM_POINTER` | `mctlassEx.h:160-161` | SDK | descriptor attributes 18 and 19 used by the wrapper |
| `MCTLASS_EX_DATATYPE_BF16/FP32` | `mctlassEx.h:85-86` | SDK | 2 and 3, used for A and B/C |
| `MCTLASS_EX_ORDER_*` | `mctlassEx.h:27-31` | SDK | COLUMN_MAJOR=0, ROW_MAJOR=1 |
| pybind symbol | `mctlassExIn.cpython-312-x86_64-linux-gnu.so`, `mctlassExInternalHandleWrapper::mctlass_hc_prenorm_gemm(at::Tensor const&, at::Tensor const&, at::Tensor&, int, int, int, at::Tensor&, std::optional<int>&, unsigned long)` | binary | ABI: sqr_sum non-const ref, num_splits optional ref, stream |
| `mctlassHcPrenormGemm<...>` | `libmctlassEx.so`, symbol `mctlassHcPrenormGemm<__maca_bfloat16, RowMajor, float, ColumnMajor, float, RowMajor, float, Sm80|Sm86, ScaleBiasKind 11, Kind 4>` | binary | frontend type: bf16 A, fp32 B/C, ScaleAvBv |
| `GemmHcPrenormOperator<...>` | `libmctlassEx.so`, symbol | binary | 128x128x32 / 128x32x32 tiles, instruction 16x16x8, 4 stages |
| `GemmHcPrenormDispatch<0/1>` | `libmctlassEx.so`, symbols | binary | arch dispatch; `mctlassExHcPrenormGemmBasic` gate |
| device kernel names | `HC_PRENORM_GEMM_W32A16_TN_128X128X32`, `HC_PRENORM_GEMM_W32A16_TN_128X32X32` | binary | log names; both TN |

## Tensor contract (verified from the wrapper's descriptor setup)

The pybind wrapper builds three `mctlassExMatrixLayout` descriptors with
hardcoded types and orders (disassembly of
`mctlass_internal_hc_prenorm_gemm`; no source line shipped):

| Tensor | Layout create | Order attribute | Effective contract |
|---|---|---|---|
| A | `type=2 (BF16), rows=M, cols=K, ld=K` | `ROW_MAJOR (1)` | bf16 `(M,K)` row-major |
| B | `type=3 (FP32), rows=K, cols=N, ld=K` | `COLUMN_MAJOR (0)` | fp32 `(K,N)` column-major, stride `(1,K)` |
| C | `type=3 (FP32), rows=M, cols=N, ld=N` | `ROW_MAJOR (1)` | fp32 `(M,N)` row-major |
| `sqr_sum` | data pointer only, set as `NORM_POINTER` | — | fp32 buffer; `(M,1)` or `(split,M,1)` |
| `num_splits` | 8-byte value set as `SPLIT_K`; `None`→1 | — | int split count |

Consequences:

- C is always described as a 2D `(M,N)` row-major matrix with `ld=N`. A 3D
  `(num_splits,M,N)` tensor works only because each split slice is contiguous
  after the previous one; the split stride is not in the descriptor and is
  applied by the kernel from `SPLIT_K`.
- `sqr_sum` has no shape/dtype descriptor; a `(split,M,1)` tensor is used
  through its base pointer and the split count. A wrong dtype or layout is not
  detected.
- The C API validates the descriptors (types 2/3/3, orders row/column/row)
  rather than the tensors, so passing an fp32 A or a bf16 B silently
  reinterprets memory. Any mismatch the wrapper itself produces returns
  `MCTLASS_EX_STATUS_INTERNAL_ERROR` (7).
- The wrapper passes `algo = nullptr` (default), `workspace = nullptr`,
  `workspaceSize = 0`, and the Python stream.

## C API dispatch and validation

`mctlassExHcPrenormGemmBasic` (`mctlassEx.h:356-367`) is implemented in
`libmctlassEx.so`. Disassembly of the arch gate shows:

```cpp
switch (get_arch()) {          // raw MACA major*100+minor
  case 0:  return GemmHcPrenormDispatch<0>(...);  // Sm80 instantiations
  case 1:
  case 2:  return GemmHcPrenormDispatch<1>(...);  // Sm86 instantiations
  default: return MCTLASS_EX_STATUS_NOT_SUPPORTED; // 5
}
```

`get_arch()` maps 1000-1099→0 (C500 family, including C550 and
xcore1008/1089), 1500-1599→1 except 1520→2 (C600 family), 1600-1699→3,
1700-1799→4, else 5. Therefore xcore1600 and later are rejected with status 5
by this API, while xcore1000 and xcore1500/1520 are accepted. The package ships
only `mctlassEx_xcore1000.mcfb` and `mctlassEx_xcore1500.mcfb` device fatbins.

`GemmHcPrenormDispatch<0>` then checks the descriptors:

- A type must be `2` (BF16), B type `3` (FP32), C type `3` (FP32);
- A order must be `1` (row-major), B order `0` (column-major), C order `1`
  (row-major).

Any failure returns status `7` (`MCTLASS_EX_STATUS_INTERNAL_ERROR`), not
`INVALID_DATATYPE`/`INVALID_LAYOUT`. It then builds the Arguments from the
layout rows/cols/ld and calls `mctlassHcPrenormGemm<...>::run`. A non-zero
status from `run` is also converted to `7`.

## Kernel selection and split-K

The concrete C++ type is:

```cpp
mctlassHcPrenormGemm<
  __maca_bfloat16, mctlass::layout::RowMajor,
  float,           mctlass::layout::ColumnMajor,
  float,           mctlass::layout::RowMajor,
  float, mctlass::arch::Sm80 /* or Sm86 */,
  ScaleType::ScaleAvBv,        // 11
  ScaleType::Nothing>          // 4, dead NormalScale
```

with kernels:

| Log name | Block | Warp | Instruction | Stages | arch |
|---|---|---|---|---|---|
| `HC_PRENORM_GEMM_W32A16_TN_128X32X32` | 128,32,32 | 32,32,32 | 16,16,8 | 4 | Sm80, Sm86 |
| `HC_PRENORM_GEMM_W32A16_TN_128X128X32` | 128,128,32 | 64,64,32 | 16,16,8 | 4 | Sm80, Sm86 |

Selection is a single `N` threshold, verified in `mctlassHcPrenormGemm::run`
disassembly: `N < 33` (i.e. `N <= 32`) takes the 128x32x32 branch; `N >= 33`
takes 128x128x32. There is no M or K branch in `run`; there is no split-K
bucket validation in `run` either — the split count is forwarded from the
descriptor into the Arguments and used by the kernel.

`num_splits` is therefore a runtime contract, not a compile-time kernel
choice. The vLLM-MetaX consumer records that only split-K buckets **1, 4 and
16** are verified; a generic SM-count heuristic produced 28 and triggered a
`MacaHcPrenormGemm` trap. This is exactly the "theoretically computable is not
actually supported" case: bind the bucket set to the package/SDK version and a
test. `num_splits=None` maps to 1 (no split) in the wrapper.

The epilogue type is `ScaleAvBv` (A per-row, B per-column, no bias, no AZP) with
`ElementCompute=float` and `ElementOutput=float`. The only per-row vector the
Python API supplies is `sqr_sum`; the formula by which `sqr_sum` and the
implicit per-column scale produce C is not documented in installed sources.
Treat `C = f(sqr_sum) * (A @ B)` as inferred, not verified; the exact
normalization is unknown until tested.

## Invariants

1. A is bf16 `(M,K)` row-major; B is fp32 `(K,N)` column-major (stride
   `(1,K)`); C is fp32 `(M,N)` row-major. `sqr_sum` is fp32.
2. `gemm_shapes` must have at least three entries; `M,N,K` are read as
   `gemm_shapes[0..2]` and bounds are not checked (`IndexError` otherwise).
3. C may be 2D or 3D; `sqr_sum` may be 2D or 3D. The split count is the only
   discriminator; the split slices must be contiguous.
4. `num_splits` must be one of the supported buckets (1, 4, 16 verified).
   `None` means 1.
5. The current Python stream is passed to the C API; the wrapper opens no
   workspace.
6. Do not pass other dtypes. The wrapper hardcodes A=BF16, B/C=FP32; the C API
   check cannot see the real tensor dtype.
7. C is overwritten; do not alias A, B or `sqr_sum`.

## Failure modes

| Symptom | Cause | Evidence |
|---|---|---|
| Device trap / illegal launch | unsupported `num_splits` (consumer saw 28) | `repo-vllm-metax-hc-prenorm`; kernel split forwarding |
| Wrong output, no exception | wrong C/sqr_sum shape, wrong split layout, or wrong dtype silently reinterpreted | wrapper descriptor setup (binary); no Python checks |
| Status 7, no Python detail | C API descriptor type/order mismatch (wrapper bug or direct C use) | `GemmHcPrenormDispatch<0>` disassembly |
| Status 5 on a newer chip | `get_arch()` enum >=3 (xcore1600+) | `mctlassExHcPrenormGemmBasic` disassembly |
| No error at import/call even with bogus kwargs | `_update_config` is `pass`; only six positional shapes/tensors are used | `HcPrenormGEMM.py:10-11`, `:18-35` |
| No fake implementation / torch dispatch registration | mctlassEx 0.1.1 calls the class directly | package layout |
| Formula mismatch | `sqr_sum` application is not documented; the epilogue is ScaleAvBv | binary kernel type; unverified formula |

## C550/C600 and public boundary

- C550 is family-inherited from C500 (same XCORE 1.0 / xcore1000 target); no
  C550 test exists and the package has no C550-specific blob.
- C600-family code is compiled (`Sm86` instantiations, `xcore1500` fatbin), and
  `get_arch()` accepts enum 1/2; no test exists. xcore1600+ is rejected.
- The Python surface is wheel-only; `SDK-3.8.2.6/include/mctlass/frontend_op/`
  does not contain an `hc_prenorm` header, and the public commit `3d125cdd`
  contains neither the Ex C API nor the kernel. All C++ names above come from
  the shipped binary's symbol table, not from a readable header. Source-file
  names embedded in the binary are `gemm_hc_prenorm.cpp`,
  `gemm_hc_prenorm_c500.cpp` and `gemm_hc_prenorm_c600.cpp`; none are shipped.

## Evidence locators

| Claim | Locator | Status |
|---|---|---|
| Python call and missing validation | `SDK-3.8.2.6/wheel/site-packages/mctlassEx/HcPrenormGEMM.py:18-35` | wheel, read |
| ABI and `None`→1 | `mctlassExIn...so`, symbol above; disassembly of the optional check | binary |
| A/B/C types and orders | wrapper disassembly: `MatrixLayoutCreate(type,rows,cols,ld)` + `ORDER` attribute | binary |
| `SPLIT_K`/`NORM_POINTER` attrs | `mctlassEx.h:160-161`; wrapper SetAttribute attr 0x12/0x13 | SDK + binary |
| Kernel types, tiles, stages | `libmctlassEx.so` symbols `mctlassHcPrenormGemm<...>` and `MacaHcPrenormMmaMultistage<...>` | binary |
| N<=32 branch | `mctlassHcPrenormGemm<...>::run` disassembly (`cmp $0x21`, `setl`) | binary |
| Split buckets 1/4/16 and trap | `repo-vllm-metax-hc-prenorm` consumer note | source-reported, consumer lab |
| Arch gate and statuses | `mctlassExHcPrenormGemmBasic` / `GemmHcPrenormDispatch<0/1>` disassembly; `get_arch()` | binary |
| Fatbins | `SDK-3.8.2.6/lib/mctlassEx_xcore1000.mcfb`, `mctlassEx_xcore1500.mcfb` | installed SDK |
| Public tree absence | `git cat-file -e 3d125cdd:include/mctlassEx/mctlassEx.h` and `.../frontend_op/` | public snapshot |

## Verbatim anchor

`HcPrenormGEMM.py:22-35`:

```python
        M, N, K = gemm_shapes[0], gemm_shapes[1], gemm_shapes[2]
        stream = torch.cuda.current_stream().cuda_stream
        self._update_config(**kwargs)

        layout_a = "T" if A.stride()[-1] == 1 else "N"
        layout_b = "T" if B.stride()[-1] == 1 else "N"
        layout_c = "T" if C.stride()[-1] == 1 else "N"
        layout = layout_a + layout_b + layout_c

        type_a = self.dtype_to_string(A)
        type_b = self.dtype_to_string(B)
        type_c = self.dtype_to_string(C)

        self._mctlass_op.mctlass_hc_prenorm_gemm(A, B, C, M, N, K, sqr_sum, num_splits, stream)
```

`layout_*`, `layout` and `type_*` are dead; the call passes only tensors, M/N/K,
`sqr_sum`, `num_splits` and the stream.

## Evidence

- `sdk-maca-3-8-2-6` — package path and symbol strings (source-reported for behavior).
- `repo-vllm-metax-hc-prenorm` — split-K 1/4/16 constraint and trap case.

## Related

`technique-split-k`, `pattern-wave-tail`, `kernel-rmsnorm`.

## 相关卡与参考

- [kernel-rmsnorm](../../shared/operators/rmsnorm.md)
- [technique-split-k](../../shared/optimizations/split-k.md)
- [pattern-wave-tail](../../shared/runbooks/wave-tail.md)
- [lang-mctlass](../../shared/guides/mctlass.md)
- 旧 Wiki 固定来源：`wiki/api/mctlass-ex-hc-prenorm-gemm.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：mctlass, mctlass-ex, hc-prenorm-gemm, split-k, api-contract, limitations。
