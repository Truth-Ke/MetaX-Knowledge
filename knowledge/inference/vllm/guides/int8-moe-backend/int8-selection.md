---
type: Guide
title: vLLM-MetaX（MACA fork，pin 2b99eff7）INT8 MoE 后端选择：优先级、显式映射与 DeepGEMM 门控
description: 基于 vLLM-MetaX MACA fork 固定提交 2b99eff7 说明 Int8MoeBackend 优先级、map_int8_backend 支持值、batched 激活格式转换、DeepGEMM 双环境变量门控及无支持后端时的错误；平台 scope 为 unknown。
tags:
- task.implementation
- task.optimization
- topic.quantization
- topic.operators
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-21'
sources:
- key: int8-priority
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L37-L96
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L37-L96
  role: implementation
- key: int8-select
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L99-L204
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L99-L204
  role: implementation
aliases:
- vLLM-MetaX INT8 MoE 后端
- vllm-metax-int8-moe-backend
- Int8MoeBackend selection
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: priority
  kind: code
  section: 后端优先级
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - int8-priority
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L37-L96
  note: Int8MoeBackend 枚举含 TRITON、DEEPGEMM、BATCHED_DEEPGEMM、BATCHED_TRITON；优先级列表固定为 [TRITON, BATCHED_TRITON, BATCHED_DEEPGEMM]；kernel 分别映射 TritonExperts、BatchedTritonExperts、BatchedDeepGemmExperts。仅 MACA fork pin 源码，platform scope unknown。
- id: explicit
  kind: code
  section: 显式后端
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - int8-select
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L99-L165
  note: map_int8_backend 只接受 triton、batched_triton、batched_deepgemm 三个字符串，其他值抛 ValueError；显式 moe_backend 非 auto 时先用 kernel_cls.is_supported_config 检查，不支持抛 ValueError("... does not support ...")；激活格式为 BatchedExperts 时 TRITON 会升级为 BATCHED_TRITON；映射表不产出 DEEPGEMM，且 backend_to_kernel_cls 无 DEEPGEMM 分支，故 DEEPGEMM 枚举在显式映射路径不可达。
- id: deepgemm-gate
  kind: code
  section: DeepGEMM 门控
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - int8-select
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L167-L182
  note: auto 路径中若 VLLM_USE_DEEP_GEMM 未显式设置则从候选移除 BATCHED_DEEPGEMM；若设置了 VLLM_USE_DEEP_GEMM 或 VLLM_MOE_USE_DEEP_GEMM 但两者不是同时为真也移除；两者都为真时要求 use_batched_activation_format 为真（否则 ValueError 仅支持 batched activation format），并直接选 BATCHED_DEEPGEMM 检查支持。
- id: fallback
  kind: code
  section: 回退与错误
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - int8-select
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L184-L204,L104-L107
  note: auto 路径仅在 DeepGEMM env 门控未走直接分支（VLLM_USE_DEEP_GEMM 未设置或仅一个开关为真而移除 BATCHED_DEEPGEMM）时按 [TRITON, BATCHED_TRITON, BATCHED_DEEPGEMM] 顺序尝试 is_supported_config，全部不支持抛 NotImplementedError 并提示设 VLLM_LOGGING_LEVEL=DEBUG；若两 env 都为真则直接检查 BATCHED_DEEPGEMM：非 batched activation format 抛 ValueError，不支持时 _return_or_raise 抛 ValueError，不会回退 TRITON/BATCHED_TRITON；注释声明运行时仍可能 shape-specific fallback。
---
# vLLM-MetaX（MACA fork，pin 2b99eff7）INT8 MoE 后端选择：优先级、显式映射与 DeepGEMM 门控

本卡固定 `vLLM-MetaX` MACA fork 提交 `2b99eff74caa80616ad5b9afd20502b34b194ed1`；平台 scope 记为 `unknown`：源码 pin 说明 MACA 插件门控逻辑，不按 SKU 声明可用性或性能，也不以 `c500` 或 `any` 穿过平台过滤。

## 后端优先级

