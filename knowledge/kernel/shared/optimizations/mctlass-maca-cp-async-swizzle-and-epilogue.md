---
type: Optimization
title: 'mcTlass MACA 原生实现：Builtin _vmov_cp_async、MultipleLdg arrive(64+3)、wave-64 swizzle 与 epilogue 审计'
description: 'mcTlass@3d125cdd 的 MACA 适配全景：CacheOperation::Builtin 经 _vmov_cp_async(llvm.mxc.cp.async.global.to.shared) 绕过 MACA_CP_ASYNC_ACTIVATED=0 而 Always/Global 退化为同步拷贝；MmaMultistage 2-stage CpAsync 与 MultipleLdg（__builtin_mxc_load_global_async128 + arrive(64+3)）主循环、threadIdx.x/256 双半区与 frontHalfMma/laterHalfMma；TensorOpMultiplicand64 的 2-bit/1-bit XOR swizzle 与 64/kTileShapeContiguous wave-64 适配；epilogue 的 kWarpSize=64 线程图、shfl width=64 与 direct-store 64-stride 置换；显式审计 #if 0 关闭的 2:4 sparse 与仓库中不存在的 mctlass_ex 头文件；status draft，无上机复测。'
tags:
- task.optimization
- task.design
- task.lookup
- topic.architecture
- topic.data_movement
- topic.memory
- topic.hardware
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mctlass-memory-sm80-maca
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L44-L53
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: mctlass-memory-sm80-always
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L379-L411
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: mctlass-memory-sm80-builtin
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L172-L208
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: mctlass-memory-sm80-zfill
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L413-L467
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: mctlass-memory-sm80-fence
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L550-L574
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: mctlass-warp-size
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/warp/mma.h#L47-L52
  locator: include/mctlass/gemm/warp/mma.h
  role: header
- key: mctlass-layout-sm75-swizzle
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/layout/tensor_op_multiplicand_sm75.h#L223-L389
  locator: include/mctlass/layout/tensor_op_multiplicand_sm75.h
  role: implementation
- key: mctlass-layout-maca-cpasync
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/layout/tensor_op_multiplicand_sm75.h#L2058-L2252
  locator: include/mctlass/layout/tensor_op_multiplicand_sm75.h
  role: implementation
- key: mctlass-layout-maca-multildg
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/layout/tensor_op_multiplicand_sm75.h#L2254-L2451
  locator: include/mctlass/layout/tensor_op_multiplicand_sm75.h
  role: implementation
- key: mctlass-layout-congruous4x4
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/layout/tensor_op_multiplicand_sm75.h#L2851-L2920
  locator: include/mctlass/layout/tensor_op_multiplicand_sm75.h
  role: implementation
- key: mctlass-layout-multildg64
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/layout/tensor_op_multiplicand_sm75.h#L3160-L3240
  locator: include/mctlass/layout/tensor_op_multiplicand_sm75.h
  role: implementation
- key: mctlass-mma-multistage-generic
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L56-L180
  locator: include/mctlass/gemm/threadblock/mma_multistage.h
  role: implementation
- key: mctlass-mma-multistage-sync
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L464-L468
  locator: include/mctlass/gemm/threadblock/mma_multistage.h
  role: implementation
- key: mctlass-mma-multistage-stage2
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L2531-L2646
  locator: include/mctlass/gemm/threadblock/mma_multistage.h
  role: implementation
- key: mctlass-mma-multistage-stage2-tn
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L2665-L2731
  locator: include/mctlass/gemm/threadblock/mma_multistage.h
  role: implementation
- key: mctlass-mma-multistage-multildg
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L3303-L3766
  locator: include/mctlass/gemm/threadblock/mma_multistage.h
  role: implementation
- key: mctlass-mma-multistage-multildg-loop
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L4055-L4465
  locator: include/mctlass/gemm/threadblock/mma_multistage.h
  role: implementation
- key: mctlass-default-mma-core-tn
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/default_mma_core_sm80.h#L3345-L3450
  locator: include/mctlass/gemm/threadblock/default_mma_core_sm80.h
  role: implementation
- key: mctlass-default-mma-core-nn
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/default_mma_core_sm80.h#L3744-L3820
  locator: include/mctlass/gemm/threadblock/default_mma_core_sm80.h
  role: implementation
- key: mctlass-epilogue
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/epilogue/threadblock/epilogue.h#L66-L109
  locator: include/mctlass/epilogue/threadblock/epilogue.h
  role: implementation
- key: mctlass-epilogue-exchange
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/epilogue/threadblock/epilogue.h#L239-L269
  locator: include/mctlass/epilogue/threadblock/epilogue.h
  role: implementation
- key: mctlass-epilogue-threadmap
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/epilogue/threadblock/output_tile_thread_map.h#L613-L724
  locator: include/mctlass/epilogue/threadblock/output_tile_thread_map.h
  role: implementation
- key: mctlass-epilogue-threadmap-32
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/epilogue/threadblock/output_tile_thread_map.h#L286-L294
  locator: include/mctlass/epilogue/threadblock/output_tile_thread_map.h
  role: implementation
- key: mctlass-default-epilogue
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/epilogue/threadblock/default_epilogue_tensor_op.h#L358-L392
  locator: include/mctlass/epilogue/threadblock/default_epilogue_tensor_op.h
  role: implementation
