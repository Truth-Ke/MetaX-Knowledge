---
type: Guide
title: PPL/Torch 算子优化经验总览（62 类 PPL / 29 类 Torch）：类别矩阵、复用模式与计数口径
description: 源 wiki 的 19 个算子页（15 PPL + 4 Torch）导航：类别、kernel 数、复用模式（向量化、DivModFast、thread_capacity、VPT、三步 Softmax、模板特化、SM Tiling、Warp Shuffle、条件 load 消除）与证据边界（raw xlsx 未在证据清单、计数内部不一致、性能数字未验证）；细节指向相关专题卡。
tags:
- task.lookup
- task.optimization
- topic.operators
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: opt-overview-full
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operator-optimization.md#L1-L74
- key: opt-overview-ppl
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operator-optimization.md#L9-L55
- key: catalog-full
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/kernel-catalog.md#L1-L177
- key: catalog-stats
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/kernel-catalog.md#L7-L17
- key: page-concat
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-concat.md#L1-L104
- key: page-transpose
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L1-L108
- key: page-gather
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-gather.md#L1-L128
- key: page-pad
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pad.md#L1-L104
- key: page-slice
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-slice.md#L1-L92
- key: page-split-expand
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-split-expand.md#L1-L119
- key: page-arithmetic
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-arithmetic.md#L1-L153
- key: page-activations
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L1-L295
- key: page-pooling
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L1-L214
- key: page-resize
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-resize.md#L1-L132
- key: page-normalization
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L1-L173
- key: page-reduce
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L1-L165
- key: page-softmax
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L1-L141
- key: page-reformat
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-reformat.md#L1-L158
- key: page-other
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-other.md#L1-L282
- key: pool-uncond-load
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L51-L87
- key: pad-smem-warp
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pad.md#L41-L76
- key: transpose-smem
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L31-L57
- key: resize-smem-coarsen
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-resize.md#L33-L96
- key: softmax-dim49
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L82-L101
- key: reduce-example
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L50-L73
- key: reformat-convert
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-reformat.md#L65-L118
- key: other-misc
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-other.md#L9-L273
- key: act-quant-fastpath
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L132-L151
- key: act-gelu-packed
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L221-L250
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- ppl-torch-operator-kernel-inventory
- PPL 算子页导航
- 62 类 PPL 算子
- Torch 适配算子总览
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: ppl-category-matrix-and-counts
  kind: doc
  section: PPL 类别矩阵与计数口径
  scope:
    platforms:
    - c500
  evidence:
  - opt-overview-full
  - opt-overview-ppl
  - catalog-full
  - catalog-stats
  locator: metax_kernelopt_wiki/wiki/operator-optimization.md#L1-L74; metax_kernelopt_wiki/wiki/ref/kernel-catalog.md#L1-L177; metax_kernelopt_wiki/wiki/ref/kernel-catalog.md#L7-L17
  note: operator-optimization.md:9 写 PPL 为 62 类 426 Kernels；页面把 15 个 PPL 专题页按内存操作（Concat 20、Transpose 19、Pad 6、Slice 10、Gather 系列 11、Split/Expand 12）、Arithmetic 45、激活 48、Pooling 43、Resize 39、Normalization 30、Reduce 16、Softmax 7、Reformat 97、其他 NN 28 列出（:11-44）。kernel-catalog.md:16-17 亦声明 ppl_opt_kernel_func.xlsx 为 426 原始记录/426 专题条目、63 文件/62 类，并列各文件的核函数数量与核心优化（:19-117）。三个口径并不完全一致（见“计数冲突与证据边界”），这里只记录源页声明与页面分类，不把总和当作已审计事实。
