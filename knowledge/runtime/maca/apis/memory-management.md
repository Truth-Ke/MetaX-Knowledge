---
type: API
title: MACA Runtime 内存分配、拷贝与填充
description: mcMalloc/mcFree、mcMallocHost/mcFreeHost、mcMemcpy/mcMemcpyAsync、mcMemset/mcMemsetAsync 与流序 mcMallocAsync/mcFreeAsync/mcMallocFromPoolAsync 的签名、参数单位、返回码、同步/异步条件、固定样本用法与 C500 smoke 边界。
tags:
- task.lookup
- task.implementation
- topic.runtime
- topic.memory
- topic.data_movement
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
  locator: header-signatures.txt#L27-L43
- key: obs
  role: evidence
  observation: obs-c500-runtime-maca-20261221
  resource: sources/observations/obs-c500-runtime-maca-20261221.yaml
  locator: raw-output.txt#L40-L41,L44-L44
- key: sample-vectoradd
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd/vectorAdd.cpp#L89-L200
  locator: 0_Introduction/vectorAdd/vectorAdd.cpp#L89-L200
- key: sample-asyncmemcpy
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L43-L77
  locator: 0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L43-L77
- key: sample-pinned
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/pinnedMemory/pinnedMemory.cpp#L31-L119
  locator: 0_Introduction/pinnedMemory/pinnedMemory.cpp#L31-L119
- key: sample-asyncmemset
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncMemset/asyncMemset.cpp#L31-L99
  locator: 0_Introduction/asyncMemset/asyncMemset.cpp#L31-L99
- key: sample-asyncexec
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncExec/asyncExec.cpp#L44-L77
  locator: 0_Introduction/asyncExec/asyncExec.cpp#L44-L77
- key: sample-soma
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/soma/soma.cpp#L88-L143
  locator: 0_Introduction/soma/soma.cpp#L88-L143
- key: sample-unified
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/unifiedMemory/unifiedMemory.cpp#L51-L146
  locator: 0_Introduction/unifiedMemory/unifiedMemory.cpp#L51-L146
aliases:
- memory-management
- mcMalloc
- mcFree
- mcMallocHost
- mcFreeHost
- mcMemcpy
- mcMemcpyAsync
- mcMemset
- mcMemsetAsync
- mcMallocAsync
- mcFreeAsync
- 内存分配
- 显存分配
claims:
- id: malloc-free-contract
  kind: declaration
  section: mcMalloc 与 mcFree
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-vectoradd
  locator: mc_runtime_api.h#L2565-L2594; 0_Introduction/vectorAdd/vectorAdd.cpp#L89-L117
  note: mcError_t mcMalloc(void** ptr, size_t bytesize) 按字节分配线性设备内存，返回 mcSuccess、mcErrorMemoryAllocation（上下文异常或内存不足）、mcErrorInvalidValue（*ptr 为空）；mcError_t mcFree(void* ptr) 只接受此前 mcMalloc/mcMallocPitch/mcMallocHost 等返回的指针，重复释放或非法指针返回 mcErrorInvalidValue，ptr==0 时无操作；3.10.1.11 头文件未为 mcMalloc/mcFree 定义引用计数语义。
- id: pinned-host-memory
  kind: declaration
  section: 主机锁页内存 mcMallocHost 与 mcFreeHost
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-pinned
  locator: mc_runtime_api.h#L2596-L2643; mc_runtime_types.h#L98-L114; 0_Introduction/pinnedMemory/pinnedMemory.cpp#L36-L67
  note: mcError_t mcMallocHost(void** ptr, size_t size, unsigned int flags=0) 分配设备可访问的锁页主机内存，返回 mcSuccess/mcErrorInvalidValue/mcErrorMemoryAllocation；flags 支持 mcMallocHostDefault 0x0、Portable 0x1、Mapped 0x2，WriteCombined/FromUserPtr/NumaUser/Coherent/NonCoherent 中多项注释标注当前不支持；过量锁页会降低系统分页能力；mcFreeHost(ptr) 与 mcMallocHost 配对。
