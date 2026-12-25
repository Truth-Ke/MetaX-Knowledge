---
type: API
title: MCTlassEx masked grouped GEMM
description: MCTlassEx masked grouped GEMM：固定 MxNxK 每组 + mask[g] 限制有效行、与 contiguous/MoE 语义区分、Python/C++ 分派与未构建 consumer 边界；保留 contract masked-grouped-gemm-api 并核对 manifest 与本地 SGLang 消费者。
tags:
- task.lookup
- task.implementation
- topic.operators
- topic.quantization
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-masked-grouped-gemm.md#L1-L506
  locator: wiki/api/mctlass-ex-masked-grouped-gemm.md
  role: reference
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: doc-mcoplib-gemm-tn-configure
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-gemm-tn-configure.md#L1-L30
  locator: sources/docs/mcoplib-gemm-tn-configure.md
  role: reference
- key: doc-mcoplib-code-structure
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-code-structure.md#L1-L22
  locator: sources/docs/mcoplib-code-structure.md
  role: reference
- key: repo-vllm-metax-release-notes
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/vllm-metax/release-notes.md#L1-L46
  locator: sources/repos/vllm-metax/release-notes.md
  role: reference
- key: repo-mctlass-readme-mx
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md
  role: reference
- key: repo-sglang-mctlass
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/sglang/README.md#L1-L84
  locator: sources/repos/sglang/README.md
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
- key: local-sglang-ep-moe
  snapshot: kernel-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L1-L3340
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py
  role: implementation
aliases:
- api-mctlass-ex-masked-grouped-gemm
- MaskedGroupedGEMM
- masked_group_gemm
- MacaMaskedGroupedGemm
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: masked-grouped-gemm-api
  operator: masked-grouped-gemm
  match:
    grouping: masked
    layout: row-major C, row-major A, column-major B
    dtype:
    - int8
    - fp8
    - bf16
    - int4
    mask: required
  pending:
  - mask_dtype
  - n_group_derivation_for_int8
  - unpacked_scale_a_addressing
  - blockwise_kernel_headers
  - num_blocks_signal_semantics
  boundary: Masked grouped GEMM only. Contiguous grouped GEMM is seg_indptr-based and the array-of-pointers MacaGemmGrouped is a different API. Unsupported Python dtype combinations return None without launching; unsupported C++ shapes compile to a no-op.
  semantics: fixed [M,N,K] GEMM per group tile; mask[g] is the per-group valid-row count and disabled rows are neither computed nor stored
  fields:
    gemm_shapes: fixed [M,N,K]; n_group defaults to 1 and is a C-side parameter, not a Python argument of get_kernel_mn
    mask: int32[n_group]; mask[g] in [0, M]; the kernel reads it on device, never validates it
    scales: 'blockwise: config scale_a/scale_b with 1D/1D or 1D/2D flags; int8: optional pointers, packed A scale lives in the last 4 bytes of each A row'
  evidence:
  - sdk-maca-3-8-2-6
  - doc-mcoplib-gemm-tn-configure
  - repo-vllm-metax-release-notes
constraints:
- 'Masked means a fixed per-group MxNxK GEMM bounded by a row count: mask[g] (int32) is the number of valid rows of group g, not a seg_indptr table. A/B/C are (n_group, M, K)/(n_group, N, K)/(n_group, M, N).'
- The only masked threadblock mainloop with a body is i8 TN 128x128x256 (A RowMajor, B ColumnMajor, A/B int8, C RowMajor bf16). Any other shape, layout or dtype selects the empty MacaMaskedGroupedMmaMultistage primary, so the kernel compiles and writes nothing.
- MacaMaskedGroupedGemm::operator() walks ceil(mask/640) 640-row chunks, but the unrolled MMA_REPEAT/MMA_10_REPEAT sequence has exactly 60 slots; mask > 38400 rows is silently truncated.
- There is no masked frontend_op header. mctlass_ex.h includes only gemm_scale, moe and contiguous_grouped frontends; the masked surface is gemm/kernel + gemm/device plus the prebuilt mctlassEx pybind.
- Python non-blockwise dispatch requires A int8, B int8/quint4x2 and C bf16; every other combination returns None. Blockwise requires C bf16 and config['scale_a']/['scale_b'] (KeyError otherwise).
- The type_b/type_a == 'fp8' test in MaskedGroupedGEMM.py:102 is unreachable (dtype_to_string returns float8_e4m3fn for torch FP8), so mctlass_fp8_blockwise_masked_group_gemm is never called by this wrapper.
- avg_mask, num_blocks and signal have no member in the SDK MacaMaskedGroupedGemm::Arguments/Params; they exist only on the pybind/C-API surface.
- The SDK per-shape masked Mma fuses scale/bias/store itself; the kernel-level Epilogue object is constructed but never called (the epilogue call is commented out).
- 'Consumer reachability (SGLang `5e6ce8f9`): live direct call in `deep_gemm.py:496-616` (`_run_masked_int8_int4_gemm`: bf16 A bitcast to int8, w13/w2 `quint4x2`, `A_packed=True`, `scale_b` only, optional SBO). Dead at the pin: `entrypoint.py:168-213` clamp/overlap branches (their only caller, `_run_masked_gemm_mx`, is never dispatched; the clamp block is commented at `deep_gemm.py:1328-1330`) and `ep_moe_kernels.py:2841-2868` (imported, never called). `ep_moe_kernels.py:30-31` imports both masked/contiguous classes and mcoplib unconditionally at module load.'
public_api:
- MacaDefaultMaskedGroupedGemm / MacaMaskedGroupedGemmAdapter / MaskedGroupedGEMM
claims:
- id: contract-masked-grouped-gemm-api
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-header-manifest
  - sdk-maca-3-8-2-6
  - local-sglang-ep-moe
  locator: wiki/api/mctlass-ex-masked-grouped-gemm.md#L32
  note: masked grouped contract 保留 operator/边界；固定 MxNxK 每组 + mask[g] 有效行；SDK 3.8.2.6 headers/frontend_op 与 mctlassEx wheel 是主要证据；manifest 有 maca_default_gemm_masked_grouped.h/maca_masked_grouped_gemm_adapter.h/mctlassEx.h；SGLang dab23465 ep_moe 使用 MaskedGroupedGEMM 且 A_packed=True。未运行。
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
  note: manifest 中存在 masked/Ex 关键路径（gemm/kernel/maca_default_gemm_masked_grouped.h、gemm/device/maca_masked_grouped_gemm_adapter.h、epilogue/thread/maca_linear_combination_scale.h、mctlassEx/mctlassEx.h）；public 3d125cdd 无任何 masked/Maca 扩展/Ex 文件。
