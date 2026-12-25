---
type: Operator
title: Grouped GEMM 与 masked grouped GEMM（MACA）
description: MACA grouped GEMM 与 masked grouped GEMM：contiguous/masked 两个契约、7 个跨仓变体（mcoplib/mctlass/TileOPs/McFlashInfer）、空组/掩码/未构建边界与本地变体哈希核对。
tags:
- task.implementation
- task.lookup
- topic.operators
- topic.parallelism
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/grouped-gemm.md#L1-L880
  locator: wiki/kernels/grouped-gemm.md
  role: reference
- key: mcoplib
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu#L1-L80
  locator: op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu
  role: implementation
- key: local-grouped-mcoplib-tn-config
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/include/gemm_tn_configure.h#L1-L96
  locator: op/sglang/include/gemm_tn_configure.h
  role: implementation
- key: local-grouped-mctlass-device
  snapshot: kernel-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm_grouped.h#L1-L61
  locator: include/mctlass/gemm/device/gemm_grouped.h
  role: implementation
- key: local-grouped-tileops-general
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/gemm/grouped/general.py#L1-L357
  locator: src/tileops/_kernels/gemm/grouped/general.py
  role: implementation
- key: local-grouped-tileops-persistent
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/gemm/grouped/persistent.py#L1-L98
  locator: src/tileops/_kernels/gemm/grouped/persistent.py
  role: implementation
- key: local-grouped-tileops-persistent-maca
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/gemm/grouped/grouped_gemm_persistent_maca.py#L1-L453
  locator: src/tileops/_kernels/gemm/grouped/grouped_gemm_persistent_maca.py
  role: implementation
- key: local-grouped-mcflashinfer-segment
  snapshot: kernel-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/gemm/group_gemm.cuh#L1-L117
  locator: include/flashinfer/gemm/group_gemm.cuh
  role: implementation
aliases:
- kernel-grouped-gemm
- grouped-gemm
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: grouped-gemm-contiguous
  operator: grouped-gemm
  match:
    grouping: contiguous
    layout:
    - NT
    - NN
    - TN
    - TT
    dtype:
    - fp16
    - bf16
    - int8
  pending:
  - segment_table_dtype
  - group_count
  - empty_group_policy
  - alignment
  boundary: Contiguous group packing only. Masked grouped GEMM is a different contract (fixed tile plus mask); use masked-grouped-gemm.
  semantics: C[offset_i:offset_i+M_i, :] = A[offset_i:offset_i+M_i, :] * B_i; groups packed along M
  fields:
    A: packed rows [sum(M_i), K]; the segment table is seg_indptr/batch_sizes
    B: per-group panel; layout depends on the entry (N,K or K,N)
    C: packed rows [sum(M_i), N]; overwritten per group
    segment_table: seg_indptr, weight_indices, batch_sizes or batch_offsets
  variants:
  - grouped-mcoplib-mctlass-int8
  - grouped-mctlass-device
  - grouped-tileops-general
  - grouped-mcflashinfer-segment
  evidence:
  - wiki
- id: masked-grouped-gemm
  operator: masked-grouped-gemm
  match:
    grouping: masked
    layout: row-major
    dtype:
    - int8
    - bf16
    mask: required
  pending:
  - mask_dtype
  - mask_layout
  - group_count
  - empty_group_policy
  - alignment
  boundary: Masked or fixed-shape grouped GEMM only. The mcoplib template configuration is unbuilt at HEAD; the SDK Python MaskedGroupedGEMM is a separate API page. Do not substitute a contiguous grouped kernel without checking the mask semantics.
  semantics: fixed MxNxK GEMM per group tile; a mask disables inactive groups or rows, and disabled rows are not accumulated
  fields:
    mask: per-row or per-group mask; inactive rows are not accumulated
    gemm_shapes: fixed [M,N,K] rather than a ragged segment table
    scales: MacaLinearCombinationScale / ScaleAvBv in the mcoplib template; Python MaskedGroupedGEMM has its own A/B scale rules
  variants:
  - grouped-mcoplib-tn-config
  evidence:
  - wiki
