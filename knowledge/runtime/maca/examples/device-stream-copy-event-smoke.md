---
type: Example
title: C500 MACA Runtime 端到端 smoke：设备查询、拷贝、流事件依赖与启动
description: 可复查的最小 Runtime C++ smoke 与脱敏输出：C500 / MACA 3.10.1.11 / mxcc 1.0.0 (a4e493749b) 上覆盖设备查询、错误状态、mcMalloc/拷贝/填充、两流事件 fork/join、<<<>>> 与 mcLaunchKernel、流回调与主机函数成功路径；记录源码/脚本/头文件哈希、关键观测与未覆盖边界。
tags:
- task.validation
- task.testing
- task.implementation
- topic.runtime
- topic.data_movement
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
sources:
- key: obs
  role: evidence
  observation: obs-c500-runtime-maca-20261221
  resource: sources/observations/obs-c500-runtime-maca-20261221.yaml
  locator: raw-output.txt#L37-L46,L50-L50
- key: raw-local
  role: evidence
  resource: sources/evidence/runtime-maca-c500-20261221/raw-output.txt
  locator: raw-output.txt#L1-L50
- key: smoke-src
  role: example
  resource: sources/evidence/runtime-maca-c500-20261221/runtime_smoke.cpp
  locator: runtime_smoke.cpp#L1-L305
- key: header-probe
  role: evidence
  resource: sources/evidence/runtime-maca-c500-20261221/probe_headers.sh
  locator: probe_headers.sh#L1-L50
- key: header-audit
  role: header
  resource: sources/evidence/runtime-maca-c500-20261221/header-signatures.txt
  locator: header-signatures.txt#L1-L712
- key: sample-asyncmemcpy
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L43-L77
  locator: 0_Introduction/asyncMemcpy/asyncMemcpy.cpp#L43-L77
- key: sample-stream-capture
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L89-L126
  locator: 0_Introduction/graph/UseStreamCapture/vectorAddGraphOnExistingCode.cpp#L89-L126
- key: sample-vectoradd
  role: example
  snapshot: maca-samples-e6de14cc
  resource: https://github.com/MetaX-MACA/maca-samples/blob/e6de14cc4d9248768d066a1475450ed7705fd766/0_Introduction/vectorAdd/vectorAdd.cpp#L141-L153
  locator: 0_Introduction/vectorAdd/vectorAdd.cpp#L141-L153
aliases:
- device-stream-copy-event-smoke
- runtime-smoke
- maca-runtime-smoke
- runtime-example
- 运行时样例
- 设备流事件smoke
claims:
- id: smoke-environment-and-scope
  kind: experiment
  section: 环境与覆盖范围
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: raw-output.txt#L1-L50
  note: 2026-12-21 在单张空闲 MetaX C500 GPU 0（运行前后 mx-smi 0% 利用率、Available、无进程）的现有容器中运行；MACA 3.10.1.11、KMD 2.15.9、mx-smi 3.100.0、BIOS 1.25.1.0、mxcc 1.0.0 (a4e493749b)；无安装、无服务变更、无持久容器文件；临时目录已删除。
- id: smoke-build-and-repro
  kind: code
  section: 源码、编译与复现
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: runtime_smoke.cpp#L1-L305; probe_headers.sh#L1-L50; raw-output.txt#L28-L36
  note: runtime_smoke.cpp（SHA256 e973816986022f425e68a1072738830b8ffbe56a46534e3290a577dd1f06bf26）在容器临时目录以 mxcc -x maca -std=c++17 -O2 runtime_smoke.cpp -o runtime_smoke --maca-path=/opt/maca 编译，COMPILE_RC=0、日志 0 行、warning 0 行；以 CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 timeout 60 ./runtime_smoke 运行，源码打印 RUNTIME_* JSON 行并以 failed_checks==0 为退出 0；probe_headers.sh 只读导出头文件哈希/行段。
