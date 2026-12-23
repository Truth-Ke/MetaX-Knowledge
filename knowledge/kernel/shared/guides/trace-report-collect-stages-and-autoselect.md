---
type: Guide
title: trace-report collect-run 阶段状态机、失败清理与 MACA_VISIBLE_DEVICES=-1 自动选卡
description: trace-report collect-run 阶段顺序与状态机（validate/sync-scripts/create-run-dir/collect/source-latency/refresh-report/check-report/split-usecases/usecase-source-latency/workflow-summary、needs_llm_followup/finalize-run/sync-artifacts）、失败清理、三工具底层命令、MACA_VISIBLE_DEVICES=-1 自动选卡（MACA_MEM_BUSY_PCT 3.0、mx-smi --show-process/--show-memory、AUTO_SELECT_DEVICE_TIMEOUT_SECONDS 120）与 COLLECT_TIMEOUT_SECONDS 共享预算。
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
- key: env-run-stages
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report_env.py#L1052-L1211
- key: env-run-split
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report_env.py#L585-L734
- key: collection-flow
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L25-L45
- key: collection-logs-cleanup
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L264-L312
- key: skill-contract
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/SKILL.md#L1-L54
- key: collect-tools
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L640-L669
- key: collect-stage-tools
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L1282-L1438
- key: collect-mcprofiler-stage
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L1430-L1544
- key: env-run-gpu-select
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report_env.py#L140-L232
- key: preflight-validation
  role: constraint
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/00-preflight.md#L111-L157
- key: env-validate-bool
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/env_validate.py#L35-L66
aliases:
- MACA_VISIBLE_DEVICES 自动选卡
- trace-report 阶段状态机
- collect-run 阶段
- AUTO_SELECT_DEVICE_TIMEOUT_SECONDS
- MACA_MEM_BUSY_PCT
- trace-report 失败清理
platforms:
- c500
claims:
- id: collect-run-stages-state
  kind: code
  section: collect-run 阶段状态机与失败清理
  scope:
    platforms:
    - c500
  evidence:
  - env-run-stages
  - env-run-split
  - collection-flow
  - collection-logs-cleanup
  - skill-contract
  locator: metax_atomic_skills/skills/trace-report/references/trace_report_env.py#L1052-L1211
  note: 'collect_run 顺序：validate（--config/--set 互斥或建 active config；derive_run_env；_select_collect_device；target preflight）→ sync-scripts → create-run-dir → collect（collect_trace_profile.sh）→ 若 ENABLE_SOURCE_LATENCY=true 则 source-latency（严格输出 md/csv/json）→ refresh-report（以 TRACE_REPORT_REQUIRE_SOURCE_LATENCY_SUMMARY=1 重跑 analyze）→ check-report（require_llm_followup=false）→ split-usecases（仅 metrics_all.collection_scope.mcprofiler_scope=per-kernel-multiple-occurrences 且 kernel name 非空自动触发，命令带 --cycle-kernel-name）→ 若启用 source-latency 则 usecase-source-latency（逐个 generated_reports 生成 source-latency 并刷新报告）→ workflow-summary。任意阶段非零立即返回。收尾状态：collect-run 结束打印 workflow_state: needs_llm_followup、final_diagnosis_target（main report 或 usecases generated_reports）与 required_next_command；finalize-run 追加 LLM 第 9 章并做最终 check-report 后打印 needs_artifact_sync；sync-artifacts 成功才打印 complete；三者缺一不可当最终交付。失败时 stage_error 输出 workflow_stage: collect、workflow_state: failed、failed_stage、error_code、cause_code（具体 [TR-*] 或
    unknown），并给出 ^## <code>$ -A 12 的局部排查提示。'