- id: masked-consumer-boundary
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
    framework: sglang
    branch: v0522
    commit: dab234654b0630d30c7041d0239154188b20c35c
  evidence:
  - local-sglang-ep-moe
  - wiki
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py#L2781-L2811 (dab23465)
  note: 本地 dab23465 的 m_grouped_gemm_nt_masked 在 2781-2811 创建 MaskedGroupedGEMM 并传 A_packed=True/B_packed=False；arch==80/86 仅转置 scale 不选 kernel；mcoplib masked 配置未构建；C550/C600 未验证，无性能结论。
---
# MCTlassEx masked grouped GEMM

## 核心结论

- masked grouped GEMM 计算每组的固定 M×N×K GEMM，并用 mask[g] 行数限制有效行；它不同于 contiguous grouped 的 ragged seg_indptr，也不同于 mctlassMoeGemm。公开处理面是 `MacaDefaultMaskedGroupedGemm`/`MacaMaskedGroupedGemmAdapter`/Python `mctlassEx.MaskedGroupedGEMM`。
- public 3d125cdd 无任何 masked 文件；实现证据来自 SDK 3.8.2.6 的 `gemm/kernel/maca_default_gemm_masked_grouped.h`、`gemm/device/maca_masked_grouped_gemm_base.h`、`..._adapter.h`、`epilogue/thread/maca_linear_combination_scale.h` 与 `mctlassEx/mctlassEx.h`。固定 manifest 中这些路径存在，但 headers 未随仓分发。
- `MacaDefaultMaskedGroupedGemm` 有 24 个模板参数，唯一特化固定 complex transforms 为 kNone 并要求非复 accumulator；Python `MaskedGroupedGEMM` 做 arch==80/86 的 scale 转置，但该判断不选择 kernel；wheel 的 kernel 实例化是 binary-only，header 契约不等于实际 dispatch。
- 本地 SGLang `dab23465` 是 live Python consumer：`ep_moe_kernels.py:31` 导入 `MaskedGroupedGEMM`，`m_grouped_gemm_nt_masked` 在 :2781-2811 创建实例并传入 `A_packed=True, B_packed=False`；另有 `fused_moe_triton_kernels`/deep_gemm wrapper 路径。旧 Wiki 记录 cr1 `5e6ce8f9` 的直接 entrypoint 分支为 dead；本地 v0522 核对为 live。
- mcoplib 的 masked 配置在 HEAD `39511c53` 未构建（source-only）；C550 family-inherited 无测试，C600/xcore1500 编译但未测。

## 适用条件与反例

- 不要将 masked grouped 与 contiguous grouped 互换：mask 语义（固定 tile + mask[g]）与 ragged seg_indptr 完全不同；错配会算错行或读入无效数据。
- 不要仅凭 Python arch==80/86 判断就认为选择/支持了某 kernel；该判断只转置 scale 布局，实际 dispatch 在闭源 wheel binary 中，需验证具体组合。
- SGLang `m_grouped_gemm_nt_masked` 传 `A_packed=True` 与打包的 int8 量化数据；consumer 参数契约（packed/scale）必须与 API 匹配，不能只看形状。
- mcoplib masked 配置未 build；C550/C600 无主机测试；无性能数据，不给 preferred。

## 契约与变体核对

| contract | operator | match / pending / boundary | 说明 |
|---|---|---|---|
| `masked-grouped-gemm-api` | `masked-grouped-gemm` | `match={"dtype": ["int8", "fp8", "bf16", "int4"], "grouping": "masked", "layout": "row-major C, row-major A, column-major B", "mask": "required"}`; `pending=['mask_dtype', 'n_group_derivation_for_int8', 'unpacked_scale_a_addressing', 'blockwise_kernel_headers', 'num_blocks_signal_semantics']`; boundary=Masked grouped GEMM only. Contiguous grouped GEMM is seg_indptr-based and the array-of-pointers MacaGemmGrouped is a different API. Unsupported Python dtype combinations return None without launching; unsupported C++ shapes compile to a no-op. | fixed [M,N,K] GEMM per group tile; mask[g] is the per-group valid-row count and disabled rows are neither computed nor stored |

## 证据与验证边界

- 本地 manifest 核对 SDK 路径 `gemm/kernel/maca_default_gemm_masked_grouped.h`、`gemm/device/maca_masked_grouped_gemm_adapter.h`、`epilogue/thread/maca_linear_combination_scale.h`、`mctlassEx/mctlassEx.h` 存在；public 3d125cdd 无这些 masked/Maca 扩展文件。
- 旧 Wiki `wiki/api/mctlass-ex-masked-grouped-gemm.md` 逐行读 SDK headers 与 mctlassEx 0.1.1 wheel（2026-11-30）；本仓无法离线读取 SDK-only headers/闭源库。
- 本地 SGLang `dab23465` ep_moe_kernels.py:31,2781-2811 已通过 git show 核对；旧 cr1 5e6ce8f9 remote-only 证据保留为 provenance。
- 路径约定：文中 `SDK-3.8.2.6/...` 指旧 Wiki 记录的本机 MACA SDK 3.8.2.6 树（专有 headers/binaries 未随仓分发；文件存在性/哈希以固定 header manifest 为准）；`public-mcTlass-3d125cdd/...` 指本地 public mcTlass 3d125cdd；`old-source:` 指本仓本地不可用的旧来源路径；这些不等同于当前设备 MACA 3.10.1.11。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-ex-masked-grouped-gemm.md#L1-L506)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：SDK 3.8.2.6 masked headers 与 libmctlassEx.so 未离线提供；24 模板参数、唯一特化与 wheel 实例化只能引用旧 Wiki/二进制记录；未做 C500/C550 数值运行；mask 边界（mask=0/越界/多组空）、scale 轴与 packed A 语义未上机验证；mcoplib masked 配置在 HEAD 未构建；SGLang 仅本地 v0522 dab23465 核对，cr1 5e6ce8f9 本地缺失。

