---
type: Optimization
title: mcTlass 优化意图到模板旋钮的映射（public 2.20.2 核实版）
description: 把向量化、swizzle、tile、stage、流水线、epilogue、split-K、持久调度、占用率与 launch swizzle 意图映射到 mcTlass 模板参数/头文件位置；区分本地可核实的公开快照与仅旧 Wiki 记录的 SDK-only 路径。
tags:
- task.optimization
- task.integration
- topic.compilation
- topic.operators
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/mctlass-optimization-map.md
  locator: wiki/techniques/mctlass-optimization-map.md
- key: mctlass-copy
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm.h#L159-L220
  locator: include/mctlass/gemm/device/gemm.h#L159-L220, L358-L365, L382-L400
- key: mctlass-mma-base
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_base.h#L110-L153
  locator: include/mctlass/gemm/threadblock/mma_base.h#L63-L75, L110-L153
- key: mctlass-mma-multistage
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L54-L93
  locator: include/mctlass/gemm/threadblock/mma_multistage.h#L54-L93, L165-L178, L244-L315, L335-L410, L472-L491, L601-L637
- key: mctlass-memory
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L43-L52
  locator: include/mctlass/arch/memory_sm80.h#L43-L52, L379-L470, L552-L580
- key: mctlass-config
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/default_gemm_configuration.h#L160-L174
  locator: include/mctlass/gemm/device/default_gemm_configuration.h#L160-L174, L227-L247
- key: mctlass-swizzle
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/threadblock_swizzle.h#L111-L198
  locator: include/mctlass/gemm/threadblock/threadblock_swizzle.h#L111-L198
- key: mctlass-universal
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm_universal_base.h#L103-L125
  locator: include/mctlass/gemm/device/gemm_universal_base.h#L103-L125, L210-L275
- key: mctlass-kernel
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/kernel/gemm.h#L302-L373
  locator: include/mctlass/gemm/kernel/gemm.h#L302-L373
- key: mctlass-grouped
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/kernel/gemm_grouped.h#L350-L477
  locator: include/mctlass/gemm/kernel/gemm_grouped.h#L350-L477; include/mctlass/gemm/device/base_grouped.h
- key: mctlass-splitk
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm_splitk_parallel.h#L1-L40
  locator: include/mctlass/gemm/device/gemm_splitk_parallel.h; include/mctlass/gemm/kernel/gemm_splitk_parallel.h; include/mctlass/reduction/kernel/reduce_split_k.h#L151
- key: repo-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md
  locator: sources/repos/mctlass/README_MX.md
- key: sdk-env
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md
  locator: sources/sdk/3.8.2.6/environment.md
aliases:
- technique-mctlass-optimization-map
- maca
- mctlass
- mctlass-base
- optimization-guide
- template-programming
- device-gemm
- threadblock-mma
- multistage
- epilogue
- layout
- split-k
- persistent-kernels
- tile-scheduling
- occupancy-tuning
- register-budgeting
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- pipeline-stalls
- shared-memory-pressure
- low-occupancy
- register-pressure
- low-throughput
- wave-tail
claims:
- id: public-knob-layers
  kind: code
  section: 两棵树与证据状态
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mctlass-copy
  - mctlass-mma-base
  - mctlass-mma-multistage
  - mctlass-config
  - mctlass-swizzle
  - mctlass-universal
  - repo-readme
  locator: include/mctlass/gemm/device/gemm.h#L159-L220; mma_base.h#L110-L153; mma_multistage.h#L54-L93; default_gemm_configuration.h#L160-L174; threadblock_swizzle.h#L111-L198; gemm_universal_base.h#L103-L125
  note: 本地公开 mcTlass 3d125cdd 快照可直接核对 device::Gemm 模板参数（EpilogueOutputOp、ThreadblockSwizzle、Stages、AlignmentA/B、SplitKSerial）、MmaBase 的 kStages/ShapeA/ShapeB、MmaMultistage 签名与 stage 边界、默认配置（Sm70 128x256x32/K=2/stages=2/align=128-bit，Sm75 int8 128x256x64）、threadblock rasterization swizzle 及 GemmUniversalBase 的 grid/workspace 逻辑。旧 Wiki 记录的 SDK-only /opt/maca 头在本环境不存在，未复核。
