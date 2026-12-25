---
type: Concept
title: 拓扑感知并行（Topology-aware Parallelism）
description: 同一并行组合在不同 rank 映射下速度差异很大：把通信密集的 TP/EP 放进快域、把 PP/DP 放到跨节点，需要显式拓扑与映射证据。
tags:
- task.design
- task.optimization
- topic.parallelism
- topic.hardware
- topic.deployment
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_topology-aware-parallelism
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] topology-aware-parallelism
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### topology-aware-parallelism
- key: sg-parallel-nodes
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/parallel.py#L18-L68
  locator: python/sglang/srt/arg_groups/fields/parallel.py:L18-L68
- key: sg-validation
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/validation_hook.py#L195-L207
  locator: python/sglang/srt/arg_groups/validation_hook.py:L195-L207
- key: vllm-platform-connected
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L216-L230
  locator: vllm_metax/platform.py:L216-L230
- key: vllm-all2all
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/device_communicators/all2all.py#L167-L204
  locator: vllm_metax/distributed/device_communicators/all2all.py:L167-L204
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/topology-aware-parallelism.md
  locator: knowledge/generic/mechanisms/parallelism/topology-aware-parallelism.md
aliases:
- mechanism.parallelism.topology
- Topology-aware Parallelism
- 拓扑感知并行
- Rank Mapping
- rank 映射
- 拓扑感知并行（Topology-aware Parallelism）
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: principle
  kind: doc
  section: 第一性原理与推导
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_topology-aware-parallelism
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_topology-aware-parallelism
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-parallel-nodes
  - sg-validation
  locator: python/sglang/srt/arg_groups/fields/parallel.py:L18-L68; python/sglang/srt/arg_groups/validation_hook.py:L195-L207
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-platform-connected
  - vllm-all2all
  - pin-audit
  locator: vllm_metax/platform.py:L216-L230; vllm_metax/distributed/device_communicators/all2all.py:L167-L204
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

集合通信时间 ≈ `固定延迟 + 体积/有效带宽`，而带宽/延迟取决于 rank 所在硬件域（同卡内/同节点高速链路/跨节点网络）。相同 `N`、相同张量 `S` 的 all-reduce，若拓扑分两级会把跨节点流量限制在较慢链路外、把大部分搬运留在快域。

- 推导算例（与 `derive_checks.py` 一致）：`S=16 MiB`，2 节点×4 rank（总 8 rank）；假设域内 100 GB/s、跨节点 12.5 GB/s（均为假设值）。简化平铺 all-reduce 每 rank 体积 `2×(7/8)×16=28 MiB`，在 12.5 GB/s 下约 `2.3488 ms`。两级模型：跨节点 all-reduce 体积 `2×(1/2)×16=16 MiB`（12.5 GB/s → 约 `1.342 ms`）加两轮域内阶段各 `2×(3/4)×16=24 MiB`（100 GB/s → 约 `0.503 ms`），总计约 `1.8455 ms`，约 `1.273×` 改善。该模型只演示条件，真实集合算法/并发/延迟不同。
- 结论：拓扑感知不是新并行轴，而是“给已有并行维度选择 rank 映射/分组”的优化；必须知道实际互联带宽/延迟与框架是否暴露映射控制。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang pin 暴露手工多机配置 `nnodes`、`node_rank`、`dist_init_addr` 等，并要求 `(tp_size*pp_size) % nnodes == 0`（见 validation）；同时 pin 明确拒绝多节点 `dp_size>1`，建议跨节点用 attention DP （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L18-L68`） （SGLang pin，`python/sglang/srt/arg_groups/validation_hook.py:L195-L207`）。
- **反例（无映射控制/自动假设）**：仅有节点数不等于自动最优映射；若框架按连续 rank 分配而节点内/跨节点拓扑不同，TP 通信可能落到慢链路。需要核对进程 rank 到物理卡/节点的映射与通信域。
- **假设 [已核对-源码]**：vLLM-metax 平台提供 `is_fully_connected` 查询（用于平台层拓扑/连通性判断） （vLLM-metax pin，`vllm_metax/platform.py:L216-L230`）；插件按配置选择 DeepEP high-throughput/low-latency 等 all2all 管理器 （vLLM-metax pin，`vllm_metax/distributed/device_communicators/all2all.py:L167-L204`）。这些接口存在不代表会自动重排 rank 达到最优。
- **反例（小消息/延迟主导）**：当消息小、固定延迟主导时，两级带宽模型收益变小；此时减少 hop/合并次数比换链路更有效。
- **未验证边界**：本卡假设 100/12.5 GB/s 不是任何 MetaX 卡实测；不声明 MetaX 互联拓扑、NVLink 或具体卡型支持；跨节点/多机性能需在目标硬件的实测。

## 机制与数据流

1. 平台/启动层获取设备与节点拓扑（节点内哪些卡共享高速互联、跨节点网络路径），并决定进程 rank 布局。
2. 并行维度映射：通信最频繁/体积最大的维度（通常 TP、EP/all2all）优先留在同一快域；PP 只在相邻层边界传激活，可跨节点；数据并行副本可按请求路由跨节点。
3. 通信后端/算法按拓扑与消息大小选择（ring/tree、NVLS/对称内存、DeepEP 模式等）；部分框架通过环境/配置切换。
4. 运行时观测通信等待/带宽/速率，验证映射是否达到预期；结合 padding/同步与负载均衡调整。

## SGLang 实现证据（pin dab23465）

- 手工多节点字段 `nnodes/node_rank/dist_init_addr` 位于并行字段定义 （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L18-L68`）。
- 校验拒绝多节点 `dp_size>1`，并提示跨节点使用 attention DP；这是一条与拓扑相关的框架约束 （SGLang pin，`python/sglang/srt/arg_groups/validation_hook.py:L195-L207`）。
- 这些是 pin 的配置/约束事实；未提供自动拓扑优化器或 MetaX 拓扑映射表。

