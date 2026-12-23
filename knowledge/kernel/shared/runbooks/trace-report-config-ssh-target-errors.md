---
type: Runbook
title: trace-report 配置 / SSH / 目标环境错误：TR-PF、TR-SSH、TR-TGT 与 flat YAML 清理语义
description: trace-report 配置、密码 SSH 与目标环境排错：TR-PF-001..023（flat YAML、未知 key、--config/--set 互斥、MACA_LINEINFO/OBJDUMP、PROFILER_PORT）、TR-SSH-001/002/003（TRACE_REPORT_SSH_PASSWORD、sshpass）、TR-TGT-001..009（REMOTE_WORKDIR、工具可执行、自动选卡失败）、SKIP_MCPROFILER 无 TR 码、受保护配置与清理语义。
tags:
- task.debugging
- task.integration
- task.validation
- topic.tooling
- topic.runtime
- topic.debugging
status: stable
created_at: '2026-12-22'
updated_at: '2026-12-22'
sources:
- key: errors-pf-tail
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L345-L400
- key: errors-tgt-lat
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L500-L537
- key: errors-index
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L1-L119
- key: env-validate
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/env_validate.py#L35-L304
- key: env-config-parse
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/env_config.py#L130-L199
- key: target-ssh
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/target.py#L36-L55
- key: env-gpu-select
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report_env.py#L140-L232
- key: collect-cleanup
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L240-L265
- key: collect-fail-cleanup
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L1149-L1192
- key: collect-final
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L1601-L1680
- key: errors-col
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L806-L993
aliases:
- trace-report TR-PF
- TR-PF-023
- TR-SSH-001
- TR-TGT-009
- trace-report flat YAML
- TRACE_REPORT_SSH_PASSWORD
- trace-report 清理语义
- TR-PF-022
- SKIP_MCPROFILER
platforms:
- c500
symptoms:
- 'collect-run 报 TR-PF-*、TR-SSH-* 或 TR-TGT-*，或配置解析报 nested YAML / unknown config key / expected KEY: value'
- 出现 TRACE_REPORT_SSH_PASSWORD、SSHPASS、sshpass 相关错误，或 ssh/rsync 连接失败
- MACA_VISIBLE_DEVICES=-1 自动选卡失败、mx-smi 解析/超时错误，或 tools.json/清理行为与预期不符
steps:
- 从错误文本或日志 tail 取 [TR-PF]/[TR-SSH]/[TR-TGT] 编号，按本卡错误码表定位触发条件；同时出现 TR-WF-001 时先看具体 PF/SSH/TGT 码。
- 只修改本地 active config 或本地环境变量；受保护配置 CONTAINER_NAME/SERVER_USER/SERVER_HOST/LOCAL_WORKDIR/REMOTE_WORKDIR/OP_EXEC_CMD 只报告待确认项。
- 密码 SSH 只在本地设 TRACE_REPORT_SSH_PASSWORD 并确认 sshpass 可用，不把密码写入配置/命令行/报告。
- 涉及清理或 tools.json 时先确认 workdir 是否共享、退出是否被 SIGKILL；必要时人工恢复 tools.json 备份。
exit_criteria:
- 已定位具体 PF/SSH/TGT 码或确认无 TR 映射的原始错误（如 SKIP_MCPROFILER 布尔错误），并修复配置/目标环境后重跑 Preflight 通过。
- 未擅自修改受保护配置；涉及目标安装目录/权限的操作已由管理员确认；清理与 tools.json 状态已核对。
rollback: 将本次非保护配置改动撤回上一可用 active config（优先用 --config 指向原文件）；若 tools.json 被改写且未自动恢复，从 configure 阶段备份手工恢复；不要保留被清理或未验证的部分 run 产物作为交付。
claims:
- id: tr-pf-ssh-tgt
  kind: doc
  section: TR-PF / TR-SSH / TR-TGT：配置、SSH 与目标环境
  scope:
    platforms:
    - c500
  evidence:
  - errors-pf-tail
  - errors-tgt-lat
  - errors-index
  - env-validate
  - env-config-parse
  - target-ssh
  - env-gpu-select
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L345-L400
  note: 新版 PF 尾部：TR-PF-019 source-latency 严格模式缺 MACA_SOURCE_FILE 或 MACA_LINEINFO_BINARY；TR-PF-020 MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD 非法 argv 或未产出 executable（仅 ENABLE_SOURCE_LATENCY=true 校验；空则回退 MACA_LINEINFO_BINARY）；TR-PF-021 MACA_OBJDUMP_ARGS 非法、MACA_OBJDUMP_BIN 或派生的 llvm-objdump 不可执行（只影响后处理，不能修 TR-COL-015）；TR-PF-022 --config 与 collect-run --set 互斥；TR-PF-023 YAML 未知 key。其余 PF 见索引：PF-001 active config 未显式传；PF-002 active config 不存在；PF-003 --set 格式/key 非法；PF-004 已存在未 --force；PF-005 无法写 active config/LOCAL_WORKDIR；PF-006 非 flat YAML（nested/缺冒号/非法 key）；PF-007 SSH 两参数只填一半；PF-008 基础配置为空或 HEURISTIC_BOUND_MODE 非 coarse/detailed；PF-009 OP_EXEC_CMD 非法 argv；PF-010 PEU 1..15；PF-011 DPG 页数正整数；PF-012 AP 0..15；PF-013 DPC 0..7 无空格列表；PF-014 工具路径为空；PF-015 超时参数（COLLECT/AUTO_SELECT）正整数；PF-016 布尔非法；PF-017 PROFILER_PORT 1..65535；PF-018 sample mode/kernel name/repeat/tools.json 组合非法。**缺口**：env_validate 会报 "SKIP_MCPROFILER must be a boolean value:"，但 errors.py 的 TR-PF-016 正则只匹配 REQUIRE_MCPROFILER|ENABLE_SOURCE_LATENCY，SKIP_MCPROFILER
    布尔错误没有 TR 码映射。SSH：TR-SSH-001 只设 SSHPASS 未设 TRACE_REPORT_SSH_PASSWORD（SSHPASS 被忽略）；TR-SSH-002 设了 TRACE_REPORT_SSH_PASSWORD 但本机无 sshpass；TR-SSH-003 SSH 连接失败（提示密码认证设 TRACE_REPORT_SSH_PASSWORD）。实现：ssh_password_enabled 读取 TRACE_REPORT_SSH_PASSWORD，ssh/rsync 前缀变 sshpass -e ssh/rsync，子进程 env 注入 SSHPASS；密码不得写配置。目标环境：TR-TGT-007 MACA_SOURCE_FILE/MACA_LINEINFO_BINARY 不存在于 REMOTE_WORKDIR（仅 source-latency 启用时）；TR-TGT-008 lineinfo exec cmd 在 REMOTE_WORKDIR 运行失败；TR-TGT-009 自动选卡（MACA_VISIBLE_DEVICES=-1）失败：MACA_MEM_BUSY_PCT 默认 3.0（非数字报错）、依次执行 mx-smi / mx-smi --show-process / mx-smi --show-memory、从 mx-smi 输出解析 Attached GPUs 总数、process 与 memory（vram usage 超过阈值）双源判忙、全忙每 5s 轮询至 AUTO_SELECT_DEVICE_TIMEOUT_SECONDS（默认 120）超时 all GPUs busy；处理：确认三个 mx-smi 命令可执行、增大超时、降低阈值或显式设 MACA_VISIBLE_DEVICES=<id>；只基于实时 mx-smi 探测，无跨进程 GPU 锁。另外 TR-TGT-001 REMOTE_WORKDIR 不存在、TGT-002 容器不存在/不可 inspect、TGT-003 工具不可执行或 tools.json 不可用、TGT-004 OP_EXEC_CMD 运行失败、TGT-005 无 mx-smi、TGT-006 MACA_VISIBLE_DEVICES 不在 mx-smi 输出。
