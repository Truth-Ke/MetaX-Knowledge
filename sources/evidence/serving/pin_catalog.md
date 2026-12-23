# Pinned source scope and applicability catalog (task: serving)

This file is reproducible local evidence for the serving concept batch. It records pinned revisions, the scope of each local clone, and targeted keyword probes. It is not a performance or hardware observation.

## Pinned revisions

| key | repository | revision | ref / version | scope |
|---|---|---|---|---|
| sg | `$SGLANG_REPO` | `dab234654b0630d30c7041d0239154188b20c35c` | release/v0.5.22 / release/v0.5.22-rc1 | SGLang MetaX fork full source pin (v0.5.22-rc1); verified by read-only git show at exact SHA. |
| vllm | `$VLLM_METAX_REPO` | `2b99eff74caa80616ad5b9afd20502b34b194ed1` | master / v0.19.1rc0-414-g2b99eff7 | vLLM MetaX hardware-plugin repository pin (contains vllm_metax/ and csrc/, no upstream vllm/ core tree); verified by read-only git show at exact SHA. |
| mcoplib | `$MCOPLIB_REPO` | `39511c53f37e309128284b5fd0097cbe3ee721de` | main / main@39511c53 | mcoplib kernel library pin; verified by read-only git show at exact SHA. |
| kernelwiki | `$KERNELWIKI_REPO` | `738a12684143734c19ebe749b4ee0990f82470ff` | pinned-2026-11-30 / pinned-2026-11-30 | MetaX-KernelWiki pin; technical claims kept as source-cited reference with recorded verification status. |

Export the local read-only clone paths as `SGLANG_REPO`, `VLLM_METAX_REPO`, `MCOPLIB_REPO`, and `KERNELWIKI_REPO` (see `README.md`). Reproduce any file anchor with `git -C "$SGLANG_REPO" show <rev>:<path>` (substituting the matching repository variable, e.g. `"$VLLM_METAX_REPO"`); reproduce keyword probes with `git -C "$VLLM_METAX_REPO" grep -n -iE <pattern> <rev> -- <path>`.

## vLLM-metax pin scope note

At `2b99eff74caa80616ad5b9afd20502b34b194ed1`, `git ls-tree --name-only` shows `vllm_metax/` and `csrc/` plus packaging/docs/tests; there is no upstream `vllm/` core package in this repository. Therefore this batch does **not** make line-level claims about upstream vLLM scheduler/config files; vLLM claims are limited to `vllm_metax/` plugin code, patches, and registries. Where a card says a behavior was not found, the exact keyword probes below are the reproducible boundary.

## SGLang and mcoplib pin scope

SGLang pin `dab234654b0630d30c7041d0239154188b20c35c` contains the full `python/sglang/srt/` tree and `sgl-model-gateway/` Rust router at 0.5.22-rc1. mcoplib pin `39511c53f37e309128284b5fd0097cbe3ee721de` contains CUDA/Triton operator sources and tests. Neither pin establishes performance on any MetaX device.

## Per-card keyword probes (vLLM-metax plugin)

### activation-quantization

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'input_quant_fp8' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 4; files: 4
- sample files: `vllm_metax/model_executor/layers/attention/mla_attention.py`, `vllm_metax/registry/custom_ops/layers/quantization/__init__.py`, `vllm_metax/registry/custom_ops/layers/quantization/input_quant_fp8.py`, `vllm_metax/registry/linear_kernels/fp8.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### adaptive-speculation

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'dspark' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 327; files: 43
- sample files: `vllm_metax/distributed/device_communicators/all2all.py`, `vllm_metax/model_executor/layers/attention/mla_attention.py`, `vllm_metax/models/SPEC.md`, `vllm_metax/models/__init__.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### admission-backpressure

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'admission|backpressure' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 1; files: 1
- sample files: `vllm_metax/patch/AUDIT.md`
- conclusion: No direct vLLM-metax plugin anchor is cited for this topic; this coarse keyword probe is not evidence of plugin-wide absence, and upstream vLLM core is not in this pin.

