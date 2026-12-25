---
type: Optimization
title: Ascend 910B2 微优化与算子契约复核清单（历史参考）
description: 汇总 23 篇 Ascend 910B2/Ascend 通用微优化与防错笔记（汇编槽位重叠与 ELF 去重、Attention Residual 预取/标量重排/UB 缓存、MX 量化输出契约、Exp 标量调度、Q4_0 窄分块、SwiGLU 行分块、BLAS leading dimension、FixPipe 槽生命周期、稀疏 gather/头分组、ReduceSum 跨核顺序、RMSNorm 反向、Conv3D 分块搜索、host tiling、BatchMatMulV3 NZ 守卫、Smooth L1 退化、队列复用、小通道转置、DSA 槽映射、MoE 容量位宽、TopK/TopP 截断）及离线核对数值例；全部为 reference_only 历史笔记，未在当前目标机独立复验。
tags:
- task.optimization
- task.debugging
- topic.operators
- topic.precision
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: ascend-910b2-assembly-slot-overlap-and-elf-dedup
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-910b2-assembly-slot-overlap-and-elf-dedup.md
  locator: all/ascend-910b2/ascend-910b2-assembly-slot-overlap-and-elf-dedup.md
  role: reference
- key: ascend-910b2-attention-residual-prefetch-queue
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-910b2-attention-residual-prefetch-queue.md
  locator: all/ascend-910b2/ascend-910b2-attention-residual-prefetch-queue.md
  role: reference
- key: ascend-910b2-attention-residual-scalar-reorder
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-910b2-attention-residual-scalar-reorder.md
  locator: all/ascend-910b2/ascend-910b2-attention-residual-scalar-reorder.md
  role: reference
- key: ascend-910b2-attention-residual-ub-cache
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-910b2-attention-residual-ub-cache.md
  locator: all/ascend-910b2/ascend-910b2-attention-residual-ub-cache.md
  role: reference
- key: ascend-910b2-dynamic-mx-quant-output-contract
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-910b2-dynamic-mx-quant-output-contract.md
  locator: all/ascend-910b2/ascend-910b2-dynamic-mx-quant-output-contract.md
  role: reference
- key: ascend-910b2-exp-scalar-scheduling
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-910b2-exp-scalar-scheduling.md
  locator: all/ascend-910b2/ascend-910b2-exp-scalar-scheduling.md
  role: reference
- key: ascend-910b2-q4-dequant-matmul-narrow-tiles
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-910b2-q4-dequant-matmul-narrow-tiles.md
  locator: all/ascend-910b2/ascend-910b2-q4-dequant-matmul-narrow-tiles.md
  role: reference
- key: ascend-910b2-swiglu-row-tiling
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-910b2-swiglu-row-tiling.md
  locator: all/ascend-910b2/ascend-910b2-swiglu-row-tiling.md
  role: reference
- key: ascend-blas-leading
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-blas-leading.md
  locator: all/ascend-910b2/ascend-blas-leading.md
  role: reference
- key: ascend-fixpipe-lifetime
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-fixpipe-lifetime.md
  locator: all/ascend-910b2/ascend-fixpipe-lifetime.md
  role: reference
- key: ascend-gather-specialize
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-gather-specialize.md
  locator: all/ascend-910b2/ascend-gather-specialize.md
  role: reference
- key: ascend-head-batching
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend-910b2/ascend-head-batching.md
  locator: all/ascend-910b2/ascend-head-batching.md
  role: reference
- key: ascend-allreduce-order
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/ascend-allreduce-order.md
  locator: all/ascend/ascend-allreduce-order.md
  role: reference
- key: ascend-bind-norm
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/ascend-bind-norm.md
  locator: all/ascend/ascend-bind-norm.md
  role: reference
- key: ascend-conv-search
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/ascend-conv-search.md
  locator: all/ascend/ascend-conv-search.md
  role: reference
- key: ascend-host-tiling
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/ascend-host-tiling.md
  locator: all/ascend/ascend-host-tiling.md
  role: reference
