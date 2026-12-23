---
type: Guide
title: Profiling 证据报告契约（通用）：证据门禁、诊断推理链与归因边界
description: 与厂商/平台无关的 profiling 报告证据契约方法学：证据/推断/行动三层分离与缺失边界（不得编造）；报告质量门（必需原始/解析产物与基础报告齐备、manifest 缺失/无效项非空即停止、周期级硬件 trace 必须非空且含硬件事件、启用筛选/源码归因/LLM 检查时的门禁）；LLM follow-up 第 9 章结构（四个顶层 heading、每个 Diagnosis 自带独立 6 项 Reasoning Chain、marker 幂等替换、失败时仍按结构写低置信诊断）；单一 Next Concrete Edit + 同 shape 验证与 kernel 类型门槛；多 usecase 父报告 scope/audit vs 单 case 报告决策分离及引用自身诊断；modeled source-line attribution ≠ wall-clock、% total/% mapped 语义、coverage 低低置信；N/A 不当 0、dur=4 类 issue-slot 非延迟、replay 放大耗时与经验限定。
tags:
- task.validation
- task.optimization
- task.debugging
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: workflow-guide
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/workflow-guide.md#L1-L27
- key: quick-finalize
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/quick-finalize.md#L64-L122
- key: report-template-evidence
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/07-report-template.md#L114-L140
- key: report-template-boundaries
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/07-report-template.md#L195-L234
- key: report-template-edit
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/07-report-template.md#L244-L264
- key: llm-child-parent
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/08-llm-followup-diagnosis.md#L16-L41
- key: llm-content
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/08-llm-followup-diagnosis.md#L92-L147
- key: analysis-overlay
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L202-L239
- key: playbook-overlay
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L140-L170
- key: source-latency-boundaries
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/10-source-latency.md#L116-L148
- key: report-check-manifest
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/report_check.py#L39-L75
- key: report-check-sl-llm
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/report_check.py#L76-L124
- key: report-check-usecase
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/report_check.py#L136-L206
- key: report-check-main
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/report_check.py#L225-L252
- key: report-append
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/report_append.py#L8-L110
- key: artifacts-hardware-cats
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/artifacts.py#L13-L21
- key: metrics-diagnose
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L564-L635
- key: common-dur
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/03-common-issues.md#L45-L52
- key: common-replay
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/03-common-issues.md#L159-L171
- key: llm-sl
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/08-llm-followup-diagnosis.md#L112-L116
aliases:
- profiling-report-evidence-contract
- Profiling 证据报告契约
- LLM follow-up diagnosis contract
- reasoning chain 六项
- 报告质量门
platforms:
- unknown
claims:
- id: three-layer-separation-and-evidence-gate
  kind: doc
  section: 证据、推断与行动三层分离
  scope:
    platforms: any
  evidence:
  - workflow-guide
  - report-template-evidence
  - report-template-boundaries
  - common-dur
  - common-replay
  - metrics-diagnose
  locator: metax_atomic_skills/skills/trace-report/references/workflow-guide.md#L12-L27
  note: 工作流以结构化状态输出为权威：workflow_state 决定处理路径，required_next_command 覆盖示例命令，artifact_location 与 local_sync_pending 标识证据位置；区分“证据”“推断”“行动”三层，报告先给 Evidence（具体 metric/value/source/interpretation 表），再给 Inference Chain，最后收敛到一处具体修改，而不是互不相关的可能性列表。证据门禁：必需原始产物、分析 JSON/Markdown 与基础 REPORT_<tag>.md 必须存在；周期级硬件 trace 必须可解析、traceEvents 非空且至少包含一种受支持的硬件事件类别（仅 metadata 或 wave 起止 token 不算有效）；collection_manifest.json.invalid_required 必须为空；仅当策略明确要求时强制硬件采样 profiler，策略允许的自动恢复可把 true 放宽为 false，绝不能静默把 false 收紧为 true；启用源码行归因后其输出成为必需项，并要求采集前准备 lineinfo 输入。范围：单 kernel 结论应设置 kernel 筛选；多 usecase 时父报告属于审计/范围证据而非单用例优化决策，父级源码延迟属于聚合归因。恢复：最多三次恢复尝试；小工作组无事件时从有效 launch 证据推导工作组数量并使恢复尝试服从同一绝对截止时间；优先报告与关键指标，证据缺失/冲突才读完整指标或日志。诊断规则引擎只是启发式子集：未触发规则只说明阈值未命中，不等于没有瓶颈；profiler 不可用时相关维度只能写“不可确认/边界”，不能补造；occupancy 字段为 0 或互相矛盾时按不可用处理，不据此降低占用。通用口径：原子 trace 的固定小时长（源文档记为 dur=4）是 issue-slot 占位，不是真实执行延迟，真实延迟需硬件 counter；多次 replay 采样会让运行时间显著大于正常（源文档经验 10–100×，非实测），不要据此判断 kernel 退化；遇 profiler 下 crash/异常先无 profiler 验证正确性并减少 replay。
