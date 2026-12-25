---
type: API
title: mcTlass transform iterators and thread maps
description: mcTlass transform iterators 与 thread maps：predicated/regular iterator 家族、谓词引擎的 residue-first 访问顺序、shared/vector/scale-bias 路径、compile-time 除尽契约；核对 manifest 25/24/1 与 SDK 26 项。
tags:
- task.lookup
- task.design
- topic.operators
- topic.data_movement
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-public-transform.md#L1-L417
  locator: wiki/api/mctlass-public-transform.md
  role: reference
- key: repo-mctlass-readme-mx
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md
  role: reference
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: sdk-header-manifest
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/header-manifest.sha256#L1-L653
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  role: header
- key: pub-mctlass-transform
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/transform/thread/transpose.h#L1-L164
  locator: include/mctlass/transform/thread/transpose.h
  role: reference
aliases:
- api-mctlass-public-transform
- mctlass-transform
- mctlass-iterators
- pitch-linear-thread-map
- predicated-tile-iterator
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
constraints:
- Predicates guard one access vector and only its start coordinate. The vectorized extent must be a multiple of AccessType::kElements or the last vector overhangs by up to kElements-1; a false predicate leaves the destination unchanged rather than zero-filling (public arch/memory.h:107 and :137 use `if (pred_guard) D = *ptr`).
- 'The plain PredicatedTileAccessIterator and PredicatedTileAccessIterator2dThreadTile implement residue-first visitation differently: the plain iterator starts on the window''s short first tile and shifts the steady-state grid by the remainder along the advance rank (public predicated_tile_access_iterator.h:186-211, :504-550); the 2dThreadTile variant starts on the window''s last tile and returns to the natural grid (public predicated_tile_access_iterator_2dthreadtile.h:257-272, :319-340). Both assume single-axis operator++.'
- Steady-state predicates check only the non-advance dimension (public predicated_tile_access_iterator.h:162-171); this is sound only because the residue split makes the advance dimension exactly tiled.
- Params is held by value in the pitch-linear/2-D/row/column access iterators but by reference in AffineRankN<2> (public predicated_tile_access_iterator.h:1140) and the triangular iterator (public predicated_tile_access_iterator_triangular_matrix.h:200); the referenced Params must outlive the iterator. The consumer vendor copies store AffineRankN<2> Params by value (see 'Vendored consumer trees').
- 'pointer_offset units are not uniform: predicated fragment iterators use Element units (public predicated_tile_iterator.h:315-316); regular pitch-linear add_pointer_offset accumulates bytes while its load/store tile offsets are elements (public regular_tile_iterator_pitch_linear.h:233-235 vs :165, :207); tensor-op crosswise fragment iterators load in AccessType units but store through byte offsets (public regular_tile_iterator_tensor_op.h:582 vs :595-610).'
- Multi-axis add_tile_offset on a predicated access iterator adds the non-advance component to a byte pointer without sizeof_bits<Element>/8 scaling (public predicated_tile_access_iterator.h:517, :520, :538, :541); in-tree mainloops advance one axis at a time. This is correct only for 1-byte elements.
- Row/Column-major RegularTileIterator and RegularTileIterator2dThreadTile two-argument load/store(Fragment, TensorCoord) overloads pass a two-int braced list where an Index is expected (public regular_tile_iterator_pitch_linear.h:347, :365; regular_tile_iterator_pitch_linear_2dthreadtile.h:325, :343, :449, :467) and do not compile if instantiated; use the one-argument forms.
- PredicatedTileIteratorTriangularMatrix has no in-tree consumer and its Params constructors call the access-iterator Params with fewer arguments than required (public predicated_tile_iterator_triangular_matrix.h:210, :466, :679 vs predicated_tile_access_iterator_triangular_matrix.h:166), so every construction path is ill-formed.
- PredicatedScaleBiasVectorIterator is half-only despite its Element template (__half2 fragment and loads, public predicated_scale_bias_vector_iterator.h:102, :178-203); its RowMajor set_iteration_index calls a nonexistent member (:307) and it uses a 32-lane (thread_id%32)/4 layout (:137).
- PredicatedTileIterator2dThreadTile's transpose is defined only for int8_t x PitchLinearShape<4,4> (public thread/transpose.h:90-160), is applied on load (public predicated_tile_iterator_2dthreadtile.h:346-349), and is never inverted on store.
- 'Gather=true get() adds iteration_vector_ without scaling by AccessType::kElements (public predicated_tile_access_iterator.h:562); no in-tree instantiation sets Gather=true, so the under-advance is latent. This is public/SDK-only: the consumer vendor copy scales the vector stride by AccessType::kElements.'
- The Volta crosswise RegularTileIterator load indexes pointer_[(s & 1) ^ (s / 2)] (public regular_tile_iterator_tensor_op_sm70.h:1161), which reaches indices 2..3 for strided iteration >= 4 while the pointer array has two entries and the store stays in {0,1} (:1201).
- No Maca* or sm80 tensor-op layout has a fragment-level RegularTileIterator specialization; those layouts can be driven only through RegularTileAccessIterator (public regular_tile_iterator_tensor_op.h:57-1099 has eight sm75 specializations, regular_tile_iterator_tensor_op_sm70.h:74-1453 has nine Volta specializations).
- The SDK adds maca_predicated_tile_access_iterator.h, a declaration-only stub (SDK :40-141) with no get/load/add_tile_offset/valid; its only consumers are the SDK gemm/threadblock/maca_*_mma.h files. Do not instantiate it from public code.
public_api:
- mctlass::transform::threadblock tile/vector iterators and pitch-linear thread maps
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
  - pub-mctlass-transform
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  note: 本地重算：public 3d125cdd transform 25 文件/18,938 行，对照 manifest 26 项：24 byte-identical、1 differ（predicated_tile_access_iterator_params.h）；SDK 额外 1 文件为 147 行 declaration-only maca_predicated_tile_access_iterator.h。
- id: transform-iterator-families
  kind: doc
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-maca-3-8-2-6
  - pub-mctlass-transform
  locator: wiki/api/mctlass-public-transform.md#L79-L125
  note: transform 含 predicated global iterator（越界抑制不零填充）、regular shared iterator（假设地址有效）与 thread maps（初坐标/Delta/Iterations）；residue-first 谓词访问；与 epilogue/conv 同名 iterator 不同家族。
