---
type: Operator
title: Linear attention (DeltaNet, GDN, KDA, GLA) on MACA
description: MACA 线性注意力（DeltaNet/GDN/KDA/GLA）：8 个跨 mcoplib/TileOPs 变体、C500/xcore1000 专用镜像、orphan MACA 文件、KDA CUDA 路径与验证边界。
tags:
- task.lookup
- task.implementation
- topic.attention
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/linear-attention.md#L1-L534
  locator: wiki/kernels/linear-attention.md
  role: reference
- key: doc-mcoplib-operator-manual
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-operator-manual.md#L1-L33
  locator: sources/docs/mcoplib-operator-manual.md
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
- key: commit-mcoplib-39511c53f37e
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/39511c53f37e.md#L1-L766
  locator: sources/commits/mcoplib/39511c53f37e.md
  role: reference
- key: commit-tileops-metax-1539e91bfa0a
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/1539e91bfa0a.md#L1-L45
  locator: sources/commits/tileops-metax/1539e91bfa0a.md
  role: reference
- key: commit-tileops-metax-38344c5b8f25
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/38344c5b8f25.md#L1-L47
  locator: sources/commits/tileops-metax/38344c5b8f25.md
  role: reference
- key: local-la-mcoplib-delta-chunk
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L1-L1684
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: local-la-mcoplib-sigmoid-gating
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_sigmoid_gating_delta_rule_update_native.cu#L1-L1569
  locator: op/fused_sigmoid_gating_delta_rule_update_native.cu
  role: implementation
- key: local-la-mcoplib-kda
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/kimi_k3/fused_kda_decode_kernel.cu#L1-L1176
  locator: op/vllm/kimi_k3/fused_kda_decode_kernel.cu
  role: implementation
- key: local-la-mcoplib-gdn
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/gdn/fused_gdn_decode_kernel.cu#L1-L600
  locator: op/vllm/gdn/fused_gdn_decode_kernel.cu
  role: implementation
- key: local-la-tileops-deltanet-bwd-maca
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/linear_attention/deltanet/deltanet_bwd_maca.py#L1-L592
  locator: src/tileops/_kernels/linear_attention/deltanet/deltanet_bwd_maca.py
  role: implementation
- key: local-la-tileops-gdn-dense-maca
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/linear_attention/gdn/dense_maca.py#L1-L681
  locator: src/tileops/_kernels/linear_attention/gdn/dense_maca.py
  role: implementation
- key: local-la-tileops-kda-cuda
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/linear_attention/kda/decode.py#L1-L161
  locator: src/tileops/_kernels/linear_attention/kda/decode.py
  role: implementation
- key: local-la-tileops-gla-fwd-maca
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/linear_attention/deltanet/gla/gla_fwd_maca.py#L1-L756
  locator: src/tileops/_kernels/linear_attention/deltanet/gla/gla_fwd_maca.py
  role: implementation
aliases:
- kernel-linear-attention
- linear-attention
- deltanet
- gated-delta-net
- kda
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
contracts: []
variants:
- id: la-mcoplib-delta-chunk
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/chunk_gated_delta_rule_fwd_h_native.cu
  code_sha256: e402f0205ea2c2c9ccc9e56fc7187877c412284304c8f493f859c24245ea56c1
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    shape_constraints:
    - chunked gated delta-rule forward hidden-state scan; chunk size divides seq_len
    - state [B,H,Dk,Dv]; Dk/Dv per the head config; sequence can be long
    - __MACA_ARCH__ 1000/1008 enables kC500DeviceImage and a compact W panel
  correctness:
    status: partial
    test_sources:
    - unit_test/test_chunk_delta_rule_cuda_vs_triton.py
    - unit_test/test_triton_sglang_chunk_delta_h.py
    tolerance: numeric cross-check against the Triton peer; tolerance is set in the test
    notes: Tests read, not run. The benchmark config triton_sglang_chunk_delta_h.json targets the Triton peer, not this CUDA entry.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/triton_sglang_chunk_delta_h.json is the Triton peer, not this native entry
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: CUDA-native chunk scan with a dedicated C500 device image.
  evidence:
  - wiki
- id: la-mcoplib-sigmoid-gating
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/fused_sigmoid_gating_delta_rule_update_native.cu
  code_sha256: b76d5e95b50630585eaba6287b9cc4e6105692e893ae041c424f816385c74420
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    shape_constraints:
    - decode update with sigmoid gating; precompute + recurrent kernels
    - value_block (BV) 4, 8, 16, or 32; group widths 64/32/16/8 follow BV
    - q/k/v/decay/beta precomputed into a flat workspace consumed by the recurrent launch
  correctness:
    status: partial
    test_sources:
    - unit_test/test_fused_sigmoid_gating_delta_rule_update.py
    - unit_test/test_fused_sigmoid_gating_delta_rule_update_target_shapes.py
    - unit_test/test_fused_sigmoid_gating_delta_rule_update_xcore1000.py
    tolerance: numeric comparison against the reference in each test; dedicated xcore1000 variant
    notes: Tests read, not run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/fused_sigmoid_gating_delta_rule_update.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Decode-time gated delta-rule update; has a dedicated C500/xcore1000 test.
  evidence:
  - wiki
