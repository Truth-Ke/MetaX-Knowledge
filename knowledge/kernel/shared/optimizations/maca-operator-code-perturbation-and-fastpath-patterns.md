---
type: Optimization
title: MACA 算子代码扰动与快速路径模式目录：7 类微优化的资源节省、代价与回归触发条件
description: 从 MetaX-MACA 固定快照真实 kernel 提炼的 7 类可复用微优化：精确整块无边界路径、中性 padding 与 128B 向量对齐、线程粗化与 ILP、无分支谓词加载与掩码 epilogue、隐式转置消除与 swizzled LDS、Host launch 合并与 grid-stride 持久循环、DivModFast 与 exp2/log2e 强度缩减；每类给出受影响的硬件资源、tradeoff、回归触发条件与源码引用。
tags:
- task.optimization
- task.implementation
- topic.performance
- topic.operators
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: src-c600-guide
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L164-L869
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: src-c500-guide
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L184-L200
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md
  role: reference
- key: src-c500-techniques
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md#L67-L525
  locator: Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md
  role: reference
- key: src-c600u-triton
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L57-L90
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: reference
- key: src-hgemm-analysis
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/docs/hgemm_gptq_analysis.md#L430-L473
  locator: docs/hgemm_gptq_analysis.md
  role: reference
- key: src-chunk-delta-h
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L1-L1025
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
- key: src-vocab-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/vocab_parallel_embedding_kernels.cu#L1-L172
  locator: op/vllm/vocab_parallel_embedding_kernels.cu
  role: implementation
- key: src-causal-conv
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_causal_conv1d_fwd.py#L1-L916
  locator: mcoplib/triton_causal_conv1d_fwd.py
  role: implementation
- key: src-fused-router
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/fused_router_drop.py#L70-L165
  locator: mcoplib/fused_router_drop.py
  role: implementation
- key: src-activation
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/activation_kernels.cu#L365-L490
  locator: op/vllm/activation_kernels.cu
  role: implementation
- key: src-awq
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/awq/gemm_kernels.cu#L30-L405
  locator: op/vllm/quantization/awq/gemm_kernels.cu
  role: implementation
- key: src-dsv4-rope
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/elementwise/dsv4_norm_rope.cu#L305-L800
  locator: op/sglang/csrc/elementwise/dsv4_norm_rope.cu
  role: implementation
- key: src-triton-kda
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L1-L100
  locator: mcoplib/triton_kda.py
  role: implementation
- key: src-online-attn
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_flash_attn_fwd_with_block_score.py#L275-L455
  locator: mcoplib/triton_flash_attn_fwd_with_block_score.py
  role: implementation
- key: src-fp8-quant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/w8a8/fp8/per_token_group_quant.cu#L68-L520
  locator: op/vllm/quantization/w8a8/fp8/per_token_group_quant.cu
  role: implementation
- key: src-selective-scan
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/mamba/selective_scan_fwd.cu#L19-L444
  locator: csrc/libtorch_stable/mamba/selective_scan_fwd.cu
  role: implementation
- key: src-permuted-smem
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/permuted_smem.cuh#L32-L182
  locator: include/flashinfer/permuted_smem.cuh
  role: implementation
- key: src-prefill-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill_utils.cuh#L835-L1595
  locator: include/flashinfer/attention/prefill_utils.cuh
  role: implementation
- key: src-mla-utils-128b
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_utils_128b.cuh#L30-L293
  locator: include/flashinfer/attention/mla_utils_128b.cuh
  role: implementation
- key: src-mla-x1500
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_kernels_xcore1500.cuh#L125-L185
  locator: include/flashinfer/attention/mla_kernels_xcore1500.cuh
  role: implementation
- key: src-mla-utils-base
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_utils_base.cuh#L462-L500
  locator: include/flashinfer/attention/mla_utils_base.cuh
  role: implementation
- key: src-fastdiv
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/fastdiv.cuh#L20-L110
  locator: include/flashinfer/fastdiv.cuh
  role: implementation
- key: src-activation-mcflash
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/activation.cuh#L22-L60
  locator: include/flashinfer/activation.cuh
  role: implementation
- key: src-flashattn-traits
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h#L120-L318
  locator: csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h
  role: implementation
- key: src-flashattn-utils
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/utils/utils.h#L2780-L2795
  locator: csrc/flash_attn/utils/utils.h
  role: implementation
- key: src-flashattn-setup
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/setup.py#L183-L197
  locator: setup.py
  role: constraint
- key: src-mctlass-base-grouped
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/base_grouped.h#L288-L345
  locator: include/mctlass/gemm/device/base_grouped.h
  role: implementation
- key: src-mctlass-splitk
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/gemm_splitk_parallel.h#L337-L386
  locator: include/mctlass/gemm/device/gemm_splitk_parallel.h
  role: implementation
- key: src-mctlass-default-cfg
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/default_gemm_configuration.h#L160-L184
  locator: include/mctlass/gemm/device/default_gemm_configuration.h
  role: reference
- key: src-deepep-config
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/config.hpp#L18-L87
  locator: csrc/config.hpp
  role: implementation
- key: src-deepep-ll
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/internode_ll.cu#L39-L165
  locator: csrc/kernels/internode_ll.cu
  role: implementation
- key: src-sglang-chunk-fwd
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/fla/chunk_fwd.py#L40-L405
  locator: python/sglang/kernels/ops/attention/fla/chunk_fwd.py
  role: implementation
- key: src-sglang-vocab-ops
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/embeddings/vocab_parallel_embedding.py#L13-L95
  locator: python/sglang/kernels/ops/embeddings/vocab_parallel_embedding.py
  role: implementation