- id: tool-commands-autoselect
  kind: code
  section: 三工具底层命令与自动选卡
  scope:
    platforms:
    - c500
  evidence:
  - collect-tools
  - collect-stage-tools
  - collect-mcprofiler-stage
  - env-run-gpu-select
  - preflight-validation
  - env-validate-bool
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L1282-L1438
  note: 自动选卡（MACA_VISIBLE_DEVICES=-1）：读取环境变量 MACA_MEM_BUSY_PCT（默认 3.0，非数字报错）；依次运行 mx-smi、mx-smi --show-process、mx-smi --show-memory；从 mx-smi 解析 Attached GPUs 总数；把 process 输出中匹配 ^\|\s*(\d+)\s+\d+\s+ 的设备与 memory 输出中 vram usage 超过阈值的 GPU# 视为 busy；从剩余卡中随机选一张，写回 config["MACA_VISIBLE_DEVICES"]；全忙时每轮休眠 min(5, 剩余预算) 秒后重试（上限 5s，临近超时缩短），直到 AUTO_SELECT_DEVICE_TIMEOUT_SECONDS（默认 120）超时报 automatic GPU selection timed out；文档明示只基于实时 mx-smi 探测，无跨进程 GPU 锁。三工具命令：mcTracer 以 env MACA_VISIBLE_DEVICES=<device> $MC_TRACER_BIN <exec_argv...> 运行，输出由本次 marker 之后 tracer_out_*/tracer_out-*.json 最新文件复制为 <run-dir>/tracer_out.json；cycle-trace-ng 以 env ENABLE_DPG=1 ENABLE_DPG_DUMP=1 ISU_FASTMODEL=0 MACA_VISIBLE_DEVICES=<device> $CYCLE_TRACE_BIN <exec_argv...> --format json --target-peu <1..15> --dpg-page-num <N> --target-ap <0..15> --dpc-id <0..7列表> [--sample-mode A/B/C/D] [--kernel-probe 当 enable_source_latency=true]；mcProfiler 以清代理环境 + MACA_VISIBLE_DEVICES=<device> $MC_PROFILER_BIN perf_exec --cmdline "<export MACA_PATH=/opt/maca/;
    export LD_LIBRARY_PATH=/opt/maca/lib/:${LD_LIBRARY_PATH}; <OP_EXEC_CMD>>" [--timeout-warning-only 当 REQUIRE_MCPROFILER!=true] [--kernelnames <name> --per-kernel 当 kernel name 非空] --casename <basename> --output <run-dir>/mcprofiler_raw_<tag> --port <PROFILER_PORT>。
gaps: []
---
## 直接结论

- `collect-run` 按 `validate → sync-scripts → create-run-dir → collect → [source-latency] → refresh-report → check-report → [split-usecases] → [usecase-source-latency] → workflow-summary` 执行；任一阶段非零立即返回并输出 `failed_stage`/`error_code`/`cause_code`。
- `collect-run` 成功只到 `workflow_state: needs_llm_followup`；还要 `finalize-run` 追加 LLM 第 9 章并通过最终 check-report，再 `sync-artifacts` 才 `complete`。
- 自动选卡（`MACA_VISIBLE_DEVICES=-1`）只基于实时 `mx-smi` 探测，无跨进程 GPU 锁；默认 `MACA_MEM_BUSY_PCT=3.0`、`AUTO_SELECT_DEVICE_TIMEOUT_SECONDS=120`。
- 三工具共享 `COLLECT_TIMEOUT_SECONDS` 预算；超时清理只删当前失败阶段与 workdir 临时产物，保留已完成阶段 run_dir 产物。
- 适用范围与依据：C500（MACA）trace-report 阶段状态机与自动选卡；依据固定源仓 trace_report_env.py 与 collect 脚本；自动选卡只查实时 mx-smi、无跨进程锁，未在 C500 实机验证。

## collect-run 阶段状态机与失败清理

- 阶段顺序（`trace_report_env.collect_run`）：`validate` → `sync-scripts` → `create-run-dir` → `collect`（跑底层脚本）→ 若 `ENABLE_SOURCE_LATENCY=true`：`source-latency`（要求 `analysis/source_latency_<tag>.md/.csv/.json` 非空）→ `refresh-report`（以 `TRACE_REPORT_REQUIRE_SOURCE_LATENCY_SUMMARY=1` 运行 `analyze`）→ `check-report`（不要求 LLM 第 9 章）→ `split-usecases`（仅当 `metrics_all.collection_scope.mcprofiler_scope == per-kernel-multiple-occurrences` 且 kernel name 非空，自动带 `--cycle-kernel-name`）→ 若 source-latency 开启：`usecase-source-latency`（遍历 `generated_reports` 生成 per-usecase source-latency 并刷新 usecase 报告）→ `workflow-summary`。任一阶段失败立即返回非零，错误摘要含 `failed_stage`、`error_code`、`cause_code`、日志路径与 `rg -n "^## <code>$" -A 12 reference/09-error-troubleshooting.md` 提示。
- 状态机：`collect-run` 结束输出 `workflow_state: needs_llm_followup`、`final_diagnosis_target`（主报告或 `usecases generated_reports`）与 `required_next_command`；`finalize-run` 追加 `## 9. LLM Follow-up Diagnosis` 并做最终 `check-report` 后输出 `needs_artifact_sync`；`sync-artifacts` 成功才输出 `workflow_state: complete`。只有 `collect-run` 成功不算完整 workflow。
- 多 usecase：父报告是 run-level scope/audit；`generated_reports` 非空时 `finalize-run` 需要 `--diagnosis-file`（父 scope 诊断）与 `--diagnosis-dir`（每个 `usecase_XXX.md`），最终 `check-report` 同时校验父报告与全部 generated 报告；缺父诊断文件会直接报错。

