---
type: Optimization
title: 'mcTlass MACA MMA atoms、Split-K 与 Grouped GEMM（无 Stream-K）'
description: 'mcTlass@3d125cdd 固定源码深挖：arch/mma_sm80.h 在 MACA 下的编译门控（__clang_maca_mma_functions.h、MCTLASS_ARCH_MMA_SM80_ENABLED）与 active builtin 清单（16×16×16 f16/bf16/i8、16×16×32 i8、16×16×8 tf32、16×16×4 f32/f64；16×8×16 bf16 是 #if 0 MCTLASS_NOT_IMPLEMENTED，16×8×16 half 的 FragmentA=8 但只传 to_macahalf4()）；WarpSize=64 与 universal/grouped 的 64*WarpCount 对比 splitk_parallel 的 32*WarpCount、/32、%32 不一致；MmaTensorOp 的 MACA M-first serpentine 与 A 半拆/B 全量 transform；split-K 三条路径（device::GemmSplitKParallel 双 kernel + ReduceSplitK fp32 workspace；GemmUniversal kGemmSplitKParallel 单 kernel 写 ElementC slice；GemmUniversal kGemm 串行 Semaphore，而 MACA 布局特化把 fetch/wait/release 注释掉却保留 set_k_partition）；grouped persistent visitor（kDeviceOnly 32 线程 warp 内前缀和/ballot+popc、kHostPrecompute 预取 workspace、threadblock_count 与 sufficient/maximum_active_blocks）；threadblock swizzle 公式与 104 AP 尾波方程；明确本仓无 Stream-K（无 gemm_universal_streamk.h、无 streamk 文本）、无 include/cute、arch.h 无 Sm90；status draft，无上机实测。'
tags:
- task.optimization
- task.design
- task.validation
- topic.operators
- topic.architecture
- topic.parallelism
- topic.memory
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mt-arch-mma
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/mma.h#L34-L105
  locator: include/mctlass/arch/mma.h
  role: header
- key: mt-mma-sm80
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/mma_sm80.h#L53-L2805
  locator: include/mctlass/arch/mma_sm80.h
  role: header
- key: mt-mma-sm75
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/mma_sm75.h#L58-L210
  locator: include/mctlass/arch/mma_sm75.h
  role: header
- key: mt-mma-sparse
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/mma_sparse_sm80.h#L51-L140
  locator: include/mctlass/arch/mma_sparse_sm80.h
  role: header
- key: mt-arch
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/arch.h#L42-L100
  locator: include/mctlass/arch/arch.h
  role: header
- key: mt-warp-size
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/warp/mma.h#L48-L52
  locator: include/mctlass/gemm/warp/mma.h
  role: header
- key: mt-warp-mma
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/warp/mma_tensor_op.h#L220-L739
  locator: include/mctlass/gemm/warp/mma_tensor_op.h
  role: implementation
- key: mt-config
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/default_gemm_configuration.h#L73-L550
  locator: include/mctlass/gemm/device/default_gemm_configuration.h
  role: header
- key: mt-default-gemm
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/kernel/default_gemm.h#L188-L644
  locator: include/mctlass/gemm/kernel/default_gemm.h
  role: implementation
- key: mt-default-mma
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/default_mma.h#L528-L727
  locator: include/mctlass/gemm/threadblock/default_mma.h
  role: implementation
- key: mt-mma-core
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/default_mma_core_sm80.h#L1350-L4200
  locator: include/mctlass/gemm/threadblock/default_mma_core_sm80.h
  role: implementation
- key: mt-multistage
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L80-L675
  locator: include/mctlass/gemm/threadblock/mma_multistage.h
  role: implementation
- key: mt-splitk-kernel
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/kernel/gemm_splitk_parallel.h#L55-L247
  locator: include/mctlass/gemm/kernel/gemm_splitk_parallel.h
  role: implementation
- key: mt-splitk-device
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm_splitk_parallel.h#L88-L390
  locator: include/mctlass/gemm/device/gemm_splitk_parallel.h
  role: implementation
- key: mt-reduce
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/reduction/kernel/reduce_split_k.h#L135-L240
  locator: include/mctlass/reduction/kernel/reduce_split_k.h
  role: implementation
- key: mt-universal
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/kernel/gemm_universal.h#L66-L1378
  locator: include/mctlass/gemm/kernel/gemm_universal.h
  role: implementation
- key: mt-universal-base
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm_universal_base.h#L103-L380
  locator: include/mctlass/gemm/device/gemm_universal_base.h
  role: implementation
- key: mt-semaphore
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/semaphore.h#L54-L124
  locator: include/mctlass/semaphore.h
  role: implementation
- key: mt-grouped-kernel
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/kernel/gemm_grouped.h#L65-L488
  locator: include/mctlass/gemm/kernel/gemm_grouped.h
  role: implementation
- key: mt-visitor
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/kernel/grouped_problem_visitor.h#L51-L475
  locator: include/mctlass/gemm/kernel/grouped_problem_visitor.h
  role: implementation
- key: mt-base-grouped
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/base_grouped.h#L145-L440
  locator: include/mctlass/gemm/device/base_grouped.h
  role: implementation
- key: mt-default-grouped
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/kernel/default_gemm_grouped.h#L107-L190
  locator: include/mctlass/gemm/kernel/default_gemm_grouped.h
  role: implementation
- key: mt-swizzle
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/threadblock_swizzle.h#L111-L400
  locator: include/mctlass/gemm/threadblock/threadblock_swizzle.h
  role: header
aliases:
- mcTlass MACA MMA atom 16x16x16
- mcTlass 16x8x16 bf16 未实现
- mcTlass WarpSize 64
- GemmSplitKParallel 32 线程假设
- mcTlass GemmUniversal MACA 布局 semaphore 注释
- GemmGrouped threadblock_count
- GroupScheduleMode kHostPrecompute
- GemmBatchedIdentityThreadblockSwizzle
- mcTlass 无 Stream-K
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: mma-atoms-and-gates
  kind: code
  section: MMA atom 与 MACA 编译门控
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mt-arch-mma
  - mt-mma-sm80
  - mt-mma-sm75
  - mt-mma-sparse
  - mt-arch
- id: warp-mma-and-warp-size
  kind: code
  section: Warp 级 MmaTensorOp、64-lane wave 与 16×8×16 不一致
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mt-warp-mma
  - mt-warp-size
  - mt-mma-sm80
  - mt-config
  - mt-default-mma
- id: splitk-paths
  kind: code
  section: Split-K：并行两 kernel 与串行 Semaphore 两条路径
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mt-splitk-kernel
  - mt-splitk-device
  - mt-reduce
  - mt-universal
  - mt-universal-base
  - mt-semaphore
- id: grouped-gemm-and-visitor
  kind: code
  section: Grouped GEMM：persistent visitor、4 CTA 与 host/device 调度
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mt-grouped-kernel
  - mt-visitor
  - mt-base-grouped
  - mt-default-grouped
  - mt-swizzle
- id: streamk-and-missing-pieces
  kind: code
  section: Stream-K 与缺失仓件（无 cute/无 Stream-K）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mt-arch-mma
  - mt-mma-sparse
  - mt-swizzle
  - mt-multistage
  - mt-grouped-kernel
---

## 核心结论

