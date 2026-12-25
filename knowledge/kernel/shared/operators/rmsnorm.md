---
type: Operator
title: RMSNorm 与 fused-add RMSNorm（MACA）
description: MACA RMSNorm 与 fused-add RMSNorm：4 个契约、5 个变体；包含 2026-12-18 C500 安装 mcoplib 0.4.13+g7419a0a 的 BF16 观测，并与 pinned 变体源码分离。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/rmsnorm.md#L1-L664
  locator: wiki/kernels/rmsnorm.md
  role: reference
- key: mcoplib
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_op_vllm_rms_norm.py#L1-L261
  locator: unit_test/test_op_vllm_rms_norm.py
  role: implementation
- key: obs-c500-rmsrope
  observation: obs-c500-mcoplib-rmsnorm-rope-20261218
  resource: sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml
  locator: sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml
  role: evidence
- key: obs-c500-rmsrope-raw
  resource: sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/raw-output.txt
  locator: sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/raw-output.txt
  role: evidence
- key: obs-c500-rmsrope-repro
  resource: sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/repro.py
  locator: sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/repro.py
  role: evidence
- key: local-rmsnorm-mcoplib-default-op
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_rms_norm_dq.cu#L1-L1350
  locator: op/fused_rms_norm_dq.cu
  role: implementation
- key: local-rmsnorm-mcoplib-vllm-c
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/layernorm_kernels.cu#L1-L2736
  locator: op/vllm/layernorm_kernels.cu
  role: implementation
- key: local-rmsnorm-mcoplib-qk
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/qk_rms_norm.cu#L1-L327
  locator: op/qk_rms_norm.cu
  role: implementation
- key: local-rmsnorm-tileops-tilelang
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/norm/rms_norm.py#L1-L710
  locator: src/tileops/_kernels/norm/rms_norm.py
  role: implementation
- key: local-rmsnorm-mcflashinfer
  snapshot: kernel-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/norm.cu#L1-L135
  locator: csrc/norm.cu
  role: implementation
aliases:
- kernel-rmsnorm
- rmsnorm
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: rmsnorm-backward
  operator: rmsnorm-backward
  match:
    layout: row-major
    dtype: bf16
    epsilon_value: 1.0e-05
    reduction_dtype: fp32
    grad_weight_dtype: fp32
  pending:
  - input_stride
  - saved_rms
  - hidden_size
  boundary: Standalone round-10 task contract for contiguous tensors. Validation data below covers forward implementations.
  semantics: Compute grad_x and grad_weight for weighted RMSNorm without residual.
  fields:
    grad_x: One BF16 round-to-nearest-even after FP32 reduction.
    grad_weight: FP32 token-axis sum, independent of the grad_x rounding.
  evidence:
  - wiki
- id: rmsnorm-textbook
  operator: rmsnorm
  match:
    residual: false
    mutation: none
    layout: row-major
    weight:
    - required
    - optional
    zero_centered:
    - false
    - true
  pending:
  - epsilon_value
  - weight_shape
  - cast_order
  - input_stride
  boundary: 'Not LayerNorm: RMSNorm has no mean subtraction; use kernel-layernorm for mean-centered normalization. Not fused-add: use rmsnorm-fused-add when a residual input and in-place residual update are required. C550 is family-inherited; no C550 run exists.'
  semantics: y = weight * (x * rsqrt(mean(x^2, dim=-1) + eps)); no mean subtraction
  fields:
    weight: 1D [H] or 2D [tokens,H]; fp32 or input dtype; optional in some entries
    epsilon: scalar added to the fp32 mean square
    residual: none for plain RMSNorm
    zero_centered: effective weight w+1 when true; vLLM _C entry only
    cast_order: fp32 square-mean/rsqrt, multiply weight, cast to output dtype
  variants:
  - rmsnorm-mcoplib-default-op
  - rmsnorm-mcoplib-vllm-c
  - rmsnorm-tileops-tilelang
  - rmsnorm-mcflashinfer
  evidence:
  - wiki
