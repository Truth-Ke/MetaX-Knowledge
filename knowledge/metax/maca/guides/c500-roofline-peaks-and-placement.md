---
type: Guide
title: C500 经验 Roofline 派生：峰值乘数 16/128/2048/4096、VL1/L2C 常数与 placement/gap 公式
description: C500 trace-report 经验 Roofline 派生公式：ROOFLINE_PEAK_FIELDS（TRANS 16、FMA 128、MMA-FP16 2048、INT8 4096）、MAX_Flops_base、hbm_usage_pct、C500_AP_COUNT 104 与 VL1 128 B/cycle/AP、L2C 4096 B/cycle、core_clk 1.125 演示算例 14976/4608、derive_roofline_placement 的 hbm_ridge_i/hbm_vs_roof/compute_gap/hbm_bandwidth_gap/selected_roof_gap/latency_or_efficiency_gap 20/60/50 阈值、selected peak MMA-FP16 vs FMA 与边界。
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
- key: parsers-roofline
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/parsers.py#L383-L584
- key: parsers-cycle
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/parsers.py#L13-L108
- key: metric-names-roofline
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/05-c500-metric-names.md#L168-L194
- key: metrics-placement
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/metrics.py#L545-L562
- key: dims-d6
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/04-analysis-dimensions.md#L167-L198
aliases:
- C500 Roofline 派生公式
- Roofline placement
- hbm_vs_roof
- MAX_Flops_base
- selected_roof_gap
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: roofline-peaks-formulas
  kind: code
  section: 经验 Roofline 峰值、常数与 placement 公式
  scope:
    platforms:
    - c500
  evidence:
  - parsers-roofline
  - parsers-cycle
  - metric-names-roofline
  - metrics-placement
  - dims-d6
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/parsers.py#L449-L584
  note: '峰值派生自 mcProfiler RoofLine 的 MAX_Flops_base：TRANS=base×16、FMA=base×128、MMA-FP16=base×2048、INT8=base×4096（ROOFLINE_PEAK_FIELDS 名映射）；hbm_usage_pct=pct(case_bandwith, MAX_Bandwith)（注意 mcProfiler 原拼写 case_bandwith 保留）。cache 常数：C500_AP_COUNT=104、C500_VL1_BYTES_PER_CYCLE_PER_AP=128、C500_L2C_BYTES_PER_CYCLE=4096；vl1_peak_gbs=104×128×core_clk，l2c_peak_gbs=4096×core_clk（core_clk 直接取 mcProfiler 字段；05-c500-metric-names.md:180-182 仅给示例图 VL1/L2C usage 2.68%/14.47%，未给 14976/4608；按 core_clk=1.125 算得 14976/4608 GB/s 属演示推导/算例，其中 14976 另见未收入当前证据清单的 Wiki GEMM 教程示例，4608 为按常数推导且源仓无该示例值，均非实测，现有硬件卡 c500.md 亦标 inferred）；vl1_effective_gbs=case_flops×1000/case_VL1_I（l2c 同理），usage=effective/peak×100。Placement（derive_roofline_placement，缺 case_flops/case_I/MAX_Bandwith/selected_peak 任一则全部 gap/region 为 NA、roofline_bound=unavailable、confidence=low）：hbm_ridge_i=selected_peak×1000/MAX_Bandwith；hbm_memory_roof=hbm_i×MAX_Bandwith/1000；hbm_selected_roof=min(selected_peak, hbm_memory_roof)；hbm_vs_roof=pct(case_flops,
    hbm_selected_roof)；compute_gap=max(0,100-pct(case_flops, selected_peak))；hbm_bandwidth_gap=max(0,100-pct(case_bandwith, MAX_Bandwith))；selected_roof_gap=max(0,100-hbm_vs_roof)；latency_or_efficiency_gap=selected_roof_gap 若 >=50 否则 NA；hbm_region：hbm_i<ridge ? memory-region : compute-region；hbm_vs_roof<20 → roofline_bound=under-roof、confidence=low、gap_hint=under-roof latency/efficiency gap；否则 memory-bound/compute-bound 按 region，confidence=high 若 hbm_vs_roof>=60 否则 medium，gap_hint 对应 HBM bandwidth gap / compute peak gap。selected peak 选择（update_roofline_placement）：kernel 名匹配 tensor token（gemm/matmul/mma/attention/flash_attn/mha/bmm/conv）且 (cycle.mma_pct>0 或 ap_mma_duty 可用) → MMA-FP16，否则 FMA。Roofline 是 mcProfiler 图表上下文与派生公式，不是 operator-specific 理论 FLOP/Byte，也不替代 heuristic bound。'
gaps: []
---
## 直接结论

- 峰值上下文派生自 mcProfiler `MAX_Flops_base`：`TRANS=base×16`、`FMA=base×128`、`MMA-FP16=base×2048`、`INT8=base×4096`；这是复现图表水平线的算术关系，不是 C500 实测峰值。
- cache 常数：`C500_AP_COUNT=104`、`C500_VL1_BYTES_PER_CYCLE_PER_AP=128`、`C500_L2C_BYTES_PER_CYCLE=4096`；`vl1_peak_gbs=104×128×core_clk`、`l2c_peak_gbs=4096×core_clk`。14976/4608 是 `core_clk=1.125` 的演示算例，不是文档示例图或实测。
- placement 阈值：`hbm_vs_roof<20` → `under-roof`/confidence low；`>=60` → high，否则 medium；`latency_or_efficiency_gap` 仅在 `selected_roof_gap>=50` 时有值；缺关键字段时全 gap/region `N/A`、`roofline_bound=unavailable`。
- 适用范围与依据：C500（MACA）经验 Roofline 派生；依据固定源仓 parsers/metrics 与 05 文档；公式/峰值为图表上下文与派生，不替代 operator-specific 理论值或实测峰值。

