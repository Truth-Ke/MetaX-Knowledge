---
type: Guide
title: 'gpuBenchmark 与 maca-samples 微基准方法论：C500 标定常数、计时口径与样例惯用法'
description: '固定源码 gpuBenchmark@c036397f 与 maca-samples@e6de14cc 的微基准测量协议：common.mk 宏开关、cudaDeviceQuery CoreFrequency=1125 硬编码、d2d-memcpy num_blocks=208=2×104 AP、global_load_full_block/single_block、gemmEx/fft1D_512/cuThomasBatch/attention 用例与验证阈值、maca-samples API 惯用法，以及死 sink 守卫、未锁频与 C600-U 迁移陷阱；status draft，仅源码核验，未在硬件复跑。'
tags:
- task.lookup
- task.validation
- topic.hardware
- topic.performance
- topic.tooling
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: gpubench-arch-macro
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/utils/cudaDeviceQuery.h#L9-L15
  locator: utils/cudaDeviceQuery.h
  role: header
- key: gpubench-device-props
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/utils/cudaDeviceQuery.h#L39-L91
  locator: utils/cudaDeviceQuery.h
  role: implementation
- key: gpubench-common-mk
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/common.mk#L6-L28
  locator: benchmarks/common.mk
  role: constraint
- key: gpubench-timer
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/utils/gpu_timer.h#L44-L78
  locator: utils/gpu_timer.h
  role: implementation
- key: gpubench-config
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/utils/benchmark_config.h#L4-L6
  locator: utils/benchmark_config.h
  role: constraint
- key: gpubench-mem-full-kernel
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Memory/global_load_full_block/main.cu#L12-L32
  locator: benchmarks/Memory/global_load_full_block/main.cu
  role: implementation
- key: gpubench-mem-full-main
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Memory/global_load_full_block/main.cu#L34-L79
  locator: benchmarks/Memory/global_load_full_block/main.cu
  role: implementation
- key: gpubench-mem-single
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Memory/global_load_single_block/main.cu#L11-L76
  locator: benchmarks/Memory/global_load_single_block/main.cu
  role: implementation
- key: gpubench-d2d-kernel
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Memory/d2d-memcpy/main.cu#L12-L44
  locator: benchmarks/Memory/d2d-memcpy/main.cu
  role: implementation
- key: gpubench-d2d-main
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Memory/d2d-memcpy/main.cu#L46-L92
  locator: benchmarks/Memory/d2d-memcpy/main.cu
  role: implementation
- key: gpubench-gemmex
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/gemmEx/main.cu#L26-L130
  locator: benchmarks/Compute/gemmEx/main.cu
  role: implementation
- key: gpubench-gemmex-verify
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/gemmEx/main.cu#L179-L281
  locator: benchmarks/Compute/gemmEx/main.cu
  role: evidence
- key: gpubench-gemmex-utils
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/gemmEx/utils.h#L7-L29
  locator: benchmarks/Compute/gemmEx/utils.h
  role: implementation
- key: gpubench-fft
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/fft/fft1D_512.h#L1-L65
  locator: benchmarks/Compute/fft/fft1D_512.h
  role: implementation
- key: gpubench-fft-main
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/fft/main.cu#L161-L211
  locator: benchmarks/Compute/fft/main.cu
  role: implementation
- key: gpubench-thomas-kernel
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/thomas/cuThomasBatch.cu#L70-L96
  locator: benchmarks/Compute/thomas/cuThomasBatch.cu
  role: implementation
- key: gpubench-thomas-main
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/thomas/main.cu#L124-L178
  locator: benchmarks/Compute/thomas/main.cu
  role: implementation
- key: gpubench-attn-kernel
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Op/attention/main.cu#L12-L46
  locator: benchmarks/Op/attention/main.cu
  role: example
- key: gpubench-attn-main
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Op/attention/main.cu#L79-L138
  locator: benchmarks/Op/attention/main.cu
  role: implementation
- key: gpubench-cases
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/tools/bench_cases.yaml#L1-L228
  locator: tools/bench_cases.yaml
  role: reference
- key: maca-shared
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/sharedMemory/sharedMemory.cpp#L30-L160
  locator: 0_Introduction/sharedMemory/sharedMemory.cpp
  role: example
- key: maca-vectoradd
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd/vectorAdd.cpp#L47-L146
  locator: 0_Introduction/vectorAdd/vectorAdd.cpp
  role: example
- key: maca-soma
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/soma/soma.cpp#L31-L143
  locator: 0_Introduction/soma/soma.cpp
  role: example
- key: maca-dp
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/dynamicParallelism/dynamicParallelism.cpp#L37-L102
  locator: 0_Introduction/dynamicParallelism/dynamicParallelism.cpp
  role: example
- key: maca-mcrtc-kernel
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd_mcrtc/vectorAdd_kernel.maca#L27-L36
  locator: 0_Introduction/vectorAdd_mcrtc/vectorAdd_kernel.maca
  role: example
- key: maca-mcrtc-host
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp#L43-L114
  locator: 0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp
  role: example
- key: maca-ipc
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/simpleIPC/simpleIPC.cpp#L117-L162
  locator: 0_Introduction/simpleIPC/simpleIPC.cpp
  role: example
- key: maca-graph
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L103-L150
  locator: 0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp
  role: example
- key: maca-readme
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/README.md#L1-L49
  locator: 0_Introduction/README.md
  role: reference
aliases:
- gpuBenchmark
- maca-samples
- cudaDeviceQuery CoreFrequency
- d2d-memcpy 208 blocks
- global_load_full_block
- cuThomasBatch 串行三对角
- maca-samples sharedMemory tiled GEMM
- MetaX 微基准测量口径
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: measurement-protocol-and-device-probe
  kind: code
  section: 测量口径、设备探测与计时协议
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - gpubench-arch-macro
  - gpubench-device-props
  - gpubench-common-mk
  - gpubench-timer
  - gpubench-config
  locator: gpuBenchmark/utils/cudaDeviceQuery.h
  note: common.mk 默认 nvcc/sm_80 并定义 NVIDIA_GPU_ARCH，make CC=cucc 时才定义 METAX_GPU_ARCH；cudaDeviceQuery.h 在 METAX 下 kWarpSize=64 且 CoreFrequency 硬编码 1125 MHz；计时统一为 WARMUPNUM=10 的 cudaEvent 起止与多次平均，仓库内无锁频代码与结果文件。
