---
type: Concept
title: SLO 感知调度（SLO-Aware Scheduling）
description: 以截止时间/延迟目标约束排队与抢占：用 slack、优先级差阈值与延迟/老化为不同请求保 SLO；过载时任何调度都无法满足所有 SLO。
tags:
- task.design
- task.validation
- topic.model_serving
- topic.performance
- topic.deployment
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_slo-aware-scheduling
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] slo-aware-scheduling
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### slo-aware-scheduling
- key: sg-priority-args
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L97-L141
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L97-L141
- key: sg-policy-enums
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L166-L190
  locator: python/sglang/srt/managers/schedule_policy.py:L166-L190
- key: sg-priority-metrics
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/metrics_collector.py#L58-L82
  locator: python/sglang/srt/observability/metrics_collector.py:L58-L82
- key: sg-prefill-delayer
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L224-L256
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L224-L256
- key: vllm-policy-audit
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/AUDIT.md#L74-L76
  locator: vllm_metax/patch/AUDIT.md:L74-L76
- key: vllm-pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: sources/evidence/serving/pin_catalog.md:L322-L332
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/slo-aware-scheduling.md
  locator: knowledge/generic/mechanisms/scheduling/slo-aware-scheduling.md
aliases:
- mechanism.scheduling.slo
- priority scheduling
- deadline scheduling
- 服务等级目标调度
- 优先级调度
- SLO 调度
- 优先级与截止时间
- SLO-aware Scheduling
- SLO 感知调度（SLO-Aware Scheduling）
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
  locator: derive_checks.py:check_slo-aware-scheduling
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_slo-aware-scheduling
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-priority-args
  - sg-policy-enums
  - sg-priority-metrics
  - sg-prefill-delayer
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L97-L141; python/sglang/srt/managers/schedule_policy.py:L166-L190; python/sglang/srt/observability/metrics_collector.py:L58-L82
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-policy-audit
  - pin-audit
  locator: vllm_metax/patch/AUDIT.md:L74-L76
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

把请求 SLO 表示为截止时间 `D`。若当前时刻 `t`、预计还需服务时间 `S`，则 slack `= D - t - S`；`slack<0` 表示即使立即开始也会违约。优先级抢占常用阈值：只有高/低优先级差 `≥ threshold` 才允许抢占，避免频繁抖动。

- 推导算例（与 `derive_checks.py` 一致）：`D=10s, t=6s, S=2s → slack=2s≥0`（立即开始可满足 SLO）。阈值 10：优先级对 `(10,15)` 差 5<10 → 不允许抢占；`(10,22)` 差 12≥10 → 允许抢占。
- 可行性直觉：单资源下若总利用率 `U>1`（到达工作超过处理能力），EDF/优先级无法让所有 deadline 都满足；过载时必须拒绝/降级/调低承诺。多请求/多资源（prefill/decode 池）还需匹配各阶段 slack。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 调度字段提供优先级调度开关、抢占开关与优先级抢占阈值（默认 10）、低优先级优先等配置 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L97-L141`）；策略枚举含 SPF/HRRN 等可用于等待时间控制 （SGLang pin，`python/sglang/srt/managers/schedule_policy.py:L166-L190`）；指标按优先级拆分队列数 （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L58-L82`）。
- **假设 [已核对-源码]**：`prefill_delayer` 以延迟换 DP-attention 空闲减少/批均衡，并有最大延迟上限；它会影响延迟/SLO，需纳入权衡 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L224-L256`）。
- **假设 [已核对-源码]**：vLLM-metax 插件无 SLO/deadline/优先级调度策略，仅保留上游准入/队列；pin 审计无相关实现 （vLLM-metax pin，`vllm_metax/patch/AUDIT.md:L74-L76`） （pin 审计 `sources/evidence/serving/pin_catalog.md`）。
- **反例（优先级阈值足够）**：若低优先级请求已占用 KV/批资源且优先级差不足阈值，无法抢占，仍可能违约；阈值过大导致高优先级等待，过小导致抖动/吞吐损失。
- **反例（EDF/优先级能救过载）**：过载时未完成的请求持续堆积，必须靠准入控制/丢弃/降级/扩容；调度只决定谁先违约。
- **反例（SLO 定义单一）**：TTFT、TPOT/ITL、端到端延迟、成功率/错误率是不同目标；优化 TTFT 可能牺牲 TPOT，SLO 须按请求类别定义并测量分位数。
- **反例（prefill_delayer 无害）**：人为延迟 prefill 可能改善 DP attention 效率/吞吐，但直接增加等待时间，需约束最大延迟与 SLO 类别。
- **未验证边界**：本卡只证阈值/slack 算术与源码参数；未测 MetaX 上优先级 SLO 达标率，不提供阈值/SLO 配置建议。

## 机制与数据流

1. 请求携带或由服务推导 SLO/优先级/截止时间/类别；进入允许的队列/策略（优先级/HRRN/SPF 等）。
2. 调度器比较 slack/优先级，在预算内选择批次；高优先级抢占仅在优先级差达到阈值且满足开关/条件时执行（可能会撤回低优先级，见 preemption 卡）。
3. 可选延迟器/批均衡在吞吐与延迟间调节（带最大延迟上限）。
4. 运行中监控违约风险；过载时由准入控制/降级/拒绝保护系统（见 admission-control 卡），而非无限排队。
5. 观测：按优先级/类别的队列、TTFT/TPOT 分位数、违约率、抢占/延迟器影响；按 SLO 闭环调整配额/优先级。

## SGLang 实现证据（pin dab23465）

- 优先级调度/抢占开关/阈值默认 10/低优先级优先字段 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L97-L141`）。
- SPF/HRRN 策略枚举和按优先级队列指标 （SGLang pin，`python/sglang/srt/managers/schedule_policy.py:L166-L190`） （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L58-L82`）。
- prefill delayer 的延迟/最大延迟字段 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L224-L256`）。
- 以上为 pin 源码；未运行 SLO 压测。