- id: smoke-device-and-error-results
  kind: experiment
  section: 实测结果
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: raw-output.txt#L37-L46,L50-L50
  note: mcGetDeviceCount=1（mx-smi Attached GPUs=8，仅 GPU 0 标识为 MetaX C500）、mcGetDeviceProperties 报告名称 MetaX C500、major=10 minor=0、multiProcessorCount=104、warpSize=waveSize=64、maxThreadsPerBlock=1024、maxThreadsPerMultiProcessor=2048、sharedMemPerBlock/PerMultiprocessor/PerBlockOptin=65536、regsPerMultiprocessor=131072、l2CacheSize=8388608、totalGlobalMem=68283269120、computeMode=0；mcSetDevice(-1) 返回 101 mcErrorInvalidDevice，mcPeekAtLastError 两次 101，mcGetLastError 依次 101/0；mcMallocHost/mcMalloc×4/mcMemcpy×2/mcMemsetAsync/mcStreamCreate×2/mcEventCreate×5/mcEventRecord/mcStreamWaitEvent×2、<<<>>> 与 mcLaunchKernel 启动、mcGetLastError/mcDeviceSynchronize/流与事件销毁/释放全部返回 0；两流事件 fork/join 与 mcLaunchKernel 的 1024-float add 均 mismatch=0；mcFuncGetAttributes 返回 numRegs=8、maxThreadsPerBlock=512、maxDynamicSharedSizeBytes=65536、binaryVersion=10、ptxVersion=10；mcStreamAddCallback 与 mcLaunchHostFunc 各调用 1 次、status=0 mcSuccess，流同步返回时均已完成；RUN_RC=0、TEMP_CLEANED。
- id: smoke-query-quirks-and-limits
  kind: experiment
  section: 关键观察、反例与未覆盖
  scope:
    platforms:
    - c500
    sdk: 3.10.1.11
  evidence:
  - obs
  locator: raw-output.txt#L37-L46; mc_runtime_api.h#L2057-L2060; mc_runtime_api.h#L1538-L1541
  note: 小负载下 mcStreamQuery 在同步前后均返回 0 mcSuccess；mcEventQuery 对同步前/后事件与未记录事件均返回 0 mcSuccess（与 mc_runtime_api.h:2057-2060 的异常文档措辞一致但不提供完成度判别）；elapsed_ms=1.458944 仅单次读数；未执行 mcModuleLoad/mcModuleGetFunction/mcModuleLaunchKernel，未注入异步设备错误、回调错误码、OOM、double free、非法句柄、多卡/IPC 或性能测量；结果仅覆盖该容器/GPU/SDK 头文件哈希。
---
# C500 MACA Runtime 端到端 smoke：设备查询、拷贝、流事件依赖与启动

本卡是 [Runtime API 调用顺序](../guides/runtime-api-overview.md) 的可复查最小样例。源码与脱敏输出保存在 `sources/evidence/runtime-maca-c500-20261221/`；所有断言绑定 2026-12-21 单张 C500 容器观测，不外推到其他设备、SDK 版本或负载。

**直接结论**：该 smoke 在单张空闲 C500 + MACA 3.10.1.11 上编译 0 warning、运行退出 0（`failed_checks=0`），设备查询/错误状态/内存/两流事件/两条启动路径/回调成功路径的输出校验均通过且 `mismatch=0`；但 `mcStreamQuery`/`mcEventQuery` 在小负载下同步前后都返回 `mcSuccess`，不能当完成屏障，模块启动、内存池、错误注入与多卡未覆盖。

## 环境与覆盖范围

| 项目 | 值 |
|---|---|
| 设备 | 单张 MetaX C500（65536 MiB，GPU 0；运行前后 `mx-smi` 0% 利用率、Available、无进程；`mx-smi` 显示 Attached GPUs: 8） |
| 软件 | MACA 3.10.1.11（`/opt/maca-3.10.1/Version.txt`）、KMD 2.15.9、mx-smi 3.100.0、BIOS 1.25.1.0、mxcc 1.0.0 (a4e493749b) |
| 隔离 | `CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0`（Runtime 只看到 1 个设备） |
| 约束 | 现有容器，无安装/服务变更/持久文件；容器临时构建目录用后删除（`TEMP_CLEANED`） |

覆盖范围：设备查询与属性（设备数量、属性结构、单属性查询与设备选择）、内存分配/拷贝/填充、流创建/同步/销毁、事件记录与跨流等待、`<<<>>>` 与 `mcLaunchKernel` 启动，以及 `mcStreamAddCallback`/`mcLaunchHostFunc` 成功路径与错误状态。

## 源码、编译与复现

