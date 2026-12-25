---
type: Optimization
title: 'MACA Map 类流水线与技巧：RoPE/QK-Norm、Activation、动态量化与向量化'
description: 跨 sglang/vLLM-metax/mcPytorch/mcoplib 的 map 类合并：RoPE 与融合 QK-norm+RoPE 的二维正交旋转（可分块缩放、几何频率、NeoX 对合配对、vLLM BF16 early return）、SiLU-and-Mul/SwiGLU/GELU 融合与 clamp 顺序、动态 FP8/INT8/FP4 量化（rcpf 缩放、Markstein 精确除法、UE8M0 位技巧、C600-U pk4 打包、fminf(fmaxf) NaN 折叠）、128B 向量化/thread coarsening/谓词化 ldg+BSM 与 GVM/BSM 节流陷阱；含 SMEM/寄存器方程、Slot 2 时序、Trick 五问与固定 HEAD 证据；status draft，无上机复测。
tags:
- task.optimization
- task.design
- task.validation
- topic.operators
- topic.quantization
- topic.performance
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: sglang-fused-qknorm-rope
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/elementwise/fused_qknorm_rope.cuh#L38-L245
  locator: python/sglang/kernels/jit/csrc/elementwise/fused_qknorm_rope.cuh
  role: implementation
- key: sglang-rope
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/elementwise/rope.cuh#L51-L240
  locator: python/sglang/kernels/jit/csrc/elementwise/rope.cuh
  role: implementation
- key: sglang-qknorm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/elementwise/qknorm.cuh#L33-L179
  locator: python/sglang/kernels/jit/csrc/elementwise/qknorm.cuh
  role: implementation
- key: sglang-activation
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/elementwise/activation.cuh#L25-L151
  locator: python/sglang/kernels/jit/csrc/elementwise/activation.cuh
  role: implementation
- key: sglang-warp
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/include/sgl_kernel/warp.cuh#L42-L127
  locator: python/sglang/kernels/jit/include/sgl_kernel/warp.cuh
  role: header
- key: sglang-utils
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh#L132-L155
  locator: python/sglang/kernels/jit/include/sgl_kernel/utils.cuh
  role: header
- key: vllm-fused-qknorm-rope
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu#L102-L305
  locator: csrc/libtorch_stable/fused_qknorm_rope_kernel.cu
  role: implementation
- key: vllm-pos-encoding
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/pos_encoding_kernels.cu#L8-L101
  locator: csrc/libtorch_stable/pos_encoding_kernels.cu
  role: implementation
- key: vllm-activation
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/activation_kernels.cu#L109-L229
  locator: csrc/libtorch_stable/activation_kernels.cu
  role: implementation
- key: vllm-vec-utils
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cuda_vec_utils.cuh#L45-L146
  locator: csrc/libtorch_stable/cuda_vec_utils.cuh
  role: header
- key: vllm-layernorm-quant
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/layernorm_quant_kernels.cu#L67-L155
  locator: csrc/libtorch_stable/layernorm_quant_kernels.cu
  role: implementation
- key: vllm-per-token-group-quant
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu#L185-L269
  locator: csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu
  role: implementation
- key: vllm-fused-silu-block-quant
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/fused_kernels/fused_silu_mul_block_quant.cu#L15-L110
  locator: csrc/libtorch_stable/quantization/fused_kernels/fused_silu_mul_block_quant.cu
  role: implementation
- key: mcpytorch-activation
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/ActivationSiluKernel.cu#L30-L64
  locator: aten/src/ATen/native/cuda/ActivationSiluKernel.cu
  role: implementation
- key: mcpytorch-activation-gelu
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/ActivationGeluKernel.cu#L24-L72
  locator: aten/src/ATen/native/cuda/ActivationGeluKernel.cu
  role: implementation
- key: mcpytorch-activation-glu
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/ActivationGluKernel.cu#L30-L40
  locator: aten/src/ATen/native/cuda/ActivationGluKernel.cu
  role: implementation
- key: mcoplib-scale-dynamic-quant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L55-L205
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: mcoplib-scale-dynamic-quant-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L493-L540
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: mcoplib-fp8-quant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/quantization/fp8_quantize_kernel.cu#L106-L205
  locator: op/sglang/csrc/quantization/fp8_quantize_kernel.cu
  role: implementation
- key: mcoplib-vec-dtypes
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/include/vec_dtypes.cuh#L190-L220
  locator: op/sglang/include/vec_dtypes.cuh
  role: header
- key: mcoplib-fused-silu-quant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu#L644-L715
  locator: op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu
  role: implementation
- key: mcoplib-moe-swiglu-dq
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_swiglu_dq.cu#L180-L225
  locator: op/moe_swiglu_dq.cu
  role: implementation
- key: mcoplib-moe-scatter-quant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_scatter_dynamic_quant.cu#L52-L141
  locator: op/moe_scatter_dynamic_quant.cu
  role: implementation
- key: mcoplib-moe-init-routing
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L227-L296
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: mcoplib-moe-init-routing-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L1850-L1910
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: mcoplib-utils-predicated
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/utils.cuh#L140-L220
  locator: kernel/utils.cuh
  role: header
- key: mcoplib-guides-c500
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L644-L740
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md
  role: reference
- key: mcoplib-guides-c600
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L200-L255
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: mcoplib-guides-c600-case
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L609-L700
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: mcoplib-guides-c600-fp8
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L1000-L1060
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: mcoplib-gemm-guide
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md#L301-L335
  locator: Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md
  role: reference
aliases:
- maca-map-rope-activation-quant
- fused QK norm RoPE
- SwiGLU dynamic quant
- scale_dynamic_quant
- fp8 per token group quant
- UE8M0 scale
- C600-U cvt_pk4_f32tof8
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: rope-qknorm-algebra-and-dispatch
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - sglang-fused-qknorm-rope
  - sglang-rope
  - sglang-qknorm
  - vllm-fused-qknorm-rope
  - vllm-pos-encoding
  note: RoPE 是二维正交旋转（成对 (2k,2k+1) 或 NeoX 前后半配对），可逆且保持范数；RMSNorm 的逐元素缩放与旋转可交换，故融合等价但改舍入顺序。sglang 每 warp 一头、interleave 用几何频率 freq*=ratio、NeoX 用 shfl_xor 对合配对；vLLM 单头/多 token-head 两档，USE_MACA 下 BF16 early return 为 no-op，NTokenHeads 用 cp.async 搬 cos/sin 但 MACA 上退化为同步。
