---
type: Guide
title: mcTriton 算子设计：Attention、MLA 与 KV Cache 布局
description: '固定源码驱动的 Attention/MLA/KV Cache 算子设计指南：vLLM decode_attention 的 MACA 专用 BLOCK 8/16、num_warps 1、grouped num_stages=1 与 split-KV（幂次 2、最小工作 512、SM*2 封顶）；unified_attention 的 TILE_SIZE 选择、64KiB 共享内存 stage 降级、TMA 拒绝与 2D/3D 路径；TritonMLA 后端 dtype/block-size/workspace 契约；DeepSeek V4 paged FP8 KV 布局（448+64 bytes、7+1 ue8m0）与分桶反量化；sparse prefill block-score 与 bitonic top-k；indexer/RoPE 量化插入与 KV store 的 FP8/MXFP4/INT8 布局；含 tile/grid/autotune 对比表；status draft，未上机复测。'
tags:
- task.design
- task.optimization
- topic.attention
- topic.kv_cache
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
aliases:
- mctriton attention mla kv cache design
- maca decode attention triton design
- vllm triton mla backend contract
- dsv4 paged kv dequantize triton
- sparse prefill block score triton
sources:
- key: vllm-decode-toggle
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/triton_decode_attention.py#L41-L44
  locator: vllm_metax/v1/attention/ops/triton_decode_attention.py
  role: implementation
- key: vllm-decode-attn
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/triton_decode_attention.py#L214-L285
  locator: vllm_metax/v1/attention/ops/triton_decode_attention.py
  role: implementation
- key: vllm-decode-grouped
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/triton_decode_attention.py#L478-L580
  locator: vllm_metax/v1/attention/ops/triton_decode_attention.py
  role: implementation
- key: vllm-decode-reduce
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/triton_decode_attention.py#L648-L690
  locator: vllm_metax/v1/attention/ops/triton_decode_attention.py
  role: implementation
- key: vllm-unified-attn
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/triton_unified_attention.py#L811-L1000
  locator: vllm_metax/v1/attention/ops/triton_unified_attention.py
  role: implementation
- key: vllm-unified-launch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/triton_unified_attention.py#L1050-L1160
  locator: vllm_metax/v1/attention/ops/triton_unified_attention.py
  role: implementation
- key: vllm-unified-td
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/triton_unified_attention.py#L869-L884
  locator: vllm_metax/v1/attention/ops/triton_unified_attention.py
  role: constraint
- key: vllm-triton-mla
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/backends/mla/triton_mla.py#L32-L58
  locator: vllm_metax/v1/attention/backends/mla/triton_mla.py
  role: implementation
- key: vllm-triton-mla-backend
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/backends/mla/triton_mla.py#L107-L158
  locator: vllm_metax/v1/attention/backends/mla/triton_mla.py
  role: implementation
- key: vllm-triton-mla-forward
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/backends/mla/triton_mla.py#L200-L354
  locator: vllm_metax/v1/attention/backends/mla/triton_mla.py
  role: implementation
- key: mcoplib-dsv4-layout
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dsv4_dequantize_k_cache_paged.py#L9-L32
  locator: mcoplib/triton_dsv4_dequantize_k_cache_paged.py
  role: implementation
- key: mcoplib-dsv4-launch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dsv4_dequantize_k_cache_paged.py#L79-L107
  locator: mcoplib/triton_dsv4_dequantize_k_cache_paged.py
  role: implementation
- key: mcoplib-dsv4-main
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dsv4_dequantize_k_cache_paged.py#L111-L214
  locator: mcoplib/triton_dsv4_dequantize_k_cache_paged.py
  role: implementation
- key: mcoplib-dsv4-split
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dsv4_dequantize_k_cache_paged.py#L216-L302
  locator: mcoplib/triton_dsv4_dequantize_k_cache_paged.py
  role: implementation
- key: mcoplib-flash-header
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_flash_attn_fwd_with_block_score.py#L1-L12
  locator: mcoplib/triton_flash_attn_fwd_with_block_score.py
  role: implementation
