---
type: Operator
title: Gated activations (SiLU/SwiGLU/GELU)
description: MACA 门控激活（SiLU/SwiGLU/GELU）：跨 mcoplib/TileOPs/TileKernels/McFlashInfer/mcTlass/flashattn 的 22 个实现变体、融合量化与 clamp 语义差异、失败/孤儿路径与验证边界。
tags:
- task.implementation
- task.lookup
- topic.operators
- topic.quantization
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-24'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/activation.md#L1-L1069
  locator: wiki/kernels/activation.md
  role: reference
- key: doc-mcoplib-operator-manual
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-operator-manual.md#L1-L33
  locator: sources/docs/mcoplib-operator-manual.md
  role: reference
- key: doc-metax-c550-product-summary
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c550-product-summary.md#L1-L56
  locator: sources/docs/metax-c550-product-summary.md
  role: reference
- key: doc-metax-c500-architecture
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L1-L41
  locator: sources/docs/metax-c500-architecture.md
  role: reference
- key: repo-mcoplib-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcoplib/README.md#L1-L27
  locator: sources/repos/mcoplib/README.md
  role: reference
- key: repo-tileops-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tileops-metax/README.md#L1-L30
  locator: sources/repos/tileops-metax/README.md
  role: reference
- key: repo-tilekernels-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tilekernels-metax/README.md#L1-L24
  locator: sources/repos/tilekernels-metax/README.md
  role: reference
- key: repo-mcflashinfer-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcflashinfer/README.md#L1-L99
  locator: sources/repos/mcflashinfer/README.md
  role: reference
- key: repo-mctlass-readme-mx
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md
  role: reference
- key: repo-flashattn-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashattn/README.md#L1-L121
  locator: sources/repos/flashattn/README.md
  role: reference
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: exp-c500-device-query
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L1-L117
  locator: sources/experiments/exp-c500-device-query.md
  role: evidence
- key: exp-c500-mcoplib-rms-norm
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-mcoplib-rms-norm.md#L1-L144
  locator: sources/experiments/exp-c500-mcoplib-rms-norm.md
  role: evidence
- key: commit-mcoplib-39511c53f37e
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/39511c53f37e.md#L1-L766
  locator: sources/commits/mcoplib/39511c53f37e.md
  role: reference
- key: commit-tileops-metax-258d1e8a1c05
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/258d1e8a1c05.md#L1-L47
  locator: sources/commits/tileops-metax/258d1e8a1c05.md
  role: reference
- key: commit-tileops-metax-19fca3e37819
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/19fca3e37819.md#L1-L46
  locator: sources/commits/tileops-metax/19fca3e37819.md
  role: reference
- key: commit-tilekernels-metax-6de5ba78ca3c
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tilekernels-metax/6de5ba78ca3c.md#L1-L44
  locator: sources/commits/tilekernels-metax/6de5ba78ca3c.md
  role: reference
- key: commit-mcflashinfer-4d23f89fab84
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcflashinfer/4d23f89fab84.md#L1-L836
  locator: sources/commits/mcflashinfer/4d23f89fab84.md
  role: reference
- key: commit-mctlass-3d125cdd2ae2
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mctlass/3d125cdd2ae2.md#L1-L541
  locator: sources/commits/mctlass/3d125cdd2ae2.md
  role: reference
- key: sdk-header-manifest
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/header-manifest.sha256#L1-L653
  locator: sources/sdk/3.8.2.6/header-manifest.sha256
  role: header
- key: pub-mctlass-epilogue
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/epilogue/thread/activation.h#L1-L667
  locator: include/mctlass/epilogue/thread/activation.h
  role: reference
- key: local-activ-mcoplib-vllm-gated
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/activation_kernels.cu#L1-L1946
  locator: op/vllm/activation_kernels.cu
  role: implementation
- key: local-activ-mcoplib-vllm-quant
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/activation_kernels.cu#L1-L1241
  locator: op/vllm/quantization/activation_kernels.cu
  role: implementation
- key: local-activ-mcoplib-vllm-block-quant
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu#L1-L610
  locator: op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu
  role: implementation
- key: local-activ-mcoplib-sglang-gated
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/elementwise/activation.cu#L1-L540
  locator: op/sglang/csrc/elementwise/activation.cu
  role: implementation
- key: local-activ-mcoplib-sglang-clamp-check
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/jit_kernels/silu_and_mul_masked_post_quant.cu#L1-L159
  locator: op/sglang/jit_kernels/silu_and_mul_masked_post_quant.cu
  role: implementation
- key: local-activ-mcoplib-sglang-per-group-quant
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu#L1-L800
  locator: op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu
  role: implementation
- key: local-activ-mcoplib-sglang-varlen-quant
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/quantization/silu_mul_quant_varlen.cu#L1-L593
  locator: op/sglang/csrc/quantization/silu_mul_quant_varlen.cu
  role: implementation
- key: local-activ-mcoplib-fused-bias-swiglu
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_bias_swiglu.cu#L1-L107
  locator: op/fused_bias_swiglu.cu
  role: implementation
- key: local-activ-mcoplib-fused-bias-gelu
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_bias_gelu.cu#L1-L165
  locator: op/fused_bias_gelu.cu
  role: implementation
- key: local-activ-mcoplib-dsv4-clamp
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/silu_mul_clamp_dsv4.cu#L1-L127
  locator: op/silu_mul_clamp_dsv4.cu
  role: implementation
- key: local-activ-mcoplib-nopack-quant
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/silu_mul_quant_fp8_nopack.cu#L1-L403
  locator: op/silu_mul_quant_fp8_nopack.cu
  role: implementation
- key: local-activ-mcoplib-triton-deepgemm
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py#L1-L469
  locator: mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py
  role: implementation
- key: local-activ-tileops-unary
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/elementwise/activations.py#L1-L475
  locator: src/tileops/_kernels/elementwise/activations.py
  role: implementation
- key: local-activ-tileops-moe-fused-act
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/moe/moe_grouped_gemm_persistent_fused_act_maca.py#L1-L523
  locator: src/tileops/_kernels/moe/moe_grouped_gemm_persistent_fused_act_maca.py
  role: implementation
- key: local-activ-mcflashinfer-cuda
  snapshot: kernel-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/activation.cu#L1-L86
  locator: csrc/activation.cu
  role: implementation
- key: local-activ-mcflashinfer-triton
  snapshot: kernel-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/triton/kernels/activation.py#L1-L64
  locator: flashinfer/triton/kernels/activation.py
  role: implementation
- key: tuner-gelu-erf
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/c500-gelu-erf.md
  locator: all/metax-c500/c500-gelu-erf.md
  role: reference
aliases:
- kernel-activation
- activation
- gelu
- block-scaling
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
contracts: []
variants:
- id: activ-mcoplib-vllm-gated
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/activation_kernels.cu
  code_sha256: 899dcaa1f138cab15f3fef939652aec8be2e78efa3dbcce7503bfec37c0d9e02
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    - fp32
    shape_constraints:
    - input [..., 2d], out [..., d]; gate=input[..., :d], up=input[..., d:]; gate is activated
    - 'silu_and_mul fast path: grid=(col_tiles, num_tokens), 128-bit int4 vectors, threads default 64, env SILU_THREADS/SILU_WAVES; d==1537 forced to the generic kernel'
    - silu_and_mul_with_clamp adds limit/alpha/beta/step4; d%VEC!=0 falls to a scalar kernel; num_tokens>65535 only changes the vector path
    - also binds mul_and_silu (silu on the second half), gelu_and_mul (erf), gelu_tanh_and_mul, fatrelu_and_mul, swigluoai_and_mul (interleaved), situ_and_mul, masked_moe_activation, and unary gelu_new/gelu_fast/gelu_quick/relu_squared
  correctness:
    status: partial
    test_sources:
    - unit_test/test_op_vllm_silu_and_mul.py
    - unit_test/test_op_vllm_silu_and_mul_clamp_kernel.py
    - unit_test/test_silu_and_mul_clamp.py
    - unit_test/test_masked_moe_activation.py
    tolerance: silu/clamp harness cosine >= 0.99999 (clamp) and >= 0.9999 (generic); masked test compares fp16/bf16 against F.silu/F.gelu refs; tests read, not run
    notes: The silu/clamp harness is explicitly a C600-U test; no C500/C550 run. Entry points have no contiguity, shape or out-dtype checks.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: unit_test/test_op_vllm_silu_and_mul.py prints bandwidth; no stored result
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Main vLLM-compatible gated activation family on MACA; built by CMake and registered in op/vllm/torch_bindings.cpp. Not preferred because no C500/C550 correctness run exists.
  evidence:
  - wiki
- id: activ-mcoplib-vllm-quant
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/quantization/activation_kernels.cu
  code_sha256: 33b76fa3dbee896b2f25fac76ebfd5f8b19e3aa1519783351e2997b20dbc8a0e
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
    shape_constraints:
    - 'silu_and_mul_quant: input fp16/bf16 [..., 2d], out fp8_e4m3, one float32 per-tensor scale; vectorize only when d%VEC==0 and both pointers are 16B aligned'
    - 'persistent_masked_m_silu_mul_quant: input bf16 [E,T,2H], tokens_per_expert int32 [E], H%128==0, group 128, y_q fp8 [E,T,H], y_s fp32 or packed UE8M0 int32'
    - persistent_masked_m_swiglu_mul_quant adds a clamp limit tensor; deep-GEMM kernels consume tokens_per_expert and per-group scales
  correctness:
    status: partial
    test_sources:
    - unit_test/test_silu_and_mul_quant.py
    - unit_test/test_peristent_masked_m_silu_mul_quant.py
    tolerance: static-scale test allows one fp8 ULP (_assert_fp8_close max_ulp=1); block/persistent tests compare quantized fp8 output/scales, not a dequantized tensor; tests read, not run
    notes: out must be fp8_e4m3fn (non-ROCm dispatch); scale is float32 and must be a scalar for silu_and_mul_quant. H%128 is checked only by the persistent entry.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: unit_test/test_op_vllm_swiglu_step_and_mul_per_block_quant.py includes a bandwidth section; no stored result
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Use for FP8-fused SwiGLU with per-tensor, per-block, or masked-M per-group scales. Mixed granularities are not interchangeable.
  evidence:
  - wiki
- id: activ-mcoplib-vllm-block-quant
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu
  code_sha256: b4e5dde06ed16080760e648673c415ff5537b1a5188dd6b4a1100c4e19217ab6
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
    - int8
    shape_constraints:
    - 'silu_and_mul_per_block_quant: input fp16/bf16 [M,2H], out fp8_e4m3 or int8 [M,H], scales fp32 [M,H/gs] or [H/gs,M], group_size 64 or 128, H%group_size==0, contiguous'
    - swiglu_step_and_mul_per_block_quant adds limit/alpha/beta and also allows a bf16 output with a normalized scale (qmax=1)
    - scale_ub is fp8-only; one scalar
  correctness:
    status: partial
    test_sources:
    - unit_test/test_op_vllm_swiglu_step_and_mul_per_block_quant.py
    tolerance: cosine >= 0.999 on the dequantized output; test read, not run
    notes: The C600-U harness documents both fp8 and int8 quant paths and the bf16 normalized path; no C500/C550 run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: the C600-U harness prints bandwidth; no stored result
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Per-block 64/128 scale variant for vLLM-style callers; silu_and_mul_per_block_quant is SiLU only, while swiglu_step allows limit/alpha/beta and bf16 output.
  evidence:
  - wiki
