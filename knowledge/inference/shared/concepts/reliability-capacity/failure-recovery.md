---
type: Concept
title: 故障恢复（Failure Recovery）
description: 可用性由 MTBF/MTTR、检测与重启/加载/预热时间及 KV 丢失后的重算决定；PD/EP 等分布式路径的恢复语义各不相同。
tags:
- task.debugging
- task.design
- topic.deployment
- topic.architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_failure-recovery
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] failure-recovery
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### failure-recovery
- key: sg-elastic-ep
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/elastic_ep/elastic_ep.py#L59-L96
  locator: python/sglang/srt/elastic_ep/elastic_ep.py:L59-L96
- key: sg-watchdog
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/utils/watchdog.py#L18-L55
  locator: python/sglang/srt/utils/watchdog.py:L18-L55
- key: sg-retract-abort
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L3337-L3363
  locator: python/sglang/srt/managers/schedule_batch.py:L3337-L3363
- key: vllm-pd-static
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/pd_proxy.py#L7-L21
  locator: vllm_metax/distributed/pd_proxy.py:L7-L21
- key: vllm-health-timeout
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L1084-L1093
  locator: vllm_metax/platform.py:L1084-L1093
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/reliability-capacity/failure-recovery.md
  locator: knowledge/generic/mechanisms/reliability-capacity/failure-recovery.md
aliases:
- mechanism.reliability-capacity.failure
- fault tolerance
- watchdog
- elastic EP
- health
- drain
- 故障恢复
- 可用性与重算
- Failure and Recovery
- 故障恢复（Failure Recovery）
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
  locator: derive_checks.py:check_failure-recovery
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_failure-recovery
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-elastic-ep
  - sg-watchdog
  - sg-retract-abort
  locator: python/sglang/srt/elastic_ep/elastic_ep.py:L59-L96; python/sglang/srt/utils/watchdog.py:L18-L55; python/sglang/srt/managers/schedule_batch.py:L3337-L3363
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
  - vllm-health-timeout
  - pin-audit
  locator: vllm_metax/distributed/pd_proxy.py:L7-L21; vllm_metax/platform.py:L1084-L1093
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

单副本稳态可用性 `A = MTBF/(MTBF+MTTR)`；多副本“任一存活”在独立同分布假设下 `A_n = 1-(1-A)^n`。故障恢复时间通常拆为：检测 + 进程重启 + 权重加载 + 预热（+ 请求重放/重算）。KV/前缀缓存是易失状态：进程重启后丢失，需要重新计算 prompt 或从缓存/传输副本恢复。

- 推导算例（与 `derive_checks.py` 一致）：`MTBF=1000h, MTTR=5min` → 单副本 `A≈0.999917`，年停机约 `0.73h`；8 个独立副本任一存活率数值上≈1.0（但相关故障/共享依赖会破坏独立性）。恢复分解 `[30s 检测, 40s 重启, 10s 加载]=80s`；若丢失 2000 prompt tokens，在假设 20k tok/s prefill 下重算约 `0.1s`（远小于恢复本身，但长上下文会放大）。
- 关键推论：恢复策略必须考虑状态性——有 KV 备份/传输可减少重算；无状态或可重算则可快速重启；分布式 PD/EP 的某一成员故障可能使整个请求或通信组不可用。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `elastic_ep` 维护弹性 EP 的 rank 状态、active ranks 与 pending ep size，用于扩缩/恢复期协调 （SGLang pin，`python/sglang/srt/elastic_ep/elastic_ep.py:L59-L96`）。
- **假设 [已核对-源码]**：SGLang watchdog 接收喂狗计数并在超时后检测卡住进程 （SGLang pin，`python/sglang/srt/utils/watchdog.py:L18-L55`）；撤回请求在无备份等情况下会以 503 retry-later 中止 （SGLang pin，`python/sglang/srt/managers/schedule_batch.py:L3337-L3363`）。
- **假设 [已核对-源码]**：vLLM-metax PD proxy 显式说明后端失败后不重试/不重放（`Does not retry/replay`），是静态池代理的边界 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L7-L21`）；平台覆盖引擎就绪超时 `ENGINE_READY_TIMEOUT` 影响模型加载判定 （vLLM-metax pin，`vllm_metax/platform.py:L1084-L1093`）。
- **反例（多副本≠高可用）**：共享电源/交换机/存储、同版本软件缺陷、相同输入触发的崩溃会使故障相关；`1-(1-A)^n` 会严重高估可用性。
- **反例（自动重放不安全）**：生成请求可能已有部分流式输出/副作用；盲目重放会重复计费或产生不同结果；PD 代理明确不重放，需客户端/上层决定重试语义。
- **反例（重算成本被低估）**：长上下文、低优先级/排队状态下重算可能远高于算例；若 KV 传输/权重加载与检测共享控制面，恢复时间会叠加。
- **未验证边界**：未测 MetaX 集群故障注入、权重加载速度或 watchdog 超时默认值；不声明具体 SLA。

## 机制与数据流

1. 故障检测：进程 watchdog/健康检查/通信超时/引擎就绪超时；区分请求级错误与进程/节点级故障。
2. 恢复动作：中止受影响请求（503/重试提示或错误码）、重启 worker、重新加载权重与初始化通信/KV 池、预热图/内核。
3. 状态恢复：KV/前缀缓存丢失 → 重算；或从备份/PD 传输副本恢复；EP/DP 可能重排 rank 与重建通信组。
4. 请求语义：前端决定重试/重放/降级；某些代理（如 PD proxy）不做自动重放。
5. 观测：故障检测延迟、恢复各阶段耗时、错误率/503、重算 token 量、副本健康。

## SGLang 实现证据（pin dab23465）

- `elastic_ep.py` 的弹性 EP 状态/active ranks/pending size 逻辑 （SGLang pin，`python/sglang/srt/elastic_ep/elastic_ep.py:L59-L96`）。
- `watchdog.py` 的喂狗计数与卡死检测 （SGLang pin，`python/sglang/srt/utils/watchdog.py:L18-L55`）。
- 撤回无备份时 `abort_request`/503 retry-later 路径 （SGLang pin，`python/sglang/srt/managers/schedule_batch.py:L3337-L3363`）。
- 以上为 pin 源码；未注入故障实测。

## vLLM-metax 实现证据（pin 2b99eff7）

- PD proxy 注释明确静态独立池且后端失败后不重试/不重放 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L7-L21`）。
- 平台覆盖引擎就绪超时（模型加载阶段） （vLLM-metax pin，`vllm_metax/platform.py:L1084-L1093`）。
- 上游 vLLM 的 watchdog/重试机制不在本 pin；不声明其行为。

