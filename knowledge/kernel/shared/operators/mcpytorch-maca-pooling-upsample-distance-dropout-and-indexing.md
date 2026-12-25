---
type: Operator
title: 'mcPytorch MACA 原生算子族：池化/上采样、cdist wave 分派、Philox Dropout、Indexing 反向与 BatchNorm NHWC opt'
description: 'mcPytorch@eda08b2f 固定源码下 aten/src/ATen/native/cuda/maca_kernels 的十类原生 MACA 内核：AveragePool2d 反向向量化帧核（kH==dH、pad=0、vt<=8、h_t<=8、block=64）、DilatedMaxPool2d NHWC opt（nInputPlane<=512、单线程一通道、#else static_assert(0) 仅 MACA 编译）、UpSampleBicubic2d/Trilinear3d 的 float/ChannelsLast 快路径（channels%64==0、块 512）、cdist_forward_wave_opt 的 m<=256 与 r_size 二维 vec/swarp/line_perwarp 分派表、DistributionTemplates_opt 的 numel>=16384 与 numel<1M 两段 grid 策略、fused_dropout_kernel_vec_maca 的 VEC=8 与 __CUDA_ARCH__ 仅 NVIDIA 绑界、indexing_backward_kernel_opt/opt1 的 sliceSize/num_indices 阈值与 __half2/__nv_bfloat162 原子加、batch_norm_backward_kernel_opt0/opt1 的 sizes[1]==256 与 semaphore 末块归约；status draft，未编译、未上机。'
tags:
- task.implementation
- task.optimization
- task.lookup
- topic.operators
- topic.performance
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: avgpool-kernel
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/AveragePool2d_opt.cuh#L11-L170
  locator: aten/src/ATen/native/cuda/maca_kernels/AveragePool2d_opt.cuh
  role: implementation
- key: avgpool-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/AveragePool2d.cu#L469-L507
  locator: aten/src/ATen/native/cuda/AveragePool2d.cu
  role: constraint
- key: maxpool-kernel
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/DilatedMaxPool2d.cuh#L1-L89
  locator: aten/src/ATen/native/cuda/maca_kernels/DilatedMaxPool2d.cuh
  role: implementation
- key: maxpool-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/DilatedMaxPool2d.cu#L549-L605
  locator: aten/src/ATen/native/cuda/DilatedMaxPool2d.cu
  role: constraint
- key: upsample-bicubic-kernel
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/UpSampleBicubic2d_opt.cuh#L8-L155
  locator: aten/src/ATen/native/cuda/maca_kernels/UpSampleBicubic2d_opt.cuh
  role: implementation
- key: upsample-bicubic-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/UpSampleBicubic2d.cu#L222-L273
  locator: aten/src/ATen/native/cuda/UpSampleBicubic2d.cu
  role: constraint
- key: upsample-trilinear-kernel
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/UpSampleTrilinear3d_opt.cuh#L8-L85
  locator: aten/src/ATen/native/cuda/maca_kernels/UpSampleTrilinear3d_opt.cuh
  role: implementation
- key: upsample-trilinear-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/UpSampleTrilinear3d.cu#L299-L334
  locator: aten/src/ATen/native/cuda/UpSampleTrilinear3d.cu
  role: constraint
- key: distance-kernel
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/DistanceKernel_opt.cuh#L66-L226
  locator: aten/src/ATen/native/cuda/maca_kernels/DistanceKernel_opt.cuh
  role: implementation
- key: distance-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/DistanceKernel.cu#L256-L287
  locator: aten/src/ATen/native/cuda/DistanceKernel.cu
  role: constraint
- key: dist-template-kernel
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/DistributionTemplates_opt.cuh#L5-L60
  locator: aten/src/ATen/native/cuda/maca_kernels/DistributionTemplates_opt.cuh
  role: implementation
- key: dist-template-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/DistributionTemplates.h#L145-L206
  locator: aten/src/ATen/native/cuda/DistributionTemplates.h
  role: constraint
- key: dropout-kernel
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/Droupout.cuh#L19-L201
  locator: aten/src/ATen/native/cuda/maca_kernels/Droupout.cuh
  role: implementation
- key: dropout-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/Dropout.cu#L212-L338
  locator: aten/src/ATen/native/cuda/Dropout.cu
  role: constraint
- key: dropout-launch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/Dropout.cu#L470-L516
  locator: aten/src/ATen/native/cuda/Dropout.cu
  role: implementation
- key: indexing-kernel-opt0
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/Indexing_maca.cuh#L20-L163
  locator: aten/src/ATen/native/cuda/maca_kernels/Indexing_maca.cuh
  role: implementation
- key: indexing-kernel-opt
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/indexing_opt.cuh#L10-L182
  locator: aten/src/ATen/native/cuda/maca_kernels/indexing_opt.cuh
  role: implementation
- key: indexing-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/Indexing.cu#L704-L825
  locator: aten/src/ATen/native/cuda/Indexing.cu
  role: constraint
- key: norm-kernel
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/Normalization_opt.cuh#L14-L226
  locator: aten/src/ATen/native/cuda/maca_kernels/Normalization_opt.cuh
  role: implementation
- key: norm-kernel-opt1
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/Normalization_opt.cuh#L229-L407
  locator: aten/src/ATen/native/cuda/maca_kernels/Normalization_opt.cuh
  role: implementation
- key: norm-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/Normalization.cuh#L664-L793
  locator: aten/src/ATen/native/cuda/Normalization.cuh
  role: constraint
- key: env-context
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/Context_.h#L140-L196
  locator: aten/src/ATen/native/cuda/maca_kernels/Context_.h
  role: constraint
- key: warp-macro
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/headeronly/macros/Macros.h#L330-L365
  locator: torch/headeronly/macros/Macros.h
  role: header
aliases:
- mcPytorch MACA 池化上采样算子
- AveragePool2d_opt 反向帧核
- DilatedMaxPool2d NHWC opt
- UpSampleBicubic2d_opt 快路径
- cdist_forward_wave_opt 分派
- fused_dropout_kernel_vec_maca VEC8
- indexing_backward_kernel_opt1 阈值
- batch_norm_backward_kernel_opt0 semaphore
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: mcpytorch-avgpool2d-backward-frame
  operator: avg_pool2d_backward
  match:
    backend: mcpytorch-maca
    layout: contiguous
    dtype: [fp16, bf16, fp32]
    kernel_stride: 'kH==dH && kW==dW'
    padding: 0
    block_threads: 64
    vec_cols: 'vt<=8'
    rows_per_thread: 'h_t<=8'
  pending:
  - C500/C550 编译与正确性实测（含 kH==dH、pad==0 边界）
  - DilatedMaxPool2d NHWC opt 实测
  boundary: 'AveragePool2d 反向 opt 仅 USE_MACA 且 kH==dH、kW==dW、pad==0、H%kH==0、W%kW==0、2/4 字节 dtype、指针 4B 对齐时启用；DilatedMaxPool2d NHWC opt 限 nInputPlane<=512 且非 MACA 分支为 static_assert(0)。'
  semantics: '单次读 top_diff、向量化写回 h_t 行 × vt 列梯度块，block=64（1 个 MACA wave），每 (ph,pw) 只算一次。'
  fields:
    vec_cols: 'vt ∈ {1,2,4,8}'
    rows_per_thread: 'h_t ∈ {1,2,4,8}'
  evidence:
  - avgpool-kernel
  - avgpool-dispatch
  - maxpool-kernel
  - maxpool-dispatch
- id: mcpytorch-cdist-wave-opt
  operator: cdist_forward_wave
  match:
    backend: mcpytorch-maca
    dtype: [fp16, bf16, fp32]
    layout: contiguous
    m_max: 256
    m_multiple: 4
    wave_size: 64
  pending:
  - C500/C550 wave 分派表实测与 PYTORCH_DISABLE_CDIST_WAVE_OPT 回归
  boundary: 'is_opt_cdist_forward_wave 要求 BF16/Half/Float、连续、m<=256 且 m%4==0；按 m 区间与 r_size 相对 53*2^k 的档位选择 vec∈{4,2,1}、swarp=log2(组宽)、line_perwarp；block=C10_WARP_SIZE 在 MACA 宏下为 64；由 PYTORCH_DISABLE_CDIST_WAVE_OPT 关闭。'
  semantics: 'wave 内子组 shuffle-down 归约配合二维 vec/swarp/line_perwarp 分派表计算成对距离前向。'
  fields:
    r_size: '相对 53*2^k 档位选择 vec/swarp/line_perwarp'
  evidence:
  - distance-kernel
  - distance-dispatch
  - warp-macro
