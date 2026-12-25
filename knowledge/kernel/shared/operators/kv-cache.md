---
type: Operator
title: KV-cache write, reshape and FP8 layout on MACA
description: MACA KV-cache 写入、reshape 与 FP8 layout：13 个跨 mcoplib/flashattn/McFlashInfer/TileOPs 变体、NHD/HND/MLA/656B fp8_ds layout、E5M2 错编码与静默失败点、rejection 条件与验证边界。
tags:
- task.implementation
- task.lookup
- topic.kv_cache
- topic.quantization
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/kv-cache.md#L1-L783
  locator: wiki/kernels/kv-cache.md
  role: reference
- key: repo-mcoplib-kv-cache-contract
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcoplib/kv-cache-contract.md#L1-L145
  locator: sources/repos/mcoplib/kv-cache-contract.md
  role: reference
- key: repo-mcoplib-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcoplib/README.md#L1-L27
  locator: sources/repos/mcoplib/README.md
  role: reference
- key: doc-mcoplib-operator-manual
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-operator-manual.md#L1-L33
  locator: sources/docs/mcoplib-operator-manual.md
  role: reference
- key: doc-metax-c550-profile
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c550-profile.md#L1-L37
  locator: sources/docs/metax-c550-profile.md
  role: reference
- key: doc-metax-c550-product-summary
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c550-product-summary.md#L1-L56
  locator: sources/docs/metax-c550-product-summary.md
  role: reference
- key: repo-flashmla-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/README.md#L1-L106
  locator: sources/repos/flashmla/README.md
  role: reference
- key: repo-flashmla-kernel-traits
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/kernel-traits.md#L1-L25
  locator: sources/repos/flashmla/kernel-traits.md
  role: reference
- key: repo-flashmla-kv-cache-contract
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/kv-cache-contract.md#L1-L53
  locator: sources/repos/flashmla/kv-cache-contract.md
  role: reference
- key: repo-mcflashinfer-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcflashinfer/README.md#L1-L99
  locator: sources/repos/mcflashinfer/README.md
  role: reference
- key: repo-mcflashinfer-paged-kv-contract
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcflashinfer/paged-kv-contract.md#L1-L65
  locator: sources/repos/mcflashinfer/paged-kv-contract.md
  role: reference
- key: repo-tileops-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tileops-metax/README.md#L1-L30
  locator: sources/repos/tileops-metax/README.md
  role: reference
- key: repo-tileops-paged-kv-contract
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tileops-metax/paged-kv-contract.md#L1-L62
  locator: sources/repos/tileops-metax/paged-kv-contract.md
  role: reference
- key: repo-flashattn-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashattn/README.md#L1-L121
  locator: sources/repos/flashattn/README.md
  role: reference
- key: repo-flashattn-kvcache-contract
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashattn/kvcache-contract.md#L1-L72
  locator: sources/repos/flashattn/kvcache-contract.md
  role: reference
- key: exp-c500-device-query
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L1-L117
  locator: sources/experiments/exp-c500-device-query.md
  role: evidence
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: local-cache-mcoplib-vllm-reshape
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/cache_kernels.cu#L1-L2769
  locator: op/vllm/cache_kernels.cu
  role: implementation
- key: local-cache-mcoplib-mla-rope-fused
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/cache_kernels_fused.cu#L1-L291
  locator: op/vllm/cache_kernels_fused.cu
  role: implementation
- key: local-cache-mcoplib-fused-rmsnorm-rope-quant-reshape
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_rmsnorm_rope_quant_reshape_and_cache.cu#L1-L785
  locator: op/fused_rmsnorm_rope_quant_reshape_and_cache.cu
  role: implementation
- key: local-cache-mcoplib-lmdeploy-reshape-new
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/lmdeploy/ops/cache_kernels.cu#L1-L390
  locator: op/lmdeploy/ops/cache_kernels.cu
  role: implementation
- key: local-cache-mcflashinfer-append-paged-kv
  snapshot: kernel-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/page.cu#L1-L216
  locator: csrc/page.cu
  role: implementation
- key: local-cache-tileops-paged-kv-write
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/attention/paged_cache_write.py#L1-L226
  locator: src/tileops/_kernels/attention/paged_cache_write.py
  role: implementation
aliases:
- kernel-kv-cache
- cache
- per-tensor
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
contracts: []
variants:
- id: cache-mcoplib-vllm-reshape
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/cache_kernels.cu
  code_sha256: 878881f438fde0f358d27fdaaf3aa2adea7c81a3964cbb83088722c8d58716f6
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp16
    - fp32
    - fp8-e4m3
    - int8
    shape_constraints:
    - key/value [T, H, D]; key_cache [B, H, D/x, block, x]; value_cache standard [B, H, D, block] or interleaved [B, H, block/x, D, x]
    - fp8_e5m2 is accepted by the host string check but the convert branch narrows with Float8_e4m3fn; treat E5M2 as unsupported here
    - host reads block_size=key_cache.size(3), x=key_cache.size(4); x must divide D; the fast SMEM path needs x==8 and D%8==0 for 2-byte input
    - slot_mapping int64 [T]; slot<0 is skipped and leaves the entry untouched; T is slot_mapping.size(0), not key.size(0)
    - kv_cache_dtype auto|fp8|fp8_e4m3|fp8_e5m2|int8; int8 requires bf16 key/value; k_scale/v_scale are fp32 scalar tensors
  correctness:
    status: partial
    test_sources:
    - unit_test/test_op_vllm_reshape_and_cache.py
    tolerance: cosine >= 0.9999 for bf16 and >= 0.999 for fp8 E4M3/int8 in test_op_vllm_reshape_and_cache.py; no E5M2 case exists
    notes: Tests read, not run for this page. The test header targets C600-U. The E4M3/int8 reference reproduces the kernel's static absmax/qmax scale exactly. The interleaved V layout is covered; MetaX-MACA/vLLM-metax tests/kernels/attention/test_cache.py also covers negative slots and both V layouts.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/runners/mcoplib_mxbenchmark_reshape_and_cache_runners.py; benchmark/config/reshape_and_cache.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: The vLLM-facing paged K/V writer. Use only when the K-cache x-packing and V layout match the consumer. E5M2 is dispatched but mis-encoded (see Rejection sites and silent failures).
  evidence:
  - wiki
- id: cache-mcoplib-vllm-reshape-flash
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/cache_kernels.cu
  code_sha256: 878881f438fde0f358d27fdaaf3aa2adea7c81a3964cbb83088722c8d58716f6
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp16
    - fp32
    - fp8-e4m3
    shape_constraints:
    - key/value [T, H, D]; cache logical shape [B, block, H, D]; NHD is selected by head_stride==D, HND by a strided head
    - fp8_e5m2 is accepted by the host string check but the convert branch narrows with Float8_e4m3fn; treat E5M2 as unsupported here
    - an HND tensor must be passed as a transposed view with logical shape [B, block, H, D] and strides (block_stride, D, block*D, 1), not as [B, H, block, D]
    - block_stride/page_stride/head_stride come from key_cache; only key_cache.stride(0)==value_cache.stride(0) is checked
    - 'specialized BF16->E4M3 path: T>=512, H==1, D==192, block==16, contiguous, 16-byte aligned'
  correctness:
    status: partial
    test_sources:
    - unit_test/test_reshape_and_cache_flash.py
    tolerance: rtol=atol=8e-3 for unquantized fp16/bf16/fp32; byte-exact for the BF16->E4M3 192-wide prefill test
    notes: Tests read, not run. Coverage includes block sizes 8/16/32/64, head sizes 16..256, random/cross-block slots and the fp8 prefill tile tails. No E5M2 test.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/runners/mcoplib_mxbenchmark_reshape_and_cache_flash_runners.py; benchmark/config/reshape_and_cache_flash.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Stride-driven NHD/HND writer used by vLLM V1. The HND contract is a transposed view; presenting a physically HND-shaped tensor is silently misclassified.
  evidence:
  - wiki
