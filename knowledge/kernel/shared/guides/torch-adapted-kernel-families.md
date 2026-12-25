---
type: Guide
title: Torch 适配层算子内核家族：CUDALoops / IndexKernel / PersistentSoftmax / Misc 的 MACA 实现要点
description: 汇总 wiki/torch 4 页描述的 29 类 Torch 适配内核（232 原始记录/236 专题条目）：CUDALoops Copy/Arity0~5/Multiout/Highdim 的 aligned_vector<T,v_x>、broadcast 特化、小尺寸路径与 tail；IndexKernelMaca/indexing_opt（LargeIndex）/ScatterGatherKernel/Indexing Backward；LayerNorm 多版本、GroupNorm block40960/512、BatchNorm backward channels_last；Softmax 维度特化（含 64-lane×2 batch 的不均匀分配）与反向；DilatedMaxPool2d、Dropout(Philox,VEC≤4)、UpSample、TensorTopK(smem[64/32])、Shape CatArrayBatchedCopy、Torch Reduce；保留计数口径冲突与 doc-only 边界。
tags:
- task.optimization
- topic.operators
- topic.performance
- task.lookup
- task.migration
- topic.architecture
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: torch-cudaloops
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-cudaloops.md#L1-L179
- key: torch-index-scatter
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-index-scatter.md#L1-L172
- key: torch-index-detail
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-index-scatter.md#L3-L148
- key: torch-norm-softmax
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L1-L132
- key: torch-norm-dispatch
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L19-L45
- key: torch-softmax-detail
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L59-L124
- key: torch-other
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-other.md#L1-L261
- key: torch-dropout
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-other.md#L92-L118
- key: torch-tensor-topk
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-other.md#L193-L252
- key: op-opt-torch-table
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operator-optimization.md#L48-L55
- key: ppl-softmax-dim49
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L82-L112
- key: ppl-reduce-torch
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L112-L135
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- torch-adapted-kernel-families
- IndexKernelMaca
- PersistentSoftmax
- Torch 适配层内核
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: cudaloops-broadcast-and-tail
  kind: doc
  section: CUDALoops：维度特化、broadcast 特化与尾部
  scope:
    platforms:
    - c500
  evidence:
  - torch-cudaloops
  locator: metax_kernelopt_wiki/wiki/torch/torch-cudaloops.md#L1-L179
  note: 源页列 CUDALoops 146 kernels（分节列出 Copy 64、Arity2 46、Arity1 9、out2_arity4 6、Arity3 5、out2_arity1 4、Arity5 3、Highdim 2、Multiout 2、Arity0 1，逐项和为 142，与 146 不一致）。维度特化示例：kernel_1_1（1D→1D）、kernel_2_1（2D→1D broadcast）、kernel_3_1（3D→1D）、kernel_4_half_to_float_no_align（Half→Float 未对齐）。Arity2 的 broadcast 特化：elementwise_kernel_3_2_broadcast_dim1_contiguous 的签名含 NARGS=3、MAX_DIMS=2、size0..2、9 个 stride、func_t 与 y_t/y_remain；当 size0>=blockDim.x 时 x_remain=size0%(blockDim.x*v_x)、tail=size0%v_x，否则都置 0（小数据路径）；向量类型为 at::native::memory::aligned_vector<arg_t,v_x>；另有 broadcast_dim2_uncontiguous、broadcast_dim1_dim2、Highdim contiguous/uncontiguous、nullary vectorized_elementwise_kernel_nullary_opt 等。属于文档/片段摘要，未编译/未测量。
