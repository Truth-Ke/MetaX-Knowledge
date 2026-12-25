---
type: Runbook
title: 低占用率与延迟隐藏
description: 少数驻留 wave/AP 空闲并不自动等于性能瓶颈；记录 C500 mtreg/streg 公式与 per-wave 上限、block 大小与 PEU 关系、指标读取（effective_occupancy 0 不可用）、ReLU/C600 反例与验证。
tags:
- task.debugging
- task.optimization
- topic.hardware
- topic.performance
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/low-occupancy.md
  locator: wiki/patterns/low-occupancy.md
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
- key: hw-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-hw-limitations.md#L16-L27
  locator: sources/docs/metax-c500-hw-limitations.md#L16-L27
- key: trace-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-trace-report.md#L16-L27
  locator: sources/docs/metax-trace-report.md#L16-L27
- key: c600-guide
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L176-L252
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L176-L252
aliases:
- pattern-low-occupancy
- low-occupancy
- occupancy-formula
- latency-hiding
- mtreg-streg
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- low-achieved-waves
- idle-peus
- latency-not-hidden
steps:
- 从运行时查询 AP 数、wave、threads/AP、shared/AP、registers/AP；计算静态驻留估计并核对实际 achieved/dispatched waves。
- 读 mtreg_occupancy_pct、shared_memory_occupancy_pct、effective_occupancy_pct（0 为不可用；排除 streg）、wif 四分位、dpc imbalance、nop/real_ipc。
- 先确认 kernel 未到 memory/compute roof；再看低占用是否由 block 过小（128=2 waves 仅用 2 PEU）、MTREG、STREG、shared、grid 过小、依赖链或 barrier scope 造成。
- 仅对 latency-limited 且资源 cap 是原因的 kernel 调 occupancy：提高 block 到合适大小/ILP/coarsening/persistent/split-K；监控寄存器与 shared 反向影响。
exit_criteria:
- 明确限制驻留的资源或调度原因并修复，且实测延迟下降、正确性通过。
- 或证据显示 kernel 已接近 roof/依赖受限，停止无谓提高 occupancy。
rollback: 回退到原 block/tile 配置；不要用更低寄存器 cap 强制占用率导致 spill 更慢。
claims:
- id: formula-and-metrics
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - old-wiki
  - device-query
  - arch-notes
  - kernel-notes
  - trace-notes
  locator: wiki/patterns/low-occupancy.md; sources/experiments/exp-c500-device-query.md#L11-L51; sources/docs/metax-c500-architecture.md#L17-L41; sources/docs/metax-kernel-optimization.md#L12-L28
  note: 旧 Wiki 静态公式 StaticActiveWarp=min(floor(2048/mtreg),floor(800/streg))；C500 architecture：104 AP、4 PEU/AP、8 resident waves/PEU、MTREG 2048+STREG 3200 per AP（2048/512 MTREG per AP/PEU, 3200/800 STREG），shared 64KB/AP、8MB L2、wave64；摘要记 per-wave caps 256 MTREG/104 STREG 与 block>=512 建议（来源报告）。trace 合同：effective_occupancy_pct=min(mtreg,shared) 不含 streg，0 表示不可用/矛盾。
- id: counterexamples
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - old-wiki
  - trace-notes
  - c600-guide
  locator: wiki/patterns/low-occupancy.md; c600-optimization-guide.md#L176-L252
  note: 旧 Wiki 记录 C500 ReLU [1024,16384] fp32 的 0.455/0.462/0.471/0.472/0.671 比例（当前 mcoplib 39511c53 指南不含该节，未本地复现）；C600-U fused_add_rmsnorm 本地指南 L176-252 记录 NT=128 reg=4 达 1257 GB/s、NT=64 reg=8 崩至 423 GB/s（单 warp 无法掩盖延迟/寄存器压力），仅 C600-U，不是 C500 阈值。
gaps: []
---
# 低占用率与延迟隐藏

## 症状与触发条件

- 每 AP 只有少量驻留 wave、PEU 空闲、无法隐藏内存/MMA 延迟；常被描述为“GPU 利用率只有 20%”或“每 AP 2 waves”。
- 该数字是资源测量，不是性能判定：1 wave/AP 若 ILP 足够可接近 roof；8 waves/AP 仍可能卡在依赖链。

## 诊断证据与机制

### 占用公式与 C500 事实

旧 Wiki 静态估计（来源报告）：
```
StaticActiveWarp = min(floor(2048 / mtreg), floor(800 / streg))
```
`mtreg` 为每 wave 向量寄存器、`streg` 为标量寄存器；两个预算分母不同（2048 MTREG/AP、800 STREG/PEU），结果是保守 wave 估计而非逐 AP 精确值。旧 Wiki 记 per-wave caps 256 MTREG、104 STREG，公式给出 7 waves（低于 8-wave/PEU 驻留上限）。

