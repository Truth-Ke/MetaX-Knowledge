---
type: Runbook
title: 流水线停顿与 GVM/BSM 拥塞
description: 多 stage 主循环本应重叠 load 与 compute，却退化为两者之和。记录 MACA 上 cp.async 不是 NVIDIA PTX 路径、wait/barrier 位置、GVM/BSM 资源阈值、stage/宽度权衡与实测 BK 回归。
tags:
- task.debugging
- task.optimization
- topic.data_movement
- topic.memory
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/pipeline-stalls.md
  locator: wiki/patterns/pipeline-stalls.md
- key: kernel-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L12-L28
  locator: sources/docs/metax-kernel-optimization.md#L12-L28
- key: arch-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L17-L41
  locator: sources/docs/metax-c500-architecture.md#L17-L41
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
- key: memory-sm80
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L43-L52
  locator: include/mctlass/arch/memory_sm80.h#L43-L52, L552-L580
- key: mma-multistage
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L601-L607
  locator: include/mctlass/gemm/threadblock/mma_multistage.h#L601-L607
- key: c500-guide
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L736-L823
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L736-L823
aliases:
- pattern-pipeline-stalls
- pipeline-stalls
- gvm-congestion
- bsm-congestion
- cp-async-wait
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- no-overlap-load-compute
- wait-too-early
- more-stages-slower
steps:
- 先确认 kernel 含 multi-stage/异步 copy 路径并看 nop/real_ipc、gvm_pct/gvm_600cy_peak、bsm_pct 与 shared/occupancy。
- 检查 copy 后 wait/barrier 位置：必须在第一次读取前等待；增加 stages 后 gvm/bsm/occupancy 是否恶化。
- 检查 copy 宽度/对齐与 shared 布局；将 b32 sts 合并到更宽拷贝，避免过宽向量增加 BSM 压力；排除依赖链（少独立 MMA）与内存屋顶。
- 在 MACA 上确认使用实际异步路径/arrive-barrier 或 builtin，而非被编译掉的 PTX cp.async；按 A/B 调 stage 数与 tile。
exit_criteria:
- bubble 减少且正确性通过；pipe duty/时间显示 load-compute 重叠改善，或确认瓶颈其实在内存屋顶/依赖链并停止加 stage。
- wait/barrier 配对与类型匹配，竞态检查无错。
rollback: 回退到原 stage 数/同步方式与已验证异步路径；不要删 wait/barrier 追求速度。
claims:
- id: macasync-gate
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - memory-sm80
  - mma-multistage
  - c500-guide
  locator: include/mctlass/arch/memory_sm80.h#L43-L52, L552-L580; mma_multistage.h#L601-L607; c500-optimization-guide.md#L736-L823
  note: 本地公开 mcTlass 3d125cdd memory_sm80.h 在 __MACA_ARCH__ 下 MACA_CP_ASYNC_ACTIVATED=0，cp_async_fence/wait 为空；MmaMultistage 仅 Builtin+Builtin 分支用 __builtin_mxc_arrive(64*64+128*10)+__builtin_mxc_barrier，否则（非 MacaSpecialTag）__syncthreads。当前 mcoplib c500 guide L736-823 描述 dsv3_fused_a_gemm 的 Hopper 风格 mbarrier+cp.async 与 marlin commit/wait 源码，但属源码示例/来源报告；未在本仓证明其 C500 性能或 SDK 行为（SDK 头不在本地）。
- id: limits-and-cases
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - old-wiki
  - kernel-notes
  - arch-notes
  - gemm-notes
  - trace-notes
  locator: wiki/patterns/pipeline-stalls.md; sources/docs/metax-kernel-optimization.md#L12-L28; metax-c500-architecture.md#L17-L41
  note: 旧 Wiki/摘要记录：GVM 正常<=12、13-16 congested、>=17 severe（kernel-optimization 摘要 L24）；BSM 16 entries 两通道、sts 不能连续周期发射（L25）；shared 延迟~60-64 cycles、L2 ~170-200、DRAM ~420（architecture 摘要 L27-28 为微基准摘要）。旧 Wiki 记录 128_512_1124 BK=16 scalar 7.10x、BK=32 2.88x、BK=64 5.91x、BK=64+int4 1.44x，以及无 C500 bubble trace 的限制。
gaps: []
---
# 流水线停顿与 GVM/BSM 拥塞

## 症状与触发条件

- 多 stage 主循环速度接近 load+compute 而非 max(load, compute)：`nop_pct > 10` 或 `real_ipc < 10` 且**没有**访存压力信号。
- `gvm_pct > 25`、`gvm_600cy_peak >= 13`、`bsm_pct > 30`；wait/barrier 紧跟 copy 之后导致无重叠。
- 增加 stages 反而更慢（GVM/BSM 拥塞或 occupancy 下降）；或把 NVIDIA `cp.async` 语义直接移植后出现停顿/正确性问题。

## 诊断证据与机制

### 资源与延迟（来源报告/固定摘要）

