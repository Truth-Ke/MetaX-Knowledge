---
type: Guide
title: '算子空张量、零长度与 ragged 边界语义：num_tokens/seqlen/indptr/tail 对齐与参考容差合同'
description: '跨 flashattn、McFlashInfer、mcFlashMLA、mcoplib、SGLang、mcPytorch 的边界语义审计：host API 对 seqlen_k==0 / max_seqlen_k==0 / seqlen_q==0 的零输出与 LSE 哨兵、kernel num_tokens==0/grid==0 早退、ragged cu_seqlens/qo_indptr/kv_indptr 校验与 CUDA Graph 固定 batch 约束、MoE 空 expert/mask/padding 行、16-byte 对齐尾部标量回退，以及 BF16/FP16/FP8 参考容差、精确索引与舍入路径；status draft，源码核验、未上机。'
tags:
- task.testing
- task.validation
- task.debugging
- topic.operators
- topic.attention
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
sources:
- key: fa-fwd-empty
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_api/flash_api_fwd.cpp#L239-L252
  locator: csrc/flash_attn/flash_api/flash_api_fwd.cpp
  role: implementation
- key: fa-fwd-varlen
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_api/flash_api_fwd.cpp#L305-L392
  locator: csrc/flash_attn/flash_api/flash_api_fwd.cpp
  role: implementation
- key: fa-fwd-varlen-tail
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_api/flash_api_fwd.cpp#L541-L555
  locator: csrc/flash_attn/flash_api/flash_api_fwd.cpp
  role: implementation
- key: fa-kvcache-guard
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp#L60-L101
  locator: csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp
  role: implementation
- key: fa-kvcache-heads
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp#L127-L134
  locator: csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp
  role: implementation
- key: fa-bwd-empty
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_api/flash_api_bwd.cpp#L222-L240
  locator: csrc/flash_attn/flash_api/flash_api_bwd.cpp
  role: implementation
- key: fa-bwd-kernel-empty
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_k32_blockN128.h#L300-L320
  locator: csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_k32_blockN128.h
  role: implementation
- key: fa-fwd-launch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h#L41-L46
  locator: csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h
  role: implementation
- key: mla-api
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_api/flash_api.cpp#L114-L192
  locator: csrc/flash_api/flash_api.cpp
  role: implementation
- key: mla-api-cp
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_api/flash_api.cpp#L240-L279
  locator: csrc/flash_api/flash_api.cpp
  role: implementation
- key: mla-meta
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_api/flash_api.cpp#L358-L419
  locator: csrc/flash_api/flash_api.cpp
  role: implementation
- key: mla-test
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/tests/test_flash_mla.py#L15-L42
  locator: tests/test_flash_mla.py
  role: evidence
- key: mla-test-data
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/tests/test_flash_mla.py#L57-L93
  locator: tests/test_flash_mla.py
  role: evidence
- key: mla-iface
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/flash_mla/flash_mla_interface.py#L166-L218
  locator: flash_mla/flash_mla_interface.py
  role: implementation
- key: fi-prefill-plan
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/prefill.py#L1345-L1396
  locator: flashinfer/prefill.py
  role: implementation
- key: fi-prefill-call
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/prefill.py#L1495-L1511
  locator: flashinfer/prefill.py
  role: implementation
- key: fi-decode-plan
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/decode.py#L860-L899
  locator: flashinfer/decode.py
  role: implementation
- key: fi-decode-call
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/decode.py#L932-L948
  locator: flashinfer/decode.py
  role: implementation
- key: fi-page
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/page.py#L225-L233
  locator: flashinfer/page.py
  role: implementation
- key: fi-mla-plan
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/mla.py#L288-L316
  locator: flashinfer/mla.py
  role: implementation
- key: fi-format
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/triton/format_conversion.py#L143-L226
  locator: flashinfer/triton/format_conversion.py
  role: implementation
- key: mop-act-empty
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/activation_kernels.cu#L600-L678
  locator: op/vllm/activation_kernels.cu
  role: implementation
- key: mop-act-macro-empty
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/activation_kernels.cu#L282-L330
  locator: op/vllm/activation_kernels.cu
  role: implementation
- key: mop-act-masked-empty
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/activation_kernels.cu#L1517-L1612
  locator: op/vllm/activation_kernels.cu
  role: implementation
- key: mop-act-align
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/activation_kernels.cu#L410-L432
  locator: op/vllm/activation_kernels.cu
  role: implementation
- key: mop-act-align-vec
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/activation_kernels.cu#L900-L949
  locator: op/vllm/activation_kernels.cu
  role: implementation
- key: mop-act-tail
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/activation_kernels.cu#L1795-L1837
  locator: op/vllm/activation_kernels.cu
  role: implementation
- key: mop-ln-align
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/layernorm_kernels.cu#L76-L120
  locator: op/vllm/layernorm_kernels.cu
  role: implementation
- key: mop-ln-empty
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/layernorm_kernels.cu#L1222-L1245
  locator: op/vllm/layernorm_kernels.cu
  role: implementation
- key: mop-mask-range
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/activation_kernels.cu#L1247-L1310
  locator: op/vllm/activation_kernels.cu
  role: implementation
- key: mop-cache-empty
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/cache_kernels.cu#L1484-L1495
  locator: op/vllm/cache_kernels.cu
  role: implementation
- key: mop-cache-empty2
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/cache_kernels.cu#L2203-L2206
  locator: op/vllm/cache_kernels.cu
  role: implementation
- key: mop-moe-empty
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/moe/moe_align_sum_kernels.cu#L1527-L1533
  locator: op/vllm/moe/moe_align_sum_kernels.cu
  role: implementation
