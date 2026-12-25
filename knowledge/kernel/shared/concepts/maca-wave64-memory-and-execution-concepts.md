---
type: Concept
title: Wave-64 执行模型与片上存储概念：AP/PEU/16-lane 子组、GVM-BSM-WSM-LDS_TRANS、Slot-2 共享与 swizzle
description: 基于 mcoplib 优化指南、flashattn、mcTlass 与 McFlashInfer 固定快照的 MACA 微架构概念卡：64 线程 wave、每 AP 4 PEU 与 8 wave/PEU、16-lane shuffle 子组、GVM/BSM/WSM 与 LDS_TRANS 数据路径、Slot-2 与 MMA/VALU 重叠边界、静态寄存器分配与占用率方程、C500 64 KiB 与 C600 128 KiB shared 分档、bank conflict swizzle/padding 机制。
tags:
- task.design
- task.lookup
- topic.architecture
- topic.hardware
- topic.memory
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: src-c600-guide
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L24-L202
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: src-c600u-triton
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L57-L90
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: reference
- key: src-c500-guide
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L11-L78
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md
  role: reference
- key: src-c500-techniques
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md#L8-L935
  locator: Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md
  role: reference
- key: src-common-cuh
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/include/common.cuh#L46-L54
  locator: include/common.cuh
  role: header
- key: src-hgemm-analysis
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/docs/hgemm_gptq_analysis.md#L44-L526
  locator: docs/hgemm_gptq_analysis.md
  role: reference
- key: src-flashattn-traits
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h#L78-L318
  locator: csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h
  role: implementation
- key: src-flashattn-utils
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/utils/utils.h#L240-L281
  locator: csrc/flash_attn/utils/utils.h
  role: implementation
- key: src-flashattn-setup
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/setup.py#L136-L200
  locator: setup.py
  role: constraint
- key: src-mctlass-mma
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/mma_sm80.h#L50-L132
  locator: include/mctlass/arch/mma_sm80.h
  role: header
- key: src-mctlass-memory
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L38-L60
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: src-permuted-smem
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/permuted_smem.cuh#L32-L182
  locator: include/flashinfer/permuted_smem.cuh
  role: implementation
- key: src-mla
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla.cuh#L36-L70
  locator: include/flashinfer/attention/mla.cuh
  role: implementation
- key: src-mla-128b
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_utils_128b.cuh#L30-L85
  locator: include/flashinfer/attention/mla_utils_128b.cuh
  role: implementation
- key: src-prefill-x1500
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill_kernels_xcore1500.cuh#L38-L50
  locator: include/flashinfer/attention/prefill_kernels_xcore1500.cuh
  role: implementation
- key: src-prefill-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill_utils.cuh#L835-L1595
  locator: include/flashinfer/attention/prefill_utils.cuh
  role: implementation
- key: src-scheduler
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/scheduler.cuh#L1102-L1130
  locator: include/flashinfer/attention/scheduler.cuh
  role: implementation
- key: src-device-query
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/utils/cudaDeviceQuery.h#L38-L56
  locator: utils/cudaDeviceQuery.h
  role: evidence
aliases:
- wave64 memory execution model
- MACA PEU sub-warp topology
- BSM WSM LDS_TRANS data path
- C600 shared memory bank swizzle
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: execution-hierarchy
  kind: doc
  section: 执行层级：AP、PEU、wave 与 16-lane shuffle 子组
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-c600-guide
  - src-c600u-triton
  - src-c500-guide
  - src-flashattn-traits
  - src-flashattn-utils
  locator: mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:24-37
  note: C600-U 物理 32 AP、设备 multiProcessorCount 报 28；每 AP 4 个 PEU，每 PEU 最多 8 个 64 线程 wave，单 AP 上限 4x8x64=2048 线程；shuffle 硬件原生子组为 16 lane。C500 文档给 104 SM、warp 64、每 SM 最大 2048 线程与每 block 1024 线程。flashattn kernel_traits 以 kNWarps * 64 计算线程数，并给出 4/8/16/32/64 宽度 shuffle 归约。
