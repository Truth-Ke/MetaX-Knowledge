---
type: API
title: MACA Runtime 设备管理：Device Attribute 单属性查询与设备属性结构
description: mcGetDeviceCount / mcGetDevice / mcSetDevice（线程局部默认设备）、Device Attribute 单属性查询 mcDeviceGetAttribute（单属性值与枚举返回码）与设备属性结构 mcGetDeviceProperties / mcDeviceProp_t（整组字段）的区别；含签名、固定样本、C500 实测（major/minor=10.0 与 torch 8.0 差异）与非法设备反例。
tags:
- task.lookup
- task.implementation
- topic.runtime
- topic.hardware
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
  locator: header-signatures.txt#L14-L26
- key: obs
  role: evidence
  observation: obs-c500-runtime-maca-20261221
  resource: sources/observations/obs-c500-runtime-maca-20261221.yaml
  locator: raw-output.txt#L12-L13,L37-L39
- key: obs-torch-props
  role: evidence
  observation: obs-c500-mctlass-dense-gemm-20261221
  resource: sources/observations/obs-c500-mctlass-dense-gemm-20261221.yaml
  locator: sources/evidence/c500-mctlass-dense-gemm-20261221/raw-output.txt#L49-L49 (DEVICE_ENV)
- key: sample-helper-maca
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/Common/helper_maca.h#L271-L311
  locator: Common/helper_maca.h#L271-L311
- key: sample-use-graph
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp#L68-L69
  locator: 0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp#L68-L69
- key: sample-stream-capture
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L68-L69
  locator: 0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L68-L69
- key: sample-soma
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/soma/soma.cpp#L31-L45
  locator: 0_Introduction/soma/soma.cpp#L31-L45
- key: sample-soma-attr
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/soma/soma.cpp#L90-L101
  locator: 0_Introduction/soma/soma.cpp#L90-L101
- key: sample-multigpu
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/simpleMultiGpusProcess/simpleMultiGpusProcess.cpp#L87-L101
  locator: 0_Introduction/simpleMultiGpusProcess/simpleMultiGpusProcess.cpp#L87-L101
aliases:
- device-management
- mcGetDeviceCount
- mcGetDeviceProperties
- mcDeviceGetAttribute
- mcSetDevice
- mcGetDevice
- mcDeviceProp_t
- device-query
- 设备查询
claims:
- id: device-count-and-selection
  kind: declaration
  section: 设备枚举、当前设备与选择
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-helper-maca
  - sample-multigpu
  locator: mc_runtime_api.h#L572-L651; Common/helper_maca.h#L271-L311; 0_Introduction/simpleMultiGpusProcess/simpleMultiGpusProcess.cpp#L87-L101
  note: mcGetDeviceCount(int* count) 写入可计算设备数；mcGetDevice(int* deviceId) 返回调用线程的线程局部默认设备；mcSetDevice(int deviceId) 有效范围 0..count-1，返回 mcSuccess/mcErrorInvalidDevice/mcErrorDeviceAlreadyInUse，且不与其他设备同步；helper_maca 的 gpuDeviceInit 依次做 count、ComputeMode、mcSetDevice，simpleMultiGpusProcess 用 mcGetDeviceCount 校验并 mcSetDevice(i/streams_per_device)。
- id: device-properties-struct
  kind: declaration
  section: 设备属性结构 mcDeviceProp_t
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-use-graph
  - sample-stream-capture
  - sample-soma
  locator: mc_runtime_api.h#L607-L618; mc_runtime_types.h#L1083-L1215; 0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp#L68-L69; 0_Introduction/soma/soma.cpp#L31-L45
  note: mcGetDeviceProperties(mcDeviceProp_t* prop, int deviceId) 返回 mcSuccess 或 mcErrorInvalidDevice；结构含 name[256]、totalGlobalMem、sharedMemPerBlock、regsPerBlock、warpSize、waveSize、maxThreadsPerBlock、maxThreadsDim[3]/maxGridSize[3]、clockRate、major/minor（文档注明为近似值）、multiProcessorCount、computeMode、memoryClockRate、memoryBusWidth、l2CacheSize、maxThreadsPerMultiProcessor、sharedMemPerMultiprocessor、regsPerMultiprocessor、sharedMemPerBlockOptin、arch 特性位与 mxArchName[64] 等；warpSize 注释提示将被 waveSize 取代。
