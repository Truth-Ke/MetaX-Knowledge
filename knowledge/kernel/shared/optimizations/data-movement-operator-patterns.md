---
type: Optimization
title: 索引/布局算子通用优化模式：多维坐标解码、thread_capacity 阶梯、SMEM 布局变换与边界/对齐回退
description: 把 15 个 PPL 算子页中可跨厂商复用的数据搬运/索引映射模式汇编为通用卡：链式 DivModFast 多维坐标解算（idx→outer/inner→batch/h/w）、thread_capacity={1,8,16}/sizeof(T) 的每线程 16B 对齐与 top_idx 4X 对齐门控（不满足会负优化）、3D grid 将 batch 放 blockIdx.z、stride=2 索引特化、两 kernel offset 预计算（GatherND piece_offsets→gather）、SMEM tile/padding/越界填 0、小 channel/未对齐逐字节回退与 channel 粗化、format+type 单遍转换、打包逐元素 unpack→convert→repack 与 zero-point==0 快速路径、主路径/最后 block 尾块处理、模板几何特化。
tags:
- task.optimization
- task.implementation
- task.lookup
- topic.data_movement
- topic.operators
- topic.performance
- topic.quantization
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: page-concat
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-concat.md#L33-L71
- key: page-slice
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-slice.md#L36-L62
- key: page-gather
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-gather.md#L20-L97
- key: page-resize
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-resize.md#L33-L96
- key: page-reformat
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-reformat.md#L9-L151
- key: page-transpose
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L31-L100
- key: page-split-expand
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-split-expand.md#L20-L112
- key: page-activations-packed
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L11-L33
- key: page-activations-zero-point
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L110-L127
- key: page-activations-gelu
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L221-L250
- key: page-arithmetic
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-arithmetic.md#L40-L79
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- data-movement-operator-patterns
- 索引布局算子模式
- thread_capacity ladder
- multidim coordinate decode
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: coordinate-decode-grid-and-precompute
  kind: doc
  section: 坐标解码、grid 映射与索引预计算
  scope:
    platforms:
    - any
  evidence:
  - page-concat
  - page-slice
  - page-gather
  - page-transpose
  - page-split-expand
  locator: metax_kernelopt_wiki/wiki/operators/operator-concat.md#L33-L71; metax_kernelopt_wiki/wiki/operators/operator-slice.md#L36-L62; metax_kernelopt_wiki/wiki/operators/operator-gather.md#L20-L97; metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L31-L100; metax_kernelopt_wiki/wiki/operators/operator-split-expand.md#L20-L112
  note: 可复用模式：(1) 链式坐标解码：Concat opt_16 用 thread_capacity=16/sizeof(T)（每线程 16B）、tmp[16]、gstart=gid*thread_capacity，用 DivModFast(num_elems_inner_fast).divmod(gstart, outer_idx, inner_idx) 得内外坐标再算 top_idx（concat:32-57）；对齐门控表（:63-71）：opt_1 任意/无对齐（fallback）、opt_8 sizeof(T)<=8/8B 对齐/top_idx 4X、opt_16 sizeof(T)<=16/16B 对齐/top_idx 4X；Host 必须按 sizeof(T) 和对齐选变体，否则负优化。(2) Grid 映射：Slice 用 3D grid，blockIdx.z 直接索引 batch（避免 batch loop）；float2/float4 向量化；stride=2 特化把 src_wdt 写成 dst_wdt*2 + start_w 省去 stride 乘（slice:36-62）。(3) 索引预计算：GatherND 拆成 piece_offsets 预计算 kernel 与 gather_nd_opt 两 kernel；Gather 把 indices 批量搬入 Shared Memory（sm_indices[1024] 每线程 4 个，`threadIdx.x << 2`）并把 input 以 float4 搬入 sm_input[256]；NHWC int8 有 16/8 channel 对齐版本，未对齐走 kernel_copy_unalign 逐字节拷贝（gather:20-97）。(4) SMEM 转置：Transpose 用 share_val[DIM][DIM+1] 消 bank conflict，gridDim.z 跨步遍历 n_outer，越界写 0，shift_rows/cols 分步偏移，middle_trans_opt 用双 DivModFast + 线程粗化（transpose:31-100）。(5) Split/Expand：Split 用 sm_buffer[512*VPT] 与 launch_bounds(512)；FusedSplit
    融合 Split+Sigmoid+Mul；Expand 用 sm_cache[MAX_INNER_DIM] 缓存再广播（split-expand:20-112）。
