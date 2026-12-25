---
type: Example
title: 'MACA Runtime 可复习样例：mcGraph 节点图与流捕获、mcrtc 运行时编译、异步拷贝/填充与 profilerScope 作用域'
description: '从固定 maca-samples@e6de14cc 抽取的最小可复习调用序列：UseGraphApi 显式节点图与 UseStreamCapture 跨流捕获、vectorAdd_mcrtc + Common/mcrtc_helper.h 的 mcrtcCreateProgram/CompileProgram/GetBitcode/mcModuleLoadData/mcModuleGetFunction/mcModuleLaunchKernel、asyncMemcpy/asyncMemset/asyncExec 的流有序拷贝与分配、profilerScope 的 mcProfilerStart/Stop 与 mcProfiler.json 条件、dynamicParallelism 父子 kernel 边界；列出每段的返回码检查、清理与样例缺陷；status draft，源码核验、未上机。'
tags:
- task.implementation
- task.lookup
- task.testing
- topic.runtime
- topic.compilation
- topic.data_movement
- topic.tooling
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
sources:
- key: sample-graph-scratch
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp#L89-L159
  locator: 0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp
  role: example
- key: sample-graph-capture
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L89-L126
  locator: 0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp
  role: example
- key: sample-graph-capture-cleanup
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L143-L160
  locator: 0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp
  role: example
- key: sample-mcrtc-host
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp#L39-L146
  locator: 0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp
  role: example
- key: sample-mcrtc-helper
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/Common/mcrtc_helper.h#L52-L160
  locator: Common/mcrtc_helper.h
  role: implementation
- key: sample-mcrtc-kernel
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd_mcrtc/vectorAdd_kernel.maca#L27-L36
  locator: 0_Introduction/vectorAdd_mcrtc/vectorAdd_kernel.maca
  role: example
- key: sample-async-exec
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncExec/asyncExec.cpp#L44-L76
  locator: 0_Introduction/asyncExec/asyncExec.cpp
  role: example
- key: sample-async-memcpy
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L43-L77
  locator: 0_Introduction/asyncMemcpy/asyncMemcpy.cpp
  role: example
- key: sample-async-memset
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncMemset/asyncMemset.cpp#L31-L99
  locator: 0_Introduction/asyncMemset/asyncMemset.cpp
  role: example
- key: sample-profiler
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/profilerScope/profilerScope.cpp#L49-L90
  locator: 0_Introduction/profilerScope/profilerScope.cpp
  role: example
- key: sample-profiler-json
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/profilerScope/mcProfiler.json#L1-L35
  locator: 0_Introduction/profilerScope/mcProfiler.json
  role: reference
- key: sample-dyn-par
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/dynamicParallelism/dynamicParallelism.cpp#L37-L113
  locator: 0_Introduction/dynamicParallelism/dynamicParallelism.cpp
  role: example
- key: sample-intro-readme
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/README.md#L1-L49
  locator: 0_Introduction/README.md
  role: reference
- key: sample-mcrtc-readme
  snapshot: maca-deepdive-maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd_mcrtc/README.md#L1-L20
  locator: 0_Introduction/vectorAdd_mcrtc/README.md
  role: reference
aliases:
- mcgraph and mcrtc runtime examples
- maca runtime graph capture example
- mcrtc compile program bitcode example
- maca async memcpy memset example
- mcprofilerstart profiler scope example
claims:
- id: example-mcgraph-patterns
  kind: code
  section: mcGraph 两种写法：显式节点图与流捕获
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-graph-scratch
  - sample-graph-capture
  - sample-graph-capture-cleanup
  locator: vectorAddGraphFromScratch.cpp#L89-L159; vectorAddGraphOnExistingCode.cpp#L89-L160
  note: UseGraphApi 显式节点图：mcGraphCreate -> mcGraphAddMemcpyNode1D x2 -> mcGraphAddKernelNode（kernelParams 为 void* 数组，元素是参数地址；extra=NULL）-> mcGraphAddMemcpyNode1D D2H -> mcGraphGetNodes -> mcGraphInstantiate(&graphExec, graph, &errorNode, logBuffer, sizeof(logBuffer)) -> mcGraphLaunch(graphExec, graphStream) -> mcStreamSynchronize -> mcGraphExecDestroy -> mcGraphDestroy -> mcStreamDestroy。UseStreamCapture：mcStreamBeginCapture(graphStream, mcStreamCaptureModeGlobal) -> mcEventRecord(forkEvent, graphStream) -> 两个侧流 mcStreamWaitEvent + mcMemcpyAsync + mcEventRecord -> graphStream 等两个事件 -> kernel <<<..., graphStream>>> -> D2H mcMemcpyAsync -> mcStreamEndCapture -> instantiate/launch/sync/destroy。两样例都没有检查返回码，且 errorNode/logBuffer 未打印。
