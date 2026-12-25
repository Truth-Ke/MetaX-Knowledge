---
type: Optimization
title: 'MACA Gather/Scatter 与重排：Paged KV、HiCache Relayout、MoE Permute 与 DeepEP 参考架构'
description: 跨 vLLM-metax/sglang/mcPytorch/mcoplib/McFlashInfer/mcFlashMLA/flashattn/DeepEP 的 gather/scatter 类合并：slot_mapping 双射与 block_table 间接寻址、paged KV 写入（reshape_and_cache/concat_and_cache_mla/ds_mla 656B 与 96 线程半波）、McFlashInfer/McFlashMLA/flashattn 的页表预计算与 offset 数组、sglang HiCache relayout/hicache 16B 向量重排（relayout.cuh 133 行内）、MoE token permute/unpermute 逆置换免 atomic、moe_init_routing_v4 的 C600-U 设备名门控与 128B 对齐 scatter 写回、DivModFast/Barrett 快除边界、以及 DeepEP@3885404f 的 normal vs low-latency dispatch/combine/hook overlap（明确标注为上游 NVIDIA Hopper 参考架构、0 个 __MACA__ 命中、尚未移植 MACA）；含 SMEM/寄存器方程、单轮时序、Trick 五问与固定 HEAD 证据；status draft，无上机复测。
tags:
- task.optimization
- task.design
- task.validation
- topic.memory
- topic.data_movement
- topic.parallelism
- topic.operators
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: vllm-cache
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L266-L636
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-cache-flash
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cache_kernels.cu#L782-L1040
  locator: csrc/libtorch_stable/cache_kernels.cu
  role: implementation
- key: vllm-permute-inl
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.inl#L1-L166
  locator: csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.inl
  role: implementation
- key: vllm-permute-cu
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu#L68-L137
  locator: csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu
  role: implementation
- key: vllm-awq-divmod
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu#L33-L57
  locator: csrc/libtorch_stable/quantization/awq/gemm_kernels.cu
  role: implementation
- key: sglang-relayout
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh#L7-L133
  locator: python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh
  role: implementation
- key: sglang-hicache
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh#L20-L100
  locator: python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh
  role: implementation
- key: sglang-hicache-transfer
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh#L186-L430
  locator: python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh
  role: implementation
- key: sglang-staged
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh#L64-L330
  locator: python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh
  role: implementation
- key: sglang-math
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/include/sgl_kernel/math.cuh#L133-L178
  locator: python/sglang/kernels/jit/include/sgl_kernel/math.cuh
  role: header
- key: sglang-moe-permute
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/moe/moe_permute_prepare.cu#L37-L83
  locator: python/sglang/kernels/jit/csrc/moe/moe_permute_prepare.cu
  role: implementation
- key: mcpytorch-index
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/IndexKernelMaca.cuh#L4-L140
  locator: aten/src/ATen/native/cuda/maca_kernels/IndexKernelMaca.cuh
  role: implementation
- key: mcpytorch-scattergather
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh#L5-L327
  locator: aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh
  role: implementation
- key: mcpytorch-loops
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h#L20-L108
  locator: aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h
  role: header
- key: mcoplib-routing
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L227-L296
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: mcoplib-routing-gate
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L155-L162
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: mcoplib-routing-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L1850-L2000
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: mcoplib-routing-scatter
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L1360-L1515
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: mcoplib-moe-scatter
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_scatter_dynamic_quant.cu#L15-L31
  locator: op/moe_scatter_dynamic_quant.cu
  role: implementation
- key: mcoplib-guide-c600
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L492-L608
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: mcfi-page
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/page.cuh#L38-L210
  locator: include/flashinfer/page.cuh
  role: header
- key: mcfi-prefill
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill_kernels_xcore1500.cuh#L410-L456
  locator: include/flashinfer/attention/prefill_kernels_xcore1500.cuh
  role: implementation
- key: mcfi-prefill-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill_utils.cuh#L600-L660
  locator: include/flashinfer/attention/prefill_utils.cuh
  role: implementation
- key: mcfi-mla-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_utils_64b.cuh#L15-L100
  locator: include/flashinfer/attention/mla_utils_64b.cuh
  role: header
- key: mcfi-decode
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/decode.cuh#L460-L535
  locator: include/flashinfer/attention/decode.cuh
  role: implementation
- key: mcfi-decode-mla
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/decode.cuh#L930-L1000
  locator: include/flashinfer/attention/decode.cuh
  role: implementation
- key: mcflashmla-xc1000
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h#L379-L401
  locator: csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h
  role: implementation
- key: mcflashmla-xc1500
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h#L150-L315
  locator: csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h
  role: implementation
- key: mcflashmla-utils
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/utils/utils.h#L519-L537
  locator: csrc/utils/utils.h
  role: supporting
- key: flashattn-block-info
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/utils/block_info.h#L12-L48
  locator: csrc/flash_attn/utils/block_info.h
  role: header
- key: flashattn-utils
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/utils/utils.h#L2058-L2382
  locator: csrc/flash_attn/utils/utils.h
  role: supporting
- key: flashattn-split
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_split_kernel.h#L700-L755
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_split_kernel.h
  role: implementation
- key: deepep-setup
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/setup.py#L8-L30
  locator: setup.py
  role: supporting
- key: deepep-configs
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/configs.cuh#L3-L50
  locator: csrc/kernels/configs.cuh
  role: header
- key: deepep-config
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/config.hpp#L16-L175
  locator: csrc/config.hpp
  role: header
- key: deepep-launch
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/launch.cuh#L5-L58
  locator: csrc/kernels/launch.cuh
  role: header
- key: deepep-intranode
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/intranode.cu#L13-L445
  locator: csrc/kernels/intranode.cu
  role: implementation
- key: deepep-intranode-combine
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/intranode.cu#L518-L759
  locator: csrc/kernels/intranode.cu
  role: implementation
- key: deepep-internode
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/internode.cu#L138-L500
  locator: csrc/kernels/internode.cu
  role: implementation
- key: deepep-ll
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/internode_ll.cu#L39-L492
  locator: csrc/kernels/internode_ll.cu
  role: implementation
- key: deepep-ll-launch
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/internode_ll.cu#L298-L530
  locator: csrc/kernels/internode_ll.cu
  role: implementation
- key: deepep-cpp
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/deep_ep.cpp#L1015-L1170
  locator: csrc/deep_ep.cpp
  role: implementation
- key: deepep-buffer
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/deep_ep/buffer.py#L30-L107
  locator: deep_ep/buffer.py
  role: implementation
- key: deepep-buffer-ll
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/deep_ep/buffer.py#L450-L535
  locator: deep_ep/buffer.py
  role: implementation
- key: deepep-readme
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/README.md#L3-L282
  locator: README.md
  role: supporting
- key: deepep-utils
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/deep_ep/utils.py#L1-L60
  locator: deep_ep/utils.py
  role: supporting
- key: deepep-tests
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/tests/test_low_latency.py#L35-L145
  locator: tests/test_low_latency.py
  role: supporting
aliases:
- maca-gather-scatter-paged-kv-moe-ep
- paged KV cache
- reshape_and_cache
- concat_and_cache_mla
- HiCache relayout
- MoE permute unpermute
- moe_init_routing_v4
- DivModFast
- DeepEP reference
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: paged-kv-indirection-and-layouts
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - vllm-cache
  - vllm-cache-flash
  - mcfi-page
  - mcfi-prefill
  - mcfi-prefill-utils
  - mcfi-mla-utils
  - mcfi-decode
  - mcfi-decode-mla
  - mcflashmla-xc1000
  - mcflashmla-xc1500
  - mcflashmla-utils
  - flashattn-block-info
  - flashattn-utils
  - flashattn-split
  note: slot_mapping[token]→(block=slot/block_size, offset=slot%block_size) 是双射（负 slot 跳过）；vLLM reshape_and_cache 写 K [block,head,head_size/x,block_size,x] 与 V 标准/交错两布局，concat_and_cache_mla 写 512+64 连续条目，ds_mla 用 96 线程（3 逻辑 warp，wave64 上 1.5 物理 wave）写 656B（512 fp8+16B scale+128B RoPE）；McFlashInfer paged_kv_t 用 indptr+last_page_len 求长度，protective_get_kv_offset 对越界返回 0，prefill 预计算 thr_local_k/v_offset，decode 用 kv_offset_smem + load_128b_bsm_pred，MLA decode 用 prefetch_kv_indices_64b+block_size.divmod；mcFlashMLA/flashattn 用 block_table 间接寻址与 copy_page/ctz 预计算 page_idx/page_offset；flashattn split 按 page_block_size==1/page_block_size%256/256%等分支分派。
