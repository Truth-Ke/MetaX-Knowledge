---
type: Concept
title: Audio Serving
description: 音频服务：原始/解码字节量、固定编码窗口（30s）截断与能量感知分块、流式 ASR 滚动前缀与修订边界；SGLang v0522 load_audio/decode_audio_container、Qwen/Whisper 处理器、audio_chunking 与 StreamingASRState 源码定位。
tags:
- task.design
- topic.model_architecture
- topic.data_movement
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-load-audio
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/utils/common.py#L1908-L1935
  locator: python/sglang/srt/utils/common.py#L1908-L1935
  role: primary
- key: sglang-av-decode
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/multimodal/audio_from_video.py#L59-L140
  locator: python/sglang/srt/multimodal/audio_from_video.py#L59-L140
  role: primary
- key: sglang-qwen-audio
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/multimodal/processors/qwen_audio.py#L43-L49
  locator: python/sglang/srt/multimodal/processors/qwen_audio.py#L43-L49
  role: primary
- key: sglang-qwen-warn
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/multimodal/processors/qwen_audio.py#L90-L107
  locator: python/sglang/srt/multimodal/processors/qwen_audio.py#L90-L107
  role: primary
- key: sglang-whisper
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/multimodal/processors/whisper.py#L166-L205
  locator: python/sglang/srt/multimodal/processors/whisper.py#L166-L205
  role: primary
- key: sglang-chunk
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/audio_chunking.py#L25-L102
  locator: python/sglang/srt/entrypoints/openai/audio_chunking.py#L25-L102
  role: primary
- key: sglang-streaming
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/streaming_asr.py#L27-L90
  locator: python/sglang/srt/entrypoints/openai/streaming_asr.py#L27-L90
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/input_multimodal.py
  role: evidence
  locator: audio_serving
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/multimodal/audio-serving.md
  locator: knowledge/generic/mechanisms/multimodal/audio-serving.md
  role: reference
aliases:
- mechanism.multimodal.audio
- ASR serving
- speech encoder
- audio chunking
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: audio-bytes-window
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: audio_serving
  note: PCM 字节、固定窗口截断/能量分块搜索代价与流式修订延迟；算例由脚本断言。
- id: audio-sglang-decode
  kind: code
  section: 机制与源码定位（SGLang v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-load-audio
  - sglang-av-decode
  - sglang-qwen-audio
  - sglang-qwen-warn
  - sglang-whisper
  locator: utils/common.py:1908; audio_from_video.py:59-140; qwen_audio.py:43-49,90-107; processors/whisper.py:166-205
  note: 音频加载/解码重采样与固定 30s 窗口（Qwen 告警截断、Whisper 填充/单段）可定位。
- id: audio-sglang-chunk-stream
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-chunk
  - sglang-streaming
  - derivation
  locator: audio_chunking.py:25-105; streaming_asr.py:27-90
  note: 能量感知分块与流式公共前缀修订存在；CJK 空格回滚限制源码注明。
---
## 问题与边界

音频进入服务前需解码/重采样为定点采样率单声道浮点；原始媒体体积大（如 48 kHz 立体声），而多数语音编码器有固定窗口（典型 30 s），长音频必须截断、分块或流式状态处理。分块切在低能量停顿可避免切词中间；流式 ASR 需要滚动前缀/回滚策略，因为后续 chunk 可能修订前面文本。本卡给出字节/窗口/分块与流式修订模型，并定位 SGLang v0522 音频路径。

## 第一性原理与公式

解码 PCM 字节：

\[
Bytes_{raw}=duration\cdot sr\cdot channels\cdot bytes_{sample}
\]

编码器窗口固定为 \(W\) 秒时，超过 \(W\) 的音频：

- **截断**：只处理前 \(W\) 秒并告警，最简单但静默丢内容；
- **能量感知分块**：按步长 \(W\) 切块，在每个边界前的搜索窗口 \(\Delta\)（如 1 s）内以能量窗长 \(g\)（如 100 ms）计算 RMS，取最低能量点切分，使切点落在停顿；搜索代价约 \((\Delta/g)\) 个窗/边界；
- **流式 ASR**：chunk 大小 \(c\) 秒，首个可输出文本在第 \(u\) 个未固定 chunk 之后；维护单调 `emitted_text` 作后续提示，只输出与已确认文本的公共前缀增量，最终 `finalize` 对账。延迟约 \(u\cdot c+\) 编码/推理时间，未固定 chunk 越多延迟越高但修订窗口越大。

