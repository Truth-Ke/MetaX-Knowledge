---
type: Guide
title: SGLang v0522 DeepEP normal W4A8：路径判定、前向与张量契约
description: 按固定 0522 源码梳理 DeepEP normal 的现代路径判定、CompressedTensors W4A8 权重/运行器约束、forward_normal 数据流与 grouped_gemm 张量断言。
tags:
- task.implementation
- task.lookup
- topic.quantization
- topic.operators
- topic.data_movement
- topic.parallelism
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: normal-predicate
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/utils.py#L658-L675
  locator: python/sglang/srt/layers/moe/utils.py#L658-L675
  role: implementation
- key: layer-init
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L187-L245
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py#L187-L245
  role: implementation
- key: layer-runner
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L100-L148
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py#L100-L148
  role: implementation
- key: layer-forward
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L445-L583
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py#L445-L583
  role: implementation
- key: dispatch-align
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L760-L802
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L760-L802
  role: implementation
- key: combine-buffer
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L804-L850
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L804-L850
  role: implementation
- key: kernel-contract
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L2981-L3013
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py#L2981-L3013
  role: implementation
- key: scheme-config
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py#L42-L166
  locator: python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py#L42-L166
  role: implementation
- key: scheme-apply
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py#L188-L220
  locator: python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py#L188-L220
  role: implementation
- key: env-flag
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1073-L1080
  locator: python/sglang/srt/environ.py#L1073-L1080
  role: implementation
- key: env-deepgemm
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1252-L1258
  locator: python/sglang/srt/environ.py#L1252-L1258
  role: implementation
aliases:
- SGLang DeepEP normal W4A8
- sglang-deepep-normal-w4a8
- DeepEP normal INT4 W4A8
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: path-predicate
  kind: code
  section: 路径判定
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - normal-predicate
  - layer-init
  - env-deepgemm
  note: 仅当前置 deepep_v2/humming/_use_aiter/_is_npu 分支均未命中，且 JIT DeepGEMM 为真、量化配置为 Fp8/CompressedTensors/W8A8Int8（或 Mxfp4）时，deprecate_flag = not use_modern_deepep_normal_path()；JIT DeepGEMM 下其它量化配置走 else 置 deprecate_flag=False；谓词要求 a2a 后端 deepep 且 deepep_mode=normal，异常返回 False；SGLANG_ENABLE_JIT_DEEPGEMM 默认 False。
- id: w4a8-scheme
  kind: code
  section: W4A8 方案
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - scheme-config
  - env-flag
  note: CompressedTensorsW4A8Int8MoEMethod 要求权重 CHANNEL 量化、激活 TOKEN 动态量化，否则报错；创建打包权重 w13_weight_packed int32 [E,2I,H/8]、w2_weight_packed [E,H,I/8] 与 FP32 per-channel scale；SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT 默认 False。
- id: scheme-runner
  kind: code
  section: 方案运行器
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - scheme-config
  - scheme-apply
  note: create_moe_runner 把请求后端映射为 DEEP_GEMM 或 TRITON；DEEP_GEMM 要求 a2a deepep 且 deepep_mode=low_latency，否则 ValueError；apply_weights 在 Triton 路径传 packed 权重与 use_int4_w4a8=True。
- id: forward-normal
  kind: code
  section: normal 前向
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - layer-forward
  - layer-runner
  note: forward_normal 断言 activation=="silu" 且 quant_method 非空；scheme 为 CompressedTensorsW4A8Int8MoEMethod 时选择 packed 权重；GroupedGemmRunner(use_flashinfer=False) 调 grouped_gemm_triton 做 gate/up GEMM、fused_silu_mul_dq_reorder_quant 做 SiLU 与再量化、down GEMM；空 token 输入跳过 GEMM。
  operator_usages:
  - operator: grouped-gemm
    relation: calls
    locator: python/sglang/srt/layers/moe/ep_moe/layer.py#L445-L583
    note: forward_normal 根据 use_int4_w4a8 选择 packed 权重，经 GroupedGemmRunner/grouped_gemm_triton 执行 gate/up 与 down 两次 grouped GEMM；仅记录显式调用关系，不证明具体设备内核或性能。
