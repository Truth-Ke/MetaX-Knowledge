---
type: Guide
title: 'vLLM-metax csrc 量化与 KV Cache 内核：libtorch_stable 的 MACA 适配、FP8/AWQ 量化与 MLA 融合'
description: '固定源码 vLLM-metax@2b99eff7 的 csrc/libtorch_stable 算子实现与 MACA 适配层：reshape_and_cache / flash / MLA / fp8_ds_mla 656B / grouped 写入内核、gather 与 cp_gather_cache 的 head_dim 白名单、async_util 同步回退、cuda_compat 逻辑 warp=32、FP8 量化 kFp8QuantVecSize=16/block=256 与 SDK 3.9.1.6 子正规数修正、layernorm_quant 静态 FP8、AWQ DivModFast/4bit 重排/GPTQ 启动白名单、RoPE 与 QK-Norm 融合的 USE_MACA BF16 早退；status draft，源码核验、未上机实测。'
tags:
- task.lookup
- task.optimization
- task.migration
- topic.kv_cache
- topic.quantization
- topic.operators
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: vllm-cache-reshape-kernel
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L266-L334
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-reshape-launch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L795-L825
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-flash-kernel
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L336-L422
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-flash-launch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L843-L920
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-mla-kernel
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L424-L470
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-mla-host
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L953-L1050
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-grouped-kernel
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L477-L528
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-grouped-host
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L1055-L1149
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-dsmla-kernel
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L530-L636
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-dsmla-host
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L976-L1049
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-gather
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L1396-L1465
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-cpgather
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L1651-L1740
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-swapbatch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L110-L170
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-divisor
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L31-L35
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-async-util
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/async_util.cuh#L22-L100
  locator: csrc/libtorch_stable/async_util.cuh
  role: implementation
- key: vllm-cuda-compat
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/core/cuda_compat.h#L35-L58
  locator: csrc/core/cuda_compat.h
  role: header
- key: vllm-moe-inl
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.inl#L1-L60
  locator: csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.inl
  role: implementation
- key: vllm-moe-guard
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu#L4-L10
  locator: csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu
  role: implementation
- key: vllm-moe-preprocess
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu#L142-L171
  locator: csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu
  role: implementation
- key: vllm-fp8-common-core
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu#L16-L60
  locator: csrc/libtorch_stable/quantization/w8a8/fp8/common.cu
  role: implementation
- key: vllm-fp8-common-kernels
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu#L125-L183
  locator: csrc/libtorch_stable/quantization/w8a8/fp8/common.cu
  role: implementation
- key: vllm-fp8-common-host
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu#L404-L455
  locator: csrc/libtorch_stable/quantization/w8a8/fp8/common.cu
  role: implementation
- key: vllm-fp8-quant-utils
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh#L16-L56
  locator: csrc/quantization/w8a8/fp8/metax/quant_utils.cuh
  role: header
- key: vllm-layernorm-quant-rms
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/layernorm_quant_kernels.cu#L22-L81
  locator: csrc/libtorch_stable/layernorm_quant_kernels.cu
  role: implementation
- key: vllm-layernorm-quant-fused
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/layernorm_quant_kernels.cu#L87-L155
  locator: csrc/libtorch_stable/layernorm_quant_kernels.cu
  role: implementation
- key: vllm-layernorm-quant-host
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/layernorm_quant_kernels.cu#L206-L246
  locator: csrc/libtorch_stable/layernorm_quant_kernels.cu
  role: implementation
- key: vllm-layernorm-quant-fused-host
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/layernorm_quant_kernels.cu#L264-L308
  locator: csrc/libtorch_stable/layernorm_quant_kernels.cu
  role: implementation
- key: vllm-awq-divmod
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu#L33-L59
  locator: csrc/libtorch_stable/quantization/awq/gemm_kernels.cu
  role: implementation
- key: vllm-awq-dequant
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu#L60-L125
  locator: csrc/libtorch_stable/quantization/awq/gemm_kernels.cu
  role: implementation
- key: vllm-awq-convert
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu#L126-L185
  locator: csrc/libtorch_stable/quantization/awq/gemm_kernels.cu
  role: implementation
- key: vllm-awq-launch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu#L186-L318
  locator: csrc/libtorch_stable/quantization/awq/gemm_kernels.cu
  role: implementation
- key: vllm-awq-host
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu#L323-L420
  locator: csrc/libtorch_stable/quantization/awq/gemm_kernels.cu
  role: implementation
- key: vllm-cmake
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/CMakeLists.txt#L210-L256
  locator: CMakeLists.txt
  role: constraint
- key: vllm-cmake-awq
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/CMakeLists.txt#L258-L300
  locator: CMakeLists.txt
  role: constraint
- key: vllm-posenc-kernel
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/pos_encoding_kernels.cu#L8-L33
  locator: csrc/libtorch_stable/pos_encoding_kernels.cu
  role: implementation
- key: vllm-posenc-host
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/pos_encoding_kernels.cu#L103-L201
  locator: csrc/libtorch_stable/pos_encoding_kernels.cu
  role: implementation
- key: vllm-cache-fused
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels_fused.cu#L22-L161
  locator: csrc/libtorch_stable/cache_kernels_fused.cu
  role: implementation
- key: vllm-cache-fused-host
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels_fused.cu#L290-L307
  locator: csrc/libtorch_stable/cache_kernels_fused.cu
  role: implementation
- key: vllm-qknorm-rope
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu#L117-L122
  locator: csrc/libtorch_stable/fused_qknorm_rope_kernel.cu
  role: implementation
- key: vllm-qknorm-rope-close
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu#L303-L306
  locator: csrc/libtorch_stable/fused_qknorm_rope_kernel.cu
  role: implementation
- key: vllm-deepseek-bf16-kernel
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu#L70-L120
  locator: csrc/libtorch_stable/fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu
  role: implementation
- key: vllm-deepseek-bf16-guard
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu#L260-L290
  locator: csrc/libtorch_stable/fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu
  role: implementation
- key: vllm-custom-allreduce
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/custom_all_reduce.cu#L1-L25
  locator: csrc/libtorch_stable/custom_all_reduce.cu
  role: implementation
aliases:
- vLLM-metax cache_kernels
- concat_and_cache_ds_mla
- fp8_ds_mla 656 bytes
- vLLM-metax async_util USE_MACA
- metax_cvt_fp8_to_halfraw
- layernorm_quant_kernels
- awq_to_gptq_4bit
- fused_qknorm_rope_kernel
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: kv-cache-write-read-kernels
  kind: code
  section: KV Cache 写入与读取内核：reshape / flash / MLA / ds_mla / grouped / gather
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-cache-reshape-kernel
  - vllm-cache-reshape-launch
  - vllm-cache-flash-kernel
  - vllm-cache-flash-launch
  - vllm-cache-mla-kernel
  - vllm-cache-mla-host
  - vllm-cache-grouped-kernel
  - vllm-cache-grouped-host
  - vllm-cache-dsmla-kernel
  - vllm-cache-dsmla-host
  - vllm-cache-gather
  - vllm-cache-cpgather
  - vllm-cache-divisor
  locator: vLLM-metax/csrc/libtorch_stable/cache_kernels.cu
  note: reshape_and_cache（grid=num_tokens，block=min(num_heads*head_size/x,512)，2B→vec8/4B→vec4）写 key 向量化、value 逐 x 元素；flash 路径 block=min(num_heads*head_size,512) 且 per-head 时按 32 补齐并用 32-lane 逻辑 warp 循环；MLA 用 block=min(kv_lora_rank,512) 两次 copy；fp8_ds_mla 硬断言 512/64|0/656B 与 16-bit 输入，block=96（2 warp NoPE + 1 warp RoPE），16 线程半 warp 4 tile、每线程 8 元素、power-of-two scale；gather 仅支持 head_dim 320/512/576；cp_gather_cache 在 16B 对齐全部 stride 时走 vectorized。
- id: maca-adapter-async-compat-moe
  kind: code
  section: MACA 适配层：async_util 同步回退、cuda_compat 逻辑 warp=32 与 MoE 排序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-async-util
  - vllm-cuda-compat
  - vllm-moe-inl
  - vllm-moe-guard
  - vllm-moe-preprocess
  - vllm-cache-swapbatch
  - vllm-custom-allreduce
  locator: vLLM-metax/csrc/libtorch_stable/async_util.cuh
  note: USE_MACA 下 cp_async_shared_global_16_cg/ca 退化为 int4/uint64/uint32 同步拷贝，commit_group 与 wait_group 变为空；cuda_compat.h 写死 WARP_SIZE 32、VLLM_LDG=__ldg、VLLM_SHFL_* 用 uint32_t(-1) 掩码；MoE 排序在 USE_MACA 下启用 CUB DeviceRadixSort（与 CUDA>=12.0 同门），preprocessTopkIdKernel 用 extern shared 缓存 expert_map 并调用 __syncwarp()；swap_blocks_batch 在 USE_MACA 下跳过 cuMemcpyBatchAsync 走逐条回退；custom_all_reduce.cu 包含缺失的 custom_all_reduce.cuh（且未在 CMake 源列表）。