- key: ascend-nz-guard
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/ascend-nz-guard.md
  locator: all/ascend/ascend-nz-guard.md
  role: reference
- key: ascend-optimizer-scalar
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/ascend-optimizer-scalar.md
  locator: all/ascend/ascend-optimizer-scalar.md
  role: reference
- key: ascend-queue-reuse
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/ascend-queue-reuse.md
  locator: all/ascend/ascend-queue-reuse.md
  role: reference
- key: ascend-small-channel
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/ascend-small-channel.md
  locator: all/ascend/ascend-small-channel.md
  role: reference
- key: attention-slot-mapping
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/attention-slot-mapping.md
  locator: all/ascend/attention-slot-mapping.md
  role: reference
- key: moe-capacity-checks
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/moe-capacity-checks.md
  locator: all/ascend/moe-capacity-checks.md
  role: reference
- key: sample-topk-topp
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/ascend/sample-topk-topp.md
  locator: all/ascend/sample-topk-topp.md
  role: reference
platforms:
- ascend-910b2
vendor: ascend
hardware_binding: vendor_specific
aliases:
- Ascend 910B2
- 910B2
- Ascend
- DaVinci
- 昇腾
- Ascend 微优化
- attention_residual
- UB cache
- swi_glu row tiling
- q4_0_dequant_matmul
- sparse_attention gather
- FixPipe lifetime
- slot_mapping
- moe_dispatch
- top_k_top_p
- asm slot overlap
- ELF dedup
- group_norm host tiling
- batch_mat_mul_v3 NZ
- smooth_l1_loss
claims:
- id: asm-residual-ub-prefetch
  kind: doc
  section: 汇编编辑、UB 缓存与 Attention Residual
  scope:
    platforms:
    - ascend-910b2
    vendor: ascend
  evidence:
  - ascend-910b2-assembly-slot-overlap-and-elf-dedup
  - ascend-910b2-attention-residual-prefetch-queue
  - ascend-910b2-attention-residual-scalar-reorder
  - ascend-910b2-attention-residual-ub-cache
  note: 汇编编辑用左闭右开区间排序比较最大终点，(2628,2)+(2629,1) 拒绝、(2630,1) 相邻放行，按完整 ELF 字节去重；Attention Residual 双槽 FIFO 预取标记需随帧消费/移交更新，v1=[9,9]+x0=[1,2] 首次出队 [9,9]、移交 token1 后第二帧 blend 得 [1,2]；标量重排仅改依赖距离，31 对 1000ns vs 999ns 的中位变化 −0.1% 不足 1% 门槛，980ns（−2%）仍需独立负载复测；Cast 直写 FP32 环形槽，320B/行宽25/最多4行时 4×64B + 升级 128B 恰满 320B。
- id: operator-micro-and-resource-contracts
  kind: doc
  section: 算子微优化、量化与矩阵/搬运契约
  scope:
    platforms:
    - ascend-910b2
    vendor: ascend
  evidence:
  - ascend-910b2-dynamic-mx-quant-output-contract
  - ascend-910b2-exp-scalar-scheduling
  - ascend-910b2-q4-dequant-matmul-narrow-tiles
  - ascend-910b2-swiglu-row-tiling
  - ascend-blas-leading
  - ascend-fixpipe-lifetime
  - ascend-gather-specialize
  - ascend-head-batching
  - ascend-bind-norm
  - ascend-conv-search
  - ascend-host-tiling
  - ascend-nz-guard
  - ascend-optimizer-scalar
  - ascend-queue-reuse
  - ascend-small-channel
  note: DynamicMxQuant 预检核对设备与 float4/float8 逻辑 dtype（uint8 存储被拒）、argmax 掩码先升 FP32；Exp 标量调度 100→99.95μs 的 0.05% 被拒；Q4_0 窄分块恢复 MTE3→V 等待且 tileN>=8、行外哨兵 7 验证越界；SwiGLU [2048,4096] 四行方案 192KiB 恰等于 CANN 9.0.0 910B2 UB 容量，半行 8192B/blockLen=srcStride=256 个 32B 单位，左2右3 输出约 5.28478247；BLAS transposed A 取物理行数 lda，K=0 仍算 beta 项；FixPipe 需确认 L0C 累加完成与目标精度/layout，2049−2048 先和后转 FP16 得 1、先转得 0；稀疏 gather/头分组在 910B2 Triton 3.4 上按二维地址与共享 KV 头分组，双缓冲 K/V 65536B；RMSNorm 反向 dx=r×(u−x×r²×mean(u×x))；Conv3D 反向分块过滤 L0A/L0B/L0C 并累加重叠贡献；group_norm host tiling cos/sin FP32 1024B 不可按 FP16 512B 预留；BatchMatMulV3 NZ 在 K/N=1 拒绝或回退 ND；Smooth L1 beta=0 走 L1 [2,0,3]；三队列深度 4 恰占 196608B（192KiB+1KiB 临时区不成立）；小通道 NCHW→NHWC C=3 输出 [1,3,5,2,4,6]。
