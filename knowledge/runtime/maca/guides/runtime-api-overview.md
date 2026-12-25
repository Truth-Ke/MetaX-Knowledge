---
type: Guide
title: MACA Runtime API 调用顺序与边界（C500，MACA 3.10.1.11）
description: 从设备查询与设置默认设备、内存分配/拷贝、流与事件依赖、内核启动到错误检查与释放的调用顺序；汇总安装头文件 3.10.1.11 的签名行段与哈希、固定 maca-samples 调用形态、C500 最小 smoke 观测及失败/反例。
tags:
- task.lookup
- task.implementation
- task.validation
- topic.runtime
- topic.architecture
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
  locator: header-signatures.txt#L1-L712
- key: obs
  role: evidence
  observation: obs-c500-runtime-maca-20261221
  resource: sources/observations/obs-c500-runtime-maca-20261221.yaml
  locator: raw-output.txt#L11-L14,L37-L46,L48-L50
- key: sample-helper-maca
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/Common/helper_maca.h#L271-L311
  locator: Common/helper_maca.h#L271-L311
- key: sample-vectoradd
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd/vectorAdd.cpp#L89-L208
  locator: 0_Introduction/vectorAdd/vectorAdd.cpp#L89-L208
- key: sample-asyncmemcpy
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L43-L77
  locator: 0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L43-L77
- key: sample-streamcapture
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L89-L160
  locator: 0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L89-L160
- key: sample-mcrtc
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp#L39-L147
  locator: 0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp#L39-L147
- key: sample-pinned
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/pinnedMemory/pinnedMemory.cpp#L31-L73
  locator: 0_Introduction/pinnedMemory/pinnedMemory.cpp#L31-L73
- key: sample-shared-memory
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/sharedMemory/sharedMemory.cpp#L160-L163
  locator: 0_Introduction/sharedMemory/sharedMemory.cpp#L160-L163
aliases:
- runtime-api
- maca-runtime
- mc_runtime
- runtime/maca/overview
- runtime-call-order
- device-stream-event-launch
claims:
- id: runtime-layering-and-headers
  kind: declaration
  section: 头文件、版本与能力边界
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-vectoradd
  - sample-mcrtc
  locator: mc_runtime.h#L14-L35; mc_runtime_api.h#L587-L651; 0_Introduction/vectorAdd/vectorAdd.cpp#L37-L39; 0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp#L33-L34
  note: 样本用 <mc_runtime.h>，vectorAdd_mcrtc 另用 mcrtc_helper.h（含 <mc_runtime.h>/<mcrtc.h>）；本容器 3.10.1.11 通过 /opt/maca/include/mcr 提供 mc_runtime.h（包含 mc_common.h、mc_runtime_api.h）与 mc_runtime_types.h；public API 为 mcError_t 返回码加 mcStream_t/mcEvent_t/mcModule_t 等句柄。
- id: runtime-call-order
  kind: doc
  section: 推荐调用顺序
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-helper-maca
  - sample-vectoradd
  - sample-asyncmemcpy
  - sample-streamcapture
  - sample-mcrtc
  locator: Common/helper_maca.h#L271-L311; 0_Introduction/vectorAdd/vectorAdd.cpp#L89-L199; 0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L49-L75; 0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L85-L160; 0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp#L41-L137
  note: 典型顺序为设备枚举/检查 ComputeMode/选择设备→（按需）创建流与事件→设备/主机内存分配→同步或异步拷贝→内核启动并对 launch 调 mcGetLastError→流/设备同步→拷贝回并校验→释放事件/流/内存；5 个固定样本分别展示同步 vectorAdd、asyncMemcpy 流同步、跨流事件 fork/join、mcModuleLaunchKernel 与模块句柄路径。
- id: runtime-error-and-sync-pattern
  kind: doc
  section: 错误检查与同步位置
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-vectoradd
  - sample-shared-memory
  locator: mc_runtime_api.h#L2286-L2336; mc_runtime_api.h#L559-L570; mc_runtime_api.h#L1103-L1116; raw-output.txt#L38-L39
  note: 每个 API 直接返回 mcError_t 并可配 mcGetErrorString；启动后用 mcGetLastError 检查 launch 配置错误；mcGetLastError 读取后把记录清零，mcPeekAtLastError 不清零；设备/流同步返回前序任务错误；实机验证 mcSetDevice(-1) 后 peek 两次均为 101，get 为 101 再到 0。
