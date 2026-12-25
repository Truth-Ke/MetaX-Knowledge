---
type: Concept
title: MACA 术语表：硬件单元、软件并行、性能指标与操作术语（源仓 glossary 口径）
description: 以源仓 metax_kernelopt_wiki/wiki/ref/glossary.md 为唯一来源的 MACA 术语速查：硬件 19 项（DPC/AP/PEU/VPG/DPE/CPE/SPE/MPE/TPE/RM/Lane/Warp/DRAM/SRAM/VL1/SL1/IL1/Dcache L1/WSM）、软件 7 项（Kernel/Grid/Block/Thread/SIMT/SIMD/Occupancy）、性能 9 项（FLOP/FLOPS/AI/HFU/MFU/Roofline/Bank Conflict/Coalescing/Transaction）与操作 6 项（FMA/GEMM/SGEMM/HGEMM/Reduction/Tiling）；标注源仓用 Warp 指 64 线程（本仓统一 wave）、DPC 13 vs 13-14 AP 冲突、WSM “每个 AP 独占”措辞与多 block 共享边界、源 glossary 无 LDS/STS 词条。
tags:
- task.lookup
- topic.terminology
- topic.hardware
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: src-gloss-hw
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/glossary.md#L7-L30
  role: reference
- key: src-gloss-sw
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/glossary.md#L31-L41
  role: reference
- key: src-gloss-perf
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/glossary.md#L43-L55
  role: reference
- key: src-gloss-op
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/glossary.md#L57-L66
  role: reference
- key: src-gloss-arch
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L198-L205
  role: reference
- key: src-gloss-arch-soft
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L7-L18
  role: reference
- key: src-gloss-arch-term-map
  resource: sources/evidence/agent4kernel-hw/manifest.tsv
  observation: obs-agent4kernel-hw-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L207-L216
  role: reference
aliases:
- MACA 术语表
- MACA glossary
- MACA 词汇表
- DPC AP PEU VPG 术语
- wave warp 术语
- Occupancy 定义
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: glossary-hardware-terms
  kind: doc
  section: 硬件术语
  scope:
    platforms:
    - c500
  evidence:
  - src-gloss-hw
  locator: metax_kernelopt_wiki/wiki/ref/glossary.md#L7-L30
  note: 源 glossary 硬件术语 19 项：DPC（Data Processing Cluster，C500 第一层计算核心，8 个）、AP（Accelerator Processor，第二层，104 个，源条称每个 DPC 13 个 AP，可近似类比 SM）、PEU（Processing Element Unit，4/AP，共 416，执行 Wave 指令）、VPG（Vector Processing Group，4/PEU）、DPE（双精度 FP64，8/VPG）、CPE（Common/Compute Processing Element，单精度 FP32，4/VPG）、SPE（Special Processing Element，非计算，4/VPG）、MPE（Matrix Processing Element，矩阵，8/VPG）、TPE（Transcendental Processing Element，sin/cos 等，1/VPG）、RM（Resource Manager，分配 WorkGroup 的寄存器/共享内存等）、Lane（16/PEU，一次执行一个线程）、Warp（C500 为 64 线程集合，调度最小单元，每 PEU 可容纳 8 个 Wave/Warp；另注对照为 32）、DRAM（片外显存）、SRAM（片上存储：寄存器/共享内存/L1/L2）、VL1（Vector L1，32KB/AP，C500 有 104 个，默认关闭）、SL1（Scalar L1，2 AP 共享，只读常量与代码）、IL1（Instruction L1，SL1 的一部分，独立 ATUL1 单元）、Dcache L1（常量数据 L1，16KB）、WSM（Workgroup Shared Memory，64KB/AP，源条写“每个 AP 独占一份”）。
- id: glossary-software-terms
  kind: doc
  section: 软件术语
  scope:
    platforms:
    - c500
  evidence:
  - src-gloss-sw
  locator: metax_kernelopt_wiki/wiki/ref/glossary.md#L31-L41
  note: 软件术语 7 项：Kernel（`__global__` 函数）、Grid（一次 kernel launch 对应的所有线程块）、Block（Thread Block，块内可共享内存与同步）、Thread（最小执行单元）、SIMT（单指令多线程，Warp 内所有线程执行相同指令）、SIMD（单指令多数据，多个 Lane 复用同一指令单元）、Occupancy（Active Warp 数 / AP 最大 Warp 数）。