- id: device-attribute-query
  kind: declaration
  section: 单属性查询 mcDeviceGetAttribute
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-helper-maca
  - sample-soma-attr
  locator: mc_runtime_api.h#L138-L148; mc_runtime_api.h#L335-L337; mc_runtime_types.h#L688-L692; mc_runtime_types.h#L844; mc_runtime_types.h#L1400-L1405; Common/helper_maca.h#L299-L308; 0_Introduction/soma/soma.cpp#L90-L101
  note: mcDeviceGetAttribute(int* value, enum mcDeviceAttribute_t attr, int deviceId) 返回属性整数；helper_maca 用 mcDeviceAttributeComputeMode 检查 mcComputeModeProhibited（枚举 2），soma 用 mcDeviceAttributeMemoryPoolsSupported 决定是否走流序内存池；枚举另含 mcDeviceAttributeMultiProcessorCount、mcDeviceAttributeWaveSize 等；返回 mcSuccess/mcErrorInvalidDevice/mcErrorInvalidValue。
- id: device-observed-c500
  kind: experiment
  section: C500 实机属性、可见性与差异
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - obs-torch-props
  locator: raw-output.txt#L12-L13,L37-L39; sources/evidence/c500-mctlass-dense-gemm-20261221/raw-output.txt#L49-L49 (DEVICE_ENV)
  note: 2026-12-21 单张空闲 C500 GPU 0 且 CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0：mcGetDeviceCount=1（mx-smi 显示 Attached GPUs 为 8，证据只标识 GPU 0 为 MetaX C500），当前设备 0；mcGetDeviceProperties(0) 报告 MetaX C500、major=10/minor=0、multiProcessorCount=104、warpSize=waveSize=64、maxThreadsPerBlock=1024、maxThreadsPerMultiProcessor=2048、sharedMemPerBlock=sharedMemPerMultiprocessor=sharedMemPerBlockOptin=65536、regsPerMultiprocessor=131072、l2CacheSize=8388608、totalGlobalMem=68283269120、computeMode 属性=0；同一容器此前 torch 属性报告 capability 8.0，与 mcDeviceProp_t 的 10.0 直接冲突，应以各自 API 文档语义分别记录。
- id: device-invalid-device-and-boundary
  kind: experiment
  section: 失败路径与边界
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: mc_runtime_types.h#L178-L185; mc_runtime_types.h#L256-L280; mc_runtime_api.h#L627-L651; raw-output.txt#L38-L39
  note: mcSetDevice(-1) 返回 101 mcErrorInvalidDevice（invalid device ordinal），并触发 runtime stderr 诊断日志；随后 mcPeekAtLastError 两次均为 101，mcGetLastError 依次为 101、0。文档要求 mcSetDevice 传入 0..count-1 且默认设备按线程保存，线程池可能继承上一线程默认设备；本次只验证单卡可见与一个非法设备号，未测试多卡切换、peer access 或 ComputeModeProhibited 设备。
---
# MACA Runtime 设备管理与属性查询

设备管理是任何 Runtime 调用的前置步骤：先用 `mcGetDeviceCount` 确认可见设备数，再用 `mcGetDeviceProperties` 或 `mcDeviceGetAttribute` 查询属性，最后用 `mcSetDevice` 固定当前线程的默认设备。本卡签名与行段来自 C500 容器安装的 MACA 3.10.1.11 头文件（`/opt/maca/include/mcr/`），实机值来自 `obs-c500-runtime-maca-20261221`。

**直接结论**：`mcGetDeviceCount` 返回的是**当前进程可见**设备数（受 `CUDA_VISIBLE_DEVICES`/`MACA_VISIBLE_DEVICES` 影响），不等于物理卡数；先检查数量与 ComputeMode，再调用 `mcSetDevice`。`mcDeviceProp_t.major/minor` 在 MACA 上是近似值，本机返回的 `10.0` 不要当作硬件 compute capability；设备号越界会返回 `mcErrorInvalidDevice` 并置位错误状态。

## 设备枚举、当前设备与选择

```c
mcError_t mcGetDeviceCount(int *count);          // mc_runtime_api.h:596
mcError_t mcGetDevice(int *deviceId);            // mc_runtime_api.h:585
mcError_t mcSetDevice(int deviceId);             // mc_runtime_api.h:651
```

- `mcGetDeviceCount` 写入可运行计算命令的设备数量（文档只列 `mcSuccess`，`mc_runtime_api.h:587-596`）。可见性受进程环境影响：本次以 `CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0` 运行 smoke 时返回 `1`，而 `mx-smi` 显示 `Attached GPUs: 8`（证据只标识 GPU 0 为 MetaX C500，其余卡型号未记录；`raw-output.txt:12-13,37`）。需要按物理卡枚举时不能假设二者相等。
- `mcGetDevice` 返回调用线程的**线程局部**默认设备（`mc_runtime_api.h:572-585`）。Runtime 的内存分配、流/事件创建与内核启动默认使用该设备；线程池实现可能继承上一线程的默认设备。
- `mcSetDevice` 接收有效范围 `0..mcGetDeviceCount()-1`，返回 `mcSuccess`、`mcErrorInvalidDevice` 或 `mcErrorDeviceAlreadyInUse`；它不与其他设备做同步，开销很小，适合在每次线程工作时显式设置（`mc_runtime_api.h:620-651`）。
- 固定样本 `gpuDeviceInit` 的完整检查顺序：`mcGetDeviceCount`（为 0 则报错退出）→ 检查 `devID` 范围 → `mcDeviceGetAttribute(&computeMode, mcDeviceAttributeComputeMode, devID)` 并在 `computeMode == mcComputeModeProhibited` 时拒绝 → `mcSetDevice(devID)`（`Common/helper_maca.h:272-311`）。多卡样本按 `i / streams_per_device` 切换设备（`simpleMultiGpusProcess.cpp:88,101`）。