- id: rope-qknorm-timelines
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - sglang-fused-qknorm-rope
  - sglang-rope
  - vllm-fused-qknorm-rope
  - vllm-pos-encoding
  - sglang-warp
  note: 单轮以 head_dim=128、32 逻辑 lane、每线程 4 元素估计：sglang SMEM=0 但每元素 __sincosf，vLLM NTokenHeads SMEM=warps*(rotary_dim*elem+HPW*2*head_dim)，HPW=8 时 18 KiB；vLLM 单头 0 SMEM 仍需读 cos_sin_cache；逻辑 32-lane 掩码在 64-lane wave 上需配 width/掩码。
- id: activation-silu-gelu-fusion
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - sglang-activation
  - vllm-activation
  - mcpytorch-activation
  - mcpytorch-activation-gelu
  - mcpytorch-activation-glu
  - mcoplib-fused-silu-quant
  - mcoplib-moe-swiglu-dq
  - vllm-fused-silu-block-quant
  note: SiLU(x)=x/(1+exp(-x))、GELU exact=0.5x(1+erf(x/sqrt2))、GELU-tanh=0.5x(1+tanh(beta(x+0.044715x^3)))、SwiGLU=SiLU(gate)*up。MACA 路径用 __builtin_mxc_rcpf+__builtin_expf；clamp 在激活前（gate 上限、up 上下限），swiglu_limit 先夹紧再求 absmax。mcPytorch 与 sglang/vLLM 的融合 kernel 均保持元素局部映射与寄存器驻留，不改变数学定义。
- id: dynamic-quant-scaling-and-pack
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-scale-dynamic-quant
  - mcoplib-scale-dynamic-quant-dispatch
  - mcoplib-fp8-quant
  - mcoplib-vec-dtypes
  - mcoplib-moe-swiglu-dq
  - mcoplib-moe-scatter-quant
  - mcoplib-moe-init-routing
  - mcoplib-moe-init-routing-dispatch
  - vllm-per-token-group-quant
  - vllm-layernorm-quant
  - vllm-fused-silu-block-quant
  note: '量化 scale = absmax/QMAX（QMAX=127 int8 或 448 fp8_e4m3），inv_scale=QMAX*rcpf(absmax)（absmax=0 保护为 0）；per-token/per-group 两遍共享寄存器中的 fp32 值，第二次不再读 HBM。C600-U 在 __MACA_ARCH__>=1600&&<1700 用 __builtin_mxc_cvt_pk4_f32tof8 一次 4 元素；fp8_quantize_kernel 用 Markstein 2-FMA 求精确 absmax/448，再 rcpf(scale)，fminf(fmaxf(x,-448),448) 先折 NaN 后打包；int8 用硬件 RNE+clamp；per-group 用 8-lane/16-lane 子组 absmax；UE8M0 用指数位操作替代 log/exp。'
- id: vectorization-coarsening-predication-pitfalls
  kind: code
  section: Trick 五问速记
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-guides-c500
  - mcoplib-guides-c600
  - mcoplib-guides-c600-case
  - mcoplib-guides-c600-fp8
  - mcoplib-utils-predicated
  - mcoplib-gemm-guide
  - vllm-vec-utils
  - sglang-utils
  note: 128-bit/128B-per-thread 向量化是 C500/C600-U 头号杠杆（bf16 float4=8 元素=16B；每头 4 线程→128B/线程，256B/线程寄存器溢出回退）；thread coarsening 逐线程多元素/多 token 驻留摊薄 L2 重读，但 hidden=4096 一行 64 线程时每线程 128 fp32 会溢出；label ldg_b*_predicator 与 ldg_b*_bsm_predicator 做无分支谓词化全局/异步拷贝，配 arrive_gvmcnt 64+num / arrive_bsmcnt 4096+128*num；GVM<=12 安全、13-16 拥堵、>=17 严重，BSM 16 条目且 sts 不能连续周期发射；Slot 2 共享 MMA/VALU 但纯 vector 算子无 MMA 共存时是 VALU/TPE-bound；不要用多项式替代 __builtin_expf/__builtin_mxc_rcpf。
- id: quant-arch-gates-and-accuracy-boundaries
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-fp8-quant
  - mcoplib-scale-dynamic-quant
  - mcoplib-moe-scatter-quant
  - mcoplib-moe-init-routing
  - mcoplib-guides-c600-fp8
  - vllm-per-token-group-quant
  - vllm-layernorm-quant
  - vllm-fused-qknorm-rope
  note: f32→f8 pk4 仅在 __MACA_ARCH__ 1600..1699 且 vec_size 条件满足；C500 无该指令而走软件 narrow。__builtin_mxc_cvt_pk4_f32tof8 非饱和（>464 输出 0x7f/0xff NaN），必须在打包前 fminf(fmaxf(x,-448),448)；__builtin_mxc_rcpf 对次正规结果 flush-to-zero，448*rcpf(absmax) 在 absmax>~8.5e37 会静默全零，需先算 absmax/448 再 rcpf；f16tof8 路径经 fp16 双舍入；UE8M0 scale 牺牲动态范围换位精确；vLLM BF16 fused_qknorm_rope 是 no-op，审计时需转查 mcoplib/minimax 变体。
gaps:
- 无 C500/C550/C600-U 实机数值与带宽复测；128B/线程、thread coarsening 与 pk4 的收益仅来自 mcoplib 指南案例记录。
- __builtin_mxc_cvt_pk4_f32tof8 与 f16tof8 在 1600/1610 上的 RNE/饱和/NaN 语义需逐比特对照 torch e4m3 参考实现。
- 谓词化 ldg_b*_predicator/bsm 在 64-lane wave 下与普通 ldg 的发射差异、arrive 计数与 barrier 语义未实测。
- vLLM per_token_group_quant 的 8-lane mask 0xffu<<(threadIdx.x&24u) 在 wave64 上是否覆盖 lane 32-63 与子组 width 语义需实测。
- RoPE 融合中 rsqrtf 与旋转乘序改变舍入，长上下文累积误差与 UE8M0 2 的幂 scale 的精度边界需模型级验证。
---
# MACA Map 类流水线与技巧：RoPE/QK-Norm、Activation、动态量化与向量化

## 核心结论与范围