- id: rmsnorm-fused-add
  operator: rmsnorm-fused-add
  match:
    residual: true
    mutation: in-place-residual
    layout: row-major
    weight:
    - required
    - optional
  pending:
  - residual_dtype
  - residual_stride
  - zero_centered
  - cast_order
  - epsilon_value
  boundary: Requires a residual input and the documented in-place residual update. A plain RMSNorm entry cannot satisfy this contract. No executed fused-add result is recorded; the installed-wheel lab covered the plain entry only. C550 is family-inherited; no C550 run exists.
  semantics: r = x + residual; y = weight * (r * rsqrt(mean(r^2, dim=-1) + eps)); residual <- r
  fields:
    residual: caller-supplied tensor; updated in place with x+residual when the API says so
    epsilon: scalar added to the fp32 mean square
    zero_centered: effective weight w+1 when true; vLLM _C entry only
    cast_order: fp32 add and square-mean/rsqrt, multiply weight, cast to output dtype
  variants:
  - rmsnorm-mcoplib-default-op
  - rmsnorm-mcoplib-vllm-c
  - rmsnorm-mcflashinfer
  evidence:
  - wiki
- id: rmsnorm-qk-per-head
  operator: qk-rmsnorm
  match:
    residual: false
    mutation: in-place-input
    layout: packed-head
  pending:
  - head_dim
  - qk_packing
  - epsilon_value
  boundary: Per-head QK normalization only; not a full-row RMSNorm and not a fused-add entry.
  semantics: normalize each Q/K head row in place; copy the V region bit-exactly
  fields:
    head_dim: multiple of the 16-lane subgroup width
    qk_regions: Q and K head blocks normalized; V untouched
  variants:
  - rmsnorm-mcoplib-qk
  evidence:
  - wiki
variants:
- id: rmsnorm-mcoplib-default-op
  contract: rmsnorm-textbook
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/fused_rms_norm_dq.cu
  code_sha256: 0ca7012d39d5e3b5ab4c5ee2d0e7471220367838d0d407893923cfeb6b98dc93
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
    - input/out/after_res are row-major [..., H]; H is the last dimension
    - hidden_size divisible by vector width on the aligned path; otherwise the per-token fallback runs
    - weight is [H] fp32 or input dtype; a 2D per-token weight is not accepted by this entry
  correctness:
    status: partial
    test_sources:
    - unit_test/test_rms_norm.py
    - unit_test/test_fused_rms_norm_dq.py
    - unit_test/test_head_rms_norm.py
    tolerance: 'test_rms_norm.py: torch.testing.assert_close(atol=1e-5, rtol=1e-5) on out and after_res'
    notes: Tests exist and were read but not executed on this wiki host. The only active invocation uses float32 even though manual 014 documents fp16/bf16.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: no benchmark config for mcoplib.op.rms_norm; benchmark/config/rms_norm.json targets torch.ops._C.rms_norm
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Use when the caller needs the after_res/residual/rms_div signature of mcoplib.op.
  evidence:
  - wiki
- id: rmsnorm-mcoplib-vllm-c
  contract: rmsnorm-textbook
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/layernorm_kernels.cu
  code_sha256: de515ef378c8efef4843557e2593fbb9418f11070c434a0c62d4e331207841af
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - fp16
    - bf16
    - fp32
    shape_constraints:
    - out must be contiguous; input may have non-unit outer strides but stride(-1)==1
    - weight is 1D [H] or 2D [tokens, H]; weight dtype fp32 or input dtype
    - zero_centered=true requires a weight tensor
  correctness:
    status: partial
    test_sources:
    - unit_test/test_op_vllm_rms_norm.py
    - unit_test/test_fused_add_rms_norm.py
    - unit_test/test_rms_norm_optional_weight.py
    - unit_test/test_rms_norm_fp32_weight.py
    tolerance: cosine similarity >= 0.99999 (test_op_vllm_rms_norm.py); >= 0.9999 (test_fused_add_rms_norm.py)
    notes: The installed wheel (0.4.10+g9ca2367) passed test_op_vllm_rms_norm.py 59/59 with cos_sim=1.000000 on C500, but that build's full SHA is unresolved and its _C schema is 4-arg (no zero_centered); the pinned 5-arg source commit was not built or run. bb5fab97837e fixed non-contiguous input handling in this file.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/rms_norm.json and benchmark/config/fused_add_rms_norm.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: This is the torch.ops._C entry that the rms_norm benchmark runner exercises.
  evidence:
  - wiki
