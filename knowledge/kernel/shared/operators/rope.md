---
type: Operator
title: Rotary Position Embedding (RoPE) on MACA
description: MACA RoPE：NeoX/interleaved 公式、4 个变体、fused/vLLM/default 入口差异与陷阱；新增 2026-12-18 C500 安装 mcoplib 0.4.13+g7419a0a 的 rotary_embedding BF16 实测链接，严格区分安装二进制与 pinned 变体。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-24'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/rope.md#L1-L383
  locator: wiki/kernels/rope.md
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
- key: commit-mcoplib-39511c53f37e
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/39511c53f37e.md#L1-L766
  locator: sources/commits/mcoplib/39511c53f37e.md
  role: reference
- key: repo-tileops-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tileops-metax/README.md#L1-L30
  locator: sources/repos/tileops-metax/README.md
  role: reference
- key: repo-mcflashinfer-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcflashinfer/README.md#L1-L99
  locator: sources/repos/mcflashinfer/README.md
  role: reference
- key: exp-c500-device-query
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L1-L117
  locator: sources/experiments/exp-c500-device-query.md
  role: evidence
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
- key: local-rope-mcoplib-fused
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_rope.cu#L1-L139
  locator: op/fused_rope.cu
  role: implementation
- key: local-rope-mcoplib-vllm
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/pos_encoding_kernels.cu#L1-L390
  locator: op/vllm/pos_encoding_kernels.cu
  role: implementation
- key: local-rope-tileops-tilelang
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/rope.py#L1-L871
  locator: src/tileops/_kernels/rope.py
  role: implementation
- key: local-rope-mcflashinfer
  snapshot: kernel-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/rope.cu#L1-L247
  locator: csrc/rope.cu
  role: implementation
- key: tuner-rotary-round
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/all/metax-c500/c500-rotary-round.md
  locator: all/metax-c500/c500-rotary-round.md
  role: reference
aliases:
- kernel-rope
- rope
- positional-encoding
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
contracts: []
variants:
- id: rope-mcoplib-fused
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/fused_rope.cu
  code_sha256: aacf00413dcf8aef86f53d299338b36899b234a8d9098fdd5b1e21d615e7ef57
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
    - qkv is [seq, qkv_num, num_head, head_dim], contiguous and updated in place
    - cos/sin are [seq, head_dim/2]; manual 002 states head_dim = 2*cos.size(1)
    - indexes is an optional int64 [seq] position map; without it, seq_id is the position
    - thread_num = num_head*head_dim/16; head_dim must make that a useful block size
  correctness:
    status: unverified
    test_sources:
    - unit_test/test_rope.py
    - unit_test/test_fused_split_gemma_rmsnorm_rope.py
    tolerance: test_rope.py is timing-only (warmup 10, rep 100) and contains no numeric assertion; no tolerance is enforced
    notes: The dedicated test is timing-only. test_fused_split_gemma_rmsnorm_rope.py targets a different fused op, so it does not establish this entry's numerics.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/fused_rope_fwd.json
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Use when the caller has a packed in-place QKV buffer and a precomputed half-width cos/sin table.
  evidence:
  - wiki
- id: rope-mcoplib-vllm
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/pos_encoding_kernels.cu
  code_sha256: 91dd824f625bb880ef54bd9e3807062d51136f783fd3379e2dc67e1b83c44d68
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
    - rotary_embedding(q, k, cos_sin_cache, positions, rotary_dim, is_neox, ...)
    - q/k have a head dimension as the last axis; cos_sin_cache is [max_position, rotary_dim]
    - positions is an integer tensor; rotary_dim is even and <= head_dim
  correctness:
    status: partial
    test_sources:
    - unit_test/test_op_rotary_embedding.py
    - unit_test/test_lmdeploy_rotary_embedding.py
    tolerance: cosine similarity >= 0.9999 (test_op_rotary_embedding.py)
    notes: Tests were read, not run. This is the vLLM-compatible entry, not the fused in-place QKV entry.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/vllm_rotary_embedding.json and benchmark/config/batched_rotary_embedding.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Choose when the caller already uses separate q/k tensors and vLLM's cos_sin_cache convention.
  evidence:
  - wiki
