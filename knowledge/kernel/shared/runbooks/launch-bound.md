---
type: Runbook
title: Launch-bound 负载与小 kernel 开销
description: 模型 step/算子链大部分时间 GPU 在 kernel 之间空闲。记录 timeline gap 判定、与 low-occupancy/tail/memory-bound 的区分、融合/持久/批处理手段，以及 corpus 无 C500 launch 微基准的限制。
tags:
- task.debugging
- task.optimization
- topic.runtime
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/launch-bound.md
  locator: wiki/patterns/launch-bound.md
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
- key: kernel-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L12-L28
  locator: sources/docs/metax-kernel-optimization.md#L12-L28
- key: c500-guide
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L250-L262
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L250-L262
aliases:
- pattern-launch-bound
- launch-bound
- small-kernel-overhead
- timeline-gap
- fusion
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- gpu-idle-between-kernels
- many-small-launches
- gap-dominates-step
steps:
- 用 mcTracer 读 traceEvents 的 kernel duration 与相邻事件 gap；先看整步而非单 kernel SOL。
- 区分：launch-bound（GPU 间空闲、多短 kernel）、low-occupancy（kernel 内驻留少）、wave-tail（末尾波次空）、memory-bound（时间≈字节/带宽）、benchmark 伪影（MACA_LAUNCH_BLOCKING/MXLOG/编译期）。
- 统计 step 内 kernel 数与总 busy/span/gap；优先融合最小 producer/consumer 对或批处理/grouped/persistent 调度。
- 检查 host dispatch/Python/.item()/sync、分配/拷贝；融合或持久 kernel 不自动消除 host 开销。
exit_criteria:
- step 的 gap 比例显著下降或确认瓶颈在别处；融合/批处理/持久化后正确性与数值通过。
- 报告区分单 kernel 时间与步级 gap，测量环境未开启扭曲 flag。
rollback: 回退到原算子链；若融合增加寄存器/共享内存导致更慢或依赖需全局同步，放弃该融合。
claims:
- id: timeline-first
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
  - device-query
  locator: wiki/patterns/launch-bound.md; sources/docs/metax-trace-report.md#L16-L27; sources/experiments/exp-c500-device-query.md#L11-L51
  note: 旧 Wiki 判定：多 kernel 且 duration≈inter-kernel gap 为 launch/dispatch bound；单个大 kernel 主导或只有小 gap 则不是。mcProfiler 只答 kernel 内部，mcTracer timeline 才答 kernel 间空闲；MACA_LAUNCH_BLOCKING/MXLOG 会扭曲计时仅用于 shape capture。C500 104 AP、block≥512/ grid multiples 等是吞吐规则，不是 launch 延迟。
- id: no-c500-launch-measure
  kind: doc
  section: 反例与停止条件
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - old-wiki
  - kernel-notes
  - c500-guide
  locator: wiki/patterns/launch-bound.md; sources/docs/metax-kernel-optimization.md#L12-L28; c500-optimization-guide.md#L250-L262
  note: 旧 Wiki 明确语料没有 C500 kernel launch latency 测量；C600-U Triton/CUDA-graph 微秒数字不是 C500 事实；C550 无测量。当前 c500 guide L250-262 给 grid multiples of 104 建议但注释又写 round up to 108（与运行时 104 AP 冲突），进一步说明不能把指南经验当 launch 成本测量。
gaps: []
---
# Launch-bound 负载与小 kernel 开销

## 症状与触发条件

- 一个模型 step/算子序列中，大部分 wall time 花在 GPU **kernel 之间空闲**，而不是 kernel 内。
- 典型形态：decode loop 串联许多 tiny elementwise/reduction/GEMM；RoPE + cache write + norm + quant 小链；1-10 us kernel 间隔着 Python/dispatch/sync gap。
- 单条 timeline 比单 kernel SOL 更有诊断力：很多短 kernel 且 gap 相当，或一个 step 只由许多短 kernel 组成。

## 诊断证据与机制

**先看 timeline（mcTracer）：** 读取 `traceEvents` 的 duration 与间隔（`doc-metax-trace-report.md:16-27`）。mcProfiler 计数器只回答 kernel 内“发生了什么”，不回答 kernel 间为何空闲。

| 观察 | 判读 |
|---|---|
| 多 kernel，每个 duration 与 inter-kernel gap 相当 | launch/dispatch bound |
| 一个大 kernel 主导，其他 <5% | 不是 launch-bound，优化大 kernel |
| step 首尾出现 GPU 空闲 gap | host dispatch/sync/依赖，不是 kernel 代码 |
| kernel duration << step time 且无大 kernel | 短 kernel 序列，考虑融合或 persistent/grouped launch |
| 只在开启 `MACA_LAUNCH_BLOCKING=1` 或 `MXLOG` 时出现 gap | 测量伪影（这些仅用于 shape capture） |