- key: mctlass-default-epilogue-interleaved
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/epilogue/threadblock/default_epilogue_tensor_op.h#L590-L619
  locator: include/mctlass/epilogue/threadblock/default_epilogue_tensor_op.h
  role: implementation
- key: mctlass-epilogue-direct-store
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/epilogue/threadblock/epilogue_direct_store.h#L700-L783
  locator: include/mctlass/epilogue/threadblock/epilogue_direct_store.h
  role: implementation
- key: mctlass-sparse-disabled
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/mma_sparse_sm80.h#L48-L57
  locator: include/mctlass/arch/mma_sparse_sm80.h
  role: implementation
- key: mctlass-device-sparse
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm_sparse.h#L31-L47
  locator: include/mctlass/gemm/device/gemm_sparse.h
  role: implementation
- key: mctlass-readme
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/README_MX.md#L20-L42
  locator: README_MX.md
  role: supporting
aliases:
- mcTlass MACA cp_async
- _vmov_cp_async llvm.mxc.cp.async
- MACA_CP_ASYNC_ACTIVATED
- MultipleLdg arrive 64+3
- MacaRowMajorTensorOpMultiplicandCpAsyncCrosswise
- TensorOpMultiplicand64 XOR swizzle
- InterleavedOutputTileThreadMap kWarpSize 64
- mctlass 2:4 sparse disabled
- mctlass_ex 头文件 不存在
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: builtin-cp-async-bridges-maca
  kind: code
  section: 核心结论与范围
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mctlass-memory-sm80-maca
  - mctlass-memory-sm80-always
  - mctlass-memory-sm80-builtin
  - mctlass-memory-sm80-zfill
  - mctlass-memory-sm80-fence
  - mctlass-default-mma-core-tn
  note: mcTlass/include/mctlass/arch/memory_sm80.h 在 __MACA_ARCH__ 下把 MACA_CP_ASYNC_ACTIVATED 定义为 0，导致 cp_async<...,CacheOperation::Always/Global> 走同步 *smem = *gmem 拷贝（zfill 则写零），cp_async_fence/cp_async_wait 变空操作；唯一例外是 CacheOperation::Builtin：它调用 extern _vmov_cp_async（asm llvm.mxc.cp.async.global.to.shared），zfill 在 pred 为假时写零、为真时发 _vmov_cp_async，无 guard 的 Builtin,false 特化无条件发 _vmov_cp_async。default_mma_core_sm80 的 TN 16x16xK 与 NN stage-2 特化把 kCacheOpA/B 固定为 Builtin、SMEM 布局固定为 Maca*CpAsyncCrosswise 或 Maca*MultipleLdg，因此 MACA 的真正异步搬运全靠 Builtin/MultipleLdg 两条路径。
- id: swizzle-and-wave64-layout
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mctlass-warp-size
  - mctlass-layout-sm75-swizzle
  - mctlass-layout-maca-cpasync
  - mctlass-layout-maca-multildg
  - mctlass-layout-congruous4x4
  - mctlass-layout-multildg64
  note: warp::WarpSize<>::value 硬编码为 64（32 被注释）。TensorOpMultiplicand64 的 kAccessSize=128、kElementsPerAccess=128/ElementSize、kTileShapeContiguous=8、kTileShapeStride=max(kTileShapeContiguous/kFactor, 64/kTileShapeContiguous)（注释仍写 WarpSize 32，代码已按 64 改）；XOR swizzle 为 vec_contiguous ^ (vec_strided%4) 与 partition_contiguous ^ (partition_strided%2)。MacaRowMajor/ColumnMajorTensorOpMultiplicandCpAsyncCrosswise 直接包 MacaTensorOpMultiplicandCrosswise；Maca*MultipleLdgCrosswise/MultipleLdg64Crosswise 包 TensorOpMultiplicand64；Maca*Congruous4x4Perm 包 MacaTensorOpMultiplicand，形成 Builtin、MultipleLdg、Congruous4x4Perm 三族 SMEM 视图。
- id: multistage-stage2-and-multildg
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mctlass-mma-multistage-generic
  - mctlass-mma-multistage-sync
  - mctlass-mma-multistage-stage2
  - mctlass-mma-multistage-stage2-tn
  - mctlass-mma-multistage-multildg
  - mctlass-mma-multistage-multildg-loop
  - mctlass-default-mma-core-nn
  note: 通用 MmaMultistage 在 prologue 与每两人一组的 warp_mma_k 后发 __builtin_mxc_arrive(64)+barrier，转 stage 时对双 Builtin 发 __builtin_mxc_arrive(64*64 + 128*10)+barrier，否则 __syncthreads()（MacaSpecialTag 恒为 false）。kStages==2 的 CpAsync 特化（NN/TN，half/int8）在 mainloop 以 threadIdx.x/256 分前/后半区线程，分别用 warp_mma 与 frontHalfMma/laterHalfMma，每半轮 gemm_k_iterations-=2，并用 arrive(64)+barrier 代替 cp_async_fence/wait。MultipleLdg 特化（int8/fp16/fp32 的 TN/NN/TT/NT 组合）用 __builtin_mxc_load_global_async128 先读到寄存器，再以 8/16-byte 两段写入 SMEM，prologue 发 arrive(64)、预取两 stage 后发 arrive(64+3)，内循环继续 arrive(64+3)，靠 GVM 计数而非 cp.async 组跟踪 3 笔在途 128-bit load。
