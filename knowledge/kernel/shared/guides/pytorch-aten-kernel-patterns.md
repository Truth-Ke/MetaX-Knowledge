---
type: Guide
title: PyTorch ATen 内核结构模式：elementwise 向量化循环、broadcast 特化、索引/归一化/Softmax 与杂项算子
description: 从 wiki/torch 4 页抽出的 ATen 内核通用模式（不绑定 MetaX）：CUDALoops 维度特化（kernel_1_1/2_1/3_1/4d）+ aligned_vector<T,v_x> + x_remain/tail 小数据快路 + broadcast 特化 dim1_contiguous/dim2_uncontiguous/dim1_dim2；线程粗化 nv=nt*vt、idx=nv*blockIdx.x+tid 且步进 nt，offsets[NARGS] 与 grid.y 行并行；LayerNorm 多版本/单 CTA wave1；warp softmax 按 dim 特化与不均匀 lane 分配模式与 double optional mask；Dropout Philox VEC≤4、DilatedMaxPool、UpSample、TensorTopK、BatchNorm channels_last 等；MACA fork 名称/分支、源阈值与具体 64-lane 算术见互链卡。
tags:
- task.lookup
- task.implementation
- task.optimization
- topic.operators
- topic.performance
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
- key: torch-norm-softmax
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L1-L132
- key: torch-other
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-other.md#L1-L261
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- pytorch-aten-kernel-patterns
- ATen elementwise pattern
- broadcast dim1 contiguous
- torch kernel patterns
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: cudaloops-elementwise-patterns
  kind: doc
  section: CUDALoops：维度特化、向量化与 broadcast 特化
  scope:
    platforms:
    - any
  evidence:
  - torch-cudaloops
  locator: metax_kernelopt_wiki/wiki/torch/torch-cudaloops.md#L1-L179
  note: ATen CUDALoops 的通用结构：对 1D→1D（kernel_1_1）、2D→1D（kernel_2_1）、3D→1D（kernel_3_1）、4D（kernel_4_half_to_float_no_align）等做维度模板特化；用 aligned_vector<T,v_x> 做对齐向量化读写；Arity2 的 elementwise_kernel_3_2_broadcast_dim1_contiguous 参数含 NARGS=3、MAX_DIMS=2、size0..2、9 个 stride、func_t f 与 y_t/y_remain；若 size0>=blockDim.x 则 x_remain=size0%(blockDim.x*v_x)、tail=size0%v_x，否则为 0（小数据快路减少边界检查）；broadcast 变体按 dim1_contiguous、dim2_uncontiguous、dim1_dim2 特化；另有 Highdim contiguous/uncontiguous 与 nullary（fill/scalar）vectorized kernel。此处只抽结构模式，不含具体 MetaX 分支或内核后缀；未编译/未测量。
- id: indexing-and-scatter-patterns
  kind: doc
  section: 索引/Scatter 内核模式
  scope:
    platforms:
    - any
  evidence:
  - torch-index-scatter
  locator: metax_kernelopt_wiki/wiki/torch/torch-index-scatter.md#L1-L172
  note: 索引类 ATen 内核通用结构：线程粗化 nv=nt*vt、idx=nv*blockIdx.x+tid，#pragma unroll 循环 i<vt，if(idx<n) 内计算 offsets[3]（NARGS=3），循环末尾 idx+=nt；多远偏移用 offsets[NARGS] 统一管理；源片段注释 :54 称 DivModFast 风格除模但 :55-56 实际仍是普通 / 与 %；indexing_opt 用 true/false 标志选择 shared memory 路径并用 LargeIndex 表示大索引范围；ScatterGather dim2 用 row_offset=blockIdx.y 让 grid.y 并行处理行，int64 idx_dim 从 index_ptr 读取，aligned_vector<scalar_t,v_x> 载入源值，循环 v_x 写回，仅当 idx_dim>=0 时把 idx_dim*stride01 加到偏移（负索引跳过）；另有 Indexing Backward 变体。未编译/未测量。