- id: copy-memset-contract
  kind: declaration
  section: 拷贝与填充：mcMemcpy / mcMemcpyAsync / mcMemset / mcMemsetAsync
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-asyncmemcpy
  - sample-asyncmemset
  - sample-pinned
  locator: mc_runtime_api.h#L2840-L2892; mc_runtime_api.h#L3483-L3513; mc_runtime_types.h#L951-L958; 0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L43-L77; 0_Introduction/asyncMemset/asyncMemset.cpp#L31-L99; 0_Introduction/pinnedMemory/pinnedMemory.cpp#L47-L54,L94-L101
  note: mcMemcpy(dst,src,count,kind) 同步拷贝 count 字节且 src/dst 不得重叠，kind 为 mcMemcpyHostToHost(0)/HostToDevice(1)/DeviceToHost(2)/DeviceToDevice(3)/Default(4)；mcMemcpyAsync(..., stream=0) 相对主机异步，非零流可与其他流重叠，但不支持 H2D 与 D2H 拷贝重叠，且主机/源/目标非 pinned 时同步执行，建议用 mcMallocHost；mcMemset/mcMemsetAsync 以字节值 value 填充前 sizeBytes 字节，头文件文档 mc_runtime_api.h 第 3504 行列出 mcErrorMemoryFree，但 mcError_t 枚举未定义该名字，按实际枚举返回码处理；asyncMemset 样本在偏移 0..3 的非对齐指针上调用 mcMemsetAsync 后同步并逐字节校验；pinnedMemory 样本同时展示 pinned 与 pageable 主机缓冲。
- id: async-stream-ordered-allocation
  kind: declaration
  section: 流序异步分配条件
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-asyncexec
  - sample-soma
  locator: mc_runtime_api.h#L5627-L5649; mc_runtime_api.h#L5651-L5683; mc_runtime_api.h#L5685-L5712; mc_runtime_api.h#L5793-L5833; 0_Introduction/asyncExec/asyncExec.cpp#L44-L77; 0_Introduction/soma/soma.cpp#L88-L143
  note: mcMallocAsync(&devPtr,size,hStream) 立即返回指针但分配操作插入流中，完成前不得访问；同流后续工作按流序可用，跨流必须先经流同步/查询/事件保证完成；mcFreeAsync(devPtr,hStream) 把释放插入流，device 指针在流到达释放后不得再访问；mcMallocFromPoolAsync 从指定 memPool 分配，mcMemPoolCreate 的 mcMemHandleTypeNone 不支持 IPC；asyncExec 样本以 NULL 流循环 mcMallocAsync/mcMemcpyAsync/内核/mcFreeAsync 后 mcStreamSynchronize(NULL)；soma 样本先查 mcDeviceAttributeMemoryPoolsSupported，再创建 memPool 并用 mcMallocFromPoolAsync/mcFreeAsync。
- id: unified-memory
  kind: declaration
  section: 统一内存 mcMallocManaged（附）
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-unified
  locator: mc_runtime_api.h#L3912-L3940; 0_Introduction/unifiedMemory/unifiedMemory.cpp#L51-L146
  note: mcMallocManaged(&dev_ptr, size, flags) 分配由 Unified Memory 管理的 size 字节，flags 为 mcMemAttachGlobal 或 mcMemAttachHost（倾向 Global），size=0 返回 mcErrorInvalidValue，设备不支持时返回 mcErrorNotSupported（可用 mcDevAttrManagedMemory 查询）；释放仍需 mcFree；unifiedMemory 样本在主机写输入后直接以 mcMallocManaged 指针启动 kernel，随后 mcDeviceSynchronize 并 mcFree。
- id: memory-smoke-observed
  kind: experiment
  section: C500 smoke 观测与边界
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: raw-output.txt#L40-L41,L44-L44
  note: 2026-12-21 单张空闲 C500 GPU 0、MACA 3.10.1.11：4096 B 的 mcMallocHost 返回 0 且指针非空，4 次 mcMalloc 返回 0，2 次 mcMemcpy H2D 返回 0，mcMemsetAsync 字节 0x5A + mcStreamSynchronize + D2H 校验 0 字节不符，4 次 mcFree 与 mcFreeHost 返回 0；未做 OOM、重复释放、非法指针、非对齐 mcMemcpy、pinned/non-pinned 异步重叠或内存池压力测试。
---
# MACA Runtime 内存分配、拷贝与填充

本卡汇总 `mc_runtime.h` 暴露的内存 API。所有 `size`/`count`/`sizeBytes`/`bytesize` 参数都以**字节**为单位，不是元素数；失败优先检查返回的 `mcError_t` 并用 `mcGetErrorString` 解码。签名与行段来自 C500 容器安装的 MACA 3.10.1.11 头文件 `/opt/maca/include/mcr/mc_runtime_api.h` 与 `mc_runtime_types.h`。

