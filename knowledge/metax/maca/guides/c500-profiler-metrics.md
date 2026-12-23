---
type: Guide
title: C500 profiler 指标字典入口：CycleTrace / mcTracer / mcProfiler 字段、派生公式、阈值与禁用口径
description: trace-report metrics_all 的 C500 指标字典入口：按问题导航 CycleTrace cat 七类/span_cycles/WIF/gvm_600cy_peak、mcTracer 字段与 C1 effective_occupancy 冲突、mcProfiler 原始名→JSON 字段、经验 Roofline 峰值乘数 16/128/2048/4096 与 VL1/L2C 常数/placement、bound 阈值与 diagnose 7 类 finding、metric_coverage 9/8/5 与 source-latency actionability 70/30 专题卡；附禁用口径、N/A 与 0 值边界和新旧副本差异。
tags:
- task.lookup
- task.validation
- task.optimization
- topic.performance
- topic.tooling
- topic.terminology
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: metric-names-banned
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/05-c500-metric-names.md#L235-L246
- key: dims-bound
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L242-L271
- key: playbook-tail
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L159-L185
- key: dims-d1
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L15-L41
- key: dims-d4
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L99-L131
- key: dims-d5
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L135-L163
- key: constants-key
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/constants.py#L46-L107
- key: metrics-scope
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L143-L248
- key: metrics-skip-scope
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L56-L66
- key: artifacts-skip-scope
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/artifacts.py#L152-L169
- key: top-constants
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: trace-report/scripts/trace_report/constants.py#L46-L105
- key: top-metrics-analyze
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: trace-report/scripts/trace_report/metrics.py#L24-L102
- key: metric-names
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/05-c500-metric-names.md#L1-L252
- key: metric-names-core
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/05-c500-metric-names.md#L18-L115
aliases:
- c500-profiler-metrics
- C500 profiler 指标字典
- trace-report metrics_all 字段
platforms:
- c500
claims:
- id: disabled-interpretations
  kind: doc
  section: 禁用口径与不可用边界
  scope:
    platforms:
    - c500
  evidence:
  - metric-names-banned
  - dims-bound
  - playbook-tail
  - dims-d1
  - dims-d4
  - dims-d5
  locator: metax_atomic_skills/skills/trace-report/references/05-c500-metric-names.md#L235-L246
  note: 禁用旧口径：不用 ipc_est 当 IPC（用 profiler.real_ipc）；不用 CycleTrace dur=4 推真实延迟；不用 name 作 Instruction Distribution 主分类（用 cat）；不把 AP busy Duty 当 headline bound 依据（单位/尺度未确认，只作上下文；replay 窗口长时可能接近 0）；不声称完整 per-warp stall reason、完整 per-PC stall hotspot 或 coalescing sectors/request；source-latency 可用时也只声称 CycleTrace/asm modeled source-line attribution 与 top modeled instruction，不改写成 wall-clock stall share；不声称完整 PM-sampling/per-AP 利用率时间线，只能用 span_cycles、WIF 四分位、GVM 600-cycle peak、DPC compute cycles、achieved/dispatched waves 做有限事件时间线与 aggregate balance proxy。其他边界：effective_occupancy_pct==0 是资源字段不可用或互相矛盾，不是低 occupancy 结论（仅 0<x<25 触发）；streg occupancy limiter 需编译器/汇编；VL1 默认可能关闭，cache headline 优先 L2C hit rate；global_memory_read/write_bytes 与 DNOC req 不等同 sector/request；GVM 600-cycle peak 是压力代理；没有 mcProfiler roofline 字段不得生成 Roofline 强结论；skipped/missing mcProfiler 时 duty/IPC/cache/bank conflict/Roofline 为 N/A 而非 0。