- id: relayout-and-hicache-vector-paths
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - sglang-relayout
  - sglang-hicache
  - sglang-hicache-transfer
  - sglang-staged
  - mcoplib-guide-c600
  - vllm-cache
  note: sglang relayout.cuh 以 16B uint4 向量线性遍历 num_pages*page_size*num_layers*kVecPerItem，逐级 / % 解 page/token/layer/vec；hicache_page_unified_relayout_kernel 按目标序 (page,group,layer,kv,token,head,dim) 一次写 staging；MACA 分支 SGL_HICACHE_USE_PORTABLE_MEMORY_OPS=1 使 load_nc/store_nc 退化为普通向量读写；hicache transfer 无 shuffle/barrier/smem，kCopyGroupThreads=32、`pick_group_bytes` 在主路径只保留 128B 档；mcoplib C600-U case G/H：无转置 0 SMEM 可达 940 GB/s，d↔slot 转置用 SMEM 片上转置约 647 GB/s，slot_mapping 元数据载 SMEM 复用。
- id: moe-permute-routing-and-c600-gates
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - vllm-permute-inl
  - vllm-permute-cu
  - mcoplib-routing
  - mcoplib-routing-gate
  - mcoplib-routing-dispatch
  - mcoplib-routing-scatter
  - mcoplib-moe-scatter
  - mcpytorch-index
  - mcpytorch-scattergather
  note: vLLM expandInputRowsKernel 每 block 一行（256 线程、16B/线程 cutlass::Array），thread0 写 src2dst 逆置换；finalizeMoeRoutingKernel 每 block 一个原 token 对 k 路 FP32 加权求和（0 atomic）；mcoplib moe_init_routing_v4 按 mode 选 group_size/emax 量化，use_inverse_sort 与 direct_mx4/mx8/fp8 scatter 均要求 __MACA__ 下 warpSize==64 且设备名 "MetaX C600-U" 才启用；scatter_data_tokens2 每 block 2 wave（128 线程）各占一个 token，按 128B 对齐行用 uint4+__stcs 写回；mcPytorch IndexKernelMaca 用 64-bit 逐维 / %，ScatterGatherKernel_maca 按 getVectorizedAlignment 与波数降 vec。
- id: deepep-upstream-reference-only
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - deepep-setup
  - deepep-configs
  - deepep-config
  - deepep-launch
  - deepep-intranode
  - deepep-intranode-combine
  - deepep-internode
  - deepep-ll
  - deepep-ll-launch
  - deepep-cpp
  - deepep-buffer
  - deepep-buffer-ll
  - deepep-readme
  - deepep-utils
  - deepep-tests
  note: 'DeepEP@3885404ffb31a3d9cbd238aa1a366408881bb069 明确为上游 NVIDIA Hopper 参考架构，setup.py 强制 TORCH_CUDA_ARCH_LIST=9.0、依赖 NVSHMEM 与 -rdc=true，全仓 0 个 __MACA__/__MACA_ARCH__ 命中，尚未移植 MACA；normal 模式 num_sms 偶数（默认 20）、even/odd SM 双工通道、block=num_ranks*32、ring release/acquire 与 notify prefix/FIFO；internode 用 NUM_MAX_NVL_PEERS=8 + rdma_rank/nvl_rank + SourceMeta + 三层角色；low-latency 纯 RDMA（DISABLE_P2P=1）、3×10 warps=960 线程、grid=ceil(E/3)、hidden∈{2560,5120,7168}、topk≤9、隐式 FP8 128 元素 scale、combine 内 cg::this_grid().sync() + FP32 加权；hook 仅把 SEND/RECV 拆成两次 kernel，均在 current stream，不是零 SM 占用。'
- id: paged-kv-timeline-and-deepep-overlap
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - vllm-cache
  - mcfi-decode
  - mcfi-decode-mla
  - mcfi-mla-utils
  - mcflashmla-xc1000
  - mcflashmla-xc1500
  - flashattn-utils
  - sglang-relayout
  - sglang-hicache-transfer
  - deepep-config
  - deepep-ll
  - deepep-ll-launch
  - deepep-cpp
  - deepep-tests
  note: vLLM ds_mla 每 token 656B（NoPE 512B + scale 16B + RoPE 128B），96 线程 block 在 wave64 上占 2 物理 wave 且第二 wave 50% 利用率；McFlashInfer merge states SMEM=4*bdy*head_dim*sizeof+128*4B，persistent grid=num_sms*blocks_per_sm；DeepEP low-latency 960 线程=30 waves、launch_bounds(960,1) 推出 mtreg≤68（每 PEU 2048/30），cooperative grid=ceil(E/3)≤104（C500 104 AP）⇒ E≤312，LowLatencyLayout 示例 128×7168×288×8ranks≈2.116GB；hook 时序 SEND→GEMM→RECV 同流串行但 RDMA 飞行在 GEMM 后台。
- id: divmodfast-and-vector-width-tradeoffs
  kind: code
  section: Trick 五问速记
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - vllm-awq-divmod
  - sglang-math
  - mcpytorch-index
  - mcpytorch-scattergather
  - mcpytorch-loops
  - sglang-relayout
  - sglang-moe-permute
  - vllm-permute-inl
  note: vLLM DivModFast 预计算 l_/m_，device div=((__umulhi(m,idx))+idx)>>l_、mod=idx-d_*div；sglang fast_mod_div_u32_t 用 m_magic=((1<<p)+d-1)/d、shift=p-32，注释仅保证 divisor<2^31；mcPytorch IndexKernelMaca 仍用 64-bit / %，sglang relayout.cuh 每 16B 做多次 / %；ScatterGather dim2 scatter 在 (load_num/vec)*size1 < max_wave 时降 vec 换 grid；vLLM expand 的 source_row=expanded_source_row/k 未用 fastdiv。
gaps:
- 所有 gather/scatter/relayout/DeepEP 机制均无 C500/C550/C600-U 实机复测；mcoplib C600-U 指南的 940/647 GB/s 等数字未在固定 HEAD 重跑。
- DeepEP@3885404f 是上游 NVIDIA Hopper 参考架构（0 个 __MACA__ 命中，尚未移植 MACA）；其 NVSHMEM/IBGDA 在 MACA 无等价物，所有 C500 约束算式仅为移植可行性分析，不能当作现有实现或实测。
- McFlashInfer/flashattn/mcFlashMLA 的 block_table 间接寻址收益与 page_block_size 档位、sglang relayout 的 16B 向量多级 / % 占比均未实测；MACA 无 L1 no-allocate hint 时的 L2 污染影响未知。
- moe_init_routing_v4 的 C600-U 设备名门控 + warpSize==64 在非 C600-U 芯片上全部退回通用路径；xcore1610 或改名设备的门控行为未验证。
- vLLM concat_and_cache_ds_mla 的 96 线程半波、VLLM_SHFL_XOR_SYNC_WIDTH(width=16) 在 MACA cu-bridge 的语义、ds_mla 与 f16tof8/f32tof8 的逐位一致性需实测。
- DivModFast/fast_mod_div_u32_t 仅对 32-bit 范围精确；64-bit slot_idx 误用会静默错值，需审计调用点。
---
# MACA Gather/Scatter 与重排：Paged KV、HiCache Relayout、MoE Permute 与 DeepEP 参考架构

## 核心结论与范围

本卡合并 `vLLM-metax@2b99eff7`、`sglang@1c1ca8ba`、`mcPytorch@eda08b2f`、`mcoplib@39511c53`、`McFlashInfer@4d23f89f`、`mcFlashMLA@82c9f1bb`、`flashattn@8f279843` 与 `DeepEP@3885404f` 的 gather/scatter 类证据：paged KV 的间接寻址与写入/重排、HiCache 的 4D 索引重排、MoE token permute/unpermute 与路由散射、整数快除（DivModFast 类），以及 DeepEP 的通信与 overlap 结构。基础硬件与寄存器口径沿用 [c500](../../../metax/hardware/guides/c500.md)、[c500-vector-unit](../../../metax/hardware/guides/c500-vector-unit.md)、[memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)；跨芯片宏/陷阱见 [cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)；scan 与线性注意力见 [maca-scan-prefix-and-linear-attention-pipelines](maca-scan-prefix-and-linear-attention-pipelines.md)。