- id: normalization-softmax-patterns
  kind: doc
  section: 归一化与 Softmax 模式
  scope:
    platforms:
    - any
  evidence:
  - torch-norm-softmax
  locator: metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L1-L132
  note: 归一化多版本策略：LayerNorm Host 按行长度 N 选择多版本——极小 N 专用版本、不需要 mean/rstd 时跳过统计量输出、小 N 单 CTA/单 wave 快路（一个 CTA 覆盖整行，无跨 block 同步/无全局中间写/寄存器内归约）、否则通用多 block；另有 pass1（2-pass）与 grad_input 反向；具体阈值和内核名见 torch-adapted-kernel-families。GroupNorm 用 block40960 与 block512 两种 rowwise-moments kernel；BatchNorm backward 用 channels_last 格式 + Half 精度特化 + float 累加以降精度损失。Softmax：Persistent Softmax 按 dim=32/49/64/128 特化，另有 SoftMax.cu 空间前向/反向；warp softmax 每个 warp 处理一个实例，非整除维度采用不均匀 lane 负载并保证覆盖全部元素；double 变体带 element_count 与可选 mask=nullptr。源页的具体 64-lane/dim=49 分配算术、Host 阈值与 MACA 内核名不在此通用卡重复，见 torch-adapted-kernel-families；未编译/未测量。
- id: misc-operator-patterns
  kind: doc
  section: 其他 ATen 算子模式
  scope:
    platforms:
    - any
  evidence:
  - torch-other
  locator: metax_kernelopt_wiki/wiki/torch/torch-other.md#L1-L261
  note: DilatedMaxPool2d forward 用 dilation 步进窗口并在 hstart<0 时 while 加 dilation_h 对齐，保存 top_mask=h*width+w 供 backward；Dropout 融合 mask 生成、scale 与写出：PhiloxCudaState + curandStatePhilox4_32_10_t + curand_init，VEC<=4 的 aligned_vector、scale=1/p；UpSample bicubic 2D 在输入输出等尺寸时直接 VecT 拷贝返回，否则算 4×4 bicubic 系数（NHWC/NCHW 变体），trilinear 3D 为 NDHWC；TensorTopK gatherTopK_opt 每 slice 用 shared memory（按 warp 宽度 64 或 32 分支，具体 MACA 分支见互链卡）；Shape CatArrayBatchedCopy 用自适应 grid 与 noncontig 版本；Torch Reduce 条目仅列 3 个 kernel 名称，具体行并行、向量化与 MACA 细节见 torch-adapted-kernel-families。未编译/未测量。
- id: scope-and-inconsistencies
  kind: doc
  section: 适用范围、口径冲突与反例
  scope:
    platforms:
    - any
  evidence:
  - torch-cudaloops
  - torch-index-scatter
  - torch-norm-softmax
  - torch-other
  - evidence-manifest
  locator: metax_kernelopt_wiki/wiki/torch/torch-cudaloops.md#L1-L179; metax_kernelopt_wiki/wiki/torch/torch-index-scatter.md#L1-L172; metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L1-L132; metax_kernelopt_wiki/wiki/torch/torch-other.md#L1-L261; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 这些页面是文档摘要与节选片段，不是上游 PyTorch 源码 pin，也没有构建/测试/性能数据；只能作为模式参考，不能写成 operators contracts/variants。源页自身有计数/注释不一致：CUDA Loops 页标题 146 vs 子项和 142；IndexKernel 注释“DivModFast 风格” vs 实际 /、%；torch-other 页以 27 专题条目描述但原记录口径见 kernel-catalog；部分片段是节选而非完整 kernel。MACA 适配的专用名称（IndexKernelMaca、*_maca、smem[64] 分支、MACA_CatArrayBatchedCopy*）与 64-lane 分配算术不在本通用卡重复，见 [torch-adapted-kernel-families](torch-adapted-kernel-families.md)。本卡来源为本地源仓 Markdown，未编译未运行。
---
# PyTorch ATen 内核结构模式：elementwise 向量化循环、broadcast 特化、索引/归一化/Softmax 与杂项算子

