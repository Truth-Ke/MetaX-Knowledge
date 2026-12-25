---
type: Guide
title: C500 profiling 六维度字段与阈值：Occupancy / 指令分布 / SOL / Memory / WSM / Roofline
description: C500 trace-report 六维度核对字典：D1 Occupancy & Launch（effective/mtreg/shared/WIF/DPC/achieved waves）、D2 指令分布（cat MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU、nop/mte/gvm）、D3 SOL/Pipeline duty（ap_mte/ap_mma/vls/l2c/real_ipc/ISU）、D4 Memory（l2c_hit/DNOC latency/gvm_600cy_peak）、D5 WSM/PM（shared_memory_efficiency/conflict/private/atomic）、D6 Roofline（placement/gap）及 N/A 0 值边界。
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
- key: dims-d1
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L15-L41
- key: dims-d2
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L45-L67
- key: dims-d3
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L71-L95
- key: dims-d4
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L99-L131
- key: dims-d5
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L135-L163
- key: dims-d6
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L167-L198
aliases:
- C500 profiling 六维度
- 六维度字段阈值
- D1 Occupancy
- WSM bank conflict 阈值
- DNOC read latency 500
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: six-dimensions
  kind: doc
  section: 六维度字段、阈值与不可用边界
  scope:
    platforms:
    - c500
  evidence:
  - dims-d1
  - dims-d2
  - dims-d3
  - dims-d4
  - dims-d5
  - dims-d6
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L15-L198
  note: D1 Occupancy & Launch：字段 grid/block/registers_per_thread/static/dynamic shared/mtreg/shared/effective occupancy、wif_mean/p25/p50/p75/max、achieved/dispatched waves、average_wave_life_cycles、dpc_compute_imbalance_pct/cycles；条件 0<effective<25 低 occupancy（结合 mtreg vs shared 谁更低判限）、wif_p25>0 且 p75/p25>2 尾波/不均、dpc imbalance>20、achieved 明显低于 dispatched、average wave life 升高且 IPC 低；边界 effective==0 不直接等同 bottleneck，WIF 未确认 counter scope 不换算 waves/AP，streg 不可得。D2 指令分布：主分类用 CycleTrace cat（MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU）；tensor 类 mma_pct<1 且 ap_mma_duty<3→未用 tensor core；mte_pct>30 且 mma_pct<1→回退 vector/MTE；nop_pct>10 显著气泡；gvm_pct>25 进 Memory；bsm_pct>30 进 WSM；CycleTrace 与 mcProfiler 硬件指令占比差 >5pp 视为口径或采集异常需复核。D3 SOL/Pipeline：ap_mma_duty<3 且 mma_pct<1 无 MMA 路径；ap_mma_duty<3 且 mma_pct>5 MMA 存在但被依赖/memory stall 阻塞；ap_mte_duty>15 或 mte_pct>30 MTE/vector 压力；vls_duty>50 vector load/store 压力；l2c_duty>50 L2 压力；real_ipc<10 且 nop>10；compute_inst_busy 与 AP duty 都低→occupancy/同步/长延迟；mma_cycles_pct 低但应 tensor
    路径；top_isu_stall_pct>50 仅 issue-side 辅助；谨慎：AP busy Duty 不作 headline，ISU stall layout 不是逐 warp stall reason。D4 Memory：0<l2c_hit<80 且 gvm>10/vls_duty>10/l2c_duty>10→cache 效率参与压力；l2c_hit>85 且 DNOC >512-cycle share 低→DRAM 拥塞弱；dnoc_read_average_latency>500→延迟偏高；DNOC >512-cycle share>10%→延迟尾明显；gvm_600cy_peak>=13→拥堵风险；vl1_partition_stall_summary.spread_pct 高→partition 不均；memory_data_flow 路径异常→traffic source；global bytes/DNOC req 只是上下文非 sector/request；VL1 可能关，L2C hit 更适合 headline。D5 WSM/PM：conflict>0 存在 bank conflict；>0.5 作主要候选；确认有 shared 访问时 0<eff<80 显著冲突（padding/swizzle），80-95 中等；avg_cycles_per_load/store>2 序列化；private_per_thread>0 PM 溢出；private rd/wr>0 硬件确认；atomic 计数>0 序列化/争用；eff==0 且 conflict==0 不能单独判 bank conflict；C500 Wave=64、WSM 32 banks，后半 wave 镜像前半，stride-1 更易冲突。D6 Roofline：placement P_roof(I)=min(P_peak, I×B_peak)；ridge=selected_peak×1000/MAX_Bandwith；achieved FLOPS 远低且 ap_mma_duty<3 不是饱和而是未走 MMA 或被 stall；case_I 与外部理论 AI 差距大→实际访存劣于理论；case_VL1_I/case_L2C_I 与 DRAM 差大→看 cache hit/memory
    data flow；under-roof 不能断言饱和；usage 是上下文不是越高越好；compute_gap=到 selected compute peak headroom，hbm_bandwidth_gap=到 MAX_Bandwith，selected_roof_gap=到 min(selected_peak, case_I×MAX_Bandwith/1000)；gap 高或 hint=under-roof latency/efficiency gap 时回到 SOL/ISU/memory/bank/occupancy 解释；无外部 shape/formula 只输出经验 Roofline。
