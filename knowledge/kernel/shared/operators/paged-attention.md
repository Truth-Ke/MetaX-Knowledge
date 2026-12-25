---
type: Operator
title: Paged attention (decode and prefill) on MACA
description: MACA paged attention（decode/prefill）：5 个 mcoplib/McFlashInfer/TileOPs 变体、头维度/block_size/page_size 支持集合、v1/v2 绑定未测、McFlashInfer 测试未接线与 C550 FP8 KV 排除边界。
tags:
- task.lookup
- task.implementation
- topic.attention
- topic.kv_cache
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/paged-attention.md#L1-L502
  locator: wiki/kernels/paged-attention.md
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
- key: repo-mcflashinfer-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcflashinfer/README.md#L1-L99
  locator: sources/repos/mcflashinfer/README.md
  role: reference
- key: repo-tileops-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tileops-metax/README.md#L1-L30
  locator: sources/repos/tileops-metax/README.md
  role: reference
- key: commit-tileops-metax-60437414d718
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/60437414d718.md#L1-L56
  locator: sources/commits/tileops-metax/60437414d718.md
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
- key: local-paged-mcoplib-v1
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/attention/paged_attention_v1.cu#L1-L191
  locator: op/vllm/attention/paged_attention_v1.cu
  role: implementation
- key: local-paged-mcoplib-v2
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/attention/paged_attention_v2.cu#L1-L201
  locator: op/vllm/attention/paged_attention_v2.cu
  role: implementation
- key: local-paged-mcflashinfer-decode
  snapshot: kernel-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/batch_decode.cu#L1-L196
  locator: csrc/batch_decode.cu
  role: implementation
- key: local-paged-mcflashinfer-prefill
  snapshot: kernel-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/batch_prefill.cu#L1-L329
  locator: csrc/batch_prefill.cu
  role: implementation
- key: local-paged-tileops-gqa
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/attention/gqa/paged.py#L1-L1359
  locator: src/tileops/_kernels/attention/gqa/paged.py
  role: implementation
aliases:
- kernel-paged-attention
- paged
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
contracts: []
variants:
- id: paged-mcoplib-v1
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/attention/paged_attention_v1.cu
  code_sha256: 9cec350c2c5d2ee0ccaca0718f5b4c858fd2d4c8c828330c52f49bf9c89e9cb2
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
    - out/query [num_seqs, num_heads, head_size]; head_size in {32,64,80,96,112,120,128,192,256}
    - key_cache [num_blocks, num_kv_heads, head_size/x, block_size, x]; value_cache [num_blocks, num_kv_heads, head_size, block_size]
    - block_size in {8,16,32}; alibi optional; block-sparse parameters supported when blocksparse_vert_stride > 1
    - kv_cache_dtype auto/fp8/fp8_e4m3/fp8_e5m2 with k_scale/v_scale
    - 'C550: fp16/bf16 KV only; fp8/fp8_e4m3/fp8_e5m2 KV is C550-excluded until a C550 correctness run'
  correctness:
    status: unverified
    test_sources:
    - unit_test/test_paged_attention_v1.py
    tolerance: no numeric comparison; the test only times calls and calls mcoplib.lmdeploy.paged_attention_v1, not torch.ops._C.paged_attention_v1
    notes: The only test does not exercise this binding. Correctness of the _C entry is therefore unverified.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/paged_attention_v1.json
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: vLLM-compatible baseline paged decode; the only test times mcoplib.lmdeploy, not this binding. Use with an external numeric check.
  evidence:
  - wiki
- id: paged-mcoplib-v2
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/attention/paged_attention_v2.cu
  code_sha256: ae33df83150813e689bf2b2ae74f8c7a3ca80815a69f40cc7e877ea123b77bee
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
    - v1 contract plus exp_sums [num_seqs,num_heads,max_num_partitions], max_logits [same], tmp_out [num_seqs,num_heads,max_num_partitions,head_size]
    - same head_size and block_size sets as v1
    - 'C550: fp16/bf16 KV only; FP8 KV is C550-excluded until a C550 correctness run'
  correctness:
    status: unverified
    test_sources: []
    tolerance: no unit test
    notes: Split-KV partition variant; the repository has no paged_attention_v2 test.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/paged_attention_v2.json
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Use only with an external numeric harness; no in-repo test.
  evidence:
  - wiki