- id: mcpytorch-dropout-vec8
  operator: fused_dropout_vec
  match:
    backend: mcpytorch-maca
    vec_size: 8
    alignment_bytes: 32
    dtype: [fp16, bf16]
    rng: philox
    opt_numel_min: 16384
  pending:
  - C500/C550 32B 对齐与 Philox 序列实测
  - distribution_elementwise_grid_stride_kernel_opt 的 numel>=16384 与 trivial 1D 条件实测
  boundary: 'VEC=8 分支仅在 MACA 快速路径且 32B 对齐时可达；__CUDA_ARCH__>=350 的 launch bounds 守卫在 MACA 不生效；distribution opt 仅 numel>=16384、numel%8==0、trivial 1D 连续、data_ptr%4==0、非 same-rand 模式且未禁用 exp 优化时启用。'
  semantics: 'Philox 计数器生成随机数并执行 VEC=8 向量化 Dropout；calc_execution_policy_opt 在 numel<1M 时按 256*4 展开、否则按 SM 数封顶 grid。'
  fields:
    vec_size: '2 字节 dtype 的 can_vectorize_up_to_ 返回 8'
    launch_bounds: 'C10_LAUNCH_BOUNDS_2(256,4) 包在 __CUDA_ARCH__>=350 || defined(USE_ROCM) 守卫内'
  evidence:
  - dropout-kernel
  - dropout-dispatch
  - dropout-launch
  - dist-template-kernel
  - dist-template-dispatch
- id: mcpytorch-indexing-batchnorm-opt
  operator: indexing_backward_opt
  match:
    backend: mcpytorch-maca
    dtype: [fp16, bf16]
    slice_size_min: 96
    num_indices_min: 3328
    batch_norm_sizes1: 256
    batch_norm_min_plane: 1024
  pending:
  - C500/C550 sliceSize/num_indices 阈值与 BatchNorm NHWC 双块 semaphore 实测
  boundary: 'indexing_backward_kernel_opt 需 PYTORCH_ENABLE_INDEXING_BACKWARD_KERNEL_OPT 且 sliceSize%4==0、BF16/Half 二维输入；opt1 默认开启但需 sliceSize>=96 且 num_indices>=3328；BatchNorm NHWC opt 需 PYTORCH_ENABLE_OPT_BATCHNORM_NHWC、3D Half/BF16、sizes[1]==256、sizes[0]*sizes[2]>=1024 与全 4 字节对齐，否则回退。'
  semantics: 'Indexing_maca 用 __half2/__nv_bfloat162 做 atomicAdd，其他 dtype 通用重载 assert(false)；BatchNorm 双块路径用 staging + semaphore 末块归约。'
  fields:
    atomic_add: '__half2 / __nv_bfloat162；其他 dtype 为 assert(false)'
    semaphore: 'BatchNorm NHWC opt 末块归约同步'
  evidence:
  - indexing-kernel-opt0
  - indexing-kernel-opt
  - indexing-dispatch
  - norm-kernel
  - norm-kernel-opt1
  - norm-dispatch
variants: []
claims:
- id: pool-upsample-native
  kind: code
  section: 经典池化与上采样：向量写回与 NHWC 快路径
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - avgpool-kernel
  - avgpool-dispatch
  - maxpool-kernel
  - maxpool-dispatch
  - upsample-bicubic-kernel
  - upsample-bicubic-dispatch
  - upsample-trilinear-kernel
  - upsample-trilinear-dispatch
  locator: aten/src/ATen/native/cuda/AveragePool2d.cu#L469-L490
  note: 'AveragePool2d 反向 opt 仅在 USE_MACA 且 kH==dH、kW==dW、pad==0、高宽可整除、2/4 字节类型、指针 4 字节对齐时启用，block=64、每线程写 vt<=8 列 × h_t<=8 行；DilatedMaxPool2d NHWC opt 限 nInputPlane<=512，非 MACA 分支为 static_assert(0)；bicubic2d opt 限 float 且 NHWC 需 channels%64==0；trilinear3d opt 仅走 ChannelsLast3d。'
- id: cdist-wave-table
  kind: code
  section: 距离算子：cdist_forward_wave_opt 分派表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - distance-kernel
  - distance-dispatch
  - warp-macro
  locator: aten/src/ATen/native/cuda/maca_kernels/DistanceKernel_opt.cuh#L103-L166
  note: 'is_opt_cdist_forward_wave 要求 BF16/Half/Float、连续、m<=256 且 m%4==0；按 m 所在区间与 r_size 相对 53*2^k 的档位选择 vec∈{4,2,1}、swarp=log2(组宽)、line_perwarp；block=C10_WARP_SIZE 在 MACA 宏下为 64；由 PYTORCH_DISABLE_CDIST_WAVE_OPT 关闭。'
- id: rng-dropout-grid
  kind: code
  section: 随机分布与 Dropout：Philox 计数器与向量化边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - dist-template-kernel
  - dist-template-dispatch
  - dropout-kernel
  - dropout-dispatch
  - dropout-launch
  locator: aten/src/ATen/native/cuda/DistributionTemplates.h#L145-L206
  note: 'distribution_elementwise_grid_stride_kernel_opt 仅在 opt_expon 条件（numel>=16384、numel%8==0、trivial 1D 连续、data_ptr%4==0、非 same-rand 模式、未禁用 exp 优化）下替换通用核；calc_execution_policy_opt 在 numel<1M 时按 256*4 展开、否则按 SM 数封顶 grid。Dropout 的 VEC=8 分支仅在 MACA 快速路径开启且 32B 对齐时可达，__CUDA_ARCH__>=350 的 launch bounds 守卫在 MACA 不生效。'
- id: indexing-batchnorm-opt
  kind: code
  section: 索引反向与 BatchNorm NHWC opt 内核
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - indexing-kernel-opt0
  - indexing-kernel-opt
  - indexing-dispatch
  - norm-kernel
  - norm-kernel-opt1
  - norm-dispatch
  locator: aten/src/ATen/native/cuda/Indexing.cu#L704-L716
  note: 'indexing_backward_kernel_opt 需显式 PYTORCH_ENABLE_INDEXING_BACKWARD_KERNEL_OPT 且 sliceSize%4==0、BF16/Half 二维输入；opt1 默认开启但需 sliceSize>=96 且 num_indices>=3328；BatchNorm NHWC opt 需 PYTORCH_ENABLE_OPT_BATCHNORM_NHWC、3D Half/BF16、sizes[1]==256、sizes[0]*sizes[2]>=1024 与全 4 字节对齐，双块路径用 staging + semaphore 末块归约。'
- id: env-and-boundaries
  kind: code
  section: 未决问题与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - env-context
  - avgpool-dispatch
  - maxpool-dispatch
  - dropout-kernel
  - norm-dispatch
  locator: aten/src/ATen/native/cuda/maca_kernels/Context_.h#L150-L196
  note: '所有 opt 开关均通过 Context_.h 的 DEFINE_MACA_ENV_API_NE 暴露为 PYTORCH_* 环境变量（含 PYTORCH_DISABLE_EXPONTIAL_OPT 拼写）；部分 NVIDIA 架构守卫（__CUDA_ARCH__>=350）与 #else static_assert(0)、assert(false) 特化构成明确的编译/运行边界。'
---
# mcPytorch MACA 原生算子族：池化/上采样、cdist wave、Philox Dropout、Indexing 反向与 BatchNorm NHWC

本卡只覆盖 `mcPytorch@eda08b2f` 中 `aten/src/ATen/native/cuda/maca_kernels/` 下与元素级/归约/排序/Softmax/TopK 卡不重叠的十类原生 MACA 内核：池化、上采样、距离（cdist）、随机分布、Dropout、索引反向、批量归一化反向。同仓的向量化 arity 循环、64-lane 归约、Softmax/TopK/ScatterGather 见 [mcPytorch MACA 原生算子库：向量化 arity 分派、64-lane 归约、Softmax 特化与 TopK/Index 内核](../optimizations/mcpytorch-maca-native-elementwise-reduction-and-sorting.md)；硬件口径统一引用 [MetaX C500 (MXC500) hardware profile](../../../metax/hardware/guides/c500.md)。所有结论仅来自固定源码静态核读，**未在 C500/C550/C600-U 上编译或实测**。

