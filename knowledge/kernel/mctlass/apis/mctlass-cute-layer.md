---
type: API
title: mcTlass vendored CuTe layer
description: mcTlass vendored CuTe 层：public mcTlass 无 cute/，SDK 3.8.2.6 与 FlashMLA/flashattn/McFlashInfer 各 vendor 一份；记录 71 文件身份、disabled NVIDIA surface、live MACA 路径与本地 McFlashInfer vendor 核对。
tags:
- task.lookup
- topic.operators
- topic.architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-cute-layer.md#L1-L236
  locator: wiki/api/mctlass-cute-layer.md
  role: reference
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: repo-flashmla-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/README.md#L1-L106
  locator: sources/repos/flashmla/README.md
  role: reference
- key: repo-flashmla-kernel-traits
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/kernel-traits.md#L1-L25
  locator: sources/repos/flashmla/kernel-traits.md
  role: reference
- key: repo-flashattn-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashattn/README.md#L1-L121
  locator: sources/repos/flashattn/README.md
  role: reference
- key: repo-flashattn-kernel-traits
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashattn/kernel-traits.md#L1-L21
  locator: sources/repos/flashattn/kernel-traits.md
  role: reference
- key: repo-mcflashinfer-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcflashinfer/README.md#L1-L99
  locator: sources/repos/mcflashinfer/README.md
  role: reference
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
- key: pub-mctlass-readme
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/README_MX.md#L1-L42
  locator: README_MX.md
  role: reference
- key: local-mcfi-vendor-cute
  snapshot: kernel-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/cute/algorithm/copy.hpp#L1-L529
  locator: 3rdparty/mcTlass/include/cute/algorithm/copy.hpp
  role: implementation
aliases:
- api-mctlass-cute-layer
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
constraints:
- There is no single CuTe tree. SDK, FlashMLA, flashattn and McFlashInfer each ship 71 files with different line numbers; every locator must carry its tree prefix.
- 'CuTe is not exclusive to the consumer repos: public mcTlass 3d125cdd has include/mctlass only, but installed MACA 3.8.2.6 ships SDK-3.8.2.6/include/cute. Consumer copies are SDK-derived with MACA edits (60-62/71 byte-identical).'
- CUTE_RUNTIME_ASSERT is a runtime breakpoint, not a compile-time guard. SDK/FlashMLA/flashattn expand it to assert(0&&x);__brkpt() and the __brkpt survives NDEBUG; McFlashInfer discards the reason and calls plain __brkpt().
- The live async copy atom is consumer-only. SDK's MACA_CP_ASYNC_CACHEGLOBAL is a synchronous store; FlashMLA/flashattn/McFlashInfer call _vmov_cp_async with arrive/barrier commented out, leaving completion to the caller.
- 'int8 gating differs by tree: SDK''s 16x16x16 int8 atom is ungated; FlashMLA/flashattn gate 16x16x16 to xcore1000 and 16x16x32 to xcore1500; McFlashInfer has no CuTe int8 atom.'
- 'No C550-specific gate exists: the trees know only __MACA_ARCH__ 1000/1500 (flashattn/SDK also treat 1600 as xcore1500); C550 is family-inherited from C500 per vs-mctlass-2.20.2-xcore1, not separately verified.'
- uint128_t arithmetic on MACA/GCC silently returns 0 or uninitialized data; use it only as a copy payload.
public_api:
- cute (CUTLASS-3 CuTe layer shipped with MACA)
claims:
- id: cute-trees
  kind: doc
  section: 核心结论
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-maca-3-8-2-6
  - pub-mctlass-readme
  - local-mcfi-vendor-cute
  locator: wiki/api/mctlass-cute-layer.md#L38-L75
  note: public mcTlass 3d125cdd 无 cute/；旧 Wiki 记录 SDK 3.8.2.6 与 FlashMLA b246af19、flashattn 8f27984、McFlashInfer 4d23f89 各有 71 个 CuTe 文件，SDK/MLA/FA/McFI 相同数分别 60/62/62。本地核对 McFlashInfer 4d23f89 vendored cute 71 文件与 mctlass 475 文件；SDK/flashmla/flashattn 本地缺或不在 manifest。
