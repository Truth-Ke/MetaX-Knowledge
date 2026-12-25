---
type: API
title: MACA Runtime 内核启动 API 与参数传递：<<<>>>、mcLaunchKernel 与 mcModuleLaunchKernel
description: MACA Runtime 内核启动 API 与参数传递：区分 <<<grid,block,shared,stream>>>、mcLaunchKernel（函数地址 + args 数组）与 mcModuleLaunchKernel（模块句柄/函数句柄 + kernelParams/extra）；说明 kernel 参数如何传入内核；含 mcModuleLoad/mcModuleGetFunction/mcFuncGetAttributes、固定样本冲突（头文件告警 kernelParams 未实现 vs 样本传 kernelParams）与 C500 smoke 观测。
tags:
- task.lookup
- task.implementation
- topic.runtime
- topic.compilation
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
  locator: header-signatures.txt#L63-L75
- key: obs
  role: evidence
  observation: obs-c500-runtime-maca-20261221
  resource: sources/observations/obs-c500-runtime-maca-20261221.yaml
  locator: raw-output.txt#L41-L42
- key: sample-vectoradd
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd/vectorAdd.cpp#L141-L153
  locator: 0_Introduction/vectorAdd/vectorAdd.cpp#L141-L153
- key: sample-mcrtc
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp#L39-L147
  locator: 0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp#L39-L147
- key: sample-mcrtc-helper
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/Common/mcrtc_helper.h#L154-L160
  locator: Common/mcrtc_helper.h#L154-L160
- key: sample-mcrtc-kernel
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd_mcrtc/vectorAdd_kernel.maca#L27-L36
  locator: 0_Introduction/vectorAdd_mcrtc/vectorAdd_kernel.maca#L27-L36
- key: sample-graph-api
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp#L106-L120
  locator: 0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp#L106-L120
- key: smoke-src
  role: example
  resource: sources/evidence/runtime-maca-c500-20261221/runtime_smoke.cpp
  locator: runtime_smoke.cpp#L157-L158,L203-L236
aliases:
- launch
- mcLaunchKernel
- mcModuleLaunchKernel
- mcModuleLoad
- mcModuleGetFunction
- mcFuncGetAttributes
- kernel-launch
- 内核启动
- kernel-launch-api
- kernel-args
- 内核启动参数
claims:
- id: chevron-launch-usage
  kind: code
  section: <<<>>> 启动与启动后检查
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-vectoradd
  - sample-graph-api
  - sample-mcrtc-kernel
  locator: 0_Introduction/vectorAdd/vectorAdd.cpp#L141-L153; 0_Introduction/vectorAdd_mcrtc/vectorAdd_kernel.maca#L27-L36; 0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp#L106-L115; mc_runtime_api.h#L1738-L1757
  note: 固定样本用 kernel<<<blocksPerGrid, threadsPerBlock>>>(args...)（vectorAdd.cpp:142-146，threadsPerBlock=256、blocksPerGrid=ceil(numElements/256)）并在下一行调用 mcGetLastError() 检查启动配置错误，返回非 mcSuccess 时用 mcGetErrorString 打印；带流写法为 kernel<<<grid, block, sharedMem, stream>>>（UseStreamCapture 第 121 行/UseGraphApi 的 graph node func 为函数指针 (void*)vectoradd_float）；mcFuncGetAttributes 取的是 __global__ 函数符号属性，文档称无 launch_bounds 时 maxThreadsPerBlock 默认 512、硬件最大 1024。
- id: mcLaunchKernel-contract
  kind: declaration
  section: mcLaunchKernel 契约与实测
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: mc_runtime_api.h#L1453-L1469; mc_runtime_types.h#L1633-L1644; runtime_smoke.cpp#L203-L236; raw-output.txt#L42-L42
  note: mcError_t mcLaunchKernel(const void* function_address, dim3 numBlocks, dim3 dimBlocks, void** args, size_t sharedMemBytes=0, mcStream_t stream=0) 的 function_address 是 kernel stub 函数指针，args 是各参数地址组成的指针数组，返回 mcSuccess/mcErrorInvalidValue/mcInvalidDevice；C500 smoke 以 add_kernel 函数指针、grid=dim3(4)、block=dim3(256)、args={&dA,&dB,&dD,&n_arg}、sharedMem=0、stream=s1 调用，rc=0、mcGetLastError=0、mcStreamSynchronize=0、mcDeviceSynchronize=0、输出 mismatch=0；mcFuncGetAttributes 返回 rc=0、numRegs=8、maxThreadsPerBlock=512、sharedSizeBytes=0、maxDynamicSharedSizeBytes=65536、binaryVersion=10、ptxVersion=10。