**直接结论**：所有大小参数按字节计；`mcMalloc`/`mcFree` 与 `mcMallocHost`/`mcFreeHost` 要检查返回码并成对释放；`mcMemcpyAsync` 只有在主机/目标 pinned 等条件下才保持异步，且不支持 H2D 与 D2H 重叠；跨流依赖用事件等待或流同步；流序分配用 `mcMallocAsync`/`mcFreeAsync` 前先确认设备支持内存池。

## mcMalloc 与 mcFree

```c
mcError_t mcMalloc(void **ptr, size_t bytesize);  // mc_runtime_api.h:2579
mcError_t mcFree(void *ptr);                      // mc_runtime_api.h:2594
```

- `mcMalloc` 分配 `bytesize` 字节线性设备内存，返回 `mcSuccess`、`mcErrorMemoryAllocation`（坏上下文或内存不足）或 `mcErrorInvalidValue`（`*ptr` 为空）；返回的指针满足任意变量的对齐要求（`mc_runtime_api.h:2565-2579`）。
- `mcFree` 释放此前由 `mcMalloc`/`mcMallocPitch`/`mcMallocHost` 等返回的指针；不是合法分配指针、或对同一指针重复 `mcFree` 会返回 `mcErrorInvalidValue`；`ptr` 为 0 时不执行操作（`mc_runtime_api.h:2581-2594`）。
- **引用/所有权**：3.10.1.11 头文件对 `mcMalloc`/`mcFree` 只描述“分配—释放配对与失败返回”，没有定义引用计数或共享所有权接口；需要流序延迟释放时使用 `mcFreeAsync(ptr, stream)`，不要把 `mcFree` 当作同步屏障。
- 固定样本 `vectorAdd.cpp:89-117,123-139,178-200`：每次 `mcMalloc((void**)&d_X, size)` 都检查 `err != mcSuccess` 并调用 `mcGetErrorString(err)`；释放时逐个 `mcFree(d_A/d_B/d_C)` 并检查返回码。注意样本用 `(void **)&d_A`（`d_A` 为 `float*`）是 C 风格转换；C++ 中应先声明 `void* raw` 再转换或 `reinterpret_cast<void**>`。

## 主机锁页内存 mcMallocHost 与 mcFreeHost

```c
mcError_t mcMallocHost(void **ptr, size_t size, unsigned int flags /* = mcMallocHostDefault */);  // mc_runtime_api.h:2628
mcError_t mcFreeHost(void *ptr);                                                                   // mc_runtime_api.h:2643
```

- 分配设备可直接访问的页锁定主机内存，返回 `mcSuccess`/`mcErrorInvalidValue`/`mcErrorMemoryAllocation`；驱动追踪这些虚拟内存范围并加速 `mcMemcpy*`，但过量锁页会减少系统可分页内存（`mc_runtime_api.h:2596-2628`）。
- `flags`（`mc_runtime_types.h:98-114`）：`mcMallocHostDefault 0x0`、`mcMallocHostPortable 0x1`（所有上下文视为已分配）、`mcMallocHostMapped 0x2`（映射到当前设备地址空间，设备指针可用 `mcHostGetDevicePointer` 获取）、`mcMallocHostWriteCombined 0x4`（注释：Currently not supported in McRuntime）、`mcMallocHostFromUserPtr 0x8`（注释：来自 userprt 域）、`mcMallocHostNumaUser 0x20000000` / `mcMallocHostCoherent 0x40000000` / `mcMallocHostNonCoherent 0x80000000`（均注释当前不支持）。`mcMallocHostMapped` 的生效依赖 `mcDeviceMapHost` 上下文标志；runtime API 创建的上下文隐式设置该标志（`mc_runtime_api.h:2623-2626`）。
- `mcFreeHost` 只接受 `mcMallocHost` 返回的指针，重复释放/非法指针返回 `mcErrorInvalidValue`，0 无操作（`mc_runtime_api.h:2630-2643`）。
- 固定样本 `pinnedMemory.cpp:37-38,65-66,82,111` 每次 `mcMallocHost((void**)&h_idata, memSize)` 后配对 `mcFreeHost`；`sharedMemory.cpp:120-122,193-195` 同样用 `mcMallocHost`/`mcFreeHost` 管理主机端矩阵缓冲。传入 2 个参数依赖头文件默认参数 `__dparm(mcMallocHostDefault)`。

## 拷贝与填充：mcMemcpy / mcMemcpyAsync / mcMemset / mcMemsetAsync

```c
mcError_t mcMemcpy(void *dst, const void *src, size_t count, mcMemcpyKind kind);              // :2859
mcError_t mcMemcpyAsync(void *dst, const void *src, size_t count, mcMemcpyKind kind,
                        mcStream_t stream /* = 0 */);                                         // :2891-2892
mcError_t mcMemset(void *dst, int value, size_t sizeBytes);                                   // :3494
mcError_t mcMemsetAsync(void *dst, int value, size_t sizeBytes, mcStream_t stream);           // :3513
```

