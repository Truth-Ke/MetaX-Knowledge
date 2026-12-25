---
type: Guide
title: 'maca-samples 运行时惯用法：IPC 跨进程、Graph/Stream Capture、MCRTC 与多卡 MCCL/MPI 样例'
description: '固定源码 maca-samples@e6de14cc 的运行时 API 审计：0_Introduction 下 Graph 显式 API 与 stream capture、simpleIPC 的 mcIpcMemHandle/mcIpcEventHandle + 64 MiB 轮转、singleProcessMultiGpus 实际使用 MCCL 组通信、simpleMultiGpusProcess 的 MPI 进程仅作启动器且按流重置 errors、vectorAdd_mcrtc 的 bitcode 编译/模块加载及泄漏、asyncExec/asyncMemcpy/asyncMemset 的流有序分配器与非对齐 memset、profilerScope 的 mcProfilerStart/Stop 与 mcProfiler.json；列出每个样例的同步协议、边界与反例；status draft，源码核验、未上机。'
tags:
- task.lookup
- task.implementation
- task.validation
- topic.runtime
- topic.architecture
- topic.data_movement
- topic.parallelism
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: maca-makefile
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/dynamicParallelism/Makefile#L28-L48
  locator: 0_Introduction/dynamicParallelism/Makefile
  role: constraint
- key: maca-graph-scratch
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp#L89-L159
  locator: 0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp
  role: example
- key: maca-graph-capture
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L89-L160
  locator: 0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp
  role: example
- key: maca-dynamic-parallelism
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/dynamicParallelism/dynamicParallelism.cpp#L37-L105
  locator: 0_Introduction/dynamicParallelism/dynamicParallelism.cpp
  role: example
- key: maca-ipc-child
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/simpleIPC/simpleIPC.cpp#L110-L199
  locator: 0_Introduction/simpleIPC/simpleIPC.cpp
  role: example
- key: maca-ipc-parent
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/simpleIPC/simpleIPC.cpp#L285-L347
  locator: 0_Introduction/simpleIPC/simpleIPC.cpp
  role: example
- key: maca-single-multi
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/singleProcessMultiGpus/singleProcessMultiGpus.cpp#L157-L380
  locator: 0_Introduction/singleProcessMultiGpus/singleProcessMultiGpus.cpp
  role: example
- key: maca-mpi-multi
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/simpleMultiGpusProcess/simpleMultiGpusProcess.cpp#L30-L169
  locator: 0_Introduction/simpleMultiGpusProcess/simpleMultiGpusProcess.cpp
  role: example
- key: maca-pinned
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/pinnedMemory/pinnedMemory.cpp#L28-L110
  locator: 0_Introduction/pinnedMemory/pinnedMemory.cpp
  role: example
- key: maca-unified
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/unifiedMemory/unifiedMemory.cpp#L55-L130
  locator: 0_Introduction/unifiedMemory/unifiedMemory.cpp
  role: example
- key: maca-mcrtc-host
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp#L35-L120
  locator: 0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp
  role: example
- key: maca-mcrtc-helper
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/Common/mcrtc_helper.h#L52-L160
  locator: Common/mcrtc_helper.h
  role: implementation
- key: maca-mcrtc-kernel
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd_mcrtc/vectorAdd_kernel.maca#L27-L36
  locator: 0_Introduction/vectorAdd_mcrtc/vectorAdd_kernel.maca
  role: example
- key: maca-async-exec
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncExec/asyncExec.cpp#L44-L77
  locator: 0_Introduction/asyncExec/asyncExec.cpp
  role: example
- key: maca-async-memcpy
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L43-L77
  locator: 0_Introduction/asyncMemcpy/asyncMemcpy.cpp
  role: example
- key: maca-async-memset
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncMemset/asyncMemset.cpp#L40-L95
  locator: 0_Introduction/asyncMemset/asyncMemset.cpp
  role: example
- key: maca-profiler-scope
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/profilerScope/profilerScope.cpp#L55-L90
  locator: 0_Introduction/profilerScope/profilerScope.cpp
  role: example
- key: maca-profiler-json
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/profilerScope/mcProfiler.json#L1-L35
  locator: 0_Introduction/profilerScope/mcProfiler.json
  role: reference
- key: maca-readme
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://gitee.com/metax-maca/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/README.md#L1-L49
  locator: 0_Introduction/README.md
  role: reference
aliases:
- maca-samples IPC graph mcrtc
- maca-samples stream capture
- maca-samples mcIpcMemHandle
- maca-samples mcrtc bitcode
- maca-samples multi-GPU MCCL
- maca-samples dynamic parallelism
- maca-samples async allocator
- maca-samples profiler scope
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: samples-scope-and-build
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - maca-makefile
  - maca-readme
  - maca-pinned
  - maca-graph-scratch
  note: maca-samples 的 0_Introduction 样例统一用 MACA_PATH?=/opt/maca、MXCC=$(MACA_PATH)/mxgpu_llvm/bin/mxcc、MXCCFLAGS=-x maca 构建，没有统一 CMake；样例是 API 用法展示而非性能基准（pinnedMemory README 明示不含与 malloc 的性能比较），且绝大多数样例不检查 API 返回码。Graph 有显式 mcGraphCreate/mcGraphAdd* 与 mcStreamBeginCapture 两条路径，二者都走 mcGraphInstantiate + mcGraphLaunch。
- id: sample-api-regimes
  kind: code
  section: 样例 Shape/API 与同步协议切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - maca-graph-scratch
  - maca-graph-capture
  - maca-ipc-child
  - maca-ipc-parent
  - maca-single-multi
  - maca-mpi-multi
  - maca-mcrtc-host
  - maca-mcrtc-helper
  - maca-async-exec
  - maca-async-memcpy
  - maca-async-memset
  - maca-profiler-scope
  note: 各样例的协议不同：Graph 显式 API 用 node 依赖表（2 个 memcpy 节点并行 → kernel → 1 个 memcpy）；stream capture 用 fork/join 事件把 3 条流并入图；simpleIPC 用共享内存结构保存 IPC mem/event handle，子进程轮转 bufferId=(i+id)%procCount 并用 mcStreamWaitEvent/mcEventRecord + CPU sense barrier；singleProcessMultiGpus 实际用 MCCL 的 group 通信；simpleMultiGpusProcess 用 MPI 启动但每个进程访问所有设备；vectorAdd_mcrtc 用 mcrtc 编 bitcode 后 mcModuleLoadData/GetFunction/LaunchKernel；asyncExec 用 mcMallocAsync/mcFreeAsync(NULL stream)；asyncMemcpy 混合自定义 stream 拷贝与默认 stream kernel；asyncMemset 测试 1..3 字节非对齐偏移；profilerScope 用 mcProfilerStart/Stop 限定采集区间。
