---
type: API
title: MACA Runtime Event 记录、跨流依赖与计时
description: mcEventCreate / mcEventCreateWithFlags / mcEventRecord / mcEventQuery / mcEventSynchronize / mcEventElapsedTime / mcEventDestroy 的签名、flags、C++ 重载、跨流 fork/join、查询文档异常与 C500 smoke 观测。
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
  locator: header-signatures.txt#L76-L94
- key: obs
  role: evidence
  observation: obs-c500-runtime-maca-20261221
  resource: sources/observations/obs-c500-runtime-maca-20261221.yaml
  locator: raw-output.txt#L41-L41
- key: sample-stream-capture
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L89-L160
  locator: 0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L89-L160
- key: sample-simpleipc-event
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/simpleIPC/simpleIPC.cpp#L290-L343
  locator: 0_Introduction/simpleIPC/simpleIPC.cpp#L290-L343
- key: sample-simpleipc-use
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/simpleIPC/simpleIPC.cpp#L113-L197
  locator: 0_Introduction/simpleIPC/simpleIPC.cpp#L113-L197
aliases:
- event
- mcEventCreate
- mcEventCreateWithFlags
- mcEventRecord
- mcEventQuery
- mcEventSynchronize
- mcEventElapsedTime
- mcEventDestroy
- mcEventWaitDefault
- cross-stream-event
- 跨流事件
claims:
- id: event-lifecycle-and-flags
  kind: declaration
  section: 创建、flags 与销毁
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-simpleipc-event
  locator: mc_runtime_api.h#L1864-L1899; mc_runtime_api.h#L8050-L8053; mc_runtime_api.h#L2067-L2084; mc_runtime_types.h#L26-L32; 0_Introduction/simpleIPC/simpleIPC.cpp#L290-L303
  note: mcEventCreate(mcEvent_t* event) 创建事件；mcEventCreateWithFlags(event, flags) 支持 mcEventDefault 0x0（主动同步且支持计时）、mcEventBlockingSync 0x1（mcEventSynchronize 阻塞等待，降低 CPU 占用）、mcEventDisableTiming 0x2（不记录计时，同步更快）、mcEventInterprocess 0x4（支持 IPC）；C++ 头文件在 __cplusplus 下提供两参 mcEventCreate(event, flags) 内联重载并转发到 mcEventCreateWithFlags，固定样本 simpleIPC 用 mcEventCreate(&event, mcEventDisableTiming | mcEventInterprocess) 创建 IPC 事件；mcEventDestroy 释放事件，若事件仍在 recording 则立即返回并在设备同步后释放完成资源。
- id: event-record-and-stream-wait
  kind: declaration
  section: 记录与跨流等待
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-stream-capture
  - sample-simpleipc-use
  locator: mc_runtime_api.h#L1901-L1928; mc_runtime_api.h#L1118-L1138; mc_runtime_types.h#L54-L56; 0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L95-L126; 0_Introduction/simpleIPC/simpleIPC.cpp#L147-L174
  note: mcEventRecord(event, stream=nullptr) 把事件记录到流中，非 NULL 流上的事件在到达流队头、前序命令完成后转为 recorded；重复 record 会覆盖旧状态，对正在 recording 的事件再次 record 结果为未定义；mcStreamWaitEvent(stream,event,flags) 让 stream 后续工作等待事件捕获的工作，flags 为 mcEventWaitDefault 0x00 或 mcEventWaitExternal 0x01；UseStreamCapture 样本在 graphStream 记录 forkEvent，memcpyStream1/2 等待 forkEvent 后拷贝并各自记录 memcpyEvent1/2，graphStream 再等待两个事件后启动内核并回拷；simpleIPC 用事件做跨进程缓冲交接与回读前等待。