- id: c500-calibrated-grid-constants
  kind: code
  section: C500 标定常数：1125 MHz、208 block 与 16×kWarpSize 线程
  scope:
    platforms:
    - c500
  evidence:
  - gpubench-device-props
  - gpubench-mem-full-main
  - gpubench-mem-single
  - gpubench-d2d-main
  locator: gpuBenchmark/benchmarks/Memory/d2d-memcpy/main.cu
  note: d2d num_blocks=208=2×104 AP、num_thread=8×kWarpSize=512（8 waves/block）；full_block BlockNum=2×NumSM、ThreadsPerBlock=16×kWarpSize=1024（16 waves/block）；single_block BlockNum=1；这些常数均按 C500 104 AP/wave64/2048 thread/AP 标定，C600-U mpc=28/32 上不成立。
- id: memory-case-matrix
  kind: code
  section: Memory 用例矩阵与实现解剖
  scope:
    platforms:
    - c500
  evidence:
  - gpubench-mem-full-kernel
  - gpubench-mem-full-main
  - gpubench-mem-single
  - gpubench-d2d-kernel
  - gpubench-d2d-main
  locator: gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu
  note: full_block 为 uint64/512 iters/stride=1 的只读带宽探针（分配按 kMaxStride=32 放大 32 倍）；single_block 为 uint32/2048 iters 单 block 探针，footprint 恰为 8 MiB 与 C500 L2 同量级；d2d 为 16B ext_vector_type(4) 每线程 16 次不重叠 load 再 16 次 store，temp[16] 约 64×32-bit 寄存器；两处 sink 守卫 tid > ... 恒假。
- id: compute-op-case-matrix
  kind: code
  section: Compute / Op 用例矩阵与验证口径
  scope:
    platforms:
    - c500
  evidence:
  - gpubench-gemmex
  - gpubench-gemmex-verify
  - gpubench-gemmex-utils
  - gpubench-fft
  - gpubench-fft-main
  - gpubench-thomas-kernel
  - gpubench-thomas-main
  - gpubench-attn-kernel
  - gpubench-attn-main
  - gpubench-cases
  locator: gpuBenchmark/tools/bench_cases.yaml
  note: gemmEx 只跑 CUBLAS_GEMM_DEFAULT，CPU cblas 对照 RMSE 阈值 fp64 1e-6/fp32 1e-4/fp16 1e-4/int8 1e-6；fft1D_512 用 <<<n_ffts,64>>> 与 8×8×9 padding smem；cuThomasBatch 每线程串行解一条三对角系统、仅 batch 维并行；attention 每 token 一次全局 atomicAdd，性能口径只计 n*d*4 字节。
- id: maca-samples-idioms
  kind: code
  section: maca-samples 样例惯用法与执行模型对齐
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - maca-shared
  - maca-vectoradd
  - maca-soma
  - maca-dp
  - maca-mcrtc-kernel
  - maca-mcrtc-host
  - maca-ipc
  - maca-graph
  - maca-readme
  locator: maca-samples/0_Introduction/README.md
  note: maca-samples 仅 0_Introduction 的 15 个 API 样例；sharedMemory 为 16×16 block（256 线程=4 waves）与 2×1 KiB smem；soma 的 setNumBlocks 用 multiProcessorCount×6 与 stream-ordered mempool；simpleIPC 用 mcIpcMemHandle/mcIpcEventHandle+mcStreamWaitEvent；dynamicParallelism 支持 device 端子 kernel；vectorAdd_mcrtc 走 .maca 源+mcModuleLaunchKernel；无任何微基准硬件常数。
- id: pitfalls-and-portability
  kind: code
  section: 陷阱、迁移边界与 Trick 五问
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - gpubench-device-props
  - gpubench-mem-full-main
  - gpubench-mem-single
  - gpubench-d2d-main
  - gpubench-attn-main
  - gpubench-thomas-kernel
  - maca-shared
  locator: gpuBenchmark/utils/cudaDeviceQuery.h
  note: 1125 MHz 只对 C500 主机成立（C600-U DVFS 514→1900 MHz 为指南口径）；208/2×NumSM 在 mpc=28/32 失效；sink 守卫恒假、max_bw 为死变量、未锁频；single_block 8 MiB footprint 可能 L2 驻留；d2d 16-deep temp 高寄存器；attention atomicAdd 串行化且带宽口径偏小；maca-samples vectorAdd 固定 ceil 网格而非 mpc 缩放。
---

# gpuBenchmark 与 maca-samples 微基准方法论：C500 标定常数、计时口径与样例惯用法

## 适用边界与结论速览

本卡只覆盖两个固定仓库：`gpuBenchmark@c036397faf50b02173820f4ceba61771c473c181` 与 `maca-samples@e6de14cc4d9248768d066a1475450ed7705fd766`，所有行号均为固定 HEAD 的本仓行号。C500 基础参数（104 AP、wave=64、2048 thread/AP、64 KiB SMEM、8 MiB L2、5 issue slots、GVM/BSM 约束）沿用 [c500](c500.md)、[c500-vector-unit](c500-vector-unit.md) 与 [cross-chip-arch-constraints-and-macro-dispatch](cross-chip-arch-constraints-and-macro-dispatch.md)，本卡只给微基准实现、测量口径与迁移边界，不重复基础表。

- **`gpuBenchmark` 是“测量协议 + 用例”来源，不是硬件常数来源**：仓内除 `CoreFrequency=1125` 硬编码与未使用的 `max_bw` 公式外，不写任何芯片规格；`report/` 由脚本运行时生成，固定源码中没有测量结果文件。
- **全部 grid/block 常数按 C500（104 AP、wave64、2048 thread/AP）手算标定**：`d2d-memcpy` 的 `num_blocks=208 = 2×104`、`global_load_full_block` 的 `BlockNum=2×NumSM` 与 `ThreadsPerBlock=16×kWarpSize=1024` 在 C600-U（mpc=28/32）上会变成 6–8 block/AP，不再是 2 block/AP 铺满。
- **`maca-samples` 只有 `0_Introduction/` 的 15 个 API 样例**：它证明 CDP、stream-ordered mempool、graph capture、IPC event、mcrtc 动态模块等 API 可用，但不提供带宽/频率等微基准常数；唯一与执行模型直接对齐的是 `sharedMemory` 的 256 线程 block（4 waves）与 `soma`/`simpleIPC` 的 `multiProcessorCount` 缩放。
- **证据等级**：全部结论为源码级（source-reported），未在本卡重新编译运行；C550/C600-U 迁移结论是常数推算，不是实测。

