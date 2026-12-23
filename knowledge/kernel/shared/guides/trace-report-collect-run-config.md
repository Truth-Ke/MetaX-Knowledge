---
type: Guide
title: trace-report collect-run 配置与产物：31 键 active config、执行模式、密码 SSH 与 run 目录
description: trace-report 标准入口与配置契约：trace_report_env.py collect-run --run-dir、--config 与 --set 互斥（TR-PF-022）、31 个 KNOWN_KEYS、默认值与模板冲突、local/docker/ssh/ssh+docker 四模式、受保护配置、TRACE_REPORT_SSH_PASSWORD 密码 SSH、run 目录 <kernel>_v<N>_<tag>、artifacts/analysis/REPORT 产物、collection_manifest 与四阶段复用/清理语义。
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
- key: skill-contract
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/SKILL.md#L1-L54
- key: preflight-config
  role: constraint
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/00-preflight.md#L9-L80
- key: env-config-keys
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/env_config.py#L9-L41
- key: env-template
  role: constraint
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report_env.yaml#L17-L50
- key: collection-params
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L119-L164
- key: env-validate-filter
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/env_validate.py#L116-L166
- key: common-03-filter
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/03-common-issues.md#L14-L38
- key: preflight-modes
  role: constraint
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/00-preflight.md#L158-L174
- key: env-config-mode
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/env_config.py#L156-L199
- key: target-ssh
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/target.py#L36-L55
- key: target-modes
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/target.py#L129-L143
- key: env-validate-ssh
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/env_validate.py#L168-L184
- key: dir-layout
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/01-directory-layout.md#L9-L75
- key: dir-manifest
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/01-directory-layout.md#L77-L130
- key: collection-artifacts
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L207-L248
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
- key: collection-logs-cleanup
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L264-L312
- key: constants-raw
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/constants.py#L33-L44
aliases:
- trace-report collect-run
- trace_report_env.py collect-run
- trace-report active config
- trace-report 31 键
- trace-report 执行模式
- trace-report run 目录
- collection_manifest
platforms:
- c500
claims:
- id: collect-run-entry-config
  kind: config
  section: trace-report 标准入口与配置契约
  scope:
    platforms:
    - c500
  evidence:
  - skill-contract
  - preflight-config
  - env-config-keys
  - env-template
  - collection-params
  - env-validate-filter
  - common-03-filter
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/env_config.py#L9-L41
  note: 标准入口为 trace_report_env.py collect-run --run-dir profile-artifacts/<kernel>_v<N>_<tag>；首次用 --set KEY=VALUE 初始化 active config 到 <LOCAL_WORKDIR>/.trace-report/config/trace_report_env.yaml，已有配置必须显式 --config "$ACTIVE_CONFIG"；--config 与 --set 互斥（TR-PF-022）。源仓新版（atomic 副本）KNOWN_KEYS 共 31 键：含 AUTO_SELECT_DEVICE_TIMEOUT_SECONDS、SKIP_MCPROFILER、MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD；顶层旧副本仅 28 键，缺这三项。关键默认：COLLECT_TIMEOUT_SECONDS=600（只限三工具，不限 pipeline）、MACA_VISIBLE_DEVICES=-1 自动选空闲卡（超时 120s）、CYCLE_TRACE_TARGET_PEU=1（1..15，1=PEU0）、DPG_PAGE_NUM=32（单位 2M，即 64M）、TARGET_AP=0（0..15）、DPC_ID=0（0..7 逗号无空格，只分析首个 primary）、PROFILER_PORT=50123、ENABLE_SOURCE_LATENCY=false、SKIP_MCPROFILER=false、REQUIRE_MCPROFILER=false；布尔接受 true/false、yes/no、1/0（及 y/n/on/off）。注意默认冲突：新版 00-preflight 写 MACA_VISIBLE_DEVICES=-1、SKIP_MCPROFILER=false，而仓库模板 YAML 写 "0" 与 "true"，以 active config 实际值为准；旧副本模板默认工具路径 /opt/maca-20250727/bin/cycle-trace-ng 与 /opt/mcProfiler-linux/mcProfiler，新版 00-preflight 为 /opt/maca-20260505/bin/cycle-trace-ng
    与 /opt/maca/restricted/Tools/mcProfiler/...，必须用目标实际安装路径；模板中的样例容器名、用户、主机、挂载路径不可照抄。
