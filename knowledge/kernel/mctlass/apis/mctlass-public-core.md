---
type: API
title: mcTlass public core utilities
description: mcTlass public core utilities：39 个核心头文件与 SDK 2.10.0 的 32/39 字节一致、matrix.h 14129 行与 set_slice3x3 解析阻断、scalar 数值/转换/Matrix/TensorRef 契约与静默错误清单。
tags:
- task.lookup
- task.debugging
- topic.operators
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-public-core.md#L1-L668
  locator: wiki/api/mctlass-public-core.md
  role: reference
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: repo-mctlass-readme-mx
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md
  role: reference
- key: sdk-header-manifest
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/header-manifest.sha256#L1-L653
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  role: header
- key: pub-mctlass-matrix
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/matrix.h#L1-L14129
  locator: include/mctlass/matrix.h
  role: implementation
- key: pub-mctlass-platform
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/platform/platform.h#L1-L869
  locator: include/mctlass/platform/platform.h
  role: reference
aliases:
- api-mctlass-public-core
- mctlass-core
- mctlass-numeric-types
- mctlass-subbyte
- mctlass-tensor-ref
- mctlass-matrix
- aligned
- fast-math
- compile-failure
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
constraints:
- 'Version boundary: 32/39 public 2.20.2 core utility headers are byte-identical to SDK MCTLASS 2.10.0; the 7 differing headers are bfloat16.h, device_kernel.h, functional.h, half.h, numeric_conversion.h, numeric_types.h and uint128.h. Label every locator with its tree; never attach a public line to an SDK-only symbol.'
- 'Matrix is not the tensor abstraction: 15 fixed specializations 1x2..4x4, no 1x1 and no dynamic shape; storage is public Array<Element,kCount> in row-major order; Layout = layout::RowMajor is an unused tag with no stride member and no resize/data()/begin() API.'
- 'Public 2.20.2 matrix.h does not compile: set_slice3x3 at :7828, :7848, :14008, :14028 has no definition (only set_slice_3x3 at :7150, :8440, :11441, :12862). Lookup is non-dependent inside the current instantiation, so the error fires at first inclusion, not at call time.'
- Matrix::at(i,j) computes data[i*kRows+j] (a kRows stride, neither row-major i*kColumns+j nor column-major i+j*kRows) while storage, constructors, slices and transpose use row-major. at() is correct only for i==0 or square shapes; the `Coord<2>` overload of `operator[]` forwards to at(), while the `int` overload is a correct flat row-major index.
- Matrix unary minus returns a zero matrix (it negates a freshly cleared destination). from_diagonal()/diagonal() use i*(kRows+1) instead of i*(kColumns+1), so every non-square shape is wrong and rows>cols also reads/writes out of bounds. cross() has a wrong y component in 1x3 and 3x1. inverse() has no singularity guard and 4x4 ignores its determinant argument.
- 'For half_t/bfloat16_t Matrix, non-const at() and the `Coord` overload of `operator[]` cannot bind Element& to the Array subbyte proxy reference; const access and data[] work. Matrix has no alignas: Matrix<float,4,4> is 4-byte aligned.'
- 'Use sizeof_bits<T>, never sizeof(T)*8, for subbyte selection, and strip cv first: there is no cv-qualified sizeof_bits specialization, so sizeof_bits<const int4b_t> is 8 and a const subbyte TensorRef silently reads whole bytes.'
- Array<T,N,false> requires N >= kElementsPerStoredItem and N % kElementsPerStoredItem == 0; otherwise storage is zero-length or the tail is silently dropped (Array<uint1b_t,4>::kStorageElements == 0; N=12 -> 1). PackPredicates<N> is safe only for N multiple of 8 even though it asserts only N%4.
- 'Do not apply pointer-offset operators (TensorRef::add_pointer_offset, operator+/-, operator-=) to a subbyte TensorRef: they advance Element* by bytes while data(index) advances elements. Do not call const_ref() on a subbyte TensorRef; it loses nibble packing.'
- Array does not guarantee vector alignment (Array<float,2> align 4 vs float2 align 8; half arrays are bit-packed into uint16/uint32 storage). Use AlignedArray or AlignedBuffer before reinterpreting as __half2, float2 or float4.
- 'Rounding is per type: half/bfloat RNE; tfloat32 constructor half-ulp-truncate (+0x1000) while NumericConverter<tfloat32_t,float,round_to_nearest> is true RNE and leaves the low 13 bits undefined; tfloat32 operator float masks ~0x1fff. Pick an explicit FloatRoundStyle.'
- tfloat32_t min()/epsilon()/denorm_min() convert to 0.0 through operator float; bfloat16_t::convert(bfloat16_t) collapses the smallest subnormals on the software path; std::numeric_limits<half_t/bfloat16_t>::min() is the smallest denormal. Do not use them as nonzero floors.
- platform::numeric_limits exists only for int8/16/32 and uint8/16/32, so NumericConverterClamp is restricted to those types; relatively_equal has an undefined primary template and only the enlisted scalar specializations are usable.
- Semaphore is not an acquire/release fence (fetch __ldcg, release __stcg, __syncthreads_and waiting) and its bodies are no-ops outside MACA clang/RTC. MCTLASS_HOST_DEVICE is plain inline on host, so device-only code can compile anywhere; MCTLASS_DEVICE-only APIs are not host-callable.
- uint128_t multiply/divide is a printf/abort stub on device/non-x86; construct FastDivmodU64 Params on the host and marshal them. FastDivmodU64::modulus truncates to 32 bits; clz and find_divisor have zero and bit-31 edges.
- TensorView::operator- and TensorViewPlanarComplex::operator- declare a view but return TensorRef (no conversion, compile error); TensorViewPlanarComplex::reset(...,size) ignores size, const_ref() drops imaginary_stride, and the header does not include tensor_view.h.
- Do not use Thread::Matrix (thread/matrix.h does not compile and is included by nothing), Array reverse iterators, PredicateVector::Iterator::operator-, or SubbyteReference::operator+/-; each fails on instantiation.
- 'Quaternion/complex helpers are unsafe: real(Quaternion const&) and imag(T&) return references to temporaries; quaternion *=, /= and q*=scalar do not deduce; complex/quaternion operator< is always true; norm(complex<T>) is double; proj is not std::proj; quaternion exp/log of real inputs produce NaNs.'
- MCTLASS_NAMESPACE renames the mctlass token; do not mix TUs compiled with different definitions. The matrix/array/subbyte/tfloat32/bfloat16/semaphore/uint128 defects above are shared with SDK 2.10.0; public 2.20.2 is not a fixed newer core.
- 'Vendored consumer trees (FlashMLA b246af1, flashattn 8f279843) are a third artifact: their matrix.h fixes public''s four set_slice3x3 calls, their functional.h/array.h split differs, and no public/SDK line number addresses them. See ''Vendored consumer trees''.'
public_api:
- 'mctlass core utilities: Matrix, Array/SubbyteReference, TensorRef/TensorView, scalar numerics, conversion, functional, platform'
claims:
- id: manifest-public-core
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
  - pub-mctlass-matrix
  - pub-mctlass-platform
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  note: 本地重算：39 个核心 utility headers（37 root + platform/platform.h + thread/matrix.h，共 17,744 行）中 32 byte-identical、7 differ；public matrix.h 14,129 行，与 SDK 差异仅 4 处 set_slice3x3/set_slice_3x3 拼写（public 调用 7828/7848/14008/14028，定义 7150/8440/11441/12862）。
- id: public-not-buildable
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    sdk: 3.8.2.6
  evidence:
  - wiki
  - pub-mctlass-matrix
  - sdk-header-manifest
  locator: include/mctlass/matrix.h#L7828-L7848 (3d125cdd)
  note: public matrix.h 调用未声明的 set_slice3x3，首次 include 即解析失败并连带 functional.h/quaternion.h/core_io.h；SDK matrix.h 无该拼写错误。public 为 lineage 快照，不是 SDK 2.10.0 副本。本地行号/拼写已核，SDK 内容未离线。