- id: sync-and-hardware-equations
  kind: code
  section: 硬件约束方程与执行流
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - maca-ipc-child
  - maca-ipc-parent
  - maca-single-multi
  - maca-mcrtc-host
  - maca-async-exec
  - maca-async-memcpy
  - maca-async-memset
  note: IPC 的每个设备缓冲为 64 MiB、最多 32 设备，子进程用 mcOccupancyMaxActiveBlocksPerMultiprocessor(simpleKernel,128,0)*multiProcessorCount 计算 grid，128 threads/block，grid-stride 写满 64 MiB；MCRTC 样例 numElements=50000、block=256、grid=ceil(50000/256)=196；asyncExec 4096 floats×20 次 mcMallocAsync/mcFreeAsync，期望 190；asyncMemcpy 512 KiB host 为 pageable malloc；asyncMemset 1 MiB、offset=3..0；singleProcessMultiGpus 设 size=GRID_SIZE*BLOCK_SIZE=4、nstreams=2，每流 blockSize=1、threadSize=2，kernel 仅 thread0 累加 2*d_A[0]，两个流合计 4*d_A[0]。
- id: boundary-counterexamples
  kind: code
  section: IPC、Graph、MCRTC 的边界与反例
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - maca-ipc-parent
  - maca-graph-capture
  - maca-mcrtc-helper
  - maca-mpi-multi
  - maca-async-memcpy
  - maca-profiler-json
  note: 边界包括 simpleIPC 只在 unifiedAddressing、mcComputeModeDefault、双向 mcDeviceCanAccessPeer 的设备上运行，ARM 直接 EXIT_WAIVED，父进程还会对每对设备双向 mcDeviceEnablePeerAccess；stream capture 的 forkEvent/memcpyEvent1/2 创建后未销毁，且用 pageable host 内存做异步拷贝；mcrtc_helper 不调用 mcrtcDestroyProgram、loadCode 不 mcModuleUnload、compileParams[1] 未初始化、MCRTC_SAFE_CALL 的标签误写为 mcrtcCompileProgram；simpleMultiGpusProcess 读取 MPI rank/nRanks 但不按 rank 划分设备，errors 在每个流校验前重置为 0；asyncMemcpy 用 pageable host + 默认流 kernel 与自定义流拷贝混用；profilerScope 的 mcProfiler.json 动作链包含 config/disable/kernel_collect/read_dump/enable。
- id: pitfalls-table
  kind: code
  section: Trick / 陷阱五问速记表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - maca-graph-scratch
  - maca-graph-capture
  - maca-ipc-child
  - maca-single-multi
  - maca-mpi-multi
  - maca-mcrtc-helper
  - maca-async-memcpy
  - maca-profiler-scope
  note: 五问速记覆盖 kernelParams 参数指针生命周期、stream capture 事件与 pageable 内存、IPC 设备对等性与 32 设备上限、MCCL/MPI 设备划分与 errors 重置、mcrtc 模块/program 泄漏、默认流与自定义流混用、mcProfilerStart/Stop 只影响采集区间；所有判断均来自固定源码，未在 C500 上执行。
---

# maca-samples 运行时惯用法：IPC、Graph、MCRTC 与多卡样例

本卡审计固定快照 `maca-samples@e6de14cc4d9248768d066a1475450ed7705fd766` 的 `0_Introduction` 样例。它们展示 MACA Runtime API 的最小用法，不是性能基准；与 [MACA Runtime API 调用顺序卡](runtime-api-overview.md) 和 [gpuBenchmark/maca-samples 微基准方法论](../../../metax/hardware/guides/gpubenchmark-and-maca-samples-microbench-methodology.md) 互补。硬件口径（C500 wave=64、1024 threads/block、2048 threads/AP、64 KiB shared/AP、8 MiB L2）见 [C500 硬件卡](../../../metax/hardware/guides/c500.md)。

## 核心结论

- **样例构建方式统一但无统一构建系统**：所有样例 Makefile 均设 `MACA_PATH ?= /opt/maca`、`MXCC=$(MACA_PATH)/mxgpu_llvm/bin/mxcc`、`MXCCFLAGS := -x maca`，并传 `--maca-path=$(MACA_PATH)`；没有顶层 CMake，也没有统一的错误检查框架（`maca-samples/0_Introduction/dynamicParallelism/Makefile:28-48`）。
- **Graph 有两种构造路径**：显式 API 用 `mcGraphCreate` + `mcGraphAddMemcpyNode1D`/`mcGraphAddKernelNode` + 依赖数组 + `mcGraphInstantiate`（5 参数形式）+ `mcGraphLaunch`；stream capture 用 `mcStreamBeginCapture(..., mcStreamCaptureModeGlobal)`，通过 `mcEventRecord`/`mcStreamWaitEvent` 把 3 条流 fork/join 后 `mcStreamEndCapture` 得到图（`maca-samples/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp:89-159`、`maca-samples/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:89-160`）。
- **simpleIPC 是跨进程 IPC 的完整状态机**：父进程在 POSIX 共享内存里填 `mcIpcMemHandle_t`/`mcIpcEventHandle_t` 并 spawn 子进程；子进程 `mcIpcOpenMemHandle(..., mcIpcMemLazyEnablePeerAccess)`、`mcIpcOpenEventHandle`，用 `mcStreamWaitEvent`/`mcEventRecord` 按 `(i+id)%procCount` 轮转 64 MiB 缓冲，并用 CPU sense-reversing barrier 保证跨进程进度（`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:110-199`、`285-347`）。
- **两个多卡样例的通信模型不同**：`singleProcessMultiGpus` 实际包含 `"mccl.h"`，用 `mcclCommInitAll`、`mcclGroupStart/End`、`mcclSend`/`mcclRecv`/`mcclBroadcast` 完成 root→workers 分发、gather 标量与参数广播；`simpleMultiGpusProcess` 只用 MPI 启动多个进程，**每个进程都用 `mcSetDevice(i/2)` 访问全部设备**，MPI rank 不参与设备划分，且每个流校验前把 `errors` 重置为 0（`maca-samples/0_Introduction/singleProcessMultiGpus/singleProcessMultiGpus.cpp:157-380`、`maca-samples/0_Introduction/simpleMultiGpusProcess/simpleMultiGpusProcess.cpp:30-169`）。
- **MCRTC 是 runtime compilation 路径**：`compileFileToBitcode` 调 `mcrtcCreateProgram`、`mcrtcCompileProgram`、打印日志、`mcrtcGetBitcodeSize/GetBitcode`；`loadCode` 调 `mcModuleLoadData` 并释放 bitcode；host 用 `mcModuleGetFunction("vectorAdd")` 与 `mcModuleLaunchKernel` 启动（`maca-samples/Common/mcrtc_helper.h:52-160`、`maca-samples/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp:35-120`）。样例没有 `mcrtcDestroyProgram`、`mcModuleUnload`，是明确的资源泄漏。
- **异步/分配器样例暴露契约细节**：`asyncExec` 用流有序的 `mcMallocAsync`/`mcFreeAsync`（NULL stream）；`asyncMemcpy` 把 pageable `malloc` 主机内存、默认流 kernel 与自定义 stream 上的 `mcMemcpyAsync` 混用；`asyncMemset` 测试设备指针偏移 1..3 字节的非对齐 memset 与 offset=0 的零长度 memset；三者都没有 API 返回码检查（`maca-samples/0_Introduction/asyncExec/asyncExec.cpp:44-77`、`asyncMemcpy/asyncMemcpy.cpp:43-77`、`asyncMemset/asyncMemset.cpp:40-95`）。
- **profiler 范围样例是 API 语义示例**：`mcProfilerStart/Stop` 只圈定采集区间，样例一共启动 9 个 kernel（scope1 内 3 个、scope2 内 2 个、区间外 4 个）；`mcProfiler.json` 给出 action 链与 CE/RM 的 perfList 事件 ID（`maca-samples/0_Introduction/profilerScope/profilerScope.cpp:55-90`、`maca-samples/0_Introduction/profilerScope/mcProfiler.json:1-35`）。

