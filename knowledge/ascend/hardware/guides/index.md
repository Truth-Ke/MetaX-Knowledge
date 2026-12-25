# 指南

<!-- BEGIN MANAGED NAVIGATION -->
本目录尚未在导航注册表中登记，以下条目由生成器按卡片元数据自动汇总；可在 `governance/registries/navigation.yaml` 补充中文标题、导语与主题分组。

> 状态（含子目录）：稳定版（stable）0 张 · 草稿（draft）2 张 · 已废弃（deprecated）0 张。

## 主题导航

### 目录直属卡片

#### 草稿（draft）
- [昇腾性能归因、msprof 流水指标与算子接口检查（CANN 9.0.0/9.2.0 历史参考）](ascend-profiling-and-pmu-tooling.md)
- [DaVinci 架构、Ascend 910B2 片上容量、UB/工作区生命周期与全局地址边界（CANN 9.0.0–9.2 历史参考）](davinci-architecture-and-memory.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [昇腾性能归因、msprof 流水指标与算子接口检查（CANN 9.0.0/9.2.0 历史参考）](ascend-profiling-and-pmu-tooling.md) — 汇总 Ascend 910B2 性能归因与计时、CANN 9.0.0 msprof 任务/流水指标可见性、算子插件注册到执行的检查顺序、fused_infer_attention_score 新增参数兼容性、分派阈值邻点试验与同步审计召回/误报统计方法及离线核对例；全部为 reference_only 历史资料，未在当前目标机独立复验。 (`ascend/hardware/guides/ascend-profiling-and-pmu-tooling`, draft)
- [DaVinci 架构、Ascend 910B2 片上容量、UB/工作区生命周期与全局地址边界（CANN 9.0.0–9.2 历史参考）](davinci-architecture-and-memory.md) — 整理 Ascend 910B2 DaVinci 平台硬指标（24 Cube/48 Vector、1.8 GHz、16×16×16 MAC、HBM 64 GiB、L2 192 MiB、L0A/L0B 64 KiB、L0C 128 KiB、L1 512 KiB、UB 196608 B、L1→L0 512/256 B/cycle、L0C→UB 256 B/cycle）及 cann-memory/cann-address/cann-platform 的 UB 记账、资源寿命、乘法溢出与平台能力/构建边界，含 129 元素 544 B 槽位与 65536×65536 FP16 地址溢出等离线核对；全部 reference_only 历史资料，未在目标机独立复验。 (`ascend/hardware/guides/davinci-architecture-and-memory`, draft)
<!-- END GENERATED INDEX -->
