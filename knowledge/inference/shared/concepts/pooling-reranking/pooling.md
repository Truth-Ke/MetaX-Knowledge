---
type: Concept
title: 池化（Pooling）
description: 引擎持有扁平 [总token, hidden] 激活，池化层按变长序列切段取 LAST/CLS/MEAN 并可选归一化、维度截断与多位置/稀疏读出。
tags:
- task.implementation
- task.validation
- topic.model_serving
- topic.model_architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_pooling
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] pooling
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### pooling
- key: sg-pool-hidden
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/pooler.py#L46-L83
  locator: python/sglang/srt/layers/pooler.py:L46-L83
- key: sg-pooler-class
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/pooler.py#L233-L290
  locator: python/sglang/srt/layers/pooler.py:L233-L290
- key: sg-score-pool
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/pooler.py#L155-L212
  locator: python/sglang/srt/layers/pooler.py:L155-L212
- key: sg-embedding
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_embedding.py#L28-L58
  locator: python/sglang/srt/entrypoints/openai/serving_embedding.py:L28-L58
- key: vllm-clip-pooling
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/clip.py#L775-L853
  locator: vllm_metax/models/clip.py:L775-L853
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/pooling-reranking/pooling.md
  locator: knowledge/generic/mechanisms/pooling-reranking/pooling.md
aliases:
- mechanism.pooling-reranking.pooling
- sequence pooling
- CLS pooling
- mean pooling
- last-token pooling
- 序列池化
- Pooling 语义
- Pooling
- 池化（Pooling）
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
  locator: derive_checks.py:check_pooling
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_pooling
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-pool-hidden
  - sg-pooler-class
  - sg-score-pool
  - sg-embedding
  locator: python/sglang/srt/layers/pooler.py:L46-L83; python/sglang/srt/layers/pooler.py:L233-L290; python/sglang/srt/layers/pooler.py:L155-L212
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-clip-pooling
  - pin-audit
  locator: vllm_metax/models/clip.py:L775-L853
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

变长 batch 的前向输出是扁平 token 矩阵 `H ∈ R^{ΣL_i × d}`，池化把第 `i` 段 `H[offset_i : offset_i+L_i]` 映射为一个向量 `e_i`。三种基础语义：

- LAST：取每段最后一个 token，索引 `cumsum(L)-1`；
- CLS：取每段第一个 token，索引为各段起点 `offset_i`；
- MEAN：段内求和除以长度 `L_i`。

推导算例（与 `derive_checks.py` 一致）：三段长度 `[3,5,2]`、`d=2`，扁平行 `[0,1]... [9,11]` 时，LAST 索引 `[2,7,9]`，CLS 索引 `[0,3,8]`；按段求均值得到 `[ [1.0,11.0], [5.0,15.0], [8.5,18.5] ]`。若错误地用一个全局均值或包含 padding 的向量求均值，短序列会被长序列/填充稀释。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `pool_hidden_states` 用 `cumsum(extend_seq_lens)-1` 取 LAST、用各段起点取 CLS、用分段 cumsum 相减再除 `prompt_lens` 取 MEAN （SGLang pin，`python/sglang/srt/layers/pooler.py:L46-L83`）。
- **假设 [已核对-源码]**：`Pooler` 在池化后可做 matryoshka 维度截断（所有请求同维度则直接切片，不同则逐张量切片）以及 `L2 normalize`；归一化会改变向量范数与相似度/检索分数 （SGLang pin，`python/sglang/srt/layers/pooler.py:L233-L290`）。
- **反例（池化语义错配）**：把 MEAN 模型按 LAST 取 token、或把已训练带特殊尾 token 的模型截断到最后特殊 token 之外，会得到错误表示；池化类型必须与模型训练/配置一致。
- **反例（padding 未屏蔽）**：若实现把 batch padding 也纳入 MEAN/attention mask，均值与注意力会被填充 token 污染；SGLang 的扁平 ragged 表示隐含按 `extend_seq_lens` 切段，但其他路径（如自定义模型或 cross-encoder）必须自行处理 mask。
- **假设 [已核对-源码]**：`score_and_pool` 支持 MIS 分隔符前位置读出与 setwise 多位置读出；这类任务不是“每序列一个固定 token”，需按前向提供的 delimiter/position 列表取 hidden states 再过 score head （SGLang pin，`python/sglang/srt/layers/pooler.py:L155-L212`）。
- **未验证边界**：不同模型的 pooled hidden 维度、激活函数、归一化（是否 L2、是否零中心）不同；本卡不验证模型精度。

## 机制与数据流

1. 模型把变长输入打包为扁平 token 前向，`extend_seq_lens` 记录每段长度；输出 hidden states（或先进入任务头）。
2. 池化层按 LAST/CLS/MEAN 或特殊位置列表提取每段表示；同时可选 matryoshka 维度截断与 L2 归一化。
3. 分类/打分头在池化向量上输出 logits/score；cross-encoder 可能先对完整 query+doc 序列池化再经分类头与激活函数。
4. 服务层把向量序列化为 float/base64，或把分数排序返回；embedding 请求不需要 detokenize。