- id: cache-mcoplib-mla-concat
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/cache_kernels.cu
  code_sha256: 878881f438fde0f358d27fdaaf3aa2adea7c81a3964cbb83088722c8d58716f6
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp16
    - fp32
    - fp8-e4m3
    - fp8-e5m2
    shape_constraints:
    - kv_c [T, kv_lora_rank], k_pe [T, pe_dim], kv_cache [B, block, kv_lora_rank+pe_dim]
    - each cache entry is [kv_c | k_pe]; slot_mapping int64 [T]; negative slots skipped
    - skip_scale=true converts with scale 1.0 and ignores the scale tensor; skip_scale=false uses the fp32 scale
    - 'fast 16-byte path: auto + 2-byte inputs/cache + contiguous + kv_lora_rank==512 + pe_dim==64 + power-of-two block_size + 16-byte alignment'
  correctness:
    status: partial
    test_sources:
    - unit_test/test_concat_and_cache_mla.py
    tolerance: 'auto is bit-exact; fp8 allows one E4M3 half-step: tol = |ref|*2^-4 + 2^-10*|scale| + 1e-6'
    notes: Tests read, not run. Covers block_size 16/64, bf16/fp16/fp32 inputs, scale and skip_scale. The token count is slot_mapping.size(0).
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/runners/mcoplib_mxbenchmark_concat_and_cache_mla_runners.py; benchmark/config/concat_and_cache_mla.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Standard MLA latent insert for DeepSeek-V2/V3-style caches. Not the 656-byte block-scaled format.
  evidence:
  - wiki
- id: cache-mcoplib-mla-fp8-ds
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/cache_kernels.cu
  code_sha256: 878881f438fde0f358d27fdaaf3aa2adea7c81a3964cbb83088722c8d58716f6
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp16
    - fp8-e4m3
    shape_constraints:
    - kv_lora_rank must be 512; pe_dim must be 64 or 0; kv_c/k_pe element size must be 2 bytes
    - 'kv_cache entry is exactly 656 bytes: [0,512) NoPE E4M3, [512,528) four fp32 per-128-tile scales, [528,656) 64 bf16 RoPE values'
    - kv_cache.size(2) must equal 656/kv_cache.itemsize(); block_size is read from kv_cache.size(1) (not a host argument) and need not be a power of two
    - the caller's scale tensor is ignored; per-tile dynamic scales are computed as 2**ceil(log2(max(absmax/448, 1e-4)))
  correctness:
    status: unverified
    test_sources:
    - unit_test/test_cp_gather_and_upconvert_fp8_kv_cache.py
    tolerance: no direct writer test; the reader test constructs the 656-byte row and checks gather/upconvert
    notes: The writer is exercised indirectly by fused Kimi K3 insert kernels that claim bit-compatibility. pe_dim==0 zeroes the RoPE tail.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none for the 656-byte writer
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: DeepSeek 656-byte block-scaled MLA cache. A plain concat_and_cache_mla call with kv_cache_dtype='fp8_ds_mla' selects this path; do not pair it with the plain [kv_c|k_pe] reader.
  evidence:
  - wiki
- id: cache-mcoplib-mla-concat-grouped
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/cache_kernels.cu
  code_sha256: 878881f438fde0f358d27fdaaf3aa2adea7c81a3964cbb83088722c8d58716f6
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp8-e4m3
    - fp8-e5m2
    shape_constraints:
    - kv_c [L, T, kv_lora_rank]; k_pe [L, T, pe_dim]; slot_mapping [L, T] int64; kv_cache_ptrs [L] int64 on device
    - one launch inserts all draft layers; kv_scales [L] fp32 is required for fp8 and forbidden for bf16
    - inputs must be bf16; cache may be bf16, E4M3 or E5M2; E5M2 is rejected only on ROCm builds
  correctness:
    status: partial
    test_sources:
    - unit_test/test_concat_and_cache_mla_grouped.py
    tolerance: bf16 exact or cosine >= 0.9999 (test asserts cos_sim >= 0.9999)
    notes: Tests read, not run; the checked-in test is bf16-only despite the FP8 host path.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/runners/mcoplib_mxbenchmark_concat_and_cache_mla_grouped_runners.py; benchmark/config/concat_and_cache_mla_grouped.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Multi-layer draft cache insert; the per-layer scale is a single per-tensor fp32 value.
  evidence:
  - wiki
- id: cache-mcoplib-mla-rope-fused
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/cache_kernels_fused.cu
  code_sha256: 13842a8955906e119d2c5f43037ec51eb36c459bdc29b56eb6cd69aaa4e24dce
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp16
    - fp32
    - fp8-e4m3
    - fp8-e5m2
    shape_constraints:
    - positions [T] int64; q_pe [T, Hq, rot_dim]; k_pe [T, rot_dim]; kv_c [T, kv_lora_rank]
    - rope_cos_sin_cache [max_pos, rot_dim]; the host checks size(1)==rot_dim and the kernel indexes pos*rot_dim, so a 3-D [max_pos,2,rot_dim/2] tensor is rejected; rope_is_neox selects GPT-NeoX vs GPT-J pairing
    - kv_cache [B, block, kv_lora_rank+rot_dim]; a single fp32 kv_cache_quant_scale is required
    - q_pe and k_pe are modified in place; token count is slot_mapping.size(0) and must be <= q_pe.size(0)
  correctness:
    status: partial
    test_sources:
    - unit_test/test_concat_and_cache_mla_rope_fused.py
    tolerance: test-specific comparison against torch RoPE + concat_and_cache_mla
    notes: Tests read, not run. This is RoPE + insert, not an attention kernel.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Use when RoPE and MLA latent insert are fused; the cache contract after the call is the same [kv_c | k_pe] entry.
  evidence:
  - wiki
- id: cache-mcoplib-fused-rmsnorm-rope-quant-reshape
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/fused_rmsnorm_rope_quant_reshape_and_cache.cu
  code_sha256: a9b6842d708b709cc3d18e38f366e2ce4f19e58939fa2d7af9ef4d0e41fbb958
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp8-e4m3
    - int8
    shape_constraints:
    - packed_qkv bf16 [T, (Hq+2*Hkv)*128]; q/k norm weights fp32 [128]; cos/sin fp32 [max_pos, rope_dim]
    - k_cache [nb, Hkv, 128/8, block, 8]; v_cache [nb, Hkv, 128, block]; slot_mapping int64 [T], negative skipped
    - rope_dim 64 or 128; rope_offset 8-aligned and aligned to the shuffle-pair stride; qk_head_dim fixed at 128
    - kv_cache_dtype bf16|bfloat16|fp8|fp8_e4m3|float8|int8; quantized caches require fp32 k_scale/v_scale
  correctness:
    status: partial
    test_sources:
    - unit_test/test_op_fused_rmsnorm_rope_quant_reshape_and_cache.py
    tolerance: test compares against torch RMSNorm+RoPE+quant per dtype; header documents cosine/accuracy case matrix
    notes: Tests read, not run; the test header targets C600-U. K/V segments are float divided by scale; fp8 clamps to +/-448, int8 rounds to [-127,127].
  performance:
    status: unmeasured
    claims: []
    benchmark_source: test script doubles as a bandwidth benchmark; no stored result
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Fused pre-insert path (RMSNorm+RoPE+quant+scatter). It writes the standard vLLM K/V layout, not the MLA latent layout.
  evidence:
  - wiki
- id: cache-mcoplib-gather-dequant
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/cache_kernels.cu
  code_sha256: 878881f438fde0f358d27fdaaf3aa2adea7c81a3964cbb83088722c8d58716f6
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp16
    - fp32
    - fp8-e4m3
    - fp8-e5m2
    shape_constraints:
    - src_cache [num_blocks, block_size, entry]; dst [total_tokens, entry]; entry head_dim must be 320, 512 or 576
    - block_table [B, max_blocks] int32; cu_seq_lens [B+1] int32; optional seq_starts int32
    - token_to_seq is accepted but explicitly ignored by the host
    - dst dtype selects the decode type; kv_cache_dtype selects the source encoding
  correctness:
    status: partial
    test_sources:
    - unit_test/test_gather_and_maybe_dequant_cache.py
    tolerance: test compares against a per-token block_table gather; auto only
    notes: Tests read, not run. FP8/E5M2 dequant branches have no checked-in test.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/runners/mcoplib_mxbenchmark_gather_and_maybe_dequant_cache_runners.py; benchmark/config/gather_and_maybe_dequant_cache.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Paged-cache gather with optional dequant. The source dtype is not validated against kv_cache_dtype.
  evidence:
  - wiki