- id: example-mcrtc-pipeline
  kind: code
  section: mcrtc 运行时编译与 mcModule 启动
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-mcrtc-host
  - sample-mcrtc-helper
  - sample-mcrtc-kernel
  - sample-mcrtc-readme
  locator: vectorAdd_mcrtc.cpp#L39-L146; mcrtc_helper.h#L52-L160; vectorAdd_kernel.maca#L27-L36
  note: vectorAdd_kernel.maca 用 extern "C" __global__ void vectorAdd(const float*, const float*, float*, int) 作为入口；host 调 compileFileToBitcode("vectorAdd_kernel.maca", argc, argv, &bitcode, &bitcodeSize, 0) -> loadCode(bitcode, argc, argv)（内部 mcModuleLoadData 后 free bitcode）-> mcModuleGetFunction(&kernel_addr, module, "vectorAdd") -> mcModuleLaunchKernel(kernel_addr, grid.x,y,z, block.x,y,z, 0, 0, &arr[0], 0) -> mcDeviceSynchronize -> mcMemcpy D2H -> 逐元素 1e-5 校验。helper 的 compileFileToBitcode 做：读文件为 NUL 结尾 memBlock -> mcrtcCreateProgram(&prog, memBlock, filename, 0, NULL, NULL) -> mcrtcCompileProgram(prog, numCompileOptions, compileParams) -> mcrtcGetProgramLogSize/GetProgramLog 并打印非空 log -> mcrtcGetBitcodeSize/GetBitcode。MCRTC_SAFE_CALL 在非 MCRTC_SUCCESS 时 exit(1)。样例未调用 mcrtcDestroyProgram/mcModuleUnload，也未释放 memBlock。
- id: example-async-copy-memset
  kind: code
  section: 异步拷贝、填充与流有序分配
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-async-exec
  - sample-async-memcpy
  - sample-async-memset
  - sample-dyn-par
  locator: asyncExec.cpp#L44-L76; asyncMemcpy.cpp#L43-L77; asyncMemset.cpp#L31-L99; dynamicParallelism.cpp#L37-L113
  note: asyncMemcpy 分配 host via malloc、device via mcMalloc，建流后 mcMemcpyAsync H2D -> iota kernel（注意样例在默认流启动 kernel，而 D2H 在 stream 上；两组操作间无事件依赖，只有最终 mcStreamSynchronize，存在跨流顺序隐患）-> mcMemcpyAsync D2H -> sync -> 校验。asyncMemset 对 A_d+offset（offset 从 3 递减到 0）做非对齐 mcMemsetAsync，再分别 memset 头尾 offset 字节，sync 后 D2H 逐段校验。asyncExec 循环 20 次 mcMallocAsync(..., NULL)/mcMemcpyAsync(..., NULL)/kernel/mcMemcpyAsync(..., NULL)/mcFreeAsync(..., NULL)，最后 mcStreamSynchronize(NULL) 校验 iterations*(iterations-1)/2。dynamicParallelism 父 kernel 内调用 partial_sum<<<1,1>>>(dst, src, tid)；host 在 kernel 后直接 mcMemcpy D2H，未显式流同步或错误检查，且样例未做 mcGetLastError。