## 详细技术参考（固定旧 Wiki 快照）

Masked grouped GEMM computes a fixed `M×N×K` GEMM per group and uses a per-group
row count `mask[g]` to bound the valid rows. It is not the ragged `seg_indptr`
problem of `mctlassContiguousGroupedGemm`, and it is not `mctlassMoeGemm`. The
public snapshot `3d125cdd` contains no masked file at all; everything below is
the installed SDK (`SDK-3.8.2.6`, MCTLASS 2.10.0 headers) plus the prebuilt
`mctlassEx 0.1.1` wheel.

## C++ surface

`MacaDefaultMaskedGroupedGemm` has 24 template parameters (forward declaration
at `gemm/kernel/maca_default_gemm_masked_grouped.h:37-91`); the only
specialization fixes both complex transforms to `kNone` and requires a
non-complex accumulator (`:141-165`):

```cpp
// gemm/kernel/maca_default_gemm_masked_grouped.h:37-91 (declaration)
template <
  typename ElementA_, typename LayoutA_, ComplexTransform TransformA, int kAlignmentA,
  typename ElementB_, typename LayoutB_, ComplexTransform TransformB, int kAlignmentB,
  typename ElementC_, typename LayoutC_, typename ElementAccumulator,
  typename OperatorClass, typename ArchTag, typename ThreadblockShape,
  typename WarpShape, typename InstructionShape, typename EpilogueOutputOp,
  typename ThreadblockSwizzle, int Stages,
  GroupScheduleMode GroupScheduleMode_ = GroupScheduleMode::kDeviceOnly,
  typename Operator = typename device::DefaultGemmConfiguration<...>::Operator,
  SharedMemoryClearOption SharedMemoryClear = SharedMemoryClearOption::kNone,
  typename PermuteDLayout = layout::NoPermute, typename Enable = void>
struct MacaDefaultMaskedGroupedGemm;

// gemm/kernel/maca_gemm_masked_grouped.h:23-28
template <typename Mma_, typename Epilogue_, typename ThreadblockSwizzle_>
struct MacaMaskedGroupedGemm;
```

`kInternalTranspose = is_same<LayoutC, ColumnMajor>` (`:167`); the
specialization maps A/B through `kernel::detail::MapArguments`
(`:169-178`), builds
`kernel::MacaDefaultMaskedGemm<..., SplitKSerial=true, GatherA=false,
GatherB=false, ScatterD=false, PermuteDLayout>::GemmKernel`
(`:181-204`) and wraps it as
`MacaMaskedGroupedGemm<Mma, Epilogue, ThreadblockSwizzle>` (`:207-209`).
`MacaDefaultMaskedGemm` (`maca_default_masked_grouped_gemm.h:155-182`) is in
turn specialized only for `arch::OpClassTensorOp, arch::Sm80` and
`static_assert`s a row-major `LayoutC` (`:161-163`).

Device layer: `MacaMaskedGroupedGemmAdapter<GemmKernel_>`
(`gemm/device/maca_masked_grouped_gemm_adapter.h:21-22`) forwards to
`MacaMaskedGroupedGemmBase<GemmKernel>` (`maca_masked_grouped_gemm_base.h:34-35`).

## Line-level map

All paths are SDK `SDK-3.8.2.6/include`; prefixes used below:
`PY` = `SDK-3.8.2.6/wheel/site-packages/mctlassEx/`,
`EX` = `mctlassEx/mctlassEx.h`, `K` = `mctlass/gemm/kernel/`,
`D` = `mctlass/gemm/device/`, `T` = `mctlass/gemm/threadblock/`,
`E` = `mctlass/epilogue/threadblock/`. None of these files exists in public
`3d125cdd`.

