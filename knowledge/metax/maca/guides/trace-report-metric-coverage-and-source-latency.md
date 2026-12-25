---
type: Guide
title: trace-report metric_coverage 与 source-latency actionability：9/8/5 覆盖度、70/30 阈值与摘要字段
description: trace-report metric_coverage.summary 的 reported_metric_groups 9（+source_line_attribution 10）、parsed_not_promoted_groups 8、unavailable_dimensions 5/6；source-latency summary 字段、TRACE_REPORT_REQUIRE_SOURCE_LATENCY_SUMMARY=1 与 actionability 70/30 阈值。
tags:
- task.lookup
- task.validation
- task.optimization
- topic.performance
- topic.tooling
- topic.terminology
status: stable
created_at: '2026-12-22'
updated_at: '2026-12-22'
sources:
- key: metrics-coverage
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L637-L813
- key: metric-names-bound
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/05-c500-metric-names.md#L196-L233
- key: metrics-src-lat
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L310-L367
- key: render-src-lat
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/render.py#L177-L295
- key: dims-overlay
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L202-L239
aliases:
- metric_coverage
- source-latency actionability
- metric_coverage 9 8 5
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: metric-coverage-summary
  kind: code
  section: metric_coverage 与报告覆盖度
  scope:
    platforms:
    - c500
  evidence:
  - metrics-coverage
  - metric-names-bound
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L637-L813
  note: metric_coverage.summary 三个数：reported_metric_groups（基础 9 组：kernel_identity、bound_classification、cycletrace_instruction_mix、launch_resources、tail_and_balance、hardware_duty、memory_hierarchy、bank_conflict_private_atomic、roofline；source_latency.available=true 时追加 source_line_attribution 组→10）、parsed_not_promoted_groups（固定 8 项：raw name/cat、issue_density、launch.kernel_event_duration、top_api_calls_by_duration、all_scalars/all_charts、memory_data_flow raw、roofline raw、atomic-related scalars）、unavailable_dimensions（恒列 full per-PC stall attribution、full PM-sampling/per-AP timeline、sector/request & useful-bytes/sector、complete occupancy limiter decomposition、exact GVM/BSM buffer occupancy 共 5 项；source_latency 不可用时再加 source-line modeled attribution→6，可用时为 5）。每组给出 fields 与 role；unavailable 每项给 impact + required_artifact。
- id: source-latency-summary-actionability
  kind: code
  section: source-latency 摘要字段与 actionability 阈值
  scope:
    platforms:
    - c500
  evidence:
  - metrics-src-lat
  - render-src-lat
  - dims-overlay
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L310-L367
  note: load_source_latency_summary 读取 analysis/source_latency_<tag>.json；环境变量 TRACE_REPORT_REQUIRE_SOURCE_LATENCY_SUMMARY=1 时缺失/不可读/非对象直接抛错（严格路径）。返回 available、json/markdown/csv 路径、inputs（source、cycle_trace_json、lineinfo_input_kind/objdump/device_elf）、coverage（trace_events_total、trace_events_with_line_code、lineinfo_entry_instructions、raw_modeled_events/cycles、modeled_source_mapped_events/cycles、event/cycle share_pct、modeled_unmapped_reasons、unmodeled_no_fixed_cycle_events）、source_lines 前 10、top_modeled_instructions 前 10。Actionability（render.py）：top line 不存在→无源码行归因，不可选源码行 edit target；mapped_cycle_share_pct>=70→high（可指导首个源码行 edit target），>=30→medium（可排序候选行，但聚合指标仍决定诊断方向），<30→low（仅定位线索）。% total=该行 mapped modeled cycles/全部 modeled cycles（保守全局占比）；% mapped=该行 mapped modeled
    cycles/成功映射到源码行的 modeled cycles（仅已解释行间排序）。source-latency 是 CycleTrace/asm modeled attribution，不是完整 wall-clock stall share，不支持完整 per-PC stall hotspot 或逐 warp stall reason；top line 与 aggregate bound 不一致时保留为低置信线索。
gaps: []
---
## 直接结论