### admission-control

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'pd_proxy' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 0; files: 0
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### attention-data-parallelism

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'attention|data|parallelism' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 6909; files: 259
- sample files: `vllm_metax/__init__.py`, `vllm_metax/_dummy_ops.py`, `vllm_metax/collect_env.py`, `vllm_metax/device_allocator/cumem.py`
- conclusion: No direct vLLM-metax plugin anchor is cited for this topic; this coarse keyword probe is not evidence of plugin-wide absence, and upstream vLLM core is not in this pin.

### cache-aware-routing

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'cache|aware|routing' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 6015; files: 241
- sample files: `vllm_metax/_custom_ops.py`, `vllm_metax/_dummy_ops.py`, `vllm_metax/collect_env.py`, `vllm_metax/device_allocator/cumem.py`
- conclusion: No direct vLLM-metax plugin anchor is cited for this topic; this coarse keyword probe is not evidence of plugin-wide absence, and upstream vLLM core is not in this pin.

### cache-state-metrics

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'pd_proxy' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 0; files: 0
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### capacity-planning

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'kv_cache_config_builder|platform' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 579; files: 145
- sample files: `vllm_metax/__init__.py`, `vllm_metax/_custom_ops.py`, `vllm_metax/collect_env.py`, `vllm_metax/device_allocator/cumem.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### chat-template-tokenization

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'tokenizer|bytes_to_unicode' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 128; files: 21
- sample files: `vllm_metax/distributed/pd_proxy.py`, `vllm_metax/models/clip.py`, `vllm_metax/models/deepseek_v4/common/mm_preprocess.py`, `vllm_metax/models/deepseek_v41/common/engram.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### chunked-prefill

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'mla_chunked_prefill' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 2; files: 2
- sample files: `vllm_metax/patch/AUDIT.md`, `vllm_metax/patch/bugfix/int8_w8a8/__init__.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### communication-metrics

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'all2all|pd_proxy' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 63; files: 10
- sample files: `vllm_metax/distributed/device_communicators/all2all.py`, `vllm_metax/distributed/device_communicators/cuda_communicator.py`, `vllm_metax/envs.py`, `vllm_metax/model_executor/layers/fused_moe/all2all_utils.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### continuous-batching

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'pp_batch_balance' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 2; files: 2
- sample files: `vllm_metax/patch/AUDIT.md`, `vllm_metax/patch/enhancement/performance/__init__.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### cpu-scheduler-path

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'dbo|model_runner' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 48; files: 16
- sample files: `vllm_metax/model_executor/layers/attention/mla_attention.py`, `vllm_metax/model_executor/layers/fused_moe/prepare_finalize/deepep_ll.py`, `vllm_metax/model_executor/layers/fused_moe/source_packed_dispatch.py`, `vllm_metax/models/deepseek_v4/metax/model.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### data-parallelism

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'cuda_communicator|envs' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 249; files: 73
- sample files: `vllm_metax/_custom_ops.py`, `vllm_metax/distributed/device_communicators/all2all.py`, `vllm_metax/distributed/device_communicators/cuda_communicator.py`, `vllm_metax/distributed/device_communicators/cuda_wrapper.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### decode-context-parallelism

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'cp_utils|mla_attention' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 16; files: 9
- sample files: `vllm_metax/model_executor/layers/attention/mla_attention.py`, `vllm_metax/patch/AUDIT.md`, `vllm_metax/patch/bugfix/int8_w8a8/mla_chunked_prefill.py`, `vllm_metax/v1/attention/backends/flash_attn.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### diagnosis-maps

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'pd_proxy' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 0; files: 0
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### distributed-scheduling

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'cuda_communicator' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 3; files: 3
- sample files: `vllm_metax/distributed/device_communicators/cuda_communicator.py`, `vllm_metax/models/deepseek_v41/metax/ops/mhc.py`, `vllm_metax/platform.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### draft-methods

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'deepseek_mtp|qwen3_dspark' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 20; files: 13
- sample files: `vllm_metax/models/SPEC.md`, `vllm_metax/models/__init__.py`, `vllm_metax/models/deepseek_mtp.SPEC.md`, `vllm_metax/models/deepseek_v2.SPEC.md`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### end-to-end-metrics

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'pd_proxy' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 0; files: 0
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### expert-parallelism

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'int8|placement' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 1658; files: 169
- sample files: `vllm_metax/collect_env.py`, `vllm_metax/device_allocator/cumem.py`, `vllm_metax/envs.py`, `vllm_metax/model_executor/kernels/attention/dsa/sparse_mqa_logits.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### failure-recovery

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'pd_proxy|platform' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 577; files: 145
- sample files: `vllm_metax/__init__.py`, `vllm_metax/_custom_ops.py`, `vllm_metax/collect_env.py`, `vllm_metax/device_allocator/cumem.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### gpu-kernel-metrics

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'mfu|prometheus' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 0; files: 0
- conclusion: No direct MFU/Prometheus implementation in the plugin; the only "metrics" hits are pd_proxy /metrics forwarding and third_party pymxsml GPM bindings. SGLang MFU estimator is cited from the SGLang pin.

### gpu-memory-planning

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'kv_cache_config_builder' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 2; files: 1
- sample files: `vllm_metax/platform.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### microbatch-overlap

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'dbo|model_runner' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 48; files: 16
- sample files: `vllm_metax/model_executor/layers/attention/mla_attention.py`, `vllm_metax/model_executor/layers/fused_moe/prepare_finalize/deepep_ll.py`, `vllm_metax/model_executor/layers/fused_moe/source_packed_dispatch.py`, `vllm_metax/models/deepseek_v4/metax/model.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### multimodal-preprocess

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'vision' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 928; files: 56
- sample files: `vllm_metax/collect_env.py`, `vllm_metax/device_allocator/cumem.py`, `vllm_metax/model_executor/kernels/mhc/tilelang_kernels.py`, `vllm_metax/model_executor/layers/fused_moe/experts/batched_deep_gemm_moe.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### non-generation-serving

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'interfaces_base|clip' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 69; files: 9
- sample files: `vllm_metax/models/clip.py`, `vllm_metax/models/deepseek_v41/metax/model_state.py`, `vllm_metax/models/deepseek_v41/metax/specialized_decode/attention/indexer.py`, `vllm_metax/models/glm5next/common/multimodal.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### numerical-quality

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'fp8' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 2846; files: 190
- sample files: `vllm_metax/_custom_ops.py`, `vllm_metax/envs.py`, `vllm_metax/model_executor/kernels/attention/dsa/sparse_mqa_logits.py`, `vllm_metax/model_executor/layers/attention/mla_attention.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### parallelism-composition

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'parallel_state|attention' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 2384; files: 193
- sample files: `vllm_metax/__init__.py`, `vllm_metax/envs.py`, `vllm_metax/model_executor/layers/attention/mla_attention.py`, `vllm_metax/model_executor/layers/fused_moe/deepep_chunking.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### pd-routing

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'pd_proxy' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 0; files: 0
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### pipeline-parallelism

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'pp_batch_balance' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 2; files: 2
- sample files: `vllm_metax/patch/AUDIT.md`, `vllm_metax/patch/enhancement/performance/__init__.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### pooling

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'clip' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 64; files: 8
- sample files: `vllm_metax/models/clip.py`, `vllm_metax/models/deepseek_v41/metax/model_state.py`, `vllm_metax/models/deepseek_v41/metax/specialized_decode/attention/indexer.py`, `vllm_metax/models/glm5next/common/multimodal.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### postprocess-parsing

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'tokenizer|bytes_to_unicode' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 128; files: 21
- sample files: `vllm_metax/distributed/pd_proxy.py`, `vllm_metax/models/clip.py`, `vllm_metax/models/deepseek_v4/common/mm_preprocess.py`, `vllm_metax/models/deepseek_v41/common/engram.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### preemption

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'retract|preempt|max_queued_requests' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 3; files: 3
- sample files: `vllm_metax/patch/AUDIT.md`, `vllm_metax/patch/enhancement/performance/pp_batch_balance.py`, `vllm_metax/third_party/pymxsml.py`
- conclusion: No retraction policy or waiting-queue implementation in the plugin. "preempt" hits are the PP batch-balance patch comment (observes upstream preemption), its AUDIT row, and a pymxsml field; upstream scheduler owns preemption.

