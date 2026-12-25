---
type: Optimization
title: 'mcFlashMLA 稠密解码：xcore1000 64×16 与 xcore1500 64×32 的 tile、SMEM 与 Split-O/combine'
description: 'mcFlashMLA@82c9f1bb 固定源码深挖：576=512 nope+64 rope、V 吸收进 K latent 的稠密 MLA 解码；xcore1000 按 seqlen_q 分派 64×16 / 32×16 / 16×16（Num_Stages 2/2/1），xcore1500 稠密固定 64×32 + 2-stage；64 KiB（xc1000）与 128 KiB（xc1500）launch clamp 及 128 KiB O 预算、sQ/sNopeQ/sRopeQ/sK/sVt 地址复用；64×16 的顺序 Q、寄存器 concat、K 2-stage、半宽两趟 Split-O 与 lds4x4_with_swizzle424 读 V；64×32 的 K242/sVt242、sP/sRowMax、8 warp 4×2 MMA、4 warp 载 K 与未闭合 schedbound_begin；Split-KV combine 的 sLSE 转置、全 -inf→+INF 的 logsumexp、Oaccum 融合、NoSplit 早退与 NUMSPLITS_SWITCH 上限 256；单 warp get_mla_metadata 的 payload+fixed_overhead=5、num_splits 前缀和与批次/头/序列切分；status draft，无上机复测。'
tags:
- task.optimization
- task.design
- task.validation
- topic.attention
- topic.kv_cache
- topic.memory
- topic.parallelism
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mla-dispatch
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_dispatch/flash_fwd_dispatch_template.h#L94-L150
  locator: csrc/flash_dispatch/flash_fwd_dispatch_template.h
  role: implementation
- key: mla-launch
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_dispatch/flash_fwd_launch_template.h#L36-L77
  locator: csrc/flash_dispatch/flash_fwd_launch_template.h
  role: implementation
- key: mla-traits
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/kernel_traits.h#L17-L313
  locator: csrc/flash_kernel/kernel_traits.h
  role: header
- key: mla-dense-hub
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/flash_dense_mla_decode_kernel.h#L31-L86
  locator: csrc/flash_kernel/flash_dense_mla_decode_kernel.h
  role: implementation
- key: mla-xc1000-64x16
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h#L21-L443
  locator: csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h
  role: implementation
- key: mla-xc1500-64x32
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h#L21-L336
  locator: csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h
  role: implementation
- key: mla-combine
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h#L16-L206
  locator: csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h
  role: implementation
- key: mla-softmax
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/feature/softmax.h#L79-L509
  locator: csrc/flash_kernel/feature/softmax.h
  role: implementation
- key: mla-mask
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/feature/mask.h#L16-L151
  locator: csrc/flash_kernel/feature/mask.h
  role: implementation
- key: mla-api
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_api/flash_api.cpp#L27-L130
  locator: csrc/flash_api/flash_api.cpp
  role: implementation
- key: mla-api-kvcache
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_api/flash_api.cpp#L250-L280
  locator: csrc/flash_api/flash_api.cpp
  role: implementation
- key: mla-meta
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/instantiations/flash_fwd_mla_metadata.cu#L7-L96
  locator: csrc/instantiations/flash_fwd_mla_metadata.cu
  role: implementation
- key: mla-switch
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/utils/static_switch.h#L115-L207
  locator: csrc/utils/static_switch.h
  role: header
- key: mla-utils
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/utils/utils.h#L139-L230
  locator: csrc/utils/utils.h
  role: header
- key: mla-utils-copy
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/utils/utils.h#L691-L1045
  locator: csrc/utils/utils.h
  role: header
- key: mla-blockinfo
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/utils/block_info.h#L11-L46
  locator: csrc/utils/block_info.h
  role: header
- key: mla-copy-sm80
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/mctlass/include/cute/arch/copy_sm80.hpp#L37-L201
  locator: csrc/mctlass/include/cute/arch/copy_sm80.hpp
  role: header
aliases:
- mcFlashMLA dense decode 64x16 64x32
- xcore1000 64x16 Split-O 半宽
- xcore1500 64x32 K242 sP
- mcFlashMLA SmemLayoutK242
- mcFlashMLA combine sLSE 转置
- get_mla_metadata fixed_overhead 5
- COMBINE_BLOCKM_SWITCH
- mcFlashMLA 128 KiB launch clamp
- mcFlashMLA NoSplit early return
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: dense-dispatch-and-tiles
  kind: code
  section: 稠密解码分派：64×16 vs 64×32
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mla-dispatch
  - mla-dense-hub
  - mla-api
  - mla-traits
- id: smem-clamp-and-alias
  kind: code
  section: SMEM 预算、64 KiB Clamp 与地址复用
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mla-traits
  - mla-launch
  - mla-xc1000-64x16
  - mla-xc1500-64x32
- id: xc1000-64x16-kernel
  kind: code
  section: xcore1000 64×16：Q 顺序复用、K 2-stage 与半宽 Split-O
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mla-xc1000-64x16
  - mla-utils-copy
  - mla-softmax
  - mla-launch
- id: xc1500-64x32-kernel
  kind: code
  section: xcore1500 64×32：K242 2-stage、sP/sRowMax 与整宽 Split-O
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mla-xc1500-64x32
  - mla-dispatch
  - mla-copy-sm80
  - mla-utils
  - mla-softmax
- id: combine-metadata-split
  kind: code
  section: Split-KV Combine、元数据与 num_splits 协议
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mla-combine
  - mla-meta
  - mla-api-kvcache
  - mla-switch
  - mla-mask
  - mla-blockinfo
---

## 核心结论