- key: mop-moe-globalize
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/moe/fused_globalize_align_block_size.cu#L80-L106
  locator: op/vllm/moe/fused_globalize_align_block_size.cu
  role: implementation
- key: mop-gdn
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/gdn/fused_gdn_decode_kernel.cu#L170-L190
  locator: op/vllm/gdn/fused_gdn_decode_kernel.cu
  role: implementation
- key: mop-minimax
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu#L361-L378
  locator: op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu
  role: implementation
- key: mop-minimax-grid
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu#L828-L834
  locator: op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu
  role: implementation
- key: mop-rope
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/rotary_embedding.cu#L206-L224
  locator: op/rotary_embedding.cu
  role: implementation
- key: mop-rope-align
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/rotary_embedding.cu#L310-L348
  locator: op/rotary_embedding.cu
  role: implementation
- key: mop-qk-rms
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/qk_rms_norm.cu#L301-L304
  locator: op/qk_rms_norm.cu
  role: implementation
- key: mop-triton-mhc
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_mhc.py#L1641-L1660
  locator: mcoplib/triton_sglang_mhc.py
  role: implementation
- key: mop-triton-kda
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_intra_token_parallel.py#L142-L152
  locator: mcoplib/triton_sglang_chunk_intra_token_parallel.py
  role: implementation
- key: mop-triton-situ
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_situ_and_mul.py#L138-L143
  locator: mcoplib/triton_situ_and_mul.py
  role: implementation
- key: mop-tol-situ
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_situ_and_mul.py#L8-L21
  locator: unit_test/test_situ_and_mul.py
  role: evidence
- key: mop-tol-fp8
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_per_token_group_fp8_quant.py#L154-L159
  locator: unit_test/test_per_token_group_fp8_quant.py
  role: evidence
- key: mop-tol-fp8-cli
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_per_token_group_fp8.py#L338-L341
  locator: unit_test/test_per_token_group_fp8.py
  role: evidence
- key: mop-tol-topk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_topk_softmax_decode256.py#L72-L76
  locator: unit_test/test_topk_softmax_decode256.py
  role: evidence
- key: mop-tol-mhc
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_tilelang_mhc_post.py#L182-L187
  locator: unit_test/test_tilelang_mhc_post.py
  role: evidence
- key: mop-tol-qkrope
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_fused_deepseek_v4_qnorm_rope_kv_rope_int8_insert.py#L130-L130
  locator: unit_test/test_fused_deepseek_v4_qnorm_rope_kv_rope_int8_insert.py
  role: evidence
- key: sgl-radix
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/radix_attention.py#L483-L500
  locator: python/sglang/srt/layers/radix_attention.py
  role: implementation
- key: sgl-layernorm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/layernorm.py#L588-L593
  locator: python/sglang/srt/layers/layernorm.py
  role: implementation
- key: sgl-moe
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/moe/topk.py#L537-L539
  locator: python/sglang/srt/layers/moe/topk.py
  role: implementation
- key: sgl-triton
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/triton_backend.py#L2052-L2055
  locator: python/sglang/srt/layers/attention/triton_backend.py
  role: implementation
- key: sgl-qsa
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/dsv4/v41_indexer/scoring.py#L263-L267
  locator: python/sglang/srt/layers/attention/dsv4/v41_indexer/scoring.py
  role: implementation
- key: pt-loops
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/Loops.cuh#L1-L45
  locator: aten/src/ATen/native/cuda/maca_kernels/Loops.cuh
  role: implementation
- key: pt-index
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/IndexKernelMaca.cuh#L900-L915
  locator: aten/src/ATen/native/cuda/maca_kernels/IndexKernelMaca.cuh
  role: implementation
- key: pt-eig
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/BatchLinearAlgebraEig.cu#L63-L67
  locator: aten/src/ATen/native/cuda/BatchLinearAlgebraEig.cu
  role: implementation
- key: pt-bucket
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/Bucketization.cu#L142-L150
  locator: aten/src/ATen/native/cuda/Bucketization.cu
  role: implementation
aliases:
- operator empty tensor ragged boundary semantics
- num_tokens zero and cu_seqlens boundaries
- maca attention empty kv seqlen semantics
- tail alignment scalar fallback
- bf16 fp8 reference tolerance contracts
claims:
- id: empty-tensor-layered-contract
  kind: code
  section: 空张量与零 token 的分层合同
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-fwd-empty
  - fa-fwd-varlen-tail
  - fa-bwd-empty
  - fa-bwd-kernel-empty
  - mop-act-macro-empty
  - mop-act-empty
  - mop-ln-empty
  - mop-cache-empty
  - mop-cache-empty2
  - mop-gdn
  - mop-minimax-grid
  - mop-qk-rms
  - mop-rope
  - mop-triton-mhc
  - mop-triton-kda
  - mop-triton-situ
  - sgl-radix
  - sgl-layernorm
  - sgl-triton
  - sgl-qsa
  - pt-loops
  - pt-index
  - pt-eig
  - pt-bucket
  locator: flash_api_fwd.cpp#L239-L252; flash_api_bwd.cpp#L222-L240; activation_kernels.cu#L600-L678; cache_kernels.cu#L1484-L1495; radix_attention.py#L483-L500
  note: 分层不一致：flashattn mha_fwd 在 seqlen_k==0 时 out.zero_() + softmax_lse.fill_(+inf)，mha_varlen_fwd 在 max_seqlen_k==0 时同样清零并填 +inf，mha_bwd 在 seqlen_q==0 时置零（否则才 launch）；bwd kernel 注释明确处理 actual_seqlen_q==0（local/非 even MN 早退写 0 防 OOB）。mcoplib C++ 对 num_tokens==0/grid==0 多数直接 return 不写输出（silu_and_mul、silu_and_mul_clamp、situ_and_mul、activation macro、layernorm、qk_rms_norm、rope、cache kernels、masked_moe_activation、minimax insert grid==0）；gdn decode 对 cu_seqlens 段 num_tokens<=0 直接 return 或当 source_slot<=0 时写 0。Triton wrapper 对 B*T==0/num_rows==0 返回已分配 tensor，但 KDA 要求 cu_seqlens 与 q 同设备且 N>=1。SGLang 在 Python 层对 real_num_tokens==0 清零输出并返回，layernorm numel==0 直接返回，triton_backend kv_indices.numel()==0 直接返回，QSA columns==0 或 num_tokens==0 返回 None；mcPytorch MACA loops/IndexKernel/BatchLinearAlgebraEig/Bucketization 对 N==0/numel==0 早退。因此「输出是否被清零/写入」取决于入口层，调用方不能假设统一行为。