- key: mcoplib-flash-block
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_flash_attn_fwd_with_block_score.py#L197-L290
  locator: mcoplib/triton_flash_attn_fwd_with_block_score.py
  role: implementation
- key: mcoplib-flash-body
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_flash_attn_fwd_with_block_score.py#L340-L456
  locator: mcoplib/triton_flash_attn_fwd_with_block_score.py
  role: implementation
- key: mcoplib-flash-topk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_flash_attn_fwd_with_block_score.py#L469-L480
  locator: mcoplib/triton_flash_attn_fwd_with_block_score.py
  role: implementation
- key: mcoplib-flash-launch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_flash_attn_fwd_with_block_score.py#L605-L752
  locator: mcoplib/triton_flash_attn_fwd_with_block_score.py
  role: implementation
- key: mcoplib-indexer
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py#L111-L219
  locator: mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py
  role: implementation
- key: mcoplib-indexer-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py#L222-L420
  locator: mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py
  role: implementation
- key: mcoplib-rope-insert
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_rope_quant_insert_kernel.py#L29-L131
  locator: mcoplib/triton_rope_quant_insert_kernel.py
  role: implementation
- key: mcoplib-rope-insert-launch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_rope_quant_insert_kernel.py#L213-L347
  locator: mcoplib/triton_rope_quant_insert_kernel.py
  role: implementation
- key: sglang-store-cache
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/kvcache/triton_store_cache.py#L17-L169
  locator: python/sglang/kernels/ops/kvcache/triton_store_cache.py
  role: implementation
- key: sglang-store-indexer
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/kvcache/triton_store_cache.py#L172-L281
  locator: python/sglang/kernels/ops/kvcache/triton_store_cache.py
  role: implementation
claims:
- id: decode-attn-maca
  kind: code
  section: Decode Attention：MACA 专用 BLOCK/num_warps/num_stages 与 split-KV
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-decode-toggle
  - vllm-decode-attn
  - vllm-decode-grouped
  - vllm-decode-reduce
  locator: vllm_metax/v1/attention/ops/triton_decode_attention.py#L214-L285
  note: is_maca_ 硬编码 True；单头路径 BLOCK 64→8、kv_group_num!=1 时 num_warps 4→1、num_stages=2；grouped/MLA 路径 BLOCK 32→16、BLOCK_H=16、num_stages 2→1、num_warps=4 并传 scenario=mla；stage2 reduce 固定 BLOCK_DV=next_pow2(Lv)、num_warps=4、num_stages=2。
- id: unified-tile-smem
  kind: code
  section: Unified Attention：TILE_SIZE、共享内存 stage 降级与 TMA 拒绝
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-unified-attn
  - vllm-unified-launch
  - vllm-unified-td
  locator: vllm_metax/v1/attention/ops/triton_unified_attention.py#L931-L999
  note: TILE_SIZE prefill=32、decode=16（元素≥2 字节）或 32（fp8），Gemma3 固定 32；shared_memory_per_block<=64KiB 时 stage 2→1，512 宽 bf16 head 需裁 TILE 到 16；BLOCK_M=16 或 next_pow2(num_queries_per_kv)，BLOCK_Q=BLOCK_M//num_queries_per_kv；use_td=True 在 MACA 直接抛 NotImplementedError。
- id: triton-mla-contract
  kind: code
  section: TritonMLA 后端契约与 workspace 预留
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-triton-mla
  - vllm-triton-mla-backend
  - vllm-triton-mla-forward
  locator: vllm_metax/v1/attention/backends/mla/triton_mla.py#L32-L58
  note: TritonMLA 因 shmem 限制改用 Maca decode_attention；支持 fp16/bf16 与 auto/fp16/bf16/fp8/fp8_e4m3 KV，block size 必须为 16 的倍数；fp8 KV 需 ISA16+（映射 8.9+），bf16 KV 需 SM80+；workspace 预留 (max_decode_rows, q_num_heads, max_splits, kv_lora_rank+1) FP32。
