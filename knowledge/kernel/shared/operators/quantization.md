---
type: Operator
title: Quantization and low-precision GEMM on MACA
description: MACA 量化与低精度 GEMM：7 个 mcoplib/TileOPs 变体（GPTQ Marlin/QGEMM、AWQ、FP8/INT8 per-token、TileOPs W4A16/W4A8）、构建开关/测试缺口、SM90-only 路径与 vLLM mctlassEx consumer 边界。
tags:
- task.lookup
- task.implementation
- topic.quantization
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/quantization.md#L1-L562
  locator: wiki/kernels/quantization.md
  role: reference
- key: doc-mcoplib-operator-manual
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-operator-manual.md#L1-L33
  locator: sources/docs/mcoplib-operator-manual.md
  role: reference
- key: doc-mcoplib-gemm-tn-configure
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-gemm-tn-configure.md#L1-L30
  locator: sources/docs/mcoplib-gemm-tn-configure.md
  role: reference
- key: doc-mcoplib-c600-optimization-guide
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-c600-optimization-guide.md#L1-L20
  locator: sources/docs/mcoplib-c600-optimization-guide.md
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
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: commit-mcoplib-3fbf94c69db8
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/3fbf94c69db8.md#L1-L47
  locator: sources/commits/mcoplib/3fbf94c69db8.md
  role: reference
- key: commit-tileops-metax-5191c0945522
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/5191c0945522.md#L1-L44
  locator: sources/commits/tileops-metax/5191c0945522.md
  role: reference
- key: repo-vllm-metax-python-api-ops
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/vllm-metax/python-api-ops.md#L1-L33
  locator: sources/repos/vllm-metax/python-api-ops.md
  role: reference
- key: local-vllm-api-ops
  snapshot: kernel-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/quantization/_python_api_ops.py#L1-L1471
  locator: vllm_metax/model_executor/layers/quantization/_python_api_ops.py
  role: implementation
- key: local-quant-mcoplib-gptq-marlin
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/gptq_marlin.cu#L1-L302
  locator: op/gptq_marlin.cu
  role: implementation
- key: local-quant-mcoplib-gptq-qgemm
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/q_gemm.cu#L1-L2334
  locator: op/vllm/quantization/gptq/q_gemm.cu
  role: implementation
- key: local-quant-mcoplib-awq
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/awq/gemm_kernels.cu#L1-L469
  locator: op/vllm/quantization/awq/gemm_kernels.cu
  role: implementation
- key: local-quant-mcoplib-fp8-pertoken
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/w8a8/fp8/per_token_group_quant.cu#L1-L869
  locator: op/vllm/quantization/w8a8/fp8/per_token_group_quant.cu
  role: implementation
- key: local-quant-mcoplib-int8-pertoken
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/per_token_quant_int8.cu#L1-L604
  locator: op/per_token_quant_int8.cu
  role: implementation
- key: local-quant-tileops-w4a16
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/gemm/w4a16.py#L1-L1284
  locator: src/tileops/_kernels/gemm/w4a16.py
  role: implementation
- key: local-quant-tileops-w4a8
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/gemm/w4a8_decode.py#L1-L1091
  locator: src/tileops/_kernels/gemm/w4a8_decode.py
  role: implementation
aliases:
- kernel-quantization
- w4a8
- awq
- gptq
- marlin
- per-token
- per-group
- weight-only-quantization
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
contracts: []
variants:
- id: quant-mcoplib-gptq-marlin
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/gptq_marlin.cu
  code_sha256: b503571a3fc1d65b64f1c805cfa9a3027f115636570398031aaa8c85b59c941f
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp16
    - int4
    - int8
    shape_constraints:
    - a [size_m, size_k]; b_q_weight packed; output [size_m, size_n]; num_bits 4 or 8
    - size_k % tile_size == 0; size_m < FULL_M_BLOCK or size_m % FULL_M_BLOCK == 0
    - b_scales rank 2 with size_n columns; g_idx/perm either empty or size_k; workspace size checked
  correctness:
    status: partial
    test_sources:
    - unit_test/test_gptq_marlin_gemm.py
    tolerance: error_ave < 0.05 against x_fp16 @ w_ref; the cosine assertion is commented out
    notes: Single shape m=64, k=2048, n=7168, 4-bit, group 64, bf16. Built only when ENABLE_BUILD_GPTQ_MARLIN_OP=1.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: no gptq_marlin_gemm config; benchmark/config/gptq_gemm.json is the different GPTQ kernel
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Opt-in build; confirm ENABLE_BUILD_GPTQ_MARLIN_OP before relying on it.
  evidence:
  - wiki
- id: quant-mcoplib-gptq-qgemm
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/quantization/gptq/q_gemm.cu
  code_sha256: c14352f92dfe82d26bf11587f450802ce3e4b8158da95be20e54a1b0cfcd3ca7
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    - int4
    - int8
    shape_constraints:
    - GPTQ bits 2, 3, 4, 8; group_size a power of two; exllama and v2 formats
    - size_n divisible by 16; size_k divisible by 32; m validated by the launch
    - custom Hgemm templates plus MCBLAS helpers
  correctness:
    status: partial
    test_sources:
    - unit_test/test_op_vllm_gptq_gemm.py
    - unit_test/test_vllm_gptq_gemm.py
    tolerance: cosine >= 0.99999, computed in CPU FP64 against dtype-rounded dequantized weights
    notes: Covers bits x dtype x exllama x v2 x group_size x (k,n,m); tests read, not run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/gptq_gemm.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Strongest numerical test in the mcoplib quantization family.
  evidence:
  - wiki