| Symbol | path:line-line | Role |
|---|---|---|
| `MaskedGroupedGEMM` | `PY/MaskedGroupedGEMM.py:5-138` | Python wrapper; one `mctlassExInternalHandleWrapper` |
| `_update_config` defaults | `PY/MaskedGroupedGEMM.py:10-37` | A_packed/B_packed/use_fp8/is_scale_*_1d/is_blockwise/n_group/avg_mask/single_batch_overlap/num_blocks/scale_*_layout |
| `get_kernel_mn` | `PY/MaskedGroupedGEMM.py:56-61` | caches M/N/K, calls `mctlass_masked_group_gemm_get_kernel_mn(A,B,C,M,N,K,avg_mask,single_batch_overlap)` |
| `__call__` | `PY/MaskedGroupedGEMM.py:63-138` | layout strings from last stride, dtype branch, scale transpose, dispatch |
| blockwise branch | `PY/MaskedGroupedGEMM.py:90-114` | C bf16 only; arch 80/86 transposes non-k-major scales; `fp8` sub-test unreachable; else generic blockwise |
| int8 branch | `PY/MaskedGroupedGEMM.py:115-138` | A int8 + B int8/quint4x2 + C bf16; packed flags null a scale; signal only if single_batch_overlap |
| masked C enums | `EX:48-52, 82-92, 100-124` | masked algo, dtypes, epilogue types incl. BLOCKWISE1D1D=100 / 1D2D=101 |
| desc attributes | `EX:141-166` | scale/type pointers, SINGLE_BATCH_OVERLAP=16, SIGNAL=17, SPLIT_K=18, A/B_SCALE_ORDER=20/21, NUM_BLOCKS=22 |
| `mctlassExMaskedGroupGemmGetBlocksizeMN` | `EX:258-266` | C API: layouts + n_group + avg_mask -> blocksize_m/n |
| `mctlassExMaskedGroupGemmBasic` | `EX:268-282` | C API: desc + A/B/C layouts + mask + avg_mask + n_group + algo + workspace + stream |
| `MacaDefaultMaskedGroupedGemm` decl | `K/maca_default_gemm_masked_grouped.h:37-91` | 24-parameter kernel config |
| its real-valued spec | `K/maca_default_gemm_masked_grouped.h:141-210` | MapArguments + MacaDefaultMaskedGemm + MacaMaskedGroupedGemm |
| `MacaMaskedGroupedGemm` | `K/maca_gemm_masked_grouped.h:23-28` | kernel: Mma/Epilogue/Swizzle |
| kernel `Arguments` | `K/maca_gemm_masked_grouped.h:80-144` | mode, problem_size, batch_count, epilogue, A/B/C/D, lda, ldb, mask (no ldc/ldd, no scale) |
| kernel `Params` | `K/maca_gemm_masked_grouped.h:151-243` | iterators params, mask, semaphore=workspace; default ctor `mask(mask)` at :197 |
| `can_implement` | `K/maca_gemm_masked_grouped.h:261-308` | alignment from problem_size only; kAlignmentC=kAlignmentA |
| `operator()` | `K/maca_gemm_masked_grouped.h:321-415` | mask load, bidy guard, 640-row chunk loop, 60 unrolled MMA repeats |
| `MacaMaskedGroupedGemmBase` | `D/maca_masked_grouped_gemm_base.h:34-35` | device base |
| grid computation | `D/maca_masked_grouped_gemm_base.h:71-93` | ThreadblockSwizzle tiled shape + split-K rounding |
| `run()` grid | `D/maca_masked_grouped_gemm_base.h:302-361` | `m = problem_size.n(); n = problem_size.m(); m = 640;` (:310-312), grid `(ceil(n/kTileN), 5, batchsize)` (:336) |
| `MacaMaskedGroupedGemmAdapter` | `D/maca_masked_grouped_gemm_adapter.h:21-22` | adapter |
| `kInternalTranspose` | `D/maca_masked_grouped_gemm_adapter.h:27-28` | true for **RowMajor** C (opposite of the dense/contiguous convention) |
| `to_underlying_arguments` | `D/maca_masked_grouped_gemm_adapter.h:95-102` | `args.transposed_problem()` when true |
| masked Mma primary | `T/maca_masked_grouped_mma_multistage.h:49-112` | **empty** `operator()`, no MMA |
| masked Mma i8 TN 128x128x256 | `T/maca_masked_grouped_mma_multistage/maca_masked_grouped_mma_multistage_i8_tn_128x128x256.h:53-745` | only real masked mainloop + fused epilogue |
| default grouped Mma | `T/maca_default_masked_grouped_mma.h:119-164` | TensorOp, row-major C assert, `DefaulMacaMaskedGroupedMma` (sic) |
| masked epilogue primary | `E/maca_masked_group_epilogue_direct_store/maca_masked_group_epilogue_direct_store_base.h:76-90` | empty `operator()` |
| masked epilogue i8 | `E/maca_masked_group_epilogue_direct_store/maca_masked_group_epilogue_direct_store_i8_tn_128x128x256.h:31-306` | shape-gated, different signature, never called by the kernel |
| epilogue wrapper | `E/maca_default_epilogue_tensor_op.h:149-181` | `MacaMaskedGroupedDefaultEpilogueTensorOp` -> masked direct store |
| dead mcoplib config | `mcoplib/op/sglang/include/gemm_tn_configure.h:20-95` | builds exactly this config; zero includers at HEAD |

## Mechanism

### Call chain

```
MaskedGroupedGEMM.__call__
  -> mctlass_masked_group_gemm            (pybind, signature in
     mctlassExIn.cpython-312-x86_64-linux-gnu.so:
     A,B,C,optional scale_a,optional scale_b,mask,stream,avg_mask,optional signal,num_blocks)
  -> mctlassExMaskedGroupGemmBasic        (C API, EX:268-282)
  -> MacaMaskedGroupedGemmAdapter<GemmKernel>
  -> MacaMaskedGroupedGemmBase<GemmKernel> (grid/launch)
  -> kernel::MacaMaskedGroupedGemm<Mma,Epilogue,GemmBatchedIdentityThreadblockSwizzle>
  -> threadblock::MacaMaskedGroupedMmaMultistage<128x128x256,...> (per-shape, fused store)
```

The pybind -> `mctlassExMaskedGroupGemmBasic` hop is **inferred** from the
exported symbol name and argument shape; the wheel is binary-only, so the
exact internal call path and the kernel it instantiates are unverified.

Because `kInternalTranspose` is true for a row-major C, every adapter entry
point calls `Arguments::transposed_problem()` (`maca_gemm_masked_grouped.h:135-143`):
`problem_size.m/n`, `ptr_A/ptr_B` and `lda/ldb` are swapped; `mask` is not
touched. The kernel then re-swaps when it calls the Mma
(`problem_size.n()` as `M`, `problem_size.m()` as `N`, `ldb` as `A` stride,
`lda` as `B` stride, `maca_gemm_masked_grouped.h:356-366`). Net effect for the
usual row-major-C call: A is the `(n_group, M, K)` activation and B is the
`(n_group, N, K)` weight, exactly as the Python arguments are named.

### Mask semantics (kernel-level)

`maca_gemm_masked_grouped.h:321-415`:

1. `batch = blockIdx.z`; `mask_value` is loaded with one predicated 32-bit load
   `params.mask + batch` (`:341-347`). There is no host-side mask validation.
2. `if (bidy > (mask_value / Mma::kTileM)) return;` (`:349`) — a block whose
   128-row tile is beyond the group's valid rows returns without writing.
