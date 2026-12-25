---
type: Optimization
title: 'mcoplib 融合 MoE、INT8 quant-group GEMM 与 mHC 内核：MACA 实跑路径、Triton 参数与 SM90/C600-U 门控边界'
description: 'mcoplib@39511c53 的融合 MoE（triton_fused_moe 的 sgl_fused_moe_kernel/GPTQ-AWQ、UPGRADE/FAST_F32_TO_BF16、SM90 swap_ab 与 TMA 门控）、INT8 quant-group GEMM+combine 与 reduce-sum（C600-U BLOCK 128x256x128/w8/s2、int8×int8→int32 dot、relaxed atomic_add combine）、silu_mul/swiglu FP8 e4m3 量化（UE8M0、MACA cucc 标量 ABI 规避）、MACA 精确路由（libdevice.add_rn、fp32 softmax lowering 规避、radix 禁用）与 fused_router_drop（bitonic topk+histogram）；mHC（Manifold-Constrained Hyper-Connections）pre/post：mcoplib/mcoplib/mhc.py→DeepGEMM tf32_hc_prenorm_gemm + mhc_pre_big_fuse，hidden 5120 n_splits=16 亚毫秒收益、4096/7168 的 TileLang/native 选择、__syncwarp(uint64_t(-1)) 64-lane 掩码与 C500/C600/C600UL AP 调参；显式区分真实 MACA 路径与 SM90/SM100 不可达 kernel；status draft，无上机复测。'
tags:
- task.optimization
- task.design
- task.validation
- topic.operators
- topic.model_architecture
- topic.quantization
- topic.performance
- topic.data_movement
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mcoplib-fused-moe-head
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_moe.py#L24-L65
  locator: mcoplib/triton_fused_moe.py
  role: implementation
- key: mcoplib-sgl-moe-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_moe.py#L311-L374
  locator: mcoplib/triton_fused_moe.py
  role: implementation
- key: mcoplib-fused-moe-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_moe.py#L901-L1010
  locator: mcoplib/triton_fused_moe.py
  role: implementation
- key: mcoplib-fused-moe-tail
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_moe.py#L1150-L1204
  locator: mcoplib/triton_fused_moe.py
  role: implementation
- key: mcoplib-sgl-moe-invoke
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_moe.py#L1496-L1748
  locator: mcoplib/triton_fused_moe.py
  role: implementation
- key: mcoplib-moe-extra-kernels
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_moe.py#L1752-L1907
  locator: mcoplib/triton_fused_moe.py
  role: implementation
- key: mcoplib-moe-quant-combine-ref
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_moe_quant_group_gemm_combine.py#L7-L30
  locator: mcoplib/triton_moe_quant_group_gemm_combine.py
  role: implementation
- key: mcoplib-moe-quant-combine
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_moe_quant_group_gemm_combine.py#L126-L267
  locator: mcoplib/triton_moe_quant_group_gemm_combine.py
  role: implementation
- key: mcoplib-quant-reduce
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quant_group_gemm_reduce_sum.py#L8-L99
  locator: mcoplib/triton_quant_group_gemm_reduce_sum.py
  role: implementation
- key: mcoplib-silu-fp8-head
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py#L23-L74
  locator: mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py
  role: implementation
- key: mcoplib-silu-fp8-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py#L76-L243
  locator: mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py
  role: implementation
- key: mcoplib-silu-fp8-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py#L244-L468
  locator: mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py
  role: implementation
- key: mcoplib-moe-gate-guards
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_moe_fused_gate.py#L11-L56
  locator: mcoplib/triton_sglang_moe_fused_gate.py
  role: implementation
- key: mcoplib-moe-gate-reduce
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_moe_fused_gate.py#L64-L235
  locator: mcoplib/triton_sglang_moe_fused_gate.py
  role: implementation
- key: mcoplib-moe-gate-router
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_moe_fused_gate.py#L500-L714
  locator: mcoplib/triton_sglang_moe_fused_gate.py
  role: implementation
- key: mcoplib-router-drop-top
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/fused_router_drop.py#L9-L119
  locator: mcoplib/fused_router_drop.py
  role: implementation
- key: mcoplib-router-drop-autograd
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/fused_router_drop.py#L161-L267
  locator: mcoplib/fused_router_drop.py
  role: implementation
- key: mcoplib-mhc-py-head
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/mhc.py#L1-L42
  locator: mcoplib/mhc.py
  role: implementation
- key: mcoplib-mhc-py-pre
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/mhc.py#L133-L341
  locator: mcoplib/mhc.py
  role: implementation
- key: mcoplib-mhc-py-post
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/mhc.py#L344-L420
  locator: mcoplib/mhc.py
  role: implementation
- key: mcoplib-mhc-pre-cu
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/mhc_pre_big_fuse.cu#L39-L80
  locator: op/mhc_pre_big_fuse.cu
  role: implementation
- key: mcoplib-mhc-pre-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/mhc_pre_big_fuse_kernel.cuh#L1-L60
  locator: op/mhc_pre_big_fuse_kernel.cuh
  role: implementation
- key: mcoplib-mhc-pre-syncwarp
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/mhc_pre_big_fuse_kernel.cuh#L430-L475
  locator: op/mhc_pre_big_fuse_kernel.cuh
  role: implementation
- key: mcoplib-mhc-post-cu
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/mhc_post_cuda.cu#L13-L47
  locator: op/mhc_post_cuda.cu
  role: implementation
- key: mcoplib-triton-mhc-guards
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_mhc.py#L24-L76
  locator: mcoplib/triton_sglang_mhc.py
  role: implementation
- key: mcoplib-triton-mhc-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_mhc.py#L1896-L1952
  locator: mcoplib/triton_sglang_mhc.py
  role: implementation
- key: mcoplib-tilelang-mhc-pre
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_mhc_pre.py#L15-L62
  locator: mcoplib/tilelang_mhc_pre.py
  role: implementation
- key: mcoplib-tilelang-mhc-pre-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_mhc_pre.py#L402-L474
  locator: mcoplib/tilelang_mhc_pre.py
  role: implementation
- key: mcoplib-tilelang-mhc-post
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_mhc_post.py#L11-L21
  locator: mcoplib/tilelang_mhc_post.py
  role: implementation
- key: mcoplib-tilelang-mhc-post-config
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_mhc_post.py#L130-L202
  locator: mcoplib/tilelang_mhc_post.py
  role: implementation
