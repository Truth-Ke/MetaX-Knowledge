---
type: Operator
title: Sampling and top-k selection on MACA
description: MACA 采样与 top-k 选择：5 个 mcoplib/McFlashInfer/TileOPs 变体、gumbel/persistent-topk/sampler 契约；新增 2026-12-18 C500 安装 SGLang 的 SamplingParams CPU 与 renorm op 实测链接，分离安装二进制与源码变体。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/sampling.md#L1-L432
  locator: wiki/kernels/sampling.md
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
- key: obs-c500-sampling
  observation: obs-c500-sglang-sampling-20261218
  resource: sources/observations/obs-c500-sglang-sampling-20261218.yaml
  locator: sources/observations/obs-c500-sglang-sampling-20261218.yaml
  role: evidence
- key: obs-c500-sampling-raw
  resource: sources/evidence/c500-sglang-sampling-20261218/raw-output.txt
  locator: sources/evidence/c500-sglang-sampling-20261218/raw-output.txt
  role: evidence
- key: obs-c500-sampling-repro-cpu
  resource: sources/evidence/c500-sglang-sampling-20261218/repro_sampling_params_cpu.py
  locator: sources/evidence/c500-sglang-sampling-20261218/repro_sampling_params_cpu.py
  role: evidence
- key: obs-c500-sampling-repro-device
  resource: sources/evidence/c500-sglang-sampling-20261218/repro_sampling_op_device.py
  locator: sources/evidence/c500-sglang-sampling-20261218/repro_sampling_op_device.py
  role: evidence
- key: local-sampling-mcoplib-gumbel
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_gumbel_sample.py#L1-L480
  locator: mcoplib/triton_gumbel_sample.py
  role: implementation
- key: local-sampling-mcoplib-persistent-topk
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/topk.cu#L1-L369
  locator: op/vllm/topk.cu
  role: implementation
- key: local-sampling-mcoplib-sampler
  snapshot: kernel-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/sampler.cu#L1-L3967
  locator: op/vllm/sampler.cu
  role: implementation
- key: local-sampling-mcflashinfer
  snapshot: kernel-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/sampling.cu#L1-L185
  locator: csrc/sampling.cu
  role: implementation
- key: local-sampling-tileops
  snapshot: kernel-tileops-91622187
  resource: https://github.com/MetaX-MACA/TileOps-Metax/blob/916221870e092fff9c2219ef7d15f2e52299e141/src/tileops/_kernels/sampling/sampling_from_probs.py#L1-L396
  locator: src/tileops/_kernels/sampling/sampling_from_probs.py
  role: implementation
aliases:
- kernel-sampling
- sampling
- topp
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
contracts: []
variants:
- id: sampling-mcoplib-gumbel
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: mcoplib/triton_gumbel_sample.py
  code_sha256: 4b5368bda01a6de90059cf9c099856ceebdc5bbb9ed1a4588c0d027dbca49b1e
  backend: maca
  language: triton
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp32
    - bf16
    shape_constraints:
    - logits [num_tokens, vocab_size]; expanded_idx_mapping [num_tokens]
    - temperature/seed [max_num_reqs]; pos [num_tokens]; optional logits_cache [reqs, cols, vocab]
    - apply_temperature, is_drafting, use_fp64, all_greedy flags; all_greedy requires every request temperature 0
  correctness:
    status: partial
    test_sources:
    - unit_test/test_triton_gumbel_sample.py
    tolerance: bitwise determinism across repeats; fp64 reference path and abnormal-input cases in the test
    notes: Test read, not run. Triton kernel, not a C++ MACA kernel.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: no dedicated config; the test includes timing helpers
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Use for Gumbel-max categorical sampling, including speculative drafting and cached logits.
  evidence:
  - wiki
- id: sampling-mcoplib-persistent-topk
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/topk.cu
  code_sha256: b68ea37d42510d6d7d3064dced13328b8e8b6044df56b73d11e9ba04e3e78f81
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp32
    - int32
    shape_constraints:
    - logits [rows, cols] float32; lengths int32 1D or 2D; output [rows, topk] int32
    - logits/workspace on device; workspace uint8; topk template-dispatched
    - long sequences may take the sampled_topk path; otherwise the persistent filtered-topk path
  correctness:
    status: partial
    test_sources:
    - unit_test/test_persistent_topk.py
    - unit_test/test_topk.py
    - unit_test/test_large_context_topk.py
    tolerance: top-k index equality against the reference in the tests
    notes: Tests read, not run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/persistent_topk.json, fast_topk.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Float32 logits only; occupancy-tuned persistent grid.
  evidence:
  - wiki