- id: cute-disabled-surface
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    sdk: 3.8.2.6
  evidence:
  - wiki
  - repo-flashmla-kernel-traits
  - repo-flashattn-kernel-traits
  - repo-mcflashinfer-readme
  locator: wiki/api/mctlass-cute-layer.md#L38-L75
  note: CuTe 中 cluster/sm90 copy/TMA/mma_sm90 等 NVIDIA 特性在该层被禁用或缺失；64-lane wave ABI 下 SM75 LDSM 为半 wave；atom 名不证明 C500 硬件支持。未编译/运行。
- id: cute-boundary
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
  - pub-mctlass-readme
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  note: header manifest 不含 cute/，无法离线校验 SDK CuTe；本地缺 FlashMLA/flashattn vendor 树，McFlashInfer 只核文件数/关键文件；无硬件运行、无性能数据。
---
# mcTlass vendored CuTe layer

## 核心结论

- public mcTlass 2.20.2 (3d125cdd) 没有 `cute/` 目录；CuTe 层由 SDK 3.8.2.6 安装树与各消费者 vendored 树提供：FlashMLA `b246af19`（V1）、flashattn `8f27984`/content `b04811c`（V2）、McFlashInfer `4d23f89`（V3）。
- 各树 71 个文件但内容有差异：旧 Wiki 记录 SDK 71/40,863 行，MLA 60/71 与 SDK 相同，FA 62/71，McFI 62/71，MLA vs McFI 61/71；差异多为注释，部分实质差异与缺陷被限制在禁用 NVIDIA surface。
- 本地可核对 McFlashInfer 4d23f89 的 `3rdparty/mcTlass/include/cute/` 共 71 文件、`3rdparty/mcTlass/include/mctlass/` 475 文件（与旧 Wiki vendor 树文件数一致）；FlashMLA b246af19 与 flashattn 8f27984 本地缺对应 commit，只能引用旧 Wiki 固定记录。
- CuTe 线程 ABI 按 64-lane wave 适配（SM75 LDSM half-wave 等），但很多 NVIDIA 特性（cluster/sm90 copy/TMA/mma_sm90）在该层被禁用或缺失；不能用 CuTe atom 名推断 C500 支持。
- header manifest 仅覆盖 mctlass/mctlassEx（653 项），不包含 cute/；SDK cute 树的版本/内容结论来自旧 Wiki 固定记录，非 manifest 可验。

## 适用条件与反例

- 不要把 CuTe 的 `arch/mma_sm80.hpp` atom 名（如 MACA_16x16x32）当作单条硬件指令或 NVIDIA SM80 能力；以实际 header 门控与 64-lane wave ABI 为准。
- public mcTlass 无 cute；使用 CuTe 需依赖 SDK 安装树或特定 consumer vendored 副本，并记录对应 commit；跨树 prefix 不可混用。
- McFlashInfer vendor 树仅本地核对文件数与部分路径；FlashMLA/flashattn vendor 树本地缺失，不能声称本地验证其内容。
- C550 无主机验证；无任何 CuTe/kernel 编译或运行；性能未测，不给 preferred。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 本地 git show 核对 McFlashInfer 4d23f89 的 vendored 文件数（71 cute + 475 mctlass）与关键文件存在；public mcTlass 3d125cdd 本地确认无 cute/ 目录。
- 旧 Wiki `wiki/api/mctlass-cute-layer.md` 记录 SDK 与三份 vendor 树的逐文件 hash/行号比较（2026-11-30 读取），本仓未离线读取 SDK cute 头文件。
- header manifest 653 项不含 cute/，因此 SDK cute 文件不能用 manifest 校验。
- 路径约定：文中 `SDK-3.8.2.6/...` 指旧 Wiki 记录的本机 MACA SDK 3.8.2.6 树（专有 headers/binaries 未随仓分发；文件存在性/哈希以固定 header manifest 为准）；`public-mcTlass-3d125cdd/...` 指本地 public mcTlass 3d125cdd；`old-source:` 指本仓本地不可用的旧来源路径；这些不等同于当前设备 MACA 3.10.1.11。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/api/mctlass-cute-layer.md#L1-L236)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：SDK 3.8.2.6 的 cute/ 专有 headers 未随仓分发且不在 header manifest 中；SDK CuTe 行级细节只来自旧 Wiki；FlashMLA b246af19 与 flashattn 8f27984 本地缺失，其 CuTe vendor 树未离线复核；McFlashInfer vendor 仅核文件数/存在性，未逐文件 hash 对比；无 CuTe/内核编译或运行；C550 无验证；性能未测。