- id: runtime-smoke-summary
  kind: experiment
  section: C500 最小 smoke 结论
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: raw-output.txt#L37-L46
  note: '单张空闲 C500 GPU 0、MACA 3.10.1.11、mxcc 1.0.0 (a4e493749b)：1024-float 设备查询/拷贝/跨流事件/两次启动路径/回调 smoke 编译 0 warning、运行退出 0、failed_checks: 0；mcGetDeviceCount=1（隔离环境变量下）而 mx-smi 显示 8 张物理卡（仅 GPU 0 标识为 MetaX C500）；major=10 minor=0；mcEventQuery 对未记录事件与未同步事件均返回 mcSuccess。'
- id: runtime-boundaries-and-counterexamples
  kind: doc
  section: 适用范围、反例与未验证项
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-pinned
  locator: mc_runtime_api.h#L1538-L1541; mc_runtime_api.h#L2057-L2060; mc_runtime_api.h#L2879-L2889
  note: 固定样本不是 SDK 行为证明；mcModuleLaunchKernel 的 kernelParams/extra 存在头文件告警与样本用法冲突；非 pinned 主机内存的 mcMemcpyAsync 文档称同步执行；mcEventQuery 文档措辞与常规预期相反且本次未观测到 NotReady；未验证 C550/C600U、多卡/IPC、错误注入或异步设备错误。
---
# MACA Runtime API 调用顺序与边界（C500，MACA 3.10.1.11）

MACA Runtime 以 `mcError_t` 返回码、`mc_runtime.h` 入口和 CUDA 风格句柄（`mcStream_t`、`mcEvent_t`、`mcModule_t`、`mcFunction_t`）组织；类型名与符号名不是 CUDA 的直接别名，迁移前先查本目录 API 卡与 [CUDA→MACA 迁移](../../../kernel/shared/interoperability/cuda-to-maca.md) 的符号对照。

**直接结论**：典型顺序是设备枚举/检查 ComputeMode/选择设备 → 分配内存 → 创建流与事件并用 `mcEventRecord`/`mcStreamWaitEvent` 排序 → 启动内核并立即检查 `mcGetLastError` → 流/设备同步 → 回读校验 → 释放；异步拷贝条件、错误状态重置和查询返回值都有容易误用的边界，先读下文“错误检查与同步位置”和“适用范围、反例与未验证项”，再按需跳到对应 API 卡。

## 头文件、版本与能力边界

- 固定官方样本使用 `#include <mc_runtime.h>`（`0_Introduction/vectorAdd/vectorAdd.cpp:37-39`；`vectorAdd_mcrtc/vectorAdd_mcrtc.cpp:33-34` 另含 `mcrtc_helper.h`）。
- 本页绑定的是本容器安装的 `MACA 3.10.1.11`（`/opt/maca-3.10.1/Version.txt`，`mxcc 1.0.0 (a4e493749b)`）：`/opt/maca/include/mcr/mc_runtime.h`（include `mc_common.h`、`mc_runtime_api.h`）与 `mcr/mc_runtime_types.h`、`mcr/maca.h`。关键头文件 SHA256 记录在证据 `header-signatures.txt`：`mc_runtime_api.h` 为 `96c7d8c7…8dc973`（8151 行），`mc_runtime_types.h` 为 `fe20ece0…f873c2b`（3356 行），`libmcruntime.so` 为 `8db7eaaf…4f8e9a`。
- 头文件声明分两类：`mc_runtime_api.h`（运行时 API 声明与文档注释）与 `mc_runtime_types.h`（`mcDeviceProp_t`、枚举、标志宏、回调类型）。`mcr/maca.h` 只提供驱动层基础 typedef（`MCdeviceptr`/`MCcontext`/`MCmodule`/`MCstream`/`MCevent` 等，`maca.h:5-19`），不是 Runtime 声明来源。
- 适用范围：本页与所列 API 卡只在 C500 + 3.10.1.11 安装头文件与实机 smoke 范围内成立；C550/C600U、其他 SDK 版本与多卡/IPC 未验证。

## 推荐调用顺序

固定样本给出的最小顺序与源码定位（只证明调用形态，不证明所有分支行为）：

