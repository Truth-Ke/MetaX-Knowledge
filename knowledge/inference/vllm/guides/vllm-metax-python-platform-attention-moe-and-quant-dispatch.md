---
type: Guide
title: 'vLLM-metax Python 运行时架构：平台插件、Attention/MLA 后端、MoE Oracle/mctlassEx 分派与量化路由'
description: '固定源码 vLLM-metax@2b99eff7 的 vllm_metax Python 分派架构：MacaPlatformBase/MxsmlMacaPlatform/NonMxsmlMacaPlatform 的 OOT 枚举、ISA→capability 映射（isa>=16→8.9、15→8.6、10→8.0）、supports_fp8/verify_quantization 门控与 check_and_update_config 改写（禁用 cascade、强制 MLA prefill=FLASH_ATTN、追加 mx_sparse_attn_indexer/mx_deepseek_v4_attention、H={hidden} MoE 调参目录、sleep_backend cumem→macamem、warmup 开关）；attention 优先级（MLA: FLASHMLA/TRITON_MLA/FLASHMLA_SPARSE；非 MLA: FLASH_ATTN/TRITON_ATTN/FLASHINFER/FLEX/TURBOQUANT）与本地注册表（MiniMax M3 走可移植 Triton，CUTLASS_MSA/TRITON_MSA 均指向它）；FlashMLA/FlashAttention FA2/FA3 版本与几何、FlashInfer log2-LSE→ln 转换与 fast_decode_plan 替换、TritonMLA split-KV（max_splits=sm*2、min 512 work/split）、DSA/DSV4 稀疏 flash_mla 与 mx_* custom op；MoE oracle 优先级（FP8: DEEPGEMM/TRITON/BATCHED_DEEPGEMM/BATCHED_TRITON、INT8: TRITON/BATCHED_TRITON/BATCHED_DEEPGEMM、WNA16: 仅 TRITON、非量化: TRITON/BATCHED_TRITON）、mctlassEx FusedMoeGEMM Python API 的 get_kernel_m 联动 BLOCK_SIZE_M、filter_expert 契约、DeepEP LL/HT/naive 与 masked INT8/W4A8 约束；量化方法注册表（MacaFp8Config/MacaDeepseekV41FP8Config/MacaMxfp4Config/MacaMiniMaxM3MxFp8Config）与 OOT linear kernel（MctlassFp8BlockScaledMMKernel block-32、MctlassScaledMMLinearKernel、EmulationMxfp8LinearKernel、GPTQ/AWQ mp）；mcoplib/_C 预编译开关与 USE_PRECOMPILED_KERNEL 编译因子、CUDAGraphWrapper/sleep macamem/msprobe Worker；status draft，未上机。'
tags:
- task.lookup
- task.implementation
- task.migration
- topic.architecture
- topic.attention
- topic.quantization
- topic.runtime
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: vllm-platform
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L27-L113
  locator: vllm_metax/platform.py
  role: implementation
- key: vllm-platform-class
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L138-L290
  locator: vllm_metax/platform.py
  role: implementation
- key: vllm-platform-config
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L297-L394
  locator: vllm_metax/platform.py
  role: implementation
- key: vllm-platform-backends
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L405-L549
  locator: vllm_metax/platform.py
  role: implementation
- key: vllm-platform-cap
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L599-L740
  locator: vllm_metax/platform.py
  role: implementation
- key: vllm-platform-mxsml
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L782-L840
  locator: vllm_metax/platform.py
  role: implementation
- key: vllm-attn-registry
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/registry.py#L1-L63
  locator: vllm_metax/v1/attention/registry.py
  role: implementation
- key: vllm-flashmla-ops
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/flashmla.py#L14-L131
  locator: vllm_metax/v1/attention/ops/flashmla.py
  role: implementation
- key: vllm-triton-mla
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/backends/mla/triton_mla.py#L46-L79
  locator: vllm_metax/v1/attention/backends/mla/triton_mla.py
  role: implementation
- key: vllm-triton-mla-fwd
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/backends/mla/triton_mla.py#L255-L354
  locator: vllm_metax/v1/attention/backends/mla/triton_mla.py
  role: implementation
- key: vllm-fa-utils
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/backends/fa_utils.py#L30-L159
  locator: vllm_metax/v1/attention/backends/fa_utils.py
  role: implementation
- key: vllm-fa-interface
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/third_party/fa_interface.py#L30-L96
  locator: vllm_metax/third_party/fa_interface.py
  role: header
- key: vllm-flashmla-backend
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/backends/mla/flashmla.py#L61-L104
  locator: vllm_metax/v1/attention/backends/mla/flashmla.py
  role: implementation
- key: vllm-flashinfer-backend
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/backends/flashinfer.py#L282-L325
  locator: vllm_metax/v1/attention/backends/flashinfer.py
  role: implementation
- key: vllm-flashinfer-plan
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/backends/flashinfer.py#L620-L668
  locator: vllm_metax/v1/attention/backends/flashinfer.py
  role: implementation
- key: vllm-merge-py
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/merge_attn_states.py#L72-L187
  locator: vllm_metax/v1/attention/ops/merge_attn_states.py
  role: implementation
- key: vllm-fused-moe
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/fused_moe.py#L48-L59
  locator: vllm_metax/model_executor/layers/fused_moe/fused_moe.py
  role: implementation
- key: vllm-fused-moe-dispatch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/fused_moe.py#L1238-L1340
  locator: vllm_metax/model_executor/layers/fused_moe/fused_moe.py
  role: implementation
- key: vllm-fused-moe-config
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/fused_moe.py#L1554-L1737
  locator: vllm_metax/model_executor/layers/fused_moe/fused_moe.py
  role: implementation
- key: vllm-oracle-fp8
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/fp8.py#L32-L116
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/fp8.py
  role: implementation
- key: vllm-oracle-unquant
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/unquantized.py#L25-L62
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/unquantized.py
  role: implementation
- key: vllm-oracle-int8
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/int8.py#L37-L97
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/int8.py
  role: implementation
- key: vllm-oracle-wna16
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/int_wna16.py#L32-L75
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/int_wna16.py
  role: implementation
- key: vllm-oracle-mxfp4
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/oracle/mxfp4.py#L33-L150
  locator: vllm_metax/model_executor/layers/fused_moe/oracle/mxfp4.py
  role: implementation
- key: vllm-triton-moe
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py#L360-L450
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py
  role: implementation
- key: vllm-triton-moe-wna16
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py#L895-L1035
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py
  role: implementation
- key: vllm-masked-int8
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/masked_int8_moe.py#L140-L235
  locator: vllm_metax/model_executor/layers/fused_moe/masked_int8_moe.py
  role: implementation
- key: vllm-source-packed
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/source_packed_dispatch.py#L84-L260
  locator: vllm_metax/model_executor/layers/fused_moe/source_packed_dispatch.py
  role: implementation
- key: vllm-all2all
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/all2all_utils.py#L30-L90
  locator: vllm_metax/model_executor/layers/fused_moe/all2all_utils.py
  role: implementation
- key: vllm-python-api-ops
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/quantization/_python_api_ops.py#L1-L130
  locator: vllm_metax/model_executor/layers/quantization/_python_api_ops.py
  role: implementation
- key: vllm-quant-registry
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/__init__.py#L1-L15
  locator: vllm_metax/registry/quant_config/__init__.py
  role: implementation
- key: vllm-qconfig-fp8
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/fp8.py#L50-L140
  locator: vllm_metax/registry/quant_config/fp8.py
  role: implementation
- key: vllm-qconfig-dsv4
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/deepseek_fp8.py#L24-L59
  locator: vllm_metax/registry/quant_config/deepseek_fp8.py
  role: implementation
- key: vllm-qconfig-mxfp4
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/mxfp4.py#L36-L90
  locator: vllm_metax/registry/quant_config/mxfp4.py
  role: implementation
- key: vllm-qconfig-minimax
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/minimax_m3.py#L30-L80
  locator: vllm_metax/registry/quant_config/minimax_m3.py
  role: implementation
- key: vllm-linear-fp8
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/linear_kernels/fp8.py#L31-L95
  locator: vllm_metax/registry/linear_kernels/fp8.py
  role: implementation
- key: vllm-linear-int8
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/linear_kernels/int8.py#L27-L73
  locator: vllm_metax/registry/linear_kernels/int8.py
  role: implementation
- key: vllm-linear-mp
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/linear_kernels/mp.py#L28-L90
  locator: vllm_metax/registry/linear_kernels/mp.py
  role: implementation
- key: vllm-cutlass-ops
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/quantization/_cutlass_ops.py#L9-L80
  locator: vllm_metax/model_executor/layers/quantization/_cutlass_ops.py
  role: implementation
- key: vllm-custom-ops-py
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/_custom_ops.py#L25-L30
  locator: vllm_metax/_custom_ops.py
  role: implementation
- key: vllm-custom-ops-quant
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/custom_ops/layers/quantization/input_quant_fp8.py#L8-L30
  locator: vllm_metax/registry/custom_ops/layers/quantization/input_quant_fp8.py
  role: implementation
- key: vllm-sparse-indexer
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/custom_ops/layers/sparse_attn_indexer/sparse_attn_indexer.py#L163-L260
  locator: vllm_metax/registry/custom_ops/layers/sparse_attn_indexer/sparse_attn_indexer.py
  role: implementation
- key: vllm-indexer-topk
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/indexer_topk.py#L143-L235
  locator: vllm_metax/model_executor/layers/indexer_topk.py
  role: implementation
- key: vllm-sleep-backend
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/device_allocator/sleep_mode_backend.py#L29-L78
  locator: vllm_metax/device_allocator/sleep_mode_backend.py
  role: implementation
- key: vllm-worker
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/worker/gpu_worker.py#L1-L45
  locator: vllm_metax/v1/worker/gpu_worker.py
  role: implementation
- key: vllm-envs
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/envs.py#L16-L134
  locator: vllm_metax/envs.py
  role: constraint