- `mcMemcpy` 同步拷贝 `count` 字节，`src` 与 `dst` 不得重叠；`mcMemcpyKind` 取值（`mc_runtime_types.h:951-958`）：`mcMemcpyHostToHost=0`、`mcMemcpyHostToDevice=1`、`mcMemcpyDeviceToHost=2`、`mcMemcpyDeviceToDevice=3`、`mcMemcpyDefault=4`（按虚拟地址推断，仅支持统一虚拟寻址的系统）。返回 `mcSuccess`、`mcErrorInvalidValue`、`mcErrorMemoryAllocation`（`mc_runtime_api.h:2840-2859`）。
- `mcMemcpyAsync` 相对主机异步，可返回早于拷贝完成；传入非零 `stream` 时 H2D/D2H 拷贝可与其他流的操作重叠，但**不支持 H2D 与 D2H 之间重叠**；**若主机或目标内存未 pinned，拷贝将同步执行**，因此异步路径应先用 `mcMallocHost` 分配主机缓冲（`mc_runtime_api.h:2860-2892`）。
- `mcMemset`/`mcMemsetAsync` 用常量字节 `value` 填充前 `sizeBytes` 字节；`mcMemsetAsync` 相对主机异步，非零流可与其他流操作重叠。头文件文档（`mc_runtime_api.h:3483-3513`，尤其第 3504 行）写返回 `mcSuccess`/`mcErrorInvalidValue`/`mcErrorMemoryFree`，但同版本 `mcError_t` 枚举（`mc_runtime_types.h:178-358`）没有定义 `mcErrorMemoryFree`，疑似文档笔误；调用方不要把它当作可编译常量，按实际枚举返回码处理并保留未知码兜底。
- 固定样本：
  - `vectorAdd.cpp:123,132,158` 使用同步 `mcMemcpy(..., mcMemcpyHostToDevice/DeviceToHost)`；
  - `asyncMemcpy.cpp:49-57` 用 `malloc` 的普通主机缓冲配 `mcMemcpyAsync(..., stream)`，在 `mcStreamSynchronize(stream)` 后校验——由于主机缓冲非 pinned，按头文件该拷贝实际同步执行；
  - `pinnedMemory.cpp:37-38,50-54,82,94-95` 用 `mcMallocHost` 分配 `h_idata`/`h_odata` 并配 `mcMemcpyAsync(..., 0)`（随后 `mcDeviceSynchronize()` 等待）；同文件 98-101 行把 `malloc` 分配的 pageable `h_data` 作为另一次 `mcMemcpyAsync` 的目的地，按头文件该 D2H 拷贝会同步执行，是“pageable 缓冲不能获得真异步”的旁证；
  - `asyncMemset.cpp:52-58` 在 0..3 字节偏移的非对齐指针上连续调用 `mcMemsetAsync`，同步后用 `mcMemcpy` 回拷逐字节校验。
- 跨流顺序：`mcMemcpyAsync` 只在同一流内按入队顺序执行；跨流依赖必须用 `mcEventRecord` + `mcStreamWaitEvent` 或流同步（见 [Stream](stream.md)、[Event](event.md)）。

## 流序异步分配条件

```c
mcError_t mcMallocAsync(void **devPtr, size_t size, mcStream_t hStream);                              // :5683
mcError_t mcFreeAsync(void *devPtr, mcStream_t hStream);                                             // :5649
mcError_t mcMallocFromPoolAsync(void **ptr, size_t size, mcMemPool_t memPool, mcStream_t stream);    // :5712
mcError_t mcMemPoolCreate(mcMemPool_t *memPool, const struct mcMemPoolProps *poolProps);             // :5811
mcError_t mcMemPoolDestroy(mcMemPool_t memPool);                                                     // :5833
```

