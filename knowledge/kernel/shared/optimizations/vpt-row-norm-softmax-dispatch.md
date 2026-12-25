---
type: Optimization
title: 行归一化与 Softmax：VPT 线程粗化、Block 双规约与多版本/多维度 Host 分发
description: 汇总 PPL/Torch 实现策略：LayerNorm/FusedAddLayerNorm 用 VPT 展开 + BlockDoubleReduceSum/双输出融合避免中间写回；Torch LayerNorm 按 N 选 fp_256/discard/wave1/pass1/general；Softmax 三步法+VPT+Warp Shuffle，Persistent Softmax 按 dim=32/49/64/128 特化并使用不均匀 lane 负载（49=17×2+15×1，64-lane×2 batch）。
tags:
- task.optimization
- topic.performance
- topic.operators
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: ppl-normalization
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L9-L165
- key: ppl-softmax
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L17-L133
- key: torch-norm-softmax
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L9-L125
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- vpt-row-norm-softmax-dispatch
- PPL LayerNorm VPT
- Torch LayerNorm dispatch
- Persistent Softmax dim 49
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: ppl-layernorm-vpt-and-double-reduce
  kind: doc
  section: PPL LayerNorm / FusedAddLayerNorm：VPT 与 Block 双规约
  scope:
    platforms:
    - c500
  evidence:
  - ppl-normalization
  locator: metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L9-L165
  note: LayernormForward_fp16_Mutiples_VPT（normalization:20-52）中每线程以 VPT 展开：idx = normalize_shape*blockIdx.x + threadIdx.x*VPT，输入装 inputLocal[VPT]，用 float2 loc 累加 sum(x) 与 sum(x²)，调用 BlockDoubleReduceSum<float>(loc.x, loc.y) 一次规约两个量；mu = loc.x * (1/normalize_shape)，rsigma = rsqrt(loc.y * r_norm - mu*mu + eps)，再对 VPT 个元素应用 gamma/beta 写出。FusedAddLayerNorm（15 kernels）把 Add+LayerNorm 融合成双输出（normalized + residual），输入两路在寄存器内相加，避免把 input_0+input_1 中间结果写回全局内存（:64-94）；变体含 double_output_multiple_VPT、double_output_broadcast_multiple_VPT 与 fp16 系列；GroupNorm/InstanceNorm 支持融合 ReLU/Swish（:98-118）。均为文档陈述与内联片段，无 .cuh 源码/实测。
- id: ppl-softmax-three-step-vpt-warp
  kind: doc
  section: PPL Softmax：三步法、VPT 与 Warp Shuffle
  scope:
    platforms:
    - c500
  evidence:
  - ppl-softmax
  locator: metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L17-L133
  note: PPL Softmax 7 kernels 的核心是三步法：先求每行 max，再算 exp(x-max) 并求和，最后除以 sum 写回（softmax:17-63）。SoftmaxThreadImpl_opt 使用 float2 输入输出、VPT 线程粗化：每线程维护 max_val_t[VPT]/sum_val_t[VPT] 以及 val[VPT*reduce_size]，外层 j<VPT 代表 VPT 条独立 outer_line，内层 i<reduce_size 按 outer_stride 步进；代码中 outer_line = tid % outer_stride、outer_batch = tid / outer_stride（此处仍是普通除模，非 DivModFast）（:24-43）。源片段 :40 的 `copy_convert<VPT, T, compute_t>(&input[index], &val[i * VPT])` 写入的是 VPT 元素块基址（`val` 声明为 `VPT*reduce_size`）；补 `+j` 会越界，真实异常是它被放在 `j` 循环内重复调用且 `index` 未体现 `j`，属片段索引/循环不一致。Torch Softmax 15 kernels：warp softmax 按 dim=32/64/128 等特化（float32/half），dim=49 用 half/bhalf 特化并采用不均匀 lane 分配（:75-112）；Persistent Softmax 使用 persistent block 策略协作处理大 batch；反向有 cunn_SpatialSoftMaxBackward 与 softmax_backward_*（:114-124）。
- id: torch-layernorm-dispatch-and-persistent-softmax
  kind: doc
  section: Torch LayerNorm 分发与 Persistent Softmax 维度特化
  scope:
    platforms:
    - c500
  evidence:
  - torch-norm-softmax
  locator: metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L9-L125
  note: Torch LayerNorm（12 kernels）Host 端按 N 分发（torch-normalization-softmax:19-45）：N<=256 选 vectorized_layer_norm_kernel_opt_fp_256；若不需要 mean/rstd 输出选 vectorized_layer_norm_kernel_opt_discard；否则 N<1024 选 vectorized_layer_norm_kernel_opt_wave1；否则 general `vectorized_layer_norm_kernel_opt`。wave1 在 N<1024 时一个 CTA 覆盖全部元素：无需多 Block 同步、免去全局内存中间结果、归约在寄存器内完成；pass1 是 2-pass 算法第一遍算 mean/variance；还有 grad_input 反向与 N<=256 的 grad_input fp_256 版本。GroupNorm 5 kernels：block40960VectorizedRowwiseMomentsCUDAKernel 与 block512VectorizedRowwiseMomentsCUDAKernel；BatchNorm backward 6 kernels：channels_last + Half 精度特化 + float 累加（batch_norm_backward_reduce_channels_last_kernel_opt<ELEMENTS_PER_ITER, at::Half, float, float>）。Softmax 15 kernels 中 Persistent Softmax 9 个按 dim=32/49/64/128 特化，softmax_warp_forward_dim_49_half_bhalf 用 64-lane、WARP_ITERATIONS=2、WARP_BATCH=2，x+y=32 且 2x+y=49 解得 x=17、y=15（per half-warp 17 线程×2 + 15 线程×1；64 线程 × 2 batch），softmax_warp_forward_double 带 element_count 与可选 mask 指针（默认 nullptr）；SoftMax.cu/SoftMax.cuh
    6 kernels 走 Shared Memory + uint64 向量化（cunn_SpatialSoftMaxForward/Backward、host_softmax_backward）。