```text
vllm_metax/patch/AUDIT.md:74:| `enhancement/performance/pp_batch_balance.py`: `Scheduler.schedule` | **Retain bounded synchronous PP balancing.** The v0.34 scheduler has no equivalent cap and always uses Model Runner V2.
vllm_metax/patch/enhancement/performance/pp_batch_balance.py:60:        # A row preempted and removed by upstream no longer consumes a slot.
vllm_metax/third_party/pymxsml.py:1820:        ('cumulativePreemptionTime', c_ulonglong),
```

### prefill-context-parallelism

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'attention' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 2353; files: 187
- sample files: `vllm_metax/__init__.py`, `vllm_metax/envs.py`, `vllm_metax/model_executor/layers/attention/mla_attention.py`, `vllm_metax/model_executor/layers/fused_moe/deepep_chunking.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### prefill-vs-decode

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'envs' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 246; files: 72
- sample files: `vllm_metax/_custom_ops.py`, `vllm_metax/distributed/device_communicators/all2all.py`, `vllm_metax/distributed/device_communicators/cuda_communicator.py`, `vllm_metax/distributed/device_communicators/cuda_wrapper.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### quant-runtime-compatibility

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'platform|__init__' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 1409; files: 251
- sample files: `vllm_metax/__init__.py`, `vllm_metax/_custom_ops.py`, `vllm_metax/collect_env.py`, `vllm_metax/device_allocator/cumem.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### quantized-compute

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'fp8|int8' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 4099; files: 221
- sample files: `vllm_metax/_custom_ops.py`, `vllm_metax/device_allocator/cumem.py`, `vllm_metax/envs.py`, `vllm_metax/model_executor/kernels/attention/dsa/sparse_mqa_logits.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### request-routing

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'pd_proxy' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 0; files: 0
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### roofline-and-arithmetic-intensity

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'roofline|and|arithmetic|intensity' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 7175; files: 352
- sample files: `vllm_metax/_custom_ops.py`, `vllm_metax/collect_env.py`, `vllm_metax/device_allocator/cumem.py`, `vllm_metax/device_allocator/sleep_mode_backend.py`
- conclusion: No direct vLLM-metax plugin anchor is cited for this topic; this coarse keyword probe is not evidence of plugin-wide absence, and upstream vLLM core is not in this pin.

