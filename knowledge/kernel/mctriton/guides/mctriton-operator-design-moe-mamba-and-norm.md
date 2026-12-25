---
type: Guide
title: mcTriton 算子设计：MoE、Mamba SSD 与 Norm 融合边界
description: '固定源码驱动的 MoE/Mamba/Norm 算子设计指南：SGLang/mcoplib fused MoE（IS_MACA 提升 fp8 dot、mctlassEx 直通、BLOCK512 act_and_mul、moe_sum_reduce BLOCK_M=1/BLOCK_DIM=2048/nw16、共享专家追加）、vLLM TritonMoE（staged_config、SWIGLUSTEP clamp 7.0 补丁、W4A16 仅 bf16、filter_expert 门禁）、INT8 组 GEMM+combine（128×256×128 nw8 ns2、int32 累加、relaxed atomic_add）、Mamba SSD 四段流水与 autotune 裁剪表、Diffusion RMSNorm/GroupNorm+SiLU 的单遍-分块-两遍边界、McFlashInfer Triton norm/activation/quant 的 fp32 规约与 dtype clamp 契约；status draft，未上机复测。'
tags:
- task.design
- task.optimization
- topic.operators
- topic.precision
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
- mctriton moe mamba norm design
- maca fused moe triton design
- mamba ssd triton pipeline
- group norm silu triton boundary
- mcflashinfer triton norm precision
sources:
- key: sglang-moe-header
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L34-L82
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: sglang-moe-kernel
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L334-L410
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: sglang-moe-dot
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L585-L680
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: sglang-moe-invoke
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L813-L910
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: sglang-moe-act
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L1284-L1410
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: sglang-moe-sum
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L1411-L1502
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: sglang-moe-append
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L1505-L1600
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: sglang-moe-append-w
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L1727-L1876
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: mcoplib-moe-header
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_moe.py#L1-L65
  locator: mcoplib/triton_fused_moe.py
  role: implementation
- key: mcoplib-moe-signature
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_moe.py#L312-L372
  locator: mcoplib/triton_fused_moe.py
  role: implementation
- key: mcoplib-moe-wrapper
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_moe.py#L1211-L1347
  locator: mcoplib/triton_fused_moe.py
  role: implementation
- key: mcoplib-moe-invoke
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_moe.py#L1496-L1710
  locator: mcoplib/triton_fused_moe.py
  role: implementation
- key: mcoplib-moe-sum
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_moe.py#L1753-L1837
  locator: mcoplib/triton_fused_moe.py
  role: implementation
- key: vllm-triton-moe-support
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py#L89-L112
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py
  role: implementation
- key: vllm-triton-moe-act
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py#L221-L247
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py
  role: implementation
- key: vllm-triton-moe-fwd
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py#L340-L470
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py
  role: implementation
- key: vllm-triton-moe-w4
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py#L580-L660
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py
  role: implementation
- key: vllm-triton-moe-w4a16
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py#L872-L960
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py
  role: implementation
- key: mcoplib-moe-combine
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_moe_quant_group_gemm_combine.py#L126-L266
  locator: mcoplib/triton_moe_quant_group_gemm_combine.py
  role: implementation
- key: ssd-chunk-scan
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py#L21-L160
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py
  role: implementation
- key: ssd-chunk-scan-body
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py#L380-L455
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py
  role: implementation
- key: ssd-chunk-scan-launch
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py#L561-L700
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py
  role: implementation
- key: ssd-chunk-state
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py#L21-L35
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py
  role: implementation
- key: ssd-chunk-state-main
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py#L128-L215
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py
  role: implementation
- key: ssd-chunk-state-launch
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py#L686-L745
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py
  role: implementation
- key: ssd-bmm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_bmm.py#L18-L79
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_bmm.py
  role: implementation
- key: ssd-state-passing
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py#L18-L32
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py
  role: implementation
- key: ssd-state-passing-body
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py#L112-L175
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py
  role: implementation
- key: rmsnorm-onepass
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/diffusion/norm/rmsnorm_onepass_triton.py#L11-L77
  locator: python/sglang/kernels/ops/diffusion/norm/rmsnorm_onepass_triton.py
  role: implementation
- key: group-norm-constants
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/diffusion/norm/group_norm_silu_triton.py#L10-L15
  locator: python/sglang/kernels/ops/diffusion/norm/group_norm_silu_triton.py
  role: implementation
