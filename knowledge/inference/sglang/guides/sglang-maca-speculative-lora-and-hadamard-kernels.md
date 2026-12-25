---
type: Guide
title: 'SGLang MACA 内核审计：Speculative、LoRA、Mamba/通信与 fast-Hadamard/deep_select（1c1ca8ba）'
description: '固定源码 sglang@1c1ca8ba 的 kernels/ops/{speculative,lora,mamba,communication} 与 kernels/jit/csrc/{speculative,lora,fast-hadamard-transform,deep_select,distributed} 逐文件 MACA 适配审计。核心发现：该范围没有一处 is_maca()/is_maca_runtime() 分支；唯一 MACA 专用代码是 include/sgl_kernel/speculative/sampling.cuh 的 4 处 __MACACC__（typed SamplingStorage<DType,...>、sampled_id=d-1、DeviceSamplingFromProb 额外 DType 模板参数、跳过 last_valid_id 回退）与 include/sgl_kernel/distributed/ptx.cuh 的 !defined(__MACACC__) 包裹的 self-tagged 64-bit multimem 助手。其余文件或依赖通用 __MACACC__ utils.cuh（SGL_CUDA_ARCH 跳过、kWarpThreads=32、无 laneid），或仅用 is_cuda/is_hip/is_musa/is_xpu 分支（speculative/cache_locs 的 assign_extend_cache_locs 与 OOT get_speculative_cache_locs_fn 钩子、Triton kernel 的 .is_cuda 选择），或带 NVIDIA/AMD 硬门槛：Triton fused MoE-LoRA 的 use_gdc=is_sm90_supported()||is_blackwell_supported()、TRTLLM LoRA 的 supported_major_versions=[10,12] 与 flashinfer cubin、all_reduce_fusion 的 is_hip_runtime()||major<9 抛错、all_reduce_mhc_hip 的 #ifndef USE_ROCM #error、distributed multimem PTX 仅在 SGL_ARCH_HOPPER_OR_GREATER 下编译、fast Hadamard 的 kWarpSize=min(kNThreads,32) 与 FULL_MASK=0xffffffff 及 24/40/28/40 KiB smem 交换、deep_select 的 SUPPORTED_CUDA_ARCHS=((9,0),(10,0),(10,3)) 与 TMA/CUtensorMap/cluster st.async/__reduce_add_sync/kerutils SM80+ 断言。另含 causal_conv1d 仅 (9,0) fast_math 否则 precise_math、causal_conv1d_triton 与 distributed 内核经 is_arch_support_pdl() 在 MACA 关闭 PDL、transfer_mamba kBlockSize=1024/16B per thread per step 且 hicache 在 __MACACC__ 用 portable memory ops、moe_lora_align_kernel.cu 的 WARP_SIZE=32 与 cub 分支、LoRA dense 仅有 NVIDIA_H200 调优 JSON 而 MACA 回落 DEFAULT 配置；status draft，未上机。'
tags:
- task.lookup
- task.migration
- task.implementation
- topic.speculative_decoding
- topic.operators
- topic.compilation
- topic.parallelism
- topic.quantization
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
aliases:
- SGLang MACA speculative LoRA Hadamard
- sglang-maca-speculative-lora-hadamard
- SGLang MACA EAGLE tree verify kernels
- SGLang MACA LoRA segmented SGMV
- SGLang MACA fast Hadamard transform
- SGLang MACA deep_select topk kernel
- SGLang MACA Mamba kernels
- SGLang MACA distributed kernels audit
sources:
- key: spec-init
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/speculative/__init__.py#L1-L58
  locator: python/sglang/kernels/ops/speculative/__init__.py
  role: implementation
- key: spec-cache-locs
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/speculative/cache_locs.py#L20-L600
  locator: python/sglang/kernels/ops/speculative/cache_locs.py
  role: implementation
- key: spec-sampling-py
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/speculative/sampling.py#L12-L65
  locator: python/sglang/kernels/ops/speculative/sampling.py
  role: implementation
- key: spec-sampling-inc
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/include/sgl_kernel/speculative/sampling.cuh#L20-L204
  locator: python/sglang/kernels/jit/include/sgl_kernel/speculative/sampling.cuh
  role: implementation
- key: spec-sampling-csrc
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/speculative/sampling.cuh#L1-L114
  locator: python/sglang/kernels/jit/csrc/speculative/sampling.cuh
  role: implementation
- key: spec-tree-cuh
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/speculative/tree.cuh#L17-L90
  locator: python/sglang/kernels/jit/csrc/speculative/tree.cuh
  role: implementation
- key: spec-tree-py
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/speculative/tree.py#L12-L45
  locator: python/sglang/kernels/ops/speculative/tree.py
  role: implementation
- key: spec-reject
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/speculative/reject_sampling.py#L1-L60
  locator: python/sglang/kernels/ops/speculative/reject_sampling.py
  role: implementation
- key: spec-topk1
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/speculative/topk1.py#L1-L83
  locator: python/sglang/kernels/ops/speculative/topk1.py
  role: implementation
- key: spec-row-argmax
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/speculative/row_argmax.py#L1-L147
  locator: python/sglang/kernels/ops/speculative/row_argmax.py
  role: implementation
- key: spec-ngram-cuh
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/speculative/ngram_embedding.cuh#L18-L30
  locator: python/sglang/kernels/jit/csrc/speculative/ngram_embedding.cuh
  role: implementation
- key: lora-tune
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/lora/dense/lora_tuning_config.py#L55-L165
  locator: python/sglang/kernels/ops/lora/dense/lora_tuning_config.py
  role: implementation
- key: lora-align-cu
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/lora/moe_lora_align_kernel.cu#L1-L50
  locator: python/sglang/kernels/jit/csrc/lora/moe_lora_align_kernel.cu
  role: implementation
- key: lora-fused
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/lora/moe/fused_moe_lora_kernel.py#L240-L370
  locator: python/sglang/kernels/ops/lora/moe/fused_moe_lora_kernel.py
  role: implementation
- key: lora-trtllm-jit
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/lora/moe/trtllm_lora_temp/jit.py#L8-L62
  locator: python/sglang/kernels/ops/lora/moe/trtllm_lora_temp/jit.py
  role: constraint
- key: lora-k2
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/lora/moe/trtllm_lora_temp/kimi_k2_moe_fused_gate.py#L12-L50
  locator: python/sglang/kernels/ops/lora/moe/trtllm_lora_temp/kimi_k2_moe_fused_gate.py
  role: implementation
- key: lora-kutils
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/lora/dense/trtllm_lora_temp/kernel_utils.py#L1-L14
  locator: python/sglang/kernels/ops/lora/dense/trtllm_lora_temp/kernel_utils.py
  role: constraint
- key: mamba-causal-conv1d
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/causal_conv1d.py#L28-L50
  locator: python/sglang/kernels/ops/mamba/causal_conv1d.py
  role: implementation
- key: mamba-causal-triton
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/causal_conv1d_triton.py#L1160-L1172
  locator: python/sglang/kernels/ops/mamba/causal_conv1d_triton.py
  role: implementation
- key: mamba-transfer-cuh
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/transfer_mamba.cuh#L9-L50
  locator: python/sglang/kernels/jit/csrc/kvcacheio/transfer_mamba.cuh
  role: implementation
- key: mamba-hicache
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh#L55-L120
  locator: python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh
  role: implementation
- key: comm-init
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/communication/__init__.py#L14-L45
  locator: python/sglang/kernels/ops/communication/__init__.py
  role: implementation
- key: comm-allreduce-fusion
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/communication/all_reduce_fusion.py#L110-L140
  locator: python/sglang/kernels/ops/communication/all_reduce_fusion.py
  role: constraint
- key: comm-mhc
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/communication/all_reduce_mhc_hip.py#L1-L20
  locator: python/sglang/kernels/ops/communication/all_reduce_mhc_hip.py
  role: constraint
- key: comm-nvlink
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/communication/nvlink_comm.py#L22-L58
  locator: python/sglang/kernels/ops/communication/nvlink_comm.py
  role: implementation
- key: comm-ptx
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/include/sgl_kernel/distributed/ptx.cuh#L90-L262
  locator: python/sglang/kernels/jit/include/sgl_kernel/distributed/ptx.cuh
  role: header
- key: comm-car-cuh
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/distributed/custom_all_reduce.cuh#L115-L135
  locator: python/sglang/kernels/jit/csrc/distributed/custom_all_reduce.cuh
  role: implementation
- key: hadamard-py
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/quantization/hadamard.py#L12-L90
  locator: python/sglang/kernels/ops/quantization/hadamard.py
  role: implementation
- key: hadamard-jit
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/fast-hadamard-transform/hadamard_jit.cuh#L36-L250
  locator: python/sglang/kernels/jit/csrc/fast-hadamard-transform/hadamard_jit.cuh
  role: implementation
- key: hadamard-common
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/fast-hadamard-transform/fast_hadamard_transform_common.h#L8-L135
  locator: python/sglang/kernels/jit/csrc/fast-hadamard-transform/fast_hadamard_transform_common.h
  role: header