> **DeepEP 边界声明（强制）**：本卡引用的 `DeepEP@3885404ffb31a3d9cbd238aa1a366408881bb069` 是**上游 NVIDIA Hopper 参考架构，全仓 0 个 `__MACA__`/`__MACA_ARCH__` 命中，尚未移植 MACA（not yet MACA-ported）**。`setup.py` 强制 `TORCH_CUDA_ARCH_LIST='9.0'`、要求 NVSHMEM 与 `-rdc=true`（`DeepEP/setup.py:8-30`）；其 normal/low-latency/hook 机制在本卡只作结构与约束参考，不是 MACA 现有实现或实测结果。

- **Paged KV 的核心是双射 + 间接表**：`slot_mapping[token] → (block=slot/block_size, offset=slot%block_size)` 是双射（负 slot 为 padding 跳过）；读侧通过 `block_table[virtual_page_idx]` 间接寻址。写入是 scatter（token→cache 槽），读取是 gather（block table→连续 token）。vLLM `reshape_and_cache` 写 K `[block, head, head_size/x, block_size, x]` 与 V 标准或交错布局（`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:266-335`）；`concat_and_cache_mla` 把 `kv_lora_rank + pe_dim` 写入连续条目（`:424-472`）；`concat_and_cache_ds_mla` 写 656B FP8 条目并用 96 线程（3 逻辑 warp，在 wave64 上占 2 物理 wave、第二 wave 仅 50% 活跃）（`:530-636`）。
- **McFlashInfer 的页表元数据最完整**：`paged_kv_t` 用 `indptr[batch+1]-indptr[batch]` 与 `last_page_len` 计算长度，`protective_get_kv_offset` 对越界页返回 0；prefill 预计算每线程 `thr_local_k/v_offset`，decode 预载 `kv_offset_smem`，MLA decode 用 `block_size.divmod` + `pred_load` 预取页表（`McFlashInfer/include/flashinfer/page.cuh:38-210`；`prefill_kernels_xcore1500.cuh:410-456`；`attention/mla_utils_64b.cuh:15-100`；`attention/decode.cuh:460-535,930-1000`）。
- **mcFlashMLA 与 flashattn 的页表策略分两档**：先在 prologue 用 `copy_page` 预计算 `page_idx[]/page_offset[]`，循环内用 `__builtin_ctz(page_block_size)` 位移分解而非除法；mcFlashMLA xcore1000 则在循环内用 `/ page_block_size` 实时计算（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:379-401`；xcore1500 用 `copy_page` 与 `copy_b128_page_bsm_async`，`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:150-315`；`flashattn/csrc/flash_attn/utils/utils.h:2058-2076,2358-2382`）。
- **重排是 16B 向量的多维双射**：sglang `relayout.cuh` 以 `uint4` 线性遍历 `num_pages×page_size×num_layers×kVecPerItem`，逐级 `/` `%` 还原 `(page, token, layer, vec)`；`hicache_page_unified_relayout_kernel` 按目标序 `(page, group, layer, kv, token, head, dim)` 一次写 staging（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh:7-133`）。MACA 分支下 `load_nc/store_nc` 退化为普通向量读写（`kvcacheio/hicache.cuh:20-100`）。
- **MoE permute/unpermute 靠逆置换免 atomic**：`expandInputRowsKernel` 每 block 一行、thread0 写 `src2dst`，`finalizeMoeRoutingKernel` 每 block 负责一个原 token 的 k 路 FP32 加权和（`vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.inl:1-166`）。`moe_init_routing_v4` 在 C600-U 上按设备名 + `warpSize==64` 启用 inverse sort / 2-row scatter / MX subgroup / direct FP8 scatter（`mcoplib/op/moe_init_routing_v4.cu:155-162,1850-2000`）。
- **DeepEP 是参考架构而非 MACA 实现**：normal 模式 intranode 用 even/odd SM 双工通道（`num_sms` 偶数、默认 20、`num_channels=num_sms/2`）、block=`num_ranks*32`、ring buffer 的 release/acquire 指针与 notify kernel 前缀矩阵；internode 用 `NUM_MAX_NVL_PEERS=8`、`rdma_rank=rank/8`、`nvl_rank=rank%8`、8B `SourceMeta` 与 RDMA sender/NVL forwarder/NVL receiver 三层角色（`DeepEP/csrc/kernels/intranode.cu:13-445,518-759`；`internode.cu:138-500`）。low-latency 为纯 RDMA（`NVSHMEM_DISABLE_P2P=1`）、3×10 warps=960 线程、grid=`ceil(E/3)`、hidden∈{2560,5120,7168}、topk≤9、dispatch 隐式 FP8（每 128 元素 scale）、combine 内 `cg::this_grid().sync()` 后 FP32 加权归约（`DeepEP/csrc/kernels/internode_ll.cu:39-530`；`config.hpp:108-175`）。

## 数学结构与 Shape-Regime 切换表

### 代数结构与不变量

1. **slot 映射双射**：`slot = block*block_size + offset`，`offset∈[0,block_size)`；`slot<0` 表示 padding 跳过；block_table 把逻辑页号 `virtual_page_idx=row_offset/page_block_size` 映射到物理页 `block_table[virtual_page_idx]`。两者都是双射/单射查表，不涉及算术近似（`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:266-335`；`flashattn/csrc/flash_attn/utils/utils.h:2058-2076`）。
2. **页表间接寻址的分解**：`resolve_thread_kv_page_slice_offset = block_table[virtual_page_idx]*page_stride + page_offset*row_stride + col_offset`；预取版直接传 `(page_idx, page_offset)` 省一次 `block_table` 读（`flashattn/csrc/flash_attn/utils/utils.h:2058-2076`；`mcFlashMLA/csrc/utils/utils.h:519-537`）。
3. **重排是线性索引的双射**：`linear_vec_id = (((page_id*page_size + token_in_page)*num_layers + layer_id)*kVecPerItem + vec_id)`，逆分解用连续 `/` `%`（`sglang/python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh:30-47`）；`hicache_page_unified_relayout_kernel` 把目标布局线性化为 `(page, group, layer, kv, token, head, dim)`（MLA 省略 group/kv/head），按 `kGroupVecs=kGroupBytes/16` 分解（`:101-133`）。
4. **MoE 置换的逆映射**：expanded 行 `dst = source_row*k + slot`；`expandInputRowsKernel` 写 `src2dst[expanded_source_row]=expanded_dest_row`，`finalizeMoeRoutingKernel` 对 `original_row` 的 `k` 个 `k_idx` 取 `expanded_source_row_to_expanded_dest_row[original_row*k+k_idx]` 做 k 路累加。逆置换使 unpermute 每 block 独立，无需 atomic（`vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.inl:1-51,92-148`）。
5. **路由散射的映射**：`moe_init_routing_v4` 的 `inverse` 数组把 `(token, topk_slot)` 映射到排序后的目标行；`scatter_data_tokens2` 对每个 token 的 `topk` 目标行逐个写，目标 rank 唯一（包括同一 token 内重复 expert id 的 slot 不同），故无写冲突（`mcoplib/op/moe_init_routing_v4.cu:1458-1515`）。`moe_scatter_dynamic_quant` 的 `stable_scatter_offset` 用 `BlockScan` 保序写 `scatter_tokens_offset`（`mcoplib/op/moe_scatter_dynamic_quant.cu:685-720`）。
6. **快除的乘法逆元**：`DivModFast` 计算 `l_=ceil(log2(d))`，`m=floor(2^32(2^l-d)/d)+1`，`div(idx)=(__umulhi(m_,idx)+idx)>>l_`，`mod(idx)=idx-d_*div(idx)`（`vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:33-57`）；`fast_mod_div_u32_t` 用 `log2_ceil=32-countl_zero(d-1)`、`p=31+log2_ceil`、`m_magic=((1ULL<<p)+d-1)/d`、`m_shift=p-32`，`n/d=__umulhi(n,m_magic)>>m_shift`（`sglang/python/sglang/kernels/jit/include/sgl_kernel/math.cuh:138-178`）。两者都只对 32-bit 被除数且 divisor<2^31 精确。
7. **DeepEP 消息与布局公式**：low-latency `bytes_per_dispatch_msg=hidden+num_scales*4+16`（FP8 hidden+FP32 scales+int4 src/pad），`bytes_per_combine_msg=16+hidden*2`（bf16）；`LowLatencyLayout` 分配 2×send + 2×recv + 2×signaling，示例 `128×7168×288×8ranks≈2.116GB`（`DeepEP/csrc/config.hpp:108-175`）。normal 的 NVL buffer 按 `channels*nvl_ranks*(2*rdma_ranks+3)*4` meta 加每 token 数据项（`config.hpp:52-86`）。

