---
type: Guide
title: 'SGLang MACA 层内分派：Attention/MLA、MoE mctlassEx 与量化/mcoplib 路由（1c1ca8ba）'
description: '固定源码 sglang@1c1ca8ba 的 srt/layers 与 kernels/ops 分派审计：is_maca()="metax" in torch.__version__ 双轨判定；量化注册表在 MACA 移除 nvfp4_online/gptq_marlin/w4afp8/quark_int4fp8_moe/humming/mxfp_w4a8/mxfp4 并保留 fp8/mxfp8/blockwise_int8/w8a8_int8/compressed-tensors，OOT platform 优先 get_quantization_config；FP8 block [32,32] 在 is_sm90 或 is_maca 走 deepgemm 回退（n%8==0、k%32==0），marlin 在 MACA 禁启用；mxfp8→block 的 capability 80 特判；W8A8 INT8 经 sgl_kernel.cutlass_scaled_mm→mctlassEx 且要求 BF16 输出与对称激活；MXFP4 无 bias、scale transpose(1,2)、W4A8 cast_e2m1fn_to_e4m3fn；FlashInfer 在 MACA 不导入 fast_decode_plan 而以 _maca_fast_decode_plan 替换（15 参 _cached_module.plan、缺 backend=/fixed_split_size/disable_split_kv/prefix_len_ptr）、multi-item scoring 抛错；Triton backend max_kv_splits≤16、BLOCK=16、num_warps=4、num_stages=1、use_pdl=False；DSA/DSV4 从 flash_mla 导入、默认 prefill=flashmla_sparse/decode=flashmla_kv、KV int8 store 禁用、MX_ENABLE_FLASH_MLA_OPT 传 indices_all_valid_per_q；DSV4 v41 indexer ENABLE_DEEPGEMM_INDEXER 与 int8+is_maca 的 has_dense_int8_indexer；MoE topk 走 mcoplib.triton_sglang_moe_fused_gate 或 sgl_kernel.fused_moe_gate_opt（256/320/384/448 形状），Triton fused MoE 默认 ENABLE_MCTLASS_FUSED_MOE_PYTHON_API=1 用 mctlassEx.FusedMoeGEMM.get_kernel_m 同步 stage1/2 BLOCK_SIZE_M，deep_gemm masked INT8/W4A8 仅 MACA（MaskedGroupedGEMM/silu_and_mul_masked），ep_moe grouped INT8 默认 ContinuousGroupedGEMM；mcoplib._C 绑定 torch.ops._C.* 与 sgl_kernel 命名空间归属；JIT cucc/cu-bridge、__MACACC__ 跳过 SGL_CUDA_ARCH、kWarpThreads=32、cu-bridge 无 laneid、StaticActiveWarp=min(floor(2048/mtreg),floor(800/streg)) 与 64 KiB shared 上限；status draft，未上机。'
tags:
- task.implementation
- task.migration
- task.lookup
- topic.architecture
- topic.attention
- topic.quantization
- topic.runtime
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
aliases:
- SGLang MACA layer dispatch
- sglang-maca-layer-dispatch
- SGLang is_maca dispatch matrix
- SGLang MACA attention backend routing
- SGLang MACA MoE mctlassEx dispatch
- SGLang MACA quantization registry gate
- SGLang MACA mcoplib bindings
- SGLang MACA W8A8 INT8 routing
sources:
- key: sglang-utils-maca
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/utils/common.py#L138-L215
  locator: python/sglang/srt/utils/common.py
  role: implementation
- key: sglang-quant-registry
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/__init__.py#L55-L110
  locator: python/sglang/srt/layers/quantization/__init__.py
  role: implementation
- key: sglang-quant-get
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/__init__.py#L168-L199
  locator: python/sglang/srt/layers/quantization/__init__.py
  role: implementation
- key: sglang-fp8
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/fp8.py#L324-L338
  locator: python/sglang/srt/layers/quantization/fp8.py
  role: implementation
- key: sglang-fp8-marlin
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/fp8.py#L512-L519
  locator: python/sglang/srt/layers/quantization/fp8.py
  role: implementation
- key: sglang-fp8-utils
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/fp8_utils.py#L621-L644
  locator: python/sglang/srt/layers/quantization/fp8_utils.py
  role: implementation
- key: sglang-fp8-utils-cap
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/fp8_utils.py#L1289-L1300
  locator: python/sglang/srt/layers/quantization/fp8_utils.py
  role: implementation
- key: sglang-fp8-utils-marlin
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/fp8_utils.py#L2543-L2552
  locator: python/sglang/srt/layers/quantization/fp8_utils.py
  role: implementation
- key: sglang-w8a8-int8
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/w8a8_int8.py#L42-L60
  locator: python/sglang/srt/layers/quantization/w8a8_int8.py
  role: implementation
- key: sglang-ct-w8a8
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a8_int8.py#L25-L36
  locator: python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a8_int8.py
  role: implementation
- key: sglang-ct-w8a8-apply
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a8_int8.py#L188-L206
  locator: python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a8_int8.py
  role: implementation
- key: sglang-mxfp4
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/mxfp4.py#L640-L660
  locator: python/sglang/srt/layers/quantization/mxfp4.py
  role: implementation
- key: sglang-mxfp4-w4a8
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/mxfp4.py#L1185-L1208
  locator: python/sglang/srt/layers/quantization/mxfp4.py
  role: implementation
- key: sglang-mxfp4-trtllm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/mxfp4_flashinfer_trtllm_moe.py#L20-L37
  locator: python/sglang/srt/layers/quantization/mxfp4_flashinfer_trtllm_moe.py
  role: implementation
- key: sglang-fp8-kernel
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/quantization/fp8_kernel.py#L101-L142
  locator: python/sglang/kernels/ops/quantization/fp8_kernel.py
  role: implementation
- key: sglang-fp8-kernel-bind
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/quantization/fp8_kernel.py#L181-L245
  locator: python/sglang/kernels/ops/quantization/fp8_kernel.py
  role: implementation
- key: sglang-int8-kernel
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/quantization/int8_kernel.py#L213-L247
  locator: python/sglang/kernels/ops/quantization/int8_kernel.py
  role: implementation
- key: sglang-layernorm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/layernorm.py#L40-L112
  locator: python/sglang/srt/layers/layernorm.py
  role: implementation
- key: sglang-aot-init
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/aot/python/sgl_kernel/__init__.py#L18-L45
  locator: python/sglang/kernels/aot/python/sgl_kernel/__init__.py
  role: implementation
- key: sglang-cutlass-mm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/aot/python/sgl_kernel/cutlass_mm.py#L1-L67
  locator: python/sglang/kernels/aot/python/sgl_kernel/cutlass_mm.py
  role: implementation
- key: sglang-topk
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/moe/topk.py#L2030-L2048
  locator: python/sglang/srt/layers/moe/topk.py
  role: implementation
- key: sglang-topk-opt
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/moe/topk.py#L2697-L2730
  locator: python/sglang/srt/layers/moe/topk.py
  role: implementation
- key: sglang-triton-moe-api
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py#L160-L178
  locator: python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py
  role: implementation
- key: sglang-triton-moe-km
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py#L738-L800
  locator: python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py
  role: implementation
- key: sglang-moe-kernels
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L38-L70
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: sglang-moe-kernels-gemm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L850-L880
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: sglang-deepgemm-masked
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L474-L565
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py
  role: implementation
- key: sglang-ep-moe
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L24-L40
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py
  role: implementation
- key: sglang-ep-moe-grouped
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L3020-L3105
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py
  role: implementation
- key: sglang-ep-moe-silu
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L3380-L3401
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py
  role: implementation
- key: sglang-triton-backend
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/triton_backend.py#L212-L270
  locator: python/sglang/srt/layers/attention/triton_backend.py
  role: implementation
- key: sglang-triton-splits
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/triton_backend.py#L335-L355
  locator: python/sglang/srt/layers/attention/triton_backend.py
  role: implementation
- key: sglang-flashinfer-backend
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/flashinfer_backend.py#L75-L100
  locator: python/sglang/srt/layers/attention/flashinfer_backend.py
  role: implementation
- key: sglang-flashinfer-plan
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/flashinfer_backend.py#L2285-L2345
  locator: python/sglang/srt/layers/attention/flashinfer_backend.py
  role: implementation
- key: sglang-flashinfer-maca-plan
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/flashinfer_backend.py#L2591-L2674
  locator: python/sglang/srt/layers/attention/flashinfer_backend.py
  role: implementation
- key: sglang-dsa-backend
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/dsa_backend.py#L2928-L3000
  locator: python/sglang/srt/layers/attention/dsa_backend.py
  role: implementation
