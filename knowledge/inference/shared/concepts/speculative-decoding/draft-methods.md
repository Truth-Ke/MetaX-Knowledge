---
type: Concept
title: 草稿方法（Draft Methods）
description: 投机解码的 draft 生成方式（n-gram、EAGLE/EAGLE3、MTP、DFLASH、UNO、DSPARK、STANDALONE、FROZEN_KV_MTP 等）在训练、词表、树形/KV 成本与兼容性上不同。
tags:
- task.design
- task.lookup
- topic.speculative_decoding
- topic.model_architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_draft-methods
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] draft-methods
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### draft-methods
- key: sg-spec-algorithms
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/spec_info.py#L30-L60
  locator: python/sglang/srt/speculative/spec_info.py:L30-L60
- key: sg-spec-fields
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/spec.py#L29-L61
  locator: python/sglang/srt/arg_groups/fields/spec.py:L29-L61
- key: sg-spec-registry
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/spec_registry.py#L24-L61
  locator: python/sglang/srt/speculative/spec_registry.py:L24-L61
- key: sg-ngram-worker
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/ngram_worker.py#L80-L127
  locator: python/sglang/srt/speculative/ngram_worker.py:L80-L127
- key: vllm-mtp
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/deepseek_mtp.py#L36-L116
  locator: vllm_metax/models/deepseek_mtp.py:L36-L116
- key: vllm-dspark
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/qwen3_dspark.py#L2-L26
  locator: vllm_metax/models/qwen3_dspark.py:L2-L26
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/speculative-decoding/draft-methods.md
  locator: knowledge/generic/mechanisms/speculative-decoding/draft-methods.md
aliases:
- mechanism.speculative-decoding.draft
- Draft Proposal
- Draft Model
- EAGLE
- EAGLE-2
- EAGLE2
- EAGLE-3
- EAGLE3
- MTP
- N-gram Draft
- Suffix Decoding
- DFlash
- DSpark
- 草稿方法
- Draft Algorithms
- Draft Methods
- 草稿方法（Draft Methods）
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
  locator: derive_checks.py:check_draft-methods
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_draft-methods
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-spec-algorithms
  - sg-spec-fields
  - sg-spec-registry
  - sg-ngram-worker
  locator: python/sglang/srt/speculative/spec_info.py:L30-L60; python/sglang/srt/arg_groups/fields/spec.py:L29-L61; python/sglang/srt/speculative/spec_registry.py:L24-L61
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-mtp
  - vllm-dspark
  - pin-audit
  locator: vllm_metax/models/deepseek_mtp.py:L36-L116; vllm_metax/models/qwen3_dspark.py:L2-L26
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

投机一步收益来自 draft 提出的 `k` 个候选被目标模型并行验证后接受的 `E[accepted]` 个 token；每步产出 `1+E[accepted]`（含目标模型保底 token）。若接受概率常数 `α`，`E=Σ_{i=1..k} α^i`；成本近似 `k×draft_step + verify_window`，相对单 token 目标步时延的比值决定收益。

- 推导算例（与 `derive_checks.py` 一致）：`k=3`、假设目标步时延 5ms/token、近似 `step_ms = k×draft_ms + 5ms`、`speedup = (1+E) × 5 / step_ms`：
  - ngram：`draft_ms=0.1, α=0.3` → 接受 0.417，2.843? 算例输出 tokens_step 1.417，step 5.3ms，speedup 1.337；
  - eagle：`draft_ms=1.0, α=0.7` → 接受 1.533，tokens 2.533，step 8.0ms，speedup 1.583；
  - mtp：`draft_ms=0.5, α=0.6` → 接受 1.176，tokens 2.176，step 6.5ms，speedup 1.674。
  仅为**示意成本模型**，非实测；高接受率需覆盖 draft/verify 成本才获益。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `SpeculativeAlgorithm` 内置算法包括 DFLASH、UNO、DSPARK、EAGLE、EAGLE3、FROZEN_KV_MTP、STANDALONE、NGRAM （SGLang pin，`python/sglang/srt/speculative/spec_info.py:L30-L60`）；投机字段文档列出不同算法选项与 draft model path 要求 （SGLang pin，`python/sglang/srt/arg_groups/fields/spec.py:L29-L61`）；spec registry 允许插件注册 duck-type 的投机算法 （SGLang pin，`python/sglang/srt/speculative/spec_registry.py:L24-L61`）；n-gram worker 实现基于 n-gram 的 draft （SGLang pin，`python/sglang/srt/speculative/ngram_worker.py:L80-L127`）。
- **假设 [已核对-源码]**：vLLM-metax 有 MetaX MTP draft block（绑定 MACA decoder 与 BF16/INT8 indexer loader） （vLLM-metax pin，`vllm_metax/models/deepseek_mtp.py:L36-L116`）；DSpark 使用并行 block draft + Markov head + confidence head （vLLM-metax pin，`vllm_metax/models/qwen3_dspark.py:L2-L26`）。
- **反例（算例/加速比外推）**：draft 训练质量、接受率随位置/请求下降、verify 的树/块复杂度、KV 与内存带宽、batch 大小、tokenizer/词表兼容性都会改变结果；数字仅示意，不能承诺速度。
- **反例（draft 方法可任意互换）**：EAGLE/MTP/DSpark 需特定模型权重/架构/训练与加载（如 MTP block、DSpark heads）；n-gram 无参数但对重复性文本才有效（α 低）；跨 tokenizer/词表需处理映射与兼容。
- **反例（draft 成本低/树宽免费）**：树形/多候选验证增加目标前向与 KV/内存成本；draft 模型本身也占显存/计算。
- **未验证边界**：未在 MetaX 上测任何 draft 方法接受率/加速；不推断某个模型应选哪种 draft。

