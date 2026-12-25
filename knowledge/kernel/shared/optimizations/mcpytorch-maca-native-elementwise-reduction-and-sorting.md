---
type: Optimization
title: 'mcPytorch MACA 原生算子库：向量化 arity 分派、64-lane 归约、Softmax 特化与 TopK/Index 内核'
description: '固定源码 mcPytorch@eda08b2f 的 aten/src/ATen/native/cuda/maca_kernels/ 39 个文件：LoopsUtils 波数/对齐工具与 CUDALoopsArity0/1/2 向量化分支、ReduceConfigMaca 的 split_warp/块高/CTA 分裂公式、PersistentSoftmax_maca 与 SoftMax.cuh 的 64-bit 掩码归约及 512/1024/dim49/dim32 特化、Welford LayerNorm/GroupNorm 分派、TensorTopK 两级排序、IndexKernelMaca/ScatterGatherKernel_maca 的 64-bit div/mod 与 shape 白名单；status draft，源码核验、未上机实测。'
tags:
- task.optimization
- task.lookup
- topic.operators
- topic.performance
- topic.data_movement
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mcpytorch-loops-utils
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h#L9-L112
  locator: aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h
  role: header
- key: mcpytorch-loops-utils-tail
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h#L225-L337
  locator: aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h
  role: header
- key: mcpytorch-cuda-loops
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/CUDALoops.cuh#L1168-L1175
  locator: aten/src/ATen/native/cuda/CUDALoops.cuh
  role: header
- key: mcpytorch-arity0
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity0.cuh#L44-L149
  locator: aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity0.cuh
  role: implementation
- key: mcpytorch-arity1
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity1.cuh#L67-L114
  locator: aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity1.cuh
  role: implementation
- key: mcpytorch-arity1-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity1.cuh#L751-L800
  locator: aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity1.cuh
  role: implementation
- key: mcpytorch-arity2-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity2.cuh#L6705-L6744
  locator: aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity2.cuh
  role: implementation
- key: mcpytorch-arity2-2d
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity2.cuh#L6780-L6860
  locator: aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity2.cuh
  role: implementation
- key: mcpytorch-reduce-utils
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh#L533-L732
  locator: aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh
  role: implementation
- key: mcpytorch-reduce-config
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh#L882-L1071
  locator: aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh
  role: implementation
- key: mcpytorch-reduce-interface
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/reduce_interface.cuh#L12-L35
  locator: aten/src/ATen/native/cuda/maca_kernels/reduce_interface.cuh
  role: implementation
- key: mcpytorch-reduce-cont
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/reduce_continuous_kernels.cuh#L113-L148
  locator: aten/src/ATen/native/cuda/maca_kernels/reduce_continuous_kernels.cuh
  role: implementation
- key: mcpytorch-reduce-imcont
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/reduce_imcontinuous_kernels.cuh#L267-L326
  locator: aten/src/ATen/native/cuda/maca_kernels/reduce_imcontinuous_kernels.cuh
  role: implementation
- key: mcpytorch-softmax-maca
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh#L1-L90
  locator: aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh
  role: implementation
- key: mcpytorch-softmax-specialized
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh#L228-L276
  locator: aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh
  role: implementation
- key: mcpytorch-softmax-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/PersistentSoftmax.cuh#L450-L650
  locator: aten/src/ATen/native/cuda/PersistentSoftmax.cuh
  role: implementation
- key: mcpytorch-softmax-cuh
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh#L57-L115
  locator: aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh
  role: implementation
- key: mcpytorch-softmax-cuh2
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh#L328-L451
  locator: aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh
  role: implementation
- key: mcpytorch-softmax-host
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/SoftMax.cu#L1182-L1232
  locator: aten/src/ATen/native/cuda/SoftMax.cu
  role: implementation
- key: mcpytorch-layernorm
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh#L24-L80
  locator: aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh
  role: implementation
- key: mcpytorch-layernorm-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh#L2071-L2247
  locator: aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh
  role: implementation
- key: mcpytorch-groupnorm
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh#L16-L65
  locator: aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh
  role: implementation
- key: mcpytorch-groupnorm-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh#L739-L848
  locator: aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh
  role: implementation
- key: mcpytorch-radixselect
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/SortingRadixSelect.cuh#L9-L119
  locator: aten/src/ATen/native/cuda/maca_kernels/SortingRadixSelect.cuh
  role: implementation
- key: mcpytorch-topk
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh#L177-L278
  locator: aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh
  role: implementation
- key: mcpytorch-topk-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh#L281-L413
  locator: aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh
  role: implementation
- key: mcpytorch-index
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/IndexKernelMaca.cuh#L4-L80
  locator: aten/src/ATen/native/cuda/maca_kernels/IndexKernelMaca.cuh
  role: implementation
- key: mcpytorch-index-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/IndexKernel.cu#L116-L135
  locator: aten/src/ATen/native/cuda/IndexKernel.cu
  role: implementation
- key: mcpytorch-scattergather
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh#L5-L113
  locator: aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh
  role: implementation
- key: mcpytorch-scattergather-dispatch
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/ScatterGatherKernel.cu#L164-L204
  locator: aten/src/ATen/native/cuda/ScatterGatherKernel.cu
  role: implementation
- key: mcpytorch-scattergather-pw
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh#L329-L369
  locator: aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh
  role: implementation
- key: mcpytorch-cudacontext
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/cuda/CUDAContext.cpp#L38-L67
  locator: aten/src/ATen/cuda/CUDAContext.cpp
  role: implementation
- key: mcpytorch-reduce-cuh
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/Reduce.cuh#L62-L70
  locator: aten/src/ATen/native/cuda/Reduce.cuh
  role: header
aliases:
- mcPytorch maca_kernels
- LoopsUtils getMaxWaveNum
- CUDALoopsArity2
- PersistentSoftmax_maca
- layer_norm_kernel_opt
- TensorTopK warpSortDescending
- SortingRadixSelect
- IndexKernelMaca ScatterGatherKernel_maca
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: vectorized-arity-dispatch
  kind: code
  section: 向量化 arity 分派：LoopsUtils 与 CUDALoopsArity*.cuh
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcpytorch-loops-utils
  - mcpytorch-loops-utils-tail
  - mcpytorch-cuda-loops
  - mcpytorch-arity0
  - mcpytorch-arity1
  - mcpytorch-arity2-dispatch
  - mcpytorch-cudacontext
  locator: mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h
  note: C10_WARP_SIZE 由运行时 warpSize 给出（MACA 为 64）；MAX_THREADS=8*C10_WARP_SIZE=512，getMaxWaveNum=mpc*8*4=32 wave/AP；Arity0 仅在 sizeof(res)∈{2,4}、N≥64Ki、block=1024、vec=8/4 时走 nullary 优化；Arity1 仅在 sizeof(res)==sizeof(arg0)、N 恰为 64Mi 或 1Gi 元素、block=512 时走向量路径（且 ip1 误取 data[0]）；Arity2 对连续张量走 launch_vectorized_kernel，非连续按 ndim=1..4 走大量特化内核（7621 行）。
- id: reduce-config-and-kernels
  kind: code
  section: reduce 家族：ReduceConfigMaca、连续/非连续 kernel 与全局归约
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcpytorch-reduce-utils
  - mcpytorch-reduce-config
  - mcpytorch-reduce-interface
  - mcpytorch-reduce-cont
  - mcpytorch-reduce-imcont
  - mcpytorch-reduce-cuh
  locator: mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh
  note: mnt_wrapper<T>::MAX_NUM_THREADS=512（complex<double> 256）；set_block_dimension 在 wave64 下默认 block_width=min(dim0_pow2,64)，split_warp 模式取 warp_size/4=16；shared_memory_size 按 reduce_type 分四式（imcontinuous half、transpose +1 padding、continuous +8、默认）；setReduceConfigMaca 的 values_per_thread 门限默认 16/256/height_multiple=16，imcontinuous+ndim2 改为 8/64 且 shape0≤256 时 height_multiple=1；global split 目标 grid=mpc*4；归约树用 warp_shfl_down（非 __reduce_*_sync），跨 block 用 mark_block_finished1 的 atomicAdd+semaphores。
