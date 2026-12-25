---
type: Guide
title: 'vLLM-metax csrc 非 KV 算子族：Attention、Mamba、MoE、cooperative_topk、Router GEMM 与 Activation 的 MACA 编译审计'
description: '固定源码 vLLM-metax@2b99eff7 的 csrc/libtorch_stable 非 KV-cache 算子审计：CMake 两个目标（_C_stable_libtorch 与 _moe_C_stable_libtorch）真实编译清单与 USE_MACA 开关；attention_kernels.cuh 为未被任何 TU include 的孤儿头（WARP_SIZE=32 逻辑口径）、merge_attn_states 的 128-bit pack 与 -inf LSE 保护、CUTLASS MLA 入口在 MACA 恒抛 NotImplemented；selective_scan_fwd 的分块 float2 扫描与 (64/128)×(4/8/16) 启动表、MAX_DSTATE=256 与 APC chunk 语义；topk_softmax/topk_softplus_sqrt/grouped_topk 的 WARP_SIZE=32 断言、PDL 守卫差异、redux.sync 在 MACA 回退 cg::reduce 与 half 比较转 float；moe_align_block_size 小批阈值、CUB radix 排序与 mctlass 头映射、moe_wna16 的 __CUDA_ARCH__<800 守卫与 Marlin 绑定排除；cooperative_topk 在 MACA 退化为 top_k_per_row_decode；fp32_router_gemm 的 SM90+ 门控、B300 调参路径在 MACA 全部失效与 32-lane shfl 假设；minimax_reduce_rms 的 Lamport 工作区、activation 的 SITU/分组 FP8 常量与 132-SM 硬编码、ngram_embedding 的哈希索引；status draft，未编译、未上机。'
tags:
- task.lookup
- task.migration
- task.validation
- topic.operators
- topic.architecture
- topic.compilation
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: vllm-cmake
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/CMakeLists.txt#L27-L38
  locator: CMakeLists.txt
  role: constraint
- key: vllm-cmake-stable-src
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/CMakeLists.txt#L210-L249
  locator: CMakeLists.txt
  role: constraint
- key: vllm-cmake-moe-src
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/CMakeLists.txt#L595-L672
  locator: CMakeLists.txt
  role: constraint
- key: vllm-cmake-router
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/CMakeLists.txt#L326-L341
  locator: CMakeLists.txt
  role: constraint
- key: vllm-cmake-mla-commented
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/CMakeLists.txt#L450-L470
  locator: CMakeLists.txt
  role: constraint
- key: vllm-attn-kernels
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/attention/attention_kernels.cuh#L78-L163
  locator: csrc/libtorch_stable/attention/attention_kernels.cuh
  role: implementation
- key: vllm-attn-utils
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/attention/attention_utils.cuh#L29-L55
  locator: csrc/libtorch_stable/attention/attention_utils.cuh
  role: header
- key: vllm-merge-states
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/attention/merge_attn_states.cu#L14-L200
  locator: csrc/libtorch_stable/attention/merge_attn_states.cu
  role: implementation
- key: vllm-merge-launcher
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/attention/merge_attn_states.cu#L204-L361
  locator: csrc/libtorch_stable/attention/merge_attn_states.cu
  role: implementation
- key: vllm-mla-entry
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/attention/mla/cutlass_mla_entry.cu#L17-L38
  locator: csrc/libtorch_stable/attention/mla/cutlass_mla_entry.cu
  role: implementation
- key: vllm-mla-kernels
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/attention/mla/cutlass_mla_kernels.cu#L35-L62
  locator: csrc/libtorch_stable/attention/mla/cutlass_mla_kernels.cu
  role: implementation
- key: vllm-scan-header
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/mamba/selective_scan.h#L20-L214
  locator: csrc/libtorch_stable/mamba/selective_scan.h
  role: header
- key: vllm-scan-fwd
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/mamba/selective_scan_fwd.cu#L19-L66
  locator: csrc/libtorch_stable/mamba/selective_scan_fwd.cu
  role: implementation
- key: vllm-scan-launch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/mamba/selective_scan_fwd.cu#L393-L438
  locator: csrc/libtorch_stable/mamba/selective_scan_fwd.cu
  role: implementation
- key: vllm-scan-entry
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/mamba/selective_scan_fwd.cu#L632-L806
  locator: csrc/libtorch_stable/mamba/selective_scan_fwd.cu
  role: implementation
- key: vllm-topk-softmax
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/topk_softmax_kernels.cu#L275-L345
  locator: csrc/libtorch_stable/moe/topk_softmax_kernels.cu
  role: implementation
- key: vllm-topk-softmax-dispatch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/topk_softmax_kernels.cu#L604-L782
  locator: csrc/libtorch_stable/moe/topk_softmax_kernels.cu
  role: implementation
- key: vllm-topk-funcs
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/moeTopKFuncs.cuh#L37-L113
  locator: csrc/libtorch_stable/moe/moeTopKFuncs.cuh
  role: header
- key: vllm-topk-softplus
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/topk_softplus_sqrt_kernels.cu#L74-L227
  locator: csrc/libtorch_stable/moe/topk_softplus_sqrt_kernels.cu
  role: implementation
- key: vllm-topk-softplus-launch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/topk_softplus_sqrt_kernels.cu#L660-L770
  locator: csrc/libtorch_stable/moe/topk_softplus_sqrt_kernels.cu
  role: implementation
- key: vllm-grouped-topk
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/grouped_topk_kernels.cu#L504-L661
  locator: csrc/libtorch_stable/moe/grouped_topk_kernels.cu
  role: implementation
- key: vllm-grouped-topk-dispatch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/grouped_topk_kernels.cu#L1309-L1418
  locator: csrc/libtorch_stable/moe/grouped_topk_kernels.cu
  role: implementation
- key: vllm-moe-align
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/moe_align_sum_kernels.cu#L673-L787
  locator: csrc/libtorch_stable/moe/moe_align_sum_kernels.cu
  role: implementation
- key: vllm-moe-permute-op
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/moe_permute_unpermute_op.cu#L15-L18
  locator: csrc/libtorch_stable/moe/moe_permute_unpermute_op.cu
  role: implementation
- key: vllm-moe-permute-hdr
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.h#L11-L17
  locator: csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.h
  role: header
- key: vllm-moe-wna16
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/moe_wna16.cu#L16-L36
  locator: csrc/libtorch_stable/moe/moe_wna16.cu
  role: implementation
- key: vllm-moe-bindings
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/torch_bindings.cpp#L6-L118
  locator: csrc/libtorch_stable/moe/torch_bindings.cpp
  role: implementation
- key: vllm-coop-topk-cu
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cooperative_topk.cu#L107-L166
  locator: csrc/libtorch_stable/cooperative_topk.cu
  role: implementation
- key: vllm-coop-topk-cuh
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cooperative_topk.cuh#L79-L120
  locator: csrc/libtorch_stable/cooperative_topk.cuh
  role: header
- key: vllm-router-gemm
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/fp32_router_gemm.cu#L89-L175
  locator: csrc/libtorch_stable/fp32_router_gemm.cu
  role: implementation
- key: vllm-router-launch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/fp32_router_gemm.cu#L181-L346
  locator: csrc/libtorch_stable/fp32_router_gemm.cu
  role: implementation
- key: vllm-router-entry
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/fp32_router_gemm_entry.cu#L101-L175
  locator: csrc/libtorch_stable/fp32_router_gemm_entry.cu
  role: implementation
- key: vllm-minimax-rms
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/minimax_reduce_rms_kernel.cu#L236-L318
  locator: csrc/libtorch_stable/minimax_reduce_rms_kernel.cu
  role: implementation
- key: vllm-minimax-launch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/minimax_reduce_rms_kernel.cu#L641-L769
  locator: csrc/libtorch_stable/minimax_reduce_rms_kernel.cu
  role: implementation
- key: vllm-activation
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/activation_kernels.cu#L485-L560
  locator: csrc/libtorch_stable/activation_kernels.cu
  role: implementation
- key: vllm-activation-quant
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/activation_kernels.cu#L1170-L1274
  locator: csrc/libtorch_stable/activation_kernels.cu
  role: implementation
- key: vllm-ngram
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/ngram_embedding_kernels.cu#L19-L96
  locator: csrc/libtorch_stable/ngram_embedding_kernels.cu
  role: implementation
- key: vllm-cuda-compat
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/core/cuda_compat.h#L36-L38
  locator: csrc/core/cuda_compat.h
  role: header
- key: vllm-fp8-metax
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh#L16-L41
  locator: csrc/quantization/w8a8/fp8/metax/quant_utils.cuh
  role: header
aliases:
- vLLM-metax csrc 非 KV 算子族
- merge_attn_states pack_size 128bit
- PagedAttention v1 v2 block sparse
- selective_scan_fwd 分块扫描
- topkGating WARP_SIZE 32 断言
- grouped_topk_fused_kernel 两段式
- cooperative_topk top_k_per_row_decode 回退
- fp32_router_gemm B300 几何失效
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: cmake-build-audit
  kind: declaration
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-cmake
  - vllm-cmake-stable-src
  - vllm-cmake-moe-src
  - vllm-cmake-router
  - vllm-cmake-mla-commented
  locator: CMakeLists.txt#L210-L249
  note: 'CMake 默认 option(USE_MACA ON) 并 add_compile_definitions(USE_MACA)；_C_stable_libtorch 固定编译 merge_attn_states.cu、mamba/selective_scan_fwd.cu、activation_kernels.cu、ngram_embedding_kernels.cu、minimax_reduce_rms_kernel.cu 等；USE_MACA 下额外加入 cooperative_topk.cu 与 cuda_view_compat.cpp；fp32_router_gemm 由 USE_MACA 强制编入；_moe_C_stable_libtorch 编译 moe_align_sum/topk_softmax/topk_softplus_sqrt/grouped_topk/moe_wna16/permute 内核；attention/attention_kernels.cuh 不在任何源列表且全仓无 include。'
