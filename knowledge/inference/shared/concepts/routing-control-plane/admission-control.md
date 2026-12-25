---
type: Concept
title: 准入控制（Admission Control）
description: 请求进入前由网关限流/并发/队列与引擎 token 预留共同把关；静态预留避免超售但牺牲利用率，仅按 prompt 接纳会留下生成超售风险。
tags:
- task.design
- task.validation
- topic.model_serving
- topic.runtime
- topic.deployment
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_admission-control
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] admission-control
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### admission-control
- key: sg-gateway-limits
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/config/types.rs#L37-L71
  locator: sgl-model-gateway/src/config/types.rs:L37-L71
- key: sg-token-bucket
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/core/token_bucket.rs#L18-L65
  locator: sgl-model-gateway/src/core/token_bucket.rs:L18-L65
- key: sg-schedule-limits
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L29-L55
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L29-L55
- key: vllm-pd-static
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/pd_proxy.py#L7-L21
  locator: vllm_metax/distributed/pd_proxy.py:L7-L21
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/routing-control-plane/admission-control.md
  locator: knowledge/generic/mechanisms/routing-control-plane/admission-control.md
aliases:
- mechanism.routing-control-plane.admission
- overload rejection
- backpressure
- load shedding
- queue limits
- reorg admission
- max-kv-usage
- 准入控制
- 限流与预留
- Admission Control
- 准入控制（Admission Control）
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
  locator: derive_checks.py:check_admission-control
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_admission-control
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-gateway-limits
  - sg-token-bucket
  - sg-schedule-limits
  locator: sgl-model-gateway/src/config/types.rs:L37-L71; sgl-model-gateway/src/core/token_bucket.rs:L18-L65; python/sglang/srt/arg_groups/fields/schedule.py:L29-L55
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-pd-static
  - pin-audit
  locator: vllm_metax/distributed/pd_proxy.py:L7-L21
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

准入控制回答“现在是否允许这个请求占用资源”。两类资源口径必须同时满足：

- **并发/速率口径**：网关令牌桶以速率 `r` 补充、突发容量 `B` 发放许可；或并发信号量限制同时进行请求数。纯并发模式可设 `refill_rate=0`，只按最大并发发放/回收。
- **token/KV 口径**：若每请求最多生成 `max_new`，可预留 `reserve = prompt + max_new`（或含每请求开销）；给定安全预算 `safe = capacity·safety`，可接纳数 `floor(safe/reserve)`。
- 推导算例（与 `derive_checks.py` 一致）：容量 100k tokens、安全系数 0.9 → `safe=90k`；prompt=4000、max_new=4000 → `reserve=8000`，可接纳 `11` 个（90k/8k=11.25）；若只按 prompt 计入则可接纳 `22` 个（90k/4k=22.5），但运行中会因生成扩张与 KV 不足触发撤回/拒绝（见 admission-backpressure 卡）。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 网关配置暴露并发上限、队列上限/队列超时、速率限制、重试与断路器配置 （SGLang pin，`sgl-model-gateway/src/config/types.rs:L37-L71`）；令牌桶实现支持 burst 容量与 `refill_rate=0` 的纯并发模式 （SGLang pin，`sgl-model-gateway/src/core/token_bucket.rs:L18-L65`）。
- **假设 [已核对-源码]**：引擎侧有 `max_running_requests` 与 `max_queued_requests`（后者在 disaggregation 被忽略） （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L29-L55`）。
- **假设 [已核对-源码]**：vLLM-metax PD proxy 使用静态独立池，注释声明失败后不重试/不重放 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L7-L21`）；不能把它当自适应准入/熔断器。
- **反例（仅按 prompt 接纳）**：短 prompt 长输出、并发解码会持续增长 KV；只在入口按 prompt 计数会过售，最终由引擎撤回/503 买单。
- **反例（预留过保守）**：统一按 max_new 预留会在实际短输出时浪费大量 KV（上例 11 vs 22）；需要按模型/负载估算或分层预留，并接受一定回收/撤回。
- **反例（网关与引擎重复限流/口径不一）**：网关按请求数、引擎按 token/并发；两者必须一致配置并留 headroom，否则网关放行但引擎拒绝或反之。
- **未验证边界**：容量/预留算例是静态算术，忽略 KV 实际随 decode 增长、撤回异步性、请求取消与多租户公平性；未验证 MetaX 部署默认值。

