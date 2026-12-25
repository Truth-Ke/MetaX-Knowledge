---
type: Concept
title: Collective Algorithms
description: 集合通信算法组合：ring/tree/one-shot/two-shot 的轮数、每 rank 字节与消息大小交叉点；SGLang v0522 custom AR v2、MSCCL++ 调优配置与分派条件源码定位。
tags:
- task.design
- topic.parallelism
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-ar-v2-doc
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/device_communicators/custom_all_reduce_v2.py#L1-L22
  locator: python/sglang/srt/distributed/device_communicators/custom_all_reduce_v2.py#L1-L22
  role: primary
- key: sglang-ar-v2-gate
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/device_communicators/custom_all_reduce_v2.py#L349-L359
  locator: python/sglang/srt/distributed/device_communicators/custom_all_reduce_v2.py#L349-L359
  role: primary
- key: sglang-env
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1435-L1442
  locator: python/sglang/srt/environ.py#L1435-L1442
  role: primary
- key: sglang-mscclpp-cfg
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/device_communicators/pymscclpp.py#L20-L90
  locator: python/sglang/srt/distributed/device_communicators/pymscclpp.py#L20-L90
  role: primary
- key: sglang-mscclpp-gate
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/device_communicators/pymscclpp.py#L1139-L1158
  locator: python/sglang/srt/distributed/device_communicators/pymscclpp.py#L1139-L1158
  role: primary
- key: sglang-mscclpp-arg
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L675-L677
  locator: python/sglang/srt/arg_groups/fields/exec_.py#L675-L677
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/communication.py
  role: evidence
  locator: collective_algorithms
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/communication/collective-algorithms.md
  locator: knowledge/generic/mechanisms/communication/collective-algorithms.md
  role: reference
aliases:
- mechanism.communication.collectives
- ring all-reduce
- tree all-reduce
- one-shot
- two-shot
- MSCCL++
- all2all backend
- AgRs
- FlashInfer NVLink one-sided
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: collectives-portfolio-math
  kind: doc
  section: 第一性原理与算法表
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: collective_algorithms
  note: 各算法轮数/字节/内存代价、消息交叉点与分层归约；算例由脚本断言。
- id: collectives-sglang-v2
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-ar-v2-doc
  - sglang-ar-v2-gate
  - sglang-env
  locator: custom_all_reduce_v2.py:1-22,349-359; environ.py:1435
  note: v2 默认启用，具备三算法/三 pull 源与基于对齐/连续/大小门控。
- id: collectives-sglang-mscclpp
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-mscclpp-cfg
  - sglang-mscclpp-gate
  - sglang-mscclpp-arg
  locator: pymscclpp.py:20-90,1139-1158; fields/exec_.py:675
  note: MSCCL++ 算法配置按消息区间/拓扑/dtype 门控，opt-in 启用。
---
## 问题与边界

同一个 all-reduce 在小消息和大消息下的最优算法相反：小消息被启动延迟 \(\alpha\) 与轮数支配，大消息被每 rank 字节数支配。分层拓扑（节点内 NVLink/IPC、节点间 RDMA）还要求每层选不同算法，否则昂贵的跨节点链路会承载冗余流量。本卡比较主要集合通信算法的轮数/字节/内存权衡，并定位 SGLang v0522 中的算法组合与门控；不声明任何真实设备的微基准结果。

## 第一性原理与算法表

对 \(N\) 个 rank、每 rank 消息 \(S\) 字节，环 all-reduce 的每 rank 字节下界为 \(\frac{2(N-1)}{N}S\)。主要算法：

| 算法 | 轮数 | 每 rank 字节（或写量） | 适用区间 |
|---|---|---|---|
| Ring all-reduce | \(2(N-1)\) | \(\frac{2(N-1)}{N}S\) | 大消息、带宽受限 |
| Recursive doubling | \(\log_2 N\) | \(S\log_2 N\) | 小消息、延迟受限 |
| Tree all-reduce | \(2\log_2 N\) | 约 \(2S\)（根处集中） | 延迟/中消息 |
| One-shot | 1 | \((N-1)S\) 写入对等可见空间 | 小 \(N\)、小 \(S\)、全互联 |
| Two-shot | 2 | 每 phase \(\frac{N-1}{N}S\) | 大消息、单核/少轮 |
| 分块/流水 | \(C\) 块 | 总量不变 | 与计算重叠隐藏延迟 |

统一时间下界：\(T\approx\alpha\cdot rounds+bytes/B\)。交叉点由两项相等给出；one-shot 用带宽换轮数（写量 \((N-1)S\)），ring 用轮数换带宽最优。any all-reduce 的字节下界是 \(\frac{2(N-1)}{N}S\)，因此轮数最优与字节最优通常不可兼得。

**分层算法**：节点内用 IPC/NVLink 归约到每节点代表，再把每节点部分结果经最慢的节点间链路做一次较小规模的 all-reduce，最后节点内广播/归约。若不做层次化，跨节点流量会按节点内 rank 数放大。

## 数值算例

取 \(N=8,\alpha=2\text{ us},B=200\text{ GB/s}\)（假设值）：