- id: event-query-sync-elapsed
  kind: declaration
  section: 查询、等待与计时
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: mc_runtime_api.h#L1965-L2013; mc_runtime_api.h#L2050-L2066; raw-output.txt#L41-L41
  note: mcEventSynchronize 阻塞到事件 ready（若从未 record 则立即返回）；mcEventElapsedTime(ms, start, stop) 返回毫秒、分辨率约 1 us，NULL 流记录的事件会等所有其他流完成后再记时间戳，非 NULL 流在队头记录；未 record 任一事件返回 mcErrorInvalidHandle，已 record 但时间戳未就绪返回 mcErrorNotReady；mcEventQuery 文档写作“全部完成返回 mcErrorNotReady、未完成或未记录返回 mcSuccess”（2057-2060），措辞与常规预期相反，本次 smoke 在同步前、同步后和未记录事件上都得到 0 mcSuccess。
- id: event-smoke-observed
  kind: experiment
  section: C500 smoke 观测与边界
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: raw-output.txt#L41-L41
  note: 单张空闲 C500 GPU 0、MACA 3.10.1.11：5 个事件（fork/done/start/stop/未记录）创建全部返回 0；mcEventRecord 对 fork/start/stop/done 返回 0；两次 mcStreamWaitEvent 返回 0；mcEventQuery(evDone) 在同步前与同步后均为 0 mcSuccess，mcEventQuery(未记录事件) 也为 0 mcSuccess；mcEventElapsedTime 返回 0 且 elapsed_ms=1.458944（非性能结论）；5 次 mcEventDestroy 返回 0。未测跨设备事件、IPC 事件、错误码或计时精度分布。
---
# MACA Runtime Event 记录、跨流依赖与计时

Event 用于表达流间依赖与时间点：`mcEventRecord` 在流中打点，`mcStreamWaitEvent` 让另一条流等待该点，`mcEventElapsedTime` 读取两点时间差。签名与行段来自 C500 容器安装的 MACA 3.10.1.11 头文件；实机值来自 `obs-c500-runtime-maca-20261221`。

**直接结论**：用 `mcEventRecord` 打点、`mcStreamWaitEvent` 建立跨流依赖；等待完成应使用 `mcEventSynchronize` 或流/设备同步，不要靠 `mcEventQuery` 返回值判断完成度（本 SDK 文档措辞与常规相反，实测未记录事件也返回 `mcSuccess`）；`mcEventSynchronize` 对从未记录的事件会立即返回，没有报错不代表事件曾被记录。

## 创建、flags 与销毁

```c
mcError_t mcEventCreate(mcEvent_t *event);                                  // mc_runtime_api.h:1876
mcError_t mcEventCreateWithFlags(mcEvent_t *event, unsigned int flags);     // mc_runtime_api.h:1899
// C++ only inline overload (mc_runtime_api.h:8050-8053):
// static inline mcError_t mcEventCreate(mcEvent_t *event, unsigned int flags);
mcError_t mcEventDestroy(mcEvent_t event);                                  // mc_runtime_api.h:2084
```

- `mcEventCreate` 返回 `mcSuccess`/`mcErrorNotInitialized`/`mcErrorInvalidValue`/`mcErrorLaunchFailure`/`mcErrorOutOfMemory`（`mc_runtime_api.h:1864-1876`）。`mcEventCreateWithFlags` 的 `flags`（`mc_runtime_types.h:26-32`）：
  - `mcEventDefault 0x0`：默认，主动同步并支持计时；
  - `mcEventBlockingSync 0x1`：`mcEventSynchronize` 阻塞等待（让出 CPU，降低 CPU 占用但可能增加延迟）；
  - `mcEventDisableTiming 0x2`：禁用计时记录，适合纯同步用途；
  - `mcEventInterprocess 0x4`：支持 IPC（配合 `mcIpcGetEventHandle`/`mcIpcOpenEventHandle`）。
  - 另有 `mcEventReleaseToDevice 0x40000000`、`mcEventReleaseToSystem 0x80000000`，注释明确在 MetaX 平台是 no-op（`mc_runtime_types.h:33-40`）。
