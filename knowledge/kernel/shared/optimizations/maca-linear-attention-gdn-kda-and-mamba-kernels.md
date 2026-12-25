---
type: Optimization
title: 'MACA 线性注意力与 SSM 内核：GDN/KDA chunk-scan、W-panel 分相、C500/C600-U 相反调参与 causal conv 环形交换'
description: 'mcoplib@39511c53 + sglang@1c1ca8ba + vLLM-metax@2b99eff7 的 chunk-scan 内核深挖：mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu 的 kC500DeviceImage(xcore1000||1008) 与 Bv=32&&Ragged&&StateBf16 才启用的 half-W panel 两相投影、kKStride=132/kResStride=68 的 bank 方程、寄存器驻留 FP32 状态；triton_sglang_chunk_delta_h 的 C500 ticket 配置与 H=12 packed 在 C500 用 BV32 而 C600-U 回退 BV64 的相反行为；xcore1000 KDA 白名单与 inter-solve 单配置、KDA gate/chunk cumsum C500 低 SMEM 配置、chunk intra 子块 C600-U 读一次重排；triton_causal_conv1d prior-token 环、sglang 环形 SMEM exchange 与 vLLM selective_scan float2 (a,b) 仿射扫描；vLLM fused_kda_decode 未编入/32-lane 假设；status draft，无上机复测。'
tags:
- task.optimization
- task.design
- task.validation
- topic.attention
- topic.operators
- topic.performance
- topic.memory
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mcoplib-chunk-gated
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L44-L103
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: mcoplib-chunk-projection
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L530-L708
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: mcoplib-chunk-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L893-L1071
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: mcoplib-chunk-launch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L1224-L1318
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: mcoplib-chunk-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L1322-L1378
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: mcoplib-chunk-header
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/include/chunk_gated_delta_rule_fwd_h.h#L9-L49
  locator: include/chunk_gated_delta_rule_fwd_h.h
  role: header
- key: mcoplib-kda-xcore
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py#L15-L171
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py
  role: implementation
- key: mcoplib-kda-inter
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py#L44-L180
  locator: mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py
  role: implementation
- key: mcoplib-kda-triton
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L80-L99
  locator: mcoplib/triton_kda.py
  role: implementation
- key: mcoplib-kda-gla-config
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L223-L252
  locator: mcoplib/triton_kda.py
  role: implementation
- key: mcoplib-kda-gate-config
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L320-L458
  locator: mcoplib/triton_kda.py
  role: implementation
- key: mcoplib-chunk-delta-h
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L1-L69
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
- key: mcoplib-chunk-delta-h-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L818-L1020
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
- key: mcoplib-chunk-intra
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_intra_token_parallel.py#L1-L164
  locator: mcoplib/triton_sglang_chunk_intra_token_parallel.py
  role: implementation
- key: mcoplib-causal-conv1d
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_causal_conv1d_fwd.py#L11-L20
  locator: mcoplib/triton_causal_conv1d_fwd.py
  role: implementation
- key: mcoplib-causal-conv1d-body
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_causal_conv1d_fwd.py#L120-L330
  locator: mcoplib/triton_causal_conv1d_fwd.py
  role: implementation
- key: mcoplib-causal-conv1d-policy
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_causal_conv1d_fwd.py#L849-L915
  locator: mcoplib/triton_causal_conv1d_fwd.py
  role: implementation
- key: mcoplib-fused-recurrent
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_recurrent_gated_delta_rule.py#L435-L590
  locator: mcoplib/triton_fused_recurrent_gated_delta_rule.py
  role: implementation
- key: mcoplib-kda-intra-cuda
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/attention/chunk_kda_fwd_intra_token_parallel.cu#L15-L100
  locator: op/sglang/csrc/attention/chunk_kda_fwd_intra_token_parallel.cu
  role: implementation
- key: vllm-kda-decode
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu#L16-L101
  locator: csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu
  role: implementation
- key: vllm-kda-decode-body
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu#L500-L600
  locator: csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu
  role: implementation
- key: vllm-kda-bindings
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/torch_bindings.cpp#L565-L573
  locator: csrc/libtorch_stable/torch_bindings.cpp
  role: implementation
- key: mcoplib-kda-cmake
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L70-L78
  locator: CMakeLists.txt
  role: supporting
- key: mcoplib-kda-cmake-list
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L254-L260
  locator: CMakeLists.txt
  role: supporting
- key: mcoplib-kda-decode-compiled
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/kimi_k3/fused_kda_decode_kernel.cu#L88-L110
  locator: op/vllm/kimi_k3/fused_kda_decode_kernel.cu
  role: implementation
- key: mcoplib-kda-decode-lane
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/kimi_k3/fused_kda_decode_kernel.cu#L540-L580
  locator: op/vllm/kimi_k3/fused_kda_decode_kernel.cu
  role: implementation
- key: vllm-cmake
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/CMakeLists.txt#L210-L238
  locator: CMakeLists.txt
  role: supporting
- key: vllm-selective-scan
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/mamba/selective_scan_fwd.cu#L25-L66
  locator: csrc/libtorch_stable/mamba/selective_scan_fwd.cu
  role: implementation
- key: vllm-selective-scan-dispatch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/mamba/selective_scan_fwd.cu#L401-L438
  locator: csrc/libtorch_stable/mamba/selective_scan_fwd.cu
  role: implementation
- key: sglang-causal-conv
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh#L135-L262
  locator: python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh
  role: implementation