- key: mcoplib-cmake
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L491-L498
  locator: CMakeLists.txt
  role: supporting
aliases:
- sgl_fused_moe_kernel
- triton_moe_quant_group_gemm_combine
- group_gemm_combine C600-U
- persistent_masked_m_silu_mul_quant
- triton_sglang_moe_fused_gate libdevice add_rn
- FusedRouterDrop bitonic histogram
- mhc_pre_big_fuse
- Manifold-Constrained Hyper-Connections MACA
- mhc_post_cuda C500 ap104
- __syncwarp uint64_t -1 mhc
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: fused-moe-sgl-and-upgrade
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-fused-moe-head
  - mcoplib-sgl-moe-kernel
  - mcoplib-fused-moe-kernel
  - mcoplib-fused-moe-tail
  - mcoplib-sgl-moe-invoke
  - mcoplib-moe-extra-kernels
  note: sgl_invoke_fused_moe_kernel 对 grid=ceil(sorted_token_ids.shape[0]/BLOCK_M)*ceil(B.shape[1]/BLOCK_N)，按 use_int8_w8a16/int4_w4a16 && block_shape[1]>0 选 sgl_fused_moe_kernel_gptq_awq，否则 sgl_fused_moe_kernel（带 swap_ab/FUSE_ADD_TO_OUTPUT/MASK_OUTPUT/FUSE_SUM_ALL_REDUCE/LORA_PRESERVE_BASE/ROUTER_TOPK）。swap_ab 仅在 should_enable_swap_ab 且 use_fp8_w8a8 时开启，而该函数要求 _is_sm90_supported()（major>=9），MetaX 报告 capability 8.0 → 恒 False；a_use_tma/b_use_tma 默认 False（仅调用方显式传入才建 TensorDescriptor/TMA allocator）。fused_moe_kernel 的 MetaX 修改包括 UPGRADE（int64 pid/pid_z）、UPGRADE_A/B_OFFS、FAST_F32_TO_BF16（tl.bfloat16 时用 "rtne_no_nan" 一次转出）、SPLIT_K==1 直接 store 否则 atomic_add；moe_sum_reduce_triton 用 16 warps，fused_append_shared_experts 用 1 warp。
- id: quant-group-gemm-combine
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-moe-quant-combine-ref
  - mcoplib-moe-quant-combine
  - mcoplib-quant-reduce
  - mcoplib-silu-fp8-head
  - mcoplib-silu-fp8-kernel
  - mcoplib-silu-fp8-host
  note: group_gemm_combine 的 DEFAULT_CONFIG 为 BLOCK_M=128,BLOCK_N=256,BLOCK_K=128,num_warps=8,num_stages=2（注释：C600-U INT8 group-GEMM+combine，hidden=1536,new_hidden=4096,per-expert M~640 的最优配置）；kernel 直接以 [K,N] 读权重（避免循环内 tl.trans），int8×int8→int32 tl.dot，K 归约后乘 per_token_scale×router_weight×weight_scale，再 tl.atomic_add(..., sem="relaxed") 到 convergent_tokens 完成 combine；grid=(num_experts_per_rank, ceil(max_expert_tokens/128), ceil(new_hidden/256))。triton_quant_group_gemm_reduce_sum 在 sp_size 维外循环累加各 sp 的 int32 dot 结果（转 fp32 后乘 token_scale 与 weight_scale），支持 trans_w 两种权重布局与 GROUP_SIZE_M L2 swizzle。silu/swiglu FP8 量化固定 e4m3fn（±448）、group_size=128、UE8M0 时把 4 个 ue8m0 scale 打包为 int32（G/4），grid=(E*G,)、num_warps=1、num_stages=4；swiglu 版 Gate=min(SiLU(gate),limit)、Up=clip(up,-limit,limit)、result=Gate*Up，per-group absmax/eps=1e-10；注释说明 limit 以 1-element tensor 传入是为规避 MACA cucc persistent masked-m kernel 的 trailing-scalar ABI segfault（host 侧再转 float 传给 Triton）。
- id: moe-gate-router-drop
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-moe-gate-guards
  - mcoplib-moe-gate-reduce
  - mcoplib-moe-gate-router
  - mcoplib-router-drop-top
  - mcoplib-router-drop-autograd
  note: triton_sglang_moe_fused_gate 有 MACA/C600-U 兼容守卫（libdevice 可选、moe_route_radix 可选、is_arch_support_pdl 对 MACA 返回 False）；路由以 libdevice.add_rn 复现 Torch 2.10/MACA 3.8 的精确归约顺序，_selected_sum_config 把 routed∈[1,4096] 映射到 vector 1/2/4 与宽高<=512 的 reducer（并注明 ReduceConfigMaca::values_per_thread）；autotune 覆盖 BLOCK_M∈(1,2,4,8)×warps(1,2,4,8)×stages(1,2)；softmax 打分且输入非 fp32 时先 .float() 以避免 MACA fused BF16 softmax lowering 的私有内存分配；K3 radix 快路径存在但被 if False 禁用；use_pdl 恒 False、enable_fp_fusion=False；NaN 排名映射 -1e30（sqrtsoftplus_log1p 为 +inf）。fused_router_drop 用 bitonic argsort + tl.histogram/atomic_add(tokens_per_expert) 的 FusedRouterDrop autograd（fwd BLOCK_SIZE=32,num_warps=1；bwd BLOCK_SIZE=4），occupancy=NUM_REGS//(n_regs*WARP_SIZE*num_warps) 直接用设备属性 warpSize。