- id: epilogue-wave64-and-direct-store
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mctlass-epilogue
  - mctlass-epilogue-exchange
  - mctlass-epilogue-threadmap
  - mctlass-epilogue-threadmap-32
  - mctlass-default-epilogue
  - mctlass-default-epilogue-interleaved
  - mctlass-epilogue-direct-store
  note: mcTlass/include/mctlass/epilogue/threadblock/epilogue.h 的 shfl_down_sync/shfl_up_sync 默认 width=64、mask 为 UINT64_MAX；对 half/Sm80 等累加器执行成对 4x4 shuffle 交换（shfl_down/up_sync(...,32) 后用 __lane_id()<32 写回）。mcTlass/include/mctlass/epilogue/threadblock/output_tile_thread_map.h 中 InterleavedOutputTileThreadMap/InterleavedConvOutputTileThreadMap 定义 kWarpSize=64（Delta=32*EPA，lane_idx*EPA），但同文件 OutputTileOptimalThreadMap 与 RowArrangement 仍写 kWarpSize=32，形成新旧两套线程图并存的混用边界。default_epilogue_tensor_op 用 Padding=MatrixShape<0,64/sizeof_bits<Acc*>*4>；interleaved 路径用 DefaultInterleavedThreadMapTensorOp + InterleavedPredicatedTileIterator。epilogue_direct_store 的 permA/permB 路径按 (base/64)*64 + 4*((base&63)&15) + (base&63)/16 重排 64 元素块并对 4x4 accumulator 对做转置。
- id: sparse-disabled-and-no-ex
  kind: code
  section: 源码证据（固定 HEAD）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mctlass-sparse-disabled
  - mctlass-device-sparse
  - mctlass-readme
  note: mcTlass/include/mctlass/arch/mma_sparse_sm80.h:51 以 #if 0 //mctlass not support sparse mma 整体关闭 MCTLASS_ARCH_SPARSE_MMA_SM80_SUPPORTED 与 __MACA_ARCH__ 下的 MCTLASS_ARCH_SPARSE_MMA_SM80_ENABLED；所有 SparseMma 特化的 operator() 主体都包在 #if defined(MCTLASS_ARCH_SPARSE_MMA_SM80_ENABLED) 内，故全部编译为空。mcTlass/include/mctlass/gemm/device/gemm_sparse.h 仍是可包含的设备 API（引用 mcTlass/include/mctlass/gemm/kernel/default_gemm_sparse.h），但没有可用 2:4 稀疏 MMA 指令。仓库根仅含 include/、mcTlass/README_MX.md、mcTlass/LICENSE.txt，mcTlass/README_MX.md 的模板树也只列 include/mctlass/*，不存在 mctlass_ex 头文件 或提取扩展库。
---

# mcTlass MACA 原生实现：cp.async、swizzle 与 epilogue

## 核心结论与范围

- 固定快照 `mcTlass@3d125cdd` 只含头文件库（`include/mctlass/`），是 CUTLASS 风格的模板集合；本卡的“MACA 原生”指其对 `__MACA_ARCH__` 的分支与手写 MACA 路径，而不是外形相似的 NVIDIA PTX 路径。跨仓编译器谓词见 [cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)，C500 资源见 [c500](../../../metax/hardware/guides/c500.md)。
- 第一条主线是 **cp.async 命名陷阱**：`mcTlass/include/mctlass/arch/memory_sm80.h:44-46` 在 `__MACA_ARCH__` 下把 `MACA_CP_ASYNC_ACTIVATED` 设为 0，注释直写 `//mctlass not support cp_async now`。因此 `CacheOperation::Always` / `Global` 的 `cp_async` 退化为同步 `*static_cast<AccessType*>(smem_ptr) = *static_cast<AccessType const*>(global_ptr)`，`cp_async_fence()`/`cp_async_wait()` 也是空操作（`mcTlass/include/mctlass/arch/memory_sm80.h:550-574`）。真正发异步的只有 `CacheOperation::Builtin`：它调用 extern `_vmov_cp_async`（`asm("llvm.mxc.cp.async.global.to.shared")`，`mcTlass/include/mctlass/arch/memory_sm80.h:51-53`）。
- 第二条主线是 **MultipleLdg 寄存器绕行**：对 stage=2 的多种 dtype/layout 组合，`MmaMultistage` 用 `__builtin_mxc_load_global_async128` 把 128-bit 全局 load 发到寄存器，再把寄存器两段写进 SMEM，并用 `__builtin_mxc_arrive(64 + 3)` 跟踪 3 笔在途 load；它需要 `MacaRowMajorTensorOpMultiplicandMultipleLdgCrosswise` / `MacaColumnMajor...` / `MacaRowMajorTensorOpMultiplicandCongruous4x4Perm` 等 MACA 布局配合。
- 第三条主线是 **wave-64 适配**：`gemm::warp::WarpSize<>::value` 从 32 改为 64（32 被注释，`mcTlass/include/mctlass/gemm/warp/mma.h:47-52`）；SMEM 布局 `TensorOpMultiplicand64` 的 stride 公式里把 `WarpSize(32)` 替换为 `64`；epilogue 新增 `kWarpSize=64` 的 interleaved 线程图与 `width=64` shuffle，但同一文件仍残留 `kWarpSize=32` 的 optimal 线程图。
- 第四条主线是 **能力审计**：2:4 稀疏在 `mcTlass/include/mctlass/arch/mma_sparse_sm80.h:51` 被 `#if 0` 整体禁用；仓库中不存在 `mctlass_ex 头文件` 或 `mctlass_ex` 子目录，`mctlass` 只提供公开模板库，没有上游扩展 GEMM 库的 MACA 版本。若需要分组 GEMM/W4A8 扩展，参考 [maca-contraction-gemm-moe-sparse-pipelines](maca-contraction-gemm-moe-sparse-pipelines.md) 中 mcoplib 自研路径与 [mcoplib-hgemm-gptq-awq-slot2-and-noatomic](mcoplib-hgemm-gptq-awq-slot2-and-noatomic.md)。
- 范围边界：以下结构/分支均为固定 HEAD 静态审计，未在 C500/C550/C600U 上编译或跑 GEMM 单测；不将 NVIDIA SM80 语义外推为 MACA 行为。