## 机制与数据流

1. 网关/前端：鉴权后按令牌桶/并发/队列规则决定放行、排队或拒绝（如 429/队列超时）；可按用户/租户分级。
2. 请求进入引擎后，调度器再按 running/queued 上限、token 预算与 KV 预留进行准入；PD 分离时 prefill/decode 各有资源约束。
3. 运行中：KV 增长若超出预期会触发撤回/重排队或报错；可配置重试/断路器处理上游失败。
4. 观测：网关并发/队列/限流命中/重试，引擎队列、running、撤回与 503；按拒绝原因区分容量/限流/超时。
5. 调参：按实测输出长度分布、TTFT/TPOT SLO 与显存预算选择 reserve/safety/并发/队列。

## SGLang 实现证据（pin dab23465）

- 网关配置字段（并发/队列/队列超时/限流/重试/断路器） （SGLang pin，`sgl-model-gateway/src/config/types.rs:L37-L71`）。
- 令牌桶的 burst 与 `refill_rate=0` 纯并发语义 （SGLang pin，`sgl-model-gateway/src/core/token_bucket.rs:L18-L65`）。
- 引擎 `max_running_requests`/`max_queued_requests` 及 disaggregation 例外 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L29-L55`）。
- 以上为 pin 源码；未做网关压测。

## vLLM-metax 实现证据（pin 2b99eff7）

- `distributed/pd_proxy.py` 静态独立池、失败不重试/不重放注释 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L7-L21`）。
- 上游 vLLM 及网关准入机制不在本 pin；不声明插件实现通用准入控制。

## 配置与对照

- 网关侧：并发上限、队列上限/超时、令牌桶速率/突发、重试/断路器（见 （SGLang pin，`sgl-model-gateway/src/config/types.rs:L37-L71`））。
- 引擎侧：`max_running_requests`、`max_queued_requests`、内存/KV 配置（见 capacity-planning/gpu-memory-planning 卡）。
- 对照：admission-control 是请求进入系统与资源预留的策略；admission-backpressure 更关注系统内已接纳请求在拥塞时的撤回/排队行为；cache-aware/semantic routing 是准入后的选路（见对应卡）。

## 诊断与限制

- 症状：网关 429 多但 GPU 未满 → 检查限流/并发配置是否过低或引擎队列被视为错误；症状：入口放行但大量 503/撤回 → 检查 token 预留与 KV 容量。
- 限制：不提供任何推荐默认值/SLO；静态预留算例未含实际分布与硬件；不把 PD proxy 或上游行为混作本 pin 证据。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.routing-control-plane.admission`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/routing-control-plane/admission-control.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `routing` / `control` / `plane` / `admission`
- 旧结构化字段（历史）：`domain=routing-control-plane`；`family=admission-control`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/dafbef15a1c879c64ebb99427917e4ca8d5bca1e>
- <https://github.com/vllm-project/vllm/commit/5dda863a4b7dbc131ba3ec18d6fa85a58e096abf>
- <https://github.com/vllm-project/vllm/commit/e4ac319d203f3dad675d71b0b36e35e293ec291f>
- <https://github.com/vllm-project/vllm/commit/2a777ce26e8315fa503ac5e88b595235d1c2b928>
- <https://github.com/sgl-project/sglang/commit/c1f5b4736a7219151f409bfde70287f17c18f7a3>
- <https://github.com/sgl-project/sglang/commit/6e8fe176be9cc0dbbebee3e87a841359f4fa5daa>
- <https://github.com/sgl-project/sglang/commit/a3abea35609eeeff7e165486dd614963af211161>
- <https://github.com/sgl-project/sglang/commit/747dd45077c57db11455b3d9071ebc0d357f97de>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `admission-control` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-gateway-limits`：SGLang `sgl-model-gateway/src/config/types.rs:L37-L71`（gateway concurrency/queue/queue timeout/rate limit/retry/circuit breaker config）。
- `sg-token-bucket`：SGLang `sgl-model-gateway/src/core/token_bucket.rs:L18-L65`（token bucket rate limiter with burst capacity and pure-concurrency refill_rate=0 mode）。
- `sg-schedule-limits`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L29-L55`（engine-side max_running/max_queued_requests）。
- `vllm-pd-static`：vLLM-metax `vllm_metax/distributed/pd_proxy.py:L7-L21`（PD proxy static pools; no automatic replay on backend failure）。
