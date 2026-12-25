---
type: Optimization
title: 'MACA 异步拷贝、Barrier 与 schedbound 机制：mcTlass/mcoplib 宏、GVM/BSM 计数与调度块分隔'
description: '固定源码 mcTlass@3d125cdd、flashattn@8f279843、mcFlashMLA@82c9f1bb、McFlashInfer@4d23f89f、mcoplib@39511c53、vLLM-metax@2b99eff7、sglang@1c1ca8ba 的 MACA 异步原语机制：arrive_gvmcnt(64+num)/arrive_bsmcnt(4096+128*num)/barrier_ex(0/1/2/4) 的立即数编码、mcTlass MACA_CP_ASYNC_ACTIVATED=0 下仍发射 llvm.mxc.cp.async 的 Builtin 路径、flashattn/mcFlashMLA/McFlashInfer 的 GVM→BSM 包装与 barrier_gvm 变体、schedbound_begin/end 的调度块分隔与一处未闭合实例、mcoplib/vLLM/SGLang 的 async/noasync 重叠模式与 227 vs 372 GB/s 源码注释证据、NVIDIA SM100-only TMA/mbarrier/TMEM 路径的不可达标记；status draft，源码核验、未上机实测。'
tags:
- task.optimization
- task.lookup
- task.migration
- topic.architecture
- topic.operators
- topic.performance
- topic.compilation
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mctlass-cp-macro
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L44-L53
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: mctlass-cp-impl
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L180-L205
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: mctlass-cp-impl2
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L440-L470
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: mctlass-cp-wait
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L550-L575
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: mctlass-multistage-loop
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L595-L655
  locator: include/mctlass/gemm/threadblock/mma_multistage.h
  role: implementation
- key: mctlass-multistage-reg
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L3550-L3625
  locator: include/mctlass/gemm/threadblock/mma_multistage.h
  role: implementation
- key: mctlass-multistage-4buf
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L3735-L3785
  locator: include/mctlass/gemm/threadblock/mma_multistage.h
  role: implementation
- key: flashattn-utils-wrappers
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/utils/utils.h#L545-L575
  locator: csrc/flash_attn/utils/utils.h
  role: header
- key: flashattn-utils-copy
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/utils/utils.h#L860-L920
  locator: csrc/flash_attn/utils/utils.h
  role: header
- key: flashattn-utils-bsm-async
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/utils/utils.h#L1520-L1565
  locator: csrc/flash_attn/utils/utils.h
  role: header
- key: flashattn-x1500-k64
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h#L200-L250
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h
  role: implementation
- key: flashattn-x1500-k64-sched
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h#L395-L440
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h
  role: implementation
- key: flashattn-x1000-k64
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h#L905-L1055
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h
  role: implementation
- key: flashattn-copy-sm80
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/mctlass/include/cute/arch/copy_sm80.hpp#L39-L45
  locator: csrc/mctlass/include/cute/arch/copy_sm80.hpp
  role: header
- key: flashattn-copy-alg
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/mctlass/include/cute/algorithm/copy.hpp#L451-L464
  locator: csrc/mctlass/include/cute/algorithm/copy.hpp
  role: header
- key: mcflashmla-utils-bar
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/utils/utils.h#L255-L281
  locator: csrc/utils/utils.h
  role: header
- key: mcflashmla-utils-copy
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/utils/utils.h#L417-L456
  locator: csrc/utils/utils.h
  role: header
- key: mcflashmla-kernel
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h#L250-L320
  locator: csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h
  role: implementation
- key: mcflashmla-copy-alg
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/mctlass/include/cute/algorithm/copy.hpp#L451-L462
  locator: csrc/mctlass/include/cute/algorithm/copy.hpp
  role: header
- key: mcflashinfer-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/utils.cuh#L405-L421
  locator: include/flashinfer/utils.cuh
  role: header
- key: mcflashinfer-cp
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/cp_async.cuh#L43-L136
  locator: include/flashinfer/cp_async.cuh
  role: header
- key: mcflashinfer-mla
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_utils_64b.cuh#L223-L234
  locator: include/flashinfer/attention/mla_utils_64b.cuh
  role: implementation
- key: mcflashinfer-prefill
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill_kernels_xcore1500.cuh#L130-L250
  locator: include/flashinfer/attention/prefill_kernels_xcore1500.cuh
  role: implementation
- key: mcoplib-utils
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/utils.cuh#L136-L214
  locator: kernel/utils.cuh
  role: header
- key: mcoplib-moe-topk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/moe_softmax_topk.cuh#L1770-L1800
  locator: kernel/moe_softmax_topk.cuh
  role: implementation
- key: mcoplib-moe-comment
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/moe_softmax_topk.cuh#L2165-L2185
  locator: kernel/moe_softmax_topk.cuh
  role: implementation
- key: mcoplib-indexer
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/indexer_norm_rope.cu#L95-L160
  locator: op/indexer_norm_rope.cu
  role: implementation
- key: mcoplib-guide-c500
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md#L272-L335
  locator: Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md
  role: reference
- key: mcoplib-guide-c500-ref
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md#L954-L973
  locator: Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md
  role: reference
- key: mcoplib-guide-c600
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L535-L555
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: mcoplib-gptq
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/gptq_marlin.cuh#L60-L135
  locator: kernel/gptq_marlin.cuh
  role: implementation
- key: mcoplib-mma
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/include/mma_common.cuh#L89-L145
  locator: op/sglang/include/mma_common.cuh
  role: header
- key: vllm-hgemm-common
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/gptq/Hgemm_common.cuh#L19-L96
  locator: csrc/libtorch_stable/quantization/gptq/Hgemm_common.cuh
  role: header
- key: vllm-hgemm-gptq-a
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/gptq/hgemm_gptq.h#L733-L750
  locator: csrc/libtorch_stable/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: vllm-hgemm-gptq-b
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/gptq/hgemm_gptq.h#L1068-L1100
  locator: csrc/libtorch_stable/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: vllm-attnres
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/kimi_k3/attn_res_kernel.cu#L1-L140
  locator: csrc/libtorch_stable/kimi_k3/attn_res_kernel.cu
  role: implementation
- key: sglang-copy
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/humming_maca_copy.cuh#L1-L49
  locator: python/sglang/srt/layers/quantization/humming/humming_maca_copy.cuh
  role: implementation
aliases:
- arrive_gvmcnt
- arrive_bsmcnt
- barrier_ex
- mxc schedbound
- _vmov_cp_async
- ldg_b128_bsm
- barrier_gvm
- GVM BSM counter
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: arrive-barrier-encoding
  kind: code
  section: 宏与计数编码：arrive_gvmcnt/arrive_bsmcnt/barrier_ex 的立即数布局
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-utils
  - mcoplib-mma
  - vllm-hgemm-common
  - mcoplib-guide-c500
  - mcoplib-guide-c500-ref
  locator: mcoplib/kernel/utils.cuh
  note: mcoplib/Hgemm_common/mma_common 的 MACA 分支定义 arrive_gvmcnt(num)=__builtin_mxc_arrive(64+num)、arrive_bsmcnt(num)=__builtin_mxc_arrive(4096+128*num)、arrive_gvm_bsmcnt(gvm,bsm)=__builtin_mxc_arrive(4096|(128*bsm)|64|gvm)、barrier_all/bsm/inst=barrier_ex(0/1/2)、FENCE__=asm volatile(";")；按同一布局：bit12=BSM 使能，bits7..11=BSM 阈值，bit6=GVM 使能，bits0..5=GVM 阈值。flashattn 与 McFlashInfer 另有 barrier_ex(4)（命名 barrier 4）。
- id: mctlass-cp-async-builtin
  kind: code
  section: mcTlass 多阶段流水：cp.async 关闭后的 _vmov_cp_async 与 arrive/barrier 对
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mctlass-cp-macro
  - mctlass-cp-impl
  - mctlass-cp-impl2
  - mctlass-cp-wait
  - mctlass-multistage-loop
  - mctlass-multistage-reg
  - mctlass-multistage-4buf
  locator: mcTlass/include/mctlass/arch/memory_sm80.h
  note: __MACA_ARCH__ 下 MACA_CP_ASYNC_ACTIVATED=0，但 _vmov_cp_async 仍以 asm("llvm.mxc.cp.async.global.to.shared") 定义，且 cp_async/ cp_async_zfill 的 Builtin 特化与 MACA_CP_ASYNC_ACTIVATED 假分支（L197-198、L445-446、L463-464）仍发射该 builtin；cp_async_fence/cp_async_wait<N>/wait<0> 在宏=0 时全为空。mma_multistage 因此不使用它们，而是：L603 __builtin_mxc_arrive(64*64+128*10)=4096+1280（解码为 bsm 阈值10）后 __builtin_mxc_barrier()，L651 arrive(64)=gvm 阈值0；寄存器多缓冲 copy_tiles_and_advance_2register_A_/B_ 用 __builtin_mxc_load_global_async128 读 v4i，4 组 A/B 缓冲后 arrive(64+3)=gvm 阈值3，循环内 __builtin_mxc_barrier() 分隔。
