---
type: Guide
title: 'MACA 低比特量化契约：FP8 E4M3/E5M2、MXFP4/NVFP4 与 E2M1 舍入边界'
description: '固定源码的 MACA 低比特量化参考：scale_dynamic_quant / per_token_group_quant / SGLang per_token_cast_to_fp8 / Triton indexer 的 scale 公式与块大小；E4M3 饱和/NaN/次正规、E2M1 RNE 边界与 BF16 位级编码；MXFP4 32 元素块、ue8m0 缩放与低高 nibble 顺序；NVFP4 352B/token 布局与 SM100 专属门禁；fast-math 下的 Markstein 除法、rcpf 冲刷与非饱和打包；C500/C600U 分派门槛；status draft，源码核验、未上机实测。'
tags:
- task.migration
- task.validation
- task.lookup
- topic.quantization
- topic.precision
- topic.compilation
- topic.operators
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
- MACA FP8 MXFP4 NVFP4 量化契约
- MACA E2M1 RNE 舍入边界
- MACA low-bit quantization rounding
- MXFP4 ue8m0 scale layout
- NVFP4 352B ds mla cache
- SGLang per_token_cast_to_fp8 fast math
- scale_dynamic_quant dispatch
- MACA FP8 non-saturating pack
- moe_init_routing_v4 quant modes
- MACA quantization block scale contract
sources:
- key: sdq-math
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L10-L98
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: sdq-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L485-L678
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: sdq-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L680-L717
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: routing-layout
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L44-L115
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: routing-e2m1
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L199-L225
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: routing-quant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L230-L318
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: routing-gates
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L155-L163
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: routing-gates2
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L1857-L1914
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: mx4-fragment
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4_mx4.cu#L9-L170
  locator: op/moe_init_routing_v4_mx4.cu
  role: implementation
- key: mx4-kernels
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4_mx4.cu#L172-L258
  locator: op/moe_init_routing_v4_mx4.cu
  role: implementation
- key: nvfp4-layout
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/nvfp4_ds_mla_cache_kernels.cu#L24-L110
  locator: op/vllm/nvfp4_ds_mla_cache_kernels.cu
  role: implementation
- key: nvfp4-kernels
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/nvfp4_ds_mla_cache_kernels.cu#L112-L270
  locator: op/vllm/nvfp4_ds_mla_cache_kernels.cu
  role: implementation
- key: vllm-cache-gate
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L988-L1043
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: triton-indexer-fp4
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py#L1-L108
  locator: mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py
  role: implementation
- key: triton-indexer-layout
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py#L111-L175
  locator: mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py
  role: implementation
- key: triton-indexer-quant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py#L331-L420
  locator: mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py
  role: implementation
- key: triton-dsv4
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dsv4.py#L1-L15
  locator: mcoplib/triton_dsv4.py
  role: implementation
- key: triton-dsv4-launch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dsv4.py#L150-L190
  locator: mcoplib/triton_dsv4.py
  role: implementation
- key: triton-gluon
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quantize_k_cache_gluon.py#L1-L72
  locator: mcoplib/triton_quantize_k_cache_gluon.py
  role: implementation
- key: gluon-launch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quantize_k_cache.py#L39-L57
  locator: mcoplib/triton_quantize_k_cache.py
  role: implementation
- key: sglang-fp8-quant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/quantization/fp8_quantize_kernel.cu#L106-L205
  locator: op/sglang/csrc/quantization/fp8_quantize_kernel.cu
  role: implementation
- key: sglang-fp8-test
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_op_sglang_per_token_cast_to_fp8.py#L1-L45
  locator: unit_test/test_op_sglang_per_token_cast_to_fp8.py
  role: example
- key: vllm-ptgq-core
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu#L21-L100
  locator: csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu
  role: implementation
- key: vllm-ptgq-reg
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu#L187-L304
  locator: csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu
  role: implementation
- key: fused-silu-block
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu#L13-L60
  locator: op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu
  role: implementation
- key: fused-silu-block2
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu#L243-L268
  locator: op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu
  role: implementation
- key: gptq-bf16
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L198-L209
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: header
- key: dsv4-rope
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/elementwise/dsv4_norm_rope.cu#L100-L135
  locator: op/sglang/csrc/elementwise/dsv4_norm_rope.cu
  role: implementation
- key: silu-varlen
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/quantization/silu_mul_quant_varlen.cu#L48-L65
  locator: op/sglang/csrc/quantization/silu_mul_quant_varlen.cu
  role: implementation
- key: quantize-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/quantization/quantize_kernel.cu#L53-L69
  locator: op/sglang/csrc/quantization/quantize_kernel.cu
  role: implementation
- key: triton-silu
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py#L100-L165
  locator: mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py
  role: implementation
- key: triton-silu2
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py#L222-L242
  locator: mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py
  role: implementation
- key: triton-silu-launch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py#L296-L368
  locator: mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py
  role: implementation
- key: vllm-kv-indexer
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/deepseek_v41/metax/ops/kv_cache_int8.py#L979-L1068
  locator: vllm_metax/models/deepseek_v41/metax/ops/kv_cache_int8.py
  role: implementation
- key: vllm-kv-layout
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/deepseek_v41/metax/ops/kv_cache_int8.py#L683-L740
  locator: vllm_metax/models/deepseek_v41/metax/ops/kv_cache_int8.py
  role: implementation
- key: vllm-fp8-quant
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh#L14-L41
  locator: csrc/quantization/w8a8/fp8/metax/quant_utils.cuh
  role: implementation
- key: humming-native-b
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/native_b.py#L97-L115
  locator: python/sglang/srt/layers/quantization/humming/native_b.py
  role: implementation
- key: minimax-fp8
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu#L352-L375
  locator: op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu
  role: implementation
claims:
- id: c5-format-matrix
  kind: code
  section: 量化格式与块/尺度契约矩阵
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sdq-math
  - routing-layout
  - triton-indexer-layout
  - triton-indexer-quant
  - vllm-kv-indexer
  - nvfp4-layout
  - vllm-kv-layout
  note: 各低比特路径的块大小、scale 类型、输出布局与舍入规则并不统一；scale_dynamic_quant 按 token，per_token_group_quant 按 group，MXFP4 按 32、NVFP4 按 16，indexer FP8/INT8 按整个 128 维 head，不能把一个路径的 scale/量化公式复用到另一个路径。
- id: c5-fp8-rounding
  kind: code
  section: FP8 量化路径、比例因子与 fast-math 舍入
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-fp8-quant
  - sglang-fp8-test
  - vllm-ptgq-core
  - vllm-ptgq-reg
  - sdq-math
  - fused-silu-block
  - fused-silu-block2
  - triton-silu
  note: FP8 路径混用 true IEEE quotient、乘以 fl(1/448)、Markstein 修正的 RN(a/448)、UE8M0 ceil power-of-two 与 rcpf 倒数；SGLang per_token_cast_to_fp8 在 -use-fast-math 下用两次 FMA 恢复 RN(absmax/448)，并对 __builtin_mxc_cvt_pk4_f32tof8 先 clamp ±448，避免 >464 产生 0x7f/0xff。
- id: c5-e2m1-rne
  kind: code
  section: E2M1 舍入边界与 BF16 位级编码
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - routing-e2m1
  - routing-quant
  - mx4-fragment
  - triton-indexer-fp4
  - vllm-kv-indexer
  note: E2M1 的 RNE 边界是 >0.25, >=0.75, >1.25, >=1.75, >2.5, >=3.5, >5.0（NaN 取 7）；BF16 位级编码用 magnitude>0x3e80/>=0x3f40 处理次正规、normal=(mag+0x1f+((mag>>6)&1)-0x3f00)>>6；mode9 先把 value*inverse 舍入到 BF16 再编码；Triton 软件打包在 [-6,6] 与 PTX 位级一致，但负零符号处理不同。
- id: c5-mxfp4-nvfp4-layout
  kind: code
  section: MXFP4 / NVFP4 的位布局、块尺度与打包顺序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - routing-layout
  - routing-quant
  - mx4-fragment
  - mx4-kernels
  - nvfp4-layout
  - nvfp4-kernels
  - vllm-cache-gate
  - triton-indexer-fp4
  note: MXFP4 每 32 元素一个 ue8m0 尺度，偶元素低 nibble、奇元素高 nibble；moe routing mode9 还输出 [cap, ceil(hidden/64), 2] 的 e8m0 形状；NVFP4 352B/token 为 256B e2m1 NoPE + 64B e4m3 RoPE + 32B e4m3 scale（每 16 元素），scale 字节按 8x4→4x8 置换；NVFP4 原生转换仅在 CUDART>=12080、SM100 且 family-specific 目标启用，MACA 主机门禁直接拒绝。
- id: c5-ue8m0-dispatch
  kind: code
  section: UE8M0 / group scale 与分派门槛
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sdq-dispatch
  - routing-gates
  - routing-gates2
  - mx4-kernels
  - triton-gluon
  - gluon-launch
  - dsv4-rope
  note: UE8M0 在 dsv4 用 exp+(mant!=0)，在 vLLM reg 路径用 exp_bits+(mant_bits!=0) 后清零尾数；C600U 专属路径以 device name=="MetaX C600-U" 且 warpSize==64 为门（mode5 64-lane wave/128 group、mode3/9 四个 32 元素 MX 组/CTA、mode9 direct scatter hidden 4096..8192 且 16/128 对齐）；C500 Gluon 只在 num_tokens>32768 且 block_m=4/num_warps=1 时启用。
- id: c5-launch-equation
  kind: code
  section: 硬件约束方程与执行流
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sdq-dispatch
  - sglang-fp8-quant
  - nvfp4-kernels
  - mx4-kernels
  - triton-gluon
  note: 量化 kernel 的并行度由 group_size、每 lane 元素数、物理 wave 宽度与 grid/occupancy 共同决定；scale_dynamic_quant 的 PATH A/B/WARP-PER-TOKEN 在 SDQ_FORCE/SDQ_M/SDQ_WARPROW/SDQ_WPB 门控下分派，FP8 打包按 __MACA_ARCH__ 1600..1700 切换，64-lane 归约要求完整 wave 与正确 mask。
---

# MACA 低比特量化契约：FP8 E4M3/E5M2、MXFP4/NVFP4 与 E2M1 舍入边界

