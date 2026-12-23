---
type: Runbook
title: C500 profiling 分诊入口：REPORT / bound.primary 分类、优先级与自动 diagnose 边界
description: 从 trace-report 产出收敛到单一 Next Concrete Edit 的前门分诊入口：先读 REPORT_<tag>.md 与 metrics_key，按 bound.primary（compute/memory/latency/occupancy/mixed/unclear）与 c500-heuristic 信号检查；给出六维度/诊断 playbook A–H/Tensor gate/source-line overlay/多 usecase 专题卡入口、优先级 F→A→C→D→B→E→G→H、自动 diagnose() 7 类 finding、三处文档-代码冲突、TENSOR_PATH_KERNEL_TOKENS gate、N/A 与 0 值边界与同 shape 收敛复测。
tags:
- task.debugging
- task.optimization
- task.validation
- topic.performance
- topic.tooling
- topic.debugging
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: playbook-intro
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L11-L18
- key: template-report
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/07-report-template.md#L105-L264
- key: names-bound
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/05-c500-metric-names.md#L196-L252
- key: dims-bound
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L242-L271
- key: skill-contract
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/SKILL.md#L41-L54
- key: playbook-tail
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L159-L185
- key: dims-all
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L11-L271
- key: metrics-diagnose
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L564-L635
- key: metrics-bound-signals
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L428-L457
- key: metrics-bound-code
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L369-L543
- key: playbook-all
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L1-L191
aliases:
- profiling-bottleneck-triage
- C500 profiling 分诊
- bound.primary 分诊
- trace-report 分诊
- Next Concrete Edit
platforms:
- c500
symptoms:
- trace-report 报告已生成，但 bound.primary 为 mixed/unclear、多个模式并列或不知道先改哪一项
- 同一份 REPORT 有多个 A–H 候选信号，需要用优先级、排除条件与证据边界收敛到单个 edit
- 报告缺少 mcProfiler、source-latency 或 per-usecase 时，需要判断哪些结论仍可用、哪些只能写 N/A 边界
- 多 usecase/multi-occurrence 下父报告与 generated usecase 报告的优化决策归属不清
steps:
- 先读 REPORT_<tag>.md 的 Headline/Evidence/3.x 各行与 metrics_key_<tag>.json；确认 bound.method=c500-heuristic、bound.mode、bound.primary、signals、evidence、rationale 与 collection_scope。
- 按 [C500 profiling 六维度](../guides/c500-profiling-six-dimensions.md) 逐项核对 D1–D6 并记录不可用边界；按 [诊断 playbook A–H](../guides/c500-profiling-playbook-ah.md) 匹配触发与排除条件，结合优先级 F→A→C→D→B→E→G→H 选一个最可行动模式。
- 按 TENSOR_PATH_KERNEL_TOKENS 判断 kernel 类型（见 [Tensor gate](../guides/trace-report-tensor-gate-and-next-edit.md)）；非 tensor 不得仅凭 0 occupancy 降资源，也不得无 shared/复用证据时建议 MMA/WSM staging。
- 若 source_latency.available=true，按 [source-line overlay](../guides/profiling-source-line-overlay.md) 先看 coverage/actionability 再看 top line；只有 top line 与 aggregate bound 一致时才提升定位置信度。
- 多 usecase 时按 [多 usecase 决策边界](../guides/trace-report-usecase-decision-routing.md) 把优化决策与源码行 edit target 落到 generated usecase 报告；只输出一个 Next Concrete Edit 并写明同 shape 重跑/指标移动。
exit_criteria:
- 已从 REPORT/metrics_key 与六维度证据收敛到单一 Next Concrete Edit，且在报告中写明对应 bound/模式、触发证据、排除的替代假设、置信边界与期望指标方向。
- 若 evidence 不足（bound unclear/mixed 无进一步区分、缺 mcProfiler/source-latency、quality gate 失败），已明确写低置信/停止原因与需补采项，而不是强行给高置信 edit。
- 自动 diagnose 与人工 playbook 的差异已说明：没有把 06 C/F/G/H 或 is_issue_stall_signal 误报为脚本自动 finding。
rollback: 每次只应用一个 edit；若同 shape 复测未出现期望指标移动或引发其它 bound 信号恶化，回退该单一改动到上一基线 run 目录（保留 REPORT 与 artifacts 供对比），不叠加第二个优化再归因。
claims:
- id: bound-entry-and-convergence
  kind: doc
  section: 入口：REPORT、bound 与单点收敛
  scope:
    platforms:
    - c500
  evidence:
  - playbook-intro
  - template-report
  - names-bound
  - dims-bound
  - skill-contract
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L11-L18
  note: 分诊入口顺序：先读 REPORT_<tag>.md 与 metrics_key_<tag>.json，依赖 `bound.type`/`bound.primary`/`bound.evidence`/`bound.rationale`；`bound.primary==mixed` 表示多个 coarse 信号并列，不能压成单一 bound；`unclear` 表示阈值未识别明确 bound；再按 06 模式检查具体指标；每次报告只收敛到**一个** Next Concrete Edit；修改后用同 shape 重新采集并对比 REPORT/key JSON。`bound.method` 固定 c500-heuristic（不同于公式化 Roofline），coarse 输出 compute/memory/latency/occupancy/mixed/unclear，detailed 输出复合标签。报告 Headline 必须含 Bottleneck class、Primary、Confidence（render.confidence 启发式）、Dominant signal、One-line read；Next Concrete Edit 含 File、Change、Validation、Expected metric movement 与 kernel-type gate。Confidence 由支持项计数：>=3 High、>=2 Medium、否则 Low（支持项：mte_pct>30 或 ap_mte_duty>15、shared_efficiency<80、conflict>0.5、0<effective<25、l2c_hit>90 且 gvm<15；带可用性保护）。
