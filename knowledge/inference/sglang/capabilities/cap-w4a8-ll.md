---
type: Capability
title: W4A8 masked DeepEP low_latency（0522）
description: 0522 的 CompressedTensorsW4A8Int8MoEMethod 在 --moe-runner-backend deep_gemm + deepep low_latency 下调用 mctlassEx MaskedGroupedGEMM；masked 路径支持 SiLU/SiTU，要求 MACA、quint4x2 权重与 BF16 激活。
tags:
- task.lookup
- topic.quantization
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: run-dispatch
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L403-L454
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:403-454
  role: implementation
- key: w4a8-masked
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L511-L657
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:511-657
  role: implementation
- key: scheme-runner
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py#L144-L208
  locator: python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py:144-208
  role: implementation
- key: deepep-quant
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L970-L982
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py:970-982
  role: implementation
- key: entry-backend
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py#L57-L61
  locator: python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:57-61
  role: implementation
- key: scheme-select
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py#L459-L472
  locator: python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py:459-472
  role: implementation
- key: scheme-select2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py#L998-L1017
  locator: python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py:998-1017
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-w4a8-ll.yaml
  locator: knowledge/metax/capabilities/cap-w4a8-ll.yaml
  role: reference
aliases:
- cap-w4a8-ll
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: partially_supported
public_api:
- SGLANG_ENABLE_JIT_DEEPGEMM
- --moe-runner-backend
- --moe-a2a-backend
- --deepep-mode
- --quantization
constraints:
- --moe-runner-backend deep_gemm 构造期要求 deepep + low_latency，否则 ValueError；auto 选 TRITON
- DeepGemmRunnerCore.run 的 use_int4_w4a8 仅支持 masked layout；非 masked 抛 NotImplementedError
- _run_masked_int8_int4_gemm 支持 silu/situ，要求 is_maca、quint4x2 权重与 BF16 激活，依赖 mctlassEx
- 0522 无 MX_MASKED_INT8_INT4_GEMM_NUM_BLOCKS；SBO num_blocks 来自 overlap num_sms，block_m=128
- scheme 在 process_weights_after_loading 设置 bf16_dispatch=True；Kimi-K3 另设 per_token_quant_int8_pack=True
internal_implementation: scheme 创建 DeepGEMM runner 并准备 packed 权重；DeepGemmRunnerCore 两次调用 mctlassEx MaskedGroupedGEMM（W13/W2），SBO 时带 signal/single_batch_overlap/num_blocks；entrypoint 在 MACA 选择 mctlassEx backend。
model_support: 选中 CompressedTensorsW4A8Int8MoEMethod 的 checkpoint（DeepSeek-V4 Flash、Kimi-K3 等）；pack_quantized INT4+FP8 激活走 W4AFP8
hardware_support: MACA C500/C550/C600U；底层为闭源 mctlassEx，未实机验证
performance: not measured
tests: []
source_paths:
- python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:403-657
- python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py:144-208
- python/sglang/srt/layers/moe/token_dispatcher/deepep.py:970-982
- python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:57-61
- python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py:459-472
- python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py:998-1017
claims:
- id: v0522-scheme-gate
  kind: code
  section: 开关、默认值与约束
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - scheme-runner
  note: 'CompressedTensorsW4A8Int8MoEMethod.create_moe_runner 只在 --moe-runner-backend deep_gemm 时选 DEEP_GEMM（否则 TRITON）；选 DEEP_GEMM 时要求 --moe-a2a-backend deepep 且 --deepep-mode low_latency，否则 ValueError。process_weights_after_loading 在 DeepGEMM 下把 dispatcher quant_config 设为 bf16_dispatch=True、per_token_quant_int8_pack=(Kimi-K3 ? True : False)；apply_weights 把 packed 权重 view 成 quint4x2 并传 use_int4_w4a8。'
  locator: python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py:144-208
- id: v0522-masked-gemm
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
  - run-dispatch
  - w4a8-masked
  - entry-backend
  note: DeepGemmRunnerCore.run 中 use_int4_w4a8 且非 masked layout 抛 NotImplementedError；masked 路径 _run_masked_int8_int4_gemm 支持 silu/situ，要求 is_maca，import mctlassEx.MaskedGroupedGEMM，断言权重 torch.quint4x2、激活 BF16、scale 形状；W13 与 W2 各调一次 MaskedGroupedGEMM。entrypoint 在 MACA 选择 backend="mctlassEx"（导入失败退 torch_bf16）。
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:403-657
- id: v0522-sbo-num-blocks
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
  - w4a8-masked
  note: W4A8 masked down-GEMM 在 SBO 分支传 signal=down_gemm_overlap_args.signal、single_batch_overlap=True、num_blocks=down_gemm_overlap_args.num_sms，并设 meta_overlap_args block_m=128、threshold=ceil(output_width/128)。
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:619-655
- id: v0522-quant-dispatch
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
  - deepep-quant
  note: DeepEP LL dispatcher 若 quant_config.per_token_quant_int8_pack 为真则对 hidden_states 调 per_token_quant_int8_pack 并 use_fp8=False；bf16_dispatch 为真也关闭 use_fp8。
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py:970-982
- id: v0522-scheme-select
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
  - scheme-select
  - scheme-select2
  note: _is_wint4afp8 要求 pack_quantized + 权重 INT 4bit 对称非动态 + 激活 8bit 动态（FLOAT 或 INT）；在 _get_scheme_from_parts 的该分支内，若权重 INT + 激活 INT + dynamic token 则选 CompressedTensorsW4A8Int8MoEMethod，否则选 CompressedTensorsW4AFP8MoE；非 pack_quantized 的 dynamic W4A8 也返回 CompressedTensorsW4A8Int8MoEMethod。
  locator: python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py:998-1017