- key: deepselect-py
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/deep_select.py#L15-L190
  locator: python/sglang/kernels/ops/attention/deep_select.py
  role: implementation
- key: deepselect-v3c
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/deep_select/vendor/cuda_kernels/v3_cluster/topk_select.cuh#L10-L82
  locator: python/sglang/kernels/jit/csrc/deep_select/vendor/cuda_kernels/v3_cluster/topk_select.cuh
  role: implementation
- key: deepselect-common
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/deep_select/vendor/cuda_kernels/common_parts.cuh#L525-L622
  locator: python/sglang/kernels/jit/csrc/deep_select/vendor/cuda_kernels/common_parts.cuh
  role: implementation
- key: deepselect-kerutils
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/deep_select/vendor/3rdparty/kerutils/include/kerutils/device/cuda/common.h#L35-L60
  locator: python/sglang/kernels/jit/csrc/deep_select/vendor/3rdparty/kerutils/include/kerutils/device/cuda/common.h
  role: constraint
claims:
- id: sglang-maca-speculative-boundary
  kind: code
  section: Speculative：Triton 目录与 JIT tree/sampling
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - spec-init
  - spec-cache-locs
  - spec-sampling-py
  - spec-sampling-inc
  - spec-sampling-csrc
  - spec-tree-cuh
  - spec-tree-py
  - spec-reject
  locator: python/sglang/kernels/jit/include/sgl_kernel/speculative/sampling.cuh#L30-L198
  note: 'ops/speculative 无 is_maca 分支，Triton 目录经 register_kernel 登记 16 个 TRITON KernelSpec + div_argmax 仅 CUDA capability；cache_locs 的 assign_extend_cache_locs[_uniform] 仅 _is_cuda/_is_hip/_is_musa/_is_xpu 走 Triton，并提供 OOT current_platform.get_speculative_cache_locs_fn 钩子（MACA 是否实现取决于 OOT 平台）。JIT tree.cuh 经 TensorMatcher with_device<kDLGPU/kDLCUDA> 校验，无 MACA 特判；sampling.py 以 math.gcd(4, vocab) 选 VecSize 并依赖 flashinfer include。唯一 MACA 专用代码在 include/sgl_kernel/speculative/sampling.cuh：__MACACC__ 下 SamplingStorage 增加 DType 模板实参、temp_storage.sampled_id=d-1、DeviceSamplingFromProb 增加 DType 实参、跳过 last_valid_id 回退；csrc 包装固定 block_threads=1024 与 cudaFuncSetAttribute max dynamic smem。'
- id: sglang-maca-lora-boundary
  kind: code
  section: LoRA：dense 调优、moe align 与 TRTLLM SM100 隔离
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - lora-tune
  - lora-align-cu
  - lora-fused
  - lora-trtllm-jit
  - lora-k2
  - lora-kutils
  locator: python/sglang/kernels/ops/lora/dense/lora_tuning_config.py#L55-L165
  note: 'LoRA 范围无 is_maca 分支。dense CSGMV 调优按 get_device_name() 拼 lora_{kernel},K={K},R={R},S={S},device={device}.json，仓内仅有 triton_3_5_1/device=NVIDIA_H200 配置，MACA 设备名不命中时回落 DEFAULT_SHRINK_CONFIG={BLOCK_N:16,BLOCK_K:256} 与 DEFAULT_EXPAND_CONFIG={BLOCK_N:64,BLOCK_K:16}。moe_lora_align 通过 JIT 编译 moe_lora_align_kernel.cu：文件按 #ifndef USE_ROCM 选择 cub/hipcub，固定 WARP_SIZE 32，无 MACA 分支。fused_moe_lora_kernel 的 use_gdc = is_sm90_supported() || is_blackwell_supported()，MACA 均为假故 USE_GDC/launch_pdl=False。TRTLLM LoRA 覆盖层需要 flashinfer 与 SM100/SM120 cubin（supported_major_versions=[10,12]），trtllm kernel_utils 的 launch_pdl 为 NVIDIA-only metadata；kimi_k2_moe_fused_gate 仅校验 dtype/shape 无 arch 校验，但仍依赖 TRTLLM/FI 调用链。'
- id: sglang-maca-mamba-boundary
  kind: code
  section: Mamba 与 kvcacheio：JIT 精度与传输路径
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mamba-causal-conv1d
  - mamba-causal-triton
  - mamba-transfer-cuh
  - mamba-hicache
  locator: python/sglang/kernels/ops/mamba/causal_conv1d.py#L28-L50
  note: 'causal_conv1d JIT 以 get_jit_cuda_arch() 的 (major,minor)==(9,0) 决定 use_fast_math 与 math_mode，其余（含 MACA）一律 precise_math 且不追加 --use_fast_math；causal_conv1d_triton 的 pdl_kwargs 仅在 is_arch_support_pdl() 为真（MACA 为假）时启用。transfer_mamba JIT 以 kBlockSize=1024、kBlockQuotaBackup/Load=2、kBytesPerThreadPerStep=16 搬运，并通过 hicache.cuh 的 __MACA_ARCH__/__MACACC__/__MACA__/__MXCC__ 宏切到 SGL_HICACHE_USE_PORTABLE_MEMORY_OPS=1 的 portable load/store（无 PTX 缓存提示）；mamba_state_indices_triton 仅按 is_cuda/is_npu/is_cpu 之外的 Triton 通用路径。'
- id: sglang-maca-communication-boundary
  kind: code
  section: 通信：multimem PTX 与 SM90 门槛
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - comm-init
  - comm-allreduce-fusion
  - comm-mhc
  - comm-nvlink
  - comm-ptx
  - comm-car-cuh
  locator: python/sglang/kernels/jit/include/sgl_kernel/distributed/ptx.cuh#L90-L262
  note: '通信范围无 is_maca 分支。distributed/ptx.cuh 在 !defined(USE_ROCM) && !defined(__MACACC__) 下定义 self-tagged 64-bit 助手；ld_multimem_16B/st_multimem_16B 以 SGL_ARCH_HOPPER_OR_GREATER 为前提，而 utils.cuh 在 __MACACC__ 下该宏为 0，故 MACA 编译期走 assert(false) 分支。custom_all_reduce.cuh 的 1shot/2shot pull 走 MultiCastImpl load_reduce/store_multi（multimem）；nvlink_comm.cuh push/pull 使用 st_multimem_16B/ld_multimem_16B 且要求 __SymmetricMemory.rendezvous().multicast_ptr 非零。all_reduce_fusion.py 的 require_cluster_launch_arch 在 is_hip_runtime() 或 major<9 时抛 RuntimeError；all_reduce_fusion.cuh 使用 barrier.cluster.arrive/wait 与 __cluster_dims__；all_reduce_mhc_hip.cu/.cuh 依赖 AITER 且 #ifndef USE_ROCM #error；ipc_a2a.cuh 用 mov.u64 %globaltimer。communication/__init__.py 登记 moe_finalize_shared_gate_all_reduce 需要 min_sm=(9,0)，其余 CUDA capability。'
- id: sglang-maca-hadamard-deepselect-boundary
  kind: code
  section: fast-Hadamard 与 deep_select：32-lane 与 SM90/SM100 前提
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - hadamard-py
  - hadamard-jit
  - hadamard-common
  - deepselect-py
  - deepselect-v3c
  - deepselect-common
  - deepselect-kerutils
  locator: python/sglang/kernels/ops/quantization/hadamard.py#L12-L90
  note: 'hadamard.py 的 JIT 导出 5 个入口（hadamard_transform/_12n/_20n/_28n/_40n，pad 倍数 8/48/80/112/160），要求 x.is_cuda，无 arch/MACA 判断；hadamard_jit.cuh 固定 kWarpSize=min(kNThreads,32)、kSmemExchangeSize=min(N*4,32KiB)、12N/20N/28N/40N 的 max smem 为 24/40/28/40 KiB，log_N=3..15 映射到 1/2/4/8/16/32/32/128/256 线程；common.h 的 FULL_MASK=0xffffffff 与 __shfl_xor_sync(FULL_MASK,...) 假设 32-lane 逻辑 warp；无 MACA 分支。deep_select.py 的 SUPPORTED_CUDA_ARCHS=((9,0),(10,0),(10,3))、is_deep_select_supported() 检查 torch.version.cuda 与 get_device_capability；JIT 依赖 cutlass、--expt-extended-lambda/--ftz=false/-Xptxas=--register-usage-level=10；cluster tuning 8 CTA（SM90，min vocab 128Ki）或 16 CTA（其余，512Ki）；vendor v3_cluster 使用 st.async.weak.shared::cluster.mbarrier PTX、canonical_warp_idx_sync、lane_idx=threadIdx.x%32；common_parts 使用 CUtensorMap（128B swizzle）与 __reduce_add_sync(0xFFFFFFFF,...)；kerutils 对 __CUDA_ARCH__<800 静态断言失败。'