aliases:
- chunk_gated_delta_rule_fwd_h_native
- kC500DeviceImage xcore1000 xcore1008
- half-W panel C500 Bv32 Ragged StateBf16
- triton_sglang_chunk_delta_h C500 ticket
- glm53_flash_recurrent_kernel xcore1000
- chunk_kda_fwd_kernel_inter_solve_fused
- chunk_kda_fwd_kernel_intra_subchunk C600-U
- triton_causal_conv1d_fwd C500 C600 num_warps
- selective_scan_fwd float2 BlockScan
- fused_kda_decode 未编译 32-bit mask
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: c500-native-w-panel
  kind: code
  section: Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-chunk-gated
  - mcoplib-chunk-projection
  - mcoplib-chunk-kernel
  - mcoplib-chunk-launch
  - mcoplib-chunk-host
  - mcoplib-chunk-header
  note: kC500DeviceImage 仅在 __MACA_ARCH__==1000||1008 时为 true；native kernel 仅在 Bv==32 && kC500DeviceImage && Ragged && StateBf16 时启用 kHalfWPanel（w_panel 从 64×132 降为 32×132，投影分 w_phase=0/1 两相，wave_m==w_phase 的 wave 才读当前相 W）；其他组合（H8 FP32-state、Bv=64、Bv=16）保留全 W panel。状态以 NativeF32x4 state_reg[2][2][kNV] 寄存器驻留、每 chunk 快照到 BF16 state_bf16[kKStride]；kKStride=kK+4=132、kResStride=kBV+4=68 为 bank 冲突 padding；host 侧 block_v 默认 K=V=128→64 否则 32，cu_seqlens 要求 B==1，K<=256，use_exp2 与 scalar g 互斥；另对 xcore1000/1008 的 tail-free H8 提供 128 线程 Bv=16 启动（grid=(8, sequences*heads)）。
- id: triton-gdn-delta-h-dispatch
  kind: code
  section: Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-chunk-delta-h
  - mcoplib-chunk-delta-h-dispatch
  - mcoplib-fused-recurrent
  note: triton_sglang_chunk_delta_h 的 K=V=128 启动按形状与设备分派：C500(xcore1000/1008) T64/H64 精确形状改 block_v=32,num_warps=2；C500 ticket 列表给出 H8 短 T(1,4,17,19)→(16,4)、H8 N>1 长序列列表→(32,4)、H64 短 T→(32,2)，仅 xcore1000/1008 生效；H=12 packed T=8192,N=4,H=Hg=12 在 C500 走 _chunk_gated_delta_rule_fwd_kernel_h_k128_fused BV=32，而 C600-U 回归 BV=64 通用 kernel（源码注释“opposite performance behavior”）；N1/H8 k128_fused 在 C500 T=8192 时用 BV=16（否则 BV=32）；tail-free 路径要求所有序列长度整除 BT=64 并对 NT 分桶；fused_recurrent_gated_delta_rule 的 packed decode 另按“measured C600 configuration”选 load_order/grouped value heads（H8/HV24 TP2 用 BV=16/grouped）。
- id: kda-xcore-and-configs
  kind: code
  section: Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-kda-xcore
  - mcoplib-kda-inter
  - mcoplib-kda-triton
  - mcoplib-kda-gla-config
  - mcoplib-kda-gate-config
  - mcoplib-chunk-intra
  - mcoplib-kda-intra-cuda
  note: xcore1000 白名单（mcExtDeviceGetAttribute 6/7 拼 xcoreNNNN）只接受 xcore1000/xcore1008 的 GLM5.3 KDA 6-step recurrent kernel（BV=32/PRECOMPUTED/UNROLL=1 的 n2 特化）；inter_solve_fused 在 arch==80(maca) 时只保留单一 config BK=32,BV=64,num_warps=2,num_stages=4，其余后端 4 组 num_warps=1。triton_kda 的 chunk_gla 对 C500 用 static 零 spill 配置（H8 T>=1024→BK64/BV128/w4/s4；H8 T<=BT→BV32/w8/s4；H8/H64→BV64/w4/s3），gate cumsum 搜索空间 C500 用 BS∈(16,32)、其他 (32,64)，并给出 H8 T>=1024→BS64/w2/s3、H8→BS16/w8/s3、H64 T==1→BS16/w1/s4、H64→BS16/w2/s3 的固定配置。chunk intra：mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py 是 C600-U 的 sub-chunk(BC=16) 读一次重排（把 Aqk/Akk 合成一次 [32,128]×[128,16] tl.dot，allow_tf32=False）；mcoplib 的同名 CUDA kernel 用 8 warps × 32-lane 逻辑、SMEM qg/kg/kbg[BC][PADK] 的 token-parallel 版本。
- id: causal-conv1d-and-ssm-scan
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-causal-conv1d
  - mcoplib-causal-conv1d-body
  - mcoplib-causal-conv1d-policy
  - vllm-selective-scan
  - vllm-selective-scan-dispatch
  - sglang-causal-conv
  note: mcoplib triton_causal_conv1d_fwd 在 chunk_offset==0 从 conv_states 读前 width-1 个 tap 并用本 chunk 更新 conv_state，chunk_offset>0 直接从 x 的 token_offset-1/2/3 读 prior tokens（不重写 state）；C500(xcore1000/1008) 启动策略：max_seq_len<=32→BM8/BN256/w4，dim==24576&&max_seq_len<=64→BM16/BN256/w2，其余→BM32/BN512/w4，非 C500 一律 BM32/BN512/w2，num_stages=2。sglang sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh 用 kChunkSize=kNThreads*kNElts、kSmemExchangeSize=kNThreads*kNBytes*kNElts（bf16 128 线程=2048 B）的 smem_exchange 环形交换跨 chunk 的 kWidth-1 tap。vLLM selective_scan_fwd 把递推 h_t=a_t*h_{t-1}+b_t 写成 float2 结合运算 (a2a1,a2b1+b2)，用 cub::BlockScan<float2, kNThreads, BLOCK_SCAN_WARP_SCANS>；按 seqlen 选 (64,4)/(64,8)/(64,16)/(128,16)，kSmemSize=kSmemIOSize+BlockScan TempStorage，再叠加 kNRows*MAX_DSTATE*float2（2048 B），>=48 KiB 时 cudaFuncSetAttribute opt-in。