- id: dsv4-kv-layout
  kind: code
  section: DeepSeek V4 KV 布局与分页反量化内核
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-dsv4-layout
  - mcoplib-dsv4-launch
  - mcoplib-dsv4-main
  - mcoplib-dsv4-split
  locator: mcoplib/triton_dsv4_dequantize_k_cache_paged.py#L9-L32
  note: per-token 为 448 fp8 nope + 64 bf16 rope = 576 字节 + 7 个 ue8m0 scale 补齐 8 字节；per-page 前段放 P*576 数据、后段放 P*8 scale；TILE_SIZE=64、7 个 scale tile；num_tokens<1536 用 2D split（8 列），否则 1D 整 token；scale 还原为 tl.exp2(scale_u8-127)。
- id: sparse-block-score
  kind: code
  section: Sparse prefill block score 与 in-kernel bitonic top-k
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-flash-header
  - mcoplib-flash-block
  - mcoplib-flash-body
  - mcoplib-flash-topk
  - mcoplib-flash-launch
  locator: mcoplib/triton_flash_attn_fwd_with_block_score.py#L197-L290
  note: flash_prefill_with_topk_index 仅支持 bf16/fp16 且 head_dim<=256；block-score 单配置 BSQ64/BSK32/nw2/ns3，要求 block_size%BLOCK_SIZE_K==0，score 支持 max/lse 与 Gumbel 噪声；top-k 内核 5 配置 BLOCK_SIZE_K 64..256，用 bitonic merge 取 topk 并处理 NaN 与 init/local 块掩码。
- id: indexer-rope-store-layout
  kind: code
  section: Indexer/RoPE 量化插入与 KV cache store 布局契约
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-indexer
  - mcoplib-indexer-kernel
  - mcoplib-rope-insert
  - mcoplib-rope-insert-launch
  - sglang-store-cache
  - sglang-store-indexer
  locator: mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py#L111-L219
  note: indexer K 核融合 k_norm→RoPE→量化→分页写，支持 FP8（单 fp32 scale）、MXFP4（32 元素块 + ue8m0，MACA 走软件 E2M1 打包）、INT8（整行单 scale）；RoPE 量化插入区分 paged fp8 584B、paged int8 576B 与 plain 512B 布局；sglang store_cache 处理 flashmla 576B slot（7 nope tile + rope tile）与 indexer 128 维 FP8 + fp32 scale。
gaps:
- 未在目标卡实测 attention/KV 内核的时延与数值；tile/autotune 结论来自源码默认值与注释。
- 未覆盖 vLLM 上游非 MACA 分支的完整 attention 变体（如纯 CUDA/XPU 路径）。
- 部分布局（如 DSV4 页对齐补齐、sglang preshuffle）依赖运行时端条件，缺少端到端一致性测试。
---

## 结论与适用边界

本卡覆盖 Attention/MLA/KV Cache 四类 mcTriton 算子：vLLM decode/unified attention、TritonMLA 后端、mcoplib 的 DSV4 paged KV 反量化、sparse prefill block-score/top-k，以及 indexer/RoPE 量化插入与 sglang KV store。所有行号对应 `maca-deepdive-vllm-metax-2b99eff7`、`maca-deepdive-mcoplib-39511c53`、`maca-deepdive-sglang-1c1ca8ba`；未上机复测，`status: draft`、`verify.unverified`。

## Decode Attention：MACA 专用 BLOCK/num_warps/num_stages 与 split-KV

`triton_decode_attention.py` 顶部把 `is_maca_ = True` 直接写死（`vLLM-metax/vllm_metax/v1/attention/ops/triton_decode_attention.py:41-44`），以下分支因此对所有部署生效：

