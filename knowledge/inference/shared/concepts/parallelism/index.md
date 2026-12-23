# 并行策略（Parallelism）

<!-- BEGIN MANAGED NAVIGATION -->
本主题涵盖模型切分的基础并行方式、上下文与注意力专用并行，以及多种并行组合和拓扑感知调度。

> 状态（含子目录）：稳定版（stable）9 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 模型切分基础

#### 稳定版（stable）
- [张量并行（Tensor Parallelism）](tensor-parallelism.md)
- [流水线并行（Pipeline Parallelism）](pipeline-parallelism.md)
- [专家并行（Expert Parallelism）](expert-parallelism.md)
- [数据并行（Data Parallelism）](data-parallelism.md)

### 上下文与注意力并行

#### 稳定版（stable）
- [预填充上下文并行（Prefill Context Parallelism）](prefill-context-parallelism.md)
- [解码上下文并行（Decode Context Parallelism）](decode-context-parallelism.md)
- [注意力数据并行（Attention Data Parallelism）](attention-data-parallelism.md)

### 并行组合与拓扑感知

#### 稳定版（stable）
- [并行组合（Parallelism Composition）](parallelism-composition.md)
- [拓扑感知并行（Topology-aware Parallelism）](topology-aware-parallelism.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [注意力数据并行（Attention Data Parallelism）](attention-data-parallelism.md) — 在 TP 组内部把注意力按数据并行拆成多个调度组、FFN 仍走 TP：用组内注意力换取更宽的并行，但每步必须同步/重排全局 token。 (`inference/shared/concepts/parallelism/attention-data-parallelism`, stable)
- [数据并行（Data Parallelism）](data-parallelism.md) — 模型已能放进单个副本时，复制完整引擎并分发请求来扩展吞吐；若 EP/MoE 集体通信跨 DP rank，副本间会锁步并按最大 batch 填充。 (`inference/shared/concepts/parallelism/data-parallelism`, stable)
- [解码上下文并行（Decode Context Parallelism）](decode-context-parallelism.md) — decode 每步读取整条 KV，受 HBM 带宽约束；DCP 把 KV 按序列切到多个 rank 以分摊读取，但必须合并注意力输出与 LSE。 (`inference/shared/concepts/parallelism/decode-context-parallelism`, stable)
- [专家并行（Expert Parallelism）](expert-parallelism.md) — MoE 权重按专家分片到 EP rank，token 经 dispatch/combine 去往专家所在 rank；均衡路由与负载分布决定显存、通信与长尾。 (`inference/shared/concepts/parallelism/expert-parallelism`, stable)
- [并行组合（Parallelism Composition）](parallelism-composition.md) — 同一组卡上组合 TP/PP/DP/EP/CP/DPA 时，rank 网格、子组划分与约束必须一致；组合不是各维度收益简单相加。 (`inference/shared/concepts/parallelism/parallelism-composition`, stable)
- [流水线并行（Pipeline Parallelism）](pipeline-parallelism.md) — 按层切分模型到 P 个 stage，用 M 个微批填充流水线；气泡、权重分片与跨 stage 激活传输决定效率。 (`inference/shared/concepts/parallelism/pipeline-parallelism`, stable)
- [预填充上下文并行（Prefill Context Parallelism）](prefill-context-parallelism.md) — 长 prompt 的 prefill 在序列维切给多个 CP rank，降低单 rank 激活/计算峰值与 KV 存储，但总注意力量不变且需交换 KV。 (`inference/shared/concepts/parallelism/prefill-context-parallelism`, stable)
- [张量并行（Tensor Parallelism）](tensor-parallelism.md) — 把每层矩阵按 TP 宽度切到多卡，权重显存与单层计算按 TP 降，但每层引入 all-reduce/all-gather 通信与同步。 (`inference/shared/concepts/parallelism/tensor-parallelism`, stable)
- [拓扑感知并行（Topology-aware Parallelism）](topology-aware-parallelism.md) — 同一并行组合在不同 rank 映射下速度差异很大：把通信密集的 TP/EP 放进快域、把 PP/DP 放到跨节点，需要显式拓扑与映射证据。 (`inference/shared/concepts/parallelism/topology-aware-parallelism`, stable)
<!-- END GENERATED INDEX -->
