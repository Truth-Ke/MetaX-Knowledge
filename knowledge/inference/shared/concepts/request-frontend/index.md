# 请求前端（Request Frontend）

<!-- BEGIN MANAGED NAVIGATION -->
本主题覆盖请求进入推理引擎前后的模板、分词、多模态预处理、CPU 调度关键路径与输出解析。

> 状态（含子目录）：稳定版（stable）4 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 输入预处理

#### 稳定版（stable）
- [聊天模板与分词（Chat Template and Tokenization）](chat-template-tokenization.md)
- [多模态预处理（Multimodal Preprocess）](multimodal-preprocess.md)

### CPU 调度路径与输出后处理

#### 稳定版（stable）
- [CPU 调度路径（CPU Scheduler Path）](cpu-scheduler-path.md)
- [后处理与解析（Postprocess and Parsing）](postprocess-parsing.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [聊天模板与分词（Chat Template and Tokenization）](chat-template-tokenization.md) — 请求把消息按模型聊天模板渲染、再分词成 token；模板、tokenizer 后端、多模态分支与批处理路径共同影响 token 数与 TTFT 占比。 (`inference/shared/concepts/request-frontend/chat-template-tokenization`, stable)
- [CPU 调度路径（CPU Scheduler Path）](cpu-scheduler-path.md) — 每步调度器在 CPU 做收批/状态更新/组批/结果处理，再提交 GPU；overlap 调度可把 CPU 工作与上一批 GPU 执行重叠，但受同步与依赖约束。 (`inference/shared/concepts/request-frontend/cpu-scheduler-path`, stable)
- [多模态预处理（Multimodal Preprocess）](multimodal-preprocess.md) — 图像/视频经采样、缩放、分块与 ViT 编码后变成大量视觉 token 注入 prompt；预处理与编码可显著拉长 TTFT 并放大 prefill 成本。 (`inference/shared/concepts/request-frontend/multimodal-preprocess`, stable)
- [后处理与解析（Postprocess and Parsing）](postprocess-parsing.md) — 生成 token 经增量 detokenize、停止串处理、UTF-8 边界保持、推理/工具解析与流式输出；跨 chunk 状态和字节边界是常见错误源。 (`inference/shared/concepts/request-frontend/postprocess-parsing`, stable)
<!-- END GENERATED INDEX -->
