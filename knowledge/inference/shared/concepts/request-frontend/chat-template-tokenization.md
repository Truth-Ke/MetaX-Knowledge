---
type: Concept
title: 聊天模板与分词（Chat Template and Tokenization）
description: 请求把消息按模型聊天模板渲染、再分词成 token；模板、tokenizer 后端、多模态分支与批处理路径共同影响 token 数与 TTFT 占比。
tags:
- task.implementation
- task.debugging
- topic.model_serving
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_chat-template-tokenization
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] chat-template-tokenization
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### chat-template-tokenization
- key: sg-tokenize-one
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L1095-L1157
  locator: python/sglang/srt/managers/tokenizer_manager.py:L1095-L1157
- key: sg-batch-tokenize
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L1677-L1751
  locator: python/sglang/srt/managers/tokenizer_manager.py:L1677-L1751
- key: sg-chat-encoding
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/chat_encoding.py#L113-L157
  locator: python/sglang/srt/entrypoints/openai/chat_encoding.py:L113-L157
- key: vllm-tokenizer-patch
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/tokenizer.py#L3-L47
  locator: vllm_metax/patch/bugfix/tokenizer.py:L3-L47
- key: vllm-bytes-patch
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/bytes_to_unicode.py#L22-L52
  locator: vllm_metax/patch/bugfix/bytes_to_unicode.py:L22-L52
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/request-frontend/chat-template-tokenization.md
  locator: knowledge/generic/mechanisms/request-frontend/chat-template-tokenization.md
aliases:
- mechanism.request-frontend.chat-template
- chat rendering
- prompt tokenization
- tokenizer pool
- render/encode
- 分词与聊天模板
- Tokenization
- Chat Template and Tokenization
- 聊天模板与分词（Chat Template and Tokenization）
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
  locator: derive_checks.py:check_chat-template-tokenization
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_chat-template-tokenization
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-tokenize-one
  - sg-batch-tokenize
  - sg-chat-encoding
  locator: python/sglang/srt/managers/tokenizer_manager.py:L1095-L1157; python/sglang/srt/managers/tokenizer_manager.py:L1677-L1751; python/sglang/srt/entrypoints/openai/chat_encoding.py:L113-L157
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-tokenizer-patch
  - vllm-bytes-patch
  - pin-audit
  locator: vllm_metax/patch/bugfix/tokenizer.py:L3-L47; vllm_metax/patch/bugfix/bytes_to_unicode.py:L22-L52
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

分词把字符串映射为 token 序列，聊天模板把角色/工具/特殊标记渲染为字符串；输出 token 数是 prefill FLOPs、KV 与注意力成本的直接输入。若单请求约 `T` tokens、分词器吞吐假设 `R` tok/s，则 CPU 分词耗时约 `T/R`；相对 TTFT 的占比 `tokenize/(queue+tokenize+prefill)`。

- 推导算例（与 `derive_checks.py` 一致）：4000 字符→1000 tokens，假设分词吞吐 20k tok/s：单请求约 `50 ms`；若 TTFT=500ms，则占比约 10%（假设无排队/无缓存）。批处理算例 `64×512=32768` tokens 在同假设下约 `1638.4 ms` 串行 CPU 成本——说明高 QPS 下分词可能成为 CPU 瓶颈，需要分词缓存/多进程/批处理优化。
- 模板会增删特殊 token、系统提示与工具 schema；同一对话在不同模板/模型下 token 数不同，不能用字符数直接估计 KV。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 单请求 tokenization 路径处理文本与多模态 processor 分支；批 tokenization 路径明确拒绝多模态输入与预分词（pre-tokenized）输入 （SGLang pin，`python/sglang/srt/managers/tokenizer_manager.py:L1095-L1157`） （SGLang pin，`python/sglang/srt/managers/tokenizer_manager.py:L1677-L1751`）。
- **假设 [已核对-源码]**：`chat_encoding.py` 按模型选择特殊 chat encoder（HF 模板默认，或 DeepSeek/Kimi/Inkling 等专用编码），不是所有模型都只走 HF `apply_chat_template` （SGLang pin，`python/sglang/srt/entrypoints/openai/chat_encoding.py:L113-L157`）。
- **假设 [已核对-源码]**：vLLM-metax 补丁保留完整序列化 tokenizer 后端（decoder/pre-tokenizer）以修复 Llama/JoyAI 等，并在 Transformers v5 下为远程 tokenizer 重新注入 GPT-2 `bytes_to_unicode` 映射 （vLLM-metax pin，`vllm_metax/patch/bugfix/tokenizer.py:L3-L47`） （vLLM-metax pin，`vllm_metax/patch/bugfix/bytes_to_unicode.py:L22-L52`）。
- **反例（字符/token 比不稳定）**：中英文、代码、JSON/工具 schema、特殊 token 的 tokens/char 差异大；按字符或固定比例估长度会错判 KV/OOM。
- **反例（模板与 tokenizer 错配）**：使用错误 chat template、缺少/重复 BOS、或远程 tokenizer 缺少 decoder/byte 映射，会导致 token 序列错位、生成乱码或停止条件异常。
- **反例（多模态与批路径差异）**：批 tokenization 不支持多模态/预分词，走不同入口；把它们混用会报错或行为不同 （SGLang pin，`python/sglang/srt/managers/tokenizer_manager.py:L1677-L1751`）。
- **未验证边界**：50ms/10% 用假设吞吐；未测 MetaX 上具体 tokenizer（C++/Python/Rust 后端）与模板渲染开销。

