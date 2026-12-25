---
type: Guide
title: C500 mcProfiler 字段映射：dumped/txt JSON、DPC spread、ISU stall、Compute Cycles 与 Memory Data Flow
description: C500 trace-report mcProfiler 原始名到 JSON 字段映射：dumped/txt JSON、parse_optional_number 与 empty_profiler N/A、Total Instructions/Compute Instructions/Total Cycles、AP MTE/STE/MMA Duty、VLS/L2C Duty、real_ipc、VL1/L2C Hit Rate、Dnoc Read Average Latency/Req、shared memory efficiency/conflict、WAVES/Achieved waves、Instructions Comparison、DPC Computing cycles spread_pct、ISU stall cycles layout、Compute Instructions Cycles Rate 与 Memory Data Flow Chart。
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
- key: parsers-profiler
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/parsers.py#L177-L312
- key: metric-names-mem-wsm
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/05-c500-metric-names.md#L117-L166
- key: metric-names-core
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/05-c500-metric-names.md#L18-L115
aliases:
- mcProfiler 指标映射
- mcProfiler JSON 字段
- DPC Computing cycles comparison
- dpc_compute_imbalance_pct
- ISU stall cycles layout
- Memory Data Flow Chart
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: mcprofiler-field-map
  kind: code
  section: mcProfiler 原始名到 JSON 字段映射
  scope:
    platforms:
    - c500
  evidence:
  - parsers-profiler
  - metric-names-mem-wsm
  - metric-names-core
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/parsers.py#L177-L312
  note: 解析 dumped 与 txt 两个 JSON：遍历每个 section 的 entries；dumped 用 entry["data"]，txt 用 entry["value"]；dict 值归入 charts，标量经 parse_optional_number 归入 scalars（缺失→NA，不按 0）。代表性映射：Total Instructions→total_instructions；Compute/Memory Instructions；Total Cycles；AP active cycles；AP MTE/STE/MMA Duty ratio→ap_*_duty_pct；VLS Duty ratio→vls_duty_pct；L2C Duty ratio→l2c_duty_pct；instruction per cycle→real_ipc；instruction throughput / efficiency→*；instructions per AP；average cycles per instruction；average latency of all stages per instruction；average latency per load/store/atomic instruction；average cycles per atomic instruction；VL1/L2C/Constant SL1 Hit Rate；Dnoc Read Average Latency；Dnoc Read Req/Dnoc Write Req；Global Memory Read/Write bytes；Global Read/Write Instructions；VL1 Read/Write Instructions；L2C Read/Write Instructions；Constant Read / SL1 / L2 Instructions；shared memory 的 load instructions/store instructions/shared memory access efficiency/average conflict cycles per instruction/average cycles per load/store
    instruction；WORKGROUPS、WAVES（dispatched_waves 优先 "Dispatched waves" 回退 "WAVES"）、Achieved waves、Average Wave life cycles、AP busy Duty、Compute Instructions busy Duty、memory_access_per_second。Charts→派生：Instructions Comparison→hardware_instruction_counts（每类计数 + hw_<name.lower()>_pct）；DPC Computing cycles comparison→min/avg/max/spread_pct，spread_pct=(max-min)/avg*100，即 dpc_compute_imbalance_pct；Dnoc Read Latency Histogram→各桶百分比；VL1 partition stall cycles layout→summary；Compute Instructions Cycles Rate→按 key 前缀 MTE_/MMA_ 汇总为 mte_cycles_pct/mma_cycles_pct（未匹配前缀只进 total/shares）；ISU stall cycles layout→total/top/top_cycles/top_pct/shares_pct；Memory Data Flow Chart→memory_data_flow 原图与 render 的别名分组（global/shared/constant/private/generic/generic_vl1c/const_sl1c/vl1c_l2c/l2c_global）。无 dumped 且无 txt 时 empty_profiler()：available=false，所有标量字段为 NA（不是 0），charts 为空。
gaps: []
---
## 直接结论

- 同时读取 `mcprofiler_report_dumped.json` 与 `mcprofiler_report.txt.json`；两者都缺时 `empty_profiler()`：`available=false`，所有标量字段为 `N/A`（不是 0），charts 为空。
- dumped entry 取 `data`，txt entry 取 `value`；dict 值归入 charts，标量经 `parse_optional_number`，缺失/非数字为 `N/A`。
- `dpc_compute_imbalance_pct = spread_pct = (max-min)/avg×100`；`Compute Instructions Cycles Rate` 按 key 前缀 `MTE_`/`MMA_` 汇总；`ISU stall cycles layout` 是 issue-side 上下文，不是逐 warp stall reason。
- 适用范围与依据：C500（MACA）mcProfiler 字段映射；依据固定源仓 parsers.py 与 05 文档；缺字段为 N/A 不按 0，无实测产物。

