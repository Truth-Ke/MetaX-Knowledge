---
type: Example
title: mcTlass 稠密 GEMM、Split-K Parallel、Universal 与 StreamK 实例：形状参数、workspace 与 initialize 调用序列
description: 基于固定 mcTlass 快照与 McFlashInfer vendored mcTlass 的可核对实例：device::Gemm、GemmSplitKParallel、GemmUniversal/GemmUniversalBase 与 StreamK 的模板形状、Alignment、kStages、EpilogueOutputOp、workspace 尺寸公式、can_implement/initialize/run 调用序列，以及 McFlashInfer/mcoplib/vLLM-metax 消费方的真实参数。
tags:
- task.implementation
- task.lookup
- topic.operators
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: src-mctlass-gemm
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm.h#L169-L520
  locator: include/mctlass/gemm/device/gemm.h
  role: implementation
- key: src-mctlass-splitk
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm_splitk_parallel.h#L64-L410
  locator: include/mctlass/gemm/device/gemm_splitk_parallel.h
  role: implementation
- key: src-mctlass-universal
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm_universal.h#L64-L410
  locator: include/mctlass/gemm/device/gemm_universal.h
  role: implementation
- key: src-mctlass-base
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm_universal_base.h#L103-L392
  locator: include/mctlass/gemm/device/gemm_universal_base.h
  role: implementation
- key: src-mctlass-gemm-common
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/gemm.h#L404-L410
  locator: include/mctlass/gemm/gemm.h
  role: header
- key: src-mctlass-default-cfg
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/default_gemm_configuration.h#L73-L247
  locator: include/mctlass/gemm/device/default_gemm_configuration.h
  role: reference
- key: src-mctlass-grouped
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/base_grouped.h#L145-L435
  locator: include/mctlass/gemm/device/base_grouped.h
  role: implementation
- key: src-mcflashinfer-streamk
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/mctlass/gemm/device/gemm_universal_streamk_with_broadcast.h#L66-L150
  locator: 3rdparty/mcTlass/include/mctlass/gemm/device/gemm_universal_streamk_with_broadcast.h
  role: implementation
- key: src-mcflashinfer-streamk-kernel
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/mctlass/gemm/kernel/gemm_universal_streamk.h#L60-L460
  locator: 3rdparty/mcTlass/include/mctlass/gemm/kernel/gemm_universal_streamk.h
  role: implementation
- key: src-mcflashinfer-streamk-default
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/mctlass/gemm/kernel/default_gemm_streamk_with_broadcast.h#L103-L138
  locator: 3rdparty/mcTlass/include/mctlass/gemm/kernel/default_gemm_streamk_with_broadcast.h
  role: implementation
- key: src-mcflashinfer-group-gemm
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/gemm/group_gemm.cuh#L39-L110
  locator: include/flashinfer/gemm/group_gemm.cuh
  role: example
- key: src-mcoplib-moe
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/moe_fused_w4a16_cuda.cu#L50-L116
  locator: op/sglang/csrc/moe/moe_fused_w4a16_cuda.cu
  role: example
- key: src-vllm-scaledmm
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cu#L14-L160
  locator: csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cu
  role: example
- key: src-vllm-scaledmm-entry
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_entry.cu#L28-L175
  locator: csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_entry.cu
  role: example
aliases:
- mctlass dense splitk example
- GemmSplitKParallel walkthrough
- mctlass GemmUniversal example
- mctlass streamk example
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: gemm-device-template-and-args
  kind: code
  section: device::Gemm：模板参数、Alignment 与调用序列
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-mctlass-gemm
  - src-mctlass-default-cfg
  locator: mcTlass/include/mctlass/gemm/device/gemm.h:169-520
  note: device::Gemm 模板接收 ElementA/ElementB/ElementC、LayoutA/B/C、ElementAccumulator、OperatorClass、ArchTag、ThreadblockShape、WarpShape、InstructionShape、EpilogueOutputOp、SwizzleThreadBlock、NumStages 与 AlignmentA/B；kSplitKSerial 为真且 split_k_slices>1 时 workspace 为 sizeof(int)*tiles_m*tiles_n；initialize 在 split-K 模式下用 mcMemsetAsync 清零信号量并在 smem_size>=64KiB 时设置 MaxDynamicSharedMemorySize。
