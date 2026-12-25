---
type: Capability
title: W8A8 DeepEP low_latency（0522 masked INT8）
description: get_int8_moe_runner_backend 在 deep_gemm 下要求 MACA + deepep + low_latency，否则 ValueError；_run_masked_int8_gemm 仅支持 MACA/SiLU/BF16 激活/int8 权重，使用两次 masked INT8 GEMM。
tags:
- task.lookup
- topic.quantization
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: dispatch
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L403-L414
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:403-414
  role: implementation
- key: masked-int8
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L456-L508
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:456-508
  role: implementation
- key: int8-backend
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/int8_utils.py#L10-L31
  locator: python/sglang/srt/layers/quantization/int8_utils.py:10-31
  role: implementation
- key: choices
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/choices.py#L55
  locator: python/sglang/srt/arg_groups/choices.py:55
  role: reference
- key: field-quant
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/model.py#L172-L179
  locator: python/sglang/srt/arg_groups/fields/model.py:172-179
  role: reference
- key: layer-deprecate
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L199-L217
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py:199-217
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-w8a8-ll.yaml
  locator: knowledge/metax/capabilities/cap-w8a8-ll.yaml
  role: reference
aliases:
- cap-w8a8-ll
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- SGLANG_ENABLE_JIT_DEEPGEMM
- --moe-runner-backend
- --moe-a2a-backend
- --deepep-mode
- --quantization
constraints:
- 非 deep_gemm backend 返回 TRITON；deep_gemm 要求 MACA + deepep + low_latency
- DeepGemmRunnerCore.run 的 W8A8 仅支持 masked layout；非 masked 抛 NotImplementedError
- _run_masked_int8_gemm 要求 is_maca、activation=="silu"、BF16 激活与 int8 权重
- CLI --quantization 拼写 compressed-tensors；内部名 compressed_tensors/w8a8_int8
- use_fused_quant（MX_ENABLE_FUSE_RMSNORM_QUANT）为真时跳过 per-token 量化
internal_implementation: W8A8 路径先做（可选）per-token INT8 量化，再两次 masked INT8 GEMM；backend 门控在 int8_utils 与 DeepGemmRunnerCore.run。
model_support: GLM-5.3-flash W8A8 与 DeepSeek-V4 W8A8 INT8 专家
hardware_support: MACA C500/C550/C600U（未实机验证）
performance: not measured
tests:
- test/registered/unit/layers/quantization/test_int8_moe_runner.py
source_paths:
- python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:403-508
- python/sglang/srt/layers/quantization/int8_utils.py:10-31
- python/sglang/srt/arg_groups/choices.py:55
- python/sglang/srt/arg_groups/fields/model.py:172-179
- python/sglang/srt/layers/moe/ep_moe/layer.py:199-217
claims:
- id: v0522-backend-gate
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
  - int8-backend
  note: get_int8_moe_runner_backend：若 --moe-runner-backend 不是 deep_gemm 直接返回 TRITON；是 deep_gemm 时要求 is_maca() 且 --moe-a2a-backend deepep 且 --deepep-mode low_latency，否则 ValueError。
  locator: python/sglang/srt/layers/quantization/int8_utils.py:10-31
- id: v0522-masked-w8a8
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
  - dispatch
  - masked-int8
  note: 'DeepGemmRunnerCore.run 中 use_int8_w8a8 非 masked layout 抛 NotImplementedError；_run_masked_int8_gemm 要求 is_maca 且 activation=="silu"，断言 hidden_states BF16、w13/w2 weight int8、scale 非空，然后以 use_fused_quant ? hidden_states : per_token_quant_int8(hidden_states) 调 grouped_gemm_nt_int8int8bf16_masked，再 silu_and_mul_masked 与第二次 down masked GEMM。'
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:403-508
- id: v0522-cli-internal-name
  kind: declaration
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - choices
  - field-quant
  - layer-deprecate
  note: --quantization 的 choices 含 compressed-tensors（choices.py:55），字段由 QUANTIZATION_CHOICES 解析；ep_moe/layer.py 对 quant_config 名称检查 w8a8_int8/compressed_tensors（layer.py:199-217）。
  locator: python/sglang/srt/arg_groups/choices.py:55
---
## 机制

0522 的 W8A8 INT8 low_latency 路径：

- **runner backend 判定**：`get_int8_moe_runner_backend()` 先看 `--moe-runner-backend`；不是 `deep_gemm` 就返回 `TRITON`。若是 `deep_gemm`，必须满足 `is_maca()`、`--moe-a2a-backend deepep`、`--deepep-mode low_latency`，否则 `ValueError("W8A8 INT8 DeepGEMM requires MACA, ...")`。
- **DeepGemmRunnerCore.run**：`use_int8_w8a8` 且 `not runner_input.use_masked_gemm` 时抛 `NotImplementedError("W8A8 INT8 DeepGEMM requires DeepEP low_latency")`。
- **masked INT8 GEMM**：`_run_masked_int8_gemm` 要求 `is_maca()` 且 `activation == "silu"`（否则 `NotImplementedError`），断言 `hidden_states.dtype == bfloat16`、`hidden_states_scale is None`、w13/w2 权重为 `torch.int8` 且 scale 非空；随后调用 `grouped_gemm_nt_int8int8bf16_masked`（`self.use_fused_quant` 为真时直接使用已量化输入，否则 `per_token_quant_int8`），经 `silu_and_mul_masked` 后再做一次 down masked GEMM。
- **quant 名称**：CLI `--quantization` 的 choices 包含 `compressed-tensors`；`ep_moe/layer.py` 中对 `quant_config.get_name()` 的检查使用内部名 `w8a8_int8`/`compressed_tensors`，下划线不是 CLI 拼写。

## 开关、默认值与约束

- 默认 `--moe-runner-backend auto` 在 `get_int8_moe_runner_backend()` 返回 TRITON；只有显式 `deep_gemm` 才执行 MACA + deepep + low_latency 门控。
- `triton` backend 不受 deepep+LL 门控。
- DeepGEMM 路径仅 MACA 且 activation 仅支持 SiLU；W4A8 masking 支持 SiTU，本 W8A8 函数只允许 SiLU。
- 需 `SGLANG_ENABLE_JIT_DEEPGEMM=True`（env 默认 False；MACA + DSV4 fp8 checkpoint 可能由 hook 自动开启，但 W8A8 checkpoint 需确认）。
- `use_fused_quant` 由 `MX_ENABLE_FUSE_RMSNORM_QUANT` 控制：开启时跳过本路径的 per-token 量化。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 MACA 实机验证；性能未测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-w8a8-ll`（`knowledge/metax/capabilities/cap-w8a8-ll.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-quant`、`upstream-metax-moe`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-w8a8-ll`（`knowledge/metax/capabilities/cap-w8a8-ll.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-quant](../guides/quantization.md) (`inference/sglang/guides/quantization`)
- [topic-maca-moe](../guides/maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [cap-deepep-normal](deepep-normal-contract.md) (`inference/sglang/capabilities/deepep-normal-contract`)；[cap-deepep-normal](normal-int8-flag.md) (`inference/sglang/capabilities/normal-int8-flag`)
- [cap-fused-quant](cap-fused-quant.md) (`inference/sglang/capabilities/cap-fused-quant`)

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
