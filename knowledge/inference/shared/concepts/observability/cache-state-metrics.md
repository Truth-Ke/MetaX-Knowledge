---
type: Concept
title: 缓存与状态指标（Cache and State Metrics）
description: 前缀命中率、KV 池占用、驱逐/重算与 speculative/PD 队列指标必须按分母和池语义解读，避免高命中率掩盖高延迟。
tags:
- task.debugging
- task.validation
- topic.model_serving
- topic.kv_cache
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_cache-state-metrics
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] cache-state-metrics
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### cache-state-metrics
- key: sg-scheduler-stats
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/metrics_collector.py#L78-L150
  locator: python/sglang/srt/observability/metrics_collector.py:L78-L150
- key: sg-cache-window
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/metrics_reporter.py#L63-L97
  locator: python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L63-L97
- key: sg-retract-metrics
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4379-L4401
  locator: python/sglang/srt/managers/scheduler.py:L4379-L4401
- key: vllm-pd-metrics-guard
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/pd_proxy.py#L254-L280
  locator: vllm_metax/distributed/pd_proxy.py:L254-L280
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/observability/cache-state-metrics.md
  locator: knowledge/generic/mechanisms/observability/cache-state-metrics.md
aliases:
- mechanism.observability.cache-state
- KV cache metrics
- prefix cache hit rate
- 缓存指标
- KV 利用率
- retraction metrics
- window token usage
- KV 状态指标
- Cache and State Metrics
- 缓存与状态指标（Cache and State Metrics）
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
  locator: derive_checks.py:check_cache-state-metrics
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_cache-state-metrics
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-scheduler-stats
  - sg-cache-window
  - sg-retract-metrics
  locator: python/sglang/srt/observability/metrics_collector.py:L78-L150; python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L63-L97; python/sglang/srt/managers/scheduler.py:L4379-L4401
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-pd-metrics-guard
  - pin-audit
  locator: vllm_metax/distributed/pd_proxy.py:L254-L280
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

缓存类指标回答两个不同问题：**省了多少计算**（命中 token 数）与**还有多少容量**（KV 池状态）。二者都不能单独代表时延。

- 加权命中率：`hit_rate = Σ hit_tokens / Σ prompt_tokens`，应按 token 加权；对每请求比率取简单平均会被短请求放大。推导算例：请求 1 命中 80/100，请求 2 命中 0/200，则 token 加权命中率 `80/300 = 0.2667`，而逐请求算术平均 `(0.8+0)/2 = 0.4`；绝对节省仅 80 个 prompt token。
- KV 池占用：常用语义是 `used = total - available - evictable`，`usage = used/total`；`token_usage` 在 SGLang 的 `SchedulerStats` 中是 full/SWA/Mamba 多池的最大值，不能当成某一个池的精确占用 （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L78-L150`）。
- 推导算例：池总量 200 块，活跃使用 100 块（另 40 块可驱逐）时，活跃利用率 0.5；但“可驱逐”意味着新请求可能通过驱逐复用，因此 `used/total` 不等于“必须拒绝新请求”的阈值。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 的近期命中率窗口同时累计 `hit_tokens` 与 `total_tokens` 并移除过期样本，输出比值；若总 token 为 0 返回 0 （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L63-L97`）。
- **反例（高命中率≠低 TTFT）**：命中率只说明部分 prompt token 免算；若排队时间高、或未命中部分 prompt 很长、或 chunked prefill 被长请求占满，TTFT 仍可很高。
- **反例（低 KV 使用≠健康）**：`evictable` 缓存页、host/storage 层级、SWA/Mamba 独立池会让“总使用率低”与某个池紧张同时成立；必须看分池指标和 `kv_available/evictable/used` （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L78-L150`）。
- **反例（重算与驱逐）**：重算计数 `num_retracted_reqs` 上升说明 decode 因 KV 满被回退/重排；它与命中率可同时偏高，因为缓存命中发生在 prefill，而重算发生在 decode 容量压力 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L4379-L4401`）。
- **假设 [已核对-源码]**：SGLang 的队列计数结构支持按 priority 拆分（见 workload-dimensions 卡的源码定位）；只看总数会丢失高优先级/低优先级阻塞差异。
- **未验证边界**：本卡不给出任何“命中率阈值=达标”的通用数值；阈值取决于负载、SLO 与未命中 token 长度分布。

## 机制与数据流

1. prefill 请求查 radix/prefix cache，得到 device/host/storage 命中 token 与服务端统计中的 `hit_tokens`。
2. 未命中 token 进入 prefill 计算，并分配 KV 页；decode 每步追加 KV，必要时驱逐可驱逐页或重算/换出。
3. `SchedulerStats` 汇总 running/queue、命中率、分池 token 使用、retraction、speculative accept、PD 队列与 KV 传输等；`SchedulerMetricsCollector` 导出 Prometheus gauge/histogram （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L78-L150`）。
4. 指标窗口（如近期命中率）按时间滑窗聚合，避免单次 batch 波动主导 dashboard （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L63-L97`）。

