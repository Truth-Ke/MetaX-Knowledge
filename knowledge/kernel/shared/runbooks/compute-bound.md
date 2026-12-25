---
type: Runbook
title: Compute-bound 内核：GEMM Roofline 与 MMA 利用
description: 运行时间随 FLOPs 而非字节变化的预填充 GEMM/attention/卷积需要 compute-pipe duty 与同形状基线证明，而非仅高 AI。记录 C500 实测 FP32 7.37 TFLOPS 的边界、MMA 菜单/峰值口径冲突、反例与停止条件。
tags:
- task.debugging
- task.optimization
- topic.performance
- topic.operators
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/compute-bound.md
  locator: wiki/patterns/compute-bound.md
- key: device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L11-L51
  locator: sources/experiments/exp-c500-device-query.md#L11-L51
- key: matmul-exp
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-gpubenchmark-matmul.md#L11-L29
  locator: sources/experiments/exp-c500-gpubenchmark-matmul.md#L11-L29
- key: gemm-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-gemm-optimization.md#L12-L22
  locator: sources/docs/metax-gemm-optimization.md#L12-L22
- key: trace-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-trace-report.md#L16-L27
  locator: sources/docs/metax-trace-report.md#L16-L27
- key: c500-guide
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L13-L26
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L13-L26, L250-L262
aliases:
- pattern-compute-bound
- compute-bound
- gemm-roofline
- mma-utilization
- fp32-matmul
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- compute-gap
- mma-duty-low
- wrong-pipe-or-tile
steps:
- 用同形状/dtype/library 基线计算 FLOPs 与时间，确认算术强度 I 与 roofline ceiling；区分 peak 假设来源。
- 检查 compute-pipe duty：mma_pct/ap_mma_duty（tensor 路径）、mte_pct、vls/l2c duty、nop/real_ipc、conflict、occupancy 与 tail 指标。
- 若 tensor kernel 的 mma_pct<1 且 ap_mma_duty<3，先修复 MMA 路径/指令选择，而非放大 tile。
- 排除 operand 复用不足、shared 喂料/bank conflict、依赖/issue 气泡、转换/divmod 指令税、低 occupancy、tail 与基线不匹配；最后才比较 tile/stage/split-K。
exit_criteria:
- 目标 shape/dtype 下 kernel 实际使用预期 compute pipe，且相对同形状基线/理论 roof 的差距能由已测因素解释。
- 报告明确 peak 口径与测量限制；不以 datasheet 或跨 dtype 数字计算百分比。
rollback: 回退到已验证 tile/MMA 实现；不要把不同 shape/dtype/库的数字当同口径回归基线。
claims:
- id: measured-and-conflicts
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
  evidence:
  - matmul-exp
  - device-query
  - gemm-notes
  - old-wiki
  locator: sources/experiments/exp-c500-gpubenchmark-matmul.md#L11-L29; wiki/patterns/compute-bound.md
  note: C500 FP32 matmul 实测 0.291439 ms、7.37 TFLOPS（gpuBenchmark matrixMulti-f32，PASS；工具 flops 单位标注有误已换算）；记录强调这是库/实现测量而非 C500 FP32 峰值，不能与 mctlassEx 数字直接比。旧 Wiki 据 1558 GB/s 推 ridge≈4.74 FLOP/B，而另一教程称 8.53 FLOP/Byte，口径未调和；旧 Wiki 还记录 MMA 菜单（16x16x4f32 2048 FLOP、fmma 32 cycles；16x16x16f16/bf16/i8；16x16x32i8 等）与 104 AP×4 PEU，来自来源摘要，未本仓复测。
- id: pipe-and-baseline
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - old-wiki
  - trace-notes
  - gemm-notes
  - c500-guide
  - device-query
  locator: wiki/patterns/compute-bound.md; sources/docs/metax-gemm-optimization.md#L12-L22; c500-optimization-guide.md#L13-L26
  note: 旧 Wiki 记录 trace 指标阈值（mma_pct<1 且 ap_mma_duty<3 表示 tensor core 未用；mte_pct>30 指示 MTE path；nop>10 或 real_ipc<10 且无访存压力为 latency 信号；dpc_compute_imbalance>20% 为 tail）；本地 c500 guide 表列 SM=104、64 cores/SM、warp 64、64KB shared，但旧 Wiki 指其中 108/6912 等字段存在 A100 遗留冲突，峰值仅按同 dtype/同形状实测比较。
gaps: []
---
# Compute-bound 内核：GEMM Roofline 与 MMA 利用

## 症状与触发条件

- 时间随 FLOPs 而非字节增长：大 M 预填充 GEMM、长 query attention prefill、卷积，或已在内存 roofline 附近但仍低 compute 利用率。
- 低 SOL 单独不证明 compute-bound；必须看到 compute pipe duty（tensor 路径看 MMA，FP32 看 FMA/vector）、高于 machine ridge 的算术强度，以及不能用 memory/occupancy/tail 解释的 compute gap。

## 诊断证据与机制

### Roofline 与实测边界

