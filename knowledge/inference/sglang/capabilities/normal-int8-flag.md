---
type: Capability
title: 0522 分支的 DeepEP normal INT8 开关声明
description: 0522 声明 SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT=EnvBool(False)；该声明本身不证明 W4A8 运行路径使用它，证据边界见限制。
tags:
- task.lookup
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env
  snapshot: sglang-metax-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1077
  locator: python/sglang/srt/environ.py:1077
  role: reference
aliases:
- cap-deepep-normal
platforms: []
vendor: metax
hardware_binding: vendor_specific
support_status: unknown
public_api:
- SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT
constraints:
- SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT 默认 False（environ.py:1077）；声明本身不证明 W4A8 运行路径使用它
internal_implementation: JIT DeepGEMM 打开且量化配置为 Fp8Config、CompressedTensorsConfig 或 W8A8Int8Config 时，ep_moe/layer.py 用 use_modern_deepep_normal_path() 决定 deprecate_flag：normal 模式保留现代契约（forward_impl -> dispatch -> run_moe_core -> forward_normal），dispatch 的 expert_alignment 取 1，combine 自建 per-token buffer。谓词在 layers/moe/utils.py:659-674，是 ep_moe/layer.py 与 token_dispatcher/deepep.py 的单一判定源。
model_support: DeepSeek-V4/V4.1 的 fp8、compressed-tensors、W8A8 专家路径；其它量化模型需显式开 JIT DeepGEMM。0522 把 Mxfp4Config 并入同一判定。
hardware_support: MACA C500/C550/C600U（依赖 mxmesh 或 deep_ep 包）；NVIDIA 同契约，不在本 wiki 范围（代码/配置路径，未实机验证）
performance: not measured
tests:
- test/registered/unit/layers/quantization/test_int8_moe_runner.py
source_paths:
- python/sglang/srt/layers/moe/ep_moe/layer.py:201-211
- python/sglang/srt/layers/moe/utils.py:659-674
- python/sglang/srt/layers/moe/token_dispatcher/deepep.py:772-780
- python/sglang/srt/layers/moe/token_dispatcher/deepep.py:799-848
- python/sglang/srt/arg_groups/deepseek_v4_hook.py:53-62
- python/sglang/srt/environ.py:1255
claims:
- id: declaration
  kind: code
  section: 开关声明
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - env
  locator: python/sglang/srt/environ.py:1077
---
## 开关声明

该版本声明 `SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT = EnvBool(False)`（0522 `environ.py:1077`）。

该声明本身无法证明 W4A8 路径使用这个值；cr1 固定提交的对照事实与适用范围见限制。

分支对比见 [deepep-normal-contract](deepep-normal-contract.md)。

## 限制

- 声明本身无法证明 W4A8 路径使用该值。
- cr1 固定提交 5e6ce8f9 的 environ.py 经远程文件接口核对无同名变量（本地克隆缺该提交）；仅此缺失事实，不推断 cr1 运行路径，不构成维护者批准或实机验证。
- 未在 C500/C550/C600U 实机验证。