- id: paged-mcflashinfer-decode
  contract: null
  repository: mcflashinfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: csrc/batch_decode.cu
  code_sha256: d18e8beabe085db5a3cbc596ee0c18a59cdbf181c6867baf20c3f7f0b10cea19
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
    - 'BatchDecodeWithPagedKVCacheKernel: q [batch, num_qo_heads, head_dim]'
    - page_size {1,3,7,16}; batch {1,2,4,8}; qo heads 32; kv heads {32,8,4}; head_dim {64,128,256}
    - kv_layout NHD or HND; pos_encoding_mode {0,1}; FP16/BF16/FP8 E4M3/E5M2 KV
    - 'C550: fp16/bf16 KV only; FP8 E4M3/E5M2 KV is C550-excluded until a C550 correctness run'
  correctness:
    status: partial
    test_sources:
    - src/test_batch_decode.cu
    tolerance: atol=rtol=1e-3 in the GoogleTest reference comparison
    notes: GoogleTest source is not wired into a CMake target; no Python tests in the fork.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: src/bench_batch_decode.cu (nvbench, source-only)
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: FlashInfer-compatible paged decode; only for a McFlashInfer stack.
  evidence:
  - wiki
- id: paged-mcflashinfer-prefill
  contract: null
  repository: mcflashinfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: csrc/batch_prefill.cu
  code_sha256: c023d1e4a9b185cb965b14a13d4aa90ab0a3cae98012d85af40efb04f994e73f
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
    - BatchPrefillWithPagedKVCacheKernel and ragged sibling; q [qo_len, num_qo_heads, head_dim]
    - page_size 1 or 16 in tests; head_dim {64,128,256}; kv heads {4,8,32} short or {1,2,8} long
    - causal/non-causal, short/long/one-hot/zero-context, FP16/BF16/FP8 E4M3
    - 'C550: fp16/bf16 KV only; FP8 E4M3 KV is C550-excluded until a C550 correctness run'
  correctness:
    status: partial
    test_sources:
    - src/test_batch_prefill.cu
    tolerance: atol=rtol=1e-3
    notes: Source-only GoogleTest; no CMake target.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: src/bench_batch_prefill.cu (nvbench, source-only)
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Paged prefill, not decode; overlaps the FlashAttention page's McFlashInfer prefill variant.
  evidence:
  - wiki
- id: paged-tileops-gqa
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/attention/gqa/paged.py
  code_sha256: 4136f7b4113329c3bb5c5a46cdbd14ffc869dbbc008a297200242b6491a8a4d5
  backend: hybrid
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
    - q [T_q, H, D]; k_cache/v_cache [NP, PS, H_kv, D]; block_table [B, W]; cache_seqlens [B]; cu_seqlens_q [B+1]
    - H % H_kv == 0; PS > 0; optional q_scale/k_scale/v_scale for FP8
    - 'C550: fp16/bf16 KV only; FP8 KV is C550-excluded until a C550 correctness run'
    - page_size must be at least block_N for a page to hold a tile; one-page-holds-tile requires page_size % block_N == 0
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_gqa_paged.py
    - tests/ops/test_gqa_paged_autotune.py
    tolerance: 'workloads/numerics.py defaults: fp16 rtol=atol=1e-3, bf16 1.6e-2'
    notes: GQAPagedFwdOp at src/tileops/manifest/spec/attention.yaml:214; tests not run here.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_gqa.py (manifest workloads)
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Spec-driven TileLang paged GQA; the broadest paged contract here (GQA, FP8 KV, sinks, rope).
  evidence:
  - wiki
claims:
- id: variant-paged-mcoplib-v1
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-paged-mcoplib-v1
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/attention/paged_attention_v1.cu (sha256 9cec350c2c5d2ee0...)
  note: paged-mcoplib-v1（contract=None）：mcoplib@39511c53f37e:op/vllm/attention/paged_attention_v1.cu，sha256=9cec350c2c5d2ee0...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：out/query [num_seqs, num_heads, head_size]; head_size in {32,64,80,96,112,120,128,192,256}；key_cache [num_blocks, num_kv_heads, head_size/x, block_size, x]; value_cache [num_blocks, num_kv_heads, head_size, block_size]；正确性=unverified（The only test does not exercise this binding. Correctness of the _C entry is therefore unverified.）；性能=unmeasured（不推断）；选择=experimental（vLLM-compatible baseline paged decode; the only test times mcoplib.lmdeploy, not this binding. Use with an external numeric check.）。