- id: glossary-performance-terms
  kind: doc
  section: 性能术语
  scope:
    platforms:
    - c500
  evidence:
  - src-gloss-perf
  locator: metax_kernelopt_wiki/wiki/ref/glossary.md#L43-L55
  note: 性能术语 9 项：FLOP（浮点运算次数）、FLOPS（每秒浮点运算次数）、AI（Arithmetic Intensity = FLOP/Byte）、HFU（Hardware Floating-point Utilization = 实测性能/峰值性能）、MFU（Model FLOP Utilization，模型实际计算利用率）、Roofline（屋檐模型）、Bank Conflict（多线程同时访问同一 shared bank 的不同地址）、Coalescing（将 Warp 内多线程内存访问合并为一次 Transaction）、Transaction（一次 128B 内存传输，对应一个 L2 Cacheline）。
- id: glossary-operation-terms
  kind: doc
  section: 操作术语
  scope:
    platforms:
    - c500
  evidence:
  - src-gloss-op
  locator: metax_kernelopt_wiki/wiki/ref/glossary.md#L57-L66
  note: 操作术语 6 项：FMA（Fused Multiply-Add，一条指令完成 a×b+c）、GEMM（通用矩阵乘法）、SGEMM（单精度 float32 GEMM）、HGEMM（半精度 float16 GEMM）、Reduction（归约，如求和/最大值）、Tiling（分块策略，把大矩阵切为小块分别计算）。
- id: glossary-boundaries-and-gaps
  kind: doc
  section: 适用边界与缺口
  scope:
    platforms:
    - c500
  evidence:
  - src-gloss-hw
  - src-gloss-arch
  - src-gloss-sw
  - src-gloss-perf
  - src-gloss-arch-soft
  locator: metax_kernelopt_wiki/wiki/ref/glossary.md#L11-L30
  note: 源 glossary 未收 LDS/STS 词条；源仓用 Warp 指 C500 的 64 线程（wave）集合，本仓统一称 wave，引用源文“Warp”时须说明宽度以防与 32-lane 模板约定混淆；AP 计数源 glossary 写“每个 DPC 13 个 AP”（8×13=104），而架构页 L198-205 写“每个 DPC 含最多 13-14 AP”并算 4×13×8=416 PEU（104 AP），两处口径不一致需保留；WSM 条写“每个 AP 独占一份”，这是 AP 级容量归属描述，不推翻多个 resident block 共享同一 AP 64 KiB 的边界（见 memory-hierarchy）；Occupancy 定义用源仓 Warp 口径，换算到本仓 wave 需一致；源 glossary 无测量值，仅为术语定义。
- id: glossary-source-term-map
  kind: doc
  section: 适用边界与缺口
  scope:
    platforms:
    - c500
  evidence:
  - src-gloss-arch-term-map
  locator: metax_kernelopt_wiki/wiki/arch/c500-architecture.md#L207-L216
  note: 源仓架构页 c500-architecture.md:207-216 给出 C500↔外部平台术语映射：DPC↔GPC、AP↔SM、PEU↔计算核心（Core/SP）、Wave(64)↔Warp(32)、mtreg↔Vector Register、sreg↔Scalar Register。引用映射时须保留 C500 Wave=64 的宽度，避免与模板/编译器层 32-thread logical warp 混淆；映射仅为概念类比，不表示架构等价。
---
# MACA 术语表：硬件单元、软件并行、性能指标与操作术语

**直接结论**：术语定义以源 glossary 为准，硬件数值是 C500 文档口径；引用时须保留 Warp=64 宽度，并保留 DPC 13 vs 13-14 AP 与 WSM 归属的适用边界。

本卡以本地只读工作区 `metax_agent4kernel_all-master` 的 `metax_kernelopt_wiki/wiki/ref/glossary.md` 为唯一术语来源（来源文件哈希/行号见 `sources/evidence/agent4kernel-hw/manifest.tsv`）。它只做术语对齐与中英检索入口；术语背后的硬件数值与适用边界请以 [c500](../../hardware/guides/c500.md)、[maca-execution-model](../../hardware/guides/maca-execution-model.md)、[memory-hierarchy](../../hardware/guides/memory-hierarchy.md)、[matrix-compute](../../hardware/guides/matrix-compute.md) 等卡为准。

## 硬件术语

源 glossary 硬件术语以 C500 为例（**源仓统一用“Warp”指 64 个线程**，本仓标准称 **wave**）：