- id: activ-mcoplib-sglang-gated
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/sglang/csrc/elementwise/activation.cu
  code_sha256: 74844faa80a16ddada5b743bbcb5ab0cb7c96d85dc2419e422db85fd41c321ea
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    - fp32
    shape_constraints:
    - 'silu_and_mul: input [..., 2d], out [..., d]; 2D grid (col_tiles, num_tokens) and 128-bit int4 vectors; 64-lane warp default threads via SILU_THREADS/SILU_WAVES'
    - d==1537 routes to the generic act_and_mul_kernel; d%VEC!=0 routes to a scalar kernel
    - gelu_and_mul uses erf; gelu_tanh_and_mul uses the tanh approximation; all three emit the input dtype
  correctness:
    status: partial
    test_sources:
    - unit_test/test_op_sglang_activation_gate.py
    tolerance: cosine >= 0.9999 for fp16/bf16/fp32; row-0 value check atol 3e-2 for 16-bit and 1e-4 for fp32; test read, not run
    notes: Fast kernel uses __builtin_mxc_rcpf and __builtin_expf. No contiguity or shape guard in the C++ entry.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: test_op_sglang_activation_gate.py includes a bandwidth section with a 1300 GB/s target; no stored result
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: SGLang-compatible entry points; built by CMake and registered in op/sglang/csrc/common_extension.cc.
  evidence:
  - wiki
- id: activ-mcoplib-sglang-clamp-check
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/sglang/jit_kernels/silu_and_mul_masked_post_quant.cu
  code_sha256: 852d34c323493c885926767c5b652f0d85cb6b813a454c0e0f2268c4b1638a39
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
    - input [M,2H] and output [M,H], both contiguous and 16B aligned; H%kVecSize==0 and out_dim%kVecSize==0
    - limit is the only parameter; no mask and no quantization despite the directory name
  correctness:
    status: partial
    test_sources:
    - unit_test/test_silu_mul_clamp_dsv4.py
    tolerance: used as the reference kernel against op/silu_mul_clamp_dsv4.cu; test read, not run
    notes: The filename says masked_post_quant, but the file implements the clamped SiLU-mul check kernel; treat it as an activation reference, not a quantizer.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Reference/check kernel for the DeepSeek-V4 clamp path; do not select it as a production quantized activation.
  evidence:
  - wiki
- id: activ-mcoplib-sglang-per-group-quant
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu
  code_sha256: 28ccc4923eebb2316b8b5853aa708f6ec0d051f8f9bafb1896a77cb4b8160c18
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    - fp32
    - fp8-e4m3
    - int8
    shape_constraints:
    - input [tokens,2H] contiguous; out int8 or fp8_e4m3 [tokens,H]; scales fp32 [tokens,H/128] or transposed [H/128,tokens]; H%128==0
    - optional swiglu_limit must be finite and >0; group size fixed at 128; vector width 8/4/2 chosen from alignment
  correctness:
    status: partial
    test_sources:
    - unit_test/test_fused_silu_mul_per_group_quant.py
    tolerance: cosine on the dequantized output; test read, not run
    notes: Uses inverted scales (qmax/absmax) unlike the vLLM per-block kernel's divide-by-scale path.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: SGLang per-group FP8/INT8 path with an optional clamp; not bit-identical to the vLLM per-block op.
  evidence:
  - wiki
- id: activ-mcoplib-sglang-varlen-quant
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/sglang/csrc/quantization/silu_mul_quant_varlen.cu
  code_sha256: ef2c74ba4eb3d85178c4ccdac406c5129fbfbdf1487a51f25c7a4377258db994
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp8-e4m3
    shape_constraints:
    - input [E,T,2H] bf16 contiguous; out [E,T,H] fp8_e4m3; masked_m int32 [E]; hidden_dim%128==0; 1<=E<=256
    - UE8M0 packed scales or fp32; optional transposed/swizzled scale layout; workspace and persistent grid optional
    - enable_pdl=true is rejected on the current MetaX backend
  correctness:
    status: partial
    test_sources:
    - unit_test/test_silu_mul_quant_varlen.py
    tolerance: FP8 mismatch rate threshold 1e-5 with a DeepSeek-shaped profile; test read, not run
    notes: The host rejects non-bf16 input, non-fp8 output, non-int32 masked_m, and enable_pdl.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: test_silu_mul_quant_varlen.py documents density and service profiles; no stored result
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Masked-MoE variable-length FP8 path; the strict dtype/shape checks make misuse fail loudly.
  evidence:
  - wiki
- id: activ-mcoplib-fused-bias-swiglu
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/fused_bias_swiglu.cu
  code_sha256: 55e7c7c6c4159f9498484fa850f30425448c603827f8c841cdffb1b0873f648b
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
    - input [B,S,2d] contiguous 3D; out [B,S,d]; kernel processes 8 elements per thread and skips a d%8 tail
    - 'bias is always passed as nullptr: the bias fusion is not implemented'
  correctness:
    status: partial
    test_sources:
    - unit_test/test_bias_swiglu.py
    tolerance: test compares against an fp32 silu(first-half)*second-half reference; test read, not run
    notes: Backward does `at::Tensor grad_input = input;`, so it aliases and overwrites the saved forward input, and passes nullptr for grad_bias. Manual 004 gives a different formula (x1*sigmoid(x2)); code and test use silu(x1)*x2.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: unit_test/test_bias_swiglu.py contains event timings; no stored result
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Do not use for training until the aliasing and missing bias/grad_bias behavior is fixed and tested.
  evidence:
  - wiki
- id: activ-mcoplib-fused-bias-gelu
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/fused_bias_gelu.cu
  code_sha256: 6a375cad64aa79ef6fa32e0ad2a29e2abd4d84ab7eca1f18221ad0c3cc7568ff
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp32
    - fp16
    - bf16
    shape_constraints:
    - input [B,S,H] with input.size(2)==H and bias [H]; out same shape as input; fp32 uses the H%4 align kernel, 16-bit uses H%8
    - implemented activation is tanh-approximate GELU(x+bias), not the erf form
  correctness:
    status: partial
    test_sources:
    - unit_test/fused_bias_gelu.py
    tolerance: test compares tanh-GELU and its derivative in fp32; test read, not run
    notes: Manual 008 documents erf GELU, but kernel/fused_gelu_kernel.h implements the tanh approximation. The Python FusedBiasGelu.backward returns one gradient for a two-input forward (input,bias); no grad_bias.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: unit_test/fused_bias_gelu.py contains event timings; no stored result
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Math matches Megatron-style tanh GELU, not PyTorch F.gelu(approximate='none'); autograd wrapper is incomplete.
  evidence:
  - wiki
- id: activ-mcoplib-dsv4-clamp
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/silu_mul_clamp_dsv4.cu
  code_sha256: 68d08dfa98b4ccb03e4aa3ff3d9baa5b657f0c3d838fe06f104ece90bae10148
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
    - 'input viewed as [2M,d] (equivalent to contiguous [M,2d]): even rows gate, odd rows up; out [M,d]'
    - contiguous, element_size==2, d%(16/element_size)==0, rows and d fit int32
    - gate min(g,limit), up clamp to [-limit,limit], out=up*silu(g)
  correctness:
    status: partial
    test_sources:
    - unit_test/test_silu_mul_clamp_dsv4.py
    tolerance: compared against sgl_kernel::silu_and_mul_clamp_check; test read, not run
    notes: Built and registered; no C500/C550 result was executed here.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: test_silu_mul_clamp_dsv4.py uses a profiler wrapper; no stored result
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: DeepSeek-V4-specific clamp variant; prefer it only when the model's exact gate/up clamp semantics are required.
  evidence:
  - wiki
- id: activ-mcoplib-nopack-quant
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/silu_mul_quant_fp8_nopack.cu
  code_sha256: 2e34e83534a8dfb68557a199527a73ff1a9ec4335db74e9eada6e626ab31e08e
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
    shape_constraints:
    - input [B,T,2H] contiguous, mask int64 or int32, mask_size<=1024, quant_group==128, H%8==0; output fp8_e4m3 and float32 group scales H/128
    - optional swiglu_limit and a transpose variant
  correctness:
    status: partial
    test_sources:
    - unit_test/test_silu_mul_quant_fp8_nopack.py
    tolerance: test compares against a Triton reference; test read, not run
    notes: An unsupported hidden_size takes a printf+return path that leaves the output unwritten; the current H%8 host check makes that branch unreachable. This is a fragile failure mode, not an error.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Masked per-group FP8 path with a legacy silent no-launch branch; prefer the checked SGLang varlen/per-group entries unless this exact mask layout is required.
  evidence:
  - wiki
- id: activ-mcoplib-triton-deepgemm
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py
  code_sha256: 40267a5651023acb3d4a852616e6bf256abfe02d8e201b7779025353c813df0f
  backend: maca
  language: triton
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    - fp8-e4m3
    shape_constraints:
    - persistent masked-M SwiGLU/SwiGLU-step + block-FP8 quant; input [E,T,2H], output [E,T,H], scales [E,T,H/128] fp32 or packed UE8M0 int32
    - scale strides (T*G,1,T); tokens_per_expert drives the expert scan; group 128
  correctness:
    status: partial
    test_sources:
    - unit_test/test_triton_silu_mul_fp8_quant_deep_gemm.py
    tolerance: test compares against a torch reference; test read, not run
    notes: The file states its constants are exact copies of the MetaX non-fnuz vLLM values; no C500/C550 execution recorded.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Triton alternative for the deep-GEMM scale format; mcTriton is the runtime dependency.
  evidence:
  - wiki
- id: activ-tileops-unary
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/elementwise/activations.py
  code_sha256: fc0167456881e57a8d0bb629ce4f8987372da41e091fe86d57de0f72f74be65c
  backend: maca
  language: tilelang
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    - fp32
    shape_constraints:
    - unary SiLU, GELU (erf), GELU-tanh, plus ReLU/Mish/SELU/ELU/LeakyReLU/Hardswish/Hardsigmoid/Softplus/Tanh; arbitrary contiguous element count
    - supported_archs [80,86,89,90]; 16-bit GELU uses an erf polynomial (max error 1.7e-5), fp32 uses erff; SiLU uses exp2 plus a fp32 or 16-bit divide
    - inplace=True copies the result back into the input; the kernel itself writes a fresh buffer
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_activation.py
    - tests/ops/test_elementwise_unary_activation_conformance.py
    tolerance: workloads/numerics.py defaults plus exhaustive 16-bit checks; tests read, not run
    notes: tests/ops/test_activation.py::test_bfloat16_silu_matches_torch_bit_for_bit and ::test_16bit_sigmoid_matches_torch_bit_for_bit are MACA-skipped, so the bit-for-bit claim is not validated on MACA.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/ (manifest workloads); no stored activation result
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Unary TileLang family is the cleanest cross-check for SiLU/GELU math; the gated subclasses in the same file have a known MACA failure.
  evidence:
  - wiki