## 三工具底层命令与自动选卡

自动选卡（`_select_collect_device` / `_free_gpu_ids`，仅 `MACA_VISIBLE_DEVICES=-1`）：

1. 读取 `MACA_MEM_BUSY_PCT`（默认 `3.0`，非数字报 `MACA_MEM_BUSY_PCT must be a number`，映射 TR-TGT-009）。
2. 依次执行 `mx-smi`（inventory）、`mx-smi --show-process`、`mx-smi --show-memory`；任一非零退出报 automatic GPU selection failed during `<stage>`。
3. 从 `mx-smi` 输出解析 `Attached GPUs : <N>`；解析失败报 could not parse Attached GPUs。
4. busy 集合 = process 输出中匹配 `^\|\s*(\d+)\s+\d+\s+` 的设备号 ∪ memory 输出中 `GPU#<id>` 下 `vram usage : <x>%` 大于阈值的设备。
5. 在剩余设备中随机选一张，写回 `config["MACA_VISIBLE_DEVICES"]` 并打印 `auto-selected free GPU`；全忙则每 `min(5s, remaining)` 重试直到 `AUTO_SELECT_DEVICE_TIMEOUT_SECONDS`（默认 120）超时报 `automatic GPU selection timed out after <N> seconds; all GPUs are busy`。文档明确：只基于实时 mx-smi 探测，**不提供跨进程 GPU 锁**。

底层三工具命令原文要点（`collect_trace_profile.sh`）：

```text
# 1) mcTracer
env MACA_VISIBLE_DEVICES=<device> <MC_TRACER_BIN> <exec_argv...>
# 2) cycle-trace-ng
env ENABLE_DPG=1 ENABLE_DPG_DUMP=1 ISU_FASTMODEL=0 MACA_VISIBLE_DEVICES=<device> \
  <CYCLE_TRACE_BIN> <exec_argv...> --format json \
  --target-peu <1..15> --dpg-page-num <N> --target-ap <0..15> --dpc-id <0..7,...> \
  [--sample-mode A|B|C|D] [--kernel-probe]
# 3) mcProfiler
env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u FTP_PROXY \
    -u http_proxy -u https_proxy -u all_proxy -u ftp_proxy \
    NO_PROXY='*' no_proxy='*' MACA_VISIBLE_DEVICES=<device> \
  <MC_PROFILER_BIN> perf_exec \
  --cmdline "export MACA_PATH=/opt/maca/; export LD_LIBRARY_PATH=/opt/maca/lib/:${LD_LIBRARY_PATH}; <OP_EXEC_CMD>" \
  [--timeout-warning-only] [--kernelnames <kernel_name> --per-kernel] \
  --casename <run-basename> --output <run-dir>/mcprofiler_raw_<tag> --port <PROFILER_PORT>
```

- 当 `ENABLE_SOURCE_LATENCY=true`：`cycle_exec_argv` 改为解析 `MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD`（空则 `MACA_LINEINFO_BINARY`），并追加 `--kernel-probe`；mcTracer/mcProfiler 仍用 `OP_EXEC_CMD`。
- `COLLECT_TIMEOUT_SECONDS` 是三工具共享预算：mcTracer 或 cycle-trace-ng 超时必失败（TR-COL-013）；mcProfiler 超时在 `REQUIRE_MCPROFILER=true` 时失败，否则终止其进程组、清本次半成品、继续生成带 `N/A` profiler 边界的报告。
- 采集失败清理：当前失败阶段 run_dir 半成品删除，workdir 临时产物清理，已完成阶段 run_dir 保留；超时信息明确 `current failed stage outputs and workdir temporary outputs were deleted; previously completed run_dir stage outputs were kept`。

## 相关卡

- 工具选择入口：[profiling-toolchain](profiling-toolchain.md)
- collect-run 配置与产物：[trace-report collect-run 配置与产物](trace-report-collect-run-config.md)
- 原生工具选项与限制：[profiling-native-tools](profiling-native-tools.md)
- 阶段码/报告质量门：[trace-report 阶段码与报告质量门](../runbooks/trace-report-workflow-report-errors.md)
- 配置/SSH/目标环境错误：[trace-report 配置 / SSH / 目标环境错误](../runbooks/trace-report-config-ssh-target-errors.md)
- 采集链路 TR-COL：[trace-report 采集链路错误](../runbooks/trace-report-collect-kernel-errors.md)