本卡把 MACA 生态里分散在 mcoplib、vLLM-metax、sglang 与 Triton/Gluon 中的低比特量化路径，按“块大小 + scale 公式 + 舍入/饱和 + 位布局 + 分派门禁”放在同一张契约表里。重点不是推荐某个格式，而是避免把一条路径的 scale 或舍入假设复制到另一条路径：同一份 bf16 输入在 `scale_dynamic_quant`、`per_token_group_quant`、SGLang `per_token_cast_to_fp8`、Triton indexer 与 MoE routing 中，scale 的分子、分母、舍入方式甚至块大小都可能不同。所有结论仅来自固定 HEAD 源码注释/实现及其单元测试声明，`status: draft`、`verify.unverified`，未上机测量。

## 核心结论

- **先确定“块”与“scale 类型”，再谈舍入**：`mcoplib/op/scale_dynamic_quant.cu:10-63` 是 per-token 动态对称量化，int8 的 `QMAX=127`、FP8 E4M3 的 `QMAX=448`，scale 是 FP32 `absmax/QMAX`；`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:42-100` 是 per-group 的 `local_absmax/max_8bit`，支持 `SCALE_UE8M0` 的 2 的幂向上取整；`mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:331-420` 的 FP8 mode 则是整行 128 维一个“2 的幂 scale”，不是 absmax/448。
- **E2M1 的 RNE 边界是硬契约**：`mcoplib/op/moe_init_routing_v4.cu:199-208` 与 `mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:51-66` 给出同一组边界 `>0.25, >=0.75, >1.25, >=1.75, >2.5, >=3.5, >5.0`，NaN 映射到 7，符号由 sign bit 给出；`mcoplib/op/moe_init_routing_v4.cu:211-225` 的 BF16 位级编码用 `magnitude > 0x3e80` / `>= 0x3f40` 处理次正规、`normal = (mag + 0x1f + ((mag>>6)&1) - 0x3f00) >> 6`，并饱和到 7。
- **FP8 写路径必须单独检查“非饱和打包”**：`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:147-192` 与 `mcoplib/unit_test/test_op_sglang_per_token_cast_to_fp8.py:14-23` 记录 `__builtin_mxc_cvt_pk4_f32tof8` 在 >464 时非饱和、对溢出/±inf/NaN 发出 `0x7f/0xff`，因此先 `fminf(fmaxf(x, -448), 448)` 再打包；`mcoplib/op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu:243-268` 在 `HAS_SCALE_UB` 时才 clamp；`mcoplib/op/scale_dynamic_quant.cu:79-96` 的 arch1600 分支则直接把按 QMAX 缩放后的值交给打包指令，移植时要核对值域是否已严格受控。
- **fast-math 会改变“除以 448”的最后一位**：`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:147-172` 指出该 TU 用 `-use-fast-math`，所有除法被降为乘以 `fl(1/448)`，约 54% 的 scale 会偏差 1 ulp，于是用 Markstein 两步 FMA 计算 `RN(absmax/448)`；同时 `__builtin_mxc_rcpf` 在结果低于正规数范围时冲刷为 0，若先算 `448*rcpf(absmax)` 会在 `absmax > ~8.5e37` 时整组归零，所以代码取 `rcpf(scale)` 而非 `rcpf(absmax)`。
- **MXFP4/NVFP4 的位布局与平台门禁不可互换**：MXFP4 是 32 元素一块、`ue8m0=exp(log2(scale))` 存在独立 scale 区，偶低奇高 nibble；`mcoplib/op/moe_init_routing_v4.cu:237-289` 的 mode9 还先把 `value*inverse` 舍入到 BF16 再编码。NVFP4 是 352B/token：`[0,256)` 512 个 e2m1 NoPE（偶低奇高）、`[256,320)` 64 个未缩放 e4m3 RoPE、`[320,352)` 32 个 e4m3 scale（每 16 元素、8×4→4×8 置换）；`mcoplib/op/vllm/nvfp4_ds_mla_cache_kernels.cu:24-110` 的原生转换仅在 CUDART≥12080、`__CUDA_ARCH__>=1000` 且定义 `__CUDA_ARCH_FAMILY_SPECIFIC__` 时启用，否则 `__trap()`；`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:1026-1043` 在非 SM100/非 `ENABLE_NVFP4_SM100` 构建直接报错，不能当 MACA 可用路径。

## 量化格式与块/尺度契约矩阵

| 路径 / 格式 | 量化块 | scale 形式与公式 | 输出布局 | 舍入 / 饱和契约 | 源码依据 |
|---|---|---|---|---|---|
| `scale_dynamic_quant` INT8 | per-token（可叠加 per-channel smooth） | `absmax = max_c \|hidden*smooth\|`；`scale = absmax / 127`；`inv = 127/absmax` | int8 行优先，float32 `scales[tokens]` | `__float2int_rn` 后 clamp `[-128,127]` | `mcoplib/op/scale_dynamic_quant.cu:40-63`、`mcoplib/op/scale_dynamic_quant.cu:680-717` |
| `scale_dynamic_quant` FP8 E4M3 | per-token | 同上，`QMAX=448`，`inv=448/absmax` | Float8_e4m3fn 行优先，float32 scale | arch1600..1699 用 `__builtin_mxc_cvt_pk4_f32tof8`；否则 clamp ±448 后 `static_cast` | `mcoplib/op/scale_dynamic_quant.cu:60-96` |
| vLLM `per_token_group_quant` FP8/INT8 | `group_size`（常见 128；寄存器路径固定 128） | `local_absmax = max(eps, max\|x\|)`；`y_s=local_absmax/max_8bit`；可选 `SCALE_UE8M0 -> 2^ceil(log2(max(y_s,1e-10)))` | 值字节连续；scale 为 float32，可列主序 | clamp 到 `[min_8bit,max_8bit]` 后 `DST_DTYPE(q)`；先算 `inv_y=1/y_s` | `vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:42-100` |
| SGLang `per_token_cast_to_fp8` | 128 连续元素 | `abs_max=max(1e-4, max\|x\|)`（NaN 被 `fmaxf` 忽略）；`scale=RN(abs_max/448)`（Markstein FMA） | 值 `Float8_e4m3fn`；scale float32，可转置 `[G,m]` | `y=clamp(x*rcpf(scale), -448,448)` 后 4 元素打包；`__builtin_mxc_cvt_pk4_f32tof8` 非饱和 | `mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:139-192`、`mcoplib/unit_test/test_op_sglang_per_token_cast_to_fp8.py:8-23` |
| Triton indexer FP8 mode 0 | 整行 head=128 | `absmax=max(max\|x\|,1e-4)`；`exp=ceil(log2(absmax/448))`；`scale=2^exp`（fp32，仅 2 的幂） | 128 个 e4m3 值 + 4 字节 fp32 scale，值与 scale 分区存放 | 乘 `2^-exp` 后直接转 `tl.float8e4nv`；因 `\|x*2^-exp\|<=448` 且 scale 精确，无需 clamp | `mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:372-395` |
| Triton indexer MXFP4 mode 1 | 32 元素 | `amax=max(max\|x\|, 6*2^-126)`；`log2_ratio=ceil(log2(amax/6))` clamp `[-127,127]`；`ue8m0=log2_ratio+127`；`inv=2^-log2_ratio` | 每 32 元素 16 字节（偶低奇高）+ 1 字节 ue8m0，值与 scale 分区 | `_fp32_to_e2m1_nibble` 与 PTX `cvt.rn.satfinite.e2m1x2` 同边界；MACA 默认软件打包 | `mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:331-371` |
| Triton indexer INT8 mode 2 | 整行 128 | `amax=max(max\|x\|,1e-4)`；`scale=amax/127`；`inv=127/amax` | 128 个 int8 + 4 字节 fp32 scale | `(qf+12582912.0)` magic 加转 uint32 再减 `0x4B400000`，得到 RNE int8 | `mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:396-420` |
| `triton_dsv4` indexer INT8 | head 维度 128，H=64 | `_quantize_int8(x, scale)` 使用 `scale` 由调用方给出 | int8 输出 | `_round_half_away_from_zero`（非 RNE），clamp `[-127,127]` | `mcoplib/mcoplib/triton_dsv4.py:5-15` |
| MoE `moe_init_routing_v4` mode 2/3 | MXFP8：32 元素 | mode2 E5M2 `emax=15`；mode3 E4M3 `emax=8`；MX scale 从 BF16 截断值导出；code 存 `e8m0` 字节，`inverse=2^(127-code)` | 值按 hidden 字节，scale 每 64 元素 2 字节 | 先 `value*inverse` 再对 mode2/3 取 BF16 舍入，后 `__maca_cvt_float_to_fp8(..., SATFINITE, E5M2/E4M3)` | `mcoplib/op/moe_init_routing_v4.cu:230-289` |
| MoE mode 4/5 | 128 元素 | mode4 E5M2 `emax=15`；mode5 E4M3 `emax=8`；scale 为 FP32（每 128 元素 4 字节），`code` 为 `max_exp-emax+round_bit` 后 `scale=2^(code-127)` | 值字节 + float32 scale | mode5 由 C600U 专属 `quantize_fp8_warp_groups` 或向量化 variant 执行；`e4m3_satfinite_rne` | `mcoplib/op/moe_init_routing_v4.cu:84-96`、`mcoplib/op/moe_init_routing_v4.cu:250-318` |
| MoE mode 9 MXFP4 | 32 元素 | `emax=2`；`code=max(max_exp-emax,0)`；`inverse=ldexpf(1,127-code)`（NaN→NaN）；scale 存 `e8m0` 字节，形状 `[cap,ceil(hidden/64),2]` | 值 2 nibble/byte（偶低奇高），`Float4_e2m1fn_x2` | `value*inverse` 先转 `at::BFloat16`，再 `e2m1` 编码 | `mcoplib/op/moe_init_routing_v4.cu:78-96`、`mcoplib/op/moe_init_routing_v4.cu:273-289` |
| NVFP4 `nvfp4_ds_mla` | 16 元素/scale（NoPE 512 维） | `amax=max_i\|x_i\|`；`sf_f=max(amax/6, 2^-9)`；`sf=e4m3(sf_f)`；`q=round(x/float(sf))`；反量化 `float(q)*float(sf)` | 352B/token：256B e2m1 NoPE + 64B e4m3 RoPE + 32B e4m3 scale（置换） | 原生 `cvt.rn.satfinite.e2m1x2.f32`（a 进高 nibble，b 进低 nibble）；非 SM100 family-specific 路径 `__trap()` | `mcoplib/op/vllm/nvfp4_ds_mla_cache_kernels.cu:36-110` |
| Gluon FP8 K-cache | `GROUP_SIZE=128`（启动器） | `maximum=max\|values\|`；`reciprocal=rcp_f32(448)`；`scale = maximum>0 ? maximum*reciprocal : 1`；`inverse=1/scale` | NoPE 值 + per-group float scale；RoPE 保留原值 | `_bounded_fp8_e4m3_gluon` 用 FP32 magic 加实现 RNE；先 clamp `FP8_MIN..FP8_MAX` | `mcoplib/mcoplib/triton_quantize_k_cache_gluon.py:7-72`、`mcoplib/mcoplib/triton_quantize_k_cache.py:39-57` |
| vLLM KV `rope_quant_insert` INT8 | 32 元素/组（16 组） | `amax=max(max\|x\|,1e-4)` per 32 dim；`scale=amax/127` | 512B int8 值 + 64B scale（16 个 fp32）；NoPE 组 0..13，RoPE 组 14/15 | `libdevice.round` 后 clamp `[-127,127]`；RoPE 先旋转再量化 | `vLLM-metax/vllm_metax/models/deepseek_v41/metax/ops/kv_cache_int8.py:687-740` |