- id: la-mcoplib-kda
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/kimi_k3/fused_kda_decode_kernel.cu
  code_sha256: bc04264acc6f2b600539fe07aeb5a941767842f5be4303026fe18f89f01bd99b
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - bf16
    - fp32
    shape_constraints:
    - x [B, 3*H*128]; weight fp32; conv_state [.., 3*dim]; raw_g/raw_beta; a_log; dt_bias; state fp32; out bf16
    - one decode step per sequence; head counts templated in 8/16/... sets
    - state stride >= num_heads*dim*dim; x stride(1) == 1
  correctness:
    status: partial
    test_sources:
    - unit_test/test_fused_kda_decode.py
    tolerance: numeric comparison in the test
    notes: Manual page 084 lists C500/C550/C588/C600/C600U/C600UL; tests read, not run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/fused_kda_decode.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Kimi-K3 KDA decode; fp32 state, bf16 I/O.
  evidence:
  - wiki
- id: la-mcoplib-gdn
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/gdn/fused_gdn_decode_kernel.cu
  code_sha256: 238192dd17e6a25f213b91a633ebc635195b8e2df146fd4064c8268e3d5c81a9
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp32
    shape_constraints:
    - 'gdn decode post-conv + MTP: mixed_qkv, a, b, a_log, dt_bias, state_indices, cu_seqlens, num_accepted_tokens, output_gate, norm_weight, out'
    - key_width % (2*kDimK) == 0; state_indices [..]; num_tokens > 0
    - value head count and kDimK/kDimV fixed by the kernel template
  correctness:
    status: partial
    test_sources:
    - unit_test/test_fused_gdn_decode_post_conv_mtp.py
    tolerance: numeric comparison in the test
    notes: Tests read, not run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/fused_gdn_decode_post_conv_mtp.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Gated DeltaNet decode after convolution, including MTP accepted-token bookkeeping.
  evidence:
  - wiki
- id: la-tileops-deltanet-bwd-maca
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/linear_attention/deltanet/deltanet_bwd_maca.py
  code_sha256: ead06975886d0199cf1de6e1f2ae34b71219fb47ed3ec5b2b015f23952c05bd5
  backend: maca
  language: tilelang
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp32
    - bf16
    shape_constraints:
    - 'DeltaNet backward: bwd_parallel + dh_recurrence + wu_bwd, all MACA smem-safe'
    - V-tile BV=32 and 64 KiB/block dynamic shared memory
    - dim_v % BV == 0
  correctness:
    status: unverified
    test_sources: []
    tolerance: no wired test
    notes: Not exported by deltanet/__init__.py; the generic DeltaNet tests exercise the non-MACA path.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Real MetaX code but orphaned in this snapshot.
  evidence:
  - wiki
- id: la-tileops-gdn-dense-maca
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/linear_attention/gdn/dense_maca.py
  code_sha256: f4aaf0dc89795d46a000123d0819abadb697a572749ce593c14e3e52830d45d3
  backend: maca
  language: tilelang
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    shape_constraints:
    - equal-length GDN prefill; skips Hopper fused_gdr_h/fused_gdr_fwd mbarrier kernels
    - chunk_size candidates 64/32/16; output tiles 128/64/32/16
    - 64 KiB shared-memory cap with 2 KiB slack
  correctness:
    status: unverified
    test_sources: []
    tolerance: no wired test
    notes: 'Orphaned: gdn/__init__.py exports only the non-MACA GDN kernels. supported_archs still lists [80,89,90], which is a leftover NVIDIA-style gate.'
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: MACA prefill path, not integrated; direct import only.
  evidence:
  - wiki
- id: la-tileops-kda-cuda
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/linear_attention/kda/decode.py
  code_sha256: 178c26efdbf32c7ebf18d616e24a66980d51ce24bde4064e4b99d844b89cf41d
  backend: cuda
  language: tilelang
  applicability:
    chips:
    - unknown
    dtypes:
    - bf16
    shape_constraints:
    - single-token KDA decode over a caller-owned state; seq_len == 1
    - supported_archs [80,89,90]; NVIDIA-targeted TileLang program
    - dim_k/dim_v, l2norm, gate_in_kernel, scale, value_heads
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_kda.py
    tolerance: shared dtype table; tests target the TileLang op, not a MACA backend
    notes: This is the CUDA/TileLang KDA path; it is not the mcoplib MACA KDA kernel.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_kda.py
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Listed to distinguish the CUDA path from the MACA KDA kernel; do not select for C500.
  evidence:
  - wiki