3. `total_block_m = 640`; `num_iter = ceil(mask_value / 640)` (`:350-351`).
   Each iteration computes one 640-row chunk; `mask_value - 640*iter` is passed
   as the effective M.
4. The body is `MMA_REPEAT(0..9)` plus `MMA_10_REPEAT(1..5)` (`:400-414`),
   i.e. 10 + 5x10 = 60 hard unrolled iterations. `MMA_REPEAT(i)` returns when
   `iter >= num_iter` (`:353-355`). Therefore `mask_value > 60*640 = 38400`
   silently drops rows; `mask_value <= 0` returns immediately.
5. Per iteration the offsets are `ptr_B + 640*ldb*iter`,
   `ptr_C + 640*problem_size.m()*iter` and the Mma's `Aptr`/`Cptr` both advance
   by 640 rows; the last chunk is bounded by `mask_value - 640*iter`.

So a mask value is a row **count**, and grid.y is fixed at
`ceil(640/128) = 5`; it is not derived from the mask. The C-side
`mctlassExMaskedGroupGemmGetBlocksizeMN` result (`blocksize_m`,
`blocksize_n`) does not feed the launch in these headers.

### The only implemented threadblock kernel

`MacaMaskedGroupedMmaMultistage<BlockShape,...>` is specialized when
`BlockShape == 128x128x256`, `IteratorA::Layout == RowMajor`,
`IteratorB::Layout == ColumnMajor`, and both iterator elements are `int8_t`
(`T/.../maca_masked_grouped_mma_multistage_i8_tn_128x128x256.h:53-69`).
Constants (`:100-127`): tile 128x128x256, `kStage=4`, 256 threads, 4 warps of
64, `kWaveM=2`, `kWaveN=2`, `kABSize=32768`, `kLdgNum=8` (2 chunks/stage),
`kLdsNumPerK=4`, `MMA_M=MMA_N=4`, `kSmemSize=65536` (64 KiB static shared) and
`total_block_m=640`.

Pipeline: the prologue issues 8 x 16-byte A chunks and 8 x 16-byte B chunks
per thread (two per stage) into four shared stages and loads the stage-0/1
fragments; the main loop runs `ceil(K/256)-1` tiles of
`ldg -> lds -> 16x MMA_16x16x16_I8` per stage with `arrive_gvmcnt` /
`arrive_bsmcnt` / `__builtin_mxc_barrier_inst()` barriers, then a drained final
tile. The accumulator is `AccumType accum[4][4]` (4 x 4 int4 vectors = 64 int32) and is packed as
`output[i][j] = accum[i/4][j][i%4]` for `i<16`, `j<4` (`:701-709`) — 16 x 4
int32 per thread, matching `MacaMaskedGroupedGemm::kAccumVecSize = 16`.

### Fused epilogue (inside the Mma)

The per-shape Mma does the epilogue itself (`:644-744`):

- A row scale is copied to shared at `fuse_smem + wave*64` from
  `scale_a + (batch*M_orig + bidy*128 + 640*iter + ldg_offset)*(lda/4) + K/4`
  in **float** units (`:686-692`). This is the packed convention: for
  `lda = K+4` bytes the scale sits in the last 4 bytes of the A row.
- B is a per-column scale loaded at
  `scale_b + batch*N + stg_col + bidx*128`, `stg_col = (tid%16)*4 +
  (wave%2)*64` (`:693-698`), i.e. `scale_b` is `[n_group][N]` fp32.
- `out[i] = output_op(accum_i, v_scale_b, frag_scale_a[i], v_bias, v_azp_adj,
  s_azp[i])` (`:725-732`). `v_bias` and `v_azp_adj` are declared but never
  loaded (`:680-685`); `mctlass::Array` has no user-provided default ctor here
  (the `Array(){}` at `mctlass/array.h:354` is inside `#if 0`), so
  default-initialization leaves the fragment uninitialized, and the 6-argument
  `MacaLinearCombinationScale::operator()` (which always converts and adds
  `bias`, `epilogue/thread/maca_linear_combination_scale.h:142-193`) reads
  uninitialized values. This is a header-level defect.
- C is stored directly: `c_ptr = C + batch*M_orig*N`, `mC = (M,N)` stride
  `(N,1)`, tile `(bidy,bidx)`, rows `stg_row[i] = lane/16*16 + (wave/2)*64 +
  (i%4)*4 + i/4`, column `stg_col`, predicated on `row < row_limit` and
  `col < col_limit` (`:736-744`).

Consequently the kernel-level `Epilogue` object (`maca_gemm_masked_grouped.h:393-398`)
and its `MacaMaskedGroupGemmEpilogueDirectStore` are dead in this path: the
separate-store call is commented out at `:367-376`.

## Tensor contract

| Tensor | Header-verified requirement | Evidence |
|---|---|---|
| A | `(n_group, M, K)` int8; read as `M x lda` with `a_ptr = A + batch*M*lda` | threadblock `:207-214` |
| B | `(n_group, N, K)` int8; `b_ptr = B + batch*N*ldb`, read as `(N, ldb)` stride `(ldb,1)` | threadblock `:210, :216-218` |
| C | `(n_group, M, N)` bf16, row-major; `c_ptr = C + batch*M_orig*N` | threadblock `:736-739` |
| mask | `int32[n_group]`; `mask[g]` in `[0, M]` | kernel `:341-351` |
| scale_a | fp32, row-addressed with `lda/4` stride and `+K/4` offset (packed A) | threadblock `:686-692` |
| scale_b | fp32 `[n_group][N]`, contiguous in N | threadblock `:693-698` |
| lda/ldb | byte strides of int8 rows; `K` unpacked, `K+4` packed | kernel call `:363-364`, threadblock `:207-210` |

