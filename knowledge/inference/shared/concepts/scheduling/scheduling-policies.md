---
type: Concept
title: 调度策略（Scheduling Policies）
description: 队列选择/排序策略（FCFS、LPM、HRRN、SPF、priority、random 等）决定缓存命中、公平性与尾延迟；各有 starvation/head-of-line 等反例。
tags:
- task.design
- task.validation
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_scheduling-policies
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] scheduling-policies
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### scheduling-policies
- key: sg-policy-enums
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L166-L200
  locator: python/sglang/srt/managers/schedule_policy.py:L166-L200
- key: sg-policy-calc
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L207-L269
  locator: python/sglang/srt/managers/schedule_policy.py:L207-L269
- key: sg-policy-arg
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L80-L110
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L80-L110
- key: sg-policy-selection
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L184-L226
  locator: python/sglang/srt/managers/schedule_policy.py:L184-L226
- key: vllm-fcfs-gate
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/performance/pp_batch_balance.py#L191-L217
  locator: vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L191-L217
- key: vllm-policy-audit
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/AUDIT.md#L74-L76
  locator: vllm_metax/patch/AUDIT.md:L74-L76
- key: vllm-pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: sources/evidence/serving/pin_catalog.md:L303-L313
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/scheduling-policies.md
  locator: knowledge/generic/mechanisms/scheduling/scheduling-policies.md
aliases:
- mechanism.scheduling.policies
- FCFS
- priority scheduling
- LPM
- shortest-prefill-first
- HRRN
- UniBoost
- 调度策略
- 队列排序策略
- Scheduling Policies
- 调度策略（Scheduling Policies）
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
  locator: derive_checks.py:check_scheduling-policies
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_scheduling-policies
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-policy-enums
  - sg-policy-calc
  - sg-policy-arg
  - sg-policy-selection
  locator: python/sglang/srt/managers/schedule_policy.py:L166-L200; python/sglang/srt/managers/schedule_policy.py:L207-L269; python/sglang/srt/arg_groups/fields/schedule.py:L80-L110
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-fcfs-gate
  - vllm-policy-audit
  - pin-audit
  locator: vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L191-L217; vllm_metax/patch/AUDIT.md:L74-L76
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

若两个请求 A（长 prefill 50ms）与 B（短 prefill 0.5ms）同时到达：
- **FCFS**：A 先服务，B 的 TTFT 至少 `50+0.5=50.5ms`（head-of-line 阻塞）。
- **SPF（最短 prefill 优先）**：B 先服务，B TTFT `0.5ms`，A 需等 B 后 `0.5+50=50.5ms`（吞吐/平均 TTFT 改善，但 A 延迟不降，且持续短请求到达会饿死长请求）。
- 与推导算例一致（`derive_checks.py`）：short_speedup_ms_saved = 50ms。这说明排序策略是在平均延迟/尾延迟/公平/缓存命中之间的取舍，无单一支配策略。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `schedule_policy.py` 定义缓存感知策略（LPM、HRRN、SHORTEST_PREFILL_FIRST）与缓存无关策略（FCFS），并按请求计算优先级（LPM 看前缀缓存、HRRN 做 aging、SPF 看 prefill 长度等） （SGLang pin，`python/sglang/srt/managers/schedule_policy.py:L166-L200`） （SGLang pin，`python/sglang/srt/managers/schedule_policy.py:L207-L269`） （SGLang pin，`python/sglang/srt/managers/schedule_policy.py:L184-L226`）；调度字段列出允许的 `schedule_policy` choices 与优先级调度开关（本批汇总 choices 含 lpm/random/fcfs/dfs-weight/lof/priority/routing-key/hrrn/shortest-prefill-first） （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L80-L110`）。
- **假设 [已核对-源码]**：vLLM-metax 的 PP 批平衡补丁仅在 FCFS 下启用，其他策略交回原生调度器；插件没有通用调度策略注册表 （vLLM-metax pin，`vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L191-L217`） （vLLM-metax pin，`vllm_metax/patch/AUDIT.md:L74-L76`） （pin 审计 `sources/evidence/serving/pin_catalog.md`）。
- **反例（FCFS 对短请求最优）**：大队列下长 prefill 阻塞后续短请求，TTFT 尾部变差；但 FCFS 实现简单、可预测，且对缓存/公平性无偏。
- **反例（SPF 公平）**：若无 aging/配额，持续短请求流入会饿死长请求；生产需结合 aging（如 HRRN）或优先级/权重。
- **反例（LPM 总是最优）**：LPM 偏好缓存命中可省 prefill，但可能让缓存未命中的请求长期等待/饥饿；缓存命中收益需与实际 KV/请求长度权衡。
- **反例（random/无状态）**：random 避免饥饿但无优先级/缓存感知，尾延迟波动；routing-key/LOF 等策略语义需按源码核对，不能仅凭名字推断。
- **未验证边界**：两请求算例忽略分块/缓存命中/抢占/到达分布；未测 MetaX 上各策略吞吐/尾延迟；不把策略枚举等同于都适合生产。

## 机制与数据流

1. waiting 队列含新请求；调度器按策略与优先级计算候选分数/顺序。
2. 结合 token budget、KV 预算、running 容量与 prefill/decode 混合规则选择本步请求；缓存感知策略参考 radix 前缀匹配/命中信息。
3. 选中请求进入 prefill/分块；decode 批按 running 管理；必要时触发抢占（见 preemption 卡）。
4. 优先级/aging/公平控制防止饥饿；请求状态更新后回到队列或完成。
5. 观测：按策略/优先级统计队列等待、TTFT/TPOT 分位数、缓存命中、抢占率与公平性（如低优先级等待时间）。

## SGLang 实现证据（pin dab23465）

- 策略枚举/分类与每请求优先级计算（LPM/HRRN/SPF 等） （SGLang pin，`python/sglang/srt/managers/schedule_policy.py:L166-L200`） （SGLang pin，`python/sglang/srt/managers/schedule_policy.py:L207-L269`） （SGLang pin，`python/sglang/srt/managers/schedule_policy.py:L184-L226`）。
- `schedule_policy` 可选值与优先级调度开关 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L80-L110`）。
- 以上为 pin 源码；未跑策略 A/B 实验。