## SGLang 实现证据（pin dab23465）

- `SchedulerStats` 字段定义：`cache_hit_rate`、`token_usage`/`full_token_usage`/`swa_token_usage`/`mamba_usage`、`kv_available/evictable/used_tokens`、`num_retracted_reqs`、`spec_accept_length/rate`、PD 队列与 `kv_transfer_speed/latency` 等 （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L78-L150`）。
- `_CacheHitRateWindow` 用时间窗口内的 `hit_tokens/total_tokens` 计算近期命中率；过期样本从队首移除，并在窗口无样本时返回 0 （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L63-L97`）。
- decode 内存不足触发 `retract_decode` 后，scheduler 记录 retracted 请求数与输入/输出 token 统计，并重新入队 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L4379-L4401`）。
- 以上是 pin 源码语义；未实际采集指标或验证 MetaX dashboard。

## vLLM-metax 实现证据（pin 2b99eff7）

- 插件不实现引擎级 Prometheus 缓存/KV 指标；在 `pin_catalog.md` 的关键词审计中，`metrics` 仅命中 PD proxy 的 `/metrics` 转发与 `pymxsml` 的 GPM 绑定。
- PD proxy 明确拒绝把单个 decoder 的 `/metrics` 当成整个池的指标：多 decoder 池必须指定 `decode_index` 或逐个抓取 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L254-L280`）。这提示：“聚合面板”不能把不同后端实例的缓存/KV 状态混成一个平均值。
- 该 pin 无上游 vLLM scheduler metrics 源码；不声明上游指标名称或计算式。

## 配置与对照

- SGLang 相关开关：`--enable-metrics`、`--enable-metrics-for-all-schedulers`（DP attention 下让所有 TP rank 分别记录，否则指标可能都落在 TP0；见 `fields/observability.py`）、`--enable-mfu-metrics`、日志/导出开关等。
- 看板建议分三层：请求侧（TTFT/TPOT/E2E）、调度/缓存侧（队列、命中 token、分池 KV、retraction）、执行侧（forward 占用、MFU 估计）。
- 跨实例对比时保持同一窗口、同一 TP/DP 拓扑与同一缓存配置；否则命中率/使用率不可比。

## 诊断与限制

- 排查顺序：先看队列与未命中 token，再看分池 KV 与 retraction，最后看缓存窗口与负载维度切片。
- 限制：指标是观测，不是原因；`cache_hit_rate` 高不能排除排队，`token_usage` 低不能排除某池或 host 层压力；本卡不给阈值/性能结论。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [preemption](../scheduling/preemption.md)
- [Prefix Cache](../kv-cache-state/prefix-cache.md)
- [Paged KV Allocation](../kv-cache-state/paged-kv-allocation.md)
- [Preemption](../scheduling/preemption.md)
- [KV Transfer Connector](../kv-cache-state/kv-transfer-connector.md)
- [End-to-end Metrics](end-to-end-metrics.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.observability.cache-state`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/observability/cache-state-metrics.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `observability` / `cache` / `state`
- 旧结构化字段（历史）：`domain=observability`；`family=metrics`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/2abd97592f947c041ba70329532f0cf62dd8971f>
- <https://github.com/vllm-project/vllm/commit/88afa1101069305974cf9c50319965ecc9107e76>
- <https://github.com/vllm-project/vllm/commit/cabc77cc86586206134a19e3e70aa401ec30b71f>
- <https://github.com/sgl-project/sglang/commit/526af158452c7b9323a14b7fa5016aeb51b49efd>
- <https://github.com/sgl-project/sglang/commit/106bcc12935569d32a3f2a241f4f17cf76fe8a30>
- <https://github.com/sgl-project/sglang/commit/3586b4cef232d829491fa47631d3522900f8ff35>
- <https://github.com/sgl-project/sglang/commit/b12b40dea4bc3e64da304c747947d4f3457a782f>
- <https://github.com/sgl-project/sglang/commit/a480f388b2acbeead991936213b8dfb82c053d66>
- <https://github.com/vllm-project/vllm/commit/41c5dd45b98d5a6facad328a1ce534b9a94763a2>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `cache-state-metrics` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-scheduler-stats`：SGLang `python/sglang/srt/observability/metrics_collector.py:L78-L150`（cache_hit_rate, token_usage, kv_used/available/evictable, num_retracted_reqs）。
- `sg-cache-window`：SGLang `python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L63-L97`（time-windowed token-weighted cache hit rate）。
- `sg-retract-metrics`：SGLang `python/sglang/srt/managers/scheduler.py:L4379-L4401`（retraction count and token counters）。
- `vllm-pd-metrics-guard`：vLLM-metax `vllm_metax/distributed/pd_proxy.py:L254-L280`（proxy refuses to present one decoder's metrics as pool-wide）。
