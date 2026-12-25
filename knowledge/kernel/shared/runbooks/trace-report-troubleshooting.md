---
type: Runbook
title: trace-report 排错入口：TR-* 错误码按族分流、日志定位与双副本边界
description: 'C500（MACA）trace-report collect-run 工具链失败的入口分诊：从 cause_code、last_error_code、last_stderr、failed_stage 与 log: 路径提取 [TR-*]，按 PF/SSH/TGT/COL/SYNC/RUN/ART/CMP 分流到专题卡；附文档-代码漂移、03 常见问题入口与停止条件。'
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
aliases:
- trace-report-troubleshooting
- trace-report TR 错误码
- trace-report 排错
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
symptoms:
- 'collect-run 返回非零并出现 [TR-*]、cause_code、last_stderr、failed_stage 或 log: 路径'
- 不确定错误属于 TR-PF / TR-SSH / TR-TGT / TR-COL / TR-SYNC / TR-RUN / TR-ART / TR-CMP 哪一族
- 需要确认新版与旧版 trace-report 副本的错误编号/行号差异，或遇到没有 TR 映射的原始错误文本
steps:
- 从命令摘要或日志 tail 提取 cause_code、last_error_code、last_stderr、failed_stage 与 [TR-*]。
- 按族进入下方快速路由：配置/SSH/目标环境 → trace-report-config-ssh-target-errors；采集/TR-COL → trace-report-collect-kernel-errors；常见参数与指标口径 → trace-report-common-issues。
- 在专题卡按 rg -n "^## <TR-CODE>$" -A 12 references/09-error-troubleshooting.md 读固定副本详情，先核对 manifest sha256；受保护配置只报告/验证，不擅自修改。
- 修复后重跑同 run collect-run 复用已成功阶段；遇到文档-代码漂移或无 TR 映射错误时引用原始日志文本，不编造 ID。
exit_criteria:
- 已定位具体 [TR-*]（或记录无 TR 映射的原始日志错误文本）、对应日志文件与修复项，且失败阶段已修复并重新通过 collect-run 的相应检查。
- 若无法修复（缺工具/权限/目标环境不满足/保护配置冲突），已停止并报告失败阶段、缺失/无效产物、最近错误码与需用户确认项，不拿部分产物生成高置信分析结论。
- 未混用新旧 trace-report 副本的 ID/行号/路径；未手工修改受保护配置或跨 run 拼接产物。
rollback: 撤回本次未经用户确认的非保护参数改动（如 PROFILER_PORT、日志级别、CYCLE_TRACE_* 缩小范围参数）到上一可用值；若改过 tools.json 且异常退出，先恢复备份；已写出的无效 analysis 不作为结论，保留原 run 目录已成功阶段产物与日志供复核。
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
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L1-L119
  note: '排错低 token 流程：从命令摘要的 cause_code、last_error_code、last_stderr 或 log: 路径提取 [TR-*]；必要时只看 <run-dir>/logs/*.log 的 tail；按 `^## TR-...$` 标题精确读详情块（如 rg -n "^## TR-COL-006$" -A 12）；-A 12 不够再扩；无明确错误码、定位不到或多阶段矛盾才读相关章节或全文；涉及 OP_EXEC_CMD/REMOTE_WORKDIR/SERVER_*/CONTAINER_NAME 只报告验证，不擅自改受保护配置。部分 TR 标题不被 errors.py 正则直接匹配（如 TR-COL-001/002/005/007/008/009/010/012/017），多由 shell 直接输出已带 `[TR-...]` 前缀；trace_report_env.py 的 troubleshooting_lookup 打印路径为 reference/09-error-troubleshooting.md（单数 reference），与新版实际目录 references/09-error-troubleshooting.md 不一致，复制 rg 命令前需改路径。必须固定副本与 manifest sha256，不混用编号与行号。'
gaps: []
---
## 直接结论

- 排错先取命令摘要/日志里的 `[TR-*]`、`failed_stage`、`cause_code`、`last_error_code`、`last_stderr` 与 `log:` 路径；按标题只读 `references/09-error-troubleshooting.md` 对应详情块，不要全文通读。
- 本卡只做工具链排错入口；PF/SSH/TGT、COL、03 常见问题已按问题拆到下方专题卡。
- 软链/patch 示例会修改目标安装目录，需管理员确认授权；受保护配置（`OP_EXEC_CMD`、`REMOTE_WORKDIR`、`SERVER_*`、`CONTAINER_NAME`）只报告验证不擅自修改；不拿旧 run、跨 scope 或未校验部分产物继续出结论。
- 适用范围与依据：C500（MACA）trace-report 排错入口；依据固定源仓错误文档与错误码正则；无 C500 实测产物。