- key: src-mcpytorch-embedding
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/Embedding.cu#L135-L194
  locator: aten/src/ATen/native/cuda/Embedding.cu
  role: implementation
- key: src-mcpytorch-softmax
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/SoftMax.cu#L1581-L1613
  locator: aten/src/ATen/native/cuda/SoftMax.cu
  role: implementation
aliases:
- maca kernel fastpath patterns
- operator code perturbation catalog
- exact tile boundary fastpath
- maca micro optimization perturbation
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: pattern-exact-tile
  kind: code
  section: 模式 1：精确整块无边界快速路径
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-chunk-delta-h
  - src-selective-scan
  - src-mla-utils-128b
  - src-mla-x1500
  - src-activation-mcflash
  locator: mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:649-1022
  note: tailfree kernel 仅在每序列长度整除 BT 时启用，去掉所有 boundary_check 并把状态保持为 [64,BV] 免 tl.trans；selective_scan 用 kIsEvenLen 与 kDirectIO=!kVarlen && kIsEvenLen && kNLoads==1 选择 direct IO；MLA 以 Is_even_MN 模板参数消除行掩码，只让最后一块使用 false。
- id: pattern-padding-alignment
  kind: code
  section: 模式 2：中性 padding 与 128B 向量化对齐
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-vocab-kernel
  - src-activation-mcflash
  - src-c600-guide
  - src-mctlass-default-cfg
  - src-sglang-vocab-ops
  - src-chunk-delta-h
  locator: mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:92-121
  note: vocab_parallel_embedding 按地址 OR row_bytes 的 16/8/4/2 对齐派发 uint4/uint2/uint32/uint16/uint8；McFlashInfer act_and_mul 用 16/sizeof(T) 向量主循环加标量尾部；C600 指南要求 128-bit 向量、每线程 >=32B、block 为 64 倍数；mcTlass TensorOp 默认 Alignment=128 bits/sizeof；SGLang 用 constexpr 标量区间折叠比较。
- id: pattern-coarsening-ilp
  kind: code
  section: 模式 3：线程粗化与 ILP 展开
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-c600-guide
  - src-activation
  - src-mcpytorch-embedding
  - src-mcpytorch-softmax
  locator: mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:615-655
  note: per-head RMSNorm 案例每线程字节从 8B 升到 128B 带宽 284.6->928.7 GB/s，256B/thread 寄存器溢出回退 536.5 GB/s；C600 指南建议小 block 高驻留与 __launch_bounds__，寄存器约 NUM_REG*VEC_SIZE+常量；activation_kernels 用 grid-strided 向量循环与 half2 unroll VEC/2；Embedding 反向用 SZ=4 grain；SoftMax.cu 按 packs_num 选择 ILP。
- id: pattern-branchless-predicate
  kind: code
  section: 模式 4：无分支谓词加载与掩码 epilogue
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-c500-techniques
  - src-mla-utils-base
  - src-prefill-utils
  - src-causal-conv
  locator: mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:67-121
  note: 'C500 ldg_b32/b64/b128_predicator 以 pred 与 ret0_en 实现条件加载；ldg_*_bsm_predicator 配 arrive_gvmcnt 64+n 与 arrive_bsmcnt 4096+128*n；MLA 用 (mask) ? s_frag : MaskFillValue 保留 tile，并以内层 if constexpr QK_SHARD 分开两种寄存器布局；prefill_utils 用 if constexpr 选择 load_64b_trans 路径；causal_conv1d 在 pad slot 上直接 early return。'
- id: pattern-transpose-swizzle
  kind: code
  section: 模式 5：隐式转置消除与 swizzled LDS
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-permuted-smem
  - src-prefill-utils
  - src-mla-utils-128b
  - src-flashattn-traits
  - src-flashattn-utils
  - src-flashattn-setup
  - src-c600-guide
  - src-c500-techniques
  - src-hgemm-analysis
  locator: McFlashInfer/include/flashinfer/permuted_smem.cuh:54-174
  note: permuted_smem 以 k128B/k64B XOR swizzle 与 advance_offset_by_column/row 生成 lds_trans_4x16_b64 布局；prefill_utils 的 load_q_global_smem 按 USE_LDGBSM 走 swizzle gmem 数据，compute_sfm_v 用 load_64b_trans；128KB 模式禁止 CTA_TILE_Q==32 与 LDS_TRANS 同用；flashattn 注释 d=128 的 bank conflict 6-10% 差异，setup.py 启用 -metaxgpu-disable-bsm-offset=0 与 -metaxgpu-LdgBSM-store-MD=0；C500 PAD_SLICE_K=40/72 避免 32 bank 冲突；C600 指南记录 reshape_and_cache 用 SMEM 转置从散写提升到 647 GB/s。
- id: pattern-launch-persistence
  kind: code
  section: 模式 6：Host launch 合并与 grid-stride 持久循环
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-vocab-kernel
  - src-sglang-chunk-fwd
  - src-c600-guide
  - src-c600u-triton
  - src-mctlass-base-grouped
  - src-mctlass-splitk
  - src-deepep-config
  - src-fused-router
  - src-deepep-ll
  locator: mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:27-90
  note: vocab_parallel_embedding 用 kTokenWaves=4、grid_y=min(num_tokens,4*mpc) 与双层 grid-stride 循环；SGLang chunk_fwd 把 kkt+solve_tril 融合，3 kernel 降为 2 kernel 并消除中间 A 的 HBM 往返；折叠前按形状自适应 grid（约 C*sqrt(work)，下限每 AP>=8 wave，上限不超过输出行数）；C600-U Triton 文档给 launch 地板 ~5us（graph 内）与 Triton Python ~29us；base_grouped 用 maximum_active_blocks/sufficient 决定 threadblock_count；split-K parallel 用第二 kernel 归约；DeepEP channels=num_sms/2 与 persistent token 循环；fused_router_drop 用 tl.range persistent 循环。