- id: data-paths
  kind: code
  section: 数据路径：GVM、BSM/WSM 与 LDS_TRANS
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-c500-techniques
  - src-permuted-smem
  - src-prefill-x1500
  - src-prefill-utils
  - src-mla-128b
  locator: mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:301-334
  note: C500 提供 ldg_b32/b64/b128_predicator（GVM 到寄存器带谓词加载）与 ldg_*_bsm_predicator（GVM 直达 BSM 共享内存，arrive_gvmcnt=64+n、arrive_bsmcnt=4096+128*n）；McFlashInfer xcore1500 在 prefill kernel 中设置 LDS_TRANS_ENABLE=true 与 LDGBSM_ENABLE=true，compute_sfm_v 以 if constexpr 分派 load_64b_trans 与普通 load，并在 mla_utils_128b 以 static_assert(!LDS_TRANS_ENABLE) 约束 CTA_TILE_Q==32。permuted_smem 的 get_permuted_offset/get_permuted_offset_64b/get_swizzle_offset 给出 k64B/k128B swizzle 偏移与 load_64b_trans 注释。
- id: slot2-issue-sharing
  kind: doc
  section: Slot-2 与 MMA/VALU 发射槽共享
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - src-c500-techniques
  - src-hgemm-analysis
  - src-common-cuh
  locator: mcoplib/docs/hgemm_gptq_analysis.md:434-473
  note: 固定快照可核对的直接事实是 4 wave x 4 slot x 16 slot_tid 的线程布局（SLOT=16、WAVE=64、WAVE_SLOTS=4）与 M 维度预取让 matmul(m_idx) 与 lds_a(m_idx+1) 交替以重叠 MMA 与 LDS；未在固定快照找到直接论述 Slot-2 与 VALU 共享发射槽的源码或文档，该机制按既有架构模型保留并标为待复核。
- id: register-occupancy
  kind: doc
  section: 静态寄存器分配与占用率方程
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-c600-guide
  - src-c600u-triton
  - src-c500-guide
  locator: mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:164-182
  note: 每线程寄存器约等于 NUM_REG x VEC_SIZE + 常量开销，逼近 255/thread 会掉 occupancy；C500/C600 均给 64K 个 32-bit 寄存器/AP 与单线程最大 255（C500 文档写 256/thread）；案例 A 实测 NT=128/reg=4 为 1257 GB/s 而 NT=64/reg=8 为 423 GB/s；per-head RMSNorm 案例从 8B/thread 升至 128B/thread 928.7 GB/s，256B/thread 寄存器溢出回退 536.5 GB/s。
- id: smem-capacity
  kind: code
  section: 共享内存容量：64 KiB 与 128 KiB 档位
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-c600-guide
  - src-c500-guide
  - src-c500-techniques
  - src-mla
  - src-scheduler
  locator: mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:39-50
  note: C600-U shared 128KB/AP 由 4 PEU 共享，4 block 驻留时每 block 仅 16KB，单 warp 独占 128KB 会让 4 个 PEU 的 warp 驻留退化为 (1,0,0,0)；C500 shared 64KB/SM，hgemm_gptq 把每 block 控制在 16KB 以允许 4 block/SM；McFlashInfer 以 smem_limit_per_sm >= 128KB 选 2 stages/CTA_TILE_KV=32/QK_SHARD，>=64KB 选 1 stage，否则报错；scheduler 按 128KB -> cta_tile_q=64、64KB -> 32 或 64 规划。
- id: bank-swizzle
  kind: code
  section: Bank conflict 与 swizzle/padding 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-c500-techniques
  - src-hgemm-analysis
  - src-permuted-smem
  - src-flashattn-traits
  - src-flashattn-utils
  - src-flashattn-setup
  locator: mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:486-525
  note: C500 shared 为 32 bank x 4B，PAD_SLICE_K=40（SLICE_K=32+8）与 even 变体 DOUBLE_PAD_SLICE_K=72 用于错开相邻行起始地址消除冲突；16 slot_tid 读 16 个连续 128-bit 覆盖 128 bank 经 4 轮无冲突；permuted_smem 的 k128B swizzle 为 j ^ (i % rows)，k64B 为 j ^ ((i/2) % 4)，并以 advance_offset_by_column/row 调整；flashattn kernel_traits 用 kSwizzle=2/3、SShift_OPT 与 LDSTRANSBSizzle 区分页布局，注释说明 6-10% bank conflict 差异，setup.py 传入 -metaxgpu-disable-bsm-offset=0 与 -metaxgpu-LdgBSM-store-MD=0。
