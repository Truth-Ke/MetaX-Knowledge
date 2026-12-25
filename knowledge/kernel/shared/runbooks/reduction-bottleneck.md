---
type: Runbook
title: Reduction 瓶颈：shuffle、共享 partial 与 atomic
description: 归约密集 kernel 慢于字节预期或半数 wave 出错时，先区分宽度错（32 vs 64）、长依赖链与原子竞争；记录 mcoplib 16-lane 子组/两级归约源码、C500 实测包络、反例与验证。
tags:
- task.debugging
- task.optimization
- topic.operators
- topic.performance
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/reduction-bottleneck.md
  locator: wiki/patterns/reduction-bottleneck.md
- key: device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L11-L51
  locator: sources/experiments/exp-c500-device-query.md#L11-L51
- key: mem-exp
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-gpubenchmark-memory.md#L11-L38
  locator: sources/experiments/exp-c500-gpubenchmark-memory.md#L11-L38
- key: arch-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L17-L41
  locator: sources/docs/metax-c500-architecture.md#L17-L41
- key: hw-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-hw-limitations.md#L16-L27
  locator: sources/docs/metax-c500-hw-limitations.md#L16-L27
- key: swiglu-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_swiglu_dq.cu#L88-L101
  locator: op/moe_swiglu_dq.cu#L84-L101
- key: ln-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/layernorm_kernels.cu#L275-L290
  locator: op/vllm/layernorm_kernels.cu#L275-L290
- key: int8-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/int8_quant_kernels.cu#L252-L276
  locator: op/int8_quant_kernels.cu#L252-L276
- key: gate-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/moe_softmax_topk.cuh#L1058-L1073
  locator: kernel/moe_softmax_topk.cuh#L1058-L1073
- key: c500-guide
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L705-L730
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L705-L730
- key: c600-guide
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L13-L37
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L13-L37, L1165-L1263
aliases:
- pattern-reduction-bottleneck
- reduction-bottleneck
- warp-shuffle-bottleneck
- shared-partials
- bitonic-topk
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- half-wave-wrong-values
- reduction-slower-than-bytes
- low-throughput-small-rows
steps:
- 先核对 wave 宽度与 mask/width：C500/C600U 为 64-lane、64-bit mask；32-bit mask 或 width 错配先判为正确性 bug。
- 看指标：nop/real_ipc、bsm_pct/shared efficiency、conflict cycles、gvm/vls duty、dpc/wif；区分依赖链、shared partial、全局 atomic 与 occupancy/tail。
- 对大行先算 roofline/实测 GB/s（如 thrust 1464 GB/s 包络）；小行/少行检查 occupancy/tail 而非强改 shuffle。
- 按需用 16-lane 子组归约+leader 合并、向量化/coarsen、fusion、persistent/多行 per block；atomic 改为 block/partial 归约。
exit_criteria:
- 在目标芯片/形状上归约结果与参考一致且延迟/吞吐改善，或确认已达内存/包络并停止调 shuffle。
- mask/width/active lane 匹配，无半 wave 错误。
rollback: 回退到已验证 reduction 实现；不要用容差掩盖半 wave 或 mask 错误。
claims:
- id: local-reductions
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - swiglu-src
  - ln-src
  - int8-src
  - gate-src
  - device-query
  locator: op/moe_swiglu_dq.cu#L88-L101; layernorm_kernels.cu#L275-L290; int8_quant_kernels.cu#L252-L276; moe_softmax_topk.cuh#L1058-L1073; exp-c500-device-query.md#L11-L35
  note: 本地 mcoplib 39511c53：moe_swiglu_dq.cu warp_absmax 用 64-bit mask 与 __shfl_down_sync_16 四步 + 组内广播 + xor16/32；layernorm_kernels 仅 LANES_PER_ROW==16 用 __shfl_down_sync_16，窄组保留通用 xor；int8_quant 用 sm_max 两层 16-lane + __syncthreads；moe_softmax_topk.cuh L1058-1073 做 16-lane max+sum shuffle 归约。设备查询 wave_size=64。
