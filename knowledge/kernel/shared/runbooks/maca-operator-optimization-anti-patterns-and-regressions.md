---
type: Runbook
title: 'MACA 算子优化反模式与回归排障：wave64 假设、64 KiB SMEM、Slot-2 VALU、GVM/BSM 停顿、静默错误与 mxcc 分诊'
description: '面向 MACA 算子优化回归的排障手册：按症状定位六类高发问题（wave64 上的 32-lane shuffle/ballot、Triton/C++ 64 KiB 共享内存超限与 num_stages 膨胀、Slot-2 VALU 饱和拖慢 MMA、GVM 在途>12/BSM 16 条/连续 sts 停顿、缺 barrier 或 arrive 编码错配与 BF16 累计漂移导致的静默错解、mxcc 编译/运行时/NaN 非法访问分诊），并覆盖 xcore 架构门控、vLLM-metax patch 与 mcPytorch 兼容 workaround 回归；每条均绑定固定源码或既有硬件卡，status draft、未上机。'
tags:
- task.debugging
- task.optimization
- task.validation
- topic.debugging
- topic.performance
- topic.hardware
- topic.operators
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
symptoms:
- '移植 32-lane shuffle/ballot/reduce 到 wave64 后出现只丢高半 lane 的错值或挂死'
- 'kernel launch 报 Triton OutOfResources 或 C++ 动态共享内存设置失败，接近 64 KiB 边界'
- 'MMA 吞吐或周期占比变差，同时 elementwise/dequant/转换等向量指令变密'
- 'GVM 在途访存堆积、BSM 写入后等待变长，或连续 sts 附近出现明显流水停顿'
- 'kernel 返回成功但整张量数值错误、NaN，或跨流/跨 tile 偶发错位'
- 'mxcc 编译失败、寄存器 spill、非法地址或仅单个 kernel 出现 NaN，缺少最小复现'
steps:
- '固定 shape、dtype、layout、stream、offload-arch 与设备属性，记录 mxcc 版本和仓库快照 revision；先用单 kernel 最小入口复现，并用 MACA_LAUNCH_BLOCKING=1（或等价同步方式）区分异步错误与同步错误。'
- 'wave64 审计：搜索 warpSize、threadIdx.x & 31、% 32、0xffffffff 掩码、__shfl_*_sync/__ballot_sync 与 subwarp 边界；用 lane 0..63 和双 32-lane 半区构造对照测试，确认 64-bit ballot/shuffle 没有被截断成 32 位。'
- 'SMEM 预算审计：对照静态 shared、cudaFuncSetAttribute 传入的动态 shared、Triton 的 num_stages/num_warps 与设备实际 shared_memory_per_block（不要把 opt-in 属性当每 block 可 launch 上限）；记录目标 shape 下是否触发 scalar fallback 或 OutOfResources。'
- 'Slot-2 与向量压力拆分：把 dequant/elementwise/地址计算与 MMA 分离做 A/B，观察 MMA 周期或吞吐是否随向量指令减少而恢复；跨 arch 对比时先确认目标镜像的 xcore 规格，不要沿用另一镜像的调优参数。'
- 'GVM/BSM 计数与同步核对：检查在途 GVM 数量、BSM 写入后 barrier/arrive 是否覆盖全部 batch、是否出现连续 sts 或 barrier 前后地址切换；用源码里的 arrive_gvmcnt/arrive_bsmcnt 编码与 barrier_bsm 配对检查。'
- '静默错误定位：整张量 FP32 参考 + NaN/±0 哨兵 + padding 区哨兵；核对 barrier/arrive 配对、结论是否被上层 clamp/权重布局/scale 布局掩盖；对 BF16/FP16/FP8 累积路径单独检查是否在更高精度累加后再转换。'
- 'mxcc 与运行时二分：保留编译中间产物并检查寄存器/spill/ELF/ISA 与本地内存访问；对 NaN/非法地址 kernel 用最小 shape、单 tile、逐段注释/二分或 mcsim 复现，最后回到目标硬件复验。'
exit_criteria:
- '目标 shape/dtype/layout 与边界（空 token、空 expert、ragged、tail、非对齐）相对 FP32 参考的整张量检查通过，无 NaN/Inf 或越界。'
- 'wave64 掩码/shuffle/ballot/reduce 覆盖全部 64 lane；不存在把 32-lane 语义直接套给 wave64 的路径。'
- 'shared 占用、num_stages/num_warps、寄存器与 launch 均未超设备上限；编译产物无 spill 回归或已记录可接受的 spill 与证据。'
- 'MMA 相关性能在相同环境、基线与噪声带内完成 A/B 或消融，slot-2/VALU 与 GVM/BSM/sts 停顿假设被数据证实或排除。'
- '失败 kernel 已定位到具体指令/同步点/编译选项或最小复现，并在修复后重跑整张量与边界回归，留下可复查证据。'
rollback: '回退到上一版已验证 kernel、配置与编译参数（旧 num_stages/num_warps/tile、旧 arch 专化、旧 barrier/arrive 方案、旧环境开关或旧 patch），不要通过放宽 tolerance、跳过行检查、关闭边界测试或删除同步点来掩盖回归；恢复后重跑整张量、边界、性能基线与上游 patch 回归。'
sources:
- key: vllm-chunk-delta-h
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py#L42-L55
  locator: vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py
  role: implementation
- key: vllm-moe-lora-shmem
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py#L1-L64
  locator: vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py
  role: implementation
- key: vllm-kda
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/kda.py#L16-L33
  locator: vllm_metax/patch/bugfix/triton_support/kda.py
  role: implementation
- key: vllm-rejection
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/rejection_sample.py#L10-L32
  locator: vllm_metax/patch/bugfix/triton_support/rejection_sample.py
  role: implementation
- key: vllm-rejection-clamps
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/rejection_sample.py#L84-L102
  locator: vllm_metax/patch/bugfix/triton_support/rejection_sample.py
  role: implementation