- id: report-artifacts-quality-gate
  kind: doc
  section: 报告产物与质量门
  scope:
    platforms: any
  evidence:
  - report-check-manifest
  - report-check-sl-llm
  - report-check-main
  - report-template-boundaries
  - workflow-guide
  - artifacts-hardware-cats
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/report_check.py#L225-L252
  note: 报告质量门（由 report_check 实现，按开关启用子检查）要求：基础 REPORT_<tag>.md、analysis/metrics_all_<tag>.json、analysis/metrics_key_<tag>.json、analysis/digest_<tag>.md 四个输入/输出文件存在且非空；metrics_all 必须是 JSON object；artifacts/collection_manifest.json 必须是 JSON object，且 missing_required 与 invalid_required 都为空；若 manifest 声明的 profiler 引用 scope 为 per-usecase-ref，还必须存在 profiler 引用字段中的 dumped 与 txt_json 两项且非空、可解析为 JSON object（相对路径以 artifacts 目录为基准）。周期级硬件 trace 有效性：可解析、traceEvents 非空、至少一个硬件事件类别（源实现列出受支持的硬件类别集合），仅有 metadata/wave token 则判无效。启用单 kernel 筛选时：metrics_all 的作用域字段中目标 kernel 名不得为空，基础报告必须包含性能范围声明、目标 kernel 行与 Scope note 标记。启用源码行归因时：analysis 下 source-latency 的 md/csv/json 三件存在；metrics_all.source_latency.available 为真、coverage 为 object 且 raw_modeled_cycles>0；报告必须含源码行归因小节、Coverage/Actionability、modeled attribution 声明、top line 标记与三个产物名；若无 attributed source lines 报告须明确写 no attributed source lines 的降级声明，若有则须含 Top instruction 摘要。开启 LLM 检查时：报告须有完整 marker 与合法第 9 章结构，并检查每个 generated usecase 报告。任一缺失/无效/不匹配都会阻断高置信交付并给出需补齐的项或文件。
- id: llm-diagnosis-structure-and-markers
  kind: doc
  section: LLM follow-up 诊断结构、marker 与幂等替换
  scope:
    platforms: any
  evidence:
  - quick-finalize
  - llm-content
  - report-append
  - report-check-sl-llm
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/report_append.py#L8-L110
  note: 统一收尾入口自动生成外层 `## 9. LLM Follow-up Diagnosis` 标题与 marker `<!-- trace-report:llm-follow-up-diagnosis:start -->` / `<!-- trace-report:llm-follow-up-diagnosis:end -->`；诊断文件正文从 `###` 小节开始，必须且至少含四个顶层 heading：`### Summary`、`### Quality Gate Result`、`### Final Diagnosis`、`### Validation Plan`（代码按整行 strip 后精确匹配 `### <heading>`）。`### Final Diagnosis` 下至少一个 `#### Diagnosis ...` 块；**每个诊断块必须有自己的 `#### Reasoning Chain`**，一个全局 reasoning chain 不够；每个链必须覆盖六项（大小写不敏感子串匹配）：Measured evidence（或 Measured:）、Mechanism、Counter-evidence / weaker hypotheses（至少含 counter-evidence 或 weaker hypotheses）、Confidence boundary、Edit rationale、Validation expectation。写入/替换行为（report_append）：内容 strip 后不能为空；先校验必需 heading 与逐诊断 reasoning chain，再确认报告存在；报告中 start/end marker 只出现一个则报 incomplete 不写；两者都存在时，从 start marker 往前最近的 `## 9. LLM Follow-up Diagnosis` 标题（找不到则从 start marker）起，到 end marker 结束整段替换为规范化的新内容（避免重复第 9 章），否则追加到报告末尾。report_check 校验 marker 完整（end > start）并验证 marker 内内容结构；缺 marker 时说明当前只是基础报告、不得重采，应读报告/metrics 摘要与必要 metrics_all
    字段生成诊断文件后走统一收尾入口。质量门失败（trace 无效、硬件采样 profiler 与指令分布大幅矛盾、Next Concrete Edit 与 kernel 类型不匹配或证据不足）时不得追加高置信诊断，但**仍须用同一完整结构**至少写一个诊断块与 reasoning chain，把 claim 写成低置信/停止结论并列出需重采/补采项，不能省略必需 heading。第 9 章只写相对主报告的增量诊断，不重复完整 Evidence 表、Next Concrete Edit 和 Data Boundaries；必须引用报告/metrics_all 或参考文档中的真实字段，缺失数据写成边界，不得补造。
