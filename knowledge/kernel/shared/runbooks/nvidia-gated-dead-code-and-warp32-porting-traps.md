---
type: Runbook
title: 'NVIDIA 门控死代码、WARP_SIZE=32 与 cp.async 移植陷阱：13 仓审计与排查 Runbook'
description: '跨 mcoplib/vLLM-metax/sglang/DeepEP 的移植陷阱排查：host getSMVersion()=80 让 SM90/SM100 CUTLASS kernel 走 TORCH_CHECK_NOT_IMPLEMENTED 或静默空 kernel（fp8_blockwise_moe、dsv3_fused_a_gemm 两仓版本、qserve、marlin）；mxcc 不定义 __CUDA_ARCH__ 使 #if >=800/>=900 device body 被编空；USE_MACA 默认 ON 并在 vLLM-metax/csrc/core/cuda_compat.h 硬编码 WARP_SIZE=32、把 cp.async 退化为同步 int4/uint2 拷贝且 commit/wait 变空；__syncwarp() 默认 32-bit mask 漏 lanes 32–63（cache_kernels 错 token gather、mhc 用 __syncwarp(uint64_t(-1))、cooperative_topk/kda decode）；__maca_cvt_fp8_to_halfraw 的 __MACA_ARCH__>=890 分支溢出成 inf 需软件 fp8_to_float/子正规修正；vendored flash_attn sglang/python/sglang/kernels/aot/csrc/infllm_v2/flash_attn/src/kernel_traits.h 在 __CUDA_ARCH__ 未定义/<800 时 Has_cp_async=false 且退 SM75 MMA/DefaultCopy；DeepEP@3885404f 全仓 0 处 MACA 代码（CUDA-only、NVSHMEM、arch 9.0）；KDA decode 在 vLLM-metax 未编入 mcoplib 已编入但保留 32-lane 假设。含症状对照、审计步骤、退出条件与回滚；status draft，源码审计未上机复测。'
tags:
- task.debugging
- task.optimization
- task.validation
- task.migration
- topic.architecture
- topic.compilation
- topic.debugging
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
sources:
- key: mcoplib-utils-smversion
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/include/utils.h#L249-L257
  locator: op/sglang/include/utils.h
  role: implementation
- key: mcoplib-fp8-blockwise
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/fp8_blockwise_moe_kernel.cu#L708-L813
  locator: op/sglang/csrc/moe/fp8_blockwise_moe_kernel.cu
  role: implementation
- key: mcoplib-qserve-chn
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/qserve_w4a8_per_chn_gemm.cu#L30-L90
  locator: op/sglang/csrc/gemm/qserve_w4a8_per_chn_gemm.cu
  role: implementation
- key: mcoplib-qserve-chn-fallback
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/qserve_w4a8_per_chn_gemm.cu#L596-L712
  locator: op/sglang/csrc/gemm/qserve_w4a8_per_chn_gemm.cu
  role: implementation
- key: mcoplib-qserve-group
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/qserve_w4a8_per_group_gemm.cu#L80-L98
  locator: op/sglang/csrc/gemm/qserve_w4a8_per_group_gemm.cu
  role: implementation
- key: mcoplib-qserve-group-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/qserve_w4a8_per_group_gemm.cu#L749-L799
  locator: op/sglang/csrc/gemm/qserve_w4a8_per_group_gemm.cu
  role: implementation
- key: mcoplib-marlin-gptq
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/marlin/gptq_marlin.cu#L38-L46
  locator: op/sglang/csrc/gemm/marlin/gptq_marlin.cu
  role: implementation
- key: mcoplib-marlin-template
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/marlin/marlin_template.h#L34-L40
  locator: op/sglang/csrc/gemm/marlin/marlin_template.h
  role: implementation
- key: mcoplib-marlin-cuh
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/marlin/marlin.cuh#L52-L60
  locator: op/sglang/csrc/gemm/marlin/marlin.cuh
  role: implementation
- key: mcoplib-cmake-marlin
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L180-L198
  locator: CMakeLists.txt
  role: constraint
- key: mcoplib-cmake-marlin-list
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L493-L498
  locator: CMakeLists.txt
  role: constraint
- key: mcoplib-dsv3-vllm
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/dsv3_fused_a_gemm.cu#L42-L57
  locator: op/vllm/dsv3_fused_a_gemm.cu
  role: implementation
- key: mcoplib-dsv3-vllm-body
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/dsv3_fused_a_gemm.cu#L599-L699
  locator: op/vllm/dsv3_fused_a_gemm.cu
  role: implementation
- key: mcoplib-dsv3-vllm-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/dsv3_fused_a_gemm.cu#L880-L890
  locator: op/vllm/dsv3_fused_a_gemm.cu
  role: implementation
- key: mcoplib-dsv3-sglang
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/dsv3_fused_a_gemm.cu#L34-L40
  locator: op/sglang/csrc/gemm/dsv3_fused_a_gemm.cu
  role: implementation
- key: mcoplib-dsv3-sglang-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/dsv3_fused_a_gemm.cu#L651-L659
  locator: op/sglang/csrc/gemm/dsv3_fused_a_gemm.cu
  role: implementation
- key: vllm-cmake-maca
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/CMakeLists.txt#L26-L40
  locator: CMakeLists.txt
  role: constraint
- key: vllm-cmake-stable-src
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/CMakeLists.txt#L208-L252
  locator: CMakeLists.txt
  role: constraint
- key: vllm-core-cuda-compat
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/core/cuda_compat.h#L1-L40
  locator: csrc/core/cuda_compat.h
  role: header
- key: vllm-cuda-compat
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/cuda_compat.h#L1-L12
  locator: csrc/cuda_compat.h
  role: header
- key: mcoplib-vllm-cuda-compat
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/cuda_compat.h#L1-L18
  locator: op/vllm/cuda_compat.h
  role: header
- key: vllm-async-util
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/async_util.cuh#L18-L100
  locator: csrc/libtorch_stable/async_util.cuh
  role: header
- key: mcoplib-cache-kernels
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/cache_kernels.cu#L1175-L1192
  locator: op/vllm/cache_kernels.cu
  role: implementation
- key: mcoplib-mhc-syncwarp
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/mhc_pre_big_fuse_kernel.cuh#L9-L22
  locator: op/mhc_pre_big_fuse_kernel.cuh
  role: implementation
- key: mcoplib-mhc-syncwarp-64
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/mhc_pre_big_fuse_kernel.cuh#L430-L475
  locator: op/mhc_pre_big_fuse_kernel.cuh
  role: implementation
- key: mcoplib-topk-softmax
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/moe/topk_softmax_kernels.cu#L40-L52
  locator: op/vllm/moe/topk_softmax_kernels.cu
  role: implementation
- key: mcoplib-topk-c500-path
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/moe/topk_softmax_kernels.cu#L1218-L1248
  locator: op/vllm/moe/topk_softmax_kernels.cu
  role: implementation
- key: mcoplib-topk-launch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/moe/topk_softmax_kernels.cu#L1628-L1680
  locator: op/vllm/moe/topk_softmax_kernels.cu
  role: implementation
- key: mcoplib-grouped-topk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/moe/grouped_topk_kernels.cu#L34-L42
  locator: op/vllm/moe/grouped_topk_kernels.cu
  role: implementation