1. **稠密 MLA 解码的固定形状是 `kHeadDim=576 (512 nope + 64 rope)`、`kHeadDimV=512`；V 吸收在 K latent 的前 512 列里，不另开 V 的 SMEM**。`Flash_fwd_kernel_traits` 显式定义 `kHeadDimNope = kHeadDimV`、`kHeadDimRope = kHeadDim - kHeadDimV`，kernel 里 `sVt` 直接复用 `sK` 地址并用 `lds4x4_with_swizzle424`（xc1000）或 `LDSB64Trans4x16Atom`（xc1500）从 K 的 stage 中读出转置 V（`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:17-101`、`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:277-287`、`:423`、`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:174-180`）。
2. **分派按架构与 `seqlen_q` 二分**：xcore1000 稠密在 `seqlen_q>=64` 用 64×16×8warps（`Num_Stages=2`）、`>=32` 用 32×16×4（2-stage）、否则 16×16×4（1-stage）；xcore1500 稠密只有注释明确 `only support blockM=64`，固定 64×32×8（2-stage）。`get_tile_size` 与 kernel dispatch 同源，保证 metadata 的 `block_n` 与 kernel 一致（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_dispatch_template.h:95-149`、`mcFlashMLA/csrc/flash_api/flash_api.cpp:27-49`）。
3. **SMEM 峰值由 O 缓冲主导，launch 用 `min(kSmemSize, arch==1000?64KiB:128KiB)` clamp**：traits 的 `kSmemSize = Share ? max(max(Q,K),O) : max(Q+K,O)`，其中 `O=BM*512*4=128 KiB`（按 `ElementAccum` 字节数算，即使 NoSplit 的 O 只需 bf16 64 KiB 也仍按 128 KiB 参与）。xc1000 64×16 的原始 `kSmemSize=128 KiB` 被 clamp 到 64 KiB，靠 Q 分两段顺序写入/读出、V 复用 K stage、Split-O 只写半宽 256 列两次才压进 64 KiB（`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:237-243`、`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:36-60`）。
4. **xcore1000 64×16 的流水是“Q 顺序复用 → K 2-stage 寄存器预取 → QK 4×1 波布局（wave4-7 重复算同一 S）→ V 从 K stage 读 → PV 4×2 波布局”**：`sQ/sNopeQ/sRopeQ/sK/sVt` 全从 `smem_` 同一基址出发，Q 先 512 列再 64 列两次 `copy_b128 + sync + LDS` 后 `flash::concat` 到寄存器；K 用 `copy_b32_page_one` 预取到寄存器、再写 `SmemLayoutK424` 的 stage；`tidx_mma_s = tidx & 0xFF` 使 4×1 TiledMmaS 在 8 个 wave 上重复（注释自述），PV 用 4×2 的 TiledMmaO 分摊 512 列（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:301-310`、`:351-367`、`:394-438`）。
5. **xcore1500 64×32 用 K242 2-stage（72 KiB）+ Q 72 KiB（同址复用）+ sP 4 KiB + sRowMax 512 B，主循环约 76.5 KiB；epilogue 整宽 fp32 O 128 KiB 重占基址**：`sQ` 先 async 载入并搬到寄存器，随后 `sK=SmemLayoutK242` 与 `sVt=SmemLayoutVtransposed242` 复写 `sQ.data()`；`sP` 位于 `sK+size(sK)`，`sRowMax` 紧跟 `sP`；只有 `warp_idx<4` 的 4 个 warp 负责 `copy_page` + `copy_b128_page_bsm_async` 载 K；`Ksmem_read_index`/`write_index` 双缓冲轮转；`__builtin_mxc_schedbound_begin()` 位于 `:297` 且文件中没有配对的 `schedbound_end()`，是待上机/编译验证的源码边界（`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:174-183`、`:256-326`、`:297`）。
6. **Split-KV combine 与 metadata 构成协议对**：`get_mla_metadata_kernel` 单 warp（32 线程）按 `payload = ceil_div(Σ(blocks+fixed_overhead), num_sm_parts) + fixed_overhead`（稠密/稀疏 API 都给 `fixed_overhead=5`）贪心切分批次区间，写出 int4 `{begin_idx, begin_block, end_idx, end_block}` + 第 5 个 int `begin_n_split_idx`，并生成 `num_splits` 前缀和；combine 以 `Split-KV` 的 LSE 归并（全 `-inf` 时 `lse_logsum=+INF`）+ fp32 Oaccum 加权融合（`pk_fma_f32`）+ `stg_b64_predicator` 写回，`actual_num_splits==1` 直接早退；`NUMSPLITS_SWITCH` 覆盖 ≤2 到 ≤256（`Log_max_splits=1..8`），>256 时宏落空不发射 combine（`mcFlashMLA/csrc/instantiations/flash_fwd_mla_metadata.cu:7-96`、`mcFlashMLA/csrc/flash_api/flash_api.cpp:57-93`、`mcFlashMLA/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h:16-205`、`mcFlashMLA/csrc/utils/static_switch.h:143-196`）。

## 稠密解码分派：64×16 vs 64×32

| 维度 | xcore1000 稠密 | xcore1500 稠密 |
|---|---|---|
| 主 tile | `seqlen_q>=64`→64×16×8（2-stage）；`>=32`→32×16×4（2-stage）；否则 16×16×4（1-stage） | 固定 64×32×8（2-stage），`blockM=64` only |
| QK MMA | `TiledMmaS` 16×16×16，4×1 wave（`kAtomLayoutMS=min(BM/16,8)`） | `TiledMmaS_16x16x32_4x2`，16×16×32，4×2 wave |
| PV MMA | `TiledMmaO` 16×16×16，4×2 wave | `TiledMmaO` 16×16×16，4×2 wave |
| Q/K SMEM swizzle | `SmemLayoutK424`（Swizzle<4,2,4>），`SmemLayoutQ`（Swizzle<3,3,3>） | `SmemLayoutK242`（Swizzle<2,4,2>），`SmemLayoutQ`（Swizzle<3,3,3>） |
| V 读取 | `lds4x4_with_swizzle424` + `permute_4x4_b16`（V^T 从 K stage 读） | `LDSB64Trans4x16Atom`（仅 1500 启用硬件 LDS_TRANS） |
| K gmem→smem | `copy_b32_page_one`（先寄存器 `tKrK`，再写 stage） | `copy_page` + `copy_b128_page_bsm_async`（4 个 warp 直接 async 写 stage） |
| Split-O | Split 时 fp32 半宽 256 列、两趟（k=0,1 后 `tOgOaccum += 512/2`） | Split 时 fp32 整宽 512 列、单趟，`SmemCopyAtomOaccum` b128 |
| NoSplit-O | bf16，64×512，复用 `smem_` | `ElementO`（=bf16）但 `SmemLayoutO` 仍按 `ElementAccum` 预留 128 KiB |
| SMEM 原始 / clamp | `kSmemSize=128 KiB` → clamp **64 KiB** | `kSmemSize=128 KiB` → clamp **128 KiB** |
| 稠密 64×16 的 xcore1500 版本 | — | 头文件与 `m64n16...xcore1500.cu` split 实例化存在，dense hub 也有 `kBlockN==16` 分支，但当前 dispatch 的 xcore1500 稠密分支只发 `kBlockN=32`；不要假设该 64×16 分支会被 `run_mla_fwd_splitkv_dispatch` 触发 |

分派与实例化依据：`mcFlashMLA/csrc/flash_dispatch/flash_fwd_dispatch_template.h:95-149`、`mcFlashMLA/csrc/flash_kernel/flash_dense_mla_decode_kernel.h:31-85`、`mcFlashMLA/csrc/instantiations/xcore1500/flash_fwd_mla_hdimqk576_hdimv512_m64n16_bf16_True_True_split_xcore1500.cu:1-19`、`mcFlashMLA/csrc/instantiations/xcore1500/flash_fwd_mla_hdimqk576_hdimv512_m64n32_bf16_True_True_split_xcore1500.cu:1-19`、`mcFlashMLA/csrc/instantiations/xcore1000/flash_fwd_mla_hdimqk576_hdimv512_m64n16_bf16_True_True_split_xcore1000.cu:1-18`。

`run_mla_fwd_splitkv_dispatch<576, Arch>` 的两条稠密分支（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_dispatch_template.h:101-127`、`:136-149`）：

```
xcore1000 dense:
  seqlen_q >= 64 : <576, 64,16,8, Qreg=true, Share=true, Split=true, V=512, Stages=2>
  32 <= seqlen_q < 64 : <576, 32,16,4, true, true, true, 512, Stages=2>
  seqlen_q < 32  : <576, 16,16,4, true, true, true, 512, Stages=1>
xcore1500 dense:
  always         : <576, 64,32,8, true, true, true, 512, Stages=2>
```

`Share=true` 强制 `Is_Q_in_regs=true`（traits 注释与 `Is_Q_in_regs = Is_Q_in_regs_ || Share_Q_K_smem`，`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:45-68`）；两种稠密 kernel 都在入口 `static_assert(kBlockKSmem==64)` 与 `static_assert(Share_Q_K_smem && Is_Q_in_regs)`（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:237-238`、`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:137-138`）。`576%64==0` 使 `kBlockKSmem=64`、`kBlockKSmemV=64`、`kSwizzle=3`、`SShift_OPT=4`（`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:80-90`）。

## SMEM 预算、64 KiB Clamp 与地址复用

### 方程

```
hdim=576, hdimV=512, hdimNope=512, hdimRope=64
Q      = BM * 576 * sizeof(Element)
K      = BN * 576 * Num_Stages * sizeof(Element)   # SmemLayoutK* 带 stage 维
V      = BN * 512 * sizeof(Element)                # 仅逻辑大小；kernel 实际复用 K 的 stage 读 V^T
O      = BM * 512 * 4                              # kSmemOSize 固定按 ElementAccum=float 计算

kSmemSize = Share ? max(max(Q, K), O) : max(Q + K, O)     # 不含 V！V 吸收进 K
smem_size = min(kSmemSize, arch == xcore1000 ? 64 KiB : 128 KiB)
```