- id: transform-contracts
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
  locator: wiki/api/mctlass-public-transform.md#L79-L125
  note: thread map divisibility 为 compile-time 契约；predicated iterator 不零填充 OOB；regular shared iterator 无越界保护；混用 epilogue/conv iterator 会错。未编译运行，C550 无验证。
---
# mcTlass transform iterators and thread maps

## 核心结论

- `include/mctlass/transform/` 位于 global/shared tile 与 warp MMA 之间的坐标/寻址层：predicated iterators（global，带 predicate/mask，越界抑制但非零填充）、regular iterators（shared，所有地址假定有效，swizzle 由 layout 决定）与 thread maps（把 thread_id/warp_id 转成初坐标、Delta、Iterations）。
- 本地重算：public 3d125cdd transform 25 文件 / 18,938 行，对照 manifest 26 项：24 byte-identical、1 differ（`predicated_tile_access_iterator_params.h`，旧 Wiki 记录为注释/空白差异）；SDK-only 文件 `maca_predicated_tile_access_iterator.h`（147 行 declaration-only stub，无 access methods）。
- 谓词引擎采用 residue-first visitation 顺序，迭代器带 predicate mask 与 OOB suppression；predicated iterator 不零填充 OOB 元素，消费者需自行初始化/处理无效 lane。
- thread maps 是 compile-time 契约：divisibility 不满足时模板不可实例化；2D thread-tile、triangular、vector 与 scale/bias iterator 对 thread/wave 宽度与 fragment 形状有不同前提，不能混用。
- epilogue 的 `mctlass::epilogue::threadblock::PredicatedTileIterator` 与 conv 的 scale/bias iterator 都是同名/不同家族，不属于本页 transform 范围。

## 适用条件与反例