- id: flash-gvm-bsm-wrappers
  kind: code
  section: FlashAttention / FlashMLA / FlashInfer 的 GVM→BSM 包装与 barrier_gvm 变体
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - flashattn-utils-wrappers
  - flashattn-utils-copy
  - flashattn-utils-bsm-async
  - flashattn-copy-sm80
  - flashattn-copy-alg
  - mcflashmla-utils-bar
  - mcflashmla-utils-copy
  - mcflashmla-copy-alg
  - mcflashinfer-utils
  - mcflashinfer-cp
  - mcflashinfer-prefill
  locator: flashattn/csrc/flash_attn/utils/utils.h
  note: flashattn 包装：cp_async_wait<M=0>→arrive_gvmcnt(M)；sync_threads<N=2>→arrive_bsmcnt(0)+barrier_ex(N)；barrier<N=2>→barrier_ex(N)；barrier_gvm<M=0,N=2>→arrive_gvmcnt(M)+barrier_ex(N)；copy_b128_bsm_async/copy_global_to_share 用 __builtin_mxc_ldg_b128_bsm(_predicator) 且末参 true（禁止编译器插入 arrive）→调用方必须手动 arrive_gvmcnt/barrier_gvm；copy_global_to_reg 走 ldg_b128(sync)。mcFlashMLA 同构但 barrier_gvm<N,M=2>（首参仍为 gvm）；copy_global_to_reg 用 __builtin_mxc_load_global_async128。McFlashInfer：sync_threads()=arrive_bsmcnt(0)+barrier_ex(4)，template sync_threads<N=0,M=4>，cp_async_bsm_wait<N>=arrive_gvmcnt(N)+barrier_ex(4)；cp_async.cuh 在 FLASHINFER_CP_ASYNC_ENABLED 未定义时 commit_group/wait_group 为空、load_128b/pred_load_128b 退化为 uint4 赋值。
- id: schedbound-mechanics
  kind: code
  section: schedbound：把 prefetch 与计算切进独立调度块
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - flashattn-x1500-k64
  - flashattn-x1500-k64-sched
  - flashattn-x1000-k64
  - mcflashmla-kernel
  - mcflashinfer-mla
  - mcflashinfer-prefill
  locator: flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h
  note: flashattn xcore1500 k64 在 softmax get_row_max 后用 schedbound_begin/end 包住 K 的 copy_b128_bsm_async（L404-410），随后 barrier_gvm<ldg_K_cnt>() 连接 V gemm_rs；同一文件另有多处 barrier_gvm<0>/<0,4>；xcore1000 k64 的 914-919、985-987、1042-1047、1161-1166、1576-1581、1663-1668、1747-1752 用同样成对 begin/end 包住 softmax→V 转换复制；McFlashInfer mla_utils_64b L223-234 成对包住 ckv/kpe 的 load_kv_w_partial；McFlashMLA xcore1500 64x32 仅在 L297 有 begin，全文件 grep 无对应 schedbound_end（未闭合）；prefill_kernels_xcore1500 L136/211/232-248 使用 cp_async_bsm_wait 与 sync_threads 交替。
- id: consumer-overlap-and-guards
  kind: code
  section: 消费侧：mcoplib/vLLM/SGLang 的重叠模式与 NVIDIA-only 守卫
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-moe-topk
  - mcoplib-moe-comment
  - mcoplib-indexer
  - mcoplib-gptq
  - vllm-hgemm-gptq-a
  - vllm-hgemm-gptq-b
  - vllm-attnres
  - sglang-copy
  locator: mcoplib/kernel/moe_softmax_topk.cuh
  note: mcoplib moe_softmax_topk 的 topk 路径以 2 条 ldg_b128_reg_async + arrive_gvmcnt(0) 为一批（L1777-1799），在 FILL8/SORT8/MERGE8 计算后换下一对；L2170-2174 源码注释称纯读探测的 async 路径上限 ~227 GB/s，而同形状连续读可到 ~372 GB/s，怀疑受限于有限未完成请求/gvmcnt barrier；indexer_norm_rope 先发 4 条 input b128 async + weight async，再 arrive_gvmcnt(4) 让 weight 留在飞行、arrive_gvmcnt(0) 后做 affine；gptq_marlin 用 ldg_b128_reg_noasync 读 atomic cache、stg_b64_async 写输出；Hgemm_common.cuh 与 mma_common.cuh 复制同一套宏；hgemm_gptq 的 ldg_a 使用 ldg_b32_reg_noasync，on_dequant_niters1 用 sts_a→next_k_pre→ldg_b/ldg_a→barrier_bsm 同步 smem；sglang humming_maca_copy 的 direct copy 仅整物理 wave 可用、commit 为空、wait 排空全部（arrive(64)）；vLLM kimi_k3 attn_res_kernel.cu 是 SM100-only TMA/mbarrier/TMEM/elect.sync 路径，MACA 不可达。
- id: resource-pitfalls-trick
  kind: code
  section: 资源方程、陷阱与 Trick 五问
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mctlass-cp-macro
  - mctlass-multistage-loop
  - mctlass-multistage-4buf
  - flashattn-utils-wrappers
  - flashattn-utils-bsm-async
  - mcflashinfer-utils
  - mcflashmla-kernel
  - mcoplib-utils
  - mcoplib-moe-comment
  - mcoplib-guide-c600
  - vllm-attnres
  locator: mcoplib/kernel/utils.cuh
  note: 立即数位域、barrier ID 2/4 差异、ldg_b128_bsm 末参 true 禁自动 arrive、mcFlashMLA schedbound 未闭合、cp.async 双缓冲在 C600 指南实测 387 GB/s(-31%)、227 vs 372 GB/s 源码注释、barrier_bsm 仅同步 smem 不等待 GVM、SM100 路径不可达。
---

# MACA 异步拷贝、Barrier 与 schedbound 机制：mcTlass/mcoplib 宏、GVM/BSM 计数与调度块分隔

## 适用边界与核心结论

本卡跨 7 个固定快照：`mcTlass@3d125cdd`、`flashattn@8f279843`、`mcFlashMLA@82c9f1bb`、`McFlashInfer@4d23f89f`、`mcoplib@39511c53`、`vLLM-metax@2b99eff7`、`sglang@1c1ca8ba`。C500 执行模型（64-lane wave、32 wave/AP、5 issue slot、SMEM 64 KiB）见 [cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md) 与 [c500](../../../metax/hardware/guides/c500.md)；本卡只讨论异步拷贝、计数 arrive、barrier 与 schedbound 的指令级契约。