- id: ragged-seqlens-and-indptr
  kind: code
  section: ragged 序列、indptr 与 CUDA Graph 固定 batch
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-fwd-varlen
  - fa-kvcache-guard
  - fa-kvcache-heads
  - mla-api
  - mla-api-cp
  - mla-meta
  - mla-iface
  - fi-prefill-plan
  - fi-prefill-call
  - fi-decode-plan
  - fi-decode-call
  - fi-page
  - fi-mla-plan
  - fi-format
  - mop-act-masked-empty
  locator: flash_api_fwd.cpp#L305-L392; flash_api_fwd_kvcache.cpp#L60-L101; flash_api.cpp#L114-L192; prefill.py#L1345-L1396; decode.py#L860-L899; page.py#L225-L233
  note: flashattn varlen 要求 cu_seqlens_q/k int32 且形状 batch_size+1；batch_size = cu_seqlens_q.numel()-1，batch_size>0 被 TORCH_CHECK；paged KV 要求 page_block_size 为 2 的幂；kvcache 要求 page_block_size==1 时 head_dim_rounded==128，rotary_dim 仅支持 head_dim 64/128 且必须是 16 倍数，S extra 仅 xcore1000；mha_fwd_kvcache 从 kcache.size(1) 或 max_num_blocks_per_seq*page_block_size 推导 seqlen_k，没有 seqlen_q==0 的显式清零分支（与 mha_fwd/mha_bwd 不同）。mcFlashMLA fwd_kvcache_mla 要求 batch_size>0、head_size%8==0、head_size_v%32==0、head_size==576、num_heads_ori%num_heads_k==0，seqlens_k 必须 int32/contiguous/[batch_size]，sparse 时 q 头数>=64 或 seqlen_q_ori==1，cp_world_size>0 且 CP 开启需 cp_tot_seqused_k；get_mla_metadata 以 seqlens_k.size(0) 为 batch_size 并分配 num_splits[batch_size+1]。McFlashInfer 的 prefill/decode/mla wrapper 用 indptr 与 last_page_len 长度推导 batch_size，未对 batch_size==0/total_num_rows==0 做显式 early return，而是直接 plan/run；CUDA Graph 模式强制固定 batch_size、限制 total_num_rows <= 初始化上限、限制 indices 不超过 buffer；page.py get_batch_indices_positions 对 nnz 分配输出并发起 grid=(batch_size,)，未按 nnz==0 早退。McFlashInfer format_conversion.pad_ragged_tensor_to_multiple_of 用 cumsum 计算 padded indptr 并可选零填充，需要注意 fill_zeros=False 时 padding 位置是随机值。
- id: tail-alignment-and-scalar-fallback
  kind: code
  section: 尾部对齐、非连续视图与标量回退
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mop-act-empty
  - mop-act-align
  - mop-act-align-vec
  - mop-act-tail
  - mop-ln-align
  - mop-rope
  - mop-rope-align
  - fa-fwd-varlen
  - fa-kvcache-heads
  - mla-api
  locator: activation_kernels.cu#L410-L432; activation_kernels.cu#L639-L641; activation_kernels.cu#L900-L949; layernorm_kernels.cu#L76-L120; rotary_embedding.cu#L310-L348
  note: 128-bit 向量路径的硬前提是每行 gate/up/out 或 qkv/cos/sin 指针 16-byte 对齐与 d 为向量宽整数倍：silu_and_mul 注释给出 PyTorch 256B 基址下 16B 对齐 iff d % VEC == 0；d=1537/257 等非倍数走 scalar fallback；interleaved activation 用 is_16byte_aligned(in_ptr) 且 out 8-byte 对齐且 d>=PAIRS，否则 scalar fallback（并写尾部 vec_end..d）。layernorm 的 rms_load_input/rms_store_output 在 weight_t=float 且 scalar 非 float 时检查 alignof(Vec)，不齐则逐元素循环，注释说明参考实现的 float cast 会分配 aligned storage 而原低精度 tensor 可能有 storage offset/padded rows。rotary fast path 要求 ROPE_DIM in {64,128,256}、rope_offset&7==0、qkv/cos/sin 16B 对齐，否则 launch_rope_fallback；flashattn 对 head_size_og%8!=0 用 pad 到 8 的倍数，kvcache 对 head_size 224 pad 到 256，MLA 要求 head_size%8==0 与 head_size_v%32==0。