- id: smem-layout-format-and-fallback
  kind: doc
  section: Shared Memory 布局、格式转换与回退路径
  scope:
    platforms:
    - any
  evidence:
  - page-resize
  - page-reformat
  - page-transpose
  - page-gather
  locator: metax_kernelopt_wiki/wiki/operators/operator-resize.md#L33-L96; metax_kernelopt_wiki/wiki/operators/operator-reformat.md#L9-L151; metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L31-L100; metax_kernelopt_wiki/wiki/operators/operator-gather.md#L20-L97
  note: 布局变换/回退模式：(1) Resize SM Tiling：bilinear 每个输出需 4 邻点、nearest 1 点，输入 tile 缓存到 sm_buffer[4096] float；仅当 iTileHeight*iTileWidth*channels*sizeof(T) < 16KB 才用 SM Tiling，大图回退直接全局内存；blockChannel=blockDim.x<<4（16 channel/thread），blocky_fast.divmod(blockIdx.z,n,by)，transform_mode 区分 half_pixel/align_corners；变体矩阵 bilinear NHWC int8 16ch/thread、nearest NHWC int8 opt_8x 8/thread、bilinear NCHW int8 opt_4x 4/thread、float 用 float4（resize:33-96）。(2) Reformat 97 kernels：CvtType 20 + CvtTypeTensor 30 + CvtFormatType 26 + Reformat 21；INT4B→FLOAT32 用 uint64 解包 4-bit，INT8→FLOAT16 用 uint64(8×int8)→float4，FLOAT32→FLOAT16 用 float4→half4；CvtFormatType/Reformat 可把 format+type 单遍完成（如 NCHW_fp32→NHWC_fp16）；small_channel(<16) 无法对齐 float4 走专门 small_channel_cvtformat/unalign_sc 路径；Shared Memory Tiling 用于 NHWC↔NCHW 等布局改变（reformat:9-151）。(3) 通用回退：不满足对齐/宽度时退到逐字节或标量 kernel（Gather unalign、Reformat small/unalign），不要让主路径为边界牺牲宽访问（gather:49-63、reformat:148-151）。
- id: packed-elementwise-and-tail-patterns
  kind: doc
  section: 打包逐元素模式、broadcast 与尾块处理
  scope:
    platforms:
    - any
  evidence:
  - page-activations-packed
  - page-activations-zero-point
  - page-activations-gelu
  - page-arithmetic
  - page-concat
  locator: metax_kernelopt_wiki/wiki/operators/operator-activations.md#L11-L33; metax_kernelopt_wiki/wiki/operators/operator-activations.md#L110-L127; metax_kernelopt_wiki/wiki/operators/operator-activations.md#L221-L250; metax_kernelopt_wiki/wiki/operators/operator-arithmetic.md#L40-L79; metax_kernelopt_wiki/wiki/operators/operator-concat.md#L33-L71
  note: 打包逐元素：uint64 一次读/写 8×int8（`#pragma unroll 8` 解包→_int82float→activate→_float2int8→pack），float 用 float4；zero_point==0 时可跳过 int8↔float 转换、用符号位判断（源称 ReLU ~6×，文档声明）；打包逐元素的主路径通常要求元素数可被 8 整除，尾部单独处理。GELU int8 用 float4 寄存器读 16×int8、`#pragma unroll 16`、block_dim_x<<4，最后一个 block（blockIdx.x == gridDim_x-1）用 strided 循环处理余数（activations:221-250）；Concat/Gather/Resize 等的尾块往往由最后 block 或 index 分界处理，主路径保持无边界分支或仅对齐门控（concat:63-71、resize:89-96）。Arithmetic one_broadcast_float4_opt 的片段仍用 `%`/`/` 求 inner_idx/outer_idx，签名含 first_shorter 但片段未拆分，说明主路径索引处仍可能是 DivModFast/拆 kernel 的优化点（arithmetic:40-79）。零热路径/尾部需用对齐偏移与长度边界做测试。