`kSmemSize` 与各分量来自 `mcFlashMLA/csrc/flash_kernel/kernel_traits.h:237-243`；`V` 不进入公式（`kSmemKVSize` 定义但未用于 `kSmemSize`），因为 MLA 中 `V = K[..., :512]`，kernel 从 `sK` 的同一 stage 取 V^T。clamp 与 `cudaFuncSetAttribute`（`smem_size>=32 KiB` 时）在 `mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:36-60`。

以 bf16（`sizeof(Element)=2`）代入：

| 配置 | Q | K (含 stages) | O (按 fp32) | kSmemSize | 实际 smem_size |
|---|---|---|---|---|---|
| xc1000 64×16, Stages=2 | 64×576×2 = 72 KiB | 16×576×2×2 = 36 KiB | 64×512×4 = 128 KiB | **128 KiB** | **64 KiB**（clamp） |
| xc1000 32×16, Stages=2 | 32×576×2 = 36 KiB | 36 KiB | 64 KiB | 64 KiB | 64 KiB |
| xc1000 16×16, Stages=1 | 16×576×2 = 18 KiB | 16×576×2 = 18 KiB | 32 KiB | 32 KiB | 32 KiB |
| xc1500 64×32, Stages=2 | 72 KiB | 32×576×2×2 = 72 KiB | 128 KiB | **128 KiB** | **128 KiB** |
| xc1500 64×16, Stages=2（实例化存在） | 72 KiB | 36 KiB | 128 KiB | 128 KiB | 128 KiB |

**注意**：xc1000 64×16 的 Q 全宽 576×64 bf16 是 72 KiB，超过 64 KiB clamp；kernel 通过“Nope 512 列（64 KiB）→ 读入寄存器 → Rope 64 列（8 KiB，复用同一 smem 基址）→ 读入寄存器 → `flash::concat`”把同时驻留的 Q 压到 ≤64 KiB（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:277-287`、`:351-367`、`mcFlashMLA/csrc/utils/utils.h:945`）。

### xc1000 64×16 的同址布局

```
smem_ 基址（64 KiB 实际分配）:
  Q 阶段1: sNopeQ [64,512] bf16 = 64 KiB (与 sQ/sK 同址)
  Q 阶段2: sRopeQ [64,64] bf16 = 8 KiB  (复用基址，nope 已进寄存器)
  K 2-stage: sK / SmemLayoutK424 [16,576,2] bf16 = 36 KiB
  V^T 视图:  sVt = SmemLayoutVtransposed424，起点= sK.data()，从 K stage 前 512 列读 V^T
  Epilogue:  NoSplit O [64,512] bf16 = 64 KiB；Split O 半宽 [64,256] fp32 = 64 KiB × 2 趟
```

对应源码：`sQ/sNopeQ/sRopeQ` 全部 `make_smem_ptr(smem_)`，`sK` 起点 `sNopeQ.data()`，`sVt/sVtNoSwizzle` 起点 `sV.data()==sK.data()`（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:277-286`）；`store_64x16_xcore1000` 的 NoSplit 用 `SmemLayoutO`（bf16，`ElementO=Element`），Split 用 `ElementO=ElementAccum`、`gOaccum` 形状 `Shape<Int<kBlockM>, Int<kHeadDimV/2>>` 且第二次写回前 `tOgOaccum.data() += (kHeadDimV/2)`（`:26-31`、`:58-118`、`:119-205`）。

### xc1500 64×32 的同址布局

```
smem_ 基址（128 KiB 实际分配）:
  主循环: sQ [64,576] bf16 = 72 KiB -> 搬入寄存器后 sK [32,576,2] bf16 = 72 KiB 复用同址
          sVt = SmemLayoutVtransposed242，起点 sK.data()（V^T 用 LDS_TRANS 从 K242 stage 读）
          sP = sK.data() + size(sK)（偏移 72 KiB），[64,32] bf16 = 4 KiB
          sRowMax = smem_ + size(sP)/2 + size(sK)/2（fp32 单位，偏移 72+4=76 KiB），512 B
  Epilogue: O [64,512] fp32 = 128 KiB（Split 整宽或 NoSplit 均覆盖基址，NoSplit 实际只写前 64 KiB）
```

对应源码：`sQ` 与 `sQ_NoSwizzle` 在 `smem_`，`sK`/`sK_NoSwizzle` 在 `sQ.data()`，`sVt` 在 `sK.data()`，`sP` 在 `sK.data()+size(sK)`，`sRowMax` 地址按 `size(sP)/2 + size(sK)/2` 的 fp32 指针偏移计算（`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:174-183`）；store 用 `SmemLayoutO` 并以 `SmemCopyAtomO`/`SmemCopyAtomOaccum` 选择 bf16/fp32（`:43-62`、`:101-108`）。

### ASCII 流水（xc1500 64×32）

```
[async Q: gQ -> sQ(72K)] barrier_gvm<0> ; LDS Q -> tSrQ(regs) ; sync
[warp_idx<4: copy_page(n_block) + copy_b128_page_bsm_async K -> sK[wr]] ; wr^=1
for n_block descending:
  barrier_gvm<0>
  gemm_prefetch_lds<A_in_regs=true,B_in_regs=false,prefetch=4>(acc_s, Q, K[rd])
  --- schedbound_begin() (无配对 end) ---
  mask.apply_mask(acc_s, col=n*32 + (tidx/64)/4*16, row=m*64 + (tidx/64)%4*16 + (tidx&0xf))
  get_row_max(acc_s, scores_max_prev, sRowMax)
  warp_idx<4: copy_page(n-1) + async K -> sK[wr]; wr^=1
  softmax_rescale_o_without_row_max(acc_s, acc_o, scores_max_prev)
  convert acc_s -> rP ; copy rP -> sP ; sync
  gemm<false,false>(acc_o, sP, sVt[rd], ...)
  rd ^= 1
epilogue: NoSplit/Split store_64x32 (fp32 O 128 KiB)
```

（`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:256-326`；`gemm_prefetch_lds` 在 `mcFlashMLA/csrc/utils/utils.h:139`。）

## xcore1000 64×16：Q 顺序复用、K 2-stage 与半宽 Split-O

