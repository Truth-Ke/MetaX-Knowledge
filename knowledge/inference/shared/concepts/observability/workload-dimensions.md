---
type: Concept
title: 负载维度（Workload Dimensions）
description: 聚合 p99 与平均值会掩盖请求子类：按输入/输出长度、流式、缓存命中、优先级、DP rank 与模型切分才能定位长尾。
tags:
- task.debugging
- task.validation
- topic.performance
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_workload-dimensions
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] workload-dimensions
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### workload-dimensions
- key: sg-load-snapshot
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/load_snapshot.py#L190-L237
  locator: python/sglang/srt/managers/load_snapshot.py:L190-L237
- key: sg-token-buckets
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/metrics_collector.py#L1841-L1868
  locator: python/sglang/srt/observability/metrics_collector.py:L1841-L1868
- key: sg-queue-count
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/metrics_collector.py#L58-L82
  locator: python/sglang/srt/observability/metrics_collector.py:L58-L82
- key: sg-obsv-extra
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/observability.py#L88-L120
  locator: python/sglang/srt/arg_groups/fields/observability.py:L88-L120
- key: vllm-pd-metrics-guard
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/pd_proxy.py#L254-L280
  locator: vllm_metax/distributed/pd_proxy.py:L254-L280
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/observability/workload-dimensions.md
  locator: knowledge/generic/mechanisms/observability/workload-dimensions.md
aliases:
- mechanism.observability.workload
- metric labels
- workload slicing
- 负载维度
- 请求分布
- 请求切片
- Workload Dimensions
- 负载维度（Workload Dimensions）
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
  locator: derive_checks.py:check_workload-dimensions
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_workload-dimensions
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-load-snapshot
  - sg-token-buckets
  - sg-queue-count
  - sg-obsv-extra
  locator: python/sglang/srt/managers/load_snapshot.py:L190-L237; python/sglang/srt/observability/metrics_collector.py:L1841-L1868; python/sglang/srt/observability/metrics_collector.py:L58-L82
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

延迟分布是混合分布：总体的 p99 可能由某个子类主导，也可能因该子类占比小于 1% 而在最近秩 p99 中“消失”，但该子类自身仍然失败。

- 推导算例（与 `derive_checks.py` 一致）：99 个短请求各 1.0 s，1 个长请求 10.0 s。按最近秩（`ceil(0.99N)`）计算，聚合 p99 = 1.0 s（长请求落在第 100 个样本，不在 p99 位置），而长请求子类自身 p99 = 10.0 s。只看聚合 p99 会误以为长输出类没有延迟问题。
- 子类比例一旦变化（例如长请求升到 2%），同一 p99 定义下聚合 p99 会跳到长类水平；因此流量结构变化也会让 dashboard 指标跳变，未必是引擎回归。
- 均值/加权均值同样依赖权重：总体均值受长类拖累，子类均值才能比较实现差异。

## 适用条件、反例与假设核验

- **反例（Simpson 式误判）**：同一实现下，两个子类各自延迟都改善，但流量从短类转向长类后总体均值/p99 变差；不切片会误判回归。
- **假设 [已核对-源码]**：SGLang 的 `LoadSnapshot` 以 DP rank 为单位记录 queues、running/waiting、used/total tokens、cache_hit_rate、gen_throughput、utilization 等；不按 rank 看会掩盖 DP/attention-DP 的负载偏斜 （SGLang pin，`python/sglang/srt/managers/load_snapshot.py:L190-L237`）。
- **假设 [已核对-源码]**：SGLang 导出 prompt/generation token 长度直方图与 `is_streaming` 标签，可在聚合前按长度/流式维度切片 （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L1841-L1868`）；队列计数支持按 priority 拆分 （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L58-L82`）。
- **限制（标签基数）**：任意自定义标签（`extra_metric_labels`、tokenizer 自定义 labels header）会增加 Prometheus 序列基数与内存；按“少量稳定维度”切片而非每请求 ID （SGLang pin，`python/sglang/srt/arg_groups/fields/observability.py:L88-L120`）。
- **未验证边界**：不同版本的指标标签集不同；自建服务需自己记录请求级维度（prompt_tokens、completion_tokens、streaming、cache_hit、priority、worker/rank、model/tenant）。

## 机制与数据流