- id: mcModuleLaunchKernel-contract
  kind: declaration
  section: 模块加载与 mcModuleLaunchKernel（含未决冲突）
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-mcrtc
  - sample-mcrtc-helper
  locator: mc_runtime_api.h#L4533-L4575; mc_runtime_api.h#L1519-L1547; mc_runtime_types.h#L119-L121; 0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp#L41-L48,L105-L115; Common/mcrtc_helper.h#L154-L160
  note: mcModuleLoad(&module, fname) 从 mxcc 产出的 out 或 mcfb 文件加载模块，失败返回 mcErrorInvalidValue/mcErrorDuplicateLoadModule/mcErrorFileNotFound/mcErrorInvalidKernelFile/mcErrorNoBinaryForGpu 等；mcModuleGetFunction(&function, module, kname) 找不到函数返回 mcErrorNotFound；mcModuleUnload 释放模块与代码对象；mcModuleLaunchKernel(f, gridDimXYZ, blockDimXYZ, sharedMemBytes, hStream, kernelParams, extra) 头文件第 1538-1541 行警告“kernellParams argument is not yet implemented in mc. Please use extra instead. Please refer to mc_porting_driver_api.md”，但固定样本 vectorAdd_mcrtc.cpp:105-114 把 void* arr[] 作为 kernelParams（第 5 个实参 &arr[0]）且 extra=0，随后 mcDeviceSynchronize()；样本加载路径实际是 mcrtc 编译位码后调用 loadCode → mcModuleLoadData(&module, code)（mcrtc_helper.h:154-160），不是 mcModuleLoad 文件；mc_runtime_types.h:119-121 定义 MC_LAUNCH_PARAM_END/BUFFER_POINTER/BUFFER_SIZE 供 extra 使用。
- id: launch-smoke-and-boundaries
  kind: experiment
  section: C500 smoke 观测、未覆盖项与反例
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  - sample-mcrtc
  - sample-graph-api
  locator: raw-output.txt#L41-L42; runtime_smoke.cpp#L157-L158,L203-L236; mc_runtime_api.h#L1538-L1541; 0_Introduction/graph/UseGraphApi/vectorAddGraphFromScratch.cpp#L112-L115; 0_Introduction/vectorAdd_mcrtc/vectorAdd_mcrtc.cpp#L105-L115
  note: '2026-12-21 C500 GPU 0、MACA 3.10.1.11：<<<>>> 默认流启动与 s2 非阻塞流启动、mcLaunchKernel 两条路径的 add_kernel(1024 floats) 均 rc=0 且与 CPU 参考 mismatch=0；mcLaunchKernel 后 mcGetLastError=0；mcFuncGetAttributes 字段如上。未执行 mcModuleLoad/mcModuleGetFunction/mcModuleLaunchKernel，因此模块路径仅来自安装头文件与固定样本；kernelParams 与 extra 的冲突未在该环境验证。UseGraphApi 第 112 行注释“Note: this place easily meet usage error”提醒 kernelArgs 数组必须放参数地址而非值。'
---
# MACA Runtime 内核启动：<<<>>>、mcLaunchKernel 与 mcModuleLaunchKernel

MACA 有三条内核启动入口，区别在于你手里有什么：

**直接结论**：常规 `mxcc -x maca` 程序优先用 `<<<>>>`；已有 kernel stub 函数指针用 `mcLaunchKernel`（args 传参数地址数组）；只有从 `mcrtc` 模块取得 `mcFunction_t` 才用 `mcModuleLaunchKernel`，其 `kernelParams`/`extra` 在 3.10.1.11 存在文档与样本冲突且未实测。启动后立即用 `mcGetLastError()` 检查配置错误，异步结果需显式同步。