- id: quant-mcoplib-awq
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/quantization/awq/gemm_kernels.cu
  code_sha256: f2450fe87eef965d09eb9cf5837c9837836e14ce2f52869b1be737b4d5c1136a
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    - int4
    shape_constraints:
    - awq_gemm(in_feats, kernel, scaling_factors, zeros, split_k_iters, out)
    - size_n divisible by 16; size_k divisible by 32
    - awq_dequantize supports fp16 and bf16 scales; awq_to_gptq_4bit repacks
  correctness:
    status: unverified
    test_sources: []
    tolerance: no AWQ unit test in unit_test/
    notes: Only benchmark configs exist. Do not infer correctness from the GPTQ tests.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/awq_gemm.json, awq_dequantize.json, awq_to_gptq_4bit.json, mx_awq_dequantize.json
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Real code and benchmarks, but no correctness test.
  evidence:
  - wiki
- id: quant-mcoplib-fp8-pertoken
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/quantization/w8a8/fp8/per_token_group_quant.cu
  code_sha256: 41115b833cdc675abf3048bb7b69e49bdc607e940f5c3b96a8ab8d0a781e87b3
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - bf16
    - fp16
    - fp8-e4m3
    shape_constraints:
    - input and output_q contiguous; input.numel() % group_size == 0
    - output_s rank 2; group_size 64 or 128; eps, min_8bit, max_8bit
    - scale_ue8m0 and column-major / TMA-aligned scale layouts
  correctness:
    status: partial
    test_sources:
    - unit_test/test_per_token_group_fp8_quant.py
    - unit_test/test_per_token_group_fp8.py
    - unit_test/test_per_token_group_quant.py
    tolerance: quantized data allclose(atol=0.15, rtol=0.15); scales allclose(atol=0.01, rtol=0.01); baseline-parity test clamps at 1e-10
    notes: Tests read, not run. Commit 3fbf94c added per_token_group_fp8_quant.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/per_token_group_fp8_quant.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: The stable-ABI per-token-group FP8 quantizer; group 128 has a register fast path.
  evidence:
  - wiki
- id: quant-mcoplib-int8-pertoken
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/per_token_quant_int8.cu
  code_sha256: 56c9576c5b89644a70e2049ca582cdf0dd7e6b045adaf92a9239b4c748775042
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - int8
    - bf16
    - fp16
    shape_constraints:
    - per_token_quant_int8_pack(input, out, out_stride); input element_size == 2 (bf16/fp16)
    - input and out contiguous; hidden_size drives the launch variant
    - output packs int8 data plus a per-token float scale, optionally with a mask
  correctness:
    status: partial
    test_sources:
    - unit_test/test_per_token_quant_pack.py
    tolerance: scales allclose(rtol=1e-4, atol=1e-3); int8 data allclose(rtol=1, atol=1)
    notes: Tests read, not run. 26 int8 kernels live in op/int8_quant_kernels.cu; this file is the per-token pack path.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none dedicated
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Use when the consumer wants int8 plus a per-token scale in one buffer.
  evidence:
  - wiki
- id: quant-tileops-w4a16
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/gemm/w4a16.py
  code_sha256: d84e226ade69e74f4a66c76a73ab86a19abddc138d4615996feb35568fc44c15
  backend: hybrid
  language: tilelang
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - int4
    - fp16
    - bf16
    shape_constraints:
    - 'repacked INT4 weight ABI: GROUP_SIZE 128, mma_step_k 128, 4 lanes, fp16 nibble bias'
    - GEMMW4A16Kernel supported_archs [90] (WGMMA); GEMMW4A16MMAKernel [80,86,89]
    - a calibrated cost model ranks legal tiles; manifest workloads at gemm.yaml:136
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_gemm.py
    tolerance: 'workloads/numerics.py defaults: fp16 rtol=atol=1e-3, bf16 1.6e-2'
    notes: Tests read, not run. The WGMMA kernel is not selectable on C500; the MMA-named sibling is not a MetaX-specific kernel.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_gemm.py
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: MACA applicability unverified. Commit 5191c09 refit the tile cost model.
  evidence:
  - wiki
- id: quant-tileops-w4a8
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/gemm/w4a8_decode.py
  code_sha256: 5c482c607ab307077405ba5d34ee7325ce51abae1018c59e0a6a69d9591b0923
  backend: cuda
  language: tilelang
  applicability:
    chips:
    - unknown
    dtypes:
    - int4
    - fp8-e4m3
    - bf16
    shape_constraints:
    - decode-oriented W4A8 GEMM over the unified INT4 weight order; group 128
    - unit = consumer warpgroups + one producer warp; tile = unit_warpgroups*64 rows; item = block_k chunk
    - supported_archs [90]; n must be a multiple of WGMMA_ROWS (and 2x for unit_warpgroups=2)
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_gemm.py
    tolerance: shared dtype table; tests target the TileLang gemm op, not a MACA backend
    notes: WGMMA/TMA/mbarrier path; not selectable on C500 arch 80.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_gemm.py
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: SM90-only in this snapshot; listed for the W4A8 contract, not as a C500 implementation.
  evidence:
  - wiki
claims:
- id: variant-quant-mcoplib-gptq-marlin
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-quant-mcoplib-gptq-marlin
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/gptq_marlin.cu (sha256 b503571a3fc1d65b...)
  note: quant-mcoplib-gptq-marlin（contract=None）：mcoplib@39511c53f37e:op/gptq_marlin.cu，sha256=b503571a3fc1d65b...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16', 'fp16', 'int4', 'int8']；形状约束：a [size_m, size_k]; b_q_weight packed; output [size_m, size_n]; num_bits 4 or 8；size_k % tile_size == 0; size_m < FULL_M_BLOCK or size_m % FULL_M_BLOCK == 0；正确性=partial（Single shape m=64, k=2048, n=7168, 4-bit, group 64, bf16. Built only when ENABLE_BUILD_GPTQ_MARLIN_OP=1.）；性能=unmeasured（不推断）；选择=supported（Opt-in build; confirm ENABLE_BUILD_GPTQ_MARLIN_OP before relying on it.）。