- **MACA 没有可用的 CUDA `cp.async` 语义**：mcTlass 在 `__MACA_ARCH__` 下把 `MACA_CP_ASYNC_ACTIVATED` 设为 0（`mcTlass/include/mctlass/arch/memory_sm80.h:44-46`），CUTE 的 SM80 cp.async 开关被 `#if defined(__MACA_ARCH__) && 0` 禁用（`flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:39-41`）；异步拷贝由 `__builtin_mxc_ldg_b{32,64,128}_bsm[_predicator]`（GVM→BSM 直接搬）与 `__builtin_mxc_load_global_async{128}`（GVM→寄存器）完成，同步由 `__builtin_mxc_arrive(...)` 与 `__builtin_mxc_barrier_ex(N)` 组成的计数协议完成。
- **`arrive` 的立即数是一个位域**：mcoplib / Hgemm_common / mma_common 统一给出 `arrive_gvmcnt(num) = __builtin_mxc_arrive(64 + num)`、`arrive_bsmcnt(num) = __builtin_mxc_arrive(4096 + 128 * num)`、`arrive_gvm_bsmcnt(gvm,bsm) = __builtin_mxc_arrive(4096 | (128*bsm) | 64 | gvm)`（`mcoplib/kernel/utils.cuh:146-153`；`vLLM-metax/csrc/libtorch_stable/quantization/gptq/Hgemm_common.cuh:85-91`）。按此布局：bits 0..5 = GVM 阈值，bit 6 = GVM 使能，bits 7..11 = BSM 阈值，bit 12 = BSM 使能。
- **`ldg_b128_bsm(_predicator)` 默认不自动 arrive**：flashattn/mcFlashMLA 的 `copy_b128_bsm_async` 给末参传 `true`，源码注释写 “If it is true, the compiler will not insert arrive.”（`mcFlashMLA/csrc/utils/utils.h:444-452`；`flashattn/csrc/flash_attn/utils/utils.h:1544-1556`），因此调用方必须用 `barrier_gvm<...>()` / `arrive_gvmcnt` 显式同步。
- **`schedbound_begin/end` 是编译器调度块边界**：用于把 K/V 预取或 softmax 后的 LDS 复制与相邻计算隔开（例见 `flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:404-410`）；但 `mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:297` 只有 `begin`、全文件无 `end`（见陷阱）。
- **`barrier_ex(2)` 与 `barrier_ex(4)` 并存**：flashattn/mcFlashMLA 默认用 2，McFlashInfer 的 `sync_threads()`/`cp_async_bsm_wait<N>()` 用 4（`McFlashInfer/include/flashinfer/utils.cuh:405-421`）；两者是不同命名 barrier id，跨 kernel 混用会错配。
- 全部为固定 HEAD 源码级结论；唯一的性能数字来自源码/指南注释（227 vs 372 GB/s、387 GB/s / -31%），不是本卡实测。

## 宏与计数编码：arrive_gvmcnt/arrive_bsmcnt/barrier_ex 的立即数布局

### 宏定义总表（MACA 分支）

| 宏 | 展开 | 解码/语义 | 证据 |
|---|---|---|---|
| `arrive_gvmcnt(num)` | `__builtin_mxc_arrive(64 + num)` | bit6 置位（GVM 使能），低 6 位为 GVM 阈值 `num`；`num` 取 0..63 才不会溢出到 bit7 | `mcoplib/kernel/utils.cuh:146-147`；`vLLM-metax/csrc/libtorch_stable/quantization/gptq/Hgemm_common.cuh:85-86`；`mcoplib/op/sglang/include/mma_common.cuh:89-145` |
| `arrive_bsmcnt(num)` | `__builtin_mxc_arrive(4096 + 128 * num)` | bit12 置位（BSM 使能），bits7..11 为 BSM 阈值 `num`；`num` 取 0..31（`128*32 = 4096`） | `mcoplib/kernel/utils.cuh:146-148`；`vLLM-metax/csrc/libtorch_stable/quantization/gptq/Hgemm_common.cuh:85-87` |
| `arrive_gvm_bsmcnt(gvm,bsm)` | `__builtin_mxc_arrive(4096 \| (128 * bsm) \| 64 \| gvm)` | 同时设 BSM 使能/阈值与 GVM 使能/阈值（OR 组合） | `mcoplib/kernel/utils.cuh:146-149`；`vLLM-metax/csrc/libtorch_stable/quantization/gptq/Hgemm_common.cuh:85-88` |
| `barrier` | `__builtin_mxc_barrier_inst` | 指令级 barrier（等价 `barrier_ex(2)` 的指令形式） | `mcoplib/kernel/utils.cuh:150`；`vLLM-metax/csrc/libtorch_stable/quantization/gptq/Hgemm_common.cuh:89` |
| `barrier_all` | `__builtin_mxc_barrier_ex(0)` | barrier_ex 0 | `mcoplib/kernel/utils.cuh:151` |
| `barrier_bsm` | `__builtin_mxc_barrier_ex(1)` | 仅共享内存（BSM）范围的 barrier；等待 BSM 写入可见，不等 GVM 计数 | `mcoplib/kernel/utils.cuh:152`；`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:272-295` |
| `barrier_inst` | `__builtin_mxc_barrier_ex(2)` | 指令 barrier | `mcoplib/kernel/utils.cuh:153` |
| `FENCE__` | `asm volatile(";")` | 空汇编（只有编译器调度屏障效果，不产生硬件内存栅栏） | `mcoplib/kernel/utils.cuh:146`；`vLLM-metax/csrc/libtorch_stable/quantization/gptq/Hgemm_common.cuh:84` |
| `sync_threads()`（McFlashInfer） | `arrive_bsmcnt(0); barrier_ex(4)` | 使用 barrier id 4 的 CTA 同步 | `McFlashInfer/include/flashinfer/utils.cuh:405-409` |
| `sync_threads<N=0,M=4>()`（McFlashInfer） | `arrive_bsmcnt(N); barrier_ex(M)` | 可传 BSM 阈值与 barrier id | `McFlashInfer/include/flashinfer/utils.cuh:411-415` |
| `cp_async_bsm_wait<N>()`（McFlashInfer） | `arrive_gvmcnt(N); barrier_ex(4)` | 等 GVM 阈值 N 并做 barrier id 4 | `McFlashInfer/include/flashinfer/utils.cuh:417-421` |
| `sync_threads<N=2>()`（flashattn） | `arrive_bsmcnt(0); barrier_ex(N)` | barrier id 默认 2 | `flashattn/csrc/flash_attn/utils/utils.h:556-561` |
| `barrier_gvm<M=0,N=2>()`（flashattn） | `arrive_gvmcnt(M); barrier_ex(N)` | 先减 GVM 计数再等 barrier_ex(N) | `flashattn/csrc/flash_attn/utils/utils.h:567-572` |
| `barrier_gvm<N,M=2>()`（mcFlashMLA） | `arrive_gvmcnt(N); barrier_ex(M)` | 首参仍为 GVM 阈值，但无默认值；M 默认 2 | `mcFlashMLA/csrc/utils/utils.h:276-281` |

> **立即数解码示例**：`arrive(64*64 + 128*10) = 4096 + 1280 = 5376`。按上述布局 = bit12 置位 + bits7..11 = 10 → **BSM 阈值 10、无 GVM 使能位**（等价 `arrive_bsmcnt(10)`）；而 `arrive_gvm_bsmcnt(64, 10)` 是 `4096 | 1280 | 64 | 64 = 5504`。两值差 128（bit7）。源码 `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:603` 直接用字面值 `64*64 + 128*10`，未注释其计数含义，需按编译器/硬件语义确认是否本意就是 BSM 阈值 10。
> 另外 `arrive(64 + 3) = 67` = `arrive_gvmcnt(3)`（GVM 使能 + 阈值 3）；`arrive(64)` = `arrive_gvmcnt(0)`（GVM 使能 + 阈值 0）。

## mcTlass 多阶段流水：cp.async 关闭后的 _vmov_cp_async 与 arrive/barrier 对

### `memory_sm80.h`：宏关闭但 builtin 仍在

- `#if defined(__MACA_ARCH__) #define MACA_CP_ASYNC_ACTIVATED 0`（`mcTlass/include/mctlass/arch/memory_sm80.h:44-46`）；同时声明 `extern __device__ void _vmov_cp_async(...) __asm("llvm.mxc.cp.async.global.to.shared");`（`:50-53`）。
- `cp_async<SizeInBytes, CacheOperation::Always, Pred_Guard>` 在 `#if MACA_CP_ASYNC_ACTIVATED` 为假时，走 `_vmov_cp_async`（谓词真）或清零 smem（谓词假）（`mcTlass/include/mctlass/arch/memory_sm80.h:177-199`）。`cp_async_zfill<SizeInBytes, CacheOperation::Always>` 同样在假分支调用 `_vmov_cp_async`（`:440-448`）。`cp_async<SizeInBytes, CacheOperation::Builtin, false>` 则无条件调用 `_vmov_cp_async`（`:455-466`）。
- **但同步原语全为空**：`cp_async_fence()` 内部 `#if MACA_CP_ASYNC_ACTIVATED` 才发 `cp.async.commit_group`（假 → 无操作）；`cp_async_wait<N>()` 与 `cp_async_wait<0>()` 同样在宏 0 时无操作（`mcTlass/include/mctlass/arch/memory_sm80.h:550-574`）。
- 结论：`Builtin` cache-op 路径下 `_vmov_cp_async` 确实发射到硬件，但 mcTlass 的 `cp_async_*` 等待函数不提供任何同步；必须像 `mma_multistage` 那样改用 `__builtin_mxc_arrive` + `__builtin_mxc_barrier()`。如果沿用 CUTLASS 风格的 `cp_async_fence(); cp_async_wait<kStages-2>();` 在该路径下会完全失去同步。