## 样例 Shape/API 与同步协议切换表

| 样例 | 核心 API / 路径 | 同步 / 内存协议 | 关键参数 | 源码边界与切换条件 |
|---|---|---|---|---|
| Graph 显式 API（`UseGraphApi`） | `mcGraphCreate`、`mcGraphAddMemcpyNode1D`、`mcGraphAddKernelNode`、`mcGraphInstantiate`、`mcGraphLaunch` | 两个 H2D memcpy 节点并行 → kernel 节点（依赖两个 memcpy）→ D2H memcpy 节点；`mcStreamSynchronize` 后 `mcGraphExecDestroy`/`mcGraphDestroy`/`mcStreamDestroy` | kernel `gridDim(1,1,1)`、`blockDim(256,1,1)`、`sharedMemBytes=0`；`void *kernArgs[5]={&deviceA,&deviceB,&deviceC,&width,&height}`；源码注释提示参数指针易错 | 无 API 返回码检查；`mcGraphInstantiate` 使用 5 参数旧签名；`kernArgs` 是栈数组，必须在 `mcGraphAddKernelNode` 调用期间保持有效（`maca-samples/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp:89-159`） |
| Graph stream capture（`UseStreamCapture`） | `mcStreamBeginCapture`/`mcStreamEndCapture`、`mcEventRecord`、`mcStreamWaitEvent` | `graphStream` 记录 `forkEvent`；`memcpyStream1/2` 等待 `forkEvent` 后各自做 H2D 异步拷贝并记录 `memcpyEvent1/2`；`graphStream` 等待两事件后启动 kernel 与 D2H 拷贝；`mcStreamEndCapture` 得到图 | 3 条流、3 个事件；H2D 使用 pageable `hostA/hostB`；kernel 在 `graphStream` 上启动 | 事件创建后未 `mcEventDestroy`（泄漏）；pageable 内存上的 `mcMemcpyAsync` 可能按同步拷贝处理；capture 期间不允许不支持的同步 API（`maca-samples/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:89-160`） |
| Dynamic parallelism | 父 kernel 内 `partial_sum<<<1,1>>>` 启动子 kernel | 每个父线程先把 `dst[tid]=1`，再启动子 kernel；子 kernel 写 `output[tid]` 或按 `b<i` 累加 `input[b]`；host 用 `mcMemcpy` 同步回读并校验 | 父 grid 8 blocks×128 threads=1024 线程；子 grid 1×1 | Makefile 只显示 `-x maca`，未显式列出动态并行的设备链接/分离编译选项；若在 C500 失败先查编译选项与运行时支持（`maca-samples/0_Introduction/dynamicParallelism/dynamicParallelism.cpp:37-105`、`maca-samples/0_Introduction/dynamicParallelism/Makefile:28-48`） |
| simpleIPC | `mcIpcGetMemHandle`/`mcIpcOpenMemHandle`、`mcIpcGetEventHandle`/`mcIpcOpenEventHandle`、`mcEventCreate(mcEventDisableTiming\|mcEventInterprocess)`、`mcStreamCreateWithFlags(mcStreamNonBlocking)` | 共享内存保存 `nprocesses/barrier/sense/devices[32]/memHandle[32]/eventHandle[32]`；子进程每轮 `bufferId=(i+id)%procCount`，`mcStreamWaitEvent(stream,events[bufferId],0)` → `simpleKernel` 填充 64 MiB → `mcEventRecord` → CPU `barrierWait`（sense-reversing） | `DATA_SIZE=64ULL<<20`（64 MiB）、`MAX_DEVICES=32`、子进程 `threads=128`、`blocks=occupancy*multiProcessorCount`；父进程全部设备分配 64 MiB | 父进程要求 `prop.unifiedAddressing`、`prop.computeMode==mcComputeModeDefault`、双向 `mcDeviceCanAccessPeer`，并双向 `mcDeviceEnablePeerAccess`；ARM 直接 `EXIT_WAIVED`；无设备时 `EXIT_WAIVED`；fork 需 exec（spawnProcess 已 exec）（`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:110-199`、`285-347`） |
| singleProcessMultiGpus（MCCL） | `mcclCommInitAll`、`mcclGroupStart/End`、`mcclSend`/`mcclRecv`/`mcclBroadcast`、`mcclCommDestroy`；kernel 用 `atomicAdd` | root 设 `srcData[ranks][size]`，group 内对每个 rank `mcclSend(srcData[i],...,i,comms[0],s[0])` + `mcclRecv(recvbuff[i],...,0,comms[i],s[i])`；stream sync 后每卡 2 条流启动 `data_parallel`；gather 每个 rank 的标量到 root，`data_parallel_B<<<1,ranks>>>` 用 `atomicAdd` 汇总；`mcclBroadcast` 回传参数 | `DATA_TYPE=7`→`mcclFloat32`；`GRID_SIZE=2`、`BLOCK_SIZE=2`、`NUM_STREAMS=2`；`size=4`；每流 `blockSize=size/(nstreams*threadSizePerBlock)=1`、`threadSize=2`；仅 thread0 执行 `*out += n*d_A[0]`，每流加 2 倍，两流合计 4 倍 | 需要 `ndevs>=2`；`matchMcclDataType` 覆盖 0..9（int8..bfloat16）；所有 MCCL 调用未检查返回码；`srcData`/`d_out` 等分配按 rank 手动释放（`maca-samples/0_Introduction/singleProcessMultiGpus/singleProcessMultiGpus.cpp:157-380`） |
| simpleMultiGpusProcess（MPI） | `MPI_Init/Finalize` + MACA runtime 多流；`vectoradd_kernel<<<dim3(32,1),dim3(32,1),0,streams[i]>>>` | host 对 4 条流各分配 `buffer_size=1024` 元素，`mcStreamCreate` 后用 `mcMemcpyAsync` H2D 并启动 kernel；逐流 `mcMemcpyAsync` D2H + `mcStreamSynchronize` 校验 | `MAX_NUM_STREAM=10`、`STREAMS_PER_DEVICE=2`、`TOTAL_STREAMS=4`、`THREAD_NUM_PER_BLOCK=32`、`BLOCK_NUM=32`、`loop_times=1`；`mcSetDevice(i/2)` → 设备 0,0,1,1 | 读取 `MPI_Comm_rank/size` 但未用于设备划分，所有进程都访问所有设备；`errors=0` 在每个流校验前重置，前面流的错误会被覆盖；`run_streams>=MAX_NUM_STREAM`、`streams_per_device>run_streams`、`counts*streams_per_device<run_streams` 时提前返回（`maca-samples/0_Introduction/simpleMultiGpusProcess/simpleMultiGpusProcess.cpp:30-169`） |
| vectorAdd_mcrtc | `compileFileToBitcode` → `loadCode` → `mcModuleGetFunction` → `mcModuleLaunchKernel` | `mcrtcCompileProgram` 产出 bitcode；`mcModuleLoadData` 加载 module；`mcModuleGetFunction("vectorAdd")`；`void *arr[]={&d_A,&d_B,&d_C,&numElements}` 启动；`mcDeviceSynchronize` 后回读 | `numElements=50000`、`threadsPerBlock=256`、`blocksPerGrid=ceil(50000/256)=196`；`.maca` kernel 签名 `extern "C" __global__ void vectorAdd(const float*,const float*,float*,int)` | 不调用 `mcrtcDestroyProgram`、不调用 `mcModuleUnload`；`compileParams[1]` 未初始化（requiresCGheaders=0 时不使用）；`MCRTC_SAFE_CALL("mcrtcCompileProgram", res)` 标签误写；`loadCode` 内 `free(code)`（`maca-samples/Common/mcrtc_helper.h:52-160`、`maca-samples/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp:35-120`） |
| asyncExec | `mcMallocAsync`/`mcFreeAsync`（NULL stream）、`mcMemcpyAsync`（NULL stream）、`kernel_add` | 20 次循环：`mcMallocAsync` 分配 4096 floats → H2D `mcMemcpyAsync` → `kernel_add`（默认 stream）加 `i` → D2H `mcMemcpyAsync` → `mcFreeAsync`；循环结束 `mcStreamSynchronize(NULL)` | `NUM_ELEMENTS=4096`、`BLOCK_SIZE=256`、`ITERATIONS=20`；期望每元素累加 `0+...+19=190`；`mcMallocHost` 分配 h_A | 依赖流有序分配器在 NULL stream 上的顺序与分配器语义；没有检查任何 `mcError_t`；若 `mcMallocAsync` 返回错误，后续直接使用 `d_A`（`maca-samples/0_Introduction/asyncExec/asyncExec.cpp:44-77`） |
| asyncMemcpy | `mcStreamCreate`、`mcMemcpyAsync`、默认流 kernel `iota` | `mcMemcpyAsync(dev,host,DATA_SIZE,H2D,stream)` → `iota<<<...>>>` 在默认 stream 启动 → `mcMemcpyAsync(host,dev,DATA_SIZE,D2H,stream)` → `mcStreamSynchronize(stream)` | `BLOCK_SIZE=1024`、`DATA_SIZE=512*1024`（512 KiB）；host 为 pageable `malloc`；kernel `iota<T>` 写 `addr[id]=id+init_value` | 默认流 kernel 与自定义 stream 拷贝交错，依赖 legacy default stream 的隐式顺序；pageable host 上异步拷贝可能被实现为同步；失败路径 `return false` 前未释放 host/dev/stream（`maca-samples/0_Introduction/asyncMemcpy/asyncMemcpy.cpp:43-77`） |
| asyncMemset | `mcMemsetAsync`、`mcStreamSynchronize`、`mcMemcpy` | 对 offset=3..0 循环：中间区 `memsetval`、头部 `offset` 字节 `memsetval-1`、尾部 `offset` 字节 `memsetval+1`；每次 `mcStreamSynchronize(stream)` 后 D2H 校验 | `num_of_bytes=1<<20`（1 MiB）、`max_offset=3`；覆盖非对齐设备指针与 offset=0 的零长度 memset | 只检查 `mcMemsetAsync` 逻辑，不检查 API 返回码；`offset=0` 时头部/尾部 memset 长度为 0，依赖零长度调用安全（`maca-samples/0_Introduction/asyncMemset/asyncMemset.cpp:40-95`） |
| profilerScope | `mcProfilerStart`/`mcProfilerStop` | 区间外 kernel 不采集；第一次 start/stop 间 3 个 kernel；第二次 start/stop 间 2 个 kernel；其余区间外 kernel 不采集 | 共 9 个 kernel（1 + 3 + 1 + 2 + 2）；`mcProfiler.json` action=`config,disable,kernel_collect,read_dump,enable`，conditions counts=40、profile_from_start=true、is_perkernel=false；CE perfList `[1 CE_PERF_ACTIVE_CYCLES, 4 CE_PERF_SEND_RM_WAVES]`，RM `[2 RM_PERF_BUSY_CYCLES_P0, 3 RM_PERF_DISPATCHED_WORKGROUPS_P0, 4 RM_PERF_DISPATCHED_WAVES_P0]` | `mcProfilerStart/Stop` 没有错误检查；README 要求 `MCTX_TARGET_PROFILE_PATH=$(pwd)` 并以 `./profilerScope --profile-from-start` 运行（`maca-samples/0_Introduction/profilerScope/profilerScope.cpp:55-90`、`mcProfiler.json:1-35`、`README.md:20-39`） |