- key: sglang-dsa-kv
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/dsa_backend.py#L3437-L3513
  locator: python/sglang/srt/layers/attention/dsa_backend.py
  role: implementation
- key: sglang-dsv4-backend
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/deepseek_v4_backend.py#L412-L470
  locator: python/sglang/srt/layers/attention/deepseek_v4_backend.py
  role: implementation
- key: sglang-dsv4-indexer
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/dsv4/v41_indexer/__init__.py#L30-L155
  locator: python/sglang/srt/layers/attention/dsv4/v41_indexer/__init__.py
  role: implementation
- key: sglang-dsv4-dense
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/dsv4/v41_indexer/dense_blocks.py#L95-L130
  locator: python/sglang/srt/layers/attention/dsv4/v41_indexer/dense_blocks.py
  role: implementation
- key: sglang-attn-ops
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/decode_attention.py#L788-L895
  locator: python/sglang/kernels/ops/attention/decode_attention.py
  role: implementation
- key: sglang-extend-attn
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/extend_attention.py#L115-L160
  locator: python/sglang/kernels/ops/attention/extend_attention.py
  role: implementation
- key: sglang-tilelang
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/dsa/tilelang_kernel.py#L312-L322
  locator: python/sglang/kernels/ops/attention/dsa/tilelang_kernel.py
  role: constraint
- key: sglang-overrides
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/overrides.py#L765-L780
  locator: python/sglang/srt/arg_groups/overrides.py
  role: implementation
- key: sglang-kimi-override
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/model_overrides/kimi_k3.py#L55-L75
  locator: python/sglang/srt/arg_groups/model_overrides/kimi_k3.py
  role: implementation
- key: sglang-dsv4-hook
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L36-L115
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py
  role: constraint
- key: sglang-jit-common
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/common.py#L55-L68
  locator: python/sglang/kernels/jit/utils/common.py
  role: implementation
- key: sglang-jit-toolchain
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/compile/toolchain.py#L44-L112
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py
  role: implementation
- key: sglang-jit-pdl
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/arch.py#L168-L180
  locator: python/sglang/kernels/jit/utils/arch.py
  role: constraint
- key: sglang-jit-utils
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh#L125-L190
  locator: python/sglang/kernels/jit/include/sgl_kernel/utils.cuh
  role: header
- key: sglang-deepgemm-wrapper
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/deep_gemm_wrapper/configurer.py#L30-L85
  locator: python/sglang/srt/layers/deep_gemm_wrapper/configurer.py
  role: implementation
claims:
- id: sglang-maca-detection-and-gates
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-utils-maca
  - sglang-jit-common
  - sglang-jit-utils
  locator: python/sglang/srt/utils/common.py#L138-L215
  note: 'is_maca() = "metax" in torch.__version__，与 is_cuda()（torch.cuda.is_available() and torch.version.cuda is not None）、is_hip() 独立；JIT 侧 is_maca_runtime() 同样按 torch.__version__ 判定；因此 MACA 可用时 is_cuda() 亦可能为真，分支写成 if _is_cuda: if is_maca(): ...（如 w8a8_int8、flashinfer 导入）。sgl_kernel/utils.cuh 在 __MACACC__ 下跳过 SGL_CUDA_ARCH 断言、Hopper/Blackwell 宏置 0、kWarpThreads=32，get_lane_id 改用 threadIdx.x % kNumThreads（cu-bridge 无 laneid）。'
- id: sglang-maca-attention-backends
  kind: code
  section: Attention 后端与稀疏路径
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-flashinfer-backend
  - sglang-flashinfer-plan
  - sglang-flashinfer-maca-plan
  - sglang-triton-backend
  - sglang-triton-splits
  - sglang-dsa-backend
  - sglang-dsa-kv
  - sglang-dsv4-backend
  - sglang-dsv4-indexer
  - sglang-overrides
  - sglang-kimi-override
  locator: python/sglang/srt/layers/attention/flashinfer_backend.py#L2285-L2674
  note: 'FlashInfer MACA：不导入 flashinfer.fast_decode_plan，不传 backend= kwarg，plan kwargs 省略 fixed_split_size/disable_split_kv/token_pos_in_items_*，prefix_len_ptr 非空抛 NotImplementedError，模块末尾 fast_decode_plan = _maca_fast_decode_plan（要求已捕获 batch size，15 参 _cached_module.plan，fa2 时追加 window_left/-1/False/0/0）。Triton：DSpark 草稿 max_bs 走 get_cuda_graph_max_batch_size、replicated widened virtual locs、max_kv_splits≤16、非 CUDA use_pdl=False、decode BLOCK=16。DSA/DSV4：从 flash_mla 包导入 flash_mla_sparse_fwd/flash_mla_with_kvcache/get_mla_metadata；默认 prefill=flashmla_sparse、decode=flashmla_kv（glm53_flash_int8 除外）；KV int8 store 在 MACA 关闭；_forward_flashmla_kv_maca 要求 page_size=64 并用 is_fp8_kvcache；MX_ENABLE_FLASH_MLA_OPT 传 indices_all_valid_per_q；v41 indexer ENABLE_DEEPGEMM_INDEXER=env&&is_maca() 且 int8+is_maca 走 has_dense_int8_indexer。'
- id: sglang-maca-moe-mctlass
  kind: code
  section: MoE 路由与 mctlassEx 融合路径
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-topk
  - sglang-topk-opt
  - sglang-triton-moe-api
  - sglang-triton-moe-km
  - sglang-moe-kernels
  - sglang-moe-kernels-gemm
  - sglang-deepgemm-masked
  - sglang-ep-moe
  - sglang-ep-moe-grouped
  - sglang-ep-moe-silu
  locator: python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py#L160-L178
  note: 'topk：is_maca 时走 mcoplib.triton_sglang_moe_fused_gate；门控形状 (256,8,4)/(320,1,1)/(384,1,1)/(448,1,1) 且 top_k=8/9 匹配时 is_maca 调 sgl_kernel.fused_moe_gate_opt。Triton fused MoE：enable_mctlass_fused_moe_python_api = is_maca() && ENABLE_MCTLASS_FUSED_MOE_PYTHON_API!=0，导入 mctlassEx.FusedMoeGEMM 并以 get_kernel_m 覆盖 stage1/stage2 BLOCK_SIZE_M；fused_moe_triton_kernels 只在 bias 为空、C contiguous bf16 且无 c_sorted/fuse_add/mask/lora/fuse_sum/fuse_swiglu 时用 mctlass 输出，block fp8 需 scale_a=T、scale_b=transpose(1,2) 与 m-major/n-major 布局。deep_gemm masked：INT8 要求 is_maca 且 SiLU，W4A8 要求 is_maca + mctlassEx.MaskedGroupedGEMM，激活 silu/situ、BF16 输入、per-channel [E,N,1] scale；ep_moe grouped int8 默认 ENABLE_MACA_SGLANG_GROUPED_GEMM_MCTLASS_INT8=1 走 ContinuousGroupedGEMM；silu_and_mul_masked 与 per_token_quant_int8_pack 仅 MACA，packed 宽度按 256 对齐。'
- id: sglang-maca-quant-mcoplib
  kind: code
  section: 量化注册表与 mcoplib 绑定
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-quant-registry
  - sglang-quant-get
  - sglang-fp8
  - sglang-fp8-marlin
  - sglang-fp8-utils
  - sglang-fp8-utils-cap
  - sglang-fp8-utils-marlin
  - sglang-w8a8-int8
  - sglang-ct-w8a8
  - sglang-ct-w8a8-apply
  - sglang-mxfp4
  - sglang-mxfp4-w4a8
  - sglang-mxfp4-trtllm
  - sglang-fp8-kernel
  - sglang-fp8-kernel-bind
  - sglang-int8-kernel
  - sglang-layernorm
  - sglang-aot-init
  - sglang-cutlass-mm
  locator: python/sglang/srt/layers/quantization/__init__.py#L55-L110
  note: '注册表在导入期用 _is_maca 阻止 mxfp4/npu_mxfp4/nvfp4_online/quark_int4fp8_moe/w4afp8 导入，并从 BASE_QUANTIZATION_METHODS 去掉 nvfp4_online/gptq_marlin/w4afp8/quark_int4fp8_moe/humming/mxfp_w4a8 与 mxfp4；get_quantization_config 对 OOT platform 先调用 current_platform.get_quantization_config。FP8：mxfp8→block 时 MACA min_capability=80（否则 94），use_mxfp8 默认 100 否则 80；MACA 禁用 marlin 且 can_auto_enable_marlin_fp8() 返回 False；block [32,32] 且 (is_sm90 or is_maca) 且 ENABLE_JIT_DEEPGEMM 走 deepgemm_w8a8_block_fp8_linear_with_fallback，能力条件 n%8==0 && k%32==0。W8A8 INT8：MACA 导入 sgl_kernel.cutlass_scaled_mm（内部走 mctlassEx），要求 BF16 输出与输入对称。MXFP4：MACA 不创建 bias，scale transpose(1,2)，W4A8 用 cast_e2m1fn_to_e4m3fn；trtllm MoE 模块在 is_maca 时不导入 flashinfer 符号。mcoplib：fp8_kernel 在 _is_maca 且 SGLANG_USE_MCOPLIB 时 import mcoplib._C 并使用 torch.ops._C.dynamic_per_token_scaled_fp8_quant/dynamic_scaled_fp8_quant/static_scaled_fp8_quant/per_token_group_fp8_quant；AOT sgl_kernel/__init__.py 在 MACA 让 mcoplib._C/mcoplib.sgl_kernel 接管命名空间并跳过 sgl_kernel.gemm 等仅 AOT 符号；layernorm 注册 mcoplib fused_add_rms_norm_dynamic_per_token_quant_padding_output 为 torch.library 自定义 op；int8_kernel.per_token_quant_int8_pack 与 layernorm padding 输出均按 256 对齐字节载体。'