- id: sampling-mcoplib-sampler
  contract: null
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/vllm/sampler.cu
  code_sha256: c313005c3062de1036b256ce35c96ee5cfe072e2f084db68df80ec777265b0fe
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp32
    - bf16
    - int32
    shape_constraints:
    - apply_repetition_penalties_(logits, prompt_mask, output_mask, repetition_penalties)
    - top_k_per_row_decode/prefill over logits [rows, cols] with row ends and next_n
    - indices int32; ties handled by the kernel's stable ordering
  correctness:
    status: partial
    test_sources:
    - unit_test/test_top_k_per_row.py
    - unit_test/test_top_k_per_row_prefill_decode.py
    tolerance: exact index equality (rtol=0, atol=0); tie and repeatability checks in test_top_k_per_row.py
    notes: Tests read, not run. No dedicated apply_repetition_penalties test was found.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmark/config/apply_repetition_penalties.json, top_k_per_row_decode.json
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Use for repetition penalties and row-wise top-k in the vLLM sampler.
  evidence:
  - wiki
- id: sampling-mcflashinfer
  contract: null
  repository: mcflashinfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: csrc/sampling.cu
  code_sha256: c977eebc95b200f3e6d23b3030fbafa4fccc34b6d3c7e52a66d83565cdc44b68
  backend: maca
  language: cuda-cpp
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp32
    shape_constraints:
    - probs [batch, vocab] float32; uniform_samples [batch]; samples int32 [batch]
    - top-k, top-p, min-p, top-k+top-p, renorm, top-k mask, chain speculative sampling
    - vocab up to 128000 in tests; batch {1,7,333}
  correctness:
    status: partial
    test_sources:
    - src/test_sampling.cu
    tolerance: exact sampled-token equality for deterministic cases; statistical high-probability membership otherwise
    notes: GoogleTest source is not wired into a CMake target.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: src/bench_sampling.cu (nvbench, source-only)
  selection:
    status: experimental
    preferred_for: []
    supersedes: []
    notes: Only for a McFlashInfer AOT stack; tests are source-only.
  evidence:
  - wiki
- id: sampling-tileops
  contract: null
  repository: tileops-metax
  source_commit: 916221870e092fff9c2219ef7d15f2e52299e141
  code_path: src/tileops/_kernels/sampling/sampling_from_probs.py
  code_sha256: f7a396e036ef00fb8100abf80c76d5b77dc309d72e9c616bdef37728b4b4c06a
  backend: hybrid
  language: tilelang
  applicability:
    chips:
    - c500
    - c550
    dtypes:
    - fp32
    shape_constraints:
    - 'SamplingFromProbsFwdOp: probs [B,V] float32, seed int64 [1], offset int64 [1], samples int32 [B]'
    - each row finite, non-negative, positive total; zero-weight token is never drawn
    - MACA disables row splitting (parts=1); vec width from dtype; Philox RNG
  correctness:
    status: partial
    test_sources:
    - tests/ops/test_sampling.py
    tolerance: workloads/numerics.py defaults for floating outputs; indices compared exactly
    notes: Manifest SamplingFromProbsFwdOp at sampling.yaml:122; tests read, not run.
  performance:
    status: unmeasured
    claims: []
    benchmark_source: benchmarks/ops/bench_sampling_from_probs.py
  selection:
    status: supported
    preferred_for: []
    supersedes: []
    notes: Spec-driven TileLang alternative; MACA row-split is disabled by design.
  evidence:
  - wiki
claims:
- id: variant-sampling-mcoplib-gumbel
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-sampling-mcoplib-gumbel
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:mcoplib/triton_gumbel_sample.py (sha256 4b5368bda01a6de9...)
  note: sampling-mcoplib-gumbel（contract=None）：mcoplib@39511c53f37e:mcoplib/triton_gumbel_sample.py，sha256=4b5368bda01a6de9...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp32', 'bf16']；形状约束：logits [num_tokens, vocab_size]; expanded_idx_mapping [num_tokens]；temperature/seed [max_num_reqs]; pos [num_tokens]; optional logits_cache [reqs, cols, vocab]；正确性=partial（Test read, not run. Triton kernel, not a C++ MACA kernel.）；性能=unmeasured（不推断）；选择=supported（Use for Gumbel-max categorical sampling, including speculative drafting and cached logits.）。
- id: variant-sampling-mcoplib-persistent-topk
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-sampling-mcoplib-persistent-topk
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/topk.cu (sha256 b68ea37d42510d6d...)
  note: sampling-mcoplib-persistent-topk（contract=None）：mcoplib@39511c53f37e:op/vllm/topk.cu，sha256=b68ea37d42510d6d...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp32', 'int32']；形状约束：logits [rows, cols] float32; lengths int32 1D or 2D; output [rows, topk] int32；logits/workspace on device; workspace uint8; topk template-dispatched；正确性=partial（Tests read, not run.）；性能=unmeasured（不推断）；选择=supported（Float32 logits only; occupancy-tuned persistent grid.）。
