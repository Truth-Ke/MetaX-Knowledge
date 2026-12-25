# 共享内核概念

<!-- BEGIN MANAGED NAVIGATION -->
梳理从芯片微架构到算子实现的核心概念与内存/发射约束模型。

> 状态（含子目录）：稳定版（stable）0 张 · 草稿（draft）1 张 · 已废弃（deprecated）0 张。

## 主题导航

### Wave-64 内存与执行模型

#### 草稿（draft）
- [Wave-64 执行模型与片上存储概念：AP/PEU/16-lane 子组、GVM-BSM-WSM-LDS_TRANS、Slot-2 共享与 swizzle](maca-wave64-memory-and-execution-concepts.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [Wave-64 执行模型与片上存储概念：AP/PEU/16-lane 子组、GVM-BSM-WSM-LDS_TRANS、Slot-2 共享与 swizzle](maca-wave64-memory-and-execution-concepts.md) — 基于 mcoplib 优化指南、flashattn、mcTlass 与 McFlashInfer 固定快照的 MACA 微架构概念卡：64 线程 wave、每 AP 4 PEU 与 8 wave/PEU、16-lane shuffle 子组、GVM/BSM/WSM 与 LDS_TRANS 数据路径、Slot-2 与 MMA/VALU 重叠边界、静态寄存器分配与占用率方程、C500 64 KiB 与 C600 128 KiB shared 分档、bank conflict swizzle/padding 机制。 (`kernel/shared/concepts/maca-wave64-memory-and-execution-concepts`, draft)
<!-- END GENERATED INDEX -->
