---
type: Concept
title: 多模态预处理（Multimodal Preprocess）
description: 图像/视频经采样、缩放、分块与 ViT 编码后变成大量视觉 token 注入 prompt；预处理与编码可显著拉长 TTFT 并放大 prefill 成本。
tags:
- task.implementation
- task.optimization
- topic.model_architecture
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_multimodal-preprocess
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] multimodal-preprocess
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### multimodal-preprocess
- key: sg-qwen-smart-resize
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/multimodal/processors/qwen_vl.py#L149-L181
  locator: python/sglang/srt/multimodal/processors/qwen_vl.py:L149-L181
- key: sg-qwen-preprocess-video
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/multimodal/processors/qwen_vl.py#L246-L313
  locator: python/sglang/srt/multimodal/processors/qwen_vl.py:L246-L313
- key: sg-mm-process-async
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/multimodal/processors/base_processor.py#L937-L984
  locator: python/sglang/srt/multimodal/processors/base_processor.py:L937-L984
- key: sg-mm-transport
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/mm.py#L136-L152
  locator: python/sglang/srt/arg_groups/fields/mm.py:L136-L152
- key: vllm-vision-select
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/vision.py#L186-L206
  locator: vllm_metax/models/vision.py:L186-L206
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/request-frontend/multimodal-preprocess.md
  locator: knowledge/generic/mechanisms/request-frontend/multimodal-preprocess.md
aliases:
- mechanism.request-frontend.multimodal-preprocess
- image/video/audio preprocessing
- MM processor
- media budget
- MM cache
- 多模态预处理
- 视觉 token 与预处理
- Multimodal Preprocessing
- 多模态预处理（Multimodal Preprocess）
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
  locator: derive_checks.py:check_multimodal-preprocess
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_multimodal-preprocess
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-qwen-smart-resize
  - sg-qwen-preprocess-video
  - sg-mm-process-async
  - sg-mm-transport
  locator: python/sglang/srt/multimodal/processors/qwen_vl.py:L149-L181; python/sglang/srt/multimodal/processors/qwen_vl.py:L246-L313; python/sglang/srt/multimodal/processors/base_processor.py:L937-L984
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-vision-select
  - pin-audit
  locator: vllm_metax/models/vision.py:L186-L206
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

视觉输入先被转换成固定大小 patch，再经 vision encoder 与投影/合并变成语言模型可见的视觉 token。Qwen-VL 风格：图像/帧的 patch 网格经 merge 后得到每个图像/帧的 token 数；总 prompt token = 文本 token + Σ视觉 token。

- 推导算例（与 `derive_checks.py` 一致）：8 张图各 1296 视觉 token + 512 文本 token = `10880` prompt tokens，视觉占比 `10368/10880 ≈ 95.29%`。加入假设耗时（预处理 25ms/图、编码 40ms/图、prefill 20µs/token）：预处理 200ms、编码 320ms、扩展后 prefill 217.6ms，总 TTFT 显著高于纯文本；若命中特征缓存，假设缓存命中后编码部分可降到 40ms（仅示意，需实现支持）。
- 图像分辨率/帧数是对角线权衡：更多 token 提升视觉细节，但使 ViT 编码与 LLM prefill/注意力和 KV 成本上升。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang Qwen-VL 处理器实现 `smart_resize`（按 factor 取整且限制像素上下界），视频预处理按帧率/最大像素与 resize 采样 （SGLang pin，`python/sglang/srt/multimodal/processors/qwen_vl.py:L149-L181`） （SGLang pin，`python/sglang/srt/multimodal/processors/qwen_vl.py:L246-L313`）。
- **假设 [已核对-源码]**：异步多模态预处理入口 `process_mm_data_async` 使用 executor/缓存等路径，把 CPU/GPU 预处理从主循环卸载或复用 （SGLang pin，`python/sglang/srt/multimodal/processors/base_processor.py:L937-L984`）。
- **假设 [已核对-源码]**：多模态传输字段支持 CPU/cuda_ipc/cuda_vmm 特征传输，并涉及 GPU 预留/回退；不同 transport 的可用性依赖平台与配置 （SGLang pin，`python/sglang/srt/arg_groups/fields/mm.py:L136-L152`）。
- **假设 [已核对-源码]**：vLLM-metax 视觉模型依据 feature selector 选择最终视觉 token（如选取后的 token 集合），不是所有编码 token 都进入后续层 （vLLM-metax pin，`vllm_metax/models/vision.py:L186-L206`）。
- **反例（只算 ViT 时间）**：TTFT 还包含图像解码/缩放/裁剪、视觉 token 注入后大幅增加的 LLM prefill 与 KV、以及多图间的排队；调度时若只看 vision encoder 会低估成本。
- **反例（缓存假设）**：图像特征/预处理缓存需按内容哈希与模型处理器版本匹配；内容变化或预处理参数变化会失效，不能假设所有重复图都命中。
- **未验证边界**：算例的 25/40ms 与 1296 token/图是示意；真实 token 数由模型/分辨率/配置决定；未测 MetaX 上 ViT/预处理速度。

## 机制与数据流

