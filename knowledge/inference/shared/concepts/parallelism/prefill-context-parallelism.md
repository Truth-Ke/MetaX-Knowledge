---
type: Concept
title: 预填充上下文并行（Prefill Context Parallelism）
description: 长 prompt 的 prefill 在序列维切给多个 CP rank，降低单 rank 激活/计算峰值与 KV 存储，但总注意力量不变且需交换 KV。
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
  locator: derive_checks.py:check_prefill-context-parallelism
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] prefill-context-parallelism
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### prefill-context-parallelism
- key: sg-cp-fields
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/parallel.py#L151-L179
  locator: python/sglang/srt/arg_groups/fields/parallel.py:L151-L179
- key: sg-cp-zigzag
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/cp/zigzag.py#L15-L39
  locator: python/sglang/srt/layers/cp/zigzag.py:L15-L39
- key: sg-cp-interleave
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/cp/interleave.py#L15-L35
  locator: python/sglang/srt/layers/cp/interleave.py:L15-L35
- key: vllm-pcp-attn
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/deepseek_v41/attention.py#L830-L846
  locator: vllm_metax/models/deepseek_v41/attention.py:L830-L846
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/prefill-context-parallelism.md
  locator: knowledge/generic/mechanisms/parallelism/prefill-context-parallelism.md
aliases:
- mechanism.parallelism.pcp
- PCP
- Prefill Context Parallelism
- 预填充上下文并行
- PCP 预填充上下文并行
- 预填充上下文并行（Prefill Context Parallelism）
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
  locator: derive_checks.py:check_prefill-context-parallelism
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_prefill-context-parallelism
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-cp-fields
  - sg-cp-zigzag
  - sg-cp-interleave
  locator: python/sglang/srt/arg_groups/fields/parallel.py:L151-L179; python/sglang/srt/layers/cp/zigzag.py:L15-L39; python/sglang/srt/layers/cp/interleave.py:L15-L35
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-pcp-attn
  - pin-audit
  locator: vllm_metax/models/deepseek_v41/attention.py:L830-L846
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

长上下文 prefill 的因果注意力 pair 数为 `S(S+1)/2`（每层每头），KV 存储每层每 token 为 `2·H_kv·d·b`。上下文并行（CP）把序列 token 分片给 `CP` 个 rank：每 rank 持有约 `1/CP` 的 Q/K/V 与 KV 存储，单 rank 计算量约降至 `1/CP`，但总集群注意力计算量**不变**，且每层需要跨 rank 交换 KV/部分结果。

- 推导算例（与 `derive_checks.py` 一致）：`S=131072, H_kv=8, d=128, bf16` → 因果 pair `131072×131073/2 = 8,590,000,128`；仅按存储切分每 rank pair 约 `1.07375e9`；每层 KV 全量 `2×8×128×2×131072 = 512 MiB`，`CP=8` 时每 rank 约 `64 MiB`（忽略 padding/头部）。
- 分片策略影响负载均衡：zigzag 让每 rank 各拿一前一后块，使因果可见前缀工作量更均衡；interleave 按 token 下标取模分配，需 all-gather 重排。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `enable_prefill_cp` 与 `cp_strategy`（`zigzag`/`interleave`）控制 prefill CP；`enable_cp_tp_group_sharing` 是派生开关，用于混合线性注意力模型在 CP 与 TP 组共享时的布局 （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L151-L179`）。
- **假设 [已核对-源码]**：zigzag 对 `cp_size=4` 把序列切成 `2×cp_size` 块，每 rank 持有一个 early block 与一个 late block（`cp0: block0, block7` 等），all-gather 后恢复原序 （SGLang pin，`python/sglang/srt/layers/cp/zigzag.py:L15-L39`）。
- **假设 [已核对-源码]**：interleave 对 `cp_size=4` 让每 rank 持 token 下标模 4 相同的行（`cp0: token0, token4, ...`），再通过 all-gather/重排恢复序列序 （SGLang pin，`python/sglang/srt/layers/cp/interleave.py:L15-L35`）。
- **反例（线性加速误区）**：CP 不减少总 FLOPs；若通信成为瓶颈（长序列每层 KV 交换、back-end 不支持或跨慢链路），prefill 延迟可能反而上升。
- **反例（模型/后端限制）**：不同 attention backend（fa3/fa4/flashinfer/dsa/trtllm_mha 等）需支持对应 CP 策略；vLLM-metax 的 PCP 路径在模型 attention 内显式 `all_gather` KV/latent，说明不是所有模型自动受益 （vLLM-metax pin，`vllm_metax/models/deepseek_v41/attention.py:L830-L846`）。
- **未验证边界**：未在 MetaX 多卡上测 PCP；512 MiB 是 KV 全量示例，不含 MLA 压缩、量化与 workspace。

## 机制与数据流

1. 请求 prefill 的序列被 CP 策略切到组内各 rank（zigzag/interleave）；rank 内只保存本段 token 的 Q/K/V 与部分 KV cache。
2. 每层注意力需访问全局 KV：实现可能通过 all-gather KV、ring 传递或特定 attention kernel 的 CP 接口完成（不同后端模式不同）。
3. 计算各段输出后，经 all-gather/重排恢复原序列顺序，再进入后续线性层/MoE；后续层可能保持 CP 切分或转回 TP（由模型/框架策略决定）。
4. 结束后 KV 可按布局保留在分片 rank 上供 decode；与 DCP 的后续读取方式衔接需一致。

## SGLang 实现证据（pin dab23465）

- 字段：`enable_prefill_cp`、`cp_strategy`、`enable_cp_tp_group_sharing` 等 （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L151-L179`）。
- zigzag/interleave 策略文档给出具体 block/token 分配与 all-gather 恢复语义 （SGLang pin，`python/sglang/srt/layers/cp/zigzag.py:L15-L39`） （SGLang pin，`python/sglang/srt/layers/cp/interleave.py:L15-L35`）。
- 这些是 pin 源码策略说明；未在 MetaX 运行 CP。