- id: activ-tileops-gated
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/elementwise/activations.py
  code_sha256: fc0167456881e57a8d0bb629ce4f8987372da41e091fe86d57de0f72f74be65c
  backend: maca
  language: tilelang
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    - fp32
    shape_constraints:
    - input [M,2N], output [M,N]; gate=input[:, :N], value=input[:, N:2N]; 2D only
    - 'no even-last-dim check: an odd last dimension truncates the final column (N=floor(dim/2))'
    - supported_archs [80,86,89,90]; input.contiguous() is applied by the op wrapper; explicit_parallel strategy
  correctness:
    status: failed
    test_sources:
    - tests/ops/test_fused_gated.py
    tolerance: torch-reference comparison; the exact MACA runner node is quarantined as an expected failure
    notes: tests/xfail_whitelist.py records tests/ops/test_fused_gated.py::test_silu_and_mul_op as a known MACA backend failure from the latest runner; three SiLU edge tests are MACA-skipped. Gated GELU cases are not xfailed but were not run here.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_fused_gated.py (MACA branch compares against torch only)
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Do not select the SiLU-gated TileOPs kernel on MACA until the quarantined failure is resolved.
  evidence:
  - wiki
- id: activ-tileops-moe-fused-act
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/moe/moe_grouped_gemm_persistent_fused_act_maca.py
  code_sha256: 9b5416368d0d6c9c5bbcfedb457c35bdc5e1476450e5df4876f91e2bb36b378d
  backend: maca
  language: tilelang
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    shape_constraints:
    - A [numel,K], B [E,2*ffn,K], C [numel,ffn]; activation silu_and_mul or gelu_and_mul; each N-tile computes gate and up from the same A tile
    - MACA persistent tile claim with predicated T.Pipelined/T.gemm (no TMA/WGMMA); supported_archs [80,89,90]
    - default block_m 64, block_n 128, block_k 64, stages 1, threads 256
  correctness:
    status: unverified
    test_sources: []
    tolerance: no wired test
    notes: 'Orphaned in this snapshot: not exported, not referenced by an Op/test/benchmark, and no caller was found.'
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: A real MACA fused GEMM+activation kernel but unreachable; use only through a direct import with an external harness.
  evidence:
  - wiki
- id: activ-tilekernels-swiglu-fwd
  contract: null
  repository: tilekernels-metax
  source_commit: 0266ab740980de7dc03a828b8259cd73d100c2eb
  code_path: tile_kernels/quant/swiglu_forward_and_per_token_cast_kernel.py
  code_sha256: 79f14f3d7512c7b39152271862fc7c04487d258427e00dae25eb0cc64c244ebf
  backend: cuda
  language: tilelang
  applicability:
    chips:
    - unknown
    dtypes:
    - bf16
    - fp8-e4m3
    shape_constraints:
    - x 2D contiguous [tokens,2H], H%128==0; fmt e4m3; num_per_channels 128 or H; optional topk weights, pos_to_expert, clamp count, and packed UE8M0 scales
    - README requires NVIDIA SM90/SM100 and CUDA 13.1; device='cuda' is hardcoded
  correctness:
    status: unverified
    test_sources:
    - tests/quant/test_swiglu_forward_and_per_token_cast.py
    tolerance: NVIDIA-targeted reference tests; not run on MACA
    notes: One MetaXGPU commit (6de5ba7) changed num_threads to 512 when with_pos_to_expert, but there is no C500/C550 execution or benchmark.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: tests/quant/test_swiglu_forward_and_per_token_cast.py has a benchmark mode; no stored MACA result
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Treat as an algorithm/TileLang reference, not a validated MACA path.
  evidence:
  - wiki
- id: activ-tilekernels-swiglu-bwd
  contract: null
  repository: tilekernels-metax
  source_commit: 0266ab740980de7dc03a828b8259cd73d100c2eb
  code_path: tile_kernels/quant/swiglu_backward_and_per_token_cast_kernel.py
  code_sha256: 82035dc401e71415ba305410a79214d69c3209ae68348fe391bfffd6aa55c0c9
  backend: cuda
  language: tilelang
  applicability:
    chips:
    - unknown
    dtypes:
    - fp8-e4m3
    - bf16
    shape_constraints:
    - x fp8_e4m3 + per-block fp32 scales [num,2H/npc]; grad_out bf16 [num,H]; num_per_channels 32 or 128; H%(2*npc)==0
    - returns bf16 SwiGLU output, fp8 input-grad + scales, bf16 x_grad, fp32 routing-weight grad
  correctness:
    status: unverified
    test_sources:
    - tests/quant/test_swiglu_backward_and_per_token_cast.py
    tolerance: NVIDIA-targeted reference test; not run on MACA
    notes: The wrapper asserts fp8 input, bf16 grad_out shape, and 32/128 scale blocks; there is no MACA branch.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Training-side FP8 SwiGLU reference; not verified on C500/C550.
  evidence:
  - wiki
- id: activ-tilekernels-swiglu-perchannel
  contract: null
  repository: tilekernels-metax
  source_commit: 0266ab740980de7dc03a828b8259cd73d100c2eb
  code_path: tile_kernels/quant/swiglu_forward_and_per_channel_cast_and_transpose_kernel.py
  code_sha256: ff87e42d0b1757ecaa2aefc615f663db116f6877bd424396461dfe3d6ba01472
  backend: cuda
  language: tilelang
  applicability:
    chips:
    - unknown
    dtypes:
    - bf16
    - fp8-e4m3
    shape_constraints:
    - x 2D contiguous bf16 [tokens,2H]; tokens%128==0 and H%128==0; num_per_tokens in (32,128); output fp8 [H,tokens] by default or [tokens,H]
    - per-channel scales [tokens/num_per_tokens,H] fp32; optional clamp
  correctness:
    status: unverified
    test_sources:
    - tests/quant/test_swiglu_forward_and_per_channel_cast_and_transpose.py
    tolerance: NVIDIA-targeted reference test; not run on MACA
    notes: The transpose layout and channel-block scales differ from the per-token kernel; do not mix them.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: NVIDIA-only reference; no MACA evidence.
  evidence:
  - wiki
- id: activ-mcflashinfer-cuda
  contract: null
  repository: mcflashinfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: csrc/activation.cu
  code_sha256: 62cfbf17ec600613d2411fb462697bc9c1b1a54940b2542335e9d3723a93090b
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
    - input [...,2d], out [...,d]; DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP16 accepts only fp16/bf16; other dtypes raise
    - vec_size 8 (16B); grid.x=num_tokens; block=min(d/vec_size,1024)
    - the kernel handles a d%vec_size tail with a scalar loop; the Python guard checks the concatenated last-dim bytes, not the up-half alignment
  correctness:
    status: unverified
    test_sources: []
    tolerance: no activation test in the fork
    notes: No C++ shape/contiguity/dtype checks. d<vec_size yields block=0 (invalid launch). enable_pdl is accepted and ignored. README warns JIT is unstable and recommends AOT.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Inside a McFlashInfer stack only, and only for fp16/bf16 with d>=8; no proof the JIT module builds on MACA.
  evidence:
  - wiki
- id: activ-mcflashinfer-triton
  contract: null
  repository: mcflashinfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: flashinfer/triton/kernels/activation.py
  code_sha256: 05c3d886cf261d0483f8616bbed22e968e2c6ba1f84b2c083b9e7d1f8410d868
  backend: unknown
  language: triton
  applicability:
    chips:
    - unknown
    dtypes:
    - fp16
    - bf16
    - fp32
    shape_constraints:
    - 2D input (b,2d), output (b,d); BLOCK_SIZE=1024; per-row strides read from the tensors
    - optional scalar x_scale and o_scale; result computed in fp32 and stored to out dtype
  correctness:
    status: unverified
    test_sources: []
    tolerance: no fork test
    notes: The wrapper asserts only n%2==0; no dtype/layout guard. Scale semantics are caller-owned.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Triton side path; not evidence of a MACA build.
  evidence:
  - wiki
- id: activ-mctlass-epilogue
  contract: null
  repository: mctlass
  source_commit: 3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d
  code_path: include/mctlass/epilogue/thread/activation.h
  code_sha256: 85f0b0c2031792936b95ae5717916a3d185e82fbf56e156a455ea12822e73c9f
  backend: maca
  language: mctlass-cpp
  applicability:
    chips:
    - unknown
    dtypes:
    - fp16
    - bf16
    - fp32
    shape_constraints:
    - 'header-only functors on T and Array<T,N>: SiLu, GELU (erf), GELU_taylor (tanh), dGELU, ReLu, LeakyReLU, Tanh, Sigmoid, HardSwish'
    - LinearCombinationSilu/LinearCombinationGELU wrap LinearCombinationGeneric; the caller supplies the GEMM kernel and epilogue
    - no standalone entry point or shape contract
  correctness:
    status: unverified
    test_sources: []
    tolerance: no tests, examples, or consumers in the public snapshot
    notes: The SDK 3.8.2.6 manifest lists the same three headers plus mctlass/frontend_op/mctlass_gemm_activation.h, which is absent from the public repo; public and SDK hashes differ.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Template composition only; GELU and GELU_taylor are different functions, and dGELU is a derivative.
  evidence:
  - wiki
- id: activ-flashattn-jiterator
  contract: null
  repository: flashattn
  source_commit: 8f279843ce18cb5c1c9e695267e28060d0b6273c
  code_path: flash_attn/ops/activations.py
  code_sha256: e1ff62aee67648a25298e94d43d2f7b79129436b4a255972cbe881045eac320b
  backend: unknown
  language: python
  applicability:
    chips:
    - unknown
    dtypes:
    - fp16
    - bf16
    - fp32
    shape_constraints:
    - pure PyTorch plus torch.cuda.jiterator code strings; swiglu_fwd(x,y)=silu(x)*y in fp32, swiglu_bwd returns dx and dy
    - bias_gelu/gelu_fwd use the tanh approximation; GeLUFunction.backward returns (tmp,tmp) where tmp is a two-tensor tuple
  correctness:
    status: unverified
    test_sources: []
    tolerance: no activation test in the fork
    notes: Wired in flash_attn/modules/mlp.py when activation is F.silu. jiterator imports on this host's torch 2.10.0+metax, but no MACA kernel test was run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Not a hand-written MACA kernel; use only as a model-level SwiGLU reference.
  evidence:
  - wiki