- id: rmsnorm-mcoplib-qk
  contract: rmsnorm-qk-per-head
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/qk_rms_norm.cu
  code_sha256: 3948750582c510451dffd0336c4a5787edd2663d22e779896bd905d3e8ea4b71
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - bf16
    shape_constraints:
    - per-head QK norm, in place
    - head_dim a multiple of the 16-lane subgroup width
    - Q and K regions normalized; the V region is copied unchanged
  correctness:
    status: partial
    test_sources:
    - unit_test/test_qk_rms_norm.py
    - unit_test/test_op_qk_rms_norm_inplace_cuda.py
    tolerance: rtol=atol=1e-2 plus bitwise equality of the V region (test_qk_rms_norm.py)
    notes: Dedicated C500/xcore1000-shaped tests exist; not executed here.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/qk_rms_norm.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Use only for per-head QK normalization; not a drop-in for the full-row RMSNorm entries.
  evidence:
  - wiki
- id: rmsnorm-tileops-tilelang
  contract: rmsnorm-textbook
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/norm/rms_norm.py
  code_sha256: a397214c35e8155e5177bb0bcefb427c50dccb9c4cc22c2c6246b55308988835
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
    - x [*B, *normalized_shape]; weight optional [*normalized_shape]
    - 'three bodies selected by row width: warp_rows, held_row, fragment'
    - rows past 8192 use the two-pass body; workloads cover 128..262144 elements
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_rms_norm.py
    tolerance: 'workloads/numerics.py defaults: fp16 rtol=atol=1e-3, bf16 1.6e-2'
    notes: Manifest RMSNormFwdOp at src/tileops/manifest/spec/norm.yaml:3; tests were read, not run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_norm.py (manifest workloads)
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Spec-driven TileLang path; the generic kernel has no RMSNorm-specific is_maca branch, but supports arch 80.
  evidence:
  - wiki
- id: rmsnorm-mcflashinfer
  contract: rmsnorm-textbook
  repository: mcflashinfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: csrc/norm.cu
  code_sha256: 395065f6fde7b5b252958e4f2e5898b5c7107cb30360992e30a194b138b6af45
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
    - rmsnorm(output, input, weight, eps) and fused_add_rmsnorm(input, residual, weight, eps)
    - vector width selected by VEC_SIZE; tests cover d=37..16384 and batch=1..733
  correctness:
    status: partial
    test_sources:
    - src/test_norm.cu
    tolerance: atol=rtol=1e-3 in the GoogleTest reference comparison
    notes: The GoogleTest source is not wired into a CMake target; no Python tests exist in the fork.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: src/bench_norm.cu (nvbench, source-only)
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Only relevant when the caller already uses the McFlashInfer AOT package; build/test wiring is incomplete.
  evidence:
  - wiki
claims:
- id: contract-rmsnorm-textbook
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - local-rmsnorm-mcoplib-default-op
  - local-rmsnorm-mcoplib-vllm-c
  - local-rmsnorm-tileops-tilelang
  - local-rmsnorm-mcflashinfer
  locator: wiki/kernels/rmsnorm.md#L48
  note: '契约 rmsnorm-textbook（operator=rmsnorm）：semantics=y = weight * (x * rsqrt(mean(x^2, dim=-1) + eps)); no mean subtraction；match={"layout": "row-major", "mutation": "none", "residual": false, "weight": ["required", "optional"], "zero_centered": [false, true]}；pending=[''epsilon_value'', ''weight_shape'', ''cast_order'', ''input_stride'']；boundary=Not LayerNorm: RMSNorm has no mean subtraction; use kernel-layernorm for mean-centered normalization. Not fused-add: use rmsnorm-fused-add when a residual input and in-place residual update are required. C550 is family-inherited; no C550 run exists.。仅适用于满足该边界与字段约束的调用；pending 未清不得外推。'
- id: contract-rmsnorm-fused-add
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - local-rmsnorm-mcoplib-default-op
  - local-rmsnorm-mcoplib-vllm-c
  - local-rmsnorm-mcflashinfer
  locator: wiki/kernels/rmsnorm.md#L73
  note: '契约 rmsnorm-fused-add（operator=rmsnorm-fused-add）：semantics=r = x + residual; y = weight * (r * rsqrt(mean(r^2, dim=-1) + eps)); residual <- r；match={"layout": "row-major", "mutation": "in-place-residual", "residual": true, "weight": ["required", "optional"]}；pending=[''residual_dtype'', ''residual_stride'', ''zero_centered'', ''cast_order'', ''epsilon_value'']；boundary=Requires a residual input and the documented in-place residual update. A plain RMSNorm entry cannot satisfy this contract. No executed fused-add result is recorded; the installed-wheel lab covered the plain entry only. C550 is family-inherited; no C550 run exists.。仅适用于满足该边界与字段约束的调用；pending 未清不得外推。'