The Python-level `a_scales (n_group, M, 1)` form is not what the visible
kernel's addressing computes; how the pybind maps an unpacked scale tensor onto
this formula is **unverified** (binary only). `n_group` is likewise not passed
by the Python int8 call (`MaskedGroupedGEMM.py:128-137`); it must be derived in
the pybind from tensor shapes, which cannot be checked here.

## Python dispatch and dead branches

- Layouts are three characters from `A.stride()[-1]==1` etc.
  (`MaskedGroupedGEMM.py:74-77`); they are computed but never passed to any
  backend call.
- Blockwise (`:90-114`): gated only on `type_c == "bfloat16"`. A blockwise call
  with a non-bf16 C falls out of the whole `if/elif` and returns `None`
  silently. Missing `scale_a`/`scale_b` keys raise `KeyError` before launch.
- `type_b == "fp8" and type_a == "fp8"` (`:102`) is dead through
  `MaskedGroupedGEMM.__call__`: `dtype_to_string` (`:51-54`) returns
  `float8_e4m3fn` for torch FP8, not `fp8`. The pybind method itself is
  exposed on `mctlassExInternalHandleWrapper`, but every fp8 blockwise call
  through this wrapper takes `mctlass_blockwise_masked_group_gemm`
  (`:109-113`), so `mctlass_fp8_blockwise_masked_group_gemm` is unreachable
  from `__call__`.
- Int8 (`:115-138`): requires A int8, B int8 **or quint4x2**, C bf16.
  `A_packed`/`B_packed` replace the corresponding scale with `None`;
  `single_batch_overlap` forwards `config["signal"]`, otherwise `None`;
  `num_blocks` is forwarded last. `avg_mask` is forwarded separately.
- `use_fp8` is defaulted (`:18-19`) and never read. `get_kernel_mn` does not
  pass `n_group` (`:61`). `check_shape` is a TODO returning `True` (`:39-41`).
  `get_gemm_type` returns `self.layout` (`:48-49`), but `layout` is a local of
  `__call__`, so calling it raises `AttributeError`.
- `get_kernel_mn` returns the pybind result of
  `mctlass_masked_group_gemm_get_kernel_mn(A,B,C,M,N,K,avg_mask,sbo)`; the
  prebuilt symbol mangles to `(Tensor const&, Tensor const&, Tensor&, int,
  int, int, int, bool)`. Mapping it to `mctlassExMaskedGroupGemmGetBlocksizeMN`
  (which also takes `n_group` and fills two ints) is **unverified**.

## Invariants and wrong-argument behavior

1. `mask` must be int32 with at least `n_group` entries, and `mask[g] <= M`.
   A bad mask yields wrong output with no error; a mask above 38400 rows is
   truncated to 60 chunks.
2. A/B/C must cover `n_group` groups at the row strides above. `n_group` must
   satisfy the kernel's grid.y/z <= 65535 check
   (`D/maca_masked_grouped_gemm_base.h:101-120`); otherwise
   `kErrorInvalidProblem`.
3. `K` should be a multiple of 256. The per-shape predicates test only the
   first byte of a 16-byte chunk (`current_k, K, MACA_ICMP_SLT`) and the loop
   runs `ceil(K/256)` tiles, so a ragged K over-reads and accumulates data
   past K rather than zero-filling.
4. Only `A RowMajor + B ColumnMajor + C RowMajor`, A/B int8, C bf16, and
   threadblock 128x128x256 are implemented. Any other C++ instantiation
   compiles against the empty primary Mma (`T/maca_masked_grouped_mma_multistage.h:107-111`)
   and writes nothing — a silent no-op, not a compile error.
5. `MacaMaskedGroupedGemm::can_implement` checks only operand alignment derived
   from `problem_size` (`:270-307`), not the launch grid; the base adds the
   grid.y/z bound. Neither validates `mask`, `n_group`, or scale pointers.
6. Mixing packed and separate scales is silent: the kernel has one scale_a
   address formula (packed); a separate tensor is only supported if the pybind
   compensates (unverified).

## Failure modes

- **Compiles but does nothing**: any masked threadblock shape other than
  128x128x256, any A/B layout other than TN, or any non-int8 element pair.
  `MacaMaskedGroupedMmaMultistage`'s primary `operator()` has an empty body and
  `MacaMaskedGroupGemmEpilogueDirectStore`'s primary `operator()` is empty too.
- **Silent early returns**: `bidy` beyond `mask/128`; `iter >= num_iter`;
  `row_limit <= 0 || col_limit <= 0` (`:224-226`); the Mma's own bidy guard
  duplicates the kernel's (`:199`).
- **Truncation**: 60 x 640 rows maximum.
- **Dead parameters in the header path**: `avg_mask`, `num_blocks`, `signal`,
  `single_batch_overlap`, `is_scale_*_1d`, `A_packed`/`B_packed`,
  `scale_a_layout`/`scale_b_layout` (they reach the pybind/C API, not
  `MacaMaskedGroupedGemm::Arguments`). `GroupScheduleMode_` is dropped
  entirely; `GatherA/B` and `ScatterD` are hard-coded `false`; `Operator`,
  `SharedMemoryClear` and `PermuteDLayout` are forwarded (`:181-204`).
- **Python**: blockwise + non-bf16 C -> `None`; missing scale keys -> `KeyError`;
  non-matching dtype -> `None`; `get_gemm_type()` -> `AttributeError`;
  `check_shape()` always true.
- **Defects**: uninitialized `v_bias`/`v_azp_adj` in the fused epilogue;
  `Params()` self-initializes `mask(mask)` (`:197`); kernel epilogue never
  invoked; `mask` is not swapped by `transposed_problem()` (it is symmetric, so
  harmless).
- **Arch/SDK guards**: the SDK `arch.h` defines only Sm50..Sm86; the masked
  threadblock hardcodes `arch::Sm80` and the default kernel specialization is
  `arch::Sm80` only. The Python `arch == 80 or arch == 86` test only chooses
  whether to transpose non-k-major scales.

## MACA vs public/CUTLASS boundary