## 测量口径、设备探测与计时协议

### 编译宏与 warp 口径

| 维度 | 固定源码事实 | 证据 |
|---|---|---|
| 默认编译器 / 目标 | `CC=nvcc`、`ARCH=sm_80`；`ifeq ($(CC), nvcc)` 追加 `-DNVIDIA_GPU_ARCH`，`ifeq ($(CC), cucc)` 追加 `-DMETAX_GPU_ARCH` | `gpuBenchmark/benchmarks/common.mk:6-28` |
| `-arch=sm_80` 含义 | 这是 cu-bridge 的 NVIDIA 兼容编译级别，不是 MACA ISA/`xcore*` 镜像；与 [compiler-targets](compiler-targets.md) 的 compat 口径一致 | `gpuBenchmark/benchmarks/common.mk:18` |
| `kWarpSize` | `NVIDIA_GPU_ARCH` → 32；`METAX_GPU_ARCH` 或未定义 → 64 | `gpuBenchmark/utils/cudaDeviceQuery.h:9-15` |
| 设备属性采集 | `initializeDeviceProp` 读 `multiProcessorCount`、`maxThreadsPerMultiProcessor`、`sharedMemPerMultiprocessor`、`warpSize`、`regsPerMultiprocessor`、`maxThreadsPerBlock`、`sharedMemPerBlock`、`regsPerBlock`、`l2CacheSize`、`totalGlobalMem`、`memoryClockRate`、`memoryBusWidth` | `gpuBenchmark/utils/cudaDeviceQuery.h:60-91` |
| 核心频率 | MACA 分支直接写 `gDeviceParams.CoreFrequency = 1125`（MHz）；NVIDIA 分支取 `deviceProp.clockRate * 1e-3f` | `gpuBenchmark/utils/cudaDeviceQuery.h:73-77` |
| 预热 | `WARMUPNUM 10`（`utils/benchmark_config.h`），各 case 显式循环 10 次后再计时 | `gpuBenchmark/utils/benchmark_config.h:6` |
| 计时器 | `GpuTimer` 用一对 `cudaEvent_t`，`start()` / `stop_and_wait()` 记录事件并 `cudaDeviceSynchronize()`，`duration()` 返回毫秒 | `gpuBenchmark/utils/gpu_timer.h:44-78` |

### 各用例的计时次数与指标口径

| 用例 | 预热 / 计时次数 | 打印指标 | 源码计算式 | 证据 |
|---|---|---|---|---|
| `global_load_full_block` | 10 / 20 | `Average kernel BW: ... GB/s` | `footprint_MByte / total_time`，`footprint = BlockNum*ThreadsPerBlock*8*kIter/1024/1024` | `gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:55-74` |
| `global_load_single_block` | 10 / 100 | 同上 | `footprint_MByte / total_time` | `gpuBenchmark/benchmarks/Memory/global_load_single_block/main.cu:53-71` |
| `d2d-memcpy` | 10 / 20 | `Average kernel BW: ... GB/s` | `size_data / kernel_time / 1024 / 1024`（只计单向 `size_data`，不是 2×读写） | `gpuBenchmark/benchmarks/Memory/d2d-memcpy/main.cu:48-87` |
| `gemmEx` | 10 / `iteration`（丢弃第 0 次，除以 `iteration-1`） | `Average gemm_* kernel TFlops/Tops` + 裸性能数 | `total_ops = m*n*k*2`，`perf = total_ops/avg_time*1e-9`，≥1000 时换 T | `gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:53-114`；`gpuBenchmark/benchmarks/Compute/gemmEx/utils.h:7-20` |
| `fft` | 10 / `passes` | `Average FFT kernel performance: ... GB/s` | `probSizes[select] / avg_time * 1000 / 1024` | `gpuBenchmark/benchmarks/Compute/fft/main.cu:179-211` |
| `thomas` | 10 / `repeat` | `Average thomas kernel performance: ... MB/s` | `matrix_size_bytes / 1024 / 1024 / (total_time/1000) / repeat` | `gpuBenchmark/benchmarks/Compute/thomas/main.cu:158-178` |
| `attention` | 10 / `repeat`（三段分别计） | `Average attetion kernel performance: ... GB/s` | 三段平均时间之和；性能只按 `n*d*4` 字节算 | `gpuBenchmark/benchmarks/Op/attention/main.cu:86-138` |

> 口径提醒：`README.md` 要求“warm up kernel 和锁频设置”，但仓库内没有任何锁频调用；`gpuBenchmark` 输出是未锁频条件下的“有效带宽/有效算力”，不能直接当作硬件峰值。`bench_cases.yaml` 的 `reg_pattern` 解析上述打印文本，`report/` 由 `scripts/` 在运行时创建。

## C500 标定常数：1125 MHz、208 block 与 16×kWarpSize 线程

### 关键常数与推导

