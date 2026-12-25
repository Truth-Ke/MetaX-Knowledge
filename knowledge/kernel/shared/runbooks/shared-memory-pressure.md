---
type: Runbook
title: Shared memory 压力与 BSM 限制
description: tile 理论可放下但占用低、shared 发射停顿或 bank conflict。分离 64 KiB/AP 容量、BSM 16-entry 两通道发射限制与 32 bank×4B 映射；记录源码 stage 公式、冲突指标、冲突文档与反例。
tags:
- task.debugging
- task.optimization
- topic.memory
- topic.data_movement
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/shared-memory-pressure.md
  locator: wiki/patterns/shared-memory-pressure.md
- key: device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L11-L51
  locator: sources/experiments/exp-c500-device-query.md#L11-L51
- key: arch-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L17-L41
  locator: sources/docs/metax-c500-architecture.md#L17-L41
- key: kernel-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L12-L28
  locator: sources/docs/metax-kernel-optimization.md#L12-L28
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
- key: flashmla-traits
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/kernel-traits.md#L1-L25
  locator: sources/repos/flashmla/kernel-traits.md#L1-L25
- key: c500-guide
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L117-L128
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L117-L128, L555-L570
- key: mma-base
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_base.h#L146-L153
  locator: include/mctlass/gemm/threadblock/mma_base.h#L146-L153
aliases:
- pattern-shared-memory-pressure
- shared-memory-pressure
- bsm-limit
- bank-conflict
- shared-capacity
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- low-occupancy-from-smem
- bsm-stall
- bank-conflict
- stage-over-budget
steps:
- 计算 stage 容量：`(BM*BK+BN*BK)*elem_bytes*stages`，与 65536 B/AP 及 epilogue/padding/union 比较；核对 shared occupancy。
- 区分容量 vs 银行冲突 vs BSM 发射：读 avg_conflict_cycles_per_inst、shared efficiency、bsm_pct；0/0 表示不可用而非冲突。
- 查 conflict：布局/步长是否对 32 bank×4B 对齐，64-lane 两 32-thread 相位是否都无冲突；尝试 padding 或 XOR swizzle 并验证 copy 与读视图一致。
- 查 copy 宽度/异步布局：过宽向量与窄 b32 sts 都可加压；stage 减少/增大 BK 配合宽 load A/B，尊重 64 KiB 预算。
exit_criteria:
- 容量不超预算且 occupancy 符合预期，冲突/BSM 指标与时间改善（或证明限制在别处）；布局一致正确性通过。
- 共享内存复用≥2、存在动态/静态上限检查与失败报错。
rollback: 回退到较小 tile/stage 或原布局；不要保留超过硬件容量的动态 shared 请求或 padding 破坏 async 布局的版本。
claims:
- id: capacity-conflicts
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - device-query
  - arch-notes
  - kernel-notes
  - gemm-notes
  - trace-notes
  - c500-guide
  - flashmla-traits
  - mma-base
  locator: sources/experiments/exp-c500-device-query.md#L11-L51; metax-c500-architecture.md#L17-L41; c500-optimization-guide.md#L117-L128; sources/repos/flashmla/kernel-traits.md#L1-L25; mma_base.h#L146-L153
  note: 运行时查询 C500 65536 B shared/AP；architecture 摘要 64KB/AP、32 banks×4B、128B/cycle、~60 cycles，同时列出“max 16KB per block”冲突；当前 c500 guide L117-128 写 64KB shared+32KB L1 default 但注释又写 164KB max（冲突）。旧 Wiki 记 FlashMLA xcore1000 64KiB、xcore1500 128KiB；本地 public mcTlass mma_base.h L146-153 的 ShapeA=(kM+pad)×(kK*kStages+pad)、ShapeB=(kK*kStages+pad)×(kN+pad) 给出 stage 乘法公式（非 MACA 性能）。
- id: bsm-and-cases
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - old-wiki
  - kernel-notes
  - gemm-notes
  - trace-notes
  - c500-guide
  locator: wiki/patterns/shared-memory-pressure.md; sources/docs/metax-kernel-optimization.md#L12-L28; c500-optimization-guide.md#L555-L570
  note: 摘要：BSM 16 entries 两通道、sts 不能连续周期发射（kernel-optimization L25）；trace 合同 avg_conflict_cycles_per_inst>0.5 或 shared efficiency 0<x<80 提示冲突，0/0 不可用；bsm_pct>30 仅说 shared 发射压力不能区分冲突/指令数。旧 Wiki 记录 128_512_1124 BK=16 scalar 7.10x、BK=32 2.88x、BK=64 5.91x、BK=64+int4 1.44x（当前指南不含该节，未本地复现）；C600-U 128KB/AP 案例不用于 C500。
gaps: []
---
# Shared memory 压力与 BSM 限制

## 症状与触发条件

- GEMM/attention/transpose 的 tile 纸面能放下，但 occupancy 低、shared 发射停顿或冲突高。
- 常见抱怨：“4-stage tile 用满 64 KiB”“shared efficiency 60%”“BSM stall 35%”“增大 BK 反而更慢”。
- Shared memory 同时受三向约束：AP 容量（64 KiB）、BSM 发射（16 entries、两通道）、bank 映射（32 banks×4B）。修一个可能坏另一个。

## 诊断证据与机制

### 容量与冲突文档