- id: public-async-gate
  kind: code
  section: 6. 异步拷贝：public 树实测
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mctlass-memory
  - mctlass-mma-multistage
  locator: include/mctlass/arch/memory_sm80.h#L43-L52, L379-L470, L552-L580; mma_multistage.h#L601-L607
  note: 公开 3d125cdd 的 memory_sm80.h 在 __MACA_ARCH__ 下定义 MACA_CP_ASYNC_ACTIVATED 0；cp_async_fence/wait 在 gate 为 0 时为空；cp_async Global 分支在 gate 关时同步拷贝，Builtin 分支则调用 _vmov_cp_async（public-only 声明 L52）；MmaMultistage 在 Builtin+Builtin 时走 __builtin_mxc_arrive(64*64+128*10)+__builtin_mxc_barrier，否则（非 MacaSpecialTag）__syncthreads。public 树没有 SDK 的 per-shape MACA 头，不能将 public 行为等同于 SDK 3.8.2.6。
- id: splitk-persistent
  kind: code
  section: 8. Split-K
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mctlass-copy
  - mctlass-kernel
  - mctlass-grouped
  - mctlass-splitk
  locator: include/mctlass/gemm/device/gemm.h#L358-L365, L382-L400; kernel/gemm.h#L302-L373; gemm_grouped.h#L350-L477; include/mctlass/gemm/device/gemm_splitk_parallel.h
  note: public 3d125cdd 中 device::Gemm 在 !SplitKSerial 且 split_k_slices>1 返回 kErrorInvalidProblem，serial 模式使用 kernel/gemm.h 的 per-tile semaphore 与 set_k_partition；公开树提供 GemmSplitKParallel 与 ReduceSplitK；GemmUniversalBase 按 batch_count 做 kAlignK 对齐、以 swizzled grid 派生 workspace；gemm_grouped.h 用 problem_visitor.next_tile()/advance(gridDim.x) 做 persistent tile 循环。本地无 stream-K 符号证据（旧 Wiki 检索）；未构建或运行这些路径。
- id: legacy-sdk-notes
  kind: doc
  section: SDK-only 路径的旧记录（未本地复核）
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - old-wiki
  - sdk-env
  locator: wiki/techniques/mctlass-optimization-map.md; sources/sdk/3.8.2.6/environment.md
  note: 旧 Wiki 记录 SDK 3.8.2.6 的 MacaMmaMultistage 主模板 operator() 为空、per-shape body 硬编码 stages/线程/布局、MacaDefaultMma 硬编码 Global cache-op、maca_default_mma 只匹配精确 tuple、serial split-K semaphore 在 Maca kernel::GemmUniversal 被注释、maximum_active_blocks 用 smem_size=8、MACA 占用 104 AP 与 split-K heuristic 1/2/3 等。本环境 /opt/maca 不存在，这些条目仅作为待 SDK 环境复核的旧来源记录，不作已证源码事实。
gaps: []
---
# mcTlass 优化意图到模板旋钮的映射（public 2.20.2 核实版）

这张卡面向必须把“想做的优化”落到 mcTlass Base（C++ 模板库）某个模板参数或头文件位置的作者。它不重讲优化机制，而是给出：意图 → 编译期旋钮 → 消费位置 → 设错时的失败模式。每条断言都标明是本地公开快照核实，还是旧 Wiki 的 SDK-only 记录。

## 两棵树与证据状态

旧 Wiki 维护两个树标签：

- **P**：公开 mcTlass 快照 `3d125cdd`（branch 2.20.2，README/MX 2.10）。本仓 `practice-mctlass-3d125cdd` 快照可直接用固定 git commit 核对，覆盖 396 个头文件，**没有** `cute/` 目录（见 mctlass 指南卡）。
- **S**：旧 Wiki 所说的已安装 SDK 3.8.2.6 中 `/opt/maca/include/mctlass`（MCTLASS 2.10.0）。**本环境不存在 `/opt/maca`**，因此本文不再声称 S 的行号或行为已逐行验证；S-only 条目集中在“SDK-only 路径的旧记录”一节，明确标记未复核。

本地可核实的 public `3d125cdd` 关键坐标：