| 路径 | BLOCK_N | BLOCK_H | BLOCK_DMODEL / DPE | num_warps | num_stages | grid | 证据 |
|------|---------|---------|--------------------|-----------|------------|------|------|
| 单头 `_decode_att_m_fwd` | 64 → 8 | — | next_pow2(Lk)/next_pow2(Lv) | 4；`kv_group_num!=1` 时 1 | 2 | `(batch, head_num, NUM_KV_SPLITS)` | `vLLM-metax/vllm_metax/v1/attention/ops/triton_decode_attention.py:214-285` |
| grouped / MLA `_decode_grouped_att_m_fwd` | 32 → 16 | 16 | MLA 时 `next_pow2(Lv)` 与 `next_pow2(Lk-Lv)`；非 MLA `next_pow2(Lk)`/0 | 4 | 2 → 1（并传 `scenario="mla"`） | `(batch, cdiv(head_num, min(BLOCK_H, kv_group_num)), NUM_KV_SPLITS)` | `vLLM-metax/vllm_metax/v1/attention/ops/triton_decode_attention.py:478-580` |
| stage2 softmax reduce `_decode_softmax_reducev_fwd` | — | — | `BLOCK_DV = next_pow2(Lv)` | 4 | 2 | `(batch, head_num)` 级 | `vLLM-metax/vllm_metax/v1/attention/ops/triton_decode_attention.py:648-690` |

注意 grouped MLA 路径在 MACA 上跳过 `Lk==576/288` 的 `BLOCK_DMODEL=512/256` 拆分，直接取 `next_pow2(Lv)`；且 `extra_kargs = {"scenario": "mla"}` 与 `num_stages = 1` 一起下发（`vLLM-metax/vllm_metax/v1/attention/ops/triton_decode_attention.py:514-538`）。单头路径 `num_warps` 在 GQA 分组（`kv_group_num != 1`）时降为 1，与 64-lane warp 下减少线程争用的取向一致。

**split-KV 计算**在 `TritonMLAImpl` 侧：

- `_MIN_WORK_PER_SPLIT = 512`，`_SPLIT_OCCUPANCY_MULTIPLIER = 2`
- `ideal_splits = next_power_of_2(max(1, max_seq_len // 512))`
- `max_splits = sm_count * 2`
- 返回 `min(ideal_splits, max_splits)`（`vLLM-metax/vllm_metax/v1/attention/backends/mla/triton_mla.py:46-58`）
- 批不变模式 `VLLM_BATCH_INVARIANT` 下强制 `num_kv_splits = 1`（`vLLM-metax/vllm_metax/v1/attention/backends/mla/triton_mla.py:275-282`）。

## Unified Attention：TILE_SIZE、共享内存 stage 降级与 TMA 拒绝

**TILE_SIZE 选择**（`vLLM-metax/vllm_metax/v1/attention/ops/triton_unified_attention.py:801-826`）：

- Gemma3 特征（`sliding_window==1024` 且 `head_size in (128, 256)`）固定返回 32。
- prefill 默认 32。
- decode：`element_size >= 2`（fp16/bf16）返回 16，否则（fp8）返回 32，注释写明 fp8 的 tile 至少 32 才能做 `tl.dot`。

**共享内存与 stage**（`vLLM-metax/vllm_metax/v1/attention/ops/triton_unified_attention.py:931-999`）：

- 默认 `launch_num_stages = 2`；读取 `shared_memory_per_block_optin`，缺失时回退 `shared_memory_per_block`；当该值 `<= 64 * 1024` 时降为 1。
- C500 注释：512 宽 FP16/BF16 head 在 `BLOCK_M=16, TILE_SIZE=32` 下即使 stage=1 也需 80 KiB；16 宽 KV tile 需 48 KiB；因此 stage==1 且 `head_size > 256` 且 `q.element_size()==2` 时把 prefill/decode TILE 一起裁到 16。
- `BLOCK_M = 16 if num_queries_per_kv <= 16 else next_power_of_2(num_queries_per_kv)`，`BLOCK_Q = BLOCK_M // num_queries_per_kv`（`triton_unified_attention.py:926-929`）。
- 仅在 CUDA capability major==10 上启用的 `tuned_large_head`（head_size 256、多 query、B200 类）会把 `BLOCK_M=32`、`num_warps=8`、`TILE_SIZE_PREFILL=128`；MACA 不命中该分支。

**TMA 拒绝**：`use_td=True` 抛 `NotImplementedError("make_tensor_descriptor no support , case not support tma on maca; use use_td=False for ordinary tl.load/tl.store")`（`vLLM-metax/vllm_metax/v1/attention/ops/triton_unified_attention.py:869-884`）。kernel 内 `USE_TD` 分支在编译期死代码消除，因此默认 `use_td=False` 无额外开销。