- id: core-defects
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-header-manifest
  locator: wiki/api/mctlass-public-core.md#L136-L148
  note: 旧 Wiki 记录 at() row stride、silent wrong answer、OOB、类型/对齐与 subbyte/rounding 边界；host probes 仅 mxcc 1.0.0/MACA 3.8.2.6 host-only；无设备运行或性能数据。
---
# mcTlass public core utilities

## 核心结论

- 本地 manifest/public 重算：核心 utility slice = 38 个 root *.h（剔除 matrix.h 后 37）+ platform/platform.h + thread/matrix.h，共 39 文件 / 17,744 行，其中 32 byte-identical、7 differ（bfloat16.h、device_kernel.h、functional.h、half.h、numeric_conversion.h、numeric_types.h、uint128.h）；与旧 Wiki 记录完全一致。
- public `matrix.h` 14,129 行，与 SDK 的差异仅为 4 处同位置拼写：public 在 7828/7848/14008/14028 调用不存在的 `set_slice3x3`，而定义是 7150/8440/11441/12862 的 `set_slice_3x3`；因此 public 2.20.2 首次包含 matrix.h 即解析失败，并连带 functional.h/quaternion.h/core_io.h 及其消费者。
- public 2.20.2 core 是 lineage 快照而非更新版本：32 个一致头文件外，7 个差异头多为更旧/更小；SDK 2.10.0 才应是编译真值。
- core 中存在 silent-wrong-answer 与越界缺陷（`at()` 使用错误 row stride、set_slice 拼写、类型/对齐限制等），这些缺陷在 SDK 中也存在；packed subbyte 转换与 scalar rounding 有明确边界（RNE、NaN/Inf、fast-math 等）。
- C550 无主机验证（family-inherited）；public 无 tests/examples/CMake，结论均为 header 静态分析或旧 Wiki host probes，无设备运行。

## 适用条件与反例

- 不要把 public 2.20.2 当作可编译替代品：matrix.h 拼写错误导致包含即失败；需要用 SDK 3.8.2.6 headers 作为编译真值，public 仅作 contract/lineage 参考。
- 使用 `at()`/Matrix/SubbyteReference/TensorRef 前核对 row stride 与 packed 语义；已知公开缺陷可产生静默错误答案或 OOB，不能仅靠编译通过。
- Fast-math、NaN/Inf、rounding mode 与 subbyte pack/unpack 行为依赖编译选项和类型；旧 Wiki host 探针只在 mxcc 1.0.0 890c70f3aa、MACA 3.8.2.6、maca-host-only 下执行。
- C550 无主机验证；无设备 runtime 或性能测试；旧 Wiki 的 39/32/7 与 14,129 行已本地 manifest 复算一致。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 本地 manifest/public 逐文件 SHA256 重算验证 39 文件/17,744 行、32 identical/7 differ；public matrix.h 本地 git show 核对 14,129 行与 set_slice3x3/set_slice_3x3 行号。
- 旧 Wiki `wiki/api/mctlass-public-core.md` 记录 39 public core headers、matrix.h 与 host 探针（2026-11-30）；本仓未重跑 host probes，也未读 SDK matrix.h（manifest 仅 hash）。
- 本卡未在设备上运行任何 core utility 或矩阵测试。
- 路径约定：文中 `SDK-3.8.2.6/...` 指旧 Wiki 记录的本机 MACA SDK 3.8.2.6 树（专有 headers/binaries 未随仓分发；文件存在性/哈希以固定 header manifest 为准）；`public-mcTlass-3d125cdd/...` 指本地 public mcTlass 3d125cdd；`old-source:` 指本仓本地不可用的旧来源路径；这些不等同于当前设备 MACA 3.10.1.11。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-public-core.md#L1-L668)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：SDK 2.10.0 core 头文件内容未离线提供；32/39 一致性由 manifest hash 证实，但差异 7 文件与 matrix.h 行号语义来自旧 Wiki；silent-wrong-answer/OOB 清单来自旧 Wiki header 阅读，未在本仓复现；host probe 未重跑；C550/C600 未验证；无设备运行/性能数据。

## 详细技术参考（固定旧 Wiki 快照）

> **Verdict.** The public 2.20.2 core is a lineage snapshot, not a newer core.
> 32 of its 39 utility headers are byte-identical to SDK MCTLASS 2.10.0; the
> seven that differ are mostly older or smaller. The public tree is
> include-path-closed but **not buildable**: `matrix.h` calls a member it never
> declares, so it fails at first inclusion and takes `functional.h`,
> `quaternion.h`, `core_io.h` and their consumers with it. The remaining core
> helpers are CUTLASS-era code whose silent-wrong-answer and OOB defects are
> also present in the SDK. Use the SDK headers as compile-time truth and this
> page as the contract map.

## Version boundary and evidence labels

| Axis | Public 2.20.2 | SDK 2.10.0 (MACA 3.8.2.6) |
|---|---|---|
| Root | `public-mcTlass-3d125cdd/include/mctlass` | `SDK-3.8.2.6/include/mctlass` |
| Identity | branch 2.20.2, commit `3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d` | `version.h:4-7` reports 2.10.0 |
| Core utility slice | 39 headers, 17,744 lines: 38 root `*.h` + `platform/platform.h` + `thread/matrix.h`, excluding `matrix.h` | same 39 paths exist; 32 byte-identical, 7 differ |
| `matrix.h` | 14,129 lines; 4 same-line `set_slice3x3` spellings | 14,129 lines; same 4 lines are `set_slice_3x3`; everything else byte-identical |
| Transform tree | 25 headers, 18,938 lines | 26 headers: public 25 plus SDK-only `transform/threadblock/maca_predicated_tile_access_iterator.h` |
| Build status | `matrix.h` empty TU fails with 4 errors (host probe) | `matrix.h` empty TU compiles with 0 errors (host probe) |

Evidence labels used below: **header-read** (public or SDK source line),
**host probe** (mxcc 1.0.0 host-side compile/run, not device runtime), and
**SDK-diff**. No device kernel was executed, so no performance or device
correctness claim is made.

Because `matrix.h` differs only by four same-line renames, every `matrix.h`
line number is valid in both trees; only the `set_slice3x3`/`set_slice_3x3`
spelling at those four lines is tree-specific. For the other seven differing
headers, cite the tree explicitly.

### The seven differing core headers