gaps: []
---
## 直接结论

- 六维度是分诊前逐项核对的字段字典：D1 Occupancy & Launch、D2 指令分布、D3 SOL/Pipeline、D4 Memory、D5 WSM/PM、D6 Roofline；不是所有字段都可用，缺失时写 N/A/边界，不按 0 处理。
- 关键边界：`effective_occupancy_pct == 0` 不等于低 occupancy；WIF 未确认 counter scope 前不换算 waves/AP；`streg` limiter 需编译/汇编；VL1 可能关闭，cache headline 优先 L2C hit；无完整 PM-sampling/per-AP 时间线或 sector/request。
- 先用 [profiling-bottleneck-triage](../runbooks/profiling-bottleneck-triage.md) 的 `REPORT`/`bound.primary` 收敛方向，再用本页逐维度核对证据；A–H 触发/排除见 [C500 诊断 playbook A–H](c500-profiling-playbook-ah.md)。
- 适用范围与依据：C500（MACA）trace-report 分析维度；依据固定源仓 04-analysis-dimensions 文档；字段缺失按 N/A/不可用边界处理，不按 0。

## 六维度字段、阈值与不可用边界

### D1 Occupancy & Launch Geometry

**要回答**：用了多少资源？理论 occupancy、实际 wave 达成与 tail effect 是否一致？

可用字段：`launch.grid/block/registers_per_thread/static_shared_bytes/dynamic_shared_bytes`、`launch.mtreg_occupancy_pct/shared_memory_occupancy_pct/effective_occupancy_pct`、`cycle.wif_mean/p25/p50/p75/max`、`profiler.achieved_waves/dispatched_waves/average_wave_life_cycles/dpc_compute_imbalance_pct/dpc_compute_cycles`。

判断条件：
1. `0 < launch.effective_occupancy_pct < 25`：低 occupancy，是主要风险；结合 `mtreg`/`shared_memory` 谁更低判断 limiter。
2. `mtreg < shared_memory` → mtreg 更可能是 limiter；`shared_memory < mtreg` → shared memory 更可能。
3. `cycle.wif_p25 > 0` 且 `wif_p75 / wif_p25 > 2`：存在 aggregate tail-effect 或负载不均。
4. `profiler.dpc_compute_imbalance_pct > 20`：DPC 间 compute cycles 不均，需查 grid/tile 分配。
5. `achieved_waves` 明显低于 `dispatched_waves`：调度达成异常或 occupancy 实际不足。
6. `average_wave_life_cycles` 明显升高且 IPC 低：可能 memory 依赖、同步或 bank conflict 拉长 wave 生命周期。

不可用边界：`streg` occupancy limiter 当前 artifacts 不提供（需编译/汇编）；WIF 是 raw CycleTrace 重建分布，未确认 counter scope 前不换算 waves/AP；`effective_occupancy_pct == 0` **不直接等同 occupancy bottleneck**，先视为 mcTracer 资源字段不可用/互相矛盾，结合 kernel 类型、寄存器、shared、achieved waves、WIF 与编译/汇编证据复核；非 tensor 不能仅凭 0 建议降资源。

### D2 指令分布

**要回答**：哪个硬件类别执行了主要指令？是否走到预期计算路径？

字段：`cycle.category_counts/category_pcts`、`mte_pct/ste_pct/mma_pct/bsm_pct/gvm_pct`、`nop_pct/branch_pct/raw_name_counts`、`profiler.hardware_instruction_counts/hardware_instruction_total`（交叉验证）。

1. 主分类必须用 `cat`（`MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU`），表示在哪类 C500 硬件执行。
2. GEMM/matmul/Attention 等应由 tensor core 承载的 kernel：`mma_pct < 1` 且 `ap_mma_duty_pct < 3` → tensor core 未被使用。
3. 上述 kernel 中 `mte_pct > 30` 且 `mma_pct < 1` → 计算回退到 vector/MTE 路径。ReLU/elementwise/copy/reduction 类 `MMA=0` 不是问题。
4. `nop_pct > 10`：显著流水线气泡，结合 `real_ipc` 与 memory/WSM 指标定位。
5. `gvm_pct > 25`：GLOBAL 指令占比高，进入 Memory 维度。
6. `bsm_pct > 30`：WSM 指令占比高，进入 WSM 维度查 conflict。
7. CycleTrace 与 mcProfiler 硬件指令占比差 > 5 percentage points：优先视为计数口径差异或采集异常，需复核 cross-check 表。