- id: index-scatter-maca-variants
  kind: doc
  section: IndexKernelMaca、indexing_opt 与 ScatterGather
  scope:
    platforms:
    - c500
  evidence:
  - torch-index-scatter
  - torch-index-detail
  locator: metax_kernelopt_wiki/wiki/torch/torch-index-scatter.md#L1-L172; metax_kernelopt_wiki/wiki/torch/torch-index-scatter.md#L3-L148
  note: IndexKernelMaca 12 kernels（index_elementwise_kernel_1_2_broadcast、2_1、2_2 等变体），示例 index_elementwise_kernel_2_1 使用线程粗化 nv=nt*vt、idx=nv*blockIdx.x+tid，`#pragma unroll` 循环 i<vt，循环内 if(idx<n) 初始化 offsets[3]（NARGS=3）并按索引计算偏移，末尾 idx+=nt；源片段注释 :54 称“DivModFast 风格的除模运算”，实际 :55-56 仍执行 linear_idx / size0 与 linear_idx % size0 的普通除模（注释与代码不一致）。indexing_opt 7 kernels：indexFuncLargeIndexAdd_2_2_true、indexFuncLargeIndex_3_3_true_half 等；LargeIndex 表示索引范围大需特殊处理；true/false 表示是否使用 shared memory；half 为 FP16。ScatterGatherKernel 4 kernels：_scatter_elementwise_kernel_dim2_opt / _opt_assign；示例 offsets[3]、NARGS=3、row_offset=blockIdx.y、行并行用 grid.y；int64 idx_dim 从 index_ptr 读取；用 aligned_vector<scalar_t,v_x> 载入源数据，循环 v_x 写回目标，idx_dim>=0 时才把 idx_dim*stride01 加到偏移（条件写入）。Indexing Backward 2 kernels。未编译/未测量。
- id: normalization-softmax-maca
  kind: doc
  section: 归一化与 Softmax：多版本、阈值与 64-lane 分配
  scope:
    platforms:
    - c500
  evidence:
  - torch-norm-softmax
  - torch-norm-dispatch
  - torch-softmax-detail
  - ppl-softmax-dim49
  - ppl-reduce-torch
  locator: metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L1-L132; metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L19-L45; metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L59-L124; metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L82-L112; metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L112-L135
  note: Torch LayerNorm 12 kernels 的 Host 分发逻辑（torch-normalization-softmax:19-45）：N<=256 -> vectorized_layer_norm_kernel_opt_fp_256；不需要 mean/rstd -> discard；N<1024 -> wave1；否则 general。wave1 在 N<1024 时一个 CTA 覆盖全部元素，免多 Block 同步、免全局中间写、寄存器内归约；pass1 为 2-pass 第一遍；反向有 grad_input 与 N<=256 grad_input fp_256。GroupNorm 5 kernels 变体 block40960VectorizedRowwiseMomentsCUDAKernel 与 block512VectorizedRowwiseMomentsCUDAKernel。BatchNorm backward 6 kernels 使用 channels_last + Half 特化 + float 累加（batch_norm_backward_reduce_channels_last_kernel_opt<ELEMENTS_PER_ITER, at::Half, float, float>）。Softmax 15 kernels：Persistent Softmax 9 按 dim=32/49/64/128 特化，softmax_warp_forward_dim_49_half_bhalf 用 WARP_SIZE=64、WARP_ITERATIONS=2、WARP_BATCH=2，x+y=32、2x+y=49 得 x=17、y=15（每 half-warp 17 线程×2 + 15 线程×1；64 线程×2 batch），softmax_warp_forward_double 带 element_count 与可选 mask=nullptr；SoftMax.cu/SoftMax.cuh 6 kernels 用 Shared Memory + uint64（cunn_SpatialSoftMaxForward/Backward、host_softmax_backward）。Torch Reduce 3 kernels：InputPerOutputContinuousReduceKernelMultiReducDims（should_block_y_reduce
    选择 blockIdx.x 或 blockIdx.x*blockDim.y+threadIdx.y 作为 row_idx，aligned_vector）、InputPerOutputContinuousReduceKernelTranspose、reduce_kernel_maca。