- id: env-config-ssh-rules
  kind: config
  section: 配置解析、SSH 密码与清理语义
  scope:
    platforms:
    - c500
  evidence:
  - env-config-parse
  - env-validate
  - target-ssh
  - collect-cleanup
  - collect-fail-cleanup
  - collect-final
  - errors-col
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/env_config.py#L130-L154
  note: '配置为 flat env contract：每行顶层 KEY: value，空行/注释忽略；行首空白直接报 nested YAML is not supported；无冒号报 expected KEY: value；key 须匹配 [A-Za-z_][A-Za-z0-9_]*；key 必须在 KNOWN_KEYS（新版 31 键）否则 unknown config key（新版 TR-PF-023；文档另有 PF-006）。值解析支持单/双引号、转义、inline 注释（引号内 # 不截断）、null/~ 视为空。布尔：parse_bool 接受 1/true/yes/y/on 与 0/false/no/n/off（其余 None 报错）；HEURISTIC_BOUND_MODE 仅 coarse/detailed；COLLECT_TIMEOUT_SECONDS 与 AUTO_SELECT_DEVICE_TIMEOUT_SECONDS 正整数；SKIP_MCPROFILER 布尔错误会报错但无 TR 正则映射（见上）。SSH：设置 TRACE_REPORT_SSH_PASSWORD 时 ssh/rsync 用 sshpass -e 并传 SSHPASS；设了密码变量缺 sshpass 报 TR-SSH-002；只设 SSHPASS 在 ssh/ssh+docker 报 TR-SSH-001；模式由 CONTAINER_NAME/SERVER_USER/SERVER_HOST 推导；受保护配置只报告不改。清理语义（脚本代码）：collect_trace_profile.sh 顶层 trap EXIT/INT/TERM/HUP 恢复 tools.json 并终止当前工具进程组；`cleanup_workdir_temporary_outputs` 在每次成功或失败退出前无 marker 地按名删除 `$workdir` 顶层 `tracer_out_*`、`.2*.db`、`c-trace*.json` 及 source-latency 的 `<cycle-exec-basename>.[0-9]*.out`（可能比“仅本次产物”文档表述更广，共享 workdir 有误删风险）；`cleanup_marker_workdir_outputs`/`cleanup_mctracer_failure`/`cleanup_cycle_failure`/`cleanup_mcprofiler_failure`/`cleanup_pipeline_failure`
    按 marker 或本次 run_dir 删除当前失败阶段产物，保留已完成阶段产物。'
