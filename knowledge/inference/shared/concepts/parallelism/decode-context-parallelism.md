---
type: Concept
title: 解码上下文并行（Decode Context Parallelism）
description: decode 每步读取整条 KV，受 HBM 带宽约束；DCP 把 KV 按序列切到多个 rank 以分摊读取，但必须合并注意力输出与 LSE。
tags:
- task.design
- topic.parallelism
- topic.attention
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_decode-context-parallelism
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] decode-context-parallelism
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### decode-context-parallelism
- key: sg-dcp-field
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/parallel.py#L50-L127
  locator: python/sglang/srt/arg_groups/fields/parallel.py:L50-L127
- key: sg-dcp-hook
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/attention_hook.py#L56-L84
  locator: python/sglang/srt/arg_groups/attention_hook.py:L56-L84
- key: sg-dcp-comm
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/dcp/comm.py#L314-L361
  locator: python/sglang/srt/layers/dcp/comm.py:L314-L361
- key: sg-dcp-combine
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/dcp/comm.py#L475-L506
  locator: python/sglang/srt/layers/dcp/comm.py:L475-L506
- key: vllm-dcp-split-fa
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/backends/cp_utils.py#L7-L57
  locator: vllm_metax/v1/attention/backends/cp_utils.py:L7-L57
- key: vllm-mla-dcp
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/attention/mla_attention.py#L437-L454
  locator: vllm_metax/model_executor/layers/attention/mla_attention.py:L437-L454
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/decode-context-parallelism.md
  locator: knowledge/generic/mechanisms/parallelism/decode-context-parallelism.md
aliases:
- mechanism.parallelism.dcp
- DCP
- Decode Context Parallelism
- 解码上下文并行
- DCP 解码上下文并行
- 解码上下文并行（Decode Context Parallelism）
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
  locator: derive_checks.py:check_decode-context-parallelism
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_decode-context-parallelism
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-dcp-field
  - sg-dcp-hook
  - sg-dcp-comm
  - sg-dcp-combine
  locator: python/sglang/srt/arg_groups/fields/parallel.py:L50-L127; python/sglang/srt/arg_groups/attention_hook.py:L56-L84; python/sglang/srt/layers/dcp/comm.py:L314-L361
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-dcp-split-fa
  - vllm-mla-dcp
  - pin-audit
  locator: vllm_metax/v1/attention/backends/cp_utils.py:L7-L57; vllm_metax/model_executor/layers/attention/mla_attention.py:L437-L454
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

decode 一步每个请求读取整段 KV（并按注意力计算）。KV 字节量近似 `KV/token = 2·L·H_kv·d_head·b`，整段序列 `S` 的请求 KV 为 `S×KV/token`。在带宽受限时，把 KV 序列维切到 `DCP` 个 rank 可把每 rank 读取量降至约 `1/DCP`，但每层需要跨 rank 合并部分注意力结果与 log-sum-exp（或 all-gather KV）。

- 推导算例（与 `derive_checks.py` 一致）：`L=64, H_kv=8, d=128, bf16, S=32768` 时 `KV/token = 2×64×8×128×2 = 262144 B = 256 KiB`，请求 KV `8 GiB`。`DCP=4` 时每 rank 存储/读取约 `2 GiB`；假设 1 TB/s 带宽（仅假设）单 rank 读约 `8.59 ms`，4 rank 约 `2.147 ms`——还未计合并通信与延迟。
- 关键权衡：DCP 减少每 rank 的 KV 驻留/带宽压力，但引入每层输出/LSE 交换（`a2a`/`ag_rs` 等）以及可能的 Q 投影复制开销；计算总量并不因 DCP 自动减少。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 字段给出 DCP 通信后端 `ag_rs`（AllGather+ReduceScatter）、`a2a`（一次 All-to-All 交换输出+LSE 后本地合并）、`fi_a2a`（FlashInfer MNNVL All-to-All，描述中要求 Blackwell 与同一 MNNVL 域）；`dcp_replicate_q_proj` 可复制 Q 投影以免每层 head-dim all-gather，用额外 GEMM 换少一次 collective （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L50-L127`）。
- **假设 [已核对-源码]**：SGLang pin 的 `_check_xpu_dcp` 明确要求 `dcp_size` 整除 `tp_size`，且每个 rank 必须持有其 DCP 组的 KV 头（例如 Qwen3.5 或 `kv_heads <= tp/dcp` 的模型），否则报错；该检查属于 XPU 路径，其他后端/模型适用性需按其 hook 核对 （SGLang pin，`python/sglang/srt/arg_groups/attention_hook.py:L56-L84`）。
- **反例（通信反噬）**：若序列短、KV 小或互联慢，每层输出/LSE 合并的固定延迟可能超过省下的 KV 读取；`dcp_replicate_q_proj` 也是显式 trade-off。
- **反例（模型结构限制）**：MLA/GQA 的 KV 头与布局不同，不能套用 MHA 的 `2·L·H_kv·d` 估算；`supports_pcp_dcp` 在 MLA 基类为 `False` 并需具体实现开启 （vLLM-metax pin，`vllm_metax/model_executor/layers/attention/mla_attention.py:L437-L454`）。
- **未验证边界**：本卡假设 1 TB/s 只用于说明带宽尺度；未测 MetaX 上 DCP 收益，也不把 `fi_a2a` 的平台要求当成本地卡能力。

## 机制与数据流

1. 请求的 KV 序列按 DCP 策略切分到组内各 rank（每 rank 持有部分 token 的 KV 或部分头）。
2. decode 步各 rank 对本地 KV 分片计算部分注意力输出与 LSE。
3. 通过 `a2a`（打包输出+LSE 一次交换）或 `ag_rs`（all-gather + reduce-scatter）合并出完整注意力输出；某些 MLA 路径可复制 Q 投影避免额外 all-gather。
4. 后续 FFN/采样继续；每层重复合并开销，需与重叠调度/通信后端共同评估。

## SGLang 实现证据（pin dab23465）

- 字段与通信后端说明见 （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L50-L127`）；XPU 路径约束见 （SGLang pin，`python/sglang/srt/arg_groups/attention_hook.py:L56-L84`）。
- `all_gather_kv_cache_for_dcp` 等函数执行 DCP 的 KV 聚合/重排 （SGLang pin，`python/sglang/srt/layers/dcp/comm.py:L314-L361`）；输出与 fp32 LSE 被打包进一次 all-to-all 的合并路径见 （SGLang pin，`python/sglang/srt/layers/dcp/comm.py:L475-L506`）。
- 以上为 pin 源码；未在 MetaX 多卡运行 DCP。