- key: mcoplib-fused-moe-gate
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/fused_moe_gate.cuh#L59-L60
  locator: kernel/fused_moe_gate.cuh
  role: header
- key: mcoplib-fused-moe-gate-wave64
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/fused_moe_gate.cuh#L256-L290
  locator: kernel/fused_moe_gate.cuh
  role: header
- key: mcoplib-moe-fused-gate-warp64
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/moe_fused_gate.cu#L42-L46
  locator: op/sglang/csrc/moe/moe_fused_gate.cu
  role: implementation
- key: mcoplib-kimi-k2-gate-warp32
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/kimi_k2_moe_fused_gate.cu#L6-L12
  locator: op/sglang/csrc/moe/kimi_k2_moe_fused_gate.cu
  role: implementation
- key: mcoplib-fresh-layernorm-warp64
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/elementwise/fused_layernorm_dynamic_per_token_quant_custom.cu#L121-L126
  locator: op/sglang/csrc/elementwise/fused_layernorm_dynamic_per_token_quant_custom.cu
  role: implementation
- key: mcoplib-layernorm-utils
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/fused_kernels/layernorm_utils.cuh#L48-L56
  locator: op/vllm/quantization/fused_kernels/layernorm_utils.cuh
  role: header
- key: mcoplib-fp8-quant-utils
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh#L55-L104
  locator: op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh
  role: header
- key: vllm-fp8-quant-utils
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh#L14-L44
  locator: csrc/quantization/w8a8/fp8/metax/quant_utils.cuh
  role: header
- key: mcoplib-minimax
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu#L361-L368
  locator: op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu
  role: implementation
- key: sglang-flash-attn-traits
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/aot/csrc/infllm_v2/flash_attn/src/kernel_traits.h#L12-L43
  locator: python/sglang/kernels/aot/csrc/infllm_v2/flash_attn/src/kernel_traits.h
  role: header
- key: sglang-flash-attn-traits-tail
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/aot/csrc/infllm_v2/flash_attn/src/kernel_traits.h#L56-L126
  locator: python/sglang/kernels/aot/csrc/infllm_v2/flash_attn/src/kernel_traits.h
  role: header
- key: deepep-cmake
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/CMakeLists.txt#L1-L20
  locator: csrc/CMakeLists.txt
  role: constraint
- key: deepep-kernels-cmake
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/CMakeLists.txt#L1-L20
  locator: csrc/kernels/CMakeLists.txt
  role: constraint
- key: deepep-configs
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/configs.cuh#L1-L30
  locator: csrc/kernels/configs.cuh
  role: header
- key: vllm-cooperative-topk
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cooperative_topk.cu#L1-L20
  locator: csrc/libtorch_stable/cooperative_topk.cu
  role: implementation
- key: vllm-cooperative-topk-maca
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cooperative_topk.cu#L104-L132
  locator: csrc/libtorch_stable/cooperative_topk.cu
  role: implementation
- key: vllm-cooperative-topk-cuh
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cooperative_topk.cuh#L190-L200
  locator: csrc/libtorch_stable/cooperative_topk.cuh
  role: header
- key: vllm-kda-decode
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu#L16-L104
  locator: csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu
  role: implementation
- key: vllm-kda-decode-sync
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu#L128-L136
  locator: csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu
  role: implementation
- key: vllm-kda-bindings
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/torch_bindings.cpp#L565-L573
  locator: csrc/libtorch_stable/torch_bindings.cpp
  role: implementation
- key: vllm-kda-bindings-impl
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/torch_bindings.cpp#L893-L895
  locator: csrc/libtorch_stable/torch_bindings.cpp
  role: implementation
- key: vllm-kda-ops-header
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/ops.h#L389-L401
  locator: csrc/libtorch_stable/ops.h
  role: header
- key: mcoplib-cmake-kda
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L70-L78
  locator: CMakeLists.txt
  role: constraint
- key: mcoplib-cmake-kda-list
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L254-L260
  locator: CMakeLists.txt
  role: constraint
- key: mcoplib-kda-decode
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/kimi_k3/fused_kda_decode_kernel.cu#L80-L110
  locator: op/vllm/kimi_k3/fused_kda_decode_kernel.cu
  role: implementation
- key: mcoplib-kda-decode-sync
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/kimi_k3/fused_kda_decode_kernel.cu#L540-L580
  locator: op/vllm/kimi_k3/fused_kda_decode_kernel.cu
  role: implementation
- key: mcoplib-moe-init-routing
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L150-L166
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: mcoplib-moe-init-routing-gates
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L1855-L1905
  locator: op/moe_init_routing_v4.cu
  role: implementation