- id: vllm-kda-decode-uncompiled
  kind: code
  section: 源码证据（固定 HEAD）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-kda-decode
  - vllm-kda-decode-body
  - vllm-kda-bindings
  - vllm-cmake
  - mcoplib-kda-cmake
  - mcoplib-kda-cmake-list
  - mcoplib-kda-decode-compiled
  - mcoplib-kda-decode-lane
  note: vLLM-metax 的 fused_kda_decode 声明/注册全部包在 #ifdef VLLM_ENABLE_FUSED_KDA_DECODE 下（vLLM-metax/csrc/libtorch_stable/torch_bindings.cpp:565-573,893-895；vLLM-metax/csrc/libtorch_stable/ops.h:389-401），但 CMakeLists 与构建脚本未定义该宏且 VLLM_STABLE_EXT_SRC 未列入 vLLM-metax/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu（vllm-cmake：vLLM-metax/CMakeLists.txt:210-238），故 vLLM-metax 默认构建不编译、不注册。注意 mcoplib 的同名拷贝相反：mcoplib/CMakeLists.txt:70-78 在 USE_MACA 下定义 VLLM_ENABLE_FUSED_KDA_DECODE 且 mcoplib/CMakeLists.txt:257 把 mcoplib/op/vllm/kimi_k3/fused_kda_decode_kernel.cu 加入 VLLM_EXT_SRC，故会编译并注册；mcoplib 版已把 cp_async_cg_16b 改为 global→register→shared 的 float4 同步拷贝、commit 改 __threadfence_block()、wait 改 __syncthreads()（mcoplib/op/vllm/kimi_k3/fused_kda_decode_kernel.cu:88-110）。两版 kernel 仍以 kWarps=kThreads/32=8、lane=tid&31、warp=tid>>5、__shfl_xor_sync(0xffffffffu,...) 32-lane 掩码与 __syncwarp() 假设编写（vLLM 版并用原始 cp.async.cg.shared.global 内联 PTX）；在 64-lane wave 的 MACA 上 lanes 32-63 不参与规约/同步（mcoplib/op/vllm/kimi_k3/fused_kda_decode_kernel.cu:540-580）。
---

# MACA 线性注意力与 SSM 内核

## 核心结论与范围