**直接结论：本卡只保留可跨实现复用的 ATen 结构模式（维度特化/向量化/tail、broadcast、线程粗化、多版本归约与不均匀 lane 分配）；MACA 专属名称、Host 阈值与 64-lane 具体算术查 torch-adapted 卡，不要把节选片段当完整 kernel。**

本卡从本地源仓的 `metax_kernelopt_wiki/wiki/torch/` 4 页抽取可跨实现复用的 ATen 内核结构模式；MetaX fork 的具体名称、`USE_MACA` 分支、64-lane 算术与源页阈值保留在 [torch-adapted-kernel-families](torch-adapted-kernel-families.md)。全部来源是文档/节选，未编译、未运行。

## CUDALoops：维度特化、向量化与 broadcast 特化

- **维度模板**：1D→1D `kernel_1_1`、2D→1D `kernel_2_1`、3D→1D `kernel_3_1`、4D `kernel_4_half_to_float_no_align` 等，用模板参数把维度和 stride 展开到编译期。
- **向量化**：用 `at::native::memory::aligned_vector<T, v_x>` 做对齐向量读写；元素级 kernel 以 `v_x` 定义每线程向量宽度。
- **尾部/小数据路径**：Arity2 的 `elementwise_kernel_3_2_broadcast_dim1_contiguous` 参数含 `NARGS=3`、`MAX_DIMS=2`、`size0..2`、9 个 stride、`func_t f`、`y_t`、`y_remain`；若 `size0 >= blockDim.x`，`x_remain = size0 % (blockDim.x * v_x)`、`tail = size0 % v_x`，否则两者置 0，走简化边界逻辑。通用尾部在向量主体之外处理 `x_remain` 与 `tail`。
- **Broadcast 特化**：`broadcast_dim1_contiguous`、`broadcast_dim2_uncontiguous`、`broadcast_dim1_dim2` 等按 broadcast 维是否连续/单维/多维裁剪 stride；另有 Highdim contiguous/uncontiguous 以及 nullary（fill/scalar 赋值）的 `vectorized_elementwise_kernel_nullary_opt`。
- **多入多出**：Arity1/2/3/5、Multiout、out2_arity1/out2_arity4 等由模板统一生成，核心仍是 `(tid + 向量偏移) < N` 的边界保护和指针/stride 计算。

## 索引/Scatter 内核模式

- **线程粗化与展开**：`nv = nt * vt`，`idx = nv * blockIdx.x + tid`，`#pragma unroll` 循环 `i < vt`，循环内 `if (idx < n)` 计算偏移，循环末尾 `idx += nt`。这里 `vt` 是每线程处理的元素数，`nt` 是 block 线程数。
- **多维偏移表**：用 `int64_t offsets[3]`（`NARGS=3`）统一管理各维偏移，先初始化 0，再按索引与 stride 累加。
- **反例**：源片段注释把 `/ size0`、`% size0` 称为“DivModFast 风格的除模运算”，但代码本身仍是普通除法/取模，并没有调用 DivModFast；引用时按实际代码理解。
- **ScatterGather dim2**：`row_offset = blockIdx.y` 让 grid.y 处理行并行；从 `index_ptr` 读 `int64_t idx_dim`；用 `aligned_vector<scalar_t, v_x>` 批量读源，再循环 `v_x` 写目标；只有 `idx_dim >= 0` 时才加上 `idx_dim * stride01`（负索引跳过）；变体含 `_opt` 与 `_opt_assign`。
- **indexing_opt**：`true/false` 标志决定是否使用 shared memory 路径；`LargeIndex` 表示索引值范围大，需要专门处理。

## 归一化与 Softmax 模式

