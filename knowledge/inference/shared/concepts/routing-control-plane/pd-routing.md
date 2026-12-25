---
type: Concept
title: PD 路由（Prefill/Decode Disaggregation Routing）
description: Prefill/Decode 分离把两阶段放到不同 worker 池，并通过 KV 传输/亲和性协调；路由要保证 KV owner 与 decode rank 对齐、传输带宽与失败语义可控。
tags:
- task.design
- task.implementation
- topic.model_serving
- topic.data_movement
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_pd-routing
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] pd-routing
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### pd-routing
- key: sg-bootstrap-affinity
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/common/conn.py#L1953-L1983
  locator: python/sglang/srt/disaggregation/common/conn.py:L1953-L1983
- key: sg-transfer-bytes
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/common/conn.py#L2026-L2046
  locator: python/sglang/srt/disaggregation/common/conn.py:L2026-L2046
- key: sg-dp-room
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/data_parallel_controller.py#L821-L839
  locator: python/sglang/srt/managers/data_parallel_controller.py:L821-L839
- key: vllm-pd-static
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/pd_proxy.py#L7-L21
  locator: vllm_metax/distributed/pd_proxy.py:L7-L21
- key: sg-gateway-bucket
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/policies/bucket.rs#L230-L286
  locator: sgl-model-gateway/src/policies/bucket.rs:L230-L286
- key: vllm-pd-proxy-prefill
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/pd_proxy.py#L30-L66
  locator: vllm_metax/distributed/pd_proxy.py:L30-L66
- key: vllm-pd-proxy-decode
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/pd_proxy.py#L60-L112
  locator: vllm_metax/distributed/pd_proxy.py:L60-L112
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/routing-control-plane/pd-routing.md
  locator: knowledge/generic/mechanisms/routing-control-plane/pd-routing.md
aliases:
- mechanism.routing-control-plane.pd
- prefill-decode routing
- disaggregated routing
- PD load balancing
- reorg PD routing
- bucket PD routing
- PD 路由
- Prefill/Decode 分离路由
- P/D Routing
- PD 路由（Prefill/Decode Disaggregation Routing）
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
  locator: derive_checks.py:check_pd-routing
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_pd-routing
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-bootstrap-affinity
  - sg-transfer-bytes
  - sg-dp-room
  - sg-gateway-bucket
  locator: python/sglang/srt/disaggregation/common/conn.py:L1953-L1983; python/sglang/srt/disaggregation/common/conn.py:L2026-L2046; python/sglang/srt/managers/data_parallel_controller.py:L821-L839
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
  - vllm-pd-proxy-prefill
  - vllm-pd-proxy-decode
  - pin-audit
  locator: vllm_metax/distributed/pd_proxy.py:L7-L21; vllm_metax/distributed/pd_proxy.py:L30-L66; vllm_metax/distributed/pd_proxy.py:L60-L112
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

PD 分离把 prompt prefill 与自回归 decode 放到独立资源池，使两者可分别扩缩/选硬件，代价是必须把 prefill 产生的 KV 状态传给 decode。传输数据量 `bytes = prompt_tokens × KV_bytes_per_token`；耗时下界约 `bytes / link_BW`（若与计算/后续流水有重叠可部分隐藏）。