## 配置与对照

- SGLang：watchdog 超时/喂狗、弹性 EP 开关与 rank 配置、请求重试/取消语义由上层控制；节点/进程故障后重启与重新注册流程需与部署平台配合。
- vLLM-metax：PD proxy 的静态池/无重放特性决定客户端需自行处理失败；`ENGINE_READY_TIMEOUT` 等就绪超时影响启动判定。
- 对照：请求级失败（超时/取消/撤回）与进程/节点级故障恢复的层次不同；KV 备份/迁移能降低重算但不能避免权重重载与预热。

## 诊断与限制

- 症状：某 worker 失败后客户端持续报错 → 检查 PD proxy 是否有重试/重放语义、请求是否需重发；检查就绪超时/健康检查。
- 症状：恢复后延迟长时间偏高 → 检查权重加载/图捕获/缓存冷启动与 EP 通信组重建；区分“已恢复可用”和“已恢复容量”。
- 限制：可用性算例是理想化算术；不声明 MetaX 集群具体恢复时延、可用性或自动恢复能力。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.reliability-capacity.failure`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/reliability-capacity/failure-recovery.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `reliability` / `capacity` / `failure`
- 旧结构化字段（历史）：`domain=reliability-capacity`；`family=failure-recovery`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/0b0bd2b5f6a7f15ef59621efe6e535b54c6348f9>
- <https://github.com/vllm-project/vllm/commit/0ef2a95cc861adfae9a92ba104bdfd40ede8cbaa>
- <https://github.com/vllm-project/vllm/commit/913fccd11847f5b4d4769e3a69c8925f955bc29e>
- <https://github.com/vllm-project/vllm/commit/a9b678aab0a5dd85d867eb07675c0dc092b8abec>
- <https://github.com/sgl-project/sglang/commit/454a2544f25c30cb3c76c8424430930059baa56c>
- <https://github.com/sgl-project/sglang/commit/22e4733ab9dcbac3281614b33e6dab3cf1660e22>
- <https://github.com/sgl-project/sglang/commit/c8186c7b4bd100ada1da37e3a5275333d0717792>
- <https://github.com/sgl-project/sglang/commit/77d23a796e94c37f8657bc261856db725fa35891>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `failure-recovery` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-elastic-ep`：SGLang `python/sglang/srt/elastic_ep/elastic_ep.py:L59-L96`（elastic EP scale/recover state, active ranks, pending ep size）。
- `sg-watchdog`：SGLang `python/sglang/srt/utils/watchdog.py:L18-L55`（watchdog feeds counter and detects stuck processes）。
- `sg-retract-abort`：SGLang `python/sglang/srt/managers/schedule_batch.py:L3337-L3363`（retraction without backup aborts request with retry-later 503）。
- `vllm-pd-static`：vLLM-metax `vllm_metax/distributed/pd_proxy.py:L7-L21`（PD proxy explicitly does not retry/replay after backend failure）。
- `vllm-health-timeout`：vLLM-metax `vllm_metax/platform.py:L1084-L1093`（engine-ready timeout override for model loading）。

## 配套查阅（草稿）

- 当服务已经出现启动/推理/OOM/hang 故障，需要冻结现场复现、提取主失败签名、按阶段预算（`MODEL_LOAD` 1800s、其它 300s）判定等待或超时、分析显存趋势并按五类诊断终态收口时，查阅配套卡 [运行时故障排查](../../guides/serving-runtime-failure-triage.md)。
- 当需要确认服务当前是健康、待人工还是失败（双探活裁决与致命日志），或需要按 teardown 白名单与归属条件处理故障现场时，分别查阅配套卡 [服务就绪判定与健康检查](../../guides/serving-readiness-and-health.md) 与 [服务生命周期与清理](../../guides/serving-lifecycle-and-teardown.md)。
