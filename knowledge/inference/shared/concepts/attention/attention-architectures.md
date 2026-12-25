---
type: Concept
title: Attention Architectures
description: 注意力架构对比：MHA/GQA/MQA/MLA 的 KV 字节公式与读写强度、SWA/线性/稀疏注意力边界；SGLang v0522 RadixAttention、DeepSeek MLA、DSA 索引器与混合线性后端源码定位。
tags:
- task.design
- topic.attention
- topic.model_architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-radix-attn
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/radix_attention.py#L98-L160
  locator: python/sglang/srt/layers/radix_attention.py#L98-L160
  role: primary
- key: sglang-deepseek-mla
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v2.py#L2190-L2220
  locator: python/sglang/srt/models/deepseek_v2.py#L2190-L2220
  role: primary
- key: sglang-dsa-backend
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsa_backend.py#L505-L530
  locator: python/sglang/srt/layers/attention/dsa_backend.py#L505-L530
  role: primary
- key: sglang-dsa-indexer
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsa/dsa_indexer.py#L277-L320
  locator: python/sglang/srt/layers/attention/dsa/dsa_indexer.py#L277-L320
  role: primary
- key: sglang-dsa-topk
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/configs/model_config.py#L426-L447
  locator: python/sglang/srt/configs/model_config.py#L426-L447
  role: primary
- key: sglang-hybrid
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/hybrid_linear_attn_backend.py#L1181-L1220
  locator: python/sglang/srt/layers/attention/hybrid_linear_attn_backend.py#L1181-L1220
  role: primary
- key: sglang-hybrid-arch
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/configs/hybrid_arch.py#L136-L152
  locator: python/sglang/srt/configs/hybrid_arch.py#L136-L152
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/attention.py
  role: evidence
  locator: attention_architectures
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/attention/attention-architectures.md
  locator: knowledge/generic/mechanisms/attention/attention-architectures.md
  role: reference
aliases:
- mechanism.attention.architectures
- MHA
- MQA
- GQA
- MLA
- DSA
- sliding-window attention
- linear attention
- hybrid attention
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: attn-arch-kv-bytes
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: attention_architectures
  note: MHA/GQA/MQA/MLA 的 KV 字节与 FLOP/Byte 比公式；数值算例由脚本断言。
- id: attn-arch-sglang-unified
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-radix-attn
  - sglang-deepseek-mla
  - sglang-dsa-backend
  - sglang-dsa-indexer
  - sglang-dsa-topk
  locator: radix_attention.py:98-160; deepseek_v2.py:2190-2220; dsa_backend.py:505-530; dsa_indexer.py:277-320; model_config.py:426-447
  note: 统一注意力层参数覆盖 MHA/GQA/MLA；MLA 压缩头维接入；DSA 由索引器+稀疏后端及共享层规则组成。
- id: attn-arch-sglang-hybrid
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-hybrid
  - sglang-hybrid-arch
  - derivation
  locator: hybrid_linear_attn_backend.py:1181-1220; hybrid_arch.py:136-152
  note: 混合线性后端逐层分派，模型类型由 mamba2/GDN/KDA/lightning 配置识别。
---
## 问题与边界

MHA、GQA、MQA、MLA、滑动窗口（SWA）、稀疏注意力（DSA/NSA 类）与线性/循环注意力在 KV 容量、每 token 读取量与计算结构上差异巨大；选错架构或后端会在长上下文 OOM、decode 访存受限或稀疏模型退回稠密。本卡给出各架构 KV 字节与读写强度公式、边界条件，并定位 SGLang v0522 的统一注意力层与混合/稀疏后端入口。

## 第一性原理与公式

对 \(n_h\) 个查询头、\(n_{kv}\) 个 KV 头、head dim \(d\)、每元素 \(b\) 字节、层数 \(L\)：

\[
KV_{token}^{MHA/GQA/MQA}=2\cdot L\cdot n_{kv}\cdot d\cdot b
\]

MHA：\(n_{kv}=n_h\)；GQA：\(n_{kv}=n_h/G\)；MQA：\(n_{kv}=1\)。MLA 不按头存完整 K/V，而以压缩潜变量加 RoPE 分量存每 token 单头向量：

\[
KV_{token}^{MLA}=L\cdot(d_{kv\_lora}+d_{qk\_rope})\cdot b
\]

（若实现再把头展开/复制或加 scale/index 缓存，容量需按实际布局叠加。）稀疏注意力（DSA）存完整 KV 外加索引 K 缓存，但每次只读 top-k keys；SWA 将可读范围限制到窗口 \(W\)（池仍可保留完整序列或仅窗口分池）；线性/循环层保存与序列长度无关的定点状态并原地更新，无增长 KV。

Decode 每生成 token 的注意力计算近似 \(4 L n_h d S\) FLOPs、KV 读取 \(2 L n_{kv} d b S\) 字节（\(S\) 为可见上下文长度），故每字节 FLOP 比为：

\[
\frac{FLOP}{Byte}=\frac{2 n_h}{n_{kv} b}
\]