- id: example-events-profiler
  kind: code
  section: 事件计时与 profiler 作用域标记
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-profiler
  - sample-profiler-json
  - sample-graph-capture
  - sample-mcrtc-helper
  locator: profilerScope.cpp#L49-L90; mcProfiler.json#L1-L35; vectorAddGraphOnExistingCode.cpp#L99-L120
  note: profilerScope 在 mcProfilerStart 之前 launch 一个 kernel（不计入），start 后 launch 3 个同 kernel，stop 后 launch 一个（不计入），再 start 后 launch 2 个再 stop，最后再 launch 2 个不计入；README/Makefile 提示运行时带 --profile-from-start 且设置 MCTX_TARGET_PROFILE_PATH=$(pwd)；mcProfiler.json 的 action 为 config,disable,kernel_collect,read_dump,enable，conditions 含 kernelnames=[]、counts=40、profile_from_start=true、is_perkernel=false，perfList 列 CE/RM 指标。maca-samples 0_Introduction 中没有 mcEventElapsedTime 示例；事件 API 在 UseStreamCapture 仅用于 fork/join 依赖（mcEventCreate/Record/StreamWaitEvent），计时模式可参照 ../apis/event.md 与 device-stream-copy-event-smoke 的 rc=0 观测，但不是本样例源码。
- id: example-build-and-boundaries
  kind: doc
  section: 构建、清理与未验证项
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sample-intro-readme
  - sample-mcrtc-readme
  - sample-mcrtc-helper
  - sample-mcrtc-host
  locator: README.md#L1-L49; vectorAdd_mcrtc/README.md#L1-L20; mcrtc_helper.h#L52-L160
  note: 0_Introduction README 汇总每个样例的主题（graph/UseStreamCapture/mcrtc/async/profiler/dynamicParallelism 等）；vectorAdd_mcrtc README 列出 compileFileToBitcode/mcModuleGetFunction/loadCode/mcModuleLaunchKernel/mcDeviceSynchronize。helper 中 compileParams 最后被 free，但 mcrtcProgram 未 destroy、module 未 unload、memBlock 未释放；loadCode 内部 free(code) 说明调用方不能再使用 bitcode。样例均假设单卡默认设备与 /opt/maca 路径，未验证跨设备、多流竞争或错误注入。
---
# MACA Runtime 可复习样例：mcGraph、mcrtc、async 与 profilerScope

**直接结论**：`maca-samples@e6de14cc` 的 `0_Introduction` 提供了一套可迁移的最小骨架：Graph 用 `mcGraphCreate/mcGraphAdd*` 或 `mcStreamBeginCapture/EndCapture`；动态 kernel 用 `mcrtcCreateProgram -> mcrtcCompileProgram -> mcrtcGetBitcode -> mcModuleLoadData -> mcModuleGetFunction -> mcModuleLaunchKernel`；异步数据路径用 `mcMemcpyAsync`/`mcMemsetAsync`/`mcMallocAsync`/`mcFreeAsync`；profiler 用 `mcProfilerStart/mcProfilerStop` 包住目标 launch。**所有样例都是演示而非生产封装**：返回码检查、流依赖、初始化与泄漏处理需要按本文补齐。

## mcGraph 两种写法：显式节点图与流捕获

### 1) 显式节点图（最适合固定 topology、需要手控依赖）

`maca-samples/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp:89-159` 的序列：

```cpp
mcStreamCreate(&graphStream);
mcGraphCreate(&graph, 0);
mcGraphAddMemcpyNode1D(&memcpyNode1, graph, nullptr, 0, deviceA, hostA, bytes, mcMemcpyHostToDevice);
mcGraphAddMemcpyNode1D(&memcpyNode2, graph, nullptr, 0, deviceB, hostB, bytes, mcMemcpyHostToDevice);

kernelNodeParams.func = (void *)vectoradd_float;
kernelNodeParams.gridDim = dim3(1, 1, 1);
kernelNodeParams.blockDim = dim3(256, 1, 1);
kernelNodeParams.sharedMemBytes = 0;
void *kernArgs[5] = {(void *)&deviceA, (void *)&deviceB, (void *)&deviceC, &width, &height};
kernelNodeParams.kernelParams = (void **)kernArgs;   // 注意：元素是参数地址
kernelNodeParams.extra = NULL;
mcGraphAddKernelNode(&kernelNode, graph, deps.data(), deps.size(), &kernelNodeParams);

mcGraphAddMemcpyNode1D(&memcpyNode3, graph, &kernelNode, 1, hostC, deviceC, bytes, mcMemcpyDeviceToHost);
mcGraphGetNodes(graph, nullptr, &nodesNumber);       // 查询节点数
mcGraphInstantiate(&graphExec, graph, &errorNode, logBuffer, sizeof(logBuffer));
mcGraphLaunch(graphExec, graphStream);
mcStreamSynchronize(graphStream);
mcGraphExecDestroy(graphExec); mcGraphDestroy(graph); mcStreamDestroy(graphStream);
```