- 推导算例（与 `derive_checks.py` 一致）：prompt 4096 token，假设每 token KV 256 KiB（如 64 层、8 KV head、d=128、bf16 之类的组合，仅为示意）→ KV 约 `1 GiB`；假设链路 25 GB/s → 传输约 `42.95 ms`（未计协议/同步/拥塞）。Decode 需落到 KV owner 所在 DP rank：`bootstrap_room=13, dp=4 → rank 1`（`room % dp` 是亲和性算例，不是通用公式）。
- KV 字节取决于模型架构（GQA/MLA）、层数、dtype、量化与分块/并行布局；长 prompt 或大模型可使传输成为瓶颈。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang PD decode 路由要求请求落到与 KV 属主相同的 DP rank（bootstrap 亲和性逻辑） （SGLang pin，`python/sglang/srt/disaggregation/common/conn.py:L1953-L1983`）；`bootstrap_room % dp` 用于 rank 选择/校验（源码具体分支见 conn.py） （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L821-L839`）。
- **假设 [已核对-源码]**：KV 传输字节由 transfer indices 与 item lengths 计算，随实际传输索引（可能非全量层/页）变化 （SGLang pin，`python/sglang/srt/disaggregation/common/conn.py:L2026-L2046`）。
- **假设 [已核对-源码]**：SGLang gateway `bucket.rs` 以字符数为 prefill 选择做桶平衡，失衡时切换负载均衡 （SGLang pin，`sgl-model-gateway/src/policies/bucket.rs:L230-L286`）。
- **假设 [已核对-源码]**：vLLM-metax PD proxy 对 prefill 强制 `max_tokens=1` 并设置 `do_remote_decode`；decode 侧在转发前校验 NIXL pull handoff 元数据 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L30-L66`） （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L60-L112`）。
- **反例（KV 传输可忽略）**：若 KV 大/链路慢/网络拥塞，传输延迟会抵消 prefill/decode 独立扩缩收益；`1 GiB` 例子说明长上下文下不是小数。
- **反例（忽略 DP rank 亲和性）**：PD 请求若随机路由到非 KV owner 的 DP rank，decode 无法正确拉取/关联 KV；亲和性是正确性约束而非仅性能优化。
- **反例（失败/重试假设）**：vLLM-metax PD proxy 注释明确失败后不重试/不重放；传输/后端失败需上层处理，不能假设透明恢复。
- **未验证边界**：25 GB/s、256 KiB/token 与 bootstrap 算术均为示例；真实 KV 布局、传输 overlap、网络与元数据校验需按实现/硬件验证；未跑 PD 部署。

## 机制与数据流

1. 网关/Prefill 池接收请求：按策略（如 bucket/负载）选 prefill worker；prefill 执行 prompt 前向（可能 `max_tokens=1` / 仅 prefill）并生成 KV 与 bootstrap/handoff 元数据。
2. 路由/协调：确定 decode 池与目标 DP rank（满足 KV owner 亲和性）；传递元数据（如 bootstrap_room、NIXL pull 参数）。
3. KV 传输：prefill worker 向 decode worker 传输 KV（按 transfer indices/item lengths）；decode 侧校验元数据后拉取/接收，随后进入 decode 调度。
4. 可选重叠：传输与后续计算/其他请求部分重叠；若链路拥塞则排队。
5. 失败/观测：传输错误或后端失败的处理（插件 proxy 不自动重试）；观测 prefill/decode 队列、KV 传输字节/耗时/失败、DP rank 分布。

## SGLang 实现证据（pin dab23465）

- PD decode 的 bootstrap 亲和性注释/逻辑 （SGLang pin，`python/sglang/srt/disaggregation/common/conn.py:L1953-L1983`） 与 `bootstrap_room` rank 逻辑（DP controller） （SGLang pin，`python/sglang/srt/managers/data_parallel_controller.py:L821-L839`）。
- KV transfer 字节按 transfer indices/item lengths 计算 （SGLang pin，`python/sglang/srt/disaggregation/common/conn.py:L2026-L2046`）。
- Gateway bucket 策略的字符数平衡/失衡回退 （SGLang pin，`sgl-model-gateway/src/policies/bucket.rs:L230-L286`）。
- 以上为 pin 源码；未做 PD 传输压测。

## vLLM-metax 实现证据（pin 2b99eff7）

- PD proxy 对 prefill 请求限 `max_tokens=1` 并设 `do_remote_decode` （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L30-L66`）。
- decode 转发前校验 NIXL pull handoff 元数据 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L60-L112`）。
- 该 proxy 为静态独立池且失败不重放（见 failure-recovery 卡） （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L7-L21`）；上游 vLLM PD 调度核心不在本 pin。