- id: attention-merge-mla
  kind: code
  section: Attention：PagedAttention 头文件、merge_attn_states 与 MLA 边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-attn-kernels
  - vllm-attn-utils
  - vllm-merge-states
  - vllm-merge-launcher
  - vllm-mla-entry
  - vllm-mla-kernels
  locator: csrc/libtorch_stable/attention/merge_attn_states.cu#L14-L200
  note: 'attention_kernels.cuh 是孤儿头（含 paged_attention_kernel v1/v2/block-sparse/FP8 KV，但仅以 WARP_SIZE=32 逻辑口径书写）；merge_attn_states.cu 真实编入，pack_size=16/sizeof(scalar_t)，NUM_THREADS=128，处理 prefix_num_tokens 分段、-inf LSE 保护与 FP8 输出；cutlass_mla_entry.cu 在未定义 ENABLE_CUTLASS_MLA 时恒抛 No compiled cutlass MLA，CMake 中 CUTLASS MLA 段被注释并打印 Use MACA, Skip CUTLASS MLA。'
- id: mamba-selective-scan
  kind: code
  section: Mamba：selective_scan_fwd 的分块扫描与启动表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-scan-header
  - vllm-scan-fwd
  - vllm-scan-launch
  - vllm-scan-entry
  locator: csrc/libtorch_stable/mamba/selective_scan_fwd.cu#L393-L438
  note: 'selective_scan_fwd 用 cub BlockLoad/BlockScan/BlockStore(WARP_SCANS) 与 float2 结合律扫描；kNRows=1，kIsVariableB/C 固定 true，kIsEvenLen=seqlen%(kNThreads*kNItems)==0；启动表：cache_enabled&&block_size==1024→<64,16>，否则 seqlen<=256/512/1024→<64,4>/<64,8>/<64,16>，>1024→<128,16>；MAX_DSTATE=256，kMinBlocks=5(64线程)/3(128线程)，动态 shared 超 48KiB 时 cudaFuncSetAttribute。'
- id: moe-routing-align-permute
  kind: code
  section: MoE：topk/grouped_topk 路由、align、permute 与 WNA16
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-topk-softmax
  - vllm-topk-softmax-dispatch
  - vllm-topk-funcs
  - vllm-topk-softplus
  - vllm-topk-softplus-launch
  - vllm-grouped-topk
  - vllm-grouped-topk-dispatch
  - vllm-moe-align
  - vllm-moe-permute-op
  - vllm-moe-permute-hdr
  - vllm-moe-wna16
  - vllm-moe-bindings
  - vllm-cuda-compat
  locator: csrc/libtorch_stable/moe/topk_softmax_kernels.cu#L604-L680
  note: 'WARP_SIZE 在 csrc/core/cuda_compat.h 固定为 32；topk_softmax 的 LAUNCH_TOPK 静态断言 WARP_SIZE==32，仅对 1..576 的特定 E 集合走融合 topkGating，其余（非 2 的幂或 >256 需 workspace）回退 moeSoftmax/moeSigmoid+moeTopK<256>；grouped_topk 在 MACA 关闭 redux.sync 快路径改用 cg::reduce，half/bf16 比较转 float；moe_align_block_size 的 padded_num_experts<1024 硬约束与小批模式阈值 numel<1024 && E<=64；permute 核以 USE_MACA || CUDA>=12000 开启并把 cutlass 映射到 mctlass；moe_wna16_marlin_gemm 绑定在 #ifndef USE_MACA 中排除。'
- id: coop-router-minimax-act-ngram
  kind: code
  section: cooperative_topk、FP32 Router GEMM、MiniMax RMS、Activation 与 N-gram
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-coop-topk-cu
  - vllm-coop-topk-cuh
  - vllm-router-gemm
  - vllm-router-launch
  - vllm-router-entry
  - vllm-minimax-rms
  - vllm-minimax-launch
  - vllm-activation
  - vllm-activation-quant
  - vllm-ngram
  - vllm-fp8-metax
  locator: csrc/libtorch_stable/cooperative_topk.cu#L107-L166
  note: 'cooperative_topk 的 cluster/TMA 核仅在 !USE_ROCM && !USE_MACA 编译；MACA 分支校验 float logits/int32 k∈{512,1024,2048} 后改调 top_k_per_row_decode；fp32_router_gemm 在 MACA 跳过 PDL 与 SM90+ 检查，isBlackwellFamily 恒 false 使 B300 调参几何全部失效，恒走 legacy <128,1>；minimax_reduce_rms 用 Lamport 工作区轮转与 -0 哨兵，MACA 下用普通 <<<>>> 启动；activation_kernels 的 SITU 常量 beta=4/linear_beta=25，situ_and_mul_quant 固定 group_size=128 且 grid 硬编码 SM_COUNT=132；ngram_embedding 以 ne_token_table 负值截断窗口。'
- id: boundary-open-questions
  kind: code
  section: 未决问题与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-attn-kernels
  - vllm-router-gemm
  - vllm-topk-softmax
  - vllm-minimax-rms
  locator: csrc/libtorch_stable/attention/attention_kernels.cuh#L78-L102
  note: '多处 NVIDIA 架构/特性守卫（__CUDA_ARCH__>=900 PDL、__CUDA_ARCH__>=800 BF16/FP8 转换、redux.sync PTX、cudaLaunchKernelEx、TMA/cluster）在 MACA 下被 !defined(USE_MACA) 屏蔽或不可达；同时存在未屏蔽的 32-lane 逻辑 warp 假设与硬编码 SM 数（132/108）等风险点，均需上机复核。'
---
# vLLM-metax csrc 非 KV 算子族：Attention、Mamba、MoE、cooperative_topk、Router GEMM 与 Activation

本卡是 [vLLM-metax csrc 量化与 KV Cache 内核](vllm-metax-csrc-quantization-and-kv-cache-kernels.md) 的姊妹卡：那篇覆盖 `cache_kernels.cu` / 量化 / KV 写入，本卡覆盖 `csrc/libtorch_stable/` 下**其余被 CMake 编入或留在树中的算子族**，并给出编译清单级审计。固定 HEAD = `vLLM-metax@2b99eff74caa80616ad5b9afd20502b34b194ed1`。硬件口径见 [MetaX C500 (MXC500) hardware profile](../../../metax/hardware/guides/c500.md)。全部结论为源码静态核读，**未编译、未上机**。

## 核心结论

- **CMake 强制 `USE_MACA=ON` 并全局 `add_compile_definitions(USE_MACA)`**（`vLLM-metax/CMakeLists.txt:28-38`）。在这套构建里“CUDA”是语言/工具链名，`VLLM_GPU_LANG` 恒为 `CUDA`，因此 `if(VLLM_GPU_LANG STREQUAL "CUDA")` 分支在 MACA 上恒真；真正的平台差异靠 `#ifdef USE_MACA` / `#ifndef USE_MACA` 与本机 `CMakeLists.txt` 注释里的 `NOTE(metax)` 决定。
- **两个扩展目标**：`_C_stable_libtorch` 编译 `torch_bindings.cpp`、`activation_kernels.cu`、`ngram_embedding_kernels.cu`、`merge_attn_states.cu`、`mamba/selective_scan_fwd.cu`、`minimax_reduce_rms_kernel.cu`、`cooperative_topk.cu`（USE_MACA 专属追加）等；`_moe_C_stable_libtorch` 编译 `moe_align_sum_kernels.cu`、`topk_softmax_kernels.cu`、`topk_softplus_sqrt_kernels.cu`、`grouped_topk_kernels.cu`、`moe_wna16.cu`、`moe_permute_unpermute_kernel.cu`、`moe_permute_unpermute_op.cu`（`vLLM-metax/CMakeLists.txt:210-249`、`vLLM-metax/CMakeLists.txt:595-672`）。
- **三个"看起来在树里、实际不在计算图里"的边界**：(1) `attention/attention_kernels.cuh`（PagedAttention v1/v2 + block-sparse + FP8 KV）全仓没有任何 `.cu/.cpp` include 它，也不在 CMake 源列表——是孤儿头；(2) `attention/mla/cutlass_mla_entry.cu` 依赖 `ENABLE_CUTLASS_MLA`，而 CMake 的 CUTLASS MLA 段整体被注释并输出 `Use MACA, Skip CUTLASS MLA`，因此调用 `cutlass_mla_decode` 恒抛 `No compiled cutlass MLA`（`vLLM-metax/CMakeLists.txt:450-470`、`vLLM-metax/csrc/libtorch_stable/attention/mla/cutlass_mla_entry.cu:17-38`）；(3) `dsv3_fused_a_gemm.cu` 仅在 SM90a/SM100a 交集非空时编入，MACA 的 `CUDA_ARCHS` 不匹配该集合。
- **WARP_SIZE=32 是硬编码的逻辑 warp 口径，不是 MACA 的 64-lane wave**：`csrc/core/cuda_compat.h` 在非 `USE_ROCM` 下 `#define WARP_SIZE 32`，`topk_softmax` / `topk_softplus_sqrt` 的 `LAUNCH_TOPK` 用 `static_assert(WARP_SIZE == 32)` 锁死，`grouped_topk_kernels.cu` 的 `static constexpr int WARP_SIZE = 32` 与 `fp32_router_gemm.cu` 的 `constexpr int kWarpSize = 32` 亦同（`vLLM-metax/csrc/core/cuda_compat.h:36-38`、`vLLM-metax/csrc/libtorch_stable/moe/topk_softmax_kernels.cu:651-659`、`vLLM-metax/csrc/libtorch_stable/moe/grouped_topk_kernels.cu:42-43`、`vLLM-metax/csrc/libtorch_stable/fp32_router_gemm.cu:89-101`）。
- **MACA 分支大量用 `!defined(USE_MACA)` 显式关掉 NVIDIA 特性**：PDL（`cudaGridDependencySynchronize` / `cudaTriggerProgrammaticLaunchCompletion` / `cudaLaunchAttributeProgrammaticStreamSerialization`）在 `topk_softplus_sqrt`、`grouped_topk`、`fp32_router_gemm`、`minimax_reduce_rms` 中都被摘除；`moeTopKFuncs.cuh` 把 `redux.sync.max.u32` 换成 `cg::reduce`；`cooperative_topk.cu` 把 cluster/TMA 核整体 `#if !defined(USE_ROCM) && !defined(USE_MACA)` 排除，MACA 改走 `top_k_per_row_decode`。但 `topk_softmax_kernels.cu:332-336` 的 PDL 调用**没有**加 `!defined(USE_MACA)` 守卫，是与其它文件不一致的细节。
- **几何与调参常量来自 NVIDIA SKU**：`fp32_router_gemm` 的 B300 调参表在 MACA 因 `isBlackwellFamily()` 恒返回 false 而全部失效（恒走 `kBlockSize=128, kEPB=1`）；`activation_kernels.cu` 的 `situ_and_mul_quant` 硬编码 `SM_COUNT=132`（H200 级）；`selective_scan_fwd` 的启动表与 `kMinBlocks` 也是按 32-lane/通用 CUDA 调出的经验值。
- **MACA 下真实会被调用的都是"通用 CUDA 风格 + 小量移植补丁"的内核**：`merge_attn_states`、`selective_scan_fwd`、`topk_softmax`（含 workspace 回退）、`topk_softplus_sqrt`（含 hash topk）、`grouped_topk`、`moe_align_block_size`、`moe_permute*`、`moe_wna16`、`top_k_per_row_decode`、`minimax_reduce_rms`、`activation_kernels`、`ngram_embedding`。