- id: single-edit-and-validation
  kind: doc
  section: 单一 Next Concrete Edit 与同 shape 验证
  scope:
    platforms: any
  evidence:
  - report-template-edit
  - quick-finalize
  - workflow-guide
  - llm-content
  locator: metax_atomic_skills/skills/trace-report/references/07-report-template.md#L244-L264
  note: 主报告推理与行动结构：`Inference Chain` 依次写 (1) Measured：引用 Evidence 表具体值；(2) Likely mechanism：把指标模式连接到硬件行为；(3) Why other hypotheses are weaker：明确排除至少一个可信替代假设；(4) Risk：说明拟议代码改动可能恶化什么。`Next Concrete Edit` 固定四项：`File`（当前 artifacts 能识别时给 kernel 源文件；不能识别则要求外部提供/确认，不猜路径）、`Change`（**一个**具体代码级修改，不列互不相关可能性清单）、`Validation`（精确复测命令或脚本）、`Expected metric movement`（指标名、方向与目标范围）。Kernel 类型门槛：名称匹配 tensor 路径（如 gemm/matmul/mma/attention/flash_attn/mha/bmm/conv）的报告才可描述基于证据的 tensor 指令路径、tile shape、shared-memory staging 或 padding 诊断；ReLU、elementwise、copy、reduction 等非 tensor kernel 除非已有 shared-memory 访问或复用证据，否则不得建议 tensor/shared-memory staging。验证期望写同 shape 复测与指标移动方向（Validation Plan 同理）；多粗粒度信号并存时先选一个可操作且证据充分的方向，同一 shape 复测显示第一信号移动前不要叠加第二项优化。
- id: parent-child-report-contract
  kind: doc
  section: 多 usecase / 多 shape：父报告与单 case 报告职责
  scope:
    platforms: any
  evidence:
  - llm-child-parent
  - llm-content
  - report-check-usecase
  - workflow-guide
  locator: metax_atomic_skills/skills/trace-report/references/08-llm-followup-diagnosis.md#L20-L41
  note: '统一收尾入口读取 usecases/manifest_<tag>.json.generated_reports：没有 generated reports 时追加主报告并做最终质量门；存在时**必须同时**追加主报告 scope 诊断与逐个 usecase 诊断，最后对父 run 做完整质量门（缺主报告诊断也会失败）。职责分离：主报告第 9 章是 run-level scope/audit 诊断，只说明采集完成度、kernel 筛选、usecase 拆分、manifest/generated reports、aggregate 指标边界与最终应查看哪些 usecase 报告；不得把父级 aggregate 指标写成某个单 case 的优化/源码结论，父报告不能替代单用例报告给出最终优化决策。generated usecase 报告第 9 章是单 case 优化诊断，必须至少引用该 usecase 自身 `## 4. Diagnosis` 中一个 HIGH 或 MEDIUM 性能诊断标题（report_check 从 `### HIGH: <title>` / `### MEDIUM: <title>` 提取，并以标题子串大小写不敏感匹配 LLM 章节），给出优化方向、置信边界与验证期望；在 generated usecase LLM 诊断语境中，跨 usecase 对比只能作为补充，只写“需要和其他 usecase 对比”“作为 regression guard”或“验证目标”不算完整 usecase LLM 诊断（不泛化到父报告 scope/audit 诊断）；缺 usecase 第 9 章或未引用自身诊断会失败。质量门逐个校验 generated_reports 中每个报告存在非空、marker 完整、LLM 结构合法且引用自身诊断；缺失/不合格时提示按统一收尾入口补齐父级 scope 诊断与每个 usecase 诊断后重跑（不重采）。若父级有源码行归因而子报告只有 aggregate，只能写成 aggregate hint；只有 per-usecase 产物可作单 case 源码行 edit target。usecase 与 occurrence 编号都是 0-based 但概念不同，映射以 manifest/index/report 的 Usecase
    mapping 为准；目录中遗留旧 usecase_* 不代表本次有效输出，以最新 manifest.generated_reports 为准；父报告保留为 run-level scope/audit artifact。'