| 常数 | 源码位置 | 数值 | 推导它隐含的 C500 假设 |
|---|---|---:|---|
| `CoreFrequency` | `gpuBenchmark/utils/cudaDeviceQuery.h:73-74` | 1125 MHz | 只对 C500 主机成立；C600-U 指南口径为空载 ~514 MHz → 持续负载 ~1900 MHz（见 [cross-chip-arch-constraints-and-macro-dispatch](cross-chip-arch-constraints-and-macro-dispatch.md)） |
| `d2d` `num_blocks` | `gpuBenchmark/benchmarks/Memory/d2d-memcpy/main.cu:80` | 208 | `208 = 2 × 104 AP`，即 2 block/AP |
| `d2d` `num_thread` | `gpuBenchmark/benchmarks/Memory/d2d-memcpy/main.cu:48` | `8 * kWarpSize = 512` | 8 waves/block（wave=64）；2 block/AP × 8 wave = 16 waves/AP，占 32-wave 上限的一半 |
| `d2d` `InstPerThread` | `gpuBenchmark/benchmarks/Memory/d2d-memcpy/main.cu:81` | 16 | 每迭代每线程 16×16 B load 再 16×16 B store；`MyFloat4` 为 `ext_vector_type(4), aligned(16)`（`:12-13`） |
| `full_block` `BlockNum` | `gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:37` | `2 * NumSM` = 208 | 2 block/AP |
| `full_block` `ThreadsPerBlock` | `gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:38` | `16 * kWarpSize = 1024` | 16 waves/block；2 block/AP × 16 waves = 32 waves/AP = 2048 thread/AP，恰满 |
| `full_block` `kIter` / `DataType` | `gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:12-17` | 512 / `uint64_t` 8 B | 每线程 512×8 B = 4 KiB；总量 208×1024×512×8 B ≈ 832 MiB ≫ L2 |
| `single_block` `BlockNum` | `gpuBenchmark/benchmarks/Memory/global_load_single_block/main.cu:36` | 1 | 单 AP 探针；1×1024 线程 = 16 waves |
| `single_block` `kIter` / `DataType` | `gpuBenchmark/benchmarks/Memory/global_load_single_block/main.cu:11-15` | 2048 / `uint32_t` 4 B | footprint = 1×1024×2048×4 B = 8 MiB，与 C500 L2 容量同量级 |

### 执行模型对齐（C500）

```text
C500 AP: 4 PEU × 8 waves × 64 lanes = 2048 threads/AP (32 waves)
full_block: grid=2×104=208 blocks , block=1024 threads (16 waves)
            → 2 blocks/AP → 32 waves/AP = 100% thread occupancy (寄存器/STREG 另行约束)
d2d:        grid=208 blocks (2/AP)  , block=512 threads (8 waves)
            → 16 waves/AP (50% of 32-wave cap)
single:     grid=1 block            , block=1024 threads (16 waves)
            → 1 AP 上 16 waves，其余 AP 空闲
```

> 复制到 C600-U 时：若 `multiProcessorCount = 28`（C600-U）或 `32`（C600-UL），`num_blocks=208` 变为 7.4/6.5 block/AP，`BlockNum=2×NumSM` 自动跟随 runtime 值但 `num_thread=8×kWarpSize` 与 `kIter` 的满载假设需重算；不得把 `1125` 与 `208` 当作芯片通用常量。

## Memory 用例矩阵与实现解剖

| 用例 | 访问模式 | 每线程元素 / 指令 | 是否向量化 | 防 DCE 写法 | 实测对象 | 证据 |
|---|---|---|---|---|---|---|
| `global_load_full_block` | `array[(iter*blockDim.x*gridDim.x + tid)*stride + offset]`，`stride=1`，连续线程读连续 8 B | 每 iter 1×`uint64_t`；512 iters | 标量 8 B | `if (tid > blockDim.x*gridDim.x) sink[tid]=temp;`（恒假） | 全卡只读 HBM 带宽 | `gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:20-32` |
| `global_load_single_block` | 同上索引式，`gridDim.x=1` | 每 iter 1×`uint32_t`；2048 iters | 标量 4 B | `if (tid > kWarpSize*kWarpPerBlock) sink[tid]=sum;`（恒假） | 单 AP 读路径/延迟或 L2 驻留 | `gpuBenchmark/benchmarks/Memory/global_load_single_block/main.cu:17-31` |
| `d2d-memcpy` | `offset = blockIdx.x*stride_block + threadIdx.x*16`，`stride_inst=16*blockDim.x`，`stride_iter=stride_block*gridDim.x` | 每 iter 16×16 B load → 16×16 B store；尾部 `while(offset<n)` 16 B 拷贝 | `ext_vector_type(4)` 16 B | 无 sink；真实写回 dst | 双向 D2D 拷贝有效带宽（只计单向字节） | `gpuBenchmark/benchmarks/Memory/d2d-memcpy/main.cu:19-44` |

### 内存足迹与访问次序（ASCII）

```text
full_block  (stride=1, kIter=512)          single_block (grid=1, kIter=2048)
iter0: [tid0 8B][tid1 8B] ... [tid1023 8B]   iter0: [tid0 4B] ... [tid1023 4B]
iter1: [下一 grid 步长 8B × 1,048,576]        iter1: [同一 A 的下一 4 KiB 段]
... 512 层；总访问 ≈ 832 MiB（≫ 8 MiB L2）    ... 2048 层；总访问 = 8 MiB（= C500 L2 容量）

d2d (InstPerThread=16, block=512, blocks=208)
thread: [load off+0*stride_inst] ... [load off+15*stride_inst]  → temp[0..15] (≈64×32-bit regs)
        [store off+0*stride_inst] ... [store off+15*stride_inst]
        全部 load 发完再发 store；每线程 16 个 16B 不重叠块，stride_inst = 16×512 = 8192 B
```

- **分配放大**：`full_block` 的 `total_byte = BlockNum*ThreadsPerBlock*sizeof(DataType)*kIter*kMaxStride + kMaxOffset`（`gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:39-41`），而实际 `stride=1`，只访问其中 1/32；`cudaMemset(posArray_g, 0, total_byte)` 会触碰并清零整块放大后的缓冲区，增加初始化时间与显存占用。`single_block` 同样按 `kMaxStride=32` 分配 256 MiB 但只访问 8 MiB（`gpuBenchmark/benchmarks/Memory/global_load_single_block/main.cu:38-48`）。
- **footprint 公式不含 `kMaxStride`**：打印的 `footprint_MByte` 是实际访问字节（`gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:45-47`），与分配大小不一致是刻意/历史写法；阅读结果时必须按 `BlockNum*ThreadsPerBlock*sizeof(DataType)*kIter` 理解，而不是按分配量。
- **`single_block` 的 L2 陷阱**：8 MiB 访问足迹恰好等于 C500 L2 8 MiB（见 [c500](c500.md)），预热 10 次后工作集可能驻留 L2；该用例只能解释为“单 AP 在 L2/HBM 混合路径上的探针”，不能当作纯 HBM 带宽。
- **`d2d` 的寄存器压力**：`MyFloat4 temp[InstPerThread]` = 16×4×32-bit = 64 个 32-bit 寄存器/线程，再加地址/循环变量，已接近每 warp 寄存器预算的主要部分；且 load 全发后 store 全发，不在 load/store 间交错，属于吞吐型而非延迟隐藏型写法。

