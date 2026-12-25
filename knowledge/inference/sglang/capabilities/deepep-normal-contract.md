---
type: Capability
title: DeepEP-v1 normal 调度契约（cr1 / v0522 分支）
description: MACA DeepEP normal 调度契约、W4A8 路径与 cr1/v0522 分支边界；0522 主来源本地已验证，cr1 固定提交远程源码已核对但本地缺提交。
tags:
- task.lookup
- topic.runtime
- topic.parallelism
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: layer-0522
  snapshot: sglang-metax-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L201-L211
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py:201-211
  role: reference
- key: kernels-0522
  snapshot: sglang-metax-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L2981-L3013
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py:2981-3013
  role: reference
- key: utils-0522
  snapshot: sglang-metax-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/utils.py#L659-L674
  locator: python/sglang/srt/layers/moe/utils.py:659-674
  role: reference
- key: env-0522
  snapshot: sglang-metax-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1077
  locator: python/sglang/srt/environ.py:1077
  role: reference
- key: layer-cr1
  snapshot: sglang-metax-5e6ce8f9
  resource: https://github.com/MetaX-MACA/sglang/blob/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e/python/sglang/srt/layers/moe/ep_moe/layer.py#L199-L210
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py:199-210
  role: reference
- key: layer-cr1-w4a8
  snapshot: sglang-metax-5e6ce8f9
  resource: https://github.com/MetaX-MACA/sglang/blob/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e/python/sglang/srt/layers/moe/ep_moe/layer.py#L442-L510
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py:442-510
  role: reference
- key: layer-cr1-context
  snapshot: sglang-metax-5e6ce8f9
  resource: https://github.com/MetaX-MACA/sglang/blob/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e/python/sglang/srt/layers/moe/ep_moe/layer.py#L116-L145
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py:116-145
  role: reference
- key: kernels-cr1
  snapshot: sglang-metax-5e6ce8f9
  resource: https://github.com/MetaX-MACA/sglang/blob/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L3041-L3074
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py:3041-3074
  role: reference
- key: env-cr1
  snapshot: sglang-metax-5e6ce8f9
  resource: https://github.com/MetaX-MACA/sglang/blob/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e/python/sglang/srt/environ.py
  locator: python/sglang/srt/environ.py
  role: reference
aliases:
- cap-deepep-normal
- deepep-normal-contract
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- SGLANG_ENABLE_JIT_DEEPGEMM
- --moe-a2a-backend
- --deepep-mode
constraints:
- 需要 --moe-a2a-backend deepep 且 --deepep-mode normal；low_latency 与 auto 不进入该分支
- 包自检：`pip list | grep -E "mxmesh|deep_ep"`；两者都没有时 DeepEP 后端不可用，normal 契约也走不到
- SGLANG_ENABLE_JIT_DEEPGEMM 默认 False（environ.py:1255）；MACA + fp8 DSV4 由 deepseek_v4_hook.py:53-62 自动置 True，其它模型需显式开启
- 谓词 except 时返回 False，取不到 flags 会回退 legacy FusedMoE；同一谓词供 `ep_moe/layer.py` 与 `deepep.py` 两处调用（`utils.py:658-673`），分支判定不会各自漂移
- 0522 声明 SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT；声明本身不证明 W4A8 normal 运行路径使用它；cr1 固定提交 environ.py 远程核对无同名变量
- W4A8/CompressedTensors 的 normal 形态只在 `--moe-runner-backend auto|triton` 下可达：`deep_gemm` 会在 create_moe_runner 因 strict low_latency 拒绝 normal；modern `forward_normal` 直接走 GroupedGemmRunner，不使用 Triton runner
internal_implementation: JIT DeepGEMM 打开且量化配置为 Fp8Config、CompressedTensorsConfig 或 W8A8Int8Config 时，ep_moe/layer.py 用 use_modern_deepep_normal_path() 决定 deprecate_flag：normal 模式保留现代契约（forward_impl -> dispatch -> run_moe_core -> forward_normal），dispatch 的 expert_alignment 取 1，combine 自建 per-token buffer。谓词在 layers/moe/utils.py:658-673，是 ep_moe/layer.py 与 token_dispatcher/deepep.py 的单一判定源。
model_support: DeepSeek-V4/V4.1 的 fp8、compressed-tensors、W8A8 专家路径；其它量化模型需显式开 JIT DeepGEMM。0522 把 Mxfp4Config 并入同一判定。
hardware_support: MACA C500/C550/C600U（依赖 mxmesh 或 deep_ep 包）；NVIDIA 同契约，不在本 wiki 范围（代码/配置路径，未实机验证）
performance: not measured
tests:
- test/registered/unit/layers/quantization/test_int8_moe_runner.py
source_paths:
- python/sglang/srt/layers/moe/ep_moe/layer.py:199-210
- python/sglang/srt/layers/moe/utils.py:658-673
- python/sglang/srt/layers/moe/token_dispatcher/deepep.py:772-780
- python/sglang/srt/layers/moe/token_dispatcher/deepep.py:799-848
- python/sglang/srt/arg_groups/deepseek_v4_hook.py:53-62
- python/sglang/srt/environ.py:1255
claims:
- id: cr1-normal-w4a8-path
  kind: code
  section: cr1 与 v0522 分派
  scope:
    framework: sglang
    branch: cr1
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - layer-cr1
  - layer-cr1-w4a8
  - layer-cr1-context
  - kernels-cr1
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py:442-510
  note: cr1 固定提交 5e6ce8f9 经 GitHub 文件接口核对：layer.py:199-210/442-510、116-145 与 ep_moe_kernels.py:3041-3074；normal W4A8 经 forward_normal/ContinuousGroupedGEMM，函数名 grouped_gemm_triton 不能证明执行 Triton kernel。远程源码已核对，非维护者批准或实机验证。
  operator_usages:
  - operator: grouped-gemm
    relation: calls
    locator: python/sglang/srt/layers/moe/ep_moe/layer.py:442-510
    note: normal W4A8 经 forward_normal 调用 ContinuousGroupedGEMM；仅记录显式使用关系，不定义 operator 契约或变体。