- id: moe-empty-experts-and-masking
  kind: code
  section: MoE 空 expert、mask 与 padding 行
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mop-act-masked-empty
  - mop-mask-range
  - mop-moe-empty
  - mop-moe-globalize
  - sgl-moe
  - mop-tol-topk
  locator: activation_kernels.cu#L1247-L1310; activation_kernels.cu#L1517-L1612; fused_globalize_align_block_size.cu#L80-L106; topk.py#L537-L539
  note: mcoplib masked_situ_and_mul / masked_moe_activation 以 valid_token_counts 每 expert 的 [0..max_num_tokens] clamp 行范围；BATCHED_EXPERTS 的 [E,T,d] 路径若 valid_token_counts[expert]==0 则该 expert 不写任何行；get_masked_row_range 返回 false 时直接 return。fused_globalize_align_block_size 对空 expert 跳过（expert_ids 填 -1，prefix 不分配 block），blocks beyond run 也 -1。SGLang topk 对 num_tokens==0 或 k==0 直接 return；topk_softmax 对 num_tokens==0 返回空 tensor。注意全 padding 行测试期望 weights 全 0、indices 全 -1、source_rows 精确匹配（unit_test/test_topk_softmax_decode256.py:113-124 略，见本卡容差段）。
- id: reference-precision-and-tolerance
  kind: code
  section: 参考实现、舍入路径与容差合同
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mla-test
  - mla-test-data
  - mop-tol-situ
  - mop-tol-fp8
  - mop-tol-fp8-cli
  - mop-tol-topk
  - mop-tol-mhc
  - mop-tol-qkrope
  - mop-minimax
  - mop-ln-align
  - mla-meta
  locator: test_flash_mla.py#L15-L42; test_situ_and_mul.py#L8-L21; test_per_token_group_fp8_quant.py#L154-L159; test_topk_softmax_decode256.py#L72-L76; test_tilelang_mhc_post.py#L182-L187
  note: mcFlashMLA 测试用 FP32 query/key/value 参考（repeat_interleave 到 h_q，按 cache_seqlens 截取，causal 用 tril diagonal=s_k-s_q mask），cal_diff 在 double 下算 RMSE、cos_diff、amax，断言 cos_diff<1e-5；数据构造把 cache_seqlens 之后的 blocked_k 填 NaN，验证 kernel 不会读取 padding 区。mcoplib 测试容差按 dtype：situ_and_mul default atol/rtol fp16=2e-3、bf16=2e-2、fp32=1e-5；per_token_group_fp8_quant scale atol=1e-2/rtol=1e-2、量化输出 atol=rtol=1.5e-1（匹配上游），--scale-rtol 默认 1e-2、--max-q-mismatch-frac 默认 1e-4；topk_softmax_decode256 权重 fp32 atol/rtol 5e-4、低精度 3e-3，indices/source_rows 精确 atol=0/rtol=0，全 padding 期望 weights=0/indices=-1；tilelang_mhc_post rtol=atol=2e-2；fused qnorm rope int8 insert 按 dtype fp16 2e-2 / bf16 4e-2；layernorm_kernels 注释说明 MACA packed float output arithmetic 产生正精确零，需在最终低精度转换前对齐（rms_packed_result）。minimax fp8 注释记录 __maca_cvt_fp8_to_halfraw 在 __MACA_ARCH__>=890 fallback 对 normal code 返回 inf，因此软件解码 E4M3。所有容差是各仓库项目约定，不是通用推荐值。
- id: boundary-matrix-and-counterexamples
  kind: doc
  section: 边界测试矩阵与反例
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-fwd-empty
  - fa-kvcache-guard
  - fa-fwd-launch
  - mla-api
  - fi-prefill-plan
  - fi-format
  - mop-act-empty
  - mop-ln-empty
  - mop-moe-globalize
  - sgl-radix
  - pt-loops
  locator: flash_api_fwd.cpp#L239-L252; flash_api_fwd_kvcache.cpp#L60-L101; flash_fwd_launch_template.h#L41-L46; prefill.py#L1345-L1396; format_conversion.py#L143-L226
  note: 建议显式覆盖 0 token、seqlen_k==0、max_seqlen_k==0、seqlen_q==0、batch_size==1/0、单行/奇数尾维（d=1537/257）、非 16B 对齐 storage offset、ragged 中空序列（cu_seqlens 相同相邻值）、空 expert、全 padding、indptr 末值与 buffer 容量、CUDA Graph 固定 batch 与 total_num_rows 上限；检查输出哨兵（零/NaN/inf LSE）、不读 padding 区、无零 grid launch、无 OOB。反例：只看 host 返回成功就认为空张量被清零（mcoplib 多数是 return 不写）；假设所有 attention API 都处理 seqlen_q==0（kvcache 无显式清零）；认为 McFlashInfer wrapper 会拦截空 batch；把 FP8 scale/输出容差套到 BF16；用单点/cosine 代替整张量 amax/RMSE。见 ../runbooks/silent-wrong-answer.md 与 ../runbooks/attention-merge-empty-state.md。
---
# 算子空张量、零长度与 ragged 边界语义

**直接结论**：边界语义**不是统一的**，而是三层的组合：host API 层（有的清零并写 LSE 哨兵，有的直接 launch、有的 TORCH_CHECK）、kernel 层（大量 `num_tokens==0`/`grid==0` 早退**不写输出**）、框架层（SGLang/mcPytorch 在更上游拦截空 token 并返回空结果）。写单测或封装时，必须逐入口确认「空输入时输出是否被写、写完是什么值、是否允许 launch 零 grid」。以下全部来自固定源码审计，**未上机**。

## 空张量与零 token 的分层合同

### Host API：有的清零 + 哨兵，有的直接 launch

