---
type: Guide
title: vLLM-MetaX（MACA fork，pin 2b99eff7）W4A8 Int4 MoE：DeepEP LL 启用条件、masked 专家约束与张量契约
description: 基于 vLLM-MetaX MACA fork 固定提交 2b99eff7 说明 CompressedTensorsW4A8Int4MoEMethod 的权重量化、DeepEP LL 门控、BatchedW4A8DeepGemmExperts 约束、apply 数据流与分块调用入口；平台 scope 为 unknown。
tags:
- task.implementation
- task.lookup
- topic.quantization
- topic.operators
- topic.parallelism
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-21'
sources:
- key: w4a8-method
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L36-L100
  locator: vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L36-L100
  role: implementation
- key: w4a8-weights
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L101-L190
  locator: vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L101-L190
  role: implementation
- key: w4a8-apply
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L215-L283
  locator: vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L215-L283
  role: implementation
- key: masked-expert
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/batched_w4a8_deep_gemm_moe.py#L24-L70
  locator: vllm_metax/model_executor/layers/fused_moe/experts/batched_w4a8_deep_gemm_moe.py#L24-L70
  role: implementation
- key: masked-apply
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/batched_w4a8_deep_gemm_moe.py#L72-L164
  locator: vllm_metax/model_executor/layers/fused_moe/experts/batched_w4a8_deep_gemm_moe.py#L72-L164
  role: implementation
- key: w4a8-env
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/envs.py#L109-L127
  locator: vllm_metax/envs.py#L109-L127
  role: implementation
aliases:
- vLLM-MetaX W4A8 masked MoE
- vllm-metax-w4a8-moe
- BatchedW4A8DeepGemmExperts
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: method-scheme
  kind: code
  section: 方案与权重
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - w4a8-method
  - w4a8-weights
  locator: vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L36-L100,L101-L190
  note: CompressedTensorsW4A8Int4MoEMethod 要求激活为动态 per-token（TOKEN+dynamic）且权重 4-bit；打包 w13 [E,2I,H/8]、w2 [E,H,I/8] int32；权重 scale 统一分配 FP32（scale_dtype=float32）：per-channel（g=-1）为 [E,2I,1]/[E,H,1]，groupwise（g>0）为 [E,2I,H/g]/[E,H,I/g]，DeepEP LL 路径要求 per-channel（g!=-1 抛 NotImplementedError）；docstring 写 groupwise bf16 与代码不一致；加载后转置 scale 到 mctlass 格式并构造 kernel。
- id: ll-gate
  kind: code
  section: DeepEP LL 启用条件
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - w4a8-method
  locator: vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L84-L99
  note: 激活 use_deepep_ll_kernels 时要求 per-channel（group_size=-1）否则 NotImplementedError；要求 VLLM_USE_DEEP_GEMM 与 VLLM_MOE_USE_DEEP_GEMM 都为真否则 ValueError；随后 experts_cls 设为 BatchedW4A8DeepGemmExperts 且 self.moe.max_num_tokens = min(max_num_tokens, 128)。
- id: expert-constraints
  kind: code
  section: masked 专家约束
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - masked-expert
  locator: vllm_metax/model_executor/layers/fused_moe/experts/batched_w4a8_deep_gemm_moe.py#L24-L70
  note: BatchedW4A8DeepGemmExperts 仅支持权重 kInt4W4A8StaticChannelSym、激活 None 或 kInt8DynamicTokenSym、parallel config 必须 use_deepep_ll_kernels；构造时拒绝 non-int4_w4a8/block_shape、非 BF16 in_dtype、非对称权重（zp）、任意 bias 以及 SILU/SWIGLUSTEP 之外的 activation。