## Compute / Op 用例矩阵与验证口径

### 用例总表

| 用例 | 基准库/实现 | 关键参数 | 正确性验证 | 证据 |
|---|---|---|---|---|
| `gemmEx` | `cublasGemmEx`（cu-bridge 映射到 mcBLAS） | `M=N=K=4096`，`type=0..3` → fp64/fp32/fp16/int8；只跑 `CUBLAS_GEMM_DEFAULT` | CPU `cblas_{d,s}gemm` 对照；RMSE 阈值 fp64 `1e-6`、fp32 `1e-4`、fp16 `1e-4`、int8 `1e-6` | `gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:129-130`；`gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:179-281` |
| `testBlas` | `cublas` 多类型（fp16/bf16/int8/tf32/fp32） | `parameters: [2, 1000, type]` | 各类型独立 RMSE 阈值（`1e-2`/`1e-1`/`1e-6`/`1e-4` 等） | `gpuBenchmark/tools/bench_cases.yaml:86-155` |
| `fft` | 手写 `fft1D_512` / `ifft1D_512` | 每 block 1 个 512 点 FFT，`<<<n_ffts, 64>>>` | 与 host FFT 对照，绝对误差 `EPISON` | `gpuBenchmark/benchmarks/Compute/fft/fft1D_512.h:1-65`；`gpuBenchmark/benchmarks/Compute/fft/main.cu:161-177` |
| `cuThomasBatch` | 手写批量三对角求解 | `parameters: [1024, 16384, 64, 100]`（M=1024, N=16384, BlockSize=64, repeat=100） | 与 CPU 串行 `solve_seq` 对照 | `gpuBenchmark/tools/bench_cases.yaml:156-168`；`gpuBenchmark/benchmarks/Compute/thomas/main.cu:13-35` |
| `attention` | 三段手写 kernel | `parameters: [65536, 2048, 100]`（n,d,repeat） | host 参考实现 RMSE `EPISON=1e-6` | `gpuBenchmark/tools/bench_cases.yaml:215-227`；`gpuBenchmark/benchmarks/Op/attention/main.cu:10` |
| `matrixMulti-f32` | 手写 tiled SGEMM（v16F32 向量） | 输出 `Average matrixMultiplyKernel flops` | `verifyResult` PASS/FAIL | `gpuBenchmark/tools/bench_cases.yaml:72-84` |
| `thrust_reduce` | `thrust::reduce` | 全 1 输入规避浮点非结合误差 | 与常量结果比较 | `gpuBenchmark/tools/bench_cases.yaml` 对应段 |

### `gemmEx` 的分支与精度阈值

- 入口要求 5 个参数 `<M> <N> <K> <iterations> <type>`（`gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:116-130`）；`start_algo = end_algo = CUBLAS_GEMM_DEFAULT`，因此只测默认算法，不是全算法扫描。
- `cublas_gemm_ex` 将 T/S 映射为 `CUDA_R_64F`/`CUDA_R_32F`/`CUDA_R_16F`/`CUDA_R_8I`（int8 的 C/Compute 为 `CUDA_R_32I`）（`gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:26-51`）。
- 输入生成：`dA[i] = (i % 255 - 127)/127`；fp16 用 `__float2half_rn`；int8 用 `float2int8(f, 127)`（截断 `int8_t(f*scale)` 并 clamp ±127，**不是 RNE**，见 `gpuBenchmark/benchmarks/Compute/gemmEx/utils.h:22-29`）。
- fp16 校验：golden 用 `goldenhA/goldenhB`（fp16 转 fp32 的宿主副本）做 `cblas_sgemm`，设备输出转回 fp32 后求 RMSE（`gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:230-254`）。fp64/fp32/int8 的阈值分别在 `gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:198`、`gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:224`、`gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:277`。

### `fft1D_512` 的资源与数据流

```text
block = 64 threads (C500 上恰 1 wave), grid = n_ffts
每 thread: data[8] complex (8×8=64 复数, 64×8=512)
__shared__ T smem[8*8*9] = 576 T
  float 路径 576×4 = 2304 B；2 次复数转置 stride=66 (row-major 带 1 行/2 列 padding)
  reversed[] = {0,4,2,6,1,5,3,7}（3-bit 位反转）
3 段 FFT8：FFT8 → twiddle(512) → 转置 → FFT8 → twiddle(64) → 转置 → FFT8
```

- 证据：`gpuBenchmark/benchmarks/Compute/fft/fft1D_512.h:1-65`；发射配置 `<<<n_ffts, 64>>>` 与计时见 `gpuBenchmark/benchmarks/Compute/fft/main.cu:161-211`。
- 该样例把 64 线程/block 恰好压成 1 个 C500 wave，但 twiddle 用 `exp_i(-2π·reversed[j]/N · tid)` 每线程重算（不查表），且 smem 转置只做行 padding 抗 bank 冲突，未做 `swizzle`；它是教学参考，不是高吞吐 FFT。

### `cuThomasBatch`：串行依赖的负例

- 每个线程负责一个长度为 `M` 的三对角系统；`first=tid`、`last=BATCHCOUNT*(M-1)+tid`，前向消元以 `i += BATCHCOUNT` 沿行步进，回代以 `i -= BATCHCOUNT`（`gpuBenchmark/benchmarks/Compute/thomas/cuThomasBatch.cu:70-96`）。**系统内部是严格串行依赖链**（`U[i]`/`RHS[i]` 依赖上一行），只有 batch 维（线程维）并行。
- host 先把 `[N, M]` 转置成 `[M, N]` 存储，使同一 step 的相邻线程访问相邻 batch（`gpuBenchmark/benchmarks/Compute/thomas/main.cu:124-133`）；发射为 `<<<(N / BlockSize) + 1, BlockSize>>>`（`:159-160`）。
- 该用例与 `maca-samples` 无 scan 样例一起说明：三对角/递归扫描不能靠“每线程一条系统”获得行内并行；若要做并行前缀/扫描应使用 [maca-scan-prefix-and-linear-attention-pipelines](../../../kernel/shared/optimizations/maca-scan-prefix-and-linear-attention-pipelines.md) 的 log-step 方案，本用例只适合做“batch 并行 + 串行内核”的基线。