1. **mcTlass@3d125cdd 的 MACA MMA 完全落在 `mctlass::arch::Mma` 的静态模板与 `__builtin_mxc_mma_*` 上，且依赖仓库外头文件 `__clang_maca_mma_functions.h`**：`arch/mma_sm80.h` 顶部在 `__MACA_ARCH__` 下定义 `MCTLASS_ARCH_MMA_SM80_ENABLED` 并 `#include "__clang_maca_mma_functions.h"`（该头不在仓库内，由编译器/SDK 提供）；`arch/mma.h` 只聚合 `sm50..sm80` 与 sparse 头，无 SM90 路径（`mcTlass/include/mctlass/arch/mma_sm80.h:53-59`、`mcTlass/include/mctlass/arch/mma.h:34-105`、`mcTlass/include/mctlass/arch/arch.h:42-100`）。
2. **真正可用的 MACA 硬件 atom 是 64-lane 布局的 `16×16×16` f16/bf16/i8、`16×16×32` i8、`16×16×8` tf32、`16×16×4` f32/f64 等；逻辑 shape `16×8×16` 的 bf16 特化是显式 `#if 0 //mctlass not support this data-type and shape now` → `MCTLASS_NOT_IMPLEMENTED()`**。而 `16×8×16` 的 half 特化 `FragmentA=Array<half_t,8>` 却只把 `a.to_macahalf4()`（16 字节存储重解释，前 4 个 half）传给 `__builtin_mxc_mma_16x16x16f16`——这是源码可见的 fragment 宽度不一致，需要上机/编译验证；`16×16×16` 尾部特化则使用 `Array<half_t,4>`/`Array<float,4>` 与相同的 4 元素 builtin（`mcTlass/include/mctlass/arch/mma_sm80.h:352-460`、`:489-555`、`:2566-2795`）。
3. **warp 宽度统一为 64，但 splitk_parallel 仍按 32 写死**：`WarpSize<arch::OpClassTensorOp>::value = 64`（32 被注释）；`GemmUniversal`/`GemmGrouped` 使用 `kThreadCount = 64 * WarpCount::kCount`、`warp_idx = threadIdx.x / 64`、`lane_idx = threadIdx.x % 64`；而 `GemmSplitKParallel` 用 `kThreadCount = 32 * WarpCount::kCount`、`warp_idx = threadIdx.x / 32`、`lane_idx = threadIdx.x % 32`，且 `MmaTensorOp::kThreadCount = 32`（`mcTlass/include/mctlass/gemm/warp/mma.h:48-52`、`mcTlass/include/mctlass/gemm/warp/mma_tensor_op.h:220`、`mcTlass/include/mctlass/gemm/kernel/gemm_universal.h:98`、`:555-557`、`mcTlass/include/mctlass/gemm/kernel/gemm_grouped.h:116`、`:405-407`、`mcTlass/include/mctlass/gemm/kernel/gemm_splitk_parallel.h:64`、`:190-191`）。
4. **Split-K 在 mcTlass 里有三条互不等价的路径**：① `device::GemmSplitKParallel` 发射 GEMM kernel + `ReduceSplitK` 归约 kernel，workspace 为 `sizeof(ElementAccumulator)*m*n*grid.k()`，`ReduceSplitK` 每线程读 4 个 partition fragment（`kPartitionsPerStage=4`）累加并可选融合 source C 后写 D；② `device::GemmUniversal` 的 `GemmUniversalMode::kGemmSplitKParallel` 只发一个 GEMM kernel，每个 k 分区写 `ptr_D + k*batch_stride_D`（workspace 按 `sizeof(ElementC)*batch_stride_D*grid.k()` 分配），归约需调用方另做；③ `GemmUniversalMode::kGemm` + `grid.k()>1` 的串行 split-K 用 `Semaphore` 按 `lock=k+1` 串行化各 k 分区（workspace `sizeof(int)*grid.m()*grid.n()` 并 `mcMemsetAsync` 清零）。**注意 ②/③ 中 `batch_count` 充当 K 切分数**，`get_grid_shape_` 用 `kAlignK=max(128/sizeof_bits<A>,128/sizeof_bits<B>)` 把 `gemm_k_size` 向上对齐（`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:176-186`、`:260-388`、`mcTlass/include/mctlass/reduction/kernel/reduce_split_k.h:135-240`、`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:103-125`、`:155-190`、`mcTlass/include/mctlass/gemm/kernel/gemm_universal.h:608-691`、`mcTlass/include/mctlass/semaphore.h:54-124`）。
5. **MACA 布局的 `GemmUniversal` 特化把 Semaphore 的 fetch/wait/release 全部注释掉，却仍保留 `output_op.set_k_partition(...)`**：第二个偏特化（enable_if 匹配 `MacaRowMajorTensorOpMultiplicandConflictFreeCrosswise`、`MultipleLdgCrosswise`、`Congruous4x4Perm` 等布局）内 `Semaphore semaphore(...)`、`semaphore.fetch()`、`semaphore.wait()`、`semaphore.release()` 均为注释，而 `set_k_partition(k, grid.k())` 仍是活动代码；这意味着使用该特化的 `kGemm && grid.k()>1` 串行 split-K 没有跨 CTA 同步，可能读到未完成的 D/未清零的 workspace（`mcTlass/include/mctlass/gemm/kernel/gemm_universal.h:703-750`、`:1140-1378`、尤其 `:1284-1293`、`:1335-1367`）。通用特化（`:66-698`）的 semaphore 是完整的。
6. **Grouped GEMM 是 persistent visitor 驱动，但 `threadblock_count` 不会自动由 `sufficient()` 推导**：`GemmGrouped` 的 `operator()` 用 `while(problem_visitor.next_tile())` 遍历 tile、末尾 `problem_visitor.advance(gridDim.x)`；`GroupScheduleMode` 默认 `kDeviceOnly`，该 visitor 用 `kThreadsPerWarp=32` 做 warp 内 `__shfl_up_sync` 前缀和 + `__ballot_sync`/`popc` 找 problem；`kHostPrecompute` 版本要求 `PrefetchTileCount>0` 并把 `ProblemInfo` 预取到 shared memory，host workspace 为 `sizeof(ProblemInfo)*entries_per_block*block_count`。`BaseGrouped::sufficient()` 会算 `available_sm_count*max_active_blocks` 并取 `min(total_tiles, occupancy_based_block_count)`，但 `initialize()` 不调用它；`run()` 直接用 `dim3(params_.threadblock_count,1,1)`（`mcTlass/include/mctlass/gemm/kernel/gemm_grouped.h:344-477`、`mcTlass/include/mctlass/gemm/kernel/grouped_problem_visitor.h:199-345`、`:353-475`、`mcTlass/include/mctlass/gemm/device/base_grouped.h:288-395`、`:415-440`、`mcTlass/include/mctlass/gemm/kernel/default_gemm_grouped.h:107-190`）。

## MMA atom 与 MACA 编译门控

### 门控链

```
arch/mma_sm80.h:
  #if 1
  #define MCTLASS_ARCH_MMA_SM80_SUPPORTED 1
  #if defined(__MACA_ARCH__)
  #define MCTLASS_ARCH_MMA_SM80_ENABLED
  #include "__clang_maca_mma_functions.h"      // 不在仓库内
  #endif
  #endif
```

后续每个 `Mma<...>` 特化的 `operator()` 都在 `#if defined(MCTLASS_ARCH_MMA_SM80_ENABLED)` 分支内调用 `__builtin_mxc_mma_*`，`#else` 分支只有 `MCTLASS_NOT_IMPLEMENTED()`（`mcTlass/include/mctlass/arch/mma_sm80.h:53-59`、`:397-413`、`:539-555`）。`mctlass::mctlass.h` 中 `MCTLASS_NOT_IMPLEMENTED()` 会 `assert(0)` 并打印 `__PRETTY_FUNCTION__`（由 head 定义；具体行未在本卡展开，见 `mcTlass/include/mctlass/mctlass.h`）。

`arch/mma_sm75.h` 在 MACA 下还会顺带定义 `MCTLASS_ARCH_MMA_SM80_ENABLED`（`#if (!defined(MCTLASS_ARCH_MMA_SM80_ENABLED))`），其 `Mma<16,8,8,half,half,float>` 走 `__builtin_mxc_mma_16x16x16f16({a0,a1,0,0}, {b0,b1,0,0}, C)`，而 `Mma<16,8,8,half,half,half>` 仍使用 PTX 内联汇编 `mma.sync.aligned.m16n8k8...`（`mcTlass/include/mctlass/arch/mma_sm75.h:58-70`、`:122-129`、`:183-210`）；在 MACA 编译目标下该 asm 是否被接受未验证。

`arch/mma_sparse_sm80.h` 第 51 行 `#if 0 //mctlass not support sparse mma` 直接禁用 `MCTLASS_ARCH_SPARSE_MMA_SM80_ENABLED`；所有 `SparseMma` 特化的 `#else` 都 `assert(0)`，因此 mcTlass@3d125cdd **不支持 2:4 稀疏 MMA**（`mcTlass/include/mctlass/arch/mma_sparse_sm80.h:51-140`）。

### 可用的 `arch::Mma` 特化（按硬件 builtin 归类）

| 逻辑 `Mma<Shape, 32, ...>` | 实际 builtin | 状态/备注（行号均在 `mcTlass/include/mctlass/arch/mma_sm80.h`） |
|---|---|---|
| `<16,8,4, tf32, ...>` | `__builtin_mxc_mma_16x16x8tf32({A0,0},{B0,0},C)` | active（`:142-208`，builtin `:196`） |
| `<16,8,8, tf32, ...>` | `__builtin_mxc_mma_16x16x8tf32({fA0,fA1},{fB0,fB1},C)` | active（`:221-276`，`:264`） |
| `<16,8,8, float, ...>` | 两次 `__builtin_mxc_mma_16x16x4f32` | active（`:283-339`，`:324-326`） |
| `<16,8,16, half, half, half>` | `__builtin_mxc_mma_16x16x16f16` | active 但 `FragmentA=Array<half_t,8>` 只传 `to_macahalf4()`（`:352-413`，`:397-406`）；PTX asm 被注释 |
| `<16,8,16, bf16, bf16, float>` | 无 | `#if 0 //mctlass not support this data-type and shape now` → `MCTLASS_NOT_IMPLEMENTED()`（`:423-479`） |
| `<16,8,16, half, half, float>` | `__builtin_mxc_mma_16x16x16f16` | active（`:489-555`，`:539-543`）；PTX asm 被注释 |
| `<16,16,4, float>` / `<16,16,8, float>` | `__builtin_mxc_mma_16x16x4f32` | active；8 版本调用两次（`:569-722`，`:610`、`:667-669`） |
| `<16,16,8, tf32>` | `__builtin_mxc_mma_16x16x8tf32` | active（`:682-722`，`:722`） |
| `<8,8,4, double>` | `__builtin_mxc_mma_16x16x4f64` | active（`:741-783`，`:783`） |
| `<16,8,16, int8, OpMultiplyAdd>`（及其 saturate/u8 组合） | `__builtin_mxc_mma_16x16x16i8` | 仅 `#if defined(MCTLASS_ARCH_MMA_SM80_ENABLED)` 的 saturate s8 等部分 active；`OpMultiplyAdd` 与若干 u8/s8 组合 `MCTLASS_NOT_IMPLEMENTED()`（`:1047-1100` 等）；以源码 `#if` 为准 |
| `<16,8,32, int8, OpMultiplyAdd>` | 两次 `__builtin_mxc_mma_16x16x16i8` | active（`:1533-1589`，`:1583`、`:1589`） |
| 尾部 MACA-native：`<16,16,16, int8, OpMultiplyAddSaturate>` | `16x16x16i8` | active（`:2440-2495`，`:2484`） |
| 尾部：`<16,16,32, int8>` | 两次 `16x16x16i8` | active（`:2502-2558`，`:2546-2547`） |
| 尾部：`<16,16,16, half, half, half>` / `half, half, float` | `16x16x16f16` | active（`:2566-2616`、`:2624-2678`；FragmentA=4 half） |
| 尾部：`<16,16,16, bf16, bf16, bf16>` / `bf16, bf16, float` | `16x16x16bf16` | active（`:2688-2735`、`:2757-2795`） |