| Header | Public / SDK lines | Delta | SDK locator |
|---|---:|---|---|
| `bfloat16.h` | 687 / 687 | `__1int2bfloat16_rn` vs `__int2bfloat16_rn` | SDK `bfloat16.h:156` |
| `device_kernel.h` | 62 / 113 | SDK adds a two-tile `Kernel<Operator1,Operator2>` (`kApNum=104`, big/small tile routing) | SDK `device_kernel.h:60-110` |
| `functional.h` | 2,380 / 3,393 | SDK adds `relu_backward`, `maca_multiplies`, `maca_multiply_add`, `NumericLoading` and Array/half/float specializations | SDK `functional.h:259,2292,2302,3227` |
| `half.h` | 932 / 934 | SDK adds `float_e4m3_t`/`float_e5m2_t` constructors and `float8.h` | SDK `half.h:82,393-405` |
| `numeric_conversion.h` | 1,723 / 1,815 | SDK adds `NumericArrayConverter<half_t,int8_t,N>` and `maca_bfloat16` 2/4-wide converters | SDK `numeric_conversion.h:1050-1075,1678-1745` |
| `numeric_types.h` | 97 / 98 | `typedef __NATIVE_VECTOR__(4,int) v4i` vs `using v4i = ...`; SDK includes `float8.h` | SDK `numeric_types.h:82,95` |
| `uint128.h` | 273 / 273 | public `printf` vs SDK commented `TLASS_PRINTF` | SDK `uint128.h:127` |

### Vendored consumer trees (source-read, no runtime)

The FlashMLA and flashattn bundles are a third artifact; none of the public/SDK
locators above addresses them. Two identity facts scope the rest of this page:

- **The public `matrix.h` parse blocker is public-only.** The FlashMLA vendor
  (`b246af1`) and flashattn vendor (`8f279843`) `matrix.h` are 14,129 lines and
  spell all four calls `set_slice_3x3` (vendor
  `matrix.h:7828,7848,14008,14028`; definitions at
  `:7150,8440,11441,12862`). The flashattn copy differs from SDK 2.10.0
  `matrix.h` by one non-whitespace line and fixes public's four calls, so the
  "first inclusion fails" constraint must not be carried into a vendor build.
  The geometric `at()`/`operator-`/`from_diagonal`/`cross()` defects re-open
  at the same lines in the vendor copies (diff-based; source-read).
- **flashattn `csrc/mctlass` is an SDK-2.10-lineage fork, not public 2.20.2.**
  It has 475 mctlass + 71 cute headers and no `version.h`; classify it as the
  vendor artifact, not as branch 2.20.2 or SDK 3.8.2.6. The FlashMLA copy is a
  near-identical sibling: 61/69 root/arch files are byte-identical between the
  two vendors, with one behavioral conversion delta listed below.

Vendor-tree line numbers below were re-opened at the named pin. They are not
public/SDK locators even where the same relative path exists.

## Component census

| Group | Headers | Key symbols | Contract and consumers |
|---|---|---|---|
| Fixed-size geometry | `matrix.h` | `Matrix<Element,Rows,Columns>` (1x2..4x4) | Value-semantic small matrices, row-major `Array` storage; used only by `quaternion.h` and the `core_io.h` printer. Not a tensor or tile abstraction. |
| Scalar numerics | `half.h`, `bfloat16.h`, `tfloat32.h`, `integer_subbyte.h`, `numeric_types.h` | `half_t`, `bfloat16_t`, `tfloat32_t`, `integer_subbyte<Bits,Signed>`, `uint1b_t..uint4b_t`, `sizeof_bits` | Storage width, alignment, rounding and limits. Consumed by `Array`, `functional`, conversion and epilogue code. |
| Arrays and storage | `array.h`, `array_subbyte.h`, `aligned_buffer.h`, `array_planar_complex.h`, `wmma_array.h` | `Array<T,N,RegisterSized>`, `AlignedArray`, `AlignedBuffer`, `ArrayPlanarComplex`, `WmmaFragmentArray` | Register-sized vs packed storage; subbyte arrays are word-packed and return proxy references. Consumed by fragments, iterators and `Matrix`. |
| Conversion and math | `numeric_conversion.h`, `constants.h`, `functional.h`, `fast_math.h`, `real.h`, `relatively_equal.h`, `complex.h`, `quaternion.h`, `blas3.h` | `NumericConverter`, `NumericArrayConverter`, `FloatRoundStyle`, constants, functors | Explicit rounding modes and functor contracts; consumed by epilogue/thread operators. Public is smaller than the SDK here. |
| Coordinates and shapes | `coord.h`, `matrix_coord.h`, `tensor_coord.h`, `pitch_linear_coord.h`, `matrix_shape.h` | `Coord<Rank,...>`, `MatrixCoord`, `Tensor4DCoord`, `Tensor5DCoord`, `PitchLinearCoord`, `MatrixShape` | Componentwise arithmetic and `dot` linear-offset mapping. `Coord` ordering is componentwise, not lexicographic. |
| Tensor access | `tensor_ref.h`, `tensor_view.h`, `tensor_ref_planar_complex.h`, `tensor_view_planar_complex.h`, `subbyte_reference.h` | `TensorRef`, `TensorView`, planar variants, `SubbyteReference`, `ReferenceFactory` | Non-owning pointer + layout (+ extent); no bounds checks. Element-offset vs byte-pointer arithmetic is the critical distinction for subbyte types. |
| Platform and runtime | `platform/platform.h`, `mctlass.h`, `semaphore.h`, `predicate_vector.h`, `device_kernel.h`, `kernel_launch.h`, `trace.h`, `core_io.h` | `platform::*`, `Status`, `Semaphore`, `PredicateVector`, `Kernel`, `KernelLaunchConfiguration` | Compile glue and small runtime helpers. `core_io.h` is host-only and pulls `matrix.h` into every including TU. |
| Dead | `thread/matrix.h` | `thread::Matrix` | Does not compile (undeclared `layout`, `Element_`, `Layout_`); included by nothing in public or SDK. |

## Minimal ABI check

These assertions match the mxcc host probes in `evidence_basis` and do not
include `matrix.h`, which fails to parse in the public tree:

```cpp
#include <mctlass/array.h>
#include <mctlass/numeric_types.h>

static_assert(sizeof(mctlass::Array<mctlass::half_t, 4>) == 8);
static_assert(sizeof(mctlass::Array<mctlass::half_t, 8>) == 16);
static_assert(sizeof(mctlass::AlignedArray<mctlass::half_t, 8>) == 16);

// Array<T,N,false> stores N/kElementsPerStoredItem words: half packs 2 per
// 32-bit word. Reinterpret only an AlignedArray as __half2/float4.
```

## Matrix: fixed-size geometric values

`matrix.h` declares a primary template at :54 and exactly 15 hand-written
specializations, 1x2 through 4x4 (:60-14092); the 4x4 definition starts at
:12315. There is no 1x1 specialization
even though the 2x1/3x1/4x1 products take `Matrix<Element,1,1>`
(:2318,:2331,:2337 and siblings); those overloads are uninstantiable. Each
specialization stores a public `Array<Element,kCount> data` (:86, :3304,
:12341) in row-major order and declares `using Layout = layout::RowMajor`
(e.g. :76), but `Layout` is never used, there is no stride member, and there is
no `alignas` anywhere in the file.