- Public `3d125cdd` has **no** `maca_*masked*`, `maca_*contiguous*`, or any
  `frontend_op/` file. It has only the CUTLASS-derived array-of-pointers
  grouped scaffolding (`gemm/device/gemm_grouped.h`,
  `gemm/kernel/gemm_grouped.h`, `gemm/kernel/default_gemm_grouped.h`,
  `gemm/device/base_grouped.h`), which is not used by this API.
- Inherited CUTLASS names in the masked path: `MapArguments`,
  `DefaultGemmConfiguration`, `GemmBatchedIdentityThreadblockSwizzle`,
  `MacaMmaBase`, `Kernel<GemmKernel>`.
- MACA-specific: the `maca_*` threadblock, the `__builtin_mxc_ldg_b128_bsm*`
  staging, `__builtin_mxc_barrier_inst`, `BUILTIN_MMA_16X16X16_I8`, the 640-row
  chunking, and the fused scale/store epilogue.
- The blockwise masked kernels are **not in the installed header set**
  (`grep -ri blockwise SDK-3.8.2.6/include/mctlass` hits only
  `epilogue/thread/scale_type.h`); their implementation lives in the prebuilt
  `mctlassEx` binary, or elsewhere. `MCTLASS_EX_EPILOGUE_TYPE_BLOCKWISE1D1D/1D2D`
  (`EX:121-122`) is the only header trace.
- All claims here are from header reading. No C500/C550 numeric run and no
  local compilation of these headers is recorded.

## Unbuilt/dead at pinned mcoplib HEAD

- `mcoplib` `39511c53` (2026-11-23) contains
  `op/sglang/include/gemm_tn_configure.h` (95 lines), which includes
  `maca_masked_grouped_gemm_adapter.h` and builds the 128x128x256
  `MacaLinearCombinationScale<int32_t,4,float,bf16,ScaleAvBv>` config
  (`:20-23, :68-95`). `grep -rl gemm_tn_configure` over the repo returns
  nothing: **zero includers, dead**.
- The masked Python API has no direct consumer in `mcoplib` or `vLLM-metax`
  at the cited pins. vLLM reaches it indirectly:
  `vllm_metax/model_executor/layers/fused_moe/experts/batched_w4a8_deep_gemm_moe.py:15`
  imports `m_grouped_gemm_int8_int4_bf16_nt_masked` from `deep_gemm` and calls
  it with `backend="mctlassEx"` at `:119-126` and `:146-153`. The installed lab
  deep_gemm (`0.2.0+maca0.4.10.4`) does not export that int8xint4 symbol; it
  only exposes `m_grouped_gemm_int8_int8_bf16_nt_masked`, whose mctlassEx
  backend calls `mctlassExHandleWrapper().mctlass_masked_group_gemm`
  (`int8_gemm.py:36-91`). vLLM pins `deep_gemm==0.5.0+maca...`
  (`requirements/maca_private.txt:38`), so the indirect reachability is
  unverified. The live direct consumer is SGLang's Python call below; mcoplib
  contributes only the unbuilt configuration above.

## Consumer reachability (SGLang, pinned `5e6ce8f9`)

SGLang is a Python consumer of `MaskedGroupedGEMM`; the earlier "no consumer"
statement covered only mcoplib and vLLM-MetaX and is corrected here.

**Live.**

- `deep_gemm.py:496-616` `_run_masked_int8_int4_gemm`, reached from `run()` at
  `:411-419` when `use_int4_w4a8` and the expert layout is masked. It requires
  SiLU and MACA, hidden bf16, w13/w2 `quint4x2`, and both scales non-None. Up
  GEMM: `gemm([max_tokens, gateup_width, w13.shape[-1]*2],
  hidden.view(int8), w13, gateup_out, masked_m, A_packed=True,
  scale_b=w13_scale)`. Down GEMM after `silu_and_mul_masked` (mcoplib,
  `ep_moe_kernels.py:3384-3400`) uses the same shape rule:
  `[max_tokens, output_width, w2.shape[-1]*2]` with
  `down_input.view(int8), A_packed=True, scale_b=w2_scale` (`:577-585`); it
  asserts `w2.shape[2]*2 == gateup_width//2` (`:553-557`). The optional SBO
  variant (`:586-608`) adds `signal`, `single_batch_overlap=True` and
  `num_blocks` (env `MX_MASKED_INT8_INT4_GEMM_NUM_BLOCKS`, else the SM count),
  records `start_event`, and sets `meta_overlap_args` `block_m=128`,
  `threshold=ceil(output_width/128)` (`:610-613`).
- Scale_a is omitted on both live calls because bf16 A is bitcast to int8, and
  the up GEMM asks for K = packed-weight bytes*2 while B's last dim is K/2; the
  down GEMM does the same on the mcoplib padded bf16 buffer
  (`deep_gemm.py:539-550,577-608`; `ep_moe_kernels.py:3384-3400`).

**Dead at the pin.**

- `entrypoint.py:168-187` (clamp branch) calls
  `mctlassExHandleWrapper().mctlass_masked_group_gemm(lhs_data, rhs_data, out,
  lhs_scales, rhs_scales, masked_m, stream)` (7 args, returns None), and
  `:194-213` (overlap branch) calls `MaskedGroupedGEMM()` with
  `A_packed=True, B_packed=False, scale_b=rhs[1], signal,
  single_batch_overlap=True, num_blocks`. Their only caller family is
  `_run_masked_gemm_mx` (`deep_gemm.py:1269-1348`), which no dispatch site
  reaches: `run()` at `:403-441` calls `_run_masked_int8_gemm`,
  `_run_masked_gemm_mx_fp4` or `_run_masked_gemm`. The clamp call is also
  commented out at `deep_gemm.py:1328-1330`.
- `ep_moe_kernels.py:2841-2868` `m_grouped_gemm_nt_masked` is imported by
  `srt/layers/moe/ep_moe/layer.py:10` but has no in-repo call site. It
  quantizes A, concatenates int8 values with packed fp32 scale bytes on K
  (`:2855-2858`), and calls
  `MaskedGroupedGEMM()([m,n,k], A_packed, b, c, masked_m,
  scale_b=scale_b, A_packed=True, B_packed=False)`.