注意表中若干“scale 公式看似一样、实际不同”的地方：
- `scale_dynamic_quant` 的 FP8 scale 是 `absmax/448`（普通浮点），而 Triton indexer FP8 是 `2^ceil(log2(absmax/448))`（2 的幂）；后者反量化必须乘对应的 2 的幂 scale，不能套用 `x*scale` 的普通浮点理解。
- vLLM `per_token_group_quant` 使用运行时 `max_8bit`（由调用方传 448/127 等），而 `scale_dynamic_quant` 把 448 写进 `QuantTraits`；`eps` 默认值也由调用方给出，源码并未统一为 1e-4。
- `moe_init_routing_v4` 的 mode2/3 在 FP8 转换前额外做 BF16 舍入（`mcoplib/op/moe_init_routing_v4.cu:281-289`），这不是所有 FP8 量化器的共同语义；mode9 同样先做 BF16 舍入再 E2M1 编码，其他 `e2m1(float)` 路径则直接对 FP32 做边界比较。
- `vLLM-metax/vllm_metax/models/deepseek_v41/metax/ops/kv_cache_int8.py:979-987` 的 indexer 三模式（FP8/MXFP4/INT8）与 `rope_quant_insert` 的 576B/584B MLA cache 是不同算子/布局；不要把 indexer 的“整行 128 组”与 `rope_quant_insert` 的“16×32 组”混用。

## FP8 量化路径、比例因子与 fast-math 舍入

### 1) SGLang `per_token_cast_to_fp8`：真除法与 Markstein 修正

`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:106-205` 的 kernel 以 `VEC` 个元素为一组、`LANES = 128 / VEC` 个线程共同处理一个 128 元素组（`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:113-117` 与 `:233-234`）。其数值流程为：

1. 读 `VEC` 个元素，初始 `abs_max = 1e-4f`，循环 `abs_max = fmaxf(abs_max, fabsf(f[i]))`；`fmaxf` 对 NaN 的处理使 NaN 不放大 absmax（`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:137-141`）。
2. 用 `__shfl_xor_sync(0xffffffffffffffffULL, abs_max, s)`（`s=LANES/2..1`）做 64 位全掩码归约（`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:143-145`）。这里 mask 是 64 位，不是默认 32-bit。
3. **scale 不是 `absmax * fl(1/448)`**：`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:147-163` 的注释说明，该 TU 以 `-use-fast-math` 编译，任何除法都被降为乘以 `fl(1/448)`，会在约 54% 的 scale 上偏离正确舍入 1 ulp，破坏与 vLLM reference 的逐位一致。实现改为：
   - `r = 1.0f/448.0f`
   - `q0 = abs_max * r`
   - `e = fmaf(-q0, 448.0f, abs_max)`
   - `y_s = fmaf(e, r, q0)`
   注释声明对每个有限 `a` 得到 `RN(a/448)`（在 2.1e6 个值上验证，含接近 FLT_MAX）；`+-inf` 走普通乘积得到 `+-inf`。
4. 记录 scale 后，`div = __builtin_mxc_rcpf(y_s)`，不是 `rcpf(abs_max)`；`f[i] = fminf(fmaxf(f[i]*div, -448), 448)`，再 `__builtin_mxc_cvt_pk4_f32tof8` 打包（`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:173-192`）。注释明确：`__builtin_mxc_rcpf` 在结果落入次正规区时冲刷为 0；若采用 `448*rcpf(absmax)`，当 `absmax > ~8.5e37` 时整组 scale 被置 0（bf16 可到 3.4e38）。`rcpf(scale)` 距离冲刷点远 448 倍。

单元测试头 `mcoplib/unit_test/test_op_sglang_per_token_cast_to_fp8.py:8-23` 把语义写成：
`absmax_g = max_i |input[g*128+i]|`（floored at 1e-4，NaN ignored），`scale[g]=absmax_g/448`，`out = quant_fp8(clamp(input*rcpf(scale), -448, 448))`，并列出 `HAS_SCALE_UB`/NaN/±inf/大值回归。另一个细节是 `mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:148-153` 注释强调“对 scale 取 rcpf，不是 448*rcpf(absmax)”；这条与上面“先算 RN scale 再 rcpf”共同构成完整的数值契约，不能只抄一半。

### 2) vLLM `per_token_group_quant`：组归约与 UE8M0 分支

`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:21-40` 的 `GroupReduceMax` 使用 16 线程一组：

```text
mask = (threadIdx.x % 32 >= 16) ? 0xffff0000 : 0x0000ffff
val = max(val, shfl_xor_sync(mask, val, 8))
val = max(val, shfl_xor_sync(mask, val, 4))
val = max(val, shfl_xor_sync(mask, val, 2))
val = max(val, shfl_xor_sync(mask, val, 1))
```

`ComputeGroupScale`（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:42-74`）先以 `eps` 初始化 `local_absmax`，逐元素取 `fabsf` 并 `fmaxf`，归约后 `y_s = local_absmax / max_8bit`；当模板参数 `SCALE_UE8M0=true` 时改为 `y_s = exp2f(ceilf(log2f(fmaxf(fabsf(y_s), 1e-10f))))`。`QuantizeGroup`（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:76-100`）计算一次 `inv_y = 1.0f / y_s`，对每个元素 `fminf(fmaxf(x*inv_y, min_8bit), max_8bit)` 后 `DST_DTYPE(q)`。

寄存器驻留路径（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:187-304`）进一步约束：

- `group_size == 128` 且输入为 16-bit，`THREADS_PER_GROUP=8`，`VEC_SIZE = 32/sizeof(T) = 16`，即每线程 16 个元素、8 线程覆盖 128 元素、每线程一次加载 `uint4`（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:306-322` 的注释也说明 `uint4` 256B 组与 16B 对齐要求）。
- 8-lane 归约使用 `mask = 0xffu << (threadIdx.x & 24u)` 与 `__shfl_xor_sync(mask, val, 4/2/1)`（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:243-258`）。这个 mask 与 16 线程/32 线程逻辑组匹配；若移植到 64-lane wave，必须按 physical wave 重新核对组的 lane 归属（见 [cu-bridge / cucc 宏与 ABI 参考](../../../metax/maca/guides/cu-bridge-cucc-cuda-to-maca-macros-and-abi-reference.md)）。
- `SCALE_UE8M0` 在寄存器路径用位运算实现与 `exp2f(ceilf(log2f(...)))` 位级一致：`y_s = fmaxf(fabsf(y_s), 1e-10f)`，`bits = __float_as_uint(y_s)`，`exp_bits = (bits>>23)&0xff`，`mant_bits = bits & 0x7fffff`，`y_s = __uint_as_float((exp_bits + (mant_bits != 0)) << 23)`（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:260-269`）。这与 `op/sglang/csrc/elementwise/dsv4_norm_rope.cu:116-127` 的 `cast_to_ue8m0`（`exp + (mant != 0)`，`inv_scale_ue8m0(exp)` 为 `(127+127-exp)<<23`）和 `op/sglang/csrc/quantization/silu_mul_quant_varlen.cu:56-65` 的 `uint8_t(exponent + (mantissa != 0))` 一致：**正数非零尾数一律向上进 1 个指数**，不进行最近舍入。

### 3) 融合 SiLU/SwiGLU FP8 与 Triton fallback

`mcoplib/op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu:13-60` 输出支持 FP8/INT8/归一化 BF16；`float_to_int8_rn_local` 用 `__float2int_rn` 后 clamp `[-127,127]`（注意不是 `-128`，与 `scale_dynamic_quant` 的 `quant_i8` clamp `[-128,127]` 不同）。`fast_sigmoid` 用 `__builtin_mxc_rcpf(1.0f + __builtin_expf(-x))`（`:35-42`）。QMAX/min_scale 由 `quant_type_max_v` 与 `min_scaling_factor` 决定；BF16 输出路径 `swiglu_qmax` 为 1.0、`swiglu_min_scale` 为 `1.1920928955078125e-7`（`:44-60`）。打包路径 `mcoplib/op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu:243-268` 只在 `HAS_SCALE_UB` 时把 `r` clamp 到 `[-QMAX,QMAX]`，然后 `__builtin_mxc_cvt_pk4_f32tof8(reg[vec_idx])`；没有 `HAS_SCALE_UB` 时调用方必须保证 `r` 不越界。`group_size` 只接受 128 或 64（`:448-449`）。