要点：**尾部 `16×16×16` 的 half/bf16 atom 才是与 64-lane wave 匹配的 4 元素 Fragment 布局**；`16×8×16` 的 half 特化保留了 8 元素 FragmentA（更像 32-lane 时代的残留），而 bf16 `16×8×16` 根本不可用。`arch::Mma` 的 `ArchTag`/`Operator` 标签与 `Mma`/`SparseMma` 主模板在 `mcTlass/include/mctlass/arch/mma.h:34-105`。

## Warp 级 MmaTensorOp、64-lane wave 与 16×8×16 不一致

### 遍历与转换的 MACA 分支

- `MmaTensorOp::operator()`：`#if 0`（N 外层、M 蛇形，注释 `maximizing reuse of Rb`）与 `#elif defined(__MACA_ARCH__)`（M 外层、N 蛇形，注释 `maximizing reuse of Ra`）二选一；MACA 分支 `for m in MmaIterations::kRow` 再 `for n in kColumn`，`n_serpentine = (m % 2) ? (kColumn-1-n) : n`，按 `AccumulatorsInRowMajor` 选择 `ptr_D[n_serpentine + m*kColumn]` 或 `ptr_D[m + n_serpentine*kRow]`（`mcTlass/include/mctlass/gemm/warp/mma_tensor_op.h:301-372`）。`#else` 为 `assert(0)`。
- `MmaTensorOp::transform()`：`#if 0` 分支 `convert_A` 转换整块 FragmentA、`convert_B` 只转 `FragmentB/2` 两半（`maximizing reuse of Rb` 配套）；MACA 分支 `#elif defined(__MACA_ARCH__)` 反过来：`ConvertAndPack<ArchElementA, ElementA, FragmentA::kElements/2>` 分两半转换 A，`NumericArrayConverter<ArchElementB, ElementB, FragmentB::kElements>` 整块转换 B（`mcTlass/include/mctlass/gemm/warp/mma_tensor_op.h:697-739`）。这是 MACA 与 NVIDIA 路径在 fragment 布局上的实质差异。
- `MmaTensorOp::kThreadCount = 32` 是 warp 级 tile iterator 的模板参数；而硬件 wave 宽度为 64（`WarpSize=64`），`GemmUniversal`/`GemmGrouped` 以 `64*WarpCount` 发线程并以 `/64`、`%64` 切分；`MmaTensorOp` 内部 32-线程的 iterator 如何与 64-lane wave 的 builtin 对齐（是否通过两次 32-lane 子迭代或重复 lane）需要看 `mma_tensor_op_tile_iterator.h` 的具体特化与生成代码，本卡不假定其正确性（`mcTlass/include/mctlass/gemm/warp/mma_tensor_op.h:220`、`mcTlass/include/mctlass/gemm/warp/mma.h:48-52`、`mcTlass/include/mctlass/gemm/kernel/gemm_universal.h:98`、`:555-557`）。

### 默认 GEMM 配置与 16×8×16 的冲突面

`DefaultGemmConfiguration`（`mcTlass/include/mctlass/gemm/device/default_gemm_configuration.h`）：

- SIMT half/bf16（`:73-95`）：Threadblock `128×128×8`、Warp `32×64×8`、Instruction `1×1×1`、2 stages；
- TensorOp Sm80 通用 half/bf16（`:461-486`）：Threadblock `128×256×64`、Warp `64×64×64`、Instruction **`16×8×16`**、`kStages=3`，Epilogue `LinearCombination<ElementC, 128/sizeof_bits<ElementC>::value, ElementAccumulator, ElementAccumulator>`（half/bf16 C 时 `kCount=8`）；
- TensorOp Sm80 int8（`:535-550` 起）：Threadblock `128×256×64`、Warp `64×64×64`、Instruction `16×8×32`、3 stages。

`DefaultGemm` 的 Sm80 TensorOp 特化（`mcTlass/include/mctlass/gemm/kernel/default_gemm.h:188-223`、`:368-398`）直接把 `InstructionShape` 传给 `DefaultMma`；`DefaultMma` 通用 TensorOp 特化据 `InstructionShape == 16×16×16` 决定 `MacaTag`（`mcTlass/include/mctlass/gemm/threadblock/default_mma.h:607-660`），并调用 `DefaultMmaCore<..., InstructionShape, ...>`。`default_mma_core_sm80.h` 中带 `Maca*` 前缀的布局（`MacaRowMajorTensorOpMultiplicandConflictFreeCrosswise`、`MacaColumnMajor...`、`CpAsyncCrosswise`、`MultipleLdgCrosswise`、`Congruous4x4Perm`）出现在 `GemmShape<16,16,8>`（`:1350-1430`）、`16×16×32/sizeof(ElementA)`（half/bf16 即 `16×16×16`，`:3073-3140`、`:3345-3420`、`:3744-3810`、`:4130-4200`）等特化；**`16×8×16` 没有对应的 Maca* 布局特化**（仓库中 `DefaultMmaCore` 未列出 `GemmShape<16,8,16>` 匹配）。因此若 Sm80 默认配置（Instruction `16×8×16`）被用于 half/bf16，要么落入通用 `DefaultMmaCore`（使用非 Maca 前缀的 `ColumnMajorTensorOpMultiplicandCongruous`/`RowMajor...Congruous` 布局，`:1246-1360`），要么需要覆盖 `InstructionShape=16×16×16` 才能走 MACA 专用布局与 builtin；且 bf16 的 `Mma<16,8,16>` 本身是 `NOT_IMPLEMENTED`。这解释了 McFlashInfer `group_gemm.cuh` 选 `GemmShape<16,8,16>` 在 bf16 上会撞 `NOT_IMPLEMENTED`（见 [mcflashinfer-gemm-bmm-fp8-and-lora-kernels.md](../operators/mcflashinfer-gemm-bmm-fp8-and-lora-kernels.md)）。

### 多级流水（MmaMultistage）里的 MACA 同步

`MmaMultistage` 有 8 个以上偏特化（`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h` 共 6121 行），每个内部都把模板参数 `MacaSpecialTag_` 忽略掉并硬编码 `static constexpr bool MacaSpecialTag = false;`（`:116`、`:768`、`:1450` 等；注释行 `// static constexpr bool MacaSpecialTag = MacaSpecialTag_;`）。因此 `if constexpr (!MacaSpecialTag) __syncthreads();`（`:606`、`:667`、`:1355` 等）永远编译为真；只有缓存操作都是 `Builtin` 时走 `__builtin_mxc_arrive(64*64 + 128*10); __builtin_mxc_barrier();`，循环尾再 `__builtin_mxc_arrive(64)`（`:601-620`、`:675`）。配合 `CrossOffset`（对 `MacaRowMajorTensorOpMultiplicandCpAsyncCrosswise` 布局，用 `bid=lane&7, group_id=(lane>>3)&3, cross_target=bid^group_id` 算地址偏置）构成 MACA 的 cp.async 同步/布局机制（`:215-223`；另见 [mctlass-maca-cp-async-swizzle-and-epilogue.md](mctlass-maca-cp-async-swizzle-and-epilogue.md)）。

## Split-K：并行两 kernel 与串行 Semaphore 两条路径

### 路径 A：`device::GemmSplitKParallel`（独立两 kernel）

```
GemmSplitKParallel<ElementA, LayoutA, ElementB, LayoutB, ElementC, ElementAccumulator, ...>
  ThreadblockShape/WarpShape/InstructionShape/EpilogueOutputOp 默认取 DefaultGemmConfiguration
  ReductionOp_ = reduction::thread::ReduceAdd<ElementAccumulator, EpilogueOutputOp::ElementAccumulator, kCount>
  ThreadblockSwizzle_ = GemmSplitKHorizontalThreadblockSwizzle      # 默认
  Stages = DefaultGemmConfiguration::kStages
  GemmKernel = kernel::DefaultGemmSplitKParallel<...>::GemmKernel
  ReductionKernel = reduction::kernel::ReduceSplitK<MatrixShape<4, 32*kCount>, EpilogueOutputOp, ReductionOp>
```

（`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:88-135`、`:148-186`；`DefaultGemmSplitKParallel` 在 `mcTlass/include/mctlass/gemm/kernel/default_gemm_splitk_parallel.h` 内复用 `DefaultGemm` 的 Mma/Epilogue，见 `mcTlass/include/mctlass/gemm/kernel/default_gemm_splitk_parallel.h:69-96`。）