- id: envelope-and-claims
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - old-wiki
  - mem-exp
  - arch-notes
  - hw-notes
  - c500-guide
  - c600-guide
  locator: wiki/patterns/reduction-bottleneck.md; sources/experiments/exp-c500-gpubenchmark-memory.md#L11-L38; c500-optimization-guide.md#L705-L730; c600-optimization-guide.md#L20, L1165-L1263
  note: C500 实测 thrust_reduce_i32 1464 GB/s≈读取包络 1558 的 94%（单机单次限制）；旧 Wiki 记 reduction AI 约 0.25 FLOP/B、C500 shuffle 延迟高与 __warp_reduce_sum 建议（来源报告）。本地 c500 guide L715 记 subgroup shuffle 比 smem tree 快 2-3x（来源报告）。本地 c600 guide L20/L1165-1263 记 C600-U moe_softmax_topk 192→277 GB/s、关键路径 shuffle 32→3（仅 C600-U）。
gaps: []
---
# Reduction 瓶颈：shuffle、共享 partial 与 atomic

## 症状与触发条件

- 归约密集 kernel（RMSNorm/LayerNorm、softmax、sum/mean/argmax、attention LSE/combine、MoE token 归约）耗时远超字节预期，或改 reduction 后半个 wave 数值错误。
- 三种问题共用症状，必须分开：
  1. **宽度错**：64-lane wave 用了 32-lane mask/width（正确性+性能）。
  2. **长依赖链**：log2 步、shared 往返、barrier。
  3. **竞争**：全局 atomic 或 shared 热点（见 atomic-contention）。

## 诊断证据与机制

### 硬件与源码

- C500 wave=64（`exp-c500-device-query.md:11-35`），C600U 亦 64；每 wave 映射 PEU、线程到 lane（16 lanes/PEU，`metax-c500-architecture.md:17-41`）。shuffle width 必须为 2 的幂且 ≤warpSize；C500 上 shuffle/vote mask 为 64-bit（`0xffffffffffffffffULL`）。
- 旧 Wiki 指出 16-lane 子组最实用：每 wave 4 组；16-lane 4 步（8/4/2/1） vs 64-lane 6 步；4 个独立 token/group 归约可并行，shared leader 仅 4 个。
- 本地 mcoplib 39511c53 实例：
  - `op/moe_swiglu_dq.cu:84-101`：`#define WARP 64`，`warp_absmax` 用 `__shfl_down_sync_16` 四步 + `__shfl_sync(..., threadIdx.x & 48, 64)` 广播 + xor 16/32 合并。
  - `op/vllm/layernorm_kernels.cu:275-290`：仅 `LANES_PER_ROW==16` 用 `__shfl_down_sync_16` 再广播；更窄（如 8）必须用通用 xor，否则跨入相邻行。
  - `op/int8_quant_kernels.cu:252-276`：16-lane down → `sm_max[group]` → `__syncthreads` → 二次 16-lane 归约。
  - `kernel/moe_softmax_topk.cuh:1058-1073`：16-lane max/sum shuffle 归约。
- 本地 `c500-optimization-guide.md:705-730` 记录 subgroup shuffle 归约比 shared memory tree 快 2-3x（来源报告；同页说 hidden==128 单组时 smem tree 仍作 fallback）。

### 判定指标与包络

| 信号 | 读法 |
|---|---|
| `avg_cycles_per_instruction`、`real_ipc`、`nop_pct > 10` | 串行跨 lane 链或 barrier 等待，不是带宽 |
| `bsm_pct > 30`、`shared_memory_efficiency_pct < 80` | shared partial 成本/银行冲突 |
| `gvm_pct`、`vls_duty_pct` | 是否实际 memory-bound；大行 reduction AI 约 0.25 FLOP/B 通常 memory-bound |
| `avg_conflict_cycles_per_inst > 0.5` | partial 数组冲突，pad/swizzle |
| `dpc_compute_imbalance > 20%`、`wif` 季差 | 一行一 block 的调度/尾部 |
| 半 wave 垃圾/cos 降 | 32-bit mask/width 错 |

