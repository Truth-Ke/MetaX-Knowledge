---
type: Guide
title: C500 bound 阈值与自动 diagnose：c500-heuristic 信号、7 类 finding 与 C1/C2/C3 文档-代码冲突
description: C500 trace-report bound 分类阈值与自动 diagnose 规则：bound.method=c500-heuristic、coarse compute/memory/latency/occupancy/mixed/unclear、detailed 复合标签、tensor_underuse/mte_path/bank_conflict/low_occupancy/memory_pressure/latency_signal 触发条件、is_issue_stall_signal 只进 rationale、7 类 diagnose finding（Tensor core underuse、bank conflict、low occupancy、pipeline bubble 等）与 C/F/G/H 无自动 finding、C1/C2/C3 文档-代码冲突。
tags:
- task.lookup
- task.validation
- task.optimization
- topic.performance
- topic.tooling
- topic.terminology
status: stable
created_at: '2026-12-22'
updated_at: '2026-12-22'
sources:
- key: metrics-bound
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L369-L543
- key: metric-names-bound
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/05-c500-metric-names.md#L196-L233
- key: dims-bound
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L242-L271
- key: utils-wsm
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/utils.py#L128-L163
- key: metrics-diagnose
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L564-L635
- key: playbook-ah
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L20-L138
- key: playbook-tail
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L159-L185
aliases:
- bound 阈值 c500-heuristic
- C1 C2 C3 文档代码冲突
- metrics.diagnose 7 类 finding
- c500-heuristic
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: thresholds-bound-signals
  kind: code
  section: Bound 分类阈值与文档-代码冲突
  scope:
    platforms:
    - c500
  evidence:
  - metrics-bound
  - metric-names-bound
  - dims-bound
  - utils-wsm
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L369-L543
  note: bound.method 固定 c500-heuristic；mode coarse|detailed；只读稳定聚合计数器并检查 profiler available/字段可用性。信号：tensor_underuse=tensor_expected ∧ cycle_mma_pct<1 ∧ (ap_mma 可用 ∧ ap_mma_duty<3)；mte_path=cycle_mte_pct>30 ∨ (ap_mte 可用 ∧ ap_mte_duty>15)；bank_conflict=has_profiler ∧ has_bank_conflict_signal（avg_conflict_cycles>0.5 或 has_wsm_activity 且 0<shared_efficiency<80；has_wsm_activity=static/dynamic shared>0 或 shared_memory_occupancy_pct>0 或 cycle.bsm>0/bsm_pct>0 或 shared load/store instructions>0）；low_occupancy=0<effective_occupancy<25；memory_pressure=cycle_gvm_pct>25 ∨ (vls_duty>50) ∨ (l2c_duty>50) ∨ (l2c_hit 可用 ∧ 0<l2c_hit<80 ∧ (gvm>10 ∨ vls>10 ∨ l2c>10))；latency_signal=cycle_nop_pct>10 ∨ (real_ipc 可用 ∧ real_ipc<10 ∧ ¬memory_pressure)；is_compute_signal 还包含 (ap_mma 可用 ∧ ap_mma_duty>=30)；is_issue_stall_signal=(top_isu_stall 可用 ∧ top_pct>50) 只进 rationale，不进 coarse signals；is_memory_signal=memory_pressure ∨ bank_conflict。coarse：>1 个 coarse signal→mixed，恰好 1 个→该 signal，0 个→unclear（不默认 compute）。detailed
    复合标签按顺序：tensor_underuse∧mte_path→mte/vector-compute-bound，elif ap_mma>=30→mma/tensor-compute-bound，elif mte_path→mte-compute-bound；再 append shared-memory-bank-conflict、low-occupancy、memory-bandwidth/traffic-pressure、latency/pipeline-bubble；空则 unclear；primary=首个标签。**文档-代码冲突**：C2 05 文档阈值清单未列 ap_mma_duty_pct>=30 的 compute 信号，代码将其计入 compute/detailed；C3 05 文档写“memory pressure 不成立时 nop_pct>10 或 real_ipc<10”，代码仅对 real_ipc<10 加 ¬memory_pressure，nop_pct>10 不受门控；C1 见 mcTracer effective_occupancy 口径差异。
