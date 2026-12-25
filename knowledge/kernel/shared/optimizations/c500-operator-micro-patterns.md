---
type: Optimization
title: C500 算子微模式与算法契约：注意力、归约、扫描与分块
description: 汇总 C500 非重复算子卡（BMM K=1、FlashAttention D=128、稀疏注意力 Wave64、DivModFast/gather/pooling、LayerNorm/ReLU、SGEMM TT、三 profiler 对齐）与通用算法边界（Split-KV LSE 合并、分段扫描、NSA 三路、向量尾部、FlashAttention/AWQ 论文）；全部为 reference_only 历史快照。
tags:
- task.optimization
- task.validation
- topic.operators
- topic.hardware
- verify.unverified
status: stable
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: c500-bmm-k1
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/c500-bmm-k1.md
  locator: all/metax-c500/c500-bmm-k1.md
  role: reference
- key: c500-dense-h128
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/c500-dense-h128.md
  locator: all/metax-c500/c500-dense-h128.md
  role: reference
- key: c500-index-divmod
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/c500-index-divmod.md
  locator: all/metax-c500/c500-index-divmod.md
  role: reference
- key: c500-layernorm
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/c500-layernorm.md
  locator: all/metax-c500/c500-layernorm.md
  role: reference
- key: c500-relu-vector
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/c500-relu-vector.md
  locator: all/metax-c500/c500-relu-vector.md
  role: reference
- key: c500-sgemm-tt
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/c500-sgemm-tt.md
  locator: all/metax-c500/c500-sgemm-tt.md
  role: reference
- key: c500-sparse-wave
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/c500-sparse-wave.md
  locator: all/metax-c500/c500-sparse-wave.md
  role: reference
- key: c500-trace-correlation
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/c500-trace-correlation.md
  locator: all/metax-c500/c500-trace-correlation.md
  role: reference
- key: ascend-segmented-scan
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/all/ascend-segmented-scan.md
  locator: all/all/ascend-segmented-scan.md
  role: reference
- key: split-kv-merge
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/all/split-kv-merge.md
  locator: all/all/split-kv-merge.md
  role: reference
- key: nsa-branch-contract
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/all/nsa-branch-contract.md
  locator: all/all/nsa-branch-contract.md
  role: reference
- key: vector-load-tail
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/all/vector-load-tail.md
  locator: all/all/vector-load-tail.md
  role: reference
- key: conv-pool-backward-tail
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/all/conv-pool-backward-tail.md
  locator: all/all/conv-pool-backward-tail.md
  role: reference
- key: ref-flashattention-paper
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/all/ref-flashattention-paper.md
  locator: all/all/ref-flashattention-paper.md
  role: reference
- key: ref-awq-paper
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/all/ref-awq-paper.md
  locator: all/all/ref-awq-paper.md
  role: reference
aliases:
- c500-operator-micro-patterns
- C500 算子微模式
- BMM K=1 广播改写
- C500 稀疏注意力 16 score
- DivModFast gather pooling
- C500 三 profiler 对齐
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: bmm-k1-broadcast-boundary
  kind: doc
  section: BMM K=1 与索引/池化契约
  scope:
    platforms: any
  evidence:
  - c500-bmm-k1
  locator: all/metax-c500/c500-bmm-k1.md#L1-L16
  note: 收缩轴恰为 1 时，A[B,M,1] 与 B[B,1,N] 的逐批外积可用广播乘法；C500 原特化只接受 [24576,16,1] 和 [24576,1,16]、两侧 float64、CUDA 兼容设备、节点末段 BmmBackward0。必须检查设备与批次一致，形状不匹配回退原算子，训练还需对照反向梯度；K 改为 2 时缺少求和必须拒绝。离线例 [2,3] 与 [4,5] 外积为 [[8,10],[12,15]]。