- key: vllm-moe-lora-bounds
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/fused_moe_lora_expert_bounds.py#L98-L145
  locator: vllm_metax/patch/bugfix/fused_moe_lora_expert_bounds.py
  role: implementation
- key: vllm-moe-lora-args
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/fused_moe_lora_expert_bounds.py#L58-L67
  locator: vllm_metax/patch/bugfix/fused_moe_lora_expert_bounds.py
  role: implementation
- key: vllm-routed-scales
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/routed_experts_fused_weight_fix.py#L5-L35
  locator: vllm_metax/patch/bugfix/routed_experts_fused_weight_fix.py
  role: implementation
- key: vllm-parallel-state
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/parallel_state.py#L17-L28
  locator: vllm_metax/patch/bugfix/parallel_state.py
  role: implementation
- key: vllm-int8-moe-config
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/int8_w8a8/int8_moe_config.py#L12-L55
  locator: vllm_metax/patch/bugfix/int8_w8a8/int8_moe_config.py
  role: implementation
- key: mop-hgemm-common
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/Hgemm_common.cuh#L80-L96
  locator: op/vllm/quantization/gptq/Hgemm_common.cuh
  role: implementation
- key: mop-kernel-utils
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/utils.cuh#L140-L155
  locator: kernel/utils.cuh
  role: implementation
- key: mop-hgemm-gptq-sts
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L1164-L1194
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: mop-hgemm-gptq-barrier
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L1408-L1440
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: mop-indexer
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/indexer_norm_rope.cu#L120-L155
  locator: op/indexer_norm_rope.cu
  role: implementation
- key: mop-topk-pdl
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/moe/topk_softplus_sqrt_kernels.cu#L202-L222
  locator: op/vllm/moe/topk_softplus_sqrt_kernels.cu
  role: implementation
- key: mop-triton-unified
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_unified_attention.py#L1333-L1347
  locator: mcoplib/triton_unified_attention.py
  role: implementation
- key: mop-hadamard
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/hadamard_transform_cuda.cu#L39-L45
  locator: op/vllm/quantization/hadamard_transform_cuda.cu
  role: implementation
- key: mop-minimax-volatile
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/minimax_reduce_rms_kernel.cu#L140-L144
  locator: op/vllm/minimax_reduce_rms_kernel.cu
  role: implementation
- key: mop-fused-hc-head
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/elementwise/fused_hc_head.cu#L256-L288
  locator: op/sglang/csrc/elementwise/fused_hc_head.cu
  role: implementation
- key: mop-mhc-arch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/mhc_pre_big_fuse_kernel.cuh#L345-L367
  locator: op/mhc_pre_big_fuse_kernel.cuh
  role: implementation
- key: mop-chunk-gdn-arch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L44-L51
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: mop-ln-warp64
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/layernorm_kernels.cu#L134-L140
  locator: op/vllm/layernorm_kernels.cu
  role: implementation
- key: mop-ln-warp64-reduce
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/layernorm_kernels.cu#L184-L190
  locator: op/vllm/layernorm_kernels.cu
  role: implementation
- key: mop-topk-smem
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/topk.cu#L43-L65
  locator: op/vllm/topk.cu
  role: implementation
- key: mop-act-align
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/activation_kernels.cu#L636-L645
  locator: op/vllm/activation_kernels.cu
  role: implementation
- key: fa-fwd-dispatch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h#L304-L314
  locator: csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h
  role: implementation
- key: fa-fwd-dispatch-512
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h#L537-L545
  locator: csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h
  role: implementation
- key: fa-bwd-dispatch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_bwd_dispatch_template.h#L58-L78
  locator: csrc/flash_attn/flash_dispatch/flash_bwd_dispatch_template.h
  role: implementation
- key: fa-fwd-launch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h#L17-L46
  locator: csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h
  role: implementation
- key: fa-fwd-launch-attr
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h#L81-L87
  locator: csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h
  role: implementation
- key: fa-api-arch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_api/flash_api_fwd.cpp#L203-L237
  locator: csrc/flash_attn/flash_api/flash_api_fwd.cpp
  role: implementation
- key: fa-kvcache-arch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp#L262-L271
  locator: csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp
  role: implementation
- key: fa-global-fwd
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_global/flash_fwd_global.h#L1-L21
  locator: csrc/flash_attn/flash_global/flash_fwd_global.h
  role: implementation
- key: mla-arch
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_api/flash_api.cpp#L27-L49
  locator: csrc/flash_api/flash_api.cpp
  role: implementation
- key: mla-unsupported
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_api/flash_api.cpp#L68-L93
  locator: csrc/flash_api/flash_api.cpp
  role: implementation
- key: pt-cudagraph-maca
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/cuda/CUDAGraph.cpp#L101-L112
  locator: aten/src/ATen/cuda/CUDAGraph.cpp
  role: implementation
- key: pt-cudagraph-version
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/cuda/CUDAGraph.cpp#L178-L248
  locator: aten/src/ATen/cuda/CUDAGraph.cpp
  role: implementation
- key: pt-alloc-maca-policy
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDACachingAllocator.cpp#L66-L71
  locator: c10/cuda/CUDACachingAllocator.cpp
  role: implementation
- key: pt-alloc-maca-oom
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDACachingAllocator.cpp#L1450-L1476
  locator: c10/cuda/CUDACachingAllocator.cpp
  role: implementation
- key: pt-alloc-config-maca
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDAAllocatorConfig.cpp#L8-L24
  locator: c10/cuda/CUDAAllocatorConfig.cpp
  role: implementation
- key: pt-alloc-config-expand
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDAAllocatorConfig.cpp#L112-L122
  locator: c10/cuda/CUDAAllocatorConfig.cpp
  role: implementation
- key: pt-driver-api
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/driver_api.cpp#L13-L27
  locator: c10/cuda/driver_api.cpp
  role: implementation
- key: pt-misc
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDAMiscFunctions.cpp#L31-L55
  locator: c10/cuda/CUDAMiscFunctions.cpp
  role: implementation
- key: pt-stream-pool
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDAStream.cpp#L13-L42
  locator: c10/cuda/CUDAStream.cpp
  role: implementation