## 核心结论

- **所有 opt 内核都是 `<xxx>.cuh` 放在 `maca_kernels/`、由上游 `.cu` 在 `#ifdef USE_MACA` 内分派**；每个开关都有对应的 `PYTORCH_*` 环境变量（由 `maca_kernels/Context_.h` 注册），可以逐算子 A/B 禁用回退原实现。开关名含源码拼写错误 `PYTORCH_DISABLE_EXPONTIAL_OPT`，文档与脚本必须按源码拼写。
- **AveragePool2d 反向 opt 是"单次读 top_diff、向量化写 h_t 行"的帧核**：仅当 `kH==dH && kW==dW && padH==0 && padW==0`、高宽整除核尺寸、2/4 字节 dtype 且输入/输出指针 4B 对齐时启用；`block=64`（恰好 1 个 MACA wave），每线程写 `vt∈{1,2,4,8}` 列 × `h_t∈{1,2,4,8}` 行，一个 `(ph,pw)` 梯度只算一次。
- **DilatedMaxPool2d 的 NHWC opt 是 MACA 独占编译路径**：`max_pool_forward_nhwc_opt` 仅在 `nInputPlane <= 512` 启用，`grid=(outW, outH, N)`、`block=(C)`、每线程一通道；非 `USE_MACA` 编译会撞上 `#else static_assert(0)`，说明该分支从未面向其他后端构建。
- **上采样只做 float 快路径与 ChannelsLast 布局**：Bicubic2D opt 仅在 `scalar_t==float` 且连续（NCHW，`block=512`）或 `ChannelsLast` 且 `C%64==0`（NHWC，每线程 4 通道、`vt=4`）时命中；Trilinear3D opt 把 8 角点打包进单线程，仅在 `ChannelsLast3d` 下命中且不限制 dtype（float/half/bf16 都走）。
- **cdist 的 MACA opt 是 wave 内分组归约的显式二维分派表**：前置条件 `m<=256 && m%4==0`，随后按 `m` 的 8 个区间 × `r_size` 相对 `53*2^k` 的档位选 `vec`、`swarp`、`line_perwarp`；`block = C10_WARP_SIZE` 在 MACA 宏定义下是 64，循环 `offset = swarp_pow>>1 ... 1` 的 shuffle-down 实际跨越的是 wave 内子组。
- **Dropout 的 VEC=8 内核是 MACA 特化但带 NVIDIA 架构守卫**：`can_vectorize_up_to_` 对 2 字节类型返回 8，`fused_dropout_kernel_vec_maca` 为 `VEC==8` 单独实例化；但两个内核的 `C10_LAUNCH_BOUNDS_2(256,4)` 都包在 `#if __CUDA_ARCH__ >= 350 || defined(USE_ROCM)` 内，MACA 下该守卫为假、launch bounds 不注入。`__syncthreads()` 位于 grid-stride 循环体内，每轮都做块同步。
- **Indexing 反向与 BatchNorm NHWC 的门槛很硬**：`indexing_backward_kernel_opt` 默认关闭（需 `PYTORCH_ENABLE_INDEXING_BACKWARD_KERNEL_OPT`）且只收 BF16/Half；`opt1` 默认开启但要求 `sliceSize>=96 && num_indices>=3328`；BatchNorm opt 要求 `sizes[1]==256`、`sizes[0]*sizes[2]>=1024`、3D NHWC 步长与 4B 对齐，否则全部回退。
- **Indexing_maca.cuh 的 `indexFuncLargeIndexAdd_2_2_true` 用 `__half2` / `__nv_bfloat162` 做 `atomicAdd`**，而对其他 dtype 的通用重载是 `assert(false)`；同文件其它 `*WithoutAssert` 内核把越界检查注释掉（`CUDA_KERNEL_ASSERT` 被注释），属于"调用方保证索引合法"的契约。

## 经典池化与上采样：向量写回与 NHWC 快路径

### AveragePool2d 反向：`avg_pool2d_backward_out_cuda_frame_opt`

入口在 `AveragePool2d.cu`，仅在 `MemoryFormat::Contiguous` 且 `USE_MACA` 下评估（`mcPytorch/aten/src/ATen/native/cuda/AveragePool2d.cu:469-507`）。启用条件：

`maca_likely(!get_maca_disable_avgpool_backward_opt()) && (sizeof(scalar_t)==2 || 4) && kH==dH && kW==dW && padH==0 && padW==0 && H%kH==0 && W%kW==0 && (uintptr_t)gradInput%4==0 && (uintptr_t)gradOutput%4==0`

核内没有 `pwstart/pwend` 双层循环，而是利用"核==步长且无 pad"退化：每个输出像素只对应一个 `(ph,pw)`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/AveragePool2d_opt.cuh:54-57`），因此先算一次 `gradient = top_diff[ph,pw] / divide_factor`，再沿 h 方向连续写 `h_t` 行（行间 `+width`）、每行按 `vt` 列向量写（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/AveragePool2d_opt.cuh:89-101`）。`divide_factor` 三选一：`divisor_override`（`use_divisor`）、`pool_size`（`count_include_pad`）、或裁剪后的有效窗面积 `(hend-hstart)*(wend-wstart)`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/AveragePool2d_opt.cuh:74-87`）。边界保护写成 `if (hstart < hend || wstart < wend)`，注意是"或"而非"且"，与"至少有一维有效"的语义一致；越界时 `gradient` 保持 0。

`launch_avg_pool2d_backward_out_cuda_frame_opt` 的向量宽度推导（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/AveragePool2d_opt.cuh:105-145`）：
- `vec = sizeof(scalar_t) > 2 ? 4 : 8`；只要 `kernel_w % vec != 0` 或 `width % vec != 0` 就 `vec/=2`，再检查 `top_diff` 指针对齐 `sizeof(scalar_t)*vec`，不对齐降为 1；
- `h_t = min(kernel_h, 8)`，只要 `kernel_h % h_t != 0` 或 `height % h_t != 0` 就折半；
- `grid.x = ceil(C * (H/h_t) * (W/vt) / 64)`，`grid.z = batch`，`block = 64`（模板参数 `nt=64`）。这意味着单 wave、每线程负责 `vt × h_t` 的写回块；`vt*h_t` 最大 64，写回带宽按连续 32B/16B 向量事务合并。

### DilatedMaxPool2d NHWC：`max_pool_forward_nhwc_opt`

仅在 `MemoryFormat::ChannelsLast` 且 `USE_MACA` 下评估：`if (nInputPlane <= 512 && !get_maca_disable_max_pool_nhwc_opt())`（`mcPytorch/aten/src/ATen/native/cuda/DilatedMaxPool2d.cu:549-565`）。核内 `c = threadIdx.x`（一通道一线程），`pw = blockIdx.x`、`ph = blockIdx.y`、`n = blockIdx.z`，索引按 NHWC 展开 `((n*H_pool+ph)*W_pool+pw)*C + c`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/DilatedMaxPool2d.cuh:23-28`）。起始窗用 `while(hstart<0) hstart+=dilation_h` 处理 padding，而不是 `max(hstart,0)` 后对齐 dilation——在 dilation>1 且 padding 非 dilation 倍数时两者结果不同，本内核对齐到 dilation 网格。`maxidx` 初始化为 `hstart*width+wstart`，比较条件 `(acc > maxval) || at::_isnan(val)`，输出 `top_mask` 存 `h*width+w`（行主序 NCHW 平面索引）。反向 `max_pool_backward_nhwc_opt` 用 `p_start/p_end` 反推覆盖该输入像素的所有池化窗，`top_mask[...] == h*width+w` 成立才累加（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/DilatedMaxPool2d.cuh:1-9`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/DilatedMaxPool2d.cuh:55-89`）。两核都带 `C10_LAUNCH_BOUNDS_1(1024)`（`CUDA_MAX_THREADS 1024`）。

> 编译边界：`DilatedMaxPool2d.cu:601-605` 在 `#else`（非 MACA）直接 `static_assert(0)`；由于 `#ifdef USE_MACA` 包住的是整个 `if/else` 判定，非 MACA 构建无法通过编译。这是"该文件只服务 MACA 分支"的硬证据，不能把该 opt 当成跨平台通用优化。

### UpSampleBicubic2d：NCHW 与 NHWC 两条 float 快路径

分派在 `UpSampleBicubic2d.cu`（`mcPytorch/aten/src/ATen/native/cuda/UpSampleBicubic2d.cu:222-273`）：

