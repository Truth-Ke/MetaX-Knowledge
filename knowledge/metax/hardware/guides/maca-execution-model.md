---
type: Guide
title: 'MACA execution model: AP, PEU, VPG, wave and issue slots'
description: MACA 执行模型（C500/C550 共架构入口）：Grid→GPU、Block→AP、64-thread wave→PEU、PEU 内 8 resident waves/4 VPG/16 lanes、每 AP 每周期 5 个发射槽、资源按 AP/block 归属与寄存器/occupancy 口径，并标注 C500 runtime-verified 与 C550 family-inherited 边界。
tags:
- task.lookup
- task.optimization
- topic.hardware
- topic.architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-22'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/maca-execution-model.md#L1-L234
  locator: wiki/hardware/maca-execution-model.md
  role: reference
- key: wiki-memory
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/memory-hierarchy.md#L1-L256
  locator: wiki/hardware/memory-hierarchy.md
  role: reference
- key: exp-c500-device-query
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L1-L117
  locator: sources/experiments/exp-c500-device-query.md
  role: evidence
- key: exp-c500-device-selection
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-selection.md#L1-L92
  locator: sources/experiments/exp-c500-device-selection.md
  role: evidence
- key: doc-metax-c500-architecture
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L1-L41
  locator: sources/docs/metax-c500-architecture.md
  role: reference
- key: doc-metax-c500-hw-limitations
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-hw-limitations.md#L1-L31
  locator: sources/docs/metax-c500-hw-limitations.md
  role: reference
- key: doc-metax-kernel-optimization
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L1-L28
  locator: sources/docs/metax-kernel-optimization.md
  role: reference
- key: doc-metax-mxmaca-language-compiler
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-mxmaca-language-compiler.md#L1-L34
  locator: sources/docs/metax-mxmaca-language-compiler.md
  role: reference
- key: repo-flashmla-kernel-traits
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/kernel-traits.md#L1-L25
  locator: sources/repos/flashmla/kernel-traits.md
  role: reference
- key: repo-flashattn-kernel-traits
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashattn/kernel-traits.md#L1-L21
  locator: sources/repos/flashattn/kernel-traits.md
  role: reference
- key: repo-mctlass-readme-mx
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md
  role: reference
- key: repo-tilekernels-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tilekernels-metax/README.md#L1-L24
  locator: sources/repos/tilekernels-metax/README.md
  role: reference
aliases:
- hw-maca-execution-model
- MACA execution model
- AP PEU VPG
- wave 64
- hardware wave
- logical warp
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: exec-device-selection
  kind: doc
  section: 核心结论
  scope:
    platforms:
    - c500
  evidence:
  - wiki
  - exp-c500-device-selection
  - exp-c500-device-query
  locator: sources/experiments/exp-c500-device-selection.md
  note: MACA_VISIBLE_DEVICES/CUDA_VISIBLE_DEVICES 过滤并重编号物理设备为 logical 0；mcSetDevice 接受 logical index，物理溯源需 pciBusID/UUID；旧 Wiki 记录单卡可见时 mcSetDevice(1) 返回 mcErrorInvalidDevice。
- id: exec-wave-peu
  kind: doc
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - exp-c500-device-query
  - doc-metax-c500-architecture
  - repo-flashmla-kernel-traits
  locator: sources/docs/metax-c500-architecture.md
  note: C500 wave=64 线程（runtime-verified），block→AP、wave→PEU、16 lanes/PEU、4 PEU/AP×8 waves/PEU 为 source-reported；4×8×64=2048 与 runtime 上限一致但仅 2048 实测；C550 同属 XCORE 1.0，为 family-inherited。
- id: exec-issue-slots
  kind: doc
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - doc-metax-c500-architecture
  - doc-metax-kernel-optimization
  - doc-metax-mxmaca-language-compiler
  locator: sources/docs/metax-c500-architecture.md
  note: 每 AP 每周期 5 个发射槽，MMA 与 vector ALU 共享槽 2；发射宽度不是退休吞吐保证。C550 PEU/VPG 组成未实测。