claims:
- id: variant-activ-mcoplib-vllm-gated
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcoplib-vllm-gated
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/activation_kernels.cu (sha256 899dcaa1f138cab1...)
  note: 'activ-mcoplib-vllm-gated（contract=None）：mcoplib@39511c53f37e:op/vllm/activation_kernels.cu，sha256=899dcaa1f138cab1...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'', ''fp32'']；形状约束：input [..., 2d], out [..., d]; gate=input[..., :d], up=input[..., d:]; gate is activated；silu_and_mul fast path: grid=(col_tiles, num_tokens), 128-bit int4 vectors, threads default 64, env SILU_THREADS/SILU_WAVES; d==1537 forced to the generic kernel；正确性=partial（The silu/clamp harness is explicitly a C600-U test; no C500/C550 run. Entry points have no contiguity, shape or out-dtype checks.）；性能=unmeasured（不推断）；选择=supported（Main vLLM-compatible gated activation family on MACA; built by CMake and registered in op/vllm/torch_bindings.cpp. Not preferred because no C500/C550 correctness run exists.）。'
- id: variant-activ-mcoplib-vllm-quant
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcoplib-vllm-quant
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/quantization/activation_kernels.cu (sha256 33b76fa3dbee896b...)
  note: 'activ-mcoplib-vllm-quant（contract=None）：mcoplib@39511c53f37e:op/vllm/quantization/activation_kernels.cu，sha256=33b76fa3dbee896b...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'', ''fp8-e4m3'']；形状约束：silu_and_mul_quant: input fp16/bf16 [..., 2d], out fp8_e4m3, one float32 per-tensor scale; vectorize only when d%VEC==0 and both pointers are 16B aligned；persistent_masked_m_silu_mul_quant: input bf16 [E,T,2H], tokens_per_expert int32 [E], H%128==0, group 128, y_q fp8 [E,T,H], y_s fp32 or packed UE8M0 int32；正确性=partial（out must be fp8_e4m3fn (non-ROCm dispatch); scale is float32 and must be a scalar for silu_and_mul_quant. H%128 is checked only by the persistent entry.）；性能=unmeasured（不推断）；选择=supported（Use for FP8-fused SwiGLU with per-tensor, per-block, or masked-M per-group scales. Mixed granularities are not interchangeable.）。'
- id: variant-activ-mcoplib-vllm-block-quant
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcoplib-vllm-block-quant
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu (sha256 b4e5dde06ed16080...)
  note: 'activ-mcoplib-vllm-block-quant（contract=None）：mcoplib@39511c53f37e:op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu，sha256=b4e5dde06ed16080...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'', ''fp8-e4m3'', ''int8'']；形状约束：silu_and_mul_per_block_quant: input fp16/bf16 [M,2H], out fp8_e4m3 or int8 [M,H], scales fp32 [M,H/gs] or [H/gs,M], group_size 64 or 128, H%group_size==0, contiguous；swiglu_step_and_mul_per_block_quant adds limit/alpha/beta and also allows a bf16 output with a normalized scale (qmax=1)；正确性=partial（The C600-U harness documents both fp8 and int8 quant paths and the bf16 normalized path; no C500/C550 run.）；性能=unmeasured（不推断）；选择=supported（Per-block 64/128 scale variant for vLLM-style callers; silu_and_mul_per_block_quant is SiLU only, while swiglu_step allows limit/alpha/beta and bf16 output.）。'
- id: variant-activ-mcoplib-sglang-gated
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcoplib-sglang-gated
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/sglang/csrc/elementwise/activation.cu (sha256 74844faa80a16dda...)
  note: 'activ-mcoplib-sglang-gated（contract=None）：mcoplib@39511c53f37e:op/sglang/csrc/elementwise/activation.cu，sha256=74844faa80a16dda...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'', ''fp32'']；形状约束：silu_and_mul: input [..., 2d], out [..., d]; 2D grid (col_tiles, num_tokens) and 128-bit int4 vectors; 64-lane warp default threads via SILU_THREADS/SILU_WAVES；d==1537 routes to the generic act_and_mul_kernel; d%VEC!=0 routes to a scalar kernel；正确性=partial（Fast kernel uses __builtin_mxc_rcpf and __builtin_expf. No contiguity or shape guard in the C++ entry.）；性能=unmeasured（不推断）；选择=supported（SGLang-compatible entry points; built by CMake and registered in op/sglang/csrc/common_extension.cc.）。'
- id: variant-activ-mcoplib-sglang-clamp-check
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcoplib-sglang-clamp-check
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/sglang/jit_kernels/silu_and_mul_masked_post_quant.cu (sha256 852d34c323493c88...)
  note: activ-mcoplib-sglang-clamp-check（contract=None）：mcoplib@39511c53f37e:op/sglang/jit_kernels/silu_and_mul_masked_post_quant.cu，sha256=852d34c323493c88...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16']；形状约束：input [M,2H] and output [M,H], both contiguous and 16B aligned; H%kVecSize==0 and out_dim%kVecSize==0；limit is the only parameter; no mask and no quantization despite the directory name；正确性=partial（The filename says masked_post_quant, but the file implements the clamped SiLU-mul check kernel; treat it as an activation reference, not a quantizer.）；性能=unmeasured（不推断）；选择=experimental（Reference/check kernel for the DeepSeek-V4 clamp path; do not select it as a production quantized activation.）。
- id: variant-activ-mcoplib-sglang-per-group-quant
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcoplib-sglang-per-group-quant
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu (sha256 28ccc4923eebb231...)
  note: activ-mcoplib-sglang-per-group-quant（contract=None）：mcoplib@39511c53f37e:op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu，sha256=28ccc4923eebb231...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp32', 'fp8-e4m3', 'int8']；形状约束：input [tokens,2H] contiguous; out int8 or fp8_e4m3 [tokens,H]; scales fp32 [tokens,H/128] or transposed [H/128,tokens]; H%128==0；optional swiglu_limit must be finite and >0; group size fixed at 128; vector width 8/4/2 chosen from alignment；正确性=partial（Uses inverted scales (qmax/absmax) unlike the vLLM per-block kernel's divide-by-scale path.）；性能=unmeasured（不推断）；选择=supported（SGLang per-group FP8/INT8 path with an optional clamp; not bit-identical to the vLLM per-block op.）。
- id: variant-activ-mcoplib-sglang-varlen-quant
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcoplib-sglang-varlen-quant
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/sglang/csrc/quantization/silu_mul_quant_varlen.cu (sha256 ef2c74ba4eb3d851...)
  note: activ-mcoplib-sglang-varlen-quant（contract=None）：mcoplib@39511c53f37e:op/sglang/csrc/quantization/silu_mul_quant_varlen.cu，sha256=ef2c74ba4eb3d851...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16', 'fp8-e4m3']；形状约束：input [E,T,2H] bf16 contiguous; out [E,T,H] fp8_e4m3; masked_m int32 [E]; hidden_dim%128==0; 1<=E<=256；UE8M0 packed scales or fp32; optional transposed/swizzled scale layout; workspace and persistent grid optional；正确性=partial（The host rejects non-bf16 input, non-fp8 output, non-int32 masked_m, and enable_pdl.）；性能=unmeasured（不推断）；选择=supported（Masked-MoE variable-length FP8 path; the strict dtype/shape checks make misuse fail loudly.）。
- id: variant-activ-mcoplib-fused-bias-swiglu
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcoplib-fused-bias-swiglu
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/fused_bias_swiglu.cu (sha256 55e7c7c6c4159f94...)
  note: 'activ-mcoplib-fused-bias-swiglu（contract=None）：mcoplib@39511c53f37e:op/fused_bias_swiglu.cu，sha256=55e7c7c6c4159f94...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'']；形状约束：input [B,S,2d] contiguous 3D; out [B,S,d]; kernel processes 8 elements per thread and skips a d%8 tail；bias is always passed as nullptr: the bias fusion is not implemented；正确性=partial（Backward does `at::Tensor grad_input = input;`, so it aliases and overwrites the saved forward input, and passes nullptr for grad_bias. Manual 004 gives a different formula (x1*sigmoid(x2)); code and test use silu(x1)*x2）；性能=unmeasured（不推断）；选择=experimental（Do not use for training until the aliasing and missing bias/grad_bias behavior is fixed and tested.）。'
- id: variant-activ-mcoplib-fused-bias-gelu
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcoplib-fused-bias-gelu
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/fused_bias_gelu.cu (sha256 6a375cad64aa79ef...)
  note: activ-mcoplib-fused-bias-gelu（contract=None）：mcoplib@39511c53f37e:op/fused_bias_gelu.cu，sha256=6a375cad64aa79ef...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp32', 'fp16', 'bf16']；形状约束：input [B,S,H] with input.size(2)==H and bias [H]; out same shape as input; fp32 uses the H%4 align kernel, 16-bit uses H%8；implemented activation is tanh-approximate GELU(x+bias), not the erf form；正确性=partial（Manual 008 documents erf GELU, but kernel/fused_gelu_kernel.h implements the tanh approximation. The Python FusedBiasGelu.backward returns one gradient for a two-input forward (input,bias); no grad_bias.）；性能=unmeasured（不推断）；选择=experimental（Math matches Megatron-style tanh GELU, not PyTorch F.gelu(approximate='none'); autograd wrapper is incomplete.）。
- id: variant-activ-mcoplib-dsv4-clamp
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcoplib-dsv4-clamp
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/silu_mul_clamp_dsv4.cu (sha256 68d08dfa98b4ccb0...)
  note: 'activ-mcoplib-dsv4-clamp（contract=None）：mcoplib@39511c53f37e:op/silu_mul_clamp_dsv4.cu，sha256=68d08dfa98b4ccb0...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'']；形状约束：input viewed as [2M,d] (equivalent to contiguous [M,2d]): even rows gate, odd rows up; out [M,d]；contiguous, element_size==2, d%(16/element_size)==0, rows and d fit int32；正确性=partial（Built and registered; no C500/C550 result was executed here.）；性能=unmeasured（不推断）；选择=experimental（DeepSeek-V4-specific clamp variant; prefer it only when the model''s exact gate/up clamp semantics are required.）。'
- id: variant-activ-mcoplib-nopack-quant
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcoplib-nopack-quant
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/silu_mul_quant_fp8_nopack.cu (sha256 2e34e83534a8dfb6...)
  note: activ-mcoplib-nopack-quant（contract=None）：mcoplib@39511c53f37e:op/silu_mul_quant_fp8_nopack.cu，sha256=2e34e83534a8dfb6...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp8-e4m3']；形状约束：input [B,T,2H] contiguous, mask int64 or int32, mask_size<=1024, quant_group==128, H%8==0; output fp8_e4m3 and float32 group scales H/128；optional swiglu_limit and a transpose variant；正确性=partial（An unsupported hidden_size takes a printf+return path that leaves the output unwritten; the current H%8 host check makes that branch unreachable. This is a fragile failure mode, not an error.）；性能=unmeasured（不推断）；选择=experimental（Masked per-group FP8 path with a legacy silent no-launch branch; prefer the checked SGLang varlen/per-group entries unless this exact mask layout is required.）。
