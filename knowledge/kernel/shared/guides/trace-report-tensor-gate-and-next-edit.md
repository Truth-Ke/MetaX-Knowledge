---
type: Guide
title: trace-report Tensor gate 与 Next Concrete Edit：TENSOR_PATH_KERNEL_TOKENS、非 tensor 限制与 kernel-type gate
description: trace-report 报告与 Next Concrete Edit 的 kernel 类型 gate：TENSOR_PATH_KERNEL_TOKENS（gemm/matmul/mma/attention/flash_attn/mha/bmm/conv）、expects_tensor_path、非 tensor 不能建议 MMA/WSM staging 或降资源的条件、has_shared_memory/has_wsm_activity、render.next_edit_lines 按 bound.primary 生成单一 edit 与 Validation/Expected metric movement。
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
- key: utils-tensor
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/utils.py#L10-L19
- key: utils-wsm
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/utils.py#L128-L163
- key: render-next-edit
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/render.py#L663-L743
- key: skill-boundary
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/SKILL.md#L46-L54
- key: template-report
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/07-report-template.md#L105-L264
aliases:
- TENSOR_PATH_KERNEL_TOKENS
- expects_tensor_path
- tensor gate
- render.next_edit_lines
- kernel-type gate
platforms:
- c500
claims:
- id: tensor-gate-and-edit
  kind: code
  section: Tensor gate 与非 tensor 限制
  scope:
    platforms:
    - c500
  evidence:
  - utils-tensor
  - utils-wsm
  - render-next-edit
  - skill-boundary
  - template-report
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/utils.py#L10-L19
  note: TENSOR_PATH_KERNEL_TOKENS = ("gemm","matmul","mma","attention","flash_attn","mha","bmm","conv")；expects_tensor_path 对 kernel 名小写后做子串匹配。报告/Next Concrete Edit 必须先用该 gate 判断 kernel 类型：tensor 路径可基于证据描述 MMA 指令路径、tile shape、WSM staging 或 padding 诊断方向；非 tensor（ReLU/elementwise/copy/reduction 等）默认不能建议 MMA 或 WSM staging，除非已有 shared-memory 访问或数据复用证据（has_shared_memory=static/dynamic shared>0 或 shared_memory_occupancy_pct>0；has_wsm_activity 另含 cycle.bsm/bsm_pct 或 shared load/store inst>0）。`has_bank_conflict_signal = conflict>0.5 或 (has_wsm_activity 且 0<shared_efficiency<80)`。render.next_edit_lines 按 bound.primary 生成单一 edit：memory→tensor 走 tile 复用/减少重复 global/受控 WSM staging，非 tensor 走减少冗余读写/连续向量化/融合；latency→重排 load-compute/减少同步/增加独立工作；occupancy→tensor 先确认寄存器/WSM tile footprint/tile shape，非 tensor 先调 grid/block 覆盖；compute→若 tensor 且 mma_pct<1/ap_mma_duty<3 先确认是否真的 lower 到 MMA 路径，否则聚焦 SOL/compute-cycle split；mixed/unclear 明确不做强 edit 或先选最高置信可行动诊断。每条 edit 都附 Validation（同 shape 重跑 trace_profile_pipeline.py
    run 并对比相关字段与 REPORT）与 Expected metric movement（指标方向）。
gaps: []
---
## 直接结论

- `TENSOR_PATH_KERNEL_TOKENS = ("gemm","matmul","mma","attention","flash_attn","mha","bmm","conv")`；`expects_tensor_path` 对 kernel 名小写后做子串匹配，这是报告/Next Concrete Edit 的 kernel-type gate。
- tensor 路径可基于证据描述 MMA 指令路径、tile shape、WSM staging、padding 方向；非 tensor（ReLU/elementwise/copy/reduction 等）默认不能建议 MMA 或 WSM staging，除非已有 shared-memory 访问或数据复用证据。
- 非 tensor 不能仅凭 `effective/mtreg/shared_memory_occupancy==0` 建议降低资源；`render.next_edit_lines` 按 `bound.primary` 只生成一个 edit，并附 Validation 与 Expected metric movement。
- 适用范围与依据：C500（MACA）trace-report Tensor gate 与 Next Concrete Edit；依据固定源仓 utils/render 与报告模板实现；属脚本分类/编辑规则，不是硬件实测。

## Tensor gate 与非 tensor 限制

- `TENSOR_PATH_KERNEL_TOKENS = ("gemm", "matmul", "mma", "attention", "flash_attn", "mha", "bmm", "conv")`；`expects_tensor_path(kernel_name)` 对 kernel 名小写后做子串匹配。
- tensor 路径：报告可基于证据描述 MMA 指令路径、tile shape、WSM staging、padding 相关诊断方向。
- 非 tensor（ReLU/elementwise/copy/reduction 等）：默认不能建议 MMA 或 WSM staging，除非已有 shared-memory 访问或数据复用证据（`static/dynamic shared > 0` 或 `shared_memory_occupancy_pct > 0`，或 cycle BSM/shared load/store 指令存在）。
- 非 tensor 不能仅凭 `effective/mtreg/shared_memory_occupancy==0` 建议降低资源。
- `render.next_edit_lines` 按 `bound.primary` 生成单一 edit：memory（tensor 做 tile 复用/减少重复 global/受控 WSM staging；非 tensor 去冗余读写/连续向量化/融合）、latency（重排 load-compute/减少同步/增加独立工作）、occupancy（tensor 先确认寄存器/WSM tile footprint/tile shape；非 tensor 先调 grid/block 覆盖）、compute（tensor 且 mma_pct<1/ap_mma<3 先确认是否 lower 到 MMA 路径，否则聚焦 SOL/compute-cycle split）、mixed/unclear（不做强 edit 或选最高置信可行动项）；每条附 Validation 与 Expected metric movement。

## 相关卡

- 分诊入口与单点收敛：[profiling-bottleneck-triage](../runbooks/profiling-bottleneck-triage.md)
- A–H 诊断手册：[C500 诊断 playbook A–H](c500-profiling-playbook-ah.md)
- source-line overlay：[source-line attribution overlay](profiling-source-line-overlay.md)
- 指标字典与 bound 信号：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
- 报告证据契约：[profiling-report-evidence-contract](profiling-report-evidence-contract.md)