aliases:
- nvidia-gated dead code
- getSMVersion 80 SM90 kernel
- __CUDA_ARCH__ empty body mxcc
- USE_MACA WARP_SIZE 32 trap
- synchronous cp.async USE_MACA
- __syncwarp 32-bit mask lanes 32-63
- fp8_to_float __MACA_ARCH__ 890 overflow
- kernel_traits Has_cp_async false
- DeepEP no MACA port
symptoms:
- 'C500/C550 上调用某个看似已接入的量化/GEMM/MoE op，直接抛 TORCH_CHECK_NOT_IMPLEMENTED: No implemented ... for current compute capability: 80'
- 'kernel 正常启动且无报错，但输出全零、全 NaN 或结果与参考相差整段（静默空 kernel / 32-lane 归约漏一半）'
- '一个本应异步双缓冲的 GEMM/attention kernel 在 MACA 上性能远低于按 cp.async pipeline 估算，profiler 看不到异步拷贝与主循环重叠'
- '大 batch（num_tokens>=512、BLOCK_Y_SIZE==32）KV 读取出现错 token gather 或偶发数值错误，小 batch 正常'
- 'FP8（E4M3）反量化结果所有非零码都是 inf 或数值荒谬，而量化方向（float->e4m3）与 scale 看起来正常'
- '按 NVIDIA Hopper/Ampere 源码接入的 flash_attn 或 DeepEP 部件在 MACA 上编译通过但走 SM75/同步路径，或链接不到 NVSHMEM/CUDA Toolkit；本地改了却跑不到预期 kernel'
steps:
- '1) 先在 host 侧定位分派：全仓 grep getSMVersion/cudaDeviceGetAttribute/major/minor，确认目标分支要求的 SM 数值（80/90/100）与 MetaX 上报的 compute capability 8.0 是否一致；再看是否只有 host TORCH_CHECK 而无 device body（如 mcoplib/op/sglang/csrc/moe/fp8_blockwise_moe_kernel.cu:708-813、mcoplib/op/sglang/csrc/gemm/dsv3_fused_a_gemm.cu:651-659）。'
- '2) 再查 device 侧宏：grep __CUDA_ARCH__ 与 __MACA_ARCH__；mxcc 不定义 __CUDA_ARCH__，所有 #if defined(__CUDA_ARCH__) && __CUDA_ARCH__ >= 800/900 的 body 会被编空，同时确认 #else 分支是否为 assert(false) 或空函数（qserve、marlin、dsv3、kernel_traits）。'
- '3) 查构建开关：grep CMakeLists 与 setup 脚本 中 USE_MACA、GLOBAL_ENABLE_BUILD_GPTQ_MARLIN、VLLM_ENABLE_FUSED_KDA_DECODE、TORCH_CUDA_ARCH_LIST、find_package(NVSHMEM)，确认 TU 是否真的进入目标源列表、宏是否真的定义。'
- '4) 查 warp 假定：grep WARP_SIZE 与 __syncwarp/__shfl 的 mask literal（0xffffffff vs 0xffffffffffffffff / uint64_t(-1)）；在 MACA 64-lane wave 上 32-bit mask 只覆盖 lanes 0-31，32-lane 索引（lane=tid&31、warp=tid>>5）会漏半波。'
- '5) 查 cp.async：grep cp.async 与 cp_async；USE_MACA 分支可能把拷贝改成同步 int4/uint2 赋值并把 commit/wait 变空（mcoplib/op/vllm/async_util.cuh），需要确认同步点与数据依赖是否仍成立。'
- '6) 查 FP8 转换：grep __nv_cvt_fp8_to_halfraw/__maca_cvt_fp8_to_halfraw/fp8_to_float；若命中 __MACA_ARCH__>=890 的内置转换而结果溢出，改走软件位解码或 SDK 3.9.1.6 子正规修正。'
- '7) 修复后用最小形状对比参考实现（含 32-vs-64 lane 边界、大 batch、全零/极值输入），确认不走 SM90 分支、无空 kernel、无 32-bit mask 漏 lane；把结论回填到对应源码证据与未决问题。'
exit_criteria:
- '已用 host 侧打印或代码证据确认目标 op 在 MetaX（C500/C550/C600U）上走的是 MACA 可达分支，而不是 SM90/SM100 门控、已编空 body 或未编入 TU。'
- '对每个受影响 kernel，已核对 WARP_SIZE 与 shuffle/sync mask 的位宽（uint32 0xffffffff vs uint64 0xffffffffffffffff），并确认 64-lane wave 下所有参与 lane 被覆盖。'
- '对依赖 cp.async 的路径，已确认 MACA 下为同步拷贝且 commit/wait 为 no-op 后，数据依赖由 __syncthreads/显式 barrier 保障，或已改用 MACA 专用异步路径。'
- 'FP8 E4M3 反量化在代表性张量上与软件参考一致（非零码非 inf），且与 scale 相乘顺序正确。'
- '修复/规避与源码行号证据已记入 draft 卡；未上机项明确标 verify.unverified，不把 NVIDIA 行为外推为 MACA 行为。'
rollback: '若新接入的 kernel 触发空 body、32-lane 漏 lane 或 FP8 溢出且无法在当次修复，回退到上游原有安全路径：量化/GEMM 回退到已验证的 mcoplib/MACA 原生实现或通用 fallback（例如 qserve/marlin 不编入、fp8_blockwise 不宣称可用、dsv3_fused_a_gemm 在 vLLM 侧走原 fused_a_gemm 或小 token 路径）；同时移除对未编入 TU 的注册与调用（如 vLLM-metax 的 fused_kda_decode 绑定保持在 #ifdef 内且不定义宏），保留旧版构建产物并记录回退原因与验证缺口。'
claims:
- id: host-smversion-and-cuda-arch-gating
  kind: code
  section: 陷阱清单与源码证据
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-utils-smversion
  - mcoplib-fp8-blockwise
  - mcoplib-qserve-chn
  - mcoplib-qserve-chn-fallback
  - mcoplib-qserve-group
  - mcoplib-qserve-group-host
  - mcoplib-marlin-gptq
  - mcoplib-marlin-template
  - mcoplib-marlin-cuh
  - mcoplib-cmake-marlin
  - mcoplib-cmake-marlin-list
  - mcoplib-dsv3-vllm
  - mcoplib-dsv3-vllm-body
  - mcoplib-dsv3-vllm-host
  - mcoplib-dsv3-sglang
  - mcoplib-dsv3-sglang-host
  note: 'mcoplib/op/sglang/include/utils.h:249-256 的 getSMVersion() 用 cudaDevAttrComputeCapabilityMajor/Minor 拼 major*10+minor，MetaX 上报 8.0 → 返回 80。mcoplib/op/sglang/csrc/moe/fp8_blockwise_moe_kernel.cu:708-813 只在 sm_version==100/103（SM100 宏）或 ==90（SM90 宏）时设置 can_implement，故 C500 直接 TORCH_CHECK_NOT_IMPLEMENTED。mcoplib/op/sglang/csrc/gemm/qserve_w4a8_per_chn_gemm.cu:30 定义 WARP_SIZE 32；:76 起的 device body 被 #if defined(__CUDA_ARCH__) && __CUDA_ARCH__ >= 800 包住，:596-612 的 #else 分支是 assert(false) 的空 dense_kernel0；但 host :677-678 的 if (sm_version >= 80) 在 C500(80) 为真，会启动这个空/断言 kernel 而不是走 :704-712 的 NOT_IMPLEMENTED。mcoplib/op/sglang/csrc/gemm/qserve_w4a8_per_group_gemm.cu 同构（:30 WARP_SIZE 32、:85 宏门控、:751-752 sm>=80、:796 NOT_IMPLEMENTED）。marlin：mcoplib/op/sglang/csrc/gemm/marlin/gptq_marlin.cu:42、mcoplib/op/sglang/csrc/gemm/marlin/marlin_template.h:37、mcoplib/op/sglang/csrc/gemm/marlin/marlin.cuh:56-60 同样以 __CUDA_ARCH__ < 800 分支提供占位，且 mcoplib/CMakeLists.txt:182-197 的 GLOBAL_ENABLE_BUILD_GPTQ_MARLIN 默认 OFF（仅环境变量 ENABLE_BUILD_GPTQ_MARLIN_OP=1/on/true 覆盖）、:495-498 仅在开启时把 mcoplib/op/sglang/csrc/gemm/marlin/gptq_marlin.cu 加入 MCOPLIB_EXT_SRC。dsv3：mcoplib/op/vllm/dsv3_fused_a_gemm.cu 的 getSMVersion（:42-45）与 getEnvEnablePDL（:47-57，sm>=90 且 TRTLLM_ENABLE_PDL=1）在 host，kernel body :599-667 由 #if __CUDA_ARCH__ >= 900 包住并以 griddepcontrol.launch_dependents 结束，:884 的 TORCH_CHECK(getSMVersion() >= 90) 被注释掉，故 MACA 上编译出空 body 却照常 launch；同文件 :693-699 为 MetaX C500 限 52 KiB、C600 限 102 KiB SMEM 预算。mcoplib/op/sglang/csrc/gemm/dsv3_fused_a_gemm.cu 则在 host :658-659 有 TORCH_CHECK(sm >= 90) 直接拒绝 C500。'