本地证据：
- 运行时查询（`exp-c500-device-query.md:11-51`）：104 AP、4 PEU/AP、wave 64、2048 threads/AP、1024 threads/block、65536 B shared/AP、131072×32-bit regs/AP、8 MiB L2。
- 架构摘要（`metax-c500-architecture.md:17-41`）：Block→AP、Warp→PEU、Thread→Lane（16 lanes/PEU）；8 resident waves/PEU、5 issue slots/cycle；MTREG 2048 + STREG 3200/AP；shared 64 KB/AP。存在 shared 64KB vs “max 16 KB/block”、HBM 带宽多值、时钟 955/1125MHz 冲突，数值以运行时查询为准并显式标注冲突。

### 读哪些指标（含陷阱）

| 信号 | 旧 Wiki 规则 | 注意 |
|---|---|---|
| `effective_occupancy_pct` | `0 < value < 25` 才提示低占用 | 它等于 `min(mtreg, shared)`，**不含 streg**；`0` 是不可用/矛盾而非低 |
| `mtreg_occupancy_pct`、`shared_memory_occupancy_pct` | 哪一个资源 cap 驻留 | 结合 kernel 类型与 achieved waves 判断是否重要 |
| `achieved waves`、`dispatched waves`、`Average Wave life cycles` | grid 是否填满机器 | 与 wave 数学比较 |
| `wif_p75 / wif_p25 > 2` | 尾部长短 | tail 可伪装成低占用 |
| `dpc_compute_imbalance > 20%` | 8 DPC（13-14 AP each）不均 | 调度/tail |
| `nop_pct > 10`、`real_ipc < 10` 且无访存压力 | 延迟隐藏失败 | 是后果，不一定是 occupancy 引起 |
| `private_per_thread > 0` | 编译期 spill 报告 | 0 不证明无运行时 spill |

旧 Wiki 推荐吞吐 kernel ≥8 active warps/AP（25%）、compute-bound ≥ AP×4 active warps、memory-bound ≥64 blocks（`metax-kernel-optimization.md:12-28` 记 >=8 warps/AP、block>=512 建议等，均来源报告/经验）。

### 反例与平台边界

- **C500 ReLU（旧 Wiki 数字，当前 39511c53 指南不含该节，未本地复现）**：block 512+float4 全 grid 最优 0.455；block 256 0.462；block 1024 0.471；persistent 104 blocks 0.472；8 元素/线程 0.671（寄存器压力）。persistent 104 块略慢说明流式 kernel 已带宽受限，增加 blocks 无益。
- **C600-U `fused_add_rmsnorm`**（本地 c600 guide `L176-252`）：NT=128/reg=4 达 1257 GB/s，NT=64/reg=8 崩到 423 GB/s（寄存器压力+单 warp 延迟掩盖差）。只属 C600-U。
- 128 线程块 = 2 waves，在 4-PEU AP 只用 2 个 PEU（旧 Wiki）。

## 处置步骤

1. 运行时查询设备容量；用 `mtreg`/`streg` 静态式估计并读 achieved/dispatched waves、mtreg/shared occupancy。
2. 确认不是 memory/compute roof 或 tail：若已到包络或 `wif` 季差/DPC 不均主导，先去对应页。
3. 逐项核对原因：block 太小/PEU 闲置；MTREG（大 accumulator/fragment）；STREG（标量地址/循环记账）；shared 超预算；grid <104；依赖链（高 NOP 高 occupancy）；长延迟 load 未重叠；barrier scope；launch tail；字段误读（0/拼写 typo）。
4. 仅在“latency-limited 且资源 cap 是原因”时调 occupancy：提高 block 到合适值、增加 ILP/unroll、persistent/split-K、减少寄存器/shared；每次 A/B 检查是否转为 spill/occupancy loss。

## 退出条件与回滚

- 退出条件：定位并修复资源/调度限制后 achieved waves 与延迟改善，且正确性通过；或证据表明已达 roof/依赖受限并停止占用率调优。
- 回滚：恢复原配置；若 `__launch_bounds__`/降寄存器引发 spill 且性能下降，撤销 cap。

## 反例与停止条件

- **反例：低占用即瓶颈。** 先看 roofline；已到包络时提占用率可能变差（ReLU 反例）。
- **反例：`effective_occupancy_pct == 0` 当零占用。** 它是不可用/矛盾；需看 mtreg/shared/achieved waves。
- **反例：`occupancy == latency hiding`。** 驻留 warp 只是候选，依赖链需 ILP/pipeline。
- **反例：公式精确或 C550 已验证。** 公式混用 AP/PEU 预算并排除 streg；C550 无测量，仅家族继承起点。
- **停止条件：** 未排除 memory/compute/tail 且未识别具体资源 cap 前，不做 occupancy 调参并宣称收益。

## 参考与旧链接

- 旧 Wiki 页面：[low-occupancy](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/low-occupancy.md)（`pattern-low-occupancy`，`confidence: source-reported`）
- 相关卡：[register-pressure](register-pressure.md)、[shared-memory-pressure](shared-memory-pressure.md)、[wave-tail](wave-tail.md)、[pipeline-stalls](pipeline-stalls.md)、[occupancy-tuning](../optimizations/occupancy-tuning.md)、[persistent-kernels](../optimizations/persistent-kernels.md)

## 旧链接保留

- [pattern-memory-bound](memory-bound.md)
- [hw-maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)
- [hw-c500](../../../metax/hardware/guides/c500.md)
- [kernel-rmsnorm](../operators/rmsnorm.md)