- id: variant-paged-mcoplib-v2
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-paged-mcoplib-v2
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/attention/paged_attention_v2.cu (sha256 ae33df83150813e6...)
  note: paged-mcoplib-v2（contract=None）：mcoplib@39511c53f37e:op/vllm/attention/paged_attention_v2.cu，sha256=ae33df83150813e6...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：v1 contract plus exp_sums [num_seqs,num_heads,max_num_partitions], max_logits [same], tmp_out [num_seqs,num_heads,max_num_partitions,head_size]；same head_size and block_size sets as v1；正确性=unverified（Split-KV partition variant; the repository has no paged_attention_v2 test.）；性能=unmeasured（不推断）；选择=experimental（Use only with an external numeric harness; no in-repo test.）。
- id: variant-paged-mcflashinfer-decode
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-paged-mcflashinfer-decode
  locator: mcflashinfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006:csrc/batch_decode.cu (sha256 d18e8beabe085db5...)
  note: 'paged-mcflashinfer-decode（contract=None）：mcflashinfer@4d23f89fab84:csrc/batch_decode.cu，sha256=d18e8beabe085db5...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'', ''fp8-e4m3'', ''fp8-e5m2'']；形状约束：BatchDecodeWithPagedKVCacheKernel: q [batch, num_qo_heads, head_dim]；page_size {1,3,7,16}; batch {1,2,4,8}; qo heads 32; kv heads {32,8,4}; head_dim {64,128,256}；正确性=partial（GoogleTest source is not wired into a CMake target; no Python tests in the fork.）；性能=unmeasured（不推断）；选择=experimental（FlashInfer-compatible paged decode; only for a McFlashInfer stack.）。'
- id: variant-paged-mcflashinfer-prefill
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-paged-mcflashinfer-prefill
  locator: mcflashinfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006:csrc/batch_prefill.cu (sha256 c023d1e4a9b185cb...)
  note: paged-mcflashinfer-prefill（contract=None）：mcflashinfer@4d23f89fab84:csrc/batch_prefill.cu，sha256=c023d1e4a9b185cb...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp8-e4m3']；形状约束：BatchPrefillWithPagedKVCacheKernel and ragged sibling; q [qo_len, num_qo_heads, head_dim]；page_size 1 or 16 in tests; head_dim {64,128,256}; kv heads {4,8,32} short or {1,2,8} long；正确性=partial（Source-only GoogleTest; no CMake target.）；性能=unmeasured（不推断）；选择=experimental（Paged prefill, not decode; overlaps the FlashAttention page's McFlashInfer prefill variant.）。
- id: variant-paged-tileops-gqa
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-paged-tileops-gqa
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/attention/gqa/paged.py (sha256 4136f7b4113329c3...)
  note: paged-tileops-gqa（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/attention/gqa/paged.py，sha256=4136f7b4113329c3...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp8-e4m3']；形状约束：q [T_q, H, D]; k_cache/v_cache [NP, PS, H_kv, D]; block_table [B, W]; cache_seqlens [B]; cu_seqlens_q [B+1]；H % H_kv == 0; PS > 0; optional q_scale/k_scale/v_scale for FP8；正确性=partial（GQAPagedFwdOp at src/tileops/manifest/spec/attention.yaml:214; tests not run here.）；性能=unmeasured（不推断）；选择=supported（Spec-driven TileLang paged GQA; the broadest paged contract here (GQA, FP8 KV, sinks, rope).）。
- id: local-variant-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - local-paged-mcoplib-v1
  - local-paged-mcoplib-v2
  - local-paged-mcflashinfer-decode
  - local-paged-mcflashinfer-prefill
  - local-paged-tileops-gqa
  - wiki
  locator: frontmatter variants + kernel-* snapshots
  note: 本地 git show 在固定 commit 校验 5/5 个变体文件存在且 code_sha256 与声明一致。此核对只证明源码文件身份，不代表硬件支持、数值正确性或性能；无 preferred。
- id: paged-test-gaps
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-paged-mcoplib-v1
  - local-paged-mcoplib-v2
  - local-paged-mcflashinfer-decode
  - local-paged-mcflashinfer-prefill
  - local-paged-tileops-gqa
  locator: wiki/kernels/paged-attention.md#L235-L254
  note: mcoplib v1 唯一测试不调用该 _C binding、v2 无测试；McFlashInfer GoogleTest 未接线/无 CMake target；TileOPs tests 未运行；5 变体 correctness unverified/partial，均 performance unmeasured。
- id: paged-c550-fp8
  kind: doc
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-paged-tileops-gqa
  - local-paged-mcoplib-v1
  locator: wiki/kernels/paged-attention.md#L200-L234
  note: C550 仅 fp16/bf16 KV；fp8/fp8_e4m3/fp8_e5m2 KV 在 mcoplib v1/v2、McFlashInfer decode/prefill 与 TileOPs GQA 均标注 C550 排除直到 C550 正确性运行；page_size 须满足各变体与 TileOPs 的 page_size%block_N==0。