- id: variant-quant-mcoplib-gptq-qgemm
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-quant-mcoplib-gptq-qgemm
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/quantization/gptq/q_gemm.cu (sha256 c14352f92dfe82d2...)
  note: quant-mcoplib-gptq-qgemm（contract=None）：mcoplib@39511c53f37e:op/vllm/quantization/gptq/q_gemm.cu，sha256=c14352f92dfe82d2...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'int4', 'int8']；形状约束：GPTQ bits 2, 3, 4, 8; group_size a power of two; exllama and v2 formats；size_n divisible by 16; size_k divisible by 32; m validated by the launch；正确性=partial（Covers bits x dtype x exllama x v2 x group_size x (k,n,m); tests read, not run.）；性能=unmeasured（不推断）；选择=supported（Strongest numerical test in the mcoplib quantization family.）。
- id: variant-quant-mcoplib-awq
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-quant-mcoplib-awq
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/quantization/awq/gemm_kernels.cu (sha256 f2450fe87eef965d...)
  note: quant-mcoplib-awq（contract=None）：mcoplib@39511c53f37e:op/vllm/quantization/awq/gemm_kernels.cu，sha256=f2450fe87eef965d...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'int4']；形状约束：awq_gemm(in_feats, kernel, scaling_factors, zeros, split_k_iters, out)；size_n divisible by 16; size_k divisible by 32；正确性=unverified（Only benchmark configs exist. Do not infer correctness from the GPTQ tests.）；性能=unmeasured（不推断）；选择=experimental（Real code and benchmarks, but no correctness test.）。
- id: variant-quant-mcoplib-fp8-pertoken
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - local-quant-mcoplib-fp8-pertoken
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/quantization/w8a8/fp8/per_token_group_quant.cu (sha256 41115b833cdc675a...)
  note: quant-mcoplib-fp8-pertoken（contract=None）：mcoplib@39511c53f37e:op/vllm/quantization/w8a8/fp8/per_token_group_quant.cu，sha256=41115b833cdc675a...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550', 'c600u'] dtypes=['bf16', 'fp16', 'fp8-e4m3']；形状约束：input and output_q contiguous; input.numel() % group_size == 0；output_s rank 2; group_size 64 or 128; eps, min_8bit, max_8bit；正确性=partial（Tests read, not run. Commit 3fbf94c added per_token_group_fp8_quant.）；性能=unmeasured（不推断）；选择=supported（The stable-ABI per-token-group FP8 quantizer; group 128 has a register fast path.）。
- id: variant-quant-mcoplib-int8-pertoken
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - local-quant-mcoplib-int8-pertoken
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/per_token_quant_int8.cu (sha256 56c9576c5b89644a...)
  note: quant-mcoplib-int8-pertoken（contract=None）：mcoplib@39511c53f37e:op/per_token_quant_int8.cu，sha256=56c9576c5b89644a...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550', 'c600u'] dtypes=['int8', 'bf16', 'fp16']；形状约束：per_token_quant_int8_pack(input, out, out_stride); input element_size == 2 (bf16/fp16)；input and out contiguous; hidden_size drives the launch variant；正确性=partial（Tests read, not run. 26 int8 kernels live in op/int8_quant_kernels.cu; this file is the per-token pack path.）；性能=unmeasured（不推断）；选择=supported（Use when the consumer wants int8 plus a per-token scale in one buffer.）。
- id: variant-quant-tileops-w4a16
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-quant-tileops-w4a16
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/gemm/w4a16.py (sha256 d84e226ade69e74f...)
  note: 'quant-tileops-w4a16（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/gemm/w4a16.py，sha256=d84e226ade69e74f...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''int4'', ''fp16'', ''bf16'']；形状约束：repacked INT4 weight ABI: GROUP_SIZE 128, mma_step_k 128, 4 lanes, fp16 nibble bias；GEMMW4A16Kernel supported_archs [90] (WGMMA); GEMMW4A16MMAKernel [80,86,89]；正确性=partial（Tests read, not run. The WGMMA kernel is not selectable on C500; the MMA-named sibling is not a MetaX-specific kernel.）；性能=unmeasured（不推断）；选择=experimental（MACA applicability unverified. Commit 5191c09 refit the tile cost model.）。'
- id: variant-quant-tileops-w4a8
  kind: code
  section: 契约与变体核对
  scope:
    platforms: unknown
  evidence:
  - wiki
  - local-quant-tileops-w4a8
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/gemm/w4a8_decode.py (sha256 5c482c607ab30707...)
  note: quant-tileops-w4a8（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/gemm/w4a8_decode.py，sha256=5c482c607ab30707...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['unknown'] dtypes=['int4', 'fp8-e4m3', 'bf16']；形状约束：decode-oriented W4A8 GEMM over the unified INT4 weight order; group 128；unit = consumer warpgroups + one producer warp; tile = unit_warpgroups*64 rows; item = block_k chunk；正确性=partial（WGMMA/TMA/mbarrier path; not selectable on C500 arch 80.）；性能=unmeasured（不推断）；选择=experimental（SM90-only in this snapshot; listed for the W4A8 contract, not as a C500 implementation.）。