- id: torch-category-matrix-and-counts
  kind: doc
  section: Torch 类别矩阵与计数口径
  scope:
    platforms:
    - c500
  evidence:
  - opt-overview-ppl
  - catalog-full
  locator: metax_kernelopt_wiki/wiki/operator-optimization.md#L48-L55; metax_kernelopt_wiki/wiki/ref/kernel-catalog.md#L119-L164
  note: operator-optimization.md:48-55 写 Torch 为 29 类 232 原始记录/236 专题条目，分 4 页：CUDA Loops 146（CUDALoopsCopy/Arity0~5/Multiout/Highdim）、索引与 Scatter/Gather 25（IndexKernel/indexing_opt/ScatterGather/Indexing）、归一化与 Softmax 38（LayerNorm/GroupNorm/BatchNorm/Softmax）、其他 Torch 算子 27（Dropout/UpSample/DilatedMaxPool/TensorTopK/Shape/Reduce）。kernel-catalog.md:119-164 按不同分组给出明细：CUDA Loops 子项 64+46+9+6+5+4+3+2+2+1（合计 142，但节标题写 146）；Normalization 12+6+5=23；Softmax & Index 节含 PersistentSoftmax 9、Softmax 6、IndexKernel 12、Indexing Opt 7、ScatterGather 4、Indexing Backward 2（合计 40，把归一化/Softmax/索引三类 kernel 合列）；其他 16+3+3+2+2+1=27；catalog 四节之和 142+23+40+27=232（这是 catalog 表的行和，不等于 236 专题条目；catalog 分组与 4 个专题页的分组口径不同）。本卡 evidence 未引用 4 个 Torch 专题页原文（这些页实际存在于 manifest 中，Torch 适配细节见 torch-adapted-kernel-families 与 pytorch-aten-kernel-patterns）；manifest 不含 raw xlsx；卡内对 232/236/146/142 冲突做保留。
- id: reusable-pattern-index-by-page
  kind: doc
  section: 按页面的可复用模式索引
  scope:
    platforms:
    - c500
  evidence:
  - page-concat
  - page-transpose
  - page-gather
  - page-slice
  - page-split-expand
  - page-arithmetic
  - page-activations
  - page-pad
  - pool-uncond-load
  - page-resize
  - resize-smem-coarsen
  - transpose-smem
  - page-normalization
  - page-reduce
  - reduce-example
  - page-softmax
  - softmax-dim49
  - page-reformat
  - reformat-convert
  - page-other
  - other-misc
  - act-quant-fastpath
  - act-gelu-packed
  - pad-smem-warp
  locator: metax_kernelopt_wiki/wiki/operators/operator-concat.md#L1-L104; metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L1-L108; metax_kernelopt_wiki/wiki/operators/operator-gather.md#L1-L128; metax_kernelopt_wiki/wiki/operators/operator-slice.md#L1-L92; metax_kernelopt_wiki/wiki/operators/operator-split-expand.md#L1-L119; metax_kernelopt_wiki/wiki/operators/operator-arithmetic.md#L1-L153; metax_kernelopt_wiki/wiki/operators/operator-activations.md#L1-L295; metax_kernelopt_wiki/wiki/operators/operator-pad.md#L1-L104; metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L51-L87; metax_kernelopt_wiki/wiki/operators/operator-resize.md#L1-L132; metax_kernelopt_wiki/wiki/operators/operator-resize.md#L33-L96; metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L31-L57; metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L1-L173; metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L1-L165; metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L50-L73; metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L1-L141;
    metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L82-L101; metax_kernelopt_wiki/wiki/operators/operator-reformat.md#L1-L158; metax_kernelopt_wiki/wiki/operators/operator-reformat.md#L65-L118; metax_kernelopt_wiki/wiki/operators/operator-other.md#L1-L282; metax_kernelopt_wiki/wiki/operators/operator-other.md#L9-L273; metax_kernelopt_wiki/wiki/operators/operator-activations.md#L132-L151; metax_kernelopt_wiki/wiki/operators/operator-activations.md#L221-L250; metax_kernelopt_wiki/wiki/operators/operator-pad.md#L41-L76
  note: 各页的可复用模式概览（细节见相关专题卡，不在此复制）：Concat=thread_capacity 16/sizeof(T) 阶梯 + DivModFast + NHWC16 int8 无 padding；Transpose=SMEM tile[DIM][DIM+1] 消 bank conflict + float4 + 双 DivModFast + shift_rows/cols；Gather=Shared Memory 预载 input/indices + float4 + 索引预计算 + NHWC16/8 对齐与 unalign 逐字节回退；Pad=双 8KB shared ping-pong + Warp 行处理（4/16 lines）+ RIGHT_PAD 限制 + int8 双 buffer；Slice=float2/float4 + 3D grid(batch 放 blockIdx.z) + stride=2 索引特化 + opt_1/8/16；Split/Expand=Shared Memory 中转/缓存 + launch_bounds(512) + FusedSplit 融合 + 广播复制；Arithmetic=float4 + Host scale 预计算 + one_scalar 标量预加载 + first_shorter 拆 kernel；Activations=uint64 8×int8 / float4 + zero_point==0 特化 + Swish __builtin_expf/rcpf + GELU float4 16×int8 尾块；Pooling=中心值填充消条件 load + 模板特化 + 三重 DivModFast + TI/TL；Resize=SM Tiling（<16KB 才用）+ channel 粗化 16/8/4 + blocky DivModFast + transform_mode；Normalization=VPT + BlockDoubleReduceSum + FusedAddLayerNorm 双输出 + Torch 多版本；Reduce=16-lane 子组/64-lane mask + 2 元素/线程 + ELEMENT_PER_THREAD=16(≥32M) + ArgMax first/last；Softmax=三步法
    + VPT 跨行 + Warp Shuffle + dim 特化与 49 的不均匀 lane 分配；Reformat=uint64 unpack/convert/repack + format+type 单遍 + small_channel(<16)/unalign 回退；其他 NN=TopK/TriLu/CumSum/SplitActivation/Random/OneHot/EyeLike/RoIAlign/NMS/DeformConv/BGEMM/GemmInt8/Conv/Where/Reshape/Subpixel。
