# 优化方法

<!-- BEGIN MANAGED NAVIGATION -->
本页把优化意图映射到方法主题：可先看总览、决策模型与 GEMM shape 特征，再按瓶颈进入流水线、存储层次、访存、融合、调度、归约或坐标解码、数据搬运与行归一化/Softmax 模式。

> 状态（含子目录）：稳定版（stable）36 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 总览、决策模型、分块与 GEMM shape 特征

#### 稳定版（stable）
- [mcTlass 优化意图到模板旋钮的映射（public 2.20.2 核实版）](mctlass-optimization-map.md)
- [实测驱动的 dispatch 与 split-K 代价模型](dispatch-cost-model.md)
- [GEMM 与 Attention 的 wave 填充 tile 选择](wave-filling-tiles.md)
- [C500 BF16 MMA GEMM 按 shape 特征的优化 decision playbook 与调参顺序](maca-gemm-shape-patterns.md)

### 异步拷贝、多缓冲与流水线调度

#### 稳定版（stable）
- [MACA 上的异步 global-to-shared 拷贝](async-copy-maca.md)
- [MACA 异步拷贝 predicator 与模板占位证据：10 参语义、cp_async_fenc 空宏与同步 stub 告警](maca-async-copy-predicator-and-template-stubs.md)
- [多阶段双缓冲（Multistage double buffering）](double-buffering.md)
- [软件流水与多阶段主循环](software-pipeline.md)
- [Ping-pong 与 warp 特化调度：概念、MACA 原语与边界](ping-pong-scheduling.md)

### 共享内存、Swizzle、寄存器与占用率

#### 稳定版（stable）
- [共享内存分块与 BSM 占用](shared-memory-tiling.md)
- [共享内存 swizzling 与 LDS 转置：bank 冲突、XOR 布局与厂商副本差异](swizzling.md)
- [寄存器预算与避免溢出](register-budgeting.md)
- [C500 占用率调优](occupancy-tuning.md)

### 向量化访存、线程粗化与边界对齐

#### 稳定版（stable）
- [向量化加载与 128 B 事务：对齐、宽度与尾部](vectorized-loads.md)
- [线程粗化（Thread coarsening）](thread-coarsening.md)
- [PPL/Torch 线程粗化：thread_capacity 字节阶梯、channel 维粗化与 VPT 跨行/归约语义](ppl-thread-coarsening-patterns.md)
- [基数 top-k 的对齐中段向量化与标量前后缀](topk-aligned-vectorization.md)
- [透传调用者 stride 并显式处理空状态](stride-and-empty-state-contract.md)

### 融合与细粒度量化

#### 稳定版（stable）
- [内核融合（Kernel fusion）](kernel-fusion.md)
- [逐元素融合（Elementwise fusion）](elementwise-fusion.md)
- [Epilogue 融合与 scaled 输出](epilogue-fusion.md)
- [细粒度量化与 scale 布局](fine-grained-quantization.md)
- [PPL int8 打包逐元素量化模式：8×/16×int8 向量化、zero_point 特化与 MACA builtin](ppl-int8-packed-elementwise-patterns.md)

### 持久化调度、负载均衡、Split-K 与尾波

#### 稳定版（stable）
- [Persistent kernel 与 tile 调度](persistent-kernels.md)
- [Persistent grouped GEMM：概念、元数据接口与接线现状](grouped-gemm-persistent.md)
- [不规则工作的负载均衡](load-balancing.md)
- [尾部效应缓解（Tail-effect reduction）](tail-effect.md)
- [Split-K 与 split-KV：为不足的平面并行度切开归约维](split-k.md)

### 归约、MoE 对齐与几何一致性

#### 稳定版（stable）
- [64-lane wave 的 16-lane 子组归约与共享内存合并](wave-reduction.md)
- [MoE align 的 block 尺寸、barrier 与 sentinel 契约](moe-align-barrier-sentinel.md)
- [host 启动几何与 device 分支谓词共享同一几何函数](host-device-geometry-parity.md)

### 坐标解码、数据搬运与行归一化/Softmax 模式