| 层 | 符号 | 坐标（public 3d125cdd） | 作用 |
|---|---|---|---|
| Device 入口 | `device::Gemm` | `gemm/device/gemm.h:159-220` | `EpilogueOutputOp_`、`ThreadblockSwizzle_`、`Stages`、`AlignmentA/B`、`SplitKSerial`、shape 三元组全部从这里进入 |
| 默认配置 | `DefaultGemmConfiguration` | `gemm/device/default_gemm_configuration.h:160-174, 227-247` | Sm70 TensorOp：`128x256x32` / `64x64x32` / `8x8x4`、`kStages=2`、alignment=128-bit；Sm75 int8：`128x256x64` / `64x64x64` / `8x8x16`、`kStages=2` |
| TB 基类 | `MmaBase` | `gemm/threadblock/mma_base.h:110-153` | `kStages`、`WarpCount`、`kWarpGemmIterations`、共享内存 `ShapeA/ShapeB` |
| TB 主循环 | `MmaMultistage` | `gemm/threadblock/mma_multistage.h:54-93` | 带 `Stages` 的通用多 stage 循环；另有固定 2-stage `MmaPipelined` 与 1-stage `MmaSingleStage` |
| 异步拷贝 | `cp_async` / fence / wait | `arch/memory_sm80.h:43-52, 379-470, 552-580` | MACA gate 与 Builtin/Global 分支 |
| Split-K | `GemmSplitKParallel`、`ReduceSplitK` | `gemm/device/gemm_splitk_parallel.h`、`reduction/kernel/reduce_split_k.h:151` | 跨 CTA 切 K + 独立归约 |
| 分组持久循环 | `problem_visitor.next_tile()` | `gemm/kernel/gemm_grouped.h:350,477` | fixed resident grid 循环认领 tile |
| 占用查询 | `maximum_active_blocks` | `gemm/device/gemm_universal_base.h:210-275` | `mcOccupancyMaxActiveBlocksPerMultiprocessor` + shared 上限核算 |

**证据状态约定**（沿用旧卡）：**header-verified** 表示在本仓公开快照中直接读到参数与调用点；**source-reported** 表示来自旧 Wiki/指南，未本地复测；本卡没有实测 benchmark 行。

## 优化意图到旋钮映射

### 1. 向量化全局/共享访问

- `AlignmentA/B` 是**元素个数**，不是字节数；public 默认配置取 `128 / sizeof_bits<Element>::value`（`default_gemm_configuration.h:168,235`）。16 B 访问对 half 是 8 元素、对 int8 是 16 元素。
- `AccessType = Array<Element, Alignment>` 最终落入访问迭代器；对齐值是 thread map `kElementsPerAccess` 的整除约束（旧 Wiki 所记 `predicated_tile_access_iterator.h` 静态断言未在本轮本地快照复核）。
- 失败条件：Alignment 过大/不整除会编译失败；基址或行步长不满足对齐时，public `device::Gemm` 的 `can_implement` 会拒绝（旧 Wiki 所记 `kernel/gemm.h:154-200`，本轮未逐行复核）或读到错误字。设备端动态对齐前缀/尾部处理见 [vectorized-loads](vectorized-loads.md)。

### 2. Swizzled 共享内存布局

- public 模板提供 `Congruous` 与 `Crosswise` 等 layout（`layout/tensor_op_multiplicand_sm75.h`；旧 Wiki 给出 `MacaRowMajorTensorOpMultiplicandCpAsyncCrosswise` 等 MACA 命名布局及 `Crosswise = Shape::kK` 约定）。
- 关键规则：写（copy）与读（warp fragment iterator）必须使用**同一布局类型**；`Crosswise` 的第二个参数是 K tile 大小，改 K 会改变 swizzle 与 stage pitch。
- 失败条件：布局不一致会在合法字节上读到错误偏移，静默错误答案；旧 Wiki 还记录 `MmaMultistage` 的 `cross_offset_` 只对精确的特定 layout 类型非零，同族别名可能丢失补偿。shared-memory XOR swizzle 与 `threadblock_swizzle.h` 的块级 rasterization swizzle 不是同一层，见 [swizzling](swizzling.md)。

### 3. Threadblock / warp / instruction tile 形状

- `ThreadblockShape_`、`WarpShape_`、`InstructionShape_` 三者决定 `WarpCount`、每 block 线程数（`64 * WarpCount::kCount`）与每个 CTA 的 K partitions。
- 硬约束（`mma_base.h:110-132`）：`kWarpGemmIterations = WarpGemm::kK / MmaShape::kK`，必须 `> 1` 且为偶数，否则 `static_assert`；`WarpShape::kK == InstructionShape::kK` 会触发。
- 更大的 K tile 摊薄 stage barrier，但增加每 stage 共享内存；更多 warp 增加延迟隐藏，直到寄存器/共享内存受限。