- `metric_coverage.summary.reported_metric_groups` 基础 9 组（加 source_line_attribution 为 10）、`parsed_not_promoted_groups=8`、`unavailable_dimensions` 恒列 5 项（source-latency 不可用时再加 1 项→6）。
- source-latency actionability：无 top line → 无源码行归因；`mapped_cycle_share_pct>=70`→high、`>=30`→medium、`<30`→low；`% total` 与 `% mapped` 都不是 wall-clock stall share。
- 适用范围与依据：C500（MACA）trace-report metric_coverage 与 source-latency 摘要；依据固定源仓 metrics/render 实现与 05 文档；覆盖度/阈值为脚本口径，非实测标定。

## metric_coverage 与报告覆盖度

- `metric_coverage.summary.reported_metric_groups`：基础 9 组（kernel_identity、bound_classification、cycletrace_instruction_mix、launch_resources、tail_and_balance、hardware_duty、memory_hierarchy、bank_conflict_private_atomic、roofline）；`source_latency.available=true` 时追加 `source_line_attribution` → 10。
- `parsed_not_promoted_groups = 8`：`cycle.raw_name_counts/raw_cat_counts`、`cycle.issue_density_inst_per_cycle`、`launch.kernel_event_duration`、`launch.top_api_calls_by_duration`、`profiler.all_scalars/all_charts`、`profiler.memory_data_flow` raw entries、`profiler.roofline` raw entries、atomic-related scalar fields。
- `unavailable_dimensions`：恒列 5 项（full per-PC stall attribution、full PM-sampling/per-AP utilization timeline、sector/request & useful-bytes/sector、complete occupancy limiter decomposition、exact GVM/BSM buffer occupancy over time）；source-latency 不可用时再加 `source-line modeled attribution` → 6，可用时 5。每项包含 `dimension`、`impact`、`required_artifact`。

## source-latency 摘要字段与 actionability 阈值

- `load_source_latency_summary(analysis_dir, tag)` 读取 `analysis/source_latency_<tag>.json`；环境变量 `TRACE_REPORT_REQUIRE_SOURCE_LATENCY_SUMMARY=1` 时路径缺失/不可读/非对象直接抛错。返回：`available`、`json/markdown/csv`、`inputs{source, cycle_trace_json, lineinfo_input_kind, lineinfo_objdump, lineinfo_device_elf}`、`coverage`（`trace_events_total`、`trace_events_with_line_code`、`lineinfo_entry_instructions`、`raw_modeled_events/cycles`、`modeled_source_mapped_events/cycles`、event/cycle 映射占比、`modeled_unmapped_reasons`、`unmodeled_no_fixed_cycle_events`）、`source_lines[:10]`、`top_modeled_instructions[:10]`。
- Actionability（`render.py:191-216`）：无 top line → 无源码行归因，不能从该表选源码行 edit target；`modeled_source_mapped_cycle_share_pct >= 70` → `high`（可指导首个源码行 edit target）；`>= 30` → `medium`（可排序候选源码行，但聚合指标仍决定诊断方向）；`< 30` → `low`（多数 modeled cycles 未映射到用户源码，仅作定位线索）。
- 语义：`% total` = 该源码行 mapped modeled cycles / 全部 modeled cycles（保守全局占比）；`% mapped` = 该源码行 mapped modeled cycles / 成功映射到源码行的 modeled cycles（只在已解释源码行之间比较）；两者都不是 wall-clock stall share。source-latency 是 CycleTrace/asm modeled attribution；top line 与 aggregate bound 一致时可提升源码行定位置信度，不一致时保留为主瓶颈分类之外的定位线索。完整输入/建模/质量边界见 [trace-report-source-latency-attribution](trace-report-source-latency-attribution.md)。

## 相关卡

- 指标字典入口：[c500-profiler-metrics](c500-profiler-metrics.md)
- source-line overlay 用法：[source-line attribution overlay](../../../kernel/shared/guides/profiling-source-line-overlay.md)
- source-latency 归因模型与质量边界：[trace-report-source-latency-attribution](trace-report-source-latency-attribution.md)
- 分诊入口：[profiling-bottleneck-triage](../../../kernel/shared/runbooks/profiling-bottleneck-triage.md)
