---
type: Runbook
title: trace-report 排错入口：TR-* 错误码按族分流、日志定位与双副本边界
description: 'C500（MACA）trace-report collect-run / finalize-run / append-diagnosis / check-report 失败的入口分诊：从 cause_code、last_error_code、last_stderr、failed_stage 与 log: 路径提取 [TR-*]，按 PF/SSH/TGT/COL/WF/ANA/ART/USC/CMP/LLM/REP 分流到专题卡；附 91 个 TR ID 规模、文档-代码漂移、03 常见问题入口与新/旧双副本差异和停止条件。'
tags:
- task.debugging
- task.integration
- task.validation
- topic.tooling
- topic.runtime
- topic.debugging
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: errors-index
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L1-L119
- key: errors-code
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/errors.py#L8-L109
- key: env-run-errors
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report_env.py#L119-L135
- key: skill-errors
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/SKILL.md#L27-L39
- key: top-errors-code
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: trace-report/scripts/trace_report/errors.py#L8-L83
- key: top-errors-doc
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: trace-report/reference/09-error-troubleshooting.md#L1-L84
- key: top-env-config
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: trace-report/scripts/trace_report/env_config.py#L9-L38
aliases:
- trace-report-troubleshooting
- trace-report TR 错误码
- trace-report 排错
platforms:
- c500
symptoms:
- 'collect-run / finalize-run / append-diagnosis / check-report 返回非零并出现 [TR-*]、cause_code、last_stderr、failed_stage 或 log: 路径'
- 不确定错误属于 TR-PF / TR-SSH / TR-TGT / TR-COL / TR-WF / TR-ANA / TR-ART / TR-USC / TR-CMP / TR-LLM / TR-REP 哪一族
- 需要确认新版与旧版 trace-report 副本的错误编号/行号差异，或遇到没有 TR 映射的原始错误文本
steps:
- 从命令摘要或日志 tail 提取 cause_code、last_error_code、last_stderr、failed_stage 与 [TR-*]；同时有 TR-WF-* 与具体原因码时先看阶段码再看原因码。
- 按族进入下方快速路由：配置/SSH/目标环境 → trace-report-config-ssh-target-errors；采集/TR-COL → trace-report-collect-kernel-errors；阶段码/报告门 → trace-report-workflow-report-errors；常见参数与指标口径 → trace-report-common-issues。
- 在专题卡按 rg -n "^## <TR-CODE>$" -A 12 references/09-error-troubleshooting.md 读固定副本详情，先核对 manifest sha256；受保护配置只报告/验证，不擅自修改。
- 修复后重跑同 run collect-run 复用已成功阶段；遇到文档-代码漂移或无 TR 映射错误时引用原始日志文本，不编造 ID。
exit_criteria:
- 已定位具体 [TR-*]/阶段码（或记录无 TR 映射的原始日志错误文本）、对应日志文件与修复项，且失败阶段已修复并重新通过 collect-run/finalize-run/check-report 的相应门禁。
- 若无法修复（缺工具/权限/目标环境不满足/保护配置冲突），已停止并报告失败阶段、缺失/无效产物、最近错误码与需用户确认项，不拿部分产物生成高置信报告。
- 未混用新旧 trace-report 副本的 ID/行号/路径；未手工修改受保护配置或跨 run 拼接产物。
rollback: 撤回本次未经用户确认的非保护参数改动（如 PROFILER_PORT、日志级别、CYCLE_TRACE_* 缩小范围参数）到上一可用值；若改过 tools.json 且异常退出，先恢复备份；已写出的无效报告/analysis 不作为交付，保留原 run 目录已成功阶段产物与日志供复核。
claims:
- id: error-triage-method
  kind: doc
  section: 排错入口与错误码全貌
  scope:
    platforms:
    - c500
  evidence:
  - errors-index
  - errors-code
  - env-run-errors
  - skill-errors
  - top-errors-code
  - top-errors-doc
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L1-L119
  note: '排错低 token 流程：从命令摘要的 cause_code、last_error_code、last_stderr 或 log: 路径提取 [TR-*]；必要时只看 <run-dir>/logs/*.log 的 tail；按 `^## TR-...$` 标题精确读详情块（如 rg -n "^## TR-COL-006$" -A 12）；若同时有 workflow 阶段码 TR-WF-* 与具体原因码，先定位阶段码再定位摘要 cause_code/日志末尾的 COL/ART/ANA/REP/LLM/USC/SYNC；-A 12 不够再扩；无明确错误码/多阶段矛盾才读相关章节或全文；涉及 OP_EXEC_CMD/REMOTE_WORKDIR/SERVER_*/CONTAINER_NAME 只报告验证，不擅自改受保护配置。源仓新版（metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md）有 91 个 `## TR-` 标题/ID：PF 23、COL 17、WF 10、TGT 9、REP 7、ANA 5、LLM 5、SSH 3、SYNC 3、RUN 3、ART 2、CMP 2、USC 2；errors.py 有 83 个正则模式 / 81 个唯一 ID（TR-LLM-001 重复 3 条）；91 个 ID 中有 10 个不由 errors.py 正则匹配（TR-COL-001/002/005/007/008/009/010/012/017、TR-ANA-002）——其中多数由 shell 直接输出已带 `[TR-...]` 前缀（error_id_for 对已带前缀字符串返回 None），TR-ANA-002 只在 metrics.py rationale 出现。脚本全部 TR 字面量并集=91。顶层旧副本（trace-report/reference/09-error-troubleshooting.md）表只有 65 个 ID，errors.py 57 个正则，脚本字面量并集 66（含文档表缺的 TR-WF-005）；旧副本还出现 PF 编号漂移（如旧 PF-020=source-latency 缺少输入，新版为 PF-019；旧 PF-009=LOCAL_WORKDIR
    不存在，新版 PF-005/008 体系不同）。必须固定副本路径（见 manifest），不能混用编号与行号。另外 trace_report_env.py 的 troubleshooting_lookup 打印路径为 reference/09-error-troubleshooting.md（单数 reference），与新版实际目录 references/09-error-troubleshooting.md 不一致，复制 rg 命令前需改路径。'