- id: cache-mcoplib-fp8-ds-upconvert
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/cache_kernels.cu
  code_sha256: 878881f438fde0f358d27fdaaf3aa2adea7c81a3964cbb83088722c8d58716f6
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp8-e4m3
    - fp8-e5m2
    shape_constraints:
    - src_cache [num_blocks, block_size, 656] uint8/E4M3/E5M2; dst [total_tokens, 576] bf16
    - row layout is 512 fp8 NoPE bytes + 16 scale bytes (4 fp32) + 128 RoPE bytes
    - block_table and workspace_starts must be int32 CUDA tensors; head_dim must be 576
    - optional host_cache must be pinned, contiguous uint8 rows matching src_cache.size(2), with int32 row maps
  correctness:
    status: partial
    test_sources:
    - unit_test/test_cp_gather_and_upconvert_fp8_kv_cache.py
    tolerance: test builds the 656-byte row explicitly and compares gather/upconvert against a torch reference
    notes: Tests read, not run. The kernel uses the four per-tile fp32 scales at byte 512 and copies the 128-byte RoPE tail.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/runners/mcoplib_mxbenchmark_cp_gather_and_upconvert_fp8_kv_cache_runners.py
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Reader for the 656-byte fp8_ds_mla cache. It is the counterpart of cache-mcoplib-mla-fp8-ds.
  evidence:
  - wiki
- id: cache-mcoplib-lmdeploy-reshape-new
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/lmdeploy/ops/cache_kernels.cu
  code_sha256: 0819ee3d4613586f69518a5993c1bd5c75a6b65f4ad86cbb8bb6e486c495333d
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp16
    - fp32
    shape_constraints:
    - key/value [T, H, D]; key_cache [B, H, D/x, block, x]
    - value_cache is written as [B, H, block, D] by the layout kernels, despite the host comment saying [B, H, D, block]
    - is_mla is inferred from key.size(-1) != value.size(-1); MLA mode skips the value store
    - 'auto-only: kv_scale and v_scale are accepted but never applied; v_scale is not passed to the kernel'
  correctness:
    status: unverified
    test_sources:
    - unit_test/test_reshape_and_cache_new.py
    tolerance: none; compare_ops only times the call and returns key_cache
    notes: The test does not compare against a reference. The fp16 default and shape list are exercised for timing only.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: test script reports mcoplib_time only
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: LMDeploy compatibility op. Its value layout and scale semantics differ from vLLM reshape_and_cache; do not substitute one for the other.
  evidence:
  - wiki
- id: cache-flashattn-kvcache-append
  contract: null
  repository: flashattn
  source_commit: 8f279843ce18cb5c1c9e695267e28060d0b6273c
  code_path: csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp
  code_sha256: a4b68ea4f58f450ae0ca69d28ade2a7558a56a97fac9b41cfcb916ac2bab3ce4
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - 'NHD only: unbounded [B, seqlen, H, D] or paged [num_blocks, page_block_size, H, D]; there is no HND parameter'
    - k/v supplied means append in place; only the split kernel appends; page_block_size must be a positive power of two on the TORCH path
    - q/cache dtype must be fp16 or bf16 and equal; an fp8 cache fails the dtype equality gate
    - head_size_og % 8 != 0 pads the whole cache, appends, then copies the full pool back
  correctness:
    status: unverified
    test_sources: []
    tolerance: no tests are tracked in this clone
    notes: The kvcache path is documented but not covered by a checked-in test. The docstring says page_block_size must be a multiple of 256; the TORCH check accepts any power of two; the CAPI check is commented out.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Append/write contract only; attention math belongs to kernel-flash-attention. No FP8 KV. A separate INT8-dequant API exists with int8 cache, fp16/bf16 scales, dequant_group==8, paged-only, head dim 128.
  evidence:
  - wiki
- id: cache-mcflashinfer-append-paged-kv
  contract: null
  repository: mcflashinfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: csrc/page.cu
  code_sha256: a80ff68a22da8853aaeac9d371ab1a63f3be924dca42340660d473a088260a99
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    - fp8-e4m3
    - fp8-e5m2
    shape_constraints:
    - NHD [max_num_pages, page_size, Hkv, D] or HND [max_num_pages, Hkv, page_size, D]; 5-D [pages, 2, ...] also accepted
    - 'CSR page table: kv_indices/kv_indptr/kv_last_page_len int32; page_size may be any positive integer'
    - the cache dtype selects the template and the append tensors are cast to it without a dtype equality check
    - k/v strides must match; positions are request-relative and are not range-checked against the request's pages
  correctness:
    status: partial
    test_sources:
    - src/test_batch_decode.cu
    - src/test_page.cu
    tolerance: 'append: isclose(atol=rtol=1e-3) for >99% of elements; decode: 1e-3/1e-3 for >90%. FP8 tests pass no scales (scale=1.0).'
    notes: C++ tests are not wired into a build target in this clone. Both E4M3 and E5M2 are instantiated for decode and append. HND and non-power-of-two page sizes are covered by the append test.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: README discourages JIT; no stored result
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Paged append writer for the FlashInfer AOT stack. The cache dtype drives the append cast, so an fp16 append into an FP8 cache is a silent byte reinterpretation. Missing FP8 scales default to 1.0.
  evidence:
  - wiki
- id: cache-tileops-paged-kv-write
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/attention/paged_cache_write.py
  code_sha256: 1f8817cb77bf6978c5297ee33d4608bfa83545095484bd3fa7994fdd9a5c2237
  backend: maca
  language: tilelang
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    - fp8-e4m3
    shape_constraints:
    - K/V [tokens, row_width]; page pools viewed by the write kernel as [physical_tokens, heads_kv*dim]
    - slot_mapping int64 [tokens], each entry a flat row page*page_size+offset; -1 skips the token
    - 'FP8 cache is E4M3 only: rows are divided by float32 k_scale/v_scale [1]; E5M2 is refused'
    - out-of-pool and duplicate slots and non-positive scales are the caller's obligation; the kernel does not check them
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_paged_kv_cache_write.py
    - workloads/attention/paged_cache_write.py
    tolerance: exact equality (rtol=0, atol=0) for written rows; -1 slots leave sentinel pools untouched
    notes: Tests read, not run. Op-level signature rejects FP8 cache without a scale and unsupported dtypes. The write op is separate from the read-only GQA paged kernel.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: TileLang paged write. E5M2 is not a supported cache dtype. The head-dim multiple-of-16 refusal belongs to the read-side PagedAttentionCall, not this write kernel.
  evidence:
  - wiki
claims:
- id: variant-cache-mcoplib-vllm-reshape
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-cache-mcoplib-vllm-reshape
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/cache_kernels.cu (sha256 878881f438fde0f3...)
  note: cache-mcoplib-vllm-reshape（contract=None）：mcoplib@39511c53f37e:op/vllm/cache_kernels.cu，sha256=878881f438fde0f3...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16', 'fp16', 'fp32', 'fp8-e4m3', 'int8']；形状约束：key/value [T, H, D]; key_cache [B, H, D/x, block, x]; value_cache standard [B, H, D, block] or interleaved [B, H, block/x, D, x]；fp8_e5m2 is accepted by the host string check but the convert branch narrows with Float8_e4m3fn; treat E5M2 as unsupported here；正确性=partial（Tests read, not run for this page. The test header targets C600-U. The E4M3/int8 reference reproduces the kernel's static absmax/qmax scale exactly. The interleaved V layout is covered; MetaX-MACA/vLLM-metax tests/kernel）；性能=unmeasured（不推断）；选择=supported（The vLLM-facing paged K/V writer. Use only when the K-cache x-packing and V layout match the consumer. E5M2 is dispatched but mis-encoded (see Rejection sites and silent failures).）。
- id: variant-cache-mcoplib-vllm-reshape-flash
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-cache-mcoplib-vllm-reshape
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/cache_kernels.cu (sha256 878881f438fde0f3...)
  note: cache-mcoplib-vllm-reshape-flash（contract=None）：mcoplib@39511c53f37e:op/vllm/cache_kernels.cu，sha256=878881f438fde0f3...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16', 'fp16', 'fp32', 'fp8-e4m3']；形状约束：key/value [T, H, D]; cache logical shape [B, block, H, D]; NHD is selected by head_stride==D, HND by a strided head；fp8_e5m2 is accepted by the host string check but the convert branch narrows with Float8_e4m3fn; treat E5M2 as unsupported here；正确性=partial（Tests read, not run. Coverage includes block sizes 8/16/32/64, head sizes 16..256, random/cross-block slots and the fp8 prefill tile tails. No E5M2 test.）；性能=unmeasured（不推断）；选择=supported（Stride-driven NHD/HND writer used by vLLM V1. The HND contract is a transposed view; presenting a physically HND-shaped tensor is silently misclassified.）。
