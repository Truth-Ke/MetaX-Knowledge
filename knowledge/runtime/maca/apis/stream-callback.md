---
type: API
title: MACA Runtime 流回调、异步错误与错误状态边界
description: mcStreamAddCallback 与 mcLaunchHostFunc 的签名、回调类型、执行顺序与禁用 API 约束；mcGetLastError/mcPeekAtLastError 错误状态与文档中的异步错误提示；并给出 C500 success-path smoke 与未验证边界。
tags:
- task.lookup
- task.debugging
- topic.runtime
- topic.debugging
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
sources:
- key: sdk-header-audit
  role: header
  resource: sources/evidence/runtime-maca-c500-20261221/header-signatures.txt
  locator: header-signatures.txt#L56-L58,L72-L73,L95-L102,L699-L712
- key: obs
  role: evidence
  observation: obs-c500-runtime-maca-20261221
  resource: sources/observations/obs-c500-runtime-maca-20261221.yaml
  locator: raw-output.txt#L38-L43
- key: smoke-src
  role: example
  resource: sources/evidence/runtime-maca-c500-20261221/runtime_smoke.cpp
  locator: runtime_smoke.cpp#L20-L40,L238-L275
aliases:
- stream-callback
- mcStreamAddCallback
- mcLaunchHostFunc
- mcStreamCallback_t
- mcHostFn_t
- async-error
- 流回调
- 异步错误
claims:
- id: stream-callback-contract
  kind: declaration
  section: mcStreamAddCallback 契约
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: mc_runtime_api.h#L1140-L1181; mc_runtime_types.h#L1590-L1590; runtime_smoke.cpp#L20-L34,L239-L249
  note: mcError_t mcStreamAddCallback(mcStream_t stream, mcStreamCallback_t callback, void* userData, unsigned int flags) 中 callback 类型为 void (*)(mcStream_t stream, mcError_t status, void* userData)，flags 保留必须为 0；回调在流中当前已入队工作全部完成后于主机执行、每次调用恰好执行一次并阻塞该流后续工作直到结束；回调可收到 mcSuccess 或错误码，设备错误后后续回调会收到相应 mcError_t；回调内不得调用任何 MC API（可能返回 mcErrorNotPermitted，但不保证），不得做依赖未完成设备工作或其他回调的同步，独立流回调顺序未定义且可能被串行化；返回 mcSuccess/mcErrorInvalidValue/mcErrorInvalidResourceHandle/mcErrorNotSupported。
- id: host-function-contrast
  kind: declaration
  section: mcLaunchHostFunc 与流回调的区别
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: mc_runtime_api.h#L1700-L1736; mc_runtime_types.h#L2103-L2107; runtime_smoke.cpp#L36-L40,L251-L260
  note: mcError_t mcLaunchHostFunc(mcStream_t stream, mcHostFn_t fn, void* userData) 的 fn 类型为 void (*)(void* userData)（无 mcError_t status 参数）；在已入队工作后执行并阻塞之后加入的工作，同样不得调用 MACA runtime API；头文件第 1733-1734 行明确对比：与 mcStreamAddCallback 不同，运行时上下文出错时该函数不会被调用；返回 mcSuccess/mcErrorInvalidResourceHandle/mcErrorInvalidValue/mcErrorNotSupported。
- id: error-state-and-async-propagation
  kind: declaration
  section: 异步错误与错误状态接口
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: mc_runtime_api.h#L2286-L2336; mc_runtime_api.h#L559-L570; mc_runtime_api.h#L5628-L5641; raw-output.txt#L38-L39
  note: mcGetLastError() 返回同一主机线程最近一次 runtime 调用返回的错误并把保存的错误重置为 mcSuccess；mcPeekAtLastError() 返回最近错误但不重置；mcGetErrorName/mcGetErrorString 把 mcError_t 转为名称/说明；mcDeviceSynchronize 在前序任务失败时返回错误；多处 API 文档注明可能返回此前异步启动的错误码（如 mcFreeAsync 第 5641 行）；C500 smoke 中 mcSetDevice(-1) 返回 101 mcErrorInvalidDevice，随后 peek 两次均为 101、get 依次为 101 与 0，验证了重置/不重置语义，但未注入异步设备错误。