- id: mhc-pipeline-and-tiling
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-mhc-py-head
  - mcoplib-mhc-py-pre
  - mcoplib-mhc-py-post
  - mcoplib-mhc-pre-cu
  - mcoplib-mhc-pre-kernel
  - mcoplib-mhc-pre-syncwarp
  - mcoplib-mhc-post-cu
  - mcoplib-triton-mhc-guards
  - mcoplib-triton-mhc-dispatch
  - mcoplib-tilelang-mhc-pre
  - mcoplib-tilelang-mhc-pre-dispatch
  - mcoplib-tilelang-mhc-post
  - mcoplib-tilelang-mhc-post-config
  - mcoplib-cmake
  note: mHC（Manifold-Constrained Hyper-Connections）固定 HC_MULT=4；mcoplib/mcoplib/mhc.py 的 hidden=5120 路径为 DeepGEMM tf32_hc_prenorm_gemm → mcoplib.op.mhc_pre_big_fuse_out，mhc_post 直接 mcoplib.op.mhc_post_cuda；_select_num_splits 对非空一律返回 16（C500 测量 N=1/4/8 时 16 splits 把 steady DeepGEMM 从 ~0.199 ms 降到 ~0.053 ms，big-fuse reduction 变化 <0.001 ms）；packed int8 行字节 ((5120+4+511)//512)*512=5632 B（2816 half）。mcoplib/op/mhc_pre_big_fuse.cu 要求 n_splits∈{1,4,16}、sinkhorn_repeat=20，支持 delayed pre、fused RMSNorm 与 quant_mode 0/1/2。production mhc_pre_big_fuse_kernel 特化 mhc_mult=4、n_splits=16/64、hidden=4096|7168、HiddenBlock=1024、ResidualWarps 1|2、StaticTokens 0/6/12/18，睡眠用 __maca_bfloat16 与 __shfl_xor_sync(uint64_t(-1),...) 64-bit mask、__syncwarp(uint64_t(-1))；hidden=4096 用 __builtin_mxc_rcpf 快除（实测 +9.8..12.6% @N=24..64，+1% @N>=334），7168 保留精确除法（rcpf 在 N>=4096 慢 2.5-3.6%）。tilelang_mhc_pre 在 hidden∈{4096,7168}、mhc_mult=4、n_splits∈{16,64}、所有 eps=1e-6、post_mult=2.0、sinkhorn_repeat=20 且无 norm_weight 时改走 native mhc_pre_big_fuse_out，否则用 tilelang 128 线程/ token 内核（TL_PTXAS_REGISTER_USAGE_LEVEL=10、禁 warp specialization/vectorize256）。mhc_post_cuda 按 AP 数调参：ap_count==104 && hc==4 && h==5120 时 N<=8 保留 V4/T128、其余 V2/T256；ap_count==28/32 且 hidden∈{4096,7168} 时按 n 阈值选 V1/T256、V4/T64 或 V8/T256(T128 for 7168)；tilelang_mhc_post 另按 C600U_AP_COUNT=28 与 C600UL_AP_COUNT=32 维护两套 (threads,h_blk) 与 baseline 阈值（C600UL hidden4096 n<128 或 hidden7168 n<64 用 baseline）。
- id: sm90-gated-dead-paths
  kind: code
  section: 源码证据（固定 HEAD）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-fused-moe-head
  - mcoplib-sgl-moe-invoke
  - mcoplib-moe-gate-guards
  - mcoplib-moe-gate-router
  - mcoplib-triton-mhc-guards
  - mcoplib-cmake
  note: 真实 MACA 可达路径是 Triton MoE（含 GPTQ/AWQ block、int8 dot、quant-group combine/reduce）、FP8 量化、MACA 路由与 mHC（native+TileLang）。SM90/SM100 门控路径在 MetaX（capability 8.0）不可达：swap_ab（major>=9）、PDL（is_arch_support_pdl major>=9）、blackwell（major>=10）、TMA TensorDescriptor（需调用方显式 a_use_tma/b_use_tma）、moe_route_radix（if False 禁用）；CMake 只在 GLOBAL_ENABLE_BUILD_GPTQ_MARLIN 开关打开时编 mcoplib/op/sglang/csrc/gemm/marlin/gptq_marlin.cu（默认 OFF），mcoplib/op/mhc_pre_big_fuse.cu 与 mcoplib/op/mhc_post_cuda.cu 始终在 MCOPLIB_EXT_SRC 中。
---

# mcoplib 融合 MoE、INT8 quant-group GEMM 与 mHC

## 核心结论与范围

- 本卡覆盖 `mcoplib@39511c53` 的三组融合算子：① `mcoplib/mcoplib/triton_fused_moe.py`（vLLM/SGLang 融合 MoE 与 GPTQ/AWQ block）、`mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py`、`mcoplib/mcoplib/triton_quant_group_gemm_reduce_sum.py`、`mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py`、`mcoplib/mcoplib/triton_sglang_moe_fused_gate.py`、`mcoplib/mcoplib/fused_router_drop.py`（后五个均位于 `mcoplib/mcoplib/`）；② mHC（Manifold-Constrained Hyper-Connections）`mhc_pre`/`mhc_post` 的 Python 入口、native `mcoplib/op/mhc_pre_big_fuse*.{cu,cuh}` 与 `mcoplib/op/mhc_post_cuda.cu`、`mcoplib/mcoplib/tilelang_mhc_pre.py` / `mcoplib/mcoplib/tilelang_mhc_post.py` / `mcoplib/mcoplib/triton_sglang_mhc.py`。
- **可达性结论**：在 MetaX（compute capability 报告为 8.0）上，MoE/MoE-gate/FP8-quant/mHC 的 Triton/TileLang/native op 是真实编译并分派的路径；SM90/SM100 专属开关（`swap_ab`、PDL、TMA descriptor、Blackwell、radix route）在 `major>=9`/`major>=10` 判据下恒不成立或默认关闭。不要把 `mcoplib/mcoplib/triton_fused_moe.py` 里的 SM90 注释或 `mcoplib/mcoplib/triton_sglang_mhc.py` 的 Blackwell 守卫当作 MACA 行为。
- 与既有卡关系：硬件资源见 [c500](../../../metax/hardware/guides/c500.md) 与 [maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)；MoE 对齐/合并与 GDN 背景见 [maca-contraction-gemm-moe-sparse-pipelines](maca-contraction-gemm-moe-sparse-pipelines.md) 与 [maca-scan-prefix-and-linear-attention-pipelines](maca-scan-prefix-and-linear-attention-pipelines.md)；量化/激活 micro-trick 见 [maca-map-rope-activation-quant-tricks](maca-map-rope-activation-quant-tricks.md)；NV 门控死代码见 [nvidia-gated-dead-code-and-warp32-porting-traps](../runbooks/nvidia-gated-dead-code-and-warp32-porting-traps.md)。
- 范围边界：所有 launch 配置、SMEM/寄存器数字来自固定 HEAD 源码/注释；未在本卡重跑单测或 benchmark；C500/C550/C600U 的具体性能数字（0.199→0.053 ms、+9.8..12.6% 等）均为作者注释记录，不是本仓实测。

## 数学结构与 Shape-Regime 切换表

### 1) 融合 MoE（`mcoplib/mcoplib/triton_fused_moe.py`）：调用链与开关

| 维度/条件 | 行为 | 出处 |
|---|---|---|
| 主入口 `sgl_invoke_fused_moe_kernel(...)` | `grid=(ceil(sorted_token_ids.shape[0]/BLOCK_SIZE_M)*ceil(B.shape[1]/BLOCK_SIZE_N),)`；`K = B.shape[2] - padded_size`；`even_Ks = (K % BLOCK_SIZE_K == 0)` | `mcoplib/mcoplib/triton_fused_moe.py:1609-1618` |
| 量化块权重 `(use_int8_w8a16 || use_int4_w4a16) && block_shape[1] > 0` | 走 `sgl_fused_moe_kernel_gptq_awq`，传 `group_size=block_shape[1]`、`has_zp`、`use_int4_w4a16`、`use_int8_w8a16`、`even_Ks`、`filter_expert`；要求 `B_scale.ndim==3`、`B_zp` 为 None 或 3 维、`bias is None`、禁止 `fuse_sum_all_reduce` | `mcoplib/mcoplib/triton_fused_moe.py:1628-1676` |
| 其他（fp8/int8 w8a8/bf16/fp16） | 走 `sgl_fused_moe_kernel`；仅当调用方传 `a_use_tma`/`b_use_tma` 时才 `_set_triton_tma_allocator()` 并构造 `TensorDescriptor`；B 权重 descriptor 走 LRU 缓存 | `mcoplib/mcoplib/triton_fused_moe.py:1678-1748` |
| fp8 `swap_ab` | `swap_ab = use_fp8_w8a8 && should_enable_swap_ab(BLOCK_SIZE_M, BLOCK_SIZE_N)`；后者要求 `_is_sm90_supported()`（`get_device_capability` major>=9）且 `BLOCK_SIZE_M<64 && BLOCK_SIZE_N>=64`；MetaX 8.0 → False | `mcoplib/mcoplib/triton_fused_moe.py:28-65`、`mcoplib/mcoplib/triton_fused_moe.py:1535-1538` |
| 融合写回选项 | `c_sorted`、`fuse_sum_all_reduce`、`fuse_add_to_output`（需 `add_output_mask`）、`mask_output`、`lora_preserve_base`、`router_topk`；`fuse_sum_all_reduce` 与 `fuse_add_to_output` 互斥，后两者均与 `mask_output` 互斥且要求 `c_sorted=False` | `mcoplib/mcoplib/triton_fused_moe.py:1531-1558` |
| `fused_moe_kernel`（1270 行式旧入口；vLLM 风格） | MetaX 修改：`UPGRADE` 下 `pid/pid_z` 用 `tl.int64`；`UPGRADE_A_OFFS/B_OFFS` 控制 int64 偏移；最终 `FAST_F32_TO_BF16 && compute_type==tl.bfloat16` 时 `accumulator.to(compute_type, "rtne_no_nan")`；`SPLIT_K==1` 直接 `tl.store`，否则 `tl.atomic_add` | `mcoplib/mcoplib/triton_fused_moe.py:901-1010`、`mcoplib/mcoplib/triton_fused_moe.py:1187-1204` |
| 收尾 kernel | `moe_sum_reduce_triton`（`_moe_sum_reduce_kernel`，`num_warps=16`）；`fused_append_shared_experts`（`_fused_append_shared_experts_kernel`，`num_warps=1`） | `mcoplib/mcoplib/triton_fused_moe.py:1752-1907` |

### 2) INT8 quant-group GEMM+combine / reduce-sum

| 模块 | 数据流与配置 | 出处 |
|---|---|---|
| `group_gemm_combine` | `get_moe_tokens_info` 纯 Python 参考（round-robin expert 分配、按 rank 过滤、按 local expert 聚合 token/weight、返回 15 元组）；grid `(num_experts_per_rank, ceil(max_expert_tokens/BLOCK_M), ceil(new_hidden/BLOCK_N))`；权重以 `[K,N]` 直接读（无循环内转置），`acc += tl.dot(a, w, out_dtype=tl.int32)`，循环后 `acc_f = acc.to(f32) * (per_token_scale*router_weight)[:,None] * weight_scale[None,:]`，`tl.atomic_add(out_ptrs, acc_f, sem="relaxed", mask=...)` 写 `convergent_tokens` | `mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py:7-30`、`mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py:126-208` |
| 默认配置 | `DEFAULT_CONFIG = {BLOCK_SIZE_M: 128, BLOCK_SIZE_N: 256, BLOCK_SIZE_K: 128, num_warps: 8, num_stages: 2}`（注释：C600-U 最优，hidden=1536,new_hidden=4096,per-expert M~640） | `mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py:211-219` |
| `triton_quant_group_gemm_reduce_sum` | 2D grid 经 `GROUP_SIZE_M` L2 swizzle；外层 `for sp_idx in range(sp_size)`，每 sp 做 int8×int8→int32 `sp_acc += tl.dot(a,w,out_dtype=tl.int32)`，K 归约后 `sp_acc.to(f32)` 再乘 `token_scale*cur_weight_scale` 并累加进 fp32 `acc`；支持 `trans_w` 两种权重布局；最终 store 非零 mask 写回 | `mcoplib/mcoplib/triton_quant_group_gemm_reduce_sum.py:8-99` |

### 3) FP8 激活量化（`mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py`）

- 固定 `FP8_DTYPE = torch.float8_e4m3fn`，值域 `(-448, 448)`；`DeepGemmQuantScaleFMT`：`FLOAT32=0`、`FLOAT32_CEIL_UE8M0=1`、`UE8M0=2`；scale 形状 `(E,T,G)`，UE8M0 时 `(E,T,G/4)` 并以 int32 存 4 个 8-bit 幂指 scale（`mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py:23-73`）。
- `_silu_mul_fp8_quant_deep_gemm`：对每个 expert×group 的 token 循环，`y = SiLU(gate) * up`（gate/up 各取输入 `[..., :H]` 与 `[..., H:]` 的切片，具体由 kernel 读入拼装），`y_s = max(max|y|, eps) * (1/fp8_max)`，`y_q = clamp(y / y_s, fp8_min, fp8_max).to(fp8)`，可带 ceil_ue8m0 取整（`mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py:167-243`）。
- `_swiglustep_mul_fp8_quant_deep_gemm`：`Gate_act = min(SiLU(gate), limit)`（单侧 clamp）、`Up_act = clip(up, -limit, limit)`（对称 clamp）、`Result = Gate_act * Up_act`，再按 group_size=128 做 absmax FP8 量化（`mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py:76-165`）。
- 启动：`grid=(E*G,)`、`BLOCK=group_size=128`、`NUM_STAGES=4`、`num_warps=1`；`eps=1e-10`；要求 `y_s.dtype==torch.float32`（`mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py:244-369`）。`persistent_masked_m_swiglu_mul_quant` 的 docstring 说明 `limit` 用 1-element tensor 传入以规避 MACA cucc persistent masked-m kernel 的 trailing-scalar ABI segfault，host 再转 Python float 传 Triton（`mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py:371-468`）。

### 4) MoE 路由（`mcoplib/mcoplib/triton_sglang_moe_fused_gate.py` 与 `mcoplib/mcoplib/fused_router_drop.py`）

- `_SCORING_FUNC_MAP = {"sigmoid":0,"sqrtsoftplus":1,"softmax":2}`；`_router_triton_kernel` 逐行处理 `BLOCK_M` 行、`BLOCK_N=next_pow2(N)`、`BLOCK_K=next_pow2(topk)`，支持 bias/bias_alt、softcapping、group-limited topk、renormalize_eps、packed_out int32、num_token_non_padded；autotune `BLOCK_M∈(1,2,4,8) × num_warps(1,2,4,8) × num_stages(1,2)`（`mcoplib/mcoplib/triton_sglang_moe_fused_gate.py:52-56`、`:219-235`）。
- 数值契约（docstring）：精确归约顺序面向 Torch 2.10/MACA 3.8；要求 `triton.language.extra.libdevice`，缺失直接 RuntimeError；softmax 打分且非 fp32 时先 `scores.float()`（避免 MACA fused BF16 softmax lowering 的私有内存膨胀）；NaN 排名统一降到 `-1e30`（`sqrtsoftplus_log1p` 时专家 NaN→`+inf`）；`_selected_sum_config` 支持 routed∈[1,4096]、`rows*routed*4 < 2^31`，超过即 NotImplementedError（`mcoplib/mcoplib/triton_sglang_moe_fused_gate.py:64-98`、`:500-528`、`:625-628`）。
- `mcoplib/mcoplib/fused_router_drop.py`：bitonic `argsort` + `fwd_kernel_branch1_step1` 在 kernel 内做 topk softmax、`tl.histogram(ids, N_COLS)` 与 `tl.atomic_add(tokens_per_expert_ptr+cols, test_tensor)`；`FusedRouterDrop` autograd 前向 `BLOCK_SIZE=32`、`num_warps=1`、`occupancy = NUM_REGS // (n_regs * WARP_SIZE * num_warps)`（`WARP_SIZE` 来自设备属性 `warpSize`）做网格自适应；反向 `BLOCK_SIZE=4`（`mcoplib/mcoplib/fused_router_drop.py:9-14`、`:78-119`、`:161-260`）。

### 5) mHC（Manifold-Constrained Hyper-Connections）

- 固定常量（`mcoplib/mcoplib/mhc.py:22-27`）：`HC_MULT=4`、`HIDDEN_SIZE=5120`、`MIX_SIZE=4*(2+4)=24`、`HC_HIDDEN_SIZE=4*5120=20480`、`SUPPORTED_NUM_SPLITS=(1,4,16)`、`PACKED_INT8_ROW_ELEMENTS=((5120+4+511)//512)*256=2816`。
- 两条 pre 路径：
  1. **native（hidden=5120 生产路径）**：`mhc_pre` 调外部 DeepGEMM `tf32_hc_prenorm_gemm(residual_flat, fn, gemm_out_mul, gemm_out_sqrsum, n_splits)`，再调 `mcoplib_ops.mhc_pre_big_fuse_out(...)` 融合 RMSNorm、Sinkhorn 20 次迭代、4×4 混合矩阵与可选 int8 packed 输出（`mcoplib/mcoplib/mhc.py:133-341`）。`mcoplib/op/mhc_pre_big_fuse.cu:39-80`：`n_splits∈{1,4,16}`、`sinkhorn_repeat=20`、`kPackedRowBytes=((5120+4+511)//512)*512=5632 B`（2816 half）、`quant_mode` 0/1/2（bf16/int8 char/packed int8）、延迟 pre（`pre_mix_in/out`）、可选 `residual_out` 广播与 `aux_out`。
  2. **TileLang / 通用路径（hidden=4096|7168）**：`mcoplib/mcoplib/tilelang_mhc_pre.py:402-468` 仅当 `_default_op.mhc_pre_big_fuse_out` 存在、`norm_weight is None`、hidden∈{4096,7168}、`mhc_mult=4`、`n_splits∈{16,64}`、eps 全为 1e-6、`mhc_post_mult_value=2.0`、`sinkhorn_repeat=20` 时走 native op；否则 `mhc_pre_tilelang_optimized`（128 线程/token、`hidden_block_size=512`、`num_stages=1`、`sinkhorn_unroll_factor=19`、`rms_lanes=8`、`mix_lanes_per_value=4 if n_splits==64 else 2`、`residual_use_shared=not(32<=num_tokens<=280)`）。`PASS_CONFIGS` 禁用 warp specialization、设 `TL_PTXAS_REGISTER_USAGE_LEVEL: 10`、禁用 256-bit 向量化（`mcoplib/mcoplib/tilelang_mhc_pre.py:15-19`）。
- post 路径：`mcoplib/mcoplib/mhc.py:344-420` 对 `[N,4,5120]` 直调 `mcoplib_ops.mhc_post_cuda`，其他外维展平再还原。`mcoplib/op/mhc_post_cuda.cu:13-47` 的 `select_mhc_post_config`：默认 `V4/T128`；`ap_count==104 && hc==4 && h==5120` 时 `n>8` 改 `V2/T256`（N<=8 保 V4/T128）；`ap_count==28||32 && hc==4 && h∈{4096,7168}` 默认 `V1/T256`，`enough_tokens`（h4096 n>4 / h7168 n>2）后 `n<64 || (h==4096 && n<128)` → `V4/T64`，否则 `V8/T256`(h4096) 或 `V8/T128`(h7168)。TileLang 版 `mcoplib/mcoplib/tilelang_mhc_post.py:130-202` 按 `multi_processor_count` 分 `C600U_AP_COUNT=28` / `C600UL_AP_COUNT=32` 及 baseline 阈值。
- 调度入口：`mcoplib/mcoplib/triton_sglang_mhc.py:1896-1952` 的 `_mhc_pre_dispatch` 在 `envs.SGLANG_OPT_USE_TILELANG_MHC_PRE` 关闭时走纯 torch `_mhc_pre_torch`，否则调 `mhc_pre`（可能再进 tilelang/DeepGEMM）；`_mhc_post_dispatch` 在 `SGLANG_OPT_USE_TILELANG_MHC_POST` 关闭时走 `_mhc_post_torch`，否则 `mhc_post`。导入期用 lazy TileLang proxy 避免加载 native CUDA stubs（`:77-130`）。

## 硬件约束方程与单轮迭代时序

### 1) fused MoE 的 SMEM / grid 与写回时序

- `sgl_fused_moe_kernel` 每个 program 计算一个 `[BLOCK_SIZE_M, BLOCK_SIZE_N]` 输出块；`pid` 用 `GROUP_SIZE_M` 分组映射到 `pid_m/pid_n` 来提高 B 权重复用（`mcoplib/mcoplib/triton_fused_moe.py:405-413` 区域）；B 指针按 `expert_ids[pid_m]` 选 expert 后按 `stride_be/bk/bn` 推进；`sorted_token_ids` 已由 MoE align/permute 预处理为按 expert 排序并填充到 `BLOCK_SIZE_M` 整数倍。
- `fused_moe_kernel`（旧式）尾部（`mcoplib/mcoplib/triton_fused_moe.py:1150-1204`）：
```
acc = Σ_k dot(a_tile, b_tile)            // int8/fp8/bf16 混合精度路径
if use_int8_w8a16: acc *= b_scale
elif (use_fp8_w8a8 or use_int8_w8a8) and not (group_k>0 and group_n>0): acc *= a_scale * b_scale
if HAS_BIAS: acc += bias[None,:]
if MUL_ROUTED_WEIGHT: acc *= topk_weights[offs_token][:,None]   // fp32 下乘，防精度损失
if FAST_F32_TO_BF16 and compute_type==bf16: acc = acc.to(bf16,"rtne_no_nan")
else: acc = acc.to(compute_type)
if SPLIT_K==1: tl.store(c_ptrs, acc, mask=c_mask)
else: tl.atomic_add(c_ptrs, acc, mask=c_mask)
```
- **资源估算**：`BLOCK_SIZE_M×BLOCK_SIZE_N` fp32 accumulator 按 `num_warps=8`=256 线程分摊，128×256 → 每线程约 128 个 fp32 寄存器（待编译器报告确认）；`group_gemm_combine` 的 `BLOCK_K=128` 使每次 `tl.dot` 为 `128×128 × 128×256` int8→int32。
- **combine 的竞态语义**：不同 expert 块可能写同一 `token_id` 的不同 N 列（或同列不同 expert 的部分和），故用 `tl.atomic_add(..., sem="relaxed")`；`acc_f` 先乘 `per_token_scale*router_weight*weight_scale` 再原子加，每个 expert 贡献在原子前已缩放、加法顺序不确定；`convergent_tokens` 需调用方预先清零（本 kernel 不做清零，属调用契约/待确认项）。

### 2) FP8 量化单轮时序

```
grid = (E*G,) ; program e=pid//G, g=pid%G
cnt = tokens_per_expert[e]
for t in 0..cnt-1 (persistent loop):
  load gate = input[e,t, g*G .. g*G+G-1], up = input[e,t, H+g*G ..]
  y = SiLU(gate) * up            (或 swiglu: min(SiLU(gate),limit)*clip(up,-limit,limit))
  absmax = max|y| (masked cols<H)
  y_s = max(absmax, 1e-10) / 448.0
  y_q = clamp(y / y_s, -448, 448).to(float8_e4m3fn)
  store y_q[e,t, g*G+cols]; store y_s[e,t,g] (或 UE8M0 打包路径)
```
- 每 program 处理 `BLOCK=group_size=128`、`num_warps=1`、`NUM_STAGES=4`；grid `E*G` 对每 expert 的 group 并行，token 维在 kernel 内串行（persistent masked-m）。`y_s` 的 stride 为 `(T*G,1,T)`（`scales_shape_stride_dtype`），按 group 连续、token 跨步，便于下游 grouped GEMM 按 group 读 scale（`mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py:59-73`）。
- **MACA cucc ABI 规避**：`persistent_masked_m_swiglu_mul_quant` 若把 `limit` 作为 Python 标量直接传给 persistent CUDA kernel 会触发 trailing-scalar ABI segfault；本 Triton 实现虽改为 1-element tensor 接口，但 host 内仍 `float(limit.detach().cpu().float().item())` 后作为 constexpr/scalar 传给 Triton（Triton 的标量 lower 方式与原始 CUDA kernel 不同，注释确认无此问题）。

### 3) MoE gate 归约与 fused_router_drop

- `_selected_sum_config(rows, routed)`：`vector = 1` 若 routed<=128，否则 4（routed%4==0）或 2（routed%2==0）或 1；按 `dim0=routed//vector` 取 `p=min(pow2,512)`、`q=min(pow2(rows),512)`、`initial_width=min(p,16 if routed<=256 else 64)`、`height=min(q,512//initial_width)`、`width=min(p,512//height)`；routed>4 时 `values_per_thread=ceil(routed/width)`，若 `>=16*height` 或 `>=256` 直接 NotImplementedError。`_torch_small_selected_sum` 对 routed<2/<4 分别折叠；`_torch_selected_sum` 交替用 `libdevice.add_rn` 做归约以匹配 Torch 顺序（`mcoplib/mcoplib/triton_sglang_moe_fused_gate.py:64-195`）。
- `fused_router_drop` 的 fwd kernel：每 program 处理 `NUM_ROWS_PER_BLOCK = 32//n_cols` 行（`n_cols` 须为 2 的幂），`tl.histogram` 统计 N_COLS 桶并一次 atomicAdd 到 `tokens_per_expert`；`occupancy` 用 `NUM_REGS` 除以 `n_regs*WARP_SIZE*num_warps` 反推并发 program 数（`mcoplib/mcoplib/fused_router_drop.py:170-199`）。MACA wave=64 下 `WARP_SIZE=64`，与 CUDA 32 的 occupancy 口径不同，这是该文件直接读设备属性的原因。

### 4) mHC pre/post 的 SMEM/线程与 Sinkhorn 时序

- **native pre（`mcoplib/op/mhc_pre_big_fuse_kernel.cuh`）**：production 特化 `mhc_mult=4, n_splits∈{16,64}, hidden∈{4096,7168}, HiddenBlock=1024, ResidualWarps∈{1,2}, StaticTokens∈{0,6,12,18}`（`:5-60`）；`__launch_bounds__(64*(1+ResidualWarps),1)` → 128/192 线程（2/3 waves）。Sinkhorn 4×4 的 `mhc_row_max4/row_sum4/col_sum4` 用 `__shfl_xor_sync(uint64_t(-1),...,2/1)` 与 `(...,8/4)`，控制 warp 用 `__syncwarp(uint64_t(-1))`（`:9-22`、`:451,:460`）——64-bit mask 覆盖 64-lane wave，普通 `__syncwarp()` 默认 32-bit 掩码会漏 lanes 32–63。`mhc_sinkhorn_div<FastDivide,Hidden>`：`FastDivide` 用 `__fdividef`；`Hidden==4096` 用 `__builtin_mxc_rcpf`（实测 N=24..64 +9.8..12.6%），`Hidden==7168` 保留精确除（rcpf 在 N>=4096 慢 2.5–3.6%）（`:24-39`）。
- **TileLang pre（`mcoplib/mcoplib/tilelang_mhc_pre.py`）**：`T.Kernel(num_tokens, threads=128)`，每 token 一 block；`rms_lanes=8` 先累加 `gemm_out_sqrsum` 再 `T.sync_threads()`，线程 0 写 `rms_shared[0]=rsqrt(rms/(4*5120)+rms_eps)`；mix 按 `mix_lanes_per_value`（2/4）分摊 24 个值；Sinkhorn 在 `T.serial(sinkhorn_repeat-1)` 逐次行列归一（`:45-120` 起）。`residual_use_shared=not(32<=num_tokens<=280)` 切换 residual 是否经 SMEM 暂存（`:453-455`）。
- **post**：`mhc_post` 计算 `out[n,o,:] = c[n,o]*x[n,:] + Σ_{i=0..3} a[n,i,o]*b[n,i,:]`（`mcoplib/op/mhc_post_cuda.cu:54-79` 的 `mhc_post_vector4`：先算 `acc[o][v] = c[o]*d[v]`，再对 i=0..3 做 `fmaf(a[n,i,o], b[n,i,v], acc)`，以 `Bf16Pack<V>` 对齐读写）；`V` 由 AP 数/token 数选择，`h` 方向 grid 为 `(blockIdx.y*THREADS+threadIdx.x)*V`。
- **mHC 调度与 AP 差异**：native post 用 `torch.cuda.get_device_properties(device_index).multi_processor_count` 作 `ap_count`（C500 实测 104；C600U 28 / C600UL 32 来自 TileLang 常量），故同一份代码在 C500 与 C600 系走不同向量宽度/线程数；`mcoplib/mcoplib/mhc.py` 的 `_select_num_splits` 对 C500 的 N=1/4/8 选 16 splits（DeepGEMM 0.199ms→0.053ms），说明低 token 时瓶颈在 split-K 并行度而非 big-fuse 归约。

## Trick 五问速记

| Trick | 省什么 | 代价/前提 | 适用与反例 |
|---|---|---|---|
| `group_gemm_combine` 按 `[K,N]` 读权重 + int8×int8→int32 dot + 后乘 scales | 免循环内 `tl.trans`；int8 路径 bit-exact 累加；scale 只乘一次 | 权重须 `[N,K]`；输出需 `atomic_add` combine；`DEFAULT_CONFIG` 仅针对 C600-U hidden=1536/new_hidden=4096/M~640 | 适用于 C600-U INT8 分组 GEMM；其他 hidden/M 或 C500 需重调 BLOCK/warps；`convergent_tokens` 需预清零 |
| FP8 e4m3 group-128 量化 + UE8M0 pack（`num_warps=1,NUM_STAGES=4`） | 单 warp 每 group 低资源占用；UE8M0 把 4 个 scale 压成 int32 降带宽；`limit` tensor 规避 MACA cucc ABI | 仅 `group_size==128`、H%8==0、`y_s` 必须 fp32；`BLOCK=128` 在 64-lane wave 上需依赖 Triton 每线程多元素 | 适用于 MoE 激活量化；其他 group size / non-e4m3 不支持；不要把 UE8M0 当任意 fp32 scale |
| MACA 精确路由：`libdevice.add_rn` + fp32 softmax lowering + `-1e30` NaN | 复现 Torch 2.10/MACA 3.8 归约顺序；避免 fused BF16 softmax 的私有内存膨胀；NaN 一致排名 | 强依赖 libdevice 存在；routed>4096 或 `values_per_thread` 超限直接 NotImplementedError；radix 快路径被禁用 | 适用于 MACA 路由对比/一致性测试；Torch/backend 版本变化须重新验证（docstring 明说） |
| mHC hidden=5120：DeepGEMM 16 splits + native `mhc_pre_big_fuse_out` | 低 token 时拉满 split-K 并行（0.199→0.053 ms）；big-fuse 融合 RMSNorm+Sinkhorn+quant 省多 kernel 往返 | 固定 HC=4/hidden=5120/n_splits∈{1,4,16}/sinkhorn_repeat=20；依赖 DeepGEMM `tf32_hc_prenorm_gemm`；packed 行 5632 B 对齐 | 仅 hidden=5120 生产路径；hidden=4096/7168 走 TileLang/native 另一分支（n_splits∈{16,64}、post_mult=2.0 等） |
| 64-bit shuffle/sync 掩码（`UINT64_MAX`/`uint64_t(-1)`）与 AP 感知 post 配置 | 64-lane wave 上正确同步控制 warp、完成 4×4 Sinkhorn 归约；AP（104/32/28）匹配 V/threads | 普通 `__syncwarp()` 或 32-bit mask 漏 lanes 32–63；AP 表硬编码 28/32/104 | 适用于 native mHC 与 C500/C600 系 post；未知 AP 走默认 V4/T128 或 baseline |

## 源码证据（固定 HEAD）

| 仓库 @ SHA | 文件与行号 | 证明内容 |
|---|---|---|
| mcoplib `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_fused_moe.py:24-65` | `_is_sm90_supported` major>=9；`should_enable_swap_ab` SM90 门控 |
| 同上 | `mcoplib/mcoplib/triton_fused_moe.py:901-1010` | `fused_moe_kernel` 的 MetaX `UPGRADE`（int64 pid）与参数 |
| 同上 | `mcoplib/mcoplib/triton_fused_moe.py:1496-1748` | `sgl_invoke_fused_moe_kernel`：grid、GPTQ/AWQ 分支、TMA 分支、swap_ab 与断言 |
| 同上 | `mcoplib/mcoplib/triton_fused_moe.py:1752-1907` | `_moe_sum_reduce_kernel`（16 warps）与 `fused_append_shared_experts`（1 warp） |
| 同上 | `mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py:7-30` | `get_moe_tokens_info` 纯 Python 参考与 15 元组语义 |
| 同上 | `mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py:126-267` | `_group_gemm_combine_kernel`、DEFAULT_CONFIG（128/256/128/w8/s2）、launch grid |
| 同上 | `mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py:23-74` | e4m3fn ±448、scale fmt/UE8M0 打包 stride |
| 同上 | `mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py:76-243` | swiglu/silu FP8 量化公式、limit clamp、per-group absmax |
| 同上 | `mcoplib/mcoplib/triton_sglang_moe_fused_gate.py:64-235` | `_selected_sum_config`、libdevice.add_rn 归约、autotune 网格 |
| 同上 | `mcoplib/mcoplib/triton_sglang_moe_fused_gate.py:500-714` | 路由契约（Torch 2.10/MACA 3.8）、fp32 softmax、NaN 规则、radix `if False`、enable_fp_fusion=False |
| 同上 | `mcoplib/mcoplib/fused_router_drop.py:9-119` | 设备属性 warpSize/regs、bitonic argsort、histogram+atomic kernel |
| 同上 | `mcoplib/mcoplib/mhc.py:1-42` | HC_MULT/HIDDEN/MIX/PACKED 常量、`_select_num_splits` 16 splits 与 0.199→0.053ms 注释 |
| 同上 | `mcoplib/mcoplib/mhc.py:133-341` | `mhc_pre`：DeepGEMM tf32_hc_prenorm_gemm + mhc_pre_big_fuse_out、sinkhorn_repeat=20、quant 模式 |
| 同上 | `mcoplib/op/mhc_pre_big_fuse_kernel.cuh:1-60` | production 特化 hidden 4096/7168、Split 16/64、HiddenBlock 1024 |
| 同上 | `mcoplib/op/mhc_pre_big_fuse_kernel.cuh:430-475` | `__syncwarp(uint64_t(-1))` 64-bit 掩码、控制 warp 归约 |
| 同上 | `mcoplib/op/mhc_post_cuda.cu:13-47` | C500 ap104 与 C600 ap28/32 的 V/threads 选择表 |
| 同上 | `mcoplib/mcoplib/triton_sglang_mhc.py:1896-1952` | `_mhc_pre_dispatch`/`_mhc_post_dispatch` 的 TileLang env 开关与 torch 回落 |
| 同上 | `mcoplib/mcoplib/tilelang_mhc_pre.py:15-62` | PASS_CONFIGS（禁 warp spec/vec256、reg level 10）、tilelang 内核参数 |
| 同上 | `mcoplib/mcoplib/tilelang_mhc_pre.py:402-474` | native vs tilelang 选择谓词与 residual_use_shared 区间 |
| 同上 | `mcoplib/mcoplib/tilelang_mhc_post.py:11-21` | C600U_AP_COUNT=28、C600UL_AP_COUNT=32、PASS_CONFIGS |
| 同上 | `mcoplib/CMakeLists.txt:491-498` | mcoplib/op/mhc_pre_big_fuse.cu 与 mcoplib/op/mhc_post_cuda.cu 始终入编；mcoplib/op/sglang/csrc/gemm/marlin/gptq_marlin.cu 仅开关开启时 |

## 未决问题与验证边界

- 所有性能/比率数字（C500 0.199→0.053 ms、hidden=4096 rcpf +9.8..12.6%、7168 慢 2.5–3.6%、group_gemm_combine DEFAULT_CONFIG）均来自作者注释/单测配置，未复测；C550/C600U AP/wave 未实测。
- `group_gemm_combine` 的 `convergent_tokens` 清零、`per_token_scale` 与 `experts_scale` 的来源与 `get_moe_tokens_info` 的 round-robin 调度是测试/参考契约；未验证真实 EP 通信后 token 重排与 `scatter_token_id` 的对齐。
- `mcoplib/mcoplib/triton_fused_moe.py` 的 `sgl_invoke_fused_moe_kernel` 对 fp8/int8 block-wise 激活量化代码块被整段注释掉，调用方须先在外部做 A/A_scale 量化；TMA descriptor 仅在显式传 `a_use_tma/b_use_tma=True` 时启用，MACA 上未验证 `TensorDescriptor` 可用性。
- `triton_sglang_moe_fused_gate` 要求 `triton.language.extra.libdevice` 存在；若 mcTriton 版本缺该模块会直接 RuntimeError，而不是回退。其“Torch 2.10/MACA 3.8 精确顺序”只在注释声明，换 torch/backend 版本需重跑一致性。
- `mcoplib/mcoplib/triton_sglang_mhc.py` 导入时依赖 sglang 运行时模块（pynccl_allocator/parallel_state/environ/dsa utils），独立使用 `tilelang_mhc_*` 或 `mcoplib/mcoplib/mhc.py` 更少耦合；`mhc_pre` 需外部 DeepGEMM 的 `tf32_hc_prenorm_gemm`，缺失直接 RuntimeError 而非回退。
- mHC 的 `sinkhorn_repeat` 在 native hidden=5120 与 production kernel 中被强制为 20（变量校验），TileLang 版支持传入但测试仅覆盖 20；`mhc_post` 的 AP 表只覆盖 104/28/32，新 SKU 落在通用 `V4/T128` 或 baseline，未验证性能。