| 阶段 | API 形态 | 固定样本定位 |
|---|---|---|
| 1. 设备枚举与选择 | `mcGetDeviceCount(&n)` → `mcDeviceGetAttribute(&mode, mcDeviceAttributeComputeMode, id)` 检查 `mcComputeModeProhibited` → `mcSetDevice(id)` | `Common/helper_maca.h:271-311`（`gpuDeviceInit`） |
| 2. 内存 | `mcMalloc(&dptr, bytes)` / `mcMemcpy(dptr, hptr, bytes, mcMemcpyHostToDevice)` / 结束 `mcFree(dptr)` | `vectorAdd/vectorAdd.cpp:89-117,123,132,158,178-199` |
| 3. 流与异步拷贝 | `mcStreamCreate(&stream)` → `mcMemcpyAsync(..., stream)` → `mcStreamSynchronize(stream)` → `mcStreamDestroy(stream)` | `asyncMemcpy/asyncMemcpy.cpp:49-57,74-75` |
| 4. 跨流事件依赖 | `mcStreamCreate`×3 → `mcEventCreate`×3 → `mcEventRecord(forkEvent, graphStream)` → `mcStreamWaitEvent(memcpyStream1/2, forkEvent)` → `mcMemcpyAsync` → `mcEventRecord(memcpyEvent1/2, ...)` → `mcStreamWaitEvent(graphStream, memcpyEvent1/2)` | `graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp:95-126` |
| 5. 内核启动 | `kernel<<<grid, block, shared, stream>>>(...)` 后立刻 `mcGetLastError()`；或 `mcLaunchKernel((const void*)func, grid, block, args, shared, stream)` | `vectorAdd/vectorAdd.cpp:141-153`；`graph/UseGraphApi/vectorAddGraphFromScratch.cpp:107-115` |
| 6. 模块启动 | `mcrtc` 编译位码 → `mcModuleLoadData` → `mcModuleGetFunction` → `mcModuleLaunchKernel` → `mcDeviceSynchronize()` | `vectorAdd_mcrtc/vectorAdd_mcrtc.cpp:41-48,105-115`；`Common/mcrtc_helper.h:154-160` |

一个常被忽略的样本细节：`asyncMemcpy.cpp:54-57` 把两次 `mcMemcpyAsync` 放在 `stream` 上，却用**默认流**（未传 `stream` 的 `iota<<<...>>>`，第 55 行）启动内核；它依赖 `mcStreamCreate` 创建的非 non-blocking 流与 NULL 流之间的隐式同步，若改用 `mcStreamNonBlocking` 流则必须把内核放到同一流或用事件排序（见 [Stream](../apis/stream.md) 与 [Event](../apis/event.md)）。

## 错误检查与同步位置

- **同步返回**：大多数 API 直接返回 `mcError_t`；样本对 `mcMalloc`/`mcMemcpy`/`mcFree` 逐个检查 `err != mcSuccess` 并打印 `mcGetErrorString(err)`（`vectorAdd.cpp:91-117,123-139,178-200`）。
- **启动后检查**：`<<<>>>` 后调用 `mcGetLastError()`（`vectorAdd.cpp:146-153`；`sharedMemory.cpp:162-163` 在 `mcStreamSynchronize(0)` 后也检查）。
- **错误状态语义**：`mcGetLastError()` 返回当前线程最近一次 runtime 调用的错误并把记录重置为 `mcSuccess`；`mcPeekAtLastError()` 不重置（`mc_runtime_api.h:2286-2308`）。实机 smoke 调用 `mcSetDevice(-1)` 返回 `101 mcErrorInvalidDevice`（`invalid device ordinal`，同时 stderr 打印 `mcDevice.cpp:1756` 诊断），随后 `mcPeekAtLastError` 连续两次为 `101`，`mcGetLastError` 依次为 `101`、`0`（`raw-output.txt:38-39`）。
- **同步边界**：`mcDeviceSynchronize()` 等待当前设备所有活跃流完成，并在前序任务失败时返回错误（`mc_runtime_api.h:559-570`）；`mcStreamSynchronize(stream)` 等待该流全部操作（`mc_runtime_api.h:1103-1116`）。两者不等价于 enqueue：异步拷贝与内核只是在流中排队（见 [Stream](../apis/stream.md)）。
- **事件与查询**：`mcEventRecord` 记录在指定流到达队头后（`mc_runtime_api.h:1909-1922`）；`mcEventQuery` 的头文件说明写作“全部完成返回 `mcErrorNotReady`、未完成或未记录返回 `mcSuccess`”（`mc_runtime_api.h:2057-2060`），与常规预期相反。本次 C500 实测在同步前、同步后以及**从未记录**的事件上都返回 `0 mcSuccess`（`raw-output.txt:41`），因此不要只凭 `mcEventQuery` 返回值判断完成度，必要时用 `mcEventSynchronize` 或流同步（见 [Event](../apis/event.md)）。

## C500 最小 smoke 结论

2026-12-21 在单张空闲 C500（GPU 0，运行前后 `mx-smi` 显示 Available、无进程）以 `CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0` 在临时目录编译运行 `runtime_smoke.cpp`（[样例卡](../examples/device-stream-copy-event-smoke.md)）：