- id: index-route-sampling-and-crosscore
  kind: doc
  section: 索引、路由、采样与跨核顺序
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    vendor: ascend
  evidence:
  - ascend-allreduce-order
  - attention-slot-mapping
  - moe-capacity-checks
  - sample-topk-topp
  note: ReduceSum 各核分段写全局局部和，通信核收集前必须确认生产者完成，仅单核本地屏障不够；两核 [1,2]/[3,4] 应得 10，提前读仅 3。DSA slot_mapping 在 A3 Ascend910_9362/CANN 9.2.0/ratio=1 对比二维与平铺 int64 索引并覆盖 N=8191/8192/8193，逻辑 [2,3] 槽表 [[5,4,3],[2,1,0]] 的坐标 (1,1) 平铺索引 4 读槽号 1。MoE dispatch 容量需分测 31/32/33 组与 63/64/65 进程，65 进程 {0,63,64} 按 64 位字为 [9223372036854775809, 1]。top_k_top_p 对 V=151936 测 151935/151936/151937，概率 [0.5,0.3,0.2] 在累计首次达 0.75 时保留 [0,1]，同 top_p 不保证掩码相同。
- id: historical-boundary
  kind: doc
  section: 历史边界与适用条件
  scope:
    platforms:
    - ascend-910b2
    vendor: ascend
  evidence:
  - ascend-910b2-assembly-slot-overlap-and-elf-dedup
  - attention-slot-mapping
  - ascend-nz-guard
  - ascend-queue-reuse
  - ascend-fixpipe-lifetime
  note: 以上数值与判定均来自固定快照中的历史笔记（reference_only），离线核对只重算局部算术，不代表在 910B2 当前 CANN/编译器上的实测；NZ 退化轴与 CATLASS 事项属待核对分支契约；队列深度与标量调度的收益需目标机配对基线复测。
gaps:
- 全部 23 篇来源均为 reference_only 历史笔记/复核清单，出自固定快照 47faf9358036fd01524cb544ad00fd7fec2eb6c1，尚未在当前目标机（Ascend 910B2，CANN 9.x）独立复验。
- 这些条目多为对特定实现分支的待验证边界，只有在接口与分支条件相符时才可构造反例；不据此推定当前版本存在缺陷。
- 标量重排、Exp 标量调度、队列深度等性能/收益结论缺配对基线或消融实验，不能当作通用加速比。
- attention-slot-mapping 记录的是 A3 Ascend910_9362、CANN 9.2.0 的 DSA 槽映射实验，不能直接外推到 910B2；换架构需重新选择分支。
---
# Ascend 910B2 微优化与算子契约复核清单（历史参考）

