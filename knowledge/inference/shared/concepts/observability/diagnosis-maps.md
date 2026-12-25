---
type: Concept
title: 诊断地图（Diagnosis Maps）
description: 把“服务慢”拆成排队、前端、prefill、decode、通信与缓存等可观测阶段，用证据定位而非凭症状猜原因。
tags:
- task.debugging
- task.validation
- topic.debugging
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_diagnosis-maps
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] diagnosis-maps
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### diagnosis-maps
- key: sg-stage-recorder
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/scheduler_stage_metrics.py#L20-L100
  locator: python/sglang/srt/observability/scheduler_stage_metrics.py:L20-L100
- key: sg-request-stages
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/req_time_stats.py#L86-L198
  locator: python/sglang/srt/observability/req_time_stats.py:L86-L198
- key: sg-forward-occupancy
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/metrics_reporter.py#L183-L211
  locator: python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L183-L211
- key: vllm-pd-health
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/pd_proxy.py#L176-L213
  locator: vllm_metax/distributed/pd_proxy.py:L176-L213
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/observability/diagnosis-maps.md
  locator: knowledge/generic/mechanisms/observability/diagnosis-maps.md
aliases:
- mechanism.observability.diagnosis
- performance diagnosis
- troubleshooting map
- 诊断地图
- 诊断路径
- 性能定位
- 排障
- TTFT high
- TTFT 高
- queueing delay
- prefix cache miss
- KV restore
- prefill compute
- front-end
- 性能诊断地图
- 排障决策树
- Diagnosis Maps
- 诊断地图（Diagnosis Maps）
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
  locator: derive_checks.py:check_diagnosis-maps
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_diagnosis-maps
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-stage-recorder
  - sg-request-stages
  - sg-forward-occupancy
  locator: python/sglang/srt/observability/scheduler_stage_metrics.py:L20-L100; python/sglang/srt/observability/req_time_stats.py:L86-L198; python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L183-L211
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-pd-health
  - pin-audit
  locator: vllm_metax/distributed/pd_proxy.py:L176-L213
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

延迟是分段时间之和（或重叠后的关键路径）：`TTFT = queue + frontend + prefill + other`，`E2E = TTFT + decode 段`。诊断地图是一棵**按测量分支**的决策树，而不是原因清单。

- 推导算例（与 `derive_checks.py` 一致）：某请求 TTFT 800 ms，分段为 queue 300 ms（37.5%）、tokenize 20 ms（2.5%）、prefill 450 ms（56.25%）、其他 30 ms（3.75%）。先归因到 prefill（改 chunked prefill/TP/cache 命中），再检查 queue 是否需要调度/准入调整；若直接按“GPU 利用率高”去查 kernel，会误判主因。
- 判定规则：哪一段占比最高、且该段在请求级（而非仅调度器平均）上可复现，就先验证该段；每步只改一个可控因子并复测。

## 适用条件、反例与假设核验

- **反例（重叠导致重复计时）**：async/overlap 调度下 CPU 调度与 GPU forward 可以重叠，简单把“CPU 时间+GPU 时间”相加会高估；SGLang 的 forward occupancy 把 idle gap 也计入分母，可能显示低占用而单看 kernel 并不慢 （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L183-L211`）。
- **假设 [已核对-源码]**：SGLang `SchedulerStageMetricsRecorder` 将调度循环划分为互斥阶段（recv_requests/process_input_requests/get_next_batch_to_run/run_batch/process_batch_result 等），并标记 forward overlap 的 full/partial/none；它明确说明这些标签不直接等于 overlapped/exposed 秒数 （SGLang pin，`python/sglang/srt/observability/scheduler_stage_metrics.py:L20-L100`）。
- **假设 [已核对-源码]**：请求级阶段包括 TOKENIZE、PREFILL_WAITING、PREFILL_FORWARD、DECODE_FORWARD、chunked prefill、PD bootstrap/transfer、spec draft/verify 等；不同阶段只在配置了 `metrics_is_observed` 时上报 （SGLang pin，`python/sglang/srt/observability/req_time_stats.py:L86-L198`）。
- **反例（高命中率仍高 TTFT / 高 GPU busy 仍低吞吐）**：命中率只省 prefill 计算；高 busy 可能是等待或低效小 kernel。必须同时看 queue、tokens、阶段时间与 kernel/memory 指标。
- **未验证边界**：不同版本/部署（PD、PP、DP attention）阶段名称与关键路径不同；本卡决策树是方法学，不是自动根因诊断器。

## 机制与数据流

1. 采集：请求级阶段计时（Tokenizer/Scheduler/Detokenizer）＋调度器互斥阶段计时＋队列/缓存/通信/GPU 指标。
2. 分层：先按请求类型（prompt 长度、输出长度、streaming、缓存命中、优先級）切片，避免聚合掩盖子类。
3. 分支：TTFT 高 → 看 queue/前端/prefill/cache；TPOT 高 → 看 decode 批组成、KV 带宽、通信、spec；吞吐低 → 看 GPU kernel/MFU、调度 CPU 瓶颈、内存/抢占。
4. 验证：改一个因子（例如 chunk size、TP、准入阈值、cache 路由）并复测同一分位/同类请求；记录假设与反例。

## SGLang 实现证据（pin dab23465）

- `SchedulerStageMetricsRecorder` 记录互斥调度阶段并采样 forward overlap 标签；文档明确 full 可能跨 GPU gap、none 也可能覆盖整个 forward，标签不是 exposed 秒数 （SGLang pin，`python/sglang/srt/observability/scheduler_stage_metrics.py:L20-L100`）。
- `RequestStage` 枚举定义请求侧阶段（tokenize、prefill_waiting、prefill_forward、decode_forward、chunked_prefill、PD bootstrap/transfer、spec draft/verify 等） （SGLang pin，`python/sglang/srt/observability/req_time_stats.py:L86-L198`）。
- `_ForwardOccupancyLogWindow` 用 `gpu_seconds / wall_ns` 计算 forward occupancy，并区分含 idle 的 `fwd+idle occupancy` （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L183-L211`）。
- 这些是 pin 的观测点定义；未运行实测诊断。