最小用法：

```cpp
int count = 0;
mcError_t err = mcGetDeviceCount(&count);              // 检查 err == mcSuccess 与 count > 0
int current = -1;
err = mcGetDevice(&current);
int mode = -1;
err = mcDeviceGetAttribute(&mode, mcDeviceAttributeComputeMode, 0);
if (mode == mcComputeModeProhibited) { /* 拒绝使用该设备 */ }
err = mcSetDevice(0);
```

## 设备属性结构 mcDeviceProp_t

```c
mcError_t mcGetDeviceProperties(mcDeviceProp_t *prop, int deviceId);  // mc_runtime_api.h:618
```

`mcGetDeviceProperties` 返回 `mcSuccess` 或 `mcErrorInvalidDevice`（`mc_runtime_api.h:607-618`）。`mcDeviceProp_t` 定义在 `mc_runtime_types.h:1083-1215`，常查字段（行号为 3.10.1.11 头文件）：

| 字段 | 含义/单位 | 头文件注释要点 |
|---|---|---|
| `char name[256]` | 设备名 | ASCII 字符串 |
| `size_t totalGlobalMem` | 全局显存（字节） | `1083-1090` |
| `size_t sharedMemPerBlock` | 每 block 共享内存（字节） | `1091` |
| `int regsPerBlock` | 每 block 32-bit 寄存器 | `1092` |
| `int warpSize` / `int waveSize` | 线程组大小 | `warpSize` 注释称即将弃用，改用 `waveSize`（`1093-1094`） |
| `int maxThreadsPerBlock`、`maxThreadsDim[3]`、`maxGridSize[3]` | 线程/维度上限 | `1096-1098` |
| `int clockRate` | 多处理器最高频率（kHz） | `1099` |
| `int major` / `int minor` | 计算能力近似值 | 注释明确“MACA 上是近似值，特性可能不同”（`1101-1106`） |
| `int multiProcessorCount` | AP/multiprocessor 数量 | `1112` |
| `int computeMode` | 计算模式（`mcComputeMode`） | `1116` |
| `int memoryClockRate` / `int memoryBusWidth` | 显存峰值频率（kHz）/位宽（bits） | `1148-1149` |
| `int l2CacheSize` | L2 大小（字节） | `1150` |
| `int maxThreadsPerMultiProcessor` | 每 AP 常驻线程上限 | `1153` |
| `size_t sharedMemPerMultiprocessor`、`int regsPerMultiprocessor` | 每 AP 共享内存/寄存器 | `1157-1158` |
| `size_t sharedMemPerBlockOptin` | 每 block 可 opt-in 的共享内存上限 | 需 `mcFuncSetAttribute` 启用（`1178-1179`） |
| `mcDeviceArch_t arch` | 架构特性位 | MC 新增字段（`1194`） |
| `char mxArchName[64]` | MetaX 架构名 | `1210` |

样本中常见两处用法：`vectorAddGraphFromScratch.cpp:68-69` 与 `vectorAddGraphOnExistingCode.cpp:68-69` 只声明 `mcDeviceProp_t devProp; mcGetDeviceProperties(&devProp, 0);`（未检查返回值）；`soma.cpp:34-44` 用 `mcGetDevice` + `mcGetDeviceProperties` 取 `multiProcessorCount` 计算 grid。生产代码应检查返回码并初始化结构，不要依赖未写字段。

## 单属性查询 mcDeviceGetAttribute

```c
mcError_t mcDeviceGetAttribute(int *value, enum mcDeviceAttribute_t attr, int deviceId);  // mc_runtime_api.h:337
```

- 文档说明返回 `mcSuccess`、`mcErrorInvalidDevice`、`mcErrorInvalidValue`（`mc_runtime_api.h:138-148`）；属性枚举 `enum mcDeviceAttribute_t` 在 `mc_runtime_types.h:667-850+`，例如：
  - `mcDeviceAttributeMultiProcessorCount`（`mc_runtime_types.h:688`）
  - `mcDeviceAttributeComputeMode`（`692`）配合 `enum mcComputeMode { mcComputeModeDefault=0, mcComputeModeExclusive=1, mcComputeModeProhibited=2, mcComputeModeExclusiveProcess=3 }`（`mc_runtime_types.h:1400-1405`）
  - `mcDeviceAttributeMaxSharedMemoryPerBlockOptin`（`787`）
  - `mcDeviceAttributeWaveSize`（`844`，与 `warpSize` 弃用提示对应）