### `mma_multistage.h`：主循环与寄存器多缓冲

| 位置 | 代码模式 | 说明 | 证据 |
|---|---|---|---|
| 主循环 Builtin 分支 | `__builtin_mxc_arrive(64*64 + 128 * 10); __builtin_mxc_barrier();` | 替代被注释掉的 `cp_async_fence()/cp_async_wait<kStages-2>()/__syncthreads()`；只在 `CacheOperation::Builtin == kCacheOpA && == kCacheOpB` 时使用，否则 `if constexpr (!MacaSpecialTag) __syncthreads()` | `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:595-607` |
| warp_mma 末尾 | `__builtin_mxc_arrive(64);` | 每轮 warp MMA 收尾 unregister gvm 计数 0 | `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:649-653` |
| 寄存器双缓冲加载 | `copy_tiles_and_advance_2register_A_/B_`：`reg_ptr_A_[index_A] = __builtin_mxc_load_global_async128((v4i*)(iterator_A.get() + cross_offset_A_))` | A/B 各自循环 `AsyncCopyIterationsPerStage * kAccessesPerVector`，写到 `v4i` 寄存器数组；随后 `copy_tiles_and_advance_2share_A_/B_` 把寄存器拆成两半写 smem（`HalfAccessType`，`register_offset_l/r` 用于 A 的交错） | `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:3552-3620` |
| 4 组寄存器缓冲 | `v4i smem_register_A_1..4/B_1..4`（各 `AsyncCopyIterationsPerStage * kAccessesPerVector` 个 `v4i`）；预发 A1/B1、A2/B2 后 `__builtin_mxc_arrive(64 + 3)` | 预发两组（A1/B1,A2/B2）后用 gvm 阈值 3 让较早的异步 load 在计算期间完成；循环内 `__builtin_mxc_barrier()` 分隔下一组加载与当前 MMA | `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:3741-3782` |
| `2share` 变体 | `copy_tiles_and_advance_2register_A_` 后 `arrive(64)` 再 `copy_..._2share_A_/B_`、`__builtin_mxc_barrier()` | 另一条路径用 gvm 阈值 0 等全部 load 完成，再写 smem 后 barrier | `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:3688-3705`（本卡只引 3550-3782 索引，具体行号见源码） |

> 注意上表 4 组缓冲的 `arrive(64 + 3)` 是 `arrive_gvmcnt(3)`（不是 “gvm 64 + 3”）；`arrive(64)` 是 `arrive_gvmcnt(0)`。

## FlashAttention / FlashMLA / FlashInfer 的 GVM→BSM 包装与 barrier_gvm 变体

### 三套包装函数对照

| 能力 | flashattn（`csrc/flash_attn/utils/utils.h`） | mcFlashMLA（`csrc/utils/utils.h`） | McFlashInfer（`include/flashinfer/utils.cuh`） |
|---|---|---|---|
| `cp_async_wait<M>` | `template <int M = 0> cp_async_wait() { __builtin_mxc_arrive_gvmcnt(M); }`（`:550-553`） | `template <int N> cp_async_wait() { __builtin_mxc_arrive_gvmcnt(N); }`（`:264-267`） | `cp_async.cuh` 的 `commit_group()`/`wait_group<n>()` 仅在 `FLASHINFER_CP_ASYNC_ENABLED` 下发 PTX（`:43-58`），MACA 下为空；GVM 等待用 `cp_async_bsm_wait<N>() = arrive_gvmcnt(N); barrier_ex(4)`（`McFlashInfer/include/flashinfer/utils.cuh:417-421`） |
| `sync_threads` | `template <int N = 2> sync_threads() { arrive_bsmcnt(0); barrier_ex(N); }`（`:556-561`） | 同型 `template <int N = 2>`（`:269-274`） | 非模板 `sync_threads() { arrive_bsmcnt(0); barrier_ex(4); }`（`:405-409`）；模板 `template <int N=0,int M=4> sync_threads() { arrive_bsmcnt(N); barrier_ex(M); }`（`:411-415`） |
| `barrier` | `template <int N = 2> barrier() { barrier_ex(N); }`（`:563-566`） | 同型（`:275-278`） | 无同名（直接 `barrier_ex` 语义由上述封装覆盖） |
| `barrier_gvm` | `template <int M = 0, int N = 2> barrier_gvm() { arrive_gvmcnt(M); barrier_ex(N); }`（`:568-572`） | `template <int N, int M = 2> barrier_gvm() { arrive_gvmcnt(N); barrier_ex(M); }`（`:280-283`） | 通过 `cp_async_bsm_wait<N>()` 等价 `barrier_gvm<N,4>` |
| GVM→BSM 128b | `copy_global_to_share` / `copy_b128_bsm_async`：`__builtin_mxc_ldg_b128_bsm(dst,src,0,-1,true,true,false,true)`（`flashattn/csrc/flash_attn/utils/utils.h:897-920`、`:1520-1562`） | `copy_b128_bsm_async` 同型（`mcFlashMLA/csrc/utils/utils.h:417-456`），末参注释 `true // If it is true, the compiler will not insert arrive.` | `cp_async.cuh` 在未启用 CP_ASYNC 时 `load_128b/pred_load_128b` 退化为 `*((uint4*)smem)=*((uint4*)gmem)` / 清零（`:68-136`）；xcore1500 prefill 使用 `cp_async_bsm_wait` 而非 CP_ASYNC 宏 |
| GVM→寄存器 128b | `copy_global_to_reg`：`__builtin_mxc_ldg_b128(src_ptr,0,-1,true,true,false,false)`（`flashattn/csrc/flash_attn/utils/utils.h:868-886`） | `copy_global_to_reg` 同型（`mcFlashMLA/csrc/utils/utils.h:397-411`）；CUTE 路径 `flashattn/csrc/mctlass/include/cute/algorithm/copy.hpp` 用 `__builtin_mxc_load_global_async128(src_ptr)`（MC `mcFlashMLA/csrc/mctlass/include/cute/algorithm/copy.hpp:451-462`） | `copy_global_to_reg` 走 `__builtin_mxc_ldg_b128`（非 async 标志） |
| 参数语义 | `ldg_b128_predicator(base, 0, ret0_en, true, false, <async_flag>, pred, 1, MACA_ICMP_EQ)`：第 6 个布尔 `true`=async、`false`=noasync（对比 mcoplib 宏 `ldg_b128_reg_async` 第 6 位 true、`ldg_b128_reg_noasync` false，`mcoplib/kernel/utils.cuh:157-176`） | 同 | 同 |

- **`ldg_b128_bsm` 的最后一个布尔参数**：`true` 表示“编译器不插入 arrive”（`mcFlashMLA/csrc/utils/utils.h:444-452`；`flashattn/csrc/flash_attn/utils/utils.h:1544-1556`）。因此 `copy_b128_bsm_async` 之后必须显式调用 `barrier_gvm<...>()` / `arrive_gvmcnt(...)`；`copy_global_to_share` 同样末参 `true`，调用者需自行协调。相反，若使用 mcoplib 的 `ldg_b128_bsm_async` 宏（`mcoplib/kernel/utils.cuh:194-196`、`vLLM-metax/csrc/libtorch_stable/quantization/gptq/Hgemm_common.cuh:74-76`），其 predicator 第 6 位 `true` 为 async、且该宏自身也不做 arrive，仍需 `arrive_gvmcnt`。
- **CUTE 层**：`flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:39-41` 以 `#if defined(__MACA_ARCH__) && 0` 关闭 `CUTE_ARCH_CP_ASYNC_SM80_ENABLED`；`:43-45` 对 `__MACA_ARCH__ == 1500 || 1600` 定义 `MACA_ARCH_LDS_TRANS_ENABLED`（转置 LDS 支持，xcore1000 不定义）。`flashattn/csrc/mctlass/include/cute/algorithm/copy.hpp:451-464`（flashattn）/`:451-462`（mcFlashMLA）的 `copy_global_to_reg` 直接调用 `__builtin_mxc_load_global_async128(src_ptr)`，属 GVM→寄存器异步路径。
- **FlashAttention 协作例**：xcore1500 k64 在 prologue 用 `copy_b128_bsm_async(tQgQ,...)` 搬 Q，随后 `barrier_gvm<0>()` + `sync_threads()`（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:204-208`）；K 用 `copy_b128_bsm_async(tKgK,...)` 预取（`:212`）；masking 循环中每轮先 `barrier_gvm<0>()` 再 `copy_b128_bsm_async` 搬 V（`:240-246`）；非 mask 循环末 `barrier_gvm<ldg_K_cnt>()` 再 `gemm_rs`（`:430-437`）。xcore1500 k32 用 `barrier_gvm<0, 4>`/`barrier_gvm<ldg_K_cnt, 4>` 把 barrier id 调成 4（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k32_xcore1500.h:333-386`）。
- **McFlashInfer prefill 协作例**：L136 `cp_async_bsm_wait<0>()` 等 Q 加载完；循环内 `cp_async_bsm_wait<NUM_GROUP_V>()` 后计算 QK、`sync_threads()` 后 `produce_kv` 再 `cp_async_bsm_wait<NUM_GROUP_K>()` 计算 SFM·V，再 `sync_threads()`（`McFlashInfer/include/flashinfer/attention/prefill_kernels_xcore1500.cuh:130-250`）；所有 `sync_threads()` 使用 barrier_ex(4)，`cp_async_bsm_wait<N>` 也使用 barrier_ex(4)，与 flashattn 的 barrier_ex(2) 不同。

