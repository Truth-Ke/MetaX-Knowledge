# Runtime 样例

<!-- BEGIN MANAGED NAVIGATION -->
本页收录最小可复查的 Runtime 样例与脱敏输出；每个样例绑定源码哈希、编译命令、环境版本与未覆盖范围。

> 状态（含子目录）：稳定版（stable）1 张 · 草稿（draft）1 张 · 已废弃（deprecated）0 张。

## 主题导航

### 端到端 smoke

#### 稳定版（stable）
- [C500 MACA Runtime 端到端 smoke：设备查询、拷贝、流事件依赖与启动](device-stream-copy-event-smoke.md)

### Runtime 样例

#### 草稿（draft）
- [MACA Runtime 可复习样例：mcGraph 节点图与流捕获、mcrtc 运行时编译、异步拷贝/填充与 profilerScope 作用域](mcgraph-and-mcrtc-runtime-examples.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [C500 MACA Runtime 端到端 smoke：设备查询、拷贝、流事件依赖与启动](device-stream-copy-event-smoke.md) — 可复查的最小 Runtime C++ smoke 与脱敏输出：C500 / MACA 3.10.1.11 / mxcc 1.0.0 (a4e493749b) 上覆盖设备查询、错误状态、mcMalloc/拷贝/填充、两流事件 fork/join、<<<>>> 与 mcLaunchKernel、流回调与主机函数成功路径；记录源码/脚本/头文件哈希、关键观测与未覆盖边界。 (`runtime/maca/examples/device-stream-copy-event-smoke`, stable)
- [MACA Runtime 可复习样例：mcGraph 节点图与流捕获、mcrtc 运行时编译、异步拷贝/填充与 profilerScope 作用域](mcgraph-and-mcrtc-runtime-examples.md) — 从固定 maca-samples@e6de14cc 抽取的最小可复习调用序列：UseGraphApi 显式节点图与 UseStreamCapture 跨流捕获、vectorAdd_mcrtc + Common/mcrtc_helper.h 的 mcrtcCreateProgram/CompileProgram/GetBitcode/mcModuleLoadData/mcModuleGetFunction/mcModuleLaunchKernel、asyncMemcpy/asyncMemset/asyncExec 的流有序拷贝与分配、profilerScope 的 mcProfilerStart/Stop 与 mcProfiler.json 条件、dynamicParallelism 父子 kernel 边界；列出每段的返回码检查、清理与样例缺陷；status draft，源码核验、未上机。 (`runtime/maca/examples/mcgraph-and-mcrtc-runtime-examples`, draft)
<!-- END GENERATED INDEX -->