- id: local-variant-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - local-quant-mcoplib-gptq-marlin
  - local-quant-mcoplib-gptq-qgemm
  - local-quant-mcoplib-awq
  - local-quant-mcoplib-fp8-pertoken
  - local-quant-mcoplib-int8-pertoken
  - local-quant-tileops-w4a16
  - local-quant-tileops-w4a8
  - wiki
  locator: frontmatter variants + kernel-* snapshots
  note: 本地 git show 在固定 commit 校验 7/7 个变体文件存在且 code_sha256 与声明一致。此核对只证明源码文件身份，不代表硬件支持、数值正确性或性能；无 preferred。
- id: quant-build-gates
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-quant-mcoplib-gptq-marlin
  - local-quant-mcoplib-awq
  - local-quant-tileops-w4a8
  locator: wiki/kernels/quantization.md#L287-L318
  note: GPTQ Marlin 仅在 ENABLE_BUILD_GPTQ_MARLIN_OP=1 构建且只测单一 4-bit shape；AWQ 仅 benchmark 无 correctness test；TileOps W4A16 WGMMA 仅 arch90（C500 仅非 MetaX 专用 arch-80 MMA sibling），W4A8 decode supported_archs [90] 为 SM90-only。
- id: quant-mctlass-consumer
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - wiki
  - repo-vllm-metax-python-api-ops
  - local-vllm-api-ops
  locator: vllm_metax/model_executor/layers/quantization/_python_api_ops.py (2b99eff7)
  note: vLLM-MetaX 通过 mctlassEx FusedMoeGEMM/ScaledGEMM/FP8 block scale 入口使用量化路径；本地 2b99eff7 核对 import/wrapper，但它是运行时 consumer 不是 7 个 variants；未运行数值或性能。
- id: quant-boundary
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - sdk-maca-3-8-2-6
  locator: wiki/kernels/quantization.md#L491-L509
  note: 7 变体 correctness partial/unverified、performance unmeasured，测试读而未运行；C550/C600U 无验证；W4A8 SM90-only；无 preferred。
---
# Quantization and low-precision GEMM on MACA

## 核心结论

- 7 个变体：mcoplib GPTQ Marlin（ENABLE_BUILD_GPTQ_MARLIN_OP opt-in，仅 (m=64,k=2048,n=7168,4-bit,group64,bf16) 测试）、GPTQ QGEMM（bits 2/3/4/8、group power-of-two、exllama/v2，测试最完整）、AWQ（仅 benchmark，无 correctness test）、FP8 per-token-group quant（group 64/128、scale_ue8m0、column-major/TMA-aligned scale layout，commit 3fbf94c）、INT8 per-token pack（bf16/fp16 输入、int8+fp32 scale pack）；TileOPs W4A16 与 W4A8 decode。
- TileOPs W4A16 使用 repacked INT4 weight ABI（GROUP_SIZE 128、mma_step_k 128、4 lanes、fp16 nibble bias），WGMMA 仅 arch90 不可用于 C500，arch-80 MMA sibling 非 MetaX 专用；W4A8 decode 为 WGMMA/TMA/mbarrier、supported_archs [90]，SM90-only。
- vLLM-MetaX 通过 mctlassEx `_python_api_ops.py` 使用量化路径（旧 Wiki 记录 `cutlass_scaled_mm`/`cutlass_scaled_mm_azp` 等；本地 2b99eff7 已核对 mctlassEx 封装与 FP8 block scale 入口），但它属于运行时 consumer，不是这 7 个 source variants 之一。
- 关键陷阱：GPTQ Marlin 默认不构建需显式开 ENABLE_BUILD_GPTQ_MARLIN_OP；AWQ 无正确性测试不可从 GPTQ 推断；W4A16/W4A8 的 arch90 路径在 C500 不可选；FP8 per-token group 128 有 register fast path，但 group_size、scale layout 与 packed 语义必须匹配 consumer。
- 所有变体 performance=unmeasured，测试读而未运行；无 preferred。

## 适用条件与反例

- 使用 GPTQ Marlin 前确认编译时开启了 ENABLE_BUILD_GPTQ_MARLIN_OP；否则 op 不存在。AWQ 无正确性测试，不应假定与 GPTQ 等价。
- TileOps W4A16 的 WGMMA kernel 仅 SM90；C500 只有非 MetaX 专用的 arch-80 MMA sibling；W4A8 decode 是 SM90-only，不可在 C500 选择。
- FP8 per-token quant 需 group_size∈{64,128}、input.numel()%group_size==0、output_s rank2；scale_ue8m0/column-major/TMA scale layout 与 consumer 必须匹配。
- C550/C600U 无运行验证（部分变体标注 c600u 只是适用声明）；无性能数据，不给 preferred。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 本地 git show 核对 mcoplib 39511c53 与 TileOPs 91622187 的 7 个变体文件存在且 sha256 一致；未运行任何量化测试/benchmark。
- 旧 Wiki `wiki/kernels/quantization.md`、`sources/docs/mcoplib-operator-manual.md`、`mcoplib-gemm-tn-configure.md` 与 commit 记录描述 layout/构建开关/测试（2026-11-30）。
- 本地 vLLM 2b99eff7 `_python_api_ops.py` 可作为 mctlassEx 量化 consumer 源码证据，但不属于这 7 个 variants。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/quantization.md#L1-L562)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：7 变体 correctness partial/unverified；测试只读未运行；AWQ 无 correctness test、GPTQ Marlin opt-in build 未在本仓编译验证；TileOPs W4A16/W4A8 的 C500/MACA applicability 未验证，W4A8 为 SM90-only；C550/C600U 无运行；无性能数据/无 preferred。

## 详细技术参考（固定旧 Wiki 快照）

## Operator Contract

The quantization family covers three different products:

```text
weight-only:      W_int4/W_int8 packed + scales/zeros -> dequantize inside GEMM
activation quant: X_bf16/fp16 -> X_int8/fp8 + per-token / per-group scale
scaled GEMM:      C = (scale_a * A_q) @ (scale_b * B_q) + bias
```

| Entry | Contract | Dtypes |
|---|---|---|
| `gptq_marlin_gemm` | `a [m,k]`, `b_q_weight` packed, `b_scales`, `g_idx`, `perm`, `workspace`, `num_bits` 4/8, `size_m/n/k`, `sms`, `is_k_full` | bf16/fp16 activation; int4/int8 weight |
| `gptq_gemm` (vLLM) | GPTQ bits 2/3/4/8, group_size power of two, exllama/v2 formats | fp16/bf16 activation; int4/int8 weight |
| `awq_gemm` / `awq_dequantize` | int4 qweight, scales, zeros, `split_k_iters`, group_size | fp16/bf16 activation; int4 weight |
| `per_token_group_quant_8bit` | `input [M,K]`, `output_q`, `output_s [M,K/group]`, `group_size`, `eps`, `min_8bit`, `max_8bit`, `scale_ue8m0` | bf16/fp16 -> fp8-e4m3 or int8 |
| `per_token_quant_int8_pack` | input `[T,H]` bf16/fp16 + per-token scale + packed int8 | int8 output |
| TileOPs `GEMMW4A16FwdOp` | repacked INT4 weight, group 128, `mma_step_k` 128 | int4 weight; fp16/bf16 activation |
| TileOPs `GEMMW4A8FwdOp` | INT4 weight, FP8 activation, decode/prefill schedules | int4/fp8 |
| mctlassEx `ScaledGEMM` | GEMM with `MacaLinearCombinationScale`; `ScaleAvBv` and variants | int8 weight/activation, bf16 output in the mcoplib config |

GPTQ supports 2/3/4/8 bits; the wiki dtype vocabulary only has `int4` and
`int8`, so 2/3-bit cases are described in text rather than tagged. The
per-token-group FP8 quantizer supports group sizes 64 and 128 and both float
and UE8M0 scale encodings. The vLLM GPTQ kernel requires `size_n % 16 == 0`
and `size_k % 32 == 0`; Marlin requires `size_k % tile_size == 0` and
`size_m < FULL_M_BLOCK || size_m % FULL_M_BLOCK == 0`.

## Implementations (cross-repo)

- **mcoplib Marlin** (`op/gptq_marlin.cu` + `kernel/gptq_marlin.cuh`):
  adapted from IST-DASLab/marlin and vLLM; atomic-cache epilogue; 4/8-bit;
  bf16/fp16. Built only when `ENABLE_BUILD_GPTQ_MARLIN_OP=1`.
- **mcoplib GPTQ** (`op/vllm/quantization/gptq/q_gemm.cu` plus
  `hgemm_gptq_format_{plain,exllama,awq}*.cu`): custom Hgemm templates,
  MCBLAS helpers, bits 2/3/4/8, exllama/v1/v2 formats, group-size-dependent
  MMA vs grouped fallback.
- **mcoplib AWQ** (`op/vllm/quantization/awq/gemm_kernels.cu`):
  `awq_gemm`, `awq_dequantize`, `awq_to_gptq_4bit`, custom Hgemm templates,
  split-K, MCBLAS.
- **mcoplib FP8/INT8 activation quant** (`op/vllm/quantization/w8a8/fp8/per_token_group_quant.cu`,
  `op/per_token_quant_int8.cu`, `op/int8_quant_kernels.cu`,
  `op/scale_dynamic_quant.cu`, `op/vllm/quantization/activation_kernels.cu`):
  stable-ABI per-token-group FP8, per-token INT8 pack, dynamic scale quant, and
  fused SiLU/SwiGLU quant.
- **TileOPs-Metax** (`src/tileops/_kernels/gemm/w4a16.py`,
  `w4a8_decode.py`, `w4a8_prefill.py`, `w4a8_repack.py`, `w4a16_repack.py`):
  TileLang W4A16/W4A8 with repack kernels and a calibrated tile selector.
  The WGMMA paths are `supported_archs = [90]`; the W4A16 MMA sibling is
  `[80,86,89]` and is NVIDIA-named.
- **mctlassEx ScaledGEMM**: the installed `mctlassEx 0.1.1` package
  (`sdk-maca-3-8-2-6`) exposes `ScaledGEMM([M,N,K], A, B, C, scale_a, scale_b,
  bias, **kw)` for blockwise FP8, W8A8, W8A16, and W4A16. On arch 80/86
  (C500/C600) it forces scale tensors to k-major by transposing; other arches
  keep the caller's layout. The same package also has `FusedMoeGEMM`,
  `MaskedGroupedGEMM`, `ContinuousGroupedGEMM`, and `HcPrenormGEMM` wrappers.
  None of these Python APIs has a pinned path in the public
  `MetaX-MACA/mcTlass` repository; use the SDK manifest, not the public
  branch, as compile-time truth.

## Consumer dispatch: vLLM-MetaX mcTlassEx (pinned 02de88f4)