| 术语 | 英文/展开 | 源仓口径 |
|---|---|---|
| DPC | Data Processing Cluster | 第一层计算核心；C500 有 **8 个 DPC** |
| AP | Accelerator Processor | 第二层计算核心；C500 有 **104 个 AP**；源条写“每个 DPC 13 个 AP”，可近似类比 SM（非精确等价） |
| PEU | Processing Element Unit | 每 AP **4 个 PEU**，C500 共 **416 个**；负责执行 Wave 上的指令，每 PEU 可容纳 8 个 Wave |
| VPG | Vector Processing Group | PEU 内的一组 ALU 集合，每 PEU **4 个 VPG** |
| DPE | Double-precision Processing Element | VPG 内 FP64 单元，**8 个/VPG** |
| CPE | Common/Compute Processing Element | VPG 内 FP32 单元，**4 个/VPG** |
| SPE | Special Processing Element | VPG 内处理与计算无关操作，**4 个/VPG** |
| MPE | Matrix Processing Element | VPG 内矩阵计算单元，**8 个/VPG** |
| TPE | Transcendental Processing Element | VPG 内超越函数（sin/cos 等），**1 个/VPG** |
| RM | Resource Manager | 资源管理模块，负责 WorkGroup 的寄存器、共享内存等稀缺资源分配 |
| Lane | — | 数据通路；每 PEU **16 个 Lane**，一次执行一个线程 |
| Warp | — | **64 个线程**的集合（C500），调度最小单元；每 PEU 可容纳 8 个 Wave/Warp；对照值为 32 |
| DRAM | Dynamic RAM | 片外显存，大容量高延迟 |
| SRAM | Static RAM | 片上存储，小容量低延迟；含寄存器、共享内存、L1/L2 Cache |
| VL1 | Vector L1 Cache | 向量 L1，**32KB/AP**，C500 共 104 个，**默认关闭** |
| SL1 | Scalar L1 Cache | 标量 L1，**2 个 AP 共享**，只读保存常量数据与执行代码 |
| IL1 | Instruction L1 Cache | 指令 L1，是 SL1 的一部分，拥有独立 ATUL1 单元 |
| Dcache L1 | Data Cache L1 | 常量数据 L1，**16KB** |
| WSM | Workgroup Shared Memory | 共享内存，**64KB/AP**；源条写“每个 AP 独占一份”（见下方边界说明） |

> 源仓没有给 VL1/SL1/IL1/Dcache 的默认开关与共享规则做进一步证明；这些容量/开关口径在源仓其他文档中有交叉，见 [memory-hierarchy](../../hardware/guides/memory-hierarchy.md) 与 [hardware-conflict-register-and-verification-plan](../../hardware/guides/hardware-conflict-register-and-verification-plan.md)。

## 软件术语

| 术语 | 源仓定义 | 备注 |
|---|---|---|
| Kernel | 在 GPU 上执行的函数，用 `__global__` 修饰 | |
| Grid | 一个 Kernel Launch 对应的所有线程块 | |
| Block | Thread Block；块内线程可共享内存和同步 | 本仓对应 surface 为 AP 调度单位，见执行模型卡 |
| Thread | 最小执行单元 | |
| SIMT | Single Instruction Multiple Threads；Warp 内所有线程执行相同指令 | |
| SIMD | Single Instruction Multiple Data；多个 Lane 复用同一指令单元 | |
| Occupancy | **Active Warp 数 / AP 最大 Warp 数** | 源仓用 Warp 即 64-thread wave；本仓写 wave 时保持同一定义口径 |

## 性能术语

| 术语 | 源仓定义 | 使用注意 |
|---|---|---|
| FLOP | Floating Point Operation，浮点运算次数 | 与 FLOPS 区分 |
| FLOPS | Floating Point Operations Per Second | 每秒浮点运算次数 |
| AI | Arithmetic Intensity，计算访存比 = FLOP / Byte | 与 Roofline 配套 |
| HFU | Hardware Floating-point Utilization = 实测性能 / 峰值性能 | 源仓简写，与 MFU 按模型 FLOP 的口径不同 |
| MFU | Model FLOP Utilization，模型实际计算利用率 | 源说与矩阵乘实测利用率正相关，不是同一分母 |
| Roofline | 屋檐模型，可视化程序性能上限的分析工具 | 只给上限，不直接给唯一改法 |
| Bank Conflict | 多线程同时访问同一 Shared Memory Bank 的不同地址 | 同地址是 Broadcast 不是冲突（见 memory-hierarchy） |
| Coalescing | 将 Warp 内多线程的内存访问合并为一次 Transaction | 合并方向与对齐要求见访存卡 |
| Transaction | 一次 **128B** 的内存传输，对应一个 L2 Cacheline | 与 32B/64B 事务或 `ldg_b32` 等词不同层 |

## 操作术语

| 术语 | 源仓定义 |
|---|---|
| FMA | Fused Multiply-Add，融合乘加，一条指令完成 a×b+c |
| GEMM | General Matrix Multiply，通用矩阵乘法 |
| SGEMM | Single-precision GEMM，单精度 fp32 矩阵乘法 |
| HGEMM | Half-precision GEMM，半精度 fp16 矩阵乘法 |
| Reduction | 归约操作，如求和、求最大值 |
| Tiling | 分块策略，将大矩阵切分小块分别计算 |