| 入口 | 首参 | 参数传递 | 典型场景 |
|---|---|---|---|
| `kernel<<<grid, block[, shared, stream]>>>(...)` | 编译期符号 | 编译器生成 | 常规 `mxcc -x maca` 编译的程序 |
| `mcLaunchKernel` | `const void *function_address`（kernel stub 函数指针） | `void **args`（每项指向一个实参） | 已有函数指针/图节点、按名称或运行时选择 kernel |
| `mcModuleLaunchKernel` | `mcFunction_t f`（从模块取得的函数句柄） | `void **kernelParams` 或 `void **extra`（头文件有冲突告警） | `mcrtc` 动态模块加载与启动 |

## <<<>>> 启动与启动后检查

固定样本 `vectorAdd.cpp:141-153`：

```cpp
int threadsPerBlock = 256;
int blocksPerGrid = (numElements + threadsPerBlock - 1) / threadsPerBlock;
vectorAdd<<<blocksPerGrid, threadsPerBlock>>>(d_A, d_B, d_C, numElements);
err = mcGetLastError();                       // 检查启动配置/参数错误
if (err != mcSuccess) { /* mcGetErrorString(err) */ }
```

- 四参数写法 `kernel<<<grid, block, sharedMemBytes, stream>>>(...)` 在 `UseStreamCapture.cpp:121` 与 `soma.cpp:124` 使用；不带 stream 时走默认流（见 [Stream](stream.md) 对 `asyncMemcpy` 默认流隐式同步的提醒）。
- `UseGraphApi.cpp:106-115` 把 kernel 函数指针放进图节点：`kernelNodeParams.func = (void *)vectoradd_float; void *kernArgs[5] = {(void *)&deviceA, ...}; kernelNodeParams.kernelParams = (void **)kernArgs;`。该处源码注释强调“Note: this place easily meet usage error”（第 112 行）：`kernArgs` 中必须是**实参地址**（`&deviceA`、`&width`），不是实参值本身。
- 启动后必须检查 `mcGetLastError()`：`vectorAdd.cpp:146-153`、`sharedMemory.cpp:162-163`（先 `mcStreamSynchronize(0)` 再 `mcGetLastError`）都以此捕获启动/前序错误；`mcGetLastError` 读取即清零，`mcPeekAtLastError` 不清零（`mc_runtime_api.h:2286-2308`）。

## mcLaunchKernel 契约与实测

```c
mcError_t mcLaunchKernel(const void *function_address, dim3 numBlocks, dim3 dimBlocks,
                         void **args, size_t sharedMemBytes /* = 0 */, mcStream_t stream /* = 0 */);
// mc_runtime_api.h:1468-1469
```

- 头文件文档（`mc_runtime_api.h:1453-1469`）：`function_address` 是 kernel stub 函数指针；`numBlocks` 为 grid 维数、`dimBlocks` 为 block 维数；`args` 为 kernel 参数地址数组；`sharedMemBytes` 为动态共享内存字节数（MACA-Clang 支持 `extern shared` 声明）；`stream` 为 0 时使用默认流及其同步规则。返回 `mcSuccess`、`mcErrorInvalidValue` 或 `mcInvalidDevice`。
- 本次 smoke（`runtime_smoke.cpp:203-236`，`raw-output.txt:42`）：
  - `void *args[] = {(void *)&dA, (void *)&dB, (void *)&dD, (void *)&n_arg};`
  - `mcLaunchKernel((const void *)add_kernel, dim3(4), dim3(256), args, 0, s1)` → `rc=0`、随后 `mcGetLastError()` 返回 `0`、`mcStreamSynchronize(s1)` 返回 `0`、`mcDeviceSynchronize()` 返回 `0`、D2H 比对 `mismatch=0`。
  - `mcFuncGetAttributes(&fattr, (const void *)add_kernel)` 返回 `rc=0`：`numRegs=8`、`maxThreadsPerBlock=512`、`sharedSizeBytes=0`、`constSizeBytes=0`、`localSizeBytes=0`、`maxDynamicSharedSizeBytes=65536`、`binaryVersion=10`、`ptxVersion=10`。头文件文档说明未设置 `launch_bounds` 时 `maxThreadsPerBlock` 默认返回 512，硬件最大 1024（`mc_runtime_api.h:1738-1757`）。