## 数学结构与 Shape-Regime 切换表

### cp.async 的四种 CacheOperation 在 MACA 下的行为

| `cp_async`/`zfill` 模板 | MACA_CP_ASYNC_ACTIVATED=0 时的实际代码 | 语义 | 调用点 |
|---|---|---|---|
| `cp_async<S, Always>`（`mcTlass/include/mctlass/arch/memory_sm80.h:133-411` 区域；`Global` 特化 `:379-411`） | 同步 `*smem = *gmem`（pred 为真）；zfill 写零 | 同步拷贝，无在途组，fence/wait 空操作 | generic `MmaMultistage`、2-stage CpAsync 特化 |
| `cp_async_zfill<S, Builtin>`（`:172-208`） | pred 真 → `_vmov_cp_async(smem,gmem,0,S)`；pred 假 → 局部 `zeros` 写 smem | 异步搬运 + 零填充（zfill 在 MACA 上必须走 Builtin 才异步） | stage-2 CpAsync 特化按 `SharedMemoryClear` 选择 |
| `cp_async<S, Builtin>`（`:417-450`） | 仍检查 `pred_guard`；真 → `_vmov_cp_async(...,0,S)` | 异步搬运；`Builtin,false` 特化（`:456-467`）无条件发 | `default_mma_core_sm80` 固定 `kCacheOpA/B=Builtin` |
| `cp_async<S, Global>` 的 `Always`/`Builtin` | Always 同步；Builtin 异步 | 同一模板枚举名在不同特化里语义不同，必须看第二个模板参数 | 防止误把 `Global` 当异步 |

- **`_vmov_cp_async` 约定**：`extern __device__ void _vmov_cp_async(int8_t* smem, int8_t* global, int32_t, int32_t) __asm("llvm.mxc.cp.async.global.to.shared")`（`mcTlass/include/mctlass/arch/memory_sm80.h:51-53`）。它接收的 smem 指针标为 `address_space(3)`、global 标为 `address_space(1)`；无内置 predicate 参数（第 3 个 int32 传 0、第 4 个传字节数），predicate 由调用点的 C++ `if (pred_guard)` 完成，故分支外的线程根本不发该指令。
- **反向依赖**：`cp_async_nan<16, CacheOperation::Global>` 在 `MACA_CP_ASYNC_ACTIVATED=0` 时直接 `MCTLASS_NOT_IMPLEMENTED()`（`mcTlass/include/mctlass/arch/memory_sm80.h:538-545`），因此任何依赖 OOB NaN 填充（如 dense 尾部）的模板实例在 MACA 不可用，应改用 Builtin zfill 或 predicate。

### 布局与 swizzle（数学映射）

- `TensorOpMultiplicand64<ElementSize, Crosswise>`（`mcTlass/include/mctlass/layout/tensor_op_multiplicand_sm75.h:223-389`）：
  - `kAccessSize=128`、`kElementsPerAccess=128/ElementSize`、`kTileShapeContiguous=128/(128/8)=8`；`kFactor=kTileShapeContiguous*kElementsPerAccess/kCrosswise`；
  - `kTileShapeStride = max(kTileShapeContiguous/kFactor, 64/kTileShapeContiguous)`。源码注释（`:266-273`）写的是 `WarpSize(32) / kTileShapeContiguous`，但表达式实际为 `64 / kTileShapeContiguous`——这是把 32-lane 模板几何改成 64-lane wave 的直接证据；
  - 2-bit/1-bit XOR swizzle（`:353-357`）：`permuted_vec_contiguous_within_partition = partition_contiguous_residual ^ (partition_strided_residual % 4)`；`permuted_partition_contiguous_within_tile = partition_contiguous_idx ^ (partition_strided_idx % 2)`；
  - 线性偏移 `(tile_contiguous_idx*TileShape::kContiguous + permuted_partition*PartitionShape::kContiguous + permuted_vec)*kElementsPerAccess + (coord.contiguous()%kElementsPerAccess) + element_strided * stride_[0] * kFactor`（`:363-372`）。这是双射的指令级 XOR swizzle（替代部分架构上的 LDS_TRANS 硬件转置；mcTlass 本身不定义 `MACA_ARCH_LDS_TRANS_ENABLED`）。