Triton `persistent_masked_m_silu_mul_quant`（`mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py:100-165` 与 `:222-242`）用：
- `y_s = max(max|y|, eps) * (1.0/fp8_max)`，注释明确用乘倒数匹配 PyTorch `tensor/scalar` 除法精度（Triton 对 constexpr 除数会引入 1-ULP 误差）；
- 可选 `ceil_ue8m0`: `y_s = exp2(ceil(log2(y_s)))`；
- `y_q = clamp(y / y_s, fp8_min, fp8_max).to(fp8)`；
- `eps=1e-10`，`y_s` 必须 float32（launcher 断言 `mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py:338-341`），`BLOCK=group_size=128`、`NUM_STAGES=4`、`num_warps=1`（`:363-365`）。

这段与 SGLang 的 `per_token_cast_to_fp8` 对照很有用：Triton fallback 同样用乘 `1/fp8_max` 的 scale 定义，但它明确接受 `y/y_s`（不是先求 rcpf），并在 `ceil_ue8m0` 时把 scale 变成 2 的幂；两种实现的 scale 数值与反量化方式不能随意互换。

### 4) FP8 解码内建缺陷与软件兜底

`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:14-41` 为 SDK 3.9.1.6 的 E4M3 次正规数解码加修正：若 `fp8_type == E4M3` 且 `(a & 0x78U)==0 && (a & 0x07U)!=0`，直接计算 `magnitude = (a&7)*2^-9`，再按符号转 half；`metax_cvt_fp8x2_to_halfraw2` 对两个字节任一命中都逐字节走修正。`mcoplib/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh:57-98` 进一步给出完整软件 `fp8_to_float`（E4M3/E5M2 的符号、指数、尾数解析；E4M3 仅 `0x7F/0xFF` 为 NaN，E5M2 全 1 指数按尾数分 inf/NaN）；`mcoplib/op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu:361-375` 的注释说明 `float(__nv_fp8_e4m3)` 在 MACA 落到 `__maca_cvt_fp8_to_halfraw`，其 `__MACA_ARCH__ >= 890` fallback 对每个正常码返回 inf，故该 kernel 自带 `e4m3ToFloat`（`:369-375` 给出 `exponent==0 ? mantissa*2^-9 : ...` 的软件解码）。任何需要“FP8 字节 → float”的 MACA kernel，都应先确认 SDK 是否仍存在该缺陷，或直接使用软件解码；只测写入方向不够。

## E2M1 舍入边界与 BF16 位级编码

### 1) FP32 边界编码

`mcoplib/op/moe_init_routing_v4.cu:199-208` 的 `e2m1(float x)`：

```text
a = fabsf(x)
code = a > 0.25f
if (a >= 0.75f) code = 2
if (a > 1.25f) code = 3
if (a >= 1.75f) code = 4
if (a > 2.5f)  code = 5
if (a >= 3.5f) code = 6
if (a > 5.0f || isnan(a)) code = 7
return code | (signbit(x) ? 8 : 0)
```

对应码表 `[0,0.5,1.0,1.5,2.0,3.0,4.0,6.0]` 和边界 `[0.25,0.75,1.25,1.75,2.5,3.5,5.0]`；注意 `0.25` 是严格大于才进位（正好 0.25→0），`0.75` 是大于等于（正好 0.75→2），依次交替，这是 RNE 在 E2M1 量化格点上的精确实现。`mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:51-66` 的 `_fp32_to_e2m1_nibble` 与 `vLLM-metax/vllm_metax/models/deepseek_v41/metax/ops/kv_cache_int8.py:1011-1026` 的软件版本使用同一组边界；`vLLM-metax` 版本注释明确“在 [-6,6] 内与 `cvt.rn.satfinite.e2m1x2.f32` 位级一致”，但 `sign = tl.where(x < 0.0, 8, 0)` 对 `-0.0` 不置符号位（`-0.0 < 0.0` 为假），可能产生与硬件不同的负零码。

### 2) BF16 位级编码：不做 FP32 展开

`mcoplib/op/moe_init_routing_v4.cu:211-225` 与 `mcoplib/op/moe_init_routing_v4_mx4.cu:9-22` 的 `e2m1_bf16_rne(c10::BFloat16 value)`：

```text
bits      = value.x
magnitude = bits & 0x7fff
sign      = (bits >> 12) & 8
subnormal = (magnitude > 0x3e80) + (magnitude >= 0x3f40)
normal    = (magnitude + 0x1f + ((magnitude >> 6) & 1) - 0x3f00) >> 6
normal    = min(normal, 7)
return sign | (magnitude < 0x3f80 ? subnormal : normal)
```

- 次正规档：`magnitude > 0x3e80` 对应进入 code≥1，`magnitude >= 0x3f40` 进入 code≥2；两个比较直接加出 0/1/2。
- 正规档：`0x1f` 是 RNE 的 half-minus-one，`((magnitude >> 6) & 1)` 是保留位 LSB 的 ties-to-even 修正，`-0x3f00` 吸收 BF16 指数字段。
- `normal = min(normal, 7)` 与注释说明 NaN/∞ 也饱和到 magnitude code 7；`magnitude < 0x3f80` 判断是否进入次正规区（`0x3f80` 为 BF16 的 1.0）。
- `sign` 取 `(bits >> 12) & 8`：BF16 符号位在 bit15，右移 12 后落在 bit3，即 E2M1 的符号位。

`mcoplib/op/moe_init_routing_v4.cu:320-365` 的 C600U mode5 `quantize_fp8_warp_groups` 使用同一 BF16 思路之外的直接 FP32 `amax`：每个 64-lane physical wave 负责一个 128 元素组，每 lane 两个值；`amax = max(bits0,bits1)`，`__shfl_xor_sync(0xffffffffffffffffULL, amax, offset, 64)` 从 offset 32 降到 1；lane 0 计算 `max_exp=(amax>>23)&255`，`code=max_exp-8+((amax&0x7fffff)>0x600000)`，clamp 到 1..254，`scale=2^(code-127)`、`inverse=2^(127-code)`，并把 `scale` 以 float32 写回；`inverse` 用 64-lane `__shfl_sync(mask, inverse, 0, 64)` 广播（`:350-360`）。注意阈值 `(mantissa > 0x600000)` 是“尾数超过 0x600000 才进 1”，相当于在 E4M3 的 3 位尾数舍入中处置中间点。

`mcoplib/op/moe_init_routing_v4.cu:295-318` 的 `e4m3_satfinite_rne` 是 FP32 位级 E4M3 编码的基准实现：

- `magnitude > 0x7f800000`（NaN）→ `0x7f`（正 NaN，规范符号）；
- `magnitude >= 0x43e00000`（|x|>=448）→ `sign | 0x7e`（饱和到 E4M3 最大正规数 448）；
- `magnitude <= 0x3a800000`（<=半个最小次正规 `2^-10`）→ `sign`（±0）；
- 正规区 `magnitude >= 0x3c800000`：`encoded = (magnitude + 0x7ffff + ((magnitude>>20)&1) - 0x3c000000) >> 20`（三位尾数 RNE）；
- 次正规区：`shift = 141 - (magnitude>>23)`，`significand = (magnitude & 0x7fffff) | 0x800000`，`encoded = (significand + ((1<<(shift-1))-1) + ((significand>>shift)&1)) >> shift`，保证对 `2^-9` 整数倍的舍入与 ties-to-even 正确。

这个位级函数在 C600U mode5/3/9 的 `quantize_fp8_warp_groups`/`quantize_mx_subgroups` 中被用做 FP8 值编码；它与 `__maca_cvt_float_to_fp8(..., __MACA_SATFINITE, ...)` 在一般路径上并存，迁移时要确认两者在 NaN、±0、448 边界上的码点是否一致。

### 3) mode9 的 BF16 中间舍入与随后的 E2M1

`mcoplib/op/moe_init_routing_v4.cu:273-279` 明确：
1. 仅 `threadIdx.x < 32` 的线程把 `value * inverse` 转成 `static_cast<float>(at::BFloat16(...))` 存入 `packed_values`；
2. `__syncthreads()` 后，仅 `valid` 且 `threadIdx.x % 2 == 0` 的线程写一个字节：`e2m1(packed_values[tid]) | (e2m1(packed_values[tid+1]) << 4)`，即偶元素低 nibble、奇元素高 nibble。
这意味着 mode9 的值路径有两次舍入：先 BF16 RNE，再 E2M1 RNE；而 `moe_init_routing_v4_mx4.cu:137-168` 的 `quantize_mx4_fragment32` 也是先 `c10::BFloat16(value * inverse)` 再 `e2m1_bf16_rne`。若用 FP32 直接比较边界的软件版替代，必须复现这一步 BF16 中间舍入，否则在边界点会与 moe routing 的输出不一致。

## MXFP4 / NVFP4 的位布局、块尺度与打包顺序

### 1) MXFP4：32 元素块、偶低奇高、BF16 截断 amax

`mcoplib/op/moe_init_routing_v4_mx4.cu:29-170` 的 `quantize_mx4_fragment32` 是 MXFP4 的完整契约：

- 输入一个 32 元素 BF16 片段，输出 `uint4`（16 字节）与一个 `scale` 字节；
- `amax` 从每个元素的 FP32 转换值取 `__float_as_uint(value) & 0x7fff0000U`（**只保留高 16 位，等价 BF16 截断**），逐元素取 max；
- `max_exp = (amax >> 23) & 255`；
- `code = max(max_exp - 2, 0)`；若 `max_exp == 255` 则 `code = 255`；
- `scale = uint8_t(code)`（e8m0 字节）；`inverse = code==255 ? NaN : ldexpf(1.0f, 127 - code)`；
- 每个元素 `e2m1_bf16_rne(c10::BFloat16(value * inverse))`，偶数索引放进低 nibble、奇数索引放进高 nibble，32 个值合成 4 个 uint32（`packed0..packed3`）。

这解释了为什么 `scale` 不存 `max_exp` 而是 `max_exp-2`：E2M1 最大可表示 6（约 2^2.585），`emax=2` 对应把组最大值缩到 2 的指数档；`value*inverse` 后经 BF16 中间舍入，再用 RNE 进 E2M1。`mcoplib/op/moe_init_routing_v4.cu:257-268` 的通用路径对 mode9 同样使用 `emax=2`，但 scale 形状是 `[cap, ceil(hidden/64), 2]`，每 64 个元素两个字节，这是 `moe routing` 的 `Float8_e8m0fnu` 布局；而 `mcoplib/op/moe_init_routing_v4_mx4.cu` 的 direct scatter 写入的 `scale_dst` 是按 `hidden/32` 的一个字节序列。两者在 `groups == l.scale_bytes` 条件下才由 `direct_mx4_scatter` 接管（`mcoplib/op/moe_init_routing_v4.cu:1900-1913`），移植时必须同时满足 shape、对齐与 hidden 范围。