源码注释特别提醒 `kernArgs` 写法「easily meet usage error」（`maca-samples/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp:112-116`）。**生产改写**：每步检查返回码；把 `errorNode` 类型与 `logBuffer` 打印出来；不要假设 `mcGraphAdd*` 的 dependencies 数组在函数返回后仍被引用（样例用 `std::vector` 的局部变量且随即 clear/reuse，属于按值拷贝安全的用法，但应按 header 契约确认）。

### 2) 流捕获（最适合已有 eager 代码直接冻结）

`maca-samples/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:89-126` 的关键序列：

```cpp
mcStreamCreate(&graphStream); mcStreamCreate(&memcpyStream1); mcStreamCreate(&memcpyStream2);
mcEventCreate(&forkEvent); mcEventCreate(&memcpyEvent1); mcEventCreate(&memcpyEvent2);

mcStreamBeginCapture(graphStream, mcStreamCaptureModeGlobal);
mcEventRecord(forkEvent, graphStream);                    // fork
mcStreamWaitEvent(memcpyStream1, forkEvent);              // 侧流进入 capture
mcStreamWaitEvent(memcpyStream2, forkEvent);
mcMemcpyAsync(deviceA, hostA, bytes, mcMemcpyHostToDevice, memcpyStream1);
mcEventRecord(memcpyEvent1, memcpyStream1);
mcMemcpyAsync(deviceB, hostB, bytes, mcMemcpyHostToDevice, memcpyStream2);
mcEventRecord(memcpyEvent2, memcpyStream2);
mcStreamWaitEvent(graphStream, memcpyEvent1);             // join
mcStreamWaitEvent(graphStream, memcpyEvent2);
vectoradd_float<<<dim3(1), dim3(256), 0, graphStream>>>(deviceA, deviceB, deviceC, width, height);
mcMemcpyAsync(hostC, deviceC, bytes, mcMemcpyDeviceToHost, graphStream);
mcStreamEndCapture(graphStream, &graph);
mcGraphInstantiate(&graphExec, graph, &errorNode, logBuffer, sizeof(logBuffer));
mcGraphLaunch(graphExec, graphStream);
mcStreamSynchronize(graphStream);
mcGraphExecDestroy(graphExec); mcGraphDestroy(graph); mcStreamDestroy(graphStream);
mcStreamDestroy(memcpyStream1); mcStreamDestroy(memcpyStream2);
```

**边界**：样例不检查返回码；捕获期间不要做额外同步或内存分配；跨流必须 fork/join（详见 [mcGraph 捕获与重放](../guides/mcgraph-capture-replay-update-and-cross-stream.md)）。

## mcrtc 运行时编译与 mcModule 启动

`Common/mcrtc_helper.h:52-160` 给出了可复用的两级流程（注意 head 里定义的 `MCRTC_SAFE_CALL` 在错误时直接 `exit(1)`）：

```cpp
// 1) 读源文件为 NUL 结尾的 memBlock
mcrtcProgram prog;
mcrtcCreateProgram(&prog, memBlock, filename, 0, NULL, NULL);
mcrtcResult res = mcrtcCompileProgram(prog, numCompileOptions, compileParams);

// 2) 打印 log（即使编译成功也可能有非空 log）
mcrtcGetProgramLogSize(prog, &logSize);
mcrtcGetProgramLog(prog, log);
if (strlen(log) >= 2) { std::cerr << log; }
MCRTC_SAFE_CALL("mcrtcCompileProgram", res);

// 3) 取 bitcode
mcrtcGetBitcodeSize(prog, &bitcodeSize);
mcrtcGetBitcode(prog, bitcode);

// 4) 加载模块（loadCode 内部 mcModuleLoadData 后立刻 free(code)）
mcModule_t module;
mcModuleLoadData(&module, bitcode);
mcFunction_t kernel_addr;
mcModuleGetFunction(&kernel_addr, module, "vectorAdd");
```

`maca-samples/0_Introduction/vectorAdd_mcrtc/vectorAdd_kernel.maca:27-36` 提供入口：`extern "C" __global__ void vectorAdd(const float *A, const float *B, float *C, int numElements)`。