## 机制与数据流

1. 接收消息/工具/多模态内容；按模型选择 chat encoder（HF 模板或专用实现）渲染。
2. tokenizer 分词（可能加载远程 tokenizer 配置/backend）并处理 BOS/EOS/特殊 token；多模态请求触发 processor 计算视觉 token 等。
3. 校验长度上限与是否超过 max input tokens；多模态/预分词走单请求专用路径，纯文本批量可走批 tokenization。
4. 进入调度/prefill；可选 prefix cache 按 token 命中复用 KV。
5. 输出阶段 detokenizer 反向拼接并处理停止字符串/UTF-8（见 postprocess-parsing 卡）。

## SGLang 实现证据（pin dab23465）

- 单请求 tokenization 与多模态分支 （SGLang pin，`python/sglang/srt/managers/tokenizer_manager.py:L1095-L1157`）；批 tokenization 对多模态/预分词的拒绝条件 （SGLang pin，`python/sglang/srt/managers/tokenizer_manager.py:L1677-L1751`）。
- `chat_encoding.py` 的模型专用 chat encoder 分派与 HF 模板默认路径 （SGLang pin，`python/sglang/srt/entrypoints/openai/chat_encoding.py:L113-L157`）。
- 以上为 pin 源码；未跑分词性能测试。

## vLLM-metax 实现证据（pin 2b99eff7）

- tokenizer bugfix 补丁序列化/恢复 tokenizer backend（decoder/pre-tokenizer） （vLLM-metax pin，`vllm_metax/patch/bugfix/tokenizer.py:L3-L47`）。
- `bytes_to_unicode` 补丁在 Transformers v5 远程 tokenizer 场景重新注入 GPT-2 字节映射 （vLLM-metax pin，`vllm_metax/patch/bugfix/bytes_to_unicode.py:L22-L52`）。
- 上游 vLLM tokenizer 管理与 chat template 逻辑不在本 pin；不声明其实现。

## 配置与对照

- 模型侧：chat template（模型仓库或自定义）、tokenizer 配置/backend、特殊 token；工具/推理格式也需模板配合。
- SGLang：批量 tokenization 开关/路径、跳过特殊 token 或预分词输入标志由请求/入口控制；模板编码器按模型自动选择 （SGLang pin，`python/sglang/srt/entrypoints/openai/chat_encoding.py:L113-L157`）。
- 对照：分词（字符串→token）与 detokenize（token→字符串）是不同过程；模板属于服务端请求构造，错误会体现在 token 数与停止条件。

## 诊断与限制

- 症状：相同文本 token 数与预期不符/模型答非所问 → 检查 chat template、BOS/EOS/特殊 token 与模型专用 encoder。
- 症状：生成乱码或解码异常 → 检查 tokenizer backend 完整性/bytes_to_unicode 映射与 detokenizer（见 postprocess-parsing 卡）。
- 限制：算例只用假设吞吐；不声明具体 tokenizer 的速度或模板对模型质量的影响。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [multimodal-preprocess](multimodal-preprocess.md)
- [cpu-scheduler-path](cpu-scheduler-path.md)
- [prefix-cache](../kv-cache-state/prefix-cache.md)
- [latency-throughput-goodput](../latency-throughput-goodput.md)
- [inference-request-lifecycle](../inference-request-lifecycle.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.request-frontend.chat-template`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/request-frontend/chat-template-tokenization.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `request` / `frontend` / `chat`
- 旧结构化字段（历史）：`domain=request-frontend`；`family=chat-template`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/c1692c85f16272e6b6f3de5ae4157e2f3b61fd4a>
- <https://github.com/vllm-project/vllm/commit/4ab76af1fd9a3717ecdfad53382df3e4222e5613>
- <https://github.com/vllm-project/vllm/commit/c6843d397cce339ee60ee134e484ce936fb5338d>
- <https://github.com/sgl-project/sglang/commit/cf19ae6d041eb37d6d52c24b651c8569f56e70f0>
- <https://github.com/sgl-project/sglang/commit/90396623bdd943e3da8f768ff75b9da37f009526>
- <https://github.com/sgl-project/sglang/commit/fe1bd108372c9ba2ab959fcf99cf196433d155d5>
- <https://github.com/sgl-project/sglang/commit/6405cf288103304f399074ede8529af37cfdd51c>
- <https://github.com/sgl-project/sglang/commit/3e7e6529002db8125967967e0aba394986eec27d>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `chat-template-tokenization` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-tokenize-one`：SGLang `python/sglang/srt/managers/tokenizer_manager.py:L1095-L1157`（per-request tokenization + multimodal processor branch）。
- `sg-batch-tokenize`：SGLang `python/sglang/srt/managers/tokenizer_manager.py:L1677-L1751`（batch tokenization path; disallows multimodal and pre-tokenized inputs）。
- `sg-chat-encoding`：SGLang `python/sglang/srt/entrypoints/openai/chat_encoding.py:L113-L157`（model-specific chat encoder dispatch (HF template default or DSV/Kimi/Inkling)）。
- `vllm-tokenizer-patch`：vLLM-metax `vllm_metax/patch/bugfix/tokenizer.py:L3-L47`（preserve complete serialized tokenizer backend (decoder/pre-tokenizer) for Llama/JoyAI）。
- `vllm-bytes-patch`：vLLM-metax `vllm_metax/patch/bugfix/bytes_to_unicode.py:L22-L52`（re-inject GPT-2 bytes_to_unicode for remote tokenizers under Transformers v5）。