## vLLM-metax 实现证据（pin 2b99eff7）

- PP 批平衡补丁仅 FCFS 门控，其他策略交回上游；AUDIT/pin 审计确认插件无通用策略注册表 （vLLM-metax pin，`vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L191-L217`） （vLLM-metax pin，`vllm_metax/patch/AUDIT.md:L74-L76`） （pin 审计 `sources/evidence/serving/pin_catalog.md`）。
- 上游 vLLM 调度策略不在本 pin；不声明其支持与行为。

## 配置与对照

- SGLang：`--schedule-policy`（choices 含 lpm/random/fcfs/dfs-weight/lof/priority/routing-key/hrrn/shortest-prefill-first）及优先级/抢占相关开关（见 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L80-L110`）、slo-aware-scheduling 卡）；与 chunked prefill、缓存、调度保守度联动。
- 对照：FCFS 简单/公平但 HOL 阻塞；SPF 降平均等待但可能饿死；HRRN 加 aging；LPM 追缓存命中；priority 需配合抢占阈值/配额；random 无状态。
- 选型建议：根据流量分布、SLO（平均 vs 尾延迟）、缓存收益与公平性约束做 A/B 压测，而非默认某一策略。

## 诊断与限制

- 症状：短请求 TTFT 被长请求拖累 → 查是否 FCFS/长 prefill 未分块；评估 SPF/HRRN 与抢占。
- 症状：某些请求长期不做 → 查 SPF/LPM/优先级是否无 aging/配额，出现饥饿。
- 限制：不声明 MetaX 上策略最优性或具体参数；不把 vLLM-metax PP FCFS 补丁误当作通用调度策略实现。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [Continuous Batching](continuous-batching.md)
- [Prefix Cache](../kv-cache-state/prefix-cache.md)
- [Preemption](preemption.md)
- [SLO-aware Scheduling](slo-aware-scheduling.md)
- [Workload Dimensions](../observability/workload-dimensions.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.scheduling.policies`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/scheduling-policies.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `scheduling` / `policies`
- 旧结构化字段（历史）：`domain=scheduling`；`family=scheduling-policy`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/4a0f7888a3f0de1d460d90f43b8f3e1826b68dbb>
- <https://github.com/vllm-project/vllm/commit/2a777ce26e8315fa503ac5e88b595235d1c2b928>
- <https://github.com/vllm-project/vllm/commit/2be765b68ace5efe4cba4d03495f543c85784688>
- <https://github.com/vllm-project/vllm/commit/42dbe4578c7bbeceadc28bd8c6a3826949163f5c>
- <https://github.com/sgl-project/sglang/commit/4df5df911ba9f1d1ffdeb1516e106f2df691fbdf>
- <https://github.com/sgl-project/sglang/commit/65ef55e2a8c51be0523723fcb98d7138b5839ebb>
- <https://github.com/sgl-project/sglang/commit/b959096ecfac779048a1926eeda2f6cd173becf3>
- <https://github.com/sgl-project/sglang/commit/f76ac26543deb2149c2da9173b59b3adce16df0f>
- <https://github.com/sgl-project/sglang/commit/0e8c25511701f7303e8d9a29c2d4d5a35a5ab7cc>
- <https://github.com/sgl-project/sglang/commit/99e4233f633a9835987308e6f0a7fb262fc34d62>
- <https://github.com/sgl-project/sglang/commit/20d1f3f56a4661b49eeec508580012370ca34176>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `scheduling-policies` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-policy-enums`：SGLang `python/sglang/srt/managers/schedule_policy.py:L166-L200`（cache-aware policies LPM/HRRN/SHORTEST_PREFILL_FIRST and cache-agnostic FCFS）。
- `sg-policy-calc`：SGLang `python/sglang/srt/managers/schedule_policy.py:L207-L269`（priority computation per request; LPM cache-aware, HRRN aging, SPF）。
- `sg-policy-arg`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L80-L110`（allowed schedule_policy choices and priority scheduling switches）。
- `sg-policy-selection`：SGLang `python/sglang/srt/managers/schedule_policy.py:L184-L226`（policy resolution and priority entries）。
- `vllm-fcfs-gate`：vLLM-metax `vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L191-L217`（plugin PP balancing only enables for FCFS; other policies delegate to native scheduler）。
- `vllm-policy-audit`：vLLM-metax `vllm_metax/patch/AUDIT.md:L74-L76`（audit: plugin exposes no general scheduling policy registry; upstream core owns policy）。
- `vllm-pin-audit`：`sources/evidence/serving/pin_catalog.md:L303-L313`（pin keyword audit: scheduler policies live upstream vLLM; plugin only has FCFS-gated PP patch）。
