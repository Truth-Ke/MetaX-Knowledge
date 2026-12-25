---
type: Operator
title: FlashMLA and MLA decode on MACA
description: MACA FlashMLA 与 MLA decode：xcore1000/xcore1500 dense、sparse decode/prefill、mcoplib fused MLA pre/post 与 McFlashInfer MLA 六个变体；shape/tile 约束、partial 测试与本地源码可用性边界。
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
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/flashmla.md#L1-L558
  locator: wiki/kernels/flashmla.md
  role: reference
- key: exp-c500-mcoplib-mla-offset
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-mcoplib-mla-offset.md#L1-L42
  locator: sources/experiments/exp-c500-mcoplib-mla-offset.md
  role: evidence
- key: doc-mcoplib-operator-manual
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-operator-manual.md#L1-L33
  locator: sources/docs/mcoplib-operator-manual.md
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
- key: repo-mcflashinfer-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcflashinfer/README.md#L1-L99
  locator: sources/repos/mcflashinfer/README.md
  role: reference
- key: commit-flashmla-569544b04a7b
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/flashmla/569544b04a7b.md#L1-L67
  locator: sources/commits/flashmla/569544b04a7b.md
  role: reference
- key: commit-flashmla-30f7561775f7
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/flashmla/30f7561775f7.md#L1-L55
  locator: sources/commits/flashmla/30f7561775f7.md
  role: reference
- key: commit-mcoplib-d63f1b4d27c5
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/d63f1b4d27c5.md#L1-L43
  locator: sources/commits/mcoplib/d63f1b4d27c5.md
  role: reference
- key: commit-mcoplib-d664aeb3731e
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/d664aeb3731e.md#L1-L47
  locator: sources/commits/mcoplib/d664aeb3731e.md
  role: reference
- key: local-mla-mcoplib-fused
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/attention/fused_mla.cu#L1-L165
  locator: op/sglang/csrc/attention/fused_mla.cu
  role: implementation
- key: local-mla-mcflashinfer
  snapshot: kernel-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla.cuh#L1-L109
  locator: include/flashinfer/attention/mla.cuh
  role: implementation
aliases:
- kernel-flashmla
- mtp
- sparse-attention
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
contracts: []
variants:
- id: mla-flashmla-dense-xcore1000
  contract: null
  repository: flashmla
  source_commit: b246af19465084b1a97d4de480c3ea0c1b356e4c
  code_path: csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h
  code_sha256: 0d7edfe4fab1ec6203c25eec898aa7c97fe12fa661388a6fc18b0d01abe0e060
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
    - q [b, s_q, h_q, 576]; paged KV [num_blocks, block_size, 1, 576]; out [b, s_q, h_q, 512]
    - s_q in {1,2} (MTP 1/2); block_size in {1,4,16,64}; varlen or fixed cache_seqlens
    - s_q >= 64 selects blockM 64, >= 32 selects 32, otherwise 16 (one-stage path below 32)
  correctness:
    status: partial
    test_sources:
    - tests/test_flash_mla.py
    tolerance: cos_diff < 1e-5 against an FP32 PyTorch SDPA reference, for output and LSE
    notes: Test read, not run. Covers b=128, s_q {1,2}, mean_sk {4096,8192,32768}, h_q {16,32,64,128}, d=576, dv=512.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/bench_flash_mla.py (triton.testing.do_bench; prints ms, TFLOPS, GB/s)
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Dense decode path with the widest checked-in tile set on C500/xcore1000. The code_path is the 64x16/8-wave tile; for s_q<32 the host dispatch in csrc/flash_kernel/flash_dense_mla_decode_kernel.h selects the 16x16/4-wave stage1 kernel instead. Treat the variant as the family and check the dispatch before hand-instantiating a tile.
  evidence:
  - wiki
- id: mla-flashmla-dense-xcore1500
  contract: null
  repository: flashmla
  source_commit: b246af19465084b1a97d4de480c3ea0c1b356e4c
  code_path: csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h
  code_sha256: fcf3731d2209ee11842aa08e204057523932dc99b89b3cf55e14177e29ab03d9
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - unknown
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - same 576/512 MLA decode contract
    - only blockM=64 is supported on xcore1500; blockN=32 is recommended
    - the 64x16 file exists but its instantiations are commented out of the build
  correctness:
    status: partial
    test_sources:
    - tests/test_flash_mla.py
    tolerance: cos_diff < 1e-5 (runtime arch selects this kernel)
    notes: Same test as xcore1000; the test does not pin which arch it ran on.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/bench_flash_mla.py
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: C600/xcore1500 decode; 128 KiB shared-memory cap, LDS transpose, K242 swizzle.
  evidence:
  - wiki
- id: mla-flashmla-sparse-decode
  contract: null
  repository: flashmla
  source_commit: b246af19465084b1a97d4de480c3ea0c1b356e4c
  code_path: csrc/flash_kernel/xcore1000/flash_fwd_sparse_mla_kernel_k64_64x16_8waves_xcore1000.h
  code_sha256: 7c2d8a7f4a8490184a6c3eede365630742b6333f96bd183dd0055a6bf1f876db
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
    - dense decode contract plus top-k indices [b, s_q, topk] int32 and indices_all_valid_per_q bool
    - 64x16 tile, 8 waves; even-topk fast path requires topk % blockN == 0
    - xcore1500 reuses this xcore1000 sparse kernel
  correctness:
    status: unverified
    test_sources: []
    tolerance: no sparse-indices coverage in tests/test_flash_mla.py
    notes: The dense test passes no indices, so this kernel is not exercised.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Sparse decode only; no test and no benchmark.
  evidence:
  - wiki