variants:
- id: grouped-mcoplib-mctlass-int8
  contract: grouped-gemm-contiguous
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu
  code_sha256: 75e005ed7391e0dfe05d3957272dc555bad62d43331fba9ee8075a1064e23622
  backend: maca
  language: mctlass-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - int8
    - bf16
    shape_constraints:
    - A int8 row-major [M,K]; per-group B int8 column-major [N,K]; C bf16 row-major [M,N]
    - 'contiguous grouped layout: seg_indptr, weight_indices, m_num_tiles_indptr, scale_a, scale_b'
    - 'The .cu fixes no CTA: the SDK frontend selects tile-M at run time (M/batch <=16, <=32, <=64 && K<4096, else 128); it passes the template argument Stages=4, AlignmentA=16, AlignmentB=16, but the pipeline depth is not always 4 (the i8 TN 128x128x128 group Mma hardcodes 2 stages; the W8A16 entry passes 1); the i8 kernels assume K%256'
  correctness:
    status: unverified
    test_sources: []
    tolerance: no test
    notes: The file and its pybind module are present, but commit f325795 removed the sgl_grouped_gemm_mctlass_int8 target from CMakeLists.txt and setup.py. This is source-only code.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: NOT built by CMake per inventory. Do not treat as a working implementation until a build log and test exist.
  evidence:
  - wiki
- id: grouped-mcoplib-tn-config
  contract: masked-grouped-gemm
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/sglang/include/gemm_tn_configure.h
  code_sha256: a4d6c04f19307ee525fbb7cd48216ee0d0c4e0d6b6dd6bb6b0ecc41233ee342e
  backend: maca
  language: mctlass-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - int8
    - bf16
    shape_constraints:
    - MacaDefaultMaskedGroupedGemm with MacaMaskedGroupedGemmAdapter and MacaLinearCombinationScale
    - ScaleBiasKind ScaleAvBv; ElementAccumulator int32; C bf16
    - CTA 128x128x256, warp 64x64x256, instruction 16x16x16
  correctness:
    status: unverified
    test_sources: []
    tolerance: header-only configuration; no test
    notes: This is the masked-grouped INT8 configuration, not the contiguous-grouped .cu above. The header has zero includers at HEAD and no build target.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Reference configuration only; one real tile choice, not a universal optimum.
  evidence:
  - wiki
- id: grouped-mctlass-device
  contract: grouped-gemm-contiguous
  repository: mctlass
  source_commit: 3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d
  code_path: include/mctlass/gemm/device/gemm_grouped.h
  code_sha256: 35e7e6e0844f6e5201100ba196e70c7e9b2309ce4d788d604d9697d7d2a8e53e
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
    - GemmGrouped<GemmKernel_> over BaseGrouped; per-group ProblemSize and Arguments
    - header-only template; the caller supplies layouts, MMA policy, epilogue, and host problem arrays
    - the public snapshot has no cute/ tree and no MACA_16x16 MMA atoms
  correctness:
    status: unverified
    test_sources: []
    tolerance: none
    notes: No tests, examples, CMake, or benchmark in the public mcTlass snapshot.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Use for template structure/history only; the SDK headers are the compile-time truth.
  evidence:
  - wiki
- id: grouped-tileops-general
  contract: grouped-gemm-contiguous
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/gemm/grouped/general.py
  code_sha256: 9ed8dd6a4ad0997e06d59de6bbd4df7afc4561d01802a4108316729bca845a4f
  backend: hybrid
  language: tilelang
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - 'four layouts: NT/NN/TN/TT via trans_a/trans_b'
    - a [M,K] or [M,N]; b [G,K,N], [G,N,K], [M,K], or [K,M]; batch_sizes/batch_offsets
    - M,G,N,K > 0; output [M,N] or [G,N,K]
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_grouped_gemm.py
    - tests/kernels/test_grouped_gemm_template.py
    tolerance: 'workloads/numerics.py defaults: fp16 rtol=atol=1e-3, bf16 1.6e-2'
    notes: Manifest GroupedGEMMFwdOp at src/tileops/manifest/spec/gemm.yaml:189; tests read, not run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_grouped_gemm.py
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: The MACA branch uses _MACA_DEFAULT_CONFIGS (block_m 64/128, block_n 128/256, block_k 32/64, stages 1/2, threads 128).
  evidence:
  - wiki