1. **Q 的两段加载与寄存器合并**：`copy_b128` 先把 `gNopeQ`（512 列）与 `gRopeQ`（64 列）分别读到 `tNopeQrNopeQ`/`tRopeQrRopeQ`；然后 `cute::copy(tNopeQrNopeQ, tNopeQsNopeQ)` → `sync_threads` → `smem_tiled_copy_Q` 读到 `tSrNopeQ` → `sync`；再用同一基址 `sRopeQ` 写 8 KiB → `sync` → 读 `tSrRopeQ` → `sync`；最后 `flash::concat(tSrNopeQ, tSrRopeQ, tSrQ)` 在寄存器拼成 576 宽的 `tSrQ`（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:351-367`）。四次 `sync_threads` 是这一复用的代价；`sQ` 本身不再被完整使用（`tSrQ` 来自 concat）。
2. **K 2-stage 由寄存器中转**：`copy_b32_page_one` 以 32-bit 读把 `gK` 的当前页读到 `tKrK`，循环内 `cute::copy(tKrK, tKsK(_,_,_,Ksmem_write_index))` → `sync_threads` → 再预取下一块 `copy_b32_page_one(n_block-1)`；`gemm` 用 `tSsK(_,_,_,Ksmem_read_index)`；循环尾 `Ksmem_read_index ^= 1`，而 `Ksmem_write_index` 在写后立即异或（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:370-432`、`copy_b32_page_one` 定义见 `mcFlashMLA/csrc/utils/utils.h:808-855`）。注意 `Num_Stages` 虽为 2，但 `tSrK` 绑定 `sK(_,_,0)`（`tiled_mma_s.get_thread_slice(tidx_mma_s).partition_fragment_B(sK(_,_,0))`，`:308`），stage 选择通过 `tSsK(_,_,_,Ksmem_read_index)` 的 K 维传入。
3. **QK 在 8 wave 上成对重复，PV 用 4×2**：`tidx_mma_s = tidx & 0xFF` 只取 256 个线程的切片（`kAtomLayoutMS = min(64/16, 8) = 4`，4 个 wave 覆盖 64 行）；源码注释明确 `gemm S is 4x1 wave layout, wave(n) compute the same S with wave(n + 4)`（`:301-304`）。`TiledMmaO` 是 `Layout<Shape<kAtomLayoutMO=4, kNWarps/4=2, _1>>` 的 4×2 分割，使 8 个 wave 分摊 `kHeadDimV=512`（`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:105-113`）。这解释了为什么 `softmax_rescale_o` 的参数 `AddVec=false`、`Syncthreads=false`，以及 `schedbound` 不用于 64×16（没有 mask smem 与异步 V 的冲突）。
4. **V 从 K stage 读出**：循环内 `lds4x4_with_swizzle424(tOsVt(_,_,Ksmem_read_index), tOrVt)`（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:423`）以自定义 LDS 从 `SmemLayoutVtransposed424` 读 V^T 到寄存器 `tOrVt`，再 `permute_4x4_b16` 重排（`:426-427`），最后 `gemm_rr(acc_o, tOrP, tOrVt, tiled_mma_o)` 做寄存器—寄存器 PV（`:430`；`gemm_rr` 见 `mcFlashMLA/csrc/utils/utils.h:196`、`lds4x4_with_swizzle424` 见 `mcFlashMLA/csrc/utils/utils.h:979`、`permute_4x4_b16` 见 `mcFlashMLA/csrc/utils/utils.h:1000`）。这里 **没有** `LDSB64Trans4x16Atom`：`MACA_ARCH_LDS_TRANS_ENABLED` 只在 `__MACA_ARCH__==1500` 定义（`mcFlashMLA/csrc/mctlass/include/cute/arch/copy_sm80.hpp:37-42`、`:183-201`）。
5. **NoSplit 与 Split 的 epilogue 分支**：`NoSplit` 时 `store_64x16_xcore1000<...,false>` 把 `acc_o` 转成 `ElementO=Element`（bf16），经 `SmemLayoutO`（64 KiB）写回 `params.o_ptr`，同时由 `normalize_softmax_lse<...,Split=false>` 写 LSE；Split 时 `ElementO=ElementAccum`（fp32），`gOaccum` 只覆盖 `kHeadDimV/2=256` 列、跨度为 `kHeadDimV`，先用 `k=0,1` 两对列写前 256 列，`tOgOaccum.data() += 256` 后再用 `k=2,3` 写后 256 列；每趟 `64×256×4=64 KiB` 恰好塞进 64 KiB（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:22-31`、`:58-118`、`:119-205`）。`softmax.normalize_softmax_lse` 的 `Split=true` 重载走 `sRowMax`/`sRowSum` 语义（`mcFlashMLA/csrc/flash_kernel/feature/softmax.h:438-509`）。
6. **softmax / mask 语义**：`softmax_rescale_o<Is_first,Check_inf=false,Syncthreads=false,AddVec=false>` 在 `scale_apply_exp2` 中同样以 `pk_fma_f32` 做 `x*scale - max*scale`，`max==-inf` 时把 max 置 0 防 NaN；`Check_inf=Is_causal || !Is_even_MN` 由 kernel 传入（`:421`）；`Mask<Is_causal,Is_enable_dcp>` 的 causal 右界为 `min(tot_seqlen_k, row_idx/ngroups + 1 + tot_seqlen_k - max_seqlen_q/ngroups)`，DCP 时 `actual_col_idx = col_idx * cp_world_size + cp_rank + 1`，越界写 `-INFINITY`（`mcFlashMLA/csrc/flash_kernel/feature/mask.h:42-123`、`mcFlashMLA/csrc/flash_kernel/feature/softmax.h:79-145`）。

## xcore1500 64×32：K242 2-stage、sP/sRowMax 与整宽 Split-O

1. **K242 + Vtransposed242 的 swizzle 偏置**：`sK` 用 `SmemLayoutK242`（`Swizzle<2,4,2>`），`sVt` 用 `SmemLayoutVtransposed242`（同 `Swizzle<2,4,2>` 作用于 `Layout<Shape<kBlockKSmemV,kBlockN,Stages>, Stride<_1,kBlockKSmemV,kBlockN*kHeadDim>>`）；Q 用 `SmemLayoutQ`（`Swizzle<3,3,3>`）并配 `swz333_offset=get_swizzle_offset<8,3,3,3>(tidx)`，K 用 `swz242_swap_offset=get_swizzle_offset<8,2,4,2>(tidx) + ((tidx&63)>=32 ? ((tidx&1)==0?8:-8):0)`（`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:131-137`、`:185-214`；`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:185-197`）。LDS 侧再用三组手工偏置：`swz242_diff_lds_b128`、`swz242_diff_lds_trans_b128`、`swz242_swap_offset`，分别用于 `smem_tiled_copy_K`、`smem_tiled_copy_V` 与 `tKgK`（`:227-236`）。
2. **8 warp 的 4×2 QK 与 4 warp 载 K**：`TiledMmaS_16x16x32_4x2` 的布局是 `Shape<kAtomLayoutMS=4, kNWarps/4=2, _1>`，16×16×32 的 atom 使 QK 的 K 维一次覆盖 32（与 `kBlockN=32` 对齐）；`tidx_load_k = tidx & 0xFF` 让 KV 的 gmem→smem 分区只依赖低 256 线程的切片，且只有 `warp_idx<4` 执行 `copy_page` 与 `copy_b128_page_bsm_async`（`:194-200`、`:269-274`、`:307-313`）。`sK` 只有 2 个 stage（`Num_Stages=2`），`Ksmem_read_index/write_index` 在每次 K 写/读完异或（`:274`、`:312`、`:325`）。
3. **mask 与 softmax 拆成两步**：`mask.apply_mask` 的列偏移为 `n_block*kBlockN + (tidx/64)/4*16`、行偏移为 `m_block*kBlockM + (tidx/64)%kAtomLayoutMS*16 + (tidx&0xf)`（`:301-303`）；随后 `softmax.get_row_max<Is_first=false>(acc_s, scores_max_prev, sRowMax, scale)` 写 `sRowMax`（`mcFlashMLA/csrc/flash_kernel/feature/softmax.h:334-363`），循环内 `softmax_rescale_o_without_row_max<false, Check_inf, true>(acc_s, acc_o, scores_max_prev, scale)` 以 `sRowMax` 已含的 max 做 exp/rescale（`:314`；`mcFlashMLA/csrc/flash_kernel/feature/softmax.h:365-437`）。P 先 `CONVERT_TENSOR_TYPE` 成 bf16 再 `copy(smem_tiled_copy_S, rP, tPsP)` 写 `sP` 并 `sync_threads`（`:316-319`），PV `gemm<false,false>` 从 `sP` 读 P、从 `sVt` 经 `LDSB64Trans4x16Atom` 读 V^T（`:321-324`）。
4. **拆分 schedbound 的未闭合**：注释说明 `__builtin_mxc_schedbound_begin()` 用于把 gemmQK 与 gemmPV 分成两个调度块以给 LDS 预取留机会（`:293-297`），但该文件没有 `schedbound_end()` 调用；对比 xc1000 k64 与 xc1500 64×16 的对应实现都有成对 begin/end 的习惯，这一处是否由编译器容忍、是否使后续 softmax/PV 全落入同一调度块，需要编译产物或上机 profiling 验证。
5. **整宽 fp32 Split-O**：`store_64x32_xcore1500` 的 `ElementO = Split ? ElementAccum : Element`；`SmemTiledCopyO = Split ? SmemCopyAtomOaccum : SmemCopyAtomO`，`taccOrOaccum` 经 `make_tiled_copy_C` 分区写入 `sOaccum`（`SmemLayoutO`，按 fp32 算 128 KiB）；`row_offset_oaccum` 以 `(((split_offset+n_split_idx)*h + bidh)*seqlen_q + m_block*kBlockM) * d_v` 定位到 `oaccum_ptr`，`row_offset_lseaccum` 对 Split 用 `(split_offset+n_split_idx)*h + bidh` 的头-批错排、NoSplit 用 `(n_split_idx*b + bidb)*h + bidh`，与 combine 的 `(split_offset*hs + hs_idx) * d_v`（`hs = h * seqlen_q`）索引约定一致（`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:22-109`；combine 端见下节与 `mcFlashMLA/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h:48-52`、`:133-137`）。
6. **为什么 64×32 比 64×16 适合 128 KiB 目标**：BN 翻倍使 `sK` 从 36 KiB 升到 72 KiB、`sP` 从 2 KiB 升到 4 KiB，但 Q 仍是 72 KiB，O 仍是 128 KiB；`kSmemSize = max(Q,K,O)` 保持 128 KiB 不变，因此免费获得更大的 N tile（每轮 QK/PV 覆盖 32 个 KV token，减少循环次数与 sync 次数），代价是 `sK` 与 `sVt` 共享的 72 KiB 缓冲、K 只有 4 个 warp 搬运，以及 P 需要额外的 `sP` 写入与一次 `sync_threads`（对比 xc1000 64×16 的 P 留在寄存器 `tOrP` 直接 `gemm_rr`）。xc1000 若照搬 64×32，`K=32×576×2×2=72 KiB` 已超 64 KiB clamp 且 O 也放不下，所以只能选 BN=16。

