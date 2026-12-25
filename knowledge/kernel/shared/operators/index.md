# 算子参考

<!-- BEGIN MANAGED NAVIGATION -->
本页按算子族汇总 MACA 上的算子契约、实现变体与证据边界；查找具体算子时按主题进入。

> 状态（含子目录）：稳定版（stable）20 张 · 草稿（draft）12 张 · 已废弃（deprecated）0 张。

## 主题导航

### 矩阵乘、MoE 与 mcTlass 集成

#### 稳定版（stable）
- [Dense GEMM (BF16/FP8)](dense-gemm.md)
- [Grouped GEMM 与 masked grouped GEMM（MACA）](grouped-gemm.md)
- [MoE gating, routing, activation and expert GEMM on MACA](moe.md)
- [mcTlass consumer integration and reachability](mctlass-integration.md)

### 注意力与 KV Cache

#### 稳定版（stable）
- [FlashAttention-2 forward and backward on MACA](flash-attention.md)
- [FlashMLA and MLA decode on MACA](flashmla.md)
- [Paged attention (decode and prefill) on MACA](paged-attention.md)
- [Linear attention (DeltaNet, GDN, KDA, GLA) on MACA](linear-attention.md)
- [KV-cache write, reshape and FP8 layout on MACA](kv-cache.md)

### 归一化、激活与位置编码

#### 稳定版（stable）
- [Gated activations (SiLU/SwiGLU/GELU)](activation.md)
- [Streaming elementwise ops: add, bias add and dropout](elementwise.md)
- [LayerNorm and fused LayerNorm on MACA](layernorm.md)
- [RMSNorm 与 fused-add RMSNorm（MACA）](rmsnorm.md)
- [Rotary Position Embedding (RoPE) on MACA](rope.md)

### 量化、采样与归约扫描

#### 稳定版（stable）
- [Quantization and low-precision GEMM on MACA](quantization.md)
- [Sampling and top-k selection on MACA](sampling.md)
- [Cumulative scan (cumsum/cumprod) on TileOPs-MACA](reduction-scan.md)

### 数据重排、收集与卷积小算子

#### 稳定版（stable）
- [Row gather and standalone scatter-add](gather-scatter.md)
- [Standalone tiled 2D transpose](transpose.md)
- [Standalone direct Conv2d stencil](stencil-conv.md)

### MACA 专项算子深挖（Sampling / Sparse，draft）

#### 草稿（draft）
- [MACA 采样与投机拒绝内核：McFlashInfer sampling.cuh、mcoplib Gumbel 与框架补丁边界](mcflashinfer-sampling-and-rejection-kernels.md)
- [mcSparse wave-64 SIMT 稀疏算子：CSR/COO/ELL SpMV、SpMM 与分桶哈希 SpGEMM](mcsparse-wave64-simt-spmm-spmv-spgemm.md)

### MACA 专项算子深挖（Sampling / Sparse / FlashInfer / mcoplib / mcPytorch，draft）

#### 草稿（draft）
- [McFlashInfer GEMM 门控：bmm_fp8、SegmentGEMM 与 LoRA/BGMV 空壳](mcflashinfer-gemm-bmm-fp8-and-lora-kernels.md)
- [McFlashInfer 原语：RMSNorm、Activation、PackBits、FastDiv、RoPE 与 Paged KV](mcflashinfer-norm-rope-activation-and-page-primitives.md)
- [mcoplib TopK 直方图、HiSparse 热缓存与 NVFP4 DS MLA KV Cache：四区间选择、稳定 tie 与 MACA 可达性](mcoplib-topk-histogram-hisparse-and-nvfp4-mla-cache.md)
- [mcSparse 三角求解、ILU0/IC0 预条件与格式转换：wave-64 SIMT、哈希表与 spin-wait 依赖](mcsparse-triangular-solve-precond-and-format-conversions.md)
- [mcPytorch MACA 原生算子族：池化/上采样、cdist wave 分派、Philox Dropout、Indexing 反向与 BatchNorm NHWC opt](mcpytorch-maca-pooling-upsample-distance-dropout-and-indexing.md)

### C550 GDN 预填充与紧致网格契约（draft）