- id: exec-shared-xcore10
  kind: doc
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - exp-c500-device-query
  - doc-metax-c500-architecture
  - wiki-memory
  locator: wiki/hardware/maca-execution-model.md#L1-L234
  note: C500/C550 共用 XCORE 1.0 阅读入口；Grid→GPU、Block→AP（不跨 AP）、Wave→PEU（16 lanes/PEU，block 分配到 AP 后拆 wave）。资源按 AP/block 归属：AP 持有 2048 threads、64 KiB shared、131072×32-bit 寄存器与 issue slots；block 上限 1024 threads。C500 值为 runtime-verified，C550 为 family-inherited 未实测。
- id: exec-throughput-occupancy
  kind: doc
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - doc-metax-c500-architecture
  - doc-metax-c500-hw-limitations
  - doc-metax-kernel-optimization
  - wiki-memory
  locator: wiki/hardware/memory-hierarchy.md#L58-L77
  note: 线程吞吐 512 threads/6 cycles（~85 threads/cycle）、16B/thread 约 50% 有效带宽（source-reported/experience）；occupancy 源公式 min(floor(2048/mtreg),floor(800/streg)) 在 104 STREG 得 7 waves/PEU（低于硬件最大 8，属推断）；建议 block≥512 或 64 的倍数、每 AP≥8 active waves。C550 仅 family-inherited。
---
# MACA execution model: AP, PEU, VPG, wave and issue slots

## 核心结论

- MACA 逻辑设备索引与物理设备分离：`MACA_VISIBLE_DEVICES`/`CUDA_VISIBLE_DEVICES` 过滤并重编号到 logical 0；`mcSetDevice(n)` 只接受可见集合内的 logical n；需要物理溯源时记录 `pciBusID` 或 UUID。
- C500 硬件调度单位是 64-thread wave（CUDA 兼容层可能称 warp 但有不同宽度）：block 绑定单个 AP，wave 调度到 PEU，PEU 内 16 lanes；每 AP 4 PEU × 8 resident waves × 64 = 2048 threads/AP（只有 2048 为 runtime-verified，4 PEU/8 waves 为 source-reported）。
- 每 PEU 含 4 VPG，每个 VPG = 8 DPE + 4 CPE + 4 SPE + 8 MPE + 1 TPE；1 PEU = 32 DPE + 16 CPE + 16 SPE + 32 MPE + 4 TPE。
- 每 AP 每周期至多 5 个发射槽：标量 ALU/访存、MMA 或 vector ALU、向量访存、shared 访存、MISC/分支；MMA 与 vector ALU 共享槽 2，发射宽度不等于每周期 5 条独立退休。
- C550 同属 XCORE 1.0，PEU/VPG/wave 视图按 family-inherited 作为起点，必须在 C550 主机确认。

## 按问题选读