- id: use-maca-warp32-and-sync-cpasync
  kind: code
  section: 陷阱清单与源码证据
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-cmake-maca
  - vllm-cmake-stable-src
  - vllm-core-cuda-compat
  - vllm-cuda-compat
  - mcoplib-vllm-cuda-compat
  - vllm-async-util
  - mcoplib-topk-softmax
  - mcoplib-topk-c500-path
  - mcoplib-topk-launch
  - mcoplib-grouped-topk
  - mcoplib-fused-moe-gate
  - mcoplib-fused-moe-gate-wave64
  - mcoplib-moe-fused-gate-warp64
  - mcoplib-kimi-k2-gate-warp32
  - mcoplib-fresh-layernorm-warp64
  - mcoplib-layernorm-utils
  note: 'vLLM-metax/CMakeLists.txt:28 USE_MACA 默认 ON，:38 add_compile_definitions(USE_MACA)；vLLM-metax/csrc/core/cuda_compat.h 第一分支面向另一厂商运行时，:37 的 #else 把 WARP_SIZE 硬编码为 32，vLLM-metax/csrc/cuda_compat.h:1-5 说明 legacy MACA includes 共享该定义；mcoplib/op/vllm/cuda_compat.h:3 同样 #define WARP_SIZE 32。vLLM-metax/csrc/libtorch_stable/async_util.cuh：cp_async_shared_global_16_cg 在 USE_MACA 下退化为 *reinterpret_cast<int4*>(smem) = *reinterpret_cast<const int4*>(glob)（:24-25）；cp_async_shared_global_ca 按 4/8/16 字节同步赋值（:42-52）；cp_async_commit_group 与 cp_async_wait_group 只在 __CUDA_ARCH__>=800 && !defined(USE_MACA) 时发出 cp.async 指令（:87-96），MACA 下是 no-op。同一仓内 warp 口径分裂：mcoplib/op/vllm/moe/topk_softmax_kernels.cu:45 注释 C600U 以 16-lane 子组调度（4 子组构成 64-lane warp），:1227 有 C500 专用 WARP_SIZE_C500=64 的 topkGatingSigmoid288Opt 路径，:1637 注释 MetaX C-series sm_80 会以 cudaErrorInvalidConfiguration 拒绝 PDL 属性（major>=9 才挂 attr），:1663-1668 注释 width-64 butterfly shuffle 需要 64-bit mask 而 VLLM_SHFL_XOR_SYNC_WIDTH 没有用，故只在 THREADS_PER_ROW<=32 的形状启用 WS=64。mcoplib/op/vllm/moe/grouped_topk_kernels.cu:38 static constexpr int WARP_SIZE=32 且 FULL_WARP_MASK=0xffffffff，全部 shfl_xor_sync 走 32-bit mask。mcoplib/kernel/fused_moe_gate.cuh:59-60 的 warpSortDescending 默认 WARP_SIZE=32/MASK=0xffffffff，:161,:246 用 32/0xffffffff，:259-287 的 moe_topk_1group_block_phase1 却用 WAVE_SIZE=64 与 warpSortDescending<scalar_t,64,0xffffffffffffffff>。mcoplib/op/sglang/csrc/moe/moe_fused_gate.cu:45 WARP_SIZE=64；mcoplib/op/sglang/csrc/moe/kimi_k2_moe_fused_gate.cu:10 WARP_SIZE=32；mcoplib/op/sglang/csrc/elementwise/fused_layernorm_dynamic_per_token_quant_custom.cu:123 WARP_SIZE=64 且 :164-165 用 0xffffffffffffffff。mcoplib/op/vllm/quantization/fused_kernels/layernorm_utils.cuh:51 仅 static_assert(WARP_SIZE==32||64)，但 loop 用 WARP_SIZE/2 与 VLLM_SHFL_DOWN_SYNC（uint32_t(-1) mask），在 MACA 64-lane 上按 32 分组。'
- id: syncwarp-32bit-mask-wrong-token-gather
  kind: code
  section: 陷阱清单与源码证据
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-cache-kernels
  - mcoplib-mhc-syncwarp
  - mcoplib-mhc-syncwarp-64
  - vllm-cooperative-topk
  - vllm-cooperative-topk-maca
  - vllm-cooperative-topk-cuh
  - vllm-kda-decode
  - vllm-kda-decode-sync
  - vllm-kda-bindings
  - vllm-kda-bindings-impl
  - vllm-kda-ops-header
  - mcoplib-kda-decode
  - mcoplib-kda-decode-sync
  - mcoplib-cmake-kda
  - mcoplib-cmake-kda-list
  - mcoplib-moe-init-routing
  - mcoplib-moe-init-routing-gates
  note: 'mcoplib/op/vllm/cache_kernels.cu:1181-1186 注释原文记录：__syncwarp() 的默认 32-bit mask 不覆盖 MetaX 64-lane warp 的 lanes 32-63，导致 batch_idx 读取竞争并引发 wrong-token gathers，出现在大 block（BLOCK_Y_SIZE==32，即 num_tokens>=512，观察于 >2k GLM 输入）；修复是改用 __syncthreads()。正确写法见 mcoplib/op/mhc_pre_big_fuse_kernel.cuh:9-22 的 __shfl_xor_sync(uint64_t(-1),...) 与 :451,:460 的 __syncwarp(uint64_t(-1))。vLLM-metax/csrc/libtorch_stable/cooperative_topk.cu:1-8 只在非 MACA 分支包含 vLLM-metax/csrc/libtorch_stable/cooperative_topk.cuh（其中 :195,:323 有 __syncwarp() 的 cluster/TMA 路径），:107-130 在 USE_MACA 下改为调用 top_k_per_row_decode 的 per-row fallback，注释明确 MACA 没有 NVIDIA TMA/cluster barriers；vLLM-metax/CMakeLists.txt:240-249 在 USE_MACA 时追加 vLLM-metax/csrc/libtorch_stable/cooperative_topk.cu 并注明不使用 cluster/TMA。KDA decode：vLLM-metax 的 fused_kda_decode 绑定（vLLM-metax/csrc/libtorch_stable/torch_bindings.cpp:565-573 defect、:893-895 impl、mcoplib/op/vllm/ops.h:389-401 声明）全在 #ifdef VLLM_ENABLE_FUSED_KDA_DECODE 下，但 vLLM-metax CMake/setup 未定义该宏且 VLLM_STABLE_EXT_SRC 未列 vLLM-metax/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu；kernel 本身按 32-lane 写（kWarps=kThreads/32=8、:80-85 warp_reduce_sum 用 0xffffffffu、:82-101 原始 cp.async PTX、:131-135 lane=tid&31/warp=tid>>5、:552-554 __syncwarp()）。mcoplib/CMakeLists.txt:73 在 USE_MACA 下显式定义 VLLM_ENABLE_FUSED_KDA_DECODE 且 :257 列入 mcoplib/op/vllm/kimi_k3/fused_kda_decode_kernel.cu；mcoplib 版已把 cp_async_cg_16b 改为 global→register→shared 的 float4 同步拷贝、commit 改 __threadfence_block()、wait 改 __syncthreads()（:88-110），但 :540-580 仍保留 32-lane lane/warp 推导与 __syncwarp()。mcoplib/op/moe_init_routing_v4.cu:155-162 在 USE_MACA 下仅当 props->warpSize==64 && strcmp(props->name,"MetaX C600-U")==0 且 routes ∈ [1<<19, 81920*30] 才启用 inverse sort，:1861/:1870/:1896/:1903/:1918/:1943/:1983 另有同类设备名+warpSize 门控（C600-UL 或改名设备不会命中）。'