`mcoplib/op/moe_init_routing_v4_mx4.cu:172-258` 的 direct scatter 核：

- `quantize_scatter_mx4_tokens2`：`lane = threadIdx.x & 63`，`token_in_tile = threadIdx.x >> 6`，每 block 128 线程处理 2 个 token；fragment 循环步长 4096，每 lane 处理 `fragment + lane*32` 与 `fragment + 2048 + lane*32` 两个 32 元素片段，复用编码后的 `value0/value1/scale0/scale1` 对 `topk` 个路由行做 scatter（`:174-204`）。
- `quantize_scatter_mx4_rankwave_tokens2`：仅在 `hidden==8192 && 0<topk<=64` 时启用（`:250-256`）；每 token 用 `cached_rank = lane < topk ? ranks[lane] : -1`，再在 `k` 循环中用 `__shfl_sync(0xffffffffffffffffULL, cached_rank, k, 64)` 把 rank 广播给整条 64-lane wave（`:207-241`），减少重复读取 `inverse`。`grid = min((tokens+1)/2, 65535)`（`:249`）。
- 写入使用 `__stcs`（streaming store），按 `hidden/32` 的字节 stride 写值、按 `hidden/32` 的字节 stride 写 scale（`:193-198`）。

`mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:331-371` 的 MXFP4 是另一套布局：每个 32 元素块产生 16 字节值（`packed_flat` reshape 到 `TOKEN_STRIDE=head_dim//2`）和 1 字节 ue8m0（`scale_dim=head_dim//32`），scale 与值分区存放（`:320-329` 的 `val_ptr` 与 `scale_ptr`）。它与 MoE 的 `scale_dst` 形状、是否做 BF16 截断、以及 `ue8m0` 的编码公式都可能不同：Triton 用 `log2_ratio=ceil(log2(amax/6))` 后 `ue8m0=log2_ratio+127`（`:342-347`），而 MoE MX4 用 `max_exp-2`（`moe_init_routing_v4_mx4.cu:132-136`）。二者在“最大指数减 2”上相关，但边界/下限/NaN 处理需逐项比对，不能仅凭都叫 MXFP4 就认为位级一致。

### 2) NVFP4：352B/token 的固定布局与 SM100 门禁

`mcoplib/op/vllm/nvfp4_ds_mla_cache_kernels.cu:36-52` 给出精确布局：

```text
[0,   256)   512 x e2m1 NoPE, 2/byte, low nibble = even element
[256, 320)   64  x e4m3 RoPE, unscaled
[320, 352)   32  x e4m3 NoPE scale factors (one per 16 elements), permuted
```

- 量化公式 `sf = e4m3(max(amax_16 / 6, 2^-9))`，`q = round(x / float(sf))`；反量化 `x = float(q) * float(sf)`（`:41-42`）。
- scale 区是 8×4→4×8 转置：`nvfp4_sf_byte(s) = 8*(s & 3) + (s >> 2)`（`:51-53`），并 `static_assert(nvfp4_sf_perm_ok())` 校验其确实为 `[0,32)` 的排列（`:55-69`）。NoPE 第 s 个 16 元素块的 scale 在 `kSfNopeOff + nvfp4_sf_byte(s)`，`kSfNopeOff = 256+64 = 320`（`:49`）。
- 打包：`cvt.rn.satfinite.e2m1x2.f32 d, a, b` 的 a 进高 nibble、b 进低 nibble，因此 `vals[2i]` 与 `vals[2i+1]` 通过 `make_float2` 组对、奇数元素作为第一个 source（`:71-82`）；`nvfp4_pack16_e2m1_rn` 在非 native 编译时直接 `__trap()`（`:83-86`）。
- 解包：`__nv_cvt_fp8x2_to_halfraw2(sf_byte*0x0101, __NV_E4M3)` 得 half2 scale；每个字节低 nibble 转 `.x`（偶数元素），`__hmul2` 在 half 中乘 scale，再 `__float22bfloat162_rn(__half22float2(v))`（`:89-106`）；注释说明没有 f16→bf16 指令，所以 f16→f32→bf16。
- writer：一个 block 64 线程处理一个 token；warp 0 的 32 个 lane 各负责一个 16 元素 NoPE tile，写 8B e2m1 到 `token_ptr + tile*8`，scale 写到 `kSfNopeOff + nvfp4_sf_byte(tile)`；warp 1 的 32 个 lane 各处理 2 个 RoPE 元素，量化 e4m3 写到 `token_ptr + 256 + lane*2`（`:126-178`）。reader：256 线程/block（8 warp），每 warp 一个输出 token，先二分查找 `workspace_starts` 找 request，再取 `token_ptr + lane_id*8` 与对应 scale，输出到 stride 576 的 bf16 缓冲；RoPE 直接解 e4m3 为 bf16（`:180-237`）。launcher 明确 `grid(num_tokens), block(64)` 与 `warps_per_block=8, block_size_threads=256`（`:239-270`）。

平台门禁是硬边界：`mcoplib/op/vllm/nvfp4_ds_mla_cache_kernels.cu:24-32` 的 `VLLM_NVFP4_NATIVE_CVT` 需要 `CUDART_VERSION>=12080`、`__CUDA_ARCH__>=1000` 且 `__CUDA_ARCH_FAMILY_SPECIFIC__` 已定义（文件头 `:6-8` 说明 ptxas 仅对带后缀的 Blackwell 目标接受 e2m1 转换）；非 native 路径 `__trap()`。`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:1026-1043` 在 host 侧再次要求 `ENABLE_NVFP4_SM100` 且 `props->major==10`，否则 `STD_TORCH_CHECK(false, "...requires a CUDA build targeting SM100...")`；gather/upconvert 入口在 `:1886-1905` 同样门禁。因此 MACA 上 `nvfp4_ds_mla` 作为“可编译但不支持”的格式处理：不要通过 `__CUDA_ARCH__=800` 的兼容分支试图启用，也不要以为把 `VLLM_NVFP4_NATIVE_CVT` 打开就能在 C500/C550/C600U 跑。

### 3) Humming 的 FP4→FP8 原生转换

`python/sglang/srt/layers/quantization/humming/native_b.py:97-115` 在 MACA Humming 的 B 片段重排中，先用 `first = (qb[0] >> shift) & 0x7777`、`second = (qb[1] >> shift) & 0x7777` 只取正值 E2M1 nibble（符号位另存），`microscale = (scale + 121) * 0x0101`（把 E8M0 scale 变成两个 E4M3 scale 字节；unity 127 → 偏移 121），再调用 `__builtin_mxc_cvt_pk8_f4tof8_scale_lo(first | (second << 16), microscale)`，最后把原来的符号位按 native B fragment 顺序补回（`out[0] = fp8_low | ((high ? qb[0] : qb[0]<<4) & 0x80808080)`，`out[1] = fp8_high | ...`）。注释说明参考 LUT 输出的是 `E2M1 * 2^(scale-6)` 的 E4M3；这是“FP4 权重在 Humming 的 W4A8 路径上即时转为 FP8”的专用内建，不是通用 NVFP4 写 cache 路径；`python/sglang/srt/layers/quantization/humming/maca.py:158-168` 又将该路径限制在 C600U/C600-UL、W4A8/FP8、bf16 C、无 f16 accum、`use_fused_e8m0_scale`。

## UE8M0 / group scale 与分派门槛

### 1) UE8M0 语义

在 dsv4/SwiGLU 路径中，UE8M0 是“无符号 8 位指数、无尾数”的缩放：`cast_to_ue8m0(x)` 取 `exp=(bits>>23)&0xff`，返回 `exp + (mant != 0)`（`mcoplib/op/sglang/csrc/elementwise/dsv4_norm_rope.cu:116-123`、`mcoplib/op/sglang/csrc/quantization/silu_mul_quant_varlen.cu:56-61`）；反向 `inv_scale_ue8m0(exp)` 为 `(127+127-exp)<<23`（`dsv4_norm_rope.cu:125-127`），`ue8m0_to_float(exp)` 为 `exp<<23`（`silu_mul_quant_varlen.cu:63-65`）。因为任何非零尾数都进 1，得到的 scale 是 `>=` 原值的 2 的幂（上取整），不是最近舍入；这保证了 `|x|/scale <= 1`，也让 scale 的乘法与指数搬移精确。

`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:260-269`、`mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py:155-160` 与 `:231-238` 用等价公式；Triton 版本在 `ceil_ue8m0` 时直接 `exp2(ceil(log2(y_s)))`，且 `y_s` 必须是 float32（launcher 断言 `:338-341`）。注意这与 **E2M1/MXFP4 的 `ue8m0`** 是同一编码空间但不同函数：MXFP4 的 `ue8m0` 字节是 `log2_ratio+127`（`triton_indexer...py:343-347`），MoE MXFP4 的 scale 字节是 `max_exp-2`（`moe_init_routing_v4_mx4.cu:132-136`）；它们的数值约定不同，不能混用解码函数。

### 2) `scale_dynamic_quant` 的三层快速路径与 shape 门槛

`mcoplib/op/scale_dynamic_quant.cu:485-678` 的 `launch_scale_dynamic_quant` 以 `H=hidden_size`、`token_num` 分派；所有路径计算同一语义，`SDQ_FORCE` 只用于 ablation：

