---
type: Runbook
title: Memory-bound 内核：HBM/L2 饱和判定与包络
description: 延迟随字节而非 FLOPs 变化的流式/解码 kernel，需要区分真正带宽饱和与未合并、部分行写、L2 抖动、occupancy、延迟或 wave tail。记录 C500 实测包络、指标线索、反例与停止条件。
tags:
- task.debugging
- task.optimization
- topic.memory
- topic.performance
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/memory-bound.md
  locator: wiki/patterns/memory-bound.md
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
- key: hw-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-hw-limitations.md#L16-L27
  locator: sources/docs/metax-c500-hw-limitations.md#L16-L27
- key: kernel-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L12-L28
  locator: sources/docs/metax-kernel-optimization.md#L12-L28
- key: trace-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-trace-report.md#L16-L27
  locator: sources/docs/metax-trace-report.md#L16-L27
- key: c500-guide
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L40-L60
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L40-L60, L117-L128, L565
- key: store-kv
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/store_kv.cu#L94-L116
  locator: op/store_kv.cu#L94-L116
aliases:
- pattern-memory-bound
- memory-bound
- hbm-saturation
- l2-thrash
- roofline
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- low-bandwidth-utilization
- time-tracks-bytes
- uncoalesced-stream
- partial-line-write
steps:
- 先看每 case 的字节下界（算法最小读写）与实测时间，计算有效 GB/s；确认计时含 warmup 且不含编译/graph capture。
- 按 trace 工作流采集 mcTracer/mcProfiler/CycleTrace；优先看 hbm_usage_pct、vls/l2c duty、l2c_hit_rate、gvm_pct、avg_cycles_per_load/store、dnoc 延迟与 nop/ipc。
- 逐项排除：uncoalesced、每线程过窄、部分 128B 行写 RMW、无复用/L2 抖动、不可约字节、延迟依赖、wave tail、错误 cache 假设（VL1 默认关）、benchmark artifact。
- 先做连续/宽向量/coarsening 的最小 A/B；只有确认 reuse≥2 且 occupancy 损失小于省下流量时才引入 shared memory tiling。
exit_criteria:
- 实测有效带宽接近算法最小字节对应的包络（如读 1558 GB/s 量级，且同形状下无未合并/尾部/延迟解释），或定位并修复具体非带宽根因。
- 报告包含实测包络与其单机/单次限制，不把测试均值作为硬门禁阈值。
rollback: 回退到已验证的连续向量路径；不要把低吞吐一律归为“带宽受限”并停止排查。
claims:
- id: envelope
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
  evidence:
  - mem-exp
  - device-query
  - hw-notes
  locator: sources/experiments/exp-c500-gpubenchmark-memory.md#L11-L38; sources/experiments/exp-c500-device-query.md#L11-L51
  note: C500 单机 gpuBenchmark（2026-11-30，MACA 3.8.2.6/mxcc 1.0.0）：global_load_read_only 1558 GB/s、d2d_memcpy 双向计数 1358 GB/s（单向 679）、thrust_reduce_i32 1464 GB/s；算术峰值 1843 GB/s 来自 2×1800MHz×4096bit/8。记录限制：无 clock lock、单次运行、共享主机、均值；只作带宽包络，不作硬阈值。设备查询：104 AP、wave64、64KiB shared/AP、8MiB L2、131072×32-bit regs/AP、1024 threads/block。
- id: mechanisms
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
  - kernel-notes
  - c500-guide
  - store-kv
  locator: wiki/patterns/memory-bound.md; metax-c500-hw-limitations.md#L16-L27; c500-optimization-guide.md#L40-L60; op/store_kv.cu#L94-L116
  note: 旧 Wiki 与摘要记录：128B 合并粒度、partial line write 触发 RMW、约 85 threads/cycle 与 16B/thread 的 ~1360 B/cycle 需求（来源报告，非本仓实测）；当前 c500 guide 记录 104 SM、warp 64、64KB shared 默认（同页注释出现 164KB 冲突），并给 32B/thread 经验规则；本地 store_kv v8 展示 16B uint4 读 + 8B int64 打包写。
- id: boundaries
  kind: doc
  section: 反例与停止条件
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - old-wiki
  - trace-notes
  - mem-exp
  locator: wiki/patterns/memory-bound.md; sources/docs/metax-trace-report.md#L16-L27
  note: 旧 Wiki 明确：低吞吐≠memory-bound；effective_occupancy_pct 0 表示不可用而非低；C550 无独立带宽测量，1380/1558 等 C500 数字不可迁移；trace 合同要求由多指标判别而非仅吞吐。
gaps: []
---
# Memory-bound 内核：HBM/L2 饱和判定与包络

## 症状与触发条件

- 运行时间随字节数而非 FLOPs 变化：vector add、copy、concat、transpose、quantization、KV-cache 写、长行 RMSNorm/LayerNorm、decode GEMM（M 极小需读全权重）。
- 低 SOL/低表观利用率只是症状；同一 wall time 可能来自未合并访存、部分行 RMW、L2 抖动、occupancy 上限或 wave tail。

**不要把 `low throughput = memory bound` 当结论。** 30% 带宽包络的 kernel 可能是 latency/tail/occupancy-bound，必须先分离。

## 诊断证据与机制

### C500 实测包络（单机/单次限制）

| Pattern | 实测 | 对 1843 GB/s 算术峰值的比例 |
|---|---|---|
| read-only global load | 1558 GB/s | 84% |
| D2D copy（读+写合计） | 1358 GB/s（单向 679） | 74% |
| thrust reduce i32 | 1464 GB/s | 79% |