**Two `A_packed=True` layouts.** (a) int8 values plus packed scale bytes
concatenated on K (`ep_moe_kernels.py:2855-2858`). (b) a bf16 carrier bitcast
to int8, or the mcoplib padded bf16 buffer bitcast to int8, with K =
packed-weight bytes*2 (`deep_gemm.py:539-550,577-608`). The call shapes are
verified; the exact byte interpretation is defined inside the pybind/C++ and
remains an open question.

**Import trap.** `ep_moe_kernels.py:30-31` imports `MaskedGroupedGEMM`,
`ContinuousGroupedGEMM` and `mcoplib` unconditionally at module load, with no
platform gate; module-scope importers include
`srt/layers/moe/token_dispatcher/deepep.py:45`,
`srt/layers/moe/ep_moe/layer.py:8` and
`srt/layers/moe/cutlass_w4a8_moe.py:25`.

## Evidence locators

- `SDK-3.8.2.6/include/mctlassEx/mctlassEx.h:48-52,82-92,100-124,141-166,258-282`
- `SDK-3.8.2.6/include/mctlass/gemm/kernel/maca_default_gemm_masked_grouped.h:37-91,141-210`
- `SDK-3.8.2.6/include/mctlass/gemm/kernel/maca_masked_grouped.h:23-28,80-144,151-243,261-308,321-415`
- `SDK-3.8.2.6/include/mctlass/gemm/kernel/maca_default_masked_grouped_gemm.h:155-182`
- `SDK-3.8.2.6/include/mctlass/gemm/device/maca_masked_grouped_gemm_base.h:71-93,225-283,302-361`
- `SDK-3.8.2.6/include/mctlass/gemm/device/maca_masked_grouped_gemm_adapter.h:21-28,95-102`
- `SDK-3.8.2.6/include/mctlass/gemm/threadblock/maca_masked_grouped_mma_multistage.h:49-112`
- `SDK-3.8.2.6/include/mctlass/gemm/threadblock/maca_masked_grouped_mma_multistage/maca_masked_grouped_mma_multistage_i8_tn_128x128x256.h:53-69,100-127,147-153,189-226,295-298,644-744`
- `SDK-3.8.2.6/include/mctlass/gemm/threadblock/maca_default_masked_grouped_mma.h:119-164`
- `SDK-3.8.2.6/include/mctlass/epilogue/threadblock/maca_masked_group_epilogue_direct_store/maca_masked_group_epilogue_direct_store_base.h:76-90`
- `SDK-3.8.2.6/include/mctlass/epilogue/threadblock/maca_masked_group_epilogue_direct_store/maca_masked_group_epilogue_direct_store_i8_tn_128x128x256.h:31-46,97-110`
- `SDK-3.8.2.6/include/mctlass/epilogue/threadblock/maca_default_epilogue_tensor_op.h:149-181`
- `SDK-3.8.2.6/include/mctlass/epilogue/thread/maca_linear_combination_scale.h:45-57,140-193`
- `SDK-3.8.2.6/wheel/site-packages/mctlassEx/MaskedGroupedGEMM.py:5-138`
- SGLang `5e6ce8f9`: `python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:403-441,496-616,1269-1348,1328-1330`;
  `python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:168-213`;
  `python/sglang/kernels/ops/moe/ep_moe_kernels.py:30-31,2841-2868,3384-3400`.
- mcoplib dead config:
  `https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/include/gemm_tn_configure.h`

## Verbatim anchor

`SDK-3.8.2.6/include/mctlass/gemm/kernel/maca_gemm_masked_grouped.h:349-366` — the
mask guard, the 640-row chunking, and the two pointer offsets:

```cpp
        if (bidy > (mask_value / Mma::kTileM)) return;
        constexpr int total_block_m = 640;
        int num_iter = (mask_value + total_block_m - 1) / total_block_m;

        #define MMA_REPEAT(i)\
        iter = i;\
        if (iter >= num_iter) return;\
        mma(output_op, ptr_B + (total_block_m * params.ldb) * iter,\
            ptr_A,\
            ptr_C + (total_block_m * params.problem_size.m()) * iter,\
            params.problem_size.n(),\
            params.problem_size.m(),\
            params.problem_size.k(),\
            params.ldb,\
            params.lda,\
            params.mask,\
            mask_value - total_block_m * iter,\
            output, smem_data);
```

## Evidence

- `sdk-maca-3-8-2-6` — headers and Python package.
- `doc-mcoplib-gemm-tn-configure` — template configuration and dead-code status.
- `repo-sglang-mctlass` — live masked consumer `deep_gemm.py:496-616`;
  dead `entrypoint.py`/`ep_moe_kernels.py` branches; unconditional
  mctlassEx+mcoplib import at `ep_moe_kernels.py:30-31`.
- `repo-vllm-metax-release-notes` — only 0.24.0/0.29.0 changes; no masked-GEMM
  feature map.

## Related

`api-mctlass-ex-contiguous-grouped-gemm`, `api-mctlass-ex-linear-combination-scale`,
`kernel-grouped-gemm`, `kernel-moe`.

## 相关卡与参考

- [kernel-grouped-gemm](../../shared/operators/grouped-gemm.md)
- [kernel-moe](../../shared/operators/moe.md)
- [api-mctlass-ex-contiguous-grouped-gemm](contiguous-grouped-gemm.md)
- [api-mctlass-ex-linear-combination-scale](mctlass-ex-linear-combination-scale.md)
- [technique-fine-grained-quantization](../../shared/optimizations/fine-grained-quantization.md)
- 旧 Wiki 固定来源：`wiki/api/mctlass-ex-masked-grouped-gemm.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：mctlass, mctlass-ex, grouped-gemm, masked-grouped-gemm, int8, fp8, kernel-selection, api-contract。