### 4. Stage 数与双缓冲

- `Stages` 进入 `MmaMultistage<..., Stages, ...>`（`mma_multistage.h:54-93` 的 `Stages` 参数），并决定 `MmaBase::kStages`。
- 共享内存算术语义（本地 public 证实，`mma_base.h:146-153`）：单 stage 操作数约 `(kM*kK + kK*kN) * sizeof(Element)` 字节，乘 `Stages`；整体还受 epilogue 共享存储与两者 union 取 max 约束（旧 Wiki 所记 `kernel/gemm.h:140-142` 未逐行复核）。
- 例子：`128x128x32` half、2 stage 需 `(128*32+32*128)*2B*2 = 32768 B`；4 stage 为 65536 B，已占满 C500 64 KiB 共享内存（`128x128x64` 4 stage 为 128 KiB）。该算术是推导，不是测量。
- 失败条件：Stage 过预算时 public 通用路径没有尺寸静态断言，可能在 launch 阶段失败；固定 2-stage 的 factory 与通用 any-Stage factory 选择不同主循环类（`MmaPipelined` vs `MmaMultistage`，旧 Wiki 记录，未逐行复核）。
- 注意结合 [double-buffering](double-buffering.md) 的 MACA gate 实际限制：在 public MACA 的 `Global` 同步路径上增加 stage 只增加内存和 barrier。

### 5. 软件流水线与预取顺序

- public `MmaMultistage` 核心结构可在本地读到：`WarpLoadedFragment[2]` 与 `WarpTransformedFragment[2]`（`mma_multistage.h:472-475`）、copy 循环 `copy_tiles_and_advance`（`:244-315` 调 `cp_async<kSrcBytesA,kCacheOpA>` 于 `:271`）、prologue `kStages - 1`（`:335`）、stage 边界分支（`:601-607`）、ring 回绕按 `kStages*kPartitionsK*kWarpGemmIterations` 回退（`:618-637`）。
- `SharedMemoryClearOption`（`:54-93` 模板参数，默认 `kNone`）控制越界是否用 zfill 或谓词。
- 失败条件：当拷贝是同步路径时，stage 数增加不产生重叠；barrier 与 arrive 计数按 specialization 变化，错配会挂起或竞争。旧 Wiki 记录的 `maca_mma_multistage` S5/S6/S8 仅在特定 `kWarpGemmIterations` 启用的行为未本地复核。

### 6. 异步拷贝：public 树实测

本地 public `arch/memory_sm80.h` 明确显示：

```cpp
#if defined(__MACA_ARCH__) //mctlass not support cp_async now
  #define MACA_CP_ASYNC_ACTIVATED 0
#endif
extern __device__ void
_vmov_cp_async(__attribute__((address_space (3)))int8_t *, __attribute__((address_space (1)))int8_t *, int32_t, int32_t)
 __asm("llvm.mxc.cp.async.global.to.shared");
```

- `cp_async<SizeInBytes, Global>`（`L379-`）在 gate 为 0 时是同步拷贝；`cp_async<..., Builtin>`（`L417-`）在 gate 为 0 时调用 public-only 的 `_vmov_cp_async`（`L445`；另有 `Builtin,false` 在 `L456-470`，以及 `zfill` 变体）。
- `cp_async_fence()` 与 `cp_async_wait<N>()`（`L552-580`）在 `MACA_CP_ASYNC_ACTIVATED==0` 时函数体为空。
- `MmaMultistage` 仅当 `CacheOperation::Builtin == kCacheOpA && ... == kCacheOpB` 时用 `__builtin_mxc_arrive(64*64 + 128*10); __builtin_mxc_barrier();`，否则在 `!MacaSpecialTag` 时 `__syncthreads()`（`mma_multistage.h:601-607`）。
- 失败条件：把 `Global/Always` 当作异步重叠是错误前提；`Builtin` 对 4/8/16 B 与匹配布局有要求（旧 Wiki 记 `memory_sm80.h` 断言）。SDK 3.8.2.6 是否没有 `_vmov_cp_async` 或是否有独立 builtin lowerings，本环境无法验证，见下节。