| Path | Consumer entry | mcTlass call | Gate | Fallback or caveat |
|---|---|---|---|---|
| INT8 linear W8A8 | `registry/linear_kernels/int8.py:27-73` | `ScaledGEMM` via `mctlassEx_w8a8_scaled_mm_azp` (`_python_api_ops.py:342-400,953-1006`) | OOT registry only; `is_supported` unconditional | bf16 verified; fp16 accepted but failed in the port record |
| INT8 MoE W8A8 | `fused_moe.py:986-1002` | `cutlass_moe_mm_w8a8` -> `FusedMoeGEMM` | `MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE` | bias not supported (`_python_api_ops.py:1070`); Triton fallback `fused_moe.py:1105` |
| W4A8 MoE | `fused_moe.py:922-1044` | per-channel or group-32 `FusedMoeGEMM` | env mandatory; no Triton W4A8 | packed int32 viewed as `quint4x2` (`_python_api_ops.py:1149`); header reachability unverified |
| FP8 block linear | `linear_kernels/fp8.py:31-143` + `patch/enhancement/quant_kernels/fp8_block_kernel.py:21-23` | `mctlass_fp8_block_scaled_mm` -> `ScaledGEMM` | `supports_fp8()` = ISA>=16 / capability 8.9 (`platform.py:599-600`) | fp32 scales (`fp8.py:132-135`); normal registration commented (`:146-150`); block-32 e8m0 upcast at load |
| FP8 MoE | `fused_moe.py:1045-1061` | `cutlass_moe_w8a8_fp8` | env; FP8 oracle may pick DEEPGEMM first (`oracle/fp8.py:43-49`) | block scales transposed (`_python_api_ops.py:848-857`) |
| MXFP4 MoE | `fused_moe.py:1062-1076` | `cutlass_moe_mm_mxfp4_w4a16` | **no env gate** | N-major scales pre-transposed at load (`oracle/mxfp4.py:115-141`); wrapper asserts shape (`_python_api_ops.py:1329-1343`) |
| W4A16 MoE | `fused_moe.py:1268-1292`; `triton_moe.py:907-1018` | `cutlass_moe_mm_w4a16` | env + bf16 + block_shape | Triton wna16 fallback (`fused_moe.py:1294`; `triton_moe.py:957,1020`) |

Version and failure contract: `mctlassEx==0.1.1+metax3.10.1.3torch2.13` and
`torch==2.13.0+metax3.10.1.3` (`requirements/maca_private.txt:25,9`). The
import in `_python_api_ops.py:21-32` suppresses ImportError, so a
wrong/missing wheel fails only at the first kernel call; `environment.py`
has no mctlassEx import probe (`:619-629,:646-656`). Contradictions to resolve
on the pinned wheel: the fused-MoE page says BF16 MoE requires
`mul_weight=true` and that int8×quint4x2 has no header branch, while the
consumer passes `mul_routed_weight=False` for stage 1 (`fused_moe.py:2324`)
and uses int8×quint4x2 for W4A8 (`:1024-1044`).

## Variants

| Variant | Repository | Commit | Path | Correctness | Selection |
|---|---|---|---|---|---|
| `quant-mcoplib-gptq-marlin` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/gptq_marlin.cu` | partial | supported |
| `quant-mcoplib-gptq-qgemm` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/quantization/gptq/q_gemm.cu` | partial | supported |
| `quant-mcoplib-awq` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/quantization/awq/gemm_kernels.cu` | unverified | experimental |
| `quant-mcoplib-fp8-pertoken` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/quantization/w8a8/fp8/per_token_group_quant.cu` | partial | supported |
| `quant-mcoplib-int8-pertoken` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/per_token_quant_int8.cu` | partial | supported |
| `quant-tileops-w4a16` | tileops-metax | `916221870e092fff9c2219ef7d15f2e52299e141` | `src/tileops/_kernels/gemm/w4a16.py` | partial | experimental |
| `quant-tileops-w4a8` | tileops-metax | `916221870e092fff9c2219ef7d15f2e52299e141` | `src/tileops/_kernels/gemm/w4a8_decode.py` | partial | experimental |

Commit URLs:
`https://github.com/MetaX-MACA/mcoplib/commit/39511c53f37e309128284b5fd0097cbe3ee721de`,
`https://github.com/MetaX-MACA/TileOPs-Metax/commit/916221870e092fff9c2219ef7d15f2e52299e141`.

## MACA Implementation

Marlin's host performs the packing and shape checks, then launches the Marlin
template kernel:

```cpp
// op/gptq_marlin.cu @ 39511c53
TORCH_CHECK(num_bits == 4 || num_bits == 8,
            "num_bits must be 4 or 8. Got = ", num_bits);
int pack_factor = 32 / num_bits;
// ...
constexpr int FULL_M_BLOCK =
    hgemm_marlin_gptq::MAX_BLOCKS_M * hgemm_marlin_gptq::SLICE_M;
TORCH_CHECK(size_m < FULL_M_BLOCK || size_m % FULL_M_BLOCK == 0,
            "size_m = ", size_m, " should less than ", FULL_M_BLOCK,
            " or divisible by ", FULL_M_BLOCK);
TORCH_CHECK(size_k % gptq_marlin::tile_size == 0, ...);
```

The kernel uses `pack_atomic_cache` / `pack_atomic_cache_const` and a
`c_temp` workspace (`[size_m, size_atomic_cache, size_n]`) before the final
store. There is no MetaX header in the file; MACA comes from the cucc build.

The vLLM GPTQ path uses generated Hgemm headers
(`Hgemm_nn_128x32x128_8m1n8k_gptq-4bits.hpp`, `...-8bits.hpp`) and dispatches
by bit width and group size: `use_gptq_mma(bit, group_size)` selects the MMA
kernel for 4/8-bit power-of-two groups, while 2/3-bit and non-MMA cases fall
back to `gemm_q_grouped_kernel` or an exllama/Hgemm path. MCBLAS supplies
memset/memcpy/reduce helpers.

The per-token-group FP8 quantizer has a generic shared-memory kernel and a
register-resident fast path for `group_size == 128`; it computes
`local_absmax`, `scale = max(local_absmax, eps) / max_8bit`, optionally rounds
the scale to a power of two for UE8M0, and writes column-major or TMA-aligned
scale layouts. The INT8 per-token path uses SREG + SIMD-16 kernels,
`__builtin_mxc_rcpf`, and `127.0f * rcp(absmax)` scaling, with 1024/512/256/128
thread launches selected by hidden size.