## mcProfiler 原始名到 JSON 字段映射

解析逻辑：同时读取 `mcprofiler_report_dumped.json` 与 `mcprofiler_report.txt.json`；若两者都缺 → `empty_profiler()`（`available=false`，所有标量字段 `N/A`，charts 为空）。dumped 的 entry 取 `data`，txt 的 entry 取 `value`；dict 值是 chart，标量经 `parse_optional_number`（缺失/非数字 → `N/A`，**不按 0**）。

| 组 | 代表映射（mcProfiler 原始名 → JSON 字段） |
|---|---|
| 指令 / cycle | `Total Instructions`→`total_instructions`；`Compute Instructions`→`compute_instructions`；`Memory Instructions`→`memory_instructions`；`Total Cycles`→`total_cycles` |
| SOL / duty / IPC | `AP active cycles`→`ap_active_cycles`；`AP MTE/STE/MMA Duty ratio`→`ap_*_duty_pct`；`VLS Duty ratio`→`vls_duty_pct`；`L2C Duty ratio`→`l2c_duty_pct`；`instruction per cycle`→`real_ipc`；`instruction throughput` / `instruction throughput efficiency`→`instruction_throughput` / `instruction_throughput_efficiency_pct`；`instructions per AP`；`average cycles per instruction`；`average latency of all stages per instruction`；`Compute Instructions busy Duty`→`compute_inst_busy_duty_pct`；`AP busy Duty`→`ap_busy_duty_pct`（仅上下文） |
| Memory | `VL1 Hit Rate`/`L2C Hit Rate`/`Constant SL1 Hit Rate`；`Dnoc Read Average Latency`；`Dnoc Read Req`/`Dnoc Write Req`；`Global Memory Read/Write bytes`；`Global Read/Write Instructions`；`VL1 Read/Write Instructions`；`L2C Read/Write Instructions`；`Constant Read / SL1 / L2 Instructions`；`Memory Access per Second` |
| WSM / Atomic | `load instructions`/`store instructions`→`shared_memory_load/store_instructions`；`shared memory access efficiency`→`shared_memory_efficiency_pct`；`average conflict cycles per instruction`→`avg_conflict_cycles_per_inst`；`average cycles per load/store instruction`→`avg_cycles_per_load/store`；`average latency per load/store/atomic instruction`；`average cycles per atomic instruction`；`all_scalars` 中名称含 `atomic` 的字段由报告汇总 |
| Wave / DPC | `WORKGROUPS`→`workgroups`；`Dispatched waves`（回退 `WAVES`）→`dispatched_waves`；`Achieved waves`；`Average Wave life cycles` |
| Charts / 派生 | `Instructions Comparison`→`hardware_instruction_counts` + `hw_<name>_pct`；`DPC Computing cycles comparison`→min/avg/max/spread，`dpc_compute_imbalance_pct=spread_pct=(max-min)/avg×100`（例：cycles {0:100,1:150,2:200} → avg=150，spread=(200-100)/150×100=66.67%）；`Dnoc Read Latency Histogram`→百分比桶；`VL1 partition stall cycles layout`→summary；`Compute Instructions Cycles Rate`→按 key 前缀 `MTE_`/`MMA_` 汇总 `mte_cycles_pct`/`mma_cycles_pct`（不匹配前缀只计 total/share）；`ISU stall cycles layout`→`total/top/top_cycles/top_pct/shares_pct`；`Memory Data Flow Chart`→原图 + 报告别名分组（global/shared/constant/private/generic/generic_vl1c/const_sl1c/vl1c_l2c/l2c_global） |

## 相关卡

- 指标字典入口：[c500-profiler-metrics](c500-profiler-metrics.md)
- CycleTrace 指标模型：[C500 CycleTrace 指标模型](c500-cycletrace-metric-model.md)
- Roofline 派生：[C500 经验 Roofline 派生](c500-roofline-peaks-and-placement.md)
- 指标解释与分诊：[profiling-bottleneck-triage](../../../kernel/shared/runbooks/profiling-bottleneck-triage.md)
- 常见问题（mcProfiler 代理/端口）：[trace-report 常见问题](../../../kernel/shared/runbooks/trace-report-common-issues.md)
