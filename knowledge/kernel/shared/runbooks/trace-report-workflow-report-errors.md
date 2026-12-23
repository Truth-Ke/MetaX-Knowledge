---
type: Runbook
title: trace-report 阶段码与报告质量门：TR-WF-001..010、TR-ANA/ART/USC/CMP/LLM/REP
description: trace-report collect-run workflow 阶段码 TR-WF-001..010（validate、sync-scripts、collect、source-latency、refresh-report、check-report、split-usecases、usecase-source-latency/usecase-refresh-report）与 TR-ANA/ART/USC/CMP/LLM/REP 报告质量门：TR-ANA 文档漂移、TR-LLM-001..005 第 9 章结构、TR-REP-001..007（LLM 第 9 章、source-latency 吸收、kernel filter scope、usecase 报告）、quick-finalize/finalize-run。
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
- key: errors-wf
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L570-L685
- key: env-run-errors
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report_env.py#L119-L135
- key: env-run-stages
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report_env.py#L1052-L1211
- key: template-llm
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/07-report-template.md#L300-L337
- key: errors-late
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L994-L1281
- key: report-check
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/report_check.py#L1-L252
- key: report-append
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/report_append.py#L8-L110
- key: errors-code
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/errors.py#L8-L109
aliases:
- TR-WF-005
- trace-report TR-WF
- TR-REP-005
- TR-REP-007
- TR-LLM-004
- trace-report workflow 阶段码
- finalize-run --diagnosis-file
- TR-REP-006
- TR-ANA-002
platforms:
- c500
symptoms:
- 'collect-run 输出 workflow_stage: collect、workflow_state: failed、failed_stage 或 cause_code 指向 TR-WF-*'
- finalize-run / check-report / append-diagnosis 报 REP-001..007 或 LLM-001..005 质量门失败
- analyze / source-latency / refresh-report / split-usecases 阶段失败并出现 TR-ANA/ART/USC/CMP 错误
steps:
- 先看 TR-WF-* 对应的失败阶段与 logs/<stage>.log tail；同时有具体 COL/ART/ANA/REP/LLM/USC 原因码时按原因码定位。
- TR-ANA 按固定副本与文档漂移说明核对；缺 mcProfiler 记录允许边界，不伪造 0。
- REP-005/LLM-005/REP-007 缺第 9 章时不要重采，按 quick-finalize/finalize-run 补诊断文件；REP-004/006 修 source-latency 吸收或 kernel filter scope 标记。
- 修复后重跑同 run collect-run 或相应手工 analyze/finalize-run；CHECK 通过后才算完成，不以部分报告交付。
exit_criteria:
- 已定位 failed_stage 与具体原因码并修复对应阶段；check-report 与 finalize-run 通过。
- REP-005/007/LLM-005 已通过补诊断而非重采解决；TR-ANA 漂移/无 TR 映射场景按原始日志说明边界，不编造 ID。
rollback: 撤回本次非保护阶段参数/诊断文件改动到上一可用版本；不要用旧 run 或跨 scope 产物替代重跑；保留原始 REPORT/artifacts 与日志供复核。
claims:
- id: tr-wf-stages
  kind: doc
  section: TR-WF 阶段码与 workflow 摘要
  scope:
    platforms:
    - c500
  evidence:
  - errors-wf
  - env-run-errors
  - env-run-stages
  - template-llm
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L570-L685
  note: 'collect-run 在 `_emit_stage_error` 输出 [trace_report_env] error: [TR-WF-xxx] collect-run failed at <stage>: ...，并附 workflow_stage: collect、workflow_state: failed、failed_stage、error_code（阶段码）、cause_code（消息末尾最后 [TR-*] 或 stage_code 或 unknown），cause_code 非 unknown 时打印 rg -n "^## <code>$" -A 12 reference/09-error-troubleshooting.md。阶段映射：TR-WF-001 validate（active config 初始化/run 目录解析/Preflight 失败，先看更具体 PF/SSH/TGT/RUN）；WF-002 sync-scripts（看 SYNC 或目标命令，确认 REMOTE_WORKDIR/.trace-report/scripts 可写、docker/ssh/rsync 可用）；WF-003 create-run-dir（查 REMOTE_WORKDIR/profile-artifacts 权限/磁盘/工作目录，不用本地路径绕过）；WF-004 collect（看 collect-run.log/阶段日志 tail 定位 COL/ART/ANA；终止失败工具进程组、删当前失败阶段 run_dir 半成品并清 workdir 临时产物，保留已完成阶段 run_dir 产物；不覆盖历史/用户手工进程；重试由 SKILL 策略决定）；WF-005 source-latency（严格 source-latency 阶段失败：看 logs/source-latency.log tail；查 MACA_SOURCE_FILE/MACA_LINEINFO_BINARY 是否来自 -lineinfo --kernel-probe 0 编译、objdump/llvm-objdump、analysis/source_latency_<tag>.*；不要把普通 OP_EXEC_CMD binary 改名当 lineinfo binary；底层 RuntimeError/ValueError
    不一定有独立 TR，摘要只有 WF-005 时以 source-latency.log 原始错误为准）；WF-006 refresh-report（严格 summary 模式重跑 analyze，看 logs/refresh-report.log 定位 ANA/ART/Python 错误，检查 artifacts、source_latency json、tag、strict 配置；可重跑同 run 或用 trace_report_env.py run -- env TRACE_REPORT_REQUIRE_SOURCE_LATENCY_SUMMARY=1 python3 ... analyze 刷新）；WF-007 check-report（基础 check-report 失败，看 check-report.log 定位 REP/LLM；若只是缺 LLM 第 9 章不要重采，按 quick-finalize 生成诊断文件后 finalize-run）；WF-008 split-usecases（主报告已过基础检查但自动拆分失败，看 logs/split-usecases.log 与 USC/原始 Python 错误；可手工 split-usecases 或重跑 collect-run）；WF-009 usecase-source-latency（仅 ENABLE_SOURCE_LATENCY=true 且 generated_reports 非空；看 source-latency-usecase_XXX.log、对应 usecase artifacts/MACA_SOURCE_FILE/LINEINFO/objdump 与 usecase analysis/source_latency_*；不要把父级 source_latency 当单 usecase 热点）；WF-010 usecase-refresh-report（per-usecase source-latency 后刷新 usecase 报告失败；看 refresh-report-usecase_XXX.log、usecase analysis/metrics_all 与 collection_manifest scope/tag；修复后重跑 collect-run 或手工 analyze）。'