- id: copy-and-evidence-boundary
  kind: doc
  section: 版本差异与证据边界
  scope:
    platforms:
    - c500
  evidence:
  - constants-key
  - metrics-scope
  - metrics-skip-scope
  - artifacts-skip-scope
  - top-constants
  - top-metrics-analyze
  - metric-names
  - metric-names-core
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/constants.py#L46-L107
  note: KEY_METRICS 在新旧副本均为 58 项（新版 constants.py L48-L107，旧版 L46-L105），但新版 metrics.py 额外含 collection_scope、source_latency summary、per-kernel/usecase 字段与更长 coverage；旧顶层 metrics.py（522 行）只有基础 analyze/classify_bound/diagnose/coverage，无 collection_scope/source_latency/per-kernel 逻辑。新版 05 文档亦有 collection_scope.* 字段（如 cycle_trace_kernel_filter_enabled/name/repeat/sample_mode/scope_note、mcprofiler_scope 6 值 command-level/per-kernel/per-kernel-multiple-occurrences/per-usecase-ref/per-kernel-unmatched/per-usecase-multiple-occurrences、mcprofiler_occurrence_count、mcprofiler_scope_note）与 target_invocation_scope（single/multiple）；**代码另有第七值 `skipped`**：SKIP_MCPROFILER=true 时 metrics.py 设 collection_scope["skip_mcprofiler"]=true、mcprofiler_scope="skipped" 与 note（profiler metrics are intentionally unavailable），artifacts.py 同样生成 skipped scope，05 文档六值未列该值（文档-代码差异）；collection_manifest 还记录 requested_maca_visible_devices/selected_maca_visible_devices/auto_selected_device。引用指标/公式/阈值时必须固定副本（新版路径 metax_atomic_skills/skills/trace-report/references/...），不可混用旧版行号。源仓无
    metrics_all 样例产物与真实 C500 指标数值；Roofline 峰值/usage 是 mcProfiler 图表上下文与经验派生，不是已验证平台峰值；外部 profiler 指标映射（如 sector/request、逐 warp stall reason 对照）未在脚本输出中提供，不作为本卡证据。
gaps: []
---
## 直接结论

- 本卡是 trace-report `metrics_all` 的 C500 指标字典入口：CycleTrace 指令/wave 模型、mcTracer 字段、mcProfiler 原始名映射、经验 Roofline 派生、bound 阈值/diagnose、metric_coverage/source-latency 摘要已按问题拆到下方专题卡。
- 阈值/峰值乘数是脚本实现与经验上下文，不是实测标定；Roofline usage 的 14976/4608 是按 `core_clk=1.125` 的演示算例，不是文档示例图或实测。
- 读数值前先核对三处文档-代码冲突（`effective_occupancy_pct` 取非零最小、compute 信号含 `ap_mma_duty_pct>=30`、`nop_pct>10` 不受 memory_pressure 门控）与 `mcprofiler_scope=skipped` 第 7 值。
- 需要把指标映射到分诊/编辑动作时跳转 [profiling-bottleneck-triage](../../../kernel/shared/runbooks/profiling-bottleneck-triage.md)；需要改采集范围或 usecase 拆分时看 [trace-report-kernel-filter-and-usecase-split](trace-report-kernel-filter-and-usecase-split.md)。

## 指标专题卡导航

| 问题 / 字段族 | 直达专题卡 |
|---|---|
| CycleTrace 七类硬件 `cat`、`name` 子事件、`span_cycles`、WIF 四分位、`gvm_600cy_peak`、`dur=4` | [C500 CycleTrace 指标模型](c500-cycletrace-metric-model.md) |
| mcTracer kernel event、`args.name`/`grid/block/mem`、`mtreg_occupancy_pct`、`shared_memeory_occupancy` typo、`effective_occupancy_pct` C1 冲突、`kernel_event_duration` | [C500 mcTracer 字段与 effective_occupancy_pct](c500-mctracer-fields-and-occupancy.md) |
| mcProfiler dumped/txt JSON 解析、原始名→JSON 字段、DPC spread、ISU stall、Compute Cycles Rate、Memory Data Flow Chart | [C500 mcProfiler 字段映射](c500-mcprofiler-field-map.md) |
| 经验 Roofline 峰值乘数、VL1/L2C 常数、placement/gap 公式与 20/60/50 阈值 | [C500 经验 Roofline 派生](c500-roofline-peaks-and-placement.md) |
| `bound` 信号阈值、coarse/detailed 标签、`diagnose()` 7 类 finding、C1/C2/C3 文档-代码冲突 | [C500 bound 阈值与自动 diagnose](c500-bound-thresholds-and-diagnose.md) |
| `metric_coverage` 9/8/5（source-latency 变化）、报告置信度、source-latency 摘要字段与 actionability 70/30、3.8/3.9 章节 | [trace-report metric_coverage 与 source-latency actionability](trace-report-metric-coverage-and-source-latency.md) |

