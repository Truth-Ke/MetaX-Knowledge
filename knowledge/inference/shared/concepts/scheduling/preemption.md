---
type: Concept
title: 抢占与撤回（Preemption / Retraction）
description: KV 不足或调度需要时撤回/抢占活跃请求以腾出空间，按长度/优先级选牺牲者；撤回后可重新排队重算或换出（swap），代价取决于 KV 大小、带宽与重算速度。
tags:
- task.design
- task.debugging
- topic.model_serving
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_preemption
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] preemption
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### preemption
- key: sg-retraction-arg
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L120-L140
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L120-L140
- key: sg-update-running-retract
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4350-L4412
  locator: python/sglang/srt/managers/scheduler.py:L4350-L4412
- key: sg-retract-policy-code
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L3387-L3431
  locator: python/sglang/srt/managers/schedule_batch.py:L3387-L3431
- key: sg-retract-count
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L1952-L1968
  locator: python/sglang/srt/managers/schedule_batch.py:L1952-L1968
- key: sg-retract-abort
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L3337-L3363
  locator: python/sglang/srt/managers/schedule_batch.py:L3337-L3363
- key: vllm-preempt-boundary
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/performance/pp_batch_balance.py#L54-L68
  locator: vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L54-L68
- key: vllm-preempt-audit
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/AUDIT.md#L74-L76
  locator: vllm_metax/patch/AUDIT.md:L74-L76
- key: vllm-pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: sources/evidence/serving/pin_catalog.md:L242-L252
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/preemption.md
  locator: knowledge/generic/mechanisms/scheduling/preemption.md
aliases:
- mechanism.scheduling.preemption
- request retraction
- recompute preemption
- 抢占
- 请求驱逐
- 撤回策略
- Preemption
- 抢占与撤回（Preemption / Retraction）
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
  locator: derive_checks.py:check_preemption
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_preemption
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-retraction-arg
  - sg-update-running-retract
  - sg-retract-policy-code
  - sg-retract-count
  - sg-retract-abort
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L120-L140; python/sglang/srt/managers/scheduler.py:L4350-L4412; python/sglang/srt/managers/schedule_batch.py:L3387-L3431
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-preempt-boundary
  - vllm-preempt-audit
  - pin-audit
  locator: vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L54-L68; vllm_metax/patch/AUDIT.md:L74-L76
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

KV 占用 ≈ `(prompt + generated) × kv_bytes_per_token`。当 KV 池无空间接纳新请求/继续 decode，调度器可：
- **重算式撤回**：丢弃该请求 KV，放回 waiting，稍后重新 prefill（浪费已做计算，但省 swap 带宽/主机内存）；
- **换出式（swap）**：把 KV 写到主机/外部存储，换入时读回；耗时下界约 `2×KV_bytes / link_BW`，另需主机内存与序列化/并发容量。

- 推导算例（与 `derive_checks.py` 一致）：prompt 2000 + generated 500 = 2500 tokens，假设 256 KiB/token → KV `625 MiB`。假设链路 25 GB/s：换出+换入约 `52.43 ms`；假设 prefill 20k tok/s：重算 2500 tokens 约 `125 ms`。若模型 KV 较小（如 16 KiB/token），swap 约 `3.277 ms`。选择 `min(swap, recompute)+开销`，并考虑主机内存/拥塞；swap 与 recompute 的权衡随 KV 布局/链路/算力变化。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 调度字段提供 retraction 策略（length vs priority）与 `schedule_conservativeness` （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L120-L140`）；`retract_decode` 在 KV 满时选出牺牲者、请求重新入队，若无法满足则中止 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L4350-L4412`）；牺牲者选择按长度或优先级排序 （SGLang pin，`python/sglang/srt/managers/schedule_batch.py:L3387-L3431`），并跟踪每请求 retraction 次数 （SGLang pin，`python/sglang/srt/managers/schedule_batch.py:L1952-L1968`）。
- **假设 [已核对-源码]**：无备份撤回路径可使请求直接以 503 retry-later 中止（见 failure-recovery 卡） （SGLang pin，`python/sglang/srt/managers/schedule_batch.py:L3337-L3363`）。
- **假设 [已核对-源码]**：vLLM-metax 插件不实现 retraction 策略；其 PP 批平衡补丁仅观察上游 preemption；AUDIT 说明插件保留上游 preemption，PP>1 的 FCFS/DP=1 同步 MRv2 是补丁限定路径 （vLLM-metax pin，`vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L54-L68`） （vLLM-metax pin，`vllm_metax/patch/AUDIT.md:L74-L76`） （pin 审计 `sources/evidence/serving/pin_catalog.md`）。
- **反例（swap 一定更快）**：大 KV + 慢链路/主机内存紧张时 swap 慢且占主机内存；小 KV/快链路则 swap 可能划算。算例中 625MiB@25GB/s swap 52ms < recompute 125ms，但仅因假设参数。
- **反例（频繁撤回无代价）**：反复抢占会造成 thrashing（请求来回 prefill/decode）、吞吐/tail latency 恶化；需提高调度保守度/降低并发或增大 KV。
- **反例（优先级抢占绝对安全）**：高优先级持续到达会饿死低优先级；撤回次数/超时/重试策略需配合公平性/配额。
- **未验证边界**：未测 MetaX 上 swap/重算速度；KV 大小依模型/量化/并行而变；SGLang 撤回具体是重算还是 swap/备份依赖版本与配置，不在此做通用断言。

## 机制与数据流