- 本卡覆盖三条线性注意力/SSM 路径：① mcoplib 的手写 CUDA GDN chunk-state kernel（`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu`，K=V=128、BT=64、FP32 状态寄存器驻留）；② mcoplib 的 Triton FLA 派生 kernel（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py`、`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py`、`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py`、`mcoplib/mcoplib/triton_kda.py`、`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py`、`mcoplib/mcoplib/triton_fused_recurrent_gated_delta_rule.py`、`mcoplib/mcoplib/triton_causal_conv1d_fwd.py`）；③ sglang/vLLM-metax 的 Mamba/SSM causal conv 与 selective scan（`sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh`、`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu`）及 vLLM 的 `fused_kda_decode`。
- 两条最重要的分派事实：
  1. **C500 专属 half-W panel**：手写 GDN kernel 的 `kC500DeviceImage` 只在 `__MACA_ARCH__==1000 || 1008` 为真，且 half-W panel 还要 `Bv==32 && Ragged && StateBf16` 同时成立（`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-51`、`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:928-933`）。H8 FP32-state、Bv=64、Bv=16 均保留全 W panel。
  2. **C500 与 C600-U 的相反调参**：`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:58-69` 明确写“packed H=12 specialization has opposite performance behavior on C500 and C600-U”；C500 用 `_is_metax_c500`（设备名 + C500）门控 `k128_fused BV=32`，C600-U 回归通用 `BV=64`（`:875-916`）。
- 与既有卡关系：跨芯片/宏分派见 [cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)；更广的 scan/前缀背景（Blelloch、CUB BlockScan、三仓 GDN 分解）见 [maca-scan-prefix-and-linear-attention-pipelines](maca-scan-prefix-and-linear-attention-pipelines.md)；硬件资源见 [c500](../../../metax/hardware/guides/c500.md)；warp32 移植陷阱见 [nvidia-gated-dead-code-and-warp32-porting-traps](../runbooks/nvidia-gated-dead-code-and-warp32-porting-traps.md)。
- 范围边界：所有结论来自固定 HEAD 源码与注释，未在本卡上机跑 KDA/GDN/conv/scan 正确性或性能；注释中“反超/回退”均指提交者测量，本卡不外推。

## Shape-Regime 切换表

### 1) 手写 GDN chunk-state kernel（`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu`）

| 条件 | 模板实例 / 启动 | 关键配置 | 出处 |
|---|---|---|---|
| 通用（默认） | `chunk_delta_native_kernel<Streaming=false, Pool=true, Gqa, Exp2, UseG, Ragged, StateBf16, SaveNewValue, Bv=64, IndexT, TailFreeRagged, Threads=256>`；grid `(kV/64=2, sequences*heads)` | 256 线程 = 4 waves；`wave=threadIdx.x>>6`、`lane=threadIdx.x&63`、`wave_m=wave>>1`、`wave_n=wave&1` | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:992-995`、`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:1259-1314` |
| K/V 非 128 | host `resolved_block_v = block_v.value_or(K==128&&V==128 ? 64 : 32)`；generic CUDA `chunk_delta_generic_kernel` 兜底（K<=256、任意 V、dense B>1、fp16/bf16/fp32） | `chunk_gated_delta_rule_fwd_h` 入口做 shape/dtype 校验后按覆盖谓词选 native 或 generic | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:1345-1371`、`mcoplib/include/chunk_gated_delta_rule_fwd_h.h:26-49` |
| C500 + Bv=32 + Ragged + StateBf16 | `kHalfWPanel=true`；`w_panel` 只开 `(kBT/2)*kKStride`；投影循环 `w_phase=0/1`，`wave_m==w_phase` 的 wave 消费当前相 | 启动仍 256 线程/Bv=32 模板（`MCOPLIB_LAUNCH(NV=32, ...)`）；两相间靠 `__syncthreads()` 保护复用 | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:624-680`、`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:928-932` |
| xcore1000/1008 + H8 tail-free 精确形状 | `use_c500_perm_bv16` 路径：`grid=(kV/16=8, sequences*heads)`、128 线程；模板 `Bv=16, Threads=128, TailFreeRagged=true/false` | 两 wave（wave_m∈{0,1}），state_bf16 用 dense `kBT*kK` K 行（无 132 padding），Hgemm C-fragment 顺序 + 4 次 perm | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:1224-1258`、`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:915-926`、`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:536-548` |
| 标量 gate `g` vs 通道 gate `gk` vs `use_exp2` | host switch 把 `(gqa∈{0,1}, exp2∈{0,1}, ragged∈{0,1}, state_bf16∈{0,1})` 映射到 16 个 `which` 或 8 个 `which_scalar`；`save_new_value` 决定模板 bool | `use_exp2` 只适用于 `gk`，与 scalar `g` 互斥；scalar-g 时 `delta = g[last]-g[row]` 后 `exp` 写入 `decay_panel[0..BT)` 复用 | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:1288-1314`、`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:709-720` |
| 可变长（Ragged） | `full_chunks = tokens/BT` 全部走 `FullChunk=true` 特化；末 1..63 行最多一次 `FullChunk=false`（`row_max = tail_rows-1`，越界行按 `row_max` clamp） | 热路径无 branch；tail 只损失一次 mask | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:1034-1071` |

### 2) Triton GDN chunk delta-h（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py`）

| 设备 / 形状 | 选中 kernel | 启动（BV, warps） | 出处 |
|---|---|---|---|
| xcore1000/1008 `B=1,T=64,N=1,NT=1,H=Hg=64,K=V=128`, exp2, gk, fp32 state `(64,64,128,128)` | generic `chunk_gated_delta_rule_fwd_kernel_h_blockdim64` 分支前改写配置 | `block_v=32, num_warps=2` | `mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:818-834` |
| C500 ticket（H8 `K=V=128`）：短 T∈{1,4,17,19}（N=1,NT=1） | generic blockdim64 | `(16,4)` | `:839-873` |
| C500 ticket（H8）：N>1 长序列精确列表（8192×N=2/3/4、8164、8130、8170、5056、8177、8141、8133、8148、8149、5092 等） | generic / tail-free（`use_c500_h8_tailfree_bv32 = H==8 && N>1`） | `(32,4)` | `:853-873` |
| C500 ticket（H64）：短 T∈{1,13,17,19,36,41,49}（N=1,NT=1） | generic blockdim64 | `(32,2)` | `:864-873` |
| C500 + `T=8192,N=4,H=Hg=12,K=V=128,gk,bf16`（packed H12） | `_chunk_gated_delta_rule_fwd_kernel_h_k128_fused`，grid `(4, N*H)` | `BV=32`，`NT_BUCKET=0/1/2`（NT<=32/<=128/else），`num_warps=4,num_stages=1` | `:875-916` |
| C600-U 同 H12 形状 | 不走 fused；保留 generic `chunk_gated_delta_rule_fwd_kernel_h_blockdim64` | `BV=64,w4,s1` | `:875-916`、`:1020-1060` |
| `K=V=128,N=1,H=8,gk` 且 `NT==1 && T<=64` | `_chunk_gated_delta_rule_fwd_kernel_h_k128_single_chunk`，grid `(2,H)` | 4 warps, 1 stage | `:918-950` |
| 同 K128 N1 H8 长序列 | `_chunk_gated_delta_rule_fwd_kernel_h_k128_fused` | C500 T=8192 → BV=16（暴露 64 个 V tile/head 以填满 104 AP）；否则 BV=32 | `:952-980` |
| `K=V=128` 且所有序列长度整除 BT=64 | `_chunk_gated_delta_rule_fwd_kernel_h_k128_tailfree`（去掉 boundary_check，状态转置 [64,BV] 免 `tl.trans`） | `BV=block_v`（或 C500 H8 BV32），4 warps | `:985-1020` |

### 3) KDA / GLA Triton 配置（`mcoplib/mcoplib/triton_kda.py`、xcore1000 模块、inter/intra）