- id: evidence-boundary-and-vpt-distinction
  kind: doc
  section: 证据边界、VPT 语义与并卡指引
  scope:
    platforms:
    - c500
  evidence:
  - ppl-normalization
  - ppl-softmax
  - torch-norm-softmax
  - evidence-manifest
  locator: metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L9-L165; metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L17-L133; metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L9-L125; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 所有页面均为文档+内联片段，对应 PPL/Torch `.cuh`/`.cu` 实现不在本地源仓，无源码 pin、编译或实测；数字（如 dim=49 的 17×2+15×1）只是按 WARP_SIZE=64、WARP_ITERATIONS=2、WARP_BATCH=2 推演的源码级方案。注意 PPL Softmax 的 VPT 是每线程 VPT 条独立 outer_line（并非归约维粗化），LayerNorm 的 VPT 是每线程 VPT 个元素在归约维并行；同一术语不同语义，详见通用卡 row-wise-norm-softmax-specialization。源片段存在索引/循环不一致（softmax:40 的 copy_convert<VPT> 放在 j 循环内重复调用且 index 未体现 j）与未展开部分（FusedAddLayerNorm 主体为注释伪代码），引用前需回查完整实现。本卡来自本地源仓，未在 C500 运行。
---
# 行归一化与 Softmax：VPT 线程粗化、Block 双规约与多版本/多维度 Host 分发

**直接结论：本卡记录 PPL/Torch 行归一化与 Softmax 的具体内核名、Host 阈值和 64-lane 分配算术——VPT 在 Softmax 是跨行实例、在 LayerNorm 是归约维元素；单遍双规约需注意 E[x²]-E[x]² 抵消，单 CTA 阈值与 17/15 分配都要结合目标 warp/资源重新核对。**

本卡是本地源仓 `metax_kernelopt_wiki` 的 MetaX/C500 实现侧汇总，与通用卡 [row-wise-norm-softmax-specialization](row-wise-norm-softmax-specialization.md) 互补：本卡记录 PPL/Torch 的具体内核名、Host 阈值与 64-lane 负载分配，通用卡记录可迁移的模式与数值注意。全部来源是 Markdown 文档与节选片段，未编译、未运行。

## PPL LayerNorm / FusedAddLayerNorm：VPT 与 Block 双规约

`operator-normalization.md:9-165`：

- **LayerNorm（5 kernels）**：`LayernormForward_fp16_Mutiples_VPT` 用 `idx = normalize_shape*blockIdx.x + threadIdx.x*VPT`，每线程把 VPT 个 half 装入 `inputLocal[VPT]`；在单次循环里同时累加 `loc.x = Σx` 与 `loc.y = Σx²`，然后调用 **`BlockDoubleReduceSum<float>(loc.x, loc.y)`** 一次规约两个统计量；随后 `mu = loc.x / normalize_shape`、`rsigma = rsqrt(loc.y / normalize_shape - mu*mu + eps)`，再对 VPT 个元素应用 gamma/beta 写出。另有 `LayernormForward_int8`。
- **FusedAddLayerNorm（15 kernels）**：`ppl_cukernel_fused_add_layernorm_fp16_double_output_multiple_VPT` 把 Add + LayerNorm 融合为双输出（normalized + residual）：两路输入在寄存器内相加得到 sum，再计算 mean/variance 并归一化，同时输出 residual=sum；源页称这避免了 `input_0 + input_1` 中间结果写回全局内存。变体包括 `double_output_broadcast_multiple_VPT` 与若干 fp16/VPT/broadcast 组合。
- **GroupNorm / InstanceNorm（10 kernels）**：支持融合 ReLU/Swish；`instancenorm_fusion`、`instancenorm_cache_fusion_nhwc16_opt_align` 等，仍用 Shared Memory、uint64 向量化与 DivModFast。
- 注意 FusedAddLayerNorm 代码段主要是注释伪代码（`:79-82`），不能从中还原完整同步/边界实现。

## PPL Softmax：三步法、VPT 与 Warp Shuffle

`operator-softmax.md:17-133`：