- id: copy-diff-and-boundary
  kind: doc
  section: 双副本差异与停止条件
  scope:
    platforms:
    - c500
  evidence:
  - errors-code
  - errors-index
  - top-errors-code
  - top-errors-doc
  - top-env-config
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/errors.py#L8-L109
  note: 新版参考（atomic 副本）91 个 TR ID、errors.py 83 模式/81 唯一 ID、文档与脚本并集 91；旧顶层副本 65 个文档 ID、57 patterns、脚本并集 66（含 TR-WF-005）；旧表 PF 编号与新版不同（旧 PF-020=source-latency 缺少输入 vs 新版 PF-019；旧 PF-009=LOCAL_WORKDIR 不存在；旧无 PF-022/023），且旧 09 表缺 TR-WF-005 但 errors.py 有。新旧都对 TR-ANA-001 的匹配文本与 errors.py 的 Errno 2 正则不一致；TR-ANA-002 中文描述文本不在脚本中（仅 metrics.py rationale 带 [TR-ANA-002]）。故障排查必须固定副本与 manifest sha256，不混用；示例容器名、路径、IP、用户是源文档样例，不复制进卡片；如遇未列 TR 码的原始错误（source-latency 底层 RuntimeError/ValueError、pydpg [pydpg-bulk] ERROR），以日志 tail 原始文本与 10/11 文档为准。
gaps: []
---
## 直接结论