## 详细技术参考（固定旧 Wiki 快照）

CuTe is the CUTLASS-3-era layout/tensor/atom layer shipped beside the 2.x
mcTlass headers. Public mcTlass has no copy; installed MACA and each consumer
vendor one. Prefixes never cross trees: `SDK` = `SDK-3.8.2.6/include/cute` (MACA
3.8.2.6); `MLA` = FlashMLA `csrc/mctlass/include/cute` at `b246af19` (V1);
`FA` = flashattn `csrc/mctlass/include/cute` at `8f27984`/content `b04811c`
(V2); `McFI` = McFlashInfer `3rdparty/mcTlass/include/cute` at `4d23f89` (V3).

## Identity and pins

| Tree | Pin | Files / lines | Identity vs SDK | Identity vs MLA |
|---|---|---|---|---|
| SDK | MACA 3.8.2.6 | 71 / 40,863 | reference | 60/71 |
| MLA (V1) | `b246af19` | 71 / 41,089 | 60/71 (11 differ) | reference |
| FA (V2) | `8f27984` / content `b04811c` | 71 / 41,119 | 62/71 (9 differ) | 64/71 (7 differ) |
| McFI (V3) | `4d23f89` | 71 / 40,681 | 62/71 (9 differ) | 61/71 (10 differ) |
| public | `3d125cdd` | no `cute/` | n/a | n/a |

SDK-vs-consumer differences are mostly comments; the substantive set is
`MACA_16x64x16`, the int8 xcore gate + `MACA_16x16x32_I32I8I8I32` (MLA/FA:
`arch/mma_sm80.hpp:269-315`), `_vmov_cp_async` (all three),
`get_swizzle_offset` (MLA/FA) and XCORE macros (MLA/FA). MLA vs FA differs in
7 files, all but the `1500 || 1600` gate being comments. McFI is trimmed: two
native MACA atoms (`McFI: arch/mma_sm80.hpp:147`, `:382`), no XCORE macros, no
LDS_TRANS trait, no `get_swizzle_offset` (`McFI: swizzle.hpp`, 499 lines),
plain `__brkpt()`.

**Vendor variants V1/V2/V3.** All three consumer trees are 546 headers (475
`mctlass` + 71 `cute`), no version marker. V1 FlashMLA was added by `d4d889`
and is unchanged at HEAD `b246af19` except a repository metadata file; V2 flashattn has root
`3251083` and was modified by `b04811c`; V3 McFlashInfer is at `4d23f89`. At
the pins 504/546 headers are identical across all three; pairwise deltas are
V1-V2 38, V1-V3 42, V2-V3 9. The C1 audit reports a 498/38/6/4 split and names
`cute/arch/util.hpp`, `mctlass/arch/memory_sm75.h`,
`mctlass/gemm/warp/mma_tensor_op_tile_iterator.h` and
`mctlass/numeric_conversion.h` as all-three diffs; `cmp` confirms all four
differ V1-V2 and V1-V3, but only the last two also differ V2-V3 (the split is
source-reported).