gaps: []
---
## 直接结论

- `TR-PF-*` 是配置/预检错误、`TR-SSH-*` 是密码 SSH 错误、`TR-TGT-*` 是目标环境或自动选卡错误；先按错误码修 flat YAML/argv/布尔数值/路径，**不改受保护配置**。
- 三个常见陷阱：`SKIP_MCPROFILER` 布尔错误没有 TR 正则映射；`TR-PF-021`/`MACA_OBJDUMP_BIN` 只影响后处理，不能修 `TR-COL-015` 的 plugin 查找；`TR-PF-019/020` 与 `TR-TGT-007/008` 只在 `ENABLE_SOURCE_LATENCY=true` 触发。
- `TRACE_REPORT_SSH_PASSWORD` 是唯一触发密码 SSH 的变量；裸 `SSHPASS` 不生效（TR-SSH-001），密码不得写入 YAML/命令行/报告/产物。
- 清理语义按脚本代码：`cleanup_workdir_temporary_outputs` 在成功或失败退出前按名清理 workdir 顶层产物（不按 marker 区分本次），共享 workdir 有误删风险；退出 trap 恢复 tools.json，SIGKILL/宿主机崩溃需人工恢复。
- 适用范围与依据：C500（MACA）trace-report 预检/配置/SSH/目标环境错误；依据固定源仓 09/00 文档与 env_config、env_validate、target、collect 脚本，文档-代码缺口已标注，不是实机验证报告。

## TR-PF / TR-SSH / TR-TGT：配置、SSH 与目标环境

### TR-PF（Preflight / 配置）