- id: rope-tileops-tilelang
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/rope.py
  code_sha256: 58e2ef719b5d5f8bae5daa185ca3c94968a8f5b43dad5193448fc8039aa592b0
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
    - 1D layout [S, D] or 2D layout [B, S, H, D]
    - D > 0 and D % 2 == 0; base > 0
    - neox (split-half) or interleaved (adjacent-pair) rotation
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_rope.py
    tolerance: 'workloads/numerics.py defaults: fp16 rtol=atol=1e-3, bf16 1.6e-2, fp32 1e-5'
    notes: 'Five manifest variants: RoPE, RoPELlama31, YaRN, LongRoPE, RoPENeoxPositionIds; tests not run here.'
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_rope.py (manifest workloads)
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Only entry here that covers the frequency-table schemes (YaRN, LongRoPE, Llama-3.1) as first-class manifest ops.
  evidence:
  - wiki
- id: rope-mcflashinfer
  contract: null
  repository: mcflashinfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: csrc/rope.cu
  code_sha256: 60a3ffc0404b5b27ba775fd618515c087a3a66c056adee72d74a73c2e2f16c56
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
    - apply_rope(q, k, q_rope, k_rope, indptr, ...), apply_rope_pos_ids(...), apply_rope_pos_ids_cos_sin_cache(...)
    - cos_sin_cache is [max_seq_len, rotary_dim]; q/k last dimension must be contiguous
    - llama-style or interleaved rotation selected at the host API
  correctness:
    status: unverified
    test_sources: []
    tolerance: no rope test in the McFlashInfer fork
    notes: The source file exists and is compiled by the AOT/JIT build, but no correctness test or benchmark covers it.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: none
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Only relevant inside a McFlashInfer-based stack; unverified on MACA.
  evidence:
  - wiki
claims:
- id: variant-rope-mcoplib-fused
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-rope-mcoplib-fused
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/fused_rope.cu (sha256 aacf00413dcf8aef...)
  note: rope-mcoplib-fused（contract=None）：mcoplib@39511c53f37e:op/fused_rope.cu，sha256=aacf00413dcf8aef...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16']；形状约束：qkv is [seq, qkv_num, num_head, head_dim], contiguous and updated in place；cos/sin are [seq, head_dim/2]; manual 002 states head_dim = 2*cos.size(1)；正确性=unverified（The dedicated test is timing-only. test_fused_split_gemma_rmsnorm_rope.py targets a different fused op, so it does not establish this entry's numerics.）；性能=unmeasured（不推断）；选择=experimental（Use when the caller has a packed in-place QKV buffer and a precomputed half-width cos/sin table.）。
- id: variant-rope-mcoplib-vllm
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-rope-mcoplib-vllm
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/pos_encoding_kernels.cu (sha256 91dd824f625bb880...)
  note: rope-mcoplib-vllm（contract=None）：mcoplib@39511c53f37e:op/vllm/pos_encoding_kernels.cu，sha256=91dd824f625bb880...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16', 'fp32']；形状约束：rotary_embedding(q, k, cos_sin_cache, positions, rotary_dim, is_neox, ...)；q/k have a head dimension as the last axis; cos_sin_cache is [max_position, rotary_dim]；正确性=partial（Tests were read, not run. This is the vLLM-compatible entry, not the fused in-place QKV entry.）；性能=unmeasured（不推断）；选择=supported（Choose when the caller already uses separate q/k tensors and vLLM's cos_sin_cache convention.）。
- id: variant-rope-tileops-tilelang
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-rope-tileops-tilelang
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/rope.py (sha256 58e2ef719b5d5f8b...)
  note: 'rope-tileops-tilelang（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/rope.py，sha256=58e2ef719b5d5f8b...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp16'', ''bf16'', ''fp32'']；形状约束：1D layout [S, D] or 2D layout [B, S, H, D]；D > 0 and D % 2 == 0; base > 0；正确性=partial（Five manifest variants: RoPE, RoPELlama31, YaRN, LongRoPE, RoPENeoxPositionIds; tests not run here.）；性能=unmeasured（不推断）；选择=supported（Only entry here that covers the frequency-table schemes (YaRN, LongRoPE, Llama-3.1) as first-class manifest ops.）。'