## 适用边界与缺口

- **Warp vs wave**：源 glossary 用 **Warp** 指 C500 的 64 线程集合（不是 32），且同一条写“每 PEU 可容纳 8 个 Wave/Warp”；源仓其他文档也说公司内部不少文档用 wave、教程统一用 Warp（`c500-architecture.md:15,18`）。本仓统一用 **wave** 表示 64-thread 硬件调度单位，用“逻辑 warp”表示模板/编译器层的 32-thread 约定。检索/引用源文时必须保留宽度。
- **DPC 与 AP 计数冲突**：glossary:12 写“C500 有 104 个 AP，即每个 DPC 13 个 AP”；架构页 `c500-architecture.md:198-205` 写“8 DPC，每个 DPC 含最多 13-14 AP，4 PEU/AP，总共 4×13×8=416 PEU (104 AP)”。13-14 的范围与“最多/104/8=13”存在内部不一致，本卡保留双方，不强行选边；验证办法见 [hardware-conflict-register-and-verification-plan](../../hardware/guides/hardware-conflict-register-and-verification-plan.md)（目标机 `multiProcessorCount` 实查）。
- **WSM“每个 AP 独占一份”**：这是 AP 级容量归属（WSM 64KB/AP 由该 AP 的 block 共享），不表示每个 resident block 可同时独占 64KB；设备属性 `shared_memory_per_block=65536` 是每 block 上限。详见 [memory-hierarchy](../../hardware/guides/memory-hierarchy.md)。
- **缺失词条**：源 glossary **没有 LDS/STS 词条**（也没有指令级术语/寄存器类 MTREG/STREG 条目）；本卡不补造 LDS/STS 定义；需要 LDS/STS 语义时应查目标 SDK/指令文档与 [c500-constraints-cheatsheet](../../hardware/guides/c500-constraints-cheatsheet.md)。MTREG/STREG、BSM/WSM、GVM 等词见 [memory-hierarchy](../../hardware/guides/memory-hierarchy.md) 与 [c500-constraints-cheatsheet](../../hardware/guides/c500-constraints-cheatsheet.md)。
- **HFU/MFU**：源定义只有一句话（HFU 实测/峰值、MFU 模型实际计算利用率），未给公式/分母；跨工具比较利用率时需先确认分母口径，不能直接混用。
- **来源边界**：全部术语来自源 glossary（`glossary.md:1-72`）的静态文档；未在其他平台（C550/C600-U）验证术语/数值适用性，不把 C500 计数当 C550 实测。

- **术语映射（源仓架构页）**：`c500-architecture.md:207-216` 给出 DPC↔GPC、AP↔SM、PEU↔计算核心（Core/SP）、Wave(64)↔Warp(32)、mtreg↔Vector Register、sreg↔Scalar Register；引用时须保留 C500 Wave=64 的宽度。

## 证据与验证边界

- 本卡所有定义来自 `metax_kernelopt_wiki/wiki/ref/glossary.md:7-66`，冲突点另引 `metax_kernelopt_wiki/wiki/arch/c500-architecture.md:198-205`；文件哈希/行数见 `sources/evidence/agent4kernel-hw/manifest.tsv`，来源登记见 `sources/registry/agent4kernel-all.yaml`，未造 commit。
- 未运行任何设备查询或计数；术语条目是 source-reported 文档定义，不是实测硬件属性。未复制原文大表，仅按主题重述术语与定义。
- 范围：只收源 glossary 出现的术语 + 必要冲突注记；不扩展源仓没有的术语（如 LDS/STS、L0/L1 细目、C600-U 术语）。

## 相关卡与参考

- [hw-c500](../../hardware/guides/c500.md) · [c550](../../hardware/guides/c550.md) · [maca-execution-model](../../hardware/guides/maca-execution-model.md) · [memory-hierarchy](../../hardware/guides/memory-hierarchy.md) · [matrix-compute](../../hardware/guides/matrix-compute.md)
- [c500-vector-unit](../../hardware/guides/c500-vector-unit.md) · [c500-constraints-cheatsheet](../../hardware/guides/c500-constraints-cheatsheet.md) · [hardware-conflict-register-and-verification-plan](../../hardware/guides/hardware-conflict-register-and-verification-plan.md)
- [roofline-and-arithmetic-intensity](../../../inference/shared/concepts/roofline-and-arithmetic-intensity.md) · [occupancy-tuning](../../../kernel/shared/optimizations/occupancy-tuning.md)
- 来源定位：`metax_kernelopt_wiki/wiki/ref/glossary.md:1-72`，`metax_kernelopt_wiki/wiki/arch/c500-architecture.md:15,18,198-205`（本地清单 `sources/evidence/agent4kernel-hw/manifest.tsv`）。