## 硬件约束方程与执行流

### 1. Graph 两条路径的节点图

```
显式 API（UseGraphApi）:
  memcpyNode1(H2D A) ─┐
  memcpyNode2(H2D B) ─┴─> kernelNode(vectoradd_float, grid=1, block=256)
                                 │
                                 └─> memcpyNode3(D2H C) ─> mcGraphLaunch(graphStream)

stream capture（UseStreamCapture）:
  graphStream: record forkEvent
      ├─ memcpyStream1: wait forkEvent -> memcpyAsync(H2D A) -> record memcpyEvent1
      └─ memcpyStream2: wait forkEvent -> memcpyAsync(H2D B) -> record memcpyEvent2
  graphStream: wait memcpyEvent1, memcpyEvent2
               -> vectoradd_float<<<1,256,0,graphStream>>>
               -> memcpyAsync(D2H C, graphStream)
               -> mcStreamEndCapture(graphStream, &graph)
```

- `mcGraphGetNodes` 在显式样例中调用两次（先取数量再取列表）；`mcGraphInstantiate(&graphExec, graph, &errorNode, logBuffer, 256)` 使用 5 参数旧接口；`mcGraphLaunch` 后 `mcStreamSynchronize(graphStream)`（`maca-samples/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp:128-159`）。
- `kernArgs[5]` 在源码中特意标注 “this place easily meet usage error”：`mcKernelNodeParams.kernelParams` 指向栈数组，参数元素的地址必须在 `mcGraphAddKernelNode` 期间有效；若把局部变量地址填进 graph 后立刻返回，会得到悬空参数指针（`maca-samples/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp:106-126`）。
- capture 路径中 `forkEvent`、`memcpyEvent1`、`memcpyEvent2` 都没有配对 `mcEventDestroy`；`memcpyStream1/2` 在 capture 结束后仍被销毁，但事件未销毁。capture 还使用 pageable `hostA/hostB` 发起 `mcMemcpyAsync`，在不同驱动/平台上可能同步执行或不允许；样例没有 `mcStreamIsCapturing` 检查（`maca-samples/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:99-126`、`155-160`）。