- id: variant-sampling-mcoplib-sampler
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-sampling-mcoplib-sampler
  locator: mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de:op/vllm/sampler.cu (sha256 c313005c3062de10...)
  note: sampling-mcoplib-sampler（contract=None）：mcoplib@39511c53f37e:op/vllm/sampler.cu，sha256=c313005c3062de10...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp32', 'bf16', 'int32']；形状约束：apply_repetition_penalties_(logits, prompt_mask, output_mask, repetition_penalties)；top_k_per_row_decode/prefill over logits [rows, cols] with row ends and next_n；正确性=partial（Tests read, not run. No dedicated apply_repetition_penalties test was found.）；性能=unmeasured（不推断）；选择=supported（Use for repetition penalties and row-wise top-k in the vLLM sampler.）。
- id: variant-sampling-mcflashinfer
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-sampling-mcflashinfer
  locator: mcflashinfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006:csrc/sampling.cu (sha256 c977eebc95b200f3...)
  note: sampling-mcflashinfer（contract=None）：mcflashinfer@4d23f89fab84:csrc/sampling.cu，sha256=c977eebc95b200f3...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=['c500', 'c550'] dtypes=['fp32']；形状约束：probs [batch, vocab] float32; uniform_samples [batch]; samples int32 [batch]；top-k, top-p, min-p, top-k+top-p, renorm, top-k mask, chain speculative sampling；正确性=partial（GoogleTest source is not wired into a CMake target.）；性能=unmeasured（不推断）；选择=experimental（Only for a McFlashInfer AOT stack; tests are source-only.）。
- id: variant-sampling-tileops
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - wiki
  - local-sampling-tileops
  locator: tileops-metax@916221870e092fff9c2219ef7d15f2e52299e141:src/tileops/_kernels/sampling/sampling_from_probs.py (sha256 f7a396e036ef00fb...)
  note: 'sampling-tileops（contract=None）：tileops-metax@916221870e09:src/tileops/_kernels/sampling/sampling_from_probs.py，sha256=f7a396e036ef00fb...。本地 git show 已核对文件存在且 code_sha256 与声明一致。 适用 chips=[''c500'', ''c550''] dtypes=[''fp32'']；形状约束：SamplingFromProbsFwdOp: probs [B,V] float32, seed int64 [1], offset int64 [1], samples int32 [B]；each row finite, non-negative, positive total; zero-weight token is never drawn；正确性=partial（Manifest SamplingFromProbsFwdOp at sampling.yaml:122; tests read, not run.）；性能=unmeasured（不推断）；选择=supported（Spec-driven TileLang alternative; MACA row-split is disabled by design.）。'
- id: local-variant-check
  kind: code
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - local-sampling-mcoplib-gumbel
  - local-sampling-mcoplib-persistent-topk
  - local-sampling-mcoplib-sampler
  - local-sampling-mcflashinfer
  - local-sampling-tileops
  - wiki
  locator: frontmatter variants + kernel-* snapshots
  note: 本地 git show 在固定 commit 校验 5/5 个变体文件存在且 code_sha256 与声明一致。此核对只证明源码文件身份，不代表硬件支持、数值正确性或性能；无 preferred。
- id: obs-sampling-params-cpu
  kind: experiment
  section: 实测观测（C500 安装二进制）
  scope:
    platforms:
    - c500
  evidence:
  - obs-c500-sampling
  - obs-c500-sampling-raw
  - obs-c500-sampling-repro-cpu
  locator: sources/observations/obs-c500-sglang-sampling-20261218.yaml#results[0]
  note: 2026-12-18 CPU/Python-only SamplingParams（安装 sglang 0.5.19+512ddff883.maca3.10.1.13，短 commit 512ddff883，full SHA unknown）37/37 行为 case 通过：greedy temp=0 归一化 temp=1.0/top_k=1（覆盖 top_k=5；temperature=5e-7（<1e-6）同样归一化为 greedy）；temperature=1e-6 非 greedy；top_k=-1 -> 1073741824；invalid top_p/limits/stop/regex 抛出记录 ValueError；stop<=32、stop_regex<=32/256 bytes；skip_tokenizer_init 规则。不覆盖 server/model/KV/其它版本/性能。