### 7. Epilogue 融合与缩放

- `EpilogueOutputOp_` 是 `device::Gemm` 模板参数，public 默认来自 `DefaultGemmConfiguration` 的 `LinearCombination` / `LinearCombinationClamp`。
- 旧 Wiki 记录的要点（SDK 头未本地复核）：`LinearCombination<ElementOutput,Count,Acc,Compute,Scale,Round>` 第 5 参数是 Scale 不是 Round；`Count` 必须匹配 store 宽度与指针对齐，增大提高 epilogue 寄存器；`set_k_partition` 强制 serial split-K 的 beta=1；`MacaLinearCombinationScale` 的 `ElementOutput` 别名有 TODO 风险，真实输出类型在后续参数；scale 枚举是十进制编码，任意整数可能静默选错组合。public 树有对应基础 functor，但 MACA 扩展类型不在 public 快照中。
- 跨 tile 归约不能放进逐线程 epilogue，应使用 split-K。参见 [epilogue-fusion](epilogue-fusion.md)。

### 8. Split-K

**先区分两个概念**：`Policy::kPartitionsK`（`mma_base.h:63-75`，由 `WarpCount::kK` 得到）在**同一 CTA 内**跨 warp 切 K；`split_k_slices` 在**跨 CTA** 切 K，需要 workspace 和归约/stage 同步。

public `3d125cdd` 已核实：

- `device::Gemm`：`!kSplitKSerial && args.split_k_slices > 1` 返回 `Status::kErrorInvalidProblem`（`gemm/device/gemm.h:358-365`）；serial 模式需要 `sizeof(int)*tiled_m*tiled_n` workspace（`:382-400`）。
- `kernel/gemm.h:302-373`：serial split-K 通过 `Semaphore semaphore(params.semaphore + block_idx, thread_idx)` 做 fetch/wait/release，并调用 `output_op.set_k_partition(...)`；非 serial 路径没有该同步。
- `gemm/device/gemm_splitk_parallel.h` 与 `reduction/kernel/reduce_split_k.h:151` 提供并行 partial buffer 路线。
- `GemmUniversalBase::get_grid_shape_`（`gemm_universal_base.h:103-125`）在 `kGemm`/`kGemmSplitKParallel` 下按 `batch_count` 计算 K 分区并按 `kAlignK` 向上对齐；`batch_count==0` 会触发除零（0 分区无定义）。K tail 未按对齐/谓词处理会越界。
- 失败条件：MxN 已铺满 AP 时 split-K 增加流量与 combine；Serial 模式需语义匹配；旧 Wiki 记录 SDK 的 `kernel::GemmUniversal` MACA specialization 注释掉了 semaphore fetch/wait/release，因此不能在未复核该 SDK 源码前假设其 serial split-K 已同步。参见 [split-k](split-k.md)。

### 9. 持久与分组调度

- **mcTlass 无 stream-K**（旧 Wiki 检索结论；本地 public 快照未见 stream-K 符号）。公开树里的持久调度是 grouped-GEMM 的 problem-visitor 循环：`gemm/kernel/gemm_grouped.h:350` `while (problem_visitor.next_tile())`，`:477` `advance(gridDim.x)`；设备侧 `base_grouped.h` 按 `threadblock_count` 与 occupancy 上限构造 grid（旧 Wiki 定位，本轮未逐行复核）。
- 失败条件：常驻 grid 不得超过实际可驻留容量，且不能依赖非驻留 CTA 的进度；host pre-flight grid 与 kernel 实际 grid 必须一致。公开 `GemmUniversalBase` 的 grid/workspace 来自 swizzle 后的 tile shape（`get_workspace_size`/`get_grid_shape_`），custom swizzle 会同时改变二者。
- SDK 的 `kApNum=104` 分块、128x128 block remap 与 `MacaGemmUniversalBase` 自建 grid 忽略 swizzle grid 等旧 Wiki 记录未本地复核。参见 [persistent-kernels](persistent-kernels.md)、[load-balancing](load-balancing.md)。

### 10. 寄存器与占用率