- id: exec-modes-protected-config
  kind: config
  section: 执行模式、密码 SSH 与受保护配置
  scope:
    platforms:
    - c500
  evidence:
  - preflight-config
  - preflight-modes
  - env-config-mode
  - target-ssh
  - target-modes
  - env-validate-ssh
  locator: metax_atomic_skills/skills/trace-report/references/00-preflight.md#L38-L50
  note: 受保护配置（非用户明确要求不得修改）：CONTAINER_NAME、SERVER_USER、SERVER_HOST、LOCAL_WORKDIR、REMOTE_WORKDIR、OP_EXEC_CMD；错误时只报告待确认项，不擅自改成推测值。执行模式由配置决定：CONTAINER_NAME 与 SSH 均空=local（cd REMOTE_WORKDIR 后执行）；仅 CONTAINER_NAME 非空=docker exec -i -w；仅 SSH 非空=ssh + cd；两者都有=ssh+docker。OP_EXEC_CMD 必须是目标 workdir 可直接执行的 argv 文本（shlex 解析，不支持 env 前缀、管道、重定向、通配符、内联环境赋值）。SSH 默认系统认证；设置 TRACE_REPORT_SSH_PASSWORD 时 SSH/rsync 自动改用 sshpass -e 并映射到子进程 SSHPASS，密码不得写入模板/active config；只设 SSHPASS 不生效（TR-SSH-001），设了密码变量但缺 sshpass 报 TR-SSH-002。
- id: run-dir-artifacts-reuse
  kind: code
  section: run 目录、产物与阶段复用
  scope:
    platforms:
    - c500
  evidence:
  - dir-layout
  - dir-manifest
  - collection-artifacts
  - artifacts-core
  - artifacts-collect
  - collection-logs-cleanup
  - constants-raw
  locator: metax_atomic_skills/skills/trace-report/references/01-directory-layout.md#L9-L75
  note: 'run 目录必须是 profile-artifacts/<kernel>_v<N>_<tag>（正则 (.+)_v([0-9]+)_(.+)），collect-run 派生 PROFILE_RUN_DIR/TAG/KERNEL/VERSION，失败解析报 TR-RUN-002，不手写 tag。标准树：artifacts/（c-trace_output_dpc_<primary>.json、多 DPC 其他 json、tracer_out.json、mcprofiler_report_dumped.json、mcprofiler_report.txt.json/.txt/.csv、可选 mcprofiler_per_kernel/、collection_manifest.json、可选 lineinfo/）、analysis/（metrics_key_<tag>.json、metrics_all_<tag>.json、digest_<tag>.md、可选 source_latency_*）、REPORT_<tag>.md、可选 usecases/、baselines/。collection_manifest 记录 missing_required（tracer_out 与请求的全部 DPC CycleTrace）、cycle_trace_primary/cycle_trace_files、require_mcprofiler、mcprofiler_available、missing_optional、invalid_optional、invalid_required（CycleTrace 不可读/无 traceEvents/无硬件事件）、mcprofiler_scope、mcprofiler_per_kernel、requested/selected device 与 auto_selected_device；任一 missing_required/invalid_required 非空即 collect_artifacts 抛错。四阶段复用：mcTracer、CycleTrace、mcProfiler、trace pipeline；重试同一 run 复用已存在且有效的阶段产物，从第一个缺失/无效阶段继续；失败只删当前失败阶段本次产物，保留已完成阶段标准化产物；成功或失败退出前清理
    workdir 顶层 tracer_out_*、.2*.db、c-trace*.json（及 source-latency 的 <exec-base>.[0-9]*.out），注意这是无条件按名清理而非仅本次 marker 范围，属于脚本实际清理语义。日志固定写 <run-dir>/logs/{collect-run,mctracer,cycle-trace-ng,mcprofiler,trace-profile-pipeline,source-latency,refresh-report,check-report,split-usecases}.log，复用时写 status: reused，跳过写 status: skipped。'
gaps: []
---
## 直接结论

