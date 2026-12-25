---
type: Guide
title: C500 微基准测试套件：16 个程序的测法、METAX 构建分支与移植/口径缺陷
description: 整理 metax_kernelopt_wiki/wiki/code/microbenchmark 下 16 个 .cu 程序（cache 1、compute 6、memory 6、shared 1、system 2）的用途、构建方式（VENDOR 默认为非 METAX 的 nvcc 分支、METAX 用 cucc -D_METAX -mllvm --metaxgpu-opt-private=memcpy2loadstore）与 cudaDeviceQuery.h 的 C500 64-lane/1125 MHz 硬编码；逐项列出缺失 Makefile/头文件、未定义符号、32-thread 假设、恒假 DCE sink、MiB/ms 与 GiB/s 单位误标、数组大于 L2 等现状，明确当前无输出产物、修复前不可当作可运行或可信实测。
tags:
- task.validation
- task.optimization
- task.lookup
- topic.performance
- topic.tooling
- topic.compilation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: src-mb-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/Makefile#L1-L20
  role: constraint
- key: src-mb-common-mk
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/common/common.mk#L1-L55
  role: constraint
- key: src-mb-devq
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h#L10-L129
  role: header
- key: src-mb-l2-cu
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/l2_lat_roofline.cu#L1-L216
  role: implementation
- key: src-mb-l2-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/Makefile#L1-L14
  role: constraint
- key: src-mb-l2-devq
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/deviceQuery.h#L8-L21
  role: header
- key: src-mb-l2-build
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/build.sh#L1-L1
  role: constraint
- key: src-mb-l2-plot
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/plot.py#L4-L14
  role: reference
- key: src-mb-float-h
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/float_maxflops/maxflops.h#L1-L71
  role: implementation
- key: src-mb-float-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/float_maxflops/Makefile#L1-L7
  role: constraint
- key: src-mb-scheduler
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/scheduler/scheduler.cu#L1-L147
  role: implementation
- key: src-mb-scheduler-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/scheduler/Makefile#L1-L5
  role: constraint
- key: src-mb-wmma-max
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma/wmma_maxflops.cu#L76-L160
  role: implementation
- key: src-mb-wmma-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma/Makefile#L1-L5
  role: constraint
- key: src-mb-wmma-align
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma_align/wmma_align.cu#L1-L100
  role: implementation
- key: src-mb-wmma-flops
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma_flops/wmma_flops.cu#L1-L114
  role: implementation
- key: src-mb-wmma-flops-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma_flops/Makefile#L1-L5
  role: constraint
- key: src-mb-wmma-lat
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma_latency/wmma_latency.cu#L1-L83
  role: implementation
- key: src-mb-wmma-lat-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma_latency/Makefile#L1-L5
  role: constraint
- key: src-mb-d2d
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/d2d_memcpy/d2d_memcpy.cu#L1-L194
  role: implementation
- key: src-mb-d2d-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/d2d_memcpy/Makefile#L1-L7
  role: constraint
- key: src-mb-dram
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/dram_bandwidth/dram_bandwidth.cu#L1-L89
  role: implementation
- key: src-mb-dram-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/dram_bandwidth/Makefile#L1-L7
  role: constraint
- key: src-mb-gl
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency/global_latency.cu#L1-L141
  role: implementation
- key: src-mb-gl-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency/Makefile#L1-L5
  role: constraint
- key: src-mb-gls
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency_sweep/global_latency_sweep.cu#L1-L175
  role: implementation
- key: src-mb-gls-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency_sweep/Makefile#L1-L5
  role: constraint
- key: src-mb-gs1
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_1sm/global_strided_1sm.cu#L1-L133
  role: implementation
- key: src-mb-gs1-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_1sm/Makefile#L1-L5
  role: constraint
- key: src-mb-gsf
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_full/global_strided_full.cu#L1-L95
  role: implementation
- key: src-mb-gsf-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_strided_full/Makefile#L1-L5
  role: constraint
- key: src-mb-shared
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/shared/shared_latency/shared_latency.cu#L1-L141
  role: implementation
- key: src-mb-shared-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/shared/shared_latency/Makefile#L1-L7
  role: constraint
- key: src-mb-gpuinfo
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/system/gpu_info/gpu_info.cu#L1-L27
  role: implementation
- key: src-mb-gpuinfo-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/system/gpu_info/Makefile#L1-L7
  role: constraint
- key: src-mb-launch
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/system/kernel_launch/kernel_launch.cu#L1-L93
  role: implementation
- key: src-mb-launch-makefile
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/system/kernel_launch/Makefile#L1-L11
  role: constraint
- key: src-mb-wiki-index
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/index.md#L45-L48
  role: reference
- key: src-mb-wiki-arch-bench
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L144-L165
  role: reference