- id: pattern-strength-reduction
  kind: code
  section: 模式 7：代数强度缩减（DivModFast 与 exp2/log2e）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-awq
  - src-dsv4-rope
  - src-fastdiv
  - src-triton-kda
  - src-activation
  - src-online-attn
  - src-selective-scan
  - src-fp8-quant
  - src-c500-guide
  locator: mcoplib/op/vllm/quantization/awq/gemm_kernels.cu:36-62
  note: AWQ DivModFast 构造时算 d_/l_=ceil(log2(d_))/m_=((2^32)*((1<<l_)-d_))/d_+1，div(idx)=(umulhi(m_,idx)+idx)>>l_；McFlashInfer uint_fastdiv 在 __MACA_ARCH__ 下用 __umulhi；dsv4_norm_rope 复制同一结构与 kWarp=64/kLPH=8/kBlock=256/kBPS=16；activation_kernels 用 -1.4426950408889634f 缩放后 h2exp2 + h2rcp 实现 half2 sigmoid；triton_kda 定义 RCP_LN2=1.4426950216293335；online attention 用 sm_scale_log2e=sm_scale*1.4426950409；selective_scan 将 A_val *= M_LOG2E 以改用 exp2f；per_token_group_quant 的 UE8M0 scale 用 exp2f(ceilf(log2f(...))) 并有 bit-exact 位运算快路径；C500 指南用 __builtin_mxc_rcpf 替代 rsqrtf/除法。
- id: combined-guidance
  kind: declaration
  section: 组合准则与回归检查
  scope:
    platforms:
    - any
  evidence:
  - src-c600-guide
  - src-c500-techniques
  - src-mctlass-splitk
  locator: mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:164-202
  note: 先修 launch/occupancy 结构再谈指令级微优化；每项扰动必须有正确性对照与逐 shape 回归指标，不能将不同平台上的相反行为外推；寄存器/共享内存预算、边界条件和数值近似必须逐项验证。
gaps:
- 本卡是模式目录，不含任何上机测量；引用的 1257/423、928.7/536.5、647/940 GB/s 与 5us/29us 数值均来自 mcoplib 指南记录的历史实验，未在本卡复现。
- 各模式的“资源节省”是基于源码与硬件常数（64K regs/AP、32 bank x 4B、64/128KB shared、64-lane wave 等）的机制推断，不是逐条实测计数器。
- 模式 7 的 exp2/log2e 重写在极大/极小输入下的精度与溢出边界未验证；DivModFast 只对非负 32-bit 索引成立，负索引/64-bit 除数未在固定源码证明。
- 固定快照不支持直接测量 Slot-2/VALU 发射槽仲裁；涉及发射槽重叠的结论仅基于 MMA/LDS 预取与 slot 线程布局。
---

## 模式 1：精确整块无边界快速路径

**做法**：当输入形状满足“整块/整 chunk”条件时，模板化或分派一个去掉所有边界检查与掩码的 kernel 变体；不满足时回退到通用带 `boundary_check` 的 kernel。

**真实来源**：
- `_chunk_gated_delta_rule_fwd_kernel_h_k128_tailfree` 文档写明：仅当每条序列长度都是 `BT` 的整数倍时启动，因此每个 block 都满、无需 `boundary_check`；循环状态保持转置布局 `[64, BV]`，`dot1` 直接以其为右操作数、`dot2` 直接以其为累加器，循环内没有 `tl.trans`（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:649-674`）。`is_tail_free` 以 `torch.all(lengths % chunk_size == 0)` 判断，并按 tensor 身份缓存结果以避免每次 launch 的 device sync（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:119-128`）；调度条件在 `use_k128_tailfree` 中要求 `K==128, V==128, block_v==64`（或 C500 H8 BV32）、`num_warps==4, num_stages==1`、`gk`/`v_new`/`cu_seqlens` 非空且 `is_tail_free(cu_seqlens, BT)` 为真（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:982-1022`）。
- `selective_scan_fwd` 用 `kIsEvenLen` 与 `kDirectIO = kVarlen_ ? false : kIsEvenLen && kNLoads == 1` 在编译期选择 cub 的 `BLOCK_LOAD_DIRECT` 而非 `BLOCK_LOAD_WARP_TRANSPOSE`（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:37-55`）；host 端用 `BOOL_SWITCH(params.seqlen % (kNThreads * kNItems) == 0, kIsEvenLen, ...)` 实例化（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:401-404`）。当 `kDirectIO` 为假时，循环里额外出现 `if constexpr (!kDirectIO) { __syncthreads(); }` 的共享内存转置路径（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:215-222`）。
- McFlashInfer 的 `prefetch_kv_indices` 以 `bool row_mask = Is_even_MN || packed_block_iter < packed_kv_bound` 生成行掩码：满 tile 时 `Is_even_MN=true` 使比较在编译期折叠，只有最后一个 kv tile 传 `false`（`McFlashInfer/include/flashinfer/attention/mla_utils_128b.cuh:39-80`）；`mla_kernels_xcore1500.cuh` 对首个 tile 与 stage 预取分别传 `Is_even_MN=false` / `true`，注释写明“只有最后 kv tile 的 Is_even_MN 应为 false”（`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:134-144`；`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:164-184`）。
- `McFlashInfer/include/flashinfer/activation.cuh` 的主循环只处理 `d / vec_size` 个完整向量，尾部 `remaining_offset = d - d % (stride * vec_size)` 用第二个标量循环单独处理（`McFlashInfer/include/flashinfer/activation.cuh:36-55`）。