- id: attribution-boundaries
  kind: doc
  section: 归因边界：modeled attribution、N/A、issue-slot 与 replay
  scope:
    platforms: any
  evidence:
  - analysis-overlay
  - playbook-overlay
  - source-latency-boundaries
  - report-template-boundaries
  - common-dur
  - common-replay
  - llm-sl
  locator: metax_atomic_skills/skills/trace-report/references/10-source-latency.md#L135-L148
  note: 源码行归因是“周期 trace + 汇编映射”的 modeled attribution，**不是完整 wall-clock stall share**；不支持完整 per-PC stall hotspot 或逐 warp stall reason。百分比：`% total` = 该源码行 mapped modeled cycles / 全部 modeled cycles（保守全局占比）；`% mapped` = 该源码行 mapped modeled cycles / 成功映射源码行的 modeled cycles（适合已解释源码行间相对排序，排除未映射部分）。报表必须给 modeled events/cycles、trace 的 line/code 覆盖、lineinfo 指令覆盖、mapped events/cycles、mapping modes、unmapped reasons 与未建模类别；coverage 低时只能低置信归因；不得从低 coverage、未映射或未建模事件编造源码行热点。定位职责：先按 aggregate 指标选 compute/memory/latency/occupancy/mixed/unclear 方向，再用 top source line 选具体修改入口；top line 的 instruction/category 与主瓶颈一致时提升定位置信度，不一致时保留为定位线索、不改变主瓶颈分类；源码行归因不得替代 aggregate 指标作为 bound 分类依据。LLM 诊断遇到源码行归因小节时必须在推理链中使用 top source line、coverage、top instruction 及其是否支持 aggregate bound；coverage 低、unmapped/unmodeled 占比高或 top line 与 bound 不一致时必须写 confidence boundary。数据边界：N/A 不得当 0（缺失 profiler 时 duty/IPC/cache/Roofline 等写不可用或边界，不伪装可用）；occupancy 字段为 0 写不可用/矛盾而非低占用；原子 trace 的固定小时长（源文档记 dur=4）是 issue-slot 占位不是执行延迟；多次 replay 放大 wall
    time（源文档经验 10–100×，非实测）；当前产物只有有限事件时间线代理与 aggregate balance，不支持完整硬件计数器采样/逐执行单元时间线；global coalescing 质量与完整占用率分解无额外证据时不可下结论；heuristic bound 与 formula-based Roofline 分开解释，低 coverage 或不一致时降级置信度。
gaps: []
---
## 直接结论

- 报告分为三层：Evidence 只引用当前 artifacts 可支撑的数值，Inference 说明机制、反例与风险，最后收敛到一个 `Next Concrete Edit`；缺数据写边界、不补造指标，N/A 不当 0。
- 完整交付需基础产物与质量门通过，并追加第 9 章 LLM follow-up 诊断：四个顶层 heading、每个 `#### Diagnosis` 自带独立 6 项 Reasoning Chain，start/end marker 幂等替换；generated usecase 诊断中“只写与其他 usecase 对比/作为 regression guard/验证目标不算完整”的限制不泛化到父报告 scope/audit 诊断。
- 源码行归因是 modeled attribution，不是 wall-clock；父报告负责 scope/audit，单 case 决策看 generated usecase 报告。需要核对平台字段/阈值时跳转 [c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)，需要按错误码排错时跳转 [trace-report-troubleshooting](../runbooks/trace-report-troubleshooting.md)。