- **flashattn fwd 空 KV**：`mha_fwd` 在 `seqlen_k == 0` 时走 else 分支：`out.zero_(); softmax_lse.fill_(+inf)`（`flashattn/csrc/flash_attn/flash_api/flash_api_fwd.cpp:239-252`）。`mha_varlen_fwd` 在 `max_seqlen_k > 0` 才 launch，否则同样 `out.zero_(); softmax_lse.fill_(+inf)`（`flashattn/csrc/flash_attn/flash_api/flash_api_fwd.cpp:541-555`）。
- **flashattn bwd 空 Q**：`mha_bwd` 在 `seqlen_q > 0` 才 launch，else 注释写明「If seqlen_q == 0 ... set the output to 0」并对 dq/dk/dv 置零（`flashattn/csrc/flash_attn/flash_api/flash_api_bwd.cpp:222-240`）。
- **flashattn kvcache**：`mha_fwd_kvcache` 从 `kcache.size(1)` 或 `max_num_blocks_per_seq * page_block_size` 推 `seqlen_k`，随后无条件 `run_mha_fwd`（`flashattn/csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp:60-101`、`flashattn/csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp:280-299`）；**没有** `seqlen_q == 0` 的清零/早退分支，调用方需避免零长度 Q 或自行预定输出合同。
- **kernel 层早退**：bwd kernel 在 local 或非 even MN 且 `m_block < m_block_min` 时提前写 0 到 dK/dV，注释明确「This also covers the case where actual_seqlen_q == 0」（`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_k32_blockN128.h:300-320`）。

### mcoplib：多数 `return` 不写输出