---
# SGLang MACA 内核审计：Speculative、LoRA、Mamba/通信与 fast-Hadamard/deep_select

本卡逐文件审计 `sglang@1c1ca8ba367ba7ff3032870c30fd197926164d1f` 中 `python/sglang/kernels/ops/{speculative,lora,mamba,communication}/` 与 `python/sglang/kernels/jit/csrc/{speculative,lora,fast-hadamard-transform,deep_select,distributed}/`（含其调用的 `jit/include` 头）在 MACA 平台的真实适配状态。与 sglang 层内分派卡不同，这里有**大量文件完全没有 MACA 条件分支**；本卡的价值是把“MACA 已适配”“依赖通用 `__MACACC__` 工具头”“仅 NVIDIA/AMD 路径”和“需 SM90/SM100 才能编译”四类边界明确分开。MACA 硬件口径见 [C500 硬件卡](../../../metax/hardware/guides/c500.md)（`c500.md:178`：`StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`）。

## 核心结论

- **整个审计范围没有一处 `is_maca()` / `is_maca_runtime()` 分支**：`speculative/lora/mamba/communication` 的 Python 与 JIT C++ 文件全部以 `is_cuda/is_hip/is_musa/is_xpu`、`is_sm90_supported()/is_blackwell_supported()`、`is_arch_support_pdl()` 或裸 `__CUDA_ARCH__` 为条件；MACA 支持只能通过这些通用条件间接落位，或由 OOT platform 钩子（`current_platform.get_speculative_cache_locs_fn()`，`sglang/python/sglang/kernels/ops/speculative/cache_locs.py:30-37`）补齐。
- **唯一显式 MACA 专用代码在 `speculative/sampling.cuh` 与 `distributed/ptx.cuh`**：前者有 4 处 `__MACACC__`：`SamplingStorage<DType, Threads, ...>` 增加 `DType` 模板实参（`sglang/python/sglang/kernels/jit/include/sgl_kernel/speculative/sampling.cuh:31-39`）、`temp_storage.sampled_id = d - 1`（`:141-146`）、`DeviceSamplingFromProb<... DType>`（`:169-176`）、跳过 `last_valid_id` 回退（`:189-198`）；后者把 self-tagged 64-bit helper 包在 `!defined(USE_ROCM) && !defined(__MACACC__)`（`sglang/python/sglang/kernels/jit/include/sgl_kernel/distributed/ptx.cuh:244-258`）。
- **32-lane 假设贯穿多类内核，与 C500 64-thread wave 存在口径差**：`sgl_kernel/utils.cuh` 把 `kWarpThreads` 固定 32（`sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:171-173`），`moe_lora_align_kernel.cu` 固定 `#define WARP_SIZE 32`（`sglang/python/sglang/kernels/jit/csrc/lora/moe_lora_align_kernel.cu:41-44`），Fast Hadamard 令 `kWarpSize = kNThreads < 32 ? kNThreads : 32` 并用 `FULL_MASK 0xffffffff`（`hadamard_jit.cuh:130-134`、`fast_hadamard_transform_common.h:12`），deep_select 用 `lane_idx = threadIdx.x % 32` 与 `__reduce_add_sync(0xFFFFFFFF, ...)`（`v3_cluster/topk_select.cuh:80-81`、`common_parts.cuh:609-618`）。这些代码按逻辑 32-lane 编写，MACA 编译后的 shuffle/reduce 语义须按 cu-bridge 实现复核，不能直接套用 wave=64 的物理分组。
- **Triton LoRA/MoE 与通信的 SM90/SM100 门槛在 MACA 上直接失败或关闭**：`fused_moe_lora_kernel.py` 的 `use_gdc = is_sm90_supported() or is_blackwell_supported()`（`:245`、`:354`）在 MACA 为假；`all_reduce_fusion.require_cluster_launch_arch()` 在 `is_hip_runtime() or major < 9` 时抛错（`all_reduce_fusion.py:113-120`）；`all_reduce_mhc_hip.cuh` 顶层 `#ifndef USE_ROCM #error`（`:8-10`）；`deep_select` 只把 `(9,0)/(10,0)/(10,3)` 列为支持架构（`deep_select.py:79`、`:182-187`）。
- **fast-Hadamard 与 deep_select 是“未适配但可能编译”的高风险区**：Hadamard 只检查 `x.is_cuda` 并 JIT 编译纯 CUDA 头（`hadamard.py:41-42`、`hadamard_jit.cuh:36-84`）；deep_select 的 vendor 代码依赖 `cutlass`/`cute` TMA、`CUtensorMap`、`st.async...shared::cluster`、`__reduce_add_sync` 与 kerutils `__CUDA_ARCH__ >= 800` 断言（`deep_select/vendor/cuda_kernels/common_parts.cuh:529-555`、`v3_cluster/topk_select.cuh:14-27`、`kerutils/device/cuda/common.h:42-45`），不满足 SM90+ 时只能依赖 `is_deep_select_supported()` 在调用前置否。
- **Mamba/通信里少数真正为 MACA 铺路的通用机制**：`causal_conv1d` 仅在 arch==(9,0) 用 fast_math，其余走 precise_math（`causal_conv1d.py:35-47`）；`causal_conv1d_triton` 的 PDL 经 `is_arch_support_pdl()` 对 MACA 关闭（`causal_conv1d_triton.py:1166`）；`transfer_mamba.cuh` 的 `kBlockSize=1024`/`kBytesPerThreadPerStep=16` 与 `hicache.cuh` 在 `__MACA_ARCH__/__MACACC__/__MACA__/__MXCC__` 下自动切 `SGL_HICACHE_USE_PORTABLE_MEMORY_OPS=1`（`hicache.cuh:58-61`）。

## 分派矩阵：文件 × MACA 适配状态

| 文件 | 是否含 MACA 分支 | MACA 实际行为 | 证据 |
|---|---|---|---|
| `ops/speculative/__init__.py` | 否 | 16 个 Triton KernelSpec 无 capability 约束；`div_argmax` 仅 `CapabilityRequirement.CUDA` | `sglang/python/sglang/kernels/ops/speculative/__init__.py:17-56` |
| `ops/speculative/cache_locs.py` | 否（有 OOT 钩子） | `_is_cuda or _is_hip or _is_musa or _is_xpu` 才走 Triton；否则先问 `current_platform.get_speculative_cache_locs_fn()`，再退化 NPU/CPU | `cache_locs.py:20-37`、`:536`、`:585-596` |
| `ops/speculative/spec_tree.py` / `eagle.py` / `multi_layer_eagle.py` | 否 | 纯 Triton；`multi_layer_eagle` 用 `tl.debug_barrier` 做右移 | `spec_tree.py:17-57`、`eagle.py:14-53`、`multi_layer_eagle.py:45-56` |
| `ops/speculative/tree.py` + `jit/csrc/speculative/tree.cuh` | 否 | JIT 加载 `speculative/tree.cuh`，`TensorMatcher` 以 `kDLGPU`/`kDLCUDA` 校验设备 | `tree.py:13-30`、`tree.cuh:38-66` |
| `ops/speculative/sampling.py` + `include/.../sampling.cuh` | **是（`__MACACC__`）** | `SamplingStorage`/`DeviceSamplingFromProb` 增 `DType`；`sampled_id=d-1`；跳过 `last_valid_id` | `sampling.py:14-27`、`sampling.cuh:31-39`、`:141-146`、`:169-176`、`:189-198` |
| `ops/speculative/reject_sampling.py` | 否 | 纯 Triton `speculative_sampling_classic_kernel`（`BLOCK_VERIFICATION` 分支） | `reject_sampling.py:34`、`:52`、`:242-292` |
| `ops/speculative/topk1.py` / `row_argmax.py` | 否 | 纯 Triton；`row_argmax` 以 `_SPLITS=64` 两段归约 | `topk1.py:11-52`、`row_argmax.py:16-51` |
| `ops/lora/dense/*` | 否 | 调优 JSON 仅 `device=NVIDIA_H200`；MACA 回落 DEFAULT 配置 | `lora_tuning_config.py:58-59`、`:86-116`、`:148-165` |
| `ops/lora/moe/fused_moe_lora_kernel.py` | 否 | `use_gdc = is_sm90_supported() or is_blackwell_supported()`，MACA 为 False | `fused_moe_lora_kernel.py:245-255`、`:354-364` |
| `ops/lora/moe/moe_lora_align.py` + `lora/moe_lora_align_kernel.cu` | 否 | cub 选择按 `#ifndef USE_ROCM`；`WARP_SIZE 32` | `moe_lora_align.py:11-32`、`moe_lora_align_kernel.cu:8-18`、`:41-44` |
| `ops/lora/moe/trtllm_lora_temp/*` | 否 | 依赖 flashinfer + `supported_major_versions=[10,12]` | `trtllm_lora_temp/jit.py:8-10`、`:60`、`SOURCE.md:1-20` |
| `ops/mamba/causal_conv1d.py` | 否 | 仅 `(9,0)` 用 fast_math，其余 precise_math | `causal_conv1d.py:31-47` |
| `ops/mamba/causal_conv1d_triton.py` | 否 | `pdl_kwargs` 经 `is_arch_support_pdl()` 决定，MACA 关闭 | `causal_conv1d_triton.py:1166` |
| `ops/mamba/transfer_mamba.py` + `kvcacheio/transfer_mamba.cuh` | 否（经 hicache 头） | `kBlockSize=1024`、16B/thread/step；hicache 在 `__MACACC__` 用 portable ops | `transfer_mamba.py:28-44`、`transfer_mamba.cuh:11-16`、`hicache.cuh:58-61` |
| `ops/communication/all_reduce_fusion.py` | 否 | `is_hip_runtime() or major < 9` 抛错；`__cluster_dims__` + cluster barrier | `all_reduce_fusion.py:113-120`、`all_reduce_fusion.cuh:62-66`、`:306` |
| `ops/communication/all_reduce_mhc_hip.py/.cuh` | 否（AMD 专属） | `#ifndef USE_ROCM #error`；AITER peer buffers | `all_reduce_mhc_hip.py:1-18`、`all_reduce_mhc_hip.cuh:8-10` |
| `ops/communication/nvlink_comm.py` + `distributed/nvlink_comm.cuh` | 否 | 需要 `_SymmetricMemory` multicast 指针；multimem 受 Hopper 宏门控 | `nvlink_comm.py:23-36`、`nvlink_comm.cuh:145`、`:302-323` |
| `ops/communication/sp_collective.py` | 否 | 配置表仅 `NVIDIA_GB200/GB300` 设备名 | `sp_collective.py:40-58` |
| `jit/csrc/fast-hadamard-transform/*` | 否 | 32-lane shuffle、固定 24/40/28/40 KiB smem、`x.is_cuda` 检查 | `hadamard.py:41-90`、`hadamard_jit.cuh:36-84`、`:130-134` |
| `ops/attention/deep_select.py` + `jit/csrc/deep_select/*` | 否 | 仅支持 `(9,0)/(10,0)/(10,3)`；TMA/cluster PTX/`__reduce_add_sync` | `deep_select.py:79`、`:182-187`、`common_parts.cuh:529-555`、`:609-618` |