- id: la-tileops-gla-fwd-maca
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/linear_attention/deltanet/gla/gla_fwd_maca.py
  code_sha256: 396d6a7ab398c558b3be240f986d3e038f790c39468042467541ab7760235daf
  backend: maca
  language: tilelang
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    - fp32
    shape_constraints:
    - GLA forward o-kernel with sub-chunk / V-tile streaming
    - only Pass-2 o shrinks shared buffers when the full-chunk layout exceeds 64 KiB/block
    - block_v resolved from dim_v and GEMM_MIN_N
  correctness:
    status: unverified
    test_sources: []
    tolerance: no wired test
    notes: 'Orphaned: not imported by the GLA Op; the generic GLA path is what runs.'
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: MACA-specific GLA fragment; use only by direct import with an external harness.
  evidence:
  - wiki
claims:
- id: variant-la-mcoplib-delta-chunk
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-la-mcoplib-delta-chunk
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/chunk_gated_delta_rule_fwd_h_native.cu (sha256 e402f0205ea2c2c9...)
  note: la-mcoplib-delta-chunk（contract=None）：mcoplib@39511c53f37e:op/chunk_gated_delta_rule_fwd_h_native.cu，sha256=e402f0205ea2c2c9...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16']；形状约束：chunked gated delta-rule forward hidden-state scan; chunk size divides seq_len；state [B,H,Dk,Dv]; Dk/Dv per the head config; sequence can be long；正确性=partial（Tests read, not run. The benchmark config triton_sglang_chunk_delta_h.json targets the Triton peer, not this CUDA entry.）；性能=unmeasured（不推断）；选择=supported（CUDA-native chunk scan with a dedicated C500 device image.）。
- id: variant-la-mcoplib-sigmoid-gating
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-la-mcoplib-sigmoid-gating
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/fused_sigmoid_gating_delta_rule_update_native.cu (sha256 b76d5e95b5063058...)
  note: la-mcoplib-sigmoid-gating（contract=None）：mcoplib@39511c53f37e:op/fused_sigmoid_gating_delta_rule_update_native.cu，sha256=b76d5e95b5063058...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['bf16']；形状约束：decode update with sigmoid gating; precompute + recurrent kernels；value_block (BV) 4, 8, 16, or 32; group widths 64/32/16/8 follow BV；正确性=partial（Tests read, not run.）；性能=unmeasured（不推断）；选择=supported（Decode-time gated delta-rule update; has a dedicated C500/xcore1000 test.）。
- id: variant-la-mcoplib-kda
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - local-la-mcoplib-kda
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/kimi_k3/fused_kda_decode_kernel.cu (sha256 bc04264acc6f2b60...)
  note: la-mcoplib-kda（contract=None）：mcoplib@39511c53f37e:op/vllm/kimi_k3/fused_kda_decode_kernel.cu，sha256=bc04264acc6f2b60...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550', 'c600u'] dtypes=['bf16', 'fp32']；形状约束：x [B, 3*H*128]; weight fp32; conv_state [.., 3*dim]; raw_g/raw_beta; a_log; dt_bias; state fp32; out bf16；one decode step per sequence; head counts templated in 8/16/... sets；正确性=partial（Manual page 084 lists C500/C550/C588/C600/C600U/C600UL; tests read, not run.）；性能=unmeasured（不推断）；选择=supported（Kimi-K3 KDA decode; fp32 state, bf16 I/O.）。
- id: variant-la-mcoplib-gdn
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-la-mcoplib-gdn
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/gdn/fused_gdn_decode_kernel.cu (sha256 238192dd17e6a25f...)
  note: 'la-mcoplib-gdn（contract=None）：mcoplib@39511c53f37e:op/vllm/gdn/fused_gdn_decode_kernel.cu，sha256=238192dd17e6a25f...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''bf16'', ''fp32'']；形状约束：gdn decode post-conv + MTP: mixed_qkv, a, b, a_log, dt_bias, state_indices, cu_seqlens, num_accepted_tokens, output_gate, norm_weight, out；key_width % (2*kDimK) == 0; state_indices [..]; num_tokens > 0；正确性=partial（Tests read, not run.）；性能=unmeasured（不推断）；选择=supported（Gated DeltaNet decode after convolution, including MTP accepted-token bookkeeping.）。'
- id: variant-la-tileops-deltanet-bwd-maca
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-la-tileops-deltanet-bwd-maca
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/linear_attention/deltanet/deltanet_bwd_maca.py (sha256 ead06975886d0199...)
  note: 'la-tileops-deltanet-bwd-maca（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/linear_attention/deltanet/deltanet_bwd_maca.py，sha256=ead06975886d0199...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp32'', ''bf16'']；形状约束：DeltaNet backward: bwd_parallel + dh_recurrence + wu_bwd, all MACA smem-safe；V-tile BV=32 and 64 KiB/block dynamic shared memory；正确性=unverified（Not exported by deltanet/__init__.py; the generic DeltaNet tests exercise the non-MACA path.）；性能=unmeasured（不推断）；选择=experimental（Real MetaX code but orphaned in this snapshot.）。'