**资源节省**：主要节省的是分支/谓词发射、地址边界比较的 ALU 指令、predicated load 的额外微操作，以及由 `boundary_check` 引起的寄存器保存/额外寻址；在 TailFree 情形还省掉循环中的 `tl.trans`（tile 内转置）与状态重排。

**代价/权衡**：多一个特化 kernel 实例，增大编译时间与二进制体积（`selective_scan_fwd` 的 `BOOL_SWITCH` 组合会继续放大模板实例数）；需要 host 侧判定条件，`is_tail_free` 的判断在首次会触发 device sync，因此必须缓存（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:119-128`）；特殊 kernel 只在固定模板参数/形状下正确，错误分派会静默读越界。

**回归触发**：当序列长度为非整块（出现尾块）、`seqlen % (kNThreads*kNItems) != 0`、`varlen` 置位使 `kDirectIO=false`，或静态条件（`num_warps/num_stages/block_v`）改变时，必须回退到通用路径；若回退条件写错，典型症状是最后一个 tile 的行读取越界或结果错位。验证时需同时覆盖整块与非整块两组 shape，并检查 `is_tail_free` 缓存 key 是否包含 `chunk_size` 与 `cu_seqlens` 内容变化。

## 模式 2：中性 padding 与 128B 向量化对齐

**做法**：让向量宽度与硬件最大事务对齐（MACA 支持 128-bit 访存，每线程至少 32B），并通过“中性 padding / 尾部标量回退 / 运行时地址对齐派发”保证对齐而不引入语义变化。

**真实来源**：
- `vocab_parallel_embedding` 用 `vecs_per_row = row_bytes / sizeof(vec_t)`，并把 `out_ptr | weight_ptr | row_bytes` 的地址 OR 值按 16/8/4/2 对齐分别派发 `uint4`/`uint2`/`uint32_t`/`uint16_t`/`uint8_t`（`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:75-121`）；主循环以 `vec_begin = blockIdx.x*blockDim.x + threadIdx.x`、`vec_stride = gridDim.x*blockDim.x` 跨步，保证任意对齐下仍能覆盖整行（`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:41-66`）。
- `McFlashInfer` 的 `act_and_mul_kernel` 取 `vec_size = 16 / sizeof(T)`，主循环按向量 load/store，剩余元素用 `d - d % (stride * vec_size)` 定位后标量处理（`McFlashInfer/include/flashinfer/activation.cuh:28-56`）。
- C600 指南招式 4：读用 8-wide bf16（16B）、写用 16-wide int8（16B），每线程至少 32B；ownership 按统一块大小切分，保证同一线程 load 与 store 覆盖相同位置，两端都 coalesced；block 必须是 wave(64) 的整数倍（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:178-182`）。
- mcTlass 默认 TensorOp 配置将 `AlignmentA/AlignmentB` 设为 `128 / sizeof_bits<Element>()`（`mcTlass/include/mctlass/gemm/device/default_gemm_configuration.h:160-184`）。
- SGLang Triton 把标量窗口参数设为 `tl.constexpr`，注释说明可把区间比较折叠为单次检查，大 token 数约快 5%（`sglang/python/sglang/kernels/ops/embeddings/vocab_parallel_embedding.py:13-26`）。
- KDA sub-chunk kernel 在 K 维尾部用 `tl.where(m_k[None, :], ..., 0.0)` 把零填充列排除出 reduction（`mcoplib/mcoplib/triton_sglang_chunk_intra_token_parallel.py:87-93`），属于“零填充不改变数学结果”的中性策略；单元测试则显式使用 64 对齐词表（`mcoplib/unit_test/test_vocab_parallel_embedding.py:25-26`）。

**资源节省**：16B/128-bit 事务减少 LSU 指令数与 L1/L2 sector 往返；对齐的主路径无逐元素边界判断，减少 ALU 与 predicate 压力；中性 padding（如 PAD_SLICE_K=40 或零填充 K 列）避免 bank conflict 或让掩码列不参与归约，属于“存储/算力换带宽与冲突”之外的数学等价处理。

**代价/权衡**：padding 会增大 shared memory/寄存器占用（需与 occupancy 预算权衡）；标量尾部回退代码增加分支与额外一次循环（但只在尾块执行）；运行时按地址 OR 派发会生成多份模板实例；`constexpr` 标量参数会让每层 embedding 在 warmup 编译一次，token 数小或层数多时编译开销可能抵消收益。

**回归触发**：若行字节数/隐藏维不再被向量宽度整除、指针或 stride 非 16B 对齐、把 `d` 改成奇数（如注释中的 1537/257）导致 fallback 未覆盖、或 padding 计算与真实布局不一致（例如只填了 K 维却忘了更新 stride），就会出现尾部元素漏写/错读或向量越界。验证需覆盖 `(hidden % 8 != 0)`、非对齐起始地址（切片/存储偏移）与 `tp_size` 不整除原始词表等边界。

## 模式 3：线程粗化与 ILP 展开

**做法**：在保持寄存器/occupancy 平衡的前提下，让每个线程处理多个元素/向量（thread coarsening），并展开独立访存/计算以隐藏延迟。