1. 请求入口记录元数据（输入长度、是否流式、优先级、模型、租户可选标签）。
2. 引擎/调度器在请求生命周期累计阶段耗时、缓存命中、队列等待、token 使用与 retract/accept 等。
3. 指标采集端按标签写入直方图/计数器或请求级导出文件；代理/网关按实例汇总时需保留实例维度。
4. 分析端按维度组合切片（例如输出长度分桶 × 是否流式 × cache hit），并同时看请求数与分位数，避免小样本误读。

## SGLang 实现证据（pin dab23465）

- `LoadSnapshot` 字段覆盖每 DP rank 的队列、token、吞吐、缓存命中、utilization 与 memory/spec/lora/disagg/queues 分节 （SGLang pin，`python/sglang/srt/managers/load_snapshot.py:L190-L237`）。
- 指标 collector 定义 prompt/generation token 直方图与 streaming 标签；队列计数可按 priority 拆分 （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L1841-L1868`） （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L58-L82`）。
- 支持 `extra_metric_labels` 与 tokenizer 自定义标签 header 白名单（`fields/observability.py`） （SGLang pin，`python/sglang/srt/arg_groups/fields/observability.py:L88-L120`）。
- 这些是 pin 的指标结构；未实际做 MetaX 负载实验。

## vLLM-metax 实现证据（pin 2b99eff7）

- 插件没有引擎级请求维度指标；PD proxy 对多 decoder 的 `/metrics` 要求按 `decode_index` 分别抓取，否则返回错误而不是混成池级指标 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L254-L280`）。
- 这说明在 vLLM-metax PD 拓扑下，至少需要“池成员/decoder”维度，才能避免把某一个实例的长尾当成整体或反之。上游 vLLM 指标实现不在本 pin 中。

## 配置与对照

- SGLang 可用配置：`--enable-metrics`、`--tokenizer-metrics-custom-labels-header`、`--tokenizer-metrics-allowed-custom-labels`、`--extra-metric-labels`、`--bucket-*` 直方图桶、`--log-requests`/`--log-requests-level`/`--export-metrics-to-file` 等。
- 推荐切片维度：prompt 长度、输出长度、并发/队列长度、streaming、cache hit 来源（device/host/storage）、priority、DP/TP rank、PD 角色（prefill/decode）。
- 每个切片同时报告样本量；低样本分位（如仅 10 个请求的 p99）不可当稳定结论。

## 诊断与限制

- 症状：整体 p99 正常但某租户/长输出投诉多 → 按类切片；症状：扩容后均值变差 → 检查流量结构是否变化与 DP rank 是否偏斜。
- 限制：本卡无实测分布；不把合成两类样本的算例当作真实负载模型。自定义标签的基数成本需按监控系统容量评估。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [End-to-end Metrics](end-to-end-metrics.md)
- [Cache and State Metrics](cache-state-metrics.md)
- [Scheduling Policies](../scheduling/scheduling-policies.md)
- [Distributed Scheduling](../scheduling/distributed-scheduling.md)
- [Diagnosis Maps](diagnosis-maps.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.observability.workload`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/observability/workload-dimensions.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `observability` / `workload`
- 旧结构化字段（历史）：`domain=observability`；`family=metrics`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/8b847d4a22182c8b5b3cbc9576126e0e71dcad92>
- <https://github.com/sgl-project/sglang/commit/4ff1296f5ebfd5fc9fe781481c411dc426c3e9b8>
- <https://github.com/sgl-project/sglang/commit/8727d105db67fde93414f9163e503b4e700fee2d>
- <https://github.com/sgl-project/sglang/commit/106bcc12935569d32a3f2a241f4f17cf76fe8a30>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `workload-dimensions` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-load-snapshot`：SGLang `python/sglang/srt/managers/load_snapshot.py:L190-L237`（per-DP-rank load fields (queues, tokens, cache hit, utilization, queues)）。
- `sg-token-buckets`：SGLang `python/sglang/srt/observability/metrics_collector.py:L1841-L1868`（prompt/generation token histograms allow length slicing）。
- `sg-queue-count`：SGLang `python/sglang/srt/observability/metrics_collector.py:L58-L82`（queue counts can break down by priority）。
- `sg-obsv-extra`：SGLang `python/sglang/srt/arg_groups/fields/observability.py:L88-L120`（custom metric labels and tokenizer custom label header）。
- `vllm-pd-metrics-guard`：vLLM-metax `vllm_metax/distributed/pd_proxy.py:L254-L280`（metric slicing by decoder_index at proxy）。
