---
type: Guide
title: 'MACA memory hierarchy: registers, shared, L1, L2 and HBM'
description: MACA 存储层级（C500/C550 共架构入口）：字段逐项口径（SKU/数值/单位/来源类型）、131072×32-bit 寄存器/AP、64 KiB shared/AP 与 per-block 上限及多 block 共享、MTREG/STREG、BSM/WSM bank 规则、默认关闭的 Vector L1、带宽/时钟口径与 C550 family-inherited 边界。
tags:
- task.lookup
- task.optimization
- topic.hardware
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-22'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/memory-hierarchy.md#L1-L256
  locator: wiki/hardware/memory-hierarchy.md
  role: reference
- key: wiki-c550
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/c550.md#L1-L231
  locator: wiki/hardware/c550.md
  role: reference
- key: torch-info
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/compile/sdk-3.8.2.6/torch-info.txt#L8-L9
  locator: artifacts/compile/sdk-3.8.2.6/torch-info.txt:8-9
  role: evidence
- key: exp-c500-device-query
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L1-L117
  locator: sources/experiments/exp-c500-device-query.md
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
- key: doc-mcoplib-c500-optimization-guide
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-c500-optimization-guide.md#L1-L25
  locator: sources/docs/mcoplib-c500-optimization-guide.md
  role: reference
- key: doc-mcoplib-c600-optimization-guide
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-c600-optimization-guide.md#L1-L20
  locator: sources/docs/mcoplib-c600-optimization-guide.md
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
aliases:
- hw-memory-hierarchy
- MACA memory hierarchy
- C500 shared memory
- MTREG STREG
- VL1
- 64 KiB shared
- 8 MiB L2
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: memory-runtime-capacities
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
  locator: sources/experiments/exp-c500-device-query.md
  note: C500 固定旧 Wiki 运行时记录（2026-11-30）：131072×32-bit 寄存器/AP、65536 B shared/AP 与 /block、8 MiB L2、68283269120 B HBM、1800 MHz/4096-bit；1843.2 GB/s 为推算值。C550 继承值未实测。
- id: memory-register-budgets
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
  locator: sources/docs/metax-c500-architecture.md
  note: MTREG 2048/AP、STREG 3200/AP，每 wave 上限 256 MTREG/104 STREG；源公式在 104 STREG 得 7 waves/PEU（硬件最大 8）是推断，需占用率报告验证；不要与 runtime regs_per_multiprocessor 盲目相加。C550 仅 family-inherited。
- id: memory-shared-l1-traps
  kind: doc
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - doc-mcoplib-c500-optimization-guide
  - doc-mcoplib-c600-optimization-guide
  - repo-flashattn-kernel-traits
  locator: wiki/hardware/memory-hierarchy.md#L22-L42
  note: 64 KiB shared/AP 由多 block 共享而非每 block 独占；Vector L1 默认关闭；L1 line size 旧文档有冲突；private memory 位于片外；C550 仅 family-inherited。
- id: memory-field-units
  kind: doc
  section: 字段逐项口径
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - exp-c500-device-query
  - doc-metax-c500-architecture
  - wiki-c550
  - torch-info
  locator: wiki/hardware/memory-hierarchy.md#L43-L59
  note: 逐项列出 SKU、数值、单位、AP/block 归属与来源类型；固定旧 Wiki 的 artifacts/compile/sdk-3.8.2.6/torch-info.txt:8-9 分别报告 shared_memory_per_multiprocessor=65536 与 shared_memory_per_block=65536（均为 B 的 runtime device property），per-block 值是上限而非独占额度；静态/动态 shared 都占用 AP 总 64 KiB；旧资料 16 KiB/block 与 64 KiB runtime property 冲突未消解，仅作上下文。C550 继承值未实测。
- id: memory-bandwidth-provenance
  kind: doc
  section: 带宽与时钟口径
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - exp-c500-device-query
  - doc-metax-c500-architecture
  - doc-mcoplib-c500-optimization-guide
  - wiki-c550
  locator: wiki/hardware/memory-hierarchy.md#L94-L158
  note: 1843.2 GB/s 是 2×1800MHz×4096bit/8 的推导上限；1558 GB/s 读带宽为旧 Wiki 单次历史观测（未锁频）；679/1358 GB/s 是拷贝单/双向口径；1.2 TB/s 理论、600-800 GB/s 有效、1.55 TB/s、~1800 GB/s 为文档/脚本口径；1843 B/cycle 是单位冲突不可用；C550 1600-1800 GB/s 为产品档位而非实测。1125 MHz 为运行时观察，955 MHz 为文档/经验口径。