### Paged KV 的 Shape-Regime 切换表

| 实现 / Regime | 硬件瓶颈 | Tile & Stage | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| vLLM `reshape_and_cache_kernel`（K/V 标准或交错 V） | 带宽 | `grid=num_tokens`；`block=min(num_heads*(head_size/x),512)`；bf16 `VEC_SIZE=8`（8×2B=16B） | `slot_idx<0` 早退；`block_idx=slot/block_size`、`block_offset=slot%block_size`（64-bit 除）；K 走 `vectorize_with_alignment<VEC_SIZE>` 向量写；V 按 `interleaved_v` 选标准或交错 stride | `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:266-335` |
| vLLM `reshape_and_cache_flash`（NHD/HND `[block,block_size,heads,head_size]`） | 带宽 | `grid=num_tokens`；`num_threads=min(num_heads*head_size,512)`；非紧凑 head stride 时按 32 线程（逻辑 warp）向上取整 | 紧凑布局沿 `n_elems` 向量化；按 head 布局每 head 一逻辑 warp；FP8 KV 走 `scaled_convert` | `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:336-423,782-905` |
| vLLM `concat_and_cache_mla`（MLA latent 512+64） | 带宽 | `grid=num_tokens`；`block=min(kv_lora_rank,512)`（r=512→8 waves）；每线程循环拷贝 `kv_c` 与 `k_pe` | 两个 `copy` lambda；FP8 KV 逐元素 `scaled_convert(*scale)` 或 `skip_scale`；`slot/block_size`、`slot%block_size` 直接 `/` `%` | `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:424-472` |
| vLLM `concat_and_cache_ds_mla`（DeepSeek FP8 656B 条目） | 计算受限（量化）+ 带宽 | **96 线程/block=3 逻辑 warp**；warp0/1 处理 NoPE 512 元素（每线程 8×bf16=16B int4 load，4 个 16-lane half-warp tile）；warp2 处理 RoPE 64 元素（每线程 2 元素=4B） | NoPE：half-warp `max_abs` 归约（`VLLM_SHFL_XOR_SYNC_WIDTH(max_abs,offset,16)` offsets 8..1），`tile_scale=exp2f(ceilf(log2f(max_abs/448)))`，lane0/16 写 4 个 float scale（`kv_lora_rank/4+tile_idx`），8 个 uint8 打包为 64-bit store；RoPE 直接 32-bit 读写 | `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:530-636` |
| McFlashInfer paged_kv_t（prefill/decode/MLA） | 带宽 | prefill 整 tile；decode `num_stages_smem` 双缓冲；MLA decode 用 `mla_utils_64b` | `indptr`/`last_page_len` 求长度；`protective_get_kv_offset` 越界返回 0；prefill 预计算 `thr_local_k/v_offset` 后 `page_produce_kv` 内 128b async load；decode `kv_offset_smem` + `load_128b_bsm_pred`；MLA decode `block_size.divmod` + `load_32b_pred` 预取 `indices` | `McFlashInfer/include/flashinfer/page.cuh:38-210`；`prefill_kernels_xcore1500.cuh:410-456`；`prefill_utils.cuh:600-660`；`mla_utils_64b.cuh:15-100`；`decode.cuh:460-535,930-1000` |
| mcFlashMLA xcore1000（64x16） | 带宽/间接寻址 | 每 block tile；`row_offset=tidx/32+n_block*kBlockN` | 循环内 `virtual_page_idx=row_offset/page_block_size`、`page_offset=row_offset-...`、`page_idx=block_table[...]`，每块下一轮预取；`copy_b32_page_one` | `mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:379-401` |
| mcFlashMLA xcore1500（64x32） | 带宽/间接寻址 | 同上；`block_table_idx=(n_block_max-1)*kBlockN/page_block_size` 起始 | `copy_page` 预计算 `page_idx[]/page_offset[]`（`__builtin_ctz` 位移），`copy_b128_page_bsm_async` 搬 K/V；`page_idx` 仅每 16B 事务用 | `mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:150-315`；`mcFlashMLA/csrc/utils/utils.h:519-537,751-772` |
| flashattn varlen + paged | 带宽/间接寻址 | `BlockInfo` 用 `cu_seqlens_q/k` 求 `actual_seqlen`/`q_offset`/`k_offset`；paged 用 `copy_page` | `resolve_thread_kv_page_slice_offset` 现场查 `block_table[row>>ctz(page_size)]` 或用预取 `(page_idx,page_offset)`；`copy_page` 预计算 `page_idx[m]`/`page_offset[m]` | `flashattn/csrc/flash_attn/utils/block_info.h:12-48`；`utils.h:2058-2076,2358-2382` |
| flashattn split 分派 | 延迟/带宽 | hdim128 `page_block_size==1` 走 `page_one`；hdim128 非 page_one 走 opt hdim128；hdim256 仅 `page_block_size!=1 && (page_block_size/4)%2==0` 走 opt hdim256 | 其它 hdim 且 `page_block_size%256!=0` 走通用 paged；`Append_KV` 禁用 page_one；`dequant_group>0` 走 dequant 路径 | `flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_split_kernel.h:700-755` |

### 重排 / MoE Permute / DeepEP 的 Shape-Regime 切换表

