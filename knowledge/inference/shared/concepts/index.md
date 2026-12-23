# 推理核心概念

<!-- BEGIN MANAGED NAVIGATION -->
本页先给出推理基础指标与请求阶段概念，再把机制主题卡按主题目录聚合为请求调度、服务形态、并行通信、计算执行与显存状态等入口。进入子目录后可继续按主题分组浏览。

> 状态（含子目录）：稳定版（stable）117 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 指标、Roofline 与通信代价

#### 稳定版（stable）
- [Latency, Throughput, Goodput](latency-throughput-goodput.md)
- [Roofline 与算术强度（Roofline and Arithmetic Intensity）](roofline-and-arithmetic-intensity.md)
- [Communication Cost](communication-cost.md)

### 请求阶段与显存层次

#### 稳定版（stable）
- [Inference Request Lifecycle](inference-request-lifecycle.md)
- [预填充与解码（Prefill vs Decode）](prefill-vs-decode.md)
- [Memory Hierarchy](memory-hierarchy.md)

### 请求入口、调度与可观测性

- [请求前端（Request Frontend）](request-frontend/index.md) — 聊天模板与分词、多模态预处理、CPU 调度路径与后处理解析（共 4 张：稳定版 4）
- [调度（Scheduling）](scheduling/index.md) — 连续批处理、分块预填、抢占、微批重叠、调度策略、SLO 与分布式调度（共 7 张：稳定版 7）
- [路由与控制面（Routing）](routing-control-plane/index.md) — 请求路由、缓存感知、语义路由、准入控制与 P/D 路由（共 5 张：稳定版 5）
- [可观测性（Observability）](observability/index.md) — 端到端、GPU 内核、缓存与通信指标，以及负载维度和诊断图（共 6 张：稳定版 6）
- [可靠性与容量（Reliability & Capacity）](reliability-capacity/index.md) — 准入背压、容量规划与故障恢复（共 3 张：稳定版 3）

### 服务形态与输入处理

- [适配器服务（Adapter Serving）](adapter-serving/index.md) — 多租户 LoRA 适配器的显存、并行、批处理与隔离（共 4 张：稳定版 4）
- [输入削减与相近优化](input-reduction-adjacent/index.md) — 输入缩减、语义缓存与模型级联（共 3 张：稳定版 3）
- [多模态（Multimodal）](multimodal/index.md) — 多模态运行时与视觉、视频、音频服务处理路径（共 4 张：稳定版 4）
- [池化与重排（Pooling & Reranking）](pooling-reranking/index.md) — 非生成式嵌入、分类、打分与重排模型的服务与池化语义（共 2 张：稳定版 2）
- [采样与结构化输出](sampling-structured-output/index.md) — 采样策略与受约束结构化输出（共 2 张：稳定版 2）

### 并行、通信与解耦部署

- [并行策略（Parallelism）](parallelism/index.md) — TP/PP/DP/EP、上下文与注意力并行，以及组合与拓扑感知（共 9 张：稳定版 9）
- [通信（Communication）](communication/index.md) — 集合通信原语、算法、互连网络、代价模型与计算重叠（共 5 张：稳定版 5）
- [解耦部署（Disaggregation）](disaggregation/index.md) — P/D 分离、KV 交接、多轮与多阶段服务及其他解耦形态（共 8 张：稳定版 8）

### 计算算子与执行优化

- [注意力（Attention）](attention/index.md) — 注意力算法、架构、内核族、后端分派与数据布局（共 5 张：稳定版 5）
- [MoE 专家混合（MoE）](moe/index.md) — 路由选择、Token 分派、专家计算、合并、流水线与负载均衡（共 6 张：稳定版 6）
- [量化（Quantization）](quantization/index.md) — 权重与激活量化、量化计算、运行时兼容与数值质量（共 5 张：稳定版 5）
- [GPU 内核与访存（Kernel & GPU）](kernel-gpu/index.md) — GEMM/GEMV、内核分派、融合、访存模式、运行时小内核与上游融合/重叠家族速查（共 6 张：稳定版 6）
- [图编译与捕获（Graph Compile）](graph-compile/index.md) — CUDA Graph 捕获、运行时图管理、torch.compile 路径、上游编译期融合 pass 与 PyTorch 自定义算子契约（共 5 张：稳定版 5）
- [投机解码（Speculative Decoding）](speculative-decoding/index.md) — 草稿方法、验证接受、运行时集成与自适应投机（共 4 张：稳定版 4）