**2D/3D 路径**：`use_3d` 仅在 scratch 齐全、`seq_threshold_3D` 满足、且不满足多 query 走 2D 的条件时启用；2D grid 为 `(total_num_q_blocks, num_kv_heads)`，3D 加一维 `num_par_softmax_segments`，并在之后调用 `reduce_segments`（`vLLM-metax/vllm_metax/v1/attention/ops/triton_unified_attention.py:1050-1160`）。

## TritonMLA 后端契约与 workspace 预留

- **入口与原因**：文件头注释写明 `We need to use Maca's decode_attention due to the limit of shmem for triton kernel`，直接 import `vllm_metax.v1.attention.ops.triton_decode_attention.decode_attention_fwd`（`vLLM-metax/vllm_metax/v1/attention/backends/mla/triton_mla.py:32-36`）。
- **注册与 dtype**：`@register_backend(AttentionBackendEnum.TRITON_MLA)`，`supported_dtypes = [float16, bfloat16]`，`supported_kv_cache_dtypes = ["auto","float16","bfloat16","fp8","fp8_e4m3"]`（`vLLM-metax/vllm_metax/v1/attention/backends/mla/triton_mla.py:107-116`）。
- **block size**：`get_supported_kernel_block_sizes()` 返回 `[MultipleOf(16)]`，`supports_block_size` 要求 `block_size % 16 == 0`（`triton_mla.py:118-130`）。
- **能力/特性**：`supports_batch_invariance=True`；`supports_non_causal=True`，注释说明 DSpark 非因果块在 `forward_mqa` 被展平成逐 token decode 行，因为 `decode_attention_fwd` 没有 causal 标志与块内掩码（`triton_mla.py:136-157`）。
- **fp8/bf16 KV 门禁**（`triton_mla.py:200-245`）：fp8 KV 要求 `current_platform.supports_fp8()`，错误信息写 MetaX FP8 需 ISA 16+（映射 capability 8.9+）；bf16 KV 要求 `has_device_capability(80)`；量化 KV 时 `supports_quant_query_input=False`（BF16 查询 + 核内反量化）。
- **workspace**：`_reserve_attn_logits_workspace` 预留 `(max_decode_rows, q_num_heads, max_splits, kv_lora_rank + 1)` 的 FP32 buffer，其中 `+1` 存 LogSumExp 供 stage2 合并；`forward_mqa` 在 workspace manager 初始化时用 `get_simultaneous` 取用，否则临时 `torch.empty`（`vLLM-metax/vllm_metax/v1/attention/backends/mla/triton_mla.py:61-79`，`vLLM-metax/vllm_metax/v1/attention/backends/mla/triton_mla.py:286-303`）。
- **多 token decode 展平**：`query_len, remainder = divmod(B, num_decodes)` 要求整除；causal 时 `seq_lens` 按 `1 - query_len .. 1` 偏移并 clamp 到 ≥0（DCP 下拒绝 causal 多 token）；非 causal 时重复同一前缀长度；`block_table` 用 `repeat_interleave(query_len)` 对齐行（`vLLM-metax/vllm_metax/v1/attention/backends/mla/triton_mla.py:305-349`）。

## DeepSeek V4 KV 布局与分页反量化内核

**布局契约**（`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:9-24`）：

- 每 token：448 个 fp8 nope + 64 个 bf16 rope（= 576 连续字节）+ 7 个 ue8m0 scale 补齐到 8 字节。
- 每 page：`[token 0..P-1 的 nope+rope（P*576 字节）][token 0..P-1 的 scale（P*8 字节）]`，整页补齐到 576 的倍数。
- 常量：`DIM_NOPE=448`、`DIM_ROPE=64`、`TILE_SIZE=64`、`NUM_SCALE_TILES=7`、`NOPE_ROPE_BYTES=576`、`PADDED_SCALE_PER_TOKEN=8`。
- 分桶：`SMALL_SPLIT_MAX_TOKENS=1536`；`_nt_bucket(n)=min((n+512)//1024, 64)`。