| 路径 | 判定条件 | 网格/块 | 向量与访存 |
|---|---|---|---|
| `upsample_bicubic2d_out_frame_opt` | `USE_MACA`、`numel>0`、`input/output is_contiguous()`、`scalar_t==float`、未设 `PYTORCH_DISABLE_UPSAMPLE_BICUBIC2D_OPT` | `grid=(ceil(outEl/512), C, N)`，`block=512` | 单像素一输出；内点 `in_x-1>=0 && in_x+2<W` 时一次 `LoadT=aligned_vector<float,4>` 取 4 邻点；边界逐点 clamp |
| `upsample_bicubic2d_out_frame_opt_nhwc<float,float,4>` | 同上但 `ChannelsLast` 连续、且 `C % 64 == 0`（源码注释：避免部分写） | `grid=(ceil(outEl*C/(512*4)), N, 1)`，`block=512` | 每线程 4 通道（`vt=4`），对 4 个 x 邻点各做一次 `VecT=aligned_vector<float,4>` 加载，输出 4 通道向量写 |
| `upsample_bicubic2d_out_frame`（通用） | 其余情况，或未定义 `USE_MACA` | `block=maxThreadsPerBlock(≤1024)` | `packed_accessor64`，无向量 |

核内在 `input_height==output_height && input_width==output_width` 时直接拷贝（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/UpSampleBicubic2d_opt.cuh:28-33`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/UpSampleBicubic2d_opt.cuh:99-104`）；注意拷贝分支用 `offsets_out` 下标读 `idata`，仅在同尺寸时与 `offsets_in` 相等，依赖该前置条件正确。4 个 y 行分别在 k=0..3 上算 `coefficients[k]=cubic_interp1d(...)`，再沿 y 方向做第二次 4 点三次插值（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/UpSampleBicubic2d_opt.cuh:46-72`）。

### UpSampleTrilinear3d：NDHWC 8 角点单线程

`UpSampleTrilinear3d.cu:299-334` 在 `USE_MACA`、`ChannelsLast3d` 连续、未设 `PYTORCH_DISABLE_UPSAMPLE_TRILINEAR3D_OPT` 时进入 `upsample_trilinear3d_out_frame_opt_NDHWC`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/UpSampleTrilinear3d_opt.cuh:8-85`）。`nelements = D_out*H_out*W_out*C`，`grid=(ceil(nelements/512), batch)`、`block=min(maxThreadsPerBlock,512)`，`C10_LAUNCH_BOUNDS_1(512)`。线程线性索引按 `c` 最快、再 `w2`、`h2`、`t2` 解码（NDHWC）；`t1r/h1r/w1r` 经 `area_pixel_compute_source_index<accscalar_t>` 后截断取整，末位用 `t1p=(t1<depth1-1)?1:0` 防越界，权重 `t1lambda = t1r-t1` 与 `t0lambda=1-t1lambda`，8 角点三线性加权。与 bicubic 不同，它不限制 `float`：`AT_DISPATCH_FLOATING_TYPES_AND2(Half, BFloat16, ...)` 全部可走。

## 距离算子：cdist_forward_wave_opt 分派表

`cdist_kernel_impl` 先调 `distance::is_opt_cdist_forward_wave(...)`，命中直接 return（`mcPytorch/aten/src/ATen/native/cuda/DistanceKernel.cu:256-287`）。前置条件（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/DistanceKernel_opt.cuh:103-120`）：

- `!PYTORCH_DISABLE_CDIST_WAVE_OPT`；三个张量 `numel>0`、同 dtype、连续；dtype ∈ `{BFloat16, Half, Float}`；`m = x1.size(-1) <= 256 && m % 4 == 0`。

随后是源码写死的二维表（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/DistanceKernel_opt.cuh:121-166`）。`swarp = log2(swarp_pow)`，`swarp_pow` 是每对 `(i,j)` 共享的 lane 子组宽度，`line_perwarp_pow` 是每 block 覆盖的行对数（grid.y 单位）：

| `m` 区间 | `r_size` 档位（`r_size` = `r1*r2`） | `vec` | `swarp_pow` | `line_perwarp*2^k` |
|---|---|---|---|---|
| `m<=4` | `>=53*64` / `[53*32,53*64)` / `[53*16,53*32)` / `[53*8,53*16)` / `[53*4,53*8)` / `[53*2,53*4)` / `<53*2` | 4 / 2 / 1 / 1 / 1 / 1 / 1 | 1 / 2 / 4 / 4 / 4 / 4 / 4 | 64 / 32 / 16 / 8 / 4 / 2 / 1 |
| `m<=8` | `>=53*32` / `[53*16,53*32)` / `[53*8,53*16)` / `[53*4,53*8)` / `[53*2,53*4)` / `<53*2` | 4 / 2 / 1 / 1 / 1 / 1 | 2 / 4 / 8 / 8 / 8 / 8 | 32 / 16 / 8 / 4 / 2 / 1 |
| `m<=16` | `>=53*16` / `[53*8,53*16)` / `[53*4,53*8)` / `[53*2,53*4)` / `<53*2` | 4 / 2 / 1 / 1 / 1 | 4 / 8 / 16 / 16 / 16 | 16 / 8 / 4 / 2 / 1 |
| `m<=32` | `>=53*8` / `[53*4,53*8)` / `[53*2,53*4)` / `<53*2` | 4 / 2 / 1 / 1 | 8 / 16 / 32 / 32 | 8 / 4 / 2 / 1 |
| `m<=64` | `>=53*4` / `[53*2,53*4)` / `<53*2` | 4 / 2 / 1 | 16 / 32 / 64 | 4 / 2 / 1 |
| `m<=128` | `>=53*2` / `<53*2` | 4 / 2 | 32 / 64 | 2 / 1 |
| `m<=256` | 恒定 | 4 | 64 | 1 |

（表头列 `line_perwarp*2^k` 即 `line_perwarp_pow`，行内依次为 k 从大到小的档位；`53` 是常量乘子，推测与 C500 104 AP / 每 AP 2 block 的占用目标相关，源码未注释，属未证实推断。）

内核（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/DistanceKernel_opt.cuh:66-102`）：
- `blockIdx.x = l`（batch 维）；`blockIdx.y * line_perwarp_pow` 为本次 block 负责的起始行对 `k`；`tid>>swarp` 得到行对内偏移（`k_tid`），`tid_in_swarp = tid - (tid>>swarp)*swarp_pow`；`if (k_tid >= r_size) return;`
- 每 lane 若 `tid_in_swarp*vec < m`，从 `x1[l*l1+i*m]` 与 `x2[l*l2+j*m]` 各读一个 `aligned_vector<scalar_t,vec>`，对 `|a-b|` 调 `F::inc(agg, |diff|, p)`；
- 归约：`for (offset = swarp_pow>>1; offset > 0; offset >>= 1) combine(agg, WARP_SHFL_DOWN(agg, offset))`，仅 `tid_in_swarp == 0` 写 `result[l*r_size + k_tid] = F::finish(agg, p)`。注意 `WARP_SHFL_DOWN` 的 down 语义要求 `tid_in_swarp` 在子组内递增，因此行对的 lane 布局是"连续 `swarp_pow` 个 lane"；当 `swarp_pow < 64` 时，一个 MACA wave 同时承载多个行对。
- 范数 functor：`zero` 累加 `diff != 0`；`one` 累加 `diff`（传入了 `abs`）；`two` 累加 `diff^2` 后 `device_sqrt`；`inf` 取 `max`；`p` 用 `std::pow(diff,p)`，`finish = pow(agg, 1/p)`。反向辅助 `lt_two/two/p/inf` 在 `dists` 结构里给出解析梯度（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/DistanceKernel_opt.cuh:28-54`）。

## 随机分布与 Dropout：Philox 计数器与向量化边界

### DistributionTemplates_opt：两段 grid 策略

`distribution_nullary_kernel` 先判定 `opt_expon`（`mcPytorch/aten/src/ATen/native/cuda/DistributionTemplates.h:145-165`）：

`!PYTORCH_ENABLE_SAME_RAND_A100 && !PYTORCH_DISABLE_EXPONTIAL_OPT && iter.is_trivial_1d() && iter.is_contiguous() && (sizeof(scalar_t)==4 || 2) && (uint64_t)iter.data_ptr(0) % 4 == 0 && numel >= 16384 && numel % 8 == 0`