### 2. simpleIPC 跨进程状态机

```
parent:
  sharedMemoryCreate("simpleIPCshm", sizeof(shmStruct))
  枚举设备 i:
    prop.unifiedAddressing? && prop.computeMode==mcComputeModeDefault?
    ∀ j in selected: mcDeviceCanAccessPeer(i,j) && mcDeviceCanAccessPeer(j,i)?
    -> 双向 mcDeviceEnablePeerAccess
  对每个 selected 设备:
    mcMalloc(64 MiB), mcIpcGetMemHandle, mcEventCreate(DisableTiming|Interprocess), mcIpcGetEventHandle
  spawnProcess(child) × nprocesses
  waitProcess × nprocesses -> cleanup

child(id):
  mcSetDevice(shm->devices[id]); mcStreamCreateWithFlags(NonBlocking)
  blocks = mcOccupancyMaxActiveBlocksPerMultiprocessor(simpleKernel, 128, 0) * multiProcessorCount
  for i in 0..procCount-1:
    mcIpcOpenMemHandle(&ptr, memHandle[i], mcIpcMemLazyEnablePeerAccess)
    mcIpcOpenEventHandle(&event, eventHandle[i])
  for i in 0..procCount-1:
    bufferId = (i + id) % procCount
    mcStreamWaitEvent(stream, events[bufferId], 0)
    simpleKernel<<<blocks,128,0,stream>>>(ptrs[bufferId], 64 MiB, id)
    mcGetLastError()
    mcEventRecord(events[bufferId], stream)
    barrierWait(shm->barrier, shm->sense, procCount)
  mcStreamWaitEvent(stream, events[id], 0)
  D2H 64 MiB -> verify == (id+1)%procCount
  close handles/events/stream
```

- **同步正确性**：每个 buffer 只有一个子进程在某一轮写；`mcEventRecord` 记录该轮写完成，下一个访问者通过 `mcStreamWaitEvent` 等待；CPU sense barrier 保证所有进程同一轮都完成后再进入下一轮，避免 event 被提前覆盖。`mcIpcOpenMemHandle` 的 `mcIpcMemLazyEnablePeerAccess` 允许延迟建立 peer 映射；父进程仍显式 `mcDeviceEnablePeerAccess` 以去掉设备/对等限制（源码注释提到每 GPU 最多 8 peer 的系统）（`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:124-174`、`220-281`）。
- **内存与占用方程**：每设备 64 MiB `DATA_SIZE`，最多 32 设备，父/子各自还持有 `std::vector<char> verification_buffer(DATA_SIZE)`（每子进程 64 MiB 主机缓冲）；`simpleKernel` 以 `blocks` 个 block×128 threads 做 grid-stride 写 64 MiB，`blocks` 由 `mcOccupancyMaxActiveBlocksPerMultiprocessor(simpleKernel,128,0) * prop.multiProcessorCount` 计算。C500 上 104 AP、2048 threads/AP、1024 threads/block，128 threads/block 的 occupancy 上限受寄存器和 block 限制；实际 `blocks` 需在 C500 上运行 `mcOccupancyMaxActiveBlocksPerMultiprocessor` 才能确定，样例没有打印该值。`std::vector<char> verification_buffer` 在子进程栈外 pinned/未固定未说明，D2H 到 pageable `vector` 的 `mcMemcpyAsync` 也可能按同步处理（`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:103`、`168-174`）。
- **退出条件**：父进程需所有 `waitProcess` 返回 `EXIT_SUCCESS`；子进程验证时若发现不匹配只打印，不返回错误码（`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:178-199`、`327-347`）。

### 3. 多卡样例的数学与流协议

**singleProcessMultiGpus（MCCL）**：
- `size = GRID_SIZE * BLOCK_SIZE = 2*2 = 4` 个 float；root rank 0 为每个 rank 准备 `srcData[i]` 填充 `T(i+1)`；group 内 root 向 rank i 发送 `size` 个元素，rank i 接收 `recvbuff[i]`。
- 每个 rank 上 `nstreams=2` 条流；`blockSize = size/(nstreams*threadSizePerBlock) = 4/(2*2)=1`；kernel `data_parallel<T><<<1,2,0,s_kernel[i][j]>>>(recvbuff[i]+j*(size/nstreams), d_out[i], size/nstreams)`，`data_parallel` 仅 `threadIdx.x==0` 执行 `out[0] += n*d_A[0]`。每流贡献 `2 * (i+1)`，两条流合计 `4*(i+1) = size*(i+1)`。
- gather：每个 rank `mcclSend(d_out[i],1,type,0,comms[i],s[i])`，root `mcclRecv(d_out_recv+i,1,type,i,comms[0],s[0])`；`data_parallel_B<T><<<1,ranks,0,s[0]>>>` 的 `atomicAdd(out, d_A[i])` 汇总；理论值 `check = Σ_{i=1..ranks} i*size`；`mcclBroadcast` 把参数广播回各 rank 并校验（`maca-samples/0_Introduction/singleProcessMultiGpus/singleProcessMultiGpus.cpp:175-295`）。
- `mcclCommInitAll(comms, nranks, devs)` 在 `ndevs>=2` 时以 `devs[i]=i` 初始化；没有检查 MCCL 返回码，也没有在错误时提前释放（`maca-samples/0_Introduction/singleProcessMultiGpus/singleProcessMultiGpus.cpp:329-380`）。