- key: pt-symm-mem
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu#L402-L410
  locator: torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu
  role: implementation
- key: pt-async-alloc
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/c10/cuda/CUDAMallocAsyncAllocator.cpp#L76-L140
  locator: c10/cuda/CUDAMallocAsyncAllocator.cpp
  role: implementation
- key: sgl-toolchain
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/compile/toolchain.py#L160-L220
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py
  role: implementation
- key: sgl-dcp-maca
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py#L106-L127
  locator: python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py
  role: implementation
- key: sgl-dedup-maca
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/model_executor/runner_backend/cuda_graph_dedup_mixin.py#L303-L326
  locator: python/sglang/srt/model_executor/runner_backend/cuda_graph_dedup_mixin.py
  role: implementation
- key: sgl-breakable
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/model_executor/runner_backend_utils/breakable_cuda_graph/breakable_cuda_graph.py#L89-L100
  locator: python/sglang/srt/model_executor/runner_backend_utils/breakable_cuda_graph/breakable_cuda_graph.py
  role: implementation
aliases:
- maca operator anti patterns runbook
- wave64 warp32 porting regression
- maca smem 64k num stages overflow
- slot2 valu gvm bsm pipeline stall
- mxcc kernel triage keep elf mcsim
claims:
- id: wave64-warp32-assumptions
  kind: code
  section: wave64 与 32-lane 假设
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mop-ln-warp64
  - mop-ln-warp64-reduce
  - mop-act-align
  - pt-cudagraph-version
  locator: layernorm_kernels.cu#L134-L140; layernorm_kernels.cu#L184-L190; activation_kernels.cu#L636-L645
  note: mcoplib layernorm warp-per-row kernel 显式 constexpr WARP = 64、lane = threadIdx.x & (WARP-1)，用 offset=WARP>>1 的 6 步 __shfl_xor_sync(0xffffffffffffffffULL, ...) 做 64-lane 归约；这与 32-lane 掩码 0xffffffff 不兼容（32 位截断会丢 lane 32..63）。既有 C500 实测观测记录 64-lane ballot 0x8000000100000001 与 32 位截断 0x00000001、6 步 shuffle 求和 3.0（observations/c500-knowledge-merge-verification-20261224）。向量化路径还依赖 16-byte 对齐/d 为 VEC 倍数，否则必须 scalar fallback（activation_kernels.cu:639-641）。
- id: smem-64k-and-num-stages
  kind: code
  section: 64 KiB 共享内存与 num_stages 膨胀
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-moe-lora-shmem
  - vllm-chunk-delta-h
  - vllm-kda
  - fa-fwd-launch
  - fa-fwd-launch-attr
  - mop-topk-smem
  locator: fused_moe_lora_shmem.py#L8-L64; chunk_delta_h.py#L46-L49; kda.py#L18-L22; flash_fwd_launch_template.h#L17-L46; topk.cu#L43-L65
  note: vLLM-metax fused_moe_lora_shmem 注释：get_max_shared_memory_bytes 读 driver opt-in（98304 B）但 Triton launch 按真实 65536 B/block 校验，导致 upstream num_stages=3 分支不触发、profile_run 报 OutOfResources；patch 将报告值降到 shared_memory_per_block（回退 64*1024）并把 one-shot 降为 2-stage。chunk_delta_h patch 把 autotune num_stages 限为 [1]（注释 Single-stage launches fit MACA shared memory）。kda patch 把 num_warps 限为 [2,4,8,16]（去掉 upstream 32-warp）。flashattn fwd 在 smem_size>=32 KiB 时 cudaFuncSetAttribute(MaxDynamicSharedMemorySize, smem_size)，xcore1500 另有独立 smem size 计算。mcoplib topk 显式按 max_smem_per_block>=144 KiB / kFilteredTopKMinSmem(约 60 KiB) 分支选择 fallback。
- id: slot2-valu-saturation
  kind: doc
  section: Slot-2 VALU 饱和与 MMA 吞吐
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mop-hgemm-gptq-barrier
  - mop-fused-hc-head
  - mop-mhc-arch
  locator: hgemm_gptq.h#L1408-L1440; fused_hc_head.cu#L256-L288; mhc_pre_big_fuse_kernel.cuh#L345-L367
  note: 既有硬件卡（source-reported，未在本卡复测）记录 C500/C550 每 AP 5 个 issue slot，MMA 与 vector ALU 共用 slot 2，elementwise/dequant/地址/转换指令变密会抢 MMA 发射。固定源码里可见这种交织：gptq loading_manager 在 k-loop 中交错 on_dequant/lds_a/matmul 并以 barrier_bsm 同步；fused_hc_head 与 mhc_pre 按 C500/xcore1000/xcore1008 做专门 shape/tile/shared 布局优化。排障应做「去掉向量/dequant 指令」A/B 看 MMA 周期是否恢复，不要只看总耗时。
- id: gvm-bsm-pipeline-stalls
  kind: code
  section: GVM/BSM 队列与 sts 停顿
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mop-hgemm-common
  - mop-kernel-utils
  - mop-hgemm-gptq-sts
  - mop-hgemm-gptq-barrier
  - mop-indexer
  locator: Hgemm_common.cuh#L80-L96; utils.cuh#L140-L155; hgemm_gptq.h#L1164-L1194; indexer_norm_rope.cu#L120-L155
  note: mcoplib 以宏编码 arrive：arrive_gvmcnt(num)=__builtin_mxc_arrive(64+num)、arrive_bsmcnt(num)=__builtin_mxc_arrive(4096+128*num)、arrive_gvm_bsmcnt(gvm,bsm)=__builtin_mxc_arrive(4096|(128*bsm)|64|gvm)；barrier_bsm=__builtin_mxc_barrier_ex(1)。gptq kernel 在 sts_a 后立刻 barrier_bsm 再 lds_a(0)（并注释 sync threads for sts_a），k-loop 在 next_k 改变 gvm/bsm 地址前 barrier_bsm，注释 wait for the last 16 batches ready；indexer_norm_rope 按 local_head&7 决定 arrive_gvmcnt(4/0)。既有硬件卡记录 GVM 在途 <=12 正常/13-16 拥堵/>=17 严重、BSM 16 条两通道且连续 sts 不能每周期发射（memory-hierarchy / c500-constraints-cheatsheet，source-reported）。