### Public 2.20.2 parse blocker: `set_slice3x3`

Four call sites use `m.set_slice3x3({...})` — :7828 and :7848 in the 3x3
axis-angle rotation/reflection helpers, :14008 and :14028 in their 4x4
counterparts. The member is never declared; the file defines
`set_slice_3x3` at :7150, :8440, :11441 and :12862. Because `m` is the current
instantiation, lookup is non-dependent and the error fires while parsing the
template body. Host probe: an empty TU including only public `matrix.h` exits
with four `no member named 'set_slice3x3'` errors; the same TU against SDK
2.10.0 compiles cleanly, and the SDK has `set_slice_3x3` at the same four
lines. This is a public-snapshot regression, not an SDK defect.

Blast radius (all header-read): `matrix.h` is included by `quaternion.h:41`
and `core_io.h:43`; `functional.h:42` includes `quaternion.h`; `trace.h:48`
and `gemm/kernel/trmm_universal.h:45` include `core_io.h`; 35 public headers
directly include `functional.h` (epilogue, reduction, conv, blas3, gemm
kernels). Host probe: including public `functional.h` fails at
`matrix.h:7828`. Patching the four spellings makes these headers parse, but
does not fix the shared defects below.

### `at()` uses the wrong row stride

Every specialization computes `at(i,j)` as `data[i * kRows + j]`, while
storage, constructors, slices and transpose use row-major `i * kColumns + j`.
`i * kRows + j` is neither row-major nor column-major (`i + j * kRows`); it
only coincides for square shapes or `i == 0`. Representative locators: 1x2
:150/:156 (`data[i*1+j]`), 2x3 :3443/:3449 (`data[i*2+j]`), 2x1
:2015/:2021 (`data[i*2+j]`), 4x2 :10126/:10132 (`data[i*4+j]`).
`operator[]` with `Coord<2>` forwards to `at()` (e.g. :3478-3486), so it
inherits the defect; `operator[]` with `int` is a flat row-major index and is
correct.

| Shape | Call | Computed | Row-major target | Result |
|---|---|---|---|---|
| 2x3 | `at(1,0)` | `data[2]` | `data[3]` | wrong element |
| 3x2 | `at(2,1)` | `data[7]` | `data[5]` | wrong element |
| 4x2 | `at(3,1)` | `data[13]` | `data[7]` | OOB, `kCount=8` |
| 4x3 | `at(3,2)` | `data[14]` | `data[11]` | OOB, `kCount=12` |
| 2x2 | any | `data[2i+j]` | `data[2i+j]` | correct (square) |

`at()` is correct only when `i==0` or `Rows==Columns`. Host probe on SDK
`matrix.h`: 2x3 `at(1,0)` returns 2, the same as `data[2]`, while `data[3]`
is 3. `core_io.h:164-177` prints matrices through `at()`, so non-square
printing is wrong or OOB.

### Silent-wrong-answer and OOB defects

- **Unary minus returns zero.** Each `operator-()` defaults-constructs a
  matrix (which clears it) and then negates the fresh destination:
  `Matrix m; m.data[0] = -m.data[0];` (:429-438 and the same pattern at :7514,
  :13594, all 15 specializations). Host probe: negating `{1,2}` gives
  `{-0,-0}`; `a + (-b)` returns `a`. Binary subtract is correct.
- **`from_diagonal()`/`diagonal()` assume a square stride.** They index
  `i*(kRows+1)` instead of the row-major diagonal stride `i*(kColumns+1)`.
  Non-square 2x3 writes offsets 0,3 instead of 0,4 (:3394-3423); 2x4 writes
  0,3 instead of 0,5 (:4271-4300); 3x4 writes 0,4,8 instead of 0,5,10
  (:8056-8088). When rows>cols the offsets exceed `kCount`: 3x2 writes
  `data[8]` on 6 elements (:5920-5952), 4x2 writes `data[10]`/`data[15]` on
  8 (:10069-10104), 4x3 writes `data[15]` on 12 (:11122-11157); the matching
  `diagonal()` reads those OOB offsets and reads `diag.data[2]`/`diag.data[3]`
  past a 2-/3-element vector. Square forms and `trace()` are correct.
- **`cross()` y is wrong** in 1x3 (:1212-1220) and 3x1 (:5766-5774):
  `data[0]*rhs.data[2] - data[2]*rhs.data[1]`; the correct y component is
  `a2*b0 - a0*b2`. The first and third components are correct.
- **Axis rotation/reflection.** Public 3x3/4x4 helpers do not compile because
  of `set_slice3x3`. In the SDK, where the names are fixed, 3x3
  `rotation(theta,axis)` entry (1,0) is `y*x*(1-c) * z*s` instead of
  `+ z*s` (SDK `matrix.h:7830`), and 4x4 `rotation(theta,axis)` starts from a
  zero matrix (SDK :14006) with `set_slice_3x3` filling only the top-left 3x3,
  leaving homogeneous `m(3,3)=0` (SDK :14008-14028). `rotation_X/Y/Z` and the
  2x2 `rotation(theta)` are correct; `reflection` is structurally sound.
  `perspective` (:14039-14050) uses a nonstandard
  `aspect=fovH/fovV`, `f=cos(fovV)/fovH` and unqualified `cos`; treat it as
  unverified.
- **`inverse()` has no singularity guard** (2x2 :3241-3252, 3x3 :7871-7890,
  4x4 :14076-14090). The 4x4 form also ignores its `ignore` argument, unlike
  2x2/3x3.

### Type and alignment limits

`Array<half_t,N>` and `Array<bfloat16_t,N>` use the subbyte specialization
because `RegisterSized` is per-element (`sizeof_bits<T> >= 32`, array.h:45-49),
so their references are proxies, not `Element&`. Host probe on SDK `matrix.h`:
`half_t& r = Matrix<half_t,1,2>{}.at(0,0);` fails with "non-const lvalue
reference ... cannot bind to a temporary" at SDK :156. Const access and
`data[]` proxy operations work. There is no alignment guarantee
(`Matrix<float,4,4>` is 4-byte aligned), no bounds checking, and every
slice/composition returns an independent value.

## Scalar numerics and rounding

| Type | Storage | Bits (digits) | Float conversion | Rounding / limits |
|---|---|---|---|---|
| `half_t` | `alignas(2) uint16_t` | 16 (10) | software RNE with subnormal shift, `__float2half` on MACA | RNE; `min()=0x0001` is a denormal; `epsilon=0x1800`; F16C path default-off (`half.h:86-173,204-289,597-712`) |
| `bfloat16_t` | `alignas(2) uint16_t` | 16 (7) | RNE bit 15 plus round/sticky (`:74-150`); `operator float` is `storage<<16` (`:302-313`) | software `convert(0x0001)` returns 0.0 but `operator float` returns 9.18e-41; `min()=0x01`; `is_iec559=false` (`:190-205,483-542`) |
| `tfloat32_t` | `alignas(4) uint32_t` | 32 (19) | constructor `round_half_ulp_truncate` adds `0x1000` (`:71-95`); `operator float` masks `~0x1fff` (`:114-129`) | `NumericConverter<...,round_to_nearest>` is true RNE and leaves low bits undefined (`numeric_conversion.h:567-611`); `min/epsilon/denorm_min` read back as 0.0; `digits=19` (`:288-315`) |
| `integer_subbyte<Bits,Signed>` | `uint8_t` | 1/2/4 (`sizeof_bits`) | constructor masks; `operator T()` sign-extends | signed `< <= > >=` are wrong across sign (`integer_subbyte.h:123-154`); no float constructor |
| `bin1_t` | `bool` | 1 | n/a | `sizeof_bits<bin1_t>=1` (`numeric_types.h:43-62`) |