- id: fp8-intrinsic-890-overflow
  kind: code
  section: 陷阱清单与源码证据
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-fp8-quant-utils
  - vllm-fp8-quant-utils
  - mcoplib-minimax
  note: 'mcoplib/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh:55-66 注释说明 __nv_cvt_fp8_to_halfraw / __nv_cvt_fp8x2_to_halfraw2 解析到 maca_fp8 头文件 的 MACA 原版，其 __MACA_ARCH__ >= 890 分支把 byte 的整数值送入 __float2half、左移 16 位再转回 half，导致每个非零 code 都溢出成 inf；因此 :67-104+ 实现软件位解码 fp8_to_float（按 e5m2/e4m3 的 mant/exp/bias 拆位，E4M3 仅 0x7F/0xFF 为 NaN，指数 15 是正常值 256..448，subnormal 用 mantissa*2^(1-bias-mant_bits)），供 convert_fp8、fp8 cache paged attention、gather_and_maybe_dequant_cache 等反量化路径。vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:16-29 记录 SDK 3.9.1.6 在 device 上把 E4M3 subnormal 解成 normal，metax_cvt_fp8_to_halfraw 先按 sign*mantissa*2^-9 精确还原再缩放，:36-44 对 fp8x2 同样处理，其余码回退内置转换。mcoplib/op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu:361-368 注释：float(__nv_fp8_e4m3) 解析到 __maca_cvt_fp8_to_halfraw，其 __MACA_ARCH__ >= 890 fallback（maca_fp8 头文件 的 __maca_cvt_fp8x2_to_halfraw2）把 raw byte 喂给 __float2half 并对每个 normal code 返回 inf；float->E4M3 方向不受影响，所以只是数据平面错、scale 没错。'
- id: vendored-cute-has-cp-async-and-deepep
  kind: code
  section: 陷阱清单与源码证据
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-flash-attn-traits
  - sglang-flash-attn-traits-tail
  - deepep-cmake
  - deepep-kernels-cmake
  - deepep-configs
  - vllm-cmake-stable-src
  note: 'sglang 内 vendored flash_attn 的 sglang/python/sglang/kernels/aot/csrc/infllm_v2/flash_attn/src/kernel_traits.h:17-23 以 #if defined(__CUDA_ARCH__) && __CUDA_ARCH__ >= 800 决定 Element=elem_type、Has_cp_async=true；#else 则 Has_cp_async=false、Element=cutlass::half_t，并把 MMA_Atom 从 SM80_16x8x16 换成 SM75_16x8x8。:37-43 的 SmemCopyAtom 在 __CUDA_ARCH__>=750 才用 SM75_U32x4_LDSM_N，否则 DefaultCopy；:60 把 Base::Has_cp_async 透传，:69 kNThreads=kNWarps*32，:121-126 由 Has_cp_async 选 SM80_CP_ASYNC_CACHEGLOBAL 或 AutoVectorizingCopyWithAssumedAlignment<128>。mxcc 不定义 __CUDA_ARCH__，所以该头在 MACA 上落入 #else：即使传入 bf16 也会用 cutlass::half_t 与 SM75 MMA。DeepEP（3885404ffb31a3d9cbd238aa1a366408881bb069）全仓 grep 对 MACA/__MACA__ 0 命中：DeepEP/csrc/CMakeLists.txt:3-16 为 project(deep_ep LANGUAGES CUDA CXX)、set(TORCH_CUDA_ARCH_LIST "9.0")、find_package(CUDAToolkit REQUIRED)、find_package(NVSHMEM REQUIRED)；DeepEP/csrc/kernels/CMakeLists.txt:11 链接 nvshmem cudart cudadevrt mlx5；DeepEP/csrc/kernels/configs.cuh:20 的 #define __CUDA_ARCH__ 900 只在 __CLION_IDE__ 索引宏下，不是可用构建假设。DeepEP 只能当 Hopper 参考实现，不能宣称 MACA 可编译/可运行。另：vLLM-metax/CMakeLists.txt:210-238 的 VLLM_STABLE_EXT_SRC 不含 mcoplib/op/vllm/kimi_k3/fused_kda_decode_kernel.cu 也未定义 VLLM_ENABLE_FUSED_KDA_DECODE。'
---

# NVIDIA 门控死代码、WARP_SIZE=32 与 cp.async 移植陷阱

## 症状对照

| 观察到的症状 | 最可能陷阱 | 先看哪里 |
|---|---|---|
| 调用量化/GEMM/MoE op 抛 `TORCH_CHECK_NOT_IMPLEMENTED ... current compute capability: 80` | host `getSMVersion()` 返回 80，SM90/SM100 CUTLASS 分支不成立 | `mcoplib/op/sglang/include/utils.h:249-256`；`mcoplib/op/sglang/csrc/moe/fp8_blockwise_moe_kernel.cu:708-813`；`mcoplib/op/sglang/csrc/gemm/dsv3_fused_a_gemm.cu:651-659` |
| 无报错但结果全零/空/错，profiler 显示 kernel 时间极短 | `__CUDA_ARCH__` 未定义 → `#if >=800/>=900` device body 编空，host 未拦截 | `mcoplib/op/vllm/dsv3_fused_a_gemm.cu:599-667`；`mcoplib/op/sglang/csrc/gemm/qserve_w4a8_per_chn_gemm.cu:596-612`；`mcoplib/op/sglang/csrc/gemm/marlin/marlin_template.h:37` |
| 小 batch 对、大 batch 偶发错 token 或数值错 | `__syncwarp()` 默认 32-bit mask 漏 lanes 32–63；或 WARP_SIZE=32 的 shuffle 分组 | `mcoplib/op/vllm/cache_kernels.cu:1181-1186`；`mcoplib/kernel/fused_moe_gate.cuh:59-60` |
| 双缓冲 kernel 没有异步重叠、性能远低 | `USE_MACA` 下 cp.async 退化为同步赋值，commit/wait 变空 | `vLLM-metax/csrc/libtorch_stable/async_util.cuh:24-25`、`:87-96` |
| E4M3 反量化全部非零码为 inf 或放大异常 | `__maca_cvt_fp8_to_halfraw` 的 `__MACA_ARCH__>=890` 分支溢出；或 SDK 3.9.1.6 subnormal | `mcoplib/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh:55-104`；`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:16-44` |
| flash_attn/DeepEP 编译通过但走 SM75/同步路径或链接失败 | `sglang/python/sglang/kernels/aot/csrc/infllm_v2/flash_attn/src/kernel_traits.h` 的 `Has_cp_async=false` 分支；DeepEP CUDA-only + NVSHMEM | `sglang/python/sglang/kernels/aot/csrc/infllm_v2/flash_attn/src/kernel_traits.h:17-43`；`DeepEP/csrc/CMakeLists.txt:3-16` |

## 审计步骤