- id: sglang-maca-jit-compile
  kind: code
  section: JIT、编译边界与 CUDAGraph 钩子
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-jit-common
  - sglang-jit-toolchain
  - sglang-jit-pdl
  - sglang-jit-utils
  - sglang-dsv4-hook
  - sglang-dsv4-backend
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py#L44-L112
  note: 'is_maca_runtime() 进入 cuda_home/device_compiler_path 解析：无 CUDA_HOME 且 PATH 无 nvcc 时 cuda_home=$MACA_PATH/tools/cu-bridge，device_compiler_path 在 nvcc 不存在时回退到 bin/cucc，maca_home 从 cu-bridge 路径回溯或默认 /opt/maca；is_arch_support_pdl 对 MACA 返回 False；sgl_kernel/utils.cuh 在 __MACACC__ 下跳过 SGL_CUDA_ARCH 编译期断言、Hopper/Blackwell 宏为 0、kWarpThreads=32；Triton backend 在非 CUDA 将 use_pdl 置 False；DeepSeek V4 MACA DCP 验证要求 dcp_size 整除 attention TP、KV 仅 bf16/int8、仅 colocated 或 fake decode、禁用 attn CP/HiSparse/非 DSPARK 投机/TBO/TRTLLM、prefill eager、decode eager 或 full CUDA graph。'
---
# SGLang MACA 层内分派：Attention/MLA、MoE mctlassEx 与量化/mcoplib 路由

本卡审计 `sglang@1c1ca8ba367ba7ff3032870c30fd197926164d1f` 的 `python/sglang/srt/layers/{attention,moe,quantization}/` 与 `python/sglang/kernels/ops/{attention,moe,quantization}/` 在 MACA 平台上的真实分派分支。所有行号固定到上述 SHA，不把 NVIDIA 行为外推为 MACA 能力。硬件容量与占用率基线见 [C500 硬件卡](../../../metax/hardware/guides/c500.md)（`c500.md:178` 给出 `StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))` 的保守 occupancy 公式）。

## 核心结论

- **MACA 判定是版本串而非设备属性**：`is_maca()` 定义为 `"metax" in torch.__version__`（`sglang/python/sglang/srt/utils/common.py:209-210`），与 `is_cuda()`（`torch.cuda.is_available() and torch.version.cuda is not None`，`sglang/python/sglang/srt/utils/common.py:157-159`）、`is_hip()`（`sglang/python/sglang/srt/utils/common.py:140-142`）彼此独立；JIT 侧 `is_maca_runtime()` 用同一判定（`sglang/python/sglang/kernels/jit/utils/common.py:66-67`）。因此源码大量出现 `if _is_cuda: if is_maca(): ...` 的嵌套写法（如 `w8a8_int8.py` 的导入、`flashinfer_backend.py` 的导入），不能假设 `is_cuda()` 为假。
- **量化注册表在模块导入期就删方法**：`_is_maca = is_maca()`（`sglang/python/sglang/srt/layers/quantization/__init__.py:57`）阻止 `mxfp4`/`npu_mxfp4`/`nvfp4_online`/`quark_int4fp8_moe`/`w4afp8` 导入（`:59-64`），并从 `BASE_QUANTIZATION_METHODS` 剔除 `nvfp4_online/gptq_marlin/w4afp8/quark_int4fp8_moe/humming/mxfp_w4a8`（`:93-103`）与 `mxfp4`（`:110-116`）；`fp8/mxfp8/blockwise_int8/w8a8_int8/w8a8_fp8/awq/compressed-tensors/quark` 仍在表内。`get_quantization_config` 对 OOT platform 先询问 `current_platform.get_quantization_config`（`:192-195`）。
- **Attention 是“删参数 + 换 plan + 换包”三重适配**：MetaX `flashinfer` 不提供 `backend=` 选择、`fast_decode_plan` 与 multi-item scoring，sglang 在 `_is_maca` 时把 `fast_decode_plan` 替换为 `_maca_fast_decode_plan`（`sglang/python/sglang/srt/layers/attention/flashinfer_backend.py:2591-2674`）；Triton 路径把 `max_kv_splits` 限制到 16（`triton_backend.py:339-340`）并关闭 PDL（`:352-355`）；DSA/DSV4 改从 `flash_mla` 包（而非 `sgl_kernel.flash_mla`）导入，默认 `prefill=flashmla_sparse`、`decode=flashmla_kv`（`overrides.py:771-778`）。
- **MoE 的 MACA 核心是 mctlassEx Python API 与 masked 路径**：`ENABLE_MCTLASS_FUSED_MOE_PYTHON_API` 默认 `1`，`is_maca()` 为真时导入 `mctlassEx.FusedMoeGEMM` 并用 `gemm.get_kernel_m(...)` 回写 stage1/stage2 的 `BLOCK_SIZE_M`（`sglang/python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py:165-173`、`:743-760`）；masked INT8/W4A8 直接要求 `is_maca()`，W4A8 用 `mctlassEx.MaskedGroupedGEMM`（`deep_gemm.py:483-541`）；`ep_moe_kernels` 的 grouped INT8 默认走 `ContinuousGroupedGEMM`（`ep_moe_kernels.py:34-35`、`:3084-3095`）。
- **mcoplib 接管 sgl_kernel 命名空间与多个 `torch.ops._C` 算子**：AOT `sgl_kernel/__init__.py` 在 MACA 执行 `import mcoplib._C`、`import mcoplib.sgl_grouped_gemm_cuda`、`import mcoplib.sgl_kernel as common_ops`，并跳过仅 AOT 构建的 `cutlass_moe`/`gemm`/`moe` 符号（`python/sglang/kernels/aot/python/sgl_kernel/__init__.py:30-50`）；`fp8_kernel.py` 在 `_is_maca and SGLANG_USE_MCOPLIB` 时绑定 `torch.ops._C.*` 量化算子（`fp8_kernel.py:104-122`），`int8_kernel.per_token_quant_int8_pack` 与 `ep_moe_kernels.silu_and_mul_masked` 非 MACA 直接 `NotImplementedError`（`int8_kernel.py:222-224`、`ep_moe_kernels.py:3389-3391`）。
- **JIT 编译对 MACA 是“最少特判”路径**：只有 `is_maca_runtime()` 进入 `$MACA_PATH/tools/cu-bridge` 与 `cucc` 回退（`sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:49-52`、`:95-109`）；`is_arch_support_pdl()` 对 MACA 返回 False（`sglang/python/sglang/kernels/jit/utils/arch.py:173-176`）；`sgl_kernel/utils.cuh` 用 `__MACACC__` 绕过 `SGL_CUDA_ARCH` 静态断言并保持 `kWarpThreads = 32`（`sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:137-155`、`:172-184`）。

## 分派矩阵：层 API × MACA 路径