- id: silent-wrong-answers-barrier-arrive-bf16
  kind: code
  section: 静默错误：缺少 barrier、arrive 编码与 BF16 漂移
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-moe-lora-bounds
  - vllm-routed-scales
  - vllm-parallel-state
  - vllm-rejection-clamps
  - mop-minimax-volatile
  - mop-hgemm-common
  - mop-hgemm-gptq-barrier
  - vllm-moe-lora-args
  locator: fused_moe_lora_expert_bounds.py#L98-L145; routed_experts_fused_weight_fix.py#L5-L35; rejection_sample.py#L84-L102; minimax_reduce_rms_kernel.cu#L140-L144
  note: 真实错解来源包括：expert_id 只查下界未查上界（fused_moe_lora_expert_bounds 增加 expert_id>=0 && expert_id<NUM_EXPERTS，并把 rank 越界 lane clamp 到 row 0 防读下一 expert 内存）；transposed fused MoE checkpoint 的 per-channel scale 轴位置错（routed_experts 修复 [E,1,N] -> [E,N,1]）；rejection sampler RESAMPLE_BLOCK_SIZE=1024 间歇内存违规与 MC3-15766 clamp（num_logits/max_num_reqs 边界）；MACA ptx2cpp 把 volatile int + int->float 转换破坏 -0.0 哨兵（minimax_reduce_rms 改用 bit-preserving float volatile load）；gptq 在地址切换前必须 barrier_bsm 等最后 16 batches；barrier/arrive 编码 64+n 与 4096+128*num 不能混用。vLLM 还全局禁用 PP all-gather 优化以规避 MACA send/recv 陷阱（parallel_state.py），且低精度路径需在更高精度累加后再转回（triton_fused_moe fp32 accumulator）。
- id: mxcc-compile-runtime-triage
  kind: code
  section: mxcc 编译期与运行时分诊
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mop-hadamard
  - mop-topk-pdl
  - mop-triton-unified
  - vllm-rejection
  - pt-misc
  - sgl-toolchain
  - sgl-dcp-maca
  locator: hadamard_transform_cuda.cu#L39-L45; topk_softplus_sqrt_kernels.cu#L202-L222; triton_unified_attention.py#L1333-L1347; toolchain.py#L160-L220; dcp_peer_merge_maca.py#L106-L127
  note: mxcc 拒绝 raw PTX 内联汇编与 64-bit l asm 约束，hadamard 改为 portable C++（保留原实现给其他平台）；PDL (programmatic stream serialization) 是 SM90+ 属性，C500/major<9 上 runtime 以 cudaErrorInvalidConfiguration 拒绝，topk 仅 major>=9 挂 attribute；MACA Triton 不支持 TMA，triton_unified_attention 对 use_td=True 直接 NotImplementedError；SGLang JIT 在 MACA 加 -include sgl_kernel/maca_compat.h 并链接 -lruntime_cu；DCP peer merge 用 mxcc -x maca --offload-arch=xcore1610 -O3 -fPIC -shared ... -lmcruntime 预编译并按源码+编译器哈希缓存；mcPytorch 用 MACA_LAUNCH_BLOCKING 环境变量控制异步错误提示（CUDAMiscFunctions.cpp:33-49）。
- id: arch-gating-and-maca-workarounds
  kind: code
  section: 架构门控与兼容 workaround 回归
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-fwd-dispatch
  - fa-fwd-dispatch-512
  - fa-bwd-dispatch
  - fa-api-arch
  - fa-kvcache-arch
  - fa-global-fwd
  - mla-arch
  - mla-unsupported
  - mop-fused-hc-head
  - mop-mhc-arch
  - mop-chunk-gdn-arch
  - pt-cudagraph-maca
  - pt-cudagraph-version
  - pt-alloc-maca-policy
  - pt-alloc-maca-oom
  - pt-alloc-config-maca
  - pt-alloc-config-expand
  - pt-driver-api
  - pt-stream-pool
  - pt-symm-mem
  - pt-async-alloc
  - sgl-dedup-maca
  - sgl-breakable
  - vllm-int8-moe-config
  locator: flash_fwd_dispatch_template.h#L304-L314; flash_fwd_global.h#L1-L21; flash_api_fwd_kvcache.cpp#L262-L271; flash_api.cpp#L27-L49; CUDAGraph.cpp#L178-L248; CUDAAllocatorConfig.cpp#L112-L122
  note: xcore 门控必须与 offload-arch 一致：flash_fwd_global 在 __MACA_ARCH__==1000 才调 xcore1000 compute_attn、1500 才调 xcore1500；xcore1500 不支持 headdim 512 的 splitkv/普通 fwd（只打印错误返回）；flashattn API 对若干固定 shape 强制 split kernel 或 num_splits=1，S extra 仅 dprops.major==10；mcFlashMLA get_tile_size 按 arch>=1500 与 seqlen_q 选 block_m/block_n，明确不支持 sparse fp8/fp8 kv cache。MACA 兼容 workaround 分布很广：CUDAGraph 用 PYTORCH_DRIVER_VERSION（默认 11060）、PYTORCH_DISABLE_CUDAGRAPH_CAPTURE_ID_CHECK、<11040 强制 device sync；CUDACachingAllocator 有 PYTORCH_GRAPH_MEM_POLICY_DEFAULT 改 OOM 分支；CUDAAllocatorConfig 在 granularity!=2MiB 时关闭 expandable_segments；CUDAStream 支持 PYTORCH_CONFIG_STREAM_POOLS 改 3 个优先级池大小；driver_api 从 libruntime_cu.so/libmxsml.so dlsym；symm_mem 用 mcExtMallocWithFlags+IPC 且跳过 map_block；CUDAMallocAsync 不支持 IPC；SGLang dedup 在 is_maca() 返回 None、breakable 用 portable capture 查询；vLLM int8 W8A8 patch 补 gemm1_alpha/beta/clamp 透传。