### `attention`：全局 atomicAdd 的教学级实现

- `kernel1`（`n` 个线程/元素）：每线程点积后 `atomicAdd(exp_sum, expf(sum))`，全部 token 竞争同一个全局 float；`kernel2` 用 `expf(dot)/exp_sum[0]` 归一化；`kernel3` 按 `j<d` 求加权和（`gpuBenchmark/benchmarks/Op/attention/main.cu:12-46`）。
- block 固定 256（C500 上 4 waves），grid=`ceil(n/256)` / `ceil(d/256)`（`:79-82`）；三段各自预热与计时，最后把三段平均时间相加（`:86-138`）。
- 性能口径为 `(n*d*4/1024/1024)/avg_time*1000/1024`（`gpuBenchmark/benchmarks/Op/attention/main.cu:137`），只计 key 的体积、不含 K/V 读取与中间张量；`atomicAdd` 串行化与三段 launch 开销使其只适合做功能/参照实现，不能作为 attention 带宽基线。

## maca-samples 样例惯用法与执行模型对齐

`maca-samples` 仅有 `0_Introduction/`（`README.md` 目录只列 Introduction），共 15 个样例目录（`maca-samples/0_Introduction/README.md:3-49`）。下表只列源码可证的事实：

| 样例 | 关键 API / 实现事实 | 与执行模型/性能的关系 | 证据 |
|---|---|---|---|
| `sharedMemory` | `BLOCK_SIZE 16`；`dimBlock(16,16)=256` 线程；`__shared__ float As[16][16], Bs[16][16]`（2×1 KiB = 2 KiB/block）；128×256×512；两处 `__syncthreads`；误差阈值 `1e-3` | 256 线程 = 4 waves（C500 4 PEU 各 1 wave 的最小对齐）；2 KiB smem 远低于 64 KiB，可多 block 驻留；row stride 16 无 padding，不追求吞吐 | `maca-samples/0_Introduction/sharedMemory/sharedMemory.cpp:30`；`maca-samples/0_Introduction/sharedMemory/sharedMemory.cpp:64-108`；`maca-samples/0_Introduction/sharedMemory/sharedMemory.cpp:158-160` |
| `vectorAdd` | `vectorAdd` 1D；`threadsPerBlock=256`；`blocksPerGrid=(numElements+255)/256`（N=50000 → 196 blocks），**不按 `multiProcessorCount` 缩放** | 256 线程=4 waves/block；grid 固定由 N 决定；仅 API 示例 | `maca-samples/0_Introduction/vectorAdd/vectorAdd.cpp:47-54`；`maca-samples/0_Introduction/vectorAdd/vectorAdd.cpp:141-146` |
| `vectorAdd_mcrtc` | kernel 在 `.maca` 源：`extern "C" __global__ void vectorAdd`；host 用 `compileFileToBitcode` → `loadCode` → `mcModuleGetFunction` → `mcModuleLaunchKernel` | 演示 MACA 运行时编译+动态模块加载，与 cucc AOT 并列 | `maca-samples/0_Introduction/vectorAdd_mcrtc/vectorAdd_kernel.maca:27-36`；`maca-samples/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp:43-48`；`maca-samples/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp:98-114` |
| `soma` | `setNumBlocks(blocksPerAP, threadsPerBlock, N)`：`blocks = props.multiProcessorCount * blocksPerAP`，再按 `blocks*threads > N` 截断（`g_blocks=6, g_threads=256`）；`mcDeviceAttributeMemoryPoolsSupported` → `mcMemPoolCreate` → `mcMallocFromPoolAsync` / `mcFreeAsync`；`vectorADD` 是 grid-stride 循环 | 唯一按 `mpc×blocksPerAP` 缩放网格的样例；stream-ordered mempool 与异步拷贝/释放在同一 stream 上排队 | `maca-samples/0_Introduction/soma/soma.cpp:31-57`；`maca-samples/0_Introduction/soma/soma.cpp:71-72`；`maca-samples/0_Introduction/soma/soma.cpp:88-143` |
| `simpleIPC` | `mcIpcMemHandle_t` / `mcIpcEventHandle_t`；`mcOccupancyMaxActiveBlocksPerMultiprocessor` 后 `blocks *= prop.multiProcessorCount`；`mcEventCreate(..., mcEventDisableTiming | mcEventInterprocess)`；`mcIpcOpenMemHandle(..., mcIpcMemLazyEnablePeerAccess)`；`mcStreamWaitEvent` / `mcEventRecord` 做跨进程轮转 | 多进程多卡 IPC 与事件同步；`blocks` 由 occupancy 与 mpc 共同决定 | `maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:117-162`；`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:294-303` |
| `dynamicParallelism` | device 端 `dynamic_parallelism_kernel<<<8,128>>>` 内调用 `partial_sum<<<1,1>>>` | 证明 MACA 支持 CDP 风格动态并行（无性能数据） | `maca-samples/0_Introduction/dynamicParallelism/dynamicParallelism.cpp:37-57`；`maca-samples/0_Introduction/dynamicParallelism/dynamicParallelism.cpp:88-102` |
| `graph/UseStreamCapture` | `mcStreamBeginCapture(...mcStreamCaptureModeGlobal)` → `mcStreamEndCapture` → `mcGraphInstantiate` → `mcGraphLaunch` | 展示 stream capture 构图与 graph 启动 | `maca-samples/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:103-150` |
| `asyncMemcpy` / `asyncMemset` / `asyncExec` / `pinnedMemory` / `unifiedMemory` / `profilerScope` | `mcStreamCreate` / `mcMemcpyAsync` / `mcMemsetAsync` / `mcMallocHost` / `mcMallocManaged` / `mcProfilerStart-Stop` | 各 API 的合法性样例，无带宽数据；`profilerScope` 仅演示启停 profiler | `maca-samples/0_Introduction/README.md:3-49` |
| `simpleMultiGpusProcess` / `singleProcessMultiGpus` | 多进程/多卡流与 mccl 集合通信样例 | 多卡 API 边界，无拓扑或带宽数值 | `maca-samples/0_Introduction/README.md:33-37` |