| 资源 | 限制/数值 | 来源 |
|---|---|---|
| GVM buffer | <=12 正常；13-16 拥塞；>=17 严重 | `metax-kernel-optimization.md:12-28`（来源报告） |
| GVM 指标 | `gvm_pct > 25`、`gvm_600cy_peak >= 13`（等待 >=600 cycles 项） | 旧 Wiki trace 约定 |
| BSM buffer | 16 entries、两通道（PEU0/1 与 PEU2/3）；`sts` 不能连续周期发射；4 条连续 BSM 可饱和 | `metax-kernel-optimization.md:12-28`、`metax-gemm-optimization.md:12-22`（摘要） |
| 延迟 | shared ~60-64 cycles、L2 ~170-200、DRAM ~420 | `metax-c500-architecture.md:17-41` 微基准摘要 |
| 发射 | 多数指令每 4 cycles、`fmma` 32 cycles | 旧 Wiki GEMM 摘要（未本仓复测） |

ISU stall 布局是 issue-side，不是 NVIDIA per-warp stall reason；CycleTrace 的 `dur=4` 是 issue slot，不是等待延迟；mcProfiler replay 可夸大 kernel wall time 10-100x，只用计数器比例。MACA 的 barrier/arrive 计数不等于 wait 时间。

### MACA 异步路径实测（public 树）

本地 public mcTlass `3d125cdd` `include/mctlass/arch/memory_sm80.h:43-52,552-580`：

- `__MACA_ARCH__` 下 `MACA_CP_ASYNC_ACTIVATED 0`；`cp_async_fence()`、`cp_async_wait<N>()` 体为空；
- `cp_async<..., Builtin>` 在 gate 关时调用 `_vmov_cp_async`；`mma_multistage.h:601-607`：Builtin+Builtin 用 `__builtin_mxc_arrive(64*64 + 128*10)` + `__builtin_mxc_barrier()`，否则 `__syncthreads()`。

因此把 NVIDIA PTX `cp.async.wait_group`/commit 语义直接照搬并不成立；需使用目标树真实异步/同步路径并验证 arrive/barrier 配对。当前 mcoplib C500 guide（`L736-823`）列出的 dsv3 fused-A mbarrier pipeline、Marlin commit_group/wait_group、QServe `__pipeline_*` 是源码示例（另见 `docs/mcoplib-c500-optimization-guide.md` 摘要），不等同于 C500 profiler 证明。旧 Wiki 记录 dsv3 fused-A 通过 cucc 在 MACA 编译，但未证明最优。

## 处置步骤

1. 先确认是否有真正重叠的异步路径；在 public mcTlass MACA 的 `Global` 同步 copying 上增加 stages 只增加容量/barrier。
2. 检查 wait 位置：等待应紧邻第一次读取前，不能紧跟 copy；也不能晚到读未完成数据（正确性优先）。
3. 扫 stages（1→2→3→4…）观察 `nop_pct`、`gvm_pct`、`gvm_600cy_peak`、`bsm_pct`、shared occupancy；出现 GVM/BSM 拥塞或 occupancy 下降时回退。
4. 检查 copy 宽度与 shared layout：窄 b32 `sts` 容易填满 16-entry BSM；宽化到 64/128-bit 并确保对齐；避免过宽 shared 向量/布局不匹配。
5. 排除依赖链（少独立 MMA，`nop` 高但 GVM/BSM 干净）、barrier 过宽/过频、STE/GVM 地址通道竞争与内存屋顶（已达 1558 GB/s 读包络时重叠无空间）。
6. 源码层检查 `__ldg`/cache hint 是否在目标编译失败；有 fallback。
7. 用 A/B 同形状验证时间、正确性与指标是否同向变化。

## 退出条件与回滚

- 退出条件：bubble/时间改善且正确性通过；或证据显示限制在内存屋顶/依赖链而非 pipeline 配置，停止加 stage。
- 回滚：恢复原 stage/同步/拷贝路径；任何删 wait/barrier 的“加速”先当竞态风险回退并验证。

## 反例与停止条件

- **反例：高 NOP 就加 stages。** NOP 可来自依赖链、barrier、低 occupancy 或 wave tail；先看 GVM/BSM/shared/occupancy。
- **反例：BK 翻倍/更多 stage 必更快。** 旧 Wiki 记录 `128_512_1124` BK=64 scalar 5.91x 比 BK=32 2.88x 更差（load 数翻倍抵消 barrier 减少）；BK=64+int4 才 1.44x。
- **反例：用 CycleTrace `dur` 当 bubble 延迟或 replay wall time 比较。** 规范是 issue slot/计数器比例。
- **反例：把 C600-U 案例数字当 C500 阈值。** 本仓无 C500 bubble trace；GVM/BSM 阈值是待采集合同，不是已验证硬限。
- **停止条件：** 未确认异步路径、wait 语义和正确性前，不把多 stage 配置用于性能声明。

## 参考与旧链接

- 旧 Wiki 页面：[pipeline-stalls](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/pipeline-stalls.md)（`pattern-pipeline-stalls`，`confidence: source-reported`）
- 相关卡：[double-buffering](../optimizations/double-buffering.md)、[async-copy-maca](../optimizations/async-copy-maca.md)、[software-pipeline](../optimizations/software-pipeline.md)、[shared-memory-pressure](shared-memory-pressure.md)、[low-occupancy](low-occupancy.md)、[memory-bound](memory-bound.md)

## 旧链接保留

- [pattern-wave-tail](wave-tail.md)
- [hw-memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)
- [hw-c500](../../../metax/hardware/guides/c500.md)
- [kernel-flash-attention](../operators/flash-attention.md)