- id: contract-rmsnorm-qk-per-head
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - local-rmsnorm-mcoplib-qk
  locator: wiki/kernels/rmsnorm.md#L96
  note: '契约 rmsnorm-qk-per-head（operator=qk-rmsnorm）：semantics=normalize each Q/K head row in place; copy the V region bit-exactly；match={"layout": "packed-head", "mutation": "in-place-input", "residual": false}；pending=[''head_dim'', ''qk_packing'', ''epsilon_value'']；boundary=Per-head QK normalization only; not a full-row RMSNorm and not a fused-add entry.。仅适用于满足该边界与字段约束的调用；pending 未清不得外推。'
- id: variant-rmsnorm-mcoplib-default-op
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-rmsnorm-mcoplib-default-op
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/fused_rms_norm_dq.cu (sha256 0ca7012d39d5e3b5...)
  note: rmsnorm-mcoplib-default-op（contract=rmsnorm-textbook）：mcoplib@39511c53f37e:op/fused_rms_norm_dq.cu，sha256=0ca7012d39d5e3b5...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16']；形状约束：input/out/after_res are row-major [..., H]; H is the last dimension；hidden_size divisible by vector width on the aligned path; otherwise the per-token fallback runs；正确性=partial（Tests exist and were read but not executed on this wiki host. The only active invocation uses float32 even though manual 014 documents fp16/bf16.）；性能=unmeasured（不推断）；选择=supported（Use when the caller needs the after_res/residual/rms_div signature of mcoplib.op.）。
- id: variant-rmsnorm-mcoplib-vllm-c
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - local-rmsnorm-mcoplib-vllm-c
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/layernorm_kernels.cu (sha256 de515ef378c8efef...)
  note: rmsnorm-mcoplib-vllm-c（contract=rmsnorm-textbook）：mcoplib@39511c53f37e:op/vllm/layernorm_kernels.cu，sha256=de515ef378c8efef...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550', 'c600u'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：out must be contiguous; input may have non-unit outer strides but stride(-1)==1；weight is 1D [H] or 2D [tokens, H]; weight dtype fp32 or input dtype；正确性=partial（The installed wheel (0.4.10+g9ca2367) passed test_op_vllm_rms_norm.py 59/59 with cos_sim=1.000000 on C500, but that build's full SHA is unresolved and its _C schema is 4-arg (no zero_centered); the pinned 5-arg source co）；性能=unmeasured（不推断）；选择=supported（This is the torch.ops._C entry that the rms_norm benchmark runner exercises.）。
- id: variant-rmsnorm-mcoplib-qk
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - local-rmsnorm-mcoplib-qk
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/qk_rms_norm.cu (sha256 3948750582c51045...)
  note: rmsnorm-mcoplib-qk（contract=rmsnorm-qk-per-head）：mcoplib@39511c53f37e:op/qk_rms_norm.cu，sha256=3948750582c51045...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550', 'c600u'] dtypes=['bf16']；形状约束：per-head QK norm, in place；head_dim a multiple of the 16-lane subgroup width；正确性=partial（Dedicated C500/xcore1000-shaped tests exist; not executed here.）；性能=unmeasured（不推断）；选择=supported（Use only for per-head QK normalization; not a drop-in for the full-row RMSNorm entries.）。
- id: variant-rmsnorm-tileops-tilelang
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-rmsnorm-tileops-tilelang
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/norm/rms_norm.py (sha256 a397214c35e8155e...)
  note: 'rmsnorm-tileops-tilelang（contract=rmsnorm-textbook）：tileops-metax@916221870e09:src/tileops/_kernels/norm/rms_norm.py，sha256=a397214c35e8155e...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'']；形状约束：x [*B, *normalized_shape]; weight optional [*normalized_shape]；three bodies selected by row width: warp_rows, held_row, fragment；正确性=partial（Manifest RMSNormFwdOp at src/tileops/manifest/spec/norm.yaml:3; tests were read, not run.）；性能=unmeasured（不推断）；选择=supported（Spec-driven TileLang path; the generic kernel has no RMSNorm-specific is_maca branch, but supports arch 80.）。'