本卡汇总 23 篇 Ascend 910B2/Ascend 通用微优化与防错笔记，用于复测输入、反例构造和边界排查。全部条目均为固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1` 中保存的 `reference_only` 历史资料，不是本仓实时观测，也没有在当前 Ascend 910B2 目标机独立复验；各条的离线核对只重算局部算术例，不能替代上机实测。

## 汇编编辑、UB 缓存与 Attention Residual

| 主题 | 核心规则与边界 | 离线核对例 |
|---|---|---|
| `asm` 槽位重叠与 ELF 去重 | 编辑用左闭右开 `[start,start+width)`；按起点排序后与历史最大终点比较，相交拒绝；重写后按完整 ELF 字节去重，相同二进制只测一次。 | `(2628,2)+(2629,1)` 拒绝；`(2630,1)` 相邻放行；交换不相交编辑顺序产物相同则第二次计重复。 |
| `attention_residual` 跨 token 预取 | 双槽 FIFO 预取标记随帧消费/移交更新；blend 需当前 token 的 x，下一 token 的 v 已在队首时清标记不清队列；分开记录 token、行类型、所有者；覆盖全缓存、部分命中、末尾无下一帧。 | `v1=[9,9]`、`x0=[1,2]`（FP32）：先入 v1 再入 x0，首次出队 `[9,9]`，移交 token 1 后第二帧 blend 得 `[1,2]`；末帧不得再等预取。 |
| `attention_residual` 标量重排 | BF16 归约前地址/常量指令重排只改变依赖距离；先确认读写依赖、二进制差异、逐位结果，再做 31 对 AB/BA 交错采样；取候选/基线−1 的中位数；置信区间排除零也可能不足 1% 门槛。 | 31 对基线 1000 ns、候选 999 ns → 中位 −0.1%，方向一致也应拒绝；改 980 ns 得 −2%，再用独立负载复测。 |
| `attention_residual` UB 缓存 | Cast 直接写最终 FP32 环形槽，省临时槽与乘 1 搬运；先用 32B 对齐 int16 行最大化覆盖，剩余给 FP32；保留归约顺序；升级数受行数与每行增量同时约束，两种对齐行长相同则全部升级。 | 可用 320B、行宽 25、最多 4 行；两类行占 64/128B → 先 4 行再升级 1 行共 320B；行宽 8 时均 32B，无需除零。 |

## 算子微优化、量化与矩阵/搬运契约

| 算子/主题 | 核心规则与边界 | 离线核对例 |
|---|---|---|
| `dynamic_mx_quant` 输出契约 | FP4 查表张量与索引随 `y.device` 创建；后端不支持 bool argmax 先把掩码升 FP32；核对输出声明 `float4`/`float8` 逻辑类型而非仅 `uint8` 存储；预检失败停止计时。 | 掩码 `[False,True,True]`→`[0.,1.,1.]`，首个最大值索引 1；字节相同但 dtype=uint8 的输出若要求 float4 仍拒绝。 |
| `exp` 标量调度 | FP16 `[1024,1024]` 移动标量指令前，确认下一轮地址准备与当前向量指令实际重叠；固定输入与二进制按执行顺序分层统计；1% 门槛需足够幅度，跨零区间不能确认改善。 | 0 填充首尾改 1/−1 → 中间 1、首尾约 2.71875/0.36792；100 μs→99.95 μs 仅 0.05%，拒绝。 |
| `q4_0_dequant_matmul` 窄分块 | 缩小 tileN 后 FP32→FP16/BF16 短行写回与缓冲寿命分开排查；MTE3 仍读 yOut 时下一轮 Vector Cast 不得覆写；候选修正恢复 MTE3→V 等待并把分块下限设 8，仍需验证逻辑尾列。 | tileN=2/4/8 时每行有效字节 4/8/16；两行写 1/−1，行外哨兵 7；前行变负提示提前复用，哨兵变化提示越界。 |
| `swi_glu` 行分块 | FP32 `[2048,4096]` 沿行分 x0/x1；双行流水深度 2；四行合并两次跨行搬运，半行 8192 B，blockLen 与 srcStride 均为 256 个 32 B 单位；四行预算 192 KiB 恰等于 CANN 9.0.0 910B2 UB 容量，若需临时区/栈须缩块；结果 `x0*x1/(1+exp(-x0))`。 | 左半 2、右半 3，每项约 5.28478247（atol=1e-6, rtol=1e-5）；漏乘 x0 恰为一半；再填 0 与负数比较位模式。 |
| `gemm` / BLAS leading | 先约定行列主序、转置与共轭、流、标量地址与允许别名；列主序矩阵物理行数决定最小 leading dimension；A 转置时从 K 行读取，不能沿用逻辑 M；K=0 时 `C=alpha AB+beta C` 仍须处理 beta 项；委托库主乘时比较完整打包、调用与写回。 | M=2,K=3，A 转置存放 lda=4：第 2 物理列偏移 4,5,6，偏移 3 为填充；K=0,beta=2,C=[1,−3]→[2,−6]。 |
| FixPipe 与累加槽生命周期 | Cube 在 L0C 累加到最后 K 分段，确认转换路径支持目标精度与布局后再交 FixPipe；Vector 继续处理输出须数据可见后读取，复用槽位前确认消费完成；中间降精度与末次降精度拆两候选；检查额外同步是否抵消写回节省。 | 两个 FP32 部分和 2049 与 −2048：先求和再转 FP16 得 1；若中途把 2049 舍入到 2048，最终得 0。 |
| 稀疏 `sparse_attention` gather 与头分组 | 910B2 Triton 3.4 下分别试二维非连续读取、头数编译期展开与预分配；二维地址由行索引与列偏移广播构成，避免逐标量提取；共享索引前确认各头 KV 映射相同；单独计图捕获外包装开销；缓存区分设备、形状、步长与并发流。头分组先把共享 KV 索引头放一组再按组搬运，逐头并行会重复 gather、全合并可能减少任务数或寄存器溢出；观察 MTE2 读量、向量等待、溢出与整轮时间。 | K=[[1,2],[3,4],[5,6]] 读行 [2,0]、查询 [1,−1] 得分均 −1；值 [2,4,8] 等权输出 5。B=1、查询 32、8 头按 4 个一组 → 64 任务；每次读 64 行×128 BF16 K 共 16384 B；V 另计，双缓冲 K/V 共 65536 B（未含索引与累加器）。 |
| `rms_norm_grad` 反向 | 先确定归一轴与可选权重；`r=1/sqrt(mean(x²)+epsilon)`、`u=dy×weight`、`dx=r×(u−x×r²×mean(u×x))`；多行共享权重时权重梯度按行累加；仅请求 dx 时不写空权重梯度地址。 | x=[1,1],dy=[1,−1],weight=[2,2],eps=3 → r=0.5，mean(u×x)=0，dx=[1,−1]；权重梯度若启用为 [0.5,−0.5]。 |
| `conv3d_backprop_input` 分块搜索 | 枚举 baseM/baseN/baseK；以实际中间类型和缓冲数过滤越过 L0A/L0B/L0C 的组合；比较只切 H 与同时切 H/W 时的任务数、重复读入和边缘填充；窄 W 时重估流水代价。 | 单通道一层、输入 3×3、核 2×2 全 1、输出梯度全 1 → 输入梯度 [[1,2,1],[2,4,2],[1,2,1]]；切块边界须累加重叠贡献。 |
| `group_norm` host tiling | 按内核真实分支分配空间；按归约方式、载入方式、混合类型选分派键；平铺与填充复用同槽取两种大小最大值；归一化+RoPE 融合若把 cos/sin 提至 FP32，host 不能按半精度预留。 | 一行 128 项、cos/sin 各 1 行：FP32 共 1024 B，按 FP16 只 512 B；检查末项写入是否覆盖下一槽。 |
| `batch_mat_mul_v3` NZ 守卫 | 受限路径按右输入实际存储格式检查退化轴；FRACTAL_NZ 分支在 K 或 N 为 1 时返回不支持或走 ND 回退；不要仅按芯片世代放行；属待核对分支契约，不可外推到所有矩阵乘。 | 逻辑 `[1,2,1]×[1,1,2]`，值 [2,3]/[4,5]，ND 参考 [[8,10],[12,15]]；标成受限 NZ 后应拒绝或回退同结果。 |
| `smooth_l1_loss` 退化分支 | step 的逻辑标量与单元素向量分开验证；入口要求非标量时不能因 numel 相同放行；参数允许为 0 时在计算倒数前单独选择退化路径。 | 残差 [−2,0,3]，beta=0 走 L1 得 [2,0,3]，不能 0/0；若实现用 sigma 而非 beta 先核对参数化。 |
| 多队列复用 | 两路输入各一条 VECIN、一路输出 VECOUT 的逐行计算，分别追踪分配/入队/出队/释放；加深队列增加片上占用，不能把深度 4 固化为默认收益；等待与通知按流水、方向、槽位配对，尾部归还所有槽。 | FP16 每路每行 8192 项 → 每槽 16384 B；三队列深度 4 恰占 196608 B；192 KiB 预算且另需 1 KiB 临时区则不成立；深度 2 只需 98304 B。 |
| 小通道 `transpose` NCHW→NHWC | 小 C 兼容路径可用 vnchwconv 先交织到 16 元素块再 Gather 有效通道；对照逐像素标量装填、短 DMA 与通用转置；检查尾通道、对齐填充与输出行距；新架构寄存器路径重计重排与搬运。 | C=3,H=1,W=2，三通道 [1,2]/[3,4]/[5,6] → 按像素读 [1,3,5,2,4,6]，不能写填充通道。 |

## 索引、路由、采样与跨核顺序

| 主题 | 核心规则与边界 | 离线核对例 |
|---|---|---|
| `all_reduce` 跨核就绪 | 本地各核分段写全局局部和，通信核收集前确认生产者已完成；只在一个核执行本地流水屏障不能替代跨核同步；同步点需覆盖空块。 | 两核分别求 [1,2]/[3,4] 写 [3,7]；第二槽预填 0、延迟第二核时提前读得 3，正确为 10。 |
| `slot_mapping`（A3 Ascend910_9362） | A3 Ascend910_9362、CANN 9.2.0、ratio=1 时对比二维与平铺 int64 索引，覆盖 N=8191/8192/8193（末组为边界外探测）；把布局转换、图回放与同步计入整轮；换架构重选分支。 | 逻辑 [2,3] 槽表 [[5,4,3],[2,1,0]]，坐标 (1,1) 对应平铺索引 4、读槽号 1；把槽号当平铺索引会读到 4。 |
| `moe_dispatch` 容量边界 | 专家组计数、每组上限与参与进程数分开检查；31/32/33 组测位掩码切换；63/64/65 进程测单字位图上限；无硬件支持时选多字表示或拒绝；不要把单一分支位宽当所有版本上限。 | 65 进程集合 {0,63,64} 按 64 位字切分得 [9223372036854775809, 1]；仅分配一字会丢 rank 64。 |
| `top_k_top_p` 截断 | 对实际词表 V 检查 k=V−1,V,V+1 与 top_p=1 前后；先明确超界报错还是截断到 V；比较排序后的概率、掩码与实际分支，固定输入不能以单次随机采样替代；V=151936 时构造 151935/151936/151937。 | 概率 [0.5,0.3,0.2]，取保留累计概率首次达 0.75 的最短前缀 → k=3 保留索引 0,1；k=1 后重新归一仅保留 0；相同 top_p 不保证掩码相同。 |

## 历史边界与适用条件

- 本卡全部内容为 `reference_only` 历史笔记与局部离线核对例，未经 Ascend 910B2 目标机独立复验；涉及性能收益的条目（标量重排、Exp 调度、队列深度、头分组）缺配对基线或消融，禁止直接换算加速比。
- `attention-slot-mapping` 的来源记录为 A3 Ascend910_9362 / CANN 9.2.0，仅作跨代线索；本卡其余条目面向 Ascend 910B2，复测前须核对实际芯片、CANN/编译器版本与 CANN 9.0.0 平台参数。
- 这些条目大多是“接口与分支条件相符时的待验证边界”，不是已确认缺陷；`batch_mat_mul_v3` 的 NZ 退化轴等契约只能在对应分支存在时构造反例。