- key: group-norm-onepass
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/diffusion/norm/group_norm_silu_triton.py#L17-L63
  locator: python/sglang/kernels/ops/diffusion/norm/group_norm_silu_triton.py
  role: implementation
- key: group-norm-chunked
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/diffusion/norm/group_norm_silu_triton.py#L66-L223
  locator: python/sglang/kernels/ops/diffusion/norm/group_norm_silu_triton.py
  role: implementation
- key: group-norm-launch
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/diffusion/norm/group_norm_silu_triton.py#L258-L400
  locator: python/sglang/kernels/ops/diffusion/norm/group_norm_silu_triton.py
  role: implementation
- key: group-norm-twopass-kernels
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/diffusion/norm/group_norm_silu_twopass_triton.py#L32-L161
  locator: python/sglang/kernels/ops/diffusion/norm/group_norm_silu_twopass_triton.py
  role: implementation
- key: group-norm-twopass-predicate
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/diffusion/norm/group_norm_silu_twopass_triton.py#L164-L258
  locator: python/sglang/kernels/ops/diffusion/norm/group_norm_silu_twopass_triton.py
  role: implementation
- key: mcfi-norm
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/triton/kernels/norm.py#L7-L77
  locator: flashinfer/triton/kernels/norm.py
  role: implementation
- key: mcfi-activation
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/triton/kernels/activation.py#L7-L64
  locator: flashinfer/triton/kernels/activation.py
  role: implementation
- key: mcfi-quant
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/triton/kernels/quant.py#L5-L27
  locator: flashinfer/triton/kernels/quant.py
  role: implementation
claims:
- id: fused-moe-maca
  kind: code
  section: Fused MoE Triton 内核与 MACA 适配
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-moe-header
  - sglang-moe-kernel
  - sglang-moe-dot
  - sglang-moe-invoke
  - sglang-moe-act
  - sglang-moe-sum
  - sglang-moe-append
  - mcoplib-moe-header
  - mcoplib-moe-signature
  - mcoplib-moe-wrapper
  - mcoplib-moe-invoke
  - mcoplib-moe-sum
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L585-L680
  note: SGLang fused_moe_kernel 用 tl.constexpr 开关（BLOCK_SIZE_*、GROUP_SIZE_M、IS_MACA、use_fp8_w8a8、FUSE_SWIGLU 等）；MACA 上 FP8 dot 提升到 compute_type，swap_ab 仅 SM90 启用；配置项由 config dict 传入 BLOCK_SIZE_M/N/K 与 num_warps/num_stages；act_and_mul 固定 BLOCK_SIZE=512，moe_sum_reduce 固定 BLOCK_M=1/BLOCK_DIM=2048/NUM_STAGE=1/nw16，共享专家追加核 nw=1 或 8。
- id: vllm-triton-moe
  kind: code
  section: vLLM TritonMoE 分阶段配置、激活与 W4A16 路由
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-triton-moe-support
  - vllm-triton-moe-act
  - vllm-triton-moe-fwd
  - vllm-triton-moe-w4
  - vllm-triton-moe-w4a16
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py#L340-L470
  note: try_get_optimal_moe_config 后经 initialize_staged_config 得到 w13/w2 两阶段 BLOCK_SIZE_M；SPLIT_K>1 需先 zero intermediate_cache；fp8/int8 输入 compute_type 映射为 bf16；SWIGLUSTEP 本地补丁默认 clamp 7.0 并支持 per-block quant 变体；W4A16 仅在 bf16 + block_shape[1]>0 且 MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE 时走 mctlass，否则走 Triton WNA16。
- id: int8-group-gemm
  kind: code
  section: INT8 分组 GEMM + combine 内核与 C600-U 配置
  scope:
    platforms:
    - c600u
  evidence:
  - mcoplib-moe-combine
  locator: mcoplib/triton_moe_quant_group_gemm_combine.py#L126-L266
  note: _group_gemm_combine_kernel 以 int8×int8→int32 tl.dot 累加、权重按 [K,N] 直接加载避免 tl.trans，fp32 反量化乘 per_token_scale*router_weight*experts_scale 后 relaxed atomic_add 回 convergent_tokens；DEFAULT_CONFIG=128/256/128、num_warps=8、num_stages=2 针对 C600-U hidden=1536/new_hidden=4096/M~640。
