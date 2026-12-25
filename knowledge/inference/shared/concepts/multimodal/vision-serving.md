---
type: Concept
title: 视觉服务（Vision Serving）
description: 单张图片被 patch 化、smart_resize 对齐、按 merge 合并成数百到数千视觉 token，决定多模态 TTFT 与显存峰值。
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
  locator: derive_checks.py:check_vision-serving
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] vision-serving
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### vision-serving
- key: sg-qwen-smart-resize
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/multimodal/processors/qwen_vl.py#L149-L183
  locator: python/sglang/srt/multimodal/processors/qwen_vl.py:L149-L183
- key: sg-mm-build-ids
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/multimodal/processors/base_processor.py#L560-L617
  locator: python/sglang/srt/multimodal/processors/base_processor.py:L560-L617
- key: sg-mm-cache
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/multimodal/processors/base_processor.py#L282-L310
  locator: python/sglang/srt/multimodal/processors/base_processor.py:L282-L310
- key: vllm-vision-info
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/vision.py#L35-L67
  locator: vllm_metax/models/vision.py:L35-L67
- key: vllm-vision-dp
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/vision.py#L291-L328
  locator: vllm_metax/models/vision.py:L291-L328
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/multimodal/vision-serving.md
  locator: knowledge/generic/mechanisms/multimodal/vision-serving.md
aliases:
- mechanism.multimodal.vision
- image serving
- VLM vision encoder
- image tiling
- 视觉服务
- 图像 token 计算
- Vision Serving
- 视觉服务（Vision Serving）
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
  locator: derive_checks.py:check_vision-serving
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_vision-serving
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
  - sg-mm-build-ids
  - sg-mm-cache
  locator: python/sglang/srt/multimodal/processors/qwen_vl.py:L149-L183; python/sglang/srt/multimodal/processors/base_processor.py:L560-L617; python/sglang/srt/multimodal/processors/base_processor.py:L282-L310
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-vision-info
  - vllm-vision-dp
  - pin-audit
  locator: vllm_metax/models/vision.py:L35-L67; vllm_metax/models/vision.py:L291-L328
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

视觉编码器把图像切成 patch，再把相邻 patch 合并后送入 LLM：token 数约为 `tokens = (H_snap/p)(W_snap/p)/merge²`，其中 `H_snap/W_snap` 被缩放到 `p·merge` 的倍数并受像素上下界约束。

- 推导算例（与 `derive_checks.py` 一致）：`H=W=1024, p=14, merge=2`（对齐因子 28）。若像素上限足够（示例 1,100,000），`round(1024/28)×28=1036`，得到 `(1036/14)²/4 = 74²/4 = 1369` token；不取整近似为 `1024²/28² ≈ 1337.47` token（实际张量不能有分数网格）。若上限收紧到 `1280×28²=1,003,520` 触发 beta 缩放，则两维 floor 到 `980`，得到 `70²/4=1225` token。四舍五入与 max_pixels 分支可让同一张图的 token 数差约 12%。
- 像素/token 面积 = `(p·merge)² = 784` 像素；patches 数对尺寸取整敏感。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：`smart_resize` 要求宽高比不超过 `MAX_RATIO`，否则直接 `ValueError`；优先按 factor 取整，再在超出 `max_pixels`/低于 `min_pixels` 时按 sqrt 比例缩放并 floor/ceil 到 factor （SGLang pin，`python/sglang/srt/multimodal/processors/qwen_vl.py:L149-L183`）。
- **假设 [已核对-源码]**：processor 的 `build_input_ids` 用 `grid_thw.prod() // spatial_merge_size²` 决定展开的视觉占位 token 数 （SGLang pin，`python/sglang/srt/multimodal/processors/base_processor.py:L560-L617`）。
- **反例（拼图模型）**：anyres/多 crop 模型不是单一“整图 resize”，而会选最佳分辨率并切 patches 后把原图短边与外挂 patch 一并编码；用单图 token 公式会低估 token 数（`mm_utils.process_anyres_image` 路径属于旧/通用处理器族，需按模型核对）。
- **反例（DP ViT 的占位填充）**：把图像分片到多个 TP/DP rank 时，某些 rank 可能没有图像分片，需要构造占位 tensor 以保证集合通信输出形状一致 （vLLM-metax pin，`vllm_metax/models/vision.py:L291-L328`）；不能用“单卡编码耗时 × 卡数”推断扩展效果。
- **未验证边界**：不同模型的 patch size、merge size、是否双塔/动态分辨率/多图交错均不同；本卡算例只演示 Qwen-VL 风格公式。

## 机制与数据流

1. 请求输入图像（URL/base64/文件）经 I/O 线程解码；`image_processor_backend` 决定 torchvision/PIL/HF 后端。
2. `smart_resize` 将图像对齐到 factor 并限制像素范围；任何resize/量化都会改变后续 patch 网格。
3. processor 计算 `grid_thw`，展开 prompt 中的图像占位 token；预处理产物可进入按内容寻址的 CPU LRU 缓存。
4. 视觉塔（ViT/CLIP/SigLIP 等）计算图像特征；支持 DP 编码时可分片到多 rank，再按占位顺序拼回。
5. LLM prefill 处理文本+视觉 token；TTFT 包含解码/缩放、ViT、展开后 prefill 三段，KV/显存随视觉 token 增大。