- id: obs-sampling-op-device
  kind: experiment
  section: 实测观测（C500 安装二进制）
  scope:
    platforms:
    - c500
  evidence:
  - obs-c500-sampling
  - obs-c500-sampling-raw
  - obs-c500-sampling-repro-device
  locator: sources/observations/obs-c500-sglang-sampling-20261218.yaml#results[1]
  note: 2026-12-18 cuda:0 MetaX C500 上 sglang.kernels.ops.sampling.top_p_renorm_probs/top_k_renorm_probs（sgl_kernel AOT target）float32 [3,16] seed 20261218，5/5 通过 CPU FP32 参考（atol/rtol=1e-5，zero-mask exact，row-sum err<=1.19e-7，greedy top_k=1 argmax 匹配）。属于安装 SGLang/sgl_kernel 二进制，不是 5 个 source variants；未测其它 shape/平台/性能。
- id: sampling-installed-vs-variant
  kind: doc
  section: 实测观测（C500 安装二进制）
  scope:
    platforms:
    - c500
  evidence:
  - obs-c500-sampling
  - local-sampling-mcoplib-gumbel
  - local-sampling-mcoplib-persistent-topk
  - local-sampling-mcoplib-sampler
  - local-sampling-mcflashinfer
  - local-sampling-tileops
  locator: sources/observations/obs-c500-sglang-sampling-20261218.yaml
  note: 安装 SGLang 观测与 5 个 source variants（mcoplib gumbel/persistent-topk/sampler、McFlashInfer、TileOPs）实现不同：观测的 SamplingParams 是 CPU/Python，device op 是 sgl_kernel renorm；source variants 测试只读未运行、performance unmeasured；安装包仅短 commit 512ddff883，不绑定 source pins；无 preferred。
---
# Sampling and top-k selection on MACA

## 核心结论

- 5 个变体：mcoplib gumbel（`mcoplib/triton_gumbel_sample.py`，Triton 非 C++，支持 speculative drafting/cached logits）、mcoplib persistent top-k（`op/vllm/topk.cu`，float32 logits、occupancy-tuned persistent grid）、mcoplib sampler（`op/vllm/sampler.cu`，repetition penalties/row-wise top-k，无 repetition penalty 专项测试）、McFlashInfer sampling.cu（top-k/top-p/min-p/renorm/chain speculative，GoogleTest 未接 CMake）、TileOPs sampling_from_probs（float32 probs、seed/offset、MACA 禁用 row splitting）。
- 关键输入约束：mcoplib persistent topk 只接受 float32 logits；TileOPs SamplingFromProbs 要求每行有限、非负、正总和，zero-weight token 不被抽中，MACA 通过禁用 row-split 规避；McFlashInfer 测试 vocab up to 128000、batch {1,7,333}，source-only。
- 2026-12-18 本地 C500 观测（安装 SGLang）：CPU/Python-only SamplingParams 37/37 行为 case 通过（greedy temperature=0 归一化为 temperature=1.0/top_k=1，包括覆盖 top_k=5；temperature=5e-7（<1e-6）同样归一化为 greedy，temperature=1e-6 不算 greedy；top_k=-1 -> 1073741824；invalid top_p/limits/stop/regex 抛 ValueError；stop 32 个上限、stop_regex 32 个/256 bytes、skip_tokenizer_init 规则）。这是安装 sglang 0.5.19+512ddff883.maca3.10.1.13 的 CPU/Python 行为，不是任何 source variant。
- 同一观测的设备部分：cuda:0 MetaX C500 上 sglang.kernels.ops.sampling.top_p_renorm_probs/top_k_renorm_probs（sgl_kernel AOT target）float32 [3,16]、seed 20261218，5/5 通过 CPU FP32 参考（atol/rtol 1e-5、zero-mask exact、row-sum err <=1.19e-7、greedy top_k=1 argmax 匹配）。它测试的是安装 SGLang/sgl_kernel 的二进制度 renorm op，不是 5 个 source variants；不含 server/model/KV/sampling_from_probs/min_p/repetition penalty/perf。

## 适用条件与反例