- `LAUNCH_ACTIVATION_GATE_KERNEL` 对 `num_tokens == 0` 直接 `return`（`mcoplib/op/vllm/activation_kernels.cu:282-330`）；`silu_and_mul` 对 `num_tokens == 0 || d == 0` 直接 `return`（`mcoplib/op/vllm/activation_kernels.cu:600-614`）；`silu_and_mul_clamp` 同样（`mcoplib/op/vllm/activation_kernels.cu:681-693`）；`situ_and_mul`（`mcoplib/op/vllm/activation_kernels.cu:1517-1526`）、`masked_situ_and_mul`（`num_experts == 0 || max_num_tokens == 0 || d == 0`，`mcoplib/op/vllm/activation_kernels.cu:1552-1557`）、`masked_moe_activation`（`mcoplib/op/vllm/activation_kernels.cu:1597-1603`）、`situ_and_mul_quant`（`mcoplib/op/vllm/activation_kernels.cu:1708-1712`）、`LAUNCH_ACTIVATION_KERNEL`（`mcoplib/op/vllm/activation_kernels.cu:1842-1848`）均为早退。
- `rms_norm` 在 `num_tokens == 0` 前先做完参数校验再 `return`，注释明确「No kernel may be launched with a zero-sized grid」（`mcoplib/op/vllm/layernorm_kernels.cu:1222-1225`）；`qk_rms_norm` 返回 `token_data`（`mcoplib/op/qk_rms_norm.cu:301-304`）；`rotary_embedding` 在 `num_tokens == 0` 直接 `return`（`mcoplib/op/rotary_embedding.cu:322`），fallback 同样判断 `num_tokens == 0 || num_heads == 0 || rope_dim == 0`（`mcoplib/op/rotary_embedding.cu:206-224`）。
- cache kernels：`num_tokens == 0` 在多个入口早退（`mcoplib/op/vllm/cache_kernels.cu:1484-1486`、`mcoplib/op/vllm/cache_kernels.cu:1618-1620`、`mcoplib/op/vllm/cache_kernels.cu:2544-2546`），ragged gather 对 `total_tokens == 0` 早退（`mcoplib/op/vllm/cache_kernels.cu:2203-2206`、`mcoplib/op/vllm/cache_kernels.cu:2367-2370`）。
- gdn decode 对 `cu_seqlens` 的每段 `num_tokens <= 0` 直接 `return`；若 `source_slot <= 0` 或 `num_tokens > kMaxMtpTokens`，则把该段输出写 0 后 `return`（`mcoplib/op/vllm/gdn/fused_gdn_decode_kernel.cu:170-190`）。
- minimax insert kernel 在 `grid == 0` 时 `return`（`mcoplib/op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu:828-834`）。
- Triton wrapper：`situ_and_mul*` 对 `num_rows == 0` 返回已分配 `out`（`mcoplib/mcoplib/triton_situ_and_mul.py:138-143`、`mcoplib/mcoplib/triton_situ_and_mul.py:177-187`）；`mhc` Triton 在 `num_tokens == 0` 返回正确类型的空 tensor（`mcoplib/mcoplib/triton_sglang_mhc.py:1641-1660`）；`chunk_kda_fwd_kernel_intra_subchunk` 对 `B*T == 0` 返回，但要求 `cu_seqlens` 与 q 同设备且 `N>=1`（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:142-152`）。

### 框架层 short-circuit

- SGLang radix attention：`real_query_num_tokens == 0` 时 `_zero_skipped_attn_outputs(output)` 并返回；带 LSE 时返回同形状 `new_zeros`（`sglang/python/sglang/srt/layers/radix_attention.py:483-500`）；tc piecewise 路径在 `real_num_tokens == 0` 时清零输出并 return（`sglang/python/sglang/srt/layers/radix_attention.py:697-701`、`sglang/python/sglang/srt/layers/radix_attention.py:772-776`）。
- SGLang layernorm：`x.numel() == 0` 时原样返回 x（并保留 residual 合并语义）（`sglang/python/sglang/srt/layers/layernorm.py:588-593`、`sglang/python/sglang/srt/layers/layernorm.py:1524-1526`）。
- SGLang triton_backend：`kv_indices.numel() == 0` 直接把 `current_out` reshape 成输出 dtype 返回（`sglang/python/sglang/srt/layers/attention/triton_backend.py:2052-2055`）；QSA scoring 在 `columns == 0 or num_tokens == 0` 返回 None（`sglang/python/sglang/srt/layers/attention/dsv4/v41_indexer/scoring.py:263-267`）。
- mcPytorch MACA kernels：`gpu_kernel_maca_arity*` 在 `iter.numel() == 0` 直接 return（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/Loops.cuh:14-16`、`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/Loops.cuh:37-39`）；IndexKernel 在 `N == 0` return（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/IndexKernelMaca.cuh:906-909`）；EIG 在 `batch_size == 0 || n == 0` return（`mcPytorch/aten/src/ATen/native/cuda/BatchLinearAlgebraEig.cu:63-67`）；Bucketization 在 `self.numel() == 0` 返回已 resize 的结果（`mcPytorch/aten/src/ATen/native/cuda/Bucketization.cu:142-150`）。

## ragged 序列、indptr 与 CUDA Graph 固定 batch

- **flashattn varlen**：`cu_seqlens_q/k` 必须 int32；`batch_size = cu_seqlens_q.numel() - 1`；`TORCH_CHECK(batch_size > 0)`；paged KV 要求 `page_block_size` 是 2 的幂；`q/k/v` 最后一维 stride==1；`CHECK_SHAPE(cu_seqlens_q, batch_size + 1)` 等（`flashattn/csrc/flash_attn/flash_api/flash_api_fwd.cpp:305-392`）。kvcache 还要求：`page_block_size == 1` 时 `head_size_rounded == 128`（`flashattn/csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp:127-134`），`rotary_dim == 0` 或 head_size 64/128 且 rotary_dim%16==0，`s_aux` 仅 bf16、head_dim 64、`dprops.major == 10`（xcore1000 series）（`flashattn/csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp:247-271`）。
- **mcFlashMLA**：`fwd_kvcache_mla` 要求 `batch_size > 0`、`head_size % 8 == 0`、`head_size_v % 32 == 0`、`head_size == 576`、`num_heads_ori % num_heads_k == 0`、`seqlens_k` 为 int32/contiguous/[batch_size]、block_table int32/contiguous、sparse 时 `num_heads_ori >= 64 || seqlen_q_ori == 1`、CP 参数 `cp_world_size > 0` 且 CP 开启必须提供 `cp_tot_seqused_k`（`mcFlashMLA/csrc/flash_api/flash_api.cpp:114-192`、`mcFlashMLA/csrc/flash_api/flash_api.cpp:240-279`）。`get_mla_decoding_metadata` 用 `seqlens_k.size(0)` 作 batch_size，分配 `tile_scheduler_metadata[num_sm_parts, TileSchedulerMetaDataSize]` 与 `num_splits[batch_size+1]`（`mcFlashMLA/csrc/flash_api/flash_api.cpp:358-419`）。Python 接口在 `indices_all_valid_per_q is None` 时用 `torch.full(..., False)` 构造 `[batch_size, seqlen_q, 1]`；sparse 必须 `causal == False`（`mcFlashMLA/flash_mla/flash_mla_interface.py:166-218`）。
- **McFlashInfer**：prefill plan 由 `len(qo_indptr) - 1` 推 `batch_size`，`total_num_rows = qo_indptr_host[-1]`；CUDA Graph 模式强制 `batch_size == fixed_batch_size`、`total_num_rows <= max_total_num_rows`、`len(paged_kv_indices) <= buffer`，并把 indptr/indices/last_page_len 拷入持久 buffer（`McFlashInfer/flashinfer/prefill.py:1345-1396`）；随后仍以 `max_total_num_rows or total_num_rows` 调 plan（`McFlashInfer/flashinfer/prefill.py:1495-1511`）。decode plan 同样由 `len(last_page_len)` 推 batch_size，并检查固定 batch/buffer 容量（`McFlashInfer/flashinfer/decode.py:860-899`），再以 `batch_size` 作为 total_num_rows 调 plan（`McFlashInfer/flashinfer/decode.py:932-948`）。**重要缺口**：这些 Python wrapper 对 `batch_size == 0` 或 `total_num_rows == 0` 没有显式 early return，仍会调用 plan/run；调用方需要自己跳过空 batch 或确认目标 kernel 对零 grid 的行为。`page.py::get_batch_indices_positions` 按 `nnz` 分配输出但 launch `grid=(batch_size,)`（`McFlashInfer/flashinfer/page.py:225-233`）。
- **McFlashInfer ragged padding 工具**：`pad_ragged_tensor_to_multiple_of` 用 `_compute_padded_indptr` + `cumsum` 得 padded indptr，再按行拷贝并对补齐区写 `fill_zeros`（默认 `False` 时补齐位置是随机值，不是零）（`McFlashInfer/flashinfer/triton/format_conversion.py:143-226`）。测试 ragged 输入时若漏掉 `fill_zeros=True`，padding 区可能污染结果。
- **MoE masked/ragged**：`masked_moe_activation` 以 `valid_token_counts` 控制每 expert 有效 token 前缀（`mcoplib/op/vllm/activation_kernels.cu:1247-1310`）。

## 尾部对齐、非连续视图与标量回退

向量化路径不是无条件可用：

- **activation（gate/up）**：`LAUNCH_ACTIVATION_GATE_KERNEL` 以 `d % vec_size == 0` 选向量 path；`silu_and_mul` 注释明确每行 gate/up/out 需 16-byte 对齐，PyTorch 256-byte 基址下等价于 `d % VEC == 0`（`mcoplib/op/vllm/activation_kernels.cu:639-641`）；`silu_and_mul_scalar_kernel` 注释给出 `d = 1537, 257` 这类非 128-bit 倍数会令 up/out 指针不齐（`mcoplib/op/vllm/activation_kernels.cu:410-432`）；interleaved activation 检查 `is_16byte_aligned(in_ptr)` 与 8-byte out 对齐且 `d >= PAIRS`，向量循环后对 `vec_end..d` 做 scalar cleanup（`mcoplib/op/vllm/activation_kernels.cu:900-949`）；普通 activation kernel 同样有 scalar fallback（`mcoplib/op/vllm/activation_kernels.cu:1795-1837`）。
- **layernorm/rmsnorm**：`rms_load_input`/`rms_store_output` 在 `weight_t=float` 且输入低精度时检查 `alignof(Vec)`，不对齐则逐元素读写；注释说明参考实现的 float cast 会分配 aligned storage，而原 tensor 可能带 storage offset/padded rows（`mcoplib/op/vllm/layernorm_kernels.cu:76-120`）。`rms_packed_result` 还记录 MACA packed float output arithmetic 产生正精确零，需在最终低精度转换前对齐（`mcoplib/op/vllm/layernorm_kernels.cu:110-120`）。
- **RoPE**：fast path 要求 `ROPE_DIM in {64,128,256}`、`(rope_offset & 7) == 0`、`qkv/cos/sin` 指针 16-byte 对齐，否则走 fallback（`mcoplib/op/rotary_embedding.cu:310-348`）；fallback kernel 有 `num_tokens==0 || num_heads==0 || rope_dim==0` 保护（`mcoplib/op/rotary_embedding.cu:206-224`）。
- **flashattn head 维**：`mha_fwd`/`mha_varlen_fwd` 对 `head_size_og % 8 != 0` 做 pad 到 8 倍数（`flashattn/csrc/flash_attn/flash_api/flash_api_fwd.cpp:394-406`）；kvcache 把 224 pad 到 256 并校验 `page_block_size == 1` 的 head_dim（`flashattn/csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp:127-134`）；MLA 要求 `head_size % 8 == 0`、`head_size_v % 32 == 0`（`mcFlashMLA/csrc/flash_api/flash_api.cpp:148-149`）。
- **mcPytorch MACA 侧**：`Loops.cuh` 的 arity0/1 入口在 `iter.numel() == 0` 早退后再检查 32-bit indexing（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/Loops.cuh:1-45`）。