- id: paged-boundary
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - sdk-maca-3-8-2-6
  locator: wiki/kernels/paged-attention.md#L200-L234
  note: 测试未运行、绑定未测、McFlashInfer 未接线；C550/C600 无验证；无性能数据，不给 preferred。
---
# Paged attention (decode and prefill) on MACA

## 核心结论

- 5 个变体：mcoplib vLLM-compatible paged_attention v1 与 split-KV v2；McFlashInfer BatchDecode 与 BatchPrefillWithPagedKVCache；TileOPs spec-driven GQA paged（含 FP8 KV、sinks、rope）。
- mcoplib v1 支持 head_size ∈ {32,64,80,96,112,120,128,192,256}、block_size ∈ {8,16,32}、block-sparse（blocksparse_vert_stride>1）、kv_cache_dtype auto/fp8/fp8_e4m3/fp8_e5m2；v2 增加 exp_sums/max_logits/tmp_out 分区；C550 仅 fp16/bf16 KV，FP8 KV 在 C550 被排除直到有 C550 正确性运行。
- 正确性缺口：mcoplib v1 唯一测试不调用该 `_C` binding，v2 无测试；McFlashInfer GoogleTest 未接线、无 CMake target/Python 测试；TileOPs 测试读而未运行。因此 5 变体 correctness 均 unverified/partial。
- McFlashInfer decode 参数 page_size {1,3,7,16}、qo heads 32、kv heads {32,8,4}、head_dim {64,128,256}、NHD/HND、FP8 E4M3/E5M2 KV（C550 FP8 排除）；prefill 测试 page_size 1/16、head_dim 64/128/256。
- TileOPs paged GQA：q [T_q,H,D]、k/v_cache [NP,PS,H_kv,D]、block_table/cache_seqlens/cu_seqlens_q，H%H_kv==0，页须至少容纳 block_N 且 page_size%block_N==0，FP8 scale 可选（C550 FP8 排除）。

## 适用条件与反例

- 使用 mcoplib paged v1/v2 必须自备外部数值检查：仓库测试不覆盖 `_C` entry（v1）或完全缺失（v2）；不要以 test 存在当作绑定已验证。
- C550 上 FP8 KV cache（fp8/fp8_e4m3/fp8_e5m2）明确排除，仅 fp16/bf16 KV；McFlashInfer/TileOPs 同样标注 C550 FP8 排除。
- page_size/block_size/head_size/head_dim 集合因变体而异；TileOPs 还要求 page_size≥block_N 且整除 block_N，不能随意传 page size。
- McFlashInfer 测试 source-only 未接线，只适合已有 AOT 栈；无性能数据，不给 preferred。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 本地 git show 核对 mcoplib 39511c53（paged_attention_v1/v2）、McFlashInfer 4d23f89f（batch_decode/batch_prefill）、TileOPs 91622187（gqa/paged.py）变体文件存在且 sha256 一致；未运行。
- 旧 Wiki `wiki/kernels/paged-attention.md` 与 operator manual / kv-cache contract 记录参数、测试缺口与 C550 FP8 排除（2026-11-30）。
- 所有变体 performance=unmeasured。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/paged-attention.md#L1-L502)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：5 变体 correctness partial/unverified；mcoplib v1/v2 绑定无测试或无测试；McFlashInfer 测试未接线；测试未运行；C550 FP8 KV 排除；C550/C600 无运行；无性能数据/无 preferred；TileOPs manifest tests 未运行；FP8 KV 与 scale 语义未实测。

## 详细技术参考（固定旧 Wiki 快照）