- id: mla-flashmla-sparse-prefill
  contract: null
  repository: flashmla
  source_commit: b246af19465084b1a97d4de480c3ea0c1b356e4c
  code_path: csrc/flash_kernel/xcore1000/sparse_prefill_kernel_64x16_8waves_xcore1000.h
  code_sha256: f2a6c2daba36f54dbe7037aa655294e7fb5f0e700e93f9a1fc5fb3f4ef393853
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    shape_constraints:
    - top-k sparse prefill, 64x16 tile, 8 waves
    - setup comments restrict sparse prefill to BF16; xcore1500 instantiates BF16 only
    - grid (h_q/blockM)*s_q; SparsePrefillParams carries topk and q_seq
  correctness:
    status: unverified
    test_sources: []
    tolerance: no test
    notes: Not exercised by tests/test_flash_mla.py.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Sparse prefill is BF16-only and unverified.
  evidence:
  - wiki
- id: mla-mcoplib-fused
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/sglang/csrc/attention/fused_mla.cu
  code_sha256: 977fdaa7cc7f499b81587f96bbb23abcde2ceb9bcbda12b84f3363446f0fa8f3
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - bf16
    shape_constraints:
    - 'fused_mla_RMS_rotary_emb: q [q_len, local_heads, 192], latent_cache [q_len,576], cos_sin [max,64] fp32, positions int64, norm_weight [512], kv_a [q_len,512]'
    - local heads {8,16,32,64,128}; kv_lora_rank=512, qk_nope=128, qk_rope=64, v=128
    - fused_mla_normal_kv_element_wise and fused_mla_absorb_rotary_emb are the other two entry points
  correctness:
    status: partial
    test_sources:
    - unit_test/test_fused_mla.py
    - unit_test/test_fused_mla_absorb_rope.py
    - unit_test/test_fused_mla_absorb_rope_deepseek.py
    tolerance: entry-specific; tests compare against torch MLA/RoPE references
    notes: This is the MLA pre/post-processing family, not a paged MLA attention kernel. Two accuracy fixes (d63f1b4, d664aeb) touch fused_mla_impl.cuh. The pinned absorb path can overflow 32-bit q_input in large token/head shapes; see exp-c500-mcoplib-mla-offset for the 64-bit archived candidate and evidence.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/fused_mla_RMS_rotary_emb.json, fused_mla_normal_kv_element_wise.json, fused_mla_absorb_rotary_emb.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Use for MLA RMS+RoPE and absorption fusion; pair it with an actual MLA attention kernel.
  evidence:
  - wiki
- id: mla-mcflashinfer
  contract: null
  repository: mcflashinfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: include/flashinfer/attention/mla.cuh
  code_sha256: 618c7b9eefe8ab999ef8631291a42e81b772cf723af5812c2760ef509271ac43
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
    - BatchMLAPagedAttentionKernel; CKV=512, KPE=64, paged KV cache
    - xcore1000 selects CTA_TILE_Q 64 or 32 (ctq64/ctq32); xcore1500 selects 1-stage or multistage
    - q_nope/q_pe split inputs; output 512
  correctness:
    status: unverified
    test_sources: []
    tolerance: no MLA correctness test in the fork (test_mla absent)
    notes: 'Only a benchmark exists: src/bench_batch_decode_mla.cu.'
  performance:
    status: unmeasured
    claims: []
    benchmark_source: src/bench_batch_decode_mla.cu (nvbench, source-only)
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Independent FlashInfer MLA implementation; unverified.
  evidence:
  - wiki
claims:
- id: variant-mla-flashmla-dense-xcore1000
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/flashmla.md#L280-L295
  note: mla-flashmla-dense-xcore1000（contract=None）：flashmla@b246af194650:csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h，sha256=0d7edfe4fab1ec62...。本地缺该 repository/commit 的固定源码，仅凭旧 Wiki 固定来源记录，未离线复核源码。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16']；形状约束：q [b, s_q, h_q, 576]; paged KV [num_blocks, block_size, 1, 576]; out [b, s_q, h_q, 512]；s_q in {1,2} (MTP 1/2); block_size in {1,4,16,64}; varlen or fixed cache_seqlens；正确性=partial（Test read, not run. Covers b=128, s_q {1,2}, mean_sk {4096,8192,32768}, h_q {16,32,64,128}, d=576, dv=512.）；性能=unmeasured（不推断）；选择=supported（Dense decode path with the widest checked-in tile set on C500/xcore1000. The code_path is the 64x16/8-wave tile; for s_q<32 the host dispatch in csrc/flash_kernel/flash_dense_mla_d）。
- id: variant-mla-flashmla-dense-xcore1500
  kind: code
  section: 契约与变体核对
  scope:
    platforms: unknown
  evidence:
  - wiki
  locator: wiki/kernels/flashmla.md#L280-L295
  note: mla-flashmla-dense-xcore1500（contract=None）：flashmla@b246af194650:csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h，sha256=fcf3731d2209ee11...。本地缺该 repository/commit 的固定源码，仅凭旧 Wiki 固定来源记录，未离线复核源码。 适用 chips=['unknown'] dtypes=['fp16', 'bf16']；形状约束：same 576/512 MLA decode contract；only blockM=64 is supported on xcore1500; blockN=32 is recommended；正确性=partial（Same test as xcore1000; the test does not pin which arch it ran on.）；性能=unmeasured（不推断）；选择=supported（C600/xcore1500 decode; 128 KiB shared-memory cap, LDS transpose, K242 swizzle.）。
