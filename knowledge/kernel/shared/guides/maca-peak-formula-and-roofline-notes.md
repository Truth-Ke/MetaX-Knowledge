---
type: Guide
title: C500 峰值算力/Roofline 公式来源与源内冲突汇总：补充公开硬件卡
description: 本地源仓公式来源与源内口径汇总（不是新推导）：公开硬件卡已记录 29.952/25.426 TFLOPS、14976/12712.96 GB/s 与 1125/955 MHz 口径；本卡记录 SUMMARY/GEMM/Reduction/SGEMM/glossary 的公式原文（峰值算力 = fmma_flops × 104 AP × 4 PEU / (32 cycles / 1125 MHz)、16x16x4 FP32 MMA=2048 FLOP、fmma 32 cycles）、Roofline/指标定义、Reduction AI=0.25 与 ridge 8.53，以及源内冲突/待核实项。
tags:
- task.lookup
- task.optimization
- task.debugging
- topic.performance
- topic.hardware
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: summary-formulas
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L54-L66
- key: gemm-mma-flops
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/gemm-optimization.md#L77-L84
- key: reduction-roofline
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/guide/kernel-reduction.md#L108-L123
- key: sgemm-roofline
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/guide/kernel-sgemm.md#L104-L110
- key: glossary-terms
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/glossary.md#L43-L55
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- maca-peak-formula-and-roofline-notes
- C500 峰值算力公式
- fmma_flops 104 AP
- C500 Roofline 口径
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: peak-formula-and-worked-example
  kind: doc
  section: 峰值算力公式与推算示例
  scope:
    platforms:
    - c500
  evidence:
  - summary-formulas
  - gemm-mma-flops
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L54-L66; metax_kernelopt_wiki/wiki/optimize/gemm-optimization.md#L77-L84
  note: SUMMARY.md:59 给出“峰值算力 = fmma_flops × 104 AP × 4 PEU / (32 cycles / 1125 MHz)”；gemm-optimization.md:81-83 给 ingredients：fmma 需要 32 cycles、一条 16×16×4 FP32 MMA 的计算量 16×16×4×2 = 2048 flops、104 AP 同时计算并乘 4 PEU。把这些数代入得到 2048 × 416 / (32 / 1.125e9) ≈ 29.95 TFLOPS；该结果与公开卡 matrix-compute.md:290、c500.md:157、memory-hierarchy.md:201 已有的 inferred 推导 29.952/25.426 TFLOPS 一致，本卡记录的是源仓公式出处与 ingredients，不是新的派生结论。它是算术推算示例，不是实测，也不是经过核定的产品峰值；源页没有说明 fmma cycles 是否随 dtype（f32/f16/bf16/i8）变化，也没有给出其他频率假设下的换算；不能当作全精度统一峰值。
- id: roofline-and-metric-formulas
  kind: doc
  section: Roofline、带宽斜线与指标公式
  scope:
    platforms:
    - c500
  evidence:
  - summary-formulas
  - glossary-terms
  - sgemm-roofline
  - reduction-roofline
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L54-L66; metax_kernelopt_wiki/wiki/ref/glossary.md#L43-L55; metax_kernelopt_wiki/wiki/guide/kernel-sgemm.md#L104-L110; metax_kernelopt_wiki/wiki/guide/kernel-reduction.md#L108-L123
  note: SUMMARY.md:57-65 与 glossary.md:45-55 给出：AI = FLOPs / Bytes；HFU = 实测性能 / 峰值性能；MFU = 模型实际计算利用率（与矩阵乘法实测利用率正相关）；Bandwidth Utilization = Achieved Bandwidth / Peak Bandwidth；Compute Gap = 1 - Measured FLOPS / Peak FLOPS；Bandwidth Gap = 1 - Achieved Bandwidth / Peak Bandwidth；Roofline Ceiling = min(Peak FLOPS, AI × Peak Bandwidth)；Roofline Gap = 1 - Measured FLOPS / Roofline Ceiling。kernel-sgemm.md:108-110 列层次化 roofline 的两条斜线：DRAM 带宽约 1800 GB/s（靠 Block 级分块突破）、Shared Memory 带宽约 14976 GB/s（靠线程级分块突破）。kernel-reduction.md:118-123 给出 AI 定义与 Reduction 的 AI = 0.25 FLOP/Byte，并称其远小于 C500 的算力带宽比 8.53 FLOP/Byte，因此 Reduction 属带宽受限；glossary.md:55 把 Transaction 定义为一次 128B 内存传输（对应一个 L2 Cacheline）。