口径：`STE` cat 含 STE-name、`S_NOP`、`Branch`；`GLOBAL` cat 对应 GVM Load/Store；`ARRIVE` cat 对应 Synchronization。

### D3 SOL / Pipeline Duty

**要回答**：各流水线实际忙碌程度？指令占比和硬件 duty 是否一致？

字段：`profiler.ap_mte_duty_pct/ap_ste_duty_pct/ap_mma_duty_pct/vls_duty_pct/l2c_duty_pct/compute_inst_busy_duty_pct/real_ipc/instruction_throughput/ap_active_cycles/average_ap_busy_cycles`。

1. tensor-like kernel：`ap_mma_duty_pct < 3` 且 `mma_pct < 1` → 没有走 MMA 路径。
2. `ap_mma_duty_pct < 3` 且 `mma_pct > 5` → MMA 指令存在但被依赖或 memory stall 阻塞。
3. `ap_mte_duty_pct > 15` 或 `mte_pct > 30` → MTE/vector 计算路径是主要压力。
4. `vls_duty_pct > 50` → vector load/store 压力高。
5. `l2c_duty_pct > 50` → L2 带宽/访问压力高。
6. `real_ipc < 10` 且 `nop_pct > 10` → 低 IPC 与 pipeline bubble 一致。
7. `compute_inst_busy_duty_pct` 低且 AP duty 都低 → 可能 occupancy/同步/长延迟，不是单一 compute pipe 饱和。
8. `compute_instruction_cycles_summary.mma_cycles_pct` 低但应是 GEMM/tensor 路径 → compute cycles 未落到 MMA。
9. `isu_stall_summary.top_pct > 50`：某 ISU stall bucket 主导，可作 issue-side 辅助证据。

谨慎：`AP busy Duty` 当前不作 headline 强判断（只保留 AP active/busy cycles 作上下文）；`ISU stall cycles layout` 是 issue-side 上下文，**不是**逐 warp stall reason。

### D4 Memory Hierarchy

**要回答**：global 访存、cache 与 DRAM latency 是否构成瓶颈？

字段：`vl1_hit_rate_pct/l2c_hit_rate_pct/sl1_hit_rate_pct`、`dnoc_read_average_latency/dnoc_latency_histogram(_pct)`、`dnoc_read_req/dnoc_write_req`、`global_memory_read/write_bytes`、`global_read/write_instructions`、`vl1_read/write_instructions`、`l2c_read/write_instructions`、`constant_read_*`、`vl1_partition_stalls(_summary)`、`memory_data_flow`、`cycle.gvm_pct/gvm_600cy_peak`。

1. `0 < l2c_hit_rate_pct < 80` 且同时存在 `gvm_pct > 10`、`vls_duty_pct > 10` 或 `l2c_duty_pct > 10`：cache 效率可能参与 memory pressure；再结合 DNOC、bytes、指令数判断。
2. `l2c_hit_rate_pct > 85` 且 DNOC >512-cycle share 低：DRAM 拥塞假设较弱。
3. `dnoc_read_average_latency > 500`：DRAM/NoC 延迟偏高。
4. DNOC >512-cycle share > 10%：DNOC latency tail 明显（同 `dnoc_latency_histogram_pct`）。
5. `gvm_600cy_peak >= 13`：GVM issue 在 600-cycle 窗口有拥堵风险（压力代理）。
6. `vl1_partition_stall_summary.spread_pct` 高：可能 cache partition imbalance。
7. `memory_data_flow` 中 global/private/shared 某路径异常高：作为 traffic source 定位。
8. `global_memory_read/write_bytes` 与 DNOC req 是 traffic volume 上下文，不等同 sector/request。

不可用：当前 artifacts 没有 global coalescing sectors/request 或 useful-bytes/sector；VL1 默认可能关闭，VL1 hit rate 需结合配置解释，L2C hit 更适合 headline。

### D5 WSM Bank Conflict & Private Memory

**要回答**：Workgroup Shared Memory 是否被 bank conflict 序列化？是否 private memory 溢出？

字段：`shared_memory_efficiency_pct`、`avg_conflict_cycles_per_inst`、`avg_cycles_per_load/store`、`avg_latency_per_load/store/atomic_instruction`、`avg_cycles_per_atomic_instruction`、`launch.private_per_thread`、`memory_data_flow.private_kernel_rd/wr`、`static_shared_bytes/dynamic_shared_bytes/shared_memory_occupancy_pct`、`cycle.bsm_pct`、`shared_memory_load/store_instructions`、`all_scalars` 中含 `atomic` 字段。

