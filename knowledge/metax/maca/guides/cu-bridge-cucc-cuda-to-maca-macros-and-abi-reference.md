---
type: Guide
title: 'cu-bridge / cucc：CUDA→MACA 宏、头文件与运行时 ABI 迁移参考'
description: '固定源码 cu-bridge/cucc 迁移参考：__MACA_ARCH__ / __MACACC__ / __MXCC__ / __MACA__ / USE_MACA 与 __CUDA_ARCH__ 的分支差异；cucc 强制 include、头文件路径与 cuda*→mc* ABI 映射；不支持的 PTX（%laneid、cp.async、PDL、TMA、multimem、e2m1 cvt）及替代实现；32-lane 逻辑 warp 与 64-lane physical wave 的同步/掩码陷阱；FP8 解码内建缺陷与软件兜底；status draft，源码核验、未上机实测。'
tags:
- task.migration
- task.debugging
- task.lookup
- topic.compilation
- topic.runtime
- topic.architecture
- topic.tooling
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
- cu-bridge-cucc-maca-macro-abi
- cucc vs mxcc 宏与 ABI 对照
- MACA CUDA compatibility shim
- cu-bridge cuda to mc runtime mapping
- MACA __CUDA_ARCH__ __MACA_ARCH__ 分支
- MACA unsupported PTX fallback
- MACA 64 lane warp sync pitfall
- cucc fp8 intrinsic decode bug
- cu-bridge humming bridge ABI
- MACA launch bounds equation
sources:
- key: sgl-compat
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h#L1-L11
  locator: python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h
  role: header
- key: sgl-toolchain
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/compile/toolchain.py#L74-L109
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py
  role: implementation
- key: sgl-toolchain-flags
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/compile/toolchain.py#L184-L219
  locator: python/sglang/kernels/jit/utils/compile/toolchain.py
  role: implementation
- key: sgl-common
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/common.py#L55-L67
  locator: python/sglang/kernels/jit/utils/common.py
  role: implementation
- key: sgl-arch
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/arch.py#L26-L38
  locator: python/sglang/kernels/jit/utils/arch.py
  role: implementation
- key: sgl-arch-pdl
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/utils/arch.py#L172-L181
  locator: python/sglang/kernels/jit/utils/arch.py
  role: implementation
- key: sgl-utils
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh#L129-L193
  locator: python/sglang/kernels/jit/include/sgl_kernel/utils.cuh
  role: header
- key: sgl-concat
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/elementwise/concat_mla.cuh#L19-L73
  locator: python/sglang/kernels/jit/csrc/elementwise/concat_mla.cuh
  role: implementation
- key: sgl-humming-maca
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/maca.py#L15-L70
  locator: python/sglang/srt/layers/quantization/humming/maca.py
  role: implementation
- key: sgl-humming-install
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/maca.py#L100-L188
  locator: python/sglang/srt/layers/quantization/humming/maca.py
  role: implementation
- key: sgl-humming-config
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/maca.py#L191-L200
  locator: python/sglang/srt/layers/quantization/humming/maca.py
  role: implementation
- key: sgl-humming-launcher
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/launcher.py#L8-L40
  locator: python/sglang/srt/layers/quantization/humming/launcher.py
  role: implementation
- key: sgl-humming-headers
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/headers.py#L88-L128
  locator: python/sglang/srt/layers/quantization/humming/headers.py
  role: implementation
- key: sgl-humming-headers2
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/headers.py#L170-L204
  locator: python/sglang/srt/layers/quantization/humming/headers.py
  role: implementation
- key: sgl-dcp-rt
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py#L17-L28
  locator: python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py
  role: implementation
- key: sgl-dcp-native
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py#L106-L127
  locator: python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py
  role: implementation
- key: mcoplib-mnnvl
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/mnnvl_lamport.cuh#L314-L335
  locator: op/vllm/mnnvl_lamport.cuh
  role: implementation
- key: mcoplib-allgather
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/custom_all_gather_reduce_scatter.cuh#L55-L111
  locator: op/vllm/custom_all_gather_reduce_scatter.cuh
  role: implementation
- key: mcoplib-allgather2
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/custom_all_gather_reduce_scatter.cuh#L238-L336
  locator: op/vllm/custom_all_gather_reduce_scatter.cuh
  role: implementation
- key: mcoplib-cache
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/cache_kernels.cu#L1181-L1187
  locator: op/vllm/cache_kernels.cu
  role: implementation
- key: mcoplib-sdq
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L100-L113
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: mcoplib-sdq-mask
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L21-L35
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: mcoplib-fp8
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh#L57-L98
  locator: op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh
  role: implementation
- key: mcoplib-fp8b
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh#L350-L415
  locator: op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh
  role: implementation
- key: mcoplib-test-fp8
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/unit_test/test_convert_fp8.py#L47-L65
  locator: unit_test/test_convert_fp8.py
  role: example
- key: mctlass-h
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/mctlass.h#L33-L45
  locator: include/mctlass/mctlass.h
  role: header
- key: mctlass-h2
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/mctlass.h#L135-L192
  locator: include/mctlass/mctlass.h
  role: header
- key: mctlass-arch
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/arch.h#L42-L64
  locator: include/mctlass/arch/arch.h
  role: header
- key: mctlass-mem
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L44-L53
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: mctlass-mem2
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L550-L574
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: flashinfer-vendored-mctlass
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/mctlass/mctlass.h#L202-L239
  locator: 3rdparty/mcTlass/include/mctlass/mctlass.h
  role: header
- key: flashattn-copy-sm80
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/mctlass/include/cute/arch/copy_sm80.hpp#L37-L45
  locator: csrc/mctlass/include/cute/arch/copy_sm80.hpp
  role: header
- key: vllm-launch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/launch_bounds_utils.h#L1-L53
  locator: csrc/libtorch_stable/launch_bounds_utils.h
  role: header
- key: vllm-async
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/async_util.cuh#L22-L100
  locator: csrc/libtorch_stable/async_util.cuh
  role: header
- key: vllm-compat
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/core/cuda_compat.h#L1-L70
  locator: csrc/core/cuda_compat.h
  role: header
- key: vllm-router
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/fp32_router_gemm.cu#L113-L212
  locator: csrc/libtorch_stable/fp32_router_gemm.cu
  role: implementation
- key: vllm-topk
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/cooperative_topk.cu#L9-L130
  locator: csrc/libtorch_stable/cooperative_topk.cu
  role: implementation
- key: vllm-ptgq
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu#L401-L465
  locator: csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu
  role: implementation
- key: vllm-ptgq2
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu#L807-L840
  locator: csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu
  role: implementation
- key: vllm-kv
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/deepseek_v41/metax/ops/kv_cache_int8.py#L992-L1068
  locator: vllm_metax/models/deepseek_v41/metax/ops/kv_cache_int8.py
  role: implementation
- key: vllm-quant
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh#L14-L41
  locator: csrc/quantization/w8a8/fp8/metax/quant_utils.cuh
  role: implementation
- key: mcpytorch-ext
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/utils/cpp_extension.py#L138-L166
  locator: torch/utils/cpp_extension.py
  role: implementation
- key: mcpytorch-ext2
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/utils/cpp_extension.py#L1658-L1674
  locator: torch/utils/cpp_extension.py
  role: implementation
- key: mcpytorch-ext3
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/utils/cpp_extension.py#L3217-L3223
  locator: torch/utils/cpp_extension.py
  role: implementation
- key: mcpytorch-asm
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/cuda/AsmUtils.cuh#L15-L46
  locator: aten/src/ATen/cuda/AsmUtils.cuh
  role: header
- key: mcpytorch-macros
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/headeronly/macros/Macros.h#L261-L280
  locator: torch/headeronly/macros/Macros.h
  role: header