- id: variant-mla-flashmla-sparse-decode
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/flashmla.md#L280-L295
  note: mla-flashmla-sparse-decode（contract=None）：flashmla@b246af194650:csrc/flash_kernel/xcore1000/flash_fwd_sparse_mla_kernel_k64_64x16_8waves_xcore1000.h，sha256=7c2d8a7f4a849018...。本地缺该 repository/commit 的固定源码，仅凭旧 Wiki 固定来源记录，未离线复核源码。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16']；形状约束：dense decode contract plus top-k indices [b, s_q, topk] int32 and indices_all_valid_per_q bool；64x16 tile, 8 waves; even-topk fast path requires topk % blockN == 0；正确性=unverified（The dense test passes no indices, so this kernel is not exercised.）；性能=unmeasured（不推断）；选择=experimental（Sparse decode only; no test and no benchmark.）。
- id: variant-mla-flashmla-sparse-prefill
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  locator: wiki/kernels/flashmla.md#L280-L295
  note: mla-flashmla-sparse-prefill（contract=None）：flashmla@b246af194650:csrc/flash_kernel/xcore1000/sparse_prefill_kernel_64x16_8waves_xcore1000.h，sha256=f2a6c2daba36f54d...。本地缺该 repository/commit 的固定源码，仅凭旧 Wiki 固定来源记录，未离线复核源码。 适用 chips=['c500', 'c550'] dtypes=['bf16']；形状约束：top-k sparse prefill, 64x16 tile, 8 waves；setup comments restrict sparse prefill to BF16; xcore1500 instantiates BF16 only；正确性=unverified（Not exercised by tests/test_flash_mla.py.）；性能=unmeasured（不推断）；选择=experimental（Sparse prefill is BF16-only and unverified.）。
- id: variant-mla-mcoplib-fused
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-mla-mcoplib-fused
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/sglang/csrc/attention/fused_mla.cu (sha256 977fdaa7cc7f499b...)
  note: 'mla-mcoplib-fused（contract=None）：mcoplib@39511c53f37e:op/sglang/csrc/attention/fused_mla.cu，sha256=977fdaa7cc7f499b...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''bf16'']；形状约束：fused_mla_RMS_rotary_emb: q [q_len, local_heads, 192], latent_cache [q_len,576], cos_sin [max,64] fp32, positions int64, norm_weight [512], kv_a [q_len,512]；local heads {8,16,32,64,128}; kv_lora_rank=512, qk_nope=128, qk_rope=64, v=128；正确性=partial（This is the MLA pre/post-processing family, not a paged MLA attention kernel. Two accuracy fixes (d63f1b4, d664aeb) touch fused_mla_impl.cuh. The pinned absorb path can overflow 32-bit q_input in large token/head shapes;）；性能=unmeasured（不推断）；选择=supported（Use for MLA RMS+RoPE and absorption fusion; pair it with an actual MLA attention kernel.）。'
- id: variant-mla-mcflashinfer
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-mla-mcflashinfer
  locator: mcflashinfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006:include/flashinfer/attention/mla.cuh (sha256 618c7b9eefe8ab99...)
  note: 'mla-mcflashinfer（contract=None）：mcflashinfer@4d23f89fab84:include/flashinfer/attention/mla.cuh，sha256=618c7b9eefe8ab99...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'']；形状约束：BatchMLAPagedAttentionKernel; CKV=512, KPE=64, paged KV cache；xcore1000 selects CTA_TILE_Q 64 or 32 (ctq64/ctq32); xcore1500 selects 1-stage or multistage；正确性=unverified（Only a benchmark exists: src/bench_batch_decode_mla.cu.）；性能=unmeasured（不推断）；选择=experimental（Independent FlashInfer MLA implementation; unverified.）。'
- id: local-variant-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - local-mla-mcoplib-fused
  - local-mla-mcflashinfer
  - wiki
  locator: frontmatter variants + kernel-* snapshots
  note: 本地 git show 在固定 commit 校验 2/6 个变体文件存在且 code_sha256 与声明一致；4 个变体本地不可用（仅旧 Wiki 记录）：mla-flashmla-dense-xcore1000(flashmla@b246af19), mla-flashmla-dense-xcore1500(flashmla@b246af19), mla-flashmla-sparse-decode(flashmla@b246af19), mla-flashmla-sparse-prefill(flashmla@b246af19)。此核对只证明源码文件身份，不代表硬件支持、数值正确性或性能；无 preferred。
- id: mla-local-pins
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - repo-flashmla-readme
  - local-mla-mcoplib-fused
  - local-mla-mcflashinfer
  locator: wiki/kernels/flashmla.md#L223-L254
  note: 本地可核 mcoplib 39511c53 与 McFlashInfer 4d23f89f 文件；FlashMLA 目标 pin b246af19 本地缺失（clone HEAD 82c9f1bb 不同）；FlashMLA 测试 read-not-run 且不固定 arch；McFlashInfer 仅有 bench；均未运行、无性能数据。
- id: mla-sparse-boundary
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - repo-flashmla-kernel-traits
  - local-mla-mcoplib-fused
  locator: wiki/kernels/flashmla.md#L223-L254
  note: sparse decode 需 top-k int32 索引且 even-topk 要求 topk%blockN==0；sparse prefill 限 BF16；dense 测试不覆盖 sparse；mcoplib fused MLA 是 pre/post RMS+RoPE/absorption 而非 paged attention kernel，且 absorb 路径大 shape 有 32-bit 溢出风险；xcore1500 仅 blockM=64。