### 内存、KV Cache 与权重管理

- [KV Cache 与状态管理](kv-cache-state/index.md) — KV 生命周期、分页分配、前缀缓存、量化布局、混合状态与卸载传输（共 10 张：稳定版 10）
- [权重与显存管理](weight-memory/index.md) — GPU 显存规划、权重加载以及驻留与卸载（共 3 张：稳定版 3）

### 自动发现的子主题

- [dynamic-chunk-sizing](dynamic-chunk-sizing/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
- [ep-dispatch-chunking](ep-dispatch-chunking/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
- [logit-penalties](logit-penalties/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
- [radix-eviction](radix-eviction/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
- [streaming-usage-accounting](streaming-usage-accounting/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- [adapter-serving](adapter-serving/index.md)
- [attention](attention/index.md)
- [communication](communication/index.md)
- [disaggregation](disaggregation/index.md)
- [dynamic-chunk-sizing](dynamic-chunk-sizing/index.md)
- [ep-dispatch-chunking](ep-dispatch-chunking/index.md)
- [graph-compile](graph-compile/index.md)
- [input-reduction-adjacent](input-reduction-adjacent/index.md)
- [kernel-gpu](kernel-gpu/index.md)
- [kv-cache-state](kv-cache-state/index.md)
- [logit-penalties](logit-penalties/index.md)
- [moe](moe/index.md)
- [multimodal](multimodal/index.md)
- [observability](observability/index.md)
- [parallelism](parallelism/index.md)
- [pooling-reranking](pooling-reranking/index.md)
- [quantization](quantization/index.md)
- [radix-eviction](radix-eviction/index.md)
- [reliability-capacity](reliability-capacity/index.md)
- [request-frontend](request-frontend/index.md)
- [routing-control-plane](routing-control-plane/index.md)
- [sampling-structured-output](sampling-structured-output/index.md)
- [scheduling](scheduling/index.md)
- [speculative-decoding](speculative-decoding/index.md)
- [streaming-usage-accounting](streaming-usage-accounting/index.md)
- [weight-memory](weight-memory/index.md)

## 直属知识卡

- [Communication Cost](communication-cost.md) — 通信代价基础：集合通信延迟/字节项、环 all-reduce 与消息大小交叉点、Little 定律与 TP 扩展的临界路径；附 SGLang v0522 all-reduce 分派条件源码定位。 (`inference/shared/concepts/communication-cost`, stable)
- [Inference Request Lifecycle](inference-request-lifecycle.md) — 推理请求从入口到流式输出的端到端生命周期：延迟可加分解、Little 定律、进程边界所有权不变量，以及 SGLang v0522 的入口/分词/调度/反分词源码定位与诊断边界。 (`inference/shared/concepts/inference-request-lifecycle`, stable)
- [Latency, Throughput, Goodput](latency-throughput-goodput.md) — 延迟、吞吐与 goodput 的定义、Little 定律与排队关系、goodput 拐点机制，以及 SGLang v0522 计时/压测指标的源码边界（指出该固定提交无独立 goodput.py）。 (`inference/shared/concepts/latency-throughput-goodput`, stable)
- [Memory Hierarchy](memory-hierarchy.md) — 推理显存层级、KV/权重容量恒等式、页分配碎片与带宽/恢复重算边界；附 SGLang v0522 池容量计算与统一混合池开关的源码定位。 (`inference/shared/concepts/memory-hierarchy`, stable)
- [预填充与解码（Prefill vs Decode）](prefill-vs-decode.md) — prefill 并行处理整段 prompt、偏计算/长序列注意力；decode 每步每请求 1 token、反复读权重与 KV、偏内存带宽，二者混合会相互干扰。 (`inference/shared/concepts/prefill-vs-decode`, stable)
- [Roofline 与算术强度（Roofline and Arithmetic Intensity）](roofline-and-arithmetic-intensity.md) — 用 FLOPs/字节的算术强度对照硬件峰值算力与带宽的脊点，判断算子/阶段受计算还是访存限制；真实结论依赖经核验的硬件参数与完整流量计数。 (`inference/shared/concepts/roofline-and-arithmetic-intensity`, stable)
<!-- END GENERATED INDEX -->