- id: kernel-contract
  kind: code
  section: GEMM 张量契约
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - kernel-contract
  note: use_int4_w4a8 分支要求 a 2D、b 3D、scale_b 形状 (batch,N,1) 且 FP32、c 为 [M,N] BF16、seg_indptr/weight_indices 非空；M==0 直接返回；scale_a 为 None 时 a 必须 BF16 并做 scaled_int8_quant，否则 a 为 int8 且 scale_a 为 [M,1] FP32；b 视为 quint4x2 后调用 ContinuousGroupedGEMM。
  operator_usages:
  - operator: grouped-gemm
    relation: calls
    locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py#L2981-L3013
    note: use_int4_w4a8 分支在约束通过且 M>0 时构造并调用 ContinuousGroupedGEMM；仅记录显式调用关系，不定义 operator 契约或变体。
- id: dispatch-combine
  kind: code
  section: 调度与合并边界
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - dispatch-align
  - combine-buffer
  note: normal dispatch 的 expert_alignment 仅在 JIT DeepGEMM 且非现代 normal 路径时为 128，现代路径为 1；combine_a 的 inplace_moe_output 由 INT8 开关、JIT DeepGEMM+非现代路径、aiter/NPU 决定，非 inplace 时按 src2dst 建 per-token buffer 并做 post-reorder。
---
# SGLang v0522 DeepEP normal W4A8：路径判定、前向与张量契约

## 路径判定