- id: variant-activ-mcoplib-triton-deepgemm
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcoplib-triton-deepgemm
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py (sha256 40267a5651023acb...)
  note: activ-mcoplib-triton-deepgemm（contract=None）：mcoplib@39511c53f37e:mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py，sha256=40267a5651023acb...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp8-e4m3']；形状约束：persistent masked-M SwiGLU/SwiGLU-step + block-FP8 quant; input [E,T,2H], output [E,T,H], scales [E,T,H/128] fp32 or packed UE8M0 int32；scale strides (T*G,1,T); tokens_per_expert drives the expert scan; group 128；正确性=partial（The file states its constants are exact copies of the MetaX non-fnuz vLLM values; no C500/C550 execution recorded.）；性能=unmeasured（不推断）；选择=experimental（Triton alternative for the deep-GEMM scale format; mcTriton is the runtime dependency.）。
- id: variant-activ-tileops-unary
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-tileops-unary
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/elementwise/activations.py (sha256 fc0167456881e57a...)
  note: activ-tileops-unary（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/elementwise/activations.py，sha256=fc0167456881e57a...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：unary SiLU, GELU (erf), GELU-tanh, plus ReLU/Mish/SELU/ELU/LeakyReLU/Hardswish/Hardsigmoid/Softplus/Tanh; arbitrary contiguous element count；supported_archs [80,86,89,90]; 16-bit GELU uses an erf polynomial (max error 1.7e-5), fp32 uses erff; SiLU uses exp2 plus a fp32 or 16-bit divide；正确性=partial（tests/ops/test_activation.py::test_bfloat16_silu_matches_torch_bit_for_bit and ::test_16bit_sigmoid_matches_torch_bit_for_bit are MACA-skipped, so the bit-for-bit claim is not validated on MACA.）；性能=unmeasured（不推断）；选择=supported（Unary TileLang family is the cleanest cross-check for SiLU/GELU math; the gated subclasses in the same file have a known MACA failure.）。
- id: variant-activ-tileops-gated
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-tileops-unary
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/elementwise/activations.py (sha256 fc0167456881e57a...)
  note: 'activ-tileops-gated（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/elementwise/activations.py，sha256=fc0167456881e57a...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'', ''fp32'']；形状约束：input [M,2N], output [M,N]; gate=input[:, :N], value=input[:, N:2N]; 2D only；no even-last-dim check: an odd last dimension truncates the final column (N=floor(dim/2))；正确性=failed（tests/xfail_whitelist.py records tests/ops/test_fused_gated.py::test_silu_and_mul_op as a known MACA backend failure from the latest runner; three SiLU edge tests are MACA-skipped. Gated GELU cases are not xfailed but we）；性能=unmeasured（不推断）；选择=experimental（Do not select the SiLU-gated TileOPs kernel on MACA until the quarantined failure is resolved.）。'
- id: variant-activ-tileops-moe-fused-act
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-tileops-moe-fused-act
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/moe/moe_grouped_gemm_persistent_fused_act_maca.py (sha256 9b5416368d0d6c9c...)
  note: 'activ-tileops-moe-fused-act（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/moe/moe_grouped_gemm_persistent_fused_act_maca.py，sha256=9b5416368d0d6c9c...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''bf16'']；形状约束：A [numel,K], B [E,2*ffn,K], C [numel,ffn]; activation silu_and_mul or gelu_and_mul; each N-tile computes gate and up from the same A tile；MACA persistent tile claim with predicated T.Pipelined/T.gemm (no TMA/WGMMA); supported_archs [80,89,90]；正确性=unverified（Orphaned in this snapshot: not exported, not referenced by an Op/test/benchmark, and no caller was found.）；性能=unmeasured（不推断）；选择=experimental（A real MACA fused GEMM+activation kernel but unreachable; use only through a direct import with an external harness.）。'
- id: variant-activ-tilekernels-swiglu-fwd
  kind: code
  section: 契约与变体核对
  scope:
    platforms: unknown
  evidence:
  - wiki
  locator: wiki/kernels/activation.md#L698-L731
  note: activ-tilekernels-swiglu-fwd（contract=None）：tilekernels-metax@0266ab740980:tile_kernels/quant/swiglu_forward_and_per_token_cast_kernel.py，sha256=79f14f3d7512c7b3...。本地缺该 repository/commit 的固定源码，仅凭旧 Wiki 固定来源记录，未离线复核源码。 适用 chips=['unknown'] dtypes=['bf16', 'fp8-e4m3']；形状约束：x 2D contiguous [tokens,2H], H%128==0; fmt e4m3; num_per_channels 128 or H; optional topk weights, pos_to_expert, clamp count, and packed UE8M0 scales；README requires NVIDIA SM90/SM100 and CUDA 13.1; device='cuda' is hardcoded；正确性=unverified（One MetaXGPU commit (6de5ba7) changed num_threads to 512 when with_pos_to_expert, but there is no C500/C550 execution or benchmark.）；性能=unmeasured（不推断）；选择=experimental（Treat as an algorithm/TileLang reference, not a validated MACA path.）。
- id: variant-activ-tilekernels-swiglu-bwd
  kind: code
  section: 契约与变体核对
  scope:
    platforms: unknown
  evidence:
  - wiki
  locator: wiki/kernels/activation.md#L698-L731
  note: activ-tilekernels-swiglu-bwd（contract=None）：tilekernels-metax@0266ab740980:tile_kernels/quant/swiglu_backward_and_per_token_cast_kernel.py，sha256=82035dc401e71415...。本地缺该 repository/commit 的固定源码，仅凭旧 Wiki 固定来源记录，未离线复核源码。 适用 chips=['unknown'] dtypes=['fp8-e4m3', 'bf16']；形状约束：x fp8_e4m3 + per-block fp32 scales [num,2H/npc]; grad_out bf16 [num,H]; num_per_channels 32 or 128; H%(2*npc)==0；returns bf16 SwiGLU output, fp8 input-grad + scales, bf16 x_grad, fp32 routing-weight grad；正确性=unverified（The wrapper asserts fp8 input, bf16 grad_out shape, and 32/128 scale blocks; there is no MACA branch.）；性能=unmeasured（不推断）；选择=experimental（Training-side FP8 SwiGLU reference; not verified on C500/C550.）。
- id: variant-activ-tilekernels-swiglu-perchannel
  kind: code
  section: 契约与变体核对
  scope:
    platforms: unknown
  evidence:
  - wiki
  locator: wiki/kernels/activation.md#L698-L731
  note: activ-tilekernels-swiglu-perchannel（contract=None）：tilekernels-metax@0266ab740980:tile_kernels/quant/swiglu_forward_and_per_channel_cast_and_transpose_kernel.py，sha256=ff87e42d0b1757ec...。本地缺该 repository/commit 的固定源码，仅凭旧 Wiki 固定来源记录，未离线复核源码。 适用 chips=['unknown'] dtypes=['bf16', 'fp8-e4m3']；形状约束：x 2D contiguous bf16 [tokens,2H]; tokens%128==0 and H%128==0; num_per_tokens in (32,128); output fp8 [H,tokens] by default or [tokens,H]；per-channel scales [tokens/num_per_tokens,H] fp32; optional clamp；正确性=unverified（The transpose layout and channel-block scales differ from the per-token kernel; do not mix them.）；性能=unmeasured（不推断）；选择=experimental（NVIDIA-only reference; no MACA evidence.）。
- id: variant-activ-mcflashinfer-cuda
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcflashinfer-cuda
  locator: mcflashinfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006:csrc/activation.cu (sha256 62cfbf17ec600613...)
  note: activ-mcflashinfer-cuda（contract=None）：mcflashinfer@4d23f89fab84:csrc/activation.cu，sha256=62cfbf17ec600613...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16']；形状约束：input [...,2d], out [...,d]; DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP16 accepts only fp16/bf16; other dtypes raise；vec_size 8 (16B); grid.x=num_tokens; block=min(d/vec_size,1024)；正确性=unverified（No C++ shape/contiguity/dtype checks. d<vec_size yields block=0 (invalid launch). enable_pdl is accepted and ignored. README warns JIT is unstable and recommends AOT.）；性能=unmeasured（不推断）；选择=experimental（Inside a McFlashInfer stack only, and only for fp16/bf16 with d>=8; no proof the JIT module builds on MACA.）。