- id: index-divmod-gather-pooling
  kind: doc
  section: BMM K=1 与索引/池化契约
  scope:
    platforms: any
  evidence:
  - c500-index-divmod
  - vector-load-tail
  - conv-pool-backward-tail
  locator: all/metax-c500/c500-index-divmod.md#L1-L23
  note: DivModFast：对重复使用的正除数 d 预计算 l=ceil(log2(d)) 与乘数，以高 32 位乘积求商 q=((m*x>>32)+x)>>l，再用 x-q*d 还原余数；使用非负有符号 32 位索引并额外验证乘加上界，除数为零须在入口拦截；离线例 split(20,7)=(2,6)，并覆盖 d=1/2/7/31/64/129 与边界 x=0,d-1,d,d+1,2^31-1。gather 无效槽位先屏蔽；池化尾窗平均分母按接口决定是否含 padding。池化反向：正向按输出元素发射不保证反向所有输入都被写到；按输出散射时同一输入可属多个窗口，需正确累加并清零目标；按输入收集用输入元素数定网格；大索引先扩宽再相乘；离线例三个有效元素、窗口 2、步长 1、输出梯度 [2,6] 得 [1,4,3]（覆盖写会得 3）。向量访问要求每个参与的实际地址都对齐，不能只检查分配起点；输入与输出对齐余数不同时统一标量前缀可能无法同时对齐；按完整向量长度推进并单独处理尾部，先测读写有效字节与实际事务，避免用指令数推断带宽；离线例 start=4、n=10 的 FP32 16B 向量先 3 个标量、1 个四元组、再 3 个标量。
