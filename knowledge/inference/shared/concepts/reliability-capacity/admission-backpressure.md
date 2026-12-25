---
type: Concept
title: 准入与背压（Admission and Backpressure）
description: 引擎在 running/queued 限制、prefill token 预留与 KV 压力下通过排队、拒绝或撤回（retraction）施加背压；拥塞时线性增长的不是吞吐而是排队等待。
tags:
- task.design
- task.debugging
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
  locator: derive_checks.py:check_admission-backpressure
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] admission-backpressure
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### admission-backpressure
- key: sg-schedule-limits
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L29-L55
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L29-L55
- key: sg-prefill-adder
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L1334-L1391
  locator: python/sglang/srt/managers/schedule_policy.py:L1334-L1391
- key: sg-retract-log
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L4393-L4423
  locator: python/sglang/srt/managers/scheduler.py:L4393-L4423
- key: sg-queue-count
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/metrics_collector.py#L58-L82
  locator: python/sglang/srt/observability/metrics_collector.py:L58-L82
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/reliability-capacity/admission-backpressure.md
  locator: knowledge/generic/mechanisms/reliability-capacity/admission-backpressure.md
aliases:
- mechanism.reliability-capacity.admission
- queue limit
- overload control
- 503 shedding
- token budget
- 背压
- 过载保护
- Admission and Backpressure
- 准入与背压（Admission and Backpressure）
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
  locator: derive_checks.py:check_admission-backpressure
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_admission-backpressure
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-schedule-limits
  - sg-prefill-adder
  - sg-retract-log
  - sg-queue-count
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L29-L55; python/sglang/srt/managers/schedule_policy.py:L1334-L1391; python/sglang/srt/managers/scheduler.py:L4393-L4423
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: doc
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - pin-audit
  locator: pin_catalog.md:### admission-backpressure
  note: 在 vLLM-metax pin 未找到对应插件实现；该 pin 仅含插件，不存在上游 core 对照断言。
gaps: []
---
## 第一性原理与推导

排队系统在到达率 `λ` 接近服务率 `μ` 时，利用率 `ρ=λ/μ→1`，等待时间非线性发散。理想化 M/M/1：`Wq = λ / (μ(μ-λ))`，`Lq = λ·Wq`。

- 推导算例（与 `derive_checks.py` 一致）：`μ=10 rps`，`λ=8 →ρ=0.8, Wq=0.4s, Lq=3.2`；`λ=9 →ρ=0.9, Wq=0.9s, Lq=8.1`；`λ=9.5 →Wq=1.9s, Lq=18.05`；`λ=9.9 →ρ=0.99, Wq=9.9s, Lq=98.01`。到达率仅增加约 24%（8→9.9），队列长度增至约 30 倍：背压必须在接近饱和前生效。
- 背压的三种工程杠杆：1) 入口排队/限流（队列上限、超时、令牌桶，见 admission-control 卡）；2) 引擎内 running/queued 上限与生成 token 预留；3) KV 不足时的撤回/重新排队或拒绝，防止 OOM/崩溃。
- 吞吐稳定需要 `λ < μ` 且有 headroom；仅靠无限队列会把过载转成无限延迟与超时。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 调度字段提供 `max_running_requests` 与 `max_queued_requests`，后者在 disaggregation 模式被忽略 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L29-L55`）。
- **假设 [已核对-源码]**：prefill 准入按请求估算 `extend_new + max_new` token 及每请求开销（prefill adder）来判断是否可加入批次，避免只按当前 prompt 长度接纳却无空间生成 （SGLang pin，`python/sglang/srt/managers/schedule_policy.py:L1334-L1391`）。
- **假设 [已核对-源码]**：KV 空间不足时 `retract_decode` 会触发撤回并重新入队，记录日志；这说明“准入”与“运行中背压”是两道防线 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L4393-L4423`）。
- **反例（M/M/1 假设不成立）**：真实推理服务有连续批处理、长短请求混批、优先级、服务时间随输出长度变化与到达突发；因此算例只展示“接近饱和时的非线性趋势”，不能直接用于容量定档（见 capacity-planning 卡）。
- **反例（无限排队≠保护）**：只加长队列会让 TTFT/超时恶化并占用内存（排队请求的输入/状态）；客户端也可能已超时离开，服务器继续浪费算力。
- **反例（排队丢弃/撤回的副作用）**：撤回已生成 KV 的请求会浪费已做计算并增加尾延迟；无备份时某些撤回路径会直接中止并返回 503（见 failure-recovery 卡）。
- **未验证边界**：未测 MetaX 上具体服务的 `λ/μ` 曲线与排队指标；未声明任何默认上限的推荐值。