## Split-KV Combine、元数据与 num_splits 协议

### Combine 的结构

`combine_attn_seqk_parallel_splitkv_mla<Kernel_traits, kBlockM, Log_max_splits, Is_even_K>`（`mcFlashMLA/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h:16-205`）：

- 常量：`kMaxSplits = 1 << Log_max_splits`；`kNThreads = kBlockM==1 ? 64 : (kBlockM==2 ? 128 : 256)`；`kBlockM` 只允许 1/2/4/8/16/32；共享内存 `sLSE[kMaxSplits][kBlockM + 1]`（`ElementAccum` float，`+1` 减少 bank conflict）。`kNLsePerThread = ceil(kMaxSplits*kBlockM / kNThreads)`，`kRowsPerLoadLSE = kNThreads / kBlockM`，`kRowsPerLoadTranspose = min(kRowsPerLoadLSE, kMaxSplits)`；三个 `static_assert` 约束 `kRowsPerLoadTranspose<=64` 且 `kNLsePerThread*kRowsPerLoadTranspose<=kMaxSplits`（`:21-31`、`:67-98`）。
- 索引与早退：`hs = h*seqlen_q`、`batch_idx = (bidx*kBlockM)/hs`、`hs_idx = (bidx*kBlockM)%hs`、`split_offset = num_splits_ptr[batch_idx]`、`actual_num_splits = num_splits_ptr[batch_idx+1]-split_offset`；`FLASH_DEVICE_ASSERT(actual_num_splits<=kMaxSplits)`；`actual_num_splits==1` 直接 `return`（`:33-44`）。
- LSE 归并：先把 `LSEaccum` 读入 `sLSE`（越界补 `-INFINITY`）→ `sync_threads` → 转置读入 `lse_accum` → `lse_max` 跨 split 最大（`Allreduce<kRowsPerLoadTranspose>`，`-INFINITY` 时置 0）→ `lse_sum = Σ __expf(lse_accum - lse_max)`（再 allreduce）→ `lse_logsum = (lse_sum==0 || lse_sum!=lse_sum) ? INFINITY : __logf(lse_sum)+lse_max` → 写 `gLSE`（`unpadded_lse` 时走 `gLSE_unpadded` 的 transpose layout）→ 把 `exp(lse_accum - lse_logsum)` 写回 `sLSE` 作为每 split 的 scale（`:48-131`）。全 `-inf` 时 `lse_logsum=+INF` 是为了避免 `lse_accum - (-INF)` 出现 NaN（注释 `:112-114`）。
- Oaccum 融合：`gOaccum` 起点 `(split_offset*hs + hs_idx)*d_v`，shape `[kBlockM, kHeadDimV]`、stride `[d_v, 1]`，每 split 前进 `hs * d_v`；每个线程的两列用 `pk_fma_f32` 做 `tOrO = tOrOaccum * lse_scale + tOrO`；最后 `CONVERT_TENSOR_TYPE(ElementAccum, ElementO, tOrO, rO)`，按 `(head_idx, row)` 计算 `o_ptr`，用 `__builtin_mxc_stg_b64_predicator` 以 `idx < lse_size && (Is_even_K || col < d_v)` 谓词写回（`:133-205`）。
- 两条同步屏障：LSE 写回前有 `sync_threads` 与 `barrier`（`:149-150`）；Oaccum 阶段每个 split 使用 `flash::copy_b128`（`:160-164`）。
- 编译期 switch：`COMBINE_BLOCKM_SWITCH(batch, headq, seqlenq)` 按 `totl_qo_num = seqlen_q*h` 与 `tot_block_num = b*h*seqlen_q` 选 `kBlockM`：`totl_qo_num==2 → 2`；`<16 && %4==0 → 4`；否则 `tot_block_num>=1024 && totl_qo_num%16==0 → 16`；否则 `%4==0 → 4`；否则 `1`（`mcFlashMLA/csrc/utils/static_switch.h:172-196`）。`NUMSPLITS_SWITCH(num_sm_parts)` 把 `num_sm_parts` 映射到 `kLogMaxSplits`：≤2→1、≤4→2、≤8→3、≤16→4、≤32→5、≤64→6、≤128→7、≤256→8，>256 时没有分支（宏返回 void，combine 不发射）（`mcFlashMLA/csrc/utils/static_switch.h:143-170`）。
- 注意 combine 参数是 `params.num_sm_parts`（分区数，而非每 batch 的 split 数）；每个 batch 的 `actual_num_splits` 来自 `num_splits` 前缀和，保证 `<= kMaxSplits`（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:66-75`、`mcFlashMLA/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h:40-43`）。

### Metadata 协议

`get_mla_metadata_kernel`（`__launch_bounds__(32,1,1)`，单 warp、动态 smem `int*(batch*5+1)`，`mcFlashMLA/csrc/instantiations/flash_fwd_mla_metadata.cu:7-96`）：

1. **总块数**：对每个 batch `cur_s_k = (topk==-1) ? seqlens_k_ptr[i] : topk`；`num_blocks = floor((cur_s_k-1)/block_size_n) - 0 + 1`（`first=0`），`total_num_blocks += num_blocks + fixed_overhead_num_blocks`；`seqlens_k==0` 仍给 1 个 block（注释说明后续 kernel 会修正）；warp 内 `__shfl_xor_sync` 归约 total（`:24-44`）。
2. **payload**：`payload = ceil_div(total_num_blocks, num_sm_parts) + fixed_overhead_num_blocks`；`fixed_overhead_num_blocks` 在 API 中稠密/稀疏都为 **5**（`mcFlashMLA/csrc/flash_api/flash_api.cpp:57-93`）。
3. **贪心切分**：单线程（`threadIdx.x==0`）从 `(now_idx, now_block, now_n_split_idx)` 出发；若 `remain_payload >= now_remain_blocks + fixed_overhead`，整段吸收该 batch、推进 `now_idx`、`cum_num_splits += now_n_split_idx+1`、写 `num_splits_shared[now_idx+1]`；否则若 `remain_payload - fixed_overhead > 0`，切出 `now_block += remain_payload - fixed_overhead`、`++now_n_split_idx` 并结束本分区；每个分区写 `int4{begin_idx, begin_block+first_block_idx[begin], end_idx, end_block...}` 到 `tile_scheduler_metadata_ptr + i*TileSchedulerMetaDataSize`，并在偏移 4 写 `begin_n_split_idx`；结尾 `FLASH_DEVICE_ASSERT(now_idx==batch_size && now_block==0 && now_n_split_idx==0)`（`:46-84`）。
4. **num_splits 前缀和**：末尾 `__syncwarp` 后 32 线程写 `num_splits_ptr[i]`（`:85-89`）；`num_sm_parts` 由 API 的 `tile_scheduler_metadata.size(0)` 给出（`mcFlashMLA/csrc/flash_api/flash_api.cpp:258-268`）。
5. **API 侧的 num_sm_parts**：稠密 `max(sm_count / h_k / ceil_div(num_q_tokens_per_head_k, block_m), 1)`；稀疏 `max((sm_count/2) / h_k / (ceil_div(h_q/h_k, 2*64) * s_q), 1)`；`block_n` 同时作为 `k_block_size` 返回（`mcFlashMLA/csrc/flash_api/flash_api.cpp:57-93`）。`fwd_kvcache_mla` 传入 `head_size` 必须为 576、`q/k/v` dtype 为 bf16/fp16、FP8 被 `TORCH_CHECK` 拒绝；分配 `softmax_lse_accum` 形状 `{batch_size + num_sm_parts, num_heads, seqlen_q}` fp32 与 `out_accum` `{batch_size + num_sm_parts, num_heads, seqlen_q, head_size_v}` fp32（`mcFlashMLA/csrc/flash_api/flash_api.cpp:95-130`、`:250-280`）。
6. **kernel 侧消费**：dense hub 每个分区读 `int4` 解出 `begin_idx/sched_begin_block_idx/end_idx/sched_end_block_idx`，再读 `tile_scheduler_metadata_ptr[4]` 得 `begin_n_split_idx`；循环 `for (batch_id=begin_idx; batch_id<=end_idx; ++batch_id)`，首尾 batch 使用调度块的 `n_block_min/n_block_max`，中间 batch 用完整 `[0, ceil_div(seqlen_k, kBlockN))`；`NoSplit = num_splits_ptr[batch_id+1]-num_splits_ptr[batch_id] == 1` 传给每个 tile kernel（`mcFlashMLA/csrc/flash_kernel/flash_dense_mla_decode_kernel.h:40-59`）。

### 文本版协议示意

```
get_mla_metadata (1 warp, 1 CTA):
  total = Σ_b (ceil(seqlen_k[b]/BN) + 5)          # topk>=0 时 seqlen_k 用 topk
  payload = ceil(total / num_sm_parts) + 5
  partition p = [begin_idx, begin_block .. end_idx, end_block] + begin_n_split_idx
  num_splits[b] = prefix sum of per-batch split counts
        │
        ▼