TileOPs W4A16 fixes the packed-weight ABI at `GROUP_SIZE = 128`,
`mma_step_k = 128`, 4 lanes, and an fp16 nibble bias; its calibration
coefficients were fitted on one board and are used only to rank legal
configurations. W4A8 decode uses a unit of consumer warpgroups plus one
producer warp, a ring of stages, and in-CTA partial-sum slots. Both depend on
WGMMA or NVIDIA-named MMA; neither is a MACA-specific kernel.

mctlassEx `ScaledGEMM` is the SDK-side scaled epilogue. Three scale-bearing
mcoplib artifacts use three different surfaces, and none calls
`mctlassGemmScale` or `mctlassEx.ScaledGEMM`: `gemm_tn_configure.h` uses Base
`MacaDefaultMaskedGroupedGemm` + `MacaMaskedGroupedGemmAdapter` with
`MacaLinearCombinationScale<int32_t, 4, float, bf16, ScaleAvBv>`;
`grouped_gemm_mctlass_int8_cuda.cu:33-43` uses Ex
`mctlassContiguousGroupedGemm<..., ScaleAvBv>`; and
`moe_fused_w4a16_cuda.cu:26-35` uses Ex `mctlassMoeGemm` with
`scale_b`/`zp_b` in `moeParams` (the W4A16 MoE path is documented on
`kernel-moe`). The commented `Scale*Bias` alternatives in
`gemm_tn_configure.h:50-66` are not instantiations and are not ScaledGEMM
evidence.

## Optimization Techniques

- **Packed weight ABI**: Marlin/GPTQ/AWQ pack 32/bits values per word and
  dequantize in registers; the layout is part of the contract.
- **Atomic-cache epilogue (Marlin)**: avoids a full temporary output for
  small M while keeping large-M cases on a workspace path.
- **Group-size specialization**: 4/8-bit power-of-two groups use the MMA
  kernel; other combinations fall back to grouped or exllama code.
- **Split-K (AWQ)**: `split_k_iters` partitions the K loop and reduces.
- **Per-token-group scaling**: FP8/INT8 scale granularity limits outlier
  damage; group 64/128 is the supported range.
- **Register fast path**: the FP8 group-128 kernel keeps the absmax/reduce/
  quantize pipeline in registers and drops the shared-memory staging buffer.
- **UE8M0 / TMA-aligned scales**: power-of-two scale encoding and
  column-major scale layouts match the tensor-core block-scale consumers.
- **Tile calibration (TileOPs)**: a refitted cost model ranks W4A16 tiles;
  the coefficients are a board-specific prior, not a universal optimum.
- **Fused activation quant**: mcoplib has SiLU/SwiGLU + per-group quant
  kernels that avoid a separate activation pass.

## Hardware Applicability

**C500.** GPTQ/AWQ/Marlin and the FP8/INT8 quantizers are compiled for
xcore1000. The C500 device query reports 104 APs, a 64-thread wave, 2048
threads/AP, 64 KiB shared memory, and 8 MiB L2. The C500 guide's INT8 case
study uses SREG + SIMD-16 and calls `op/int8_quant_kernels.cu` the vendor
exemplar.

**C550.** Manual pages claim C500/C550 for GPTQ/AWQ/INT8 and C500/C550/C588/
C600/C600U/C600UL for newer per-token group ops. No C550 host was available
and no file has a C550 branch; source-reported only.

**C600-U.** The C600-U guide has case K (`scale_dynamic_quant`, fp8
974 -> 1092 GB/s) and case J (`reshape_and_cache` quantized). Those are
different ops from the variants on this page; do not transfer the numbers.

**ArchTag warning.** `mctlass::arch::Sm80` in the scaled grouped config is a
template tag, not C500. TileOPs `[90]` means SM90 and is not selectable on a
C500 arch-80 device.

## Correctness

| Test | Method | Tolerance |
|---|---|---|
| `test_gptq_marlin_gemm.py` | single shape m=64,k=2048,n=7168, 4-bit, group 64, bf16 | `error_ave < 0.05` vs `x_fp16 @ w_ref`; cosine assertion commented out |
| `test_op_vllm_gptq_gemm.py` | bits x dtype x exllama x v2 x group x (k,n,m) | cosine >= 0.99999, CPU FP64 reference |
| `test_per_token_group_fp8_quant.py` | quantized data + scales | data 0.15/0.15; scales 0.01/0.01 |
| `test_per_token_group_fp8.py` | baseline parity, UE8M0 | clamps at 1e-10 |
| `test_per_token_quant_pack.py` | scales + int8 data | scales 1e-4/1e-3; int8 rtol=1, atol=1 |
| TileOPs `test_gemm.py` | W4A16/W4A8 vs reference | fp16 1e-3, bf16 1.6e-2 |

AWQ has **no unit test**. Marlin has one shape and a loose average-error
threshold; the stricter cosine check is commented out. The GPTQ vLLM test is
the strongest numerical test in this family. FP8/INT8 tolerances are much
looser than the GEMM tests and should be interpreted per output dtype.

No test was executed on this wiki host.

## Performance

No benchmark was run. Existing inputs:

- `benchmark/config/gptq_gemm.json`, `gptq_shuffle.json`, `awq_gemm.json`,
  `awq_dequantize.json`, `awq_to_gptq_4bit.json`, `mx_awq_dequantize.json`,
  `per_token_group_fp8_quant.json`, `per_token_cast_to_fp8.json`,
  `dynamic_scaled_int8_quant.json`, `static_scaled_int8_quant.json`,
  `dynamic_per_token_scaled_fp8_quant.json`, and static FP8 configs.
