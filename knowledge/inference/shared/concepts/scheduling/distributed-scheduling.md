---
type: Concept
title: 分布式调度（Distributed Scheduling）
description: DP/EP/PD 多 rank 调度需分发请求、同步负载/预算并协调集合通信；不均衡会造成锁步填充或通信等待，弹性扩缩还涉及 rank 激活与状态重排。
tags:
- task.design
- task.debugging
- topic.parallelism
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_distributed-scheduling
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] distributed-scheduling
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### distributed-scheduling
- key: sg-dp-controller
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/data_parallel_controller.py#L141-L183
  locator: python/sglang/srt/managers/data_parallel_controller.py:L141-L183
- key: sg-dp-budget
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/data_parallel_controller.py#L105-L152
  locator: python/sglang/srt/managers/data_parallel_controller.py:L105-L152
- key: sg-dp-room
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/data_parallel_controller.py#L821-L839
  locator: python/sglang/srt/managers/data_parallel_controller.py:L821-L839
- key: sg-dp-elastic
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/data_parallel_controller.py#L277-L311
  locator: python/sglang/srt/managers/data_parallel_controller.py:L277-L311
- key: vllm-dp-all2all
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/device_communicators/cuda_communicator.py#L25-L75
  locator: vllm_metax/distributed/device_communicators/cuda_communicator.py:L25-L75
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/distributed-scheduling.md
  locator: knowledge/generic/mechanisms/scheduling/distributed-scheduling.md
aliases:
- mechanism.scheduling.distributed
- DP scheduling
- cross-rank scheduling
- 分布式调度
- DP 负载均衡
- DP/EP 调度
- Distributed Scheduling
- 分布式调度（Distributed Scheduling）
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
  locator: derive_checks.py:check_distributed-scheduling
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_distributed-scheduling
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-dp-controller
  - sg-dp-budget
  - sg-dp-room
  - sg-dp-elastic
  locator: python/sglang/srt/managers/data_parallel_controller.py:L141-L183; python/sglang/srt/managers/data_parallel_controller.py:L105-L152; python/sglang/srt/managers/data_parallel_controller.py:L821-L839
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-dp-all2all
  - pin-audit
  locator: vllm_metax/distributed/device_communicators/cuda_communicator.py:L25-L75
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

- **DP 控制器**：把请求分发给多个 DP worker（各跑本地 scheduler），并跟踪各 rank 负载预算；请求分发不均或 token 长度不均会导致某 step 中最慢 rank 决定锁步时间（若每步集合通信同步）。
- **锁步填充效率**：若一步各 rank token 数为 `t_i`，同步集合通信/padding 到 `max(t_i)`，有效 slot 利用率 `Σt_i / (N·max_i t_i)`。
- 推导算例（与 `derive_checks.py` 一致）：4 rank token `[100,120,80,200]`，Σ=500，`4×200=800`，效率 `0.625`；即使平均 125，也要按 200 同步。负载预算刷新有节流窗口（pin 算术取 20ms），窗口内新请求累积会使预算估计滞后。
- **弹性 EP**：扩缩/恢复时通过 pre-bound rank 激活协调 active ranks 与 pending ep size，涉及通信域重建/状态切换。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang DP controller 通过 ZMQ 向 scheduler workers 分发请求 （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L141-L183`），基于 load snapshot 维护各 DP rank 的负载预算并做投机性增量更新 （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L105-L152`）；PD decode 用 `bootstrap_room` 亲和到 KV owner rank （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L821-L839`）；elastic EP 激活预绑定 DP worker 槽位 （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L277-L311`）。
- **假设 [已核对-源码]**：vLLM-metax 覆盖 DP/EP all2all manager 与 communicator 路径（`cuda_communicator.py`） （vLLM-metax pin，`vllm_metax/distributed/device_communicators/cuda_communicator.py:L25-L75`）；插件未实现 DP 调度器核心（上游 vLLM 负责）。
- **反例（token 平均=耗时平均）**：不同 rank 的请求可能 prefill/decode 构成不同、KV 长度不同、核/量化/缓存命中不同；即使 token 数相同，慢 rank 仍可能拖累同步步。
- **反例（负载预算足够新）**：20ms 刷新窗口相对短步长可能滞后；burst 到达时预算增量估计不准，导致分配不均/需要每步重平衡。
- **反例（弹性扩缩无代价）**：激活新 rank、重建通信组/缓存、迁移/重算 KV、负载再平衡会产生瞬态开销；撤销 rank 时在途请求与状态需处理。
- **未验证边界**：算例是锁步 padding 算术；实际 DP 通信/同步方式、EP collective 后端、overlap 与路由策略决定真实效率；未测 MetaX 集群。

## 机制与数据流