---
## 机制

0522 的 W4A8 masked low_latency 路径由 checkpoint scheme、runner backend 与 DeepGEMM 内部布局共同决定：

- **Scheme 与 runner 选择**：`CompressedTensorsW4A8Int8MoEMethod.create_moe_runner()` 只有在 `--moe-runner-backend deep_gemm` 时选 `DEEP_GEMM`，否则选 `TRITON`；选 `DEEP_GEMM` 时强制要求 `--moe-a2a-backend deepep` 且 `--deepep-mode low_latency`，否则直接 `ValueError`。
- **权重与 dispatch 配置**：DeepGEMM 路径下 `process_weights_after_loading()` 给 dispatcher 设置 `bf16_dispatch=True`、`per_token_quant_int8_pack`（Kimi-K3 为 True，其它为 False）；`apply_weights()` 把 `w13_weight_packed`/`w2_weight_packed` `.view(torch.quint4x2)`，设置 `use_int4_w4a8=True` 与 per-channel scales。
- **DeepGEMM runner**：`DeepGemmRunnerCore.run` 在 `use_int4_w4a8` 时要求 `runner_input.use_masked_gemm=True`，否则 `NotImplementedError`。`_run_masked_int8_int4_gemm` 允许 `activation in ("silu","situ")`，要求 `is_maca()`，从 `mctlassEx` 导入 `MaskedGroupedGEMM`；断言权重 dtype `torch.quint4x2`、激活 BF16、w13/w2 scale shape，然后对 W13、W2 各调一次 masked GEMM。SiTU 路径在两次 GEMM 之间用 `masked_situ_quant_int8_pack` 生成 packed 激活；SiLU 路径用 `silu_and_mul_masked`。
- **量化方式选择**：compressed-tensors `_is_wint4afp8()` 识别 pack_quantized + INT4 权重 + 8-bit 动态激活（FLOAT 或 INT）；随后若权重/激活均为 INT 且 dynamic token，返回 `CompressedTensorsW4A8Int8MoEMethod`，否则 `CompressedTensorsW4AFP8MoE`。非 pack_quantized 的 dynamic W4A8 也会返回 `CompressedTensorsW4A8Int8MoEMethod`。
- **SBO**：down-GEMM 在 SBO 分支传 `signal`、`single_batch_overlap=True`、`num_blocks=down_gemm_overlap_args.num_sms`，并设置 `block_m=128` 与 `threshold=ceil(output_width/128)`。

## 开关、默认值与约束

- `--moe-runner-backend` 默认 auto；W4A8 使用 DeepGEMM 必须显式 `deep_gemm`，并且只在 `--moe-a2a-backend deepep --deepep-mode low_latency` 下通过构造期门控。
- `--moe-runner-backend auto` 在本 scheme 中落到 TRITON 选择；TRITON 的适用性与 DeepEP 拓扑不是同一回事，不能把 auto 当 DeepEP masked 方案。
- `SGLANG_ENABLE_JIT_DEEPGEMM` 默认 False；W4A8 DeepGEMM 需开启。
- 权重 dtype 断言为 `torch.quint4x2`；激活由 `MoeRunnerConfig.activation` 决定（不是 env/CLI）；0522 支持 SiLU 与 SiTU。
- 0522 **没有** `MX_MASKED_INT8_INT4_GEMM_NUM_BLOCKS`；`num_blocks` 来自 `compute_overlap_args` 的 `num_sms`。
- 需要 checkpoint 选中 `CompressedTensorsW4A8Int8MoEMethod`（pack_quantized INT4+INT8 dynamic 或非 pack_quantized W4A8）；pack_quantized INT4+FP8 激活会落到 `CompressedTensorsW4AFP8MoE`。
- MACA 缺 `mctlassEx` 时在 `from mctlassEx import MaskedGroupedGEMM` 处失败；entrypoint 的 backend 选择在导入失败时回退 `torch_bf16`，但 W4A8 masked 路径本身硬依赖 mctlassEx。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 MACA 实机运行；mctlassEx 闭源，C550/C600U kernel 覆盖无法从公开源码证实。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-w4a8-ll`（`knowledge/metax/capabilities/cap-w4a8-ll.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-quant`、`upstream-metax-moe`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-w4a8-ll`（`knowledge/metax/capabilities/cap-w4a8-ll.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`partially_supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-quant](../guides/quantization.md) (`inference/sglang/guides/quantization`)
- [topic-maca-moe](../guides/maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [cap-deepep-normal](deepep-normal-contract.md) (`inference/sglang/capabilities/deepep-normal-contract`)；[cap-deepep-normal](normal-int8-flag.md) (`inference/sglang/capabilities/normal-int8-flag`)
- [cap-sbo-overlap](cap-sbo-overlap.md) (`inference/sglang/capabilities/cap-sbo-overlap`)
- [cap-num-blocks](cap-num-blocks.md) (`inference/sglang/capabilities/cap-num-blocks`)

### 旧来源

- `upstream-metax-quant`
- `upstream-metax-moe`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: metax
verified_at: '2026-11-26'
commit_refs:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_pinned:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_corpus: []
```