- **LayerNorm 多版本**：Host 按行长度 N 选择多版本——极小 N 专用版本、不需要 mean/rstd 输出时跳过的版本、小 N 单 CTA/单 wave 快路（一个 CTA 覆盖整行，无跨 block 同步、无全局中间写、归约在寄存器完成）、否则通用多 block 版本；另有 `pass1` 2-pass 与 `grad_input` 反向。具体阈值与内核名见 [torch-adapted-kernel-families](torch-adapted-kernel-families.md)（以及 [vpt-row-norm-softmax-dispatch](../optimizations/vpt-row-norm-softmax-dispatch.md)）。GroupNorm 使用 block40960/512 两种 rowwise-moments kernel；BatchNorm backward 使用 channels_last + Half 特化 + float 累加。
- **Softmax 维度特化**：Persistent Softmax 按 `dim=32/49/64/128` 特化；`SoftMax.cu` 为空间前向/反向。
- **不均匀 lane 分配（通用模式）**：warp softmax 让每个 warp 独立处理一个实例；当 `dim` 不能整除组宽时，按线程分配不等元素数，并用连续区间/前缀和保证 `[0, dim)` 覆盖且不重叠。源页 `dim=49` 在 64-lane 特化中的具体常量、`x/y` 解算与每线程布局属于 MACA 64-lane 实现细节，见 [torch-adapted-kernel-families](torch-adapted-kernel-families.md)；换 warp 宽度、每线程迭代数或每 warp 实例数都必须重新推导并测试边界。
- **Optional mask**：`softmax_warp_forward_double` 带 `element_count` 与 `const bool* mask = nullptr`，支持 masked softmax。

## 其他 ATen 算子模式

- **DilatedMaxPool2d**：forward 以 dilation 步进窗口（`hstart/wstart` 负值时 `while` 加 `dilation_h/dilation_w`），保存 `top_mask = h*width + w` 供 backward。
- **Dropout**：融合 mask 生成 + scale + 写回；PhiloxCudaState + `curandStatePhilox4_32_10_t` + `curand_init`；`VEC <= 4` 的 aligned_vector；`scale = 1/p`；支持 in-place。
- **UpSample**：bicubic 2D 在输入输出等尺寸时直接 VecT 拷贝返回，否则计算 4×4 bicubic 系数（NHWC/NCHW 变体）；trilinear 3D 为 NDHWC。
- **TensorTopK**：`gatherTopK_opt` 每个 slice 独立，用 shared memory 做 warp 级 Top-K；具体 smem 宽度分支（64/32）见 [torch-adapted-kernel-families](torch-adapted-kernel-families.md)。
- **Shape / CatArrayBatchedCopy**：自适应 grid 与 noncontig 版本。
- **Torch Reduce**：源页列出 3 个 kernel 入口（多维连续 Reduce、Transpose、通用 Reduce）；具体行并行、向量化与 MACA 内核名见 [torch-adapted-kernel-families](torch-adapted-kernel-families.md)，不在此通用卡重复。

## 适用范围、口径冲突与反例

- 源页是文档摘要与节选，不是上游源码 pin；无编译/测试/性能数据。只作模式参考，不能写成 contracts/variants。
- **计数/注释冲突**：CUDA Loops 页标题 146 vs 子项合计 142；IndexKernel 注释说 DivModFast 风格但代码用 `/`/`%`；其他 Torch 页计数归类与 catalog 有差异。
- **反例**：把 `aligned_vector` 当自动对齐保证（调用方仍需保证基址对齐和长度）；把某个特化 `dim` 的不均匀分配常数写成固定规则（它依赖 warp/组宽度、每线程迭代数与每 warp 实例数，换配置要重算）；把 `x_remain/tail` 小数据路径当成可以省掉尾部处理（只在 size0<blockDim.x 时置零）。
- **MACA 专属内容**（IndexKernelMaca、`*_maca` 命名含 `reduce_kernel_maca`、MACA_CatArrayBatchedCopy、smem[64]/[32] 分支、源页阈值与 64-lane 具体算术）见 [torch-adapted-kernel-families](torch-adapted-kernel-families.md)。
- 仅路径、SHA-256 与行段；未运行。

## 相关卡

- [torch-adapted-kernel-families](torch-adapted-kernel-families.md)
- [row-wise-norm-softmax-specialization](../optimizations/row-wise-norm-softmax-specialization.md)、[vpt-row-norm-softmax-dispatch](../optimizations/vpt-row-norm-softmax-dispatch.md)
- [vectorized-loads](../optimizations/vectorized-loads.md)、[thread-coarsening](../optimizations/thread-coarsening.md)