- id: scope-conflicts-and-boundaries
  kind: doc
  section: 口径冲突、适用边界与待核实
  scope:
    platforms:
    - c500
  evidence:
  - summary-formulas
  - reduction-roofline
  - sgemm-roofline
  - evidence-manifest
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L54-L66; metax_kernelopt_wiki/wiki/guide/kernel-reduction.md#L108-L123; metax_kernelopt_wiki/wiki/guide/kernel-sgemm.md#L104-L110; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 这些公式与常数是本地源仓的文档口径，定位为公开硬件卡 [matrix-compute](../../../metax/hardware/guides/matrix-compute.md)、[c500](../../../metax/hardware/guides/c500.md)、[memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md) 与 runbook [compute-bound](../runbooks/compute-bound.md) 的公式来源与源内冲突汇总，不构成新推导：(1) 公开卡已给出 29.952 TFLOPS@1125 MHz / 25.426 TFLOPS@955 MHz 的 inferred 推导（matrix-compute:290、c500:157、memory-hierarchy:201），本卡的 2048 FLOP × 104 AP × 4 PEU / 32 cycles × 1125 MHz ≈ 29.95 TFLOPS 只是同一公式的算术核对，不能写成核定峰值或实测性能，也不等于标称 FP32；(2) 14976 GB/s 是公开卡已记录的 Shared Memory 按 1125 MHz 推导峰值（c500:155、memory-hierarchy:199）、1800 GB/s 是源页 DRAM 斜线口径，二者是模型斜线而非实测带宽；(3) kernel-reduction 的 ridge 8.53 FLOP/Byte 与公开卡按既有带宽包络推导的 ridge 口径不同，源页未调和；(4) 源页未给 C550/C600U 的同类公式或测量，本卡只绑定 C500 上下文；(5) 源页取 1125 MHz，公开卡并列 1125 MHz runtime-observed 与 955 MHz 文档口径（c500:149、memory-hierarchy:198），频率假设直接影响数值。引用时必须写明公式、输入常量、来源卡片与“源内推算/口径冲突”属性。本卡来源为本地源仓 Markdown，未做硬件测量。
---
# C500 峰值算力公式、Roofline 口径与术语：源仓推算示例与冲突提示

**直接结论：29.952/25.426 TFLOPS 与 14976/12712.96 GB/s 等数值已在公开硬件卡中作为 inferred 推导给出；本卡定位为本地源仓公式原文、ingredients 与源内冲突/缺口汇总，不把它们重新包装成新推导或实测值。**

本卡是公开硬件卡 [matrix-compute](../../../metax/hardware/guides/matrix-compute.md)、[c500](../../../metax/hardware/guides/c500.md)、[memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md) 与 runbook [compute-bound](../runbooks/compute-bound.md) 的公式来源补充：公开卡保留推导数值、性能指标口径与排障边界；本卡记录本地源仓 `metax_kernelopt_wiki` 中的公式出处、roofline 定义与源内冲突，便于核对引用来源，全部是文档公式与口径，不是硬件实测。

## 峰值算力公式与推算示例

源仓 `SUMMARY.md:59` 写：

`峰值算力 = fmma_flops × 104 AP × 4 PEU / (32 cycles / 1125 MHz)`

其中 ingredients 来自 `gemm-optimization.md:81-83`：

- 一条 `16×16×4` FP32 MMA 的计算量：`16 × 16 × 4 × 2 = 2048` flops；
- `fmma` 需要 `32 cycles`；
- 104 AP，每 AP 4 PEU（共 416 PEU）。

按源仓数字代入：

`2048 × 104 × 4 / (32 / 1.125e9) = 2048 × 416 × 1.125e9 / 32 ≈ 29.95 TFLOPS`

**这是算术推算示例，不是实测，也不是核定峰值。** 源页没有说明 `fmma` 32 cycles 是否随 dtype（FP32/FP16/BF16/INT8）变化，也没有给出 `fmma_flops` 对不同 MMA 形状的定义；公式隐含的是 16×16×4 FP32 示例。公开硬件卡 [matrix-compute](../../../metax/hardware/guides/matrix-compute.md)、[c500](../../../metax/hardware/guides/c500.md)、[memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md) 已列有同一公式的 inferred 推导与 1125/955 MHz 两档数值，查数/引用性能口径时应优先看这些公开卡；本卡只补公式出处与假设。与公开卡 [compute-bound](../runbooks/compute-bound.md) 中已有的实测/ridge 口径比较时，必须说明这里是公式假设推算、那里是库/实现测量，二者不是同一口径。