dense tile kernel: grid (ceil(seqlen_q/BM), h, num_sm_parts)
  each partition loops its batch range; per batch: NoSplit = (Δnum_splits == 1)
        │  writes O (NoSplit) or fp32 Oaccum + fp32 LSEaccum (Split)
        ▼
combine kernel: grid (ceil(b*h*seqlen_q / kBlockM), 1, 1), threads 64/128/256
  actual_num_splits = num_splits[b+1]-num_splits[b]; ==1 → return
  else LSE logsumexp (all -inf → +INF) → per-split scale → weighted sum of Oaccum → write O
```

## Trick 五问表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| V 吸收进 K latent（V=K[..., :512]，不存 V） | 省 SMEM 与 gmem 带宽：K 576 列已含 V，`kSmemSize` 公式不含 V；sVt 直接复用 sK stage | 要求 `kHeadDim=576,kHeadDimV=512` 且 V 必须等于 K 前 512 列（架构约束）；V 只能按 K 的 swizzle/stage 读（xc1000 需 `lds4x4_with_swizzle424`，xc1500 需 `LDS_TRANS`） | 数学上等价于对 V 的常规 PV；但 V^T 从 K 的 bf16/fp16 布局转置读出，精度与直接读 V 相同 | 若调用方传入独立 V（`vcache` 与 `kcache` 不同）或 head_dim 不是 576/512，V 吸收不成立；非 1500 目标用 `LDSB64Trans4x16Atom` 会触发 `MACA_ARCH_LDS_TRANS_ENABLED` 缺失断言 | kernel/layout |
| xc1000 64×16 的 Q 顺序复用 + `concat` | 省 SMEM：把 72 KiB 的全宽 Q 压到 Nope 64 KiB + Rope 8 KiB 顺序占用同一基址 | 4 次 `sync_threads`；Q 必须全进寄存器（576 宽 × 64 行分片）；`tSrQ=concat(tSrNopeQ,tSrRopeQ)` 增加寄存器/搬运 | 不改变数值；只是把 Q 的 512+64 列分两次载入寄存器再拼接，点积顺序按列段拼接 | 若 Q 需要跨阶段保留在 smem（非 Share 模式）则不能复用；4 次 sync 在高并发小 batch 时成为开销；`sQ` 等全别名易被误读为同时驻留 | kernel/SMEM |
| 64×16 的 8 wave 成对重复 QK（`tidx&0xFF` + 4×2 PV） | 省跨 warp 归约/通信：wave4-7 重复算同一 S，使两个 4 行组各自拥有完整 S 并分别负责 512 列的 256 列 | QK 计算量翻倍；`tidx&0xFF` 使 8 warp 中只有 4 warp 的有效 slice 参与 QK 的 A/B 绑定；P 留在寄存器（`gemm_rr`）要求 PV 无 smem P | 不改变结果；重复计算的是同一 `acc_s`，softmax 各 wave 独立得到相同 rowmax/rowsum；不同 wave 的 O 列分片写回 | 计算受限场景（QK 占比高）会因 2× 重复 QK 变负；若 wave 间 `acc_s` 不一致（如 mask 偏移错误）会直接错；仅适用于 kHeadDimV=512 的 4×2 PV | kernel/并行 |
| 半宽两趟 Split-O（xc1000 64×16） | 省 SMEM：Split 的 fp32 O 只做 256 列（64 KiB/趟）并在两趟间推进 `tOgOaccum += 256` | 每趟都有 `sync_threads` 与 O_swizzle XOR 重排；两次 `copy_reg_to_global`；写回两次全局内存 | 仍按 fp32 累加后写 Oaccum；两趟分别写 `[0,256)` 与 `[256,512)`，与单趟 512 列在数值上等价（不改变每列求和） | 需要 combine 端按 `gOaccum` 的 `[split][hs][512]` 布局读回；若 `kHeadDimV/2` 与列跨度不一致会写错；O_swizzle 仅对 4×4 MMA 分片有效 | kernel/epilogue |
| xc1500 64×32 的 K242 2-stage + 4 warp 载 K | 省延迟与共享内存：2-stage 掩蔽 K 的 gmem/async 延迟；4 个 warp 载 72 KiB 减少非必要线程参与 | `swz242_swap_offset` 等手工 swizzle 偏移易错；只有 `warp_idx<4` 载 K（另外 4 个 warp 在等 `barrier_gvm`）；sP 写入与 `sync_threads` 引入额外同步 | 不改变数值（K 数据按 K242 重排，LDS 端用对应的 `swz242_diff_lds_*` 还原）；2-stage 只改时序 | `kBlockN` 不是 32 或 `kBlockKSmem` 不是 64 时 `static_assert` 失败；未闭合 `schedbound_begin` 可能使调度整段粘连；BN=16 的 1500 实例化存在但稠密 dispatch 不选 | kernel/SMEM |
| xc1500 整宽 fp32 Split-O（128 KiB） | 省寄存器与复杂度：Split 的 fp32 O 一次写 512 列，无需半宽两趟和 O_swizzle | `O` 按 `ElementAccum=4` 计 128 KiB，无论 NoSplit 还是 Split 都把 smem 顶到 128 KiB（NoSplit 实际只用 64 KiB 数据）；必须 128 KiB 目标 | 与半宽方案数学等价（都写 fp32 Oaccum）；NoSplit 仍以 bf16 写 O，LSE 由 `normalize_softmax_lse` 写 | C500 64 KiB block 无法承载 xc1500 稠密 kernel；NoSplit 多占 64 KiB 是纯浪费；`kSmemOSize` 若改为按 ElementO 计算需改 traits | kernel/SMEM |
| combine 的 LSE 转置归并 + 全 -inf→+INF | 省 gmem 往返与寄存器：LSE 先入 sLSE 转置成每线程连续，再一次性求 logsumexp；全 -inf 用 `+INF` 避免后续 NaN | `sLSE[kMaxSplits][kBlockM+1]` 随 `kMaxSplits` 与 `kBlockM` 增长；`kMaxSplits=256` 时 `kBlockM=16` 需 256×17×4≈17 KiB 共享内存；用 `__expf/__logf` | 融合公式 `O = Σ_s O_s * exp(lse_s - lse_logsum)` 在数学上等价于 split 合并；`__expf/__logf` 与 `exp2f/log2f` 或双精度实现存在末位差；全 -inf 写 `+INF` 而非 NaN 是约定语义 | `actual_num_splits==1` 早退；`num_sm_parts>256` 时 `NUMSPLITS_SWITCH` 无分支导致 combine 未发射；若 `num_splits` 前缀和越界会触发 `FLASH_DEVICE_ASSERT`；`unpadded_lse` 与 padded LSE 布局不同 | kernel/host |
| get_mla_metadata 的 payload + fixed_overhead=5 贪心切分 | 省 host 计算与同步：单 warp 一次 kernel 算出所有分区元数据、num_splits 前缀和与载荷均衡 | 单线程 `threadIdx.x==0` 串行贪心；`fixed_overhead=5` 是启发式常数；每 batch 加 5 个虚拟块再扣回（`remain_payload - 5`）；>batch 的 split 使 `num_splits` 前缀和与 `batch+num_sm_parts` 工作区增大 | 不涉及数值；切分只影响并行度与每分区 `n_block` 边界，进而影响 `NoSplit` 判定（Δnum_splits==1）与 combine 是否早退 | `num_sm_parts` 过大（接近或超过总块数）会使每分区 payload 仅剩 overhead、切分粒度变碎、combine 启动多而早退；`topk` 为负时用 `seqlens_k`；`total_num_blocks` 未计入 `fixed_overhead` 的二次修正可能导致分区尾部只剩 5 块空转 | host/metadata kernel |

## 纠偏与适用边界

1. **`kSmemSize` 不含 V**：traits 的 `kSmemKSize` 用 `SmemLayoutK424` 的 size（含 `Num_Stages`），`kSmemSize` 取 `max(max(Q,K),O)` 或 `max(Q+K,O)`，并不加 `kSmemVSize`；V 由 K latent 承担（`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:237-243`）。若按常规 FlashAttention 的 `K+V` 估算，会高估到 >128 KiB 并误判 clamp。
2. **`kSmemOSize` 按 `ElementAccum` 计算**：即使 NoSplit 的 `ElementO=Element`（bf16 64 KiB），`kSmemOSize = size(SmemLayoutO)*sizeof(ElementAccum) = 128 KiB` 仍主导 `kSmemSize`；这是 xc1500 稠密必须 128 KiB、xc1000 64×16 必须 clamp 到 64 KiB 的直接原因（`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:237-243`）。NoSplit 在 xc1500 上实际只写 `SmemLayoutO` 的前 64 KiB，多出的 64 KiB 是布局预留而非数据。
3. **`LDSB64Trans4x16Atom` 的硬件前提**：`cute/arch/copy_sm80.hpp` 只在 `__MACA_ARCH__==1500` 定义 `MACA_ARCH_LDS_TRANS_ENABLED`；非 1500 使用该 atom 会走 `CUTE_RUNTIME_ASSERT` 分支。xc1000 64×16 没有用它，而是用 `lds4x4_with_swizzle424` + `permute_4x4_b16` 手工转置；不要把 xc1500 的 V LDS 路径直接移植到 xc1000（`mcFlashMLA/csrc/mctlass/include/cute/arch/copy_sm80.hpp:37-42`、`:183-201`、`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:328-334`、`:423-430`）。
4. **Split-O 的 global 布局约定**：xc1000 半宽与 xc1500 整宽都把 `oaccum` 写成 `[split][h][seqlen_q][512]` 的 fp32（由 `row_offset_oaccum` 的 `((split_offset+n_split_idx)*h + bidh)*seqlen_q + m_block*BM` 推出），combine 的 `gOaccum` 也以 `split_offset*hs + hs_idx`、每 split 加 `hs*d_v` 来读；两端的 LSE 偏移（Split 用 `(split_offset+n_split_idx)`，NoSplit 用 `n_split_idx*b+bidb`）不同，是协议的一部分，不能按同一套 stride 改（`mcFlashMLA/csrc/flash_kernel/xcore1000/...:119-141`、`mcFlashMLA/csrc/flash_kernel/xcore1500/...:64-74`、`mcFlashMLA/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h:48-52`、`:133-137`）。
5. **xcore1500 稠密 64×16 分支**：`flash_dense_mla_decode_kernel.h` 在 `__MACA_ARCH__==1500` 时同时有 `kBlockN==16` 与 `kBlockN==32` 两个 `if constexpr`；当前 `run_mla_fwd_splitkv_dispatch<576, xcore1500>` 只以 `kBlockN=32` 调模板，且 `get_tile_size(arch>=1500)` 也返回 `block_n=32`。因此 64×16 的 xcore1500 dense 实例化（`m64n16...xcore1500.cu`）在当前 API 路径下不被选中；不能把它当作默认稠密路径（`mcFlashMLA/csrc/flash_kernel/flash_dense_mla_decode_kernel.h:63-70`、`mcFlashMLA/csrc/flash_dispatch/flash_fwd_dispatch_template.h:136-142`、`mcFlashMLA/csrc/flash_api/flash_api.cpp:35-37`）。
6. **`__MACA_ARCH__` 预处理的 `#else` 写法**：dense hub 的 `#if defined(__MACA_ARCH__) && (__MACA_ARCH__ == 1500)` 之后写的是 `#else defined(__MACA_ARCH__) && (__MACA_ARCH__ == 1000)`；`#else` 后的 token 被预处理器忽略，因此该分支实际是“非 1500 的所有架构”，包括未来非 1000/1500 的目标。这不是 1000-only 的强约束（`mcFlashMLA/csrc/flash_kernel/flash_dense_mla_decode_kernel.h:63-82`）。
7. **combine 的 `kBlockM` 范围与 switch 不一致**：static_assert 允许 8/32，但 `COMBINE_BLOCKM_SWITCH` 只会产出 1/2/4/16；因此 8/32 仅作为库内模板的潜在扩展，不在当前 dispatch 路径。`kNThreads` 为 64/128/256 对应 `kBlockM=1/2/其余`（`mcFlashMLA/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h:23-27`、`mcFlashMLA/csrc/utils/static_switch.h:172-196`）。
8. **mask 的 causal 公式按 `ngroups` 缩放**：`col_idx_limit_right = min(tot_seqlen_k, row_idx/ngroups + 1 + tot_seqlen_k - max_seqlen_q/ngroups)`，这是 GQA/MLA 分组下 `q` 的每 `ngroups` 行共享一段 KV 的约定；DCP 时 `actual_col_idx = col_idx * cp_world_size + cp_rank + 1` 从 1 计。若调用方把 `ngroups=1` 以外的行号语义搞错，会直接 mask 错列；DCP 的 `tot_seqlen_k` 来自 `BlockInfo::tot_seqlen_k = cp_tot_seqused_k[bidb]`（`mcFlashMLA/csrc/flash_kernel/feature/mask.h:42-123`、`mcFlashMLA/csrc/utils/block_info.h:11-46`）。