- id: variant-la-tileops-gdn-dense-maca
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-la-tileops-gdn-dense-maca
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/linear_attention/gdn/dense_maca.py (sha256 f4aaf0dc89795d46...)
  note: 'la-tileops-gdn-dense-maca（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/linear_attention/gdn/dense_maca.py，sha256=f4aaf0dc89795d46...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''bf16'']；形状约束：equal-length GDN prefill; skips Hopper fused_gdr_h/fused_gdr_fwd mbarrier kernels；chunk_size candidates 64/32/16; output tiles 128/64/32/16；正确性=unverified（Orphaned: gdn/__init__.py exports only the non-MACA GDN kernels. supported_archs still lists [80,89,90], which is a leftover NVIDIA-style gate.）；性能=unmeasured（不推断）；选择=experimental（MACA prefill path, not integrated; direct import only.）。'
- id: variant-la-tileops-kda-cuda
  kind: code
  section: 契约与变体核对
  scope:
    platforms: unknown
  evidence:
  - wiki
  - local-la-tileops-kda-cuda
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/linear_attention/kda/decode.py (sha256 178c26efdbf32c7e...)
  note: la-tileops-kda-cuda（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/linear_attention/kda/decode.py，sha256=178c26efdbf32c7e...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['unknown'] dtypes=['bf16']；形状约束：single-token KDA decode over a caller-owned state; seq_len == 1；supported_archs [80,89,90]; NVIDIA-targeted TileLang program；正确性=partial（This is the CUDA/TileLang KDA path; it is not the mcoplib MACA KDA kernel.）；性能=unmeasured（不推断）；选择=experimental（Listed to distinguish the CUDA path from the MACA KDA kernel; do not select for C500.）。
- id: variant-la-tileops-gla-fwd-maca
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-la-tileops-gla-fwd-maca
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/linear_attention/deltanet/gla/gla_fwd_maca.py (sha256 396d6a7ab398c558...)
  note: 'la-tileops-gla-fwd-maca（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/linear_attention/deltanet/gla/gla_fwd_maca.py，sha256=396d6a7ab398c558...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''bf16'', ''fp32'']；形状约束：GLA forward o-kernel with sub-chunk / V-tile streaming；only Pass-2 o shrinks shared buffers when the full-chunk layout exceeds 64 KiB/block；正确性=unverified（Orphaned: not imported by the GLA Op; the generic GLA path is what runs.）；性能=unmeasured（不推断）；选择=experimental（MACA-specific GLA fragment; use only by direct import with an external harness.）。'
- id: local-variant-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - local-la-mcoplib-delta-chunk
  - local-la-mcoplib-sigmoid-gating
  - local-la-mcoplib-kda
  - local-la-mcoplib-gdn
  - local-la-tileops-deltanet-bwd-maca
  - local-la-tileops-gdn-dense-maca
  - local-la-tileops-kda-cuda
  - local-la-tileops-gla-fwd-maca
  - wiki
  locator: frontmatter variants + kernel-* snapshots
  note: 本地 git show 在固定 commit 校验 8/8 个变体文件存在且 code_sha256 与声明一致。此核对只证明源码文件身份，不代表硬件支持、数值正确性或性能；无 preferred。
- id: linear-attn-tileops-orphans
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-la-tileops-deltanet-bwd-maca
  - local-la-tileops-gdn-dense-maca
  - local-la-tileops-gla-fwd-maca
  - local-la-tileops-kda-cuda
  locator: wiki/kernels/linear-attention.md#L277-L302
  note: TileOPs deltanet_bwd_maca/gdn_dense_maca/gla_fwd_maca 未导出且 generic tests 不走 MACA 路径；gdn_dense_maca supported_archs 仍为 [80,89,90]；kda-cuda 是 NVIDIA 目标 TileLang（unknown chips），非 mcoplib MACA KDA。
- id: linear-attn-mcoplib-paths
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-la-mcoplib-delta-chunk
  - local-la-mcoplib-sigmoid-gating
  - local-la-mcoplib-kda
  - local-la-mcoplib-gdn
  locator: wiki/kernels/linear-attention.md#L365-L405
  note: mcoplib 4 变体：delta chunk __MACA_ARCH__ 1000/1008 C500 image；sigmoid gating decode BV 4/8/16/32；KDA decode fp32 state/bf16 IO（manual 列芯片 source-reported）；GDN decode 含 MTP accepted-token 记账。测试读而未运行。
- id: linear-attn-boundary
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
  locator: wiki/kernels/linear-attention.md#L479-L496
  note: 8 变体 correctness partial/unverified、performance unmeasured；orphan 文件未接入；C550/C600 未验证；无性能数据/无 preferred。
