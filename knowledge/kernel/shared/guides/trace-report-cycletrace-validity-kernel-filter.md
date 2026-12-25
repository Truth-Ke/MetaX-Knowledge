---
type: Guide
title: CycleTrace 有效性与 kernel filter：args.name、CYCLE_TRACE_KERNEL_NAME、sample mode 与 tools.json
description: trace-report CycleTrace 硬件事件有效性（MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU cat、traceEvents 非空）、CYCLE_TRACE_KERNEL_NAME 必须为 mcTracer args.name（前 8 个候选、TR-COL-016）、CYCLE_TRACE_KERNEL_REPEAT、CYCLE_TRACE_SAMPLE_MODE A/B/C/D 语义、CYCLE_TRACE_TOOLS_JSON 改写与 EXIT trap/SIGKILL 风险、CYCLE_TRACE_TARGET_PEU/AP/DPC_ID 边界与 small-workgroup recovery。
tags:
- task.lookup
- task.optimization
- task.integration
- topic.tooling
- topic.performance
- topic.runtime
status: stable
created_at: '2026-12-22'
updated_at: '2026-12-22'
sources:
- key: artifacts-core
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/artifacts.py#L13-L81
- key: artifacts-collect
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/artifacts.py#L100-L227
- key: options-cycle
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/12-cycle-trace-options.md#L10-L98
- key: preflight-config
  role: constraint
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/00-preflight.md#L9-L80
- key: collect-kernel-check
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L705-L787
- key: collect-tools-json
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L267-L374
- key: common-03-filter
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/03-common-issues.md#L14-L38
- key: collection-cycle-scope
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L166-L205
- key: errors-col14-17
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L932-L993
aliases:
- CycleTrace kernel filter
- CYCLE_TRACE_TOOLS_JSON
- CYCLE_TRACE_SAMPLE_MODE
- CycleTrace 有效性
- trace-report kernel narrowing
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: cycletrace-validity-kernel-filter
  kind: code
  section: CycleTrace 有效性、kernel narrowing 与 tools.json
  scope:
    platforms:
    - c500
  evidence:
  - artifacts-core
  - artifacts-collect
  - options-cycle
  - preflight-config
  - collect-kernel-check
  - collect-tools-json
  - common-03-filter
  - collection-cycle-scope
  - errors-col14-17
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/artifacts.py#L59-L81
  note: CycleTrace 有效硬条件：JSON 可读、traceEvents 非空、至少包含 cat ∈ {MTE,STE,MMA,BSM,GLOBAL,ARRIVE,LDU} 的硬件事件；空/metadata-only/无硬件事件必须重采；manifest invalid_required 非空时不得把旧报告当有效诊断。CYCLE_TRACE_KERNEL_NAME 必须等于 mcTracer kernel event 的 args.name（mangled/internal），不能用同一 event 顶层 display name；采集前 verify_cycle_kernel_name_against_mctracer 从 tracer_out.json 提取 ph=X 且 args 含 grid/block/mem 的唯一 (mangled_name, display_name)，不匹配报 TR-COL-016，候选最多展示前 8 个（更长时提示查 traceEvents[].args.name 复制完整值）；设置 kernel name 时 sample mode 自动 C、repeat 未设自动 -1；repeat<0 表示不限 repetition。sample mode 语义：A=all kernels（空值等价），B=blit kernels only，C=读取 CYCLE_TRACE_TOOLS_JSON 的 cycleTrace.kernels，D=DIDT kernel only；缩小范围优先 C，不要盲用 B/D。CYCLE_TRACE_TOOLS_JSON 默认 /opt/maca/etc/tools.json，脚本备份后只临时替换 cycleTrace.kernels 数组并退出恢复（正常/失败/INT/TERM），SIGKILL 或宿主机崩溃需人工恢复。参数约束：target-peu 1..15（0 禁用会破坏硬件事件）；dpg-page-num 正整数；target-ap 0..15（若中途 AP 无目标 workgroup 导致无硬件事件，属采集边界，需用户决定是否改 workload，不能自动改）；dpc-id 0..7 逗号无空格，全部归档仅首个自动分析。采集阶段错误码概览：TR-COL-014 kernel-probe
    Python plugin 加载失败（ENABLE_SOURCE_LATENCY=true 时即使 cycle-trace-ng 返回 0 也硬失败，修 CYCLE_TRACE_BIN 对应 share/cycle-trace 软链）；TR-COL-015 plugin 内部 mxobjdump --list-elf 路径不可用（127；改 MACA_OBJDUMP_BIN 不能修 plugin，修 plugin 期望的 mxgpu_llvm bin 目录）；TR-COL-016 与 args.name 不匹配；TR-COL-017 mcTracer JSON 可读性/结构校验失败（invalid mcTracer JSON / no traceEvents / no kernel launch entries），不得用该结果继续诊断或拼旧 tracer_out.json。