- key: src-mb-wiki-arch-storage
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L72-L87
  role: reference
- key: src-mb-wiki-summary
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L7-L32
  role: reference
aliases:
- C500 microbenchmark suite
- C500 微基准套件
- microbenchmark 16 programs
- l2_lat_roofline
- global_latency_sweep
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: mb-program-inventory
  kind: config
  section: 程序清单与测法
  scope:
    platforms:
    - c500
  evidence:
  - src-mb-makefile
  - src-mb-common-mk
  - src-mb-wiki-index
  - src-mb-wiki-arch-bench
  - src-mb-gpuinfo
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/Makefile#L1-L20
  note: 源仓微基准目录实有 16 个 .cu（cache 1、compute 6、memory 6、shared 1、system 2）与 15 个 leaf Makefile，wmma_align 只有 .cu 没有 Makefile；根 Makefile 用 wildcard src/*/* 枚举子目录并逐个 make -C，VENDOR 默认为非 METAX 的 nvcc 分支，METAX 分支用 cucc + `-D_METAX -mllvm --metaxgpu-opt-private=memcpy2loadstore`，且 METAX 只定义 asm 目标；wiki/index.md 写“13 个测试程序”，arch 页微基准表引用的 l2_latency/l2_bandwidth/dram_latency 三个程序目录不在仓内（实际只有 l2_lat_roofline 与 dram_bandwidth）。本卡文件清点未发现结果 CSV/输出/日期产物。
- id: mb-device-query-hardcode
  kind: code
  section: 构建分支与移植状态
  scope:
    platforms:
    - c500
  evidence:
  - src-mb-devq
  - src-mb-l2-devq
  - src-mb-wiki-summary
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h#L10-L129
  note: 公共头在非 `_METAX` 分支下 kWarpSize=32、`_METAX` 下 kWarpSize=64，未定义目标时编译期报错；`_METAX` 分支把 CoreFrequency 硬编码为 1125 MHz，注释称取值来自 `mx-smi --show-dpm all` 的 xcore 最大值行，并称典型 C500 为 1125 MHz、C550 为 1500 MHz；另一分支才读 deviceProp.clockRate。l2_lat_roofline 自带局部 deviceQuery.h 用 CLK_FREQUENCY=1410 MHz 且把 Warp 当 32（ThreadsPerWarp=32），与公共头不一致。两者都不是运行时属性探测结果，不能当实测频率。
- id: mb-build-defects
  kind: config
  section: 构建分支与移植状态
  scope:
    platforms:
    - c500
  evidence:
  - src-mb-makefile
  - src-mb-common-mk
  - src-mb-l2-makefile
  - src-mb-float-makefile
  - src-mb-scheduler-makefile
  - src-mb-wmma-makefile
  - src-mb-wmma-flops-makefile
  - src-mb-wmma-lat-makefile
  - src-mb-d2d-makefile
  - src-mb-dram-makefile
  - src-mb-gl-makefile
  - src-mb-gls-makefile
  - src-mb-gs1-makefile
  - src-mb-gsf-makefile
  - src-mb-shared-makefile
  - src-mb-gpuinfo-makefile
  - src-mb-launch-makefile
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/Makefile#L1-L20
  note: 根 Makefile 的 wildcard 含无 Makefile 的 wmma_align，make all 会在该子目录失败；common.mk 的 GENCODE_SM89 连续赋值两次（后值覆盖前值）；多处 leaf Makefile 把 NVCC_FLGAS（拼写错误）而不是编译器变量写入却未被 common.mk 引用，因此 -dlcm=cv/-dscm=wt/-O0/--ptxas-options=-v 等标志不生效；common.mk 的 exe 规则仍拼接非 METAX 架构变量（源码 :14,29 的 *_ARCH 变量，METAX 下为空），METAX 没有 ptx/ncu/ncu_section 目标；memory/global_latency/Makefile 的 SRC/EXE 指向 global_latency_sweep.cu/.exe，不编译 global_latency.cu。
- id: mb-compile-defects
  kind: code
  section: 构建分支与移植状态
  scope:
    platforms:
    - c500
  evidence:
  - src-mb-l2-cu
  - src-mb-l2-devq
  - src-mb-l2-build
  - src-mb-l2-plot
  - src-mb-gl
  - src-mb-gls
  - src-mb-d2d
  - src-mb-shared
  - src-mb-wmma-align
  - src-mb-launch
  - src-mb-scheduler
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency/global_latency.cu#L1-L141
  note: 编译层面存在多处硬缺口：l2_lat_roofline.cu include 不存在的 ../../../hw_def/hw_def.h 且注释掉本地 deviceQuery.h 后仍调用 gpuErrchk；同目录 build.sh 编译不存在的 mem_lat_roofline.cu、链接 -lcudar；plot.py 读 mem_lat_roofline.csv 并硬编码 hline=1400 与 x/600。global_latency.cu 使用未定义的 gNumSM/gWarpSize（L82）、gCoreFrequency（L95）、InstPerThread/bw（L97、L133）；global_latency_sweep.cu 使用未定义的 gNumSM/gWarpSize（L99）与 gCoreFrequency（L134）；d2d_memcpy.cu 使用未定义的 gWarpSize（L52）、gNumSM（L94、L106、L109）、kNumSM（L110-111）；shared_latency.cu 使用未定义的 gMaxSharedMem（L123，公共头只定义 gDeviceParams.MaxSharedMem）。wmma_align.cu L8 重定义 kWarpSize=32（与 METAX 头 64 冲突）且无 Makefile；kernel_launch.cu 只含 cuda.h/stdio 却在 L55 用 sqrt，L10 使用 PTX `nanosleep.u32 1000`，L24-25 创建 stream1 后未销毁；scheduler.cu 在 L109-110 用局部 const 遮蔽 L9-11 的全局 kNumThreads/kNumWarps。以上说明套件“修复前不可编译/不可直接运行”，不是可用基线。
- id: mb-methodology-dce-and-size
  kind: code
  section: 方法学与口径缺陷
  scope:
    platforms:
    - c500
  evidence:
  - src-mb-gl
  - src-mb-gls
  - src-mb-gs1
  - src-mb-gsf
  - src-mb-scheduler
  - src-mb-wmma-flops
  - src-mb-wmma-lat
  - src-mb-dram
  - src-mb-float-h
  - src-mb-l2-cu
  - src-mb-wiki-arch-storage
  - src-mb-wiki-summary
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency_sweep/global_latency_sweep.cu#L52-L136
  note: DCE 防护多为恒假条件，编译器可消除循环结果：global_latency.cu:68 `tid > kThreadsPerWarp*blockDim.x`、global_latency_sweep.cu:76 `tid > kThreadsPerWarp*blockDim.x`、global_strided_1sm.cu:33 `tid > blockDim.x*gridDim.x`、global_strided_full.cu:25 `tid > kWarpSize*kWarpPerBlock`、scheduler.cu:46 `tid > blockDim.x`、wmma_flops.cu:48 `gid > blockDim.x`、wmma_latency.cu:46 `gid > blockDim.x`（共 7 处，配置下均不可能成立）。dram_bandwidth.cu:30 用数据相关条件 `*reinterpret_cast<uint32_t*>(&temp[i]) > blockDim.x*gridDim.x`，但 L56 只分配 kWarpSize*sizeof(DataType) 的 sink 而 L32 写索引按全数组偏移，一旦条件成立会越界；cudaMemset 清零后实际不写。l2_lat_roofline.cu:21-33 取 WarpsStart=4、WarpsEnd=65536、ThreadsPerWarp=32、IterCount=32（1 次初读+31 次循环），ArraySizeMax=32*1024*1024/8 个 uint64（32 MiB），注释却写 512MB 与 40MB L2、并称 ArraySizeMax<L2_SIZE，而 C500 arch 页写 L2 为 8MB；数组大于 L2 且线程宽固定 32。float_maxflops/maxflops.h 无 warmup、BlockNum=1、循环体 `temp += in1*in2` 中 in1/in2 循环不变，可能被折叠/保留为加法链，不能直接当 FMA 峰值。global_strided_1sm.cu:16 与 L83 组合 kWarpPerBlock=32 × kWarpSize=64 = 2048 threads/block（METAX
    下），超过源仓 SUMMARY 的 Max Threads/Block=1024。wmma_maxflops.cu:84 用 half 作累加器、L147 未乘 warp/wave 数；wmma_align.cu:57-58 仅 gid==0 调用 wmma::store_matrix_sync 且 store 16×8 数据，而 L69/L73 只分配 kWarpSize 个 R（32 个 float），输出缓冲越界；wmma_flops.cu:97 乘了 num_warps 但也受恒假 sink 影响。
- id: mb-unit-conventions
  kind: code
  section: 方法学与口径缺陷
  scope:
    platforms:
    - c500
  evidence:
  - src-mb-dram
  - src-mb-d2d
  - src-mb-gs1
  - src-mb-gsf
  - src-mb-gls
  - src-mb-shared
  - src-mb-l2-cu
  - src-mb-wmma-flops
  - src-mb-wmma-max
  - src-mb-float-h
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/dram_bandwidth/dram_bandwidth.cu#L1-L89
  note: 带宽单位多处混用。dram_bandwidth.cu:49/70 用 MiB 累计量除以 event 毫秒（MiB/ms）却在 L81/84/87 标 GB/s（1 MiB/ms=1.048576 GB/s，偏低约 4.7%），L71 的 max_bw=2*MemFrequency/1000*MemBitWidth/8 按 MHz 输入得到 GB/s，L72 的 percent 未输出；d2d_memcpy.cu:125 同样 size_data/time/1024/1024=MiB/ms 且只计单向字节（拷贝实际含读+写）；global_strided_1sm.cu:123 与 global_strided_full.cu:69,87 同为 footprint_MByte/milliseconds 标 GB/s；global_latency_sweep.cu:135 除以 1024^3 得到 GiB/s 却标 Bandwidth(GB/sec)。l2_lat_roofline.cu:164 用 bytes/(milliseconds*1e6) 是十进制 GB/s（正确形式）；该程序 sink 条件 `uid % ThreadsPerWarp == 0` 仅每 warp 的 lane0 写回（:116-122），不是恒假 sink，但 `Param_Struct::getDuration()` 遍历 WarpsEnd=65536 会读取未初始化的 startClk/stopClk（:67-75），且 32MiB 数组与 40MB L2 注释不符；shared_latency.cu:97 用 bytes/clock 得到 B/cycle（单位与标签一致）。float_maxflops/maxflops.h:66-69 用 FLOP/(ms*CoreFrequency*1000) 再乘 NumSM*CoreFrequency/1e6 打印 TFLOPS；wmma_maxflops.cu:147 漏乘 warp 数；wmma_flops.cu:97 乘 num_warps，但 guard 在 :48 恒假（`gid > blockDim.x`），结果可被编译器删除。
- id: mb-no-measured-outputs
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
  evidence:
  - src-mb-makefile
  - src-mb-common-mk
  - src-mb-wiki-arch-bench
  - src-mb-wiki-index
  - src-mb-wiki-summary
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L144-L165
  note: C500 微架构参考值（如 Shared Latency 64 cycle、L2 Latency 170 cycle、DRAM Latency 420 cycle、DRAM ~1843 B/cycle 等）只出现在 wiki 参考表中，源仓未附对应原始输出/CSV/复测日期；程序本身存在构建与编译缺陷、恒假 sink 与单位误标，本卡未编译或运行任何程序，不能把这些数字当作本套件产出的实测结果。另 arch 页同时写存储表 DRAM ~1843GB/s 与微基准表 1843 B/cycle，存在单位冲突（见硬件冲突登记卡）。
---
# C500 微基准测试套件：16 个程序的测法、METAX 构建分支与移植/口径缺陷

## 程序清单与测法

**直接结论**：该套件当前只有源码与缺陷盘点，修复构建、sink、单位、数组/线程数和缺失符号前，不能直接编译/运行或当作可信实测基线。

本卡盘点本地只读工作区 `metax_agent4kernel_all-master` 中 `metax_kernelopt_wiki/wiki/code/microbenchmark/` 下的源文件；全部来源走 `sources/evidence/agent4kernel-hw/manifest.tsv` 的哈希/行号定位，不复制源码。来源登记见 `sources/registry/agent4kernel-all.yaml`。

目录实有 **16 个 `.cu` 程序（cache 1、compute 6、memory 6、shared 1、system 2）与 15 个 leaf Makefile**；`src/compute/wmma_align/` 只有 `wmma_align.cu`，没有 Makefile。`wiki/index.md:48` 写的是“13 个测试程序”，`wiki/arch/c500-architecture.md:146-155` 的“测试程序”列还引用了 `cache/l2_latency`、`cache/l2_bandwidth`、`memory/dram_latency` 三个仓内不存在的目录名。构建入口 `Makefile:2` 用 `$(wildcard src/*/*)` 枚举所有二级子目录，`make all` 会尝试进入 `wmma_align` 并因缺少 Makefile 失败。

| 类别 | 程序 | 主要测法（源码要点） | 主要输出/口径问题 |
|---|---|---|---|
| cache | `l2_lat_roofline` | 指针追逐数组；`WarpsStart=4` 到 `WarpsEnd=65536` 的 2 倍模板；`ThreadsPerWarp=32`、`IterCount=32`、`ArraySizeMax=32*1024*1024/8` 个 uint64（32 MiB）；event 测时 + `clock` 取每 warp 最大周期；`bw=IterCount*NumWarps*ThreadsPerWarp*8/(ms*1e6)` | 缺 `hw_def.h`；注释写 512MB/40MB L2 与 32 MiB 实配不符；32 MiB > C500 8MB L2；硬编码 32 线程；局部 `deviceQuery.h` 1410 MHz；`build.sh`/`plot.py` 仍引用旧文件名 `mem_lat_roofline.*` 与 1400、x/600 |
| compute | `float_maxflops` | 1 block × `MaxThreadsPerBlock`；每线程 `temp += in1*in2` 循环 `REPEAT_TIMES=65536`；event 测时；打印 FLOP/clk/SM 与 Total TFLOPS | 无 warmup；`in1*in2` 循环不变；`_METAX` 频率硬编码 1125；只测单 block/单 AP 再乘 NumSM |
| compute | `scheduler` | 1 block ×1024 线程，1024 项 shared 初值 1；外层 `kIter=4096` 读 shared，内层 `NUM_COMPUTE` 1..20 次乘法；`clock64()` 取每 wave 时长；打印 compute2mem、event、clock64 max、std | 恒假 sink `tid > blockDim.x`；L109-110 局部变量遮蔽同名全局量；只能观察调度/依赖，不是通用算力 |
| compute | `wmma_maxflops` | `wmma::fragment` 16×16×16 half 输入、half 累加（L84）；`kIter=4096` 次 `mma_sync`；event 测时；`flops=2*M*N*K*kIter/(ms*1000*CoreFreq)` | 累加器为 half 非 FP32；L147 未乘 warp/wave 数；未初始化 d_a/d_b；`flops` 的单位/标签需复核 |
| compute | `wmma_align` | WMMA 16×8×8 half→float，1 block ×32 线程，`kIter=2048`，输入取 ±65504 边界值，`clock64()` 测每次迭代延迟并存结果 | 无 Makefile；L8 重定义 `kWarpSize=32`；仅 gid==0 做 16×8 `store_matrix_sync` 但 res_g 只分配 32 个 R（越界）；初始化仅按 fragment 元素个数写 |
| compute | `wmma_flops` | WMMA 16×16×16 half→float，1 block × `MaxThreadsPerBlock`，预热 1 次 + 计时 1 次，`kIter=4096`；`2*kIter*M*N*K*num_warps/total_time` 得 FLOP/AP/cycle | 恒假 sink `gid > blockDim.x`；依赖 max wave duration；未验证 fragment 初值（fill 0）对吞吐影响 |
| compute | `wmma_latency` | WMMA 16×16×16 half→float，1 block × `kWarpSize`（METAX 头下 64），`kIter=2048`，`clock64()` 差值除以 kIter 打印 latency(clk) | 恒假 sink `gid > blockDim.x`；注释 L8 保留被注释的 `kWarpSize=64`；未做 warmup |
| memory | `d2d_memcpy` | float4 16B 对齐拷贝；`InstPerThread` 模板 1/2/4/8/16；block 数扫 1..2×SM；每次 1 次 warmup + 20 次 event 平均；`size_data=SM*10MiB+512` | 未定义的 gWarpSize/gNumSM/kNumSM；带宽按 `size_data/time/1024/1024`（MiB/ms，单向）；DEBUG 校验把源和目标都设 0xff，弱校验 |
| memory | `dram_bandwidth` | 对 float / uint64_t / float4 分别测全局读带宽；每 block `kWarpPerBlock=16 × kWarpSize` 线程，`kIter=1024`、unroll 8；1 次单 block 预热 + 全 block 计时；打印 32/64/128-bit GB/s | `bw_sec=footprint_MByte/ms`（MiB/ms）标 GB/s；数据相关 guard 但 sink 缓冲只分配 `kWarpSize*sizeof(DataType)`；percent 计算未输出；`max_bw` 按 MHz/bit 公式 |
| memory | `global_latency` | 单 block（32×1）指针追逐全局数组；`array_len=1024`，stride 1/2/4；`kIter=1M`；event 测时打印 array bytes、InstPerThread、warps、stride、lat、bw | 未定义 gNumSM/gWarpSize/gCoreFrequency/InstPerThread/bw；Makefile 编的是 sweep 文件；恒假 sink；模板函数 `meansureLatency` 未用 |
| memory | `global_latency_sweep` | 模板 `InstPerThread` 16/32；warps 1/2/4；stride 1/2/4；`array_len` 4096 到 16777216 项（×8 步进，<32M）；每点 8 次 event 重复，输出均值与相对标准差；打印 latency cycles 与 GiB/s | 未定义 gNumSM/gWarpSize/gCoreFrequency；恒假 sink；带宽按 1024^3 得 GiB/s 却标 GB/sec；分配 256 MiB 数组 |
| memory | `global_strided_1sm` | 单 block，`kWarpPerBlock=32`，`kIter=2048`，stride 1..32；同时用 event 与 `clock()` 每 warp 首尾时间；带宽 `footprint_MByte/milliseconds_clock` | METAX 下 32×64=2048 threads/block > 1024；恒假 sink；MiB/ms 标 GB/s；`footprint_MByte` 未计 stride 访问跨度；`mem_bw_4` 未调用 |
| memory | `global_strided_full` | 单 block，`kWarpPerBlock=16`（C500 下 1024 线程），`kIter=2048`；offset 循环因 `kMaxOffset=0` 不执行，stride 1..32；event 测时；打印 BW(GB/s)、percent | 恒假 sink `tid > kWarpSize*kWarpPerBlock`；MiB/ms 标 GB/s；`max_bw` 比较与 percent 受单位不一致影响 |
| shared | `shared_latency` | 静态 shared 32 KiB（8192×uint32）指针追逐；warps 1/2/4/8，stride 仅 1（`kMaxStride=2`），`InstPerThread` 1/2/4/8/16/32；`kIter=1024`；`clock64()` 除以 kIter 得 latency；bw 用 bytes/clock 得 B/cycle | `assert(kSharedSize < gMaxSharedMem)` 引用未定义符号；仅 tid=0/wid=0 写 duration[0] 与 sink；静态 shared 初始化与循环边界依赖 blockDim；无预热/重复报告 |
| system | `gpu_info` | 打印设备名/compute capability 与 gDeviceParams 的 NumSM、WarpSize、MaxThreads/SM、MaxSharedMem、MaxWarps/SM、MaxReg/SM、MaxThreads/Block、MaxShared/Block、MaxReg/Block、CoreFrequency、L2Capacity、MemCapacity、MemFrequency、MemBitWidth、AsyncEngineCount | 直接打印公共头结构；`_METAX` 下 CoreFrequency 固定 1125，不反映当前上报 |
| system | `kernel_launch` | 空 kernel 与含 `nanosleep.u32 1000` 的 workKernel；block 数 1/4/16/64/256，workUnits 1/10/100/1000/10000；预热 10 次 + 计时 10 次；`overhead = kernelTime - workUnits/1000`（ms） | 只含 cuda.h/stdio 仍用 sqrt；PTX 专用 nanosleep 形态、在 METAX 下兼容性未证实；stream1 未销毁；overhead 扣减依赖 nanosleep 的 1us 假设 |

> 表内只是源码阅读结果，不含任何新测得数值。所有程序都使用 CUDA 风格接口（`cudaMalloc`/`cudaEvent`/`__global__` 等）与 PTX asm，在 METAX 分支能否编译/运行未经验证。

## 构建分支与移植状态

- **VENDOR 与 METAX 分支**：`common/common.mk:1` 的 `VENDOR` 默认值指向非 METAX 的 nvcc 分支；该分支定义 SM80/SM89 架构变量、ncu metrics 与 sections；METAX 分支（`:22-26`）只设 `CC := cucc` 与 `VENDOR_FLAGS ?= -D_METAX -mllvm --metaxgpu-opt-private=memcpy2loadstore`。`exe` 规则仍把非 METAX 架构变量 `*_ARCH`（见 common.mk:14,29）拼入命令行（METAX 为空），且 METAX 只在 `:53-55` 提供 `asm` 目标（`cucc -aop -S ...`），没有 ptx/ncu/ncu_section。根 Makefile 的 wildcard 枚举会在无 Makefile 的 `wmma_align` 上失败。
- **flags 失效**：`GENCODE_SM89` 在 `common.mk:12-13` 连续赋值两次；leaf Makefile 中 l2_lat_roofline、float_maxflops、dram_bandwidth、d2d_memcpy、shared_latency、gpu_info 写的是 `NVCC_FLGAS`（拼写错误），`common.mk` 从不引用该变量，因此 `-O0 -std=c++17 -Xptxas -dlcm=cv -Xptxas -dscm=wt`、`-Xptxas -dlcm=cg`、`--ptxas-options=-v` 都不会进入编译命令。
- **显式错误与缺失**：`memory/global_latency/Makefile:1-3` 把 SRC/EXE 指向 `global_latency_sweep.cu/.exe`；`l2_lat_roofline.cu:4,7` 注释掉本地 `deviceQuery.h` 并 include 不存在的 `../../../hw_def/hw_def.h`，但仍调用 `gpuErrchk`；`l2_lat_roofline/build.sh:1`（单行无换行）编译不存在的 `mem_lat_roofline.cu` 且链接 `-lcudar`；同目录 `plot.py:4-14` 读 `mem_lat_roofline.csv`、画 `y=1400` 与 `x/600`；`global_latency.cu`、`global_latency_sweep.cu`、`d2d_memcpy.cu`、`shared_latency.cu` 分别引用公共头未定义的符号（见证据 claim）。`wmma_align.cu:8` 的 `constexpr int kWarpSize = 32` 与公共头 `_METAX` 的 64 构成重定义；`kernel_launch.cu:10` 使用 PTX `nanosleep.u32 1000`、`:55` 使用 `sqrt` 但未包含 cmath、`:24-25` 创建 stream 未销毁；`scheduler.cu:109-110` 局部变量遮蔽同名全局变量。
- **设备查询硬编码**：公共头 `cudaDeviceQuery.h:10-18` 只按目标宏定 `kWarpSize`（非 `_METAX` 为 32、`_METAX` 为 64）；`:78-86` 在 `_METAX` 下把 `CoreFrequency` 写死为 1125，注释称来自 `mx-smi --show-dpm all` 的 `clock(MHz) xcore` 最大值行，并写典型 C500=1125 MHz、C550=1500 MHz；非 METAX 分支才读 `deviceProp.clockRate`。l2 局部 `deviceQuery.h:8` 另写 `CLK_FREQUENCY 1410`。这些只是源码常量/注释，不是设备查询输出；`gpu_info` 因此会把 1125 当成设备属性打印。

## 方法学与口径缺陷

- **DCE 防护失效（7 处恒假 sink）**：`global_latency.cu:68`、`global_latency_sweep.cu:76`、`global_strided_1sm.cu:33`、`global_strided_full.cu:25`、`scheduler.cu:46`、`wmma_flops.cu:48`、`wmma_latency.cu:46` 的 guard 在当前 launch 配置下不可能为真，结果不会被写回，编译器可删除 MMA/load 循环；`wmma_align` 的 store 只在 `gid==0`，且输出缓冲只分配 32 个元素却写 16×8 tile（越界）。`dram_bandwidth.cu:30` 使用数据相关的 guard（清零数据下不触发写），但 `:56` sink 只分配 `kWarpSize*sizeof(DataType)`，与 `:32` 的写索引范围不匹配；`float_maxflops/maxflops.h` 无 warmup 且 `in1*in2` 循环不变。正确写法与替代模式见 [gpu-microbenchmark-methodology](gpu-microbenchmark-methodology.md)。
- **数组规模与 L2 假设**：`l2_lat_roofline.cu:21-33` 固定 `ThreadsPerWarp=32`、`ArraySizeMax=32*1024*1024/8` 个 uint64（32 MiB），注释写“32*32*65536*8B = 512MB”并假设 L2 容量为 40MB（另一平台口径），既与实际 32 MiB 分配不符，也超过源仓 C500 arch 页写的 8MB L2（`c500-architecture.md:84`）。因此该程序即使修复编译也测不到“纯 L2 命中”条件；`build.sh`/`plot.py` 仍按旧 `mem_lat_roofline` 文件名和 1400 MB/s 量级画图。
- **单位与流量口径**：`dram_bandwidth.cu:49,70`、`d2d_memcpy.cu:125`、`global_strided_1sm.cu:123`、`global_strided_full.cu:69,87` 都是“MiB / ms”却标 GB/s（乘 1.048576 才是十进制 GB/s）；`global_latency_sweep.cu:135` 用 `1024^3` 得 GiB/s 却标 GB/sec；`l2_lat_roofline.cu:164` 的 bytes/(ms*1e6) 才是十进制 GB/s（该程序 sink 仅在 `uid % ThreadsPerWarp == 0` 的 lane0 写回，不是恒假；但 getDuration 按 WarpsEnd=65536 读取 startClk/stopClk，多数未初始化）。`d2d_memcpy` 只按单向 `size_data` 计带宽，而 device-to-device 拷贝同时包含读与写；`global_strided_*` 计算 footprint 时未乘 stride，stride>1 时访问跨度不同。`dram_bandwidth.cu:71` 的 `max_bw = 2*MemFrequency/1000*MemBitWidth/8` 以 MHz 输入得到 GB/s，但 `bw_sec` 是 MiB/ms，`percent` 因单位不一致不可用（且未打印）。`shared_latency.cu:97` 用 bytes/cycle 打印 B/cycle，单位一致。
- **线程数与架构假设**：`global_strided_1sm.cu:16,83` 在 METAX 下请求 `32*64=2048` threads/block，超过源仓 `SUMMARY.md:14` 的 Max Threads/Block=1024；l2/global_latency/shared_latency 等硬编码 `kThreadsPerWarp=32` 或 `ThreadsPerWarp=32`，与 C500 `warpSize=64` 不符；`wmma_maxflops.cu:84` 用 half 累加器、`:147` 未乘 warp 数；`kernel_launch.cu:10` 的 PTX `nanosleep.u32 1000` 在 MACA 兼容层的支持未验证。
- **输出校验弱**：`d2d_memcpy.cu` 的 DEBUG 路径先把 `a_d`/`dst` 同时 memset 为 0xff，复制后只查 `dst_h[i] != 0xff`，源与目标同为 0xff 时复制失败也会通过；`wmma_maxflops.cu` 的 d_a/d_b 未初始化；`shared_latency.cu:70` 仅 tid=0/wid=0 写 duration[0] 与 sink；各程序只打印 CSV/stdout，没有保存带日期的原始输出文件。

## 适用条件与反例

- **当前不可直接引用为实测/可运行**：源仓只有源码、Makefile 与少量 plot 脚本，本卡未编译、未运行、未在 C500 上执行任何程序；`wiki/index.md:48` 写 13 个程序而实际 16 个 `.cu`，arch 页面引用的 l2_latency/l2_bandwidth/dram_latency 并不存在。任何引用这些程序的吞吐/延迟数字前，必须先修复错误、补齐 Makefile 与头文件依赖，并保留原始输出。
- **不要把 arch 页参考值当本套件结果**：`c500-architecture.md:144-156` 的 64/170/420 cycles 与 1843 B/cycle 等没有对应的原始产物；同页存储表 `:85` 写 `~1843GB/s`，微基准表 `:155` 写 `1843 B/cycle`，单位互相冲突；`hw-limitations.md:56` 又写 ~955MHz 与约 1200 bytes/cycle。值是 source-reported 参考口径，不是本套件复现结果。
- **不把硬编码频率当设备属性**：`cudaDeviceQuery.h:78-83` 在 `_METAX` 固定 1125 MHz（注释 C500 1125/C550 1500），l2 局部头写 1410 MHz；`gpu_info` 打印的是这个常量而不是查询值。复测时应改用 `cudaGetDeviceProperties`/`mx-smi --show-dpm all` 等目标机读数并记录。
- **不要把 C500 数值外推到 C550**：源仓没有 C550 微基准参考表与运行记录；`cudaDeviceQuery.h:82` 只出现一条 C550 1500MHz 注释。C550 边界见 [c550](../../../metax/hardware/guides/c550.md) 与 [c500-to-c550](../interoperability/c500-to-c550.md)。
- **反例（最小修正清单）**：Makefile 统一拼写并真正引用 flags、删除或补建 `wmma_align/Makefile`、为 `global_latency` 选择正确 SRC、补 `hw_def.h` 或删除 include、定义缺失符号或改用 `gDeviceParams`、把 `_METAX` 的频率改为设备探测、用数据相关且缓冲尺寸匹配的 sink、按实际 `kWarpSize` 选线程数（C500 block ≤1024）、统一用十进制 GB/s 并同时报告读写字节口径、缩小 l2 数组到 L2 以内并移除 40MB 注释。完整方法学见 [gpu-microbenchmark-methodology](gpu-microbenchmark-methodology.md)。

## 证据与验证边界

- 本卡所有结论来自本地只读工作区 `metax_agent4kernel_all-master` 的实际文件行；文件列表、逐文件 SHA-256 与行数见 `sources/evidence/agent4kernel-hw/manifest.tsv`，来源登记见 `sources/registry/agent4kernel-all.yaml`。
- 本卡只做文件清点与静态阅读；未编译、未运行、未连接设备、未产生新测量结果。表内“程序测法”是源码意图，不代表程序已正确编译或输出可信数字。
- 未复制原文源码或大表；正文只引用常量名、符号、行号与简短数值。若需核实行号，请按 `manifest.tsv` 中的相对路径回到只读工作区。
- 范围与验证边界：只覆盖源仓 `metax_kernelopt_wiki/wiki/code/microbenchmark` 当前文件；C550/C600-U 未覆盖；编译/运行可行性需目标工具链（mxcc/cucc 版本）实测确认；参考表数值属 source-reported，冲突项（1125/955/1410、1843 B/cycle vs GB/s、L2 大小等）未在本卡裁决，见 [hardware-conflict-register-and-verification-plan](../../../metax/hardware/guides/hardware-conflict-register-and-verification-plan.md)。

## 相关卡与参考

- [gpu-microbenchmark-methodology](gpu-microbenchmark-methodology.md) — 通用的延迟/带宽/吞吐/launch 测量协议、计时统计、DCE 防护、单位换算与设备属性实探。
- [hw-c500](../../../metax/hardware/guides/c500.md) · [hw-memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md) · [maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md) · [hw-matrix-compute](../../../metax/hardware/guides/matrix-compute.md)
- [c500-constraints-cheatsheet](../../../metax/hardware/guides/c500-constraints-cheatsheet.md) · [c500-measured-observations-and-methodology](../../../metax/hardware/guides/c500-measured-observations-and-methodology.md) · [hardware-conflict-register-and-verification-plan](../../../metax/hardware/guides/hardware-conflict-register-and-verification-plan.md)
- [memory-bound](../runbooks/memory-bound.md) · [occupancy-tuning](../optimizations/occupancy-tuning.md) · [roofline-and-arithmetic-intensity](../../../inference/shared/concepts/roofline-and-arithmetic-intensity.md)
- 来源定位：`metax_kernelopt_wiki/wiki/code/microbenchmark/**`，`metax_kernelopt_wiki/wiki/index.md:45-48`，`metax_kernelopt_wiki/wiki/arch/c500-architecture.md:144-165`，`metax_kernelopt_wiki/wiki/SUMMARY.md:7-32`（本地清单 `sources/evidence/agent4kernel-hw/manifest.tsv`）。