- id: tr-ana-rep-art-usc-cmp-llm
  kind: doc
  section: TR-ANA / TR-ART / TR-USC / TR-CMP / TR-LLM / TR-REP
  scope:
    platforms:
    - c500
  evidence:
  - errors-late
  - report-check
  - report-append
  - errors-code
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L994-L1281
  note: 'TR-ANA-001 触发写 analyze 找不到 artifacts/run 目录，匹配信息写 `trace_profile_pipeline.py analyze 找不到 artifacts` / `FileNotFoundError(<run-dir>)`，但 errors.py 的 TR-ANA-001 正则实际是 ^\[Errno 2\] No such file or directory:（文档文本漂移）；处理：analyze 默认读 <run-dir>/artifacts，先 run 或 collect 标准化。TR-ANA-002 文档写“Digest 中 profiler 字段缺失”并列出 `mcProfiler artifacts are missing; profiler duty, IPC, cache, bank-conflict, and Roofline evidence are N/A.`；脚本中该文本只出现在 metrics.py rationale 且带 `[TR-ANA-002]` 前缀，errors.py 无 TR-ANA-002 正则；“Digest 中 profiler 字段缺失”中文串在脚本不存在（文档漂移）；REQUIRE_MCPROFILER=false 时这是允许边界，需要时补齐两个 mcProfiler JSON 或设为 true 并增大 COLLECT_TIMEOUT_SECONDS 重采。TR-ANA-003 CycleTrace JSON 可读但无有效 traceEvents/hardware events；TR-ANA-004 离线分析 kernel filter 后无硬件事件；TR-ANA-005 离线分析 mcTracer 找不到目标 kernel event。TR-ART-001 离线归档 source 不是目录；TR-ART-002 required artifacts incomplete（manifest missing_required/invalid_required）。TR-USC-001 split-usecases 输入目录不存在或缺少 tracer_out.json/primary CycleTrace；USC-002 min-confidence 非 high/medium/low
    或匹配未达生成条件（ambiguous）；处理见 09 与 13-usecase-split。TR-CMP-001 compare 参数不足/格式非法（需 >=2 --tag 或 >=2 --case 或重复 --case；--case 需 label=/path）；CMP-002 无法确定输出目录或 metrics_all_*.json 找不到/多个。TR-LLM-001 append-diagnosis 必须通过 wrapper 或诊断文件不存在/append 失败；LLM-002 诊断内容为空；LLM-003 缺必需 heading（### Summary、### Quality Gate Result、### Final Diagnosis、### Validation Plan）；LLM-004 Final Diagnosis 无 #### Diagnosis 项或某诊断缺 #### Reasoning Chain / 缺六项（measured evidence、mechanism、counter-evidence/weaker hypotheses、confidence boundary、edit rationale、validation expectation）；LLM-005 report 不存在或 marker 不完整。report_append 校验：REQUIRED_HEADINGS 四个，每个 #### Diagnosis 独立 #### Reasoning Chain（一个全局链不够），append 时若已有完整 marker 则替换 marker 内旧内容，marker 不完整抛错。TR-REP-001 必需文件缺失/为空（REPORT、digest、metrics_all、metrics_key、collection_manifest）；REP-002 manifest missing_required/invalid_required 非空或 per-usecase-ref 的 mcprofiler_reference 不可用；REP-003 metrics_all 非 JSON object；REP-004 source-latency 未吸收/不可用（文件 md/csv/json、metrics_all source_latency.available=true、coverage.raw_modeled_cycles>0、REPORT
    含 3.8 标记与 Coverage/Actionability/modeled caveat/top line/top instruction/三个 artifact 名；无源码行时须声明 no source lines were attributed）；REP-005 缺完整 LLM 第 9 章 marker（不要重采，补诊断后 finalize-run）；REP-006 kernel filter 启用但 metrics_all collection_scope.cycle_trace_kernel_name 为空或 REPORT 缺 kernel scope 标记（Performance scope、CycleTrace target kernel、Scope note）；REP-007 generated usecase 报告缺第 9 章或用例第 9 章未引用自身 ##4 HIGH/MEDIUM 诊断（用 finalize-run --diagnosis-file ... --diagnosis-dir ...）。'