## Speculative：Triton 目录与 JIT tree/sampling

- **Triton 内核清册**：`ops/speculative/__init__.py` 的 `_TRITON_KERNELS` 列出 16 个 `(module, fn)`（`cache_locs`、`eagle`、`gather_spec_extras`、`multi_layer_eagle`、`spec_tree`、`topk1`、`ragged_verify_kernels`、`lilicorr`、`reject_sampling`、`row_argmax`、`reconstruct_tree`），全部仅注册 `KernelBackend.TRITON` 而无 `capabilities`；只有 `speculative.div_argmax` 显式加 `CapabilityRequirement.CUDA`（`sglang/python/sglang/kernels/ops/speculative/__init__.py:17-56`）。这表示 Triton MACA 后端能否跑由 Triton 编译器决定，sglang 侧不做 MACA 过滤。
- **cache_locs 的 OOT 逃生口**：模块顶层计算 `_is_cuda/_is_hip/_is_musa/_is_xpu/_is_npu/_is_cpu`（`cache_locs.py:20-24`）；`assign_extend_cache_locs_uniform_func` 仅在 `_is_cuda or _is_hip or _is_musa or _is_xpu` 为真时走 Triton，否则回退到带 `end_offset` 的通用函数（`:536`）；`assign_extend_cache_locs_func` 先调用 `_get_oot_speculative_cache_locs_fn()`，仅当 `current_platform.is_out_of_tree()` 时返回平台钩子（`:30-37`、`:585-588`），之后才按 CUDA/AMD/MUSA/XPU → NPU → CPU 分支（`:590-634`）。MACA 若以 OOT 平台插件接入且实现该钩子，可绕过 Triton 假设；否则在 `is_cuda()` 为假时没有 MACA 分支可落。
- **tree JIT 的设备校验**：`ops/speculative/tree.py` 的 `load_jit("speculative_tree", cuda_files=["speculative/tree.cuh"], ...)` 导出 `build_tree_kernel_efficient`/`verify_tree_greedy`/`reconstruct_indices_from_tree_mask`（`tree.py:13-30`）；`csrc/speculative/tree.cuh` 用 `TensorMatcher(...).with_device<kDLGPU>(device)` 与 `kDLCUDA` 校验张量（`tree.cuh:38-66`），上限 `draft_token_num <= 1024`、`tree_mask_mode ∈ [0,2]`，并分别校验 `QLEN_ONLY_BITPACKING`（`draft_token_num <= 32`，每项 1/2/4 B）与 `QLEN_ONLY`（`bs*draft_token_num*draft_token_num` 字节）的 mask 字节下限（`tree.cuh:63-80`）。无 MACA 设备类型特判。
- **sampling 的 `__MACACC__` 差异**：`ops/speculative/sampling.py` 以 `vec_size = math.gcd(4, target_probs.shape[-1])` 选择 JIT 特化并声明 `extra_dependencies=["flashinfer"]`（`sampling.py:14-27`、`:51-55`）。`csrc/speculative/sampling.cuh` 固定 `block_threads = 1024`、`sizeof(SamplingStorage<float, block_threads, SCAN_ALGO, REDUCE_ALGO>)` 动态 smem，并在 launch 前 `cudaFuncSetAttribute(... cudaFuncAttributeMaxDynamicSharedMemorySize, smem_size)`；host 端校验 `std::gcd(4, vocab_size) == VecSize`、`threshold_single/acc ∈ [0,1]`（`sampling.cuh:44-105`）。共享头 `include/sgl_kernel/speculative/sampling.cuh` 在 `__MACACC__` 下把 `SamplingStorage` 变为带 `DType` 的模板、`sampled_id` 初始化为 `d-1`、`DeviceSamplingFromProb` 追加 `DType` 模板实参，并跳过 `if (sampled_id == d)` 的 `last_valid_id` 回退（`:31-39`、`:141-146`、`:169-176`、`:189-198`）。这是全范围唯一真正为 MACA 修改的 kernel 逻辑。
- **reject/verify 与 argmax 纯 Triton**：`reject_sampling.py` 的 `speculative_sampling_classic_kernel` 支持 `BLOCK_VERIFICATION` 分支（`reject_sampling.py:34`、`:52`），入口 `chain_speculative_sampling_triton` 在 `:242-292`；`topk1.py` 的 `_draft_topk1_partial_argmax_kernel` 用 `_DRAFT_TOPK1_BLOCK = 8192` 分块、`int64` 行基址防溢出，`_draft_topk1_finalize_kernel` 归约（`topk1.py:11-52`、`:74-83`）；`row_argmax.py` 用两段 split 归约（`_SPLITS=64`、`BLOCK=2048`、`num_warps=8` / `BLOCK=64`、`num_warps=2`，`row_argmax.py:16-51`、`:134-146`），并以 `NaNs priority` 匹配 torch 的 tie 规则（`:55-60`）。均无 MACA 分支。
- **ngram embedding JIT**：`ops/speculative/ngram_embedding.py` 编译 `speculative/ngram_embedding.cuh`（`ngram_embedding.py:14-30`）；C++ 常量 `kDecodeBlockSize = 256`、`kMaxComputeNGramIdsDecodeBlocks = 65535`、`kMaxUpdateTokenTableDecodeBlocks = 1024`（`ngram_embedding.cuh:20-22`），decode kernel 以 `kBlockSize=256` 和 65535/1024 block 上限 launch（`:357-359`、`:494-496`）；无 arch 分支。

## LoRA：dense 调优、moe align 与 TRTLLM SM100 隔离