- id: grouped-tileops-persistent
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/gemm/grouped/persistent.py
  code_sha256: 3cff66435051e4f91a03d243d6f13a6e425866e4678bbd75190d5cd6403d0119
  backend: cuda
  language: tilelang
  applicability:
    chips:
    - unknown
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - NT/NN/TN/TT on the SM90 GEMM template (M_GROUPED_TIGHT_PSUM or K_GROUPED_CONTIGUOUS)
    - supported_archs = [90]; extents must be multiples of 8
    - not available on C500 (arch 80)
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_grouped_gemm.py
    - tests/kernels/test_grouped_gemm_template.py
    tolerance: shared dtype table; tests target the SM90 template, not MACA
    notes: Tests exist but this kernel refuses on arch 80; no MACA correctness evidence.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_grouped_gemm.py
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: NVIDIA SM90 path. Do not select it for C500/C550.
  evidence:
  - wiki
- id: grouped-tileops-persistent-maca
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/gemm/grouped/grouped_gemm_persistent_maca.py
  code_sha256: ba6e3841408a329a315e1aef25d34454229d682a974a9ff6cab2034c42511802
  backend: maca
  language: tilelang
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - atomic tile claim + predicated Pipelined; no Hopper 2-WG/3-WG warp specialization
    - MACA smem-safe path; generic grouped defaults block_m 64/block_n 256/block_k 64/stages 1
  correctness:
    status: unverified
    test_sources: []
    tolerance: no wired test
    notes: Not exported by src/tileops/_kernels/gemm/grouped/__init__.py; no Op, test, or benchmark references it.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Real MetaX code but orphaned in this snapshot. Only use by direct import with an external harness.
  evidence:
  - wiki
- id: grouped-mcflashinfer-segment
  contract: grouped-gemm-contiguous
  repository: mcflashinfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: include/flashinfer/gemm/group_gemm.cuh
  code_sha256: 3ab8849983bdac23e98cf6546d24fec3954b9ecf01d7705b279657be00149993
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
    - CutlassSegmentGEMM -> CutlassSegmentGEMMRun; mctlass::gemm::device::GemmGrouped / DefaultGemmGrouped
    - mctlass::arch::Sm80 template tag; segment/lora style batches
    - high-level SegmentGEMMWrapper falls back to torch.mm on non-SM90
  correctness:
    status: unverified
    test_sources: []
    tolerance: none
    notes: No group-GEMM test in the fork. The README warns the high-level wrapper falls back to torch.mm on non-sm90, so the vendored mctlass path is not proof of execution.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Only inside a McFlashInfer stack; verify that the mctlass kernel actually runs rather than the fallback.
  evidence:
  - wiki
claims:
- id: contract-grouped-gemm-contiguous
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/grouped-gemm.md#L46
  note: '契约 grouped-gemm-contiguous（operator=grouped-gemm）：semantics=C[offset_i:offset_i+M_i, :] = A[offset_i:offset_i+M_i, :] * B_i; groups packed along M；match={"dtype": ["fp16", "bf16", "int8"], "grouping": "contiguous", "layout": ["NT", "NN", "TN", "TT"]}；pending=[''segment_table_dtype'', ''group_count'', ''empty_group_policy'', ''alignment'']；boundary=Contiguous group packing only. Masked grouped GEMM is a different contract (fixed tile plus mask); use masked-grouped-gemm.。仅适用于满足该边界与字段约束的调用；pending 未清不得外推。'
- id: contract-masked-grouped-gemm
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/grouped-gemm.md#L11
  note: '契约 masked-grouped-gemm（operator=masked-grouped-gemm）：semantics=fixed MxNxK GEMM per group tile; a mask disables inactive groups or rows, and disabled rows are not accumulated；match={"dtype": ["int8", "bf16"], "grouping": "masked", "layout": "row-major", "mask": "required"}；pending=[''mask_dtype'', ''mask_layout'', ''group_count'', ''empty_group_policy'', ''alignment'']；boundary=Masked or fixed-shape grouped GEMM only. The mcoplib template configuration is unbuilt at HEAD; the SDK Python MaskedGroupedGEMM is a separate API page. Do not substitute a contiguous grouped kernel without checking the mask semantics.。仅适用于满足该边界与字段约束的调用；pending 未清不得外推。'
- id: variant-grouped-mcoplib-mctlass-int8
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - mcoplib
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu (sha256 75e005ed7391e0df...)
  note: 'grouped-mcoplib-mctlass-int8（contract=grouped-gemm-contiguous）：mcoplib@39511c53f37e:op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu，sha256=75e005ed7391e0df...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''int8'', ''bf16'']；形状约束：A int8 row-major [M,K]; per-group B int8 column-major [N,K]; C bf16 row-major [M,N]；contiguous grouped layout: seg_indptr, weight_indices, m_num_tiles_indptr, scale_a, scale_b；正确性=unverified（The file and its pybind module are present, but commit f325795 removed the sgl_grouped_gemm_mctlass_int8 target from CMakeLists.txt and setup.py. This is source-only code.）；性能=unmeasured（不推断）；选择=experimental（NOT built by CMake per inventory. Do not treat as a working implementation until a build log and test exist.）。'