- id: diagnose-rules
  kind: code
  section: 自动 diagnose() 规则子集与 7 类 finding
  scope:
    platforms:
    - c500
  evidence:
  - metrics-diagnose
  - playbook-ah
  - playbook-tail
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L564-L635
  note: diagnose() 只产出 7 种 finding title（按出现顺序）：(1) high "Tensor core underuse"：has_profiler ∧ tensor_expected ∧ ap_mma 可用 ∧ ap_mma_duty<3 ∧ cycle_mma_pct<1，next 要求回查 source/asm 再命名实现修改；(2) info "Tensor core underuse cannot be confirmed"：has_profiler ∧ tensor_expected ∧ mma_pct<1 ∧ ap_mma 不可用；(3) high "Shared memory bank conflict pressure"：has_profiler ∧ has_bank_conflict_signal；(4) medium "Low launch occupancy bound"：0<effective<25，next 对 tensor kernel 查寄存器/WSM tile footprint/tile shape，对非 tensor 先查 grid/block 覆盖并强调 streg 仍需编译/汇编证据；(5) info "Occupancy fields unavailable or inconsistent"：effective==0 且 (mtreg==0 或 smem==0)，tensor/non-tensor 都不得据此降资源；(6) medium "Pipeline bubble signal"：nop_pct>10，next 关联 barrier/load-use distance/IPC；(7) info "No high-confidence rule fired"：以上都未触发。对比 06 诊断手册 A–H：A WSM bank conflict、B low occupancy、C memory traffic/latency、D tensor underuse、E pipeline bubble、F private memory、G tail、H Roofline；其中 **C、F、G、H 没有自动 finding**，自动规则只是启发式子集，且代码 finding 顺序与 06 优先级表
    F→A→C→D→B→E→G→H 不同；不要把 playbook 写成“脚本会自动报这些”。
gaps: []
---
## 直接结论

- `bound.method` 固定 `c500-heuristic`，不是 Roofline bound；coarse 输出 compute/memory/latency/occupancy/mixed/unclear：>1 个 coarse signal→mixed，恰好 1 个→该 signal，0 个→unclear（不默认 compute）。
- 三处文档-代码冲突以代码为准：C1 `effective_occupancy_pct` 取非零最小；C2 `ap_mma_duty_pct>=30` 也计入 compute signal/detailed 标签；C3 `nop_pct>10` 不受 `not is_memory_pressure` 门控（只有 `real_ipc<10` 受限）。
- `diagnose()` 只产出 7 类 finding；C/F/G/H 没有自动 finding，finding 顺序也不同于 06 优先级 F→A→C→D→B→E→G→H；`is_issue_stall_signal`（`top_isu_stall_pct>50`）只进 rationale，不进 coarse signals/bound。
- 适用范围与依据：C500（MACA）bound 阈值与 diagnose 规则；依据固定源仓 metrics.py、05/06 文档；三处文档-代码冲突以代码为准，无实测产物。

## Bound 分类阈值与文档-代码冲突

`bound` 是 `method: c500-heuristic` 的启发式分类，不是 Roofline bound；阈值可从 `metrics.py:533-542` 的 `thresholds` 直接读出：

| 信号 | 触发条件（代码） | 备注 |
|---|---|---|
| `tensor_underuse` | tensor kernel 名 ∧ `cycle_mma_pct<1` ∧ profiler 可用 ∧ ap_mma 可用 ∧ `ap_mma_duty_pct<3` | 非 tensor 不算 |
| `mte_path` | `cycle_mte_pct>30` ∨ (ap_mte 可用 ∧ `ap_mte_duty_pct>15`) | |
| `bank_conflict` | profiler 可用 ∧ ( `avg_conflict_cycles_per_inst>0.5` ∨ (WSM 活动 ∧ `0<shared_memory_efficiency_pct<80`) ) | WSM 活动=static/dynamic shared>0 或 shared_memory_occupancy_pct>0 或 cycle.bsm>0/bsm_pct>0 或 shared load/store inst>0 |
| `low_occupancy` | `0 < effective_occupancy_pct < 25` | `==0` 不触发 |
| `memory_pressure` | `cycle_gvm_pct>25` ∨ `vls_duty_pct>50` ∨ `l2c_duty_pct>50` ∨ (`0<l2c_hit_rate_pct<80` ∧ (`gvm>10` ∨ `vls>10` ∨ `l2c>10`)) | |
| `latency_signal` | `cycle_nop_pct>10` ∨ (`real_ipc<10` ∧ ¬memory_pressure) | 见 C3 |
| compute 额外项 | `ap_mma_duty_pct>=30` 也进入 is_compute_signal | 见 C2 |
| `is_issue_stall_signal` | `top_isu_stall_pct>50` | 只写 rationale，**不进 bound signals/primary** |