- id: v0522-normal-predicate
  kind: code
  section: cr1 与 v0522 分派
  scope:
    framework: sglang
    branch: v0522
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - layer-0522
  - utils-0522
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py:201-211
  note: JIT DeepGEMM 打开且量化配置为 Fp8/CompressedTensors/W8A8Int8/Mxfp4Config 时，deprecate_flag 由 use_modern_deepep_normal_path() 决定；该谓词要求 deepep 且 normal。
- id: v0522-w4a8-layer-path
  kind: code
  section: cr1 与 v0522 分派
  scope:
    framework: sglang
    branch: v0522
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - layer-0522
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py:445-513
  note: forward_normal 中 CompressedTensorsW4A8Int8MoEMethod 选择 packed 权重 w13/w2，并把 seg_indptr 与 use_int4_w4a8 传入 runner。
- id: v0522-w4a8-kernel-contract
  kind: code
  section: cr1 与 v0522 分派
  scope:
    framework: sglang
    branch: v0522
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - kernels-0522
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py:2981-3013
  note: use_int4_w4a8 分支要求 scale_b 为 FP32 [batch_size,N,1]、输出 BF16 [M,N]；M==0 提前返回是 SGLang W4A8 wrapper 在参数检查后的行为，非 MCTlass SDK 保证；非空且满足约束时构造并调用 ContinuousGroupedGEMM，不证明局部空组或设备后端。
  operator_usages:
  - operator: grouped-gemm
    relation: calls
    locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py:2981-3013
    note: 非空且满足约束时构造并调用 ContinuousGroupedGEMM；仅记录显式使用关系，不定义 operator 契约或变体。
- id: v0522-int8-switch
  kind: declaration
  section: 开关声明
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - env-0522
  locator: python/sglang/srt/environ.py:1077
  note: 0522 声明 SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT=EnvBool(False)；声明本身不能证明 W4A8 normal 路径使用它。
- id: cr1-int8-switch-absence
  kind: code
  section: 开关声明
  scope:
    framework: sglang
    branch: cr1
    platforms: unknown
  evidence:
  - env-cr1
  locator: python/sglang/srt/environ.py
  note: cr1 environ.py（blob 711c0c2ec4e3eb1f95a4c3cc7d85fcf25bd5e337）经 GitHub 文件接口核对，文件内没有 SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT；远程源码已核对，不代表维护者批准或运行路径结论。
---
## cr1 与 v0522 分派

0522（dab23465，本地已验证）：normal 现代契约谓词与 W4A8 路径见 `layer.py:201-211`、`445-513`、`ep_moe_kernels.py:2981-3013`。

cr1（5e6ce8f9，远程源码已核对；本地克隆缺提交）：GitHub 固定原文核对 normal W4A8 经 `forward_normal` 到 `ContinuousGroupedGEMM`（`layer.py:442-510`、`ep_moe_kernels.py:3041-3074`）；远程核对不构成维护者批准或实机验证。

开关声明见 [normal-int8-flag](normal-int8-flag.md)。

## 开关声明

0522 本地验证声明 `SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT = EnvBool(False)`；cr1 固定原文（远程核对）无同名变量。见 [normal-int8-flag](normal-int8-flag.md)。

## 约束与证据边界

normal 路径约束：正常路径依赖 JIT DeepGEMM 与量化类；W4A8 normal 在 `--moe-runner-backend auto|triton` 可达，LL W4A8 是另一条 masked kernel；未提供部署包和 profiler 时不推断设备实际执行。

## 限制

- cr1 固定提交 5e6ce8f9 的源码经 GitHub 文件接口远程核对（快照 verified_remote）；本地克隆缺该提交，离线 restore 不可用；覆盖范围仅限已独立复核的 4 个旧范围：layer.py:199-210、442-510、116-145 与 ep_moe_kernels.py:3041-3074，以及 environ.py 无该变量；不构成维护者批准或实机验证。
- 声明 SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT 不证明 W4A8 运行路径使用它。
- 未提供部署包/profiler；C550/C600U 未实机验证，结论停在代码/接口层。