- 源码：`sources/evidence/runtime-maca-c500-20261221/runtime_smoke.cpp`（SHA256 `e973816986022f425e68a1072738830b8ffbe56a46534e3290a577dd1f06bf26`）。
- 编译：`mxcc -x maca -std=c++17 -O2 runtime_smoke.cpp -o runtime_smoke --maca-path=/opt/maca` → `COMPILE_RC=0`、`COMPILE_LOG_LINES=0`、`COMPILE_WARNING_LINES=0`。
- 运行：`CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 timeout 60 ./runtime_smoke` → `RUN_RC=0`，最后一行 `RUNTIME_SMOKE_EXIT {"failed_checks":0,"passed":true}`。
- 头文件审计：`bash -s < probe_headers.sh` → `sources/evidence/runtime-maca-c500-20261221/header-signatures.txt`（记录 `Version:3.10.1.11`、7 个关键头文件与 `libmcruntime.so` 的 SHA256/字节/行数，以及签名与最小文档行段）。

复现步骤（在目标容器内，脚本经 stdin 传入；仅编译/运行使用临时目录）：

```bash
bash -s < probe_headers.sh

d=$(mktemp -d)
cp runtime_smoke.cpp "$d/"
(cd "$d" && /opt/maca/mxgpu_llvm/bin/mxcc -x maca -std=c++17 -O2 \
  runtime_smoke.cpp -o runtime_smoke --maca-path=/opt/maca && \
  CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 timeout 60 ./runtime_smoke)
rm -rf "$d"
```

退出码规则：只有全部关键检查通过、`failed_checks` 为 0 时进程才退出 0；`RUNTIME_MEM`/`RUNTIME_STREAM_EVENT`/`RUNTIME_LAUNCH`/`RUNTIME_CALLBACK`/`RUNTIME_TEARDOWN` 中的错误码与 mismatch/count 字段对应下表。

## 实测结果

| 阶段 | 观测（`raw-output.txt` 行号） |
|---|---|
| 设备查询（L37） | `device_count=1`；`mcGetDevice` 前/后 `0/0`；`name=MetaX C500`；`major=10, minor=0`；`multiProcessorCount=104`（属性同为 104）；`warpSize=waveSize=64`；`maxThreadsPerBlock=1024`；`maxThreadsPerMultiProcessor=2048`；`sharedMemPerBlock=sharedMemPerMultiprocessor=sharedMemPerBlockOptin=65536`；`regsPerMultiprocessor=131072`；`l2CacheSize=8388608`；`totalGlobalMem=68283269120`；`compute_mode_attr=0`；`rc_count=rc_prop=rc_set_device=0` |
| 错误状态（L38-L39） | `mcSetDevice(-1)` → `101 mcErrorInvalidDevice` / `invalid device ordinal`，stderr 打印 `mcDevice.cpp:1756` 诊断；`mcPeekAtLastError` 两次 `101`；`mcGetLastError` 依次 `101`、`0` |
| 内存（L40） | 4096 B：`mcMallocHost` rc 0 且指针非空；4 次 `mcMalloc` rc 0；2 次 `mcMemcpy` H2D rc 0；`mcMemsetAsync(0x5A)` + 流同步 + D2H 校验 `memset_bad_bytes=0`；4 次 `mcFree` 与 `mcFreeHost` rc 0 |
| 流与事件（L41） | `mcStreamCreate`/`mcStreamCreateWithFlags(mcStreamNonBlocking)` rc 0；5 个 `mcEventCreate` rc 0；`mcEventRecord`（fork/start/stop/done）rc 0；两次 `mcStreamWaitEvent` rc 0；跨流 `add_kernel<<<4,256,0,s2>>>` 后 `mcGetLastError=0`、`memcpy_async_c2h=0`、`add_mismatch=0`；`mcStreamQuery` 同步前/后均 0 mcSuccess；`mcEventQuery` 同步前/后与**未记录事件**均 0 mcSuccess；`mcEventElapsedTime` rc 0、`elapsed_ms=1.458944` |
| 启动（L42） | `mcLaunchKernel((const void*)add_kernel, dim3(4), dim3(256), args, 0, s1)` rc 0，随后 `mcGetLastError=0`、`mcStreamSynchronize=0`、`mcDeviceSynchronize=0`、`mismatch=0`；`mcFuncGetAttributes` rc 0：`numRegs=8`、`maxThreadsPerBlock=512`、`sharedSizeBytes=0`、`constSizeBytes=0`、`localSizeBytes=0`、`maxDynamicSharedSizeBytes=65536`、`binaryVersion=10`、`ptxVersion=10` |
| 回调（L43） | `mcStreamAddCallback` rc 0，`mcStreamSynchronize` 返回时 `callback_done_at_sync_return=true`、`callback_wait_ms=0`、`callback_calls=1`、`callback_status=0 mcSuccess`；`mcLaunchHostFunc` rc 0、`hostfunc_done_at_sync_return=true`、`hostfunc_wait_ms=0`、`hostfunc_calls=1` |
| 清理（L44-L46） | 5 个 `mcEventDestroy`、2 个 `mcStreamDestroy`、4 个 `mcFree`、`mcFreeHost` 全部 rc 0；`destroy_bad=0`；`RUNTIME_SMOKE_EXIT {"failed_checks":0,"passed":true}`；`RUN_RC=0` |