- 标准入口是 `trace_report_env.py collect-run --run-dir profile-artifacts/<kernel>_v<N>_<tag>/...`；首次用 `--set KEY=VALUE` 初始化 active config，已有配置必须显式 `--config "$ACTIVE_CONFIG"`，`--config` 与 `--set` 互斥（TR-PF-022）。
- 新版 `KNOWN_KEYS` 共 31 键；默认值与模板/文档存在冲突（如 `MACA_VISIBLE_DEVICES`、`SKIP_MCPROFILER`、工具路径），以 active config 与目标安装为准，模板样例值不可照抄。
- `LOCAL_WORKDIR` 是控制侧归档目录，`REMOTE_WORKDIR` 是目标执行目录；受保护配置（`CONTAINER_NAME`、`SERVER_USER`、`SERVER_HOST`、`LOCAL_WORKDIR`、`REMOTE_WORKDIR`、`OP_EXEC_CMD`）未经用户明确要求不得修改。
- run 目录名必须匹配 `<kernel>_v<N>_<tag>`；成功产物有硬条件，`collection_manifest` 的 `missing_required`/`invalid_required` 非空即停止；清理按名清理 workdir 顶层产物，共享 workdir 注意误删。
- 适用范围与依据：C500（MACA）trace-report collect-run 配置与产物；依据固定源仓 00/01/02 文档与 env_config/artifacts 实现；模板默认冲突与样例路径不可直接照抄，无实测产物。

## trace-report 标准入口与配置契约

标准入口只有 `trace_report_env.py collect-run --run-dir profile-artifacts/<kernel>_v<N>_<tag>/...`：

```bash
# 首次：用 --set 初始化 active config 并采集（示例仅形状，值为目标环境事实）
python3 references/trace_report_env.py collect-run \
  --run-dir profile-artifacts/<kernel>_v<N>_<tag> \
  --set LOCAL_WORKDIR=<local-archive> \
  --set REMOTE_WORKDIR=<target-workdir> \
  --set 'OP_EXEC_CMD=<argv text>' \
  --set MACA_VISIBLE_DEVICES=-1

# 已有 active config：显式传 --config，且不得再带 --set（TR-PF-022）
ACTIVE_CONFIG="<local-archive>/.trace-report/config/trace_report_env.yaml"
python3 references/trace_report_env.py --config "$ACTIVE_CONFIG" \
  collect-run --run-dir profile-artifacts/<kernel>_v<N>_<tag>
```

- `--config` 与 `collect-run --set` 互斥；`init-config` 生成 active config 后拒绝覆盖已有文件（需 `--force`）；仓库 `trace_report_env.yaml` 只是模板，不是运行配置。`OP_EXEC_CMD` 含空格时必须把完整 `KEY=VALUE` 作为一个 `--set` 参数传入。
- 新版 `env_config.KNOWN_KEYS` 为 **31 键**：`LOCAL_WORKDIR/REMOTE_WORKDIR/CONTAINER_NAME/SERVER_USER/SERVER_HOST/MACA_VISIBLE_DEVICES/AUTO_SELECT_DEVICE_TIMEOUT_SECONDS/OP_EXEC_CMD/HEURISTIC_BOUND_MODE/COLLECT_TIMEOUT_SECONDS/SKIP_MCPROFILER/REQUIRE_MCPROFILER/CYCLE_TRACE_TARGET_PEU/CYCLE_TRACE_DPG_PAGE_NUM/CYCLE_TRACE_TARGET_AP/CYCLE_TRACE_DPC_ID/CYCLE_TRACE_SAMPLE_MODE/CYCLE_TRACE_KERNEL_NAME/CYCLE_TRACE_KERNEL_REPEAT/CYCLE_TRACE_TOOLS_JSON/PROFILER_PORT/MACA_SOURCE_FILE/MACA_LINEINFO_BINARY/MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD/MACA_OBJDUMP_BIN/MACA_OBJDUMP_ARGS/MACA_LLVM_OBJDUMP_BIN/ENABLE_SOURCE_LATENCY/MC_TRACER_BIN/CYCLE_TRACE_BIN/MC_PROFILER_BIN`。
- 常用默认值：`MACA_VISIBLE_DEVICES=-1`（自动选空闲卡，等待 `AUTO_SELECT_DEVICE_TIMEOUT_SECONDS=120`）、`HEURISTIC_BOUND_MODE=coarse`（`coarse` 输出 compute/memory/latency/occupancy/mixed/unclear；`detailed` 输出复合标签；只影响 heuristic bound，不影响 Roofline bound）、`COLLECT_TIMEOUT_SECONDS=600`、`SKIP_MCPROFILER=false`、`REQUIRE_MCPROFILER=false`、`CYCLE_TRACE_TARGET_PEU=1`（1..15）、`CYCLE_TRACE_DPG_PAGE_NUM=32`（单位 2M → 64M）、`CYCLE_TRACE_TARGET_AP=0`（0..15）、`CYCLE_TRACE_DPC_ID=0`（0..7 逗号列表无空格）、`CYCLE_TRACE_SAMPLE_MODE` 空（工具默认 A）、`CYCLE_TRACE_TOOLS_JSON=/opt/maca/etc/tools.json`、`PROFILER_PORT=50123`、`ENABLE_SOURCE_LATENCY=false`。
- 校验要点（`env_validate`）：SSH 两参数同空或同非空；布尔项接受 `true/false/yes/no/1/0/y/n/on/off`；`OP_EXEC_CMD` 可 shlex 拆成 argv；PEU 1..15、DPG 页数正整数、AP 0..15、DPC 0..7 列表；sample mode ∈ {A,B,C,D}，设置 kernel name 时 sample mode 为空或 C，设置 repeat 必须同时设 kernel name；`MC_TRACER_BIN`、`CYCLE_TRACE_BIN` 必填且目标可执行，`REQUIRE_MCPROFILER=true` 还要求 `MC_PROFILER_BIN`；kernel name 非空要求 tools.json 在目标可写；`ENABLE_SOURCE_LATENCY=true` 要求 `MACA_SOURCE_FILE` 和 `MACA_LINEINFO_BINARY` 存在且可执行，objdump/llvm-objdump 可执行；`MACA_OBJDUMP_BIN` 只控制后处理，不控制 CycleTrace plugin 内部 `mxobjdump --list-elf`（TR-COL-015）。
- **默认值冲突（单列）**：新版 `00-preflight` 写明 `MACA_VISIBLE_DEVICES=-1` 与 `SKIP_MCPROFILER=false`，但新版 `trace_report_env.yaml` 模板写 `"0"` 与 `"true"`；新版 preflight 默认工具路径为 `/opt/maca-20260505/bin/cycle-trace-ng` 与 `/opt/maca/restricted/Tools/mcProfiler/mcProfiler-ubuntu18.04/mcProfiler`，旧顶层模板写 `/opt/maca-20250727/bin/cycle-trace-ng` 与 `/opt/mcProfiler-linux/mcProfiler`。以 active config 与目标实际安装为准，不把任一副本默认当通用事实。