本卡合并 `sglang@1c1ca8ba`、`vLLM-metax@2b99eff7`、`mcPytorch@eda08b2f`、`mcoplib@39511c53` 的 map（逐元素/可逆变换）类证据：RoPE 与融合 QK-norm+RoPE、SiLU-and-Mul/SwiGLU/GELU 激活融合、动态 FP8/INT8/FP4 量化，以及跨这些 kernel 复用的向量化、thread coarsening 与谓词化访存技巧。基础硬件、寄存器与 GVM/BSM/Slot 2 口径沿用 [c500](../../../metax/hardware/guides/c500.md)、[c500-vector-unit](../../../metax/hardware/guides/c500-vector-unit.md)、[memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)；跨芯片宏与陷阱见 [cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)；reduce 类（norm/softmax/topk）见 [maca-reduce-norm-softmax-topk-collectives](maca-reduce-norm-softmax-topk-collectives.md)。

- **RoPE 是可逆正交变换，QK-norm 是可交换的对角缩放**：配对旋转保持二维范数，RMSNorm 的逐元素缩放与旋转矩阵可交换，所以 `norm→rope` 可融合进单核，但 `rsqrtf` 与旋转乘序改变舍入（`sglang/python/sglang/kernels/jit/csrc/elementwise/fused_qknorm_rope.cuh:78-245`；`vLLM-metax/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu:102-305`）。注意 vLLM 的 `USE_MACA` 分支对 BF16/bf16 cache 直接 early return，该融合对 BF16 是 no-op（`vLLM-metax/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu:117-123,303-305`）。
- **Activation 融合是元素局部映射 + 寄存器驻留**：SiLU/GELU 是逐元素非线性，SiLU-and-Mul/SwiGLU 只需配对 gate/up；融合进动态量化后，`[tokens,hidden]` 中间张量免去一写一读（`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:644-740`；`mcoplib/op/moe_swiglu_dq.cu:180-225`）。
- **动态量化 = 归约 absmax → scale/inv_scale → 向量化打包**：`scale=absmax/QMAX`、`inv_scale=QMAX*rcpf(absmax)`（int8 QMAX=127、fp8 e4m3 QMAX=448），fp32 值留寄存器第二遍不再读 HBM（`mcoplib/op/scale_dynamic_quant.cu:55-90,165-205`）。C600-U 有 4-wide `__builtin_mxc_cvt_pk4_f32tof8`（`__MACA_ARCH__>=1600 && <1700`，`mcoplib/op/scale_dynamic_quant.cu:67-87`；`mcoplib/op/sglang/include/vec_dtypes.cuh:190-210`）。
- **fp8 量化有多处精度/正确性边界**：`__builtin_mxc_cvt_pk4_f32tof8` 非饱和、超 464 出 NaN，须先 `fminf(fmaxf(x,-448),448)`；`__builtin_mxc_rcpf` 次正规 flush-to-zero，`448*rcpf(absmax)` 在 absmax>~8.5e37 会静默全零，故先用 Markstein 精确求 `absmax/448` 再 `rcpf(scale)`（`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:160-200`）。
- **向量化与并行粒度**：每个线程搬运 128B（bf16 32 元素）是 mcoplib 实测甜点；8B→128B 是 C600-U RMSNorm 案例 3.26× 的主因，256B/线程寄存器溢出回退；moe swiglu 案例 hidden=4096 一行 64 线程时每线程 128 fp32 溢出亦回退（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:225-252,609-700`）。
- **谓词化与异步拷贝**：mcoplib 统一封装 `__builtin_mxc_ldg_b{32,64,128}[_bsm]_predicator` 与 `arrive_gvmcnt(num)=64+num`、`arrive_bsmcnt(num)=4096+128*num`（`mcoplib/kernel/utils.cuh:140-220`；`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:301-335`）。GVM/BSM 的容量与发射限制沿用基线：GVM≤12 安全、13-16 拥堵、≥17 严重；BSM 16 条目且 `sts` 不能连续周期发射（口径继承 [c500-vector-unit](../../../metax/hardware/guides/c500-vector-unit.md) 与 [c500](../../../metax/hardware/guides/c500.md)；未在 13 仓源码中新增量化证据）。

## 数学结构与 Shape-Regime 切换表

### 代数结构与不变量

1. **RoPE 的二维正交旋转**：对每对 `(2k, 2k+1)`（interleave）或 `(i, i+rotary_dim/2)`（NeoX），变换为 `[x cosθ - y sinθ, y cosθ + x sinθ]`，矩阵行列式 1，保持 `x²+y²`，逆变换仅需 `sinθ→-sinθ`（`vLLM-metax/csrc/libtorch_stable/pos_encoding_kernels.cu:8-37`；`sglang/python/sglang/kernels/jit/csrc/elementwise/fused_qknorm_rope.cuh:150-245`）。同 token 同头位置共享同一 `(cos,sin)`，故可缓存/复用；interleave 下频率是几何级数 `freq[k]=freq[0]·ratio^k`、`ratio=base^(-2/rotary_dim)`，可把每对一次 `powf` 降为一次乘法（`sglang/python/sglang/kernels/jit/csrc/elementwise/fused_qknorm_rope.cuh:164-177`）。
2. **Norm 与旋转可交换**：RMSNorm 是 `x_i · rsqrt(mean(x²)+eps) · w_i`，逐元素对角缩放，左乘旋转矩阵与缩放可交换；LayerNorm 同理（减去均值是平移，旋转保持分量和只在全维旋转时成立；QK-norm 用 RMSNorm 或逐头 LayerNorm 时源码均先归一化后旋转，融合等价但舍入路径不同）。sglang 用 warp 内 sum-of-squares + shuffle；qknorm.cuh 走 `__shfl_xor_sync` 求和与 `rsqrtf`（`sglang/python/sglang/kernels/jit/csrc/elementwise/fused_qknorm_rope.cuh:110-150`；`sglang/python/sglang/kernels/jit/csrc/elementwise/qknorm.cuh:33-179`）。
3. **Activation 的逐元素性**：SiLU、GELU（exact 与 tanh 近似）、ReLU² 都是 `f(x)`，其融合 `out=f(gate)*up` 不引入跨元素依赖；GELU exact 用 `erf`，tanh 近似用 `0.5·(1+tanh(β(x+0.044715x³)))`（`sglang/python/sglang/kernels/jit/csrc/elementwise/activation.cuh:25-45`；`vLLM-metax/csrc/libtorch_stable/activation_kernels.cu:165-229`；`mcPytorch/aten/src/ATen/native/cuda/ActivationGeluKernel.cu:24-72`）。MACA 侧 SiLU 用 `rcpf(1+exp(-x))` 以乘法替代除法（`mcPytorch/aten/src/ATen/native/cuda/ActivationSiluKernel.cu:30-64`；`mcoplib/op/moe_swiglu_dq.cu:183-190`）。
4. **量化的缩放分配律**：`x/s = x·(QMAX·rcpf(absmax))`，把每元素除法换成乘法；先 `swiglu_limit` 夹紧离群值再求 absmax，数学含义是“先限幅后量化”，保证 scale 不被单点极值摧毁（`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:700-740`；`mcoplib/op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu:644-715`）。
5. **UE8M0 的 2 的幂 scale**：`y_s = 2^ceil(log2(max(|absmax/QMAX|,1e-10)))`，位实现为尾数非零则指数 +1 再清尾数，与 `exp2f(ceilf(log2f(...)))` 逐位一致，免 log/exp；代价是只保留 2 的幂 → 动态范围让给精度（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:261-269`）。反量化因此是位精确的指数移位。
6. **FP4/低精度路由量化**：`moe_init_routing_v4` 的 `quantize_groups` 按 mode 选 group_size（mode 4/5→128，其余 32）、emax（MXFP4 mode9 emax=2 仅指数 scale，MXFP8 E4M3 emax=8，E5M2 emax=15，FP16 emax=15）、BF16 位截断求 amax，mode9 把两个 e2m1 nibble 打包进一字节（`mcoplib/op/moe_init_routing_v4.cu:227-296`）；C600-U 且 `warpSize==64` 时可选 MX subgroup/FP8 warp groups 与 direct MX4 scatter 路径（`mcoplib/op/moe_init_routing_v4.cu:1850-1910`）。