1. 请求携带图像/视频 URL 或数据；异步预处理路径解码、抽帧、resize/归一化、分块。
2. Vision encoder 计算特征，经 projector/merger 或 feature selector 得到视觉 token（或特征直接传输）。
3. 视觉 token 与文本 token 一起组成 prompt（可能扩展或替换占位符），随后进入常规 prefill/KV 缓存/调度；prefix cache 命中可复用已算 KV。
4. 可选缓存（预处理结果/特征/编码输出）与传输路径（CPU/cuda_ipc/cuda_vmm）优化复制/内存。
5. 观测：预处理队列/耗时、编码耗时、视觉 token 数、扩展后 prompt 长度与 TTFT 分项。

## SGLang 实现证据（pin dab23465）

- `qwen_vl.py` 的 `smart_resize` 像素/factor 约束与视频帧采样/像素上限逻辑 （SGLang pin，`python/sglang/srt/multimodal/processors/qwen_vl.py:L149-L181`） （SGLang pin，`python/sglang/srt/multimodal/processors/qwen_vl.py:L246-L313`）。
- `base_processor.py` 的异步预处理入口与 executor/缓存结构 （SGLang pin，`python/sglang/srt/multimodal/processors/base_processor.py:L937-L984`）。
- `arg_groups/fields/mm.py` 的特征 transport 选项与 GPU 预留/回退说明 （SGLang pin，`python/sglang/srt/arg_groups/fields/mm.py:L136-L152`）。
- 以上为 pin 源码；未跑多模态推理。

## vLLM-metax 实现证据（pin 2b99eff7）

- `models/vision.py` 的 feature selector 选择最终视觉 token （vLLM-metax pin，`vllm_metax/models/vision.py:L186-L206`）；插件中其它视觉模型（如 CLIP）走 pooling 接口（见 pooling 卡）。
- 上游 vLLM 多模态调度/传输核心不在本 pin；不声明上游实现。

## 配置与对照

- SGLang：图像/视频的像素上下界、帧率/最大帧数与 resize 逻辑在处理器中；MM transport 可选 CPU/cuda_ipc/cuda_vmm（见 （SGLang pin，`python/sglang/srt/arg_groups/fields/mm.py:L136-L152`））；异步预处理/缓存与 worker 数影响吞吐。
- 对照：单图分类/embedding（CLIP pooling）与多模态生成（视觉 token 注入 LLM）路径不同；图像 token 数、分辨率与帧数是 TTFT/KV 的主要杠杆。
- 容量规划要把视觉 token 计入 prompt token/KV（见 capacity-planning 卡）。

## 诊断与限制

- 症状：多图/视频请求 TTFT 高 → 分解预处理、ViT 编码、扩展 prefill 与排队；检查分辨率/帧数与缓存命中。
- 症状：视觉 token 数异常或占位符错位 → 核对处理器 resize/patch/merge 规则与模型配置。
- 限制：算例全为假设耗时；不声明视觉模型精度或 MetaX 上多模态性能。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [chat-template-tokenization](chat-template-tokenization.md)
- [cpu-scheduler-path](cpu-scheduler-path.md)
- [vision-serving](../multimodal/vision-serving.md)
- [multimodal-runtime](../multimodal/multimodal-runtime.md)
- [memory-hierarchy](../memory-hierarchy.md)
- [latency-throughput-goodput](../latency-throughput-goodput.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.request-frontend.multimodal-preprocess`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/request-frontend/multimodal-preprocess.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `request` / `frontend` / `multimodal` / `preprocess`
- 旧结构化字段（历史）：`domain=request-frontend`；`family=multimodal-preprocess`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P2`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/60c3d413afccab6a1f9a18cf3cd1fe11019c1040>
- <https://github.com/vllm-project/vllm/commit/9ea07b41da169f727a2eb7302adec4c724319522>
- <https://github.com/vllm-project/vllm/commit/de216b6e6487b8b452805b582b242616ee616682>
- <https://github.com/vllm-project/vllm/commit/c8824a1e42bbd674751f808d657d58024c68fb0f>
- <https://github.com/sgl-project/sglang/commit/04eece19ada1bf2fee46ab52f19e570f581f2118>
- <https://github.com/sgl-project/sglang/commit/6317e8ed4b69996d39a59cddeb68177a7fcc7489>
- <https://github.com/sgl-project/sglang/commit/1b2870d33de7b5f31844fd74e97eea6d7896c53a>
- <https://github.com/sgl-project/sglang/commit/22e1cb6d98476a936dad7e7e336b0d59f5055cbe>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `multimodal-preprocess` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-qwen-smart-resize`：SGLang `python/sglang/srt/multimodal/processors/qwen_vl.py:L149-L181`（image resize quantization to factor and pixel bounds）。
- `sg-qwen-preprocess-video`：SGLang `python/sglang/srt/multimodal/processors/qwen_vl.py:L246-L313`（video frame sampling, pixel cap and resize）。
- `sg-mm-process-async`：SGLang `python/sglang/srt/multimodal/processors/base_processor.py:L937-L984`（async MM preprocessing entrypoint with executors/cache）。
- `sg-mm-transport`：SGLang `python/sglang/srt/arg_groups/fields/mm.py:L136-L152`（CPU/cuda_ipc/cuda_vmm feature transport and GPU reservation/fallback）。
- `vllm-vision-select`：vLLM-metax `vllm_metax/models/vision.py:L186-L206`（selected vision tokens after feature selector）。
