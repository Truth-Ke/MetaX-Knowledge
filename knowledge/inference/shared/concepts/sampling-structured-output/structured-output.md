---
type: Concept
title: 结构化输出（Structured Output）
description: 用文法/JSON schema 约束解码，通过 token 位掩码屏蔽非法 token 并随接受 token 推进文法状态；编译、缓存与多字符 token 边界是核心约束。
tags:
- task.implementation
- task.validation
- topic.model_serving
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_structured-output
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] structured-output
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### structured-output
- key: sg-xgrammar-class
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/xgrammar_backend.py#L75-L137
  locator: python/sglang/srt/constrained/xgrammar_backend.py:L75-L137
- key: sg-grammar-manager
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L28-L68
  locator: python/sglang/srt/constrained/grammar_manager.py:L28-L68
- key: sg-grammar-scheduler
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L2313-L2321
  locator: python/sglang/srt/managers/scheduler.py:L2313-L2321
- key: sg-grammar-req
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L3196-L3207
  locator: python/sglang/srt/managers/scheduler.py:L3196-L3207
- key: vllm-pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: sources/evidence/serving/pin_catalog.md:L336-L346
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/sampling-structured-output/structured-output.md
  locator: knowledge/generic/mechanisms/sampling-structured-output/structured-output.md
aliases:
- mechanism.sampling-structured-output.structured
- Constrained Decoding
- Grammar-Guided Decoding
- JSON Schema
- Regex Constraint
- Token Masking
- XGrammar
- Guidance
- LLGuidance
- 结构化输出
- 受限解码
- Structured Output
- 结构化输出（Structured Output）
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
  locator: derive_checks.py:check_structured-output
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_structured-output
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-xgrammar-class
  - sg-grammar-manager
  - sg-grammar-scheduler
  - sg-grammar-req
  locator: python/sglang/srt/constrained/xgrammar_backend.py:L75-L137; python/sglang/srt/constrained/grammar_manager.py:L28-L68; python/sglang/srt/managers/scheduler.py:L2313-L2321
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: doc
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - pin-audit
  locator: pin_catalog.md:### structured-output
  note: 在 vLLM-metax pin 未找到对应插件实现；该 pin 仅含插件，不存在上游 core 对照断言。
gaps: []
---
## 第一性原理与推导

在每步采样前，文法/自动机给出当前状态允许的 token 集合 `A(state)`，把不在集合内的 logits 置为 `-∞`（掩码），再对允许集合计算概率并采样：`q_i = p_i / Σ_{j∈A} p_j`（允许集合内重归一化）；选中 token 后按文法转移更新状态（可能涉及 tokenizer 多字符边界）。

- 推导算例（与 `derive_checks.py` 一致）：词表 `["{", '"a"', ":", "1", "}", "x"]`；在 value 状态只允许 token `"1"`（索引 3）。原始 logits 为 `[1,1,1,2,1,1]`（未约束 softmax 中 `"1"` 概率约 `0.3522`，其余各约 `0.1296`）；掩码后只保留索引 3，受约束分布为 `[0,0,0,1,0,0]`，允许质量 `0.3522`——约束会显著改变分布，必须在采样前应用。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang xgrammar 后端分配/填充 token bitmask，并实现 `accept_token`、`rollback` 等状态推进/回退接口 （SGLang pin，`python/sglang/srt/constrained/xgrammar_backend.py:L75-L137`）。
- **假设 [已核对-源码]**：`GrammarManager` 管理文法编译队列并与调度器集成；scheduler 持有它并处理文法请求；编译未完成时请求可能被暂存而不进入普通调度 （SGLang pin，`python/sglang/srt/constrained/grammar_manager.py:L28-L68`） （SGLang pin，`python/sglang/srt/managers/scheduler.py:L2313-L2321`） （SGLang pin，`python/sglang/srt/managers/scheduler.py:L3196-L3207`）。
- **假设 [已核对-源码]**：vLLM-metax 插件 pin 审计未发现 grammar/structured_output 实现（关键词无相关命中） （pin 审计 `sources/evidence/serving/pin_catalog.md`）；上游 vLLM 的结构化输出组件不在本 pin。
- **反例（tokenizer 多字符/跨边界）**：一个 token 可包含多个字符（甚至跨越 grammar 终结/转义/JSON 结构）；文法必须按 tokenizer 词表预编译/解析 token 串，否则允许集可能错误（放过非法或屏蔽合法）。
- **反例（编译/缓存开销与阻塞）**：每个新 schema/文法需要编译；首次请求可能等待编译暂存，高基数 schema 会占内存/CPU；编译失败需返回正确错误而不是回退无约束输出。
- **反例（掩码格式/后端差异）**：位掩码在词表大小、padding、并行/后端之间布局不同；需要与采样器一致；只在前端做字符串校验不能阻止生成非法 JSON。
- **未验证边界**：玩具状态机仅说明掩码/重归一化；未测 SGLang xgrammar 在 MetaX 上的正确性/延迟，也不声明支持所有 JSON schema/grammar 特性。