- 不要期望 predicated iterator 对 OOB 元素填零；它只抑制访问，OOB fragment 内容需调用者管理。
- regular shared-memory iterator 假设地址有效；越界不会 predicate 保护，swizzle/bank 行为由 layout 负责。
- thread map 的 divisibility/形状关系是编译期约束；不满足时不可实例化，不能用运行时兜底。
- 不要把 epilogue `PredicatedTileIterator` 或 conv 的 scale/bias iterator 当作 `mctlass::transform` 的同一类；C550 无主机验证，无编译/运行/性能数据。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 本地 manifest/public 逐文件 SHA256 重算：transform 25 public 文件/18,938 行，24 identical/1 differ；manifest 26 项（SDK extra `maca_predicated_tile_access_iterator.h`）。
- 旧 Wiki `wiki/api/mctlass-public-transform.md` 逐行读 25 public + 26 SDK transform headers 并核对 predicated engine/iterators（2026-11-30）；SDK-only 文件内容未离线提供。
- 本卡未编译/运行任何 iterator；vendored 树本地缺部分 pin。
- 路径约定：文中 `SDK-3.8.2.6/...` 指旧 Wiki 记录的本机 MACA SDK 3.8.2.6 树（专有 headers/binaries 未随仓分发；文件存在性/哈希以固定 header manifest 为准）；`public-mcTlass-3d125cdd/...` 指本地 public mcTlass 3d125cdd；`old-source:` 指本仓本地不可用的旧来源路径；这些不等同于当前设备 MACA 3.10.1.11。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-public-transform.md#L1-L417)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：SDK-only `maca_predicated_tile_access_iterator.h` 与 SDK 行级细节只来自旧 Wiki；manifest 可核对存在/hash；未编译/运行 iterators；失败模式为 header 静态分析；C550/C600 未验证；无性能数据。

## 详细技术参考（固定旧 Wiki 快照）

`include/mctlass/transform/` is the coordinate and addressing layer between a
kernel's global/shared tile and its warp-level MMA. It contains two iterator
families and one supporting layer:

- **Predicated iterators** for global memory. They carry a predicate engine and
  a mask; out-of-bounds accesses are suppressed, but not zero-filled.
- **Regular iterators** for shared memory. Every address is assumed valid;
  swizzling and bank-conflict avoidance are properties of the layout type.
- **Thread maps** that turn `(thread_id, warp_id)` into an initial coordinate,
  a per-iteration `Delta`, and an `Iterations` count. Both iterator families
  consume them.

The epilogue's `mctlass::epilogue::threadblock::PredicatedTileIterator`
(public `include/mctlass/epilogue/threadblock/predicated_tile_iterator.h:77`)
is a different class with the same name. The conv scale/bias iterators under
`include/mctlass/conv/threadblock/` are also a separate family, documented on
`api-mctlass-conv`; this page covers `mctlass::transform` only.

## Locator convention and public/SDK status

Locators prefixed **public** are paths under
`public-mcTlass-3d125cdd/include/mctlass/` at commit
`3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d` (branch 2.20.2). Locators prefixed
**SDK** are under `SDK-3.8.2.6/include/mctlass/` (MCTLASS 2.10.0 inside MACA
3.8.2.6). For the 24 byte-identical files, a public locator is also valid in
the SDK at the same line; SDK-only files are marked explicitly.

| Item | public 2.20.2 | SDK MCTLASS 2.10.0 | Effect |
|---|---|---|---|
| `transform/` files | 25 files / 18,938 lines | 26 files / 19,085 lines | one extra SDK file |
| Shared files | 24 byte-identical (cmp), 1 comment/whitespace-only difference in `predicated_tile_access_iterator_params.h` | same | no semantic difference |
| `maca_predicated_tile_access_iterator.h` | absent | 147-line declaration-only stub (SDK `:40-141`) | SDK-only type placeholder |
| MACA threadblock MMA consumers (`gemm/threadblock/maca_*.h`) | absent (0 files) | 18 files | SDK-only consumers of the Maca* iterator/layout specializations |
| `Maca*` `RegularTileAccessIterator` specializations | present (17 of 23 in `regular_tile_access_iterator_tensor_op.h`) | present | public code exists but has no public consumer |

The public tree is therefore a semantically equivalent subset of the SDK
transform tree: 24/25 files are byte-identical and the 25th differs only in
comments/whitespace. There is no public-vs-SDK behavior story for this slice:
do not present SDK-only locators as public behavior.

### Vendored consumer trees (source-read)

FlashMLA `csrc/mctlass` (`b246af1`) and flashattn `csrc/mctlass` (`8f279843`)
are a third artifact. Of the 55 transform/reduction/thread/pipeline files read
for this audit, 54/55 are byte-identical between the two vendors (only
`thread/matrix.h` differs), 8/55 are byte-identical to public 2.20.2, and 17/55
are absent from both public and SDK. The public/SDK locators above do not
address them. Vendor deltas that change contracts on this page:

- `predicated_tile_access_iterator.h` adds `Gather`/`PermuteLayout` template
  parameters (`:317-319`) and scales `iteration_vector_` by
  `AccessType::kElements` (`:574-581`). The public "Gather under-advance"
  failure mode above is therefore **public-only**; the vendor copy advances
  correctly. `AffineRankN<2>` stores `Params` by value in the vendor copy
  (`:1166`), so the public "keep referenced Params alive" constraint does not
  apply to that specialization.
- `pitch_linear_thread_map.h` rounds `Iterations` up (`:97-112`), adds
  `StorageShape` (`:132-136`) and drops the public total-shape divisibility
  assert.
- `regular_tile_iterator_tensor_op.h` in the vendor slice is 820 lines with 6
  specializations and has no `Maca*` access-iterator specializations (public
  has 17); the interleaved fragment specializations have no matching
  `RegularTileAccessIterator` in the vendor tree, so they cannot instantiate.
  The audited vendor transform/reduction slice contains no `Maca*` names.

## Thread maps

`pitch_linear_thread_map.h` (public `:69-920`) defines the thread-to-tile
coordinate maps. Every map exposes:

- `Shape` (tile shape), `Threads`, and a `ShapeVec` converted to
  `PitchLinearShape<...>`;
- `kElementsPerAccess`, `Delta`, and `Iterations`;
- `initial_offset(thread_id)` and, for warp-rake maps, a warp arrangement.

The maps are compile-time contracts: divisibility relations are enforced by
`static_assert`, so a violating shape is a compile error, not a runtime
fallback. `Delta` and `initial_offset` are in elements. Threads beyond
`kThreads` are not guarded.

| Map (public start line) | Role | In-tree consumers |
|---|---|---|
| `PitchLinearStripminedThreadMap` (`:69`) | contiguous/strided strip-mined SIMT map | default SIMT/MMA core builders |
| `PitchLinearTilePolicyStripminedThreadContiguous` (`:151`) | GEMV policy, one vector per thread | default GEMV builders |
| `PitchLinearTilePolicyStripminedThreadStrided` (`:179`) | GEMV policy, one strided column per thread | default GEMV builders |
| `PitchLinearWarpRakedThreadMap` (`:218`) | warp-rake arrangement; warp footprint `Delta*Iterations` | tensor-op global iterators |
| `PitchLinearStridedWarpRakedThreadMap` (`:364`) | strided warp-rake variant | none (orphan in public and SDK) |
| `TransposePitchLinearThreadMap` (`:487`) | swaps arrangement/iteration axes; requires `Iterations::kContiguous == 1` | transposed shared-memory maps |
| `TransposePitchLinearThreadMapSimt` (`:588`) | SIMT transpose; requires EPA 1 and one strided iteration | `default_mma_core_simt.h` |
| `PitchLinearWarpStripedThreadMap` (`:651`) | `kThreads = Threads/2`, strided warp stripe | `default_mma_core_sm80.h`, complex-f32 core |
| `PitchLinear2DThreadTileStripminedThreadMap<...,<4,4>>` (`:790`) | only the `<4,4>` specialization exists; primary declared at `:783` | int8 SIMT |
| `TransposePitchLinearThreadMap2DThreadTile` (`:874`) | 2-D thread-tile transpose; requires EPA > 1 | int8 SIMT |

Wave-width accommodations are partial. Two maps encode the 64-lane wave:
`PitchLinearWarpRakedThreadMap` special-cases a `<4,16>` warp arrangement
(public `pitch_linear_thread_map.h:286-288`), and
`PitchLinearWarpStripedThreadMap` sets `kThreads = Threads/2` (`:660`). Other
helpers hard-code 32 lanes, so do not assume a 32-lane warp when building
custom policies; the public kernels index waves as 64 threads.

## Minimal thread-map use

```cpp
#include <mctlass/transform/pitch_linear_thread_map.h>

using Map = mctlass::transform::PitchLinearWarpRakedThreadMap<
    mctlass::layout::PitchLinearShape<64, 64>, 128,
    mctlass::layout::PitchLinearShape<4, 16>, 4>;

static_assert(Map::kThreads == 128);
static_assert(Map::kElementsPerAccess == 4);
auto offset = Map::initial_offset(threadIdx.x);  // PitchLinearCoord, in elements
```

Shape divisibility is a `static_assert` inside `Map::Detail`; the snippet is a
compile-time contract, not a runtime fallback.

## Predicate engine and residue-first visitation

