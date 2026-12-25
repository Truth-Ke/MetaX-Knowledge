---
type: Guide
title: MACA 量化：W4A8/W8A8、JIT DeepGEMM、fused quant 与 index cache（v0522）
description: v0522 的 W4A8/W8A8 masked DeepGEMM、compressed-tensors 选路、JIT DeepGEMM 自动开启、fused RMSNorm/SiLU 量化、index cache 与 INT8/DSA/Kimi 主 KV 几何。
tags:
- task.lookup
- topic.quantization
- topic.operators
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: scheme
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py#L144-L208
  locator: python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py:144-208
  role: implementation
- key: deepgemm
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L403-L657
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:403-657
  role: implementation
- key: int8-utils
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/int8_utils.py#L10-L31
  locator: python/sglang/srt/layers/quantization/int8_utils.py:10-31
  role: implementation
- key: entry
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py#L57-L61
  locator: python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:57-61
  role: implementation
- key: env-mx
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L744-L754
  locator: python/sglang/srt/environ.py:744-754
  role: reference
- key: env-jit
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1255-L1276
  locator: python/sglang/srt/environ.py:1255-1276
  role: reference
- key: hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L54-L67
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:54-67
  role: implementation
- key: index
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsv4/index_cache_kind.py#L14-L58
  locator: python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
  role: implementation
- key: v4-index
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/overrides.py#L997-L1026
  locator: python/sglang/srt/arg_groups/overrides.py:997-1026
  role: implementation
- key: dsa-index
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/overrides.py#L536-L555
  locator: python/sglang/srt/arg_groups/overrides.py:536-555
  role: implementation
- key: layout-int8
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L95-L114
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:95-114
  role: implementation
- key: compressed-select
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py#L459-L472
  locator: python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py:459-472
  role: implementation
- key: compressed-select2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py#L998-L1017
  locator: python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py:998-1017
  role: implementation
- key: kimi-int8
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/kimi_k3_int8.py#L12-L41
  locator: python/sglang/kernels/ops/kvcache/kimi_k3_int8.py:12-41
  role: implementation
- key: dsa-layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsa/kv_cache_layout.py#L20-L42
  locator: python/sglang/kernels/ops/attention/dsa/kv_cache_layout.py:20-42
  role: implementation
- key: choices
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/choices.py#L55
  locator: python/sglang/srt/arg_groups/choices.py:55
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/quantization.md
  locator: knowledge/metax/topics/quantization.md
  role: reference
aliases:
- topic-maca-quant
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
scope:
  knowledge: mixed
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
claims:
- id: v0522-w4a8
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - scheme
  - deepgemm
  - entry
  note: CompressedTensorsW4A8Int8MoEMethod 仅当 --moe-runner-backend deep_gemm 时选 DEEP_GEMM，且强制 deepep+low_latency；否则 TRITON。DeepGEMM 下 apply_weights 用 quint4x2 packed 权重与 use_int4_w4a8=True。_run_masked_int8_int4_gemm 支持 silu/situ，要求 is_maca 与 mctlassEx MaskedGroupedGEMM，W13/W2 两次调用；非 masked layout 抛 NotImplementedError。entrypoint 在 MACA 优先 backend="mctlassEx"。
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:511-657
- id: v0522-w8a8
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - int8-utils
  - deepgemm
  note: get_int8_moe_runner_backend：非 deep_gemm 返回 TRITON；deep_gemm 要求 MACA + deepep + low_latency 否则 ValueError。_run_masked_int8_gemm 要求 MACA 与 SiLU，BF16 激活/int8 权重，per_token_quant_int8 或 use_fused_quant 直接输入，两次 masked INT8 GEMM；非 masked 抛 NotImplementedError。
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:456-508
- id: v0522-selection-jit
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - compressed-select
  - compressed-select2
  - hook
  - env-jit
  - choices
  note: _is_wint4afp8 识别 pack_quantized + INT4 对称非动态权重 + 8bit 动态激活（FLOAT 或 INT）；该分支若权重/激活均为 INT 且 dynamic token 返回 W4A8Int8MoEMethod，否则 W4AFP8MoE；非 pack_quantized 的 dynamic W4A8 返回 W4A8Int8MoEMethod。MACA + DSV4 fp8 checkpoint 自动置 SGLANG_ENABLE_JIT_DEEPGEMM=True；deepseek_v41 额外开 SGLANG_OPT_USE_TOPK_V2 并在未显式设置时关 PRECOMPILE。CLI --quantization 拼写 compressed-tensors。
  locator: python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py:998-1017
