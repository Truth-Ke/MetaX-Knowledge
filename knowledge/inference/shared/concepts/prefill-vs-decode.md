---
type: Concept
title: 预填充与解码（Prefill vs Decode）
description: prefill 并行处理整段 prompt、偏计算/长序列注意力；decode 每步每请求 1 token、反复读权重与 KV、偏内存带宽，二者混合会相互干扰。
tags:
- task.lookup
- task.validation
- topic.model_serving
- topic.performance
- topic.terminology
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_prefill-vs-decode
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] prefill-vs-decode
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### prefill-vs-decode
- key: sg-forward-mode
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/forward_batch_info.py#L195-L232
  locator: python/sglang/srt/model_executor/forward_batch_info.py:L195-L232
- key: sg-forward-mode-methods
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/forward_batch_info.py#L224-L254
  locator: python/sglang/srt/model_executor/forward_batch_info.py:L224-L254
- key: sg-scheduler-normal
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L1939-L1971
  locator: python/sglang/srt/managers/scheduler.py:L1939-L1971
- key: vllm-fa-split-env
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/envs.py#L69-L79
  locator: vllm_metax/envs.py:L69-L79
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/concepts/prefill-vs-decode.md
  locator: knowledge/generic/concepts/prefill-vs-decode.md
aliases:
- mechanism.fundamentals.prefill-vs-decode
- prompt phase vs generation phase
- extend vs decode
- compute-bound phase vs memory-bound phase
- prefill 与 decode
- 预填充/解码阶段
- Prefill vs Decode
- 预填充与解码（Prefill vs Decode）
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
  locator: derive_checks.py:check_prefill-vs-decode
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_prefill-vs-decode
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-forward-mode
  - sg-forward-mode-methods
  - sg-scheduler-normal
  locator: python/sglang/srt/model_executor/forward_batch_info.py:L195-L232; python/sglang/srt/model_executor/forward_batch_info.py:L224-L254; python/sglang/srt/managers/scheduler.py:L1939-L1971
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-fa-split-env
  - pin-audit
  locator: vllm_metax/envs.py:L69-L79
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

- prefill（SGLang `ForwardMode.EXTEND`）：一次前向处理 `T` 个 prompt token。线性层 FLOPs 约 `2·P·T`，权重读取约 `P·b` 字节，仅线性部分的算术强度约 `2T/b`；注意力还需 `O(T²)`（或按 chunk/prefix 的 pair）计算与 KV 写入。
- decode（`ForwardMode.DECODE`）：每步每序列新增 1 个 token；batch 中共 `B` 个 token 时线性 FLOPs 约 `2·P·B`，但仍需读取权重 `P·b` 与各序列 KV；算术强度约 `2B/b`，但 KV 读取使其更低。
- 推导算例（与 `derive_checks.py` 一致）：`bf16`（2 B/元素）下，线性强度 `prefill T=2048 → 1024 FLOP/B`，`decode B=32 → 16 FLOP/B`。若假设 ridge=100 FLOP/B，则 prefill 偏 compute-bound、decode 偏 memory-bound。注意这只是线性层近似：真实 attention/KV、shape 与硬件参数会改变分界。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `ForwardMode` 定义 `EXTEND`（prefill）、`DECODE`、`MIXED`（chunked prefill 混合）等模式，`is_extend/is_decode/is_mixed` 用于分派 （SGLang pin，`python/sglang/srt/model_executor/forward_batch_info.py:L195-L232`） （SGLang pin，`python/sglang/srt/model_executor/forward_batch_info.py:L224-L254`）。
- **反例（阶段标签不等于物理瓶颈）**：长 prompt 的 prefill 注意力也可能是带宽/显存受限；小 batch decode 主要读权重，但大 batch decode 的 KV 读取与 attention 计算可能变成新瓶颈；量化/投机 decode 会改变每步有效 token 数。
- **反例（混合批相互影响）**：chunked prefill/`MIXED` 把 prefill 块与 decode token 放同一前向，decode 的 TPOT 会受 prefill 块大小影响（反之 prefill TTFT 也受 decode 批占用）；必须结合调度/chunk 大小分析 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L1939-L1971`）。
- **假设 [已核对-源码]**：vLLM-metax 插件提供 `VLLM_METAX_ENABLE_FA_SPLIT_FORWARD`（默认 1），注释明确把 FA forward 拆成 prefill/decode 以改善解码时延与显存用量 （vLLM-metax pin，`vllm_metax/envs.py:L69-L79`）；说明实现路径可针对两阶段做专门拆分，但不代表所有 attention 后端都如此。
- **未验证边界**：本卡不预测具体 MetaX 卡上 TTFT/TPOT；ridge/强度算例用假设参数。

## 机制与数据流

1. 请求到达后进入 prefill 调度：可能整段或 chunked 处理，写入 KV 并产出首 token。
2. 进入 decode 调度：每步对活跃请求各取 1 token（或投机验证多 token），执行 attention 读取历史 KV，更新 KV 并采样下一 token。
3. 调度器按策略在 prefill 与 decode 之间分配 token budget；混批时同一步包含两种模式。
4. 指标上分别看 TTFT/prefill 阶段与 TPOT/ITL/decode 阶段，以及 decode 批大小、KV 长度、GPU/kernel 指标。

## SGLang 实现证据（pin dab23465）

- `ForwardMode` 枚举与 `is_extend/is_decode/is_mixed` 方法定义 （SGLang pin，`python/sglang/srt/model_executor/forward_batch_info.py:L195-L232`） （SGLang pin，`python/sglang/srt/model_executor/forward_batch_info.py:L224-L254`）。
- `event_loop_normal` 每轮先 `get_next_batch_to_run`，再 `run_batch` 与 `process_batch_result`；prefill/decode 共享调度循环但由模式区分 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L1939-L1971`）。
- 以上是 pin 源码的模式定义；未测两种阶段的实际耗时占比。