## 编译清单级审计（CMake）

| 文件 | 目标 | MACA 下是否编译 | 依据 |
|---|---|---|---|
| `attention/merge_attn_states.cu` | `_C_stable_libtorch` | 是 | `VLLM_STABLE_EXT_SRC` 显式列在 `vLLM-metax/CMakeLists.txt:210-238` |
| `mamba/selective_scan_fwd.cu` | `_C_stable_libtorch` | 是 | `vLLM-metax/CMakeLists.txt:233` |
| `activation_kernels.cu`、`ngram_embedding_kernels.cu` | `_C_stable_libtorch` | 是 | `vLLM-metax/CMakeLists.txt:214-215` |
| `minimax_reduce_rms_kernel.cu` | `_C_stable_libtorch` | 是（位于 CUDA 分支，MACA 下 `VLLM_GPU_LANG=="CUDA"`） | `vLLM-metax/CMakeLists.txt:282-288` |
| `fp32_router_gemm.cu` + `fp32_router_gemm_entry.cu` | `_C_stable_libtorch` | 是（`USE_MACA OR SM90+`） | `vLLM-metax/CMakeLists.txt:326-341` |
| `cooperative_topk.cu`、`cuda_view_compat.cpp` | `_C_stable_libtorch` | 是（`if(USE_MACA)` 追加，且定义 `VLLM_ENABLE_COOPERATIVE_TOPK=1`） | `vLLM-metax/CMakeLists.txt:240-249`、`vLLM-metax/CMakeLists.txt:580-583` |
| `attention/attention_kernels.cuh` | 无 | **否**（非源文件，全仓无 include） | 源码检索；`vLLM-metax/csrc/attention/attention_dtypes.h:1-5` 仅为兼容 shim |
| `attention/mla/cutlass_mla_entry.cu`、`cutlass_mla_kernels.cu` | 无 | **否**（CMake 段被注释；入口依赖未定义的 `ENABLE_CUTLASS_MLA`） | `vLLM-metax/CMakeLists.txt:450-470`、`vLLM-metax/csrc/libtorch_stable/attention/mla/cutlass_mla_kernels.cu:35-62` |
| `dsv3_fused_a_gemm.cu` | `_C_stable_libtorch`（条件） | 否（SM90a/100a/120a 交集为空） | `vLLM-metax/CMakeLists.txt:308-324` |
| `moe/moe_align_sum_kernels.cu`、`topk_softmax_kernels.cu`、`topk_softplus_sqrt_kernels.cu` | `_moe_C_stable_libtorch` | 是 | `vLLM-metax/CMakeLists.txt:595-599` |
| `moe/moe_wna16.cu`、`grouped_topk_kernels.cu`、`permute_unpermute_kernels/moe_permute_unpermute_kernel.cu`、`moe_permute_unpermute_op.cu` | `_moe_C_stable_libtorch` | 是（CUDA 分支追加） | `vLLM-metax/CMakeLists.txt:601-614` |
| `moe/torch_bindings.cpp` | `_moe_C_stable_libtorch` | 是 | `vLLM-metax/CMakeLists.txt:595-599`、`vLLM-metax/csrc/libtorch_stable/moe/torch_bindings.cpp:6-118` |

编译选项：`_C_stable_libtorch` / `_moe_C_stable_libtorch` 都加 `--Wno-maca-min-blocks-per-multiprocessor --Wno-maca-compat` 等告警抑制，并设置 `TORCH_TARGET_VERSION=0x020A000000000000ULL`（对应 PyTorch 2.10 C-shim ABI）与 `USE_CUDA`（`vLLM-metax/CMakeLists.txt:561-587`、`vLLM-metax/CMakeLists.txt:651-672`）。`q_gemm.cu` 与 `awq/gemm_kernels.cu` 附带 `-mllvm -metaxgpu-igroup=true -mllvm -metaxgpu-igroup-config=B8 -maxmregcount=128`，`scaled_mm_entry.cu` 与 `scaled_mm_c2x.cu` 附带 `-mllvm -metaxgpu-igroup=true -mllvm -misched-postra=true`（`vLLM-metax/CMakeLists.txt:251-256`、`vLLM-metax/CMakeLists.txt:294-306`）。`CUTLASS` 被替换为 SDK 的 MATLASS 头目录 `${MACA_PATH}/include`（`vLLM-metax/CMakeLists.txt:269-280`）。

## Attention：PagedAttention 头文件、merge_attn_states 与 MLA 边界

### `attention_kernels.cuh`：孤儿头里的 PagedAttention v1/v2

该头文件实现了完整的 `paged_attention_kernel<scalar_t, cache_t, HEAD_SIZE, BLOCK_SIZE, NUM_THREADS, KV_DTYPE, IS_BLOCK_SPARSE, PARTITION_SIZE>` 以及 `paged_attention_v1_kernel` / `paged_attention_v2_kernel` / `paged_attention_v2_reduce_kernel`（`vLLM-metax/csrc/libtorch_stable/attention/attention_kernels.cuh:490-661`）。关键常量与结构：

- `THREAD_GROUP_SIZE = MAX(WARP_SIZE / BLOCK_SIZE, 1)`；`NUM_THREAD_GROUPS = NUM_THREADS / THREAD_GROUP_SIZE`；`NUM_TOKENS_PER_THREAD_GROUP = ceil(BLOCK_SIZE / WARP_SIZE)`；`NUM_WARPS = NUM_THREADS / WARP_SIZE`；`VEC_SIZE = MAX(16 / (THREAD_GROUP_SIZE * sizeof(scalar_t)), 1)`；`x = 16 / sizeof(cache_t)`（`vLLM-metax/csrc/libtorch_stable/attention/attention_kernels.cuh:130-163`）。
- K cache 布局 `[num_blocks, num_kv_heads, head_size/x, block_size, x]`，V cache 布局 `[num_blocks, num_kv_heads, head_size, block_size]`；K 读取 `k_ptr + offset1*BLOCK_SIZE*x + offset2`；`offset1 = (vec_idx*VEC_SIZE)/x`、`offset2 = (vec_idx*VEC_SIZE)%x`（`vLLM-metax/csrc/libtorch_stable/attention/attention_kernels.cuh:249-282`）。
- FP8 KV：`KV_DTYPE != kAuto` 时用 `fp8::scaled_convert<K_vec, Quant_vec, KV_DTYPE>(k_vec_quant, *k_scale)`；V 侧同理带 `*v_scale`，且最后一块越界 token 显式清零防 NaN（`vLLM-metax/csrc/libtorch_stable/attention/attention_kernels.cuh:272-282`、`vLLM-metax/csrc/libtorch_stable/attention/attention_kernels.cuh:403-423`）。
- Softmax：FP32 `logits` 存 shared；`qk_max` 先 warp 内 `VLLM_SHFL_XOR_SYNC` 归约（掩码 `WARP_SIZE/2 .. THREAD_GROUP_SIZE`），再跨 warp；`exp_sum = block_sum<NUM_WARPS>(&red_smem[NUM_WARPS], exp_sum)`（`vLLM-metax/csrc/libtorch_stable/attention/attention_kernels.cuh:302-338`）；`block_sum` 用两级 XOR shuffle（`vLLM-metax/csrc/libtorch_stable/attention/attention_kernels.cuh:41-74`）。
- Block-sparse：`IS_BLOCK_SPARSE` 时按 `(k_bs_block_id + bs_block_offset) % blocksparse_vert_stride == 0` 判远端块、`k_bs_block_id > q_bs_block_id - blocksparse_local_blocks` 判本地块，跳过块写 `-FLT_MAX`（`vLLM-metax/csrc/libtorch_stable/attention/attention_kernels.cuh:204-248`）。
- 分区 v2：`PARTITION_SIZE>0` 时每 partition 存 `exp_sums` 与 `max_logits`，`paged_attention_v2_reduce_kernel` 重标定 `exp_sums[i] * exp(max_i - global_max)` 并加权合并 `tmp_out`（`vLLM-metax/csrc/libtorch_stable/attention/attention_kernels.cuh:340-349`、`vLLM-metax/csrc/libtorch_stable/attention/attention_kernels.cuh:556-661`）。

MACA 相关性：此头 `#include "attention_utils.cuh"`、`../../attention/attention_dtypes.h`（`vLLM-metax/csrc/attention/attention_dtypes.h:1-5` 仅为转引 `core/vec_dtypes/vec_dtypes.h` 的 shim）与 `../../quantization/w8a8/fp8/metax/quant_utils.cuh`（含 SDK 3.9.1.6 E4M3 子正规数修正 `metax_cvt_fp8_to_halfraw`）（`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:16-41`）。但 `WARP_SIZE` 由 `csrc/core/cuda_compat.h` 提供为 32，头内所有 `mask = WARP_SIZE/2` 的归约都按 32 逻辑 lane 书写；且**当前构建不编译任何以它为 include 的 TU**，属于“移植到 MACA 目录、尚未接入 MACA 启动器”的状态。

### `merge_attn_states.cu`：真实编入的 prefix/suffix 合并核

固定源码下它在 `_C_stable_libtorch` 中，且 `STABLE_TORCH_LIBRARY` 注册 `_C::merge_attn_states`（`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:14-200`、`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:204-361`）：

