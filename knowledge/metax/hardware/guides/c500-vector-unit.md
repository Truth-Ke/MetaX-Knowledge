---
type: Guide
title: C500 向量/矩阵执行单元画像：AP 内 STE/MTE/MMA、PEU 的 VPG 组成、5 发射槽与线程吞吐
description: C500 每个 AP 的执行单元与吞吐口径（source-reported）：标量 STE、向量/访存 MTE/PEU、矩阵 MMA；4 PEU/AP、每 PEU 4 VPG 与 8 resident waves、16 lanes；1 VPG = 8 DPE(FP64)+4 CPE(FP32)+4 SPE(非计算)+8 MPE(矩阵)+1 TPE(超越函数)；每 AP 每周期至多 5 个发射槽（MMA 与 Vector ALU 共用槽 2）；512 threads/6 cycles ≈85 threads/cycle、16B/thread 在 ~955MHz 下约 50% 效率并建议线程粗化；与 maca-execution-model/c500 去重并保留 955/1125 MHz 冲突与 C550 边界。
tags:
- task.lookup
- task.optimization
- topic.hardware
- topic.architecture
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: src-arch-ap-units
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L31-L62
  role: reference
- key: src-arch-issue
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L218-L228
  role: reference
- key: src-arch-rm
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L63-L70
  role: reference
- key: src-arch-software-parallel
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L7-L18
  role: reference
- key: src-hw-limits-table
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L7-L15
  role: reference
- key: src-hw-limits-throughput
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L52-L59
  role: reference
- key: src-glossary-hw
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/glossary.md#L11-L30
  role: reference
- key: src-kernel-opt-occ
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L46-L60
  role: reference
- key: src-summary-constraints
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L24-L32
  role: reference
- key: src-summary-formula
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L54-L66
  role: reference
- key: src-summary-params
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L7-L32
  role: reference
aliases:
- C500 vector unit
- C500 向量执行单元
- AP STE MTE MMA
- VPG DPE CPE SPE MPE TPE
- 5 issue slots
- C500 线程吞吐
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: vector-unit-ap-units
  kind: doc
  section: 核心结论
  scope:
    platforms:
    - c500
  evidence:
  - src-arch-ap-units
  - src-glossary-hw
  - src-arch-software-parallel
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L31-L62
  note: C500 每个 AP 有三种执行单元：标量 STE（标量指令、BlockIdx 等 uniform 数据与控制流）、向量 MTE/PEU（向量计算与访存）、矩阵 MMA（矩阵乘法）；C500 有 104 个 AP，每 AP 4 个 PEU，每 PEU 16 个 Lane、4 个 VPG、可容纳 8 个 resident Wave（各自独立 PC）；另有硬件 RM 接收 WorkGroup(Block)、检查寄存器/共享内存后分配到 AP，再由 AP 按 64 线程 Wave 切开送往各 PEU。全部为源仓文档 source-reported，本仓未实测。
- id: vector-unit-vpg-composition
  kind: doc
  section: VPG 计算单元
  scope:
    platforms:
    - c500
  evidence:
  - src-arch-ap-units
  - src-glossary-hw
  - src-summary-constraints
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L49-L61
  note: 1 VPG = 8 DPE（FP64）+ 4 CPE（FP32）+ 4 SPE（非计算）+ 8 MPE（矩阵）+ 1 TPE（超越函数 sin/cos 等）；1 PEU = 4 VPG = 32 DPE + 16 CPE + 16 SPE + 32 MPE + 4 TPE；104 AP × 4 PEU = 416 PEU。术语表另把 CPE 记为 Common/Compute Processing Element、SPE 为 Special Processing Element，数值一致。
- id: vector-unit-issue-slots
  kind: doc
  section: 每 AP 五个发射槽
  scope:
    platforms:
    - c500
  evidence:
  - src-arch-ap-units
  - src-arch-issue
  - src-summary-constraints
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L218-L228
  note: 每 AP 每周期最多发射 5 条指令：槽 1 为 1 条 Scalar ALU 或 1 条 Scalar Memory；槽 2 为 1 条 MMA 或 1 条 Vector ALU（共用）；槽 3 为 1 条 Vector Memory（Global Load/Store/Atomics）；槽 4 为 1 条 Shared Memory Load/Store；槽 5 为 1 条 MISC（BRA 等控制流）。这是发射宽度，不是每周期 5 条独立退休或吞吐保证；矩阵与向量算术争用槽 2，只有指令组合填满不同槽位时才能重叠矩阵计算与访存。