- `gptq_marlin_gemm` has **no benchmark config**; `gptq_gemm.json` is the
  different GPTQ kernel.
- TileOPs `benchmarks/ops/bench_gemm.py` covers W4A16/W4A8 through manifest
  workloads.
- The mcoplib harness verifies a golden with a cosine gate before timing.

No stored latency or bandwidth result exists for these variants. The C600-U
case K/J numbers belong to other ops.

## Variant Selection

1. **GPTQ 4/8-bit with the strongest numerical test**: 
   `quant-mcoplib-gptq-qgemm`.
2. **Marlin packed weights / atomic-cache epilogue**:
   `quant-mcoplib-gptq-marlin`, after confirming the opt-in build.
3. **AWQ weights**: `quant-mcoplib-awq`, experimental because there is no
   correctness test.
4. **Per-token-group FP8 activation quantization**:
   `quant-mcoplib-fp8-pertoken`.
5. **Per-token INT8 pack**: `quant-mcoplib-int8-pertoken`.
6. **TileLang W4A16/W4A8**: the TileOPs variants, experimental; W4A8 is
   SM90-only and W4A16's selected path depends on the arch number.
7. **Scaled grouped GEMM on mctlassEx**: use the SDK package/API directly; no
   pinned public code path or variant exists here.

No variant is preferred: none has both a passing correctness run and a
benchmark run.

## Known Issues

- **Marlin is opt-in**: `ENABLE_BUILD_GPTQ_MARLIN_OP` must be set; otherwise
  the module is absent even though the source is present.
- **Marlin's test is weak**: one shape, `error_ave < 0.05`, cosine assertion
  commented out.
- **AWQ has no test** despite three benchmark configs.
- **`gptq_marlin_gemm` has no benchmark config**; do not cite
  `gptq_gemm.json` for it.
- **TileOPs `MMA`/`WGMMA` names are NVIDIA paths**, not MetaX MACA. The W4A8
  variants are `supported_archs = [90]` and are not selectable on C500.
- **mctlassEx is not in the public mcTlass repo**: the SDK has 653
  mctlass+mctlassEx headers plus 71 `cute/` headers; the public branch has 396
  mctlass headers and no `cute/`. The Python `ScaledGEMM`/`FusedMoeGEMM`
  wrappers are SDK-only.
- **mctlassEx wrappers can fail silently**: the SDK audit found that
  `ScaledGEMM` returns `None` for unsupported dtype combinations, and
  `FusedMoeGEMM` executes `raise "..."` when blockwise mode lacks `group_size`,
  which surfaces as a `TypeError` (a string is not a valid exception).
  Validate dtype, group size, and scale layout before calling.
  On arch 80/86 the wrappers transpose scales to k-major, which is a layout
  change the caller must plan for.
- **mcoplib does not consume `ScaledGEMM`/`mctlassGemmScale`.** Its three
  scale-bearing files use `mctlassContiguousGroupedGemm`, `mctlassMoeGemm` or
  `MacaDefaultMaskedGroupedGemm`; sharing the `ScaleType` enum is not sharing
  an API. `mctlass_fp8_block_scaled_mm` is the vLLM wheel path, not a
  `mctlassGemmScale` caller.
- **GPTQ bits 2 and 3 have no dtype tag** in the wiki vocabulary; they are
  valid kernel bits but are described in text.
- **Tolerances are inconsistent across the family**: cosine 0.99999 for GPTQ,
  average error 0.05 for Marlin, 0.15/0.01 for FP8, rtol=1 for INT8. A single
  "quantization tolerance" would be wrong.
- **No benchmark result** is stored for any variant on this page.

## Sources

- `doc-mcoplib-operator-manual` — pages 030/031 (`gptq_marlin_gemm` family),
  033/034 (`gptq_gemm`/`gptq_shuffle`), 021/022/023 (AWQ), 035-039
  (FP8/INT8 quant), 148 (`per_token_cast_to_fp8`), 173/174/175
  (per-token-group 8-bit).
- `doc-mcoplib-gemm-tn-configure` — `MacaLinearCombinationScale`,
  `MacaDefaultMaskedGroupedGemm`, and the 128x128x256/64x64x256/16x16x16
  reference configuration.
- `doc-mcoplib-c600-optimization-guide` — case K/J source-reported numbers for
  `scale_dynamic_quant` and quantized `reshape_and_cache`.
- `repo-mcoplib-readme` — pinned repository and mctlassEx context.
- `repo-tileops-readme` — W4A16/W4A8 manifest entries and the MACA/orphan
  status.
- `sdk-maca-3-8-2-6` — mctlassEx 0.1.1, 653-header SDK manifest, compiler and
  torch versions.
- `commit-mcoplib-3fbf94c69db8` — "Add per_token_group_fp8_quant".
- `commit-tileops-metax-5191c0945522` — W4A16 tile cost model refit and
  per-split metadata staging.

## 相关卡与参考

- [kernel-moe](moe.md)
- [kernel-grouped-gemm](grouped-gemm.md)
- [kernel-rmsnorm](rmsnorm.md)
- [kernel-activation](activation.md)
- [kernel-mctlass-integration](mctlass-integration.md)
- [pattern-split-k-accumulation-drift](../runbooks/split-k-accumulation-drift.md)
- 旧 Wiki 固定来源：`wiki/kernels/quantization.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, quantization, dequantization, w8a8, w4a16, w4a8, awq, gptq, marlin, per-token, per-group, block-scale, fine-grained-quantization, per-token-quantization, weight-only-quantization, pack-unpack, mctlass-ex, gemm, benchmark-suite, test。