1. **先看 host 分派**：在目标仓 grep `getSMVersion|cudaDeviceGetAttribute|major|minor|TORCH_CHECK.*SM`。凡要求 `sm >= 90`/`sm_version == 90/100` 的路径，在 MACA（compute capability 8.0，兼容号不是 SM80 语义）上不会成立。区分两种失败：显式 `TORCH_CHECK_NOT_IMPLEMENTED`（sglang `dsv3_fused_a_gemm`、`fp8_blockwise_moe`）与拦截缺失（vLLM `dsv3_fused_a_gemm:884` 注释掉检查）。
2. **再查 device 宏**：grep `__CUDA_ARCH__` 与 `__MACA_ARCH__`。mxcc 只定义 `__MACA_ARCH__`（xcore1000/1008/1500/1600 等设备镜像），不定义 `__CUDA_ARCH__`。因此 `#if defined(__CUDA_ARCH__) && __CUDA_ARCH__ >= 800/900` 的整个 body 被预处理掉；若同一文件还有 `#else` 占位（`assert(false)`/空函数），host 却按旧的 `sm_version >= 80` 或不做检查启动它，就是静默空 kernel。
3. **查构建开关与源列表**：grep `USE_MACA`、`GLOBAL_ENABLE_BUILD_GPTQ_MARLIN`、`ENABLE_BUILD_GPTQ_MARLIN_OP`、`VLLM_ENABLE_FUSED_KDA_DECODE`、`VLLM_STABLE_EXT_SRC`、`TORCH_CUDA_ARCH_LIST`、`NVSHMEM`。确认宏在 CMake/setup 中是否真的定义、TU 是否真的进入目标；注意同一算子在不同仓状态可能相反（KDA decode 在 vLLM-metax 未编入、在 mcoplib 已编入）。
4. **查 warp 假定与 mask 位宽**：grep `WARP_SIZE`、`WAVE_SIZE`、`__syncwarp`、`__shfl` 与 `0xffffffff`/`0xffffffffffffffff`/`uint64_t(-1)`。MACA wave=64：32-bit mask 只覆盖 lanes 0–31；`lane = tid & 31`、`warp = tid >> 5` 把 64-lane wave 当两个 32-lane warp 使用。正确写法是 64-bit mask（`0xffffffffffffffff` 或 `uint64_t(-1)`）或显式 `__syncthreads()`。
5. **查 cp.async 退化**：grep `cp.async`、`cp_async`、`__builtin_mxc_load_global_async`、`_vmov_cp_async`。`USE_MACA` 分支可能把拷贝改为同步 `int4/uint2` 赋值且 commit/wait 变空；依赖异步语义的 pipeline 必须补显式 barrier 或改走 MACA 异步原语（见 mcTlass 卡）。
6. **查 FP8 转换**：grep `__nv_cvt_fp8_to_halfraw|__maca_cvt_fp8_to_halfraw|fp8_to_float`。若使用内置转换且 E4M3 非零码变 inf，改软件位解码（mcoplib `mcoplib/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh`）或对 SDK 3.9.1.6 加子正规修正（vLLM-metax `mcoplib/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh`）；同时确认 float→E4M3（量化）方向是否受影响。
7. **最小复现 + 参考对比**：构造覆盖 32/64 lane 边界（`BLOCK_Y_SIZE==32`、`num_tokens>=512`）、多 warp 归约、极值/全零 FP8 的最小形状，对照参考实现或 CPU 解码；记录实际走的 host/device 分支与源码行号，写进 draft 卡的 `## 未决问题与验证边界`，无上机则保持 `verify.unverified`。

## 陷阱清单与源码证据

### 1) Host SM 版本门控与 `__CUDA_ARCH__` 编空

| 仓库 @ SHA | 文件与行号 | 机制 | MACA 上结果 |
|---|---|---|---|
| mcoplib `39511c53` | `mcoplib/op/sglang/include/utils.h:249-256` | `getSMVersion()` = `major*10+minor` | C500/C550/C600U 报 8.0 → 返回 80 |
| mcoplib `39511c53` | `mcoplib/op/sglang/csrc/moe/fp8_blockwise_moe_kernel.cu:708-813` | `can_implement` 只在 `sm_version==100/103`（SM100 宏）或 `==90`（SM90 宏）置真，否则 `:810-813 TORCH_CHECK_NOT_IMPLEMENTED` | 显式抛错，不静默 |
| mcoplib `39511c53` | `mcoplib/op/sglang/csrc/gemm/qserve_w4a8_per_chn_gemm.cu:30`、`:76-90`、`:596-612`、`:677-712` | `WARP_SIZE=32`；device body 在 `__CUDA_ARCH__>=800` 内，`#else` 为 `assert(false)` 空 `dense_kernel0`；host `if (sm_version >= 80)` 通过，走 `:704-712` 仅当 `<80` | C500 通过 host 门，启动空/断言 kernel |
| mcoplib `39511c53` | `mcoplib/op/sglang/csrc/gemm/qserve_w4a8_per_group_gemm.cu:30`、`:85`、`:751-752`、`:796` | 同构：`WARP_SIZE=32`、`sm_version >= 80`、否则 `TORCH_CHECK_NOT_IMPLEMENTED` | 同 per-chn：空 kernel 而非报错 |
| mcoplib `39511c53` | `mcoplib/op/sglang/csrc/gemm/marlin/gptq_marlin.cu:42`、`mcoplib/op/sglang/csrc/gemm/marlin/marlin_template.h:37`、`mcoplib/op/sglang/csrc/gemm/marlin/marlin.cuh:56-60` | `#if __CUDA_ARCH__ < 800` 占位；`mcoplib/op/sglang/csrc/gemm/marlin/marlin.cuh` 注释 `No support for async` 后 `#else` 才是 `cp_async4_pred` | 默认不编：`mcoplib/CMakeLists.txt:182-197` 开关 OFF，`:495-498` 仅开启时加入 |
| mcoplib `39511c53` | `mcoplib/op/vllm/dsv3_fused_a_gemm.cu:42-57`、`:599-667`、`:693-699`、`:884` | `getSMVersion` 为 `props->major*10+minor`；PDL 需 `>=90` 且 `TRTLLM_ENABLE_PDL=1`；kernel body 在 `__CUDA_ARCH__>=900` 内并以 `:666 griddepcontrol.launch_dependents` 结束；`:884` 的 `TORCH_CHECK(getSMVersion() >= 90)` 被注释；`:693-699` 给出 C500 52 KiB / C600 102 KiB SMEM 预算 | host 不拦截、body 为空 → 静默空 kernel |
| mcoplib `39511c53` | `mcoplib/op/sglang/csrc/gemm/dsv3_fused_a_gemm.cu:34-40`、`:651-659` | 大量 `__CUDA_ARCH__>=900` 宏块；host `:658-659 TORCH_CHECK(sm >= 90, "required CUDA ARCH >= SM_90")` | C500 显式抛错 |
| mcoplib `39511c53` | `mcoplib/CMakeLists.txt:182-197`、`:493-498` | `GLOBAL_ENABLE_BUILD_GPTQ_MARLIN` 默认 OFF；`ENABLE_BUILD_GPTQ_MARLIN_OP` 环境变量只接受 `1/on/true` 才开启；`:495-498` 条件追加 `mcoplib/op/sglang/csrc/gemm/marlin/gptq_marlin.cu` | 默认不编译 marlin TU |

### 2) `USE_MACA`：WARP_SIZE=32 与同步 cp.async

- `vLLM-metax/CMakeLists.txt:28` `option(USE_MACA ... ON)`，`:38` `add_compile_definitions(USE_MACA)`。`vLLM-metax/csrc/core/cuda_compat.h:1-36` 的第一分支针对另一厂商运行时；`:37` 的 `#else` 定义 `WARP_SIZE 32`。`vLLM-metax/csrc/cuda_compat.h:1-5` 注释 legacy MACA includes 共享该定义；`mcoplib/op/vllm/cuda_compat.h:3` 也是 `#define WARP_SIZE 32`。
- `vLLM-metax/csrc/libtorch_stable/async_util.cuh`：
  - `:24-25` `cp_async_shared_global_16_cg` 在 `USE_MACA` 下为 `*reinterpret_cast<int4*>(smem_ptr) = *reinterpret_cast<const int4*>(glob_ptr);`（同步 global→shared）。
  - `:42-52` `cp_async_shared_global_ca` 按 `size_bytes` 4/8/16 做 `uint32_t/uint64_t/int4` 同步赋值。
  - `:87-96` `cp_async_commit_group` / `cp_async_wait_group<n>` 仅在 `__CUDA_ARCH__>=800 && !defined(USE_MACA)` 时发出 `cp.async.commit_group`/`cp.async.wait_group`；MACA 下为空操作。
  - 含义：按 NVIDIA 双缓冲写的 kernel 在 MACA 上会**静默失去异步重叠**，且如果依赖 `wait_group` 做可见性同步，必须改 `__syncthreads()` 或显式 barrier。