- id: fp8-quant-common-and-sdk-workaround
  kind: code
  section: FP8 量化：kFp8QuantVecSize=16、block=256 与 SDK 3.9.1.6 子正规数修正
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-fp8-common-core
  - vllm-fp8-common-kernels
  - vllm-fp8-common-host
  - vllm-fp8-quant-utils
  - vllm-layernorm-quant-rms
  - vllm-layernorm-quant-fused
  - vllm-layernorm-quant-host
  - vllm-layernorm-quant-fused-host
  locator: vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu
  note: kFp8QuantVecSize=16、kFp8QuantBlockSize=256；warp_reduce_max 以 WARP_SIZE=32 做 offset 16..1 的 xor shuffle，block_reduce_max 用 warp_max[8] 加一次 __syncthreads；dynamic_scaled_fp8_quant flat 路径 grid 上限 mpc*8；METAX quant_utils 对 E4M3 子正规数用 mantissa*2^-9 修正（注释指 SDK 3.9.1.6），未特化 vec_conversion 改为 static_assert 编译错误；layernorm_quant 只支持 static fp8，rms_norm 用 cub::BlockReduce<float,1024> 与 rsqrtf，并在 FP8 转换前经 scalar_t 舍入以对齐非融合组合路径；fused_add 仅有 16B 对齐且 hidden%8==0 时走 width=8 特化，否则 width=0。
- id: awq-gptq-4bit-and-gemm-gating
  kind: code
  section: AWQ / GPT4-bit：DivModFast、awq_to_gptq_4bit 与 launch_gemm_gptq 白名单
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-awq-divmod
  - vllm-awq-dequant
  - vllm-awq-convert
  - vllm-awq-launch
  - vllm-awq-host
  - vllm-cmake
  - vllm-cmake-awq
  locator: vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu
  note: DivModFast 构造 l=ceil(log2(d))、m=floor(2^32*(2^l-d)/d)+1，div 用 __umulhi；dequantize_weights 有 __launch_bounds__(64)，dequantize_weights_opt 用 DivModFast(qout_c) 且 block=512；awq_to_gptq_4bit 的 awq_shift 与 gptq_shift 均为 {0,4,1,5,2,6,3,7}，按 8×8 compact tile 重排并补零；launch_gemm_gptq 要求 n%16==0、k%32==0、m 的 block 数整除或 ≤MAX_BLOCKS_M，THREADS=256、BLOCKS_N=8、BLOCKS_K=quant_group/SLICE_K（>128 时 128/SLICE_K），仅枚举 has_act_order=false 的 bm/bn/bk/has_zp/pred 组合；CMake 对 q_gemm.cu 与（CUTLASS 分支下）awq/gemm_kernels.cu 加 metaxgpu-igroup=B8 与 maxmregcount=128 flags。
- id: rope-qknorm-fusion-and-bf16-early-return
  kind: code
  section: RoPE / QK-Norm 融合：pos_encoding、cache_kernels_fused 与 USE_MACA BF16 早退
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-posenc-kernel
  - vllm-posenc-host
  - vllm-cache-fused
  - vllm-cache-fused-host
  - vllm-qknorm-rope
  - vllm-qknorm-rope-close
  - vllm-deepseek-bf16-kernel
  - vllm-deepseek-bf16-guard
  locator: vLLM-metax/csrc/libtorch_stable/pos_encoding_kernels.cu
  note: pos_encoding_kernels 每旋转对逐标量 float 计算（VLLM_LDG 读 cos/sin，无 packed bf16 快速路径），block=min(num_heads*rot_dim/2,512)；cache_kernels_fused 将 Q/K RoPE 与 MLA KV 写入融合，grid=num_tokens、block=min(max(min(num_q_heads*rot_dim/2,512),kv_lora_rank),512)；fused_qknorm_rope_kernel 在 USE_MACA 下对 scalar_t_in 或 scalar_t_cache 为 BFloat16 直接 return（空操作）；fused_deepseek_v4...bf16.cu 的 BF16 早退由 `__CUDA_ARCH__<800` 且未定义另一后端宏的条件控制，与显式 USE_MACA 守卫不同，需核对 MACA 工具链的 __CUDA_ARCH__ 取值。
- id: resource-equations-pitfalls-trick
  kind: code
  section: 资源方程、陷阱与 Trick 五问
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - vllm-cuda-compat
  - vllm-fp8-common-core
  - vllm-cache-dsmla-kernel
  - vllm-cache-dsmla-host
  - vllm-cache-flash-kernel
  - vllm-cache-flash-launch
  - vllm-awq-divmod
  - vllm-layernorm-quant-rms
  - vllm-qknorm-rope
  - vllm-custom-allreduce
  locator: vLLM-metax/csrc/libtorch_stable/cache_kernels.cu
  note: 逻辑 warp=32 与 MACA 物理 wave=64 的差异、32-bit shuffle 掩码、ds_mla 656B 布局与 16-thread 半 warp、fp8_scale divisor 448、qknorm BF16 早退、custom_all_reduce.cuh 缺失与未编入、AWQ 启动白名单与 igroup flags、layernorm quant 舍入与对齐条件。
---

# vLLM-metax csrc 量化与 KV Cache 内核：libtorch_stable 的 MACA 适配、FP8/AWQ 量化与 MLA 融合

## 适用边界与核心结论