Key consequences (host-probed where marked):

- `sizeof_bits<T>` has no cv specialization (`numeric_types.h:43-47`).
  Host probe: `sizeof_bits<const int4b_t>` is 8, not 4.
- `numeric_limits<tfloat32_t>::min()`, `epsilon()` and `denorm_min()` all
  convert to 0.0 through the low-bit mask (host probe).
- `bfloat16_t::convert(bfloat16_t)` lacks the exponent adjustment in its
  subnormal branch (`bfloat16.h:190-205`). Host probe: 0x0001 -> 0.0,
  0x007f -> 1.15713e-38, while `operator float` gives 9.18355e-41 and
  1.16631e-38.
- `integer_subbyte` signed comparisons (`integer_subbyte.h:123-154`). Host
  probe: `int4b_t(-8) < int4b_t(1)` is false, `>` is true. Compare via
  `int(x)`.
- `constants::one<tfloat32_t>()` is `0x3f801000` and `zero` is `0x00001000`
  (`constants.h:568-582`); the low 13 don't-care bits are deliberate and are
  masked by `operator float`. `constants::one<int>()` has no specialization.
- `relatively_equal`'s primary template is declared but undefined
  (`relatively_equal.h:43-46`); only the enlisted scalar specializations
  (exact integer types and half/bf16/tf32/float/double) are usable.
  `platform::numeric_limits` covers only int8/16/32 and uint8/16/32
  (`platform/platform.h:809-866`), restricting `NumericConverterClamp`.

**Vendored-tree deltas (source-read).** FlashMLA defines `__FAST_HALF_CVT__`
(`setup.py:395-425`), so `bfloat16_t(float)` takes the `bits += 0x8000` branch
at FlashMLA `bfloat16.h:84-125`: round-half-up, with a comment stating the NaN
check was removed (`:90-92`), so a signaling-NaN payload can become Inf. The
2-wide bf16 `NumericArrayConverter` calls that scalar converter when
`__FAST_BF16_CVT__` is undefined, which is the FlashMLA build
(`numeric_conversion.h:1017-1052`). `-Xclang -menable-no-nans` is also in the
build flags, so remaining NaN tests may be folded. The numerical impact is
inferred, not measured.

For flashattn, the same `__FAST_HALF_CVT__` branch exists, and there is no
static `bfloat16_t::convert(float)` in its 514-line `bfloat16.h`; construction
goes through `bfloat16_t(float)` at `bfloat16.h:75-125`. Its `abs(bfloat16_t)`
masks the 16-bit raw with `0x7fffffff` (`bfloat16.h:218`), so the sign bit
survives and `abs()` of a negative bf16 returns the negative value; a host
probe would confirm.

## Packed subbyte contract

`Array<T,N,false>` selects storage by total size bits
(`array_subbyte.h:61-70`) and computes
`kElementsPerStoredItem = storage_bits / sizeof_bits<T>`,
`kStorageElements = N / kElementsPerStoredItem` (`:75-79`) with no static
assert tying N to the divisor. The storage array is `Storage
storage[kStorageElements]` (`:404-405`). Invariants:

1. **N must be at least one stored item and a multiple of it.** Host probe:
   `Array<uint1b_t,4>::kStorageElements == 0`; N=12 -> 1; N=32 -> 1. The tail
   is silently dropped, or the array has zero storage.
2. **References are proxies.** Packing shifts and masks into a wider Storage
   (`:119-152`); `operator=` reinterprets Storage bytes from an Element and
   `get()` reinterprets Storage as `T const&` (`:130-134`), which over-reads
   when Storage is wider.
3. **No reliable const/reverse iteration.** `const_iterator::operator++/--`
   return `iterator&` but return `*this` (`:300-320`), post-inc/dec construct
   `iterator` from `const_iterator`, and the reverse iterators are empty TODO
   stubs (`:362-400`).
4. **`data()` returns `T*` to packed storage** (`:472-475`); `fill()` seeds
   only `storage[0]` (`:519-532`); `back()` assumes a full last item
   (`:462-470`).
5. **`TensorRef` reference selection strips no cv.** `Reference` is
   `Element&` when `sizeof_bits<Element> >= 8`, else `SubbyteReference`
   (`tensor_ref.h:160-165`), and `data(idx)` uses
   `remove_const<Element>` only for the factory choice while still testing
   `sizeof_bits<Element>` (`:271-276`). Host probe over bytes `{0x21,0x43}`:
   `TensorRef<const int4b_t>` `data(0)`/`data(1)` return 33/67 (whole bytes),
   while the non-const probe returns 1/2.
6. **Never use pointer offsets on a subbyte ref.** `add_pointer_offset`
   does `ptr_ += offset_` on `Element*` (`:332-344`), advancing bytes.
   Host probe with stride 1: `data(1)` is nibble 2, but
   `(r+Coord(1)).data(0)` reads byte 1 and returns 3.
7. **`PackPredicates<N>` writes `bytes[i/8]` with `kWordSize=8`** while
   asserting only `N%4` (`numeric_conversion.h:1667-1693`); N must be a
   multiple of 8. `UnpackPredicates` matches it (`:1695-1717`).
8. **`PredicateVector` padding leaks.** The constructor and `fill(true)`
   set all bits including padding (`predicate_vector.h:422-433`);
   `is_zero()` builds a mask but never applies it, then ORs whole words
   (`:491-503`). `Iterator::operator-` constructs a `ConstIterator` from an
   `Iterator` and writes its private `bit_` (`:256-261`, host-probe compile
   failure). `begin/end` are device-only (`:505-519`).
9. **`SubbyteReference::operator+/-` do not compile.** They construct from
   `(ptr_, offset_)` where `ptr_` is `Storage*`, but the two-argument
   constructor takes `Element*` (`subbyte_reference.h:218-236,489-527`;
   host-probe error at :493).
10. **Alignment is not implied.** `Array` stores `T[N]` with `alignof(T)`;
    `Array<float,2>` is 4-byte aligned while `float2` needs 8. Half arrays
    are packed into uint16/uint32 storage. Use `AlignedArray` (alignment
    defaults to `sizeof_bits<T>*N/8`, array.h:566-578) or `AlignedBuffer`
    (`aligned_buffer.h:46-69`) before vector reinterpretation. The half SIMD
    paths in `functional.h` and `numeric_conversion.h` assume 4-byte
    alignment and even N.

**Vendored-tree delta (source-read).** In the FlashMLA and flashattn copies,
mutable `SubbyteReference` defaults its storage type to `uint16_t` on MACA
(`subbyte_reference.h:295-305`), while public/SDK default to `uint8_t`. That
changes packing granularity and the atomic-CAS width for the same `Element`;
the MACA `set()` CAS loop is at `:394-427`. Neither attention build reaches a
subbyte tensor path.

## Conversion machinery