#### 草稿（draft）
- [C550 GDN Prefill 融合预处理与紧凑 Ragged Grid 合约：conv4 BF16 RNE、pad_slot_id 语义与 QSL 扫描](c550-gdn-prefill-fused-preproc-and-compact-grid.md)

### 线性注意力、状态空间、嵌入与通信算子

#### 草稿（draft）
- [causal_conv1d 与 Mamba2 SSD 算子契约：状态布局、pad slot、chunk 流水与数值不变量](causal-conv1d-and-mamba-ssd.md)
- [solve_tril 与 KDA/GDN chunk 递推算子契约：前向代入、块合并、门控 cumsum 与数值累积边界](chunk-solve-tril-and-kda-recurrence.md)
- [vocab_parallel_embedding、Embedding 反向与 CrossEntropy/NLL/在线 LSE 算子契约](embedding-vocab-and-loss-ops.md)
- [custom allreduce、MoE All-to-All 与 mccl-nccl 通信契约：P2P IPC、DeepEP 与载荷分界](custom-allreduce-and-moe-alltoall.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [Gated activations (SiLU/SwiGLU/GELU)](activation.md) — MACA 门控激活（SiLU/SwiGLU/GELU）：跨 mcoplib/TileOPs/TileKernels/McFlashInfer/mcTlass/flashattn 的 22 个实现变体、融合量化与 clamp 语义差异、失败/孤儿路径与验证边界。 (`kernel/shared/operators/activation`, stable)
- [C550 GDN Prefill 融合预处理与紧凑 Ragged Grid 合约：conv4 BF16 RNE、pad_slot_id 语义与 QSL 扫描](c550-gdn-prefill-fused-preproc-and-compact-grid.md) — GDN prefill 融合预处理（conv4+SiLU+QKV split+q/k L2Norm）的数值/布局合约与紧凑 ragged grid：逐积 BF16 RNE、_silu_fast 3 次 Newton、conv_states [slots,4096,3]、stride 6144/6176 与 16B 对齐、pad_slot_id=0 静默跳过 seq 0 quirk、QSL 扫描消融（1.1795/1.1204x）与 full30 1.0170x；sglang/mcoplib 公开源码核对，draft。 (`kernel/shared/operators/c550-gdn-prefill-fused-preproc-and-compact-grid`, draft)
- [causal_conv1d 与 Mamba2 SSD 算子契约：状态布局、pad slot、chunk 流水与数值不变量](causal-conv1d-and-mamba-ssd.md) — 覆盖 mcoplib/SGLang Triton causal_conv1d、SGLang JIT causal_conv1d、Mamba2 SSD 五步流水（chunk cumsum、chunk_state、state_passing、bmm、chunk_scan）与 mamba_ssm 解码 selective_scan 的布局、状态、pad_slot、连续批处理与数值契约。 (`kernel/shared/operators/causal-conv1d-and-mamba-ssd`, draft)
- [solve_tril 与 KDA/GDN chunk 递推算子契约：前向代入、块合并、门控 cumsum 与数值累积边界](chunk-solve-tril-and-kda-recurrence.md) — 覆盖 mcoplib/SGLang/vLLM-metax 中 solve_tril 与 KDA/GDN chunk 递推的源码级契约：对角块前向代入、块合并求 (I+A)^-1、融合 kkt+solve_tril、gate softplus 与 chunk cumsum、chunk delta h 状态布局、sub-chunk 并行与 decay 拆分、fused recurrent forward/update，以及 chunk_size/BC 约束与精度边界。 (`kernel/shared/operators/chunk-solve-tril-and-kda-recurrence`, draft)
- [custom allreduce、MoE All-to-All 与 mccl-nccl 通信契约：P2P IPC、DeepEP 与载荷分界](custom-allreduce-and-moe-alltoall.md) — 覆盖 vLLM-metax custom_all_reduce/all_gather_reduce_scatter、Maca AG-RS / DeepEP HT/LL All-to-All、DeepEP normal 与 low-latency dispatch/combine、mccl-nccl P2P IPC 与 MetaxLink 拓扑、collective 算法协议时间模型，以及 mcoplib row-reduction 命名边界的源码级契约。 (`kernel/shared/operators/custom-allreduce-and-moe-alltoall`, draft)
- [Dense GEMM (BF16/FP8)](dense-gemm.md) — MACA 密集 GEMM（BF16/FP8）：row-major BF16 契约、TileOPs MACA-first GEMM 与 8 个跨仓变体、mcTlass Base 空实现陷阱、C500 历史吞吐边界；未测性能不推断。 (`kernel/shared/operators/dense-gemm`, stable)
- [Streaming elementwise ops: add, bias add and dropout](elementwise.md) — 流式 elementwise（add、bias add、dropout）：两个契约与三个变体的边界、broadcast/out= 缺失、dropout p>0 拒绝与 bias 忽略、以及性能历史记录范围。 (`kernel/shared/operators/elementwise`, stable)
- [vocab_parallel_embedding、Embedding 反向与 CrossEntropy/NLL/在线 LSE 算子契约](embedding-vocab-and-loss-ops.md) — 覆盖 mcoplib/SGLang 的 vocab-parallel embedding 融合查找、mcPytorch Embedding/EmbeddingBag 反向的确定性 scatter 与 FP32 累加、CrossEntropy 与 NLLLoss 的 log_softmax+weighted 组合契约、softmax/在线 log-sum-exp 稳定合并，以及 DCP LSE reduce 与 fused_router_drop 的损失融合边界。 (`kernel/shared/operators/embedding-vocab-and-loss-ops`, draft)
- [FlashAttention-2 forward and backward on MACA](flash-attention.md) — MACA FlashAttention-2 前向/反向：xcore1000/xcore1500 内核与 split-KV 变体、缺测试、compile-time arch 选择、McFlashInfer prefill 边界；6 个变体中 flashattn 源本地缺失。 (`kernel/shared/operators/flash-attention`, stable)
- [FlashMLA and MLA decode on MACA](flashmla.md) — MACA FlashMLA 与 MLA decode：xcore1000/xcore1500 dense、sparse decode/prefill、mcoplib fused MLA pre/post 与 McFlashInfer MLA 六个变体；shape/tile 约束、partial 测试与本地源码可用性边界。 (`kernel/shared/operators/flashmla`, stable)
- [Row gather and standalone scatter-add](gather-scatter.md) — 行 gather 与独立 scatter-add：row-major FP32/int32 索引/允许重复索引的契约、原子序不确定性、共享内存合并/热行归约策略与 C500 固定 artifact 证据边界。 (`kernel/shared/operators/gather-scatter`, stable)
- [Grouped GEMM 与 masked grouped GEMM（MACA）](grouped-gemm.md) — MACA grouped GEMM 与 masked grouped GEMM：contiguous/masked 两个契约、7 个跨仓变体（mcoplib/mctlass/TileOPs/McFlashInfer）、空组/掩码/未构建边界与本地变体哈希核对。 (`kernel/shared/operators/grouped-gemm`, stable)
- [KV-cache write, reshape and FP8 layout on MACA](kv-cache.md) — MACA KV-cache 写入、reshape 与 FP8 layout：13 个跨 mcoplib/flashattn/McFlashInfer/TileOPs 变体、NHD/HND/MLA/656B fp8_ds layout、E5M2 错编码与静默失败点、rejection 条件与验证边界。 (`kernel/shared/operators/kv-cache`, stable)
- [LayerNorm and fused LayerNorm on MACA](layernorm.md) — MACA LayerNorm 与 fused LayerNorm：5 个契约、7 个变体（TileOPs fragment/warp-row/fused-add/Ada、flashattn csrc、mcoplib indexer-K）、mcoplib 名称陷阱与未构建/未测试边界。 (`kernel/shared/operators/layernorm`, stable)
- [Linear attention (DeltaNet, GDN, KDA, GLA) on MACA](linear-attention.md) — MACA 线性注意力（DeltaNet/GDN/KDA/GLA）：8 个跨 mcoplib/TileOPs 变体、C500/xcore1000 专用镜像、orphan MACA 文件、KDA CUDA 路径与验证边界。 (`kernel/shared/operators/linear-attention`, stable)
- [McFlashInfer GEMM 门控：bmm_fp8、SegmentGEMM 与 LoRA/BGMV 空壳](mcflashinfer-gemm-bmm-fp8-and-lora-kernels.md) — McFlashInfer@4d23f89f 固定源码深挖：bmm_fp8 是 cuBLASLt 包装而非 MACA kernel（compute 32F/scale 32F/TRANSA=T/TRANSB=N/FAST_ACCUM=1，拒绝 e5m2×e5m2，32 MiB 缓存 workspace，Python 导出被注释、AOT 不编 gemm 模块、JIT 缺 FLASHINFER_ENABLE_FP8_E4M3/E5M2）；SegmentGEMMWrapper 的 auto 后端只按 major==9 选 sm90 否则 sm80，C500 走 Python torch.mm 循环而非 mctlass cutlass_segment_gemm；mctlass CutlassSegmentGEMMRun 的 DefaultGemmGrouped 128×128×32/warp 64×64×32/instr 16×8×16、threadblock_count=4 硬编码、smem>=147968 才 4-stage（C500 64 KiB 与 C600-U 128 KB 都落 2-stage）；group_gemm_sm90 的 cc>=9 门禁与 cutlass:: 命名空间在 vendored mctlass 中不存在（473 文件仅 namespace mctlass，0 个 namespace cutlass），sm90a_nvcc_flags 与 MACA --offload-arch 并列；group_gemm_lora.cuh 与 group_gemv.cuh 只有 TODO，无 SGMV/BGMV 实现；status draft，无上机实测。 (`kernel/shared/operators/mcflashinfer-gemm-bmm-fp8-and-lora-kernels`, draft)
- [McFlashInfer 原语：RMSNorm、Activation、PackBits、FastDiv、RoPE 与 Paged KV](mcflashinfer-norm-rope-activation-and-page-primitives.md) — McFlashInfer@4d23f89f 固定源码深挖：norm.cuh 的 RMSNorm/FusedAddRMSNorm/Gemma（warp_size=32、block=(32,num_warps)、math::shfl_xor_sync 64-bit mask、vec_size=gcd(16/sizeof(T),d)、FusedAdd smem=(ceil_div(num_warps,4)*4+d)*4B、enable_pdl 未用）；activation.cuh 的 act_and_mul（1 CTA/token、vec_size=16/sizeof(T)、16B 对齐检查、silu __expf/gelu erf/gelu_tanh tanh）；quantization.cuh 的 PackBits/SegmentPackBits（CUB BlockLoad<bool,256,8>、big/little 位序、int64 start_offset vs uint32 循环、segment 缺 status 检查、indptr 强转 int32）；fastdiv __umulhi 与 math.cuh 包装（ptx_rcp 实为 1.f/x、shfl 64-bit mask）；pos_enc.cuh 半拆分/交错 RoPE、cos_sin cache 头并行 vs token 并行、Llama3.1 频域平滑与 reuse_half；paged_kv_t HND/NHD、AppendPagedKVCacheDecode/Kernel、BlockSparseIndices 转换与 paged_kv_mla_t 强制 ckv=512/kpe=64/vec_size=2；status draft，无上机实测。 (`kernel/shared/operators/mcflashinfer-norm-rope-activation-and-page-primitives`, draft)
- [MACA 采样与投机拒绝内核：McFlashInfer sampling.cuh、mcoplib Gumbel 与框架补丁边界](mcflashinfer-sampling-and-rejection-kernels.md) — MACA 采样算子深挖：McFlashInfer@4d23f89f 的 sampling.cuh 内核矩阵（SamplingFromProb/TopK/TopP/MinP/TopKTopP、TopPRenorm/TopKRenorm/TopKMask、ChainSpeculativeSampling），wave-64 假设的 DeterministicInclusiveSum（BLOCK_THREADS/64 与 %64==63）与 atomicMin 采样、pivot 逐轮收紧与 Pair{value,count} 二分；明确 sampling.cuh 不含 softmax（消费已归一化 probs）；mcoplib@39511c53 的 triton_gumbel_sample.py（CU≥64 wide profile、compute-bound 1024 分块 vs split、draft noise salt、strict >/最小 token 平局）；vLLM-metax 的 gumbel_sample 与 rejection_sample 补丁（MACA resample block 512、四处 clamp）；SGLang temperature_softmax 分块 Triton 与 renorm 回退，以及哪些路径未做 MACA 适配；status draft，无上机实测。 (`kernel/shared/operators/mcflashinfer-sampling-and-rejection-kernels`, draft)
- [mcoplib TopK 直方图、HiSparse 热缓存与 NVFP4 DS MLA KV Cache：四区间选择、稳定 tie 与 MACA 可达性](mcoplib-topk-histogram-hisparse-and-nvfp4-mla-cache.md) — mcoplib@39511c53 选择与 KV 算子契约审计：persistent_topk 四区间（trivial、≤8192 2048-bin half、≤32768 256-bin+4 轮、>32768 多 CTA）、FilteredTopK（12-bit 4096-bin 寄存器直方图/5K 双缓冲）、sampled_topk（4096 采样、8192 容量、144KiB 门槛）、region_topk_ids 四模式与 MACA 64-lane ballot、HiSparse hash/LRU 与 gather、nvfp4_ds_mla 352 B 布局与 SM100 门控、paged/merge/dcp_stable_topk 的 lane 边界；status draft。 (`kernel/shared/operators/mcoplib-topk-histogram-hisparse-and-nvfp4-mla-cache`, draft)
- [mcPytorch MACA 原生算子族：池化/上采样、cdist wave 分派、Philox Dropout、Indexing 反向与 BatchNorm NHWC opt](mcpytorch-maca-pooling-upsample-distance-dropout-and-indexing.md) — mcPytorch@eda08b2f 固定源码下 aten/src/ATen/native/cuda/maca_kernels 的十类原生 MACA 内核：AveragePool2d 反向向量化帧核（kH==dH、pad=0、vt<=8、h_t<=8、block=64）、DilatedMaxPool2d NHWC opt（nInputPlane<=512、单线程一通道、#else static_assert(0) 仅 MACA 编译）、UpSampleBicubic2d/Trilinear3d 的 float/ChannelsLast 快路径（channels%64==0、块 512）、cdist_forward_wave_opt 的 m<=256 与 r_size 二维 vec/swarp/line_perwarp 分派表、DistributionTemplates_opt 的 numel>=16384 与 numel<1M 两段 grid 策略、fused_dropout_kernel_vec_maca 的 VEC=8 与 __CUDA_ARCH__ 仅 NVIDIA 绑界、indexing_backward_kernel_opt/opt1 的 sliceSize/num_indices 阈值与 __half2/__nv_bfloat162 原子加、batch_norm_backward_kernel_opt0/opt1 的 sizes[1]==256 与 semaphore 末块归约；status draft，未编译、未上机。 (`kernel/shared/operators/mcpytorch-maca-pooling-upsample-distance-dropout-and-indexing`, draft)
- [mcSparse 三角求解、ILU0/IC0 预条件与格式转换：wave-64 SIMT、哈希表与 spin-wait 依赖](mcsparse-triangular-solve-precond-and-format-conversions.md) — 固定源码 mcSparse@d4639412 的三角求解与稀疏格式转换审计：__MACA__ 下 WARP_SIZE=64；CSR SpSV 的 depth-sort 分析仅生成 row_map、solve 用 done_buffer spin-wait 且无 level schedule；CSR SpSM 1 行×256 RHS、BSR SpSV 共享/全局双路径、BSR SpSM 8 列/块；ILU0/IC0 与 BSR 版本在 max_row_nnz 256..4096 时走共享哈希表、否则二分查找，CSR ILU0 boost 为空实现且 zero_pivot 未回写；csr2csc/csr2gebsr/dense2csx/csr2ell 的边界与缺陷；status draft，仅源码核验、未上机。 (`kernel/shared/operators/mcsparse-triangular-solve-precond-and-format-conversions`, draft)
- [mcSparse wave-64 SIMT 稀疏算子：CSR/COO/ELL SpMV、SpMM 与分桶哈希 SpGEMM](mcsparse-wave64-simt-spmm-spmv-spgemm.md) — mcSparse@d4639412 的 MACA 实现审计：mcSparse/mcsparse/src/include/mcsp_config.h 在 __MACA__ 下把 WARP_SIZE 设为 64；CSR scalar/vector、ELL scalar/vector、COO flat carry-merge 的 SpMV 路由（阈值 avg_nnz>2、ell_k<WARP_SIZE/2）；CSR NN/NT/batched SpMM 的 1 行×8 列 CTA 几何与 warpReduceSum/共享内存树归约；SpGEMM 的 8 个 row_nnz/expand-size 桶、radix sort 分组与 32..8192 哈希表 SMEM；csr2ell 等格式转换；实证 mcSparse 是纯 SIMT wave-64（无 Tensor Core、无 2:4 稀疏 MMA）；status draft，无上机复测。 (`kernel/shared/operators/mcsparse-wave64-simt-spmm-spmv-spgemm`, draft)
- [mcTlass consumer integration and reachability](mctlass-integration.md) — mcTlass 消费者集成与可达性：mcoplib/vLLM-MetaX/McFlashInfer/SGLang 的调用点、构建/移除状态、vendored 树谱系与 3 个集成变体；区分 source-only、binary runtime 与不可编译路径。 (`kernel/shared/operators/mctlass-integration`, stable)
- [MoE gating, routing, activation and expert GEMM on MACA](moe.md) — MACA MoE gating、routing、activation 与 expert GEMM：8 个 mcoplib/TileOPs/TileKernels 变体、DeepSeek/SGLang gate topk 硬约束、softmax-topk FP32、W4A16 未构建、orphan MACA 路径与 consumer 边界。 (`kernel/shared/operators/moe`, stable)
- [Paged attention (decode and prefill) on MACA](paged-attention.md) — MACA paged attention（decode/prefill）：5 个 mcoplib/McFlashInfer/TileOPs 变体、头维度/block_size/page_size 支持集合、v1/v2 绑定未测、McFlashInfer 测试未接线与 C550 FP8 KV 排除边界。 (`kernel/shared/operators/paged-attention`, stable)
- [Quantization and low-precision GEMM on MACA](quantization.md) — MACA 量化与低精度 GEMM：7 个 mcoplib/TileOPs 变体（GPTQ Marlin/QGEMM、AWQ、FP8/INT8 per-token、TileOPs W4A16/W4A8）、构建开关/测试缺口、SM90-only 路径与 vLLM mctlassEx consumer 边界。 (`kernel/shared/operators/quantization`, stable)
- [Cumulative scan (cumsum/cumprod) on TileOPs-MACA](reduction-scan.md) — TileOPs-MACA 累积 scan（cumsum/cumprod）：3 个契约、2 个变体（segmented C500 失败/deprecated 与 pre-segment baseline）、多段扫描在 C500 的差分失败、单段范围限制与验证边界。 (`kernel/shared/operators/reduction-scan`, stable)
- [RMSNorm 与 fused-add RMSNorm（MACA）](rmsnorm.md) — MACA RMSNorm 与 fused-add RMSNorm：4 个契约、5 个变体；包含 2026-12-18 C500 安装 mcoplib 0.4.13+g7419a0a 的 BF16 观测，并与 pinned 变体源码分离。 (`kernel/shared/operators/rmsnorm`, stable)
- [Rotary Position Embedding (RoPE) on MACA](rope.md) — MACA RoPE：NeoX/interleaved 公式、4 个变体、fused/vLLM/default 入口差异与陷阱；新增 2026-12-18 C500 安装 mcoplib 0.4.13+g7419a0a 的 rotary_embedding BF16 实测链接，严格区分安装二进制与 pinned 变体。 (`kernel/shared/operators/rope`, stable)
- [Sampling and top-k selection on MACA](sampling.md) — MACA 采样与 top-k 选择：5 个 mcoplib/McFlashInfer/TileOPs 变体、gumbel/persistent-topk/sampler 契约；新增 2026-12-18 C500 安装 SGLang 的 SamplingParams CPU 与 renorm op 实测链接，分离安装二进制与源码变体。 (`kernel/shared/operators/sampling`, stable)
- [Standalone direct Conv2d stencil](stencil-conv.md) — 独立 direct Conv2d stencil：NCHW FP32 3x3、stride=1/dilation=1/groups=1/padding=1、必需 bias 的契约，shared tile + one-cell halo、barrier/边界检查策略与 C500 历史模板证据边界。 (`kernel/shared/operators/stencil-conv`, stable)
- [Standalone tiled 2D transpose](transpose.md) — 独立 tiled 2D transpose：row-major、BF16、rank2、非原位输出契约，shared tile 同步/交换索引与 bank-conflict 避免、partial tile guard、矩形 stride 与 1-row/1-col 边界，以及旧 Wiki Round-6 位精确记录边界。 (`kernel/shared/operators/transpose`, stable)
<!-- END GENERATED INDEX -->
