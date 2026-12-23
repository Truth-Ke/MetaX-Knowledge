# 调度（Scheduling）

<!-- BEGIN MANAGED NAVIGATION -->
本主题按单引擎批处理、重叠与抢占，再到策略、SLO 与跨副本分布式调度组织。

> 状态（含子目录）：稳定版（stable）7 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 批处理、分块预填、抢占与重叠

#### 稳定版（stable）
- [连续批处理（Continuous Batching）](continuous-batching.md)
- [分块预填充（Chunked Prefill）](chunked-prefill.md)
- [抢占与撤回（Preemption / Retraction）](preemption.md)
- [微批重叠（Microbatch Overlap）](microbatch-overlap.md)

### 调度策略、SLO 与分布式调度

#### 稳定版（stable）
- [调度策略（Scheduling Policies）](scheduling-policies.md)
- [SLO 感知调度（SLO-Aware Scheduling）](slo-aware-scheduling.md)
- [分布式调度（Distributed Scheduling）](distributed-scheduling.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [分块预填充（Chunked Prefill）](chunked-prefill.md) — 把长 prompt 的 prefill 切成固定大小 chunk 分多步执行，以降低单步激活/时延尖峰并允许与 decode 混合；不减少总 attention FLOPs，却增加跨块 KV 读取与调度开销。 (`inference/shared/concepts/scheduling/chunked-prefill`, stable)
- [连续批处理（Continuous Batching）](continuous-batching.md) — 调度器每步动态接纳新请求、移除已完成请求，而非等整批最长请求结束；可显著提高槽位利用率，但需要每步调度、KV 管理与形状/图处理。 (`inference/shared/concepts/scheduling/continuous-batching`, stable)
- [分布式调度（Distributed Scheduling）](distributed-scheduling.md) — DP/EP/PD 多 rank 调度需分发请求、同步负载/预算并协调集合通信；不均衡会造成锁步填充或通信等待，弹性扩缩还涉及 rank 激活与状态重排。 (`inference/shared/concepts/scheduling/distributed-scheduling`, stable)
- [微批重叠（Microbatch Overlap）](microbatch-overlap.md) — 把 batch/序列拆成两块（two-batch overlap / TBO）或让 CPU 调度与 GPU 执行重叠，以隐藏调度/通信；受依赖、拆分导致的注意力/序列边界与同步限制。 (`inference/shared/concepts/scheduling/microbatch-overlap`, stable)
- [抢占与撤回（Preemption / Retraction）](preemption.md) — KV 不足或调度需要时撤回/抢占活跃请求以腾出空间，按长度/优先级选牺牲者；撤回后可重新排队重算或换出（swap），代价取决于 KV 大小、带宽与重算速度。 (`inference/shared/concepts/scheduling/preemption`, stable)
- [调度策略（Scheduling Policies）](scheduling-policies.md) — 队列选择/排序策略（FCFS、LPM、HRRN、SPF、priority、random 等）决定缓存命中、公平性与尾延迟；各有 starvation/head-of-line 等反例。 (`inference/shared/concepts/scheduling/scheduling-policies`, stable)
- [SLO 感知调度（SLO-Aware Scheduling）](slo-aware-scheduling.md) — 以截止时间/延迟目标约束排队与抢占：用 slack、优先级差阈值与延迟/老化为不同请求保 SLO；过载时任何调度都无法满足所有 SLO。 (`inference/shared/concepts/scheduling/slo-aware-scheduling`, stable)
<!-- END GENERATED INDEX -->