- **C++ 两参重载**：头文件在 `#ifdef __cplusplus` 下提供 `mcEventCreate(mcEvent_t *event, unsigned int flags)` 并调用 `mcEventCreateWithFlags`（`mc_runtime_api.h:8050-8053`）。固定样本 `simpleIPC.cpp:298-303` 使用 `mcEventCreate(&event, mcEventDisableTiming | mcEventInterprocess)`；纯 C 代码需改用 `mcEventCreateWithFlags`。
- `mcEventDestroy` 释放事件内存；若事件正在 recording 且尚未完成，函数立即返回，完成资源在设备同步后释放（`mc_runtime_api.h:2067-2084`）。

## 记录与跨流等待

```c
mcError_t mcEventRecord(mcEvent_t event, mcStream_t stream /* = nullptr */);          // mc_runtime_api.h:1928
mcError_t mcStreamWaitEvent(mcStream_t stream, mcEvent_t event, unsigned int flags /* = 0 */);  // :1138
```

- `mcEventRecord` 返回 `mcSuccess`/`mcErrorInvalidValue`/`mcErrorNotInitialized`/`mcErrorInvalidHandle`/`mcErrorLaunchFailure`。非 NULL 流上的事件在到达该流队头、前序命令都执行完成后，从 recording 转为 recorded 并（若允许）记录时间戳；对同一事件重复 `mcEventRecord` 会覆盖旧状态；若对当前正在 recording 的事件再次调用，结果为未定义（两次 recording 可能竞争写入，顺序不保证）（`mc_runtime_api.h:1901-1928`）。不带 stream 参数等价于 NULL 流（`stream=nullptr`）。
- `mcStreamWaitEvent(stream, event, flags)` 让该流所有后续提交的工作等待事件捕获的工作完成；同步在设备端高效执行，`event` 可来自其他设备（`mc_runtime_api.h:1118-1138`）；`flags` 为 `mcEventWaitDefault 0x00` / `mcEventWaitExternal 0x01`（流捕获时作为外部事件节点，`mc_runtime_types.h:54-56`）。
- 固定样本的 fork/join 模式（`UseStreamCapture/vectorAddGraphOnExistingCode.cpp:95-126`）：
  1. `mcStreamCreate` 创建 `graphStream`、`memcpyStream1`、`memcpyStream2`；`mcEventCreate` 创建 `forkEvent`、`memcpyEvent1`、`memcpyEvent2`；
  2. `mcStreamBeginCapture(graphStream, mcStreamCaptureModeGlobal)` 后在 `graphStream` 记录 `forkEvent`；
  3. `mcStreamWaitEvent(memcpyStream1, forkEvent)` 与 `mcStreamWaitEvent(memcpyStream2, forkEvent)` 把两个拷贝流转入捕获；
  4. 两条拷贝流各自 `mcMemcpyAsync` 并记录 `memcpyEvent1/2`；
  5. `mcStreamWaitEvent(graphStream, memcpyEvent1/2)` 汇合后启动内核算子、回拷并 `mcStreamEndCapture`；之后 `mcStreamSynchronize(graphStream)` 校验。
  `simpleIPC.cpp:147-174` 则用 `mcStreamWaitEvent(stream, events[bufferId], 0)` → 内核 → `mcEventRecord(events[bufferId], stream)` 做跨进程缓冲复用，回读前额外等待 `events[id]`。

跨流 fork/join 需要与流的创建、非阻塞标志和同步语义配套；流侧差异见 [Stream](stream.md)。如果需要在流完成或出错时通知主机，跳到 [流回调与错误通知](stream-callback.md) 查看回调/主机函数差异与禁止在回调内调用 API 的约束。

## 查询、等待与计时

```c
mcError_t mcEventSynchronize(mcEvent_t event);                                       // mc_runtime_api.h:1981
mcError_t mcEventElapsedTime(float *ms, mcEvent_t start, mcEvent_t stop);            // mc_runtime_api.h:2013
mcError_t mcEventQuery(mcEvent_t event);                                             // mc_runtime_api.h:2066
```