## 证据、推断与行动三层分离

本卡只记录与厂商/平台无关的报告方法学；具体字段、阈值、命令与错误码在各自平台卡中维护（见文末相关卡）。

**权威状态来源**：工作流必须以结构化状态输出为准，而不是记忆或示例命令——`workflow_state` 决定采集、诊断、收尾、同步、完成或失败处理；`required_next_command` 覆盖记忆中或示例中的命令；`artifact_location` 与 `local_sync_pending` 标识证据位置；错误码/原因码用于选择精确排障章节。

**三层分离**：

| 层 | 内容 | 规则 |
|---|---|---|
| 证据（Evidence） | 具体 metric/value/source/interpretation 表 | 只写当前 artifacts 可支撑的数值；缺失数据写成边界，不得补造指标；原始证据需可追溯到产物 |
| 推断（Inference Chain） | Measured → mechanism → why other hypotheses weaker → risk | 明确排除至少一个可信替代假设；区分证据与推断 |
| 行动（Next Concrete Edit） | File / Change / Validation / Expected metric movement | 收敛到**一处**具体修改，而非互不相关的可能性清单 |

**证据门禁**：

- 必需原始产物、解析 JSON/Markdown 与基础 `REPORT_<tag>.md` 必须存在。
- 周期级硬件 trace 必须可解析、`traceEvents` 非空，且至少包含一种受支持的硬件事件类别；仅有 metadata 或 wave 起止 token 不算有效。
- `collection_manifest.json.invalid_required` 必须为空；`missing_required` 非空同样阻断。
- 仅当策略明确要求时强制硬件采样 profiler；策略允许的自动恢复可把 `true` 放宽为 `false`，**绝不能静默把 `false` 收紧为 `true`**。
- 启用源码行归因后，其输出成为必需项，并要求采集前准备 lineinfo 输入。
- 单 kernel 结论应设置 kernel 筛选；多 usecase 时父报告是审计/范围证据，不是单用例优化决策；父级源码延迟属于聚合归因。
- 恢复：最多三次恢复尝试；小工作组无事件时从有效 launch 证据推导工作组数量，并让恢复尝试服从同一绝对截止时间。优先依据报告与关键指标诊断，仅在证据缺失或冲突时打开完整指标或原始日志。

**启发式规则的边界**：自动诊断规则只是可能问题的子集；规则未触发只代表阈值未命中，不等于没有瓶颈。profiler 不可用时，相关维度只能写“不可确认/边界”，不得当作 0 或补造；占用类字段为 0 或互相矛盾时按不可用处理，不得据此给出降低资源的结论。heuristic bound 分类与 formula-based Roofline 解释分开，低 coverage 或信号不一致时降级置信度。

## 报告产物与质量门

报告质量门按开关组合执行子检查，核心对象：

| 检查 | 要求 |
|---|---|
| 基础文件 | `REPORT_<tag>.md`、`analysis/metrics_all_<tag>.json`、`analysis/metrics_key_<tag>.json`、`analysis/digest_<tag>.md` 存在且非空 |
| metrics_all | 必须是 JSON object |
| collection_manifest | `artifacts/collection_manifest.json` 必须是 JSON object；`missing_required` 与 `invalid_required` 都必须为空 |
| per-usecase profiler 引用 | 若 manifest 声明 profiler 引用 scope 为 `per-usecase-ref`，profiler 引用字段中的 `dumped` 与 `txt_json` 都必须存在、非空、可解析为 JSON object（相对路径相对 artifacts 目录） |
| 硬件 trace 有效性 | 可解析、`traceEvents` 非空、至少一种受支持的硬件事件类别（实现维护类别集合）；只有 metadata/wave token 判无效 |
| 单 kernel 筛选 scope | `metrics_all` 的作用域字段中目标 kernel 名不得为空；报告必须含性能范围声明、目标 kernel 行与 `Scope note:` 标记 |
| 源码行归因（启用时） | `analysis` 下源码归因的 md/csv/json 三件存在；`metrics_all.source_latency.available` 为真、coverage 为 object、`raw_modeled_cycles > 0`；报告含源码行归因小节标题、`Coverage:`、`Actionability:`、modeled attribution 免责声明、top-line 标记与三个产物文件名；无 attributed source lines 时必须明确写 `no source lines were attributed`，有则必须含 `Top instruction` 摘要 |
| LLM follow-up（开启时） | 报告含完整 marker 与合法第 9 章结构，且逐个校验 generated usecase 报告（见下节） |

