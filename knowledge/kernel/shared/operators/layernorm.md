---
type: Operator
title: LayerNorm and fused LayerNorm on MACA
description: MACA LayerNorm 与 fused LayerNorm：5 个契约、7 个变体（TileOPs fragment/warp-row/fused-add/Ada、flashattn csrc、mcoplib indexer-K）、mcoplib 名称陷阱与未构建/未测试边界。
tags:
- task.lookup
- task.implementation
- topic.operators
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/layernorm.md#L1-L718
  locator: wiki/kernels/layernorm.md
  role: reference
- key: repo-tileops-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tileops-metax/README.md#L1-L30
  locator: sources/repos/tileops-metax/README.md
  role: reference
- key: repo-flashattn-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashattn/README.md#L1-L121
  locator: sources/repos/flashattn/README.md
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
- key: commit-tileops-metax-987134ed35cf
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/987134ed35cf.md#L1-L52
  locator: sources/commits/tileops-metax/987134ed35cf.md
  role: reference
- key: commit-flashattn-3251083f4baa
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/flashattn/3251083f4baa.md#L1-L58
  locator: sources/commits/flashattn/3251083f4baa.md
  role: reference
- key: commit-flashattn-b04811c0e4c5
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/flashattn/b04811c0e4c5.md#L1-L1055
  locator: sources/commits/flashattn/b04811c0e4c5.md
  role: reference
- key: commit-mcoplib-39511c53f37e
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/39511c53f37e.md#L1-L766
  locator: sources/commits/mcoplib/39511c53f37e.md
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
- key: local-layernorm-tileops-fragment
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/norm/layer_norm.py#L1-L299
  locator: src/tileops/_kernels/norm/layer_norm.py
  role: implementation
- key: local-layernorm-tileops-warp-row
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/norm/layer_norm_warp_row.py#L1-L205
  locator: src/tileops/_kernels/norm/layer_norm_warp_row.py
  role: implementation
- key: local-layernorm-tileops-fused-add-fragment
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/norm/fused_add_norm.py#L1-L1035
  locator: src/tileops/_kernels/norm/fused_add_norm.py
  role: implementation
- key: local-layernorm-tileops-ada
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/norm/ada_layer_norm.py#L1-L319
  locator: src/tileops/_kernels/norm/ada_layer_norm.py
  role: implementation
- key: local-layernorm-mcoplib-indexer-k
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/indexer_norm_rope.cu#L1-L509
  locator: op/indexer_norm_rope.cu
  role: implementation
aliases:
- kernel-layernorm
- normalization
- layernorm
- warp-shuffle
- occupancy-tuning
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: layernorm
  operator: layernorm
  match:
    layout: row-major
    affine: optional
    fused_add: false
    mutation: none
  pending:
  - epsilon_value
  - weight_dtype
  - cast_order
  - input_stride
  - variance_algorithm
  - c550_execution
  boundary: 'Not RMSNorm: mean subtraction is required; use kernel-rmsnorm for the no-mean contract. Not fused-add: use layernorm-fused-add when a residual is supplied. mcoplib has no standalone LayerNorm: its layernorm-named files are RMSNorm, and its only LayerNorm is fused into the indexer K path. No MACA execution is recorded.'
  semantics: y = weight * (x - mean(x, dim=-1)) / sqrt(var(x, dim=-1) + eps) + bias
  fields:
    mean_variance: Mean and biased variance (correction=0) over the trailing row, accumulated in fp32. TileOPs computes a raw mean then a masked centered second pass; its fused-add kernels center on a row element before the reductions. flash-attn uses Welford statistics.
    affine: TileOPs weight and bias are optional; flash-attn requires gamma and takes beta optionally; all are 1-D [N].
    epsilon: Added inside the rsqrt. TileOPs LayerNormFwdOp defaults to 1e-5; flash-attn takes the caller's epsilon.
    cast_order: Statistics and normalization in fp32; one cast to the input dtype on store.
    layout: Row is the last dimension; TileOPs makes the input contiguous, flash-attn requires contiguous 2-D input.
  variants:
  - layernorm-tileops-fragment
  - layernorm-tileops-warp-row
  - layernorm-flashattn-csrc
  evidence:
  - repo-tileops-readme
  - repo-flashattn-readme
  - commit-tileops-metax-987134ed35cf
  - commit-flashattn-3251083f4baa
- id: layernorm-fused-add
  operator: layernorm-fused-add
  match:
    layout: row-major
    affine: true
    fused_add: true
    residual_output: true
    mutation: none
  pending:
  - residual_dtype
  - residual_stride
  - in_place
  - eps_value
  - bias_optional
  - cast_order
  - c550_execution
  boundary: residual_out is a new tensor; neither implementation performs the in-place residual update of fused_add_rms_norm. Not RMSNorm; use kernel-rmsnorm for the fused-add RMS contract. No MACA execution is recorded.
  semantics: r = x + residual; y = weight * (r - mean(r, dim=-1)) / sqrt(var(r, dim=-1) + eps) + bias; residual_out = r
  fields:
    residual: r is computed in the storage dtype and returned as a separate tensor; the residual input is not modified in place.
    outputs: 'Two tensors: y and residual_out. TileOPs returns (y, residual_out); flash-attn returns x = r in its result vector.'
    affine: TileOPs requires weight and bias [N]; flash-attn requires gamma and takes beta optionally.
    epsilon: TileOPs FusedAddLayerNormFwdOp defaults to 1e-6, the flash_attn layer_norm_fn convention; flash-attn takes the caller's epsilon.
  variants:
  - layernorm-tileops-fused-add-fragment
  - layernorm-tileops-fused-add-held
  - layernorm-flashattn-csrc
  evidence:
  - commit-tileops-metax-987134ed35cf
  - repo-tileops-readme
  - repo-flashattn-readme
- id: layernorm-ada
  operator: layernorm-ada
  match:
    layout: row-major
    affine: false
    modulation: per-token
    gate: optional
    fused_add: false
  pending:
  - gate_semantics
  - eps_value
  - scale_shift_dtype
  - cast_order
  - c550_execution
  boundary: 'Not plain LayerNorm: the caller supplies per-token modulation, and no [N] weight/bias affine is applied. Only a TileLang route exists. No MACA execution is recorded.'
  semantics: y = gate * (scale * (x - mean(x, dim=-1)) / sqrt(var(x, dim=-1) + eps) + shift); gate only for AdaLN-Zero
  fields:
    scale_shift: Per-token [*B, N] tensors in the input dtype, precomputed by the caller; not learned [N] affine parameters.
    gate: Per-token [*B, N] multiplier; AdaLayerNormFwdOp omits it, AdaLayerNormZeroFwdOp requires it.
    epsilon: AdaLayerNormFwdOp defaults to 1e-5.
    maca_policy: use_cp_async is forced false when is_maca(); non-aligned rows use predicated loads instead of cp.async prefetch.
  variants:
  - layernorm-tileops-ada
  evidence:
  - repo-tileops-readme
  - commit-tileops-metax-987134ed35cf
- id: layernorm-backward
  operator: layernorm-backward
  match:
    layout: row-major
    affine: true
    saved_stats:
    - mu
    - rsigma
    fused_add: optional
  pending:
  - grad_weight_accumulation
  - in_place
  - dropout
  - c550_execution
  boundary: Only the vendored flash-attn extension implements a LayerNorm backward; TileOPs has LayerNorm forward only, and mcoplib's only LayerNorm is fused into the indexer K path and has no backward. The extension is not built by the pinned MACA package. No MACA execution is recorded.
  semantics: grad_x, grad_weight and grad_bias for weighted LayerNorm; flash-attn also returns grad_residual for the fused residual path
  fields:
    saved_stats: mu and rsigma are fp32 [rows], saved by dropout_add_ln_fwd.
    outputs: dx0 in the input dtype; dgamma/dbeta in the weight dtype; dresidual when has_residual.
    epsilon: Not a backward input; rs is read from the saved rsigma.
  variants:
  - layernorm-flashattn-csrc
  evidence:
  - repo-flashattn-readme
  - commit-flashattn-3251083f4baa
