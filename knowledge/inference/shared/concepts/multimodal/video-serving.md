---
type: Concept
title: 视频服务（Video Serving）
description: 视频把帧数×每帧视觉 token 叠加进 prompt：理解采样/裁剪/时间合并如何决定 TTFT、KV 与质量边界。
tags:
- task.design
- task.optimization
- topic.model_serving
- topic.model_architecture
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_video-serving
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] video-serving
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### video-serving
- key: sg-evs-props
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/multimodal/evs/README.md#L9-L25
  locator: python/sglang/srt/multimodal/evs/README.md:L9-L25
- key: sg-qwen-nframes
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/multimodal/processors/qwen_vl.py#L197-L244
  locator: python/sglang/srt/multimodal/processors/qwen_vl.py:L197-L244
- key: sg-mm-build-ids
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/multimodal/processors/base_processor.py#L560-L617
  locator: python/sglang/srt/multimodal/processors/base_processor.py:L560-L617
- key: vllm-video-sampler
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/glm5next/common/multimodal.py#L718-L780
  locator: vllm_metax/models/glm5next/common/multimodal.py:L718-L780
- key: vllm-vision-token-select
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/vision.py#L186-L208
  locator: vllm_metax/models/vision.py:L186-L208
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/multimodal/video-serving.md
  locator: knowledge/generic/mechanisms/multimodal/video-serving.md
aliases:
- mechanism.multimodal.video
- video VLM
- frame sampling
- video token pruning
- 视频服务
- 视频 VLM 采样
- Video Serving
- 视频服务（Video Serving）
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
  locator: derive_checks.py:check_video-serving
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_video-serving
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-evs-props
  - sg-qwen-nframes
  - sg-mm-build-ids
  locator: python/sglang/srt/multimodal/evs/README.md:L9-L25; python/sglang/srt/multimodal/processors/qwen_vl.py:L197-L244; python/sglang/srt/multimodal/processors/base_processor.py:L560-L617
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-video-sampler
  - vllm-vision-token-select
  - pin-audit
  locator: vllm_metax/models/glm5next/common/multimodal.py:L718-L780; vllm_metax/models/vision.py:L186-L208
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

视频不是“一张大图”，而是 `F` 帧各自经过视觉编码后的 token 序列。若每帧在 patch 大小 `p`、空间合并 `merge` 后产生 `t = (H/p)(W/p)/merge²` 个 token（再加时间 patch 维度），则总视觉 token 为 `F·t`；采样/裁剪把 `F` 或 `t` 降下来。

- 采样数：按 fps 采样时 `nframes = clamp(floor((total_frames/video_fps)·fps), min_frames, max_frames)`，再对齐到 `FRAME_FACTOR`；按 `nframes` 指定时直接向 `FRAME_FACTOR` 取整。源码要求 `fps` 与 `nframes` 不能同时给 （SGLang pin，`python/sglang/srt/multimodal/processors/qwen_vl.py:L197-L244`）。
- 裁剪（如 EVS）：只保留帧间不相似 token。按固定 pin 的 EVS 文档，第一帧始终完整保留，后续帧按 `video_pruning_rate` 裁剪（0.7 表示约保留 30%）（SGLang pin，`python/sglang/srt/multimodal/evs/README.md:L9-L25`）。
- 推导算例（与 `derive_checks.py` 一致）：`F=16, t=256, q=0.7` 时原始 `16×256=4096` token；按“首帧完整 + 后续保留 30%”得 `256 + 15×256×0.3 = 1408` token，保留率 `34.38%`，省 `2688` token。该算例只是算术，不代表任何模型质量或时延。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：token 数由网格与 merge 决定，不是由像素数直接线性决定；`build_input_ids` 用 `grid_thw.prod() // spatial_merge_size²` 展开占位 token （SGLang pin，`python/sglang/srt/multimodal/processors/base_processor.py:L560-L617`）。
- **反例（pruning 不通用）**：EVS 固定 pin 文档明确说当前实现不能用于使用位置嵌入的 VLM（例如 Qwen2.5VL），且裁剪率对动态视频的精度影响需按场景评测 （SGLang pin，`python/sglang/srt/multimodal/evs/README.md:L9-L25`）。因此“q=0.7 总是无损”是错误假设。
- **反例（采样边界）**：时长不足一个采样间隔可能选不到帧；vLLM-metax 的 GLM-5-Next 视频路径会把空采样直接报错，而不是静默产出 0 帧 （vLLM-metax pin，`vllm_metax/models/glm5next/common/multimodal.py:L718-L780`）。
- **假设 [已核对-源码]**：`fps` 与 `nframes` 互斥，且 `nframes` 有 `[FRAME_FACTOR, total_frames]` 约束 （SGLang pin，`python/sglang/srt/multimodal/processors/qwen_vl.py:L197-L244`）。
- **未验证边界**：不同模型的 temporal patch、视觉特征选择器、位置编码与 token 合并规则不同；不能把一个模型的分辨率/帧数换算外推到其他模型。

## 机制与数据流

1. 媒体加载/解码：拿到容器帧序列与 fps，按 `fps/nframes/min_frames/max_frames` 选帧并索引。
2. 空间处理：对每帧做 `smart_resize`（对齐到 patch×merge 的倍数并受 min/max/total_pixels 约束），再进入视觉预处理。
3. 网格与占位符：时间/空间 grid 决定每视频 token 数，processor 在 prompt 中把视频占位符展开成对应数量 token。
4. 编码与 prefill：ViT 输出视觉特征注入 LLM 序列；TTFT 同时受帧解码/缩放 CPU 时间、ViT 计算与展开后 prefill 长度影响；KV 长度随总 token 增长。
5. 优化面：降低帧数/分辨率、EVS 类时序裁剪、跨请求预处理/embedding 缓存、限制每请求媒体数量。