- id: softmax-64lane-and-specializations
  kind: code
  section: Softmax 家族：64-bit 掩码归约与 shape 特化
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcpytorch-softmax-maca
  - mcpytorch-softmax-specialized
  - mcpytorch-softmax-dispatch
  - mcpytorch-softmax-cuh
  - mcpytorch-softmax-cuh2
  - mcpytorch-softmax-host
  locator: mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh
  note: PersistentSoftmax_maca 的 warp_reduce 对 float/__half 用 __reduce_max_sync/__reduce_add_sync(0xffffffffffffffff, ...)；dispatch_softmax_forward 要求 elements≤2048、>64 且 %64==0、warp_iterations 为 2 的幂、指针 4B 对齐；vec 2/4/8 分别分派 128/256/512/1024 及通用 opt2_nd；520..1016 步长 8 用 combine_load（middle_thread=elements/8-64-1）；dim49 与 dim32 各有专门 kernel（dim32 用逻辑 warp 4/8）；SoftMax.cuh 的 BlockReduce_opt<...,8/4/2/1> 用 64-bit 掩码归约 + float4/float2 读 shared，并用 __builtin_mxc_rcpf 做归一化。
- id: layernorm-groupnorm-welford
  kind: code
  section: LayerNorm / GroupNorm：Welford 单遍与 shape 门控
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcpytorch-layernorm
  - mcpytorch-layernorm-dispatch
  - mcpytorch-groupnorm
  - mcpytorch-groupnorm-dispatch
  locator: mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh
  note: WelfordOnlineSum/Combine 在 USE_MACA 下用 __builtin_mxc_rcpf 代替 1/count；LayerNorm 分派 cond0..cond4：N≤2*warp(128)、≤4*warp(256)、half&&≤8*warp(512) 走 wave1；float&&N≤2048、half&&N≤4096 走 pass1（threads=(warp_size, ceil(N/vec/warp_size))≤8，smem=3*pow2_y*sizeof(T_ACC)≤96B）；否则 generic vec=16/sizeof(T)。GroupNorm：vec_size=min(16/elem,8) 并整除 DxHxW；forward fused 的 block 从 64 翻倍到 ≤512；smem=max(block/64*sizeof(WelfordType), D*T_ACC*2)；特殊 DxHxW=40960&&HxW=4096 走 block512 kernel（elementPerThread=80）；backward 要求 vec*64≤HxW 且 block≤512；USE_MACA 下对齐检查放宽为 sizeof(T)<4?4:sizeof(T)。
- id: topk-radix-and-index-scatter
  kind: code
  section: TopK / RadixSelect / Index / ScatterGather：shape 白名单与死代码
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcpytorch-radixselect
  - mcpytorch-topk
  - mcpytorch-topk-dispatch
  - mcpytorch-index
  - mcpytorch-index-dispatch
  - mcpytorch-scattergather
  - mcpytorch-scattergather-dispatch
  - mcpytorch-scattergather-pw
  locator: mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh
  note: radixSelect_largest 按 sizeof*8-RADIX_BITS 步进逐 digit 统计；TensorTopK 的 warpSortDescending 把 index 放高 16 位、weight 放低 16 位，用 __shfl_xor_sync(MASK, ...) 做 bitonic；wave kernel 覆盖 dim_size 8/16/32/64（WARP 8/16/32/64，mask 0xff/0xffff/0xffffffff/0xffffffffffffffff），block kernel 先每 64-lane wave 排序再按 WARP=4/8/16/32 合并 k 个候选，仅覆盖 (128,k=2/4/8) 与 (256,k=2/4/8)；IndexKernelMaca 在核内用 int64_t `/` `%`；ScatterGatherKernel_maca 的 gather/scatter dim2 特化 block=64、vec 8→1，仅 Half/BF16 与 (out连续/index stride 0/8/s0%64==0) 等白名单；_scatter_gather_elementwise_kernel_opt_pw 无调用点。
- id: maca-pitfalls-and-trick-five-questions
  kind: code
  section: 资源方程、陷阱与 Trick 五问
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcpytorch-loops-utils
  - mcpytorch-reduce-config
  - mcpytorch-softmax-maca
  - mcpytorch-softmax-dispatch
  - mcpytorch-layernorm
  - mcpytorch-groupnorm-dispatch
  - mcpytorch-topk
  - mcpytorch-index
  locator: mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h
  note: Arity1 向量化分支 ip0/ip1 都取 data[0]，输入指针对齐未被检查；mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:8 的 kWarpSize=32 是遗留常量，实际归约走 C10_WARP_SIZE/WARP_SHFL_DOWN；IndexKernelMaca 的 64-bit div/mod、ScatterGather pw 内核无调用；GroupNorm USE_MACA 放宽对齐检查；C10_WARP_SIZE 为运行时 64，getMaxWaveNum=mpc*32 可按 AP 数自适应但 32 waves/AP 假设写死；SoftMax.cu packs_rem>0 有累积舍入误差注释。
---

# mcPytorch MACA 原生算子库：向量化 arity 分派、64-lane 归约、Softmax 特化与 TopK/Index 内核

## 适用边界与核心结论

本卡覆盖 `mcPytorch@eda08b2f4982b7009704c3d53bdcacfa402e74cb`（分支 `2.10.0-maca3.8.0`）的 `aten/src/ATen/native/cuda/maca_kernels/` 下 39 个原生文件，以及把这些文件接入 ATen 的 `CUDALoops.cuh`、`IndexKernel.cu`、`ScatterGatherKernel.cu`、`SoftMax.cu`、`PersistentSoftmax.cuh`、`layer_norm_kernel.cu`、`group_norm_kernel.cu`、`TensorTopK.cu` 钩子。C500 基础参数（104 AP、wave=64、64 KiB SMEM、131072×32-bit 寄存器、8 MiB L2、Slot 2/GVM/BSM）沿用 [c500](../../../metax/hardware/guides/c500.md) 与 [cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)，本卡不重复基础表。

- **wave 宽度是运行时的 64**：`at::cuda::warp_size()` 返回 `getCurrentDeviceProperties()->warpSize`（`mcPytorch/aten/src/ATen/cuda/CUDAContext.cpp:38-40`），在 MACA 上为 64；`C10_WARP_SIZE` 因此为 64。所有 `getMaxWaveNum = mpc*8*4`（32 wave/AP）与 `% C10_WARP_SIZE == 0` 的门控都按这个宽度工作。
- **`__reduce_*_sync(0xffffffffffffffff)` 出现在 Softmax/TopK 家族，不在 reduce 家族**：`PersistentSoftmax_maca.cuh` 与 `SoftMax.cuh`（及 `TensorTopK.cuh` 的一个 block 内 64-lane 排序调用）使用 64-bit 掩码；而 `reduce_continuous_kernels.cuh`/`reduce_imcontinuous_kernels.cuh` 用 `ops.warp_shfl_down` 的显式树归约。不要混用两套假设。
- **最大的体积来自 `CUDALoopsArity2.cuh`（7621 行）**：它把非连续 elementwise 按 ndim=1..4、broadcast/cast/transpose/interval 切成大量专用 kernel；连续路径统一落到 `launch_vectorized_kernel`。`Arity0/1` 的“优化”分支条件极窄且存在指针对齐检查缺陷（见陷阱）。
- **全部结论为源码级（source-reported）**，未在硬件上重编译或跑基准；文中阈值与资源方程均来自固定源码行号。