- `mcEventSynchronize` 阻塞到事件 ready，等待的是 `mcEventRecord` 指定流中的前序工作；**如果从未对该事件调用 `mcEventRecord`，函数立即返回**（`mc_runtime_api.h:1965-1981`）。
- `mcEventElapsedTime` 返回毫秒，分辨率约 1 us；NULL 流记录的事件会阻塞到所有其他流命令完成后记录时间戳，非 NULL 流在队头记录时间戳，因此事件时间可能晚于主机调用 `mcEventRecord` 的时刻。若任一事件未记录则返回 `mcErrorInvalidHandle`；已记录但时间戳尚未就绪（`mcEventQuery` 会返回 `mcErrorNotReady`）则返回 `mcErrorNotReady`（`mc_runtime_api.h:1983-2013`）。
- **`mcEventQuery` 文档异常**：`mc_runtime_api.h:2057-2060` 写作“如果对应流中所有命令都已完成则返回 `mcErrorNotReady`，如果工作尚未完成或从未调用 `mcEventRecord` 则返回 `mcSuccess`”。这与 `mcStreamQuery`（完成返回 `mcSuccess`、未完成返回 `mcErrorNotReady`，`mc_runtime_api.h:1088-1101`）的措辞相反。本次 C500 实测：对已记录事件同步前返回 `0 mcSuccess`，同步后返回 `0 mcSuccess`，对**未记录事件**也返回 `0 mcSuccess`（`raw-output.txt:41`）。结论：在这套 SDK 上不要把 `mcEventQuery` 的返回值按常规 CUDA 习惯解释为“完成度=Success”；需要确保完成时用 `mcEventSynchronize` 或流/设备同步。

## C500 smoke 观测与边界

- 2026-12-21，`obs-c500-runtime-maca-20261221`（单张空闲 C500 GPU 0，MACA 3.10.1.11，`mxcc 1.0.0 (a4e493749b)`）：创建 5 个事件（`evFork`/`evDone`/`evStart`/`evStop`/`evUnrec`）全部 `rc=0`；`mcEventRecord` 4 次 `rc=0`；两次 `mcStreamWaitEvent` `rc=0`；`mcEventQuery(evDone)` 同步前/后均 `0 mcSuccess`；`mcEventQuery(evUnrec)` 为 `0 mcSuccess`；`mcEventElapsedTime(&ms, evStart, evStop)` `rc=0`，`elapsed_ms=1.458944`（仅为一次 1024-float kernel 的时间读数示意，不是性能结论）；5 次 `mcEventDestroy` 均 `rc=0`（`raw-output.txt:41`）。
- **反例/边界**：
  - `mcEventSynchronize` 对从未记录的事件立即返回（文档），因此“调用 synchronize 没有报错”不等于事件曾被记录。
  - `mcEventElapsedTime` 在事件未就绪时返回 `mcErrorNotReady`，未 record 时返回 `mcErrorInvalidHandle`；本次 smoke 只测了同步后计时成功路径。
  - IPC 事件（`simpleIPC.cpp:300-301` 的 `mcEventDisableTiming | mcEventInterprocess`）与跨设备事件等待未在本次 C500 观测中实测；图捕获（`mcStreamBeginCapture`/`mcStreamEndCapture`）也未在本次观测中实测。
  - 仅绑定 C500 + 3.10.1.11 安装头文件与单次运行。

## 相关卡

- 入口：[Runtime API 调用顺序](../guides/runtime-api-overview.md) · 样例：[C500 端到端 smoke](../examples/device-stream-copy-event-smoke.md)
- API：[设备管理](device-management.md) · [内存管理](memory-management.md) · [Stream](stream.md) · [内核启动](launch.md) · [流回调与错误通知](stream-callback.md)
- 迁移：[CUDA→MACA 符号对照](../../../kernel/shared/interoperability/cuda-to-maca.md)（`cudaEventCreate→mcEventCreate`、`cudaEventRecord→mcEventRecord`、`cudaStreamWaitEvent→mcStreamWaitEvent` 等）