- id: variant-rope-mcflashinfer
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-rope-mcflashinfer
  locator: mcflashinfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006:csrc/rope.cu (sha256 60a3ffc0404b5b27...)
  note: rope-mcflashinfer（contract=None）：mcflashinfer@4d23f89fab84:csrc/rope.cu，sha256=60a3ffc0404b5b27...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp16', 'bf16']；形状约束：apply_rope(q, k, q_rope, k_rope, indptr, ...), apply_rope_pos_ids(...), apply_rope_pos_ids_cos_sin_cache(...)；cos_sin_cache is [max_seq_len, rotary_dim]; q/k last dimension must be contiguous；正确性=unverified（The source file exists and is compiled by the AOT/JIT build, but no correctness test or benchmark covers it.）；性能=unmeasured（不推断）；选择=experimental（Only relevant inside a McFlashInfer-based stack; unverified on MACA.）。
- id: local-variant-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - local-rope-mcoplib-fused
  - local-rope-mcoplib-vllm
  - local-rope-tileops-tilelang
  - local-rope-mcflashinfer
  - wiki
  locator: frontmatter variants + kernel-* snapshots
  note: 本地 git show 在固定 commit 校验 4/4 个变体文件存在且 code_sha256 与声明一致。此核对只证明源码文件身份，不代表硬件支持、数值正确性或性能；无 preferred。
- id: obs-rope-installed-20261218
  kind: experiment
  section: 实测观测（C500 安装二进制）
  scope:
    platforms:
    - c500
  evidence:
  - obs-c500-rmsrope
  - obs-c500-rmsrope-raw
  - obs-c500-rmsrope-repro
  locator: sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml#results[1]
  note: 2026-12-18 C500 GPU0 seed 20261218：安装 mcoplib 0.4.13+g7419a0a（op binary sha256 e645d538...1e23；短 commit 7419a0a，full SHA unknown；runtime MACA 3.10.1.11 vs wheel build 3.9.0.31 警告）调用 mcoplib.op.rotary_embedding packed NeoX BF16 3/3 配置通过 FP32 参考（atol/rtol 1e-2, cos>=0.999998, max|out-bf16(ref)|<=3.15e-9）。仅绑定该二进制/这些配置，不代表 source commit 39511c53、fused_rope/vLLM _C、其它 dtype/shape/平台或性能。
- id: rope-installed-vs-variant
  kind: doc
  section: 实测观测（C500 安装二进制）
  scope:
    platforms:
    - c500
  evidence:
  - obs-c500-rmsrope
  - wiki
  - local-rope-mcoplib-fused
  - local-rope-mcoplib-vllm
  - local-rope-tileops-tilelang
  - local-rope-mcflashinfer
  locator: sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml
  note: 安装二进制观测与 4 个 source variants 分离：新观测是 mcoplib.op.rotary_embedding（wheel 0.4.13+g7419a0a），不是 rope-mcoplib-fused（fused_rope.cu）或 rope-mcoplib-vllm（vLLM _C），不绑定 pinned 39511c53；4 变体测试只读未运行、performance unmeasured，无 preferred。
- id: rope-known-traps
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-rope-mcoplib-fused
  - local-rope-mcoplib-vllm
  locator: wiki/kernels/rope.md#L307-L325
  note: test_rope.py 仅计时无数值断言，cos/sin 宽度用 head_dim 而 manual 要求 head_dim/2；host 不校验 head_dim==2*cos.size(1)；force_bf16_attn 重解释存储而非数值 cast；fused 是 packed in-place，vLLM 是独立 q/k，入口不可互换；C600U 未见 fused manual 页但编译 xcore1600，未验证。
- id: rope-pairing-and-fma-rounding
  kind: doc
  section: 旋转配对与逐位舍入边界
  scope:
    platforms:
    - c500
  evidence:
  - tuner-rotary-round
  locator: all/metax-c500/c500-rotary-round.md#L1-L21
  note: 共享知识复核（固定 commit 47faf935）：偶数维按前半/后半对应位置配对，前半取后半的负值、后半取前半的正值；Q 与 K 分别使用原数据，不能边写边读。逐位一致时两个乘积须分别 mul_rn 舍入再 add_rn，不能只依赖编译开关。离线参考样例 [1,2,3,4] 在 cos=0、sin=1 下输出 [-3,-4,1,2]；FP32 乘加收缩反例 a=1+2^-13、b=1-2^-13 中 f(f(a*b)-1)==0 而 f(a*b-1)==-2^-26。
---
# Rotary Position Embedding (RoPE) on MACA

## 核心结论

