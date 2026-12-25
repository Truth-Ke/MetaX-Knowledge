---
type: Optimization
title: NVIDIA Hopper H100 / H200 Kernel 优化记录（5 篇历史笔记：小 M 末波、decode AllReduce、依赖重叠、FP8 GEMM、FlashMLA split-KV）
description: 汇总 NVIDIA Hopper H100/H200 的 5 篇历史优化笔记：H100 小矩阵分组乘末波估算、小消息 decode AllReduce 阈值与回退、程序化依赖与通信重叠、Hopper FP8 分块乘尺度搬运、H200 FlashMLA 稀疏解码 split-KV 与有效页数/头数；全部为 reference_only 历史参考并附离线手算核对。
tags:
- task.optimization
- task.validation
- topic.operators
- topic.parallelism
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: h100-small-m-tail
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-h100/h100-small-m-tail.md
  locator: all/nvidia-h100/h100-small-m-tail.md
  role: reference
- key: hopper-decode-allreduce
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-h100/hopper-decode-allreduce.md
  locator: all/nvidia-h100/hopper-decode-allreduce.md
  role: reference
- key: hopper-overlap
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-h100/hopper-overlap.md
  locator: all/nvidia-h100/hopper-overlap.md
  role: reference
- key: hopper-scale-gemm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-h100/hopper-scale-gemm.md
  locator: all/nvidia-h100/hopper-scale-gemm.md
  role: reference
- key: h200-flashmla-split
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/nvidia-h200/h200-flashmla-split.md
  locator: all/nvidia-h200/h200-flashmla-split.md
  role: reference
aliases:
- nvidia-hopper-h100-h200-kernels
- NVIDIA Hopper H100 kernels
- H200 FlashMLA split-KV
- Hopper decode AllReduce
- Hopper FP8 GEMM scales
- NVIDIA
- H100
- H200
- Hopper
- SM90
- NCU
platforms:
- nvidia-h100
- nvidia-h200
vendor: nvidia
hardware_binding: vendor_specific
claims:
- id: h100-small-m-tail
  kind: doc
  section: 小矩阵分组乘末波估算（H100）
  scope:
    platforms:
    - nvidia-h100
    - nvidia-h200
    vendor: nvidia
  evidence:
  - h100-small-m-tail
  note: 每组有效 M/N 分别上取整块数求和；平均形状仅初筛；一轮每 SM 一块简化模型估波数；小 M 小行块减无效乘加但增调度/权重重读；离线核对 M=[1,127],N=128,BM=64,BN=128 → 3 块 vs 平均 2 块，2 SM 末波 1/2，tail(0,2)=0/tail(2,2)=1/tail(3,2)=0.5。
- id: hopper-decode-allreduce
  kind: doc
  section: 小消息 AllReduce 阈值与回退（Hopper decode）
  scope:
    platforms:
    - nvidia-h100
    - nvidia-h200
    vendor: nvidia
  evidence:
  - hopper-decode-allreduce
  note: 先确认节点内 decode 通信是否暴露关键路径；记录 dtype/行宽/行数/进程数/payload；融合与独立调用同阈值/拓扑/工作区检查；切换后验实际通信核与所有 rank 输出；离线核对 64KiB 上限、BF16 行宽 4096 的 7/8/9 行 57344/65536/73728B 与 workspace 检查。
- id: hopper-overlap-deps
  kind: doc
  section: 跨内核依赖与通信重叠（Hopper）
  scope:
    platforms:
    - nvidia-h100
    - nvidia-h200
    vendor: nvidia
  evidence:
  - hopper-overlap
  note: 程序化依赖启动允许后继准备但不能跳过数据依赖等待；发布信号只允许启动不等于数据就绪；多卡归约检查每个 rank 输出；对比串行/允许重叠/关闭重叠，冷启动与稳态分开；离线核对 8+3+5=16 vs 完全重叠 13 μs、两卡求和 [4,6]。
- id: hopper-fp8-gemm-scales
  kind: doc
  section: Hopper FP8 GEMM 分块乘与尺度搬运
  scope:
    platforms:
    - nvidia-h100
    - nvidia-h200
    vendor: nvidia
  evidence:
  - hopper-scale-gemm
  note: 核对尺度 M/N/K 轴与物理 stride；WGMMA 分段累加保留当前 K 组部分和，跨组相加前乘两侧尺度；尾 K 屏蔽或补零；尺度转置/对齐/搬运/末轮同步一起计时；离线核对 [4,6]×左[2,0.5]×右[1,2]=14，误用末组尺度=10。
