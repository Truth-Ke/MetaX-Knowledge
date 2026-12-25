---
type: Concept
title: 端到端指标（End-to-end Metrics）
description: TTFT、ITL、TPOT、E2E 与吞吐/有效吞吐的定义和口径差异：先统一公式，再解释分位数。
tags:
- task.validation
- task.lookup
- topic.performance
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_end-to-end-metrics
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] end-to-end-metrics
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### end-to-end-metrics
- key: sg-latency-hist
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/metrics_collector.py#L1973-L2020
  locator: python/sglang/srt/observability/metrics_collector.py:L1973-L2020
- key: sg-request-stages
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/req_time_stats.py#L86-L133
  locator: python/sglang/srt/observability/req_time_stats.py:L86-L133
- key: sg-stream-window
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/benchmark/stream_metrics.py#L134-L152
  locator: python/sglang/benchmark/stream_metrics.py:L134-L152
- key: vllm-pd-metrics-guard
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/pd_proxy.py#L254-L280
  locator: vllm_metax/distributed/pd_proxy.py:L254-L280
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/observability/end-to-end-metrics.md
  locator: knowledge/generic/mechanisms/observability/end-to-end-metrics.md
aliases:
- mechanism.observability.end-to-end
- TTFT
- TPOT
- ITL
- request latency metrics
- 端到端指标
- TTFT/TPOT
- End-to-end Metrics
- 端到端指标（End-to-end Metrics）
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
  locator: derive_checks.py:check_end-to-end-metrics
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_end-to-end-metrics
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-latency-hist
  - sg-request-stages
  - sg-stream-window
  locator: python/sglang/srt/observability/metrics_collector.py:L1973-L2020; python/sglang/srt/observability/req_time_stats.py:L86-L133; python/sglang/benchmark/stream_metrics.py:L134-L152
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

- `TTFT`：从请求到达（或服务端接收）到首个输出 token 可见的时延，包含队列、前端、prefill 与调度延迟。
- `ITL`：相邻输出 token 的间隔；`TPOT` 通常定义为 `(finished_time - first_token_time) / (completion_tokens - 1)`（SGLang 指标文档明确此式）（SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L1973-L2020`）。
- `E2E`：若 TPOT 定义为首 token 之后每个输出 token 的平均间隔，则 `E2E = TTFT + (N_out - 1)·TPOT`。
  推导算例（与 `derive_checks.py` 一致）：`TTFT=0.3 s, TPOT=0.02 s, N_out=100` → `E2E = 0.3 + 99×0.02 = 2.28 s`；若错误地把首 token 也算进 TPOT 会得到 `2.30 s`。对应输出吞吐 `100/2.28 ≈ 43.86 tok/s`（单请求口径）。
- 分位数不可由均值重建：p99 TTFT 与平均 TTFT 不是同一个分布；必须保留直方图或原始样本。

## 适用条件、反例与假设核验

- **反例（口径混用）**：流式 chunk 可能合并多个 token 一次性返回，客户端观测的“首 token/相邻 chunk 时间”与服务端 token 级时间不同；SGLang E2E/TTFT 指标带 `is_streaming` 标签正是为区分流式/非流式 （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L1973-L2020`）。
- **假设 [已核对-源码]**：SGLang 的 TPOT 直方图明确用 `(finished_time - first_token_time)/(completion_tokens - 1)`；`completion_tokens=1` 时该式分母为 0，聚合口径需排除或单独处理 （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L1973-L2020`）。
- **反例（稳态吞吐被首尾污染）**：批处理 benchmark 若把首批 fill/drain 算入吞吐，会低估稳态；`BatchStreamRecorder` 用最后请求首 token 到最早请求结束的窗口并插值边界 token 计数 （SGLang pin，`python/sglang/benchmark/stream_metrics.py:L134-L152`）。
- **反例（总吞吐≠有效吞吐）**：吞吐按总输出 token/总时间，goodput 只计满足 SLO 的请求；高吞吐可能全来自超时/被拒重试请求。本卡不发明 goodput 定义，只强调必须分开报。
- **未验证边界**：不同入口（OpenAI HTTP、gRPC、Engine API）对“请求到达”起点定义可能不同；跨系统比较需对齐起止点。

## 机制与数据流

1. 请求进入 tokenizer/front-end（计时 TOKENIZE、dispatch），进入 scheduler 等待队列（PREFILL_WAITING）。
2. prefill 结束后产出首 token，记录 first_token_time；随后每步 decode 产出 token 并记录完成时间/累计 completion_tokens。
3. 请求结束时计算 TTFT、ITL、TPOT、E2E 并写入直方图/导出器；若启用流式，按 chunk 回报并带 `is_streaming` 标签。
4. 聚合层按分位/窗口/标签切片读取；benchmark 侧可用稳态窗口避免 fill/drain 偏差。

## SGLang 实现证据（pin dab23465）

- 指标定义：TTFT、ITL、`request_time_per_output_token_seconds`（TPOT 公式）与 E2E latency 直方图；TTFT/E2E/TPOT 带 `is_streaming` 标签 （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L1973-L2020`）。
- 请求阶段枚举（tokenize、dispatch、prefill_waiting、prefill_forward、decode_forward 等）提供阶段拆分基础 （SGLang pin，`python/sglang/srt/observability/req_time_stats.py:L86-L133`）。
- `BatchStreamRecorder.steady_state_window` 以全体请求已开始且尚无结束的窗口计算稳态输出吞吐，边界 token 按相邻 chunk 线性插值 （SGLang pin，`python/sglang/benchmark/stream_metrics.py:L134-L152`）。
- 以上为 pin 源码定义；未测 MetaX 上时延值。