- **workspace**：`get_workspace_size = sizeof(ElementAccumulator_) * m * n * grid_shape.k()`，其中 `grid_shape.k()` 来自 `GemmSplitKHorizontalThreadblockSwizzle::get_tiled_shape(problem, tile, split_k_slices)`（`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:260-270`）。`initialize(args, workspace)` 要求 workspace 非空，构造 RowMajor `ref_workspace(workspace, n)`、`partition_stride = m*n`，并设 `gemm_params_` 与 `reduction_params_`（`:274-318`）。`run(stream)` 先以 `grid = swizzle.get_grid_shape(grid_tiled_shape)`、`block = kThreadCount` 发 GEMM kernel，再以 `block = ReductionKernel::block_shape()`、`grid = ReductionKernel::grid_shape(problem_size.mn())` 发 Reduction kernel；两者同一 stream 顺序执行（`:337-388`）。
- **GEMM kernel（`kernel::GemmSplitKParallel`）**：`kThreadCount = 32 * WarpCount::kCount`，`kAlignmentK = Mma::Operator::Shape::kK`，`full_gemm_k_iterations = problem.k()/Mma::Shape::kK`、`gemm_k_iterations = full/grid.k()`、`gemm_k_size = gemm_k_iterations*kK`；kernel 内每个 k 分区 `tb_offset_A={m*kM, k*gemm_k_size}`、`tb_offset_B={k*gemm_k_size, n*kN}`，最后一个分区 `problem_size_k = problem.k()`（其余 `(k+1)*gemm_k_size`），`gemm_k_iterations = ceil_div(problem_size_k - tb_offset_A.column(), kK)`；`warp_idx=threadIdx.x/32`、`lane_idx=threadIdx.x%32`；epilogue `iterator_D.add_pointer_offset(params.splitk_slice_stride * k_tile)` 写到 workspace 的第 k 个 slice（注释 `assume identity swizzle`）（`mcTlass/include/mctlass/gemm/kernel/gemm_splitk_parallel.h:55-130`、`:132-247`）。
- **Reduction kernel（`ReduceSplitK`）**：`Shape = MatrixShape<4, 32*kElementsPerAccess>`，`grid_shape=(ceil_div(m,4), ceil_div(n, 32*kCount))`，`block_shape=(32, 4)`（因为 `kElementsPerAccess=OutputOp::kCount`，`Shape::kColumn/kEPA=32`），`kPartitionsPerStage=4`；每个线程按 `partition_stride`（字节步长，构造时 `sizeof(FragmentWorkspace)*m*n/kCount`）分 4 个 fragment 批量读 workspace，`ReduceOp` 累加，`OutputOp` 在有 source 时并入 C 后写 D（`mcTlass/include/mctlass/reduction/kernel/reduce_split_k.h:135-240`）。以 bf16 C（kCount=8）为例，shape `<4,256>`、block `(32,4)`=128 线程、grid `(ceil(m/4), ceil(n/256))`。
- **风险**：`kThreadCount=32*WarpCount` 与 `warp_idx/32`/`lane_idx%32` 和 `WarpSize=64` 不一致；且 `gemm_k_iterations = (full_gemm_k_iterations)/grid.k()` 是整数除法，如果 `problem.k()/kK < split_k_slices` 会得 0 → `gemm_k_size=0`，kernel 内 `problem_size_k - tb_offset_A.column()` 可能出现 0/负；调用方需保证 `grid.k() <= full_gemm_k_iterations`（或 `split_k_slices <= ceil_div(K,kK)`）。这两点都需要上机验证（`:64`、`:112-115`、`:162-170`、`:190-191`）。

### 路径 B：`GemmUniversal` 的三种 mode

`GemmUniversalBase::get_grid_shape_` 的规则（`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:103-125`）：

```
grid_tiled_shape = swizzle.get_tiled_shape(problem, tile, args.batch_count)
gemm_k_size      = problem.k()
if mode in {kGemm, kGemmSplitKParallel}:
    kAlignK        = max(max(128/sizeof_bits<A>, 128/sizeof_bits<B>), 1)
    gemm_k_size    = round_up(ceil_div(problem.k(), args.batch_count), kAlignK)
    if gemm_k_size: grid_tiled_shape.k() = ceil_div(problem.k(), gemm_k_size)
```

即 `batch_count` 在 `kGemm`/`kGemmSplitKParallel` 下是 **K 切分数**；half/bf16 的 `kAlignK=8`、int8 的 `kAlignK=16`。workspace（`:155-187`）：

- `kGemmSplitKParallel`：`sizeof(ElementC) * batch_stride_D * grid.k()`（每个 k 分区一个 `ElementC` 输出 slice；无内置归约 kernel，调用方必须自己 reduce）；
- `kGemm && grid.k() > 1`（串行 split-K）：`sizeof(int) * grid.m() * grid.n()`（每 output tile 一个 int 锁）；`initialize` 在 `workspace_bytes && mode==kGemm` 时 `mcMemsetAsync(workspace, 0, workspace_bytes, stream)`（`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:281-338`）。

**串行 split-K（kGemm, grid.k()>1）的 Semaphore 协议**（通用特化 `mcTlass/include/mctlass/gemm/kernel/gemm_universal.h:608-691`）：

```
block_idx = m + n * grid.m()
Semaphore semaphore(params.semaphore + block_idx, thread_idx)
if grid.k() > 1:
    semaphore.fetch()                                     # __ldcg(lock)
    output_op.set_k_partition(k_tile, grid.k())
...
if grid.k() > 1:
    if k_tile: iterator_C = iterator_D                     # 后续分区读 D 作为累加源
    semaphore.wait(k_tile)                                 # while(__syncthreads_and(state != status)) fetch(); __syncthreads()
epilogue(...)
if grid.k() > 1:
    lock = (k_tile + 1 == grid.k()) ? 0 : k_tile + 1
    semaphore.release(lock)                                # __syncthreads(); if(wait_thread) __stcg(lock, status)
```

`Semaphore` 的 `wait_thread = thread_id < 0 || thread_id == 0`；`fetch()` 在 `__MACA_ARCH__` 下用 `__ldcg(lock)`，`release()` 用 `__stcg(lock, status)`（原 PTX asm 版本被 `#if 0`）且带 `__syncthreads()`；`wait()` 在 `__MXCC__`/`__clang__&&__MACA__`/`__MACACC_RTC__` 下轮询 `__syncthreads_and(state != status)`（`mcTlass/include/mctlass/semaphore.h:54-124`）。

**但 MACA 布局特化（enable_if 匹配 `Maca*` 布局，`gemm_universal.h:703-750`）把上述 Semaphore 全部注释掉**：`// Semaphore semaphore(...)`（`:1284`）、`// semaphore.fetch()`（`:1291`）、`// semaphore.wait(...)`（`:1341`）、`// semaphore.release(lock)`（`:1367`），同时 `set_k_partition(k, grid.k())` 仍执行（`:1293`），`if (k_tile) iterator_C = iterator_D;` 仍执行（read D as C）。若使用该特化且 `grid.k()>1`，各 k 分区之间没有锁/等待，直接读可能尚未写完的 D 和未清零的 workspace，构成串行 split-K 的确定性竞态（需上机或修源码验证）。通用特化（`:66-698`）未受影响。

**BF16/half 的 `kGemmSplitKParallel` 单 kernel 写 slice**：在通用与 MACA 特化中都是 `ptr_D += threadblock_tile_offset.k() * params.batch_stride_D`，每个 k 分区只写自己的 `[m,n]` 切片，无跨分区同步（`mcTlass/include/mctlass/gemm/kernel/gemm_universal.h:502-509`、`:620-623`、`:1179-1186`、`:1296-1298`）。`ElementC` 若是 fp16/bf16，归约精度由调用方决定，不是 fp32 累加。

## Grouped GEMM：persistent visitor、4 CTA 与 host/device 调度

### `GemmGrouped` 主体

`GemmGrouped<Mma_, Epilogue_, ThreadblockSwizzle_, GroupScheduleMode_=kDeviceOnly, Transposed=false>`（`mcTlass/include/mctlass/gemm/kernel/gemm_grouped.h:65-488`）：

- `kThreadCount = 64 * WarpCount::kCount`（`:116`）；`ProblemVisitor = GemmGroupedProblemVisitor<ThreadblockShape, GroupScheduleMode_, kThreadCount, kThreadCount, Transposed>`（`:118-122`）；`Arguments` 包含 `problem_sizes`（`GemmCoord*`）、`problem_count`、`threadblock_count`、`output_op`、`ptr_A/B/C/D`、`lda/b/c/d`、`host_problem_sizes`（`:130-211`）。
- `Params` 包含 `problem_visitor` 与 `threadblock_count`（`:219-277`）；`SharedStorage` 单独放 `problem_visitor` 的 shared storage（`:297-298`）。
- 内核：`ProblemVisitor problem_visitor(params.problem_visitor, shared_storage.problem_visitor, blockIdx.x)`；`while (problem_visitor.next_tile()) { ... }`；每轮取 `problem_size/problem_idx/threadblock_idx`，`grid_shape = visitor.grid_shape(problem_size)`，`threadblock_offset = {(threadblock_idx / grid_shape.n()) * kM, (threadblock_idx % grid_shape.n()) * kN, 0}`；`kTransposed` 时交换 A/B 指针与 ldb/lda；`warp_idx = __shfl_sync(0xffffffff, threadIdx.x/64, 0)`、`lane_idx = threadIdx.x % 64`；`Mma mma(shared.kernel.main_loop, thread_idx, warp_idx, lane_idx)`（4 参数 ctor）；`gemm_k_iterations = ceil_div(problem.k(), kK)`；epilogue 后 `problem_visitor.advance(gridDim.x)`（`:330-385`、`:400-477`）。
- `ThreadblockSwizzle` 在 `GemmGrouped` 中只作为类型别名存在（`:61`、`:71`），kernel body 不调用 swizzle；tile 到 (m,n) 的映射由 visitor 的 `threadblock_idx` 完成，grid 仍是 `threadblock_count` 的 persistent 形状。
- `get_extra_workspace_size` 返回 0（`:315-325`）；但 `kHostPrecompute` 模式的 visitor 需要 workspace（由 visitor 的 `get_workspace_size`/`Params` 计算；BaseGrouped 侧 `get_workspace_size` 汇总，见下）。

### ProblemVisitor

`GroupScheduleMode { kDeviceOnly, kHostPrecompute }`（`mcTlass/include/mctlass/gemm/kernel/grouped_problem_visitor.h:51-56`）；`DefaultGemmGrouped` 默认 `kDeviceOnly`（`mcTlass/include/mctlass/gemm/kernel/default_gemm_grouped.h:107`）。`BaseGroupedProblemVisitor` 提供 `grid_shape(problem)=(ceil_div(m,kM), ceil_div(n,kN), ...)`、`tile_count(grid)`、`problem_size()`、`problem_index()`、`threadblock_idx()`、`advance(grid_size){ tile_idx += grid_size; }`（`:61-183`，`advance` 在 `:161`）。

**kDeviceOnly（单 warp 内 32 线程前缀和）**：

