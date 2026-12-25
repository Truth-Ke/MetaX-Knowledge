# 优化方法

<!-- BEGIN MANAGED NAVIGATION -->
本页把优化意图映射到方法主题：可先看总览、决策模型与 GEMM shape 特征，再按瓶颈进入流水线、存储层次、访存、融合、调度、归约或坐标解码、数据搬运与行归一化/Softmax 模式。

> 状态（含子目录）：稳定版（stable）38 张 · 草稿（draft）35 张 · 已废弃（deprecated）0 张。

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

### MACA 计算类母卡（收缩/Attention/Reduce/Map/Scan/Gather-Scatter）

#### 草稿（draft）
- [MACA 收缩类流水线：Dense GEMM、FP8 量化、MoE Grouped 与稀疏 SIMT](maca-contraction-gemm-moe-sparse-pipelines.md)
- [MACA Attention/MLA 流水线与长序列调度：flashattn、mcFlashMLA、McFlashInfer](maca-attention-mla-pipelines-and-scheduling.md)
- [MACA Reduce 类流水线：Wave-64 归约、Norm/Softmax、Top-K 与 Collectives](maca-reduce-norm-softmax-topk-collectives.md)
- [MACA Map 类流水线与技巧：RoPE/QK-Norm、Activation、动态量化与向量化](maca-map-rope-activation-quant-tricks.md)
- [MACA Scan 类流水线：前缀和、分段扫描与线性注意力 GDN/KDA/Mamba](maca-scan-prefix-and-linear-attention-pipelines.md)
- [MACA Gather/Scatter 与重排：Paged KV、HiCache Relayout、MoE Permute 与 DeepEP 参考架构](maca-gather-scatter-paged-kv-moe-ep-overlap.md)

### C500 整模型融合与算子微模式

#### 稳定版（stable）
- [C500 整模型与 MLP 核融合：grid_barrier 上限与分阶段单流发射](c500-whole-model-kernel-fusion.md)
- [C500 算子微模式与算法契约：注意力、归约、扫描与分块](c500-operator-micro-patterns.md)

### MACA 算子/DSL/原语专题深挖（draft）

#### 草稿（draft）
- [flashattn MACA 反向与 Split-KV 调度：dQ/dK/dV 分派、因果首尾配对与 Combine](flashattn-maca-bwd-causal-and-splitkv-scheduling.md)
- [mcFlashMLA 稀疏解码、DCP 上下文并行与单 warp 元数据调度](mcflashmla-sparse-dcp-and-metadata-scheduling.md)
- [McFlashInfer 规划器、Cascade 状态合并与 MLA 协同持久内核](mcflashinfer-planner-cascade-and-mla-cooperative.md)
- [MACA 上的 TileLang 与 Triton/Gluon DSL：mcoplib 的 PASS_CONFIGS、AP 分档、Split-KV 调度与 K Cache 量化](mcoplib-triton-and-tilelang-dsl-on-maca.md)
- [DSA/Indexer KV 量化与 DCP 对等合并：mcoplib 的 DSV4 布局、Indexer K 三模式量化与 SGLang peer merge](mcoplib-dsa-and-indexer-kv-quant-pipelines.md)
- [mcoplib hgemm_gptq / AWQ：16 KiB SMEM singular-even 双内核、Slot-2 反量化与 no-atomic 路由](mcoplib-hgemm-gptq-awq-slot2-and-noatomic.md)
- [mcTlass MACA 原生实现：Builtin _vmov_cp_async、MultipleLdg arrive(64+3)、wave-64 swizzle 与 epilogue 审计](mctlass-maca-cp-async-swizzle-and-epilogue.md)
- [MACA 线性注意力与 SSM 内核：GDN/KDA chunk-scan、W-panel 分相、C500/C600-U 相反调参与 causal conv 环形交换](maca-linear-attention-gdn-kda-and-mamba-kernels.md)
- [mcoplib 融合 MoE、INT8 quant-group GEMM 与 mHC 内核：MACA 实跑路径、Triton 参数与 SM90/C600-U 门控边界](mcoplib-fused-moe-quant-gemm-and-mhc-kernels.md)
- [mcPytorch MACA 原生算子库：向量化 arity 分派、64-lane 归约、Softmax 特化与 TopK/Index 内核](mcpytorch-maca-native-elementwise-reduction-and-sorting.md)
- [MACA 异步拷贝、Barrier 与 schedbound 机制：mcTlass/mcoplib 宏、GVM/BSM 计数与调度块分隔](maca-async-copy-barrier-and-schedbound-mechanics.md)
- [flashattn 前向 xcore1000 与 xcore1500 分派、SMEM 预算与特性门控](flashattn-maca-fwd-xcore1000-vs-xcore1500-and-features.md)
- [mcFlashMLA 稠密解码：xcore1000 64×16 与 xcore1500 64×32 的 tile、SMEM 与 Split-O/combine](mcflashmla-dense-decode-64x16-vs-64x32-and-combine.md)
- [mcTlass MACA MMA atoms、Split-K 与 Grouped GEMM（无 Stream-K）](mctlass-maca-mma-atoms-splitk-streamk-and-grouped-gemm.md)
- [mcoplib 融合 QKV Norm+RoPE+Quant+KV-Cache 写入：head/token-major 双 tile、wave-64 归约与模型族分派](mcoplib-fused-qkv-norm-rope-quant-kv-insert-kernels.md)
- [mcoplib 原生 MoE 路由、MXFP4 散射、Finalize 与 Gate 内核：无原子 gather、wave-64 top-k 与架构分派](mcoplib-native-moe-routing-mx4-finalize-and-gate-kernels.md)
- [mcoplib 原生 P2P 集合通信与 Attention-FFN 解耦内核：1-shot/2-shot allreduce、MNNVL Lamport 的 MACA 边界与 AF 索引搬运](mcoplib-custom-p2p-collectives-and-af-disagg-kernels.md)

### C550 算子调优实证专题（Split-KV / Extend / Metadata，draft）

#### 草稿（draft）
- [C550 Split-KV Verify Wave Policy 与 Extend-Attention 分组 Online-Softmax 契约](c550-splitkv-verify-and-extend-attention-contracts.md)
- [C550 Decode 元数据快路径：Split-Policy 运行时 while 消融、Token-Parallel kv_indices 与冻结 Graph 回放契约](c550-decode-metadata-kv-indices-and-frozen-graph.md)

### 算子微优化与代码扰动模式

#### 草稿（draft）
- [MACA 算子代码扰动与快速路径模式目录：7 类微优化的资源节省、代价与回归触发条件](maca-operator-code-perturbation-and-fastpath-patterns.md)

### 新增或未归类卡片