## 向量化 arity 分派：LoopsUtils 与 CUDALoopsArity*.cuh

### `LoopsUtils.h` 的运行时几何工具

| 函数/常量 | 公式/行为 | 证据 |
|---|---|---|
| `MAX_THREADS` | `8 * C10_WARP_SIZE`；wave64 下 = 512 | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:9-10` |
| `getMaxGridSize(grid_x_y, size, ratio=1)` | `max_wave_num = mpu * 8 * 4 * ratio`（mpu=`multiProcessorCount`）；选不超过 `max_wave_num/grid_x_y` 的 2 的幂，再按距离判据可能加倍 | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:12-25` |
| `getMaxBlockSize(dim_size)` | 取 `min(dim_size, MAX_THREADS)` 的 2 的幂（向上），若小于 warp 则抬到 `at::cuda::warp_size()` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:27-34` |
| `getSplitGridZ(s0,s1,s2)` | 以 128-bit 载入为单位：`max_load_size = warp_size*128`，`s0_bytes=s0*sizeof(dtype)*8`，若整除则 `split_z=max_load_size/s0_bytes`，再按 `s2 % split_z` 与 `max_wave_num` 调整 | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:42-68` |
| `getSplitGridZS(s0,s1,s2)` | 同上但 `max_load_size=128`，`vec=min(128/(8*sizeof(dtype)), s0)`，`split_z=warp_size/(s0/vec)` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:70-96` |
| `getVectorizedAlignment(ptr, alignment)` | 从 8 向下折半找能整除 `alignment` 的 `vec_size`；`sizeof(dtype)>2` 时 `min(4, vec)`；指针 `ip % (sizeof(dtype)*vec) == 0` 才返回 `vec`，否则 1 | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:98-112` |
| `getMaxWaveNum()` | `multiProcessorCount * 8 * 4`（C500 = 104×32 = 3328；单 AP 32 waves） | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:293-296` |
| `get_block_size(size0)` | 从 1024 开始整除折半，最小 `C10_WARP_SIZE` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:225-233` |
| `isArityContiguous` / `isArityLowContiguous` | 逐步累乘 `stride *= sizes[i].divisor`，判断各 arity 的 stride 是否等于 `DtypeBytes*累积`；low-contig 允许 stride 更大但要求 `strides[0] == DtypeBytes` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:317-357` |

`Loops.cuh` 提供 `gpu_kernel_maca_arity0/1/2/3/5`、`opmath_gpu_kernel_with_scalars_arity2` 与 `gpu_kernel_multiple_outputs_impl`（多输出仅在 `num_outputs==2 && (num_inputs==4 || num_inputs==1)` 做专用连续/低维优化）；`CUDALoops.cuh` 在 `USE_MACA && !USE_MACA_COPY` 下只包含 Arity0/1/2/3/5 与 Multiout 头（`mcPytorch/aten/src/ATen/native/cuda/CUDALoops.cuh:1168-1175`）。

### Arity0 / Arity1 / Arity2 的向量化门控

| Arity | 向量化入口条件 | 配置 | 证据 |
|---|---|---|---|
| 0（nullary） | `sizeof(res_t) ∈ {2,4}` 且 `maca_likely(!disable_nullary_opt)` 且 `N >= 1024*64`（65536） | `block_size = 1024`；`vec_size = sizeof(res)>2 ? 4 : 8`，按 `N % vec_size` 与 `data[0]` 地址对齐折半；grid=`ceil(N/(block*vec))`；按 vec=8/4/2/1 分派 `vectorized_elementwise_kernel_nullary_opt<1024, vec>` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity0.cuh:44-90`；kernel 见 `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity0.cuh:15-41` |
| 1（unary） | `sizeof(res_t) == sizeof(arg0)` 且 `sizeof ∈ {2,4}` 且 **`N == 64*1024*1024 || N == 1024*1024*1024`**（精确值）且 `!disable_vectorized_elementwise_unary_opt` | `block_size = 512`；`vec_size = sizeof(res)>2 ? 4 : 8`；`ip0`/`ip1` 都取 `data[0]` 做对齐判断；grid=`ceil(N/(512*vec))`；vec=8/4/2/1 分派 `vectorized_elementwise_kernel_unary_opt<512, vec>` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity1.cuh:67-114` |
| 2（binary） | 连续 + 非 dynamic_cast：无条件走 `launch_vectorized_kernel(numel, f, data)`；非连续：按 `ndim` 1/2/3/4 走特化 kernel，条件包括 `can_vectorize4`（三指针 %4==0）、`s0 % C10_WARP_SIZE == 0`、stride 精确匹配、dtype 组合（Float/Half/BFloat16/Char）、`sizeof(arg0_t)==4` 等 | `unroll_factor = sizeof(arg0_t) >= 4 ? 2 : 4`；block 多数 128，broadcast 用 `8*C10_WARP_SIZE`（512）或 `2*C10_WARP_SIZE`（128） | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity2.cuh:6705-6744`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity2.cuh:6780-6860` |

- `gpu_kernel_impl_maca_arity1/2` 都调用 `int arch = at::cuda::getMacaCurrentDeviceAbility()`（`getMacaCurrentDeviceAbility()` 返回 `major*10+minor`，`mcPytorch/aten/src/ATen/cuda/CUDAContext.cpp:61-67`），但在 `CUDALoopsArity1.cuh`/`CUDALoopsArity2.cuh` 中 `arch` 只在入口出现一次、后续未被引用——属于预留/未用变量（grep 全文件仅 1 处 `arch`）。
- **Arity2 的 2D broadcast 契约**：要求 `s0 >= C10_WARP_SIZE`（否则注释警告 “partial memory write and alignment fault”），`s0 % 4 == 0` 或 `s0 % 8 == 0`，推荐 block 为 `8 * C10_WARP_SIZE`；dtype 分支覆盖 `Float+Half/Float`、`Float+Float+Half/BFloat16`、`Float+Float+Bool` 等（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity2.cuh:6809-6855`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity2.cuh:7424-7463`）。
- **Arity1 的非连续特化**：`ndim==1` 走 `launch_legacy_kernel_maca_1_1`，`ndim==2` 有 `2_1_input_lowdim_contiuous`、`2_1_merge_half`（half 合并）、`2_1`、`3_1_transpose`，`ndim==3/4` 走 `3_1`/`4_1`；全部以 128 线程、`unroll_factor` 启动（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity1.cuh:751-800` 起的分派树）。

## reduce 家族：ReduceConfigMaca、连续/非连续 kernel 与全局归约

### 分派顺序（`reduce_interface.cuh`）

```text
get_reduce_kernel_type(iter, is_not_over_i32_scope):
  1) config_maca = setReduceConfigMaca(iter, ReduceContinuousKernel)
  2) if !disable_transpose && is_not_over_i32_scope
        && is_ndim_3_reduce_dims_1_transpose_all_continuous_case(...)
        -> ReduceContinuousTransposeKernel
  3) else if !disable_continuous && is_launch_continuous_reduce_kernel(...)
        && (config.should_block_x_reduce() || partial_continuous_case)
        -> ndim3_reduce_dims_2_case ? ReduceContinuousMultiReduceDimsKernel
                                    : ReduceContinuousKernel
  4) else if !disable_imcontinuous && is_launch_imcontinuous_reduce_kernel(...)
        -> ReduceImcontinuousKernel
  5) else: config_cuda = setReduceConfigCUDA(...)
        -> !config_cuda.should_global_reduce() ? ReduceNoStructKernel : ReduceOriginKernel
```

