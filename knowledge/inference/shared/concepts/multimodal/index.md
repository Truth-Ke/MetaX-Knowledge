# 多模态（Multimodal）

<!-- BEGIN MANAGED NAVIGATION -->
本主题涵盖多模态请求的预处理与运行时组织，以及视觉、视频和音频媒体的服务特征。

> 状态（含子目录）：稳定版（stable）4 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 多模态运行时

#### 稳定版（stable）
- [Multimodal Runtime](multimodal-runtime.md)

### 视觉、视频与音频服务

#### 稳定版（stable）
- [视觉服务（Vision Serving）](vision-serving.md)
- [视频服务（Video Serving）](video-serving.md)
- [Audio Serving](audio-serving.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [Audio Serving](audio-serving.md) — 音频服务：原始/解码字节量、固定编码窗口（30s）截断与能量感知分块、流式 ASR 滚动前缀与修订边界；SGLang v0522 load_audio/decode_audio_container、Qwen/Whisper 处理器、audio_chunking 与 StreamingASRState 源码定位。 (`inference/shared/concepts/multimodal/audio-serving`, stable)
- [Multimodal Runtime](multimodal-runtime.md) — 多模态运行时：编码器/预填充/解码拆分的步时间模型、嵌入交接成本与占位符拼接契约；SGLang v0522 多模态数据结构、编码器 bootstrap/接收器、MMEncoder 与 EncoderScheduler 源码定位。 (`inference/shared/concepts/multimodal/multimodal-runtime`, stable)
- [视频服务（Video Serving）](video-serving.md) — 视频把帧数×每帧视觉 token 叠加进 prompt：理解采样/裁剪/时间合并如何决定 TTFT、KV 与质量边界。 (`inference/shared/concepts/multimodal/video-serving`, stable)
- [视觉服务（Vision Serving）](vision-serving.md) — 单张图片被 patch 化、smart_resize 对齐、按 merge 合并成数百到数千视觉 token，决定多模态 TTFT 与显存峰值。 (`inference/shared/concepts/multimodal/vision-serving`, stable)
<!-- END GENERATED INDEX -->