flashattn `b04811c` is **not** an older copy: from V2 it re-adds in 17 files the
V1 primitives its xcore1500 kernels need (`MACA_16x16x32`,
`MACA_LDS_TRANS_4X16` + trait, `get_swizzle_offset`, XCORE1000/1500 with
`1500 || 1600`), so final FA = V2 base + 17-file re-add. Public `3d125cdd` has
396 `mctlass` headers and no `cute/`; 80 match V1, 88 match V2/V3. None is the
public snapshot.

## Gate contract

- `CUTE_RUNTIME_ASSERT`: `SDK: config.hpp:122-126` and `MLA: config.hpp:130-134`
  (`FA` same) are `assert(0 && x);__brkpt()` on MACA, two statements without
  `do/while`; `NDEBUG` removes the assert but not `__brkpt()`. `McFI` at
  `config.hpp:122-126` is plain `__brkpt()`, so its reason is discarded.
- `CUTE_INLINE_CONSTANT` is `static const __device__` on MACA, not `constexpr`
  (`SDK`/`MLA`/`FA`/`McFI: config.hpp:54-58`).
- `CUTE_GRID_CONSTANT` always expands empty: `..._SUPPORTED` is inside `#if 0`
  (`SDK: config.hpp:62-64`; `MLA: :70-72`; `McFI: :62-64`) while `..._ENABLED`
  is defined for MACA, so the conjunction fails (`SDK: :71-77`; `MLA: :79-85`;
  `McFI: :71-77`).
- `CUTE_STL_NAMESPACE` is `cuda::std` only under `__MACACC_RTC__`
  (`MLA`/`FA: config.hpp:110-115`; `SDK`/`McFI: :102-107`). XCORE macros are
  absent from SDK/McFI; `MLA: config.hpp:60-66` gates 1000 and 1500
  separately, while `FA: config.hpp:64` widens 1500 to `1500 || 1600`.

## Disabled NVIDIA surface

| Feature | Gate (never defined) | MACA fallback | Locators |
|---|---|---|---|
| SM75 LDSM | activation forced off by `#if 0` | Only x4, x4_B and U16x8 emulate with `__shfl_down_sync`; each starts `if (lane_id >= 32) return`, so lanes 32-63 never write. x1/x2/U16x2/U16x4 have no MACA branch and assert. | `SDK: arch/copy_sm75.hpp:59-63`; `MLA: :59-61`; guards `MLA: :123`, `:159`, `:234`; `SDK: :125`, `:161`, `:236` |
| SM80 cp.async | `defined(__MACA_ARCH__) && 0` | CACHEALWAYS/CACHEGLOBAL become synchronous `*smem = *gmem`; `cp_async_fence()`/`cp_async_wait<N>()` are silent no-ops. | `SDK: arch/copy_sm80.hpp:39-41`; `MLA: :37-39`; `FA: :39-41`; `McFI: :39-41`; sync bodies `MLA: :73-76`, `:105-108`; `McFI: :71-80`, `:109-118`; no-ops `MLA: :146-171`, `McFI: :159-190` |
| SM90 STSM | STSM/TMA gates commented out | Every stmatrix atom is a runtime assert; no MACA lowering. | `MLA: arch/copy_sm90.hpp:39-40`, atoms `:55-166` |
| SM90 TMA | gate commented; atom-chain kill switch | TMA atoms assert (25 `#if` blocks / 50 macro refs in 861 lines). `TmaDescriptor` is `CUtensorMap` only under `#if 0`; on MACA it is a 128-byte `char` blob. Host `make_tma_copy_desc` returns a zeroed descriptor. | `MLA: atom/copy_atom.hpp:694-705` (include commented `:696`, `ENABLED` dead `:699-701`, traits only there `:703-705`); `MLA: arch/copy_sm90_desc.hpp:172-177`; `SDK: :172-177`; `McFI: :172-177`; `MLA: arch/copy_sm90_tma.hpp` (25 `#if` / 50 refs); `MLA: atom/copy_traits_sm90_tma.hpp:644-690` |
| wgmma | 195 `#if` blocks / 390 never-defined `CUTE_ARCH_MMA_SM90A_ENABLED` refs | `warpgroup_arrive/wait/commit_batch` assert; `warpgroup_fence_operand` is only an empty asm compiler barrier. | `MLA: arch/mma_sm90_gmma.hpp:42-76`, fence `:76-95`; `SDK` 195 `#if` / 391 refs in 12,784 lines |
| cluster | gate commented out | Barriers assert; grid/shape fall back to `gridDim`/`blockIdx`, `{0,0,0}`, `{1,1,1}`; `elect_one_sync` is `(threadIdx.x % 64) == 0`; `store_shared_remote` is a silent no-op. | `MLA: arch/cluster_sm90.hpp:36-43`, `:85-148`, `:194`, `:233-241`; `SDK`/`McFI` elect `:194` |

