---
type: API
title: MACA Runtime Stream 创建、同步与销毁
description: mcStreamCreate / mcStreamCreateWithFlags / mcStreamDestroy / mcStreamQuery / mcStreamSynchronize / mcStreamWaitEvent 的签名、flags（mcStreamDefault、mcStreamNonBlocking）、默认流与 mcStreamPerThread、入队与完成边界、固定样本用法与 C500 smoke 观测。
tags:
- task.lookup
- task.implementation
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
sources:
- key: sdk-header-audit
  role: header
  resource: sources/evidence/runtime-maca-c500-20261221/header-signatures.txt
  locator: header-signatures.txt#L44-L58
- key: obs
  role: evidence
  observation: obs-c500-runtime-maca-20261221
  resource: sources/observations/obs-c500-runtime-maca-20261221.yaml
  locator: raw-output.txt#L41-L41,L44-L44
- key: sample-asyncmemcpy
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L43-L77
  locator: 0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L43-L77
- key: sample-asyncexec
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncExec/asyncExec.cpp#L52-L65
  locator: 0_Introduction/asyncExec/asyncExec.cpp#L52-L65
- key: sample-simpleipc
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/simpleIPC/simpleIPC.cpp#L113-L197
  locator: 0_Introduction/simpleIPC/simpleIPC.cpp#L113-L197
- key: sample-soma
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/soma/soma.cpp#L101-L143
  locator: 0_Introduction/soma/soma.cpp#L101-L143
- key: sample-sharedmemory
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/sharedMemory/sharedMemory.cpp#L160-L165
  locator: 0_Introduction/sharedMemory/sharedMemory.cpp#L160-L165
- key: sample-stream-capture
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L95-L160
  locator: 0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L95-L160
aliases:
- stream
- mcStreamCreate
- mcStreamCreateWithFlags
- mcStreamDestroy
- mcStreamSynchronize
- mcStreamQuery
- mcStreamWaitEvent
- mcStreamNonBlocking
- 流同步
claims:
- id: stream-create-destroy-contract
  kind: declaration
  section: 创建、flags 与销毁
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-asyncmemcpy
  - sample-simpleipc
  locator: mc_runtime_api.h#L917-L952; mc_runtime_api.h#L981-L996; mc_runtime_types.h#L155-L158; mc_runtime_types.h#L1597-L1600; 0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L52-L75; 0_Introduction/simpleIPC/simpleIPC.cpp#L115-L119
  note: mcStreamCreate(mcStream_t* stream) 在堆上创建异步流并返回不透明句柄，句柄离开作用域不会自动释放，必须 mcStreamDestroy；mcStreamCreateWithFlags(pStream, flags) 支持 mcStreamDefault 0x00 与 mcStreamNonBlocking 0x01（不与 NULL 流隐式同步）；mcStreamDestroy(stream) 若设备仍有未完成工作会立即返回，待设备完成后再释放资源；mcStreamPerThread 0x02 与 mcStreamAllThreads 0x01 是特殊流句柄（mc_runtime_types.h:1597-1600）；simpleIPC 样本使用 mcStreamCreateWithFlags(&stream, mcStreamNonBlocking)。
- id: stream-order-query-sync
  kind: declaration
  section: 入队、查询与同步
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-asyncmemcpy
  - sample-simpleipc
  - sample-soma
  - sample-sharedmemory
  locator: mc_runtime_api.h#L1088-L1116; raw-output.txt#L41-L41; 0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L52-L57; 0_Introduction/simpleIPC/simpleIPC.cpp#L147-L174; 0_Introduction/soma/soma.cpp#L101-L133; 0_Introduction/sharedMemory/sharedMemory.cpp#L160-L163
  note: 流内操作（mcMemcpyAsync、mcMemsetAsync、内核启动等）按入队顺序执行；mcStreamQuery 文档称全部完成返回 mcSuccess、未完成返回 mcErrorNotReady，mcStreamSynchronize 阻塞到流内全部操作完成并返回 mcSuccess 或 mcErrorInvalidResourceHandle；样本在异步拷贝/内核后用 mcStreamSynchronize(stream) 再回读校验，sharedMemory 用 mcStreamSynchronize(0) 后紧接 mcGetLastError 检查；本次 C500 smoke 在同步前后调用 mcStreamQuery 均得到 0 mcSuccess（小负载已完成，不能据此把 query 当同步屏障）。