```
static int const kThreadsPerWarp = 32;                      # 与 MACA 64-lane wave 不匹配
problem_ending_tile = 0;  problem_idx = -32;  problem_tile_start = 0
next_tile():
  problem_tile_end = __shfl_sync(0xffffffff, problem_ending_tile, problem_idx % 32)
  if tile_idx < problem_tile_end: return true
  group_tile_end = __shfl_sync(0xffffffff, problem_ending_tile, 31)
  group_problem_start = (problem_idx / 32) * 32
  while group_tile_end <= tile_idx:
      group_problem_start += 32
      if group_problem_start > problem_count: return false
      group_tile_start = group_tile_end
      lane = threadIdx.x % 32; lane_problem = group_problem_start + lane
      problem_ending_tile = (lane_problem < problem_count)
          ? tile_count(grid_shape(problem_sizes[lane_problem])) : 0
      # inclusive prefix sum over 32 lanes
      for i=1; i<32; i<<=1:
          val = __shfl_up_sync(0xffffffff, problem_ending_tile, i)
          if lane >= i: problem_ending_tile += val
      tiles_in_group = __shfl_sync(0xffffffff, problem_ending_tile, 31)
      problem_ending_tile += group_tile_start
      group_tile_end += tiles_in_group
  problem_idx_in_group = popc(__ballot_sync(0xffffffff, problem_ending_tile <= tile_idx))
  problem_idx = group_problem_start + problem_idx_in_group
  if problem_idx_in_group > 0:
      problem_tile_start = __shfl_sync(0xffffffff, problem_ending_tile, problem_idx_in_group - 1)
  return true
```

（`mcTlass/include/mctlass/gemm/kernel/grouped_problem_visitor.h:199-345`；`popc` 在 `USE_BUILTIN` 下用 `__popc`，否则用循环版 `__popc_maca`，`:251-264`、`:327-335`。）注意 `kThreadsPerWarp=32`：MACA 的 64-lane wave 中该 warp 只有一半 lane 参与 `__shfl_up_sync`/`__ballot_sync`（mask 0xffffffff 是 32-bit，只覆盖低 32 lane），高 32 lane 不参与调度；是否由编译器/调度保证不影响（`blockDim` 是 64 倍 WarpCount，wave 内低 32/high 32 都在执行同一段）需要验证，且 `problem_idx % 32` 对负值的行为也需留意。

**kHostPrecompute（host 预计算 + shared 预取）**：要求 `PrefetchTileCount > 0`；`SharedStorage` 有 `Array<ProblemInfo,kPrefetchTileCount> prefetched_problems`；`iterations_per_block = (tile_count - 1 + gridDim.x) / gridDim.x`、`block_load_start = iterations_per_block * block_idx`，ctor 先 `prefetch_tiles()`；`next_tile()` 每 `tiles_computed % kPrefetchTileCount == 0` 时 `__syncthreads()` + `prefetch_tiles()`，并设置 `problem_idx/problem_tile_start`；`get_workspace_size = sizeof(ProblemInfo)*entries_per_block*block_count`，其中 `entries_per_block = (total_tiles - 1 + block_count)/block_count`；`host_precompute` 把每个 tile 的 `ProblemInfo(p_idx,start_tile)` 写到 `host_problem_info_ptr[(entries_per_block * (tile % block_count)) + (tile / block_count)]`，即按 block 轮转的列布局（`mcTlass/include/mctlass/gemm/kernel/grouped_problem_visitor.h:353-475`）。`kRequiresPrecomputation=true`，`BaseGrouped::initialize` 在此时用 `args.threadblock_count` 调 `precompute`（`mcTlass/include/mctlass/gemm/device/base_grouped.h:145-155`、`:364-401`）。

### `BaseGrouped` 的网格与 `sufficient`

- `get_grid_shape(args) = dim3(args.threadblock_count, 1, 1)`；`run()` 用 `dim3 grid(params_.threadblock_count,1,1)`、`block = BaseKernel::kThreadCount`、`smem = sizeof(SharedStorage)` 启动（`mcTlass/include/mctlass/gemm/device/base_grouped.h:206-209`、`:415-440`）。`threadblock_count` 是 **grid.x 的绝对值**，不是每 SM 数。
- `maximum_active_blocks()`：用 `sizeof(BaseKernel::SharedStorage)` 调 `mcOccupancyMaxActiveBlocksPerMultiprocessor`（`:212-277`）；`sufficient(problem_sizes, problem_count, available_sm_count=-1)` 读 `properties.multiProcessorCount`（`available_sm_count` 超过则覆盖回真实 SM 数），`max_active_blocks=maximum_active_blocks()`，`occupancy_based_block_count = available_sm_count * max_active_blocks`；单 problem 且未显式覆盖 SM 数时返回 `total_tiles`；否则 `min(total_tiles, occupancy_based_block_count)`（`:288-350`）。
- `initialize()` 只设 `params_` 与（当 `smem_size >= 64 KiB` 时）`mcFuncSetAttribute(MaxDynamicSharedMemorySize, smem_size)`，**不调用 `sufficient()`**，因此 `args.threadblock_count` 必须由调用方填写；`GemmGrouped` 的 `Arguments` 默认/用户传入值就是最终 grid.x（`mcTlass/include/mctlass/gemm/device/base_grouped.h:350-415`、`mcTlass/include/mctlass/gemm/kernel/gemm_grouped.h:130-211`）。
- 关联观察：McFlashInfer `group_gemm.cuh` 把 `threadblock_count` 硬编码为 4 并用 `initialize(args, nullptr)`，因此实际只发 4 个 CTA（见 [mcflashinfer-gemm-bmm-fp8-and-lora-kernels.md](../operators/mcflashinfer-gemm-bmm-fp8-and-lora-kernels.md)）。

### Threadblock swizzle 公式

`mcTlass/include/mctlass/gemm/threadblock/threadblock_swizzle.h`：

- `GemmIdentityThreadblockSwizzle<N=1>`（`:111-215`）：
  - `get_tiled_shape(problem, tile, split_k_slices) = (ceil_div(M,kM), ceil_div(N,kN), split_k_slices)`；
  - `get_log_tile(tiled_shape)`：`N>=8 && n>=6 → 3`；`N>=4 && n>=3 → 2`；`N>=2 && n>=2 → 1`；否则 `0`（`:171-184`）；
  - `get_grid_shape = dim3(m*tile, ceil_div(n,tile), k)`，`tile = 1<<log`（`:164-168`）；
  - `get_tile_offset(log_tile)`：`m=blockIdx.x >> log`、`n=(blockIdx.y<<log) + (blockIdx.x & (tile-1))`、`k=blockIdx.z`（`:186-196`）；另一重载按 `kTile=N`：若 `m<N || n<N` 退化为 identity，否则 `(bx/N, by*N + bx%N, bz)`（`:198-213`）。
- `GemmHorizontalThreadblockSwizzle`（`:218-255`）：grid `(n, m, k)`、`log=0` 的转置式映射。
- `GemmBatchedIdentityThreadblockSwizzle`（`:262-315`）：`get_tiled_shape` 的 k=`batch_count % (1<<16)`；grid `(m,n,k)`；`log=0`；`get_tile_offset` 为 identity；`get_batch_idx() = blockIdx.z`。
- `GemmSplitKIdentityThreadblockSwizzle<N>`（`:322-400`）：与 Identity 相同的 swizzle 公式，k 维换成分区数 `partitions`；`GemmSplitKHorizontalThreadblockSwizzle`（`:404-443`）为水平版。

## Stream-K 与缺失仓件（无 cute/无 Stream-K）

- **没有 Stream-K**：`mcTlass@3d125cdd` 的目录只有 `include/mctlass`、`README_MX.md`、`LICENSE.txt` 等；全仓检索 `streamk`/`stream_k`/`stream-k` 无命中；不存在 `gemm_universal_streamk.h` 或 `StreamK` kernel/tile scheduler。因此 mcTlass 的切分能力只有 tile-level 的 `GemmUniversal`（grid + optional split-K）与 `GemmGrouped`（persistent visitor）；没有跨 CTA 的 K 维 tile 级持久调度（Stream-K）实现。做小 shape/尾波优化时不能假设存在 Stream-K 路径（`find` 目录结构与 `grep` 结果；`mcTlass/include/mctlass/gemm/kernel/` 列表）。
- **没有 `include/cute`**：mcTlass 仓库只提供 `include/mctlass`（`cute` 在 flashattn/mcFlashMLA 的 vendored 树里，不在 mcTlass 独立仓）；依赖 CuTe 的源码不能只靠 mcTlass@3d125cdd 编译（`find . -maxdepth 3 -type d` 结果）。
- **没有 `Sm90` 标签**：`arch/arch.h` 只定义 `Sm50` 到 `Sm86`（`:67-90`），没有 `Sm90`；`arch/mma_sm80.h` 也不含 Hopper 指令。McFlashInfer `group_gemm_sm90.cuh` 的 `cutlass::arch::Sm90` 与本仓无关（见 [mcflashinfer-gemm-bmm-fp8-and-lora-kernels.md](../operators/mcflashinfer-gemm-bmm-fp8-and-lora-kernels.md)）。
- **没有稀疏 MMA**：`mma_sparse_sm80.h` 第 51 行 `#if 0 //mctlass not support sparse mma` 禁用支持宏，所有 `SparseMma` 仅 `assert(0)`；2:4 sparse GEMM 在 mcTlass@3d125cdd 不可用（`mcTlass/include/mctlass/arch/mma_sparse_sm80.h:51-140`；另见 [mctlass-maca-cp-async-swizzle-and-epilogue.md](mctlass-maca-cp-async-swizzle-and-epilogue.md) 的 sparse 记录）。
- **`arch.h` 的两个占位/告警**：`LaneId()` 在 MACA 下用 `__lane_id()`；`SmId()` 的 asm 被 `#if 0`，函数打印 `arch.h L60 this function cannot working correctly now.` 后返回未初始化的 `ret`（若调用可得未定义值）；`device_breakpoint()` 在 MACA 下打印 `arch.h L97 this function cannot working correctly now.` 而非 `brkpt`（`mcTlass/include/mctlass/arch/arch.h:42-99`）。
- **没有 `__clang_maca_mma_functions.h`**：该头被 `#include` 但不在仓库中，属于编译器/SDK 提供；脱离 MACA 编译器环境无法解析 `__builtin_mxc_mma_*` 声明。