#### 草稿（draft）
- [Ascend 910B2 微优化与算子契约复核清单（历史参考）](ascend-910b2-micro-optimizations.md)
- [Ascend A3（910C）与 Ascend 950 算子精度/性能注记：flash_attention 余弦异常、RMSNorm 融合与 chemm 消去误差](ascend-a3-and-950-notes.md)
- [Ascend 通用算子模式与防错核对（卷积 halo、双缓冲、矩阵分块、在线 softmax、MoE、NMS、量化、TopK、转置）](ascend-generic-operator-patterns.md)
- [Hygon DCU BW1000 gfx936 Group GEMM 与 Flash KDA 分块优化记录（BoltOPs 历史配置蒸馏）](dcu-bw1000-gfx936-gemm-and-kda.md)
- [Hygon DCU BW1000 gfx936 Grouped MoE 分块选择规律（9 篇历史配置蒸馏，含 Triton 3.2/3.6）](dcu-bw1000-gfx936-grouped-moe-tiling.md)
- [Hygon DCU BW200 MoE 与稀疏 MLA 优化记录（GLM5.3 / DSV4.1，gfx936 / DTK 25.04）](dcu-bw200-moe-and-mla.md)
- [NVIDIA B200 NVFP4 缩放与 SM100 Kernel 优化边界（6 篇历史笔记：分块指数、Gated DeltaNet、MoE padding、稀疏 MLA）](nvidia-b200-nvfp4-and-sm100-kernels.md)
- [NVIDIA Hopper H100 / H200 Kernel 优化记录（5 篇历史笔记：小 M 末波、decode AllReduce、依赖重叠、FP8 GEMM、FlashMLA split-KV）](nvidia-hopper-h100-h200-kernels.md)
- [PPU-ZW810E 算子历史优化笔记（MLA YaRN RoPE Q / Relative Position Encoding / Indices to Multihot）](ppu-zw810e-operator-notes.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [Ascend 910B2 微优化与算子契约复核清单（历史参考）](ascend-910b2-micro-optimizations.md) — 汇总 23 篇 Ascend 910B2/Ascend 通用微优化与防错笔记（汇编槽位重叠与 ELF 去重、Attention Residual 预取/标量重排/UB 缓存、MX 量化输出契约、Exp 标量调度、Q4_0 窄分块、SwiGLU 行分块、BLAS leading dimension、FixPipe 槽生命周期、稀疏 gather/头分组、ReduceSum 跨核顺序、RMSNorm 反向、Conv3D 分块搜索、host tiling、BatchMatMulV3 NZ 守卫、Smooth L1 退化、队列复用、小通道转置、DSA 槽映射、MoE 容量位宽、TopK/TopP 截断）及离线核对数值例；全部为 reference_only 历史笔记，未在当前目标机独立复验。 (`kernel/shared/optimizations/ascend-910b2-micro-optimizations`, draft)
- [Ascend A3（910C）与 Ascend 950 算子精度/性能注记：flash_attention 余弦异常、RMSNorm 融合与 chemm 消去误差](ascend-a3-and-950-notes.md) — 记录 A3/Ascend910_9382 flash_attention 20 组历史结果中的余弦 1.000015 精度异常（禁止作为验收阈值，须用 FP64 补偿求和复核）及 550.76/102.30 μs 计时对比、Ascend910_9392 rms_norm 融合与显式 FP32 路径（decode 设备任务 4→16）、Ascend 950PR aclblas_chemm 复数 Hermitian 乘的消去误差与 P/Q/R 重建公式；全部为 reference_only 历史资料，未在目标机独立复验。 (`kernel/shared/optimizations/ascend-a3-and-950-notes`, draft)
- [Ascend 通用算子模式与防错核对（卷积 halo、双缓冲、矩阵分块、在线 softmax、MoE、NMS、量化、TopK、转置）](ascend-generic-operator-patterns.md) — 汇总 14 篇 Ascend 910B2/Ascend 通用算子模式卡片（depthwise_conv_2d halo/膨胀、copy 双缓冲与布局规整、matmul 分段后处理与分块占用、grouped_gemm 专家分组、softmax 在线归一、quant_matmul 分组尺度、rms_norm 归约、strided_slice 分段、transpose 分块、top_k 并列稳定、moe_gating_top_k_softmax、nms 剪枝）及离线核对数值例；全部为 reference_only 历史资料，未在目标机独立复验。 (`kernel/shared/optimizations/ascend-generic-operator-patterns`, draft)
- [MACA 上的异步 global-to-shared 拷贝](async-copy-maca.md) — 多阶段主循环需要不占寄存器、不阻塞到数据真正使用时的 global→shared 传输；MACA 上并非 NVIDIA cp.async，存在公开/consumer 的 _vmov_cp_async 与 SDK builtin 两条路径及 arrive/barrier 链。 (`kernel/shared/optimizations/async-copy-maca`, stable)
- [池化/边界访问的无条件 Load：用恒等值填充消除条件 load 与分支](branchless-stencil-loads.md) — Max Pooling 边缘判断改为恒等值替换：用中心点值填充越界采样位置，循环内全部无条件 load + max，配合模板几何特化与 restricted/no_edge 快路；记录适用边界（仅 max/min 类，avg 需排除越界点）、源文档自述未系统对比和无实测性能数字。 (`kernel/shared/optimizations/branchless-stencil-loads`, stable)
- [C500 算子微模式与算法契约：注意力、归约、扫描与分块](c500-operator-micro-patterns.md) — 汇总 C500 非重复算子卡（BMM K=1、FlashAttention D=128、稀疏注意力 Wave64、DivModFast/gather/pooling、LayerNorm/ReLU、SGEMM TT、三 profiler 对齐）与通用算法边界（Split-KV LSE 合并、分段扫描、NSA 三路、向量尾部、FlashAttention/AWQ 论文）；全部为 reference_only 历史快照。 (`kernel/shared/optimizations/c500-operator-micro-patterns`, stable)
- [C500 整模型与 MLP 核融合：grid_barrier 上限与分阶段单流发射](c500-whole-model-kernel-fusion.md) — 汇总 Qwen3-8B 单核融合与 4 个 MLP 小批量融合历史案例：单核全局 grid_barrier 标志数组仅 64 项，无法直接扩到 512 块；分阶段单流 291 次发射保留 QKV/gate-up 融合并把投影与 lm_head 由 32 扩到 512 块（4.23× direct / 4.19× packed，FP64 acc 最大绝对误差 6.57e-14），以及 MLP 融合表格与小批量收益不可外推长序列服务的边界；全部为 reference_only 历史快照。 (`kernel/shared/optimizations/c500-whole-model-kernel-fusion`, stable)
- [C550 Decode 元数据快路径：Split-Policy 运行时 while 消融、Token-Parallel kv_indices 与冻结 Graph 回放契约](c550-decode-metadata-kv-indices-and-frozen-graph.md) — sglang@1c1ca8ba 源码与内部 C550 经验：decode 元数据 split-policy 静态 40 次搜索→runtime while + int32（43.72→4.02µs）、kv_indices 2-D token-block 并行（table_width=单行最大、阈值 32768、误用总和致 0.8056x）、seq_len_fill_value=1 冻结网格、glue fail-closed、输出 poison -17/workspace 入 inputs；draft。 (`kernel/shared/optimizations/c550-decode-metadata-kv-indices-and-frozen-graph`, draft)
- [C550 Split-KV Verify Wave Policy 与 Extend-Attention 分组 Online-Softmax 契约](c550-splitkv-verify-and-extend-attention-contracts.md) — C550-PL EAGLE topk=1 verify 的 int64 最小 chunk 二分（sum min(ceil(tiles/c),BUDGET)<=BUDGET、候选含 lo/hi、不可行返回 hi、漏 hi 致 bs=12 97 vs 96 与 max_abs=2.96875/rel_l2=0.7037）、Att_Out/Att_Lse workspace/槽位/缓存/31 参数 ABI、padded kv_indices 与 8,388,608 pool 边界；C550 extend-attention 的 BF16 GQA 8Q/1KV、D=256、page=1 NHD、INT32/INT64 kv_indices、515,470 pool、sm_scale=0.0625；GROUP=8..128 分组 online-softmax 包络（G64 1.1125x/0.00120、G128 1.1147x/0.00138、nomax 1.144x 但 rel_l2=0.003138>0.003 被拒）与 tl.range(loop_unroll_factor=1) 零 spill。 (`kernel/shared/optimizations/c550-splitkv-verify-and-extend-attention-contracts`, draft)
- [索引/布局算子通用优化模式：多维坐标解码、thread_capacity 阶梯、SMEM 布局变换与边界/对齐回退](data-movement-operator-patterns.md) — 把 15 个 PPL 算子页中可跨厂商复用的数据搬运/索引映射模式汇编为通用卡：链式 DivModFast 多维坐标解算（idx→outer/inner→batch/h/w）、thread_capacity={1,8,16}/sizeof(T) 的每线程 16B 对齐与 top_idx 4X 对齐门控（不满足会负优化）、3D grid 将 batch 放 blockIdx.z、stride=2 索引特化、两 kernel offset 预计算（GatherND piece_offsets→gather）、SMEM tile/padding/越界填 0、小 channel/未对齐逐字节回退与 channel 粗化、format+type 单遍转换、打包逐元素 unpack→convert→repack 与 zero-point==0 快速路径、主路径/最后 block 尾块处理、模板几何特化。 (`kernel/shared/optimizations/data-movement-operator-patterns`, stable)
- [Hygon DCU BW1000 gfx936 Group GEMM 与 Flash KDA 分块优化记录（BoltOPs 历史配置蒸馏）](dcu-bw1000-gfx936-gemm-and-kda.md) — 蒸馏海光 DCU BW1000（gfx936）的 4 篇历史优化记录：Group GEMM 的偏移/分组/布局与 37 组测试形状、gfx936 group-gemm 与 flash-kda 的 BoltOPs 分块候选切换规律、Flash KDA 变长序列隔离与状态精度；全部为 reference_only 历史配置，无 BW1000 实机验收速度结论。 (`kernel/shared/optimizations/dcu-bw1000-gfx936-gemm-and-kda`, draft)
- [Hygon DCU BW1000 gfx936 Grouped MoE 分块选择规律（9 篇历史配置蒸馏，含 Triton 3.2/3.6）](dcu-bw1000-gfx936-grouped-moe-tiling.md) — 蒸馏海光 DCU BW1000（gfx936）Grouped MoE 的 9 篇历史配置与负载文档：赛题分组约束与十二组负载、fp4/int4/int8/w16a16 的 MODE 路径分块、Triton 3.2（60 节 1024 项）与 Triton 3.6（106 节 1746 项）的 BLOCK_SIZE/N_TILES_PER_CTA/USE_MLS_LOAD/schedule_hint/kpack/num_warps/num_stages 统计与切换规律、MODE 枚举警示与缺键回退；全部为 reference_only 历史配置，无 BW1000 实机验收速度结论。 (`kernel/shared/optimizations/dcu-bw1000-gfx936-grouped-moe-tiling`, draft)
- [Hygon DCU BW200 MoE 与稀疏 MLA 优化记录（GLM5.3 / DSV4.1，gfx936 / DTK 25.04）](dcu-bw200-moe-and-mla.md) — 汇总海光 DCU BW200 上 5 篇历史算子优化笔记：GLM5.3 与 DSV4.1 合成维度、MegaMoE 分组合并行数与独立校验、SwiGLU 二维网格、稀疏 MLA 打分与归约、GDN 单步状态更新；给出历史耗时/吞吐/正确性门槛，并保留 reference_only 与未在目标机复验的边界。 (`kernel/shared/optimizations/dcu-bw200-moe-and-mla`, draft)
- [实测驱动的 dispatch 与 split-K 代价模型](dispatch-cost-model.md) — decode 与 split-K 是 dispatch 问题，合适程序取决于形状而非“小 M 就 split”；用包含 wave 数与归约流量的实测代价模型选择候选并报告选择器 regret，且需在目标芯片重测。 (`kernel/shared/optimizations/dispatch-cost-model`, stable)
- [DivModFast 整型常量除法：Host 预计算乘数、设备端 umulhi/移位与多维坐标分解](divmodfast.md) — 通用算法卡：d_/l_=ceil(log2 d)/m_=((2^32)((1<<l_)-d_))/d_+1、__umulhi、Host 端预计算并作为 kernel 参数、~20 instr→~5 instr 与 3 指令口径冲突、链式 divmod 多维坐标分解、近似倒数反例及边界/32-bit 溢出注意事项；MACA 专属 rcpf 与 PPL 用法见互链指南。 (`kernel/shared/optimizations/divmodfast`, stable)
- [多阶段双缓冲（Multistage double buffering）](double-buffering.md) — 单缓冲主循环 load→wait→compute→wait 无延迟隐藏；双缓冲/多阶段以共享内存 ring 让 load(k+1) 与 MMA(k) 重叠，代价是共享内存、在途传输与更脆弱的 wait/barrier 契约。 (`kernel/shared/optimizations/double-buffering`, stable)
- [逐元素融合（Elementwise fusion）](elementwise-fusion.md) — 把 add、multiply、activation、quantization 等逐元素操作融合为一次遍历，消除中间结果全局写回；需权衡寄存器压力、精确语义与量化契约。 (`kernel/shared/optimizations/elementwise-fusion`, stable)
- [Epilogue 融合与 scaled 输出](epilogue-fusion.md) — 把 bias、activation、scale、quantization 融进 GEMM epilogue，避免最大张量的额外写回再读；约束是 dtype 与 scale 布局契约，记录线性组合、MacaLinearCombinationScale、量化输出误区与未构建路径。 (`kernel/shared/optimizations/epilogue-fusion`, stable)
- [细粒度量化与 scale 布局](fine-grained-quantization.md) — 每张量单一 scale 便宜但在 token/channel 动态范围相差数个数量级时精度差；细粒度量化按 token/channel/group/block 设 scale，算术简单，难点在 scale 粒度/dtype/内存序/打包与 GEMM 契约匹配。 (`kernel/shared/optimizations/fine-grained-quantization`, stable)
- [flashattn MACA 反向与 Split-KV 调度：dQ/dK/dV 分派、因果首尾配对与 Combine](flashattn-maca-bwd-causal-and-splitkv-scheduling.md) — flashattn@8f279843 固定源码的反向传播与 Split-KV 深挖：hdim 32–512 的 xcore1000/xcore1500 分派矩阵（32×64×4 单缓冲 32 KiB vs 双缓冲 40 KiB、192/256 变体）、gridtype 0/2/5 维度置换、causal 首尾 KV 块配对与 96/8192 特例、deterministic 下按 blockIdx.x 分槽 dQ_accum + convert_dQ 定序汇总（仍保留 atomicAdd）、死代码 FlashBwdKernels/select_hdim/flash_bwd_work_balance 纠偏；Split-KV 的 0.8/0.85 效率启发式、AP_nums×block_nums_per_AP 槽位、hdim256 paged SMEM 特例与 sLSE/Allreduce/pk_fma 归约；status draft，无上机实测。 (`kernel/shared/optimizations/flashattn-maca-bwd-causal-and-splitkv-scheduling`, draft)
- [flashattn 前向 xcore1000 与 xcore1500 分派、SMEM 预算与特性门控](flashattn-maca-fwd-xcore1000-vs-xcore1500-and-features.md) — flashattn@8f279843 固定源码深挖：xcore1000 与 xcore1500 两套前向/分块 splitkv 分派矩阵（hdim 32 到 512）；Flash_fwd_kernel_traits 的 kBlockKSmem/kBlockKGmem/Num_Stages 规则与 SMEM 峰值（xc1000 hdim192 48 KiB、hdim256/hdim512 64 KiB 顶格；xc1500 hdim192 V=192 96 KiB、hdim256 128 KiB）；xcore1000 的 k32/k64/k64_tail_32/k256 专用内核与有 sink、schedbound 的 k64 三变体；xcore1500 的 k32 与 k64 双路径、K 2-stage 条件与 sMask 复用 sV 的源码级隐患；causal/local/alibi/attn_mask/softmax/dropout/rotary 门控与精度语义；status draft，无上机复测。 (`kernel/shared/optimizations/flashattn-maca-fwd-xcore1000-vs-xcore1500-and-features`, draft)
- [Persistent grouped GEMM：概念、元数据接口与接线现状](grouped-gemm-persistent.md) — 界定 persistent grouped GEMM 的概念、mcoplib 元数据/接口绑定和 TileOPs 当前 SM90-only 接线现状；固定快照无可构建测试的 MACA persistent grouped GEMM，本卡仅作结构与接口证据，不声称实现或加速。 (`kernel/shared/optimizations/grouped-gemm-persistent`, stable)
- [host 启动几何与 device 分支谓词共享同一几何函数](host-device-geometry-parity.md) — 当 host grid 与 device 分支边界各自独立书写时会漂移，导致行被跳过或重复写；用共享常量/static_assert 保持两端口径一致，并注意无符号下溢与 block 对齐。 (`kernel/shared/optimizations/host-device-geometry-parity`, stable)
- [内核融合（Kernel fusion）](kernel-fusion.md) — 把相邻操作放进同一内核以消除中间全局内存流量与 launch 开销；融合可能增加寄存器、共享内存或同步成本，需先核对中间结果去向与数值契约。 (`kernel/shared/optimizations/kernel-fusion`, stable)
- [不规则工作的负载均衡](load-balancing.md) — MoE、ragged attention、grouped GEMM 的 block 工作量差异大，GPU 由最慢 block 决定完成时间；记录静态/工作队列/分段/拆分模式、测量指标与在 C500 的验证要求。 (`kernel/shared/optimizations/load-balancing`, stable)
- [MACA 异步拷贝、Barrier 与 schedbound 机制：mcTlass/mcoplib 宏、GVM/BSM 计数与调度块分隔](maca-async-copy-barrier-and-schedbound-mechanics.md) — 固定源码 mcTlass@3d125cdd、flashattn@8f279843、mcFlashMLA@82c9f1bb、McFlashInfer@4d23f89f、mcoplib@39511c53、vLLM-metax@2b99eff7、sglang@1c1ca8ba 的 MACA 异步原语机制：arrive_gvmcnt(64+num)/arrive_bsmcnt(4096+128*num)/barrier_ex(0/1/2/4) 的立即数编码、mcTlass MACA_CP_ASYNC_ACTIVATED=0 下仍发射 llvm.mxc.cp.async 的 Builtin 路径、flashattn/mcFlashMLA/McFlashInfer 的 GVM→BSM 包装与 barrier_gvm 变体、schedbound_begin/end 的调度块分隔与一处未闭合实例、mcoplib/vLLM/SGLang 的 async/noasync 重叠模式与 227 vs 372 GB/s 源码注释证据、NVIDIA SM100-only TMA/mbarrier/TMEM 路径的不可达标记；status draft，源码核验、未上机实测。 (`kernel/shared/optimizations/maca-async-copy-barrier-and-schedbound-mechanics`, draft)
- [MACA 异步拷贝 predicator 与模板占位证据：10 参语义、cp_async_fenc 空宏与同步 stub 告警](maca-async-copy-predicator-and-template-stubs.md) — 源仓补充：__builtin_mxc_ldg_b128_bsm_predicator 的 10 参签名与 MACA_ICMP_SLT/EQ 谓词用法；cp_async_fenc 在模板 kernel_utils.h 中是 asm(";--------------") 空占位而非 raw 表所称的 fence；arrive_gvmcnt(64+count)/arrive_bsmcnt(4096+128*count)/ARRIVE_GVM_BSM_BARRIER/LDS_OFS/MMA_STAGE_MNKx2；ptx.h 将 CP_ASYNC 退化为同步 int4 赋值、COMMIT/WAIT 为空宏；raw Example 2 与 tmp_ori 双缓冲是结构占位而非硬件异步拷贝。 (`kernel/shared/optimizations/maca-async-copy-predicator-and-template-stubs`, stable)
- [MACA Attention/MLA 流水线与长序列调度：flashattn、mcFlashMLA、McFlashInfer](maca-attention-mla-pipelines-and-scheduling.md) — 三个固定 pin 的 Attention/MLA 源码级合并：flashattn fwd/bwd/Split-KV+Combine（xcore1000 64 KiB vs xcore1500 128 KiB）、mcFlashMLA 576=512+64 V 吸收 decode 与 64x16/64x32 tile 及 get_mla_metadata 调度、McFlashInfer ragged/paged prefill、paged decode 与 persistent cooperative BatchMLAPagedAttention（MLAPlan/QK_SHARD/grid.sync）；含 SMEM/寄存器逐项方程、GVM/BSM/Slot 2 时序、Trick 五问与对 Seesaw/L2 swizzle/软件 exp2 的纠偏；status draft，无上机复测。 (`kernel/shared/optimizations/maca-attention-mla-pipelines-and-scheduling`, draft)
- [MACA 收缩类流水线：Dense GEMM、FP8 量化、MoE Grouped 与稀疏 SIMT](maca-contraction-gemm-moe-sparse-pipelines.md) — 固定 4 仓（mcTlass/mcoplib/mcSparse/DeepEP）的 contraction 类主循环：mcTlass 2-stage MmaMultistage 与 Builtin/MultipleLdg 拷贝原语、mcoplib hgemm_gptq singular/even 16 KiB SMEM 与 gptq_prefer_no_atomic、AWQ 休眠核、FP8 1x128/128x128 量化与 Slot 2 VALU 竞争、MoE grouped/route/quant、PEUS=416 尾波调度、mcSparse wave-64 SpMM/SpMV/SpGEMM，以及 NVIDIA SM80/SM90 门控不可达内核审计；status draft，无 C500 上机复测。 (`kernel/shared/optimizations/maca-contraction-gemm-moe-sparse-pipelines`, draft)
- [MACA Gather/Scatter 与重排：Paged KV、HiCache Relayout、MoE Permute 与 DeepEP 参考架构](maca-gather-scatter-paged-kv-moe-ep-overlap.md) — 跨 vLLM-metax/sglang/mcPytorch/mcoplib/McFlashInfer/mcFlashMLA/flashattn/DeepEP 的 gather/scatter 类合并：slot_mapping 双射与 block_table 间接寻址、paged KV 写入（reshape_and_cache/concat_and_cache_mla/ds_mla 656B 与 96 线程半波）、McFlashInfer/McFlashMLA/flashattn 的页表预计算与 offset 数组、sglang HiCache relayout/hicache 16B 向量重排（relayout.cuh 133 行内）、MoE token permute/unpermute 逆置换免 atomic、moe_init_routing_v4 的 C600-U 设备名门控与 128B 对齐 scatter 写回、DivModFast/Barrett 快除边界、以及 DeepEP@3885404f 的 normal vs low-latency dispatch/combine/hook overlap（明确标注为上游 NVIDIA Hopper 参考架构、0 个 __MACA__ 命中、尚未移植 MACA）；含 SMEM/寄存器方程、单轮时序、Trick 五问与固定 HEAD 证据；status draft，无上机复测。 (`kernel/shared/optimizations/maca-gather-scatter-paged-kv-moe-ep-overlap`, draft)
- [C500 BF16 MMA GEMM 按 shape 特征的优化 decision playbook 与调参顺序](maca-gemm-shape-patterns.md) — 从 BF16 MMA GEMM 核静态对比提炼的 9 类 shape 决策、默认骨架、首批动作、BK 与 int4 宽 load 耦合的 LOAD_VEC 规则（含手算例子与 128_512_1124 源文参考值）、宽 N/B_SKEW、9 步调参顺序、大方向提示、C500 约束速查与未验证边界。 (`kernel/shared/optimizations/maca-gemm-shape-patterns`, stable)
- [MACA 线性注意力与 SSM 内核：GDN/KDA chunk-scan、W-panel 分相、C500/C600-U 相反调参与 causal conv 环形交换](maca-linear-attention-gdn-kda-and-mamba-kernels.md) — mcoplib@39511c53 + sglang@1c1ca8ba + vLLM-metax@2b99eff7 的 chunk-scan 内核深挖：mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu 的 kC500DeviceImage(xcore1000||1008) 与 Bv=32&&Ragged&&StateBf16 才启用的 half-W panel 两相投影、kKStride=132/kResStride=68 的 bank 方程、寄存器驻留 FP32 状态；triton_sglang_chunk_delta_h 的 C500 ticket 配置与 H=12 packed 在 C500 用 BV32 而 C600-U 回退 BV64 的相反行为；xcore1000 KDA 白名单与 inter-solve 单配置、KDA gate/chunk cumsum C500 低 SMEM 配置、chunk intra 子块 C600-U 读一次重排；triton_causal_conv1d prior-token 环、sglang 环形 SMEM exchange 与 vLLM selective_scan float2 (a,b) 仿射扫描；vLLM fused_kda_decode 未编入/32-lane 假设；status draft，无上机复测。 (`kernel/shared/optimizations/maca-linear-attention-gdn-kda-and-mamba-kernels`, draft)
- [MACA Map 类流水线与技巧：RoPE/QK-Norm、Activation、动态量化与向量化](maca-map-rope-activation-quant-tricks.md) — 跨 sglang/vLLM-metax/mcPytorch/mcoplib 的 map 类合并：RoPE 与融合 QK-norm+RoPE 的二维正交旋转（可分块缩放、几何频率、NeoX 对合配对、vLLM BF16 early return）、SiLU-and-Mul/SwiGLU/GELU 融合与 clamp 顺序、动态 FP8/INT8/FP4 量化（rcpf 缩放、Markstein 精确除法、UE8M0 位技巧、C600-U pk4 打包、fminf(fmaxf) NaN 折叠）、128B 向量化/thread coarsening/谓词化 ldg+BSM 与 GVM/BSM 节流陷阱；含 SMEM/寄存器方程、Slot 2 时序、Trick 五问与固定 HEAD 证据；status draft，无上机复测。 (`kernel/shared/optimizations/maca-map-rope-activation-quant-tricks`, draft)
- [MACA 算子代码扰动与快速路径模式目录：7 类微优化的资源节省、代价与回归触发条件](maca-operator-code-perturbation-and-fastpath-patterns.md) — 从 MetaX-MACA 固定快照真实 kernel 提炼的 7 类可复用微优化：精确整块无边界路径、中性 padding 与 128B 向量对齐、线程粗化与 ILP、无分支谓词加载与掩码 epilogue、隐式转置消除与 swizzled LDS、Host launch 合并与 grid-stride 持久循环、DivModFast 与 exp2/log2e 强度缩减；每类给出受影响的硬件资源、tradeoff、回归触发条件与源码引用。 (`kernel/shared/optimizations/maca-operator-code-perturbation-and-fastpath-patterns`, draft)
- [MACA Reduce 类流水线：Wave-64 归约、Norm/Softmax、Top-K 与 Collectives](maca-reduce-norm-softmax-topk-collectives.md) — 跨 mcPytorch/mcoplib/sglang/vLLM-metax/mccl-nccl 的 reduce 类合并：16-lane 子组与 64-lane 6 步 butterfly、64-bit mask 的 __reduce_*_sync 与 32-lane 陷阱、Welford/online softmax 单遍与 __builtin_mxc_rcpf、RMSNorm/LayerNorm、block/radix/bitonic Top-K、mccl-nccl LL/LL128/Simple/Tree/Ring 与 MetaX barrier/MN_MIXED/custom_all_reduce；含 SMEM/寄存器方程、GVM/BSM/Slot2 时序、Trick 五问与证据；status draft，无上机复测。 (`kernel/shared/optimizations/maca-reduce-norm-softmax-topk-collectives`, draft)
- [MACA Scan 类流水线：前缀和、分段扫描与线性注意力 GDN/KDA/Mamba](maca-scan-prefix-and-linear-attention-pipelines.md) — 跨 sglang/vLLM-metax/mcPytorch/mcoplib/McFlashInfer 的 scan 类合并：MoE 对齐的 Blelloch 与两级 warp 前缀和、atomic 直方图与 lower_bound 等价、CUB BlockScan 与 mcPytorch 二进制前缀扫描、McFlashInfer 的 merge_indptr/o_indptr/work_indptr host 预计算与持久化归并、Mamba/SSM 的 float2 (a,b) 仿射复合 scan 与跨 chunk 运行前缀、causal_conv1d 环形 SMEM 交换、GDN/KDA 线性注意力分块状态递推（kC500DeviceImage=xcore1000/1008、C500 vs C600-U 相反调参、xcore1000 KDA 白名单、vLLM fused_kda_decode 未编入/32-bit 掩码）、Thomas 串行负例；含 SMEM/寄存器方程、单轮时序、Trick 五问与固定 HEAD 证据；status draft，无上机复测。 (`kernel/shared/optimizations/maca-scan-prefix-and-linear-attention-pipelines`, draft)
- [McFlashInfer 规划器、Cascade 状态合并与 MLA 协同持久内核](mcflashinfer-planner-cascade-and-mla-cooperative.md) — McFlashInfer@4d23f89f 固定源码深挖：MLAPlan 的 cost_function=2*qo+kv、量化 f(x)（32/64/128/192/ceil_div(x,256)*256）、64/128 KiB cta_tile_q 与 cluster_size=2*64/cta 规则、split_kv>kv_len_limit 与 MinHeap 贪心 + short_chunks 回填、19 字段 MLAPlanInfo（报错文本写 18）；BatchMLAPagedAttention 的 128 KiB→2-stage/QK_SHARD、64 KiB→1-stage、nthrs(64,cta/16,2)、cudaLaunchCooperativeKernel 与 grid.sync+DevicePersistentMergeStates；cascade.cuh 的 state_t(m,d,o) 合并、MergeStates/大索引集 cp_async 分阶段与 persistent 变长归约；mla_utils 的 SharedStorageQKVO union/<1,64> 特化、QK_SHARD m_wg/d_wg 交换、fma_f32x2/ptx_exp2、64b/128b 预取；prefill xc1000/1500、permuted_smem、frag_layout_swizzle 与 MACA mma 内建；status draft，无上机复测。 (`kernel/shared/optimizations/mcflashinfer-planner-cascade-and-mla-cooperative`, draft)
- [mcFlashMLA 稠密解码：xcore1000 64×16 与 xcore1500 64×32 的 tile、SMEM 与 Split-O/combine](mcflashmla-dense-decode-64x16-vs-64x32-and-combine.md) — mcFlashMLA@82c9f1bb 固定源码深挖：576=512 nope+64 rope、V 吸收进 K latent 的稠密 MLA 解码；xcore1000 按 seqlen_q 分派 64×16 / 32×16 / 16×16（Num_Stages 2/2/1），xcore1500 稠密固定 64×32 + 2-stage；64 KiB（xc1000）与 128 KiB（xc1500）launch clamp 及 128 KiB O 预算、sQ/sNopeQ/sRopeQ/sK/sVt 地址复用；64×16 的顺序 Q、寄存器 concat、K 2-stage、半宽两趟 Split-O 与 lds4x4_with_swizzle424 读 V；64×32 的 K242/sVt242、sP/sRowMax、8 warp 4×2 MMA、4 warp 载 K 与未闭合 schedbound_begin；Split-KV combine 的 sLSE 转置、全 -inf→+INF 的 logsumexp、Oaccum 融合、NoSplit 早退与 NUMSPLITS_SWITCH 上限 256；单 warp get_mla_metadata 的 payload+fixed_overhead=5、num_splits 前缀和与批次/头/序列切分；status draft，无上机复测。 (`kernel/shared/optimizations/mcflashmla-dense-decode-64x16-vs-64x32-and-combine`, draft)
- [mcFlashMLA 稀疏解码、DCP 上下文并行与单 warp 元数据调度](mcflashmla-sparse-dcp-and-metadata-scheduling.md) — mcFlashMLA@82c9f1bb 固定源码深挖：576=512 nope+64 rope 下的三组 tile（xc1000 dense 64/32/16×16、xc1500 dense 64×32、两架构 sparse 64×16）与 launch clamp（xcore1000 64 KiB / xcore1500 128 KiB）；单 warp get_mla_metadata 的 total_blocks+5filler、payload 贪心切分与 num_splits 前缀和；dense/sparse hub 的 NoSplit 判定与 combine 早退；DCP 的 Mask actual_col_idx=col*cp_world_size+cp_rank+1 与 BlockInfo tot_seqlen_k；xcore1000 64×16 的分段 Q 复用、K 2-stage、半宽 Split-O 与 64 KiB 峰值；xcore1500 64×32 的 schedbound、sRowMax 与整宽 fp32 Split-O；status draft，无上机复测。 (`kernel/shared/optimizations/mcflashmla-sparse-dcp-and-metadata-scheduling`, draft)
- [mcoplib 原生 P2P 集合通信与 Attention-FFN 解耦内核：1-shot/2-shot allreduce、MNNVL Lamport 的 MACA 边界与 AF 索引搬运](mcoplib-custom-p2p-collectives-and-af-disagg-kernels.md) — mcoplib@39511c53 通信/解耦内核审计：op/all_reduce.cu 实为单卡行内 bf16 规约（32-lane mask）；vLLM CustomAllreduce 的 IPC 指针表、Signal start/end 交替计数（4,864 B）、kMaxBlocks=36、1-stage/2-stage 阈值（512KiB/256KiB）与 VLLM_CUSTOM_ALLREDUCE_ALGO；allgather/reduce_scatter 与 MNNVL Lamport/multimem 变体；mnnvl_lamport.cuh 的 USE_MACA 回退（threadfence+atomicAdd、__syncthreads、volatile 32-bit load、PDL no-op）与 <900 架构 multimem __builtin_trap；AF send/recv 的 per-expert 索引与 bf16 atomicAdd 回写；status draft，无上机复测。 (`kernel/shared/optimizations/mcoplib-custom-p2p-collectives-and-af-disagg-kernels`, draft)
- [DSA/Indexer KV 量化与 DCP 对等合并：mcoplib 的 DSV4 布局、Indexer K 三模式量化与 SGLang peer merge](mcoplib-dsa-and-indexer-kv-quant-pipelines.md) — mcoplib@39511c53 与 sglang@1c1ca8ba 的 DSA/Indexer/decode-context-parallel 管线：triton_dsv4.py 的 Q RoPE+INT8（bf16 roundtrip、amax/127、以及 launcher:173 引用未定义符号 _fused_indexer_q_rope_int8_quant_ntoken_opt_kernel 的真实缺陷）；triton_dsv4_dequantize_k_cache_paged.py 的 448 fp8 nope + 64 bf16 rope + 7 ue8m0（补 8）布局与 1536 阈值 2D split；indexer K 的 k_norm→RoPE→FP8/MXFP4/INT8（MACA 不能加载 cvt.rn.satfinite.e2m1x2 kernel image 故默认软件打包，MCOP_INDEXER_K_FP4_ASM 可覆盖）；rope_quant_insert 的 584B/576B/512B 三布局与 num_warps=2/1 不一致；triton_pack_dcp_topk_candidates 的 tl.gather 行窗与 4KB/thread 私有内存约束；sglang dcp_peer_merge_maca.py 的四 rank 双缓冲 peer 合并、xcore1610 原生 barrier 与 MX_DSV4_DCP_PEER_MERGE 门控；并纠偏 triton_sglang_score_kernel.py 实为 Kimi-K3 AttnRes 而非 DSA 打分；status draft，无上机实测。 (`kernel/shared/optimizations/mcoplib-dsa-and-indexer-kv-quant-pipelines`, draft)
- [mcoplib 融合 MoE、INT8 quant-group GEMM 与 mHC 内核：MACA 实跑路径、Triton 参数与 SM90/C600-U 门控边界](mcoplib-fused-moe-quant-gemm-and-mhc-kernels.md) — mcoplib@39511c53 的融合 MoE（triton_fused_moe 的 sgl_fused_moe_kernel/GPTQ-AWQ、UPGRADE/FAST_F32_TO_BF16、SM90 swap_ab 与 TMA 门控）、INT8 quant-group GEMM+combine 与 reduce-sum（C600-U BLOCK 128x256x128/w8/s2、int8×int8→int32 dot、relaxed atomic_add combine）、silu_mul/swiglu FP8 e4m3 量化（UE8M0、MACA cucc 标量 ABI 规避）、MACA 精确路由（libdevice.add_rn、fp32 softmax lowering 规避、radix 禁用）与 fused_router_drop（bitonic topk+histogram）；mHC（Manifold-Constrained Hyper-Connections）pre/post：mcoplib/mcoplib/mhc.py→DeepGEMM tf32_hc_prenorm_gemm + mhc_pre_big_fuse，hidden 5120 n_splits=16 亚毫秒收益、4096/7168 的 TileLang/native 选择、__syncwarp(uint64_t(-1)) 64-lane 掩码与 C500/C600/C600UL AP 调参；显式区分真实 MACA 路径与 SM90/SM100 不可达 kernel；status draft，无上机复测。 (`kernel/shared/optimizations/mcoplib-fused-moe-quant-gemm-and-mhc-kernels`, draft)
- [mcoplib 融合 QKV Norm+RoPE+Quant+KV-Cache 写入：head/token-major 双 tile、wave-64 归约与模型族分派](mcoplib-fused-qkv-norm-rope-quant-kv-insert-kernels.md) — mcoplib@39511c53 原生 C++/CUDA attention-prepare 融合内核审计：fused_rmsnorm_rope_quant_reshape_and_cache 的 head-major（16 lane/head，256 线程）与 token-major（4 lane/head，128 线程，T>=4096 且 rope 对齐）双路径、NeoX 旋转的 shuffle/寄存器配对、bf16/fp8/int8 KV 量化与 V-cache 连续槽 16B/8B 打包（SMEM 18,144 B）；Gemma 零 SMEM in-place/no-pack 内核的 (1+w) 与 512 线程多 head；DeepSeekV4 64-lane 单 wave 交错 RoPE 与 16/64 活跃线程边界；GLM bf16 16-lane cg prepare；Indexer head_dim=256 LayerNorm-bias/RMS + 32 维旋转的 split/direct-QH4/vectorized-rope 切换；qk_rms_norm 的 TPH 4/8/16 自动阈值与环境变量；store_kv v8 纯寄存器 int8 量化拷贝；status draft，无上机复测。 (`kernel/shared/optimizations/mcoplib-fused-qkv-norm-rope-quant-kv-insert-kernels`, draft)
- [mcoplib hgemm_gptq / AWQ：16 KiB SMEM singular-even 双内核、Slot-2 反量化与 no-atomic 路由](mcoplib-hgemm-gptq-awq-slot2-and-noatomic.md) — mcoplib@39511c53 的 MACA 原生 W4/W8 权重反量化 GEMM：singular(PAD_SLICE_K=40) 与 even(DOUBLE_PAD_SLICE_K=72) 的 16 KiB 静态 SMEM 映射、CVT_B*TOF32 + pk_fma_f32 + 手工 RNE f32x2_cvt_bf16x2 的 Slot-2 VALU/MMA 竞争、gptq_prefer_no_atomic 精确阈值与 3-launch ~3.8us 开销、split-K FP32 atomic 相消 2^-13 偏差、PEUS=416 调度，以及休眠 AWQ 128x32x128 与 legacy AWQ 兼容入口；纠正 mcoplib/docs/hgemm_gptq_analysis.md 过时判据；status draft，无上机复测。 (`kernel/shared/optimizations/mcoplib-hgemm-gptq-awq-slot2-and-noatomic`, draft)
- [mcoplib 原生 MoE 路由、MXFP4 散射、Finalize 与 Gate 内核：无原子 gather、wave-64 top-k 与架构分派](mcoplib-native-moe-routing-mx4-finalize-and-gate-kernels.md) — mcoplib@39511c53 原生 C++/CUDA MoE 内核审计：MXFP4 32 元素/组 E8M0+E2M1 编码与 rankwave 64-lane rank 广播；moe_finalize_routing_v2 的 k<=4096 SMEM 索引缓存+预取/无原子行独占；moe_softmax_topk 的 64-lane/16-lane 子组/w4/w8 bitonic 自动分派与 MOE_STK_MODE；fused_moe_gate_opt/deepseek 的固定模板表、moe_type 与共享专家语义；router_bias_topk 的 64-lane fold_key bitonic；moe_step4/moe_swiglu_dq/moe_gather 的量化与 gather 路径；status draft，无上机复测。 (`kernel/shared/optimizations/mcoplib-native-moe-routing-mx4-finalize-and-gate-kernels`, draft)
- [MACA 上的 TileLang 与 Triton/Gluon DSL：mcoplib 的 PASS_CONFIGS、AP 分档、Split-KV 调度与 K Cache 量化](mcoplib-triton-and-tilelang-dsl-on-maca.md) — mcoplib@39511c53 的 TileLang/Triton/Gluon 算子深挖：mcExtDeviceGetAttribute ISA 查询（attrs 6/7→xcore1000/xcore1008，失败即关闭）；TileLang PASS_CONFIGS（TL_DISABLE_WARP_SPECIALIZED、TL_DISABLE_TMA_LOWER、TL_PTXAS_REGISTER_USAGE_LEVEL=10、TL_DISABLE_VECTORIZE_256）；MHC post/pre 的 28 vs 32 AP 分档与令牌阈值；fp8_paged_mqa_logits 的 8448 字节页布局（B=64,D=128,H=64）；sparse attention 的 72KiB stage2/128KiB smem 门控与 split 33/22/6/2/11 调度表；GLM FP8 K cache 量化/反量化的 C500/C600U 名称门控、Gluon 64-lane 布局、0x3B124925=1/448 倒数与 24576-32768 magic 舍入；block-score attention 的单一 autotune 配置与 gumbel 噪声偏移；status draft，无上机实测。 (`kernel/shared/optimizations/mcoplib-triton-and-tilelang-dsl-on-maca`, draft)
- [mcPytorch MACA 原生算子库：向量化 arity 分派、64-lane 归约、Softmax 特化与 TopK/Index 内核](mcpytorch-maca-native-elementwise-reduction-and-sorting.md) — 固定源码 mcPytorch@eda08b2f 的 aten/src/ATen/native/cuda/maca_kernels/ 39 个文件：LoopsUtils 波数/对齐工具与 CUDALoopsArity0/1/2 向量化分支、ReduceConfigMaca 的 split_warp/块高/CTA 分裂公式、PersistentSoftmax_maca 与 SoftMax.cuh 的 64-bit 掩码归约及 512/1024/dim49/dim32 特化、Welford LayerNorm/GroupNorm 分派、TensorTopK 两级排序、IndexKernelMaca/ScatterGatherKernel_maca 的 64-bit div/mod 与 shape 白名单；status draft，源码核验、未上机实测。 (`kernel/shared/optimizations/mcpytorch-maca-native-elementwise-reduction-and-sorting`, draft)
- [mcTlass MACA 原生实现：Builtin _vmov_cp_async、MultipleLdg arrive(64+3)、wave-64 swizzle 与 epilogue 审计](mctlass-maca-cp-async-swizzle-and-epilogue.md) — mcTlass@3d125cdd 的 MACA 适配全景：CacheOperation::Builtin 经 _vmov_cp_async(llvm.mxc.cp.async.global.to.shared) 绕过 MACA_CP_ASYNC_ACTIVATED=0 而 Always/Global 退化为同步拷贝；MmaMultistage 2-stage CpAsync 与 MultipleLdg（__builtin_mxc_load_global_async128 + arrive(64+3)）主循环、threadIdx.x/256 双半区与 frontHalfMma/laterHalfMma；TensorOpMultiplicand64 的 2-bit/1-bit XOR swizzle 与 64/kTileShapeContiguous wave-64 适配；epilogue 的 kWarpSize=64 线程图、shfl width=64 与 direct-store 64-stride 置换；显式审计 #if 0 关闭的 2:4 sparse 与仓库中不存在的 mctlass_ex 头文件；status draft，无上机复测。 (`kernel/shared/optimizations/mctlass-maca-cp-async-swizzle-and-epilogue`, draft)
- [mcTlass MACA MMA atoms、Split-K 与 Grouped GEMM（无 Stream-K）](mctlass-maca-mma-atoms-splitk-streamk-and-grouped-gemm.md) — mcTlass@3d125cdd 固定源码深挖：arch/mma_sm80.h 在 MACA 下的编译门控（__clang_maca_mma_functions.h、MCTLASS_ARCH_MMA_SM80_ENABLED）与 active builtin 清单（16×16×16 f16/bf16/i8、16×16×32 i8、16×16×8 tf32、16×16×4 f32/f64；16×8×16 bf16 是 #if 0 MCTLASS_NOT_IMPLEMENTED，16×8×16 half 的 FragmentA=8 但只传 to_macahalf4()）；WarpSize=64 与 universal/grouped 的 64*WarpCount 对比 splitk_parallel 的 32*WarpCount、/32、%32 不一致；MmaTensorOp 的 MACA M-first serpentine 与 A 半拆/B 全量 transform；split-K 三条路径（device::GemmSplitKParallel 双 kernel + ReduceSplitK fp32 workspace；GemmUniversal kGemmSplitKParallel 单 kernel 写 ElementC slice；GemmUniversal kGemm 串行 Semaphore，而 MACA 布局特化把 fetch/wait/release 注释掉却保留 set_k_partition）；grouped persistent visitor（kDeviceOnly 32 线程 warp 内前缀和/ballot+popc、kHostPrecompute 预取 workspace、threadblock_count 与 sufficient/maximum_active_blocks）；threadblock swizzle 公式与 104 AP 尾波方程；明确本仓无 Stream-K（无 gemm_universal_streamk.h、无 streamk 文本）、无 include/cute、arch.h 无 Sm90；status draft，无上机实测。 (`kernel/shared/optimizations/mctlass-maca-mma-atoms-splitk-streamk-and-grouped-gemm`, draft)
- [mcTlass 优化意图到模板旋钮的映射（public 2.20.2 核实版）](mctlass-optimization-map.md) — 把向量化、swizzle、tile、stage、流水线、epilogue、split-K、持久调度、占用率与 launch swizzle 意图映射到 mcTlass 模板参数/头文件位置；区分本地可核实的公开快照与仅旧 Wiki 记录的 SDK-only 路径。 (`kernel/shared/optimizations/mctlass-optimization-map`, stable)
- [MoE align 的 block 尺寸、barrier 与 sentinel 契约](moe-align-barrier-sentinel.md) — moe_align_block_size 把 per-token top-k 路由整理为 grouped GEMM 消费的排序 token 与 expert id；记录 prefix 发布 barrier、向量填充不能 ceil 越界、-1 路由不得计成 expert 0 及验证方法。 (`kernel/shared/optimizations/moe-align-barrier-sentinel`, stable)
- [NVIDIA B200 NVFP4 缩放与 SM100 Kernel 优化边界（6 篇历史笔记：分块指数、Gated DeltaNet、MoE padding、稀疏 MLA）](nvidia-b200-nvfp4-and-sm100-kernels.md) — 汇总 NVIDIA B200 / SM100 的 6 篇历史优化笔记：四类低精度矩阵负载与理想耗时口径、NVFP4 E2M1 半字节/16 项共享缩放与 E4M3 变体边界、FlashAttention 分块指数修正、Gated DeltaNet 仿射分段合成、小 M 专家分组与门控融合、稀疏 MLA 索引与掩码；全部为 reference_only 历史参考并附离线手算核对。 (`kernel/shared/optimizations/nvidia-b200-nvfp4-and-sm100-kernels`, draft)
- [NVIDIA Hopper H100 / H200 Kernel 优化记录（5 篇历史笔记：小 M 末波、decode AllReduce、依赖重叠、FP8 GEMM、FlashMLA split-KV）](nvidia-hopper-h100-h200-kernels.md) — 汇总 NVIDIA Hopper H100/H200 的 5 篇历史优化笔记：H100 小矩阵分组乘末波估算、小消息 decode AllReduce 阈值与回退、程序化依赖与通信重叠、Hopper FP8 分块乘尺度搬运、H200 FlashMLA 稀疏解码 split-KV 与有效页数/头数；全部为 reference_only 历史参考并附离线手算核对。 (`kernel/shared/optimizations/nvidia-hopper-h100-h200-kernels`, draft)
- [C500 占用率调优](occupancy-tuning.md) — 占用率是资源适配问题而非越高越好；记录 C500 的 MTREG/STREG 估算公式、硬件包络、实用步骤与四个常见错误结论，C550 仅家族继承。 (`kernel/shared/optimizations/occupancy-tuning`, stable)
- [Persistent kernel 与 tile 调度](persistent-kernels.md) — C500 有 104 AP，tile 数非 104 倍数或成本不均时产生尾部；persistent kernel 启动固定 resident grid 从调度器拉取 work，记录 wave 算术、调度形态、occupancy/deadlock 约束与失败案例。 (`kernel/shared/optimizations/persistent-kernels`, stable)
- [Ping-pong 与 warp 特化调度：概念、MACA 原语与边界](ping-pong-scheduling.md) — Ping-pong 调度概念与 warp 角色划分的机制说明，列出 mcoplib/mcTlass 中实际 arrive/barrier 原语与同步门控；固定材料无可验证 MACA ping-pong 实现或加速，本卡仅作概念/原语与设计边界参考。 (`kernel/shared/optimizations/ping-pong-scheduling`, stable)
- [PPL int8 打包逐元素量化模式：8×/16×int8 向量化、zero_point 特化与 MACA builtin](ppl-int8-packed-elementwise-patterns.md) — 源仓补充：PPL 激活/Reformat/Arithmetic 页的 uint64 一次读写 8×int8（float 用 float4）模式、GELU float4 读 16×int8、_int82float/_float2int8 公式与 clamp、zero_point==0 特化（源称 ~6x）、Swish 的 __builtin_expf/__builtin_mxc_rcpf（源称 ~50%/误差 ~1e-8）、LeakyReLU 主/尾块、Host scale/DivModFast 预计算；均为文档陈述、无产物。 (`kernel/shared/optimizations/ppl-int8-packed-elementwise-patterns`, stable)
- [PPL/Torch 线程粗化：thread_capacity 字节阶梯、channel 维粗化与 VPT 跨行/归约语义](ppl-thread-coarsening-patterns.md) — 源仓补充：Concat thread_capacity={1,8,16}/sizeof(T)（opt_16 每线程 16 B）与 Host 对齐选档；Swish 每线程 16 int8=2×uint64；Resize blockChannel=blockDim.x<<4（16 channel/thread）与 8/4 channel 变体及 occupancy 权衡；Softmax VPT 是每线程 VPT 条独立 outer_row（非 reduction 维粗化），LayerNorm VPT 是每线程 VPT 元素/归约维并行；Reduce 数据量≥32M 用 ELEMENT_PER_THREAD=16；Torch IndexKernel nv=nt*vt 与 idx+=nt；全部文档陈述无测量。 (`kernel/shared/optimizations/ppl-thread-coarsening-patterns`, stable)
- [PPU-ZW810E 算子历史优化笔记（MLA YaRN RoPE Q / Relative Position Encoding / Indices to Multihot）](ppu-zw810e-operator-notes.md) — 整理 PPU-ZW810E（平头哥 T-Head）3 个算子的 reference_only 历史参考/候选对照：mla_yarn_rope_q（30/30 正确，几何平均 16.10×/15.96×，大形状 546.8→412.1 μs）、relative_position_encoding（几何平均 8.66×/8.51×）、indices_to_multihot（几何平均 12.59×/13.36×，last 重复语义）；保留设备标识冲突（BI-V150/ZW810E 同现）、unknown 版本与未在当前目标验收边界。 (`kernel/shared/optimizations/ppu-zw810e-operator-notes`, draft)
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