- key: mcpytorch-half
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/headeronly/util/Half.h#L437-L468
  locator: torch/headeronly/util/Half.h
  role: header
- key: mccl-device
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/include/device.h#L63-L70
  locator: src/include/device.h
  role: header
- key: mccl-common
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/common.h#L26-L34
  locator: src/device/common.h
  role: header
- key: mccl-enqueue
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/enqueue.cc#L80-L97
  locator: src/enqueue.cc
  role: implementation
- key: mccl-enqueue-ipc
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/enqueue.cc#L735-L748
  locator: src/enqueue.cc
  role: implementation
claims:
- id: c4-macro-contract
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sgl-utils
  - sgl-concat
  - mcoplib-mnnvl
  - mctlass-arch
  - mctlass-mem
  - mcpytorch-macros
  note: MACA 目标识别是多宏契约，__MACA_ARCH__/__MACACC__/__MXCC__/__MACA__/USE_MACA 各有覆盖范围；__CUDA_ARCH__ 在 cucc device pass 可被定义为 800，不能拿它判断 PDL/TMA/FP8；__laneid/__smid 也不可移植。
- id: c4-toolchain-abi
  kind: code
  section: cucc / cu-bridge 编译链与头文件 ABI 映射
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sgl-toolchain
  - sgl-toolchain-flags
  - sgl-common
  - sgl-arch
  - sgl-compat
  - mcpytorch-ext
  - mcpytorch-ext2
  - mcpytorch-ext3
  - sgl-dcp-rt
  - sgl-dcp-native
  - mccl-enqueue
  - mccl-enqueue-ipc
  - mctlass-h2
  note: cucc 通过 MACA_PATH 定位并由 cu-bridge 提供 nvcc 兼容路径，JIT 强制 include maca_compat.h 并链接 -lruntime_cu；cuda* 符号可机械映射到 mc*（MacaHandle 10xuint64、mcFuncSetAttribute、mcIpcOpenMemHandle、mcStream_t），但 launchEx/PDL/TMA 属性需要显式替代。
- id: c4-ptx-fallback
  kind: code
  section: 不支持的 PTX 与替代实现
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sgl-concat
  - sgl-humming-headers
  - sgl-humming-launcher
  - mctlass-mem2
  - flashattn-copy-sm80
  - vllm-async
  - vllm-router
  - vllm-topk
  - vllm-ptgq
  - vllm-ptgq2
  - vllm-kv
  - mcoplib-allgather
  note: MACA 不支持的 PTX 包括 %laneid、L1::no_allocate、prefetch、cp.async、PDL/launchEx、TMA/cluster/mbarrier、multimem 与 cvt e2m1x2；各仓库以 threadIdx 取模、同步 copy、chevron launch、纯 C++ fallback、__builtin_trap 或软件 RNE 替代，并伴随调度/缓存/可移植性代价。
- id: c4-warp-width
  kind: code
  section: 32-lane 逻辑 warp 与 64-lane physical wave 同步陷阱
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-cache
  - mcoplib-sdq-mask
  - mcoplib-sdq
  - mccl-device
  - mccl-common
  - flashinfer-vendored-mctlass
  - vllm-compat
  - sgl-utils
  - sgl-humming-headers2
  note: 逻辑 WARP_SIZE=32 与物理 64-lane wave 并存；__syncwarp() 默认 32-bit mask 覆盖不了 lanes 32-63，must use __syncthreads 或 64-bit FULL_MASK64/width=64；mccl 在 MXCC mixed 下明确 WARP_SIZE=64、NCCL_MAX_NTHREADS=512 且 __synclds 用 arrive/barrier。
- id: c4-fp8-intrinsic
  kind: code
  section: cucc / cu-bridge 编译链与头文件 ABI 映射
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-fp8
  - mcoplib-fp8b
  - mcoplib-test-fp8
  - vllm-quant
  note: __nv_cvt_fp8_to_halfraw 在 MACA 映射到 __maca_cvt_fp8_to_halfraw，其 __MACA_ARCH__>=890 分支在测试字节 0x46 上产出 inf；mcoplib 用软件 fp8_to_float 兜底，vLLM 侧为 E4M3 次正规数加 sign*mantissa*2^-9 修正。
- id: c4-launch-equation
  kind: code
  section: 硬件约束方程与执行流
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-launch
  - sgl-utils
  - mctlass-arch
  - mcpytorch-macros
  note: launch_bounds 以 VLLM_MAX_THREADS_PER_SM(arch) 与 VLLM_LAUNCH_BLOCKS_CAP=4 计算 blocks/SM；编译分 host/device 两遍，SGL_CUDA_ARCH 必须显式注入，__CUDA_ARCH__ 只在 device pass 有效；cucc 的 800 值会让针对 sm90+ 的 PTX 门控静默走旧分支。
---

# cu-bridge / cucc：CUDA→MACA 宏、头文件与运行时 ABI 迁移参考

本卡回答“把 CUDA 扩展/内核搬到 MACA 时，哪些宏可以判断目标、头文件和 `cuda*` 符号怎样落到 `mc*`、哪些 PTX 会被静默换掉或直接失败”。所有结论按固定 HEAD 的源码行给出；没有上机实测的运行时语义统一标为待验证，不把编译期替代实现当成等价性能路径。

## 核心结论

- **宏不是同义词**：`__MACA_ARCH__` 是数值目标（如 1000/1500/1600），`__MACACC__` 是 cucc 兼容编译态，`__MXCC__`/`__MACA__` 是 mxcc/设备编译态，`USE_MACA` 是工程构建开关；大量代码只检查其中一两个，跨文件搬运必须补齐所有分支，不能只看 `USE_MACA`。`sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:129-145` 用 `__MACACC__` 关闭 Hopper/Blackwell 能力，`sglang/python/sglang/kernels/jit/csrc/elementwise/concat_mla.cuh:19-30` 同时检查四个 MACA 宏后回退到 `threadIdx.x & 31`。
- **`__CUDA_ARCH__` 在 MACA 上是“CUDA 兼容值”，不是目标能力**：`mcoplib/op/vllm/mnnvl_lamport.cuh:314-335` 的注释明确写到 cucc 在 MACA device pass 把 `__CUDA_ARCH__` 定义为 `800`，于是 `>=900` 的 PTX 分支不选、`>=700` 的旧分支反而可能被选中；若该分支含 MACA 汇编不支持的约束或指令，必须像该文件一样用 `USE_MACA` 提前分流。判断 PDL、TMA、cluster、FP8 硬件转换时不能单独依赖 `__CUDA_ARCH__ >= 900/1000`。
- **cu-bridge 提供的是“CUDA 源兼容层”，不是 CUDA 语义等价层**：它把 `cuda*` 头文件/符号映射到 `mc*` 运行时，支持 `mcFuncSetAttribute`、`mcIpcOpenMemHandle`、`mcStream_t` 等，但 launch 属性（PDL、cluster）、TMA/mbarrier、cp.async、multimem、`%laneid`/`%smid` 都需要显式替代或拒绝。`sglang/python/sglang/srt/layers/quantization/humming/launcher.py:8-40` 直接禁用 TMA 与 cluster，`vLLM-metax/csrc/libtorch_stable/fp32_router_gemm.cu:181-212` 在 `USE_MACA` 下退回 chevron launch。
- **物理 wave 宽度是 32/64 并存的**：`vLLM-metax/csrc/core/cuda_compat.h:37` 与 `sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:152-155` 把逻辑 `WARP_SIZE` 固定为 32；但 `mcoplib/op/vllm/cache_kernels.cu:1181-1187` 记录了 MetaX 64-lane warp 下 `__syncwarp()` 默认 32-bit mask 漏掉 lanes 32-63 的真实错 token gather，修复是改用 `__syncthreads()`。任何跨 warp 同步、shuffle mask 与 subgroup 宽度都要按物理宽度重新审。
- **FP8 解码内建函数有版本化缺陷**：`mcoplib/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh:57-98` 说明 `__nv_cvt_fp8_to_halfraw` 在 MACA 落到 `common/maca_fp8.hpp` 后，`__MACA_ARCH__ >= 890` 分支把字节当整数送进 `__float2half` 导致非零码溢出为 inf；`mcoplib/unit_test/test_convert_fp8.py:47-65` 对字节 `0x46`（应为 3.5）做 xfail 探针。`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:14-41` 另外为 SDK 3.9.1.6 的 E4M3 次正规数解码做修正。