- id: misc-torch-ops
  kind: doc
  section: 其他 Torch 算子：DilatedMaxPool、Dropout、UpSample、TensorTopK、Shape
  scope:
    platforms:
    - c500
  evidence:
  - torch-other
  - torch-dropout
  - torch-tensor-topk
  locator: metax_kernelopt_wiki/wiki/torch/torch-other.md#L1-L261; metax_kernelopt_wiki/wiki/torch/torch-other.md#L92-L118; metax_kernelopt_wiki/wiki/torch/torch-other.md#L193-L252
  note: DilatedMaxPool2d 2 kernels：forward/backward；forward 中 c=threadIdx.x、n=blockIdx.z、pw=blockIdx.x、ph=blockIdx.y，hstart/wstart 含负值调整 while(hstart<0) hstart+=dilation_h，窗口步进用 dilation_h/dilation_w，保存 top_mask=h*width+w 供 backward 使用。Dropout 2 kernels：fused_dropout_kernel_vec_maca 用 TensorInfo + PhiloxCudaState，static_assert(VEC<=4)，aligned_vector<scalar_t,VEC>/<mask_t,VEC>，curandStatePhilox4_32_10_t 与 curand_init，scale=1/p，融合 mask 生成+scale+写入。UpSample 3 kernels：bicubic2d NCHW/NHWC_opt，等尺寸时直接 VecT copy 快速返回，否则 4×4 bicubic coeff；trilinear3d NDHWC。TensorTopK 1 kernel gatherTopK_opt：每 slice 独立，源宏在 MACA 分支取 `__shared__ int smem[64]`，非 MACA 分支取 `smem[32]`（C500 64-wide vs 32-wide）。Shape (CatArrayBatchedCopy) 16 kernels：MACA_CatArrayBatchedCopyAdaptGrid 自适应 grid 与 _noncontig 非连续。Torch Reduce 3 kernels 见前条。未编译/未测量。
- id: count-conflicts-and-evidence-boundary
  kind: doc
  section: 计数冲突与证据边界
  scope:
    platforms:
    - c500
  evidence:
  - op-opt-torch-table
  - torch-cudaloops
  - torch-index-scatter
  - torch-norm-softmax
  - torch-other
  - evidence-manifest
  locator: metax_kernelopt_wiki/wiki/operator-optimization.md#L48-L55; metax_kernelopt_wiki/wiki/torch/torch-cudaloops.md#L1-L179; metax_kernelopt_wiki/wiki/torch/torch-index-scatter.md#L1-L172; metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L1-L132; metax_kernelopt_wiki/wiki/torch/torch-other.md#L1-L261; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: operator-optimization.md:48-55 声明 Torch 29 类、232 原始记录/236 专题条目；torch-cudaloops.md:3 与标题写 146 kernels，但其子项 64+46+9+6+5+4+3+2+2+1 合计 142（不一致）；torch-normalization-softmax.md 写 38 normalization+softmax（LayerNorm12+GroupNorm5+BatchNorm6=23 加 Softmax15=38），与 catalog 23+9+6 细分一致但“Softmax 15”与 catalog Softmax&Index 40 的归属不同；torch-other.md:3 列 27 专题条目（Shape16+Reduce3+UpSample3+DilatedMaxPool2+Dropout2+TensorTopK1=27）但同页也说明原始记录与专题条目统计口径见 kernel-catalog。所有来源均为文档/内联片段，对应 `.cuh`/`.cu` 实现文件不在本地源仓，无源码 pin、编译、测试或性能数据；不能写成 contracts/variants。本卡来源为本地源仓 Markdown，仅路径、SHA-256 与行段；未运行。
---
# Torch 适配层算子内核家族：CUDALoops / IndexKernel / PersistentSoftmax / Misc 的 MACA 实现要点

**直接结论：本卡保留 Torch 适配页中的 MACA 专属名称、分支、阈值与 64-lane 分配算术；需要跨平台可复用的 ATen 结构模式时跳到 [pytorch-aten-kernel-patterns](pytorch-aten-kernel-patterns.md)，需要 PPL 通用行归一化/Softmax 算法和数值注意时跳到 [row-wise-norm-softmax-specialization](../optimizations/row-wise-norm-softmax-specialization.md)。**

本卡汇总本地源仓 `metax_kernelopt_wiki/wiki/torch/` 4 页描述的 Torch 适配内核家族与 MACA 相关细节。通用 ATen 结构模式见 [pytorch-aten-kernel-patterns](pytorch-aten-kernel-patterns.md)；行归一化/Softmax 通用算法见 [row-wise-norm-softmax-specialization](../optimizations/row-wise-norm-softmax-specialization.md)；MetaX 阈值/64-lane 算术见 [vpt-row-norm-softmax-dispatch](../optimizations/vpt-row-norm-softmax-dispatch.md)。来源全部是文档与节选片段，未编译、未运行。

## CUDALoops：维度特化、broadcast 特化与尾部

`torch-cudaloops.md:1-179`：