### RoPE / 融合 QK-Norm+RoPE 的 Shape-Regime 切换表

| 实现 / Regime 区间 | 硬件瓶颈 | Tile & Stage | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| sglang `fusedQKNormRopeKernel`（head_dim 64/128/256，interleave） | SFU/TPE（每对一次 `__sincosf`） | 1 warp(32 逻辑 lane) 处理 1 (token,head)；每线程 `head_dim/32` 元素，`vec_T=AlignedVector<bf16, numElems>` | in-place QKV；sum-of-squares→格内归约→RoPE（几何频率 `freq*=freq_ratio`，对 (e0,e1) 直接旋转换元，省 elements2/cos/sin 数组）→向量写回 | 模板 `<head_dim, interleave, yarn>`，`static_assert(head_dim%64==0)`（`sglang/python/sglang/kernels/jit/csrc/elementwise/fused_qknorm_rope.cuh:78-245`） |
| sglang 同上（NeoX，`interleave=false`） | SFU/TPE + shuffle | 同上；每线程多 3 个 `numElemsPerThread` 数组 | `active_mask=0xffffffffu>>(32-rotary_lanes)`；`__shfl_xor_sync(active_mask, e, half_rotary_lanes)` 取配对并符号翻转；`dim_idx=(dim_idx*2)%rotary_dim`；每元素 `compute_freq`+`__sincosf` | `rotary_lanes` 必须为 2 的幂，host 拒绝非法值（`:192-240,302`） |
| sglang 独立 `rope.cuh` / `qknorm.cuh` | 带宽/SFU | 独立 kernel：rope 按 token×head，qknorm 按 head 归约 | 与融合相同代数但多一次 HBM 往返 | `sglang/python/sglang/kernels/jit/csrc/elementwise/rope.cuh:51-240`；`qknorm.cuh:33-179` |
| vLLM `fusedQKNormRopeKernel` 单 head（fp32 cache） | SFU/带宽 | 1 warp/ (token,head)；共享内存仅 qkv 临时 | 预计算 `cos_sin_cache` 查表；`rotary_dim*elem` 对齐；`USE_MACA` BF16 输入或 BF16 cache 直接 return（no-op） | `vLLM-metax/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu:102-305` |
| vLLM `fusedQKNormRopeKernelNTokenHeads`（HPW∈{1,2,4,8}） | 带宽/SFU/SMEM | `block=256`（8 个逻辑 warp）；每 warp 处理 HPW 个 (token,head)，同 token 复用 cos/sin | `cp.async` 以 16B 搬 cos/sin 到 SMEM，再读 QKV 分块；HPW 倍减少 SFU 计算；SMEM=`8*(rotary_dim*cache_elem + HPW*2*head_dim)`，HPW=8、head_dim=256 时接近 18 KiB 上限 | `token_heads_per_warp ∈ {1,2,4,8}`；`rotary_bytes%16!=0` 回退单头（`fused_qknorm_rope_kernel.cu:312-538,596-690`） |
| vLLM `rotary_embedding` 独立路径 | 带宽 | 每 block 1 token，`apply_rotary_embedding` 遍历 `num_heads*embed_dim` | NeoX 用 `(rot_offset, embed_dim+rot_offset)`，非 NeoX 用 `(2r,2r+1)`；带 `inverse` 就地反转 sin；无 cos/sin 预计算时直接读 cache | `pos_encoding_kernels.cu:8-197` |

### Activation 与融合量化的 Shape-Regime 切换表