- RoPE 约定必须区分：interleaved 旋转相邻对 (x_even,x_odd)；neox 将 head 分成两半 x1/x2 交叉旋转；频率表 cos/sin 由调用者或 Op 层预计算，kernel 不生成频率。入口间签名/布局不同，不可互换。
- 4 个变体：`rope-mcoplib-fused`（`op/fused_rope.cu`，packed in-place QKV `[seq,qkv_num,num_head,head_dim]` + 半宽 cos/sin，forward/backward，一 CTA/token，16B float4）；`rope-mcoplib-vllm`（`op/vllm/pos_encoding_kernels.cu`，vLLM `_C.rotary_embedding` 独立 q/k + cos_sin_cache）；`rope-tileops-tilelang`（1D/2D 布局、neox/interleaved、RoPE/YaRN/LongRoPE/Llama-3.1 等 manifest 频率方案）；`rope-mcflashinfer`（csrc/rope.cu，5 个 BatchQKApplyRotary*，无测试）。
- 已知陷阱：`test_rope.py` 只计时无数值断言，且 cos/sin 宽度用 head_dim 而 manual 要求 head_dim/2；host 不校验 `head_dim==2*cos.size(1)`；`force_bf16_attn=True` 将 fp16 存储重解释为 bf16 而非数值 cast；C600U 不在 fused manual 页但 build 编译 xcore1600，未验证。
- 2026-12-18 本地 C500 实测（安装二进制）：`mcoplib.op.rotary_embedding(packed_qkv, accum_q_lens, accum_q_lens, cache_lens, cos, sin, q_head_num, kv_head_num, rope_offset)` 在 BF16 packed NeoX 3/3 配置（q=4/kv=2/head_dim=128/rope_dim=128/batch=2/cache_len=16/q_len=4；q=8/kv=4/head_dim=128/rope_dim=128/cache_len=32/q_len=1；q=4/kv=2/head_dim=128/rope_dim=64/cache_len=16/q_len=3）通过 FP32 参考（atol/rtol 1e-2、cos>=0.999998，max|out-bf16(ref)| <= 3.15e-9）。该观测绑定安装 mcoplib 0.4.13+g7419a0a（短 commit 7419a0a，完整 SHA 未知；op binary sha256 e645d538...），既不是 variant `rope-mcoplib-fused`（op/fused_rope.cu）也不是 `rope-mcoplib-vllm`（vLLM _C），也不绑定 source_commit 39511c53。
- 高频贴：C550 family-inherited 无测试；C600U 未验证；所有变体 performance unmeasured，无 preferred。

## 适用条件与反例

- 不要把 2026-12-18 观测映射到 `rope-mcoplib-fused` 或 `rope-mcoplib-vllm`：它调用的是安装二进制 `mcoplib.op.rotary_embedding`（packed QKV + accum_q_lens/cache_lens），不是 fused_rope.cu，也不是 vLLM `_C.rotary_embedding(q,k,cos_sin_cache,...)`；也不绑定 pinned 39511c53。
- 使用 `rope-mcoplib-fused` 时必须保证 packed in-place QKV 布局、cos/sin 精确 half width= head_dim/2、int64 indexes；不要依赖 test_rope.py 计时脚本作正确性证据，也不要使用 force_bf16_attn 作为数值转换。
- `rope-mcoplib-vllm` 用于分离 q/k + vLLM cos_sin_cache；TileOPs 才提供 YaRN/LongRoPE/Llama-3.1 等频率方案；McFlashInfer 仅适合其 AOT 栈且无测试。
- 安装二进制观测只覆盖 3 个 BF16 packed NeoX 配置与指定 shape；未覆盖 fp16/fp32、interleaved、非连续输入、fused_rope、SGLang/KV cache/MTP、C550/C600U 或性能。

## 旋转配对与逐位舍入边界