## schedbound：把 prefetch 与计算切进独立调度块

`__builtin_mxc_schedbound_begin()` / `__builtin_mxc_schedbound_end()` 是给后端的调度边界内置（无返回值、无参数）：把两条指令之间的指令序列交给独立调度区域，阻止编译器把区间内/外的访存与计算跨边界重排，从而保护“先发预取、再用结果”或“先 softmax、再发起下一轮 LDS/V 复制”的重叠结构。

| 内核/文件 | 区间内容 | 是否成对 | 证据 |
|---|---|---|---|
| flashattn xcore1500 k64 | `schedbound_begin()` → `copy_b128_bsm_async(tKgK,...)` → `schedbound_end()`，位于 `get_row_max` 之后、`softmax_rescale_o_without_row_max` 之前；随后 `barrier_gvm<ldg_K_cnt>()` 把 K/V 预取与 `gemm_rs` 衔接 | 是（404-410） | `flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:395-440` |
| flashattn xcore1500 split k64 | 两处：551-560、1222-1231 | 是 | 同仓库 `flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_split_kernel_k64_xcore1500.h:551-560`（另见 `:1222-1231`） |
| flashattn xcore1000 k64 | 914-919（softmax_rescale 后包 V 的 `tOrVt` 复制）；985-987；1042-1047、1161-1166（`sync_threads<4>()` 后包 V 复制）；1576-1581、1663-1668、1747-1752（masking step 中同样包 V 复制；1527/1624/1712 附近注释称此 schedbound 用于防止编译器把 attn_mask 的 ldg 排到 ldgV 之后） | 是 | `flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h:905-1055`（其余行号见同文件 grep） |
| McFlashInfer mla_utils_64b | `schedbound_begin()` → 对 `ckv_frag/kpe_frag` 循环 `load_kv_w_partial` → `schedbound_end()` | 是（223-234） | `McFlashInfer/include/flashinfer/attention/mla_utils_64b.cuh:223-234` |
| McFlashMLA xcore1500 64x32 | 注释“separate gemmQK and gemmPV into two scheduling blocks”，L297 `schedbound_begin()`；之后 `apply_mask`/`get_row_max`/`copy_b128_page_bsm_async`/`softmax_rescale`/`sync_threads`/`gemm` 全部在区间内，**本文件无 `schedbound_end()`**（grep 仅一处） | **否** | `mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:250-320` |

- **作用解读（基于代码结构）**：flashattn xcore1500 k64 的区间只包住“K 的下一块预取 load”，使编译器把该 `copy_b128_bsm_async` 调度到 softmax 计算同一调度块内、与随后的 `softmax_rescale` 重叠，而不被 `get_row_max` 的依赖链挡住；xcore1000 的区间包住“V 的 `tOrVt` 复制”，防止 `attn_mask` 的全局加载被排到 V 加载之后（源码注释明示）。McFlashInfer 区间包住 `load_kv_w_partial` 的两类 smem 读取，把其与前面 mask/softmax 的边界固定。
- **风险**：`schedbound_begin` 若没有配对 `end`（McFlashMLA 该文件），后端可能报错、忽略或让“调度块”延伸到函数末尾/下一屏障；本卡只做源码事实记录，未编译确认其效果。其他 mcFlashMLA 文件（xcore1000、64x16）未在同一 grep 中出现 schedbound，说明该机制不是所有 kernel 模板统一启用。

## 消费侧：mcoplib/vLLM/SGLang 的重叠模式与 NVIDIA-only 守卫

### mcoplib 的 async/noasync 使用

| 文件/位置 | 模式 | 说明 | 证据 |
|---|---|---|---|
| `moe_softmax_topk.cuh` | 每批 2 条 `ldg_b128_reg_async(v0,v1)` + `arrive_gvmcnt(0)`，随后 `FILL8/SORT8/MERGE8`，再发下一对 | 8 个块 b0..b7 两两预取；`arrive_gvmcnt(0)` 等全部 gvm 完成后才消费寄存器；在计算排序/合并时下一对已在飞行（实现上每批先 arrive 再计算，因此重叠的是上一批计算与下一批? 代码顺序是 load→arrive→FILL8→load next pair→SORT8→arrive→FILL8(b)→…，即下一对 load 与当前 SORT8/MERGE8 之间无 arrive） | `mcoplib/kernel/moe_softmax_topk.cuh:1770-1800` |
| `moe_softmax_topk.cuh` 注释 | “baseline kernel reads only 32 B/thread (two float4) before a 32-shuffle serial chain -> too few loads in flight to saturate DRAM (pure-read probe ~227 GB/s while a contiguous read of the same [T,128] tensor sustains ~372).” | 源码自述纯读探测：async + gvmcnt 路径 ~227 GB/s，同形状连续读 ~372 GB/s；迭代 5 通过 row-batched（每 16-lane 子组多行、先发全部 RPS*2 个 float4）提高 MLP，数学与 baseline 逐 bit 相同 | `mcoplib/kernel/moe_softmax_topk.cuh:2165-2185` |
| `op/indexer_norm_rope.cu` | 4 条 `ldg_b128_reg_async(input)`（每 lane 4×16B = 32 bf16），接着 weight 的 `ldg_b128_reg_async`（q_only 仅每 8 个 head 发一次）；`arrive_gvmcnt(4)` 保留 4 条后发 weight 请求在飞行、先对 input 做 sum/sum_sq 归约；`arrive_gvmcnt(0)` 后再用 weight 做 affine；`__shfl_sync(0xffffffffffffffffULL, words[word], lane, 64)` 做 64-lane shuffle | 展示“阈值 4 让后发权重继续飞行、先消费先发输入”的计数用法；64-bit mask + width 64 是 wave64 的完整用法 | `mcoplib/op/indexer_norm_rope.cu:95-160` |
| `gptq_marlin.cuh` | `atomic_cache` 读取用 `ldg_b128_reg_noasync(..., pred, true)`（float4 累加，shared 归约）；输出用 `stg_b64_async` | 读同步、写异步；无显式 wait，依赖 kernel 结束隐式完成 | `mcoplib/kernel/gptq_marlin.cuh:60-135` |
| `op/sglang/include/mma_common.cuh` | MACA 分支复制 `ldg_b*_reg_{noasync,async}`、`ldg_b*_bsm_{noasync,async}`、`stg_b*_async` 宏 | 与 `kernel/utils.cuh` 同源重复定义，行号与宏名一致；修改时需同步两处 | `mcoplib/op/sglang/include/mma_common.cuh:89-145` |

### vLLM-metax 与 sglang 的对照