---
# Linear attention (DeltaNet, GDN, KDA, GLA) on MACA

## 核心结论

- 线性注意力族覆盖 DeltaNet、Gated DeltaNet (GDN)、Kimi-K3 KDA 与 GLA；8 个变体中 mcoplib 4 个（chunked delta-rule scan、sigmoid gating decode update、KDA decode、GDN decode），TileOPs 4 个（DeltaNet bwd MACA、GDN dense prefill MACA、KDA CUDA decode、GLA fwd MACA）。
- mcoplib 变体：delta chunk kernel 用 `__MACA_ARCH__` 1000/1008 启用 kC500DeviceImage 与 compact W；sigmoid gating decode 有 precompute+recurrent 两 kernel 与 BV 4/8/16/32；KDA decode 为 fp32 state/bf16 IO、manual 084 列 C500/C550/C588/C600/C600UL；GDN decode 含 MTP accepted-token 记账。
- TileOPs MACA 文件多为 orphan：`deltanet_bwd_maca.py`、`gdn/dense_maca.py`、`gla/gla_fwd_maca.py` 未被 __init__ 导出、generic tests 不走 MACA 路径；`gdn/dense_maca.py` 的 supported_archs 仍写 [80,89,90]（NVIDIA 风格 gate 遗留）。
- `la-tileops-kda-cuda` 是 NVIDIA 目标 TileLang KDA decode（supported_archs [80,89,90]），与 mcoplib MACA KDA kernel 不同，不可为 C500 选择。
- 所有变体 correctness partial/unverified（测试读而未运行），performance unmeasured；无 C550/C600 运行。

## 适用条件与反例

- 不要把 TileOPs MACA orphan 文件当作已接入 Op 的路径：deltanet_bwd_maca/gdn_dense_maca/gla_fwd_maca 未被 __init__ 导出，需直接 import 并自备外部 harness。
- 不要混淆 KDA 路径：mcoplib `la-mcoplib-kda` 是 MACA KDA decode（bf16/fp32，state fp32），而 `la-tileops-kda-cuda` 是 NVIDIA 目标 TileLang（unknown chips），C500 应选前者经确认的实现。
- GDN decode 需核对 key_width%(2*kDimK)==0、state_indices、num_tokens>0 与 MTP accepted tokens 输入；delta chunk 需 chunk size 整除 seq_len、state [B,H,Dk,Dv]。
- 所有变体 performance unmeasured、correctness 未运行；C550/C600 无验证，无 preferred。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 本地 git show 核对 mcoplib 39511c53 与 TileOPs 91622187 的 8 个变体文件存在且 sha256 一致；未运行任何 kernel。
- 旧 Wiki `wiki/kernels/linear-attention.md` 与 `sources/docs/mcoplib-operator-manual.md` 记录实现、孤儿状态与 shape 约束（2026-11-30）。
- 所有变体 performance=unmeasured。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/linear-attention.md#L1-L534)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：8 变体 correctness partial/unverified，测试只读未运行；TileOPs 三个 MACA 文件为 orphan，未经 Op/测试验证；C550/C600U 无运行验证（KDA manual 列芯片仅 source-reported）；无性能数据/无 preferred；TileOPs KDA CUDA 明确非 MACA 路径，未提供 C500 实现证明。

## 详细技术参考（固定旧 Wiki 快照）

## Operator Contract

Linear attention replaces the quadratic attention matrix with a recurrent
state. The gated delta rule updates a `[Dk, Dv]` state per head:

```text
S_t = exp(g_t) * S_{t-1} + beta_t * k_t (v_t - k_t^T S_{t-1})^T
o_t = q_t^T S_t
```

Variants differ in the gate (`g_t`), the normalization of q/k, the chunking
strategy, and whether the decode step is fused with convolution or MTP
bookkeeping. Chunked forms compute intra-chunk and inter-chunk contributions
separately; the state is kept in fp32 even when inputs/outputs are bf16.

| Entry | Contract | State / dtypes |
|---|---|---|
| `chunk_gated_delta_rule_fwd_h` | chunked hidden-state scan; `chunk_gated_delta_rule_fwd_h_native_out` writes the result | bf16 I/O; chunk-local state |
| `fused_sigmoid_gating_delta_rule_update_native_out` | precompute (gate/beta/qk norms) + recurrent decode update | bf16 I/O; fp32 gate/state intermediates |
| `fused_kda_decode` | one Kimi-K3 KDA decode step: qkv conv, gated delta rule, output gate/norm | x bf16, weight/state fp32, out bf16 |
| `fused_gdn_decode_post_conv_mtp` | Gated DeltaNet decode after convolution; `num_accepted_tokens` and `cu_seqlens` for MTP | a/b bf16, a_log fp32, out bf16 |
| TileOPs `DeltaNetChunkBwd` | MACA backward: bwd_parallel + dh_recurrence + wu_bwd | fp32 state; BV=32 |
| TileOPs `GatedDeltaNetDensePrefill` | equal-length GDN prefill, chunked | bf16; chunk 64/32/16 |
| TileOPs `KDAFwd` | single-token decode over caller-owned state | bf16; NVIDIA-targeted |
| TileOPs `GLAFwd` | GLA forward with sub-chunk/V-tile streaming | bf16/fp32; MACA fragment |

