# 推荐配置（Recipes）

<!-- BEGIN MANAGED NAVIGATION -->
配方卡给出可直接对照的部署组合与前置约束；套用前请核对硬件、分支与来源版本。

> 状态（含子目录）：稳定版（stable）4 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 构建与基础部署

#### 稳定版（stable）
- [MACA 从源码构建 wheel（v0522 固定基线）](recipe-build-wheel.md)

### PD 分离与投机部署

#### 稳定版（stable）
- [DSV4.1-Flash W4A8 TP8 + PD 推荐部署（v0522 约束）](recipe-dsv4-w4a8-tp8-pd.md)
- [DSpark 投机 + PD 分离推荐部署（v0522 约束）](recipe-dspark-pd.md)

### 多级缓存部署

#### 稳定版（stable）
- [HiCache + Mooncake SSD 落盘推荐配置（v0522 约束）](recipe-hicache-mooncake.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [MACA 从源码构建 wheel（v0522 固定基线）](recipe-build-wheel.md) — v0522 的 MACA wheel 构建配置：torch==2.14.1、tch 0.24.0、rust 1.92、Rust compat header、AOT/JIT 工具链、镜像算子依赖与版本串。 (`inference/sglang/recipes/recipe-build-wheel`, stable)
- [DSpark 投机 + PD 分离推荐部署（v0522 约束）](recipe-dspark-pd.md) — v0522 的 DSpark+PD 配置：DSV4.1 特性门控、gamma/num-draft-tokens 与 peer draft 对齐、SWA/compress ring 公式、独立词表、online C128 与 HiSparse 边界。 (`inference/sglang/recipes/recipe-dspark-pd`, stable)
- [DSV4.1-Flash W4A8 TP8 + PD 推荐部署（v0522 约束）](recipe-dsv4-w4a8-tp8-pd.md) — v0522 的 DSV4.1 W4A8 TP8+PD 配置：masked DeepGEMM 门控、BF16/INT8 KV 几何、index 默认、DSpark/PD ring、HiCache/Mooncake 与 Engram host table 布局。 (`inference/sglang/recipes/recipe-dsv4-w4a8-tp8-pd`, stable)
- [HiCache + Mooncake SSD 落盘推荐配置（v0522 约束）](recipe-hicache-mooncake.md) — v0522 的 HiCache 主机内存分配、Mooncake SSD 目录隔离与 room TTL、bootstrap timeout、page-first JIT 对齐与 Engram 布局约束。 (`inference/sglang/recipes/recipe-hicache-mooncake`, stable)
<!-- END GENERATED INDEX -->