1. 请求进入 DP controller（或 PD prefill/decode 池）：根据负载预算、亲和性（bootstrap_room）等选目标 rank/worker。
2. 各 DP rank 本地 scheduler 组批；若使用同步集合通信（EP/TP/PP），各 rank 步长需对齐，可能出现 padding/等待。
3. 负载反馈：controller 定期刷新 load snapshot 并更新预算；窗口内做增量/猜测；必要时弹性 EP 激活/停用预绑定 rank。
4. 通信：DP/EP all2all manager 与 communicator 选择后端；请求/元数据与 KV（PD 时）在 rank 间传递。
5. 观测：各 rank 负载/队列/token 数、同步等待/padding、预算估计偏差、弹性事件与通信耗时。

## SGLang 实现证据（pin dab23465）

- DP controller 的 ZMQ 分发、负载预算刷新与增量更新 （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L141-L183`） （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L105-L152`）。
- bootstrap_room 的 PD decode rank 亲和逻辑 （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L821-L839`）；elastic EP 激活预绑定槽位 （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L277-L311`）。
- 以上为 pin 源码；未跑多卡 DP/EP 实验。

## vLLM-metax 实现证据（pin 2b99eff7）

- `distributed/device_communicators/cuda_communicator.py` 的 DP/EP all2all manager 覆盖与 communicator 路径 （vLLM-metax pin，`vllm_metax/distributed/device_communicators/cuda_communicator.py:L25-L75`）。
- 上游 vLLM DP/EP 调度与通信核心不在本 pin；不声明其负载均衡策略。

## 配置与对照

- SGLang：DP size/rank、负载预算/刷新参数（源码内）、elastic EP 开关与 rank 绑定、PD 亲和性（bootstrap）；并行组合见 parallelism-composition 卡。
- vLLM-metax：DP/EP all2all manager 覆盖由插件提供；分布式调度配置主要来自上游 vLLM（不在本 pin）。
- 对照：DP 复制模型分担请求；TP/PP/EP 切分单模型计算/专家；EP 集合通信常要求同步步，与 DP 负载均衡耦合。

## 诊断与限制

- 症状：部分 rank 空闲而总吞吐低 → 查请求/负载预算分配、长度不均衡、同步 padding 与路由亲和性。
- 症状：弹性扩缩卡顿/请求失败 → 查 rank 激活/pending ep size、通信组重建与在途状态。
- 限制：不声明 MetaX 上 DP/EP 扩展效率或最优化配置；算例未含真实通信与 backend 细节。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [Continuous Batching](continuous-batching.md)
- [Communication Primitives](../communication/communication-primitives.md)
- [P/D Routing](../routing-control-plane/pd-routing.md)
- [Cache-aware Routing](../routing-control-plane/cache-aware-routing.md)
- [Workload Dimensions](../observability/workload-dimensions.md)
- [Preemption](preemption.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.scheduling.distributed`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/distributed-scheduling.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `scheduling` / `distributed`
- 旧结构化字段（历史）：`domain=scheduling`；`family=distributed-scheduling`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/2dbe8c07744cd5b7531c191a734a613f8b797e65>
- <https://github.com/vllm-project/vllm/commit/a94c3157119e52adacb4d580d4e950983d14e353>
- <https://github.com/vllm-project/vllm/commit/59a6b0411d1817c712728a17fa8c2e0cdb4cf1f9>
- <https://github.com/vllm-project/vllm/commit/24bf1ef10180c6c773ac67ef722877e0f0b4ab22>
- <https://github.com/vllm-project/vllm/commit/51300e32e4821b6e262a04edf4d473c238307ac7>
- <https://github.com/sgl-project/sglang/commit/4ff1296f5ebfd5fc9fe781481c411dc426c3e9b8>
- <https://github.com/sgl-project/sglang/commit/c0248d6f37cce10120feda25b7d384828392e036>
- <https://github.com/sgl-project/sglang/commit/f7b2853ff8b4d2728e4781b45b8c4d7394cd9be9>
- <https://github.com/sgl-project/sglang/commit/cb30d056e3bc1b2f70fa7c00e0844cfe15716d65>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `distributed-scheduling` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-dp-controller`：SGLang `python/sglang/srt/managers/data_parallel_controller.py:L141-L183`（DP controller dispatches requests to scheduler workers over ZMQ）。
- `sg-dp-budget`：SGLang `python/sglang/srt/managers/data_parallel_controller.py:L105-L152`（load budgets per DP rank from load snapshots with speculative increments）。
- `sg-dp-room`：SGLang `python/sglang/srt/managers/data_parallel_controller.py:L821-L839`（bootstrap_room affinity for PD decode）。
- `sg-dp-elastic`：SGLang `python/sglang/srt/managers/data_parallel_controller.py:L277-L311`（elastic EP activates pre-bound DP worker slots）。
- `vllm-dp-all2all`：vLLM-metax `vllm_metax/distributed/device_communicators/cuda_communicator.py:L25-L75`（plugin DP/EP all2all manager override and communicator path）。