- id: stream-wait-event-contract
  kind: declaration
  section: 跨流等待 mcStreamWaitEvent
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-simpleipc
  - sample-stream-capture
  locator: mc_runtime_api.h#L1118-L1138; mc_runtime_types.h#L54-L56; 0_Introduction/simpleIPC/simpleIPC.cpp#L147-L174; 0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L103-L126
  note: mcStreamWaitEvent(stream, event, flags=0) 让 stream 之后提交的工作等待 event 所捕获的工作全部完成，设备端可高效同步，event 可来自其他设备；flags 支持 mcEventWaitDefault 0x00 与 mcEventWaitExternal 0x01（捕获图时作为外部事件节点）；样本用 mcStreamWaitEvent(stream, events[bufferId], 0) 做跨进程缓冲复用与回读前等待，以及用 forkEvent/memcpyEvent1/2 在三条流间 fork/join。
- id: stream-smoke-observed
  kind: experiment
  section: C500 smoke 观测与边界
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: raw-output.txt#L41-L41,L44-L44
  note: 单张空闲 C500 GPU 0、MACA 3.10.1.11：mcStreamCreate 与 mcStreamCreateWithFlags(&s2, mcStreamNonBlocking) 均返回 0；两流事件 fork/join 的 mcMemcpyAsync/mcMemsetAsync/内核路径返回 0；mcStreamQuery 在流同步前与同步后均返回 0 mcSuccess；两次 mcStreamSynchronize 与两次 mcStreamDestroy 均返回 0；未测试流销毁时仍有未完成工作的行为、非法句柄、优先级流、流捕获或性能。
---
# MACA Runtime Stream 创建、同步与销毁

Stream 是 enqueue 顺序与完成边界的载体：`mcMemcpyAsync`、`mcMemsetAsync`、`<<<...>>>` 与 `mcLaunchKernel` 的 stream 参数都绑定到流。签名与行段来自 C500 容器安装的 MACA 3.10.1.11 头文件；实机值来自 `obs-c500-runtime-maca-20261221`。

**直接结论**：`mcStreamDestroy` 不是同步点，流仍有未完成工作时会立即返回；`mcStreamQuery` 的小负载返回值不能替代 `mcStreamSynchronize`；非阻塞流与 NULL 流没有隐式同步，跨流顺序必须用事件等待或显式同步。

## 创建、flags 与销毁

```c
mcError_t mcStreamCreate(mcStream_t *stream);                              // mc_runtime_api.h:933
mcError_t mcStreamCreateWithFlags(mcStream_t *pStream, unsigned int flags); // mc_runtime_api.h:952
mcError_t mcStreamDestroy(mcStream_t stream);                              // mc_runtime_api.h:996
```

