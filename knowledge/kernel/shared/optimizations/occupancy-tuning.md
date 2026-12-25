---
type: Optimization
title: C500 占用率调优
description: 占用率是资源适配问题而非越高越好；记录 C500 的 MTREG/STREG 估算公式、硬件包络、实用步骤与四个常见错误结论，C550 仅家族继承。
tags:
- task.optimization
- topic.performance
- topic.hardware
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/occupancy-tuning.md
  locator: wiki/techniques/occupancy-tuning.md
- key: doc-kernel-optimization
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L1-L28
  locator: sources/docs/metax-kernel-optimization.md#L1-L28
- key: doc-c500-architecture
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L1-L41
  locator: sources/docs/metax-c500-architecture.md#L1-L41
- key: doc-hw-limitations
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-hw-limitations.md#L1-L31
  locator: sources/docs/metax-c500-hw-limitations.md#L1-L31
- key: exp-c500-device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L57-L117
  locator: sources/experiments/exp-c500-device-query.md#L57-L117
- key: repo-maca-samples-readme
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/maca-samples/readme.md#L1-L20
  locator: sources/repos/maca-samples/readme.md#L1-L20
aliases:
- technique-occupancy-tuning
- occupancy-tuning
- occupancy
- register-budgeting
- shared-memory-tiling
- launch-bound
- optimization-guide
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: occupancy-formula-and-envelope
  kind: doc
  section: C500 占用率调优
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - doc-kernel-optimization
  - exp-c500-device-query
  - doc-c500-architecture
  note: 旧工作台公式估算 active waves/AP = min(floor(2048/mtreg_per_wave), floor(800/streg_per_wave))，按每 wave 上限 256 MTREG/104 STREG 口径；C500 运行时查询确认 104 AP、2048 threads/AP、1024/block、65536 B 共享/AP 与 /block、131072×32-bit regs/AP；推荐 >=8 active waves/AP(25%) 只是起点。
- id: occupancy-pitfalls
  kind: doc
  section: 实用步骤与错误结论
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - doc-hw-limitations
  - repo-maca-samples-readme
  note: 用资源报告计算 register/shared 限制的 waves 并取较小值；提高占用率可能因 spill/减少每线程工作而变慢；四个常见误判：100% 占用率最好、64KB 共享内存全可用、更多 block 总有益、低占用率即根因；__launch_bounds__ 只是 hint。
gaps: []
---
# C500 占用率调优

占用率是资源适配问题，不是单独追求的目标。C500 上有用的工作台估算公式为：

```text
estimated active waves/AP = min(floor(2048 / mtreg_per_wave),
                                floor(800 / streg_per_wave))
```

其中 `mtreg`/`streg` 是按**每 wave** 分配的向量/标量寄存器，与文档给出的每 wave 上限（256 MTREG、104 STREG）口径一致。每个 MTREG 是 64 lane × 32-bit（32×64 = 2048-bit），每 lane 访问自己的 32-bit slice，所以 per-thread 视角与 per-wave 计数共用 256/104 这组数，**不要再乘 64**。两项分母使用不同预算（2048 MTREG/AP 与 800 STREG/PEU），因此取最小值是 source-reported 的保守启发式，不是精确 waves/AP 预测；源码中的 `StaticActiveWarp` 在 MACA 上最好按 wave 计数理解（硬件 wave 为 64 lane，不是 NVIDIA 32-lane warp）。工作台推荐 `>=8 active waves/AP (25%)` 是起点，不是普适目标。

## 硬件包络

- 104 AP、4 PEU/AP、8 resident waves/PEU（其中 4 PEU/AP、8 waves/PEU 来自架构文档 source-reported；AP/wave 等运行时查询见下）。
- 2048 max threads/AP；1024 max threads/block。
- 65536 B 共享内存/AP 与 /block。
- 131072 × 32-bit 寄存器/AP。
- wave size 64 threads。

运行时查询（`exp-c500-device-query`）确认 AP=104、wave=64、2048/1024 线程、65536 B 共享、131072 寄存器、8 MiB L2；C550 无主机数据，只能作 family-inherited 起点。

## 实用步骤与错误结论

1. 取资源报告：`mxcc` 可输出寄存器/共享内存；MACA samples 观察到 `staticMaxWarps/PEU: 8`、`vectorAdd` 6 MT/12 ST、`sharedMemory` 48 MT/24 ST + 2048 B shared。
2. 分别计算寄存器限制与共享内存限制下的 wave 数，取较小值。
3. 若低于目标：减少寄存器（`__launch_bounds__`、缩短生命周期、减小 unroll）或共享内存（更小 tile/stage），或调整 block 大小（旧优化摘要建议 elementwise block >=512，128 线程只有 2 warps）。
4. 重新测量：更高占用率可能因 spill 或每线程工作减少而更慢。

```cpp
__global__ void __launch_bounds__(256, 8) kernel(...) {
    // 256 线程/block，目标至少 8 blocks/AP
}
```

`__launch_bounds__` 是编译器 hint，不保证达到请求占用率；必须复核资源报告。

**常见错误结论：**
- “占用率 100% 最好”——对内存受限和 MMA 受限 kernel 不成立；GEMM 可能刻意以 1–2 waves/AP 的大累加器运行。
- “共享内存 64 KB 意味着每 block 可用 64 KB”——epilogue、临时 buffer 等也会占用同一预算。
- “更多 block 总是有帮助”——超出 104 AP 倍数后 tail effect 主导。
- “占用率低就是根因”——它可能是寄存器压力或刻意 tile 选择的症状；先查 `ldp`/`.local`、shared 与依赖链，再到 [pattern-low-occupancy](../runbooks/low-occupancy.md)。

**证据边界**：公式、8-wave 建议与资源报告样本属 source-reported/经验值；C500 运行查询只给硬件上限，没有给出特定 kernel 的实测占用率曲线。C600U 的占用率结论（例如 128 KB/AP、2 MB L2）不可用于 C500/C550。

## 参考与旧链接

- 旧 Wiki 页面：[occupancy-tuning](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/occupancy-tuning.md)（`technique-occupancy-tuning`）
- 相关卡：[technique-register-budgeting](register-budgeting.md)、[technique-shared-memory-tiling](shared-memory-tiling.md)、[pattern-low-occupancy](../runbooks/low-occupancy.md)、[pattern-register-pressure](../runbooks/register-pressure.md)
- 旧来源：`doc-metax-kernel-optimization`、`doc-metax-c500-architecture`、`doc-metax-c500-hw-limitations`、`exp-c500-device-query`、`repo-maca-samples-readme`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`

## 源仓补充

需要查源仓 `RuntimeActiveWarp` 近似公式缺口（`SharedActiveWarp` 未定义）、launch 建议与最佳实践条目时，跳到 [c500-constraints-cheatsheet](../../../metax/hardware/guides/c500-constraints-cheatsheet.md) 与 [hardware-conflict-register-and-verification-plan](../../../metax/hardware/guides/hardware-conflict-register-and-verification-plan.md)。本卡保留公开来源结论；细节以补充卡为准。