- 偶数维旋转按前半/后半对应位置配对：前半取后半的负值，后半取前半的正值；Q 与 K 分别使用原数据，不能边写边读。
- 要求逐位一致时，两个乘积分别以 `mul_rn` 舍入后再用 `add_rn`，不能只依赖编译开关。FP32 乘加收缩反例：`a=1+2^-13`、`b=1-2^-13` 时 `f(f(a*b)-1)==0`，而 `f(a*b-1)==-2^-26`。
- 离线参考样例：输入 `[1,2,3,4]`、余弦 0、正弦 1 时输出 `[-3,-4,1,2]`（来源：`all/metax-c500/c500-rotary-round.md`）。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 本地 git show 核对 mcoplib 39511c53（op/fused_rope.cu、op/vllm/pos_encoding_kernels.cu）、TileOPs 91622187（rope.py）、McFlashInfer 4d23f89f（csrc/rope.cu）4 个变体文件存在且 sha256 一致；测试未运行。
- 2026-12-18 观测 `sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml`（complete）与 raw-output/repro：C500 GPU0、seed 20261218、runtime MACA 3.10.1.11 vs wheel build 3.9.0.31 警告、mcoplib 0.4.13+g7419a0a；RoPE 3/3 packed NeoX BF16 配置通过。
- 旧 Wiki `wiki/kernels/rope.md` 与 `sources/docs/mcoplib-operator-manual.md` 记录公式/入口/测试陷阱（2026-11-30）；本仓未重跑旧测试。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/rope.md#L1-L383)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：新增观测仅覆盖安装 mcoplib 0.4.13+g7419a0a 的 `rotary_embedding` 3 个 BF16 packed NeoX 配置；不覆盖 fused_rope.cu、vLLM _C、interleaved、fp16/fp32、其它 shape、SGLang/KV cache/MTP、C550/C600U 或性能；wheel 仅报短 commit 7419a0a，完整 source SHA 未知，不能绑定 pinned variant `39511c53`；test_rope.py 无数值断言且 cos/sin 宽度与 manual 不一致，host 不校验 `head_dim==2*cos.size(1)`。

## 实测观测（C500 安装二进制）

2026-12-18 在单卡 MetaX C500（GPU 0，seed 20261218）上对**安装二进制** `mcoplib 0.4.13+g7419a0a`（wheel build short commit `7419a0a`，完整 40-hex source SHA 未知；op binary sha256 `e645d538...1e23`；运行环境 MACA 3.10.1.11，出现与 wheel build MACA 3.9.0.31 的兼容性警告）执行：

- 调用：`mcoplib.op.rotary_embedding(packed_qkv, accum_q_lens, accum_q_lens, cache_lens, cos, sin, q_head_num, kv_head_num, rope_offset)`，BF16 packed NeoX 3 个配置（q/kv 4/2、head_dim 128、rope_dim 128/64、batch 2、cache_len 16/32、q_len 4/1/3）。
- 结果：3/3 通过 FP32 参考（atol=rtol=1e-2，cos>=0.999998；`max|out - bf16(ref)| <= 3.15e-9`）。
- 证据：[obs-c500-mcoplib-rmsnorm-rope-20261218](../../../../sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml)、[raw-output.txt](../../../../sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/raw-output.txt)、[repro.py](../../../../sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/repro.py)。


**安装二进制与变体源码分离：** 上述调用是安装 wheel 的 `mcoplib.op.rotary_embedding` 入口，**不是** `rope-mcoplib-fused`（`op/fused_rope.cu`），也**不是** `rope-mcoplib-vllm`（vLLM `_C.rotary_embedding(q,k,cos_sin_cache,...)`），也不绑定 pinned `source_commit 39511c53` 或 TileOPs/McFlashInfer 变体；未覆盖 interleaved、fp16/fp32、非连续输入、其它 shape、SGLang/KV cache/MTP、C550/C600U 或性能。

## 详细技术参考（固定旧 Wiki 快照）

## Operator Contract

RoPE rotates each query/key vector by a position-dependent angle. For a pair
`(x_even, x_odd)` and a frequency `theta`:

```text
interleaved: y_even = x_even*cos(theta) - x_odd*sin(theta)
             y_odd  = x_odd *cos(theta) + x_even*sin(theta)

neox:        split x into halves x1, x2
             y1 = x1*cos(theta) - x2*sin(theta)
             y2 = x2*cos(theta) + x1*sin(theta)
```

The `neox` convention rotates the two halves of a head against each other;
`interleaved` rotates adjacent pairs. The frequency table (`cos`, `sin`) is
computed by the caller or by the Op layer, not by the kernel.

