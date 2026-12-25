---
type: Guide
title: vLLM-MetaX（MACA fork，pin 2b99eff7）注意力后端：优先级列表、有效性校验与显式选择回退
description: 基于 vLLM-MetaX MACA fork 固定提交 2b99eff7 说明 MLA/非 MLA 后端优先级、注册表映射、validate_configuration 过滤、block-size 警告及 ViT 后端边界；平台 scope 为 unknown。
tags:
- task.implementation
- task.optimization
- topic.attention
- topic.architecture
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-21'
sources:
- key: backend-priorities
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L83-L117
  locator: vllm_metax/platform.py#L83-L117
  role: implementation
- key: backend-valid
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L405-L445
  locator: vllm_metax/platform.py#L405-L445
  role: implementation
- key: backend-select
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L447-L556
  locator: vllm_metax/platform.py#L447-L556
  role: implementation
- key: backend-registry
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/registry.py#L9-L63
  locator: vllm_metax/v1/attention/registry.py#L9-L63
  role: implementation
aliases:
- vLLM-MetaX 注意力后端选择
- vllm-metax-attention-backend-selection
- attention backend priority
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: priority-list
  kind: code
  section: 优先级列表
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - backend-priorities
  locator: vllm_metax/platform.py#L83-L117
  note: use_mla 时优先级为 FLASHMLA、TRITON_MLA、FLASHMLA_SPARSE（CUTLASS_MLA/FLASHINFER_MLA/FLASH_ATTN_MLA 被注释）；非 MLA 时为 FLASH_ATTN、TRITON_ATTN、FLASHINFER、FLEX_ATTENTION、TURBOQUANT。仅 MACA fork pin 源码，platform scope unknown。
- id: validation
  kind: code
  section: 有效性校验
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - backend-valid
  locator: vllm_metax/platform.py#L405-L445
  note: get_valid_backends 按优先级导入 backend.get_class() 并调用 validate_configuration(device_capability, **attn_selector_config._asdict())；ImportError/OSError 记为不可用原因，其余非法原因一并记录；只返回通过的候选与优先级。
- id: selection
  kind: code
  section: 选择与回退
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - backend-select
  locator: vllm_metax/platform.py#L447-L556
  note: 显式 selected_backend 存在时只校验该项，非法或导入失败直接 raise ValueError；未指定时从有效候选中选 priority 最小者，无有效后端报 ValueError；指定 block_size 且高优先级后端仅因 "block_size not supported" 被排除时记告警；ViT 仅允许 FLASH_ATTN 与 TORCH_SDPA。
- id: registration
  kind: code
  section: 后端注册表
  scope:
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
    platforms: unknown
  evidence:
  - backend-registry
  locator: vllm_metax/v1/attention/registry.py#L9-L63
  note: registry 在导入时把 MINIMAX_M3_SPARSE/CUTLASS_MSA/TRITON_MSA 指到 MiniMaxM3SparseBackend，FLASHMLA/FLASHMLA_SPARSE/TRITON_MLA/FLASH_ATTN/FLASH_ATTN_DIFFKV/FLASHINFER/TRITON_ATTN/FLEX_ATTENTION/TURBOQUANT 指到 vllm_metax 对应后端类，并注册 MLA prefill FLASH_ATTN。
---
# vLLM-MetaX（MACA fork，pin 2b99eff7）注意力后端：优先级列表、有效性校验与显式选择回退

本卡固定 `vLLM-MetaX` MACA fork 提交 `2b99eff74caa80616ad5b9afd20502b34b194ed1`；平台 scope 记为 `unknown`：源码 pin 说明 MACA 插件选择逻辑，不按 SKU 声明可用性或性能，也不以 `c500` 或 `any` 穿过平台过滤。

## 优先级列表

`_get_backend_priorities` 是 `@cache` 函数，只根据 `use_mla` 分为两组固定顺序（[platform.py:83-112](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L83-L117)）：