gaps: []
---
## 直接结论

- `TR-WF-001..010` 是 `collect-run` 的阶段封装码：先看 `failed_stage` 对应的日志与更具体的原因码（PF/SSH/TGT/SYNC/RUN/COL/ART/ANA/REP/LLM/USC），不要只看 TR-WF 字样。
- `TR-ANA` 有文档-代码漂移；`TR-ANA-002` 只出现在 `metrics.py` rationale 且无 `errors.py` 正则；缺 mcProfiler 时按允许边界处理，不伪造 0。
- `TR-LLM`/`TR-REP` 是报告质量门：缺 LLM 第 9 章（LLM-005 / REP-005 / REP-007）通常按 quick-finalize/finalize-run 补诊断，**不要重采**；source-latency 未吸收（REP-004）、kernel filter scope 缺失（REP-006）需要修产物或报告。
- `TR-USC`/`TR-CMP` 分别处理 split-usecases 输入/置信度与 compare 参数；`TR-ART` 处理离线归档/required artifacts。
- 适用范围与依据：C500（MACA）trace-report collect-run 阶段与报告门禁；依据固定源仓 09 错误文档、trace_report_env.py、report_check/report_append；含 TR-ANA 文档-代码漂移，无实测报告样例。

## TR-WF 阶段码与 workflow 摘要

