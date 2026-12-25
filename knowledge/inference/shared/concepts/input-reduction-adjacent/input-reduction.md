---
type: Concept
title: Input Reduction
description: 输入削减：prefill FLOPs/KV 随提示长度缩放、线性项与二次注意力项削减比、压缩成本与质量损失判据；SGLang v0522 allow_auto_truncate/validate_input_length 源码定位与缺失路径说明。
tags:
- task.optimization
- topic.model_serving
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-truncate-arg
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/serving.py#L248-L254
  locator: python/sglang/srt/arg_groups/fields/serving.py#L248-L254
  role: primary
- key: sglang-tm-flag
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L531-L531
  locator: python/sglang/srt/managers/tokenizer_manager.py#L531-L531
  role: primary
- key: sglang-validate-len
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/utils.py#L255-L285
  locator: python/sglang/srt/managers/utils.py#L255-L285
  role: primary
- key: sglang-tm-trunc
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L1340-L1370
  locator: python/sglang/srt/managers/tokenizer_manager.py#L1340-L1370
  role: primary
- key: sglang-max-len
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/engine.py#L1345-L1348
  locator: python/sglang/srt/entrypoints/engine.py#L1345-L1348
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/input_multimodal.py
  role: evidence
  locator: input_reduction
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/input-reduction-adjacent/input-reduction.md
  locator: knowledge/generic/mechanisms/input-reduction-adjacent/input-reduction.md
  role: reference
aliases:
- mechanism.input-reduction-adjacent.input-reduction
- prompt compression
- context pruning
- token pruning
- truncation
- embedding truncate
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: input-red-math
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: input_reduction
  note: prefill/KV 缩放、线性与二次项削减比及压缩收益判据；算例由脚本断言。
- id: input-red-sglang
  kind: code
  section: 机制与 SGLang 源码边界（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-truncate-arg
  - sglang-tm-flag
  - sglang-validate-len
  - sglang-tm-trunc
  - sglang-max-len
  locator: fields/serving.py:248-254; tokenizer_manager.py:531,1340-1370; managers/utils.py:255-285; engine.py:1345-1348
  note: 自动截断为显式开关，超长时头保留到 max_req_input_len，否则报错；嵌入截断模块不在固定树。
- id: input-red-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: input_reduction
  note: 头截断丢失指令、模板/占位符破坏、压缩成本与默认关闭是边界。
---
## 问题与边界

对解码器，提示长度 \(T\) 决定预填充线性层 FLOPs \(2NT\)、注意力项 \(O(T^2)\) 与 KV 字节 \(T\cdot KV_{token}\)。削减输入（截断、结构选择/去帧、摘要重写）可减少预填充与显存，但会丢失信息；只有当节省的预填充成本超过压缩成本与质量损失代价时才划算。硬截断实现最简单，却可能删掉问题或末尾指令，导致答案截断或错误。本卡给出缩放公式、成本判据与固定版本 SGLang 的截断路径边界。

## 第一性原理与公式

\[
PrefillFLOPs\approx 2NT+c\,T^2,\qquad KV\approx T\cdot KV_{token},\qquad TTFT_{prefill}\approx\max\left(\frac{FLOPs}{F},\frac{KV}{BW}, \frac{T}{tok\_rate}\right)
\]

若把长度从 \(T\) 减到 \(T'\)、比例 \(r=1-T'/T\)：线性项与 KV 约省比例 \(r\)；注意力二次项省比例 \(1-(1-r)^2=2r-r^2\)。综合节省比例取决于线性/二次占比。判据：

