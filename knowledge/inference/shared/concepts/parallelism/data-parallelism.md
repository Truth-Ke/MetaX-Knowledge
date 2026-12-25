---
type: Concept
title: 数据并行（Data Parallelism）
description: 模型已能放进单个副本时，复制完整引擎并分发请求来扩展吞吐；若 EP/MoE 集体通信跨 DP rank，副本间会锁步并按最大 batch 填充。
tags:
- task.design
- task.optimization
- topic.parallelism
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_data-parallelism
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] data-parallelism
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### data-parallelism
- key: sg-dp-budget
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/data_parallel_controller.py#L105-L157
  locator: python/sglang/srt/managers/data_parallel_controller.py:L105-L157
- key: sg-dp-refresh
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/data_parallel_controller.py#L317-L343
  locator: python/sglang/srt/managers/data_parallel_controller.py:L317-L343
- key: sg-dp-room
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/data_parallel_controller.py#L821-L841
  locator: python/sglang/srt/managers/data_parallel_controller.py:L821-L841
- key: vllm-dp-all2all
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/device_communicators/cuda_communicator.py#L25-L82
  locator: vllm_metax/distributed/device_communicators/cuda_communicator.py:L25-L82
- key: vllm-dp-env
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/envs.py#L66-L75
  locator: vllm_metax/envs.py:L66-L75
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/data-parallelism.md
  locator: knowledge/generic/mechanisms/parallelism/data-parallelism.md
aliases:
- mechanism.parallelism.dp
- DP
- Data Parallelism
- 数据并行
- DP 数据并行
- 数据并行（Data Parallelism）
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
  locator: derive_checks.py:check_data-parallelism
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_data-parallelism
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-dp-budget
  - sg-dp-refresh
  - sg-dp-room
  locator: python/sglang/srt/managers/data_parallel_controller.py:L105-L157; python/sglang/srt/managers/data_parallel_controller.py:L317-L343; python/sglang/srt/managers/data_parallel_controller.py:L821-L841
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
  - vllm-dp-env
  - pin-audit
  locator: vllm_metax/distributed/device_communicators/cuda_communicator.py:L25-L82; vllm_metax/envs.py:L66-L75
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

`N` 个独立副本各自持有权重、scheduler 与 KV 池，请求级并行使聚合吞吐约 `N·λ`（λ 为单副本可持续速率），前提是路由均衡且副本之间无需同步。

- 内存：权重与 KV 池按副本复制，聚合 KV 容量 `N×`，但单请求可用容量不变；每副本冷启动/前缀缓存互不共享。
- 推导算例（与 `derive_checks.py` 一致）：4 个副本单副本 `λ=20 req/s` 时独立聚合 `80 req/s`；若因 MoE/EP 集体通信或全局锁步要求各 rank 每步 token 数对齐，各 rank token `[100,120,80,200]` 会 padding 到 `4×200=800` 槽位，实际有用 `500`，利用率 `62.5%`，填充浪费 `37.5%`。
- 路由：把请求发到最短队列/最低负载副本可降低排队，但缓存感知路由与负载均衡可能冲突（见 cache-aware-routing）。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `DPBudget` 为每个 DP rank 维护 `total_requests/total_tokens`，按最小负载选 rank 并在 dispatch 时“预加一”做投机预算；`refresh_load_budget` 从共享内存快照刷新且最多每 20ms 一次，避免突发请求时反复重置预算导致全部落在一个 rank （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L105-L157`） （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L317-L343`）。
- **假设 [已核对-源码]**：PD 分离场景下，decode 请求必须回到持有其 KV 的 DP rank；SGLang `follow_bootstrap_room_scheduler` 用 `bootstrap_room % len(workers)` 选择目标 rank （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L821-L841`）。若丢失该亲和性，decode 可能读不到 KV。
- **反例（独立副本假设失效）**：MoE/EP 模型的 EP 组可能跨 DP rank（见 expert-parallelism 与 parallelism-composition），此时所有 DP rank 必须进入相同 collective，单个慢副本/不平衡 token 会拖慢全部；即使 dense 模型，若使用跨副本共享前缀缓存或外部 KV 路由，也不完全独立。
- **反例（冷缓存放大）**：负载感知路由把请求在副本间搬动后，新副本前缀缓存未命中；如果服务以长共享前缀为主，吞吐可能不升反降。
- **未验证边界**：本卡不给 MetaX 上 DP 扩展效率；EP 锁步与填充的实际代价取决于通信后端、拓扑与批次分布。

## 机制与数据流

1. 启动 N 个引擎副本（各自完整模型/TP/PP 配置、scheduler、KV 池与采样器）。
2. 前端/DP controller 接收已 tokenize 请求，按 RR/least-load/load-budget/PD 亲和规则选副本并转发。
3. 副本独立调度执行；若内部使用 EP 等跨 rank 集体通信，副本间需同步步调/全局 batch 元数据。
4. 负载快照、队列与缓存统计回传，用于后续路由与扩缩容决策；外部代理还可按实例采集指标。

## SGLang 实现证据（pin dab23465）

- `DPBudget.dispatch` 支持按 `total_requests` 或 `total_tokens`（带 requests 作为 tie-break）选 rank，并投机递增计数器 （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L105-L157`）。
- `refresh_load_budget` 以 20ms 节流读取共享内存 load snapshot；源码注释解释未限流时突发请求会反复把预算重置为陈旧值、使整个突发落到同一 rank （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L317-L343`）。
- `follow_bootstrap_room_scheduler` 对 PD decode 用 `bootstrap_room % len(workers)` 强亲和，缺少 room 会断言失败 （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L821-L841`）。
- 这些是 SGLang 0.5.22 fork 内 DP controller 行为；未运行多副本。