1. 触发条件：decode/新批需要 KV 而池满（或预算收紧）。
2. 选择牺牲者：按 retraction policy（长度/优先级）排序；高优先/短请求可能保留（按源码策略）。
3. 执行撤回：释放 KV；若启用备份/换出路径则搬运/保留，否则丢弃；请求状态置为等待/重排或中止（无备份路径可能 503）。
4. 后续重新接纳：重新 prefill（或恢复 swap KV）并继续 decode；记录 retraction 计数。
5. 观测：KV 使用/池满事件、retraction 次数/原因、503/重试、TTFT/TPOT、swap/重算耗时与主机内存。

## SGLang 实现证据（pin dab23465）

- retraction 策略字段与 `schedule_conservativeness` （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L120-L140`）。
- `retract_decode` KV 满触发、重排队/中止分支 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L4350-L4412`）；牺牲者排序逻辑 （SGLang pin，`python/sglang/srt/managers/schedule_batch.py:L3387-L3431`）；计数 （SGLang pin，`python/sglang/srt/managers/schedule_batch.py:L1952-L1968`）。
- 无备份撤回 503 路径 （SGLang pin，`python/sglang/srt/managers/schedule_batch.py:L3337-L3363`）。
- 以上为 pin 源码；未运行抢占压测。

## vLLM-metax 实现证据（pin 2b99eff7）

- PP 批平衡补丁中的 preemption 观察点（不实现策略） （vLLM-metax pin，`vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L54-L68`）；AUDIT 说明上游 preemption 保留与适用限定 （vLLM-metax pin，`vllm_metax/patch/AUDIT.md:L74-L76`）；pin 审计无 retraction 策略 （pin 审计 `sources/evidence/serving/pin_catalog.md`）。
- 上游 vLLM 抢占/重算/换出核心不在本 pin；不声明上游实现细节。

## 配置与对照

- SGLang：retraction policy（length/priority）、schedule_conservativeness、运行并发/KV 预算、优先级/抢占开关（见 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L120-L140`） 及 slo-aware-scheduling 卡）；撤回后的重试/备份选项按源码。
- 对照：重算撤回省主机内存/带宽但浪费算力；swap 保留计算但耗链路/主机内存；PD 分离中 prefill 重算与 KV 传输成本需另评估（见 pd-routing 卡）。
- 保守调度（更少并发/更高 headroom）可降低触发频率。

## 诊断与限制

- 症状：吞吐低、retraction 频繁 → 查 KV 预算/并发/序列长度、schedule_conservativeness；可能需要减并发或加显存/量化 KV。
- 症状：长请求反复被抢占/饿死 → 查调度策略与优先级公平性；检查 503/重试与客户端行为。
- 限制：不声明 MetaX 上 swap/recompute 时间或最佳策略；不把插件 PP 补丁当通用抢占实现。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [Continuous Batching](continuous-batching.md)
- [Paged KV Allocation](../kv-cache-state/paged-kv-allocation.md)
- [Prefix Cache](../kv-cache-state/prefix-cache.md)
- [Scheduling Policies](scheduling-policies.md)
- [Cache and State Metrics](../observability/cache-state-metrics.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.scheduling.preemption`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/preemption.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `scheduling` / `preemption`
- 旧结构化字段（历史）：`domain=scheduling`；`family=preemption`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/a0c092ee72c0dcefbb3b3e74f97ac62d842e5f4b>
- <https://github.com/vllm-project/vllm/commit/ceb01b6ddf6e19510ba138f810d38dd70e665f52>
- <https://github.com/vllm-project/vllm/commit/84030bbe3d74d99bad477a3d2e37a973ccd8865c>
- <https://github.com/vllm-project/vllm/commit/4085ff7cb43d03bbfd05707238ea58a1561f87c2>
- <https://github.com/vllm-project/vllm/commit/2be71b1831385115258a3158103ae0a711e3e037>
- <https://github.com/vllm-project/vllm/commit/923949e6e3b6ff5ed2b842c5206de3e973fd5eb0>
- <https://github.com/sgl-project/sglang/commit/32c8973ce8a17ad6a84f2baedacaa4f8f25b3607>
- <https://github.com/sgl-project/sglang/commit/2e7c85da68a6c4729754f4efe12fa32aab573d24>
- <https://github.com/sgl-project/sglang/commit/14fdd52740fb19056ebecaf20863c0885f5ad26b>
- <https://github.com/sgl-project/sglang/commit/3586b4cef232d829491fa47631d3522900f8ff35>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `preemption` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-retraction-arg`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L120-L140`（retraction policy length vs priority; schedule_conservativeness）。
- `sg-update-running-retract`：SGLang `python/sglang/srt/managers/scheduler.py:L4350-L4412`（retract_decode on KV full; requeue retracted requests; abort if cannot fit）。
- `sg-retract-policy-code`：SGLang `python/sglang/srt/managers/schedule_batch.py:L3387-L3431`（retraction order chooses least-preferred by length or priority）。
- `sg-retract-count`：SGLang `python/sglang/srt/managers/schedule_batch.py:L1952-L1968`（retraction count tracked per request）。
- `sg-retract-abort`：SGLang `python/sglang/srt/managers/schedule_batch.py:L3337-L3363`（retraction without backup aborts request with retry-later 503）。
- `vllm-preempt-boundary`：vLLM-metax `vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L54-L68`（plugin patch observes upstream preemption; does not implement retraction policy）。
- `vllm-preempt-audit`：vLLM-metax `vllm_metax/patch/AUDIT.md:L74-L76`（audit: plugin preserves upstream preemption; PP>1 FCFS DP=1 synchronous MRv2 only）。
- `vllm-pin-audit`：`sources/evidence/serving/pin_catalog.md:L242-L252`（pin keyword audit: no retraction policy implementation in plugin; only upstream-preserving PP patch）。