- 不要将 2026-12-18 观测归到 mcoplib/mcflashinfer/tileops source variants：实验对象是安装 sglang 0.5.19+512ddff883 的 SamplingParams（CPU/Python）与 sgl_kernel.sampling 的 renorm 设备 op；包版本仅短 commit 512ddff883（完整 40-hex 未知），结果只绑定记录的文件/二进制 SHA256 与这些输入。
- SamplingParams 归一化/校验规则（greedy temp=0 覆盖 top_k、top_k=-1、limit ranges、stop/regex 上限、skip_tokenizer_init 限制）来自该安装版本；不要外推到未测的服务器启动、model forward、KV cache、sampling_from_probs/min_p 或其它版本。
- mcoplib persistent top-k 只支持 float32 logits；TileOPs SamplingFromProbs 要求有限非负正和分布且 MACA 不 split row；McFlashInfer 测试未接线，只适合 AOT 栈。
- 所有 5 变体 correctness partial/unverified、performance unmeasured；C550/C600 无验证；无 preferred。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 本地 git show 核对 mcoplib 39511c53（triton_gumbel_sample.py、op/vllm/topk.cu、op/vllm/sampler.cu）、McFlashInfer 4d23f89f（csrc/sampling.cu）、TileOPs 91622187（sampling_from_probs.py）5 个变体文件存在且 sha256 一致；测试未运行。
- 2026-12-18 观测 `sources/observations/obs-c500-sglang-sampling-20261218.yaml`（complete，gaps=[]）与 raw-output/repro_sampling_params_cpu.py/repro_sampling_op_device.py：CPU 37/37、device 5/5，环境含 sglang 0.5.19+512ddff883.maca3.10.1.13、sglang_kernel 0.4.6.post1+maca3.10.1.13.torch2.10.0、flashinfer 0.2.6+metax3.10.1.3torch2.10、mcoplib 0.4.13+g7419a0a 导入 banner；完整 source SHA unknown。
- 旧 Wiki `wiki/kernels/sampling.md` 与 `sources/docs/mcoplib-operator-manual.md` 记录变体契约（2026-11-30）。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/sampling.md#L1-L432)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：新增观测仅覆盖安装 sglang 0.5.19+512ddff883 的 CPU SamplingParams 37 cases 与设备 renorm op 5 cases（float32 [3,16]）；不覆盖 server startup/model forward/KV cache/sampling_from_probs/min_p/repetition penalty/类别采样或性能；安装包仅短 commit 512ddff883（完整 SHA unknown），与 5 个 source variants 不是同一实现；C550/C600 未验证，5 变体 performance unmeasured。

## 实测观测（C500 安装二进制）

2026-12-18 在单卡 MetaX C500（GPU 0）上对**安装 SGLang 二进制** `0.5.19+512ddff883.maca3.10.1.13`（package short commit `512ddff883`，完整 40-hex source SHA 未知）观测两类行为：

- **CPU/Python-only SamplingParams**（不调用设备 kernel）：37/37 行为 case 通过；greedy temperature=0 归一化为 temperature=1.0/top_k=1（覆盖 top_k=5；temperature=5e-7（<1e-6）同样归一化为 greedy），temperature=1e-6 不算 greedy，top_k=-1 -> 1073741824；非法 top_p/limits/stop/regex 抛出记录 ValueError；stop<=32、stop_regex<=32/256 bytes 与 skip_tokenizer_init 规则。
- **设备 renorm op**：cuda:0 C500 上 `sglang.kernels.ops.sampling.top_p_renorm_probs` / `top_k_renorm_probs`（`sgl_kernel` AOT 0.4.6.post1+maca3.10.1.13）float32 `[3,16]`、seed 20261218，5/5 通过 CPU FP32 参考（atol/rtol=1e-5，zero-mask 精确，row-sum err<=1.19e-7，greedy top_k=1 argmax 匹配）。
- 证据：[obs-c500-sglang-sampling-20261218](../../../../sources/observations/obs-c500-sglang-sampling-20261218.yaml)、[raw-output.txt](../../../../sources/evidence/c500-sglang-sampling-20261218/raw-output.txt)、[repro_sampling_params_cpu.py](../../../../sources/evidence/c500-sglang-sampling-20261218/repro_sampling_params_cpu.py)、[repro_sampling_op_device.py](../../../../sources/evidence/c500-sglang-sampling-20261218/repro_sampling_op_device.py)。


**安装二进制与变体源码分离：** 观测对象是安装 SGLang/sgl_kernel 的 SamplingParams 与 renorm op，不是本卡 5 个 source variants（mcoplib gumbel/persistent-topk/sampler、McFlashInfer、TileOPs）；未覆盖 server 启动、model forward、KV cache、sampling_from_probs、min_p、repetition penalty、其它 shape/平台或性能。

## 详细技术参考（固定旧 Wiki 快照）

## Operator Contract

Sampling turns a row of logits/probabilities into one token id. The common
primitives are:

```text
categorical:  u ~ U(0,1); find first i with cumsum(probs[0..i]) > u
gumbel-max:   argmax(logits / temperature + Gumbel(0,1))
top-k:        keep the k largest logits, renormalize (optional)
top-p:        keep the smallest prefix whose cumulative probability >= p
min-p:        keep tokens with prob >= min_p * max_prob
penalty:      logits[token] /= penalty if token appeared in the prompt/output
```

