---
type: Guide
title: source-line attribution overlay：source_latency coverage、% total / % mapped 与 top modeled instruction
description: trace-report source-line attribution overlay 用法：source_latency.available/source_lines 触发条件、coverage 与 modeled_source_mapped_cycle_share_pct、% total 与 % mapped 语义、top modeled instruction 与 aggregate bound 一致性、next_edit_lines 的 File 输出、Actionability 70/30 阈值，以及 modeled attribution ≠ wall-clock/per-PC/per-warp 边界。
tags:
- task.debugging
- task.optimization
- task.validation
- topic.performance
- topic.tooling
- topic.debugging
status: stable
created_at: '2026-12-22'
updated_at: '2026-12-22'
sources:
- key: dims-overlay
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L202-L239
- key: playbook-overlay
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L140-L157
- key: template-report
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/07-report-template.md#L105-L264
- key: render-next-edit
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/render.py#L663-L743
aliases:
- source-line overlay
- source_latency overlay
- '% total % mapped'
- top modeled instruction
platforms:
- c500
claims:
- id: source-latency-overlay
  kind: doc
  section: Source-line attribution overlay
  scope:
    platforms:
    - c500
  evidence:
  - dims-overlay
  - playbook-overlay
  - template-report
  - render-next-edit
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L140-L157
  note: 当 analysis/source_latency_<tag>.json 存在且 source_latency.available=true、source_lines 非空时，报告叠加源码行级 modeled cycle attribution：`source_latency.coverage.modeled_source_mapped_cycle_share_pct` / `modeled_source_mapped_event_share_pct`、`modeled_unmapped_reasons`、`unmodeled_no_fixed_cycle_events`、`source_lines[*].file/line/source_text/pct_total_cycles/pct_mapped_cycles/top_modeled_instruction`。判断顺序：先看 coverage 再看 top line；coverage 低只做低置信定位；% total=该行 mapped modeled cycles/全部 modeled cycles（保守全局占比），% mapped=该行 mapped modeled cycles/已成功映射源码行的 modeled cycles（仅已解释行间相对排序）；top line 的 instruction/category 与 aggregate bound 主信号一致时可提升 Next Concrete Edit 定位置信度，不一致时保留为定位线索、不改变主瓶颈分类。触发 overlay：available=true 且 source_lines 非空；优先修改：先按 aggregate 指标选 compute/memory/latency/occupancy/mixed/unclear 方向，再用 top line 选最具体修改入口；render.next_edit_lines 在 top line 存在时把 File 写为 `<file:line> from source-latency top modeled-cycle attribution` 并提示确认编辑后映射仍指向预期路径，否则写“当前 artifacts 无源码行归因，需外部提供/确认文件”。排除：coverage 低、top line
    为空、unmapped/unmodeled 占比高时不给高置信源码行结论；不得把 source-latency 百分比解释为完整 wall-clock stall share、完整 per-PC stall hotspot 或逐 warp stall reason；报告 3.8 必须声明 modeled attribution 与聚合指标仍是 bound 分类依据。
gaps: []
---
## 直接结论

- 只有在 `analysis/source_latency_<tag>.json` 存在且 `source_latency.available=true`、`source_lines` 非空时才启用 source-line overlay；它是 CycleTrace/asm modeled attribution，不改变聚合 bound 主瓶颈分类。
- 顺序是**先看 coverage 再看 top source line**；coverage 低只做低置信定位。`% total` = 该行 mapped modeled cycles / 全部 modeled cycles；`% mapped` = 该行 mapped modeled cycles / 已成功映射源码行的 modeled cycles。
- top line 的 instruction/category 与 aggregate bound 主信号一致时可提升 Next Concrete Edit 的定位置信度；不一致时只作定位线索。不能解释成完整 wall-clock stall share、完整 per-PC stall hotspot 或逐 warp stall reason。
- 适用范围与依据：C500（MACA）trace-report 的 source-line overlay；依据固定源仓 04/06/07 分析/报告模板与 render.next_edit 实现；是 modeled attribution，不改变 aggregate bound 分类。

## Source-line attribution overlay

当 `analysis/source_latency_<tag>.json` 存在且 `source_latency.available=true`、`source_lines` 非空时：

- 可用字段：`source_latency.coverage.modeled_source_mapped_cycle_share_pct`、`modeled_source_mapped_event_share_pct`、`modeled_unmapped_reasons`、`unmodeled_no_fixed_cycle_events`、`source_lines[*].file/line/source_text/pct_total_cycles/pct_mapped_cycles/top_modeled_instruction`。
- 判断顺序：**先看 coverage 再看 top source line**；coverage 低只能做低置信定位。
- `% total` = 该源码行 mapped modeled cycles / 全部 modeled cycles（保守全局占比）；`% mapped` = 该源码行 mapped modeled cycles / 已成功映射源码行的 modeled cycles（看已解释源码行之间的相对排序）。
- top line 的 instruction/category 与 aggregate bound 主信号一致时，可提升 Next Concrete Edit 的定位置信度；不一致时保留为定位线索，不改变主瓶颈分类。
- 触发/机制：把 CycleTrace 指令事件与 lineinfo objdump 映射到用户源码行，输出 CycleTrace/asm modeled cycle attribution；定位可先检查的源码语句，不改变三工具 aggregate 主瓶颈分类。
- 优先修改：先按 aggregate 指标选 compute/memory/latency/occupancy/mixed/unclear 方向，再用 top line 选最具体修改入口；`next_edit_lines` 在 top line 可用时把 File 写为 `<file:line>` 并提示确认编辑后映射仍指向预期路径；否则 File 写“当前 artifacts 无源码行归因，需外部提供/确认”。
- 排除：coverage 低、top line 为空、unmapped/unmodeled 占比高时不给高置信源码行结论；不得把 source-latency 百分比解释为完整 wall-clock stall share、完整 per-PC stall hotspot 或逐 warp stall reason；报告 3.8 必须声明 modeled attribution 不替代聚合 bound 分类。
- Actionability 阈值：mapped cycle share >=70 high（指导首个源码行 edit target）、>=30 medium（排序候选行，聚合指标仍决定方向）、<30 low（仅提示）；无 attributed line 时不能从该表选 edit target。

## 相关卡

- 分诊入口与单点收敛：[profiling-bottleneck-triage](../runbooks/profiling-bottleneck-triage.md)
- Tensor gate 与 Next Concrete Edit：[trace-report Tensor gate 与 Next Concrete Edit](trace-report-tensor-gate-and-next-edit.md)
- source-latency 输入/归因模型/报告门禁：[trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)
- source-latency 摘要字段与 actionability 报告：见指标字典入口 [c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
- 多 usecase 决策边界：[trace-report-usecase-decision-routing](trace-report-usecase-decision-routing.md)