| 实现 / Regime | 硬件瓶颈 | Tile & Stage | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| sglang `hicache_relayout_kernel` | 带宽 | `kRelayoutBlockSize=256`；`kVecPerItem=kElementSize/16`；每线程 16B `uint4`；`grid=ceil(total_vecs/256)` | `linear_vec_id` 循环；逐级 `/` `%` 解 page/token/layer/vec；`src_page=indices[page_id]`、`src_token=src_page+token_in_page`；`load_nc/store_nc` | `sglang/python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh:7-100` |
| sglang `hicache_page_unified_relayout_kernel` | 带宽 | 目标序线性化 `(page,group,layer,kv,token,head,dim)`；MLA 省略 group/kv/head；每线程 16B 写 staging | `i/kGroupVecs` 等分解；`src_pages[page]` gather；`load_nc/store_nc` | `relayout.cuh:101-133` |
| sglang `staged_write_back`（CPU↔GPU 页搬） | PCIe/H2D 带宽 | 多页×多层批量 `cudaMemcpyAsync`（`try_copy_page_first_pages_batch`），阈值 `kLargeCopyThresholdBytes`，否则逐页 fallback | staging 中按目标序排好再一次性页拷贝入 `k_cache_dst`；MLA 只搬 K | `kvcacheio/staged_write_back.cuh:64-330` |
| sglang `hicache_transfer_*` | host↔device 带宽 | `__launch_bounds__(kBlockSize[,1])`；`kCopyGroupThreads=32`、`kLanesPerWorker=32/kUnroll`、`kWorkersPerBlock=kBlockSize/kLanesPerWorker`；`group=pick_group_bytes`（非窄组路径只有 128B） | 无 shuffle/ballot/barrier/smem（`:23-24` 注释）；每 worker 按 group 字节循环搬；`lane_id=threadIdx.x%kLanesPerWorker`；MACA `SGL_HICACHE_USE_PORTABLE_MEMORY_OPS=1`→普通向量 load/store | `kvcacheio/hicache.cuh:20-100,186-430` |
| mcoplib C600-U case G/H/J | 带宽 | case G `store_kv_cache` 无转置→0 SMEM，331→940 GB/s；case H `reshape_and_cache` d↔slot 转置→SMEM 片上转置，210→647 GB/s；case J 量化扩展 +66% fp8 | G 直接 `uint4` 写；H token-major tile 进 SMEM `s_val[t][d_vec]` + `__syncthreads` + 按 slot 向 pack8 写（一个 uint4 覆盖 8 连续 token 同一 d）；`slot_mapping` 元数据一次载 SMEM 并预计算每 8-token chunk 的连续/块号/偏移供所有 d 复用 | `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:492-608,699-873,967-1064` |
| vLLM `expandInputRowsKernel`（MoE permute） | 带宽 | `grid=num_rows*k`；`block=256`；`ELEM_PER_THREAD=128/sizeof_bits<T>`（bf16→8，16B） | `expanded_dest_row=blockIdx.x`；`source_row=expanded_source_row/k`（`/k` 未用 fastdiv）；thread0 写 `src2dst[src]=dst`/`permuted_idx`；其余线程 `cutlass::Array<T,8>` 128-bit 行拷贝 | `vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.inl:1-78` |
| vLLM `finalizeMoeRoutingKernel`（unpermute） | 带宽 | `grid=num_rows`；`block=256`；`FINALIZE_ELEM_PER_THREAD=128/min(bits(T),bits(Out))` | 每线程对每 `elem_index` 沿 `k_idx<k` 累加 `row_scale·expert_result`（查逆映射），`CHECK_SKIPPED` 跳过 `>=num_valid`，写回 Out | `moe_permute_unpermute_kernel.inl:80-166` |
| vLLM sort/offset 准备 | 带宽/延迟 | `MacaKeyValueSorter`（CUB SortPairs，`num_experts` 位编码）+ `computeExpertOffsetsAndInverseKernel`（每 expert 二分 `findTotalEltsLessThanTarget`） | `sortAndScanExpert` 排序后算 `expert_first_token_offset` 与可选 `inverse`；`threads=256`（has inverse）或 `min(1024,num_entries)` | `vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu:10-62,88-140,122-185` |
| mcPytorch `IndexKernelMaca`（通用 index_put/select） | 延迟/带宽 | 每 block `nt` 线程、`vt` 元素；1/2/3 索引模板；标量索引访问 | 展开 `linear_idx` 为 `offsets[3]`：逐维 64-bit `/` `%`（无 fastdiv）；`f(out_data,in_data,offset)` 调算子闭包；负索引 `index<s ? index+=s` | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/IndexKernelMaca.cuh:4-140` |
| mcPytorch `ScatterGatherKernel_maca` dim2 gather/scatter | 带宽/占用 | `block=64`（1 物理 wave）；`load_num=size0/64`；`vec=getVectorizedAlignment`（2B dtype→max 8，4B→max 4）；`grid=(load_num/vec,size1)` | gather：每线程读 `vec` 源元素，一次 `StoreT` 写；scatter：读后按 `offsets[0]` 散写，若 `(load_num/vec)*size1 < getMaxWaveNum()` 则 `vec` 减半直到铺满波数 | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh:5-327`；`LoopsUtils.h:20-108` |
| mcoplib `moe_init_routing_v4`（C600-U 门控） | 带宽/量化 | mode -1 搬运模式：`bf16_tokens2` 两行/wave scatter；量化模式 `quantize_groups` `block=128`、group_size=128(mode4/5) 或 32，mode9 MXFP4 e2m1 nibble 打包；`direct_mx4/mx8/fp8` 两行/wave | `use_inverse_sort`：`__MACA__` 且 `routes∈[kInverseSortMin,kMax]`、`warpSize==64`、设备名 `"MetaX C600-U"`；direct scatter 同要求 `data%128==0`、hidden 2048/4096/8192 档；`scatter_data_tokens2` 每 block 128 线程=2 wave 各处理一 token，`j=lane..vectors_per_row step 128`（每迭代 2×64 uint4=2048B，128B 对齐行），`__stcs` streaming store | `mcoplib/op/moe_init_routing_v4.cu:155-162,227-296,1360-1515,1850-2000` |
| DeepEP normal intranode（参考，未移植 MACA） | NVLink 带宽 + ring 指针同步 | `grid=num_sms`（默认 20，偶数）；`block=num_ranks*32`（1 warp/rank）；`num_channels=num_sms/2` | even block 发送/odd 接收；sender 写 ring `tail % num_recv_buffer_tokens` 后 `st_release_sys_global(tail)`；receiver `ld_acquire_sys_global(tail)` 自旋、`UNROLLED_WARP_COPY(5,...)` 搬运、`st_relaxed_sys_global(head)`；notify kernel grid=`1+num_ranks`、128 线程做 FIFO slot 与前缀矩阵 | `DeepEP/csrc/kernels/intranode.cu:13-445,518-759`；`deep_ep/buffer.py:30-107` |
| DeepEP normal internode（参考，未移植 MACA） | RDMA 带宽 + NVLink 域内转发 | `NUM_MAX_NVL_PEERS=8`；`rdma_rank=rank/8`、`nvl_rank=rank%8`；支持 ranks∈{16,24,32,64,128,144,160} | 三层角色 RDMA sender→NVL forwarder→NVL receiver；`SourceMeta{int src_rdma_rank, is_token_in_nvl_rank_bits}` 8B；`SymBuffer`/`AsymBuffer`；`nvshmem_put/put_nbi` 与 `nvshmem_barrier` | `DeepEP/csrc/kernels/internode.cu:138-500`；`configs.cuh:3-50`；`launch.cuh:5-58` |
| DeepEP low-latency（参考，未移植 MACA） | IBGDA RDMA 延迟/带宽 + 隐式 FP8 + cooperative grid sync | `grid=ceil(E/3)`；`block=960`（3 warp groups×10 warps×32）；hidden∈{2560,5120,7168} 模板；topk≤9 | 每 warp group 1 expert；前 29 warps 做 token FP8 cast（128 元素/16-lane 半 warp amax，`scale_inv=amax/448`）+ topk 路线 IBGDA put；warp29 计数/QP；recv 轮询 QP + named barrier；combine `cg::this_grid().sync()` 后 FP32 加权归约 | `DeepEP/csrc/kernels/internode_ll.cu:39-530`；`deep_ep/buffer.py:450-535` |
| DeepEP hook overlap（参考，未移植 MACA） | 网络飞行隐藏于 host GEMM | 同 low-latency；host 只 launch SEND，返回 `recv_hook` 闭包 | `launch_stream = return_recv_hook ? compute_stream : comm_stream`；`EP_HOST_ASSERT(not(async && return_recv_hook))`；hook 调用时 launch RECV（仍用捕获的 launch_stream=调用时 current stream）；SEND/RECV 各自占满 ~grid blocks，非零 SM 占用 | `DeepEP/csrc/deep_ep.cpp:1015-1170`；`deep_ep/utils.py:1-60`；`tests/test_low_latency.py:35-145`；`README.md:3-282` |

## 硬件约束方程与单轮迭代时序

### SMEM 字节方程（显式展开）