**真实来源**：
- C600 指南招式 3：小 block + 高驻留，用 `__launch_bounds__(NT, MIN_BLOCKS)` 提高驻留；寄存器预算近似 `NUM_REG x VEC_SIZE + 常量开销`；案例 A 中 `NT=128, reg=4` 为 1257 GB/s，而 `NT=64, reg=8` 直接掉到 423 GB/s（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:164-176`）。
- 案例 G：per-head RMSNorm 的每线程字节数从 8B→16B→32B→64B→128B→256B 扫描，峰值 928.7 GB/s 在 128B/thread（128 线程块），256B/thread 因寄存器溢出回退到 536.5 GB/s；落点是 4 线程/头、128-bit bf16 向量、packed bf16 留寄存器（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:615-655`）。
- `activation_kernels.cu`：`vec_t` 循环按 `stride = gridDim.x * blockDim.x` 跨步；half 分支把 `vec_t` 重解释为 `half2` 并 `#pragma unroll` 展开 `VEC / 2` 次 `h2exp2/__hmul2/h2rcp`（`mcoplib/op/vllm/activation_kernels.cu:377-407`）；带 clamp 的 `silu_clamp_mul_vec` 同样展开 `VEC / 2`（`mcoplib/op/vllm/activation_kernels.cu:466-484`）。
- `Embedding.cu` 的 `embedding_backward_kernel` 用 `SZ = 4` 的 thread grain，每线程对 4 个 feature 做 load-add-store（`mcPytorch/aten/src/ATen/native/cuda/Embedding.cu:135-194`）。
- `SoftMax.cu` 根据 `packs_num = (dim_size/ILP)/block_size` 选择 4/3/2/1 个 pack 的 ILP 模板，并检查 `packs_rem` 与对齐（`mcPytorch/aten/src/ATen/native/cuda/SoftMax.cu:1581-1613`）。

**资源节省**：增大每线程工作量可摊薄地址计算、循环控制与 launch 调度成本，提高 ILP 掩盖 HBM/指令延迟；配合更少/更小的 block 可提升 AP 上驻留 block 数，掩盖 barrier 气泡。

**代价/权衡**：寄存器压力随 `NUM_REG * VEC_SIZE` 上升，触及 255/thread 或 64K/AP 上限会溢出到 local memory 并掉 occupancy；粗化到每线程字节过多会减少可并行线程数，小 shape 下可能无法填满 64-lane wave/AP；展开会增加编译时间与 I-cache 压力。

**回归触发**：把 `VEC_SIZE`/`NUM_REG`/`MIN_BLOCKS` 任一项增大后必须重看寄存器占用与 spill；若寄存器接近阈值、warp 数从 2 降到 1、或 block 线程数不再是 64 的倍数（例如 VPT=16 的 block=96=1.5 wave 慢 2 倍），性能会突然回退（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:176-182`）。应逐 shape 对比，而不是只看单个大 shape 峰值。

## 模式 4：无分支谓词加载与掩码 epilogue

**做法**：用带谓词的向量加载/存储、寄存器级掩码选择或 `if constexpr` 特化，替代运行时 `if (pred) load else 0` 与 warp-divergent 分支。

**真实来源**：
- C500 `__builtin_mxc_ldg_b32/b64/b128_predicator`：`pred` 为假时按 `ret0_en` 写 0 或不写，源码注释明确避免 warp-divergent 分支导致的加载低效（`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:67-121`）；其 GVM→BSM 版本 `ldg_*_bsm_predicator` 配套 `arrive_gvmcnt(num) = __builtin_mxc_arrive(64 + num)` 与 `arrive_bsmcnt(num) = __builtin_mxc_arrive(4096 + 128 * num)`（`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:301-334`）。
- McFlashInfer 的 `update_mdo_states_` 在 `if constexpr (KTraits::QK_SHARD)` 的两条路径里都以 `s_frag[...] = (mask) ? s_frag[...] : (KTraits::MaskFillValue);` 完成寄存器级掩码填充，不引入控制流分支（`McFlashInfer/include/flashinfer/attention/mla_utils_base.cuh:470-495`）。
- `prefill_utils.cuh` 的 `compute_sfm_v` 用 `if constexpr (LDS_TRANS_ENABLE && USE_LDGBSM)` / `else if (LDS_TRANS_ENABLE && !USE_LDGBSM)` 在编译期选择路径，避免运行时分支（`McFlashInfer/include/flashinfer/attention/prefill_utils.cuh:1506-1590`）。
- `triton_causal_conv1d_fwd.py` 在 `idx_seq == pad_slot_id` 与 `conv_state_batch_coord == pad_slot_id` 时直接 `return`（`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:83-84`；`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:108-111`），把 padding 序列整体跳过，而不是让每个 lane 执行无效 load/store。
- 向量尾部的标量回退（`McFlashInfer/include/flashinfer/activation.cuh:48-55`）同样是把边界判断限制在短尾循环里，主路径保持无边界分支。

**资源节省**：减少分支指令与 reconvergence、predicate 寄存器压力、无效全局事务；在掩码 epilogue 中用 `tl.where`/三元选择可避免整段控制流分叉，保留向量化 warp 执行。

**代价/权衡**：谓词加载仍会发射加载微操作（只是不写回/写 0），不会省下全部延迟；`if constexpr`/模板特化增加代码体积与编译组合；寄存器级掩码依赖 `MaskFillValue` 的语义与 dtype 一致，否则会引入错误填充值；early return 要求所有线程对同一序列条件一致（否则部分 lane 返回会导致后续隐式同步/归约错误）。

**回归触发**：当 mask 条件不是 warp-uniform、`MaskFillValue` 与 softmax 期望的 `-inf`/0 不一致、或 `QK_SHARD`/`LDS_TRANS_ENABLE` 组合与 `CTA_TILE_Q` 冲突时，可能产生数值 NaN 或错误结果；例如 `mla_utils_128b.cuh` 用 `static_assert(!LDS_TRANS_ENABLE, "When smem_size=128KB, we not support tile_q = 32")` 阻止非法组合（`McFlashInfer/include/flashinfer/attention/mla_utils_128b.cuh:270-293`）。修改谓词/掩码逻辑后需覆盖 masked、all-masked、padding 与混合 valid 行。

## 模式 5：隐式转置消除与 swizzled LDS

**做法**：若源/目标最内层维度不同，优先在 shared memory 内完成转置并配合 XOR swizzle/padding 消除 bank conflict；若循环中需要转置状态，可通过保持转置布局避免每轮 `tl.trans`。

**真实来源**：
- `permuted_smem.cuh` 定义 `SwizzleMode::k64B/k128B`，以 `b128_t = uint4` 为粒度；`get_permuted_offset` 在 k128B 下返回 `i*stride + (j ^ (i % rows))`，rows=4 时用于 `lds_trans_4x16_b64` 乘 2；k64B 为 `i*stride + (j ^ ((i/2) % 4))`；`get_permuted_offset_64b` 与 `get_swizzle_offset` 进一步区分 64-bit/转置布局（`McFlashInfer/include/flashinfer/permuted_smem.cuh:54-138`）；`advance_offset_by_column/row` 增量推进 swizzle 偏移（`McFlashInfer/include/flashinfer/permuted_smem.cuh:140-174`）。
- `prefill_utils.cuh` 注释写明 `if use ldg_bsm, we need to swizzle the gmem data`（`McFlashInfer/include/flashinfer/attention/prefill_utils.cuh:835-854`）；`compute_sfm_v` 用 `v_smem->load_64b_trans(...)` 从转置布局取数后乘 `s_frag_f16`（`McFlashInfer/include/flashinfer/attention/prefill_utils.cuh:1536-1568`）。
- `mla_utils_128b.cuh` 在 128KB shared、`CTA_TILE_Q==32` 时禁止 `LDS_TRANS_ENABLE`（`McFlashInfer/include/flashinfer/attention/mla_utils_128b.cuh:281-282`），说明转置路径与 Q tile 形状受 shared 容量共同约束。
- flashattn `kernel_traits` 注释：`kBlockKSmem`（64 vs 32）对 d=128 比 `kBlockKGmem` 快 6-10%，原因是 bank conflicts 的页内分配（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:308-318`）；`utils.h` 注释 `solving the bank conflict of swizzle<2,3,3>, match with offset_swz233`，并用 `swap_swz233` 在 lane>=32 时交换 fragment（`flashattn/csrc/flash_attn/utils/utils.h:2787-2793`）；编译参数 `-metaxgpu-disable-bsm-offset=0`（注释 `try to merge ldg/lds`）与 `-metaxgpu-LdgBSM-store-MD=0`（`flashattn/setup.py:183-197`）。
- C500 共享内存 32 bank x 4B，`PAD_SLICE_K = 40`（8 个元素 padding）与 double 版 `72` 避免 bank conflict；16 slot_tid 连续 128-bit 覆盖 128 bank 分 4 轮无冲突（`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:486-525`；`mcoplib/docs/hgemm_gptq_analysis.md:469-473`）。
- C600 指南案例 H：`reshape_and_cache` 的 value 是 d↔slot 隐式转置，直接向量化无法救散写；用 SMEM 做片上转置 + 合并写后达 647 GB/s，而无转置的 store_kv 能到 940 GB/s，文档把“SMEM 往返 + barrier”列为转置的物理代价（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:791-821`；`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:858-870`）。
- TailFree 路径把状态转置为 `[64, BV]` 后去掉循环内 `tl.trans`（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:673-675`）。