## 机制与数据流

1. 选择算法：n-gram/模型型（EAGLE、MTP、DFLASH、DSpark 等）及 draft 模型权重/配置；检查目标模型/词表/架构兼容。
2. Draft 阶段：生成 `k` 个候选 token（或树/并行 block）；可能维护独立 draft KV/内存池（见 speculative-runtime 卡）。
3. Verify 阶段：目标模型并行验证候选并抽样/接受（见 verification-acceptance 卡）；按接受长度更新统计（自适应见 adaptive-speculation 卡）。
4. 接受 token 写入生成流/KV；未接受部分丢弃；循环直到停止/长度上限。
5. 观测：各算法接受率/接受长度、draft/verify 耗时、额外显存、兼容性/回退日志。

## SGLang 实现证据（pin dab23465）

- 内置投机算法枚举、配置字段与插件注册表 （SGLang pin，`python/sglang/srt/speculative/spec_info.py:L30-L60`） （SGLang pin，`python/sglang/srt/arg_groups/fields/spec.py:L29-L61`） （SGLang pin，`python/sglang/srt/speculative/spec_registry.py:L24-L61`）；n-gram worker 实现 （SGLang pin，`python/sglang/srt/speculative/ngram_worker.py:L80-L127`）。
- 以上为 pin 源码；未运行 draft 基准。

## vLLM-metax 实现证据（pin 2b99eff7）

- `models/deepseek_mtp.py` 的 MTP draft block 与 MACA decoder/indexer 加载适配 （vLLM-metax pin，`vllm_metax/models/deepseek_mtp.py:L36-L116`）。
- `models/qwen3_dspark.py` 的 DSpark 并行 block draft/Markov head/confidence head （vLLM-metax pin，`vllm_metax/models/qwen3_dspark.py:L2-L26`）。
- 上游 vLLM 通用 draft 调度/验证核心不在本 pin；不声明其他方法支持。

## 配置与对照

- SGLang：投机算法选择/`--speculative-algorithm` 等字段、draft model path、树/n-gram 参数（见 （SGLang pin，`python/sglang/srt/arg_groups/fields/spec.py:L29-L61`） （SGLang pin，`python/sglang/srt/speculative/ngram_worker.py:L80-L127`））；插件可注册自定义算法（见 （SGLang pin，`python/sglang/srt/speculative/spec_registry.py:L24-L61`））。
- vLLM-metax：MTP/DSpark 适配模型与加载器/置信度头（见 （vLLM-metax pin，`vllm_metax/models/deepseek_mtp.py:L36-L116`） （vLLM-metax pin，`vllm_metax/models/qwen3_dspark.py:L2-L26`））；其他算法未在本 pin 核对。
- 对照：n-gram 无需训练、低成本但对重复文本敏感；EAGLE/MTP 需训练/权重与目标前向耦合；DFLASH/DSpark 为并行/多 token draft 设计（具体实现见源码）；选择需测接受率×成本与显存。

## 诊断与限制

- 症状：投机无收益/变慢 → 查接受率、draft/verify 耗时、k/树宽与 batch；低接受率或重 draft 可能不如不用。
- 症状：加载/运行失败 → 检查 draft/target 架构/词表/配置兼容及插件支持的模型路径。
- 限制：不声明 MetaX 上任何方法速度/接受率；算例成本模型为假设；不发明算法内部细节。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.speculative-decoding.draft`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/speculative-decoding/draft-methods.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `speculative` / `decoding` / `draft`
- 旧结构化字段（历史）：`domain=speculative-decoding`；`family=draft-model`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/42379a4c246ce48472f165571d89f962e6c8d97e>
- <https://github.com/vllm-project/vllm/commit/a4047d4ea993fd52038433d87c16e603bee4f214>
- <https://github.com/vllm-project/vllm/commit/dec13a33b712e686b1fa26796d51aba4a2e2b3f5>
- <https://github.com/vllm-project/vllm/commit/819852df6bffb873304c421f7091b7f8133fa87b>
- <https://github.com/vllm-project/vllm/commit/190df0b90007eead441d97d3abf6270f84f2c63e>
- <https://github.com/vllm-project/vllm/commit/0bae1d38480374365ad77bbea50be225237572ea>
- <https://github.com/vllm-project/vllm/commit/f5a8d73377d0f0a4e00cba172f9fbd0d50471b07>
- <https://github.com/sgl-project/sglang/commit/815dce0554793d0788faf4eaacf0c7271c070e95>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `draft-methods` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-spec-algorithms`：SGLang `python/sglang/srt/speculative/spec_info.py:L30-L60`（builtin algorithms: DFLASH, UNO, DSPARK, EAGLE, EAGLE3, FROZEN_KV_MTP, STANDALONE, NGRAM）。
- `sg-spec-fields`：SGLang `python/sglang/srt/arg_groups/fields/spec.py:L29-L61`（speculative algorithm option doc and draft model path）。
- `sg-spec-registry`：SGLang `python/sglang/srt/speculative/spec_registry.py:L24-L61`（plugin-registered draft algorithms duck-type SpeculativeAlgorithm）。
- `sg-ngram-worker`：SGLang `python/sglang/srt/speculative/ngram_worker.py:L80-L127`（n-gram draft worker implementation）。
- `vllm-mtp`：vLLM-metax `vllm_metax/models/deepseek_mtp.py:L36-L116`（MetaX MTP draft block bound to MACA decoder and BF16/INT8 indexer loader）。
- `vllm-dspark`：vLLM-metax `vllm_metax/models/qwen3_dspark.py:L2-L26`（DSpark parallel block draft + Markov head + confidence head）。