---
# MACA 算子优化反模式与回归排障

**直接结论**：MACA 上「性能变差」与「结果偶发错」往往来自同一组结构性假设：把 32-lane warp 模型套到 wave64、把其他平台的 64 KiB 共享内存/流水级数当成通用、让向量/dequant 指令挤占与 MMA 共用的 slot 2、忽略 GVM/BSM 在途队列与 `sts` 串行化、以及在同步（barrier/arrive）和低精度累积上省步骤。排障顺序应是：**先固定环境与最小复现 → 用源码/编译证据排除门控与资源超限 → 再用整张量数值与 A/B 消融定位流水或同步问题**。硬件数值（slot 2、GVM≤12、BSM 16 条、wave64）为既有硬件卡 source-reported 口径；本文所有源码结论为固定快照审计，**未上机**。

## wave64 与 32-lane 假设

**症状**：移植/改写 reduce、scan、top-k、softmax 后，结果在低 32 lane 正确、高 32 lane 丢失或全 0；或出现死锁（某个 subwarp 等不到 mask 里的 lane）。

**源码正例**：`mcoplib` 的 warp-per-row RMSNorm 用 `constexpr int WARP = 64`、`lane = threadIdx.x & (WARP - 1)`，归约从 `offset = WARP >> 1` 做 6 步 `__shfl_xor_sync(0xffffffffffffffffULL, variance, offset)`（`mcoplib/op/vllm/layernorm_kernels.cu:134-140`、`mcoplib/op/vllm/layernorm_kernels.cu:184-190`）。既有 C500 实测观测：64-lane ballot 用 `0xffffffffffffffffULL` 得 `0x8000000100000001`，32 位截断只剩 `0x00000001`；65 元素行经 6 步 shuffle 求和为 3.0（[C500 观测](../../../metax/maca/guides/observations/c500-knowledge-merge-verification-20261224.md)）。

**排查步骤**：

1. 搜索 `__shfl_*_sync(0xffffffff,`、`__ballot_sync(0xffffffff,`、`threadIdx.x % 32`、`& 31`、硬编码 `warpSize=32`、按 32 分组的 subwarp 边界；确认目标是整 wave64 还是显式子 warp（例如 `mcoplib` minimax 的 `__shfl_xor_sync(FINAL_MASK, val, mask, 32)` 是显式 32 宽归约，需要与之匹配的 mask 与 lane 布局，见 `mcoplib/op/vllm/minimax_reduce_rms_kernel.cu:151-159`）。
2. 构造 lane 0、32、63 同时命中的谓词测试 ballot；构造跨 32/33/63 边界的归约；若使用 `__shfl_down_sync`，确认 offset 从 32 开始且覆盖 6 步。
3. 用 `volatile`/sentinel 检验高半 lane 是否从未被写；不要只看单点或均值。

**反模式**：直接沿用 32-lane 代码的 `0xffffffff`、`__ballot_sync` 32 位返回值、`lane < 32` 的早退。**退出条件**：64 lane 全覆盖测试通过，mask/shuffle 宽度与源语言语义一致。

## 64 KiB 共享内存与 num_stages 膨胀

**症状**：Triton `OutOfResources`、`cudaFuncSetAttribute` 失败、或增大 `num_stages`/tile 后编译通过但 launch 失败；或报告容量与实际 limit 不一致。

**源码证据**：