- id: splitk-two-stage-workspace
  kind: code
  section: GemmSplitKParallel：两段式归约与 workspace 尺寸
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-mctlass-splitk
  locator: mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:176-410
  note: GemmSplitKParallel 默认使用 GemmSplitKHorizontalThreadblockSwizzle、ReduceAdd/Convert 与 ReduceSplitK<MatrixShape<4,32*EpilogueOutputOp::kCount>>；workspace 为 sizeof(Accumulator)*M*N*grid_shape.k()，initialize 要求 workspace 非空并按 RowMajor lda=N、partition_stride=M*N 设置 GEMM 与 reduction 参数，run 依次 launch GEMM 与 reduction 两个 kernel。
- id: universal-base-modes-and-grid
  kind: code
  section: GemmUniversal/GemmUniversalBase：模式、网格与动态共享内存
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-mctlass-universal
  - src-mctlass-base
  - src-mctlass-gemm-common
  locator: mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:103-392
  note: GemmUniversalMode 区分 kGemm/kGemmSplitKParallel/kBatched/kArray/kInvalid；get_grid_shape_ 以 kAlignK=128/sizeof_bits 对齐 K 后按 batch_count 向上取整；kGemmSplitKParallel workspace 为 sizeof(ElementC)*batch_stride_D*grid.k()，kGemm 且 grid.k()>1 为 sizeof(int)*grid.m()*grid.n()；initialize 只在 kGemm 模式对信号量 mcMemsetAsync，smem_size>=64KiB 时调用 mcFuncSetAttribute 设置 MaxDynamicSharedMemorySize。
- id: streamk-vendored-workspace
  kind: code
  section: StreamK：vendored mcTlass 的 tile 拆分与 barrier/partials workspace
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-mcflashinfer-streamk
  - src-mcflashinfer-streamk-kernel
  - src-mcflashinfer-streamk-default
  locator: McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/kernel/gemm_universal_streamk.h:118-460
  note: 固定 mcTlass 快照本身不含 StreamK 设备头；McFlashInfer 3rdparty 中 vendored mcTlass 以 GemmUniversalStreamkWithBroadcast/GemmUniversalBase 复用 kernel 参数，Arguments 默认 avail_sms=-1、以 batch_count 表示 tile 拆分因子，Params 持有 barrier_workspace 与 partials_workspace 并在 get_workspace_size/init_workspace 计算，default_gemm_streamk_with_broadcast 将 epilogue 替换为 GemmStreamkWithFusedEpilogue。
- id: consumer-instances
  kind: code
  section: 真实消费者实例：McFlashInfer Grouped、mcoplib MoE 与 vLLM W8A8
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-mcflashinfer-group-gemm
  - src-mcoplib-moe
  - src-vllm-scaledmm
  - src-vllm-scaledmm-entry
  locator: McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-110
  note: McFlashInfer group_gemm 用 DISPATCH_SMEM_CONFIG 按 smem_limit_per_sm>=147968 选 kStages=4 否则 2，并实例化 128x128x32 Threadblock、64x64x32 Warp、16x8x16 Instruction、LinearCombination<DType,8,float,float>；mcoplib moe_fused_w4a16 用 ArchTag Sm80 的 mctlassMoeGemm 与 kGemm；vLLM-metax scaled_mm_c2x 用 int8 A/B、ScaleAvBv/ScaleAvBvBias、mctlass_op(arguments,nullptr,stream)，entry 层检查 16B 对齐。