`FloatRoundStyle` has seven modes (`numeric_conversion.h:54-62`). The primary
`NumericConverter<T,S,Round>` simply `static_cast`s and ignores `Round`
(`:66-87`), so the mode only matters where a specialization honors it.

- `float -> int32` host path calls `std::fesetround`, a process-global fenv
  side effect (`:149-181`).
- `float -> int8` saturates on the host but the device path truncates after
  `__float2int_rn`; the comment claiming saturation "regardless" of `Round`
  is true only on the host (`:1313-1316`).
- `float -> tfloat32` has two different roundings: the type constructor is
  half-ulp-truncate; `NumericConverter<tfloat32_t,float,round_to_nearest>` is
  true RNE and deliberately leaves the low 13 bits undefined
  (`:567-611`); the half-ulp and denorm-toward-zero variants are at
  `:632-653`; `PreferredRoundingMode<tfloat32_t,float>` selects
  half-ulp-truncate (`:1653-1663`).
- `NumericConverterFastF32` splits a float into big/small tf32 (`:678-714`).
- The identity `NumericArrayConverter<T,T,N,Round,Transform>` defines only
  `operator()`, no static `convert` (`:798-827`); same-type array conversion
  through `::convert` is an API asymmetry.
- `FastNumericArrayConverter<float,T,N>` uses the magic constant
  `0x4B400000` / 12582912 and is valid only near the center of the float
  range (`:1522-1544`); its int8 path uses `__byte_perm` and does not
  saturate (`:1586-1649`).
- The packed-integer specializations guarded by
  `__MACA_ARCH__ && __CUDACC_VER_MAJOR__ >= 10.2` (`:1054-1058`) contain
  stubs whose asm bodies are `#if 0`: they read uninitialized `tmp`/`out` and
  call `printf` (`:1086-1146` for int8, `:1211-1271` for uint8). The int4b/
  uint4b block is disabled by `#if 0` (`:1350-1496`). Reachability under mxcc
  depends on whether it defines `__CUDACC_VER_MAJOR__`; not established.
- SDK-only: `NumericArrayConverter<half_t,int8_t,N>` (`SDK
  numeric_conversion.h:1050-1075`) and arch-1000/1500/1600 `maca_bfloat16`
  packed converters (`SDK :1678-1745`) do not exist in public 2.20.2.

**Vendored-tree deltas (source-read).** In FlashMLA, the packed int32->int8/
uint8 array converters are guarded by `__MACA_ARCH__ && __CUDACC_VER_MAJOR__ >=
10.2` at `numeric_conversion.h:1126-1128`; inside, the asm is `#if 0`, the
functions print, and the 2-wide int8 path returns storage derived from an
uninitialized `tmp` (`:1161-1179`); the 4-wide int8 and 2-/4-wide uint8
variants have the same shape. Whether the block is compiled depends on MXCC
defining `__CUDACC_VER_MAJOR__`, which is not established. Separately, MACA
float->int8 `round_to_nearest` at `:184-213` does `__float2int_rn` then casts to
`int8_t` with no clamp, so out-of-range values wrap; the host path at `:242-290`
clamps. The shipped float->half/bf16 epilogue path does not use these int8
converters.

For flashattn, `NumericConverter<bfloat16_t,float,round_to_nearest>` selects
`__builtin_mxc_cvt_f32tobf16_fast` only for `__MACA_ARCH__ == 1500 || 1600`
(`numeric_conversion.h:471`), so an xcore1000 build uses software RNE through
`static_cast<bfloat16_t>(s)`. The consumer call site is
`csrc/flash_attn/utils/utils.h:489-527` (`convert_type` /
`CONVERT_TENSOR_TYPE`). Numerical equivalence of the builtin is unverified; no
device run was made.

## TensorRef and TensorView

`TensorRef<Element,Layout>` is a non-owning `Element*` plus a layout object
(`tensor_ref.h:213-227`). `IdentityTensorLayout<Rank>` maps a coordinate by
`coord.dot(stride_)` and reports `capacity(size)` as
`stride[max_dim]*size[max_dim]` (`:50-113`). There are no bounds checks.

- `data(LongIndex)` maps an element index through `ReferenceFactory`
  (`:271-276`); the pointer-offset operators call `add_pointer_offset`
  (`:332-380`). The subbyte mismatch between these two paths is described
  above.
- `const_ref()` is safe only for byte-sized elements (`:240-245`); for
  subbyte elements it loses nibble packing.
- `TensorRefPlanarComplex` requires `sizeof_bits<Element> >= 8` via
  static_assert (`tensor_ref_planar_complex.h:113-114`), stores an
  `imaginary_stride_`, and `reset(ptr)` with only a pointer silently sets
  that stride to 0 (`:198-203`). `data(idx)` builds a
  `PlanarComplexReference` from real and imaginary pointers (`:227-231`).
- `TensorView` adds `extent_`: `subview` clamps the requested extent to
  `extent_ - location` but never validates `location`
  (`tensor_view.h:219-229`), `capacity()` narrows `LongIndex` to `size_t`,
  and `Reference` is hard-coded `Element&` (`:80-81`) even for subbyte
  elements. `operator-` declares `TensorView` but returns `TensorRef`
  (`:258-267`) — host-probe compile error at :266.
- `TensorViewPlanarComplex` has the same `operator-` defect
  (`tensor_view_planar_complex.h:249-258`); `reset(...,size)` ignores `size`
  and calls `resize(extent_)` (`:159-164`), `const_ref()` drops
  `imaginary_stride` (`:198-202`), and `view_real/view_imag` use
  `mctlass::TensorView` without including `tensor_view.h` (`:270-280`).
  `Reference` is hard-coded `Element&` (`:80-81`), not
  `PlanarComplexReference`.

Ownership rule: both are views; they never free memory. Copying is shallow,
and a view constructed from a temporary `Matrix` or array has the usual
lifetime trap.

## Functional, platform and synchronization

- `functional.h` provides arithmetic/logical/bit functors, Array
  specializations (`:576-986`), uint1b word-wise logical specializations
  (`:384-468`) and half SIMD paths gated on `USE_BUILTIN && __MACA_ARCH__`
  (`:994-2033`). The bfloat16 `multiply_add<Array<...>>` asm paths are all
  `#if 0`; it deliberately computes in float because direct bf16 gave wrong
  results on older compilers (`:2049-2087`). Free Array operators are at
  `:2253-2328`; quaternion FMA at `:2337-2373`. Public lacks the SDK-only
  `relu_backward`, `maca_multiplies`, `maca_multiply_add` and
  `NumericLoading` (`SDK functional.h:259,2292,2302,3227`).
- `platform/platform.h` supplies pre-C++11 keyword macros (`:142-166`),
  type traits and `alignment_of` (`:279-653`), `aligned_storage` (`:655-722`)
  and a hand-rolled `unique_ptr` (`:724-807`). That `unique_ptr` has no
  deleted copy constructor or move, so copying one double-deletes;
  `operator*`/`operator->` are unchecked. `platform::numeric_limits` covers
  only int8/16/32 and uint8/16/32 (`:809-866`).