- **dense 调优配置只对 NVIDIA_H200 存在**：`lora_tuning_config.py` 以 `get_device_name().replace(" ", "_")` 拼出 `lora_{kernel},K={K},R={R},S={S},device={device_name}.json`（`sglang/python/sglang/kernels/ops/lora/dense/lora_tuning_config.py:58-59`），目录 `csgmv_configs/triton_3_5_1/` 下只有 `device=NVIDIA_H200.json` 文件。找不到时 `get_lora_configs` 返回 `None`（`:86-116`），`get_lora_shrink_config` 回退 `DEFAULT_SHRINK_CONFIG = {"BLOCK_N": 16, "BLOCK_K": 256}`（`:121-125`、`:148-149`），`get_lora_expand_config` 回退 `DEFAULT_EXPAND_CONFIG = {"BLOCK_N": 64, "BLOCK_K": 16}`（`:151-165`）。MACA 不命中调优文件，按默认 tile 运行。
- **LoRA Triton 清册与 GDC 门槛**：`ops/lora/__init__.py` 登记 14 个 Triton KernelSpec（dense SGMV/embedding/QKV/gate_up/kv_b、moe fused_moe_lora/virtual_experts）（`sglang/python/sglang/kernels/ops/lora/__init__.py:10-34`）。`fused_moe_lora_kernel.py` 的 shrink/expand 两处都写 `use_gdc = is_sm90_supported() or is_blackwell_supported()`，并把 `USE_GDC` 与 `launch_pdl` 一起设为该值（`sglang/python/sglang/kernels/ops/lora/moe/fused_moe_lora_kernel.py:245-255`、`:354-364`）——MACA 上两者均为 False，不启用 cluster/GDC 或 PDL。
- **moe_lora_align 的 cub 与 32-lane 常量**：`moe_lora_align.py` JIT 编译 `lora/moe_lora_align_kernel.cu`，导出 `MoeLoraAlignBlockSizeKernel<args>::run`（`moe_lora_align.py:11-32`）。CU 文件按 `#ifndef USE_ROCM` 选择 `<cub/cub.cuh>`，否则 `<hipcub/hipcub.hpp>` 并定义 `namespace cub = hipcub` 与 `cuda*` 到对应 AMD 运行时 API 的宏映射；`#ifndef WARP_SIZE #define WARP_SIZE 32`（`moe_lora_align_kernel.cu:8-18`、`:20-38`、`:41-44`）。该文件没有 MACA/`__MACACC__` 分支；`WARP_SIZE 32` 与 C500 物理 wave 64 的关系需实测。
- **TRTLLM LoRA 覆盖层是 SM100-only 外部依赖**：`trtllm_lora_temp/jit.py` 的 `gen_sgl_trtllm_gen_fused_moe_sm100_module()` 导入 `flashinfer` 的 `ArtifactPath.TRTLLM_GEN_BMM`、`get_artifact`/`get_meta_hash`，要求 flashinfer 与 `flashinfer_cubin` 的 `trtllmGen_bmm_export` cubin，并以 `supported_major_versions=[10, 12]` 取 nvcc flags（`sglang/python/sglang/kernels/ops/lora/moe/trtllm_lora_temp/jit.py:8-10`、`:35-60`）；`SOURCE.md` 说明其 overlay 仅编译 `trtllm_fused_moe_*` 并在 include 顺序上 shadow flashinfer 原头（`SOURCE.md:1-20`）。`trtllm_lora_temp/kimi_k2_moe_fused_gate.py` 只做 dtype/ndim/shape 断言后 JIT 编译 `kimi_k2_moe_fused_gate.cuh`（`kimi_k2_moe_fused_gate.py:14-22`、`:38-50`），本身无 arch 检查，但整条 backend 由 SM100 入口门控；`topk_softmax_pack.py` 断言 `num_experts` 为 2 的幂且 ≤512（`topk_softmax_pack.py:75-80`）；`dense/trtllm_lora_temp/kernel_utils.py` 的 `get_pdl_launch_metadata()` 注释称 `launch_pdl` 是 NVIDIA-only Triton metadata，并按 `is_arch_support_pdl()` 返回（`kernel_utils.py:7-14`）。

## Mamba 与 kvcacheio：JIT 精度与传输路径

- **causal_conv1d 的精度分叉**：`causal_conv1d.py` 依据 `arch = get_jit_cuda_arch()`，仅 `(arch.major, arch.minor) == (9, 0)` 时 `use_fast_math=True` 并令 `math_mode="fast_math"`、`extra_cuda_cflags=["--use_fast_math"]`；其他架构（含 MACA）一律 `precise_math` 且不追加 fast-math flag（`sglang/python/sglang/kernels/ops/mamba/causal_conv1d.py:31-47`）。注释明确这是为了对齐 AOT wheel 的 SM90 fast-math 与其他 arch precise-math 构建的 bit 一致性。
- **causal_conv1d_triton 的 PDL 开关**：`causal_conv1d_triton.py` 导入 `is_arch_support_pdl`（`:13`），`causal_conv1d_update` 末尾 `pdl_kwargs = {"USE_GDC": True, "launch_pdl": True} if is_arch_support_pdl() else {}` 并展开进 launch（`:1166`、`:1227`）。`is_arch_support_pdl()` 对 `is_maca_runtime()` 返回 False（`sglang/python/sglang/kernels/jit/utils/arch.py:172-176`），因此 MACA 不传 PDL 参数。
- **transfer_mamba 的搬运常量**：`transfer_mamba.py` JIT 编译 `kvcacheio/transfer_mamba.cuh` 并导出 `TransferMambaKernel::run_pf_lf/run_lf_pf`（`transfer_mamba.py:28-44`）；CUH 定义 `kBlockSize = 1024`、`kBlockQuotaBackup = 2`、`kBlockQuotaLoad = 2`、`kBytesPerThreadPerStep = 16`、`kBytesPerBlockPerStep = 16384`，两个 kernel 都用 `__launch_bounds__(kBlockSize, 1)`，按 `uint4`（16 B）双缓冲 load/store（`transfer_mamba.cuh:11-16`、`:33-65`）。无 MACA 分支。
- **hicache.cuh 的 portable memory ops**：`transfer_mamba.cuh` 包含 `hicache.cuh`。后者在 `#if defined(__MACA_ARCH__) || defined(__MACACC__) || defined(__MACA__) || defined(__MXCC__)` 时定义 `SGL_HICACHE_USE_PORTABLE_MEMORY_OPS 1`，否则 0（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:58-61`），并在 load/store 路径用 `#if SGL_HICACHE_USE_PORTABLE_MEMORY_OPS` 切到 plain pointer 读写而非 PTX 缓存提示（`:106-120`）。这是 kvcacheio 头中少见的、以多组 MACA 宏名兜底的显式适配。
- **mamba replay 状态索引**：`mamba_state_indices_triton.py` 的 `_fused_replay_state_indices_kernel` 把 `req_pool_indices` 行零初始化、`mamba_index_mapping` gather、`v2p` 可选翻译与 `-1` padding 融合为单次 launch（`mamba_state_indices_triton.py:1-10`、`:25-50`），供 `MambaAttnBackendBase._replay_metadata` 刷新 CUDAGraph 捕获的 per-bs `state_indices_list`；无 arch 分支。

## 通信：multimem PTX 与 SM90 门槛

- **注册表 capability**：`ops/communication/__init__.py` 只给 `moe_finalize_shared_gate_all_reduce` 登记 `CapabilityRequirement.cuda(min_sm=(9, 0))`（`sglang/python/sglang/kernels/ops/communication/__init__.py:17-27`），其余 `all_reduce_residual`、`gemm_ag`、`sp_collective` 的 10 个 JIT op 标 `CapabilityRequirement.CUDA`（`:30-50`）；没有 MACA capability 或 `is_maca` 判断。
- **cluster all-reduce 的硬门槛**：`all_reduce_fusion.py` 的 `require_cluster_launch_arch()` 在 `is_hip_runtime() or get_jit_cuda_arch().major < 9` 时 `raise RuntimeError("fused all-reduce cluster kernels require CUDA SM90 or newer")`（`sglang/python/sglang/kernels/ops/communication/all_reduce_fusion.py:113-120`），`_jit_module` 与后续入口都先调它（`:128`、`:244`）。CUH 使用 `barrier.cluster.arrive.relaxed.aligned` / `barrier.cluster.wait.aligned` 与 `__cluster_dims__(1, kClusterSize, 1)`（`sglang/python/sglang/kernels/jit/csrc/distributed/all_reduce_fusion.cuh:62-66`、`:306`）。若 MACA 上 `get_device_capability()` 返回 (8,0)，该路径在 host 端即拒绝。
- **multimem 的唯一编译门**：`include/sgl_kernel/distributed/ptx.cuh` 的 `ld_multimem_16B`/`st_multimem_16B` 以 `#if SGL_ARCH_HOPPER_OR_GREATER` 为条件，否则 `assert(false && "multimem load/store is only supported on Hopper or later architecture")`（`sglang/python/sglang/kernels/jit/include/sgl_kernel/distributed/ptx.cuh:95-123`、`:149-158`）。而 `sgl_kernel/utils.cuh` 在 `__MACACC__` 下把 `SGL_ARCH_HOPPER_OR_GREATER` 定义为 0（`utils.cuh:137-155`），因此 MACA 上这两种 multimem helper 只能落到 `assert(false)` 分支。`ptx.cuh` 的 self-tagged 64-bit 助手则整个包在 `#if !defined(USE_ROCM) && !defined(__MACACC__)`（`:244-258`）。
- **custom all-reduce 的三算法**：`custom_all_reduce.cuh` 的 `MultiCastImpl` 调 `device::ptx::ld_multimem_16B`/`st_multimem_16B`（`sglang/python/sglang/kernels/jit/csrc/distributed/custom_all_reduce.cuh:123-127`），`all_reduce_1shot_push_kernel`/`all_reduce_1shot_pull_kernel`/`all_reduce_2shot_pull_kernel` 使用 `__grid_constant__` 与 `PDLWaitPrimary/PDLTriggerSecondary`（`:137`、`:212`、`:241`）。`all_reduce.py` 的 IPC manager 链接 `-L{cuda_stubs_dir()}`、`-lcuda`（`all_reduce.py:180-190`），并为 communicator 提供 `PushPlane`/`PullPlane`。
- **NVLS multicast 与 MNNVL**：`nvlink_comm.py` 的 `get_multicast_ptr` 调用 `torch._C._distributed_c10d._SymmetricMemory.rendezvous(tensor).multicast_ptr` 并断言非零（`sglang/python/sglang/kernels/ops/communication/nvlink_comm.py:23-30`）；CUH 的 push kernel 在 `kUseMulticast` 分支用 `st_multimem_16B`（`nvlink_comm.cuh:145`），pull kernel 用 `ld_multimem_16B`/`st_multimem_16B`（`:302-323`、`:336-346`）。`sp_collective.py` 的 tuning 表只按 `device_name=NVIDIA_GB200/GB300` 查 JSON（`sp_collective.py:40-58`，仓内配置文件仅 `world=4/8/16,H=7168,device_name=NVIDIA_GB200/GB300.json`）。
- **AMD AITER 专属路径**：`all_reduce_mhc_hip.py` 导入 `aiter.dist.device_communicators.custom_all_reduce.CustomAllreduce` 并传 `extra_include_paths=[f"{AITER_CSRC_DIR}/include"]`（`all_reduce_mhc_hip.py:1-18`）；对应 CUH 顶部 `#ifndef USE_ROCM #error`（要求 AITER 的 AMD 自定义 all-reduce 环境，`all_reduce_mhc_hip.cuh:8-10`），MACA 编译该文件必然报错。`ipc_a2a.py` JIT 编译 `distributed/ipc_a2a.cuh`（`ipc_a2a.py:6-17`），CUH 的 `now_ns()` 内联 `asm volatile("mov.u64 %0, %%globaltimer;")`（`ipc_a2a.cuh:10-14`），属于 CUDA PTX。