命中时调用 `calc_execution_policy_opt(numel)`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/DistributionTemplates_opt.cuh:5-30`）：

- `numel < 128*8192 = 1,048,576`：`vec = max_generator_offsets_per_curand_call = 4`，`block = block_size_bound = 256`，`grid = ceil(numel/(256*4))`，`counter_offset = vec`；
- 否则：`block = 256`、`unroll = 4`，先按 `ceil(numel/(256*4))` 求 grid.x，再用 `maxThreadsPerMultiProcessor/256` 得 `blocks_per_sm`，把 `grid.x` 封顶为 `multiProcessorCount * blocks_per_sm`；`counter_offset = (ceil(numel/(block*grid.x*unroll)))*4`。

核 `distribution_elementwise_grid_stride_kernel_opt<scalar_t, accscalar_t, 4>`（`C10_LAUNCH_BOUNDS_2(256, 4)`）用 `aligned_vector<scalar_t,4>` 一次写 4 个样本，循环步长 `blockDim.x*gridDim.x*4`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/DistributionTemplates_opt.cuh:33-59`）。Philox 起始状态为 `curand_init(seed, idx, offset, &state)`，`idx = blockIdx.x*blockDim.x+threadIdx.x`；`dist_func(&state)` 一次返回 `float4`，`(&rand.x)[ii]` 映射到 4 个输出槽。注意 `counter_offset` 乘以 4 而不是乘 unroll 后的 16——因为 `curand4` 单次调用最大推进 4 个 offset（`mcPytorch/aten/src/ATen/native/cuda/DistributionTemplates.h:36-38`），而非 opt 路径的 `calc_execution_policy` 用 `unroll_factor` 折算（`mcPytorch/aten/src/ATen/native/cuda/DistributionTemplates.h:54-83`）。非 opt 路径在 MACA 下还支持 `PYTORCH_ENABLE_SAME_RAND_A100`（硬编码 108 个 SM × `2048/256`=8 blocks）与 `PYTORCH_ENABLE_SAME_RAND_CONF`（`CUDARandConfig::multi_processor_count()/maxthreads_per_multiprocessor()`，返回 -1 表示未设置）。

### fused_dropout_kernel_vec_maca：VEC=8、sync-in-loop 与 NVIDIA 守卫

`Droupout.cuh`（文件名拼写如此）先重载 `can_vectorize_up_to_`：2 字节类型且 `address % alignment_of<aligned_vector<scalar_t,8>> == 0` 时返回 8，其余回退上游 `can_vectorize_up_to`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/Droupout.cuh:6-16`）。`get_vector_size` 在 `USE_MACA` 下做快速路径选择（`mcPytorch/aten/src/ATen/native/cuda/Dropout.cu:212-249`）：

- 输入/输出/mask 都必须 `is_non_overlapping_and_dense()`，否则 `vec_size=1`；
- 若 `!PYTORCH_DISABLE_FAST_FUSED_DROPOUT_KERNEL && !PYTORCH_ENABLE_SAME_RAND_A100 && CUDARandConfig 未启用（mp/maxthreads 返回 -1）`，则 `vec_size = memory::can_vectorize_up_to_<scalar_t>(ptr)`（2B 类型可为 8，4B 类型按上游对齐可为 4/8）；否则 `optimal_vec_size = 16/sizeof(scalar_t)` 且 `min(...,4)`；断言 `vec_size <= 8`；
- 最后要求 `self/ret/mask` 的 `numel % vec_size == 0`，不得则折半直至 1。

两个内核实例（`VEC != 8` 与 `VEC == 8`）的差异（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/Droupout.cuh:19-109`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/Droupout.cuh:112-200`）：
- 共同：`idx = blockIdx.x*blockx + threadIdx.x`；循环 `linearIndex = idx*VEC; linearIndex < totalElements; linearIndex += gridx*blockx*VEC`；`rand.x = rand.x < p` 得到保留掩码，`r[ii] = src[ii] * mask * (1/p)`，`mask_t` 同步写出；`__syncthreads()` 在每个循环迭代末尾执行。
- `VEC∈{2,4}`：用 `gridxvec_loop_state` 在奇偶迭代复用 `rand.z/rand.w`，使每线程 `curand_uniform4` 调用次数与 `VEC` 无关地对齐；`VEC==2` 时只用 `rand.x/rand.y`。
- `VEC==8`：每轮固定调两次 `curand_uniform4`（`rand0` 覆盖前 4 个元素、`rand1` 覆盖后 4 个），不做状态复用。
- 两者模板头部的 `#if __CUDA_ARCH__ >= 350 || defined(USE_ROCM) C10_LAUNCH_BOUNDS_2(256, 4) #endif` 在 MACA 下不成立（`__CUDA_ARCH__` 在宿主 pass 未定义、`USE_ROCM` 未定义），因此 MACA 编译不会注入 `(256,4)` 的 launch bounds；这是从源码可直接判定的 NVIDIA 遗留守卫。

启动层：`dropout_cuda` 用 `block=256`，`grid.x = min(multiProcessorCount * (maxThreadsPerMultiProcessor/256), ceil(nelem/256))`；MACA 分支同样支持 `PYTORCH_ENABLE_SAME_RAND_A100`（`min(108*8, grid.x)`）与 `PYTORCH_ENABLE_SAME_RAND_CONF`；`counter_offset = (ceil(nelem/(256*grid.x*UNROLL))+1)*UNROLL`（`UNROLL=4`）（`mcPytorch/aten/src/ATen/native/cuda/Dropout.cu:470-516`）。`native_dropout_cuda` 在 `train==false` 或 `p==1` 时短路返回 clone/ones 或 zeros，只有训练路径进核；`dropout_cuda` 收到的是 `p1m = 1-p`，因此核内 `p` 实际是**保留概率**（`mcPytorch/aten/src/ATen/native/cuda/Dropout.cu:519-537`）。

## 索引反向与 BatchNorm NHWC opt 内核

### index_put 反向两条 opt 路径

`index_put_with_sort_kernel` 先做 `cub::radix_sort_pairs`（按 `linearIndex / sliceSize` 排序），然后在 `USE_MACA` 下判两个开关（`mcPytorch/aten/src/ATen/native/cuda/Indexing.cu:704-716`）：

- `is_opt`：`PYTORCH_ENABLE_INDEXING_BACKWARD_KERNEL_OPT`（**非默认**） && `src_.dim()==2 && src_.sizes()[1]==sliceSize` && `expandedValue.dtype ∈ {BFloat16, Half}` && `sliceSize % 4 == 0`；
- `is_opt1`：`!PYTORCH_DISABLE_INDEXING_BACKWARD_KERNEL_OPT1`（**默认开启**） && `src_.dim()==2 && src_.sizes()[1]==sliceSize` && `sliceSize % 4 == 0 && sliceSize >= 96 && num_indices >= 3328`。

`indexing_backward_kernel_opt`（`Indexing_maca.cuh`）布局为 `block=(warp_size,1)`、`grid=(ceil(num_indices/1), min(maxGridY, ceil(sliceSize/(warp_size*UNROLL))), min(max(1,nElemBefore), maxGridZ))`，`UNROLL` 由 `getVectorizedAlignment<at::BFloat16>(src_.data_ptr(), load_num)` 给出（8/4/2/1）（`mcPytorch/aten/src/ATen/native/cuda/Indexing.cu:723-780`）。核内按 `sorted_indices` 跳过重复行合并，`accumulate=false` 时跳过非末位重复索引；每轮循环加载 `SZ` 个 `opmath_t` 梯度（以及 accumulate 时加载旧权重），累加后向量写回（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/Indexing_maca.cuh:31-94`）。`z` 维对应 `nElemBefore` 外层维，`blockIdx.z` 以 `gridDim.z` 为步长循环。`indexing_backward_kernel_opt1` 用 `MemoryT` 结构体整体承载 `SZ` 个元素，`sliceSize < 192` 用 `unroll=2`，否则 `unroll=4`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/Indexing_maca.cuh:100-163`、`mcPytorch/aten/src/ATen/native/cuda/Indexing.cu:781-824`）。未命中时回退原核（`UNROLL=4, indices_per_block=4`）。