## vLLM-metax 实现证据（pin 2b99eff7）

- 插件 `MacaCommunicator` 在 `use_all2all` 且 `VLLM_METAX_OPTIMIZED_DP_ALL2ALL` 开启时，把 naive/allgather_reducescatter 后端替换为 `MacaAgRsAll2AllManager`，并为 DeepEP high/low-latency 替换对应 manager （vLLM-metax pin，`vllm_metax/distributed/device_communicators/cuda_communicator.py:L25-L82`）。
- `VLLM_METAX_OPTIMIZED_DP_ALL2ALL` 默认 1，环境变量注释为 “enable combine allreduce all2all” （vLLM-metax pin，`vllm_metax/envs.py:L66-L75`）；这只说明插件通信路径的选择，不证明任何 MetaX 硬件扩展效率。
- 该 pin 无上游 vLLM DP engine/coordinator 实现，因此不声明上游 `data_parallel_size` 调度细节。

## 配置与对照

- SGLang 侧可观察/调节：DP controller 负载方法选取（`total_requests`/`total_tokens`/`follow_bootstrap_room` 等分支见 `DPBudget` 与 `follow_bootstrap_room_scheduler`）（SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L105-L157`） （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L821-L841`）；PD 场景需保持 bootstrap 亲和。
- vLLM-metax 侧：`VLLM_METAX_OPTIMIZED_DP_ALL2ALL`（默认 1）影响 DP/EP all2all manager 选择，复杂拓扑开关前需确认后端兼容 （vLLM-metax pin，`vllm_metax/envs.py:L66-L75`）。
- 对照：普通 DP 复制模型与 scheduler；DPA 在 TP 内拆注意力 scheduler；EP 切分专家权重；不要把三者都称为“数据并行”。

## 诊断与限制

- 症状：副本负载不均 → 检查路由策略、20ms 刷新窗口、突发长度与 per-rank 队列；PD 解码错位 → 检查 bootstrap_room 亲和。
- 症状：吞吐不随副本数线性增长 → 检查是否有跨副本锁步/EP 填充、共享前缀缓存冷启动、或下游存储/网络瓶颈。
- 限制：不声明 DP 线性扩展或 MetaX 实测吞吐；62.5% 效率是算术示例。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.parallelism.dp`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/data-parallelism.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `parallelism` / `dp`
- 旧结构化字段（历史）：`domain=parallelism`；`family=data-parallel`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/3e472d882a6071813bf6e683f5b9269e0d1d9678>
- <https://github.com/vllm-project/vllm/commit/a94c3157119e52adacb4d580d4e950983d14e353>
- <https://github.com/vllm-project/vllm/commit/039ea82660621a9668c7d7e81c7144b6f2f75011>
- <https://github.com/vllm-project/vllm/commit/0335316a9ba245e5e82a20ef1b53ba3da108afd5>
- <https://github.com/vllm-project/vllm/commit/2dbe8c07744cd5b7531c191a734a613f8b797e65>
- <https://github.com/sgl-project/sglang/commit/0463f7fb52f06dcae2b10b7ca2a18a86ac135f96>
- <https://github.com/sgl-project/sglang/commit/cbff7ad985a7ea6b532814e09e09934b186233d2>
- <https://github.com/sgl-project/sglang/commit/4ff1296f5ebfd5fc9fe781481c411dc426c3e9b8>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `data-parallelism` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-dp-budget`：SGLang `python/sglang/srt/managers/data_parallel_controller.py:L105-L157`（speculative load budget for total_requests/total_tokens）。
- `sg-dp-refresh`：SGLang `python/sglang/srt/managers/data_parallel_controller.py:L317-L343`（refresh throttled to 20ms from shared-memory load snapshots）。
- `sg-dp-room`：SGLang `python/sglang/srt/managers/data_parallel_controller.py:L821-L841`（PD decode routes by bootstrap_room % len(workers)）。
- `vllm-dp-all2all`：vLLM-metax `vllm_metax/distributed/device_communicators/cuda_communicator.py:L25-L82`（plugin overrides DP/EP all2all manager and all_gather paths）。
- `vllm-dp-env`：vLLM-metax `vllm_metax/envs.py:L66-L75`（env toggle for optimized DP combine/allreduce all2all）。