## fast-Hadamard 与 deep_select：32-lane 与 SM90/SM100 前提

- **Hadamard Python 入口与 pad 规则**：`hadamard.py` JIT 编译 `fast-hadamard-transform/hadamard_jit.cuh`，导出 `hadamard_transform`、`_12n`、`_20n`、`_28n`、`_40n` 五个 wrapper（`sglang/python/sglang/kernels/ops/quantization/hadamard.py:12-33`）；`_hadamard_transform_impl` 要求 `x.is_cuda`，按 `pad_multiple` 补齐（普通 8、12n 48、20n 80、28n 112、40n 160），再 reshape 行进 kernel、写回后裁剪（`:36-90`）。无 arch/MACA 判断；`is_cuda` 在 MetaX torch 下是否为真属未决边界。
- **Hadamard traits 与 smem**：`hadamard_jit.cuh` 的 `FastHadamardKernelTraits` 令 `kNElts = 4`（4B dtype）或 8（2B）、向量为 `kNElts*kNBytes`，`kSmemExchangeSize = min(N*4, 32KiB)`；`FastHadamardMNKernelTraits` 对 12N/20N/28N/40N 设 `kMaxDim/kMaxSmem = 12/24 KiB、20/40 KiB、28/28 KiB、40/40 KiB`（`:36-84`）。kernel 内 `kWarpSize = kNThreads < 32 ? kNThreads : 32`、`kLogWarpSize = cilog2(kWarpSize)`、`kNWarps = kNThreads / kWarpSize`，并调用 `exchange_smem_pre<...>` 做 XOR-swizzle smem 交换（`:119-160`）；`set_max_dynamic_smem` 在 `kSmemSize >= 48*1024` 时调用 `cudaFuncSetAttribute(..., MaxDynamicSharedMemorySize)`（`:199-214`）。
- **Hadamard log_N 线程表与 32-lane shuffle**：`fast_hadamard_transform_cuda` 将 `log_N = 3..15` 映射到 `kNThreads = 1,2,4,8,16,32,32,128,256,256,...`（`hadamard_jit.cuh:224-252`）；`hadamard_mult_warp` 以 `lane_id = threadIdx.x % N`、`__shfl_xor_sync(FULL_MASK, x[c][i], lane_mask)` 做蝶形；`Allreduce<THREADS>` 限定 `THREADS ∈ {32,16,8,4}` 并用 `__shfl_xor_sync(uint32_t(-1), ...)`；`FULL_MASK` 固定 `0xffffffff`（`fast_hadamard_transform_common.h:12`、`:70-85`、`:119-135`）。这些是典型 CUDA 32-lane warp 原语，MACA 上需验证 cu-bridge 的 `__shfl_xor_sync` 语义与 64-lane wave 的 mask 兼容性。
- **Hadamard 特殊小点数**：`fast_hadamard_transform_special.h` 的 `hadamard_mult_thread_12/20/28/40` 为纯寄存器稠密矩阵乘（12 点展开为 12 行加减，`:12-30`），无 sync/shuffle/SMEM；它们与 warp/smem 交换组合构成 12N/20N/28N/40N 变体。
- **deep_select 的架构白名单**：`deep_select.py` 定义 `_INPUT_STRIDE_ALIGNMENT_BYTES = 128`、`_OUTPUT_STRIDE_ALIGNMENT_BYTES = 32`（`sglang/python/sglang/kernels/ops/attention/deep_select.py:19-20`），`SUPPORTED_CUDA_ARCHS = ((9, 0), (10, 0), (10, 3))`（`:79`）；`_cluster_tuning` 返回 `major == 9 → (8, 128*1024)`，否则 `(16, 512*1024)`（`:83-86`）；`is_deep_select_supported()` 检查 `torch.version.cuda is not None and torch.cuda.is_available()` 且 capability 在白名单内（`:182-187`）。JIT 模块要求 `extra_dependencies=["cutlass"]` 与 flags `--expt-extended-lambda --use_fast_math --ftz=false -Xptxas=--register-usage-level=10`（`:157-163`）。
- **deep_select vendor 的 TMA/cluster/SM80+ 依赖**：`vendor/cuda_kernels/v3/topk_select.cuh` include `<cute/arch/copy_sm90_tma.hpp>` 与 `<cutlass/kernel_launch.h>`，kernel 内用 `cutlass::canonical_warp_idx_sync()`、`lane_idx = threadIdx.x % 32`、`CUTE_ALIGNAS(1024)`（`v3/topk_select.cuh:10-18`、`:53-54`）；`v3_cluster/topk_select.cuh` 另有 `<cute/arch/cluster_sm90.hpp>`、`st.async.weak.shared::cluster.mbarrier::complete_tx::bytes.s32` PTX、`static_assert(Config::cluster_size == 8 || Config::cluster_size == 16)`（`v3_cluster/topk_select.cuh:10-27`、`:55`）；`common_parts.cuh` 用 `CUtensorMap` + `CU_TENSOR_MAP_SWIZZLE_128B`/`L2_PROMOTION_L2_256B` 建 TMA tensor map（`:529-555`），并以 `__reduce_add_sync(0xFFFFFFFF, ...)` 做 warp 归约（`:606-620`）。`vendor/3rdparty/kerutils/include/kerutils/device/cuda/common.h` 对 `__CUDA_ARCH__ < 800` 直接 `static_assert(false, "kerutils doesn't support SM architectures below SM80")`，并按 SM90/SM100 定义 `KERUTILS_ENABLE_SM90/SM90A/SM100/SM100A/SM103A`（`:42-56`）。这些结构在 MACA（无 Hopper TMA/cluster）上无法按原语义编译或运行。

## 硬件约束与执行流

C500 硬件基线（见 [C500 硬件卡](../../../metax/hardware/guides/c500.md)）：每 AP 2048 threads、64 KiB shared 总容量、131072×32-bit 寄存器、物理 wave=64；保守 occupancy 公式 `StaticActiveWarp = min(floor(2048 / mtreg), floor(800 / streg))`（`c500.md:178`，104 STREG 时 7 waves/PEU）。与本节直接相关的约束：

1. **32-lane 逻辑原语 vs 64-thread wave**：`__shfl_xor_sync(FULL_MASK=0xffffffff, ...)`、`__reduce_add_sync(0xFFFFFFFF, ...)`、`% 32` 的 `lane_idx` 全部假设 32 线程逻辑 warp；C500 一个物理 wave 是 64 线程。代码用 `kWarpSize = min(kNThreads,32)` 或显式 `WARP_SIZE 32` 把逻辑宽度压回 32，但硬件 lane 映射是 `__MACACC__` 由 cu-bridge 决定。见 `sgl_kernel/utils.cuh:171-184`、`fast_hadamard_transform_common.h:12`、`moe_lora_align_kernel.cu:41-44`。
2. **Hadamard 共享内存上界**：`kSmemExchangeSize = min(N*4, 32 KiB)`；12N/20N/28N/40N 的 `kMaxSmem` 分别为 24/40/28/40 KiB；`set_max_dynamic_smem` 在 ≥48 KiB 时需 `cudaFuncSetAttribute` opt-in。C500 每 block 64 KiB 上限下，这些静态 shared 设计在数值上可容纳，但 40 KiB 与 48 KiB 的 opt-in 路径需确认 cu-bridge 是否实现 `cudaFuncAttributeMaxDynamicSharedMemorySize` 等价行为（`hadamard_jit.cuh:36-84`、`:199-214`）。
3. **deep_select 对齐与 TMA 盒宽**：输入 stride 对齐 128 B，输出对齐 32 B；TMA 每行 128 B（`NUM_BYTES_PER_TMA_ROW = 128`）、swizzle 128 B、每 segment 512 元素（`deep_select.py:19-20`、`common_parts.cuh:515-555`）。这些常量与 `CUtensorMap` 是 NVIDIA TMA 专有契约。
4. **通信搬运粒度**：`transfer_mamba` 固定 `kBlockSize=1024`、`kBytesPerThreadPerStep=16`、`kBytesPerBlockPerStep=16384`（`transfer_mamba.cuh:11-16`）；`moe_lora_align_kernel.cu` 固定 `WARP_SIZE 32`；`custom_all_reduce` 的 `ALL_REDUCE_KERNEL` 为 `__launch_bounds__(1024, 1)`（`custom_all_reduce.cuh:135`）。MACA 线程块上限 1024 threads 与这些 launch_bounds 数值一致。