| 实现 / Regime 区间 | 硬件瓶颈 | Tile & Stage | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| sglang `act_and_mul_kernel`（SiLU/GELU/GELUTanh/ReLU2） | 带宽 | `kVecSize=kMaxVecBytes/sizeof(T)`（MACA `kMaxVecBytes=16`；bf16→8 元素）；每线程 1 个向量 | 向量 load gate/up → fp32 逐元素激活×up → 可选 `kRoundActivation` 先舍入激活再乘 → 向量 store；支持 `kReuseInput` 原地写回与 MoE `kFilterExpert/kFilterSorted` 跳过 | 模板 `<T,kAct,kUsePDL,kFilterExpert,kRoundActivation,kReuseInput,kClamp,kFilterSorted>`（`sglang/python/sglang/kernels/jit/csrc/elementwise/activation.cuh:78-151`；`utils.cuh:132-155`） |
| vLLM `act_and_mul_kernel`（SiLU/GELU/GELU-tanh） | 带宽 | `support_vec/sizeof(T)`；`use_vec=(d%vec_size==0)`，否则标量循环 | 向量路径 packed 类型一次算 2 元素；`silu_kernel` 用 `/`，`packed_silu_kernel` 用 `cast_to_float2`；`HAS_CLAMP` 时 gate 夹上限、up 夹上下限；`silu_and_mul_clamp` 传 alpha/beta | `vLLM-metax/csrc/libtorch_stable/activation_kernels.cu:109-229,254-340,358-460` |
| mcPytorch `silu_cuda` / `gelu` / `glu` | 带宽 | `gpu_kernel_maca_arity1/2` 逐元素；`opmath_t` 升精度 | MACA 分支 SiLU 用 `__builtin_mxc_rcpf(1+__expf(-x))`，反向用 `1/(1+__expf(-x))`；GLU 用 `a/(1+__expf(-b))` | `mcPytorch/aten/src/ATen/native/cuda/ActivationSiluKernel.cu:30-64`；`ActivationGluKernel.cu:30-40`；`ActivationGeluKernel.cu:24-72` |
| mcoplib C500 `fused_silu_mul_per_group_quant` | 带宽 | `GROUP=128`；`VEC∈{8,4,2}`；`SUBGROUP_LANES=128/VEC`（16/32/64）；`GROUPS_PER_WARP=64/SUBGROUP`（4/2/1）；block 64/128/256/512 按 hidden 档 | 128-bit 向量读 gate+up → 寄存器算 SiLU*up（rcpf+expf）→ 子组 shuffle absmax → `qmax*rcpf(absmax)` → int8/fp8 写；hidden==128 单组改 SMEM 树 | `mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:644-740`；`mcoplib/op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu:644-715` |
| mcoplib C600-U 案例 D `moe_swiglu_dq`（bf16→int8, hidden=1536） | 访存+SiLU 依赖链 | 1×64-lane warp/行；`VPT=H/(64·N)=3`；`block=64·WPB=256`；`grid=ceil(num_routed/WPB)` | 纯 warp-shuffle absmax（4 步 intra-16 `__shfl_down_sync_16` + 广播 + 2 步 xor 合并 4 组，0 SMEM/0 syncthreads）；smooth 行驻寄存器复用 RPW=4；fp8 路径用 `__builtin_mxc_cvt_pk4_f32tof8`；实测 101→593 GB/s，去 exp 探针 940 GB/s | `mcoplib/op/moe_swiglu_dq.cu:180-225`；`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:361-414` |
| vLLM `silu_and_mul_per_block_quant_kernel` | 带宽/延迟 | 1 block/(token, group)；`tid∈[0,group_size)`；`__shared__ float shared_max[group_size]` | 每线程读 1 gate+1 up，算 SiLU*up；shared 树归约找 group max；thread0 算 `group_scale=group_max/quant_range` 并受 `scale_ub` 上限；再量化写 | `vLLM-metax/csrc/libtorch_stable/quantization/fused_kernels/fused_silu_mul_block_quant.cu:15-110` |
| mcoplib `scale_dynamic_quant` 多 token（case K） | 带宽（摊薄 fp32 smooth L2 重读） | 按 dtype 选每 block token 数（fp8 M=2，int8 另档）；PATH B VPT=8 寄存器驻留；PATH A 多行 | `NUM_THREADS*NUM_REG*VPT` 列覆盖；两遍都从寄存器 `vreg` 读写；warp-per-token（VPT=16，H%1024==0，NR≤8）需显式开启 | `mcoplib/op/scale_dynamic_quant.cu:132-205,493-540`；`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:1065-1164` |
| mcoplib `scale_dynamic_quant` warp-per-token | 带宽/延迟 | 每 64-lane warp 1 token 行；`VPTW=16`；`NR=H/1024`（H=1024→1, 4096→4）；WPB 4 默认 | 纯 warp shuffle absmax（无 SMEM/无 `__syncthreads`）；每 warp 独立故无块级 barrier；仅 `SDQ_WARPROW` 开启且 `H%(64*16)==0` 时启用 | `mcoplib/op/scale_dynamic_quant.cu:207-235,493-540` |
| vLLM `per_token_group_quant`（FP8/INT8 group=128） | 带宽（32B/线程 load）+ 8-lane 归约 | `THREADS_PER_GROUP=8`；`VEC_SIZE=32/sizeof(T)=16`（bf16）；`GROUP_SIZE=8×16=128` | 每线程 2×uint4=32B load→16 bf16→fp32 求 absmax；8-lane 子组 xor(4/2/1)，`mask=0xffu<<(threadIdx.x&24u)`；`y_s=absmax/max_8bit`；`SCALE_UE8M0` 位操作；lane0 写 scale；uint4 打包写 | `GROUP_SIZE==THREADS_PER_GROUP*VEC_SIZE` 否则 return；host 仅 16-bit 输入（`:185-207`）；`SCALE_UE8M0`（`:261-269`） |
| vLLM `layernorm_quant_kernels` | 带宽 | 逐行 block；静态路径先 round 回 `scalar_t` 再 cast | FP8 输出在 RMSNorm 后立即量化；不同版本含 per-token/per-group 分支 | `vLLM-metax/csrc/libtorch_stable/layernorm_quant_kernels.cu:67-155` |

## 硬件约束方程与单轮迭代时序

### SMEM 字节方程（显式展开）

