---
type: Runbook
title: Atomic 竞争与模拟原子操作
description: 原子操作型 kernel 慢于字节/FLOP 预期且随写同一地址线程数恶化。记录按输出元素计数、profiler 无专用 atomic 计数器、A/B 判别、模拟 atomic 的来源报告性质与 block 归约替代。
tags:
- task.debugging
- task.optimization
- topic.parallelism
- topic.memory
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/atomic-contention.md
  locator: wiki/patterns/atomic-contention.md
- key: hw-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-hw-limitations.md#L16-L27
  locator: sources/docs/metax-c500-hw-limitations.md#L16-L27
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
- key: device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L11-L51
  locator: sources/experiments/exp-c500-device-query.md#L11-L51
- key: gptq-marlin
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/gptq_marlin.cuh#L58-L110
  locator: kernel/gptq_marlin.cuh#L58-L110, L330-L334
- key: store-kv
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/store_kv.cu#L170-L195
  locator: op/store_kv.cu#L170-L195（dispatch 调用 v8）
- key: commit-f03
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/f03ec0122fa7.md#L1-L40
  locator: sources/commits/mcoplib/f03ec0122fa7.md#L1-L40
aliases:
- pattern-atomic-contention
- atomic-contention
- atomic-emulation
- split-k-atomic
- gptq-atomic-cache
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- atomic-slowdown
- contention-with-partitions
- nondeterministic-output
steps:
- 统计每个输出元素的 atomic 数、热点地址数、每地址写者数、宽度/dtype 与所在阶段（epilogue/scatter/scheduler）。
- 用 mcTracer/CycleTrace 看间接信号（l2c_duty_pct、DNOC write/latency、nop/real_ipc）；注意 trace 合同没有 atomic 专用计数器。
- 做 A/B：同一形状把逐线程 atomic 改为 block reduction+每 block 一次 atomic 或 partial buffer 确定性归约，比较时间与全局写字节。
- 按 dtype 实测（int32/fp32/bf16）：不要假定模拟成本对所有 atomic 相同。
exit_criteria:
- atomic 计数/热点地址与 A/B 表明 contention 或模拟成本是主因（或确认非主因）。
- 需要确定性时使用 partial buffer/host memset+reduce；不把 atomic 顺序变化留在精度 gate。
rollback: 回退到确定性 partial buffer 或非 atomic epilogue；不要通过放宽容差掩盖 atomic 顺序带来的低位漂移。
claims:
- id: count-and-ab
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - old-wiki
  - hw-notes
  - trace-notes
  - gemm-notes
  locator: wiki/patterns/atomic-contention.md; sources/docs/metax-c500-hw-limitations.md#L16-L27; sources/docs/metax-trace-report.md#L16-L27
  note: 旧 Wiki 记录：C500 上 atomic 部分由软件模拟（来源报告/经验，不是逐指令实测）；trace 合同无 atomic 专用计数器，只能在 l2c_duty_pct、DNOC 请求/延迟、nop/real_ipc 间接观察。gemm-optimization 摘要记录 split-K atomic 模式无 workspace 但结果依赖顺序/竞争随分区增长，reduction 模式用 C[1..nk]+归约，确定性但多流量与一步归约；无 crossover 时间。
- id: local-atomic-sites
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - gptq-marlin
  - store-kv
  - commit-f03
  - device-query
  locator: kernel/gptq_marlin.cuh#L58-L110, L330-L334; op/store_kv.cu#L170-L195; sources/commits/mcoplib/f03ec0122fa7.md#L1-L40
  note: 本地 mcoplib 39511c53 kernel/gptq_marlin.cuh 提供 pack_atomic_cache/pack_atomic_cache_const（L58,107）并在 L330-334 launch；op/store_kv.cu 的 v8 路径为非 atomic 量化写入。旧 Wiki 记录 GPTQ split-K 初始化/zero-point 修复 f03ec0122fa7；设备查询 C500 104 AP/wave64 提供并行度背景，但本仓无 atomic microbenchmark。
gaps: []
---
# Atomic 竞争与模拟原子操作

## 症状与触发条件

- kernel 带 atomic 时明显慢于字节/FLOP 估算，且随线程/分区写同一地址增长而恶化。
- 典型位置：split-K GEMM epilogue、MoE scatter/combine、histogram/top-k 累加、bias/scale 累加、persistent tile counter、任何“加 partial 结果”。
- 需要确定性的场景：结果随运行变化或精度 gate 偶发失败。