## vLLM-metax 实现证据（pin 2b99eff7）

- PD proxy 提供 `/health` 与 `/healthcheck`，以短超时（`min(timeout, 5)`）探测后端 `/health` 并汇总状态 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L176-L213`）；这能定位“代理层存活但某个后端不健康”，但它不是引擎内部诊断地图。
- 插件没有内置端到端诊断树或阶段指标汇总；`pin_catalog.md` 审计显示 `mfu|prometheus` 等关键词在插件无实现。上游 vLLM 的阶段/指标需从上游 core 或服务端 HTTP 指标读取，本 pin 不提供行号断言。

## 配置与对照

- SGLang 观测开关：`--enable-metrics`、`--enable-request-time-stats-logging`、`--enable-mfu-metrics`、`--enable-forward-pass-metrics`、`--enable-trace`（OTLP）等（见 `fields/observability.py`）。
- PD/DP 场景下注意：PD 队列、bootstrap/transfer 阶段需单独看；DP attention 下 metrics 默认可能集中在 TP0，可用 `--enable-metrics-for-all-schedulers`（文档说明）区分 rank。
- 复测纪律：固定模型/并发/输入长度分布/缓存状态；记录改动前后同一分位与同类切片。

## 诊断与限制

- 本卡不提供“看到某指标就一定是某根因”的确定性规则；任何结论需至少两类证据（请求级阶段 + 调度/硬件侧或可复现对照）交叉验证。
- 限制：没有 MetaX 设备 profiling/实测，不能判断某一实现的具体耗时占比；缺少阶段计时时应先加可观测性而非猜测。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [End-to-end Metrics](end-to-end-metrics.md)
- [Cache and State Metrics](cache-state-metrics.md)
- [GPU and Kernel Metrics](gpu-kernel-metrics.md)
- [Communication Metrics](communication-metrics.md)
- [Workload Dimensions](workload-dimensions.md)
- [Preemption](../scheduling/preemption.md)
- [Chunked Prefill](../scheduling/chunked-prefill.md)
- [Continuous Batching](../scheduling/continuous-batching.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.observability.diagnosis`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/observability/diagnosis-maps.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `observability` / `diagnosis`
- 旧结构化字段（历史）：`domain=observability`；`family=diagnosis`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/b24eda7127a9c5c317f699db3f580135eec7322b>
- <https://github.com/sgl-project/sglang/commit/010dc955be76cfb07693d2b988023f6b7d30130e>
- <https://github.com/vllm-project/vllm/commit/46fb056749b7d9f5e4ea7a060207ed2eb3ad75e0>
- <https://github.com/sgl-project/sglang/commit/f600866a44240c29453ac8d3ff559ea34d3bd706>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `diagnosis-maps` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-stage-recorder`：SGLang `python/sglang/srt/observability/scheduler_stage_metrics.py:L20-L100`（mutually exclusive scheduler stage wall time and overlap labels）。
- `sg-request-stages`：SGLang `python/sglang/srt/observability/req_time_stats.py:L86-L198`（per-request pipeline stages (tokenize, queue, prefill, decode, spec, KV transfer)）。
- `sg-forward-occupancy`：SGLang `python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L183-L211`（forward occupancy includes idle gaps; label is not utilizable compute）。
- `vllm-pd-health`：vLLM-metax `vllm_metax/distributed/pd_proxy.py:L176-L213`（proxy health check aggregates backend /health with short timeout）。