- MACA 专用视图族（均在 `mcTlass/include/mctlass/layout/tensor_op_multiplicand_sm75.h`）：
  - `MacaRowMajorTensorOpMultiplicandCpAsyncCrosswise` / `MacaColumnMajor...`（`:2058-2252`）：Base 为 `MacaTensorOpMultiplicandCrosswise`，行列视角互转；供 CpAsync stage-2 特化使用；
  - `MacaTensorOpMultiplicandMultipleLdgCrosswise` 及其 Row/ColumnMajor 包装（`:2254-2451`）：Base 为 `TensorOpMultiplicand64`，把 64-lane stride/swizzle 与多笔 128-bit register load 对齐；
  - `MacaTensorOpMultiplicandMultipleLdg64Crosswise` 系列（`:3160-3240`）：另一套按 64 元素块组织的 MultipleLdg 布局；
  - `MacaTensorOpMultiplicandCongruous4x4Perm`（`:2851-2920`）：Base 为 `MacaTensorOpMultiplicand`，4x4 置换的 congruous 布局，用于 NN/TT/NT 的另一操作数（与 `MacaRowMajorTensorOpMultiplicandMultipleLdgCrosswise` 等配对）。
- 布局选择由 `mcTlass/include/mctlass/gemm/threadblock/default_mma_core_sm80.h` 的偏特化决定：TN 16×16×(32/sizeof(ElementA)) 特化固定 `kCacheOpA/B=Builtin` 且 `SmemLayoutA=MacaRowMajorTensorOpMultiplicandCpAsyncCrosswise`、`SmemLayoutB=MacaColumnMajorTensorOpMultiplicandCpAsyncCrosswise`（`mcTlass/include/mctlass/gemm/threadblock/default_mma_core_sm80.h:3345-3410`）；NN stage-2 特化固定 `SmemLayoutA=MacaRowMajorTensorOpMultiplicandMultipleLdgCrosswise`、`SmemLayoutB=MacaRowMajorTensorOpMultiplicandCongruous4x4Perm`（`mcTlass/include/mctlass/gemm/threadblock/default_mma_core_sm80.h:3744-3804`）。`MmaMultistage` 的 2-stage 偏特化再以 `std::enable_if` 按这些布局与 `Shape::kK` 精确匹配启用（NN CpAsync：`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:2040-2109`；TN CpAsync：`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:2665-2731`；int8 NN MultipleLdg：`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:3303-3363`；fp16/fp32 多方向 MultipleLdg：`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:4055-4159`）。

### epilogue 线程图与 64 元素块置换

- `mcTlass/include/mctlass/epilogue/threadblock/output_tile_thread_map.h` 内并存两代线程图：
  - `InterleavedOutputTileThreadMap`（`mcTlass/include/mctlass/epilogue/threadblock/output_tile_thread_map.h:613-662`）：`kWarpSize=64`、`kWarpCount=Threads/64`、`Delta=PitchLinearShape<(kWarpSize/2)*kElementsPerAccess,1>`、`initial_offset` 用 `warp_idx=thread_idx/64`、`lane_idx=thread_idx%64`、lane 偏移 `lane_idx*kElementsPerAccess`；
  - `InterleavedConvOutputTileThreadMap`（`:674-724`）：`kWarpSize=64`、`Delta=MatrixShape<kWarpSize/8, 4*kElementsPerAccess>`、每 lane `(lane_idx/4, (lane_idx%4)*kElementsPerAccess)`；
  - 同文件 `OutputTileOptimalThreadMap`（`:286-294`）与 `RowArrangement`（`:191-266`）仍定义 `kWarpSize=32`；使用它们的新代码在 MACA 上会按 32-lane 划分 64-lane wave，需明确走 interleaved 或经测试的路径。
- `mcTlass/include/mctlass/epilogue/threadblock/epilogue.h` 层（`mcTlass/include/mctlass/epilogue/threadblock/epilogue.h:66-109`）：`shfl_down_sync/shfl_up_sync` 默认 `width=64`，`int32_t/float/half_t` 重载分别调用 `__shfl_*_sync`；模板泛型重载直接返回原值（无操作），若 accumulator 类型不在重载列表会出现静默不交换。`operator()` 在 `:239-269` 对 `int32_t&&WarpShape::kK>=64`、complex Sm80、float Sm80/Sm75 且 `kN>=64`、half Sm80 等条件执行配对交换：`x0=shfl_down_sync(UINT64_MAX,x_real,32)`、`z0=shfl_up_sync(UINT64_MAX,z_real,32)` 等，再以 `if (__lane_id() < 32)` 决定写回低/高 32 lane 的哪一半。`UINT64_MAX` 掩码覆盖 64 lane；若误用 32-bit `0xffffffff`，lanes 32–63 不参与交换，结果错位。
- `mcTlass/include/mctlass/epilogue/threadblock/default_epilogue_tensor_op.h` 的 `DefaultEpilogueTensorOp`（`mcTlass/include/mctlass/epilogue/threadblock/default_epilogue_tensor_op.h:358-392`）使用 `DefaultThreadMapTensorOp` → `CompactedThreadMap` → `DefaultIteratorsTensorOp`，并定义 `Padding = MatrixShape<0, 64 / sizeof_bits<ElementAccumulator>::value * 4>`（在 FP32 accumulator 下为 `MatrixShape<0,64>` 个元素？按 `64/32*4=8` 列填充；公式以源码为准）；`DefaultInterleavedEpilogue`（`:590-619`）走 `DefaultInterleavedThreadMapTensorOp` 与 `InterleavedPredicatedTileIterator`。
- `mcTlass/include/mctlass/epilogue/threadblock/epilogue_direct_store.h` 的 permB/permA 路径（`mcTlass/include/mctlass/epilogue/threadblock/epilogue_direct_store.h:700-783`）在写回前做 64 元素块重排：`offset_n = (nL_base / 64) * 64 + 4 * ((nL_base & 63) & 15) + (nL_base & 63) / 16`，`mL_stride` 在特定 `MacaColumnMajorTensorOpMultiplicandCongruous4x4Perm` 布局下同样用该 64-block 公式；accumulator 以 `PermType=Array<int,4>` 读 4 个 4×4 对并转置写入 `perm_dst` 再调用 output op。这是 MACA accumulator 物理布局的 epilogue 补偿，不能按普通行主序坐标理解。