- `struct mcFuncAttributes` 字段（`mc_runtime_types.h:1633-1644`）：`binaryVersion`、`cacheModeCA`、`constSizeBytes`、`localSizeBytes`、`maxDynamicSharedSizeBytes`、`maxThreadsPerBlock`、`numRegs`、`preferredShmemCarveout`、`ptxVersion`、`sharedSizeBytes`；`mcFuncSetAttribute` 可设置 `mcFuncAttributeMaxDynamicSharedMemorySize`（8）与 `mcFuncAttributePreferredSharedMemoryCarveout`（9）（`mc_runtime_types.h:1646-1650`）。

## 模块加载与 mcModuleLaunchKernel（含未决冲突）

```c
mcError_t mcModuleLoad(mcModule_t *module, const char *fname);                         // mc_runtime_api.h:4548
mcError_t mcModuleUnload(mcModule_t module);                                           // :4561
mcError_t mcModuleGetFunction(mcFunction_t *function, mcModule_t module, const char *kname);  // :4575
mcError_t mcModuleLaunchKernel(mcFunction_t f, unsigned int gridDimX, unsigned int gridDimY,
                               unsigned int gridDimZ, unsigned int blockDimX, unsigned int blockDimY,
                               unsigned int blockDimZ, unsigned int sharedMemBytes, mcStream_t hStream,
                               void **kernelParams, void **extra);                     // :1543-1547
```

- `mcModuleLoad` 把 `fname`（mxcc 产出的 out 文件或 mcfb 文件）加载到当前上下文，返回 `mcSuccess`、`mcErrorInvalidValue`、`mcErrorDuplicateLoadModule`、`mcErrorFileNotFound`、`mcErrorInvalidKernelFile`、`mcErrorNoBinaryForGpu` 等；文档称驱动不会懒分配模块资源，内存不足时加载失败（`mc_runtime_api.h:4533-4548`）。`mcModuleUnload` 卸载模块并销毁关联 code object（`4550-4561`）。
- `mcModuleGetFunction` 在模块中按名取函数句柄，找不到返回 `mcErrorNotFound`（`mc_runtime_api.h:4563-4575`）。相关变体：`mcGetFuncBySymbol(&functionPtr, symbolPtr)`（`mc_runtime_api.h:4577-4588`）与 `mcrtc_helper.h:154-160` 的 `loadCode` 使用 `mcModuleLoadData(&module, code)` 从内存位码加载（不是 `mcModuleLoad` 文件）。
- **`kernelParams` vs `extra` 冲突（未决）**：
  - 安装头文件 `mc_runtime_api.h:1538-1541` 警告：“kernellParams argument is not yet implemented in mc. Please use extra instead. Please refer to mc_porting_driver_api.md for sample usage.”
  - 固定样本 `vectorAdd_mcrtc.cpp:105-114` 却把参数数组交给 `kernelParams`：
    ```cpp
    void *arr[] = {reinterpret_cast<void *>(&d_A), reinterpret_cast<void *>(&d_B),
                   reinterpret_cast<void *>(&d_C), reinterpret_cast<void *>(&numElements)};
    mcModuleLaunchKernel(kernel_addr, mcGridSize.x, mcGridSize.y, mcGridSize.z,
                         mcBlockSize.x, mcBlockSize.y, mcBlockSize.z,
                         0, 0,          /* shared mem, stream */
                         &arr[0],       /* arguments */
                         0);
    mcDeviceSynchronize();
    ```
  - 该样本用 `mcrtc` 运行时编译 `vectorAdd_kernel.maca`（`compileFileToBitcode`，`vectorAdd_mcrtc.cpp:43-45`），`extern "C" __global__ void vectorAdd(...)` 定义在 `vectorAdd_kernel.maca:27-36`；`loadCode` 调 `mcModuleLoadData` 加载位码（`mcrtc_helper.h:154-160`），`mcModuleGetFunction(&kernel_addr, module, "vectorAdd")` 取名（第 48 行），最后 `mcDeviceSynchronize()` 后回拷校验。
  - 本次 smoke **没有执行模块加载/模块启动**，因此无法判定该 3.10.1.11 运行时实际接受 `kernelParams` 还是 `extra`；需要依赖模块路径时，先用小型 `vectorAdd_mcrtc` 式探针做正反验证并记录 `mcModuleLaunchKernel` 返回与输出哨兵。头文件另在 `mc_runtime_types.h:119-121` 定义 `MC_LAUNCH_PARAM_END ((void*)0x00)`、`MC_LAUNCH_PARAM_BUFFER_POINTER ((void*)0x01)`、`MC_LAUNCH_PARAM_BUFFER_SIZE ((void*)0x02)` 供 `extra` 参数打包使用（`mc_porting_driver_api.md` 未随容器头文件提供）。