gaps:
- 固定快照没有直接论述 Slot-2 与 VALU 发射槽共享的源码或文档；本卡仅能引用 4 wave x 4 slot x 16 slot_tid 布局与 MMA/LDS 预取重叠，Slot-2 机制列为待复核架构模型。
- BSM 在 mcoplib 源码/文档中指共享内存并在 builtin 名（ldg_bsm、barrier_bsm）中出现；WSM 是架构术语（workgroup shared memory），固定快照源码未出现 WSM 标识符，本文把 shared 容量与 bank 规则作为两者共用的证据。
- C500 文档写每线程最大 256 寄存器，C600 文档写 255；两者是否因平台或编译器约束不同未证实。
- 本卡没有硬件实测，仅有 mcoplib 优化指南中的历史实测数值（1257/423/928.7/536.5 GB/s 等），未复现、未据此推断其他算子。
---

## 执行层级：AP、PEU、wave 与 16-lane shuffle 子组

MACA 的执行层级与常见 32-lane GPU 模型不同，是理解所有 kernel 调度与占用率的前提：

| 层级 | 关键事实 | 依据 |
| --- | --- | --- |
| AP | 执行 block 的最小硬件单元，block 不能跨 AP；C600-U 物理 32 个 AP 但 `multiProcessorCount` 报 28；C500 文档列 104 SM | `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:30-34`；`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:11-26` |
| PEU | 执行 wave 的最小单元，每 AP 含 4 个 PEU，wave 不能跨 PEU；每 PEU 最多并行 8 个 wave | `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:33-34` |
| wave | **64 线程**；单 AP 上限 = 4 PEU x 8 wave x 64 = 2048 线程；C500 文档同样写 Warp Size=64 | `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:34-35`；`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:23-26` |
| shuffle 子组 | 硬件原生 **16 lane**，跨 16 lane 的步长（off>=16）走慢路径 | `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:35-35`；`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:131-143` |

工程后果（均有源码口径）：

- **block 必须是 64 的整数倍**，否则出现半 warp 空转；C600 指南给出 H=1536、VPT=8、block=192=3 整 wave 最优，而 VPT=16、block=96=1.5 wave 慢 2 倍的案例（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:178-182`）。
- **每线程至少 32B 访存**，C600 指南写小于 32B 无法打满带宽，C500 指南写 32B 最小事务、128B 最优（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:52-57`；`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:52-57`）。
- flashattn 的 `kernel_traits` 以 `kNWarps * 64` 计算 `kNThreads`，shuffle 归约模板支持 4/8/16/32/64 宽度并使用 64 位 mask 的 `__shfl_xor_sync`（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:80-100`；`flashattn/csrc/flash_attn/utils/utils.h:240-281`）。其 `Partialreduce` 还注释说明“用一次额外 `__shfl_xor_sync` 减少等待 arrive 指令的时间”，即 16-lane 子组与 64-lane wave 的协作方式（`flashattn/csrc/flash_attn/utils/utils.h:264-284`）。

## 数据路径：GVM、BSM/WSM 与 LDS_TRANS

### GVM -> 寄存器 vs GVM -> BSM

C500 提供两套谓词化向量加载内置函数（`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:67-121`）：

- `__builtin_mxc_ldg_b32_predicator` / `b64` / `b128`：全局内存（GVM）到寄存器的条件加载，`pred` 为假时按 `ret0_en` 决定写 0 或不写，避免 warp-divergent 分支。
- `__builtin_mxc_ldg_b32_bsm_predicator` / `b64` / `b128`：**GVM 直达 BSM 共享内存**的异步拷贝，配套 `arrive_gvmcnt(num) = __builtin_mxc_arrive(64 + num)`、`arrive_bsmcnt(num) = __builtin_mxc_arrive(4096 + 128 * num)` 与组合形式 `arrive_gvm_bsmcnt(gvm, bsm) = __builtin_mxc_arrive(4096 | (128 * bsm) | 64 | gvm)`（`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:301-334`）。

这条 GVM->BSM 路径减少“ldg -> reg -> sts”两步搬运的寄存器中转与延迟；固定文档把其与通用 `cp.async` 对列为“GVM→BSM 异步拷贝”（`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:954-973`）。术语上，固定快照源码与 builtin 名主要使用 **BSM**（如 `ldg_bsm`/`barrier_bsm` 相关命名、`ldgB to BSM need swizzle`）；**WSM** 作为 workgroup shared memory 架构术语与 BSM 指同一块片上 shared 容量，本文后续统称 shared/BSM，WSM 容量边界见“共享内存容量”一节。

### BSM/WSM 的物理约束

- C500 文档把 L1 标为 32KB“1 VL1 1BSM”，shared memory 64KB/SM 可配置（`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:11-26`）。
- C600-U shared 128KB/AP，由 4 个 PEU 共享；多 block 驻留时平分，4 block 即每 block 16KB（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:39-50`）。
- `gpuBenchmark` 的设备查询把 `MaxSharedMem`（可配置 shared 总量）、`MaxSharedPerBlock`、`MaxRegPerBlock`、`MaxThreadsPerSM` 等分开采集，说明“总量”与“每 block 上限”必须区分（`gpuBenchmark/utils/cudaDeviceQuery.h:39-56`）。