## 执行模式、密码 SSH 与受保护配置

- 受保护配置：`CONTAINER_NAME`、`SERVER_USER`、`SERVER_HOST`、`LOCAL_WORKDIR`、`REMOTE_WORKDIR`、`OP_EXEC_CMD`。除非用户明确指定/要求，不得修改；排查时只报告失败项，不擅自填推测值。
- 四种模式（由配置推导）：`local`（`cd "$REMOTE_WORKDIR" && <cmd>`）、`docker`（`docker exec -i -w "$REMOTE_WORKDIR" "$CONTAINER_NAME" <cmd>`）、`ssh`（`ssh user@host 'cd ... && <cmd>'`）、`ssh+docker`（ssh 包一层 docker exec）。独立手工命令必须用 `trace_report_env.py --config ... run -- ...` 包装，以保持一致入口（目标 docker 模式会把所有 KNOWN_KEYS 作为 `-e` 传给容器）。
- `LOCAL_WORKDIR` 是控制侧归档目录（保存 active config 并接收 `sync-artifacts` 回传的 `profile-artifacts/`）；`REMOTE_WORKDIR` 是目标执行目录（创建 `.trace-report/scripts/` 与 `profile-artifacts/` 并执行目标命令）；两者职责不能混淆。
- 密码 SSH：设置本地环境变量 `TRACE_REPORT_SSH_PASSWORD` 时，`ssh_command_prefix/rsync_command_prefix` 改用 `sshpass -e ssh/rsync`，子进程环境注入 `SSHPASS`；密码不得写入模板/active config/报告。只设置 `SSHPASS` 会报 TR-SSH-001；设置了 `TRACE_REPORT_SSH_PASSWORD` 但本机无 `sshpass` 报 TR-SSH-002；SSH 连接失败报 TR-SSH-003。
- `OP_EXEC_CMD` 只能是目标 workdir 下可直接执行的 argv 文本；不要用 `env` 前缀、管道、重定向、命令替换、通配符或内联环境变量赋值。需要环境变量时用 active config、wrapper、容器环境或目标包装注入。

## run 目录、产物与阶段复用