## SGLang 实现证据（pin dab23465）

- `smart_resize` 的三条约束与取整/缩放分支见 （SGLang pin，`python/sglang/srt/multimodal/processors/qwen_vl.py:L149-L183`）。
- 展开 token 数由 grid 与 `spatial_merge_size` 的整数除法决定 （SGLang pin，`python/sglang/srt/multimodal/processors/base_processor.py:L560-L617`）。
- 预处理缓存按 tokenizer worker 平分总字节预算，缓存 fingerprint 包含 processor 类、图像/视频/音频配置与 wrapped processor 指纹；这是 CPU LRU，不是 GPU cache （SGLang pin，`python/sglang/srt/multimodal/processors/base_processor.py:L282-L310`）。
- 这些是 SGLang pin 的处理器实现；未在 MetaX 上运行视觉模型。

## vLLM-metax 实现证据（pin 2b99eff7）

- `VisionEncoderInfo` 抽象暴露 `get_num_image_tokens`、`get_patch_grid_length` 等方法，各模型自行定义图像 token 换算 （vLLM-metax pin，`vllm_metax/models/vision.py:L35-L67`）。
- DP 视觉编码函数 `run_dp_sharded_vision_model` 按图像分片后在各 rank 上运行视觉模型，并为无本地分片的 rank 填充占位，保证输出可 all-gather （vLLM-metax pin，`vllm_metax/models/vision.py:L291-L328`）。
- 该 pin 只含 MetaX 插件与模型适配；未对上游 vLLM 多模态调度/占位处理作行号级断言。

## 配置与对照

- 处理器相关配置：`--mm-process-config`（image/video min/max pixels、fps 等）、`--image-processor-backend autodetect|torchvision|pil`、`--mm-processor-worker-num`、`--mm-io-worker-num`、`--mm-preprocess-cache-size-mb`、`--enable-mm-global-cache`、`--limit-mm-data-per-request`、`--media-url-max-file-size-mb` 等（见 `fields/mm.py`）。
- 分辨率选择直接决定 token 预算：降低 `max_pixels` 降 prefill 与 KV，但小字/细节任务可能受损；应对任务做质量基线，而非默认越低越好。
- 缓存仅省重复媒体的 CPU 预处理/可选全局 embedding；不同 prompt 下若处理器输出与 prompt 相关，不能直接复用整个 processor 结果（需按模型 artifact 设计核对）。

## 诊断与限制

- 症状：同模型下 TTFT 抖动大 → 检查输入宽高比、是否触发 max_pixels beta 分支、是否 anyres 多 crop、是否有预处理缓存命中。
- 症状：DP 视觉编码后特征长度不一致 → 检查占位 padding 与各 rank 输出拼接；（vLLM-metax pin，`vllm_metax/models/vision.py:L291-L328`） 明确需要保持输出 dtype/shape 一致。
- 限制：本卡未测视觉塔算力/显存、未绑定具体模型质量；token 数公式不预测 ViT 时延。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.multimodal.vision`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/multimodal/vision-serving.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `multimodal` / `vision`
- 旧结构化字段（历史）：`domain=multimodal`；`family=vision`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/702ce313f4f85f5f2e76b7796aa5cdc80f3595a1>
- <https://github.com/vllm-project/vllm/commit/261042baa696a1412816508e6189587606bc64a7>
- <https://github.com/vllm-project/vllm/commit/bbd3e86926f15e59e4c62246b4b3185e71fe7ff2>
- <https://github.com/vllm-project/vllm/commit/8e5314a46859cdd089a71c0e27ce6dd5fe05b17f>
- <https://github.com/vllm-project/vllm/commit/325bc507bcdb8ed92eced871e506025d40f2de6a>
- <https://github.com/sgl-project/sglang/commit/9306278fbc988bf29c88a142816d3a5a4ad4f4e2>
- <https://github.com/sgl-project/sglang/commit/f5b3ccd9a549c3cc5237a7bc7b9f6b659f6c1fcd>
- <https://github.com/sgl-project/sglang/commit/3b8a824b8b2ed140e0ed97f7227eda2349818576>
- <https://github.com/sgl-project/sglang/commit/e6a64920572a5d93f7480c68bd78120c94f73ab0>
- <https://github.com/sgl-project/sglang/commit/e8c7dddfa0114479eec10514e89bea016652c43e>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `vision-serving` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-qwen-smart-resize`：SGLang `python/sglang/srt/multimodal/processors/qwen_vl.py:L149-L183`（round to factor, min/max pixel bounds）。
- `sg-mm-build-ids`：SGLang `python/sglang/srt/multimodal/processors/base_processor.py:L560-L617`（tokens = grid_thw.prod() // spatial_merge_size^2）。
- `sg-mm-cache`：SGLang `python/sglang/srt/multimodal/processors/base_processor.py:L282-L310`（bounded CPU LRU artifact cache per tokenizer worker）。
- `vllm-vision-info`：vLLM-metax `vllm_metax/models/vision.py:L35-L67`（vision encoder patch/grid token arithmetic interface）。
- `vllm-vision-dp`：vLLM-metax `vllm_metax/models/vision.py:L291-L328`（DP-sharded ViT encodes image chunks and pads placeholders）。
