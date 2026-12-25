---
type: Guide
title: C500 mcTracer 字段与 effective_occupancy_pct：kernel event、shared_memeory_occupancy typo 与 C1 冲突
description: C500 trace-report mcTracer 字段与派生：kernel event ph=X 且 args 含 grid/block/mem、args.name 精确匹配与 target_kernel_occurrence_count、grid/block/mem 字段、mtreg_occupancy_pct、shared_memory_occupancy_pct 与 shared_memeory_occupancy typo 回退、effective_occupancy_pct 代码取非零最小与文档 C1 冲突、kernel_event_duration 与 top_api_calls_by_duration。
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
- key: parsers-tracer
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/parsers.py#L110-L175
- key: metric-names-core
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/05-c500-metric-names.md#L18-L115
- key: utils-numeric
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/utils.py#L10-L42
- key: top-parsers-tracer
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: trace-report/scripts/trace_report/parsers.py#L101-L160
aliases:
- mcTracer 字段
- effective_occupancy_pct
- shared_memeory_occupancy
- kernel_event_duration
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: mctracer-fields-derivations
  kind: code
  section: mcTracer 字段与派生口径
  scope:
    platforms:
    - c500
  evidence:
  - parsers-tracer
  - metric-names-core
  - utils-numeric
  - top-parsers-tracer
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/parsers.py#L110-L175
  note: kernel event 识别：traceEvents 中 ph=="X" 且 args 为 dict 且同时含 grid/block/mem 的事件；设置 target_kernel_name 时按 args.name 精确过滤，找不到目标 launch 抛错（对应 TR-ANA-005），否则取首个 kernel event；target_kernel_occurrence_count=匹配 launch 数（>1 时 collection_scope.target_invocation_scope=multiple_target_kernel_launches，CycleTrace 计数/span 仅为聚合采样证据）。字段：kernel_name=event 顶层 name（display），mangled_name=args.name；grid/block 各取 x/y/z 默认 0；registers_per_thread=mem.registers_per_thread；static_shared_bytes=mem.static_shared；dynamic_shared_bytes=mem.dynamic_shared；private_per_thread/private_total=mem.*；mtreg_occupancy_pct=args["mtreg_occupancy(%)"]；shared_memory_occupancy_pct 先读 args["shared_memory_occupancy(%)"]，缺失时回退已知 typo key args["shared_memeory_occupancy(%)"]。effective_occupancy_pct 代码 = min(x for x in (mtreg, smem) if x > 0)，仅当 mtreg 或 smem 非零，否则 0.0；**与 05 文档“当前仅取 mtreg/shared-memory 两者较低值”冲突（C1）**：当其中一个为 0 时，文档口径会给 0，代码给另一个非零值；RENDER 文本也仍写 Lower of both。streg limiter 不可得。kernel_event_duration=event dur（host/API trace
    时长，不作 device headline）；top_api_calls_by_duration=pid==1 的 X 事件按 dur 降序前 10。
gaps: []
---
## 直接结论

- mcTracer kernel event 识别：`traceEvents` 中 `ph=="X"`、`args` 为 dict 且同时含 `grid/block/mem`；指定目标 kernel 时按 `args.name` 精确匹配，找不到抛 `mcTracer JSON has no kernel launch entry matching CYCLE_TRACE_KERNEL_NAME=...`（对应 TR-ANA-005）。
- `effective_occupancy_pct` 代码取 `mtreg`/`shared` 中非零最小值；文档与报告文案写“两者较低值”（C1 冲突），`mtreg=0, smem=40` 时代码得 40，文档口径会得 0；`streg` 不在 JSON 中。
- `shared_memory_occupancy_pct` 先读 `args["shared_memory_occupancy(%)"]`，缺失回退已知 typo key `args["shared_memeory_occupancy(%)"]`；`kernel_event_duration` 是 host/API trace 时长，不作 device headline。
- 适用范围与依据：C500（MACA）mcTracer 字段与派生口径；依据固定源仓 parsers.py 与 05 文档；C1 为已知文档-代码冲突，无 C500 实测产物。

## mcTracer 字段与派生口径

- kernel event 识别：`traceEvents` 中 `ph=="X"` 且 `args` 为 dict 且同时含 `grid`、`block`、`mem`。指定目标 kernel 时按 `args.name` 精确匹配（找不到抛 `mcTracer JSON has no kernel launch entry matching CYCLE_TRACE_KERNEL_NAME=...`）；否则取首个匹配事件。`target_kernel_occurrence_count` 记录匹配 launch 数；>1 时 `collection_scope.target_invocation_scope=multiple_target_kernel_launches`，CycleTrace 计数/span 仅作聚合采样证据。
- 字段映射：`kernel_name`=顶层 `name`（display）；`mangled_name`=`args.name`；`grid`/`block`=[x,y,z]（缺省 0）；`registers_per_thread`、`static_shared_bytes`、`dynamic_shared_bytes`、`private_per_thread`、`private_total` 来自 `args.mem`；`mtreg_occupancy_pct`=`args["mtreg_occupancy(%)"]`；`shared_memory_occupancy_pct` 先取 `args["shared_memory_occupancy(%)"]`，缺失回退 typo key `args["shared_memeory_occupancy(%)"]`（mcTracer JSON 已知拼写错误，digest 已处理）。
- **`effective_occupancy_pct`（C1 冲突）**：
  - 代码 `parsers.py:169`：`min(x for x in (mtreg_occ, smem_occ) if x > 0) if mtreg_occ or smem_occ else 0.0`，即忽略 0 后取非零最小值。
  - 文档 `05:46` 与报告文案仍写“取 mtreg/shared-memory 两者较低值 / Lower of both”。
  - 反例：`mtreg=0, smem=40` → 代码得 `40`，按“两者较低值”会得 `0`；`mtreg=30, smem=40` → 都得到 `30`。`streg` 不在 JSON 中，`effective_occupancy` 永不含 streg limiter。
- `kernel_event_duration`=kernel event 的 `dur`（host/API trace 时长，不作为 device headline）；`top_api_calls_by_duration`=pid==1 的 X 事件按 dur 降序前 10（API 开销排查上下文）。

## 相关卡

- 指标字典入口：[c500-profiler-metrics](c500-profiler-metrics.md)
- CycleTrace 指标模型：[C500 CycleTrace 指标模型](c500-cycletrace-metric-model.md)
- 自动 diagnose 与 bound 阈值：[C500 bound 阈值与自动 diagnose](c500-bound-thresholds-and-diagnose.md)
- mcTracer typo 与 private_per_thread 常见问题：[trace-report 常见问题](../../../kernel/shared/runbooks/trace-report-common-issues.md)
- 分诊入口：[profiling-bottleneck-triage](../../../kernel/shared/runbooks/profiling-bottleneck-triage.md)