## Shape-Regime 与硬件约束方程

```
# 1) warp / CTA 线程数
WarpSize<OpClassTensorOp> = 64
GemmUniversal.kThreadCount = 64 * WarpCount::kCount
GemmGrouped.kThreadCount   = 64 * WarpCount::kCount
GemmSplitKParallel.kThreadCount = 32 * WarpCount::kCount   # 与上面不一致
MmaTensorOp.kThreadCount   = 32                              # 内部 iterator 参数

# 2) 默认 Sm80 TensorOp 配置（half/bf16，DefaultGemmConfiguration）
Threadblock = 128 x 256 x 64; Warp = 64 x 64 x 64; Instruction = 16 x 8 x 16; Stages = 3
WarpCount = (128/64, 256/64, 64/64) = (2,4,1) -> 8 warps -> 64*8 = 512 threads
# 单 stage 共享内存（bf16, A 128x64 + B 64x256）:
A_stage = 128*64*2 = 16 KiB; B_stage = 64*256*2 = 32 KiB -> 48 KiB/stage
3 stages = 144 KiB  > C500 64 KiB/block 上限
2 stages = 96 KiB   > C500 64 KiB/block 上限
# 128x128x32 bf16 两 stage（McFlashInfer 选型）:
A_stage = 128*32*2 = 8 KiB; B_stage = 32*128*2 = 8 KiB -> 16 KiB/stage
2 stages = 32 KiB <= 64 KiB; 4 stages = 64 KiB（但 McFlashInfer 阈值 147968 使 C500 仍选 2 stage）

# 3) split-K 分区（GemmUniversalBase::get_grid_shape_）
kAlignK = max(128/sizeof_bits<A>, 128/sizeof_bits<B>)  # half/bf16=8, int8=16
gemm_k_size = round_up(ceil_div(K, batch_count), kAlignK)
grid.k = ceil_div(K, gemm_k_size)
workspace_parallel = sizeof(ElementC) * batch_stride_D * grid.k
workspace_serial   = sizeof(int) * grid.m() * grid.n()
# device::GemmSplitKParallel:
workspace = sizeof(ElementAccumulator) * m * n * split_k_slices
ReduceSplitK: Shape=(4, 32*kCount), block=(32,4)=128 threads, grid=(ceil(m/4), ceil(n/(32*kCount)))

# 4) 104 AP 尾波（C500，算术模型非实测）
# 设总 tile 数 T、单波可驻留 CTA 数 S（S = num_AP * CTAs_per_AP）
waves = ceil_div(T, S)
tail_utilization = T / (waves * S)
# 例：T=1024, S=104 (1 CTA/AP) -> waves=10, util=1024/1040=98.46%
#     T=209,  S=104            -> waves=3,  util=209/312=66.99%（相对理想 2.01 波，~49% 尾波开销）
#     T=105,  S=104            -> waves=2,  util=105/208=50.48%
# 对 grouped persistent：若 threadblock_count=4 而 T 很大，则 gridDim.x=4 → 实际并发 4 CTA，
#   遍历靠 advance(gridDim.x=4) 逐 4 个 tile 推进，AP 利用率上界 4/104≈3.85%（1 CTA/AP 假设）
```

