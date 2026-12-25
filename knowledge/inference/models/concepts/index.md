# 模型优化概念

<!-- BEGIN MANAGED NAVIGATION -->
本页汇总模型 PR 优化历史库的覆盖规模、文档卡片结构与启发式分类限制，以及跨模型性能 PR 方向目录；它只作方向先验，不是 recipe，也不含 MACA 实测。

> 状态（含子目录）：稳定版（stable）2 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 历史库总览

#### 稳定版（stable）
- [模型 PR 优化历史知识库（sglang/vllm 通用核心）：证据边界与使用方式](model-pr-optimization-history.md)

### 优化方向与编译融合

#### 稳定版（stable）
- [模型优化方向目录：12 个优化方向族与 vLLM torch.compile 融合 pass/pattern 清单](optimization-direction-catalog.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [模型 PR 优化历史知识库（sglang/vllm 通用核心）：证据边界与使用方式](model-pr-optimization-history.md) — 说明固定源仓中 model-pr-optimization-history 文档库的定位与证据边界：PR 审计记录而非实测报告、PR 标题百分比未在本仓复现、vllm_metax 覆盖偏薄；使用时应按模型 slug 读取对应框架历史并只提取实现文件/符号/热路径主题与验证风险，不把历史状态当当前上游或 MetaX 已测支持。 (`inference/models/concepts/model-pr-optimization-history`, stable)
- [模型优化方向目录：12 个优化方向族与 vLLM torch.compile 融合 pass/pattern 清单](optimization-direction-catalog.md) — 基于所引来源材料的模型优化史与 vLLM torch.compile 资料，汇总 12 个优化方向族、quick mapping、vLLM compile fusion pass/pattern 与“先查已有家族”原则；同时给出证据边界（上游 PR 启发式、非 MACA 实测）。 (`inference/models/concepts/optimization-direction-catalog`, stable)
<!-- END GENERATED INDEX -->