- id: v0522-fused-sbo
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - env-mx
  - deepgemm
  note: MX_ENABLE_FUSE_RMSNORM_QUANT / MX_ENABLE_FUSE_SILUMUL_QUANT 默认 False；RMSNorm 融合固定输出 int8 + FP32 scale；DeepGEMM W8A8 masked 以 use_fused_quant 决定是否跳过 per-token 量化。MX_ENABLE_SBO_OVERLAP_DISPATCH / MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM 默认 False；W4A8/W8A8 SBO 使用 signal/single_batch_overlap/num_blocks 与 block_m=128。
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:619-655
- id: v0522-index-int8kv
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - index
  - v4-index
  - dsa-index
  - layout-int8
  - kimi-int8
  - dsa-layout
  note: SGLANG_DSV4_INDEX_CACHE_TYPE 默认 int8；dsv4_index_cache_kind() fp8→FP8、MACA int8→INT8、其余→FP4（functools.cache）；DSV4 fp8 checkpoint 默认 deepseek_v41→fp4、deepseek_v4→fp8。DSA index 默认 w8a8_int8→int8 否则 fp8。主 KV：V4 INT8 608 B/token > FP8 584；DSA packed INT8 656 B/token；Kimi-K3 INT8 nope 528 B + rope 128 B，group_size=128 且需 BF16 输入。
  locator: python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
---
## 机制

### W4A8 masked low_latency

- `CompressedTensorsW4A8Int8MoEMethod.create_moe_runner()`：`--moe-runner-backend deep_gemm` 时选 `DEEP_GEMM`，否则 `TRITON`；`DEEP_GEMM` 还要 `--moe-a2a-backend deepep` + `--deepep-mode low_latency`，否则构造期 `ValueError`。
- `process_weights_after_loading()` 在 DeepGEMM 下把 dispatcher 配置为 `bf16_dispatch=True`、`per_token_quant_int8_pack=(Kimi-K3 ? True : False)`；`apply_weights()` 把 packed 权重 view 为 `torch.quint4x2` 并设 `use_int4_w4a8=True`。
- `_run_masked_int8_int4_gemm`：activation 支持 `silu`/`situ`，要求 `is_maca()`，导入 `mctlassEx.MaskedGroupedGEMM`；断言权重 `quint4x2`、激活 BF16、scale 形状；W13 与 W2 各调一次 masked GEMM。非 masked layout 在 `DeepGemmRunnerCore.run` 抛 `NotImplementedError`。
- SBO 分支传 `signal`、`single_batch_overlap=True`、`num_blocks=down_gemm_overlap_args.num_sms`，并设 `block_m=128`、`threshold=ceil(output_width/128)`；v0522 没有 `MX_MASKED_INT8_INT4_GEMM_NUM_BLOCKS`。
- compressed-tensors 选路：`_is_wint4afp8` 要求 `pack_quantized` + INT4 对称非动态权重 + 8-bit 动态激活（FLOAT 或 INT）；该分支下 INT 权重 + INT 激活 + dynamic token → `W4A8Int8MoEMethod`，否则 `W4AFP8MoE`；非 `pack_quantized` 的 dynamic W4A8 也走 `W4A8Int8MoEMethod`。

### W8A8 low_latency

- `get_int8_moe_runner_backend()`：非 `deep_gemm` 直接返回 `TRITON`；`deep_gemm` 要求 MACA + deepep + low_latency，否则 `ValueError`。
- `_run_masked_int8_gemm`：要求 `is_maca()` 且 `activation=="silu"`，断言 BF16 激活、int8 权重与 scale；`use_fused_quant` 为真直接送已量化输入，否则 `per_token_quant_int8`；随后 `silu_and_mul_masked` 与第二次 masked GEMM。

### JIT DeepGEMM 自动开启

- 在 MACA + DSV4 + `quant_method=="fp8"` 且用户未设置 `SGLANG_ENABLE_JIT_DEEPGEMM` 时置 True；`model_type=="deepseek_v41"` 额外未显式设置时置 `SGLANG_OPT_USE_TOPK_V2=True`，且如果 JIT 开启且未设 `SGLANG_JIT_DEEPGEMM_PRECOMPILE` 则设为 False。`is_set()` 保留用户显式值。
- env 默认：`SGLANG_ENABLE_JIT_DEEPGEMM=False`、`SGLANG_JIT_DEEPGEMM_PRECOMPILE=True`。

### fused RMSNorm / SiLU 量化

- `MX_ENABLE_FUSE_RMSNORM_QUANT`/`MX_ENABLE_FUSE_SILUMUL_QUANT` 默认 False；RMSNorm 融合输出 int8 + FP32 scale（packed 走 mcoplib，非 packed 走 sgl_kernel custom op）；layernorm.py 顶层无条件 import mcoplib。
- DeepGEMM `use_fused_quant` 读取该 env 于 runner 构造期；W8A8 masked 据此跳过 per-token 量化。

### index cache 与主 KV