- id: priority-and-boundaries
  kind: doc
  section: 优先级、数据边界与停止条件
  scope:
    platforms:
    - c500
  evidence:
  - playbook-tail
  - dims-bound
  - names-bound
  - dims-all
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L159-L185
  note: 优先级表（按实现收益与代价）：1 Private memory / spill pressure（F）→ 2 WSM bank conflict（A）→ 3 Memory traffic / latency pressure（C）→ 4 Tensor path underuse / vector compute bound（D）→ 5 Low occupancy / launch bound（B）→ 6 Pipeline bubble / latency（E）→ 7 Tail effect / workload imbalance（G）→ 8 Roofline mismatch（H）；多个模式并列时结合该优先级、实现代价与证据支撑度收敛。数据边界：默认三工具 artifacts 不提供 source-line attribution，存在有效 source-latency summary 才支持 CycleTrace/asm modeled source-line attribution 与 top modeled instruction，不支持完整 per-PC stall hotspot；无完整 PM-sampling/per-AP 时间线，只能用 span/WIF quartiles/gvm_600cy_peak/DPC compute cycles/achieved-dispatched waves；无 sector/request 或 useful-bytes/sector，不能证明 global coalescing 质量；effective_occupancy 仅 mtreg/shared，streg 需编译/汇编；effective==0 不是低 occupancy 结论；gvm_600cy_peak 是压力代理。停止条件：bound=unclear/mixed 且没有可区分的额外证据时用 unclear/mixed 并写边界，不强行给高置信单因；缺 mcProfiler 时 duty/IPC/cache/bank/Roofline 标 N/A；证据不支持的 A–H 模式不得套用。
- id: auto-vs-manual-conflicts
  kind: code
  section: 自动 diagnose 子集与文档-代码冲突
  scope:
    platforms:
    - c500
  evidence:
  - metrics-diagnose
  - metrics-bound-signals
  - metrics-bound-code
  - names-bound
  - playbook-all
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L564-L635
  note: 自动 diagnose() 仅产出 7 类 finding：Tensor core underuse (high)、Tensor core underuse cannot be confirmed (info)、Shared memory bank conflict pressure (high)、Low launch occupancy bound (medium)、Occupancy fields unavailable or inconsistent (info)、Pipeline bubble signal (medium)、No high-confidence rule fired (info)；对应 A/B/D/E + 不可用 + 无规则，**C/F/G/H 没有自动 finding**。代码 finding 顺序与 06 优先级表不同（优先级表从 F 开始）。`is_issue_stall_signal`（top_isu_stall_pct>50）只进 rationale，不进 coarse signals/bound。文档-代码冲突（代码为准）：C2 05 阈值清单未列 `ap_mma_duty_pct>=30` 的 compute 信号，但 metrics.py:455-457 计入 compute 且 detailed 可产 mma/tensor-compute-bound；C3 05:218 写 memory pressure 不成立时 nop_pct>10 或 real_ipc<10，代码 451-453 仅给 real_ipc<10 加 ¬memory_pressure 门控，nop_pct>10 不被门控；C1 effective_occupancy 代码取非零最小，文档写两者较低值。不要把 playbook 写成“脚本会自动报 A–H”，人工分诊需按 06 模式逐项核对并说明证据来源。
gaps: []
---
## 直接结论