\[
saved_{prefill}(T\to T') > cost_{compress}(text)+cost_{quality\_loss}
\]

压缩可分为：硬截断/拒绝（最简单、无额外模型成本、风险高）；结构性选择（按段落/帧/图像块选择、去冗余视觉 token）；模型式压缩（摘要/改写，需要额外推理且本身消耗算力）。注意压缩后的提示必须保持模板与特殊 token 语义；多模态输入若截断文本占位符与媒体数量/长度不匹配会导致拼接失败。 

## 数值算例

7B 模型 \(N=7e9\)、\(T=4096\)、假设 \(F=300\) TFLOP/s：线性项 \(2\times7e9\times4096=5.7344\times10^{13}\) FLOPs，理想算力下约 191.15 ms；截断到 \(T'=2048\)（\(r=0.5\)）线性项约 95.57 ms。若预填充中线性项占 80%、二次注意力占 20%，总预填充节省比例 \(0.8\times0.5+0.2\times(1-0.5^2)=0.55\)；KV 字节减半。若压缩/重写成本超过该节省或质量损失在评测集上不可接受，则不应做该削减。数值由 `input_multimodal.py::input_reduction` 断言核对（假设参数）。

## 机制与 SGLang 源码边界（v0522）

固定提交 `dab23465` 中，服务器级文本截断路径为：

- 参数 `allow_auto_truncate` 默认关闭；`TokenizerManager` 读取该开关：`python/sglang/srt/arg_groups/fields/serving.py:248-254`、`python/sglang/srt/managers/tokenizer_manager.py:531`。
- `validate_input_length(req, max_req_input_len, allow_auto_truncate)`：当输入长度 ≥ 上限且允许截断时记录警告并把 `origin_input_ids` 头部保留到上限（`req.origin_input_ids[:max_req_input_len]`）；不允许则返回错误提示用户缩短输入或开启 `--allow-auto-truncate`：`python/sglang/srt/managers/utils.py:255-285`。
- 请求预处理与输出长度钳制的调用点：`python/sglang/srt/managers/tokenizer_manager.py:1340-1370`；`max_req_input_len` 由引擎初始化时从 scheduler info 写入 tokenizer manager：`python/sglang/srt/entrypoints/engine.py:1345-1348`。

**与旧 Wiki 的差异**：旧稿引用的 `embedding_truncation.py`、`media_io.py`、`modality.py` 在固定提交 `dab23465` 树中不存在（检索 `embedding_truncate` 无实现）；因此本卡不声明请求级 `embedding_truncate END|START|NONE` 能力，文本截断以 `allow_auto_truncate` + `max_req_input_len` 路径为准，多模态/嵌入截断需按实际版本另行核对。

## 失效模式与反例

- **答案截断/丢失指令**：头截断删掉句首问题或末尾格式要求；决策/评分等任务不应盲目截断，应改用显式分块或拒绝。
- **模板/特殊 token 被破坏**：截断后起止标记或占位符不配对；文本模板与多模态占位符需保持结构完整。
- **多模态误截断**：只截文本而媒体 token 数不变导致长度预算仍超或拼接错位；多模态输入通常应拒绝而非半截。
- **压缩成本高于节省**：摘要/重写模型自身推理耗时超过削减收益；应计入端到端预算。
- **回显与生成前缀不一致**：截断发生在回显文本构造之后；检查服务返回的 prompt 与用于生成的 token id 是否同源。
- **误以为默认自动截断**：`allow_auto_truncate` 默认关闭，超长输入会报错；依赖截断的客户端需显式开启并了解头截断语义。

## 未验证项与限制

本卡未实测压缩质量或端到端延迟，算例为解析推导；未评估摘要式压缩质量与安全性。固定树仅确认服务器级文本自动截断路径，未确认请求级嵌入截断与多模态分块截断能力。

## 相关概念

- [Inference Request Lifecycle](../inference-request-lifecycle.md)
- [Prefill vs Decode](../prefill-vs-decode.md)
- [Multimodal Runtime](../multimodal/multimodal-runtime.md)
- [KV Quantization](../kv-cache-state/kv-quantization.md)
- [Semantic Cache](semantic-cache.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.input-reduction-adjacent.input-reduction`（`knowledge/generic/mechanisms/input-reduction-adjacent/input-reduction.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合，并记录固定树缺失的旧引用路径）。