- id: callback-smoke-observed
  kind: experiment
  section: C500 smoke 观测与未验证项
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: raw-output.txt#L43-L43
  note: 单张空闲 C500 GPU 0、MACA 3.10.1.11：mcStreamAddCallback rc=0，mcStreamSynchronize 返回时 callback_done_at_sync_return=true、callback_wait_ms=0、callback_calls=1、callback_status=0 mcSuccess；mcLaunchHostFunc rc=0，同步返回时 hostfunc_done_at_sync_return=true、hostfunc_calls=1；只测成功路径，未测试错误码传入回调、设备错误后回调、回调内调用 MC API 或独立流顺序。
---
# MACA Runtime 流回调、异步错误与错误状态边界

本卡回答“流回调、主机函数与异步错误状态有什么区别”的可证明范围。结论先行：

1. **流回调** `mcStreamAddCallback`：把主机函数排在流中已有工作之后，回调签名带 `mcError_t status`；文档说明设备错误后后续回调会收到相应错误码；回调内禁止调用 MC API。
2. **主机函数** `mcLaunchHostFunc`：同样排在流中，但签名无 status，且文档明确“运行时上下文出错时与 `mcStreamAddCallback` 不同，该函数不会被调用”。
3. **异步错误状态**：由 API 返回码、`mcGetLastError`（读取即清零）、`mcPeekAtLastError`（不清零）与同步调用返回错误体现；多处 API 文档注明“可能返回此前异步启动的错误码”。

## mcStreamAddCallback 契约

```c
typedef void (*mcStreamCallback_t)(mcStream_t stream, mcError_t status, void *userData);  // mc_runtime_types.h:1590
mcError_t mcStreamAddCallback(mcStream_t stream, mcStreamCallback_t callback, void *userData,
                              unsigned int flags);                                         // mc_runtime_api.h:1180-1181
```

头文件文档（`mc_runtime_api.h:1140-1181`）给出的完整约束：

- **执行时机与次数**：回调在流中当前已入队的所有工作完成后于主机执行；每次 `mcStreamAddCallback` 调用恰好执行一次；回调执行期间会阻塞该流上后续提交的工作直到回调结束。
- **错误语义**：回调可能收到 `mcSuccess` 或错误码；**设备错误发生后，后续执行的回调都会收到相应的 `mcError_t`**（`mc_runtime_api.h:1153-1154`）。这正是它可用于观察流内错误的依据；但该路径本次未在 C500 上注入验证。
- **回调内限制**：回调不得调用任何 MC API，尝试调用**可能**返回 `mcErrorNotPermitted`（不保证）；回调不得执行依赖未完成设备工作或其他非前置回调的同步；独立流中无强制顺序的回调执行顺序未定义，且可能被串行化（`mc_runtime_api.h:1156-1160`）。
- **统一内存相关保证**（`mc_runtime_api.h:1162-1175`）：回调期间回调流被视为 idle；回调开始等价于同步同流紧前记录的事件（因此同步了此前 join 的流）；向其他流加入设备工作不会让流在回调前变为活跃；回调完成并不自动激活流（连续回调之间流保持 idle，可用于流的结束信号）。
- **参数与返回**：`flags` 保留给未来使用，必须为 0；返回 `mcSuccess`、`mcErrorInvalidValue`、`mcErrorInvalidResourceHandle`、`mcErrorNotSupported`（`mc_runtime_api.h:1146-1147`）。

## mcLaunchHostFunc 与流回调的区别

```c
typedef void (MC_CB *mcHostFn_t)(void *userData);                                   // mc_runtime_types.h:2107
mcError_t mcLaunchHostFunc(mcStream_t stream, mcHostFn_t fn, void *userData);       // mc_runtime_api.h:1736
```

- 文档（`mc_runtime_api.h:1700-1736`）：在流中入队主机函数，在当前已入队工作之后调用，并阻塞之后加入的工作；函数内不得调用 MACA runtime API（可能返回 `mcErrorNotPermitted`，但不保证），也不得做依赖未完成 MACA 工作的同步；独立流中无强制顺序时未定义且可能串行化。
- **与回调的关键差异**：头文件第 1733-1734 行明确写道“in constrast to mcStreamAddCallback, the function will not be called in the event of an error in the mcruntine context.”——`mcLaunchHostFunc` 在运行时上下文出错时不会调用；同时 `mcHostFn_t` 没有 `mcError_t status` 参数，无法接收错误码。需要错误状态感知时，设计上应使用 `mcStreamAddCallback` 或显式查询错误，而不是 `mcLaunchHostFunc`。
- 两者都不应在回调内调用 MACA API（多处 API 注释重复该限制，例如 `mc_runtime_api.h:2676-2677`、`5643-5644`，并指出 `mcErrorNotPermitted` 只是可能的诊断、不保证返回）。

