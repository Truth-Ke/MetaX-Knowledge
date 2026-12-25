# 推理

<!-- BEGIN MANAGED NAVIGATION -->
推理领域分为框架适配（SGLang 沐曦适配、vLLM 适配、模型源码接口与优化历史）与跨框架通用推理机制两部分；框架适配按能力、指南、配方、排障、固定版本接口和历史组织，通用机制按请求、调度、显存、并行、算子等主题及通用实施指南组织。

> 状态（含子目录）：稳定版（stable）250 张 · 草稿（draft）23 张 · 已废弃（deprecated）0 张。

## 主题导航

### 框架适配与源码接口

- [SGLang 沐曦适配](sglang/index.md) — MetaX-MACA/sglang 的分支适配、能力契约、配置配方与排障入口（共 76 张：稳定版 72 · 草稿 4）
- [vLLM 适配](vllm/index.md) — 上游 vLLM 编译归属、参数覆盖（override）与 vLLM-MetaX MACA fork 插件、平台、补丁、GEMM、注意力/MoE 后端及 allocator 适配（共 39 张：稳定版 23 · 草稿 16）
- [模型源码接口与优化历史](models/index.md) — Qwen/GLM/Kimi/MiniMax/DeepSeek 等模型族的源码接口与适用条件、跨模型优化方向目录与上游 PR 优化历史（共 10 张：稳定版 10）

### 跨框架通用机制

- [通用推理机制](shared/index.md) — 跨推理框架复用的请求、调度、显存、并行与算子机制概念，以及优化循环、Profiling、精度量化、工程接入与服务压测通用指南（共 147 张：稳定版 145 · 草稿 2）

### 自动发现的子主题

- [pytorch](pytorch/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：草稿 1）
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- [models](models/index.md)
- [pytorch](pytorch/index.md)
- [sglang](sglang/index.md)
- [shared](shared/index.md)
- [vllm](vllm/index.md)

## 直属知识卡

- （无）
<!-- END GENERATED INDEX -->