- 先读 `REPORT_<tag>.md` 与 `metrics_key_<tag>.json`，看 `bound.primary`（`compute/memory/latency/occupancy/mixed/unclear`）与 `bound.evidence`/`rationale`；`mixed` 表示多个 coarse 信号并列，`unclear` 表示阈值未识别明确 bound，不能强行压成单一 bound。
- 阈值是 `c500-heuristic` 经验参数，不是 C500 实测校准；`effective_occupancy==0` 或缺少 profiler 时按不可用边界处理，不能写成低占用或强结论。
- 自动 `diagnose()` 只产出 7 类 finding，人工 playbook A–H 中 C/F/G/H 没有自动 finding，不能把 playbook 当作脚本会自动报告；三处文档-代码冲突以代码为准。
- 每次报告只收敛到**一个** Next Concrete Edit；修改后用同 shape 重新采集并对比 REPORT/key JSON。六维度字段/阈值、A–H 手册、Tensor gate、source-line overlay、多 usecase 归属已拆到下方专题卡。

## 入口：REPORT、bound 与单点收敛

拿到 trace-report 产物后，按以下顺序进入分诊（`06-diagnosis-playbook` 使用顺序）：

1. 读 `REPORT_<tag>.md` 与 `analysis/metrics_key_<tag>.json`；看 `bound.type`、`bound.primary`、`bound.evidence`、`bound.rationale` 与 `collection_scope`。
   - `bound.primary == mixed`：多个 coarse 信号并列，不要把报告压成单一 bound。
   - `bound.primary == unclear`：当前阈值没有识别到明确 bound，先保留边界。
2. 按六维度检查具体字段（见 [C500 profiling 六维度](../guides/c500-profiling-six-dimensions.md)）。
3. 每次报告只收敛到**一个** Next Concrete Edit。
4. 修改后用同 shape 重新采集，对比 `REPORT_<tag>.md` 与关键 JSON 指标。

`bound.method` 固定为 `c500-heuristic`（硬件症状启发式分类，不是公式化 Roofline bound）。`bound.mode`：`coarse` 输出 `compute/memory/latency/occupancy/mixed/unclear`；`detailed` 保留 C500 复合标签（如 `mte/vector-compute-bound + shared-memory-bank-conflict + low-occupancy`）。

- 报告 Headline：Bottleneck class、Primary、Roofline bound（独立行）、Confidence、Dominant signal、One-line read。
- Confidence 由 `render.confidence` 支持项计数：`>=3 → High`、`>=2 → Medium`、否则 `Low`；支持项为 `mte_pct>30` 或 `ap_mte_duty_pct>15`、`shared_memory_efficiency_pct<80`、`avg_conflict_cycles_per_inst>0.5`、`0<effective_occupancy_pct<25`、`l2c_hit_rate_pct>90 且 cycle_gvm_pct<15`（每项先检查 profiler 字段可用性）。
- Next Concrete Edit 必须包含：File、Change（单一代码级修改）、Validation（同 shape 重跑命令/脚本）、Expected metric movement（指标名、方向、目标范围）、Kernel-type gate 判断。File 在无 source-latency 时写“需外部提供/确认”，不要编造源码行号。

## 分诊专题卡导航

| 问题 / 细节 | 直达专题卡 |
|---|---|
| 六维度 D1–D6 字段、阈值与不可用边界（Occupancy/指令分布/SOL/Memory/WSM/Roofline） | [C500 profiling 六维度](../guides/c500-profiling-six-dimensions.md) |
| A–H 诊断手册的触发、排除与优先修改（WSM bank conflict、low occupancy、memory、tensor underuse、pipeline bubble、PM spill、tail、Roofline mismatch） | [C500 诊断 playbook A–H](../guides/c500-profiling-playbook-ah.md) |
| `TENSOR_PATH_KERNEL_TOKENS`、非 tensor 限制、`render.next_edit_lines` 生成单一 edit | [trace-report Tensor gate 与 Next Concrete Edit](../guides/trace-report-tensor-gate-and-next-edit.md) |
| source-latency overlay：coverage、`% total`/`% mapped`、top modeled instruction 与 aggregate bound 一致性 | [source-line attribution overlay](../guides/profiling-source-line-overlay.md) |
| 多 usecase：父报告 scope/audit 与 generated usecase 报告决策归属、per-usecase source-latency | [多 usecase 报告决策](../guides/trace-report-usecase-decision-routing.md) |
| 字段来源、公式、阈值与文档-代码冲突 | [c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md) |
| 单 kernel 过滤、per-kernel occurrence 与 usecase 拆分 | [trace-report-kernel-filter-and-usecase-split](../../../metax/maca/guides/trace-report-kernel-filter-and-usecase-split.md) |

## 优先级、数据边界与停止条件

| 优先级 | 模式（06 表） |
|---:|---|
| 1 | Private memory / spill pressure（F） |
| 2 | WSM bank conflict（A） |
| 3 | Memory traffic / latency pressure（C） |
| 4 | Tensor path underuse / vector compute bound（D） |
| 5 | Low occupancy / launch bound（B） |
| 6 | Pipeline bubble / latency（E） |
| 7 | Tail effect / workload imbalance（G） |
| 8 | Roofline mismatch（H） |