- 同仓 warp 口径分裂（同一个 `USE_MACA` 构建内混用 32 与 64）：
  - `mcoplib/op/vllm/moe/topk_softmax_kernels.cu:45` 注释 C600U 每 16 lane 调度（4 子组为一个 64-lane warp）；`:1227` 定义 `WARP_SIZE_C500 = 64`、`THREADS_PER_ROW = 5*64 = 320` 的 C500 专用 topk 路径；`:1637` 注释 MetaX C-series sm_80 上 MACA runtime 会以 `cudaErrorInvalidConfiguration` 拒绝 PDL 属性，因此 `major>=9` 才挂 `cudaLaunchAttributeProgrammaticStreamSerialization`（major<9 时 `numAttrs=0`）；`:1663-1668` 注释 width-64 butterfly shuffle 需要 64-bit mask 而 `VLLM_SHFL_XOR_SYNC_WIDTH` 没用（`uint32_t(-1)`），所以只在 `THREADS_PER_ROW<=32` 的形状启用 `WS=64`（如 E=256@16B），其他保持 `WS=32`。
  - `mcoplib/op/vllm/moe/grouped_topk_kernels.cu:38` `WARP_SIZE=32`、`FULL_WARP_MASK=0xffffffff`，所有 `__shfl_xor_sync(FULL_WARP_MASK, ...)`/`__syncwarp()` 都为 32-lane。
  - `mcoplib/kernel/fused_moe_gate.cuh:59-60` 模板 `warpSortDescending<scalar_t, int WARP_SIZE=32, uint64_t MASK=0xffffffff>`；`:161,:246` 用 `<scalar_t,32,0xffffffff>`；`:259-287` 的 `moe_topk_1group_block_phase1` 用 `WAVE_SIZE=64`、`warp_lane=tid%64`、`warpSortDescending<scalar_t,64,0xffffffffffffffff>`（同头两套）。
  - `mcoplib/op/sglang/csrc/moe/moe_fused_gate.cu:45` `WARP_SIZE=64`；`mcoplib/op/sglang/csrc/moe/kimi_k2_moe_fused_gate.cu:10` `WARP_SIZE=32`；`mcoplib/op/sglang/csrc/elementwise/fused_layernorm_dynamic_per_token_quant_custom.cu:123` `WARP_SIZE=64` 且 `:164-165` 用 `0xffffffffffffffff`。
  - `mcoplib/op/vllm/quantization/fused_kernels/layernorm_utils.cuh:51` `static_assert(WARP_SIZE == 32 || WARP_SIZE == 64)`；配合 `WARP_SIZE=32` 宏，`:53` 的 `for offset = WARP_SIZE/2` 与 `VLLM_SHFL_DOWN_SYNC`（`uint32_t(-1)` mask）在 64-lane 上只做半波归约；调用方需确认 block 级归约是否按 32 组正确衔接。

### 3) `__syncwarp()` 32-bit mask 与 64-lane 兼容写法

- 根因证据：`mcoplib/op/vllm/cache_kernels.cu:1181-1186` 注释记录 `__syncwarp()` 默认 32-bit mask 不覆盖 MetaX 64-lane warp 的 lanes 32–63，导致 `batch_idx` 读取竞争、wrong-token gathers（`BLOCK_Y_SIZE==32`，即 `num_tokens>=512`，见 >2k GLM 输入），修复为 `__syncthreads()`。
- 正确 64-bit 模式：`mcoplib/op/mhc_pre_big_fuse_kernel.cuh:9-22` 用 `__shfl_xor_sync(uint64_t(-1), value, 2/1/8/4)` 做 4×4 行列归约，`:451,:460` 用 `__syncwarp(uint64_t(-1))`。
- `vLLM-metax/csrc/libtorch_stable/cooperative_topk.cu:1-8` 只在非 MACA 分支 `#include "vLLM-metax/csrc/libtorch_stable/cooperative_topk.cuh"`（该头 `:195,:323` 有 `__syncwarp()` 的 cluster/TMA 路径）；`:107-130` 在 `USE_MACA` 下改为 `top_k_per_row_decode` 逐行 fallback，注释明确 MACA 没有 NVIDIA TMA/cluster barriers；`vLLM-metax/CMakeLists.txt:240-249` 在 `USE_MACA` 时加入 `vLLM-metax/csrc/libtorch_stable/cooperative_topk.cu` 并写明不使用 cluster/TMA。
- KDA decode 的两份拷贝：
  - `vLLM-metax/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu:16-27` 常量 `kDimK=kDimV=128, kThreads=256, kWarps=kThreads/32=8, kChunkV=32, kRowsPerWarp=4`；`:80-85` `warp_reduce_sum` 用 `__shfl_xor_sync(0xffffffffu, ...)`；`:88-101` 用原始 `cp.async.cg.shared.global` 内联 PTX；`:131-135` `lane = tid & 31`、`warp = tid >> 5`；`:552-554` `__syncwarp()`。绑定在 `vLLM-metax/csrc/libtorch_stable/torch_bindings.cpp:565-573`（def）、`:893-895`（impl）与 `vLLM-metax/csrc/libtorch_stable/ops.h:389-401`（声明）均在 `#ifdef VLLM_ENABLE_FUSED_KDA_DECODE` 内，但 `vLLM-metax/CMakeLists.txt:210-238` 的 `VLLM_STABLE_EXT_SRC` 未列该 TU、CMake/setup 也未定义该宏 → 默认不编译、不注册。
  - `mcoplib/CMakeLists.txt:70-78` 在 `USE_MACA` 下定义 `VLLM_ENABLE_FUSED_KDA_DECODE`，`:257` 列入 `mcoplib/op/vllm/kimi_k3/fused_kda_decode_kernel.cu` → mcoplib 版**会编译并注册**。mcoplib 版已改 `:88-110`：`cp_async_cg_16b` 为 global→register→shared `float4` 拷贝、`cp_async_commit` 为 `__threadfence_block()`、`cp_async_wait_all`/`wait_group_1` 为 `__syncthreads()`（同步回退）；但 `:540-580` 仍按 32-lane `lane`/`warp` 与 `__syncwarp()` 组织 state chunk 归约。
- 设备名 + warpSize 硬编码：`mcoplib/op/moe_init_routing_v4.cu:155-162` 在 `USE_MACA` 下仅当 `props->warpSize==64 && strcmp(props->name,"MetaX C600-U")==0` 且 routes ∈ `[1<<19, 81920*30]` 才用 inverse sort；`:1861,:1870,:1896,:1903,:1918,:1943,:1983` 等分支继续按 `MetaX C600-U`/`warpSize==64` 门控。C600-UL、C500 或改名设备会落到通用路径，不能假设 C600 族都命中。