### 异步搬运与双缓冲

C500 的异步管线可用 `cp.async` + mbarrier（`ldgsts_128`、`ldgsts_arrive`）或 `cp.async.commit_group/wait_group`；典型拓扑是 256 线程块中 4 个 loader wave 与 4 个 compute wave 分职，通过每 stage 一对 mbarrier 形成 ring，stage 数由 shared 预算在编译期计算（`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:736-821`）。mcTlass 的 `memory_sm80.h` 在 `__MACA_ARCH__` 下把 `MACA_CP_ASYNC_ACTIVATED` 置 0，并声明 `llvm.mxc.cp.async.global.to.shared` intrinsic（`mcTlass/include/mctlass/arch/memory_sm80.h:38-60`），表明模板库路径与手写 builtin 路径对异步拷贝的支持边界不同。

### LDS_TRANS 与 LDGBSM

`LDS_TRANS` 是 McFlashInfer 在 xcore1500（C600 架构代）上启用的共享内存转置读取路径：

- `prefill_kernels_xcore1500.cuh` 在 kernel 内硬编码 `LDS_TRANS_ENABLE = true` 与 `LDGBSM_ENABLE = true`（`McFlashInfer/include/flashinfer/attention/prefill_kernels_xcore1500.cuh:43-44`）。
- `prefill_utils.cuh` 的 `compute_sfm_v` 用三级 `if constexpr` 区分 `LDS_TRANS_ENABLE && USE_LDGBSM`、`LDS_TRANS_ENABLE && !USE_LDGBSM` 与普通路径；前两条都调用 `v_smem->load_64b_trans(...)`，随后以 `mma_sync_m16n16k16_row_col_f16f16f32` 消费（`McFlashInfer/include/flashinfer/attention/prefill_utils.cuh:1506-1595`）。
- 当 `LDS_TRANS_ENABLE` 与 `CTA_TILE_Q == 32` 同时成立时，`mla_utils_128b.cuh` 以 `static_assert(!LDS_TRANS_ENABLE, "When smem_size=128KB, we not support tile_q = 32")` 直接阻断编译（`McFlashInfer/include/flashinfer/attention/mla_utils_128b.cuh:270-293`）。
- LDGBSM 路径要求全局内存侧先按 swizzle 布局搬运，`prefill_utils.cuh` 注释写明 `if use ldg_bsm, we need to swizzle the gmem data`（`McFlashInfer/include/flashinfer/attention/prefill_utils.cuh:835-854`）。

## Slot-2 与 MMA/VALU 发射槽共享

固定快照能够直接核对的两类事实：