- **sglang 融合 QK-Norm+RoPE**：`SMEM = 0 B`（纯寄存器 + warp shuffle；`sglang/python/sglang/kernels/jit/csrc/elementwise/fused_qknorm_rope.cuh:78-245`）。
- **sglang activation**：`SMEM = 0 B`（向量 load/store 寄存器完成；`sglang/python/sglang/kernels/jit/csrc/elementwise/activation.cuh:78-151`）。
- **vLLM 融合 QK-Norm+RoPE NTokenHeads**：`SMEM = warpsPerBlock × (rotary_dim × cache_elem + HPW × 2 × head_dim)`；`warpsPerBlock=8`、cache_elem∈{2,4}。head_dim=128、rotary_dim=128、bf16 cache、HPW=8 → `8×(128×2 + 8×2×128) = 8×(256+2048) = 18432 B = 18 KiB`；HPW=1 → `8×(256+256)=4096 B = 4 KiB`（`vLLM-metax/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu:312-538,596-690`）。
- **vLLM `silu_and_mul_per_block_quant`**：`SMEM = group_size × 4 B`（`__shared__ float shared_max[group_size]`）；group=128 → 512 B；另加树归约循环（log2(group_size)=7 次 `__syncthreads`）（`vLLM-metax/csrc/libtorch_stable/quantization/fused_kernels/fused_silu_mul_block_quant.cu:15-110`）。
- **mcoplib `moe_scatter_dynamic_quant` 计数**：`SMEM = kWavesPerBlock × NUM_EXPERTS × 4 + NUM_EXPERTS × 4`；block=256、4 waves、E=128 → `4×128×4 + 128×4 = 2048+512 = 2560 B`；直方图按 wave 局部化减少 atomic 冲突（`mcoplib/op/moe_scatter_dynamic_quant.cu:96-141`）。
- **mcoplib `moe_init_routing_v4::quantize_groups`**：`SMEM = cub::BlockReduce<uint32_t,128>::TempStorage + 4 B(inverse) + 32×4 B(packed_values)`；`packed_values` 仅 mode9 MXFP4 用，合计约百字节量级（具体 cub TempStorage 由模板决定）（`mcoplib/op/moe_init_routing_v4.cu:227-296`）。
- **寄存器预算（SREG 而非 SMEM）**：
  - 量化 per-token 两遍：`VPT` 个 bf16 输入转换为 `VPT` 个 fp32（VPT=8→8 regs；VPT=16→16 regs）；`scale_dynamic_quant` 多 token 时 `vreg[NUM_REG][VPT]`。hidden=4096、64 线程一行 → 每线程 128 fp32，已超单线程可用寄存器并导致 occupancy 崩塌（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:216`）。
  - C600-U 案例 F：4 线程/头、head_dim=128 → 每线程 32 元素；按 packed bf16 留寄存器为 16 个（展开 fp32 则 32 个）（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:609-698`）。
  - **StaticActiveWarp 口径**：`StaticActiveWarp = min(floor(2048/MTREG_used), floor(800/STREG_used))`（每 PEU），与 [c500](../../../metax/hardware/guides/c500.md) 寄存器表一致；104 STREG/wave 时 `floor(800/104)=7` waves/PEU，`floor(2048/MTREG)` 取决于每线程/每 wave 实际用量。

### 谓词化 load 与异步拷贝方程

- 一次 `ldg_b{32,64,128}_predicator(dst, base, pred, ret0_en)` 当 `pred==true` 才发全局读，否则寄存器保持/清零，由硬件谓词控制不产生分支分歧；`ldg_b*_bsm_predicator(saddr, base, pred, ret0_en)` 直接 GVM→BSM（shared）异步搬，配 `arrive_gvmcnt(num)`（issue `64+num`）与 `arrive_bsmcnt(num)`（issue `4096+128*num`）两个完成计数（`mcoplib/kernel/utils.cuh:140-220`；`c500-gemm-dequant-fused-techniques.md:301-335`）。
- GVM 在途请求安全上限：`GVM_inflight ≤ 12` 正常，13–16 拥堵，≥17 严重；BSM 只有 16 个条目，且 `sts`（shared store）不能连续周期发射（基线 `c500-vector-unit.md:190-192`）。因此“每线程多元素/多 stage 的 loop prefetch”必须按 in-flight 条目数而不是寄存器数估算；超过阈值时“向量化+thread coarsening”会把带宽收益吃回去。
- 向量化宽度：MACA `kMaxVecBytes=16`（`sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:132-155`；`vLLM-metax/csrc/libtorch_stable/cuda_vec_utils.cuh:45-56` 的 128-bit `int4` 档；256-bit 仅 Blackwell 分支启用，MACA 恒关）。每线程字节数 = `vec_bytes × elems_per_vec`；bf16 1 个 `float4`=16B，4 个连续 `float4`=128B（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:609-700`）。

### 单轮迭代时序（ASCII；VPT=8 的 SiLU+per-group quant，wave=64）

```
理想（无 barrier，8-lane/16-lane 子组）：
slot0:  LDG gate/up(vec)  ───────────────────────────────┐
slot1:  convert+SiLU*up (rcpf(1+expf(-g)) 链)            │ (每元素串行 exp 链)
slot2:  VALU/TPE: expf + rcpf × VPT·N                    │ (无 MMA 共存 → 纯 VALU/TPE-bound)
        [subgroup shfl absmax: log2(SUBGROUP) 步]        │
        [scale = QMAX * rcpf(absmax)] ──► [quant+pack / STG]
barriers: 0 × __syncthreads（若 hidden==128 单 group 树则 +log2(128) 次）
```

```
T_row ≈ T_load(gate+up 2×VPT×elem) + T_silu(VPT×N × (expf + rcpf) 串行链)
      + T_absmax(log2(SUBGROUP) × shfl) + T_scale(rcpf) + T_quant_pack(VPT×N) + T_store
```

- 关键路径在 `expf→rcpf→multiply` 的逐元素依赖链，而不在归约：mcoplib C600-U 案例 D 去掉 exp 的探针从 593 升到 940 GB/s，占原时间约 37%（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:361-414`）。把 `__builtin_expf` 换成多项式 `2^x` 在案例 D 反而从 593 降到 499 GB/s（-16%，`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:218-219` 附近坑 6），因为硬件 exp 已是同一条最快路径。
- **Slot 2 语义**：C500 每 AP 5 issue slots，Slot 2 由 MMA 与 VALU 共享；纯 vector map 算子无 MMA 共存，Slot 2 争用不是主因，主要受 VALU/TPE 吞吐与 HBM 带宽限制（继承 [c500-vector-unit](../../../metax/hardware/guides/c500-vector-unit.md) 的 slot 口径）。当与 GEMM/FP8 量化混合或相邻 kernel 并存时，Slot 2 互斥才会出现（见 [maca-contraction-gemm-moe-sparse-pipelines](maca-contraction-gemm-moe-sparse-pipelines.md) 的 `>=890` 软件 FP8 解码与 Slot 2 竞争）。
- **fp8 pack 路径的时序**：C500 无 f32→f8 pk4，逐元素软件 narrow 是计算受限；C600-U 用 4-wide `__builtin_mxc_cvt_pk4_f32tof8` 后每个 16B 打包写只需 4 条 pack 指令，瓶颈转为 store/grid 占用（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:1000-1060`）。`vec_dtypes.cuh` 在 `__MACA_ARCH__==1600` 的 `vec_size==4` 分支启用同指令（`mcoplib/op/sglang/include/vec_dtypes.cuh:190-220`）。
- **精确 scale 的计算顺序（fp8_quantize_kernel）**：因为 `-use-fast-math` 把所有除法降为乘 `fl(1/448)`（约 54% scale 差 1 ulp），用 Markstein 迭代：`r=1/448; q0=RN(a*r); e=fma(-q0,448,a); y_s=RN(q0+e*r)` 得到正确舍入的 `a/448`；`div=__builtin_mxc_rcpf(y_s)`；元素先 `fminf(fmaxf(f*div,-448),448)` 再 `cvt_pk4`（`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:160-200`）。NaN 经 `fmaxf` 折到 -448 后再 `fminf` 保 ≤448，与 vLLM group-quant 寄存器路径一致。
- **精度边界小结**：
  - `__builtin_mxc_rcpf` 结果进入次正规时 flush 到 0；`448*rcpf(absmax)` 的 flush 点在 absmax≈8.5e37，bf16 可达 3.4e38 → 整组被静默量化成 0；先算 `absmax/448` 再 `rcpf(scale)` 把参数移远 448 倍（`fp8_quantize_kernel.cu:168-182`）。
  - `__builtin_mxc_cvt_pk4_f32tof8` 对 >464、±inf、NaN 输出 0x7f/0xff NaN（不饱和），故必须预 clamp（`:185-198`）。
  - `f16tof8`（`__builtin_mxc_cvt_pk4_f16tof8`）先经 fp16 再转 fp8，双舍入；`moe_scatter_dynamic_quant` 的 fp8 pack 走 f16tof8 且注释称与 torch `.to(float8_e4m3fn)` 同路径（`mcoplib/op/moe_scatter_dynamic_quant.cu:74-92`），与 f32tof8 是否逐位一致需实测。
  - `moe_init_routing_v4` 的 MX 量化从 BF16 位截断求 amax（FP16 截断到 BF16），mode2/3 在转 FP8 前先舍入回 BF16；mode9 MXFP4 用 e2m1 nibble 打包（`mcoplib/op/moe_init_routing_v4.cu:227-296`）。
  - `vLLM per_token_group_quant` 的 `mask=0xffu<<(threadIdx.x&24u)` 在逻辑 32-lane 分组下正确，但在物理 64-lane wave 上 `threadIdx.x&24u` 仅取低 5 bit，lane 32–63 的 mask 会与 lane 0–31 重叠，不包含调用 lane 的风险（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:254`；继承跨芯片陷阱卡）。