`indexing_opt.cuh` 是另一组面向 `index_put_`/`index_select` 的专用核（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/indexing_opt.cuh:10-131`）：
- `indexFuncLargeIndex_3_3_true_half`：三阶张量、索引维 3 的特化，3 次除法/取模解码 `(dim0,dim1,dim2)`，`val = source_data[srcOffset]*alpha` 交给 `op`；
- `indexFuncLargeIndexAdd_2_2_true`：按 dtype 拆成三个重载——Half 用 `vec_size=2` 的 `aligned_vector<Half,2>` + `atomicAdd(__half2*, value2)`；BFloat16 同理用 `__nv_bfloat162`；其余 dtype 的重载体是 **`assert(false)`**（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/indexing_opt.cuh:63-80`）。即 `2_2_true` 只对半精度有语义；
- `indexFuncSmallIndexWithoutAssert` / `indexFuncLargeIndexWithoutAssert` / `indexSelectSmallIndexWithoutAssert` / `indexSelectLargeIndexWithoutAssert`：外层小索引循环（`Small`）vs 线性索引展开（`Large`，`IndexIsMajor` 决定切片与索引谁在内层），全部把 `CUDA_KERNEL_ASSERT(dstIndex < dstAddDimSize)` 注释掉，越界将静默读写。

### BatchNorm 反向 NHWC opt：`sizes[1]==256` 的双块方案

入口 `batch_norm_backward_cuda_template`（`mcPytorch/aten/src/ATen/native/cuda/Normalization.cuh:664-793`）：

- 开关 `PYTORCH_ENABLE_OPT_BATCHNORM_NHWC`（默认关）；
- `cond0`：`input_` 与 `grad_out_` 都是 3D、Half 或 BFloat16、同 dtype、`sizes()[1]==256`、`sizes()[0]*sizes()[2]>=1024`，且步长满足 `stride(1)==1`、`stride(2)==256`、`stride(0)==256*sizes()[2]`，`grad_out` 同步长；
- `cond1`：`input` 与 `grad_output` 指针 `%4==0`。

分派几何：`vecsize_split=8`、`vecsize=4`、`MAX_BLOCK_SIZE_OPT=512`；`grid_x0 = min(reduction_size/512, 8*(1024/512)=16)`，`grid_x1 = min(grid_x0, C10_WARP_SIZE)`，`grid_x = max(grid_x1, 1)`；`blocks0=(grid_x, stride/8)`、`threads0=512`（`stride=256` → y 维 32 个 block）；`blocks1=(stride/4=64)`、`threads1=512`（`mcPytorch/aten/src/ATen/native/cuda/Normalization.cuh:697-712`）。若 `grid_x==1` 直接用 `batch_norm_backward_kernel_opt0`（单块完成 reduce + 写 grad_input/grad_weight/grad_bias）；否则分配 `staging_sum0/staging_sum1`（`blocks0.x * stride` 个 accscalar）与 `semaphores`（`blocks0.y` 个 int32，清零），先跑 `batch_norm_backward_kernel_opt1`（逐块归约 + 写 staging + `atomicAdd(semaphores[blockIdx.y],1)`，最后完成的块合并 staging 并写 grad_weight/grad_bias），再跑 `batch_norm_backward_kernel_grad_input_opt1`（`blocks2=(1, stride/4=64)`，读 staging 算 `proj_scale/grad_scale` 写 grad_input）（`mcPytorch/aten/src/ATen/native/cuda/Normalization.cuh:733-792`）。

两个核的归约都用 `C10_WARP_SIZE` 做一层 warp shuffle + 共享内存两层树（`shared0/shared1[C10_WARP_SIZE]`，`B::Tid()/B::Warps()/lid/wid`），在 MACA 下 `C10_WARP_SIZE` 被 `Macros.h` 定义为 64（`mcPytorch/torch/headeronly/macros/Macros.h:360-362`），因此 `for (offset=(C10_WARP_SIZE>>1); offset>0; offset>>=1)` 覆盖 64 lane；opt1 的 `shared0/shared1` 尺寸为 `C10_WARP_SIZE * vec_size`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/Normalization_opt.cuh:130-169`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/Normalization_opt.cuh:314-344`）。数值上，`proj_scale = dot_p * (1/N) * invstd^2`、`grad_mean = grad_output_sum/N`、`grad_scale = invstd * weight`，`tmp = (go - proj - grad_mean) * grad_scale`，`grad_weight = dot_p * invstd`，`grad_bias = grad_output_sum`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/Normalization_opt.cuh:171-225`）。

> 边界说明：`Normalization_opt.cuh` 里的 `batch_norm_backward_reduce_channels_last_kernel_opt` 通用模板同样是 `assert(false)`，只特化了 `<4,float,float,float>` 与 `<4,at::Half,float,float>`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/Normalization_opt.cuh:548-567`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/Normalization_opt.cuh:570-1012`），但当前 `Normalization.cuh` 的分派只使用 opt0/opt1/opt1_grad_input，未调用该 channels_last reduce 核——它是一个保留的旁路实现，BF16 调用会落入 `assert(false)`。

## 分派与 Shape-Regime 切换表

| 算子 / 内核 | Shape/Regime 或配置区间 | 硬件瓶颈（推断） | Tile/块/协议参数 | 调度/流水策略 | 源码切换条件 |
|---|---|---|---|---|---|
| AvgPool2d 反向 opt | `kH==dH, kW==dW, pad=0`，`H%kH==0, W%kW==0`，2/4B dtype，4B 对齐 | HBM 写回带宽（每 top_diff 写 `h_t*vt` 输出） | `block=64`，`vt∈{1,2,4,8}`，`h_t∈{1,2,4,8}` | 每线程一次读、`h_t` 行向量写 | `AveragePool2d.cu:470-477` + `PYTORCH_DISABLE_AVGPOOL_BACKWARD_OPT` |
| MaxPool2d NHWC 前向 opt | `ChannelsLast`，`nInputPlane<=512` | 每通道单线程，小 C 时并行度受 `C*H_out*W_out` 限制 | `grid=(outW,outH,N)`，`block=(C)` | 每线程扫 `kernel_h*kernel_w/dilation` 窗 | `DilatedMaxPool2d.cu:549-565` + `PYTORCH_DISABLE_MAXPOOL_NHWC_OPT`；非 MACA `static_assert(0)` |
| Bicubic2D opt | float，`numel>0`；NCHW 连续或 NHWC `C%64==0` | 访存为主（每输出 16 邻点读、可向量复用 4 点） | `block=512`，NCHW `grid=(ceil(el/512),C,N)`；NHWC 每线程 4 通道 `grid=(ceil(el*C/2048),N,1)` | 内点 4 点向量载入，边界标量 | `UpSampleBicubic2d.cu:222-260` + `PYTORCH_DISABLE_UPSAMPLE_BICUBIC2D_OPT` |
| Trilinear3D opt | `ChannelsLast3d`，任意浮点+half/bf16 | 访存（8 角点） | `block=512`，`grid=(ceil(DHW*C/512),N)` | 单线程 8 角点加权 | `UpSampleTrilinear3d.cu:299-319` + `PYTORCH_DISABLE_UPSAMPLE_TRILINEAR3D_OPT` |
| cdist wave opt | `m<=256 && m%4==0`，BF16/Half/Float 连续 | 短 m 时归约延迟受限、长 r 时并行度受限 | `block=64`，`grid=(L, ceil(r_size/line_perwarp_pow))`；`vec/swarp_pow/line_perwarp_pow` 查表 | 每行对 `swarp_pow` lane 加载 `vec` 元素后 shuffle-down | `DistanceKernel_opt.cuh:103-166` + `PYTORCH_DISABLE_CDIST_WAVE_OPT` |
| Distribution opt | trivial 1D 连续，`numel>=16384 && numel%8==0`，`ptr%4==0`，4B/2B | 随机数生成吞吐 + 写带宽 | `block=256`，每线程 4 样本；`numel<1M` 不封顶 grid，否则按 `SM*maxThreads/256` 封顶 | grid-stride ×4 向量写；Philox `curand4` | `DistributionTemplates.h:145-165,194-206` + `PYTORCH_DISABLE_EXPONTIAL_OPT` |
| Dropout vec | 三张量 non-overlapping-dense，`numel%vec==0`，对齐；2B 可 `VEC=8` | 随机数 + 读 src + 写 ret+mask 三流带宽 | `block=256`，`grid.x` 按 SM 封顶；`VEC∈{2,4,8}` | grid-stride；`VEC<8` 复用 `rand.z/w`，循环内 `__syncthreads` | `Dropout.cu:212-249,280-420` + `PYTORCH_DISABLE_FAST_FUSED_DROPOUT_KERNEL` |
| Indexing 反向 opt0 | 2D、`sliceSize%4==0`、BF16/Half、`PYTORCH_ENABLE_INDEXING_BACKWARD_KERNEL_OPT=1` | 散射写 + 排序后重复索引合并 | `block=(warp,1)`，`UNROLL∈{8,4,2,1}`（对齐推导） | 每 block 处理 1 个唯一 index，按 `grid.y` 分片 feature，`z` 循环外层维 | `Indexing.cu:708-780` |
| Indexing 反向 opt1 | 2D、`sliceSize>=96 && sliceSize%4==0 && num_indices>=3328`（默认开） | 同上 | `block=(warp,1)`，`unroll=4`（`sliceSize>=192`）或 2 | 结构体 `MemoryT` 整体 load/store | `Indexing.cu:712-715,781-824` + `PYTORCH_DISABLE_INDEXING_BACKWARD_KERNEL_OPT1` |
| BatchNorm 反向 NHWC opt | 3D Half/BF16、`C==256`、`N*HW>=1024`、NHWC 步长、4B 对齐 | 沿 `N*HW` 归约的带宽与同步；单块版避免 staging 写 | `block.x=512`，`blocks0.y=C/8=32`（多块）或 `blocks1=C/4=64`（单块） | 单块：warp+smem 树归约；多块：staging + `__threadfence` + `atomicAdd` 末块合并再写 grad_input | `Normalization.cuh:664-793` + `PYTORCH_ENABLE_OPT_BATCHNORM_NHWC` |

## 硬件约束方程与执行流

**资源与占用（以 C500 口径为参照，见 [c500.md](../../../metax/hardware/guides/c500.md)）**：
- 每 AP 2048 threads / 64 KiB shared / 131072×32-bit 寄存器；wave=64。`C10_WARP_SIZE` 在 MACA 编译宏下固定为 64（`mcPytorch/torch/headeronly/macros/Macros.h:360-362`），而 `csrc/core/...` 一类的上游常量（如 vLLM-metax 的 `WARP_SIZE=32`）是另一套逻辑口径——本仓所有使用 `C10_WARP_SIZE` 的 MACA 内核（cdist、BatchNorm opt、Indexing 的 warp 维）都按 64 设计。
- 源公式 `StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`（旧 Wiki 保守式，104 STREG → 7 waves/PEU）：本组内核均未写 `__launch_bounds__`（除 MaxPool 的 `C10_LAUNCH_BOUNDS_1(1024)` 与 Dropout 被守卫屏蔽的 `(256,4)`），实际驻留 wave 数取决于编译寄存器分配，本卡不做驻留断言。
- Block 上限 1024 threads；`AveragePool2d_opt` 固定 64（1 wave/block），`UpSample*/Bicubic/Trilinear` 512（8 waves/block），`Distribution/Dropout/Cdist` 256 或 64，`Normalization_opt` 512 一维块。
- Shared 用量：BatchNorm opt 的 `shared0/shared1[C10_WARP_SIZE*vec_size]` 为 `64*4*2*4B = 2 KiB`（opt1，accscalar=float），远低于 64 KiB；其余内核无静态/动态 shared。Indexing 与 cdist 无 shared。
- 波形量化：cdist 的 `line_perwarp_pow` 决定 `grid.y`，与 `block=64` 组合后每 block 恰 1 wave；当 `r_size` 小于 `line_perwarp_pow` 时大量 lane 早退，源码以 `k_tid >= r_size` 直接 return，不参与后段 shuffle。BatchNorm 多块路径 `blocks0=(≤64, 32)`，每 AP 64 KiB shared 允许 32 个 2 KiB block 同时驻留，但寄存器与 wave 上限才是约束。

**单轮迭代时序（以 `cdist_forward_wave_opt` 为例）**：

```
wave (64 lanes) 划分：[ row-pair p0 (swarp_pow lanes) | p1 | p2 | ... ]
  for lane in group:
      if (tid_in_swarp*vec < m):                      # 边界判
          load x1_vec, x2_vec (aligned_vector<vec>)   # 2×vec*sizeof 字节
          agg = Σ_{ii<vec} F::inc(agg, |a-b|, p)
      for offset = swarp_pow/2 .. 1:                  # 子组 shfl_down 树
          agg = combine(agg, WARP_SHFL_DOWN(agg, offset))
      if tid_in_swarp == 0:
          result[l*r_size + k_tid] = F::finish(agg, p)