- 小消息 \(S=4096\) B：ring 14 轮、字节 \(1.75S=7168\) B → 28.04 us；tree 6 轮、约 8192 B → 12.04 us；one-shot 1 轮、写 28672 B → 2.14 us。小消息时减少轮数收益远大于多写字节。
- 大消息 \(S=8\) MiB：ring 101.40 us；two-shot（2 轮、总字节同为 1.75S）77.40 us；tree 95.89 us；one-shot 295.60 us（写量 7S）。大消息时 one-shot 的带宽代价超过省下的延迟。
- one-shot 与 ring 的时间交叉点：\((14-1)\alpha=[(N-1)-\frac{2(N-1)}{N}]S/B\) → \(S^*=967.3\) KiB；低于该值 one-shot 更快，高于该值 ring/two-shot 更快。
- 内存代价：one-shot 需要 \((N-1)S\) 的对等可见/对称缓冲；two-shot 只需约 \(S\) 级缓冲；ring 需要常量级分块缓冲。全互联小规模节点适合 one-shot，跨节点大组更要控制对等可见空间。

以上由 `communication.py::collective_algorithms` 断言核对。

## 机制与实现要点

- **按消息大小/拓扑选择**：把 \((algorithm, world\_size, ipc\_domain, nvls/symmetric\ memory, dtype)\) 与消息大小区间做成表；注册表未覆盖的尺寸/dtype 立即回退，不能假设"有 tuned 实现就总会用上"。
- **存储平面与 kernel 分离**：push/pull 缓冲、对称内存与 CUDA graph 指针表允许在捕获图内重放，而无需每次重新注册。pull 源可以是 eager buffer、图指针表或多播地址。
- **广播/多播**：多播 VMM 地址把一次写送达多个 rank，依赖硬件多播语义与门控；在不支持多播的拓扑上不能直接套用。
- **融合消费**：若归约结果马上送入 RMSNorm/量化/残差加，融合可省一次 HBM 读写；但会改变数值归约顺序（确定性场景需检查）。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- Custom all-reduce v2 使用解耦存储平面（PushPlane/PullPlane/Communicator），支持 `1shot_push`、`1shot_pull`、`2shot_pull` 三种算法及三种 pull 数据源（eager/CUDA-graph 指针表/多播地址）；CUDA graph 输入在捕获后通过 IPC/fabric VMM 映射写入设备指针表供重放解引用：`python/sglang/srt/distributed/device_communicators/custom_all_reduce_v2.py:1-22`。`SGLANG_OPT_USE_CUSTOM_ALL_REDUCE_V2` 默认 True（关闭切回 legacy）：`python/sglang/srt/environ.py:1435`。
- `should_custom_ar` 对 v2 的输入门控要求未禁用、16 字节对齐、弱连续、override 下在 `max_size` 内，否则 `_pick_config` 必须返回配置：`python/sglang/srt/distributed/device_communicators/custom_all_reduce_v2.py:349-359`。
- MSCCL++（opt-in，`--enable-mscclpp`）：`_AlgorithmConfig` 含 `collective`（allreduce/allgather/reducescatter）、`world_sizes`、`ipc_domain_counts`、`message_size_range`、`requires_nvls`、`requires_symmetric_memory` 等约束；调优消息尺寸取 2 的幂（`_TUNING_MESSAGE_SIZES`，从 512 B 到 8 MiB）：`python/sglang/srt/distributed/device_communicators/pymscclpp.py:20-90`；开关字段：`python/sglang/srt/arg_groups/fields/exec_.py:675`。
- `should_mscclpp_allreduce` 还要求 SUM 约简、弱连续、支持的世界大小、配置支持该 dtype，且不处于分段 CUDA graph/compile warmup：`python/sglang/srt/distributed/device_communicators/pymscclpp.py:1139-1158`。

## 失效模式与反例

- **调优算法未命中**：先查消息大小区间、dtype、world size 与拓扑约束表，而不是改算法代码；未注册组合会回退到通用后端。
- **one-shot 挂起**：检查对端缓冲是否全部注册、phase 计数器是否复位；one-shot 缺少接收侧集合来界定等待。
- **分层无收益**：确认节点内流量真的走本地链路、跨节点只传每节点部分结果；若跨节点仍按每 rank 发送则层次化失效。
- **小消息选 ring**：轮数 \(2(N-1)\) 的延迟帽子主导；应选 one-shot/tree 或融合内核，除非受对称内存容量限制。
- **数值不一致**：不同算法改变浮点归约顺序；确定性/可复现要求下需固定算法或使用确定性模式。

## 未验证项与限制

所有时间数字均为假设参数推导，未在真实 GPU/互联上运行微基准；pcie_ipc_ar 源码头注释中的厂商/单机对比数字未在本卡引用或外推。不同版本中实现类名与开关可能变化，引用固定在 `dab23465`。

## 相关概念

- [Communication Primitives](communication-primitives.md)
- [Interconnect and Network](interconnect-network.md)
- [Communication/Compute Overlap](communication-overlap.md)
- [Communication Metrics](../observability/communication-metrics.md)
- [Pipeline Parallelism](../parallelism/pipeline-parallelism.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.communication.collectives`（`knowledge/generic/mechanisms/communication/collective-algorithms.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