**资源节省**：XOR swizzle/padding 消除 shared bank conflict，减少 LDS/STS replay 与等待周期；片上转置把大跨步 global 散写变成两端 coalesced；去掉 `tl.trans` 省去每轮数据重排与寄存器移动。

**代价/权衡**：swizzle 增加地址位运算（多几条 XOR/移位指令），但可由编译期常量折叠或增量推进抵消；SMEM 转置增加 shared 占用与 barrier，可能降低 occupancy，尤其 C600 128KB shared 由 4 PEU 共享；转置布局要求所有读取方按同一 `get_permuted_offset` 规则取数，且与 `LDS_TRANS_ENABLE`/`CTA_TILE_Q`、`kBlockKSmem` 强耦合。

**回归触发**：改动 `kBlockKSmem`/`PAD_SLICE_K`/swizzle rows 或 `CTA_TILE_Q` 后，若 `LDS_TRANS_ENABLE` 与新形状不兼容，要么编译期 `static_assert` 失败（好情况），要么在无检查路径产生 bank conflict/读错行；需要检查 `get_permuted_offset` 与 `load_64b_trans` 是否使用同一 `rows`/`stride`。验证需对比逐元素结果并查看 shared memory bank conflict 指标。

## 模式 6：Host launch 合并与 grid-stride 持久循环

**做法**：减少 kernel launch 次数（融合相邻阶段、把小 shape 从“每行一个 block”改成固定 grid + 循环），并保证 grid 足以铺满 AP 和 wave，同时不因过大 grid 造成 L2 冗余与尾部不均衡。