- id: vector-unit-thread-throughput
  kind: doc
  section: 线程吞吐与粗化
  scope:
    platforms:
    - c500
  evidence:
  - src-hw-limits-throughput
  - src-hw-limits-table
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L52-L59
  note: C500 每 6 个 cycle 产生 512 个 thread（约 85 threads/cycle）；若每 thread 处理 16 B，则需求约 85×16=1360 B/cycle，按 ~955MHz 运行时每 cycle 仅约能读写 1200 B，考虑其他开销效率约 50%；建议每 thread 处理 2-4 倍数据（线程粗化）以摊薄调度/访存开销。同文件限制总表另记 Shuffle 延迟大，建议用内置 Reduce/fast_shuffle、FFT 等优化库，避免热路径纯 shuffle 链。以上为 source-reported/经验值，不是单 kernel 保证。
- id: vector-unit-block-occupancy
  kind: doc
  section: Block 大小与 occupancy
  scope:
    platforms:
    - c500
  evidence:
  - src-summary-constraints
  - src-kernel-opt-occ
  - src-arch-ap-units
  - src-arch-rm
  - src-summary-params
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L24-L32
  note: 源仓 SUMMARY 记 Max Threads/Block=1024，建议 Block Size ≥512（64-thread wave 下需 8+ waves 填满 4 PEU）；Occupancy 建议每 AP 至少 8 个 Active Warp（512 线程，25%）；源公式 StaticActiveWarp=min(floor(2048/mtreg), floor(800/streg))。由 4 PEU/AP 与 64-thread wave 可推断：少于 4 waves（<256 线程）的 block 无法让 4 个 PEU 都有 wave，但该推断依赖源仓 RM“按 Wave 切分送各 PEU”的描述，非实测。
- id: vector-unit-boundaries
  kind: doc
  section: 适用条件与反例
  scope:
    platforms:
    - c500
  evidence:
  - src-hw-limits-throughput
  - src-kernel-opt-occ
  - src-arch-issue
  - src-summary-formula
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L52-L59
  note: 吞吐段按 ~955MHz 估算，但同仓 SUMMARY 峰值公式与快速参考使用 1125 MHz，两者未统一（保留冲突，见硬件冲突登记卡）；“5 发射槽”是发射宽度而非吞吐保证；线程吞吐/50% 效率是文档经验值，不能替代对目标 kernel 的带协议测量；本卡仅 C500，C550 需按 [c550](c550.md) 的 family-inherited 边界另确认，不得把 C500 数值当 C550 实测。
---
# C500 向量/矩阵执行单元画像：AP 内 STE/MTE/MMA、PEU 的 VPG 组成、5 发射槽与线程吞吐

## 核心结论

- C500 每个 AP 有三类执行单元：**STE**（标量执行单元，处理 BlockIdx 等 uniform 数据与控制流）、**MTE / PEU**（向量计算与访存）、**MMA**（矩阵乘法）。每 AP 有 **4 个 PEU**，每 PEU 有 **4 个 VPG**、**16 个 Lane**、可容纳 **8 个 resident Wave**（每个 Wave 独立 PC）；整卡 **104 个 AP**，共 416 个 PEU。
- 硬件 **RM（Resource Manager）** 接收 WorkGroup（等同 Block），检查寄存器与共享内存等稀缺资源后把 Block 分派到某个 AP，AP 再按 64-thread Wave 切分并送往各 PEU（源仓 `c500-architecture.md:63-70`）。
- 每 AP 每周期最多 **5 个发射槽**：Scalar ALU/Scalar Memory、MMA 或 Vector ALU（共用槽 2）、Vector Memory、Shared Memory、MISC/控制流。
- 线程吞吐口径：每 6 cycle 产生 512 个 thread（约 85 threads/cycle）；16 B/thread 的需求约 1360 B/cycle，而 ~955MHz 下约能读写 1200 B/cycle，折算效率约 50%，因此建议线程粗化。
- 本卡是 C500 的 **source-reported 能力画像/检索入口**；详细共架构视图见 [maca-execution-model](maca-execution-model.md) 与 [c500](c500.md)，本卡不重复 104 AP 的运行时证据细节，也不把任何数值外推到 C550。

## AP 与 PEU 组成

| 软件抽象 | 硬件单元 | 源仓说明 |
|---|---|---|
| Grid | GPU | 一次执行一个或多个 Grid |
| Block | AP | C500 有 104 个 AP；Block 绑定单个 AP、不跨 AP |
| Warp（本仓统一称 wave） | PEU | 每个 AP 4 个 PEU；64 个线程为一 wave |
| Thread | Lane | 每个 PEU 有 16 个 Lane |

