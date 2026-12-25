---
type: Guide
title: 'MACA kernel 实现路线选择：mcBLASLt / MCTlassEx / mcoplib AOT / mcTriton / TileLang / Gluon'
description: '按算子族与 shape/平台门控比较 MetaX C500/C550/C600-U 上的实现路线：torch addmm/linear→mcBLASLt、McFlashInfer bmm_fp8/group_gemm、mcTlass 公开头 vs vendored 头 vs mctlassEx Python 包、mcoplib AOT、mcTriton/Gluon、TileLang、sglang humming 与 DCP peer merge；含分派矩阵、workspace/stage/smem 方程与源码边界；status draft，源码核验、未上机实测。'
tags:
- task.design
- task.optimization
- task.lookup
- topic.architecture
- topic.operators
- topic.performance
- topic.compilation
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
- maca-kernel-route-matrix
- MACA 算子实现路线选择
- mcBLASLt vs MCTlassEx vs mcoplib
- mctlass mcoplib triton tilelang route
- grouped gemm route maca
- attention route McFlashInfer mcFlashMLA
- mctriton gluon tilelang selection
- maca dense grouped attention path
sources:
- key: mcfi-bmm-fp8
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/gemm/bmm_fp8.cuh#L125-L198
  locator: include/flashinfer/gemm/bmm_fp8.cuh
  role: implementation
- key: mcfi-bmm-cu
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/bmm_fp8.cu#L23-L63
  locator: csrc/bmm_fp8.cu
  role: implementation
- key: mcfi-gemm-py
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/gemm.py#L42-L51
  locator: flashinfer/gemm.py
  role: implementation
- key: mcfi-gemm-py-bmm
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/gemm.py#L597-L664
  locator: flashinfer/gemm.py
  role: implementation
- key: mcfi-group-gemm
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/gemm/group_gemm.cuh#L30-L110
  locator: include/flashinfer/gemm/group_gemm.cuh
  role: implementation
- key: mcfi-group-gemm-sm90
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/gemm/group_gemm_sm90.cuh#L51-L100
  locator: include/flashinfer/gemm/group_gemm_sm90.cuh
  role: implementation
- key: mcfi-group-gemm-cu
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/group_gemm_sm90.cu#L50-L74
  locator: csrc/group_gemm_sm90.cu
  role: implementation
- key: mcfi-cutlass-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/cutlass_utils.cuh#L22-L43
  locator: include/flashinfer/cutlass_utils.cuh
  role: header
- key: mctlass-hdr
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/mctlass.h#L135-L192
  locator: include/mctlass/mctlass.h
  role: header
- key: mctlass-memory
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L44-L53
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: mctlass-sparse
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/mma_sparse_sm80.h#L50-L57
  locator: include/mctlass/arch/mma_sparse_sm80.h
  role: header
- key: mcfi-mctlass-hdr
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/mctlass/mctlass.h#L202-L204
  locator: 3rdparty/mcTlass/include/mctlass/mctlass.h
  role: header
- key: fa-copy-sm80
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/mctlass/include/cute/arch/copy_sm80.hpp#L39-L45
  locator: csrc/mctlass/include/cute/arch/copy_sm80.hpp
  role: header
- key: mla-copy-sm80
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/mctlass/include/cute/arch/copy_sm80.hpp#L37-L43
  locator: csrc/mctlass/include/cute/arch/copy_sm80.hpp
  role: header
- key: vllm-python-api
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/quantization/_python_api_ops.py#L1-L33
  locator: vllm_metax/model_executor/layers/quantization/_python_api_ops.py
  role: implementation
- key: vllm-python-api-fp8
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/quantization/_python_api_ops.py#L404-L445
  locator: vllm_metax/model_executor/layers/quantization/_python_api_ops.py
  role: implementation
- key: vllm-fp8-registry
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/linear_kernels/fp8.py#L31-L65
  locator: vllm_metax/registry/linear_kernels/fp8.py
  role: implementation
- key: vllm-fp8-patch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/quant_kernels/fp8_block_kernel.py#L13-L23
  locator: vllm_metax/patch/enhancement/quant_kernels/fp8_block_kernel.py
  role: implementation
- key: vllm-triton-moe
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py#L907-L940
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py
  role: implementation
- key: vllm-gate
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/deepseek_v4/metax/gate_linear.py#L81-L117
  locator: vllm_metax/models/deepseek_v4/metax/gate_linear.py
  role: implementation
- key: vllm-platform
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L786-L800
  locator: vllm_metax/platform.py
  role: implementation
- key: vllm-platform-fp8
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L598-L610
  locator: vllm_metax/platform.py
  role: implementation
- key: mcpt-cublas-pool
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/cuda/CublasHandlePool.cpp#L181-L213
  locator: aten/src/ATen/cuda/CublasHandlePool.cpp
  role: implementation
- key: mcpt-blas
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/Blas.cpp#L138-L230
  locator: aten/src/ATen/native/cuda/Blas.cpp
  role: implementation
- key: mcpt-scaled-blas
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/ScaledBlas.cpp#L778-L793
  locator: aten/src/ATen/native/cuda/ScaledBlas.cpp
  role: implementation
- key: mcpt-scaled-blas-dev
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/ScaledBlas.cpp#L72-L96
  locator: aten/src/ATen/native/cuda/ScaledBlas.cpp
  role: implementation
- key: gpubench-gemmex
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/gemmEx/main.cu#L26-L51
  locator: benchmarks/Compute/gemmEx/main.cu
  role: example
- key: gpubench-gemmex-mk
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/gemmEx/Makefile#L17-L18
  locator: benchmarks/Compute/gemmEx/Makefile
  role: example
- key: sgl-ep-moe
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L30-L36
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py
  role: implementation
- key: sgl-ep-moe-mask
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L2842-L2870
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py
  role: implementation
- key: sgl-ep-moe-group
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L3084-L3099
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py
  role: implementation
- key: sgl-fused-moe
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L58-L63
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: sgl-humming
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/maca.py#L158-L200
  locator: python/sglang/srt/layers/quantization/humming/maca.py
  role: implementation
- key: sgl-dcp-peer
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py#L131-L169
  locator: python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py
  role: implementation
- key: mcop-cmake
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L299-L308
  locator: CMakeLists.txt
  role: implementation
- key: mcop-tilelang-mhc
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_mhc_post.py#L11-L18
  locator: mcoplib/tilelang_mhc_post.py
  role: implementation
- key: mcop-tilelang-mhc-cfg
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_mhc_post.py#L130-L200
  locator: mcoplib/tilelang_mhc_post.py
  role: implementation
- key: mcop-gluon
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quantize_k_cache_gluon.py#L1-L72
  locator: mcoplib/triton_quantize_k_cache_gluon.py
  role: implementation
- key: mcop-dcp-topk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_pack_dcp_topk_candidates.py#L1-L37
  locator: mcoplib/triton_pack_dcp_topk_candidates.py
  role: implementation
- key: mcop-tilelang-sparse
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_sparse_attention.py#L41-L49
  locator: mcoplib/tilelang_sparse_attention.py
  role: implementation
- key: mcop-sdq
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L18-L90
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: mcop-sdq-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L490-L560
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: mcop-gdn-native
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L44-L51
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: mcop-gdn-triton
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L58-L69
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
- key: mcop-gdn-triton-ticket
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L818-L916
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
- key: mcop-moe-v4
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L155-L162
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: mcfi-mla
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla.cuh#L28-L100
  locator: include/flashinfer/attention/mla.cuh
  role: implementation
- key: mcfi-mla-128b
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_utils_128b.cuh#L270-L300
  locator: include/flashinfer/attention/mla_utils_128b.cuh
  role: implementation
- key: mcfi-prefill
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill.cuh#L49-L57
  locator: include/flashinfer/attention/prefill.cuh
  role: implementation
- key: fa-cmake
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/CMakeLists.txt#L175-L189
  locator: CMakeLists.txt
  role: implementation
- key: mcop-guide-triton
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L84-L90
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: reference
claims:
- id: dense-gemm-route
  kind: code
  section: Dense GEMM 与量化 GEMM 路线
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcpt-blas
  - mcpt-cublas-pool
  - mcpt-scaled-blas
  - mcpt-scaled-blas-dev
  - mcfi-bmm-fp8
  - mcfi-bmm-cu
  - mcfi-gemm-py-bmm
  - vllm-python-api-fp8
  - vllm-fp8-registry
  - vllm-fp8-patch
  - gpubench-gemmex
  note: 普通 dense GEMM 走 torch addmm/linear 的 mcBLASLt heuristic（可用 DISABLE_ADDMM_CUDA_LT=1 回退），MACA 默认 workspace 64 MiB；FP8 blockwise 由 vLLM MctlassFp8BlockScaledMMKernel→mctlassEx ScaledGEMM 承担，torch._scaled_mm 的 DeepSeek 1x128/128x128 仍要求 major==9 与 cublasLt>=12.9；bmm_fp8 用 32 MiB workspace 的 cublasLt heuristic、FAST_ACCUM=1、bf16/fp16 输出。