host 启动（`maca-samples/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp:105-115`）：

```cpp
void *arr[] = {reinterpret_cast<void *>(&d_A), reinterpret_cast<void *>(&d_B),
               reinterpret_cast<void *>(&d_C), reinterpret_cast<void *>(&numElements)};
mcModuleLaunchKernel(kernel_addr,
                     blocksPerGrid, 1, 1,
                     256, 1, 1,
                     0, 0,          // sharedMemBytes, stream
                     &arr[0],       // kernelParams
                     0);            // extra
mcDeviceSynchronize();
```

**边界与清理**：样例未调用 `mcrtcDestroyProgram`/`mcModuleUnload`，也未释放 `memBlock`；`loadCode()` 会 `free(code)`，所以 caller 不能在 load 后再读 bitcode（`maca-samples/Common/mcrtc_helper.h:154-160`）。helper 的 `requiresCGheaders` 分支只拼 `--include-path`（用于 `maca_cooperative_groups.h`），样例传 0；README 列出的 API 与源码一致（`maca-samples/0_Introduction/vectorAdd_mcrtc/README.md:1-20`）。**生产建议**：把 `exit(1)` 改为返回错误、打印 log 后在失败路径销毁 prog/module、释放 memBlock。

## 异步拷贝、填充与流有序分配

| 样例 | 关键 API 序列 | 同步/校验 | 边界 |
|---|---|---|---|
| `asyncMemcpy` | `mcMalloc` -> `mcStreamCreate` -> `mcMemcpyAsync(H2D)` -> `iota<<<...>>>`（**默认流**）-> `mcMemcpyAsync(D2H, stream)` -> `mcStreamSynchronize` | 逐字节 `host[i] == char(i)` | kernel 与 D2H 跨流却无事件依赖；只靠最终 sync，属于样例隐患（`maca-samples/0_Introduction/asyncMemcpy/asyncMemcpy.cpp:43-77`） |
| `asyncMemset` | `mcStreamCreate` -> 对 `A_d+offset`（offset=3..0）`mcMemsetAsync` 主段，再 `mcMemsetAsync` 头尾 `offset` 字节 -> `mcStreamSynchronize` -> `mcMemcpy` D2H -> 分段校验 | 校验主段 `0x1D`、头 `0x1C`、尾 `0x1E` | 非对齐起止指针（+1/+2/+3）是刻意测试；样例不检查返回码（`maca-samples/0_Introduction/asyncMemset/asyncMemset.cpp:31-99`） |
| `asyncExec` | 循环 20 次 `mcMallocAsync(..., NULL)` -> `mcMemcpyAsync(H2D, NULL)` -> `kernel_add` -> `mcMemcpyAsync(D2H, NULL)` -> `mcFreeAsync(..., NULL)`；循环后 `mcStreamSynchronize(NULL)` | `fabs(host[i] - iterations*(iterations-1)/2) <= 1e-3` | 全部用默认流(NULL)；`mcMallocHost` 固定输出 buffer；未检查每次 API 返回码（`maca-samples/0_Introduction/asyncExec/asyncExec.cpp:44-76`） |
| `dynamicParallelism` | 父 kernel `dynamic_parallelism_kernel<<<8,128>>>` 内调用 `partial_sum<<<1,1>>>(dst, src, tid)` | host `mcMemcpy` D2H 后逐元素校验 | kernel 后直接 `mcMemcpy` 未显式同步/检查 `mcGetLastError`；注释称 child 计算 partial sum，但父/子读写同一 `output` 的竞态需按语义复核（`maca-samples/0_Introduction/dynamicParallelism/dynamicParallelism.cpp:37-113`） |

**SOMA 样例**（`mcMemPoolCreate` + `mcMallocFromPoolAsync` + `mcFreeAsync` + `mcMemPoolDestroy`）见 [内存池与 VMM/IPC](../guides/maca-memory-pool-vmm-pinned-unified-and-ipc.md)，此处不重复。

## 事件计时与 profiler 作用域标记

### profilerScope（固定样例）

`maca-samples/0_Introduction/profilerScope/profilerScope.cpp:49-90`：