- `vLLM-metax/csrc/libtorch_stable/quantization/gptq/Hgemm_common.cuh:19-96` 定义与 mcoplib 同一套 MACA 宏（`ldg_b*_reg_{noasync,async}`、`ldg_b*_bsm_{...}`、`stg_b*_async`、`arrive_gvmcnt/arrive_bsmcnt/arrive_gvm_bsmcnt`、`barrier_all/bsm/inst`、`FENCE__`），`mma_16x16x16f16/bf16` 直接用 `__builtin_mxc_mma_16x16x16f16/bf16`。
- `vLLM-metax/csrc/libtorch_stable/quantization/gptq/hgemm_gptq.h:733-750` 的 `ldg_a` 用 `ldg_b32_reg_noasync(temp_a[i], gvm_addr, pred, true)`（带 M/NK 谓词组合）；`:1068-1100` 的 `on_dequant_niters1` 顺序为 `swap_b_cache(0); sts_a(); if(!KTAIL){next_k_pre(); ldg_b(k+1); ldg_a(k+1);} barrier_bsm; lds_a(0); dequant(0);`——用 `barrier_bsm` 做 A 从寄存器到 smem 后的 CTA 共享内存同步，不用 `__syncthreads`。这说明 `barrier_bsm` 适用于“所有线程写完 smem 后读”的 BSM 依赖，不应被用来等待 GVM 异步请求（那需要 `arrive_gvmcnt`/`barrier_ex(0)`）。
- `vLLM-metax/csrc/libtorch_stable/kimi_k3/attn_res_kernel.cu:1-140` 是 **NVIDIA Blackwell(SM100)-only** 的 `sm100::fwd_prod_v2` 实现：文件头注释“Production AttnRes forward for Blackwell (SM100)”；`BLK=288`（1 producer warp + 8 consumer warps，256 consumer threads），`FIRST_USER_NAMED_BARRIER=8`，用 `elect.sync`、`mbarrier.init/arrive.expect_tx/try_wait.parity`、`bar.sync` 命名 barrier、`tcgen05.alloc/dealloc/relinquish_alloc_permit`、`tcgen05.wait::st`、`cp.async.bulk`（TMA）等 SM100 指令。MACA 编译器不提供这些 PTX/TMEM 语义；该文件在 MACA 构建中属不可达/不可用路径（需确认是否被源列表排除），不能把其中的 producer/consumer warp specialization 当作 MACA 模板。
- `sglang/python/sglang/srt/layers/quantization/humming/humming_maca_copy.cuh:1-49`：MACA 的 `humming_maca_direct_copy` 仅在 `__activemask()==~0ULL`（完整物理 wave 全部活跃）时调用 `__builtin_mxc_ldg_b{32,64,128}_bsm(dst, src, 0, -1, true, true, false, true)`，否则退回 `*dst=*src`；`cp_async_commit_group()` 为空；`cp_async_wait_group<N>()` 调 `__builtin_mxc_arrive(64)`（即 `arrive_gvmcnt(0)` 排空全部）；`cp_async_commit_mbarrier` 编译期报错。这是“同一 MACA 硬件上，直接 copy 原语要求整 wave、且 wait 只能排空全部”的框架侧强制约束。

## 资源方程、陷阱与 Trick 五问

### 资源与指令方程

```text
arrive 立即数（按 mcoplib/Hgemm_common 布局）:
  bits 0..5  = GVM 阈值 g (0..63)
  bit 6      = GVM 使能 (64)
  bits 7..11 = BSM 阈值 b (0..31)
  bit 12     = BSM 使能 (4096)
  gvmcnt(g)      = 64 + g            (g ∈ 0..63)
  bsmcnt(b)      = 4096 + 128*b      (b ∈ 0..31)
  gvm_bsmcnt(g,b)= 4096 | 128*b | 64 | g
  arrive(64)     = gvm 阈值 0        (等所有 GVM)
  arrive(64+3)   = gvm 阈值 3        (允许 3 个未完成)
  arrive(64*64+128*10) = 4096+1280   (bsm 阈值 10, 无 gvm 使能位)

GVM→BSM 128b 单指令带宽（每条 lane 16B）:
  per logical 32-lane group = 32 * 16 = 512 B
  per 64-lane wave           = 64 * 16 = 1024 B = 1 KiB
  e.g. 一个 warp 每轮发 N 条 ldg_b128_bsm_async → N KiB/wave 的请求在飞行
GVM 阈值 M 的含义: 允许至多 M 个 async 请求尚未被消费（barrier_gvm<M> 等待到 ≤M）
asm 资源: FENCE__ = asm volatile(";") 不产生 fence 指令；
          barrier_bsm 只覆盖 BSM 顺序，不消耗 GVM 计数；
          __builtin_mxc_schedbound_begin/end 不发射数据路径指令，只为调度边界
并行度示例（C500, 104 AP, 32 waves/AP）:
  mcTlass 4 缓冲 = 4 组 (A,B) v4i 寄存器数组，预发两组后 arrive_gvmcnt(3)
  moe topk: 2 条 b128/wave 批 = 2 KiB/wave 在飞行；注释称受飞行请求数限制 ~227 vs ~372 GB/s
  indexer_norm_rope: 4 条 input b128 = 4 KiB/wave + 后发 weight（阈值 4 让 weight 继续飞行）
```

### 陷阱清单（按风险排序）