- 排错先取命令摘要/日志里的 `[TR-*]`、`workflow_stage`、`failed_stage`、`cause_code`、`last_error_code`、`last_stderr` 与 `log:` 路径；按标题只读 `references/09-error-troubleshooting.md` 对应详情块，不要全文通读。
- `TR-WF-*` 是 `collect-run` 阶段码，具体原因码在消息末尾或日志 tail（`TR-PF/SSH/TGT/COL/ART/ANA/REP/LLM/USC/SYNC`）；同时出现时先阶段码再原因码。
- 本卡只做排错入口与双副本边界；PF/SSH/TGT、COL、WF/ANA/REP/LLM、03 常见问题已按问题拆到下方专题卡。旧入口保留错误码分流、规模事实与停止条件。
- 软链/patch 示例会修改目标安装目录，需管理员确认授权；受保护配置（`OP_EXEC_CMD`、`REMOTE_WORKDIR`、`SERVER_*`、`CONTAINER_NAME`）只报告验证不擅自修改；不拿旧 run、跨 scope 或未校验部分产物继续出报告。
- 适用范围与依据：C500（MACA）trace-report 排错入口；依据固定源仓错误文档、错误码正则与双副本 manifest；无 C500 实测产物。

## 排错入口与错误码全貌

低 token 使用顺序（固定新版 `metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md`）：

1. 从命令摘要的 `cause_code`、`last_error_code`、`last_stderr` 或 `log:` 路径提取具体 `[TR-*]`；必要时只看 `<run-dir>/logs/*.log` 的 tail。
2. 用标题精确搜索对应详情块：

```bash
rg -n "^## TR-COL-006$" -A 12 references/09-error-troubleshooting.md
```

3. 同时出现 `TR-WF-*` 与具体原因码时，先定位阶段码，再定位摘要 `cause_code` 或日志末尾的 `TR-COL-*`/`TR-ART-*`/`TR-ANA-*`/`TR-REP-*`/`TR-LLM-*`/`TR-USC-*`/`TR-SYNC-*`。
4. `-A 12` 不够再扩；只有无明确错误码、定位不到、多阶段矛盾或需清理/重跑建议时才读相关章节或全文。
5. 涉及 `OP_EXEC_CMD`、`REMOTE_WORKDIR`、`SERVER_*`、`CONTAINER_NAME` 时**只报告和验证**，不擅自修改受保护配置。

`collect_run._emit_stage_error` 会打印 `workflow_stage: collect`、`workflow_state: failed`、`failed_stage`、`error_code`、`cause_code` 和 `rg -n "^## <cause_code>$" -A 12 reference/09-error-troubleshooting.md` 提示；该字符串路径是单数 `reference`，新版实际目录是 `references/`，复制命令前改路径。

**错误码规模（新版 atomic 副本）**：`09-error-troubleshooting.md` 有 91 个 `## TR-` 标题 / 91 个唯一 ID，按族：PF 23、COL 17、WF 10、TGT 9、REP 7、ANA 5、LLM 5、SSH 3、SYNC 3、RUN 3、ART 2、CMP 2、USC 2。`errors.py` 有 83 个正则模式 / 81 个唯一 ID（`TR-LLM-001` 重复 3 条）。以下 10 个标题不被 `errors.py` 正则直接匹配：`TR-COL-001/002/005/007/008/009/010/012/017`、`TR-ANA-002`——多数由 shell 直接打印已带 `[TR-...]` 前缀的字符串，`TR-ANA-002` 只出现在 `metrics.py` 的 rationale 文本里；脚本中全部 TR 字面量并集 = 91。

**已知文档-代码缺口**：`env_validate.py` 会报 `SKIP_MCPROFILER must be a boolean value:`，但 `errors.py` 的 `TR-PF-016` 正则只匹配 `REQUIRE_MCPROFILER|ENABLE_SOURCE_LATENCY`，该布尔错误没有 TR 码映射；`TR-ANA-001/002` 的文档匹配文本与 `errors.py` 正则/脚本实际字符串存在漂移。细节见各专题卡。

## 错误族快速路由