gaps: []
---
## 直接结论

- CycleTrace 有效硬条件：JSON 可读、`traceEvents` 非空、至少一个 `cat` ∈ `{MTE,STE,MMA,BSM,GLOBAL,ARRIVE,LDU}` 硬件事件；空/metadata-only/无硬件事件必须重采，不能以文件大小判断。
- `CYCLE_TRACE_KERNEL_NAME` 必须是 mcTracer kernel event 的 `args.name`（mangled/internal），不是顶层 display name；不匹配报 TR-COL-016，候选最多列前 8 个。
- 缩小范围优先 `CYCLE_TRACE_SAMPLE_MODE=C` + `CYCLE_TRACE_TOOLS_JSON`；不要盲用 B/D。`CYCLE_TRACE_TOOLS_JSON` 会被临时改写并在 EXIT/INT/TERM/HUP 恢复，**SIGKILL/宿主机崩溃需人工恢复**。
- 参数边界：`CYCLE_TRACE_TARGET_PEU` 1..15（0 会破坏硬件事件）；`CYCLE_TRACE_DPG_PAGE_NUM` 正整数；`CYCLE_TRACE_TARGET_AP` 0..15（无 workgroup 落在目标 AP 属采集边界，不能自动改 workload）；`CYCLE_TRACE_DPC_ID` 0..7 逗号无空格，全部归档但只自动分析首个 primary。
- 适用范围与依据：C500（MACA）CycleTrace 有效性与 kernel filter；依据固定源仓 artifacts/collect/options 文档与实现；有效性条件与参数范围是代码规则，无 C500 实测产物。

## CycleTrace 有效性、kernel narrowing 与 tools.json

- 有效性硬条件（`artifacts.validate_cycle_trace`）：JSON 可读、`traceEvents` 为**非空 list**、至少存在 `cat` ∈ `MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU` 的事件；`cat` 是硬件分类主键。空文件、metadata-only、无硬件事件均为 invalid；带 kernel filter 时错误信息会提示核对 `CYCLE_TRACE_KERNEL_NAME` 与 `CYCLE_TRACE_KERNEL_REPEAT`。
- `CYCLE_TRACE_KERNEL_NAME`：必须是 mcTracer kernel event 的 **`args.name`（mangled/internal name）**，不是同一 event 顶层 `name` 的 demangled/display name。设置后：
  - `sample mode` 自动为 `C`（若未设置）；`repeat` 自动为 `-1`（若未设置；`repeat >= 0` 表示指定 repetition；`repeat < 0` 不限）。
  - 采集前 `verify_cycle_kernel_name_against_mctracer` 在 `tracer_out.json`（或 `artifacts/tracer_out.json`）中收集 `ph=X` 且 `args` 同时含 `grid/block/mem` 的唯一 `(mangled_name, display_name)` 候选；`requested == args.name` 才通过；否则报 TR-COL-016：先提示是否只匹配了 display/top-level name，再列出最多前 8 个候选（超过 8 个提示去 `traceEvents[].args.name` 复制完整值）；若根本没有候选 kernel launch 也报同一码。
  - 设置 kernel name 后 CycleTrace、mcTracer 分析字段与 mcProfiler per-kernel 采集都进入目标 kernel scope（记录 target kernel、repeat、sample mode 与 scope note）。