- id: grouped-moe-route
  kind: code
  section: Grouped GEMM 与 MoE 路线
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcfi-group-gemm
  - mcfi-group-gemm-sm90
  - mcfi-group-gemm-cu
  - vllm-python-api
  - vllm-triton-moe
  - sgl-ep-moe
  - sgl-ep-moe-mask
  - sgl-ep-moe-group
  - sgl-fused-moe
  - sgl-humming
  - mcop-moe-v4
  note: 分组/MoE 存在多代路线：McFlashInfer SM80 DefaultGemmGrouped（128x128x32, 2/4 stages）、SM90 TMA/warp-specialized（capability<9 直接 NotSupported）、mctlassEx FusedMoeGEMM/MaskedGroupedGEMM/ContinuousGroupedGEMM、sglang humming（仅 C600-U/UL、W4A8/FP8、拒绝 TMA/mbarrier/warp_spec/stream-K）、Triton fallback 与 mcoplib C600-U 设备名门控。
- id: attention-route
  kind: code
  section: Attention / MLA 与稀疏路线
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcfi-mla
  - mcfi-mla-128b
  - mcfi-prefill
  - fa-cmake
  - fa-copy-sm80
  - mla-copy-sm80
  - sgl-dcp-peer
  - mcop-dcp-topk
  - mcop-tilelang-sparse
  note: McFlashInfer MLA 按 __MACA_ARCH__==1000/1500 编译期分流，smem>=128KiB 取 2 stages/CTA_TILE_KV=32/QK_SHARD，64KiB 取 1 stage；128KiB+CTA_TILE_Q=32 禁止 LDS_TRANS；flashattn 的 LDS_TRANS 门控为 xcore1500/1600，mcFlashMLA 仅 xcore1500；DCP peer merge 限定 C600 设备名/4 rank/bf16/64x512。
- id: linear-attn-quant-route
  kind: code
  section: Linear Attention 与 Norm/RoPE/Quant 路线
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcop-sdq
  - mcop-sdq-dispatch
  - mcop-gdn-native
  - mcop-gdn-triton
  - mcop-gdn-triton-ticket
  - mcop-gluon
  - mcop-tilelang-mhc
  - mcop-tilelang-mhc-cfg
  note: GDN/chunk delta 有 C500 xcore1000/1008 与 C600-U 相反的最优 block：C500 packed H12/T8192/N4 用 BV32 fused，C600-U 保留 BV64；C500 另有 H8/BV16 与 ticket 配置；Gluon 仅对 C500 显式 64-lane 布局；TileLang mhc_post 按 AP 数 28/32 选不同配置且禁用 warp-specialized/TMA；mcoplib AOT scale_dynamic_quant 仅在 __MACA_ARCH__ 1600..1700 走 cvt_pk4_f32tof8。
- id: route-boundaries
  kind: doc
  section: 未决问题与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcfi-mla
  - mcfi-bmm-fp8
  - mcfi-group-gemm-sm90
  - mctlass-hdr
  - vllm-platform
  - sgl-humming
  - mcop-guide-triton
  note: 无物理机 benchmark、无 mctlassEx 包内实现、mcBLASLt 与 cu-bridge 的能力/版本未实测；C600-U 的 xcore 目标与 capability 8.7/8.9 报告冲突未消解；本卡给的是源码可追踪的分派边界，不是性能排名。