- `mcMallocAsync` 把分配操作插入 `hStream` 并立即返回指针；**分配完成前不得访问该内存**。同一流的后续工作按流序可安全使用；跨流必须通过流查询、流同步或 MACA 事件确认分配完成（`mc_runtime_api.h:5651-5683`）。返回 `mcSuccess`/`mcErrorInvalidValue`/`mcErrorNotSupported`。
- `mcFreeAsync` 把释放插入 `hStream`；流执行到达释放后不得再访问该指针，查询其指针属性的结果也视为未定义（`mc_runtime_api.h:5627-5649`）。
- `mcMallocFromPoolAsync` 从指定 `memPool` 分配，同样要求完成前不访问；`mcMemPoolCreate` 的 `poolProps.handleTypes = mcMemHandleTypeNone` 表示该池不支持 IPC，默认设备内存池不可销毁（`mc_runtime_api.h:5685-5712,5793-5833`）。
- 固定样本：
  - `asyncExec.cpp:52-65`：`mcMallocHost` 分配主机缓冲；循环内 `mcMallocAsync((void**)&d_A, bytes, NULL)` → `mcMemcpyAsync(..., NULL)` → `kernel_add<<<numBlocks, blockSize>>>(...)` → `mcMemcpyAsync(..., NULL)` → `mcFreeAsync(d_A, NULL)`，最后 `mcStreamSynchronize(NULL)` 并校验。该样本使用默认流（NULL）串起全部操作，内核也在同一默认流，因此不依赖跨流事件。
  - `soma.cpp:90-143`：先 `mcDeviceGetAttribute(&deviceSupportsMemoryPools, mcDeviceAttributeMemoryPoolsSupported, device)`，为 0 则直接返回；再在固定设备上 `mcMemPoolCreate`（`mcMemAllocationTypePinned`、`mcMemHandleTypeNone`、`mcMemLocationTypeDevice`），用 `mcMallocFromPoolAsync` 分配 A/B/C，`vectorADD<<<...,stream>>>` 后 `mcFreeAsync`，`mcStreamSynchronize(stream)` 校验，再 `mcStreamDestroy` 与 `mcMemPoolDestroy`。
- 失败/反例：`mcMallocAsync` 指针在分配完成前使用、或在另一个流未建立依赖就使用，结果未定义；`mcFreeAsync` 后继续使用指针属未定义行为；本次 smoke 未测试内存池路径。

## 统一内存 mcMallocManaged（附）

```c
mcError_t mcMallocManaged(void **dev_ptr, size_t size, unsigned int flags /* = mcMemAttachGlobal */);  // :3993-3994
```

文档要求 `flags` 为 `mcMemAttachGlobal` 或 `mcMemAttachHost`（默认 Global），`size=0` 返回 `mcErrorInvalidValue`，设备不支持时返回 `mcErrorNotSupported`（可查 `mcDevAttrManagedMemory`），释放仍用 `mcFree`（`mc_runtime_api.h:3912-3940`）。样本 `unifiedMemory.cpp:65-107,127-146` 用 `mcMallocManaged` 分配三份缓冲、主机直接初始化、`<<<>>>` 启动后 `mcDeviceSynchronize` 校验并 `mcFree`。本次 smoke 未测试 managed memory。

## C500 smoke 观测与边界

- 2026-12-21，`obs-c500-runtime-maca-20261221`（单张空闲 C500 GPU 0，MACA 3.10.1.11）：`bytes=4096` 的 `mcMallocHost` 返回 0 且指针非空；4 次 `mcMalloc` 返回 0；2 次 `mcMemcpy` H2D 返回 0；`mcMemsetAsync(dC, 0x5A, 4096, s1)` + `mcStreamSynchronize(s1)` + D2H 校验 0 字节不符；两次异步拷贝与内核跨流路径 `add_mismatch=0`；4 次 `mcFree` 与 `mcFreeHost` 返回 0（`raw-output.txt:40-41,44`）。
- **未验证/反例**：没有做 OOM（`mcErrorMemoryAllocation`）、`*ptr==NULL`、重复 `mcFree`/非法指针（文档称返回 `mcErrorInvalidValue`）、非对齐 `mcMemcpy`、pinned 与 pageable 主机缓冲的异步重叠差异、`mcMallocManaged`、`mcMallocAsync`/内存池的失败分支或性能测量；单次 4096 B 成功不能外推大分配或长时间运行。
- **范围**：仅 C500 + MACA 3.10.1.11 安装头文件与记录哈希。

## 相关卡

- 入口：[Runtime API 调用顺序](../guides/runtime-api-overview.md) · 样例：[C500 端到端 smoke](../examples/device-stream-copy-event-smoke.md)
- 依赖：[设备管理](device-management.md) · [Stream](stream.md) · [Event](event.md) · [内核启动](launch.md) · [流回调与错误通知](stream-callback.md)
- 迁移：[CUDA→MACA 符号对照](../../../kernel/shared/interoperability/cuda-to-maca.md)（`cudaMalloc→mcMalloc`、`cudaHostAlloc→mcMallocHost`、`cudaMemcpyAsync→mcMemcpyAsync` 等）