## SGLang 实现证据（pin dab23465）

- `pool_hidden_states` 给出 LAST/CLS/MEAN 的精确索引与求均值实现 （SGLang pin，`python/sglang/srt/layers/pooler.py:L46-L83`）。
- `Pooler.forward` 处理 matryoshka dimensions 与 normalize；`EmbeddingPoolerOutput` 可包含 pooled_hidden_states 供下游任务头/多位置场景使用 （SGLang pin，`python/sglang/srt/layers/pooler.py:L233-L290`）。
- `score_and_pool` 支持 MIS delimiter 位置与 setwise token 位置读出 （SGLang pin，`python/sglang/srt/layers/pooler.py:L155-L212`）。
- embedding 服务层负责请求校验/输出序列化 （SGLang pin，`python/sglang/srt/entrypoints/openai/serving_embedding.py:L28-L58`）。
- 以上是 pin 源码；未运行模型核对数值。

## vLLM-metax 实现证据（pin 2b99eff7）

- `models/clip.py` 的 `CLIPEmbeddingModel` 用 `@default_pooling_type(seq_pooling_type="LAST")`，采用 `DispatchPooler.for_embedding`，并在获取图像特征时依据 pooling type 选择 vision feature select strategy （vLLM-metax pin，`vllm_metax/models/clip.py:L775-L853`）。
- 该 pin 的 pooling 相关实现主要是模型适配与接口声明；上游 vLLM 通用 Pooler/serving 调度不在本 pin 中。

## 配置与对照

- SGLang 的池化类型/归一化由具体模型类构造 `Pooler` 时决定（如 LAST/CLS/MEAN、`normalize=True/False`），没有统一全局开关覆盖所有模型 （SGLang pin，`python/sglang/srt/layers/pooler.py:L233-L290`）。
- vLLM-metax 侧重模型接口默认 pooling type 与 `DispatchPooler` 配置 （vLLM-metax pin，`vllm_metax/models/clip.py:L775-L853`）。
- 对照：bi-encoder（各自 embed 后相似度）与 cross-encoder（拼接后一次打分）的池化/头结构不同；MIS/setwise 读出不是单向量池化。

## 诊断与限制

- 症状：检索/分类精度异常 → 先核对模型要求的 pooling type、归一化、截断维度与特殊 token 位置；再检查 padding/delimiter 索引是否按 ragged 长度计算。
- 症状：batch 改变导致 embedding 轻微变化（浮点/归一化/量化） → 检查 padding、mask 与批处理内核；池化索引本身若按长度切段应不依赖其他请求。
- 限制：本卡只证明池化索引算术与 pin 源码结构；不声明模型质量、跨模型兼容或性能。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.pooling-reranking.pooling`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/pooling-reranking/pooling.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `pooling` / `reranking`
- 旧结构化字段（历史）：`domain=pooling-reranking`；`family=pooling`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/eeec9e339005d887e0064f7b3e7771295ecd68e7>
- <https://github.com/vllm-project/vllm/commit/7b01d97a22c977aaad2f38fa03cd11742d2893e8>
- <https://github.com/vllm-project/vllm/commit/3bc0f430883c575d4076280d8d10d77cd4bfc07c>
- <https://github.com/vllm-project/vllm/commit/16332714512d30a134f8a14840352c4856367b2a>
- <https://github.com/sgl-project/sglang/commit/6d0d305f198088227d258a470e54aaf5e5b95263>
- <https://github.com/sgl-project/sglang/commit/a8e3a534a47b8748627cccf8b4c3ef1d8f07dfd6>
- <https://github.com/sgl-project/sglang/commit/9fc3e8aac7422826a7fad3477ddafe74e03e6420>
- <https://github.com/vllm-project/vllm/commit/79bb395eea64dbfef99a55f010d2854db71f8571>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `pooling` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-pool-hidden`：SGLang `python/sglang/srt/layers/pooler.py:L46-L83`（LAST via cumsum-1, CLS via offsets, MEAN via segmented cumsum）。
- `sg-pooler-class`：SGLang `python/sglang/srt/layers/pooler.py:L233-L290`（normalize and matryoshka dim truncation after pooling）。
- `sg-score-pool`：SGLang `python/sglang/srt/layers/pooler.py:L155-L212`（MIS delimiter positions and setwise multi-position readout）。
- `sg-embedding`：SGLang `python/sglang/srt/entrypoints/openai/serving_embedding.py:L28-L58`（embedding API response serialization）。
- `vllm-clip-pooling`：vLLM-metax `vllm_metax/models/clip.py:L775-L853`（vLLM-metax CLIP embedding uses LAST pooling and DispatchPooler）。
