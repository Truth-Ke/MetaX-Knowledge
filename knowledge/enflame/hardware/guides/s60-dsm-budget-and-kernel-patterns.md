---
type: Guide
title: Enflame 燧原 S60 DSM 容量预算与 7 类 Kernel 模式（1572352 B 口径冲突与递推/Prefix 约束）
description: 汇总燧原 S60 的 7 篇历史笔记：DSM 峰值与 1572352 B vs 1.5×1024×1024 B 口径冲突（差 512 B，按较小值筛除）、num_warps=1/num_stages=3 起步与 warp≤4 限制、24 SP 固定网格与递推分片、融合边界、前缀和、递推解码 BV 扫描、归一化掩码、int32 索引宽度与循环控制；全部为 reference_only 历史参考。
tags:
- task.design
- task.optimization
- topic.hardware
- topic.memory
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: s60-dsm-budget
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/enflame-s60/s60-dsm-budget.md
  locator: all/enflame-s60/s60-dsm-budget.md
  role: reference
- key: s60-fixed-grid
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/enflame-s60/s60-fixed-grid.md
  locator: all/enflame-s60/s60-fixed-grid.md
  role: reference
- key: s60-fusion
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/enflame-s60/s60-fusion.md
  locator: all/enflame-s60/s60-fusion.md
  role: reference
- key: s60-prefix
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/enflame-s60/s60-prefix.md
  locator: all/enflame-s60/s60-prefix.md
  role: reference
- key: s60-recurrent-bv
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/enflame-s60/s60-recurrent-bv.md
  locator: all/enflame-s60/s60-recurrent-bv.md
  role: reference
- key: s60-row-normalization
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/enflame-s60/s60-row-normalization.md
  locator: all/enflame-s60/s60-row-normalization.md
  role: reference
- key: s60-tail-index
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/enflame-s60/s60-tail-index.md
  locator: all/enflame-s60/s60-tail-index.md
  role: reference
aliases:
- s60-dsm-budget-and-kernel-patterns
- Enflame S60 DSM
- 燧原 S60 kernel 模式
- S60 fused_recurrent BV
- S60 cumsum 前缀和
- Enflame
- S60
- DSM
- 燧原
platforms:
- enflame-s60
vendor: enflame
hardware_binding: vendor_specific
claims:
- id: s60-dsm-budget-conflict
  kind: doc
  section: DSM 峰值与容量口径冲突
  scope:
    platforms:
    - enflame-s60
    vendor: enflame
  evidence:
  - s60-dsm-budget
  note: 逐阶段核算同时存活输入/输出/累加器/流水副本/常驻状态，互斥取最大、重叠相加；1572352 B 与 1.5×1024×1024 B（1572864）差 512 B，临界块按较小值筛除；num_warps=1、num_stages=3 起步，候选 warp≤4；离线核对 65536×10=655360 B 与 1572608 临界反例。
- id: s60-grid-recurrent
  kind: doc
  section: 流式网格与递推工作分解
  scope:
    platforms:
    - enflame-s60
    vendor: enflame
  evidence:
  - s60-fixed-grid
  note: 独立流式工作固定步长 24 SP，少于 24 只启动所需程序但步长常量 24，零任务返回；递推内核按值维/序列头分片，网格 (ceil(V/BV), N×H) 分波、分片内按时间顺序；离线核对 49 任务与 28 分片。
- id: s60-fusion-cost
  kind: doc
  section: 融合边界与混合 GEMM 真实成本
  scope:
    platforms:
    - enflame-s60
    vendor: enflame
  evidence:
  - s60-fusion
  note: 同布局比较主矩阵乘与后处理，记录两段耗时与中间写回；单次启动实验需核对时间线实际设备任务数，框架表达式不能隐藏额外调用；访存受限估算省流量，计算受限检查分块是否缩小；离线核对 128×256 FP16 读写 131072 B、70+20 vs 95 μs。
- id: s60-prefix-sum
  kind: doc
  section: 前缀和与前缀状态
  scope:
    platforms:
    - enflame-s60
    vendor: enflame
  evidence:
  - s60-prefix
  note: 每行分块顺序扫描并保留前块 carry，块内局部扫描；末块无效输入补零、只写有效项；独立行清状态；显式下三角矩阵将工作量扩大为平方级并增加 DSM/中间量；离线核对两行 [2,3,2] 与 [3,3,7]。
- id: s60-recurrent-bv
  kind: doc
  section: 递推解码 BV 扫描
  scope:
    platforms:
    - enflame-s60
    vendor: enflame
  evidence:
  - s60-recurrent-bv
  note: BK=K=V=128、单序列单 token；历史延迟表 BV 16/32/64/128 × 7/5/1 序列（0.438/0.332/0.124 至 0.107/0.107/0.107）缺原始输入/精度/逐轮计时仅用于选参；BV=128 状态+临时需放 DSM，不足按序列数重选；单序列 BV64 比 128 慢约 34.6%。
- id: s60-norm-mask
  kind: doc
  section: 归一化掩码与数学变换
  scope:
    platforms:
    - enflame-s60
    vendor: enflame
  evidence:
  - s60-row-normalization
  note: softmax 指数前扣有效最大值、补位不入分母；RMSNorm 用真实行宽、平方和 FP32 累加；先定义全掩码行约定；整行不入片上时先统计量再分块写回；离线核对 [0,0] 补齐到 4→[0.5,0.5]，[2,2]→[1,1]。
- id: s60-index-width
  kind: doc
  section: 索引宽度、掩码与循环控制
  scope:
    platforms:
    - enflame-s60
    vendor: enflame
  evidence:
  - s60-tail-index
  note: 输入/输出/辅助张量需在同一 GCU 设备；最大偏移与中间乘积均在 int32 才用 int32，指针前做宽整数检查；无 continue 时跳过条件并入有效掩码；每次读写分别保护；离线核对 65536×32768=2^31 越界与尾块只写首项。