## 硬件约束方程与单轮迭代时序

### MmaMultistage 的 arrive/barrier 协议（三条路径）

1. **通用阶段流水**（`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:56-180`，body `:333-670`）：prologue 逐 stage `cp_async` 后 `cp_async_fence()`（MACA 下空操作），随后 `__builtin_mxc_arrive(64); __builtin_mxc_barrier();`（`:464-468`）。主循环 `warp_mma_k` 循环里每步先加载下一 warp tile、做 MMA，再发下一组拷贝；当 `warp_mma_k+2==kWarpGemmIterations` 时推进 stage 指针，并在 `kCacheOpA==Builtin && kCacheOpB==Builtin` 时发 `__builtin_mxc_arrive(64*64 + 128*10); __builtin_mxc_barrier();`，否则 `__syncthreads()`（`:595-614`）；每轮末再发 `__builtin_mxc_arrive(64);`（`:644-652`）。数值 `64`/`64*64+128*10` 是 MACA arrive 指令的 GVM/BSM 计数编码（对应 `mcoplib/op/vllm/quantization/gptq/Hgemm_common.cuh` 的 `64+num` 与 `4096+128*num` 约定），不是线程数。
2. **CpAsync stage=2 特化**（NN：`:2040-2109`；TN：`:2665-2731`；`kStages=2` 硬编码）：mainloop 以 `if (threadIdx.x / 256 == 0) … else …` 分成前/后半区线程（`:2534`、`:2585`），前半区直接调 `warp_mma`，后半区在每次 MMA 前后切 `frontHalfMma`/`laterHalfMma`（`:2597-2611`、`:2621-2637`），每轮 `gemm_k_iterations -= 2`；两半区各用 `__builtin_mxc_arrive(64); __builtin_mxc_barrier();` 在 stage 推进点同步（`:2537-2538`、`:2560-2561`、`:2588-2589`、`:2613-2614`）。`threadIdx.x/256` 切分要求 block 至少 512 线程（8 waves，即 2×4 waves 并由两半区分别处理 stage 0/1），与单 stage 4-wave 的 256 线程路径不同。
3. **MultipleLdg stage=2 特化**（int8 NN：`:3303-3363`；多方向 fp16/fp32：`:4055-4159`；Ldg64：`:4758+`）：prologue 先 `copy_tiles_and_advance_2register_A_/B_` 把数据经 `__builtin_mxc_load_global_async128` 读进 `v4i smem_register_*` 数组（`:3552-3564`、`:3585-3599`），再 `__builtin_mxc_arrive(64)` 并 `copy_tiles_and_advance_2share_*` 写入 SMEM（`:3567-3583`、`:3602-3618`），接着推进 iterator 预取下一 stage 寄存器并 `__builtin_mxc_barrier()`（`:3692-3703`）；加载 warp fragments 后再发 `__builtin_mxc_arrive(64)`（`:3718`），预取两轮后发 `__builtin_mxc_arrive(64 + 3)`（`:3765`），内循环以 `GVM_ARRIVE_CNT(0)`/`arrive(64+3)` 维持流水（`:3823`、`:3848`、`:3876`、`:3942`、`:3968`、`:3989`）。FP16 版对应 `:4488`、`:4545`、`:4569`、`:4595`、`:4661`、`:4686`、`:4707`。
   - `cross_offset_A_/B_` 在构造函数里按 `bid = lane_idx & 7; group_id = (lane_idx >> 3) & 3; cross_target = bid ^ group_id; cross_offset_ = cross_target - bid` 计算，以配合 XOR swizzle 的跨块偏移（`:3480-3486`）；`register_offset_l/r` 由 `(threadIdx.x/32)%2` 与 `(threadIdx.x/8)%2` 决定 1/-1，用于把 16-byte 寄存器拆成两段 8-byte 存到 SMEM 的正确半区（`:3487-3497`）。

### SMEM 与带宽预算方程（静态估算）

- 对通用 `MmaMultistage`，每 stage 的 SMEM 字节为 `Shape::kM*Shape::kK*sizeof(ElementA) + Shape::kK*Shape::kN*sizeof(ElementB)`（`MmaBase` 的 SharedStorage 由 `SmemLayoutA/B` 的 `capacity` 决定）；`kStages=2` 时 Stage 0/1 各一份。CpAsync 特化 `AsyncCopyIterationsPerStageA = IteratorA::ThreadMap::Iterations::kCount`、`kSrcBytesA = sizeof_bits<ElementA>*ThreadMap::kElementsPerAccess/IteratorA::kAccessesPerVector/8`（`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:142-159`），每线程每 stage 发 `AsyncCopyIterationsPerStage* kAccessesPerVector` 次 `cp_async`/`_vmov_cp_async`。
- MultipleLdg 特化寄存器预算：`v4i smem_register_A_[AsyncCopyIterationsPerStageA * kAccessesPerVector]`、`smem_register_B_[...]`，并在 prologue 后额外声明 4 组（`smem_register_A_1..4`、`B_1..4`，`:3741-3751`）≈ 每线程 `5*(iterA*accA + iterB*accB)*4` 个 32-bit 寄存器；这是用寄存器换掉 cp.async 的在途队列。
- `OutputTileThreadMap` 的 epilogue 每线程访问宽度由 `ElementsPerAccess` 与 `ElementsPerAccess*ElementSize` 决定；`Padding` 为 `MatrixShape<0, 64/sizeof_bits<Acc>*4>`（FP32 acc 时 8 个元素宽的列填充），用于打散 epilogue SMEM 行 bank。