`DeepEPMoE.__init__` 先处理 deepep_v2、humming、`_use_aiter`、`_is_npu` 等分支（这些分支直接把 `deprecate_flag` 置 True）；若均未命中且 `deep_gemm_wrapper.ENABLE_JIT_DEEPGEMM` 为真，当量化配置是 `Fp8Config`、`CompressedTensorsConfig`、`W8A8Int8Config` 或 `Mxfp4Config` 时设置 `self.deprecate_flag = not use_modern_deepep_normal_path()`，其它量化配置走 `else` 置 `False`（[layer.py:187-245](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L187-L245)）。现代 normal 路径契约见谓词文档字符串：`forward_impl -> dispatcher.dispatch -> run_moe_core -> forward_normal`（[utils.py:658-675](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/utils.py#L658-L675)）。谓词 `use_modern_deepep_normal_path()` 只在 `get_moe_a2a_backend().is_deepep()` 且 `get_deepep_mode().is_normal()` 都成立时返回 True，异常一律返回 False（[utils.py:658-675](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/utils.py#L658-L675)）。`SGLANG_ENABLE_JIT_DEEPGEMM` 默认 False（[environ.py:1252-1258](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1252-L1258)）。

## W4A8 方案

`CompressedTensorsW4A8Int8MoEMethod` 要求 `weights.strategy == CHANNEL` 且 `input_activations.strategy == TOKEN`，否则抛 ValueError；输入必须动态（`static_input_scales` 为真会报错）。权重按 `pack_group=8` 打包为 int32：`w13_weight_packed` 形状 `[E, 2*I, H/8]`，`w2_weight_packed` 形状 `[E, H, I/8]`；`w13_weight_scale`/`w2_weight_scale` 为 FP32 `[E, 2I, 1]`/`[E, H, 1]`（[compressed_tensors_w4a8_int8_moe.py:42-166](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py#L42-L166)）。`SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT = EnvBool(False)`（[environ.py:1073-1080](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1073-L1080)）。

## 方案运行器

`create_moe_runner` 仅在请求后端为 `deep_gemm` 时选 `MoeRunnerBackend.DEEP_GEMM`，否则选 `TRITON`；若选到 DeepGEMM，必须同时满足 a2a 后端 deepep 且 `deepep_mode=low_latency`，否则抛 "W4A8 INT8 DeepGEMM requires --moe-a2a-backend deepep and --deepep-mode low_latency."（[compressed_tensors_w4a8_int8_moe.py:144-166](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py#L144-L166)）。`apply_weights` 在 Triton 路径把 packed 权重与 `use_int4_w4a8=True`、per-channel quant 和权重 scale 传入 `TritonMoeQuantInfo`；DeepGEMM 路径则把 packed 权重 view 成 `quint4x2` 并传 `DeepGemmMoeQuantInfo`（[compressed_tensors_w4a8_int8_moe.py:188-220](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a8_int8_moe.py#L188-L220)）。因此 normal W4A8 不能同时要求 `moe_runner_backend=deep_gemm`。

## normal 前向

`forward_normal` 解包 `dispatch_output` 得到 `hidden_states`、`reorder_topk_ids`、`seg_indptr`，断言 `quant_method` 非空且 `activation == "silu"`；当 `scheme` 是 `CompressedTensorsW4A8Int8MoEMethod` 时改取 `w13_weight_packed` 与 `w2_weight_packed`。`GroupedGemmRunner` 以 `use_flashinfer=False` 创建，`GroupedGemmRunner.forward` 直接转发 `grouped_gemm_triton(..., use_int4_w4a8=...)`（[layer.py:445-464](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L445-L464)、[layer.py:100-148](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L100-L148)）。`hidden_states.shape[0] > 0` 时执行第一次 GEMM（`batch_size=num_local_experts`、`weight_column_major=True`、`weight_indices=arange(num_local_experts)`、`scale_b` 取 `w13_weight_scale` 或 block quant 的 `w13_weight_scale_inv`）；若 `swiglu_limit` 非空先 clamp gate/up，再用 `fused_silu_mul_dq_reorder_quant` 产生 int8 `down_input` 与 FP32 `down_input_scale`，最后以同样参数执行 down GEMM（[layer.py:480-583](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L480-L583)）。空行会跳过两次 GEMM，但仍返回对应形状输出。

## GEMM 张量契约

`grouped_gemm_triton` 的 `use_int4_w4a8` 分支有一组硬断言：`a` 为 2D、`b` 为 3D、`scale_b` 形状 `(batch_size, N, 1)` 且 FP32、`c` 形状 `(M, N)` 且 BF16、`seg_indptr`/`weight_indices` 非空；`M == 0` 立即返回 `c`。`scale_a is None` 时要求 `a` 为 BF16 并调用 `scaled_int8_quant(a)`；否则要求 `a` 为 int8 且 `scale_a` 为 `(M, 1)` FP32。随后 `b.view(torch.quint4x2)`，把 `seg_indptr`、`weight_indices`、`m_num_tiles_indptr` 转 int32，构造 `ContinuousGroupedGEMM` 并计算 block size 与 tile indptr 后调用（[ep_moe_kernels.py:2981-3013](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L2981-L3013)）。

## 调度与合并边界

normal dispatch 的 `expert_alignment` 在 `ENABLE_JIT_DEEPGEMM and not use_modern_deepep_normal_path()` 时取 128，否则取 1（现代 normal 路径不做 128 对齐填充，避免浪费）（[deepep.py:760-802](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L760-L802)）。`combine_a` 的 `inplace_moe_output` 为真当且仅当 `not SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT`，或 `ENABLE_JIT_DEEPGEMM and not use_modern_deepep_normal_path()`，或 `_use_aiter`，或 `_is_npu`；为真时直接把 `hidden_states` 交给 combine，否则按 `src2dst`/`router_topk` 分配 per-token buffer 并运行 `deepep_post_reorder_triton_kernel`（[deepep.py:804-850](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L804-L850)）。

## 边界

- 仅静态核对 dab23465（v0522）；未在 MACA 上运行，不证明设备执行、性能或数值精度。
- 未验证所有压缩张量 checkpoint 载入形状与 GroupedGemmRunner 设备后端；cr1 差异见既有契约卡。
- 该 W4A8 走 normal 路径；low-latency W4A8 与 vLLM-MetaX 的 masked W4A8 是不同实现。

## 相关卡

- [DeepEP-v1 normal 调度契约](../../capabilities/deepep-normal-contract.md)
- [MACA MoE 分派指南](../maca-moe-dispatch.md)
- [vLLM-MetaX W4A8 masked MoE](../../../vllm/guides/w4a8-moe/w4a8-masked-moe.md)
- [MoE token 调度](../../../shared/concepts/moe/token-dispatch.md)