## 异步错误与错误状态接口

```c
mcError_t mcGetLastError(void);       // mc_runtime_api.h:2296
mcError_t mcPeekAtLastError(void);    // mc_runtime_api.h:2308
const char *mcGetErrorName(mcError_t mc_error);    // :2322
const char *mcGetErrorString(mcError_t mc_error);  // :2336
```

- `mcGetLastError()` 返回同一主机线程最近一次 runtime 调用返回的错误，并**把记录重置为 `mcSuccess`**；`mcPeekAtLastError()` 返回最近错误但**不重置**（`mc_runtime_api.h:2286-2308`）。`mcGetErrorName`/`mcGetErrorString` 对未知错误返回 `"unrecoginzed error code"`（原文拼写，`mc_runtime_api.h:2310-2336`）。
- **同步错误返回**：`mcDeviceSynchronize()` 等待当前设备所有活跃流完成，并在前序任务失败时返回错误（`mc_runtime_api.h:559-570`）；`mcStreamSynchronize(stream)` 等待流内任务（`mc_runtime_api.h:1103-1116`）。启动配置错误可在 `<<<>>>` 后立即用 `mcGetLastError()` 捕获（见 [Launch](launch.md)）。
- **文档中的异步错误提示**：部分 API 注释写明“this function may also return error codes from previous, asynchronous launches”，例如 `mcFreeAsync`（`mc_runtime_api.h:5641`）、`mcMallocPitch`（`2675`）、`mcMemGetAddressRange`（`4198`）、`mcMallocAsync`（`5673`）——意味着调用这些 API 时返回的错误码可能来自更早的异步启动，而不仅是本次调用本身。本次 smoke 未注入异步设备错误，因此“异步错误如何分配到具体 API 的返回值或 `mcGetLastError`”在此 SDK 上未实测。
- **C500 smoke 验证的错误状态**：`mcSetDevice(-1)` 返回 `101 mcErrorInvalidDevice`（`invalid device ordinal`，stderr 打印 `mcDevice.cpp:1756` 诊断）；`mcPeekAtLastError()` 两次均为 `101`；`mcGetLastError()` 第一次 `101`、第二次 `0`（`raw-output.txt:38-39`）。这验证了同步错误的读取/重置语义，不代表异步错误路径已覆盖。

## C500 smoke 观测与未验证项

- 2026-12-21，`obs-c500-runtime-maca-20261221`（单张空闲 C500 GPU 0，MACA 3.10.1.11，`mxcc 1.0.0 (a4e493749b)`）：
  - `mcStreamAddCallback(s1, stream_cb, &cb_state, 0)` 返回 `0`；`mcStreamSynchronize(s1)` 返回 `0`，且返回时回调已完成（`callback_done_at_sync_return=true`、`callback_wait_ms=0`）；`callback_calls=1`、`callback_status=0 mcSuccess`；
  - `mcLaunchHostFunc(s1, host_fn, &hf_state)` 返回 `0`；同步返回时 `hostfunc_done_at_sync_return=true`、`hostfunc_wait_ms=0`、`hostfunc_calls=1`（`raw-output.txt:43`）。
  - 回调函数只写 `std::atomic` 与普通整数字段，未调用任何 MACA API（`runtime_smoke.cpp:20-41`）。
- **未验证/反例**：
  - 未注入设备错误，因此“回调 `status` 收到非 `mcSuccess`”“设备错误后后续回调收到错误码”“`mcLaunchHostFunc` 错误时不调用”仅有头文件文档依据，未在本次 C500 实测中运行验证。
  - 未测试回调内调用 MACA API 的行为（文档称可能返回 `mcErrorNotPermitted` 但不保证，应视为禁止）；未测试独立流回调顺序、回调阻塞后续流工作、回调与 `mcStreamDestroy` 交互。
  - 仅绑定 C500 + 3.10.1.11 安装头文件与单次成功路径。

## 相关卡

- 入口：[Runtime API 调用顺序](../guides/runtime-api-overview.md) · 样例：[C500 端到端 smoke](../examples/device-stream-copy-event-smoke.md)
- API：[设备管理](device-management.md) · [内存管理](memory-management.md) · [Stream](stream.md) · [Event](event.md) · [内核启动](launch.md)
- 迁移：[CUDA→MACA 符号对照](../../../kernel/shared/interoperability/cuda-to-maca.md)（固定 Mooncake 消费者没有 `cudaStreamAddCallback`/`cudaLaunchHostFunc` 别名）