| 要解决的问题 | 页内定位 |
|---|---|
| Grid/Block/wave 如何映射到 GPU/AP/PEU，资源归谁？ | [核心结论](#核心结论)、[资源归属与 C500/C550 共架构](#资源归属与-c500c550-共架构)、[Software-to-hardware mapping](#software-to-hardware-mapping) |
| 一个 AP 有多少 PEU、resident wave、VPG 与 lane？ | [C500 execution resources](#c500-execution-resources)、[VPG composition](#vpg-composition) |
| 5 个发射槽各执行什么、MMA 与 Vector 共用哪槽？ | [Five issue slots per AP per cycle](#five-issue-slots-per-ap-per-cycle) |
| 硬件 wave=64 与编译器逻辑 warp/32-thread 假设怎么区分？ | [Hardware wave vs compiler logical warp](#hardware-wave-vs-compiler-logical-warp) |
| 设备选择/运行时属性与 C500/C550 共架构边界？ | [Device selection](#device-selection)、[C500/C550 Differences](#c500c550-differences) |
| 约束、SDK/编译器要求、证据边界与源仓补充？ | [Memory/Execution Constraints](#memoryexecution-constraints)、[Compiler and SDK Requirements](#compiler-and-sdk-requirements)、[证据与验证边界](#证据与验证边界)、[源仓补充](#源仓补充) |

## 资源归属与 C500/C550 共架构

本卡与 [MACA memory hierarchy](memory-hierarchy.md)、[MACA matrix compute](matrix-compute.md) 是 C500/C550 共用阅读入口：C550 与 C500 同属 XCORE 1.0，硬件执行模型相同，C550 的数值是 family-inherited 而非实测。型号与 target 差异见 [c500](c500.md)、[c550](c550.md)、[compiler targets](compiler-targets.md) 与 [model lookup](metax-hardware-model-lookup.md)。

| 字段 | SKU/数值 | 单位/口径 | 归属 | 来源类型 | C550 状态 |
|---|---|---|---|---|---|
| 产品/设备名 | MetaX C500（MXC500） | 设备名 | 整卡 | runtime-verified（device name） | MetaX C550（MXC550），product-level |
| Grid / Block | Grid→GPU；Block→AP | 映射规则 | — | source-reported | family-inherited |
| Wave / Thread | Wave→PEU；Thread→Lane（16 lanes/PEU） | 映射规则 | PEU | source-reported | family-inherited |
| AP count | 104 | AP/GPU | 整卡 | C500 runtime-verified | 104 family-inherited |
| Wave size | 64 | threads/wave | 调度 | C500 runtime-verified | 64 family-inherited |
| Max threads per AP | 2048 | threads/AP | AP | C500 runtime-verified | 2048 family-inherited |
| Max threads per block | 1024 | threads/block | block | C500 runtime-verified | 1024 family-inherited |
| 4 PEU/AP × 8 resident waves/PEU | 4 × 8 × 64 = 2048 | threads/AP | AP/PEU | source-reported；仅 2048 总数 runtime-verified | family-inherited，未实测 |
| Issue slots | ≤5 | slot/AP/cycle | AP | source-reported；MMA 与 vector ALU 共用 slot 2 | family-inherited |
| Shared memory/AP | 65536 | B（64 KiB） | AP 总容量 | C500 runtime-verified（`shared_memory_per_multiprocessor`） | 65536 B family-inherited |
| Shared memory/block | 65536 | B（64 KiB） | 每 block 上限 | C500 runtime-verified（`shared_memory_per_block`） | family-inherited |
| Shared allocation rule | 多个 resident block 共享同一 AP 的 64 KiB | 分配规则 | AP → blocks | inferred；64 KiB/block 不是独占额度 | family-inherited；分配粒度未测 |
| Registers/AP | 131072 | 32-bit registers/AP（=512 KiB） | AP | C500 runtime-verified（`regs_per_multiprocessor`） | family-inherited |
| MTREG / STREG | MTREG 2048/AP（512/PEU，2048-bit）；STREG 3200/AP（800/PEU） | 寄存器类容量 | AP/PEU | source-reported | family-inherited |
| Per-wave register caps | 256 MTREG / 104 STREG | 每 wave 上限 | wave | source-reported | family-inherited |
| L2 | 8388608 | B（8 MiB） | 整卡共享 | C500 runtime-verified | family-inherited |
| HBM | 68283269120 | B（mx-smi 65536 MiB） | 整卡 | C500 runtime-verified | 64 GB HBM2e，product-level |
| Core/memory clock | 1125 MHz observed；1800 MHz memory | MHz | 整卡 | core runtime-observed（current）；memory runtime-verified | 未实测 |
| Access hierarchy | registers / shared（BSM/WSM）/ L1（VL1 默认关闭）/ L2 / HBM | 层级 | 片内→片外 | runtime capacity + source-reported microarchitecture | family-inherited |

- **按 AP 还是按 block**：AP 是资源持有者（threads/AP 2048、shared/AP 64 KiB、registers/AP 131072×32-bit、issue slot 按 AP/cycle）；block 是提交单位（最多 1024 threads，绑定单个 AP，不能跨 AP）；wave 调度到 PEU，block 在 AP 上拆分为 64-thread waves。设备属性 `shared_memory_per_block=65536` 是每 block 上限，不是每个 resident block 可同时独占；静态 `__shared__` 与动态 shared 请求都从同一 AP 的 shared 额度分配，动态 shared 的 opt-in/分配粒度细节见 [memory hierarchy](memory-hierarchy.md)。
- **寄存器预算**：runtime `regs_per_multiprocessor=131072×32-bit` 对应 MTREG 2048×2048-bit；STREG 单独统计，不要与 MTREG 盲目相加。源公式 `min(floor(2048/mtreg), floor(800/streg))` 在 104 STREG/wave 时得 7 waves/PEU，低于硬件最大 8，属保守启发式推断，需编译器占用率报告确认。
- **吞吐与 block 建议（source-reported）**：512 threads/6 cycles（~85 threads/cycle）；每线程 16 B 在约 955 MHz 下约 50% 有效带宽，建议线程粗化；block ≥512 或取 64 的整数倍，128-thread block 仅 2 waves，只能激活 2/4 PEU；每 AP 建议至少 8 active waves（25%）。这些是文档/经验值，不是本仓测量。

## 适用条件与反例

- 写 shuffle mask、warp reduction 或 occupancy 模型前必须确认所在层宽度：硬件 wave 为 64，编译/模板层的“逻辑 warp”可能不同；32-bit shuffle mask 只能覆盖半个 wave。
- 设备选择时不要混用 logical 与 physical index：单卡可见集合下 `mcSetDevice(1)` 返回 `mcErrorInvalidDevice`；实验记录必须同时记录可见性环境变量与逻辑号。
- “5 个发射槽”是发射宽度而非吞吐保证；kernel 只有在指令组合填满不同槽位时才能重叠矩阵运算与访存。
- 资源归属不要混用 AP 总容量与 per-block 上限：`shared_memory_per_block=65536` 不代表每个 resident block 可独占 64 KiB；多个 block 共享同一 AP 的 64 KiB。block ≥512 与 occupancy 公式是 source-reported/经验值，不是 runtime 保证。
- C550 的 PEU/VPG 数值不是 C550 实测；不得将 C500 结果当作 C550 运行时事实。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- C500 运行时数值（104 AP、wave 64、2048 threads/AP、1024 threads/block）来自 `sources/experiments/exp-c500-device-query.md`；设备选择行为来自 `sources/experiments/exp-c500-device-selection.md`。
- PEU/VPG 组成、5 issue slots、RM 行为来自旧 Wiki `sources/docs/metax-c500-architecture.md` 等文档，属于 source-reported。
- 本卡未执行 CUDA/MACA 设备选择实验或微架构计数；仅整理固定旧 Wiki 记录。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/maca-execution-model.md#L1-L234)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：4 PEU/AP、8 waves/PEU、4 VPG/PEU 与 5 issue slots 均无本仓实测，来自旧 Wiki source-reported 文档；C550 的 PEU/VPG/wave 继承值未在 C550 主机验证；未实测 logical/physical device 索引组合（仅引用旧 Wiki 固定实验记录）。

## 详细技术参考（固定旧 Wiki 快照）

## Overview

MACA exposes a CUDA-like programming model but maps it to different hardware names.
The key distinction for kernel work is that the hardware scheduling unit on C500 is a
**64-thread wave**, not a 32-thread CUDA warp. Compiler frontends and CUTLASS-derived
templates may still use the word "warp" with a different width. An agent must know
which layer a width belongs to before sizing a block, writing a shuffle mask, or
computing occupancy.

## Device selection

MACA selects devices in two layers, and their indices are not interchangeable:

- `MACA_VISIBLE_DEVICES` / `CUDA_VISIBLE_DEVICES` filter the process's device
  list and **renumber** the selected physical device to logical 0. On this host,
  `MACA_VISIBLE_DEVICES=1` gives logical 0 on physical GPU 1 (`pciBusID=0x09`)
  and `CUDA_VISIBLE_DEVICES=2` gives logical 0 on physical GPU 2
  (`pciBusID=0x0e`).
- `mcSetDevice(n)` selects logical device `n` inside the visible set. With a
  one-item filter only logical 0 exists; `mcSetDevice(1)` returns
  `mcErrorInvalidDevice`.

`mcGetDevice()` returns the logical index, not the physical index. Use
`mcGetDeviceProperties().pciBusID` or the device UUID when physical provenance
matters, and record the visibility variables alongside the requested logical
id. Source: `exp-c500-device-selection`.

## Hardware Model

### Software-to-hardware mapping

| Software abstraction | C500 hardware unit | Mapping rule | Evidence |
|---|---|---|---|
| Grid | GPU | One or more grids execute on the device | source-reported |
| Block | AP | A block is assigned to one AP and cannot span APs | source-reported |
| Wave (CUDA "warp") | PEU | A wave is scheduled onto one PEU | source-reported |
| Thread | Lane | 16 lanes per PEU | source-reported |

The C500 architecture page notes that many internal documents use "wave" and the
tutorial uses "Warp" interchangeably. This wiki standardizes on **wave** for the
64-thread hardware unit and reserves "logical warp" for compiler/template widths.

### C500 execution resources

| Resource | C500 value | Evidence | Locator |
|---|---|---|---|
| AP per GPU | 104 | runtime-verified | `exp-c500-device-query`, `multi_processor_count` |
| DPC per GPU | 8, with 13-14 AP each | source-reported | `doc-metax-c500-architecture`, "C500 (XCore) 架构" |
| PEU per AP | 4 | source-reported | `doc-metax-c500-architecture`, "PEU 内部结构 (VPG)" |
| Resident waves per PEU | 8, each with an independent PC | source-reported | same |
| VPG per PEU | 4 | source-reported | same |
| Lanes per PEU | 16 | source-reported | `doc-metax-c500-architecture`, software/hardware mapping table |
| Threads per wave | 64 | runtime-verified | `exp-c500-device-query`, `warp_size` |
| Threads per AP | 2048 | runtime-verified | `max_threads_per_multi_processor` |
| Threads per block | 1024 | runtime-verified | `max_threads_per_block` |
| AP execution units | STE (scalar), MTE/PEU (vector + memory), MMA (matrix) | source-reported | `doc-metax-c500-architecture`, "AP 内部结构" |
| Resource manager | RM checks registers/shared memory, assigns a WorkGroup to an AP, then splits it into waves | source-reported | `doc-metax-c500-architecture`, "RM" |

The per-AP residency arithmetic is consistent with the runtime limit:

```text
4 PEU/AP x 8 waves/PEU x 64 threads/wave = 2048 threads/AP
```

Only the 2048 result is runtime-verified. The 4-PEU and 8-wave factors are
source-reported.

### VPG composition

| Unit | Composition | Count per PEU |
|---|---|---|
| 1 VPG | 8 DPE (FP64) + 4 CPE (FP32) + 4 SPE + 8 MPE (matrix) + 1 TPE (transcendental) | 4 VPG |
| 1 PEU | 32 DPE + 16 CPE + 16 SPE + 32 MPE + 4 TPE | 1 PEU |

Source: `doc-metax-c500-architecture`, VPG table. The source calls SPE a non-compute
unit. C550 is the same XCORE 1.0 family, so this per-unit breakdown is the
family-inherited starting point; confirm it on a C550 host.

### Five issue slots per AP per cycle

| Slot | Instruction class |
|---|---|
| 1 | 1 scalar ALU or 1 scalar memory |
| 2 | 1 MMA or 1 vector ALU |
| 3 | 1 vector memory (global load/store/atomic) |
| 4 | 1 shared memory (load/store) |
| 5 | 1 MISC (branch and control) |

Source: `doc-metax-c500-architecture`, "AP 指令发射能力". Because MMA and vector ALU
share slot 2, and vector memory and shared memory have separate slots, a kernel can
overlap matrix math with memory traffic only when the instruction mix fills different
slots. "Five issue slots" is an issue-width statement, not a guarantee that five
independent instructions retire every cycle.

## Supported Instructions/APIs

The execution model exposes five instruction classes (table above), a 64-lane wave
with `warpSize == 64`, and subgroup shuffle intrinsics. mcTriton/TileLang and mcTlass
sit above this layer and may describe a "warp" of a different width.

```cpp
// C500 hardware wave = 64 lanes. A full-wave mask needs 64 bits.
unsigned long long full_wave = 0xffffffffffffffffULL;
float other_half = __shfl_xor_sync(full_wave, x, 32); // exchange lanes 0-31 and 32-63

// Bug pattern seen in CUDA-derived code:
// __shfl_down_sync(0xffffffff, x, 16) covers only half of a C500 wave.
```

The 64-bit mask pattern is used in the workbench reduction material
(`doc-metax-c500-architecture`; `doc-metax-kernel-optimization`). The workbench also
records 16-thread subgroup shuffle helpers such as `__shfl_down_sync_16` in mcoplib
C500 code; treat those as source-reported intrinsics whose availability must be
confirmed in the installed headers.

## Memory/Execution Constraints

| Constraint | Consequence | Evidence |
|---|---|---|
| Block -> AP | A block cannot use more than one AP; a large block still runs on one AP. | source-reported |
| Wave -> PEU | A wave cannot span PEUs; a block is split into waves after AP assignment. | source-reported |
| Waves per block | 1024 threads/block = 16 waves; with 4 PEUs that is 4 waves per PEU for one full block. Two such blocks can fill 8 waves/PEU. | inferred from runtime limits and source-reported mapping |
| Waves per AP | 2048/64 = 32 waves per AP at full residency. | inferred from runtime limits |
| Per-wave registers | max 256 MTREG and 104 STREG per wave | source-reported |
| Occupancy formula | `min(floor(2048/mtreg), floor(800/streg))` | source-reported formula |
| STREG-limited residency | at 104 STREG/wave, `floor(800/104) = 7` waves/PEU, below the hardware maximum of 8 | inferred from the source formula |
| Recommended occupancy | at least 8 active waves/AP (25%) | source-reported / experience |
| Block sizing | prefer block sizes that are multiples of 64; 128 threads is only 2 waves and fills only 2 of 4 PEUs | source-reported / experience |
| Shuffle width | use 64-lane masks for a hardware wave; 32-bit masks are a correctness bug | source-reported |
| Atomic support | limited; avoid hot-path global atomics | source-reported / experience |

### Hardware wave vs compiler logical warp

| Layer | "Warp" width | What it controls | Evidence |
|---|---|---|---|
| C500 hardware scheduling | 64 threads | residency, wave-to-PEU assignment, shuffle lanes, block splitting | runtime-verified for the 64 value |
| MACA kernel language | 64 (`warpSize`) | `__shfl_*` masks and wave-level algorithms | source-reported |
| TileLang-derived TileKernels | may be 64; the Engram/fused mapping sets `warp_size=64` | frontend logical warp used for tile/layout mapping | source-reported (`repo-tilekernels-readme`) |
| mcTriton | not covered by a source page here | version-dependent; inspect the generated code or frontend config | pending |
| mcTlass / CUTLASS-derived templates | may be 32; warp-level tile iterators declare `kThreads = 32` | template tile shapes and fragment ownership, not hardware scheduling | source-reported header (`public-mcTlass-3d125cdd/include/mctlass/gemm/warp/mma_tensor_op_tile_iterator.h:139`) |

Rules for agents:

1. Use **64** for C500 occupancy, block splitting, and reduction masks.
2. A 32-thread `kThreads` in an mcTlass/CUTLASS header is a **template convention**
   inherited from NVIDIA CUTLASS; it is not evidence that C500 schedules 32-thread
   waves. The standalone mcTlass arch header still defines `Sm50`..`Sm86` tags with
   `kMinComputeCapability` values (`mcTlass/include/mctlass/arch/arch.h:67-90`), which
   are CUDA policy tags, not MACA chip IDs.
3. A 64-lane TileLang `warp_size` is a frontend choice. It does not by itself
   prove the C550 hardware wave, but C550 is the same XCORE 1.0 family, so 64 is
   the family-inherited starting value; confirm on a C550 host.

## C500/C550 Differences

| Property | C500 | C550 | Rule |
|---|---|---|---|
| AP/PEU/VPG model | source-reported 104 AP, 4 PEU/AP, 4 VPG/PEU | family-inherited (C500-class) | Starting point; verify AP count on C550. |
| Hardware wave | 64, runtime-verified | 64 (family-inherited) | Starting assumption; confirm on C550. |
| Resident waves/PEU | 8, source-reported | family-inherited (8) | Starting point; no C550 occupancy measurement yet. |
| Issue slots | 5, source-reported | family-inherited (5) | Starting point; confirm the C550 issue width. |
| Logical warp in frontends | frontend-dependent | frontend-dependent | Not a chip fact. |

## Compiler and SDK Requirements

| Item | C500 | C550 |
|---|---|---|
| Device image | `xcore1000` (source-reported) | unknown |
| `__MACA_ARCH__` | 1000 (C500 device branch; 1008 also C500 in mcoplib comments) | unknown |
| `warpSize` | 64 | pending |
| Block-size unit | 64 threads | pending |
| `__launch_bounds__` | use to cap registers and prevent spills; max block 1024 | do not assume C500 limits |

See `hw-compiler-targets` for the full target mapping and version pointer.

## Evidence

| Source ID | Exact path or locator | Supports |
|---|---|---|
| `exp-c500-device-query` | `sources/experiments/exp-c500-device-query.md`, results table | 104 AP, wave 64, 2048 threads/AP, 1024 threads/block |
| `doc-metax-c500-architecture` | `old-source:metax_agent4kernel/metax_kernelopt_wiki/wiki/arch/c500-architecture.md`, "硬件并行性", "PEU 内部结构 (VPG)", "AP 指令发射能力" | block->AP, wave->PEU, 4 PEU/AP, 8 waves/PEU, 4 VPG/PEU, 5 issue slots, 8 DPC |
| `doc-metax-c500-hw-limitations` | `old-source:metax_agent4kernel/metax_kernelopt_wiki/wiki/arch/hw-limitations.md`, "Private Memory", "Shuffle 延迟大" | 256 MTREG/wave, high shuffle latency, private memory |
| `doc-metax-kernel-optimization` | `old-source:metax_agent4kernel/metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md` | occupancy formula, 8 active waves/AP recommendation, block sizing, GVM/BSM buffers |
| `doc-metax-mxmaca-language-compiler` | `old-source:metax_agent4kernel/metax_kernelopt_wiki/wiki/arch/mxmaca-language-compiler.md` | `warpSize` = 64, `__global__`/`__shared__` model, compiler flow |
| `repo-flashmla-kernel-traits` | `sources/repos/flashmla/kernel-traits.md`; header `old-source:FlashMLA-b246af19/csrc/flash_kernel/kernel_traits.h` | 4-wave/8-wave tile naming and MACA MMA atoms used by attention kernels |
| `repo-flashattn-kernel-traits` | `sources/repos/flashattn/kernel-traits.md`; header `old-source:flashattn-8f27984/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h` | 4-wave/8-wave tile naming, 16x64x16 atom |
| `repo-mctlass-readme-mx` | `sources/repos/mctlass/README_MX.md`; header `public-mcTlass-3d125cdd/include/mctlass/gemm/warp/mma_tensor_op_tile_iterator.h:139`; `mcTlass/include/mctlass/arch/arch.h:67-90` | 32-thread template warp tile iterators and Sm50..Sm86 ArchTags |
| `repo-tilekernels-readme` | `sources/repos/tilekernels-metax/README.md` | TileLang-derived `warp_size=64` in Engram/fused mapping |

## Related Techniques

This page is the prerequisite for:

- `technique-occupancy-tuning` — waves/AP and register/shared-memory fit.
- `technique-wave-reduction` — 64-lane shuffle and reduction.
- `technique-persistent-kernels` — grid sizing from resident waves.
- `technique-tail-effect` and `technique-load-balancing` — wave-quantization losses.

They inherit C500 constants as family-inherited starting points; re-derive them
before publishing a measured C550 claim.

## Related Kernels

Execution-model assumptions are visible in these kernel pages:

- FlashMLA xcore1000 dense tiles 64x16/8 waves, 32x16/4 waves, 16x16/4 waves
  (`repo-flashmla-kernel-traits`).
- flashattn xcore1000 forward/backward kernels and split-KV combine
  (`repo-flashattn-kernel-traits`).
- mcTlass warp-level MMA tile iterators and 32-thread template convention
  (`repo-mctlass-readme-mx`).

## 相关卡与参考

- [hw-c500](c500.md)
- [hw-c550](c550.md)
- [hw-memory-hierarchy](memory-hierarchy.md)
- [hw-matrix-compute](matrix-compute.md)
- [hw-compiler-targets](compiler-targets.md)
- [hw-c500-gemm-hardware-envelope](c500-gemm-hardware-envelope.md)
- [hw-metax-hardware-model-lookup](metax-hardware-model-lookup.md)
- [hw-c600u-software-evidence](c600u-software-evidence.md)
- 旧 Wiki 固定来源：`wiki/hardware/maca-execution-model.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, xcore, hardware, wave64, peu, vpg, mte, matrix-core, shared-memory, register-file, limitations。

## 源仓补充

需要查源仓 Warp 原语/编程提示、RM 与 PEU 流程以及 `warps_per_peu` 范围口径时，跳到 [c500-constraints-cheatsheet](c500-constraints-cheatsheet.md)、[c500-vector-unit](c500-vector-unit.md) 与 [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)。本卡保留公开来源结论；细节以补充卡为准。