来源：`mcTlass/include/mctlass/gemm/warp/mma.h:48-52`、`mcTlass/include/mctlass/gemm/device/default_gemm_configuration.h:461-476`、`mcTlass/include/mctlass/gemm/kernel/gemm_universal.h:98`、`mcTlass/include/mctlass/gemm/kernel/gemm_grouped.h:116`、`mcTlass/include/mctlass/gemm/kernel/gemm_splitk_parallel.h:64`、`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:103-125`、`:155-187`、`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:260-270`、`mcTlass/include/mctlass/reduction/kernel/reduce_split_k.h:135-165`、`mcTlass/include/mctlass/gemm/device/base_grouped.h:206-209`、`:288-350`；C500 硬件 104 AP、2048 threads/AP、64 KiB shared/AP、64 KiB shared/block 见 [c500.md](../../../metax/hardware/guides/c500.md) 与 [cross-chip-arch-constraints-and-macro-dispatch.md](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。注意 128×256×64/两 stage 的 96 KiB 与 3 stage 的 144 KiB 是按 tile 数据推算，尚未计入 epilogue shared storage（实际 `sizeof(SharedStorage)` 更大），因此 C500 上默认 Sm80 配置大概率需要在 `smem_size>=64 KiB` 的 `mcFuncSetAttribute` 处失败或依赖更小 tile。

### ASCII 流水

```
GemmUniversal (kGemm / kGemmSplitKParallel):
  grid = swizzle.get_grid_shape(grid_tiled_shape)
  block = 64 * WarpCount::kCount
  per CTA:
    tile_offset = swizzle.get_tile_offset(swizzle_log_tile)
    if kGemmSplitKParallel: ptr_D += k_tile * batch_stride_D; problem_size_k = (k_tile+1)*gemm_k_size or K
    iterators A/B over [m, problem_size_k] / [problem_size_k, n]
    mma.problem_size_k = problem_size_k; gemm_k_iterations = ceil_div(problem_size_k - offset_k, kK)
    loop stages -> __builtin_mxc_barrier/arrive + mma -> epilogue
    if kGemm && grid.k()>1: semaphore fetch/set_k_partition/wait/release  (通用特化)
                            [MACA 布局特化：semaphore 全注释，仅 set_k_partition]

GemmSplitKParallel (device::GemmSplitKParallel):
  kernel1: grid=swizzle, block=32*WarpCount -> 写 fp32 workspace[ k_tile ][ m ][ n ]
  kernel2: ReduceSplitK grid=(ceil(m/4), ceil(n/(32*kCount))), block=(32,4)
           -> 4 个 partition fragment 一批累加 -> 可选 C -> OutputOp -> D

GemmGrouped:
  grid = (threadblock_count, 1, 1); block = 64 * WarpCount::kCount
  while (problem_visitor.next_tile()):
      problem = visitor.problem_size(); problem_idx = visitor.problem_index()
      tb_idx = visitor.threadblock_idx(); grid_shape = visitor.grid_shape(problem)
      offset = (tb_idx / grid_shape.n()) * kM, (tb_idx % grid_shape.n()) * kN
      Mma(...); gemm_k_iterations = ceil_div(problem.k(), kK); epilogue
      problem_visitor.advance(gridDim.x)   # next_tile 按 tile_idx += gridDim.x 步进
```

## Trick 五问表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| 用 `__builtin_mxc_mma_16x16x16{f16,bf16,i8}` 等 MACA 原生 builtin 替换 PTX asm | 省汇编移植与寄存器打包：直接以 `maca_half4`/`maca_float4` 传入 4 元素 fragment；同时去掉 PTX asm 依赖 | 依赖仓库外 `__clang_maca_mma_functions.h`；`16×8×16` half 的 FragmentA=8 却只传前 4 个 half；bf16 `16×8×16` 未实现；非 MACA 目标 `__MACA_ARCH__` 未定义时这些特化全是 `NOT_IMPLEMENTED` | builtin 的累加顺序/舍入由硬件 MMA 决定；`Mma` 输出元素逐个转回 `mctlass::half_t/bfloat16_t`（f16 累加）或 `float`（f32 累加）；与顺序点积的差异仅在硬件累加树 | 指令 shape 选 `16×8×16` 且 dtype 为 bf16 → `MCTLASS_NOT_IMPLEMENTED()`（assert）；`16×8×16` half 的 8-vs-4 fragment 可能直接错位；MACA 之外无法编译 | arch atom |
| `MmaTensorOp` 的 MACA M-first serpentine 遍历 | 省寄存器/复用：外层 M 蛇形内层 N，最大化 Ra（A 寄存器）复用；与 GPU 调度顺序匹配 | 仅 `__MACA_ARCH__` 生效，非 MACA 走 `#if 0` 的 N-first；`AccumulatorsInRowMajor` 需正确设置否则索引错 | 不改数学；仅改变 MMA 指令发射顺序，累加仍按 k 迭代顺序；不同发射顺序不影响 D 的最终累加顺序（同一 k 步内） | 若 fragment/Accumulator 布局与 `AccumulatorsInRowMajor` 不匹配会写错片段；调试/对拍时与 NVIDIA 路径不具指令级一致性 | warp |
| `MmaTensorOp::transform` 的 A 半拆/整 B 转换 | 省转换寄存器：每次只转换 A 的一半（`FragmentA/2`）+ B 全量，降低临时寄存器压力 | 与 `#if 0` 的 A 全/B 半相反；依赖 `ConvertAndPack`/`NumericArrayConverter` 的 MACA 特化 | bf16/half 的转换舍入由 `NumericArrayConverter` 的 `FloatRoundStyle` 决定；A 分半不改变值 | 若 arch Mma 接受的是 A 全量（如某些 shape），半拆转换会只填一半；与 `16×8×16` 的 8 元素 A 叠加时可能更复杂 | warp |
| `ReduceSplitK` 的 4-partition 批量读 + `ReduceAdd` | 省循环开销与延迟：一次从 workspace 读 4 个 partition fragment 再累加，隐藏访存延迟；可选 `is_source_needed()` 才读 C | 需 fp32 workspace `m*n*grid.k()`；`kPartitionsPerStage=4` 固定寄存器数组；`Shape=(4,32*kCount)` 使 grid 上界为 `ceil(n/(32*kCount))` | fp32 累加（`ReduceAdd<float,float>`），最后经 `OutputOp`（`LinearCombinationClamp`/`LinearCombination`）转 ElementC；源 C 在累加后按 alpha/beta 融合；与串行 split-K 的 fp32 临时结果在末位可能有差 | `grid.k()` 过大 → workspace 线性增长；`kCount` 变大使 grid 变窄（kCount=8 → n 方向 256 列/CTA）；`partitions` 小于 4 时内层仍需判空；split_k_slices 大于 `full_gemm_k_iterations` 时 `gemm_k_size=0` 失败 | kernel/epilogue |
| `GemmUniversal` 串行 split-K 的 `Semaphore`（`__ldcg`/`__stcg` 轮询） | 省 workspace（每 tile 仅 4 字节锁）与归约 kernel：k 分区串行在同一个 CTA 链上累加，无需额外 reduction | 分区严格串行（不能并行 K），只有 `grid.k()` 个 CTA 同时活跃；每步 `__syncthreads_and` 轮询+`__syncthreads`；workspace 需 memset 0；**MACA 布局特化注释掉同步** | 每分区 `set_k_partition(k, grid.k())` 控制 epilogue 的 C/D 读写；k>0 的分区把 D 当 C 读，最终与串行累加等价；fp32 累加取决于 ElementC/Accumulator | 并行度低（推荐 k 切分太多会退化）；MACA 布局特化的 `kGemm && grid.k()>1` 无锁、可能读到未完成 D（源码可见竞态）；`mcMemsetAsync` 若缺 workspace 会报 `kErrorWorkspaceNull` | device/kernel |
| `GemmUniversal` `kGemmSplitKParallel` 的单 kernel slice 写法 | 省归约 kernel 与锁：每个 k 分区独立写 `ptr_D + k*batch_stride_D`，完全并行 | 需要 `sizeof(ElementC)*batch_stride_D*grid.k()` workspace（且如果 `ElementC` 是半精度则中间 slice 也是半精度）；**无内置归约**，调用方必须另做 reduce；`batch_count` 被当作 K 切分数，语义与 kGemm 的 batch 冲突 | 分区结果为 ElementC（非 fp32），累加精度取决于后续 reduce；`gemm_k_size` 用 `round_up(ceil_div(K,batch_count), kAlignK)` 对齐，最后一个分区可能更短 | 调用方忘做 reduce → 得到未合并 partial；batch_count 误用（本来想 batch 却触发 split-K）；非零 `batch_stride_D` 布局需与分配匹配 | device/host |
| Grouped 的 `kDeviceOnly` visitor 单 warp 前缀和+ballot | 省 host 调度与 workspace：设备端 32-lane warp 内 `__shfl_up_sync` 前缀和 + `__popc(__ballot_sync)` 一次定位 problem，无额外全局内存 | `kThreadsPerWarp=32` 与 MACA 64-lane wave 不完全匹配（mask 0xffffffff 只覆盖 32 lane）；每 32 个 problem 一组，组内串行扫描；`USE_BUILTIN` 未定义时用循环版 `__popc_maca`（慢） | 只做整数索引/前缀和，无浮点；prefix sum 顺序固定为 32-lane 树形；`problem_ending_tile` 是 int32，超大 problem_count×tiles 可能溢出 | `problem_count` 很大时每组 32 个 problem 的 while 循环重复扫描；`problem_idx % 32` 在 `problem_idx=-32` 时依赖实现定义行为；64-lane wave 中高 32 lane 是否空闲未验证 | kernel/visitor |
| Grouped 的 `kHostPrecompute` + shared 预取 | 省设备端重复扫描：host 把 tile→(problem_idx,start_tile) 预排成 `ProblemInfo` 数组，kernel `prefetch_tiles()` 批量取到 shared | 需要 `PrefetchTileCount>0`、workspace `sizeof(ProblemInfo)*entries_per_block*block_count`、host 端循环 `total_tiles`；每 `PrefetchTileCount` 个 tile 一次 `__syncthreads` | 不涉及数值；只改变 tile 发射顺序（按 block 轮转列布局 `entries_per_block*(tile%block_count)+tile/block_count`） | tile 少或 block_count 大时 workspace 取整浪费；`get_workspace_size` 在 total_tiles=0 时 `(total_tiles-1+block_count)/block_count` 可能为 0；host 端 O(total_tiles) 预处理对超大 grouped 慢 | host/visitor |
| `BaseGrouped::sufficient` 的 occupancy 网格 + persistent 循环 | 省尾波浪费：用 `min(total_tiles, sm_count*max_active_blocks)` 让 persistent CTA 数刚好填满一波，避免无 tile 的 CTA 空转 visitor | 只在调用方显式使用 `sufficient()` 填 `threadblock_count` 时生效；`initialize()` 不自动调用；`maximum_active_blocks` 绑定 `sizeof(SharedStorage)`，大 tile/smem 会降低 occupancy | 纯调度，不改数学；persistent CTA 用 `advance(gridDim.x)` 按 grid 步进，tile 到 CTA 的映射随 gridDim.x 变化但结果一致 | 调用方硬编码小 `threadblock_count`（如 4）→ 只有 4 CTA、AP 利用率极低；gridDim.x 过大 → 无 tile 的 CTA 仍扫描 problem 列表（sufficient 注释自述）；`gridDim.x` 影响 `iterations_per_block`/`tile_idx` 步进 | host/kernel |

## 纠偏与适用边界

1. **“mcTlass 有 Stream-K”是错误归类**：3d125cdd 仓库无 `gemm_universal_streamk.h`、无 `StreamK` 文本、无对应 tile scheduler；只有 split-K（`GemmSplitKParallel`/`GemmUniversal` 的 split-K 模式）与 grouped persistent visitor。不要用 Stream-K 的“单波尾波填满”语义描述 `GemmUniversal`（`find` 目录、`grep streamk` 无结果；`mcTlass/include/mctlass/gemm/kernel/gemm_universal.h:703-750`、`mcTlass/include/mctlass/gemm/kernel/gemm_grouped.h:65-488`）。
2. **默认 Sm80 TensorOp 的 `16×8×16` 不是 MACA 安全配置**：`Mma<16,8,16, bf16, bf16, float>` 是 `#if 0` + `MCTLASS_NOT_IMPLEMENTED()`；half 版虽 active 但 `FragmentA=Array<half_t,8>` 只传 `to_macahalf4()`（前 4 个 half），与 `16×16×16` 尾部特化的 4 元素 Fragment 不一致。若在 MACA 上使用 Sm80 默认 TensorOp 配置（尤其 bf16 LoRA/grouped GEMM），必须验证 `16×8×16` 能否编译/正确，或显式改用 `16×16×16` 以获得 4 元素 fragment 与 `__builtin_mxc_mma_16x16x16f16/bf16`（`mcTlass/include/mctlass/arch/mma_sm80.h:352-479`、`:489-555`、`:2566-2795`、`mcTlass/include/mctlass/gemm/device/default_gemm_configuration.h:461-476`）。
3. **`GemmSplitKParallel` 的 32-lane 假设**：`kThreadCount = 32*WarpCount`、`warp_idx=threadIdx.x/32`、`lane_idx=threadIdx.x%32` 与 `WarpSize=64`/`GemmUniversal`/`GemmGrouped` 的 `/64`、`%64` 冲突；同时 `MmaTensorOp::kThreadCount=32`。在 MACA 64-lane wave 上，`GemmSplitKParallel` 的 GEMM kernel 与 `MmaTensorOp` iterator 的线程映射可能只覆盖/重复一半 lane；本卡只确认源码不一致，未实测结果（`mcTlass/include/mctlass/gemm/kernel/gemm_splitk_parallel.h:64`、`:190-191`、`mcTlass/include/mctlass/gemm/warp/mma_tensor_op.h:220`、`mcTlass/include/mctlass/gemm/warp/mma.h:48-52`）。
4. **MACA 布局特化的串行 split-K 没有 Semaphore**：`GemmUniversal` 的 Maca-layout enable_if 特化（`:703-750`）把 `fetch/wait/release` 注释（`:1284`、`:1291`、`:1341`、`:1367`），却仍 `set_k_partition`（`:1293`）与 `if (k_tile) iterator_C = iterator_D;`（`:1335-1338` 附近）。因此对匹配 Maca* 布局的 Mma（`ConflictFreeCrosswise`、`MultipleLdgCrosswise`、`Congruous4x4Perm` 等）、`mode=kGemm && grid.k()>1` 的路径，跨 CTA 同步缺失；要避免用该组合做串行 split-K（改用 `kGemmSplitKParallel` + 自带 reduce，或 `GemmSplitKParallel` 设备类，或 `grid.k()==1`）（`mcTlass/include/mctlass/gemm/kernel/gemm_universal.h:703-750`、`:1140-1378`）。
5. **`batch_count` 在 `kGemm`/`kGemmSplitKParallel` 下是 K 切分数**：`get_grid_shape_` 用 `args.batch_count` 切 K，`gemm_k_size` 向上对齐到 `kAlignK`（half/bf16=8、int8=16），`grid.k = ceil_div(K, gemm_k_size)`。这与 `kBatched` 模式的 batch 语义重载，调用方不能把两者混用；`GemmUniversalBase` 的 `Arguments` 字段也叫 `batch_count`（`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:103-125`、`mcTlass/include/mctlass/gemm/kernel/gemm_universal.h:502-509`）。
6. **`kGemmSplitKParallel` 不等于自动归约**：`GemmUniversalBase` 只发一个 GEMM kernel 并把每个 k 分区写到 `ptr_D + k*batch_stride_D`；没有内置 reduction kernel（与 `device::GemmSplitKParallel` 的两 kernel 路径不同）。若把 `GemmUniversal` 的 `kGemmSplitKParallel` 当成完整 split-K GEMM，会得到未合并的部分和（`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:155-187`、`mcTlass/include/mctlass/gemm/kernel/gemm_universal.h:620-623`）。
7. **Grouped 的 `ThreadblockSwizzle_` 参数在 `GemmGrouped` 内未使用**：kernel body 不调用 swizzle；tile 映射由 `ProblemVisitor::threadblock_idx` + `grid_shape(problem)` 完成。传入 `GemmBatchedIdentityThreadblockSwizzle` 不会改变 grouped 的 tile 顺序；真正影响顺序的是 `GroupScheduleMode`（`kDeviceOnly` 的 32-problem 组扫描 vs `kHostPrecompute` 的 host 排表）与 `threadblock_count`（`mcTlass/include/mctlass/gemm/kernel/gemm_grouped.h:61-71`、`:344-380`）。
8. **Grouped 的 `threadblock_count` 必须由调用方给**：`BaseGrouped::initialize` 不调用 `sufficient`；`run()` 直接 `dim3(params_.threadblock_count,1,1)`。`sufficient` 只有在显式调用时才计算 `min(total_tiles, sm_count*max_active_blocks)`；硬编码小值（如 McFlashInfer 的 4）会让 persistent CTA 只有 4 个，104 AP 的 C500 上 AP 利用上界约 3.85%。同时 `kDeviceOnly` visitor 用 `kThreadsPerWarp=32` 做单 warp 前缀和/ballot，而硬件 wave 是 64 lane，需上机确认低 32 lane 的调度与 `__popc_maca` 行为（`mcTlass/include/mctlass/gemm/device/base_grouped.h:288-395`、`:415-440`、`mcTlass/include/mctlass/gemm/kernel/grouped_problem_visitor.h:223-343`）。
9. **`MacaSpecialTag` 在 `MmaMultistage` 内被强制为 false**：模板参数 `MacaSpecialTag_` 被忽略，所有 `if constexpr (!MacaSpecialTag) __syncthreads()` 都生效；`Builtin` cache op 的 `__builtin_mxc_arrive/barrier` 路径才覆盖。阅读“MacaSpecialTag 可省 syncthreads”的意图时不要按模板参数推理（`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:115-116`、`:601-620`、`:768`）。

## 源码证据（固定 HEAD）

固定 HEAD：`3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d`（快照 `maca-deepdive-mctlass-3d125cdd`）。

| 仓库 | 快照 | 40-char HEAD | 关键路径与行段 |
|---|---|---|---|
| `mcTlass` | `maca-deepdive-mctlass-3d125cdd` | `3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d` | `mcTlass/include/mctlass/arch/mma.h:34-105`；`mcTlass/include/mctlass/arch/mma_sm80.h:53-59,142-208,221-276,283-339,352-479,489-555,569-722,741-783,1047-1100,1533-1589,2440-2495,2502-2558,2566-2795`；`mcTlass/include/mctlass/arch/mma_sm75.h:58-70,122-129,183-210`；`mcTlass/include/mctlass/arch/mma_sparse_sm80.h:51-140`；`mcTlass/include/mctlass/arch/arch.h:42-100`；`mcTlass/include/mctlass/gemm/warp/mma.h:48-52`；`mcTlass/include/mctlass/gemm/warp/mma_tensor_op.h:220,301-372,697-739`；`mcTlass/include/mctlass/gemm/device/default_gemm_configuration.h:73-95,193-206,461-486,535-550`；`mcTlass/include/mctlass/gemm/kernel/default_gemm.h:188-223,368-398,619-644`；`mcTlass/include/mctlass/gemm/threadblock/default_mma.h:528-600,607-660,693-727`；`mcTlass/include/mctlass/gemm/threadblock/default_mma_core_sm80.h:1246-1360,1350-1430,3073-3140,3345-3420,3744-3810,4130-4200`；`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:80-130,195-235,590-675`；`mcTlass/include/mctlass/gemm/kernel/gemm_splitk_parallel.h:55-247`；`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:88-135,176-186,250-390`；`mcTlass/include/mctlass/reduction/kernel/reduce_split_k.h:135-240`；`mcTlass/include/mctlass/gemm/kernel/gemm_universal.h:66-105,470-698,703-750,1140-1378`；`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:103-125,155-190,210-275,281-338,357-380`；`mcTlass/include/mctlass/semaphore.h:54-124`；`mcTlass/include/mctlass/gemm/kernel/gemm_grouped.h:65-125,315-385,400-488`；`mcTlass/include/mctlass/gemm/kernel/grouped_problem_visitor.h:51-183,199-345,353-475`；`mcTlass/include/mctlass/gemm/device/base_grouped.h:145-155,206-209,212-277,288-395,415-440`；`mcTlass/include/mctlass/gemm/kernel/default_gemm_grouped.h:107-190`；`mcTlass/include/mctlass/gemm/threadblock/threadblock_swizzle.h:111-215,262-315,322-400`；`mcTlass/include/mctlass/gemm/kernel/default_gemm_splitk_parallel.h:69-96` |

## 未决问题与验证边界

- **未上机验证**：本卡所有结论来自 `mcTlass@3d125cdd` 固定源码；C500/C550/C600-U 上的 `16×8×16` half 8-vs-4 fragment 行为、`16×16×16` 尾部 atom、64-lane wave 下 `MmaTensorOp` 32-thread iterator、`GemmSplitKParallel` 32-thread 假设、`GemmUniversal` MACA 特化的 serial split-K 竞态、`GemmGrouped` 的 32-lane visitor 都未实测。尤其 `__builtin_mxc_mma_*` 的确切语义/反汇编由编译器头文件与指令集决定，本仓无 `__clang_maca_mma_functions.h`，需在 MACA 工具链中编译并跑数值对拍（`mcTlass/include/mctlass/arch/mma_sm80.h:53-59`、`:352-413`、`mcTlass/include/mctlass/gemm/kernel/gemm_splitk_parallel.h:64`、`:190-191`、`mcTlass/include/mctlass/gemm/kernel/grouped_problem_visitor.h:223-343`）。
- **`DefaultMmaCore` 对 `16×8×16` 的实际匹配**：`default_mma_core_sm80.h` 未列出 `GemmShape<16,8,16>` 的 specialization 标题；它可能落入某个通用的 `InstructionShape_` 模板（例如 `:1246-1360` 的 `ColumnMajor/RowMajor` 通用特化使用非 Maca 前缀的 `*TensorOpMultiplicandCongruous` 布局），也可能因 `DefaultMma` 对 layout 的匹配而编译失败。`mcTlass` 的 `DefaultGemmConfiguration` 给出 `16×8×16` 与 `Mma` 中的 half 特化存在但 bf16 未实现，这条链路需用 `nvcc/cucc -fsyntax-only` 或最小的 `DefaultGemm<..., Sm80, 128,256,64, ...>` 实例化确认（`mcTlass/include/mctlass/gemm/device/default_gemm_configuration.h:461-476`、`mcTlass/include/mctlass/gemm/threadblock/default_mma_core_sm80.h:1246-1360`、`mcTlass/include/mctlass/arch/mma_sm80.h:423-479`）。
- **`GemmUniversal` 的 `kGemmSplitKParallel` 归约归属**：`GemmUniversalBase` 只发 GEMM kernel 并把 partial 写进 `ptr_D + k*batch_stride_D`，没有 reduction；调用方如何 reduce（是否另有 kernel/框架代码）不在 mcTlass 仓内。若没有额外 reduce，该 mode 的语义可能是“写 partial 供外部消费”，本卡按源码事实记录，不假设有隐藏归约（`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:155-187`、`mcTlass/include/mctlass/gemm/kernel/gemm_universal.h:620-623`）。
- **`minimum`/`smem_size` 与 C500 64 KiB**：按 bf16 计算的 Sm80 默认 `128×256×64`（3 stage 144 KiB、2 stage 96 KiB）与 `128×128×32`（2 stage 32 KiB、4 stage 64 KiB）未计 epilogue shared storage 与其它 SharedStorage 字段；实际能否驻留取决于 `sizeof(GemmKernel::SharedStorage)` 与 `cudaFuncSetAttribute(MaxDynamicSharedMemorySize, smem_size)` 在 C500 的实际返回值（`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:281-338`、`mcTlass/include/mctlass/gemm/kernel/gemm_splitk_parallel.h:55-130`；C500 上限见 [c500.md](../../../metax/hardware/guides/c500.md)）。
- **`SmId()` 返回未初始化值**：`arch.h:55-62` 在 MACA 下打印错误提示后 `return ret;`（`ret` 未赋值）；若被日志/调试路径调用可能得到任意值；`device_breakpoint()` 也只打印提示（`:92-99`）。
- **`MmaMultistage` 的 `MacaSpecialTag` 设计意图**：模板参数被强制 `false`，无法通过模板开关省 `__syncthreads`；这是临时脚手架还是有意为之，需结合 `README_MX.md`/上游改动确认。`__builtin_mxc_arrive(64*64 + 128*10)` / `__builtin_mxc_arrive(64)` 的计数参数语义也需结合编译器文档验证（`:590-675`）。
- **关联卡**：[mctlass-maca-cp-async-swizzle-and-epilogue.md](mctlass-maca-cp-async-swizzle-and-epilogue.md)（cp.async/swizzle/epilogue 布局）、[mctlass-optimization-map.md](mctlass-optimization-map.md)（优化地图）、[mcflashinfer-gemm-bmm-fp8-and-lora-kernels.md](../operators/mcflashinfer-gemm-bmm-fp8-and-lora-kernels.md)（消费 mctlass grouped 的 `threadblock_count=4` 与 16×8×16 选型）、[mcflashmla-dense-decode-64x16-vs-64x32-and-combine.md](mcflashmla-dense-decode-64x16-vs-64x32-and-combine.md)（使用 vendored mcTlass 的 MLA 布局）、[flashattn-maca-fwd-xcore1000-vs-xcore1500-and-features.md](flashattn-maca-fwd-xcore1000-vs-xcore1500-and-features.md)（同代 MMA atom/共享内存预算）、[c500.md](../../../metax/hardware/guides/c500.md)、[cross-chip-arch-constraints-and-macro-dispatch.md](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。
