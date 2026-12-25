---
type: Guide
title: C500 诊断 playbook A–H：WSM bank conflict、low occupancy、memory、tensor、pipeline、PM、tail、Roofline
description: C500 profiling 06 诊断手册 A–H 的触发信号、排除条件与优先修改：A WSM bank conflict、B low occupancy/launch bound、C memory traffic/latency、D tensor path underuse/vector compute bound、E pipeline bubble/latency、F private memory/spill、G tail/imbalance、H Roofline mismatch；含 C500 wave=64/WSM 32 banks、非 tensor 限制与 N/A 边界。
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
- key: playbook-ah
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L20-L138
aliases:
- 诊断 playbook A-H
- diagnosis playbook A-H
- bank conflict playbook
- tensor underuse playbook
- PM spill playbook
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: playbook-ah
  kind: doc
  section: 诊断手册 A–H：触发、排除与优先修改
  scope:
    platforms:
    - c500
  evidence:
  - playbook-ah
  locator: metax_atomic_skills/skills/trace-report/references/06-diagnosis-playbook.md#L20-L138
  note: A WSM bank conflict：触发确认有 shared 访问时 0<efficiency<80-85 或 conflict>0.5；辅助 static/dynamic shared/shared_memory_occupancy_pct 非零、avg_cycles_per_load/store 偏高、BSM share 偏高；机制 C500 wave=64/32 banks；优先 padding、skew/XOR swizzle、调整转置/分块、减少 shared 往返；排除 efficiency≈100% 且 conflict=0，或 efficiency=0 且 conflict=0 时不能单独解释。B Low occupancy：触发 0<effective<25、mtreg 或 shared occupancy 明显低、achieved waves 低/WIF 低；tensor 路径查寄存器/WSM tile footprint/tile shape，非 tensor 先查 grid/block 覆盖/tail/调度达成，只有 mcTracer 或编译器证实资源限制才降寄存器 live range/shared footprint/launch bounds；排除 effective==0、理论 occupancy 高但 WIF/achieved waves 低时先查 grid/tail/不均。C Memory traffic/latency：触发 GLOBAL/gvm_pct 偏高、vls/l2c duty>50、0<l2c_hit<80、DNOC latency/high share 高、DNOC req/global bytes/instructions 高、top ISU stall 为 vls_pipeline_stall；tensor 路径可考虑 tile 局部性/WSM staging/布局重排/减少重复 global；非 tensor 默认连续向量化/合并访存/减少冗余读写/grid-block 覆盖，只有已有 shared 访问或复用证据才引入/调整 WSM；排除 l2c hit 高 + DNOC 高延迟 share 低 + GLOBAL share 不高；ISU 不是 per-warp stall。D Tensor
    underuse：tensor 类 mte 高 mma 低、ap_mte 高 ap_mma 低、mma_cycles_pct 低或 Roofline 远低于 MMA peak、bound=compute 且 evidence 指 MTE/vector；优先查 dtype/tile shape/布局/dispatch/实际指令分布确认是否映射到 MMA；排除非 tensor 类（ReLU/elementwise/copy/reduction）与 MMA duty 高但慢（转查 memory/bank/occupancy）。E Pipeline bubble：nop_pct>10 或 real_ipc<10 且 memory 压力不强、bound=latency；机制同步/load-use/依赖链/并行 wave 不足，NOP 不是真实 stall 周期；优先重排 load/compute、double buffering、减少 barrier、增加独立计算；排除 NOP 高但 IPC/duty 同时高。F PM/spill：private_per_thread>0 或 private_total>0 或 private_kernel_rd/wr 非零；优先减少局部数组/live range、内联小函数、向量类型替代栈数组、调整 launch bounds；排除两处 private 都为 0。G Tail/imbalance：wif_p75/p25>2、dpc imbalance 高、ap_busy_duty 很低但工作量不小；优先 grid 接近 AP 数整数倍、调整 tile 分配、减少尾块差异；排除无 per-AP timeline 只能给 aggregate 判断。H Roofline mismatch：achieved 与理论矛盾、VL1/L2C vs DRAM intensity 差异明显、usage 只部分带宽 roof、peaks 与 achieved 差距大、roofline_bound=under-roof 或 achieved_vs_roof 很低、gap 字段/hint 提示、C500 heuristic bound 与 roofline_bound 不一致须分别解释；优先先看 roofline_bound 所在 region，再用 selected_roof_gap/gap_hint
    选维度，under-roof/低置信/latency_or_efficiency_gap 可用时回 memory/SOL/ISU/bank/occupancy；排除无 mcProfiler roofline 字段。