aliases:
- vLLM-metax Python 平台分派
- MacaPlatformBase ISA capability
- mctlassEx FusedMoeGEMM Python API
- DeepSeek V4 FP8 MctlassFp8LinearMethod
- MacaFlashInfer log2 LSE
- MacaTritonMLABackend split-KV
- USE_PRECOMPILED_KERNEL 编译因子
- vllm-metax mx_sparse_attn_indexer
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: platform-plugin-routing
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-platform
  - vllm-platform-class
  - vllm-platform-config
  - vllm-platform-cap
  - vllm-platform-mxsml
  - vllm-envs
  locator: vllm_metax/platform.py#L138-L290
  note: 'MacaPlatformBase 使用 PlatformEnum.OOT、device_name="maca"、device_type="cuda"、dispatch_key="CUDA"；MxsmlMacaPlatform 把 mxSml ISA 版本映射为 8.9/8.6/8.0；import_kernels 按 USE_PRECOMPILED_KERNEL（默认 1）在 mcoplib._C/_moe_C/sgl_kernel 与 vllm_metax._C_stable_libtorch/_moe_C_stable_libtorch 间切换，源构建缺失扩展时直接抛 ImportError；check_and_update_config 改写 sleep_mode_backend=cumem→macamem、禁 cascade attention、强制 MLA prefill=FLASH_ATTN、追加 mx_sparse_attn_indexer{,_bf16,_int8}/mx_deepseek_v4_attention、按 hidden_size 设 VLLM_TUNED_CONFIG_FOLDER、enable_jit_warmup=True/cutedsl=False/flashinfer_autotune=False。'
- id: attention-backends
  kind: code
  section: Attention 后端注册与 MACA 适配
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-platform
  - vllm-platform-backends
  - vllm-attn-registry
  - vllm-flashmla-ops
  - vllm-triton-mla
  - vllm-triton-mla-fwd
  - vllm-fa-utils
  - vllm-fa-interface
  - vllm-flashmla-backend
  - vllm-flashinfer-backend
  - vllm-flashinfer-plan
  - vllm-merge-py
  locator: vllm_metax/v1/attention/registry.py#L1-L63
  note: '_get_backend_priorities 在 MLA 下仅 [FLASHMLA, TRITON_MLA, FLASHMLA_SPARSE]（CUTLASS_MLA/FLASHINFER_MLA/FLASH_ATTN_MLA 被注释），非 MLA 为 [FLASH_ATTN, TRITON_ATTN, FLASHINFER, FLEX_ATTENTION, TURBOQUANT]；registry 把 MINIMAX_M3_SPARSE/CUTLASS_MSA/TRITON_MSA 全指向 MiniMaxM3SparseBackend（可移植 Triton），FLASHMLA→MacaFlashMLABackend，TRITON_MLA→MacaTritonMLABackend 等；FlashMLA 仅 sparse/dense 支持标志恒 True，dense FP8 元数据入口抛 NotImplementedError；FA3 仅 capability==(8,9) 且 FP8 或 FA2 不可用时启用，FA4 明确未实现；FlashInfer 在 MetaX 分支自定义 fast_plan_decode（MACA plan 不含 fixed_split_size/disable_split_kv/o_data_type/block_tables/seq_lens，cudagraph 路径走 15 参 _cached_module.plan），并把 log2 LSE 转 ln 后调 merge_attn_states；TRTLLM attention 与 attention sinks 明确不支持。'
- id: moe-oracle-mctlass
  kind: code
  section: MoE 分派：Oracle 优先级、mctlassEx Python API 与 Triton 回退
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-fused-moe
  - vllm-fused-moe-dispatch
  - vllm-fused-moe-config
  - vllm-oracle-fp8
  - vllm-oracle-unquant
  - vllm-oracle-int8
  - vllm-oracle-wna16
  - vllm-oracle-mxfp4
  - vllm-triton-moe
  - vllm-triton-moe-wna16
  - vllm-masked-int8
  - vllm-source-packed
  - vllm-all2all
  - vllm-python-api-ops
  locator: vllm_metax/model_executor/layers/fused_moe/fused_moe.py#L1238-L1340
  note: 'oracle 优先级：FP8=[DEEPGEMM,TRITON,BATCHED_DEEPGEMM,BATCHED_TRITON]；非量化=[TRITON,BATCHED_TRITON]（LoRA 强制 TRITON）；INT8=[TRITON,BATCHED_TRITON,BATCHED_DEEPGEMM]；WNA16 仅 [TRITON] 且拒绝 bias/AutoAWQ/AutoGPTQ desc_act/actorder group；MXFP4 走 select_deepseek_v4_mxfp4_moe_backend 与 mctlassEx。mctlass Python API（_python_api_ops 包装 FusedMoeGEMM/ScaledGEMM）在 MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE=1 时按量化形态调用 get_kernel_m 并回写 stage1/stage2 BLOCK_SIZE_M；filter_expert=True 仅在 expert_map 存在时设定（否则 -1 expert_id 会 trap）；should_moe_wna16_use_cuda 依赖 current_platform.is_cuda() 而 OOT 平台为 false，故 WNA16 走 Triton；DeepEP 只支持 LL/HT/naive ag-rs。'
- id: quantization-routing
  kind: code
  section: 量化路由：FP8/MXFP4/INT8/WNA16 与方法注册
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-quant-registry
  - vllm-qconfig-fp8
  - vllm-qconfig-dsv4
  - vllm-qconfig-mxfp4
  - vllm-qconfig-minimax
  - vllm-linear-fp8
  - vllm-linear-int8
  - vllm-linear-mp
  - vllm-cutlass-ops
  locator: vllm_metax/registry/quant_config/fp8.py#L50-L140
  note: 'platform.supported_quantization 列 auto_awq/awq/auto_gptq/gptq/compressed-tensors/moe_wna16/gguf/mxfp8/modelopt_mxfp8/fp8/deepseek_v4_fp8/mxfp4；MacaFp8Config 对 RoutedExperts 依次判 MiniMaxM3Mxfp4MoEMethod、mxfp4 store_dtype、Fp8MoEMethod；MacaDeepseekV41FP8Config 对 block[32,32]+e8m0 的 Linear 用 MctlassFp8LinearMethod，RoutedExperts fp4 时 NVFP4 抛 NotImplementedError 否则走 Mxfp4MoEMethod；MacaMiniMaxM3MxFp8Config 要求 moe_quant_algo=NVFP4、group_size=16、weight_block_size=[1,32]、dynamic 激活；OOT linear kernel 注册 MctlassFp8BlockScaledMMKernel（block-32 需 K%32==0 且动态 1x32、capability>=8.9/ISA>=16）、MctlassScaledMMLinearKernel（int8）、EmulationMxfp8LinearKernel（mxfp8）、GPTQ/AWQ mp 走 mx_ops.gptq_gemm 与工作区。'
- id: mcoplib-cudagraph-sleep
  kind: code
  section: mcoplib 绑定、编译模式、CUDAGraph 与睡眠模式钩子
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-custom-ops-py
  - vllm-custom-ops-quant
  - vllm-sparse-indexer
  - vllm-indexer-topk
  - vllm-sleep-backend
  - vllm-worker
  - vllm-platform-cap
  locator: vllm_metax/device_allocator/sleep_mode_backend.py#L29-L78
  note: '_custom_ops 导入上游 vllm._custom_ops 后调 current_platform.import_kernels() 并覆盖 gptq fake schema；USE_PRECOMPILED_KERNEL 复制进 vllm.envs 作为编译因子，source 模式对 swiglustep_and_mul/swiglu_step_and_mul_per_block_quant 走 Triton/参考实现且限制 alpha/beta；QuantFP8 OOT 类强制 forward_cuda（注释记录 C600-U 上 native grouped FP8 暖机 ATU fault，torch 2.10.0+metax3.9.0.5 / MACA 3.9.0.17）；sparse_attn_indexer 在 MACA 要求 has_deep_gemm() 并分派 mx_sparse_attn_indexer{,_bf16,_int8}；MacaMemBackend 注册为 macamem，suspend(level=1) 卸 weights+runtime+cudagraph、level 更高仅卸 runtime+cudagraph，preserves_communicators=True；MacaWorker 仅在 msprobe dump 请求时替换默认 Worker 并要求 --enforce-eager。'
- id: boundary-open-questions
  kind: code
  section: 未决问题与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-platform
  - vllm-fused-moe
  - vllm-triton-moe
  - vllm-cutlass-ops
  - vllm-envs
  locator: vllm_metax/model_executor/layers/fused_moe/fused_moe.py#L48-L59
  note: '多处行为依赖外部 mcoplib/mctlassEx/flash_mla/flash_attn 包的具体版本与是否安装，本仓无法静态确认；OOT 平台的 Platform.is_cuda() 为 false 对 WNA16 CUDA 路径、PMU 调参等产生连锁影响；USE_PRECOMPILED_KERNEL=0 时 mcoplib.triton_fused_moe 核被置 None，Triton MoE 路径存在不可用风险；所有分派结论均未在真机验证。'
---
# vLLM-metax Python 运行时架构：平台插件、Attention/MLA 后端、MoE Oracle/mctlassEx 分派与量化路由

本卡聚焦 `vLLM-metax@2b99eff74caa80616ad5b9afd20502b34b194ed1` 的 `vllm_metax/` Python 层。C++ 非 KV 内核见 [vLLM-metax csrc 非 KV 算子族](vllm-metax-csrc-attention-mamba-moe-and-router-kernels.md)，KV/量化内核见 [vLLM-metax csrc 量化与 KV Cache 内核](vllm-metax-csrc-quantization-and-kv-cache-kernels.md)；平台钩子的专题拆解见 [vLLM-MetaX 平台配置钩子](platform-hooks/platform-config.md) 与 [vLLM-MetaX 注意力后端选择](attention-backend-selection/backend-priority.md)。硬件口径见 [MetaX C500 (MXC500) hardware profile](../../../metax/hardware/guides/c500.md)。全部结论来自固定源码，**未上机验证**。

## 核心结论