- id: h200-flashmla-split
  kind: doc
  section: H200 FlashMLA 稀疏解码 split-KV 与有效页数
  scope:
    platforms:
    - nvidia-h100
    - nvidia-h200
    vendor: nvidia
  evidence:
  - h200-flashmla-split
  note: 补齐 64 查询头的单步解码先算可并行页数再试分区上限；按 SM 数切分可能空分区与额外合并；保持主矩阵布局并只写回实际头；越界/模板/对齐不匹配回退；不同头数/拓扑/设备分别验证；离线核对 132 SM/topk=2048/页长64→32 整页、至少 100 空分区、8 有效头写回 1/8、splits 2047/2048/2049→32/32/33。
gaps:
- 5 篇笔记为固定快照 47faf935 的 reference_only 历史参考，未在 H100/H200 目标机独立复验，也没有实测吞吐、配对基线或验收结论。
- 离线核对均为小规模手算示例（末波、字节阈值、区间重叠、尺度内积与分区数），不代表真实 kernel 性能。
- Hopper 依赖启动/CLC 等设备能力、FlashMLA 模板与对齐约束需按目标驱动、CUDA 与具体 kernel 版本复核。
---
# NVIDIA Hopper H100 / H200 Kernel 优化记录（5 篇历史笔记：小 M 末波、decode AllReduce、依赖重叠、FP8 GEMM、FlashMLA split-KV）

本卡整理 NVIDIA H100/H200（Hopper）上 5 类 kernel 优化与调度边界。内容来自固定快照的 **reference_only 历史笔记**，每节保留离线手算核对；未在目标机复验，不作性能承诺。

## 小矩阵分组乘末波估算（H100）

- 将每组有效 M 和 N 分别向上取整到块数后求和；**平均形状只能用于初筛，不能替代逐组计算**。
- 按一轮每 SM 一个块的简化模型估计波数；小 M 用更小行块可能减少无效乘加，但会增加调度与权重重读。
- **离线核对**：两组 `M=[1,127]`，`N=128`、`BM=64`、`BN=128`，实际块数 `1+2=3`；按平均 `M=64` 只会算出 2 块。2 个 SM 执行时末波占 **1/2**；块数整除时末波是满的（`tail(0,2)=0, tail(2,2)=1, tail(3,2)=0.5`）。

## 小消息 AllReduce 阈值与回退（Hopper decode）

- 先确认节点内解码阶段的通信是否暴露在关键路径；记录每步二维连续张量的 dtype、行宽、行数、进程数与 payload。
- 融合和独立调用必须执行**相同的阈值、拓扑与工作区检查**，避免某条路径误用旧缓存；切换后确认实际命中的通信核和所有 rank 的输出。
- **离线核对**：上限 64 KiB 且允许等于；BF16 行宽 4096 时 7/8/9 行分别为 `57344 / 65536 / 73728 B`；9 行应回退，前两组仍须检查工作区（`choose(8,65536)=true`，`choose(8,65535)=false`）。

## 跨内核依赖与通信重叠（Hopper）

- 对支持程序化依赖启动的设备，后继内核可提前做不依赖前驱结果的准备，但**使用前驱数据前必须完成依赖等待**；发布信号只允许启动，不能代替数据就绪。
- 多卡归约还要检查每个 rank 的输出；核对单流串行、允许重叠、关闭重叠三组，分开计冷启动与稳态。
- **离线核对**：前驱执行 8 μs、后继准备 3 μs、消费 5 μs；串行 `8+3+5=16 μs`；若准备完全重叠则理想时间 `8+5=13 μs`；两卡分别输入 `[1,2]` 与 `[3,4]`，求和结果两卡均应为 `[4,6]`。

## Hopper FP8 GEMM 分块乘与尺度搬运

- 对照逻辑布局与物理 stride 检查尺度的 M/N/K 轴；WGMMA 分段累加时保留当前 K 组的独立部分和，**在跨组相加前乘两侧的尺度**；尾 K 屏蔽或补零。
- 将尺度转置、对齐、搬运和末轮同步一起计时。
- **离线核对**：两段未缩放内积 `[4,6]`，左尺度 `[2,0.5]`，右尺度 `[1,2]` → `4×2×1 + 6×0.5×2 = 14`；若把末组尺度用于全部部分和则得到 10。

## H200 FlashMLA 稀疏解码 split-KV 与有效页数

- 针对已按 64 查询头补齐的单步解码，先算**可并行的页数**，再试分区上限；按 SM 数直接切分可能导致空分区和额外合并。
- 保持主矩阵乘布局，尝试只写回实际头的输出；有效头数越界、模板或对齐不匹配时回退；不同头数、拓扑和设备分别验证。
- **离线核对**：132 个 SM、查询长度 1、补齐头数 64；若按 SM 数计划 132 个分区，`topk=2048`、页长 64 且无重复时只有 `2048/64=32` 个整页工作量，按连续页分工至少 **100** 个分区为空；若实际只消费 8 个头，写回有效比例是 **1/8**。`splits(2047,64,132)=32`、`2048→32`、`2049→33`。