- id: count-conflicts-and-evidence-boundaries
  kind: doc
  section: 计数冲突与证据边界
  scope:
    platforms:
    - c500
  evidence:
  - opt-overview-full
  - opt-overview-ppl
  - catalog-full
  - catalog-stats
  - page-activations
  - page-reduce
  - evidence-manifest
  locator: metax_kernelopt_wiki/wiki/operator-optimization.md#L1-L74; metax_kernelopt_wiki/wiki/ref/kernel-catalog.md#L1-L177; metax_kernelopt_wiki/wiki/operators/operator-activations.md#L1-L295; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52; metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L1-L165
  note: 可复算的计数不一致（基于源页文本）：(1) operator-optimization.md:9 声明 PPL 426 Kernels，但其 15 行 PPL 表逐项相加为 431（20+19+6+10+11+12+45+48+43+39+30+16+7+97+28）；(2) kernel-catalog.md 的 PPL 章节标题相加为 430（内存操作 97 + Reformat 97 + Arithmetic 45 + Unary 48 + NN 123 + Reduce 16 + Conv 4），而其 PPL 表行逐项相加为 427（内存 81、Unary 38、NN 146 与各自标题 97/48/123 不等）；(3) Activations 页 tl;dr 与标题说 48 kernels，但分节与表格相加为 44（Swish6+ReLU7+LeakyReLU3+GELU2+QuickGELU4=22；hardsigmoid5+celu2+elu2+selu2+shrink2+thresholdedrelu2+cast1+isinf1+isnan1+unary_zero4=22）；(4) Torch 宣称 232 原始/236 专题，但 catalog 表行和 232，CUDA Loops 节标题 146 而子项和 142。证据边界：kernel-catalog.md:166-171 把 raw/ppl_opt_kernel_func.xlsx 与 raw/torch_opt_kernel_func.xlsx 列为原始文件，但本卡的本地证据清单只含 Markdown，不含 xlsx，无法回溯原始记录；19 个页面是代码级优化经验，不含 contracts/variants，也没有可核验的性能测量或源码 pin；所有“~50%”“~6×”等数字均为文档声明（未验证）。
---
# PPL/Torch 算子优化经验总览（62 类 PPL / 29 类 Torch）：类别矩阵、复用模式与计数口径

**直接结论：本卡是 19 个算子页的导航与计数口径说明，不替代各专题卡；PPL 宣称 426 与表项 431、catalog 430/427，Activations 48/44，Torch 232/236 与 146/142 均应并列保留冲突，不能挑一个数字当权威计数。**