**包络反证**：C500 实测 `thrust_reduce_i32` 达 **1464 GB/s**（`exp-c500-gpubenchmark-memory.md:11-38`，约为 1558 GB/s 读包络的 94%），说明大行 reduction 可以达到内存包络，不能一概归因“shuffle 太慢”。C600-U 本地指南 `L1165-1263` 记录 `moe_softmax_topk` 从串行 argmax 改双调网络、关键路径 shuffle 32→3、192→277 GB/s——是 C600-U 的延迟链案例，不是 C500 阈值。本仓无 C500 reduction profiler trace。

## 处置步骤

1. 先检查正确性：mask literal 是否 64-bit、width 是否匹配组大小（8/16/32/64）、active lane 是否精确；`__shfl_*_sync` 不可有未命名 divergent lane。
2. 计算形状/字节下界与有效 GB/s；大行已接近 1558 GB/s 包络则停止优化 shuffle。
3. 对串行链：A/B 16-lane 子组 vs 64-lane/共享内存树；尝试 `__warp_reduce_sum()`（若 SDK 提供）或 vectorized load 2-4 元素/线程后再归约。
4. 对 shared partial：检查 bank conflict、padding/swizzle，减少 barrier；或改纯 shuffle leader 合并。
5. 对小行少行：看 grid<104、occupancy、tail；考虑多行/block、persistent 调度与 fusion（norm+residual+quant、softmax+write）。
6. 对 atomic：按 atomic-contention 改为 block partial + 一次 atomic 或确定性 per-block reduce。

## 退出条件与回滚

- 退出条件：目标形状/芯片上数值与参考一致（覆盖半 wave/divergence），且延迟/吞吐改善或确认已达内存包络。
- 回滚：恢复原 reduction 与 mask/width；不要通过调大容差掩盖半 wave 错误。

## 反例与停止条件

- **反例：reduction 慢皆因 shuffle 延迟。** 1464 GB/s 库归约达读包络；先量字节与依赖链。
- **反例：32-lane 代码在 C500 正确。** `0xffffffff` 只覆盖半 wave，旧 Wiki 记录“half of a C500 wave is abnormal”。
- **反例：把 16-lane shuffle 用于 8-lane 组。** 会跨入相邻行；本地 layernorm 源码注释明确宽度限制。
- **反例：从 CycleTrace `dur` 推 shuffle 延迟或外推 C600-U 数字。** `dur=4` 是 issue slot；C600 192→277 仅 C600-U。
- **停止条件：** mask/width/active lane 未经 64-lane 边界测试，或大行未与读包络比较前，不宣称 reduction 优化结论。

## 源仓补充证据

本地源仓 `metax_kernelopt_wiki` 的 Shuffle 延迟/内置归约建议与源示例 32-lane 反例另见补充卡 [maca-wave-reduce-and-32lane-counterexamples](../guides/maca-wave-reduce-and-32lane-counterexamples.md)；本卡原有公共来源、症状/步骤与 claims 保持不变。

## 参考与旧链接

- 旧 Wiki 页面：[reduction-bottleneck](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/reduction-bottleneck.md)（`pattern-reduction-bottleneck`，`confidence: source-reported`）
- 相关卡：[wave-reduction](../optimizations/wave-reduction.md)、[atomic-contention](atomic-contention.md)、[memory-bound](memory-bound.md)、[vectorized-loads](../optimizations/vectorized-loads.md)、[thread-coarsening](../optimizations/thread-coarsening.md)、[epilogue-fusion](../optimizations/epilogue-fusion.md)

## 旧链接保留

- [pattern-low-occupancy](low-occupancy.md)
- [pattern-shared-memory-pressure](shared-memory-pressure.md)
- [hw-c500](../../../metax/hardware/guides/c500.md)
- [hw-maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)
- [kernel-rmsnorm](../operators/rmsnorm.md)