本卡覆盖 `vLLM-metax@2b99eff74caa80616ad5b9afd20502b34b194ed1`（vLLM 的 MetaX 适配分支）中 `_C_stable_libtorch` 扩展（`STABLE_TORCH_LIBRARY`，源码在 `csrc/libtorch_stable/`）以及共享的 `csrc/core/cuda_compat.h`、`csrc/quantization/w8a8/fp8/metax/quant_utils.cuh` 和 `CMakeLists.txt`。C500 的 wave=64、64 KiB SMEM、8 MiB L2 等硬件基线见 [c500](../../../metax/hardware/guides/c500.md) 与 [cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。

- **逻辑 warp 与物理 wave 的错位是本卡最重要的适配事实**：`cuda_compat.h` 把 `WARP_SIZE` 写死为 32（`vLLM-metax/csrc/core/cuda_compat.h:35-37`），而 MACA 物理 wave=64；所有 `lane = threadIdx.x & 31`、`warp_id = threadIdx.x >> 5`、`__shfl_xor_sync(uint32_t(-1), ...)` 以及 host 端 `constexpr int warp_size = 32` 都按 32-lane 逻辑 warp 组织，与 mcPytorch/mccl-nccl 的 64-lane 约定不同（见 [mccl-nccl-protocols-topologies-and-maca-collectives](../../../metax/maca/guides/mccl-nccl-protocols-topologies-and-maca-collectives.md)、[mcpytorch-maca-native-elementwise-reduction-and-sorting](../../../kernel/shared/optimizations/mcpytorch-maca-native-elementwise-reduction-and-sorting.md)）。
- **异步拷贝在 MACA 上是同步的**：`async_util.cuh` 在 `USE_MACA` 下把 `cp.async` 变成普通 `int4/uint64/uint32` 赋值，`cp_async_commit_group`/`cp_async_wait_group` 编译为无操作，因此依赖异步队列的流水线在该头文件路径下没有实际重叠（`vLLM-metax/csrc/libtorch_stable/async_util.cuh:22-100`）。
- **`fused_qknorm_rope_kernel.cu` 对 BF16 早退**：`USE_MACA` 下只要输入或 cache 为 `c10::BFloat16` 就立即 `return`（`vLLM-metax/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu:117-122`、`vLLM-metax/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu:303-306`），即 MACA 上该 kernel 对 BF16 是空操作；真正的 BF16 融合路径在 `cache_kernels_fused.cu`/`fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu`，但后者守卫依赖 `__CUDA_ARCH__`。
- **`custom_all_reduce.cu` 在本快照是未闭合的**：它 `#include "custom_all_reduce.cuh"`（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:10`），但仓库中不存在该头文件，且 `CMakeLists.txt` 的 `VLLM_STABLE_EXT_SRC` 未列出它；见未决问题。
- 行号与阈值均来自固定 HEAD 的源码，未重新编译或上机测试。

## KV Cache 写入与读取内核：reshape / flash / MLA / ds_mla / grouped / gather

### 内核与启动配置总表

| 路径 | 布局与形状 | 网格/块 | 关键实现 | 证据 |
|---|---|---|---|---|
| `reshape_and_cache`（MHA/MQA） | key cache `[num_blocks, num_heads, head_size/x, block_size, x]`；value `[num_blocks, num_heads, head_size, block_size]` 或 `interleaved_v` 的 `[.., block_size/x, head_size, x]` | `grid=num_tokens`；`block=min(num_heads*head_size/x, 512)` | `VEC_SIZE = 2B?8:4`；`vectorize_with_alignment<VEC_SIZE>(key_src, key_dst, x, 0, 1, k_op)` 负责 key；value 按 `i<x` 逐元素，`v_dim_stride=block_size`（普通）或 `x`（interleaved，偏移 `(block_offset/x)*head_size*x + (h_block*x)*x + block_offset%x`）；`slot_idx<0` 直接返回；`CopyWithScaleOp` 对 `kAuto` 直接 cast，否则 `fp8::scaled_convert` | `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:266-334`；启动 `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:795-825` |
| `reshape_and_cache_flash` | NHD `[num_blocks, block_size, num_heads, head_size]` 或 HND（`head_stride != head_size`） | `grid=num_tokens`；`num_threads=min(num_heads*head_size, 512)`；HND 或 per-head scale 时按 32 向上取整 | `is_contiguous_heads && kv_scale_stride==0` 走 `vectorize_with_alignment<VEC_SIZE>(key_src, key_dst, n_elems, threadIdx.x, blockDim.x, k_op)`；否则 `lane=tid&31`、`warp_id=tid>>5`、`warps_per_block=blockDim.x>>5`，每 head 由 32-lane 逻辑 warp 循环，`vectorize_with_alignment<VEC_SIZE>(..., lane, 32, k_op)`；`k_scale/v_scale` 可为 `[1]` 或 `[num_heads]`；NVFP4 路径要求 SM100（NVIDIA-only，MACA 未启用） | `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:336-422`；启动与 host `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:843-920` |
| `concat_and_cache_mla` | 单 token `kv_c[kv_lora_rank] + k_pe[pe_dim]` 写入 `kv_cache[block_idx, block_offset, kv_lora_rank+pe_dim]` | `grid=num_tokens`；`block=min(kv_lora_rank, 512)`（非 fp8_ds_mla 分支） | 核内 lambda `copy` 对 `i=threadIdx.x; i<size; i+=blockDim.x` 写 `dst = block_idx*block_stride + block_offset*entry_stride + i + offset`；`kv_c` 偏移 0、`k_pe` 偏移 `kv_lora_rank`；`kAuto` 直拷，`skip_scale` 用 1.0f，否则 `*scale` | `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:424-470`；host `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:953-1050` |
| `concat_and_cache_mla_grouped` | 多 draft 层：`kv_c[num_layers, num_tokens, kv_lora_rank]`、`k_pe[num_layers, num_tokens, pe_dim]`、`kv_cache_ptrs[num_layers]` | `grid=(num_tokens, num_layers)`；`block=min(kv_lora_rank, 512)` | `kv_cache = reinterpret_cast<cache_t*>(kv_cache_ptrs[layer_idx])`，`slot_mapping[layer_idx*slot_layer_stride+token_idx]`，按层取 `kv_scales[layer_idx]`；`use_fp8=false` 走 `uint16_t/kAuto`，fp8 走 `__nv_bfloat16→uint8_t` + `kFp8E5M2/kFp8E4M3` | `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:477-528`；host `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:1055-1149` |
| `concat_and_cache_ds_mla`（fp8_ds_mla） | 656 B/token：512 B fp8 NoPE + 16 B（4×fp32）tile scales + 128 B（64×bf16）RoPE | `grid=num_tokens`；`block=96`（3 个 32-lane 逻辑 warp） | 线程 0–63 处理 NoPE：2 warp × 2 half-warp(16 线程)=4 个 128-elem tile，每线程 `int4` 载 8 个 16-bit 元素；half-warp 内 `VLLM_SHFL_XOR_SYNC_WIDTH(max_abs, offset, 16)` offset 8,4,2,1；`tile_scale = exp2f(ceilf(log2f(fmax(max_abs/448,1e-4))))`；lane 0/16 写 `float` scale 到 `kv_lora_rank/4 + tile_idx`；线程 64–95 每线程以 32-bit 载/存 2 个 RoPE 值到 `kv_lora_rank/2 + 8 + pe_idx`（pe_dim==0 时写 0）；NoPE 结果 8×uint8 打包成 `uint64_t` 写 | `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:530-636`；host 断言与启动 `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:976-1049` |
| `gather_and_maybe_dequant_cache` | 从 paged cache 按 `block_table`/`cu_seq_lens` 收集到连续 `dst` | `page_threads = num_tokens >= (1<<20) ? 128 : 256`；`grid = div_ceil(num_tokens, block_size) + 2*num_reqs` | 要求 `block_table/cu_seq_lens/seq_starts` 为 int32；`head_dim` 仅支持 `320 / 512 / 576`（源码注释称 "for better performance"）；按 576/512/else 分派 `CALL_GATHER_CACHE_*`，并支持在收集时按 `kv_cache_dtype` 反量化 | `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:1396-1465` |
| `cp_gather_cache` | 纯复制（不反量化），按 byte 处理 | `grid` 同上；`block=256` | `entry_size_bytes` 由 flatten 后 entry 宽度 × element_size；`vectorized` 要求 `src_cache/dst` 指针与 `cache_block_stride/cache_entry_stride/dst_entry_stride/entry_size_bytes` 均 16B 对齐；`contiguous_entries = cache_entry_stride==entry_size_bytes && dst_entry_stride==entry_size_bytes`；四组合分派 `cp_gather_cache_page<CONTIGUOUS, VECTORIZED>` | `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:1651-1740` |

### fp8_ds_mla 的 656 B 布局与硬件映射

```text
字节范围        内容                              写入者
[0, 512)        512 × fp8 E4M3 NoPE (kv_lora_rank) threads 0..63, 8 elems/thread, uint64 store
[512, 528)      4 × fp32 tile_scale (每 128 elem 一个) lane 0/16 of each half-warp
[528, 656)      64 × bf16 RoPE (k_pe)              threads 64..95, 2 elems/thread (32-bit load/store)
                 └─ pe_dim == 0 时该 128 B 被清零
总大小 = 512 + 16 + 128 = 656 B（host 断言 kv_cache.size(2) == 656 / element_size）
```

- `kFp8ScaleDivisor` 在目标后端（非 `__gfx942__` 分支）为 `448.f`（`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:31-35`）；`tile_scale` 被向上取整到 2 的幂（`exp2f(ceilf(log2f(...)))`），使 fp8 反量化时 scale 为精确的 2 的幂（源码注释 "Both SM90 and SM100 readers preserve power-of-two fp32 scales exactly"，但该性质本身是数学的，不依赖具体硬件）。
- host 对 `fp8_ds_mla` 的硬约束：`kv_lora_rank==512`、`pe_dim==64 || pe_dim==0`、`kv_cache.size(2)==656/kv_cache.element_size()`、`kv_c.element_size()==2`、`k_pe.element_size()==2`（`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:976-987`）。
- host 对 `nvfp4_ds_mla` 走 `STD_TORCH_CHECK(false, "requires a CUDA build targeting SM100 (Blackwell)")`（`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:1026-1042`），是 NVIDIA-only 分支，MACA 不适用。
- 注意 `block(96)` 在 wave=64 的 MACA 上是 1 个全 wave + 1 个半满 wave：逻辑 warp 0/1（线程 0–63）恰好占满第一个物理 wave，逻辑 warp 2（线程 64–95）只用第二个物理 wave 的一半 lane；半 warp 归约用 `width=16`，不跨 32-lane 逻辑边界。

## MACA 适配层：async_util 同步回退、cuda_compat 逻辑 warp=32 与 MoE 排序

### `async_util.cuh`：异步拷贝退化为同步

| 函数 | `USE_MACA` 行为 | 非 MACA 行为（对照） | 证据 |
|---|---|---|---|
| `cp_async_shared_global_16_cg(smem, glob)` | `*reinterpret_cast<int4*>(smem) = *reinterpret_cast<const int4*>(glob)` | 仅在 `__CUDA_ARCH__>=800` 发 `cp.async.cg.shared.global`；更老架构也退回 `int4` 拷贝 | `vLLM-metax/csrc/libtorch_stable/async_util.cuh:22-38` |
| `cp_async_shared_global_ca(smem, glob, size)` | 按 `size==4/8/else` 分别 `uint32_t/uint64_t/int4` 直接赋值 | `cp.async.ca.shared.global` 4/8/16B | `vLLM-metax/csrc/libtorch_stable/async_util.cuh:40-79` |
| `cp_async_commit_group()` | 空（`#if ... && !defined(USE_MACA)` 不成立） | `cp.async.commit_group` | `vLLM-metax/csrc/libtorch_stable/async_util.cuh:84-89` |
| `cp_async_wait_group<n>()` | 空 | `cp.async.wait_group n` | `vLLM-metax/csrc/libtorch_stable/async_util.cuh:91-98` |

- **影响**：调用方若按“拷贝入 shared → commit/wait → 计算”的双缓冲编写，在 MACA 上每次 `cp_async_shared_global_*` 已同步完成，`commit/wait` 不产生任何约束；不会错，但也没有预取重叠，必须依赖显式异步原语（`__builtin_mxc_load_global_async*` / GVM/BSM 计数，见 [maca-async-copy-barrier-and-schedbound-mechanics](../../../kernel/shared/optimizations/maca-async-copy-barrier-and-schedbound-mechanics.md)）才能获得真异步。

### `cuda_compat.h`：32-lane 逻辑 warp 约定

- `#else #define WARP_SIZE 32`（`vLLM-metax/csrc/core/cuda_compat.h:35-37`）：在 `USE_MACA` 编译时走的是不带其他后端宏的分支，因此 `WARP_SIZE` 恒为 32。
- `VLLM_LDG(arg) = __ldg(arg)`（`vLLM-metax/csrc/core/cuda_compat.h:39-44`）；`VLLM_SHFL_XOR_SYNC(var, lane_mask) = __shfl_xor_sync(uint32_t(-1), var, lane_mask)`，`VLLM_SHFL_XOR_SYNC_WIDTH(var, lane_mask, width)` 显式传 width，`VLLM_SHFL_DOWN_SYNC` 同理（`vLLM-metax/csrc/core/cuda_compat.h:46-58`）。
- **掩码语义须上机确认**：调用方把 `0xffffffff` 当作“参与线程全集”，但 MACA 物理 wave 为 64；mcPytorch 在 64-lane wave 上使用 `0xffffffffffffffff`（例如 `PersistentSoftmax_maca.cuh` 的 `__reduce_add_sync`），说明 32-bit 掩码在 wave64 上未必覆盖高 32 lane。多 warp kernel（`common.cu` 的 `block_reduce_max`、flash 的 per-head 循环、ds_mla 的 16-thread 归约）在 C500 上需实测是否正确及是否报非法掩码；不能仅凭“逻辑 32-lane 分组正确”就推断硬件行为。

### MoE 排序与宿主侧 MACA 分支

- `moe_permute_unpermute_kernel.cu` 顶部注释说明 MACA 虽然报告的 CUDA 兼容版本低于 12.0，但仍提供 CUB radix sort 与普通 kernel 启动，因此条件写成 `#if defined(USE_MACA) || (defined(CUDA_VERSION) && (CUDA_VERSION >= 12000))`（`vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu:4-10`）。
- `preprocessTopkIdKernel`：`extern __shared__ int smem_expert_map[]`，每线程以 `blockDim.x` 步长把 `expert_map`（或 `i`）装入 shared，`__syncthreads()` 后读 `topk_id`；越界 id 替换为 `num_experts`，`local_expert_idx==-1` 时置 `topk_id + num_experts`，最后 `__syncwarp()` 再写回；启动 `block=min(size,1024)`、`grid=ceil(size/block)`、动态 smem=`num_experts*sizeof(int)`（`vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu:142-171`）。
- `expandInputRowsKernel` 以 `ELEM_PER_THREAD = 128 / cutlass::sizeof_bits<T>::value`、`cutlass::Array<T, ELEM_PER_THREAD>` 做 128-bit 行复制（`vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.inl:1-60`）。
- `swap_blocks_batch` 的 `cuMemcpyBatchAsync` 路径被一个同时排除另一后端宏与 `USE_MACA`、且要求 `defined(CUDA_VERSION) && CUDA_VERSION >= 12080` 的条件编译排除，MACA 上回退为逐条拷贝（`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:110-170`）。

## FP8 量化：kFp8QuantVecSize=16、block=256 与 SDK 3.9.1.6 子正规数修正

### 向量化与归约框架（`common.cu`）

| 项 | 规则 | 证据 |
|---|---|---|
| 向量/块宽度 | `kFp8QuantVecSize = 16`；`kFp8QuantBlockSize = 256`；16 个 fp8 输出对应一次 16 B 写，输入 16-bit 时读 32 B、fp32 时读 64 B（注释） | `vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu:16-26` |
| `warp_reduce_max` | `for (offset = WARP_SIZE/2; offset > 0; offset >>= 1) v = fmaxf(v, VLLM_SHFL_XOR_SYNC(v, offset))`；WARP_SIZE=32 → 5 步（16,8,4,2,1） | `vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu:29-38` |
| `block_reduce_max` | `lane=tid%WARP_SIZE`、`warp=tid/WARP_SIZE`、`num_warps=blockDim.x/WARP_SIZE`；`lane==0` 写 `warp_max[warp]`；一次 `__syncthreads()`；每线程串行合并 `warp_max[0..num_warps-1]` | `vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu:40-56` |
| `absmax_reduction_flat` | `__launch_bounds__(256)`；`num_vecs = numel/16`；grid-stride 遍历 `fp8_quant_vec_t<T>` 并 `#pragma unroll 4`；`shared float warp_max[256/32=8]`；每 block 一次 `atomicMaxFloat(scale, block_max/quant_type_max_v<fp8_type>)` | `vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu:128-155` |
| `segmented_max_reduction_strided` | `__launch_bounds__(256)`；每 token 一个 block；`vectorize_read_with_alignment<16>` 读行；同样 `warp_max[8]` + 每 block 一次 atomicMaxFloat | `vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu:157-183` |
| `dynamic_scaled_fp8_quant` 启动 | `block=256`、`grid=num_tokens`（非 flat）或 `num_blocks = max(1, min(mpc*8, ceil(num_vecs/256)))`（flat）；先 `cudaMemsetAsync(scale, 0, 4)`；flat 条件 = `in_row_stride==hidden_size && hidden_size%16==0 && ptr_vec_aligned(in_ptr)` | `vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu:404-455` |

> 资源方程（C500，mpc=104）：`dynamic_scaled_fp8_quant` flat 路径最多 `104*8 = 832` 个 block × 256 线程；每 block 内按 `WARP_SIZE=32` 分成 8 个逻辑 warp（物理上每个 64-lane wave 承载 2 个逻辑 warp），`warp_max[8]` 与 `num_warps=8` 一致；`__launch_bounds__(256)` 使每 block 占 4 个物理 wave（256/64）。

### `quant_utils.cuh`：SDK 3.9.1.6 的 E4M3 子正规数修正与编译期防漏

- 注释明写 “SDK 3.9.1.6 decodes E4M3 subnormals as normal values on device.”（`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:16-17`）。修正函数 `metax_cvt_fp8_to_halfraw(a, fp8_type)`：若 `fp8_type == __NV_E4M3 && (a & 0x78U) == 0 && (a & 0x07U) != 0`（指数位全 0 且 mantissa 非 0），则 `magnitude = float(a & 0x07U) * 2^-9`，按符号位转 half 返回；否则调用 `__nv_cvt_fp8_to_halfraw`（`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:18-30`）。`metax_cvt_fp8x2_to_halfraw2` 对两个字节分别判断同样条件（`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:32-41`）。
- **防静默直通**：`_no_conversion_specialization<Tin> = false`，通用模板 `vec_conversion<Tout, Tin>` 的 `static_assert(_no_conversion_specialization<Tin>, "no vec_conversion specialization ...")` 使任何未特化的 `(Tout, Tin)` 组合直接编译失败，而不是像旧版那样 `return x` 跳过 FP8 编码（`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:44-56`）。
- 解码入口（如 `vec_conversion<half, Float8_e4m3fn>`、`half2` 版本）统一调用 `metax_cvt_fp8_to_halfraw`（`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:89`、`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:146`、`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:201`）。这是一条只能靠软件修正绕过的硬件/驱动数值差异，替换 SDK 版本后应回归 E4M3 子正规数用例。

### `layernorm_quant_kernels.cu`：静态 FP8 融合

- 文件头注释：“Currently, only static fp8 quantization is supported.”（`vLLM-metax/csrc/libtorch_stable/layernorm_quant_kernels.cu:1-6`）。
- `rms_norm_static_fp8_quant_kernel<scalar_t, fp8_type, VEC_SIZE>`：`__shared__ float s_variance`；用 `vllm::vectorize_read_with_alignment<VEC_SIZE>` 累加 `x*x`；`cub::BlockReduce<float, 1024>` 归约；`threadIdx.x==0` 写 `s_variance = rsqrtf(variance/hidden_size + epsilon)`；`__syncthreads()`；`scale_inv = 1.0f / *scale`；再按 `hidden_size/VEC_SIZE` 向量读 input/weight，`scalar_t out_norm = static_cast<scalar_t>(x * s_variance * w)` 后 `scaled_fp8_conversion<true, fp8_type>(static_cast<float>(out_norm), scale_inv)`（`vLLM-metax/csrc/libtorch_stable/layernorm_quant_kernels.cu:22-81`）。注释解释经 `scalar_t` 舍入是为在 E4M3 tie 边界与非融合组合（rms_norm 写 scalar_t 后再 quant）保持一致。
- host 启动：`max_block_size = batch_invariant_launch ? 1024 : (num_tokens < 256 ? 1024 : 256)`；`calculated_vec_size = gcd(16/sizeof(scalar_t), hidden_size)`；`block_size = min(hidden_size/calculated_vec_size, max_block_size)`；`grid = num_tokens`（`vLLM-metax/csrc/libtorch_stable/layernorm_quant_kernels.cu:206-246`）。对 hidden=4096、half（vec=8）且 token≥256 时 block=256，每 block 16 个元素/线程循环。
- `fused_add_rms_norm_static_fp8_quant_kernel<scalar_t, width, fp8_type>`（`enable_if_t<(width>0) && _typeConvert<scalar_t>::exists>`）：`_f16Vec<scalar_t, width>` 向量化；每轮 `temp = input_v[...] + residual_v[id]`、`variance += temp.sum_squares()`、写回 `residual_v[id] = temp`；`cub::BlockReduce` + `rsqrtf` 后，同样经 `scalar_t`（`Converter::convert` 的 `HipT` 中间类型，源码注释为后端 packed 类型）舍入再 `scaled_fp8_conversion`（`vLLM-metax/csrc/libtorch_stable/layernorm_quant_kernels.cu:87-155`）。
- width 选择：`ptrs_are_aligned = input/residual/weight 均 16B 对齐`，且 `hidden_size % 8 == 0 && input_stride % 8 == 0 && !batch_invariant_launch` 时 `LAUNCH_FUSED_ADD_RMS_NORM(8)`，否则 `width=0` 通用版（`vLLM-metax/csrc/libtorch_stable/layernorm_quant_kernels.cu:264-308`）。

## AWQ / GPT4-bit：DivModFast、awq_to_gptq_4bit 与 launch_gemm_gptq 白名单

### `DivModFast` 与反量化

```text
ctor(d):  d_ = d==0 ? 1 : d
          l_ = smallest l with (1<<l) >= d_          // ceil(log2(d))
          m_ = (2^32 * (2^l_ - d_)) / d_ + 1         // 32-bit m'
div(idx): tm = __umulhi(m_, idx); return (tm + idx) >> l_
mod(idx): return idx - d_ * div(idx)
```

证据：`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:33-59`。`div` 中 `tm + idx` 为 32-bit 无符号加，且 `m_` 只保存 32 位；因此该 magic-number 形式依赖 `idx` 为非负且 `< 2^31`（常规 token/列下标范围内），构造器对 `d==0` 钳为 1。`dequantize_weights` 带 `__launch_bounds__(64)`（`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:60-95`）；`dequantize_weights_opt` 用 `length_fast.divmod(tid, row, col)`，`block=512`、`grid=ceil(num_elems/512)`，支持 `Half` 与 `maca_bfloat16` 两种 scale 类型，调用 `hgemm_marlin_gptq::awq_dequant_4bits<T>`（`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:97-125`、`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:358-411`）。

### `awq_to_gptq_4bit` 重排

- `COMPACT_FACTOR = 8`、`QBIT = 4`；`awq_shift[8] = gptq_shift[8] = {0, 4, 1, 5, 2, 6, 3, 7}`；模板 `awq_to_gptq_4bit<BLOCK_SIZE>` 每个线程处理一个 8×8 compact tile：从 `input[(tile_k*8+i)*N_COMPACT + tile_n]` 读 8 个 `uint32_t`，对每个 `i,j` 取 `((awq_data[j] >> (awq_shift[i]*4)) & 0xf)`，再按 `gptq_shift[j]*4` 拼进 `gptq_data[i]`，写入 `output[tile_k*n + tile_n*8 + i]`，越界位置补 `0x00000000`（`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:126-185`）。
- host `awq_to_gptq_4bit`：`compact_n = ceil(num_out_channels/8)`、`compact_output_k = ceil(num_in_channels/8)`、`block=256`、`grid=ceil(compact_n*compact_output_k/256)`（`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:323-356`）。

### `launch_gemm_gptq` / `launch_gemm` 的硬门控

| 条件 | 规则/结果 | 证据 |
|---|---|---|
| n、k 整除 | `n % 16 != 0` 或 `k % 32 != 0` → `printf` 并 `return false` | `vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:188-197` |
| 线程与分块 | `THREADS = 256`；`BLOCKS_M = div_ceil(m, SLICE_M)`；若 `BLOCKS_M >= MAX_BLOCKS_M && BLOCKS_M % MAX_BLOCKS_M != 0` → 报错；若 `BLOCKS_M > MAX_BLOCKS_M` 则钳到 `MAX_BLOCKS_M`；`BLOCKS_N = 8`；`BLOCKS_K = quant_group/SLICE_K`，若 `quant_group > 128` 则 `128/SLICE_K` | `vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:198-215` |
| 权重类型 | `HAS_ZP = (w_type_id == kU4 || w_type_id == kU8)`；`HAS_ACT_ORDER = false`（硬编码） | `vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:216-221` |
| 谓词简化 | `HAS_NK_PRED = !(n % TILE_N == 0 && k % TILE_K == 0)`；`HAS_M_PRED = !(m % TILE_M == 0)` | `vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:222-229` |
| 模板枚举 | `LAUNCH_AWQ(threads=256, bm=1..4, bn=8, bk, ...)` 与 `bn=16` 的 bm=1/2；`bk ∈ {1,2,4,8}`；`has_zp ∈ {false, true}`；`has_nk_pred/has_m_pred ∈ {true,false}`；共 6×4×2×4=192 个组合；未命中则打印不支持并 `return false` | `vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:231-281` |
| M 分块包装 | `total_m_blocks = div_ceil(m, SLICE_M)`；`chunks = total/MAX_BLOCKS_M`；`rest = total % MAX_BLOCKS_M`；`chunks>0` 用 `real_m = min(m, chunks*MAX_BLOCKS_M*SLICE_M)` 调用一次（传 `chunks`），`rest>0` 在 `m_offset = chunks*MAX_BLOCKS_M*SLICE_M` 处再调用一次 | `vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:285-318` |
| `awq_gemm` host | 按 `dtype_bf16` 选 `__maca_bfloat16` 或 half；否则 half 路径；均调用 `launch_gemm<..., kU4.id(), ..., uint32_t>(group_size,...)` | `vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:413-467` |

- **编译 flags 与源文件归属**：基础 `VLLM_STABLE_EXT_SRC` 列表（`vLLM-metax/CMakeLists.txt:210-249`）不包含 AWQ；当 `VLLM_GPU_LANG STREQUAL "CUDA"` 时，CMake 强制 `set(VLLM_CUTLASS_SRC_DIR $ENV{MACA_PATH}/include)` 并 `list(APPEND ... quantization/awq/gemm_kernels.cu ...)`，同时为 `awq/gemm_kernels.cu` 设置 `-mllvm -metaxgpu-igroup=true -mllvm -metaxgpu-igroup-config=B8 -maxmregcount=128`（`vLLM-metax/CMakeLists.txt:258-300`）。GPTQ 的 `q_gemm.cu` 在基础列表中，也单独设置同一组 igroup/maxmregcount flags（`vLLM-metax/CMakeLists.txt:252-256`）。因此 AWQ 是否被编入取决于 MACA 构建是否走 `VLLM_GPU_LANG STREQUAL "CUDA"`；仅看到 `MACA_PATH` 覆盖并不等于无条件编入。

## RoPE / QK-Norm 融合：pos_encoding、cache_kernels_fused 与 USE_MACA BF16 早退

### `pos_encoding_kernels.cu`：标量 float 旋转

- `apply_token_rotary_embedding` 对每一对 (x,y)：`cos_f/sin_f` 由 `VLLM_LDG(cos_ptr + ...)` 读取并 `static_cast<float>`；`x_f/y_f` 由 `scalar_t` 转 float；`arr[x_index] = scalar_t(x_f*cos_f - y_f*sin_f)`、`arr[y_index] = scalar_t(y_f*cos_f + x_f*sin_f)`；`inverse` 时 `sin_f = -sin_f`；NeoX 用 `rot_offset`/`embed_dim+rot_offset`，GPT-J 用 `2*rot_offset`/`2*rot_offset+1` 且 cos/sin 索引除 2（`vLLM-metax/csrc/libtorch_stable/pos_encoding_kernels.cu:8-33`）。
- host：`grid=num_tokens`、`block=min(num_heads*rot_dim/2, 512)`；校验 positions 1D/2D、query/key token 数、`head_size` 整除、`num_heads % num_kv_heads == 0`、`rot_dim + rope_dim_offset <= head_size`；`head_stride` 对 `[*, heads, head_size]` 取 `query.stride(-2)`，对 flat `[*, heads*head_size]` 取 `head_size`；按 `is_neox` 分派 `rotary_embedding_kernel<..., true/false>`（`vLLM-metax/csrc/libtorch_stable/pos_encoding_kernels.cu:103-201`）。本文件没有 packed bf16 fast path；真正的 packed BF16 路径在 `fused_qknorm_rope_kernel.cu`（但 MACA BF16 早退）和 `fused_deepseek_v4...bf16.cu`。

### `cache_kernels_fused.cu`：Q/K RoPE + MLA KV 写入融合

- `concat_and_cache_mla_rope_fused_kernel<qk_t, cos_sin_t, IS_NEOX, raw_kv_scalar_t, cache_t, kv_dt>`：一个 block 负责一个 token；`pos = positions[token_idx]`、`cos_sin_ptr = rope_cos_sin_cache + pos*rot_dim`、`embed_dim = rot_dim/2`。
  - Q 旋转：`nq = num_q_heads*embed_dim`，`for i = threadIdx.x; i<nq; i+=blockDim.x`，`head_idx = i/embed_dim`、`pair_idx = i%embed_dim`，读 cos/sin 用 `VLLM_LDG`，`qk_t` 运算 `x_dst = x_src*cos - y_src*sin`、`y_dst = y_src*cos + x_src*sin` 并写回 `q_pe`（`vLLM-metax/csrc/libtorch_stable/cache_kernels_fused.cu:57-97`）。
  - K 旋转 + 缓存写入：`for i < embed_dim`，旋转后以 `raw_kv_scalar_t` 重新解释 `x_dst/y_dst`（注释称 half 时 `raw_kv_scalar_t` 为 u16，为避免 ALU 破坏），写入 `kv_cache + block_idx*block_stride + entry_idx*entry_stride + kv_lora_rank + pair_idx_x/y`；`kAuto` 直写 `cache_t`，否则 `fp8::scaled_convert<cache_t, raw_kv_scalar_t, kv_dt>(..., *kv_cache_quant_scale)`（`vLLM-metax/csrc/libtorch_stable/cache_kernels_fused.cu:99-155`）。
  - NoPE 复制：`for i < kv_lora_rank`，把 `kv_c` 写入 cache 偏移 0；同样按 `kv_dt` 直写或 `scaled_convert`（`vLLM-metax/csrc/libtorch_stable/cache_kernels_fused.cu:157-176`）。注意 Q/K 旋转按 `qk_t` 进行，而 cache 量化按 `raw_kv_scalar_t`；当 `qk_t` 为 bf16/half 时等价，但混用不同精度 `cos_sin_t`（如 fp32 cache）时 `qk_t cos = static_cast<qk_t>(VLLM_LDG(...))` 会先截到 `qk_t`。
- host 启动：`rope_block_size = min(num_q_heads*rot_dim/2, 512)`；`mla_block_size = kv_lora_rank`；`thread_block_size = min(max(rope_block_size, mla_block_size), 512)`；`grid=(num_tokens,1,1)`（`vLLM-metax/csrc/libtorch_stable/cache_kernels_fused.cu:290-307`）。因此 `kv_lora_rank=512` 时 block=512（8 个物理 wave），Q rope 与 MLA copy 都受同一 block 宽度约束。

### `fused_qknorm_rope_kernel.cu`：USE_MACA 下 BF16 直接返回

- 模板 `fusedQKNormRopeKernel<scalar_t_in, scalar_t_cache, head_dim, interleave>` 在函数体最前面：

```text
#ifdef USE_MACA
  if constexpr (is_same_v<scalar_t_in, c10::BFloat16> ||
                is_same_v<scalar_t_cache, c10::BFloat16>) { return; }
  else {
#endif
    ... 实际 QK-Norm + RoPE 实现 ...
#ifdef USE_MACA
  }
#endif
```

证据：`vLLM-metax/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu:117-122`、`vLLM-metax/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu:303-306`。**后果**：在 MACA 上若 `qkv` 或 `cos_sin_cache` 为 `BFloat16`，该 op 不写任何结果（既无 norm 也无 rope），必须由 Python 层回退到其他实现或改用 `fused_deepseek_v4...bf16.cu`/`cache_kernels_fused.cu`；这是 P0 级正确性陷阱，不能把它当作通用 BF16 实现。

### `fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu`：另一套 BF16 守卫

- 常量：`kHeadDim=512`、`kRopeDim=64`、`kNopeDim=448`、`kTokenDataBytes=1024`；`kNumLanes=32`、`kElemsPerLane=16`（每 warp 32×16=512 元素）；`warpSum` 用 `__shfl_xor_sync(FINAL_MASK, val, mask, 32)` 搭配 `FINAL_MASK 0xffffffffu` 做 32 宽归约（`vLLM-metax/csrc/libtorch_stable/fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu:43-66`）。
- kernel 开头 `#if (!defined(__CUDA_ARCH__) || __CUDA_ARCH__ < 800)` 外加排除另一后端宏的条件编译下对 `c10::BFloat16` `return`；块尾同样用该条件闭合（`vLLM-metax/csrc/libtorch_stable/fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu:70-120`、`vLLM-metax/csrc/libtorch_stable/fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu:260-290`）。与上一节不同，这条守卫**不显式检查 `USE_MACA`**：若 MACA 编译把 `__CUDA_ARCH__` 定义为 ≥800（常见 CUDA 兼容编译路径），BF16 分支仍会执行；若未定义或 <800，则整个 kernel 为空。必须在目标工具链确认 `__CUDA_ARCH__` 的实际取值，或改用显式 `#ifdef USE_MACA` 判定。
- 启动：`kBlockSize=256`、`kWarpsPerBlock=8`、`total_warps = num_tokens_full * (num_heads_q+1)`、`grid = ceil(total_warps / 8)`；每个 warp 负责一个 (token, head 槽位)，`slotIdx == num_heads_q` 时是 KV 槽位并受 `num_tokens_insert` 约束（`vLLM-metax/csrc/libtorch_stable/fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu:269-290`）。文件还定义了 `getSMVersion()`（`vLLM-metax/csrc/libtorch_stable/fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu:36-39`）但在同文件未见调用，属遗留辅助函数。

## 资源方程、陷阱与 Trick 五问

### 资源方程（C500：mpc=104，物理 wave=64，SMEM=64 KiB/AP，L2=8 MiB）

```text
KV cache 写入（常见配置）:
  reshape_and_cache:       block ≤ 512, 1 token/block; key vec = 8(2B)/4(4B)
  reshape_and_cache_flash: block ≤ 512; per-head 路径按 32 向上取整, lane=tid&31
  concat_and_cache_mla:    block ≤ 512, grid = num_tokens; kv_len = kv_lora_rank + pe_dim
  fp8_ds_mla:              block = 96 (1 full wave + 1 half wave); 4 tiles × 16 threads × 8 elems
                           656 B/token = 512 fp8 + 16 scale + 128 rope
  gather_and_maybe_dequant: page_threads = 128 (num_tokens ≥ 2^20) 或 256
  cp_gather_cache:          block = 256; vectorized 需要 6 个 16B 对齐条件
FP8 量化:
  kFp8QuantVecSize = 16, kFp8QuantBlockSize = 256
  dynamic flat: grid = min(mpc*8, ceil(num_vecs/256)) → C500 ≤ 832 blocks
  warp_max = 8 floats/block（256 / WARP_SIZE32），每 block 1 次 __syncthreads + 1 次 atomic
  layernorm_quant: block = min(hidden/vec, 1024 if num_tokens<256 else 256)
AWQ / GPTQ:
  DivModFast 乘加: 1 次 __umulhi + 1 次加 + 1 次移位（无整数除法）
  awq_to_gptq_4bit: block = 256, grid = ceil(compact_n*compact_k/256)
  launch_gemm_gptq: THREADS=256, BLOCKS_N=8, BLOCKS_M≤MAX_BLOCKS_M, bk=quant_group/SLICE_K (≤128)
  igroup flags: -mllvm -metaxgpu-igroup=true -metaxgpu-igroup-config=B8 -maxmregcount=128
RoPE:
  pos_encoding: block = min(num_heads*rot_dim/2, 512)
  cache_kernels_fused: block = min(max(min(num_q_heads*rot_dim/2,512), kv_lora_rank), 512)
  fused_deepseek_v4_bf16: block = 256 (8 logical warps), 1 warp per (token, head)
```

### 陷阱清单（按风险排序）

1. **`fused_qknorm_rope_kernel.cu` 在 MACA 下 BF16 早退（P0）**：`USE_MACA` + `BFloat16` 直接 `return`（`vLLM-metax/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu:117-122`）；若上层把它当通用 kernel 会得到未初始化的 qkv 输出。核对调用方是否只对非 BF16 走该路径。
2. **`fused_deepseek_v4...bf16.cu` 的守卫不检查 `USE_MACA`（P0/P1）**：`__CUDA_ARCH__<800` 或未定义时对 BF16 早退（`vLLM-metax/csrc/libtorch_stable/fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu:85-90`、`vLLM-metax/csrc/libtorch_stable/fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu:260-263`）；同时 kernel 内有 `#if __CUDA_ARCH__ >= 900` 的 `cudaGridDependencySynchronize()`/`cudaTriggerProgrammaticLaunchCompletion()`（`:105`、`:257`），在未定义该宏时被编译掉，需要确认 MACA 上 PDL/程序化启动语义是否存在。
3. **32-bit shuffle 掩码 vs 64-lane 物理 wave（P1）**：`cuda_compat.h` 的 `VLLM_SHFL_*` 固定 `uint32_t(-1)`（`vLLM-metax/csrc/core/cuda_compat.h:46-58`），`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu:29-38`、`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu:40-56`、`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:401-411`（flash per-head 段）及 ds_mla 的 `VLLM_SHFL_XOR_SYNC_WIDTH(...,16)` 都依赖该宏。MACA 物理 wave=64，需验证 `__shfl_xor_sync` 的 32-bit 掩码语义；若必须 64-bit，应改用 `0xffffffffffffffff` 或显式 width=32 的子组形式。
4. **逻辑 warp=32 与物理 wave=64 的利用率错位（P1）**：ds_mla 的 `block(96)` 只占 2 个物理 wave（第二个仅用 32/64 lane）；flash 的 per-head 路径与 `cp_gather_cache` 都以 32 为粒度；`reshape_and_cache_flash` 中 `constexpr int warp_size = 32` 与 `num_threads = round_to_next_multiple_of(num_threads, 32)`（`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:909-915`）导致 block 可能是 32 的奇数倍（非 64 倍数），在 wave64 上最后一个 wave 半满。性能评估时按 64-lane wave 折算，而非按 32-lane warp。
5. **`custom_all_reduce.cu` 缺头文件且未编入（P1）**：`#include "custom_all_reduce.cuh"`（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:10`）在仓内不存在 `custom_all_reduce.cuh`（`vLLM-metax/csrc/libtorch_stable/custom_all_gather_reduce_scatter.cu:8` 同样引用），且 `vLLM-metax/CMakeLists.txt:210-249` 的 `VLLM_STABLE_EXT_SRC` 未列出这两个文件；该 P2P all-reduce 目前是不可构建/未启用的源码残留，不能当作可用特性。
6. **`async_util.cuh` 在 MACA 上不是异步（P1）**：`cp_async_commit_group`/`wait_group` 为空、`cp_async_shared_global_*` 为同步赋值（`vLLM-metax/csrc/libtorch_stable/async_util.cuh:22-98`）；若指望双缓冲隐藏 GVM→BSM 延迟，需改用原生异步机制。
7. **KV cache `fp8_ds_mla` 的 656 B 硬编码（P1）**：host 断言 `kv_lora_rank==512`、`pe_dim∈{64,0}`、`kv_cache.size(2)==656/elem_size`（`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:976-987`）；任何 layout/元素尺寸变化都会在 host 立即失败；`pe_dim==0` 时 128 B RoPE 区域被清零（`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:579-584`），读者需按 656 B 解包（512+16+128）。
8. **`gather_and_maybe_dequant_cache` 的 head_dim 白名单（P2）**：仅 `320/512/576`，其他值 `STD_TORCH_CHECK` 直接失败（`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:1425-1428`）。
9. **`layernorm_quant_kernels.cu` 仅 static FP8 + 舍入策略（P2）**：文件头注释仅 static fp8（`:1-6`）；`out_norm` 强制经 `scalar_t` 舍入（`:64-77`、`:190-198`），精度与“完全 float 融合再量化”不同，若上游测试与纯 float 参考比较会出现边界差异；`fused_add` 只有在三指针 16B 对齐、hidden%8==0、input_stride%8==0 且非 batch_invariant 时走 `width=8`（`:300-307`），否则退到通用路径。
10. **AWQ 启动白名单与 `DivModFast` 范围（P2）**：`launch_gemm_gptq` 只接受 `n%16==0`、`k%32==0`、`BLOCKS_M` 整除或小于阈值，且 192 个模板组合的 `has_act_order=false`（`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:188-281`）；`DivModFast` 假设 `idx<2^31`（`:33-59`）。此外 AWQ 源仅在 `VLLM_GPU_LANG STREQUAL "CUDA"` 且设置 `MACA_PATH/include` 的 CMake 分支被加入（`vLLM-metax/CMakeLists.txt:258-300`），非该分支没有 AWQ 符号。
11. **`gather` 的 block 尺寸选择基于 `1<<20` token 阈值（P2）**：`page_threads = 128 当 num_tokens ≥ 1,048,576，否则 256`（`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:1452-1454`）；超大 token 场景反而用更小 block 以增加并行块数，与 C500 104 AP 的 wave 预算匹配，但阈值是硬编码经验值，换卡需重估。
12. **`moe` 的 `__syncwarp()` 在 64-lane wave 上（P2）**：`preprocessTopkIdKernel` 在写回前调用 `__syncwarp()`（`vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu:162-163`）；默认 mask 语义同样依赖 MACA 对 32-bit 掩码的处理，且该 `__syncwarp()` 位于 shared 读取之后、写回之前，本身不保护任何跨线程依赖（共享的 `smem_expert_map` 在 `__syncthreads()` 后只读），属于可删的冗余同步。

### Trick 五问速查

| Trick | ① 省哪种硬件资源 | ② 付什么代价 | ③ 数学性质与精度/确定性 | ④ 负优化场景 | ⑤ 层级 |
|---|---|---|---|---|---|
| `fp8_ds_mla`：16-thread 半 warp tile + 8 elems/thread + `int4`/`uint64` 载写（`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:530-636`） | 用 96 线程处理 656 B/token，减少线程量与指令数；每线程 1 次 int4 载 + 1 次 uint64 写；半 warp 归约只需 4 步 | 需要专门 `VLLM_SHFL_XOR_SYNC_WIDTH(...,16)`；block=96 在 wave64 上留半个 wave；只支持 512/64 固定形状 | 每 128 元素取 max_abs，`tile_scale` 向上取 2 的幂并下限 1e-4，`max_abs/448`；量化为 E4M3；scale 为 2 的幂使反量化精确（乘 2^k 无舍入） | `pe_dim` 非 64/0、`kv_lora_rank≠512` 或 cache entry 非 656 B 直接断言；tile max 取整会牺牲少量精度换取幂次 scale | 线程 / block / host |
| `dynamic_scaled_fp8_quant` flat 路径 + grid 上限 `mpc*8`（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu:404-455`、`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu:128-155`） | 16 元素向量读（32B/64B 连续载入）提高访存效率；flat 用 grid-stride 摊平，每 block 只发 1 次 atomicMax，减少原子冲突 | 需 `hidden%16==0`、行连续、指针 16B 对齐；`cudaMemsetAsync` 清零 scale；host 需先算 num_vecs | 求全局 max_abs 后除以 `quant_type_max_v`；max 归约顺序不影响结果（精确），但 scale 是 float 非 2 的幂；atomicMaxFloat 对 float 顺序无关 | 小张量或不满足 flat 对齐时退回 per-token block（`segmented_max_reduction_strided`）；mpc*8 上限在 AP 少的卡上会自动收缩 | 线程 / block / grid |
| `layernorm_quant` 融合静态 FP8（`vLLM-metax/csrc/libtorch_stable/layernorm_quant_kernels.cu:22-81`、`:87-155`） | 一次读 input、一次写 fp8 output，省掉中间 scalar_t 写回与再读取；`cub::BlockReduce` + 一次 `__syncthreads` 完成均值方差 | 只支持静态 scale；`out_norm` 强制经 `scalar_t` 舍入；非 batch_invariant 时 token≥256 用 block 256（hidden/vec 大时循环多次） | 方差求和顺序由 `cub::BlockReduce` 决定；`rsqrtf` 近似；经 `scalar_t` 舍入是为对齐非融合路径的 E4M3 tie 行为，故精度低于纯 float 融合 | `hidden` 不能被 vec 整除或 block 过小会多轮循环；`fused_add` 非对齐退到 width=0 标量路径 | 线程 / block |
| AWQ `DivModFast` + 8×8 tile 4-bit 重排（`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:33-59`、`:126-185`） | 用 `__umulhi` 的乘法移位代替每线程 2 次整数除法（dequantize 的 row/col 分解）；8×8 tile 只在寄存器内做 nibble 置换，1 次 32-bit 读/写覆盖 8 个 4-bit | 需要 `idx < 2^31`；每线程处理一个 tile，`n/k` 非 8 倍数时补零与谓词；`awq_to_gptq_4bit` 需要额外的临时 tensor | nibble 置换是精确位操作，无浮点误差；需保证 shift 表与 GPTQ 顺序一致 `{0,4,1,5,2,6,3,7}` | `n%16!=0`/`k%32!=0` 无法走 GPTQ kernel；tile 越界用谓词跳过但 host 仍分配补齐宽度 | 线程 / host |
| `cache_kernels_fused` 融合 QK-RoPE + MLA KV 写入（`vLLM-metax/csrc/libtorch_stable/cache_kernels_fused.cu:22-161`） | 省一次 q_pe/k_pe 的中间读写与一次 kernel launch；K 旋转结果直接写入 cache（含 FP8 量化） | `qk_t` 运算、`raw_kv_scalar_t` 位重解释；block 取 `min(max(rope_block_size, kv_lora_rank), 512)`，kv_lora_rank 大时整个 block 被拉宽；仅一个 token/block | 旋转在 `qk_t` 精度计算（bf16/half 时为低精度浮点），写入时再量化；与分成两个 kernel 的数值可能因中间舍入不同而略有差异 | kv_lora_rank 小、num_q_heads*rot_dim/2 大时 block 被拉宽但有效线程少；`kv_dt` 非 kAuto 时每个 K 元素额外做 `scaled_convert` | 线程 / block |
| `awq_to_gptq_4bit` 与 `launch_gemm_gptq` 的 `igroup=B8`/`maxmregcount=128`（`vLLM-metax/CMakeLists.txt:291-296`） | 编译期 igroup 指令分组与寄存器上限减少寄存器压力/溢出，提升 occupancy 与发射紧凑度 | 只对 `gemm_kernels.cu`/`q_gemm.cu` 两个文件生效；`-maxmregcount=128` 可能限制大 tile 的寄存器复用 | 纯编译选项，不改数值语义 | 若模板实例寄存器需求 >128 会 spill；未设置这些 flags 的其它量化文件行为不同 | 编译 / 文件 |

## 源码证据（固定 HEAD）

| 仓库 | 40-char HEAD | 快照 |
|---|---|---|
| `vLLM-metax` | `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `maca-deepdive-vllm-metax-2b99eff7` |

### 关键行段索引

- **KV cache**：`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:266-334`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:336-422`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:424-470`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:477-528`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:530-636`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:795-825`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:843-920`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:953-1050`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:1055-1149`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:976-1049`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:1396-1465`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:1651-1740`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:31-35`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:110-170`。
- **MACA 适配**：`vLLM-metax/csrc/libtorch_stable/async_util.cuh:22-100`；`vLLM-metax/csrc/core/cuda_compat.h:35-58`；`vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu:4-10`；`vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu:142-171`；`vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.inl:1-60`；`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:1-25`。
- **FP8 与 Norm 量化**：`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu:16-60`；`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu:125-183`；`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/common.cu:404-455`；`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:16-56`；`vLLM-metax/csrc/libtorch_stable/layernorm_quant_kernels.cu:22-81`；`vLLM-metax/csrc/libtorch_stable/layernorm_quant_kernels.cu:87-155`；`vLLM-metax/csrc/libtorch_stable/layernorm_quant_kernels.cu:206-246`；`vLLM-metax/csrc/libtorch_stable/layernorm_quant_kernels.cu:264-308`。
- **AWQ / 构建**：`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:33-59`；`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:60-125`；`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:126-185`；`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:186-318`；`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:323-420`；`vLLM-metax/CMakeLists.txt:210-256`；`vLLM-metax/CMakeLists.txt:258-300`。
- **RoPE / QK-Norm**：`vLLM-metax/csrc/libtorch_stable/pos_encoding_kernels.cu:8-33`；`vLLM-metax/csrc/libtorch_stable/pos_encoding_kernels.cu:103-201`；`vLLM-metax/csrc/libtorch_stable/cache_kernels_fused.cu:22-161`；`vLLM-metax/csrc/libtorch_stable/cache_kernels_fused.cu:290-307`；`vLLM-metax/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu:117-122`；`vLLM-metax/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu:303-306`；`vLLM-metax/csrc/libtorch_stable/fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu:70-120`；`vLLM-metax/csrc/libtorch_stable/fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu:260-290`。

## 未决问题与验证边界

- **未编译、未上机**：卡片所有启动配置、阈值、asm 语义与数值行为均为固定 HEAD 源码阅读结论；未验证 cucc 编译后 `WARP_SIZE=32` 的 shuffle 在 wave64 上是否正确、是否出现非法掩码或性能退化。
- **`__CUDA_ARCH__` 取值**：`fused_deepseek_v4_qnorm_rope_kv_insert_kernel_bf16.cu` 的 BF16 守卫与 `cudaGridDependencySynchronize`/`cudaTriggerProgrammaticLaunchCompletion` 取决于 MACA 工具链是否定义 `__CUDA_ARCH__` 及其数值；需查看实际编译预处理输出。
- **`custom_all_reduce.cuh` 缺失**：`custom_all_reduce.cu` 与 `custom_all_gather_reduce_scatter.cu` 引用不存在的 `custom_all_reduce.cuh`，且不在 `VLLM_STABLE_EXT_SRC`；需要确认这是分支裁剪/漏提交还是由外部注入头文件，未确认前不要引用 `init_custom_ar` 作为可用 P2P 快速路径（与 `mccl-nccl` 卡中 `vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:10` 的观察一致）。
- **ds_mla 656 B 的读者侧实现**：本卡只核对了写入端（`concat_and_cache_ds_mla_kernel`）；`gather_and_maybe_dequant_cache` 如何解包 656 B 布局（NoPE fp8 + 4 个 pow2 scale + RoPE bf16）需继续读 `gather_and_maybe_dequant_cache_page` 与 `cp_gather_and_dequant` 路径。
- **`kFp8ScaleDivisor` 的来源分支**：`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:31-35` 按目标宏在 224/448 间选择，MACA 目标不定义该宏，取 448；若未来在其它后端复用需重新核对。
- **关联卡片**：[c500](../../../metax/hardware/guides/c500.md)、[cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)、[mcpytorch-maca-native-elementwise-reduction-and-sorting](../../../kernel/shared/optimizations/mcpytorch-maca-native-elementwise-reduction-and-sorting.md)、[mccl-nccl-protocols-topologies-and-maca-collectives](../../../metax/maca/guides/mccl-nccl-protocols-topologies-and-maca-collectives.md)、[maca-async-copy-barrier-and-schedbound-mechanics](../../../kernel/shared/optimizations/maca-async-copy-barrier-and-schedbound-mechanics.md)、[sglang-maca-jit-kernels-hicache-and-humming-quant](../../sglang/guides/sglang-maca-jit-kernels-hicache-and-humming-quant.md)。