- `use_mla=True`：`FLASHMLA` → `TRITON_MLA` → `FLASHMLA_SPARSE`；`CUTLASS_MLA`、`FLASHINFER_MLA`、`FLASH_ATTN_MLA` 被注释掉。
- `use_mla=False`：`FLASH_ATTN` → `TRITON_ATTN` → `FLASHINFER` → `FLEX_ATTENTION` → `TURBOQUANT`。

## 有效性校验

`get_valid_backends` 使用 `enumerate(backend_priorities)` 生成 priority 序号，对每个后端尝试 `backend.get_class()` 并调用 `backend_class.validate_configuration(device_capability=device_capability, **attn_selector_config._asdict())`。若导入或动态库加载抛 `ImportError/OSError`，把异常文本记为不可用原因；若返回非空 `invalid_reasons_i`，同样记入 `invalid_reasons[backend] = (priority, reasons)`，否则加入 `valid_backends_priorities`（[platform.py:405-445](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L405-L445)）。

## 选择与回退

`get_attn_backend_cls` 先取 `get_device_capability()`。若用户显式指定 `selected_backend`，只校验该后端：导入失败或 `validate_configuration` 返回非空都抛带原因的 `ValueError`，否则直接返回 `_backend_cls_path(backend_class)`（[platform.py:448-477](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L447-L556)）。未指定时调用 `get_valid_backends`：没有任何有效后端抛 `ValueError`；否则取 `min(valid_backends_priorities, key=priority)`。若设置了 `block_size`，且存在 priority 更小、仅因 `reasons == ["block_size not supported"]` 被排除的后端，会记录性能告警建议移除 `--block-size`（[platform.py:481-549](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L447-L556)）。ViT 注意力后端仅允许 `FLASH_ATTN` 和 `TORCH_SDPA`（[platform.py:551-556](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L447-L556)）。

## 后端注册表

`vllm_metax/v1/attention/registry.py` 在导入时预注册：`MINIMAX_M3_SPARSE`、遗留别名 `CUTLASS_MSA` 与 `TRITON_MSA` 都指向 `MiniMaxM3SparseBackend`；`FLASHMLA` → `MacaFlashMLABackend`、`FLASHMLA_SPARSE` → `MacaFlashMLASparseBackend`、`TRITON_MLA` → `MacaTritonMLABackend`、`FLASH_ATTN` → `MacaFlashAttentionBackend`、`FLASH_ATTN_DIFFKV` → `FlashAttentionDiffKVBackend`、`FLASHINFER` → `MacaFlashInferBackend`、`TRITON_ATTN` → `MacaTritonAttentionBackend`、`FLEX_ATTENTION` → `MacaFlexAttentionBackend`、`TURBOQUANT` → `MacaTurboQuantAttentionBackend`；MLA prefill 的 `FLASH_ATTN` 注册为 `MacaFlashAttnPrefillBackend`（[registry.py:9-63](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/registry.py#L9-L63)）。此外平台配置钩子强制 `mla_prefill_backend=FLASH_ATTN` 并关闭 cascade attention，见 [平台配置钩子](../platform-hooks/platform-config.md)。

## 边界

- 仅静态核对 `vLLM-MetaX@2b99eff7`；未加载具体后端类或验证各 validate_configuration 的真实拒绝条件。
- 各 Maca 后端实现和硬件能力映射（device capability）未在本卡展开；上游框架编译/平台机制见 [上游 vLLM 的 torch.compile 集成](../torch-compile.md)；通用分派概念见 [注意力后端分派](../../../shared/concepts/attention/attention-backend-dispatch.md)。
- 平台 scope 为 `unknown`：不声明 C500/C550/C600-U 上实际选中的后端。

## 相关卡

- [平台配置钩子](../platform-hooks/platform-config.md)
- [插件入口点](../plugin-registration/entrypoints.md)
- [上游 vLLM 的 torch.compile 集成](../torch-compile.md)
- [注意力后端分派](../../../shared/concepts/attention/attention-backend-dispatch.md)