- `Semaphore` (`semaphore.h:54-123`) stores `int* lock`, `wait_thread` and a
  per-thread `state`. `fetch()` uses `__ldcg`, not acquire; `release()` uses
  `__stcg`, not release; the acquire/release asm is commented out; waiting
  relies on `__syncthreads_and` plus `__syncthreads`. Outside
  `__MXCC__`/MACA clang/RTC the bodies are silent no-ops. It is not a memory
  fence.
- `uint128_t` (`uint128.h:57-266`) is native only on x86-64 GCC without
  `__MACA_ARCH__`; on the MACA/device/non-x86 path `*`, `/`, `%` and
  `divmod` call `exception()` (printf on MACA, abort on host) and leave a
  zero/wrong result. Shifts with `sh >= 128` are undefined.
  `FastDivmodU64` constructs its multiplier by `uint128_t` division
  (`fast_math.h:391-407`), so construct its params on the host;
  `modulus()` truncates to `uint32_t` (`:430-433`). `clz` uses a signed
  `1<<31` and returns 32 for 0; `find_log2(0)` returns -1;
  `find_divisor(0)` divides by zero (`:193-224`). The int64 `fast_divmod`
  overload passes an int64 source to the 32-bit `__umulhi` builtin
  (`:254-267`).
- `MCTLASS_HOST_DEVICE` is `__forceinline__ __device__ __host__` for
  MXCC/MACA clang, device-only for RTC, and plain `inline` on host
  (`mctlass.h:76-85`). Device-only code therefore compiles on the host;
  `MCTLASS_DEVICE`-only APIs (semaphore, predicate begin/end) are not
  host-callable. `MCTLASS_NAMESPACE` renames the `mctlass` token
  (`:42-44`); mixing TUs with different definitions is an ODR hazard.
- `core_io.h` is host-only but includes `matrix.h`, `quaternion.h`,
  platform-layout and GEMM/conv problem headers (`:37-51`); it inherits the
  public parse blocker. Its Matrix printer emits a literal `"\\n"` instead
  of a newline (`:171`). `trace.h` includes `core_io.h` only when
  `MCTLASS_DEBUG_TRACE_LEVEL != 0` (`trace.h:41-56`).

**Vendored-tree deltas (source-read).** In both vendor copies:

- `red<half2>` is a MACA no-op (`functional.h:471-489`), while
  `BlockStripedReduce<...,half_t>` dispatches every reduction through it
  (`block_striped.h:238-263`); a half reduction through this utility silently
  drops all updates.
- `mctlass::Barrier::ld_acquire` returns 0 and `red_release` is empty on MACA
  (`barrier.h:62-96`), so `wait_lt`/`wait_eq` cannot observe an arrival and can
  spin forever; `arrive_inc` never increments.
- `Semaphore::fetch()` updates `state` only under `__MACA_ARCH__`
  (`semaphore.h:72-84`). Outside that build, `state` stays at its initial
  value, so a `wait(0)` on a semaphore whose lock never reaches 0 spins
  forever; this is stronger than the "silent no-op" wording above.
- flashattn's `functional.h` is the short 533-line CUTLASS-2.x variant and the
  Array functors live in `array.h:566-2430`; this page's `functional.h` line
  locators address public/SDK only. FlashMLA's copy has the same 533-line
  layout and the same `red<half2>` no-op.

## Authoring invariants

1. Decide the tree first. Compile against SDK 2.10.0; use public 2.20.2 for
   structure only. For the seven differing headers, locate symbols in the
   tree the compiler uses.
2. Do not include public `matrix.h`/`functional.h`/`quaternion.h`/`core_io.h`
   in a build until the four `set_slice3x3` spellings are fixed. The failure
   is at parse time, not at call time.
3. Use `Matrix` only for the fixed geometric shapes it has (1x2..4x4). Never
   use it as a tile or tensor; use `TensorRef`/`TensorView` and the layout
   headers for that.
4. For non-square `Matrix`, never use `at(i,j)` or the `Coord<2>` overload of
   `operator[]`. Use `operator[]` with `int` and `i*kColumns+j`, or `slice_*`,
   `row`, `column`.
5. Do not use `Matrix::operator-()`, `cross()`, non-square
   `from_diagonal()`/`diagonal()`, axis-angle `rotation()`, or `inverse()`
   without adding the missing guards/corrections.
6. Avoid half/bf16 `Matrix` non-const `at()` and `Coord`-indexed
   `operator[]`; the proxy reference cannot bind to `Element&`.
7. Use `sizeof_bits<T>` (`numeric_types.h:43-47`) for subbyte decisions and
   strip cv explicitly before the test.
8. For `Array<T,N,false>`, require `N >= kElementsPerStoredItem` and
   `N % kElementsPerStoredItem == 0`.
9. For subbyte tensors, address elements with `data(index)` only; never use
   pointer-offset operators or `const_ref()`.
10. For `PackPredicates<N>`, require N multiple of 8.
11. Use `AlignedArray`/`AlignedBuffer` before reinterpreting an Array as a
    vector type; do not assume `Array` alignment.
12. Choose the rounding explicitly per type; do not rely on the constructor
    comment in `tfloat32.h` (it says RNE, the code does half-ulp-truncate).
13. Do not use tfloat32 `min()/epsilon()/denorm_min()`, bf16 `convert` for
    subnormals, or half/bfloat `numeric_limits::min()` as nonzero floors.
14. Treat `Semaphore` as a block-synchronization flag, not a fence; treat
    `uint128_t` arithmetic as host-only and marshal `FastDivmodU64` params.
15. Avoid `TensorView::operator-`, planar `reset(...,size)`/`const_ref`,
    `Thread::Matrix`, Array reverse iterators, `PredicateVector::Iterator::operator-`,
    and `SubbyteReference::operator+/-`.
16. Avoid `real(Quaternion const&)`, `imag(T&)`, quaternion `*=`/`/=`,
    complex/quaternion `operator<`, and `proj()`; use scalar `int(x)` ordering
    for signed `integer_subbyte`.

## Known-broken / dead inventory

| Item | Symptom | Locator |
|---|---|---|
| Public `matrix.h` | 4 parse errors at first inclusion | public :7828,:7848,:14008,:14028 |
| `Matrix::at` non-square | wrong/OOB element; Coord overload too | public :3443/:3449, :10126/:10132 |
| `Matrix::operator-` | zero matrix | public :429-438, :7514, :13594 |
| `Matrix::from_diagonal`/`diagonal` | wrong non-square; OOB rows>cols | public :3394/:4271/:5920/:8056/:10069/:11122 |
| `Matrix::cross` | wrong y in 1x3/3x1 | public :1212-1220, :5766-5774 |
| `Matrix` axis rotation/reflection | public parse error; SDK typo/zero homogeneous entry | public :7816,:7840,:13996,:14020; SDK :7830,:14006-14028 |
| `Matrix<half/bf16>` non-const access | proxy-to-reference binding error | SDK :156 (public same line) |
| `Array` reverse iterators | post-inc/dec construct wrong type | public array.h:259-271, :334-342 |
| `PredicateVector::Iterator::operator-` | no viable constructor | public predicate_vector.h:256-261 |
| `PredicateVector::is_zero` | padding bits keep it false | public :491-503 |
| `SubbyteReference::operator+/-` | no viable constructor | public subbyte_reference.h:218-236, :489-527 |
| `TensorView::operator-` | returns TensorRef from TensorView | public :258-267 |
| `TensorViewPlanarComplex::reset/const_ref/operator-` | ignores size; drops imag stride; wrong return type | public :159-164, :198-202, :249-258 |
| Planar `view_real/imag` | header does not include `tensor_view.h` | public :270-280 |
| `complex::imag(T&)` / `norm` / `proj` / `operator<` | dangling reference; double result; non-std proj; always true | public complex.h:342-351, :403-407, :447-452, :498-503 |
| Quaternion `real` / `*=` / `exp/log` / `operator<` | dangling; no deduction; NaN for real input; always true | public quaternion.h:374-379, :257-303, :444-475, :608-614 |
| `Thread::Matrix` | does not compile; no consumers | public thread/matrix.h:47-107 |
| `uint128_t` mul/div | printf/abort stub on device/non-x86 | public uint128.h:121-232 |
| `core_io` newline | prints literal backslash-n | public core_io.h:171 |