## 机制与数据流

1. 入口网关/前端限流与排队（可配置并发/队列/超时；见 admission-control 卡）。
2. 引擎调度器维护 waiting 队列与 running 批；`max_queued_requests`（非 disaggregation）限制等待队列，`max_running_requests` 限制运行批。
3. 准入前估算本请求所需 token（prompt + 预留生成/开销）；KV/token budget 足够才进 running/prefill 批。
4. 运行中若 KV 不足或预算收缩：撤回部分请求（按策略选择牺牲者）并放回队列，或记录日志/重试；若连单个请求都无法满足则中止/报错。
5. 观测：队列总数/按优先级分解、running/waiting、撤回次数、请求超时与 503；结合入口限流决定扩容或降载。

## SGLang 实现证据（pin dab23465）

- `max_running_requests`、`max_queued_requests` 字段与 disaggregation 例外说明 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L29-L55`）。
- `prefill_adder` 对请求 token 与开销做估算并参与准入/预算计算 （SGLang pin，`python/sglang/srt/managers/schedule_policy.py:L1334-L1391`）。
- `scheduler.py` 中 KV 满触发 retraction 并 requeue 的分支与日志 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L4393-L4423`）。
- `metrics_collector.py` 上报队列计数（总数及优先级分解） （SGLang pin，`python/sglang/srt/observability/metrics_collector.py:L58-L82`）。
- 以上为 pin 源码；未跑压测。

## vLLM-metax 实现证据（pin 2b99eff7）

- `pin_catalog.md` 审计：插件不实现通用准入/背压队列，引擎级 running/Waiting 调度属于上游 vLLM 核心；插件侧相关的只有 PD proxy 静态池与失败后不自动重放（见 pd-routing/failure-recovery 卡）。
- 不把上游机制或默认阈值当成本 pin 已核对事实。

## 配置与对照

- SGLang 相关开关：`--max-running-requests`、`--max-queued-requests`（非 PD/disaggregation 生效）、调度 conservativeness/预算类字段 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L29-L55`）。
- 入口层相关：网关并发/队列/队列超时/速率限制（见 admission-control 卡）与重试/断路器；二者共同决定客户端看到的背压。
- 对照：admission-backpressure 关注“已有请求在引擎/队列内如何被限流、排队与撤回”；admission-control 更关注“请求进入系统前的静态预留/限流/网关策略”。

## 诊断与限制

- 症状：延迟突然飙升、队列堆积但 GPU 未满 → 检查入口/引擎队列上限、超时与撤回日志，区分“排队”还是“算力不足”。
- 症状：KV 满频繁撤回/503 → 降低 running 上限或输入长度、检查 token 预留与 KV 预算（见 gpu-memory-planning 卡）。
- 限制：M/M/1 算例是玩具模型；不声明 MetaX 上容量阈值、默认参数或用无限重试掩盖过载。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.reliability-capacity.admission`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/reliability-capacity/admission-backpressure.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `reliability` / `capacity` / `admission`
- 旧结构化字段（历史）：`domain=reliability-capacity`；`family=admission`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/dafbef15a1c879c64ebb99427917e4ca8d5bca1e>
- <https://github.com/vllm-project/vllm/commit/f0fbc98c488b40a07d3b269aeba2bda3c4c3b03b>
- <https://github.com/vllm-project/vllm/commit/f730a93d2bf2cad3002578238d5a1035ee1f4177>
- <https://github.com/vllm-project/vllm/commit/99b44c7a4282e903edc0c4703f50d3a72f4d419b>
- <https://github.com/sgl-project/sglang/commit/747dd45077c57db11455b3d9071ebc0d357f97de>
- <https://github.com/sgl-project/sglang/commit/14fdd52740fb19056ebecaf20863c0885f5ad26b>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `admission-backpressure` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-schedule-limits`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L29-L55`（max_running_requests and max_queued_requests (ignored in disaggregation)）。
- `sg-prefill-adder`：SGLang `python/sglang/srt/managers/schedule_policy.py:L1334-L1391`（prefill admission reserves extend_new + max_new tokens and per-req overhead）。
- `sg-retract-log`：SGLang `python/sglang/srt/managers/scheduler.py:L4393-L4423`（KV full triggers retraction and request requeue）。
- `sg-queue-count`：SGLang `python/sglang/srt/observability/metrics_collector.py:L58-L82`（queue count total and priority breakdown）。