- id: dense-flash-attention-memory
  kind: doc
  section: 稠密与稀疏注意力资源契约
  scope:
    platforms:
    - c500
  evidence:
  - c500-dense-h128
  - ref-flashattention-paper
  locator: all/metax-c500/c500-dense-h128.md#L1-L16
  note: C500 稠密长序列 FlashAttention（非因果，B=1、H=32、D=128，序列 512/1024/10240/102400）：保留 Q 在寄存器，比较 K 向量预取、V 直接搬运与不同共享内存重排；用分块在线归一化避免显式得分矩阵；不同编译环境先核对生成指令与寄存器溢出，不能把库构建差异归为调度收益。最长输入只算一份 FP16 得分矩阵需 32×102400^2×2 B≈625 GiB；Q/K 全零则每行等权，V=[1,3] 输出 2。FlashAttention 论文（arXiv:2205.14135v2 快照）递推：旧状态 m,l,u 与新块分数 s，取 m'=max(m, max s)，用 exp(m-m') 同时重标旧 l 与 u，再累加 exp(s-m') 及其 V 加权和，行末输出 u/l；单独处理全掩码行，验证块尾、因果边界与极端分数，**避免对两个负无穷做减法（-inf - (-inf)）**。
- id: split-kv-lse-merge
  kind: doc
  section: 稠密与稀疏注意力资源契约
  scope:
    platforms: any
  evidence:
  - split-kv-merge
  locator: all/all/split-kv-merge.md#L1-L20
  note: 拆分 KV 后每个分区给出局部最大值 m、去最大后的指数和 z、去最大后的加权分子 a；先跳过空分区，取全局最大值 M，分别按 exp(m-M) 修正 z 与 a，最后 a/z；不能平均局部归一化结果。必须验证变长序列、全空分区与页末不足一块。离线例第一分区得分 [0] 值 [2]，第二分区得分 [ln2, ln2] 值 [4,8]，合并应为 26/5=5.2，直接平均局部输出为 4。
- id: sparse-attention-wave64
  kind: doc
  section: 稠密与稀疏注意力资源契约
  scope:
    platforms:
    - c500
  evidence:
  - c500-sparse-wave
  locator: all/metax-c500/c500-sparse-wave.md#L1-L23
  note: C500 稀疏注意力每波负责一个查询头，D=64 时每 lane 处理一项，Q 留在寄存器；先并行安排一批独立点积的跨 lane 归约，再按原索引顺序更新最大值、指数和及输出；试 16 个分数一批并检查寄存器压力；无效索引在读取前先过滤；不要把 LayerNorm 的均值和方差归约替换成在线指数归约。离线例得分 [0,100,0]、值 [2,9,4]、中间项无效：过滤后输出 3；若只把中间值置零但仍计权，结果接近 0。
- id: nsa-branch-contract
  kind: doc
  section: 稠密与稀疏注意力资源契约
  scope:
    platforms: any
  evidence:
  - nsa-branch-contract
  locator: all/all/nsa-branch-contract.md#L1-L11
  note: 原生稀疏注意力 NSA 三路语义：压缩序列提供全局上下文，选择分支在候选块内读取细节，滑动窗口保留局部依赖；三路有独立归一化与门控权重；只把稠密模型的 KV 裁成 top-k 不能重建已训练的压缩与门控。跨芯片迁移先固定三路输出与融合顺序，再调整物理页面与分块。离线单维三路输出 [2,8,4]、门控 [0.25,0.5,0.25] 加权和 5.5；仅保留第二路为 8（系数仅手算样例）。
- id: segmented-scan-boundary
  kind: doc
  section: 分段扫描、LayerNorm、ReLU 与 SGEMM
  scope:
    platforms: any
  evidence:
  - ascend-segmented-scan
  locator: all/all/ascend-segmented-scan.md#L1-L11
  note: 分段 cumsum 两遍扫描：第一遍每块求局部前缀与块总量，第二遍对块总量做排他扫描，再把块起点增量加回局部前缀；变长序列边界重置状态，跨块有新段时只修正该块开头延续的旧段。离线例输入 [1,2,3,4,5]、块长 3，局部前缀 [1,3,6] 与 [4,9]，全局前缀 [1,3,6,10,15]；若最后一项另起段，结果应为 [1,3,6,10,5]。
- id: layernorm-relu-wave-grid
  kind: doc
  section: 分段扫描、LayerNorm、ReLU 与 SGEMM
  scope:
    platforms:
    - c500
  evidence:
  - c500-layernorm
  - c500-relu-vector
  locator: all/metax-c500/c500-layernorm.md#L1-L19
  note: C500 LayerNorm 可让每线程读取多个连续列，先做波内归约，再把波结果交给共享区，跨波必须同步；对大均值小方差输入比较原始二阶矩相减与按各组计数、均值、平方偏差合并；残差融合后先规定输出是否还需要未归一化中间值。离线例两组 [1,3] 与 [5] 均值 2/5，合并均值 3、平方偏差和 M2=8；无视计数平均均值会得 3.5。C500 ReLU：FP32 [1024,16384,1,1]，起始地址对齐 16 B 时每线程 4 项、块长 512；对照 1664 块跨网格循环与全覆盖网格，全覆盖只适用于确实覆盖全部元素的启动参数；非整向量尾部单独掩码；负数、零、NaN 行为按接口分别验收。离线例共 16,777,216 元素需 8192 个完整块，1664 块仅一次循环漏掉 13,369,344 项。
- id: sgemm-tt-splitk
  kind: doc
  section: 分段扫描、LayerNorm、ReLU 与 SGEMM
  scope:
    platforms:
    - c500
  evidence:
  - c500-sgemm-tt
  locator: all/metax-c500/c500-sgemm-tt.md#L1-L16
  note: C500 SGEMM TT 物理输入为 [K,M] 与 [N,K]；先用逐项累加建立基线，再改变线程映射、向量化、循环次序与双缓冲；比较 64×128×16 与 128×128×16 分块并核对 M/N/K 三个尾部；Split-K 每段只写自己的部分和，最后统一加 bias；矩阵向量乘可将线程沿连续 K 排列再做波内归约。离线例 A 物理两行 [1,2,3]/[4,5,6]、B 物理一行 [2,3] 时 TT 输出一列 [14,19,24]。
- id: three-profiler-alignment
  kind: doc
  section: Profiler 对齐与 AWQ 分派
  scope:
    platforms:
    - c500
  evidence:
  - c500-trace-correlation
  locator: all/metax-c500/c500-trace-correlation.md#L1-L10
  note: C500 三种采样交叉核对：mcTracer 看网格、寄存器、静态/动态共享空间、私有内存与占用率；CycleTrace 看指令事件与 MTE、STE、MMA、BSM、GLOBAL 分布；mcProfiler 看占空比、IPC、缓存命中与 WSM 冲突。按设备、范围、启动参数和发生序号对齐；插桩开销大的轮次只用于定位。离线例同名核 2 次启动（网格 64 与 1024）按名字直接拼接会得 4 对，按顺序与网格核对只应有 2 对；时间线重叠时不能相加估墙钟。
- id: awq-prequant-invariance
  kind: doc
  section: Profiler 对齐与 AWQ 分派
  scope:
    platforms: any
  evidence:
  - ref-awq-paper
  locator: all/all/ref-awq-paper.md#L1-L12
  note: AWQ（arXiv:2306.00978v6 快照）利用校准激活辨识对输出影响较大的权重通道，在量化前调节通道尺度以减少关键权重误差；低比特权重与高精度激活可共存。检查线性层 Y=XW 时先确认 (X S^-1)(S W) 在量化前与原式一致（S 为非零对角缩放），记录校准集、分组、位宽、尺度与打包轴；依次比较缩放前后、量化后、设备反量化后的输出，再检查运行时是否落入目标低比特内核；权重占用减少不保证端到端时延下降。
---
# C500 算子微模式与算法契约：注意力、归约、扫描与分块

本卡汇总磁盘上剩余的 C500 算子历史记录与硬件无关算法契约。所有内容来自固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1`，都是 **reference_only 历史快照/实验笔记**，不是本仓实时观测；每个数字仅在其原记录范围内可引用。硬件无关算法契约与 C500 特定经验分开标注。

## BMM K=1 与索引/池化契约

- **BMM K=1 广播改写（通用边界 + C500 特化）**：收缩轴恰为 1 时，`A[B,M,1]` 与 `B[B,1,N]` 的逐批外积可用广播乘法。C500 原特化只接受 `[24576,16,1]` 与 `[24576,1,16]`、两侧 `float64`、CUDA 兼容设备、节点末段 `BmmBackward0`；必须检查设备与批次一致，形状不匹配回退原算子，训练还需对照反向梯度；`K=2` 时广播乘法缺少求和，必须拒绝。离线例 `[2,3]` 与 `[4,5]` 外积为 `[[8,10],[12,15]]`。
- **DivModFast**：对重复使用的正除数 `d` 预计算 `l=ceil(log2(d))` 与乘数，以高 32 位乘积求商 `q=((m*x>>32)+x)>>l`，再用 `x-q*d` 还原余数；使用非负有符号 32 位索引并额外验证乘加上界，除数为零须在入口拦截。离线例 `split(20,7)=(2,6)`，并覆盖 `d=1/2/7/31/64/129` 与边界 `x=0,d-1,d,d+1,2^31-1`。
- **Gather 与池化边界**：gather 无效槽位先屏蔽；池化尾窗平均分母按接口决定是否含 padding。池化反向：正向按输出元素发射不保证反向所有输入都被写到；按输出散射时同一输入可属多个窗口，需正确累加并清零目标；按输入收集用输入元素数定网格；大索引先扩宽再相乘。离线例三个有效元素、窗口 2、步长 1、输出梯度 `[2,6]` 得 `[1,4,3]`（覆盖写会得 3）。
- **向量对齐与标量尾部**：向量访问要求每个参与的实际地址都满足对齐，不能只检查分配起点；输入与输出对齐余数不同时统一标量前缀可能无法同时对齐；按完整向量长度推进并单独处理尾部；先测读写有效字节与实际事务，避免用指令数推断带宽。离线例 `start=4, n=10` 的 FP32 16B 向量先读 3 个标量、1 个四元组、再 3 个标量。

## 稠密与稀疏注意力资源契约

- **稠密 FlashAttention 资源核算（C500）**：非因果 `B=1、H=32、D=128`，序列长度 512/1024/10240/102400；保留 Q 在寄存器，比较 K 向量预取、V 直接搬运与不同共享内存重排；用分块在线归一化避免显式得分矩阵；不同编译环境先核对生成指令与寄存器溢出，不能把库构建差异归为调度收益。最长输入只算一份 FP16 得分矩阵就需 `32×102400²×2 B≈625 GiB`；Q/K 全零时每行等权，V 为 1、3 时输出 2。
- **FlashAttention 递推与全掩码守卫**：论文（arXiv:2205.14135v2 快照）设旧状态为 `m,l,u`、新块分数 `s`，取 `m'=max(m, max s)`，用 `exp(m-m')` 同时重标旧 `l/u`，再累加 `exp(s-m')` 及其对 V 的加权和，行末输出 `u/l`；单独处理全掩码行，验证块尾、因果边界与极端分数，**避免对两个负无穷做减法（`-inf - (-inf)`）**。
- **Split-KV LSE 合并（通用）**：每分区给局部 `m,z,a`；先跳过空分区，取全局最大值 `M`，按 `exp(m-M)` 修正 `z` 与 `a` 后合并，不能平均局部归一化结果；验证变长序列、全空分区与页末不足一块。离线例第一分区得分 `[0]` 值 `[2]`，第二分区得分 `[ln2, ln2]` 值 `[4,8]`，合并应为 `26/5=5.2`，直接平均为 4。
- **C500 稀疏注意力 Wave64**：每波负责一个查询头，`D=64` 时每 lane 处理一项，Q 留在寄存器；先并行安排一批独立点积的跨 lane 归约，再按原索引顺序更新最大值、指数和及输出；试 **16 个分数一批**并检查寄存器压力；无效索引在读取前过滤；不要把 LayerNorm 的均值和方差归约替换成在线指数归约。离线例得分 `[0,100,0]`、值 `[2,9,4]`、中间项无效：过滤后输出 3；若只把中间值置零但仍计权，结果接近 0。
- **NSA 三路契约（通用）**：压缩序列提供全局上下文，选择分支在候选块内读取细节，滑动窗口保留局部依赖；三路有独立归一化与门控权重；只把稠密模型的 KV 裁成 top-k 不能重建已训练的压缩与门控。跨芯片迁移先固定三路输出与融合顺序，再调整物理页面与分块。离线单维三路输出 `[2,8,4]`、门控 `[0.25,0.5,0.25]` 加权和 5.5；仅保留第二路为 8（系数仅手算样例）。

## 分段扫描、LayerNorm、ReLU 与 SGEMM

- **分段 cumsum 跨块修正（通用）**：第一遍每块求局部前缀与块总量，第二遍对块总量做排他扫描，再把块起点增量加回局部前缀；变长序列边界重置状态，跨块有新段时只修正该块开头延续的旧段。离线例 `[1,2,3,4,5]`、块长 3：局部前缀 `[1,3,6]` 与 `[4,9]`，全局前缀 `[1,3,6,10,15]`；若最后一项另起段，结果应为 `[1,3,6,10,5]`。
- **C500 LayerNorm**：每线程读取多个连续列，先波内归约再把波结果交给共享区，跨波必须同步；对大均值小方差输入，比较原始二阶矩相减与按各组计数、均值、平方偏差合并；残差融合后先规定输出是否还需要未归一化中间值。离线例两组 `[1,3]` 与 `[5]` 均值为 2/5，合并均值 3、平方偏差和 `M2=8`；无视计数平均均值会得 3.5。
- **C500 ReLU 网格**：FP32 `[1024,16384,1,1]`，起始地址对齐 16 B 时每线程处理 4 项、块长 512；对照 1664 块跨网格循环与全覆盖网格，全覆盖只适用于确实覆盖全部元素的启动参数；非整向量尾部单独掩码；负数、零、NaN 行为按接口分别验收。离线例共 16,777,216 元素需 8192 个完整块；1664 块仅一次循环漏掉 13,369,344 项。
- **SGEMM TT 分块与 Split-K（C500）**：TT 路径物理输入为 `[K,M]` 与 `[N,K]`；先用逐项累加建立基线，再改变线程映射、向量化、循环次序与双缓冲；比较 `64×128×16` 与 `128×128×16` 分块并核对 M/N/K 三个尾部；Split-K 每段只写自己的部分和，最后统一加 bias；矩阵向量乘可将线程沿连续 K 排列再做波内归约。离线例 A 物理两行 `[1,2,3]/[4,5,6]`、B 物理一行 `[2,3]` 时 TT 输出一列 `[14,19,24]`。

## Profiler 对齐与 AWQ 分派

- **三 profiler 交叉对齐（C500）**：`mcTracer` 看网格、寄存器、静态/动态共享空间、私有内存与占用率；`CycleTrace` 看指令事件与 MTE、STE、MMA、BSM、GLOBAL 分布；`mcProfiler` 看占空比、IPC、缓存命中与 WSM 冲突。按设备、范围、启动参数和发生序号对齐；插桩开销大的轮次只用于定位。离线例同名核 2 次启动（网格 64 与 1024）按名字直接拼接会得 4 对，按顺序与网格核对只应有 2 对；时间线重叠时不能相加估墙钟。
- **AWQ 预量化不变性与分派检查（通用）**：AWQ（arXiv:2306.00978v6 快照）利用校准激活辨识对输出影响较大的权重通道，在量化前调节通道尺度以减少关键权重误差；低比特权重与高精度激活可共存。检查线性层 `Y=XW` 时先确认 `(X S⁻¹)(S W)` 在量化前与原式一致（`S` 非零对角缩放），记录校准集、分组、位宽、尺度与打包轴；依次比较缩放前后、量化后、设备反量化后的输出，再检查运行时是否落入目标低比特内核；权重占用减少不保证端到端时延下降。

## 相关卡

- [c500-whole-model-kernel-fusion](c500-whole-model-kernel-fusion.md)
- [split-k](split-k.md) · [divmodfast](divmodfast.md) · [wave-reduction](wave-reduction.md) · [vectorized-loads](vectorized-loads.md)
- [matrix-compute](../../../metax/hardware/guides/matrix-compute.md) · 稀疏注意力历史来源：`all/metax-c500/c500-sparse-wave.md`