- 结构杠杆：每 block 线程数来自 `WarpCount`；warp shape 决定每线程 accumulator/fragment 大小；epilogue `Count` 改变输出 fragment 与 store 宽度；`MmaMultistage` 固定保留两组 loaded + 两组 transformed fragment（`mma_multistage.h:472-475`）。
- 本地 public `GemmUniversalBase::maximum_active_blocks`（`gemm_universal_base.h:210-275`）用 `sizeof(GemmKernel::SharedStorage)` 调 `mcOccupancyMaxActiveBlocksPerMultiprocessor`；当 `smem_size > 64 KiB` 时先按 smem=0 查询再用设备 `sharedMemPerMultiprocessor / smem_size` 取 min。若 `SharedStorage` 未反映真实静态共享内存（旧 Wiki 指 SDK MACA 路径用 `smem_size=8` 且 per-shape 用静态 `__shared__`），公开查询结果会高估占用率；该 SDK 行为未本地复核。
- 旧 Wiki 检索称 mcTlass 头没有 `__launch_bounds__`，故约束来自结构而非属性；未在本轮重跑全树检索。参见 [register-budgeting](register-budgeting.md)、[occupancy-tuning](occupancy-tuning.md)。

### 11. Launch swizzle（块级 rasterization）

本地 public `threadblock_swizzle.h:111-198` 显示 `GemmIdentityThreadblockSwizzle`：

- `get_grid_shape`：`tile = 1 << get_log_tile(tiled_shape)`，grid = `(tiled_m * tile, ceil(tiled_n / tile), tiled_k)`；`get_log_tile` 在 `N>=8 && n>=6` 返回 3、`N>=4 && n>=3` 返回 2、`N>=2 && n>=2` 返回 1，否则 0；`get_tile_offset` 由 `block_idx_x >> log_tile`、`(block_idx_y << log_tile) + (block_idx_x & (tile-1))` 还原 m/n 逻辑 tile。
- 默认 `N=1` 恒返回 0，设置更大 `N` 在 n tile 不足时无效。自定义 swizzle 必须成对实现 `get_grid_shape` 与 `get_tile_offset`，否则会跳过或重叠 tile；它只改变 tile 发射顺序与 L2 局部性，不改变算术。参见 [persistent-kernels](persistent-kernels.md)。

## SDK-only 路径的旧记录（未本地复核）

以下条目来自旧 Wiki `wiki/techniques/mctlass-optimization-map.md`，其原始证据是当时机器上的 `/opt/maca/include/mctlass`（SDK 3.8.2.6）；本仓当前没有该目录，无法验证行号、版本字节一致性或是否仍成立。保留它们作为到 SDK 环境复核的清单，**不得**当成本地源码结论引用：

- `MacaMmaMultistage` 主模板 `operator()` 为空、未匹配到 per-shape body 时静默不计算；`MacaMmaTensorOp::operator()` 为空。
- per-shape `MacaMmaMultistage` 硬编码 `kStages`（如 i8 TN 16x32x256 用 2、TT 32x64x128 用 4）与 `kThreadNum=256`、`kWaveSize=64`，模板 `Stages`/`WarpShape`/`Policy` 可能被忽略；只接受精确 tile/dtype/layout tuple。
- `MacaDefaultMma` 硬编码 `CacheOperation::Global`；`MacaMmaMultistage` 无 cache-op 参数，body 直接发 `__builtin_mxc_ldg_b{32,64,128}_bsm_predicator`。
- SDK `memory_sm80.h` gate 关闭时 `Builtin` 走 builtin lowerings、`Global/Always` 是同步 `*smem = *global`；`arrive_gvmcnt`/`arrive_bsmcnt` 宏与 `maca_memory.h` barrier 是另一套。
- SDK 的 split-K heuristic（`kC500ApNum=104`、`kMinSplitSize=tile_k*stages*2`、按 AP 利用率选 1/2/3 splits）与 64/256 线程 reduce；serial split-K semaphore 在 MACA `kernel::GemmUniversal` 被注释。
- SDK `MacaGemmUniversalBase` 与 `MacaGemm` 的 smem/occupancy 桩（`smem_size=8`）、静态 `__shared__`、按 104 AP 的 M chunking 与 `kernel/maca_gemm_universal.h` 的自建 grid。
- SDK 独有 epilogue 扩展、`mctlassEx` 枚举与 `frontend_op/` 选择器，以及 public/SDK 头文件字节差异表。

## 编译不变量与失败模式