## 宏与编译期分支：谁代表 MACA 目标

先建立“宏 → 语义 → 现有代码/风险”的映射，再决定在内核里怎么写条件分支。下表的源码依据来自 `sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:129-193`、`sglang/python/sglang/kernels/jit/csrc/elementwise/concat_mla.cuh:19-73`、`mcTlass/include/mctlass/arch/arch.h:42-64`、`mcTlass/include/mctlass/mctlass.h:33-45`、`mcPytorch/torch/headeronly/macros/Macros.h:261-280`、`mcPytorch/torch/headeronly/util/Half.h:437-468` 与 `mcoplib/op/vllm/mnnvl_lamport.cuh:314-335`。

| 宏 | 出现位置/含义 | 典型判断 | 迁移结论与陷阱 |
|---|---|---|---|
| `__MACA_ARCH__` | MACA 数值架构（1000/1500/1600 等） | `#if defined(__MACA_ARCH__)` 或 `>=1600 && <1700` | 最像“真实目标架构”，可用于 FP8 打包、lds 转置等；但 host 侧不一定定义，且不同 SDK 数值需实测。 |
| `__MACACC__` | cucc/CUDA 兼容编译路径 | `#ifdef __MACACC__` 判 grid_constant、lane-id、Hopper 能力 | `sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:132-145` 在 `__MACACC__` 下把 Hopper/Blackwell 标志直接置 0；不是所有 mxcc AOT 也定义它。 |
| `__MXCC__` | mxcc 编译器标识 | `#if defined(__MXCC__) \|\| (defined(__clang__) && defined(__MACA__))` | `mcTlass/include/mctlass/arch/arch.h:42-64` 用它选 `__lane_id()`；与 `USE_MACA` 可能不同步。 |
| `__MACA__` | 设备/编译器环境标识 | 与 `__clang__` 联合判断 | 只在部分编译路径出现；单独用会漏掉 cucc 或 AOT。 |
| `USE_MACA` | 工程构建开关（CMake/扩展） | `#ifdef USE_MACA` 包住 NVIDIA-only launch/PTX | 适合在宿主/设备共同代码里整段排除 PDL、launchEx、multimem；但不会改变编译器已选的寄存器/头文件。 |
| `__CUDA_ARCH__` | CUDA 兼容架构值；cucc device pass 可为 800 | `#if __CUDA_ARCH__ >= 900` | **不可作为 MACA 能力判据**；`mnnvl_lamport.cuh:316-332` 即使不定义 `USE_MACA`，800 也会让旧 `red.release` 分支被编译，而该汇编在 MACA 不可用。 |
| `SGL_CUDA_ARCH` | sglang JIT 注入的数值（host+device 都可见） | `-DSGL_CUDA_ARCH=<major*100+minor*10>` | host/device 两遍一致；`sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:129-145` 用 static_assert 把 device 的 `__CUDA_ARCH__` 与它对齐，MACA 下则整体降级。 |

`mcPytorch/torch/headeronly/macros/Macros.h:261-280` 把 `__MACA_ARCH__` 与 `__CUDACC__` 并列作为 `C10_HOST_DEVICE` 的启用条件，同时仍用 `__CUDA_ARCH__ == 750/860/...` 推导 `CUDA_MAX_THREADS_PER_SM`；在 host pass 中 `__CUDA_ARCH__` 未定义会落到 `else` 的 2048。`mcPytorch/torch/headeronly/util/Half.h:437-468` 同样在 `__CUDA_ARCH__`、`__HIP_DEVICE_COMPILE__` 与 `__MACA_ARCH__` 任一成立时走 `__half_as_short(__float2half(...))`。这说明“设备分支”在 host pass 与 device pass 的可见性不同，宿主/设备共用函数不能用 `__CUDA_ARCH__` 做不一致的 ABI/返回类型选择。

`mcTlass/include/mctlass/arch/arch.h:42-64` 还有一个必须正视的缺口：`SmId()` 在 `__MXCC__` 分支把 PTX `mov.u32 %0, %%smid` 放进 `#if 0`，随后 `printf` 并返回未初始化的 `ret`；不要在生产内核调用该函数。`LaneId()` 已改成 `__lane_id()`，但 `__lane_id()` 的宽度/来源在不同 cucc 版本是否等价于 64-lane physical lane 仍需上机验证。

## cucc / cu-bridge 编译链与头文件 ABI 映射

### 编译链：从哪里找 cucc、强制包含什么、链接什么

1. **运行时识别**：`sglang/python/sglang/kernels/jit/utils/common.py:55-67` 的 `is_maca_runtime()` 只看 `torch.__version__` 是否包含小写 `metax`；这不是设备能力探测，CPU-only 的 metax 构建同样会命中，因此后续必须再检查 `torch.cuda.is_available()` 或实际设备名。
2. **MACA root / 编译器**：`sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:74-109` 先读 `MACA_PATH`，否则从 `device_compiler_path()` 的 `tools/cu-bridge/...` 反推 `parents[3]`，默认 `/opt/maca`；`device_compiler_path()` 在 metax 构建且 `$CUDA_HOME/bin/nvcc` 不存在时返回 `$CUDA_HOME/bin/cucc`。`mcPytorch/torch/utils/cpp_extension.py:82-86` 把 `MACA_HOME = os.getenv('MACA_PATH')`，并在 `_find_cuda_home()`（`mcPytorch/torch/utils/cpp_extension.py:138-166`）把 `$MACA_PATH/tools/cu-bridge` 作为 cu-bridge 的 `CUDA_HOME` 兜底；`_join_cuda_home()`（`mcPytorch/torch/utils/cpp_extension.py:3217-3223`）在 `USE_MACA` 且请求 `nvcc` 不存在时改用 `cucc`。
3. **强制 include 与 grid_constant 兼容**：`sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:184-190` 在 `is_maca_runtime()` 时给编译命令加 `-include sgl_kernel/maca_compat.h`。`sglang/python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h:1-11` 仅在 `__MACACC__` 且 `__grid_constant__`/`__has_attribute(grid_constant)` 都缺失时定义空宏 `#define __grid_constant__`；这是“抬进 cucc 的 ABI 等价物”，不是 NVIDIA grid constant 存储语义。
4. **头文件与链接**：`mcPytorch/torch/utils/cpp_extension.py:1658-1674` 在 `USE_MACA` 时把 `$MACA_HOME/include`、`mcr/mcblas/mcfft/mcsolver/mcdnn/common/mcsparse/mcrand/mckl/mcsml/mctx`、`include/thrust/detail`、`tools/cu-bridge/include` 以及 `ATen/native/cuda` 全部加入搜索路径；`sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:200-219` 在 MACA 设备代码链接时加 `-L$MACA_PATH/lib -L$MACA_PATH/lib64 -lruntime_cu`，而 DCP 的独立 native barrier（`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:106-127`）直接调 `mxcc -x maca --offload-arch=xcore1610 -O3 -fPIC -shared ... -L/opt/maca/lib -lmcruntime`。两条链接链（`-lruntime_cu` 与 `-lmcruntime`）都真实存在，不能假设一个 `-lmcruntime` 覆盖全部 JIT 扩展。