| 路径 | 入口条件 | 线程/块与每线程元素 | 备注 |
|---|---|---|---|
| WARP-PER-TOKEN | `SDQ_WARPROW` 非 0（默认 0，见 `:510`），`sdq_force==0`，`H % 1024 == 0`，`NRv=H/1024 ∈ [1,8]` | block `WPB*64`（WPB 默认 4，可由 `SDQ_WPB` 覆盖 1/2/4/8/16），每 warp 一个 token，每 lane 16 元素 | 无 `__syncthreads`；`grid=ceil(token/WPB)`（`:513-543`） |
| PATH A multi-token | `sdq_force==0`，`H%16==0`，`c16=H/16 <=512`（H<=8192） | 每 block NT16 线程（64 的倍数），每线程 16 元素；`M∈{1,2,4}` token/块；NR2 若 `c16>=384` | int8: M=4 当 `token>=8192 && c16>=128`，否则 M=2 当 `token>=1024`；fp8: M=2 当 `token>=1024`；`SDQ_M` 可覆盖 `{1,2,4}`（`:570-643`） |
| PATH B register | `sdq_force!=1`，`H%8==0` | `cols=H/8`，按阈值选 `(256,1),(512,1),(512,2),(1024,2),(1024,3),(1024,4)`，每线程 8 元素 | `cols>4096` 落 generic；每线程 `float4` 读 8 bf16、`int64` 写 8 int8（`:648-668`） |
| generic | 其余 | block `min(1024, max(64, roundup64(min(H,1024))))`；shared `sizeof(float)*H` | 单 pass shared staged；`H` 可任意（`:670-677`） |

其他约束：PATH A 只在 fp8 使用 `PIPE=true` 且仅 `NT16==256`（`c16>=384` → NT16∈{192,256}，192 用 `PIPE=false`，`:623-631`）；PATH A 的 NR2 收益来自“减半 warp 数、降低跨 warp barrier 成本”（`:557-567` 的实测注释）；`sdq_force=1` 强制 generic，`=2` 强制 PATH B（但 PATH B 还在 `:654` 检查 `H%8==0`）。host 侧只接受 bf16 输入、输出 int8/`Float8_e4m3fn`，并返回 float32 `scales[tokens]`（`mcoplib/op/scale_dynamic_quant.cu:680-717`）。

### 3) MoE routing 的 mode/形状/设备分派

`mcoplib/op/moe_init_routing_v4.cu:44-115` 的 `Layout` 先校验并确定输出：

- 支持 `mode ∈ {-1,2,3,4,5,9}`（`:66-67`）；`mode != -1` 时输入必须是 bf16/fp16，不能带 input scale（`:78-82`）；mode9 要求 `hidden%2==0`（`:82`）。
- mode2/4 → `Float8_e5m2`；mode3/5 → `Float8_e4m3fn`；mode9 → `Float4_e2m1fn_x2` 且 `columns=hidden/2`；`row_bytes=columns`（`:83-87`）。
- mode4/5：scale shape `{cap, ceil(hidden/128)}`，scale bytes `ceil(hidden/128)*4`（FP32）；其余量化模式 scale dtype `Float8_e8m0fnu`，`scale_bytes=ceil(hidden/64)*2`；mode9 scale shape `{cap, ceil(hidden/64), 2}`（`:88-96`）。
- mode -1（passthrough）：若输入是 low precision（E4M3/E5M2/FP4），要求传入 scale 为 `Float8_e8m0fnu` 且 shape `[tokens, ceil(hidden/64), 2]`；否则要求 float32 `[tokens]`（`:98-114`）。

设备门禁（C600U 专属）：
- `use_inverse_sort`：`USE_MACA` + `routes ∈ [1<<19, 81920*30]` + `props->warpSize==64` + `strcmp(props->name,"MetaX C600-U")==0`（`mcoplib/op/moe_init_routing_v4.cu:155-163`）。
- mode5 `quantize_fp8_warp_groups`：C600U + warpSize64 + mode5，block 128 线程 = 2 条 64-lane wave，每条 wave 一个 128 元素组（`mcoplib/op/moe_init_routing_v4.cu:320-365` 与 `:892-893`）；分组数 `ceil(hidden/128)`。
- mode3/9 `quantize_mx_subgroups`：C600U 且 warpSize64，block 128 线程 = 4 个 32-lane subgroup，每个 subgroup 独立一个 32 元素 MX 组；`lane = threadIdx.x & 31`，`subgroup = threadIdx.x >> 5`，`amax = float_bits(value) & 0x7fff0000U`（BF16 截断），`__shfl_xor_sync(0xffffffffffffffffULL, amax, offset, 32)` 从 16 到 1，所有 128 lane 都参与 shuffle 以保持两条物理 wave 收敛，但 width=32 防止跨组污染（`mcoplib/op/moe_init_routing_v4.cu:896-920`）。
- direct mx4 scatter：mode9 + `row_type==0` + bf16 输入 + warpSize64 + `hidden∈[4096,8192]` + `hidden%4096==0` + `groups==scale_bytes` + input 16B 对齐 + data 128B 对齐（`mcoplib/op/moe_init_routing_v4.cu:1900-1913`）；`fp4_rows2`/`bf16_tokens2` 也要求 C600-U + warp64，其中 bf16_tokens2 还要求 `row_bytes∈[4096,8192]`、`row_bytes%128==0`、输入与输出均 128B 对齐（`:1857-1881`）。
- 通用 `quantize_groups`（非 C600U 或未命中专属路径）：`Reduce = cub::BlockReduce<uint32_t,128>`，block 128；mode4/5 group_size=128，其余=32；MX 量化模式在 amax 前做 `bits &= 0xffff0000U`，mode4/5 不截断（`mcoplib/op/moe_init_routing_v4.cu:230-252`）。

### 4) C500/C600U 与 Triton/Gluon 派生的门槛

- `mcoplib/mcoplib/triton_quantize_k_cache.py:52-57` 的 `_single_token_num_warps` 以设备名 `METAX C500` 判断 1 warp/其余 4 warp；`_launch_all_groups` 仅在 `num_tokens > 32768 && block_m == 4 && num_warps == 1 && _single_token_num_warps == 1` 时启用 Gluon kernel（`mcoplib/mcoplib/triton_quantize_k_cache.py:557-593`）；Gluon 的 layout 注释是“four rows × four groups × four reduction lanes = 64 physical lanes”（`mcoplib/mcoplib/triton_quantize_k_cache_gluon.py:22-37`），而 `GROUP_SIZE=128` 由 launcher 传入（`mcoplib/mcoplib/triton_quantize_k_cache.py:39-42`、`:583-585`）。这条路径的 per-lane 覆盖与 layout 注释的 64 lane/128 元素关系应上机用 `block_m=4` 校验。
- `mcoplib/mcoplib/triton_dsv4.py:5-15` 的 INT8 辅助用 half-away-from-zero 而非 RNE，clamp `[-127,127]`；launcher 要求 `H==64`、`D==128`、`cos_sin_cache.shape[-1]==64`，并只在 `T<2048` / 否则两种 grid 配置（`T<2048`: `cdiv(T,4)`、`BLOCK_T=4`；否则 `cdiv(T,2)`、`BLOCK_T=2`），`num_warps=1`（`:150-190`）；另注意该文件调用名 `_fused_indexer_q_rope_int8_quant_ntoken_opt_kernel`（`:173`）与定义名 `_fused_indexer_q_rope_int8_quant_ntoken_kernel`（`:22`）存在不一致，是固定快照中的未决源码缺口，不能直接当作可用路径。
- `mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:240-244` 用 `#ifdef _USE_C600_` 选择 `BLK=256`，否则 128；smoke 路径 `small = !trans_scale && m<=256`，`vec` 按 `num_elems < BLK*16*MIN_BLOCKS` 等阈值从 16 降到 8/4（`:250-274`）；`trans_scale` 且 `G>=8 && m>=32` 时使用 workspace + `transpose_scale_kernel`，否则 scatter（`:256-281`）。这些是 shape 相关的分派门槛，不是纯数值选择，换 shape 可能改变 block 大小/转置路径但不改变数学语义（仍应做 bit parity 检查）。

## 硬件约束方程与执行流

### 1) 量化块/线程覆盖方程

设一个量化组大小 `G_q`（例如 128），每线程处理 `V` 个元素，每个物理 wave 宽度 `W`（32 或 64），则：

```text
G_q = L_g * V            (L_g = 每组的逻辑 lane 数；如 vLLM reg: 8*16=128；SGLang: 128/V 个 lane)
tokens_per_block / groups_per_block 由 grid/block 反推：
  blocks_x = ceil(num_groups / groups_per_block)        (per_token_group_quant)
  或 grid = ceil(token_num / M) per PATH A               (scale_dynamic_quant)
shuffle_mask 必须与 L_g、W 及组在物理 wave 中的位置一致：
  mask 的 popcount 至少覆盖 L_g 个参与 lane；
  若 L_g < W，必须显式 width=L_g（或按物理 lane 生成 mask），不能只用默认 0xffffffff。
```

具体实例：
- `scale_dynamic_quant` PATH A：`c16 = H/16`，`NT16 = round_up(per,64)`，每 block 线程是 64 的倍数；`M` 与 `NR` 决定 `grid_m = ceil(token/M)` 与共享 scale 的复用次数；M 增大减少 grid、提高 smooth scale 复用，但 `M=4` 在 fp8 上会“halve grid & starve 28 APs”（源码实测注释，`mcoplib/op/scale_dynamic_quant.cu:573-601`）。
- `moe_init_routing_v4` C600U mode5：`G_q=128`，`W=64`，每 lane 2 个值，wave 数 `2`/CTA（128 线程）；mode3/9：`G_q=32`，每 subgroup 32 lane（`lane=threadIdx.x&31`），4 subgroup/CTA，因此 `W=64` 上每个物理 wave 容纳两个 32-lane subgroup，所有 128 lane 必须执行 shuffle（`mcoplib/op/moe_init_routing_v4.cu:896-920`）。
- MX4 direct scatter：`block=128`，两条 64-lane wave；每 token 的 `rankwave` 使用 `__shfl_sync(0xffffffffffffffffULL, cached_rank, k, 64)`，要求 `topk<=64` 且整 wave 参与（`mcoplib/op/moe_init_routing_v4_mx4.cu:207-241`）。
- NVFP4 writer：`block=64`（2 warps），warp0 32 lane × 16 元素 = 512 NoPE；warp1 32 lane × 2 元素 = 64 RoPE；reader `block=256`（8 warps），每 warp 1 token（`mcoplib/op/vllm/nvfp4_ds_mla_cache_kernels.cu:126-170`、`:180-237`）。

### 2) 量化执行流：从 bf16 到低比特