---
**直接结论**：在 MACA 上选实现路线，先看**算子族 + 量化格式 + 形状是否满足门控**，而不是先选 DSL。普通 dense GEMM 的默认路径是 PyTorch/mcPytorch 的 `addmm`/`linear` → mcBLASLt heuristic；分块 FP8/INT8 与 MoE 分组 GEMM 主要走 `mctlassEx` Python 包（`ScaledGEMM`/`FusedMoeGEMM`/`MaskedGroupedGEMM`/`ContinuousGroupedGEMM`）并保留 Triton 回退；Attention/MLA 走 `McFlashInfer`/`flashattn`/`mcFlashMLA` 的 xcore 专用 kernel；Norm/RoPE/Quant 与 Linear Attention 则混用 mcoplib AOT C++、mcTriton、TileLang 与 Gluon。硬件与寄存器基线见 [c500](../../../metax/hardware/guides/c500.md)、[c550](../../../metax/hardware/guides/c550.md)、[cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。

## 核心结论

- **默认 dense GEMM 不是自定义 kernel**：`mcPytorch` 的 `addmm_out_cuda_impl` 在 `DISABLE_ADDMM_CUDA_LT != 1` 且形状/数据类型/布局满足 `isInputCompliesAddmmCudaLt` 时走 cublasLt（MACA 由 cu-bridge 映射到 mcBLASLt），失败回退普通 GEMM；`CUBLASLT_WORKSPACE_SIZE` 在 MACA 分支默认 `64*1024` KiB（64 MiB，源码注释写成 “64 MB”，`mcPytorch/aten/src/ATen/cuda/CublasHandlePool.cpp:181-193`）。
- **量化 dense GEMM 依格式分流**：`torch._scaled_mm` 的 `_scaled_mm_allowed_device` 对 MACA 直接返回 true（`mcPytorch/aten/src/ATen/native/cuda/ScaledBlas.cpp:72-75`），但 DeepSeek 风格 `1x128/128x128` 的 `_check_deepseek_support` 仍要求 `dprops->major == 9` 且 `cublasLt >= 12.9`（同文件 `:778-793`）；因此 vLLM 的 block-FP8（1x32/1x128/128x128）实际注册 `MctlassFp8BlockScaledMMKernel` → `mctlassEx.ScaledGEMM`（`vLLM-metax/vllm_metax/registry/linear_kernels/fp8.py:31-65`、`vLLM-metax/vllm_metax/patch/enhancement/quant_kernels/fp8_block_kernel.py:13-23`）。
- **同名 “mctlass” 至少有三种能力面**：公开 `mcTlass` 是 2.10 风格 header-only 模板（`NUM_THREADS_PER_WARP=32`、`__MACA_ARCH__` 下禁用 cp.async、sparse MMA 整段 `#if 0`）；消费仓 vendored `mcTlass` 更新为 `NumThreadsPerWarp=64` 并带 collective builder；SDK 里 `mctlassEx` 是 Python 包，提供 `FusedMoeGEMM`/`ScaledGEMM`/`MaskedGroupedGEMM`/`ContinuousGroupedGEMM`。不能只凭 “mctlass” 名称判断支持哪些 dtype/layout。
- **SM90 分组 GEMM 在 MACA 上不是可用路线**：`McFlashInfer` 的 SM90 分组 GEMM 用 CUTLASS TMA/warp-specialized，入口先查 `GetCudaComputeCapability().first < 9` 并返回 `cudaErrorNotSupported`（`McFlashInfer/include/flashinfer/gemm/group_gemm_sm90.cuh:51-62`）；MACA 平台上报的 capability 为 8.0/8.6/8.9（`vLLM-metax/vllm_metax/platform.py:786-798`），不能走这条分支。
- **平台门控比算子名更重要**：vLLM `supports_fp8()` 要求 capability >=8.9（ISA>=16，`vLLM-metax/vllm_metax/platform.py:598-610`）；sglang `humming` 只允许 `MetaX C600-U`/`MetaX C600-UL` + W4A8/FP8 + bf16 输出，并拒绝 TMA/mbarrier/warp-spec/stream-K（`sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-200`）；TileLang `mhc_post` 按 AP 数 28/32 选完全不同的配置（`mcoplib/mcoplib/tilelang_mhc_post.py:130-200`）。

## 路线总览与分派矩阵

| 算子族 / 典型 shape | 首选入口（源码可追踪） | 备选 / 回退 | 明确门控 / 负例 | 关键源码条件 |
|---|---|---|---|---|
| Dense BF16/FP16/FP32 GEMM（2D 连续，bias/activation） | `torch.mm`/`torch.addmm`/`F.linear` → mcPytorch `addmm_out_cuda_impl` → cublasLt heuristic | 普通 GEMM `launchGemmCublas`；`DISABLE_ADDMM_CUDA_LT=1` 强制关闭 Lt | 需 `result` 2D contiguous、`beta==1`、非空、dtype 为 Double(非兼容分支)/Float/Half/BF16；半精度输入+float 输出对 bias 有额外限制 | `mcPytorch/aten/src/ATen/native/cuda/Blas.cpp:138-230`、`:384-405`、`:448-482` |
| Batched FP8 GEMM（`(b,m,k)x(b,k,n)`，bf16/fp16 输出） | `McFlashInfer` `flashinfer.bmm_fp8` → cublasLt heuristic → `cublasLtMatmul` | 无内置 Triton 回退；失败直接 TORCH_CHECK | A/B 为 E4M3/E5M2；A/B 同时 E5M2 报错；D 为 fp16/bf16；heuristic 返回 0 → `CUBLAS_STATUS_NOT_SUPPORTED` | `McFlashInfer/flashinfer/gemm.py:597-664`、`McFlashInfer/csrc/bmm_fp8.cu:23-63`、`McFlashInfer/include/flashinfer/gemm/bmm_fp8.cuh:125-198` |
| FP8 blockwise dense（W8A8，group 32/128） | vLLM `MctlassFp8BlockScaledMMKernel` → `mctlassEx.ScaledGEMM` | `torch._scaled_mm` 的通用 block 路径（受 `_check_deepseek_support` 限制） | block-32 要求动态 1x32 activation、`K%32==0`、FP32 scales；1x128/128x128 DeepSeek 配方要求 SM90 且 cublasLt>=12.9 | `vLLM-metax/vllm_metax/registry/linear_kernels/fp8.py:31-65`、`vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:404-445` |
| W8A8 INT8 dense | vLLM `MctlassScaledMMLinearKernel`：`scaled_int8_quant` + `cutlass_scaled_mm[_azp]` | PyTorch int8/scaled_mm 通用路径（若有） | `is_supported()` 直接 True；对称/非对称（azp）分支由 `x_zp`/`azp_adj` 决定 | `vLLM-metax/vllm_metax/registry/linear_kernels/int8.py:27-72` |
| Grouped GEMM / MoE（BF16/W4A16/W4A8/W8A8/INT8/MXFP4） | `mctlassEx.FusedMoeGEMM`（vLLM/sglang）；sglang `MaskedGroupedGEMM`/`ContinuousGroupedGEMM` | Triton fused MoE（`invoke_fused_moe_wna16_triton_kernel`/`grouped_gemm_triton_kernel_int8`）；`mctlass` SM80 `DefaultGemmGrouped`；mcoplib 原生 MoE kernel | vLLM W4A16 仅 bf16 + `block_shape[1]>0` + 环境开关；sglang int8 grouped 默认走 mctlassEx，可关掉回落 Triton；SM90 分组 GEMM 在 capability<9 不可用 | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:907-940`、`sglang/python/sglang/kernels/ops/moe/ep_moe_kernels.py:3084-3099`、`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-110` |
| Attention / MLA（dense/paged/MLA） | `McFlashInfer` xcore1000/xcore1500 MLA/prefill；`flashattn`/`mcFlashMLA` | sglang/vLLM Triton MLA/attention backend；`mcoplib` Triton attention | `McFlashInfer` MLA 只编译 `__MACA_ARCH__==1000/1500` 分支，其它值 `Unsupported MACA architecture`；flashattn 只发 xcore1000/1500；smem 64KB/128KB 决定 stage/tile | `McFlashInfer/include/flashinfer/attention/mla.cuh:28-100`、`flashattn/CMakeLists.txt:175-189` |
| Sparse attention / indexer / top-k / DCP | mcoplib Triton/TileLang kernel（`triton_pack_dcp_topk_candidates.py`、`tilelang_sparse_attention.py`、`triton_indexer_k_norm_rope_quant_store_kernel.py`） | sglang DCP peer merge（C600 限定）；mcoplib AOT sparse 路由 | TileLang sparse 禁用 warp-specialized/TMA（`tilelang_sparse_attention.py:41-49`）；DCP peer merge 仅 world_size=4、bf16、rows≤64、shape (64,512)、设备名含 `C600` | `mcoplib/mcoplib/triton_pack_dcp_topk_candidates.py:1-37`、`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:131-169` |
| Linear Attention / GDN / KDA / delta-state | mcoplib AOT `chunk_gated_delta_rule_fwd_h_native.cu`；mcoplib Triton `triton_sglang_chunk_delta_h.py` | xcore1000 专用 `triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py`；TileLang/Triton 版本按平台 | C500 xcore1000/1008 与 C600-U 的最优 block 方向相反；BV32 在 C600-U 有 spilling/regression；设备名/ISA 门控 | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-51`、`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:58-69`、`:818-916` |
| Norm/RoPE/Quant/KV cache | mcoplib AOT（`scale_dynamic_quant.cu`、fused norm/rope/quant 等）；mcoplib Triton/TileLang/Gluon | sglang/vLLM `sgl_kernel`/AOT 扩展；`triton_quantize_k_cache_gluon.py`（C500 专用布局） | 架构门控如 `__MACA_ARCH__` 1600..1700 FP8 pack；C500/C600-U 不同 lane 布局；`humming` W4A8 MoE 仅 C600-U/UL | `mcoplib/op/scale_dynamic_quant.cu:18-90`、`mcoplib/mcoplib/triton_quantize_k_cache_gluon.py:1-72`、`sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-200` |
| Token mixing / MHC / MoE gate | `mcoplib` TileLang `tilelang_mhc_post.py` + AOT `mhc_post/pre`；mcoplib Triton gate/topk | PyTorch fallback（sglang `_mhc_post_torch` 等） | `tilelang_mhc_post` 禁用 warp-specialized/TMA 并设 register-usage-level 10；AP=28 与 32 的配置/基线阈值不同 | `mcoplib/mcoplib/tilelang_mhc_post.py:11-18`、`:130-200` |
| 跨 rank 通信/AllReduce/All2All | mccl-nccl（见 [mccl 协议卡](../../../metax/maca/guides/mccl-nccl-protocols-topologies-and-maca-collectives.md)） | sglang DCP peer merge（仅 C600 四 rank decode）；vLLM/mcoplib 自研 p2p | 无 NVLS；DCP peer merge 失败时禁用并回退标准 merge | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:131-169` |

## Dense GEMM 与量化 GEMM 路线

**1) 普通 dense GEMM：`torch.mm`/`addmm`/`linear` → mcBLASLt heuristic**

- `mcPytorch` 的 `addmm_out_cuda_impl` 在 `isGloballyDisabledAddmmCudaLt`、`DISABLE_ADDMM_CUDA_LT=1`、`isInputCompliesAddmmCudaLt` 失败或 `disable_addmm_cuda_lt_override` 时走普通 GEMM；否则调用 `launchGemmAndBiasCublasLt`（`mcPytorch/aten/src/ATen/native/cuda/Blas.cpp:384-405`、`:448-482`）。
- 走 Lt 的输入条件（对 MACA 适用性需按 cu-bridge 定义判断）：`beta==1`、`result` 2D 且 contiguous、shape 各维 >1、dtype 为 Float/Half/BF16（Double 在非兼容分支）；1D bias 且非“半精度输入+float 输出”时可融合 `use_bias_ptr_lt`（`Blas.cpp:150-230`、`:403-405`）。Lt 路径失败会自动递归并强制关闭 Lt 回退普通 GEMM（`:479-482`）。
- **workspace 语义**：`parseCUDABlasLtWorkspaceSize()` 读取 `CUBLASLT_WORKSPACE_SIZE`（单位 KiB），MACA 默认 `64*1024` KiB = 67,108,864 B（64 MiB）；`TORCH_CUBLASLT_UNIFIED_WORKSPACE` 控制是否统一 workspace 池（`mcPytorch/aten/src/ATen/cuda/CublasHandlePool.cpp:181-233`）。大 workspace 给 heuristic 更多策略空间，但由 `CUBLASLT_MATMUL_PREF_MAX_WORKSPACE_BYTES` 约束。
- **直接 mcBLAS 基准**：`gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:26-51` 通过 `cublasGemmEx` + `cublasGemmAlgo_t` 测 fp64/fp32/fp16/int8；`start_algo`/`end_algo` 都是 `CUBLAS_GEMM_DEFAULT`（`:129-130`），即只测默认算法，不做全算法扫描；Makefile 链 `-lcublas -lopenblas`（`gpuBenchmark/benchmarks/Compute/gemmEx/Makefile:17-18`）。因此该基准只能作为默认 heuristic 的冒烟，不是 mcBLASLt 全空间调优。

**2) batched FP8：`flashinfer.bmm_fp8` 是 cublasLt 封装，不是自研 kernel**

- Python 入口固定分配/缓存 32 MiB workspace（`_get_cache_buf("bmm_fp8_workspace", 32 * 1024 * 1024, A.device)`），调用 `get_gemm_module().bmm_fp8`（`McFlashInfer/flashinfer/gemm.py:656-664`）。
- C++ 入口只做 shape/dtype 检查并转调 `bmm_fp8_internal_cublaslt`：A/B/D 必须 3D、batch 一致、`A[k]==B[k]`、`A[m]==D[m]`/`B[n]==D[n]`；D 只接受 fp16/bf16（`DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP16`），A/B 接受 FP8 E4M3/E5M2；按列主序约定传 `B^T * A`（`McFlashInfer/csrc/bmm_fp8.cu:23-63`）。
- `bmm_fp8_internal_cublaslt`：`CUBLAS_COMPUTE_32F`、`CUDA_R_32F` scale、`TRANSA=T`、`TRANSB=N`、`FAST_ACCUM=1`；把 A/B scale 指针挂到 matmul desc；batch>1 时设置三个 layout 的 `BATCH_COUNT` 与 `STRIDED_BATCH_OFFSET`；只请求 1 个 heuristic，`returned_result==0` 返回 `CUBLAS_STATUS_NOT_SUPPORTED`；alpha=1, beta=0（`McFlashInfer/include/flashinfer/gemm/bmm_fp8.cuh:140-198`）。
- 门控：`A` 与 `B` 不能同时为 E5M2（`:159-161`）；`get_cuda_data_type` 只映射 E4M3/E5M2/BF16/Half（`:125-138`）；调用方传入 D 为 fp16/bf16（C++ 检查）。如果要把 `bmm_fp8` 当 FP8 主路线，需要确认目标 cu-bridge 的 `cublasLtMatmulAlgoGetHeuristic` 支持 FP8 scale 指针与 FAST_ACCUM（源码只证明调用形式，不证明 MACA 上必然返回成功）。

**3) blockwise FP8 与 INT8：vLLM 把 dense 量化 GEMM 交给 `mctlassEx`**

- `vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:21-33` 从 `mctlassEx` 导入 `FusedMoeGEMM`、`ScaledGEMM`，并用 `contextlib.suppress(ImportError)` 允许缺包；`mctlass_fp8_block_scaled_mm` 接收 `A,B,As,Bs,out_dtype,group_size`，要求 `group_size in (32,128)`；group 32 时 `As/Bs` 必须 FP32、`K%32==0`，scale shape 分别为 `[M,K//32]` 与 `[ceil(N/32),K//32]`；把 `As.T.contiguous()`/`Bs.T.contiguous()` 作为 `scale_a_trans/scale_b_trans`，以 `is_blockwise=True, use_fp8=True, is_scale_a_1d=True, is_scale_b_1d=False, scale_a_layout="m-major", scale_b_layout="n-major"` 调用 `ScaledGEMM`（`:404-445`）。
- `MctlassFp8BlockScaledMMKernel` 的 `is_supported` 要求平台 `supports_fp8()`（错误消息明确 “MetaX ISA >= 16 (capability >= 8.9)”）；`can_implement` 对 group 32 检查动态 1x32 activation、`K%32`；加载后若 scale 为 uint8/e8m0 就先 upcast 成 FP32；`apply_block_scaled_mm` 再检查 `As/Bs` 是 FP32（`vLLM-metax/vllm_metax/registry/linear_kernels/fp8.py:31-65`、`:119-143`）。注册在 patch 里直接 append 到 `_POSSIBLE_FP8_BLOCK_KERNELS[PlatformEnum.OOT]`（`vLLM-metax/vllm_metax/patch/enhancement/quant_kernels/fp8_block_kernel.py:13-23`）。
- 为什么不能直接依赖 `torch._scaled_mm` 的深寻配方：虽然 `_scaled_mm_allowed_device` 在 `USE_MACA` 下返回 true（`mcPytorch/aten/src/ATen/native/cuda/ScaledBlas.cpp:72-75`），`_check_deepseek_support()` 仍检查 `dprops->major == 9` 与 `CUBLAS_VERSION >= 120900 && cublasLtGetVersion() >= 120900`；MACA 报告 capability 8.x（`vLLM-metax/vllm_metax/platform.py:786-798`）时会触发 “only supported in CUDA for SM90”（`ScaledBlas.cpp:778-793`）。因此 vLLM 的 block-FP8 走 mctlassEx 是绕开该能力的实际路线。
- INT8：`MctlassScaledMMLinearKernel` 的 `apply_weights` 先 `ops.scaled_int8_quant`，有 `x_zp` 时走 `cutlass_scaled_mm_azp`，否则 `cutlass_scaled_mm`；`is_supported()` 直接返回 true（`vLLM-metax/vllm_metax/registry/linear_kernels/int8.py:27-72`）。这条路线的数值口径依赖 `scaled_int8_quant` 与 mctlassEx 的 scale/zero-point 布局，需用逐张量/逐通道两种输入核对。

**4) small-M router GEMM 的特例**

- vLLM DeepSeek-V4 `gate_linear` 分三层：Tier 1 `allow_fp32_router_gemm` → `torch.ops.vllm.mx_maca_fp32_router_gemm_dispatch`（MACA FP32 router kernel，支持特定 `(input_size,output_size)`）；Tier 2 `allow_cublas_router_gemm` → `torch.mm(x, weight.T, out_dtype=torch.float32)`（bf16×bf16→fp32 epilogue）；Tier 3 走上游 fallback（`vLLM-metax/vllm_metax/models/deepseek_v4/metax/gate_linear.py:81-117`）。不要把小 M router 的 `torch.mm(..., out_dtype=float32)` 误当通用 GEMM 路线；其 `out_dtype` 与 fp32 router kernel 只对特定条件开放。

## Grouped GEMM 与 MoE 路线

| 路线 | 支持类型/布局 | 调度/资源常量 | 门控与回退 | 证据 |
|---|---|---|---|---|
| `mcTlass` `DefaultGemmGrouped`（McFlashInfer `group_gemm.cuh`） | A/C row-major，B 按 `weight_column_major` 选 Column/RowMajor；DType 同时用于 A/B/C/D，accum float；入口只 dispatch FP16 系 dtype（`DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP16`） | `ThreadBlock 128×128×32`、`Warp 64×64×32`、`Instruction 16×8×16`；`NUM_STAGES=4` 当 `smem_limit_per_sm >= 147968`，否则 `2`；`threadblock_count=4` | 需要真实 `smem_limit_per_sm`；C500 64KiB 与 C600-U 128KiB（131072 B）都低于 147968，按源码应落 2 stage（若平台属性上报更大则不同） | `McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-110` |
| `CutlassSegmentGEMMSM90` | CUTLASS 3.x `GroupProblemShape`，TMA warp-specialized cooperative；FP8 时 tile `256×128×128` cluster `2×2×1` | 先检查 `GetCudaComputeCapability().first < 9` → `cudaErrorNotSupported` | MACA 报 capability 8.x/未达 9 不可用；不要被同名 `CutlassSegmentGEMM` 误导 | `McFlashInfer/include/flashinfer/gemm/group_gemm_sm90.cuh:51-100`、`McFlashInfer/csrc/group_gemm_sm90.cu:50-74` |
| `mctlassEx.FusedMoeGEMM` | 通过 `_python_api_ops` 暴露：W4A8 per-channel/group32、W4A16、BF16、W8A8 FP8、MXFP4 W4A16；每个都有 `get_kernel_m` 查询 | Python wrapper 传 `batch_size,N,K,num_experts,EM,topk,a,b,c,...`；由 mctlassEx 内部选 kernel_m/块 | vLLM W4A16：`use_mctlass = use_int4_w4a16 && MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE && hidden_states.dtype==bf16 && block_shape[1]>0`；否则 `invoke_fused_moe_wna16_triton_kernel` | `vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:36-77`、`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:907-940` |
| sglang `MaskedGroupedGEMM` / `ContinuousGroupedGEMM` | int8：`b` int8/`quint4x2`（W4A8）路径；`MaskedGroupedGEMM` 接 packed A（int8 + scale 拼进列） | Continuous：先 `get_blocksize_m` 再 `compute_m_num_tiles_indptr` 再执行；环境开关 `ENABLE_MACA_SGLANG_GROUPED_GEMM_MCTLASS_INT8` 默认 1 | 关闭时走 Triton `grouped_gemm_triton_kernel_int8`（BLOCK_M/N/K=128，num_warps=4，num_stages=4，pipeline=cpasync）；W4A8 路径同时要求 `scale_b` shape `(batch,N,1)` FP32、`c` BF16 | `sglang/python/sglang/kernels/ops/moe/ep_moe_kernels.py:30-36`、`:2842-2870`、`:3084-3099`、`:3017-3024` |
| `mctlassEx.FusedMoeGEMM` in sglang fused Triton 文件 | 由 `enable_mctlass_fused_moe_python_api = _is_maca && ENABLE_MCTLASS_FUSED_MOE_PYTHON_API(默认1)` 开启，直接构造全局 `FusedMoeGEMM()` | 仍在 `fused_moe_triton_kernels.py` 中按配置走 `gemm(...)` | 若 `mctlassEx` 不可用或开关关闭，保留 Triton kernel | `sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:58-63` |
| sglang `humming`（W4A8 FP8 mixed GEMM） | A dtype 必须 `float8e4m3`，B `float4e2m1`，C `bfloat16`；不支持 f16 accum；必须 `use_fused_e8m0_scale` | `num_threads % 64 == 0`；`use_cp_async` 时 `num_stages == 2`；禁止 stream-K/TMA/mbarrier/warp-spec；`multi_cast_size_a/b == 1`；调优 small M16 <1152，prefill M32 block `(32,64,128)`/warp `(32,16,128)`、`num_ctas_per_sm=32` | 设备名必须精确为 `MetaX C600-U` 或 `MetaX C600-UL`；其它设备 NotImplementedError | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-200` |
| mcoplib 原生 MoE routing（`moe_init_routing_v4.cu`） | modes -1/2/3/4/5/9；mode9 输出 `Float4_e2m1fn_x2`、cols/2；mode2/4 E5M2，mode3/5 E4M3；mode4/5 group128 FP32 scale，其余 ue8m0/64 | `NCCL`? 否；C600-U 专属分支用 warpSize 64 + `MetaX C600-U` 名称、mode3/9 每 CTA 4 个 32-element MX group | `use_inverse_sort` 需 `USE_MACA` + warpSize==64 + 设备名 `MetaX C600-U`；无主机验证 | `mcoplib/op/moe_init_routing_v4.cu:155-162`、`:896-933`、`:1857-1905` |

**分组 GEMM 形状与 stage 数学**：

- `stages = 4 if smem_per_sm >= 147968 else 2`（`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-46`）；其他两个关键常量 `TILE = <128,128,32>`、`WARP = <64,64,32>`。
- 每 stage 仅 A/B/C tile 的粗算字节：`bytes_stage ≈ (128×32 + 32×128) × sizeof(DType)`（BF16 为 `(4096+4096)×2 = 16 KiB`）；2 stage 仅 A/B 就约 32 KiB，加上 epilogue/shared 后仍低于 64 KiB，但实际 `sizeof(SharedStorage)` 由模板决定，不能只按此估算是否可驻留。
- `grid_tiles = ceil(M/128) × ceil(N/128)`；对 grouped GEMM 还乘 batch_size，真正并行度是 `sum_g grid_tiles_g`。小 expert/小 M 时 `cta_tile` 太大导致大量空转，此时应转向 `MaskedGroupedGEMM`/Triton 的较小 tile 或 `mctlassEx` 内部 `get_kernel_m` 选块。

## Attention / MLA 与稀疏路线

**1) McFlashInfer MLA 的 arch/smem 门控（编译期 + 运行期）**

- `BatchMLAPagedAttentionKernel` 以 `#if (__MACA_ARCH__ == 1000)` 分派 `CTA_TILE_Q==64/32` 的 xc1000 kernel；`#elif (__MACA_ARCH__ == 1500)` 分派 1stage vs multistage xc1500 kernel；其它架构触发 `FLASHINFER_RUNTIME_ASSERT("Unsupported MACA architecture")`（`McFlashInfer/include/flashinfer/attention/mla.cuh:28-48`）。
- 运行期 `DISPATCH_SMEM_CONFIG`：`smem_limit_per_sm >= 128*1024` → `NUM_STAGES=2, CTA_TILE_KV=32, QK_SHARD=true`；`>=64*1024` → `NUM_STAGES=1`；否则报 `Unsupported shared memory size`；launch 为 cooperative kernel，`nthrs(64, CTA_TILE_Q/16, 2)`（`:50-100`）。
- `load_kv_w_partial` 在 `CTA_TILE_Q == 32` 时 `static_assert(!LDS_TRANS_ENABLE, "When smem_size=128KB, we not support tile_q = 32")`（`McFlashInfer/include/flashinfer/attention/mla_utils_128b.cuh:270-283`）；`mla_kernels_xcore1500.cuh:41-42` 显式 `LDS_TRANS_ENABLE = true`，因此 128KiB/CTA_TILE_Q=32 与 xcore1500 的 LDS_TRANS 组合会被编译期拦截（必须选 tile_q=64 或关 LDS_TRANS）。
- 跨仓 LDS_TRANS 宏不一致：flashattn 的 `copy_sm80.hpp` 对 `__MACA_ARCH__ == 1500 || 1600` 定义 `MACA_ARCH_LDS_TRANS_ENABLED`（`flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:43-45`）；mcFlashMLA 仅在 `==1500`（`mcFlashMLA/csrc/mctlass/include/cute/arch/copy_sm80.hpp:41-43`）；McFlashInfer vendored 版本无该宏（但其 xcore1500 kernel 自己设 `LDS_TRANS_ENABLE=true`）。这是 C600-U（可能走 xcore1600）是否能走 LDS_TRANS 的直接源码分歧。

**2) prefill/attention 的 arch 边界**