| 层 / 入口 | 命中条件 | MACA 实际路径 | 非 MACA 或回退 | 证据 |
|---|---|---|---|---|
| 量化方法解析 | `quantization` 字符串在表 | 导入期表裁剪；OOT 先问平台 | `QUANTIZATION_METHODS[quantization]` | `sglang/python/sglang/srt/layers/quantization/__init__.py:57-64`、`:175-195` |
| FP8 block linear | `weight_block_size==[32,32]` + `(is_sm90 or is_maca)` + `ENABLE_JIT_DEEPGEMM` | `deepgemm_w8a8_block_fp8_linear_with_fallback`；能力 `n%8==0 && k%32==0` | 非 128 块走 `triton_w8a8_block_fp8_linear` | `fp8_utils.py:628-643`、`:1289-1297` |
| FP8 marlin | `_is_cuda and not is_maca()` | 禁用；`can_auto_enable_marlin_fp8()` 对 MACA 返回 False | 小 SM 才自动启用 | `fp8.py:512-519`、`fp8_utils.py:2543-2546` |
| W8A8 INT8 | `is_maca()` 且 `_is_cuda` 导入分支 | `from sgl_kernel import cutlass_scaled_mm` → mctlassEx，输出必须 BF16 | `sgl_kernel.int8_scaled_mm` | `w8a8_int8.py:48-52`、`sglang/python/sglang/kernels/aot/python/sgl_kernel/cutlass_mm.py:8-20` |
| MXFP4 / W4A8 | `is_maca()` | 不建 bias；scale `transpose(1,2)`；W4A8 cast e2m1→e4m3 | trtllm MoE 导入 | `mxfp4.py:648`、`:738-745`、`mxfp4.py:1189-1202` |
| MoE gate | 形状 `(256,8,4)/(320,1,1)/(384,1,1)/(448,1,1)` | `sgl_kernel.fused_moe_gate_opt` 或 `mcoplib.triton_sglang_moe_fused_gate` | `sglang.kernels.ops.moe.moe_fused_gate` | `topk.py:2037-2043`、`:2697-2724` |
| Triton fused MoE | `is_maca() && ENABLE_MCTLASS_FUSED_MOE_PYTHON_API!="0"` | `mctlassEx.FusedMoeGEMM.get_kernel_m` 覆写 `BLOCK_SIZE_M` | 纯 Triton kernel | `triton_utils/fused_moe.py:165-173`、`:743-793` |
| DeepEP masked MoE | `is_maca()` | INT8→`silu_and_mul_masked`；W4A8→`MaskedGroupedGEMM` | 多数分支直接 NotImplementedError | `deep_gemm.py:480-541`、`ep_moe_kernels.py:3385-3396` |
| Attention FlashInfer | `_is_maca` | 不传 `backend=`/split 参数；`_maca_fast_decode_plan` | `fast_decode_plan` / `fast_prefill_plan` | `flashinfer_backend.py:86-87`、`:511`、`:2289-2345`、`:2591-2674` |
| Attention Triton | `is_maca()` | `max_kv_splits≤16`、`BLOCK=16`、`num_warps=4`、`num_stages=1`、`use_pdl=False` | GPU 调优分支 | `triton_backend.py:339-340`、`:352-355`、`decode_attention.py:794`、`:889-890` |
| DSA / DSV4 | `is_maca()` | `flash_mla` 包；默认 `flashmla_sparse`/`flashmla_kv`；KV int8 store 关闭 | `sgl_kernel.flash_mla` | `dsa_backend.py:2934-2937`、`:3440`、`overrides.py:771-778` |

## Attention 后端与稀疏路径

- **FlashInfer：参数裁剪与 plan 替换**。导入阶段 `if not _is_maca: from flashinfer import fast_decode_plan`（`sglang/python/sglang/srt/layers/attention/flashinfer_backend.py:86-87`），wrapper 构造在 `_is_maca` 时省略 `backend=`（`:511`、`:539`、`:1121`）。`begin_forward` 构造 `plan_kwargs` 时只在 `not _is_maca` 才加入 `fixed_split_size`/`disable_split_kv`/`token_pos_in_items_ptr`/`max_item_len_ptr`，且 `_is_maca and prefix_len_ptr is not None` 直接抛 `NotImplementedError("MACA FlashInfer does not support multi-item scoring")`（`:2289-2294`、`:2337-2345`）；`in_capture` 的 `fast_prefill_plan` 与 `DFLASH_VERIFY` 替换均带 `not _is_maca` 守卫（`:837-856`）。
- **`_maca_fast_decode_plan` 的真实 ABI**：`def _maca_fast_decode_plan(...)`（`flashinfer_backend.py:2591-2668`）要求 `self.is_cuda_graph_enabled` 且 `batch_size == self._fixed_batch_size`，否则 `ValueError`；按 `self.use_tensor_cores` 组装 13 个基础参数（workspace 三个 buffer、`_get_range_buf(batch+1)`、indptr、`get_seq_lens`、batch、batch、qo heads、kv heads、page_size、True、head_dim、head_dim、False）；若 `getattr(self, "_backend", None) == "fa2"` 再追加 `[self._window_left, -1, False, 0, 0]`；注释明确“Legacy MACA wrappers … use the 15-arg ABI”。文件末尾 `if _is_maca: fast_decode_plan = _maca_fast_decode_plan`（`:2673-2674`）。
- **Triton backend 的 MACA 形状与上限**：构造时对 `is_maca() and is_draft_worker and spec_algorithm.is_dspark()` 把 `max_bs` 提升为 `get_cuda_graph_max_batch_size(max_bs)`，并用 replicated、widened virtual locs 的草稿池标记 `is_replicated_dspark_draft`（`triton_backend.py:215-222`、`:264-270`）；`if is_maca(): self.max_kv_splits = min(self.max_kv_splits, 16)`（`:339-340`）；`if _is_cuda: use_pdl=is_arch_support_pdl() else: use_pdl=False`（`:352-355`）。
- **Triton attention kernel 的 MACA 调优常量**：decode kernel 固定 `BLOCK = 16 if _is_maca else 32`、带 `extra_kargs = {"scenario": "flashattn-fwd"}`、launch 时 `num_warps=4 if _is_maca`、`num_stages=1 if _is_maca`（`sglang/python/sglang/kernels/ops/attention/decode_attention.py:794`、`:823`、`:889-890`）；extend kernel 在 MACA 下 `Lq<=128→BLOCK_M/N=(64,64)`、`Lq<=256→(64,32)`、否则 `(16,16)`，且 `num_warps=4 if _is_maca or Lq<=64 else 8`（`extend_attention.py:124-132`、`:152`），launch 同样注入 `scenario`（`:1089`）。
- **TileLang DSA 的 shared 上限证据**：`dsa/tilelang_kernel.py` 注释写明 C500x/C588 具有严格 64 KiB block 限制，D=512、H=32、BI=32 时 `Q_shared + KV_shared + S_shared = 68,608 B` 超出上限，因此 MACA 取 `head_tile = 16` 而其他平台保持 32（`sglang/python/sglang/kernels/ops/attention/dsa/tilelang_kernel.py:312-318`）。
- **DSA：包切换、默认后端与 sink/KV 限制**。`DeepseekSparseAttnBackend` 在 `is_maca()` 时 `from flash_mla import flash_mla_sparse_fwd`，否则 `from sgl_kernel.flash_mla import ...`（`dsa_backend.py:2934-2937`）；`MX_ENABLE_FLASH_MLA_OPT` 为真时额外传 `indices_all_valid_per_q=(indices_input != -1).all(dim=-1, keepdim=True)`（`:2986-2989`）；`if sink_input is not None or not is_maca(): vendor_kwargs["attn_sink"] = sink_input`，即 MACA 无 sink 时不传 `attn_sink`（`:2990-2991`）。`_use_triton_flashmla_kv` 在 MACA 保持 False（除非显式量化回退），因为上游 FP8 FlashMLA ABI 不解释 INT8 打包值（`:3437-3444`）；`_forward_flashmla_kv_maca`（`:3444-3513`）从 `flash_mla` 导入 `flash_mla_with_kvcache/get_mla_metadata`，断言 `physical_page_size == 64`，按 `MX_ENABLE_FLASH_MLA_OPT` 默认 true 传 `indices_all_valid_per_q`，并以 `is_fp8_kvcache=self.dsa_kv_cache_is_quantized` 调用；`dsa_kv_cache_store_int8` 在 MACA 不启用（`:3440`）。DSA 的 CUDAGraph/flashmla metadata 多处 `and not is_maca()` 守卫（`:1478`、`:1761`、`:1829`、`:2203`）。
- **DSV4：flash_mla sparse 与 v41 indexer 的 MACA 特判**。`deepseek_v4_backend.py` 的 `_dsv4_run_bf16_sparse_prefill_attention` 在 `_is_maca` 时 `from flash_mla import flash_mla_sparse_fwd`（`deepseek_v4_backend.py:422-426`），另一路径直接 `import flash_mla` 并调用 `flash_mla.flash_mla_sparse_fwd`（`:453-465`）；`_create_flashmla_metadata` 在 `_is_maca` 时 `import flash_mla` 并返回 `get_mla_metadata()[0]`（`:528-533`）。`dsv4/v41_indexer/__init__.py` 定义 `ENABLE_DEEPGEMM_INDEXER = envs.SGLANG_DSV41_FORCE_DEEPGEMM_INDEXER.get() and is_maca()`（`:30`）；`_use_deep_gemm_prefill` 在 `kind.is_int8 and is_maca()` 时以 `has_dense_int8_indexer()` 判断（`:79-95`），candidate indexer 的 MACA 分支故意绕过 `is_sm100_or_newer()` 检查，若 `DEEPGEMM_PAGED_SPARSE_MQA_LOGITS` 关闭则 prefill/decode 都退回 `dense_blocks`（`:142-147`）；dense_blocks 在 `kind.is_int8 and is_maca()` 时调用 `topk_transform_paged`（`dense_blocks.py:101-110`）。
- **QSA / DSA 辅助与模型级 override**：QSA `mqa.py` 在 `is_hip() or is_maca()` 时把 `head_alignment` 设为 16（CUDA MMA 8 宽 vs 另一路径 16 宽，`qsa/mqa.py:421`）；`dsa/utils.py` 的 index cache dtype 只在 `is_maca()` 或显式 `MX_NSA_INDEXER_CACHE_DTYPE` 时读取 env（`dsa/utils.py:39`），`resolve_paged_mqa_logits_metadata_fn` 在 `is_maca()` 时返回 `deep_gemm_wrapper.get_paged_mqa_logits_metadata`（`:416-421`）。`arg_groups/overrides.py` 在 `is_maca() and not glm53_flash_int8` 时把未显式设置的 DSA 默认设为 `prefill=flashmla_sparse`、`decode=flashmla_kv`（`overrides.py:771-778`）；Kimi-K3 模型 override 在 INT8 KV 且双后端均未设置时，MACA 选 `flashmla`，否则选 `triton`（`arg_groups/model_overrides/kimi_k3.py:58-73`），并且 `Kimi-K3 INT8 DCP` 要求 MACA 且后端组合为 `(None,None)`/`("flashinfer","flashmla")`/`("flashmla","flashmla")`（`:128-170`）。