- 多个模式并列时按该优先级、实现代价与当前证据支撑度收敛；优先选择实现简单、改动小的方向。
- 数据边界（必须写进报告/结论）：
  - 默认三工具 artifacts 不提供 source-line attribution；存在有效 source-latency summary 时才支持 CycleTrace/asm modeled source-line attribution 与 top modeled instruction，不支持完整 per-PC stall hotspot。
  - 无完整 PM-sampling/per-AP timeline；只能用 CycleTrace span、WIF quartiles、GVM 600-cycle peak、DPC compute cycles、achieved/dispatched waves 做有限事件时间线与 aggregate balance proxy。
  - 无 sectors/request 或 useful-bytes/sector，不能证明 global coalescing 质量。
  - `effective_occupancy_pct` 只由 mtreg/shared-memory 计算；streg 需编译/汇编；`==0` 不是低 occupancy 结论。
  - GVM 600-cycle peak 是压力代理，不是精确 buffer occupancy。
- 停止条件：`bound.primary` 为 `unclear`/`mixed` 且没有可区分的额外证据时写边界；缺 mcProfiler 时 duty/IPC/cache/bank/Roofline 一律 N/A；证据不支持的 A–H 模式不得套用；报告 quality gate 失败/缺失产物时不给高置信诊断。

## 自动 diagnose 子集与文档-代码冲突

`metrics.diagnose()` 实际只产出 7 类 finding（按顺序）：

1. `high: Tensor core underuse`（D 的一个子条件）
2. `info: Tensor core underuse cannot be confirmed`
3. `high: Shared memory bank conflict pressure`（A）
4. `medium: Low launch occupancy bound`（B）
5. `info: Occupancy fields unavailable or inconsistent`
6. `medium: Pipeline bubble signal`（E）
7. `info: No high-confidence rule fired`

**关键差异**：06 的 **C、F、G、H 没有自动 finding**；自动规则只是启发式子集，且代码 finding 顺序与 06 优先级表（F→A→C→D→B→E→G→H）不同；`is_issue_stall_signal`（`top_isu_stall_pct>50`）只写 rationale，不进入 coarse signals/bound。不要把 playbook 描述成“脚本会自动报 A–H”。

文档-代码冲突（以代码为准，报告需显式说明）：

- **C1** `effective_occupancy_pct`：`05:46` 与报告文案写“取两者较低值”，代码 `parsers.py:169` 取非零最小值（其中一个为 0 时结果不同）。
- **C2** `ap_mma_duty_pct >= 30`：`05:209-220` 阈值清单遗漏，代码 `metrics.py:455-457` 计入 compute 信号，detailed 可产 `mma/tensor-compute-bound`。
- **C3** `latency_signal` 门控：`05:218` 写“memory pressure 不成立时 nop_pct>10 或 real_ipc<10”，代码 `metrics.py:451-453` 只对 `real_ipc<10` 加 `not is_memory_pressure`；`nop_pct>10` 不受门控。

## 相关卡

**何时跳转**：当你要复核某个 bound/diagnose 阈值来自哪段代码或是否有文档冲突时，跳到 [c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)；当告警来自多 usecase 混合数据时跳到 [trace-report-kernel-filter-and-usecase-split](../../../metax/maca/guides/trace-report-kernel-filter-and-usecase-split.md)。其余相关主题见下方。

- 指标字段/公式/阈值字典：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
- 工具链与采集：[profiling-toolchain](../guides/profiling-toolchain.md)
- 指标解释方法论：[roofline-and-metric-interpretation](../guides/roofline-and-metric-interpretation.md)
- 报告证据契约：[profiling-report-evidence-contract](../guides/profiling-report-evidence-contract.md)
- 错误码排错：[trace-report-troubleshooting](trace-report-troubleshooting.md)
- 单 kernel/usecase 拆分：[trace-report-kernel-filter-and-usecase-split](../../../metax/maca/guides/trace-report-kernel-filter-and-usecase-split.md)
- source-latency 契约：[trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)
- 已有瓶颈 runbook：[compute-bound](compute-bound.md)、[memory-bound](memory-bound.md)、[pipeline-stalls](pipeline-stalls.md)、[launch-bound](launch-bound.md)、[low-occupancy](low-occupancy.md)、[wave-tail](wave-tail.md)、[shared-memory-pressure](shared-memory-pressure.md)、[register-pressure](register-pressure.md)、[atomic-contention](atomic-contention.md)
- 服务侧诊断地图：[diagnosis-maps](../../../inference/shared/concepts/observability/diagnosis-maps.md)、[gpu-kernel-metrics](../../../inference/shared/concepts/observability/gpu-kernel-metrics.md)
- 通用 Roofline 概念：[roofline-and-arithmetic-intensity](../../../inference/shared/concepts/roofline-and-arithmetic-intensity.md)
