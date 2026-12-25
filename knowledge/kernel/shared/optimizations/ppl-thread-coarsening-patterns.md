---
type: Optimization
title: PPL/Torch 线程粗化：thread_capacity 字节阶梯、channel 维粗化与 VPT 跨行/归约语义
description: 源仓补充：Concat thread_capacity={1,8,16}/sizeof(T)（opt_16 每线程 16 B）与 Host 对齐选档；Swish 每线程 16 int8=2×uint64；Resize blockChannel=blockDim.x<<4（16 channel/thread）与 8/4 channel 变体及 occupancy 权衡；Softmax VPT 是每线程 VPT 条独立 outer_row（非 reduction 维粗化），LayerNorm VPT 是每线程 VPT 元素/归约维并行；Reduce 数据量≥32M 用 ELEMENT_PER_THREAD=16；Torch IndexKernel nv=nt*vt 与 idx+=nt；全部文档陈述无测量。
tags:
- task.optimization
- task.implementation
- topic.performance
- topic.memory
- topic.operators
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: concat-capacity
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-concat.md#L39-L39
- key: concat-variants
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-concat.md#L63-L82
- key: act-swish-16
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L58-L67
- key: resize-channel
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-resize.md#L42-L47
- key: resize-variants
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-resize.md#L77-L116
- key: softmax-vpt
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L28-L43
- key: norm-vpt
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L20-L39
- key: reduce-threshold
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L95-L95
- key: torch-index-coarsen
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-index-scatter.md#L38-L65
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- ppl-thread-coarsening-patterns
- thread_capacity
- PPL channel coarsening
- VPT row vs reduction
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: thread-capacity-byte-ladder
  kind: doc
  section: thread_capacity 字节阶梯与 Host 选档
  scope:
    platforms:
    - c500
  evidence:
  - concat-capacity
  - concat-variants
  - act-swish-16
  locator: metax_kernelopt_wiki/wiki/operators/operator-concat.md#L39-L39; metax_kernelopt_wiki/wiki/operators/operator-concat.md#L63-L82; metax_kernelopt_wiki/wiki/operators/operator-activations.md#L58-L67
  note: Concat opt_16 每线程容量 `thread_capacity = 16 / sizeof(T)`（operator-concat.md:39）；使用条件表（:63-71）定义 opt_1/opt_8/opt_16 分别取 {1,8,16}/sizeof(T)：opt_1 任意类型无对齐要求、不要求 top_idx 对齐（通用 fallback）；opt_8 sizeof(T)<=8、要求 8B 对齐与 top_idx 4X 对齐；opt_16 sizeof(T)<=16、要求 16B 对齐与 top_idx 4X 对齐（源页标为最佳路径）；另有 nhwc16_nopadding_int8_opt 与 sm_multi_input_padding_opt（不对齐/多输入+padding 用 Shared Memory 中转）。detail（:79-82）：sizeof(T)=1（int8）时 opt_16 每线程 16 元素，sizeof=2（half）8 元素，sizeof=4（float）4 元素；调用前需 Host 判断对齐并选版本，否则可能负优化（:71）。SwishQuant_int8_opt_16 每线程 16 int8，index*=16 后读 ip[0]/ip[1] 两个 uint64（activations:58-67）。这是设计点，无测量。
- id: channel-coarsening-resize
  kind: doc
  section: channel 维粗化与 occupancy 权衡
  scope:
    platforms:
    - c500
  evidence:
  - resize-channel
  - resize-variants
  locator: metax_kernelopt_wiki/wiki/operators/operator-resize.md#L42-L47; metax_kernelopt_wiki/wiki/operators/operator-resize.md#L77-L116
  note: Resize 示例 `blockChannel = blockDim.x << 4`（每线程 16 channel），`cid = (threadIdx.x + blockIdx.x * blockDim.x) << 4`，`blockWC = blockChannel * blockWidth`（resize:42-47）；变体矩阵（:77-84）：bilinear NHWC int8 sm_opt 16 channels/thread，bilinear NCHW float opt float4，bilinear NHWC float sm_opt float4，nearest NHWC int8 opt_8x 8 元素/线程，nearest NCHW float opt float4，bilinear NCHW int8 opt_4x 4 元素/线程。使用条件表（:92）说明 channels_per_piece 控制线程粗化，与 Occupancy 权衡、channel 越多粗化越多；:115 称每线程 16 channel 可减少约 16× 线程启动量。源页未给出 occupancy/耗时测量。