gaps: []
---
## 直接结论

- A–H 是 C500（MACA）人工诊断手册（依据固定源仓 06-diagnosis-playbook），不是脚本自动 finding 全集：只有指标真实支撑时才使用，证据不足写成风险/边界。
- 每次只收敛一个 edit；优先简单、改动小、证据强的方向。多个模式并列时按 [profiling-bottleneck-triage](../runbooks/profiling-bottleneck-triage.md) 的优先级（F→A→C→D→B→E→G→H）与证据收敛。
- 排除条件与触发条件同等重要：如 `efficiency=0` 且 `conflict=0` 不能判 bank conflict，`effective_occupancy==0` 不能判低 occupancy，非 tensor 不能套 tensor underuse。

## 诊断手册 A–H：触发、排除与优先修改

> 数据来源：`06-diagnosis-playbook` 的可支撑模式；只在 `metrics_all` 真实字段能支撑时使用，否则写成风险/边界。优先选择实现简单、改动小的方向；每次只收敛一个 edit。

### A. WSM bank conflict（优先级 2）
- 触发：确认有 shared 访问时 `0 < shared_memory_efficiency_pct < 80-85`；或 `avg_conflict_cycles_per_inst > 0.5`；辅助：`static_shared_bytes`/`dynamic_shared_bytes`/`shared_memory_occupancy_pct` 非零、`avg_cycles_per_load/store` 偏高、CycleTrace `BSM` share 偏高。
- 机制：C500 wave=64，WSM 32 banks，布局不当导致访问序列化。
- 优先修改：shared-memory padding、skew/XOR swizzle、调整转置/分块布局、减少不必要的 shared 往返。
- 排除：efficiency≈100% 且 conflict=0 不把 BSM 高当 bank conflict；efficiency=0 且 conflict=0 也不能单独判 bank conflict。

### B. Low occupancy / launch bound（优先级 5）
- 触发：`0 < effective_occupancy_pct < 25`；`mtreg_occupancy_pct` 或 `shared_memory_occupancy_pct` 明显低；辅助 achieved_waves 低、WIF 分位数低。
- 机制：寄存器或 shared 限制每 AP 常驻 wave/block；当前 artifacts 只能直接用 mtreg 与 shared 字段，不能完整拆 streg limiter。
- 优先修改：先按 kernel 类型分流——GEMM/matmul/MMA/attention/conv 等 tensor 路径查寄存器压力、WSM tile footprint、tile shape；ReLU/elementwise/copy/reduction 等非 tensor 先查 grid/block 覆盖、tail effect、调度达成，只有 mcTracer/编译器证明确有资源限制才降寄存器 live range、shared footprint 或 launch bounds。
- 排除：`effective_occupancy_pct == 0` 先视为不可用/矛盾字段；理论 occupancy 高但 WIF/achieved waves 低时先查 grid 数量、tail effect 或负载不均，不直接归因资源限制。

### C. Memory traffic / latency pressure（优先级 3）
- 触发：`gvm_pct` 偏高、`vls_duty_pct > 50` 或 `l2c_duty_pct > 50`、`0 < l2c_hit_rate_pct < 80`、`dnoc_read_average_latency` 或 DNOC high-latency share 偏高、`dnoc_read_req/write_req`/global bytes/global instructions 明显偏高；辅助 top ISU stall 为 `vls_pipeline_stall` 且高。
- 机制：全局访存请求、L2 miss 或 DNOC 延迟尾部导致 pipeline 等待。
- 优先修改：tensor 路径可考虑 tile 局部性、WSM staging/复用、布局重排、减少重复 global load/store；非 tensor 默认连续访问、向量化/合并访存、减少冗余读写、改善 grid/block 数据覆盖；只有已有 shared 访问或明确复用证据时才引入/调整 WSM。
- 排除：L2C hit 高、DNOC 高延迟 share 低且 GLOBAL share 不高时不归因 global memory bandwidth；ISU stall layout 不是逐 warp stall reason。