- `SGLANG_DSV4_INDEX_CACHE_TYPE` 默认 int8；`get_dsv4_index_cache_type()` 非 MACA 恒 fp8，MACA 接受 int8/fp8/bf16/fp4；`dsv4_index_cache_kind()`（缓存）只有 fp8→FP8、MACA int8→INT8，其余→FP4。DSV4 fp8 checkpoint 默认推断 `deepseek_v41→fp4`、`deepseek_v4→fp8`，未知 model_type 抛 NotImplementedError。DSA index 默认 `w8a8_int8→int8`，其余 `fp8`。
- 主 KV：V4 FP8 584 B/token；INT8 608 B/token（更大）；BF16 1024 B/token。DSA packed INT8 656 B/token（512 NoPE + 4×4 B scale + 64×2 B RoPE）；Kimi-K3 INT8 nope 528 B（512 int8 + 16 B scale）+ rope 128 B，group_size 固定 128，输入必须 BF16。
- 量化名称：CLI `--quantization` 含 `compressed-tensors`；内部 `quant_config.get_name()` 使用 `compressed_tensors`/`w8a8_int8` 等下划线名，不能混写。

## 开关与默认值

| 开关 | 默认 | 位置（v0522） |
|---|---|---|
| `SGLANG_ENABLE_JIT_DEEPGEMM` | False | `environ.py:1255` |
| `SGLANG_JIT_DEEPGEMM_PRECOMPILE` | True | `environ.py:1276` |
| `MX_ENABLE_FUSE_RMSNORM_QUANT` | False | `environ.py:744` |
| `MX_ENABLE_FUSE_SILUMUL_QUANT` | False | `environ.py:745` |
| `MX_DEEPEP_DISPATCH_PACK_ALIGN_SIZE` | 256 | `environ.py:746` |
| `MX_ENABLE_SBO_OVERLAP_DISPATCH` | False | `environ.py:747` |
| `MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM` | False | `environ.py:748` |
| `SGLANG_DSV4_INDEX_CACHE_TYPE` | `int8` | `environ.py:1721` |
| `SGLANG_DSA_INDEX_CACHE_TYPE` | `int8` | `environ.py:1722` |

## 限制与坑

- W4A8 DeepGEMM 只走 masked/LL；`--deepep-mode auto` 在 `create_moe_runner` 被 strict low_latency 拒绝，normal 的 int4 W4A8 是另一条 `forward_normal`/GroupedGemmRunner 路径。
- `--moe-runner-backend auto` 在 W4A8/W8A8 scheme 中落到 TRITON 选择（W8A8 的 auto 不满足 deepep+LL）。
- W4A8/W8A8 DeepGEMM 需 `SGLANG_ENABLE_JIT_DEEPGEMM=True`；MACA+fp8 DSV4 可能由 hook 自动开启，但 W4A8/W8A8 checkpoint 需确认。
- W8A8 masked 只支持 SiLU；W4A8 支持 SiLU/SiTU。356 B index 与主 KV 语义不同，INT8 主 KV 反而更大。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。
- 未在 MACA 实机运行；精度与性能未测。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 迁移溯源

- 旧 Wiki 卡：`quantization`（`knowledge/metax/topics/quantization.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-quant`、`src-metax-docs`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-maca-quant`（`knowledge/metax/topics/quantization.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-overview](overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-attention](attention.md) (`inference/sglang/guides/attention`)
- [topic-maca-kv-memory](kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [topic-maca-moe](maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [pitfall-mcoplib-import](../runbooks/pitfall-mcoplib-import.md) (`inference/sglang/runbooks/pitfall-mcoplib-import`)
- [cap-jit-deepgemm](../capabilities/cap-jit-deepgemm.md) (`inference/sglang/capabilities/cap-jit-deepgemm`)
- [cap-fused-quant](../capabilities/cap-fused-quant.md) (`inference/sglang/capabilities/cap-fused-quant`)
- [cap-index-cache](../capabilities/cap-index-cache.md) (`inference/sglang/capabilities/cap-index-cache`)
- [cap-int8-kv](../capabilities/cap-int8-kv.md) (`inference/sglang/capabilities/cap-int8-kv`)
- [cap-num-blocks](../capabilities/cap-num-blocks.md) (`inference/sglang/capabilities/cap-num-blocks`)
- [cap-sbo-overlap](../capabilities/cap-sbo-overlap.md) (`inference/sglang/capabilities/cap-sbo-overlap`)
- [cap-w4a8-ll](../capabilities/cap-w4a8-ll.md) (`inference/sglang/capabilities/cap-w4a8-ll`)
- [cap-w8a8-ll](../capabilities/cap-w8a8-ll.md) (`inference/sglang/capabilities/cap-w8a8-ll`)

### 旧来源

- `upstream-metax-quant`
- `src-metax-docs`

### 旧 Wiki 结构化字段

```yaml
scope:
  knowledge: mixed
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
confidence: verified
evidence_level: source_verified
verified_at: '2026-11-26'
```