| ID | 触发 | 处理要点 |
|---|---|---|
| PF-001 | 未显式传 `--config "$ACTIVE_CONFIG"` | 先 `init-config` 或 `collect-run --set` 生成 active config，再显式传 `--config` |
| PF-002 | active config 不存在 | 确认 `LOCAL_WORKDIR` 与 `ACTIVE_CONFIG` 同机；不要用模板替代 |
| PF-003 | `--set` 非 KEY=VALUE / 空 KEY / 未知 key | 只传 `KNOWN_KEYS` 顶层项 |
| PF-004 / PF-005 | active config 已存在未 `--force` / 无法写 LOCAL_WORKDIR 或 active config | 复用并编辑本地 active config；给 LOCAL_WORKDIR 授权，不改模板 |
| PF-006 / PF-023 | YAML 非 flat（nested/缺冒号/非法 key）；未知 key | 仅顶层 `KEY: value` 标量；删除嵌套/未知项 |
| PF-007 | SERVER_USER/HOST 只填一半 | 两者同空或同非空；不猜测远端账号 |
| PF-008 | 基础配置为空或 HEURISTIC_BOUND_MODE 非法 | 补配置；bound mode 仅 coarse/detailed |
| PF-009 | OP_EXEC_CMD 非合法 argv | 修 quoting；不支持管道/重定向/内联 env |
| PF-010..013 | PEU 非 1..15 / DPG 页数非正 / AP 非 0..15 / DPC 非 0..7 无空格列表 | 按范围修正；pipeline 只分析第一个 DPC |
| PF-014 | 工具路径为空 | 填目标环境内路径 |
| PF-015 | 超时参数非法 | COLLECT_TIMEOUT_SECONDS / AUTO_SELECT_DEVICE_TIMEOUT_SECONDS 为正整数秒 |
| PF-016 | 布尔非法 | `true/false/yes/no/1/0`；注意 `SKIP_MCPROFILER` 的布尔错误无 TR 正则映射（见下） |
| PF-017 | PROFILER_PORT 非 1..65535 | 默认 50123；端口冲突改未占用端口 |
| PF-018 | sample mode/kernel name/repeat/tools.json 组合非法 | 见 12-cycle-trace-options 与 kernel filter 专题卡 |
| PF-019 | `ENABLE_SOURCE_LATENCY=true` 缺 MACA_SOURCE_FILE 或 MACA_LINEINFO_BINARY | 填目标存在且带 `-lineinfo --kernel-probe 0` 的最终 binary；lineinfo 执行命令可选 |
| PF-020 | MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD 非法 argv 或未产出 executable | 仅 source-latency 启用时校验；按 shell quoting 写；可含运行参数；空则回退 MACA_LINEINFO_BINARY |
| PF-021 | MACA_OBJDUMP_ARGS 非法 / MACA_OBJDUMP_BIN / llvm-objdump 不可执行 | 只影响后处理，不能修 kernel-probe plugin 内部 mxobjdump（见 TR-COL-015） |
| PF-022 | `--config` 与 `collect-run --set` 同时使用 | 二选一 |
| PF-023 | YAML 未知配置 key | 修正拼写或删除 |

> 文档-代码缺口：`env_validate.py` 会输出 `SKIP_MCPROFILER must be a boolean value: ...`，但 `errors.py` 的 `TR-PF-016` 正则只匹配 `REQUIRE_MCPROFILER|ENABLE_SOURCE_LATENCY`，因此该错误没有 TR 码映射；按原始错误文本处理。

### TR-SSH（密码 SSH）

- **TR-SSH-001**：只设置了 `SSHPASS`，没有设置 `TRACE_REPORT_SSH_PASSWORD`。`trace_report_env.py` 不读取裸 `SSHPASS` 决定认证模式（`ssh_password_enabled()` 只看 `TRACE_REPORT_SSH_PASSWORD`），在 ssh/ssh+docker 的 `check_target` 校验中报错。修复：本地设置 `TRACE_REPORT_SSH_PASSWORD`，脚本自动把它映射给 SSH/rsync 子进程的 `SSHPASS`；不要把密码写进 YAML/命令行/报告/产物。
- **TR-SSH-002**：设置了 `TRACE_REPORT_SSH_PASSWORD` 但本机没有 `sshpass`。安装 sshpass 或清除密码变量恢复系统 SSH 认证。
- **TR-SSH-003**：SSH 连接失败（主机不可达、认证失败或密码错误）；提示密码认证时设置 `TRACE_REPORT_SSH_PASSWORD`。

### TR-TGT（目标环境）

| ID | 触发 | 处理 |
|---|---|---|
| TGT-001 | REMOTE_WORKDIR 不存在 | 在目标 `[REMOTE_WORKDIR]` 建目录（需用户确认） |
| TGT-002 | docker 容器名空/不存在/不可 inspect | 核对 CONTAINER_NAME 与 docker inspect |
| TGT-003 | 工具不可执行（mcTracer/cycle-trace-ng/mcProfiler）或 tools.json 不可用/不可写 | 核对工具路径、可执行权限与 tools.json 写权限 |
| TGT-004 | OP_EXEC_CMD 在 REMOTE_WORKDIR 下运行失败 | 直接复现并修正命令/wrapper（受保护配置需用户确认） |
| TGT-005 / TGT-006 | 无 mx-smi / MACA_VISIBLE_DEVICES 不在 mx-smi 输出 | 修目标环境或显式设备号 |
| TGT-007 | source-latency 的 MACA_SOURCE_FILE / MACA_LINEINFO_BINARY 不存在于 REMOTE_WORKDIR | 仅 ENABLE_SOURCE_LATENCY=true 触发；确认两文件在目标可见，binary 是单路径不含参数 |
| TGT-008 | MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD 在 REMOTE_WORKDIR 运行失败 | 直接运行最小复现；空则检查二进制可运行；该命令需等价 workload 且使用 lineinfo binary |
| TGT-009 | 自动选卡（`MACA_VISIBLE_DEVICES=-1`）失败：`MACA_MEM_BUSY_PCT` 默认 3.0 非数字、mx-smi / `--show-process` / `--show-memory` 失败、解析不到 `Attached GPUs`、超时 all GPUs busy | 确认三个 mx-smi 命令可执行；全忙时每 5s 轮询到 `AUTO_SELECT_DEVICE_TIMEOUT_SECONDS`（默认 120s）；增大超时、降低 `MACA_MEM_BUSY_PCT` 或显式设 `MACA_VISIBLE_DEVICES=<id>`；只基于实时 mx-smi 探测，无跨进程 GPU 锁 |