---
# MACA memory hierarchy: registers, shared, L1, L2 and HBM

## 核心结论

- C500 运行时容量（固定旧 Wiki 2026-11-30 记录）：131072×32-bit 寄存器/AP、64 KiB shared/AP 与 /block、8 MiB L2、HBM 容量 68283269120 B（mx-smi 65536 MiB，可用 63.6 GiB）、内存时钟 1800 MHz、总线 4096 bit；1843.2 GB/s 是推算值而非实测。
- 寄存器分 MTREG（向量，2048/AP=512/PEU，2048-bit 每 MTREG=64 lanes×32-bit）与 STREG（标量，3200/AP=800/PEU，仅 LDU 可访问，可与 MTREG 交换）；每 wave 上限 256 MTREG 与 104 STREG，源公式 `min(floor(2048/mtreg),floor(800/streg))` 在 104 STREG 时给出 7 waves/PEU，低于硬件最大 8。
- shared memory（BSM/WSM）64 KiB/AP 由多个 resident block 共享，并非每 block 同时可用 64 KiB；bank 32×4 B、128 B/cycle/AP、延迟约 60/64 cycles、同地址广播/同 bank 不同地址冲突；BSM 16 entries 且连续 `sts` 可能停顿。
- L1 分层：Vector L1 32 KiB/AP 默认关闭（未开启时全局向量访存走 L2）；Scalar L1 32 KiB 由 2 AP 共享；Instruction L1 32 KiB；D-cache L1 16 KiB；L2 共享 8 MiB、128 B line。
- private memory 名不副实，实际在片外；spill 远慢于寄存器，应通过 `.local`/`ld.local`/`st.local`/`ldp` 检测。

## 按问题选读