| Entry | Inputs | Outputs | Dtypes |
|---|---|---|---|
| `mcoplib.triton_gumbel_sample.gumbel_sample` | `logits [T,V]`, `expanded_idx_mapping [T]`, `temperature [R]`, `seed [R]`, `pos [T]`, `apply_temperature`, `is_drafting`, optional `logits_cache`, `logits_cache_col`, `use_fp64`, `all_greedy` | sampled token ids | fp32/bf16 logits; int64 output |
| `persistent_topk` | `logits [rows,cols]`, `lengths`, `output [rows,topk]`, workspace | top-k ids | fp32 logits, int32 output |
| `apply_repetition_penalties_` | `logits`, `prompt_mask`, `output_mask`, `repetition_penalties` | in-place logits | fp32 |
| `top_k_per_row_decode/prefill` | `logits [rows,cols]`, row ends, `top_k`, `next_n` | int32 indices | fp32/bf16 logits |
| McFlashInfer `sampling_from_probs`, `top_k/p/min_p`, `chain_speculative_sampling` | `probs [batch,vocab]` fp32, `uniform_samples [batch]` | int32 samples, success flags | fp32 |
| TileOPs `SamplingFromProbsFwdOp` | `probs [B,V]` fp32, `seed [1]`, `offset [1]` | `samples [B]` int32 | fp32 |

This is the **thinnest evidence area** in the kernel corpus. Several entries
have only a source file and a test script; none has a stored benchmark result.

## Implementations (cross-repo)

- **mcoplib Gumbel sampling** (`mcoplib/triton_gumbel_sample.py`): a Triton
  implementation with `tl_rand32`/`tl_rand64` Philox helpers, a precompile-once
  path, a compute-bound grid, a split grid sized from a device profile, an
  `all_greedy` argmax fast path, optional fp64 accumulation, and draft-logits
  caching. It is Python/Triton, not a C++ MACA kernel.
- **mcoplib persistent top-k** (`op/vllm/topk.cu` + `persistent_topk.cuh`,
  `sampled_topk.cuh`): a persistent filtered-top-k kernel with an occupancy
  query, a workspace, and a `sampled_topk` path for long sequences. It also
  supports radix-style selection. Logits must be float32.
- **mcoplib vLLM sampler** (`op/vllm/sampler.cu`): `apply_repetition_penalties_`,
  `top_k_per_row_prefill`, and `top_k_per_row_decode`, with many specialized
  kernels (`topKPerRowPrefill`, `topKPerRowSingleBlockKernel`, `topkEmitKernel`,
  `topkRefineKernel`, `topkOverflowKernel`, one-shot/split/chunk-local/merge
  decode variants).
- **mcoplib SGLang/vLLM peers**: `op/sglang/csrc/speculative/speculative_sampling.cu`
  (`tree_speculative_sampling_target_only`), `eagle_utils.cu`, `packbit.cu`,
  and `op/vllm/candidate_blocks.cu`, `prepare_topk_scores.cu`,
  `region_topk_ids.cu`, `attention/dcp_stable_topk.cu`. These are separate
  surface areas; do not merge them into `persistent_topk`.
- **McFlashInfer** (`csrc/sampling.cu` + `include/flashinfer/sampling.cuh`):
  `SamplingFromProb`, `TopKSamplingFromProb`, `TopPSamplingFromProb`,
  `MinPSamplingFromProb`, `TopKTopPSamplingFromProb`, `TopPRenormProb`,
  `TopKMaskLogits`, `TopKRenormProb`, and `ChainSpeculativeSampling`.
- **TileOPs-Metax** (`src/tileops/_kernels/sampling/`): one seeded
  inverse-CDF draw per row, Philox RNG, `top_k_mask.py`, `top_p_mask.py`,
  `min_p_mask.py`, `top_k_top_p_mask.py`, and
  `chain_speculative_sampling.py`. The manifest family has six ops.

## Variants

| Variant | Repository | Commit | Path | Correctness | Selection |
|---|---|---|---|---|---|
| `sampling-mcoplib-gumbel` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/triton_gumbel_sample.py` | partial | supported |
| `sampling-mcoplib-persistent-topk` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/topk.cu` | partial | supported |
| `sampling-mcoplib-sampler` | mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/sampler.cu` | partial | supported |
| `sampling-mcflashinfer` | mcflashinfer | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `csrc/sampling.cu` | partial | experimental |
| `sampling-tileops` | tileops-metax | `916221870e092fff9c2219ef7d15f2e52299e141` | `src/tileops/_kernels/sampling/sampling_from_probs.py` | partial | supported |

Commit URLs:
`https://github.com/MetaX-MACA/mcoplib/commit/39511c53f37e309128284b5fd0097cbe3ee721de`,
`https://github.com/MetaX-MACA/McFlashInfer/commit/4d23f89fab846c48f40dc096a90fcb2b3ea3e006`,
`https://github.com/MetaX-MACA/TileOPs-Metax/commit/916221870e092fff9c2219ef7d15f2e52299e141`.