| 模块 | C500（xcore1000/1008，arch==80） | 其他后端 / C600-U |
|---|---|---|
| `chunk_gla_fwd_o_gk` | static 零 spill 配置：`H=8,T>=1024 → BK64/BV128/w4/s4`；`H=8,T<=BT → BK64/BV32/w8/s4`；`H=8` 其余 → `BK64/BV64/w4/s3`；`H=64 → BK64/BV64/w4/s3`（仅 `(K,V,BT)=(128,128,64)`） | autotune 网格 `BK∈{32,64} × BV∈{64,128} × warps∈{2,4,8} × stages∈{2,3,4}`（`mcoplib/mcoplib/triton_kda.py:89-99`、`:223-238`） |
| `kda_gate_chunk_cumsum` | 搜索 `BS∈(16,32)`；固定配置 `H=8,T>=1024→BS64/w2/s3`；`H=8→BS16/w8/s3`；`H=64,T==1→BS16/w1/s4`；`H=64→BS16/w2/s3` | `BS∈(32,64)`；warps `(2,4,8)`（`mcoplib/mcoplib/triton_kda.py:320-327`、`:429-444`） |
| `chunk_kda_fwd_kernel_inter_solve_fused` | 单一 config `BK=32,BV=64,cpasync/unroll,num_warps=2,num_stages=4`（绕过 autotune） | 4 组 default config：`(BK32,BV128)`、`(BK32,BV16)`、`(BK64,BV64)`、`(BK64,BV32)`，均 `num_warps=1,num_stages=4`（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:109-143`） |
| `glm53_flash_recurrent_kernel`（6-step KDA decode） | 仅 `is_supported_xcore` ∈ `{xcore1000,xcore1008}` 走该模块；n2 特化 `BV=32,PRECOMPUTED=True,UNROLL=1` | 其他 arch 在父模块走既有 `triton_fused_sigmoid_gating_delta_rule_update`（`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:15-37`、`:99-114`） |
| `chunk_kda_fwd_kernel_intra_subchunk` | 通用语义（不按 arch 门控；头注释写 C600-U） | `BC=16` 子块、`BH=1,num_warps=4`；`tl.dot(..., allow_tf32=False)`（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:95-107`、`:153-164`） |
| CUDA `chunk_kda_fwd_kernel_intra_token_parallel_kernel` | 8 warps × `lane=tid&31`（32-lane 逻辑，在 64-lane wave 上为半波语义）；SMEM `qg/kg/kbg[BC][PADK]` | token-parallel（`mcoplib/op/sglang/csrc/attention/chunk_kda_fwd_intra_token_parallel.cu:34-94`） |

## 硬件约束方程与单轮迭代时序

### 手写 GDN native kernel 的 SMEM / 寄存器方程

以 `BT=64, K=V=128, kKStride=132, kResStride=68`（`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:71-92`）：

- `state_bf16` 元素数 `kStateBf16Elems = max(Bv*kKStride, kKTileElems)`，其中 `kKTileElems = (Bv==16) ? kBT*kK : kBT*kKStride`（`:922-926`）。字节 = `2 * kStateBf16Elems`：Bv64 = `2*64*132 = 16,896 B`；Bv32 = 仍取 `kBT*kKStride=8448` → `16,896 B`；Bv16 = `2*64*128 = 16,384 B`。
- `residual_panel = Bv * kResStride * 2 B`：Bv64 → `64*68*2 = 8,704 B`；Bv32 → `4,352 B`；Bv16 → `2,176 B`。
- `w_panel = (kHalfWPanel ? 32 : 64) * 132 * 2 B`：全 panel `16,896 B`；C500 half-W `8,448 B`。
- `decay_panel[kK]` = `128*4 = 512 B`。
- 合计（近似，未计对齐/编译器静态开销）：Bv64 全 panel ≈ `16,896+8,704+16,896+512 = 43,008 B`（~42.0 KiB）；C500 Bv32 half-W ≈ `16,896+4,352+8,448+512 = 30,208 B`（~29.5 KiB）；Bv16 128 线程 ≈ `16,384+2,176+16,896+512 = 35,968 B`（~35.1 KiB）。均低于 C500 `shared_memory_per_block=65536 B`（见 [c500](../../../metax/hardware/guides/c500.md)）。
- **bank 方程**：`kKStride=132` 的注释给出半字步长 S 时 lane 组间隔 `4*S/2 = 2*S` word，`S=132 → 2*S=264 ≡ 8 (mod 32)`，使 4 个 lane 组铺满 32 bank 而非坍缩到 2 个；8-byte 访问按 `S/2=66 ≡ 2 (mod 4)` 对 16 lane 取 16 个不同值（`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:83-92`）。`kResStride=68` 使行步长 34 word，`68` 方案优于 `72`（后者只到 8 个 bank；`:79-82`）。
- **寄存器状态**：`NativeF32x4 state_reg[2][2][kNV]`（`Bv==16` 时 kNV=1，Bv32 时 kNV=1，Bv64 时 kNV=2），每线程 `2*2*kNV*4` 个 FP32（Bv64=16 regs/thread）；投影/递推后先 BF16 舍入写入 `state_bf16` 快照，h 输出也从这个 padded panel 以 16-byte 连续 store 写出（避免直接寄存器 scatter 导致每 warp 16 cache line、作者记录慢 15.6%；`:590-615`）。
- **W 投影 MMA**：每 W 相内 `ki=0..7`、`mi=0..1`、`ni=0..kNV-1`，调用 `__builtin_mxc_mma_16x16x16bf16(af[mi], bf[ni], projection[mi][ni])`（`:650-675`）；half-W 时只有 `wave_m == w_phase` 的 2 个 waves 工作，另一 2 个 waves 在屏障处等待，故投影并行度减半但 SMEM 减半、能容纳更多 CTA/降低 bank 压力。
- **单 chunk 时序（ASCII，Bv=64 全 panel）**：