`PredicatedTileAccessIteratorPredicates` (public
`predicated_tile_access_iterator.h:72`) packs one predicate per access vector,
four predicates per byte and 16 per 32-bit word, with at most four words
(64 predicates) per iterator (`:91-104`). The predicate index follows the
visitation order (vector, then contiguous, then strided), and `valid()` tests
the stored bit for the current iteration. `kPredicateMask` is defined at
`:102` but is not used anywhere in the file.

Predicates test only the **start** of each `AccessType` vector. A vector whose
start is in bounds can therefore overhang the contiguous extent by up to
`AccessType::kElements-1`; the extent must be a multiple of the access width.
A false predicate suppresses the load/store but does not zero the destination:
the live `arch::global_load` path is `if (pred_guard) D = *ptr` (public
`arch/memory.h:107` for 32-byte accesses and `:137` for 16-byte accesses).

The residue-first optimization is implemented two different ways:

| Iterator | First tile visited | Steady-state grid | Locators (public) |
|---|---|---|---|
| `PredicatedTileAccessIterator` | the window's first (short) tile at `threadblock_offset` | shifted by the remainder along the advance rank | `:186-211` (ctor), `:504-550` (first `add_tile_offset`) |
| `PredicatedTileAccessIterator2dThreadTile` | the window's last tile | natural full-tile grid, after subtracting the residue | `predicated_tile_access_iterator_2dthreadtile.h:257-272` (ctor), `:319-340` (first `add_tile_offset`) |

Both exactly cover the window for the single-axis `operator++` used in-tree.
The class documentation's "residue is the last tile" wording describes only
the 2dThreadTile variant, not the plain iterator's pointer math.

In steady state the predicate checks only the non-advance dimension
(public `predicated_tile_access_iterator.h:162-171`). That is sound precisely
because the residue split tiles the advance dimension exactly; a multi-axis
`add_tile_offset` or a hand-rolled iteration order invalidates the assumption.

**Vendor PredicateVector (source-read).** In the FlashMLA vendored
`predicate_vector.h`, `is_zero()` builds a padding mask but never applies it
(`:492-503`), so a `fill(true)` vector reports non-zero even when all logical
predicates are false; `Iterator::operator-` constructs a `ConstIterator` from
an `Iterator` and does not compile on instantiation (`:256-261`). The header
has no consumer in the audited trees. These are vendor locators; keep them
separate from the public/SDK padding note on `api-mctlass-public-core`.

## Predicated fragment iterators (global memory)

`PredicatedTileIterator` (public `predicated_tile_iterator.h:155` for the
pitch-linear specialization; column/row at `:409`/`:622`, affine at `:827`,
interleaved at `:1483`/`:1671`) wraps the address iterator:

- `AccessType = AlignedArray<Element, AccessSize, AccessSize*bits/8>`
  (`:180`); `Fragment = Array<Element, Iterations::kCount * kEPA>` (`:190-191`).
- `load_with_pointer_offset` converts elements to bytes (`:315-316`) and then
  loops strided/contiguous/vector, calling `arch::global_load` with `valid()`;
  invalid entries are left untouched (`:319-348`).
- `store_with_byte_offset` writes only when `valid()` (`:362-385`).
- `operator++` advances exactly one tile along the advance rank with
  `add_tile_offset({0,1})` or `{1,0}` (`:276-283`); the first call performs the
  residue-to-steady-state transition.
- Row/Column wrappers flip the advance rank and swap extent/offset; `Gather` is
  forwarded even where comments claim otherwise.

The 2dThreadTile fragment iterator
(`predicated_tile_iterator_2dthreadtile.h:151`, column/row `:403`/`:600`) uses
a dedicated `alignas(EPA*bits/8)` access struct (`:176-182`) rather than
`AlignedArray`. Its `load_with_pointer_offset` adds `pointer_offset` directly
to an `AccessType*` (`:338`), i.e. AccessType units, while the plain iterator
uses Element units (`predicated_tile_iterator.h:315-316`). In-tree callers pass
0, so the mismatch is latent; do not assume the same units across families.