- id: variant-grouped-mcoplib-tn-config
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-grouped-mcoplib-tn-config
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/sglang/include/gemm_tn_configure.h (sha256 a4d6c04f19307ee5...)
  note: grouped-mcoplib-tn-config（contract=masked-grouped-gemm）：mcoplib@39511c53f37e:op/sglang/include/gemm_tn_configure.h，sha256=a4d6c04f19307ee5...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['int8', 'bf16']；形状约束：MacaDefaultMaskedGroupedGemm with MacaMaskedGroupedGemmAdapter and MacaLinearCombinationScale；ScaleBiasKind ScaleAvBv; ElementAccumulator int32; C bf16；正确性=unverified（This is the masked-grouped INT8 configuration, not the contiguous-grouped .cu above. The header has zero includers at HEAD and no build target.）；性能=unmeasured（不推断）；选择=experimental（Reference configuration only; one real tile choice, not a universal optimum.）。
- id: variant-grouped-mctlass-device
  kind: code
  section: 契约与变体核对
  scope:
    platforms: unknown
  evidence:
  - wiki
  - local-grouped-mctlass-device
  locator: mctlass@3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d:include/mctlass/gemm/device/gemm_grouped.h (sha256 35e7e6e0844f6e52...)
  note: grouped-mctlass-device（contract=grouped-gemm-contiguous）：mctlass@3d125cdd2ae2:include/mctlass/gemm/device/gemm_grouped.h，sha256=35e7e6e0844f6e52...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['unknown'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：GemmGrouped<GemmKernel_> over BaseGrouped; per-group ProblemSize and Arguments；header-only template; the caller supplies layouts, MMA policy, epilogue, and host problem arrays；正确性=unverified（No tests, examples, CMake, or benchmark in the public mcTlass snapshot.）；性能=unmeasured（不推断）；选择=experimental（Use for template structure/history only; the SDK headers are the compile-time truth.）。
- id: variant-grouped-tileops-general
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-grouped-tileops-general
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/gemm/grouped/general.py (sha256 9ed8dd6a4ad0997e...)
  note: 'grouped-tileops-general（contract=grouped-gemm-contiguous）：tileops-metax@916221870e09:src/tileops/_kernels/gemm/grouped/general.py，sha256=9ed8dd6a4ad0997e...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'']；形状约束：four layouts: NT/NN/TN/TT via trans_a/trans_b；a [M,K] or [M,N]; b [G,K,N], [G,N,K], [M,K], or [K,M]; batch_sizes/batch_offsets；正确性=partial（Manifest GroupedGEMMFwdOp at src/tileops/manifest/spec/gemm.yaml:189; tests read, not run.）；性能=unmeasured（不推断）；选择=supported（The MACA branch uses _MACA_DEFAULT_CONFIGS (block_m 64/128, block_n 128/256, block_k 32/64, stages 1/2, threads 128).）。'
- id: variant-grouped-tileops-persistent
  kind: code
  section: 契约与变体核对
  scope:
    platforms: unknown
  evidence:
  - wiki
  - local-grouped-tileops-persistent
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/gemm/grouped/persistent.py (sha256 3cff66435051e4f9...)
  note: grouped-tileops-persistent（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/gemm/grouped/persistent.py，sha256=3cff66435051e4f9...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['unknown'] dtypes=['fp16', 'bf16']；形状约束：NT/NN/TN/TT on the SM90 GEMM template (M_GROUPED_TIGHT_PSUM or K_GROUPED_CONTIGUOUS)；supported_archs = [90]; extents must be multiples of 8；正确性=partial（Tests exist but this kernel refuses on arch 80; no MACA correctness evidence.）；性能=unmeasured（不推断）；选择=experimental（NVIDIA SM90 path. Do not select it for C500/C550.）。
- id: variant-grouped-tileops-persistent-maca
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-grouped-tileops-persistent-maca
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/gemm/grouped/grouped_gemm_persistent_maca.py (sha256 ba6e3841408a329a...)
  note: grouped-tileops-persistent-maca（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/gemm/grouped/grouped_gemm_persistent_maca.py，sha256=ba6e3841408a329a...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16']；形状约束：atomic tile claim + predicated Pipelined; no Hopper 2-WG/3-WG warp specialization；MACA smem-safe path; generic grouped defaults block_m 64/block_n 256/block_k 64/stages 1；正确性=unverified（Not exported by src/tileops/_kernels/gemm/grouped/__init__.py; no Op, test, or benchmark references it.）；性能=unmeasured（不推断）；选择=experimental（Real MetaX code but orphaned in this snapshot. Only use by direct import with an external harness.）。
- id: variant-grouped-mcflashinfer-segment
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-grouped-mcflashinfer-segment
  locator: mcflashinfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006:include/flashinfer/gemm/group_gemm.cuh (sha256 3ab8849983bdac23...)
  note: grouped-mcflashinfer-segment（contract=grouped-gemm-contiguous）：mcflashinfer@4d23f89fab84:include/flashinfer/gemm/group_gemm.cuh，sha256=3ab8849983bdac23...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16']；形状约束：CutlassSegmentGEMM -> CutlassSegmentGEMMRun; mctlass::gemm::device::GemmGrouped / DefaultGemmGrouped；mctlass::arch::Sm80 template tag; segment/lora style batches；正确性=unverified（No group-GEMM test in the fork. The README warns the high-level wrapper falls back to torch.mm on non-sm90, so the vendored mctlass path is not proof of execution.）；性能=unmeasured（不推断）；选择=experimental（Only inside a McFlashInfer stack; verify that the mctlass kernel actually runs rather than the fallback.）。
- id: local-variant-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mcoplib
  - local-grouped-mcoplib-tn-config
  - local-grouped-mctlass-device
  - local-grouped-tileops-general
  - local-grouped-tileops-persistent
  - local-grouped-tileops-persistent-maca
  - local-grouped-mcflashinfer-segment
  - wiki
  locator: frontmatter variants + kernel-* snapshots
  note: 本地 git show 在固定 commit 校验 7/7 个变体文件存在且 code_sha256 与声明一致。此核对只证明源码文件身份，不代表硬件支持、数值正确性或性能；无 preferred。
- id: grouped-local-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - mcoplib
  - local-grouped-mctlass-device
  - local-grouped-tileops-general
  - local-grouped-tileops-persistent
  - local-grouped-tileops-persistent-maca
  - local-grouped-mcflashinfer-segment
  locator: op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu (39511c53)
  note: 本地 git show 核对 7 个变体文件均存在且 sha256 与声明一致（mcoplib 39511c53、mcTlass 3d125cdd、TileOPs 91622187、McFlashInfer 4d23f89f）；但 mcoplib contiguous target 已被 f325795 移除、masked 未 build，McFlashInfer segment 缺 include closure 且未达，TileOPs persistent 未绑定 contract。
- id: grouped-mask-vs-contiguous
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - mcoplib
  - local-grouped-mctlass-device
  locator: wiki/kernels/grouped-gemm.md#L292-L319
  note: contiguous 使用 seg_indptr/weight_indices 段表，masked 使用固定 MxNxK + mask 禁用行；两者不能互换；mcoplib grouped 模板配置在 HEAD 未 build；TileOPs general 的 SM90 WGMMA 与 arch-80 MMA sibling 非 MetaX 专用，MACA 未验证。无性能数据/无 preferred。
---
# Grouped GEMM 与 masked grouped GEMM（MACA）

## 核心结论

- 两个契约严格区分：`grouped-gemm-contiguous` 按 segment table（seg_indptr/weight_indices/batch_sizes）打包行，`C[offset_i:offset_i+M_i,:] = A[...] * B_i`，支持 NT/NN/TN/TT 与 fp16/bf16/int8；`masked-grouped-gemm` 是固定 MxNxK 每组 + mask 禁用非活动组/行，不累加禁用行，不能与 contiguous 互换。
- 7 个变体：mcoplib mctlass int8 contiguous（f325795 移除 target，source-only）、mcoplib masked TN 配置（未构建）、public mcTlass `device::GemmGrouped`（header-only）、TileOPs general（masked/aligned/prefix-sum/tight 布局，arch-80 MMA sibling 非 MetaX 专用）、TileOPs persistent（catalog 无 contract 绑定）与 persistent-maca、McFlashInfer segment GEMM（包含缺失/不可编译）。
- 关键边界：mcoplib contiguous `.cu` 不固定 CTA，由 SDK frontend 按 M/batch 选 tile-M，但 `Stages=4` 模板实参与各特化实际 stage（2/1）不一致；i8 kernel 假设 K%256。mcoplib masked 模板在 HEAD 未 build，不能视作工作实现。
- McFlashInfer `include/flashinfer/gemm/group_gemm.cuh` 仅 fp16/bf16 TNT Sm80 DefaultGemmGrouped，但本地/旧 Wiki 记录 include closure 缺 8 个 mctlass/util include 且 SegmentGEMMWrapper 在 cc 8.x 只分派 sm90/sm80 torch.mm loop，属不可编译/未达路径。
- SGLang `dab23465` ep_moe 的 contiguous 调用与 masked 调用均核对到；本地 7 个变体文件全部存在且 code_sha256 与 frontmatter 一致（均为本地 repo pin）。

## 适用条件与反例

- 不要把 masked grouped 与 contiguous 混用：mask 是固定 tile + mask[g]，contiguous 是 ragged segment table；禁用行的累加语义、scale 规则与模板配置不同。
- mcoplib contiguous/masked 两个变体均不可当作工作实现：前者 extension target 被 f325795 移除，后者配置未 build；需要 build log 与数值测试后才能选。
- TileOPs persistent/persistent-maca 在 frontmatter 中 contract=None（未绑定契约）；MoEGroupedGEMM 的 SM90 WGMMA 与 arch-80 MMA sibling 并非 MetaX 专用，MACA 执行未验证。
- McFlashInfer segment GEMM 不可编译/未达；C550 无主机验证；所有 performance unmeasured，无 preferred。

## 契约与变体核对

| contract | operator | match / pending / boundary | 说明 |
|---|---|---|---|
| `grouped-gemm-contiguous` | `grouped-gemm` | `match={"dtype": ["fp16", "bf16", "int8"], "grouping": "contiguous", "layout": ["NT", "NN", "TN", "TT"]}`; `pending=['segment_table_dtype', 'group_count', 'empty_group_policy', 'alignment']`; boundary=Contiguous group packing only. Masked grouped GEMM is a different contract (fixed tile plus mask); use masked-grouped-gemm. | C[offset_i:offset_i+M_i, :] = A[offset_i:offset_i+M_i, :] * B_i; groups packed along M |
| `masked-grouped-gemm` | `masked-grouped-gemm` | `match={"dtype": ["int8", "bf16"], "grouping": "masked", "layout": "row-major", "mask": "required"}`; `pending=['mask_dtype', 'mask_layout', 'group_count', 'empty_group_policy', 'alignment']`; boundary=Masked or fixed-shape grouped GEMM only. The mcoplib template configuration is unbuilt at HEAD; the SDK Python MaskedGroupedGEMM is a separate API page. Do not substitute a contiguous grouped kernel without checking the mask semantics. | fixed MxNxK GEMM per group tile; a mask disables inactive groups or rows, and disabled rows are not accumulated |

| variant | contract | repo@commit | path | correctness | performance | selection | 本地源码核对 |
|---|---|---|---|---|---|---|---|
| `grouped-mcoplib-mctlass-int8` | `grouped-gemm-contiguous` | mcoplib@`39511c53f37e` | `op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu` | unverified | unmeasured | experimental | 本地 git show 哈希一致 |
| `grouped-mcoplib-tn-config` | `masked-grouped-gemm` | mcoplib@`39511c53f37e` | `op/sglang/include/gemm_tn_configure.h` | unverified | unmeasured | experimental | 本地 git show 哈希一致 |
| `grouped-mctlass-device` | `grouped-gemm-contiguous` | mctlass@`3d125cdd2ae2` | `include/mctlass/gemm/device/gemm_grouped.h` | unverified | unmeasured | experimental | 本地 git show 哈希一致 |
| `grouped-tileops-general` | `grouped-gemm-contiguous` | tileops-metax@`916221870e09` | `src/tileops/_kernels/gemm/grouped/general.py` | partial | unmeasured | supported | 本地 git show 哈希一致 |
| `grouped-tileops-persistent` | `None` | tileops-metax@`916221870e09` | `src/tileops/_kernels/gemm/grouped/persistent.py` | partial | unmeasured | experimental | 本地 git show 哈希一致 |
| `grouped-tileops-persistent-maca` | `None` | tileops-metax@`916221870e09` | `src/tileops/_kernels/gemm/grouped/grouped_gemm_persistent_maca.py` | unverified | unmeasured | experimental | 本地 git show 哈希一致 |
| `grouped-mcflashinfer-segment` | `grouped-gemm-contiguous` | mcflashinfer@`4d23f89fab84` | `include/flashinfer/gemm/group_gemm.cuh` | unverified | unmeasured | experimental | 本地 git show 哈希一致 |

## 证据与验证边界

- 本地 git show 核对 7 个变体文件存在且 code_sha256 一致：mcoplib 39511c53、mcTlass 3d125cdd、TileOPs 91622187、McFlashInfer 4d23f89f。
- 旧 Wiki `wiki/kernels/grouped-gemm.md` 记录契约/pending、变体与 consumer reachability（2026-11-30）；SGLang dab23465 调用点在本地核对。
- 未运行任何 grouped/masked GEMM；mcoplib build 状态来自旧 Wiki commit f325795 记录，本仓未重新构建。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/grouped-gemm.md#L1-L880)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：两个契约 pending 未清（segment_table_dtype/group_count/empty_group_policy/alignment；mask_dtype/mask_layout 等）；mcoplib contiguous/masked 与 McFlashInfer segment 均不可用/未构建；TileOPs persistent 未绑定契约且 MACA 未验证；所有变体 correctness partial/unverified、performance unmeasured；C550 无验证，无 preferred。

## 详细技术参考（固定旧 Wiki 快照）

## 概览

旧 Wiki 固定摘要（归档；契约与实现边界以本卡上方“核心结论/契约与变体核对”为准）。

相关卡：
- [MCTlassEx contiguous grouped GEMM API](../../mctlass/apis/contiguous-grouped-gemm.md)

## 契约

- `grouped-gemm-contiguous` operator=`grouped-gemm` match=`{"dtype": ["fp16", "bf16", "int8"], "grouping": "contiguous", "layout": ["NT", "NN", "TN", "TT"]}` pending=`['segment_table_dtype', 'group_count', 'empty_group_policy', 'alignment']`
  - boundary: Contiguous group packing only. Masked grouped GEMM is a different contract (fixed tile plus mask); use masked-grouped-gemm.
- `masked-grouped-gemm` operator=`masked-grouped-gemm` match=`{"dtype": ["int8", "bf16"], "grouping": "masked", "layout": "row-major", "mask": "required"}` pending=`['mask_dtype', 'mask_layout', 'group_count', 'empty_group_policy', 'alignment']`
  - boundary: Masked or fixed-shape grouped GEMM only. The mcoplib template configuration is unbuilt at HEAD; the SDK Python MaskedGroupedGEMM is a separate API page. Do not substitute a contiguous grouped kernel without checking the mask semantics.

## 实现变体

| variant | contract | repo | commit | correctness | performance | selection |
|---|---|---|---|---|---|---|
| `grouped-mcoplib-mctlass-int8` | `grouped-gemm-contiguous` | mcoplib | `39511c53f37e` | unverified | unmeasured | experimental |
| `grouped-mcoplib-tn-config` | `masked-grouped-gemm` | mcoplib | `39511c53f37e` | unverified | unmeasured | experimental |
| `grouped-mctlass-device` | `grouped-gemm-contiguous` | mctlass | `3d125cdd2ae2` | unverified | unmeasured | experimental |
| `grouped-tileops-general` | `grouped-gemm-contiguous` | tileops-metax | `916221870e09` | partial | unmeasured | supported |
| `grouped-tileops-persistent` | `None` | tileops-metax | `916221870e09` | partial | unmeasured | experimental |
| `grouped-tileops-persistent-maca` | `None` | tileops-metax | `916221870e09` | unverified | unmeasured | experimental |
| `grouped-mcflashinfer-segment` | `grouped-gemm-contiguous` | mcflashinfer | `4d23f89fab84` | unverified | unmeasured | experimental |

## 证据边界

- contiguous/masked 契约 pending 未清；variants correctness/performance 多为 unverified/unmeasured。
- 本地 pin 核对与遗留边界见本卡上方“证据与验证边界”。

## 相关卡与参考

- 旧 Wiki 固定来源：`wiki/kernels/grouped-gemm.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, grouped-gemm, operator。