- 页面列 146 kernels，但分节数合计 142：Copy 64、Arity2 46、Arity1 9、out2_arity4 6、Arity3 5、out2_arity1 4、Arity5 3、Highdim 2、Multiout 2、Arity0 1。
- **维度特化**：`kernel_1_1`（1D→1D）、`kernel_2_1`（2D→1D broadcast）、`kernel_3_1`（3D→1D）、`kernel_4_half_to_float_no_align`（Half→Float 未对齐）。
- **Arity2 broadcast**：`elementwise_kernel_3_2_broadcast_dim1_contiguous` 参数含 `NARGS=3`、`MAX_DIMS=2`、`size0..2`、9 个 stride、`func_t f`、`y_t`、`y_remain`。当 `size0 >= blockDim.x` 时，`x_remain = size0 % (blockDim.x * v_x)`、`tail = size0 % v_x`；否则两者为 0（小数据快路）。加载/存储用 `at::native::memory::aligned_vector<arg_t, v_x>`。
- **Broadcast 变体**：`broadcast_dim1_contiguous`、`broadcast_dim2_uncontiguous`、`broadcast_dim1_dim2`；另有 `Highdim` contiguous/uncontiguous 与 `vectorized_elementwise_kernel_nullary_opt` 等。

## IndexKernelMaca、indexing_opt 与 ScatterGather

`torch-index-scatter.md:1-172`：

- **IndexKernelMaca 12 kernels**：变体包括 `index_elementwise_kernel_1_2_broadcast`、`2_1`、`2_2` 等。`2_1` 示例使用线程粗化 `nv = nt * vt`、`idx = nv * blockIdx.x + tid`，`#pragma unroll` 循环 `i < vt`，内层 `if (idx < n)` 初始化 `offsets[3]`（`NARGS=3`）并计算偏移，末尾 `idx += nt`。源片段 `:54` 注释写“DivModFast 风格的除模运算”，但 `:55-56` 实际仍是 `linear_idx / size0` 与 `linear_idx % size0`，不是 DivModFast。
- **indexing_opt 7 kernels**：`indexFuncLargeIndexAdd_2_2_true`、`indexFuncLargeIndex_3_3_true_half` 等；`LargeIndex` 标识大索引范围；`true/false` 表示是否使用 shared memory；`half` 为 FP16。
- **ScatterGatherKernel 4 kernels**：`_scatter_elementwise_kernel_dim2_opt` 与 `_opt_assign`；使用 `offsets[3]`、`NARGS=3`、`row_offset = blockIdx.y`（grid.y 行并行），从 index_ptr 读 `int64_t idx_dim`；`aligned_vector<scalar_t, v_x>` 载入源值，循环 `v_x` 写出，`idx_dim >= 0` 时才把 `idx_dim * stride01` 加入目标偏移（负索引跳过）。
- **Indexing Backward 2 kernels**：文档未展开细节。

## 归一化与 Softmax：多版本、阈值与 64-lane 分配

`torch-normalization-softmax.md:1-132`：

- **Torch LayerNorm 12 kernels**：Host 分发 `N <= 256` → `fp_256`；不需要 mean/rstd → `discard`；`N < 1024` → `wave1`；否则 general。`wave1` 在 `N < 1024` 时一个 CTA 覆盖整行，无多 Block 同步、无全局中间结果写入、寄存器内归约；`pass1` 是 2-pass 第一遍；反向有 `grad_input` 与 `N <= 256` 的 `grad_input_kernel_fp_256`。
- **GroupNorm 5 kernels**：`block40960VectorizedRowwiseMomentsCUDAKernel`（大 block 40960）与 `block512VectorizedRowwiseMomentsCUDAKernel`（block 512）。
- **BatchNorm Backward 6 kernels**：`channels_last` 格式 + `at::Half` 特化 + float 累加（`batch_norm_backward_reduce_channels_last_kernel_opt<ELEMENTS_PER_ITER, at::Half, float, float>`）。
- **Softmax 15 kernels**：Persistent Softmax 9 个按 `dim=32/49/64/128` 特化；`softmax_warp_forward_dim_49_half_bhalf` 常量 `WARP_SIZE=64`、`WARP_ITERATIONS=2`、`WARP_BATCH=2`，由 `x+y=32`、`2x+y=49` 得 `x=17, y=15`：每个 half-warp 17 个线程各读 2 个元素、15 个线程各读 1 个，64-lane warp 同时处理 2 个 batch；`softmax_warp_forward_double` 带 `element_count` 与可选 `const bool* mask = nullptr`。`SoftMax.cu`/`SoftMax.cuh` 6 kernels 使用 Shared Memory + uint64 向量化（`cunn_SpatialSoftMaxForward/Backward`、`host_softmax_backward`）。
- **Torch Reduce 3 kernels**：`InputPerOutputContinuousReduceKernelMultiReducDims`（`should_block_y_reduce` 选择 `blockIdx.x` 或 `blockIdx.x*blockDim.y+threadIdx.y` 作为 `row_idx`，输入用 `aligned_vector<scalar_t, input_vec_size>`）、`InputPerOutputContinuousReduceKernelTranspose`（Shared Memory）、`reduce_kernel_maca`（uint64 + Shared Memory）。