- id: vpt-semantics-softmax-vs-layernorm
  kind: doc
  section: Softmax 跨行 VPT vs LayerNorm 归约维 VPT
  scope:
    platforms:
    - c500
  evidence:
  - softmax-vpt
  - norm-vpt
  locator: metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L28-L43; metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L20-L39
  note: SoftmaxThreadImpl_opt 为每线程声明 max_val_t[VPT]、sum_val_t[VPT]、val[VPT*reduce_size]（softmax:28-30）；外层 j<VPT 对应 VPT 条独立 outer_line（每个 j 有自己的 max/sum 状态），内层 i<reduce_size 以 outer_stride 跨步（:33-43）——这里的 VPT 是“跨行/跨实例粗化”，不是 reduction 维粗化；源片段 :40 的 `copy_convert<VPT,...>(&input[index], &val[i * VPT])` 写入的是 VPT 元素块基址（`val` 声明为 `VPT*reduce_size`）；补 `+j` 反而会越界，真实异常是它被放在 `j` 循环内重复执行且 `index` 未体现 `j`，属片段索引/循环不一致。LayerNorm LayernormForward_fp16_Mutiples_VPT 用 inputLocal[VPT]，同一线程在一条 normalize_shape 行内串行累加 VPT 个元素到 loc.x/loc.y（sum 与 sum²），再 BlockDoubleReduceSum 归约（normalization:20-39）——这里的 VPT 是归约维上的每线程元素数。二者都叫 VPT 但改变并行/归约树的方式不同，选择时需分别评估。
- id: reduce-threshold-and-torch-index-coarsening
  kind: doc
  section: Reduce 阈值与 Torch 索引粗化
  scope:
    platforms:
    - c500
  evidence:
  - reduce-threshold
  - torch-index-coarsen
  locator: metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L95-L95; metax_kernelopt_wiki/wiki/torch/torch-index-scatter.md#L38-L65
  note: Reduce 使用条件表（operator-reduce.md:95）：数据量大（≥32M）时用 ELEMENT_PER_THREAD = 16 做线程粗化以减少线程数（源页未给不达标时的具体设置或测量）。Torch IndexKernel 示例（torch-index-scatter.md:38-65）：`nv = nt * vt`，`idx = nv * blockIdx.x + tid`，`#pragma unroll` 循环 i<vt，循环内 `if (idx < n)` 计算 offsets[3]（NARGS=3），循环末尾 `idx += nt`；这是一种固定 vt 的线程粗化/展开。源片段注释 :54 写“DivModFast 风格的除模运算”，但 :55-56 实际仍用 `linear_idx / size0` 与 `linear_idx % size0` 的普通除模，并未调用 DivModFast——保留该矛盾，不要按注释当成 DivModFast 示例。
- id: tension-and-evidence-boundary
  kind: doc
  section: 与既有建议的张力及证据边界
  scope:
    platforms:
    - c500
  evidence:
  - concat-capacity
  - resize-variants
  - softmax-vpt
  - reduce-threshold
  - evidence-manifest
  locator: metax_kernelopt_wiki/wiki/operators/operator-concat.md#L39-L39; metax_kernelopt_wiki/wiki/operators/operator-resize.md#L77-L116; metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L28-L43; metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L95-L95; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 源 wiki 的 16 B/thread 等档位是 kernel 变体设计点，页面没有给出扫描或测量；公开卡 thread-coarsening 记录的旧来源建议是每线程 2-4 元素或 32+ B/thread、16 B/thread 仅约 50-70% 峰值。两者应并列：设计点常数不是测量最优，具体取 16 B 还是 32+ B 需按目标 shape 做 A/B；粗化会减少 block 数、改变归约树并影响寄存器/occupancy，不能只看每线程元素数。本补充卡来自本地源仓 Markdown，未编译、未运行、无性能数字。