For a runnable library starting point, see the
[McFlashInfer batch decode template](../examples/operator-template-mcflashinfer-batch-decode.md).
For block tables, see
[block sparse attention index offsets](../runbooks/int-overflow.md#block-sparse-attention-index-offsets)
for stride units, pointer bounds and index width.

## Operator Contract

Paged attention reads K/V from a block-addressed cache:

```text
for each request b:
  gather pages block_table[b, 0:ceil(seq_len[b]/block_size)]
  S = Q[b] K_cache^T * scale + alibi/mask
  O[b] = softmax(S) V_cache
```

The vLLM-style layout separates K and V caches:

| Tensor | Layout |
|---|---|
| `out`, `query` | `[num_seqs, num_heads, head_size]` |
| `key_cache` | `[num_blocks, num_kv_heads, head_size/x, block_size, x]` |
| `value_cache` | `[num_blocks, num_kv_heads, head_size, block_size]` |
| `block_tables` | `[num_seqs, max_num_blocks_per_seq]` int32 |
| `seq_lens` | `[num_seqs]` int32 |

`x` is the vector width used by the K-cache packing. `head_size` is one of
{32, 64, 80, 96, 112, 120, 128, 192, 256}; `block_size` is one of {8, 16, 32}
in this build. `paged_attention_v2` adds split-KV partition buffers:
`exp_sums`, `max_logits`, and `tmp_out`, each partitioned by
`max_num_partitions`. `kv_cache_dtype` accepts auto/fp8/fp8_e4m3/fp8_e5m2 with
`k_scale`/`v_scale`. Block-sparse attention is selected when
`blocksparse_vert_stride > 1`.

McFlashInfer uses its own paged contract: `q [batch, num_qo_heads, head_dim]`,
paged `k/v` with `page_size` and `kv_layout` (NHD/HND), `kv_indptr`,
`kv_last_page_len`, and optional positional encoding. TileOPs uses a
block-table contract with explicit `cache_seqlens` and `cu_seqlens_q`, plus
optional FP8 scales, sinks, and RoPE tables.

## Implementations (cross-repo)

- **mcoplib vLLM `_C` v1/v2** (`op/vllm/attention/paged_attention_v1.cu`,
  `..._v2.cu`, `attention_kernels.cuh`): upstream FasterTransformer/vLLM code,
  compiled for MACA by cucc but with no file-local MetaX marker. v1 is the
  single-pass decode; v2 is the split-KV partition + reduce form.
- **mcoplib LMDeploy** (`op/lmdeploy/ops/attention/attention_kernels.cu`):
  a separate paged-attention binding (`mcoplib.lmdeploy`). The file named
  `unit_test/test_paged_attention_v1.py` actually calls this binding.
- **McFlashInfer** (`csrc/batch_decode.cu`, `csrc/batch_prefill.cu`):
  FlashInfer's `BatchDecodeWithPagedKVCacheKernel` and paged/ragged prefill
  kernels, with xcore1000/1500 specialization inside `prefill.cuh`; the decode
  file is a generic CUDA body compiled for MACA.
- **TileOPs-Metax** (`src/tileops/_kernels/attention/gqa/paged.py`):
  `GQAPagedFwdKernel`, a TileLang paged GQA kernel with runtime request
  lengths, FP8 KV conversion at shared-memory load, optional rope/sinks, and
  split-key programs. The Op is `GQAPagedFwdOp` (`attention.yaml:214`).
- **TileOPs MHA** (`src/tileops/_kernels/attention/mha/decode_paged_ws.py`):
  a paged MHA decode kernel, distinct from the GQA Op.

## Variants

| Variant | Repository | Commit | Path | Correctness | Selection |
|---|---|---|---|---|---|
| `paged-mcoplib-v1` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/attention/paged_attention_v1.cu` | unverified | experimental |
| `paged-mcoplib-v2` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/attention/paged_attention_v2.cu` | unverified | experimental |
| `paged-mcflashinfer-decode` | mcflashinfer | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `csrc/batch_decode.cu` | partial | experimental |
| `paged-mcflashinfer-prefill` | mcflashinfer | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `csrc/batch_prefill.cu` | partial | experimental |
| `paged-tileops-gqa` | tileops-metax | `916221870e092fff9c2219ef7d15f2e52299e141` | `src/tileops/_kernels/attention/gqa/paged.py` | partial | supported |

Commit URLs:
`https://github.com/MetaX-MACA/mcoplib/commit/39511c53f37e309128284b5fd0097cbe3ee721de`,
`https://github.com/MetaX-MACA/McFlashInfer/commit/4d23f89fab846c48f40dc096a90fcb2b3ea3e006`,
`https://github.com/MetaX-MACA/TileOPs-Metax/commit/916221870e092fff9c2219ef7d15f2e52299e141`.

## MACA Implementation

The v1 host (`op/vllm/attention/paged_attention_v1.cu:163`) switches on
`head_size` (nine cases) and `block_size` (8/16/32), then dispatches on the KV
cache dtype. It uses `VLLM_DevFuncAttribute_SET_MaxDynamicSharedMemorySize` to
opt into the per-block dynamic shared memory, and the upstream
FasterTransformer/vLLM kernel signature
`vllm::paged_attention_v1_kernel<T, CACHE_T, HEAD_SIZE, BLOCK_SIZE,
NUM_THREADS, KV_DTYPE, IS_BLOCK_SPARSE>`. There is **no** `__MACA_ARCH__` or
`__builtin_mxc_*` in these files; the MACA port is at the build layer.

```cpp
// op/vllm/attention/paged_attention_v1.cu @ 39511c53
void paged_attention_v1(
    torch::Tensor& out,     // [num_seqs, num_heads, head_size]
    torch::Tensor& query,   // [num_seqs, num_heads, head_size]
    torch::Tensor& key_cache,   // [num_blocks, num_heads, head_size/x, block_size, x]
    torch::Tensor& value_cache, // [num_blocks, num_heads, head_size, block_size]
    int64_t num_kv_heads, double scale,
    torch::Tensor& block_tables, torch::Tensor& seq_lens,
    int64_t block_size, int64_t max_seq_len,
    const std::optional<torch::Tensor>& alibi_slopes,
    const std::string& kv_cache_dtype, torch::Tensor& k_scale,
    torch::Tensor& v_scale, const int64_t tp_rank,
    const int64_t blocksparse_local_blocks,
    const int64_t blocksparse_vert_stride,
    const int64_t blocksparse_block_size,
    const int64_t blocksparse_head_sliding_step);
```

v2 launches the same per-partition kernel and a second reduce kernel; the host
calls `paged_attention_v2_launcher` with `exp_sums`, `max_logits`, and
`tmp_out` plus the same 19-argument contract.

McFlashInfer's decode kernel is a generic `BatchDecodeWithPagedKVCacheKernel`
in `include/flashinfer/attention/decode.cuh`, parameterized by head dim, page
size, and KV layout; the MACA flags come from `flashinfer/jit/core.py`
(`-DUSE_MACA`, both xcore offload targets). Its prefill path is the one with
`__MACA_ARCH__ == 1000/1500` dispatch.

TileOPs `GQAPagedFwdKernel` is TileLang. It folds the KV group into the row
axis so one CTA owns a KV head and `block_M` query rows; request lengths are
runtime values, and the grid is an upper bound with per-tile exits. It loads a
page only when the tile's `block_N` fits the page; FP8 q/cache is converted to
16-bit in shared memory, and scales act on scores/output.

## Optimization Techniques

- **Partitioned decode (v2)**: splits the key range across partitions and
  reduces `exp_sums`/`max_logits`/`tmp_out`; this is the main long-context
  parallelism lever in the mcoplib path.
- **Block-size and head-size specialization**: compile-time `HEAD_SIZE`,
  `BLOCK_SIZE`, `NUM_THREADS`, and `KV_DTYPE` allow fully unrolled inner loops
  and static shared-memory layouts.
- **Packed K cache**: the `[head_size/x, block_size, x]` layout makes K loads
  coalesced across the `x` vector and block dimension.
- **Dynamic shared memory**: the host opts into the maximum dynamic smem so
  logits/output staging fits for large head sizes.
- **Block sparse**: `IS_BLOCK_SPARSE` plus vertical-stride parameters skip
  whole blocks; no separate sparse kernel is needed.
- **FP8 KV**: `k_scale`/`v_scale` dequantize on load; the McFlashInfer decode
  test covers E4M3/E5M2.
- **TileOPs paging**: one CTA per KV head and block of query rows, page-size
  awareness, FP8 conversion in shared memory, optional rope/sinks, and split
  key programs.

## Hardware Applicability

**C500.** The paged v1/v2 files are generic CUDA compiled for xcore1000; they
contain no C500-specific code. The C500 device query reports 104 APs, a
64-thread wave, 2048 threads/AP, and 64 KiB shared memory. The dynamic shared
memory request must fit that budget.

**C550.** Manual pages 034/035 claim C500/C550. No C550 hardware was
available, and no file has a C550 branch. Treat C550 as source-reported.

**C600/C600U.** The manual says C500/C550 only, but
`benchmark/config/paged_attention_v1.json` and `..._v2.json` list
`MetaX C500`, `MetaX C600-UL`, and `Metax C600-U` as device names. This is a
direct manual-vs-benchmark contradiction. The kernels themselves are generic;
C600U support is plausible but unverified.

## Correctness

- **v1**: `unit_test/test_paged_attention_v1.py` is a standalone benchmark
  script. It imports `mcoplib.lmdeploy`, builds a paged decode input, calls
  `mcoplib_ops.paged_attention_v1`, and measures time. `compare_ops()` only
  prints `mcoplib_time`; there is **no accuracy comparison**. It does not call
  `torch.ops._C.paged_attention_v1`. Therefore the `_C` v1 binding has no
  effective test.
- **v2**: no unit test at all. Only
  `benchmark/config/paged_attention_v2.json` exists.
- **McFlashInfer decode**: `src/test_batch_decode.cu` (GoogleTest) covers page
  sizes 1/3/7/16, batch 1/2/4/8, qo heads 32, kv heads 32/8/4, head dim
  64/128/256, FP16/BF16/FP8 E4M3/E5M2, atol=rtol=1e-3. It is not wired into a
  build target.
- **McFlashInfer prefill**: `src/test_batch_prefill.cu`, page 1/16, hdim
  64/128/256, short/long/one-hot/zero-context, 1e-3. Also unwired.
- **TileOPs**: `tests/ops/test_gqa_paged.py` and
  `test_gqa_paged_autotune.py`, using the shared dtype tolerance table.

Boundary cases: last-page length, page size smaller than `block_N`, zero-length
requests, `H/H_kv` ratios, causal boundary, block-sparse vertical stride,
FP8 scales, and `max_seq_len` padding to `block_size`.

## Performance

No benchmark was run. Available inputs:

- `benchmark/config/paged_attention_v1.json` and `..._v2.json`; the harness
  verifies a golden with a cosine gate before timing (default 0.999999), then
  uses 10 warmup iterations and 100 samples.
- McFlashInfer `src/bench_batch_decode.cu` and `bench_batch_prefill.cu`
  (nvbench; reports runtime plus global-memory read/write throughput).
- TileOPs `benchmarks/ops/bench_gqa.py` (manifest workloads).

No stored latency or bandwidth result exists in the repository for these
paged kernels. Do not infer C500 performance from the C600-U store/reshape
case studies; those are different ops.

## Variant Selection

1. **vLLM-compatible paged decode on C500, with an external numeric check**:
   `paged-mcoplib-v1`.
2. **Long-context decode where split-KV partitions are needed**:
   `paged-mcoplib-v2`, experimental because it has no test.
3. **FlashInfer AOT stack**: the McFlashInfer decode/prefill variants,
   experimental; their tests are source-only.
4. **TileLang, GQA, FP8 KV, sinks, or rope fused into paged attention**:
   `paged-tileops-gqa`, the broadest contract in this page.

There is no verified preferred variant: none has both a passing correctness
run and a benchmark run.

## Known Issues

- **The v1 "unit test" does not test v1.** It times the LMDeploy binding and
  performs no accuracy comparison. This is the most misleading filename in the
  paged-attention corpus.
- **v2 has no unit test.**
- **Manual 034/035 contradicts the benchmark device list**: C500/C550 only vs
  C500/C600-UL/C600-U.
- **Only block sizes 8/16/32 are compiled**; sizes 1/2/4/64/128/256 are
  deliberately omitted to reduce compile time.
- **Only nine head sizes are compiled**; other multiples of 16 require a code
  change, despite the upstream comment saying extension is easy.
- **The K-cache `x` packing is implicit** in the layout; a caller that passes a
  plain `[blocks, kv_heads, block, head_dim]` cache will read wrong data.
- **McFlashInfer tests/benchmarks are unwired** (no CMake), and the README
  discourages JIT.
- **McFlashInfer paged decode is generic CUDA**, not one of the xcore1000/
  xcore1500 specializations; only prefill/MLA have file-local arch dispatch.
- **TileOPs paged selection has no file-local `is_maca` branch**; MACA behavior
  comes from the generic TileLang target and the neighbouring GQA decode
  config, so re-verify the chosen config on C500.
- **TileOPs `GQADecodeLongContextKernel` dropped C500 at `60437414`**: the
  commit adds `supported_archs=[90]` (previously inherited `[80,89,90]`,
  `decode.py:908`), silently removing the C500 long-context split; the commit
  body only frames it as SM90 measurement scope. Do not read the old C500
  applicability from the inherited gate.

### flashattn paged/dequant path (`8f279843`)

Pin `8f279843ce18cb5c1c9e695267e28060d0b6273c` (`flashattn`; API evidence
`repo-flashattn-kvcache-contract`). Generator and dispatch context is on
[kernel-flash-attention](flash-attention.md#maca-implementation); the
write-side contract is on [kernel-kv-cache](kv-cache.md). All items below are
source-read at this pin, not runtime-verified.

- **Page-size validation contradicts its own README.** The TORCH path requires
  a positive power of two (`flash_api_fwd.cpp:346`;
  `flash_api_fwd_kvcache.cpp:74,378`), while `README_MX.md:305,384` says
  "multiple of 256". The rules are wrong in both directions: 768 is a multiple
  of 256 but rejected, and 2/4/8 are below the documented minimum but accepted.
  `page_size == 1` is further limited to `head_size_rounded == 128`
  (`flash_api_fwd.cpp:435`; `flash_api_fwd_kvcache.cpp:133`). Page addressing
  shifts by `__builtin_ctz(page_block_size)` (e.g.
  `flash_attn/utils/utils.h:2059,2373,2501,2521`), so power-of-two is the real
  contract. This is a doc/code mismatch, not a proven kernel bug for small
  power-of-two pages.
- **INT8-dequant scale copy ignores its own masks at every page size.**
  `copy_b32_scale_page_one` (used for all dequant page sizes) computes
  `row_mask` and `col_mask` but issues an unpredicated
  `__builtin_mxc_ldg_b32` (`flash_attn/utils/utils.h:2467-2477`), and the
  resolver indexes `block_table` with the unvalidated row
  (`flash_attn/utils/utils.h:2058-2064`).
  Callers in `fwd_kernel/xcore1000/flash_fwd_split_kernel_k64_dequant.h:235,264,272,296,332,350`
  forward `Is_even_K` (235 and 272 also forward `Is_even_MN`), so tail blocks
  can read scales or page ids out of range. Reachability: the dequant API
  requires head dim 128 and paged KV (`flash_api_fwd_kvcache.cpp:353,567`).
  Runtime severity depends on the `block_table` allocation.
- **Append/paged forces the split kernel while `num_splits` defaults to 0.**
  `mha_fwd_kvcache` copies the caller's `num_splits` and forces the split
  kernel for appended K, `cache_batch_idx`, or paged KV
  (`flash_api_fwd_kvcache.cpp:281-282`); the dequant host never stores its own
  `num_splits` argument, so the memset default 0 reaches its forced-split
  launch (`:324,588`; `flash_api/flash_parameter_utils.cpp:40`). The Python
  default is 0 (`flash_attn_interface.py:1539,1710`) and the docstrings claim 0
  selects a heuristic (`:1617-1619,1737`), but no wired TORCH-path code
  normalizes 0: the heuristic in `compute_params_numsplits`
  (`flash_api/flash_splitkv.cpp:121-165`, heuristic call at :160) and
  `update_params_numsplits` (`:167-183`) is definition-only, and the C API
  handles `num_splits < 1` separately
  (`capi/src/flash_parameter_utils.cpp:317-320`;
  `capi/src/flash_set_fwd_kvcache_parameter.cpp:186`). The launcher passes it
  to the grid helper (`flash_fwd_split_launch_template.h:32`), whose non-1
  branch computes a zero x/y/z extent (`flash_performance_mode.cpp:169-214`);
  the split dispatch sets `block_type=2` (`flash_fwd_dispatch_template.h:84`),
  i.e. a zero y extent. MACA behavior for a zero grid extent is unverified
  (launch error, no-op, or one block).

## Sources

- `doc-mcoplib-operator-manual` — pages 034 (`paged_attention_v1`), 035
  (`paged_attention_v2`), and 036 (`merge_attn_states`).
- `repo-mcoplib-readme` — pinned repository and build context.
- `repo-mcflashinfer-readme` — FlashInfer port, AOT/JIT guidance, unwired
  tests.
- `repo-tileops-readme` — spec-driven TileLang model and MACA status.
- `README_MX.md:305,384` — raw file at the pin; page-size wording.
- `repo-flashattn-kvcache-contract` — paged/append/dequant gates at the pin.
- `exp-c500-device-query` — C500 runtime properties.
- `sdk-maca-3-8-2-6` — compile-time environment and C550 absence.

## Worked template

The [BF16 grouped split-KV decode template](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-decode-attention/README.md)
uses a contiguous KV cache. It was rebuilt on C500, passed the independent
reference and KDA benchmark evidence check, and measured 28.42× on its main
workload against its task baseline. See the
[replay record](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-decode-attention/replay-c500/benchmark.json).
The paged variants in this page have different cache-addressing and mask
contracts.

## 相关卡与参考

- [kernel-flash-attention](flash-attention.md)
- [kernel-flashmla](flashmla.md)
- [kernel-rope](rope.md)
- [pattern-int-overflow](../runbooks/int-overflow.md)
- 旧 Wiki 固定来源：`wiki/kernels/paged-attention.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, attention, paged-attention, decode, prefill, paged, kv-cache, gqa, causal, split-k, benchmark-suite, test。