它不随 \(S,L,d\) 改变；MHA 在 bf16 下约 1 FLOP/B，GQA-8 约 4，MQA 约 32，说明缩小 \(n_{kv}\) 同时降低访存字节与提高该比值，是长上下文 decode 的关键杠杆（实际是否 compute-bound 还取决于硬件 ridge point）。

## 数值算例

取 \(n_h=32,d=128,b=2,L=1\)：MHA（\(n_{kv}=32\)）为 \(2\times32\times128\times2=16384\) B/token/层；GQA-8 为 4096 B（1/4）；MQA 为 512 B（1/32）；MLA（\(kvcache\) 512+RoPE 64）为 \((512+64)\times2=1152\) B（约为 MHA 的 1/14.22，GQA 的 1/3.56）。对应 FLOP/B 比（bf16）：MHA 1、GQA 4、MQA 32。SWA 窗口 \(W=4096\)、上下文 32768 时按窗口只读约 12.5% 的 KV（池若仍保留全序列，容量不一定线性下降）。数值由 `attention.py::attention_architectures` 断言核对。

## 机制与边界

- **统一注意力层**：同一实现用 `num_kv_heads`、`v_head_dim`、`sliding_window_size`、cross-attention 等参数覆盖 MHA/GQA/MLA；MLA 以 `num_kv_heads=1`、压缩 head dim 接入，在模型侧先做投影压缩与 layernorm。
- **稀疏注意力是后端+索引器**：除了主注意力核，还需 top-k 索引器与 gather/反量化；某些层共享索引或每 `cli_factor` 层重算，导致稀疏加速与索引开销需分开评估。
- **混合线性层逐层分派**：模型配置中 full 层走注意力后端，linear/recurrent 层走 GDN/KDA/Mamba2 等后端；preemption/迁移时需检查循环状态检查点，否则状态错乱。
- **SWA 子池**：滑动窗口层可解析到独立窗口池/id 空间，容量规划需分别算 full 与 SWA 池，否则一边耗尽另一边闲置。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `RadixAttention` 统一承载查询/ KV 头数、`v_head_dim`、`sliding_window_size`、cross-attention、irope 等参数：`python/sglang/srt/layers/radix_attention.py:98-160`。
- DeepSeek MLA 在模型侧计算 `kv_a_layernorm` 并以 `head_dim = kv_lora_rank + qk_rope_head_dim`、`num_kv_heads=1`、`v_head_dim=kv_lora_rank` 构造注意力：`python/sglang/srt/models/deepseek_v2.py:2190-2220`。
- DSA 稀疏后端 `DeepseekSparseAttnBackend`：`python/sglang/srt/layers/attention/dsa_backend.py:505-530`；索引器 `Indexer`：`python/sglang/srt/layers/attention/dsa/dsa_indexer.py:277-320`；共享层/`cli_factor` 规则见 `get_dsa_index_topk`：`python/sglang/srt/configs/model_config.py:426-447`。
- 混合线性注意力后端 `HybridLinearAttnBackend`：`python/sglang/srt/layers/attention/hybrid_linear_attn_backend.py:1181-1220`；模型类型识别（mamba2/GDN/KDA/lightning）见 `mambaish_config`：`python/sglang/srt/configs/hybrid_arch.py:136-152`。

## 失效模式与反例

- **"MLA/非 MLA 不支持"**：所选后端与模型架构不一致；启动应打印后端 `supports_mla` 与选择器标记，不要只改 kernel 名。
- **长上下文 OOM**：仍用 MHA 或 KV dtype 过宽；用上式估算 bytes/token 对比池容量，再决定 GQA/MLA 或 KV 量化。
- **batch=1 decode 已 HBM 受限**：MHA 的 \(n_{kv}\) 大、FLOP/B 低；GQA/MLA 可降低读取项，但不自动保证所有后端都有等价快路径（如 MLA 可能有 page_size=64 等约束）。
- **稀疏模型延迟接近稠密**：索引器/gather 未融合或 top-k 过大；分开 profile 索引与主注意力。
- **混合模型 preemption 后状态错乱**：循环/线性状态缺少检查点/回滚；检查状态池与混合配置识别。
- **页大小断言失败**：某架构后端要求特定 page size（如 FlashMLA/Indexer 常见 64），需与池配置一起检查。

## 未验证项与限制

本卡不声明具体模型或设备上的实测速度与容量，公式为解析推导；MLA 压缩维度与是否复制/量化依模型配置与实现而变，需按实际固定版本核对。旧 Wiki 中 vLLM 行号与固定树不一致处未纳入证据。

## 相关概念

- [Attention Algorithms](attention-algorithms.md)
- [Attention Data Layout](attention-data-layout.md)
- [Attention Backend Dispatch](attention-backend-dispatch.md)
- [Hybrid KV and Recurrent State](../kv-cache-state/hybrid-state.md)
- [KV Quantization](../kv-cache-state/kv-quantization.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.attention.architectures`（`knowledge/generic/mechanisms/attention/attention-architectures.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