- id: variant-cache-mcoplib-mla-concat
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-cache-mcoplib-vllm-reshape
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/cache_kernels.cu (sha256 878881f438fde0f3...)
  note: cache-mcoplib-mla-concat（contract=None）：mcoplib@39511c53f37e:op/vllm/cache_kernels.cu，sha256=878881f438fde0f3...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16', 'fp16', 'fp32', 'fp8-e4m3', 'fp8-e5m2']；形状约束：kv_c [T, kv_lora_rank], k_pe [T, pe_dim], kv_cache [B, block, kv_lora_rank+pe_dim]；each cache entry is [kv_c | k_pe]; slot_mapping int64 [T]; negative slots skipped；正确性=partial（Tests read, not run. Covers block_size 16/64, bf16/fp16/fp32 inputs, scale and skip_scale. The token count is slot_mapping.size(0).）；性能=unmeasured（不推断）；选择=supported（Standard MLA latent insert for DeepSeek-V2/V3-style caches. Not the 656-byte block-scaled format.）。
- id: variant-cache-mcoplib-mla-fp8-ds
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-cache-mcoplib-vllm-reshape
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/cache_kernels.cu (sha256 878881f438fde0f3...)
  note: 'cache-mcoplib-mla-fp8-ds（contract=None）：mcoplib@39511c53f37e:op/vllm/cache_kernels.cu，sha256=878881f438fde0f3...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''bf16'', ''fp16'', ''fp8-e4m3'']；形状约束：kv_lora_rank must be 512; pe_dim must be 64 or 0; kv_c/k_pe element size must be 2 bytes；kv_cache entry is exactly 656 bytes: [0,512) NoPE E4M3, [512,528) four fp32 per-128-tile scales, [528,656) 64 bf16 RoPE values；正确性=unverified（The writer is exercised indirectly by fused Kimi K3 insert kernels that claim bit-compatibility. pe_dim==0 zeroes the RoPE tail.）；性能=unmeasured（不推断）；选择=experimental（DeepSeek 656-byte block-scaled MLA cache. A plain concat_and_cache_mla call with kv_cache_dtype=''fp8_ds_mla'' selects this path; do not pair it with the plain [kv_c|k_pe] reader.）。'
- id: variant-cache-mcoplib-mla-concat-grouped
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-cache-mcoplib-vllm-reshape
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/cache_kernels.cu (sha256 878881f438fde0f3...)
  note: cache-mcoplib-mla-concat-grouped（contract=None）：mcoplib@39511c53f37e:op/vllm/cache_kernels.cu，sha256=878881f438fde0f3...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16', 'fp8-e4m3', 'fp8-e5m2']；形状约束：kv_c [L, T, kv_lora_rank]; k_pe [L, T, pe_dim]; slot_mapping [L, T] int64; kv_cache_ptrs [L] int64 on device；one launch inserts all draft layers; kv_scales [L] fp32 is required for fp8 and forbidden for bf16；正确性=partial（Tests read, not run; the checked-in test is bf16-only despite the FP8 host path.）；性能=unmeasured（不推断）；选择=supported（Multi-layer draft cache insert; the per-layer scale is a single per-tensor fp32 value.）。
- id: variant-cache-mcoplib-mla-rope-fused
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-cache-mcoplib-mla-rope-fused
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/cache_kernels_fused.cu (sha256 13842a8955906e11...)
  note: cache-mcoplib-mla-rope-fused（contract=None）：mcoplib@39511c53f37e:op/vllm/cache_kernels_fused.cu，sha256=13842a8955906e11...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16', 'fp16', 'fp32', 'fp8-e4m3', 'fp8-e5m2']；形状约束：positions [T] int64; q_pe [T, Hq, rot_dim]; k_pe [T, rot_dim]; kv_c [T, kv_lora_rank]；rope_cos_sin_cache [max_pos, rot_dim]; the host checks size(1)==rot_dim and the kernel indexes pos*rot_dim, so a 3-D [max_pos,2,rot_dim/2] tensor is rejected; rope_is_neox selects GPT-NeoX vs GPT-J pairing；正确性=partial（Tests read, not run. This is RoPE + insert, not an attention kernel.）；性能=unmeasured（不推断）；选择=supported（Use when RoPE and MLA latent insert are fused; the cache contract after the call is the same [kv_c | k_pe] entry.）。
- id: variant-cache-mcoplib-fused-rmsnorm-rope-quant-reshape
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-cache-mcoplib-fused-rmsnorm-rope-quant-reshape
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/fused_rmsnorm_rope_quant_reshape_and_cache.cu (sha256 a9b6842d708b709c...)
  note: cache-mcoplib-fused-rmsnorm-rope-quant-reshape（contract=None）：mcoplib@39511c53f37e:op/fused_rmsnorm_rope_quant_reshape_and_cache.cu，sha256=a9b6842d708b709c...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16', 'fp8-e4m3', 'int8']；形状约束：packed_qkv bf16 [T, (Hq+2*Hkv)*128]; q/k norm weights fp32 [128]; cos/sin fp32 [max_pos, rope_dim]；k_cache [nb, Hkv, 128/8, block, 8]; v_cache [nb, Hkv, 128, block]; slot_mapping int64 [T], negative skipped；正确性=partial（Tests read, not run; the test header targets C600-U. K/V segments are float divided by scale; fp8 clamps to +/-448, int8 rounds to [-127,127].）；性能=unmeasured（不推断）；选择=supported（Fused pre-insert path (RMSNorm+RoPE+quant+scatter). It writes the standard vLLM K/V layout, not the MLA latent layout.）。
- id: variant-cache-mcoplib-gather-dequant
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-cache-mcoplib-vllm-reshape
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/cache_kernels.cu (sha256 878881f438fde0f3...)
  note: cache-mcoplib-gather-dequant（contract=None）：mcoplib@39511c53f37e:op/vllm/cache_kernels.cu，sha256=878881f438fde0f3...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16', 'fp16', 'fp32', 'fp8-e4m3', 'fp8-e5m2']；形状约束：src_cache [num_blocks, block_size, entry]; dst [total_tokens, entry]; entry head_dim must be 320, 512 or 576；block_table [B, max_blocks] int32; cu_seq_lens [B+1] int32; optional seq_starts int32；正确性=partial（Tests read, not run. FP8/E5M2 dequant branches have no checked-in test.）；性能=unmeasured（不推断）；选择=supported（Paged-cache gather with optional dequant. The source dtype is not validated against kv_cache_dtype.）。
- id: variant-cache-mcoplib-fp8-ds-upconvert
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-cache-mcoplib-vllm-reshape
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/cache_kernels.cu (sha256 878881f438fde0f3...)
  note: cache-mcoplib-fp8-ds-upconvert（contract=None）：mcoplib@39511c53f37e:op/vllm/cache_kernels.cu，sha256=878881f438fde0f3...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16', 'fp8-e4m3', 'fp8-e5m2']；形状约束：src_cache [num_blocks, block_size, 656] uint8/E4M3/E5M2; dst [total_tokens, 576] bf16；row layout is 512 fp8 NoPE bytes + 16 scale bytes (4 fp32) + 128 RoPE bytes；正确性=partial（Tests read, not run. The kernel uses the four per-tile fp32 scales at byte 512 and copies the 128-byte RoPE tail.）；性能=unmeasured（不推断）；选择=supported（Reader for the 656-byte fp8_ds_mla cache. It is the counterpart of cache-mcoplib-mla-fp8-ds.）。
- id: variant-cache-mcoplib-lmdeploy-reshape-new
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-cache-mcoplib-lmdeploy-reshape-new
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/lmdeploy/ops/cache_kernels.cu (sha256 0819ee3d4613586f...)
  note: cache-mcoplib-lmdeploy-reshape-new（contract=None）：mcoplib@39511c53f37e:op/lmdeploy/ops/cache_kernels.cu，sha256=0819ee3d4613586f...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16', 'fp16', 'fp32']；形状约束：key/value [T, H, D]; key_cache [B, H, D/x, block, x]；value_cache is written as [B, H, block, D] by the layout kernels, despite the host comment saying [B, H, D, block]；正确性=unverified（The test does not compare against a reference. The fp16 default and shape list are exercised for timing only.）；性能=unmeasured（不推断）；选择=experimental（LMDeploy compatibility op. Its value layout and scale semantics differ from vLLM reshape_and_cache; do not substitute one for the other.）。
