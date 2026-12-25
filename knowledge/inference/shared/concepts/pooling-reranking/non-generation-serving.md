---
type: Concept
title: 非生成式服务（Non-generation Serving）
description: 嵌入、分类、打分与重排只做一次前向、输出向量或标量，不走自回归 decode；但请求路径、池化和 KV 使用仍取决于实现配置。
tags:
- task.design
- topic.model_serving
- topic.model_architecture
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_non-generation-serving
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] non-generation-serving
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### non-generation-serving
- key: sg-prefill-only-kv
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L177-L189
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L177-L189
- key: sg-serving-embedding
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_embedding.py#L28-L65
  locator: python/sglang/srt/entrypoints/openai/serving_embedding.py:L28-L65
- key: sg-serving-rerank
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_rerank.py#L86-L130
  locator: python/sglang/srt/entrypoints/openai/serving_rerank.py:L86-L130
- key: vllm-pooling-iface
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/interfaces_base.py#L151-L208
  locator: vllm_metax/models/interfaces_base.py:L151-L208
- key: vllm-clip-pooling
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/clip.py#L775-L853
  locator: vllm_metax/models/clip.py:L775-L853
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/pooling-reranking/non-generation-serving.md
  locator: knowledge/generic/mechanisms/pooling-reranking/non-generation-serving.md
aliases:
- mechanism.pooling-reranking.non-generation
- embedding serving
- reranker serving
- encoder-only serving
- 非生成式推理
- Embedding/Rerank 服务
- Non-generation Serving
- 非生成式服务（Non-generation Serving）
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
  locator: derive_checks.py:check_non-generation-serving
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_non-generation-serving
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-prefill-only-kv
  - sg-serving-embedding
  - sg-serving-rerank
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L177-L189; python/sglang/srt/entrypoints/openai/serving_embedding.py:L28-L65; python/sglang/srt/entrypoints/openai/serving_rerank.py:L86-L130
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-pooling-iface
  - vllm-clip-pooling
  - pin-audit
  locator: vllm_metax/models/interfaces_base.py:L151-L208; vllm_metax/models/clip.py:L775-L853
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

生成式服务按 token 逐步解码；非生成式模型对完整输入做一次前向，然后池化/打分头输出一个向量或标量。若模型参数量 `P`、输入 token 数 `S`，仅线性层 FLOPs 约 `2·P·S`；注意力再按 `S²` 增长；没有 `N_out` 步自回归 decode。

- 推导算例（与 `derive_checks.py` 一致）：假设 `P=3×10⁸, S=384`，线性部分 FLOPs `2×3e8×384 = 2.304×10¹¹`；BF16 权重约 `600 MB`。若该路径能跳过 KV 分配，则无需按输出长度增长 KV；若仍走通用 prefill 路径，KV 占位/分配可能照常发生（见下方条件）。
- 非生成式服务的主要成本是：输入长度/批大小带来的 prefill 计算与激活峰值、权重读取，以及输出 pooling/后处理；吞吐随 batch 与序列打包提升，但受最大序列长度与 padding 影响。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 的 `prefill_only_disable_kv_cache` 仅在严格条件下可跳过物理 KV（当前要求 `--is-embedding`、`--chunked-prefill-size=-1`、`--disable-radix-cache`、FA prefill 后端、非 FP4 KV 等）；文档同时说明其他 prefill-only 工作负载（scoring/MIS 等）的 attention 仍可能使用 paged KV，暂不适用 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L177-L189`）。
- **反例（“embedding 一定不分配 KV”）**：不满足上述条件时仍可能分配/使用 KV 占位；不能用“embedding 无 decode”推断显存就等于权重+激活。
- **假设 [已核对-源码]**：SGLang 重排入口检测三种后端：多模态/文本 decoder 风格（`vl_decoder`/`text_decoder`）与 cross-encoder（`cross_encoder`）；Qwen3 decoder 风格用 yes/no 概率计算分数，cross-encoder 把 query-document 对转成 embedding 请求 （SGLang pin，`python/sglang/srt/entrypoints/openai/serving_rerank.py:L86-L130`）。
- **假设 [已核对-源码]**：vLLM-metax 的 pooling 模型接口声明 `score_type` 可为 `bi-encoder`（embed）、`cross-encoder`（score）或 `late-interaction`（token_embed）；这是模型接口分类，不是性能保证 （vLLM-metax pin，`vllm_metax/models/interfaces_base.py:L151-L208`）。
- **未验证边界**：本卡未运行 embedding/rerank 模型；FLOPs 算例只覆盖稠密线性层，不含注意力、视觉/CNN 或池化头成本。

## 机制与数据流

1. 入口校验输入（为空/空白处理、encoding_format；embedding 批量输入等） （SGLang pin，`python/sglang/srt/entrypoints/openai/serving_embedding.py:L28-L65`）。
2. 模板/tokenize（交叉编码器把 query+document 拼成输入；decoder reranker 渲染对话模板并取 yes/no 概率）。
3. 前向：对完整序列做 prefill/编码；按模型选择池化位置（LAST/CLS/MEAN 或自定义）并可选归一化/维度截断。
4. 输出：embedding 可 float/base64 序列化；rerank 返回分数与排序；分类/打分返回 logits/score。
5. 可选 `prefill_only_disable_kv_cache` 等路径避免 KV 池占用（需满足约束），或按模型使用统一 prefill 路径。

## SGLang 实现证据（pin dab23465）

- prefill-only 跳过 KV 的开关与条件写在调度配置说明中 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L177-L189`）。
- embedding 处理器校验输入、处理多模态/模板输入并序列化 float/base64 响应 （SGLang pin，`python/sglang/srt/entrypoints/openai/serving_embedding.py:L28-L65`）。
- rerank 后端检测返回 `vl_decoder|text_decoder|cross_encoder`；`_qwen3_rerank_score` 用 `p_yes/(p_yes+p_no)` 计算分数 （SGLang pin，`python/sglang/srt/entrypoints/openai/serving_rerank.py:L86-L130`）。
- 以上为 pin 源码；未运行服务。