- id: parameter-selection-and-failures
  kind: declaration
  section: 参数选择与失败模式
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-mctlass-gemm
  - src-mctlass-splitk
  - src-mctlass-grouped
  locator: mcTlass/include/mctlass/gemm/device/gemm.h:360-451
  note: kSplitKSerial=false 时传 split_k_slices>1 返回 kErrorInvalidProblem；split-K/Universal 模式缺 workspace 返回 kErrorWorkspaceNull；GemmSplitKParallel::can_implement 仍是 TODO 直接 kSuccess，形状合法性必须在消费方自行保证；BaseGrouped 用 maximum_active_blocks 在 64KiB 阈值上查询共享内存属性后计算线程块数。
gaps:
- 固定 mcTlass 快照不含 mctlass_ex.h、maca_gemm_grouped.h、maca_masked_grouped_gemm_adapter.h；mcoplib 与 vLLM-metax 调用的 mctlassMoeGemm/mctlassGemmScale 等封装内部默认模板无法在本快照核对。
- 固定 mcTlass 快照没有 StreamK 设备实现，StreamK 结论仅来自 McFlashInfer/3rdparty/mcTlass vendored 副本，版本与公开 mcTlass 是否同步未证实。
- 本文未记录任何实测性能或硬件测试结果；所有形状与门禁均为源码级声明，未经独立复核。
---

## 范围与证据边界

本卡是 `mcTlass` 稠密 GEMM 族的**源码级实例索引**，不是性能基准：所有参数、workspace 公式和调用序列均取自固定快照，未上机验证。覆盖四条设备路径：

- `mctlass::gemm::device::Gemm`（支持串行 split-K 信号量模式），见 `mcTlass/include/mctlass/gemm/device/gemm.h:169-520`。
- `mctlass::gemm::device::GemmSplitKParallel`（GEMM + 独立归约两段式），见 `mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:64-410`。
- `mctlass::gemm::device::GemmUniversal` 与 `GemmUniversalBase`（kGemm / kGemmSplitKParallel / kBatched / kArray 模式），见 `mcTlass/include/mctlass/gemm/device/gemm_universal.h:64-410` 与 `mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:103-392`。
- StreamK：仅存在于 `McFlashInfer/3rdparty/mcTlass` vendored 副本，见 `McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/device/gemm_universal_streamk_with_broadcast.h:66-150` 与 `McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/kernel/gemm_universal_streamk.h:118-460`；公开 `mcTlass` 固定快照不含此实现，是明确的版本缺口。

形状约定与默认配置来自 `mcTlass/include/mctlass/gemm/device/default_gemm_configuration.h:73-247`：Simt 默认 128x128x8（Threadblock）/32x64x8（Warp）/1x1x1（Instruction）、2 stages、Alignment=1；TensorOp Sm70 默认 128x256x32、64x64x32、8x8x4、Alignment 取 128 bits/sizeof；Sm75 为 16x8x8；int8 Sm75 为 128x256x64、64x64x64、8x8x16 且默认 `LinearCombinationClamp`。

## device::Gemm：模板参数、Alignment 与调用序列

模板参数顺序可在 `mcTlass/include/mctlass/gemm/device/gemm.h:169-233` 核对：`ElementA/ElementB`、`LayoutA/LayoutB`、`ElementC`、`ElementAccumulator`、`OperatorClass`、`ArchTag`、`ThreadblockShape`、`WarpShape`、`InstructionShape`、`EpilogueOutputOp`、`SwizzleThreadBlock`、`NumStages`、`AlignmentA/AlignmentB`；类内 `kSplitKSerial` 决定是否编译串行 split-K 路径（`mcTlass/include/mctlass/gemm/device/gemm.h:233-259`）。

`Arguments` 构造器默认 `split_k_slices=1`，字段包括 A/B/C/D 指针、M/N/K、`lda/ldb/ldc/ldd`、`alpha/beta`、`split_k_slices`、`batch_count` 等（`mcTlass/include/mctlass/gemm/device/gemm.h:292-355`）。标准调用序列如下：