- McFlashInfer `SinglePrefillWithKVCacheKernel` 在 `__MACA_ARCH__ < 1000` 时对 bf16 触发 runtime assert（`McFlashInfer/include/flashinfer/attention/prefill.cuh:49-57`）；bf16 prefill 仅 >=1000 分支可用。
- flashattn 构建系统只允许 `MACA_ARCH` 为 `xcore1000`、`xcore1500` 或 `all`（同时发两目标），其它值 `FATAL_ERROR`（`flashattn/CMakeLists.txt:175-189`）；xcore1600 不在该构建的枚举中。
- `mcoplib` 的 `triton_unified_attention.py` 是独立 paged unified attention 提取（仅依赖 PyTorch/Triton），可作为通用回退；不是 McFlashInfer 的 xcore kernel 替代品，性能与 KV 量化模式支持须单独验证。

**3) sparse / indexer / DCP**

- `mcoplib/mcoplib/triton_pack_dcp_topk_candidates.py:1-37` 明确针对 C600-U Triton 3.6.0：把 pair-contiguous `[R,K,2]` 合并成一次 coalesced store；用 row-window gather 把 scatter gather 换成连续读 + `tl.gather`；注释记录 MACA private memory 上限 4KB/thread（大 tile 会 spill 并 trap）、launch 让 row window ≈128B/thread。推理：这是“DCP topk 打包/重排”路线，不是通用 attention。
- `sglang` DCP peer merge 仅在显式请求时启用：`try_peer_merge` 要求 `world_size==4`、`out.dtype==bf16`、`out.ndim==3`、`0<rows<=64`、`h=64,v=512`、lse fp32、sink numel 16、设备名包含 `C600`；workspace 上限 `_MAX_WORKSPACES_PER_GROUP=8`、`_MAX_BYTES_PER_GROUP=64MiB`；graph capture 中禁止新分配/CPU collective；内部同步屏障用 `mxcc -x maca --offload-arch=xcore1610` 编译（`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:1-10`、`:131-169`、`:119-126`）。该路线只适用于 C600 四卡 BF16 decode，不可当通用 merge。
- TileLang sparse attention 的 pass configs 显式 `TL_DISABLE_WARP_SPECIALIZED=True`、`TL_DISABLE_TMA_LOWER=True`，并尝试关闭 fast-math（不同 TileLang 版本键名不同）（`mcoplib/mcoplib/tilelang_sparse_attention.py:41-49`）；它面向不支持 warp-specialized/TMA 的 MACA 路径，不应照搬 CUDA Blackwell 的 TMA sparse 配置。