### 运行时 ABI：`cuda*` 到 `mc*` 的机械映射与例外

| CUDA 侧 | MACA / cu-bridge 侧 | 源码证据 | 语义边界 |
|---|---|---|---|
| `cudaFuncSetAttribute(fn, attr, val)` | `mcFuncSetAttribute(fn, mcFuncAttribute*, val)`；`mcFuncAttributePreferredSharedMemoryCarveout` | `mcTlass/include/mctlass/mctlass.h:135-143`、`mccl-nccl/src/enqueue.cc:80-97` | 属性枚举可能裁剪；`mcFuncAttributeMaxDynamicSharedMemorySize` 在 `mccl-nccl/src/enqueue.cc:93-96` 被注释掉，不能只凭宏名判断 shared memory carveout 生效。 |
| `cudaStream_t` / `cudaError_t` | `mcStream_t` / `mcError_t` | `mccl-nccl/src/include/device.h:63-70` 附近的设备接口与 `mccl-nccl/src/enqueue.cc:735-748` | 流句柄布局相同不等于 stream capture/PDL 可用；`sglang/python/sglang/kernels/jit/utils/arch.py:172-176` 对 MACA 直接禁用 PDL。 |
| `cudaIpcGetMemHandle` / `cudaIpcOpenMemHandle` / `cudaIpcCloseMemHandle` | `mcIpcGetMemHandle` / `mcIpcOpenMemHandle` / `mcIpcCloseMemHandle`；handle 为 10×`uint64` | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:17-28`、`mccl-nccl/src/enqueue.cc:735-748` | DCP 用 `ctypes.CDLL('/opt/maca/lib/libmcruntime.so')`，按 `spec.name.replace('cuda','mc',1)` 动态绑定，并对 IPC 两个函数重写 `argtypes`；直接复用 CUDA 的 64-byte/固定布局 handle 会错。 |
| `cudaMalloc`/`cudaFree`/`cudaGetDevice` | `mcMalloc`/`mcFree`/`mcGetDevice` 等 | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:90-104`、`mccl-nccl/src/enqueue.cc:80-97` | 同一个进程里 `/opt/maca/lib/libmcruntime.so` 与 torch 的 MACA 运行时必须版本匹配；`ctypes` 绑定的符号不做版本检查。 |
| `cudaLaunchKernelEx` + attrs | 无通用等价；`MacaDriver.cuLaunchKernelEx` 在 `config.numAttrs` 非零时抛 `NotImplementedError`，否则转 `cuLaunchKernel` | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:56-72`、`sglang/python/sglang/srt/layers/quantization/humming/launcher.py:28-40` | PDL、cluster、programmatic stream serialization 等 launch attr 不能静默传入；必须按 `USE_MACA` 走 chevron launch 或纯普通 launch。 |
| `nvcc -arch=...` | `cucc`/`mxcc`；`-x maca --offload-arch=xcore1610`；`-lruntime_cu`/`-lmcruntime` | `sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:184-219`、`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:106-127`、`mcPytorch/torch/utils/cpp_extension.py:3217-3223` | `--offload-arch=xcore1610` 是 DCP 固定实验值；不要把它当所有 C600U/cucc 版本通用值。 |

### FP8 内建转换的 ABI 陷阱

`__nv_cvt_fp8_to_halfraw` 在 CUDA 头文件里是硬件指令封装，但在 MACA 上被替换为 `__maca_cvt_fp8_to_halfraw`。`mcoplib/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh:57-98` 的注释指出：`__MACA_ARCH__ >= 890` 的路径把字节整数值喂给 `__float2half`，再把 16 位结果移位转回 half，导致所有非零码溢出到 inf。仓库因此实现了手写 `fp8_to_float()`：按 E4M3/E5M2 的符号、指数、尾数逐位解码，E4M3 只把 `0x7F/0xFF` 当 NaN，E5M2 则把全 1 指数按尾数区分 inf/NaN。`mcoplib/unit_test/test_convert_fp8.py:47-65` 用 `0x46`（3.5）做探针并在坏路径上 `pytest.xfail`。

写入方向同样有分支差异：`mcoplib/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh:350-415` 的 `scaled_vec_conversion<__nv_bfloat16, uint8_t>` 仍调用 `__maca_cvt_fp8_to_halfraw(a, __MACA_E4M3)` 后 `__float2bfloat16(tmp * scale)`，与同文件前面的软件解码注释并不完全一致；`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:14-41` 则只对 E4M3 次正规数做精确 `(a & 0x07) * 2^-9` 修正，并且只在 `ENABLE_FP8` 下编译。迁移时应先确认当前 SDK 的内建函数行为，再决定用软件解码还是内建路径；不能在未测版本上把两条路径混用。

## 不支持的 PTX 与替代实现

这一节把“源码里真实存在的替代”列成可查表。注意 `mcoplib` 等工程常以 `USE_MACA`/`__MACA_ARCH__` 包住旧 PTX，而 `vLLM` 工程常用 `!USE_MACA` 排除；缺少开关时，`__CUDA_ARCH__=800` 可能让 `#if __CUDA_ARCH__ >= 900` 为假、`>=700` 为真，行为与 NVIDIA 目标完全不同。