## 禁用口径与不可用边界

- 不用旧 `ipc_est` 当 IPC；真实 IPC 用 `profiler.real_ipc`。
- 不用 CycleTrace `dur=4` 推真实延迟；`dur=4` 只是 issue slot 标记。
- 不用 `name` 做 Instruction Distribution 主分类；主分类用 `cat`（`name` 只解释子事件）。
- 不把 `AP busy Duty` 当 headline bound 依据：单位/尺度未确认，且 profile 窗口长（如 mcProfiler 多次 replay）时 AP busy 占比会很低；只作上下文。
- 不声称完整 per-warp stall reason、完整 per-PC stall hotspot 或 global coalescing sectors/request；source-latency 可用时也只声称 modeled source-line attribution 与 top modeled instruction，不得改写成 wall-clock stall share。
- 不声称完整 PM-sampling/per-AP 利用率时间线；只有 `span_cycles`、WIF 四分位、`gvm_600cy_peak`、DPC compute cycles、achieved/dispatched waves 等有限事件时间线与 aggregate balance proxy。
- `effective_occupancy_pct==0` 是资源字段不可用/互相矛盾信号，不是低 occupancy 结论；只有 `0<x<25` 触发低 occupancy 规则。`streg` occupancy limiter 需要编译器/汇编证据。
- `shared_memory_efficiency_pct==0` 且 `avg_conflict_cycles_per_inst==0` 不能单独判 bank conflict；必须确认确有 shared memory 访问。
- VL1 默认可能关闭；未确认开启 VL1 时优先用 L2C hit rate 作 cache headline；`global_memory_read/write_bytes`、DNOC req 与 global instructions 不是 sector/request 等价计数，不能据此声称 coalescing 质量。
- 缺少/SKIP mcProfiler 时，duty、IPC、cache hit、bank conflict、经验 Roofline 字段一律为 `N/A`，不能当 0 参与阈值或强结论；ISU stall layout 是 issue-side 上下文，不是逐 warp stall reason。
- 没有 mcProfiler roofline 字段时不生成 Roofline 强结论；Roofline peak/usage/placement/gap 是图表上下文和公式派生，不能替代 operator-specific 理论 FLOP/Byte。

## 版本差异与证据边界