本卡是源 wiki 算子页的导航与口径说明，不复制各页实现细节；需要按页查具体模式或反例时跳到对应专题卡，计数冲突和证据边界必须与结论一起读。

## PPL 类别矩阵与计数口径

`operator-optimization.md:9` 写 **PPL 62 类 426 Kernels**；其表格按 15 个专题页组织：

| 分组 | 专题页（源页声明 kernel 数） | 主要模式关键词 |
|---|---|---|
| 内存操作 | Concat 20 / Transpose 19 / Pad 6 / Slice 10 / Gather 系列 11 / Split-Expand 12 | 向量化、DivModFast、SM Tiling、thread_capacity |
| 算术运算 | Arithmetic 45 | float4、Host scale、DivModFast、融合 |
| 激活函数 | Activations 48（页内明细 44，见冲突） | uint64 8×int8、float4、zero_point 特化 |
| NN 算子 | Pooling 43 / Resize 39 / Normalization 30 / Reduce 16 / Softmax 7 / Reformat 97 / 其他 NN 28 | VPT、三步 Softmax、Warpshuffle、模板特化、SM Tiling |

`kernel-catalog.md:16-17` 声明 `ppl_opt_kernel_func.xlsx` 为 426 原始记录/426 专题条目，63 文件/62 类，并逐文件列核函数数量与核心优化（`:19-117`）。这些是源页声明，不是本仓复算后的权威计数。

## Torch 类别矩阵与计数口径

`operator-optimization.md:48-55` 写 **Torch 29 类 232 原始记录 / 236 专题条目**，分 4 页：

| 页 | 声明 kernels | catalog 分组明细（kernel-catalog.md:119-164） |
|---|---:|---|
| CUDA Loops | 146 | CUDA Loops 节：Copy 64、Arity2 46、Arity1 9、out2_arity4 6、Arity3 5、out2_arity1 4、Arity5 3、Highdim 2、Multiout 2、Arity0 1（和 142，节标题写 146） |
| 归一化与 Softmax | 38 | catalog 拆成两节：Normalization：LayerNorm 12、BatchNorm Backward 6、GroupNorm 5（和 23）；Softmax & Index：PersistentSoftmax 9、Softmax 6、IndexKernel 12、Indexing Opt 7、ScatterGather 4、Indexing Backward 2（和 40） |
| 其他 Torch 算子 | 27 | Shape(Cat) 16、Reduce 3、UpSample 3、DilatedMaxPool2 2、Dropout 2、TensorTopK 1（和 27） |

本卡 evidence 未引用 4 个 Torch 专题页原文；manifest 中实际包含 `torch/` 下这 4 页，需要 Torch 适配实现细节时跳到 [torch-adapted-kernel-families](torch-adapted-kernel-families.md)（MACA 分支/阈值/64-lane 算术）与 [pytorch-aten-kernel-patterns](pytorch-aten-kernel-patterns.md)（通用 ATen 结构）；manifest 不含 `raw/*.xlsx`。

## 按页面的可复用模式索引