## Implementations (cross-repo)

- **mcoplib native linear attention**:
  - `op/chunk_gated_delta_rule_fwd_h_native.cu` (chunk scan; CUDA peer of the
    Triton chunk-delta kernel),
  - `op/fused_sigmoid_gating_delta_rule_update_native.cu` (precompute +
    recurrent decode update),
  - `op/vllm/kimi_k3/fused_kda_decode_kernel.cu` (KDA decode),
  - `op/vllm/gdn/fused_gdn_decode_kernel.cu` (GDN decode post-conv + MTP),
  - `op/sglang/csrc/attention/chunk_kda_fwd_intra_token_parallel.cu`,
  - `op/vllm/mamba/mamba_ssm/selective_scan_fwd.cu` and
    `op/sglang/csrc/mamba/causal_conv1d.cu` for the SSM/convolution side.
- **mcoplib Triton peers** (`test_chunk_delta_rule_cuda_vs_triton.py`,
  `test_triton_sglang_chunk_delta_h.py`, `benchmark/config/triton_sglang_chunk_delta_h.json`):
  the benchmark config for chunk-delta is the **Triton peer**, not the native
  `.cu` entry. This is the clearest CUDA-vs-Triton distinction in the corpus.
- **TileOPs-Metax** (`src/tileops/_kernels/linear_attention/`): generic
  DeltaNet/GDN/GLA/KDA TileLang programs plus 7 `*_maca.py` fragments. The
  generic path (not the MACA fragment) is what the Ops and tests use.
- **TileKernels-Metax**: has **no linear-attention kernel** in this snapshot.
  Its directories are `moe/`, `quant/`, `transpose/`, `engram/`, `mhc/`,
  `modeling/`, `torch/`, `testing/`. Do not list it as a linear-attention
  implementation.

### The orphaned MACA files

TileOPs has 13 `*_maca.py` files plus `csrc/streaming_load_maca.h`; only
`gemm_maca.py`, `argreduce_maca.py`, and `streaming_load_maca.h` are wired.
Eleven MACA files are orphaned repo-wide. Seven are linear-attention:

1. `deltanet/deltanet_bwd_maca.py`
2. `deltanet/compute_w_u_bwd_maca.py`
3. `deltanet/gated_deltanet/gated_deltanet_fwd_maca.py`
4. `deltanet/gated_deltanet/gated_deltanet_bwd_maca.py`
5. `deltanet/gla/gla_fwd_maca.py`
6. `deltanet/gla/gla_bwd_maca.py`
7. `gdn/dense_maca.py`

The other four orphans are `attention/gqa/gqa_bwd_maca.py`,
`gemm/grouped/grouped_gemm_persistent_maca.py`,
`moe/shared_expert_mlp_maca.py`, and
`moe/moe_grouped_gemm_persistent_fused_act_maca.py`. Orphaned means no Op
class, test, benchmark, or workload imports them; direct import is possible but
unverified.

## Variants

| Variant | Repository | Commit | Path | Correctness | Selection |
|---|---|---|---|---|---|
| `la-mcoplib-delta-chunk` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/chunk_gated_delta_rule_fwd_h_native.cu` | partial | supported |
| `la-mcoplib-sigmoid-gating` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/fused_sigmoid_gating_delta_rule_update_native.cu` | partial | supported |
| `la-mcoplib-kda` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/kimi_k3/fused_kda_decode_kernel.cu` | partial | supported |
| `la-mcoplib-gdn` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/gdn/fused_gdn_decode_kernel.cu` | partial | supported |
| `la-tileops-deltanet-bwd-maca` | tileops-metax | `916221870e092fff9c2219ef7d15f2e52299e141` | `.../deltanet/deltanet_bwd_maca.py` | unverified | experimental |
| `la-tileops-gdn-dense-maca` | tileops-metax | `916221870e092fff9c2219ef7d15f2e52299e141` | `.../gdn/dense_maca.py` | unverified | experimental |
| `la-tileops-kda-cuda` | tileops-metax | `916221870e092fff9c2219ef7d15f2e52299e141` | `.../kda/decode.py` | partial | experimental |
| `la-tileops-gla-fwd-maca` | tileops-metax | `916221870e092fff9c2219ef7d15f2e52299e141` | `.../gla/gla_fwd_maca.py` | unverified | experimental |

Commit URLs:
`https://github.com/MetaX-MACA/mcoplib/commit/39511c53f37e309128284b5fd0097cbe3ee721de`,
`https://github.com/MetaX-MACA/TileOPs-Metax/commit/916221870e092fff9c2219ef7d15f2e52299e141`.