## 机制与数据流

1. 请求携带 grammar/JSON schema/正则等约束；进入文法编译（可能异步/队列），编译为 tokenizer-aware 自动机/位掩码生成器。
2. 请求获准调度后，每步采样前根据当前状态生成/填充位掩码，将非法 token logits 屏蔽，再由采样器采样。
3. 选中 token 后推进状态（`accept_token`）；若需回退/重算（如投机/验证拒绝）调用 rollback 恢复文法状态。
4. 结束时校验终止状态；编译/解析错误返回错误响应；可缓存已编译文法。
5. 观测：文法编译队列/失败、掩码填充耗时、约束拒绝/空允许集、输出合法性。

## SGLang 实现证据（pin dab23465）

- xgrammar 后端的 bitmask 分配、填充、`accept_token`/`rollback` （SGLang pin，`python/sglang/srt/constrained/xgrammar_backend.py:L75-L137`）。
- `GrammarManager` 编译队列与 scheduler 集成、请求暂存逻辑 （SGLang pin，`python/sglang/srt/constrained/grammar_manager.py:L28-L68`） （SGLang pin，`python/sglang/srt/managers/scheduler.py:L2313-L2321`） （SGLang pin，`python/sglang/srt/managers/scheduler.py:L3196-L3207`）。
- 以上为 pin 源码；未跑约束解码正确性测试。

## vLLM-metax 实现证据（pin 2b99eff7）

- `pin_catalog.md` 审计显示插件无 grammar/structured_output 代码；不声明插件提供该能力 （pin 审计 `sources/evidence/serving/pin_catalog.md`）。
- 若部署依赖上游 vLLM 或网关的约束解码，需要另找对应版本源码证据，不能由本 pin 推断。

## 配置与对照

- SGLang：通过请求的 constrained/grammar 参数选择后端与 schema/文法；后端由 xgrammar 等实现（见 （SGLang pin，`python/sglang/srt/constrained/xgrammar_backend.py:L75-L137`）），编译管理在 scheduler/GrammarManager。
- 对照：logits 处理/惩罚（见 sampling 卡）与掩码可共同作用；字符串级后处理/JSON 解析（见 postprocess-parsing 卡）不是约束解码，非法输出只能被事后发现。
- 设计检查：文法是否 tokenizer-aware、是否支持流式/回退、编译缓存上限与失败语义、位掩码与所选采样后端兼容。

## 诊断与限制

- 症状：输出违反 schema/卡在空允许集 → 检查 grammar 与 tokenizer 词表是否匹配、编译状态、状态推进/rollback 与掩码填充。
- 症状：首请求延迟高/内存涨 → 检查文法编译队列与缓存策略、schema 基数。
- 限制：不声明任何 MetaX 上结构化输出支持/性能；不把 SGLang 源码能力移植为 vLLM-metax 插件能力；不发明未核对的后端特性。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.sampling-structured-output.structured`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/sampling-structured-output/structured-output.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `sampling` / `structured` / `output`
- 旧结构化字段（历史）：`domain=sampling-structured-output`；`family=structured-output`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/46d94c97ce051f4038f921bf6965310fb727355a>
- <https://github.com/vllm-project/vllm/commit/9323a3153b20d4a2ca7ac04a2784609d6ce656e0>
- <https://github.com/vllm-project/vllm/commit/7e6544c7978364fcb8178f4ab8b1325e45880aa9>
- <https://github.com/vllm-project/vllm/commit/c4f2bb4abbdbad9ed5b0a71acd0bd585056eeab8>
- <https://github.com/sgl-project/sglang/commit/b83d28a905e74c789fff73f736a7a6980f8ea668>
- <https://github.com/sgl-project/sglang/commit/b77a02cdfdb4cd58be3ebc6a66d076832c309cfc>
- <https://github.com/sgl-project/sglang/commit/935cda944b82d4828e9efb6606cd449afa4cd71c>
- <https://github.com/sgl-project/sglang/commit/98ef99e6ef13e5fcc859d93b8f5499fa18df6806>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `structured-output` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-xgrammar-class`：SGLang `python/sglang/srt/constrained/xgrammar_backend.py:L75-L137`（token bitmask allocation, fill_vocab_mask, accept_token, rollback）。
- `sg-grammar-manager`：SGLang `python/sglang/srt/constrained/grammar_manager.py:L28-L68`（grammar backend compilation queue integrated with scheduler）。
- `sg-grammar-scheduler`：SGLang `python/sglang/srt/managers/scheduler.py:L2313-L2321`（scheduler owns GrammarManager and processes grammar requests）。
- `sg-grammar-req`：SGLang `python/sglang/srt/managers/scheduler.py:L3196-L3207`（grammar compilation can hold request before scheduling）。
- `vllm-pin-audit`：`sources/evidence/serving/pin_catalog.md:L336-L346`（pin keyword audit: grammar/structured_output absent from vLLM-metax plugin）。