- `CYCLE_TRACE_TOOLS_JSON`（默认 `/opt/maca/etc/tools.json`）：脚本检查存在且可写（TR-TGT-003），`configure_cycle_trace_tools_json` 用 `mktemp` 备份后由 Python 只替换 `cycleTrace.kernels` 为单个目标 entry（保留 cycleTrace 其他字段），`verify_cycle_trace_tools_json_kernel_filter` 复核；退出时 `restore_cycle_trace_tools_json` 从备份恢复。脚本 trap 覆盖 EXIT/INT/TERM/HUP；**若进程被 SIGKILL 或宿主机崩溃，备份不会自动恢复，必须人工检查并恢复 tools.json**。未设 kernel name 时不改 tools.json。
- sample mode 语义（`12-cycle-trace-options`）：空值=工具默认 A；A=all kernels；B=blit kernels only；C=custom kernel list（读 tools.json `cycleTrace.kernels`，47 行附近明确只临时替换数组、其他字段不重写）；D=DIDT kernel only。标准诊断优先空值/A；缩小目标 kernel 用 C；不要盲目用 B/D，可能采不到目标 kernel。
- 参数范围与边界：`CYCLE_TRACE_TARGET_PEU` 1..15（`1=0001b` PEU0，`15=1111b` 4 条 PEU；工具 `0` 表示 disable target PEU 但会破坏标准报告硬件事件，标准 workflow 不允许）；`CYCLE_TRACE_DPG_PAGE_NUM` 正整数（单位 2M，默认 32=64M）；`CYCLE_TRACE_TARGET_AP` 0..15；当 C500 AP 数大于 kernel workgroup 数时，目标 AP 可能没有分配到 workgroup，导致 JSON 存在但无硬件事件——这是采集边界，不是参数错误，改 shape 会改变被 profile workload，需调用方决定。`CYCLE_TRACE_DPC_ID` 0..7 无空格逗号列表；所有请求 DPC 都归档，但 `metrics_all/digest/REPORT` 只解析第一个 primary。
- kernel name 不匹配的典型现象：`cycle-trace-ng` 仍可能输出 JSON，但只有 wave start/end、metadata 或空 category，硬件指令数为 0；文件仍可能很大（大量 wave token），不要以文件大小判断有效。
- 采集阶段错误码概览：TR-COL-014（kernel-probe Python plugin 加载失败；`ENABLE_SOURCE_LATENCY=true` 时即使工具返回 0 也硬失败）、TR-COL-015（plugin 内部 `mxobjdump --list-elf` 返回 127；改 `MACA_OBJDUMP_BIN` 只影响后处理，需修 plugin 期望的 mxgpu_llvm bin 目录）、TR-COL-016（kernel name 与 `args.name` 不匹配）、TR-COL-017（mcTracer JSON 无效/无 traceEvents/无有效 kernel launch 条目；不得用该结果继续诊断）。详见 [trace-report 采集链路错误](../runbooks/trace-report-collect-kernel-errors.md)。
- small-workgroup recovery（TR-COL-006 文档约定）：C500 mcoplib 按整卡 104 AP；若有效 mcTracer `args.grid/block/name` 推出 `workgroup_count = grid.x*grid.y*grid.z < 104` 且目标 kernel 唯一，可优先以 `next_power_of_two(ceil(104/workgroup_count))` 重建 trace-only 命令，无事件时总 `--iters` 按 2 倍增长，任一候选得有效硬件事件 JSON 即停止；不扫描 AP、不改 workload shape/case/设备/validation 命令；所有候选共享由 `COLLECT_TIMEOUT_SECONDS` 导出的 absolute deadline，不每次重置；整个 campaign 只计一次恢复尝试；报告需标明多 launch 聚合采样 scope，不能当成单次 launch latency。详见 [trace-report 采集链路错误](../runbooks/trace-report-collect-kernel-errors.md)。

## 相关卡

- 工具选择入口：[profiling-toolchain](profiling-toolchain.md)
- collect-run 配置与产物：[trace-report collect-run 配置与产物](trace-report-collect-run-config.md)
- 采集链路 TR-COL 与 plugin 错误：[trace-report 采集链路错误](../runbooks/trace-report-collect-kernel-errors.md)
- 单 kernel 过滤、per-kernel occurrence 与 usecase 拆分：[trace-report-kernel-filter-and-usecase-split](../../../metax/maca/guides/trace-report-kernel-filter-and-usecase-split.md)
- 指标字典入口：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