## MoE 空 expert、mask 与 padding 行

- **masked activation**：`get_masked_row_range<BATCHED_EXPERTS>` 对每个 expert 取 `max(0, min(valid_token_counts[expert], max_num_tokens))`；`token_block >= num_tokens` 直接 `return false`，kernel 随之 return（`mcoplib/op/vllm/activation_kernels.cu:1247-1310`）；flat `[T,*]` 路径读 `valid_token_counts[0]`。`masked_situ_and_mul` 对 `num_experts == 0 || max_num_tokens == 0 || d == 0` 早退（`mcoplib/op/vllm/activation_kernels.cu:1552-1557`），`masked_moe_activation` 同理（`mcoplib/op/vllm/activation_kernels.cu:1597-1603`）。
- **空 expert 的 globalize/align**：`fused_globalize_align_block_size` 的 prefix scan 对空 expert 不分配 block（`counts[e] = run; // exclusive prefix; empty experts skip`），`owner(j)` 跳过空 expert，超出 `run` 的 block 填 `expert_ids[j] = -1`（`mcoplib/op/vllm/moe/fused_globalize_align_block_size.cu:80-106`）。
- **moe_sum**：`num_tokens == 0` 直接 return（`mcoplib/op/vllm/moe/moe_align_sum_kernels.cu:1527-1533`）。
- **SGLang topk**：`num_tokens == 0 or k == 0` 在模拟/分发路径直接 return（`sglang/python/sglang/srt/layers/moe/topk.py:537-539`）；topk_softmax 在 `num_tokens == 0` 返回空 `topk_values/topk_indices`（`sglang/python/sglang/srt/layers/moe/topk.py:2125-2135`）。
- **测试期望**：topk_softmax 全 padding 行测试断言 `weights` 全 0、`indices` 全 -1、`source_rows` 与参考完全一致（`mcoplib/unit_test/test_topk_softmax_decode256.py:113-124`）。

## 参考实现、舍入路径与容差合同