**入口与视图**（`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:35-108`）：`dequantize_k_cache_paged(quant_k_cache, page_table_1_flattened, page_size, out=None)` 把底层字节同时 view 为 `float8_e4m3fn`、`bf16`、`uint8` 三个平铺缓冲；`out` 支持 `torch.empty` 或 `out.stride(0)` 切片；要求缓存连续、页表为 int32/int64。

**主内核**（`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:111-214`）：

- 15 组 autotune 配置：`T_TILE` 1/2/4/8 @ nw1；2/4/8/16/32 @ nw2；8/16/32 @ nw4；16/32/64 @ nw8；key=`["NT_BUCKET"]`。
- 一 program 处理 `T_TILE` 个连续 token：每个 token 一次连续 8 字节 load 取 7 个 ue8m0 + 1 pad，`scale_pow2 = tl.exp2(scale_u8.to(tl.float32) - 127.0)`。
- nope 数据用 `[T_TILE, 8, 64]` 一次 tile load（tile 7 掩码掉，`tile_ok = tiles < NUM_SCALE_TILES`），转 fp32 乘 `scale_pow2` 后写 bf16；rope 尾 64 个 bf16 从 `(data_base + DIM_NOPE) // 2` 起拷贝。
- 注释明确该形状使每线程流量 ≥32 B。

**split 内核**（`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:216-302`）：14 组配置（`T_TILE` 1/2/4/8/16/32/64 @ nw1；4/8/16/32 @ nw2；16/32/64 @ nw4），2D grid 第 1 维 8 列（part 0..6 各处理一个 64 宽 nope tile，part 7 处理 rope），小 batch 时用 8 倍 program 数填满 AP；注释说明 break-even 在 2048，超过后 per-program setup 成本反主导。

## Sparse prefill block score 与 in-kernel bitonic top-k

**模块边界**（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:1-12`）：仅支持 bf16/fp16，无 fp8、无外部依赖；分两步——`flash_prefill_with_topk_index` 做 lightning indexer 打分与 top-k 选块（可选同时算 index head attention），`flash_prefill_with_gqa_share_sparse` 只对被选块做主体稀疏 attention。分页 KV 通过 `req_to_token`/`slot_ids` 索引。

**Step 1 block-score 内核**（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:197-290`，`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:340-456`）：

- heuristics：`BLOCK_SIZE_KD = next_power_of_2(qk_head_dim)`、`BLOCK_SIZE_VD = next_power_of_2(v_head_dim)`、`HAS_SINK = sink_ptr is not None`。
- autotune 单配置 `BLOCK_SIZE_Q=64, BLOCK_SIZE_K=32, num_warps=2, num_stages=3`；注释给出原因：BSQ=32 虽把占用从 6% 提到 18%，但该步是 compute-bound（约 16 TFLOPS），Q tile 减半损失的算术强度超过占用收益，实测慢一倍；16 是 bf16 MMA 的 K 维下限。
- `tl.static_assert(block_size % BLOCK_SIZE_K == 0)`，`SUB_TILES_PER_BLOCK = block_size // BLOCK_SIZE_K`；外层按 `block_size` 循环、内层 `tl.static_range(0, SUB_TILES_PER_BLOCK)`，online softmax（`m_i/lse_i/acc_o`）与 block score（max 或 lse）跨 sub-tile 精确合并。
- `SCORE_TYPE` 只允许 `"max"` 或 `"lse"`；`use_gumbel_topk` 时以 `(pid_h | pid_b<<7 | gumbel_seed<<19)` 造种子、`noise_offset = (off_q<<13) | (i // block_size)` 生成 Gumbel 噪声加到 score。
- grid：`(cdiv(max_seqlen_q, BLOCK_SIZE_Q), batch_size * num_heads)`；`score` 形状 `(num_heads, max_seqblock_k, total_q)` FP32，初值 `-inf`。