- id: variant-rmsnorm-mcflashinfer
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-rmsnorm-mcflashinfer
  locator: mcflashinfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006:csrc/norm.cu (sha256 395065f6fde7b5b2...)
  note: rmsnorm-mcflashinfer（contract=rmsnorm-textbook）：mcflashinfer@4d23f89fab84:csrc/norm.cu，sha256=395065f6fde7b5b2...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16']；形状约束：rmsnorm(output, input, weight, eps) and fused_add_rmsnorm(input, residual, weight, eps)；vector width selected by VEC_SIZE; tests cover d=37..16384 and batch=1..733；正确性=partial（The GoogleTest source is not wired into a CMake target; no Python tests exist in the fork.）；性能=unmeasured（不推断）；选择=experimental（Only relevant when the caller already uses the McFlashInfer AOT package; build/test wiring is incomplete.）。
- id: local-variant-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - local-rmsnorm-mcoplib-default-op
  - local-rmsnorm-mcoplib-vllm-c
  - local-rmsnorm-mcoplib-qk
  - local-rmsnorm-tileops-tilelang
  - local-rmsnorm-mcflashinfer
  - wiki
  locator: frontmatter variants + kernel-* snapshots
  note: 本地 git show 在固定 commit 校验 5/5 个变体文件存在且 code_sha256 与声明一致。此核对只证明源码文件身份，不代表硬件支持、数值正确性或性能；无 preferred。
- id: obs-rmsnorm-installed-20261218
  kind: experiment
  section: 实测观测（C500 安装二进制）
  scope:
    platforms:
    - c500
  evidence:
  - obs-c500-rmsrope
  - obs-c500-rmsrope-raw
  - obs-c500-rmsrope-repro
  locator: sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml#results[0]
  note: 2026-12-18 C500 GPU0 seed 20261218：安装 mcoplib 0.4.13+g7419a0a（op binary sha256 e645d538...1e23；wheel build short 7419a0a，full 40-hex SHA unknown；runtime MACA 3.10.1.11 vs wheel build 3.9.0.31 兼容性警告）调用 mcoplib.op.rms_norm(out,input,weight,eps=1e-6,after_res=None,residual=None,rms_div=False)，BF16 [1,4096]/[4,4096]/[3,3584] 3/3 通过 FP32 参考（atol/rtol=1e-2, cos>=0.9999，max|out-bf16(ref)|=0.0）。仅绑定该二进制与这些输入，不代表 source commit 39511c53、fused-add、其它 dtype/shape、C550/C600 或性能。
- id: rmsnorm-installed-vs-variant
  kind: doc
  section: 实测观测（C500 安装二进制）
  scope:
    platforms:
    - c500
  evidence:
  - obs-c500-rmsrope
  - wiki
  - local-rmsnorm-mcoplib-default-op
  - local-rmsnorm-mcoplib-vllm-c
  locator: sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml
  note: 安装二进制观测与变体源分离：新观测是 mcoplib.op.rms_norm 的 wheel 0.4.13+g7419a0a（短 commit 7419a0a），不等于 frontmatter variant rmsnorm-mcoplib-default-op 的 pinned source_commit 39511c53 或 vLLM _C/qk/TileOPs/McFlashInfer 变体；5 变体 performance unmeasured，无 preferred。
---
# RMSNorm 与 fused-add RMSNorm（MACA）

## 核心结论

- 4 个契约：`rmsnorm-backward`（BF16/row-major/eps 1e-5/FP32 reduction & grad_weight，pending input_stride/saved_rms/hidden_size）；`rmsnorm-textbook`（无均值、无 residual、weight 必需或可选、zero_centered false/true；pending epsilon/weight_shape/cast_order/input_stride）；`rmsnorm-fused-add`（需要 residual 且原位更新 residual；pending residual_dtype/residual_stride/zero_centered/cast_order/epsilon）；`rmsnorm-qk-per-head`（packed-head、原位 QK 每头归一化、V 区域位精确复制；pending head_dim/qk_packing/epsilon）。
- 5 个变体：mcoplib default op（`op/fused_rms_norm_dq.cu`，mcoplib.op 签名 after_res/residual/rms_div）、mcoplib vLLM `_C`（`op/vllm/layernorm_kernels.cu`，zero_centered 与 2D weight）、mcoplib qk_rms_norm、TileOPs TileLang（warp_rows/held_row/fragment 三体）、McFlashInfer norm.cu（rmsnorm/fused_add_rmsnorm，GoogleTest 未接 CMake）。
- 关键边界：RMSNorm 没有均值减法，不能代替 LayerNorm；plain RMSNorm 不能代替 fused-add（需 residual 输入 + 原位 residual 更新）；qk 每头归一化不能用于 full-row；vLLM `_C` zero_centered=true 时生效 weight w+1；不同 entry 的 weight dtype/stride/zero_centered 组合不同。
- 2026-12-18 本地 C500 实测（安装二进制）：`mcoplib.op.rms_norm` 在 BF16 [1,4096]/[4,4096]/[3,3584]、eps=1e-6、after_res=None、residual=None、rms_div=False 下 3/3 通过 FP32 参考（atol/rtol 1e-2、cos>=0.9999，max|out - bf16(ref)|=0.0）。这是安装 wheel mcoplib 0.4.13+g7419a0a（短 commit 7419a0a，完整 SHA 未知；op 二进制 sha256 e645d538...）的二进制观测，与 pinned 变体源码 commit `39511c53` 不是同一身份绑定；不能声明源码等价。