`PredicatedTileIterator2dThreadTile`'s transpose is `thread::Transpose<...,
PitchLinearShape<4,4>, Element>` (`:185`), which exists only for `int8_t`
(public `thread/transpose.h:90-160`). It is applied on load (`:346-349`) and
never inverted on store, so a non-int8 `Element` or a transpose store is
ill-formed or wrong.

Three further predicated surfaces are traps:

- `PredicatedTileIteratorTriangularMatrix` (public
  `predicated_tile_iterator_triangular_matrix.h:156`/`:405`/`:618`) has no
  in-tree consumer and cannot construct its `Params`: `:210`, `:466`, `:679`
  call the access-iterator `Params` with a layout only, while that constructor
  requires `(layout, is_row_major, access_diagonal_boundary)`
  (`predicated_tile_access_iterator_triangular_matrix.h:166`).
- `AffineRankN<2>` and the triangular access iterator store `Params const &`
  (public `predicated_tile_access_iterator.h:1140`,
  `predicated_tile_access_iterator_triangular_matrix.h:200`); the other
  pitch/2-D/row/column specializations store Params by value. Keep referenced
  Params alive.
- `Gather=true` `get()` adds `iteration_vector_` unscaled (`:562`), so with
  `kAccessesPerVector > 1` it under-advances by `AccessType::kElements-1`
  elements per vector step. No in-tree instantiation sets `Gather=true`.

## Regular fragment and access iterators (shared memory)

The forward declarations are `regular_tile_access_iterator.h:48-52` and
`regular_tile_iterator.h:48-56`; definitions live in the pitch-linear, tensor-op
sm75, sm80 and Volta headers. The contract is:

- sm75/sm80 tensor-op layouts require a fixed access width:
  `sizeof_bits<Element> * ThreadMap::kElementsPerAccess == 128` for the sm75
  congruous/crosswise access iterators (public
  `regular_tile_access_iterator_tensor_op.h:94-101`, crosswise also asserts
  `Delta::kContiguous % kCrosswise == 0` at `:462-464`), and 64 or 128 bits for
  the sm80 variants (public
  `regular_tile_access_iterator_tensor_op_sm80.h:97-102` shows the 64-bit
  contract).
- Pitch-linear and tensor-op access iterators convert `stride(0)` into an
  access-unit stride and precompute byte increments; `add_pointer_offset`
  accumulates bytes in the pitch-linear specialization (`:233-235`).
- The fragment iterators (`regular_tile_iterator_tensor_op.h:57` etc.) own an
  access iterator and loop over `Iterations`; congruous advances with
  `add_tile_offset({0,1})` (`:135-138`), crosswise with `{1,0}`
  (`:551-554`).
- There are eight sm75 fragment specializations
  (`regular_tile_iterator_tensor_op.h:57-1099`) and nine Volta ones
  (`regular_tile_iterator_tensor_op_sm70.h:74-1453`). There is no fragment
  iterator for `Maca*` or sm80 tensor-op layouts; only
  `RegularTileAccessIterator` can consume them.

Unit and overload defects are common across the regular family:

- `RegularTileIterator` pitch-linear: `add_pointer_offset` adds bytes to a
  `uint8_t*` (`regular_tile_iterator_pitch_linear.h:233-235`), while
  `load/store(frag, tile_offset)` treat the offset as elements (`:165`, `:207`).
  The two-argument tile-offset overloads also disagree by `kEPA`: load divides
  the contiguous term (`:165-166`), store does not (`:207`).
- Row/Column wrappers and their 2dThreadTile analogues call
  `load_with_pointer_offset(frag, {tile_offset.column(), tile_offset.row()})`
  (`:347`, `:365`; `regular_tile_iterator_pitch_linear_2dthreadtile.h:325`,
  `:343`, `:449`, `:467`), passing a two-int braced list where an `Index` is
  expected. These overloads do not compile if instantiated; use the one-argument
  forms.
- Tensor-op crosswise fragment iterators load with
  `address_iterator_.get() + pointer_offset` in AccessType units (`:582`) but
  store through `pointer_offset * sizeof_bits/8` and a `char*` (`:595-610`).
- `RegularTileIterator<..., TensorOpMultiplicandRowMajorInterleaved<...>>`
  ignores `AdvanceRank`: `operator++` adds `Shape::kCount` and
  `add_tile_offset` uses only `coord.contiguous()` (`:925-943`).
- The Volta crosswise load selects `pointer_[(s&1)^(s/2)]` (`:1161`), reaching
  index 2 or 3 for strided iteration >= 4, while the pointer array has two
  entries and the store selects `pointer_[(s&1)^((s>>1)&1)]` (`:1201`). Both
  add `16*(s/2)` AccessType units. No static assert bounds
  `Iterations::kStrided`; in-tree Volta policies are the only thing keeping
  this latent.

## Scale/bias and vector paths

Three scale/bias iterators are in use; the rest of the vector surface is
orphaned.

| Component (public) | Role | Key contract |
|---|---|---|
| `PredicatedScaleBiasVectorAccessIterator` (`predicated_scale_bias_vector_access_iterator.h:77`) | CTA-wide gamma/beta global loader for layernorm fusion | 128-bit accesses, `kEPA = 128/sizeof_bits`, `kThreads = Shape::kContiguous/kEPA` (`:96-97`); residue-first short tile (`:152-162`); `add_tile_offset` re-derives the guard from raw `threadIdx.x` (`:191`), so the constructor `thread_id` must equal `threadIdx.x`; `set_iteration_index` and `operator++` are no-ops (`:228`, `:250-252`) |
| `PredicatedScaleBiasVectorIterator` (`predicated_scale_bias_vector_iterator.h:76`) | warp-level loop-invariant var/mean loader | half-only: `__half2` fragment (`:102`) and `__half` loads, `kIterations = WarpShape::kContiguous/8` (`:99`), `(thread_id%32)/4` lane map (`:137`); RowMajor `set_iteration_index` calls a nonexistent member (`:307`) |
| `RegularScaleBiasVectorAccessIterator` (`regular_scale_bias_vector_access_iterator.h:70`) | shared-memory staging of `[scale][bias]` | 128-bit accesses (`:84-85`), `Array` rather than `AlignedArray` (`:86`), byte-accumulating `add_pointer_offset` (`:124-125`), `add_tile_offset` multiplies by 2 because scale and bias are adjacent (`:156`) |

Orphans in both trees, marked "declared, unused in-tree" rather than removed:
`PitchLinearStridedWarpRakedThreadMap`,
`PredicatedVectorAccessIterator` (`predicated_vector_access_iterator.h:87`,
wrapped only by the unused `VectorIterator`), `VectorIterator`
(`vector_iterator.h`), `VectorFragmentIterator`
(`warp/vector_fragment_iterator.h`), and
`PredicatedTileIteratorTriangularMatrix`. A grep for each symbol outside its
defining header (and outside the unused wrapper) returns no consumer in the
public tree.

## Authoring guidance

1. Pick the family by memory space: `PredicatedTileIterator` for global
   operands, `RegularTileIterator` for shared operands. Neither is the
   epilogue's same-named iterator.
2. Keep the vectorized extent a multiple of `AccessType::kElements`.
   Predicates test vector starts only (public
   `predicated_tile_access_iterator.h:155-171`), and false predicates keep the
   old fragment contents (`arch/memory.h:107`, `:137`).
3. Advance one axis at a time on predicated iterators. Multi-axis
   `add_tile_offset` adds the non-advance element count to a byte pointer
   (`predicated_tile_access_iterator.h:517`, `:520`, `:538`, `:541`) and is
   correct only for `int8`.
4. Let `operator++` perform the residue/steady-state transition
   (`predicated_tile_iterator.h:276-283`); do not reproduce the pointer math by
   hand.
5. Keep `Params` alive when using `AffineRankN<2>` or the triangular access
   iterator (`predicated_tile_access_iterator.h:1140`;
   `predicated_tile_access_iterator_triangular_matrix.h:200`).
6. For the scale/bias access iterator, pass a `thread_id` identical to
   `threadIdx.x`; `add_tile_offset` re-derives the guard from the built-in
   (`predicated_scale_bias_vector_access_iterator.h:191`).
7. Treat `PredicatedScaleBiasVectorIterator` as fp16-only and 32-lane-shaped
   (`predicated_scale_bias_vector_iterator.h:102`, `:137`).
8. For tensor-op shared memory, satisfy the 128-bit (sm75) or 64/128-bit (sm80)
   access contract; `Maca*` and sm80 layouts without a fragment specialization
   can only be driven through `RegularTileAccessIterator`.
9. The 2dThreadTile predicated iterator is int8-only if `Transpose` can be
   true, and its transpose is load-only
   (`predicated_tile_iterator_2dthreadtile.h:185`, `:346-349`).
10. Do not assume 32 lanes in custom policies: the thread maps parameterize
    warp arrangement and contain 64-lane accommodations
    (`pitch_linear_thread_map.h:286-288`, `:660`), while several scale/bias
    helpers hard-code 32.
11. Avoid the known-broken surface: `PredicatedTileIteratorTriangularMatrix`,
    RowMajor `PredicatedScaleBiasVectorIterator::set_iteration_index`,
    two-argument regular `load/store(Fragment, TensorCoord)`, Volta crosswise
    with `Iterations::kStrided >= 4`, and gather with
    `kAccessesPerVector > 1`.

## Failure modes

| Symptom | Cause | Locator (public unless marked SDK) |
|---|---|---|
| Tail vector reads/writes past the extent | predicate tests only the vector start; extent not a multiple of the access width | `predicated_tile_access_iterator.h:155-171` |
| Stale values in masked-off fragment lanes | predicated load, no zero fill | `arch/memory.h:107`, `:137` |
| Wrong address after a multi-axis advance | non-advance element count added to a byte pointer | `predicated_tile_access_iterator.h:517`, `:520`, `:538`, `:541` |
| Gather under-advance with `kAccessesPerVector > 1` | `iteration_vector_` not scaled | `predicated_tile_access_iterator.h:562` |
| Compile error constructing triangular Params | missing `is_row_major` / `access_diagonal_boundary` | `predicated_tile_iterator_triangular_matrix.h:210`, `:466`, `:679` vs `predicated_tile_access_iterator_triangular_matrix.h:166` |
| Compile error on scale/bias `set_iteration_index` | calls a member the pitch-linear iterator lacks | `predicated_scale_bias_vector_iterator.h:307` |
| Non-int8 2dThreadTile load fails to compile | incomplete `thread::Transpose` | `predicated_tile_iterator_2dthreadtile.h:185`; `thread/transpose.h:90-160` |
| Two-arg regular load/store fails to compile | two-int braced list passed as `Index` | `regular_tile_iterator_pitch_linear.h:347`, `:365`; `regular_tile_iterator_pitch_linear_2dthreadtile.h:325`, `:343`, `:449`, `:467` |
| Volta crosswise load indexes `pointer_[2..3]` when strided iteration >= 4 (latent) | pointer index expression can exceed the two-entry array; store stays in {0,1} | `regular_tile_iterator_tensor_op_sm70.h:1161` vs `:1201` |
| Interleaved regular iterator ignores AdvanceRank | advance uses only the contiguous coordinate | `regular_tile_iterator_tensor_op.h:925-943` |
| SDK stub instantiation fails or misbehaves | declaration-only type, no access methods | SDK `maca_predicated_tile_access_iterator.h:40-141` |

## Evidence and status

- Public tree: `public-mcTlass-3d125cdd/include/mctlass/transform/`
  (25 files, 18,938 lines; 24/25 byte-identical to the SDK by `cmp`).
- SDK tree: `SDK-3.8.2.6/include/mctlass/transform/` (26 files, 19,085 lines;
  MCTLASS 2.10.0, MACA 3.8.2.6 per `SDK-3.8.2.6/include/mctlass/version.h:4-6`).
- The only shared-file difference is
  `predicated_tile_access_iterator_params.h` (comments/whitespace; the SDK
  comments out a debug `printf` inside an `#if 0`). The only SDK-only file is
  `maca_predicated_tile_access_iterator.h` (147 lines, declaration stub at
  `:40-141`, no `get`/`load`/`add_tile_offset`/`valid`).
- SDK consumers of the stub are `gemm/threadblock/maca_default_mma.h`,
  `maca_default_moe_mma.h`, `maca_default_group_mma.h`,
  `maca_default_masked_grouped_mma.h` and
  `maca_default_contiguous_grouped_mma.h`; the public tree has none of these
  files.
- No transform header was compiled or run for this page. "Dead", "unused" and
  "does not compile" statements follow from guards, specialization coverage,
  symbol searches and template argument mismatches in the headers; confirm by
  instantiation before relying on a broken path.

## 相关卡与参考

- [api-mctlass-layout](mctlass-layout.md)
- [api-mctlass-threadblock-mma](mctlass-threadblock-mma.md)
- [api-mctlass-device-gemm](mctlass-device-gemm.md)
- [api-mctlass-epilogue](mctlass-epilogue.md)
- [api-mctlass-authoring-guide](mctlass-authoring-guide.md)
- [lang-mctlass](../../shared/guides/mctlass.md)
- 旧 Wiki 固定来源：`wiki/api/mctlass-public-transform.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：mctlass, mctlass-base, template-programming, api-contract, layout, vectorized-loads, shared-memory-tiling, swizzling。