- 命名：`profile-artifacts/<kernel>_v<N>_<tag>/`，例如 `gemm_v0_baseline`、`gemm_v1_tile64`；`derive_run_env` 用正则 `(?P<kernel>.+)_v(?P<version>[0-9]+)_(?P<tag>.+)` 派生 `PROFILE_RUN_DIR`、`PROFILE_TAG`、`PROFILE_KERNEL`、`PROFILE_VERSION`；不匹配报 TR-RUN-002，不手写 tag。
- 标准目录树：
  - `artifacts/`：`c-trace_output_dpc_<primary>.json`（多 DPC 时其他 `c-trace_output_dpc_<other>.json` 仅归档）、`tracer_out.json`、`mcprofiler_report_dumped.json`、`mcprofiler_report.txt.json`（及可选 `.txt`/`.csv`/PNG）、可选 `mcprofiler_per_kernel/`、`collection_manifest.json`、可选 `lineinfo/`。
  - `analysis/`：`metrics_key_<tag>.json`（稳定核心指标 + collection_scope + coverage 摘要）、`metrics_all_<tag>.json`（全量 + metric_coverage）、`digest_<tag>.md`、可选 `source_latency_<tag>.{md,csv,json}`。
  - `REPORT_<tag>.md`；`usecases/`（可选：`manifest_<tag>.json`、`index_<tag>.md`、`usecase_000/{artifacts,analysis,REPORT_<tag>_usecase_000.md}`）；`baselines/`（可选）。
- 成功产物硬条件：`tracer_out.json`、primary CycleTrace JSON、`analysis/digest_<tag>.md`、`analysis/metrics_all_<tag>.json`、`analysis/metrics_key_<tag>.json`、`REPORT_<tag>.md` 都存在且有效；CycleTrace 须非空 `traceEvents` 且至少一个 MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU 事件。`REQUIRE_MCPROFILER=true` 时命令级或单 occurrence 的两个 mcProfiler JSON 也必须完整可解析。
- `collection_manifest.json`：`missing_required`（tracer_out 与 `CYCLE_TRACE_DPC_ID` 请求的所有 DPC JSON）、`cycle_trace_primary`/`cycle_trace_files`、`require_mcprofiler`、`mcprofiler_available`、`missing_optional`、`invalid_optional`、`invalid_required`、`mcprofiler_scope`、`mcprofiler_per_kernel`、`requested_maca_visible_devices`/`selected_maca_visible_devices`/`auto_selected_device`。`invalid_required` 非空时 `collect_artifacts` 直接抛 `required artifacts are incomplete`（TR-ART-002）；`check-report` 也会拒绝。
- 阶段复用与清理（脚本代码语义）：四阶段 mcTracer / CycleTrace / mcProfiler / trace pipeline；同 run 重试会跳过已有有效阶段，从第一个缺失或无效阶段继续；每次新 `collect-run` 重新获得一份 `COLLECT_TIMEOUT_SECONDS` 预算。失败时只终止本次失败工具进程组、删当前失败阶段本次半成品与 workdir 临时产物，保留已完成阶段 run_dir 产物。**注意**：`cleanup_workdir_temporary_outputs` 在每次成功或失败退出前按名清理 `$workdir` 顶层 `tracer_out_*`、`.2*.db`、`c-trace*.json` 以及 source-latency 的 `<cycle-exec-basename>.[0-9]*.out`，不按 marker 区分是否本次生成——与“只清本次产物”的直觉不同，跑在共享 workdir 时需先确认无他人产物或使用独立 workdir。`collect_trace_profile.sh` 另有按 marker 的 `cleanup_marker_workdir_outputs`/`cleanup_*_failure` 用于阶段失败。
- 日志固定落 `<run-dir>/logs/`：`collect-run.log`、`mctracer.log`、`cycle-trace-ng.log`、`mcprofiler.log`、`trace-profile-pipeline.log`、`source-latency.log`、`refresh-report.log`、`check-report.log`、`split-usecases.log`、`source-latency-usecase_XXX.log`、`refresh-report-usecase_XXX.log`、`append-diagnosis*.log`、`check-report-usecase_XXX.log`；复用写 `status: reused`，跳过写 `status: skipped`，不保留上次原始输出。

## 相关卡

- 工具选择入口：[profiling-toolchain](profiling-toolchain.md)
- 原生工具选项与限制：[profiling-native-tools](profiling-native-tools.md)
- 阶段状态机与自动选卡：[trace-report collect-run 阶段状态机与自动选卡](trace-report-collect-stages-and-autoselect.md)
- CycleTrace 有效性与 kernel filter：[trace-report CycleTrace 有效性与 kernel filter](trace-report-cycletrace-validity-kernel-filter.md)
- 配置/SSH/目标环境错误：[trace-report 配置 / SSH / 目标环境错误](../runbooks/trace-report-config-ssh-target-errors.md)
- 源行归因与报告门禁：[trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)