证据：`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_interface.cuh:12-35`；所有 disable 开关由 `at::maca::get_maca_disable_*` 环境闸门控制。

### `ReduceConfigMaca` 的配置与资源公式

| 项 | 规则 | 证据 |
|---|---|---|
| 线程上限 | `mnt_wrapper<T>::MAX_NUM_THREADS = 512`；`mnt_wrapper<c10::complex<double>>::MAX_NUM_THREADS = 256` | `mcPytorch/aten/src/ATen/native/cuda/Reduce.cuh:62-70`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:644-648` |
| `set_block_dimension` | `block_width = min(dim0_pow2, split_warp ? warp_size/4 : warp_size)`；`block_height = min(dim1_pow2, max_num_threads/block_width)`；`block_width` 再受 `max_num_threads/block_height` 约束；当 `shared_memory_size() >= sharedMemPerBlock && block_height > 1` 时 `block_height /= 2`（`block_width` 重算被注释掉） | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:644-676` |
| `shared_memory_size()` | 无 y 归约且（无 x 归约或 `block_width <= warp_size`）且非 transpose → 0；Imcontinuous → `elem_bytes*(block_width*block_height/2)*output_vec_size + 8`；Transpose → `elem_bytes*(block_width+1)*block_height`；Continuous → `elem_bytes*block_width*block_height*output_vec_size + 8`；默认 → `elem_bytes*block_width*block_height*output_vec_size` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:693-720` |
| `is_split_warp` | `!get_maca_disable_reduce_split_warp() && ((reduce_type==Imcontinuous && ndim==2) || reduce_type==Continuous) && shape[0] <= 256`；wave64 下 `block_width` 上限 16 | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:899-901`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:659-666` |
| 向量化（input/output） | 最快维 stride == sizeof(scalar_t) 时：ndim3 reduce1 的短输入（≤4 元素、4B）优先 vec3 或 `get_vec_size`；`reduction_on_fastest && dim0>128 && num_reduce_dims==1` → `vectorize_input=true, input_vec_size=get_vec_size(dim0, elem)`；ndim3 reduce2 → `input_vec_size=get_output_vec_size(shape[0], elem)`；非最快维归约 → `output_vec_size=get_output_vec_size(dim0, elem)` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:968-1002` |
| 块内 y/threshold | 默认 `min_values_per_thread=16, max_values_per_thread=256, height_multiple=16`；`Imcontinuous && ndim==2` 改为 8/64，且 `shape[0] <= 256` 时 `height_multiple=1`；`values_per_thread >= block_height*height_multiple || >= max_values_per_thread` 时 `input_mult[1]=split_input(block_height)`，否则 `output_mult[1]=split_output(block_height)` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:1023-1046` |
| 跨 CTA 分裂 | `target_grid_size = multiProcessorCount * 4`（C500 = 416）；仅当 `input_mult[1] != 0 && values_per_thread >= max_values_per_thread && grid <= target_grid_size` 时计算 `ctas_per_output = max(min(div_up(target,grid), div_up(vpt,min_vpt)), div_up(vpt,max_vpt))`；>1 才设 `input_mult[2]` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:1048-1069` |

### 连续/非连续归约 kernel 与全局归约

- **连续 kernel**：`reduce_continuous_kernels.cuh` 在 `dim_x > C10_WARP_SIZE` 时先用 shared 做 `offset = dim_x>>1` 直到 `C10_WARP_SIZE` 的树归约，再 `for (offset=1; offset<dim_x; offset<<=1) ops.warp_shfl_down_no_struct(...)`；`should_block_y_reduce` 时用 shared 归约 `blockDim.y`；`gridDim.y > 1` 时写 `cta_value/cta_idx`，`mark_block_finished1(semaphores)` 判定最后完成的 block，再由前 64 线程按 `gridDim.y` 步长 re-read 并 `warp_shfl_down` 合并（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_continuous_kernels.cuh:113-148`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_continuous_kernels.cuh:176-216`）。
- **非连续 kernel**：`wave_size = C10_WARP_SIZE`（若 `block_size < C10_WARP_SIZE` 则取 `block_size`，若 `blockDim.x > wave_size` 则取 `blockDim.x`）；`warp_y_lane = wave_size / blockDim.x`，`warp_id = threadIdx.y / warp_y_lane`；跨 y 归约先 shared→再 `offset = wave_size>>1; offset >= blockDim.x` 的 shuffle（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_imcontinuous_kernels.cuh:267-326`）。
- **全局归约信号量**：`mark_block_finished1` 用 `__shared__ bool` + `threadIdx.x==0 && threadIdx.y==0` 的 `atomicAdd(&semaphores[blockIdx.x], 1)`，与 `gridDim.y - 1` 比较后广播（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:1190-1202`）。
- **与 64-bit 掩码的关系**：reduce 家族没有使用 `__reduce_add_sync(0xffffffffffffffff)`；它依赖 `warp_shfl_down`/`warp_shfl_down_no_struct` 的显式 1,2,4… 树（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_continuous_kernels.cuh:142-147`），跨 wave 时由 shared 分担；64-bit 掩码出现在 Softmax/TopK 快路径。

## Softmax 家族：64-bit 掩码归约与 shape 特化

### 64-bit 掩码与 `PersistentSoftmax_maca.cuh`

```text
warp_reduce<acc_t, WARP_BATCH, WARP_SIZE, Max>:
    sum[i] = __reduce_max_sync(0xffffffffffffffff, sum[i]);   // float / __half 特化
warp_reduce<..., Add>:
    sum[i] = __reduce_add_sync(0xffffffffffffffff, sum[i]);
通用回退: WARP_SHFL_XOR(sum[i], offset, WARP_SIZE) for offset=WARP_SIZE/2..1
```

证据：`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:1-19`；`warp_reduce_32_threads/4_threads/8_threads` 用固定 offsets（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:34-58`）。归一化统一用 `__builtin_mxc_rcpf(sum)`（如 `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:173-181`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:228-276`）。

### shape 分派矩阵（`dispatch_softmax_forward`，`softmax_elements ≤ 2048` 断言）

| Regime / 条件 | 线程与逻辑 warp | 内核 | 证据 |
|---|---|---|---|
| 通用前提 | `warp_size = min(next_pow2, at::cuda::warp_size())`（wave64 下最多 64）；`batches_per_warp = next_pow2<=128 ? 2 : 1`；128 线程/block → `threads(warp_size, 128/warp_size)` = (64,2) 在 wave64 | — | `mcPytorch/aten/src/ATen/native/cuda/PersistentSoftmax.cuh:456-472` |
| `check_num`：`elements > 64 && elements % 64 == 0 && 2<=sizeof(input)<8`，且 `warp_iterations = elements/warp_size` 为 2 的幂；指针 `ip%4==0 && op%4==0`；非 masked/transformer；未 disable | `vec = min(128/(8*sizeof(input)), warp_iterations)`；`vec=2` → `opt2_nd<7,2>`（128）；`vec=4` → 2B 走 `opt2_nd<8,4>`（256）、fp32 512/1024 走专用、其余 `opt2_nd<L2E,4>`（L2E 8/9/10）；`vec=8` → 2B 512/1024 专用、其余 `opt2_nd<L2E,8>`（L2E 9/10） | `softmax_warp_forward_opt2_nd`、`_512_float32`、`_1024_float32`、`_512_half_bhalf`、`_1024_half_bhalf` | `mcPytorch/aten/src/ATen/native/cuda/PersistentSoftmax.cuh:474-565` |
| `combine_list` = 520..1016 步长 8（共 63 值），16-bit in/out、4B 对齐、非 masked | `middle_thread = elements/8 - 64 - 1`；前 `middle_thread` 线程读 16 元素、其余读 8 元素（均 8/16B 对齐） | `softmax_warp_forward_combine_load_nd` | `mcPytorch/aten/src/ATen/native/cuda/PersistentSoftmax.cuh:492-499`；`mcPytorch/aten/src/ATen/native/cuda/PersistentSoftmax.cuh:594-599` |
| `elements == 49`、16-bit、`batch_count % 2 == 0`、`ip%4==0 && op%4==0` | `WARP_BATCH=2`；64 lane 恰载 98 元素，两行落在 wave 两半，各用 `warp_reduce_32_threads` offsets 16..1 | `softmax_warp_forward_dim_49_half_bhalf` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:741-847` |
| `elements == 32`、`batch_count % 2 == 0`、`ip/op %4==0`、16-bit 或 4B | fp32：`warp_size=8, batches_per_warp=1, warps_per_block=16` → (8,16)；16-bit：`warp_size=4, warps_per_block=32` → (4,32)；`warp_reduce_8_threads`/`warp_reduce_4_threads` | `softmax_warp_forward_dim_32_float32` / `_half_bhalf` | `mcPytorch/aten/src/ATen/native/cuda/PersistentSoftmax.cuh:498-499`；`mcPytorch/aten/src/ATen/native/cuda/PersistentSoftmax.cuh:566-593` |
| 其余（masked / transformer mask / fp64 / 非对齐 / 非 2 幂） | `WARP_BATCH = next_pow2<=128 ? 2 : 1`；通用 `softmax_warp_forward` 或 `softmax_warp_forward_double` | 按 `log2_elements` 0..11 的 switch | `mcPytorch/aten/src/ATen/native/cuda/PersistentSoftmax.cuh:600-649` |