## MACA Implementation

The Gumbel sampler is a Triton kernel with explicit device profiling:

```python
# mcoplib/triton_gumbel_sample.py @ 39511c53
def gumbel_sample(
    logits,                    # [num_tokens, vocab_size]
    expanded_idx_mapping,      # [num_tokens]
    temperature,               # [max_num_reqs]
    seed,                      # [max_num_reqs]
    pos,                       # [num_tokens]
    apply_temperature,
    is_drafting,
    logits_cache=None,
    logits_cache_col=None,
    use_fp64=False,
    all_greedy=False,
):
    ...
    if all_greedy and logits_cache is None:
        return logits.argmax(dim=-1).view(-1)
```

The kernel chooses between a compute-bound grid
(`num_tokens x ceil(vocab/1024)`, one pass each) and a split grid sized from
`prof.num_cu * prof.programs_per_cu`. `all_greedy` is a caller-attested
property; the function does not synchronize to check temperatures.

`persistent_topk` (`op/vllm/topk.cu`) is a C++ persistent kernel. It queries
occupancy for `P::persistent_topk_kernel<TopK, VS>`, allocates a uint8
workspace, and dispatches `sampled_topk` when the sequence is long enough.
The host checks float32 logits, int32 lengths, int32 output, and 2D logits.

`op/vllm/sampler.cu` is the vLLM sampler. `apply_repetition_penalties_`
launches a grid over rows and vocab; `top_k_per_row_decode` selects among
one-shot, split, chunk-local, merge, and 2-pass row kernels based on shape and
shared memory. `top_k_per_row_prefill` has separate insertion/radix paths.
The decode tests assert exact index equality, including tie and repeatability
cases.

TileOPs' `SamplingFromProbsFwdKernel` is TileLang. It folds `vec` weights per
thread, folds a warp, and builds a segment table; the final search re-reads
only 32 vectors of the winning warp's lane. Float32 folds cover a warp's
groups, and sums above them are float64. On MACA, row splitting is disabled
(`parts = 1`), so one block owns a row.

McFlashInfer's sampling kernels are generic CUDA: `DeviceSamplingFromProb` is
shared by the plain/top-k/top-p/min-p/top-k-top-p kernels, with
scan/reduce algorithm and vector-size template parameters.

## Optimization Techniques

- **Persistent top-k**: one persistent grid and an occupancy query avoid
  per-row launch overhead and adapt to the device's resident blocks.
- **Radix / split selection**: the sampler uses radix and split-kernel paths
  for large vocabularies, with a refine pass to produce exact indices.
- **Gumbel-max**: replaces a cumulative-sum search with an argmax over
  perturbed logits; the Philox RNG makes the perturbation reproducible from
  `(seed, pos)`.
- **All-greedy fast path**: skips sampling entirely when every request has
  temperature 0 (caller-attested).
- **Cached logits**: speculative drafting can reuse a logits cache instead of
  recomputing the LM head.
- **Float64 accumulation**: optional `use_fp64` reduces draw-point drift for
  reproducibility-sensitive workloads.
- **Row-split control**: TileOPs disables row splitting on MACA (`parts=1`)
  because the device profile and shared-memory budget differ from NVIDIA.
- **Exact tie handling**: the sampler tests require stable, repeatable index
  selection; the kernels use min-index tie-breaks and deterministic radix
  passes.

## Hardware Applicability

**C500.** All five variants are compiled/run on C500 in their repositories.
The C500 device query reports 104 APs, a 64-thread wave, 2048 threads/AP, and
64 KiB shared memory. TileOPs' `get_sm_count` and `is_maca()` drive the
row-split decision; the Gumbel sampler profiles `num_cu`.

**C550.** Manual pages 050/085/179 claim C500/C550 (or wider) for the mcoplib
sampling/top-k ops. No C550 host was available and no file has a C550 branch;
source-reported only.

**C600-U.** No sampling variant has a C600-U-specific kernel or test. The
manual's chip strings for `persistent_topk` and `top_k_per_row_decode` include
C600/C600U, but there is no code or benchmark evidence.

## Correctness