| Entry | Signature | Shapes | Dtypes |
|---|---|---|---|
| `mcoplib.op.fused_rope_fwd` | `(qkv, cos, sin, indexes=None, force_bf16_attn=False) -> qkv` | `qkv [seq, qkv_num, num_head, head_dim]`; `cos/sin [seq, head_dim/2]`; `indexes` int64 `[seq]` | fp16, bf16 |
| `mcoplib.op.fused_rope_bwd` | same arguments | same in-place layout | fp16, bf16 |
| vLLM `_C.rotary_embedding` | `(q, k, cos_sin_cache, positions, rotary_dim, is_neox, ...)` | separate q/k `[..., head_dim]`; cache `[max_pos, rotary_dim]` | fp16, bf16, fp32 |
| TileOPs `RoPEFwdOp` | `x [S,D]` or `[B,S,H,D]` | `D % 2 == 0`, `base > 0` | fp16, bf16, fp32 |
| McFlashInfer `apply_rope*` | q/k tensors + indptr or positions + cache | q/k `[tokens, heads, head_dim]` | fp16, bf16 |

The fused mcoplib entry is **in-place**: the input `qkv` buffer is both source
and destination, and the function returns the same tensor. The manual's
`fused_rope_fwd` page (002) and `fused_rope_bwd` page (003) document
`qkv [seq, qkv_num, num_head, head_dim]`, `cos/sin [seq, head_dim/2]`, and
`head_dim = 2*cos.size(1)`. The Q, K, and V regions are packed along
`qkv_num`; the kernel rotates the Q and K regions and leaves V untouched. For
`force_bf16_attn=True` with fp16 input, the file reinterprets the storage as
bf16 and returns a bf16 view rather than performing a numeric cast.

## Implementations (cross-repo)

- **mcoplib fused RoPE** (`op/fused_rope.cu` + `kernel/fused_rope_kernel.h`):
  the default-op forward and backward, one CTA per token, 16-byte vector loads,
  in-place QKV. `USE_MACA` selects the `mcStream_t` handle. The same file
  returns bf16-through-fp16-storage when `force_bf16_attn` is set.
- **mcoplib default `rotary_embedding`** (`op/rotary_embedding.cu`): decode,
  NeoX fallback, and prefill kernels; a separate prefill/decode API from the
  fused entry. `op/rope_train.cu` provides `rotary_pos_emb_forward/backward`
  for training.
- **mcoplib vLLM `_C`** (`op/vllm/pos_encoding_kernels.cu`):
  `rotary_embedding` and `batched_rotary_embedding`, generic vLLM ports; the
  vLLM `test_op_rotary_embedding.py` exercises this entry.
- **mcoplib SGLang** (`op/sglang/csrc/elementwise/rope.cu`,
  `pos_enc.cu`, `fused_rotary_emb.cu`): `apply_rope_pos_ids_cos_sin_cache` and
  fused variants; manual page 109. There are also DeepSeek-V4 fused
  norm+RoPE+KV-insert kernels (`op/fused_deepseekv4_qkv_rms_norm_rope.cu`,
  `op/vllm/fused_deepseek_v4_qnorm_rope_kv_insert_kernel.cu`) and an indexer
  norm+RoPE kernel (`op/indexer_norm_rope.cu`).
- **TileOPs-Metax** (`src/tileops/_kernels/rope.py`): one kernel core with
  neox/interleaved rotation, 1D/2D layouts, and five frequency schemes wired in
  the Op layer (`rope.yaml`).
- **McFlashInfer** (`csrc/rope.cu` + `include/flashinfer/pos_enc.cuh`): five
  `BatchQKApplyRotary*` kernel variants and host `apply_rope`,
  `apply_rope_pos_ids`, `apply_rope_pos_ids_cos_sin_cache`.

## Variants

| Variant | Repository | Commit | Path | Correctness | Selection |
|---|---|---|---|---|---|
| `rope-mcoplib-fused` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/fused_rope.cu` | partial | supported |
| `rope-mcoplib-vllm` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/pos_encoding_kernels.cu` | partial | supported |
| `rope-tileops-tilelang` | tileops-metax | `916221870e092fff9c2219ef7d15f2e52299e141` | `src/tileops/_kernels/rope.py` | partial | supported |
| `rope-mcflashinfer` | mcflashinfer | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `csrc/rope.cu` | unverified | experimental |

Commit URLs:
`https://github.com/MetaX-MACA/mcoplib/commit/39511c53f37e309128284b5fd0097cbe3ee721de`,
`https://github.com/MetaX-MACA/TileOPs-Metax/commit/916221870e092fff9c2219ef7d15f2e52299e141`,
`https://github.com/MetaX-MACA/McFlashInfer/commit/4d23f89fab846c48f40dc096a90fcb2b3ea3e006`.