`collect_run` 遇到子阶段非零即通过 `_emit_stage_error` 返回，并给 `cause_code` 与局部查询提示；TR-WF 码把 `collect-run` 的失败阶段映射为：

| 阶段码 | 失败阶段 | 首看 |
|---|---|---|
| TR-WF-001 | validate | 同段 stderr 的 PF/SSH/TGT/RUN 具体码；active config/SSH/目标环境/run 目录名 |
| TR-WF-002 | sync-scripts | SYNC 或目标命令错误；REMOTE_WORKDIR/.trace-report/scripts 可写、docker/ssh/rsync 可用 |
| TR-WF-003 | create-run-dir | REMOTE_WORKDIR/profile-artifacts 权限、磁盘、工作目录；不用本地路径绕过 |
| TR-WF-004 | collect | collect-run.log/阶段日志 tail 定位 COL/ART/ANA；失败工具进程组被终止、当前失败阶段 run_dir 半成品与 workdir 临时产物清理、已完成阶段保留；不覆盖历史/用户手工进程 |
| TR-WF-005 | source-latency | logs/source-latency.log tail 原始错误；查 MACA_SOURCE_FILE、MACA_LINEINFO_BINARY 是否来自 `-lineinfo --kernel-probe 0`、objdump/llvm-objdump 与 analysis/source_latency_<tag>.md/csv/json；不要用普通 OP_EXEC_CMD binary 改名代替 lineinfo binary；底层 RuntimeError/ValueError 不一定有独立 TR，仅 WF-005 时以 log 原始文本为准 |
| TR-WF-006 | refresh-report | logs/refresh-report.log tail；source-latency 成功后以严格 summary 模式重跑 analyze，检查 artifacts、source_latency json、tag 与 mcProfiler strict；可重跑同 run collect-run 或目标环境 `env TRACE_REPORT_REQUIRE_SOURCE_LATENCY_SUMMARY=1 ... analyze` |
| TR-WF-007 | check-report | check-report.log/append-diagnosis.log/usecase 日志定位 REP/LLM；若只是缺 LLM 第 9 章**不要重采**，按 quick-finalize 生成诊断文件后 `finalize-run --diagnosis-file` |
| TR-WF-008 | split-usecases | logs/split-usecases.log；按 USC 或原始 Python 错误；可手工 split-usecases 或重跑同 run collect-run |
| TR-WF-009 | usecase-source-latency | 仅 ENABLE_SOURCE_LATENCY=true 且 generated_reports 非空；看 logs/source-latency-usecase_XXX.log、usecase artifacts、MACA_SOURCE_FILE/LINEINFO/objdump 与 usecase analysis/source_latency_*；不能拿父级 source_latency 当单 usecase 热点 |
| TR-WF-010 | usecase-refresh-report | logs/refresh-report-usecase_XXX.log；检查 usecase 的 analysis/source_latency_*.json、metrics_all_*.json、collection_manifest.json 的 tag/scope；重跑 collect-run 或手工 analyze |

`_emit_stage_error` 输出包含 `workflow_stage: collect`、`workflow_state: failed`、`failed_stage`、`error_code`（阶段码）、`cause_code`（消息末尾最后 `[TR-*]` 或 stage_code 或 unknown），以及 `rg -n "^## <code>$" -A 12 reference/09-error-troubleshooting.md` 提示；路径中的 `reference` 是单数，实际目录为 `references/`。

## TR-ANA / TR-ART / TR-USC / TR-CMP / TR-LLM / TR-REP