## 配置与对照

- SGLang：PD disaggregation 模式/角色、prefill/decode 池配置、bootstrap/transfer 后端与网络参数、gateway 策略（bucket 等）；部分引擎限制在 disaggregation 下行为不同（如 max_queued_requests 被忽略，见 admission-backpressure 卡）。
- vLLM-metax：PD proxy 的 prefill/decode 池、NIXL handoff 元数据校验与 `do_remote_decode`/`max_tokens=1` 行为 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L30-L66`） （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L60-L112`）。
- 对照：PD 路由保证“预填充和 KV 到正确 decode”；cache-aware 路由优化前缀命中；request-routing 是通用 worker 选择（见对应卡）。

## 诊断与限制

- 症状：PD 请求超时/拉取失败 → 查 KV owner/DP rank 亲和性、handoff 元数据校验、网络与传输耗时、失败是否被代理重放（这里不重放）。
- 症状：PD 分离后吞吐未升 → 查 KV 传输量/带宽、prefill/decode 比例、overlap 与队列；长上下文/大 KV 可能抵消收益。
- 限制：算例为示意；不声明 MetaX 上 PD 收益、链路性能或所有模型 KV 大小；不发明 KV 传输 overlap 细节。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.routing-control-plane.pd`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/routing-control-plane/pd-routing.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `routing` / `control` / `plane` / `pd`
- 旧结构化字段（历史）：`domain=routing-control-plane`；`family=pd-routing`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/0590ec3fd9857063c43c80df281e24c16c51b2ec>
- <https://github.com/vllm-project/vllm/commit/88ed63621866d1e4bdaacc560c911f7b8859c53d>
- <https://github.com/sgl-project/sglang/commit/5bebe7a033ab57751fac3c9d8db219da62ca8c72>
- <https://github.com/sgl-project/sglang/commit/f86a04a3314c673e3a9025451d5a6467213ff353>
- <https://github.com/sgl-project/sglang/commit/4ef9765e76be4952d25f6b8ed160600aefc0757f>
- <https://github.com/sgl-project/sglang/commit/a1e4af13952a48444580a9c8990300dad4350b59>
- <https://github.com/sgl-project/sglang/commit/de631c3be6a2245d76c774d0e5d30cbedf0ffc89>
- <https://github.com/sgl-project/sglang/commit/20948cdcc69041d3185a640ac853cd3ac0a665f7>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `pd-routing` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-bootstrap-affinity`：SGLang `python/sglang/srt/disaggregation/common/conn.py:L1953-L1983`（PD decode requires request to land on same DP rank as KV owner）。
- `sg-transfer-bytes`：SGLang `python/sglang/srt/disaggregation/common/conn.py:L2026-L2046`（KV transfer bytes computed from transfer indices and item lengths）。
- `sg-dp-room`：SGLang `python/sglang/srt/managers/data_parallel_controller.py:L821-L839`（bootstrap_room affinity for PD decode）。
- `vllm-pd-static`：vLLM-metax `vllm_metax/distributed/pd_proxy.py:L7-L21`（PD proxy static pools; no automatic replay on backend failure）。
- `sg-gateway-bucket`：SGLang `sgl-model-gateway/src/policies/bucket.rs:L230-L286`（bucket policy balances prefill selection by character count; switches to load balance when imbalanced）。
- `vllm-pd-proxy-prefill`：vLLM-metax `vllm_metax/distributed/pd_proxy.py:L30-L66`（PD proxy limits producer to max_tokens=1 and sets do_remote_decode）。
- `vllm-pd-proxy-decode`：vLLM-metax `vllm_metax/distributed/pd_proxy.py:L60-L112`（PD proxy validates NIXL pull handoff metadata before forwarding to decoder）。