- **容量**：本地 `exp-c500-device-query.md:11-51` 实测 C500 `shared_memory_per_ap=65536`；`metax-c500-architecture.md:17-41` 摘要记 64 KB/AP、32 banks、128 B/cycle、~60 cycles。但同摘要列出冲突：“shared 64 KB/AP vs max 16 KB per block”；当前 `c500-optimization-guide.md:117-128` 写 64 KB shared+32 KB L1 default，而注释又写 `// 164 KB max on metax C500`。**以运行时 65536 B 为容量，16 KB/164 KB 作未解决文档冲突**。
- **每 AP 一块**：Block→AP 映射；block 的 shared 分配决定驻留；`shared_memory_occupancy_pct` 与 `effective_occupancy_pct=min(mtreg,shared)`。
- **stage 公式**：public mcTlass `mma_base.h:146-153` 显示 stage 存储形状 `ShapeA=(kM+pad)×(kK*kStages+pad)`、`ShapeB=(kK*kStages+pad)×(kN+pad)`（类型级通用公式，用于说明预算）。一 stage 操作数约 `(BM*BK+BN*BK)*elem_bytes`；128×128×32 bf16 单 stage 16 KiB，4 stage 恰 64 KiB（未算 epilogue/padding）；本地 FlashMLA 摘要记 xcore1000 64 KiB、xcore1500 128 KiB（`sources/repos/flashmla/kernel-traits.md:1-25`，摘要来源）。
- **bank 模型**：32 banks×4B；同 bank 不同地址 n-way 冲突（吞吐 1/n），同 bank 同地址广播。旧 Wiki 记宽组判定：b16/b32 按 32-thread 相位、b64 按 16、b128 按 8；64-lane wave 的 b32 有两相位，都需无冲突。
- **BSM issue**：摘要（`metax-kernel-optimization.md:12-28`、`metax-gemm-optimization.md:12-22`）：16 entries、两通道（PEU0/1、PEU2/3），`sts` 不能连续周期发射，4 条连续 BSM 可饱和；`bsm_pct>30` 是发射压力信号，**不区分冲突与指令数**。
- **冲突指标**：旧 Wiki trace 约定 `avg_conflict_cycles_per_inst > 0.5` 或 `0 < shared_memory_efficiency_pct < 80`；`shared_efficiency=0` 且 conflict=0 是**不可用**，不是冲突。

## 处置步骤

1. 先算容量：`(BM*BK+BN*BK)*elem_bytes*stages`，加 padding/epilogue（整体取 mainloop 与 epilogue 的 union/max，按具体实现），与 65536 B 比较，核对 shared occupancy。
2. 区分三类：容量超限（降 tile/stage/元素宽度）→ occupancy；bank conflict（读 conflict cycles/shared efficiency，检查 64-lane 两个 32 相位）→ padding 或 XOR swizzle；BSM 发射（bsm_pct 高但无 conflict）→ 合并窄拷贝/减少 shared 指令。
3. 检查复用：staged byte 是否被复用≥2；staging 只读一次的值应直接进寄存器。
4. 扫 BK/stages 与 load 宽度：旧 Wiki 记录 `LOAD_VEC = BK/(THREADS/BM) >=8` 时应转 int4，最佳 BK 使 LOAD_VEC=8（来源报告）；当前 C500 指南 `L555-570` 也主张至少 32B/thread、避免窄 ldg。
5. 若使用 async copy：布局必须与 copy/读一致；padding 可能破坏 async 传输假设，优先 XOR swizzle（见 swizzling）。
6. 动态 shared 请求不得超 65536 B（按目标芯片），启动前检查错误；静态 `__shared__` 超限在编译/launch 报错。
7. A/B 同形状验证时间、conflict/bsm、occupancy 与正确性。

## 退出条件与回滚

- 退出条件：容量/冲突/发射中定位到限制并改善，正确性通过；或证明 shared 非瓶颈。
- 回滚：恢复较小 tile/stage 或原布局；撤销破坏 async copy/读取一致性的 padding 与超容量动态 shared。

## 反例与停止条件

- **反例：BSM stall 即 bank conflict。** 必须用 conflict cycles 或 shared efficiency 0-80 支持；bsm_pct 只说明发射压力。
- **反例：`shared_efficiency=0` 表示全冲突。** 与 conflict=0 同时出现是不可用，需重采。
- **反例：64 KiB 是每 block/每芯片通用或 16 KB/164 KB 也是有效第二 cap。** 运行时是 C500 每 AP 65536 B；其他值冲突未解决；xcore1500 128 KiB 不用于 C500。
- **反例：更大 tile/更多 stage 总更好。** 4-stage 128×128 可能占满 AP 并降 occupancy；旧 Wiki BK 回归显示加 BK 不加宽 load 会变慢。
- **反例：padding 免费。** 改变 transfer layout，可能破坏 async copy；优先检查 swizzle。
- **反例：shared 优化是 C550 已验证。** C550 无测量；64 KiB/32-bank 为家族继承起点。
- **停止条件：** 未算容量与冲突/发射证据前，不用更大 tile/stage 或断言 BSM stall 原因。

## 参考与旧链接

- 旧 Wiki 页面：[shared-memory-pressure](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/shared-memory-pressure.md)（`pattern-shared-memory-pressure`，`confidence: source-reported`）
- 相关卡：[shared-memory-tiling](../optimizations/shared-memory-tiling.md)、[swizzling](../optimizations/swizzling.md)、[double-buffering](../optimizations/double-buffering.md)、[async-copy-maca](../optimizations/async-copy-maca.md)、[pipeline-stalls](pipeline-stalls.md)、[low-occupancy](low-occupancy.md)

## 旧链接保留

- [pattern-register-pressure](register-pressure.md)
- [pattern-compute-bound](compute-bound.md)
- [hw-memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)
- [hw-c500](../../../metax/hardware/guides/c500.md)
- [kernel-flashmla](../operators/flashmla.md)