- **平台身份是 out-of-tree 的"maca"伪 CUDA 设备**：`MacaPlatformBase._enum = PlatformEnum.OOT`、`device_name="maca"`、`device_type="cuda"`、`dispatch_key="CUDA"`、`dist_backend="nccl"`；`is_maca()` 断言 `is_out_of_tree()` 后恒真；`is_cuda_alike()` 恒真、`is_device_capability_family()` 恒假（`vLLM-metax/vllm_metax/platform.py:138-250`）。能力号不是硬件属性，而是由 `MxsmlMacaPlatform.get_device_capability` 把 `mxSmlGetDeviceIsaVersion` 映射成 `isa>=16 → (8,9)`、`15<=isa<16 → (8,6)`、`10<=isa<11 → (8,0)`、其余 `None`（`vLLM-metax/vllm_metax/platform.py:782-800`）；`NonMxsmlMacaPlatform`（无 pymxsml 时）直接透传 `torch.cuda.get_device_capability()`。
- **`USE_PRECOMPILED_KERNEL` 决定所有原生算子来源，且参与 vLLM 编译缓存键**：`platform.py` 把 `mx_envs.environment_variables["USE_PRECOMPILED_KERNEL"]` 注入 `vllm.envs.environment_variables`，使"原生扩展"与"mcoplib 预编译"两种模式的 cached graph 不互相碰撞（`vLLM-metax/vllm_metax/platform.py:27-34`）。`import_kernels()`：`USE_PRECOMPILED_KERNEL=1`（默认）导入 `mcoplib._C`、`mcoplib._moe_C`，若 `VLLM_METAX_USE_SGL_FUSED_MOE_GROUPED_TOPK=1` 再导入 `mcoplib.sgl_kernel`；`=0` 导入 `vllm_metax._C_stable_libtorch`、`_moe_C_stable_libtorch`，缺失即抛 `ImportError`（`vLLM-metax/vllm_metax/platform.py:241-290`、`vLLM-metax/vllm_metax/envs.py:59-63`）。
- **Attention 优先级是显式白名单，且很多上游后端在 MACA 被注释掉**：MLA 场景 `[FLASHMLA, TRITON_MLA, FLASHMLA_SPARSE]`（`CUTLASS_MLA`/`FLASHINFER_MLA`/`FLASH_ATTN_MLA` 注释掉）；非 MLA 场景 `[FLASH_ATTN, TRITON_ATTN, FLASHINFER, FLEX_ATTENTION, TURBOQUANT]`；选择器按 priority 升序取第一个通过 `validate_configuration` 的后端（`vLLM-metax/vllm_metax/platform.py:84-113`、`vLLM-metax/vllm_metax/platform.py:405-549`）。本地注册表把 `MINIMAX_M3_SPARSE`、`CUTLASS_MSA`、`TRITON_MSA` 全部映射到 `MiniMaxM3SparseBackend`（注释：legacy MSA aliases resolve to portable Triton, never CuTeDSL），把 `FLASH_ATTN`/`FLASHINFER`/`TRITON_ATTN`/`FLEX_ATTENTION`/`TURBOQUANT` 等映射到 `Maca*` 实现类（`vLLM-metax/vllm_metax/v1/attention/registry.py:1-63`）。
- **FA 版本策略是"默认 FA2、FA3 仅 FP8-capable 设备"**：`get_flash_attn_version` 要求 capability ≥ 8.0；FP8 KV 时 capability 必须恰为 (8,9)；默认 FA2，只有 `capability==(8,9) && (is_fp8 || FA2 不可用)` 才选 FA3；FA3 对 bf16 的 head_dim 支持 {64,128,192,256}、FP8 支持 {64,96,128,192,256}；FA2 支持 `8..256` 步长 8 或 512；块大小须为 2 的幂且 ∈ [8,1024]；FA4 明确 `"MetaX FlashAttention 4 is not implemented"`；`flash_attn_supports_mla()` 恒 false（`vLLM-metax/vllm_metax/v1/attention/backends/fa_utils.py:30-107`、`vLLM-metax/vllm_metax/third_party/fa_interface.py:30-96`）。
- **MoE 走"Oracle 选后端 + 本地 experts 类 + mctlassEx Python API"三层**：FP8 优先级 `[DEEPGEMM, TRITON, BATCHED_DEEPGEMM, BATCHED_TRITON]`，非量化 `[TRITON, BATCHED_TRITON]`，INT8 `[TRITON, BATCHED_TRITON, BATCHED_DEEPGEMM]`，WNA16 仅 `[TRITON]`；加载时 `mctlass_ops`（`_python_api_ops`）直接实例化 `mctlassEx.FusedMoeGEMM` / `ScaledGEMM` Python 对象并用 `direct_register_custom_op` 暴露；`MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE=1`（默认）时先调 `gemm.get_kernel_m(...)` 求实际 tile 行数并强制覆盖 `stage1/stage2["BLOCK_SIZE_M"]`，确保 `moe_align_block_size` 与两段 GEMM 的 tile 一致（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/fused_moe.py:1238-1340`、`vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:1-130`、`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:360-450`）。
- **量化注册表是在上游 config 上做继承 + 覆盖 `get_quant_method`**：`MacaFp8Config` 注册 `"fp8"`、`MacaDeepseekV41FP8Config` 注册 `"deepseek_v4_fp8"`、`MacaMxfp4Config` 注册 `"mxfp4"`、`MacaMiniMaxM3MxFp8Config` 同时注册 `"mxfp8"` 与 `"modelopt_mxfp8"`；OOT linear kernel 通过 `register_linear_kernel(..., PlatformEnum.OOT, ...)` 接管 int8/fp8/mxfp8/mp（GPTQ/AWQ）线性层（`vLLM-metax/vllm_metax/registry/quant_config/__init__.py:1-15`、`vLLM-metax/vllm_metax/registry/quant_config/fp8.py:50-140`）。
- **CUDAGraph 与睡眠模式沿用 vLLM 框架**：`get_static_graph_wrapper_cls()` 返回 `vllm.compilation.cuda_graph.CUDAGraphWrapper`，`support_static_graph_mode()`/`support_hybrid_kv_cache()`/`support_deep_gemm()`/`use_custom_op_collectives()` 均为 True，`use_custom_allreduce()` 为 False，`opaque_attention_op()` 为 True；睡眠后端注册为 `macamem` 且 `check_and_update_config` 把用户的 `cumem` 静默改写为 `macamem`（`vLLM-metax/vllm_metax/platform.py:206-215`、`vLLM-metax/vllm_metax/platform.py:331-338`、`vLLM-metax/vllm_metax/platform.py:599-740`、`vLLM-metax/vllm_metax/device_allocator/sleep_mode_backend.py:29-78`）。

## 平台插件：配置改写、FP8 门控与默认环境

`MacaPlatformBase.check_and_update_config`（`vLLM-metax/vllm_metax/platform.py:297-394`）的改写顺序可逐条核对：

| 条件/字段 | 改写动作 | 影响 |
|---|---|---|
| `parallel_config.worker_cls == "auto"` | `resolve_worker_cls(additional_config, enforce_eager)`：默认 `vllm.v1.worker.gpu_worker.Worker`；若 `--additional-config` 含 `dump_config`/`dump_config_path` 则装 `vllm_metax.v1.worker.gpu_worker.MacaWorker`，且 `enforce_eager is False` 直接 `ValueError` | 精度调试必须 `--enforce-eager`（CUDA graph 捕获绕过 Python 钩子） |
| `model_config.sleep_mode_backend == "cumem"` | 改为 `"macamem"` | 走 `MacaMemBackend` 而非 vLLM 默认 `CuMemAllocator` 直连 |
| `compilation_config` 非空 | `_attention_ops.append("vllm::mx_sparse_attn_indexer")`、`"vllm::mx_sparse_attn_indexer_bf16"`、`"vllm::mx_sparse_attn_indexer_int8"`、`"vllm::mx_deepseek_v4_attention"` | 让自定义 attention op 进入 compile 白名单 |
| `model_config` 非空 | `disable_cascade_attn = True` | 禁用 cascade attention |
| `attention_config` 非空 | `mla_prefill_backend = MLAPrefillBackendEnum.FLASH_ATTN` | MLA prefill 固定走 MacaFlashAttnPrefillBackend |
| `model_config` 非空 | 用 `model_config.get_hidden_size()` 拼出 `fused_moe/configs/H={hidden_size}` 并 `maybe_override_vllm_env("VLLM_TUNED_CONFIG_FOLDER", ...)` | MoE 调参 JSON 按 hidden_size 子目录查找（用户显式设置则保留） |
| `kernel_config` 非空 | `enable_jit_warmup=True`、`enable_cutedsl_warmup=False`、`enable_flashinfer_autotune=False` | 关闭 MACA 不支持的 CUDA vendor/autotune 暖机 |

其它能力声明（`vLLM-metax/vllm_metax/platform.py:599-623`、`vLLM-metax/vllm_metax/platform.py:693-740`）：
- `supports_fp8()` = `has_device_capability(89)`（即 `mxSml` ISA ≥ 16 → capability (8,9)）；`verify_quantization` 对 `"fp8"` / `"deepseek_v4_fp8"` 在 `not supports_fp8()` 时抛 `ValueError("... requires MetaX FP8 support (device capability >= 8.9)")`（`vLLM-metax/vllm_metax/platform.py:599-610`）。因此 `deepseek_v4_fp8` 在 C500（isa 10–11 → 8.0）上被拒绝，只有 ISA ≥ 16 的 SKU 放行。
- `get_default_ir_op_priority`：默认 `["vllm_c", "native"]`（注释保留：inductor 下 native accuracy 待查，`default = ["native"]` 被注释掉）；`rms_norm`/`fused_add_rms_norm` 在 `VLLM_USE_OINK_OPS` 时前置 `"oink"`；`gelu_and_mul_sparse=["triton", "native"]`（`vLLM-metax/vllm_metax/platform.py:713-740`）。
- `pre_register_and_update` 给参数解析器设 `async_scheduling=False` 默认；`validate_environ` 对未知 `VLLM_*` 在 `hard_fail` 下抛错，并拒绝 `VLLM_USE_V2_MODEL_RUNNER != "1"`（V1 runner 已移除）（`vLLM-metax/vllm_metax/platform.py:743-775`）。
- 设备信息与 NUMA：`MxsmlMacaPlatform` 通过 pymxsml 读 ISA、名称、UUID、显存、NUMA node、PCI bus；`log_warnings` 在检测到混合型号时告警（`vLLM-metax/vllm_metax/platform.py:1000-1041`）。

## Attention 后端注册与 MACA 适配

### 注册表与选择链路

`get_attn_backend_cls` 先校验显式 `selected_backend`（失败抛 `ValueError`），否则遍历 `get_valid_backends` 的候选并取最小 priority；若用户给了 `--block-size` 且更高优先级后端仅因 `"block_size not supported"` 被排除，会打印 warning 提示（`vLLM-metax/vllm_metax/platform.py:448-549`）。`registry.py` 的注册映射（`vLLM-metax/vllm_metax/v1/attention/registry.py:9-63`）：

| AttentionBackendEnum | MACA 类路径 |
|---|---|
| MINIMAX_M3_SPARSE / CUTLASS_MSA / TRITON_MSA | `vllm_metax.models.minimax_m3.common.sparse_attention.MiniMaxM3SparseBackend`（统一 Triton） |
| FLASHMLA | `vllm_metax.v1.attention.backends.mla.flashmla.MacaFlashMLABackend` |
| FLASHMLA_SPARSE | `vllm_metax.v1.attention.backends.mla.flashmla_sparse.MacaFlashMLASparseBackend` |
| TRITON_MLA | `vllm_metax.v1.attention.backends.mla.triton_mla.MacaTritonMLABackend` |
| FLASH_ATTN / FLASH_ATTN_DIFFKV | `MacaFlashAttentionBackend` / `FlashAttentionDiffKVBackend` |
| FLASHINFER | `MacaFlashInferBackend` |
| TRITON_ATTN / FLEX_ATTENTION / TURBOQUANT | `MacaTritonAttentionBackend` / `MacaFlexAttentionBackend` / `MacaTurboQuantAttentionBackend` |
| MLAPrefill FLASH_ATTN | `vllm_metax.v1.attention.backends.mla.prefill.flash_attn.MacaFlashAttnPrefillBackend` |

### FlashMLA 与 TritonMLA

- `ops/flashmla.py`：`_is_flashmla_available()` 恒返回 `(True, None)`，导入 `flash_mla.flash_mla_interface` 的 `FlashMLASchedMeta`、`flash_mla_sparse_fwd`、`flash_mla_with_kvcache`、`get_mla_metadata`；两个 dense FP8 入口 `get_mla_metadata_dense_fp8` 与 `flash_mla_with_kvcache_fp8` 直接 `raise NotImplementedError("Maca does not support ...")`；另提供纯 torch 的 `torch_flash_mla_sparse_prefill` 参考实现（`exp2`/`log2sumexp2` 计算，返回 `bf16 result + max_logits + lse`，只取 kv 前 512 维做 `attn_score @ kvs[:,:,:512]`）（`vLLM-metax/vllm_metax/v1/attention/ops/flashmla.py:14-131`）。`MacaFlashMLABackend.validate_configuration` 对 sparse 调 `is_flashmla_sparse_supported()[1]`、dense 调 `is_flashmla_dense_supported`（`vLLM-metax/vllm_metax/v1/attention/backends/mla/flashmla.py:61-104`）。
- `MacaTritonMLABackend`：`_compute_num_kv_splits(max_seq_len, sm_count)`：`ideal = next_pow2(max(1, max_seq_len // 512))`，`max_splits = sm_count * 2`，返回 `min(ideal, max_splits)`（`vLLM-metax/vllm_metax/v1/attention/backends/mla/triton_mla.py:46-58`）。`_reserve_attn_logits_workspace` 在 warmup/CUDA Graph 捕获前按 `(max_decode_rows, q_num_heads, max_splits, kv_lora_rank+1)` float32 预留共享 workspace，避免热路径扩容（`vLLM-metax/vllm_metax/v1/attention/backends/mla/triton_mla.py:61-79`）。`forward_mqa`：`VLLM_BATCH_INVARIANT` 时强制 `num_kv_splits=1`；`logits_shape=(B, q_num_heads, num_kv_splits, kv_lora_rank+1)`（+1 存 LSE）；`query_len = B // num_decodes` 必须整除，`query_len>1` 且 causal 时用 `offsets = arange(1-query_len, 1)` 拼每行 `seq_lens`（要求 `dcp_world_size==1`），非 causal 时 `repeat_interleave`；调用本地 `decode_attention_fwd(q, kv_cache, kv_c_cache, o, lse, block_table, seq_lens, attn_logits, num_kv_splits, scale, PAGE_SIZE, k_scale=layer._k_scale, v_scale=layer._k_scale, is_mla=True)`（`vLLM-metax/vllm_metax/v1/attention/backends/mla/triton_mla.py:255-354`）；块大小要求 `block_size % 16 == 0`（`vLLM-metax/vllm_metax/v1/attention/backends/mla/triton_mla.py:123-130`）。

### FlashAttention（FA2/FA3）与 merge_attn_states

- `fa_interface.py` 统一导出 `flash_attn_varlen_func` / `flash_attn_with_kvcache`（来自已安装的 `flash_attn` 或 `flash_attn_3`）；`is_fa_geometry_supported` 还允许 `(head_size, head_size_v)==(192,128)` 的 MLA 风格组合；`DEFAULT_FA_VERSION=2`，`FA4_AVAILABLE=False`（`vLLM-metax/vllm_metax/third_party/fa_interface.py:30-96`）。
- `MacaFlashAttentionBackend` 的 `supports_head_size` 按 FA2/FA3 版本分支；MACA 专属限制：`has_sink` 时只接受 `bf16` 且 `head_size ∈ {64,192}`（`vLLM-metax/vllm_metax/v1/attention/backends/flash_attn.py:222-245`）；`kv_cache_spec.block_size` 必须过 `is_fa_kernel_block_size_supported`（2 的幂、≥8）否则 `ValueError`（`vLLM-metax/vllm_metax/v1/attention/backends/flash_attn.py:543-555`）；`flash_attn_supports_quant_query_input()` 仅 `fa_version==3` 为真，`flash_attn_supports_sinks()` 仅 FA2 为真，`get_scheduler_metadata` 对 FA3 抛 `NotImplementedError`（`vLLM-metax/vllm_metax/v1/attention/backends/fa_utils.py:132-153`）。
- `merge_attn_states`（Python 层）先断言 prefix 与 suffix 的 `stride(1)` 一致；MACA 且输入 dtype ∈ {float, half, bf16} 且 `headdim % pack_size == 0`（float→4，half/bf16→8）时调用 `vllm._custom_ops.merge_attn_states`（即本仓 `merge_attn_states.cu` 的 128-bit pack 核）；CPU 走 torch 参考；其他情况（含 FP8 输入）回落 Triton `triton_merge_attn_states`；FP8 输出必须带 `output_scale`（`vLLM-metax/vllm_metax/v1/attention/ops/merge_attn_states.py:72-187`）。`flash_attn.py`、`flashinfer.py`、`mla_attention.py` 均从本模块导入 `merge_attn_states`（`vLLM-metax/vllm_metax/v1/attention/backends/flash_attn.py:51-54`、`vLLM-metax/vllm_metax/model_executor/layers/attention/mla_attention.py:296-298`）。

### FlashInfer 与 Triton Attention

- `MacaFlashInferBackend` 支持的 dtype 为 float16/bfloat16、KV cache dtype 为 auto/float16/bfloat16，`get_supported_kernel_block_sizes` 仅返回 `[16, 32, 64]`（注释说明 MetaX FlashInfer 0.2.6 只有原生 wrapper、无 TRTLLM large page），`supports_sink` 恒 False（`vLLM-metax/vllm_metax/v1/attention/backends/flashinfer.py:330-343`、`vLLM-metax/vllm_metax/v1/attention/backends/flashinfer.py:389-400`）。`use_trtllm_attention is True` 直接 `NotImplementedError("MetaX FlashInfer does not provide TRTLLM attention")`，随后 `can_use_trtllm=False`、断言 `page_size <= 64`、`q_data_type=model_config.dtype`，`has_sinks` 时抛 `NotImplementedError`；`get_cudagraph_support` 仅返回 `UNIFORM_SINGLE_TOKEN_DECODE`（`vLLM-metax/vllm_metax/v1/attention/backends/flashinfer.py:620-668`、`vLLM-metax/vllm_metax/v1/attention/backends/flashinfer.py:693-699`）。
- `BatchDCPPrefillWrapper.plan` 以注释形式跳过 `fixed_split_size`/`disable_split_kv`（`vLLM-metax/vllm_metax/v1/attention/backends/flashinfer.py:230-267`）；`fast_plan_decode` 在首次调用或非 cudagraph 时回落 `self.plan(...)` 并逐项注释 MACA plan 尚缺 `o_data_type`/`block_tables`/`seq_lens`/`fixed_split_size`/`disable_split_kv`，cudagraph 路径直接调用 `_cached_module.plan` 的 15 参数固定签名，并用 Triton `_copy_page_indices_kernel` 搬运 page indices（`vLLM-metax/vllm_metax/v1/attention/backends/flashinfer.py:1656-1826`）；`VLLM_BATCH_INVARIANT` 时强制 `decode_fixed_split_size=2048`、`prefill_fixed_split_size=4096`、`disable_split_kv=True`（`vLLM-metax/vllm_metax/v1/attention/backends/flashinfer.py:530-537`）。
- **LSE 基数差异**：MetaX FlashInfer 返回 log2 LSE，而 `merge_attn_states` 消费自然对数；`log2_lse_to_ln` 从上游 `vllm.v1.attention.backends.utils` 导入，`merge_attn_states` 从本仓 `vllm_metax.v1.attention.ops.merge_attn_states` 导入，调用前对 context 与 query 两路 LSE 都做 `log2_lse_to_ln(...)` 并把 `[N,H]→[H,N]` 转置（`vLLM-metax/vllm_metax/v1/attention/backends/flashinfer.py:65-73`、`vLLM-metax/vllm_metax/v1/attention/backends/flashinfer.py:307-325`）。
- `MacaTritonAttentionBackend`：KV 布局为 `(num_blocks, nkv, block_size, 2*(hs+pad))`；块大小要求 `%16==0`，`supports_head_size` 要求 `head_size >= 32`；实现来自本地 `vllm_metax.v1.attention.ops.triton_unified_attention`（`vLLM-metax/vllm_metax/v1/attention/backends/triton_attn.py:37-46`、`vLLM-metax/vllm_metax/v1/attention/backends/triton_attn.py:342-349`、`vLLM-metax/vllm_metax/v1/attention/backends/triton_attn.py:382-383`）。

### 稀疏注意力：DSA/DSV4 与 custom op 索引器

- `SparseAttnIndexer` 的 MACA OOT 类在构造时要求 `has_deep_gemm()`，否则 `RuntimeError("Sparse Attention Indexer CUDA op requires DeepGEMM support in the current vLLM environment.")`；`forward_oot` 按 `q_values.dtype` 分派到 `torch.ops.vllm.mx_sparse_attn_indexer{,_bf16,_int8}`（BF16/FP16→bf16、int8→int8、FP8 且 `supports_fp8()`→fp8）；MACA INT8 使用单张 Q 张量（per-token/head scale 折进 `weights`）（`vLLM-metax/vllm_metax/registry/custom_ops/layers/sparse_attn_indexer/sparse_attn_indexer.py:163-260`）。
- `indexer_topk.py` 的 `_is_maca` 分支：MACA 上 `sparse_indexer_topk_backend` 不支持 `mcoplib`（failures 追加 `"mcoplib not supported yet"`）；延迟导入 `deep_select` 作为可选后端；非 MACA 才允许 mcoplib 后端（`vLLM-metax/vllm_metax/model_executor/layers/indexer_topk.py:143-235`）。MLA/DSA 的顶层 prefill/decode 调度与 `sparse_attn_indexer` 在 compile 白名单中的注册见 `check_and_update_config`。

## MoE 分派：Oracle 优先级、mctlassEx Python API 与 Triton 回退

### Oracle 优先级与 experts 类

| 量化形态 | Oracle 优先级（从高到低） | 映射到本仓的 experts 类 | 备注 |
|---|---|---|---|
| FP8 | `[DEEPGEMM, TRITON, BATCHED_DEEPGEMM, BATCHED_TRITON]` | DEEPGEMM→上游 `TritonOrDeepGemmExperts`；TRITON→`mx TritonExperts`；BATCHED_DEEPGEMM→`BatchedDeepGemmExperts`；BATCHED_TRITON→`BatchedTritonExperts` | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/oracle/fp8.py:32-116` |
| 非量化 | `[TRITON, BATCHED_TRITON]`（`is_lora_enabled` 强制 TRITON） | `TritonExperts`（可由 `USE_VLLM_TRITON_EXPERT=1` 切到上游类）/ `BatchedTritonExperts` | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/oracle/unquantized.py:25-62`；`vLLM-metax/vllm_metax/utils/fused_moe.py:23-38` |
| INT8 | `[TRITON, BATCHED_TRITON, BATCHED_DEEPGEMM]` | 同上三型；`map_int8_backend` 接受 `triton/batched_triton/batched_deepgemm` | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/oracle/int8.py:37-97` |
| WNA16 | 仅 `[TRITON]`（`TritonWNA16Experts`） | 拒绝 `may_have_bias`、AutoAWQ 权重布局、AutoGPTQ `desc_act`、`actorder in (group,dynamic)` | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/oracle/int_wna16.py:32-75` |
| MXFP4 | `select_deepseek_v4_mxfp4_moe_backend`（`mctlassEx_fused_moe_mxfp4_w4a16_gemm` 等，N-major block scales） | 权重转换与 `mxfp4_round_up_hidden_size_and_intermediate_size` | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/oracle/mxfp4.py:33-150` |

### mctlassEx Python API 与 `get_kernel_m`

`_python_api_ops.py` 模块导入时在 `contextlib.suppress(ImportError)` 里实例化 `mctlassEx.FusedMoeGEMM()` 与 `mctlassEx.ScaledGEMM()`，并把每个调用包成 `direct_register_custom_op`（含 fake、mutates_args、`torch.Tag.needs_fixed_stride_order`）：`mctlassEx_fused_moe_w4a8_gemm_per_channel`、`..._w4a8_get_kernel_m_per_channel`、`..._w4a16_get_kernel_m`、`..._w4a16_gemm`、`..._bf16_get_kernel_m`、`..._bf16_gemm`、`mctlassEx_w8a8_scaled_mm_azp`、`mctlass_fp8_block_scaled_mm`、`mctlassEx_fused_moe_gemm` 等（`vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:19-130`）。文件头契约：`filter_expert=True` 允许 processed blocks 中出现 `-1` expert id；`False` 要求非负，否则 kernel 可能 trap。

`fused_moe.py` 的调用链（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/fused_moe.py:48-59`、`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/fused_moe.py:1238-1340`）：
- 源构建（`USE_PRECOMPILED_KERNEL=0`）时 `mcoplib.triton_fused_moe` 的 `fused_moe_triton_kernel` / `fused_moe_triton_kernel_gptq_awq` 被置 `None`；预编译模式下从 mcoplib 导入。**源码构建因此依赖 mctlass 路径或上游回退，直接调 Triton 核会因 `None` 失败**。
- `dispatch_fused_moe_kernel`：`int8_w8a16`/`int4_w4a16` 且 block_shape 有值时，若 `int4_w4a16 && MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE && A.dtype==bf16` → `mctlass_ops.cutlass_moe_mm_w4a16(...)`（注释：mctlass only support w4a16+bf16），否则 `invoke_fused_moe_wna16_triton_kernel`；其它量化走 `invoke_fused_moe_triton_kernel`。
- `invoke_fused_moe_triton_kernel` 在 `MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE` 下按量化分别调 mctlass：`use_int8_w8a8`→`mctlass_ops.cutlass_moe_mm_w8a8`；`use_int4_w4a8`→按 per_channel 选 `cutlass_moe_mm_w4a8_per_channel` 或 `cutlass_moe_w4a8_gemm`；`use_fp8_w8a8`→`cutlass_moe_w8a8_fp8`；`use_mxfp4_w4a16`→`cutlass_moe_mm_mxfp4_w4a16`；否则 bf16→`cutlass_moe_mm_bf16`（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/fused_moe.py:980-1090`）。
- `should_moe_wna16_use_cuda` 判定 `current_platform.is_cuda() and bit==4 and group_size in [32,64,128] and num_valid_tokens/num_experts <= 6`；OOT 平台的 `Platform.is_cuda()` 基于枚举 `PlatformEnum.CUDA` 为假（平台 `_enum=OOT`），因此 MACA 不会选 CUDA wna16 核，而 `get_moe_wna16_block_config` 会给出 Triton 的 `BLOCK_SIZE_N/K ∈ {(32,64),(64,32)}`（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/fused_moe.py:1554-1633`、`vLLM-metax/vllm_metax/envs.py:16-30`）。
- `get_default_config`：`num_stages_maca=2`（注释：`num_stages` 在 Maca 触发 `OutOfResources`），用于 block-wise fp8 与 wna16 分支；**通用 bf16/fp16 与 per-tensor fp8 分支只在 `current_platform.is_rocm()` 时使用 `num_stages_maca`，MACA 走 M<=32→4 否则 3**；tile 规则：`M<=32→block_m=16`、`<=96→32`、`<=512→64`、否则 128；`block_n=64 if M<=64 else 128`；`block_k=128 if fp8_w8a8 or M<=64 else 64`；`group_m=16 if tokens_per_expert>128 else 1`；`num_warps=4 if M<=128 else 8`（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/fused_moe.py:1636-1737`）。

### Experts 实现、DeepEP 与 masked INT8/W4A8

- `TritonExperts.forward`：`hidden_states.dtype` 映射 `compute_type`（fp8/int8 输入→`tl.bfloat16`）；`MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE` 时调 `maybe_override_stage_block_size_m(...)`（内部用 mctlass `get_kernel_m` 改 `BLOCK_SIZE_M`）；`filter_expert = expert_map is not None`；LoRA 路径可把 base w13 与 LoRA 放到 aux stream，并注意 `topk_weights` 在 mctlass 路径不能为 `None`（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:360-520`）。
- `TritonWNA16Experts`：`use_mctlass = use_int4_w4a16 && MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE && hidden_states.dtype==bf16 && block_shape is not None && block_shape[1]>0`；两段 GEMM 分别调 `cutlass_moe_mm_w4a16` 或 `invoke_fused_moe_wna16_triton_kernel`；`expert_map is not None` 或 `SPLIT_K>1` 时先 `intermediate_cache3.zero_()` 防陈旧值（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:895-1035`）。
- `masked_int8_moe.py`：`enabled()` = `VLLM_METAX_MASKED_INT8_MOE`（默认 1）；`_silu_quant_pack` 注释指出已安装 MACA op 会把 SiLU 舍入到 BF16 再乘 up；`activation_route`/`supports_clamp` 由 `VLLM_METAX_NATIVE_MASKED_ACT` 控制，native 激活来自 `from mcoplib import op`；`per_token_quant_int8_pack` 等 pack 形式把 INT8 与 FP32 scale 打包进 BF16 字节载体（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/masked_int8_moe.py:14-20`、`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/masked_int8_moe.py:140-235`）。
- `source_packed_dispatch.py`：`VLLM_METAX_SOURCE_PACKED_MOE`（或旧拼写 `VLLM_METAX_W4A8_SOURCE_PACKED_MOE`）启用 source-ranked 融合 norm/quant/pack transport；要求 MACA DeepEP low-latency modular kernel、`BatchedDeepGemmExperts`、`VLLM_METAX_MASKED_INT8_MOE` 开启，拒绝 DBO、routed 输入/输出变换、LoRA 与不适合的 activation 组合；norm/pack 走 `mcoplib.custom_ops`（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/source_packed_dispatch.py:84-260`）。
- `all2all_utils.py`：MetaX 只支持 DeepEP low-latency、DeepEP high-throughput 与 naive all-gather/reduce-scatter；`DEEPEP_QUANT_BLOCK_SHAPE` 来自本地 `prepare_finalize/deepep_ll.py`（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/all2all_utils.py:30-90`）。
- `experts/batched_deep_gemm_moe.py`：使用 `vllm_metax.utils.deep_gemm` 的 `fp8_m_grouped_gemm_nt_masked`、`int8_m_grouped_gemm_nt_masked`、`DeepGemmQuantScaleFMT` 与 `get_mk_alignment_for_contiguous_layout`（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/batched_deep_gemm_moe.py:35-80`）；W4A8 masked 见 [vLLM-MetaX W4A8 masked MoE](w4a8-moe/w4a8-masked-moe.md)。

## 量化路由：FP8/MXFP4/INT8/WNA16 与方法注册

### 配置注册与 `get_quant_method`

`registry/quant_config/__init__.py` 导入 `auto_awq`、`compressed_tensors`、`auto_gptq`、`moe_wna16`、`compressed_tensors_moe`、`fp8`、`deepseek_fp8`、`mxfp4`、`minimax_m3`；平台 `supported_quantization` 额外声明 `awq/gptq/gguf/mxfp8/modelopt_mxfp8` 等（`vLLM-metax/vllm_metax/registry/quant_config/__init__.py:1-15`、`vLLM-metax/vllm_metax/platform.py:154-170`）。

- `MacaFp8Config`（`@register_quantization_config("fp8")`）：`LinearBase`→被忽略则 `UnquantizedLinearMethod`，否则 `vllm_Fp8LinearMethod`；`RoutedExperts`→按序判断（1）`uses_minimax_m3_mxfp4()` → `MiniMaxM3Mxfp4MoEMethod`，（2）`self.store_dtype == "mxfp4"` → 上游 `Mxfp4MoEMethod`，（3）`VLLM_FP8_MOE_REQUANT=="mxfp4" && weight_block_size && is_rocm()` → AMD 后端 requant 类（MACA 不命中），（4）`Fp8MoEMethod(self, layer)`；`Attention`→`Fp8KVCacheMethod`（`vLLM-metax/vllm_metax/registry/quant_config/fp8.py:50-100`）。`Fp8MoEMethod` 保留 `block_quant = weight_block_size is not None`、`weight_scale_name`（block 用 `weight_scale_inv`，per-tensor 用 `weight_scale`），并在 `weight_block_size` 非空时做 TP 分片后的 block shape 适配（`vLLM-metax/vllm_metax/registry/quant_config/fp8.py:101-140`）。
- `MacaDeepseekV41FP8Config`（`@register_quantization_config("deepseek_v4_fp8")`，继承 `DeepseekV41FP8Config, MacaFp8Config`）：`LinearBase` 且 `weight_block_size==[32,32]` 且 `is_scale_e8m0` → `MctlassFp8LinearMethod`；`RoutedExperts`：若 `expert_dtype=="fp4"` 且 `moe_quant_algo=="NVFP4"` → `NotImplementedError("NVFP4 quantization is not supported in vLLM-metax.")`，否则 `Mxfp4MoEMethod`；`expert_dtype=="fp8"` 回落到 `MacaFp8Config`（`vLLM-metax/vllm_metax/registry/quant_config/deepseek_fp8.py:24-59`）。
- `MacaMxfp4Config`（`@register_quantization_config("mxfp4")`）：`_make_moe_method` 返回 `Mxfp4MoEMethod`；后者 `select_deepseek_v4_mxfp4_moe_backend(moe)` 并在 `maybe_roundup_sizes` 用 `mxfp4_round_up_hidden_size_and_intermediate_size`（`vLLM-metax/vllm_metax/registry/quant_config/mxfp4.py:36-90`）。
- `MacaMiniMaxM3MxFp8Config`（`@register_quantization_config("mxfp8")` + `"modelopt_mxfp8"`）：`override_quantization_method` 把 `quant_method=="mxfp8" && moe_quant_algo=="NVFP4"` 归到 `modelopt_mxfp8`；`from_config` 强制 `moe_quant_algo=="NVFP4"`、`moe_quant_format=="nvfp4-pack-quantized"`、`group_size==16`、`weight_block_size==[1,32]`、`activation_scheme=="dynamic"`；`RoutedExperts`（非排除层）返回 `MacaMiniMaxM3NvFp4MoEMethod`（`vLLM-metax/vllm_metax/registry/quant_config/minimax_m3.py:30-80`）。
- `MacaMoeWNA16Config` 注册 `"moe_wna16"`，只接受 `gptq` 与 `awq` 权重格式（`vLLM-metax/vllm_metax/registry/quant_config/moe_wna16.py:1-69`）。

### OOT Linear Kernel 与 CUTLASS/MCTLASS 适配

- **FP8 block-scaled linear**：`MctlassFp8BlockScaledMMKernel` 继承上游 `CutlassFp8BlockScaledMMKernel`；`group_size==32` 时改用 `QuantFP8(static=False, GroupShape(1,32), use_ue8m0=False)`；`can_implement` 对 `GroupShape(32,32)` 要求动态 `1x32` 激活组与 `K % 32 == 0`；`is_supported` 要求 `current_platform.supports_fp8()`（注释：MCTlass block-FP8 requires MetaX ISA >= 16 / capability >= 8.9）；`process_weights_after_loading` 把 `uint8`/`float8_e8m0fnu` 的 block scale 一次性 `_upcast_e8m0_to_fp32`（`vLLM-metax/vllm_metax/registry/linear_kernels/fp8.py:31-95`）。
- **INT8 linear**：`MctlassScaledMMLinearKernel` 继承 `CutlassInt8ScaledMMLinearKernel`，`is_supported` 恒 `(True, None)`；`apply_weights` 先 `ops.scaled_int8_quant`，有 `x_zp` 时调 `mctlass_ops.cutlass_scaled_mm_azp(...)`（`azp` 在动态 per-token 时传入），否则 `mctlass_ops.cutlass_scaled_mm(...)`；通过 `register_linear_kernel(..., PlatformEnum.OOT, kernel_type="int8")` 注册（`vLLM-metax/vllm_metax/registry/linear_kernels/int8.py:27-73`）。相关类继承链见 [vLLM-MetaX W8A8 量化 Linear 类继承链](vllm-metax-w8a8-linear-class-hierarchy.md)。
- **MXFP8**：直接注册上游 `EmulationMxfp8LinearKernel` 到 `PlatformEnum.OOT`（`vLLM-metax/vllm_metax/registry/linear_kernels/mxfp8.py:1-10`）。
- **GPTQ/AWQ 混合精度**：`mp.py` 继承上游 `ExllamaLinearKernel`，按 `weight_bits`（4/8）与 `group_size`（64/128）决定是否分配 `perm_space`/`temp_space`（bf16 输入时 `temp_space` 为 `[M, N]` float32 零张量）；`_apply_gptq_impl` 调 `mx_ops.gptq_gemm(...)`（`vLLM-metax/vllm_metax/registry/linear_kernels/mp.py:28-90`）。
- **`_cutlass_ops.py` 回退**：`cutlass_scaled_mm` 要求 `out_dtype ∈ {bf16, fp16}`，若 `b.shape[0]%16 != 0 || b.shape[1]%16 != 0` 或 AMD 后端则改走 Triton `triton_scaled_mm`，否则 `torch.ops._C.cutlass_scaled_mm`（`vLLM-metax/vllm_metax/model_executor/layers/quantization/_cutlass_ops.py:9-57`）。

## mcoplib 绑定、编译模式、CUDAGraph 与睡眠模式钩子

- **Custom-op 总入口**：`vllm_metax/_custom_ops.py` 先 `import vllm._custom_ops`，随后 `current_platform.import_kernels()`（按 `USE_PRECOMPILED_KERNEL` 载入 mcoplib 或本仓扩展），再覆盖 MetaX 特有的 `awq_gemm`/`gptq_gemm` 签名与 fake 实现；`swiglustep_and_mul` 在源构建模式（`USE_PRECOMPILED_KERNEL=0`）下限制 `alpha==1.0 && beta==0.0` 并走 `swiglustep_and_mul_triton`，预编译模式调 `_C.silu_and_mul_with_clamp(..., True)`；`swiglu_step_and_mul_per_block_quant` 在源构建模式拆成 Triton 激活 + `per_token_group_quant_fp8(..., use_ue8m0=False)`（`vLLM-metax/vllm_metax/_custom_ops.py:25-30`、`vLLM-metax/vllm_metax/_custom_ops.py:236-300`）。
- **OOT 层覆盖**：`registry/custom_ops/__init__.py` 导入 `activation`、`layernorm` 与 `layers/*`；`layernorm.py` 把 `RMSNorm`/`GemmaRMSNorm`/`RMSNormGated` 的 `forward_oot` 直接转 `forward_cuda`；`activation.py` 对 `ReLUSquaredActivation`、`SituAndMul`、`FatreluAndMul`、`SiluAndMul`、`SiluAndMulWithClamp`、`MulAndSilu`、`GeluAndMul`、`SwigluOAIAndMul`、`SwigluStepAndMul`、`NewGELU`、`FastGELU`、`QuickGELU` 同样做 `register_oot` 转发；`layers/quantization/input_quant_fp8.py` 的 `QuantFP8` 覆写 `enabled()` 并强制 `forward_cuda`，源码注释记录了 C600-U 上 native grouped FP8 暖机期 `elementwise_kernel_2_2_cast` ATU fault（环境：PyTorch 2.10.0+metax3.9.0.5、MACA 3.9.0.17），属于未根因化的规避（`vLLM-metax/vllm_metax/registry/custom_ops/__init__.py:1-4`、`vLLM-metax/vllm_metax/registry/custom_ops/layers/quantization/input_quant_fp8.py:8-30`）。相关 pass-through 缺口另见 [mcoplib 融合算子直连](mcoplib-fused-op-dispatch.md)。
- **mcoplib 原生调用点**：`masked_int8_moe.py` 的 `native_activation` 用 `from mcoplib import op`；`source_packed_dispatch.py` 用 `mcoplib.custom_ops`；`fused_moe.py` 与 `experts/triton_moe.py` 在 `USE_PRECOMPILED_KERNEL=1` 时从 `mcoplib.triton_fused_moe` 导入 Triton 内核；`sparse_attn_indexer` 通过 `has_deep_gemm()` 与 `torch.ops.vllm.mx_*` 接入（`vLLM-metax/vllm_metax/registry/custom_ops/layers/sparse_attn_indexer/sparse_attn_indexer.py:211-260`）。
- **CUDAGraph 与静态图**：`get_static_graph_wrapper_cls()` 返回 `vllm.compilation.cuda_graph.CUDAGraphWrapper`，`support_static_graph_mode()` 为 True；`compilation_config._attention_ops` 追加的四个 `vllm::mx_*` op 保证自定义稀疏注意力被捕获为图内节点；`VLLM_METAX_DISABLE_ASYNC_OUTPUT`（默认 True）禁用 MRV2 异步输出流，`VLLM_METAX_ENABLE_MRV2_HWQ_BALANCING` 默认 False（`vLLM-metax/vllm_metax/platform.py:620-622`、`vLLM-metax/vllm_metax/platform.py:339-350`、`vLLM-metax/vllm_metax/envs.py:101-108`）。
- **睡眠模式**：`MacaMemBackend` 实现 `suspend(level)`（`level==1` 卸 `("weights","runtime","cudagraph")`，`level>=2` 仅 `("runtime","cudagraph")`）、`resume(tags)`、`discard(tags)`，`preserves_communicators()` 返回 True（通信身份/拓扑跨挂起保留，无需重建），并注册为 `"macamem"`（`vLLM-metax/vllm_metax/device_allocator/sleep_mode_backend.py:29-78`）；平台默认把 `cumem` 改为 `macamem`（`vLLM-metax/vllm_metax/platform.py:331-338`）。详见 [vLLM-MetaX 睡眠模式](../concepts/sleep-mode-memory/sleep-and-wake.md)。
- **Worker 与精度调试**：`resolve_worker_cls` 仅当 `--additional-config` 提供 `dump_config`/`dump_config_path` 时返回 `vllm_metax.v1.worker.gpu_worker.MacaWorker`，否则用上游 `Worker`；`MacaWorker.execute_model` 以 `PrecisionDebugger.start(model=...)/stop()/step()` 包裹每次模型执行，且要求 `--enforce-eager`（`vLLM-metax/vllm_metax/utils/msprobe_debug.py:35-97`、`vLLM-metax/vllm_metax/v1/worker/gpu_worker.py:1-45`）。
- **环境变量全景**（`vLLM-metax/vllm_metax/envs.py:16-134`）：`USE_PRECOMPILED_KERNEL`（默认 1）、`MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE`（默认 1）、`USE_VLLM_TRITON_EXPERT`（默认 0，调试用上游 Triton MoE）、`VLLM_METAX_OPTIMIZED_DP_ALL2ALL`（1）、`VLLM_METAX_ENABLE_FA_SPLIT_FORWARD`（1）、`VLLM_METAX_USE_FP8_WO_A`（1）、`VLLM_METAX_USE_QUANT_MAIN_PROJ`（1）、`VLLM_METAX_USE_SGL_FUSED_MOE_GROUPED_TOPK`（0）、`VLLM_METAX_USE_FLASHINFER_SAMPLER`（默认跟随上游同名为 0）、`VLLM_METAX_DISABLE_ASYNC_OUTPUT`（1）、`VLLM_METAX_ENABLE_MRV2_HWQ_BALANCING`（0）、`VLLM_METAX_MASKED_INT8_MOE`（1）、`VLLM_METAX_SOURCE_PACKED_MOE`（0，旧拼写 `VLLM_METAX_W4A8_SOURCE_PACKED_MOE` 作为别名）、`VLLM_METAX_NATIVE_MASKED_ACT`（0）、`VLLM_METAX_MOONCAKE_EARLY_READY`（1）。

## 分派与 Shape-Regime 切换表

| 配置/Shape 区间 | 硬件瓶颈（推断） | 分派/参数 | 代码切换条件 |
|---|---|---|---|
| 设备 ISA `>=16` / `15..16` / `10..11` | FP8 能力差异 | capability `(8,9)` / `(8,6)` / `(8,0)` | `MxsmlMacaPlatform.get_device_capability`（`platform.py:786-800`）；`supports_fp8` 仅在 (8,9) 真 |
| MLA 请求且需 dense decode | KV 带宽 + split-KV 并行 | `MacaFlashMLABackend`；dense FP8 元数据不支持 | 优先级 `[FLASHMLA, TRITON_MLA, FLASHMLA_SPARSE]`；`ops/flashmla.py:59-84` |
| MLA + Triton 回退 | 同上 | `num_kv_splits = min(next_pow2(max_seq_len/512), sm_count*2)`；`VLLM_BATCH_INVARIANT` 强制 1 | `triton_mla.py:52-58,276-282` |
| 非 MLA + kv_cache_dtype fp8_e4m3 | 向量 attention | FA3 仅 capability (8,9)；FA2 其他；不支持 FP8 KV 时返回 None | `fa_utils.py:50-72` |
| FlashInfer 命中 | KV 分页读 + LSE 合并 | plan 略去 split/backend 参数；cudagraph 固定 15 参 `_cached_module.plan`；LSE log2→ln | `flashinfer.py:230-267,307-325,620-667,1656-1826` |
| MoE FP8（block [128,128] / [32,32]） | 专家 GEMM + 重排 | `DEEPGEMM` 优先（上游 `TritonOrDeepGemmExperts`），否则 `TRITON`（mx TritonExperts + mctlass get_kernel_m） | `oracle/fp8.py:32-49`；`triton_moe.py:396-449` |
| MoE INT8 / INT4 W4A8 / MXFP4 | 同上 | mctlass `cutlass_moe_mm_w8a8` / `cutlass_moe_mm_w4a8*` / `cutlass_moe_mm_mxfp4_w4a16`；否则 Triton | `fused_moe.py:986-1090` |
| MoE WNA16（gptq/awq，group 32/64/128） | 低比特反量化 + GEMM | 仅 `TRITON`/`TritonWNA16Experts`；`MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE && int4 && bf16` 时 w4a16 走 mctlass | `oracle/int_wna16.py:42-48`；`triton_moe.py:907-955` |
| MoE 非量化 BF16 | 带宽/算力 | `TRITON`（`get_triton_experts_cls`）；`USE_VLLM_TRITON_EXPERT=1` 切上游 | `oracle/unquantized.py:25-30`；`utils/fused_moe.py:23-29` |
| DeepEP 通信 | 跨 rank all-to-all | 仅 LL/HT/naive ag-rs 三类 | `all2all_utils.py:73-90` |
| `deepseek_v4_fp8` 线性层 block [32,32] + e8m0 | FP8 GEMM | `MctlassFp8LinearMethod`；`MctlassFp8BlockScaledMMKernel` 要求 ISA>=16、K%32==0 | `deepseek_fp8.py:26-42`；`linear_kernels/fp8.py:46-65` |
| `mxfp8` / `modelopt_mxfp8` 含 NVFP4 专家 | FP8 激活 + FP4 权重 | `MacaMiniMaxM3MxFp8Config` 强校验后 `MacaMiniMaxM3NvFp4MoEMethod` | `minimax_m3.py:30-78` |
| 睡眠/唤醒 | 显存释放与恢复 | `macamem`：level 1 卸 weights+runtime+cudagraph；>1 仅 runtime+cudagraph | `sleep_mode_backend.py:41-71` |

## 硬件约束方程与执行流

**能力/资源口径（C500）**：104 AP、wave=64、每 AP 2048 threads / 64 KiB shared / 131072×32-bit 寄存器、block ≤ 1024 threads；源公式 `StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`（旧 Wiki 保守式，104 STREG → 7 waves/PEU）。本层 Python 分派只间接影响资源：
- **split-KV 并发上限**：`_compute_num_kv_splits` 的 `max_splits = sm_count * 2`（`sm_count` 来自 `current_platform.num_compute_units()`，MACA 下即 `torch.cuda.get_device_properties().multi_processor_count`，C500 为 104）→ 最多 208 个 split；每个 split 的 `attn_logits` 列宽 `kv_lora_rank+1`（DeepSeek V3 类为 513）× float32 × `B × q_num_heads`，workspace 预留大小按最大模型长度算出，若 `max_model_len` 很大而 `sm_count*2` 限制 split 数，单 split 处理 `ceil(max_seq_len / max_splits)` 个 token。
- **tile 联动约束**：mctlass `get_kernel_m` 返回 `kernel_m` 后两段 GEMM 与 `moe_align_block_size` 的 `BLOCK_SIZE_M` 被强制同步；若 `kernel_m <= 0` 直接 `assert`（`triton_moe.py:785-793` 等），因此 mctlass 的可用性取决于形状（E/N/K/topk）与 MACA 上权重布局。
- **FP8 门控**：`supports_fp8()` = capability ≥ (8,9)；在 `(8,0)/(8,6)` 设备上 `verify_quantization("fp8"/"deepseek_v4_fp8")` 启动期失败，且 `MctlassFp8BlockScaledMMKernel.is_supported` 返回失败原因 `"MCTlass block-FP8 requires MetaX ISA >= 16 (capability >= 8.9)"`。
- **Sleep 资源标签**：`suspend(level=1)` 卸 `weights`、`runtime`、`cudagraph` 三类标签；`MacaMemBackend.preserves_communicators()=True` 意味着 NCCL 缓冲区不在 allocator 池内（注释），唤醒后无需重建通信器。

**Attention 选择与执行流（ASCII）**：

```
VllmConfig → MacaPlatformBase.get_attn_backend_cls(selected?, selector_cfg)
  capability = MxsmlMacaPlatform.get_device_capability()     # ISA→(8,9)/(8,6)/(8,0)
  if selected: validate_configuration() or raise ValueError
  else:
     priorities = [FLASHMLA, TRITON_MLA, FLASHMLA_SPARSE] if use_mla
                  else [FLASH_ATTN, TRITON_ATTN, FLASHINFER, FLEX_ATTENTION, TURBOQUANT]
     for p, backend in enumerate(priorities):
        if backend.validate_configuration(capability, **selector) == []: candidate
     pick min(priority)
  execute:
    FlashInfer path:  context.run() → lse (log2) → log2_lse_to_ln → merge_attn_states(out, ctx, ln_lse, q, ln_lse)
    TritonMLA path:   decode_attention_fwd(q, kv, kv_c, o, lse, block_table, seq_lens,
                                            attn_logits[B,H,splits,512+1], num_kv_splits, scale, PAGE_SIZE, is_mla=True)
    FlashMLA path:    flash_mla_sparse_fwd / flash_mla_with_kvcache (dense fp8 metadata raises NotImplementedError)
```

**MoE 执行流（mctlass Python API）**：

```
UnquantizedFusedMoEMethod / Fp8MoEMethod / Mxfp4MoEMethod / WNA16 ...
  select_*_moe_backend() → experts_cls (TritonExperts / TritonWNA16Experts / BatchedDeepGemmExperts / ...)
experts.forward():
  if MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE:
      kernel_m = mctlassEx.FusedMoeGEMM.get_kernel_m(a, w1, out, E, M, N, K, topk[, quant kwargs])
      stage1_config["BLOCK_SIZE_M"] = stage2_config["BLOCK_SIZE_M"] = kernel_m
  moe_align_block_size(topk_ids, stage1.BLOCK_SIZE_M, E)
  gemm1: mctlassEx_fused_moe_*  ── or ──  mcoplib.triton_fused_moe.fused_moe_triton_kernel
  activation (+ optional quant)
  gemm2: mctlassEx_fused_moe_*  ── or ──  Triton WNA16 kernel
```

## Trick/陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| OOT `PlatformEnum.OOT` + `device_type="cuda"` | 复用 CUDA 工具链与 PyTorch 分发键 | `Platform.is_cuda()` 为 false（影响 `should_moe_wna16_use_cuda`、marlin 等上游分支） | 无 | 任何依赖 `current_platform.is_cuda()` 的上游逻辑在 MACA 走"非 CUDA"分支 | 平台层 |
| `USE_PRECOMPILED_KERNEL` 注入 vLLM env 作为编译因子 | 防止两种内核模式共享同一 CUDA Graph 缓存 | 源构建必须提供完整 `_C_stable_libtorch`/`_moe_C_stable_libtorch`；否则启动即失败 | 无 | 源码构建缺失扩展、或两种模式混用同一 cache 目录 | 构建/缓存 |
| `mxSml` ISA → 伪 capability（8.9/8.6/8.0） | 统一上游 `validate_configuration` 的能力比较 | ISA 与 SM 语义不同；`supports_fp8` 只看是否 ≥(8,9) | 无 | `NonMxsmlMacaPlatform` 直接返回 torch capability（可能不是 8.9）；ISA < 10 返回 None 会触发 `assert device_capability is not None` | 平台层 |
| FA3 仅 `(8,9)` + FP8/FA2 缺席；FA4 未实现 | 避免在非 FP8 设备误用 FA3 几何 | FA3 对 alibi/sinks 回退 FA2；FA2 sinks 限 bf16 + hd 64/192 | FA3/FA2 内部 softmax 均为 fp32 累加；MACA 不提供任何 FA4 路径 | capability 非 8.9 且请求 FP8 KV → `get_flash_attn_version` 返回 None，后端不可用 | 后端选择 |
| FlashInfer LSE log2→ln 转换 | 复用统一 `merge_attn_states`（自然对数假设） | 每次 prefill/DCP 合并多一次 `mul(log(2))` 与转置拷贝 | `log2_lse_to_ln` 在 FP32 上乘 `ln 2`；若漏转会把 `p_scale` 算错 | 多 item scoring（`prefix_len_ptr`）直接 NotImplementedError；`backend=`/split 参数不可调 | Python 胶水 |
| TritonMLA split-KV 上限 `sm_count*2` | 避免 split 过多导致归约/workspace 膨胀 | `max_seq_len` 很大时单 split 工作量线性增长；`VLLM_BATCH_INVARIANT` 强制 1 split | 每 split 存 `kv_lora_rank+1`（含 LSE）；causal 多 token decode 用逐行 `seq_lens` 偏移 | `B % num_decodes != 0` 断言；多 token causal + DCP>1 断言失败；`block_size%16!=0` 拒绝 | 后端实现 |
| mctlass `get_kernel_m` 回写 `BLOCK_SIZE_M` | 让 align 的 padded 布局与 GEMM tile 精确匹配，避免越界读 | 需要额外一次 mctlass 查询/launch（可能跳过部分优化）；`kernel_m<=0` 断言 | 仅整数 tile 选择，无浮点语义 | 形状/QAT 配置不支持 mctlass 时失败；WNA16 需 `int4 + bf16 + block_shape[1]>0`；MACA 上 `MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE=0` 直接回落 Triton | MoE 分派 |
| `filter_expert = expert_map is not None` | 无 EP 时省去 `-1` 检查分支 | 若配置允许 `-1` expert id 但 `expert_map is None`（非 EP 下的其他过滤）会 trap（源注释） | 无 | EP 关闭却出现负 expert id；或 `ignore_invalid_experts` 语义变化 | MoE experts 契约 |
| Oracle 优先 DEEPGEMM / BATCHED_DEEPGEMM，但 INT8 与 W4A8 多数需要 MACA 专属 mctlass/DeepEP LL | 把 DeepGEMM 风格 masked grouped GEMM 接到 mctlassEx / mcoplib | 依赖外部 `deep_gemm`/`mctlassEx`/`mcoplib` 是否可用；`source_packed_dispatch` 强制 `BatchedDeepGemmExperts` 与 DeepEP LL | 量化后 GEMM 数值由外部库决定，本仓只做布局/scale 排布（如 N-major block scales、`is_scale_ue8m0`） | 未装 mcoplib：`masked_int8` 的 native 路径不可用；`USE_PRECOMPILED_KERNEL=0` 时 `fused_moe_triton_kernel=None` | MoE/quant 分派 |
| `MctlassFp8BlockScaledMMKernel` block-32 动态激活 + UE8M0 尺度 upcast | 支持 DeepSeek V4 的 [32,32] block 与 e8m0 尺度 | 要求 K%32==0、ISA>=16、动态 1x32 激活组；`process_weights_after_loading` 做一次尺度 upcast 拷贝 | block-32 尺度先解码 exponent 为 fp32 再参与 GEMM，数值上与 UE8M0 解码一致 | capability<8.9、静态激活尺度、K 不整除 32 | Linear kernel |
| `QuantFP8` OOT 强制 `forward_cuda` | 规避 C600-U native grouped FP8 暖机期 ATU fault | 放弃 native 分组量化路径；`enabled()` 需特判（源注释：OOT register 覆盖了 `cls.name`） | 与 native 路径的舍入差异未量化 | 若上游修复 native 后仍保留此覆盖会失去原生加速 | Custom op 覆盖 |
| `MacaMemBackend` 三类标签挂起 + 通信器保留 | 按需释放显存（weights 仅 level 1 释放） | 级别语义与 vLLM 上游 `cumem` 不同；`preserves_communicators=True` 假定 NCCL 缓冲在 allocator 池外 | 无 | level 选择与外部显存监控预期不一致；若通信缓冲进入池内会被错误卸载 | 内存/生命周期 |
| `MacaWorker` 精度调试要求 `--enforce-eager` | 规避 CUDA Graph 捕获绕过 Python 钩子 | 失去图捕获性能；`MacaWorker` 在未请求 dump 时也是空壳 | 无 | `enforce_eager=False` 且请求 dump 直接 ValueError；未装 `mindstudio-probe` 启动失败 | Worker/调试 |

## 源码证据（固定 HEAD）

`vLLM-metax` HEAD = `2b99eff74caa80616ad5b9afd20502b34b194ed1`（快照 `maca-deepdive-vllm-metax-2b99eff7`）。

| 文件（相对 `vLLM-metax/`） | 行范围 | 关键内容 |
|---|---|---|
| vllm_metax/platform.py | 27-34, 84-113, 138-290, 297-394, 405-549, 599-740, 782-840 | 编译因子注入、优先级、平台类、config 改写、选择器、能力/FP8、MXSML ISP 映射 |
| vllm_metax/v1/attention/registry.py | 1-63 | 本地后端类路径注册 |
| vllm_metax/v1/attention/ops/flashmla.py | 14-131 | FlashMLA 可用性、dense FP8 未实现、torch 参考 |
| vllm_metax/v1/attention/backends/mla/triton_mla.py | 46-79, 123-130, 255-355 | split-KV 计算、workspace、forward_mqa |
| vllm_metax/v1/attention/backends/fa_utils.py | 30-159 | FA2/FA3 版本与几何门控 |
| vllm_metax/third_party/fa_interface.py | 30-96 | FA 头维度/块大小/FA4 不可用 |
| vllm_metax/v1/attention/backends/mla/flashmla.py | 61-104 | 支持性校验 |
| vllm_metax/v1/attention/backends/flashinfer.py | 65-73, 230-267, 307-325, 389-400, 530-537, 620-668, 693-699, 1656-1826 | MACA plan 参数裁剪、log2 LSE 转换、TRTLLM/sink 拒绝、fast_plan_decode |
| vllm_metax/v1/attention/ops/merge_attn_states.py | 72-187 | MACA 自定义核与 Triton 回退条件 |
| vllm_metax/v1/attention/backends/flash_attn.py | 51-54, 222-245, 543-555 | sinks 限制、块大小拒绝 |
| vllm_metax/v1/attention/backends/triton_attn.py | 37-46, 342-349, 382-383 | 本地 unified attention、块/头约束 |
| vllm_metax/model_executor/layers/fused_moe/fused_moe.py | 48-59, 980-1090, 1238-1340, 1554-1737 | mctlass 调用、wna16 配置、默认调参 |
| vllm_metax/model_executor/layers/fused_moe/oracle/{fp8,unquantized,int8,int_wna16,mxfp4}.py | 25-150 | 各量化 oracle 优先级与映射 |
| vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py | 360-520, 895-1035 | get_kernel_m 联动与 WNA16 |
| vllm_metax/model_executor/layers/fused_moe/masked_int8_moe.py | 14-235 | masked INT8 激活/pack 路由 |
| vllm_metax/model_executor/layers/fused_moe/source_packed_dispatch.py | 84-260 | source-packed 前置约束 |
| vllm_metax/model_executor/layers/fused_moe/all2all_utils.py | 30-90 | DeepEP 支持边界 |
| vllm_metax/model_executor/layers/quantization/_python_api_ops.py | 1-130 | mctlassEx Python API 包装 |
| vllm_metax/registry/quant_config/{__init__,fp8,deepseek_fp8,mxfp4,minimax_m3}.py | 1-140 | 量化方法注册与 `get_quant_method` |
| vllm_metax/registry/linear_kernels/{fp8,int8,mxfp8,mp}.py | 1-95 | OOT linear kernel 与能力检查 |
| vllm_metax/model_executor/layers/quantization/_cutlass_ops.py | 9-80 | 16 对齐回退 Triton |
| vllm_metax/registry/custom_ops/layers/quantization/input_quant_fp8.py | 8-30 | QuantFP8 强制 CUDA 路径 |
| vllm_metax/registry/custom_ops/layers/sparse_attn_indexer/sparse_attn_indexer.py | 163-260 | DeepGEMM 依赖与 mx_* op 分派 |
| vllm_metax/model_executor/layers/indexer_topk.py | 143-235 | MACA topk backend 限制 |
| vllm_metax/device_allocator/sleep_mode_backend.py | 29-78 | macamem 挂起级别 |
| vllm_metax/v1/worker/gpu_worker.py | 1-45 | MacaWorker 精度调试包裹 |
| vllm_metax/envs.py | 16-134 | 全部 `VLLM_METAX_*` 开关与默认值 |

## 未决问题与验证边界

- **未上机**：未在 C500/C550/C600-U 上运行各后端组合；未实测 mctlassEx `get_kernel_m` 的真实 tile、`filter_expert=False` 下 `-1` expert id 的 trap 行为、DeepEP LL/HT 在 MACA 的通信可用性、FlashInfer log2→ln 路径的数值误差、TritonMLA split-KV 的 workspace 峰值、`macamem` 挂起/恢复后的显存与通信器状态、`MacaWorker` 精度 dump 产物。
- **外部依赖不可静态确认**：`mcoplib` / `mctlassEx` / `flash_mla` / `flash_attn`（及 `flash_attn_3`）/ `deep_gemm` 的安装版本与 op 签名不在本仓；`_is_flashmla_available()` 恒 `(True, None)`，实际导入失败时在模块 import 期抛异常；`platform.py` 对 `mcoplib.sgl_kernel` 的导入失败仅 warning。
- **行为不一致/风险**：`should_moe_wna16_use_cuda` 依赖 `current_platform.is_cuda()`，OOT 平台下恒假（需确认上游 `Platform.is_cuda` 实现是否按 `_enum` 判定）；`get_default_config` 的 `num_stages_maca=2` 只在 `current_platform.is_rocm()` 与 wna16/fp8-block 分支生效，通用分支 MACA 实际用 4/3（注释仅解释 "on Maca" 但条件写的是 `is_rocm()`）；`USE_PRECOMPILED_KERNEL=0` 时 `fused_moe_triton_kernel=None` 可能导致 Triton 回退不可用；`QuantFP8` 强制 `forward_cuda` 属于对 C600-U 未根因故障的规避。
- **跨卡**：native 内核侧见 [vLLM-metax csrc 非 KV 算子族](vllm-metax-csrc-attention-mamba-moe-and-router-kernels.md) 与 [vLLM-metax csrc 量化与 KV Cache 内核](vllm-metax-csrc-quantization-and-kv-cache-kernels.md)；平台钩子与后端选择的既有专题见 [平台配置钩子](platform-hooks/platform-config.md)、[注意力后端选择](attention-backend-selection/backend-priority.md)、[INT8 MoE 后端](int8-moe-backend/int8-selection.md)、[W4A8 masked MoE](w4a8-moe/w4a8-masked-moe.md)、[睡眠模式](../concepts/sleep-mode-memory/sleep-and-wake.md)。