`Int8MoeBackend` 枚举包含 `TRITON`、`DEEPGEMM`、`BATCHED_DEEPGEMM`、`BATCHED_TRITON`，但 `_get_priority_backends` 返回的 auto 候选顺序为 `[TRITON, BATCHED_TRITON, BATCHED_DEEPGEMM]`；`backend_to_kernel_cls` 分别映射到 `TritonExperts`、`BatchedTritonExperts`、`BatchedDeepGemmExperts`，未知后端抛 `ValueError`（[int8.py:37-81](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L37-L96)）。`map_int8_backend` 只接受 `"triton"`、`"batched_triton"`、`"batched_deepgemm"` 三个输入值，其他值抛 `ValueError` 列出预期键（[int8.py:84-96](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L84-L96)）。

## 显式后端

`select_int8_moe_backend(config, weight_key=kInt8StaticChannelSym, activation_key=kInt8DynamicTokenSym)` 先按 `config.use_batched_activation_format` 选择 `FusedMoEActivationFormat.BatchedExperts` 或 `Standard`。当 `config.moe_backend != "auto"` 时，映射为 `Int8MoeBackend`；若激活格式是 `BatchedExperts`，`DEEPGEMM` 会改为 `BATCHED_DEEPGEMM`、`TRITON` 改为 `BATCHED_TRITON`（注意映射表本身不产出 `DEEPGEMM`）。随后 `_return_or_raise` 遍历该后端的 kernel 类调用 `is_supported_config(...)`，支持则记录日志并返回，不支持则抛 `ValueError` + 首个失败原因（[int8.py:99-165](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L99-L204)）。

## DeepGEMM 门控

auto 路径对 `BATCHED_DEEPGEMM` 的门控（[int8.py:167-182](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L167-L182)）：

- 若 `envs.is_set("VLLM_USE_DEEP_GEMM")` 为假，从候选列表移除 `BATCHED_DEEPGEMM`。
- 若设置了 `VLLM_USE_DEEP_GEMM` 或 `VLLM_MOE_USE_DEEP_GEMM` 但 `VLLM_USE_DEEP_GEMM` 或 `VLLM_MOE_USE_DEEP_GEMM` 任一为假，也移除。
- 只有当两个变量都为真时进入 DeepGEMM：若激活格式不是 `BatchedExperts`，抛 `ValueError("Only batched activation format is supported for DeepGEMM backend, ...")`；否则直接选 `BATCHED_DEEPGEMM` 并走支持性检查。

## 回退与错误

若 DeepGEMM env 门控未走直接分支（`VLLM_USE_DEEP_GEMM` 未设置，或仅设置其中一个开关导致 `BATCHED_DEEPGEMM` 被移除），auto 路径按 `[TRITON, BATCHED_TRITON, BATCHED_DEEPGEMM]` 顺序逐一尝试 kernel 类的 `is_supported_config(...)`，成功即返回并记录日志，失败只记 debug 原因；全部不支持时抛 `NotImplementedError`，信息包含 `weight_key/activation_key` 并提示设置 `VLLM_LOGGING_LEVEL=DEBUG`。若两个 env 都为真，则直接走 `BATCHED_DEEPGEMM`：非 batched activation format 抛 `ValueError`；`_return_or_raise` 不支持时也抛 `ValueError`，不会回退到 TRITON/BATCHED_TRITON。文档字符串说明选定后运行时仍可能有 shape-specific fallback（[int8.py:184-204](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L184-L204)、[int8.py:104-107](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L104-L107)）。

## 边界

- 仅静态核对 `vLLM-MetaX@2b99eff7`；未运行 INT8 MoE 部署或验证各 expert 的 is_supported_config 条件。
- 未检查 int8_w8a16 与 int8_w8a8 量化配置构造及显式 backend="deepgemm"（不在 map_int8_backend 表中）的实际表现。
- 平台 scope 为 `unknown`：不声明任何 SKU 上的后端选择结果；上游编译配置见 [上游 vLLM 的 torch.compile 集成](../torch-compile.md)。

## 相关卡

- [W4A8 masked MoE](../w4a8-moe/w4a8-masked-moe.md)
- [平台配置钩子](../platform-hooks/platform-config.md)
- [DeepEP 分块调度](../../../shared/concepts/ep-dispatch-chunking/chunked-deepep.md)
- [上游 vLLM 的 torch.compile 集成](../torch-compile.md)