## Trick 五问速记

| Trick（源码定位） | ① 省什么硬件 | ② 代价/风险 | ③ 数学性质 | ④ 何时负优化 | ⑤ 作用层级 |
|---|---|---|---|---|---|
| T1 RoPE 几何频率递推（`sglang/python/sglang/kernels/jit/csrc/elementwise/fused_qknorm_rope.cuh:164-177`） | 每对元素一次 `powf` 降为一次乘法；interleave 省 powf/SFU | 仅适用于线性间隔 half_dim；`ratio` 需对 `rotary_dim` 正确 | 等比数列：`freq[k]=freq[0]·base^(-2k/rotary_dim)` | YaRN 混合插值时频率不再纯等比，需分支重算 | 线程/循环 |
| T2 NeoX 对合配对 + 融合 norm（`fused_qknorm_rope.cuh:192-240`；`vllm fused_qknorm_rope_kernel.cu:102-305`） | 免 norm 写回+RoPE 再读的 1 遍 HBM（每 head 256B），省 1 次 launch | 寄存器从 ~8 增至 ~30；`rotary_dim` 小则透传 lane 空转；`rsqrtf`/乘序改舍入 | 旋转矩阵正交，逐元素对角缩放与旋转可交换 | head_dim 非 64 倍数无法模板化；小 batch 下 launch 节省有限 | 线程/wave |
| T3 cos/sin 跨 head 复用（`vllm fused_qknorm_rope_kernel.cu:312-690`） | HPW 倍减少 `__sincosf`，cos/sin 一次搬 SMEM | 2 KiB/4 KiB SMEM + 16B 对齐约束；`cp.async` 在 MACA 退化为同步，SMEM 占 occupancy（HPW=8 时 18 KiB） | 同 token 同位置 cos/sin 相同 | `rotary_bytes%16!=0` 必须回退；小 HPW 收益低 | 线程→warp→CTA |
| T4 vLLM BF16 early return（`vllm fused_qknorm_rope_kernel.cu:117-123,303-305`） | 无（规避未验证路径） | BF16 LLM 主 dtype 上融合核成为 **no-op**，结果不变；上层须改用 mcoplib/minimax 变体 | 无数值变换 | 上层未接管则精度/功能静默错误 | Grid/dispatch |
| T5 SwiGLU 融合量化（`mcoplib/op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu:644-715`；`mcoplib/op/moe_swiglu_dq.cu:180-225`） | 省 `[tokens,hidden]` 中间张量 1 写+1 读；gate/up 只读一次 | 寄存器 `vals[VEC]`；VEC 大或 hidden 大时溢出回退（hidden=4096 一行 64 线程=128 fp32） | SiLU 元素局部；量化缩放分配律 `x/s=x·inv` | hidden==128 单 group 时子组 shuffle 优势消失，改 SMEM 树；大 hidden 高 VEC 溢出 | 线程/寄存器/subgroup |
| T6 16-lane/8-lane 子组归约（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:131-143,609-698`；`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:185-269`） | 0 SMEM、0 `__syncthreads`；64-lane wave 并行 4 个 16-lane 组 | 仅 sub-group lane0 写 scale；mask/width 必须与物理 wave 对齐 | max 归约结合交换 | VEC=2 时 SUBGROUP=64 退化整 warp；hidden 非 128 倍数回退 | wave 子组 |
| T7 `rcpf` 替代除法 + UE8M0 位技巧（`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:707-714`；`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:261-269`） | 除法→1 次 rcpf+乘法；UE8M0 免 log/exp | `rcpf` 非 IEEE 正确舍入；UE8M0 损失动态范围；absmax≈0 需下限 1e-10 | 2 的幂缩放使反量化是精确指数移位；`x/s=x·(1/s)` | 值域跨度大或小 group 时 UE8M0 误差大；接近次正规时 rcpf flush 需先除后倒 | 线程+子组 |
| T8 Markstein 精确除法 + clamp-before-pack（`mcoplib fp8_quantize_kernel.cu:160-200`） | 修正 fast-math 除法 1 ulp 误差；一次 pk4 打包 4 元素 | 2 次 FMA + 预处理；必须先 clamp 否则 NaN | `a/448` 正确舍入等价迭代；`fmaxf/fminf` 顺序定义 NaN 折叠 | 对 `absmax/QMAX` 精度不敏感时可省；但 fp8 逐比特对照必须保留 | 线程 |
| T9 C600-U 4-wide pk4 打包（`mcoplib/op/scale_dynamic_quant.cu:67-87`；`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:1000-1060`） | 1 指令 4 个 f32→e4m3，替软件 narrow；fp8 +66% | 仅 `__MACA_ARCH__` 1600..1699；非饱和需预 clamp；f16/f32 版本舍入不同 | RNE + 饱和语义由硬件实现 | C500 无此指令走软件路径；grid 过小（M=4 腰斩）时 store 便宜也饿死 AP | 线程/指令 |
| T10 多 token 寄存器驻留与 thread coarsening（`mcoplib/op/scale_dynamic_quant.cu:132-205,493-540`；`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:1065-1164`） | 摊薄 fp32 smooth 的 L2 重读；两遍共享寄存器免二次 HBM 读 | `vreg[NUM_REG][VPT]` 占寄存器；过大则 occupancy 降 | 逐 token 独立，可并置 | hidden=4096 每线程 128 fp32 溢出（789→615/454 GB/s）；warp-per-token 在此失败而 MoE scatter 成功 | 线程/寄存器 |
| T11 128B/线程向量化 + 每头 4 线程（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:609-700`） | 每线程 8B→128B，向量事务满载；16-lane 原生快路径 | 固定 head_dim=128×VecSize 组合；256B/线程溢出 | 逐元素线性，向量宽度只是访存组织 | 2 线程/头（256B）寄存器溢出 536 GB/s；head_dim 64/256 需重配 | 线程/wave |
| T12 谓词化 `ldg_b*_predicator` / `ldg_b*_bsm_predicator`（`mcoplib/kernel/utils.cuh:140-220`；`c500-gemm-dequant-fused-techniques.md:301-335`） | 无分支分歧、免 `ldg→reg→sts` 两步；直接 GVM→BSM | 需 `arrive_gvmcnt/bsmcnt` 配对；GVM>12 拥堵、BSM 16 条目且 sts 不可连续发射 | 谓词选择等价于带 mask 的访存 | 越界判定本身复杂或分支已一致时收益小；in-flight 过多自伤 | 线程/指令/流水 |
| T13 `swiglu_limit` 前移 + clamp（`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:634-635,700-740`；`vLLM-metax/csrc/libtorch_stable/activation_kernels.cu:241-312`） | 先限幅再求 absmax，保护 scale 不被离群值摧毁 | 与先量化后 clamp 不等价，需对齐模型语义 | `min(max(x,-L),L)` 截断是单调压缩，与量化缩放顺序须与参考一致 | 无离群值时多两条指令；clamp 顺序反了会改变 NaN/边界 | 线程/寄存器 |