## Linear Attention 与 Norm/RoPE/Quant 路线

**1) GDN / chunk delta-state：C500 与 C600-U 的最优方向相反**

- `mcoplib` 原生 C++ kernel `chunk_gated_delta_rule_fwd_h_native.cu` 用 `kC500DeviceImage = (__MACA_ARCH__ == 1000 || __MACA_ARCH__ == 1008)`；热 C500 ragged T8192/N1/H8 FP32-state 契约实例化 128-thread Bv=16 映射；只有 `Bv==32 && kC500DeviceImage && Ragged && StateBf16` 时使用 half-W panel，其它镜像保留 full panel（`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:11-14`、`:44-51`、`:925-932`）。
- Triton 版本 `_get_maca_arch` 通过 `libmcruntime.so` 的 `mcExtDeviceGetAttribute` 属性 6/7 拼 `xcoreNNNN`；`_is_metax_c500` 依据设备名同时含 `METAX` 与 `C500`（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:37-69`）。注释明确 “packed H=12 specialization has opposite performance behavior on C500 and C600-U”（`:58-66`）。
- C500 ticket 配置（仅当 `_get_maca_arch` 为 xcore1000/xcore1008）：`T64/H64` → `block_v=32, num_warps=2`；H8 短 T 列表 → `(16,4)`；H8 多序列长 T 列表 → `(32,4)`；H64 短 T → `(32,2)`（`:818-873`）。packed H12/T8192/N4/H12 用 fused K=128 + `BV=32`（`:875-916`）；C600-U 在该路径退化，保留 generic `BV=64`。
- BV32 的 C600-U 风险：`triton_sglang_chunk_delta_h.py:206-217` 注释，`UNCONDITIONAL_STATE_LOAD = BV==64`；BV=64 用 clamp+zero 的无分支加载更快（实测 1.045-1.062×），BV=32 时额外 live value 使寄存器 alloc 到 `n_regs 256, 24 spills`，回归约 12%。所以“C500 最优配置”不能无脑复制到 C600-U。
- 其它 xcore1000 隔离 kernel：`triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py` 专门为 xcore1000/1008 提取；`triton_chunk_kda_fwd_kernel_inter_solve_fused.py` 中 `is_xcore1000_or_1008 = backend=="maca" && arch==80` 时用单一 BK32/BV64/num_warps=2/num_stages=4 配置，其它后端用 4 组 num_warps=1 配置（见源码 `mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:54-63`、`:109-143`）。这些是“按 ISA 隔离”的路线证据，不是通用调参结论。

**2) Norm/RoPE/Quant: AOT 为主，Triton/TileLang/Gluon 为特殊布局**

- `mcoplib` AOT `scale_dynamic_quant.cu` 的调度按 `SDQ_FORCE`/`SDQ_WARPROW`/`SDQ_WPB`/`SDQ_M` 等环境开关选 tier：generic、warp-per-token（`H % 1024 == 0` 且 NR 1..8）、multi-token fast path（`H%16==0 && H/16<=512`，即 H<=8192）；C600-U 专属头注释给 warp64、32 warps/AP、128KB SMEM、255 reg/thread、mpc=28 与 1.26 TB/s 单 die copy 上限（`mcoplib/op/scale_dynamic_quant.cu:18-31`、`:490-560`）。
- `scale_dynamic_quant.cu:65-90` 的 FP8 pack 只在 `__MACA_ARCH__ >=1600 && <1700` 走 `__builtin_mxc_cvt_pk4_f32tof8`，其它架构走 clamp+`static_cast<out_t>`；int8 始终用 `__float2int_rn`+clamp[-128,127]。因此 C500 与 C600-U 默认走的是不同量化写回路径，精度/指令数需分开验证。
- `triton_quantize_k_cache_gluon.py` 用 Gluon 显式 C500 lane ownership：`BlockedLayout([1,1,16],[4,4,4],[1,1,1],[2,1,0])` 对应 4 行×4 组×4 归约 lane = 64 physical lanes；用 magic bit 做 FP8 e4m3 RNE，`gl.inline_asm_elementwise("rcp_f32 $0,$1")` 求 1/448（`mcoplib/mcoplib/triton_quantize_k_cache_gluon.py:1-72`）。该路线要求 C500 的 64-lane 物理布局，不能直接照搬到不同 lane 划分的设备。
- `tilelang_mhc_post.py` 在 `PASS_CONFIGS` 禁用 warp-specialized/TMA、`TL_PTXAS_REGISTER_USAGE_LEVEL=10`，并用 `C600U_AP_COUNT=28`/`C600UL_AP_COUNT=32` 两套配置：hidden 4096/7168 按 token 阈值选 `(threads,h_blk)`；AP=32 时 hidden 4096 的 baseline 切换阈值 128 token、其它 64 token；AP=28 的未调优 hidden 用原始 C600U 策略（`mcoplib/mcoplib/tilelang_mhc_post.py:11-18`、`:130-200`）。AP 数来自设备查询，C600U/C600UL 共享同一源码但走不同策略，必须实测目标设备。
- `sglang humming` 已在上表列出门控；它属于 MoE W4A8 GEMM 路线，不是通用量化库。其 `maca.py` 还包含 ELF 符号类型修补、cluster launch 降级为 `cuLaunchKernel` 等底层适配（`sglang/python/sglang/srt/layers/quantization/humming/launcher.py:9-40`、`headers.py:80-230`），变更 Triton/Humming 版本时需一并验证。

## 硬件约束方程与执行流

**可核算的约束方程**：

1. **Dense GEMM 时间下界**：`T_gemm ≈ max(2·M·N·K / P_peak, (bytes_A + bytes_B + bytes_out) / BW_eff)`；mcBLASLt 的 heuristic 在 `workspace_bytes = CUBLASLT_WORKSPACE_SIZE(KiB) × 1024` 约束下选算法。MACA 默认 `workspace_bytes = 64 × 1024 × 1024 = 67,108,864 B`（源码 `mcPytorch/aten/src/ATen/cuda/CublasHandlePool.cpp:181-213`）。`bmm_fp8` 固定 `32×1024×1024 B` workspace（`McFlashInfer/flashinfer/gemm.py:662`）；heuristic 返回 0 视为不支持（`mctfi` 路径源码 `McFlashInfer/include/flashinfer/gemm/bmm_fp8.cuh:183-189`）。
2. **分组 GEMM stage 预算**：`stages = 4 if smem_limit_per_sm >= 147968 else 2`；`TILE = (128,128,32)`、`WARP=(64,64,32)`、`INST=(16,8,16)`；`threadblock_count=4`；batch 的 `grid_tiles = sum_g ceil(M_g/128)·ceil(N_g/128)`（`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-110`）。
3. **Attention smem/stage**：`smem >= 128 KiB ⇒ (NUM_STAGES=2, CTA_TILE_KV=32, QK_SHARD=true)`；`64 KiB <= smem < 128 KiB ⇒ (NUM_STAGES=1, CTA_TILE_KV=32, QK_SHARD=true)`；`nthrs = 64 × (CTA_TILE_Q/16) × 2`（`McFlashInfer/include/flashinfer/attention/mla.cuh:50-100`）。
4. **寄存器/occupancy**：C500/C550 `StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`，每 wave 上限 256 MTREG/104 STREG（source-reported，见 [c500](../../../metax/hardware/guides/c500.md)）；C600-U 为 64-lane warp、255 reg/thread、128 KiB shared/AP（`c600u_triton_kernel_optimize.md:59-64`）。Gluon C500 布局 `4 rows × 4 groups × 4 reduction lanes = 64 physical lanes`（`mcoplib/mcoplib/triton_quantize_k_cache_gluon.py:1-72`）。
5. **Host 发射成本**：C600-U 文档记录 CUDA graph 内每 kernel 发射地板 ~5 µs、Triton Python 发射 ~29 µs/次（`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:84-90`）；小算子/薄布局下 `P_measured = bytes/(T_kernel + T_launch)` 的发射稀释会改变“哪条路线更快”，必须用 graph 回放计时。

**路线选择与核内重叠 ASCII 流**：

```text
[输入: dtype/quant/layout + shape (M,N,K/batch) + device name/ISA + env]
    │
    ├─ dense 2D, 非量化/普通 fp16/bf16/fp32 ──► torch addmm/linear ──► addmm_out_cuda_impl
    │                                              ├─ Lt 条件满足 & DISABLE_ADDMM_CUDA_LT!=1
    │                                              │     └─► cublasLt heuristic ──► mcBLASLt matmul
    │                                              └─ 失败/禁用 ──► 普通 GEMM (mcBLAS)
    │
    ├─ fp8 batch / blockwise / int8 ──► bmm_fp8(cublasLt heuristic) / mctlassEx.ScaledGEMM
    │                                    └─ 条件不满足 ──► torch/scaled_mm 或 Triton fallback
    │
    ├─ grouped/MoE ──► mctlassEx.FusedMoeGEMM / ContinuousGroupedGEMM / MaskedGroupedGEMM
    │                    ├─ sglang int8 开关关闭 ──► grouped_gemm_triton_kernel_int8
    │                    ├─ vLLM W4A16 条件不满足 ──► invoke_fused_moe_wna16_triton_kernel
    │                    └─ Humming(W4A8) ──仅 C600-U/UL、无 TMA/mbarrier/warp_spec/stream-K
    │
    ├─ attention/MLA ──► McFlashInfer (__MACA_ARCH__ 1000/1500 + smem 64/128KiB)
    │                    ├─ flashattn (xcore1000/1500) / mcFlashMLA (xcore1500 LDS_TRANS)
    │                    └─ Triton/TileLang fallback
    │
    └─ linear-attn/norm/quant ──► mcoplib AOT (arch 门控) / Triton (C500 vs C600-U)
                                 / TileLang mhc_post (AP 28/32) / Gluon (C500 64-lane)
    ▼
