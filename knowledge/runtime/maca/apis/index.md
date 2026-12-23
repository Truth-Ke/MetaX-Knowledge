# Runtime API 参考

<!-- BEGIN MANAGED NAVIGATION -->
本页按任务汇总 MACA Runtime API：每张卡给出头文件签名与行段、参数方向、返回码、最小用法、实机观测边界与失败/反例。

> 状态（含子目录）：稳定版（stable）6 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 设备与内存

#### 稳定版（stable）
- [MACA Runtime 设备管理：Device Attribute 单属性查询与设备属性结构](device-management.md)
- [MACA Runtime 内存分配、拷贝与填充](memory-management.md)

### 流、事件与依赖

#### 稳定版（stable）
- [MACA Runtime Stream 创建、同步与销毁](stream.md)
- [MACA Runtime Event 记录、跨流依赖与计时](event.md)

### 内核启动与回调

#### 稳定版（stable）
- [MACA Runtime 内核启动 API 与参数传递：<<<>>>、mcLaunchKernel 与 mcModuleLaunchKernel](launch.md)
- [MACA Runtime 流回调、异步错误与错误状态边界](stream-callback.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [MACA Runtime 设备管理：Device Attribute 单属性查询与设备属性结构](device-management.md) — mcGetDeviceCount / mcGetDevice / mcSetDevice（线程局部默认设备）、Device Attribute 单属性查询 mcDeviceGetAttribute（单属性值与枚举返回码）与设备属性结构 mcGetDeviceProperties / mcDeviceProp_t（整组字段）的区别；含签名、固定样本、C500 实测（major/minor=10.0 与 torch 8.0 差异）与非法设备反例。 (`runtime/maca/apis/device-management`, stable)
- [MACA Runtime Event 记录、跨流依赖与计时](event.md) — mcEventCreate / mcEventCreateWithFlags / mcEventRecord / mcEventQuery / mcEventSynchronize / mcEventElapsedTime / mcEventDestroy 的签名、flags、C++ 重载、跨流 fork/join、查询文档异常与 C500 smoke 观测。 (`runtime/maca/apis/event`, stable)
- [MACA Runtime 内核启动 API 与参数传递：<<<>>>、mcLaunchKernel 与 mcModuleLaunchKernel](launch.md) — MACA Runtime 内核启动 API 与参数传递：区分 <<<grid,block,shared,stream>>>、mcLaunchKernel（函数地址 + args 数组）与 mcModuleLaunchKernel（模块句柄/函数句柄 + kernelParams/extra）；说明 kernel 参数如何传入内核；含 mcModuleLoad/mcModuleGetFunction/mcFuncGetAttributes、固定样本冲突（头文件告警 kernelParams 未实现 vs 样本传 kernelParams）与 C500 smoke 观测。 (`runtime/maca/apis/launch`, stable)
- [MACA Runtime 内存分配、拷贝与填充](memory-management.md) — mcMalloc/mcFree、mcMallocHost/mcFreeHost、mcMemcpy/mcMemcpyAsync、mcMemset/mcMemsetAsync 与流序 mcMallocAsync/mcFreeAsync/mcMallocFromPoolAsync 的签名、参数单位、返回码、同步/异步条件、固定样本用法与 C500 smoke 边界。 (`runtime/maca/apis/memory-management`, stable)
- [MACA Runtime Stream 创建、同步与销毁](stream.md) — mcStreamCreate / mcStreamCreateWithFlags / mcStreamDestroy / mcStreamQuery / mcStreamSynchronize / mcStreamWaitEvent 的签名、flags（mcStreamDefault、mcStreamNonBlocking）、默认流与 mcStreamPerThread、入队与完成边界、固定样本用法与 C500 smoke 观测。 (`runtime/maca/apis/stream`, stable)
- [MACA Runtime 流回调、异步错误与错误状态边界](stream-callback.md) — mcStreamAddCallback 与 mcLaunchHostFunc 的签名、回调类型、执行顺序与禁用 API 约束；mcGetLastError/mcPeekAtLastError 错误状态与文档中的异步错误提示；并给出 C500 success-path smoke 与未验证边界。 (`runtime/maca/apis/stream-callback`, stable)
<!-- END GENERATED INDEX -->