- 输入始终按 128-bit pack 读：`input_pack_t = uint4`；`pack_size = 16 / sizeof(scalar_t)`；`output_pack_t` 在 `USE_FP8_OUTPUT` 时按 `sizeof(scalar_t)` 取 `uint`/`uint2`，否则 `uint4`；`threads_per_head = head_size / pack_size`；`NUM_THREADS=128`，启动要求 `head_size % pack_size == 0`（`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:28-41`、`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:286-295`）。
- `token_idx >= prefix_num_tokens` 直接拷贝 suffix（可选写 `output_lse`）；`prefix_num_tokens` 由 `prefill_tokens_with_context` 给出，缺省等于 `num_tokens`（`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:65-95`、`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:291-296`）。
- 正常合并：`p_lse/s_lse` 中 `isinf` 归一到 `-inf`；`max_lse=fmaxf(p_lse,s_lse)`；若 `isinf(max_lse)`（chunked prefill 无 prefix 命中时常见）直接输出 prefix 值（期望全 0）并写 `output_lse=max_lse`，避免 `exp(-inf - -inf)` 产生 NaN（`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:97-145`）。
- 权重 `p_se=expf(p_lse-max_lse)`、`s_se=expf(s_lse-max_lse)`、`p_scale=p_se/(p_se+s_se)`、`s_scale=s_se/(p_se+s_se)`；元素在 float32 里 `p_out*p_scale + s_out*s_scale`；FP8 输出用 `vllm::scaled_fp8_conversion<true, output_t>(val, 1/output_scale)`（预取倒数避免除法）（`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:147-199`、`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:59-63`）。
- `output_lse = logf(out_se) + max_lse`；LSE 张量按真实 stride 索引（支持 `[NUM_HEADS, NUM_TOKENS]` 的转置视图）；dtype 分发支持 Float/Half/BFloat16，FP8 输出要求 `Float8_e4m3fn` 或 `Float8_e4m3fnuz` 且提供 `output_scale`（`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:194-199`、`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:207-218`、`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:318-360`）。

### CUTLASS MLA：MACA 上明确不编

`cutlass_mla_kernels.cu` 是 SM100 专属的 `Sm100FmhaMlaKernelTmaWarpspecialized`（TileShape `<_128,_128,<_512,_64>>`，`cute`/`cutlass` 头）实现；`cutlass_mla_entry.cu` 在 `#if defined ENABLE_CUTLASS_MLA && ENABLE_CUTLASS_MLA` 下才转发到 `cutlass_mla_decode_sm100a`，否则 `TORCH_CHECK_NOT_IMPLEMENTED(false, "No compiled cutlass MLA")`（`vLLM-metax/csrc/libtorch_stable/attention/mla/cutlass_mla_kernels.cu:35-62`、`vLLM-metax/csrc/libtorch_stable/attention/mla/cutlass_mla_entry.cu:17-38`）。CMake 里该段被 `#` 注释，并打印 `Use MACA, Skip CUTLASS MLA`，所以 MACA 上 MLA 走的是 `flash_mla` 包/稀疏路径而非 CUTLASS MLA（见 vLLM Python 平台卡）。

## Mamba：selective_scan_fwd 的分块扫描与启动表

`selective_scan_fwd.cu` 改编自 Mamba 官方 `selective_scan_fwd_kernel.cuh`，保留 cub 三级原语并做了 `USE_ROCM` 之外的移植。核 traits（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:19-66`）：

- `static_assert(kNItems % 4 == 0)`；`kMinBlocks = kNThreads < 128 ? 5 : 3`；`kNElts = kNBytes==4 ? 4 : min(8, kNItems)`（4B 类型 4 元素=16B，2B 类型最多 8 元素=16B）；`vec_t = BytesToType<kNBytes*kNElts>`；
- `BlockLoadT = cub::BlockLoad<input_t, kNThreads, kNItems, WARP_TRANSPOSE>`，`BlockLoadVecT` 在 `kDirectIO = kIsEvenLen && kNLoads==1` 时用 `BLOCK_LOAD_DIRECT`，否则 `WARP_TRANSPOSE`；
- `BlockScanT = cub::BlockScan<float2, kNThreads, BLOCK_SCAN_WARP_SCANS>`；
- `kSmemSize = kSmemIOSize + sizeof(BlockScanT::TempStorage)`，总动态 shared 为 `kSmemSize + kNRows*MAX_DSTATE*sizeof(scan_t)`（`MAX_DSTATE=256`）。

递推与扫描（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:162-254`、`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan.h:191-214`）：
- `block_size = cache_enabled ? params.block_size : 2048`；chunk 数 `n_chunks` 在无 `cu_chunk_seqlen` 时为 `ceil(seqlen/block_size)`，有 APC 元数据时从 `last_chunk_indices` 与 `cu_chunk_seqlen` 推导（含首块偏移 `block_size - first_chunk_tokens`）；
- `delta_vals = delta + delta_bias`；`delta_softplus` 时 `delta <= 20 ? log1pf(expf(delta)) : delta`（在 20 处截断以避免 `expf` 溢出）；`delta_u = delta * u`；`out 初值 = D * u`；
- 对每个 `state_idx < dstate`：`A_val *= M_LOG2E`，`thread_data[i] = (exp2f(delta * A_val), B * delta_u)`；越界 lane 置 `(1.0, 0.0)`（单位元）；`SSMScanOp::operator()((a0,b0),(a1,b1)) = (a1*a0, a1*b0 + b1)` 是结合律仿射复合；`SSMScanPrefixCallbackOp` 把 chunk 间 `smem_running_prefix` 串起来；随后 `out_vals[r][i] += thread_data[i].y * C_val`；`kHasZ` 时 `out *= z/(1+expf(-z))` 并写 `out_z`；
- APC：`cache_enabled` 时按 `block_idx_last_scheduled` / `block_idx_completed` 计算写回 cache_slot，`prefix_op.running_prefix.y` 存回 `ssm_states`；非 APC 只存最后 chunk；`null_block_id` 的 padding batch 直接 return。

启动表（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:393-438`）：

| 条件 | `kNThreads` | `kNItems` | `kIsEvenLen` | 说明 |
|---|---|---|---|---|
| `cache_enabled && block_size == 1024` | 64 | 16 | `seqlen%1024==0` | APC 固定块 |
| `seqlen <= 256` | 64 | 4 | `seqlen%256==0` | 短序列 decode |
| `seqlen <= 512` | 64 | 8 | `seqlen%512==0` | |
| `seqlen <= 1024` | 64 | 16 | `seqlen%1024==0` | |
| `seqlen > 1024` | 128 | 16 | `seqlen%2048==0` | 长 prefill，`kMinBlocks=3` |

`kNRows=1`（注释：仅测过 1 行）；`kIsVariableB = kIsVariableC = true` 固定以压缩二进制体积；`kVarlen = query_start_loc != nullptr`；`kHasZ = z != nullptr`；`grid=(batch, dim)`；`kSmemSize >= 48 KiB` 时调用 `cudaFuncSetAttribute(MaxDynamicSharedMemorySize)`（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:393-422`）。入口 dtype 组合：input ∈ {Half, BFloat16, Float}，weight 恒 Float，state ∈ {与 input 同型, Float}；`Half/BF16 → weight float`，`Float → float`；`static_switch.h` 的 `BOOL_SWITCH` 把三个布尔编译期化（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:440-480`、`vLLM-metax/csrc/libtorch_stable/mamba/static_switch.h:19-28`）。头文件 `selective_scan.h:175-186` 的 `Converter<BFloat16>` 特化包在 `#if __CUDA_ARCH__ >= 800` 内（仅设备 pass 需要，MACA 兼容 cc=8.x 下按惯例成立，但属 NVIDIA 架构数字守卫）。

## MoE：topk/grouped_topk 路由、align、permute 与 WNA16

### `topk_softmax_kernels.cu`

两条执行路径（`vLLM-metax/csrc/libtorch_stable/moe/topk_softmax_kernels.cu:604-782`、`vLLM-metax/csrc/libtorch_stable/moe/topk_softmax_kernels.cu:856-935`）：
1. **融合 `topkGating`**：`LAUNCH_TOPK` 仅对 E ∈ {1,2,4,8,16,32,64,128,192,256,320,352,384,448,512,576} 实例化；`static_assert(WARP_SIZE == 32)`；每线程加载 `VPT` 个元素、`THREADS_PER_ROW` 线程协作一行（`ELTS_PER_ROW = E / THREADS_PER_ROW`，`ROWS_PER_WARP = ELTS_PER_WARP / ELTS_PER_ROW`），块 `dim3(WARP_SIZE, WARPS_PER_TB=4)`；softmax 用 `__expf`，sigmoid 用 `1/(1+__expf(-val))`；`__shfl_xor_sync` 做行内归约（`vLLM-metax/csrc/libtorch_stable/moe/topk_softmax_kernels.cu:278-345`、`vLLM-metax/csrc/libtorch_stable/moe/topk_softmax_kernels.cu:460-470`）。注意第 332-336 行有**未加 `!defined(USE_MACA)` 守卫**的 `cudaGridDependencySynchronize()/cudaTriggerProgrammaticLaunchCompletion()`（`__CUDA_ARCH__>=900` 守卫下）。
2. **通用回退**：`moeSoftmax<TPB=256>` / `moeSigmoid<TPB=256>` 写 `workspace`（`num_tokens*num_experts` float，仅当 `!is_pow_2 || num_experts>256` 分配）再 `moeTopK<256>` 逐 k 轮 `cub::BlockReduce<cub_kvp,256>` + `cub::ArgMax` 选取（`vLLM-metax/csrc/libtorch_stable/moe/topk_softmax_kernels.cu:165-260`、`vLLM-metax/csrc/libtorch_stable/moe/topk_softmax_kernels.cu:767-782`）。`topk_weights` 为 unbiased 分数，`renormalize` 时除以 `selected_sum`（分母 `>0 ? : 1`），`routed_scaling_factor` 最后乘入；`is_padding` 行索引写 `-1`。

### `topk_softplus_sqrt_kernels.cu`