- 固定样本用法：`helper_maca.h:299-308` 用 ComputeMode 拒绝 `mcComputeModeProhibited`；`soma.cpp:92-99` 先用 `mcDeviceAttributeMemoryPoolsSupported` 判断设备是否支持流序内存池（`mcMallocAsync`/`mcMemPool*`），不支持则提前退出。
- 注意 `mcDeviceGetAttribute` 的文档注释（`mc_runtime_api.h:138-337`）列出的属性名多写作 `mcDevAttr*`，而 `mc_runtime_types.h` 中的实际枚举名多为 `mcDeviceAttribute*`（另有少数 `mcDevAttrMaxBlocksPerMultiprocessor`、`mcDeviceAttrMaxTexture1DMipmappedWidth` 拼写）；编译时以 `mc_runtime_types.h` 枚举名为准，不要照抄注释。

## C500 实机属性、可见性与差异

`obs-c500-runtime-maca-20261221`（单张空闲 C500 GPU 0，MACA 3.10.1.11，`mxcc 1.0.0 (a4e493749b)`，`CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0`）：

| API/字段 | 实测值 |
|---|---|
| `mcGetDeviceCount` | `1`（`mx-smi` 同时报告 Attached GPUs: 8） |
| `mcGetDevice`（前/后） | `0` / `0` |
| `mcGetDeviceProperties(0).name` | `MetaX C500` |
| `major` / `minor` | `10` / `0` |
| `multiProcessorCount` / 属性 `mcDeviceAttributeMultiProcessorCount` | `104` / `104` |
| `warpSize` / `waveSize` | `64` / `64` |
| `maxThreadsPerBlock` / `maxThreadsPerMultiProcessor` | `1024` / `2048` |
| `sharedMemPerBlock` / `sharedMemPerMultiprocessor` / `sharedMemPerBlockOptin` | `65536` / `65536` / `65536` B |
| `regsPerMultiprocessor` | `131072` |
| `l2CacheSize` | `8388608` B（8 MiB） |
| `totalGlobalMem` | `68283269120` B |
| `mcDeviceAttributeComputeMode` | `0`（Default） |

**两种“能力号”冲突**：同容器此前的 torch 设备属性观测（`obs-c500-mctlass-dense-gemm-20261221`，`DEVICE_ENV`）报告 `capability=[8,0]`，而本次 `mcGetDeviceProperties` 返回 `major=10/minor=0`。`mc_runtime_types.h:1101-1106` 注释本身声明 major/minor 在 MC 上是近似值、特性可能不同；本卡只记录两个 API 的实际返回，不把任一值当作硬件规格。

## 失败路径与边界

- **非法设备号**：本次调用 `mcSetDevice(-1)` 返回 `101 mcErrorInvalidDevice`（`invalid device ordinal`），runtime 向 stderr 打印 `mcDevice.cpp:1756: device id -1 or it's subdevice id 2147483647 not exist`（`raw-output.txt:38-39`）。紧接着 `mcPeekAtLastError()` 连续两次返回 `101`（不重置），`mcGetLastError()` 返回 `101` 后第二次为 `0`（读取即清零），与 `mc_runtime_api.h:2286-2308` 的说明一致（错误检查详见 [流回调与错误通知](stream-callback.md)）。
- **ComputeMode 拒绝分支**：`helper_maca.h:300-305` 在 `mcComputeModeProhibited` 时返回错误；本次设备为 Default(0)，未触发该分支。
- **未验证**：多卡/多进程、MIG 类切分、`mcDeviceAttribute*` 的全量枚举返回码、`mcGetDeviceProperties` 对越界 deviceId 的错误码、C550/C600U 或旧版 SDK。不要把 C500 的 104 AP / 64 KiB 共享内存数值套用到其他型号。
- **边界**：头文件签名、行段与哈希来自本地安装的专有 SDK 材料；卡片只保留签名、行段与最小引用。

## 相关卡

- 入口：[Runtime API 调用顺序](../guides/runtime-api-overview.md) · 样例：[C500 端到端 smoke](../examples/device-stream-copy-event-smoke.md)
- 后续：[内存管理](memory-management.md) · [Stream](stream.md) · [Event](event.md) · [内核启动](launch.md) · [流回调与错误通知](stream-callback.md)
- 迁移：[CUDA→MACA 符号对照](../../../kernel/shared/interoperability/cuda-to-maca.md)（`cudaDeviceGetAttribute→mcDeviceGetAttribute`、`cudaDevAttrMultiProcessorCount→mcDeviceAttributeMultiProcessorCount` 等）