1. **`MACA_CP_ASYNC_ACTIVATED=0` 但 `_vmov_cp_async` 仍在 Builtin 路径发射，且 `cp_async_fence/wait` 为空（P0）**：mcTlass `mcTlass/include/mctlass/arch/memory_sm80.h:44-46` 关宏；`:197-198`、`:445-446`、`:463-464` 的 `_vmov_cp_async` 在假分支/无条件路径仍调用 `llvm.mxc.cp.async.global.to.shared`；`:550-574` 的 `cp_async_fence`/`cp_async_wait` 在宏 0 时无操作。任何复制 CUTLASS 的 `cp_async_fence(); cp_async_wait<kStages-2>();` 写法到 `CacheOperation::Builtin` 路径都会得到“异步发出但无人等待”的竞态。必须改用 `arrive`/`barrier`（如 `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:601-607`）。
2. **`arrive` 立即数解码错误风险（P0/P1）**：`arrive_gvmcnt(num)=64+num` 的低 6 位只容纳 0..63；`arrive_bsmcnt(num)=4096+128*num` 的 128 步进在 `num>=32` 会进位到 bit12（与使能位重叠）。`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:603` 的字面量 `64*64 + 128*10 = 5376` 按布局是 `arrive_bsmcnt(10)`（无 GVM 使能位），而不是“GVM 64 + BSM 10”（后者按 OR 公式是 5504）；需确认这是原意还是历史遗留。任何把 `arrive_gvmcnt(64)` 或 `arrive_bsmcnt(32)` 往上的值硬编码都会与另一域冲突。
3. **`ldg_b128_bsm(_predicator)` 末参 `true` 禁止编译器自动 arrive（P0）**：flashattn `flashattn/csrc/flash_attn/utils/utils.h:1544-1556` 与 mcFlashMLA `mcFlashMLA/csrc/utils/utils.h:444-452` 的注释明确；调用方若照 CUDA cp.async 的“发完就行”直觉漏掉 `barrier_gvm`/`arrive_gvmcnt`，会在数据尚未到达 smem 时被读取（或 barrier 永久等待错误计数）。反之，`ldg_b128_reg_async`（宏式）虽第 6 位也是 async=true，也不会自动 arrive；必须显式 `arrive_gvmcnt(0)`/阈值。
4. **`mcFlashMLA` xcore1500 64x32 的 `schedbound_begin()` 未闭合（P1）**：`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:297` 只有 begin，全文件无 end（grep 仅此一处）；若后端要求成对，可能编译失败、忽略 begin 或把调度块拖到函数尾。对比 flashattn 的 404/410、551/560、1222/1231 与 McFlashInfer 223/234 均成对。
5. **barrier id 2 vs 4 混用（P1）**：flashattn/mcFlashMLA 的 `sync_threads<N=2>`、`barrier<N=2>`、`barrier_gvm<M,N=2>` 默认 barrier_ex(2)；McFlashInfer 的 `sync_threads()`、`sync_threads<N,M=4>`、`cp_async_bsm_wait<N>` 固定 barrier_ex(4)；flashattn xcore1500 k32 又用 `barrier_gvm<...,4>`（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k32_xcore1500.h:333-386`）。同一 kernel 内必须一致；跨 kernel 共享代码/宏时若一边默认 2 一边默认 4，会让同一 warp 的 `barrier_ex` 等待不同硬件 barrier 编号，轻则失去同步、重则死锁。修改模板默认值时务必检查所有调用点。
6. **`barrier_bsm` 不等待 GVM（P1）**：`barrier_bsm=barrier_ex(1)` 只保证 BSM 范围的写入顺序（vLLM `vLLM-metax/csrc/libtorch_stable/quantization/gptq/hgemm_gptq.h:1078-1093` 在 `sts_a()` 后用 `barrier_bsm` 保护 smem 读），它不会消费 `arrive_gvmcnt` 的 GVM 计数。把 `barrier_bsm` 当成 `barrier_all`/`barrier_ex(0)` 来等 async 全局加载会读到未到达数据；需先 `arrive_gvmcnt(0)`/`barrier_gvm`，再视需要用 barrier_bsm 同步 smem 写。
7. **`__syncthreads()` 替代 barrier_bsm/schedbound 的性能陷阱（P1，源码报告）**：mcoplib C600 指南案例 E（store_kv_cache）记录“cp.async 双缓冲 SMEM 387 GB/s (-31%)”，原因是“`__syncthreads()` 同步开销 > 收益”（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:535-555`）；最终 kernel 569 GB/s 是寄存器预加载 scale 版本（同文件 `:492-560`）。该数字是 C600 指南中的案例，不可外推到 C500/C550；但它说明同步原语的选择（__syncthreads vs barrier_bsm/arrive）可能直接决定负优化。
8. **async 路径的飞行请求上限可能成为瓶颈（P1，源码注释）**：mcoplib `mcoplib/kernel/moe_softmax_topk.cuh:2165-2185` 注释：baseline 每线程仅 32 B（两条 float4）后接 32-shuffle 串行链，纯读探测 ~227 GB/s；同 [T,128] 连续读 ~372 GB/s；迭代 5 改为每 16-lane 子组批量多行先发全部 float4 提高 MLP，且逐 bit 与 baseline 一致。即“async load 不一定更快”，当每线程飞行字节太少或用 `arrive_gvmcnt(0)` 过早排空时，异步路径可能明显低于连续读。
9. **`FENCE__ = asm volatile(";")` 是空操作（P2）**：`mcoplib/kernel/utils.cuh:146`、`vLLM-metax/csrc/libtorch_stable/quantization/gptq/Hgemm_common.cuh:84` 把它定义成空汇编，仅能阻止编译器重排，不提供 `__threadfence*` 级内存顺序；跨 warp/跨 block 的 GVM 可见性必须靠 arrive/barrier 与正确的作用域（barrier_ex 0/1/2/4）。
10. **xcore1000 不启用 `MACA_ARCH_LDS_TRANS_ENABLED`（P2）**：`flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:43-45` 只在 `__MACA_ARCH__ == 1500 || 1600` 定义 LDS_TRANS；xcore1000 kernel 中依赖转置 LDS 的模板分支与 xcore1500 不同，性能模型/指令数不可直接套用。
11. **`cp_async_bsm_wait<N>` 在 McFlashInfer 同时含 barrier_ex(4)，而 flashattn 的 `cp_async_wait<M>` 只 arrive 不含 barrier（P2）**：flashattn `flashattn/csrc/flash_attn/utils/utils.h:550-553` 的 `cp_async_wait` 仅 `arrive_gvmcnt(M)`，调用后若需 smem 可见性/线程同步，必须另调 `sync_threads()` 或改用 `barrier_gvm<M>()`（`flashattn/csrc/flash_attn/utils/utils.h:568-572`）；McFlashInfer `cp_async_bsm_wait<N>`（`McFlashInfer/include/flashinfer/utils.cuh:417-421`）已含 `barrier_ex(4)`，重复再调 `sync_threads()` 会多一次 barrier（如 `McFlashInfer/include/flashinfer/attention/prefill_kernels_xcore1500.cuh:211` 后另有 `sync_threads()` 在 :232/:243，形成额外同步与性能损耗，是否必要需看数据依赖）。
12. **NVIDIA-only 路径不可在 MACA 上套用（P1）**：vLLM `vLLM-metax/csrc/libtorch_stable/kimi_k3/attn_res_kernel.cu:1-140` 是 SM100 的 TMA + mbarrier + TMEM + `elect.sync` + `tcgen05` 路径，不是 MACA 机制；McFlashInfer `McFlashInfer/include/flashinfer/cp_async.cuh:68-136` 的 PTX cp.async 在 `FLASHINFER_CP_ASYNC_ENABLED` 未定义时退化为同步 `uint4` 赋值；CUTE `flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:39-45` 的 SM80 cp.async 被 `&& 0` 关闭。迁移时应以 `__builtin_mxc_*` 宏与 arrive/barrier 协议为目标，而不是把 SM80/SM90/SM100 模板当作等价。

### Trick 五问速查