- id: variant-cache-flashattn-kvcache-append
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/kv-cache.md#L717-L740
  note: 'cache-flashattn-kvcache-append（contract=None）：flashattn@8f279843ce18:csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp，sha256=a4b68ea4f58f450a...。本地缺该 repository/commit 的固定源码，仅凭旧 Wiki 固定来源记录，未离线复核源码。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'']；形状约束：NHD only: unbounded [B, seqlen, H, D] or paged [num_blocks, page_block_size, H, D]; there is no HND parameter；k/v supplied means append in place; only the split kernel appends; page_block_size must be a positive power of two on the TORCH path；正确性=unverified（The kvcache path is documented but not covered by a checked-in test. The docstring says page_block_size must be a multiple of 256; the TORCH check accepts any power of two; the CAPI check is commented out.）；性能=unmeasured（不推断）；选择=experimental（Append/write contract only; attention math belongs to kernel-flash-attention. No FP8 KV. A separate INT8-dequant API exists with int8 cache, fp16/bf16 scales, dequant_group==8, pag）。'
- id: variant-cache-mcflashinfer-append-paged-kv
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-cache-mcflashinfer-append-paged-kv
  locator: mcflashinfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006:csrc/page.cu (sha256 a80ff68a22da8853...)
  note: 'cache-mcflashinfer-append-paged-kv（contract=None）：mcflashinfer@4d23f89fab84:csrc/page.cu，sha256=a80ff68a22da8853...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'', ''fp8-e4m3'', ''fp8-e5m2'']；形状约束：NHD [max_num_pages, page_size, Hkv, D] or HND [max_num_pages, Hkv, page_size, D]; 5-D [pages, 2, ...] also accepted；CSR page table: kv_indices/kv_indptr/kv_last_page_len int32; page_size may be any positive integer；正确性=partial（C++ tests are not wired into a build target in this clone. Both E4M3 and E5M2 are instantiated for decode and append. HND and non-power-of-two page sizes are covered by the append test.）；性能=unmeasured（不推断）；选择=supported（Paged append writer for the FlashInfer AOT stack. The cache dtype drives the append cast, so an fp16 append into an FP8 cache is a silent byte reinterpretation. Missing FP8 scales ）。'
- id: variant-cache-tileops-paged-kv-write
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-cache-tileops-paged-kv-write
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/attention/paged_cache_write.py (sha256 1f8817cb77bf6978...)
  note: cache-tileops-paged-kv-write（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/attention/paged_cache_write.py，sha256=1f8817cb77bf6978...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp8-e4m3']；形状约束：K/V [tokens, row_width]; page pools viewed by the write kernel as [physical_tokens, heads_kv*dim]；slot_mapping int64 [tokens], each entry a flat row page*page_size+offset; -1 skips the token；正确性=partial（Tests read, not run. Op-level signature rejects FP8 cache without a scale and unsupported dtypes. The write op is separate from the read-only GQA paged kernel.）；性能=unmeasured（不推断）；选择=supported（TileLang paged write. E5M2 is not a supported cache dtype. The head-dim multiple-of-16 refusal belongs to the read-side PagedAttentionCall, not this write kernel.）。
- id: local-variant-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - local-cache-mcoplib-vllm-reshape
  - local-cache-mcoplib-mla-rope-fused
  - local-cache-mcoplib-fused-rmsnorm-rope-quant-reshape
  - local-cache-mcoplib-lmdeploy-reshape-new
  - local-cache-mcflashinfer-append-paged-kv
  - local-cache-tileops-paged-kv-write
  - wiki
  locator: frontmatter variants + kernel-* snapshots
  note: 本地 git show 在固定 commit 校验 12/13 个变体文件存在且 code_sha256 与声明一致；1 个变体本地不可用（仅旧 Wiki 记录）：cache-flashattn-kvcache-append(flashattn@8f279843)。此核对只证明源码文件身份，不代表硬件支持、数值正确性或性能；无 preferred。
- id: kvcache-layout-contracts
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - repo-mcoplib-kv-cache-contract
  - repo-flashattn-kvcache-contract
  - repo-mcflashinfer-paged-kv-contract
  - repo-tileops-paged-kv-contract
  locator: wiki/kernels/kv-cache.md#L548-L601
  note: layout 家族不可互换：vLLM NHD/HND（HND 为 stride 视图）、MLA [kv_c|k_pe]、656B fp8_ds_mla（512 NoPE E4M3+4 fp32 scales+128B RoPE）、grouped draft concat、RoPE-fused 与 RMSNorm+RoPE+quant；fused 写标准 K/V layout 而非 MLA latent。
- id: kvcache-silent-failures
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-cache-mcoplib-vllm-reshape
  - local-cache-mcflashinfer-append-paged-kv
  locator: wiki/kernels/kv-cache.md#L459-L524
  note: HND 物理 shape 可能被 stride 规则静默误分类；E5M2 host 接受但 convert 按 E4M3 窄化；fp8_ds 656B 写入不能配 plain concat reader；gather-dequant 不校验源 dtype；flashattn append 仅 NHD 且 docstring/检查对 page_block_size 冲突；TileOPs write 仅 E4M3。
- id: kvcache-boundary
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - sdk-maca-3-8-2-6
  locator: wiki/kernels/kv-cache.md#L602-L631
  note: 13 变体 correctness partial/unverified、performance unmeasured；测试多读而未运行（部分 C600-U）；flashattn pin 本地缺失；C550/C600 未测；无 preferred。
---
# KV-cache write, reshape and FP8 layout on MACA

## 核心结论

- KV-cache 涉及多个不同 layout 家族：vLLM NHD/HND K/V reshape（K 带 x-packing、V 标准或 interleaved）、MLA `[kv_c|k_pe]` latent concat、DeepSeek 656-byte `fp8_ds_mla` block-scaled layout（512 NoPE E4M3 + 16 scale bytes(4 fp32) + 128 RoPE bytes）、grouped draft-layer concat、RoPE-fused insert、RMSNorm+RoPE+quant+reshape 融合与 paged gather/dequant。
- layout/scale 陷阱：vLLM HND 是 stride 驱动视图，物理 HND-shaped tensor 可能被静默误分类；E5M2 被 host string 检查接受但 convert 分支用 Float8_e4m3fn 窄化导致错编码；`kv_cache_dtype="fp8_ds_mla"` 选择 656B 写入路径，不能配普通 [kv_c|k_pe] reader；gather-dequant 不校验源 dtype 与 kv_cache_dtype。
- fused RMSNorm+RoPE+quant+reshape 写标准 vLLM K/V layout 而非 MLA latent layout；fp8 夹到 ±448、int8 取整 [-127,127]；测试头目标为 C600-U，本卡未运行。
- flashattn append 仅 NHD（无 HND 参数），只有 split kernel 会 append；page_block_size docstring 要求 256 倍数但 TORCH 检查只收任意 2 的幂，CAPI 检查被注释；INT8-dequant API 独立于 FP8 KV。
- TileOPs paged write FP8 cache 仅 E4M3，slot_mapping 为 flat row index（-1 skip），与 read-side GQA 的 head-dim 16 倍数拒绝是不同 op。

## 适用条件与反例

- 调用前必须核对四种 layout 契约（NHD/HND、MLA concat、656B fp8_ds、fused standard K/V）；错配 reader/writer 或认为 HND 由 shape 而非 stride 决定会产生静默错数据。
- KV dtype 与 conversion：E5M2 在 vLLM reshape/MLA 路径 host 接受但 kernel 按 E4M3 窄化（错编码）；flashattn append 不支持 FP8；TileOPs write 仅 E4M3。
- skip_scale、scale 轴、negative slot mapping、block_size/page_size 对齐、head_dim 支持集合均按变体差异核对；cache 未初始化/部分 slot 未写不能读。
- 正确性多为 partial/unverified 且测试读而未运行/部分目标为 C600-U；无性能数据，不给 preferred。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 本地 git show 核对 mcoplib 39511c53（多个 cache kernels 文件）、McFlashInfer 4d23f89f、TileOPs 91622187 的变体文件存在且 sha256 一致；flashattn 8f279843 变体本地缺 pin，仅旧 Wiki 记录。
- 旧 Wiki `wiki/kernels/kv-cache.md` 与 `sources/repos/mcoplib/kv-cache-contract.md`、flashmla/mcflashinfer/tileops/flashattn 的 kv-cache-contract 记录精确拒绝点与 silent-failure（2026-11-30）；本仓未运行。
- manifest 中 mctlass layout/transform 部分与 cache 无关；cache kernels 均为本地 repo 源码证据。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/kv-cache.md#L1-L783)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：flashattn `8f279843` 与 flashmla `b246af19` 本地缺 pin（kv-cache 变体含 flashattn）；其余本地变体只核哈希未运行；所有 13 个变体 correctness partial/unverified、performance unmeasured；fp8_ds/656B 与 E5M2 路径无 C500/C550 实测；C550/C600 未验证（部分测试 C600-U）；无 preferred。