GMMA is still parsed via `MLA: tensor.hpp:956` -> `algorithm/gemm.hpp:40` ->
`mma_atom.hpp:1059-1062`; TMA traits are excluded by the `copy_atom.hpp` kill switch.

## Live MACA path

The SDK ships five native MACA atoms; consumers add more. All are MACA builtins,
not NVIDIA PTX; MLA/FA line numbers agree because that header is byte-identical.

| Atom | SDK | MLA / FA | McFI |
|---|---|---|---|
| f16 16x16x16 | `:147` | `:147` | `:147` |
| f16 16x16x32 | `:174` | `:174` | absent |
| f16 16x64x16 | absent | `:211` | absent |
| bf16 16x16x16 | `:438` | `:528` | `:382` |
| bf16 16x16x32 | `:466` | `:555` | absent |
| bf16 16x64x16 | absent | `:592` | absent |
| int8 16x16x16 | `:210`, ungated | `:269`, xcore1000 `:281-289` | absent |
| int8 16x16x32 | absent | `:295`, xcore1500 `:307-315` | absent |

All locators are `arch/mma_sm80.hpp`; traits are in `MLA`/`FA` at
`atom/mma_traits_sm80.hpp:123-302` (`Layout<_64>`), `SDK: :123-239` (five) and
`McFI: :123-182` (two).

**SM80 16x8x16 emulations.** `SM80_16x8x16_F32F16F16F32_TN` in `MLA`/`FA` at
`arch/mma_sm80.hpp:321` and its BF16 sibling (`:652`) call the 16x16x16 builtin
and re-layout with `__shfl_down_sync`; `:362`/`:375`/`:412` (BF16
`:694`/`:707`/`:744`) select operands for lanes 0-31, while the output write
is gated at `:462` (BF16 `:794`). BF16 type-puns `__maca_bfloat162` as
`_Float16` (`:770-773`); McFI has the same two emulations at `:175`, `:411`.

**Operand order (open).** Native atoms pass `(b, a, ...)` to the builtin
(`SDK`/`MLA`/`FA: :164`, `:195-200`; `MLA`/`FA: :238-259`; BF16 `SDK: :455`,
`MLA`/`FA: :545`), while 16x8x16 emulations pass A-derived operands first
(`MLA: :438-445`, BF16 `:770-777`; `McFI: :292`, `:529`). The builtin ABI is
not declared, so a numerical run is required.

**Copy path.** `MACA_CP_ASYNC_CACHEGLOBAL` is where SDK and consumers diverge:
SDK implements it synchronously (`SDK: arch/copy_sm80.hpp:116-137`), while
MLA/FA/McFI call consumer-added `_vmov_cp_async`
(`llvm.mxc.cp.async.global.to.shared`, shared space 3 / global space 1) with
arrive/barrier commented (`MLA: :118-142`, call `:134-135`, barrier
`:136-137`; `McFI: :129-152`); completion is the caller's job (source-reported).