- id: apply-contract
  kind: code
  section: 应用张量契约
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - masked-apply
  locator: vllm_metax/model_executor/layers/fused_moe/experts/batched_w4a8_deep_gemm_moe.py#L72-L164
  note: apply 断言 hidden_states 为 contiguous int8、counts 为 int32 (e,)、w1 int32 (e,n,k//8)、w2 int32 (e,k,intermediate//8)、output BF16 (e,m,k)、a2_scale 为 None；用 normalize_channel_scales 校验 per-channel scale 数量为 e*n 并reshape (e,n,1) FP32；两次调用 m_grouped_gemm_int8_int4_bf16_nt_masked(backend="mctlassEx")，可选 fast compact 路径或逐行 activation+量化+pack。
- id: chunking-hook
  kind: code
  section: 分块调用入口
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - w4a8-apply
  - w4a8-env
  locator: vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L215-L283; vllm_metax/envs.py#L109-L127
  note: apply 在 DeepEP LL 下读取 forward_context.dp_metadata，max_tokens 取 num_tokens_across_dp_cpu.max()（无 metadata 时取 x.shape[0]），再以 chunk_size=moe.max_num_tokens 调 apply_chunked_deepep；方法级 activation 允许 SILU/SWIGLUOAI/SWIGLUSTEP，而 expert 仅 SILU/SWIGLUSTEP（SWIGLUOAI 会被 expert 拒绝）；VLLM_METAX_MASKED_INT8_MOE 默认 True，VLLM_METAX_NATIVE_MASKED_ACT 默认 False。
---
# vLLM-MetaX（MACA fork，pin 2b99eff7）W4A8 Int4 MoE：DeepEP LL 启用条件、masked 专家约束与张量契约

本卡固定 `vLLM-MetaX` MACA fork 提交 `2b99eff74caa80616ad5b9afd20502b34b194ed1`；平台 scope 记为 `unknown`：源码 pin 说明 MACA 插件量化/masked 路径，不按 SKU 声明数值或性能，也不以 `c500` 或 `any` 穿过平台过滤。

## 方案与权重

`CompressedTensorsW4A8Int4MoEMethod` 的 docstring 说明 MACA 上 W4A8 为硬件支持，但权重按 int32 nibble 打包而非 int8 值，因此仍命名为 `W4A8Int4`；权重为 int4 packed int32 nibbles，激活为 FP32/BF16 动态 per-token 并在 kernel 内量化（[compressed_tensors_moe_w4a8_int4.py:36-47](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L36-L47)）。构造时要求 `input_quant.strategy == TOKEN` 且 `input_quant.dynamic`，权重 `num_bits == 4`，`group_size` 取 `weight_quant.group_size` 或 -1（channel-wise），`static_input_scales=False`（[compressed_tensors_moe_w4a8_int4.py:49-83](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L49-L83)）。`create_weights` 注册 `w13_weight_packed` 为 `[E, 2*IN, H//packed_factor]` int32、`w2_weight_packed` 为 `[E, H, IN//packed_factor]` int32，并注册 `w13_weight_scale`/`w2_weight_scale`；注意 docstring 与注释提到 groupwise bf16 scale，但代码中 `scale_dtype = torch.float32` 恒定：per-channel（`g=-1`）时 scale 形状为 `[E,2I,1]`/`[E,H,1]`，groupwise（`g>0`）时为 `[E,2I,H/g]`/`[E,H,I/g]`；DeepEP LL 路径要求 per-channel（[compressed_tensors_moe_w4a8_int4.py:101-171](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L101-L171)）。加载后 `process_weights_after_loading` 把两个 scale 转置为 mctlass 所需布局，并通过 `make_int8_moe_kernel(..., experts_cls=self.experts_cls)` 构造 `moe_kernel`（[compressed_tensors_moe_w4a8_int4.py:173-190](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L173-L190)）。

## DeepEP LL 启用条件

若 `moe_parallel_config.use_deepep_ll_kernels` 为真：`group_size != -1` 时抛 `NotImplementedError("DeepEP LL W4A8 requires per-channel weights")`；必须同时满足 `VLLM_USE_DEEP_GEMM` 与 `VLLM_MOE_USE_DEEP_GEMM` 为真，否则抛 `ValueError("W4A8 DeepEP LL requires VLLM_USE_DEEP_GEMM=1 and VLLM_MOE_USE_DEEP_GEMM=1")`。通过后 `experts_cls = BatchedW4A8DeepGemmExperts`，并把 `self.moe.max_num_tokens` 截断为不超过 128（[compressed_tensors_moe_w4a8_int4.py:84-99](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L84-L99)）。

## masked 专家约束

`BatchedW4A8DeepGemmExperts` 声明支持条件：`weight_key == kInt4W4A8StaticChannelSym` 且 `activation_key` 为 `None` 或 `kInt8DynamicTokenSym`；activation 仅 `SILU`/`SWIGLUSTEP`；parallel config 必须 `use_deepep_ll_kernels`（[batched_w4a8_deep_gemm_moe.py:30-44](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/batched_w4a8_deep_gemm_moe.py#L30-L44)）。构造函数再次强制检查：`quant_config.use_int4_w4a8` 为真且 `block_shape is None`（per-channel INT4 / per-token INT8）；`in_dtype == bfloat16`；`w1_zp/w2_zp` 为空（对称权重）；`w1_bias/w2_bias` 为空（不支持 bias）；activation 在 `SILU/SWIGLUSTEP` 内；否则分别抛对应 `ValueError`（[batched_w4a8_deep_gemm_moe.py:46-67](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/batched_w4a8_deep_gemm_moe.py#L46-L67)）。

## 应用张量契约

`apply` 的硬约束包括：`hidden_states.dtype == int8` 且 contiguous；`counts` 为 int32 且 shape `(e,)`；`w1` 为 int32 且 shape `(e, n, k//8)`；`w2` 为 int32 且 shape `(e, k, intermediate//8)`；`output` shape `(e, m, k)` 且 BF16；`a2_scale is None`（[batched_w4a8_deep_gemm_moe.py:90-100](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/batched_w4a8_deep_gemm_moe.py#L90-L100)）。`normalize_channel_scales(scales,e,n)` 要求 `scales.numel() == e*n` 并转为 contiguous FP32 后 reshape 为 `(e,n,1)`，否则抛 "W4A8 masked GEMM supports per-channel weight scales only"（[batched_w4a8_deep_gemm_moe.py:24-27](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/batched_w4a8_deep_gemm_moe.py#L24-L27)）。`apply` 会优先复用 `expert_tokens_meta.packed_input`，或在 fast 模式使用 `pack_valid_rows`/`activation_and_pack_compact`，否则逐行 `pack_per_token_int8` 并在中间激活后重新量化；两次 `m_grouped_gemm_int8_int4_bf16_nt_masked` 都传 `backend="mctlassEx"`，权重 view 为 uint8，scale 经 `normalize_channel_scales` 处理（[batched_w4a8_deep_gemm_moe.py:101-153](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/batched_w4a8_deep_gemm_moe.py#L101-L153)）。

## 分块调用入口

`CompressedTensorsW4A8Int4MoEMethod.apply` 断言 activation 属于 `SILU/SWIGLUOAI/SWIGLUSTEP` 且非 monolithic；在 DeepEP LL 下读取 `forward_context.dp_metadata`，把 `max_tokens` 取为 `num_tokens_across_dp_cpu.max()`（无 metadata 时取 `x.shape[0]`），再调用 `apply_chunked_deepep(self.moe_kernel, x, topk_weights, topk_ids, max_tokens, self.moe.max_num_tokens, ...)`（[compressed_tensors_moe_w4a8_int4.py:215-283](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L215-L283)）。注意方法级断言允许 `SWIGLUOAI`，但 `BatchedW4A8DeepGemmExperts` 仅支持 `SILU/SWIGLUSTEP`，非 LL 路径才由 Triton 专家处理。相关环境开关 `VLLM_METAX_MASKED_INT8_MOE` 默认 True，`VLLM_METAX_NATIVE_MASKED_ACT` 默认 False，`VLLM_METAX_SOURCE_PACKED_MOE` 默认 False（兼容旧别名 `VLLM_METAX_W4A8_SOURCE_PACKED_MOE`）（[envs.py:109-127](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/envs.py#L109-L127)）。

## 边界

- 仅静态核对 `vLLM-MetaX@2b99eff7`；未在 MACA 上运行或验证 mctlassEx masked GEMM 数值与性能。
- 未检查底层 masked_int8_moe pack/compact 内核与 source_packed_dispatch 传输细节。
- 该实现对 DeepEP low-latency masked 路径；SGLang normal W4A8 是另一实现。平台 scope 为 `unknown`：不声明任何 SKU 上的支持或数值结果。

## 相关卡

- [DeepEP 分块调度](../../../shared/concepts/ep-dispatch-chunking/chunked-deepep.md)
- [INT8 MoE 后端选择](../int8-moe-backend/int8-selection.md)
- [SGLang DeepEP normal W4A8](../../../sglang/guides/deepep-normal-w4a8/normal-w4a8-path.md)
- [平台配置钩子](../platform-hooks/platform-config.md)
- [上游 vLLM 的 torch.compile 集成](../torch-compile.md)