**真实来源**：
- `vocab_parallel_embedding_kernels.cu`：`kTokenWaves = 4`，`grid_y = min(num_tokens, 4 * multiProcessorCount)`；kernel 内 token 沿 `gridDim.y` 跨步、向量沿 `gridDim.x*blockDim.x` 跨步（`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:27-66`；`mcoplib/op/vllm/vocab_parallel_embedding_kernels.cu:76-90`）。
- SGLang `chunk_gated_delta_rule_fwd_kkt_solve_kernel` 把 `chunk_scaled_dot_kkt_fwd` 与 `solve_tril` 融合，注释明确“3 个 kernel 降到 2 个，并消除中间 A 的 HBM 往返”（`sglang/python/sglang/kernels/ops/attention/fla/chunk_fwd.py:57-69`；`sglang/python/sglang/kernels/ops/attention/fla/chunk_fwd.py:341-360`）。
- C600 指南招式 7：grid 大小按 shape 自适应，最优 wave 数经验为 `≈ C × √(工作量)`（案例 C≈16，曲线在 [14,20] 平坦）；大 shape 需更多并发 wave 掩盖 HBM 延迟，小 shape grid 过大会因常驻数据 L2 冗余重载 + 尾部不均衡掉速；加下限“每 AP >=8 wave”与上限“不超过输出行数”（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:198-202`）。
- 案例 D 根因：`grid=(16 experts, 2)` 只启动 32 个 block，远不够铺满 32 个 AP，峰值仅 101 GB/s；改为 token-centric、每 64-lane warp 处理一行、`grid = ceil(num_routed / WPB)` 后提升到 533 GB/s，再加 smooth_scale 寄存器复用 RPW 到 593 GB/s（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:366-414`）。
- C600-U Triton 文档：CUDA graph 内每 kernel 发射地板约 5us，Triton Python 发射约 29us/次，单发 <50us 的小 kernel 的“实测带宽”会掺入发射成本（`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:84-90`）。
- `BaseGrouped` 以 `maximum_active_blocks`、`sort_problems`、`sufficient` 计算 `threadblock_count`，避免启动超过活跃能力的 block（`mcTlass/include/mctlass/gemm/device/base_grouped.h:288-345`）；`GemmSplitKParallel::run` 则是反例：它必须额外 launch reduction kernel（`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:337-386`）。
- DeepEP 在 `config.hpp` 用 `num_channels = num_sms / 2` 定持久 channel 数（`DeepEP/csrc/config.hpp:50-50`），`internode_ll.cu` 以 `for (token_idx = sm_id; token_idx < num_tokens; token_idx += num_sms)` 持久遍历 token（`DeepEP/csrc/kernels/internode_ll.cu:89-89`）；`fused_router_drop` 用 `for row_idx in tl.range(row_start, NUM_PROGRAMS, row_step, num_stages=num_stages)` 持久循环（`mcoplib/mcoplib/fused_router_drop.py:78-84`）。

**资源节省**：融合消除中间结果的 global write/read 与 kernel launch 固定开销；grid-stride 持久循环减少总 block 数，降低 block 调度与 launch 成本，并让每个 block 复用寄存器/共享内存状态（如 expert smooth_scale、tile 元数据）。

**代价/权衡**：融合 kernel 的寄存器/共享内存压力可能高于拆开的两个 kernel，降低 occupancy；持久循环若 grid 过小会欠饱和，若 `num_channels = num_sms/2` 与硬件 SM 数不一致或负载不均会出现尾部；`tl.range(... num_stages=...)` 的持久循环可能增加循环开销与寄存器占用；`split-K parallel` 虽然并行度高，但第二 kernel 带来额外 launch 与中间 workspace 读写。

**回归触发**：grid 小于 AP/PEU 覆盖（如 32 个 block 对 32 AP）、block 线程数不是 64 的倍数、`num_sms`/`multiProcessorCount` 改变而硬编码 kernel 配置未自适应、融合后寄存器 spill 或 shared 超出 64/128KB 档位时，性能会突然回退。验证需检查实际 grid、每 AP 驻留 block/wave、launch 次数与中间张量流量。

## 模式 7：代数强度缩减（DivModFast 与 exp2/log2e）

**做法**：把运行时的整数除法换成 host 预计算乘数 + `umulhi` + 移位；把 `exp(x)`/`log(x)`/除法换成 `exp2`/`log2` 与乘常数，或硬件倒数 `rcpf`，并保证数学等价或误差可控。