- id: applicability-inconsistencies-and-validation
  kind: doc
  section: 适用范围、源页不一致与验证
  scope:
    platforms:
    - any
  evidence:
  - page-slice
  - page-reformat
  - page-arithmetic
  - page-transpose
  - page-gather
  - page-concat
  - evidence-manifest
  locator: metax_kernelopt_wiki/wiki/operators/operator-slice.md#L36-L62; metax_kernelopt_wiki/wiki/operators/operator-reformat.md#L9-L151; metax_kernelopt_wiki/wiki/operators/operator-arithmetic.md#L40-L79; metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L31-L100; metax_kernelopt_wiki/wiki/operators/operator-gather.md#L20-L97; metax_kernelopt_wiki/wiki/operators/operator-concat.md#L33-L71; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 适用：连续/规则 stride 的索引、布局、格式转换、广播与逐元素量化 kernel；核心是先定对齐/宽度与主路径，再用回退处理小 channel、不对齐、尾块。源页不一致/限制：(1) Slice naive 签名有 start_h，但优化后 float2 片段只列 start_w 且 src 行索引直接 dst_hgt（未体现 start_h），需要按完整实现核对；(2) Reformat 称 small channel <16 无法对齐 float4，与部分源页把 16B 对齐当默认前提一致，但 small_channel 的具体阈值/布局未展开；(3) Arithmetic 的 first_shorter 参数与片段不符，且索引仍是普通 /、%；(4) Transpose 的 `DIM+1` 注释“不能被 32 整除”与 DIM=8/16/32 组合需按 bank 映射核算；(5) Gather sm_input[256] float4 与 sm_indices[1024] int 合计 4KB+4KB=8KB（按元素大小推算，源页未给预算）。本卡全部来自本地源仓 Markdown，没有编译/测试/性能数据；验证应对齐偏移 0/4/8/12、长度边界、未对齐与小 channel 回退、batch 维与尾部逐项对照参考实现。
---
# 索引/布局算子通用优化模式：多维坐标解码、thread_capacity 阶梯、SMEM 布局变换与边界/对齐回退

**直接结论：数据搬运/索引算子收益主要来自对齐主路径（float4/uint64/thread_capacity 阶梯）+ 坐标链式 DivModFast + SMEM 布局变换，并必须为小 channel/未对齐/尾块保留回退；不能把某页对齐特化当普适保证。**

本卡把本地源仓 `metax_kernelopt_wiki` 的算子页中可跨实现复用的数据搬运/索引映射模式汇编在一起；不复制具体 PPL 内核名/参数，细节与反例见各算子页及相关专题卡。需要 DivModFast 算法或边界细节时跳转 [divmodfast](divmodfast.md)，需要向量宽度/对齐/尾部规则时跳转 [vectorized-loads](vectorized-loads.md)，需要线程粗化档位与张力时跳转 [thread-coarsening](thread-coarsening.md)。

## 坐标解码、grid 映射与索引预计算

- **链式 DivModFast / thread_capacity**：Concat opt_16 用 `thread_capacity = 16 / sizeof(T)`、`tmp[16]`，`gstart = gid * thread_capacity`，调用 `num_elems_inner_fast.divmod(gstart, outer_idx, inner_idx)`，再由 `inner_idx`/`outer_idx`/`top_axis_width`/`axis_offset`/`concat_size` 计算 `top_idx`。Host 按对齐选变体：`opt_1` 无要求（fallback）、`opt_8` 要求 `sizeof(T)<=8` + 8 B 对齐 + top_idx 4X 对齐、`opt_16` 要求 `sizeof(T)<=16` + 16 B 对齐 + top_idx 4X 对齐；不满足对齐时源页提示“可能负优化”。int8 opt_16 每线程 16 元素、half 8、float 4。
- **3D grid 与 stride 特化**：Slice 把 batch 放 `blockIdx.z`，直接以 `blockIdx.z` 索引 batch 省去循环；float2/float4 向量化读写；`stride=2` 时把 `src_wdt = dst_wdt*2 + start_w` 特化，省去 runtime stride 乘法与参数。
- **offset 预计算（两 kernel）**：GatherND 拆成先算 `piece_offsets` 的 `gather_nd_offset_opt`，再用预计算偏移 gather 的 `gather_nd_opt`；Gather 把 indices 批量载入 Shared Memory（`sm_indices[1024]`，每线程 4 个，`threadIdx.x << 2`），input 以 `float4` 载入 `sm_input[256]`；NHWC int8 有 16/8 channel 对齐版本，未对齐走 `kernel_copy_unalign` 逐字节拷贝。
- **SMEM 转置**：Transpose 用 `share_val[DIM][DIM+1]` 加一列消除 bank conflict；`gridDim.z` 沿 `n_outer` 跨步；越界写 0；`shift_rows/shift_cols` 分步处理行/列偏移；`middle_trans_opt` 用双 DivModFast（stride0、stride1）加线程粗化与 float4。
- **SMEM 中转/缓存**：Split 用 `sm_buffer[512*VPT]` 与 `__launch_bounds__(512)`；FusedSplit 把 Split+Sigmoid+Mul 融合避免中间写回；Expand 用 `sm_cache[MAX_INNER_DIM]` 缓存一个 inner_dim 再广播到 expand_size。

## Shared Memory 布局、格式转换与回退路径

