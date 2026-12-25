---
type: Concept
title: 有界 DeepEP dispatch/combine 分块：空 rank 参与、共享专家只算一次
description: 把超长 MoE token 维按固定 chunk 切块调用 DeepEP，所有 EP rank 发相同次数集合通信，空 rank 用 1-token 占位；共享专家只在首块计算，结果按原切片回填；附 vLLM-MetaX 实现。
tags:
- task.design
- task.optimization
- topic.parallelism
- topic.data_movement
- topic.operators
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: chunk-fn
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/deepep_chunking.py#L1-L56
  locator: vllm_metax/model_executor/layers/fused_moe/deepep_chunking.py#L1-L56
  role: implementation
- key: chunk-caller
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L236-L269
  locator: vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L236-L269
  role: implementation
- key: chunk-limit
  snapshot: vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L84-L99
  locator: vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L84-L99
  role: implementation
aliases:
- DeepEP 分块调度
- ep-dispatch-chunking
- bounded deepep dispatch combine chunks
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: generic-rule
  kind: code
  section: 通用规则
  scope:
    framework: vllm
    platforms: unknown
  evidence:
  - chunk-fn
  note: 当 max_tokens > chunk_size 时，不一次提交全部 token，而是按 range(0, max_tokens, chunk_size) 分块调用 kernel.apply，且只把本地实际切片结果写回 result[start:end]；若 max_tokens<=chunk_size 则直接整批调用。分块只作用于 token 无关的 MoE 计算，attention 与 scheduler 仍持有完整（含多模态）前缀。
- id: empty-rank
  kind: code
  section: 空 rank 参与
  scope:
    framework: vllm
    platforms: unknown
  evidence:
  - chunk-fn
  note: 循环以 max_tokens（跨 DP rank 的最大 token 数）为界而非本地 x.shape[0]；本地已无 token 的 rank 在后续块构造 1 行全零 hidden、全零 topk_weights、topk_ids=-1 的占位输入并照常 kernel.apply，保证所有 EP rank 发出相同次数的 dispatch/combine；若存在 source_packed_dispatch dummy carrier，则在 transport_override 下调用。
- id: shared-once
  kind: code
  section: 共享专家只算一次
  scope:
    framework: vllm
    platforms: unknown
  evidence:
  - chunk-fn
  note: shared_experts 与 shared_experts_input（缺省为完整 x）只在 start==0 的 options 中传入，后续块传 None，因此共享专家只对原始完整输入计算一次并保留其输出缓存给外层 MoE runner；结果按本地切片 copy_ 回 result。
- id: caller-bounds
  kind: code
  section: 调用方上界
  scope:
    framework: vllm
    platforms: unknown
  evidence:
  - chunk-caller
  - chunk-limit
  note: CompressedTensorsW4A8Int4MoEMethod.apply 在 DeepEP LL 下读取 forward_context.dp_metadata，max_tokens 取 num_tokens_across_dp_cpu.max()（无 forward context/metadata 时回退 x.shape[0]），chunk_size 用 self.moe.max_num_tokens；而 W4A8 LL 初始化时已把 max_num_tokens 截断到不超过 128，因此 W4A8 LL 路径单块上限不超过 128 token。
---
# 有界 DeepEP dispatch/combine 分块：空 rank 参与、共享专家只算一次

## 通用规则