**与形似模式区分：**

| 模式 | 特征 | 不同修法 |
|---|---|---|
| Launch-bound | GPU 在 kernel 间空闲，多短 kernel | 融合/批处理/persistent/grouped launch |
| Low occupancy | kernel 内 GPU 忙但驻留 wave 少 | 见 low-occupancy |
| Wave tail | 单个 kernel 最后 wave 活少 | 见 wave-tail |
| Memory-bound | kernel time≈bytes/带宽 | 见 memory-bound |
| 尾部小 kernel | 最后 kernel 小且 step 以 sync 结束 | 同 launch-bound，但有时不可避免 |

**C500 已知边界（`exp-c500-device-query.md:11-51`）**：104 AP；1-4 block 的小 kernel 常同时小且低占用，但修法取决于时间在 kernel 内还是 kernel 间。语料**没有 C500 kernel launch latency 测量**，也没有 C500 trace 证明 launch-bound 案例；`MACA_LAUNCH_BLOCKING`/MXLOG 是伪影来源。旧 Wiki 引用 ReLU 0.103-0.227 ms（16.7M 元素）远大于合理 launch 成本，不是 launch-bound 例子；decode `gate_up_proj`（M=10,K=1536,N=17920）mcBLAS 52.63 us 单 op 也不是，但整层几十个小 op + norm/cache 可能成为 launch-bound（旧来源记录）。C600-U 的 Triton/CUDA-graph 微秒数字不是 C500 测量。当前 c500 guide L250-262 的 grid 建议写 104 AP 但注释出现 108，不能当 launch 延迟依据。

## 处置步骤

1. 用 mcTracer 收集 timeline；对每个 kernel 记录 duration 与 `(next.start - this.end)`，求一步内 `busy_us`、`span_us`、`gap_us`。
2. 若 gap 小：离开本页，找主导 kernel 并按其 bound 诊断。
3. 若 gap 大：数每步 kernel 数；检查每个 op 的 host dispatch（Python/绑定）、同步（`.item()`/stream sync）、分配/拷贝。
4. 先融合最小 producer/consumer 对（如 bias/activation/scale/quant 进 epilogue），或使用 grouped/persistent kernel 减少每 tile launch；同时评估寄存器/共享内存/occupancy。
5. 在禁用 MACA_LAUNCH_BLOCKING/MXLOG 的干净环境重测；warmup 排除 JIT 首轮。
6. 不要对需要全局同步的跨越依赖做非法融合；persistent kernel 仍保留 per-op host dispatch。

## 退出条件与回滚

- 退出条件：gap 比例显著下降或定位到实际主导 kernel/同步/分配；优化后正确性与步级计时通过，无伪影 flag。
- 回滚：若融合变慢/占用率下降/引入非法同步，恢复算子链或改用 grouped/batch 版本。

## 反例与停止条件

- **反例：小 kernel 即 launch-bound。** 3 us kernel 配合 104 blocks 可能是 bandwidth/tail-bound；必须分离 duration 与 gap。
- **反例：低占用等于 launch-bound。** occupancy 在 kernel 内，launch 开销在 kernel 间。
- **反例：persistent kernel 消除所有开销。** 只移除 per-tile launch，不移除 Python/绑定/流同步开销。
- **反例：用 C600-U 数字设定 C500 launch 预算或把 108 当 AP 数。** 无 C500/C550 测量，且 104 AP 为运行时事实。
- **停止条件：** 没有 step 级 timeline 与 gap 统计前，不判定 launch-bound，也不以单 kernel 加速比代替 step 收益。

## 参考与旧链接

- 旧 Wiki 页面：[launch-bound](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/launch-bound.md)（`pattern-launch-bound`，`confidence: source-reported`）
- 相关卡：[low-occupancy](low-occupancy.md)、[wave-tail](wave-tail.md)、[memory-bound](memory-bound.md)、[epilogue-fusion](../optimizations/epilogue-fusion.md)、[persistent-kernels](../optimizations/persistent-kernels.md)、[grouped-gemm-persistent](../optimizations/grouped-gemm-persistent.md)

## 旧链接保留

- [hw-c500](../../../metax/hardware/guides/c500.md)
- [hw-maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)
- [kernel-rope](../operators/rope.md)
- [kernel-paged-attention](../operators/paged-attention.md)