- **SM Tiling 门槛**：Resize 把输入 tile 缓存在 `sm_buffer[4096]` float；只有 `iTileHeight * iTileWidth * channels * sizeof(T) < 16KB` 才使用 SM Tiling，大图回退直接读全局内存。`blockChannel = blockDim.x << 4`（16 channels/thread），`cid = (threadIdx.x + blockIdx.x*blockDim.x) << 4`；`blocky_fast.divmod(blockIdx.z, n, by)` 解码 block 坐标；`transform_mode` 支持 `half_pixel`/`align_corners`。变体：bilinear NHWC int8 16ch/thread；nearest NHWC int8 opt_8x 8/thread；bilinear NCHW int8 opt_4x 4/thread；float 用 float4。
- **format + type 单遍与打包转换**：Reformat 97 kernels 分为 CvtType 20、CvtTypeTensor 30、CvtFormatType 26、Reformat 21。`INT4B→FLOAT32` 用 uint64 解包 4-bit；`INT8→FLOAT16` 用 uint64（8×int8）→ float4；`FLOAT32→FLOAT16` 用 float4→half4；CvtFormatType/Reformat 把布局与类型转换合成单遍（如 NCHW_fp32→NHWC_fp16）；布局改变用 Shared Memory Tiling。
- **小 channel/未对齐回退**：channel < 16 无法对齐 float4，走 `small_channel_cvtformat`/`unalign_sc` 等专用路径；Gather/Reformat 也保留 unalign/逐字节回退。原则是保持对齐主路径宽度，用小回退分支处理边界，而不是让主路径对所有情况加谓词。

## 打包逐元素模式、broadcast 与尾块处理

- **uint64 8×int8 / float4**：int8 一元激活通用模式为一次读 `uint64_t`（8 个 int8），`#pragma unroll 8` 解包→`_int82float`→激活→`_float2int8`→移位拼回，一次写回 `uint64_t`；float 用 `float4`（4×float）。主路径通常处理可被 8/16 整除的部分，尾部单独处理。
- **zero_point==0 快路**：源页称 zero_point 为 0 时可跳过 int8↔float 转换、用符号位判断 ReLU（文档声称 ~6×，未验证）。
- **GELU 16×int8 与最后 block 尾块**：`block_dim_x << 4`（16 元素/线程），`float4` 寄存器读 16×int8，`#pragma unroll 16`，`div_scale = 1.0/out_scale`；最后一个 block（`blockIdx.x == gridDim_x - 1`）用 `for (i = threadIdx.x; i < block_size; i += block_dim_x)` 的 strided 尾循环。其他算子也常用“最后 block/index 分界”处理尾块。
- **broadcast/算术反例**：Arithmetic 的 `one_broadcast_float4_opt` 用 float4 读写，但片段仍以 `%` 与 `/` 求 `inner_idx/outer_idx`，且带 `first_shorter` 参数却未展示拆分；这是可继续用 DivModFast 或拆 kernel 优化的位置（见 [divmodfast](divmodfast.md)）。

## 适用范围、源页不一致与验证

- **适合**：连续或规则 stride 的索引、布局变换、格式转换、broadcast、逐元素量化 kernel。
- **源页不一致/限制**：
  - Slice naive 签名有 `start_h`，优化后 float2 片段只列 `start_w` 且源行索引写 `dst_hgt`，需回查完整实现确认 start_h 处理；
  - Reformat 说 small channel <16 无法对齐 float4，但未展开完整布局与阈值；
  - Arithmetic 片段与 `first_shorter` 参数不符，索引未用 DivModFast；
  - Transpose 注释“DIM+1 不能被 32 整除”需结合 DIM=8/16/32 与 bank 映射核算；
  - Gather 的 `sm_input[256]` float4（4 KB）加 `sm_indices[1024]`（4 KB）合计约 8 KB，为按元素大小推算，源页未给预算。
- **验证建议**：覆盖指针对齐偏移 0/4/8/12、长度 `V*w-1/V*w/V*w+1`、未对齐与小 channel 回退、batch 维（blockIdx.z）、stride=2 特化与尾块；对每种路径与参考实现逐元素比对。
- 来源为本地源仓 Markdown，仅路径、SHA-256 与行段；无编译/测试/性能数据。

## 相关卡

- [divmodfast](divmodfast.md)、[thread-coarsening](thread-coarsening.md)、[vectorized-loads](vectorized-loads.md)、[ppl-int8-packed-elementwise-patterns](ppl-int8-packed-elementwise-patterns.md)
- [shared-memory-tiling](shared-memory-tiling.md)、[host-device-geometry-parity](host-device-geometry-parity.md)、[swizzling](swizzling.md)