## MACA Implementation

The chunk scan has the most explicit C500 specialization:

```cuda
// op/chunk_gated_delta_rule_fwd_h_native.cu @ 39511c53
// Both xcore1000 and xcore1008 belong to the C500 device branch.
#if defined(__MACA_ARCH__) && \
    ((__MACA_ARCH__ == 1000) || (__MACA_ARCH__ == 1008))
constexpr bool kC500DeviceImage = true;
#else
constexpr bool kC500DeviceImage = false;
#endif
```

`kC500DeviceImage` selects a compact W panel at compile time; other device
images keep the original full panel. The file uses `__builtin_mxc_*` and
`maca_bfloat16.h`.

`fused_sigmoid_gating_delta_rule_update_native.cu` has a precompute kernel
(gate decay, beta, Q/K inverse norms into one workspace) and multiple recurrent
kernels: register-resident, shared-multirow, vector, pipelined (double-buffered
next-step Q/K/decay panel), and multirow. The launch picks BV/GroupWidth pairs
(4/64, 8/32, 16/16, 32/8) and uses `__builtin_mxc_stg_b32_predicator`. A
dedicated `..._xcore1000.py` test covers the C500 image.

`fused_kda_decode` templates the head count and has raw/selected launch
variants (`launch_kda_decode_many_heads_raw`,
`launch_kda_decode_many_heads_selected`); `x` is bf16, weight/state are fp32,
and the output is bf16. `fused_gdn_decode_post_conv_mtp` launches a
`__launch_bounds__(kThreads, 2)` post-conv kernel with state indices,
`cu_seqlens`, and accepted-token counts for MTP.

TileOPs MACA fragments use a 64 KiB/block shared-memory cap. DeltaNet backward
tiles V by `BV=32`; GDN prefill chooses chunk sizes 64/32/16 and output tiles
128/64/32/16; GLA forward shrinks only the Pass-2 `o` buffers when the
full-chunk layout would exceed 64 KiB. These are real MACA adaptations, but
they are orphaned. Note that the GDN MACA class still declares
`supported_archs = [80, 89, 90]`, a leftover NVIDIA-style gate that does not
match its MACA-only purpose.

## Optimization Techniques

- **Chunked scan**: splits the sequence into chunks, computes intra-chunk
  output and inter-chunk state separately, and reduces the sequential
  dependency to one state update per chunk.
- **Compile-time C500 image**: `kC500DeviceImage` compacts the W panel for
  xcore1000/xcore1008, saving registers/shared memory on C500.
- **Fused precompute**: gate decay, beta, and Q/K inverse norms are
  materialized once into a flat workspace, so the recurrent kernel does not
  recompute them.
- **V-tiling for shared memory**: BV=32 (TileOPs DeltaNet) and BV/GroupWidth
  pairs (mcoplib recurrent) keep the state tile under the MACA 64 KiB budget.
- **Double-buffered recurrence**: the pipelined recurrent kernel prefetches the
  next step's Q/K/decay panel.
- **Register-resident and multirow variants**: avoid shared-memory round trips
  when a lane can own `VL` contiguous values.
- **FP32 state**: state and gates stay fp32 even with bf16 I/O, avoiding
  recurrence drift.
- **MTP bookkeeping fusion**: GDN decode consumes `num_accepted_tokens` and
  `cu_seqlens` in the same kernel.

## Hardware Applicability

**C500.** The chunk scan, sigmoid-gating update, and GDN decode have
xcore1000/xcore1008 paths. The C500 device query reports 104 APs, a 64-thread
wave, 2048 threads/AP, and 64 KiB shared memory. The dedicated
`test_fused_sigmoid_gating_delta_rule_update_xcore1000.py` is direct C500
evidence.

**C550.** Manual page 084 (`fused_kda_decode`) lists C500/C550/C588/C600/
C600U/C600UL. No C550 host was available, and there is no C550-specific
branch. Treat C550 as source-reported.

**C600-U.** Only the KDA manual page lists C600U. No KDA/GDN/DeltaNet C600U
test or benchmark was found. Do not transfer C600-U numbers from MoE or KV
cache cases.

## Correctness

- **mcoplib chunk delta**: `test_chunk_delta_rule_cuda_vs_triton.py` and
  `test_triton_sglang_chunk_delta_h.py` compare the native/Triton paths.
- **mcoplib sigmoid gating**: three tests, including a dedicated xcore1000
  image and target-shape coverage.
- **mcoplib KDA**: `test_fused_kda_decode.py`.
- **mcoplib GDN**: `test_fused_gdn_decode_post_conv_mtp.py`.
- **TileOPs generic DeltaNet/GDN/GLA/KDA**: `tests/ops/test_deltanet.py`,
  `test_gdn.py`, `test_gla.py`, `test_kda.py`; these cover the generic TileLang
  paths, not the orphaned `*_maca.py` files.
