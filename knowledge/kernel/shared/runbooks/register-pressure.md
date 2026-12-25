---
type: Runbook
title: 寄存器压力、溢出与 Private Memory
description: 增加并行/粗化/更大 fragment 后变慢，常见根因是寄存器溢出到 off-chip Private Memory 或占用率被 MTREG/STREG 限制。记录 C500 寄存器模型、ldp/stp 检测、降压力方法与反例。
tags:
- task.debugging
- task.optimization
- topic.hardware
- topic.memory
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/register-pressure.md
  locator: wiki/patterns/register-pressure.md
- key: hw-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-hw-limitations.md#L16-L27
  locator: sources/docs/metax-c500-hw-limitations.md#L16-L27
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
- key: c500-guide
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L40-L60
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L40-L60, L55-L60
- key: c600-guide
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L176-L252
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L176-L252
aliases:
- pattern-register-pressure
- register-pressure
- private-memory-spill
- ldp-stp
- mtreg-streg
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
symptoms:
- regression-after-coarsening
- occupancy-capped-by-registers
- private-memory-off-chip
steps:
- 检查生成 ISA 是否有 ldp/stp、.local/ld.local/st.local（Compiler Explorer）；不要把 private_per_thread==0 当无 spill 证明。
- 核对 mtreg/streg occupancy、achieved waves 与 shared 余量；读 avg_cycles_per_load/store、dnoc 延迟、nop/real_ipc 关联。
- 降低 live 值：减少每线程元素/累加器、拆 epilogue live range、避免动态索引 stack array、缩短变量生命周期、明确循环边界、用原生向量类型。
- __launch_bounds__/寄存器上限仅在已确认压力后 A/B；若 spill 增加或性能下降则撤销。
exit_criteria:
- ISA 无热点路径 spill 且同形状性能改善，或证明寄存器非瓶颈；溢出修复后正确性/精度不变。
- 记录寄存器占用/驻留 wave 变化与对照。
rollback: 回退到较小粗化/原 fragment 配置与无 cap 的 launch；不要保留导致 spill 的 __launch_bounds__ 或强制 vector。
claims:
- id: register-model
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - old-wiki
  - device-query
  - arch-notes
  - hw-notes
  - kernel-notes
  - trace-notes
  locator: wiki/patterns/register-pressure.md; sources/experiments/exp-c500-device-query.md#L11-L51; metax-c500-architecture.md#L17-L41; metax-c500-hw-limitations.md#L16-L27
  note: C500 运行时 131072×32-bit regs/AP；architecture 摘要：MTREG 2048/AP、512/PEU（2048-bit × 32 bit × 64 lanes）、STREG 3200/AP、800/PEU；旧 Wiki 记 per-wave cap 256 MTREG/104 STREG、per-thread 256 MTREG 与 occupancy=min(floor(2048/mtreg),floor(800/streg))。hw-limitations 摘要：Private Memory off-chip、溢出体现为 ld.local/st.local/ldp，缓解含 __forceinline__/原生向量/短生命周期/具体循环界/__launch_bounds__（来源报告）。trace 合同将 private memory 列为优先诊断，effective_occupancy 不含 streg。
- id: cases-and-limits
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - old-wiki
  - c500-guide
  - c600-guide
  - hw-notes
  locator: wiki/patterns/register-pressure.md; c500-optimization-guide.md#L40-L60; c600-optimization-guide.md#L176-L252
  note: 旧 Wiki 记录 C500 ReLU 8 元素/线程 0.671 vs 4 元素 0.455（归因寄存器压力，无 ldp dump，且当前 39511c53 guide 不含该节，未本地复现）；128_512_1124 BK=64 scalar 5.91x vs BK=64+int4 1.44x。本地 C600-U 指南 L176-252 记录 fused_add_rmsnorm NT=128 reg=4 达 1257 GB/s，NT=64 reg=8 崩到 423 GB/s。hw-limitations 摘要称线程吞吐~85/cycle、16B/thread 约 50% 有效带宽，属来源报告。
gaps: []
---
# 寄存器压力、溢出与 Private Memory

## 症状与触发条件

- kernel 变“更并行”（每线程更多元素、更宽 unroll、两组累加器、更大 MMA fragment）后反而变慢。
- 常非 cache/occupancy 表象，而是 **Private Memory**：编译器用完向量寄存器把值溢出到 off-chip 内存（C500 上名字有误导；延迟属 global-memory 级）。
- 第二类症状是 occupancy：寄存器预算限制驻留 wave（如 256 MTREG/wave 时即使 shared 空闲也只剩少数 wave）。

## 诊断证据与机制

### C500 寄存器模型（来源报告/运行时混合）

| 项 | 数值 | 证据 |
|---|---|---|
| 每 AP 寄存器 | 131072 × 32-bit | `exp-c500-device-query.md:11-51` 运行时查询 |
| MTREG/AP、/PEU | 2048 / 512；每 MTREG 2048-bit（32bit×64 lanes） | `metax-c500-architecture.md:17-41` 摘要 |
| STREG/AP、/PEU | 3200 / 800，32-bit，仅 LDU 可访问 | 同上 |
| per-wave caps | **256 MTREG、104 STREG** | 旧 Wiki/摘要（来源报告） |
| per-thread cap | 256 MTREG | `metax-c500-hw-limitations.md:16-27` 摘要 |
| Occupancy | `min(floor(2048/mtreg), floor(800/streg))` waves | `metax-kernel-optimization.md:12-28` 摘要（来源报告） |