**Step 1 top-k 内核**（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:469-480`，`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:605-752`）：

- heuristics：`BLOCK_SIZE_T = next_power_of_2(topk)`；autotune 5 配置：`BLOCK_SIZE_K` 256 @ nw8/ns2，256 @ nw4/ns2，128 @ nw4/ns2，128 @ nw4/ns3，64 @ nw2/ns2；key=`["topk"]`，`tl.static_assert(BLOCK_SIZE_K > BLOCK_SIZE_T)`。
- 用 `_compare_and_swap` + `_bitonic_merge` 在寄存器内做 bitonic 排序；NaN score 先替换为 `-1e30`，避免 bitonic sort 产生非法索引；`MASK_INIT`/`MASK_LOCAL` 通过减 `1e29`/`1e28` 或加 `1e30`/`1e29` 把 init/local 块强制保序。
- 入口校验：`q.dtype in (bf16, fp16)`、`k_cache/v_cache` dtype 一致、`cu_seqlens.dtype == int32`、`qk_head_dim <= 256 and v_head_dim <= 256`、`init_blocks + local_blocks <= topk`。

## Indexer/RoPE 量化插入与 KV cache store 布局契约

**Indexer K 融合核**（`mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:111-219`，`mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:222-420`）：

- 入口 `indexer_k_norm_rope_store(k_pre, positions, cos_sin_cache, rms_norm_weight, rms_norm_eps, k_cache, kv_slot_mapping, compress_ratio, use_fp4_cache, use_int8_cache=False)`；`k_pre` 为 `[num_tokens, 128]` bf16，`compress_ratio in (1, 2)`，只对 `(position + 1) % compress_ratio == 0` 的组尾 token 发布 key。
- 量化模式（`QUANT_MODE` 编译期分支）：
  - 0 FP8：整 128 维一块，`absmax >= 1e-4`，`exponent = ceil(log2(absmax/448))`，`inv_scale = exp2(-exponent)` 为精确 2 的幂故无需 clamp；scale 以 IEEE 位模式按 4 字节写入 scale 区。
  - 1 MXFP4：每 32 元素成块（16 个偶/奇对），块内 `amax` 下界 `6*2^-126`，`log2_ratio = ceil(log2(amax/6))` clamp 到 ±127，ue8m0 编码为 `log2_ratio + 127`；MACA 上走 `_fp32x2_to_fp4x2_sw` 软件打包。
  - 2 INT8：整 128 维单块，`inv_scale = 127/amax`，用 fp32 magic `12582912.0` 做 round-to-nearest-even 后 bitcast 减法恢复有符号整数。
- 缓存布局：每个 block 内先值后 scale，`val_ptr = block_base + slot_in_block * TOKEN_STRIDE`，`scale_ptr = block_base + block_size * TOKEN_STRIDE + slot_in_block * SCALE_DIM`；注解说 MACA gather reader 选择线性 row-major，不提供 16×16 tiled SHUFFLE 布局。
- 线程/程序：按 `num_tokens` 选 `TP=8 (>=2048)`、`TP=4 (>=256)`、`TP=1`，注释称保证 C600-U 64-lane warp 下每线程 ≥32 字节且小 batch grid 更宽；`num_warps=1`。

**RoPE 量化插入**（`mcoplib/mcoplib/triton_rope_quant_insert_kernel.py:29-43`，`mcoplib/mcoplib/triton_rope_quant_insert_kernel.py:213-347`）：

| 缓存布局 | last dim / 每 token 字节 | 值区 | scale 区 | 证据 |
|----------|--------------------------|------|----------|------|
| paged fp8 | 584 | 576 字节：448 NoPE fp8 e4m3 + 128 RoPE bf16（64 值） | 8 字节：7 个 UE8M0 组指数（groups 0..6）+ 1 pad 清零 | `mcoplib/mcoplib/triton_rope_quant_insert_kernel.py:99-131` |
| paged int8 | 576 | 512 字节：448 NoPE + 64 GPT-J 旋转后 RoPE，均为 int8 | 64 字节：16 个 fp32 组 scale（每组 32 维，groups 0..13 + 旋转尾 14/15） | `mcoplib/mcoplib/triton_rope_quant_insert_kernel.py:61-97` |
| plain | 512 | bf16 直通 / fp8 per-tensor / int8 per-token | fp8 用外部 `fp8_scale`；int8 输出 `quant_scale[num_tokens]` | `mcoplib/mcoplib/triton_rope_quant_insert_kernel.py:134-210` |

- BT 选择：`n<16 → 1`；int8 paged 在 `n>=2048` 取 4、`n>=256` 取 2、否则 1；int8 plain 在 `n>=256` 取 4、否则 2；bf16/fp8 在 `n>=2048` 取 8、`n>=256` 取 4、否则 2（`mcoplib/mcoplib/triton_rope_quant_insert_kernel.py:263-291`）。
- 注释给出寄存器依据：C600-U 每线程 255 寄存器，int8 整行规约 + round 在 `BT=4` 达 443 GB/s，`BT=8` 掉到 343、`BT=16` 掉到 204；纯流式 `num_warps` 增多会加 store 竞争，因此 plain 路径 `num_warps=1`、paged 路径实际以 `num_warps=2` 启动（`mcoplib/mcoplib/triton_rope_quant_insert_kernel.py:293-347`）。

**SGLang KV store**（`python/sglang/kernels/ops/kvcache/triton_store_cache.py` 位于 sglang 快照）：

- DeepSeek-V4 MLA paged FP8 布局常量：`_MLA_HEAD_DIM=512`、`_MLA_NOPE_DIM=448`、`_MLA_TILE_SIZE=64`、`_MLA_SLOT_BYTES=576`、`_MLA_BF16_ROPE_OFFSET=448//2`、`_MLA_SCALES_PER_TOKEN=8`、`_MLA_NUM_TILES=8`、`_MLA_ROPE_TILE_ID=7`、`_UE8M0_EXPONENT_BIAS=127`（`sglang/python/sglang/kernels/ops/kvcache/triton_store_cache.py:17-31`）。
- `_triton_fused_store_flashmla_kernel`：grid `(N, 8)`；token 0..N-1、tile 0..6 做 per-64 维 absmax 量化，`scale = max(absmax, EPS)/FP8_MAX`，`ceil_log2 = ceil(log2(scale))`，`inv_scale = exp2(-ceil_log2)`，ue8m0 = `ceil_log2 + 127`；tile 7 原样拷贝 64 个 bf16 rope 到 BF16 视图；`INT8_STORE` 分支则用 `max(absmax,1e-4)/127` 与 libdevice round，scale 存 fp32（`sglang/python/sglang/kernels/ops/kvcache/triton_store_cache.py:34-169`）。注释强调 `loc` 必须转 int64，因为单层 cache 超过 2 GiB，int32 偏移会回绕越界。
- `_triton_fused_store_indexer_kernel`：grid `(N,)`，对 128 维 head 做整行 FP8 量化，`scale = max(absmax, EPS)/FP8_MAX`，scale 以 fp32 写入页尾；`PRESHUFFLE_TILE` 非 0 时按 `(slot//TILE, col_tile, token_in_tile, col_in_tile)` 重排写地址，为 aiter preshuffle paged MQA 读取器服务（`sglang/python/sglang/kernels/ops/kvcache/triton_store_cache.py:172-281`）。

## 反例与缺口

- 反例 1：在 MACA 上开 `use_td=True` 期待 TMA 加速，直接触发 `NotImplementedError`（`vLLM-metax/vllm_metax/v1/attention/ops/triton_unified_attention.py:869-884`）。
- 反例 2：未按 64 KiB 上限裁剪 512 宽 head 的 TILE，stage=1 仍需 80 KiB，launch 超共享内存（`vLLM-metax/vllm_metax/v1/attention/ops/triton_unified_attention.py:993-999`）。
- 反例 3：把 KV cache 偏移留成 int32；单层超过 2 GiB 时地址回绕写出界（`sglang/python/sglang/kernels/ops/kvcache/triton_store_cache.py:68-71`）。
- 反例 4：忽略各布局的 scale 区位置与行宽差异（GLM K 缓存 528/656 字节、DSV4 与 paged int8 576 字节、paged fp8 584 字节、plain 512 字节），跨 kernel 读写会错位；布局切换必须按上表与 `last dim` 显式分派。
- 缺口：未做端到端数值一致性测试；部分内核（DSV4 split break-even、block-score BSQ 选择）的阈值来自注释中的实测记录，未在本机复测。