```text
soma 执行流（单 stream，stream-ordered）:
  mcMemPoolCreate → mcMallocFromPoolAsync(A_d/B_d/C_d) → mcMemcpyAsync(H2D)
  → vectorADD<<<mpc*6, 256, 0, stream>>>（grid-stride）→ mcMemcpyAsync(D2H)
  → mcFreeAsync(A_d/B_d/C_d) → mcStreamSynchronize → host 验证
```

- **结论**：`maca-samples` 不提供任何硬件常数或实测带宽；它提供的是 API 兼容证据（CDP、mempool、graph、IPC、mcrtc）与两个与 C500 执行模型对齐的代码事实：`sharedMemory` 的 256 线程 block（4 waves）和 `soma`/`simpleIPC` 的 `multiProcessorCount` 缩放。不要把样例外推为性能基线。

## 陷阱、迁移边界与 Trick 五问

### 陷阱清单（按风险排序）

1. **`CoreFrequency=1125` 硬编码只对 C500 主机成立（P0）**：`gpuBenchmark/utils/cudaDeviceQuery.h:73-74` 在 `METAX_GPU_ARCH` 下完全不读 `clockRate`；任何依赖 `CoreFrequency` 的脚本/报告在 C600-U（指南口径空载 ~514 MHz、负载 ~1900 MHz）上都会失真。频率必须以 `mx-smi`/运行时 DVFS 记录为准，不能沿用 1125。
2. **`num_blocks=208` 与 `2×NumSM` 的 104 AP 假设（P0）**：`gpuBenchmark/benchmarks/Memory/d2d-memcpy/main.cu:80` 写死 208；`full_block` 的 `BlockNum=2*gDeviceParams.NumSM` 虽随运行时变化，但 `ThreadsPerBlock=16*kWarpSize` 与 `kIter=512` 的“2 block/AP 满占 32 waves”推导依赖 2048 thread/AP 与 104 AP。C600-U mpc=28/32 时必须按 `[cross-chip-arch-constraints-and-macro-dispatch](cross-chip-arch-constraints-and-macro-dispatch.md)` 重新标定。
3. **死 sink 守卫使只读循环可能被优化消除（P0）**：`if (tid > blockDim.x * gridDim.x)`（full_block）与 `if (tid > kWarpSize * kWarpPerBlock)`（single_block）永远为假（`tid < blockDim.x*gridDim.x`，且 1024 不大于 `kWarpSize*kWarpPerBlock`），store 永不执行；编译器若证明 `temp/sum` 无副作用即可删掉整段读取。复核时必须看 SASS/中间码确认 LDG 仍在，或改成 `volatile`/原子 sink。
4. **`max_bw` 是死变量、结果未锁频、口径为“有效带宽”（P1）**：`max_bw = 2*MemFrequency/1000*MemBitWidth/8` 计算后未使用（`gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:72-73`）；输出 `bw_sec` 只是访问字节/时间。`README.md` 的“锁频”要求未在代码实现；不得把结果直接写为硬件峰值或与理论值比值。
5. **分配放大与 `single_block` 的 L2 驻留（P1）**：full_block/single_block 按 `kMaxStride=32` 分配（`gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:39-41`、`gpuBenchmark/benchmarks/Memory/global_load_single_block/main.cu:38-40`），但只访问 1/32；`single_block` 的 8 MiB 访问足迹等于 C500 L2 容量，预热后可能命中 L2，不能当纯 HBM 探针。
6. **`d2d` 的 16-deep 寄存器缓冲与不交错 load/store（P1）**：`MyFloat4 temp[16]` 约 64×32-bit 寄存器/线程 + 地址，`load` 全部发完再 `store`（`gpuBenchmark/benchmarks/Memory/d2d-memcpy/main.cu:27-36`），高寄存器压力会限制 occupancy；比较跨实现的数据时需同时报告每个线程寄存器与 block 配置。
7. **`attention` 的全局 atomicAdd 与片面带宽口径（P1）**：`atomicAdd(exp_sum, ...)` 让所有 token 竞争单地址（`gpuBenchmark/benchmarks/Op/attention/main.cu:23`）；性能只按 `n*d*4` bytes（`gpuBenchmark/benchmarks/Op/attention/main.cu:137`）。它不能代表融合 attention 或 flash-attention 路径；不要用该数字与其他 kernel 比带宽。
8. **`cuThomasBatch` 行内串行（P1）**：每线程解一条系统、递推 `i += BATCHCOUNT`（`gpuBenchmark/benchmarks/Compute/thomas/cuThomasBatch.cu:83-94`），不是并行 scan；若优化目标是长序列递推，必须换 log-step 并行前缀算法。
9. **`maca-samples` 的网格缩放不一致（P2）**：`vectorAdd` 用 `ceil(N/256)`（`maca-samples/0_Introduction/vectorAdd/vectorAdd.cpp:142-143`），只有 `soma` 与 `simpleIPC` 用 `multiProcessorCount`（`maca-samples/0_Introduction/soma/soma.cpp:39`、`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:120`）；不要假设所有样例都做了 occupancy 调优。`sharedMemory` 的 16×16 smem 无 padding，存在 bank conflict 风险，但样例以正确性为目标。
10. **`sm_80` 不是 MACA ISA（P2）**：`gpuBenchmark/benchmarks/common.mk:9` 的 `-arch=sm_80` 只是 cu-bridge 兼容级别；查芯片/编译目标应走 `xcore*` 与 [compiler-targets](compiler-targets.md)，不要把它当作 MACA 架构判断依据。

### Trick 五问速查