| 要解决的问题 | 页内定位 |
|---|---|
| 寄存器/shared/L1/L2/HBM 的容量、单位与来源类型？ | [核心结论](#核心结论)、[字段逐项口径](#字段逐项口径)、[Runtime-verified capacities](#runtime-verified-capacities) |
| MTREG/STREG 预算与每 wave 上限？ | [Registers: MTREG and STREG](#registers-mtreg-and-streg) |
| shared/BSM/WSM 的归属、bank 与多 block 共享？ | [Shared memory (BSM/WSM)](#shared-memory-bsmwsm)、[Memory/Execution Constraints](#memoryexecution-constraints) |
| Vector L1 是否默认开启、何时走 L2？ | [L1 caches and default-off behavior](#l1-caches-and-default-off-behavior) |
| L2/HBM 容量、延迟、带宽的证据标签与冲突？ | [L2](#l2)、[HBM](#hbm)、[带宽与时钟口径](#带宽与时钟口径)、[Latency and bandwidth claims with evidence tags](#latency-and-bandwidth-claims-with-evidence-tags)、[Conflict summary](#conflict-summary) |
| C500/C550 差异、约束与证据边界？ | [C500/C550 Differences](#c500c550-differences)、[证据与验证边界](#证据与验证边界)、[源仓补充](#源仓补充) |

## 字段逐项口径

本卡与 [MACA execution model](maca-execution-model.md)、[MACA matrix compute](matrix-compute.md) 是 C500/C550 共用阅读入口。下表按字段列出 SKU、数值、单位、归属与来源类型；C500 运行时字段来自 2026-11-30 单台 8×C500 主机记录（MACA 3.8.2.6、KMD 2.15.9、torch 2.10.0+metax3.8.2.2），C550 行仅为同族 family-inherited 继承值，未在 C550 主机验证。

| 字段 | SKU | 数值 | 单位/口径 | 归属 | 来源类型 | C550 状态 |
|---|---|---|---|---|---|---|
| 设备名 | C500 | MetaX C500 | 设备属性 `name` | 整卡 | runtime-verified | MetaX C550（MXC550），product-level |
| Registers/AP | C500 | 131072 | 32-bit registers/AP（=512 KiB） | AP | runtime-verified（`regs_per_multiprocessor`） | 131072×32-bit family-inherited |
| MTREG | C500 | 2048（512/PEU） | 2048-bit/MTREG（64 lanes×32-bit） | AP/PEU | source-reported | family-inherited |
| STREG | C500 | 3200（800/PEU） | 32-bit/STREG | AP/PEU | source-reported | family-inherited |
| Per-wave register cap | C500 | 256 MTREG / 104 STREG | 每 wave 上限 | wave | source-reported | family-inherited |
| Shared memory/AP | C500 | 65536 | B（64 KiB） | AP 总容量 | runtime-verified（`shared_memory_per_multiprocessor`） | 65536 B family-inherited |
| Shared memory/block | C500 | 65536 | B（64 KiB） | 每 block 上限 | runtime-verified（`shared_memory_per_block`） | family-inherited |
| Shared allocation | C500 | 多 resident block 共享 AP 的 64 KiB | 分配规则 | AP → blocks | inferred（设备属性是上限，不是独占额度） | family-inherited；分配粒度未测 |
| Shared bank | C500 | 32 banks × 4 B；128 B/cycle/AP | 银行/带宽 | AP | source-reported | family-inherited |
| Shared latency | C500 | ~60（文档）/64（微基准参考） | cycles | AP | source-reported | family-inherited |
| Vector L1 | C500 | 32 KiB/AP，默认关闭 | 容量/开关 | AP | source-reported | family-inherited；确认开关 |
| Scalar L1 / IL1 / D-cache L1 | C500 | 32 KiB/2 AP；32 KiB；16 KiB | 容量 | AP | source-reported | family-inherited |
| L2 | C500 | 8388608 | B（8 MiB），128 B line，4096 B/cycle | 整卡共享 | capacity runtime-verified；geometry/bandwidth source-reported | 8 MiB family-inherited |
| HBM | C500 | 68283269120 | B（mx-smi 65536 MiB） | 整卡 | runtime-verified | 64 GB HBM2e product-level |
| Memory clock / bus | C500 | 1800 MHz / 4096 bit | 时钟/位宽 | 整卡 | runtime-verified | 未实测 |
| HBM bandwidth | C500 | 1843.2（推导）；1558（历史读观测） | GB/s | 整卡 | inferred vs measured-unverified | 1600-1800 GB/s product class，不是实测 |

- **device property 与静态/动态分配**：固定旧 Wiki 记录的 `artifacts/compile/sdk-3.8.2.6/torch-info.txt:8-9` 分别报告 `shared_memory_per_multiprocessor 65536` 与 `shared_memory_per_block 65536`（单位 B）。前者是同一 AP 上所有 resident block 的总共享容量，后者表示单 block 可声明的上限（静态 `__shared__` 或动态 shared 请求都受该上限约束）；按 runtime 上限，一个声明 64 KiB 静态数组的 block 若实际占用 65536 B 且无额外开销，则该 AP 剩余 shared 额度为 0，资源上限为至多 1 个该 block/AP。这只是给定假设下的容量上限，不是实际驻留保证；实际驻留还受分配粒度、动态/额外 shared、编译寄存器与运行时调度影响，不能用声明值单独断言。旧 Wiki c500 冲突表另记工作台常量页/指南的“total 64 KB / per_block 16 KB”说法（见 `wiki/hardware/c500.md` 冲突表），与 runtime property `65536 B` 和 512-thread/64-KB 推荐配置冲突，保留为未消解版本/口径差异；不要把 16 KiB/block 当作当前 C500 分配规则。mcoplib C500 guide 的 164 KB/AP 注释同样不被 runtime/头条支持（疑为 A100 来源，见 c500 冲突表）。动态 shared 的 `cudaFuncSetAttribute` 出现在工作台代码注释中，但本仓未测量其阈值/opt-in 行为，且未确认 16B/128B 对齐、分配粒度和碎片对驻留的影响，应通过编译器/运行时在目标机确认。

## 带宽与时钟口径

| 指标 | 数值 | 单位/口径 | 来源类型 | 用途与限制 |
|---|---|---|---|---|
| HBM 时钟/位宽 | 1800 MHz / 4096 bit | 时钟/位宽 | runtime-verified | 推导上界的输入；不要与核心频率 1125/955 MHz 混淆 |
| HBM 推导上限 | 1843.2 | GB/s（`2 × 1800 MHz × 4096 bit / 8`，假定 DDR×2） | inferred | 只是算术上限，不是实测；也不等于 C550 产品档位 |
| HBM 历史读带宽 | 1558 | GB/s（gpuBenchmark 单次运行，未锁频，共享主机） | measured-unverified（旧 Wiki 记录） | 与 1.55 TB/s 文档量级一致；不可当作通用/锁频上限 |
| HBM 拷贝带宽 | 679 单向 / 1358 读+写 | GB/s | measured-unverified（旧 Wiki 记录） | 同时写读时按 1358 计入，不要与只读 1558 直接比较 |
| 文档/脚本带宽值 | ~1.55 TB/s；~1800 GB/s；1.2 TB/s 理论；600-800 GB/s 有效；1 TB/s 目标 | 多种口径 | source-reported / 代码常量 | 分别代表文档旁证、教程量级、理论/有效/目标；禁止互相替代或作利用率分母而未标口径 |
| 单位冲突值 | ~1843 B/cycle | B/cycle | source-reported 微基准表，单位冲突 | 与 ~1843 GB/s 出自同一工作台不同文件；禁止导入为带宽值 |
| 核心频率 | 1125 MHz（2026-11-30 `mx-smi --show-clock`）vs 955 MHz（文档/经验口径） | MHz | 1125 runtime-observed（current）；955 source-reported | 1800 MHz 是显存时钟；峰值推导在 1125/955 下分别给出不同上限；未在 C550 主机核实 |
| Shared 带宽峰值（推导） | 14976 @1125 MHz；12712.96 @955 MHz | GB/s（`104 AP × 128 B/cycle/AP × f`） | inferred（输入 source-reported） | 这是工作台口径推导，不是测量；与 tutorial 的 ~14976 GB/s 一致 |
| L2 带宽峰值（推导） | 4608 @1125 MHz | GB/s（`4096 B/cycle × 1.125 GHz`） | inferred（输入 source-reported） | 仅作量级核算，不是实测 |
| FP32 MMA 峰值（推导） | 29.952 @1125 MHz；25.426 @955 MHz | TFLOPS（`2048 FLOP × 104 AP × 4 PEU / 32 cycles × f`） | inferred（输入 source-reported） | 假设 4 PEU/AP、fmma 32 cycle、16×16×4=2048 FLOP；与标称/门限不是同一层 |
| C550 产品 HBM 档位 | 1600-1800 | GB/s，产品 class | product source-reported | 与 C500 实测/推导不同数量与口径；C550 无本机基准 |
| C550 8-card 互连 | 896 | GB/s，8 卡聚合 | product source-reported | 整机互连聚合，不是单卡 HBM 也不是单卡拷贝 |

## 适用条件与反例

- occupancy 计算不要把 STREG 与 runtime `regs_per_multiprocessor`（对应 MTREG 131072×32-bit）盲目相加；STREG 单独统计，源公式本身是保守启发式。
- 不能把 64 KiB/block 当作每个 resident block 的独占额度；多个 block 共享同一 AP 的 64 KiB shared 容量。
- 不能把 C500 描述为有透明 32 KiB Vector L1：VL1 默认关闭，需显式开启；L1 line size 在旧文档不一致，L2 line 为 128 B。
- 推理/优化引用带宽时必须区分 1843.2 GB/s 推算值、1558 GB/s 实测读带宽与拷贝带宽；`GVM/BSM` stall 与 16 B/thread 有效带宽限制属于 source-reported 经验。
- C550 存储容量/size 均按 C500 family-inherited，无 C550 主机验证。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 容量/时钟/总线值来自 `sources/experiments/exp-c500-device-query.md`（runtime-verified，2026-11-30）。
- MTREG/STREG、BSM/WSM、L1/L2/HBM 延迟与带宽规则来自旧 Wiki `sources/docs/metax-c500-architecture.md`、`metax-c500-hw-limitations.md`、`metax-kernel-optimization.md`、`mcoplib-c500-optimization-guide.md` 等（source-reported/inferred）。
- 本卡未运行存储微基准或占用率实验；HBM 实测数据来自旧 Wiki gpuBenchmark 记录而非本仓复测。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/memory-hierarchy.md#L1-L256)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：C550 的存储层级容量与带宽无主机验证，均为 family-inherited；MTREG/STREG 占用率公式为 source-reported 启发式，未在编译器占用率报告或硬件上验证 7 vs 8 waves；L1 line size 等旧文档存在不一致；“max 16 KB per block”与 64 KiB 的冲突未消解；未在本仓重跑任何存储带宽/延迟微基准。

## 详细技术参考（固定旧 Wiki 快照）

## Overview

C500 presents a five-level memory path: registers, shared memory (BSM/WSM) and the
private L1 caches inside or near the AP, a shared 8 MiB L2, and HBM. The runtime
device query establishes the capacities; the per-cycle latency and bandwidth numbers
come from a microbenchmark table and must not be treated as measured for a specific
kernel without repeating the protocol.

```text
HBM (64 GB, runtime)
  |
L2 (8 MiB, runtime; ~170 cycles, 4096 B/cycle source-reported)
  |\
  | +-- Vector L1 32 KiB/AP, default OFF
  | +-- Scalar L1 32 KiB shared by 2 AP
  | +-- Instruction L1 32 KiB, D-cache L1 16 KiB
  |
MTREG / STREG (131072 x 32-bit per AP, runtime)
Shared memory BSM/WSM (64 KiB per AP, runtime; 32 banks x 4 B source-reported)
```

## Hardware Model

### Runtime-verified capacities

| Level | Value | Evidence | Locator |
|---|---|---|---|
| Registers per AP | 131072 x 32-bit | runtime-verified | `exp-c500-device-query`, `regs_per_multiprocessor` |
| Shared memory per AP | 65536 B (64 KiB) | runtime-verified | `shared_memory_per_multiprocessor` |
| Shared memory per block | 65536 B (64 KiB) | runtime-verified | `shared_memory_per_block` |
| L2 cache | 8388608 B (8 MiB) | runtime-verified | `L2_cache_size` |
| HBM capacity | 68283269120 B (mx-smi 65536 MiB; 63.6 GiB usable) | runtime-verified | device properties and `mx-smi` |
| Memory clock | 1800 MHz | runtime-verified | `memory_clock_rate` |
| Memory bus width | 4096 bit | runtime-verified | `memory_bus_width` |
| Derived HBM bandwidth | 1843.2 GB/s | inferred from `2 x 1800 MHz x 4096 bit / 8`, DDR factor 2 assumed | not measured; pending |

### Registers: MTREG and STREG

| Register class | Capacity/AP | Per PEU | Width / access | Evidence |
|---|---|---|---|---|
| MTREG (vector) | 2048 | 512 | 2048-bit per MTREG (32 bit x 64 lanes); each thread accesses its own 32-bit slice; thread-private | source-reported |
| STREG (scalar) | 3200 | 800 | 32-bit; only LDU-accessible; exchangeable with MTREG | source-reported |
| TTMP | 16 | - | 32-bit; trap mode only; physically STREG | source-reported |
| Per-wave cap | 256 MTREG and 104 STREG | - | limits per wave, not per thread pool | source-reported |

The runtime `regs_per_multiprocessor` of 131072 x 32-bit matches the MTREG arithmetic
(`2048 x 2048 bit = 131072 x 32-bit`). The STREG scalar file (3200/AP) is reported
separately; the runtime property is not documented as including it, so do not add the
two blindly when checking occupancy. The architecture table gives the MTREG width as
`32 x 64 = 2048-bit`, i.e. a 32-bit slice per lane across 64 lanes.

Per-wave caps drive occupancy: a wave can use at most 256 MTREG and 104 STREG. The
source-reported occupancy formula is `min(floor(2048/mtreg), floor(800/streg))`; at
104 STREG/wave it yields 7 waves/PEU, below the hardware residency maximum of 8. That
7-wave result is an inference from the formula, not a measurement.

### Shared memory (BSM/WSM)

| Property | Value | Evidence |
|---|---|---|
| Capacity | 64 KiB per AP and per block | runtime-verified |
| Banking | 32 banks x 4 B; 512 x 32 two-port RAM; 1R/1W per cycle; 32 bit/cycle/bank | source-reported |
| Bandwidth | 128 B/cycle/AP | source-reported |
| Latency | ~60 cycles prose; 64 cycles microbenchmark | source-reported |
| Access width rules | b16/b32 conflict check over 32-thread groups; b64 over 16-thread groups; b128 over 8-thread groups | source-reported |
| Same address | broadcast | source-reported |
| Same bank, different address | n-way conflict, 1/n throughput | source-reported |
| BSM buffer | 16 entries, two channels (PEU0/1 and PEU2/3); `sts` cannot issue on consecutive cycles | source-reported |
| Async staging | global -> shared path can use BSM plus `arrive_gvmcnt`; a direct global -> SM (`GvmFlBsm`) path also exists | source-reported |

The runtime property `shared_memory_per_block = 65536` is a per-block cap. It does not
mean that every resident block can receive 64 KiB at the same time: multiple blocks on
one AP share the 64 KiB AP capacity. The workbench also contains a conflicting "max
16 KB per block" claim; that is a per-block allocation statement, not the AP capacity,
and is unreconciled (see the conflict summary below).

### L1 caches and default-off behavior

| Cache | Size | Behavior | Evidence |
|---|---|---|---|
| Vector L1 (VL1) | 32 KiB per AP | **Default off**. Global vector loads are served by L2 unless VL1 is enabled. Geometry: 128 B x 64-way x 4 sets. | source-reported |
| Scalar L1 (SL1) | 32 KiB shared by 2 AP | Read-only constant + code; supports invalidate. | source-reported |
| Instruction L1 (IL1) | 32 KiB | Subset of SL1; independent ATUL1 unit. | source-reported |
| D-cache L1 | 16 KiB | Constant cache; 64 B x 4-way x 32-set x 2-bank. | source-reported |

The default-off VL1 is a first-order performance fact: an access that would hit in an
L1 on a GPU with L1 enabled goes to L2 on C500. Do not describe C500 as having a
transparent 32 KiB vector L1 without stating that it is disabled by default. L1 line
size claims are not consistent across workbench documents; the line size recorded here
is the 128 B L2 line (source-reported). Do not conflate an L1 line claim with the L2
line.

### L2

| Property | Value | Evidence |
|---|---|---|
| Capacity | 8 MiB, shared by all APs | runtime-verified |
| Line | 128 B | source-reported |
| Geometry | 128 B x 16-way x 128-set x 32 L2C block | source-reported |
| Latency | 170 cycles microbenchmark; ~200 ns prose | source-reported |
| Bandwidth | 4096 B/cycle | source-reported |
| Duplex | DRAM <-> L2 is half duplex | source-reported |

### HBM

| Property | Value | Evidence |
|---|---|---|
| Capacity | 64 GB (68283269120 B usable) | runtime-verified |
| Latency | 420 cycles microbenchmark; >400 ns prose | source-reported |
| Bandwidth, per-cycle table | ~1843 B/cycle | source-reported microbenchmark; unit conflicts with the GB/s rendering |
| Bandwidth, derived | 1843.2 GB/s from 1800 MHz x 4096-bit, DDR factor 2 | inferred |
| Memory clock / bus | 1800 MHz / 4096 bit | runtime-verified |

### Latency and bandwidth claims with evidence tags

| Claim | Value | Evidence tag | Source / locator |
|---|---|---|---|
| Shared memory latency | 64 cycles | source-reported microbenchmark | `doc-metax-c500-architecture`, "Microbenchmark 参考值" |
| Shared memory bandwidth | 128 B/cycle/AP | source-reported | `doc-metax-c500-architecture`, storage table |
| L2 latency | 170 cycles | source-reported microbenchmark | same, microbenchmark table |
| L2 bandwidth | 4096 B/cycle | source-reported | same, storage and microbenchmark tables |
| DRAM latency | 420 cycles | source-reported microbenchmark | same, microbenchmark table |
| DRAM bandwidth | 1843 B/cycle | source-reported microbenchmark, unit conflict | same, microbenchmark table |
| HBM bandwidth from clock/bus | 1843.2 GB/s | inferred | `exp-c500-device-query` results |
| HBM bandwidth, alternative | ~1.55 TB/s | source-reported guide | `doc-mcoplib-c500-optimization-guide`, L23 |
| HBM bandwidth, alternative | ~1800 GB/s | source-reported workbench | `metax_kernelopt_wiki/wiki/guide/kernel-sgemm.md:109` (not a source page) |
| HBM bandwidth, alternative | 1.2 TB/s theoretical; 600-800 GB/s effective | source-reported workbench | `vllm_opt_skill/.../maca-c500-optimization-guide.md:30` (not a source page) |
| Shared memory capacity, conflicting | 164 KB | conflict, unsupported | `doc-mcoplib-c500-optimization-guide`, L124-129 code comment |

### Conflict summary

| Topic | Values in the material | Resolution |
|---|---|---|
| Shared memory | 64 KiB/AP and /block (runtime); "164 KB max" code comment; 16 KB/block workbench spec | Use 64 KiB. 164 KB is unsupported and appears A100-derived; 16 KB is an unreconciled per-block allocation claim. |
| HBM bandwidth | 1843.2 GB/s inferred; 1843 B/cycle microbench; ~1800 GB/s; ~1.55 TB/s; 1.2 TB/s theoretical / 600-800 GB/s effective | No single measured value. Use the runtime-derived 1843.2 GB/s only as an inferred ceiling and state the DDR assumption. |
| Clock | 955 MHz vs 1125 MHz core clock | Runtime query exposes only memory clock 1800 MHz. Neither core clock is verified. |
| L2 line vs L1 line | 128 B L2 line; separate workbench spec claims a 1024 B L1 line | Different cache levels; do not conflate. |

## Supported Instructions/APIs

| Operation | Supported forms / rules | Evidence |
|---|---|---|
| Global load/store widths | 1, 2, 4, 8, 16 B; natural alignment required; vector types auto-align | source-reported |
| Wide loads | `ldg.b32`, `ldg.b64`, `ldg.b128`; consecutive `b32` pairs may merge to `b64`, max `b128`; sub-`b32` loads never merge | source-reported |
| Struct alignment | use `__align__(n)`; non-natural 8/16 B access can read the wrong neighboring word | source-reported |
| Read-only hint | `__ldg()` only for read-only data; one MACA cu-bridge ReLU case failed host compilation with `__ldg` (`maca_kernel_optimize_assistant/skills/maca_operator_skill/references/cases/relu_float4_grid_opt.md`, Round 7) | source-reported / experience |
| Shared access | typed LDS/STS; async copy staging via BSM and `arrive_gvmcnt` | source-reported |
| Cache control | Vector L1 is off by default; global path goes to L2 | source-reported |

Minimal query for the capacities that matter to occupancy:

```python
import torch
p = torch.cuda.get_device_properties(0)
smem_ap = p.shared_memory_per_multiprocessor      # C500: 65536
smem_block = p.shared_memory_per_block            # C500: 65536
regs = p.regs_per_multiprocessor                  # C500: 131072 (32-bit)
l2 = p.L2_cache_size                              # C500: 8388608
waves = p.max_threads_per_multi_processor // p.warp_size  # 2048/64 = 32
print(smem_ap, smem_block, regs, l2, waves)
```

## Memory/Execution Constraints

| Constraint | Rule | Evidence |
|---|---|---|
| Occupancy | `min(floor(2048/mtreg), floor(800/streg))` waves; at 104 STREG/wave, 7 waves/PEU | source-reported formula; 7 is inferred |
| Shared budget | 64 KiB per AP, shared by resident blocks; one 64 KiB block can exclude others | runtime-verified capacity; allocation behavior inferred |
| Per-wave registers | 256 MTREG, 104 STREG maximum | source-reported |
| Private memory | Off-chip; spills show as `.local`/`ld.local`/`st.local` or `ldp`; far slower than registers | source-reported |
| Partial write | A partial 128 B cache-line write triggers read-modify-write; GVM store-to-arrive >600 ns is the trace symptom | source-reported |
| Coalescing | 16-thread groups align into 128 B transactions; 32 B minimum, 128 B optimal | source-reported |
| L2 reuse | Depends on block dispatch order (x, y, z); swap grid x/y when M >> N | source-reported / experience |
| Half duplex | DRAM <-> L2 is half duplex; mixed read/write streams can lose bandwidth | source-reported |
| Page size | `xcore_page_size=16` selects a 256 MB page; the same section says use a 2 MB page for ranges <=64 MB; the two statements are unreconciled | source-reported, unresolved |
| Atomics | Limited; avoid hot-path global atomics | source-reported / experience |

## C500/C550 Differences

| Property | C500 | C550 | Rule |
|---|---|---|---|
| Shared memory | 64 KiB/AP, runtime-verified | 64 KiB/AP (family-inherited) | Starting tile budget for C550; confirm on a C550 query. |
| Registers | 131072 x 32-bit/AP, runtime-verified | 131072 x 32-bit/AP (family-inherited) | Starting point; confirm the C550 register model. |
| L2 | 8 MiB, runtime-verified | 8 MiB (family-inherited) | Starting point; confirm. |
| HBM capacity | 68283269120 B, runtime-verified | 64 GB HBM2e, product-level | Capacity only. |
| HBM bandwidth | 1843.2 GB/s inferred; 1558 GB/s measured read-only | 1600-1800 GB/s product class; 896 GB/s is an 8-card interconnect aggregate | Product class vs measured; not directly comparable. |
| L1 organization | source-reported default-off VL1 | family-inherited (C500-class) | Confirm on C550. |
| Shared-memory threshold behavior | 65536 B reported by torch | family-inherited 65536 B; workbench TileLang stage thresholds are not C550-specific | Use as a starting point, then verify. |

## Compiler and SDK Requirements

| Item | C500 | C550 |
|---|---|---|
| Runtime shared-memory property | 65536 B for both AP and block | 65536 B (family-inherited); confirm with a C550 query |
| Dynamic shared memory | request within the 64 KiB per-block cap; `cudaFuncSetAttribute` used in workbench code | same family-inherited cap; confirm |
| C600 comparison | mcoplib probes `sharedMemPerBlock > 65536` to detect C600-class devices (`mcoplib/op/vllm/layernorm_kernels.cu:2534`); this uses the same property axis | C500/C550 use xcore1000; the C600 probe is separate |
| Registers | `__launch_bounds__` can cap registers and prevent spills; per-wave caps 256 MTREG / 104 STREG | family-inherited C500-class caps; confirm |
| SDK | MACA 3.8.2.6, mxcc 1.0.0 on the verified C500 host | record the C550 SDK before a measured claim |

See `hw-compiler-targets` for the target and version mapping.

## Evidence

| Source ID | Exact path or locator | Supports |
|---|---|---|
| `exp-c500-device-query` | `sources/experiments/exp-c500-device-query.md`, results table | shared 65536 B, regs 131072, L2 8388608 B, HBM capacity, 1800 MHz, 4096-bit bus |
| `doc-metax-c500-architecture` | `old-source:metax_agent4kernel/metax_kernelopt_wiki/wiki/arch/c500-architecture.md`, "存储子系统", "寄存器类型详解", "缓存层级关系", "数据通路类型", "Microbenchmark 参考值" | MTREG/STREG, shared/L1/L2/HBM latency and bandwidth, cache geometry, half duplex |
| `doc-metax-c500-hw-limitations` | `old-source:metax_agent4kernel/metax_kernelopt_wiki/wiki/arch/hw-limitations.md`, "Private Memory", "Partial Write", "Page Size Dilemma" | private memory, partial write, page-size unresolved note |
| `doc-metax-kernel-optimization` | `old-source:metax_agent4kernel/metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md` | occupancy, bank-conflict widths, GVM/BSM buffers, coalescing, load-width merging |
| `doc-mcoplib-c500-optimization-guide` | `mcoplib-39511c53/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:16-26,124-129` | 1.55 TB/s claim, L1/L2 32 KB/8 MB, 164 KB comment |
| `doc-mcoplib-c600-optimization-guide` | `mcoplib-39511c53/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:43-48` | C600-U 128 KB/AP, 32 KB L1, 2 MB L2 as a contrast, not a C500/C550 fact |
| `repo-flashattn-kernel-traits` | `sources/repos/flashattn/kernel-traits.md`; header `old-source:flashattn-8f27984/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h` | xcore1000 shared-memory cap 64 KiB vs xcore1500 128 KiB in consumer kernels |

## Related Techniques

This page is the basis for:

- `technique-shared-memory-tiling` and `technique-swizzling` — bank-conflict-free staging.
- `technique-vectorized-loads` — coalesced global access and transaction widths.
- `technique-double-buffering` and `technique-async-copy-maca` — BSM staging and overlap.
- `technique-persistent-kernels` — L2-aware tile scheduling.
- `technique-register-budgeting` — register/private-memory trade-offs.

On C550, start from the family-inherited capacities; require a C550 capacity query
before publishing a measured claim.

## Related Kernels

Memory-hierarchy assumptions are visible in these kernel pages:

- FlashMLA and flashattn attention kernels: shared-memory staging and 64 KiB/128 KiB
  xcore caps (`repo-flashattn-kernel-traits`).
- mcTlass GEMM templates: shared-memory multistage pipelines (`repo-mctlass-readme-mx`).
- mcoplib normalization, cache and quantization kernels: the C500/C600 case studies in
  `doc-mcoplib-c500-optimization-guide` and `doc-mcoplib-c600-optimization-guide`.

## 相关卡与参考

- [hw-c500](c500.md)
- [hw-c550](c550.md)
- [hw-maca-execution-model](maca-execution-model.md)
- [hw-matrix-compute](matrix-compute.md)
- [hw-compiler-targets](compiler-targets.md)
- [hw-c500-gemm-hardware-envelope](c500-gemm-hardware-envelope.md)
- [hw-metax-hardware-model-lookup](metax-hardware-model-lookup.md)
- 旧 Wiki 固定来源：`wiki/hardware/memory-hierarchy.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, xcore, hardware, shared-memory, l1-cache, l2-cache, hbm, register-file, private-memory, bank-conflict-avoidance, limitations。

## 源仓补充

需要查源仓 shared bank 步长判据、8/16-bit 读优化与写串行化、swizzle/BSM 通道与 GvmFlBsm 直通路径时，跳到 [c500-constraints-cheatsheet](c500-constraints-cheatsheet.md) 与 [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)。本卡保留公开来源结论；细节以补充卡为准。