### Vendored-tree inventory (source-read)

| Item | Vendor symptom | Vendor locator |
|---|---|---|
| `arch/simd.h` / `arch/simd_sm60.h` | do not parse: `dot()` body uses undeclared `T`; `AArray` typo and undeclared `T,N`; zero includers (only `simd.h` includes the sm60/61 files) | FlashMLA `arch/simd.h:107`; `arch/simd_sm60.h:59,69` |
| `arch/simd_sm61.h` | every `dot` returns `accum` unchanged | FlashMLA `arch/simd_sm61.h:47-141` |
| `tensor_view_planar_complex.h` | same `reset`/`const_ref`/`operator-` defects as public; zero includers | FlashMLA vendor copy `:159-164`, `:198-202`, `:249-258` |
| `uint128.h` non-native `operator+` | carry is wrong except when `result_lo == 0 && rhs_lo != 0` | FlashMLA `uint128.h:132-141` (`:138`) |
| `Thread::Matrix` | same parse blockers, zero includers; FlashMLA's copy is the sole 55-file delta from flashattn (the `// Todo - construct from diagonal` comment is removed) | flashattn `thread/matrix.h:65,74,107` (comment line at `:137` present; absent in FlashMLA) |

## Evidence and verified locators

Header-read and SHA256/diff evidence:

- Public 2.20.2 core slice: 39 files / 17,744 lines; 32 SHA256-identical to
  SDK 2.10.0, 7 different (`bfloat16.h`, `device_kernel.h`, `functional.h`,
  `half.h`, `numeric_conversion.h`, `numeric_types.h`, `uint128.h`).
- Public 2.20.2 `matrix.h` vs SDK `matrix.h`: both 14,129 lines; `diff -u`
  yields exactly four hunks, each a one-line `set_slice3x3` ->
  `set_slice_3x3` rename at 7828, 7848, 14008, 14028.
- Public 2.20.2 `matrix.h:7150,8440,11441,12862` define `set_slice_3x3`.
- Public 2.20.2 `array.h:45-49,259-271,334-342,566-578`;
  `array_subbyte.h:61-70,75-79,404-405`;
  `numeric_types.h:43-47,82`; `integer_subbyte.h:123-154,177-205`.
- Public 2.20.2 `numeric_conversion.h:54-62,149-181,567-611,1054-1058,
  1086-1146,1211-1271,1313-1316,1522-1544,1586-1649,1667-1693`.
- Public 2.20.2 `tfloat32.h:71-95,114-129,288-315`; `bfloat16.h:156,190-205,
  302-313,483-542`; `half.h:204-289,597-712`; `constants.h:568-582`.
- Public 2.20.2 `tensor_ref.h:50-113,160-165,271-276,332-380`;
  `tensor_view.h:80-81,219-229,258-267`;
  `tensor_ref_planar_complex.h:113-114,198-203,227-231`;
  `tensor_view_planar_complex.h:159-164,198-202,249-258,270-280`;
  `subbyte_reference.h:218-236,489-527`; `predicate_vector.h:256-261,
  422-433,491-503`.
- Public 2.20.2 `functional.h:42,384-468,576-986,994-2033,2049-2087,
  2253-2373`; `fast_math.h:193-224,254-267,391-407,430-433`;
  `semaphore.h:54-123`; `uint128.h:57-266`; `platform/platform.h:724-866`;
  `mctlass.h:42-44,76-85`; `core_io.h:37-51,171`; `trace.h:41-56`.
- SDK 2.10.0 locators: `version.h:4-7`; `matrix.h:7828,7848,14008,14028`
  (`set_slice_3x3`); `bfloat16.h:156`; `device_kernel.h:60-110`;
  `functional.h:259,2292,2302,3227`; `half.h:82,393-405`;
  `numeric_conversion.h:1050-1075,1678-1745`; `numeric_types.h:82,95`.
- Transform census: public 25 headers / 18,938 lines; SDK 26 headers (adds
  `transform/threadblock/maca_predicated_tile_access_iterator.h`).

Host probes (mxcc 1.0.0, `-maca-host-only`, no device runtime):

- Public 2.20.2 empty TU including `matrix.h` or `functional.h`: four
  `set_slice3x3` errors at 7828/7848/14008/14028. SDK empty `matrix.h` TU:
  0 errors.
- SDK `matrix.h`: 2x3 `at(1,0)=2` while row-major `data[3]=3`; `-{1,2}`
  gives `{-0,-0}`; `Matrix<half_t,1,2>::at(0,0)` reference binding fails.
- SDK `tfloat32_t`: `min/epsilon/denorm_min -> 0`, `digits=19`;
  `bfloat16_t::convert(0x0001)=0`, `operator float=9.18355e-41`;
  `convert(0x007f)=1.15713e-38`, `operator float=1.16631e-38`.
- SDK `Array<uint1b_t,4>::kStorageElements=0`, N=12 -> 1;
  `sizeof_bits<const int4b_t>=8`; `int4b_t(-8)<int4b_t(1)=false`,
  `>` true.
- SDK nibble TensorRef: non-const `data(0)=1`, `data(1)=2`; with stride 1,
  `(r+Coord(1)).data(0)=3`; `TensorRef<const int4b_t>` `data(0)=33`,
  `data(1)=67`.
- SDK compile-failure probes: `TensorView::operator-` (:266),
  `SubbyteReference::operator+` (:493), `Array` reverse_iterator
  post-increment (`array.h:261/263`).

## Related

`lang-mctlass` (two-artifact model and buildability boundary),
`api-mctlass-layout` (layout/transform contract), `api-mctlass-public-transform`
(transform iterator details), `api-mctlass-authoring-guide` (what to
instantiate), `pattern-silent-wrong-answer` (why these defects matter).

## 相关卡与参考

- [lang-mctlass](../../shared/guides/mctlass.md)
- [api-mctlass-layout](mctlass-layout.md)
- [api-mctlass-authoring-guide](mctlass-authoring-guide.md)
- [api-mctlass-public-transform](mctlass-public-transform.md)
- [pattern-silent-wrong-answer](../../shared/runbooks/silent-wrong-answer.md)
- 旧 Wiki 固定来源：`wiki/api/mctlass-public-core.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：mctlass, mctlass-base, api-contract, template-programming, layout, aligned, pack-unpack, fast-math, compile-failure, precision-loss。