- **Small-dim 的 wave 语义**：`softmax_warp_forward_opt2_nd` 内 `WARP_SIZE = (next_power_of_two < C10_WARP_SIZE) ? next_power_of_two : C10_WARP_SIZE`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:78`），即 dims≤32 时逻辑 warp 缩到 next_pow2；但 `dispatch_softmax_forward` 入口仍用 `at::cuda::warp_size()`（64），`softmax_elements > 64` 的 `check_num` 把 `vec` 优化限制在 ≥128 的 2 的幂。

### `SoftMax.cuh`：大行（>1024 或 >4096 B）路径

- `host_softmax` 在 `USE_MACA` 下，`inner_size == 1` 时：`dim_size <= 1024 && dim_size*sizeof(scalar_t) <= 4096` 走 `dispatch_softmax_forward`；否则走 `cunn_SoftMaxForward_opt_no_shm_nd`，`ILP = 16/sizeof(scalar_t)`（float=4，half/bf16=8），`block = SoftMax_getBlockSize(ILP, dim_size)`，`warp_num = block.x / C10_WARP_SIZE`，动态 shared = `sizeof(acc)*warp_num`，`packs_num = (dim_size/ILP)/block.x` 仅支持 1..4（按 warp_num 8/4/2/1 分派），`packs_rem` 非零且有对齐时才进入优化（`mcPytorch/aten/src/ATen/native/cuda/SoftMax.cu:1182-1232`）。
- `BlockReduce_opt<ReduceOp, T, warp_num>` 对 `warp_num = 8/4/2/1` 特化：`val = __reduce_add_sync/max_sync(0xffffffffffffffff, val)` → `shared[wid]=val` → 用 2×`float4`（8 warps）或 1×`float4`（4）或 `float2`（2）向量读回 `shared` 并做标量 combine（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh:57-115`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh:118-244`）。
- `Divide_opt` 对 float/half 用 `__builtin_mxc_rcpf(row_sum)` 对 8 个 pack 逐元素乘；`ThreadSum` 用 `__expf`（float/Half），`SumUpdate` 用 `__builtin_mxc_rcpf`/`__logf`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh:328-353`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh:391-451`）。
- **精度注释**：`mcPytorch/aten/src/ATen/native/cuda/SoftMax.cu:1212-1213` 明确 “packs_rem > 0 will cause accumulative round-off error”，需要高精度时用 `PYTORCH_DISABLE_SOFTMAX_OPT` 类开关关闭优化（源码注释）。

## LayerNorm / GroupNorm：Welford 单遍与 shape 门控

### Welford 与 `compute_stats_maca`

- `WelfordDataLN {mean, sigma2, count}`；`cuWelfordOnlineSum` 在 `USE_MACA` 下用 `auto coef = __builtin_mxc_rcpf(new_count)` 代替 `1.f/new_count`，`new_mean = mean + delta*coef`、`sigma2 += delta*(val-new_mean)`；`cuWelfordCombine` 同样用 `rcpf(count)`，并计算 `nA=dataA.count*coef`、`nB=dataB.count*coef`、`sigma2 = sA+sB+delta²*dataA.count*nB`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:24-70`）。
- `min_pow2(n)` 断言 `n > 0 && n <= 64`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:72-80`）。`compute_stats_maca` 以 `aligned_vector<T, 8>` 读行，`n_vec_to_read = N/8`，按 `numx=blockDim.x*blockDim.y` 步进；warp 内 `WARP_SHFL_DOWN` 从 `C10_WARP_SIZE>>1` 到 1 逐级 `cuWelfordCombine`；y>1 时写 `meansigmabuf`/`countbuf` 再做剩余块与二级树，最后 `sigma2 = meansigmabuf[1] * __builtin_mxc_rcpf(float(N))`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:83-179`）。
- `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:8` 定义 `constexpr unsigned int kWarpSize = 32;`，但实际归约全部用 `C10_WARP_SIZE`、`WARP_SHFL_DOWN`/`WARP_SHFL` 宏——**这是遗留常量，不是硬件 wave 宽度**。

### LayerNorm 的 Shape-Regime 门控（`IsOpt_launch_vectorized_layer_norm_kernel`）

| Regime（wave=64 时的 N 阈值） | 线程 / vec / SMEM | 内核 | 证据 |
|---|---|---|---|
| `N <= 2*warp_size`（≤128） | `vec_maca=2`，`thread1=(N/2, 1)`，无 smem | `vectorized_layer_norm_kernel_opt_wave1<2>` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:2097-2110` |
| `N <= 4*warp_size`（≤256） | `vec_maca=4`，`thread1=(N/4, 1)` | `_opt_wave1<4>` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:2111-2117` |
| half/bf16 且 `N <= 8*warp_size`（≤512） | `vec_maca=8`，`thread1=(N/8, 1)` | `_opt_wave1<8>` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:2118-2124` |
| float 且 `N <= 4*512`（≤2048） | `thread1=(warp_size, ceil((N/4)/warp_size))`；`pow2_y=min_pow2(thread1.y)`；`nshared = y>1 ? 3*pow2_y*sizeof(T_ACC) : 0`（y≤8 → ≤96 B） | `_opt_pass1<4>` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:2125-2133` |
| half/bf16 且 `N <= 8*512`（≤4096） | `thread1=(warp_size, ceil((N/8)/warp_size))`；同上 smem 公式 | `_opt_pass1<8>` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:2134-2142` |
| 其余（大 N 或非对齐） | `vec_maca = 16/sizeof(T)`；`thread_dim0=min(N/vec, warp_size)`，`thread_dim1=min(ceil((N/vec)/warp_size), 512/thread_dim0)`；`pow2=512/warp_size=8`；`nshared = y>1 ? 3*pow2*sizeof(T_ACC):0`（≤96 B） | `_opt<8>`（2B）/`_opt<4>`（4B） | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:2143-2163` |