```
bf16/fp16 input
   │
   ├─ 选块/scale 语义
   │    ├─ per-token smooth: v = x*smooth; s=absmax/QMAX; q=round(v/s)
   │    ├─ per-group: local_absmax=max(eps,|x|); s=local_absmax/max_8bit
   │    ├─ UE8M0: s=2^ceil(log2(max(s,floor)))  (或 exp+(mant!=0))
   │    └─ MXFP4/NVFP4: amax over block (BF16 trunc or FP32); code=max_exp-emax...
   │
   ├─ 归约 amax：subgroup shuffle（width=32/64/16/8，mask 必须匹配）
   │    └─ 若 W=64：32/16-lane subgroup 需全 64 mask + 显式 width
   │
   ├─ 求 inverse / scale：1/s、ldexpf(1,127-code)、rcpf(s) 或 Markstein RN(x/448)
   │
   ├─ 量化值：clamp 到格式范围 → 编码
   │    ├─ FP8: __maca_cvt_float_to_fp8 / __builtin_mxc_cvt_pk4_f32tof8 / 位级 e4m3_satfinite_rne
   │    ├─ E2M1: 边界比较或 e2m1_bf16_rne → 偶低奇高打包
   │    └─ INT8: __float2int_rn 或 magic add → clamp
   │
   └─ 存储：值区 + scale 区（可能转置/置换；scale 可能是 fp32/e8m0/e4m3）
```

流中三个容易混淆的“同一公式、不同语义”点：
1. **scale 的倒数 vs 除法**：`scale_dynamic_quant` 用 `inv_scale = QMAX/absmax`，`quant_i8(v * inv_scale)`；`per_token_group_quant` 用 `inv_y = 1/y_s`，`clamp(x*inv_y)`；SGLang 用 `rcpf(scale)`；Triton 用 `y/y_s`。四者在浮点舍入上不同（乘倒数 vs 真除法），并且 `rcpf` 的次正规冲刷边界不同。
2. **clamp 的位置**：SGLang 在打包前 clamp ±448；`fused_silu_mul_block_quant` 只在 `HAS_SCALE_UB` 时 clamp；`scale_dynamic_quant` 的 arch1600 分支没有显式 clamp；`e4m3_satfinite_rne` 在编码内部对 ≥448/NaN 做饱和。不能假设所有路径都对 >448 发出有限编码。
3. **E2M1 的 NaN/inf/负零**：`e2m1(float)` 把 NaN 映到 7；`e2m1_bf16_rne` 把 NaN/∞ 的 BF16 饱和到 7（注释）；Triton 软件版没有显式 NaN 分支（`ax` 比较均 false，最终 code=7 当 `a>5` 或 `isnan(a)` 为 false? 实际上 `tl.where` 对 NaN 将其保留为 0 或最后的 7? 需按 Triton 语义实测；注释只声称 [-6,6] 位级一致）；负零在软件 `sign = x<0` 路径可能丢符号。跨实现比较必须包含 NaN、±inf、±0、恰好边界的测试。

### 3) 硬件资源与 shape-regime 选择

`mcoplib/op/scale_dynamic_quant.cu:21-30` 的注释给出 C600-U 参考参数：warp=64、至多 32 warps/AP、128 KB SMEM、255 reg/thread、mpc=28 APs、单 die HBM copy 实测 ~1.26 TB/s。源码的路线/node 选择直接围绕这些约束：
- WARP-PER-TOKEN 省掉跨 warp `__syncthreads`，但要求 `H%1024==0`、`NRv<=8`；`WPB` 是 occupancy 旋钮，默认 4（`mcoplib/op/scale_dynamic_quant.cu:501-543`）。
- PATH A 的 `NR=2` 在 `c16>=384`（H≥6144）才启用，因为大 H 下“barrier-bound”：源码注释给出裸 copy 1243、no-reduce 1049、full 800 @H=8192 GB/s 的对照，cross-warp reduce 约占 25% 成本；NR=2 让一个 block 跨行、warp 数减半，降低跨 warp barrier（`mcoplib/op/scale_dynamic_quant.cu:557-567`）。
- `M=4` 对 int8 在 `token>=8192 && c16>=128` 才启用，因为窄行 H=1024 时 block 只有 1 个 warp，4 token 串行在一个 warp 上反而慢（`mcoplib/op/scale_dynamic_quant.cu:581-595`）。
- PATH B 用 `VPT=8` 的 16B/线程（`float4` 读 8 bf16、`int64` 写 8 int8）并保持 block 为 64 的倍数；它的 `cols` 阈值表覆盖 H≤32768，超出落 generic（`mcoplib/op/scale_dynamic_quant.cu:648-668`）。

这些是“源码注释记录的实测/设计约束”，不是本卡重新测量的性能结论；迁移到 C500/C550 时 warp/AP/SMEM 参数不同（见 [C600U 软件证据](../../../metax/hardware/guides/c600u-software-evidence.md) 与 [C550 FP4 概念卡](../../../metax/maca/concepts/hyp-c550-fp4.md)），不能直接沿用 C600U 的 M/NR 默认。

## Trick / 陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| `scale_dynamic_quant` 的 `inv = QMAX/absmax` 一次乘、不逐元素除 | 省除法指令与延迟 | 需要先求 absmax；`absmax=0` 时未定义/需调用方避免 | 与 `x/scale` 的舍入不同（乘倒数 vs 真除）；源码把它作为固定参考语义 | absmax 很小/为 0、或需要与真除逐位一致时 | 数值/算子实现 |
| SGLang `RN(absmax/448)` 的 Markstein 2-FMA | 修正 fast-math 下 1 ULP 误差 | 多 2 次 FMA；只对有限值保证，±inf 特殊处理 | 把 `absmax*fl(1/448)` 修正为 `RN(absmax/448)`；约 54% scale 若不修正会变 1 ULP | 编译器未开 fast-math、或输入为 NaN/非规格化边界；需要重新验证 | 数值/编译链 |
| `__builtin_mxc_rcpf(scale)` 而非 `448*rcpf(absmax)` | 避免 rcpf 提前冲刷 | 仍依赖硬件 rcpf 精度；scale 需先正确算出 | 防止 `absmax>~8.5e37` 时整组 scale 变 0；scale 参数离冲刷点远 448 倍 | 手动改写成 `1/scale` 或 `448*rcpf(absmax)` 会破坏大值组 | 数值/指令选择 |
| `__builtin_mxc_cvt_pk4_f32tof8` 前 clamp ±448 | 保留 4-wide 硬件打包 | 每个元素多 fmin/fmax；只解决溢出，不解决 NaN 顺序 | 避免 >464 发出 `0x7f/0xff` NaN；`fmaxf` 先折叠 NaN 到 -448 与 vLLM regs 参考对齐 | 忘记 clamp 时 NaN/±inf/溢出输入会污染下游 GEMM；若先 `fminf` 再 `fmaxf`，NaN 语义改变 | 数值/量化 |
| UE8M0 用 `exp+(mant!=0)` 上取整 | 让 scale 是精确 2 的幂、指数搬移即可反量化 | scale 比真实 absmax 偏大（最多 2×），动态范围损失 1 bit | 保证 `\|x\|/scale<=1`；不是最近舍入；与 `log2/ceil` 实现位级一致 | 需要最小化量化误差、或输入为 0/负值未取 abs 时；`mant` 进位溢出需处理 exp=255 | 数值/Scale |
| MXFP4 amax 从 BF16 截断值导出（`&0x7fff0000`） | 省 FP32 max 位宽比较；与 BF16 输入对齐 | 丢掉 BF16 小数低位；与 full-FP32 amax 结果可能不同 | scale 由截断后指数决定；值再 `value*inverse` 经 BF16 舍入后 RNE 到 E2M1 | 输入是 FP16（需先截断 BF16）或要求 full-FP32 amax 的参考实现；边界值会差 1 个 scale/code | 数值/格式 |
| MXFP4 偶低奇高 nibble 打包 | 一个字节存 2 个 E2M1，减少 2× 写流量 | 任何字节序交换都会把相邻元素对调；scale 区必须与值区同步 | 低 nibble=偶元素、高 nibble=奇元素；`cvt.rn.satfinite.e2m1x2` 的 source 顺序是 high 先/低后（`a` 高、`b` 低） | 误用 `(lo<<4)\|hi`、或在 reader 侧按高 nibble=even 解包，结果成对错位 | 布局/位级 |
| NVFP4 scale 的 8×4→4×8 置换 `8*(s&3)+(s>>2)` | 让 4 个量化线程的 scale 连续写 8 字节 | scale 字节顺序与语义块号非线性；reader/writer 必须共用同一置换 | 第 s 个 16 元素块的 scale 落在 `320 + 8*(s&3)+(s>>2)`；错位则整块反量化用错 scale | 只改 writer 不改 reader/FlashMLA `config.h`；`static_assert` 只校验置换是排列，不校验两端一致 | 布局/ABI |
| NVFP4 只在 SM100 family-specific 编译原生 e2m1 | 避免在旧架构上生成不支持指令 | 非 native 路径 `__trap()`，host 还会检查 `ENABLE_NVFP4_SM100`/major==10 | 原生 `cvt.rn.satfinite.e2m1x2` 与软件 RNE 在 [-6,6] 一致，但 NaN/负零细节需对照 | 在 MACA 或非 SM100 上尝试启用会直接报错/trap；不要用 `__CUDA_ARCH__` 兼容值绕过 | 编译/平台门禁 |
| 64-lane wave 上按 32-lane 逻辑组用 mask | 减少跨组 shuffle/通信 | mask 必须匹配组在物理 wave 的位置；默认 32-bit 不够 | 归约结果只覆盖目标组则数学正确；mask 漏 lane 会混入其他组或未初始化值 | 用 `0xffffffff` 做 64-lane 归约、或 16-lane 子组不传 `width`/不生成正确 mask | 同步/归约 |
| `SDQ_M`/`NR=2`/`WPB` 的 shape 阈值调参 | 提升 smooth scale 复用、减少 barrier/occupancy 冲突 | 只对特定 H/token 区间和输出 dtype 成立；源码注释是实测值，不是跨卡定律 | 不改数学结果（同语义），但不同 M 的 token 归约顺序/分块可能影响浮点加法顺序吗（per-token 独立，理论不变） | 在 C500/C550 或小 token/窄 H 上盲目照搬 C600U 阈值，可能 grid 饥饿/单 warp 串行 | 调度/性能 |
| Triton 软件 E2M1 替代 PTX | 避免 MACA Triton 3.6/maca 3.8 `load_binary` 失败 | 额外比较/选择；`-0.0` 符号与 NaN 可能不同 | 在 [-6,6] 声明与 PTX 位级一致；NaN/±inf/负零需单独回归 | 在支持 PTX 的 assembler 上不必要地走软件路径（性能损失），或未测 NaN 就宣称全等 | 数值/工具链 |