```text
MACA 请求进入本范围代码
├─ ops/speculative/*（Triton）
│    ├─ cache_locs: OOT platform hook? -> platform fn : (_is_cuda|_is_hip|_is_musa|_is_xpu) ? Triton : NPU/CPU
│    ├─ tree.py -> JIT csrc/speculative/tree.cuh (kDLCUDA/kDLGPU matcher; 无 MACA 特判)
│    ├─ sampling.py -> math.gcd(4, vocab) -> JIT include/sgl_kernel/speculative/sampling.cuh
│    │     └─ __MACACC__: SamplingStorage<DType,...> / sampled_id=d-1 / DeviceSamplingFromProb<...,DType> / 跳过 last_valid_id
│    └─ reject/topk1/row_argmax/spec_tree/eagle: 纯 Triton（无 capability 约束）
├─ ops/lora/*
│    ├─ dense 调优: device=NVIDIA_H200 不命中 -> DEFAULT_SHRINK/EXPAND
│    ├─ fused_moe_lora: use_gdc = is_sm90_supported() || is_blackwell_supported() -> MACA false
│    ├─ moe_lora_align: JIT moe_lora_align_kernel.cu (WARP_SIZE 32, cub via !USE_ROCM)
│    └─ trtllm_lora_temp: flashinfer cubin + nvcc supported_major_versions=[10,12]
├─ ops/mamba + kvcacheio
│    ├─ causal_conv1d: arch==(9,0) ? fast_math : precise_math
│    ├─ causal_conv1d_triton: pdl_kwargs only if is_arch_support_pdl() (MACA false)
│    └─ transfer_mamba.cuh -> hicache.cuh: __MACACC__ -> SGL_HICACHE_USE_PORTABLE_MEMORY_OPS=1
├─ ops/communication + jit/csrc/distributed
│    ├─ all_reduce_fusion: is_hip_runtime() || major<9 -> RuntimeError
│    ├─ custom_all_reduce / nvlink_comm: multimem PTX -> SGL_ARCH_HOPPER_OR_GREATER (MACA 0) -> assert(false)
│    ├─ all_reduce_mhc_hip: #ifndef USE_ROCM #error
│    └─ sp_collective: config 仅 NVIDIA_GB200/GB300
└─ fast-Hadamard / deep_select
     ├─ hadamard: x.is_cuda; kWarpSize=min(kNThreads,32); FULL_MASK=0xffffffff; smem 24/40/28/40 KiB
     └─ deep_select: SUPPORTED_CUDA_ARCHS={(9,0),(10,0),(10,3)}; TMA CUtensorMap; cluster st.async; __reduce_add_sync; kerutils __CUDA_ARCH__>=800
```

## 陷阱五问速记表

| # | 现象 / 问题 | 真实陷阱 | 根因与证据 | 规避 / 检查 |
|---|---|---|---|---|
| 1 | 在 MACA 上直接调用 speculative sampling 报编译/模板错误 | `sampling.cuh` 是按 MetaX FlashInfer 的 typed `SamplingStorage` API 改写的；上游 flashinfer 头无该模板参数 | `include/sgl_kernel/speculative/sampling.cuh:31-39`、`:169-176`；依赖 `extra_dependencies=["flashinfer"]`（`sampling.py:22-27`） | 使用 MetaX 适配的 flashinfer 头；确认 `DType` 模板与 `sampled_id=d-1` 语义 |
| 2 | cache_locs 返回 None 或落到错误分支 | `assign_extend_cache_locs_func` 对非 CUDA/AMD/MUSA/XPU/NPU/CPU 没有 else 分支；MACA 只有 OOT platform 提供 `get_speculative_cache_locs_fn` 才安全 | `cache_locs.py:30-37`、`:536`、`:585-634` | 在 MACA OOT 平台实现该钩子，或确认 `is_cuda()` 为真走 Triton 分支并上机验证 |
| 3 | LoRA dense 性能远低于 H200 调优档 | 仅 `device=NVIDIA_H200.json` 存在；MACA 设备名不命中后回落固定 DEFAULT tile | `lora_tuning_config.py:58-59`、`:86-116`、`:121-165` | 用 `SGLANG_LORA_CONFIG_DIR` 提供 MACA 设备名调优 JSON；先测默认 tile 基线 |
| 4 | 通信 op 在 MACA 上编译失败或 assert | `ld/st_multimem_16B` 在 `SGL_ARCH_HOPPER_OR_GREATER`=0 时 `assert(false)`；`all_reduce_mhc_hip.cuh` 直接 `#error`；cluster all-reduce `major<9` 抛错 | `ptx.cuh:95-123`、`:149-158`；`utils.cuh:137-155`；`all_reduce_mhc_hip.cuh:8-10`；`all_reduce_fusion.py:113-120` | MACA 禁用 multimem/NVLS/cluster 与 AITER 路径；走 DeepEP/mcoplib/独立 allreduce 实现 |
| 5 | deep_select 在 C500 上编译或运行失败 | 只支持 `(9,0)/(10,0)/(10,3)`；vendor 使用 Hopper TMA、SM90 cluster PTX、`__reduce_add_sync`、kerutils SM80+ 断言 | `deep_select.py:79`、`:182-187`；`v3/topk_select.cuh:10-18`；`v3_cluster/topk_select.cuh:10-27`、`:55`；`common_parts.cuh:529-555`、`:606-620`；kerutils 包 `device/cuda/common.h:42-45` | 调用前用 `is_deep_select_supported()` 拦截；MACA 用 Triton/TileLang topk 替代 |
| 6 | Hadamard 在 MACA 数值错或同步异常 | `FULL_MASK=0xffffffff` + `__shfl_xor_sync` 假设 32-lane；`kWarpSize=min(kNThreads,32)` 硬压逻辑宽度；`x.is_cuda` 可能为真而设备是 MACA | `fast_hadamard_transform_common.h:12`、`:70-85`、`:119-135`；`hadamard_jit.cuh:130-134`；`hadamard.py:41-42` | 先验证 cu-bridge 的 shuffle 语义与 `is_cuda()` 返回值；否则用纯 Triton/TileLang 实现替代 |
| 7 | 以为“没有 is_maca 分支”等于“不涉及 MACA” | 通用 `is_arch_support_pdl()`、`__MACACC__` utils.cuh、hicache portable ops、`USE_ROCM` 分支都会改变 MACA 行为 | `arch.py:172-176`、`utils.cuh:137-184`、`hicache.cuh:58-61`、`moe_lora_align_kernel.cu:8-18` | 逐文件确认落点：MACA 专用 / 通用宏 / NVIDIA-only / SM90-only 四分类 |

## 源码证据（固定 HEAD）

固定修订：`sglang@1c1ca8ba367ba7ff3032870c30fd197926164d1f`。