```
[BF16 snapshot: 2x2xN states -> state_bf16 rows; 64x132]
[W copy: 64*128/(256*8)=4 vectors/thread -> w_panel (split 8B stores)]
   __syncthreads()
[h store: Bv*16/Threads = 4 x 16B stores from state_bf16 -> h]
[Projection: 8 ki x (2 mi load A, kNV load B) x kNV x MMA   (half-W: 2 phases, wave_m==phase)]
   loops: for w_phase in {0,1} (or {0}):
            if phase==1: refill w_panel with rows 32..63; __syncthreads()
            if wave_m==w_phase: 8 x (2x kNV MMAs)
            __syncthreads()
[Reuse state_bf16 as K tile: copy k_c[64x128] -> state_bf16]
[Residual/decay: scalar g -> decay_panel[0..63]; gk -> per-token*K decay; residual panel]
[Recurrent update: state_reg = decay*state_reg + u - projection ... (register FMA)]
[In-place state store back to pool slot (bf16 or fp32)]
```

### Triton / CUDA 单轮与资源方程

- **`triton_sglang_chunk_delta_h`**：`prepare_chunk_indices/offsets/is_tail_free` 用 4-entry tensor-identity cache（`:98-128`），避免每次 launch 触发 `.item()` 同步；`NT_BUCKET` 按 `NT<=32`/`<=128`/else 分 3 桶（`:911`、`:975`、`:1017`），使编译期常量 NT 范围有限；`BV=16` 的 C500 H8/T8192 说明注释“BV32 只有 32 CTAs，104 AP 填不满；BV16 给出 64 独立 V tile/head”（`:953-956`）。C500 ticket 长序列 H8 N>1 启用 tailfree 变体（`use_c500_h8_tailfree_bv32 = H==8 && N>1`），把状态转置为 `[64,BV]` 省掉循环内 `tl.trans`（`:1-22`、`:867-873`）。grid 均为 `(cdiv(V,BV), N*H)`；`T64/H64` 改写为 `BV=32,w=2` 是为了降状态占用（`:818-834`）。
- **inter_solve_fused（KDA）**：`b_q`/`b_k`/`b_g` 为 `[BC,BK]`，`BK=32,BV=64` 的 C500 单配置 `num_warps=2,num_stages=4`；对比默认 `num_warps=1` 的四组配置，C500 依赖更高 warp 并发填 AP（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:109-143`）。`_check_platform` 把 `maca` 后端映射为 `cuda` 设备库（`:47-52`），而 TB 判据直接用 `get_current_target().backend == "maca" and arch == 80`（`:54-63`）——capability 80 是 MACA 兼容号，不是 NVIDIA SM80。
- **KDA intra sub-chunk（C600-U）**：一个 program 负责 ≤BC 行的对角子块。把 `2^(g_i-g_j)` 精确拆为 `2^(g_i-g0) * 2^-(g_j-g0)`（`g0` 为子块首行）；`b_dp=exp2(g_i-g0)`、`b_dm=1/b_dp`，随后把 `qg` 与 `kbg` 沿 M 维 `tl.join` 成 `[2*BC,BK]` 与 `kg^T[K,BC]` 做一次 `[32,128]x[128,16]` dot（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:87-107`）。相比 token-parallel 版本，读 q/k/g/beta 每行一次（头注释称旧版对 k_j/g_j 约 8.5× 冗余重读，占 86% 流量）；代价是 `1/b_dp` 在大负 `g_i-g0` 时可能溢出，头注释要求数值范围校验（`:1-17`）。CUDA 版 `mcoplib/op/sglang/csrc/attention/chunk_kda_fwd_intra_token_parallel.cu` 用 8 warps × 32-lane 逻辑、每 warp 以 `group=lane>>3, col0=lane&7` 扫 16 个 K 元素并用 `lane8_sum`（`__shfl_xor_sync` 4/2/1）求 8-lane 组内和（`:15-18`、`:59-93`）。
- **Mamba/SSM causal conv**：
  - mcoplib `mcoplib/mcoplib/triton_causal_conv1d_fwd.py` 的 `_causal_conv1d_fwd_kernel` 中 `state_len = KERNEL_WIDTH-1`；`chunk_offset==0` 时用 `has_initial_states` 决定从 `conv_states` 读后 `state_len` 个 tap 还是置零，并由该 program 写回新 `conv_state`；`chunk_offset>0` 时直接读 `x` 的 `token_offset-1/-2/-3` 位置（带 `.ca` cache modifier）作为 prior tokens（`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:120-156`、`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:273-303`）。权重按 `KERNEL_WIDTH` 预读到寄存器 `w_col0..3`（`:317-327`），循环内逐 token 累加 `matrix_x*matrix_w`（`:329-361`）。它没有跨 chunk 的 SMEM 环，而是把 `kWidth-1` 个 tap 直接存回/读自 `conv_states` 或全局 `x`。
  - sglang `sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh` 则在单 kernel 内用 SMEM 环：`kChunkSize = kNThreads*kNElts`、`kSmemExchangeSize = kNThreads*kNBytes*kNElts`、`kSmemSize = kSmemIOSize + kSmemExchangeSize`（`sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh:135-163`）；每次 chunk load `2*kNElts`（当前 + 前一 chunk 尾），`smem_exchange[kNThreads-1]` 接收上一次的尾元素，`x_vals_load[0] = smem_exchange[tidx>0?tidx-1:kNThreads-1]`（`:215-262`）；bf16 128 线程时 `kSmemExchangeSize = 128*2*8 = 2,048 B`。这是“有限记忆状态携带”的范例：跨 chunk 依赖仅前 `kWidth-1` 个输入，不必重读 global。
  - vLLM `vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu` 的 `Ktraits`：`kMinBlocks = kNThreads < 128 ? 5 : 3`、`kNElts = kNBytes==4 ? 4 : min(8,kNItems)`、`scan_t = float2`、`BlockScanT = cub::BlockScan<float2, kNThreads, BLOCK_SCAN_WARP_SCANS>`、`kSmemSize = kSmemIOSize + sizeof(BlockScanT::TempStorage)`（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:25-66`）；`smem_running_prefix` 位于 `smem_ + kSmemSize`，每 state 追加 `kNRows*MAX_DSTATE*sizeof(float2)`（1×256×8 = 2,048 B），当 `kSmemSize >= 48 KiB` 时 host 调 `cudaFuncSetAttribute(..., MaxDynamicSharedMemorySize, kSmemSize)`（`:401-417`）。host 分派：cache_enabled&&block_size==1024 → `<64,16>`；`seqlen<=256 → <64,4>`；`<=512 → <64,8>`；`<=1024 → <64,16>`；否则 `<128,16>`（`:425-438`）。递推以 `(a,b)` 结合律写成 `float2` 前缀：`(a2,b2)∘(a1,b1) = (a2*a1, a2*b1+b2)`，因此 BlockScan 一次扫完整块，跨 chunk 用 `running_prefix` 续接。

## Trick 五问速记

| Trick | 省什么 | 代价/前提 | 适用与反例 |
|---|---|---|---|
| C500 half-W panel（Bv32+Ragged+StateBf16 两相投影） | `w_panel` 32 KiB→16 KiB（64×132 bf16 → 32×132 bf16），降低 SMEM/bank 压力 | 投影并行度减半（仅 `wave_m==phase` 的 2 waves 工作），需两次 `__syncthreads` 与 refill | 仅 `kC500DeviceImage && Bv==32 && Ragged && StateBf16`；H8 FP32-state、Bv64、Bv16 保留全 panel；误扩到其他组合需重测 |
| 寄存器驻留 FP32 状态 + BF16 快照面板（`state_reg[2][2][kNV]`） | 免 FP32 SMEM state panel；投影 B 与 h 写出都走同布局快照 | `kKStride=132`/`kResStride=68` padding 与 bank 方程强耦合；Bv16 需转置 4×4 局部 tile | 适用于 K=V=128；Bv16 用 dense K 行（无 132 padding），其他 Bv 保留 padded 布局；不适用于 K>256 |
| C500/C600-U 相反调参（H12 packed BV32 vs BV64；C500 ticket） | C500 用 `k128_fused BV=32` 与 `k128_long_bv=16` 填满 104 AP；短序列用小 BV/多 warp 降尾延迟 | 形状/设备白名单硬编码（精确 T/N/H 列表 + `MetaX C500` 设备名）；C600-U 同路径反而回退，不能统一配方 | 仅 `_is_metax_c500` 或 `_get_maca_arch ∈ {xcore1000,xcore1008}`；xcore1600 等新 arch 默认走通用 BV64；新增 SKU 必须重测 |
| KDA intra 子块读一次重排（`tl.join` 合并 qg/kbg 为 [2BC,K] 一次 dot） | 每 q/k/g/beta 行只读一次（旧 token-parallel 约 8.5× 冗余 k/g 读，86% 流量）；一次 [32,128]×[128,16] 提高 M 利用率 | `1/2^(g_j-g0)` 可能溢出（需范围校验）；只写对角块，inter-solve 仍需另一 kernel；`allow_tf32=False` 保 FP32 Akk 精度 | 头注释针对 C600-U；旧 CUDA token-parallel 与 triton 旧 token-parallel 仍在；不要把子块版结果当整块 Aqk/Akk |
| causal conv 的 SMEM 环 / prior-token 直读 | sglang 环用 `kSmemExchangeSize=kNThreads*kNBytes*kNElts`（2048 B）在块内传递 `kWidth-1` 个 tap，免重读 global；mcoplib chunk_offset>0 直接读 `x[token_offset-1..3]` 免更新 state | `kWidth<=kNElts` 静态断言；mcoplib 路径依赖相邻 chunk 的 x 已落盘/可见；跨 chunk 并行时依赖顺序由 chunk_offset 网格决定 | 适用于 depthwise conv width 2..4；宽卷积或非相邻依赖不适用；mcoplib 只在 `width==4 && conv_states!=None` 走 optimized kernel，否则回落 `causal_conv1d_fn` |

## 源码证据（固定 HEAD）

| 仓库 @ SHA | 文件与行号 | 证明内容 |
|---|---|---|
| mcoplib `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-103` | `kC500DeviceImage`（1000/1008）；`kResStride=68`/`kKStride=132` bank 论证；K=V=128,BT=64,kThreads=256 |
| 同上 | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:530-708` | BF16 状态快照、`kHalfWPanel`/`kWPanelRows`、两相投影、`mma_16x16x16bf16` 调用、g 的 decay_panel 复用 |
| 同上 | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:893-1071` | `chunk_delta_native_kernel` SMEM 声明、kHalfWPanel 条件、wave/lane 映射、Ragged FullChunk 特化 |
| 同上 | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:1224-1318` | xcore1000/1008 的 Bv16 128 线程启动；16/8 路 `which` 模板 switch |
| 同上 | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:1322-1378` | host shape 校验：block_v 默认 64/32、K<=256、cu_seqlens 要求 B==1、exp2 与 g 互斥 |
| 同上 | `mcoplib/include/chunk_gated_delta_rule_fwd_h.h:9-49` | 公开/预分配入口与 coverage 谓词声明（generic 兜底范围） |
| 同上 | `mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:15-171` | mcExtDeviceGetAttribute 6/7 → xcore 字符串；白名单 xcore1000/1008；6-step KDA 更新与 n2 特化 |
| 同上 | `mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:44-180` | maca arch==80 判据；C500 单配置 BK32/BV64/w2/s4；默认 4 配置 w1 |
| 同上 | `mcoplib/mcoplib/triton_kda.py:80-99`、`mcoplib/mcoplib/triton_kda.py:223-252` | `_IS_XCORE1000_OR_1008`；GLA autotune 网格与 C500 固定配置 |
| 同上 | `mcoplib/mcoplib/triton_kda.py:320-458` | gate 搜索空间 C500 (16,32) vs (32,64)；KDA gate 固定配置与 baseline |
| 同上 | `mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:1-69` | 特化清单文档；`_get_maca_arch`；`_is_metax_c500` 与 C500/C600-U 相反行为注释 |
| 同上 | `mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:818-1020` | T64/H64 改写、C500 ticket 列表、H12 packed 门控、BV16 长序列、tailfree 分支 |
| 同上 | `mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:1-164` | C600-U 子块读一次算法、decay 拆分、`tl.join` 单 dot、grid/launch |
| 同上 | `mcoplib/op/sglang/csrc/attention/chunk_kda_fwd_intra_token_parallel.cu:15-100` | CUDA token-parallel 版：8 warps/32-lane 逻辑、SMEM qg/kg/kbg、lane8_sum |
| 同上 | `mcoplib/mcoplib/triton_causal_conv1d_fwd.py:11-20`、`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:120-330`、`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:849-915` | xcore1000/1008 判据；prior-token/conv_state 读写；C500 三段启动策略 |
| 同上 | `mcoplib/mcoplib/triton_fused_recurrent_gated_delta_rule.py:435-590` | “measured C600 configuration” load_order；packed decode grouped value heads 规则 |
| vLLM-metax `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `vLLM-metax/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu:16-101` | 32-lane 常量/kWarps=kThreads/32、`__shfl_xor_sync(0xffffffffu,..)`、原始 cp.async.cg PTX |
| 同上 | `vLLM-metax/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu:500-600` | 32-lane warp/lane 切分与 `__syncwarp()`（552-554） |
| 同上 | `vLLM-metax/csrc/libtorch_stable/torch_bindings.cpp:565-573` | `fused_kda_decode` 声明被 `#ifdef VLLM_ENABLE_FUSED_KDA_DECODE` 包裹 |
| 同上 | `vLLM-metax/CMakeLists.txt:210-238` | `VLLM_STABLE_EXT_SRC` 未包含 `vLLM-metax/csrc/libtorch_stable/kimi_k3/fused_kda_decode_kernel.cu` |
| 同上 | `vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:25-66`、`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:401-438` | float2 BlockScan traits、kSmemSize+2048 B opt-in、seqlen 分派表 |
| sglang `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh:135-262` | kSmemExchangeSize 公式、SMEM 环交换、kWidth-1 tap 状态写回 |