| Trick | ① 省哪种硬件资源 | ② 付什么代价 | ③ 数学性质与精度/确定性 | ④ 负优化场景 | ⑤ 层级 |
|---|---|---|---|---|---|
| `2*NumSM`/`8*kWarpSize` 铺满式 grid（`gpuBenchmark/benchmarks/Memory/d2d-memcpy/main.cu:48`、`gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:37-38`） | 让每 AP 的 2048 线程/32 waves 尽量被填满，减少尾部空转 | 常数绑定 AP 数与 wave；换芯片（C600-U mpc 28/32）即失效 | 不改数值；只改并行度 | 移植到非 104 AP 平台；block 数过多导致 4+ block/AP 争用寄存器/SMEM | 主机/Grid |
| 16B `ext_vector_type(4)` + `InstPerThread=16` 的 D2D 内核（`gpuBenchmark/benchmarks/Memory/d2d-memcpy/main.cu:12-36`） | 16B 向量访存接近最大单指令宽度；16 个不重叠块摊薄循环/地址开销 | `temp[16]` 高寄存器压力，降低可驻留 block 数 | 逐字节拷贝，无浮点；对齐前提 16B | 寄存器不足时 occupancy 下降；非 16B 对齐尾段退化 | 线程/指令 |
| `WARMUPNUM=10` + cudaEvent 多次平均（`gpuBenchmark/utils/gpu_timer.h:44-78`、`gpuBenchmark/utils/benchmark_config.h:6`） | 隐藏首次 launch/缓存冷启动波动 | 总运行时间增加；未锁频时 DVFS/温度漂移仍存在；事件同步会打断流水但计入的是 kernel 时间 | 不改数值 | 结果被当作峰值；未记录频率/温度；小 kernel 受事件同步间隔影响 | 主机/测量 |
| `multiProcessorCount × blocksPerAP` + grid-stride（`maca-samples/0_Introduction/soma/soma.cpp:31-57`） | 跨 AP 铺满且对任意 N 自适应；grid-stride 避免为每个元素建线程 | blocksPerAP=6 是经验常量，非芯片规格；`blocks*threads > N` 才截断，小 N 时仍可能多开 | 逐元素加法，无精度影响 | 大 N 时 6×mpc 未必最优；C600-U 仍可用但需重调 | 主机/Grid |
| 16×16 tiled smem GEMM（`maca-samples/0_Introduction/sharedMemory/sharedMemory.cpp:64-108`） | 复用 A/B tile，减少 global 读次数；2 KiB smem 低占用量 | 无 padding 导致 bank conflict；每 tile 2 次 `__syncthreads`；每线程仅 1 个输出元素、复用低 | 加法累加顺序按 tile 固定；浮点非结合会与库实现末位不同 | 追求吞吐时 tile 太小/线程复用不足；大 K 下同步开销占比高 | 线程/CTA |

## 源码证据（固定 HEAD）

| 仓库 | 40-char HEAD | 分支 | 快照 |
|---|---|---|---|
| `gpuBenchmark` | `c036397faf50b02173820f4ceba61771c473c181` | `main` | `maca-deepdive-gpubenchmark-c036397f` |
| `maca-samples` | `e6de14cc4d9248768d066a1475450ed7705fd766` | `main` | `maca-deepdive-maca-samples-e6de14cc` |

### 关键行段索引

- **设备/编译/计时**：`gpuBenchmark/benchmarks/common.mk:6-28`；`gpuBenchmark/utils/cudaDeviceQuery.h:9-15`；`gpuBenchmark/utils/cudaDeviceQuery.h:39-91`；`gpuBenchmark/utils/benchmark_config.h:4-6`；`gpuBenchmark/utils/gpu_timer.h:44-78`。
- **Memory 用例**：`gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:12-79`；`gpuBenchmark/benchmarks/Memory/global_load_single_block/main.cu:11-76`；`gpuBenchmark/benchmarks/Memory/d2d-memcpy/main.cu:12-92`。
- **Compute / Op 用例**：`gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:26-130`；`gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:179-281`；`gpuBenchmark/benchmarks/Compute/gemmEx/utils.h:7-29`；`gpuBenchmark/benchmarks/Compute/fft/fft1D_512.h:1-65`；`gpuBenchmark/benchmarks/Compute/fft/main.cu:161-211`；`gpuBenchmark/benchmarks/Compute/thomas/cuThomasBatch.cu:70-96`；`gpuBenchmark/benchmarks/Compute/thomas/main.cu:124-178`；`gpuBenchmark/benchmarks/Op/attention/main.cu:12-46`；`gpuBenchmark/benchmarks/Op/attention/main.cu:79-138`；`gpuBenchmark/tools/bench_cases.yaml:1-228`。
- **maca-samples**：`maca-samples/0_Introduction/README.md:1-49`；`maca-samples/0_Introduction/sharedMemory/sharedMemory.cpp:30-160`；`maca-samples/0_Introduction/vectorAdd/vectorAdd.cpp:47-146`；`maca-samples/0_Introduction/soma/soma.cpp:31-143`；`maca-samples/0_Introduction/dynamicParallelism/dynamicParallelism.cpp:37-102`；`maca-samples/0_Introduction/vectorAdd_mcrtc/vectorAdd_kernel.maca:27-36`；`maca-samples/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp:43-114`；`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:117-162`；`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:294-303`；`maca-samples/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:103-150`。

## 未决问题与验证边界

- **未在本卡重跑**：没有编译/执行 `gpuBenchmark` 或 `maca-samples`；仓内也不含 `report/` 结果。历史结果如需引用，必须回到对应主机记录频率、温度、驱动/SDK 版本与命令行，并标注未锁频。
- **C600-U/C550 迁移**：`1125 MHz`、`208 blocks`、`1024 threads/block` 的 C500 标定在 C600-U mpc=28/32 上仅能算出“不同占用量”，未做实测；不能据本卡给出 C600-U 的带宽或频率预测。
- **编译器对死 sink 的消去行为未验证**：需对 `global_load_full_block`/`global_load_single_block` 检查生成的机器码是否保留 LDG；若被消去，其“带宽”数字无效。
- **`single_block` 的 L2 命中比例未实测**：8 MiB 足迹与 8 MiB L2 相同，实际命中取决于置换与预热后的驻留；需用 profiler 计数器确认。
- **关联基线**：[c500](c500.md)、[c500-vector-unit](c500-vector-unit.md)、[c500-measured-observations-and-methodology](c500-measured-observations-and-methodology.md)、[cross-chip-arch-constraints-and-macro-dispatch](cross-chip-arch-constraints-and-macro-dispatch.md)、[compiler-targets](compiler-targets.md)、[maca-scan-prefix-and-linear-attention-pipelines](../../../kernel/shared/optimizations/maca-scan-prefix-and-linear-attention-pipelines.md)。