| 路径 | 行范围 | 说明 |
|---|---|---|
| `python/sglang/kernels/ops/speculative/__init__.py` | 17-56 | Triton KernelSpec 清册与 div_argmax CUDA capability |
| `python/sglang/kernels/ops/speculative/cache_locs.py` | 20-37, 536, 585-596 | `is_*` 分支与 OOT `get_speculative_cache_locs_fn` |
| `python/sglang/kernels/ops/speculative/sampling.py` | 14-27, 51-55 | JIT sampling 包装与 vec_size |
| `python/sglang/kernels/jit/include/sgl_kernel/speculative/sampling.cuh` | 31-39, 141-146, 169-176, 189-198 | `__MACACC__` 四处差异 |
| `python/sglang/kernels/jit/csrc/speculative/sampling.cuh` | 44-105 | 1024 threads、动态 smem、15 参校验 |
| `python/sglang/kernels/jit/csrc/speculative/tree.cuh` | 38-80 | kDLGPU 校验、mask 字节下限 |
| `python/sglang/kernels/ops/speculative/tree.py` | 13-30 | JIT tree.cuh 包装 |
| `python/sglang/kernels/ops/speculative/reject_sampling.py` | 34, 52, 242-292 | Triton verification 分支 |
| `python/sglang/kernels/ops/speculative/topk1.py` | 11-52, 74-83 | draft topk1 分块 argmax |
| `python/sglang/kernels/ops/speculative/row_argmax.py` | 16-51, 97-146 | 两段归约与 div_argmax |
| `python/sglang/kernels/jit/csrc/speculative/ngram_embedding.cuh` | 20-22, 357-359 | kDecodeBlockSize=256 与 block 上限 |
| `python/sglang/kernels/ops/lora/dense/lora_tuning_config.py` | 58-59, 86-116, 148-165 | 设备名配置与 DEFAULT tile |
| `python/sglang/kernels/ops/lora/moe/fused_moe_lora_kernel.py` | 245-255, 354-364 | use_gdc 与 launch_pdl |
| `python/sglang/kernels/ops/lora/moe/moe_lora_align.py` | 11-32 | JIT align kernel 包装 |
| `python/sglang/kernels/jit/csrc/lora/moe_lora_align_kernel.cu` | 8-18, 41-44 | cub/hipcub 选择与 WARP_SIZE=32 |
| `python/sglang/kernels/ops/lora/moe/trtllm_lora_temp/jit.py` | 8-10, 60 | flashinfer cubin 与 major [10,12] |
| `python/sglang/kernels/ops/lora/moe/trtllm_lora_temp/SOURCE.md` | 1-20 | TRTLLM LoRA overlay 范围 |
| `python/sglang/kernels/ops/lora/moe/trtllm_lora_temp/kimi_k2_moe_fused_gate.py` | 14-22, 38-50 | K2 gate JIT 包装 |
| `python/sglang/kernels/ops/lora/moe/trtllm_lora_temp/topk_softmax_pack.py` | 75-80 | power-of-2 num_experts ≤512 |
| `python/sglang/kernels/ops/lora/dense/trtllm_lora_temp/kernel_utils.py` | 7-14 | launch_pdl NVIDIA-only |
| `python/sglang/kernels/ops/mamba/causal_conv1d.py` | 31-47 | (9,0) fast_math 否则 precise_math |
| `python/sglang/kernels/ops/mamba/causal_conv1d_triton.py` | 13, 1166 | is_arch_support_pdl → pdl_kwargs |
| `python/sglang/kernels/ops/mamba/transfer_mamba.py` | 28-44 | JIT transfer_mamba.cuh |
| `python/sglang/kernels/jit/csrc/kvcacheio/transfer_mamba.cuh` | 11-16, 33-65 | kBlockSize=1024、16B/thread/step |
| `python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh` | 58-61, 106-120 | `__MACACC__` portable memory ops |
| `python/sglang/kernels/ops/communication/__init__.py` | 17-27, 30-50 | capability 注册 |
| `python/sglang/kernels/ops/communication/all_reduce_fusion.py` | 113-120, 128, 244 | SM90+ 集群门槛 |
| `python/sglang/kernels/ops/communication/all_reduce_mhc_hip.py` | 1-18 | AITER 依赖 |
| `python/sglang/kernels/ops/communication/nvlink_comm.py` | 23-36 | multicast ptr 断言 |
| `python/sglang/kernels/ops/communication/sp_collective.py` | 40-58 | GB200/GB300 配置表 |
| `python/sglang/kernels/jit/csrc/distributed/custom_all_reduce.cuh` | 123-127, 135, 212, 241 | multimem 与 launch_bounds(1024,1) |
| `python/sglang/kernels/jit/csrc/distributed/nvlink_comm.cuh` | 145, 302-323 | st/ld_multimem_16B |
| `python/sglang/kernels/jit/csrc/distributed/all_reduce_fusion.cuh` | 62-66, 306 | cluster barrier 与 `__cluster_dims__` |
| `python/sglang/kernels/jit/csrc/distributed/all_reduce_mhc_hip.cuh` | 8-10 | `#ifndef USE_ROCM #error` |
| `python/sglang/kernels/jit/csrc/distributed/ipc_a2a.cuh` | 10-14 | `%globaltimer` PTX |
| `python/sglang/kernels/jit/include/sgl_kernel/distributed/ptx.cuh` | 95-123, 149-158, 244-258 | Hopper 门控 multimem 与 `__MACACC__` 排除 |
| `python/sglang/kernels/ops/quantization/hadamard.py` | 12-33, 36-90 | 五入口与 pad/`x.is_cuda` |
| `python/sglang/kernels/jit/csrc/fast-hadamard-transform/hadamard_jit.cuh` | 36-84, 119-160, 199-252 | traits、kWarpSize、smem、log_N |
| `python/sglang/kernels/jit/csrc/fast-hadamard-transform/fast_hadamard_transform_common.h` | 12, 70-85, 119-135 | FULL_MASK、Allreduce、shfl_xor |
| `python/sglang/kernels/jit/csrc/fast-hadamard-transform/fast_hadamard_transform_special.h` | 12-30 | 12 点稠密矩阵 |
| `python/sglang/kernels/ops/attention/deep_select.py` | 19-20, 79, 83-86, 157-163, 182-187 | 对齐、架构白名单、JIT flags |
| `python/sglang/kernels/jit/csrc/deep_select/vendor/cuda_kernels/v3/topk_select.cuh` | 10-18, 53-54 | TMA include、canonical warp、lane_idx |
| `python/sglang/kernels/jit/csrc/deep_select/vendor/cuda_kernels/v3_cluster/topk_select.cuh` | 10-27, 55, 80-81 | cluster PTX、cluster_size 8/16 |
| `python/sglang/kernels/jit/csrc/deep_select/vendor/cuda_kernels/common_parts.cuh` | 529-555, 606-620 | CUtensorMap、`__reduce_add_sync` |
| `python/sglang/kernels/jit/csrc/deep_select/vendor/3rdparty/kerutils/include/kerutils/device/cuda/common.h` | 42-56 | SM80 断言与 SM90/SM100 宏 |

## 未决问题与验证边界

- **全部未上机**：本卡为固定 SHA 静态源码审计，`verify.unverified`；未在 C500/C550/C600-U 上编译或运行任何 speculative/LoRA/Mamba/通信/Hadamard/deep_select kernel。
- **MACA 上 `torch.cuda.get_device_capability()` 返回值**：`all_reduce_fusion.require_cluster_launch_arch()` 与 `deep_select.is_deep_select_supported()` 都依赖该值；vLLM-metax 的 ISA 映射卡记录 MACA capability 8.0，但本仓未在目标环境直接断言。若返回 (8,0)，则 deep_select 白名单独占失败，Hadamard `causal_conv1d` 的 `(9,0)` 分支也不会走 fast_math。
- **`is_cuda()` 在 MetaX torch 下的取值**：`hadamard.py` 的 `if not x.is_cuda`、`ragged_verify_kernels.py` 的 `verify_lens.is_cuda` 选择、`cache_locs.py` 的 `_is_cuda` 分支都取决于它；若为真会进入 NVIDIA 风格路径，若为假则 cache_locs 只能靠 OOT 平台钩子。需实测确认。
- **cu-bridge 对 32-lane 原语的支持**：`__shfl_xor_sync(FULL_MASK)`、`__reduce_add_sync(0xFFFFFFFF, ...)`、`% 32` lane 索引、`cudaFuncSetAttribute(MaxDynamicSharedMemorySize)`、`cub::BlockRadixSort`/`BlockReduce` 在 MACA 编译器上的语义与可用性未验证；`moe_lora_align_kernel.cu` 的 `#ifndef USE_ROCM` 会走 `<cub/cub.cuh>`，而 cu-bridge 是否提供 cub 头未证实。
- **LoRA 调优缺位**：MACA 设备名没有对应 `csgmv_configs` JSON，默认 `BLOCK_N/K` 只是未调优基线；需要生成 MACA 设备名的调优 JSON 并测数值/性能。
- **TRTLLM LoRA 与 deep_select 不可用假设**：两者分别依赖 SM100/SM120 flashinfer cubin 与 Hopper TMA/cluster PTX；本卡未找到任何 MACA 分支，故按“MACA 不适用”处理，但未实际尝试编译以收集编译器首错。
- **通信替代路径**：MACA 上 `custom_all_reduce`/`nvlink_comm`/`all_reduce_fusion` 的 multimem/cluster 路径不可用；实际生产应用走 DeepEP/mcoplib/all_reduce_mhc 或自研集合通信，但超出本范围，需另卡验证。

相关卡：[SGLang MACA 层内分派](sglang-maca-attention-moe-and-quantization-layer-dispatch.md)、[SGLang MACA JIT/HiCache/Humming](sglang-maca-jit-kernels-hicache-and-humming-quant.md)、[Speculative 专题](speculative.md)、[Distributed 专题](distributed.md)、[Kernels 专题](kernels.md)、[vLLM-metax Python 层分派](../../vllm/guides/vllm-metax-python-platform-attention-moe-and-quant-dispatch.md)。
