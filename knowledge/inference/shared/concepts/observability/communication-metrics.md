---
type: Concept
title: 通信指标（Communication Metrics）
description: TP/EP 集合通信、DP 同步与 PD KV 传输的字节量、时延与带宽指标：先算体积，再解释等待。
tags:
- task.debugging
- topic.performance
- topic.parallelism
- topic.data_movement
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_communication-metrics
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] communication-metrics
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### communication-metrics
- key: sg-kv-transfer-metrics
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/metrics_collector.py#L625-L690
  locator: python/sglang/srt/observability/metrics_collector.py:L625-L690
- key: sg-transfer-bytes
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/common/conn.py#L2026-L2048
  locator: python/sglang/srt/disaggregation/common/conn.py:L2026-L2048
- key: sg-dp-sync-wait
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/dp_attn.py#L257-L272
  locator: python/sglang/srt/managers/scheduler_components/dp_attn.py:L257-L272
- key: vllm-all2all
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/device_communicators/all2all.py#L18-L58
  locator: vllm_metax/distributed/device_communicators/all2all.py:L18-L58
- key: vllm-pd-metrics-guard
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/pd_proxy.py#L254-L280
  locator: vllm_metax/distributed/pd_proxy.py:L254-L280
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/observability/communication-metrics.md
  locator: knowledge/generic/mechanisms/observability/communication-metrics.md
aliases:
- mechanism.observability.communication
- collective metrics
- KV transfer metrics
- 通信指标
- 网络指标
- 集合通信指标
- Communication Metrics
- 通信指标（Communication Metrics）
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
  locator: derive_checks.py:check_communication-metrics
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_communication-metrics
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-kv-transfer-metrics
  - sg-transfer-bytes
  - sg-dp-sync-wait
  locator: python/sglang/srt/observability/metrics_collector.py:L625-L690; python/sglang/srt/disaggregation/common/conn.py:L2026-L2048; python/sglang/srt/managers/scheduler_components/dp_attn.py:L257-L272
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-all2all
  - vllm-pd-metrics-guard
  - pin-audit
  locator: vllm_metax/distributed/device_communicators/all2all.py:L18-L58; vllm_metax/distributed/pd_proxy.py:L254-L280
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

通信时间近似为 `T ≈ latency_terms + volume / effective_bandwidth`，但 collective 的 volume 取决于算法与拓扑，不等于“张量大小”。

- Ring all-reduce 每 rank 收发量：`2(N-1)/N · S`（先 reduce-scatter 再 all-gather，每阶段 `(N-1)/N·S`）；全系统总跨链路流量 `2(N-1)·S`。推导算例：`N=8, S=16 MiB` 时每 rank `28 MiB`、总计 `224 MiB`；若假设带宽 100 GB/s，仅体积项为 `0.294 ms`（假设值，不是硬件数据）。
- EP token dispatch：若 `T` 个 token、每 token 路由 `top_k` 个专家、hidden 为 `h`、元素 `b` 字节，需搬运的 token 副本总量为 `T·top_k·h·b`。算例：`T=4096, top_k=8, h=7168, bf16` 得 `4096×8×7168×2 = 469,762,048 B = 448 MiB`；在假设 100 GB/s 下约 `4.698 ms`，明显大于同规模的单次 all-reduce 算例——解释了 EP all-to-all 常成为通信主项。
- KV 传输量：`bytes = 传输 KV 索引数 × 每项 KV 长度 × replica factor`；SGLang 在连接层按 `transfer_num_kv_indices * kv_item_lens_sum` 并乘 replica factor 累计 （SGLang pin，`python/sglang/srt/disaggregation/common/conn.py:L2026-L2048`）。

## 适用条件、反例与假设核验

- **反例（体积小但慢）**：小张量 collective 受启动延迟与 hop 数支配，ring 公式的体积项可能远小于固定延迟；此时增大 batch 才能摊薄。
- **反例（体积大但被隐藏）**：microbatch/计算-通信重叠或 DeepEP 异步 dispatch 可让通信不直接暴露在步时光里；仅看通信字节量无法判断是否在关键路径。
- **假设 [已核对-源码]**：SGLang DP attention 的 `MLPSyncBatchInfo` 记录 `all_gather/all_reduce` 等待时间到 `sync_wait_seconds`，说明同步 metric 测的是等待而非理论带宽 （SGLang pin，`python/sglang/srt/managers/scheduler_components/dp_attn.py:L257-L272`）。
- **假设 [已核对-源码]**：SGLang KV 传输指标包含 speed/latency/total_mb 以及 bootstrap/alloc 分项，PD 链路要与这些分项一起看，而不是只看总时延 （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L625-L690`）。
- **未验证边界**：实际带宽/延迟依赖互联、消息大小、算法实现、时钟与并发；本卡假设值不能用于容量或性能承诺。

## 机制与数据流

1. 引擎初始化集合通信组（TP/DP/EP/CP/PP），选择通信后端与 all2all 算法。
2. 每步执行：TP all-reduce/all-gather、EP dispatch/combine、DP MLP sync、PP send/recv 等；通信可与计算重叠。
3. PD 部署额外有 KV 传输（pull/push、bootstrap、alloc、transfer）；传输字节由 KV 索引与每项长度决定。
4. 指标出口：SGLang scheduler metrics collector 导出 KV 传输 histogram 与同步等待时间；网关/代理侧汇总时需区分实例。

## SGLang 实现证据（pin dab23465）

- KV 传输指标定义于 metrics collector：`kv_transfer_speed_gb_s`、`kv_transfer_latency_ms`、`kv_transfer_bootstrap_ms`、`kv_transfer_alloc_ms`、`kv_transfer_total_mb` 等 histogram （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L625-L690`）。
- `common/conn.py` 用 KV 索引数与 `kv_item_lens_sum` 并乘 replica factor 计算 `transfer_total_bytes` （SGLang pin，`python/sglang/srt/disaggregation/common/conn.py:L2026-L2048`）。
- DP attention 批量同步的 `all_gather` 记录 `sync_wait_seconds`（从 `sync_start` 到同步结束） （SGLang pin，`python/sglang/srt/managers/scheduler_components/dp_attn.py:L257-L272`）。
- 以上只证明源码测量点存在，不代表 MetaX 上实测通信速度。