## Roofline、带宽斜线与指标公式

源仓 `SUMMARY.md:57-65` 与 `glossary.md:45-55` 定义：

- `AI = FLOPs / Bytes`
- `HFU = 实测性能 / 峰值性能`
- `MFU = 模型实际计算利用率`（源页备注与矩阵乘法实测利用率正相关）
- `Bandwidth Utilization = Achieved Bandwidth / Peak Bandwidth`
- `Compute Gap = 1 - Measured FLOPS / Peak FLOPS`
- `Bandwidth Gap = 1 - Achieved Bandwidth / Peak Bandwidth`
- `Roofline Ceiling = min(Peak FLOPS, AI × Peak Bandwidth)`
- `Roofline Gap = 1 - Measured FLOPS / Roofline Ceiling`

层次化屋顶线（`kernel-sgemm.md:108-110`）有两条关键斜线：DRAM 带宽约 **1800 GB/s**（靠 Block 级分块突破），Shared Memory 带宽约 **14976 GB/s**（靠线程级分块突破）。其中 14976 GB/s 已由公开卡 [c500](../../../metax/hardware/guides/c500.md)（:155）与 [memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)（:199）作为 1125 MHz 下的 inferred 推导列出（955 MHz 时为 12712.96 GB/s），本卡只是记录该斜线的源页出处。

`kernel-reduction.md:118-123` 给出 `AI = FLOPs / Byte`，并写 Reduction 的 AI = **0.25 FLOP/Byte**，远小于 C500 的算力带宽比 **8.53 FLOP/Byte**，因此 Reduction 属带宽受限。`glossary.md:55` 把 Transaction 定义为一次 128 B 内存传输（对应一个 L2 Cacheline）。

## 口径冲突、适用边界与待核实

- **公式来源而非新推导**：29.95 TFLOPS 依赖 2048 FLOP、32 cycles、416 PEU、1125 MHz 四个假设；公开卡 matrix-compute.md:290、c500.md:157、memory-hierarchy.md:201 已有 29.952/25.426 TFLOPS 的 inferred 推导，本卡仅记录公式原文与假设，任一假设变化都会改变结果，不能作为产品峰值或优化目标下限。
- **斜线 ≠ 实测带宽**：14976/12712.96 GB/s 已是公开卡 c500:155、memory-hierarchy:199 的 inferred 推导，1800 GB/s 是源页 DRAM 斜线；公开卡中已有的读带宽包络是另一口径的观测，不能直接混比或用来证明已达到/未达到峰值。
- **ridge 冲突**：源页的 8.53 FLOP/Byte 与公开卡按既有带宽包络推导的 ridge 口径未调和；引用 ridge 时必须同时写明 Peak FLOPS 与 Peak BW 的取值来源。
- **频率口径**：源公式用 1125 MHz；公开卡 c500.md:149 与 memory-hierarchy.md:198 已并列 1125 MHz（runtime-observed）与 955 MHz（文档口径）及各自推导值，两种频率假设直接影响峰值数值，引用时必须标明所用频率。
- **芯片范围**：这些源文件只给 C500 上下文（104 AP/4 PEU/1125 MHz）；C550/C600U 没有同源公式或测量，本卡不声明其适用。
- **证据边界**：本卡依赖本地源仓 Markdown，只有路径、SHA-256 和行段；未在硬件上重新计算或测量。

## 相关卡

- [matrix-compute](../../../metax/hardware/guides/matrix-compute.md)：FP32 MMA 峰值 29.952/25.426 TFLOPS 推导、fmma 32 cycles 与性能口径；查公开推导时先跳转这里。
- [c500](../../../metax/hardware/guides/c500.md)：C500 频率、Shared/L2/HBM 峰值口径与资源约束。
- [memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)：带宽/时钟口径与 14976/12712.96 GB/s 推导。
- [compute-bound](../runbooks/compute-bound.md)：GEMM 排障流程与实测/ridge 口径。
- [maca-wave-reduce-and-32lane-counterexamples](maca-wave-reduce-and-32lane-counterexamples.md)：与 reduction ridge/AI 相关的 64-lane 归约反例。