```

**Dropout 单轮迭代时序（VEC=4/8）**：

```
idx = blockIdx.x*blockDim.x + threadIdx.x;  idx 映射到 curand(seed, idx, offset)
loop linear = idx*VEC; linear < total; linear += gridx*blockx*VEC:
    rand = curand_uniform4 (VEC<8 时奇偶轮复用 z,w)
    mask = rand < p;  r = src[linear+VEC] * mask * (1/p)
    vec load src -> vec store ret & mask
    __syncthreads()            # 每轮一次，跨 lane 收敛后才进入下一次
```

**BatchNorm 多块路径时序**：

```
all blocks (bx in [0, grid_x), by in [0, 32)):
   thread reduce over reduction_size (stride blockDim.x)
   warp shfl(C10_WARP_SIZE) + smem 树 -> sum0, sum1
   if tx==0: staging0[bx, by, :] = sum0; staging1[...] = sum1
   __threadfence(); __syncthreads()
   old = atomicAdd(&semaphores[by], 1); last = (old == grid_x-1)
   if last && warp0: 读回全部 bx 的 staging -> 再归约 -> 写 grad_weight/grad_bias/staging[0,by]
grad_input 块 (1, 64):
   grad_mean = staging0 * (1/N); proj_scale = staging1*(1/N)*invstd^2; grad_scale = invstd*weight
   逐行写 grad_input = (go - (x-mean)*proj_scale - grad_mean) * grad_scale