- 非对齐补充路径 `IsOpt_launch_layer_norm_kernel`：`align0` 要求 X/gamma/beta/Y 均 4B 对齐；`cond3` = float 且 `N<=2048 && N>256 && N%4!=0`；`cond4` = half 且 `N<=4096 && N%2==0 && N>512 && N%8!=0`；`cond5` = half 且 `N%2!=0 && N>512 && N%8!=0`；对应 `layer_norm_kernel_opt_pass1<vec_f/vec_h>` 与 `pass1_noalign<vec_h>`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:2170-2247`）。

### GroupNorm 的块/SMEM/特化形状

| 项 | 公式/条件 | 证据 |
|---|---|---|
| `get_vec_size(DxHxW, elem)` | `vec = max(min(16/elem, 8), 1)`；while `vec>1 && DxHxW % vec != 0: vec/=2` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh:16-28` |
| forward block | 从 `C10_WARP_SIZE`（64）开始，`while (block < 512 && block*vec*2 < DxHxW) block <<= 1` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh:30-36` |
| forward smem | `max(block_size / C10_WARP_SIZE * sizeof(WelfordType), D * sizeof(T_ACC) * 2)` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh:47-51` |
| backward block | `dim3(block_x, D)`，`block_x` 从 64 翻倍直到 `block_x*D>=512 || block_x*vec*2 >= HxW`；`backward_match_fused_kernel` 要求 `C10_WARP_SIZE*vec <= HxW` 且 `block.x*block.y <= 512` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh:38-65` |
| 特化形状 | `DxHxW == 40960 && HxW == 4096 && fuse_result`：`elementPerThread=80`，`vectorized_block_size=40960/80=512`，`warp_num=8`，smem=`8*sizeof(WelfordType)`，走 `block512VectorizedRowwiseMomentsCUDAKernel<T,10,10>` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh:794-803`；kernel 见 `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh:347-410` |
| 其他 fused / fallback | 非特化且 `fuse_result` 走 `FusedGroupNormCUDAKernel<T,4,vec_size>`；否则 `VectorizedRowwiseMomentsCUDAKernel<T,8/4/2/1>`，block 取 `get_vectorized_rowwise_moment_kernel_block_size`（max 512 threads） | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh:804-845`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh:77-86` |
| `USE_MACA` 对齐放宽 | `is_forward_fused_kernel` 中 `alignment = sizeof(T) < 4 ? 4 : sizeof(T)`（else 分支才是 `vec_size*sizeof(T)`） | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh:753-769` |

## TopK / RadixSelect / Index / ScatterGather：shape 白名单与死代码

### `SortingRadixSelect.cuh` 与 `TensorTopK.cuh`

- `radixSelect_largest<scalar_t, bitwise_t, index_t>`：`#ifdef USE_MACA` 下入参为 `const scalar_t* data`（否则非 const）；外层 `for (digitPos = sizeof(scalar_t)*8 - RADIX_BITS; digitPos >= 0; digitPos -= RADIX_BITS)`，每轮 `countRadixUsingMask<..., RADIX_SIZE, RADIX_BITS>(counts, smem, desired, desiredMask, digitPos, sliceSize, withinSliceStride, data)`；`found_unique`（`count==1 && kToFind==1`）调 `findPattern` 并返回；`found_non_unique`（`count>=kToFind`）更新 desired/mask 继续下个 digit；最终 `TopKTypeConfig<scalar_t>::deconvert(desired)`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/SortingRadixSelect.cuh:9-119`）。
- `warpSortDescending<scalar_t, WARP_SIZE=32, MASK=0xffffffff>`：把 16-bit 权重与 16-bit index 打包进 `int32_t`（高 16 位 index，低 16 位 weight），对 `width=2,4,...,WARP_SIZE` 做 bitonic：`__shfl_xor_sync(MASK, val, step)`，tie-break 是 `weight_eq & index_lt`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:177-205`）。
- `gather_topk_kernel_wave<scalar_t, index, WARP, MASK>`：`tid < WARP` 的线程读一个元素并调用 `warpSortDescending<..., WARP, MASK>`，`tid<k` 写回 values/indices（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:208-236`）。
- `gather_topk_kernel_block<scalar_t, index, WARP, MASK>`：先对每个 64-lane wave 调 `warpSortDescending<scalar_t, 64, 0xffffffffffffffff>(idx_and_weight, tid)`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:257`），再用 `warp = tid / C10_WARP_SIZE`、`tid_in_warp = tid - warp*C10_WARP_SIZE`，把每 warp 前 k 个写 `__shared__ int32_t idx_and_weight_all[WARP]`，`__syncthreads` 后 `tid < WARP` 再按 `MASK` 排序并写回（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:239-278`）。
- **白名单（仅 Half/BFloat16）**：`launch_gather_topk_kernel_opt` 只检查 `Half`/`BFloat16`；`launch_gather_topk_kernel_dtype` 要求 `dim == self.dim()-1`、`k == values.size(dim)`、`k <= self.size(dim)`、values/indices 连续、`largest` 为 true、未 disable；`block = round_up(dim_size, C10_WARP_SIZE)`，`grid = numel/dim_size`：

| `dim_size` | `k` | 内核与 WARP/MASK | 证据 |
|---|---|---|---|
| 8 / 16 / 32 / 64 | 任意 `k<=dim` | `wave<8,0xff>` / `wave<16,0xffff>` / `wave<32,0xffffffff>` / `wave<64,0xffffffffffffffff>` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:299-342` |
| 128 | 2 / 4 / 8 | `block<4,0xf>` / `block<8,0xff>` / `block<16,0xffff>` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:343-375` |
| 256 | 2 / 4 / 8 | `block<8,0xff>` / `block<16,0xffff>` / `block<32,0xffffffff>` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:376-409` |
| 其他 dim_size | — | 返回 `is_opt=false`，走原有 fallback | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:411-429` |

### `IndexKernelMaca.cuh` 与 `ScatterGatherKernel_maca.cuh`