- 编译命令 `mxcc -x maca -std=c++17 -O2 runtime_smoke.cpp -o runtime_smoke --maca-path=/opt/maca`，退出 0、0 行编译日志/告警。
- 设备查询：`mcGetDeviceCount=1`（隔离后仅见 1 卡；`mx-smi` 报告 `Attached GPUs: 8`，仅 GPU 0 标识为 MetaX C500），`mcGetDeviceProperties(0)` 返回 `MetaX C500`、`multiProcessorCount=104`、`warpSize=waveSize=64`、`maxThreadsPerBlock=1024`、`sharedMemPerBlock=sharedMemPerMultiprocessor=sharedMemPerBlockOptin=65536`、`regsPerMultiprocessor=131072`、`l2CacheSize=8388608`、`totalGlobalMem=68283269120`，`major=10/minor=0`。
- 内存/流/事件/启动：4096 B 的 `mcMalloc`/`mcMemcpy`/`mcMemsetAsync` 与两流事件 fork/join 的 `add_kernel<<<4,256,0,s2>>>` 全部返回 0；`mcLaunchKernel` 路径同样通过，`mcGetLastError=0`、`mcDeviceSynchronize=0`、输出 `mismatch=0`；`mcFuncGetAttributes` 返回 `numRegs=8`、`maxThreadsPerBlock=512`、`maxDynamicSharedSizeBytes=65536`、`binaryVersion=ptxVersion=10`。
- 回调：`mcStreamAddCallback` 与 `mcLaunchHostFunc` 各执行 1 次、`status=0 mcSuccess`，`mcStreamSynchronize` 返回时回调已完成；清理均返回 0。完整脱敏输出见 `raw-output.txt`，结构化观测见 `obs-c500-runtime-maca-20261221`。

## 适用范围、反例与未验证项

- **样本不是行为证明**：`maca-samples@e6de14cc` 展示调用形态；例如 `vectorAdd_mcrtc.cpp:105-114` 把参数数组传给 `mcModuleLaunchKernel` 的 `kernelParams`，而安装头文件 `mc_runtime_api.h:1538-1541` 明确写“kernellParams argument is not yet implemented in mc. Please use extra instead.”两者冲突，未在本次 smoke 中实测模块启动，详见 [Launch](../apis/launch.md)。
- **异步拷贝条件**：头文件 `mc_runtime_api.h:2879-2889` 说明 `mcMemcpyAsync` 相对主机异步，但若主机/源/目标内存非 pinned 则拷贝**同步执行**，且不支持 H2D 与 D2H 拷贝重叠；固定 `pinnedMemory` 样本用 `mcMallocHost` 配 `mcDeviceSynchronize`（`pinnedMemory.cpp:37-54`）。
- **流/事件查询与 `mcSuccess`**：小负载下 `mcStreamQuery` 在同步前后都返回 `mcSuccess`，`mcEventQuery` 在未记录事件上也返回 `mcSuccess`；不能用这些单点返回值证明完成顺序。
- **未覆盖**：`mcModuleLoad`/`mcModuleLaunchKernel` 未执行；异步设备错误传播、回调收到错误码、OOM、double free、非法句柄、多卡、IPC、`mcStreamBeginCapture` 图捕获未在本次观测中执行；`mcDeviceProp_t.major/minor` 本次为 10.0，与此前 torch 观测的 8.0 不同（见 [设备管理](../apis/device-management.md)），不要据此推断硬件 compute capability。
- **版本与平台**：只绑定该容器安装头文件哈希与 C500 GPU 0 的单次运行；不外推 C550/C600U、其他 MACA 版本或其他 SKU。证据：SDK 头文件为本地安装的专有材料，仅保存签名、行段、哈希与最小引用。

## 相关卡与固定来源

- API：[设备管理](../apis/device-management.md) · [内存管理](../apis/memory-management.md) · [Stream](../apis/stream.md) · [Event](../apis/event.md) · [内核启动](../apis/launch.md) · [流回调与错误通知](../apis/stream-callback.md)
- 样例：[C500 端到端 smoke](../examples/device-stream-copy-event-smoke.md)
- 迁移：[CUDA→MACA 符号对照](../../../kernel/shared/interoperability/cuda-to-maca.md) · 相关硬件观测：[C500 设备属性与 dense GEMM](../../../metax/maca/guides/observations/c500-mctlass-dense-gemm-20261221.md)
- 固定来源：本容器 3.10.1.11 头文件审计 `sources/evidence/runtime-maca-c500-20261221/header-signatures.txt`；`MetaX-MACA/maca-samples@e6de14cc4d9248768d066a1475450ed7705fd766`；`sources/observations/obs-c500-runtime-maca-20261221.yaml`。