---
# FlashMLA and MLA decode on MACA

## 核心结论

- MLA decode 契约：q [b,s_q,h_q,576]、paged KV [num_blocks,block_size,1,576]、out [b,s_q,h_q,512]；s_q∈{1,2}（MTP 1/2）、block_size∈{1,4,16,64}、varlen 或 fixed cache_seqlens。
- FlashMLA 变体（FlashMLA repo b246af19）按 xcore1000/xcore1500 与 dense/sparse 分：xcore1000 dense 有 64x16/8-wave tile 与宽 tile 集；xcore1500 仅 blockM=64、推荐 blockN=32、64x16 实例化被注释；sparse decode 需 top-k int32 索引且 even-topk 要求 topk%blockN==0；sparse prefill 限 BF16。
- mcoplib `mla-mcoplib-fused` 是 MLA pre/post-processing 融合（RMS+RoPE、absorption），不是 paged MLA attention kernel；需要与实际 attention kernel 配对，且旧 Wiki 记录 absorb 路径在大 token/head 形状下有 32-bit 溢出风险（两处 accuracy fix 提交 d63f1b4/d664aeb）。
- McFlashInfer `include/flashinfer/attention/mla.cuh` BatchMLAPagedAttention（CKV=512,KPE=64），xcore1000 CTA_TILE_Q 64/32，xcore1500 1-stage/multistage；仅有 bench_batch_decode_mla.cu，无正确性测试。
- FlashMLA 源码 pin b246af19 与本地 mcFlashMLA clone（HEAD 82c9f1bb，含 d4d889f/30f7561 等祖先）不一致且目标 commit 本地缺失，因此 4 个 FlashMLA 变体仅旧 Wiki 固定记录；mcoplib 与 McFlashInfer 变体本地可核。

## 适用条件与反例

- 不要把 sparse decode/prefill 当 dense 路径：sparse 需要 top-k indices 与 indices_all_valid_per_q，sparse prefill 仅 BF16；dense 测试不覆盖 sparse kernel。
- mcoplib fused MLA 只做 pre/post 处理（RMS+RoPE/absorption），不能替代 paged MLA attention；需配对真实 attention kernel，并注意大 token/head 的 32-bit 溢出风险。
- xcore1500 与 xcore1000 tile 集合不同；C600/xcore1500 变体本地缺源码且无架构固定测试（同一测试未注明运行 arch）。
- 所有变体 performance=unmeasured，无 preferred；FlashMLA 与 McFlashInfer 测试未运行/只读。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 本地校验 mcoplib 39511c53 (`op/sglang/csrc/attention/fused_mla.cu`) 与 McFlashInfer 4d23f89f (`include/flashinfer/attention/mla.cuh`) 变体存在且哈希一致；FlashMLA `b246af19` 本地 mcFlashMLA 缺该 commit，4 个 FlashMLA 变体仅旧 Wiki 固定记录。
- 旧 Wiki `wiki/kernels/flashmla.md` 与 `sources/experiments/exp-c500-mcoplib-mla-offset.md`、`sources/docs/mcoplib-operator-manual.md` 记录 kernel tile、测试与 offset 实验（2026-11-30）；本仓未重跑。
- 所有 6 变体 performance=unmeasured。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/flashmla.md#L1-L558)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：FlashMLA b246af19 源码本地缺失（本地 clone HEAD 82c9f1bb 不同），4 个 FlashMLA 变体未离线复核源码/行号；sparse decode/prefill 未被 dense 测试覆盖；McFlashInfer 无正确性测试；FlashMLA 测试未运行且不固定 arch；mcoplib absorb 32-bit 溢出与两处 accuracy fix 未在本仓验证；C550/C600 未测；无性能数据/无 preferred。

## 详细技术参考（固定旧 Wiki 快照）

## Operator Contract

Multi-head Latent Attention (MLA) compresses keys/values into a latent vector.
DeepSeek-style decode uses:

```text
q_nope : 512 = kv_lora_rank
q_pe   :  64 = qk_rope_head_dim
KV latent : 576 = 512 (c_KV) + 64 (k_PE)
output    : 512 = v_head_dim
h_kv      : 1 (all query heads share one latent KV head)
```

The matrix-absorption form folds the up-projection into the query and the
down-projection into the output, so the kernel reads the 576-wide latent cache
instead of materialized per-head K/V. Paged KV cache block sizes are powers of
two (1, 4, 16, 64 in the tests). MTP means `s_q > 1` (two query tokens are
tested).

| Implementation | Inputs | Outputs | Notes |
|---|---|---|---|
| FlashMLA dense | `q [b, s_q, h_q, 576]`, paged KV `[pages, block_size, 1, 576]`, `block_table`, `cache_seqlens` | `out [b, s_q, h_q, 512]`, `lse` | FP16/BF16 only; `get_mla_metadata` computes tile scheduler metadata and `num_splits` |
| FlashMLA sparse decode | dense inputs + `indices [b, s_q, topk]` int32 + `indices_all_valid_per_q` bool | same | xcore1500 reuses the xcore1000 sparse kernel |
| FlashMLA sparse prefill | q/kv + top-k indices | output | BF16 only |
| mcoplib `fused_mla_*` | q `[q_len, heads, 192]`, latent `[q_len,576]`, `cos_sin [max,64]`, `positions`, `norm_weight [512]`, `kv_a [q_len,512]` | updated q/latent/kv_a | **Pre/post-processing, not attention**: fused RMSNorm + RoPE, KV element-wise normalization, and absorption RoPE |
| McFlashInfer MLA | `q_nope`/`q_pe`, paged `ckv` 512 + `kpe` 64, `kv_indptr`, `kv_last_page_len`, `num_qo_heads`, `sm_scale` | `o [batch, num_qo_heads, 512]` | xcore1000 ctq64/ctq32; xcore1500 1-stage/multistage |