## 其他 Torch 算子：DilatedMaxPool、Dropout、UpSample、TensorTopK、Shape

`torch-other.md:1-261`：

- **DilatedMaxPool2d（2）**：forward 中 `c=threadIdx.x`、`n=blockIdx.z`、`pw=blockIdx.x`、`ph=blockIdx.y`；`hstart = ph*stride_h - pad_h`，`while (hstart < 0) hstart += dilation_h`，窗口以 `dilation_h/dilation_w` 跳跃；保存 `top_mask = h*width + w` 供 backward 使用。
- **Dropout（2）**：`fused_dropout_kernel_vec_maca` 使用 `TensorInfo` + `PhiloxCudaState`，`static_assert(VEC <= 4)`，`aligned_vector<scalar_t, VEC>` 与 `<mask_t, VEC>`，`curandStatePhilox4_32_10_t` + `curand_init`，`scale = 1.0 / p`，融合 mask 生成、缩放与写出（支持 in-place）。
- **UpSample（3）**：`upsample_bicubic2d_out_frame_opt`（NCHW）、`_opt_nhwc`（NHWC）；当 `input_height == output_height && input_width == output_width` 时直接 `VecT` 拷贝返回；否则按 `calc_bicubic_coeff` 生成 4×4 系数；`upsample_trilinear3d_out_frame_opt_NDHWC` 为 3D 三线性。
- **TensorTopK（1）**：`gatherTopK_opt` 每 slice 独立，在 MACA 分支取 `__shared__ int smem[64]`，非 MACA 分支取 `smem[32]`（源页称 C500 Warp=64 用 64、32-lane 基线用 32）。
- **Shape / CatArrayBatchedCopy（16）**：`MACA_CatArrayBatchedCopyAdaptGrid`（自适应 grid）与 `MACA_CatArrayBatchedCopy_noncontig`（非连续）。
- **Torch Reduce（3）**：见前节。

## 计数冲突与证据边界

- `operator-optimization.md:48-55` 写 Torch 29 类、232 原始记录/236 专题条目；`torch-cudaloops.md:3` 写 146 kernels，但子项之和为 142（64+46+9+6+5+4+3+2+2+1）；`torch-normalization-softmax.md` 写 38（LayerNorm12+GroupNorm5+BatchNorm6 + Softmax15），其中 Softmax 15 与 catalog “Softmax & Index 40” 的归属口径不同；`torch-other.md` 写 27 专题条目（16+3+3+2+2+1=27）。
- 全部页面是文档与片段摘要，对应 `.cuh`/`.cu` 实现文件不在本地源仓；没有源码 pin、编译、测试或性能数据，不能写成 contracts/variants。
- 与通用卡 [pytorch-aten-kernel-patterns](pytorch-aten-kernel-patterns.md) 的分工：本卡保留 `*_Maca` 名称、`USE_MACA` 分支、64-lane 分配算术与源页阈值；通用卡只保留可跨平台的 ATen 结构模式。
- 只保存相对路径、SHA-256 与行段；未运行。

## 相关卡

- [pytorch-aten-kernel-patterns](pytorch-aten-kernel-patterns.md)：通用 ATen 模式。
- [vpt-row-norm-softmax-dispatch](../optimizations/vpt-row-norm-softmax-dispatch.md)、[row-wise-norm-softmax-specialization](../optimizations/row-wise-norm-softmax-specialization.md)。
- [vectorized-loads](../optimizations/vectorized-loads.md)、[ppl-int8-packed-elementwise-patterns](../optimizations/ppl-int8-packed-elementwise-patterns.md)、[thread-coarsening](../optimizations/thread-coarsening.md)。