## vLLM-metax 实现证据（pin 2b99eff7）

- `VLLM_METAX_ENABLE_FA_SPLIT_FORWARD` 环境变量控制 FA forward 是否拆分为 prefill/decode 路径（默认开启），注释给出“改善解码时延与显存”的动机 （vLLM-metax pin，`vllm_metax/envs.py:L69-L79`）。
- 该 pin 无上游 vLLM scheduler/prefill-decode 调度核心；不对上游分块/混批策略做行号断言。

## 配置与对照

- SGLang 调度相关开关包括 chunked prefill 大小、prefill/decode 混合开关等（见 chunked-prefill/continuous-batching 卡）；`ForwardMode` 用于内部路径选择 （SGLang pin，`python/sglang/srt/model_executor/forward_batch_info.py:L195-L232`）。
- vLLM-metax 侧可调 `VLLM_METAX_ENABLE_FA_SPLIT_FORWARD`（envs.py） （vLLM-metax pin，`vllm_metax/envs.py:L69-L79`）；改动需验证具体模型/attention 后端。
- 对照：prefill 是“多 token 一次算、写 KV、目标 TTFT”；decode 是“少 token 多步、读权重+KV、目标 TPOT”；PD 分离就是把两阶段放到不同 worker 池（见 pd-routing 卡）。

## 诊断与限制

- 症状：TPOT 随 prefill 流量抖动 → 查混批/chunked prefill/调度策略；症状：TTFT 高但 decode 正常 → 查 prefill 长度、缓存命中与队列。
- 限制：不提供 MetaX 硬件上 compute/memory 分界或性能外推；模型/量化/批大小会改变瓶颈归属。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [chunked-prefill](scheduling/chunked-prefill.md)
- [roofline-and-arithmetic-intensity](roofline-and-arithmetic-intensity.md)
- [memory-hierarchy](memory-hierarchy.md)
- [attention-backend-dispatch](attention/attention-backend-dispatch.md)
- [latency-throughput-goodput](latency-throughput-goodput.md)
- [scheduling-policies](scheduling/scheduling-policies.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.fundamentals.prefill-vs-decode`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/concepts/prefill-vs-decode.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `fundamentals` / `prefill` / `vs` / `decode`
- 旧结构化字段（历史）：`domain=fundamentals`；`family=cost-model`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/6c5af09b3969721da2e3a32d612a0fdd5cb077d6>
- <https://github.com/vllm-project/vllm/commit/f4b76056ee5c3a3f917527da5be3786e1b8530c6>
- <https://github.com/vllm-project/vllm/commit/30b44a1598ea62fd3dcfd0d72a799ca4685e829e>
- <https://github.com/vllm-project/vllm/commit/7a08b34fbf17a491ccf1f7e2cff3b8184a9e4454>
- <https://github.com/sgl-project/sglang/commit/ff5578eb4e1d68d842303e3ab9ce4c86038c1c26>
- <https://github.com/sgl-project/sglang/commit/07d84ebd6dd2d8a4ced757f1cabfa9e2f96e1889>
- <https://github.com/sgl-project/sglang/commit/371b6c9ea0b4484147b12264035042e4808ec9c6>
- <https://github.com/sgl-project/sglang/commit/00752f2600b11b78e22aa3153507e0f772c2f27a>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `prefill-vs-decode` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-forward-mode`：SGLang `python/sglang/srt/model_executor/forward_batch_info.py:L195-L232`（EXTEND (prefill), DECODE, MIXED (chunked prefill)）。
- `sg-forward-mode-methods`：SGLang `python/sglang/srt/model_executor/forward_batch_info.py:L224-L254`（forward mode classification helpers）。
- `sg-scheduler-normal`：SGLang `python/sglang/srt/managers/scheduler.py:L1939-L1971`（scheduler loop runs batch then process result; prefill/decode share loop）。
- `vllm-fa-split-env`：vLLM-metax `vllm_metax/envs.py:L69-L79`（plugin splits FA forward into prefill/decode paths for latency/memory）。
