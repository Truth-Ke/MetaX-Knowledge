---
type: Guide
title: 多 usecase 报告决策：父报告 scope/audit、generated_reports 与 per-usecase source-latency
description: 多 usecase trace-report 决策归属：父 REPORT_<tag>.md 只做 run-level scope/audit，优化决策与源码行 edit target 看 usecases/manifest_<tag>.json.generated_reports 的 usecase 报告；finalize-run --diagnosis-file/--diagnosis-dir 与 TR-REP-007；per-usecase-ref/per-kernel-unmatched/per-usecase-multiple-occurrences 与 ambiguous 降级条件。
tags:
- task.debugging
- task.optimization
- task.validation
- topic.performance
- topic.tooling
- topic.debugging
status: stable
created_at: '2026-12-22'
updated_at: '2026-12-22'
sources:
- key: usecase-tail
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/13-usecase-split.md#L207-L243
- key: llm-usecase
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/08-llm-followup-diagnosis.md#L20-L41
- key: skill-boundary
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/SKILL.md#L46-L54
aliases:
- 多 usecase 决策
- usecase 报告
- generated_reports
- 父报告 scope audit
platforms:
- c500
claims:
- id: usecase-routing
  kind: doc
  section: 多 usecase：父报告 scope 与 usecase 报告决策
  scope:
    platforms:
    - c500
  evidence:
  - usecase-tail
  - llm-usecase
  - skill-boundary
  locator: metax_atomic_skills/skills/trace-report/references/13-usecase-split.md#L207-L243
  note: 多 usecase 场景：父级 `REPORT_<tag>.md` 是 run-level scope/audit artifact，记录采集范围、kernel filter、manifest/index、aggregate source-latency 边界与 generated report 入口；单 kernel 单 case 优化方向必须以 `usecases/manifest_<tag>.json.generated_reports` 指向的 usecase 报告为准，父报告不得替代 usecase 报告给最终优化决策。`finalize-run` 时：主报告第 9 章写 run-level scope/audit 诊断（采集完成度、kernel filter、拆分、manifest/generated reports、aggregate 指标边界、应看哪些 usecase 报告）；每个 generated usecase 报告第 9 章必须至少引用自身 `## 4. Diagnosis` 中一个 HIGH/MEDIUM 性能诊断，并给优化方向/置信边界/验证期望；“需要和其他 usecase 对比/regression guard/验证目标”不算完整诊断。若父级有 source-latency 而 usecase 没有，只能写成 aggregate hint；启用 source-latency 且拆分生成 usecase 报告时 collect-run 会逐个生成 per-usecase source-latency 并刷新；只有这些产物才能作单 usecase 源码行 edit target。指标边界：usecase 的 launch.* 来自 filtered mcTracer，cycle.* 来自 filtered CycleTrace segment；profiler.* 仅当匹配到单个 occurrence 且 mcprofiler_scope=per-usecase-ref 才能强结论，per-kernel-unmatched / per-usecase-multiple-occurrences 时 profiler 指标不可用或仅命令级边界；父级 aggregate source-latency 不可直接当单 usecase 热点。可信度不足（status=ambiguous、数量不匹配、signature
    相同实际输入不同、时间段重叠/长尾、profiler ambiguous）应降级或转单算子单 usecase 重采。
gaps: []
---
## 直接结论

- 父级 `REPORT_<tag>.md` 是 run-level scope/audit artifact，记录采集范围、kernel filter、usecase manifest/index、aggregate source-latency 边界与 generated report 入口；**不得替代 usecase 报告给最终优化决策**。
- 单 kernel 单 case 的优化方向以 `usecases/manifest_<tag>.json.generated_reports` 指向的 usecase 报告为准；每个 generated usecase 报告第 9 章至少引用自身 HIGH/MEDIUM 性能诊断。
- 指标边界：usecase `launch.*` 来自 filtered mcTracer、`cycle.*` 来自 filtered CycleTrace segment；`profiler.*` 只有匹配单 occurrence 且 `mcprofiler_scope=per-usecase-ref` 才能强结论；父级 aggregate source-latency 不能直接当单 usecase 热点。
- 适用范围与依据：C500（MACA）trace-report 多 usecase 报告；依据固定源仓 13-usecase-split、08-llm-followup 文档与报告质量门；不声称硬件实测。

## 多 usecase：父报告 scope 与 usecase 报告决策

- 父级 `REPORT_<tag>.md` 是 run-level scope/audit artifact：记录采集范围、kernel filter、usecase 拆分/manifest/index、aggregate source-latency 边界和 generated report 入口；**不得替代 usecase 报告给出最终优化决策**。
- 单 kernel 单 case 的优化方向必须以 `usecases/manifest_<tag>.json.generated_reports` 指向的 generated usecase 报告为准：
  - 主报告第 9 章写 run-level scope/audit 诊断（采集完成度、kernel filter、拆分、manifest/generated reports、aggregate 指标边界、应查看哪些 usecase 报告）；
  - 每个 generated usecase 报告第 9 章必须至少引用自身 `## 4. Diagnosis` 中一个 `HIGH` 或 `MEDIUM` 性能诊断，并给出优化方向、置信边界、验证期望；“需要与其他 usecase 对比/regression guard/验证目标”不算完整 usecase LLM 诊断；
  - `finalize-run` 需要 `--diagnosis-file`（父 scope）与 `--diagnosis-dir`（每个 `usecase_XXX.md`），最终 `check-report` 校验父报告与全部 generated 报告（TR-REP-007）。
- 指标边界：usecase 的 `launch.*` 来自 filtered mcTracer，`cycle.*` 来自 filtered CycleTrace segment；`profiler.*` 只有匹配到单个 occurrence 且 `mcprofiler_scope=per-usecase-ref` 才能作为强结论；`per-kernel-unmatched` 或 `per-usecase-multiple-occurrences` 时 profiler 指标不可用或仅命令级边界；父级 aggregate source-latency 可能混合多个 usecase，不能直接当单 usecase 源码热点；只有 per-usecase source-latency 产物才能作单 usecase 源码行 edit target。
- 可信度不足（`match_result.status=ambiguous`、launch/segment 数量不一致、signature 相同但实际 shape/语义不同、时间段重叠/长尾、mcProfiler occurrence ambiguous/多 occurrence 聚合）应降级为排查材料或转单算子单 usecase 重采。
- `usecase_000` 是按 signature 聚合的用例编号，`occurrence_000` 是 mcProfiler per-kernel occurrence 编号；对应关系以 manifest/index/report 的 `Usecase mapping` 为准，不能凭编号相同推断。

## 相关卡

- 分诊入口与单点收敛：[profiling-bottleneck-triage](../runbooks/profiling-bottleneck-triage.md)
- 单 kernel 过滤、per-kernel occurrence 与 usecase 拆分：[trace-report-kernel-filter-and-usecase-split](../../../metax/maca/guides/trace-report-kernel-filter-and-usecase-split.md)
- 阶段码/报告质量门（TR-REP-007）：[trace-report 阶段码与报告质量门](../runbooks/trace-report-workflow-report-errors.md)
- source-line overlay：[source-line attribution overlay](profiling-source-line-overlay.md)
- source-latency 归因： [trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)
- 指标字典入口：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