**simpleMultiGpusProcess（MPI）**：
- 4 条流映射到 2 个设备：`i=0,1 → device 0`；`i=2,3 → device 1`；`buffer_size=32*32=1024` 个 float；`vectoradd_kernel<<<dim3(32,1),dim3(32,1)>>>`，`i = y*32 + x`，`if (i < width) c[i]=a[i]+b[i]`；`loop_times=1`，所以外层 `for j<loop` 只执行一次（`maca-samples/0_Introduction/simpleMultiGpusProcess/simpleMultiGpusProcess.cpp:42-57`、`99-133`）。
- 每个 `mcMemcpyAsync` 都在对应 `streams[i]` 上；校验时逐流 `mcMemcpyAsync(hostC[i], deviceC[i], ..., streams[i])` + `mcStreamSynchronize(streams[i])`；但 `errors = 0;` 放在每个流的校验循环内（第 134 行），若流 0 出错、流 1 正确，最终打印 `errors==0` 并 PASS。MPI rank/nRanks 在第 83-85 行读取，但没有参与 `mcSetDevice` 或 buffer 分配；多进程会重复占用同一设备（`maca-samples/0_Introduction/simpleMultiGpusProcess/simpleMultiGpusProcess.cpp:83-96`、`127-162`）。

### 4. MCRTC 与异步内存的字节/生命周期

- **MCRTC 编译链**：`compileFileToBitcode` 读取 `vectorAdd_kernel.maca` 到 `memBlock`，`mcrtcCreateProgram(&prog, memBlock, filename, 0, NULL, NULL)`，`mcrtcCompileProgram(prog, numCompileOptions, compileParams)`，打印 log，再 `mcrtcGetBitcodeSize`/`mcrtcGetBitcode` 返回 bitcode（`maca-samples/Common/mcrtc_helper.h:52-152`）。`compileParams` 是 `char *compileParams[1]`；只有在 `requiresCGheaders != 0` 时才会填 `compileParams[0]`，样例传 0，因此 `numCompileOptions=0`；数组声明为 1 但若未来传 1 并同时需要额外参数，容量不足。`compileParams[1]` 本身未初始化，但未使用。
- **MCRTC 模块生命周期**：`loadCode` 调 `mcModuleLoadData(&module, code)` 后 `free(code)`；没有 `mcModuleUnload`；`prog` 没有 `mcrtcDestroyProgram`。因此每次运行样例都会泄漏 program 和 module（如果驱动不回收）（`maca-samples/Common/mcrtc_helper.h:154-160`、`maca-samples/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp:39-48`）。
- **MCRTC launch 参数**：`void *arr[] = {&d_A,&d_B,&d_C,&numElements}`，`mcModuleLaunchKernel(kernel_addr, grid.x, grid.y, grid.z, block.x, block.y, block.z, 0, 0, &arr[0], 0)`；`grid=ceil(50000/256)=196`，`block=256`，`sharedMem=0`，`stream=0`；launch 后 `mcDeviceSynchronize`（`maca-samples/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp:97-115`）。
- **asyncExec**：20 次循环，每次 4096 floats = 16 KiB；`mcMallocAsync(&d_A, 16 KiB, NULL)` 与 `mcFreeAsync(d_A, NULL)` 都在 NULL stream；kernel `kernel_add<float><<<16,256>>>`（没有 stream 参数，走默认 stream）与 `mcMemcpyAsync(..., NULL)` 同流顺序；期望 `Σ_{i=0}^{19} i = 190`。`mcStreamSynchronize(NULL)` 是唯一显式同步（`maca-samples/0_Introduction/asyncExec/asyncExec.cpp:44-77`）。
- **asyncMemcpy**：`DATA_SIZE=512*1024`，host 为 pageable `malloc`；自定义 `stream` 上做 H2D/D2H `mcMemcpyAsync`，但 `iota<<<...>>>` 未指定 stream（默认 stream）；`mcStreamSynchronize(stream)` 只等自定义流；若默认流 kernel 与自定义流拷贝之间没有 legacy default stream 的隐式同步，会读到未初始化数据。样例通过当前行为验证 `host[i]==char(i)`，但这一依赖不是跨平台契约（`maca-samples/0_Introduction/asyncMemcpy/asyncMemcpy.cpp:43-77`）。
- **asyncMemset**：`num_of_bytes=1<<20`（1 MiB），`max_offset=3`；循环 offset=3,2,1,0；中间区长度 `numElements-2*offset`、头部/尾部各 `offset` 字节；每次 `mcStreamSynchronize(stream)` 后 D2H 校验。`offset=0` 时头部和尾部 `mcMemsetAsync(..., 0, stream)` 是零长度调用，需确认 MACA 允许（样例期望允许）。`A_d + offset` 是 char 指针，测试设备指针非 4B 对齐的 memset（`maca-samples/0_Introduction/asyncMemset/asyncMemset.cpp:40-95`）。

### 5. Profiler 范围与配置

- `mcProfilerStart()`/`mcProfilerStop()` 是成对 scope：样例在第一个 scope 内启动 3 个 `vectorAdditionWithProfiling`，scope 外启动 `vectorAdditionWithoutProfiling`；第二个 scope 内启动 2 个；总共 9 个 kernel，其中 5 个在 scope 内、4 个在 scope 外（`maca-samples/0_Introduction/profilerScope/profilerScope.cpp:66-85`）。
- `mcProfiler.json` 的 `action` 为 `config,disable,kernel_collect,read_dump,enable`；`conditions.kernelnames=[]`、`counts=40`、`profile_from_start=true`、`is_perkernel=false`；`perfList.CE` 含 `CE_PERF_ACTIVE_CYCLES` 与 `CE_PERF_SEND_RM_WAVES`，`perfList.RM` 含 `RM_PERF_BUSY_CYCLES_P0`、`RM_PERF_DISPATCHED_WORKGROUPS_P0`、`RM_PERF_DISPATCHED_WAVES_P0`（`maca-samples/0_Introduction/profilerScope/mcProfiler.json:1-35`）。README 要求设置 `MCTX_TARGET_PROFILE_PATH=$(pwd)` 并以 `--profile-from-start` 运行（`maca-samples/0_Introduction/profilerScope/README.md:20-39`）。