#### 稳定版（stable）
- [DivModFast 整型常量除法：Host 预计算乘数、设备端 umulhi/移位与多维坐标分解](divmodfast.md)
- [池化/边界访问的无条件 Load：用恒等值填充消除条件 load 与分支](branchless-stencil-loads.md)
- [索引/布局算子通用优化模式：多维坐标解码、thread_capacity 阶梯、SMEM 布局变换与边界/对齐回退](data-movement-operator-patterns.md)
- [行归一化与 Softmax：VPT 线程粗化、Block 双规约与多版本/多维度 Host 分发](vpt-row-norm-softmax-dispatch.md)
- [行归一化/Softmax 特化：跨行 VPT、单遍双规约、单 CTA 快路与不均匀 lane 分配](row-wise-norm-softmax-specialization.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [MACA 上的异步 global-to-shared 拷贝](async-copy-maca.md) — 多阶段主循环需要不占寄存器、不阻塞到数据真正使用时的 global→shared 传输；MACA 上并非 NVIDIA cp.async，存在公开/consumer 的 _vmov_cp_async 与 SDK builtin 两条路径及 arrive/barrier 链。 (`kernel/shared/optimizations/async-copy-maca`, stable)
- [池化/边界访问的无条件 Load：用恒等值填充消除条件 load 与分支](branchless-stencil-loads.md) — Max Pooling 边缘判断改为恒等值替换：用中心点值填充越界采样位置，循环内全部无条件 load + max，配合模板几何特化与 restricted/no_edge 快路；记录适用边界（仅 max/min 类，avg 需排除越界点）、源文档自述未系统对比和无实测性能数字。 (`kernel/shared/optimizations/branchless-stencil-loads`, stable)
- [索引/布局算子通用优化模式：多维坐标解码、thread_capacity 阶梯、SMEM 布局变换与边界/对齐回退](data-movement-operator-patterns.md) — 把 15 个 PPL 算子页中可跨厂商复用的数据搬运/索引映射模式汇编为通用卡：链式 DivModFast 多维坐标解算（idx→outer/inner→batch/h/w）、thread_capacity={1,8,16}/sizeof(T) 的每线程 16B 对齐与 top_idx 4X 对齐门控（不满足会负优化）、3D grid 将 batch 放 blockIdx.z、stride=2 索引特化、两 kernel offset 预计算（GatherND piece_offsets→gather）、SMEM tile/padding/越界填 0、小 channel/未对齐逐字节回退与 channel 粗化、format+type 单遍转换、打包逐元素 unpack→convert→repack 与 zero-point==0 快速路径、主路径/最后 block 尾块处理、模板几何特化。 (`kernel/shared/optimizations/data-movement-operator-patterns`, stable)
- [实测驱动的 dispatch 与 split-K 代价模型](dispatch-cost-model.md) — decode 与 split-K 是 dispatch 问题，合适程序取决于形状而非“小 M 就 split”；用包含 wave 数与归约流量的实测代价模型选择候选并报告选择器 regret，且需在目标芯片重测。 (`kernel/shared/optimizations/dispatch-cost-model`, stable)
- [DivModFast 整型常量除法：Host 预计算乘数、设备端 umulhi/移位与多维坐标分解](divmodfast.md) — 通用算法卡：d_/l_=ceil(log2 d)/m_=((2^32)((1<<l_)-d_))/d_+1、__umulhi、Host 端预计算并作为 kernel 参数、~20 instr→~5 instr 与 3 指令口径冲突、链式 divmod 多维坐标分解、近似倒数反例及边界/32-bit 溢出注意事项；MACA 专属 rcpf 与 PPL 用法见互链指南。 (`kernel/shared/optimizations/divmodfast`, stable)
- [多阶段双缓冲（Multistage double buffering）](double-buffering.md) — 单缓冲主循环 load→wait→compute→wait 无延迟隐藏；双缓冲/多阶段以共享内存 ring 让 load(k+1) 与 MMA(k) 重叠，代价是共享内存、在途传输与更脆弱的 wait/barrier 契约。 (`kernel/shared/optimizations/double-buffering`, stable)
- [逐元素融合（Elementwise fusion）](elementwise-fusion.md) — 把 add、multiply、activation、quantization 等逐元素操作融合为一次遍历，消除中间结果全局写回；需权衡寄存器压力、精确语义与量化契约。 (`kernel/shared/optimizations/elementwise-fusion`, stable)
- [Epilogue 融合与 scaled 输出](epilogue-fusion.md) — 把 bias、activation、scale、quantization 融进 GEMM epilogue，避免最大张量的额外写回再读；约束是 dtype 与 scale 布局契约，记录线性组合、MacaLinearCombinationScale、量化输出误区与未构建路径。 (`kernel/shared/optimizations/epilogue-fusion`, stable)
- [细粒度量化与 scale 布局](fine-grained-quantization.md) — 每张量单一 scale 便宜但在 token/channel 动态范围相差数个数量级时精度差；细粒度量化按 token/channel/group/block 设 scale，算术简单，难点在 scale 粒度/dtype/内存序/打包与 GEMM 契约匹配。 (`kernel/shared/optimizations/fine-grained-quantization`, stable)
- [Persistent grouped GEMM：概念、元数据接口与接线现状](grouped-gemm-persistent.md) — 界定 persistent grouped GEMM 的概念、mcoplib 元数据/接口绑定和 TileOPs 当前 SM90-only 接线现状；固定快照无可构建测试的 MACA persistent grouped GEMM，本卡仅作结构与接口证据，不声称实现或加速。 (`kernel/shared/optimizations/grouped-gemm-persistent`, stable)
- [host 启动几何与 device 分支谓词共享同一几何函数](host-device-geometry-parity.md) — 当 host grid 与 device 分支边界各自独立书写时会漂移，导致行被跳过或重复写；用共享常量/static_assert 保持两端口径一致，并注意无符号下溢与 block 对齐。 (`kernel/shared/optimizations/host-device-geometry-parity`, stable)
- [内核融合（Kernel fusion）](kernel-fusion.md) — 把相邻操作放进同一内核以消除中间全局内存流量与 launch 开销；融合可能增加寄存器、共享内存或同步成本，需先核对中间结果去向与数值契约。 (`kernel/shared/optimizations/kernel-fusion`, stable)
- [不规则工作的负载均衡](load-balancing.md) — MoE、ragged attention、grouped GEMM 的 block 工作量差异大，GPU 由最慢 block 决定完成时间；记录静态/工作队列/分段/拆分模式、测量指标与在 C500 的验证要求。 (`kernel/shared/optimizations/load-balancing`, stable)
- [MACA 异步拷贝 predicator 与模板占位证据：10 参语义、cp_async_fenc 空宏与同步 stub 告警](maca-async-copy-predicator-and-template-stubs.md) — 源仓补充：__builtin_mxc_ldg_b128_bsm_predicator 的 10 参签名与 MACA_ICMP_SLT/EQ 谓词用法；cp_async_fenc 在模板 kernel_utils.h 中是 asm(";--------------") 空占位而非 raw 表所称的 fence；arrive_gvmcnt(64+count)/arrive_bsmcnt(4096+128*count)/ARRIVE_GVM_BSM_BARRIER/LDS_OFS/MMA_STAGE_MNKx2；ptx.h 将 CP_ASYNC 退化为同步 int4 赋值、COMMIT/WAIT 为空宏；raw Example 2 与 tmp_ori 双缓冲是结构占位而非硬件异步拷贝。 (`kernel/shared/optimizations/maca-async-copy-predicator-and-template-stubs`, stable)
- [C500 BF16 MMA GEMM 按 shape 特征的优化 decision playbook 与调参顺序](maca-gemm-shape-patterns.md) — 从 BF16 MMA GEMM 核静态对比提炼的 9 类 shape 决策、默认骨架、首批动作、BK 与 int4 宽 load 耦合的 LOAD_VEC 规则（含手算例子与 128_512_1124 源文参考值）、宽 N/B_SKEW、9 步调参顺序、大方向提示、C500 约束速查与优化循环/停止条件（含源文口径冲突与未验证边界）。 (`kernel/shared/optimizations/maca-gemm-shape-patterns`, stable)
- [mcTlass 优化意图到模板旋钮的映射（public 2.20.2 核实版）](mctlass-optimization-map.md) — 把向量化、swizzle、tile、stage、流水线、epilogue、split-K、持久调度、占用率与 launch swizzle 意图映射到 mcTlass 模板参数/头文件位置；区分本地可核实的公开快照与仅旧 Wiki 记录的 SDK-only 路径。 (`kernel/shared/optimizations/mctlass-optimization-map`, stable)
- [MoE align 的 block 尺寸、barrier 与 sentinel 契约](moe-align-barrier-sentinel.md) — moe_align_block_size 把 per-token top-k 路由整理为 grouped GEMM 消费的排序 token 与 expert id；记录 prefix 发布 barrier、向量填充不能 ceil 越界、-1 路由不得计成 expert 0 及验证方法。 (`kernel/shared/optimizations/moe-align-barrier-sentinel`, stable)
- [C500 占用率调优](occupancy-tuning.md) — 占用率是资源适配问题而非越高越好；记录 C500 的 MTREG/STREG 估算公式、硬件包络、实用步骤与四个常见错误结论，C550 仅家族继承。 (`kernel/shared/optimizations/occupancy-tuning`, stable)
- [Persistent kernel 与 tile 调度](persistent-kernels.md) — C500 有 104 AP，tile 数非 104 倍数或成本不均时产生尾部；persistent kernel 启动固定 resident grid 从调度器拉取 work，记录 wave 算术、调度形态、occupancy/deadlock 约束与失败案例。 (`kernel/shared/optimizations/persistent-kernels`, stable)
- [Ping-pong 与 warp 特化调度：概念、MACA 原语与边界](ping-pong-scheduling.md) — Ping-pong 调度概念与 warp 角色划分的机制说明，列出 mcoplib/mcTlass 中实际 arrive/barrier 原语与同步门控；固定材料无可验证 MACA ping-pong 实现或加速，本卡仅作概念/原语与设计边界参考。 (`kernel/shared/optimizations/ping-pong-scheduling`, stable)
- [PPL int8 打包逐元素量化模式：8×/16×int8 向量化、zero_point 特化与 MACA builtin](ppl-int8-packed-elementwise-patterns.md) — 源仓补充：PPL 激活/Reformat/Arithmetic 页的 uint64 一次读写 8×int8（float 用 float4）模式、GELU float4 读 16×int8、_int82float/_float2int8 公式与 clamp、zero_point==0 特化（源称 ~6x）、Swish 的 __builtin_expf/__builtin_mxc_rcpf（源称 ~50%/误差 ~1e-8）、LeakyReLU 主/尾块、Host scale/DivModFast 预计算；均为文档陈述、无产物。 (`kernel/shared/optimizations/ppl-int8-packed-elementwise-patterns`, stable)
- [PPL/Torch 线程粗化：thread_capacity 字节阶梯、channel 维粗化与 VPT 跨行/归约语义](ppl-thread-coarsening-patterns.md) — 源仓补充：Concat thread_capacity={1,8,16}/sizeof(T)（opt_16 每线程 16 B）与 Host 对齐选档；Swish 每线程 16 int8=2×uint64；Resize blockChannel=blockDim.x<<4（16 channel/thread）与 8/4 channel 变体及 occupancy 权衡；Softmax VPT 是每线程 VPT 条独立 outer_row（非 reduction 维粗化），LayerNorm VPT 是每线程 VPT 元素/归约维并行；Reduce 数据量≥32M 用 ELEMENT_PER_THREAD=16；Torch IndexKernel nv=nt*vt 与 idx+=nt；全部文档陈述无测量。 (`kernel/shared/optimizations/ppl-thread-coarsening-patterns`, stable)
- [寄存器预算与避免溢出](register-budgeting.md) — C500 每 AP 有两类寄存器文件与每 wave 上限，超额会溢出到片外 Private Memory；记录容量、实用规则、检测与权衡，反例包括按文档误读与 launch_bounds 强制溢出。 (`kernel/shared/optimizations/register-budgeting`, stable)
- [行归一化/Softmax 特化：跨行 VPT、单遍双规约、单 CTA 快路与不均匀 lane 分配](row-wise-norm-softmax-specialization.md) — 从 PPL/Torch 实现页拆出的通用半：VPT 是每线程处理 VPT 条独立 outer_row（不是 reduction 维粗化）；LayerNorm 单遍同时规约 sum(x)/sum(x²)（E[x²]-E[x]² 方差，标注均值≫方差时抵消注意与两遍 pass1 对照）；小 N 单 CTA/单 wave 快路（一个 block 覆盖整行→无跨 block 同步/无 global 中间写/寄存器内归约）；按 dim 特化的 warp softmax 与不均匀 lane 分配（非整除 dim 按线程分配不等负载并保证覆盖），以及 masked softmax 的 optional mask 路径；具体 C500/PPL/Torch 内核名、Host 阈值与 64-lane 算术见互链专属卡。 (`kernel/shared/optimizations/row-wise-norm-softmax-specialization`, stable)
- [共享内存分块与 BSM 占用](shared-memory-tiling.md) — C500 全局内存延迟数百周期且带宽共享，分块把线程块级操作数 tile 拷入共享内存复用；代价是每 AP 硬资源与 occupancy 折衷，记录容量、bank/BSM 规则、动态 smem 与反例。 (`kernel/shared/optimizations/shared-memory-tiling`, stable)
- [软件流水与多阶段主循环](software-pipeline.md) — 用多个缓冲 stage 让数据搬运与计算重叠；MACA 上机制不是 NVIDIA cp.async，需核对生成代码中的 MACA 内建、arrive/barrier 配对与真实 wait。 (`kernel/shared/optimizations/software-pipeline`, stable)
- [Split-K 与 split-KV：为不足的平面并行度切开归约维](split-k.md) — 小 M/头数、大 K/序列长度的 decode 场景把 K 切给额外 block，再归约 partial；记录 GEMM atomic/reduction 两模式、FlashMLA combine 与 mcoplib paged_attention_v2 源码证据、分桶权衡及 32-lane 兼容层陷阱。 (`kernel/shared/optimizations/split-k`, stable)
- [透传调用者 stride 并显式处理空状态](stride-and-empty-state-contract.md) — 内核按逻辑形状推导地址或合并权重而忽略调用者传入的布局/空状态会产生静默错误；记录 stride 透传规则、-inf 空状态分支、验证矩阵与修复提交证据。 (`kernel/shared/optimizations/stride-and-empty-state-contract`, stable)
- [共享内存 swizzling 与 LDS 转置：bank 冲突、XOR 布局与厂商副本差异](swizzling.md) — 解释 32 bank×4 B 模型、CuTe Swizzle<B,M,S> 的 424/242/333 布局、FlashMLA 与 McFlashInfer 副本的 LDS_TRANS/SM75 ldmatrix 门控差异，以及块级 rasterization swizzle 与共享内存 swizzle 的区别。 (`kernel/shared/optimizations/swizzling`, stable)
- [尾部效应缓解（Tail-effect reduction）](tail-effect.md) — C500 有 104 AP，grid 为 104*k+r 时最后部分 wave 会闲置 104-r 个 AP；记录症状、四类技巧、FlashMLA split-KV 元数据锚点与禁止外推的结论。 (`kernel/shared/optimizations/tail-effect`, stable)
- [线程粗化（Thread coarsening）](thread-coarsening.md) — C500 线程发射率高但每线程访存效率有限；工作台建议每线程处理 2–4 个元素或 32+ 字节，记录模式、权衡、带宽包络与不适用场景。 (`kernel/shared/optimizations/thread-coarsening`, stable)
- [基数 top-k 的对齐中段向量化与标量前后缀](topk-aligned-vectorization.md) — 起始地址任意的行不能假定 16 字节对齐；记录标量前缀/对齐向量主段/标量尾部模式、radix 阈值与 ticket 规则、验证矩阵及 mcoplib 修复证据。 (`kernel/shared/optimizations/topk-aligned-vectorization`, stable)
- [向量化加载与 128 B 事务：对齐、宽度与尾部](vectorized-loads.md) — 以 16 B 对齐向量、128 B 合并事务为目标，记录 mcoplib store_kv v8 的 uint4 读与打包 8 B 写、C500/C600 指南中的宽度探测与反例，以及对齐/尾部边界条件。 (`kernel/shared/optimizations/vectorized-loads`, stable)
- [行归一化与 Softmax：VPT 线程粗化、Block 双规约与多版本/多维度 Host 分发](vpt-row-norm-softmax-dispatch.md) — 汇总 PPL/Torch 实现策略：LayerNorm/FusedAddLayerNorm 用 VPT 展开 + BlockDoubleReduceSum/双输出融合避免中间写回；Torch LayerNorm 按 N 选 fp_256/discard/wave1/pass1/general；Softmax 三步法+VPT+Warp Shuffle，Persistent Softmax 按 dim=32/49/64/128 特化并使用不均匀 lane 负载（49=17×2+15×1，64-lane×2 batch）。 (`kernel/shared/optimizations/vpt-row-norm-softmax-dispatch`, stable)
- [GEMM 与 Attention 的 wave 填充 tile 选择](wave-filling-tiles.md) — 选择能填满整数个 wave 的 tile；更大 tile 只在其 grid 仍不超过一个 wave 时更好。记录 one-wave 守卫、形状规则、TileOPs/FlashMLA 锚点与 H200 收益不可迁移。 (`kernel/shared/optimizations/wave-filling-tiles`, stable)
- [64-lane wave 的 16-lane 子组归约与共享内存合并](wave-reduction.md) — 针对 C500/C600 的 64 线程 wave 与 64-bit shuffle mask，记录两级归约模式、mcoplib warp_absmax/分层统计源码、32-lane 兼容层误用反例与边界测试。 (`kernel/shared/optimizations/wave-reduction`, stable)
<!-- END GENERATED INDEX -->