1. **wave/slot 线程组织**：mcoplib 常量定义 `SLOT = 16`、`WAVE = 64`、`WAVE_SLOTS = 4`、`PEUS = 13 * 8 * 4`（`mcoplib/include/common.cuh:46-54`）。hgemm_gptq 分析给出 256 线程块内 `wave_idx = tid/64`（0..3）、`slot_idx = wave_tid/16`（0..3）、`slot_tid = wave_tid%16`（0..15），即 4 wave × 4 slot × 16 slot_tid（`mcoplib/docs/hgemm_gptq_analysis.md:253-262`；`mcoplib/docs/hgemm_gptq_analysis.md:430-442`）。
2. **MMA 与 LDS 的指令级重叠**：Technique 19 在 M 维度内循环中交替执行 `loading_manager.lds_a(m_idx + 1)` 与 `loading_manager.matmul(m_idx)`，注释明确目的是“当前 M 块做 MMA 与下一 M 块从共享内存读 A 的指令级并行”（`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:892-917`）。

**Slot-2 与 VALU 共享发射槽**：固定快照中没有直接讨论“Slot 2”或“MMA 与 VALU 共享同一发射槽”的源码/文档。可支持的邻近事实是：C500 每个 PEU 内 4 个 VPG、每 VPG 8 个 MPE 与 4 个 CPE，MMA/向量指令按 slot 组织并与 LDS 预取交错；但“Slot-2 与 VALU 共享发射槽”的具体编号与仲裁模型在本快照中无出处，本卡将其保留为既有架构模型并标注为待复核（见 `gaps`），不据此断言某个 C500/C600 指令组合一定产生共享槽冲突。引用此模型做性能推断前应回查 SDK 指令表或 profiler 指令计数。

## 静态寄存器分配与占用率方程

固定快照给出的寄存器/占用率约束：

- C500：64K 个 32-bit 寄存器/SM，最大 256 regs/thread；最大 2048 threads/SM（64 warps），最大 1024 threads/block（`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:11-26`）。
- C600-U：64K 个 32-bit 寄存器/AP，单线程最大 255；bf16 Tensor Core 约 270 TFLOP/s，fp32/TF32 dot 约 34 TFLOP/s（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:39-48`；`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:57-69`）。

按源码常数可写出**静态上限模型**（这是对上述常数的算术组合，不是快照中另有一行公式）：

```text
threads_per_AP <= min(
    2048,                                  # 4 PEU x 8 wave x 64
    floor(65536 / regs_per_thread),        # 64K 32-bit regs / AP
)
warps_per_AP <= min(32, floor(threads_per_AP / 64), 4 * 8)
blocks_per_AP <= floor(128 KiB / smem_per_block)   # C600-U；C500 用 64 KiB
```

工程经验（来自 mcoplib 文档中的实测，不是本卡实测）：

- 寄存器预算近似 `寄存器/线程 ≈ NUM_REG x VEC_SIZE + 常量开销`，逼近上限即掉 occupancy（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:164-176`）。
- 案例 A 中 `NT=128, reg=4` 为 1257 GB/s，而 `NT=64, reg=8`（64 寄存器/线程且单 wave 无法掩盖延迟）掉到 423 GB/s（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:176-176`）。
- per-head RMSNorm 案例把每线程字节数从 8B 升至 128B 时带宽从 284.6 升到 928.7 GB/s，推到 256B/thread 因寄存器溢出回退到 536.5 GB/s（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:615-634`）。
- 使用 `__launch_bounds__(NT, MIN_BLOCKS)` 提高驻留，并用小 block 多驻留掩盖 barrier 气泡（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:164-174`）。
- `mcoplib/include/common.cuh` 的 `MAX_BLOCKS_M = 4` 与 hgemm_gptq 的 16KB/block 预算相呼应：每个 AP 放 4 个 block 即 4x16KB=64KB，正好吃满 C500 shared（`mcoplib/include/common.cuh:46-54`；`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:921-935`）。

## 共享内存容量：64 KiB 与 128 KiB 档位

| 档位 | 容量与归属 | 代码中的体现 |
| --- | --- | --- |
| C500 | 64KB/SM，可配置；hgemm_gptq 每 block 精确控制 16KB（0x4000）以允许 4 block/SM | `mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:11-26`；`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:921-935` |
| C600-U | 128KB/AP，由 4 PEU 共享；4 block 平分→每 block 16KB；单 warp 独占 128KB 时 4 PEU 驻留退化为 (1,0,0,0) | `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:39-50` |
| 通用 | 128KB 档选 `NUM_STAGES=2, CTA_TILE_KV=32, QK_SHARD=true`；64KB 档选 `NUM_STAGES=1, CTA_TILE_KV=32, QK_SHARD=true`；其他容量报 `Unsupported shared memory size` | `McFlashInfer/include/flashinfer/attention/mla.cuh:50-66` |
| 调度 | smem_size==128KB → `cta_tile_q=64`；smem_size==64KB → batch<16 且 avg_packed_qo_len<=128 时 32，否则 64；其余报错 | `McFlashInfer/include/flashinfer/attention/scheduler.cuh:1108-1124` |
| flashattn | `Num_Stages = (kHeadDim == 128 || kBlockKSmem == 32) ? 2 : 1`，注释写明仅 C600 hdim128 且 K32 支持 2-stage | `flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:91-100` |

`smem_size >= 64<<10` 还会触发 `mcFuncSetAttribute(..., MaxDynamicSharedMemorySize)`（见稠密 GEMM 卡中 `mcTlass/include/mctlass/gemm/device/gemm.h:473-500` 的调用序列）；这说明“每 block 可用 64KB”不是默认属性，超过静态上限的 shared 需要显式设置属性，且仍受上表 AP 总容量约束。`mctlass` 的 MMA 架构头也反映同一容量/特性边界：`__MACA_ARCH__` 走 `__clang_maca_mma_functions.h`，而 bf16 16x8x8 桩被 `#if 0` 关闭并落到 `MCTLASS_NOT_IMPLEMENTED`（`mcTlass/include/mctlass/arch/mma_sm80.h:50-132`）。