## 源码证据（固定 HEAD）

- `sglang@1c1ca8ba367ba7ff3032870c30fd197926164d1f`
  - `sglang/python/sglang/kernels/jit/csrc/elementwise/fused_qknorm_rope.cuh:38-76,78-245,292-320`
  - `sglang/python/sglang/kernels/jit/csrc/elementwise/rope.cuh:51-107,117-166,177-240,247-320`
  - `sglang/python/sglang/kernels/jit/csrc/elementwise/qknorm.cuh:33-99,105-179`
  - `sglang/python/sglang/kernels/jit/csrc/elementwise/activation.cuh:25-45,78-151,185-370`
  - `sglang/python/sglang/kernels/jit/include/sgl_kernel/warp.cuh:23-24,42-127`
  - `sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:132-155`
- `vLLM-metax@2b99eff74caa80616ad5b9afd20502b34b194ed1`
  - `vLLM-metax/csrc/libtorch_stable/fused_qknorm_rope_kernel.cu:43-84,102-305,312-538,596-690`
  - `vLLM-metax/csrc/libtorch_stable/pos_encoding_kernels.cu:8-101,104-197`
  - `vLLM-metax/csrc/libtorch_stable/activation_kernels.cu:23-229,254-340,358-460`
  - `vLLM-metax/csrc/libtorch_stable/cuda_vec_utils.cuh:45-56,124-146`
  - `vLLM-metax/csrc/libtorch_stable/layernorm_quant_kernels.cu:67-77,144-155`
  - `vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:185-269,307-320,370-397,554-570`
  - `vLLM-metax/csrc/libtorch_stable/quantization/fused_kernels/fused_silu_mul_block_quant.cu:15-110,120-173`
- `mcPytorch@eda08b2f4982b7009704c3d53bdcacfa402e74cb`
  - `mcPytorch/aten/src/ATen/native/cuda/ActivationSiluKernel.cu:30-64`
  - `mcPytorch/aten/src/ATen/native/cuda/ActivationGeluKernel.cu:24-72`
  - `mcPytorch/aten/src/ATen/native/cuda/ActivationGluKernel.cu:30-40`
- `mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de`
  - `mcoplib/op/scale_dynamic_quant.cu:55-90,132-235,493-540`
  - `mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:106-205`
  - `mcoplib/op/sglang/include/vec_dtypes.cuh:190-220`
  - `mcoplib/op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu:644-715`
  - `mcoplib/op/moe_swiglu_dq.cu:68-110,180-225`
  - `mcoplib/op/moe_scatter_dynamic_quant.cu:52-141`
  - `mcoplib/op/moe_init_routing_v4.cu:227-296,1850-1910`
  - `mcoplib/kernel/utils.cuh:140-220`
  - `mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:60-100,634-635,700-740`
  - `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:200-255,361-414,609-700,1000-1060,1065-1164`
  - `mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:301-335`

## 未决问题与验证边界

- 本卡所有性能数字（如 101→593、974→1092、924→1257 GB/s）来自 mcoplib 指南记录的 C600-U 案例，未在固定 HEAD 上重跑；`gaps` 中所列实机项必须由验证流程补测。
- `__builtin_mxc_ldg_b*_predicator` / `bsm` 的谓词语义与 `arrive_*` 计数在 64-lane wave 下需以微基准确认；`vLLM per_token_group_quant` 的 8-lane mask 在 wave64 上是否为 UB 需实测。
- `mcPytorch` 的 `__builtin_mxc_rcpf(1+__expf(-x))` 与 `vLLM` 使用 `/` 的 SiLU 在边界（x 极大负/正、NaN）逐位差异未测；`kRoundActivation` 的中间舍入对量化精度影响需验证。
- `moe_init_routing_v4` 的 MXFP4/MXFP8 模式在 C600-U 之外（C500/C550）的可用性与精度回退路径未验证；`e2m1` 打包顺序与参考实现需逐字节核对。
- RoPE 的 YaRN/动态频率、长上下文累积误差、`attention_factor` 缩放与融合核的 `rsqrt` 顺序在模型级精度验证中需覆盖。