1. 填 `Arguments`，必要时调用 `can_implement(arguments)`（`mcTlass/include/mctlass/gemm/device/gemm.h:360-374`）；若 `kSplitKSerial` 为假但 `split_k_slices>1`，返回 `kErrorInvalidProblem`。
2. 对串行 split-K，用 `get_workspace_size(arguments)` 取 `sizeof(int) * tiled_shape.m() * tiled_shape.n()` 字节（`mcTlass/include/mctlass/gemm/device/gemm.h:382-399`），仅当 `kSplitKSerial && split_k_slices>1` 非零。
3. `initialize(arguments, workspace, stream)`（`mcTlass/include/mctlass/gemm/device/gemm.h:403-451`）：split-K 模式下若 `workspace == nullptr` 返回 `kErrorWorkspaceNull`；否则在 `mcTlass/include/mctlass/gemm/device/gemm.h:421` 调用 `mcMemsetAsync(workspace, 0, workspace_bytes, stream)` 清零信号量。`run` 时若 `smem_size >= (64 << 10)` 调用 `mcFuncSetAttribute(..., MaxDynamicSharedMemorySize)` 再 launch（`mcTlass/include/mctlass/gemm/device/gemm.h:473-500`）。
4. `update(arguments, workspace, stream)` 更新共享内存分配与信号量，随后 `run(stream)` 或 `operator()(arguments, workspace, stream)`（`mcTlass/include/mctlass/gemm/device/gemm.h:454-520`）。

## GemmSplitKParallel：两段式归约与 workspace 尺寸

`GemmSplitKParallel` 的默认模板组合在 `mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:64-190`：默认 `GemmSplitKHorizontalThreadblockSwizzle`、`ReduceAdd`、`Convert`，以及归约配置 `ReduceSplitK<MatrixShape<4, 32*EpilogueOutputOp::kCount>>`（`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:176-181`）。

- `Arguments` 在 `mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:187-240`；`can_implement` 仍是 TODO 桩，直接返回 `kSuccess`（`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:252-257`），因此越界检查必须由调用方完成。
- `get_workspace_size` 返回 `sizeof(Accumulator) * M * N * grid_shape.k()`（`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:260-272`）。
- `initialize` 明确要求 workspace 非空；按 RowMajor 设 `lda = N`，`partition_stride = M * N`，分别填充 GEMM 与 reduction 参数（`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:274-318`）。
- `run` 先 launch GEMM kernel，再按 `ReduceSplitK` 配置 launch reduction kernel（`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:337-387`）。

语义边界：这是**额外的第二 kernel**，因此相比串行 split-K 增加一次 launch 与一次全局读写；列主序有单独特化（`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:450-624`）。

## GemmUniversal/GemmUniversalBase：模式、网格与动态共享内存

`GemmUniversalMode` 枚举定义在 `mcTlass/include/mctlass/gemm/gemm.h:404-410`：`kGemm`、`kGemmSplitKParallel`、`kBatched`、`kArray`、`kInvalid`。`GemmUniversal` 继承 `GemmUniversalBase<DefaultGemmUniversal...>`，列主序特化会在 `to_underlying_arguments` 交换 A/B 与布局（`mcTlass/include/mctlass/gemm/device/gemm_universal.h:64-181`，列主序在 `mcTlass/include/mctlass/gemm/device/gemm_universal.h:218-410`）。

- `get_grid_shape_`：以 `kAlignK = 128 / sizeof_bits` 对齐 K，并按 `batch_count` 向上取整（`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:103-130`）。
- Workspace：`kGemmSplitKParallel` 为 `sizeof(ElementC) * batch_stride_D * grid.k()`（`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:159-186`）；`kGemm` 且 `grid.k() > 1` 时为 `sizeof(int) * grid.m() * grid.n()`；另有 extra workspace 相加（`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:159-186`）。
- `maximum_active_blocks`：当 `smem_size <= 64 << 10` 时走 occupancy 查询；否则先查询 0 再以 `min(max_active_blocks, smem_capacity / smem_size)` 截断（`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:210-273`）。
- `initialize` 只在 `kGemm` 模式对 workspace 执行 `mcMemsetAsync`（`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:281-338`），并在 `smem_size >= 64 << 10` 时调用 `mcFuncSetAttribute` 设置 `MaxDynamicSharedMemorySize`（`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:327-330`）；`run` 在 `mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:357-392`。