任一不满足即阻断高置信交付；缺 LLM 第 9 章时正确动作是补诊断并走统一收尾入口，**不要重采**；缺原始产物或产物 scope 不匹配才回到采集阶段。质量门结果应写入第 9 章的 `Quality Gate Result`，明确 PASS/FAIL 与边界。

## LLM follow-up 诊断结构、marker 与幂等替换

### 最小结构

统一收尾入口会自动生成外层 `## 9. LLM Follow-up Diagnosis` 标题和 marker：

```html
<!-- trace-report:llm-follow-up-diagnosis:start -->
...
<!-- trace-report:llm-follow-up-diagnosis:end -->
```

诊断文件正文从 `###` 小节开始，至少包含四个顶层 heading（整行精确匹配）：

- `### Summary`
- `### Quality Gate Result`
- `### Final Diagnosis`
- `### Validation Plan`

`### Final Diagnosis` 下至少一个 `#### Diagnosis ...` 块；**每个诊断块必须有自己的 `#### Reasoning Chain`**（一个全局 reasoning chain 不够）。每个链必须覆盖六项（大小写不敏感子串匹配）：

1. Measured evidence（或 `Measured:`）
2. Mechanism
3. Counter-evidence / weaker hypotheses（至少命中 counter-evidence 或 weaker hypotheses）
4. Confidence boundary
5. Edit rationale
6. Validation expectation

最小模板：

```markdown
### Summary

<one-paragraph run/result summary>

### Quality Gate Result

<PASS/FAIL with explicit boundaries>

### Final Diagnosis

#### Diagnosis 1: <evidence-backed claim>

#### Reasoning Chain

- Measured evidence: ...
- Mechanism: ...
- Counter-evidence / weaker hypotheses: ...
- Confidence boundary: ...
- Edit rationale: ...
- Validation expectation: ...

### Validation Plan

<same-shape rerun and metric movement expectations>
```

### 写入与幂等替换（report_append）

1. 内容 strip 后不能为空。
2. 先校验四个必需 heading 与每个 `#### Diagnosis` 块各自独立的 `#### Reasoning Chain` 六项，再确认报告存在。
3. 报告中 start/end marker **只出现一个** → 报 incomplete，不写入。
4. 两者都存在 → 从 start marker 往前最近的 `## 9. LLM Follow-up Diagnosis` 标题（找不到则从 start marker）起，到 end marker 结束的范围，整段替换为规范化后的新章节（保留外层标题与 marker，避免重复章节）。
5. 两者都不存在 → 追加到报告末尾。
6. `report_check` 校验 marker 完整（end > start）并验证 marker 内结构。

### 失败边界

- 缺 marker 表示当前只是基础报告，不是最终交付：不得重采，应按诊断文件最小结构补诊断后走统一收尾入口。
- 质量门失败（trace 无效、profiler 与指令分布大幅矛盾、Next Concrete Edit 与 kernel 类型不匹配或证据不足）时，**不得追加高置信诊断**；但仍必须用同一完整结构写至少一个 `#### Diagnosis` 块与 `#### Reasoning Chain`，把 claim 写成低置信/停止结论并列出需重采或补采项，不能省略必需 heading。
- 第 9 章只写相对主报告的增量诊断，不重复完整 Evidence 表、Next Concrete Edit 与 Data Boundaries；必须引用报告、`metrics_all` 或参考文档中的真实字段；缺失数据写成边界，不得补造。