运行时 131072 与 `2048 MTREG × 2048bit / 32bit` 一致；STREG 是独立标量预算，`effective_occupancy_pct`（=min(mtreg/shared)）不计它。

### 检测信号

| 证据 | 含义 | 强度 |
|---|---|---|
| ISA 中 `ldp` / `stp` | Private Memory 读写 | 编译器可见；旧 Wiki 的规范检测 |
| `.local`、`ld.local`、`st.local` | local-memory 符号/指令 | 编译器可见 |
| `private_per_thread > 0`（mcTracer/mcProfiler） | 编译期 private-memory 报告 | 仅报告；0 不证明无运行时 spill |
| `mtreg_occupancy_pct` 低而 shared 空闲 | 寄存器是占用限制 | 指标，不证明 spill |
| `avg_cycles_per_load/store > 2`、高 DNOC 延迟 | spill 访问类似 global load | 间接，需与 `ldp` 关联 |
| 粗化后 NOP/`real_ipc < 10` | spill load 延迟，或 occupancy | 间接 |

Compiler Explorer 最实用：查生成 ISA 的 `ldp`、load/store 宽度与汇编注释中的 occupancy。编译器可 cap 寄存器，`__launch_bounds__` 会 derive cap；语料无实测寄存器 cap sweep。

### 已记录案例与边界

- 旧 Wiki 记录 C500 ReLU `[1024,16384]` fp32：float4 + 4 元素/线程 + block 512 全 grid 比例 0.455；8 元素/线程 0.671，归因寄存器压力；无 `ldp` dump，且当前 mcoplib `39511c53` 指南不含该节（旧记录，未本地复现）。
- 旧 Wiki 记录 `128_512_1124` BF16 GEMM：BK=64 scalar 5.91x，BK=64+`int4` 1.44x；宽 load 也减少地址/循环寄存器。
- 本地 C600-U 指南 `L176-252`：`fused_add_rmsnorm` NT=128 reg=4 达 1257 GB/s，NT=64 reg=8 掉到 423 GB/s（寄存器压力+单 warp 延迟掩盖差）。仅 C600-U，不迁移到 C500。
- 本仓无 C500 spill profiler trace；上述是 benchmark/编译器经验而非 profiler 确认的 spill 计数。

## 处置步骤

1. 在生成 ISA 中查 `ldp/stp`、`.local`、`private_per_thread` 与 occupancy 报告；不要把报告 0 当无运行时 spill。
2. 若怀疑压力：降低每线程 live 值——减少元素/累加器、拆分 epilogue live range、复用 fragment 寄存器、缩短生命周期。
3. 去掉动态索引的栈数组（`float tmp[N]` 运行时索引易进 local memory），改用原生向量类型或展开标量；`__NATIVE_VECTOR__(4,float)` 仍占 4 个 32-bit 槽，不是免费。
4. 检查 STREG：减少标量地址算术与循环记账；优先用 MTREG 偏移而不是重复 STE base-address add（旧 Wiki 建议）。
5. 确认真实压力后才考虑 `__launch_bounds__`/寄存器 cap，A/B 同时看 spill 与性能；若 cap 导致 spill/额外指令而变慢则撤销。
6. 与 occupancy/tail/bank conflict 区分：寄存器总量中等且无 `ldp` 时转其他页。

## 退出条件与回滚

- 退出条件：热点路径无新增 spill，寄存器/驻留与性能同向改善且正确性通过；或证明寄存器非限制项。
- 回滚：恢复较小粗化/fragment 与无 cap launch；不要保留强制低寄存器导致 spill 的配置。

## 反例与停止条件

- **反例：`private_per_thread == 0` 即无 spill。** 它只是编译期报告；运行时仍可能 spill。
- **反例：spill 一定不可接受。** 若 spill 换来大幅 occupancy 提升且同形状更快，可接受；需同形状实测。
- **反例：高寄存器数就是 bug。** compute-bound GEMM 刻意 1-2 waves/AP + 大累加器；代价是 occupancy 非正确性。
- **反例：`__launch_bounds__` 总有益。** 它 derive 寄存器上限，可能强制 local memory；来源建议确认压力后再用。
- **反例：把 256 MTREG/wave 或 C600-U 的 255/thread 数字混用。** 平台/来源不同；C550 为家族继承需复测。
- **反例：`ldp` 出现即证明慢。** 若不在热点或频率低可能无关；确认访问频率与延迟贡献。
- **停止条件：** 未做 ISA/occupancy 检查且未同形状 A/B，不以寄存器压力解释回归。

## 参考与旧链接

- 旧 Wiki 页面：[register-pressure](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/register-pressure.md)（`pattern-register-pressure`，`confidence: source-reported`）
- 相关卡：[low-occupancy](low-occupancy.md)、[pipeline-stalls](pipeline-stalls.md)、[shared-memory-pressure](shared-memory-pressure.md)、[register-budgeting](../optimizations/register-budgeting.md)、[thread-coarsening](../optimizations/thread-coarsening.md)、[vectorized-loads](../optimizations/vectorized-loads.md)

## 旧链接保留

- [pattern-memory-bound](memory-bound.md)
- [hw-c500](../../../metax/hardware/guides/c500.md)
- [hw-memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)
- [kernel-flash-attention](../operators/flash-attention.md)