## IPC、Graph、MCRTC 的边界与反例

- **IPC 设备筛选是硬门槛**：只有 `prop.unifiedAddressing`、`prop.computeMode == mcComputeModeDefault`、且对所有已选设备双向 `mcDeviceCanAccessPeer` 的设备才会被加入 `shm->devices`；父进程随后对每对设备双向 `mcDeviceEnablePeerAccess`。源码注释提醒某些系统每 GPU 只允许 8 个 peer（`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:220-281`）。ARM 平台直接返回 `EXIT_WAIVED`，因为样例假设 Linux x86 进程模型（`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:349-355`）。
- **IPC 进程模型**：源码注释说明 MACA 对不带 `exec()` 的 `fork()` 支持有限，但 `spawnProcess` 总是 exec，所以安全；父进程把 `app` 和 device index 作为 argv 传给子进程（`maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:220-224`、`309-325`）。样例没有检查 `sharedMemoryOpen/Create` 返回的 `errno` 之外的错误，子进程验证失败也不影响退出码。
- **Graph capture 的反例**：capture 只演示 `mcStreamCaptureModeGlobal`，未演示 `ThreadLocal`/`Relaxed`；未查询 `mcStreamIsCapturing`；事件未销毁；`hostA/hostB` 为 pageable；若 capture 期间调用同步 API（如 `mcStreamSynchronize`）可能使 capture 失败。显式 graph 样例也没有检查 `mcGraphAdd*`/`mcGraphInstantiate` 返回码，`logBuffer` 只有在失败时使用（`maca-samples/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:99-160`、`UseGraphApi/vectorAddGraphFromScratch.cpp:143-159`）。
- **MCRTC 反例**：`MCRTC_SAFE_CALL` 宏的 `Name` 参数在 `mcrtcCompileProgram` 失败时仍写成 `"mcrtcCompileProgram"`（不是问题本身），但整套 helper 没有 `mcrtcDestroyProgram`/`mcModuleUnload`，且 `loadCode` 释放 bitcode 后不再保留。`mcrtcGetProgramLogSize` 返回的 `logSize` 若为 0，仍分配 `logSize+1` 并写 `log[logSize]='\0'`；样例在 `requiresCGheaders=0` 时不会走 `maca_cooperative_groups.h` 搜索（`maca-samples/Common/mcrtc_helper.h:73-152`）。
- **MCCL/MPI 反例**：`singleProcessMultiGpus` 的 root 设备选择依赖 `devs[0]`，所有 MCCL 调用没有 `mcclResult_t` 检查；`simpleMultiGpusProcess` 的 MPI 进程没有按 rank 隔离设备，且 `errors` 按流重置；两者都不是“多进程/多卡安全”的生产模板（`maca-samples/0_Introduction/singleProcessMultiGpus/singleProcessMultiGpus.cpp:355-378`、`simpleMultiGpusProcess/simpleMultiGpusProcess.cpp:83-96`、`127-162`）。
- **Async/Profiler 反例**：`asyncExec` 没有检查 `mcMallocAsync` 返回码；`asyncMemcpy` 失败路径泄漏；`asyncMemset` 依赖零长度 `mcMemsetAsync` 可调用；`profilerScope` 没有错误检查，且 `mcProfiler.json` 只在特定驱动/工具版本下有效。上述均需在 C500 上复跑并检查返回码（`maca-samples/0_Introduction/asyncExec/asyncExec.cpp:52-75`、`asyncMemcpy/asyncMemcpy.cpp:43-77`、`asyncMemset/asyncMemset.cpp:49-90`、`profilerScope/profilerScope.cpp:66-90`）。

## Trick / 陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| 显式 graph 节点依赖表 | 免 host 逐次 launch，固定小图可复用 | 节点参数指针/内存生命周期需手管；`mcGraphInstantiate` 是 5 参数旧接口 | 不改变数值；kernel 参数按值传递指针 | `kernArgs` 悬空、graph 重建成本、错误节点未检查 | host/graph |
| stream capture fork/join 事件 | 把已有异步代码零改动转成 graph | 多流事件创建/销毁、pageable 内存、capture 期间同步 API 限制 | 不改变数值；事件只保证顺序 | 事件泄漏；pageable `mcMemcpyAsync` 被同步化；capture 失败 | host/graph |
| IPC 64 MiB 环形缓冲 + 事件 | 跨进程共享显存，避免每轮 malloc | 每设备 64 MiB；最多 32 设备；要求 unifiedAddressing/default compute mode/双向 peer | 不改变数值；char 填充/校验逐字节一致 | 非 peer-capable 设备被跳过；CPU barrier 自旋占用 CPU；ARM 不支持 | 跨进程 IPC |
| CPU sense-reversing barrier | 免系统级 IPC 同步 API，跨进程整数原子即可 | 忙等消耗 CPU；需共享内存 `barrier/sense` 缓存一致性 | 纯同步 | 进程数变化、共享内存未初始化、死锁时 CPU 100% | 同步协议 |
| MCCL group 通信 + 2 流 kernel | 一次 group 内提交 send/recv，减少 host 同步 | group 内所有 rank 必须按相同顺序调用；`size` 小 | 每个 rank `size*(i+1)`，`check=Σ i*size`；float 线性 | `ndevs<2` 退出；未检查 MCCL 返回码；stream sync 位置错会读旧值 | 多卡通信 |
| MPI 启动 + 每进程全设备 | 简单演示多流并发 | 不按 rank 划分设备；所有进程竞争设备；`errors` 每流重置 | 逐元素 `a+b` 精确等于；错误汇总被覆盖 | 进程数 > 设备数、设备显存竞争、首个流错误被后续流覆盖 | 多进程/多卡 |
| MCRTC 运行时编译 bitcode | 免离线编译 kernel，可按运行参数生成 | 每次运行编译开销；`mcrtcProgram`/module 未销毁；无错误检查 | 与离线编译相同 kernel 语义；FP32 加法 | 生产环境重复编译/泄漏；bitcode 与驱动版本耦合 | runtime compilation |
| `mcMallocAsync`/`mcFreeAsync` NULL stream | 流有序分配器复用内存，减少同步 free | 依赖 stream-ordered allocator 与 NULL stream 顺序；无错误检查 | 期望 `Σ i = 190`；循环依赖流顺序 | 若 `mcMallocAsync` 失败仍用指针；分配器未启用时失败 | 异步分配器 |
| `mcProfilerStart/Stop` scope | 只采集关注区间，减少 trace 体积 | 仍需 `MCTX_TARGET_PROFILE_PATH` 与 `mcProfiler.json`；API 调用无错误检查 | 不影响 kernel 数值 | 区间外 kernel 漏采；驱动/工具不支持时静默失败 | profiler |