- `dsv4HashTopkSoftplusSqrt`：`__launch_bounds__(128)`，float 输入、`topk==6`、`renormalize`、`num_experts ∈ {256,384}` 时进入（`vLLM-metax/csrc/libtorch_stable/moe/topk_softplus_sqrt_kernels.cu:74-227`、`vLLM-metax/csrc/libtorch_stable/moe/topk_softplus_sqrt_kernels.cu:754-770`）。**warps 按 32 切分**：`warp = global_tid/32`、`lane = tid%32`；每个 lane 最多 `MAX_PER_LANE=12` 个专家（覆盖 384）；常规路径 `lane<6` 读 `tid2eid[token_id*6+lane]` 得专家；图像哨兵路径（`token_id ∈ [image_sentinel_lo, +5)` 且提供 `bias_vl`）按 `v + bias_vl[e]` 做 6 轮 warp argmax（平局取小 id）；权重 `sqrtf(fmaxf(x,0) + __logf(1+__expf(-fabsf(x))))`，`isnan→0`；输出 `weight*routed_scaling_factor/(sum>0?sum:1)`。
- 通用 `topkGatingSoftplusSqrt` 与 `LAUNCH_SOFTPLUS_SQRT` 同样 `static_assert(WARP_SIZE == 32)`；MACA 在 `cudaLaunchKernelEx` 中把 `numAttrs=0/attrs=nullptr`（源码注释：MACA does not implement CUDA PDL launch attributes），并跳过 `cudaGridDependencySynchronize/Trigger` 的 `#if !defined(USE_MACA) && __CUDA_ARCH__>=900` 守卫（`vLLM-metax/csrc/libtorch_stable/moe/topk_softplus_sqrt_kernels.cu:352-355`、`vLLM-metax/csrc/libtorch_stable/moe/topk_softplus_sqrt_kernels.cu:691-752`）。

### `grouped_topk_kernels.cu` + `moeTopKFuncs.cuh`

- `TopKRedType<T>` 把值（经 `cub::Traits<T>::TwiddleIn` 处理符号）与"反转索引"压成 `TypeCmp`（4B 值→`uint64_t` + `kMoveBits=32`；2B 值→`uint32_t` + `kMoveBits=16`），索引 0 优先级最高（`kMaxIdx=65535`）（`vLLM-metax/csrc/libtorch_stable/moe/moeTopKFuncs.cuh:37-81`）。
- `TopKRedType::reduce(warp)`：`#if defined(__CUDA_ARCH__) && !defined(USE_MACA)` 才判定 `kHAS_FAST_REDUX = (__CUDA_ARCH__/100)>=10`，否则恒 false → `cg::reduce(warp, compVal, cg::greater<TypeCmp>{})`；快速路径用 `redux.sync.max.u32` PTX（`vLLM-metax/csrc/libtorch_stable/moe/moeTopKFuncs.cuh:82-113`）。
- `is_better_than` 在 MACA 下把 half/bf16 都转 float 比较（注释：MACA lacks some native comparison operators）；平局判 `index < baseline_index`（`vLLM-metax/csrc/libtorch_stable/moe/grouped_topk_kernels.cu:71-90`）。
- `grouped_topk_fused_kernel`：`block = n_group * 32`；第一段每 warp 用自己的 `thread_block_tile<32>` 调 `topk_with_k2` 产出组分数（top2 和）；第二段 warp0 用 `WarpSelect<32>`（bitonic，`__ballot_sync` 阈值法）先选 `topk_group` 个组，再对选中组内专家打分 `score + bias` 选 `topk`；renormalize 用 `cg::reduce(tile, lane_unbiased, cg::plus<float>())`；`proceed=false` 时输出 `idx=i, value=1/topk`（`vLLM-metax/csrc/libtorch_stable/moe/grouped_topk_kernels.cu:504-661`）。PDL 同步/触发在 4 处 `#if !defined(USE_MACA) && __CUDA_ARCH__>=900` 守卫。
- `grouped_topk_fused_small_expert_count_kernel`：`__shared__` 三数组 `smemScoreSigmoid[MaxNumExperts]`、`smemScoreBias`、`smemGroupScores[NumWarps]`；`cg::tiled_partition<32>`；`UseGroups` 与 `reduce_topk::reduceTopK` 组合；常量 `MaxSupportedExpertCount=512`（Nemotron）、`NumKimiK2Experts=384`、`NumDeepseekExperts=256`、`MaxNumExpertsUnit=128`、`MaxSupportedTopExperts=22`、`MaxNumTopGroups=4`、`PDLEnableTokens=16`；分派条件在 `vLLM-metax/csrc/libtorch_stable/moe/grouped_topk_kernels.cu:1309-1418`，单组且 topk/topk_group 匹配时进 small-expert 核，否则进 `grouped_topk_fused_kernel`（`block = n_group*32`，动态 shared）。

### `moe_align_sum_kernels.cu` / `moe_permute*` / `moe_wna16.cu`

- `moe_align_block_size`：`padded_num_experts = ceil(num_experts/WARP_SIZE)*WARP_SIZE`，`STD_TORCH_CHECK(padded_num_experts < 1024)`；小批模式 `topk_ids.numel() < 1024 && num_experts <= 64` → 单块 `fill_threads=256 + max(num_experts,32)` 线程、动态 shared `((threads+1)*num_experts + (num_experts+1))*4` 字节；否则 `align_kernel<<<2, 1024, num_warps*32*4>>>`（blockIdx.x==0 计数/对齐，==1 填 `sorted_token_ids`）再 `count_and_sort_expert_tokens_kernel<<<dim3(1,min(ceil(numel/256),65535)), min(256,1024)>>>`（`vLLM-metax/csrc/libtorch_stable/moe/moe_align_sum_kernels.cu:673-787`）。
- `moe_permute_unpermute_op.cu` / `moe_permute_unpermute_kernel.cu`：用 `#if defined(USE_MACA) || (defined(CUDA_VERSION) && (CUDA_VERSION >= 12000))` 放行（注释：MACA 虽报告低于 12.0 的兼容版本，仍提供 CUB radix sort 与普通 kernel launch）；`moe_permute_unpermute_kernel.h` 在 MACA 下把 `cutlass = mctlass` 并 include `mctlass/array.h`、`mctlass/functional.h`（MATLASS 替代头），`CubKeyValueSorter` 基于 `cub::DeviceRadixSort`（`vLLM-metax/csrc/libtorch_stable/moe/moe_permute_unpermute_op.cu:15-18`、`vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.h:11-17`）。
- `moe_wna16.cu`：`moe_wna16_gemm_kernel` 开头 `#if !defined(__CUDA_ARCH__) || __CUDA_ARCH__ < 800` 时对 bf16 直接 `return`、非 bf16 才继续；结尾 `atomicAdd(&output[token_index*size_n+offset_n], float2num(res[m]))` 带 `mul_topk_weight`（`vLLM-metax/csrc/libtorch_stable/moe/moe_wna16.cu:16-36`、`vLLM-metax/csrc/libtorch_stable/moe/moe_wna16.cu:215-228`）。
- `moe/torch_bindings.cpp`：`STABLE_TORCH_LIBRARY_FRAGMENT(_moe_C, m)` 定义 `topk_softmax/topk_sigmoid/topk_softplus_sqrt/moe_sum/moe_align_block_size/batched_moe_align_block_size/moe_lora_align_block_size/moe_wna16_gemm/moe_permute/moe_permute_with_scratch/moe_prepare_scatter`；**`moe_wna16_marlin_gemm` 被 `#ifndef USE_MACA` 包住并注释 "NVIDIA Marlin PTX kernels are not compiled for MACA"**（`vLLM-metax/csrc/libtorch_stable/moe/torch_bindings.cpp:69-94`）。

## cooperative_topk、FP32 Router GEMM、MiniMax RMS、Activation 与 N-gram

### `cooperative_topk.cu/.cuh`：MACA 明确退化为逐行选择

`.cuh` 是 NVIDIA cluster/TMA 实现：`cooperative_groups::this_cluster()`、`mbarrier_init/wait/arrive_expect_tx`、`tma_load`、`__cluster_dims__(1,4/8/16,1)`、`warp_reduce_sum_subN`（`vLLM-metax/csrc/libtorch_stable/cooperative_topk.cuh:79-120`、`vLLM-metax/csrc/libtorch_stable/cooperative_topk.cuh:589-604`）。`.cu` 只在 `#if !defined(USE_ROCM) && !defined(USE_MACA)` 下 include 该头并定义 cluster launcher；`USE_MACA` 分支只做参数校验（`logits` 2D float、`lengths` int32、`output` int32、`k ∈ {512,1024,2048}`、同设备、`lengths/output` 连续），然后 `(void)workspace; (void)max_seq_len; top_k_per_row_decode(logits, 1, lengths, output, logits.size(0), logits.stride(0), logits.stride(1), k);`（`vLLM-metax/csrc/libtorch_stable/cooperative_topk.cu:9-13`、`vLLM-metax/csrc/libtorch_stable/cooperative_topk.cu:107-166`）。CMake 注释点明 "MACA provides a per-row fallback for the cooperative-topk API; it does not use NVIDIA cluster/TMA execution"。注意 `top_k_per_row_decode` 来自 `persistent_topk.cuh` / `topk.cu`（同目标编译），因此 MACA 的结果等价性依赖该逐行选择器。

### `fp32_router_gemm.cu` / `fp32_router_gemm_entry.cu`

- 支持 `(H, E)` 组合：`(3072,256)`、`(6144,128)`、`(6144,256)`（注释标注 MetaX-only GLM-5.2）、`(5120,256)`（Step-5 风格）、`(4096,352)`、`(8192,256)`（Muse Spark）；`num_tokens <= 32`（`256×5120` 放宽到 48）；输入 `mat_a` float32/bf16，权重 `mat_b` 恒 float32，输出 float32；注册为 `_C::fp32_router_gemm`（`vLLM-metax/csrc/libtorch_stable/fp32_router_gemm_entry.cu:25-36`、`vLLM-metax/csrc/libtorch_stable/fp32_router_gemm_entry.cu:101-175`）。
- 核（`vLLM-metax/csrc/libtorch_stable/fp32_router_gemm.cu:89-175`）：`VPT = 16/sizeof(InputT)`（fp32→4，bf16→8）；`k_elems_per_k_iteration = VPT*kBlockSize`；`k_iterations = H / that`（静态断言整除）；`kWarpSize = 32`、`kNumWarps = kBlockSize/32`、`kMG = kNumTokens/kTGroups`；每线程累加 `acc[kMG][kEPB]`，K 循环先对 `kEPB` 个专家加载权重 float4×2，再对 `kMG` 行加载激活并做 FMA；warp 归约用 `__shfl_xor_sync(0xffffffff, sum, 16/8/4/2/1, 32)`（**显式 width=32**）；`sm_reduction[kNumTokens][kEPB][kNumWarps]` shared 汇聚后每线程负责一个 `(m,e)` 输出求和。
- MACA 边界：`#if defined(__CUDA_ARCH__) && (__CUDA_ARCH__ >= 900) && !defined(USE_MACA)` 才调用 PDL；`launchFp32RouterGemm` 在 `#ifndef USE_MACA` 用 `cudaLaunchKernelEx`，`#else` 用普通 `<<<grid, block>>>`；`isBlackwellFamily()` 在 `USE_MACA` 下直接 `return false`（注释：NVIDIA B300 geometry is not a MACA capability declaration），因此所有 B300 调参分支（`(256,6144)` 的 768/384/192 宽块与 token group）在 MACA **全部不可达**，恒落 `launchFp32RouterGemm<InputT, 128, 1, ...>`（`vLLM-metax/csrc/libtorch_stable/fp32_router_gemm.cu:113-121`、`vLLM-metax/csrc/libtorch_stable/fp32_router_gemm.cu:181-223`、`vLLM-metax/csrc/libtorch_stable/fp32_router_gemm.cu:225-346`）；入口的 `getSMVersion() >= 90` 检查被 `#ifndef USE_MACA` 跳过（`vLLM-metax/csrc/libtorch_stable/fp32_router_gemm_entry.cu:150-154`）。