`MACA_LDS_TRANS_4X16` compiles only under `MACA_ARCH_LDS_TRANS_ENABLED`: MLA
for `__MACA_ARCH__ == 1500` (`MLA: arch/copy_sm80.hpp:41-43`), FA/SDK for
`1500 || 1600` (`FA`/`SDK: :43-45`). The atom calls
`__builtin_mxc_load_shared_trans_4x16_i64` (`MLA: :183-199`) with trait
`ThrID = Layout<_16>` (`MLA: atom/copy_traits_sm80.hpp:89-103`); McFI has
neither.

`__MERGE_LDS_B32` / `__MERGE_LDS_B64` transpose helpers in
`algorithm/copy.hpp` use `__builtin_mxc_mov_raw_shfl` /
`__builtin_mxc_byte_perm`, guarded only by the consumer-defined merge macro
(`MLA: :262-474`; `SDK`/`FA`/`McFI: :262-480`). FA defines
`__MERGE_LDS_B64` (`FA: CMakeLists.txt:101`) and calls `cute::reg_trans`
(`FA: csrc/flash_attn/utils/utils.h:1308`, `:1393`); FlashMLA defines neither
macro, so the helper's internal `reg_trans` calls at `:433`, `:439` are
compiled out and its consumers do not call them. `copy_global_to_reg` uses
`__builtin_mxc_load_global_async128`
(`MLA: :448-458`); `copy_reg_to_share` writes four u32 (`MLA: :463-474`).

## Threading ABI

| Contract | Threads | Locator |
|---|---|---|
| Native MACA MMA traits | `Layout<_64>` | `MLA`/`FA: atom/mma_traits_sm80.hpp:123-302`; `SDK: :123-239`; `McFI: :123-182` |
| SM75 LDSM / SM90 STSM copy traits | `Layout<_32>` | `MLA`/`SDK`/`McFI: atom/copy_traits_sm75.hpp:45-147`, `copy_traits_sm90.hpp:46-121` |
| GMMA traits | `Layout<_128>` | `MLA`/`SDK`/`McFI: atom/mma_traits_sm90_gmma.hpp:445+` |
| MACA cp.async / LDS_TRANS atoms | `_1` / `_16` | `MLA: atom/copy_traits_sm80.hpp:72-84`, `:89-103` |
| cluster elect | 64-lane | `MLA`/`SDK`/`McFI: arch/cluster_sm90.hpp:194` |

One 64-lane wave hosts 32/64/128/16-lane contracts: SM75 LDSM is half-wave,
GMMA `Layout<_128>` has no MACA execution path, and `SM80_16x8x16` writes only
the lower half. Do not infer shuffle width or occupancy from any single trait.

## Numeric and container traps

- `uint128_t`: native `__int128` needs x86_64 **and** not `__MACA_ARCH__` (GCC
  branch also `&& 0`; `MLA`/`SDK` `numeric/uint128.hpp:44-53`); `exception()` is
  empty (`:113-118`) and `operator*`, `/`, `%`, `divmod` return 0/uninitialized
  (`:150-220`). Copy payload only.
- `array_subbyte`: the `const_iterator` postfix operators build an `iterator`
  from `*this` without a converting constructor, a latent compile error
  (`MLA`/`SDK` `container/array_subbyte.hpp:299-311`); `bit_mask_` shifts by
  `sizeof_bits<T>`, which is UB at shift >= 32 (32-bit T with `uint32_t`
  storage, `:69`).
- `cast_smem_ptr_to_uint` returns an uninitialized `uint32_t smem_ptr` on MACA
  (`MLA: arch/util.hpp:113-117`; `McFI: :113-121`), reached by
  `MLA: swizzle_ptr.hpp:220` and `:234`. `complex.hpp` includes
  `<thrust/complex.h>` in non-RTC builds (`MLA`/`SDK` `numeric/complex.hpp:61-65`).

## Consumer map