来源：`exp-c500-gpubenchmark-memory.md:11-38`，2026-11-30，MACA 3.8.2.6/mxcc 1.0.0，无 clock lock、单次运行、共享主机；1843 GB/s 是 `2 × 1800MHz × 4096bit/8` 的算术推导。**这些是包络，不是 pass/fail 阈值**；copy 的双向计数不可与 read-only 混比。设备查询（`exp-c500-device-query.md:11-51`）：104 AP、wave 64、65536 B shared/AP、8 MiB L2、131072×32-bit regs/AP、1024 threads/block。

### 机制与指标线索

| 线索 | 含义（旧 Wiki trace 约定） | 边界 |
|---|---|---|
| `hbm_usage_pct` | 相对建模 HBM roof 的比例 | 模型/启发式，不是硬件计数器绝对峰值 |
| `vls_duty_pct > 50`、`l2c_duty_pct > 50` | 向量 load/store 或 L2 pipe 忙 | pipe 忙不等于 DRAM 饱和 |
| `l2c_hit_rate < 80` 且 GVM/VLS/L2C 活跃 | 复用失败 | 先查 block 顺序/tile 复用，不要先加宽向量 |
| `dnoc_read_avg_latency > 500` cycles 或 >512 占比>10% | 读打到 DRAM 而非 L2 | 仅作线索 |
| `avg_cycles_per_load/store > 2`、`gvm_pct > 25` | 访存慢/队列压力 | 非 DRAM 饱和证明 |
| `effective_occupancy_pct` | `min(mtreg, shared)`，排除 streg；**0 表示不可用/矛盾** | 不能把 0 当低占用 |
| `roofline_bound == under-roof` | 未达 min(peak FLOPs, I×peak BW) | 先找 latency/occupancy/tail |

机制（来源报告/源码）：128 B L2 行决定合并粒度（32×b32 / 16×b64 / 8×b128）；部分 128 B 写触发 RMW（`metax-c500-hw-limitations.md:16-27`）；VL1 默认关闭，看 L2C hit；旧 Wiki 称约 85 threads/cycle 发射率，16 B/thread 对应约 1360 B/cycle 需求 vs ~1200 B/cycle，建议 2-4× coarsening——这是来源报告，不是本仓测量（且同一摘要自称“约50%效率”无法由这两个数字直接推出）。本地 mcoplib `op/store_kv.cu:94-116` 展示 16 B 读+8 B 打包写；`c500-optimization-guide.md:40-60,565` 要求至少 32 B/thread、避免 ldg.i8、shared 64 KB 默认（同页 L128 注释又写 164 KB，属未解决冲突）。

## 处置步骤

1. **算字节下界**：按 shape 求最小读写字节，与 profiler/理论时间比较；区分只读/读写合计口径。
2. **排除非带宽**：若没有 memory-pressure 信号但 `nop_pct > 10` 或 `real_ipc < 10`，先查 latency/occupancy（低占用、依赖链、wave tail）；若 `wif_p75/wif_p25 > 2` 或 `dpc_compute_imbalance > 20%`，查 wave-tail。
3. **排查访存模式**：比较实际 Global Memory Read bytes 与算法最小量；检查 stride/每线程宽度；尝试连续+16 B 向量与 2-4× coarsening 的小 A/B（注意寄存器）。
4. **检查写模式**：GVM Store→Arrive 是否显示部分行写；将 masked/C-tail 输出改为对齐完整行或处理边界。
5. **查复用与缓存**：若 `l2c_hit_rate < 80`，调整 block/tile 顺序或增大 K tile；确认构建确实启用 VL1 再谈 VL1。
6. **区分包络**：若实测 bytes≈最小字节且时间≈bytes/1558 GB/s，说明已到单次实验包络；记录局限性，不再套用更多“带宽技巧”。

## 退出条件与回滚

- 退出条件：明确区分“已达实测包络”与“由具体非带宽/访存模式根因造成”，修复后对照参考与计时通过。
- 回滚：回退到已验证连续向量实现；不要用一次异常高带宽读数（可能测量噪声/少写数据）作为优化结论。

## 反例与停止条件

- **反例：用吞吐单独判 memory-bound。** trace 合同要求 stall/字节/带宽证据结合；必须区分 latency/tail/occupancy。
- **反例：把 1558/1358 GB/s 当硬阈值或 C550/C600 数字。** 这些是单机单次均值，C550 无测量；不能把 C600 案例（如 569/940 GB/s）当 C500 门槛。
- **反例：认为 `__ldg`/cache hint 一定存在。** 旧 Wiki 实测某 `__ldg` 变体在 MACA cu-bridge 主机编译失败；需 probe/fallback。
- **反例：把 benchmark artifact 当瓶颈。** warmup、时钟状态、allocator、编译步骤、`MACA_LAUNCH_BLOCKING`/MXLOG 都可能扭曲结果。
- **停止条件：** 未给出字节下界与至少一个区分性 A/B 前，不把 kernel 定性为 bandwidth-bound。

## 参考与旧链接

- 旧 Wiki 页面：[memory-bound](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/memory-bound.md)（`pattern-memory-bound`，`confidence: source-reported`）
- 相关卡：[compute-bound](compute-bound.md)、[vectorized-loads](../optimizations/vectorized-loads.md)、[thread-coarsening](../optimizations/thread-coarsening.md)、[shared-memory-tiling](../optimizations/shared-memory-tiling.md)、[double-buffering](../optimizations/double-buffering.md)、[low-occupancy](low-occupancy.md)、[wave-tail](wave-tail.md)

## 旧链接保留

- [pattern-pipeline-stalls](pipeline-stalls.md)
- [hw-memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)
- [hw-c500](../../../metax/hardware/guides/c500.md)
- [kernel-quantization](../operators/quantization.md)