---
# PPL/Torch 线程粗化：thread_capacity 字节阶梯、channel 维粗化与 VPT 跨行/归约语义

**直接结论：thread_capacity 字节阶梯、channel 维粗化与 VPT 都是源页变体设计点而非测量最优；写代码前必须先区分 VPT 是“跨行”还是“归约维”语义，并保留 16 B/thread 与既有 32+ B/thread 建议的张力。**

本卡是公开卡 [thread-coarsening](thread-coarsening.md) 的补充：主卡保留公开来源的粗化原则与带宽包络；本卡记录本地源仓 `metax_kernelopt_wiki` 算子页中的具体粗化形态（thread_capacity、channel 维、VPT 语义），全部是文档设计点，不是测量结论。

## thread_capacity 字节阶梯与 Host 选档

Concat opt_16 的代码直接写出 `thread_capacity = 16 / sizeof(T)`（`operator-concat.md:39`），变体表（`:63-82`）把它展开成阶梯：

| 变体 | sizeof(T) | 对齐要求 | top_idx 对齐 | 适用 |
|---|---|---|---|---|
| `opt_1` | 任意 | 无 | 不要求 | 通用 fallback |
| `opt_8` | ≤ 8 | 8 B 对齐 | 4X 对齐 | 大部分情况 |
| `opt_16` | ≤ 16 | 16 B 对齐 | 4X 对齐 | 源页标为最佳路径 |
| `nhwc16_nopadding_*_int8_opt` | int8 | NHWC 16ch 对齐 | 无 padding | int8 量化推理 |
| `sm_multi_input_padding_opt` | 任意 | 不对齐 | 多输入 + padding | Shared Memory 中转 |

具体每线程元素数：`sizeof(T)=1`（int8）时 opt_16 处理 16 个元素，`sizeof=2`（half）8 个，`sizeof=4`（float）4 个。Host 必须在调用前检查指针对齐与 `sizeof(T)` 选版本，否则源页提示“可能负优化”（`:71`）。`SwishQuant_int8_opt_16` 在 `operator-activations.md:58-67` 也是每线程 16 个 int8：`index *= 16` 后用 `ip[0]`、`ip[1]` 两个 uint64 一次读 16 个 int8。

## channel 维粗化与 occupancy 权衡

Resize 的 int8 NHWC 示例：

- `blockChannel = blockDim.x << 4`（每线程 16 个 channel）；
- `cid = (threadIdx.x + blockIdx.x * blockDim.x) << 4`；
- `blockWC = blockChannel * blockWidth`（`operator-resize.md:42-47`）。

变体矩阵（`:77-84`）给出不同插值/格式的粗化：

| 插值 | 数据格式 | 版本 | 粗化 |
|---|---|---|---|
| bilinear | NHWC int8 | sm_opt | 16 channels/thread |
| bilinear | NCHW float | opt | float4 |
| bilinear | NHWC float | sm_opt | float4 |
| nearest | NHWC int8 | opt_8x | 8 元素/线程 |
| nearest | NCHW float | opt | float4 |
| bilinear | NCHW int8 | opt_4x | 4 元素/线程 |

源页 `:92` 明确 `channels_per_piece` 控制粗化并与 Occupancy 权衡（channel 越多粗化越多），`:115` 称 16 channel/thread 可减少约 16× 线程启动量；未给性能/occupancy 测量。