### 4) FP8 E4M3 内置转换溢出与软件解码

- `mcoplib/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh:55-66` 注释：`__nv_cvt_fp8_to_halfraw` 与 `__nv_cvt_fp8x2_to_halfraw2` 解析到 `maca_fp8 头文件` 的 MACA 原版，其 `__MACA_ARCH__ >= 890` 分支把 byte 的**整数**值送入 `__float2half`、左移 16 位再转回 half，每个非零码都溢出成 inf。`:67-104` 起用软件位解码 `fp8_to_float`（e5m2: mant 2/exp 5/bias 15；e4m3: mant 3/exp 4/bias 7；E4M3 仅 `0x7F/0xFF` 为 NaN，指数 15 是正常值 256..448；subnormal 为 `mantissa * 2^(1-bias-mant_bits)`），供 convert_fp8、fp8 cache paged attention、gather_and_maybe_dequant_cache 等路径使用。
- `vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:16-29` 注释 SDK 3.9.1.6 在 device 上把 E4M3 subnormal 解成 normal：`metax_cvt_fp8_to_halfraw` 先按 `sign * mantissa * 2^-9` 精确还原再缩放，`:36-44` 对 `fp8x2` 同样处理，其余码回到内置转换。
- `mcoplib/op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu:361-368` 注释：`float(__nv_fp8_e4m3)` 解析到 `__maca_cvt_fp8_to_halfraw`，其 `__MACA_ARCH__>=890` fallback（`maca_fp8 头文件` 的 `__maca_cvt_fp8x2_to_halfraw2`）把 raw byte 喂给 `__float2half`，每个 normal code 返回 inf；float→E4M3 方向不受影响，因此只有数据平面错、scale 没错。
- 排查结论：反量化（fp8→float/half）不要直接依赖 `float(fp8)`/`__nv_cvt_fp8_to_halfraw`；量化方向（float→fp8）可另行验证，但不要因数据平面出错而误改 scale 逻辑。

### 5) Vendored CUTLASS/CuTe 与 DeepEP 的跨仓边界

- sglang vendored flash_attn：`sglang/python/sglang/kernels/aot/csrc/infllm_v2/flash_attn/src/kernel_traits.h:17-23` 在 `__CUDA_ARCH__ >= 800` 时 `Element = elem_type`、`Has_cp_async = true`；`#else` 时 `Has_cp_async = false`、`Element = cutlass::half_t`、`MMA_Atom = SM75_16x8x8_F32F16F16F32_TN`。`:37-43` 的 `SmemCopyAtom` 在 `__CUDA_ARCH__ >= 750` 才用 `SM75_U32x4_LDSM_N`，否则 `DefaultCopy`。`:60` 透传 `Base::Has_cp_async`，`:69` `kNThreads = kNWarps * 32`，`:121-126` 按 `Has_cp_async` 选 `SM80_CP_ASYNC_CACHEGLOBAL` 或 `AutoVectorizingCopyWithAssumedAlignment<128>`。mxcc 不定义 `__CUDA_ARCH__` → 在 MACA 上落入 `#else`（bf16 也会被当 `cutlass::half_t` 并退 SM75 MMA）；不能把该 vendored 头直接当 MACA 可用实现。
- DeepEP `3885404ffb31a3d9cbd238aa1a366408881bb069`：全仓对 MACA/`__MACA__` 0 命中。`DeepEP/csrc/CMakeLists.txt:3-16`：`project(deep_ep LANGUAGES CUDA CXX)`、`set(TORCH_CUDA_ARCH_LIST "9.0")`、`find_package(CUDAToolkit REQUIRED)`、`find_package(NVSHMEM REQUIRED)`；`DeepEP/csrc/kernels/CMakeLists.txt:11` 链接 `nvshmem cudart cudadevrt mlx5`；`DeepEP/csrc/kernels/configs.cuh:20` 的 `#define __CUDA_ARCH__ 900` 仅在 `__CLION_IDE__` 下。结论：DeepEP 是 Hopper（SM90）参考实现，固定 HEAD 不含 MetaX 端口，不能宣称在 MACA 可编/可运行。

## 退出条件与回滚

### 退出条件

- 已用 host 侧打印或代码证据确认目标 op 在 MetaX（C500/C550/C600U）上走的是 MACA 可达分支，而不是 SM90/SM100 门控、已编空 body 或未编入 TU。
- 对每个受影响 kernel，已核对 `WARP_SIZE` 与 shuffle/sync mask 的位宽（`uint32 0xffffffff` vs `uint64 0xffffffffffffffff`/`uint64_t(-1)`），并确认 64-lane wave 下所有参与 lane 被覆盖（或改用 `__syncthreads()`）。
- 对依赖 cp.async 的路径，已确认 MACA 下为同步拷贝且 commit/wait 为 no-op 后，数据依赖由 `__syncthreads()`/显式 barrier 保障，或已改用 MACA 专用异步路径（见 [mctlass-maca-cp-async-swizzle-and-epilogue](../optimizations/mctlass-maca-cp-async-swizzle-and-epilogue.md)）。
- FP8 E4M3 反量化在代表性张量上与软件参考一致（非零码非 inf），且与 scale 相乘顺序正确。
- 修复/规避与源码行号证据已记入 draft 卡；未上机项明确标 `verify.unverified`，不把 NVIDIA 行为外推为 MACA 行为。

### 回滚

若新接入的 kernel 触发空 body、32-lane 漏 lane 或 FP8 溢出且无法当次修复，回退到上游原有安全路径：量化/GEMM 回退到已验证的 mcoplib/MACA 原生实现或通用 fallback（不编入 qserve/marlin、不宣称 `fp8_blockwise_moe` 可用、vLLM 侧 `dsv3_fused_a_gemm` 不再走空 `fused_a_gemm_kernel`）；移除对未编入 TU 的注册与调用（vLLM-metax 的 `fused_kda_decode` 绑定保持在 `#ifdef` 内且不定义宏）；保留旧版构建产物并记录回退原因与验证缺口。

## 相关卡

- 硬件与编译目标：[compiler-targets](../../../metax/hardware/guides/compiler-targets.md)、[cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)、[c500](../../../metax/hardware/guides/c500.md)、[maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)
- 相关 runbook：[arch-gated-kernel](arch-gated-kernel.md)、[warp-lane-assumption](warp-lane-assumption.md)、[wave64-partial-mask](wave64-partial-mask.md)、[silent-no-launch](silent-no-launch.md)、[silent-wrong-answer](silent-wrong-answer.md)
- 相关 operator/optimization：[mcoplib-fused-moe-quant-gemm-and-mhc-kernels](../optimizations/mcoplib-fused-moe-quant-gemm-and-mhc-kernels.md)、[maca-linear-attention-gdn-kda-and-mamba-kernels](../optimizations/maca-linear-attention-gdn-kda-and-mamba-kernels.md)、[mcoplib-hgemm-gptq-awq-slot2-and-noatomic](../optimizations/mcoplib-hgemm-gptq-awq-slot2-and-noatomic.md)、[mctlass-maca-cp-async-swizzle-and-epilogue](../optimizations/mctlass-maca-cp-async-swizzle-and-epilogue.md)