FP8 KV is explicitly rejected in FlashMLA (`csrc/flash_api/flash_api.cpp`:
"Sparse fp8 MLA is not supported", "FP8 KV Cache is not supported", "flash mla
with kvcache api not support fp8 now"). Do not infer FP8 support from the
separate FP8 GEMM/cache work elsewhere in the corpus.

## Implementations (cross-repo)

- **FlashMLA** (`MetaX-MACA/FlashMLA`, `b246af19`): a forward-only,
  FlashAttention-2-2.6.3-derived MLA implementation. It has dense decode,
  split-KV combine, sparse decode, sparse prefill, and a metadata/tile-scheduler
  kernel. There is no backward and no training path. The repository vendors a
  546-header / 548-file mcTlass bundle (headers plus `.gitignore` and 1 repository metadata file) and declares an absent `csrc/cutlass` submodule.
- **mcoplib fused MLA** (`op/sglang/csrc/attention/fused_mla.cu`): SGLang's MLA
  fusion family, with `fused_mla_RMS_rotary_emb`,
  `fused_mla_normal_kv_element_wise`, and `fused_mla_absorb_rotary_emb`. It
  prepares q/latent/KV for an MLA attention backend; it does not itself run
  paged MLA attention. Manual pages 110/146/147 cover the three fused ops
  (101/105 are `lightning_attention_decode`, a linear-attention op).
- **McFlashInfer MLA** (`include/flashinfer/attention/mla.cuh` +
  `csrc/batch_mla_{plan,run}.cu`): FlashInfer's independent paged MLA decode,
  with xcore1000 ctq64/ctq32 and xcore1500 1-stage/multistage kernels. Its
  NVIDIA `*_sm90*`, `mla_hopper.cuh`, and `cutlass_mla.cu` files are separate
  and are not part of the MACA dispatch.
- **TileOPs-Metax** has MLA TileLang kernels (`MLADenseDecodeFwdOp`,
  `MLAPagedFwdOp`, `MLAVarlenFwdOp`, `MLADenseBwdOp`, `MLAVarlenBwdOp`,
  `MLAKVCacheWriteFwdOp`) with tests and a `bench_mla.py`. They are not pinned
  as variants on this page because the mcoplib/FlashMLA/McFlashInfer paths are
  the vendor MACA implementations; the TileOPs `MLADecodeMMAKernel` name means
  NVIDIA MMA, not MetaX MACA.

## Variants

| Variant | Repository | Commit | Path | Correctness | Selection |
|---|---|---|---|---|---|
| `mla-flashmla-dense-xcore1000` | flashmla | `b246af19465084b1a97d4de480c3ea0c1b356e4c` | `.../xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h` | partial | supported |
| `mla-flashmla-dense-xcore1500` | flashmla | `b246af19465084b1a97d4de480c3ea0c1b356e4c` | `.../xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h` | partial | supported |
| `mla-flashmla-sparse-decode` | flashmla | `b246af19465084b1a97d4de480c3ea0c1b356e4c` | `.../xcore1000/flash_fwd_sparse_mla_kernel_k64_64x16_8waves_xcore1000.h` | unverified | experimental |
| `mla-flashmla-sparse-prefill` | flashmla | `b246af19465084b1a97d4de480c3ea0c1b356e4c` | `.../xcore1000/sparse_prefill_kernel_64x16_8waves_xcore1000.h` | unverified | experimental |
| `mla-mcoplib-fused` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/sglang/csrc/attention/fused_mla.cu` | partial | supported |
| `mla-mcflashinfer` | mcflashinfer | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `include/flashinfer/attention/mla.cuh` | unverified | experimental |

Commit URLs:
`https://github.com/MetaX-MACA/FlashMLA/commit/b246af19465084b1a97d4de480c3ea0c1b356e4c`,
`https://github.com/MetaX-MACA/mcoplib/commit/39511c53f37e309128284b5fd0097cbe3ee721de`,
`https://github.com/MetaX-MACA/McFlashInfer/commit/4d23f89fab846c48f40dc096a90fcb2b3ea3e006`.

## MACA Implementation

FlashMLA dispatches on the runtime architecture (`mcGetCurrentDeviceProperties`,
`arch = major*100 + minor`) through `Arch::xcore1000` / `Arch::xcore1500`.
`setup.py` gives each `*_xcore1000.cu` and `*_xcore1500.cu` its own
`--offload-arch` rule and maps `FLASHATTN_BUILD_PROJECTS=C500` to xcore1000 and
`C600` to xcore1500. The traits file supplies the 16x16x16 / 16x16x32 F16/BF16
MACA MMA atoms and LDS-transpose copy atoms.

```cpp
// include/flashinfer/attention/mla.cuh @ 4d23f89, McFlashInfer's independent MLA
__global__ __launch_bounds__(KTraits::NUM_THREADS)
void BatchMLAPagedAttentionKernel(const Params params) {
#if (__MACA_ARCH__ == 1000)
  if constexpr (KTraits::CTA_TILE_Q == 64) {
    batch_mla_paged_attention_kernel_xc1000_ctq64<KTraits, Params>(params);
  } else if constexpr (KTraits::CTA_TILE_Q == 32) {
    batch_mla_paged_attention_kernel_xc1000_ctq32<KTraits, Params>(params);
  } else {
    FLASHINFER_RUNTIME_ASSERT("Unsupported CTA_TILE_Q");
  }
#elif (__MACA_ARCH__ == 1500)
  if constexpr (KTraits::NUM_STAGES == 1) {
    batch_mla_paged_attention_kernel_xc1500_1stage<KTraits, Params>(params);
  } else {
    batch_mla_paged_attention_kernel_xc1500_multistage<KTraits, Params>(params);
  }
#else
  FLASHINFER_RUNTIME_ASSERT("Unsupported MACA architecture");
#endif
}
```

FlashMLA dense tiles:

- xcore1000: 16x16/4 waves (one-stage and split), 32x16/4 waves, 64x16/8 waves.
  `seqlen_q >= 64 -> blockM 64`, `>= 32 -> 32`, else 16 (one-stage below 32).
- xcore1500: 64x32/8 waves and 64x16/8 waves; only blockM=64 dense is
  supported, blockN=32 recommended, and the 64x16 instantiations are commented
  out of `setup.py`. Shared-memory cap is 64 KiB on xcore1000 and 128 KiB on
  xcore1500; smem swizzles 424/242/333, with LDS_TRANS + K242 on xcore1500.

Split-KV combine uses `COMBINE_BLOCKM_SWITCH` to pick blockM 1/2/4/16 and
`NUMSPLITS_SWITCH` to map `kLogMaxSplits` 1..8 (up to 256 splits), with
64/128/256 threads. `get_mla_metadata` runs a single 32-thread block and
returns tile scheduler metadata plus `num_splits`.

The mcoplib fused kernels specialize on `(num_local_heads, kv_lora_rank,
qk_nope_head_dim, qk_rope_head_dim)` with heads 8/16/32/64/128 and
512/128/64. `op/sglang/include/fused_mla_impl.cuh` was fixed twice for
`fused_mla_absorb_rotary_emb` accuracy (`d63f1b4`, `d664aeb`).

### mcTlass and CuTe consumer surface

FlashMLA uses its vendored `csrc/mctlass` bundle as a type/CuTe layer, not as
an mcTlass GEMM runtime API. At `b246af19`:

- Includes: every kernel/softmax/traits file uses `<mctlass/mctlass.h>`,
  `<mctlass/array.h>`, `<mctlass/numeric_types.h>`
  (`xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:7-9`);
  `kernel_traits.h:11-13` adds `mctlass/layout/layout.h`; `flash_mla.h:10`
  uses `mctlass/bfloat16.h`; `flash_api.cpp:9` is the only
  `mctlass/fast_math.h` user. All resolve to `csrc/mctlass/include`
  (`setup.py:428-436`), not to the SDK.
- API used: `mctlass::half_t`/`bfloat16_t` (`kernel_traits.h:17,26-33`),
  `mctlass::Array`/`NumericArrayConverter` via `CONVERT_TENSOR_TYPE`
  (`utils.h:237-251`), `mctlass::ceil_div` (`flash_api.cpp:79,88`;
  `flash_fwd_mla_metadata.cu:47`), and CuTe `MMA_Atom<MACA_16x16x16_*>` /
  `MACA_16x16x32_*` plus `Copy_Traits<MACA_LDS_TRANS_4X16>`
  (`kernel_traits.h:26-42`). No `mctlass::gemm`, `mctlass::arch` or
  `frontend_op` instantiation appears outside the vendored tree.
- Bundle identity: 548 files (475 mctlass + 71 cute + .gitignore and 1 repository metadata file,
  the same 151-file addition set as the other consumer vendors)
  with no README/`version.h`; it is a CuTe-era mcTlass, not public 2.20.2 and not
  SDK 3.8.2.6. The public tree has no `cute/` at all; the SDK has the same
  71 cute paths but 9-11 of them differ from the vendor. Public's MACA Base
  specializations are also absent from the vendor.
- Build: `--offload-arch` is chosen per file suffix (`setup.py:109-111,
  157-171`); `-DXCORE1000`/`-DXCORE1500` appear only in single-arch builds
  (`:373,:377`); `CUCC_TARGETS` covers common sources (`:379-381`).

**Vendored-tree delta and reachability (source-read, no runtime).** The bundle
at `b246af1` was audited as a third artifact:

- Its root/arch/detail/platform slice is 69 files / 45,606 lines and its
  transform/reduction/thread/pipeline/collective slice is 55 files / 30,938
  lines; all were read to EOF. In the 69-file slice, 69/69 files `cmp`-differ
  from public 2.20.2 (`3d125cd`); the SDK copy is also a different file set.
  Representative widths are vendor `array.h` 2,461 lines vs SDK 585, vendor
  `numeric_conversion.h` 2,649 vs SDK 1,815, and vendor `mma_sm80.h` 2,339 vs
  SDK 3,066. No public/SDK line number applies to these files.
- Direct consumer includes are the seven headers listed above. The transitive
  closure of the 55-file slice reaches exactly two files: `gemm/gemm.h` (via
  `csrc/utils/utils.h:25-28` -> `mctlass/array.h` -> `functional.h` ->
  `arch/mma.h` -> `gemm/gemm.h`) and `transform/thread/unary_op.h` (via
  `numeric_conversion.h`). No FlashMLA TU reaches `gemm/device/*`,
  `gemm/kernel/*`, the collective/pipeline layer, or `reduction/*`.
- Build-visible conversion facts: `setup.py:395-425` defines
  `__FAST_HALF_CVT__`, adds `--use_fast_math`, `-Xclang -menable-no-nans` and
  `-fno-strict-aliasing`, and does **not** define `__FAST_BF16_CVT__`.
  Consequently float->bf16 uses the round-half-up/no-NaN-check constructor at
  FlashMLA-vendor `bfloat16.h:84-125` via `numeric_conversion.h:1017-1052`;
  the float->int8/uint8 packed converters are uninitialized-return stubs
  guarded by `__CUDACC_VER_MAJOR__` (`numeric_conversion.h:1126-1128`, int8
  2-wide at `:1161-1179`). Numerical impact is inferred; no kernel was
  compiled or run for these claims. The converter call site is the
  `utils.h:237-251` path already listed above.

## Optimization Techniques

- **Matrix absorption**: removes per-head K/V materialization; the kernel reads
  the 576-wide latent and writes 512-wide output.
- **Page-size specialization**: block sizes 1, 4, 16, 64; the kernel reads the
  block table and page offset.
- **Split-KV + tile scheduler**: `get_mla_metadata` chooses `num_splits` and
  tile metadata; the combine kernel merges partial O/LSE.
- **Per-arch tiles and swizzles**: xcore1000 4-wave/8-wave tiles; xcore1500
  LDS transpose and K242 swizzle for its 128 KiB shared memory.
- **B128 copy helpers**: `flash::copy_b128`, `copy_b32_sparse`, and
  `copy_b128_bsm_async` move q/k tiles and sparse rows.
- **MTP**: `s_q` 1 or 2 is handled by the same kernel family, avoiding a
  separate speculative-decoding kernel.
- **Sparse top-k**: indices are staged through shared memory as `int4` groups;
  the sparse mask is applied to `acc_s`.
- **Fusion around attention**: mcoplib's RMSNorm+RoPE and absorption fusions
  remove separate normalization/RoPE passes before the attention kernel.

## Hardware Applicability

**C500.** xcore1000 kernels, 64 KiB shared-memory cap, 4-wave and 8-wave
tiles. The C500 device query reports 104 APs and a 64-thread wave.

**C550.** Same XCORE 1.0 family as C500. FlashMLA has no C550-specific path or
test, so the xcore1000 kernels, 64 KiB shared-memory cap and 4/8-wave tiles are
**family-inherited C500-class defaults**, not C550 measurements. No C550
correctness or benchmark exists; confirm on a C550 host before a measured claim.

**C600/xcore1500.** FlashMLA README claims C500 and C600; the code calls the
arch xcore1500. The wiki uses `c600u` as the closest chip id, but the
C600/C600U/C600UL mapping is unresolved. C600U-specific correctness and
performance are not verified.

The `Sm80`/`Sm90` tokens in the vendored mcTlass headers are template
ArchTags, not MetaX chip names; do not map them to C500/C600.

## Correctness

- `tests/test_flash_mla.py` (pytest) is the dense decode test. It builds an
  FP32 PyTorch SDPA reference and asserts `cos_diff < 1e-5` for output and LSE.
  Shapes: `b=128`, `s_q {1,2}`, `mean_sk {4096,8192,32768}`, `h_q
  {16,32,64,128}`, `h_kv=1`, `d=576`, `dv=512`, `causal=True`, varlen
  `{False,True}`, `block_size {1,4,16,64}`, FP16/BF16.
- The test passes **no sparse indices**, so neither sparse kernel is covered.
- `benchmark/bench_flash_mla.py` compares `torch`, `flash_mla`, `flash_infer`,
  and a Triton MLA; it asserts `atol=rtol=1e-2` for LSE in comparison mode but
  is primarily a timing script.
- mcoplib `test_fused_mla.py`, `test_fused_mla_absorb_rope.py`, and
  `test_fused_mla_absorb_rope_deepseek.py` cover the fusion family.
- McFlashInfer has **no MLA correctness test** (`test_mla` absent); only
  `src/bench_batch_decode_mla.cu`.

No test was executed on this wiki host. Dense decode is `partial` because a
test source exists; sparse and McFlashInfer MLA are `unverified`.

## Performance

No benchmark was run. `benchmark/bench_flash_mla.py` reports milliseconds,
TFLOPS (`s_q*total_seqlens*h_q*(d+dv)*2`), and GB/s for
`b=128, s_q=1, head=128, seq 1024..32768, d=576, dv=512, BF16`, with optional
per-target CSV output. No result CSV is stored in the repository. The mcoplib
fused-MLA benchmark configs exist, but no measured numbers are recorded here.

FlashMLA's README labels `tests/test_flash_mla.py` as a "Benchmark"; it is the
correctness test. Do not use it as performance evidence.

## Variant Selection

1. **C500 dense MLA decode**: `mla-flashmla-dense-xcore1000`.
2. **C600/xcore1500 dense MLA decode**: `mla-flashmla-dense-xcore1500`, with
   the chip-label caveat.
3. **Top-k sparse MLA decode or prefill**: the corresponding FlashMLA sparse
   variant, experimental only; there is no test coverage.
4. **MLA RMSNorm/RoPE/absorption fusion in an SGLang-style stack**:
   `mla-mcoplib-fused`; pair it with a real attention kernel.
5. **McFlashInfer AOT stack needing its paged MLA API**: `mla-mcflashinfer`,
   experimental and untested.

No variant is preferred: none has both a passing correctness run and a
benchmark run.

## Known Issues

On the pinned mcoplib fused MLA absorb path, the BMM and RoPE q_input
addresses can wrap in 32 bits. The round-9 64-bit candidate passed the
independent reference on the affected contract shapes. See the
[C500 offset experiment](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-mcoplib-mla-offset.md).

- **FP8 KV is rejected** by FlashMLA at the API level; sparse FP8 is also
  rejected. This is a hard restriction, not a missing tuning option.
- **Sparse decode and sparse prefill have no tests or benchmarks.** The dense
  test passes no indices.
- **V cache is silently ignored in MLA kernels from `48b347b` onward.** The
  kernel aliases `sV` to `sK` and takes V as `K[:, :512]`; a distinct `vcache`
  is accepted, shape-checked and never read, so passing one gives plausible
  wrong numbers. See `pattern-silent-wrong-answer`.
- **Optional `indices_all_valid_per_q` can be dereferenced while disengaged**
  at `flash_api.cpp:138/237` when `indices` is supplied; this is a host
  crash/UB, not a clean error. See `pattern-silent-no-launch`.
- **HEAD requires `head_size == 576`** (`flash_api.cpp:272`). No pinned
  source has an xcore1500 hdim-512 early-return path; the earlier "hdim 512
  prints and returns" wording has no locator at `b246af19`. Do not apply the
  flashattn xcore1500-512 behavior to FlashMLA.
- **64x16 tile stages 64x576 Q (72 KiB) against a 64 KiB kSmemSize cap** in
  `48b347b`/`2e747f0`; the later Nope/Rope Q staging avoids it. Latent shared
  memory OOB.
- **Sparse decode reloads top-k index windows without a `topk` bound**; OOB
  when `2048 < topk` and `topk % 2048 != 0`. See `pattern-int-overflow`.
- **xcore1500 dense is blockM=64 only**, and the 64x16 file is not built.
- **Version/label mismatch**: the README calls the correctness test a
  benchmark; `flash_mla/__init__.py:2` does define `__version__ = "1.0.1"`,
  so the mismatch is a missing tag/README version, not a missing package
  version; README says mctlass must be downloaded while the snapshot vendors
  it.
- **Chip mapping is unresolved**: xcore1000 = C500 is well supported;
  xcore1500 is called C600, while the wiki id is `c600u`.
- **mcoplib `fused_mla` is not an attention kernel.** It fuses RMSNorm, RoPE,
  and absorption around MLA; do not count it as a FlashMLA equivalent.
- **Two accuracy fixes** (`d63f1b4`, `d664aeb`) touched
  `fused_mla_impl.cuh`, so pinned older commits may be numerically wrong.
- **McFlashInfer MLA has no correctness test**, only a benchmark; its NVIDIA
  `*_sm90*`/`cutlass_mla` files are a separate path.
- **Do not conflate with FlashAttention**: no backward, no GQA prefill engine,
  different head-dim contract.
- **Dispatch debug-only check**: `flash_fwd_dispatch_template.h:74,88` asserts
  `params.is_bf16` on `SparsePrefillParams`, which has no such member
  (`flash_mla.h:162-185`). Release builds compile because NDEBUG elides the
  assert; debug builds fail.
- **One 16x16 implementation is dead**: the non-stage1
  `xcore1000/..._16x16_4waves_xcore1000.h` is commented out of the include
  list (`flash_dense_mla_decode_kernel.h:19`); the stage1 file defines the
  same function name and is the compiled path.
- **Built-but-unselected instantiations**: the two xcore1000 m16n16 split
  (stages=2) `.cu` files compile but dispatch selects stages=1 for
  `seqlen_q < 32`; the xcore1500 dense 64x16 `.cu` files are excluded from
  the build (`setup.py:350-351`).

## Sources

- `doc-mcoplib-operator-manual` — pages 110 (`fused_mla_absorb_rotary_emb`),
  146 (`fused_mla_RMS_rotary_emb`), 147
  (`fused_mla_normal_kv_element_wise`).
- `repo-flashmla-readme` — C500/C600 claim, install path, FP8 rejection,
  xcore tiles, benchmark/test distinction.
- `repo-flashmla-kernel-traits` — MACA MMA atoms, xcore1000/xcore1500 tile
  tables, swizzles, 64/128 KiB shared-memory caps.
- `repo-mcflashinfer-readme` — AOT/JIT guidance and unwired tests.
- `commit-flashmla-569544b04a7b` — initial flashMLA-via-FA2 implementation and
  golden test on MACA.
- `commit-flashmla-30f7561775f7` — new 16x16 tile for small batch sizes.
- `commit-mcoplib-d63f1b4d27c5` — fused MLA absorption accuracy fix.
- `commit-mcoplib-d664aeb3731e` — second fused MLA absorption accuracy fix and
  test updates.
- `sdk-maca-3-8-2-6` — compile-time environment and C550 absence.

## 相关卡与参考

- [kernel-flash-attention](flash-attention.md)
- [kernel-paged-attention](paged-attention.md)
- [kernel-kv-cache](kv-cache.md)
- [kernel-rope](rope.md)
- [kernel-rmsnorm](rmsnorm.md)
- [kernel-mctlass-integration](mctlass-integration.md)
- [pattern-attention-merge-empty-state](../runbooks/attention-merge-empty-state.md)
- [pattern-strided-layout-misread](../runbooks/strided-layout-misread.md)
- 旧 Wiki 固定来源：`wiki/kernels/flashmla.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, attention, flash-mla, mla, decode, prefill, kv-cache, mtp, sparse-attention, xcore-1000, xcore-1500, tile-scheduling, split-k, swizzling, benchmark-suite, test。