### `minimax_reduce_rms_kernel.cu`

- `LamportComm<NRanks>`：工作区由 `NRanks*3` 个指针槽 + 计数/标志/clear 区 + 3 个旋转数据缓冲组成；`__syncthreads()` 后每 block 对 `counter_ptr` `atomicAdd(+1)`，最后完成的 block（`blockIdx.x==0 && threadIdx.x==0` 自旋等 `counter==gridDim.x`）推进 `flag=(flag+1)%3`、更新 `clear_size`、清零计数；数据就绪用 `-0.0f (0x80000000)` 作为"未写"哨兵，`ld_global_volatile` 轮询（`vLLM-metax/csrc/libtorch_stable/minimax_reduce_rms_kernel.cu:41-99`）。
- `minimax_reduce_rms_kernel_lamport`：`__launch_bounds__(1024)`；`IndexHelper` 在 `__CUDA_ARCH__ >= 900` 用 `this_cluster()/this_grid()` 的 `cluster_rank/thread_rank/num_clusters`，否则 `blockIdx.x/threadIdx.x/gridDim.x`；每线程按 `kElemsPerAccess`（half/bf16=8，float=4，恒 float4 向量）读 `allreduce_in`，求 `sum_variance`（平方和）并做 `blockReduceSumV2`；把本 rank 和写到每个 rank 的 `data_bufs[r][rank*tot_tokens+token_id]`，轮询所有 rank 就绪后求和，再 `rsqrtf(sum_variance / hidden_dim / NRanks + rms_eps) * norm_weight`（`vLLM-metax/csrc/libtorch_stable/minimax_reduce_rms_kernel.cu:195-223`、`vLLM-metax/csrc/libtorch_stable/minimax_reduce_rms_kernel.cu:236-318`）。
- 启动器：`cluster_size=1`（注释：hidden_dim≤6144 时 `1536/tp_size` 线程，假定 cluster=1）；`block_size = hidden_dim / kElemsPerAccess`；`max_blocks_per_sm` 由 `cudaOccupancyMaxActiveBlocksPerMultiprocessor` 求；`grid_size = min(max_grid, token_num)`；`#if !defined(USE_ROCM) && !defined(USE_MACA)` 用 `cudaLaunchKernelEx` 带 PDL/Cluster 属性（`SM>=90` 才 2 个属性），`#else` 普通 `<<<grid_size, block_size>>>`；float4 QK 版本每次处理 4 行、块大小按 Q/K 两段各向 32 对齐，仅支持 `nranks ∈ {2,4,8,16}`（`vLLM-metax/csrc/libtorch_stable/minimax_reduce_rms_kernel.cu:641-769`、`vLLM-metax/csrc/libtorch_stable/minimax_reduce_rms_kernel.cu:807-819`）。入口 `_C::minimax_allreduce_rms_qk` 接收打包的 `qkv` 连续张量与 workspace（`vLLM-metax/csrc/libtorch_stable/minimax_reduce_rms_kernel.cu:823-879`）。

### `activation_kernels.cu` 与 `ngram_embedding_kernels.cu`

- `compute<scalar_t, ACT_FN, act_first, HAS_CLAMP>`：`alpha` 作用于被激活半部（`act(x, alpha)`），`beta` 加到另一半；`HAS_CLAMP` 时 `act_first` 对 gate 只做上界 `min(limit)`、对 up 做 `[-limit, limit]` 双向裁剪，`!act_first` 对称（`vLLM-metax/csrc/libtorch_stable/activation_kernels.cu:28-56`）。
- SITU（Kimi-K3）：`SITU_BETA=4.0f`、`SITU_LINEAR_BETA=25.0f`；`gate_out = 0.5*beta*tanh(g/beta)*(1+tanh(g/2))`，`up_out = clamp_up ? linear_beta*tanh(u/linear_beta) : u`，`out = gate_out*up_out`（`vLLM-metax/csrc/libtorch_stable/activation_kernels.cu:485-517`）。
- FP8 转换：`cvt_fp8_hw` 在 `!defined(USE_ROCM) && defined(__CUDA_ARCH__) && __CUDA_ARCH__ >= 800` 下用 `__nv_cvt_float_to_fp8(x, __NV_SATFINITE, __NV_E4M3)`，否则软件 `static_cast<c10::Float8_e4m3fn>(x)`（源码注释：匹配 Humming 硬件舍入，避免软件 cast 对 ties 的偏差）（`vLLM-metax/csrc/libtorch_stable/activation_kernels.cu:519-540`）。
- `situ_and_mul_quant`：要求 out 为 `Float8_e4m3fn`/`Float8_e4m3fnuz`、input Half/BF16、scale float32、`group_size==128`、`d % 128 == 0`；`grid = GRID_DIM = 132*8 = 1056`（硬编码 `SM_COUNT=132`，H200 阶）；仅当 `d==3072 && beta==4 && linear_beta==25 && sizeof(scalar_t)==2` 时走流水线核 `situ_and_mul_quant_group_pipelined_kernel<..., THREADS=256, GROUP_STAGES=4, GROUP_SIZE=128, GRID_DIM, D=3072>`，其 `NUM_WARPS=THREADS/32=8`、`STAGE_ELTS=2*128`、`smem = 8*4*256*2B = 16 KiB`；否则走 `situ_and_mul_quant_group_scalar_kernel`，`num_warps = min(num_groups, 1024/WARP_SIZE)`；`--Wno-maca-*` 之外未对 SM 数做适配，属于 NVIDIA 常量直接留存在 MACA 构建中的典型（`vLLM-metax/csrc/libtorch_stable/activation_kernels.cu:1170-1274`）。
- `ngram_compute_n_gram_ids`：`kBlockThreads=256`；`grid = (ne_n-1)*ne_k*batch_size`；`req_id = blockIdx.x % batch`、`config_id = (blockIdx.x-req_id)/batch`，`k = config_id % ne_k`、`n = config_id/ne_k`（`n = real_n-2`、`k = real_k-1`）；每线程按 `exclusive_req_len_sums` 分段遍历 token，`current_token_table_index = row_indices[req]*max_context_len + column_starts[req] + offset`；向前取 `j=0..n+1` 个 token，遇到请求左边界或 `<0` 的忽略 token（EOS 边界）即 break；`n_gram_id += (token * ne_weights[base+j]) % ne_mod`，最后 `%= ne_mod` 并加 `exclusive_ne_embedder_size_sums[n*ne_k+k]`，写 `n_gram_ids[i*(ne_n-1)*ne_k + n*ne_k + k]`（`vLLM-metax/csrc/libtorch_stable/ngram_embedding_kernels.cu:19-96`）。

## 分派与 Shape-Regime 切换表