| PTX / CUDA 依赖 | 触发位置 | MACA 替代或门控 | 语义/性能代价 |
|---|---|---|---|
| `mov.u32 %0, %laneid` / `__laneid` | `sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:172-184`、`sglang/python/sglang/kernels/jit/csrc/elementwise/concat_mla.cuh:19-30` | `__MACACC__` 下 `get_lane_id()` 返回 `threadIdx.x % kNumThreads`；`concat_mla` 返回 `threadIdx.x & 31`；`mcTlass/include/mctlass/arch/arch.h:42-64` 用 `__lane_id()` | 依赖 `blockDim.x` 是 `kNumThreads` 倍数；`&31` 只代表 32-lane 逻辑组，不能当 64-lane physical lane。 |
| `%smid` | `mcTlass/include/mctlass/arch/arch.h:53-62` | `#if 0` 禁用，保留 `printf` 与未初始化返回 | 不可用于调度/负载均衡；调用即错误，应删除或换成运行时 API。 |
| `st.global.L1::no_allocate` / `ld.global.nc.L1::no_allocate` / `prefetch.global.L2` | `sglang/python/sglang/kernels/jit/csrc/elementwise/concat_mla.cuh:32-73` | 全部改普通 `*ptr = v` / `*ptr` / 空操作；`prefetch` 仅在非 MACA 宏下启用 | 失去 L1 bypass/L2 预取；对 write-once 或大流式张量可能增加 L1 污染，但语义不变。 |
| `cp.async.cg/ca.shared.global`、`commit_group`、`wait_group` | `mcTlass/include/mctlass/arch/memory_sm80.h:44-53`、`mcTlass/include/mctlass/arch/memory_sm80.h:550-574`、`vLLM-metax/csrc/libtorch_stable/async_util.cuh:22-100` | `MACA_CP_ASYNC_ACTIVATED` 置 0，fence/wait 为空操作；`async_util.cuh` 在 `USE_MACA` 下用同步 `int4`/`uint32`/`uint64` copy；`flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:37-45` 把 `CUTE_ARCH_CP_ASYNC_SM80_ENABLED` 用 `&& 0` 关闭 | 不再有异步拷贝流水线与 latency hiding；全局→共享拷贝变成同步读写，依赖它的多 stage GEMM 可能退化，需要重新设计循环顺序。`_vmov_cp_async` 仍声明为 `llvm.mxc.cp.async.global.to.shared`，但 `MACA_CP_ASYNC_ACTIVATED=0` 时不能假设 fence/wait 有效。 |
| PDL：`cudaGridDependencySynchronize` / `cudaTriggerProgrammaticLaunchCompletion` / `cudaLaunchKernelEx` | `vLLM-metax/csrc/libtorch_stable/fp32_router_gemm.cu:113-121`、`vLLM-metax/csrc/libtorch_stable/fp32_router_gemm.cu:181-212`、`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:401-465`、`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:807-840` | 设备侧 `__CUDA_ARCH__ >= 900 && !USE_MACA`；host 侧 `!USE_MACA` 才创建 `cudaLaunchConfig_t`/attr，否则 chevron `<<<...>>>`；`vLLM-metax/csrc/libtorch_stable/cooperative_topk.cu:9-130` 在 `USE_MACA` 下直接走 `top_k_per_row_decode` | 失去 programmatic dependent launch 的跨 kernel overlap；原本靠 PDL 隐藏 tail 的链式 kernel 变为普通串行 launch。`sglang/python/sglang/kernels/jit/utils/arch.py:172-181` 也把 MACA 的 `is_arch_support_pdl()` 固定为 false。 |
| TMA / cluster / mbarrier / stream-K（Humming） | `sglang/python/sglang/srt/layers/quantization/humming/headers.py:88-128`、`sglang/python/sglang/srt/layers/quantization/humming/headers.py:170-204`、`sglang/python/sglang/srt/layers/quantization/humming/launcher.py:8-40`、`sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-188` | unsupported 函数声明改为 `__attribute__((error("Unsupported Humming MACA pipeline feature")))` 或 `static_assert`；launcher 将 `CUtensorMap` 变成不透明占位并拒绝 TMA/cluster；`mbarrier_init_sync` 强制非 Cluster、`sync_part_threads` 强制 `S==T` 后 `__syncthreads()`；仅接受 W4A8/FP8、bf16 C、无 f16 accum、`num_threads % 64 == 0`、`num_stages == 2`、无 stream-K/TMA/mbarrier/warp_spec | 只支持受限的非 TMA、非 cluster、双 stage 路径；任何尝试启用 Humming 上游 TMA/cluster 配置都会在编译或 Python 检查阶段失败，不是静默降级。 |
| NVLS `multimem.*` / `red.async.release` | `mcoplib/op/vllm/custom_all_gather_reduce_scatter.cuh:55-111`、`mcoplib/op/vllm/custom_all_gather_reduce_scatter.cuh:238-336`、`mcoplib/op/vllm/mnnvl_lamport.cuh:314-335` | `multimem_load_reduce_16` 与 `store_multimem_lamport_payload` 在非 SM90 分支是 `__builtin_trap()`；`lamport_cta_arrive` 在 `__CUDA_ARCH__ >= 700` 分支退 `atomicAdd`（注释明确 MACA/sm80 不支持 red PTX）；`mnnvl_lamport.cuh` 在 `USE_MACA` 下用 `__threadfence(); atomicAdd(...)` 保持 release 语义 | 没有 NVLS 多播/链路归约；只能退化为本卡原子或 trap。若 host 没拦住、设备又走到 `__builtin_trap`，表现为 device trap 而非可恢复错误。 |
| `cvt.rn.satfinite.e2m1x2.f32` | `vLLM-metax/vllm_metax/models/deepseek_v41/metax/ops/kv_cache_int8.py:992-1068` | `_fp4_asm_default()` 在 `"metax" in torch.__version__.lower()` 时默认返回 False，改走 `_fp32x2_to_fp4x2_sw`：`_fp32_to_e2m1_nibble` 用 RNE 边界 `[0.25,0.75,1.25,1.75,2.5,3.5,5.0]` 逐项比较，偶低奇高打包；注释记录 Triton 3.6.0 / maca 3.8.x 含该 PTX 会在 `load_binary` 报 `"device kernel image is invalid"`；`MCOP_INDEXER_K_FP4_ASM=1\|0` 可强制 | 软件版在 `[-6,6]` 内与 PTX 位级一致（注释声明）；代价是多条比较/选择指令，且 `x < 0.0` 对 `-0.0` 不置符号位，极端负零码与硬件可能不同。 |

补充两个“不是 PTX 但同样属于 ABI/语义替代”的点：

- **bitfield 指令**：`mcPytorch/aten/src/ATen/cuda/AsmUtils.cuh:15-46` 在 `!defined(__CUDA_ARCH__) || defined(__MACA_ARCH__)` 时用软件移位/掩码，否则用 `bfe.u32`/`bfi.b32`；64 位版本同理（`mcPytorch/aten/src/ATen/cuda/AsmUtils.cuh:49-79`）。在 MACA 上这段通常走软件路径，不能按一条 `bfe` 估算成本。
- **向量类型/常量**：`McFlashInfer/3rdparty/mcTlass/include/mctlass/mctlass.h:202-239` 的 vendored 头把 `NumThreadsPerWarp` 设为 64，但 `canonical_warp_idx()` 仍用 `__shfl_sync(0xffffffff, ...)`；32-bit mask 与 64-lane 常量不匹配，属于需要上机验证的潜在同步/广播缺陷，而不是可依赖的 64-lane 语义。

## 32-lane 逻辑 warp 与 64-lane physical wave 同步陷阱

### 两个宽度必须分开建模

令 `L = threadIdx.x mod W_phys` 为 physical lane，`W_phys` 在 MACA 上可能是 64（C600U/C550 的 wave64 路径）也可能是 32（逻辑 CUDA 兼容路径或 C500 某些 kernel 约定）。逻辑代码里的 `WARP_SIZE` 常被固定为 32：

- `vLLM-metax/csrc/core/cuda_compat.h:1-70` 在非 MACA 分支定义 `WARP_SIZE 32`，并且 `VLLM_SHFL_*` 使用 `uint32_t(-1)` 掩码；
- `sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:152-155` 的 `kWarpThreads = 32u` 注释写“always 32 on NVIDIA/AMD GPUs”，没有表达 MACA 64-lane wave 的物理事实；
- `mccl-nccl/src/include/device.h:63-70` 在 `(__MC_PLATFORM_MXCC__ || __MCC__ || __MXCC__) && MN_MIXED` 时把 `WARP_SIZE` 定义为 64、`NCCL_MAX_NTHREADS` 定义为 512，其余为 32/640；`mccl-nccl/src/device/common.h:26-34` 在该 MXCC 分支把 `__syncwarp()` 直接定义为空，并用 `asm volatile("arrive 0x3000 \n barrier")` 实现 `__synclds()`。

因此同一个源文件在“逻辑 warp 32”与“物理 wave 64”之间存在三个独立风险：

1. **同步覆盖不全**：`__syncwarp()` 的默认 mask 是 32-bit（`0xffffffff`），在 64-lane wave 上只覆盖 lanes 0-31。`mcoplib/op/vllm/cache_kernels.cu:1181-1187` 的注释给出了真实后果：`batch_idx` 的共享内存读在 lanes 32-63 上竞态，`BLOCK_Y_SIZE==32`（`num_tokens>=512`）时出现错 token gather；修复是 block-wide `__syncthreads()`（带 shared-memory fence）。
2. **shuffle 分组错误**：`__shfl_sync(mask, v, src, width)` 的 `width=32` 把 64-lane wave 划成两个独立 32-lane 组，`src` 是组内索引；若意图是 64-lane 全波归约，必须 `width=64` 且 mask 用 `0xffffffffffffffffULL`。`mcoplib/op/scale_dynamic_quant.cu:33-35` 定义 `FULL_MASK64 0xffffffffffffffffULL`，`mcoplib/op/scale_dynamic_quant.cu:100-113` 的 `warpReduceMax64` 先用 `__shfl_down_sync_16(FULL_MASK64, v, i)`（i=8,4,2,1）在 16-lane 子组内求 max，再用 `__shfl_sync(FULL_MASK64, v, lane, 64)` 从 lanes 0/16/32/48 广播并合并，最后结果对所有 64 lane 有效；其数学式是
   `M = max( m0, m1, m2, m3 )`, `m_g = max_{j in group g} v_j`, `g in {0,1,2,3}`。