| Test | Method | Tolerance |
|---|---|---|
| `test_triton_gumbel_sample.py` | repeatability, fp64 path, abnormal inputs | bitwise determinism; fp64 reference |
| `test_persistent_topk.py`, `test_topk.py`, `test_large_context_topk.py` | torch top-k | index equality |
| `test_top_k_per_row.py` | torch top-k | exact (`rtol=0, atol=0`), ties and repeatability |
| McFlashInfer `src/test_sampling.cu` | CPU reference | exact token equality or statistical membership |
| TileOPs `tests/ops/test_sampling.py` | torch categorical reference | shared dtype table; exact indices |

Boundary cases: zero-temperature (greedy), all-zero/negative/NaN probabilities,
vocab not divisible by the vector width, top-k larger than the row length,
top-p exactly at a token boundary, repeated tokens for penalties, and
speculative chain rejection at the first draft.

No test was executed on this wiki host. `correctness_status` is `partial`
because test sources exist but none was run; the page's `confidence` is
`inferred` because the evidence is thin and the performance surface is
unmeasured.

## Performance

No benchmark was run. Available inputs:

- `benchmark/config/persistent_topk.json`, `fast_topk.json`,
  `fast_topk_transform_fused.json`, `fast_topk_transform_ragged_fused.json`,
  `apply_repetition_penalties.json`, `apply_candidate_mask.json`,
  `select_candidate_blocks.json`, `top_k_per_row_decode.json`,
  `region_topk_ids.json`, `prepare_topk_scores.json`,
  `stable_topk_gathered.json`, and the speculative/sampling configs.
- McFlashInfer `src/bench_sampling.cu` (nvbench, source-only).
- TileOPs `benchmarks/ops/bench_sampling_from_probs.py` and the five mask
  benchmarks.

No stored latency, throughput, or draw-quality result exists in the
repository for these variants. Do not cite a sampling number without a shape,
vocab, dtype, chip, and statistic.

## Variant Selection

1. **Gumbel-max sampling with drafting/cached logits**:
   `sampling-mcoplib-gumbel` (Triton).
2. **Long-context top-k over float32 logits**:
   `sampling-mcoplib-persistent-topk`.
3. **Repetition penalties or row-wise top-k in a vLLM-style sampler**:
   `sampling-mcoplib-sampler`.
4. **Already on McFlashInfer AOT**: `sampling-mcflashinfer`, experimental and
   untested.
5. **Spec-driven TileLang categorical draw**: `sampling-tileops`.

No variant is preferred: none has both a passing correctness run and a
benchmark run.

## Known Issues

- **Minimal evidence overall**: no benchmark was run, and several entries have
  only one test script. This page should not be used to justify a performance
  claim.
- **The Gumbel sampler is Triton, not a C++ MACA kernel**; its device profile
  is read at runtime and its split-grid heuristic depends on that profile.
- **`all_greedy` is caller-attested**; passing it incorrectly changes the
  algorithm to argmax without a GPU-side check.
- **`persistent_topk` accepts float32 logits only**; bf16/fp16 callers must
  convert first.
- **`apply_repetition_penalties_` has no dedicated test** in the unit_test
  directory; the top-k tests cover a different entry.
- **McFlashInfer tests/benchmarks are source-only** (no CMake target), and the
  README recommends AOT over JIT.
- **TileOPs disables row splitting on MACA**; a configuration tuned for NVIDIA
  row-split behavior will not match C500.
- **Tie semantics differ by kernel**: the sampler tests demand exact,
  repeatable indices; a kernel that changes tie-breaking is a correctness
  regression even if the top-k set is the same.
- **C600U sampling support is unverified** despite manual chip strings.
- **Do not merge the `topk_softmax` MoE gate with logits top-k**: they are
  different ops with different contracts (see `kernel-moe`).

## Sources

- `doc-mcoplib-operator-manual` — pages 050
  (`apply_repetition_penalties_`), 085 (`top_k_per_row_decode`), 179
  (`persistent_topk`), 088 (`topk_softmax`, a different MoE op), 187
  (`stable_topk_gathered`).
- `repo-mcoplib-readme` — pinned repository and build context.
- `repo-mcflashinfer-readme` — AOT/JIT guidance and unwired tests.
- `repo-tileops-readme` — sampling manifest family and MACA row-split policy.
- `exp-c500-device-query` — C500 runtime properties.
- `sdk-maca-3-8-2-6` — compile-time environment and C550 absence.

## 相关卡与参考

- [kernel-moe](moe.md)
- [kernel-quantization](quantization.md)
- [kernel-flash-attention](flash-attention.md)
- [pattern-vector-access-boundary-fault](../runbooks/vector-access-boundary-fault.md)
- [technique-topk-aligned-vectorization](../optimizations/topk-aligned-vectorization.md)
- 旧 Wiki 固定来源：`wiki/kernels/sampling.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, sampling, topk, topp, reduction, scan, persistent-kernels, benchmark-suite, test。