## 适用条件与反例

- 需要 residual 时选 `rmsnorm-fused-add` 并核对原位 residual 更新语义；2026-12-18 的本地实测 `mcoplib.op.rms_norm` 只测 plain 路径（after_res/residual=None），不能作为 fused-add 的证据。
- 需要 mean subtraction 时改用 LayerNorm；qk 每头归一化只用于 packed-head QK，V 区域必须位精确复制，不能替代 full-row RMSNorm。
- 安装二进制观测不等于 pinned variant 运行：新观测只绑定 mcoplib 0.4.13+g7419a0a 的 op binary sha256 与指定输入；wheel 只报短 commit 7419a0a（完整 40-hex 未知），不能绑定 source_commit 39511c53，也不覆盖 fp16/fp32 weight、非连续输入、SGLang/KV cache、C550/C600U 或性能。
- vLLM `_C` 的 zero_centered/weight dtype/stride 与 qk/backward 的 pending 项仍需逐调用核对；所有 5 变体 performance 均 unmeasured，无同环境基线，不给 preferred。

## 契约与变体核对

| contract | operator | match / pending / boundary | 说明 |
|---|---|---|---|
| `rmsnorm-backward` | `rmsnorm-backward` | `match={"dtype": "bf16", "epsilon_value": 1e-05, "grad_weight_dtype": "fp32", "layout": "row-major", "reduction_dtype": "fp32"}`; `pending=['input_stride', 'saved_rms', 'hidden_size']`; boundary=Standalone round-10 task contract for contiguous tensors. Validation data below covers forward implementations. | Compute grad_x and grad_weight for weighted RMSNorm without residual. |
| `rmsnorm-textbook` | `rmsnorm` | `match={"layout": "row-major", "mutation": "none", "residual": false, "weight": ["required", "optional"], "zero_centered": [false, true]}`; `pending=['epsilon_value', 'weight_shape', 'cast_order', 'input_stride']`; boundary=Not LayerNorm: RMSNorm has no mean subtraction; use kernel-layernorm for mean-centered normalization. Not fused-add: use rmsnorm-fused-add when a residual input and in-place residual update are required. C550 is family-inherited; no C550 run exists. | y = weight * (x * rsqrt(mean(x^2, dim=-1) + eps)); no mean subtraction |
| `rmsnorm-fused-add` | `rmsnorm-fused-add` | `match={"layout": "row-major", "mutation": "in-place-residual", "residual": true, "weight": ["required", "optional"]}`; `pending=['residual_dtype', 'residual_stride', 'zero_centered', 'cast_order', 'epsilon_value']`; boundary=Requires a residual input and the documented in-place residual update. A plain RMSNorm entry cannot satisfy this contract. No executed fused-add result is recorded; the installed-wheel lab covered the plain entry only. C550 is family-inherited; no C550 run exists. | r = x + residual; y = weight * (r * rsqrt(mean(r^2, dim=-1) + eps)); residual <- r |
| `rmsnorm-qk-per-head` | `qk-rmsnorm` | `match={"layout": "packed-head", "mutation": "in-place-input", "residual": false}`; `pending=['head_dim', 'qk_packing', 'epsilon_value']`; boundary=Per-head QK normalization only; not a full-row RMSNorm and not a fused-add entry. | normalize each Q/K head row in place; copy the V region bit-exactly |