- **mcFlashMLA 测试**：参考用 FP32 query/key/value，`key/value.repeat_interleave(h_q // h_kv)`；causal mask 用 `torch.ones(s_q, s_k, bool).tril(diagonal=s_k - s_q)` 并置 `-inf`，softmax 在 fp32 做；`cal_diff` 把两输入转 double 后算 RMSE、cos_diff、amax，断言 `cos_diff < 1e-5`（`mcFlashMLA/tests/test_flash_mla.py:15-42`）。数据构造把 `cache_seqlens[i]` 之后的位置填 `float("nan")`，验证 kernel 只读 `[begin, begin+len)`（`mcFlashMLA/tests/test_flash_mla.py:57-63`）；varlen 模式用 `random.normalvariate(mean_sk, mean_sk/2)` 并 `max(..., s_q)`，block_size 覆盖 1/4/16/64，dtype 覆盖 bf16/fp16（`mcFlashMLA/tests/test_flash_mla.py:97-115`）。
- **mcoplib 容差约定**（均为项目约定，不是通用阈值）：
  - `situ_and_mul` default：fp16 atol/rtol 2e-3、bf16 2e-2、fp32 1e-5（`mcoplib/unit_test/test_situ_and_mul.py:8-21`）。
  - `per_token_group_fp8_quant`：scale 用 `atol=1e-2, rtol=1e-2`，量化输出用 `atol=1.5e-1, rtol=1.5e-1`（注释称匹配上游测试容差）；CLI 默认 `--scale-rtol 1e-2`、`--max-q-mismatch-frac 1e-4`（`mcoplib/unit_test/test_per_token_group_fp8_quant.py:154-159`、`mcoplib/unit_test/test_per_token_group_fp8.py:338-341`）。
  - `topk_softmax_decode256`：fp32 权重 atol/rtol 5e-4，低精度 3e-3；indices/source_rows 必须 `atol=0, rtol=0`（`mcoplib/unit_test/test_topk_softmax_decode256.py:72-76`、`mcoplib/unit_test/test_topk_softmax_decode256.py:104-109`）。
  - `tilelang_mhc_post`：`rtol=atol=2e-2`（`mcoplib/unit_test/test_tilelang_mhc_post.py:182-187`）；`fused_deepseek_v4_qnorm_rope_kv_rope_int8_insert`：fp16 2e-2、bf16 4e-2（`mcoplib/unit_test/test_fused_deepseek_v4_qnorm_rope_kv_rope_int8_insert.py:130`）。
  - `triton_fused_moe.py` 注释说明 accumulator 用 fp32 提高精度，循环结束后转回 fp16（`mcoplib/mcoplib/triton_fused_moe.py:228-234`）。
- **舍入/转换陷阱**：minimax fp8 注释记录 `__maca_cvt_fp8_to_halfraw` 在 `__MACA_ARCH__ >= 890` 的 fallback 对每个 normal code 返回 inf（`__maca_cvt_fp8x2_to_halfraw2` 问题），因此该文件软件解码 E4M3，并说明只影响 data plane 不影响 scales（`mcoplib/op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu:361-378`）。layernorm 的 `rms_packed_result` 对齐 MACA packed float 的正精确零语义（`mcoplib/op/vllm/layernorm_kernels.cu:110-120`）。

## 边界测试矩阵与反例

建议单测/回归至少覆盖：

| 维度 | 必测用例 | 期望检查 |
|---|---|---|
| 空 token | `num_tokens=0`、`batch_size=0`、全 padding | 输出是否清零/保留哨兵；不 launch 零 grid；无 OOB |
| 空 KV/Q | `seqlen_k=0`、`max_seqlen_k=0`、`seqlen_q=0`、`seqlen_q=1` | flashattn fwd/bwd 的零输出与 LSE=+inf；kvcache 不假设自动清零 |
| ragged | `cu_seqlens` 含空序列（相邻相等）、末值、`batch_size=1`、`N=1` | batch_size/形状校验、indptr 与 buffer 容量、CUDA Graph 固定 batch |
| 尾维/对齐 | `d=1537/257`、非 16B 对齐 storage offset、奇数尾、padded rows | 命中 scalar fallback；向量尾部 cleanup；结果与 FP32 参考一致 |
| MoE | 空 expert、`valid_token_counts=0`、`expert_ids=-1`、topk 全 padding | 空 expert 不写/不分配 block；indices=-1、weights=0 |
| 精度 | bf16/fp16/fp8、NaN padding 区、scale/zero-point 哨兵 | 容差按 dtype 与项目约定；NaN 不泄漏到输出；cos_diff/RMSE/amax 报告 |

**反例**：

- **只看 host 返回成功就认为空张量已被清零**：mcoplib 多数 kernel 是 `return` 不写；输出可能是分配器残留。
- **假设所有 attention API 都处理 `seqlen_q == 0`**：flashattn `mha_fwd_kvcache` 无显式清零分支（`flashattn/csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp:60-101`）。
- **认为 McFlashInfer wrapper 会拒绝空 batch**：prefill/decode/mla Python wrapper 未对 batch_size==0/total_num_rows==0 做 early return（`McFlashInfer/flashinfer/prefill.py:1345-1396`、`McFlashInfer/flashinfer/decode.py:860-899`）。
- **把 ragged padding 当零**：`pad_ragged_tensor_to_multiple_of` 默认 `fill_zeros=False`，补齐区是随机值（`McFlashInfer/flashinfer/triton/format_conversion.py:166-168`）。
- **用单一 cosine 或单点代替整张量比较**：mcFlashMLA 参考同时报告 RMSE/cos_diff/amax 并断言 cos_diff<1e-5（`mcFlashMLA/tests/test_flash_mla.py:35-42`）；FP8 还要看 scale 与输出分离容差。
- **把各仓库容差当通用阈值**：2e-3/2e-2/1e-5、1.5e-1、5e-4/3e-3 是各测试自己的约定；精度设计原则见 [kernel-test-tolerance-and-data-domain](kernel-test-tolerance-and-data-domain.md) 与 [precision-guard](precision-guard.md)。

相关卡：[静默错误答案](../runbooks/silent-wrong-answer.md)、[attention merge 空状态](../runbooks/attention-merge-empty-state.md)、[strided 布局误读](../runbooks/strided-layout-misread.md)、[MoE expert 不均衡](../runbooks/moe-expert-imbalance.md)、[MACA 算子优化反模式与回归](../runbooks/maca-operator-optimization-anti-patterns-and-regressions.md)。