gaps:
- 7 篇笔记为固定快照 47faf935 的 reference_only 历史参考，未在 S60 目标机独立复验；DSM 实际容量与工作区需用目标编译器复核。
- DSM 资料常量存在 1572352 B 与 1.5×1024×1024 B（1572864 B）相差 512 B 的口径冲突，本卡按较小值 1572352 B 筛除临界块，不视为已裁决。
- s60-recurrent-bv 的表为历史延迟（缺原始输入、精度与逐轮计时），只能用于 BV 选参判断；离线核对均为小规模标量/示例。
---
# Enflame 燧原 S60 DSM 容量预算与 7 类 Kernel 模式（1572352 B 口径冲突与递推/Prefix 约束）

本卡汇总燧原 S60 上的 7 类历史硬件与 kernel 模式（**reference_only**）。首要红线是 **DSM 容量口径冲突** 与 **warp 数限制**；所有容量、网格与延迟数字均需在目标编译器/目标机复核。

## DSM 峰值与容量口径冲突

- 逐阶段列出同时存活的输入、输出、累加器、流水副本和跨阶段常驻状态；**互斥阶段取最大值，重叠阶段相加**。
- 资料中的常量 **1572352 B** 与 **1.5×1024×1024 B = 1572864 B** 不一致，**相差 512 B**；临界块先按较小值 **1572352 B** 筛除，实际容量用目标编译器复核。
- 调参可从 **`num_warps=1`、`num_stages=3`** 起步；候选 warp 数 **不超过 4**；检查生成代码和真实占用。
- **离线核对**：三路 FP16、`BLOCK=65536` 的有效载荷为 `65536×2×3=393216 B`；若另有 FP32 临时数组按 4 B/元素加算为 `65536×(2×3+4)=655360 B`。`1572608 B` 会通过较大口径 1572864 而超过较小口径 1572352；`1572864−1572352=512`。

## 流式网格与递推工作分解

- 流式独立工作采用 **24 个 SP** 的固定步长；任务少于 24 时只启动所需程序，但循环步长仍为编译期常量 24；零任务直接返回。
- 带时间递推的内核按值维与序列头分片，网格可按 `(ceil(V/BV), N×H)` 分波，单个分片内按时间顺序更新；**不可把独立模式的 24-SP 限制直接套到递推模式**。
- **离线核对**：49 个独立任务时程序 0 处理 0、24、48，余下 23 个各处理两项；递推 `V=128,BV=64,N=7,H=2` 时有 28 个分片。

## 融合边界与混合 GEMM 真实成本

- 在相同输入布局下比较主矩阵乘与后处理；主段用框架 matmul 加定制尾段时，必须记录两段耗时之和与中间写回。
- 要求单次启动的实验需核对时间线上实际设备任务数，不能用框架表达式隐藏额外调用；访存受限时先估算省掉的流量，计算受限时检查融合是否缩小矩阵分块。
- **离线核对**：FP16 中间矩阵 `128×256` 一写一读共 `131072 B`；若原主段 70 μs、尾段 20 μs，融合后 95 μs，即使少一次启动仍**慢 5 μs**。

## 前缀和与前缀状态

- 对每行依序处理分块，保留前一块末尾的累加值，块内做局部扫描；末块无效输入以零代替，输出只写有效项；独立行必须清状态。
- 显式下三角矩阵会把工作量扩大到平方级，并额外占用 DSM 与中间量。
- **离线核对**：两行 `[2,1,−1]`、`[3,0,4]`，宽度 2；输出分别为 `[2,3,2]` 与 `[3,3,7]`；每行尾块只含一个有效值，第二行必须从 0 开始。

## 递推解码 BV 扫描

- `BK=K=V=128`，每序列单 token。历史延迟（ms，缺原始输入/精度/逐轮计时，仅用于选参判断）：

| BV | 7 序列 | 5 序列 | 1 序列 |
|---|---:|---:|---:|
| 16 | 0.438 | 0.332 | 0.124 |
| 32 | 0.161 | 0.134 | 0.120 |
| 64 | 0.126 | 0.130 | 0.144 |
| 128 | 0.107 | 0.107 | 0.107 |

- 先检查 `BV=128` 的状态存储与临时张量能否同时放入 DSM；空间不足时按序列数重选，不能假设减半总是次优。
- **离线核对**：单序列 BV=64 相比 128 延迟增加约 **34.6%**；若上限为 64，单序列应先试 32，另两列先试 64。

## 归一化掩码与数学变换

- Softmax 在指数前扣有效最大值，补位不得进入分母；RMSNorm 使用真实行宽，平方和以 FP32 累加。
- 先定义全掩码行的约定，再比较倒数乘法与近似指数；对整行不入片上存储的情形，先求统计量再分块写回。
- **离线核对**：两项 `[0,0]` 补齐到 4，softmax 有效输出应为 `[0.5,0.5]`；RMSNorm 输入 `[2,2]`、单位权重、epsilon=0，仅作非零例子，结果为 `[1,1]`。

## 索引宽度、掩码与循环控制

- 迁移时检查输入、输出和辅助张量都在同一 GCU 设备；只有最大元素偏移与中间乘积都在有符号 32 位范围内才使用 int32，计算指针前先用宽整数检查。
- 循环中无法使用 `continue` 时，把跳过条件并入有效掩码；对每次读写分别加保护，不能只在计算后选择输出。
- **离线核对**：二维视图有 65537 行、行跨度 32768，最后一行起点 `65536×32768=2147483648` 超出 int32；分段后重新设基址。长度 5、块宽 4 的尾块只写首项。