- **AP 内执行单元**：STE 负责标量/控制流；MTE（PEU）负责向量计算与访存指令；MMA 负责矩阵乘法指令。
- **PEU 内驻留**：一个 PEU 可容纳 8 个 Wave，各有独立 PC；Wave 被调度到 PEU 后，由 PEU 执行其向量、访存与矩阵指令。术语表把 PEU 记为处理单元、Lane 为数据通路（每 PEU 16 Lane，一次执行一个线程）。
- **RM 分派顺序**：接收 WorkGroup（Block）→ 检查寄存器/共享内存等 → 分配到某 AP → AP 按 Wave 大小切分为多个 Wave → 送往各 PEU。这解释了为什么 block 大小与 64-thread wave 的整数倍关系会影响 PEU 利用率。

## VPG 计算单元

PEU 内部有 4 个 **VPG（Vector Processing Group）**，每个 VPG 是一组 ALU 集合：

| 单元 | 功能 | 数量 / VPG | 数量 / PEU（4 VPG） |
|---|---|---:|---:|
| DPE | 双精度浮点（FP64） | 8 | 32 |
| CPE | 单精度浮点（FP32） | 4 | 16 |
| SPE | 非计算单元 | 4 | 16 |
| MPE | 矩阵计算单元 | 8 | 32 |
| TPE | 超越函数（sin/cos 等） | 1 | 4 |

- 1 VPG = 8 DPE + 4 CPE + 4 SPE + 8 MPE + 1 TPE；1 PEU = 4 VPG = 32 DPE + 16 CPE + 16 SPE + 32 MPE + 4 TPE。
- 术语表的英文展开为 DPE = Double-precision、CPE = Common/Compute、SPE = Special、MPE = Matrix、TPE = Transcendental；名称与计数与架构页一致。这些是源文档口径，未在 C500 上计数验证。

## 每 AP 五个发射槽

C500 每个 AP 每周期最多发射 5 条指令：

| 槽位 | 可发射指令 |
|---|---|
| Slot 1 | 1 Scalar ALU 或 1 Scalar Memory |
| Slot 2 | 1 MMA 或 1 Vector ALU（两者共用） |
| Slot 3 | 1 Vector Memory（Global Load/Store/Atomics） |
| Slot 4 | 1 Shared Memory（Load/Store） |
| Slot 5 | 1 MISC（BRA 等控制流） |

- **用法**：槽 2 由矩阵与向量 ALU 共用，所以 MMA 与普通向量计算不能同周期占槽 2；槽 3 与槽 4 分开意味着 global 访存与 shared 访存理论上可并行发射。想重叠计算与访存，hot loop 的指令组合需要覆盖不同槽位。
- **反例**：把“每周期 5 条”当成“每周期 5 条独立退休”或每条指令 1 cycle 完成是错的；`fmma` 延迟在 GEMM 优化页为 32 cycles（见 [matrix-compute](matrix-compute.md)）。此外源仓 `SUMMARY.md:24` 简写为 “5 指令/cycle (Scalar/MMA/VectorMem/SM/MISC)”，括号中列的类别数少于实际槽位，应以槽位表为准。

## 线程吞吐与粗化

源仓 `hw-limitations.md:52-59` 的推算：

- 每 6 个 cycle 产生 512 个 thread（约 **85 threads/cycle**）。
- 若每 thread 处理 **16 B**，数据需求约 `85 × 16 = 1360 B/cycle`。
- 按 **~955 MHz** 运行，每 cycle 约只能读写 **1200 B/cycle**；计入其他开销，效率约 **50%**。
- 建议每 thread 处理 **2-4 倍数据量**（线程粗化），例如简单 `D = a*b + c` 类 kernel 应提高每线程元素数，而不是一味增大 grid。
- 同文件限制总表（`:14`）把 **Shuffle 延迟大**列为 C500 限制，建议 `内置 Reduce/fast_shuffle` 或优化库而非长 shuffle 链；`Partial Read` 行建议 memory coalesce、block 内复用数据放 shared memory。

> 这里的 955 MHz 是吞吐段口径；同仓 `SUMMARY.md:59` 的峰值公式使用 1125 MHz。本卡不裁决两者，见 [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)。

## Block 大小与 occupancy