| 算子 / 文件 | Shape/Regime 或配置区间 | 硬件瓶颈（推断） | Tile/块/协议参数 | 调度/流水策略 | 源码切换条件 |
|---|---|---|---|---|---|
| `merge_attn_states` | `head_size % pack_size == 0`（pack_size=16/sizeof） | 读写 `prefix+suffix+out` 带宽 | `block=128`；每线程 1 个 16B pack；`threads_per_head = head_size/pack_size` | 1D 网格按 token×head×pack 展开；`token >= prefix_num_tokens` 直拷 | `merge_attn_states.cu:267-326` |
| `selective_scan_fwd` | `seqlen <=256/512/1024/>1024`；APC `block_size==1024` | 扫描递推链 + 状态读写（dstate 串行） | `(64,4)/(64,8)/(64,16)/(128,16)`；`grid=(batch,dim)`；`MAX_DSTATE=256` | cub BlockLoad/BlockScan(WARP_SCANS)/BlockStore；chunk 间 prefix 串接 | `selective_scan_fwd.cu:424-438` |
| `topk_softmax` 融合核 | E ∈ {1,2,4,8,16,32,64,128,192,256,320,352,384,448,512,576} | 行内 E 读 + shuffle 归约 | `block=(32,4)`；`VPT=ceil(E/(ELTS_PER_LDG*32))`；`THREADS_PER_ROW ∈ {1,2,4,8,16,32}` | 行打包进 warp；`__ldg` 向量加载；`__shfl_xor_sync` 归约 | `topk_softmax_kernels.cu:680-782` |
| `topk_softmax` 回退 | 非 2 的幂或 E>256；或 E 不在上表 | 需 workspace 写读（`M*E` float） | `moeSoftmax/moeSigmoid<256>` + `moeTopK<256>`；每 token 1 block | 逐 k 轮 `cub::BlockReduce + ArgMax` | `topk_softmax_kernels.cu:767-782`、`856-894` |
| `topk_softplus_sqrt` hash 核 | float、topk=6、renormalize、E∈{256,384} | 6 专家 gathering，极低工作量 | `block=128`，`grid=ceil(rows/4)`；每 warp 1 行 | 32-lane warp argmax 6 轮；图像哨兵走 full-row top6 | `topk_softplus_sqrt_kernels.cu:754-770`、`197-226` |
| `topk_softplus_sqrt` 通用核 | 其他 E/topk | 行内加载 + 归约 | `WARP_SIZE_PARAM=32`；`dim3(32, WARPS_PER_TB)` | `__shfl_xor_sync` 蝴蝶 | `topk_softplus_sqrt_kernels.cu:722-752` |
| `grouped_topk` fused | `n_group>1` 且（E≤256 且 `experts_per_group*topk_group<=128`）或通用路径 | 组内打分 + 两份 bitonic select | `block=n_group*32`；动态 shared `num_warps*32*sizeof(T)` 对齐 256 + `num_warps*32*4` + `n_group*sizeof(T)` | 第一段全 warp 并行打分，第二段 warp0 串行两轮 WarpSelect | `grouped_topk_kernels.cu:1327-1418` |
| `grouped_topk` small-expert | `n_group==1 && topk_group==1 && E<=512` 等 | 全专家落 shared，单 warp 归约 | `MaxNumExperts ∈ {128,256,384,512}`，线程数 `MaxNumExperts` | `cg::tiled_partition<32>` + `reduceTopK` | `grouped_topk_kernels.cu:1337-1391` |
| `moe_align_block_size` | 小批：`numel<1024 && E<=64`；常规：其余（`padded_E<1024`） | 直方图/前缀和 + 散写 `sorted_token_ids` | 小批 `block=256+max(E,32)`、1 block；常规 `2×1024` + sort `min(256,1024)`×`min(blocks,65535)` | 两 block 分别计数对齐与填充；CUB/自实现前缀和 | `moe_align_sum_kernels.cu:719-785` |
| `cooperative_topk` | `k ∈ {512,1024,2048}`；rows 任意 | MACA 走逐行选择，无 cluster 并行 | 委托 `top_k_per_row_decode` | 顶层校验后直接转发 | `cooperative_topk.cu:112-129` |
| `fp32_router_gemm` | M ≤ 32（5120×256 为 48）；6 组 (H,E) | 权重 3–8 MB，小 M 时带宽/延迟受限 | MACA 恒 `kBlockSize=128, kEPB=1, kTGroups=1`；`block=128`；`grid=E` | K 维 unroll，每线程 `VPT` 宽加载，warp shfl 归约 + shared 跨 warp | `fp32_router_gemm.cu:181-346` |
| `minimax_reduce_rms` | `nranks ∈ {2,4,8,16}`；`hidden_dim % kElemsPerAccess==0` | 多 rank 同步延迟 + 向量读写 | `block=hidden_dim/kElemsPerAccess`（≤1024），`grid=min(occupancy*SM, tokens)` | Lamport 三轮缓冲 + -0 哨兵；单核内完成 reduce + allreduce + rms | `minimax_reduce_rms_kernel.cu:650-695` |
| `situ_and_mul_quant` | `d==3072 && beta=4 && linear_beta=25` 且 2B 输入；group=128 | 激活 + 分组 absmax + FP8 写 | `THREADS=256`、`grid=1056`、`smem=16 KiB` | 4-stage 流水（每 warp 双半部协作）；scalar 回退 | `activation_kernels.cu:1234-1271` |
| `ngram_compute_n_gram_ids` | 任意 `(ne_n, ne_k)`；`grid>0` | 小整数表查找 + 哈希 | `block=256`，`grid=(ne_n-1)*ne_k*batch` | 每 block 一个 (req, n, k) 配置，线程跨 token stride | `ngram_embedding_kernels.cu:76-96` |

## 硬件约束方程与执行流

**资源口径（C500，参见 [c500.md](../../../metax/hardware/guides/c500.md)）**：104 AP、wave=64、每 AP 2048 threads / 64 KiB shared / 131072×32-bit 寄存器、block≤1024 threads；源公式 `StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))` 为旧 Wiki 保守估算，本卡不据此断言驻留。下面给出可从源码字节直接核对的占用/带宽方程：

- `selective_scan_fwd` 动态 shared 上限：`kSmemSize + kNRows*MAX_DSTATE*sizeof(float2) = kSmemIOSize + sizeof(BlockScanT::TempStorage) + 256*8B`。对 `(64,16)` 形态，BlockScan<float2,64,WARP_SCANS> 的临时存储约 `2*64*8B` 量级，BlockLoad/BlockStore 各约 `64*16*2B`（bf16）到 `64*16*4B`（fp32），总量通常 < 16 KiB；`(128,16)` 同理远低于 48 KiB 的 opt-in 阈值——但若未来 `kNItems` 增大后越过 `48*1024` 字节，代码才会调用 `cudaFuncSetAttribute`（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:408-416`）。
- `fp32_router_gemm` 权重带宽方程：每 block 负责 `kEPB` 个专家列、`kHiddenDim` 权重元素 × 4B；M 行 token 的激活读取为 `M*kHiddenDim*sizeof(T)`。对 `(E=256,H=6144)`：权重 6 MiB，`grid=256` blocks（`E/kEPB`）；每 block 每 K 迭代加载 `kEPB*VPT*4B` 权重 + `kMG*VPT*sizeof(T)` 激活，`k_iterations=H/(VPT*128)` 次（bf16 VPT=8 → 6 次）。寄存器：`acc[kMG][kEPB]` 为 `kMG*kEPB` 个 float，源码注释记录 M=16 时 32 个 fp32 累加器推到 128 regs/thread、1 block/SM——即 `StaticActiveWarp` 受寄存器而非 shared 限制。
- `minimax_reduce_rms` 每 rank 的 `block_size = hidden_dim / kElemsPerAccess`：`hidden_dim=6144, bf16 → 768` threads（12 waves/block，需 `__launch_bounds__(1024)` 允许）；`float → 1536` threads 超过 1024 上限——注释说明实际场景 `tp_size>=2` 使每 rank 的 hidden 减半（≤3072 float → 768 threads），但单 rank 或 `tp_size=1` 时 `block_size` 会超 1024，属于源码未做 `STD_TORCH_CHECK(block_size<=1024)` 的隐含契约。
- `situ_and_mul_quant` 流水线核 shared = `NUM_WARPS*GROUP_STAGES*STAGE_ELTS*sizeof(scalar_t) = 8*4*256*2 = 16 KiB`；grid 固定 `132*8=1056` blocks，在 C500 104 AP 上 block/AP ≈ 10.15，若无寄存器限制可 2 轮驻留（每 block 256 threads）；`GRID_DIM` 作为模板参数参与地址切分，因此网格规模被编译期冻结。

**合并时序图（merge_attn_states，单 token/head pack）**：

```
thread (token, head, pack):
  if token >= prefix_num_tokens:  copy suffix_pack -> out_pack; (pack==0 写 suffix_lse); return
  p_lse = isinf ? -inf : prefix_lse; s_lse = isinf ? -inf : suffix_lse
  max_lse = max(p_lse, s_lse)
  if isinf(max_lse):              copy prefix_pack; (pack==0 写 max_lse); return   # 全 -inf 保护
  p_se, s_se = exp(p_lse-max), exp(s_lse-max); out_se = p_se+s_se
  p_scale, s_scale = p_se/out_se, s_se/out_se
  for i in pack: out_f[i] = p_f[i]*p_scale + s_f[i]*s_scale
  store (FP8: scaled_fp8_conversion(out_f, 1/output_scale); else from_float)
  if pack==0: output_lse = logf(out_se)+max_lse
```

**selective_scan 单 chunk 执行流**：

```
for chunk in n_chunks:
  load u, delta (BlockLoad; 偶数长度且 varlen=false 时向量直读)
  delta = delta + delta_bias; if softplus: delta<=20 ? log1p(exp(delta)) : delta
  delta_u = delta*u; out = D*u
  for state_idx in [0,dstate):
     A2 = A[state_idx]*log2(e)
     per lane: (a,b) = (exp2(delta*A2), B*delta_u)  | 越界 -> (1,0)
     inclusive scan( (a,b) ) with running_prefix (chunk 间结合)
     if tid==0: running_prefix = callback.running_prefix; 写回 ssm_states(按 APC 槽位)
     out += scan.y * C
  store out; if kHasZ: out *= z*sigmoid(z), store out_z