- **TileOPs MACA fragments**: no wired tests.
- **TileKernels**: no linear-attention tests because there is no
  linear-attention kernel.

No test was executed on this wiki host. Boundary cases: chunk size divisibility,
short sequences (less than one chunk), zero-length sequences, head counts,
value_block/BV choices, fp32 state strides, MTP accepted-token counts, and
l2norm/gate-in-kernel switches.

## Performance

No benchmark was run. Available inputs:

- `benchmark/config/fused_sigmoid_gating_delta_rule_update.json`,
  `fused_kda_decode.json`, `fused_gdn_decode_post_conv_mtp.json`,
  `causal_conv1d_fwd.json`, and `selective_scan_fwd.json`.
- `benchmark/config/triton_sglang_chunk_delta_h.json` is the **Triton peer**
  benchmark, not the native CUDA chunk scan. Do not cite it as a measurement
  of `chunk_gated_delta_rule_fwd_h`.
- TileOPs `bench_deltanet.py`, `bench_gdn.py`, `bench_gla.py`, `bench_kda.py`.

The C600-U Triton guide reports a KDA pure-read gather wall of about 838 GB/s
(57% of streaming), but that is a hardware characterization, not a kernel
benchmark on this page.

## Variant Selection

1. **Chunked DeltaNet forward hidden-state scan on C500**:
   `la-mcoplib-delta-chunk`.
2. **Decode-time sigmoid-gated delta-rule update**:
   `la-mcoplib-sigmoid-gating` (the only linear-attention variant with a
   dedicated xcore1000 test).
3. **Kimi-K3 KDA decode**: `la-mcoplib-kda`.
4. **Gated DeltaNet decode after convolution, including MTP**:
   `la-mcoplib-gdn`.
5. **TileLang MACA DeltaNet/GDN/GLA fragments**: the TileOPs `*_maca`
   variants, experimental and orphaned; use only with a direct-import harness.
6. **CUDA/TileLang KDA reference**: `la-tileops-kda-cuda`, experimental and
   not for C500.

No variant is preferred: none has both a passing correctness run and a
benchmark run.

## Known Issues

- **Seven of the eleven orphaned TileOPs MACA files are linear attention.**
  The GQA-bwd, group-GEMM, and MoE orphans are outside this page. None of the
  seven has an Op, test, benchmark, or workload reference.
- **`supported_archs` in a MACA file can be misleading**: six of the seven
  linear-attention `*_maca.py` files (DeltaNet bwd, GDN fwd/bwd, GLA fwd/bwd and
  GDN dense) carry the stale class gate `[80,89,90]` even though they exist for
  MACA; only the helper `compute_w_u_bwd_maca.py` has no class/gate. Treat the
  gate as a stale NVIDIA-style leftover, not evidence of NVIDIA support, and
  not as evidence that the MACA files run on C500.
- **The chunk-delta benchmark config is the Triton peer**, not the native
  `.cu` entry.
- **TileKernels has no linear-attention kernel**; do not cite its Engram/mHC
  code as one.
- **The CUDA/Triton/MACA split is real**: mcoplib has native `.cu` and Triton
  peers; TileOPs has generic TileLang, MACA fragments, and NVIDIA-targeted
  KDA; these paths share the math, not the lowering.
- **Manual chip strings are heterogeneous**: KDA lists six chips; DeltaNet and
  GDN have no dedicated manual page. C600U support is unverified.
- **State is fp32** while I/O is bf16; a caller that allocates bf16 state will
  fail the host checks.
- **No benchmark result** is stored for any variant on this page.

## Sources

- `doc-mcoplib-operator-manual` — page 084 (`fused_kda_decode`); the manual
  has no standalone DeltaNet/GDN pages, so the code is the contract.
- `repo-mcoplib-readme` — pinned repository and build context.
- `repo-tileops-readme` — 13 MACA files, only 3 wired, the 11 orphan list, and
  the `is_maca()` strategy.
- `exp-c500-device-query` — C500 runtime properties.
- `sdk-maca-3-8-2-6` — compile-time environment and C550 absence.
- `commit-mcoplib-39511c53f37e` — snapshot head for all mcoplib code paths.
- `commit-tileops-metax-1539e91bfa0a` — GLA decode key-tile constraint fix
  (generic path).
- `commit-tileops-metax-38344c5b8f25` — GDN narrow prefill chunk staging
  (generic path).

## 相关卡与参考

- [kernel-flash-attention](flash-attention.md)
- [kernel-paged-attention](paged-attention.md)
- [kernel-moe](moe.md)
- 旧 Wiki 固定来源：`wiki/kernels/linear-attention.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, linear-attention, deltanet, gated-delta-net, kda, attention, scan, kernel-fusion, shared-memory-tiling, wave-reduction, xcore-1000, benchmark-suite, test。