- id: variant-activ-mcflashinfer-triton
  kind: code
  section: 契约与变体核对
  scope:
    platforms: unknown
  evidence:
  - wiki
  - local-activ-mcflashinfer-triton
  locator: mcflashinfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006:flashinfer/triton/kernels/activation.py (sha256 05c3d886cf261d04...)
  note: activ-mcflashinfer-triton（contract=None）：mcflashinfer@4d23f89fab84:flashinfer/triton/kernels/activation.py，sha256=05c3d886cf261d04...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['unknown'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：2D input (b,2d), output (b,d); BLOCK_SIZE=1024; per-row strides read from the tensors；optional scalar x_scale and o_scale; result computed in fp32 and stored to out dtype；正确性=unverified（The wrapper asserts only n%2==0; no dtype/layout guard. Scale semantics are caller-owned.）；性能=unmeasured（不推断）；选择=experimental（Triton side path; not evidence of a MACA build.）。
- id: variant-activ-mctlass-epilogue
  kind: code
  section: 契约与变体核对
  scope:
    platforms: unknown
  evidence:
  - wiki
  - pub-mctlass-epilogue
  locator: mctlass@3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d:include/mctlass/epilogue/thread/activation.h (sha256 85f0b0c203179293...)
  note: 'activ-mctlass-epilogue（contract=None）：mctlass@3d125cdd2ae2:include/mctlass/epilogue/thread/activation.h，sha256=85f0b0c203179293...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''unknown''] dtypes=[''fp16'', ''bf16'', ''fp32'']；形状约束：header-only functors on T and Array<T,N>: SiLu, GELU (erf), GELU_taylor (tanh), dGELU, ReLu, LeakyReLU, Tanh, Sigmoid, HardSwish；LinearCombinationSilu/LinearCombinationGELU wrap LinearCombinationGeneric; the caller supplies the GEMM kernel and epilogue；正确性=unverified（The SDK 3.8.2.6 manifest lists the same three headers plus mctlass/frontend_op/mctlass_gemm_activation.h, which is absent from the public repo; public and SDK hashes differ.）；性能=unmeasured（不推断）；选择=experimental（Template composition only; GELU and GELU_taylor are different functions, and dGELU is a derivative.）。'
- id: variant-activ-flashattn-jiterator
  kind: code
  section: 契约与变体核对
  scope:
    platforms: unknown
  evidence:
  - wiki
  locator: wiki/kernels/activation.md#L698-L731
  note: activ-flashattn-jiterator（contract=None）：flashattn@8f279843ce18:flash_attn/ops/activations.py，sha256=e1ff62aee67648a2...。本地缺该 repository/commit 的固定源码，仅凭旧 Wiki 固定来源记录，未离线复核源码。 适用 chips=['unknown'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：pure PyTorch plus torch.cuda.jiterator code strings; swiglu_fwd(x,y)=silu(x)*y in fp32, swiglu_bwd returns dx and dy；bias_gelu/gelu_fwd use the tanh approximation; GeLUFunction.backward returns (tmp,tmp) where tmp is a two-tensor tuple；正确性=unverified（Wired in flash_attn/modules/mlp.py when activation is F.silu. jiterator imports on this host's torch 2.10.0+metax, but no MACA kernel test was run.）；性能=unmeasured（不推断）；选择=experimental（Not a hand-written MACA kernel; use only as a model-level SwiGLU reference.）。
- id: local-variant-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - local-activ-mcoplib-vllm-gated
  - local-activ-mcoplib-vllm-quant
  - local-activ-mcoplib-vllm-block-quant
  - local-activ-mcoplib-sglang-gated
  - local-activ-mcoplib-sglang-clamp-check
  - local-activ-mcoplib-sglang-per-group-quant
  - local-activ-mcoplib-sglang-varlen-quant
  - local-activ-mcoplib-fused-bias-swiglu
  - local-activ-mcoplib-fused-bias-gelu
  - local-activ-mcoplib-dsv4-clamp
  - local-activ-mcoplib-nopack-quant
  - local-activ-mcoplib-triton-deepgemm
  - local-activ-tileops-unary
  - local-activ-tileops-moe-fused-act
  - local-activ-mcflashinfer-cuda
  - local-activ-mcflashinfer-triton
  - pub-mctlass-epilogue
  - wiki
  locator: frontmatter variants + kernel-* snapshots
  note: 本地 git show 在固定 commit 校验 18/22 个变体文件存在且 code_sha256 与声明一致；4 个变体本地不可用（仅旧 Wiki 记录）：activ-tilekernels-swiglu-fwd(tilekernels-metax@0266ab74), activ-tilekernels-swiglu-bwd(tilekernels-metax@0266ab74), activ-tilekernels-swiglu-perchannel(tilekernels-metax@0266ab74), activ-flashattn-jiterator(flashattn@8f279843)。此核对只证明源码文件身份，不代表硬件支持、数值正确性或性能；无 preferred。
- id: activation-semantics-traps
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-activ-mcoplib-fused-bias-swiglu
  - local-activ-mcoplib-fused-bias-gelu
  - local-activ-mcoplib-dsv4-clamp
  - local-activ-mcoplib-sglang-per-group-quant
  locator: wiki/kernels/activation.md#L698-L731
  note: 关键反例：fused_bias_swiglu 为 silu(x1)*x2 且 backward 别名覆盖输入/grad_bias 缺失；fused_bias_gelu 用 tanh 近似 vs manual 008 erf；dsv4_clamp 为 min(g,limit)/[-limit,limit] clamp；SGLang per-group 用 inverted scales (qmax/absmax) 而 vLLM block quant 用 divide-by-scale；测试多为 C600-U/未运行。
- id: activation-boundary
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - sdk-header-manifest
  - pub-mctlass-epilogue
  locator: wiki/kernels/activation.md#L912-L937
  note: 22 变体 performance 均 unmeasured，无 preferred；TileKernels/flashattn 本地 pin 缺失；TileOPs gated 为 xfail；mcTlass epilogue 为 header-only，public 与 SDK manifest hash 不同（epilogue 20/76 differ，67 SDK-only），未运行硬件。
- id: activation-gelu-erf-order
  kind: doc
  section: 精确 GELU 的 FP32 运算次序
  scope:
    platforms:
    - c500
  evidence:
  - tuner-gelu-erf
  locator: all/metax-c500/c500-gelu-erf.md#L1-L21
  note: 共享知识复核（固定 commit 47faf935）：FP32 非近似 GELU 依次计算 half=x*0.5、scaled=x*0.7071067811865476、erf(scaled)、1+erf 和最终乘积，每步按 FP32 最近偶数舍入；tanh 近似不满足相同契约。参考值 x=-1、0、1 分别约为 -0.158655、0、0.841345，绝对误差不超过 1e-6。CPU 模型只检验运算次序与近似值，不能证明目标数学库逐位等价。
---
# Gated activations (SiLU/SwiGLU/GELU)

## 核心结论

- 激活族覆盖 SiLU/SwiGLU、GELU（erf 与 tanh 近似需区分）、bias/clamp/标量/步长变体及 per-token/per-group/block 量化融合；22 个变体分布于 mcoplib、TileOPs、TileKernels、McFlashInfer、mcTlass 与 flashattn，签名、布局和 dtype 支持不能互换。
- 实现语义陷阱：mcoplib `fused_bias_swiglu` 采用 silu(x1)*x2 且 backward 会把 `grad_input=input` 别名覆盖保存输入、grad_bias 为 nullptr；`fused_bias_gelu` 用 tanh 近似而 manual 008 写 erf；`dsv4_clamp` 对 gate 取 min(g,limit)、up 夹到 [-limit,limit] 后 up*silu(g)；`nopack_quant` 在未支持 hidden_size 上 printf+return 可能不写输出。
- 量化路径方向差异：mcoplib vLLM block quant 使用除 scale（output/scale），SGLang per-group quant 使用反向量化尺度（qmax/absmax）；FP8 E4M3 与 INT8 的 scale 布局、group_size 128/64、UE8M0 packed scale 与转置变体不能混用。
- TileOPs gated（SiLU-mul）在最新 runner 的 tests/xfail_whitelist.py 中为已知 MACA 后端失败；TileOPs unary 的 bit-for-bit MACA tests 被 skip；TileOPs MoE fused-act 是 orphan（未导出/无 caller）；TileKernels 三个 SwiGLU kernel 无 MACA build/CI 且依赖 NVIDIA SM90/SM100 文档。
- McFlashInfer CUDA `d<vec_size` 会产生 block=0 非法 launch、无 C++ shape/contiguity/dtype 检查；mctlass epilogue 为 header-only functor，public 与 SDK 3.8.2.6 header hash 不同且 SDK 另有 frontend_op/mctlass_gemm_activation.h；flashattn jiterator 只是 PyTorch/jiterator 辅助。

## 适用条件与反例

- 不要把不同激活变体按名字互换：GELU erf vs tanh、swiglu operand 顺序、clamp 只作用于某一路、bias 是否实现、scale 方向（乘/除、inverted）都因文件而异。
- 输入约束必须按变体核对：如 `fused_bias_swiglu` 仅 contiguous [B,S,2d] 且 d%8 tail 被跳过；`fused_bias_gelu` 需要 bias [H] 且 H%4/H%8 对齐；nopack_quant 有 mask_size<=1024、quant_group==128、H%8==0；McFlashInfer CUDA 需 d>=vec_size。
- 正确性状态多为 partial/unverified：测试大多只读未运行，TileOPs gated 已知失败；不能将已有测试文件当作已通过，也不能给全局 preferred。
- C550 与 C600U/C600 差异：多个 mcoplib 测试头部写 C600-U，C500/C550 无运行；适用 chips 多为 source-reported/family-inherited，不得外推。

## 精确 GELU 的 FP32 运算次序

- FP32 非近似 GELU 依次计算 `half=x*0.5`、`scaled=x*0.7071067811865476`（即 `x*inv_sqrt2`）、`erf(scaled)`、`1+erf` 和最终乘积；每步按 FP32 最近偶数舍入。
- `tanh` 近似不满足相同的 erf 契约，不能与精确 GELU 互换。
- 参考核对值：`x=-1, 0, 1` 输出约为 `-0.158655, 0, 0.841345`，绝对误差不超过 `1e-6`。上述 CPU 模型只检验运算次序和近似值，不能证明目标数学库逐位等价（来源：`all/metax-c500/c500-gelu-erf.md`）。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 22 个变体的 code_path/code_sha256 在本地 mcoplib `39511c53`、TileOPs `91622187`、McFlashInfer `4d23f89f` 与 public mcTlass `3d125cdd` 已逐一 git show 核对（变体哈希一致）；TileKernels `0266ab74` 与 flashattn `8f279843` 本地缺对应 commit，仅旧 Wiki 固定记录。
- 旧 Wiki `wiki/kernels/activation.md` 记录逐文件语义、manual 差异与测试/xfail 状态（2026-11-30）；本仓未执行任何激活 kernel 或量化测试。
- mctlass epilogue activation.h 在 manifest 与 public 中 hash 不同（public 56/76 epilogue identical）；manifest 另有 SDK-only `frontend_op/mctlass_gemm_activation.h`。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/activation.md#L1-L1069)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：所有 22 个变体 performance=unmeasured，无同环境基线与 preferred；未运行任何 kernel/量化正确性测试；TileKernels (3 个) 与 flashattn (1 个) 本地缺源码 pin，仅凭旧 Wiki 固定来源记录；TileOPs gated 为已知失败，mctlass epilogue 为 header-only；C500/C550/C600U 的实际执行未验证；多数测试读自 C600-U 目标或无 MACA CI；FP8/INT8 scale 方向与 layout 差异未统一验证。

## 详细技术参考（固定旧 Wiki 快照）

No variant is preferred. mcoplib vLLM has the broadest supported activation
family; TileOPs, TileKernels, McFlashInfer and mcTlass cover narrower paths,
and no C500/C550 correctness run exists for most gated variants. These are
mostly bandwidth-bound elementwise kernels, so layout and vector width
dominate; the TileOPs persistent grouped-GEMM fused-act variant is the
matmul-dominated exception.

## Operator Contract

The gated activations consume a last dimension of `2d` and produce `d`:

```text
gate = input[..., :d]          value = input[..., d:]
silu_and_mul       out = silu(gate) * value          # SwiGLU, vLLM/SGLang naming
gelu_and_mul       out = gelu_erf(gate) * value      # GeGLU, "none" approximation
gelu_tanh_and_mul  out = gelu_tanh(gate) * value     # GeGLU, tanh approximation
mul_and_silu       out = gate * silu(value)          # vLLM-only: activation on the second half
```

`silu(x) = x * sigmoid(x)`. The exact GELU is
`0.5*x*(1+erf(x/sqrt(2)))`; the tanh form is
`0.5*x*(1+tanh(sqrt(2/pi)*(x+0.044715*x^3)))`.

Several MACA-specific variants extend the same contract:

| Entry | Extra semantics |
|---|---|
| `silu_and_mul_with_clamp` | `limit`, `alpha`, `beta`, `step4`; gate is clamped to `(-inf, limit]`, value to `[-limit, limit]` |
| `swigluoai_and_mul` | **interleaved** `[gate0, up0, gate1, up1, ...]`; `out = (clamp(up,-L,L)+1) * gate * sigmoid(alpha*gate)`, defaults `alpha=1.702`, `L=7.0` |
| `situ_and_mul` | Kimi SITU: `beta*tanh(g/beta)*sigmoid(g)` times `linear_beta*tanh(u/linear_beta)` when `linear_beta>0`, else `u` |
| `fatrelu_and_mul` | `gate = gate > threshold ? gate : 0`, times value |
| `fused_bias_swiglu_fwd/bwd` | named bias-fused, but the bias pointer is `nullptr`; forward is `silu(first)*second` |
| `fused_gelu_fwd/bwd` | bias plus tanh-approximate GELU (not the erf form the manual states) |
| `masked_moe_activation` | masked token prefixes over `[T,*]` or `[E,T,*]`; activation string selects gated, no-mul, SITU, swigluoai, or swiglustep |
| per-block/per-group quant | activation followed by absmax scaling to fp8-e4m3, int8, or (one path) bf16 |

The same math appears as unary elementwise kernels (`gelu_new`, `gelu_fast`,
`gelu_quick`, `relu_squared`, TileOPs `SiLUFwdOp`/`GELUFwdOp`) and as GEMM
epilogue functors (`mcTlass` `LinearCombinationSilu/GELU`). A unary SiLU is not
a SwiGLU; the gated contract always reads two halves.

## Verbatim anchor

`op/vllm/activation_kernels.cu:358-372` at `39511c53f37e`:

```cpp
template <typename T>
__device__ __forceinline__ float silu_mul_scalar(float g, float u) {
  float sig = __builtin_mxc_rcpf(1.0f + __builtin_expf(-g));
  return g * sig * u;
}

template <typename scalar_t, typename cuda_t, int VEC>
__global__ void silu_and_mul_fast_kernel(
    scalar_t* __restrict__ out,          // [num_tokens, d]
    const scalar_t* __restrict__ input,  // [num_tokens, 2*d]
    const int d,
    const int num_vecs) {                // d / VEC (whole 128-bit vectors)
  using vec_t = int4;  // 16 bytes = VEC elements (VEC = 16/sizeof(scalar_t))
```

This is the fast gated path: one 128-bit vector per thread, `int4` as the
16-byte carrier, and the MACA reciprocal/exponential builtins. The excerpt
does not prove a numerical result; the correctness section carries that
boundary.

## Cross-Repo Implementations

- **mcoplib vLLM** (`op/vllm/activation_kernels.cu`): the broadest family.
  `silu_and_mul` has a hand-tuned 2D fast kernel with 128-bit vectors,
  64-thread default blocks, `SILU_THREADS`/`SILU_WAVES` tuning, and a
  `d==1537` escape to the generic kernel. The generic `act_and_mul_kernel`
  covers SiLU, GELU erf, GELU tanh and `mul_and_silu`; FATReLU has its own
  macro/kernels (`:820-830`, `:1499-1505`), swigluoai and SITU have dedicated
  kernels (`:884-897`, `:976`, `:1507-1537`), and `masked_moe_activation` is a
  dispatcher (`:1589+`), not an `act_and_mul_kernel` case. Registered names in
  `op/vllm/torch_bindings.cpp`.
- **mcoplib SGLang** (`op/sglang/csrc/elementwise/activation.cu`): the same
  three gated forms with a MACA fast kernel using `__builtin_mxc_rcpf` and
  `__builtin_expf`; `silu_and_mul` also has the 2D column-tiled grid and
  64-lane warp default.
- **mcoplib quantized variants**:
  `op/vllm/quantization/activation_kernels.cu` (static per-tensor FP8,
  persistent masked-M, deep-GEMM scale formats),
  `op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu`
  (per-block 64/128), `op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu`
  (per-group 128), `op/sglang/csrc/quantization/silu_mul_quant_varlen.cu`
  (masked varlen), `op/silu_mul_quant_fp8_nopack.cu` (mask + no-pack),
  `op/moe_swiglu_dq.cu` (smooth-scale per-token), and
  `mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py` (Triton).
- **mcoplib model-specific**: `op/silu_mul_clamp_dsv4.cu` (DeepSeek-V4
  gate/up clamp), `op/fused_bias_swiglu.cu`, `op/fused_bias_gelu.cu`.
- **TileOPs-Metax** (`src/tileops/_kernels/elementwise/activations.py`):
  TileLang unary and gated kernels driven by
  `src/tileops/manifest/spec/elementwise_unary_activation.yaml` and
  `src/tileops/manifest/spec/elementwise_fused_gated.yaml`. The gated op declares
  `[M,2N] -> [M,N]`; `supported_archs` is `[80, 86, 89, 90]`.
- **TileOPs MoE** (`moe_grouped_gemm_persistent_fused_act_maca.py`): a
  persistent grouped GEMM that computes the gate and up accumulators from one
  A tile and applies `silu_and_mul` or `gelu_and_mul` before the store. It is
  orphaned in the snapshot.
- **TileKernels-Metax**: three TileLang SwiGLU+FP8 kernels (forward
  per-token, backward per-token, forward per-channel+transpose). The README
  requires NVIDIA SM90/SM100; only one MetaXGPU commit touches the forward
  file, and there is no C500/C550 result.
- **McFlashInfer** (`csrc/activation.cu`, `include/flashinfer/activation.cuh`):
  SiLU/GELU/GELU-tanh gated kernels with fp16/bf16-only dispatch and a
  Triton SiLU-and-mul with optional input/output scales.
- **mcTlass** (`include/mctlass/epilogue/thread/activation.h`,
  `linear_combination_silu.h`, `linear_combination_gelu.h`): header-only
  epilogue functors. The public snapshot has no tests or consumers; the SDK
  manifest additionally lists `mctlass/frontend_op/mctlass_gemm_activation.h`.
- **flashattn** (`flash_attn/ops/activations.py`): pure-Python
  jiterator SwiGLU forward/backward and tanh-GELU helpers, wired in the
  model MLP but not a MACA kernel.

## MACA Implementation Notes

- **Vector width.** mcoplib and SGLang gated kernels use 16-byte (`int4`)
  vectors and 64-thread warp-aligned blocks. mcoplib's 256-bit path is gated on
  `CUDA_VERSION >= 12090 && cc_major >= 10 && num_tokens > 128`; the C500
  runtime reports compute capability 8.0 (a MACA compatibility number), so
  C500 takes the 128-bit path. `ld256` is an `assert(false)` stub when the
  256-bit PTX path is not enabled.
- **Fast SiLU math.** SGLang and the mcoplib fast kernel evaluate
  `g * rcp(1 + exp(-g))` with `__builtin_mxc_rcpf`/`__builtin_expf`; fp16 uses
  `h2exp2`/`h2rcp` half2 ops. The generic path uses `float` division and
  `expf`. These are not bit-identical to each other.
- **Special cases.** mcoplib hard-codes `d==1537` onto the generic kernel in
  both vLLM and SGLang; `d%VEC!=0` falls to a scalar kernel. The 2D fast grid
  adds column tiles when `num_tokens` is below `sm_count * SILU_WAVES`.
- **Masked-M forms.** `masked_moe_activation` grids feature tiles over
  `min(max_num_tokens, 32)` token lanes and grid-strides each valid prefix;
  `persistent_masked_m_silu_mul_quant` uses a persistent 132x32 block count
  with 128-element groups and writes either fp32 or packed UE8M0 scales.
- **Epilogue fusion.** mcTlass `SiLu`/`GELU`/`GELU_taylor` are epilogue
  functors, not standalone kernels. `LinearCombinationSilu` and
  `LinearCombinationGELU` perform
  `D = act(alpha*accumulator + beta*source + uniform)` inside a GEMM epilogue;
  selecting one is a GEMM-template decision, not an elementwise launch.

## Silent Failures and Pitfalls

1. **No contiguity/shape guard in the main gated entries.** mcoplib vLLM and
   SGLang, and McFlashInfer, take raw `data_ptr()`s and index
   `row*2*d`, `row*d`. A non-contiguous input is read as if contiguous and
   produces wrong values; an undersized `out` is written out of bounds. Call
   `.contiguous()` and check shapes at the call site.
2. **`mul_and_silu` is not `silu_and_mul`.** It applies SiLU to the second
   half (`gate * silu(value)`). Choosing it by name similarity silently swaps
   the gate and value roles.
3. **Interleaved vs concatenated.** `swigluoai_and_mul` expects
   `[gate0,up0,gate1,up1,...]`; `silu_and_mul`/`gelu_and_mul` expect
   `[gate(d), value(d)]`. The masked dispatch string
   `swigluoai_uninterleave` maps to the SiLU+clamp kernel, not to
   `swigluoai_and_mul`; verify the intended formula before selecting it.
4. **Empty or zero-width calls return without writing.** vLLM/SGLang gated
   entries return when `num_tokens==0` or `d==0`; `masked_moe_activation`
   returns when `E==0`, `T==0`, or `d==0`; TileKernels skips the launch when
   the token count is zero. Output buffers keep stale contents.
5. **`fused_bias_swiglu` ignores bias and aliases the forward input.**
   `fused_bias_swiglu_fwd` passes `nullptr` for bias, and its kernel processes
   8 elements per thread with a guard that skips a `d%8` tail. The backward
   does `at::Tensor grad_input = input;` and writes into it, so the saved
   forward input is overwritten; `grad_bias` is `nullptr`. The Python autograd
   wrapper also returns no bias gradient.
6. **`fused_bias_gelu` is tanh-GELU, not erf-GELU.** The operator manual
   documents erf GELU; `kernel/fused_gelu_kernel.h` uses the tanh
   approximation. The Python `FusedBiasGelu.backward` returns one gradient for
   a two-input forward (`input`, `bias`).
7. **Manual/code drift.** Manual 039 (`silu_and_mul`) claims a CPU/AVX/OpenMP
   implementation and a `d%8==0` requirement; the code is CUDA/MACA with a
   scalar fallback for any `d`. Manual 004 gives `x1*sigmoid(x2)`, while the
   code and test compute `silu(x1)*x2`. Trust the code and tests.
8. **TileOPs gated ops assume 2D and do not check the last dim.** They use
   `input.shape[1] // 2`; an odd last dimension silently drops the final
   column. The SiLU-gated test is a known MACA runner failure
   (`tests/ops/test_fused_gated.py::test_silu_and_mul_op`); three edge tests
   are MACA-skipped.
9. **TileOPs unary `inplace=True` is a copy-back.** The kernel writes a fresh
   buffer and the op copies it into `input`; it is not a single-pass in-place
   write and transiently needs both buffers.
10. **McFlashInfer small-`d` and alignment traps.** `block =
    min(d/vec_size, 1024)`; `d < vec_size` gives zero threads and an invalid
    launch. The Python 16-byte guard checks `2d*itemsize`, not the up-half
    pointer, so a `d` that is not a multiple of `vec_size` can leave the vector
    body reading from an under-aligned up pointer; the tail scalar loop exists,
    but the alignment contract is not enforced. `enable_pdl` is accepted and
    ignored.
11. **FP8 quantization granularities are not interchangeable.**
    `silu_and_mul_quant` is one per-tensor scale; the vLLM per-block kernel
    divides by a per-block scale; the SGLang per-group kernel multiplies by an
    inverted `qmax/absmax`; `moe_swiglu_dq` applies a per-expert smooth scale;
    the deep-GEMM/varlen paths use `[E,T,H/128]` scales with UE8M0 packing.
    Dequantize with the matching convention or the output looks plausible but
    is numerically wrong.
12. **Strict dtype/shape gates exist on the quantized paths, not the plain
    ones.** `silu_mul_quant_varlen` rejects non-bf16 input, non-fp8 output,
    non-int32 `masked_m`, and `enable_pdl=true`. `silu_mul_quant_fp8_nopack`
    requires `mask_size<=1024`, `quant_group==128`, and `H%8==0`; its
    unsupported-hidden branch prints and returns without writing. The plain
    `silu_and_mul` has none of these guards.
13. **`masked_moe_activation` trusts `valid_token_counts`.** The pointer is
    read as `int32` with no dtype check; a `int64` tensor is silently
    reinterpreted. The activation string is checked, so an unknown name throws.
14. **Build registration varies.** On the 2026-12-01 host check, the installed
    `mcoplib 0.4.10+g9ca2367` wheel exposed `_C::{silu_and_mul,
    gelu_and_mul, gelu_tanh_and_mul, mul_and_silu, fatrelu_and_mul,
    swigluoai_and_mul, silu_and_mul_with_clamp, silu_and_mul_quant,
    silu_and_mul_per_block_quant, persistent_masked_m_silu_mul_quant,
    persistent_masked_m_swiglu_mul_quant}` but not
    `_C::{situ_and_mul, masked_moe_activation, fused_gelu_fwd, fused_gelu_bwd,
    fused_bias_swiglu_fwd, fused_bias_swiglu_bwd}`, and it exposed the SGLang
    gated and per-group ops but not `sgl_kernel::{silu_mul_quant_varlen,
    silu_and_mul_clamp_check}`. Check `getattr(torch.ops...)` before dispatch;
    source registration is not a build guarantee.
15. **Epilogue name traps.** mcTlass `GELU` is the erf form, `GELU_taylor` is
    the tanh form, and `dGELU` is a derivative. The public `activation.h` is
    not the SDK copy; the SDK manifest has different hashes and an additional
    `frontend_op/mctlass_gemm_activation.h`.

## Hardware Applicability

**C500.** C500 reports compute capability 8.0 (a MACA compatibility number),
wave size 64, 64 KiB shared memory per AP, and 104 APs (`exp-c500-device-query`).
The mcoplib and SGLang fast kernels are built for this 64-lane, 128-bit-vector
class. No activation correctness or performance run was executed for this page;
the installed-wheel op list above is a registration check, not a kernel run.
The C600-U harnesses in mcoplib are explicitly not C500 evidence.

**C550 (family-inherited).** C550 is the same XCORE 1.0 family as C500
(`doc-metax-c550-product-summary`). No activation file contains a C550
exclusion, and the mcoplib manual pages declare C500/C550 for
`silu_and_mul`, `gelu_and_mul`, `gelu_tanh_and_mul`, `swigluoai_and_mul`,
`fused_bias_swiglu_*`, and `fused_gelu_*`. Those are **family-inherited**
defaults, not C550 measurements; a C550 host run is still the promotion step.
C550's larger product HBM bandwidth is not used for any claim here.

**C600U.** Adjacent XCORE 2.0 scope. mcoplib's vLLM silu/clamp and per-block
quant unit tests target C600-U, and the 256-bit vector path is enabled only at
`cc_major >= 10`. Do not transfer C600-U results to C500/C550. Whether C600U
reports major 10 is not verified here.

**ArchTag warning.** `mctlass::arch::Sm80` in the mcTlass headers is a
CUTLASS-style template tag, not a MetaX chip. The public mcTlass snapshot is a
template-structure source, not an SDK.

## Correctness

No correctness test was executed for this page. The statuses come from reading
in-repo tests and the TileOPs MACA quarantine list:

- **mcoplib plain gated family**: tests exist for vLLM (including
  `d=1537`, `d=1000`, and a 26-value hidden-size sweep) and SGLang
  (fp16/bf16/fp32, cosine >= 0.9999), plus masked-MoE and clamp variants.
  The vLLM silu/clamp harness is a C600-U test. The fused-bias tests compare
  against fp32 references but do not exercise the bias argument (it is not
  implemented) or the backward aliasing.
- **mcoplib quantized family**: tests exist for static per-tensor,
  per-block, per-group, varlen, nopack, and deep-GEMM paths. They compare
  quantized or dequantized values, so tolerance depends on the scale
  granularity. None was run here.
- **TileOPs**: unary SiLU/GELU have smoke and exhaustive tests, but
  `test_bfloat16_silu_matches_torch_bit_for_bit` and
  `test_16bit_sigmoid_matches_torch_bit_for_bit` are MACA-skipped. The gated
  SiLU node is a known MACA runner failure; gated GELU was not run.
- **TileKernels, McFlashInfer, mcTlass, flashattn**: no MACA activation test
  exists or was run. TileKernels tests target SM90/SM100.

Page-level correctness is `partial`: some variants have meaningful in-repo
tests, but none has a verified C500/C550 run bound to the pinned commit.

## Performance

No benchmark was run and no performance number is recorded. Every variant is
`unmeasured`. The available harnesses are listed per variant
(`benchmark_source`); mcoplib's tests print bandwidth, and TileOPs has
`benchmarks/ops/bench_fused_gated.py`, but no stored result exists.

These kernels are bandwidth-bound: the minimum traffic is `2d` reads plus `d`
writes per token (plus scales for quantized versions). Report effective GB/s
with shape, dtype, scale granularity, and chip; a launch-bound small-batch
number is not comparable to a large-prefill number.

## Variant Selection

No variant is preferred: no activation variant has both a passing C500/C550
correctness run bound to its pinned commit and a benchmark.

1. **vLLM-compatible dense SwiGLU/GeGLU on C500/C550**:
   `activ-mcoplib-vllm-gated` is the broadest supported candidate (fast
   `silu_and_mul`, clamp, GELU erf/tanh, `mul_and_silu`, masked-MoE). Verify
   registration and run the unit tests on the target.
2. **SGLang stack**: `activ-mcoplib-sglang-gated` is the matching three-op
   subset; do not mix vLLM and SGLang entry names in one graph.
3. **FP8 fusion**: choose by scale granularity:
   - per-tensor: `activ-mcoplib-vllm-quant` (`silu_and_mul_quant`);
   - per-block 64/128: `activ-mcoplib-vllm-block-quant`;
   - per-group 128 SGLang: `activ-mcoplib-sglang-per-group-quant`;
   - masked varlen: `activ-mcoplib-sglang-varlen-quant`;
   - MoE smooth-scale per-token: `moe-mcoplib-swiglu` on `kernel-moe` (the
     canonical variant; this page does not duplicate it);
   - deep-GEMM UE8M0: `activ-mcoplib-triton-deepgemm` or the persistent
     masked-M entry in `activ-mcoplib-vllm-quant`.
4. **MoE masked tokens**: `masked_moe_activation` (inside
   `activ-mcoplib-vllm-gated`) or `persistent_masked_m_silu_mul_quant`
   (inside `activ-mcoplib-vllm-quant`). Masked-M requires valid token counts;
   unmasked calls can read padding.
5. **TileLang, unary activation**: `activ-tileops-unary` after running the
   test family on the target. Do not use `activ-tileops-gated` for SiLU on
   MACA while the quarantine entry stands.
6. **GEMM epilogue fusion**: `activ-mctlass-epilogue` only as a template
   component; it has no standalone runtime.
7. **Not for C500/C550**: `activ-tilekernels-*` (NVIDIA SM90/SM100) and
   `activ-mcflashinfer-*` (unverified JIT, no tests) unless the caller already
   owns that stack and proves the kernel actually runs.

When no verified variant matches, answer:
`No verified preferred variant for this target.`

## Unverified Items

See `pattern-silent-wrong-answer` for the half-selection, empty-tensor and
FP8-granularity traps; `pattern-silent-no-launch` for gated/no-op entries.

- No C500/C550 correctness or benchmark run exists for any pinned variant on
  this page. The in-repo tests were read, not executed.
- The installed-wheel registration check (2026-12-01) is not a kernel run and
  is not bound to the pinned source commit; the wheel's build commit is
  unknown (see `exp-c500-mcoplib-rms-norm` for the same provenance gap).
- The C550 family-inheritance claim is product-level
  (`doc-metax-c550-product-summary`); it is not a C550 execution.
- The McFlashInfer JIT module, the TileKernels NVIDIA paths, the mcTlass
  epilogue functors, and the flashattn jiterator path were not built or run.
- The 256-bit vector path and any C600U major-10 behavior are unverified on
  this host.

## Sources

- `doc-mcoplib-operator-manual` — 197 operator pages; used for the
  `silu_and_mul`, `gelu_and_mul`, `gelu_tanh_and_mul`, `swigluoai_and_mul`,
  `fused_bias_swiglu_fwd/bwd`, and `fused_gelu_fwd/bwd` contracts and their
  manual/code mismatches.
- `doc-metax-c550-product-summary` — same XCORE 1.0 family; family-inherited
  use rule and the C550 host-check caveat.
- `doc-metax-c500-architecture` — C500 architecture context.
- `exp-c500-device-query` — C500 compute capability 8.0, wave 64, 64 KiB
  shared memory, 104 APs.
- `repo-mcoplib-readme` — mcoplib scope and the installed-wheel/API caveat.
- `repo-tileops-readme` — TileOPs MACA strategy, 64-lane warp, orphaned MACA
  files.
- `repo-tilekernels-readme` — NVIDIA SM90/SM100 and CUDA 13.1 requirement;
  MetaX evidence is partial.
- `repo-mcflashinfer-readme` — JIT instability and unwired tests.
- `repo-mctlass-readme-mx` — public snapshot has no tests/examples; not the
  SDK.
- `repo-flashattn-readme` — no tests in the snapshot; bundled mctlass is not
  the SDK.
- `sdk-maca-3-8-2-6` — mctlassEx 0.1.1 and the 653-header mctlass/mctlassEx
  manifest, including the epilogue activation headers and
  `frontend_op/mctlass_gemm_activation.h`.
- `commit-mcoplib-39511c53f37e` — mcoplib snapshot head used by every mcoplib
  variant.
- `commit-tileops-metax-19fca3e37819` — 16-bit SiLU divide/thread-count
  optimization.
- `commit-tileops-metax-258d1e8a1c05` — 16-bit Sigmoid and SiLUAndMul divide
  optimization and the fused-gated tests.
- `commit-tilekernels-metax-6de5ba78ca3c` — MetaXGPU precision fix in the
  SwiGLU forward kernel (threads 512 when `with_pos_to_expert`).
- `commit-mcflashinfer-4d23f89fab84` — McFlashInfer snapshot head.
- `commit-mctlass-3d125cdd2ae2` — mcTlass public snapshot head.

## Worked template

The [BF16 SwiGLU template](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-swiglu/README.md)
uses an aligned vec8 fast SiLU path. It was rebuilt on C500, passed the
independent reference and KDA benchmark evidence check, and measured 2.84× on
its main workload against its task baseline. See the
[replay record](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-swiglu/replay-c500/benchmark.json).

## 相关卡与参考

- [kernel-moe](moe.md)
- [kernel-quantization](quantization.md)
- [kernel-grouped-gemm](grouped-gemm.md)
- 旧 Wiki 固定来源：`wiki/kernels/activation.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, activation, elementwise, silu, swiglu, gelu, quantization, kernel-fusion, elementwise-fusion, epilogue-fusion, vectorized-loads, in-place-update, persistent-kernels, per-token-quantization, block-scaling, mctlass, mctlass-base, benchmark-suite, test。
