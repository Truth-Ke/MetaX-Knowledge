# 跨技术共享内核知识

<!-- BEGIN MANAGED NAVIGATION -->
本目录收录不依赖单一技术实现的内核知识：按编程指南、算子参考、优化方法、排障手册、迁移互操作和可运行样例组织。

> 状态（含子目录）：稳定版（stable）144 张 · 草稿（draft）62 张 · 已废弃（deprecated）0 张。

## 主题导航

### 编程与工具指南

- [编程与工具指南](guides/index.md) — mxcc 编译器、MACA C++ 与 builtin、环境/版本证据、独立单测与验收方法、mcTlass、mcTriton、TileLang、Profiler 原生工具与 trace-report 采集配置、C500 瓶颈诊断与报告解读、微基准指南（共 55 张：稳定版 43 · 草稿 12）

### 算子参考

- [算子参考](operators/index.md) — GEMM、注意力、KV Cache、MoE、归一化、量化、采样与布局类算子契约（共 32 张：稳定版 20 · 草稿 12）

### 优化方法

- [优化方法](optimizations/index.md) — 决策模型、GEMM shape 特征、流水线、共享内存与占用率、访存向量化、融合、调度负载均衡、归约与坐标解码/行归一化模式（共 73 张：稳定版 38 · 草稿 35）

### 排障手册

- [排障手册](runbooks/index.md) — 按启动门控、正确性与性能症状归类的 MACA 内核排障入口，含 hang/运行日志诊断、profiling 瓶颈分诊、trace-report 错误码族与常见问题、GEMM shape/trace 门（共 34 张：稳定版 32 · 草稿 2）

### 迁移与互操作

- [迁移与互操作](interoperability/index.md) — CUDA/TileLang 到 MACA、CUTLASS 到 mcTlass 以及 C500 到 C550 迁移（共 4 张：稳定版 4）

### 可运行样例与模板

- [算子样例与模板](examples/index.md) — 算子原型选型，以及注意力、MoE、GEMM 与逐元素算子模板（共 7 张：稳定版 7）

### 核心概念与执行模型

- [共享内核概念](concepts/index.md) — Wave-64 执行模型、PEU 子组、GVM/BSM/WSM/LDS_TRANS 通路与 Slot-2 约束概念（共 1 张：草稿 1）
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- [concepts](concepts/index.md)
- [examples](examples/index.md)
- [guides](guides/index.md)
- [interoperability](interoperability/index.md)
- [operators](operators/index.md)
- [optimizations](optimizations/index.md)
- [runbooks](runbooks/index.md)

## 直属知识卡

- （无）
<!-- END GENERATED INDEX -->