### TR-ANA（分析）与文档漂移

- **TR-ANA-001**：文档写触发“analyze 找不到 artifacts 或 run 目录”，匹配信息 `trace_profile_pipeline.py analyze 找不到 artifacts` / `FileNotFoundError(<run-dir>)`。**文档-代码漂移**：`errors.py` 的 TR-ANA-001 正则实际是 `^\[Errno 2\] No such file or directory:`，脚本中不存在“找不到 artifacts”中文串；处理仍按文档：analyze 默认读 `<run-dir>/artifacts/`，先 run 或 collect 标准化原始产物。
- **TR-ANA-002**：文档写触发“Digest 中 profiler 字段缺失”，匹配 `Digest 中 profiler 字段缺失` 与 `mcProfiler artifacts are missing; profiler duty, IPC, cache, bank-conflict, and Roofline evidence are N/A.`。**文档-代码漂移**：脚本中没有 `Digest 中 profiler 字段缺失` 中文串；英文句只作为 `metrics.py` 的 rationale 文本出现并自带 `[TR-ANA-002]` 前缀，`errors.py` 无 TR-ANA-002 正则。`REQUIRE_MCPROFILER=false` 时这是允许的数据边界；需要硬件 duty/IPC/cache/bank/Roofline 时补齐两个 mcProfiler JSON，或设 `REQUIRE_MCPROFILER=true` 并增大 COLLECT_TIMEOUT_SECONDS 重采。
- **TR-ANA-003**：CycleTrace JSON 可读但不含有效 traceEvents/硬件事件（`CycleTrace JSON has no traceEvents: <path>` / `has no hardware instruction events:`）。
- **TR-ANA-004**：离线分析时 `CYCLE_TRACE_KERNEL_NAME` 过滤后无硬件事件（`CycleTrace JSON has no hardware instruction events under CYCLE_TRACE_KERNEL_NAME=...`）；TR-ANA-005 离线分析 mcTracer 找不到匹配目标 kernel 的 launch entry。

### TR-ART / TR-CMP / TR-USC

- TR-ART-001：离线归档 `--source` 不是目录（`source is not a directory:`）；TR-ART-002：`required artifacts are incomplete:`（manifest missing_required/invalid_required 非空）。
- TR-CMP-001：compare 参数不足/格式非法（至少两个 `--tag` 或两个 `--case`，或重复 `--case`；`--case` 需 `label=/path/to/run-dir` 且 label 非空）；TR-CMP-002：无法确定输出目录，或 run 目录 `analysis/` 下找不到/找到多个 `metrics_all_*.json`。
- TR-USC-001：split-usecases artifact 目录不存在或缺少 `tracer_out.json` 与 primary CycleTrace JSON（不从 run 根目录 raw JSON 自动拼接）；TR-USC-002：`--min-confidence` 非 high/medium/low，或 match_result/mcprofiler_match_result ambiguous；默认只写 `usecases/manifest_<tag>.json`；低置信 ordered candidate 需显式 `--min-confidence low`；无 matches 的 ambiguous 不生成报告；mcProfiler ambiguous 时报告不能用 profiler 强证据，优先单 kernel 单用例采集。

### TR-LLM（LLM 第 9 章追加）