- id: mamba-ssd-pipeline
  kind: code
  section: Mamba SSD 分块流水与 autotune 裁剪
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - ssd-chunk-state
  - ssd-chunk-state-main
  - ssd-chunk-state-launch
  - ssd-state-passing
  - ssd-state-passing-body
  - ssd-chunk-scan
  - ssd-chunk-scan-body
  - ssd-chunk-scan-launch
  - ssd-bmm
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py#L21-L160
  note: chunk_cumsum（BLOCK_SIZE_H 2..64）、chunk_state（14 配置，grid M×N / batch*nchunks / nheads）、state_passing（BLOCK_SIZE 64..2048 顺序跨 chunk 递推）、chunk_scan（23 配置，BLOCK_SIZE_DSTATE=next_pow2 或 16，prev_states 转 C dtype 后 tl.dot）、bmm（9 配置）；全部用 prune_oversized_tiles 裁剪。
- id: diffusion-norm
  kind: code
  section: Diffusion RMSNorm 与 GroupNorm+SiLU 的融合边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - rmsnorm-onepass
  - group-norm-constants
  - group-norm-onepass
  - group-norm-chunked
  - group-norm-launch
  - group-norm-twopass-kernels
  - group-norm-twopass-predicate
  locator: python/sglang/kernels/ops/diffusion/norm/group_norm_silu_triton.py#L258-L400
  note: RMSNorm 单遍 BLOCK_SIZE_SEQ=min(16,next_pow2(max(1,S//512)))、BLOCK_SIZE_DIM=next_pow2(D)；GroupNorm+SiLU 在 group_size<2^18 走单遍 grid(num_groups,batch)、BLOCK_SIZE<=4096，否则走 3 核分块（BLOCK 4096×2，stats/apply nw8、finalize nw4，chunks>=64 且 spatial 整除时用 scalar-affine apply）；channels_last 两遍路径要求 C 为 2 的幂且 <=2048，偏移折叠为 scale/shift，nw4。
- id: mcflashinfer-norm-precision
  kind: code
  section: McFlashInfer Triton norm/activation/quant 精度契约
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcfi-norm
  - mcfi-activation
  - mcfi-quant
  locator: flashinfer/triton/kernels/norm.py#L7-L77
  note: rms_norm_kernel 分两遍循环处理任意 n，FP32 累加平方和并 rsqrt(sum/n+EPS)，残差 x+r 写回 r_ptr，结果先 fp32 再按 HF 行为转窄类型乘权重；silu_and_mul_kernel 2D grid 计算 sigmoid(a)*a*b 并支持输入/输出 scale；scale_and_clamp 对 fp8e4nv(±448)、fp8e5(±57344)、fp16(±65504)、bf16(±3.3895e38) 硬编码 clamp。
gaps:
- 未在目标卡实测 MoE/Mamba/Norm 内核的数值与性能；配置与边界来自源码默认值和注释。
- 未覆盖 mcoplib/DeepEP 侧其他 MoE 路由与 dispatch 内核。
- Diffusion norm 的 torch.compile/custom_op 注册路径与懒回退（MPS/CPU）只按源码陈述，未做运行时验证。
---

## 结论与适用边界

本卡聚焦三类算子族的 mcTriton 设计：MoE（SGLang/mcoplib/vLLM 三套路径 + INT8 组 GEMM）、Mamba SSD 四段分块流水、以及 Norm 类（Diffusion RMSNorm/GroupNorm+SiLU 与 McFlashInfer norm/activation/quant）。所有引用固定为 `maca-deepdive-sglang-1c1ca8ba`、`maca-deepdive-mcoplib-39511c53`、`maca-deepdive-vllm-metax-2b99eff7`、`maca-deepdive-mcflashinfer-4d23f89f`；未上机复测，`status: draft`、`verify.unverified`。

## Fused MoE Triton 内核与 MACA 适配

**SGLang 侧**（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:34-82`）：

- 兼容层导入 `is_maca` 并得到 `_is_maca`；`enable_mctlass_fused_moe_python_api = _is_maca and os.getenv("ENABLE_MCTLASS_FUSED_MOE_PYTHON_API", "1") == "1"`（默认开启）。
- `should_enable_swap_ab(BLOCK_SIZE_M, BLOCK_SIZE_N)` 只在 `_is_cuda` 且 `is_sm90_supported()` 且 `BLOCK_SIZE_M < 64 and BLOCK_SIZE_N >= 64` 时返回 True；MACA 为 False。
- 主内核 `fused_moe_kernel` 的 `tl.constexpr` 开关包括 `BLOCK_SIZE_M/N/K`、`GROUP_SIZE_M`、`MUL_ROUTED_WEIGHT`、`top_k`、`compute_type`、`IS_MACA`、`use_fp8_w8a8`、`use_int8_w8a8`、`use_int8_w8a16`、`per_channel_quant`、`even_Ks`、`c_sorted`、`filter_expert`、`swap_ab`、`FUSE_ADD_TO_OUTPUT`、`MASK_OUTPUT`、`FUSE_SUM_ALL_REDUCE`、`LORA_PRESERVE_BASE`、`ROUTER_TOPK`、`FUSE_SWIGLU`（默认 False）、`USE_GDC`、`GDC_EARLY`（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:334-410`）。
- MACA 关键分支：`use_fp8_w8a8 and IS_MACA` 时把 `a`/`b` 提升到 `compute_type` 再 `tl.dot`，block-wise 与 per-tensor 两处都覆盖（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:597-620`）。`FUSE_SWIGLU` 路径在寄存器里把偶/奇列拆成 gate/up，并用内联汇编精确匹配 `__fdividef`/`__expf` 的 1-2 ULP 行为（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:634-680`）。
- `invoke_fused_moe_kernel` 入口位于 `sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:813-910`：参数含 `block_shape`、`use_fp8_w8a8`/`use_int8_w8a8`/`use_int8_w8a16`/`use_int4_w4a8`/`use_int4_w4a16`、`a_use_tma`/`b_use_tma`、`fuse_swiglu`/`is_fp4_experts`/`use_fp4_w4a8` 等；`enable_mctlass_fused_moe_python_api` 为真时按 `use_int8_w8a8`/`use_fp8_w8a8` 走 `mctlassEx.FusedMoeGEMM.gemm(...)`，block-wise FP8 会先转置 `A_scale`/`B_scale` 并传 `scale_a_layout="m-major"`、`scale_b_layout="n-major"`（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:979-1015`）。

**mcoplib 侧**（`mcoplib/mcoplib/triton_fused_moe.py:1-65`，`mcoplib/mcoplib/triton_fused_moe.py:312-372`）：

- 与 SGLang 同源，但 `swap_ab` 通过 `_is_sm90_supported()` 判定（`major >= 9`），MACA 恒 False；`_support_tensor_descriptor` 探测 `triton.tools.tensor_descriptor`。
- Python wrapper `fused_moe_triton_kernel` 与 `fused_moe_triton_kernel_gptq_awq` 把 `**kwargs`（含 `BLOCK_SIZE_M/N/K`、`GROUP_SIZE_M`、`SPLIT_K`、`num_warps`、`num_stages`、`MUL_ROUTED_WEIGHT`、`top_k`、`compute_type`、`use_fp8_w8a8`、`use_int8_w8a8`、`use_int8_w8a16`、`per_channel_quant`、`HAS_BIAS`、`E`、`UPGRADE*`、`FAST_F32_TO_BF16` 等）原样转发给 `fused_moe_kernel[grid]`（`mcoplib/mcoplib/triton_fused_moe.py:1211-1347`）。
- `sgl_invoke_fused_moe_kernel` 统一校验 `topk_weights.stride(1)==1`、`sorted_token_ids.stride(0)==1`，根据 `fuse_add_to_output`/`mask_output`/`fuse_sum_all_reduce` 互斥关系做断言，并支持 TMA descriptor 缓存与 GPTQ/AWQ 分支（`mcoplib/mcoplib/triton_fused_moe.py:1496-1710`）。

**激活与归约**：

- `act_and_mul_kernel` 以 `BLOCK_SIZE=512` 扫描 `half_hidden_size`，支持 `"silu"`（`x * sigmoid(x)`）与 `"gelu"`（tanh 近似，`kAlpha=0.7978845608028654`）；`SWIGLU_LIMIT` 存在时 gate 取 `min(gate, L)`、up 夹到 `[-L, L]`，激活后转回输入 dtype 再与 up 相乘（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:1284-1410`）。
- `_moe_sum_reduce_kernel` 用 `BLOCK_M=1`、`BLOCK_DIM=2048`、`NUM_STAGE=1`、`num_warps=16`，fp32 累加 topk 维后乘 `routed_scaling_factor`；支持 PDL（`USE_GDC`/`launch_pdl`）时先 `gdc_wait`/`gdc_launch_dependents`（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:1411-1502`，mcoplib 同参数见 `mcoplib/mcoplib/triton_fused_moe.py:1753-1837`）。
- 共享专家追加：`_fused_append_shared_experts_kernel` 以 `num_warps=1` 启动，把 `topk_ids/topk_weights` 后拼 `S` 个共享专家 id 与 `scale_factor` 权重（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:1505-1600`）；带权版本按规模选择 `num_warps=8` 或 1（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:1727-1876`）。

## vLLM TritonMoE 分阶段配置、激活与 W4A16 路由

- **支持门槛**：`is_supported_config` 委托上游 `FusedMoEExperts.is_supported_config` 后追加本地规则；`padded_num_experts = (num_experts + 31) // 32 * 32`（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:89-112`）。
- **激活补丁**：`activation()` 中 `SILU + clamp_limit` 走 `swiglu_limit_func(output, input, clamp_limit)`；`SWIGLUOAI_UNINTERLEAVE` 要求 `clamp_limit` 非空；`SWIGLUSTEP` 走本地 `vllm_metax._custom_ops.swiglustep_and_mul`，`limit` 为空时默认 7.0，注释说明上游 `apply_moe_activation` 丢弃了该限额，需保留本地兜底（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:221-247`）。
- **主路径**（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:340-470`）：
  - `get_config_dtype_str(...)` 生成 config dtype，随后 `try_get_optimal_moe_config(w1.size(), w2.size(), top_k_num, config_dtype, num_tokens, block_shape=self.block_shape)`，再 `initialize_staged_config(config)` 拆成 w13/w2 两阶段配置。
  - `compute_type`：bf16→`tl.bfloat16`，fp16→`tl.float16`，fp32→`tl.float32`，`float8_e4m3fn/e4m3fnuz/int8`→`tl.bfloat16`。
  - `intermediate_cache1/2/3` 在 workspace 上 `_resize_cache`，不额外分配；`SPLIT_K > 1` 时 `intermediate_cache1.zero_()`；w2 阶段若 `expert_map is not None or SPLIT_K>1` 需 `intermediate_cache3.zero_()`。
  - `mctlass_fused_moe` 的 `filter_expert` 默认 True 表示可能含 `-1`；显式设 False 时若 expert_ids 含 `-1` 会 kernel trap，因此本地仅在 `expert_map is not None`（EP remap 可能留下 `-1`）时传 True（`triton_moe.py:446-449`）。
- **FP8 块量化 + SiLU 融合**：`SILU + use_fp8_w8a8 + block_shape==[128,128]` 且非 LoRA/deep_gemm 时调用 `ops.silu_and_mul_per_block_quant(..., group_size=128)`；`SWIGLUSTEP` 对应 `swiglu_step_and_mul_per_block_quant(..., clamp_limit=limit or 7.0)`（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:580-620`）。
- **W4A16 路由**（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:872-960`）：`use_mctlass = use_int4_w4a16 and MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE and hidden_states.dtype == bfloat16 and block_shape is not None and block_shape[1] > 0`；命中时先 `maybe_override_stage_block_size_m` 改写 `staged_config[0]["BLOCK_SIZE_M"]`，再走 `mctlass_ops.cutlass_moe_mm_w4a16(..., group_size=block_shape[1], filter_expert=filter_expert)`；否则用 `invoke_fused_moe_wna16_triton_kernel`。`moe_align_block_size` 以 `staged_config[0]["BLOCK_SIZE_M"]` 对齐 expert 行。

## INT8 分组 GEMM + combine 内核与 C600-U 配置

- **内核结构**（`mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py:126-208`）：3D grid `(num_experts_per_rank, cdiv(max_expert_tokens, BLOCK_SIZE_M), cdiv(new_hidden_size, BLOCK_SIZE_N))`；`dispatch_idx = expert_token_offset + offs_m`，`valid_m = offs_m < expert_token_count`。
- **累加与精度**：`acc = tl.zeros((BLOCK_SIZE_M, BLOCK_SIZE_N), dtype=tl.int32)`；权重按 `[K, N]` 直接加载（源权重存 `[N, K]`）以省掉循环内 `tl.trans`；`acc += tl.dot(a, w, out_dtype=tl.int32)` 走 INT8 张量核，循环后 `acc_f = acc.to(tl.float32)`（`mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py:155-178`）。
- **反量化与合并**：`token_scale = per_token_scale_value * router_weight`，`acc_f *= token_scale[:, None] * experts_scale[None, :]`，再以 `tl.atomic_add(out_ptrs, acc_f, sem="relaxed", mask=...)` 回 `convergent_tokens`（`mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py:178-208`）。注意 relaxed atomic_add 意味着同 token 多专家结果依赖浮点原子序，确定性场景需外部分配或排序。
- **默认配置**：`DEFAULT_CONFIG = {"BLOCK_SIZE_M": 128, "BLOCK_SIZE_N": 256, "BLOCK_SIZE_K": 128, "num_warps": 8, "num_stages": 2}`，注释标定 C600-U `hidden=1536`、`new_hidden=4096`、每专家 `M≈640`；`group_gemm_combine` 可通过 `config` 覆盖（`mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py:211-266`）。
- **辅助数据构造**：`get_moe_tokens_info(num_tokens, num_experts, topk, ep_size=1, ep_rank=0)` 按 round-robin 专家顺序、每 token 等权 `1/topk` 生成 15 元组（scatter token id/weight、专家计数与偏移等），测试与基准共享同一实现（`mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py:31-123`）。

## Mamba SSD 分块流水与 autotune 裁剪

四段流水与配置：

| 阶段 | 内核 / 入口 | 配置与 key | 数据流 | 证据 |
|------|-------------|------------|--------|------|
| 1. cumsum | `_chunk_cumsum_fwd_kernel` | 6 配置 `BLOCK_SIZE_H` 2..64；key chunk_size/nheads；`prune_oversized_tiles({"BLOCK_SIZE_H": ("nheads",)})` | 读 dt、加 dt_bias、softplus（`dt<=20` 线性）、clamp 到 [dt_min, dt_max]，`dA = dt * A` 后 `tl.cumsum(dA, axis=1)` 写 `dt_out`/`dA_cumsum` | `sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:21-125` |
| 2. chunk state | `_chunk_state_fwd_kernel` | 14 配置 M 32..128/N 32..256/K 32..64，nw 2/4/8，ns 2..5；key hdim/dstate/chunk_size；裁剪 M←hdim,N←dstate,K←chunk_size | grid `(cdiv(headdim,M)*cdiv(dstate,N), batch*nchunks, nheads)`；states 默认 FP32（`states_in_fp32=True`） | `sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:128-215`，`ssd_chunk_state.py:686-745` |
| 3. state passing | `_state_passing_fwd_kernel` | 6 配置 `BLOCK_SIZE` 64..2048；key dim；裁剪 `BLOCK_SIZE←dim` | grid `(cdiv(dim,BLOCK_SIZE), batch, nheads)`；顺序 `for c in range(nchunks)`，状态始终 FP32，输出 `out` 与 `final_states`(FP32)，支持 `seq_idx`/`chunk_offsets` 连续批 | `sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py:18-32`，`ssd_state_passing.py:112-175`，`ssd_state_passing.py:200-281` |
| 4. chunk scan | `_chunk_scan_fwd_kernel` | 23 配置 M 32..128/N 32..256/K 32..64，nw 2/4/8，ns 1..5；key chunk_size/hdim/dstate/IS_CAUSAL；裁剪 M/K←chunk_size,N←hdim | `BLOCK_SIZE_DSTATE=max(next_pow2(dstate),16)`；`acc` FP32；`BLOCK_SIZE_DSTATE<=128` 时一次 `tl.dot(C, prev_states)`，否则循环 `BLOCK_SIZE_K` | `sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py:21-160`，`ssd_chunk_scan.py:380-455`，`ssd_chunk_scan.py:561-700` |
| 5. BMM | `_chunk_bmm_fwd_kernel` | 9 配置 M 32..128/N 32..256/K 32..64，nw 2/4/8，ns 3..5；key chunk_size/K/IS_CAUSAL；裁剪 M/N←chunk_size,K←K | 分块下三角/因果矩阵乘，供 cumsum 与 chunk scan 复用 | `sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_bmm.py:18-79` |

`prune_oversized_tiles` 的裁剪语义对四段一致：block 不得大于被切维度的 `next_power_of_2`；若全部被裁则保留 footprint 最小配置（`sglang/python/sglang/kernels/ops/mamba/triton_ops/autotune.py:19-44`）。chunk scan 的 `prev_states` 在 dot 前显式 `.to(C_ptr.dtype.element_ty)`（`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py:424-447`），与 fp32 累加器配合保持 bf16/fp16 MMA 输入精度。

## Diffusion RMSNorm 与 GroupNorm+SiLU 的融合边界

**RMSNorm 单遍**（`sglang/python/sglang/kernels/ops/diffusion/norm/rmsnorm_onepass_triton.py:11-77`）：

- 把 `[..., D]` reshape 为 `[S, D]`；`block_size_seq = min(16, next_power_of_2(max(1, S // 512)))`，grid `(cdiv(S, block_size_seq),)`；`BLOCK_SIZE_DIM = next_power_of_2(D)`。
- 行内 `tl.sum(x * x, axis=1, keep_dims=True) / D`，`rstd = tl.math.rsqrt(mean_square + EPS)`，输出 `x * rstd * w`；无显式 `num_warps`，走 Triton 默认。
- 通过 `@register_custom_op(op_name="triton_one_pass_rms_norm_cuda")` 注册，`select_impl` 对 MPS/CPU 懒回退到 torch 实现。

**GroupNorm+SiLU（NCHW 连续）**（`sglang/python/sglang/kernels/ops/diffusion/norm/group_norm_silu_triton.py:10-15`，`group_norm_silu_triton.py:258-400`）：

- 支持条件：`x.is_cuda`、非 grad、`dtype in {fp16,bf16,fp32}`、`ndim in 2..5`、`C % num_groups == 0`、weight/bias 同 dtype 且形状 `(C,)`（`group_norm_silu_triton.py:235-256`）；不满足时回退 `F.silu(F.group_norm(...))`。
- 阈值与常量：`_LARGE_GROUP_THRESHOLD = 1 << 18`（262144）、`_BLOCK_SIZE = 4096`、`_BLOCKS_PER_PROGRAM = 2`、`_CHUNK_SIZE = 8192`。
- `group_size < 2^18` 走单遍 `_group_norm_silu_contiguous_kernel`：grid `(num_groups, batch_size)`，`block_size = min(4096, next_power_of_2(max(1, min(group_size, 4096))))`；一次载入算 `sum`/`sum_sq`，方差 `var = sum_sq/group_size - mean^2`，apply 阶段按 `idx // spatial_size` 查每通道 weight/bias，输出 `y * sigmoid(y)`（`group_norm_silu_triton.py:17-63`，`group_norm_silu_triton.py:258-287`）。
- `group_size >= 2^18` 走三核分块（`group_norm_silu_triton.py:289-378`）：
  - `_group_norm_stats_kernel`：grid `(rows, chunks_per_row)`，每 program 处理 2×4096 元素，写 `partial_sum`/`partial_sq`，`num_warps=8, num_stages=3`。
  - `_group_norm_finalize_stats_kernel`：grid `(rows,)`，reduce_block `min(1024, next_power_of_2(chunks_per_row))`，写 `mean/rstd`，`num_warps=4, num_stages=2`。
  - apply：若 `spatial_size % 8192 == 0 and chunks_per_row >= 64` 走 `_group_norm_apply_scalar_affine_kernel`（每 chunk 只查一次通道 affine，`num_warps=4, num_stages=3`），否则走通用 `_group_norm_apply_kernel`（按元素 `idx//spatial_size` 查表，`num_warps=8, num_stages=3`）。

**GroupNorm+SiLU（channels_last 两遍）**（`sglang/python/sglang/kernels/ops/diffusion/norm/group_norm_silu_twopass_triton.py:32-161`，`group_norm_silu_twopass_triton.py:164-258`）：

- 支持谓词 `_twopass_supported`：CUDA、非 grad、dtype 支持、weight/bias 同设备同 dtype 且连续、`C % num_groups == 0`、`C` 为 2 的幂且 `<= 2048`；4D 入口额外要求 channels_last 布局且 `C > 1` 且空间维非退化，rows 入口要求 `(N, L, C)` 连续。
- 三核：`_gn_partial_rows_kernel`（grid `(nchunks, n_batch)`，`block_r = max(1, 8192 // C)`，`rows_per_prog = block_r * 32`，`num_warps=4`，按 C 维累加 sum/sum_sq）；`_gn_finalize_kernel`（grid `(num_groups, n_batch)`，`block_k = max(1, min(4096 // cpg, next_power_of_2(nchunks)))`，`num_warps=4`，把 affine 折叠为 `scale = w * rstd`、`shift = b - mean * scale`）；`_gn_apply_rows_kernel`（grid `(cdiv(rows, block_r), n_batch)`，`y = x * scale + shift`，`apply_silu=True` 时再做 `y * sigmoid(y)`，`num_warps=4`）。
- 4D 入口不走 layout copy：`permute(0,2,3,1).reshape(N, H*W, C)` 后执行 rows 内核再还原布局（`group_norm_silu_twopass_triton.py:222-258`）。

## McFlashInfer Triton norm/activation/quant 精度契约

**RMSNorm**（`McFlashInfer/flashinfer/triton/kernels/norm.py:7-77`）：

- 每 CTA 处理一行（`i = program_id(0)`，64 位索引）；`BLOCK_SIZE` 分块循环处理任意 `n`。
- 第一遍累加 `square_sum += x * x`（x 先转 FP32，可按需乘 `x_scale`）；若传 `r_ptr`（残差）则 `x += r` 并把结果写回 `r_ptr`。
- `rms = tl.rsqrt(tl.sum(square_sum) / n + EPS)`；第二遍对残差路径重新读 `r_ptr`，否则重读 `x_row` 并再乘 `x_scale`；计算 `result = w * (x * rms)`，按需 `scale_and_clamp` 后写 `o_row`。
- 注释说明先在 FP32 乘 RMS、再按目标窄类型写回，以精确复现 HuggingFace 行为。

**SiLU 与乘**（`McFlashInfer/flashinfer/triton/kernels/activation.py:7-64`）：

- 2D grid `(rows, cdiv(d, BLOCK_SIZE))`：`a` 取 `x[i, j]`、`b` 取 `x[i, j + d]`，均转 FP32；可选 `x_scale` 乘到 `a`/`b`；`result = tl.sigmoid(a) * a * b`；可选 `o_scale` 经 `scale_and_clamp` 后写回 `o_ptr`。

**量化 clamp**（`McFlashInfer/flashinfer/triton/kernels/quant.py:5-27`）：

- `scale_and_clamp(x, scale, dtype)` 是 `@triton.jit` 辅助，支持 `tl.float8e4nv`（±448）、`tl.float8e5`（±57344）、`tl.float16`（±65504）、`tl.bfloat16`（±3.3895313892515355e38）四档；其他 dtype 触发 `tl.static_assert(False)`。
- 实现为 `tl.clamp(x.to(tl.float32) * scale, clamp_min, clamp_max).to(dtype)`，把 scale 乘与范围截断合并在写回前完成。

## 反例与缺口

- 反例 1：在 MACA 上复用 SGLang 上游的 `FUSE_SWIGLU` 内联汇编而不核对 `__expf`/`__fdividef` 的位级意图，会与参考 `silu_and_mul` 产生 1-2 ULP 差异并翻转 bf16 尾数；源码把它当位级契约而非可选优化（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:634-680`）。
- 反例 2：忽略 `filter_expert` 语义——在无 EP remap 时传 True 或 false 无碍，但若有 `-1` 又设 False 会 kernel trap（`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:446-449`）。
- 反例 3：GroupNorm 在 `group_size >= 2^18` 仍强走单遍内核，会把长循环塞进单 CTA 且无法利用 3 核分块的并行度（`sglang/python/sglang/kernels/ops/diffusion/norm/group_norm_silu_triton.py:381-400`）。
- 反例 4：channels_last 两遍 GroupNorm 遇到 `C` 非 2 的幂会直接抛 `ValueError`（谓词拒绝），调用方必须先用 `can_use_group_norm_silu_4d`/`can_use_group_norm_silu_rows` 判断并回退。
- 缺口见 frontmatter `gaps`：未上机实测，未覆盖 DeepEP 与其他 MoE dispatch 内核。