## 经验 Roofline 峰值、常数与 placement 公式

- **峰值上下文**（`ROOFLINE_PEAK_FIELDS`，派生自 mcProfiler `MAX_Flops_base`）：`TRANS=base×16`、`FMA=base×128`、`MMA-FP16=base×2048`、`INT8=base×4096`。例：若 `MAX_Flops_base=0.01`，对应峰值上下文分别为 0.16 / 1.28 / 20.48 / 40.96 TFLOPS——这是复现 mcProfiler RoofLine 水平线的算术关系，不是 C500 实测峰值。
- **使用率**：`hbm_usage_pct = pct(case_bandwith, MAX_Bandwith)`。字段名保留 mcProfiler 原始拼写 `case_bandwith`。
- **cache-level 常数与 usage**：`C500_AP_COUNT=104`、`C500_VL1_BYTES_PER_CYCLE_PER_AP=128`、`C500_L2C_BYTES_PER_CYCLE=4096`；`vl1_peak_gbs = 104×128×core_clk`、`l2c_peak_gbs = 4096×core_clk`；`vl1_effective_gbs = case_flops×1000/case_VL1_I`、`l2c_effective_gbs = case_flops×1000/case_L2C_I`；`*_usage_pct = pct(effective, peak)`。算例（作者按公式演示，非文档示例、非实测）：若 `core_clk=1.125`，则 `vl1_peak=104×128×1.125=14976 GB/s`、`l2c_peak=4096×1.125=4608 GB/s`。`05-c500-metric-names.md:180-182` 只给示例图 `vl1_usage_pct=2.68%` / `l2c_usage_pct=14.47%`，未给 14976/4608；14976 另见未收入当前证据清单的 Wiki GEMM 教程示例，4608 为按常数推导、源仓无该示例值。二者只用于理解 mcProfiler 图例量级，不能当作文档示例图结果或实测峰值；与 [c500](../../hardware/guides/c500.md) 的 inferred 口径一致。
- **公式化 placement**（`derive_roofline_placement`；缺 `case_flops`/`case_I`/`MAX_Bandwith`/selected peak 任一 → gap/region 全 `N/A`、`roofline_bound=unavailable`、confidence=low）：
  1. `hbm_ridge_i = selected_peak×1000 / MAX_Bandwith`
  2. `hbm_memory_roof = hbm_i×MAX_Bandwith/1000`
  3. `hbm_selected_roof = min(selected_peak, hbm_memory_roof)`
  4. `hbm_vs_roof = pct(case_flops, hbm_selected_roof)`
  5. `compute_gap = max(0, 100 - pct(case_flops, selected_peak))`
  6. `hbm_bandwidth_gap = max(0, 100 - pct(case_bandwith, MAX_Bandwith))`
  7. `selected_roof_gap = max(0, 100 - hbm_vs_roof)`
  8. `latency_or_efficiency_gap = selected_roof_gap if selected_roof_gap >= 50 else N/A`
  9. `hbm_region = memory-region if hbm_i < hbm_ridge_i else compute-region`
  10. 若 `hbm_vs_roof < 20` → `roofline_bound=under-roof`, confidence=low, `gap_hint=under-roof latency/efficiency gap`；否则按 region 给 `memory-bound`/`compute-bound`，confidence=`high` 当 `hbm_vs_roof>=60` 否则 `medium`，hint 为 `HBM bandwidth gap` 或 `compute peak gap`。
- **selected peak**（`update_roofline_placement`）：kernel 名小写包含 tensor token（`gemm/matmul/mma/attention/flash_attn/mha/bmm/conv`）且 `cycle.mma_pct>0` 或 `ap_mma_duty_pct` 可用 → `MMA-FP16`；否则 `FMA`。注意这是按 kernel 名+MMA 证据的经验选择，不是 operator-specific 理论模型。
- 手算示例（假设值仅演示）：`selected_peak=20 TFLOPS`、`MAX_Bandwith=1000 GB/s`、`case_I=10 FLOP/B`、`case_flops=5 TFLOPS`、`case_bandwith=250 GB/s` → ridge=20×1000/1000=20 FLOP/B；hbm_i=10<20 → memory-region；memory_roof=10×1000/1000=10 TFLOPS；selected_roof=min(20,10)=10；hbm_vs_roof=5/10=50%（≥20 → memory-bound，<60 → confidence=medium）；compute_gap=100-5/20×100=75%；hbm_bandwidth_gap=100-250/1000×100=75%；selected_roof_gap=50%；latency_or_efficiency_gap=50%（>=50 才有值）。
- **边界**：Roofline 是 mcProfiler 图表上下文与派生公式，不能替代 operator-specific 理论 FLOP/Byte；没有 shape/formula 时不编造理论值；与 C500 heuristic `bound.primary` 分开解释。

## 相关卡

- 指标字典入口：[c500-profiler-metrics](c500-profiler-metrics.md)
- 六维度 D6 Roofline：[C500 profiling 六维度](../../../kernel/shared/guides/c500-profiling-six-dimensions.md)
- bound 阈值与自动 diagnose：[C500 bound 阈值与自动 diagnose](c500-bound-thresholds-and-diagnose.md)
- Roofline 方法论：[roofline-and-metric-interpretation](../../../kernel/shared/guides/roofline-and-metric-interpretation.md)
- 通用 Roofline 概念：[roofline-and-arithmetic-intensity](../../../inference/shared/concepts/roofline-and-arithmetic-intensity.md)