## 源码证据（固定 HEAD）

固定源码：`maca-samples@e6de14cc4d9248768d066a1475450ed7705fd766`。

| 文件 | 行段 | 说明 |
|---|---|---|
| `maca-samples/0_Introduction/dynamicParallelism/Makefile:28-48` | 28-48 | `MACA_PATH`、`mxcc`、`-x maca` 构建模板 |
| `maca-samples/0_Introduction/README.md:1-49` | 1-49 | 样例目录与 API 覆盖说明 |
| `maca-samples/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp:89-159` | 89-159 | 显式 graph 节点、依赖、instantiate/launch/destroy |
| `maca-samples/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:89-160` | 89-160 | stream capture fork/join 与事件 |
| `maca-samples/0_Introduction/dynamicParallelism/dynamicParallelism.cpp:37-105` | 37-105 | 父/子 kernel 与验证 |
| `maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:110-199` | 110-199 | 子进程打开 IPC、轮转 buffer、事件、验证 |
| `maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:285-347` | 285-347 | 父进程分配 IPC 句柄、spawn、cleanup |
| `maca-samples/0_Introduction/simpleIPC/simpleIPC.cpp:220-281` | 220-281 | 设备筛选、peer 检查、compute mode、unifiedAddressing |
| `maca-samples/0_Introduction/singleProcessMultiGpus/singleProcessMultiGpus.cpp:157-380` | 157-380 | MCCL data parallel、stream kernel、gather/广播/验证 |
| `maca-samples/0_Introduction/simpleMultiGpusProcess/simpleMultiGpusProcess.cpp:30-169` | 30-169 | MPI 启动、4 streams、设备映射、errors 重置 |
| `maca-samples/0_Introduction/pinnedMemory/pinnedMemory.cpp:28-110` | 28-110 | `mcMallocHost`/`mcMemcpyAsync` 默认 stream |
| `maca-samples/0_Introduction/unifiedMemory/unifiedMemory.cpp:55-130` | 55-130 | `mcMallocManaged`、kernel、校验 |
| `maca-samples/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp:35-120` | 35-120 | `compileFileToBitcode`/`loadCode`/`mcModuleLaunchKernel` |
| `maca-samples/Common/mcrtc_helper.h:52-160` | 52-160 | `mcrtcCreateProgram`/`CompileProgram`/`GetBitcode`/`loadCode` |
| `maca-samples/0_Introduction/vectorAdd_mcrtc/vectorAdd_kernel.maca:27-36` | 27-36 | `extern "C" __global__` kernel |
| `maca-samples/0_Introduction/asyncExec/asyncExec.cpp:44-77` | 44-77 | `mcMallocAsync`/`mcFreeAsync` NULL stream 循环 |
| `maca-samples/0_Introduction/asyncMemcpy/asyncMemcpy.cpp:43-77` | 43-77 | pageable host、自定义 stream 拷贝、默认流 kernel |
| `maca-samples/0_Introduction/asyncMemset/asyncMemset.cpp:40-95` | 40-95 | 非对齐 offset 与零长度 memset |
| `maca-samples/0_Introduction/profilerScope/profilerScope.cpp:55-90` | 55-90 | `mcProfilerStart/Stop` scope |
| `maca-samples/0_Introduction/profilerScope/mcProfiler.json:1-35` | 1-35 | profiler action/conditions/perfList |
| `maca-samples/0_Introduction/profilerScope/README.md:20-39` | 20-39 | `MCTX_TARGET_PROFILE_PATH` 与运行参数 |

## 未决问题与验证边界

1. **未编译、未上机**：本卡仅做固定源码走读，没有在 C500/C550/C600-U 上运行任何样例；所有 API 可用性、返回值、性能与限制均需实机复核。
2. **Graph 旧签名与事件泄漏**：`mcGraphInstantiate` 的 5 参数形式在当前 MACA 头文件中是否仍受支持、`mcGraphAddKernelNode` 是否复制 `kernelParams` 指向的参数值，需查 SDK 头文件/实测；stream capture 的事件未销毁，长时间运行会积累资源。
3. **IPC 依赖**：`simpleIPC` 只在 `unifiedAddressing`、`mcComputeModeDefault`、双向 peer 的设备上运行；C500 上 `mcIpcOpenMemHandle` 的 `mcIpcMemLazyEnablePeerAccess` 是否足够、`mcDeviceEnablePeerAccess` 的 peer 上限、`mcEventCreate(mcEventInterprocess)` 的跨进程可见性、`std::vector<char>` 作为 D2H 目标是否被 `mcMemcpyAsync` 接受，均未验证。
4. **多卡样例错误路径**：`simpleMultiGpusProcess` 的 MPI rank 未参与设备划分、`errors` 按流重置，可能掩盖错误；`singleProcessMultiGpus` 的 MCCL 调用未检查返回码，`mcclCommInitAll` 失败时行为未定义。两者都需要在 C500 多卡上补错误检查后重测。
5. **MCRTC 资源生命周期**：`mcrtcDestroyProgram` 与 `mcModuleUnload` 缺失，`compileParams[1]` 未初始化；`mcrtcCompileProgram` 失败时 `MCRTC_SAFE_CALL` 的标签/返回值用法是否安全、bitcode 与驱动版本兼容性、运行时编译耗时，均未测。
6. **Async 契约**：`asyncMemcpy` 依赖 legacy default stream 与自定义 stream 的隐式顺序；`asyncExec` 依赖 NULL stream 上的流有序分配器；`asyncMemset` 依赖零长度与非对齐设备指针 memset。MACA 3.x 对这些路径的具体行为需查头文件并实机验证。
7. **Profiler**：`mcProfiler.json` 的 action 链和 perfList 事件 ID 是否与目标 SDK/驱动版本匹配、`mcProfilerStart/Stop` 在多次 start/stop 下是否累积事件、`MCTX_TARGET_PROFILE_PATH` 的输出格式，均未在 C500 上验证。
8. **C550/C600-U**：本卡将平台写为 c500/c550/c600u 表示“源码层面同属 MACA Runtime API”；样本文档没有给出 C550/C600-U 的差异化行为，实际兼容性需另行确认。