## Bank conflict 与 swizzle/padding 机制

### C500 的 padding 方案

C500 shared 为 **32 个 bank，每 bank 4B**；同一 wave 内多个线程访问同一 bank 的不同地址即 bank conflict（`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:486-495`）。

- `SLICE_K = 32`，`PAD_SLICE_K = 40 = 32 + 8`；A 矩阵按 `[BLOCKS_M × SLICE_M][PAD_SLICE_K]` 存放，相邻行起始地址不再对齐 32 的倍数（`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:497-515`）。
- even 变体一次搬 `DOUBLE_SLICE_K = 64`，对应 `DOUBLE_PAD_SLICE_K = 64 + 8 = 72`（`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:518-525`）。
- 验证口径：每个 slot_tid 读连续 128-bit（8 个 half，跨 8 bank），16 个 slot_tid 读 16 个连续 128-bit 覆盖 128 bank，在 32 bank 上分 4 轮无冲突（`mcoplib/docs/hgemm_gptq_analysis.md:469-473`）。

### McFlashInfer 的 XOR swizzle

`permuted_smem.cuh` 定义 `SwizzleMode::k64B` 与 `k128B`，以 `b128_t = uint4` 为线程级访问粒度（`McFlashInfer/include/flashinfer/permuted_smem.cuh:32-52`）。偏移函数：

- `k128B` 默认 `rows=8`：`offset = i * stride + (j ^ (i % rows))`；`rows=4` 时用于 `lds_trans_4x16_b64`，乘 2；`k64B` 为 `i * stride + (j ^ ((i / 2) % 4))`（`McFlashInfer/include/flashinfer/permuted_smem.cuh:66-86`）。
- 64-bit 版本 `get_permuted_offset_64b` 在 `k128B`、`rows=4/8/16` 分别按 `*4`、`*2`、不乘处理，注释标注 `lds for lds_trans_4x16_b64` 与 `used for ldg_b128`（`McFlashInfer/include/flashinfer/permuted_smem.cuh:88-107`）。
- `get_swizzle_offset<enable_lds_trans>` 在启用转置时用 `i * 8 + (j ^ (i % 4)) * 2`，否则 `i * 8 + (j ^ i)`；`get_swizzle_offset_64b` 同理（`McFlashInfer/include/flashinfer/permuted_smem.cuh:115-138`）。
- `advance_offset_by_column` / `advance_offset_by_row` 以 XOR 与步长组合推进偏移，避免每个 MMA 迭代重新计算完整 swizzle（`McFlashInfer/include/flashinfer/permuted_smem.cuh:140-174`）。