## 源码证据（固定 HEAD）

固定 HEAD：`82c9f1bbda344cef2d17c67e3f4de14b235e4959`（快照 `maca-deepdive-mcflashmla-82c9f1bb`）。

| 仓库 | 快照 | 40-char HEAD | 关键路径与行段 |
|---|---|---|---|
| `mcFlashMLA` | `maca-deepdive-mcflashmla-82c9f1bb` | `82c9f1bbda344cef2d17c67e3f4de14b235e4959` | `mcFlashMLA/csrc/flash_dispatch/flash_fwd_dispatch_template.h:94-150`；`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:36-77`；`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:17-113,131-137,173-243`；`mcFlashMLA/csrc/flash_kernel/flash_dense_mla_decode_kernel.h:31-86`；`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:22-110,119-208,211-238,277-287,301-310,351-367,394-438`；`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:22-109,112-138,174-236,256-332`；`mcFlashMLA/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h:16-51,48-131,133-205`；`mcFlashMLA/csrc/flash_kernel/feature/softmax.h:79-145,147-268,334-437,438-509`；`mcFlashMLA/csrc/flash_kernel/feature/mask.h:42-123,125-151`；`mcFlashMLA/csrc/flash_api/flash_api.cpp:27-93,95-130,250-280`；`mcFlashMLA/csrc/instantiations/flash_fwd_mla_metadata.cu:7-96`；`mcFlashMLA/csrc/instantiations/xcore1000/flash_fwd_mla_hdimqk576_hdimv512_m64n16_bf16_True_True_split_xcore1000.cu:1-18`；`mcFlashMLA/csrc/instantiations/xcore1500/flash_fwd_mla_hdimqk576_hdimv512_m64n16_bf16_True_True_split_xcore1500.cu:1-19`；`mcFlashMLA/csrc/instantiations/xcore1500/flash_fwd_mla_hdimqk576_hdimv512_m64n32_bf16_True_True_split_xcore1500.cu:1-19`；`mcFlashMLA/csrc/utils/static_switch.h:115-124,143-196`；`mcFlashMLA/csrc/utils/utils.h:139-230,691-777,808-855,945-1045`；`mcFlashMLA/csrc/utils/block_info.h:11-46`；`mcFlashMLA/csrc/mctlass/include/cute/arch/copy_sm80.hpp:37-42,183-201` |