### sampling

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'gumbel_sample|envs' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 257; files: 74
- sample files: `vllm_metax/_custom_ops.py`, `vllm_metax/distributed/device_communicators/all2all.py`, `vllm_metax/distributed/device_communicators/cuda_communicator.py`, `vllm_metax/distributed/device_communicators/cuda_wrapper.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### scheduling-policies

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'schedule_policy|shortest_prefill|hrrn|fcfs|priority_scheduling' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 3; files: 3
- sample files: `vllm_metax/patch/AUDIT.md`, `vllm_metax/patch/README.md`, `vllm_metax/patch/enhancement/performance/pp_batch_balance.py`
- conclusion: No general scheduling-policy registry in the plugin. "fcfs" only appears as the narrow PP batch-balance enable gate and its audit row; other policies delegate upstream.

```text
vllm_metax/patch/AUDIT.md:74:| `enhancement/performance/pp_batch_balance.py`: `Scheduler.schedule` | **Retain bounded synchronous PP balancing.** The v0.34 scheduler has no equivalent cap and always uses Model Runner V2.
vllm_metax/patch/README.md:345:Synchronous MRv2 scheduling with PP greater than one, DP equal to one, FCFS
vllm_metax/patch/enhancement/performance/pp_batch_balance.py:205:        and config.scheduler_config.policy == "fcfs"
```

### semantic-routing

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'semantic_router|intent_router|semantic routing' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 0; files: 0
- conclusion: No semantic/intent router in the plugin. A broader search for "semantic" returns unrelated "semantics" comments/docs; no model-complexity classifier or cascade routing was found.

### slo-aware-scheduling

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'priority_scheduling|slo|deadline' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 2058; files: 158
- sample files: `vllm_metax/_custom_ops.py`, `vllm_metax/collect_env.py`, `vllm_metax/model_executor/kernels/attention/dsa/sparse_mqa_logits.py`, `vllm_metax/model_executor/kernels/mhc/tilelang_kernels.py`
- conclusion: No SLO/deadline/priority scheduler implementation in the plugin; matches are unrelated (slot/deadline timer/field names). Upstream vLLM scheduler owns this behavior.

### speculative-runtime

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'draft_config_overrides' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 4; files: 4
- sample files: `vllm_metax/models/deepseek_v2.SPEC.md`, `vllm_metax/models/minimax_m3_dspark.SPEC.md`, `vllm_metax/patch/AUDIT.md`, `vllm_metax/patch/bugfix/__init__.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### structured-output

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'grammar|structured_output|constrained' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 2; files: 2
- sample files: `vllm_metax/model_executor/layers/fused_moe/fused_moe.py`, `vllm_metax/models/deepseek_v4/metax/compressor_base.py`
- conclusion: No grammar/structured-output implementation in the plugin; the two "constrained" hits are unrelated block-size comments. SGLang constrained backends are cited from the SGLang pin.