### flashattn 的 swizzle 与编译开关

- `kernel_traits` 用 `kSwizzle = kBlockKSmem == 32 ? 2 : 3`、`MBase=3`、`SShift=3`、`SShift_OPT = (kBlockKSmem==32 ? 3 : 4)`、`LDSTRANSBSizzle = (kBlockKSmem==32 ? 1 : 2)` 描述不同页宽下的布局（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:91-98`）。
- `SmemLayoutAtomP` 使用 `Swizzle<3, 2, 4>`（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:141-147`）；`utils.h` 注释 `solving the bank conflict of swizzle<2,3,3>, match with offset_swz233`，并用 `swap_swz233` 在 lane>=32 时交换 fragment（`flashattn/csrc/flash_attn/utils/utils.h:2787-2793`）。
- `kernel_traits` 注释解释 `kBlockKSmem` 对 `d=128` 比 `kBlockKGmem` 快 6-10% 的原因：smem 分成两页，16 线程/行写 smem 时 thread 0-7 与 8-15 落到相同 bank（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:308-318`）。
- 编译开关 `-metaxgpu-disable-bsm-offset=0`（注释 `try to merge ldg/lds`）与 `-metaxgpu-LdgBSM-store-MD=0` 被传给 nvcc 前端，属于 BSM 偏移与 LDG/LDS 合并的代码生成控制（`flashattn/setup.py:183-197`）。
- 隐藏转置场景必须走 shared 转置：`reshape_and_cache` 的 value 由 d 连续写为 slot 连续，SMEM 转置版本达 647 GB/s，而无转置的 store_kv 可达 940 GB/s；文档把“SMEM 往返 + barrier”列为转置结构的物理代价（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:786-821`；`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:858-870`）。

## 平台差异与证据边界

- **C500 与 C600-U 的容量/结构差异**：C500 为 104 SM、64KB shared/SM、1.55 TB/s HBM、256 regs/thread 上限（`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:11-26`）；C600-U 为 64 AP x 4 PEU x 8 wave/PEU、128KB shared/AP、255 regs/thread、物理 32 AP 报告 28（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:24-48`；`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:57-69`）。
- **同一套源码用容量门卫而非平台名适配**：McFlashInfer 以 `smem_limit_per_sm >= 128*1024` / `>= 64*1024` 切换 stages 与 tile，以 `gpuBenchmark` 式设备查询属性作为输入，而不是硬编码某个型号名（`McFlashInfer/include/flashinfer/attention/mla.cuh:50-66`；`gpuBenchmark/utils/cudaDeviceQuery.h:39-56`）。
- **架构头差异**：mcTlass 的 `mma_sm80.h` 在 `__MACA_ARCH__` 下包含 `__clang_maca_mma_functions.h`，但 bf16 16x8x8 特化仍是 `#if 0` + `MCTLASS_NOT_IMPLEMENTED`；`memory_sm80.h` 把 `MACA_CP_ASYNC_ACTIVATED` 置 0（`mcTlass/include/mctlass/arch/mma_sm80.h:50-132`；`mcTlass/include/mctlass/arch/memory_sm80.h:38-60`）。消费方需要以实际架构头支持为准，不能假设模板库默认路径即最优路径。
- **Slot-2 与 VALU 共享**：如前所述，固定快照没有直接出处；任何“某算子已用 Slot-2 填满 VALU”的结论都需要 SDK 指令文档或 profiler 指令计数支撑，本卡不提供该证明。
- **未复现实测**：本卡引用的 1257/423、928.7/536.5、647/940 GB/s 等数值均来自 mcoplib 指南中记录的历史实验，本卡未上机复现，也不把它们外推到其他 shape 或平台。
- 关联阅读：`../operators/flash-attention.md`、`../optimizations/mcoplib-custom-p2p-collectives-and-af-disagg-kernels.md`、`../optimizations/mcoplib-hgemm-gptq-awq-slot2-and-noatomic.md`。