- **FlashMLA / flashattn.** Kernels include `cute/algorithm/copy.hpp`,
  `cute/tensor.hpp` and `cute/algorithm/gemm.hpp` (`MLA` at
  `csrc/flash_kernel/kernel_traits.h:9`; `csrc/flash_kernel/feature/mask.h:9`;
  `csrc/flash_kernel/feature/softmax.h:11`; `csrc/utils/utils.h:22-23`), but
  instantiate mostly layout/tensor plus a few atoms. FlashMLA uses
  `MACA_16x16x16/16x16x32` f16/bf16 and int8 16x16x32, `UniversalCopy` and
  `Copy_Traits<MACA_LDS_TRANS_4X16>` (`MLA: csrc/flash_kernel/kernel_traits.h:26-42`);
  flashattn adds `MACA_16x64x16`
  (`FA: csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:26-47`).
  Generic `cute::gemm` is used (`MLA: csrc/utils/utils.h:131`, `:158`, `:166`,
  `:189`); collective smem-gemm, SM90 GMMA/TMA and cluster subtrees are parsed
  but not selected (runtime claims inferred).
- **McFlashInfer.** `include/flashinfer/attention/decode_mla_cute_sm80.cuh` is
  JIT-selected (`McFI: flashinfer/jit/attention/pytorch.py:285`;
  `csrc/batch_decode_mla_cute_sm80.cu:1`) when `use_tensor_cores`, compute
  major >= 8, `num_qo_heads % qo_tile_len == 0`, and q/KV/O are all fp16
  (`pytorch.py:237-249`); bf16 does not compile this file. It uses `cute::Layout`,
  `Swizzle<3,3,3>` composed with an 8x64 layout (`:57-73`), `make_smem_ptr`/
  `cosize` (`:173-190`) and `uint128_t` as payload (`:201-232`), but also
  `SM75_U32x4` (`:252`), `SM75_U32x2` (`:257`), `SM75_U16x2` (`:303`),
  `SM80_16x8x16` (`:238`) and `SM80_16x8x8` (`:287`) via `cute::copy`
  (`:383-394`, `:441`) and `cute::gemm` (`:387`, `:442`). At 4d23f89 x2/U16x2
  LDSM and 16x8x8 have no MACA branch and hit `CUTE_RUNTIME_ASSERT`; the
  x4/16x8x16 emulations write only lanes 0-31, so a MACA run would assert or
  half-write (execution unverified).
- **McFlashInfer SM90 MLA backend.** `include/flashinfer/attention/hopper.cuh`
  at `:23-26` includes the cute TMA/GMMA headers and `:259-272` wraps
  `cute::warpgroup_*`, called from
  `include/flashinfer/attention/mla_hopper.cuh` at `:272-273`, `:310-311`,
  `:329-340`, `:759-907`; on MACA `warpgroup_arrive/wait/commit_batch` are
  `__brkpt()` via `McFI: arch/mma_sm90_gmma.hpp:44-76`, while
  `warpgroup_fence_operand` is an empty compiler barrier (`:80-95`).
  `flashinfer/mla.py:82-92` sends `backend != "fa2"` to the sm90 module; whether
  that path is reachable on MACA is open, so the abort is inferred.

## Related

`api-mctlass-arch-mma` (2.x MMA builtins, operand order), `api-mctlass-warp-mma`
(2.x warp iterators, 64-lane wave), `api-mctlass-threadblock-mma` (2.x cp.async),
`api-mctlass-layout` (2.x tensor-op layouts/swizzles), `lang-mctlass`.

## 相关卡与参考

- [api-mctlass-arch-mma](mctlass-arch-mma.md)
- [api-mctlass-warp-mma](mctlass-warp-mma.md)
- [api-mctlass-threadblock-mma](mctlass-threadblock-mma.md)
- [api-mctlass-layout](mctlass-layout.md)
- [lang-mctlass](../../shared/guides/mctlass.md)
- 旧 Wiki 固定来源：`wiki/api/mctlass-cute-layer.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：mctlass, mctlass-base, api-contract, arch-mma, tensorop-layout, template-programming, swizzling, wave64。