- `vLLM-metax/vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py:8-15` 注释：upstream 用 `get_max_shared_memory_bytes()` 读 driver opt-in 属性（98304 B），但 Triton launch 按真实 **65536 B/block** 校验，导致 upstream 的 `<68KB` 降 stage 分支不触发、kernel 保持 `num_stages=3` 并在 `profile_run` 报 `triton.runtime.errors.OutOfResources`；patch 将回报值改为 `shared_memory_per_block`（回退 `64*1024`）并把 one-shot 降到 2-stage（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py:31-64`）。
- `vLLM-metax/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py:46-49` 把 autotune `num_stages` 限为 `[1]`，注释「Single-stage launches fit MACA shared memory」。
- `vLLM-metax/vllm_metax/patch/bugfix/triton_support/kda.py:18-22` 去掉 upstream 32-warp 配置，`NUM_WARPS_AUTOTUNE = [2,4,8,16]`。
- C++ 侧：`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:17-32` 对 `smem_size >= 32*1024` 调 `cudaFuncSetAttribute(kernel, cudaFuncAttributeMaxDynamicSharedMemorySize, smem_size)`，并对 `xcore1500` 单独计算 KV/Q smem 大小；`mcoplib/op/vllm/topk.cu:43-65` 用 `max_smem_per_block >= 144 KiB` 与 `kFilteredTopKMinSmem` 分支选路径，不足时报错而非硬闯。

**排查步骤**：

1. 打印/记录：静态 shared、`cudaFuncSetAttribute` 传入值、Triton config 的 `num_stages`/`num_warps`/tile、以及设备 `sharedMemPerBlock` 与 `sharedMemPerBlockOptin`（区分两者！）。
2. 逐个降 `num_stages`、tile 大小或 `num_warps` 做 A/B，确认是否回到 limit 内；不要只改 driver opt-in。
3. 对 C++ kernel 检查 `kSmemSize`/mask smem 叠加（`flash_fwd_launch_template.h:21-26` 会在有 attn_mask 时把 `kSmemMaskSize` 加到 `smem_size`）。
4. 若必须用大 SMEM，记录 occupancy 代价并与 tile 收益对比；否则选 scalar fallback 或分块方案。

**反模式**：把 opt-in 属性当每 block 可用上限；盲目增大 `num_stages` 或 `num_warps`；忽略 attn_mask/dynamic smem 叠加。**退出条件**：所有目标 shape 无 SMEM launch 失败，资源与 occupancy 已记录。

## Slot-2 VALU 饱和与 MMA 吞吐

**硬件背景（source-reported）**：C500/C550 每 AP 5 个 issue slot，**MMA 与 vector ALU 共用 slot 2**（[maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)、[c500-constraints-cheatsheet](../../../metax/hardware/guides/c500-constraints-cheatsheet.md)）。

**源码形态**：高性能 kernel 会把 dequant/地址/搬运与 MMA 交织以隐藏延迟，例如 `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1424-1439` 在 `k_idx` 循环里交错 `on_dequant`、`lds_a`、`matmul`；`mcoplib/op/sglang/csrc/elementwise/fused_hc_head.cu:256-288` 与 `mcoplib/op/mhc_pre_big_fuse_kernel.cuh:345-367` 则按 C500/xcore1000/xcore1008 做专门 shape/tile/shared 布局。**当 elementwise/dequant/类型转换/地址计算过多时，它们会与 MMA 争 slot 2**，表现为 MMA 周期占比下降、总周期不降。

**排查步骤**：

1. 先用 profiler/trace 区分「总指令数增加」与「MMA 发射被挤出」；看 MMA 类周期与 vector/ALU 类指令比例。
2. 做消融：临时移除或简化 dequant/activation/边界分支（保持结果合同或对比参考），观察 MMA 吞吐/周期是否恢复。
3. 把可合并的标量地址计算/转换改为向量化或移到 MMA 前后；减少每元素重复转换；确认没有编译器因分支把 vector ALU 路径放大。
4. 跨 arch 比较前确认目标镜像（xcore1000 与 xcore1500 的 smem/tile 行为不同，见下节），不要把一处调优参数直接套到另一处。

**反模式**：只优化 elementwise 单点、却让它抢占 MMA 发射；或只看总耗时下降就认为 MMA 变快。**退出条件**：A/B 证明向量指令减少与 MMA 吞吐恢复相关，且整张量正确。

## GVM/BSM 队列与 sts 停顿

**硬件背景（source-reported）**：GVM buffer 在途访存 ≤12 正常、13-16 拥堵、≥17 严重；BSM 16 条、两通道（PEU0/1 与 PEU2/3），4 PEU 连续 4 条即占满通道，`sts` 不能连续 cycle 发射；partial write 触发 128B RMW，CycleTrace 中 GVM Store→Arrive >600ns 是信号（[memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)、[c500-constraints-cheatsheet](../../../metax/hardware/guides/c500-constraints-cheatsheet.md)）。

**源码证据**：

- arrive 编码：`arrive_gvmcnt(num) = __builtin_mxc_arrive(64 + num)`、`arrive_bsmcnt(num) = __builtin_mxc_arrive(4096 + 128 * num)`、`arrive_gvm_bsmcnt(gvm, bsm) = __builtin_mxc_arrive(4096 | (128 * bsm) | 64 | gvm)`，`barrier_bsm = __builtin_mxc_barrier_ex(1)`（`mcoplib/op/vllm/quantization/gptq/Hgemm_common.cuh:89-96`、`mcoplib/kernel/utils.cuh:147-152`）。
- gptq：`sts_a()` 之后立刻 `barrier_bsm; // sync threads for sts_a` 再 `lds_a(0)`（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1164-1194`）；k-loop 在 `next_k()` 修改 gvm/bsm 地址前 `barrier_bsm; // wait for the last 16 batches ready, because of k_idx will change`（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1408-1440`）。
- `indexer_norm_rope` 按 `(local_head & 7) == 0` 选择 `arrive_gvmcnt(4)` 或 `arrive_gvmcnt(0)`，最后统一 `arrive_gvmcnt(0)`（`mcoplib/op/indexer_norm_rope.cu:120-155`）。

**排查步骤**：

1. 统计热点循环中在途 GVM 指令数与 load/store 粒度（宽指令 b64/b128 可减少条数）；确认没有无谓的 32-bit 分散访问。
2. 检查所有 `sts` 是否被连续发射或与 MMA/lds 交错不足；确认 `barrier_bsm` 覆盖所有 batch 写入后再切换地址或 `lds`。
3. 检查 `arrive_gvmcnt`/`arrive_bsmcnt` 的编码是否与 barrier 等待语义匹配（64+n vs 4096+128*num），不要混用其他编码。
4. 用 CycleTrace 观察 GVM Store→Arrive 延迟与 BSM/ARRIVE 事件，而非只看 wall time。

**反模式**：删除 `barrier_bsm` 换性能；把 `arrive` 编码简化成固定值；用连续 `sts` 堆满 BSM；不做宽指令合并。**退出条件**：无同步/地址切换竞态，GVM/BSM 指标未越过拥堵阈值，性能收益在基线与噪声带内可重复。

## 静默错误：缺少 barrier、arrive 编码与 BF16 漂移

**症状**：`Status success`、无异常，但整张量错、偶发 NaN、跨 tile/跨 rank 错位，或只在特定 batch/rank/dtype 出现。

**真实源码修复清单**：