## MoE 路由与 mctlassEx 融合路径

- **topk gate 的两条 MACA 路径**：`topk.py` 在 `is_maca()` 时导入 `mcoplib.triton_sglang_moe_fused_gate.moe_fused_gate`（`sglang/python/sglang/srt/layers/moe/topk.py:2037-2043`）；固定形状路径先计算 `gate_supported` 为 `(num_experts, num_expert_group, topk_group)` ∈ `{(256,8,4),(320,1,1),(384,1,1),(448,1,1)}` 且 `(top_k==8 && fused_shared==0) || (top_k==9 && fused_shared==1)`，当 `is_maca() and gate_supported and num_fused_shared_experts_for_gate == num_fused_shared_experts and not apply_routed_scaling_factor_on_output` 时调用 `sgl_kernel.fused_moe_gate_opt`（`:2697-2724`）。
- **Triton fused MoE 的 mctlassEx Python API**：`enable_mctlass_fused_moe_python_api = is_maca() and (os.getenv("ENABLE_MCTLASS_FUSED_MOE_PYTHON_API", "1") == "1")`（`python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py:165-173`），开启后导入 `from mctlassEx import FusedMoeGEMM` 并实例化 `gemm = FusedMoeGEMM()`（`:170-172`）。执行前按量化形态分别调用 `gemm.get_kernel_m(...)`：`use_int8_w8a8`（`:743-760`）、`use_fp8_w8a8`（含 blockwise 的 `group_size`，要求 `kernel_m > 0` 并把 `moe_align_block_size` 与两个 GEMM stage 对齐到同一 tile，`:770-793`）、`use_int4_w4a8`、`use_int4_w4a16`、`is_fp4_experts and use_fp4_w4a8`（`is_b_e2m1fp4x2=True, use_hier_scale=True`）、`fp4_w4a16` 与 `bf16`（`:815-890`）；`use_fp4_w4a8` 还断言 `is_fp4_experts`、`block_shape==[128,128]` 且必须开启 Python API（`:638-654`）。
- **kernel 层的 mctlass 输出约束与布局**：`fused_moe_triton_kernels.py` 同样以 `_is_maca` 与环境变量开启 `FusedMoeGEMM`（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:58-64`）。`mctlass_output_supported` 仅在 `bias is None and C.is_contiguous() and C.dtype == torch.bfloat16` 且非 `c_sorted/fuse_add_to_output/mask_output/lora_preserve_base/fuse_sum_all_reduce/fuse_swiglu` 时成立（`:856-870`）；`invoke_fused_moe_kernel` 的 mctlass 分支对 INT8 直接 `gemm(...)`，对 FP8 在 `block_shape is not None` 时要求 `A_scale = A_scale.T.contiguous()`、`B_scale = B_scale.transpose(1,2).contiguous()` 并传 `is_blockwise=True, group_size, is_scale_a_1d=True, is_scale_b_1d=False, scale_a_layout="m-major", scale_b_layout="n-major"` 与 `filter_expert`（`:979-1000`）。
- **DeepEP masked expert 布局只有 MACA 实现**：`deep_gemm.py` 的 `_run_masked_int8_gemm` 开头即 `if not is_maca() or self.config.activation != "silu": raise NotImplementedError(...)`，量化后调用 `grouped_gemm_nt_int8int8bf16_masked`，中间激活用 `silu_and_mul_masked(gateup_output, masked_m, self.swiglu_limit)`（`sglang/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:480-510`）。`_run_masked_int8_int4_gemm`（W4A8）只接受 `activation in ("silu","situ")`，`if not is_maca(): raise NotImplementedError(...)`，随后 `from mctlassEx import MaskedGroupedGEMM`，断言 BF16 激活、`w13_weight.dtype == torch.quint4x2`、per-channel scale 形状 `[E, N, 1]`（`:535-580`），下投影同样经 `silu_and_mul_masked`（`:620-622`）。
- **`ep_moe_kernels` 的 grouped GEMM 与 packed SiLU**：模块顶层直接 `from mctlassEx import MaskedGroupedGEMM, ContinuousGroupedGEMM` 与 `import mcoplib`（`python/sglang/kernels/ops/moe/ep_moe_kernels.py:31-32`），并用 `ENABLE_MACA_SGLANG_GROUPED_GEMM_MCTLASS_INT8`（默认 `1`）开关（`:34-35`）。grouped GEMM 的 INT4 W4A8 与 INT8 分支在开关打开时分别实例化 `ContinuousGroupedGEMM()`，调用 `get_blocksize_m`、`compute_m_num_tiles_indptr` 与 `gemm([M,N,K], ...)`（`:3028-3075`、`:3084-3100`）；关闭时才退回 Triton `grouped_gemm_triton_kernel_int8`（`:3096-3105`）。`silu_and_mul_masked` 仅在 MACA 可用，输出宽度为 `out_stride = (input.shape[-1] // 4 + 257) // 256 * 256`，经 `mcoplib_op.fused_silu_mul_dq_mask_quant` 写回（`:3385-3396`）。
- **DeepGEMM 配置层的 MACA 差异**：`_compute_enable_deep_gemm` 允许 `_is_maca` 跳过 `sm_version < 90` 检查，只要求 env 与可导入 `deep_gemm`（`deep_gemm_wrapper/configurer.py:37-52`）；`DEEPGEMM_BLACKWELL`、`DEEPGEMM_SCALE_UE8M0` 对 MACA 恒 False，`DEEPGEMM_NEED_TMA_ALIGNED_SCALES` 对 MACA 为 False（`:62-68`）；`_supports_paged_sparse_mqa_logits` 在 `_is_maca` 时单独检查 `int8_paged_sparse_mqa_logits` 等 API 是否存在（`:70-85`）。`entrypoint.py` 在 MACA 时把 backend 名设为 `mctlassEx`（若可导入）或 `torch_bf16`（`deep_gemm_wrapper/entrypoint.py:59-61`），`get_paged_mqa_logits_metadata` 在 MACA 且签名支持时传 `workers_per_sm=8`（`:67-77`）。

## 量化注册表与 mcoplib 绑定

- **注册表裁剪的精确名单**：非 MACA 才导入 `Mxfp4Config`、`Mxfp4W4A8Config`、`NvFp4OnlineConfig`、`QuarkInt4Fp8Config`、`W4AFp8Config`（`sglang/python/sglang/srt/layers/quantization/__init__.py:59-64`）；非 MACA 才把 `nvfp4_online`、`gptq_marlin`、`w4afp8`、`quark_int4fp8_moe`、`humming`、`mxfp_w4a8` 加入 `BASE_QUANTIZATION_METHODS`（`:93-103`）；`mxfp4` 也只在 `not _is_maca and (is_cpu() or is_cuda() or ...)` 时注册（`:110-116`）。`CPU_QUANTIZATION_METHODS` 同样 `if not _is_maca: ...["mxfp4"]`（`:168-169`）。`get_quantization_config` 先检查表内存在，再对 `current_platform.is_out_of_tree()` 调 `current_platform.get_quantization_config(quantization)`，返回非 None 即用（`:175-195`）。
- **FP8 capability 与 marlin 门控**：`Fp8Config.get_min_capability` 在 `use_mxfp8 and _mxfp8_to_block_fp8_required` 时，MACA 返回 80，其他返回 94；未转换的 `use_mxfp8` 返回 100，否则 80（`sglang/python/sglang/srt/layers/quantization/fp8.py:324-337`）。`Fp8LinearMethod` 的 `self.use_marlin = False`，只有 `_is_cuda and not is_maca()` 才读取 `SGLANG_FORCE_FP8_MARLIN` 与 `can_auto_enable_marlin_fp8()`（`:512-519`）；`can_auto_enable_marlin_fp8()` 第一行 `if _is_maca: return False`（`fp8_utils.py:2543-2546`）。
- **FP8 block linear 分派**：`dispatch_w8a8_block_fp8_linear` 在 `weight_block_size == [32, 32] and (is_sm90 or is_maca) and ENABLE_JIT_DEEPGEMM and (backend.is_auto() or backend.is_deep_gemm())` 时返回 `deepgemm_w8a8_block_fp8_linear_with_fallback`（`fp8_utils.py:628-643`）；`_deepgemm_block_fp8_supported` 对 `[32,32]` 的 MACA/SM90 条件为 `n % 8 == 0 and k % 32 == 0`，输出必须 BF16（`:1289-1297`）；其他非 128 块宽走 Triton（`:642-643`）。
- **W8A8 INT8 与 CompressedTensors**：`w8a8_int8.py` 在 `_is_cuda` 内再 `if is_maca(): from sgl_kernel import cutlass_scaled_mm as int8_scaled_mm`（`sglang/python/sglang/srt/layers/quantization/w8a8_int8.py:48-49`）；CompressedTensors W8A8 同样按 MACA 导入（`compressed_tensors_w8a8_int8.py:30-35`），`get_min_capability` 对 MACA 返回 75 而非 80（`:101-102`），`apply_weights` 在 MACA 断言 `self.input_symmetric`（`:195-196`）。`cutlass_mm.py` 的 `_scaled_mm` 在 MACA 且 `out_dtype != bfloat16` 时抛 `NotImplementedError("MACA W8A8 GEMM requires BF16 output: mctlassEx does not support FP16 output")`（`sglang/python/sglang/kernels/aot/python/sgl_kernel/cutlass_mm.py:9-13`）；2D 输入走 `mctlassExHandleWrapper().mctlass_w8a8_scaled_mm_azp(...)`，3D 走 `mctlassEx.ScaledGEMM`（`:39-65`）。
- **MXFP4 的 MACA 形态**：`Mxfp4MoEMethod` 中 `create_bias = with_bias or (not _is_hip and not is_maca())`，即 MACA 不创建 `w13_weight_bias`（`mxfp4.py:648-649`）；DeepGEMM/Mega 分支在 MACA 只把 `w13_weight_scale`/`w2_weight_scale` `transpose(1,2).contiguous()`，不走 `deep_gemm.transform_sf_into_required_layout`（`:738-745`）；普通分支在 `is_maca()` 时若 `use_mxfp4_w4a8` 先 `cast_e2m1fn_to_e4m3fn(layer.w13_weight, layer.w13_weight_scale)` 得到 `w13_weight_scale_b/_t`，然后同样 transpose scale（`:1189-1202`）。`mxfp4_flashinfer_trtllm_moe.py` 顶层 `if is_flashinfer_available() and not is_maca():` 才导入 flashinfer 的 shuffle/permute 与 `trtllm_fp4_block_scale_routed_moe`（`mxfp4_flashinfer_trtllm_moe.py:29-37`）。
- **`mcoplib._C` 的 FP8 绑定与参数顺序**：`fp8_kernel.py` 在 `_is_maca and envs.SGLANG_USE_MCOPLIB.get()` 时 `import mcoplib._C`，取得 `torch.ops._C.dynamic_per_token_scaled_fp8_quant.default`、`dynamic_scaled_fp8_quant.default`、`static_scaled_fp8_quant.default`、`per_token_group_fp8_quant.default`（`sglang/python/sglang/kernels/ops/quantization/fp8_kernel.py:104-122`）；加载成功且 `(_is_cuda or _is_maca)` 时定义包装 `sgl_per_token_quant_fp8(input, output_q, output_s)` 转调 `_mcoplib_per_token_quant_fp8(output_q, input, output_s, None)`，`sgl_per_tensor_quant_fp8` 按 `is_static` 分流（`:181-201`）；若 mcoplib 未加载且 `_is_maca`，仅当 `input.shape[-1] == 128` 才用 `torch.ops.sgl_kernel.per_token_cast_to_fp8`，否则走 `_native_sgl_per_token_quant_fp8`（`:202-220`）。
- **Packed INT8 与 layernorm 自定义 op**：`per_token_quant_int8_pack` 仅 MACA 可用，要求 BF16 2D contiguous 输入，`packed_size = (hidden_size // 2 + 257) // 256 * 256`，经 `mcoplib.op.per_token_quant_int8_pack(output, routed_input)` 写出（`int8_kernel.py:213-247`）。`layernorm.py` 从 `mcoplib.custom_ops` 导入 `fused_add_rms_norm_dynamic_per_token_quant_padding_output`，并以 `torch.library.Library("sglang", "FRAGMENT")` 定义同名 schema、`CUDA` impl 与 fake impl；impl 把输出前部且将 `input.shape[-1] + 4` 之后的 padding 零初始化，返回 `(output.view(uint8), output_rms, output_quant_int8, scales)`（`sglang/python/sglang/srt/layers/layernorm.py:50-112`）。
- **AOT `sgl_kernel` 命名空间归属**：`sgl_kernel/__init__.py` 读取 `sgl_kernel.platform.is_maca/use_mcoplib`，`use_mcoplib(_is_maca)` 为真时 `import mcoplib._C`、`import mcoplib.sgl_grouped_gemm_cuda`、`import mcoplib.sgl_kernel as common_ops`，注释写明“On MACA, mcoplib owns the sgl_kernel torch operator namespace”（`sglang/python/sglang/kernels/aot/python/sgl_kernel/__init__.py:21-33`）；`if not _is_maca:` 才导入 `cutlass_moe`、`gemm`（`fp8_scaled_mm/int8_scaled_mm/sgl_per_token_group_quant_*`）与 `moe.fp8_blockwise_scaled_grouped_mm`（`:35-50`）；`cutlass_mm` 与 `sgl_kernel.moe` 的 `fused_moe_gate_opt` 等仍无条件再导出（`:54-105`）。

## JIT、编译边界与 CUDAGraph 钩子

- **工具链回退链**：`cuda_home()` 先读 `CUDA_HOME`，否则 `shutil.which("nvcc")`，再否则 `if is_maca_runtime(): return $MACA_PATH/tools/cu-bridge`（默认 `/opt/maca`），最后 `/usr/local/cuda`（`sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:44-53`）；`maca_home()` 在 `MACA_PATH` 未设时从 `device_compiler_path()` 向上找 `cu-bridge/tools/<root>`，默认 `/opt/maca`（`:74-93`）；`device_compiler_path()` 在 `is_maca_runtime()` 且 `$cuda_home/bin/nvcc` 不存在时返回 `$cuda_home/bin/cucc`（`:97-109`）。`deps.py` 的 flashinfer 依赖在 MACA 下允许缺失 `data/spdlog/include`（注释：MetaX FlashInfer 不打包 spdlog），其余 header 目录仍必须存在（`sglang/python/sglang/kernels/jit/utils/deps.py:55-84`）。
- **编译 flag 与 PDL**：`get_default_target_flags` 只在 `is_hip_runtime()` 分支加 `-DUSE_ROCM`/`-DHIP_FP8_TYPE_*`，其余（含 MACA）走 `arch.jit_flag`、`-std=c++20`、`-O3`、`--expt-relaxed-constexpr`（`sglang/python/sglang/kernels/jit/utils/arch.py:109-133`）；`is_arch_support_pdl()` 在 `is_hip_runtime() or is_musa_runtime() or is_maca_runtime()` 时返回 False，否则要求 `get_jit_cuda_arch().major >= 9`（`:172-176`）。attention backend 层对应地在非 CUDA 把 `use_pdl` 设为 False（`triton_backend.py:352-355`）。
- **`sgl_kernel/utils.cuh` 的 `__MACACC__` 语义**：架构检测 `#if !defined(USE_ROCM) && !defined(__MACACC__)` 才要求 `SGL_CUDA_ARCH` 已注入并执行 `static_assert(__CUDA_ARCH__ == SGL_CUDA_ARCH)`，否则 `SGL_ARCH_HOPPER_OR_GREATER` 与 `SGL_ARCH_BLACKWELL_OR_GREATER` 都为 0（`sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:137-155`）；`kMaxVecBytes = SGL_ARCH_BLACKWELL_OR_GREATER ? 32 : 16`（`:157`）；`kWarpThreads = 32`（`:171-173`）；`get_lane_id<kNumThreads>()` 在 `__MACACC__` 下用 `threadIdx.x % kNumThreads`，注释说明 cu-bridge 不支持 PTX lane-id 寄存器指令（`:172-184`）。
- **CUDAGraph / 模型钩子**：Triton backend 对 MACA DSpark 草稿用 `get_cuda_graph_max_batch_size` 扩展 `max_bs`，并把 `is_replicated_dspark_draft` 置为 `(_is_hip or is_maca()) and is_draft_worker and spec_algorithm.is_dspark()`（`triton_backend.py:215-222`、`:264-270`）；DSV4 backend 在 MACA 且 `is_dsv41`、`InterleaveContextParallelMetadata`、prefill graph disabled 时保留 eager interleave 路由（`deepseek_v4_backend.py:3037-3047`），并在 `kind.is_int8 and _is_maca` 时走 `_set_index_k_int8`（`:3968-3975`）。`deepseek_v4_hook.py` 的 `_validate_maca_dsv4_dcp` 要求 `attn_tp_size % dcp_size == 0`、kv_cache_dtype 仅 `bf16/bfloat16/int8`、`attn_cp_size==1`、禁 `enable_hisparse`、投机仅 `None/DSPARK`、仅 colocated 或 `--disaggregation-mode decode --disaggregation-transfer-backend fake`、禁 `enable_two_batch_overlap` 与 `dsv4_attn_backend=="trtllm"`，并限制 prefill 必须 eager、decode 只能 eager 或 full CUDA graph（`sglang/python/sglang/srt/arg_groups/deepseek_v4_hook.py:36-112`）。
- **DeepGEMM wrapper 的 MACA 配置**：`_compute_enable_deep_gemm()` 对 `_is_maca` 跳过 SM 版本门槛但仍要求 `SGLANG_ENABLE_JIT_DEEPGEMM` 与 `import deep_gemm` 成功（`sglang/python/sglang/srt/layers/deep_gemm_wrapper/configurer.py:37-52`）；`DEEPGEMM_BLACKWELL` 与 `DEEPGEMM_SCALE_UE8M0` 在 MACA 恒 False，`DEEPGEMM_NEED_TMA_ALIGNED_SCALES` 恒 False（`:62-68`）；`_supports_paged_sparse_mqa_logits` 对 MACA int8 额外检查 `get_paged_sparse_mqa_logits_metadata`/`int8_paged_sparse_mqa_logits` 可调用（`:70-85`）。

## 硬件约束与执行流

C500 的硬件基线（见 [C500 硬件卡](../../../metax/hardware/guides/c500.md)）：104 AP、每 AP 2048 threads（4 PEU × 8 resident waves × 64）、每 block ≤1024 threads、AP 级 64 KiB shared、131072×32-bit 寄存器、wave=64。由此得到三条直接约束本卡分派公式：

1. **保守活跃 wave 估算**（`c500.md:178`）：`StaticActiveWarp = min(floor(2048 / mtreg), floor(800 / streg))`。在 104 STREG 时得 7 waves/PEU，低于硬件最大 8，是保守上界，不是实测 occupancy；Triton/mctlass kernel 的 `num_warps` 与 `BLOCK_*` 选择必须按编译占用率报告复核。
2. **Block 级 shared 上限**：MACA shared 硬上限 65,536 B/block；TileLang DSA kernel 在 D=512、H=32、BI=32 下 `Q_shared + KV_shared + S_shared = 68,608 B > 65,536 B`，故必须 `head_tile = 16`（`sglang/python/sglang/kernels/ops/attention/dsa/tilelang_kernel.py:312-318`）。
3. **逻辑 warp 与硬件 wave 分离**：JIT 头文件把 `kWarpThreads` 固定为 32（`sgl_kernel/utils.cuh:171-173`），但 C500 wave 是 64 线程，任何 64-lane shuffle mask 或默认完整 wave 的假设都必须显式复核；`__MACACC__` 下 `get_lane_id` 用 `threadIdx.x % kNumThreads` 而非 `%laneid`（`:172-184`）。

```text
量化入口
  get_quantization_config(name)
    ├─ name ∉ QUANTIZATION_METHODS (MACA 已删 mxfp4/nvfp4_online/gptq_marlin/...)
    │     -> ValueError
    ├─ current_platform.is_out_of_tree()
    │     -> platform.get_quantization_config(name)（非 None 即返回）
    └─ 默认 QUANTIZATION_METHODS[name]
          ├─ fp8 / mxfp8:
          │    block [32,32] + (is_sm90 | is_maca) + ENABLE_JIT_DEEPGEMM
          │        -> deepgemm_w8a8_block_fp8_linear_with_fallback
          │    other non-128 -> triton_w8a8_block_fp8_linear
          │    marlin: is_maca -> 永不启用
          └─ w8a8_int8 / compressed-tensors:
               is_maca -> sgl_kernel.cutlass_scaled_mm -> mctlassEx (BF16 only)

Attention 前向
  FlashInfer(_is_maca): plan(omit backend/split kwargs) -> _maca_fast_decode_plan
  Triton(is_maca): max_kv_splits<=16, BLOCK=16, warps=4, stages=1, use_pdl=False
  DSA/DSV4(is_maca): flash_mla package -> sparse_fwd / with_kvcache
       └─ v41 indexer: ENABLE_DEEPGEMM_INDEXER = env && is_maca()
            int8 + is_maca -> has_dense_int8_indexer() ? deep_gemm : dense_blocks

MoE 执行
  topk: is_maca -> mcoplib.triton_sglang_moe_fused_gate
        fixed shapes -> sgl_kernel.fused_moe_gate_opt
  fused_moe: is_maca && ENABLE_MCTLASS_FUSED_MOE_PYTHON_API
        -> FusedMoeGEMM.get_kernel_m() -> stage1/stage2 BLOCK_SIZE_M 同步
  deep_gemm masked: INT8 -> silu_and_mul_masked + grouped_gemm_int8int8bf16
                    W4A8 -> mctlassEx.MaskedGroupedGEMM
  ep_moe grouped INT8: is_maca + env -> ContinuousGroupedGEMM
```

## 陷阱五问速记表

| # | 现象 / 问题 | 真实陷阱 | 根因与证据 | 规避 / 检查 |
|---|---|---|---|---|
| 1 | 看到 `is_cuda()` 为真就以为不是 MACA | MACA torch 版本串含 `metax`，`is_cuda()` 仍可能为真 | `is_maca()` 看 `torch.__version__`，两判定独立（`common.py:158-159`、`:209-210`） | 任何 `_is_cuda` 分支内再显式 `is_maca()`；如 `w8a8_int8.py:48-49` |
| 2 | 启动报 `Invalid quantization method: mxfp4/nvfp4_online/...` | MACA 导入期已从注册表删除这些方法 | `quantization/__init__.py:57-64`、`:93-103`、`:110-116` | 换 `fp8`/`mxfp8`/`w8a8_int8`/`compressed-tensors`，或由 OOT platform 提供 config |
| 3 | FlashInfer decode 在 graph replay 报参数错误 | MACA wrapper 只有 15 参 ABI，缺 `fixed_split_size`/`disable_split_kv`/`backend=`；multi-item scoring 未实现 | `flashinfer_backend.py:2289-2294`、`:2591-2668`、`:2673-2674` | 不要传 split/backend 参数；`prefix_len_ptr` 非空直接失败；按 `_cached_module.plan` 15 参调用 |
| 4 | MoE 在 MACA 上 BLOCK_SIZE_M 与 routing metadata 不一致导致越界 | `mctlassEx.get_kernel_m` 返回的 tile 必须与 `moe_align_block_size` 和 stage1/2 同步 | `triton_utils/fused_moe.py:774-793`、`fused_moe_triton_kernels.py:979-1000` | 三处共用同一 `BLOCK_SIZE_M`；`get_kernel_m > 0` 断言；不要单独改 stage 配置 |
| 5 | 量化/激活输出宽度被截断或 NaN 比较失败 | padding 输出按 256 对齐字节载体，`int8` 值被当作 BF16 浮点比较会误判 | `int8_kernel.py:213-247`（`(D//2+257)//256*256`）、`layernorm.py:70-112`、`ep_moe_kernels.py:3385-3396`（`(D//4+257)//256*256`） | 以 uint8 视图暴露给 AOT/functionalization；padding 区显式零初始化 |
| 6 | Triton attention 在 MACA 出现 shared 超限或 PDL 编译失败 | MACA 无 PDL 支持且 shared 上限 64 KiB | `arch.py:172-176`、`tilelang_kernel.py:312-318`、`decode_attention.py:889-890` | `use_pdl=False`；小 tile（`BLOCK=16`/`head_tile=16`/`num_stages=1`）；压缩 `BLOCK_M/N` |

## 源码证据（固定 HEAD）

固定修订：`sglang@1c1ca8ba367ba7ff3032870c30fd197926164d1f`。下表行号与正文引用一一对应，未列出的文件不代表没有 MACA 分支。

| 路径 | 行范围 | 说明 |
|---|---|---|
| `python/sglang/srt/utils/common.py` | 138-215 | `is_hip`/`is_cuda`/`is_maca` 判定 |
| `python/sglang/srt/layers/quantization/__init__.py` | 57-64, 93-116, 168-195 | MACA 注册表裁剪与 OOT 查询 |
| `python/sglang/srt/layers/quantization/fp8.py` | 324-337, 512-519 | FP8 min capability 与 marlin 禁启用 |
| `python/sglang/srt/layers/quantization/fp8_utils.py` | 628-643, 1289-1297, 2543-2546 | block fp8 分派与 deepgemm 条件 |
| `python/sglang/srt/layers/quantization/w8a8_int8.py` | 48-52 | MACA `cutlass_scaled_mm` 导入 |
| `python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a8_int8.py` | 30-35, 101-102, 195-196 | INT8 导入、capability 75、对称断言 |
| `python/sglang/srt/layers/quantization/mxfp4.py` | 648-649, 738-745, 1189-1202 | 无 bias、scale transpose、W4A8 cast |
| `python/sglang/srt/layers/quantization/mxfp4_flashinfer_trtllm_moe.py` | 29-37 | MACA 跳过 trtllm 导入 |
| `python/sglang/kernels/ops/quantization/fp8_kernel.py` | 104-122, 181-220 | mcoplib `_C` 绑定与参数顺序 |
| `python/sglang/kernels/ops/quantization/int8_kernel.py` | 213-247 | `per_token_quant_int8_pack` |
| `python/sglang/srt/layers/layernorm.py` | 50-112 | mcoplib padding 量化自定义 op |
| `python/sglang/kernels/aot/python/sgl_kernel/__init__.py` | 21-50, 54-105 | mcoplib 命名空间归属 |
| `python/sglang/kernels/aot/python/sgl_kernel/cutlass_mm.py` | 8-20, 39-65 | MACA mctlassEx W8A8 约束 |
| `python/sglang/srt/layers/moe/topk.py` | 2037-2043, 2697-2724 | MACA gate 与 `fused_moe_gate_opt` |
| `python/sglang/srt/layers/moe/moe_runner/triton_utils/fused_moe.py` | 165-173, 743-760, 770-793 | `FusedMoeGEMM` 与 `get_kernel_m` |
| `python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py` | 58-64, 856-870, 979-1000 | mctlass 输出约束与 FP8 布局 |
| `python/sglang/srt/layers/moe/moe_runner/deep_gemm.py` | 480-510, 535-580, 620-622 | masked INT8/W4A8 |
| `python/sglang/kernels/ops/moe/ep_moe_kernels.py` | 31-35, 3028-3105, 3385-3396 | grouped INT8 与 packed SiLU |
| `python/sglang/srt/layers/attention/triton_backend.py` | 215-222, 264-270, 339-340, 352-355 | DSpark 草稿、split 上限、PDL |
| `python/sglang/srt/layers/attention/flashinfer_backend.py` | 86-87, 511, 837-856, 2289-2345, 2591-2674 | MACA plan 与参数裁剪 |
| `python/sglang/srt/layers/attention/dsa_backend.py` | 2934-2992, 3437-3513, 3440 | flash_mla 导入、sink/KV 限制、MACA KV 路径 |
| `python/sglang/srt/layers/attention/deepseek_v4_backend.py` | 422-426, 453-465, 528-533, 3037-3047, 3968-3975 | DSV4 flash_mla 与 int8 index |
| `python/sglang/srt/layers/attention/dsv4/v41_indexer/__init__.py` | 30, 79-95, 142-147 | ENABLE_DEEPGEMM_INDEXER 与 candidate 分支 |
| `python/sglang/srt/layers/attention/dsv4/v41_indexer/dense_blocks.py` | 101-110 | int8+is_maca 的 `topk_transform_paged` |
| `python/sglang/kernels/ops/attention/decode_attention.py` | 794, 823, 889-890 | decode kernel MACA 常量 |
| `python/sglang/kernels/ops/attention/extend_attention.py` | 124-132, 152, 1089 | extend kernel MACA tile |
| `python/sglang/kernels/ops/attention/dsa/tilelang_kernel.py` | 312-318 | 64 KiB shared 与 `head_tile=16` |
| `python/sglang/srt/arg_groups/overrides.py` | 771-778 | DSA 默认后端 |
| `python/sglang/srt/arg_groups/model_overrides/kimi_k3.py` | 58-73, 128-170 | Kimi-K3 INT8 与 DCP |
| `python/sglang/srt/arg_groups/deepseek_v4_hook.py` | 36-112 | MACA DCP 约束 |
| `python/sglang/kernels/jit/utils/compile/toolchain.py` | 44-53, 74-93, 97-109 | cu-bridge / cucc 解析 |
| `python/sglang/kernels/jit/utils/arch.py` | 109-133, 172-176 | flags 与 PDL |
| `python/sglang/kernels/jit/include/sgl_kernel/utils.cuh` | 137-155, 171-184 | `__MACACC__`、warp 常量、lane id |
| `python/sglang/srt/layers/deep_gemm_wrapper/configurer.py` | 37-52, 62-85 | DeepGEMM MACA 开关 |

## 未决问题与验证边界

- **未上机**：本卡全部结论来自固定 SHA 的 Python/C++ 源码静态审计，`verify.unverified`；未在 C500/C550/C600-U 上跑过量化精度、吞吐或 correctness 验证。`StaticActiveWarp` 公式来自 `c500.md:178` 的保守口径，实际 occupancy 需编译器 register/shared 报告确认。
- **MACA 下 `is_cuda()` 的真实取值**：源码按 `if _is_cuda: if is_maca(): ...` 分支编写，暗示 MetaX torch 同时报告 `torch.cuda.is_available()` 与 `torch.version.cuda` 非空；本卡未在目标环境实测 `is_cuda()`/`is_hip()` 返回值，需在真实 torch_maca 环境断言。
- **`flash_mla` 包来源与 ABI**：`dsa_backend.py`/`deepseek_v4_backend.py` 在 MACA 从顶层 `flash_mla` 导入而非 `sgl_kernel.flash_mla`；`_forward_flashmla_kv_maca` 的 `page_size=64`、`is_fp8_kvcache` 与 `indices_all_valid_per_q` 参数依赖该包实现，固定 SKU 上是否具备相同签名未验证。
- **`mctlassEx` 版本耦合**：`FusedMoeGEMM.get_kernel_m`、`MaskedGroupedGEMM`、`ContinuousGroupedGEMM`、`ScaledGEMM`、`mctlassExHandleWrapper` 由外部 mctlassEx 包提供；本卡只证明 sglang 侧调用与断言，未确认各 SKU 的 mctlassEx wheel 是否全部导出这些符号。
- **环境开关组合未穷举**：`ENABLE_MCTLASS_FUSED_MOE_PYTHON_API=0`、`SGLANG_USE_MCOPLIB=0`、`ENABLE_MACA_SGLANG_GROUPED_GEMM_MCTLASS_INT8=0` 会分别退回 Triton / 原生 kernel / Triton grouped GEMM，回退路径的数值一致性与性能未上机比较。
- **运行时长尾**：`flashinfer_backend._maca_fast_decode_plan` 依赖 `_cached_module` 在 warmup 阶段已建立、`global_override_indptr_cpu` 与固定 batch size；DSpark/CUDA graph 组合下的 buffer 生命周期与 replay 时序未做 runtime trace。

相关卡：[vLLM-metax Python 层分派](../../vllm/guides/vllm-metax-python-platform-attention-moe-and-quant-dispatch.md)、[vLLM-metax C++ kernels](../../vllm/guides/vllm-metax-csrc-attention-mamba-moe-and-router-kernels.md)、[SGLang MACA JIT/HiCache/Humming](sglang-maca-jit-kernels-hicache-and-humming-quant.md)、[Attention 专题](attention.md)、[MoE 分派](maca-moe-dispatch.md)、[量化专题](quantization.md)、[Kernels 专题](kernels.md)。