3. **block 线程数不整波**：`sglang/python/sglang/srt/layers/quantization/humming/maca.py:173-181` 要求 `num_threads % 64 == 0`，并禁止 stream-K/TMA/mbarrier/warp_spec；`sglang/python/sglang/srt/layers/quantization/humming/headers.py:170-204` 还把 `__shfl_xor_sync(0xffffffff, val, 4)` 改成 `__shfl_xor_sync(~0ULL, val, 4, 32)`，显式把逻辑组宽设 32。若只满足 `num_threads % 32 == 0`，尾巴上的 32 个线程会落在半个 wave，`__syncthreads` 之外的 warp 级语义会不确定。

### `__syncwarp` / `__synclds` 的替代边界

| 原语 | 在 MACA 上可用的形式 | 证据 | 注意 |
|---|---|---|---|
| `__syncwarp()` | 不要依赖默认 32-bit mask；改为 `__syncthreads()`，或显式 `__shfl_sync(0xffffffffffffffffULL, ...)`/`width=64` | `mcoplib/op/vllm/cache_kernels.cu:1181-1187`、`mcoplib/op/scale_dynamic_quant.cu:33-35` | 在 32-lane 逻辑路径也要确认 blockDim 与生成代码的 mask 类型一致；不要用 `0xffffffff` 混 64-lane。 |
| `__synclds()` | MXCC 分支为 `asm volatile("arrive 0x3000 \n barrier")`，非 MXCC 为 `s_waitcnt lgkmcnt(0) \n s_barrier` | `mccl-nccl/src/device/common.h:26-34` | 该实现依赖 MXCC/`MN_MIXED` 条件；跨编译器/非 mixed 配置时别名不同，不能把 `__synclds()` 当作通用 C++ 内存栅栏。 |
| 64-lane 归约 | 16-lane 子组 shuffle + 4 个组首广播；或 `width=64` 全波版本 | `mcoplib/op/scale_dynamic_quant.cu:100-113` | 若输入 `v` 只在部分 lane 有效，先在子组内用中性元填充；`__shfl_down_sync_16` 的语义是 16-lane 组，不是半波 32。 |

## 硬件约束方程与执行流

### 编译两遍与宏可见性

```
CUDA-style source (.cu/.cuh)
        │
        ├─ host pass:  __CUDA_ARCH__ 未定义；__MACA_ARCH__/__MACACC__ 可能由 cucc 头文件决定
        │    ├─ SGL_CUDA_ARCH 来自 -DSGL_CUDA_ARCH=...（host/device 都可见）
        │    ├─ USE_MACA 来自构建系统
        │    └─ cuda* 声明 → cu-bridge 头；运行符号 → mc* / libmcruntime
        │
        └─ device pass: cucc 兼容层把 __CUDA_ARCH__ 设为 800（mnnvl 注释记录）
             ├─ __MACA_ARCH__ = 目标数值（xcore1000/1500/1600 等；由 --offload-arch 决定）
             ├─ __MACACC__ / __MXCC__ / __MACA__ 由编译器路径决定
             ├─ cp.async / %laneid / PDL → 被 #if 排除或替换
             └─ link: -lruntime_cu（sglang JIT）或 -lmcruntime（独立 mxcc/DCP）
```

源码证据：host/device 可见性见 `sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:129-145`（`SGL_CUDA_ARCH` 两遍都有，`__CUDA_ARCH__` 只有 device pass）；`mcoplib/op/vllm/mnnvl_lamport.cuh:314-335` 给出 800；`sglang/python/sglang/kernels/jit/utils/compile/toolchain.py:184-219` 给出 force-include 与 `-lruntime_cu`；`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:106-127` 给出 `-lmcruntime`。

### launch_bounds 与线程/块预算

`vLLM-metax/csrc/libtorch_stable/launch_bounds_utils.h:11-53` 的编译期模型是：

```
T_max(arch) = 1024   if __CUDA_ARCH__ == 750
            = 1536   if __CUDA_ARCH__ in {860,870,890,1010,1100,1200,1210}
            = 2048   otherwise (including __CUDA_ARCH__ == 800)
            = 2048   if !defined(__CUDA_ARCH__)   // host pass
blocks_per_sm(block_threads) = min(VLLM_LAUNCH_BLOCKS_CAP=4,
                                  floor(T_max / block_threads))
```

`vllm_runtime_blocks_per_sm()`（`vLLM-metax/csrc/libtorch_stable/launch_bounds_utils.h:55-63`）在运行时用 `cudaDevAttrMaxThreadsPerMultiProcessor` 读取真实上限，再用同样的 `min(4, floor(...))`。迁移时要注意两点：第一，cucc 把 `__CUDA_ARCH__` 设为 800，编译期会走 2048 分支，并不会得到 C600U 的真实 64-lane/2048-thread AP 细节；第二，`launch_bounds` 只是寄存器/occupancy 的提示，`vLLM_LAUNCH_BLOCKS_CAP=4` 是硬上限，block 线程数若不能被 `T_max` 整除，实际可驻留块数会小于公式。与寄存器预算的关系见 [register-budgeting](../../../kernel/shared/optimizations/register-budgeting.md)。

`mcPytorch/torch/headeronly/macros/Macros.h:261-280` 也保留了 `CUDA_MAX_THREADS_PER_SM` 的 1024/1536/2048 分档，但它把 `__MACA_ARCH__` 放进了 `C10_HOST_DEVICE` 的启用条件；在 host pass 下 `__CUDA_ARCH__` 未定义时 `#if __CUDA_ARCH__ == 750` 为假，最终落到 2048。`sglang/python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:136-145` 则用 `static_assert(__CUDA_ARCH__ == SGL_CUDA_ARCH)` 强制 device pass 一致性；MACA 分支另起 `#else` 把 Hopper/Blackwell 能力清零。

### 一次典型内核的同步/归约执行流

```
[block 线程 0..B-1, B 为 64 的倍数]
   ├─ 若走 MACA: get_lane_id()/logical lane = threadIdx.x % 32
   ├─ 若走 64-lane wave: physical lane = threadIdx.x % 64
   ├─ 16-lane 子组归约：中值 m_g 落在 lane 0/16/32/48
   ├─ 若用 __shfl_sync(mask64, v, src, 64): 四个组首广播 → 全 64 lane 得到 M
   ├─ 若用 __syncwarp() 默认 mask32: 只有 lanes 0..31 被同步
   │     └─ lanes 32..63 读共享内存可见旧值 → 错 token / 错 batch（见 cache_kernels.cu）
   ├─ 跨 warp 合并：shared memory + __syncthreads()（不能用 __syncwarp 替代）
   └─ 写回：若目标是 64-lane wave，确认 tail block 仍是完整 wave 或显式边界检查
```

对应的数值/资源结论：一次 64-lane 归约若用 16-lane 子组 fast path，shuffle 深度为 `log2(16)=4`（`__shfl_down_sync_16` 的 offsets 8/4/2/1），再加 4 次组首广播；若用 `width=32` 的默认 shuffle，深度 5 但只覆盖半个 64-lane wave，必须额外 merge 两个 32-lane 组，否则结果不是全波最大值。`mcoplib/op/scale_dynamic_quant.cu:21-30` 还把这条路径与 C600U 的资源参数放在一起：warp=64、至多 32 warps/AP、128 KB SMEM、255 reg/thread、mpc=28 AP、单 die HBM copy 实测约 1.26 TB/s；这些是特定 kernel 的观测，不是通用硬件保证。