## StreamK：vendored mcTlass 的 tile 拆分与 barrier/partials workspace

公开 `mcTlass` 固定快照没有 StreamK 的头文件；可核对实现位于 McFlashInfer 的 `3rdparty/mcTlass`：

- 设备封装 `GemmUniversalStreamkWithBroadcast` 继承 `GemmUniversalBase`，默认 epilogue 为 `LinearCombinationBiasElementwise`（`McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/device/gemm_universal_streamk_with_broadcast.h:66-150`，`can_implement`/`get_workspace_size` 在 `McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/device/gemm_universal_streamk_with_broadcast.h:319-330`）。
- kernel `GemmUniversalStreamk` 定义 `kWorkspaceBytesPerBlock` 与 `BlockStripedReduce`（`McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/kernel/gemm_universal_streamk.h:60-110`）；`Arguments` 默认 `avail_sms=-1`，用 `batch_count` 表示 tile 拆分因子（`McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/kernel/gemm_universal_streamk.h:118-248`）。
- `Params` 持有 `barrier_workspace` 与 `partials_workspace`（`McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/kernel/gemm_universal_streamk.h:252-460`），`get_workspace_size` 在 `McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/kernel/gemm_universal_streamk.h:371-376`，`init_workspace` 在 `McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/kernel/gemm_universal_streamk.h:382-425`，网格维度在 `McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/kernel/gemm_universal_streamk.h:450-453`，tile work 分配在 `McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/kernel/gemm_universal_streamk.h:705-760`。
- 默认 kernel 组合 `default_gemm_streamk_with_broadcast` 把 epilogue 换成 `GemmStreamkWithFusedEpilogue`（`McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/kernel/default_gemm_streamk_with_broadcast.h:103-138`）。

## 真实消费者实例：McFlashInfer Grouped、mcoplib MoE 与 vLLM W8A8

### McFlashInfer Grouped GEMM

`DISPATCH_SMEM_CONFIG` 以 `smem_limit_per_sm >= 147968` 选择 `NUM_STAGES=4`，否则 2（`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-46`）。`CutlassSegmentGEMMRun` 实例化 `DefaultGemmGrouped`：Threadblock 128x128x32、Warp 64x64x32、Instruction 16x8x16、`LinearCombination<DType, 8, float, float>`、`GemmBatchedIdentityThreadblockSwizzle`，并以 `threadblock_count=4` 初始化（`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:48-110`）。对应的 host 入口在 `McFlashInfer/csrc/group_gemm.cu:16-40`。

### mcoplib MoE（W4A16）

`op/sglang/csrc/moe/moe_fused_w4a16_cuda.cu` 使用 `ArchTag Sm80` 的 `mctlassMoeGemm`，以 `moe::OpType::kGemm` 运行（`mcoplib/op/sglang/csrc/moe/moe_fused_w4a16_cuda.cu:50-116`）。同目录的 int8 grouped 路径与 Scale/Azp 细节见同目录卡 `mctlass-grouped-and-w8a8-scaled-gemm-example.md` 与 `mcoplib/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:16-79`。

### vLLM-metax W8A8 scaled_mm

`csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cu` 用 int8 A/B（Row/Col Major）、half 或 bf16 输出、`ElementAccumulator=int32`、`ElementCompute=float`、`ArchTag Sm80` 的 `mctlassGemmScale`，支持 `ScaleAvBv` 与 `ScaleAvBvBias`（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cu:14-160`）；azp 变体在 `vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cu:162-324`。设备端入口直接把 `arguments` 与 `nullptr` workspace 传给 `mctlass_op`（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cu:58-75`）。entry 层检查还包括 16B 对齐与 azp 形状/stride 约束（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_entry.cu:111-175`）。

## 参数选择与失败模式

| 维度 | 源码级取值 | 依据 |
| --- | --- | --- |
| Threadblock/Warp/Instruction | Simt 128x128x8 / 32x64x8 / 1x1x1；TensorOp Sm70 128x256x32 / 64x64x32 / 8x8x4；Sm75 16x8x8；int8 Sm75 128x256x64 / 64x64x64 / 8x8x16 | `mcTlass/include/mctlass/gemm/device/default_gemm_configuration.h:73-247` |
| Alignment | TensorOp 取 `128 / sizeof_bits`；Simt 为 1 | `mcTlass/include/mctlass/gemm/device/default_gemm_configuration.h:160-184` |
| kStages | McFlashInfer grouped 按 `smem_limit_per_sm >= 147968` 取 4 或 2 | `McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-46` |
| 串行 split-K workspace | `sizeof(int) * tiled_m * tiled_n`，仅 `kSplitKSerial && split_k_slices>1` | `mcTlass/include/mctlass/gemm/device/gemm.h:382-399` |
| 并行 split-K workspace | `sizeof(Accumulator) * M * N * grid_k` | `mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:260-272` |
| Universal split-K workspace | `sizeof(ElementC) * batch_stride_D * grid_k` | `mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:159-186` |
| 动态共享内存 | `smem_size >= 64 << 10` 时设置 `MaxDynamicSharedMemorySize` | `mcTlass/include/mctlass/gemm/device/gemm.h:473-500`；`mcTlass/include/mctlass/gemm/device/gemm_universal_base.h:327-330` |

常见失败模式：

- **传了 `split_k_slices>1` 但未启用 `kSplitKSerial`**：`device::Gemm::can_implement` 返回 `kErrorInvalidProblem`（`mcTlass/include/mctlass/gemm/device/gemm.h:360-374`）。
- **workspace 为空**：串行 split-K 的 `initialize` 返回 `kErrorWorkspaceNull`（`mcTlass/include/mctlass/gemm/device/gemm.h:403-451`）；`GemmSplitKParallel::initialize` 同样要求 workspace（`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:274-318`）。
- **误信 `GemmSplitKParallel::can_implement`**：该函数是 TODO 桩，任何非法 M/N/K 或对齐都可能通过（`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:252-257`）。
- **grouped 线程块数**：`BaseGrouped` 依赖 `maximum_active_blocks` 在 64KiB 边界查询属性，再求 `sufficient` 与 `sort_problems`（`mcTlass/include/mctlass/gemm/device/base_grouped.h:212-345`）。
- **共享内存属性未设置**：动态共享内存超过 64KiB 时若跳过 `mcFuncSetAttribute`，launch 会违反共享内存限制；相关调用点已列于上表。

## 未决条件

- 固定 mcTlass 快照不含 `include/mctlass_ex.h` 及 `maca_*.h` 系列封装头；mcoplib 与 vLLM-metax 通过它们调用 `mctlassMoeGemm`、`mctlassGemmScale` 等符号，其内部默认模板与 `can_implement` 策略无法在现有来源内确认。
- 公开 mcTlass 快照是否计划合入 StreamK（目前只见于 McFlashInfer vendored 副本）没有来源证据。
- 本卡未验证任何 C500/C550/C600-U 上的实测吞吐、寄存器占用或数值误差；`platforms` 标注只表示上述设备头与消费方代码存在于对应平台可用的仓库快照中，不代表已在每一平台上运行。
- 关联阅读：`../../shared/operators/dense-gemm.md`、`../../shared/optimizations/mctlass-maca-mma-atoms-splitk-streamk-and-grouped-gemm.md`。