- **Index**：`IndexKernelMaca.cuh` 含 `index_elementwise_kernel_{3_1,3_2,3_3,1_1,1_2,1_2_broadcast,1_2_broadcast_transpose,1_3,2_1,2_2,2_3}` 及对应 `launch_kernel_index_*`。核内直接用 `int64_t` 的 `/` 与 `%` 拆线性下标（例如 3_1 的 `linear_idx / size0`、`linear_idx % size0` 在 `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/IndexKernelMaca.cuh:28-29`；3_2 在 `:108-118`；3_3 在 `:199-218`）。`IndexKernel.cu` 在 `#ifdef USE_MACA` 下按 `num_indices==2 && ndim==1/2` 等分支调用 `launch_kernel_index_2_1/2_2/...`（`mcPytorch/aten/src/ATen/native/cuda/IndexKernel.cu:116-135` 起）。
- **ScatterGather dim2 特化**：
  - gather：`_gather_elementwise_kernel_dim2_opt<nt,vt,v_x,is_scatter_like,...>`，`block_dim_x=64`，`load_num = size0 / block_dim_x`，`vec = getVectorizedAlignment<scalar_t>(self_ptr, load_num)`，`grid=(load_num/vec, size1)`（`y_t=1`，注释称 y_t=1 已很快）；按 vec 8/4/2/1 分派（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh:5-113`）。
  - scatter：`block_dim_x=64`，`vec = min(getVectorizedAlignment(self_ptr, load_num), 2)`；若 `(load_num/vec)*size1 < getMaxWaveNum()` 则强制 `vec=1`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh:194-255`）；assign 版按 out/in 对齐取 min，并在 `< max_wave` 时逐次折半（`:257-327`）。
  - **调用白名单**（`mcPytorch/aten/src/ATen/native/cuda/ScatterGatherKernel.cu:164-204`）：`#ifdef USE_MACA`；gather 要求 `ndim==2`、`sizeof(scalar_t)∈{2,4}`、`!is_scatter_like`、`strides_[0][0]==sizeof`、`strides_[1][0]==sizeof*size0`、`strides_[0][2]==0`、`strides_[1][2]==8`、`size0 % C10_WARP_SIZE == 0`；scatter/assign 额外要求 `(size0/C10_WARP_SIZE)*size1 >= getMaxWaveNum()`、`is_scatter_like`、`strides_[1][0]==0` 等；不满足则走通用 fallback。
  - **死代码**：`_scatter_gather_elementwise_kernel_opt_pw`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh:331-355`）及其 launcher（`:357-369`）在 `ScatterGatherKernel.cu` 与全仓均无调用点（grep 仅这两处定义）；`get_maca_enable_scatter_pw_opt` 的读取出现在 `mcPytorch/aten/src/ATen/native/cuda/ScatterGatherKernel.cu:169` 但未见使用该 launcher。

## 资源方程、陷阱与 Trick 五问

### 资源方程汇总（C500：mpc=104，wave=64，SMEM=64 KiB/AP）

```text
总 wave 预算 = mpc * 8 * 4 = 104 * 32 = 3328 waves（每 AP 32 waves）
Arity0  nullary 优化: block=1024 (~16 waves) × vec 4/8；仅 N≥65536 且 2/4B
Arity1  unary  优化:  block=512  (~8 waves) × vec 4/8；仅 N=64Mi 或 1Gi 元素
Arity2  legacy:       block=128  (~2 waves) × unroll 2/4；broadcast block=512 (8 waves)
Reduce: MAX_NUM_THREADS=512 (8 waves/block)；target_grid = mpc*4 = 416 blocks
        split_warp: block_width ≤ warp_size/4 = 16；普通: block_width ≤ 64
        block_height ≤ 512/block_width；Imcontinuous ndim2: vpt 门限 8..64，height_multiple=1（shape0≤256）
LayerNorm: thread1.y ≤ 512/warp = 8；smem ≤ 3*8*4 = 96 B（pass1/generic）
GroupNorm: forward block 64→512（2的幂）；smem = max(block/64*WelfordSz, D*T_ACC*2)
           特殊 DxHxW=40960：block=512, elementPerThread=80, warp_num=8, smem=8*WelfordSz
Softmax: 128 threads/block = 2 waves (64,2)；dim32 特化: (8,16) 或 (4,32) = 128 threads
TopK: block = round_up(dim_size, 64) threads；shared idx_and_weight_all[WARP]（WARP=4/8/16/32）
```

> `getMaxWaveNum()=mpc*32` 是 AP 数自适应的，但“每 AP 32 wave（4 PEU×8 wave）”的常数写死；C600-U（mpc=28/32）仍适用 32 wave/AP 假设，但 104 AP→28/32 会改变全局 grid 目标（`mpc*4`、`getMaxGridSize`）。

### 陷阱清单（按风险排序）

1. **Arity1 向量化分支的输入指针对齐检查错误（P0）**：`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity1.cuh:85-90` 中 `ip0 = data[0]`、`ip1 = data[0]`，二者相同，`data[1]` 的对齐从未检查；当输出 16B 对齐而输入未对齐、且 N 恰为 64Mi/1Gi 时，`vectorized_elementwise_kernel_unary_opt<512,8/4>` 可能对未对齐输入做 16/8B 向量加载。应修复为 `ip1 = data[1]` 或直接检查两个指针。
2. **`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:8` 的 `kWarpSize = 32` 是误导性遗留常量（P1）**：实际归约用 `C10_WARP_SIZE`（运行时 64）与 `WARP_SHFL_DOWN`；若照该常量手算 wave 分组会错。`min_pow2` 断言 `n<=64` 与最多 512/64=8 warps 一致。
3. **GroupNorm `USE_MACA` 放宽对齐检查（P1）**：`is_forward_fused_kernel` 在 `USE_MACA` 下只要求 `Y` 按 `sizeof(T)<4?4:sizeof(T)` 对齐（bf16/half 为 4 B），而 `FusedGroupNormCUDAKernel<T,4,vec_size>` 会用 `aligned_vector<T,vec_size>`（bf16 vec=8 → 16 B 对齐）访问输入/输出；若张量只 4B 对齐，可能触发非对齐向量访问或性能退化（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh:753-769`）。
4. **Index/ScatterGather 核内 64-bit 除模（P1）**：`IndexKernelMaca.cuh` 每个线性下标多次做 `int64_t /` 与 `%`（如 3_3 每元素 3 次 `linear_idx / size_i`、`% size_i`，`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/IndexKernelMaca.cuh:199-218`）；与 32-bit `OffsetCalculator` 的 IntDivider/`DivModFast` 相比是明显热点，高维/大张量下优先考虑预算 divmod 或 32-bit 索引。
5. **`_scatter_gather_elementwise_kernel_opt_pw` 无调用点（P1）**：定义与 launcher 在 `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh:329-369`，但 `ScatterGatherKernel.cu` 未调用 `_launch_scatter_gather_kernel_opt_pw`；`get_maca_enable_scatter_pw_opt` 读了却未接上。评估该优化收益前先确认是否真的编入/可达。
6. **Softmax 的 `packs_rem > 0` 累积舍入（P1）**：`mcPytorch/aten/src/ATen/native/cuda/SoftMax.cu:1212-1213` 注释明说 `packs_rem > 0` 会累积 round-off，需高精度时关闭优化；且 `dispatch_softmax_forward` 的 `softmax_elements <= 2048` 断言在 `host_softmax` 路径下实际只到 1024（`dim_size <= 1024` 才进入），上限 2048 是冗余边界。
7. **`PersistentSoftmax_maca` 的 64-bit mask 与逻辑 warp 缩小并存（P2）**：`warp_reduce` 特化硬编码 `0xffffffffffffffff`，但 `WARP_SIZE` 在 dims<64 时被缩为 next_pow2（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:78`）；若把该函数复用到 <64 的物理/逻辑混合场景，64-bit mask 会覆盖整个物理 wave 而非逻辑子组。当前 `dispatch_softmax_forward` 的 `check_num` 把 `opt2_nd` 限制在 `elements>64 && %64==0`，而 dim32/dim49 专用 kernel 用 8/4/32 线程子组与 `__shfl_xor_sync(..., WARP_SIZE)`，路径不同。
8. **`get_maca_disable_*` 环境闸门数量多（P2）**：reduce/softmax/LN/GN/TopK/ScatterGather/Arity 各有 disable 开关（如 `get_maca_disable_vectorized_layernorm_opt`、`get_maca_disable_softmax_opt`、`get_maca_disable_gatherTopK_opt`、`get_maca_disable_elementwise_*`）；排查“为什么没走优化路径”时先查这些开关与对齐/形状条件，而不是改 kernel。
9. **Arity 分派的形状条件极窄（P2）**：`Arity1` 向量化只对精确 N=64Mi/1Gi 生效；`Arity0` 只对 N≥65536 且 2/4B；大部分常规 tensor 走 `launch_vectorized_kernel`/legacy 128 线程路径，不要高估特化覆盖率。`Arity2` 7621 行中大量 kernel 依赖精确 stride/dtype/ndim 组合，维护时优先核对上游新算子是否触发这些分支。

### Trick 五问速查

| Trick | ① 省哪种硬件资源 | ② 付什么代价 | ③ 数学性质与精度/确定性 | ④ 负优化场景 | ⑤ 层级 |
|---|---|---|---|---|---|
| `getMaxWaveNum=mpc*8*4` 与 2 的幂 grid 调优（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:293-296`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:12-25`） | 按 AP 总 wave 数选 grid，减少尾波空转 | 依赖 mpc 与 32 wave/AP 假设；`getMaxGridSize` 只在 ratio 与 2 的幂间试探 | 不改数值；只改 grid/block 并行 | mpc 变（C600-U 28/32）时目标 grid 变但每 AP 假设不变；小 size 时 2 的幂试探可能过度取整 | 主机/Grid |
| `ReduceConfigMaca` 的 split_warp + 向量化 + CTA split（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:882-1071`） | split_warp 把 block_width 从 64 降到 16，提升 y 方向并行/occupancy；input/output vec 降指令数；CTA split 把大归约摊到 4×mpc blocks | 更多 CTA 需要全局 semaphore 与 re-read（`mark_block_finished1`），增加原子与尾同步；vectorize_input 与 vec_size 需对齐与整除 | 归约树分组改变求和/最大顺序（浮点非结合），结果末位与布局相关；Welford 用 `rcpf` 近似 | 小 N/小 dim 时 CTA split 反而增加全局同步；非对齐或 stride 不满足时退化 | CTA / Grid |
| PersistentSoftmax 的 64-bit mask `__reduce_*_sync`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:1-19`） | 单指令完成 64-lane wave 归约，省 6 步 shuffle 与 SMEM | 掩码固定全 1，要求调用方保证物理 wave 全部参与；仅特化 float/__half | max/add 是结合交换的粗粒度归约；不同 wave 分组改变求和顺序（非结合） | 逻辑子组/掩码场景误用会跨无效 lane 读；acc_t 非 float/half 落入 shuffle 回退 | wave / 线程 |
| Softmax 512/1024/dim49/dim32/combine_load 特化（`mcPytorch/aten/src/ATen/native/cuda/PersistentSoftmax.cuh:500-599`） | 按元素宽度与行宽固定寄存器/向量 load，减少分支与地址计算；dim32 用 4/8-lane 逻辑子组、dim49 双行打包 | 形状白名单极窄（仅精确长度、对齐、非 masked、偶数 batch）；`vec` 分支有限 | 不同 `vec` 分组会改变 `expf`/sum 的顺序与 `rcpf` 归一化，结果在 ulp 级不同 | 非白名单形状落回通用 kernel；`packs_rem>0` 时 `SoftMax.cu` 明确累积 round-off | 线程/warp |
| TensorTopK 两级 64-lane→WARP 排序（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:239-278`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:281-413`） | 先在 64-lane wave 内用 `__reduce` 无依赖 bitonic（`__shfl_xor_sync`）排序，再只合并每 wave 的 k 个候选，减少 shared 与合并宽度 | 仅 Half/BF16、仅 `dim_size∈{8,16,32,64,128,256}` 且固定 `k` 白名单；`block=round_up(dim_size,64)` 对小 dim 仍按 64 粒度起 block | 高 16 位 index + 低 16 位 weight 打包要求 index<65536；tie-break 固定按 index，确定性 | 大 dim/其他 k 直接不走优化；dim_size 小但 block 仍 64 线程可能浪费 lane | wave / block |
| ScatterGather dim2 向量化 + `vec` 按 `getMaxWaveNum` 回退（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh:194-255`） | 64 线程 block + 对齐向量 8/4/2 B，降低地址与访存次数；网格不足时降 vec 保并行度 | 白名单复杂（strides/dtype/ndim/size0%64）；assign 只支持 `TensorAssign` 类型；`y_t=1` | 逐元素搬运/赋值，无浮点归约；scatter 冲突行为与原语义一致（未做原子） | 不满足 stride 或 size0 非 64 倍数走 fallback；`vec=1` 时退化为标量搬运 | 线程/CTA |