## MACA Implementation

The fused host function (`op/fused_rope.cu:12`) derives
`head_dim_half = cos.size(1)` and launches `dim3(seq)` blocks with
`num_head*head_dim/16` threads. Each thread owns 8 elements of one head, loads
`cos`, `sin`, Q, and K with `float4` accesses, rotates in fp32 registers, and
writes back to the same buffer. The device kernel is in
`kernel/fused_rope_kernel.h`:

```cuda
// kernel/fused_rope_kernel.h @ 39511c53
int seq_id = blockIdx.x;
int thread_per_head = blockDim.x / num_head;      // head_dim / 16
int num_head_id = threadIdx.x / thread_per_head;
int head_dim_id = threadIdx.x % thread_per_head * 8;
int q_index = seq_id * qkv_num * num_head * head_dim
            + num_head_id * head_dim + head_dim_id;
int k_index = q_index + num_head * head_dim;
int seq_index = indexes == nullptr ? seq_id : indexes[seq_id];
int sin_cos_index = seq_index * head_dim_half + head_dim_id;
*(float4*)(&cos_value[0]) = *(float4*)(&cos[sin_cos_index]);
*(float4*)(&sin_value[0]) = *(float4*)(&sin[sin_cos_index]);
```

The launch has no `__MACA_ARCH__` branch; the same xcore1000/xcore1008/xcore1500/
xcore1600 images compile it. The vLLM entry is a generic vLLM port compiled by
cucc. The TileOPs entry is TileLang: the kernel body receives precomputed
cos/sin, and the Op layer selects the frequency scheme and neox/interleaved
pairing.

```python
from mcoplib.op import fused_rope_fwd, fused_rope_bwd

# qkv is updated in place; cos/sin are half-width per manual 002
qkv = torch.randn(4096, 3, 64, 128, dtype=torch.bfloat16, device="cuda")
cos = torch.randn(4096, 64, dtype=torch.bfloat16, device="cuda")
sin = torch.randn(4096, 64, dtype=torch.bfloat16, device="cuda")
fused_rope_fwd(qkv, cos, sin, None, False)
# backward applies the inverse rotation to the same buffer
fused_rope_bwd(qkv, cos, sin, None, False)
```

## Optimization Techniques

- **One CTA per token**: the fused kernel maps `blockIdx.x` to the sequence
  position, so each token's Q/K/V heads are handled without inter-block
  synchronization.
- **16-byte vector access**: cos, sin, Q, and K are read with `float4` loads;
  each thread holds 8 values per head and rotates in fp32.
- **In-place update**: no separate output allocation; the QKV buffer is read
  and written once.
- **Position indirection**: `indexes` is an optional int64 map, allowing
  paged/varlen position ids without recomputing the table.
- **Fusion with normalization and KV cache**: production DeepSeek paths use
  `fused_rms_norm_rope`, `fused_rmsnorm_rope_quant_reshape_and_cache`, and the
  DeepSeek-V4 qnorm+RoPE+insert kernels to avoid separate passes.
- **TileLang scheme specialization**: TileOPs keeps the rotation core shared
  and specializes the frequency table in the Op layer.

## Hardware Applicability

**C500.** Manual pages 002/003 list C500/C550/C588/C600. The fused file has no
C500-specific branch, but it is compiled for xcore1000/xcore1008 in the mcoplib
CMake. The C500 device query reports a 64-thread wave and 64 KiB shared
memory; the fused kernel does not use shared memory.

**C550.** Source-reported only: the manual lists C550, and no C550 host was
available. There is no file-local C550 branch.

**C600/C600U.** Manual 002/003 list C588/C600 but not C600U. The build also
compiles xcore1600. No fused-RoPE-specific C600U kernel was found; treat C600U
as unverified for this entry. The separate DeepSeek-V4 and qknorm+RoPE kernels
have their own C600-U/MACA handling.

## Correctness

- `unit_test/test_rope.py` is a timing script: it builds random `qkv`, `cos`,
  and `sin`, calls forward and backward, and prints mean times. It has **no
  numeric assertion**, so it cannot establish correctness.
- `unit_test/test_op_rotary_embedding.py` checks the default
  `rotary_embedding` entry with cosine similarity `>= 0.9999`, including
  prefill and decode cases.