## 源码证据（固定 HEAD）

以下均为 MetaX-MACA 固定源码快照；正文引用使用 `repo/path:start-end` 形式。

| 来源 | 固定 HEAD | 关键文件/行 | 读到的契约 |
|---|---|---|---|
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/scale_dynamic_quant.cu:10-98,485-717` | per-token int8/FP8 QMAX、smooth scale、PATH A/B/WARP-PER-TOKEN 分派与 host 约束 |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/moe_init_routing_v4.cu:44-115,155-163,199-318,896-920,1857-1914` | mode2/3/4/5/9 布局、E2M1/e4m3 位级编码、C600U 64-lane/32-subgroup/direct scatter 门禁 |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/moe_init_routing_v4_mx4.cu:9-258` | MXFP4 fragment32、BF16 截断 amax、direct scatter 与 rankwave |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/nvfp4_ds_mla_cache_kernels.cu:24-270` | NVFP4 352B 布局、scale 置换、native SM100 门禁、writer/reader |
| vLLM-metax | `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `csrc/libtorch_stable/cache_kernels.cu:988-1043`；`vllm_metax/models/deepseek_v41/metax/ops/kv_cache_int8.py:683-740,979-1068` | NVFP4 host 拒绝、KV int8 576B/584B 布局、indexer FP8/MXFP4/INT8 模式与软件 E2M1 |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:1-175,331-420` | indexer 三模式块/scale/打包、e2m1 软件与 PTX 回退、ue8m0 公式 |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_quantize_k_cache_gluon.py:1-72`；`mcoplib/mcoplib/triton_quantize_k_cache.py:39-57,557-593` | Gluon C500 layout、magic FP8 舍入、group=128 启动门禁 |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_dsv4.py:1-15,150-190` | half-away-from-zero INT8、launcher shape 与 kernel 名称不一致缺口 |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/sglang/csrc/quantization/fp8_quantize_kernel.cu:106-205,225-281`；`unit_test/test_op_sglang_per_token_cast_to_fp8.py:1-45` | 128 组、Markstein 除法、rcpf 冲刷、非饱和打包与 C600-U 实测契约 |
| vLLM-metax | `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:21-100,187-304`；`csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:14-41` | group scale/UE8M0/寄存器路径、E4M3 次正规数修正 |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu:13-60,243-268,448-449`；`op/vllm/quantization/gptq/hgemm_gptq.h:198-209` | FP8/INT8 融合 SwiGLU、clamp 条件、BF16 手工 RNE |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/sglang/csrc/elementwise/dsv4_norm_rope.cu:100-135`；`op/sglang/csrc/quantization/silu_mul_quant_varlen.cu:48-65`；`op/sglang/csrc/quantization/quantize_kernel.cu:53-69` | BF16 RNE/UE8M0 正指数、手工 f32→bf16 RNE |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_silu_mul_fp8_quant_deep_gemm.py:100-165,222-242,296-368` | SwiGLU/SiLU 的 per-group128 FP8、UE8M0 ceil、Triton fallback 约束 |
| sglang | `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `python/sglang/srt/layers/quantization/humming/native_b.py:97-115` | FP4→FP8 原生内建 `__builtin_mxc_cvt_pk8_f4tof8_scale_lo` 的符号分离与 microscale |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu:352-375` | Markstein `divRnByRcp` 与 E4M3 软件解码（修复内建 inf） |

## 未决问题与验证边界

- **未上机实测**：`status: draft`、`verify.unverified`。所有“位级一致/约 54% 1 ulp/1.26 TB/s/实测 800 GB/s”等数字来自源码注释或单元测试声明，未在本卡环境复测；迁移到 C500/C550/C600U 时需重新跑逐字节/逐样本对照。
- **SDK 版本依赖的 FP8 内建**：`mcoplib/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh:57-98` 与 `mcoplib/unit_test/test_convert_fp8.py:47-65`（该测试在前卡中引用）指向 `__MACA_ARCH__ >= 890` 的 `__maca_cvt_fp8_to_halfraw` 缺陷；`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:14-41` 的 E4M3 次正规数修正只针对 SDK 3.9.1.6。不同 SDK 是否修复、写入方向 `__maca_cvt_float_to_fp8` 是否与软件 `e4m3_satfinite_rne` 完全一致，未逐一确认。
- **非饱和打包的精确阈值**：SGLang 测试头写 `>464` 时 `__builtin_mxc_cvt_pk4_f32tof8` 非饱和（`mcoplib/unit_test/test_op_sglang_per_token_cast_to_fp8.py:18-23`）；`scale_dynamic_quant` 的 arch1600 分支没有显式 clamp（`mcoplib/op/scale_dynamic_quant.cu:79-87`），其值域是否在所有输入下严格 ≤448（包括 absmax 舍入/NaN/Inf）未证明；需要针对 NaN、±inf、absmax=0、max bf16 值逐 case 验证。
- **Triton 软件 E2M1 的 NaN/负零**：`mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:51-66` 只声明在 [-6,6] 内与 PTX 位级一致；`sign = tl.where(x < 0.0, 8, 0)` 对 `-0.0` 不置符号，NaN 的 `tl.where` 行为依赖 Triton 比较语义，需用输入 `[-0.0, 0.0, NaN, +inf, -inf, 0.25, 0.75, 5.0]` 做金标准对照。
- **MoE routing 的 scale 形状/直写条件**：`mcoplib/op/moe_init_routing_v4.cu:88-96` 的 mode9 scale 形状 `[cap,ceil(hidden/64),2]` 与 `mcoplib/op/moe_init_routing_v4_mx4.cu:193-198` 的 `scale_dst` 按 `hidden/32` 字节写入的对应关系由 `groups == l.scale_bytes` 与 direct_mx4_scatter 条件保证（`mcoplib/op/moe_init_routing_v4.cu:1900-1913`）；当 hidden=4096/8192 时的 layout 对应需上机检查；非 C600U 或 hidden 越界时走通用 `quantize_groups`，两条路径的位级 output（尤其 BF16 截断 amax 与 mode4/5 FP32 scale）尚未逐例对比。
- **Gluon layout 与 GROUP_SIZE 注释张力**：`mcoplib/mcoplib/triton_quantize_k_cache_gluon.py:33-37` 注释“4 rows ×4 groups ×4 reduction lanes = 64 physical lanes”，而 launcher 传 `GROUP_SIZE=128`（`mcoplib/mcoplib/triton_quantize_k_cache.py:39-42,583-585`）；`BlockedLayout([1,1,16],[4,4,4],[1,1,1],[2,1,0])` 的每线程/每 lane 实际覆盖需在 C500 上以 `num_tokens>32768,block_m=4,num_warps=1` 验证；当前不能仅凭注释断言 128 元素组恰好由 4 个 reduction lane 覆盖。
- **`triton_dsv4` 调用名缺口**：`mcoplib/mcoplib/triton_dsv4.py:173` 调用 `_fused_indexer_q_rope_int8_quant_ntoken_opt_kernel`，而定义在 `:22` 为 `_fused_indexer_q_rope_int8_quant_ntoken_kernel`；固定快照中该名字不匹配可能导致 `NameError`，应视为未完成/未验证路径，除非实际运行证明有动态注入。
- **NVFP4 在 MACA 不可用**：`mcoplib/op/vllm/nvfp4_ds_mla_cache_kernels.cu:6-8,24-32` 与 `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:1026-1043` 明确需要 SM100 family-specific 目标与 `ENABLE_NVFP4_SM100`；MACA 上不要尝试打开该开关；本卡仅记录其数值/布局契约供跨平台对照。
- **跨实现 scale 一致性的范围**：`scale_dynamic_quant` 的 `inv=QMAX/absmax`、`per_token_group_quant` 的 `1/y_s`、SGLang 的 `rcpf(scale)` 与 Triton 的 `y/y_s` 在大多数输入上接近但不保证逐位一致；若下游需要 bit parity，必须固定参考实现（例如 SGLang 测试头的 vLLM reference ops）、编译器 fast-math 开关与 scale 计算顺序，并补充边界样本（0、1e-4、最大 bf16、NaN、±inf、恰好 RNE 中点）。
- **性能判断边界**：源码中的 `PIPE`、`NR=2`、`M=4`、`WPB`、`BLOCK=256/128` 等分派是特定硬件/形状的调参；本卡不复述为速度承诺。C500/C550/C600U 的 warp、AP、SMEM、L2 参数不同，需按目标卡重新测量，相关硬件约束见 [跨芯片架构约束与宏分派](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md) 与 [C600U 软件证据](../../../metax/hardware/guides/c600u-software-evidence.md)。

## 相关卡

- [mxcc 编译参数、LLVM pass 与 spill 诊断](mxcc-compiler-flags-llvm-passes-and-spill-diagnosis.md)
- [MACA 算子路线选择：mcBLASLt / mcTlass / mcoplib / mcTriton](maca-kernel-route-selection-mcblaslt-mctlass-mcoplib-mctriton.md)
- [cu-bridge / cucc：CUDA→MACA 宏、头文件与 ABI 迁移参考](../../../metax/maca/guides/cu-bridge-cucc-cuda-to-maca-macros-and-abi-reference.md)
- [mcoplib 融合 MoE/量化 GEMM 与 MHC kernel](../optimizations/mcoplib-fused-moe-quant-gemm-and-mhc-kernels.md)
- [mcoplib TopK/Histogram/HiSparse 与 NVFP4 MLA cache](../operators/mcoplib-topk-histogram-hisparse-and-nvfp4-mla-cache.md)
- [C550 FP4 概念卡](../../../metax/maca/concepts/hyp-c550-fp4.md)
- [MACA ONNX 转换器与量化精度](../../../metax/maca/guides/maca-onnx-converter-quantizer-precision.md)
- [跨芯片架构约束与宏分派](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)
- [C600U 软件证据](../../../metax/hardware/guides/c600u-software-evidence.md)