## 详细技术参考（固定旧 Wiki 快照）

This page covers the **producer side** of the KV cache: how a new token's K/V or
MLA latent is written into a paged cache, how the entry is laid out, how FP8
quantization/dequantization is applied, and which mistakes fail silently. It
also records the exact gates consumers impose on that cache. It does not
re-derive paged attention math; consumers are linked at the end.

## Cache contract

For a token `t` with `slot = slot_mapping[t]`:

```text
if slot < 0: skip the token (padding); the cache entry is left untouched
block = slot // block_size
offset = slot % block_size
key_cache[block, h, d/x, offset, d%x] = Q(K[t, h, d])
value_cache[block, h, d, offset]      = Q(V[t, h, d])   # standard
value_cache[block, h, offset/x, d, offset%x] = Q(V[t,h,d])  # interleaved
```

`Q(.)` is the cache-dtype conversion:

| `kv_cache_dtype` | Stored type | Conversion | Empty-slot behavior |
|---|---|---|---|
| `auto` / `float16` / `bfloat16` | same as input | identity | untouched |
| `fp8` / `fp8_e4m3` | `uint8` | `clamp(x * (1/scale), +/-448)` -> E4M3 RNE | untouched |
| `fp8_e5m2` | `uint8` | intended E5M2; **mcoplib reshape encodes E4M3** | untouched |
| `int8` | `int8` | `round(x * (1/scale))`, clamp `[-127,127]` | untouched |

`scale` is a **static per-tensor divisor** supplied by the host
(`scale = absmax/qmax`). The paged entry has nowhere to store per-token scales.
The one exception is the 656-byte `fp8_ds_mla` format, which stores four
per-128-element power-of-two scales in the entry itself.

The minimal correct call for the vLLM writer. This is a derived usage example
from the nine-argument binding at `op/vllm/torch_bindings.cpp:785-792` at
`39511c53`; it is not a benchmark and does not prove a numerical result.

```python
import torch, mcoplib._C

T, H, D, block, nb, x = 128, 8, 128, 16, 1024, 8   # x=8 for 2-byte KV
key = torch.randn(T, H, D, dtype=torch.bfloat16, device="cuda")
value = torch.randn_like(key)                       # must match key.dtype
key_cache = torch.zeros(nb, H, D // x, block, x, dtype=torch.bfloat16, device="cuda")
value_cache = torch.zeros(nb, H, D, block, dtype=torch.bfloat16, device="cuda")
slot = torch.arange(T, dtype=torch.int64, device="cuda")
k_scale = torch.tensor(1.0, dtype=torch.float32, device="cuda")
v_scale = torch.tensor(1.0, dtype=torch.float32, device="cuda")

assert key.dtype == value.dtype and key.shape == value.shape
assert D % x == 0 and key_cache.shape[4] == x
torch.ops._C_cache_ops.reshape_and_cache(
    key, value, key_cache, value_cache, slot, "auto", k_scale, v_scale, False)
```

### Pre-flight checks

Before trusting a written cache:

1. Canonicalize the dtype string. `fp8` and `fp8_e4m3` are E4M3; an
   `fp8_e5m2` request on the mcoplib reshape path does not produce E5M2.
2. Assert `key.dtype() == value.dtype()`, `key.shape == value.shape`, and
   `slot_mapping.dtype == int64`.
3. Assert `D % x == 0`, and use `x == 8` for the vectorized 2-byte path.
4. Match the V layout to the consumer: standard, interleaved, or HND-via-view.
5. Remember that a negative slot leaves stale data; zero or invalidate the
   block if the consumer assumes zeros.
6. Validate by decoding one slot with an independent E4M3/E5M2 table, not with
   `convert_fp8` and not with the broken `__maca_cvt_fp8*` intrinsics.
7. For MLA, check whether the consumer expects the plain
   `[kv_c | k_pe]` entry or the 656-byte block-scaled entry.

## Layout families

There are four different cache layouts in mcoplib alone. The op name does not
identify the layout; check the host's index arithmetic.

| Op | K cache | V cache | Token axis |
|---|---|---|---|
| `reshape_and_cache` | `[B,H,D/x,block,x]` | standard `[B,H,D,block]` or interleaved `[B,H,block/x,D,x]` | `slot_mapping.size(0)` |
| `reshape_and_cache_flash` | `[B,block,H,D]` NHD, or HND via strides | same as K | `slot_mapping.size(0)` |
| `concat_and_cache_mla` | one latent entry (`kv_c` then `k_pe`) per slot | shared with K | `slot_mapping.size(0)` |
| `reshape_and_cache_new` (LMDeploy) | `[B,H,D/x,block,x]` | `[B,H,block,D]` per code | `key.size(0)` |

**HND is a view, not a tensor shape.** `reshape_and_cache_flash` decides the
layout from `key_cache.stride(2) == head_size`. A physical HND tensor
`[B,H,block,D]` has `stride(2)=D` and is misclassified as NHD. vLLM passes
`kv_cache.transpose(1, 2)` (logical `[B,block,H,D]`, HND strides). Reproduce
that view; do not pass the physical layout directly.

**`x` is a layout parameter, not a dtype constant.** The manual example uses
`x=16`; the fast path requires `x=8` for bf16/fp16 (16 bytes). Any other
divisor takes the scalar path. If `x` does not divide the head size, the host
computes `h_block_count = D/x` and silently leaves the tail columns unwritten.

## Cross-repo writer and consumer contracts

| Repo | Cache role | FP8 KV | Layout |
|---|---|---|---|
| mcoplib | writer + dequant reader | E4M3; E5M2 only on concat/grouped (reshape mis-encodes it); int8 | vLLM packed, NHD/HND view, MLA latent |
| flashattn | append writer + reader | none | NHD only, unbounded or paged |
| FlashMLA | read-only | rejected loudly | single 576-wide pool, V in first 512 |
| McFlashInfer | append writer + reader | E4M3 and E5M2 | NHD/HND, CSR page table |
| TileOPs | paged writer + reader | E4M3 only | NHD pool `[NP,PS,Hkv,D]`, flat slot write |

### Exact rejection sites

| Repo / path:line | Exact check | Effect |
|---|---|---|
| FlashMLA `csrc/flash_api/flash_api.cpp:70` | `TORCH_CHECK(false, "Sparse fp8 MLA is not supported.");` | sparse + fp8 aborts |
| FlashMLA `csrc/flash_api/flash_api.cpp:85` | `TORCH_CHECK(!is_fp8_kvcache, "FP8 KV Cache is not supported.");` | dense fp8 aborts |
| FlashMLA `csrc/flash_api/flash_api.cpp:122` | `TORCH_CHECK(!is_fp8_kvcache, "flash mla with kvcache api not support fp8 now");` | kvcache API aborts |
| FlashMLA `csrc/flash_api/flash_api.cpp:121` | `TORCH_CHECK(kcache.dtype() == q_dtype, "query and key must have the same dtype");` | fp8 cannot bypass the flag |
| flashattn `csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp:39-40` | `kcache.dtype() == q_dtype`, q fp16/bf16 | no fp8 cache exists in the repo |
| flashattn `.../flash_api_fwd_kvcache.cpp:74` | `"Paged KV cache block size must be a power of 2!"` | page size power of two (TORCH path) |
| flashattn `.../flash_api_fwd_kvcache.cpp:222,247` | rotary requires `k_`; head dim must be 64 or 128 | rotary with cache-only input, or any other head dim, aborts |
| TileOPs `src/tileops/_kernels/attention/gqa/paged.py:915-924` | cache dtype must be output dtype or `float8_e4m3fn` | E5M2 refused |

Three different page-size rules coexist in flashattn: docs say a multiple of
256 (`flash_attn_interface.py:1589`), the TORCH path enforces a power of two
(`flash_api_fwd_kvcache.cpp:74`), and the CAPI's `% 8 or ==1` check is commented
out (`csrc/capi/src/flash_set_fwd_kvcache_parameter.cpp:68`). McFlashInfer and
TileOPs accept any positive page size.

### Cross-repo silent-failure sites