- **vLLM `concat_and_cache_ds_mla`**：`SMEM = 0 B`（全部寄存器 + half-warp shuffle）；每 token 写入 `512 B(NoPE fp8) + 16 B(4×float scale) + 128 B(RoPE bf16) = 656 B`；读取 `512×2 + 64×2 = 1152 B`；`block=96` 线程 = 1.5 物理 wave（wave0 threads 0..63 活跃，wave1 只有 64..95 共 32 线程活跃，第二 wave 50% 利用率）。`vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:530-636`。
- **sglang `hicache_relayout`**：`SMEM = 0 B`；`total_vecs = num_pages × page_size × num_layers × (kElementSize/16)`；`grid = ceil(total_vecs / 256)`，每线程 16B `uint4`。`sglang/python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh:7-100`。
- **sglang `hicache_page_unified_relayout`**：`SMEM = 0 B`；`kGroupVecs = kGroupBytes/16`（`kGroupBytes%16==0` 静态断言）；每线程 16B 写到 staging。`relayout.cuh:101-133`。
- **sglang `hicache_transfer`**：`kSmem = 0`（无共享内存/barrier）；`kLanesPerWorker = 32/kUnroll`，`kWorkersPerBlock = kBlockSize/kLanesPerWorker`，`kNumWorkers = kWorkersPerBlock*kBlockQuota`；每 worker 每组搬 `group` 字节（`pick_group_bytes` 128B 档），每 lane 包大小 `group/kLanesPerWorker∈{4,8,16}`。`sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:20-100,186-430`。
- **mcoplib C600-U case H（转置）**：SMEM tile = `TILE_T × (D/8)` 个 uint4 × 16 B（token-major `s_val[t][d_vec]`），另加 `slot_mapping` 元数据；1 次 `__syncthreads` + SMEM 往返；无转置 case G `SMEM = 0`，`uint4` 直写。`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:492-608,699-873`。
- **vLLM `expandInputRowsKernel`**：`SMEM = 0 B`；每线程 16B（bf16 8 元素）`cutlass::Array<T,8>`，每 block `cols×sizeof(T)` 字节按 `num_elems_in_col=cols/ELEM_PER_THREAD` 循环，block=256=4 物理 wave；grid=`num_rows*k` 通常足够铺满 AP。`vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.inl:1-78`。
- **vLLM `finalizeMoeRoutingKernel`**：`SMEM = 0 B`；每 block（256 线程）读 `k` 行×`cols×sizeof(T)` 字节，每线程对每个 `elem_index` 循环 `k` 次做 FP32 累加；grid=`num_rows`。`moe_permute_unpermute_kernel.inl:80-166`。
- **mcoplib `moe_init_routing_v4`**：
  - `quantize_groups`：`SMEM = cub::BlockReduce<uint32_t,128>::TempStorage + 4 B(inverse) + 32×4 B(packed_values)`；`packed_values` 仅 mode9 MXFP4 用；block=128。
  - `scatter_data_tokens2`：`SMEM = 0 B`；block=128 线程（2 物理 wave）；每 wave 一 token；`for j=lane; j<vectors_per_row; j+=128` 每迭代读 2×uint4（128×16B=2048B 行片段，`j+64` 第二段），对 `topk` 个目标行各写一次 `__stcs`。行指针 128B 对齐门控（`data%128==0`、`row_bytes%128==0`）。`mcoplib/op/moe_init_routing_v4.cu:1458-1515,1960-2000`。
- **DeepEP low-latency（参考，未移植 MACA）**：
  - `threads_per_block = 3×10×32 = 960 = 30 waves`；`__launch_bounds__(960,1)` 要求 `StaticActiveWarp ≥ 30` ⇒ `MTREG ≤ floor(2048/30)=68`（每 PEU 口径）。`DeepEP/csrc/kernels/internode_ll.cu:39-40,298-327`；`setup.py:8-30`。
  - cooperative grid：`grid=ceil(E/3)` 必须 `≤ AP 数×1`；C500 104 AP ⇒ `ceil(E/3)≤104 ⇒ E≤312`（E=288→grid=96 可行；E=320→grid=107 失败）。`DeepEP/csrc/kernels/launch.cuh:5-12`；`internode_ll.cu:298-327,452`。
  - 每 token 消息：dispatch `7408 B`（hidden=7168：7168 fp8 + 56×4 scales + 16 src/pad），combine `14352 B`（16 + 2×7168 bf16）；combine 是 dispatch 的 1.94×。
  - `LowLatencyLayout`：`num_scales=hidden/128`；`bytes_per_dispatch_msg=hidden+num_scales*4+16`；`bytes_per_combine_msg=16+hidden*2`；`send_buffer_bytes=max(num_tokens*disp, num_experts*num_tokens*comb)`；`recv_buffer_bytes=max(num_experts*num_tokens*disp, num_experts*num_tokens*comb)`；`total=2*send+2*recv+2*signaling`；示例 `128×7168×288×8ranks → 2,116,291,104 B ≈2.116 GB (1.971 GiB)`。`DeepEP/csrc/config.hpp:108-175`。
  - Normal intranode ring：每 `(channel,rank)` 一个 ring，`num_recv_buffer_tokens=256`、`num_max_send_tokens=6`（`Config` 断言 send<recv）；`hidden_int4=hidden_bytes/16`；`UNROLLED_WARP_COPY(5,...)` 每 warp 搬一个 rank 的 token。`DeepEP/csrc/config.hpp:16-44`；`intranode.cu:260-330`。

### 单轮迭代时序（ASCII）

**vLLM `concat_and_cache_ds_mla` 单 token（96 线程 block，wave64 上 1.5 物理 wave；fp8_ds_mla 656B）**

```
wave0 (threads 0..63 = 逻辑 warp0/1, 4 个 16-lane half-warp tile):
  LDG:   [16B int4 ×64 = 1024B NoPE bf16]
  MAX:          [local8 fmax][shfl_xor width=16 ×4]
  SCALE:                     [max/448][ceil][exp2]  (lane0/16 各写 2 个 float scale)
  QUANT:                                     [8× scaled_convert fp8][8B store]
wave1 (threads 64..95 活跃，96..127 空):
  LDG:   [4B ×32 = 128B RoPE bf16] ───────────────────────►[4B store]
  ⇒ 每 block 占 2 物理 wave，第二 wave 利用率 50%；grid=num_tokens 时可由其他 block 填补空槽
```

**sglang `hicache_relayout_kernel`（每线程 16B，无 SMEM/barrier）**

```
for linear_vec_id = tid; linear_vec_id < total_vecs; linear_vec_id += stride:
  page_id = linear / (page_size*num_layers*kVecPerItem)
  page_vec_id = linear % (...)
  token_in_page = page_vec_id / (num_layers*kVecPerItem)
  token_vec_id = page_vec_id % (...)
  layer_id = token_vec_id / kVecPerItem ; vec_id = token_vec_id % kVecPerItem
  src_page = indices[page_id] ; src_token = src_page + token_in_page
  vec_k = load_nc(src_k[layer_id] + src_token*elem + vec_id*16)
  store_nc(dst_k + linear*16, vec_k)      # MACA: load_nc/store_nc = 普通 *ptr
  if !kIsMLA: 同样搬 V
```

**vLLM `expandInputRowsKernel` + `finalizeMoeRoutingKernel`（MoE permute/unpermute）**

```
expand (grid=num_rows*k, block=256=4 waves):
  thread0:      [src2dst[expanded_source_row]=expanded_dest_row][permuted_idx[dst]=src]
  threads0..255: source_row = expanded_source_row / k  (64-bit 除法，未 fastdiv)
                 [read 16B Array<T,8>][write 16B] × (cols/8/256)   (bf16 cols=4096 → 2 次/线程)
finalize (grid=num_rows, block=256):
  for each elem_index:
    thread_output = 0
    for k_idx in 0..k-1:
      row = expanded_source_row_to_expanded_dest_row[original_row*k+k_idx]  (逆置换)
      thread_output += scales[row_k] * convert(expanded[row][elem_index])   (FP32 累加)
    reduced[original_row][elem_index] = cast<Out>(thread_output)
  ⇒ 0 atomic；k 路读取无 SMEM 复用，带宽 = k×cols×sizeof(T) 读 / 行
```

**DeepEP low-latency hook 两阶段时序（参考，未移植 MACA；两 kernel 与 GEMM 同流串行）

```
Host(current stream): dispatch(SEND) queued ─► big GEMM queued ─► hook() queues RECV ─► combine(SEND) ... ─► hook() queues combine RECV
GPU stream:           [SEND kernel 960×ceil(E/3)] [big GEMM ...] [RECV kernel] [combine SEND] [combine GEMM?] [combine RECV]
IBGDA network:            |<====== RDMA puts in flight (background; 不占 SM) =====>|   |<=== combine puts ===>|
SM usage:             SMs busy (SEND)          SMs busy (GEMM)     SMs busy (RECV)
combine recv phase:  [poll_recv per src_expert] ─► cg::this_grid().sync() (cooperative: E≤312@C500)
                     ─► threads<hidden_int4: Σ_i float(x_bf16)*topk_w[i] → bf16 写回
```

- **DeepEP 约束与纠偏（参考架构，未移植 MACA）**：
  - README 宣称 hook “without any SM occupation / without costing any GPU SMs”，但源码实际只是把 SEND/RECV 拆成两个 phase kernel；`launch_stream=return_recv_hook?compute_stream:comm_stream` 表明 hook 模式固定在调用时的 current stream，因此 SEND→GEMM→RECV 在该 stream 上串行，SEND/RECV kernel 各自占满约 `grid` 个 block；只有 RDMA 传输在 GEMM 执行期间后台进行（`DeepEP/csrc/deep_ep.cpp:1015-1170`；`tests/test_low_latency.py:91-105`；`README.md:222-282`）。
  - `EP_HOST_ASSERT(not(async and return_recv_hook))`：async 与 hook 互斥；双缓冲 `low_latency_buffer_idx ^= 1` 最多同时持有 2 个 low-latency 结果，超过会踩踏（`deep_ep/buffer.py:450-535`）。
  - 移植到 C500 的硬约束：无 NVSHMEM/IBGDA 等价物；cooperative grid `ceil(E/3)≤104`；960 threads/block 要求 MTREG≤68；buffer 约 `4*E*max_tokens*(16+2*hidden)`（示例 2.116 GB）；hidden 白名单上限 7168 且 combine 归约线程需 `hidden/8≤960`（8192 时 1024>960 会 assert）。这些是约束分析，不是现有 MACA 实现。
