# 算子参考

<!-- BEGIN MANAGED NAVIGATION -->
本页按算子族汇总 MACA 上的算子契约、实现变体与证据边界；查找具体算子时按主题进入。

> 状态（含子目录）：稳定版（stable）20 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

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
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [Gated activations (SiLU/SwiGLU/GELU)](activation.md) — MACA 门控激活（SiLU/SwiGLU/GELU）：跨 mcoplib/TileOPs/TileKernels/McFlashInfer/mcTlass/flashattn 的 22 个实现变体、融合量化与 clamp 语义差异、失败/孤儿路径与验证边界。 (`kernel/shared/operators/activation`, stable)
- [Dense GEMM (BF16/FP8)](dense-gemm.md) — MACA 密集 GEMM（BF16/FP8）：row-major BF16 契约、TileOPs MACA-first GEMM 与 8 个跨仓变体、mcTlass Base 空实现陷阱、C500 历史吞吐边界；未测性能不推断。 (`kernel/shared/operators/dense-gemm`, stable)
- [Streaming elementwise ops: add, bias add and dropout](elementwise.md) — 流式 elementwise（add、bias add、dropout）：两个契约与三个变体的边界、broadcast/out= 缺失、dropout p>0 拒绝与 bias 忽略、以及性能历史记录范围。 (`kernel/shared/operators/elementwise`, stable)
- [FlashAttention-2 forward and backward on MACA](flash-attention.md) — MACA FlashAttention-2 前向/反向：xcore1000/xcore1500 内核与 split-KV 变体、缺测试、compile-time arch 选择、McFlashInfer prefill 边界；6 个变体中 flashattn 源本地缺失。 (`kernel/shared/operators/flash-attention`, stable)
- [FlashMLA and MLA decode on MACA](flashmla.md) — MACA FlashMLA 与 MLA decode：xcore1000/xcore1500 dense、sparse decode/prefill、mcoplib fused MLA pre/post 与 McFlashInfer MLA 六个变体；shape/tile 约束、partial 测试与本地源码可用性边界。 (`kernel/shared/operators/flashmla`, stable)
- [Row gather and standalone scatter-add](gather-scatter.md) — 行 gather 与独立 scatter-add：row-major FP32/int32 索引/允许重复索引的契约、原子序不确定性、共享内存合并/热行归约策略与 C500 固定 artifact 证据边界。 (`kernel/shared/operators/gather-scatter`, stable)
- [Grouped GEMM 与 masked grouped GEMM（MACA）](grouped-gemm.md) — MACA grouped GEMM 与 masked grouped GEMM：contiguous/masked 两个契约、7 个跨仓变体（mcoplib/mctlass/TileOPs/McFlashInfer）、空组/掩码/未构建边界与本地变体哈希核对。 (`kernel/shared/operators/grouped-gemm`, stable)
- [KV-cache write, reshape and FP8 layout on MACA](kv-cache.md) — MACA KV-cache 写入、reshape 与 FP8 layout：13 个跨 mcoplib/flashattn/McFlashInfer/TileOPs 变体、NHD/HND/MLA/656B fp8_ds layout、E5M2 错编码与静默失败点、rejection 条件与验证边界。 (`kernel/shared/operators/kv-cache`, stable)
- [LayerNorm and fused LayerNorm on MACA](layernorm.md) — MACA LayerNorm 与 fused LayerNorm：5 个契约、7 个变体（TileOPs fragment/warp-row/fused-add/Ada、flashattn csrc、mcoplib indexer-K）、mcoplib 名称陷阱与未构建/未测试边界。 (`kernel/shared/operators/layernorm`, stable)
- [Linear attention (DeltaNet, GDN, KDA, GLA) on MACA](linear-attention.md) — MACA 线性注意力（DeltaNet/GDN/KDA/GLA）：8 个跨 mcoplib/TileOPs 变体、C500/xcore1000 专用镜像、orphan MACA 文件、KDA CUDA 路径与验证边界。 (`kernel/shared/operators/linear-attention`, stable)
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