- id: layernorm-k-rope
  operator: indexer-norm-rope
  match:
    layout: packed-head
    affine: true
    fused_add: false
    mean_subtraction: k_path_only
    rope: fused
  pending:
  - q_path_contract
  - eps_value
  - rope_layout
  - head_dim
  - c550_execution
  boundary: 'Fused indexer operator, not a general LayerNorm: Q heads use the zero-mean RMS path, both Q and K receive RoPE, and only head_dim=256 with rotary_dim=16 is accepted. No standalone mcoplib LayerNorm exists. No C550 execution is recorded.'
  semantics: 'per K head: k_n = (k - mean(k, D)) / sqrt(var(k, D) + eps) * k_weight + k_bias, then RoPE; per Q head: q_n = q / sqrt(mean(q^2, D) + eps) * (q_weight + q_weight_bias), then RoPE'
  fields:
    q_path: Mean is forced to zero and variance is mean(q^2); this is the RMS path, not LayerNorm.
    k_path: Mean and variance use E[x^2] - mean^2 over head_dim=256; affine k_weight + k_bias, then RoPE.
    epsilon: Caller-supplied; the test uses 1e-6.
    rope: rotary_dim=16 means 32 rotated dims; cos/sin are bf16 [max_seq, 16].
    layout: Separate [T, H*D] or [T, H, D] contiguous tensors, or one packed [T, (QH+2KH)*D] tensor.
  variants:
  - layernorm-mcoplib-indexer-k
  evidence:
  - commit-mcoplib-39511c53f37e
  - repo-mcoplib-readme
variants:
- id: layernorm-tileops-fragment
  contract: layernorm
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/norm/layer_norm.py
  code_sha256: 277dde17f91ea92ed55febf51e4f14f51b8ae7bd67cc02ca34f9a2c8a2098ab5
  backend: hybrid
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
    - x [*B, *normalized_shape]; weight and bias optional [*normalized_shape] in the input dtype
    - N = prod(normalized_shape) padded to a 256-element multiple inside the kernel; non-aligned tails tested at N=3000 and N=1152
    - supported_archs [80, 86, 89, 90]; the C500 target reports compute capability 8.0; no C550 run exists
    - 'threads: 256 when rows <= SM count and N_padded >= 8192, else 128; one block may hold block_m rows'
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_layer_norm.py
    - tests/ops/test_norm_conformance.py
    - tests/ops/test_norm_compile.py
    tolerance: 'plain LayerNorm: atol=rtol 1e-5 fp32, 1e-3 fp16, 1e-2 bf16; large-offset fp32 uses atol=1e-1, rtol=5e-2 with max_abs_err < 1'
    notes: Tests were read at the pin, not executed on this wiki host. Fixtures cover non-contiguous, 3-D, tail-M and affine-optional calls; no C550/C600 run exists.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_norm.py (manifest LayerNormFwdOp cases); no result record
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Default plain LayerNorm path; LayerNormWarpRowKernel takes the narrow rows this one pads.
  evidence:
  - wiki
- id: layernorm-tileops-warp-row
  contract: layernorm
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/norm/layer_norm_warp_row.py
  code_sha256: 8088880f6912fcff4f1d5fd8ff228b937b80764f3160747eca6d6a14df1ae158
  backend: hybrid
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
    - x [*B, *normalized_shape]; weight and bias optional; one 32-lane group normalizes one row
    - refuses N % 256 == 0, N not divisible by the 16-byte vector width, and N > 1536 fp32 or N > 3840 fp16/bf16
    - no padding; each lane reads whole 16-byte vectors and the last vectors are guarded
    - supported_archs [80, 86, 89, 90]; no MACA execution record
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_layer_norm.py
    - tests/ops/test_norm_compile.py
    tolerance: 'plain LayerNorm: atol=rtol 1e-5 fp32, 1e-3 fp16, 1e-2 bf16; large-offset fp32 uses atol=1e-1, rtol=5e-2'
    notes: Fixtures 1025x1152 bf16, 1025x1000 fp32 and 4x1020 fp32 exercise this body; tests read, not run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_norm.py (manifest LayerNormFwdOp cases); no result record
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Selected by refusal for unaligned narrow rows; do not force it for N divisible by 256 or N past its register width.
  evidence:
  - wiki