## 未决问题与验证边界

- 未上机验证：`kC500DeviceImage` half-W panel 与 Bv16 128-thread 路径的数值/性能只来自源码注释与结构推断；`chunk_gated_delta_rule_fwd_h` 的 CUDA-vs-Triton 对拍测试存在（`mcoplib/unit_test/test_chunk_delta_rule_cuda_vs_triton.py`），但本卡未运行，也未在 C600-U 验证 half-W 门控是否如注释般回退到全 panel。
- “C500/C600-U 相反调参”与 C500 ticket 的精确形状列表（T/N/NT）来自 `mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:839-873`；设备名匹配（`_is_metax_c500` 需 METAX + C500 子串）在异构多卡/改名环境可能失效并静默回落 generic，需在目标机确认 `torch.cuda.get_device_name()`。
- Triton KDA 的 `is_xcore1000_or_1008` 只认 `arch == 80`（兼容号）；xcore1600/C600-U 等新镜像默认走默认 autotune，而不是 C500 固定配置；`inter_solve_fused` 在 C500 绕过 autotune 是单配置，尚未有跨 shape 的自动回退。
- `mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py` 的 `1/b_dp` 在 `g_i-g0` 极负时可溢出为 inf，头注释仅要求调用方做数值范围校验；未验证其与 CUDA token-parallel 版在对抗 gate 下的数值等价。
- vLLM `fused_kda_decode` 默认未编译/未注册（宏未定义、源文件未入 CMake），且含 32-lane 掩码/`__syncwarp()`/原始 PTX cp.async；不得把其存在当作 MACA 可用 decode 路径。Mamba/SSM 的 `cub::BlockScan` 在 64-lane wave 上的内部实现与 wave64 假设交互也未在本卡验证（见 [maca-scan-prefix-and-linear-attention-pipelines](maca-scan-prefix-and-linear-attention-pipelines.md)）。