## vLLM-metax 实现证据（pin 2b99eff7）

- 插件模型路径（deepseek_v41 attention）在 PCP 开启时对 KV/latent 调用 `get_pcp_group().all_gather`，说明 CP 通信由模型/attention 实现显式参与 （vLLM-metax pin，`vllm_metax/models/deepseek_v41/attention.py:L830-L846`）。
- 该 pin 不含上游 vLLM PCP 调度/配置核心；不声明上游行为或 MetaX 性能。

## 配置与对照

- SGLang：`enable_prefill_cp` 与 `--cp-strategy zigzag|interleave` （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L151-L179`）；需确认模型/attention backend 支持（`cp_strategy` 与后端能力配对）。
- 对照：DCP 在 decode 分摊 KV 读取；PCP 在 prefill 分摊长序列计算与 KV 存储；TP 切每层权重/头；三者可组合但约束需逐项核对。
- 选择建议：长 prompt 且单 rank prefill 激活/时延成为瓶颈、CP 通信域较快且后端支持时考虑；短 prompt/小模型通常不值得 CP 通信开销。

## 诊断与限制

- 症状：启用 PCP 后 prefill 变慢 → 检查 CP 通信量/后端路径、序列长度是否足够分摊、策略负载是否均衡、是否触发 all-gather/padding。
- 限制：总注意力量不随 CP 下降；本卡不提供 MetaX 卡上 CP 加速数字，也不把 zigzag/interleave 的均衡效果量化为具体百分比。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.parallelism.pcp`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/prefill-context-parallelism.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `parallelism` / `pcp`
- 旧结构化字段（历史）：`domain=parallelism`；`family=pcp`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/2fd893b4cec0975a2a8430077fd9b4f294eb3561>
- <https://github.com/vllm-project/vllm/commit/8486f1ebfe6e39a5513a8636e7f07ed9746f8be5>
- <https://github.com/vllm-project/vllm/commit/b6ff8a2f509cc7ac9c58176f5115a836aa1e08bd>
- <https://github.com/vllm-project/vllm/commit/2b009fc6d1493a9a1ad19f4d0c7230b7e6b7e63a>
- <https://github.com/sgl-project/sglang/commit/77f327cb6e810d5a0f149f4d8727eb0558e5cf16>
- <https://github.com/sgl-project/sglang/commit/b0ce16d0c577e127b3f7b82ada1739277d988687>
- <https://github.com/sgl-project/sglang/commit/d368c7451a48f2c58aa19e6f20a5725296094551>
- <https://github.com/sgl-project/sglang/commit/b3f5a7ecbd65db5790256ef9521038ee0bb60114>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `prefill-context-parallelism` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-cp-fields`：SGLang `python/sglang/srt/arg_groups/fields/parallel.py:L151-L179`（prefill CP enable, zigzag/interleave strategy, CP-TP sharing）。
- `sg-cp-zigzag`：SGLang `python/sglang/srt/layers/cp/zigzag.py:L15-L39`（zigzag assigns each rank one early and one late block）。
- `sg-cp-interleave`：SGLang `python/sglang/srt/layers/cp/interleave.py:L15-L35`（interleave assigns token indices modulo CP size）。
- `vllm-pcp-attn`：vLLM-metax `vllm_metax/models/deepseek_v41/attention.py:L830-L846`（PCP all-gathers KV/latent in model attention path）。