### D. Tensor path underuse / vector compute bound（优先级 4）
- 触发：对应 GEMM/matmul 类，`mte_pct` 高而 `mma_pct` 低；`ap_mte_duty_pct` 高而 `ap_mma_duty_pct` 低；`mma_cycles_pct` 明显低或 Roofline 点远低于 `peak_mma_fp16_tflops`；`bound.primary == compute` 且 evidence 指向 MTE/vector。
- 机制：应使用 MMA 的计算落在 vector/MTE 路径，或 MMA 指令数/硬件 duty 不足。
- 优先修改：查 dtype、tile shape、数据布局、dispatch 路径、实际指令分布，确认预期 tensor 计算是否映射到 MMA 指令路径。
- 排除：ReLU/elementwise/copy/reduction 本来不应强行用 MMA；MMA duty 高但慢时转查 memory、bank conflict、occupancy。

### E. Pipeline bubble / latency（优先级 6）
- 触发：`nop_pct > 10` 或 `real_ipc < 10` 且 memory pressure 不强、`bound.primary == latency`。
- 机制：同步、load-use 间隔、依赖链或可并行 wave 不足造成 issue 空洞；CycleTrace NOP 是信号，不能直接给真实 stall 周期。
- 优先修改：重排 load/compute、double buffering、减少 barrier、增加独立计算量。
- 排除：NOP 高但 IPC/duty 同时高时可能是正常 issue 间隙，必须结合 SOL/IPC。

### F. Private memory / spill pressure（优先级 1）
- 触发：`private_per_thread > 0` 或 `private_total > 0`；`memory_data_flow.private_kernel_rd/wr` 非零。
- 机制：寄存器溢出到 private memory，访问代价接近 global memory。
- 优先修改：减少局部数组和 live range、内联小函数、向量类型替代栈数组、调整 launch bounds。
- 排除：mcTracer 与 mcProfiler private memory 都为 0 时不归因 PM spill。

### G. Tail effect / workload imbalance（优先级 7）
- 触发：`wif_p75 / wif_p25 > 2`；`dpc_compute_imbalance_pct` 明显偏高；`ap_busy_duty_pct` 很低但工作量不小。
- 机制：grid 不整齐、DPC/AP 工作量不均或尾部只剩少量 wave。
- 优先修改：grid 接近 AP 数量整数倍、调整 tile 分配、减少尾块差异。
- 排除：当前 artifacts 没有 per-AP timeline，不能证明具体哪段时间产生 tail，只能给 aggregate imbalance 判断。

### H. Roofline mismatch（优先级 8）
- 触发：achieved FLOPS/bandwidth/intensity 与理论预期矛盾；`case_VL1_I`/`case_L2C_I` 与 DRAM intensity 差异明显；usage 指示只用部分带宽 roof；peaks 与 achieved 差距大；`roofline_bound=under-roof` 或 `hbm_achieved_vs_roof_pct` 很低；gaps 与 `gap_hint` 提示；C500 heuristic bound 与 `roofline_bound` 不一致需分别解释。
- 机制：理论 AI 假设理想访存；经验 Roofline 反映 cache miss、bank conflict、重复流量等真实开销。
- 优先修改：先看 `roofline_bound` 判断 memory-region/compute-region/under-roof，再用 `selected_roof_gap_pct` 判 gap 大小、用 `gap_hint` 选优先维度；under-roof、置信度低或 `latency_or_efficiency_gap_pct` 可用时回 memory hierarchy/SOL/ISU stall/bank conflict/latency/occupancy 定位。
- 排除：没有 mcProfiler roofline 字段不生成强结论；图表上下文/公式派生不能替代 operator-specific 理论 FLOP/Byte，也不能单独替代 C500 heuristic bound。

## 相关卡

- 分诊入口与优先级：[profiling-bottleneck-triage](../runbooks/profiling-bottleneck-triage.md)
- 字段与阈值字典：[C500 profiling 六维度](c500-profiling-six-dimensions.md)
- 指标字典入口：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
- Tensor gate 与编辑方向约束：[trace-report Tensor gate 与编辑方向约束](trace-report-tensor-gate-and-next-edit.md)
- 自动 diagnose 子集：[C500 bound 阈值与自动 diagnose](../../../metax/maca/guides/c500-bound-thresholds-and-diagnose.md)
- 已有瓶颈 runbook：[compute-bound](../runbooks/compute-bound.md)、[memory-bound](../runbooks/memory-bound.md)、[pipeline-stalls](../runbooks/pipeline-stalls.md)、[low-occupancy](../runbooks/low-occupancy.md)、[shared-memory-pressure](../runbooks/shared-memory-pressure.md)、[register-pressure](../runbooks/register-pressure.md)、[wave-tail](../runbooks/wave-tail.md)