- 元素/layout/tile/stage/epilogue 都是编译期选择，这一层没有运行时 dtype dispatch。
- `PartitionsK`（CTA 内）与 `split_k_slices`（跨 CTA）不同；`AlignmentA/B` 是元素数。
- public `device::Gemm` 要求输出 layout 为 RowMajor 或 AffineRankN<2>（旧 Wiki 定位 `kernel/default_gemm.h:194-196`，未逐行复核）。
- public MACA 上 `MACA_CP_ASYNC_ACTIVATED==0`：fence/wait 为空，`Global` 同步；`Builtin` 的 `_vmov_cp_async` 与 asynchronous 语义是否真异步需在目标架构验证，不能只凭名字。
- **静默失败清单**：布局错配读取错位；stage 过预算在 launch/静态 smem 报错；barrier/arrive 计数错配挂起或竞争；未匹配 per-shape SDK body（旧记录）可静默无计算；serial split-K 在未同步 SDK 路径上竞态（旧记录）。

## 作者顺序与验证

1. 明确构建树：public 2.20.2 快照（本卡已核实）还是外部 SDK 3.8.2.6（需另取头文件复核）。
2. 固定 tile 三元组，检查 `kWarpGemmIterations > 1` 且偶数；SDK per-shape 路径需确认精确 body 存在。
3. 用 `mma_base.h:146-153` 算 stage 共享内存，加上 epilogue 与 union 约束，确认不超过目标平台共享内存预算（C500 64 KiB / C600 128 KiB 需按实际配置）。
4. 按 dtype 设置 AlignmentA/B（元素数），验证指针对齐与行 stride 整除。
5. 使 copy 与 warp iterator 共用同一 swizzled/unswizzled 布局类型；确认 copy op 与架构 gate。
6. 选择 epilogue functor 与 `Count`；最后才考虑 split-K 或 persistent 调度及其 workspace/grid 合同。
7. 编译并运行最小 GEMM 正确性检查（含 M/N/K 边界、对齐失败路径、输出 canary）后，才测量优化收益；本卡旧 Wiki 无实测行，不引用来源报告的通用加速比。

## 参考与旧链接

- 旧 Wiki 页面：[mctlass-optimization-map](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/mctlass-optimization-map.md)（`technique-mctlass-optimization-map`）
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`；前置条件：编辑 mcTlass Base 实例化而非 TileLang/mcTriton，明确 public 2.20.2 或 SDK 3.8.2.6，能查看实例化后的 Mma/Epilogue 类型；旧 `evidence_basis` 声称逐行读自 SDK 3.8.2.6 头，本仓仅复核 public 部分。
- 相关卡：[vectorized-loads](vectorized-loads.md)、[swizzling](swizzling.md)、[shared-memory-tiling](shared-memory-tiling.md)、[double-buffering](double-buffering.md)、[software-pipeline](software-pipeline.md)、[async-copy-maca](async-copy-maca.md)、[epilogue-fusion](epilogue-fusion.md)、[split-k](split-k.md)、[persistent-kernels](persistent-kernels.md)、[load-balancing](load-balancing.md)、[register-budgeting](register-budgeting.md)、[occupancy-tuning](occupancy-tuning.md)
- 旧链接（MC 教程/API 卡）：`api-mctlass-device-gemm`、`api-mctlass-threadblock-mma`、`api-mctlass-layout`、`api-mctlass-epilogue`、`api-mctlass-authoring-guide`、`api-mctlass-example-dense-gemm`（见 `kernel/mctlass/apis/`）；[mctlass 指南](../guides/mctlass.md)
- 旧来源：`sdk-maca-3-8-2-6`、`repo-mctlass-readme-mx`、`commit-mctlass-3d125cdd2ae2`、`doc-metax-gemm-optimization`、`doc-metax-kernel-optimization`、`doc-metax-c500-architecture`

## 旧链接保留

- [api-mctlass-device-gemm](../../mctlass/apis/mctlass-device-gemm.md)
- [api-mctlass-threadblock-mma](../../mctlass/apis/mctlass-threadblock-mma.md)
- [api-mctlass-layout](../../mctlass/apis/mctlass-layout.md)
- [api-mctlass-epilogue](../../mctlass/apis/mctlass-epilogue.md)
- [api-mctlass-authoring-guide](../../mctlass/apis/mctlass-authoring-guide.md)
- [api-mctlass-example-dense-gemm](../../mctlass/apis/mctlass-example-dense-gemm.md)