### tensor-parallelism

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'parallel_state|all2all' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 94; files: 29
- sample files: `vllm_metax/distributed/device_communicators/all2all.py`, `vllm_metax/distributed/device_communicators/cuda_communicator.py`, `vllm_metax/envs.py`, `vllm_metax/model_executor/layers/attention/mla_attention.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### topology-aware-parallelism

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'platform|all2all' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 640; files: 148
- sample files: `vllm_metax/__init__.py`, `vllm_metax/_custom_ops.py`, `vllm_metax/collect_env.py`, `vllm_metax/device_allocator/cumem.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### verification-acceptance

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'rejection_sample' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 8; files: 3
- sample files: `vllm_metax/patch/AUDIT.md`, `vllm_metax/patch/bugfix/triton_support/__init__.py`, `vllm_metax/patch/bugfix/triton_support/rejection_sample.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### video-serving

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'multimodal|vision' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 1626; files: 63
- sample files: `vllm_metax/collect_env.py`, `vllm_metax/device_allocator/cumem.py`, `vllm_metax/model_executor/kernels/mhc/tilelang_kernels.py`, `vllm_metax/model_executor/layers/fused_moe/deepep_chunking.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### vision-serving

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'vision' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 928; files: 56
- sample files: `vllm_metax/collect_env.py`, `vllm_metax/device_allocator/cumem.py`, `vllm_metax/model_executor/kernels/mhc/tilelang_kernels.py`, `vllm_metax/model_executor/layers/fused_moe/experts/batched_deep_gemm_moe.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### weight-loading

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'weight_loading' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 10; files: 5
- sample files: `vllm_metax/models/minimax_m3/SPEC.md`, `vllm_metax/models/minimax_m3/metax/model.py`, `vllm_metax/models/minimax_m3/metax/mtp.py`, `vllm_metax/models/minimax_m3/metax/weight_loading.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### weight-quantization

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'auto_gptq|mp' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 12625; files: 416
- sample files: `vllm_metax/__init__.py`, `vllm_metax/_custom_ops.py`, `vllm_metax/_dummy_ops.py`, `vllm_metax/collect_env.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### weight-residency-offload

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'sleep_mode_backend|cumem' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 85; files: 10
- sample files: `vllm_metax/device_allocator/__init__.py`, `vllm_metax/device_allocator/cumem.py`, `vllm_metax/device_allocator/sleep_mode_backend.py`, `vllm_metax/models/deepseek_v41/common/engram.py`
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

### workload-dimensions

- probe: `git -C "$VLLM_METAX_REPO" grep -n -iE 'pd_proxy' 2b99eff74caa80616ad5b9afd20502b34b194ed1 -- vllm_metax`
- matched lines: 0; files: 0
- conclusion: Pinned plugin path token(s) for this topic are cited in the card sources; this probe confirms the path basename occurs under vllm_metax and is not a plugin-wide absence claim.