## vLLM-metax 实现证据（pin 2b99eff7）

- 插件在 `cuda_communicator.py` 为 DP/EP all2all 选择 MetaX manager：当 `VLLM_METAX_OPTIMIZED_DP_ALL2ALL` 开启且后端为 `naive`/`allgather_reducescatter` 时替换为 `MacaAgRsAll2AllManager`；DeepEP high/low-latency 也有对应 wrapper （vLLM-metax pin，`vllm_metax/distributed/device_communicators/all2all.py:L18-L58`）。
- PD proxy 的 `/metrics` 不把单个 decoder 指标冒充整池指标，多 decoder 必须按 `decode_index` 抓取 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L254-L280`）；跨实例通信/队列指标不能用单实例值代替。
- 该 pin 不含上游 vLLM 通信调度核心；未对上游 NCCL/MCCL 指标名或算法做断言。

## 配置与对照

- SGLang 侧可观察字段：KV transfer speed/latency/total_mb、DP sync wait、scheduler stage 时间；PD 场景还要看 `num_prefill_bootstrap_queue_reqs`、`decode_transfer_queue_reqs` 等队列指标（见 `SchedulerStats`）。
- vLLM-metax 侧相关开关：`VLLM_METAX_OPTIMIZED_DP_ALL2ALL`（默认 1，envs.py）、`VLLM_METAX_MOONCAKE_EARLY_READY`（PD 发送提前通知）；开启前需确认后端与拓扑兼容。
- 量化通信（如 `--enable-quant-communications` 在 SGLang 中要求 TP>1，见 `fields/schedule.py`/validation）会改变字节量，但精度与收益需单独验证。

## 诊断与限制

- 症状：TP/EP 扩大后 TPOT 上升但 GPU kernel 时间不变 → 先按公式估算体积增幅，再查集合通信等待/带宽与同步次数。
- 症状：PD 首 token 延迟高 → 拆 bootstrap、alloc、transfer 分项与队列等待，不要只看 `kv_transfer_latency_ms` 总量。
- 限制：本卡无拓扑实测数据，不将 100 GB/s 等假设参数外推到任何 MetaX 卡；通信与计算重叠时，字节量不等于墙钟时间。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [Communication Cost Model](../communication/communication-cost.md)
- [KV Handoff](../disaggregation/kv-handoff.md)
- [Expert Parallelism](../parallelism/expert-parallelism.md)
- [Communication/Compute Overlap](../communication/communication-overlap.md)
- [Diagnosis Maps](diagnosis-maps.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.observability.communication`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/observability/communication-metrics.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `observability` / `communication`
- 旧结构化字段（历史）：`domain=observability`；`family=metrics`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/3244a2ebf25d3896c04828b6ce073ef7848ebdc9>
- <https://github.com/vllm-project/vllm/commit/01ab87600e046fe76b259cdae63f7bf444cbea3a>
- <https://github.com/vllm-project/vllm/commit/ae2d1ca96fa2a98f92c775acfe8a154748495a27>
- <https://github.com/vllm-project/vllm/commit/c50901f3b96418c600d4dc20188360cd7a7b1145>
- <https://github.com/sgl-project/sglang/commit/f600866a44240c29453ac8d3ff559ea34d3bd706>
- <https://github.com/sgl-project/sglang/commit/c03deb81751b7872b8895bb932e77b0a243104a9>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `communication-metrics` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-kv-transfer-metrics`：SGLang `python/sglang/srt/observability/metrics_collector.py:L625-L690`（KV transfer speed/latency/total MB histograms）。
- `sg-transfer-bytes`：SGLang `python/sglang/srt/disaggregation/common/conn.py:L2026-L2048`（KV transfer total bytes from indices and item lengths）。
- `sg-dp-sync-wait`：SGLang `python/sglang/srt/managers/scheduler_components/dp_attn.py:L257-L272`（records MLP sync collective wait time）。
- `vllm-all2all`：vLLM-metax `vllm_metax/distributed/device_communicators/all2all.py:L18-L58`（MetaX all-gather/reduce-scatter all-to-all manager）。
- `vllm-pd-metrics-guard`：vLLM-metax `vllm_metax/distributed/pd_proxy.py:L254-L280`（pool metrics scraping boundary）。