## 关键观察、反例与未覆盖

- **可见设备数 vs 物理卡数**：隔离环境变量下 `mcGetDeviceCount=1`，但 `mx-smi` 显示 `Attached GPUs: 8`（证据只标识 GPU 0 为 MetaX C500）；写探测脚本时不要假设 `mcGetDeviceCount` 等于物理挂载数（见 [设备管理](../apis/device-management.md)）。
- **`major/minor` 冲突**：本次 `mcDeviceProp_t` 返回 `10.0`，而同容器此前 torch 属性观测报告 `capability=8.0`（`obs-c500-mctlass-dense-gemm-20261221`）；头文件本身注明 `major/minor` 为近似值（`mc_runtime_types.h:1101-1106`）。两个 API 值分开记录，不选边当硬件规格。
- **`mcStreamQuery` / `mcEventQuery` 不能当完成屏障**：小负载下四类查询（流同步前/后、事件同步前/后、未记录事件）都返回 `0 mcSuccess`；`mcEventQuery` 的文档措辞本身与常规相反（`mc_runtime_api.h:2057-2060`）。需要等待时必须用 `mcStreamSynchronize`/`mcEventSynchronize`/`mcDeviceSynchronize`（见 [Stream](../apis/stream.md)、[Event](../apis/event.md)）。
- **回调同步时机**：本环境在 `mcStreamSynchronize` 返回时回调/主机函数已完成（等待 0 ms）；这只是成功路径观测，不保证所有场景下的主机线程调度延迟（见 [流回调与错误通知](../apis/stream-callback.md)）。
- **未执行**：`mcModuleLoad`/`mcModuleGetFunction`/`mcModuleLaunchKernel`（模块路径仅头文件与 `maca-samples` 的 `vectorAdd_mcrtc` 证据，且 `kernelParams`/`extra` 冲突未验证，见 [Launch](../apis/launch.md)）；`mcMallocAsync`/内存池/`mcMallocManaged`；图捕获；异步设备错误注入、回调错误码、OOM、double free、非法句柄、多卡/IPC、性能或稳定性测量。
- **版本边界**：仅代表该容器 2026-12-21 的 C500 GPU 0 + MACA 3.10.1.11 + 已记录哈希的头文件/库；不覆盖 C550/C600U、其他 MACA/mxcc 版本或其他 SKU。

## 相关卡

- 入口：[Runtime API 调用顺序](../guides/runtime-api-overview.md)
- API：[设备管理](../apis/device-management.md) · [内存管理](../apis/memory-management.md) · [Stream](../apis/stream.md) · [Event](../apis/event.md) · [内核启动](../apis/launch.md) · [流回调与错误通知](../apis/stream-callback.md)
- 迁移：[CUDA→MACA 符号对照](../../../kernel/shared/interoperability/cuda-to-maca.md)
- 固定来源：`sources/evidence/runtime-maca-c500-20261221/raw-output.txt`（SHA256 `e6660fc651adcb2b98cccff2a81bf464e13699d279c2467b78f4332ecc476fab`）、`header-signatures.txt`（SHA256 `1f9891995ad93ae45d49c88a0cf8df908b8b71935c7b2dcb8c172b9faedbe70c`）、`sources/observations/obs-c500-runtime-maca-20261221.yaml`；同目录 `README.md` 是辅助复现说明（不作为源原文或技术依据），`runtime_smoke.cpp`、`probe_headers.sh` 是源码/审计脚本。