## Trick 五问速记

| Trick | 省什么 | 代价 | 适用与反例 |
|---|---|---|---|
| `CacheOperation::Builtin` → `_vmov_cp_async` | 绕开 `MACA_CP_ASYNC_ACTIVATED=0` 的同步退路，真正走 MACA 异步 global→shared | Builtin 只在 16B、特定特化里可用；`cp_async_nan` 未实现；仍要手动 arrive/barrier 而非 fence/wait | 适用于 default_mma_core_sm80 的 TN/stage-2 布局；用 Always/Global 会静默变同步，性能假象 |
| MultipleLdg (`__builtin_mxc_load_global_async128` + `arrive(64+3)`) | 不依赖 cp.async 硬件队列，用寄存器预取 128-bit 并两段写 SMEM；支持 int8/fp16/fp32 多方向 | 额外 5 组 v4i 寄存器（压力大）；需 `MultipleLdg*Crosswise`/`Congruous4x4Perm` 与 cross_offset/register_offset 精确后续；`arrive(64+3)` 计数写错会导致提前覆盖或死等 | 适用于 2-stage 且布局匹配；非匹配布局退回 generic MmaMultistage 的 Builtin/sync 路径 |
| `TensorOpMultiplicand64` XOR swizzle + 64 stride | 无 padding 打散 bank（swizzle 是双射）；64/kTileShapeContiguous 适配 wave 64 | 坐标变换复杂、调试时需要 inverse；注释仍写 WarpSize 32 容易误导 | 适用于 SMEM 面板；跨 ElementSize/Crosswise 需核对 `kFactor`、`PartitionShape`；非 64-lane 目标或旧注释不能照搬 |
| `InterleavedOutputTileThreadMap kWarpSize=64` + `shfl width=64` | 与 C500 64-lane wave 对齐的 coalesced 64B-line 输出与 half 累加器配对交换 | 同文件仍有 kWarpSize=32 的 optimal 线程图；32-bit mask 会漏 lanes 32–63；泛型 shfl 重载是空操作 | 适用于 interleaved epilogue；使用 Optimal/RowArrangement 或自定义 accumulator 类型时须显式验证 |
| `epilogue_direct_store` 64-block 置换 | 直接按 MACA accumulator 物理块布局写回，省去共享内存 epilogue 往返 | 公式 `(base/64)*64 + 4*((base&63)&15) + (base&63)/16` 仅对匹配的 Congruous4x4Perm 布局成立 | 适用于 permA/permB（LayoutA/B 匹配 `MacaColumnMajorTensorOpMultiplicandCongruous4x4Perm`）时；其他布局 `offset_m=mL_base` 直写 |

## 源码证据（固定 HEAD）