## 单一 Next Concrete Edit 与同 shape 验证

主报告推理与行动结构固定：

**Inference Chain**

1. **Measured**：引用 Evidence 表具体数值。
2. **Likely mechanism**：把指标模式连接到硬件执行机制。
3. **Why other hypotheses are weaker**：明确排除至少一个可信替代假设。
4. **Risk**：说明拟议代码改动可能恶化什么。

**Next Concrete Edit**

| 项 | 要求 |
|---|---|
| `File` | 当前 artifacts 能识别时给 kernel 源文件；不能识别时要求外部提供/确认，不猜路径 |
| `Change` | **一个**具体代码级修改，不列互不相关的可能性清单 |
| `Validation` | 精确复测命令或脚本 |
| `Expected metric movement` | 指标名、方向与目标范围 |

**Kernel 类型门槛**：名称匹配 tensor 路径（如 gemm、matmul、mma、attention、flash_attn、mha、bmm、conv）的报告才可描述基于证据的 tensor 指令路径、tile shape、shared-memory staging 或 padding 诊断；ReLU、elementwise、copy、reduction 等非 tensor kernel 除非已有 shared-memory 访问或复用证据，否则不得建议 tensor/shared-memory staging。

**验证期望**：`Validation Plan` 写同 shape 复测与指标移动期望；多粗粒度信号并存时先选一个可操作且证据充分的方向，同一 shape 复测显示第一信号移动前不要叠加第二项优化。



## 多 usecase / 多 shape：父报告与单 case 报告职责

统一收尾入口读取 `usecases/manifest_<tag>.json.generated_reports`：

- 没有 generated reports → 追加主报告第 9 章并做最终质量门。
- 存在 generated reports → **必须同时**追加主报告 scope 诊断与逐个 usecase 诊断，最后对父 run 做完整质量门；缺主报告诊断也会失败。

**职责分离**：

| 报告 | 第 9 章定位 | 内容 |
|---|---|---|
| 父报告（run-level） | scope / audit 诊断 | 采集完成度、kernel 筛选、usecase 拆分、manifest/generated reports、aggregate 指标边界、最终应查看哪些 usecase 报告；**不得**把父级 aggregate 指标写成某个单 case 的优化或源码结论，不能替代单用例报告给最终优化决策 |
| generated usecase 报告 | 单 case 优化诊断 | 必须至少引用该 usecase 自身 `## 4. Diagnosis` 中一个 `HIGH:` 或 `MEDIUM:` 诊断标题（提取 `### HIGH: <title>` / `### MEDIUM: <title>`，按标题子串大小写不敏感匹配），给出优化方向、置信边界与验证期望 |

**质量门逐项检查**：`generated_reports` 中每个报告必须存在非空、marker 完整、LLM 结构合法，且第 9 章引用自身诊断标题；在 generated usecase 报告的 LLM 诊断语境中，跨 usecase 对比只能作为补充，只写“需要和其他 usecase 对比”“作为 regression guard”或“验证目标”不算完整 usecase LLM 诊断（该限制不泛化到父报告的 scope/audit 诊断）。缺失/不合格时提示按统一收尾入口补齐父级 scope 诊断与每个 usecase 诊断后重跑（**不重采**）；兼容的单 usecase 追加入口不代表完整工作流。

**证据边界**：

- 父级有源码行归因而子报告只有 aggregate 时，只能写成 aggregate hint；只有 per-usecase 源码行归因产物才能作为单 case 的源码行 edit target。
- usecase 编号与 occurrence 编号都是 0-based 但概念不同，映射以 manifest/index/report 的 `Usecase mapping` 为准，不能凭编号相同推断。
- 目录中遗留旧 `usecase_*` 不代表本次有效输出，以最新 manifest 的 `generated_reports` 为准。
- 父报告保留为 run-level scope/audit artifact。

## 归因边界：modeled attribution、N/A、issue-slot 与 replay

### 源码行归因（modeled attribution）