1. `avg_conflict_cycles_per_inst > 0`：存在 bank conflict。
2. `> 0.5`：bank conflict 已足以作为主要优化候选。
3. 只有确认存在 shared memory 访问时，`0 < shared_memory_efficiency_pct < 80` 才表示显著 bank conflict；优先 padding/swizzle。
4. `80 <= efficiency < 95`：中等冲突，结合 load/store cycles 判断收益。
5. `avg_cycles_per_load > 2` 或 `avg_cycles_per_store > 2`：load/store 被序列化。
6. `private_per_thread > 0`：mcTracer 显示 PM 溢出；private read/write 指令 > 0：mcProfiler 硬件确认 PM 流量。
7. atomic 计数 > 0：可能 atomic 序列化/争用。
8. `shared_memory_efficiency_pct == 0` 且 `avg_conflict_cycles_per_inst == 0`：不能单独判 bank conflict；先查是否根本没有 WSM 访问或字段不可用。

C500 特性：Wave=64，WSM 32 banks；后半 wave 镜像前半 wave 的 bank 访问，stride-1 比 32-lane 设计更易冲突（`06`/`04` 文档说明）。

### D6 Roofline

**要回答**：经验表现更接近 compute-bound 还是 memory-bound？

字段：`achieved_flops_tflops/achieved_bandwidth_gbs/achieved_intensity_flop_per_byte`、`roofline.case_I/case_VL1_I/case_L2C_I`、peak 字段、`hbm_usage_pct/vl1_usage_pct/l2c_usage_pct`、selected peak/ridge/roofs/gaps/`hbm_region/roofline_bound/roofline_bound_confidence/hbm_achieved_vs_roof_pct/gap_hint` 等。

1. Placement 公式 `P_roof(I) = min(P_peak, I × B_peak)`；HBM ridge intensity = `selected_peak_tflops × 1000 / MAX_Bandwith`。
2. Achieved FLOPS 远低于相关 peak 上下文且 `ap_mma_duty_pct < 3`：不是硬件 compute 饱和，而是未走 MMA 或被 stall。
3. `case_I` 与外部 operator/shape 理论 AI 差距大：实际访存模式劣于理论；`achieved_intensity_flop_per_byte` 是 `case_I` 的提升字段，不能与 `case_I` 互比差异。
4. `case_VL1_I`/`case_L2C_I` 与 DRAM intensity 差异大：结合 cache hit 与 memory data flow 判断瓶颈层级。
5. `roofline_bound=under-roof`：当前点离理论 roof 过远，单靠 Roofline 不能断言被 compute 或 memory roof 饱和，需结合 C500 heuristic bound。
6. `hbm_usage_pct/vl1_usage_pct/l2c_usage_pct` 是相对各 bandwidth roof 的使用率上下文，不是越高越好的统一优化目标。
7. `compute_gap_pct` 是达成 FLOPS 到 selected compute peak 的经验 headroom；`hbm_bandwidth_gap_pct` 是达成带宽到 `MAX_Bandwith` 的 headroom；`selected_roof_gap_pct` 是当前点到 `min(selected_peak, case_I × MAX_Bandwith / 1000)` 的 headroom。
8. `selected_roof_gap_pct` 很高或 `gap_hint=under-roof latency/efficiency gap`：回 SOL、ISU stall、memory hierarchy、bank conflict、occupancy 解释 gap，不能仅凭 gap 字段下结论。
9. `gap_hint` 只说明经验 Roofline gap 的优先排查方向，不替代 `bound.primary`。

不可用：没有外部 operator/shape 公式时只输出 mcProfiler 经验 Roofline，不编造理论 FLOP/Byte；Roofline peak/usage/placement/gap 是 mcProfiler 图表上下文与派生公式，不能替代 operator-specific 理论值。

## 相关卡

- 分诊入口与优先级：[profiling-bottleneck-triage](../runbooks/profiling-bottleneck-triage.md)
- A–H 触发/排除/修改：[C500 诊断 playbook A–H](c500-profiling-playbook-ah.md)
- 指标字典入口：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
- 派生公式与阈值：[C500 经验 Roofline 派生](../../../metax/maca/guides/c500-roofline-peaks-and-placement.md)、[C500 bound 阈值与自动 diagnose](../../../metax/maca/guides/c500-bound-thresholds-and-diagnose.md)
- Roofline 方法论：[roofline-and-metric-interpretation](../guides/roofline-and-metric-interpretation.md)