| 仓库 @ SHA | 文件与行号 | 证明内容 |
|---|---|---|
| mcTlass `3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d` | `mcTlass/include/mctlass/arch/memory_sm80.h:44-53` | `MACA_CP_ASYNC_ACTIVATED 0` 注释；`_vmov_cp_async` extern 与 `llvm.mxc.cp.async.global.to.shared` |
| 同上 | `mcTlass/include/mctlass/arch/memory_sm80.h:172-208` | `cp_async_zfill<Builtin>`：pred 真 `_vmov_cp_async`、假写零 |
| 同上 | `mcTlass/include/mctlass/arch/memory_sm80.h:379-411` | `cp_async<Global>` 在 MACA 下同步拷贝 |
| 同上 | `mcTlass/include/mctlass/arch/memory_sm80.h:413-467` | `cp_async<Builtin>` 与 `Builtin,false` 发 `_vmov_cp_async` |
| 同上 | `mcTlass/include/mctlass/arch/memory_sm80.h:538-574` | `cp_async_nan` 未实现；`cp_async_fence/wait` 在 MACA 下为空 |
| 同上 | `mcTlass/include/mctlass/gemm/warp/mma.h:47-52` | `WarpSize<>::value = 64`（32 被注释） |
| 同上 | `mcTlass/include/mctlass/layout/tensor_op_multiplicand_sm75.h:223-389` | `TensorOpMultiplicand64` 常量、`64/kTileShapeContiguous`、2-bit/1-bit XOR swizzle |
| 同上 | `mcTlass/include/mctlass/layout/tensor_op_multiplicand_sm75.h:2058-2252` | `MacaRowMajorTensorOpMultiplicandCpAsyncCrosswise、MacaColumnMajorTensorOpMultiplicandCpAsyncCrosswise` |
| 同上 | `mcTlass/include/mctlass/layout/tensor_op_multiplicand_sm75.h:2254-2451` | `Maca*MultipleLdgCrosswise` 家族 |
| 同上 | `mcTlass/include/mctlass/layout/tensor_op_multiplicand_sm75.h:2851-2920` | `MacaTensorOpMultiplicandCongruous4x4Perm` |
| 同上 | `mcTlass/include/mctlass/layout/tensor_op_multiplicand_sm75.h:3160-3240` | `MacaTensorOpMultiplicandMultipleLdg64Crosswise` |
| 同上 | `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:56-180` | 通用 `MmaMultistage` 模板、`kSrcBytesA/B`、`Detail` |
| 同上 | `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:464-468` | prologue `__builtin_mxc_arrive(64)` + barrier |
| 同上 | `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:595-614` | 双 Builtin 的 `arrive(64*64+128*10)` 与 else `__syncthreads()` |
| 同上 | `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:2040-2109` | NN stage=2 CpAsync 特化条件 |
| 同上 | `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:2531-2646` | stage=2 mainloop：`threadIdx.x/256` 双半区、frontHalf/laterHalfMma、arrive(64) |
| 同上 | `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:2665-2731` | TN stage=2 CpAsync 特化条件 |
| 同上 | `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:3303-3766` | int8 MultipleLdg 条件、`cross_offset_/register_offset`、`load_global_async128`、`arrive(64+3)` |
| 同上 | `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:4055-4465` | fp16/fp32 多方向 MultipleLdg 特化与 load/arrive 模板 |
| 同上 | `mcTlass/include/mctlass/gemm/threadblock/default_mma_core_sm80.h:3345-3410` | TN 16×16 特化强制 `kCacheOp=Builtin` 与 CpAsyncCrosswise SMEM 布局 |
| 同上 | `mcTlass/include/mctlass/gemm/threadblock/default_mma_core_sm80.h:3744-3804` | NN stage-2 特化 MultipleLdgCrosswise + Congruous4x4Perm |
| 同上 | `mcTlass/include/mctlass/epilogue/threadblock/epilogue.h:66-109` | shfl width=64 与类型重载（泛型为空操作） |
| 同上 | `mcTlass/include/mctlass/epilogue/threadblock/epilogue.h:239-269` | 配对 shuffle 交换与 `__lane_id()<32` 半区写回 |
| 同上 | `mcTlass/include/mctlass/epilogue/threadblock/output_tile_thread_map.h:613-724` | `Interleaved*ThreadMap` kWarpSize=64 |
| 同上 | `mcTlass/include/mctlass/epilogue/threadblock/output_tile_thread_map.h:286-294` | `OutputTileOptimalThreadMap` kWarpSize=32 |
| 同上 | `mcTlass/include/mctlass/epilogue/threadblock/default_epilogue_tensor_op.h:358-392` | `DefaultEpilogueTensorOp`、Padding、Epilogue 组装 |
| 同上 | `mcTlass/include/mctlass/epilogue/threadblock/default_epilogue_tensor_op.h:590-619` | Interleaved epilogue 线程图/迭代器 |
| 同上 | `mcTlass/include/mctlass/epilogue/threadblock/epilogue_direct_store.h:700-783` | permB 64-stride 偏移公式与 4×4 转置 |
| 同上 | `mcTlass/include/mctlass/arch/mma_sparse_sm80.h:48-57` | `#if 0 //mctlass not support sparse mma` 关闭 sparse 宏 |
| 同上 | `mcTlass/include/mctlass/gemm/device/gemm_sparse.h:31-47` | sparse device API 仍存在（但底层指令被禁用） |
| 同上 | `mcTlass/README_MX.md:20-42` | 模板树仅 include/mctlass/*，无 mctlass_ex 头文件 |

## 未决问题与验证边界

- 未编译验证：C500/C550/C600U 下各 MmaMultistage 偏特化是否全部可实例化、`_vmov_cp_async` 的 `address_space` 标注在 mxcc 当前版本是否接受、`arrive(64*64 + 128*10)` 常量是否与运行时硬件 BSM/GVM 计数宽度匹配，均需目标机编译/单测。
- `TensorOpMultiplicand64` 注释 `WarpSize(32)` 与代码 `64` 不一致，可能影响依赖注释的二次开发；建议以 `64/kTileShapeContiguous` 实际表达式为准，并在 C550（无独立验证）上确认 wave 行为。
- `mcTlass/include/mctlass/epilogue/threadblock/epilogue.h` 泛型 `shfl_*_sync` 重载直接返回 `var`：若 `ElementAccumulator` 为 `bfloat16_t` 或自定义类型，配对交换会静默跳过；固定 HEAD 未列出 bf16 重载，需检查实际实例是否触发该分支。
- `mctlass_ex 头文件`/扩展 GEMM 库在本仓不存在：上游常见的 W4A8/分组 GEMM 扩展接口不能从本快照解析；若需求是分组/MoE GEMM，请改查 mcoplib 原生路径而非假设 mcTlass 提供。
- 2:4 稀疏：`mcTlass/include/mctlass/gemm/device/gemm_sparse.h` 可编译包含，但 `mcTlass/include/mctlass/arch/mma_sparse_sm80.h` 的全部 `SparseMma::operator()` 在 `#if 0` 下为空，调用得到未定义/零结果（不是报错）；不要把 `mcTlass/include/mctlass/gemm/device/gemm_sparse.h` 的存在当作 MACA 支持稀疏 MMA 的证据。