| 问题 | 源码证据 | 排查要点 |
|---|---|---|
| expert_id 只查下界未查上界 | `vLLM-metax/vllm_metax/patch/bugfix/fused_moe_lora_expert_bounds.py:98-145`（`valid = valid & (expert_id >= 0) & (expert_id < NUM_EXPERTS)`；rank 越界 lane 用 `safe_offs_r = tl.where(rank_mask, offs_r, 0)` 防读下一 expert 内存） | 传越界 expert_id / 非对齐 rank，断言不越界读 |
| transposed fused MoE per-channel scale 轴位置 | `vLLM-metax/vllm_metax/patch/bugfix/routed_experts_fused_weight_fix.py:5-35`（`[E,1,N]` 错位，需 `[E,N,1]`，BLOCK scale 不可动） | 检查 checkpoint 布局与 scale shape，对比加载后权重 |
| PP all-gather 优化触发 MACA send/recv 陷阱 | `vLLM-metax/vllm_metax/patch/bugfix/parallel_state.py:17-28`（`_should_use_all_gather` 恒 False） | 跨卡输出不一致时先确认是否走该路径 |
| rejection sampler 1024 block 内存违规与 MC3-15766 clamp | `vLLM-metax/vllm_metax/patch/bugfix/triton_support/rejection_sample.py:10-32`、`/home`（参数 clamp 见同文件 `84-102`） | MTP 场景降 block 到 512 复验，检查 logits/req 索引边界 |
| ptx2cpp volatile int + int->float 破坏 -0.0 哨兵 | `mcoplib/op/vllm/minimax_reduce_rms_kernel.cu:140-144` | 用 bit-preserving float volatile load，检查 -0.0/NaN 哨兵 |
| gptq 地址切换前缺 barrier_bsm | `mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:1408-1440` | 地址/阶段切换前必须等最后 16 batches |
| arrive/barrier 编码错配 | `mcoplib/op/vllm/quantization/gptq/Hgemm_common.cuh:89-96` | 核对 64+n / 4096+128*num / `barrier_bsm` 语义 |
| 低精度累加漂移 | `mcoplib/mcoplib/triton_fused_moe.py:228-234`（fp32 accumulator 后再转回） | 对比 FP32/高精度参考；检查每步是否提前转低精度 |

**通用步骤**：整张量 FP32 参考（不只单点/cosine）；对可选输入与 padding 区填 NaN/sentinel；核对 barrier/arrive 配对；检查 BF16/FP16/FP8 累积与舍入（含 `rms_packed_result` 的正零语义，`mcoplib/op/vllm/layernorm_kernels.cu:110-120`）；详见 [静默错误答案](silent-wrong-answer.md) 与 [算子边界语义](../guides/operator-empty-tensor-ragged-and-boundary-semantics.md)。

**反模式**：用放宽容差掩盖错行；把异常当驱动问题；跳过 `MACA_LAUNCH_BLOCKING=1` 定位异步错误。**退出条件**：整张量+边界+哨兵测试通过，同步与精度路径有可复查修复点。

## mxcc 编译期与运行时分诊

**症状类型**：编译失败（内联 PTX/asm、不支持属性）、寄存器 spill/本地内存、launch 期非法配置、运行时非法地址/NaN。

**源码级线索**：

1. **内联汇编/PTX 限制**：`mcoplib/op/vllm/quantization/hadamard_transform_cuda.cu:39-45` 注释：mxcc 只接受整数 asm 约束（`r`/`g`/`n`），assembler 不识别 PTX mnemonic；该算子改为 portable C++。遇到编译报 asm 约束/未知 PTX 时，先删内联 asm 改 C++/内置函数。
2. **不支持的 launch 属性**：`mcoplib/op/vllm/moe/topk_softplus_sqrt_kernels.cu:202-222` 注释：PDL 是 SM90+ 特性，C500（major<9）runtime 用 `cudaErrorInvalidConfiguration` 拒绝，因此只在 major>=9 挂 attribute。遇到 `cudaErrorInvalidConfiguration` 先查 `cudaLaunchAttribute*`/cluster 等新特性。
3. **Triton TMA**：`mcoplib/mcoplib/triton_unified_attention.py:1333-1347` 明确 MACA 不支持 TMA，`use_td=True` 直接抛 NotImplementedError，应走 pointer loads/stores。
4. **编译链与链接**：`sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:160-220` 在 MACA 加 `-include sgl_kernel/maca_compat.h` 并链接 `-L$MACA_PATH/lib -L$MACA_PATH/lib64 -lruntime_cu`；`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:106-127` 独立 native barrier 用 `mxcc -x maca --offload-arch=xcore1610 -O3 -fPIC -shared ... -I/opt/maca/include -L/opt/maca/lib -lmcruntime`，按源码+编译器路径哈希缓存。
5. **同步调试开关**：`mcPytorch/c10/cuda/CUDAMiscFunctions.cpp:31-55` 支持 `MACA_LAUNCH_BLOCKING`（与 `CUDA_LAUNCH_BLOCKING` 并列）让 kernel 错误在同步点暴露；定位异步非法访问时开启。
6. **最小化与隔离**：`vLLM-metax/vllm_metax/patch/bugfix/triton_support/rejection_sample.py:10-32` 的过程说明「降低 block size 到 512 后稳定」；同理，可逐步缩小 grid/block/shape/tile，把 NaN 或非法访问二分到单 kernel/单 warp。

**建议分诊顺序**：

1. 记录 `mxcc --version`、`--offload-arch`、`-x maca`、宏（`__MACA_ARCH__`/`USE_MACA`）、链接库与设备 `mx-smi`/属性；确认是否命中错误的 arch 镜像。
2. 编译期：看完整日志与错误位置；检查 shared/register/spill（`--launch_bounds__`、`ld.local`/`st.local` 迹象见 [mxcc 编译与 spill 诊断](../guides/mxcc-compiler-flags-llvm-passes-and-spill-diagnosis.md)）；保留中间产物并用 ELF/反汇编/lineinfo 定位（工具与选项见 [mxcc CLI](../guides/mxcc-cli-options-and-device-link.md)）；可先上 [mcsim](../guides/mcsim-simulator.md) 做短 kernel 复现。
3. 运行期：`MACA_LAUNCH_BLOCKING=1` 或等价同步；单 shape/单 stream/单 rank；用 sentinel 区分「未写」与「写错」；二分 kernel 主体（注释/短路上半段）定位首个出错指令或分支。
4. 修复后回到目标硬件重跑整张量、边界与性能基线。

**反模式**：把 `__MACA_ARCH__>=890` 的 fp8 转换 fallback 直接当正确实现（`mcoplib/op/vllm/fused_minimax_m3_qknorm_rope_kv_insert_kernel.cu:361-378` 注释记录该 fallback 对 normal code 返回 inf，只能软件解码）；在未确认 arch 镜像前套用另一架构的 tile/smem 参数；用 `-Xptxas -v` 式假设代替实际 mxcc 输出。**退出条件**：编译/launch 通过，spill/本地内存与非法访问消除，最小复现与整张量回归均通过。

## 架构门控与兼容 workaround 回归