## 配置解析、SSH 密码与清理语义

- **Flat YAML 严格解析**（`env_config.parse_config_text`）：空行/以 `#` 开头忽略；行首空白直接报 `nested YAML is not supported`；缺 `:` 报 `expected KEY: value`；key 须 `[A-Za-z_][A-Za-z0-9_]*` 且在 `KNOWN_KEYS`（新版 31 键）——未知 key 报 `unknown config key`；值经 `parse_scalar` 去 inline 注释、处理引号/转义、`null`/`~` 为空。配置修改只发生在本地 active config，仓库模板只读。
- **布尔/数值**：`parse_bool` 接受 `1/true/yes/y/on`、`0/false/no/n/off`；`HEURISTIC_BOUND_MODE ∈ {coarse, detailed}`；`COLLECT_TIMEOUT_SECONDS`、`AUTO_SELECT_DEVICE_TIMEOUT_SECONDS` 正整数；`PROFILER_PORT` 1..65535；`CYCLE_TRACE_*` 范围见工具链配置卡；`SKIP_MCPROFILER` 布尔错误无 TR 映射（见 PF 节）。
- **SSH 密码**：`ssh_password_enabled()` 仅检查 `TRACE_REPORT_SSH_PASSWORD`；启用后 `ssh_command_prefix()` 返回 `["sshpass","-e","ssh"]`、`rsync_command_prefix()` 返回 `["sshpass","-e","rsync"]`、`ssh_process_env()` 把密码写入子进程 `SSHPASS`；裸 `SSHPASS` 被忽略（TR-SSH-001）；缺 sshpass 报 TR-SSH-002；密码不写配置/模板/命令行/报告。
- **清理语义（脚本代码）**：
  - `collect_trace_profile.sh` 顶层 `trap cleanup_on_exit EXIT` 与 INT/TERM/HUP trap 恢复 tools.json 并终止当前工具进程组（`terminate_current_tool_processes`）。
  - 成功或失败退出前都调用 `cleanup_workdir_temporary_outputs`：**无 marker** 地 `find "$workdir" -maxdepth 1` 删除 `tracer_out_*` 目录、`.2*.db`、`c-trace*.json`，以及 source-latency 的 `<cycle-exec-basename>.[0-9]*.out`。这比 02-collection 文档“本次流程不再需要的临时产物”描述更广——共享 workdir 可能误删非本次同名产物。
  - 阶段失败另有 `cleanup_marker_workdir_outputs`（只删 marker 之后）、`cleanup_mctracer_failure`（删本次 tracer_out 与 run_dir/tracer_out.json）、`cleanup_cycle_failure`（删 marker 后 `.2*.db`/`c-trace*.json`/lineinfo out 与 run_dir/c-trace_output_dpc_*.json）、`cleanup_mcprofiler_failure`（删 run_dir 标准 mcProfiler 文件/目录、profiler_out 与 marker 后 png）、`cleanup_pipeline_failure`（删本次 REPORT/digest/metrics_all/metrics_key）。已完成阶段产物保留供重试复用。

## 相关卡

- 排错入口与错误族路由：[trace-report 排错入口](trace-report-troubleshooting.md)
- 采集链路 TR-COL 与 kernel-probe plugin 错误：[trace-report 采集链路错误](trace-report-collect-kernel-errors.md)
- 阶段码/报告质量门：[trace-report 阶段码与报告质量门](trace-report-workflow-report-errors.md)
- 配置键与 collect-run 标准入口：[trace-report collect-run 配置与产物](../guides/trace-report-collect-run-config.md)
- 自动选卡与阶段状态机：[trace-report collect-run 阶段状态机与自动选卡](../guides/trace-report-collect-stages-and-autoselect.md)
- source-latency 严格路径：[trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)