[单轮迭代重叠（以 grouped GEMM/softmax/attention 流水为例）]
 GVM load  : [issue async/ldg stage k+1] ─────────────────────────┐
 BSM store :      [write smem stage k] ──► [smem→reg stage k]     │
 Slot 2    :           [MMA / Vector compute stage k] ──► [epilogue]  (与 barrier/collective 竞争)
 Barrier   :                [wait arrive/wait stage k+1] ──► [sync] ──► next iter
 Collective:                     [reduce / allreduce / peer merge] ──► overlap with next load
```

> 方程中的 `P_peak`、`BW_eff` 请按 [c500](../../../metax/hardware/guides/c500.md)/[c600 指南] 的实测/口径取；上图是分派与流水重叠的示意，不代表基准确认。注意 `Slot 2` 由 MMA 与 Vector ALU 共享，`GVM/BSM` 的 route 选择同时决定 load/store 是否合并与 barrier 气泡。

## Trick / 陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| 普通 dense 用 `torch.mm/addmm/linear` → mcBLASLt heuristic | 自动选择 tile/workspace 算法；无需手写 kernel | `DISABLE_ADDMM_CUDA_LT=1` 会关掉；bias/激活/dtype/连续布局限制；workspace 只有 64 MiB 默认 | 由 mcBLASLt 的 compute type/scale 语义决定；half 输入+float 输出时 bias 有特殊限制 | 小 shape/特殊 stride/非连续可能退回普通 GEMM；不确定 heuristic 是否命中可用算法 | 库分派 |
| `bmm_fp8`（cublasLt heuristic） | 复用库的 FP8 缩放矩阵乘；32 MiB workspace | 仅 A/B E4M3/E5M2、D fp16/bf16；A 与 B 同时 E5M2 直接报错；heuristic 返回 0 → NOT_SUPPORTED | FAST_ACCUM=1、alpha=1/beta=0；scale 是 FP32 指针；不提供 fallback 数值口径 | MACA cu-bridge 对 FP8 scale/FAST_ACCUM 支持未知；小 batch 可能没有可用 heuristic | 库分派 |
| blockwise FP8 → `mctlassEx.ScaledGEMM` | 直接利用 SDK 分块量化 GEMM，省掉 Torch SM90/cublasLt 版本门槛 | 需要 mctlassEx 包；group 32 只接受 FP32 scales、K%32；group 128 还需额外布局 | `scale_a_layout="m-major"`/`scale_b_layout="n-major"`；scale 先转置 contiguous；block-32 动态 1x32 activation | 包缺失、scale dtype 不是 FP32、K 不满足对齐会抛错；vLLM `supports_fp8` 在 <8.9 设备拒绝 | 框架量化层 |
| `torch._scaled_mm` 的 DeepSeek block 配方 | 若可用则复用 cuBLASLt 1x128/128x128 | `_check_deepseek_support` 要求 `major==9` 且 `cublasLt>=12.9` | 1x128/128x128 缩放语义；out bf16/fp16 | MACA capability 8.x 时直接 NOT_IMPLEMENTED；不要因为 `_scaled_mm_allowed_device` 返回 true 就误判可用 | 库分派 |
| `McFlashInfer` SM80 `DefaultGemmGrouped` | 通用 grouped GEMM（BF16/FP16）；4/2 stages 由 smem 自动选 | 入口只 dispatch FP16 系 dtype；`NUM_STAGES` 阈值 147968 B 对 64/128 KiB shared 通常落 2 stages | 累加 float，支持 row/col-major 权重；不支持 FP8 blockwise | 64KiB/128KiB shared 下 stage 数较低；小于 128x128 tile 的 expert 浪费 | kernel 模板 |
| `CutlassSegmentGEMMSM90` | 若目标是 SM90，有 TMA/warp-specialized 高吞吐 | 先检查 compute capability >=9 | CUTLASS 3.x FP8/BF16 语义 | MACA 上报 8.x 直接返回 NotSupported；不要用同名文件误判 | 架构门控 |
| `mctlassEx.FusedMoeGEMM` | 按量化格式复用 Fused MoE，省去自写 grouped kernel | 需要 `mctlassEx` 包；不同 dtype 有严格 scale/shape 约束；`filter_expert` 处理 -1 | W4A8/W4A16/W8A8/BF16/MXFP4 各自 scale 格式；`filter_expert=True` 才处理 -1 expert ID | 环境开关关闭、bf16/block_shape 不满足时回退 Triton；`get_kernel_m` 可能返回 0 触发错误 | 框架 MoE 层 |
| sglang `ContinuousGroupedGEMM` int8/W4A8 | 复用 mctlassEx 分组 GEMM，支持连续 token→expert 布局 | 需 `get_blocksize_m`+`compute_m_num_tiles_indptr` 三步；默认开关 `ENABLE_MACA_SGLANG_GROUPED_GEMM_MCTLASS_INT8=1` | int8 symmetric/W4A8 的 per-token scale 由 `scaled_int8_quant` 产生；scale_b shape `(batch,N,1)` FP32 | 关闭开关时走 Triton cpasync BLOCK 128；`m_num_tiles_indptr` 类型需 int32 | 框架 MoE 层 |
| sglang `humming` W4A8 | 利用 C600-U 的 W4A8 mixed GEMM（E2M1×E4M3→BF16） | 仅 `MetaX C600-U`/`C600-UL`；仅 W4A8/FP8；禁 f16 accum；禁 TMA/mbarrier/warp_spec/stream-K/multi_cast；num_threads%64==0；cp_async 仅 2 stage | 必须 `use_fused_e8m0_scale`；E8M0 缩放与 `__builtin_mxc_cvt_pk8_f4tof8_scale_lo` 语义；输出 bf16 | 其它设备名/配置直接 NotImplementedError；TMA/cluster 被 launcher 降级 | 量化 MoE 特化 |
| McFlashInfer MLA xcore 分支 | 按 C500/C600 架构选专用 MLA kernel；128KiB shared 可 2-stage | 仅 `__MACA_ARCH__` 1000/1500；prefill bf16 需 >=1000；128KiB+CTA_TILE_Q=32 禁 LDS_TRANS | 多 stage/QK_SHARD 影响数值只有累加顺序（softmax/LSE 在线归并）；bf16 需 arch 门控 | `__MACA_ARCH__` 其它值 runtime assert；xcore1600 未覆盖；`tile_q=32 + LDS_TRANS` 编译失败 | attention kernel |
| C500 vs C600-U GDN block 选择 | C500 packed H12 用 BV32 fused；C500 H8 用 BV16 暴露 64 V tiles | C600-U BV32 路径 n_regs 256/24 spills、约 12% 回归；C500 ticket 依赖具体 T/N/NT 列表 | 累加/状态精度由 state dtype（FP32/BF16）与 tile 顺序决定；BV 变化不改变数学定义 | 把 C500 配置复制到 C600-U 会退化；未测设备保留 generic BV64 | linear-attn kernel |
| TileLang `mhc_post` AP 28/32 策略 | 按设备 AP 数选择 block/threads 与 baseline 阈值，避免小 token 空转 | AP=28 与 32 两套配置；baseline 阈值 128/64 token；pass config 禁 warp-spec/TMA | 只改变调度，不改变 math；输出 dtype 由容器决定 | AP 数查错或 hidden 不在 4096/7168 时回落 untuned 默认；`TL_PTXAS_REGISTER_USAGE_LEVEL=10` 可能不匹配新工具链 | TileLang 调度 |
| Gluon `BlockedLayout` C500 lane ownership | 显式 64 physical lanes、4×4×4 归约布局，避免 Triton 自动布局不适配 | 与 C500 物理 lane 绑定；magic RNE/rcp_f32 asm 依赖目标指令 | FP8 e4m3 RNE、1/448 由 asm rcp 求；e4m3 饱和与 subnormal 需核对 | 移植到 C600-U/其它 lane 宽度会错位；Triton Gluon 版本 API 变动可能失效 | Triton/Gluon kernel |

## 源码证据（固定 HEAD）

| 固定 HEAD（40 位） | 仓库/文件:行段 | 说明 |
|---|---|---|
| `eda08b2f4982b7009704c3d53bdcacfa402e74cb` | `mcPytorch/aten/src/ATen/cuda/CublasHandlePool.cpp:181-213` | `CUBLASLT_WORKSPACE_SIZE`、MACA 默认 64 MiB、统一 workspace |
| `eda08b2f4982b7009704c3d53bdcacfa402e74cb` | `mcPytorch/aten/src/ATen/native/cuda/Blas.cpp:138-230`、`mcPytorch/aten/src/ATen/native/cuda/Blas.cpp:384-405`、`mcPytorch/aten/src/ATen/native/cuda/Blas.cpp:448-482` | addmm Lt 开关、输入条件、失败回退 |
| `eda08b2f4982b7009704c3d53bdcacfa402e74cb` | `mcPytorch/aten/src/ATen/native/cuda/ScaledBlas.cpp:72-96`、`mcPytorch/aten/src/ATen/native/cuda/ScaledBlas.cpp:778-793` | `_scaled_mm_allowed_device` 的 MACA 返回 true；DeepSeek block 配方的 SM90/cublasLt 检查 |
| `c036397faf50b02173820f4ceba61771c473c181` | `gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:26-51`、`gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:129-130`、`gpuBenchmark/benchmarks/Compute/gemmEx/Makefile:17-18` | cublasGemmEx benchmark；只测默认算法；链接库 |
| `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/include/flashinfer/gemm/bmm_fp8.cuh:125-198`、`McFlashInfer/csrc/bmm_fp8.cu:23-63`、`McFlashInfer/flashinfer/gemm.py:597-664` | bmm_fp8 dtype/scale/FAST_ACCUM/workspace/门控 |
| `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-110`、`McFlashInfer/include/flashinfer/gemm/group_gemm_sm90.cuh:51-100`、`McFlashInfer/csrc/group_gemm_sm90.cu:50-74` | SM80 grouped GEMM tile/stage 与 SM90 capability 门控 |
| `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/include/flashinfer/cutlass_utils.cuh:22-43` | 新一代 collective builder 头文件共存证据 |
| `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/3rdparty/mcTlass/include/mctlass/mctlass.h:202-204` | vendored mctlass `NumThreadsPerWarp=64` / warpgroup=128 |
| `3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d` | `mcTlass/include/mctlass/mctlass.h:135-192`、`mcTlass/include/mctlass/arch/memory_sm80.h:44-53`、`mcTlass/include/mctlass/arch/mma_sparse_sm80.h:50-57` | 公开 2.10 头：32-lane 常量、MACA 禁 cp.async、sparse MMA #if 0 |
| `8f279843ce18cb5c1c9e695267e28060d0b6273c` | `flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:39-45`、`flashattn/CMakeLists.txt:175-189` | cp.async 门控、LDS_TRANS 仅 xcore1500/1600、构建仅 xcore1000/xcore1500 |
| `82c9f1bbda344cef2d17c67e3f4de14b235e4959` | `mcFlashMLA/csrc/mctlass/include/cute/arch/copy_sm80.hpp:37-43` | mcFlashMLA LDS_TRANS 仅 xcore1500 |
| `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:1-33`、`vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:404-445` | mctlassEx 导入、ScaledGEMM block-FP8 调用与 scale 布局 |
| `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `vLLM-metax/vllm_metax/registry/linear_kernels/fp8.py:31-65`、`vLLM-metax/vllm_metax/registry/linear_kernels/fp8.py:119-143`、`vLLM-metax/vllm_metax/registry/linear_kernels/int8.py:27-72` | fp8 blockwise / int8 linear kernel 门控与调用 |
| `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `vLLM-metax/vllm_metax/patch/enhancement/quant_kernels/fp8_block_kernel.py:13-23` | 旧版本 fp8_block 注册补丁 |
| `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:907-940`、`vLLM-metax/vllm_metax/models/deepseek_v4/metax/gate_linear.py:81-117`、`vLLM-metax/vllm_metax/platform.py:786-800`、`vLLM-metax/vllm_metax/platform.py:598-610` | W4A16 mctlassEx/Triton 分流、router 三层、ISA→capability、supports_fp8 |
| `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `sglang/python/sglang/kernels/ops/moe/ep_moe_kernels.py:30-36`、`sglang/python/sglang/kernels/ops/moe/ep_moe_kernels.py:2842-2870`、`sglang/python/sglang/kernels/ops/moe/ep_moe_kernels.py:3084-3099`、`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:58-63` | sglang mctlassEx grouped/MoE 入口与 Triton 回退 |
| `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-200`、`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:1-10`、`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:131-169` | Humming C600-U 门控/调优；DCP peer merge 约束 |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/tilelang_mhc_post.py:11-18`、`mcoplib/mcoplib/tilelang_mhc_post.py:130-200`、`mcoplib/mcoplib/triton_quantize_k_cache_gluon.py:1-72` | TileLang mhc_post AP 28/32 策略；Gluon C500 lane 布局与 FP8 RNE |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_pack_dcp_topk_candidates.py:1-37`、`mcoplib/mcoplib/tilelang_sparse_attention.py:41-49` | C600-U DCP topk 打包优化与 TileLang sparse pass config |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/op/scale_dynamic_quant.cu:18-90`、`mcoplib/op/scale_dynamic_quant.cu:490-560`、`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-51`、`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:925-932` | scale_dynamic_quant C600-U 参数与路径；GDN C500 image/half-W panel |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:37-69`、`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:206-217`、`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:818-916` | C500/C600-U 相反 tuning、BV32 spills、ticket 配置 |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/op/moe_init_routing_v4.cu:155-162`、`mcoplib/op/moe_init_routing_v4.cu:896-933`、`mcoplib/op/moe_init_routing_v4.cu:1857-1905` | C600-U MoE routing 名称/模式门控 |
| `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/include/flashinfer/attention/mla.cuh:28-100`、`McFlashInfer/include/flashinfer/attention/mla_utils_128b.cuh:270-300`、`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:41-42`、`McFlashInfer/include/flashinfer/attention/prefill.cuh:49-57` | MLA arch/smem 门控、LDS_TRANS static_assert、xcore1500 LDS_TRANS、bf16 prefill 门控 |
| `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:84-90` | graph/Python 发射地板 |

## 未决问题与验证边界

- **没有做性能排名**：本卡不声称 mcBLASLt > mctlassEx > Triton 等顺序；所有“首选/备选”都来自源码分派条件与可用性门控。实际选择必须在目标 C500/C550/C600-U 上以相同 shape、dtype、量化格式和计时口径做 A/B（包含 graph 回放，避免 29 µs 发射稀释）。
- **`mctlassEx` 是外部 Python 包，仓内无实现源码**：只能从 vLLM/sglang 调用点确认 API 形状与参数；其内部支持的 dtype/tile/版本兼容性、错误码、性能需查实际 SDK 包，不能由公开 `mcTlass` 头文件外推。
- **`mcBLASLt`/cu-bridge 行为未在主机验证**：`bmm_fp8` 的 `CUBLASLT_MATMUL_DESC_A_SCALE_POINTER`/`FAST_ACCUM`/`TRANSA=T` 等调用在 MACA 上是否得到正确结果、`CUBLASLT_WORKSPACE_SIZE` 是否影响算法选择、`torch._scaled_mm` 的 `_check_deepseek_support` 在 cu-bridge 报告的 `dprops.major`/`cublasLtGetVersion` 下实际走向，均需在目标 SDK 上实测。
- **capability/设备名冲突未消解**：vLLM 通过 ISA>=16 映射为 capability 8.9，但 sglang `humming` 注释明确 C600U “reports CUDA compatibility 8.7 but implements FP8”（`sglang/python/sglang/srt/layers/quantization/humming/maca.py:161-164`）；同一 C600-U 也可能同时匹配 `MetaX C600-U` 和 `C600` 子串（DCP peer merge）。任何按 capability/设备名的路线门控都可能在不同调用栈下不一致。
- **C600-U 编译 target 未闭合**：mcoplib 同时编 xcore1000/1008/1500/1600，DCP 屏障单独用 xcore1610；McFlashInfer/ flashattn 只枚举 xcore1000/1500。不同 kernel 在 C600-U 上可能走不同镜像/兼容路径，需检查实际产物与 `__MACA_ARCH__` 分支，详见 [compiler-targets](../../../metax/hardware/guides/compiler-targets.md)、[c600u-software-evidence](../../../metax/hardware/guides/c600u-software-evidence.md)。
- **无物理机验证**：本卡的 smem/stage/寄存器/发射成本方程来自源码常量与来源文档的测量描述；未在本仓复测任何路线。所有涉及 `LDS_TRANS`、`cp.async`、TMA/mbarrier、Gluon lane 布局、`humming` ELF patch 的结论都应先在目标机器做最小正确性+性能探针。

## 相关卡

- [mccl 协议、拓扑与 MACA 集合通信](../../../metax/maca/guides/mccl-nccl-protocols-topologies-and-maca-collectives.md)
- [maca-attention-mla-pipelines-and-scheduling](../optimizations/maca-attention-mla-pipelines-and-scheduling.md)
- [maca-linear-attention-gdn-kda-and-mamba-kernels](../optimizations/maca-linear-attention-gdn-kda-and-mamba-kernels.md)
- [mctlass-optimization-map](../optimizations/mctlass-optimization-map.md)
- [mcoplib-triton-and-tilelang-dsl-on-maca](../optimizations/mcoplib-triton-and-tilelang-dsl-on-maca.md)
- [mcoplib-fused-moe-quant-gemm-and-mhc-kernels](../optimizations/mcoplib-fused-moe-quant-gemm-and-mhc-kernels.md)
- [c600u-software-evidence](../../../metax/hardware/guides/c600u-software-evidence.md)
- [cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)