- TR-LLM-001：`append-diagnosis must be run through trace_report_env.py --config "$ACTIVE_CONFIG" run so it writes the target report` / `diagnosis file does not exist` / `append-diagnosis failed: exit=...`；标准用 `finalize-run --diagnosis-file`，只有手工调试 stdin 才用 `trace_report_env.py run -- python3 .trace-report/scripts/trace_profile_pipeline.py append-diagnosis --report ...`。
- TR-LLM-002：内容为空；TR-LLM-003：缺必需顶层 `###` heading（`Summary`、`Quality Gate Result`、`Final Diagnosis`、`Validation Plan`）；TR-LLM-004：`Final Diagnosis` 无 `#### Diagnosis` 项，或某诊断缺 `#### Reasoning Chain` / 缺六项（measured evidence、mechanism、counter-evidence/weaker hypotheses、confidence boundary、edit rationale、validation expectation）；TR-LLM-005：报告不存在或 LLM marker 不完整。
- 实现（`report_append.py`）：`SECTION_TITLE="## 9. LLM Follow-up Diagnosis"`，marker `<!-- trace-report:llm-follow-up-diagnosis:start/end -->`；`validate_llm_followup_diagnosis` 检查四个顶层 heading 与每个 `#### Diagnosis...` 块各自独立的 `#### Reasoning Chain`（一个全局链不够）；`append_llm_followup_diagnosis` 已有完整 marker 时替换 marker 内旧内容，marker 只出现一个时报 incomplete，不存在则追加到报告尾部。

### TR-REP（最终 check-report 质量门）

| ID | 触发 | 处理要点 |
|---|---|---|
| REP-001 | 必需文件缺失/为空 | `REPORT_<tag>.md`、`analysis/digest_<tag>.md`、`metrics_all_<tag>.json`、`metrics_key_<tag>.json`、`artifacts/collection_manifest.json` 必须存在非空；回对应阶段补齐 |
| REP-002 | manifest missing_required/invalid_required 非空，或 per-usecase-ref 的 `mcprofiler_reference` 不可用 | 不继续高置信诊断；重采/补齐；per-usecase-ref 检查指向父级 `artifacts/mcprofiler_per_kernel/occurrence_*` 及两个 mcProfiler JSON 可解析 |
| REP-003 | metrics_all 不是 JSON object | 重跑 collect-run 或 analyze，确认脚本与 artifacts 匹配 |
| REP-004 | source-latency 未被报告吸收或不可用 | 检查 md/csv/json 存在、metrics_all `source_latency.available=true`、coverage.raw_modeled_cycles>0；REPORT 必须含 `### 3.8 Source-Line Attribution`、`Coverage:`、`Actionability:`、`Percentages are modeled CycleTrace/asm attribution`、`Source-latency top line`、三个 artifact 文件名；有 top lines 须含 `Top instruction`，无 source lines 须写 `no source lines were attributed` |
| REP-005 | 缺完整 LLM 第 9 章 marker | **不要重采**；按 quick-finalize 准备诊断文件后 `finalize-run` |
| REP-006 | kernel filter 启用但 metrics_all cycle_trace_kernel_name 为空或 REPORT 缺 scope 标记 | REPORT 须含 `Performance scope: CycleTrace single-kernel filter enabled`、`CycleTrace target kernel: <name>`、`Scope note:`；重跑 collect-run 或刷新报告 |
| REP-007 | generated usecase 报告缺第 9 章，或未引用自身 ##4 HIGH/MEDIUM 诊断 | 为父级写 parent-scope-diagnosis、为每个 usecase 写 `<diagnosis-dir>/usecase_XXX.md`，执行 `finalize-run --diagnosis-file ... --diagnosis-dir ...`；不要重采 |

## 相关卡

- 排错入口与错误族路由：[trace-report 排错入口](trace-report-troubleshooting.md)
- 配置/SSH/目标环境错误：[trace-report 配置 / SSH / 目标环境错误](trace-report-config-ssh-target-errors.md)
- 采集链路 TR-COL：[trace-report 采集链路错误](trace-report-collect-kernel-errors.md)
- LLM 诊断契约与报告质量门：[profiling-report-evidence-contract](../guides/profiling-report-evidence-contract.md)
- source-latency 严格门禁：[trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)
- 多 usecase 决策边界：[trace-report-usecase-decision-routing](../guides/trace-report-usecase-decision-routing.md)
- 单 kernel 过滤与 usecase 拆分：[trace-report-kernel-filter-and-usecase-split](../../../metax/maca/guides/trace-report-kernel-filter-and-usecase-split.md)