## Trick / 陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| `maca_compat.h` 强制 include 空 `__grid_constant__` | 省去为 cucc 重写参数声明 | 只在 `__MACACC__` 且缺属性时生效；`__grid_constant__` 的只读/驻留语义不保留 | 无直接数值影响；但若 kernel 依赖 grid constant 不可变/别名假设，可能被编译器重排 | 编译器已支持属性、或参数实际被 TMA/descriptor 地址取得；此时空宏可能隐藏 ABI 不匹配 | 编译期/ABI |
| `threadIdx.x % kNumThreads` 替代 `%laneid` | 避免不支持的 PTX 特殊寄存器 | 依赖 blockDim 为 kNumThreads 倍数；`kNumThreads` 必须 2 的幂 | 无；但 `kNumThreads=64` 时不能再用 32-bit mask 做 `__shfl_sync` | blockDim 非整倍数、kNumThreads 非 2 的幂、或把逻辑 lane 当 physical lane | 设备执行/同步 |
| `__syncthreads()` 替代 `__syncwarp()` | 一次覆盖全 block，避免 32-bit mask 漏 lane | 代价是 block 级 barrier 与 shared memory fence；粒度比 warp 粗 | 无数值影响；内存可见性更强 | 高频小循环里过度同步；本来只需要 warp 内通信且 block 很大的路径会退化 | 同步/内存序 |
| `USE_MACA` 下同步 `int4` copy 替代 `cp.async` | 省去 PTX cp.async 与 fence/wait 支持 | 失去异步搬运与多 stage overlap；必须保证普通 load/store 的依赖顺序 | 结果相同（同地址同字节），但 `async_util.cuh` 的 `ca` 分支按 size 选 4/8/16B，需保证对齐 | 大块全局→共享搬运、依赖 async 隐藏延迟的 GEMM；同步写会把内存带宽变成瓶颈 | 存储/流水线 |
| PDL 关闭后 chevron launch | 避免不支持的 `cudaLaunchKernelEx`/attr | 无 PDL overlap，kernel 间串行边界变硬 | 无；但原本靠 PDL 提前 launch 掩盖的依赖时序消失，性能下降 | 多 kernel 链式推理、tail latency 敏感场景；`sglang/python/sglang/kernels/jit/utils/arch.py:172-176` 已固定 false | 启动/运行时 |
| NUMA/multimem 退化到 `atomicAdd`/`__builtin_trap` | 避免不支持的 `multimem.*`/`red.async` | `trap` 不可恢复；`atomicAdd` 无多播、序列化严重 | `atomicAdd` 的 release 语义需 `__threadfence()`（如 `mnnvl_lamport.cuh:314-335`）；否则消费者可能读到未发布 payload | 若内核假设 multicast 会到达所有 rank、或 host 未拦 `__builtin_trap` 分支，直接崩溃/错结果 | 通信/内存序 |
| 软件 `_fp32_to_e2m1_nibble` RNE | 避免 Triton 加载含 `cvt.rn.satfinite.e2m1x2` 的镜像失败 | 额外比较/选择；仅保证 `[-6,6]` 与硬件位级一致（注释声明） | 边界 `[0.25,0.75,1.25,1.75,2.5,3.5,5.0]`；`x<0.0` 不捕获 `-0.0`，负零符号位可能不同 | 需要 FP4 精确负零或超出 `[-6,6]` 的输入；PC 端 Triton 支持 PTX 时反而应走硬件路径 | 数值/量化 |
| 软件 `fp8_to_float()` 替代 `__nv_cvt_fp8_to_halfraw` | 绕过 MACA 内建在非零码上溢出 inf 的缺陷 | 逐位分支、代码量增加；每次解码多若干指令 | E4M3 仅 `0x7F/0xFF` 为 NaN，E5M2 全 1 指数分 inf/NaN；次正规数按 `mantissa*2^(1-bias-mant_bits)` 精确计算 | 新 SDK 已修复内建后仍走软件路径会浪费吞吐；`vLLM` 的次正规数修正只覆盖 E4M3 且需 `ENABLE_FP8` | 数值/精度 |
| `__CUDA_ARCH__ >= 900` 门控改用 `USE_MACA`/`__MACA_ARCH__` | 避免把 cucc 的 800 误判成旧架构 | 需要同时覆盖 host/device 两个 pass；工程开关与编译器宏可能不一致 | 无直接数值影响；但错误分支可能触发 `__builtin_trap`/不支持汇编，表现为 inf/崩溃 | 只改设备侧不改 host launch，或只用 `USE_MACA` 而漏掉 `__MACA_ARCH__` 的 arch 分支 | 编译期/运行时分派 |
| 64-lane 全掩码 `FULL_MASK64` + width=64 | 让一次 shuffle/归约覆盖完整 wave | 必须确保 blockDim 是 64 的倍数且所有 lane 参与；32-bit 变量/源 lane 语义要重算 | 归约结果 `max` 的数学定义不变，只是参与者从 32 增到 64；浮点 max 对 NaN 传播取决于 `fmaxf` 参数顺序 | 输入只有 32 个有效 lane 却用 64-lane 归约，可能把未初始化 lane 的垃圾值并进来 | 同步/归约 |

## 源码证据（固定 HEAD）

以下均为 MetaX-MACA 固定源码快照；正文中的引用已用 `repo/path:start-end` 标出。