**真实来源**：
- AWQ `DivModFast`：构造函数 `d_ = (d == 0) ? 1 : d`，循环求 `l_` 使 `(1U << l_) >= d_`，`m_ = ((1<<32) * ((1<<l_) - d_)) / d_ + 1`；`div(idx) = (__umulhi(m_, idx) + idx) >> l_`，`mod(idx) = idx - d_*div(idx)`，`divmod` 同时返回商余（`mcoplib/op/vllm/quantization/awq/gemm_kernels.cu:36-62`）；主机在 launch 前构造 `DivModFast(qout_c)` 作为 kernel 参数传入（`mcoplib/op/vllm/quantization/awq/gemm_kernels.cu:388-400`）。
- McFlashInfer `uint_fastdiv` 给出另一套 magic-number 构造与 `divmod`：在 `#ifdef __MACA_ARCH__` 下用 `q = __umulhi(m, n)`，否则用 64 位乘法移位（`McFlashInfer/include/flashinfer/fastdiv.cuh:26-110`）。
- `dsv4_norm_rope.cu` 复制同一结构并配合 `constexpr int kWarp = 64; kLPH = 8; kBlock = 256; kBPS = 16;`，主机构造 `DivModFast head_div(params.num_q_heads)` 传给 kernel（`mcoplib/op/sglang/csrc/elementwise/dsv4_norm_rope.cu:315-337`；`mcoplib/op/sglang/csrc/elementwise/dsv4_norm_rope.cu:790-800`）。
- `activation_kernels.cu` half2 sigmoid：`neg_log2e = -1.4426950408889634f`，`sig = h2rcp(hadd2(1, h2exp2(hmul2(g, neg_log2e))))`，注释写 `sigmoid(alpha*g) = rcp(1 + 2^(-alpha*log2(e)*g))`（`mcoplib/op/vllm/activation_kernels.cu:388-399`；`mcoplib/op/vllm/activation_kernels.cu:466-484`）。
- `triton_kda.py` 定义 `RCP_LN2 = 1.4426950216293335`（`mcoplib/mcoplib/triton_kda.py:23-23`）；flash-attn block score 把 `sm_scale_log2e = sm_scale * 1.4426950409` 后全部用 `exp2`/`log2` 计算 online LSE（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:275-281`）。
- `selective_scan_fwd.cu` 把 `A_val[r] *= M_LOG2E`（注释：把 A 的实部乘 log2e 以使用 `exp2f` 代替 `expf`），随后 `exp2f(delta_vals * A_val)`（`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:242-250`；`vLLM-metax/csrc/libtorch_stable/mamba/selective_scan_fwd.cu:290-291`）。
- `per_token_group_quant.cu` 的 UE8M0 scale 用 `exp2f(ceilf(log2f(fmaxf(fabsf(y_s), 1e-10f))))`（`mcoplib/op/vllm/quantization/w8a8/fp8/per_token_group_quant.cu:71-78`）；寄存器常驻快路径注释说明 UE8M0 用位运算提取且与 `exp2f(ceilf(log2f))` bit-exact（`mcoplib/op/vllm/quantization/w8a8/fp8/per_token_group_quant.cu:492-515`）。
- C500 指南招式 6：用 `__builtin_mxc_rcpf` 替代 `rsqrtf`/除法，`rms = __builtin_mxc_rcpf(sqrtf(ss/d + eps))`，int8 量化 `tmp_scale = 127.0f * __builtin_mxc_rcpf(block_absmax_val)`（`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:188-196`）。

**资源节省**：整数除法（尤其 32/64-bit div）通常转成多指令序列或高延迟，`umulhi+移位` 把每维坐标分解从长除法降为 2-3 条整数指令；`exp2`/`log2` 与乘常数可映射到硬件 `expf`/`rcpf` 或半精度 `h2exp2/h2rcp`，减少 transcendental 调用或除法指令；位运算提取 UE8M0 可避免 log2/ceil/exp2 三条浮点指令。

**代价/权衡**：`DivModFast` 依赖 host 预计算与常数作为 kernel 参数；对负索引或 64-bit 除数未证明正确，且 magic number 有 32-bit 溢出边界；`exp2f` 重写需要把 scale/系数提前乘 `log2e`，改变常量表达与精度路径（`exp2f(x*log2e)` 与 `expf(x)` 存在舍入差异）；`rcpf`/`__expf`/半精度 `h2exp2` 都是近似，精度要求高的 logits/softmax 需用误差门槛验证；位运算 UE8M0 仅在注释声称 bit-exact 的范围内成立。

**回归触发**：除数变为 0、索引为负或超过 32-bit、`log2e` 常数精度/float16 范围溢出、half2 激活输入超出 fp16 可表示范围、`exp2f` 重写后 `M_LOG2E` 未同步到所有路径，或近似函数在关键模型上超精度门槛时，必须回退精确路径。回归验证应逐元素对比参考实现（如 `torch.testing.assert_close` 的 atol/rtol）、覆盖极值输入，并确认位运算快路径与 `exp2f(ceilf(log2f))` 的 bit-exact 声明有对应测试。

## 组合准则与回归检查

1. **先结构后指令**：案例 D 的 101→533 GB/s 来自 launch/并行维度重构，随后寄存器复用才把 533 推到 593；在 grid 只覆盖 32 个 block 时，任何强度缩减/谓词优化都难以翻身（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:366-414`）。
2. **一次只扰动一个维度**：每项模式都应保留基线 kernel 作为回退，按 shape 分别对比；模式 1/4/5 会影响正确性边界，必须先过逐元素对照再谈性能。
3. **跨平台相反行为要分别门卫**：同一 packed H=12 路径在 C500 与 C600-U 上表现相反，固定源码按设备名与形状分别选择 BV=32 与 BV=64（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:875-916`）；不能把一个平台的 fastpath 无条件套到另一平台。
4. **记录 tradeoff 的量化上限**：例如 split-K parallel 的第二 kernel 成本（`mcTlass/include/mctlass/gemm/device/gemm_splitk_parallel.h:337-386`）、转置 SMEM 的 barrier 成本（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:858-870`），都应纳入是否保留 fastpath 的决策。
5. **保留回退路径与触发条件**：模式 1 的非整块回退、模式 2 的标量尾部、模式 4 的 mask、模式 7 的精确 exp/除法回退，必须在测试中覆盖；没有回退测试的 fastpath 等于把形状假设写死。

## 未决条件

- 本卡不提供任何实测性能或数值结果；引用的 mcoplib 指南数值是历史实验记录，未在本卡环境复现。
- “资源节省”是根据硬件常数（64-lane wave、64K regs/AP、32 bank x 4B、64/128KB shared 等）与源码机制做的推断，未逐模式采集 profiler 计数器。
- 模式 7 的近似函数误差、DivModFast 的边界（负索引/64-bit 除数）与位运算 UE8M0 的 bit-exact 范围需要独立单元测试确认。
- 固定快照未提供 Slot-2/VALU 发射槽的直接说明；与指令发射槽相关的进一步优化需回查 SDK/指令文档。
- 关联阅读：`../concepts/maca-wave64-memory-and-execution-concepts.md`、`../operators/causal-conv1d-and-mamba-ssd.md`、`../operators/chunk-solve-tril-and-kda-recurrence.md`、`../operators/embedding-vocab-and-loss-ops.md`、`../operators/custom-allreduce-and-moe-alltoall.md`。
