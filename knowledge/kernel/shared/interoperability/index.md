# 迁移与互操作

<!-- BEGIN MANAGED NAVIGATION -->
本页按源技术或硬件代际组织迁移指南与验证要点。

> 状态（含子目录）：稳定版（stable）4 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### CUDA 与 TileLang 迁移到 MACA

#### 稳定版（stable）
- [将 CUDA C++ 内核迁移到 MACA](cuda-to-maca.md)
- [将 TileLang CUDA 内核迁移到 MACA 目标](tilelang-cuda-to-maca.md)

### CUTLASS 迁移与硬件代际升级

#### 稳定版（stable）
- [将 CUTLASS 2.x 内核迁移到 mcTlass](cutlass-to-mctlass.md)
- [C500 到 C550 内核迁移：家族继承与验证计划](c500-to-c550.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [C500 到 C550 内核迁移：家族继承与验证计划](c500-to-c550.md) — C550 是同一 XCORE 1.0 家族的 C500 级迭代升级；C500 级微架构默认值仅可作为 family-inherited 起点，所有 C550 测量结论仍待 C550 主机验证。 (`kernel/shared/interoperability/c500-to-c550`, stable)
- [将 CUDA C++ 内核迁移到 MACA](cuda-to-maca.md) — CUDA 兼容 C++ 能在 MACA 编译，但成功编译不等于移植；需处理 64-lane wave、MACA 内建、64 KiB 共享内存预算与被禁用的 NVIDIA PTX 路径。 (`kernel/shared/interoperability/cuda-to-maca`, stable)
- [将 CUTLASS 2.x 内核迁移到 mcTlass](cutlass-to-mctlass.md) — mcTlass 是 CUTLASS 2.x 派生而非全新模板设计；机械改名很小，危险在架构层——Sm80 只是模板标签、32/64-lane 混合、ldmatrix 与 cp.async 在 MACA 被关闭。 (`kernel/shared/interoperability/cutlass-to-mctlass`, stable)
- [将 TileLang CUDA 内核迁移到 MACA 目标](tilelang-cuda-to-maca.md) — TileLang 在 MACA 上保留同一 Python tile DSL，但 target、64-lane warp、64 KiB 共享内存与 async-copy API 随版本变化；记录已验证 BF16 路径、三版本 API 边界与性能反例。 (`kernel/shared/interoperability/tilelang-cuda-to-maca`, stable)
<!-- END GENERATED INDEX -->