- `mcStreamCreate` 创建异步流并以不透明句柄返回；文档说明流在堆上分配，**句柄离开作用域不会释放内存**，应用必须调用 `mcStreamDestroy`（`mc_runtime_api.h:917-933`）。返回 `mcSuccess` 或 `mcErrorInvalidValue`。
- `mcStreamCreateWithFlags` 的 `flags`（`mc_runtime_types.h:155-158`）：`mcStreamDefault 0x00`（与 `mcStreamCreate` 等价的默认创建标志）、`mcStreamNonBlocking 0x01`（流中工作可与 NULL 流并发，且不与其做隐式同步）。`mc_runtime_api.h:935-952` 只列出这两种受支持取值。
- 头文件另定义 `mcStreamAllThreads ((mcStream_t)0x01)` 与 `mcStreamPerThread ((mcStream_t)0x02)` 作为特殊句柄（`mc_runtime_types.h:1597-1600`）：前者表示所有主机线程共享的默认流，后者表示每线程各自的默认流。
- `mcStreamDestroy` 返回 `mcSuccess`/`mcErrorInvalidValue`/`mcErrorInvalidResourceHandle`；如果设备仍在流上工作，函数**立即返回**，流资源在设备完成全部工作后自动释放（`mc_runtime_api.h:981-996`）——因此销毁不是等待完成的同步点。
- 固定样本：
  - `asyncMemcpy.cpp:52-53,75`：`mcStreamCreate(&stream)` → 异步拷贝 → `mcStreamSynchronize(stream)` → 校验 → `mcStreamDestroy(stream)`。
  - `simpleIPC.cpp:115-117,196`：`mcStreamCreateWithFlags(&stream, mcStreamNonBlocking)` 后用于跨进程 IPC 事件等待，结束时 `mcStreamDestroy(stream)`。
  - `soma.cpp:101-142`：`mcStreamCreate(&stream)` 串起池分配/拷贝/内核/异步释放，`mcStreamSynchronize(stream)` 校验后再 `mcStreamDestroy`。

## 入队、查询与同步

```c
mcError_t mcStreamQuery(mcStream_t stream);        // mc_runtime_api.h:1101
mcError_t mcStreamSynchronize(mcStream_t stream);  // mc_runtime_api.h:1116
```