## vLLM-metax 实现证据（pin 2b99eff7）

- AUDIT：插件补丁保留上游准入/队列，无 SLO/deadline 策略 （vLLM-metax pin，`vllm_metax/patch/AUDIT.md:L74-L76`）；pin 审计无优先级/SLO 调度实现 （pin 审计 `sources/evidence/serving/pin_catalog.md`）。
- 上游 vLLM 调度策略不在本 pin；不声明其 SLO 能力。

## 配置与对照

- SGLang：优先级/抢占开关与阈值（默认 10）、低优先级优先、调度策略（HRRN/SPF/priority 等）、prefill delayer 上限（见 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L97-L141`） （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L224-L256`））；还需配置准入/并发与超时。
- 对照：admission-control 管过载拒绝/预留；slo-aware-scheduling 管已准入请求的优先顺序与抢占；scheduling-policies 管队列算法；preemption 是被抢占后的重算/换出成本。
- 落地步骤：定义可测 SLO（分阶段/分位数）→ 选择调度/准入 → 压测与过载降级演练。

## 诊断与限制

- 症状：高优先级仍超时 → 查优先级差是否达阈值、KV/批是否被低优先级占用、是否过载需扩容/拒绝。
- 症状：尾延迟抖动/抢占频繁 → 阈值过低或等待/抢占策略不合适；检查低优先级饥饿与 prefill delayer。
- 限制：不声明 MetaX 上 SLO 达标或参数最优；算例为阈值/slack 算术；过载可行性需结合容量规划。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [Scheduling Policies](scheduling-policies.md)
- [Preemption](preemption.md)
- [Chunked Prefill](chunked-prefill.md)
- [Admission and Backpressure](../reliability-capacity/admission-backpressure.md)
- [End-to-end Metrics](../observability/end-to-end-metrics.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.scheduling.slo`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/slo-aware-scheduling.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `scheduling` / `slo`
- 旧结构化字段（历史）：`domain=scheduling`；`family=slo`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P2`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/22170354d83a8a9a845a3f50348301e007b9d81a>
- <https://github.com/vllm-project/vllm/commit/bb94a485b28a493a7691155be4c23a083b643688>
- <https://github.com/vllm-project/vllm/commit/ceb01b6ddf6e19510ba138f810d38dd70e665f52>
- <https://github.com/vllm-project/vllm/commit/dafbef15a1c879c64ebb99427917e4ca8d5bca1e>
- <https://github.com/vllm-project/vllm/commit/99b44c7a4282e903edc0c4703f50d3a72f4d419b>
- <https://github.com/vllm-project/vllm/commit/d8d95998dcb261229369eaae28c4413268ea803d>
- <https://github.com/vllm-project/vllm/commit/6697a7dd30ceebbe69a9d37e4012d11d40f79685>
- <https://github.com/sgl-project/sglang/commit/14fdd52740fb19056ebecaf20863c0885f5ad26b>
- <https://github.com/sgl-project/sglang/commit/32c8973ce8a17ad6a84f2baedacaa4f8f25b3607>
- <https://github.com/sgl-project/sglang/commit/2337b1bbb0886ab3d106b309d82953c1ed484b82>
- <https://github.com/sgl-project/sglang/commit/d0dc5dd17e24f42ea0b0b0136be3e4deaf3b6700>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `slo-aware-scheduling` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-priority-args`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L97-L141`（priority scheduling, preemption switch/threshold default 10, low-priority-first）。
- `sg-policy-enums`：SGLang `python/sglang/srt/managers/schedule_policy.py:L166-L190`（shortest-prefill-first and HRRN policies relevant to SLO waits）。
- `sg-priority-metrics`：SGLang `python/sglang/srt/observability/metrics_collector.py:L58-L82`（queue counts split by priority for monitoring）。
- `sg-prefill-delayer`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L224-L256`（prefill delayer trades delay for DP-attention idle reduction; max delay caps）。
- `vllm-policy-audit`：vLLM-metax `vllm_metax/patch/AUDIT.md:L74-L76`（plugin patch preserves upstream admission/queues; no SLO/deadline policy implemented in plugin）。
- `vllm-pin-audit`：`sources/evidence/serving/pin_catalog.md:L322-L332`（pin keyword audit: no SLO/priority scheduler policy in plugin; matches are unrelated substrings）。