| Trick | ① 省哪种硬件资源 | ② 付什么代价 | ③ 数学性质与精度/确定性 | ④ 负优化场景 | ⑤ 层级 |
|---|---|---|---|---|---|
| `arrive_gvmcnt(M)` + `barrier_ex(N)`（`barrier_gvm<M,N>`）做 GVM→寄存器/BSM 计数同步（`mcoplib/kernel/utils.cuh:146-153`、`flashattn/csrc/flash_attn/utils/utils.h:568-572`） | 用单条 `mxc_arrive` 精确设定“至多 M 个未完成请求”，在等待期间保留后续请求飞行；比等待全部（M=0）更能重叠 | 需要手工维护阈值；不同请求（input/weight/V/K）必须配对同一计数器；`arrive_gvmcnt(0)` 会排空全部 | 只改调度/同步，不改数值；GVM 完成顺序不保证但 barrier 保证可见性；阈值错误会造成竞态/死锁 | 请求太少时（如每线程 2 条）早等与晚等差别小；阈值 M 设得过大可能让消费端在数据未达时读取；每轮重复 barrier 有固定开销 | 线程/warp/CTA |
| `__builtin_mxc_ldg_b128_bsm*`（GVM→BSM 直接搬，不经寄存器）+ `ldg_b128_bsm(_predicator)` 末参 true（`flashattn/csrc/flash_attn/utils/utils.h:1520-1562`、`mcFlashMLA/csrc/utils/utils.h:417-456`） | 省去 GVM→寄存器→STS 两跳与寄存器占用；128b/lane → 32-lane 组 512 B、64-lane wave 1 KiB/指令；谓词版可零填充 OOB | 不自动 arrive；对谓词/边界与 smem 布局有要求；必须紧跟 `barrier_gvm` 或 `arrive_gvmcnt`；`copy_global_to_share` 同样末参 true | 纯数据搬移；谓词 false 时填充/跳过由 `mxc_ldg_b128_bsm_predicator` 与 fill 语义决定（fill 零/NaN OOB 由调用点 choose）；不涉及浮点运算 | 若选择器把 `ldg_b128_bsm` 当自动 arrive 用会错；谓词过细导致发散；smem 写冲突需 swizzle | 线程/warp |
| 寄存器多缓冲（mcTlass 4 组 `v4i` A/B + `arrive(64+3)` + `__builtin_mxc_barrier()`）（`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:3741-3782`） | 用寄存器暂存 GVM 异步 128b load 结果，避免每轮等 GVM 完成才发下一轮；4 组缓冲让加载与 MMA 交错、提升 MLP | 4 组 `v4i` 寄存器数组显著占寄存器（每组 `AsyncCopyIterationsPerStage * kAccessesPerVector` 个 v4i，A/B 各 4 组）；需手工 `arrive_gvmcnt(3)` 与 `__builtin_mxc_barrier()` 配对，且预发 2 组后阈值 3 的语义依赖模板大小 | 纯搬运+MMA 顺序变化；MMA 浮点累加顺序由 k 迭代顺序决定，不因预取而改变（预取只改 load 时序，不改计算顺序） | 寄存器压力过大时 spill 到局部内存（参考 C600 指南 2x/4x 展开 -98%）；`AsyncCopyIterationsPerStage` 大时单线程寄存器爆炸；小 K 时预发开销不摊销 | 寄存器/warp |
| `schedbound_begin/end` 包住预取或 LDS 复制（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:404-410`、`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h:914-919`、`McFlashInfer/include/flashinfer/attention/mla_utils_64b.cuh:223-234`） | 阻止编译器把区间内 `copy_b128_bsm_async`/LDS 复制重排到依赖链别处，把预取与 softmax/mask 放进同一调度块以重叠延迟 | 区间必须成对且范围精确：过大把有依赖的指令也圈进去会阻止合法优化，过小则失去保护；未闭合实例（mcFlashMLA L297）有编译/语义风险 | 纯编译器调度边界，无浮点语义/精度变化；不改变内存一致性模型（仍靠 arrive/barrier） | 区间内含屏障/分支多时收益小；不同架构的调度器对区间解释不同（xcore1000 vs xcore1500 差异）；未证实的“加 schedbound 更快”不可盲加 | 编译器调度/指令 |
| `barrier_bsm`（barrier_ex(1)）替代 `__syncthreads()` 做 smem 同步（`vLLM-metax/csrc/libtorch_stable/quantization/gptq/hgemm_gptq.h:1078-1093`、`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:272-295`） | 只同步共享内存依赖，延迟低于全局 `__syncthreads`（C500 指南 Technique 6 声称） | 不覆盖 GVM 计数；需正确 barrier id/作用域；对全局内存可见性无效 | 只影响同步范围，不影响数值；但误用会让 GVM async 结果未到达即被消费 | 若代码同时有 GVM async 依赖，仅用 barrier_bsm 不够；C600 指南案例 E 的 cp.async 双缓冲 -31% 说明同步策略需实测 | 共享内存/CTA |
| async vs noasync 加载选择（mcoplib `mcoplib/kernel/moe_softmax_topk.cuh:1770-1800`、`:2165-2185`；`mcoplib/op/indexer_norm_rope.cu:95-160`） | async 批量预取提高 MLP；noasync（`ldg_b*_reg_noasync`）适合小/一次性访问，不含 gvm 计数与 arrive 成本 | async 需配套 arrive/barrier、寄存器暂存与阈值管理；每线程飞行字节少时收益不足 | 两者数值相同（源码注释称 row-batched 迭代 5 与 baseline 逐 bit 一致）；执行顺序不同，跨浮点归约的确定性不变 | 每线程仅 2 条 float4 后接长串行链时 async 路径纯读 ~227 vs ~372 GB/s（源码注释）；`arrive_gvmcnt(0)` 每批排空会限制 MLP；noasync 则无重叠 | 线程/warp/存储系统 |

## 源码证据（固定 HEAD）

| 仓库 | 40-char HEAD | 快照 |
|---|---|---|
| `mcTlass` | `3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d` | `maca-deepdive-mctlass-3d125cdd` |
| `flashattn` | `8f279843ce18cb5c1c9e695267e28060d0b6273c` | `maca-deepdive-flashattn-8f279843` |
| `mcFlashMLA` | `82c9f1bbda344cef2d17c67e3f4de14b235e4959` | `maca-deepdive-mcflashmla-82c9f1bb` |
| `McFlashInfer` | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `maca-deepdive-mcflashinfer-4d23f89f` |
| `mcoplib` | `39511c53f37e309128284b5fd0097cbe3ee721de` | `maca-deepdive-mcoplib-39511c53` |
| `vLLM-metax` | `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `maca-deepdive-vllm-metax-2b99eff7` |
| `sglang` | `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `maca-deepdive-sglang-1c1ca8ba` |

### 关键行段索引

- **宏与编码**：`mcoplib/kernel/utils.cuh:136-214`；`mcoplib/op/sglang/include/mma_common.cuh:89-145`；`vLLM-metax/csrc/libtorch_stable/quantization/gptq/Hgemm_common.cuh:19-96`；`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:272-335`；`mcoplib/Skills/optimized-cuda-kernels/references/c500-gemm-dequant-fused-techniques.md:954-973`。
- **mcTlass**：`mcTlass/include/mctlass/arch/memory_sm80.h:44-53`；`mcTlass/include/mctlass/arch/memory_sm80.h:180-205`；`mcTlass/include/mctlass/arch/memory_sm80.h:440-470`；`mcTlass/include/mctlass/arch/memory_sm80.h:550-575`；`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:595-655`；`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:3550-3625`；`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:3735-3785`。
- **FlashAttention**：`flashattn/csrc/flash_attn/utils/utils.h:545-575`；`flashattn/csrc/flash_attn/utils/utils.h:860-920`；`flashattn/csrc/flash_attn/utils/utils.h:1520-1565`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:200-250`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:395-440`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h:905-1055`；`flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:39-45`；`flashattn/csrc/mctlass/include/cute/algorithm/copy.hpp:451-464`。
- **mcFlashMLA / McFlashInfer**：`mcFlashMLA/csrc/utils/utils.h:255-281`；`mcFlashMLA/csrc/utils/utils.h:417-456`；`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:250-320`；`mcFlashMLA/csrc/mctlass/include/cute/algorithm/copy.hpp:451-462`；`McFlashInfer/include/flashinfer/utils.cuh:405-421`；`McFlashInfer/include/flashinfer/cp_async.cuh:43-136`；`McFlashInfer/include/flashinfer/attention/mla_utils_64b.cuh:223-234`；`McFlashInfer/include/flashinfer/attention/prefill_kernels_xcore1500.cuh:130-250`。
- **mcoplib / vLLM / sglang**：`mcoplib/kernel/moe_softmax_topk.cuh:1770-1800`；`mcoplib/kernel/moe_softmax_topk.cuh:2165-2185`；`mcoplib/op/indexer_norm_rope.cu:95-160`；`mcoplib/kernel/gptq_marlin.cuh:60-135`；`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:535-555`；`vLLM-metax/csrc/libtorch_stable/quantization/gptq/hgemm_gptq.h:733-750`；`vLLM-metax/csrc/libtorch_stable/quantization/gptq/hgemm_gptq.h:1068-1100`；`vLLM-metax/csrc/libtorch_stable/kimi_k3/attn_res_kernel.cu:1-140`；`sglang/python/sglang/srt/layers/quantization/humming/humming_maca_copy.cuh:1-49`。

## 未决问题与验证边界

- **未编译、未上机**：所有 arrive 立即数解码、barrier_ex id、schedbound 效果均为源码/宏定义推导；未在 C500/C550/C600-U 上跑任何 microbenchmark，也未确认 cucc 对 `__builtin_mxc_schedbound_begin/end` 未闭合（mcFlashMLA L297）是报错、忽略还是隐式延伸到函数尾。
- **`__builtin_mxc_arrive` 的真实位域**：本卡的布局（bits0..5 GVM、bit6 GVM 使能、bits7..11 BSM、bit12 BSM 使能）由 `64+num`、`4096+128*num`、`4096|128*bsm|64|gvm` 三个宏反推；源码没有显式位域文档。需用编译器/SDK 头或反汇编验证 `64*64+128*10` 在硬件上的确切计数（BSM=10 vs 其它解释），以及阈值超范围（GVM≥64、BSM≥32）是报错还是截断。
- **`barrier_ex` id 语义**：`barrier_ex(0/1/2)` 在 mcoplib 注释中对应 all/bsm/inst，但 `barrier_ex(4)` 在 McFlashInfer 与 flashattn k32 中被当作普通 CTA barrier 使用；id 0..15 的硬件映射与未初始化 id 的行为需查 SDK 文档/实测。
- **mcTlass `_vmov_cp_async` 的硬件行为**：`llvm.mxc.cp.async.global.to.shared` 的完成是否由同一 `arrive(64+num)`/`barrier_ex` 计数覆盖，还是需要额外 fence，源码未说明；`Builtin` 路径与 `ldg_b128_bsm*` 路径在同一 kernel 混用时的计数关系未验证。
- **227 vs 372 GB/s 注释的分母**：`mcoplib/kernel/moe_softmax_topk.cuh:2165-2185` 只写 “pure-read probe ~227 GB/s ... contiguous read ~372”，未说明 GPU 型号、测量方法、输入大小与是否含 L2 命中；本卡仅作为源码作者记录引用，不作为 C500/C550 实测值。
- **C600 指南案例 E 的平台**：`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:492-560` 的 store_kv_cache（~10→569 GB/s，cp.async 双缓冲 387 GB/s -31%）是 C600 指南文本；不能外推到 C500/C550，也不代表所有 `barrier_bsm`/`__syncthreads` 选择结论。
- **关联卡片**：[cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)、[c500](../../../metax/hardware/guides/c500.md)、[maca-async-copy-predicator-and-template-stubs](maca-async-copy-predicator-and-template-stubs.md)、[async-copy-maca](async-copy-maca.md)、[double-buffering](double-buffering.md)、[mcpytorch-maca-native-elementwise-reduction-and-sorting](mcpytorch-maca-native-elementwise-reduction-and-sorting.md)、[sglang-maca-jit-kernels-hicache-and-humming-quant](../../../inference/sglang/guides/sglang-maca-jit-kernels-hicache-and-humming-quant.md)、[vllm-metax-csrc-quantization-and-kv-cache-kernels](../../../inference/vllm/guides/vllm-metax-csrc-quantization-and-kv-cache-kernels.md)。