- **入队不是完成**：`mcStreamQuery` 文档称所有流内操作完成时返回 `mcSuccess`，否则返回 `mcErrorNotReady`（`mc_runtime_api.h:1088-1101`）；`mcStreamSynchronize` 阻塞到流内全部操作完成后再返回（若设备设置 `mcDeviceScheduleBlockingSync`，主机线程阻塞到流完成），返回 `mcSuccess` 或 `mcErrorInvalidResourceHandle`（`mc_runtime_api.h:1103-1116`）。`mcStreamQuery` 的 `mcSuccess` 语义在统一内存下等价于已调用 `mcStreamSynchronize`，但不等待未来入队工作。
- 流内顺序：同一流上的 `mcMemcpyAsync`、`mcMemsetAsync`、`<<<grid, block, shared, stream>>>`、`mcLaunchKernel(..., stream)` 按提交顺序执行；不同流之间（尤其 `mcStreamNonBlocking` 流与 NULL 流之间）没有隐式同步，必须使用事件等待或显式同步（见 [Event](event.md) 与 [mcStreamWaitEvent](#跨流等待-mcstreamwaitevent)）。
- 固定样本：
  - `asyncMemcpy.cpp:54-57`：`mcStreamCreate` 创建的是默认（非 non-blocking）流；样本把两次 `mcMemcpyAsync` 放在 `stream` 上，却把 `iota<<<...>>>` 启动在**默认流**（第 55 行未传 stream），随后 `mcStreamSynchronize(stream)`。该写法依赖默认流与 NULL 流的隐式同步；若把 `stream` 改为 `mcStreamNonBlocking`，默认流上的内核与 stream 上的拷贝之间不再有隐式排序，需要把内核放进同一流或用事件连接。
  - `sharedMemory.cpp:160-163`：`mcStreamSynchronize(0)` 等待 NULL 流后立即 `mcGetLastError()` 检查；`soma.cpp:133` 与 `simpleIPC.cpp:174` 在回读/校验前 `mcStreamSynchronize(stream)`。
  - `asyncExec.cpp:57-65`：在 NULL 流上循环 `mcMallocAsync`/`mcMemcpyAsync`/内核/`mcFreeAsync`，最后 `mcStreamSynchronize(NULL)`。

## 跨流等待 mcStreamWaitEvent

```c
mcError_t mcStreamWaitEvent(mcStream_t stream, mcEvent_t event, unsigned int flags /* = 0 */);  // mc_runtime_api.h:1138
```

- 让 `stream` 之后提交的所有工作等待 `event` 捕获的工作全部完成；同步在设备端高效执行，`event` 可以来自不同设备（`mc_runtime_api.h:1118-1138`）。返回 `mcSuccess`/`mcErrorInvalidValue`/`mcErrorInvalidResourceHandle`。
- `flags`（`mc_runtime_types.h:54-56`）：`mcEventWaitDefault 0x00`、`mcEventWaitExternal 0x01`（流捕获时把事件作为外部事件节点）。
- 固定样本：
  - `simpleIPC.cpp:147-174`：`mcStreamWaitEvent(stream, events[bufferId], 0)` → `simpleKernel<<<...>>>` → `mcGetLastError()` → `mcEventRecord(events[bufferId], stream)`，回读前再次 `mcStreamWaitEvent(stream, events[id], 0)` 后 `mcMemcpyAsync` 与 `mcStreamSynchronize(stream)`。
  - `UseStreamCapture/vectorAddGraphOnExistingCode.cpp:95-126`：在三条流间用 `forkEvent` 与 `memcpyEvent1/2` 做 fork/join（详见 [Event](event.md)）。

## C500 smoke 观测与边界

- 2026-12-21，`obs-c500-runtime-maca-20261221`（单张空闲 C500 GPU 0，MACA 3.10.1.11）：`mcStreamCreate(&s1)` 与 `mcStreamCreateWithFlags(&s2, mcStreamNonBlocking)` 返回 `0`；`mcMemcpyAsync`/`mcMemsetAsync`/两流事件 fork/join 内核路径返回 `0`；`mcStreamQuery` 在同步前与同步后均返回 `0 mcSuccess`；两次 `mcStreamSynchronize`、`mcStreamDestroy` 均返回 `0`（`raw-output.txt:41,44`，完整输出见 [smoke 样例](../examples/device-stream-copy-event-smoke.md)）。
- **反例/注意**：
  - 小负载下 `mcStreamQuery` 在同步前后都返回 `mcSuccess`，不能只用一次 query 判断“是否刚好还在执行”；需要等待完成时必须调用 `mcStreamSynchronize` 或 `mcDeviceSynchronize`。
  - `mcStreamDestroy` 在流仍有未完成工作时立即返回（文档语义），不能拿它当同步替代；本次 smoke 是在同步并销毁前已完成工作，未测“带未完成工作销毁”的实际释放时机。
  - 头文件 `mc_runtime_api.h:913-915` 注明 `mcStreamAttachMemAsync` 在 MC runtime 中“not (yet) supported”；`mcStreamBeginCapture`/`mcStreamEndCapture`（`mc_runtime_api.h:1248-1291`）在 3.10.1.11 声明存在且样本可用，但本次 smoke 未测试图捕获。
- **未验证**：非法/已销毁句柄的返回码、`mcStreamCreateWithPriority`、多设备流、图捕获重放、并发多流性能；只绑定 C500 + 3.10.1.11 安装头文件与单次运行。

## 相关卡

- 入口：[Runtime API 调用顺序](../guides/runtime-api-overview.md) · 样例：[C500 端到端 smoke](../examples/device-stream-copy-event-smoke.md)
- API：[设备管理](device-management.md) · [内存管理](memory-management.md) · [Event](event.md) · [内核启动](launch.md) · [流回调与错误通知](stream-callback.md)
- 迁移：[CUDA→MACA 符号对照](../../../kernel/shared/interoperability/cuda-to-maca.md)（`cudaStreamCreate→mcStreamCreate`、`cudaStreamNonBlocking→mcStreamNonBlocking`、`cudaStreamSynchronize→mcStreamSynchronize` 等）