## vLLM-metax 实现证据（pin 2b99eff7）

- 平台实现 `is_fully_connected` 连通性查询 （vLLM-metax pin，`vllm_metax/platform.py:L216-L230`）；all2all 管理器按配置在 `MacaAgRsAll2AllManager`/`MacaDeepEPHTAll2AllManager`/`MacaDeepEPLLAll2AllManager` 间选择 （vLLM-metax pin，`vllm_metax/distributed/device_communicators/all2all.py:L167-L204`）。
- 该 pin 不包含上游 vLLM 的 rank 拓扑映射/调度核心；不对其自动映射策略做断言。

## 配置与对照

- SGLang：`nnodes`、`node_rank`、`dist_init_addr`（以及 `tp_size/pp_size/dp_size` 等并行维度）（SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L18-L68`）；启动前确认节点内/跨节点卡序与进程 rank 对应关系。
- vLLM-metax：平台连通性判断与 all2all 后端选择（见 （vLLM-metax pin，`vllm_metax/platform.py:L216-L230`） （vLLM-metax pin，`vllm_metax/distributed/device_communicators/all2all.py:L167-L204`））；需要结合实际部署文档/环境配置确认。
- 经验：先测实际拓扑与带宽/延迟，再决定哪些维度留域内；不要假设“卡号相邻=同一快域”。

## 诊断与限制

- 症状：相同并行参数换节点/换 rank 顺序后性能大幅波动 → 检查 rank 到物理设备映射、跨节点通信域与集合通信等待/带宽。
- 限制：拓扑模型是示意；未测 MetaX 卡互联或跨机性能；不能由本卡推断任何具体 MetaX 拓扑或硬件支持。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.parallelism.topology`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/topology-aware-parallelism.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `parallelism` / `topology`
- 旧结构化字段（历史）：`domain=parallelism`；`family=topology`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/cf0a516f95cf2ad6f63c11980123d288790b7f4f>
- <https://github.com/vllm-project/vllm/commit/ce896d69cc80bfd8393d457629cfbc3a9427979d>
- <https://github.com/vllm-project/vllm/commit/b2f46e785fe1584ecc654e5ef1bdc3fccc2c597a>
- <https://github.com/vllm-project/vllm/commit/0f2f24c8b205b5bf2dadacf1f95f1ad9f7de73e0>
- <https://github.com/vllm-project/vllm/commit/2dbe8c07744cd5b7531c191a734a613f8b797e65>
- <https://github.com/sgl-project/sglang/commit/55c48534874a02fea8b0f3adf4ee218673d4754a>
- <https://github.com/sgl-project/sglang/commit/c7be3e935b5034006cd6ae7977b41e2459b4126c>
- <https://github.com/sgl-project/sglang/commit/7d5696b3a1638a7c980e46ed77eb876faad158a2>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `topology-aware-parallelism` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-parallel-nodes`：SGLang `python/sglang/srt/arg_groups/fields/parallel.py:L18-L68`（manual multi-node config: nnodes, node_rank, dist_init_addr, tp_size）。
- `sg-validation`：SGLang `python/sglang/srt/arg_groups/validation_hook.py:L195-L207`（multi-node DP replicas unsupported in this pin; attention DP across nodes advised）。
- `vllm-platform-connected`：vLLM-metax `vllm_metax/platform.py:L216-L230`（platform connectivity query implementation (wraps pymxsml/topology)）。
- `vllm-all2all`：vLLM-metax `vllm_metax/distributed/device_communicators/all2all.py:L167-L204`（backend-specific all2all managers selected by config/platform）。