- **Slot 2 / GVM-BSM 视角**：paged KV、relayout、MoE scatter 等纯搬运 kernel 不含 MMA，Slot 2 由 VALU 独占；瓶颈在 HBM/PCIe 带宽、`/ %` 整数除法与间接地址依赖链。若与 GEMM 并发，Slot 2 与 MMA 共享才成为限制；DeepEP 的 GVM/BSM 术语不完全适用（无 MMA/BSM 异步拷贝），其“重叠”由 IBGDA 非阻塞 put/poll 提供；若在 C500 复刻需替换通信原语。

## Trick 五问速记

| Trick（源码定位） | ① 省什么硬件 | ② 代价/风险 | ③ 数学性质 | ④ 何时负优化 | ⑤ 作用层级 |
|---|---|---|---|---|---|
| T1 先算 `(blk,off)` 再选 K/V 布局（`vLLM cache_kernels.cu:266-335`；`flashattn utils.h:2058-2076`） | 无转置时 0 SMEM、每线程 1 个 16B 向量；K 目标最内维与源一致 | `slot/block_size`、`slot%block_size` 为运行期 64-bit 除法；元数据每 token 重复 | divmod 是双射；x 维连续与目标一致 | V 目标最内维若为 d↔slot 则直接写破坏合并，必须 SMEM 转置（647 vs 940 GB/s 天花板） | 线程/CTA |
| T2 SMEM 片上转置 + slot 元数据复用（`mcoplib c600-guide:492-608,699-873`） | 两端都变 coalesced；`slot_mapping` 一次载 SMEM 预计算每 8-token chunk 供所有 d 复用（+22%） | 1 次 `__syncthreads` + SMEM 往返；SMEM tile 占 CTA | 转置是双射（同索引换方向），无算术误差 | 小 T（decode T=16）启动延迟主导；head 少时收益小（H=1 2.10× vs H=4 5.26×） | CTA |
| T3 16-lane half-warp FP8 tile scale（`vLLM cache_kernels.cu:530-636`） | 4 个 half-warp 并行算 4 个 128 元素 tile 的 absmax，32 线程覆盖 2 tile；`exp2f(ceil(log2))` 幂次 scale 使 dequant 位精确 | 硬编码 96 线程（3 逻辑 warp），wave64 上第二 wave 50% 空转；依赖 width=16 shuffle | RNE/幂次 scale 是 `x→round(x/2^k)` 缩放；absmax 是 max 归约 | MACA wave64 半波空转；幂次 scale 牺牲动态范围；`pe_dim==0` 需清零 RoPE 区 | warp 子组 |
| T4 多维线性化重排（`sglang relayout.cuh:7-133`） | 一次线性遍历 `total_vecs` 完成 4D 重排，无多 kernel；16B 向量对齐 | 每 16B 多次 64-bit `/` `%`（未用 fastdiv）；MACA 无 L1 no-allocate 提示 | 多维索引↔线性索引双射（按目标布局排序） | 小 page_size/多层时除法占比高；大流式流量污染 L2 | Grid |
| T5 HiCache 传输的分组宽度（`sglang hicache.cuh:20-100,186-430`） | 纯向量 `*ptr`，无 shuffle/ballot/barrier/smem；workers 按 group 字节循环 | MACA 失去 L1 no-allocate/non-temporal hint（源码注释明说编译器不支持 PTX/指针约束）；仅 128B 组 | 纯搬运，无算术变换 | 大流式传输时 L2 污染/带宽可能略低（无实测数字） | Grid/CTA |
| T6 逆置换免 atomic unpermute（`vLLM .inl:1-166`） | `src2dst[src]=dst` 由 thread0 写一次；finalize 每 block 负责 1 原 token k 路求和 → 0 atomic/无锁 | 额外 `int32` 逆映射数组（`num_rows*k*4B`）与一次写；`source_row=expanded_source_row/k` 慢除 | permutation 的逆是双射；k 路加权满足分配律 `Σ s_k x_{π(k)}` | cols 极小（<8 bf16=16B）`num_elems_in_col=0` 退化；`CHECK_SKIPPED` 下 `!=` 仍需扫描 | Grid/CTA |
| T7 128-bit 向量行拷贝 + 类型层（`vLLM .inl:1-166`） | 16B/线程 load/store（bf16 8 元素），`cols` 对齐时一次事务 | 要求 `cols*sizeof(T)%16==0` 且 16B 对齐（源码只 assert `orig_cols%4==0`）；依赖 cutlass Array | 无（访存组织） | 非对齐/小 cols 无安全尾处理；MACA 下 cutlass 头由 SDK 提供 | 线程 |
| T8 C600-U 设备名门控 + 128B 对齐 2-row scatter（`mcoplib moe_init_routing_v4.cu:155-162,1458-1515,1850-2000`） | 每 block 2 物理 wave 各处理 1 token；每迭代 2×64 uint4=2048B，`__stcs` 流式写；两 token 共享 rank 读；quant 与 scatter 融合 | 门控写死 `warpSize==64 && strcmp(name,"MetaX C600-U")==0`；非 C600-U 全退通用路径；`data%128==0`/hidden 档限制 | 目标 rank 唯一（同 token 重复 expert id 的 slot 不同）→ 无写冲突；行首 128B 对齐 | C500/其它芯片无收益；hidden 不在 2048/4096/8192 档或对齐不满足回退；xcore1610 行为未验证 | 编译/主机+Grid |
| T9 `DivModFast` / `fast_mod_div_u32_t`（`vLLM awq gemm_kernels.cu:33-57`；`sglang math.cuh:138-178`） | 32-bit 整数除法→`umulhi`+add+shift（3–4 指令）；host 预计算或 constexpr | 只对 `n<2^32` 且 divisor<2^31 精确；`l_` 循环与 64-bit 乘法在 host；易误用于 64-bit slot_idx | Barrett/Granlund–Montgomery 型乘法逆元；对范围内被除数精确 | 除数为运行期变量或索引 64-bit 时结果错；mcPytorch IndexKernel/relayout 仍用 64-bit `/ %` 未迁移 | 线程（指令级） |
| T10 降 `vec` 换波数（`mcPytorch ScatterGatherKernel_maca.cuh:115-255,257-327`） | `(load_num/vec)*size1 < max_wave` 时 `vec` 减半 → grid block 数翻倍铺满 AP | 每线程向量变窄（写事务变小、合并度下降） | 无（并行度 vs 事务宽度权衡） | 大 shape 误触发降 vec 损失合并；源码只在 grid<max_wave 时降 | Grid（launch） |
| T11 `IndexKernelMaca` 维度展开与负索引（`mcPytorch IndexKernelMaca.cuh:4-140`） | 通用 N 维展开为固定 3 参数寄存器数组；负索引寄存器回绕 | 每维一次 64-bit `/ %`（无 fastdiv）；3 元数模板膨胀 1620 行 | 线性索引↔多维坐标双射（行主序）；`index<0 ⇒ index+size` | size0 为 1/2 的幂时除法可优化，否则每元素 64-bit div；ndim>3 无模板 | 线程 |
| T12 DeepEP normal even/odd SM 双工 + ring（`DeepEP intranode.cu:13-445`） | send/recv 不同 CTA 避免互相阻塞；环形缓冲复用显存；`st_release`/`ld_acquire` 发布消费 | 一半 SM 只发/一半只收；ring 需覆盖峰值；自旋轮询+timeout trap；`num_sms` 必须偶数 | 纯搬运；combine 按 rank 顺序 float 累加；无代数变换 | decode 小批量多数 channel 空转 → 应用 low-latency；SM 被通信占满与 GEMM 抢 AP；buffer 按 topk=128 最坏分浪费 | Grid/SM |
| T13 DeepEP internode SourceMeta + 三层角色（`DeepEP internode.cu:138-500`） | NVLink 域内广播与 RDMA 解耦，多 NVL rank 共享一次 RDMA 发送；SourceMeta 8B 打包来源+NVL 位图 | 三层角色同步（nvshmem_barrier/barrier_device）、SymBuffer/AsymBuffer 复杂布局 | 位域集合编码可逆；搬运不改数值 | 纯 intranode 应走 intranode kernel；rank 不在白名单 assert；同节点用正常 NVLink 更快 | Node/Cluster |
| T14 DeepEP low-latency 隐式 FP8 + 纯 RDMA（`DeepEP internode_ll.cu:39-160`；`config.hpp:108-175`） | dispatch 消息 14336B→7408B≈2×；省独立量化 kernel 与 BF16 往返；DISABLE_P2P 免拓扑管理 | 需 IBGDA/`num_qps_per_rank==local experts`；hidden 白名单；`x.size(1)%128==0`；scales 需 column-major 转置；同节点也走 RDMA 更慢 | FP8 e4m3fn：amax 含 1e-4 下限、`scale_inv=amax/448`、每 128 元素独立 scale；逐元素确定；反量化乘 scale 与下游 GEMM 顺序决定精度 | 同节点小规模 NVLink 更快；hidden 非白名单/ topk>9 assert；精度敏感不可用 | Kernel/多卡 |
| T15 DeepEP hook 拆分 SEND/RECV + 两套 buffer（`DeepEP deep_ep.cpp:1015-1170`；`tests/test_low_latency.py:35-145`） | 把 RDMA 网络飞行时间藏到中间 GEMM；两套 buffer 允许前后两次调用不冲突 | 两套完整 buffer（示例 ~2GB）；最多 2 个 outstanding；`async` 与 hook 互斥；hook 强制 current stream → SEND/RECV 与 GEMM **串行**，非零 SM 占用 | 拆分 phase 不改 kernel 内计算/归约顺序；slot 由 atomic 决定但由 layout_range/src_info 精确追踪 | 把 GEMM 放 current stream 时 SM 全被 kernel 序列占用；buffer 显存紧张 OOM；`async+return_recv_hook` 直接 assert | Multi-GPU/stream |
| T16 DeepEP low-latency combine 融合加权 + grid.sync（`DeepEP internode_ll.cu:334-492`） | 省独立 weighted-sum kernel 与 BF16 输出回读；grid sync 保证 expert 行到达后归约（跨 block 无 atomic） | cooperative grid `ceil(E/3)≤AP`（C500 E≤312）；960 线程要求 mtreg≤68；仅 `hidden_int4` 线程做归约 | `Σ_i float(x_i)*w_i` 按 topk 索引顺序 FP32 累加、单次 BF16 RNE；与 normal combine 加法顺序不同可差 ulp | E 大 cooperative 失败；hidden>7168 归约线程数超 960；topk>9 assert | Grid/多卡 |