- **上限与建议**：源仓 `SUMMARY.md:14,31` 记 Max Threads/Block = 1024；建议 Block Size **≥512**，理由是 C500 wave=64，需要 8+ waves 才能填满 4 PEU。`kernel-optimization.md:56-60` 建议每 AP 至少 8 Active Warps（512 线程，25% occupancy），并提醒关注汇编/占用率报告中的性能悬崖。
- **估算公式**：`StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`，其中 mtreg/streg 按每 wave 上限（256 MTREG / 104 STREG）口径；这是 source-reported 启发式，不是实测占用率。
- **PEU 填充推断**：由 4 PEU/AP、每 PEU 8 resident waves 与 RM 按 Wave 切分（`c500-architecture.md:47,65-70`），一个只有 2 waves（128 线程）的 block 不可能让 4 个 PEU 同时工作；要以 4 PEU 为目标，至少需要 4 waves（256 线程），推荐 512 线程（8 waves，4 PEU × 2 waves）。该推断依赖源仓映射描述，需在目标机验证。
- **不要混淆**：这里的 Warp 指源仓的 64-thread wave（`c500-architecture.md:15,18` 说明教程统一叫 Warp）；编译器/模板层的 logical warp 可能是 32 线程，见 [maca-execution-model](maca-execution-model.md)。

## 适用条件与反例

- **全为 source-reported**：本卡 AP/PEU/VPG/发射槽/吞吐/occupancy 均来自源仓文档与经验条目，无本卡或源仓实测输出；`c500-architecture.md`、`hw-limitations.md`、`kernel-optimization.md`、`SUMMARY.md` 与 `glossary.md` 均无对应实验产物或锁频协议。
- **频率冲突**：吞吐段使用 ~955 MHz；`SUMMARY.md:59` 峰值公式与快速参考使用 1125 MHz；`maca_c500.json` 与 C550 注释另有 955/1500 口径。不要把 955 与 1125 的推导混用；显存时钟与核心频率是不同口径（旧 Wiki 运行时卡记录的 1800 MHz 显存时钟见 [c500](c500.md)，不属于本卡 manifest 来源），不能拿来做核心频率换算。
- **发行宽度 ≠ 吞吐保证**：5 个发射槽仅说明可同时发射的指令类别；如果 warp 依赖链长、槽位空置或 SASS/ISA 实际发射受限制，吞吐仍可能远低于理论。
- **线程吞吐/效率不是普适结论**：50% 效率与 2-4 倍粗化建议基于 16 B/thread 与 ~955 MHz 的文档推算；实际受访问合并、shared 往返、指令 mix 与编译结果影响，应 A/B 测量（见 [gpu-microbenchmark-methodology](../../../kernel/shared/guides/gpu-microbenchmark-methodology.md)）。
- **C550 边界**：本卡不声明 C550；同族继承假设与验证要求见 [c550](c550.md) 与 [c500-to-c550](../../../kernel/shared/interoperability/c500-to-c550.md)。C600-U 的 PEU/VPG/频率口径不得混入。

## 证据与验证边界

- 本卡全部依据本地只读工作区 `metax_agent4kernel_all-master` 的文件行；逐文件 SHA-256/行数见 `sources/evidence/agent4kernel-hw/manifest.tsv`，来源登记见 `sources/registry/agent4kernel-all.yaml`。
- 未运行 CUDA/MACA 探针、未读取硬件计数器、未做编译；没有新实测或硬件观测 claim。
- 未复制原文源码或大表，只引用资源名、槽位/单元计数与出处行。范围仅 C500 文档口径；与已有 [c500](c500.md)、[maca-execution-model](maca-execution-model.md)、[memory-hierarchy](memory-hierarchy.md)、[matrix-compute](matrix-compute.md) 有重叠，本卡定位为执行单元能力画像入口，不替代这些卡。

## 相关卡与参考

- [hw-c500](c500.md) · [hw-c550](c550.md) · [maca-execution-model](maca-execution-model.md) · [memory-hierarchy](memory-hierarchy.md) · [matrix-compute](matrix-compute.md)
- [c500-constraints-cheatsheet](c500-constraints-cheatsheet.md) · [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md) · [metax-hardware-overview-and-support-matrix](metax-hardware-overview-and-support-matrix.md)
- [occupancy-tuning](../../../kernel/shared/optimizations/occupancy-tuning.md) · [thread-coarsening](../../../kernel/shared/optimizations/thread-coarsening.md) · [low-occupancy](../../../kernel/shared/runbooks/low-occupancy.md)
- 来源定位：`metax_kernelopt_wiki/wiki/arch/c500-architecture.md:31-70,218-228`，`metax_kernelopt_wiki/wiki/arch/hw-limitations.md:7-15,52-59`，`metax_kernelopt_wiki/wiki/ref/glossary.md:11-30`，`metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md:46-60`，`metax_kernelopt_wiki/wiki/SUMMARY.md:24-32,54-66`（本地清单 `sources/evidence/agent4kernel-hw/manifest.tsv`）。