## vLLM-metax 实现证据（pin 2b99eff7）

- 插件没有自己的引擎级 TTFT/TPOT/E2E 指标实现（见 `pin_catalog.md` 关键词审计）；PD proxy 的 `/metrics` 仅转发所选 decoder 的指标，拒绝把单个 decoder 指标当成整池聚合 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L254-L280`）。
- 因此 PD 部署报端到端口径时，必须明确是 prefill 端、decode 端还是代理端计时，并自行对齐起止边界；该 pin 不提供上游 vLLM 指标实现的源码断言。

## 配置与对照

- SGLang 可配置分桶：`--bucket-time-to-first-token`、`--bucket-inter-token-latency`、`--bucket-e2e-request-latency`；指标开关 `--enable-metrics`；请求级导出 `--export-metrics-to-file` / `--export-metrics-to-file-dir`（见 `fields/observability.py`）。
- 推荐同时报告：TTFT p50/p90/p99、TPOT p50/p90/p99、E2E p50/p90/p99、goodput/SLO 达成率、按输入/输出长度与 streaming 的切片。
- 对比实验保持流式模式、输出长度上限、并发与测量起点一致。

## 诊断与限制

- 症状：TPOT 很低但 E2E 仍高 → 检查 TTFT/队列/prefill；症状：客户端测的 ITL 与服务器不同 → 检查 chunk 合并与 streaming 标签。
- 限制：本卡公式是定义级推导；不声明任何 MetaX 实测时延或 percentiles；不将以少数请求算出的吞吐外推为集群容量。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [Workload Dimensions](workload-dimensions.md)
- [Continuous Batching](../scheduling/continuous-batching.md)
- [Chunked Prefill](../scheduling/chunked-prefill.md)
- [Preemption](../scheduling/preemption.md)
- [Diagnosis Maps](diagnosis-maps.md)
- [Cache and State Metrics](cache-state-metrics.md)
- [GPU and Kernel Metrics](gpu-kernel-metrics.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.observability.end-to-end`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/observability/end-to-end-metrics.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `observability` / `end` / `to`
- 旧结构化字段（历史）：`domain=observability`；`family=metrics`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/46fb056749b7d9f5e4ea7a060207ed2eb3ad75e0>
- <https://github.com/vllm-project/vllm/commit/b24eda7127a9c5c317f699db3f580135eec7322b>
- <https://github.com/vllm-project/vllm/commit/5c18b961d692cf45df0a1ecca7d1688f6168ae0f>
- <https://github.com/vllm-project/vllm/commit/4403e3ed4c880365978d1716e5f3a8dbe6a6af31>
- <https://github.com/vllm-project/vllm/commit/37d6174096fd99a8d362c9f5b379f7ec59deedb8>
- <https://github.com/sgl-project/sglang/commit/010dc955be76cfb07693d2b988023f6b7d30130e>
- <https://github.com/sgl-project/sglang/commit/e86fb427361b2a1269c0e21248a1cc0a6b62d2cc>
- <https://github.com/sgl-project/sglang/commit/4a4dad1cf119ba48627419d0689afbf1378d260d>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `end-to-end-metrics` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-latency-hist`：SGLang `python/sglang/srt/observability/metrics_collector.py:L1973-L2020`（TTFT, ITL, TPOT=(finished-first)/(completion-1), E2E histograms）。
- `sg-request-stages`：SGLang `python/sglang/srt/observability/req_time_stats.py:L86-L133`（stage boundaries used for breakdown）。
- `sg-stream-window`：SGLang `python/sglang/benchmark/stream_metrics.py:L134-L152`（steady-state output window excludes fill/drain boundaries）。
- `vllm-pd-metrics-guard`：vLLM-metax `vllm_metax/distributed/pd_proxy.py:L254-L280`（per-decoder metric scoping in PD proxy）。