## 源码证据（固定 HEAD）

- `vLLM-metax@2b99eff74caa80616ad5b9afd20502b34b194ed1`
  - `vLLM-metax/csrc/libtorch_stable/cache_kernels.cu:266-335,336-423,424-472,530-636,782-905,915-1040`
  - `vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.inl:1-166`
  - `vLLM-metax/csrc/libtorch_stable/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu:10-62,88-140,122-185`
  - `vLLM-metax/csrc/libtorch_stable/quantization/awq/gemm_kernels.cu:33-57,102,389-399`
- `sglang@1c1ca8ba367ba7ff3032870c30fd197926164d1f`
  - `sglang/python/sglang/kernels/jit/csrc/kvcacheio/relayout.cuh:7-100,101-133`
  - `sglang/python/sglang/kernels/jit/csrc/kvcacheio/hicache.cuh:20-100,186-430`
  - `sglang/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh:64-330`
  - `sglang/python/sglang/kernels/jit/include/sgl_kernel/math.cuh:133-178`
  - `sglang/python/sglang/kernels/jit/csrc/moe/moe_permute_prepare.cu:37-83`
- `mcPytorch@eda08b2f4982b7009704c3d53bdcacfa402e74cb`
  - `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/IndexKernelMaca.cuh:4-140`
  - `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/ScatterGatherKernel_maca.cuh:5-327`
  - `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:20-108,293-296`
- `mcoplib@39511c53f37e309128284b5fd0097cbe3ee721de`
  - `mcoplib/op/moe_init_routing_v4.cu:155-162,227-296,1360-1515,1850-2000`
  - `mcoplib/op/moe_scatter_dynamic_quant.cu:15-31,685-720`
  - `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:492-608,699-873,967-1064`
- `McFlashInfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006`
  - `McFlashInfer/include/flashinfer/page.cuh:38-210`
  - `McFlashInfer/include/flashinfer/attention/prefill_kernels_xcore1500.cuh:410-456`
  - `McFlashInfer/include/flashinfer/attention/prefill_utils.cuh:600-660`
  - `McFlashInfer/include/flashinfer/attention/mla_utils_64b.cuh:15-100`
  - `McFlashInfer/include/flashinfer/attention/decode.cuh:460-535,930-1000`
- `mcFlashMLA@82c9f1bbda344cef2d17c67e3f4de14b235e4959`
  - `mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:379-401`
  - `mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:150-315`
  - `mcFlashMLA/csrc/utils/utils.h:519-537,751-772`
- `flashattn@8f279843ce18cb5c1c9e695267e28060d0b6273c`
  - `flashattn/csrc/flash_attn/utils/block_info.h:12-48`
  - `flashattn/csrc/flash_attn/utils/utils.h:2058-2076,2358-2382`
  - `flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_split_kernel.h:700-755`
- `DeepEP@3885404ffb31a3d9cbd238aa1a366408881bb069`（**上游 NVIDIA Hopper 参考架构，0 个 `__MACA__` 命中，尚未移植 MACA**）
  - `DeepEP/setup.py:8-30`
  - `DeepEP/csrc/kernels/configs.cuh:3-50`
  - `DeepEP/csrc/config.hpp:16-175`
  - `DeepEP/csrc/kernels/launch.cuh:5-58`
  - `DeepEP/csrc/kernels/intranode.cu:13-445,518-759`
  - `DeepEP/csrc/kernels/internode.cu:138-500`
  - `DeepEP/csrc/kernels/internode_ll.cu:39-492,298-530`
  - `DeepEP/csrc/deep_ep.cpp:1015-1170`
  - `DeepEP/deep_ep/buffer.py:30-107,450-535`
  - `DeepEP/deep_ep/utils.py:1-60`
  - `DeepEP/README.md:3-282`
  - `DeepEP/tests/test_low_latency.py:35-145`

## 未决问题与验证边界

- 所有 paged KV、relayout、MoE permute/scatter 路径均无固定 HEAD 实机基准；mcoplib C600-U 指南的 940/647 GB/s 等数字未重跑；`concat_and_cache_ds_mla` 的 96 线程半波与 width=16 shuffle 语义需实测。
- `DeepEP@3885404f` 为上游 NVIDIA Hopper 参考架构（`setup.py` 强制 sm90、NVSHMEM、0 个 `__MACA__` 命中），尚未移植 MACA；本卡所有 C500 约束（MTREG≤68、E≤312、buffer 2.116 GB、hidden 白名单）均为参考分析，不能当成 MACA 实现或实测；MACA 侧无 NVSHMEM/IBGDA 等价物。
- `moe_init_routing_v4` 的 C600-U 门控依赖设备名字符串与 `warpSize==64`；xcore1610 或改名设备、以及 C550 上的行为未验证；mode9 MXFP4 的 e2m1 打包顺序与参考实现需逐字节核对。
- sglang relayout 与 hicache transfer 在 MACA 上失去 L1 no-allocate/non-temporal hint 的实际带宽影响未测；`load_nc/store_nc` 退化为普通 `*ptr` 后 L2 污染对长上下文 KV 的影响需模型级验证。
- DivModFast/fast_mod_div_u32_t 只对 32-bit 范围精确，需审计所有调用点避免 64-bit `slot_idx`/索引误用；`vLLM expand` 的 `/k` 与 mcPytorch IndexKernel 的 64-bit `/ %` 是否成为热点需 profiler 证据。