## 诊断证据与机制

旧 Wiki 记录的核心假设是：**C500 上部分 atomic 由软件模拟**（compare-exchange 循环/运行时调用会增加 L2 流量和串行化；来源报告/经验，未逐指令验证）。不要把它当成所有 atomic（尤其 int32）的成本结论；特定 op 的 ISA 需实测。

**先量化四件事：**

| 量 | 为何重要 |
|---|---|
| 每输出元素 atomic 数 | 决定性缩放因子；每 block 一次通常可忽略，每元素一次则主导 |
| 不同热点地址数 | 单计数器/单 bias 向量串行；per-tile 缓冲分散 |
| 每地址写者数 | 随 writer 数增长；block reduction 可降为每 block 一次 |
| atomic 宽度/dtype 与阶段 | int32 通常最便宜；fp32/bf16 add 可能模拟更贵；epilogue/scatter/scheduler 的修法不同 |

**Profiler 边界**：MACA trace 合同没有 atomic 专用计数器。间接信号包括 `l2c_duty_pct`、DNOC write 请求、`dnoc_read_avg_latency`、`nop_pct`/`real_ipc` 与 `avg_cycles_per_load/store > 2`（旧 Wiki pattern 记录的阈值约定）；这些只是线索，不是证明。决定性方法是 **A/B**：同一形状把逐线程 atomic 换成 block reduce + 每 block 一次 atomic，或换成 per-split partial buffer 归约，比较时间与全局写字节。

本地固定源码可见 atomic/cache 相关站点：`kernel/gptq_marlin.cuh:58,107` 的 `pack_atomic_cache` / `pack_atomic_cache_const`（330-334 launch）；`op/store_kv.cu` v8 量化写入则无 atomic。GEMM notes 记录 split-K 的 atomic 模式（无 workspace、顺序不定、竞争随分区增）与 reduction 模式（`C[1..nk]` + `CalcDstReduction`、确定性、多流量与归约），但没有给出 crossover 时间。

## 处置步骤

1. 按阶段列 atomic 站点与每输出计数、地址分布、写者数、dtype。
2. 先做数值/确定性检查：重复运行是否低比特漂移？precision gate 是否偶发失败？
3. 构造 A/B：block 内用 16-lane/64-lane 归约（见 wave-reduction）合并为每 block 一次 atomic；或用手写 partial buffer + 第二归约 kernel。比较时间、Global Write bytes、L2 duty/latency。
4. 如果两者都接近内存包络/roofline，则 atomic 不是 limiter；回到 memory/compute/wave-tail 诊断。
5. 若需确定性，采用 partial buffer + 确定性 reduce（或 host memset + 独立 copy/reduce），不依赖 atomic 顺序。

## 退出条件与回滚

- 退出条件：A/B 表明修改 atomic 热点后时间或稳定性改善，且数值/精度通过；或证据显示 atomic 非限制因素并转向其他根因。
- 回滚：恢复原实现或采用确定性 partial 归约；不要用放宽精度阈值消除原子顺序差异。

## 反例与停止条件

- **反例：所有 atomic 都慢/都模拟。** 每 block 一次可能可忽略；按 op/dtype 实测。
- **反例：看到 epilogue 慢就归因 atomic。** 可能是 partial 128 B 写 RMW、读回输出或 occupancy；检查写模式。
- **反例：把所有 atomic 换成第二 kernel 一定更快。** 额外 launch、workspace 与流量在小输出上可能更差——split-K reduction 模式正是这种代价。
- **反例：C500 模拟说法是 C550 实测事实。** C550 无 atomic 模型测量；仅作为家族继承待验证起点。
- **停止条件：** 没有每输出计数与 A/B/确定性验证前，不把性能或漂移归因于 atomic contention。

## 参考与旧链接

- 旧 Wiki 页面：[atomic-contention](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/atomic-contention.md)（`pattern-atomic-contention`，`confidence: source-reported`）
- 相关卡：[split-k](../optimizations/split-k.md)、[wave-reduction](../optimizations/wave-reduction.md)、[split-k-accumulation-drift](split-k-accumulation-drift.md)、[reduction-bottleneck](reduction-bottleneck.md)、[memory-bound](memory-bound.md)、[moe-expert-imbalance](moe-expert-imbalance.md)

## 旧链接保留

- [pattern-wave-tail](wave-tail.md)
- [hw-c500](../../../metax/hardware/guides/c500.md)
- [hw-memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)
- [kernel-quantization](../operators/quantization.md)
