# vLLM 概念

<!-- BEGIN MANAGED NAVIGATION -->
本目录记录 vLLM-MetaX MACA fork 的运行时与优化流程概念卡；涉及 allocator、sleep/wake 与优化流程结论时，以卡片内的来源与边界为准。

> 状态（含子目录）：稳定版（stable）2 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 显存与睡眠模式

- [vLLM sleep-mode-memory](sleep-mode-memory/index.md) — 自动发现的子目录，待补充导航登记（共 1 张：稳定版 1）

### 优化循环与分流

#### 稳定版（stable）
- [vLLM-MetaX 证据驱动的优化分流方法学：input contract、双 trace、shortlist gate、source_patch/kernel_deep 分流与三条 AC](optimization-loop-dispatch.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- [sleep-mode-memory](sleep-mode-memory/index.md)

## 直属知识卡

- [vLLM-MetaX 证据驱动的优化分流方法学：input contract、双 trace、shortlist gate、source_patch/kernel_deep 分流与三条 AC](optimization-loop-dispatch.md) — 从所引来源材料的 vLLM-MetaX 单模型优化流程提炼可复用方法学（不依赖特定编排插件）：step0 三项必查与 workload 合法性、vllm_metax 命中路径速断与 PR fallback、trace 热点/adjacency 因果三分类与 shortlist 三 gate、SDK fused-op 速查、source_patch vs kernel_deep 分流、op_plan.json schema v5 与 hook_kind、clone/template scaffold 判定与 4 项 hard exit、dominant shape/sanity check/双基线、AC-MICRO/AC-E2E/AC-LOGIT 与 step9 事实汇总；来源为工作台约定，非 vLLM 官方 API，也无实测结果。 (`inference/vllm/concepts/optimization-loop-dispatch`, stable)
<!-- END GENERATED INDEX -->
