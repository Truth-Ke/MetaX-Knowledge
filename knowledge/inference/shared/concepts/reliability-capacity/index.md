# 可靠性与容量（Reliability & Capacity）

<!-- BEGIN MANAGED NAVIGATION -->
本主题覆盖过载保护、资源与副本规划以及分布式故障恢复概念。

> 状态（含子目录）：稳定版（stable）3 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 准入与背压

#### 稳定版（stable）
- [准入与背压（Admission and Backpressure）](admission-backpressure.md)

### 容量规划与故障恢复

#### 稳定版（stable）
- [容量规划（Capacity Planning）](capacity-planning.md)
- [故障恢复（Failure Recovery）](failure-recovery.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [准入与背压（Admission and Backpressure）](admission-backpressure.md) — 引擎在 running/queued 限制、prefill token 预留与 KV 压力下通过排队、拒绝或撤回（retraction）施加背压；拥塞时线性增长的不是吞吐而是排队等待。 (`inference/shared/concepts/reliability-capacity/admission-backpressure`, stable)
- [容量规划（Capacity Planning）](capacity-planning.md) — 用负载×服务时间估副本/资源，再按内存预算与 PD 比例核对；需要留 headroom 并区分排队模型假设与实测校准。 (`inference/shared/concepts/reliability-capacity/capacity-planning`, stable)
- [故障恢复（Failure Recovery）](failure-recovery.md) — 可用性由 MTBF/MTTR、检测与重启/加载/预热时间及 KV 丢失后的重算决定；PD/EP 等分布式路径的恢复语义各不相同。 (`inference/shared/concepts/reliability-capacity/failure-recovery`, stable)
<!-- END GENERATED INDEX -->