## vLLM-metax 实现证据（pin 2b99eff7）

- 插件 `cp_utils.run_split_fa2_dcp_context_attention` 对 decode 与 context prefill token 分别调用 flash-attn，返回 `dcp_context_out` 与 `context_lse` 供后续合并 （vLLM-metax pin，`vllm_metax/v1/attention/backends/cp_utils.py:L7-L57`）。
- MLA attention 中有 `supports_pcp_dcp` 能力标记（基类为 False）及 DCP query 复制相关状态；具体模型/后端是否启用由实现决定 （vLLM-metax pin，`vllm_metax/model_executor/layers/attention/mla_attention.py:L437-L454`）。
- 该 pin 无上游 vLLM DCP 调度核心；不声明上游行为。

## 配置与对照

- SGLang 配置：`dcp_size`（`--decode-context-parallel-size`）、`dcp_comm_backend`（`ag_rs|a2a|fi_a2a`）、`dcp_replicate_q_proj`（布尔可关）等 （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L50-L127`）。
- 选择建议：长上下文、decode KV 读取主导且互联支持高效合并时 DCP 才有意义；同时评估每个 attention backend 对 DCP 的支持（MLA/MHA 不同）（vLLM-metax pin，`vllm_metax/model_executor/layers/attention/mla_attention.py:L437-L454`）。
- 对照：PCP 针对 prefill 长序列计算/显存；DCP 针对 decode KV 读取；二者可组合但约束与通信模式不同。

## 诊断与限制

- 症状：DCP 后 TPOT 未降或升高 → 检查合并 collective 等待、序列长度是否足够大、KV 头布局/整除约束是否触发 fallback。
- 限制：KV 公式忽略 MLA 压缩、KV 量化、attention 头布局与 LSE 合并精度；不声明 MetaX 卡具体带宽或 DCP 性能。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.parallelism.dcp`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/decode-context-parallelism.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `parallelism` / `dcp`
- 旧结构化字段（历史）：`domain=parallelism`；`family=dcp`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/ac201a0eaf2af032779db3e7ac96f857cbaa5b7a>
- <https://github.com/vllm-project/vllm/commit/d334dd26c4972312d9dc4f04dc7c93cdcacbd5a4>
- <https://github.com/vllm-project/vllm/commit/6cb901093f3df8e26cbc0a8a0e1a884f4dbaa5ea>
- <https://github.com/vllm-project/vllm/commit/2396a611085d7bc78c0f7c41ab45eccbbc7ec0a7>
- <https://github.com/vllm-project/vllm/commit/72aedcc426c23efe01e2484cadb76074330a10a9>
- <https://github.com/vllm-project/vllm/commit/631b64c5e3a0a8fea7faeafe4031960b913d33f5>
- <https://github.com/sgl-project/sglang/commit/ea8f4e9f3fc8331de2471ae67f040ce82910436e>
- <https://github.com/sgl-project/sglang/commit/35e25f53567c3290f3d96aebc21019b87ced710f>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `decode-context-parallelism` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-dcp-field`：SGLang `python/sglang/srt/arg_groups/fields/parallel.py:L50-L127`（decode context parallelism size and communication backends）。
- `sg-dcp-hook`：SGLang `python/sglang/srt/arg_groups/attention_hook.py:L56-L84`（DCP constraints: divides TP, KV head layout, GQA group）。
- `sg-dcp-comm`：SGLang `python/sglang/srt/layers/dcp/comm.py:L314-L361`（DCP KV gather and output/LSE combine collectives）。
- `sg-dcp-combine`：SGLang `python/sglang/srt/layers/dcp/comm.py:L475-L506`（DCP output + fp32 LSE combined in one all-to-all）。
- `vllm-dcp-split-fa`：vLLM-metax `vllm_metax/v1/attention/backends/cp_utils.py:L7-L57`（split flash-attention for DCP context/decode and LSE combine）。
- `vllm-mla-dcp`：vLLM-metax `vllm_metax/model_executor/layers/attention/mla_attention.py:L437-L454`（MLA attention PCP/DCP capability flag and dcp query replication hooks）。