## SGLang 实现证据（pin dab23465）

- EVS 文档给出首帧保留、`video_pruning_rate` 语义、以及“不能直接用于带位置嵌入 VLM”的明确限制 （SGLang pin，`python/sglang/srt/multimodal/evs/README.md:L9-L25`）。
- Qwen-VL processor 的 `smart_nframes` 实现 `fps`/`nframes` 互斥、`min_frames/max_frames` 夹取和 `FRAME_FACTOR` 对齐；`preprocess_video` 以 `total_pixels/nframes` 约束每帧最大像素并缩放 （SGLang pin，`python/sglang/srt/multimodal/processors/qwen_vl.py:L197-L244`）。
- 通用 `build_input_ids` 用 `img_grid_thw/video_grid_thw.prod() // spatial_merge_size²` 计算展开 token 数 （SGLang pin，`python/sglang/srt/multimodal/processors/base_processor.py:L560-L617`）。
- 以上是 0.5.22-rc1 fork 固定 pin 的行为；未运行视频模型、未测 MetaX 上 ViT/解码性能。

## vLLM-metax 实现证据（pin 2b99eff7）

- GLM-5-Next 多模态路径特别处理视频时间戳数量：占位符必须与像素路径的帧采样器产生的 `grid_t` 一致，否则 placeholder 数与 `video_grid_thw` 不一致；空采样直接 `ValueError` （vLLM-metax pin，`vllm_metax/models/glm5next/common/multimodal.py:L718-L780`）。
- 视觉特征选择器可改变最终选中的视觉 token 数（`get_num_selected_vision_tokens` 根据 selector 返回保留数或减一）（vLLM-metax pin，`vllm_metax/models/vision.py:L186-L208`）。这是插件模型侧行为，不包含上游 vLLM 通用多模态调度。
- 该 pin 仓库是硬件插件（`vllm_metax/` + `csrc/`），未对上游 core 的视频输入管线做断言（见 `pin_catalog.md`）。

## 配置与对照

- SGLang 多模态入口包括 `--mm-process-config` 的 `image`/`video`/`audio` 子配置、`--mm-processor-worker-num`、`--mm-io-worker-num`、`--limit-mm-data-per-request`、`--media-url-max-file-size-mb`、`--mm-preprocess-cache-size-mb`、`--enable-mm-global-cache` 等（定义见 `fields/mm.py`，本卡仅引用其中视频相关字段）。
- 采样策略选择：`fps` 适合按时间均匀采样但受 `min_frames/max_frames` 和时长影响；`nframes` 适合显式控制预算但可能与内容动态性不匹配。
- 帧数/分辨率预算应按“总视觉 token”而非“帧数”估算：降分辨率与降帧数都能降 token，但视觉信息损失位置不同。

## 诊断与限制

- 症状：TTFT 随视频时长线性升高 → 检查总 token 展开与帧采样数；症状：placeholder 数量报错 → 对照 processor grid 与时间戳采样路径 （vLLM-metax pin，`vllm_metax/models/glm5next/common/multimodal.py:L718-L780`）。
- 症状：高并发下主机内存涨 → 检查预处理/全局缓存预算与每请求媒体数量限制；缓存是 CPU 侧预算而非 GPU KV。
- 限制：EVS 的时延/精度表来自旧 KernelWiki/上游文档且非本 pin 实测；本卡不引用为 MetaX 性能结论。视频帧解码、torchvision 缩放、ViT 前向均未在本批验证。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.multimodal.video`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/multimodal/video-serving.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `multimodal` / `video`
- 旧结构化字段（历史）：`domain=multimodal`；`family=video`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P2`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/392edee34a008af2453d936cb3cdbd97842984a7>
- <https://github.com/vllm-project/vllm/commit/60915c972ccf0fa5a1993fef15a8bb667dbaa0f6>
- <https://github.com/vllm-project/vllm/commit/612b02ef61124d4379e8da589f292197be587b44>
- <https://github.com/vllm-project/vllm/commit/22258a26bc090bccf5473cf681bbe9bac41bd035>
- <https://github.com/vllm-project/vllm/commit/f8e9c56d1587b2eb5599800aa907e091ec9a8182>
- <https://github.com/sgl-project/sglang/commit/bebd625ba145a1070d2636d3f56a86b195254df2>
- <https://github.com/sgl-project/sglang/commit/97c6978369ac1e04c91fcc01c98acc25129a6000>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `video-serving` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-evs-props`：SGLang `python/sglang/srt/multimodal/evs/README.md:L9-L25`（EVS first frame retained; video_pruning_rate semantics）。
- `sg-qwen-nframes`：SGLang `python/sglang/srt/multimodal/processors/qwen_vl.py:L197-L244`（fps/nframes/min_frames/max_frames frame sampling）。
- `sg-mm-build-ids`：SGLang `python/sglang/srt/multimodal/processors/base_processor.py:L560-L617`（expanded token count from grid_thw / spatial_merge_size）。
- `vllm-video-sampler`：vLLM-metax `vllm_metax/models/glm5next/common/multimodal.py:L718-L780`（placeholder count must match pixel-path frame sampler grid_t）。
- `vllm-vision-token-select`：vLLM-metax `vllm_metax/models/vision.py:L186-L208`（feature selector can reduce selected vision tokens）。