- `I = FLOPs / bytes`；`roofline ceiling = min(peak FLOPS, I × peak BW)`；`compute gap = 1 - measured/peak`；`roofline gap = 1 - measured/ceiling`。
- 旧 Wiki trace 字段：`case_flops`、`case_bandwith`（工具拼写）、`case_I`、`case_VL1_I`、`case_L2C_I`、`MAX_Flops_base`、`MAX_Bandwith`、`hbm_ridge_intensity`；`selected_peak` 在有 MMA 证据的 tensor-like kernel 用 MMA-FP16，否则用 FMA。
- **C500 FP32 matmul 实测**：`exp-c500-gpubenchmark-matmul.md:11-29` 记录 0.291439 ms、7.37 TFLOPS（`matrixMulti-f32`，PASS；工具打印的 flops 单位有误，已按 MFLOP/s 换算）。**这是库/实现测量，不是 C500 FP32 峰值**；不能与 mctlassEx 数字直接比较。相对 1558 GB/s 读包络推出 ridge≈4.74 FLOP/B（推断）；旧 Wiki 另称 8.53 FLOP/Byte（不同峰值假设，未调和），二者不可混用于同一比较。
- 运行时设备：104 AP×4 PEU（`exp-c500-device-query.md:11-51`）；旧 Wiki 称一 C500 64-lane wave 执行一个 MMA；`16x16x4f32`（2048 FLOP，`fmma` 32 cycles）与 bf16/f16 `16x16x16`、i8 `16x16x16/32` 的 K 与指令成本不同（来源摘要，未本仓实测）。FP32→BF16 转换在 MACA 为软件路径（旧 Wiki 记录），内循环转换有指令税。

### 指标与判定

| 信号 | 含义 | 旧 Wiki 阈值约定 |
|---|---|---|
| `cycle_mma_pct`、`ap_mma_duty_pct` | MMA 指令占比/占用 | tensor kernel `mma_pct < 1` 且 `ap_mma_duty < 3` = tensor core 未被使用 |
| `mte_pct > 30`、`ap_mte_duty > 15` | 时间在内存搬运引擎 | 归 memory/mte 路径，非 compute |
| `vls_duty_pct`、`l2c_duty_pct` | 向量访存/L2 pipe | >50 = memory pressure |
| `real_ipc`、`nop_pct` | 发射率/气泡 | `nop_pct > 10` 或 `real_ipc < 10` 且无访存压力 = latency 信号 |
| `dpc_compute_imbalance > 20%` | DPC 级不均 | load/tail 问题 |
| `case_flops / time` | 实际 FLOP/s | 与**同形状**库基线比，不与 datasheet 比 |

`dur=4` 在 CycleTrace 中是 issue slot，不是 latency；不要从 MMA 指令显示时长计算 MMA 效率。

## 处置步骤

1. 选择同 shape/dtype/layout/SDK/warmup/入口的库基线，计算 FLOPs/s 与 I；确认 peak 口径，不混用 FP32 实测与 BF16 理论峰值。
2. 读 pipe duty：若 tensor kernel 没走 MMA（`mma_pct`、`ap_mma_duty` 极低），先修指令/MMA 路径；FP32 路径不得期望达到 BF16 MMA 吞吐。
3. 检查 operand 复用（naive GEMM 0.25 FLOP/B，block tiling `BM*BN/(2*(BM+BN))`、thread tiling 2 FLOP/B；旧 Wiki 公式）与 shared 喂料：`bsm_pct`、bank conflict、`shared_memory_efficiency`。
4. 看依赖/issue 气泡、转换/divmod/地址指令税、occupancy 与 tail；逐项 A/B，不用大 tile 掩盖缺 MMA。
5. 必要时再调整 tile/stage、swizzle、split-K、量化 MMA 形状或 epilogue fusion；不改 peak 定义。

## 退出条件与回滚

- 退出条件：确定 compute pipe 实际在工作，且相对同形状基线/roof 的差距可归因于已测因素；修复后正确性与同口径计时通过。
- 回滚：回退到已验证 MMA/tile 实现；不把不同 dtype/形状/库的数字当基线。

## 反例与停止条件

- **反例：高 FLOPs 或高 AI 即 compute-bound。** 仍可能是依赖、tail、bank conflict 或 occupancy。
- **反例：把 7.37 TFLOPS 当 C500 FP32 峰值或与 BF16 比较。** 它是实测库 matmul；FP32 MMA K=4 与 BF16 K=16，SIMT 无 MMA。
- **反例：把 108 SM 当 AP 数。** `c500-optimization-guide.md:13-26` 写 104 SM（另含 6,912 cores 等可能 A100 遗留字段），运行时查询为 104 AP、416 PEU。
- **反例：C550 无测量却给百分比峰值。** 只能家族继承 104 AP/MMA 表/ridge 作起点，需重测。
- **停止条件：** 未说明并对齐 peak 口径、未做同形状基线前，停止报告 compute-bound 百分比。

## 源仓补充证据

本地源仓 `metax_kernelopt_wiki` 的峰值算力公式、Roofline/术语口径、推算示例与口径冲突另见补充卡 [maca-peak-formula-and-roofline-notes](../guides/maca-peak-formula-and-roofline-notes.md)；本卡原有公共来源、诊断步骤与 claims 保持不变。

## 参考与旧链接

- 旧 Wiki 页面：[compute-bound](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/compute-bound.md)（`pattern-compute-bound`，`confidence: source-reported`）
- 相关卡：[memory-bound](memory-bound.md)、[shared-memory-pressure](shared-memory-pressure.md)、[register-pressure](register-pressure.md)、[wave-tail](wave-tail.md)、[shared-memory-tiling](../optimizations/shared-memory-tiling.md)、[fine-grained-quantization](../optimizations/fine-grained-quantization.md)

## 旧链接保留

- [pattern-pipeline-stalls](pipeline-stalls.md)
- [hw-matrix-compute](../../../metax/hardware/guides/matrix-compute.md)
- [hw-c500](../../../metax/hardware/guides/c500.md)
- [kernel-grouped-gemm](../operators/grouped-gemm.md)