| 页面 | 可复用模式（源页要点，细节见专题卡） |
|---|---|
| operator-concat 源页 | thread_capacity={1,8,16}/sizeof(T)、16 B 阶梯、NHWC16 int8 无 padding、SM 多输入 padding 回退 |
| Transpose | SMEM `[DIM][DIM+1]` 消 bank conflict、float4、双 DivModFast、shift_rows/cols、middle_trans |
| Gather 系列 | Shared Memory 预载 input/indices、float4 索引、GatherND offset 预计算两 kernel、unalign 逐字节回退 |
| Pad | 双 8 KB shared ping-pong、Warp 行处理（4 或 16 行）、RIGHT_PAD 限制、int8 双 buffer、LINES/LINE_SIZE 对齐 |
| Slice | float2/float4、3D grid 把 batch 放 blockIdx.z、stride=2 索引特化、opt_1/8/16 |
| Split/Expand | Shared Memory 中转/缓存、launch_bounds(512)、FusedSplit 融合 Split+Sigmoid+Mul、广播复制 |
| Arithmetic | float4、Host scale 预计算、one_scalar 标量预加载、first_shorter 拆 kernel |
| Activations | uint64 8×int8 通用模式、float4、zero_point==0 特化、Swish `__builtin_expf`/`__builtin_mxc_rcpf`、GELU float4 16×int8 尾块 |
| Pooling | 中心值填充消条件 load、模板特化、三重 DivModFast、TI/TL 策略、Max/Avg 取舍 |
| Resize | SM Tiling（输入 tile <16 KB 时用）、channel 粗化 16/8/4、blocky DivModFast、transform_mode |
| Normalization | VPT、BlockDoubleReduceSum、FusedAddLayerNorm 双输出、Torch 多版本分发 |
| Reduce | 16-lane 子组/64-lane mask、2 元素/线程、ELEMENT_PER_THREAD=16（≥32M）、ArgMax first/last |
| Softmax | 三步法、VPT 跨行、Warp Shuffle、dim 特化、dim=49 不均匀 lane 分配 |
| Reformat | uint64 unpack/convert/repack、format+type 单遍、small_channel(<16)/unalign_sc 回退 |
| 其他 NN | TopK/TriLu/CumSum/SplitActivation/Random/OneHot/EyeLike/RoIAlign/NMS/DeformConv/BGEMM/GemmInt8/Conv/Where/Reshape/Subpixel |

## 计数冲突与证据边界

**可复算的计数不一致：**

1. `operator-optimization.md:9` 声明 PPL 426 kernels，但其 15 行 PPL 表逐项相加为 **431**（20+19+6+10+11+12+45+48+43+39+30+16+7+97+28）。
2. `kernel-catalog.md` PPL 章节标题相加为 **430**（内存 97 + Reformat 97 + Arithmetic 45 + Unary 48 + NN 123 + Reduce 16 + Conv 4），而 PPL 表行逐项相加为 **427**（内存 81、Unary 38、NN 146 与标题 97/48/123 不等）。
3. Activations 页标题/tl;dr 说 **48** kernels，但分节与表格相加为 **44**（Swish 6+ReLU 7+LeakyReLU 3+GELU 2+QuickGELU 4=22；hardsigmoid 5+celu 2+elu 2+selu 2+shrink 2+thresholdedrelu 2+cast 1+isinf 1+isnan 1+unary_zero 4=22）。
4. Torch 宣称 232 原始记录/236 专题条目，catalog 表行和为 232；CUDA Loops 节标题 146，但子项和为 142。

**证据边界：**

- `kernel-catalog.md:166-171` 把 `raw/ppl_opt_kernel_func.xlsx` 与 `raw/torch_opt_kernel_func.xlsx` 列为原始文件位置；本地 manifest 证据清单只有 Markdown/代码文件，没有 xlsx，无法回溯原始记录。计数只以页面文本为准并列出冲突，不选边。
- 19 个页面都是代码级优化经验摘要，不含算子 contracts/variants，也没有可核验的源码 pin、编译产物或性能测量；“~50%”“~6×”“2~4×”等均为文档声明（未验证）。
- 本卡来源为本地源仓 Markdown，只保存相对路径、SHA-256 与行段；未运行任何代码。

## 相关专题卡

- [branchless-stencil-loads](../optimizations/branchless-stencil-loads.md)、[divmodfast](../optimizations/divmodfast.md)、[maca-divmodfast-and-reciprocal-pitfalls](maca-divmodfast-and-reciprocal-pitfalls.md)
- [vectorized-loads](../optimizations/vectorized-loads.md)、[ppl-int8-packed-elementwise-patterns](../optimizations/ppl-int8-packed-elementwise-patterns.md)
- [vpt-row-norm-softmax-dispatch](../optimizations/vpt-row-norm-softmax-dispatch.md)、[row-wise-norm-softmax-specialization](../optimizations/row-wise-norm-softmax-specialization.md)
- [data-movement-operator-patterns](../optimizations/data-movement-operator-patterns.md)、[ppl-thread-coarsening-patterns](../optimizations/ppl-thread-coarsening-patterns.md)
- [torch-adapted-kernel-families](torch-adapted-kernel-families.md)、[pytorch-aten-kernel-patterns](pytorch-aten-kernel-patterns.md)