| variant | contract | repo@commit | path | correctness | performance | selection | 本地源码核对 |
|---|---|---|---|---|---|---|---|
| `rmsnorm-mcoplib-default-op` | `rmsnorm-textbook` | mcoplib@`39511c53f37e` | `op/fused_rms_norm_dq.cu` | partial | unmeasured | supported | 本地 git show 哈希一致 |
| `rmsnorm-mcoplib-vllm-c` | `rmsnorm-textbook` | mcoplib@`39511c53f37e` | `op/vllm/layernorm_kernels.cu` | partial | unmeasured | supported | 本地 git show 哈希一致 |
| `rmsnorm-mcoplib-qk` | `rmsnorm-qk-per-head` | mcoplib@`39511c53f37e` | `op/qk_rms_norm.cu` | partial | unmeasured | supported | 本地 git show 哈希一致 |
| `rmsnorm-tileops-tilelang` | `rmsnorm-textbook` | tileops-metax@`916221870e09` | `src/tileops/_kernels/norm/rms_norm.py` | partial | unmeasured | supported | 本地 git show 哈希一致 |
| `rmsnorm-mcflashinfer` | `rmsnorm-textbook` | mcflashinfer@`4d23f89fab84` | `csrc/norm.cu` | partial | unmeasured | experimental | 本地 git show 哈希一致 |

## 证据与验证边界

- 本地 git show 核对 mcoplib 39511c53、TileOPs 91622187、McFlashInfer 4d23f89f 的 5 个变体文件存在且 sha256 一致；测试文件只读未运行。
- 2026-12-18 观测 `sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml`（verification_status complete，gaps=[]）与本地 raw-output/repro 材料：C500 GPU0、seed 20261218、runtime MACA 3.10.1.11 vs wheel build MACA 3.9.0.31 兼容性警告、mcoplib 0.4.13+g7419a0a（build short 7419a0a，full SHA unknown）；RMSNorm 3/3 BF16 shapes 通过。
- 旧 Wiki `wiki/kernels/rmsnorm.md` 与 `artifacts/examples/mcoplib/rms_norm_c500/results.txt` 记录 2026-11-30 partial 观测与源码/测试语义（本仓未重跑旧实验）。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/rmsnorm.md#L1-L664)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：新增观测仅覆盖安装二进制 mcoplib 0.4.13+g7419a0a 的 plain `mcoplib.op.rms_norm` 3 个 BF16 shapes；完整 source SHA 未知，不能绑定 pinned variant `39511c53`，且未覆盖 fused-add/residual、fp16/fp32 weight、非连续输入、qk、SGLang/KV cache、C550/C600U 或性能；旧 2026-11-30 partial 观测为历史归档，不并入新观测；5 个变体 performance 均 unmeasured，测试只读未运行，契约 pending 未清；`rmsnorm-backward` 为旧 Wiki 固定 round-10 契约定义，当前本地变体无对应 backward 实现，不作为其实现证据。

## 实测观测（C500 安装二进制）

2026-12-18 在单卡 MetaX C500（GPU 0，seed 20261218）上对**安装二进制** `mcoplib 0.4.13+g7419a0a`（wheel build short commit `7419a0a`，完整 40-hex source SHA 未知；op binary sha256 `e645d538...1e23`；运行环境 MACA 3.10.1.11 / torch 2.10.0+metax3.10.1.3，并出现 runtime MACA 3.10.1.11 与 wheel build MACA 3.9.0.31 的兼容性警告）执行了 plain RMSNorm：

- 调用：`mcoplib.op.rms_norm(out, input, weight, eps=1e-6, after_res=None, residual=None, rms_div=False)`，BF16 input/weight/out，shapes `[1,4096]`、`[4,4096]`、`[3,3584]`。
- 结果：3/3 通过 FP32 PyTorch 参考（atol=rtol=1e-2，cos>=0.9999；`max|out - bf16(ref)| = 0.0`）。
- 证据：[obs-c500-mcoplib-rmsnorm-rope-20261218](../../../../sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml)、[raw-output.txt](../../../../sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/raw-output.txt)、[repro.py](../../../../sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/repro.py)。
- 历史记录（非本卡实验 claim）：旧 2026-11-30 `obs-c500-mcoplib-rms-norm` 为旧 Wiki 归档 partial 观测（wheel `0.4.10+g9ca2367`，完整 SHA 未知，本仓未重跑，不能与新观测合并或绑定 pinned `39511c53`）；[旧观测归档](../../../../sources/observations/obs-c500-mcoplib-rms-norm.yaml)。