- 相关边界：`mcModuleLoadingMode` 枚举（`mcModuleLoadingMode_enum`，`mc_runtime_types.h:1628-1631`）区分 eager（0x1）/lazy（0x2）加载模式，本次观测未测试懒加载。

## C500 smoke 观测、未覆盖项与反例

- 2026-12-21，`obs-c500-runtime-maca-20261221`（单张空闲 C500 GPU 0，MACA 3.10.1.11，`mxcc 1.0.0 (a4e493749b)`）：
  - `add_kernel<<<4, 256, 0, s2>>>` 在 s2（`mcStreamNonBlocking`）启动，`mcGetLastError()` 返回 `0`，跨流事件 join 后回拷 `add_mismatch=0`；
  - `mcLaunchKernel((const void*)add_kernel, dim3(4), dim3(256), args, 0, s1)` 返回 `0`、`mcGetLastError=0`、`mcStreamSynchronize=0`、`mcDeviceSynchronize=0`、`mismatch=0`；
  - `mcFuncGetAttributes` 返回 `numRegs=8`、`maxThreadsPerBlock=512`、`maxDynamicSharedSizeBytes=65536`、`binaryVersion=ptxVersion=10`（`raw-output.txt:41-42`）。
- **反例/边界**：
  - `mcLaunchKernel` 的 `args` 元素是**参数地址**；传值或生命周期结束的局部变量地址会在异步执行时读到失效数据（`UseGraphApi.cpp:112-115` 的注释即针对该类误用）。`mcLaunchKernel` 是异步的，校验输入/输出前需 `mcStreamSynchronize` 或 `mcDeviceSynchronize`。
  - `mcFuncGetAttributes` 返回的 `maxThreadsPerBlock=512` 是该无 `launch_bounds` kernel 的默认值，不等于硬件上限 1024（头文件文档），也不代表所有 kernel。
  - `<<<>>>` 启动后立即 `mcGetLastError()` 能捕获启动配置错误，但内核执行期错误要到 `mcDeviceSynchronize`/流同步才返回（`mc_runtime_api.h:564-566`）。
  - **未验证**：`mcModuleLoad`/`mcModuleGetFunction`/`mcModuleLaunchKernel`/`mcModuleUnload` 全链路、动态共享内存、`launch_bounds`、图节点启动、多卡启动、错误码注入或性能；只覆盖 C500 + 3.10.1.11 安装头文件与单次运行。

## 相关卡

- 入口：[Runtime API 调用顺序](../guides/runtime-api-overview.md) · 样例：[C500 端到端 smoke](../examples/device-stream-copy-event-smoke.md)
- API：[设备管理](device-management.md) · [内存管理](memory-management.md) · [Stream](stream.md) · [Event](event.md) · [流回调与错误通知](stream-callback.md)
- 迁移：[CUDA→MACA 符号对照](../../../kernel/shared/interoperability/cuda-to-maca.md)（固定 Mooncake 消费者 `maca.h` **没有** `cudaLaunchKernel`/`cudaModuleLaunchKernel` 别名，需要显式走 `mcLaunchKernel`/`mcModuleLaunchKernel`）