## 排错入口与错误码全貌

低 token 使用顺序（固定新版 `metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md`）：

1. 从命令摘要的 `cause_code`、`last_error_code`、`last_stderr` 或 `log:` 路径提取具体 `[TR-*]`；必要时只看 `<run-dir>/logs/*.log` 的 tail。
2. 用标题精确搜索对应详情块：

```bash
rg -n "^## TR-COL-006$" -A 12 references/09-error-troubleshooting.md
```

3. `-A 12` 不够再扩；只有无明确错误码、定位不到、多阶段矛盾或需清理/重跑建议时才读相关章节或全文。
4. 涉及 `OP_EXEC_CMD`、`REMOTE_WORKDIR`、`SERVER_*`、`CONTAINER_NAME` 时**只报告和验证**，不擅自修改受保护配置。

`collect_run._emit_stage_error` 会打印 `failed_stage`、`error_code`、`cause_code` 和 `rg -n "^## <cause_code>$" -A 12 reference/09-error-troubleshooting.md` 提示；该字符串路径是单数 `reference`，新版实际目录是 `references/`，复制命令前改路径。

**已知文档-代码缺口**：`env_validate.py` 会报 `SKIP_MCPROFILER must be a boolean value:`，但 `errors.py` 的 `TR-PF-016` 正则只匹配 `REQUIRE_MCPROFILER|ENABLE_SOURCE_LATENCY`，该布尔错误没有 TR 码映射；部分 TR-COL 标题由 shell 直接打印已带前缀的字符串，不由 `errors.py` 正则匹配。细节见各专题卡。

## 错误族快速路由

| 问题 / 错误族 | 直达专题卡 |
|---|---|
| `TR-PF-*`（flat YAML、未知 key、`--config`/`--set` 互斥、工具路径/超时/布尔/端口）、`TR-SSH-*`（`TRACE_REPORT_SSH_PASSWORD`/`sshpass`）、`TR-TGT-*`（目标环境、`MACA_VISIBLE_DEVICES=-1` 自动选卡失败）、配置解析/SSH/清理语义 | [trace-report 配置 / SSH / 目标环境错误](trace-report-config-ssh-target-errors.md) |
| `TR-COL-005..013`（mcTracer/CycleTrace/mcProfiler 采集、超时、manifest、per-kernel occurrence、small-workgroup recovery）与 `TR-COL-014/015/016/017`（kernel-probe plugin 加载失败、`mxobjdump --list-elf` 127、`CYCLE_TRACE_KERNEL_NAME` 与 mcTracer `args.name` 不匹配、无效 mcTracer JSON） | [trace-report 采集链路错误](trace-report-collect-kernel-errors.md) |
| 03 常见问题：mcProfiler 代理/端口、kernel filter 参数、mcTracer `shared_memeory_occupancy` typo、`private_per_thread=0`、replay 耗时、`dur=4`、MMA/NOP/AP busy Duty、`cat` vs `name` | [trace-report 常见问题](trace-report-common-issues.md) |

## 停止条件

- 不是所有错误都有 TR 映射：source-latency 底层 `RuntimeError`/`ValueError` 可能只在日志 tail 原文出现；`[pydpg-bulk] ERROR` 不属于 TR 链路；`SKIP_MCPROFILER` 布尔错误无 TR 正则；遇到未映射文本按日志与对应 reference 处理，不编造 ID。
- 出现 TR-COL 等硬失败时不要用旧 run、跨 scope 或未校验部分产物继续出结论；修复后重跑同 run `collect-run`（复用已成功阶段）；受保护配置未获用户确认不改。

## 相关卡

**何时跳转**：错误来自配置/SSH/目标环境时去 [trace-report 配置 / SSH / 目标环境错误](trace-report-config-ssh-target-errors.md)；来自采集 kernel-probe/TR-COL 时去 [trace-report 采集链路错误](trace-report-collect-kernel-errors.md)；来自常见参数/指标口径时去 [trace-report 常见问题](trace-report-common-issues.md)。

- 工具链与配置入口：[profiling-toolchain](../guides/profiling-toolchain.md)
- 指标字典与文档冲突：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
- 前门分诊：[profiling-bottleneck-triage](profiling-bottleneck-triage.md)
- 单 kernel 过滤与 usecase 拆分：[trace-report-kernel-filter-and-usecase-split](../../../metax/maca/guides/trace-report-kernel-filter-and-usecase-split.md)
- source-latency 严格路径：[trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)
- pydpg bulk 错误：[cycle-trace-pydpg-bulk](../../../metax/maca/guides/cycle-trace-pydpg-bulk.md)
- 静默不启动与构建：[silent-no-launch](silent-no-launch.md)、[build-reproducibility](build-reproducibility.md)