| 问题 / 错误族 | 直达专题卡 |
|---|---|
| `TR-PF-*`（flat YAML、未知 key、`--config`/`--set` 互斥、工具路径/超时/布尔/端口）、`TR-SSH-*`（`TRACE_REPORT_SSH_PASSWORD`/`sshpass`）、`TR-TGT-*`（目标环境、`MACA_VISIBLE_DEVICES=-1` 自动选卡失败）、配置解析/SSH/清理语义 | [trace-report 配置 / SSH / 目标环境错误](trace-report-config-ssh-target-errors.md) |
| `TR-COL-005..013`（mcTracer/CycleTrace/mcProfiler 采集、超时、manifest、per-kernel occurrence、small-workgroup recovery）与 `TR-COL-014/015/016/017`（kernel-probe plugin 加载失败、`mxobjdump --list-elf` 127、`CYCLE_TRACE_KERNEL_NAME` 与 mcTracer `args.name` 不匹配、无效 mcTracer JSON） | [trace-report 采集链路错误](trace-report-collect-kernel-errors.md) |
| `TR-WF-001..010`（`collect-run` workflow 阶段码、source-latency/refresh-report/check-report/split-usecases）与 `TR-ANA/ART/USC/CMP/LLM/REP`（报告质量门、LLM 第 9 章、source-latency 吸收、kernel filter scope、usecase 报告） | [trace-report 阶段码与报告质量门](trace-report-workflow-report-errors.md) |
| 03 常见问题：mcProfiler 代理/端口、kernel filter 参数、mcTracer `shared_memeory_occupancy` typo、`private_per_thread=0`、replay 耗时、`dur=4`、MMA/NOP/AP busy Duty、`cat` vs `name` | [trace-report 常见问题](trace-report-common-issues.md) |

## 双副本差异与停止条件

- 新版（`metax_atomic_skills/skills/trace-report/references/`）91 个 TR ID、`errors.py` 83 patterns/81 unique；旧顶层（`trace-report/`）65 个文档 ID、57 patterns、脚本并集 66（含文档表缺的 `TR-WF-005`）。旧表还缺 PF-022/023 且 PF 编号漂移：旧 `TR-PF-020`=source-latency 缺输入 vs 新版 `TR-PF-019`，旧 `TR-PF-009`=LOCAL_WORKDIR 不存在。排错前先按 `manifest.tsv` sha256 固定副本，不混用行号与错误编号。
- 不是所有错误都有 TR 映射：source-latency 底层 `RuntimeError`/`ValueError` 可能只显示 `TR-WF-005` + 日志 tail 原文；`[pydpg-bulk] ERROR` 不属于 TR 链路；`SKIP_MCPROFILER` 布尔错误无 TR 正则；遇到未映射文本按日志与对应 reference 处理，不编造 ID。
- 停止条件：出现 TR-WF/COL/REP/LLM 等硬失败时不要用旧 run、跨 scope 或未校验部分产物继续出报告；修复后重跑同 run `collect-run`（复用已成功阶段）；受保护配置未获用户确认不改；`REP-005/007` 缺 LLM 诊断时停止重采，改为补诊断并 `finalize-run`。

## 相关卡

**何时跳转**：错误来自配置/SSH/目标环境时去 [trace-report 配置 / SSH / 目标环境错误](trace-report-config-ssh-target-errors.md)；来自采集 kernel-probe/TR-COL 时去 [trace-report 采集链路错误](trace-report-collect-kernel-errors.md)；来自阶段码/报告质量门时去 [trace-report 阶段码与报告质量门](trace-report-workflow-report-errors.md)；来自常见参数/指标口径时去 [trace-report 常见问题](trace-report-common-issues.md)。

- 工具链与配置入口：[profiling-toolchain](../guides/profiling-toolchain.md)
- 指标字典与文档冲突：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
- 前门分诊：[profiling-bottleneck-triage](profiling-bottleneck-triage.md)
- 单 kernel 过滤与 usecase 拆分：[trace-report-kernel-filter-and-usecase-split](../../../metax/maca/guides/trace-report-kernel-filter-and-usecase-split.md)
- source-latency 严格路径：[trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)
- pydpg bulk 错误：[cycle-trace-pydpg-bulk](../../../metax/maca/guides/cycle-trace-pydpg-bulk.md)
- 通用报告契约：[profiling-report-evidence-contract](../guides/profiling-report-evidence-contract.md)
- 静默不启动与构建：[silent-no-launch](silent-no-launch.md)、[build-reproducibility](build-reproducibility.md)