| # | Site | What happens |
|---|---|---|
| 15 | flashattn append capacity (`flash_api_fwd_kvcache.cpp:172`) | Only `seqlen_q <= seqlen_k` is checked; `seqlen_k_cache + seqlen_knew` against the allocated length is not. |
| 16 | flashattn duplicate `cache_batch_idx` (`flash_attn_interface.py:1601-1603`) | Documented as "might come from any of the duplicate indices"; not rejected. |
| 17 | flashattn whole-pool copy (`flash_api_fwd_kvcache.cpp:284-291`) | `head_size % 8 != 0` pads the whole cache, appends, then copies the pool back. |
| 18 | McFlashInfer append dtype (`csrc/page.cu:90-103`) | Template dtype comes from the cache; `append_key`/`append_value` are cast without a dtype check. fp16 into FP8 silently reinterprets bytes. |
| 19 | McFlashInfer positions/pages (`include/flashinfer/page.cuh:275-282`) | `page_iter = indptr[b] + pos/page_size`; positions, page indices and `last_page_len` are not range-checked. |
| 20 | McFlashInfer `v_cache` dtype (`flashinfer/decode.py:1101-1103`) | Run checks q and k_cache only; C++ casts V to the K template dtype. |
| 21 | McFlashInfer FP8 scales (`flashinfer/decode.py:1117-1120,1206-1207`) | Missing `k_scale`/`v_scale` means no multiplication, i.e. an implicit 1.0. |
| 22 | TileOPs write slots/scales (`call_spec.py:994-1013`) | Out-of-pool or duplicate slots and non-positive scales are explicitly the caller's obligation. |
| 23 | TileOPs read block table (`gqa/paged.py:156,167`) | Table entries are used raw; the kernel has no bounds guard. |
| 24 | flashattn C600/xcore1500 append+rotary never loads Q (not C500/C550; both build xcore1000, where the Q branch is active) (`fwd_kernel/xcore1500/flash_fwd_split_kernel_k64_xcore1500.h:338-370,1009-1041`) | With `Append_KV` and nonzero `rotary_dim`, the Q copy/rotary branch is entirely commented out while K-new rotary is active (`:294-317`), so hdim64/128 append+rotary (API gate `flash_api_fwd_kvcache.cpp:222,247`) runs on uninitialized Q. Dispatch routes hdim64/128 to Xcore1500 (`flash_fwd_dispatch_template.h:134-146,190-207`). The k32 file also has K and Q rotary commented (`:300-318,368-378`), but rotary is API-gated to hdim64/128; xcore1000 counterparts are active (e.g. `fwd_kernel/xcore1000/flash_fwd_split_kernel_k64.h:286,294,351,356`). Source-verified, runtime unverified. |
| 25 | flashattn paged/append forced split with `num_splits=0` (`flash_api_fwd_kvcache.cpp:281-282,588`; `flash_fwd_split_launch_template.h:32`) | The split kernel is forced for append/paged, but no wired TORCH-path code normalizes 0 (Python default 0; the dequant host ignores its argument via `flash_api/flash_parameter_utils.cpp:40`); the heuristic helpers are definition-only (`flash_api/flash_splitkv.cpp:121-183`) and the C API handles `<1` separately (`capi/src/flash_parameter_utils.cpp:317-320`; `capi/src/flash_set_fwd_kvcache_parameter.cpp:186`); the grid helper returns a zero extent (`flash_performance_mode.cpp:169-214`). See `kernel-paged-attention`. Source-read, MACA zero-grid behavior (launch error, no-op, or one block) unverified. |