```cpp
vectorAdditionWithoutProfiling<<<gridSize, blockSize>>>(...);  // 被 start 前 launch，不计入
mcProfilerStart();
vectorAdditionWithProfiling<<<gridSize, blockSize>>>(...);     // 3 次
vectorAdditionWithProfiling<<<gridSize, blockSize>>>(...);
vectorAdditionWithProfiling<<<gridSize, blockSize>>>(...);
mcProfilerStop();
vectorAdditionWithoutProfiling<<<gridSize, blockSize>>>(...);  // 不计入
mcProfilerStart();
vectorAdditionWithProfiling<<<gridSize, blockSize>>>(...);     // 2 次
vectorAdditionWithProfiling<<<gridSize, blockSize>>>(...);
mcProfilerStop();
vectorAdditionWithoutProfiling<<<gridSize, blockSize>>>(...);  // 不计入
```

配套配置 `maca-samples/0_Introduction/profilerScope/mcProfiler.json:1-35`：

- `action = "config,disable,kernel_collect,read_dump,enable"`
- `conditions = { kernelnames: [], counts: 40, profile_from_start: true, is_perkernel: false }`
- `perfList.CE` / `perfList.RM` 给出 collector 与 metrics 列表（如 `CE_PERF_ACTIVE_CYCLES`、`RM_PERF_DISPATCHED_WAVES_P0`）。

按 Makefile/README，运行需 `./profilerScope --profile-from-start` 且环境设置 `MCTX_TARGET_PROFILE_PATH=$(pwd)`（通过 `maca-samples/0_Introduction/README.md:24-25` 与样例 makefile 的 run 目标）。**边界**：只验证了「start/stop 之间的 launch 被采集」这一控制流；未在本卡验证计数是否正确、是否支持嵌套或跨流。

### 事件计时（非样例源码，构造模式）

`0_Introduction` 中没有 `mcEventElapsedTime` 的样例，事件 API 只用于同步依赖：`maca-samples/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:99-120` 的 `mcEventCreate`/`mcEventRecord`/`mcStreamWaitEvent`，以及 `simpleIPC` 的 `mcEventInterprocess`。计时骨架（需按 [Event API](../apis/event.md) 与 [device-stream-copy-event-smoke](device-stream-copy-event-smoke.md) 的实测观测确认返回码）：

```cpp
mcEvent_t start, stop;
mcEventCreate(&start); mcEventCreate(&stop);          // 计时需要可计时事件
mcEventRecord(start, stream);
launch_or_memcpy(..., stream);
mcEventRecord(stop, stream);
mcStreamSynchronize(stream);                          // 确保 stop 完成
float ms = 0.0f;
mcEventElapsedTime(&ms, start, stop);                 // 样例未覆盖，需检查 rc
mcEventDestroy(start); mcEventDestroy(stop);
```

## 构建、清理与未验证项

- **构建约定**：`maca-samples` 各目录用 makefile，`MXCC=$(MACA_PATH)/mxgpu_llvm/bin/mxcc`、`MXCCFLAGS=-x maca`（见 `maca-samples/0_Introduction/README.md:1-49` 的样例索引与各 Makefile；README 仅列样例用途，不证明性能或跨版本行为）。
- **样例的共性缺口**：多数样例不检查返回码；`vectorAdd_mcrtc` 不销毁 `mcrtcProgram`/`mcModule_t`；`asyncMemcpy` 存在跨流顺序隐患；`dynamicParallelism` 未同步/查错；`profilerScope` 不校验采集计数；所有样例默认单卡默认设备。
- **不能外推的结论**：样例的 API 调用顺序可复用，但其「跑通即成功」的校验与未检查错误码不能作为生产验收合同。上机前请按 [Runtime API 调用顺序](../guides/runtime-api-overview.md)、[Stream](../apis/stream.md)、[Event](../apis/event.md)、[Launch](../apis/launch.md) 核对返回码与错误语义；编译器/反汇编分诊见 [mxcc CLI](../../../kernel/shared/guides/mxcc-cli-options-and-device-link.md) 与 [mxcc 编译与 spill 诊断](../../../kernel/shared/guides/mxcc-compiler-flags-llvm-passes-and-spill-diagnosis.md)，算子反模式见 [MACA 算子优化反模式与回归](../../../kernel/shared/runbooks/maca-operator-optimization-anti-patterns-and-regressions.md)。
- **未上机**：本卡全部为源码审计；未运行任何样例，未测 event elapsed 精度、profiler 百分比或多个 SDK 版本差异。