**安装二进制与变体源码分离：** 上述观测是 wheel 内 `mcoplib.op.rms_norm` 的二进制行为，不等于 frontmatter 中 5 个 source variants 的 pinned 源码（`rmsnorm-mcoplib-default-op`/`vllm-c`/`qk` 为 mcoplib `39511c53`，另含 TileOPs `91622187`、McFlashInfer `4d23f89f`）；未覆盖 fused-add/residual、fp16/fp32 weight、非连续输入、qk、SGLang/KV cache、C550/C600U 或任何性能。

## 详细技术参考（固定旧 Wiki 快照）

## 概览

旧 Wiki 固定摘要（归档；契约、变体与安装二进制观测以本卡上方章节为准）。

## 契约

- `rmsnorm-backward` operator=`rmsnorm-backward` match=`{"dtype": "bf16", "epsilon_value": 1e-05, "grad_weight_dtype": "fp32", "layout": "row-major", "reduction_dtype": "fp32"}` pending=`['input_stride', 'saved_rms', 'hidden_size']`
  - boundary: Standalone round-10 task contract for contiguous tensors. Validation data below covers forward implementations.
- `rmsnorm-textbook` operator=`rmsnorm` match=`{"layout": "row-major", "mutation": "none", "residual": false, "weight": ["required", "optional"], "zero_centered": [false, true]}` pending=`['epsilon_value', 'weight_shape', 'cast_order', 'input_stride']`
  - boundary: Not LayerNorm: RMSNorm has no mean subtraction; use kernel-layernorm for mean-centered normalization. Not fused-add: use rmsnorm-fused-add when a residual input and in-place residual update are required. C550 is family-inherited; no C550 run exists.
- `rmsnorm-fused-add` operator=`rmsnorm-fused-add` match=`{"layout": "row-major", "mutation": "in-place-residual", "residual": true, "weight": ["required", "optional"]}` pending=`['residual_dtype', 'residual_stride', 'zero_centered', 'cast_order', 'epsilon_value']`
  - boundary: Requires a residual input and the documented in-place residual update. A plain RMSNorm entry cannot satisfy this contract. No executed fused-add result is recorded; the installed-wheel lab covered the plain entry only. C550 is family-inherited; no C550 run exists.
- `rmsnorm-qk-per-head` operator=`qk-rmsnorm` match=`{"layout": "packed-head", "mutation": "in-place-input", "residual": false}` pending=`['head_dim', 'qk_packing', 'epsilon_value']`
  - boundary: Per-head QK normalization only; not a full-row RMSNorm and not a fused-add entry.

## 实现变体

| variant | contract | repo | commit | correctness | performance | selection |
|---|---|---|---|---|---|---|
| `rmsnorm-mcoplib-default-op` | `rmsnorm-textbook` | mcoplib | `39511c53f37e` | partial | unmeasured | supported |
| `rmsnorm-mcoplib-vllm-c` | `rmsnorm-textbook` | mcoplib | `39511c53f37e` | partial | unmeasured | supported |
| `rmsnorm-mcoplib-qk` | `rmsnorm-qk-per-head` | mcoplib | `39511c53f37e` | partial | unmeasured | supported |
| `rmsnorm-tileops-tilelang` | `rmsnorm-textbook` | tileops-metax | `916221870e09` | partial | unmeasured | supported |
| `rmsnorm-mcflashinfer` | `rmsnorm-textbook` | mcflashinfer | `4d23f89fab84` | partial | unmeasured | experimental |

## 证据边界

- rmsnorm-textbook/rmsnorm-fused-add 等契约仍有 pending 项。
- 五个 variant 的 performance.status 均为 unmeasured，无同环境可比基线，不给出 preferred。
- 安装 wheel 实验 observation 为 partial：build 完整 SHA 未知，未覆盖 C550/C600U。
- observation obs-c500-mcoplib-rms-norm: Wheel build commit only short 9ca2367; full 40-hex SHA unknown offline.
- observation obs-c500-mcoplib-rms-norm: Result cannot be bound to pinned variant source_commit 39511c53.
- observation obs-c500-mcoplib-rms-norm: Persisted old-wiki artifact hash verified; not re-run on C500 in this milestone.

## 相关卡与参考

- 旧 Wiki 固定来源：`wiki/kernels/rmsnorm.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, rmsnorm, operator。