## 未决问题与验证边界

- **未上机验证**：所有 tile、SMEM、clamp 与协议结论来自 `82c9f1bb` 固定源码；C500/C550/C600-U 上的实际 occupancy、`smem_size=64 KiB` clamp 后 64×16 是否真的不越界（尤其 `sRowMax`/`sP` 等隐式占用）、combine 的 `kMaxSplits=256` 大共享内存能否驻留均未实测。特别注意：xc1000 64×16 的 kernel 中 `sRowMax`/`sP` 这类额外缓冲是否与 `smem_` 布局重叠在 64 KiB 内，代码里没有单独偏移（其 `sQ/sK/sVt` 全在基址），需结合 PTX/实际 launch 配置复核（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:277-287`、`:390-438`）。
- **xc1500 64×32 的未闭合 `schedbound_begin`**：`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:297` 只有 `begin` 没有 `end`；可能是省略/遗留，也可能导致编译器把后续全部指令纳入同一调度区。需要看 cucc 生成的汇编或 profiling 才能判定；本卡只记录源码事实，不推断行为。
- **xc1000 64×16 的 QK 重复真实性**：`tidx_mma_s = tidx & 0xFF` 与注释说明 wave4-7 重复算同一 S；但 `tSrQ/tSrK` 的 fragment 分配与 `tSrK` 绑定 `sK(_,_,0)`（stage 0）是否意味着 `gemm` 的 stage 选择只在 `tSsK(_,_,_,Ksmem_read_index)` 上生效、以及重复计算是否在所有 `seqlen_q`/`ngroups` 下都成立，需对照 MMA 指令布局和数值输出验证（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:301-310`、`:413-416`）。
- **`NUMSPLITS_SWITCH` >256 的行为**：宏在 `NUMSPLITS>256` 时没有 `else` 分支，lambda 返回 void；`run_flash_splitkv_fwd_mla` 中的 combine launch 位于 `__VA_ARGS__()` 内，因此 `num_sm_parts>256` 时 combine 不会发射，但主 kernel 仍按 `num_sm_parts` 网格运行并写 `oaccum`。这是否导致输出直接为未归约的 Oaccum（或调用方保证 `num_sm_parts<=256`）需要结合 API 侧 `sm_count`/`h_k` 上限确认；本卡只确认源码上限为 256（`mcFlashMLA/csrc/utils/static_switch.h:143-170`、`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:66-75`）。
- **combine LSE 精度**：`__expf/__logf` 的单精度近似与 `sLSE` fp32 存储的 LSE 重标定，在极端 logits 或大 `num_splits` 下与逐 split 精确 logsumexp 的误差未测；`lse_logsum=+INF` 时后续 `exp(lse-INF)` 的语义在硬件 `exp` 上是否确实得到 0（而非 NaN）需对拍。
- **Metadata 的 `num_sm_parts` 与工作区大小**：API 分配 `batch_size + num_sm_parts` 个槽位；`get_mla_metadata_kernel` 的 `num_splits_shared` 大小 `batch_size+1`、`seqlens_k_shared` 等按 `batch_size*5+1` 计算（`mcFlashMLA/csrc/instantiations/flash_fwd_mla_metadata.cu:17-22`、`:92-95`）；当 `batch_size` 很大或 `num_sm_parts` 接近 batch 时，`out_accum` 的 `split_offset` 最大值是否严格 ≤ `batch+num_sm_parts-1` 需用边界参数验证（尤其 `total_num_blocks` 含 `fixed_overhead` 的切分）。
- **关联卡**：[mcflashmla-sparse-dcp-and-metadata-scheduling.md](mcflashmla-sparse-dcp-and-metadata-scheduling.md)（同一仓库的稀疏/DCP/metadata 调度与 64 KiB/128 KiB clamp 既有整理）、[flashattn-maca-fwd-xcore1000-vs-xcore1500-and-features.md](flashattn-maca-fwd-xcore1000-vs-xcore1500-and-features.md)（同架构 xcore1000/xcore1500 前向对照）、[mctlass-maca-cp-async-swizzle-and-epilogue.md](mctlass-maca-cp-async-swizzle-and-epilogue.md)（swizzle 与 async copy 布局）、[c500.md](../../../metax/hardware/guides/c500.md)、[cross-chip-arch-constraints-and-macro-dispatch.md](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。