- `unit_test/test_rope_train.py`, `test_deepseek_qk_rope.py`,
  `test_dsv4_norm_rope.py`, `test_fused_split_gemma_rmsnorm_rope.py`, and
  `test_fused_mla_absorb_rope.py` cover the specialized RoPE/fusion variants.
- TileOPs `tests/ops/test_rope.py` uses the manifest workload rows and the
  shared dtype tolerance table.
- McFlashInfer has no RoPE test in this snapshot.

Boundary conditions worth testing explicitly: `head_dim` even; `cos/sin` width
exactly `head_dim/2`; `indexes` int64 and in range; `seq == 0`; fp16 with
`force_bf16_attn`; and `qkv_num` values other than 3.

## Performance

No benchmark was run. Available inputs:

- `benchmark/config/fused_rope_fwd.json` for the fused entry.
- `benchmark/config/rotary_embedding.json`, `vllm_rotary_embedding.json`,
  `batched_rotary_embedding.json`, `apply_rope_pos_ids_cos_sin_cache.json`,
  and several DeepSeek-V4 fused norm+RoPE configs.
- The benchmark harness verifies a golden with a cosine gate before timing;
  the fused RoPE entry has no dedicated numeric unit test, so the harness
  verification is the stronger check when it is run.

The repository contains no stored latency or bandwidth results for RoPE. Do
not infer performance from the CV or GEMM numbers in the optimization guides.

## Variant Selection

1. **Packed in-place QKV, prefill/decode with a half-width cos/sin table**:
   `rope-mcoplib-fused`. This is the manual 002/003 contract.
2. **Separate q/k tensors and vLLM `cos_sin_cache`**: `rope-mcoplib-vllm`.
3. **Frequency schemes (YaRN, LongRoPE, Llama-3.1) or 1D/2D layout selection**:
   `rope-tileops-tilelang`.
4. **A McFlashInfer AOT stack that already calls its rope API**:
   `rope-mcflashinfer`, but treat it as unverified.

No global winner is claimed: the entries have different signatures, layouts,
and test coverage.

## Known Issues

- **The fused RoPE test does not assert numerics.** `test_rope.py` only times
  the calls; a passing run is not a correctness signal.
- **Test tensor widths differ from the manual.** `test_rope.py` allocates
  `cos/sin` with width `head_dim` rather than `head_dim/2`; the kernel only
  reads the first `head_dim/2` values, so the test passes but does not exercise
  the documented width boundary.
- **The host does not validate `head_dim == 2*cos.size(1)`.** A mismatched
  table can produce out-of-range reads; callers must enforce the contract.
- **`force_bf16_attn` reinterprets storage.** It views fp16 data as bf16 rather
  than converting values. Confirm that this matches the producer's encoding.
- **Many RoPE surfaces**: `fused_rope`, `rotary_embedding`, `rope_train`,
  SGLang `apply_rope_pos_ids_cos_sin_cache`, DeepSeek-V4 fused norm+RoPE, and
  MLA absorption RoPE. They are not interchangeable APIs.
- **C600U is not in the fused-RoPE manual page**, even though the build
  compiles xcore1600. C600U support is unverified for this entry.
- **No benchmark result** is stored in the repository for RoPE.

## Sources

- `doc-mcoplib-operator-manual` — pages 002 (`fused_rope_fwd`), 003
  (`fused_rope_bwd`), 022/023 (`rotary_pos_emb_forward/backward`), 053
  (`batched_rotary_embedding`), 109
  (`apply_rope_pos_ids_cos_sin_cache`).
- `repo-mcoplib-readme` — pinned repository context.
- `commit-mcoplib-39511c53f37e` — snapshot head for all code paths and SHA256.
- `repo-tileops-readme` — TileOPs manifest/worker model and MACA status.
- `repo-mcflashinfer-readme` — AOT/JIT build guidance and test-wiring caveat.
- `exp-c500-device-query` — C500 runtime properties.

## 相关卡与参考

- [kernel-rmsnorm](rmsnorm.md)
- [kernel-flash-attention](flash-attention.md)
- [kernel-flashmla](flashmla.md)
- [kernel-kv-cache](kv-cache.md)
- 旧 Wiki 固定来源：`wiki/kernels/rope.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, rope, positional-encoding, attention, in-place-update, vectorized-loads, operator-manual, benchmark-suite, test。