- 新旧 trace-report 双副本：`KEY_METRICS` 在两版均为 **58 项**（新版 `constants.py:48-107`；旧顶层 `constants.py:46-105`）；新版 `metrics.py` 增加 `collection_scope`、`source_latency` summary、per-kernel/usecase 字段与更完整 coverage；旧顶层 `metrics.py`（522 行，`analyze_artifacts` L24-102）无 `collection_scope`/`source_latency`/per-kernel 逻辑。新版 05 文档包含 `collection_scope.*`（`cycle_trace_kernel_filter_enabled`、`cycle_trace_kernel_name`、`cycle_trace_kernel_repeat`、`cycle_trace_sample_mode`、`cycle_trace_scope_note`、`mcprofiler_scope` 六值 `command-level|per-kernel|per-kernel-multiple-occurrences|per-usecase-ref|per-kernel-unmatched|per-usecase-multiple-occurrences`、`mcprofiler_occurrence_count`、`mcprofiler_scope_note`）与 `target_invocation_scope`（`single_target_kernel_launch|multiple_target_kernel_launches`）。**注意代码还支持第七值 `skipped`**：`SKIP_MCPROFILER=true` 时 `collection_scope.skip_mcprofiler=true`、`mcprofiler_scope="skipped"`，note 为 `mcProfiler was skipped by SKIP_MCPROFILER=true; profiler metrics are intentionally unavailable.`（`metrics.py:56-59`；`artifacts.py:152-166` 同样在 skip 时置 skipped）；05 文档六值未列 skipped，属文档遗漏。`collection_manifest.json` 另记录设备选择字段 `requested_maca_visible_devices`/`selected_maca_visible_devices`/`auto_selected_device`（`artifacts.py:167-169`）。引用行号/字段前先固定副本（本卡以 `metax_atomic_skills/skills/trace-report/references/` 为准）。
- 源仓没有 `metrics_all_<tag>.json` 样例产物或真实 C500 运行数值；本卡所有阈值、乘数、常数和公式均为脚本级/文档级事实，不是实测标定。
- Roofline 的峰值乘数、cache 常数、usage 与 gap 是 mcProfiler 图表上下文/经验派生，不能写成“已验证 C500 峰值”；外部 profiler 的逐 warp stall、sector/request 等对照未由当前脚本输出，不作为本卡证据。
- 涉及硬件/平台上限或实测数字时停止外推：需要实测证据时参考已有 C500 实测卡或按 [c500-profiler-metrics 的界限](#禁用口径与不可用边界) 保持数据边界。

## 相关卡

**何时跳转**：当你要把指标字典用于实际诊断顺序或排除项时，跳到 [profiling-bottleneck-triage](../../../kernel/shared/runbooks/profiling-bottleneck-triage.md)；当数值来自 kernel filter/多 occurrence 拆分时需要看 [trace-report-kernel-filter-and-usecase-split](trace-report-kernel-filter-and-usecase-split.md)。其余相关主题见下方。

- 工具链与采集入口：[profiling-toolchain](../../../kernel/shared/guides/profiling-toolchain.md)
- 前门分诊与 A–H 模式：[profiling-bottleneck-triage](../../../kernel/shared/runbooks/profiling-bottleneck-triage.md)
- 采集/报告排错 TR-*：[trace-report-troubleshooting](../../../kernel/shared/runbooks/trace-report-troubleshooting.md)
- 单 kernel 过滤与 usecase 拆分：[trace-report-kernel-filter-and-usecase-split](trace-report-kernel-filter-and-usecase-split.md)
- source-latency 归因契约：[trace-report-source-latency-attribution](trace-report-source-latency-attribution.md)
- 指标解释方法论与反例：[roofline-and-metric-interpretation](../../../kernel/shared/guides/roofline-and-metric-interpretation.md)
- 通用 Roofline 概念：[roofline-and-arithmetic-intensity](../../../inference/shared/concepts/roofline-and-arithmetic-intensity.md)
- 通用报告契约：[profiling-report-evidence-contract](../../../kernel/shared/guides/profiling-report-evidence-contract.md)
- 相关 runbook：[compute-bound](../../../kernel/shared/runbooks/compute-bound.md)、[memory-bound](../../../kernel/shared/runbooks/memory-bound.md)、[pipeline-stalls](../../../kernel/shared/runbooks/pipeline-stalls.md)、[low-occupancy](../../../kernel/shared/runbooks/low-occupancy.md)、[shared-memory-pressure](../../../kernel/shared/runbooks/shared-memory-pressure.md)、[register-pressure](../../../kernel/shared/runbooks/register-pressure.md)、[wave-tail](../../../kernel/shared/runbooks/wave-tail.md)、[atomic-contention](../../../kernel/shared/runbooks/atomic-contention.md)
- 现有硬件与观测：[c500](../../hardware/guides/c500.md)、[matrix-compute](../../hardware/guides/matrix-compute.md)、[memory-hierarchy](../../hardware/guides/memory-hierarchy.md)