```

## Trick/陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| CMake 全局 `USE_MACA` + `VLLM_GPU_LANG=CUDA` 双轨 | 复用同一套 NVCC 风格构建脚本 | `if(VLLM_GPU_LANG=="CUDA")` 不等价于"真 CUDA"；CUTLASS 路径被 MATLASS 替换 | 无 | 把"CUDA 分支"误判为 NVIDIA 可用路径（如 `dsv3_fused_a_gemm` 会被 `CUDA_ARCHS` 交集拦截） | 构建配置 |
| `merge_attn_states` 128-bit pack + 预取 `1/output_scale` | 访存事务数减半至 16B/次；省除法 | `head_size % pack_size == 0` 硬约束；prefix/suffix 必须同 head stride | float32 合并 `p*p_scale+s*s_scale`；`-inf LSE` 直接输出 prefix 防 NaN；FP8 输出用 `__NV_SATFINITE` | head_size 对齐失败、FP8 输入（需回退 Triton）、prefix_num_tokens 大于 num_tokens 会直接 check 失败 | kernel（libtorch_stable） |
| `selective_scan_fwd` float2 仿射扫描 | 把 dstate 串行链变成块内 log 深度（`BLOCK_SCAN_WARP_SCANS`） | `kNRows=1`；chunk 间仍串行；`kNItems%4==0` | `exp2f(delta*A*log2e)`；softplus 在 20 截断；越界 lane 填 `(1,0)` 单位元；APC 只存 chunk 末状态 | `seqlen` 不能整除 `kNThreads*kNItems` 时 `kIsEvenLen=false`，走非向量 BlockLoad；`dstate>256` 越界（`MAX_DSTATE`） | kernel + 调度表 |
| `topkGating` 行打包进 32-lane 逻辑 warp | 省 shared 与跨 warp 通信；行级 softmax/argmax 融合 | 仅 16 个离散 E 值；`static_assert(WARP_SIZE==32)`；其它 E 走 workspace 回退（多一次 `M*E` 写读） | `__expf` 近似 exp；sigmoid `1/(1+__expf(-x))`；renormalize 分母 `max(sum, eps=1)` 实际是 `sum>0?sum:1` | E 非表内值或 E>576、`!is_pow_2` 时回退；workspace 未提供会 check 失败 | kernel + 分派 |
| `grouped_topk` 值+反转索引位打包 + `cg::reduce` 回退 | 单 64/32-bit 比较替代双关键字；MACA 无 `redux.sync` 时仍单指令级归约 | bitonic WarpSelect 要求 32 宽；`kMaxIdx=65535` 限制 E 与索引编码 | half/bf16 转 float 比较（保留顺序）；`TwiddleIn/Out` 保证负数有序；top2 组和用 `static_cast<float>(max1)+max2` | `E>512` 或 `topk>22` 或 `n_group>4` 超模板上限；MACA 上 `kHAS_FAST_REDUX=false` 恒走 cg 路径 | kernel |
| `moe_align_block_size` 小批单块 vs 常规两 block | 小批省一次 kernel launch 与全局 cumsum；常规把计数/填充解耦并行 | `padded_num_experts < 1024` 硬检查；小批 shared = `O(E^2)` 级 | 前缀和精确整数；`sorted_token_ids` 未用槽填 `numel` | `num_experts>64` 或 `numel>=1024` 走常规；E 接近 1024 时 shared 需求 `num_warps*32*4` 与 padded 检查 | kernel |
| `moe_permute` 复用 CUB radix sort + MATLASS 头 | 省手写排序；复用 SDK 头 | 仅在 `USE_MACA || CUDA>=12000` 编译；依赖 `mctlass/array.h`、`functional.h` | 整数排序，无浮点 | 旧版 CUDA 编译报不支持；MACA 侧 MATLASS 头缺失/接口漂移直接编译失败 | 编译 + kernel |
| `cooperative_topk` MACA 退化 `top_k_per_row_decode` | 规避无 TMA/cluster 的硬件缺口 | 失去 cluster 并行；`workspace` 被忽略；`max_seq_len` 未用 | 逐行 top-k 与 cluster 版语义相同（同 k 集），但 tie/排序顺序依赖该逐行核 | 依赖 `top_k_per_row_decode` 的 dtype/长度约束；大 batch 无 cluster 加速 | Python/C++ 分派层 |
| `fp32_router_gemm` B300 调参表 + 32-lane shfl | B300 上靠宽 block/token group 降寄存器压力；M=1 低延迟 | MACA `isBlackwellFamily=false` 全部失效；`shfl_xor width=32` 与 MACA 64-lane wave 的兼容性未验证 | 纯 FP32 点积累加；输出 fp32，无精度妥协；bf16 输入按元素转 float | M>32/48 或 (H,E) 不在 6 组白名单；MACA 无法启用 768/384/192 块宽优化 | kernel + 调参 |
| `minimax_reduce_rms` Lamport 三缓冲 + -0 哨兵 | 无 barrier API 下实现 rank 间同步；三轮缓冲避免覆写 | `-0.0f` 作为未写标记意味着真实方差和为 `-0.0f` 会被视作未就绪（源核用 `is_neg_zero` 归零后写，故安全但脆弱）；nranks 限制 2/4/8/16 | `rsqrtf(sum/N/hidden + eps)*gamma`；QK 版本 4 行一批、行尾补零不写回 | rank 数不在白名单、block_size>1024（tp_size=1 大 hidden）、workspace 大小不匹配 | kernel + 同步协议 |
| `situ_and_mul_quant` 4-stage 流水 + 硬编码 132 SM | 激活与分组 absmax/FP8 转换融合，省一次 HBM 往返 | `group_size==128`、`d%128==0`、`d==3072` 与固定 beta 才进流水核；`GRID_DIM=1056` 不随设备 SM 数变化 | `0.5*beta*tanh(g/beta)*(1+tanh(g/2))`；FP8 用 `__nv_cvt_float_to_fp8` 匹配硬件 ties；scale 为 per-128-group absmax/448 clamp | d!=3072 或参数不同或 4B 输入回落 scalar；C500 104 AP 上 grid 与 SM 数不匹配可能多一轮尾波 | kernel + 常量 |
| `ngram_compute_n_gram_ids` 负 token 截断 + 分段取模 | 省无效查找；避免溢出（中间 `uint64_t`） | `grid=(ne_n-1)*ne_k*batch`，配置多时 grid 大；常数内存小表查找 | 每项先 `term % ne_mod` 再累加，最后 `% ne_mod`，与一次性求和取模在数学上不同（逐项取模可能改变结果，源码如此） | 请求跨过负 token（EOS）时窗口截断；`column_starts` 必须与 `row_indices`/`max_context_len` 一致 | kernel |

## 源码证据（固定 HEAD）

`vLLM-metax` HEAD = `2b99eff74caa80616ad5b9afd20502b34b194ed1`（快照 `maca-deepdive-vllm-metax-2b99eff7`）。

| 文件（相对 `vLLM-metax/`） | 行范围 | 关键内容 |
|---|---|---|
| CMakeLists.txt | 27-38, 210-249, 326-341, 450-470, 595-672 | USE_MACA 定义、两目标源列表、router/MLA 条件 |
| csrc/libtorch_stable/attention/attention_kernels.cuh | 78-163, 249-282, 302-349, 403-488, 490-661 | 孤儿 PagedAttention v1/v2/block-sparse/FP8 头 |
| csrc/libtorch_stable/attention/attention_utils.cuh | 29-55 | `Qk_dot` thread-group 归约 |
| csrc/libtorch_stable/attention/merge_attn_states.cu | 14-200, 204-361 | pack 合并核、-inf 保护、FP8 输出与 launcher |
| csrc/libtorch_stable/attention/mla/cutlass_mla_entry.cu | 17-38 | MACA 未编时恒抛 NotImplemented |
| csrc/libtorch_stable/attention/mla/cutlass_mla_kernels.cu | 35-62 | SM100 CUTLASS MLA kernel traits |
| csrc/libtorch_stable/mamba/selective_scan.h | 20-80, 110-186, 191-214 | SSMParams、MAX_DSTATE、Converter、ScanOp |
| csrc/libtorch_stable/mamba/selective_scan_fwd.cu | 19-66, 162-254, 284-438, 632-806 | traits、chunk 递推、启动表、入口分派 |
| csrc/libtorch_stable/moe/topk_softmax_kernels.cu | 165-260, 275-345, 604-782, 856-935 | topkGating/回退、WARP_SIZE 断言、PDL |
| csrc/libtorch_stable/moe/moeTopKFuncs.cuh | 37-113 | 值索引打包、cg::reduce 回退 |
| csrc/libtorch_stable/moe/topk_softplus_sqrt_kernels.cu | 74-227, 352-355, 660-770 | hash topk、PDL 守卫、启动宏 |
| csrc/libtorch_stable/moe/grouped_topk_kernels.cu | 42-55, 71-90, 504-661, 663-876, 1309-1418 | 两段式 fused、small-expert、分派 |
| csrc/libtorch_stable/moe/moe_align_sum_kernels.cu | 673-787 | padded 检查、小批/常规两路 |
| csrc/libtorch_stable/moe/moe_permute_unpermute_op.cu | 15-18, 376-382 | USE_MACA 放行条件 |
| csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.h | 11-17 | mctlass 头映射 |
| csrc/libtorch_stable/moe/moe_wna16.cu | 16-36, 215-228 | `__CUDA_ARCH__<800` 守卫与原子写 |
| csrc/libtorch_stable/moe/torch_bindings.cpp | 6-118 | `_moe_C` schema 与 Marlin 排除 |
| csrc/libtorch_stable/cooperative_topk.cu | 9-13, 107-166 | MACA 转发 `top_k_per_row_decode` |
| csrc/libtorch_stable/cooperative_topk.cuh | 79-120, 589-604 | cluster/TMA/mbarrier 核 |
| csrc/libtorch_stable/fp32_router_gemm.cu | 89-175, 181-346 | 核几何、B300 表、MACA 失效 |
| csrc/libtorch_stable/fp32_router_gemm_entry.cu | 25-36, 101-175 | 支持形状白名单与注册 |
| csrc/libtorch_stable/minimax_reduce_rms_kernel.cu | 41-99, 195-318, 641-769, 807-879 | Lamport 同步、RMS 核、启动与入口 |
| csrc/libtorch_stable/activation_kernels.cu | 28-56, 485-560, 1170-1274 | compute/SITU/FP8、situ_and_mul_quant |
| csrc/libtorch_stable/ngram_embedding_kernels.cu | 19-96 | n-gram 哈希核与入口 |
| csrc/core/cuda_compat.h | 36-38 | `WARP_SIZE 32` |
| csrc/quantization/w8a8/fp8/metax/quant_utils.cuh | 16-41 | E4M3 子正规数修正 |

## 未决问题与验证边界

- **未编译**：未用 `mxcc` 实际构建 `_C_stable_libtorch` / `_moe_C_stable_libtorch`，未确认 `--Wno-maca-*` 之外是否仍有编译告警升级为错误；未验证 `cooperative_topk.cu` 在 `USE_MACA` 下对 `top_k_per_row_decode` 的链接与参数匹配（`logits` 为 const 引用、`output` 为非 const、`stride(1)` 单位步长假设）。
- **未上机**：未测 `merge_attn_states` FP8 输出数值、`selective_scan_fwd` 与参考实现的误差/尾差、`topk_softmax`/`grouped_topk` 在 MACA 64-lane 硬件上 `__shfl_xor_sync(mask=0xffffffff)` 的活跃掩码语义、`fp32_router_gemm` width=32 shuffle 的正确性、`minimax_reduce_rms` Lamport 轮询在高并发/抢占下的活性、`situ_and_mul_quant` 在 104 AP 上的 grid 尾波代价、ngram 逐项取模的数值边界。
- **代码内不一致/风险**：`topk_softmax_kernels.cu:332-336` 的 PDL 调用缺 `!defined(USE_MACA)` 守卫（对比 `topk_softplus_sqrt`、`grouped_topk`、`fp32_router_gemm`、`minimax_reduce_rms` 均有）；`activation_kernels.cu` 的 `SM_COUNT=132` 与 `minimax_reduce_rms` 的 `nranks` 白名单属硬编码；`selective_scan.h:175` 的 `__CUDA_ARCH__ >= 800` BFloat16 Converter 特化依赖 MACA 兼容 arch 号；`attention_kernels.cuh` 虽在 MACA 树中但未被任何 TU 引用，其 `WARP_SIZE=32` 归约若未来接入需按 64-lane 重审。
- **跨卡**：KV cache/量化内核见 [vLLM-metax csrc 量化与 KV Cache 内核](vllm-metax-csrc-quantization-and-kv-cache-kernels.md)；平台层调度与 Python 分派见 [vLLM-metax Python 平台、Attention/MoE 与量化分派](vllm-metax-python-platform-attention-moe-and-quant-dispatch.md)。
