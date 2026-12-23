# 模型优化概念

<!-- BEGIN MANAGED NAVIGATION -->
本页汇总模型 PR 优化历史库的覆盖规模、文档卡片结构与启发式分类限制，以及跨模型性能 PR 方向目录；它只作方向先验，不是 recipe，也不含 MACA 实测。

> 状态（含子目录）：稳定版（stable）2 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 历史库总览

#### 稳定版（stable）
- [模型 PR 优化历史知识库（sglang/vllm 通用核心）：结构、规模、查询方式与证据边界](model-pr-optimization-history.md)

### 优化方向与编译融合

#### 稳定版（stable）
- [模型优化方向目录：12 个性能 PR 方向族与 vLLM torch.compile 融合 pass/pattern 清单](optimization-direction-catalog.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [模型 PR 优化历史知识库（sglang/vllm 通用核心）：结构、规模、查询方式与证据边界](model-pr-optimization-history.md) — 说明 metax_agent4kernel 源仓中 model-pr-optimization-history 的目录结构、155 个 Markdown（153 篇模型历史文档 + 顶层 README/SKILL）/2,552 张 PR 卡的规模与分类统计、query.py 的可用参数与拒绝行为、统一文档结构及 title/文件命中级证据边界，不含实测数字与运行时复现。 (`inference/models/concepts/model-pr-optimization-history`, stable)
- [模型优化方向目录：12 个性能 PR 方向族与 vLLM torch.compile 融合 pass/pattern 清单](optimization-direction-catalog.md) — 基于所引来源材料的模型 PR 优化史与 vLLM torch.compile 资料，汇总 663 张性能 PR 卡/52 个模型族的 12 个优化方向族、quick mapping、op_plan 字段枚举、vLLM compile fusion pass/pattern 与“先查已有家族”原则；同时给出代表 PR 审计卡样例与证据边界（上游 PR 启发式、非 MACA 实测）。 (`inference/models/concepts/optimization-direction-catalog`, stable)
<!-- END GENERATED INDEX -->