## 源码证据（固定 HEAD）

| 仓库 | 40-char HEAD | 分支 | 快照 |
|---|---|---|---|
| `mcPytorch` | `eda08b2f4982b7009704c3d53bdcacfa402e74cb` | `2.10.0-maca3.8.0` | `maca-deepdive-mcpytorch-eda08b2f` |

### 关键行段索引

- **Loops 与 Arity**：`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:9-112`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:225-337`；`mcPytorch/aten/src/ATen/native/cuda/CUDALoops.cuh:1168-1175`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity0.cuh:44-149`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity1.cuh:67-114`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity1.cuh:751-800`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity2.cuh:6705-6744`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity2.cuh:6780-6860`；`mcPytorch/aten/src/ATen/cuda/CUDAContext.cpp:38-67`。
- **Reduce**：`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_interface.cuh:12-35`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:533-732`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:882-1071`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:1176-1202`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_continuous_kernels.cuh:113-148`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_continuous_kernels.cuh:176-216`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_imcontinuous_kernels.cuh:267-326`；`mcPytorch/aten/src/ATen/native/cuda/Reduce.cuh:62-70`。
- **Softmax**：`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:1-90`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:173-181`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:228-276`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:741-847`；`mcPytorch/aten/src/ATen/native/cuda/PersistentSoftmax.cuh:450-650`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh:57-115`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh:328-451`；`mcPytorch/aten/src/ATen/native/cuda/SoftMax.cu:1182-1232`。
- **LayerNorm / GroupNorm**：`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:7-80`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:83-179`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:2071-2167`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:2170-2247`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh:16-65`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh:77-86`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/group_norm_kernel_opt.cuh:739-848`。
- **TopK / Index / ScatterGather**：`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/SortingRadixSelect.cuh:9-119`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:177-278`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:281-413`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/IndexKernelMaca.cuh:4-80`；`mcPytorch/aten/src/ATen/native/cuda/IndexKernel.cu:116-135`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh:5-113`；`mcPytorch/aten/src/ATen/native/cuda/ScatterGatherKernel.cu:164-204`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh:329-369`。

## 未决问题与验证边界

- **未在硬件编译/运行**：本卡没有构建 `mcPytorch` 或执行任何算子；上面所有阈值、SMEM 字节数与 wave 占用均为源码公式在 C500 参数（mpc=104, wave=64）下的代入结果，实际 block 调度、寄存器溢出与 L1/L2 行为未测。
- **C550 / C600-U 外推**：`C10_WARP_SIZE` 由运行时 `warpSize` 决定，若两代仍为 64 则多数公式形式不变；但 `getMaxWaveNum` 的“32 wave/AP”与 `maxThreads/block`、SMEM 容量（C600-U 指南 128 KB/AP）会改变 occupancy，本卡未验证。
- **`arch` 局部变量用途**：`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity1.cuh:778`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/CUDALoopsArity2.cuh:6739` 读取 `getMacaCurrentDeviceAbility()` 但同文件未见使用；需确认是否被后续条件分支或宏展开引用，避免误判为死代码。
- **`get_vec_size`/`get_output_vec_size` 实现**：位于 `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/reduce_utils.cuh:194-240` 附近（本卡只引用调用点 973-998），向量宽度具体上限需再读该段核实。
- **GroupNorm 对齐放宽的实际风险**：`USE_MACA` 下 4B 对齐即允许进入 `FusedGroupNormCUDAKernel`，是否会触发对齐异常/性能回退需在目标机用非 16B 对齐张量实测。
- **关联卡片**：`[c500](../../../metax/hardware/guides/c500.md)`、`[cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)`、`[maca-reduce-norm-softmax-topk-collectives](maca-reduce-norm-softmax-topk-collectives.md)`、`[row-wise-norm-softmax-specialization](row-wise-norm-softmax-specialization.md)`、`[topk-aligned-vectorization](topk-aligned-vectorization.md)`、`[vectorized-loads](vectorized-loads.md)`、`[divmodfast](divmodfast.md)`、`[maca-async-copy-barrier-and-schedbound-mechanics](maca-async-copy-barrier-and-schedbound-mechanics.md)`。