## vLLM-metax 实现证据（pin 2b99eff7）

- 插件 `interfaces_base.py` 定义 pooling 模型接口与 score_type（bi-encoder/cross-encoder/late-interaction）说明；`pooler` 仅在 TP rank 0 调用是其接口注释事实 （vLLM-metax pin，`vllm_metax/models/interfaces_base.py:L151-L208`）。
- `models/clip.py` 的 CLIPEmbeddingModel 使用 `@default_pooling_type(seq_pooling_type="LAST")` 与 `DispatchPooler.for_embedding`，支持文本/图像编码 （vLLM-metax pin，`vllm_metax/models/clip.py:L775-L853`）。
- 上游 vLLM serving API/调度核心不在本 pin；不声明其具体请求路径或指标。

## 配置与对照

- SGLang：embedding 模式标志/`--is-embedding`（字段说明在调度配置；相关 prefill-only 条件见 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L177-L189`））；`--chunked-prefill-size=-1`、`--disable-radix-cache` 等条件配合使用需按源码核对。
- 模型侧：池化类型、归一化、matryoshka 维度与 score head 由模型实现决定；同一个 checkpoint 若被错误当作生成模型加载，接口/输出语义会不同。
- 对照：embedding/rerank 没有 decode 步骤；判定“预填充”仍可能受 chunked prefill/前缀缓存/最大序列限制影响。

## 诊断与限制

- 症状：embedding 服务实际占用与预期 KV 不符 → 检查是否满足 prefill-only 跳过 KV 的全部条件，或是否仍有其他池/缓存分配。
- 症状：rerank 分数异常 → 检查模板/后端类型（vl_decoder/text_decoder/cross_encoder）与 yes/no 概率归一化。
- 限制：不声明任何 MetaX 上 embedding/rerank 吞吐；不把 FLOPs 算例当作性能预测。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.pooling-reranking.non-generation`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/pooling-reranking/non-generation-serving.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `pooling` / `reranking` / `non` / `generation`
- 旧结构化字段（历史）：`domain=pooling-reranking`；`family=reranking`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P2`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/46d81d69511ac11f27d19af80d19dd7b2cce8613>
- <https://github.com/vllm-project/vllm/commit/271941177dba39fbb1c6f8dc2d386d5b69e63a95>
- <https://github.com/vllm-project/vllm/commit/16332714512d30a134f8a14840352c4856367b2a>
- <https://github.com/vllm-project/vllm/commit/65a886c69f44cf446d6afa03315f39590ccd843e>
- <https://github.com/vllm-project/vllm/commit/e6e84f350c647c6e76dad2e39b08cb85e17f1272>
- <https://github.com/sgl-project/sglang/commit/22faf9fef8048731863fb64c68cae2ab42b9fa4f>
- <https://github.com/sgl-project/sglang/commit/6218bc134965f537be351c60c758995ea1be0aa7>
- <https://github.com/vllm-project/vllm/commit/7b01d97a22c977aaad2f38fa03cd11742d2893e8>
- <https://github.com/vllm-project/vllm/commit/79bb395eea64dbfef99a55f010d2854db71f8571>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `non-generation-serving` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-prefill-only-kv`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L177-L189`（embedding prefill-only can skip physical KV cache under strict flags）。
- `sg-serving-embedding`：SGLang `python/sglang/srt/entrypoints/openai/serving_embedding.py:L28-L65`（embedding request validation/serialization path）。
- `sg-serving-rerank`：SGLang `python/sglang/srt/entrypoints/openai/serving_rerank.py:L86-L130`（rerank backends: vl_decoder/text_decoder/cross_encoder）。
- `vllm-pooling-iface`：vLLM-metax `vllm_metax/models/interfaces_base.py:L151-L208`（pooling model interface and score_type bi/cross-encoder/late-interaction）。
- `vllm-clip-pooling`：vLLM-metax `vllm_metax/models/clip.py:L775-L853`（CLIP embedding model declares LAST pooling and DispatchPooler）。