- Coarse 输出：触发 >1 个 coarse signal → `mixed`；恰好 1 个 → 该 signal；0 个 → `unclear`（不默认 compute）。`signals` 列触发的 coarse signal；`evidence` 固定保存上述字段值 + `tensor_path_expected`/`wsm_activity`；`rationale` 逐条解释；缺 profiler 时 rationale 带 `[TR-ANA-002] mcProfiler artifacts are missing; profiler duty, IPC, cache, bank-conflict, and Roofline evidence are N/A.`。
- Detailed 标签顺序：`tensor_underuse∧mte_path → mte/vector-compute-bound`；elif `ap_mma_duty>=30 → mma/tensor-compute-bound`；elif `mte_path → mte-compute-bound`；随后按需追加 `shared-memory-bank-conflict`、`low-occupancy`、`memory-bandwidth/traffic-pressure`、`latency/pipeline-bubble`；全无 → `unclear`；`type=" + ".join(labels)`，`primary=labels[0]`。
- **文档-代码冲突（单列，以代码为准）**：
  - **C1** `effective_occupancy_pct`：`05:46` 与报告文案写两者较低值，代码 `parsers.py:169` 取非零最小值（见 [C500 mcTracer 字段与 effective_occupancy_pct](c500-mctracer-fields-and-occupancy.md)）。
  - **C2** `05:209-220` 阈值清单未提 `ap_mma_duty_pct>=30` 的 compute 信号，但 `metrics.py:455-457` 把它计入 compute，并在 detailed 产生 `mma/tensor-compute-bound`。
  - **C3** `05:218` 写“memory pressure 不成立时，`nop_pct>10` 或 `real_ipc<10`”，代码 `metrics.py:451-453` 只把 `real_ipc<10` 与 `not is_memory_pressure` 组合；`nop_pct>10` 在 memory pressure 成立时仍触发 latency_signal。

## 自动 diagnose() 规则子集与 7 类 finding

按 `diagnose()` 实际顺序，只有 7 类 finding：

1. `high: Tensor core underuse` — profiler 可用 ∧ tensor 名 ∧ ap_mma 可用 <3 ∧ `mma_pct<1`；next 要求回查 source/asm 再命名实现修改。
2. `info: Tensor core underuse cannot be confirmed` — profiler 可用 ∧ tensor 名 ∧ `mma_pct<1` ∧ ap_mma 不可用。
3. `high: Shared memory bank conflict pressure` — profiler 可用 ∧ `has_bank_conflict_signal`。
4. `medium: Low launch occupancy bound` — `0<effective_occupancy<25`；tensor kernel 查寄存器/WSM tile footprint/tile shape，非 tensor 先查 grid/block 覆盖，并注明 streg 仍需编译/汇编证据。
5. `info: Occupancy fields unavailable or inconsistent` — `effective==0` 且 (`mtreg==0` 或 `smem==0`)；tensor 与非 tensor 都不得仅凭 0 降资源。
6. `medium: Pipeline bubble signal` — `nop_pct>10`；next 关联 barrier、load-use distance、mcProfiler IPC。
7. `info: No high-confidence rule fired` — 以上都未触发（阈值未识别主导问题，需对比优化版本并查 per-source 行为）。

对照 `06-diagnosis-playbook` 的 A–H：A WSM bank conflict、B low occupancy、C memory traffic/latency、D tensor underuse、E pipeline bubble、F private memory/spill、G tail effect、H Roofline mismatch。**C/F/G/H 没有自动 finding**；自动规则只是子集，且 finding 顺序与 06 优先级表（F→A→C→D→B→E→G→H）不同；不要把 playbook 说成“脚本会自动报这些”。人工分诊见 [profiling-bottleneck-triage](../../../kernel/shared/runbooks/profiling-bottleneck-triage.md) 与 [C500 诊断 playbook A–H](../../../kernel/shared/guides/c500-profiling-playbook-ah.md)。

## 相关卡

- 指标字典入口：[c500-profiler-metrics](c500-profiler-metrics.md)
- 分诊入口：[profiling-bottleneck-triage](../../../kernel/shared/runbooks/profiling-bottleneck-triage.md)
- A–H 手册：[C500 诊断 playbook A–H](../../../kernel/shared/guides/c500-profiling-playbook-ah.md)
- 六维度阈值：[C500 profiling 六维度](../../../kernel/shared/guides/c500-profiling-six-dimensions.md)
- 禁用口径：[c500-profiler-metrics](c500-profiler-metrics.md)