```

## Trick/陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| AvgPool 反向帧核：单 `(ph,pw)` 只读一次、写 `h_t` 行 × `vt` 列 | 省 top_diff 重复读与除法次数 | 依赖 `kH==dH && pad==0`、高宽整除；否则整算子回退 | 除法只做一次 `gradient = top/factor` 再广播，与逐元素除法同值（float 除法非结合但此处仅一次） | 不整除、有 pad、kernel!=stride、非 2/4B、指针不对齐、设置禁用环境变量 | kernel（maca_kernels） |
| MaxPool NHWC opt：`grid=(outW,outH,N)`、`block=C` | 省 shared mask 与二次写 | `C>512` 禁用；`C` 太小时 block 远小于 wave=64（欠占用） | `while(hstart<0) hstart+=dilation` 与 `max(0)` 语义在 dilation>1 时不同；`top_mask` 用 NCHW 平面索引而非 NHWC | C>512、`is_contiguous` 以外布局、禁用开关；非 MACA 无法编译（`static_assert(0)`） | kernel（maca_kernels）+ 编译边界 |
| Bicubic NHWC 每线程 4 通道向量化 | 省 16 邻点重复读，提升每字节事务率 | 要求 `C%64==0`（避免尾部部分写）；`vt=4` 下 `aligned_vector<float,4>` 仅 16B | `cubic_interp1d` 系数在 float 累加，4 通道逐 lane 相同的 `t_x/t_y`；同尺寸分支用 `offsets_out` 读 `idata`，依赖同大小 | 非 float、非连续/ChannelsLast、C 不是 64 倍数、禁用开关 | kernel（maca_kernels） |
| Trilinear NDHWC 单线程 8 角点 | 省 8 次独立任务调度 | 无 dtype 限制但每线程 8 次 gather，小 D 时 coalescing 差 | `int(t1r)` 截断取整 + `t1p` 最后索引钳制 | 仅支持 `ChannelsLast3d`；NCHW 回退通用核 | kernel（maca_kernels） |
| cdist 子组 `swarp_pow` + `vec` 查表 | 短 `m` 时提高 `r_size` 并行度，长 `m` 时拉宽向量 | 表是经验常量（53×2^k），未给推导；`m<=256` 且 `m%4==0` | `dists::p` 对 `std::abs` 差值做 `pow(diff,p)`；`zero` 用 `diff!=0`，`inf` 用 `max`；shfl_down 跨子组时 block=64 的 wave 语义依赖编译器 shfl 行为 | `m%4!=0`、`m>256`、非 3 种 dtype、非连续、`PYTORCH_DISABLE_CDIST_WAVE_OPT=1` | kernel（maca_kernels） |
| Distribution opt：`numel<1M` 不封顶 grid，否则 SM 封顶 + counter_offset 显式乘 4 | 大张量时减少 block 启动与 Philox 计数器冲突；小张量时避免 grid 不满 | 仅 trivial 1D 连续、numel 可被 8 整除且 ≥16384；2B dtype 也按 4-wide 写 | Philox counter 按 `ceil(numel/(block*grid*unroll))*4` 预留，保证每线程 `curand4` 不撞 offset；与 `same_rand` 模式互斥 | 非连续/有广播、numel 不满足、data_ptr 不对齐、`PYTORCH_DISABLE_EXPONTIAL_OPT` 或 `PYTORCH_ENABLE_SAME_RAND_A100` | kernel + grid 策略 |
| Dropout `VEC=8` + 32B 对齐向量化 | 省地址计算与访存指令数（2B 类型一次 16B） | 要求 `numel%vec==0` 且三张量 dense；`__syncthreads()` 每轮强制块内收敛 | `mask = rand < p` 用严格小于；`r = src*mask*(1/p)`；VEC=8 每轮固定两次 `curand4`（与 VEC=2/4 的复用策略不同），改变随机序列消费节奏 | 非 dense、未对齐、numel 余数、设置 `PYTORCH_DISABLE_FAST_FUSED_DROPOUT_KERNEL`；`same_rand` 模式退回 16B 上限 | kernel + 启动策略 |
| Indexing 反向：按排序后唯一 index 分发、`MemoryT` 结构体向量读写 | 省重复 index 读与逐元素地址计算 | `opt0` 默认关闭且仅 BF16/Half；`opt1` 有 `sliceSize>=96 && num_indices>=3328` 下限；`accumulate=false` 只保留末位重复 | `opmath_t` 累加后转回 `scalar_t`；`scale=1.0`；`indexFuncLargeIndexAdd_2_2_true` 仅 Half/BF16 有实现，其余 `assert(false)` | 小 `sliceSize`/小 `num_indices`、非 2D/不匹配 stride、dtype 不在白名单 | kernel + 运行时阈值 |
| BatchNorm NHWC opt：`C=256` 硬编码 + 单/双块二选一 + semaphore 末块 | 单块版省 staging/原子；多块版用并行块缩短长归约 | 仅 3D Half/BF16、`C==256`、`N*HW>=1024`、NHWC 步长、4B 对齐；`semaphores` 每调用 `torch::zeros` | `proj_scale = dot_p/N*invstd^2`，`grad_scale = invstd*weight`；`shared0/1` 按 `C10_WARP_SIZE=64` 分配；BF16 走 `batch_norm_backward_reduce_channels_last_kernel_opt` 模板会 `assert(false)`（当前分派未调用） | 非 C=256、非 NHWC 步长、非 3D、dtype 不符、未开开关、对齐失败 | kernel + 资源方程 |

## 源码证据（固定 HEAD）

`mcPytorch` HEAD = `eda08b2f4982b7009704c3d53bdcacfa402e74cb`（快照 `maca-deepdive-mcpytorch-eda08b2f`）。

| 文件（相对 `mcPytorch/`） | 行范围 | 关键内容 |
|---|---|---|
| aten/src/ATen/native/cuda/maca_kernels/AveragePool2d_opt.cuh | 11-170 | 帧核、vec/h_t 推导、`launch_avg_pool2d_backward_out_cuda_frame_opt` |
| aten/src/ATen/native/cuda/AveragePool2d.cu | 469-507 | USE_MACA 门控条件与 opt/通用二选一 |
| aten/src/ATen/native/cuda/maca_kernels/DilatedMaxPool2d.cuh | 1-89 | NHWC maxpool 前/反向 opt |
| aten/src/ATen/native/cuda/DilatedMaxPool2d.cu | 549-565 | `nInputPlane<=512` 门控与非 MACA `static_assert(0)` |
| aten/src/ATen/native/cuda/maca_kernels/UpSampleBicubic2d_opt.cuh | 8-155 | NCHW/NHWC bicubic 快路径与 4 点加载 |
| aten/src/ATen/native/cuda/UpSampleBicubic2d.cu | 222-273 | float/ChannelsLast/`C%64==0` 切换 |
| aten/src/ATen/native/cuda/maca_kernels/UpSampleTrilinear3d_opt.cuh | 8-85 | NDHWC 三线性 8 角点 |
| aten/src/ATen/native/cuda/UpSampleTrilinear3d.cu | 299-334 | ChannelsLast3d 门控 |
| aten/src/ATen/native/cuda/maca_kernels/DistanceKernel_opt.cuh | 66-226 | wave 分派表与归一化 functor |
| aten/src/ATen/native/cuda/DistanceKernel.cu | 256-287 | cdist opt 入口与回退 |
| aten/src/ATen/native/cuda/maca_kernels/DistributionTemplates_opt.cuh | 5-60 | 两段 grid 策略与 opt 核 |
| aten/src/ATen/native/cuda/DistributionTemplates.h | 145-206 | opt_expon 条件与分派 |
| aten/src/ATen/native/cuda/maca_kernels/Droupout.cuh | 19-201 | VEC=2/4/8 dropout 核与 NVIDIA 守卫 |
| aten/src/ATen/native/cuda/Dropout.cu | 212-338, 470-516 | `get_vector_size` 与启动/Philox 计数 |
| aten/src/ATen/native/cuda/maca_kernels/Indexing_maca.cuh | 20-163 | opt0/opt1 内核 |
| aten/src/ATen/native/cuda/maca_kernels/indexing_opt.cuh | 10-182 | 半精度向量原子加与 `assert(false)` 边界 |
| aten/src/ATen/native/cuda/Indexing.cu | 704-825 | opt 阈值与环境开关 |
| aten/src/ATen/native/cuda/maca_kernels/Normalization_opt.cuh | 14-226, 229-407, 548-1012 | BatchNorm opt0/opt1 与 channels_last 保留核 |
| aten/src/ATen/native/cuda/Normalization.cuh | 664-793 | `PYTORCH_ENABLE_OPT_BATCHNORM_NHWC` 门控与几何 |
| aten/src/ATen/native/cuda/maca_kernels/Context_.h | 140-196 | 全部 `PYTORCH_*` 环境开关注册 |
| torch/headeronly/macros/Macros.h | 330-365 | `USE_MACA` 下 `C10_WARP_SIZE 64` |

## 未决问题与验证边界

- **未编译**：以上结论全部来自固定 HEAD 静态阅读。未在 C500/C550/C600-U 上用 `mxcc` 编译 `maca_kernels/`，未核对实际生成的 SASS、寄存器占用、`shfl_down` 在 64-lane wave 子组上的语义以及 `__syncthreads()` 在 Dropout grid-stride 循环中的真实停顿代价。
- **未上机**：未运行 `torch.nn.functional.avg_pool2d` 反向、`max_pool2d` ChannelsLast、`upsample_bicubic2d/trilinear3d`、`torch.cdist`、`torch.distributions` 采样、`native_dropout`、`index_put_`、`batch_norm` 反向的数值/性能 A/B；各 `PYTORCH_*` 开关默认值与回退路径等价性未验证。
- **推断项**：cdist 表常量 `53` 的含义（推测与 AP 数/占用目标相关）源码无注释；`Bicubic2D` 同尺寸拷贝分支复用 `offsets_out` 读 `idata` 仅靠"尺寸相同"前置成立；`AvgPool` 的 `if (hstart < hend || wstart < wend)` 是"或"条件，与"窗至少有一维非空"的意图一致但未做边界单测。
- **已识别源码边界**：`#if __CUDA_ARCH__ >= 350 || defined(USE_ROCM)` 守卫在 MACA 下不注入 launch bounds；`DilatedMaxPool2d.cu` 非 MACA 分支 `static_assert(0)`；`Normalization_opt.cuh` 的 channels_last reduce 核在 BF16 下命中 `assert(false)` 模板且未被当前分派调用；`indexing_opt.cuh` 的 `2_2_true` 对非半精度 `assert(false)`；`*WithoutAssert` 内核关闭了越界断言。
- **跨卡参考**：采样/拒绝内核见 [MACA 采样与投机拒绝内核](./mcflashinfer-sampling-and-rejection-kernels.md)；同仓 arity/归约/Softmax/TopK 见 [mcPytorch MACA 原生算子库](../optimizations/mcpytorch-maca-native-elementwise-reduction-and-sorting.md)。