- id: layernorm-tileops-fused-add-fragment
  contract: layernorm-fused-add
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/norm/fused_add_norm.py
  code_sha256: 629d5af329a512e89406edd313d52c66014180105ef70cab1bc8f8680fab968b
  backend: hybrid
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
    - x, residual [*B, N]; weight and bias required [N]; both outputs y and residual_out are [*B, N]
    - N padded to 256 elements by the host with F.pad; padded copies of both rows and both affine tensors are allocated
    - FusedAddLayerNormKernel serves rows that FusedAddLayerNormHeldKernel refuses (queued past a thread's registers)
    - supported_archs [80, 86, 89, 90]; no MACA execution record
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_layer_norm.py
    - tests/ops/test_norm_compile.py
    tolerance: dtype defaults atol=rtol 1e-5 fp32, 1e-3 fp16, 1.6e-2 bf16
    notes: Fused-add fixtures cover N=3000, 6531, 12288 and far-from-zero rows; tests read, not run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_norm.py (manifest FusedAddLayerNormFwdOp cases); no result record
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Fragment fallback for queued rows past the held kernel's register budget.
  evidence:
  - wiki
- id: layernorm-tileops-fused-add-held
  contract: layernorm-fused-add
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/norm/fused_add_norm.py
  code_sha256: 629d5af329a512e89406edd313d52c66014180105ef70cab1bc8f8680fab968b
  backend: hybrid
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
    - x, residual [*B, N]; weight and bias required [N]; both outputs y and residual_out are [*B, N]
    - one CTA per row on arch < 90 (cluster = 1); SM90 may split a row across a cluster
    - N divisible by the widest 16-byte divisor that divides the row; the row is held in registers, with no host padding
    - supported_archs [80, 86, 89, 90]; no MACA execution record
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_layer_norm.py
    - tests/ops/test_norm_compile.py
    tolerance: dtype defaults atol=rtol 1e-5 fp32, 1e-3 fp16, 1.6e-2 bf16
    notes: Held-kernel fixtures include 4096- and 1536-wide rows, N=3000/32768, and far-from-zero rows; tests read, not run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_norm.py (manifest FusedAddLayerNormFwdOp cases); no result record
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Register-held path chosen when rows fit or SMs would otherwise idle; the fragment kernel takes the rest.
  evidence:
  - wiki
- id: layernorm-tileops-ada
  contract: layernorm-ada
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/norm/ada_layer_norm.py
  code_sha256: e2d5a05d47bd59bcd616700d8bacad031893bcec7dbe869e1b58990cb5a2dac6
  backend: hybrid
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
    - x, scale, shift [*B, N]; gate [*B, N] only for AdaLayerNormZeroFwdOp; all tensors in the input dtype
    - N padded to 256 for shared-memory copies; non-aligned N tested at 3000 and 1152
    - use_cp_async is forced false when is_maca(); supported_archs [80, 86, 89, 90]
    - no MACA execution record
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_ada_layer_norm.py
    - tests/ops/test_norm_compile.py
    tolerance: dtype defaults atol=rtol 1e-5 fp32, 1e-3 fp16, 1.6e-2 bf16; large-offset fp32 uses atol=1e-1, rtol=5e-2 with max_abs_err < 1
    notes: Fixtures cover AdaLN and AdaLN-Zero at N=4096/3000/1152, tail-M, 3-D and off-vector-boundary tensors; tests read, not run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_norm.py (manifest AdaLayerNormFwdOp and AdaLayerNormZeroFwdOp cases); no result record
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Only adaptive LayerNorm implementation in the corpus; caller supplies per-token modulation.
  evidence:
  - wiki
- id: layernorm-flashattn-csrc
  contract: layernorm
  repository: flashattn
  source_commit: 8f279843ce18cb5c1c9e695267e28060d0b6273c
  code_path: csrc/layer_norm/ln_api.cpp
  code_sha256: def884940bc47f2b481066be62fd9d588eab086d19e894e1c5a86b016d1439c0
  backend: cuda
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
    - dropout_add_ln_fwd/dropout_add_ln_bwd take contiguous 2-D [rows, cols]; H = cols, H % 8 == 0 and H <= 8192
    - hidden size rounds up to 256/512/1024 and selects one of the registered launchers for 256..8192
    - gamma [H] required; beta optional; input fp16/bf16/fp32, residual fp32 or input dtype, output = input dtype, compute fp32
    - residual_ adds x + residual into a new tensor; dropout, rowscale, colscale, x0_subset and z_subset are optional; is_rms_norm switches the same kernel to RMSNorm
    - 'NOT BUILT on MACA: csrc/layer_norm/setup.py calls nvcc and emits sm70/80/90; the top-level setup.py does not list this directory; no tests in the snapshot'
  correctness:
    status: unverified
    test_sources: []
    tolerance: none recorded; the pinned snapshot has no test for this extension
    notes: The directory is an Apex FastLayerNorm derivative vendored at root commit 3251083; b04811c only removed TODO comments and fixed a newline. Its README says it was tested on A100s and is no longer used upstream. No MACA build or run exists.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none in the snapshot; TileOPs uses flash_attn.ops.triton.layer_norm as a baseline, not this extension
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Only select if the caller builds the standalone dropout_layer_norm extension; do not assume the installed flash_attn wheel or the TileOPs target provides it.
  evidence:
  - wiki
- id: layernorm-mcoplib-indexer-k
  contract: layernorm-k-rope
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/indexer_norm_rope.cu
  code_sha256: f11be28d12c360f9752042670780d5177249baa9d4f40b85b35c5cab38d7ec57
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    shape_constraints:
    - indexer_norm_rope(q, k, z, qw, kw, kb, cos, sin, positions, head_dim, rotary_dim, eps, q_weight_bias); separate and packed [T, (QH+2KH)*D] entry points
    - head_dim must be 256; rotary_dim must be 16 (32 rotated dims); all tensors contiguous bf16; positions contiguous int32 [T]
    - 'K path is LayerNorm: mean = sum/256, variance = E[x^2] - mean^2, then k_weight + k_bias; Q path forces mean=0 and adds q_weight_bias, so it is RMS'
    - RoPE follows the affine transform on dims [0,32); Z is returned bit-exactly and is not normalized
    - 8 threads per head, 128 threads per block; vectorized RoPE when QH=16 and T>=512, packed values when T>=4096
  correctness:
    status: partial
    test_sources:
    - unit_test/test_indexer_norm_rope.py
    tolerance: max_abs <= 2 * 2^-7 * peak(bf16 reference) on q_out and k_out; z_out bitwise equal and same pointer
    notes: Tests cover tokens 1..8192, q_heads 4/16, q_weight_bias 0/1, 3-D inputs and packed vs separate calls; read, not executed here. The reference confirms the K mean subtraction and the Q zero-mean path. C600u benchmark CSV rows exist; no C500/C550 run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/mcoplib_mxbenchmark_ops.py registers indexer_norm_rope; benchmark/statistics/mcoplib_ops_performance_C600u.csv has C600u rows only
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Only for the fused indexer Q/K norm+RoPE entry; do not treat the Q path as LayerNorm.
  evidence:
  - wiki
claims:
- id: contract-layernorm
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/layernorm.md#L2
  note: '契约 layernorm（operator=layernorm）：semantics=y = weight * (x - mean(x, dim=-1)) / sqrt(var(x, dim=-1) + eps) + bias；match={"affine": "optional", "fused_add": false, "layout": "row-major", "mutation": "none"}；pending=[''epsilon_value'', ''weight_dtype'', ''cast_order'', ''input_stride'', ''variance_algorithm'', ''c550_execution'']；boundary=Not RMSNorm: mean subtraction is required; use kernel-rmsnorm for the no-mean contract. Not fused-add: use layernorm-fused-add when a residual is supplied. mcoplib has no standalone LayerNorm: its layernorm-named files are RMSNorm, and its only LayerNorm is fused into the indexer K path. No MACA execution is recorded.。仅适用于满足该边界与字段约束的调用；pending 未清不得外推。'
- id: contract-layernorm-fused-add
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/layernorm.md#L62
  note: '契约 layernorm-fused-add（operator=layernorm-fused-add）：semantics=r = x + residual; y = weight * (r - mean(r, dim=-1)) / sqrt(var(r, dim=-1) + eps) + bias; residual_out = r；match={"affine": true, "fused_add": true, "layout": "row-major", "mutation": "none", "residual_output": true}；pending=[''residual_dtype'', ''residual_stride'', ''in_place'', ''eps_value'', ''bias_optional'', ''cast_order'', ''c550_execution'']；boundary=residual_out is a new tensor; neither implementation performs the in-place residual update of fused_add_rms_norm. Not RMSNorm; use kernel-rmsnorm for the fused-add RMS contract. No MACA execution is recorded.。仅适用于满足该边界与字段约束的调用；pending 未清不得外推。'
- id: contract-layernorm-ada
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/layernorm.md#L91
  note: '契约 layernorm-ada（operator=layernorm-ada）：semantics=y = gate * (scale * (x - mean(x, dim=-1)) / sqrt(var(x, dim=-1) + eps) + shift); gate only for AdaLN-Zero；match={"affine": false, "fused_add": false, "gate": "optional", "layout": "row-major", "modulation": "per-token"}；pending=[''gate_semantics'', ''eps_value'', ''scale_shift_dtype'', ''cast_order'', ''c550_execution'']；boundary=Not plain LayerNorm: the caller supplies per-token modulation, and no [N] weight/bias affine is applied. Only a TileLang route exists. No MACA execution is recorded.。仅适用于满足该边界与字段约束的调用；pending 未清不得外推。'
- id: contract-layernorm-backward
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/layernorm.md#L112
  note: '契约 layernorm-backward（operator=layernorm-backward）：semantics=grad_x, grad_weight and grad_bias for weighted LayerNorm; flash-attn also returns grad_residual for the fused residual path；match={"affine": true, "fused_add": "optional", "layout": "row-major", "saved_stats": ["mu", "rsigma"]}；pending=[''grad_weight_accumulation'', ''in_place'', ''dropout'', ''c550_execution'']；boundary=Only the vendored flash-attn extension implements a LayerNorm backward; TileOPs has LayerNorm forward only, and mcoplib''s only LayerNorm is fused into the indexer K path and has no backward. The extension is not built by the pinned MACA package. No MACA execution is recorded.。仅适用于满足该边界与字段约束的调用；pending 未清不得外推。'
- id: contract-layernorm-k-rope
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/layernorm.md#L133
  note: '契约 layernorm-k-rope（operator=indexer-norm-rope）：semantics=per K head: k_n = (k - mean(k, D)) / sqrt(var(k, D) + eps) * k_weight + k_bias, then RoPE; per Q head: q_n = q / sqrt(mean(q^2, D) + eps) * (q_weight + q_weight_bias), then RoPE；match={"affine": true, "fused_add": false, "layout": "packed-head", "mean_subtraction": "k_path_only", "rope": "fused"}；pending=[''q_path_contract'', ''eps_value'', ''rope_layout'', ''head_dim'', ''c550_execution'']；boundary=Fused indexer operator, not a general LayerNorm: Q heads use the zero-mean RMS path, both Q and K receive RoPE, and only head_dim=256 with rotary_dim=16 is accepted. No standalone mcoplib LayerNorm exists. No C550 execution is recorded.。仅适用于满足该边界与字段约束的调用；pending 未清不得外推。'
- id: variant-layernorm-tileops-fragment
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-layernorm-tileops-fragment
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/norm/layer_norm.py (sha256 277dde17f91ea92e...)
  note: layernorm-tileops-fragment（contract=layernorm）：tileops-metax@916221870e09:src/tileops/_kernels/norm/layer_norm.py，sha256=277dde17f91ea92e...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：x [*B, *normalized_shape]; weight and bias optional [*normalized_shape] in the input dtype；N = prod(normalized_shape) padded to a 256-element multiple inside the kernel; non-aligned tails tested at N=3000 and N=1152；正确性=partial（Tests were read at the pin, not executed on this wiki host. Fixtures cover non-contiguous, 3-D, tail-M and affine-optional calls; no C550/C600 run exists.）；性能=unmeasured（不推断）；选择=supported（Default plain LayerNorm path; LayerNormWarpRowKernel takes the narrow rows this one pads.）。
- id: variant-layernorm-tileops-warp-row
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-layernorm-tileops-warp-row
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/norm/layer_norm_warp_row.py (sha256 8088880f6912fcff...)
  note: layernorm-tileops-warp-row（contract=layernorm）：tileops-metax@916221870e09:src/tileops/_kernels/norm/layer_norm_warp_row.py，sha256=8088880f6912fcff...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：x [*B, *normalized_shape]; weight and bias optional; one 32-lane group normalizes one row；refuses N % 256 == 0, N not divisible by the 16-byte vector width, and N > 1536 fp32 or N > 3840 fp16/bf16；正确性=partial（Fixtures 1025x1152 bf16, 1025x1000 fp32 and 4x1020 fp32 exercise this body; tests read, not run.）；性能=unmeasured（不推断）；选择=supported（Selected by refusal for unaligned narrow rows; do not force it for N divisible by 256 or N past its register width.）。
- id: variant-layernorm-tileops-fused-add-fragment
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-layernorm-tileops-fused-add-fragment
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/norm/fused_add_norm.py (sha256 629d5af329a512e8...)
  note: layernorm-tileops-fused-add-fragment（contract=layernorm-fused-add）：tileops-metax@916221870e09:src/tileops/_kernels/norm/fused_add_norm.py，sha256=629d5af329a512e8...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：x, residual [*B, N]; weight and bias required [N]; both outputs y and residual_out are [*B, N]；N padded to 256 elements by the host with F.pad; padded copies of both rows and both affine tensors are allocated；正确性=partial（Fused-add fixtures cover N=3000, 6531, 12288 and far-from-zero rows; tests read, not run.）；性能=unmeasured（不推断）；选择=supported（Fragment fallback for queued rows past the held kernel's register budget.）。
- id: variant-layernorm-tileops-fused-add-held
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-layernorm-tileops-fused-add-fragment
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/norm/fused_add_norm.py (sha256 629d5af329a512e8...)
  note: layernorm-tileops-fused-add-held（contract=layernorm-fused-add）：tileops-metax@916221870e09:src/tileops/_kernels/norm/fused_add_norm.py，sha256=629d5af329a512e8...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：x, residual [*B, N]; weight and bias required [N]; both outputs y and residual_out are [*B, N]；one CTA per row on arch < 90 (cluster = 1); SM90 may split a row across a cluster；正确性=partial（Held-kernel fixtures include 4096- and 1536-wide rows, N=3000/32768, and far-from-zero rows; tests read, not run.）；性能=unmeasured（不推断）；选择=supported（Register-held path chosen when rows fit or SMs would otherwise idle; the fragment kernel takes the rest.）。
- id: variant-layernorm-tileops-ada
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-layernorm-tileops-ada
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/norm/ada_layer_norm.py (sha256 e2d5a05d47bd59bc...)
  note: layernorm-tileops-ada（contract=layernorm-ada）：tileops-metax@916221870e09:src/tileops/_kernels/norm/ada_layer_norm.py，sha256=e2d5a05d47bd59bc...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：x, scale, shift [*B, N]; gate [*B, N] only for AdaLayerNormZeroFwdOp; all tensors in the input dtype；N padded to 256 for shared-memory copies; non-aligned N tested at 3000 and 1152；正确性=partial（Fixtures cover AdaLN and AdaLN-Zero at N=4096/3000/1152, tail-M, 3-D and off-vector-boundary tensors; tests read, not run.）；性能=unmeasured（不推断）；选择=supported（Only adaptive LayerNorm implementation in the corpus; caller supplies per-token modulation.）。
- id: variant-layernorm-flashattn-csrc
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/layernorm.md#L417-L433
  note: layernorm-flashattn-csrc（contract=layernorm）：flashattn@8f279843ce18:csrc/layer_norm/ln_api.cpp，sha256=def884940bc47f2b...。本地缺该 repository/commit 的固定源码，仅凭旧 Wiki 固定来源记录，未离线复核源码。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：dropout_add_ln_fwd/dropout_add_ln_bwd take contiguous 2-D [rows, cols]; H = cols, H % 8 == 0 and H <= 8192；hidden size rounds up to 256/512/1024 and selects one of the registered launchers for 256..8192；正确性=unverified（The directory is an Apex FastLayerNorm derivative vendored at root commit 3251083; b04811c only removed TODO comments and fixed a newline. Its README says it was tested on A100s and is no longer used upstream. No MACA bu）；性能=unmeasured（不推断）；选择=experimental（Only select if the caller builds the standalone dropout_layer_norm extension; do not assume the installed flash_attn wheel or the TileOPs target provides it.）。
- id: variant-layernorm-mcoplib-indexer-k
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-layernorm-mcoplib-indexer-k
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/indexer_norm_rope.cu (sha256 f11be28d12c360f9...)
  note: layernorm-mcoplib-indexer-k（contract=layernorm-k-rope）：mcoplib@39511c53f37e:op/indexer_norm_rope.cu，sha256=f11be28d12c360f9...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16']；形状约束：indexer_norm_rope(q, k, z, qw, kw, kb, cos, sin, positions, head_dim, rotary_dim, eps, q_weight_bias); separate and packed [T, (QH+2KH)*D] entry points；head_dim must be 256; rotary_dim must be 16 (32 rotated dims); all tensors contiguous bf16; positions contiguous int32 [T]；正确性=partial（Tests cover tokens 1..8192, q_heads 4/16, q_weight_bias 0/1, 3-D inputs and packed vs separate calls; read, not executed here. The reference confirms the K mean subtraction and the Q zero-mean path. C600u benchmark CSV r）；性能=unmeasured（不推断）；选择=supported（Only for the fused indexer Q/K norm+RoPE entry; do not treat the Q path as LayerNorm.）。
- id: local-variant-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - local-layernorm-tileops-fragment
  - local-layernorm-tileops-warp-row
  - local-layernorm-tileops-fused-add-fragment
  - local-layernorm-tileops-ada
  - local-layernorm-mcoplib-indexer-k
  - wiki
  locator: frontmatter variants + kernel-* snapshots
  note: 本地 git show 在固定 commit 校验 6/7 个变体文件存在且 code_sha256 与声明一致；1 个变体本地不可用（仅旧 Wiki 记录）：layernorm-flashattn-csrc(flashattn@8f279843)。此核对只证明源码文件身份，不代表硬件支持、数值正确性或性能；无 preferred。
- id: layernorm-name-trap
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-layernorm-mcoplib-indexer-k
  - local-layernorm-tileops-fragment
  - local-layernorm-tileops-warp-row
  locator: op/indexer_norm_rope.cu (39511c53)
  note: mcoplib 无独立 LayerNorm，layernorm 命名文件其实是 RMSNorm；唯一相关 indexer_norm_rope.cu 的 K 走 LayerNorm（head_dim=256/rotary_dim=16 全 bf16 contiguous），Q 走零均值 RMS，Z 不归一化按位返回；TileOPs warp-row 拒绝 N%256==0/未 16B 对齐/超寄存器上限。
- id: layernorm-fused-add-gap
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-layernorm-tileops-fused-add-fragment
  - repo-flashattn-readme
  locator: wiki/kernels/layernorm.md#L417-L433
  note: layernorm-fused-add 返回新 residual_out，不是原位 residual 更新（与 rmsnorm fused-add 不同）；fragment 通过 host F.pad 到 256 并复制 rows/affine；flashattn csrc LayerNorm 为 Apex 衍生物，setup 用 nvcc/发 sm70-90，顶层未构建且无测试。
- id: layernorm-boundary
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - sdk-maca-3-8-2-6
  locator: wiki/kernels/layernorm.md#L384-L416
  note: 7 变体 correctness partial/unverified，测试读而未运行；flashattn pin 本地缺失；无 MACA 执行记录、无性能数据、C550/C600 未验证，不给 preferred。
---
# LayerNorm and fused LayerNorm on MACA

## 核心结论

- LayerNorm 与 RMSNorm 不同：`layernorm` 契约必须做均值减法（y = weight*(x-mean)/sqrt(var+eps)+bias），RMSNorm 无均值；`layernorm-fused-add` 返回新 residual_out，两实现都不做 fused_add_rms_norm 的原位 residual 更新；`layernorm-ada` 用 per-token scale/shift/gate（AdaLN-Zero gate），无 [N] weight/bias；`layernorm-backward` 仅 flashattn vendored extension 有；`layernorm-k-rope` 是融合 indexer 特化，K 走 LayerNorm、Q 走零均值 RMS 且 head_dim=256/rotary_dim=16。
- mcoplib 名称陷阱：mcoplib 没有独立 LayerNorm，layernorm 命名文件实际是 RMSNorm；唯一相关的是 fused indexer K path `op/indexer_norm_rope.cu`，不能把它当通用 LayerNorm，也不能把 Q path 当 LayerNorm。
- TileOPs 变体：fragment（N 补到 256 倍数处理非对齐尾）、warp-row（32-lane group 每行；拒绝 N%256==0、N 未按 16B 对齐、N 超寄存器上限）、fused-add fragment（host F.pad 到 256，padding 复制 rows/affine）与 held（每 CTA 一行，arch<90 cluster=1；SM90 可拆行）；Ada 支持 AdaLN/AdaLN-Zero，`use_cp_async` 在 is_maca() 被强制 false。
- flashattn `csrc/layer_norm` 是 Apex FastLayerNorm 衍生物，仅在 root commit 3251083 vendor；setup 调 nvcc 发 sm70/80/90，顶层 setup.py 不含该目录，MACA 未构建、无测试；is_rms_norm 开关可切 RMSNorm。
- 旧 Wiki 记录所有 correctness=partial/unverified（测试只读未运行）；无 C550/C600 运行，无性能结果。

## 适用条件与反例

- 需要均值减法时用 LayerNorm，不用 RMSNorm 文件；需要 fused-add 时注意两变体返回新的 residual_out，不执行原位 residual 更新。
- TileOPs warp-row 只适合它声称的窄/非对齐行；N%256==0、未按 16B 对齐或超寄存器宽度会被拒绝，不要强制用于 N=8192 等 fragment 路径。
- `layernorm-backward` 需要自行构建 flashattn 独立 extension（MACA setup 用 nvcc 生成 NVIDIA 目标，未在顶层构建）；不要假设已安装 flash_attn wheel 提供该扩展。
- mcoplib indexer K 仅在 head_dim=256、rotary_dim=16、全 bf16 contiguous 且 positions int32 下有效；Z 不归一化并按位返回，不能作为通用 LayerNorm。C550 无验证，无 preferred。

## 契约与变体核对

| contract | operator | match / pending / boundary | 说明 |
|---|---|---|---|
| `layernorm` | `layernorm` | `match={"affine": "optional", "fused_add": false, "layout": "row-major", "mutation": "none"}`; `pending=['epsilon_value', 'weight_dtype', 'cast_order', 'input_stride', 'variance_algorithm', 'c550_execution']`; boundary=Not RMSNorm: mean subtraction is required; use kernel-rmsnorm for the no-mean contract. Not fused-add: use layernorm-fused-add when a residual is supplied. mcoplib has no standalone LayerNorm: its layernorm-named files are RMSNorm, and its only LayerNorm is fused into the indexer K path. No MACA execution is recorded. | y = weight * (x - mean(x, dim=-1)) / sqrt(var(x, dim=-1) + eps) + bias |
| `layernorm-fused-add` | `layernorm-fused-add` | `match={"affine": true, "fused_add": true, "layout": "row-major", "mutation": "none", "residual_output": true}`; `pending=['residual_dtype', 'residual_stride', 'in_place', 'eps_value', 'bias_optional', 'cast_order', 'c550_execution']`; boundary=residual_out is a new tensor; neither implementation performs the in-place residual update of fused_add_rms_norm. Not RMSNorm; use kernel-rmsnorm for the fused-add RMS contract. No MACA execution is recorded. | r = x + residual; y = weight * (r - mean(r, dim=-1)) / sqrt(var(r, dim=-1) + eps) + bias; residual_out = r |
| `layernorm-ada` | `layernorm-ada` | `match={"affine": false, "fused_add": false, "gate": "optional", "layout": "row-major", "modulation": "per-token"}`; `pending=['gate_semantics', 'eps_value', 'scale_shift_dtype', 'cast_order', 'c550_execution']`; boundary=Not plain LayerNorm: the caller supplies per-token modulation, and no [N] weight/bias affine is applied. Only a TileLang route exists. No MACA execution is recorded. | y = gate * (scale * (x - mean(x, dim=-1)) / sqrt(var(x, dim=-1) + eps) + shift); gate only for AdaLN-Zero |
| `layernorm-backward` | `layernorm-backward` | `match={"affine": true, "fused_add": "optional", "layout": "row-major", "saved_stats": ["mu", "rsigma"]}`; `pending=['grad_weight_accumulation', 'in_place', 'dropout', 'c550_execution']`; boundary=Only the vendored flash-attn extension implements a LayerNorm backward; TileOPs has LayerNorm forward only, and mcoplib's only LayerNorm is fused into the indexer K path and has no backward. The extension is not built by the pinned MACA package. No MACA execution is recorded. | grad_x, grad_weight and grad_bias for weighted LayerNorm; flash-attn also returns grad_residual for the fused residual path |
| `layernorm-k-rope` | `indexer-norm-rope` | `match={"affine": true, "fused_add": false, "layout": "packed-head", "mean_subtraction": "k_path_only", "rope": "fused"}`; `pending=['q_path_contract', 'eps_value', 'rope_layout', 'head_dim', 'c550_execution']`; boundary=Fused indexer operator, not a general LayerNorm: Q heads use the zero-mean RMS path, both Q and K receive RoPE, and only head_dim=256 with rotary_dim=16 is accepted. No standalone mcoplib LayerNorm exists. No C550 execution is recorded. | per K head: k_n = (k - mean(k, D)) / sqrt(var(k, D) + eps) * k_weight + k_bias, then RoPE; per Q head: q_n = q / sqrt(mean(q^2, D) + eps) * (q_weight + q_weight_bias), then RoPE |

| variant | contract | repo@commit | path | correctness | performance | selection | 本地源码核对 |
|---|---|---|---|---|---|---|---|
| `layernorm-tileops-fragment` | `layernorm` | tileops-metax@`916221870e09` | `src/tileops/_kernels/norm/layer_norm.py` | partial | unmeasured | supported | 本地 git show 哈希一致 |
| `layernorm-tileops-warp-row` | `layernorm` | tileops-metax@`916221870e09` | `src/tileops/_kernels/norm/layer_norm_warp_row.py` | partial | unmeasured | supported | 本地 git show 哈希一致 |
| `layernorm-tileops-fused-add-fragment` | `layernorm-fused-add` | tileops-metax@`916221870e09` | `src/tileops/_kernels/norm/fused_add_norm.py` | partial | unmeasured | supported | 本地 git show 哈希一致 |
| `layernorm-tileops-fused-add-held` | `layernorm-fused-add` | tileops-metax@`916221870e09` | `src/tileops/_kernels/norm/fused_add_norm.py` | partial | unmeasured | supported | 本地 git show 哈希一致 |
| `layernorm-tileops-ada` | `layernorm-ada` | tileops-metax@`916221870e09` | `src/tileops/_kernels/norm/ada_layer_norm.py` | partial | unmeasured | supported | 本地 git show 哈希一致 |
| `layernorm-flashattn-csrc` | `layernorm` | flashattn@`8f279843ce18` | `csrc/layer_norm/ln_api.cpp` | unverified | unmeasured | experimental | 本地不可用（旧 Wiki 记录） |
| `layernorm-mcoplib-indexer-k` | `layernorm-k-rope` | mcoplib@`39511c53f37e` | `op/indexer_norm_rope.cu` | partial | unmeasured | supported | 本地 git show 哈希一致 |

## 证据与验证边界

- 本地 git show 核对 TileOPs 91622187（fragment/warp-row/fused-add/ada）、mcoplib 39511c53 (`op/indexer_norm_rope.cu`) 变体文件存在且 sha256 一致；flashattn 8f279843 本地缺 pin，仅旧 Wiki 记录。
- 旧 Wiki `wiki/kernels/layernorm.md`、`sources/docs/mcoplib-operator-manual.md` 与 commit 记录描述契约/实现/测试（2026-11-30）；本仓未运行。
- 所有变体 performance=unmeasured。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/layernorm.md#L1-L718)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：所有 7 变体 correctness partial/unverified，测试只读未运行；flashattn csrc 未在 MACA 构建且本地缺 pin；各契约 pending 项（epsilon/cast_order/input_stride/c550_execution 等）未清；C550/C600 未验证；mcoplib 无独立 LayerNorm；无性能数据/无 preferred。

## 详细技术参考（固定旧 Wiki 快照）

## Overview

LayerNorm normalizes each row by its own mean and variance:

```text
y = weight * (x - mean(x, dim=-1)) / sqrt(var(x, dim=-1) + eps) + bias
```

The mean subtraction is the contract boundary with
[kernel-rmsnorm](rmsnorm.md): RMSNorm divides by the root mean square and
never subtracts a mean. A fused LayerNorm variant adds a residual before the
statistics; a quantized-output variant would write low-precision codes, but no
standalone LayerNorm implementation in this corpus does that.

At the pinned commits, true standalone LayerNorm exists in two places:

- **TileOPs-Metax** at `916221870e092fff9c2219ef7d15f2e52299e141`: five
  TileLang forward kernels (plain block/fragment, warp-row, fused-add
  fragment, fused-add held, Ada/Ada-Zero).
- **flashattn** at `8f279843ce18cb5c1c9e695267e28060d0b6273c`: a vendored
  Apex FastLayerNorm extension under `csrc/layer_norm/` with forward,
  backward, dropout, residual and parallel-residual paths. It is not wired
  into the MACA build.

mcoplib at `39511c53f37e309128284b5fd0097cbe3ee721de` has no standalone
LayerNorm. Six files with `layernorm` in their names implement RMSNorm; see
[the name trap](#the-mcoplib-name-trap). There is one fused exception:
`op/indexer_norm_rope.cu` computes a true per-head mean/variance LayerNorm
for the K path, forces mean=0 on the Q path, and applies RoPE to both. The
mcoplib operator manual has no LayerNorm page: its normalization pages 012,
014, 024, 025, 051, 052 and 182 are all RMSNorm variants
(`doc-mcoplib-operator-manual`).

## Contract routing

| Caller condition | Contract | Candidate variants | Check before use |
|---|---|---|---|
| Plain LayerNorm, optional weight/bias | `layernorm` | `layernorm-tileops-fragment`, `layernorm-tileops-warp-row`, `layernorm-flashattn-csrc` | weight/bias presence, epsilon, dtype, contiguity, whether the extension was built |
| Residual supplied; caller wants `y` and `x + residual` | `layernorm-fused-add` | `layernorm-tileops-fused-add-fragment`, `layernorm-tileops-fused-add-held`, `layernorm-flashattn-csrc` | residual is not updated in place; bias optionality; epsilon default 1e-6 |
| Per-token scale/shift, optional gate | `layernorm-ada` | `layernorm-tileops-ada` | gate is required only for AdaLN-Zero; modulation tensors are caller-computed |
| Backward for weighted LayerNorm | `layernorm-backward` | `layernorm-flashattn-csrc` | saved fp32 `mu`/`rsigma`; extension build |
| Per-head K LayerNorm + affine + RoPE, Q heads on the zero-mean path | `layernorm-k-rope` | `layernorm-mcoplib-indexer-k` | head_dim=256, rotary_dim=16, bf16, K-only mean subtraction |
| LayerNorm plus quantized output | no contract in this corpus | none | the mcoplib `layernorm*quant*` files are RMSNorm, not LayerNorm |
| RMSNorm, no mean subtraction | see [kernel-rmsnorm](rmsnorm.md) | RMSNorm page | do not use any entry on this page |

`query.py --operator layernorm --contract fused_add=false` returns the plain
contract; `--operator layernorm-fused-add --contract mutation=none` returns
the fused-add contract; `--operator layernorm-ada` returns the adaptive
contract. Each prints its matched variants and pending fields.

## Pins and variants

All TileOPs variants are at tileops-metax
`916221870e092fff9c2219ef7d15f2e52299e141`; the flashattn variant is at
`8f279843ce18cb5c1c9e695267e28060d0b6273c`; `layernorm-mcoplib-indexer-k`
is at mcoplib `39511c53f37e309128284b5fd0097cbe3ee721de`. Every SHA256
below is the digest of the file at that commit.

| Variant | Code path | SHA256 |
|---|---|---|
| `layernorm-tileops-fragment` | `src/tileops/_kernels/norm/layer_norm.py` | `277dde17f91ea92ed55febf51e4f14f51b8ae7bd67cc02ca34f9a2c8a2098ab5` |
| `layernorm-tileops-warp-row` | `src/tileops/_kernels/norm/layer_norm_warp_row.py` | `8088880f6912fcff4f1d5fd8ff228b937b80764f3160747eca6d6a14df1ae158` |
| `layernorm-tileops-fused-add-fragment` | `src/tileops/_kernels/norm/fused_add_norm.py` | `629d5af329a512e89406edd313d52c66014180105ef70cab1bc8f8680fab968b` |
| `layernorm-tileops-fused-add-held` | `src/tileops/_kernels/norm/fused_add_norm.py` | `629d5af329a512e89406edd313d52c66014180105ef70cab1bc8f8680fab968b` |
| `layernorm-tileops-ada` | `src/tileops/_kernels/norm/ada_layer_norm.py` | `e2d5a05d47bd59bcd616700d8bacad031893bcec7dbe869e1b58990cb5a2dac6` |
| `layernorm-flashattn-csrc` | `csrc/layer_norm/ln_api.cpp` | `def884940bc47f2b481066be62fd9d588eab086d19e894e1c5a86b016d1439c0` |
| `layernorm-mcoplib-indexer-k` | `op/indexer_norm_rope.cu` | `f11be28d12c360f9752042670780d5177249baa9d4f40b85b35c5cab38d7ec57` |

The two fused-add records share one file because the fragment and held
kernels are classes `FusedAddLayerNormKernel` and
`FusedAddLayerNormHeldKernel` in that file, selected by a refusal rule.

## MACA implementations

### TileOPs-Metax

**Plain LayerNorm.** `LayerNormKernel` holds a row block in a register
fragment, pads the row to 256 elements, and reduces mean and centered
variance with `T.reduce_sum`. A partial-per-thread shared-memory walk is used
when the grid oversubscribes the device and each thread would own at least 64
elements; otherwise the fragment is reduced directly. The code is explicit
that padding zeros contribute zero to the mean and are masked out of the
centered variance:

```python
# src/tileops/_kernels/norm/layer_norm.py:140-153 @ 916221870e09, excerpt
T.reduce_sum(x_f32, acc, dim=1)
for i in T.Parallel(block_m):
    mean_val[i] = acc[i] / float(N)

for i, j in T.Parallel(block_m, N_padded):
    x_f32[i, j] = T.if_then_else(
        j < N,
        (x_f32[i, j] - mean_val[i]) * (x_f32[i, j] - mean_val[i]),
        0.0,
    )

T.reduce_sum(x_f32, acc, dim=1)
for i in T.Parallel(block_m):
    rstd[i] = T.rsqrt(acc[i] / float(N) + eps)
```

`LayerNormWarpRowKernel` is the narrow-row alternative: one 32-lane group per
row, 16-byte vector loads, and a shuffle butterfly over the partial sums. It
refuses rows divisible by 256, rows not divisible by the vector width, and
rows wider than 1536 fp32 or 3840 fp16/bf16 elements.

**Fused add.** `FusedAddLayerNormKernel` adds `x + residual` in the storage
dtype, writes `residual_out`, computes the shifted mean and centered variance
in fp32, and writes `y`. It pads N to 256 on the host with `F.pad`, including
copies of weight and bias. `FusedAddLayerNormHeldKernel` instead holds the row
in registers with one CTA per row on arch < 90; its cluster split is gated on
SM90 and therefore does not activate on a C500-class target. Both return
`(y, residual_out)`. Commit `987134ed35cf` records the fix that subtracts a
row element before the fused-add statistics to avoid cancellation.

**Adaptive LayerNorm.** `AdaLayerNormKernel` applies caller-supplied per-token
scale and shift, and `AdaLayerNormZeroKernel` adds a per-token gate. The only
explicit MACA branch in these kernels is
`use_cp_async = False if is_maca() else ...`, which disables the cp.async
prefetch of the modulation tensors on MACA; non-aligned rows use predicated
loads.

All five TileOPs kernels declare `supported_archs: [80, 86, 89, 90]`. The
C500 target reports compute capability 8.0 (`exp-c500-device-query`), so arch
80 admits them; no MACA execution record exists. The plain and fused-add
kernels have no `is_maca()` branch of their own.

### flash-attn vendored extension

`csrc/layer_norm/ln_api.cpp` exposes `dropout_add_ln_fwd`/`_bwd` and
`dropout_add_ln_parallel_residual_fwd`/`_bwd`, registered in a
`dropout_layer_norm` extension. It computes Welford mean and centered
variance and applies the textbook formula, with a switch that turns the same
kernel into RMSNorm:

```cuda
// csrc/layer_norm/ln_fwd_kernels.cuh @ 8f279843, ln_fwd_kernel
compute_t rs = rsqrtf(m2 * params.inverse_cols + params.epsilon
                      + (!params.is_rms_norm ? 0.f : mu * mu));
// ...
compute_t y_ij = compute_t(
    rs * (xf[it * NUM_ELTS + jt] - (!params.is_rms_norm ? mu : 0.f)));
```

The Python wrapper is `flash_attn/ops/layer_norm.py`, which imports the
`dropout_layer_norm` module. The extension's own `setup.py` hardcodes nvcc,
CUDA 12.1 and `sm_70/sm_80/sm_90`; the repository's top-level `setup.py` does
not build `csrc/layer_norm`. The extension README says it was tested only on
A100s and is no longer used by upstream flash-attention, which moved to a
Triton implementation. The root commit `3251083` vendored it; `b04811c`, its
only later change in the snapshot, removes TODO comments and adds a missing
trailing newline across 19 files and adds no MACA branch. Treat it as
source-only on MACA.

### mcoplib fused indexer exception

`op/indexer_norm_rope.cu` is the only mcoplib source that subtracts a mean.
It normalizes packed per-head Q/K tensors for the indexer, then applies RoPE
to both. The K path is a true LayerNorm over `head_dim=256`; the Q path sets
`mean=0`, so it is the RMS form:

```cuda
// op/indexer_norm_rope.cu @ 39511c53, indexer_norm_rope_kernel
float const mean = is_q ? 0.0f : sum / static_cast<float>(kHeadDim);
// Match the official deployed LayerNorm reduction: E[x^2] - E[x]^2.
float const variance = sum_sq / static_cast<float>(kHeadDim) -
                       (is_q ? 0.0f : mean * mean);
float const rstd = rsqrtf(variance + eps);
// ...
values[i] = (values[i] - mean) * rstd *
            (w + (is_q ? q_weight_bias : 0.0f));
if (!is_q) { values[i] += target_to_float<bfloat16>(kbi); }
```

The host restricts `head_dim` to 256 and `rotary_dim` to 16 (32 rotated
dims), takes contiguous bf16 tensors and int32 positions, and exposes
separate and packed entry points. This is a fused Q/K norm+RoPE operator,
not a general LayerNorm: the Q path is RMS, both paths get RoPE, and there
is no backward. The contract is `layernorm-k-rope`, not `layernorm`.

### The mcoplib name trap

These files at mcoplib `39511c53f37e309128284b5fd0097cbe3ee721de` have
`layernorm` in the filename but implement RMSNorm: they accumulate `x*x`,
never `x - mean`, and apply `rsqrt(mean(x^2)+eps)`.

| File | Exported symbol | Arithmetic |
|---|---|---|
| `op/vllm/layernorm_kernels.cu` | `rms_norm`, `fused_add_rms_norm` | RMSNorm, zero-centered weight option |
| `op/vllm/layernorm_quant_kernels.cu` | `rms_norm_static_fp8_quant`, `fused_add_rms_norm_static_fp8_quant` | RMSNorm + static FP8 |
| `op/vllm/quantization/fused_kernels/fused_layernorm_dynamic_per_token_quant.cu` | `rms_norm_dynamic_per_token_quant`, `rms_norm_per_block_quant` | RMSNorm + dynamic per-token/per-block quant |
| `op/sglang/csrc/elementwise/fused_layernorm_dynamic_per_group_quant.cu` | `rms_norm_dynamic_per_group_quant` | RMSNorm + per-128-group quant |
| `op/sglang/csrc/elementwise/fused_layernorm_dynamic_per_token_quant_custom.cu` | `rms_norm_dynamic_per_token_quant_custom` | RMSNorm + per-token quant |
| `op/fused_add_layernorm_per_token_quant_padding_output.cu` | `fused_add_rms_norm_dynamic_per_token_quant_padding_output` | residual + RMSNorm + quant, padded output |

File digests at the same commit (for rejection by exact pin):

```text
de515ef378c8efef4843557e2593fbb9418f11070c434a0c62d4e331207841af  op/vllm/layernorm_kernels.cu
d83158b5879a7c0368ef8dad461fadeeb71d0ab033edefe33d4db21667dd9641  op/vllm/layernorm_quant_kernels.cu
1acec973d985877905e5751bd12b647e29880443eb6fe2230f937c101da69055  op/vllm/quantization/fused_kernels/fused_layernorm_dynamic_per_token_quant.cu
9ca6a857b138348731212329e0e0a11ed3d026f3f2141e059f102e31e1aeafa5  op/sglang/csrc/elementwise/fused_layernorm_dynamic_per_group_quant.cu
fc80622f8a71750832c5fc4a283362e9c91ef28fe7b82a44336268dd97effc4f  op/sglang/csrc/elementwise/fused_layernorm_dynamic_per_token_quant_custom.cu
45b1e2475dae6561ec0ccd3812ddb943f0ebb3cbcd417ae46e7c942e94ff0568  op/fused_add_layernorm_per_token_quant_padding_output.cu
```

These six are RMSNorm variants; route them through
[kernel-rmsnorm](rmsnorm.md) and [kernel-quantization](quantization.md), not
through the LayerNorm contracts. `op/indexer_norm_rope.cu` is the separate
fused K-path exception described above.

## Correctness and tests

All test sources below were read at the pin, not executed on this wiki host.
No C550 or C600 run exists for any variant.

| Variant | Test source | Reference | Tolerance |
|---|---|---|---|
| `layernorm-tileops-fragment`, `layernorm-tileops-warp-row` | `tests/ops/test_layer_norm.py` | `torch.nn.functional.layer_norm` in fp32 | fp32 1e-5, fp16 1e-3, bf16 1e-2 (atol=rtol); large-offset fp32 atol=1e-1, rtol=5e-2, max_abs_err < 1 |
| `layernorm-tileops-fused-add-fragment`, `layernorm-tileops-fused-add-held` | `tests/ops/test_layer_norm.py` | fp32 add then `F.layer_norm` | dtype defaults: fp32 1e-5, fp16 1e-3, bf16 1.6e-2 (atol=rtol) |
| `layernorm-tileops-ada` | `tests/ops/test_ada_layer_norm.py` | `F.layer_norm` then per-token scale/shift/gate | dtype defaults: fp32 1e-5, fp16 1e-3, bf16 1.6e-2 |
| `layernorm-flashattn-csrc` | none in snapshot | upstream Apex reference only | not recorded |
| `layernorm-mcoplib-indexer-k` | `unit_test/test_indexer_norm_rope.py` | fp32 K mean/variance, fp32 Q RMS, then RoPE | max_abs <= 2 * 2^-7 * peak; z_out bitwise equal |

TileOPs coverage includes aligned 4096/8192 rows, non-power-of-two N=3000,
5120, 1152 and 1000, tail-M rows, non-contiguous slices, 3-D inputs,
off-vector-boundary base pointers, affine-optional calls, and adversarial
large-offset/low-variance rows. `tests/ops/test_norm_conformance.py` checks
`normalized_shape` handling; `tests/ops/test_norm_compile.py` compiles each
norm op. The plain LayerNorm tests are the only ones that use a dedicated
tolerance table; fused-add and Ada fall back to the workload dtype defaults.
The indexer test compares against an fp32 reference that performs the K
mean/variance subtraction explicitly and keeps the Q path zero-mean, then
checks `z_out` by bitwise equality and pointer identity.

## Performance evidence

No C500/C550 benchmark record exists for any LayerNorm variant, and
`performance_claims` is empty. The harness inputs are:

- TileOPs `benchmarks/ops/bench_norm.py`, which builds cases from the
  manifest `LayerNormFwdOp`, `FusedAddLayerNormFwdOp`, `AdaLayerNormFwdOp`
  and `AdaLayerNormZeroFwdOp` rows. Its baselines are flaggems `layer_norm`,
  flashinfer `layernorm` and `flash_attn.ops.triton.layer_norm`; the snapshot
  contains no timing results and no MACA run.
- flashattn has no benchmark for `csrc/layer_norm` in the pinned snapshot.
- mcoplib has no standalone LayerNorm benchmark; its fused indexer op has
  C600u CSV rows only (`benchmark/statistics/mcoplib_ops_performance_C600u.csv`),
  outside the C500/C550 target scope.

Do not transfer the RMSNorm bandwidth numbers from
`exp-c500-mcoplib-rms-norm` to this page; those kernels do not subtract a
mean.

## Known issues and traps

- **Filename does not imply LayerNorm.** The six mcoplib files above are
  RMSNorm. Selecting one for a LayerNorm contract silently omits the mean
  term. See [pattern-silent-wrong-answer](../runbooks/silent-wrong-answer.md).
  The exception is `op/indexer_norm_rope.cu`: its K path subtracts a mean,
  but its Q path does not and both paths apply RoPE, so it satisfies
  `layernorm-k-rope`, not `layernorm`.
- **mcoplib's only true LayerNorm is fused.** `op/indexer_norm_rope.cu` is
  per-head (head_dim=256), bf16-only, always applies RoPE, and has no
  counterpart for a full hidden row. Do not use it as a general LayerNorm
  replacement.
- **The flash-attn extension is not built on MACA.** It is upstream Apex
  code with an NVIDIA-only `setup.py`; the top-level MACA build does not
  include it and the snapshot has no tests. Availability in the installed
  `flash_attn` wheel is not evidence that `dropout_layer_norm` exists.
- **`is_rms_norm=true` reuses the flash-attn API.** The same `ln_fwd_kernel`
  computes RMSNorm when the flag is set; do not call that path LayerNorm.
- **No in-place residual update.** Both fused-add routes return a new
  `residual_out`; the input residual tensor is unchanged. A caller that needs
  the `residual <- x + residual` side effect of `fused_add_rms_norm` must
  copy or change the contract.
- **Epsilon defaults differ.** TileOPs plain and Ada default to 1e-5;
  `FusedAddLayerNormFwdOp` defaults to 1e-6 to match flash-attn's
  `layer_norm_fn`; the flash-attn extension always takes the caller's value.
- **TileOPs arch gate is 80/86/89/90.** The C500 target reports 8.0, so the
  gate admits the kernels, but that is a selection fact, not an execution
  result. C550 is family-inherited from C500; there is no C550 host or run.
- **The warp-row body has strict refusals.** N divisible by 256, N not
  divisible by the vector width, or N past 1536 fp32 / 3840 fp16-bf16 falls
  back to the fragment kernel; forcing it outside those bounds is a contract
  violation.
- **Fused-add fragment padding is a host allocation.** N is padded to 256
  with `F.pad`, which allocates padded rows, weight and bias. The held kernel
  avoids that copy but requires a register fit.
- **No LayerNorm + quantized output exists.** All quantized-output
  normalization kernels in the corpus are RMSNorm; see
  [kernel-quantization](quantization.md) for the quant contracts.
- **The active upstream flash-attn LayerNorm is Triton.** The pinned fork
  still carries `flash_attn/ops/triton/layer_norm.py`, which TileOPs uses as
  a reference/baseline; no MACA execution record for it is captured here.

## Related pages

- [kernel-rmsnorm](rmsnorm.md) — the no-mean contract and its fused-add form.
- [kernel-quantization](quantization.md) — the RMSNorm + quant kernels that
  use `layernorm` in their filenames.
- [kernel-rope](rope.md) — the RoPE that follows the fused indexer K-path
  normalization.
- [technique-wave-reduction](../optimizations/wave-reduction.md) — row
  reduction state, 64-lane wave and 16-lane subgroup behavior.
- [technique-vectorized-loads](../optimizations/vectorized-loads.md) —
  16-byte vector access used by both implementations.
- [technique-elementwise-fusion](../optimizations/elementwise-fusion.md) —
  residual add and affine transform fusion.
- [hw-c500](../../../metax/hardware/guides/c500.md), [hw-c550](../../../metax/hardware/guides/c550.md) — target
  properties; C550 evidence is family-inherited.
- [flash-attention](flash-attention.md) — the surrounding flash-attn port.

## Sources

- `repo-tileops-readme` — TileOPs-Metax pin `91622187`, manifest/status
  context and MACA wiring caveats.
- `repo-flashattn-readme` — flashattn pin `8f279843`, repo inventory and
  build context used to check whether `csrc/layer_norm` is wired in.
- `repo-mcoplib-readme` — mcoplib pin `39511c53` and the operator inventory.
- `doc-mcoplib-operator-manual` — 197 pages; its normalization pages are
  RMSNorm, with no LayerNorm page.
- `commit-tileops-metax-987134ed35cf` — fused-add LayerNorm statistics fix
  that subtracts a row element before the reduction.
- `commit-flashattn-3251083f4baa` — root import that vendors
  `csrc/layer_norm`.
- `commit-flashattn-b04811c0e4c5` — the only later change to
  `csrc/layer_norm` in the snapshot: comment removals and a newline fix.
- `commit-mcoplib-39511c53f37e` — pin for every mcoplib file and digest in
  the name-trap table and for the fused indexer K-path LayerNorm.
- `exp-c500-device-query` — C500 compute capability 8.0, 64-thread wave,
  104 APs, 64 KiB shared memory per AP.
- `sdk-maca-3-8-2-6` — local SDK/compiler environment and the absence of a
  C550 host.

## 相关卡与参考

- 旧 Wiki 固定来源：`wiki/kernels/layernorm.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, normalization, layernorm, kernel-fusion, elementwise-fusion, vectorized-loads, wave-reduction, warp-shuffle, occupancy-tuning, test, benchmark-suite。