**xcore 门控**：

- `flashattn/csrc/flash_attn/flash_global/flash_fwd_global.h:1-21`：`if constexpr (arch == Arch::xcore1000)` 内再 `#if __MACA_ARCH__ == 1000` 调 xcore1000；`arch == xcore1500` 内 `#if __MACA_ARCH__ == 1500` 调 xcore1500——**编译镜像与运行 arch 必须匹配，否则 kernel 是空函数**。
- `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:304-314` 与 `:537-545`：xcore1500 的 splitkv/普通 fwd 明确不支持 headdim 512（打印错误并返回）；`flash_bwd_dispatch_template.h:58-78` 按 shape/deterministic 选 block 配置（如 `seqlen_k==8192 && seqlen_q==8192` 走 32x128_512）。
- `flashattn/csrc/flash_attn/flash_api/flash_api_fwd.cpp:203-237`：S extra 仅 `dprops.major == 10`（xcore1000）且 head_dim 64；对 `d=80, seqlen_q=131/1024, seqlen_k=77` 等固定 shape 强制 split kernel 或 `num_splits=1`——这些是历史性能 workaround，修改 dispatch 时要回归。
- `flashattn/csrc/flash_attn/flash_api/flash_api_fwd_kvcache.cpp:262-271` 同样限制 S extra 为 major==10/head_dim64。
- `mcFlashMLA/csrc/flash_api/flash_api.cpp:27-49`：`get_tile_size` 在 `arch>=1500` 时 dense decode 只支持 `block_m=64, block_n=32`；`seqlen_q<64/32` 在 xcore1000 走不同 block；`flash_api.cpp:68-93` 明确 sparse fp8 与 fp8 KV cache 不支持。
- `mcoplib/op/sglang/csrc/elementwise/fused_hc_head.cu:256-288` 与 `mcoplib/op/mhc_pre_big_fuse_kernel.cuh:345-367`：C500 优化只在 `xcore1000`/`xcore1008` 且 `props->name == "MetaX C500"` 启用，其他 arch 保留基线；`mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-51` 以 `__MACA_ARCH__==1000 || ==1008` 标识 C500 device image。

**MACA 兼容 workaround 清单（改代码前确认是否仍在生效）**：

- `mcPytorch/aten/src/ATen/cuda/CUDAGraph.cpp:101-112`：`PYTORCH_DISABLE_CUDAGRAPH_CAPTURE_ID_CHECK`；`CUDAGraph.cpp:178-248`：`PYTORCH_DRIVER_VERSION`（默认 11060）、`<11040` replay 后 device sync。
- `mcPytorch/c10/cuda/CUDACachingAllocator.cpp:66-71` 与 `:1450-1476`：`PYTORCH_GRAPH_MEM_POLICY_DEFAULT` 切 OOM 释放策略。
- `mcPytorch/c10/cuda/CUDAAllocatorConfig.cpp:8-24` 与 `:112-122`：granularity != 2MiB 时关闭 expandable_segments。
- `mcPytorch/c10/cuda/CUDAStream.cpp:13-42`：`PYTORCH_CONFIG_STREAM_POOLS` 改 3 个优先级池大小（默认 {32,32,32}）。
- `mcPytorch/c10/cuda/driver_api.cpp:13-27`：MACA 从 `libruntime_cu.so` 与 `libmxsml.so` dlsym。
- `mcPytorch/torch/csrc/distributed/c10d/symm_mem/CUDASymmetricMemory.cu:402-410`：MACA 用 `mcExtMallocWithFlags(finegrained)` + `cudaIpcGetMemHandle`，不走 cuMemCreate/map_block。
- `mcPytorch/c10/cuda/CUDAMallocAsyncAllocator.cpp:76-140`：捕获期延迟释放非捕获 MallocAsync 指针；`shareIpcHandle` 不支持。
- `sglang/python/sglang/srt/model_executor/runner_backend/cuda_graph_dedup_mixin.py:303-326`：MACA 禁用 exec dedup；`breakable_cuda_graph.py:89-100`：MACA 用 portable capture 查询。
- `vLLM-metax/vllm_metax/patch/bugfix/int8_w8a8/int8_moe_config.py:12-55`：W8A8 补 SwiGLU alpha/beta/clamp 透传。

**退出条件**：每个 workaround 都有对应症状与复现；删除/升级前跑对应回归（capture、allocator、symm-mem、MoE、graph 捕获）并记录；禁止把 workaround 当永久架构事实。

## 反模式速查

| 反模式 | 典型症状 | 首选检查 |
|---|---|---|
| 32-lane mask/ballot/shuffle 套 wave64 | 高 32 lane 丢失、死锁 | 64-bit mask、lane 0..63 测试 |
| opt-in SMEM 当实际 limit | OutOfResources/launch fail | 65536 vs 98304、num_stages/num_warps |
| 向量/dequant 挤占 slot 2 | MMA 吞吐下降 | 去指令 A/B、MMA 周期占比 |
| GVM 堆积/连续 sts/缺 barrier_bsm | 流水停顿、错位 | 在途数、BSM 16 条、arrive 编码 |
| 省 barrier/arrive 或低精度提前转换 | 静默错解/NaN | 整张量 FP32 参考、哨兵、barrier 配对 |
| 忽略 arch 门控与 workaround | 空 kernel、非法配置、错误镜像 | `__MACA_ARCH__`、`--offload-arch`、环境开关 |

相关卡：[流水线停顿](pipeline-stalls.md)、[共享内存压力](shared-memory-pressure.md)、[静默错误答案](silent-wrong-answer.md)、[32-lane 反例](../guides/maca-wave-reduce-and-32lane-counterexamples.md)、[mxcc CLI](../guides/mxcc-cli-options-and-device-link.md)、[mcsim](../guides/mcsim-simulator.md)、[算子空张量/ragged 边界](../guides/operator-empty-tensor-ragged-and-boundary-semantics.md)、[mcGraph 捕获与重放](../../../runtime/maca/guides/mcgraph-capture-replay-update-and-cross-stream.md)。
