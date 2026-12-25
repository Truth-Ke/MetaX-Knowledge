---
type: Guide
title: C500 CycleTrace 指标模型：cat 七类、nop_pct、span_cycles、WIF 四分位与 gvm_600cy_peak
description: C500 trace-report CycleTrace 指标定义与派生：cat 七类 MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU、total_instructions、name 子事件 S_NOP/Branch/GVM Load/GVM Store/Synchronization、span_cycles 与 issue_density_inst_per_cycle、WIF sweep 线性插值四分位 wif_mean/p25/p50/p75/max、gvm_600cy_peak 600-cycle 滑窗、dur=4 是 issue slot 非延迟。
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
- key: parsers-cycle
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/parsers.py#L13-L108
- key: utils-numeric
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/utils.py#L10-L42
- key: metric-names-core
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/05-c500-metric-names.md#L18-L115
- key: dims-d2
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L45-L67
aliases:
- CycleTrace WIF gvm_600cy_peak
- C500 CycleTrace 指标模型
- gvm_600cy_peak
- WIF 四分位
- CycleTrace cat 分类
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: ct-instruction-wave-model
  kind: code
  section: CycleTrace 指令分类与 wave 派生指标
  scope:
    platforms:
    - c500
  evidence:
  - parsers-cycle
  - utils-numeric
  - metric-names-core
  - dims-d2
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/parsers.py#L13-L108
  note: 主分类用 cat：MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU；total_instructions=七类计数和（不含 Wave start/end 等 metadata）；category_pcts=pct(count,total)。name 级子事件：S_NOP（nop_pct=S_NOP/total）、Branch（branch_pct）、GVM Load/GVM Store（合入 GLOBAL，gvm_pct=GLOBAL/total）、Synchronization（sync_count，仅计数不是等待 stall cycle）；STE cat 含 STE-name、S_NOP、Branch。span_cycles=max(Wave end ts)-min(Wave start ts)（前提 starts/ends 均非空，否则 0）；issue_density=total/span（sanity check，不替代真实 IPC）。WIF：把 Wave start 记 +1、Wave end 记 -1 按 ts 排序做 sweep，每次事件后记录当前 active 数，得到 samples；wif_mean=均值，wif_max=max，p25/p50/p75 用线性插值分位数 pos=(n-1)*q、lo=floor、hi=ceil、value=lo*(hi-pos)+hi*(pos-lo)。gvm_600cy_peak：对全部 GVM Load/Store 的 ts 排序，滑动窗口保持 ts[right]-ts[left]<=600，取窗口内最大事件数（sliding_window_peak；因去重 left 直到差值<=width），是压力代理不是精确 buffer occupancy。dur=4 是 issue slot 宽度不是真实执行延迟；WIF 是 raw CycleTrace 波数分布，确认 counter scope 前不要换算 waves/AP。
gaps: []
---
## 直接结论

- CycleTrace 主分类看 `cat` 七类：`MTE`、`STE`、`MMA`、`BSM`、`GLOBAL`、`ARRIVE`、`LDU`；`total_instructions` 只计七类之和，不含 `Wave start`/`Wave end` metadata。
- `name` 是子事件：`S_NOP`→`nop_pct`、`Branch`→`branch_pct`、`GVM Load`/`GVM Store` 合入 `GLOBAL`（`gvm_pct`）、`Synchronization` 只记 `sync_count`（事件数不是 stall cycle）。
- `span_cycles`、`issue_density`、WIF 四分位与 `gvm_600cy_peak` 都是按事件时间戳重建的周期/压力代理；`dur=4` 是 issue slot 宽度，不是真实执行延迟。
- 适用范围与依据：C500（MACA）CycleTrace 指标；依据固定源仓 parsers.py、metrics.py 与 04/05 文档；属于脚本/文档口径，不是实测标定。

## CycleTrace 指令分类与 wave 派生指标

- **硬件主分类 `cat`**：`MTE`、`STE`、`MMA`、`BSM`、`GLOBAL`、`ARRIVE`、`LDU` 七类。`total_instructions = Σ cat counts`（不计 `Wave start`/`Wave end` 等 metadata）；`category_counts`/`category_pcts` 按七类汇总。
- **`name` 作为子事件**：`S_NOP` → `nop_pct = S_NOP/total×100`；`Branch` → `branch_pct`；`GVM Load`/`GVM Store` 归入 `GLOBAL`（`gvm_total = cats["GLOBAL"]`、`gvm_pct`）；`Synchronization` 只记 `sync_count`，是事件计数，不是等待 stall cycle。`STE` cat 同时包含 STE-name、`S_NOP`、`Branch`。
- **`span_cycles`**：`max(Wave end ts) - min(Wave start ts)`；缺任一则 0。`issue_density_inst_per_cycle = total / span`（保留 6 位），只是 sanity check，不替代 mcProfiler 真实 IPC。
- **WIF（Wave In Flight）重建**：把每个 `Wave start` 变成 `(ts,+1)`、每个 `Wave end` 变成 `(ts,-1)`，按 ts 排序做 scan，每个事件后记录当前 active 数作为 sample。`wif_mean`=均值，`wif_max`=最大；四分位用线性插值：
  `pos=(n-1)*q; lo=floor(pos); hi=ceil(pos); value=ordered[lo]*(hi-pos)+ordered[hi]*(pos-lo)`。
  例：samples `[0,1,1,2]`（n=4）→ P25: pos=0.75 → `0×0.25+1×0.75=0.75`；P75: pos=2.25 → `1×0.75+2×0.25=1.25`。这是 raw wave 计数分布，**确认 counter scope 前不要换算成 waves/AP**。
- **`gvm_600cy_peak`**：取全部 `name ∈ {GVM Load, GVM Store}` 的 `ts` 升序，维护左右指针；`while ts[right]-ts[left] > 600: left += 1`，记录窗口内事件数最大值。例：ts=[0,100,300,700,750]（width=600）→ 最长窗口 [0..300] 3 个、[100..700] 3 个、[300..750] 2 个，peak=3。它是压力代理，不是精确 buffer occupancy。
- **`dur=4`**：CycleTrace 不以真实延迟记录指令，`dur=4` 是 issue slot 计数；真实延迟/周期口径只能看 mcProfiler 的 `MTE_4CYCLES/MTE_16CYCLES/MMA_16CYCLES/MMA_32CYCLES` 等或 source-latency 的固定 cycle 模型。

## 相关卡

- 指标字典入口：[c500-profiler-metrics](c500-profiler-metrics.md)
- mcTracer 字段：[C500 mcTracer 字段与 effective_occupancy_pct](c500-mctracer-fields-and-occupancy.md)
- mcProfiler 字段映射：[C500 mcProfiler 字段映射](c500-mcprofiler-field-map.md)
- Roofline 派生：[C500 经验 Roofline 派生](c500-roofline-peaks-and-placement.md)
- 禁用口径：[c500-profiler-metrics](c500-profiler-metrics.md)