Rows 24-25 are source-read at flashattn pin
`8f279843ce18cb5c1c9e695267e28060d0b6273c`; neither was run. Row 24 is
C600/xcore1500 scope, not C500/C550: xcore1500 is the source-reported C600
target and C500/C550 use the xcore1000 device image (CMake maps C550 there;
setup.py does not recognize C550)
([`hw-compiler-targets`](../../../metax/hardware/guides/compiler-targets.md)). Generator and
dispatch context for that repo is on
[`kernel-flash-attention`](flash-attention.md#maca-implementation).

## FP8 KV quantization and dequantization

The FP8 direction used by the writers is bf16/fp16 -> E4M3 (or int8) with a
host-computed per-tensor scale. On MACA the conversion builtins are
`__builtin_mxc_cvt_pk4_f32tof8` (4 floats -> 4 E4M3 bytes) in the vector paths,
and `c10::Float8_e4m3fn` in the scalar path.

Three dequantization facts matter:

1. **The hardware fp8->half fallback is broken on this backend.**
   `__maca_cvt_fp8_to_halfraw` / `__maca_cvt_fp8x2_to_halfraw2` under
   `__MACA_ARCH__ >= 890` feed the raw byte into `__float2half` and return inf
   for every normal code. This is asserted independently in
   `quant_utils.cuh`, `test_concat_and_cache_mla.py`, and
   `fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu`. mcoplib's
   `quant_utils.cuh` therefore decodes FP8 in software (`fp8_to_float`). New
   dequant code that calls the intrinsic directly is broken on C500/C550.
2. **`convert_fp8` is test-only and must not be used as the reference for
   correctness.** Its own unit test avoids it for fp8 readback and builds a
   256-entry E4M3 decode table instead.
3. **E5M2 is a different encoding, not an alias.** E5M2 has 5 exponent bits and
   a +/-57344 range; E4M3 has 4 exponent bits and +/-448. Any code path that
   saturates to 448 cannot be E5M2.

The 656-byte MLA variant is the only per-block-scaled cache:
`[0,512)` NoPE E4M3, `[512,528)` four fp32 scales (one per 128 elements),
`[528,656)` 64 bf16 RoPE values. Its writer computes each tile scale as
`2**ceil(log2(max(absmax/448, 1e-4)))`, and its reader multiplies each 128-wide
chunk by the corresponding scale.

## Rejection sites and silent failures

See `pattern-cache-layout-mismatch` for the write→read round-trip checks and
`pattern-silent-wrong-answer` for the E5M2/HND cases.

| # | Symptom | Exact site | What happens |
|---|---|---|---|
| 1 | `fp8_e5m2` cache decodes to garbage | `op/vllm/cache_kernels.cu:292` (`CopyWithScaleOp`) | The else branch is hardcoded `c10::Float8_e4m3fn(f).x`; both reshape kernels instantiate `kFp8E5M2`, so E5M2 requests store E4M3 bytes (static template inference; no runtime test). |
| 2 | Negative slots keep stale data | `cache_kernels.cu:445,505,523,541,596,672,713,801,856` | Every writer returns/skips on `slot < 0`. That is correct for padding, but a caller that reuses a block without zeroing sees the previous token. |
| 3 | K-cache tail columns never written | `cache_kernels.cu:1230-1240` | `h_block_count = head_size/x` truncates; there is no `head_size % x == 0` check. |
| 4 | Non-contiguous V cache writes wrong addresses | `cache_kernels.cu:1223-1295` | The V offset is computed from sizes, not strides. The interleaved flag is the only layout selector. |
| 5 | HND cache is misread as NHD | `cache_kernels.cu:613-659` | Layout is inferred from `stride(2) == head_size`; a physically HND-shaped tensor has that stride. |
| 6 | K and V caches with different strides | `cache_kernels.cu:1353` | Only `stride(0)` equality is checked; the kernel uses K strides for both destinations. |
| 7 | `key.dtype() != value.dtype()` | all vLLM hosts | Dispatch is on `key.dtype()` and both pointers are reinterpreted; no equality check. |
| 8 | `skip_scale` double- or under-scales | `cache_kernels.cu:724-731` | `skip_scale=true` ignores the scale tensor and converts with 1.0. The scale must still be passed. |
| 9 | `kv_c` shorter than `slot_mapping` | `cache_kernels.cu:1449-1481` | Token count comes from `slot_mapping`; there is no `kv_c.size(0) >= T` check, unlike the RoPE-fused host. |
| 10 | `gather_and_maybe_dequant_cache` ignores a caller-supplied mapping | `cache_kernels.cu:1911` | `(void)token_to_seq;` — the tensor is accepted and discarded. |
| 11 | Source dtype does not match `kv_cache_dtype` | `cache_kernels.cu:1898-1968` | The dispatch reinterprets the source by the requested dtype; a bf16 source with `"fp8"` is read as FP8 bytes. |
| 12 | `reshape_and_cache_new` scales are ignored | `op/lmdeploy/ops/cache_kernels.cu:339-386` | `kv_scale`/`v_scale` are accepted; neither is applied, and `v_scale` is not passed to the kernel. |
| 13 | LMDeploy value cache uses the wrong axis | `op/lmdeploy/ops/cache_kernels.cu:201-302` | Code writes `[B,H,block,D]`; the host comment and manual say `[B,H,D,block]`. |
| 14 | 656-byte cache read with the wrong dtype | `cache_kernels.cu:1455-1465` | The writer checks the byte size via `656/itemsize`, not that the cache dtype is a byte type; the reader requires uint8/E4M3/E5M2. |

## C550 and C600 scope

The operator manual declares `reshape_and_cache`,
`reshape_and_cache_flash`, `concat_and_cache_mla`, `convert_fp8` and
`gather_and_maybe_dequant_cache` as Metax C500/C550. The writers are generic
CUDA (or TileLang) with no C500- or C550-specific branch, so C550 is
**family-inherited** (same XCORE 1.0 family), not measured. The cross-repo
writers (flashattn, McFlashInfer, TileOPs) are in the same position: no
C550-specific code and no C550 run. No C550 host run exists in this corpus.

Two cautions:

- The C550 profile records that **FP8 support is not listed** and that a
  DeepSeek-V4.1 sparse-SWA FP8 KV path was rejected by a kernel. Do not extend
  that rejection to the E4M3 write path, and do not claim C550 FP8 KV
  correctness from a successful write.
- Benchmark configs for these ops list `MetaX C500`, `MetaX C600-UL` and
  `Metax C600-U`; C550 is absent. The C600-U optimization guide's
  reshape/cache bandwidth numbers are C600-U case studies, not C500/C550
  claims.

**Write-side vs read-side carve-out.** The structured `chips: [c500, c550]`
and FP8 dtypes on the write variants are family-inherited: C550 runs the same
generic write code, and an E4M3 write does not establish a read-side claim. The
read side (`kernel-paged-attention`) hard-excludes C550 FP8 KV. Do not combine
the two metadata sets into a "C550 FP8 KV is supported" recommendation.

C600U is adjacent xcore-2.0 scope and does not transfer. Files such as
`op/store_kv.cu` and `gather_and_upconvert_fp8_token` have C600-U or ROCm
branches; do not read them as C550 evidence.

## Correctness and performance

No variant on this page has a stored run on C500 or C550. The checked-in tests
are extensive but were read, not executed:

- `test_op_vllm_reshape_and_cache.py`: bf16/int8/E4M3, both V layouts, cosine
  gates. Header targets C600-U.
- `test_reshape_and_cache_flash.py`: auto material plus a byte-exact BF16->E4M3
  192-wide prefill test. No E5M2.
- `test_concat_and_cache_mla.py`: auto and E4M3, `skip_scale` both values,
  block sizes 16/64.
- `test_concat_and_cache_mla_grouped.py`: bf16 only, cosine 0.9999.
- `test_gather_and_maybe_dequant_cache.py`: auto only, head_dim 576.
- `test_cp_gather_and_upconvert_fp8_kv_cache.py`: constructs the 656-byte row
  and checks the reader.
- `test_reshape_and_cache_new.py`: times the LMDeploy op, no accuracy check.

Cross-repo: McFlashInfer `src/test_batch_decode.cu` and `src/test_page.cu`
cover E4M3/E5M2, HND and odd page sizes, but are not wired into a build target.
TileOPs `tests/ops/test_paged_kv_cache_write.py` asserts exact equality for
written rows and untouched `-1` slots. flashattn tracks no tests in this clone.

FP8 E5M2 has **no** mcoplib write test anywhere. The only E5M2 coverage is
consumer-side (McFlashInfer decode and append, backed by C++ tests); those
consumers need a correctly encoded E5M2 cache, which the mcoplib reshape writer
does not produce. Use McFlashInfer's append path or fix the mcoplib encoder
before pairing an E5M2 cache with a paged reader.

No benchmark result is stored. Benchmark runners and JSON configs exist for
reshape, reshape-flash, concat-MLA, grouped concat and gather; the C600-U guide
numbers are not reproduced here.

## Variant selection

There is no preferred variant: none has both a passing C500/C550 correctness
run and a C500/C550 benchmark.

1. **vLLM paged K/V, standard layout**: `cache-mcoplib-vllm-reshape`.
2. **vLLM NHD, or HND passed as a transposed view**:
   `cache-mcoplib-vllm-reshape-flash`.
3. **MLA latent cache, plain `[kv_c | k_pe]`**: `cache-mcoplib-mla-concat`.
4. **MLA latent cache, 656-byte block-scaled FP8**: writer
   `cache-mcoplib-mla-fp8-ds`, reader `cache-mcoplib-fp8-ds-upconvert`.
5. **Multi-layer draft cache insert**: `cache-mcoplib-mla-concat-grouped`.
6. **RoPE fused with the MLA insert**: `cache-mcoplib-mla-rope-fused`.
7. **RMSNorm+RoPE+quant+scatter in one pass**:
   `cache-mcoplib-fused-rmsnorm-rope-quant-reshape`.
8. **Cache -> contiguous workspace, optional dequant**:
   `cache-mcoplib-gather-dequant`.
9. **LMDeploy compatibility only**: `cache-mcoplib-lmdeploy-reshape-new`;
   verify its value layout and ignored scales before use.
10. **FlashAttention kvcache append (no FP8)**: `cache-flashattn-kvcache-append`,
   experimental because the clone has no tests.
11. **FlashInfer paged append (E4M3/E5M2)**: `cache-mcflashinfer-append-paged-kv`.
12. **TileLang paged write (E4M3 only)**: `cache-tileops-paged-kv-write`.

## Consumers (contract only)

These pages own the attention math; this section records only what each
consumer requires of the cache:

- [`kernel-paged-attention`](paged-attention.md) — vLLM
  `paged_attention_v1/v2` read the `[B,H,D/x,block,x]` K cache and
  `[B,H,D,block]` V cache that `reshape_and_cache` produces; McFlashInfer and
  TileOPs have their own paged contracts (CSR page table and flat block table,
  respectively).
- [`kernel-flashmla`](flashmla.md) — MLA decode reads a single 576-wide paged
  pool `(num_blocks, page_block_size, Hkv, 576)`; V is the first 512 lanes. FP8
  KV is rejected by three explicit checks and a dtype-equality gate. See the
  page for the dense/sparse kernel selection.
- [`kernel-flash-attention`](flash-attention.md) — `flash_attn_with_kvcache`
  **appends in place** when k/v are supplied. The cache is NHD only, fp16/bf16
  only, and has no FP8 path; an INT8-dequant API exists separately (int8 cache,
  fp16/bf16 scales, dequant group 8, paged, head dim 128). See the page for the
  attention math.
- [`kernel-quantization`](quantization.md) — the scale conventions and
  per-token/block FP8 quantizers that feed these caches.

## Sources

- `repo-mcoplib-kv-cache-contract` — line-anchored source and test evidence at
  `39511c53`.
- `repo-mcoplib-readme` — pinned repository and runtime-wheel caveat.
- `doc-mcoplib-operator-manual` — operator pages 077-081 (`reshape_and_cache`,
  `reshape_and_cache_flash`, `concat_and_cache_mla`, `convert_fp8`,
  `gather_and_maybe_dequant_cache`) and 094 (LMDeploy
  `reshape_and_cache_new`).
- `doc-metax-c550-profile` — C550 FP8-not-listed and FP8 KV rejection note.
- `doc-metax-c550-product-summary` — C550 same-XCORE-1.0 family rule.
- `repo-flashmla-readme`, `repo-flashmla-kernel-traits`,
  `repo-flashmla-kv-cache-contract` — MLA cache contract and FP8 rejection.
- `repo-mcflashinfer-readme`, `repo-mcflashinfer-paged-kv-contract` — paged
  append, CSR table, E4M3/E5M2 support.
- `repo-tileops-readme`, `repo-tileops-paged-kv-contract` — paged read/write
  contracts and E4M3-only gate.
- `repo-flashattn-readme`, `repo-flashattn-kvcache-contract` — write-on-append
  contract, NHD/page-size/INT8 gates.
- `exp-c500-device-query`, `sdk-maca-3-8-2-6` — C500 runtime and compile
  environment.

## 相关卡与参考

- [kernel-rope](rope.md)
- 旧 Wiki 固定来源：`wiki/kernels/kv-cache.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, attention, kv-cache, cache, paged-attention, mla, decode, prefill, quantization, dequantization, per-tensor, block-scale, fine-grained-quantization, layout, coalescing, vectorized-loads, shared-memory-tiling, numerical-mismatch, precision-loss, test, benchmark-suite。