`apply_chunked_deepep(kernel, x, topk_weights, topk_ids, max_tokens, chunk_size, kwargs)` 的 docstring 明确：所有 EP rank 必须发出相同数量的有界 dispatch/combine 调用；attention 和 scheduler 保留完整的多模态前缀，只有 token 无关的 MoE 计算被分块；共享专家跑在原始输入上一次，并把输出缓存留给外层 MoE runner（[deepep_chunking.py:10-18](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/deepep_chunking.py#L10-L18)）。实现上当 `max_tokens <= chunk_size` 时直接调 `kernel.apply(x, topk_weights=topk_weights, topk_ids=topk_ids, **kwargs)`；否则先 `result = torch.empty_like(x)`，再 `for start in range(0, max_tokens, chunk_size)` 分块处理并只对本地存在的切片 `result[start:end].copy_(value)`（[deepep_chunking.py:19-27](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/deepep_chunking.py#L19-L27)、[deepep_chunking.py:54-56](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/deepep_chunking.py#L54-L56)）。

## 空 rank 参与

循环上界是跨 rank 的 `max_tokens`，而 `local = x.shape[0]` 只决定本 rank 是否有真实 token。对 `start < local` 的块，切片 `x[start:end]`、`topk_weights[start:end]`、`topk_ids[start:end]`；对已经超过本地 token 数的后续块（`start >= local`），仍构造一个 1 行占位输入：`hidden` 用 `x.new_zeros((1, x.shape[-1]))`，`topk_weights` 用全零，`topk_ids` 用 `-1`，然后照常调用 `kernel.apply`，这样负载很轻或空 rank 不会缺席 EP 集合通信（[deepep_chunking.py:28-37](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/deepep_chunking.py#L28-L37)）。当 `source_packed_dispatch.dummy_carrier_for_active_scope()` 返回非空 carrier 时，占位块在那个 carrier 的 `transport_override` 上下文中调用，否则直接调用（[deepep_chunking.py:41-53](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/deepep_chunking.py#L41-L53)）。

## 共享专家只算一次

每一块的 `options = dict(kwargs)`，但只在 `start == 0` 时把 `shared_experts` 与 `shared_experts_input` 放回 options，其他块都设为 `None`；`shared_input` 若调用方未提供则默认使用完整 `x`。因此共享专家不会按 chunk 重复计算，而是只对原始完整输入执行一次；同时分块结果只覆盖本地实际 token 范围，不把占位行写回 `result`（[deepep_chunking.py:22-26](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/deepep_chunking.py#L22-L26)、[deepep_chunking.py:38-40](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/deepep_chunking.py#L38-L40)、[deepep_chunking.py:54-56](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/deepep_chunking.py#L54-L56)）。

## 调用方上界

在 vLLM-MetaX 的 `CompressedTensorsW4A8Int4MoEMethod.apply` 中，进入 `use_deepep_ll_kernels` 分支后从 `forward_context.dp_metadata` 取 `max_tokens = int(metadata.num_tokens_across_dp_cpu.max().item())`（无 forward context 或 metadata 时回退 `x.shape[0]`），再调用 `apply_chunked_deepep(self.moe_kernel, x, topk_weights, topk_ids, max_tokens, self.moe.max_num_tokens, dict(...))`，把 packed w1/w2、activation、global_num_experts、expert_map、apply_router_weight_on_input、shared_experts 与 shared_experts_input 传入（[compressed_tensors_moe_w4a8_int4.py:236-269](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L236-L269)）。同一方案的 `__init__` 在 DeepEP LL 下已把 `self.moe.max_num_tokens = min(self.moe.max_num_tokens, 128)`，所以 W4A8 LL 路径的 chunk 上限不超过 128 token（[compressed_tensors_moe_w4a8_int4.py:85-99](https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/compressed_tensors_moe/compressed_tensors_moe_w4a8_int4.py#L85-L99)）。

## 边界

- 仅静态核对 vLLM-MetaX 2b99eff7；未运行 EP 多卡通信，未验证 dummy carrier 选择与跨 rank 同步。
- 其他使用 apply_chunked_deepep 的专家/内核路径未逐一核查；除 W4A8 Int4 外是否调用未确认。

## 相关卡

- [vLLM-MetaX W4A8 masked MoE](../../../vllm/guides/w4a8-moe/w4a8-masked-moe.md)
- [INT8 MoE 后端选择](../../../vllm/guides/int8-moe-backend/int8-selection.md)
- [Token 分派](../moe/token-dispatch.md)
- [MoE 流水线](../moe/moe-pipeline.md)
