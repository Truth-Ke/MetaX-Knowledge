# 可观测性（Observability）

<!-- BEGIN MANAGED NAVIGATION -->
本主题从指标分层采集到归因诊断，帮助把延迟或吞吐异常映射到可观测的机制。

> 状态（含子目录）：稳定版（stable）6 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 指标分层采集

#### 稳定版（stable）
- [端到端指标（End-to-end Metrics）](end-to-end-metrics.md)
- [GPU 与内核指标（GPU and Kernel Metrics）](gpu-kernel-metrics.md)
- [缓存与状态指标（Cache and State Metrics）](cache-state-metrics.md)
- [通信指标（Communication Metrics）](communication-metrics.md)

### 负载维度与诊断归因

#### 稳定版（stable）
- [负载维度（Workload Dimensions）](workload-dimensions.md)
- [诊断地图（Diagnosis Maps）](diagnosis-maps.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [缓存与状态指标（Cache and State Metrics）](cache-state-metrics.md) — 前缀命中率、KV 池占用、驱逐/重算与 speculative/PD 队列指标必须按分母和池语义解读，避免高命中率掩盖高延迟。 (`inference/shared/concepts/observability/cache-state-metrics`, stable)
- [通信指标（Communication Metrics）](communication-metrics.md) — TP/EP 集合通信、DP 同步与 PD KV 传输的字节量、时延与带宽指标：先算体积，再解释等待。 (`inference/shared/concepts/observability/communication-metrics`, stable)
- [诊断地图（Diagnosis Maps）](diagnosis-maps.md) — 把“服务慢”拆成排队、前端、prefill、decode、通信与缓存等可观测阶段，用证据定位而非凭症状猜原因。 (`inference/shared/concepts/observability/diagnosis-maps`, stable)
- [端到端指标（End-to-end Metrics）](end-to-end-metrics.md) — TTFT、ITL、TPOT、E2E 与吞吐/有效吞吐的定义和口径差异：先统一公式，再解释分位数。 (`inference/shared/concepts/observability/end-to-end-metrics`, stable)
- [GPU 与内核指标（GPU and Kernel Metrics）](gpu-kernel-metrics.md) — GPU 利用率、forward occupancy 与 MFU 是三件不同的事：先核对 FLOPs/字节模型与计时窗口，再判断是否算力或访存受限。 (`inference/shared/concepts/observability/gpu-kernel-metrics`, stable)
- [负载维度（Workload Dimensions）](workload-dimensions.md) — 聚合 p99 与平均值会掩盖请求子类：按输入/输出长度、流式、缓存命中、优先级、DP rank 与模型切分才能定位长尾。 (`inference/shared/concepts/observability/workload-dimensions`, stable)
<!-- END GENERATED INDEX -->