| 来源 | 固定 HEAD | 关键文件/行 | 读到的约束 |
|---|---|---|---|
| sglang | `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h:1-11`；`python/sglang/kernels/jit/utils/compile/toolchain.py:74-109,184-219`；`python/sglang/kernels/jit/include/sgl_kernel/utils.cuh:129-193` | force include、cucc 选择、`SGL_CUDA_ARCH`、`__MACACC__` 关 Hopper/Blackwell、lane fallback |
| sglang | `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `python/sglang/kernels/jit/csrc/elementwise/concat_mla.cuh:19-73`；`python/sglang/srt/layers/quantization/humming/maca.py:15-70,100-188`；`sglang/python/sglang/srt/layers/quantization/humming/launcher.py:8-40`；`sglang/python/sglang/srt/layers/quantization/humming/headers.py:88-128`、`sglang/python/sglang/srt/layers/quantization/humming/headers.py:170-204` | `%laneid`/L1 bypass/prefetch 的 MACA 分支、Humming 的 TMA/cluster/TMA 禁用与 error stub |
| sglang | `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:17-28,106-127`；`python/sglang/kernels/jit/utils/common.py:55-67`；`python/sglang/kernels/jit/utils/arch.py:26-38,172-181` | `MacaHandle`/`libmcruntime` 动态映射、`mxcc -x maca --offload-arch=xcore1610`、metax 检测与 PDL false |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/mnnvl_lamport.cuh:314-335`；`op/vllm/custom_all_gather_reduce_scatter.cuh:55-111,238-336`；`op/vllm/cache_kernels.cu:1181-1187` | cucc `__CUDA_ARCH__=800`、multimem trap/atomic fallback、64-lane `__syncwarp` 错 token |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh:57-98,350-415`；`unit_test/test_convert_fp8.py:47-65` | `__maca_cvt_fp8_to_halfraw` 溢出缺陷、软件 `fp8_to_float`、xfail 探针 |
| mcTlass | `3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d` | `include/mctlass/mctlass.h:33-45,135-192`；`include/mctlass/arch/arch.h:42-64`；`include/mctlass/arch/memory_sm80.h:44-53,550-574` | `mcError_t`/`mcFuncSetAttribute`、`SmId` 未实现、`MACA_CP_ASYNC_ACTIVATED=0`、`NUM_THREADS_PER_WARP=32` |
| McFlashInfer / flashattn | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` / `8f279843ce18cb5c1c9e695267e28060d0b6273c` | `McFlashInfer/3rdparty/mcTlass/include/mctlass/mctlass.h:202-239`；`flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:37-45` | vendored 64-lane 常量与 32-bit mask 不一致；`CUTE_ARCH_CP_ASYNC_SM80_ENABLED` 关闭、LDS_TRANS 架构门控 |
| vLLM-metax | `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `csrc/libtorch_stable/launch_bounds_utils.h:1-63`；`csrc/libtorch_stable/async_util.cuh:22-100`；`csrc/core/cuda_compat.h:1-70` | launch bounds 公式、同步 cp.async 替代、`WARP_SIZE=32` 与 32-bit shfl mask |
| vLLM-metax | `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `csrc/libtorch_stable/fp32_router_gemm.cu:113-212`；`csrc/libtorch_stable/cooperative_topk.cu:9-130`；`csrc/libtorch_stable/quantization/w8a8/fp8/per_token_group_quant.cu:401-465,807-840`；`vllm_metax/models/deepseek_v41/metax/ops/kv_cache_int8.py:992-1068` | PDL/launchEx 的 `!USE_MACA` 门控、TopK fallback、软件 e2m1 RNE |
| vLLM-metax | `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:14-41` | SDK 3.9.1.6 E4M3 次正规数 `sign*mantissa*2^-9` 修正 |
| mcPytorch | `eda08b2f4982b7009704c3d53bdcacfa402e74cb` | `torch/utils/cpp_extension.py:82-86,138-166,1658-1674,3217-3223`；`aten/src/ATen/cuda/AsmUtils.cuh:15-46`；`torch/headeronly/macros/Macros.h:261-280`；`torch/headeronly/util/Half.h:437-468` | MACA_HOME/头文件搜索/nvcc→cucc、软件 bitfield、`__MACA_ARCH__` 与 `__CUDA_ARCH__` 混用、Half 设备分支 |
| mccl-nccl | `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `src/include/device.h:63-70`；`src/device/common.h:26-34`；`src/enqueue.cc:80-97,735-748` | MXCC mixed 下 `WARP_SIZE=64`/`NCCL_MAX_NTHREADS=512`、`__syncwarp` 空实现、`mcFuncSetAttribute`/`mcIpcOpenMemHandle` ABI |

## 未决问题与验证边界

- **未上机实测**：本卡只做源码与测试声明的交叉核验，`status: draft`、`verify.unverified`；`launch_bounds` 的真实 occupancy、64-lane 归约吞吐、`__threadfence` 后的消费者可见性都需要在目标 C500/C550/C600U 上跑 A/B 与 memory-order 测试。
- **`__CUDA_ARCH__` 的实际定义依赖 cucc/SDK 版本**：目前只有 `mcoplib/op/vllm/mnnvl_lamport.cuh:314-335` 的注释明确写 800；不同 cucc 版本是否保持 800、是否同时定义 `__MACA_ARCH__`/`__MACACC__` 未逐一实测。建议在 kernel 里用 host-side 读取编译器宏或 `static_assert` 做版本探针，但不要把探针留在生产路径。
- **`mctlass` 主仓与 vendored 副本不一致**：`mcTlass/include/mctlass/mctlass.h:189-192` 写 `NUM_THREADS_PER_WARP=32`，而 `McFlashInfer/3rdparty/mcTlass/include/mctlass/mctlass.h:202-204` 写 64；`canonical_warp_idx()` 的 `__shfl_sync(0xffffffff, ...)` 在 64-lane 下是否只广播到低 32 lane，需要上机用 64 线程 block 验证（可打印 lane 0/32 的返回值）。
- **`SmId()` 不可用**：`mcTlass/include/mctlass/arch/arch.h:53-62` 返回未初始化值；任何依赖 SM id 的持久 kernel/调度的移植都不能直接沿用，需要找运行时 API 或重构路由。
- **FP8 内建函数的修复版本未知**：`mcoplib/unit_test/test_convert_fp8.py:47-65` 的 xfail 只说明当前固定快照失败，未给出 SDK 修复版本；`vLLM-metax/csrc/quantization/w8a8/fp8/metax/quant_utils.cuh:14-41` 的 E4M3 次正规数修正也只针对 SDK 3.9.1.6。需要针对实际 SDK 版本跑 `0x01..0x7F` 全字节对照与随机张量回归。
- **Humming/MACA 桥的覆盖范围**：`sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-188` 明确限定 C600-U/C600-UL、W4A8/FP8、`num_threads % 64 == 0`、`num_stages == 2`、无 TMA/mbarrier/warp_spec/stream-K；这不是通用 CUDA→MACA 翻译器。`sglang/python/sglang/srt/layers/quantization/humming/headers.py:88-128` 的 error stub 也表明启用上游高级 pipeline 会编译失败而非自动降级。
- **多播/多卡路径不可用**：`mcoplib/op/vllm/custom_all_gather_reduce_scatter.cuh:55-111` 与 `:238-336` 对 NVLS multimem 走 `__builtin_trap()` 或 atomic fallback；`mcoplib/op/vllm/mnnvl_lamport.cuh:314-335` 的 `__threadfence()+atomicAdd` 只是 release/visibility 替代，不代表支持 NVLS 多播，不能作为多卡性能结论。
- **`__grid_constant__` 的语义**：`sglang/python/sglang/kernels/jit/include/sgl_kernel/maca_compat.h:1-11` 只补空宏；若未来 cucc 支持该属性，应保留编译器版本判断，避免空宏覆盖真实属性。当前无法从源码证明空宏对所有参数传递路径（尤其是 TMA descriptor/constant bank）等价。
- **性能结论未测**：同步 `cp.async` 替代、软件 FP8 解码、软件 e2m1、PDL 关闭均是“正确性/可编译”层面的替代，不能据此声称性能升降；需要按具体 kernel 用 profiler 对照指令数、L1/L2 流量与 stall 原因。相关性能与编译诊断见 [mxcc-compiler-flags-llvm-passes-and-spill-diagnosis](../../../kernel/shared/guides/mxcc-compiler-flags-llvm-passes-and-spill-diagnosis.md) 与 [maca-kernel-route-selection-mcblaslt-mctlass-mcoplib-mctriton](../../../kernel/shared/guides/maca-kernel-route-selection-mcblaslt-mctlass-mcoplib-mctriton.md)。

## 相关卡

- [mxcc 编译参数、LLVM pass 与 spill 诊断](../../../kernel/shared/guides/mxcc-compiler-flags-llvm-passes-and-spill-diagnosis.md)
- [MACA 算子路线选择：mcBLASLt / mcTlass / mcoplib / mcTriton](../../../kernel/shared/guides/maca-kernel-route-selection-mcblaslt-mctlass-mcoplib-mctriton.md)
- [MACA 环境与构建变量](../../../kernel/shared/guides/maca-environment-and-build-vars.md)
- [mxcc CLI 选项与设备链接](../../../kernel/shared/guides/mxcc-cli-options-and-device-link.md)
- [跨芯片架构约束与宏分派](../../hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)
- [C600U 软件证据](../../hardware/guides/c600u-software-evidence.md)
- [MCCL 协议、拓扑与 MACA 集合通信](mccl-nccl-protocols-topologies-and-maca-collectives.md)
- [MCCL 多机 RDMA / RoCE / IB 环境变量与诊断](mccl-multinode-rdma-roce-ib-and-env-diagnostics.md)
- [异步拷贝谓词与模板桩](../../../kernel/shared/optimizations/maca-async-copy-predicator-and-template-stubs.md)