## 数值算例

10 分钟 48 kHz 立体声 16-bit 原始 PCM：\(600\times48000\times2\times2=115{,}200{,}000\) B≈109.86 MiB；重采样为 16 kHz 单声道 16-bit 后为 18.31 MiB（约 1/6）。75 s 音频按 30 s 窗口应分成 3 块（30+30+15）；每边界在最后 1 s 搜索，16 kHz 下搜索窗 16000 样本、100 ms 步长 1600 样本 → 10 个候选窗/边界，2 个边界共 20 次 RMS 评估。流式示例 chunk=2 s、`unfixed_chunk_num=2`：首个文本需等到第 2 个 chunk 之后（约 4 s 加编码时间）。数值由 `input_multimodal.py::audio_serving` 断言核对。

## 机制与源码定位（SGLang v0522）

固定提交 `dab23465`：

- 音频加载 `load_audio` 在 `python/sglang/srt/utils/common.py:1908` 起；容器解码 `decode_audio_container` 用 PyAV 读首音频流、重采样为单声道 `fltp` 到目标采样率、跳过不可解码包并 flush 重采样器后拼接 float32：`python/sglang/srt/multimodal/audio_from_video.py:59-140`。
- Qwen2-Audio 为单一固定 30 s 窗口：处理器强制 `"truncation": True`，并用 `_warn_if_audio_exceeds_window` 对超过窗口的音频给出截断告警：`python/sglang/srt/multimodal/processors/qwen_audio.py:43-49`、`python/sglang/srt/multimodal/processors/qwen_audio.py:90-107`。
- Whisper 处理器要求每请求恰好 1 段音频，16 kHz、以 `padding="max_length"` 填充到 3000 帧（30 s）：`python/sglang/srt/multimodal/processors/whisper.py:166-205`。
- 非流式长音频能量感知分块：`SPLIT_SEARCH_WINDOW_S=1.0`、`MIN_ENERGY_WINDOW_SIZE=1600`（16 kHz 下 100 ms）；`find_split_point` 取搜索区内最低 RMS 窗起点，`split_audio_energy_aware` 产出连续不重叠且可重构原波形的 WAV 块及偏移：`python/sglang/srt/entrypoints/openai/audio_chunking.py:25-105`。
- 流式 ASR 状态 `StreamingASRState`：维护 `confirmed_text`/`emitted_text`/`full_transcript`/`chunk_index`，`update` 保留末尾 `unfixed_token_num` 词未确认并仅输出公共前缀增量，`finalize` 对账；源码注释明确回滚按空格分词对 CJK 无效（已知限制）：`python/sglang/srt/entrypoints/openai/streaming_asr.py:27-90`。

## 失效模式与反例

- **长音频被静默截断**：模型只有单窗口且未启用分块；检查处理器截断告警，不能把部分转写当完整结果。
- **流式首 token 延迟高**：`chunk_size_sec` 或 `unfixed_chunk_num` 过大；降低会牺牲修订窗口/准确率。
- **重复或乱序词**：流式增量遇到非前缀修订或 `update`/`finalize` 对账失败；检查适配器参数与公共前缀逻辑。
- **CJK 流式回滚失效**：`StreamingASRState` 按空格切词，连续中文无空格时公共前缀策略退化（源码已注明限制）。
- **多段音频被拒**：Whisper 处理器要求恰好 1 段音频，多段需在调用方合并或拆分请求。
- **解码 OOM/阻塞事件循环**：长媒体在 CPU 解码占用内存/时间；应预处理分块并避免在调度主循环同步解码。

## 未验证项与限制

本卡未运行音频转写或流式基准，数值为解析推导；不同模型处理器（Qwen2-Audio/Whisper/其他）窗口与多段限制不同，需按实际模型配置核对。旧 Wiki 引用的 `media_io.py` 在固定树不存在（`load_audio` 实际在 `utils/common.py`），旧 `qwen_audio.py:88-102` 行号有漂移，均以本卡固定提交定位为准。

## 相关概念

- [Multimodal Runtime](multimodal-runtime.md)
- [Multimodal Preprocess](../request-frontend/multimodal-preprocess.md)
- [Input Reduction](../input-reduction-adjacent/input-reduction.md)
- [Inference Request Lifecycle](../inference-request-lifecycle.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.multimodal.audio`（`knowledge/generic/mechanisms/multimodal/audio-serving.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