- **三步法**：max 归约 → `exp(x - max)` 并求 sum → 除以 sum。`SoftmaxThreadImpl_opt` 使用 `float2` 输入输出、`outer_stride`、`num_per_batch`；每线程数组 `val[VPT*reduce_size]`、`max_val_t[VPT]`、`sum_val_t[VPT]`。
- **VPT 语义**：外层 `j < VPT` 对应 VPT 条独立 `outer_line`（各自维护 max/sum），内层 `i < reduce_size` 以 `outer_stride` 跨步；源页示例的 `outer_line = tid % outer_stride`、`outer_batch = tid / outer_stride` 仍是普通除模（`:24-43`）。片段 `:40` 的 `copy_convert<VPT>` 放在 `j` 循环内重复调用且 `index` 只按 `outer_line` 计算、未体现 `j`；写入目标 `&val[i * VPT]` 是 VPT 元素块基址，补 `+j` 反而越界，按片段索引/循环不一致处理。
- **Torch Softmax 15 kernels**：`dim=32/49/64/128` 特化（float32 或 half/bhalf），`softmax_warp_forward_double` 任意维度 double；Warp Softmax 每个 Warp 独立处理一个实例，按维度分配每线程负载；Persistent Softmax 用 persistent thread block 处理大 batch；反向含 `cunn_SpatialSoftMaxBackward` 与 `softmax_backward_*`。

## Torch LayerNorm 分发与 Persistent Softmax 维度特化

`torch-normalization-softmax.md:9-125`：

**LayerNorm（12 kernels）Host 分发顺序：**

1. `N <= 256` → `vectorized_layer_norm_kernel_opt_fp_256`
2. 不需要 mean/rstd 输出 → `vectorized_layer_norm_kernel_opt_discard`
3. `N < 1024` → `vectorized_layer_norm_kernel_opt_wave1`
4. 否则 → `vectorized_layer_norm_kernel_opt`（`N >= 1024`，多 Wave 通用）

其中 `wave1` 在 `N < 1024` 时由一个 CTA 覆盖整行：避免多 Block 同步、不写全局中间结果、归约在寄存器内完成；`pass1` 是 2-pass 算法第一遍算 mean/variance；另有 `grad_input` 反向与 `N <= 256` 的 `grad_input_kernel_fp_256`。

- **GroupNorm 5 kernels**：`block40960VectorizedRowwiseMomentsCUDAKernel`（大 block 40960）与 `block512VectorizedRowwiseMomentsCUDAKernel`（block 512），均按行计算统计量；还有 backward 系列。
- **BatchNorm Backward 6 kernels**：channels_last 内存格式 + Half 精度特化 + float 累加（`batch_norm_backward_reduce_channels_last_kernel_opt<ELEMENTS_PER_ITER, at::Half, float, float>`）。
- **Persistent Softmax 9 kernels**：按 `dim=32/49/64/128` 特化。`softmax_warp_forward_dim_49_half_bhalf` 的常量是 `WARP_SIZE=64`、`WARP_ITERATIONS=2`、`WARP_BATCH=2`；负载分配满足 `x + y = 32`、`x*2 + y*1 = 49` → `x=17, y=15`：每个 half-warp（32 线程）里 17 个线程各读 2 个元素、15 个线程各读 1 个元素，64-lane warp 同时处理 2 个 batch。`softmax_warp_forward_double` 带 `element_count` 与 `const bool* mask = nullptr`（可选 mask）。
- **SoftMax.cu / SoftMax.cuh 6 kernels**：`cunn_SpatialSoftMaxForward`、`cunn_SpatialSoftMaxBackward`、`host_softmax_backward`，使用 Shared Memory 与 uint64 向量化。

## 证据边界、VPT 语义与并卡指引

- 源页是文档与代码节选，PPL/Torch 的 `.cuh`/`.cu` 实现文件不在本地源仓；没有编译、测试或性能数据，dim=49 的 `17×2+15×1` 是源码级分配方案而非测量结果。
- **VPT 两种语义**：Softmax 的 VPT 是每线程 VPT 条独立 outer_line（跨行粗化）；LayerNorm 的 VPT 是每线程 VPT 个元素在归约维并行。两者都会改名每线程寄存器/工作量，但改变的是不同并行维度，不要混用。
- **片段缺陷**：softmax `:40` 的 `copy_convert<VPT>` 放在 `j` 循环内重复调用且 `index`/`outer_line` 未体现 `j`（写入目标 `&val[i * VPT]` 是 VPT 元素块基址，不应补 `+j`）；FusedAddLayerNorm 主体为注释伪代码；部分模板代码为节选。引用这些代码前应回查完整实现。
- 本卡仅保存相对路径、SHA-256 与行段；未在 C500 运行。

## 相关卡

- [row-wise-norm-softmax-specialization](row-wise-norm-softmax-specialization.md)：通用算法模式与数值/验证建议。
- [layernorm](../operators/layernorm.md)、[rmsnorm](../operators/rmsnorm.md)：算子契约。
- [thread-coarsening](thread-coarsening.md)、[reduction-bottleneck](../runbooks/reduction-bottleneck.md)、[ppl-thread-coarsening-patterns](ppl-thread-coarsening-patterns.md)。