- 它是“周期 trace + 汇编映射”的 **modeled attribution**，**不是完整 wall-clock stall share**；不支持完整 per-PC stall hotspot 或逐 warp stall reason。
- `% total` = 该源码行 mapped modeled cycles / **全部 modeled cycles**（保守的全局占比）。
- `% mapped` = 该源码行 mapped modeled cycles / **成功映射到源码行的 modeled cycles**（适合看已解释源码行之间相对排序，但排除未映射部分，数值容易偏高）。
- 报表必须输出 modeled events/cycles、trace 的 `line/code` 覆盖、lineinfo 指令覆盖、mapped events/cycles、mapping modes、unmapped reasons 与未建模类别；coverage 低时只能低置信归因。
- 不得从低 coverage、未映射或未建模事件编造源码行热点；缺少源码映射输入时不编造。
- **定位职责**：先按 aggregate 指标选择 compute / memory / latency / occupancy / mixed / unclear 方向，再用 top source line 选最具体修改入口；top line 的 instruction/category 与主瓶颈一致时提升定位置信度；不一致时保留为定位线索、**不改变主瓶颈分类**。源码行归因不得替代 aggregate 指标作为 bound 分类依据。
- LLM 诊断若基础报告含源码行归因小节，必须在推理链中使用 top source line、coverage、top instruction 及其是否支持 aggregate bound；coverage 低、unmapped/unmodeled 占比高或 top line 与 bound 不一致时必须写 confidence boundary；可引用 top modeled instruction 作为源码行证据，但不得改写为 wall-clock 占比或完整 per-PC stall 指标。

### 数据边界与易误读口径

- **N/A 不得当 0**：缺失 profiler 时，duty、IPC、cache、bank conflict、Roofline 等维度写不可用/边界，不得伪装可用或用 0 参与排序。占用类字段为 0 或互相矛盾时同样按不可用/矛盾处理，而非“低占用”结论。
- **issue-slot 时长不是执行延迟**：原子 trace 中固定小时长（源文档记 `dur=4`）是 issue-slot 占位，不是真实执行周期；真实延迟需来自硬件 counter 采样。不得把 trace 里的固定 `dur` 当执行延迟做瓶颈判断。
- **replay 放大 wall time**：采样 profiler 可能通过多次 replay 采集 counter batch，运行时间显著大于正常执行（源文档经验值 10–100×，属 doc 级经验、非实测）；不得据此判断 kernel 退化或比较正常延迟；遇 profiler 下 crash/异常，先在无 profiler 下验证正确性（源文档建议多次运行确认稳定）并减少 replay。
- **有限代理**：当前产物只有有限事件时间线代理与 aggregate balance，不支持完整硬件计数器采样/逐执行单元时间线；global coalescing 质量与完整占用率分解无额外证据时不可下结论。
- **分类分开**：heuristic bound 分类与 formula-based Roofline 解释分开；低 coverage 或不一致时降级置信度。

## 相关卡

**何时跳转**：当你要把通用质量门/LLM 诊断契约落到具体 C500 字段或排查构建失败时，先看 [c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md) 与 [trace-report-troubleshooting](../runbooks/trace-report-troubleshooting.md)；其余相关主题见下方。

- 平台 profiler 指标与文档冲突：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
- source-latency 严格路径与覆盖阈值：[trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)
- kernel filter 与 usecase 拆分：[trace-report-kernel-filter-and-usecase-split](../../../metax/maca/guides/trace-report-kernel-filter-and-usecase-split.md)
- trace-report 排错与错误码：[trace-report-troubleshooting](../runbooks/trace-report-troubleshooting.md)
- pydpg bulk：[cycle-trace-pydpg-bulk](../../../metax/maca/guides/cycle-trace-pydpg-bulk.md)
- 工具链入口：[profiling-toolchain](profiling-toolchain.md)
- 瓶颈分诊：[profiling-bottleneck-triage](../runbooks/profiling-bottleneck-triage.md)
- 服务侧指标地图：[gpu-kernel-metrics](../../../inference/shared/concepts/observability/gpu-kernel-metrics.md)、[diagnosis-maps](../../../inference/shared/concepts/observability/diagnosis-maps.md)
- Roofline 与算术强度：[roofline-and-arithmetic-intensity](../../../inference/shared/concepts/roofline-and-arithmetic-intensity.md)