## Softmax 跨行 VPT vs LayerNorm 归约维 VPT

两个页面都使用“VPT”，但语义不同：

- **Softmax（跨行粗化）**：`SoftmaxThreadImpl_opt` 为每线程声明 `val[VPT*reduce_size]`、`max_val_t[VPT]`、`sum_val_t[VPT]`；外层 `j<VPT` 对应 VPT 条独立 `outer_line`（每个 j 独立 max/sum），内层 `i<reduce_size` 以 `outer_stride` 步进（`operator-softmax.md:28-43`）。VPT 增大的是每线程同时持有的行数，不是归约维长度。源片段 `:40` 的 `copy_convert<VPT, T, compute_t>(&input[index], &val[i * VPT])` 写入的是 VPT 元素块基址（`val` 声明为 `VPT*reduce_size`），补 `+j` 会越界；真实异常是它被放在 `j` 循环内重复调用且 `index` 只按 `outer_line` 计算、未体现 `j`，属片段索引/循环不一致。
- **LayerNorm（归约维粗化）**：`LayernormForward_fp16_Mutiples_VPT` 每线程持有 `inputLocal[VPT]`，在一条 `normalize_shape` 行内串行累加 VPT 个元素到 `loc.x`（sum）与 `loc.y`（sum²），随后 `BlockDoubleReduceSum<float>(loc.x, loc.y)`（`operator-normalization.md:20-39`）。VPT 增大每线程在归约维上的工作量，会改变部分和树与寄存器/occupancy 权衡。

因此写 kernel 或选型时必须说明 VPT 是“跨行”还是“归约维”：前者影响 outer 并行度与每线程寄存器，后者影响 reduction 深度、同步和 64-lane 归约正确性。

## Reduce 阈值与 Torch 索引粗化

- **Reduce**：`operator-reduce.md:95` 的使用条件表写“数据量大（≥32M）→ `ELEMENT_PER_THREAD = 16`”，即用线程粗化减少线程数；源页没有给出数据量阈值来源、小数据量设置或实测。
- **Torch IndexKernel**：`torch-index-scatter.md:38-65` 的示例为 `nv = nt * vt`、`idx = nv * blockIdx.x + tid`，`#pragma unroll` 的 `for (i < vt)` 内 `if (idx < n)` 计算 `offsets[3]`（`NARGS=3`），每轮末尾 `idx += nt`。注意 `:54` 注释称“DivModFast 风格的除模运算”，但 `:55-56` 实际仍执行 `linear_idx / size0` 与 `linear_idx % size0`，并不是 DivModFast 调用——这是源片段的注释/代码不一致。

## 与既有建议的张力及证据边界

- 源 wiki 的 16 B/thread 阶梯是变体设计点，没有扫描/测量；公开卡 [thread-coarsening](thread-coarsening.md) 记录的旧来源建议是每线程 2-4 元素或 32+ B/thread，并称 16 B/thread 仅约 50-70% 峰值。两者应并列，取 16 B 还是 32+ B 需在目标 shape 上 A/B，不能把设计点常数说成测量最优。
- 粗化减少 block 总数、改变部分和树并影响寄存器/occupancy；对 64-lane 归约/scan，粗化后必须重新检查 mask、active lane 与确定性（与 [reduction-bottleneck](../runbooks/reduction-bottleneck.md)、[warp-lane-assumption](../runbooks/warp-lane-assumption.md) 一致）。
- 本卡来源是本地源仓 Markdown，只有路径、SHA-256 和行段；没有编译产物、测试或性能数字。

## 相关卡

- [thread-coarsening](thread-coarsening.md)：公开主卡。
- [divmodfast](divmodfast.md)、[vectorized-loads](vectorized-loads.md)。
- [row-wise-norm-softmax-specialization](row-wise-norm-softmax-specialization.md)、[vpt-row-norm-softmax-dispatch](vpt-row-norm-softmax-dispatch.md)。
