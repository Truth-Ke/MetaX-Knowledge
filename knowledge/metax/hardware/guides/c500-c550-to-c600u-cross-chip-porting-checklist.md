---
type: Guide
title: 'C500/C550 → C600U 跨芯片移植清单：硬件差异、编译目标、分派门禁与算子 Default 切换'
description: '固定源码驱动的跨芯片移植清单：C500/C550 与 C600U 的 warp/shuffle/AP/SMEM/寄存器/L2 差异（含 C600U AP 32 vs 64/mpc 28 内部冲突）；CMake 四目标 xcore1000/1008/1500/1600 与 C600-U target 未决；设备名与 ISA 探测门禁；chunk delta、sigmoid gating、KDA、MHC、Humming、DCP、quant/MoE 的 C500/C600U 相反调参与形参切换；Triton/编译硬限制；寄存器/带宽/发射方程与移植检查表；status draft，源码核验、无跨卡实测。'
tags:
- task.migration
- task.validation
- task.debugging
- topic.hardware
- topic.architecture
- topic.performance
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
- C500 C550 到 C600U 移植清单
- C600U 跨芯片迁移检查表
- MetaX C500 vs C600U 差异
- C600U xcore target 冲突
- C500 C600U 相反调参
- C600U Humming DCP 门禁
- C600U warp64 shuffle16 移植
- MACA 跨代 arch 分派表
sources:
- key: c600-guide-hw
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L24-L57
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: c600-guide-shuffle
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L129-L186
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: c600-guide-pitfalls
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L211-L219
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: c600-guide-build
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L432-L448
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: c600-guide-cheatsheet
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L459-L477
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: c600-guide-fp8
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L1009-L1027
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: c600-triton-hw
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L57-L90
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: reference
- key: c600-triton-limits
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L369-L382
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: reference
- key: c600-triton-pitfalls
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L466-L484
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: reference
- key: c600-triton-small
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L531-L580
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: reference
- key: cmake-arch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L300-L310
  locator: CMakeLists.txt
  role: implementation
- key: sdq-c600
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L21-L30
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: sdq-c600b
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L65-L96
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: sdq-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L570-L643
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: routing-gates
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L155-L163
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: routing-c600
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L1857-L1914
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: chunk-native
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L1-L51
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: chunk-native-b
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L569-L631
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: chunk-native-c
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/chunk_gated_delta_rule_fwd_h_native.cu#L1585-L1599
  locator: op/chunk_gated_delta_rule_fwd_h_native.cu
  role: implementation
- key: triton-chunk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L1-L69
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
- key: triton-chunk-tuning
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L818-L916
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
- key: triton-chunk-tail
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L952-L1021
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
- key: triton-sigmoid
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py#L1-L37
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py
  role: implementation
- key: triton-sigmoid-caller
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_sigmoid_gating_delta_rule_update.py#L1303-L1365
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update.py
  role: implementation
- key: triton-kda
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py#L54-L143
  locator: mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py
  role: implementation
- key: tilelang-mhc
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_mhc_post.py#L11-L18
  locator: mcoplib/tilelang_mhc_post.py
  role: implementation
- key: tilelang-mhc-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_mhc_post.py#L116-L200
  locator: mcoplib/tilelang_mhc_post.py
  role: implementation
- key: vllm-platform
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L782-L801
  locator: vllm_metax/platform.py
  role: implementation
- key: humming-maca
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/maca.py#L158-L200
  locator: python/sglang/srt/layers/quantization/humming/maca.py
  role: implementation
- key: humming-launcher
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/launcher.py#L8-L40
  locator: python/sglang/srt/layers/quantization/humming/launcher.py
  role: implementation
- key: humming-headers
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/headers.py#L88-L128
  locator: python/sglang/srt/layers/quantization/humming/headers.py
  role: implementation
- key: humming-headers2
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/headers.py#L170-L205
  locator: python/sglang/srt/layers/quantization/humming/headers.py
  role: implementation
- key: humming-nativeb
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/native_b.py#L97-L115
  locator: python/sglang/srt/layers/quantization/humming/native_b.py
  role: implementation
- key: dcp-peer
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py#L106-L169
  locator: python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py
  role: implementation
- key: sglang-fp8-blk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/quantization/fp8_quantize_kernel.cu#L225-L281
  locator: op/sglang/csrc/quantization/fp8_quantize_kernel.cu
  role: implementation
- key: gluon-launch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quantize_k_cache.py#L52-L57
  locator: mcoplib/triton_quantize_k_cache.py
  role: implementation
claims:
- id: c6-hardware-matrix
  kind: doc
  section: 硬件参数与芯片代际差异矩阵
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - c600-guide-hw
  - c600-guide-shuffle
  - c600-triton-hw
  - chunk-native
  - triton-chunk
  - triton-kda
  note: C500/C550 与 C600U 的核心硬件差异是 warp 64（两者均 64）但 shuffle 硬件子组 16、SMEM 128KB/AP、L2 2MB、255 reg/thread、AP 物理 32/64 与 mpc=28 冲突；C500/C550 为 104 AP、64KiB shared、131072 regs、8MiB L2（C550 为 family-inherited）。C600U 指南与 Triton 指南的 AP 计数互相矛盾，需以主机查询为准。
- id: c6-target-identification
  kind: code
  section: 编译目标、设备名与架构宏识别
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - cmake-arch
  - sdq-c600b
  - vllm-platform
  - triton-chunk
  - triton-sigmoid
  - routing-gates
  - humming-maca
  note: mcoplib CMake 同时发射 xcore1000/xcore1008/xcore1500/xcore1600 四镜像；C600-U target 在注释（arch 1600..1700）与旧 registry（xcore1500）间未定；运行时门控常用 device name=="MetaX C600-U" + warpSize==64；Triton 侧用 libmcruntime attr 6/7 拼 xcoreNNNN，C500 以 xcore1000/xcore1008 或 arch==80 识别；vLLM platform 将 ISA>=16 映射为 capability 8.9。
- id: c6-dispatch-deltas
  kind: code
  section: 分派切换表：C500 / C550 / C600U 与冲突门禁
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - chunk-native
  - chunk-native-b
  - chunk-native-c
  - triton-chunk-tuning
  - triton-chunk-tail
  - triton-sigmoid-caller
  - triton-kda
  - tilelang-mhc-dispatch
  - humming-maca
  - dcp-peer
  - routing-c600
  note: 多个 kernel 在 C500 与 C600U 上偏好相反：chunk delta 的 C500 BV16/BV32 与 packed H12 在 C600U 回退 BV64；sigmoid gating 的 xcore1000/1008 专用 static6 路径只在 C500 启用；KDA 的 C500 单 config（BK32/BV64/nw2）与其余 4 config 不同；MHC 按 AP count 28/32 分两套阈值；Humming/DCP 仅 C600U；scale_dynamic_quant 与 MoE routing 的 C600U 专属门闸（warp64、设备名）不可外推。
- id: c6-porting-checklist
  kind: doc
  section: 算子/内核移植 checklist
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - c600-guide-build
  - c600-guide-pitfalls
  - c600-guide-cheatsheet
  - c600-triton-limits
  - c600-triton-pitfalls
  - humming-headers
  - humming-launcher
  - dcp-peer
  note: 移植前必须确认文件归属与 BUILD_*_SUBMODULE、monolithic 4-target 构建集合、warp64/16-lane shuffle、SMEM/寄存器预算、Triton 硬限制与 error stub（TMA/cluster/mbarrier/stream-K）、DCP workspace/graph capture 边界；C500/C550 的 family-inherited 默认值需主机验证后再晋升。
- id: c6-equations
  kind: doc
  section: 硬件约束方程与执行流
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - c600-guide-shuffle
  - c600-triton-hw
  - c600-triton-pitfalls
  - c600-triton-small
  - triton-chunk
  - tilelang-mhc
  note: 需要按 every-thread>=32B、block 为 64 倍数、16-lane shuffle 组、寄存器/线程=中间值/线程 且 <=255、SMEM 128KB/AP 共享、单 die 墙 ~1.3-1.5TB/s 与发射地板 S+C 模型计算目标；C500/C550 的 64KiB/104 AP/8MiB L2 不能套 C600U 的 128KB/64AP/2MiB 模型。
---

# C500/C550 → C600U 跨芯片移植清单：硬件差异、编译目标、分派门禁与算子 Default 切换

本卡面向“已有 C500 或 C550 上能跑的 MACA kernel，迁到 C600U（含 C600-UL）时需要逐项检查什么”。核心结论是：**C600U 不是 C500 的放大版，也不是 C550 的默认继承者**。源码里存在三类跨代差异：硬件资源/执行模型（warp 64 同宽，但 shuffle 子组、SMEM、L2、AP 计数与带宽墙不同）、编译/运行时分派（xcore target 集合、设备名字符串、ISA capability 映射互相不一致）、以及多个算子已经被实测证明在 C500 与 C600U 上**偏好相反的配置**。任何“把 arch 宏改掉就完事”的迁移都不成立。以下均为固定 HEAD 的源码/指南级证据；`status: draft`、`verify.unverified`，本卡没有跨卡主机实测。

## 核心结论

- **执行模型先从“64-lane wave + 16-lane shuffle 子组”开始**：C600U 指南明确 warp=64、shuffle 硬件子组=16（跨 16-lane 的 offset≥16 走慢路径，组内 offset≤8 是原生快路径），并给出每 AP 4 PEU × 8 warp × 64 = 2048 线程的上限（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:30-37`、`:129-143`）。这与 C500/C550 的 64-thread wave、104 AP 类似，但 C600U 的 shared 128 KB/AP、L2 2 MB、255 reg/thread 与 C500/C550 的 64 KiB shared、8 MiB L2、131072×32-bit 寄存器是两套资源模型（`c600-optimization-guide.md:41-48`、`:463-477`；C500/C550 值见 [c500](c500.md)/[c550](c550.md)，C550 为 family-inherited）。
- **C600U 的 AP 计数在固定资料中自带冲突**：同一份指南 §1.1 写“物理 32 个 AP，设备 `multiProcessorCount` 报 28”，而 §10.1 速记表写“物理 64，设备报 `mpc=28`”，Triton 指南又写“64 AP、4 PEU/AP、8 warp/PEU、≤2048 thread/AP”（`c600-optimization-guide.md:32-34`、`:467-468`；`c600u_triton_kernel_optimize.md:59-68`）。因此 grid 预算只能按“实际 `multiProcessorCount`/AP count 查询”做，不能把 32 或 64 写死。
- **编译 target 不是单一 xcore**：`mcoplib/CMakeLists.txt:307`（并重复在 `:394,:435,:523,:605,:634`）同一处编译选项同时发射 `xcore1000`、`xcore1008`、`xcore1500`、`xcore1600` 四个 offload target；源码注释/指南把 `__MACA_ARCH__ == 1600`（或 1600..1700）指向 C600/C600-U（`mcoplib/op/scale_dynamic_quant.cu:65-96`、`c600-optimization-guide.md:1019`），而现有编译器目标卡记录 registry 曾写 C600-U=`xcore1500`。**不能把 C600 与 C600-U 按名称等同，也不能在 C600-U 主机验证前写死唯一 target**（见 [c600u-software-evidence](c600u-software-evidence.md) 与 [compiler-targets](compiler-targets.md)）。
- **运行时门控依赖设备名/ISA 探测，而非仅 `__MACA_ARCH__`**：`mcoplib/op/moe_init_routing_v4.cu:155-163` 用 `USE_MACA` + routes 区间 + `props->warpSize==64 && strcmp(props->name,"MetaX C600-U")==0` 决定 inverse sort；`:1857-1914` 的 `fp4_rows2`/`bf16_tokens2`/`mx_subgroups`/`fp8_warp_groups` 也都按 `"MetaX C600-U"`（部分还叠加 warpSize64）门控。Triton 侧通过 `libmcruntime.so` 的 `mcExtDeviceGetAttribute` attr 6/7 拼 `xcoreNNNN`（`triton_sglang_chunk_delta_h.py:37-55`、`triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:15-33`），C500 用 `xcore1000/xcore1008` 或 `arch==80`（`triton_chunk_kda_fwd_kernel_inter_solve_fused.py:54-63`）。vLLM 平台层把 ISA 映射成 CUDA capability：`isa>=16 → 8.9`，`15..16 → 8.6`，`10..11 → 8.0`（`vLLM-metax/vllm_metax/platform.py:786-800`）；这只是能力标签，不是内核可用性的证明。
- **存在多处“C500 与 C600U 相反”的默认配置，不能照搬**：chunk gated delta rule 的 packed H=12 生产族在 C500 上走 fused K=128/BV=32，注释明确“C600-U regresses on that path, so it and unmeasured devices retain generic BV=64”（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:875-916`）；C500 H8/T8192 用 BV16 暴露 64 个 V tile，其他设备保留 BV32（`:952-980`）；C500 的 `T=64/N=1/H=64` 专用 BV32/2-warp 分支只对 `xcore1000/xcore1008` 生效（`:818-834`）；KDA 的 xcore1000/1008 用单个 config `BK=32/BV=64/num_warps=2`，其余设备用 4 个同 `num_warps=1` 的 config 集（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:109-143`）；MHC post 按 AP count（28=C600U 默认、32=C600UL）分两套 tuned 配置与 baseline 阈值（`mcoplib/mcoplib/tilelang_mhc_post.py:116-169`）。
- **C600U 专属路径有硬门禁与功能裁剪**：Humming MACA 桥只接受 C600-U/C600-UL、W4A8/FP8、bf16 C、无 f16 accum、`num_threads%64==0`、cp.async 时 `num_stages==2`、无 stream-K/TMA/mbarrier/warp_spec/multi_cast（`sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-188`）；DCP peer merge 要求 world_size=4、bf16、`shape[1:]==(64,512)`、lse float32、sink numel=16、`'C600' in device_name`，并限制 `rows<=64`、最多 8 workspace/group、每组 64 MiB（`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:1-9`、`:131-169`）。这些不是“C600U 通用内核”，不能作为跨卡默认路径。

## 硬件参数与芯片代际差异矩阵

| 维度 | C500（XCORE 1.0） | C550（XCORE 1.0） | C600U（XCORE 2.0 软件指南口径） | 源码/边界 |
|---|---|---|---|---|
| warp / wave 宽度 | 64（family 文档/代码分支） | 64（family-inherited） | 64（`num_warps=1` 即 64 线程） | `c600-optimization-guide.md:34`、`c600u_triton_kernel_optimize.md:61`；C500/C550 见 [c500](c500.md)/[c550](c550.md) |
| shuffle 硬件子组 | 需按 C500 卡确认（不能假设 16） | 同 C500 family | **16 lane**（offset≤8 快路径） | `c600-optimization-guide.md:35`、`:131-136`、`:466` |
| AP / PEU | 104 AP（现有卡记录） | 104 AP（family-inherited，无主机验证） | 物理 32 或 64（指南自相矛盾），设备 `multiProcessorCount` 报 28；每 AP 4 PEU × 8 warp | `c600-optimization-guide.md:32-34`、`:467-468`、`c600u_triton_kernel_optimize.md:65`；C500/C550 见 [c500](c500.md)/[c550](c550.md) |
| 每 AP 线程上限 | 2048 | 2048（inherited） | 4×8×64=2048 | `c600-optimization-guide.md:34`、`:468` |
| Shared memory | 64 KiB（现有卡记录） | 64 KiB（inherited） | 128 KB/AP（4 PEU 共享；4 block 驻留则每 block 16 KB）；Triton 指南写 128 KB/SM | `c600-optimization-guide.md:43,469`、`c600u_triton_kernel_optimize.md:63` |
| L1 / L2 | 8 MiB L2（现有卡记录） | 8 MiB L2（inherited） | L1 32 KB、L2 2 MB | `c600-optimization-guide.md:44-45,470` |
| 寄存器 | 131072×32-bit（现有卡记录） | 131072×32-bit（inherited） | 64K 32-bit/AP，单线程最大 255 | `c600-optimization-guide.md:46,471` |
| 向量化/搬运 | 128-bit（float4） | 同 C500 family | 128-bit；每线程 ≥32 B；block 必须是 64 的倍数 | `c600-optimization-guide.md:47,54-57,180-182` |
| 原子与 8-bit load | 需按 C500 卡验证 | 同 C500 family | 热路径避免 atomic；禁 `ldg.u8`/`ldg.i8`（用 b32/b64） | `c600-optimization-guide.md:54-56` |
| HBM 墙 | 现有卡记录 1843.2 GB/s 推导上限、1558 只读、679/1358 copy（历史观测） | 产品 1600-1800 GB/s 档位；8-card 896 GB/s 聚合 ≠ 单卡 | datasheet 3.4-4.0 TB/s 是双 die；单 die 连续流式只读 ~1474 GB/s、copy ~1322、RMW ~1326、triad ~1294 | `c600u_triton_kernel_optimize.md:71-82`；C500/C550 见对应卡 |
| 计算峰值 | 见 c500 卡 | 标称 FP16/BF16 280 TFLOPS、INT8 560 TOPS、FP32 ~15 TFLOPS（产品口径） | bf16 Tensor Core ~270 TFLOP/s；fp32/TF32 dot ~34 TFLOP/s（真 fp32 为 3-pass） | `c600u_triton_kernel_optimize.md:65-67`；C550 见 [c550](c550.md) |
| 架构兼容级别 | xcore1000 family（C500/C550 目标继承） | xcore1000 family-inherited，无独立 offload target | `sm_80` 及以下（指南自述），**但 FP8 声明/Humming 路径与 capability 8.7 报告并存** | `c600-optimization-guide.md:26`、`humming/maca.py:161-164`；target 冲突见 [compiler-targets](compiler-targets.md) |

使用本表时的硬边界：
1. **C550 行不是实测**：现有 [c550](c550.md) 卡明确 AP=104、warp=64、2048 threads/AP、64 KiB shared、131072 regs、8 MiB L2、xcore1000 target 均为 C500 family-inherited；C550 与 C600U 不是同一代产品，C600U 的 FP8/FP4、128 KB shared、2 MB L2 不能外推到 C550。
2. **C600U 指南本身不是设备查询日志**：`c600-optimization-guide.md` 与 `c600u_triton_kernel_optimize.md` 是软件优化指南；其中 AP 32/64 与 mpc 28 的矛盾、HBM 双 die/单 die 口径、FP8/FP4 能力均需在 C600U 主机用 `mx-smi`/device properties 与编译/运行实验复核（详见 [c600u-software-evidence](c600u-software-evidence.md)）。
3. **C600U 与 C600 不按名称等同**：指南说“C600 是 `__MACA_ARCH__==1600`”，而旧 registry 写 C600U=`xcore1500`；C600U 的 CMake 同时构建四个 target，构建成功不指出哪个镜像真正执行了预期分支。

## 编译目标、设备名与架构宏识别

### 1) 构建集合与 target 冲突

`mcoplib/CMakeLists.txt:307` 的 offload 参数为：

```text
--offload-arch=xcore1000 --offload-arch=xcore1008 --offload-arch=xcore1500 --offload-arch=xcore1600
```

同一组参数在 `CMakeLists.txt:394,435,523,605,634` 重复出现，说明 mcoplib 是“一个构建产物包含多个设备镜像”，而不是按芯片拆成独立 target。迁移时要区分三种情况：
- **编译期 image 选择**：由 `__MACA_ARCH__` 决定。`op/chunk_gated_delta_rule_fwd_h_native.cu:44-51` 明确把 `__MACA_ARCH__==1000 || ==1008` 定义为 `kC500DeviceImage=true`，其他镜像保持原 full W panel；`op/scale_dynamic_quant.cu:65-96` 把 `__MACA_ARCH__>=1600 && <1700` 作为 `__builtin_mxc_cvt_pk4_f32tof8` 的启用区间，并注释 `arch 1600 = C600-U`。`c600-optimization-guide.md:1019` 又写“C600 是 `__MACA_ARCH__==1600`（属 `_cfg` 变体区间）”。这些注释/门控都指向 1600 家族，但没有官方 product-to-target 表。
- **设备运行时镜像加载**：即使构建产物含四个镜像，运行时到底加载哪个由驱动/设备匹配决定；如果设备被识别为 xcore1500 而代码只在 `>=1600` 才启用 FP8 pack，那么同一个 `.so` 在 C600U 上会走软件转换分支。必须在目标机打印 `__MACA_ARCH__`（编译探针）与 `xcoreNNNN`（runtime attr）两侧值并记录。
- **工程默认 target**：不要基于“C600U 是 xcore1600”修改 CMake 只保留一个 target；现有构建集合与 `op/scale_dynamic_quant.cu` 的区间门控共同工作。C550 的 `xcore1000` family 继承同样没有独立 target 证据（[c550](c550.md)）。

### 2) 运行时设备识别方式

| 识别方式 | 出现位置 | 判定 | 迁移注意 |
|---|---|---|---|
| `props->warpSize == 64 && strcmp(props->name,"MetaX C600-U")==0` | `mcoplib/op/moe_init_routing_v4.cu:155-163` | 启用 C600U 专属 `use_inverse_sort`（另有 routes 区间） | 仅名字+宽度；不检查 `__MACA_ARCH__`；C600-UL 不匹配该精确字符串。 |
| `strcmp(props->name,"MetaX C600-U")==0`（部分不带 warpSize） | `mcoplib/op/moe_init_routing_v4.cu:1894-1898` | `mx_subgroups` / `fp8_warp_groups` 门控 | 同一文件不同分支门控粒度不一致，迁移后要检查每个 mode 实际走哪个分支。 |
| `props->warpSize == 64 && name=="MetaX C600-U"` | `mcoplib/op/moe_init_routing_v4.cu:1857-1871` | `fp4_rows2` / `bf16_tokens2` | 只影响 mode=-1 的 gather；FP4 dtype 名称存在不等于硬件支持 FP4 MMA。 |
| `_get_maca_arch()` attr 6/7 → `xcoreNNNN` | `mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:37-55` | C500 判断 `in ("xcore1000","xcore1008")`；C600U 走 generic | 通过 `libmcruntime.so` 的 `mcExtDeviceGetAttribute`，失败返回 None（fail closed）；attr 6/7 含义是 IsaMajor/Minor。 |
| `get_xcore_arch()` attr 6/7 + `backend=="maca"` | `mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:15-37` | `is_supported_xcore` 只接受 `xcore1000/xcore1008` | 该文件是“isolated to MACA xcore1000/xcore1008”的候选模块；C600U 不能加载。 |
| `backend=="maca" && arch==80` | `mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:54-63` | 只选 C500 单 config | 这里 capability 80 对应 xcore1000/xcore1008；与 vLLM 的 capability 映射不是同一 API。 |
| `pymxsml.mxSmlGetDeviceIsaVersion` | `vLLM-metax/vllm_metax/platform.py:786-800` | `isa>=16→(8,9)`；`15..16→(8,6)`；`10..11→(8,0)` | 这是 vLLM 平台 capability，不代表 FP8/硬件可用；`isa>=16` 被映射为 8.9，而 Humming 注释又说 C600U 报告 CUDA 兼容 8.7（`humming/maca.py:161-164`）——两处报告冲突保留。 |

注意 `props->name` 字符串的门控是**脆弱的**：C600-UL、大小写差异、未来固件改名都会绕过 C600U 分支；反之，如果设备名误报为 `"MetaX C600-U"`，即使实际不是该架构也会进入专属路径。建议移植时保留精确门控，同时增加 `__MACA_ARCH__`/ISA 的交叉检查与日志，而不是替换成更宽泛的 `strstr("C600")`（DCP 用 `'C600' in name`，覆盖 C600U/UL，但也更宽）。

### 3) 编译宏与架构特性的对应关系（迁移时逐项核对）

| 特性/门控 | 依赖宏/值 | 现有使用 | 跨卡风险 |
|---|---|---|---|
| C500 设备镜像 | `__MACA_ARCH__==1000 || 1008` | `chunk_gated_delta_rule_fwd_h_native.cu:44-51` 的 `kC500DeviceImage` | 在 C550 上是否仍为 1000/1008 未主机验证；C600U 为其他镜像。 |
| C600U FP8 packed store | `__MACA_ARCH__>=1600 && <1700` | `scale_dynamic_quant.cu:65-96` | 区间门控与“C600-U target=xcore1500”旧记录冲突；C600U 若实际 xcore1500 则不启用硬件 pack。 |
| C500 专属实验 BV16 | 设备名含 `"C500"` + 形状/类型条件 | `chunk_gated_delta_rule_fwd_h_native.cu:1585-1599` | 仅 `N1/H8`、非 bf16 state、`!gqa` 等一组条件；C600U 不启用。 |
| Triton C500 识别 | xcore1000/xcore1008 或 arch==80 | `triton_sglang_chunk_delta_h.py:818-916`、`triton_chunk_kda...:54-63` | 在 C550 上若 runtime 返回 xcore1000 family，仍会走 C500 分支；C550 无主机验证。 |
| Humming 设备门 | 设备名 `"MetaX C600-U"`/`"MetaX C600-UL"`（精确元组） | `humming/maca.py:158-168` | C500/C550 直接被拒绝；不是通用迁移路径。 |
| DCP peer merge 门 | `'C600' in device_name` + world_size=4 + shape(64,512) + bf16/lse/sink | `dcp_peer_merge_maca.py:131-137` | 字符串更宽（含 C600U/UL），但 shape/类型极窄；C500/C550 不匹配。 |
| Triton Gluon C500 K-cache | `_single_token_num_warps`: 设备名 `startswith("METAX C500")` | `mcoplib/mcoplib/triton_quantize_k_cache.py:52-57` | C550 名称 `METAX C550` 返回 4 warp（不走 C500 1-warp）；C600U 返回 4 warp。 |

## 分派切换表：C500 / C550 / C600U 与冲突门禁

下表把源码中已经存在的跨代分派集中列出。空项表示源码未显示该平台专门分支，不代表该平台默认可用。

| 算子/路径 | C500 行为（源码门控） | C550 行为（推断/继承） | C600U 行为 | 关键源码 |
|---|---|---|---|---|
| native `chunk_gated_delta_rule_fwd_h` | `kC500DeviceImage` 为真；packed BF16-state BV32 走 half-W 两阶段；`use_c500_perm_bv16` 只对 C500 H8/N1 开放 | 无独立门控；只能按 xcore1000=C500 family 继承假设，需主机验证 | `kC500DeviceImage=false`，用 full W panel；`use_c500_perm_bv16` 不启用 | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-51,569-631,928-933,1585-1599` |
| Triton `chunk_gated_delta_rule_fwd_h` | `T64/H64` 用 BV32/2-warp；H8 short/long tickets 用 (16,4)/(32,4)/(32,2)；packed H12/T8192/N4 走 fused K128/BV32；H8/T8192 用 BV16 暴露 64 V tile | 若 `_is_metax_c500` 为假（设备名非 C500）则走 generic BV64；C550 无专门证据 | 明确回退 generic BV64；注释称 C600-U 在 packed H12 上回归 | `mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:1-22,37-69,818-916,952-1021` |
| Triton `fused_sigmoid_gating_delta_rule_update` | `use_c500_decode_bv16` 等 C500 专用策略 + `is_supported_xcore` 仅 xcore1000/1008；`use_xcore_workspace` 只在 C500 | 不匹配 xcore1000/1008，走通用策略 | 不匹配 xcore1000/1008，走通用策略；`dual_opt`/`static6` 的 C500 workspace 快路径不启用 | `mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update.py:1165-1180,1310-1357`、`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:1-37` |
| KDA inter-solve | `is_xcore1000_or_1008`（backend maca + arch 80）只跑单 config `BK=32/BV=64/cpasync/unroll/num_warps=2/num_stages=4` | 非 arch80，走 4 config（BK32/BV128、BK32/BV16、BK64/BV64、BK64/BV32，num_warps=1） | 同非 C500 4 config；C600U 上是否 TF32 可用的判断来自 Nvidia 分支，需单独测 | `mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:54-63,109-143` |
| TileLang MHC post | 按实际 AP count 查询（非 32 时视为 C600U 默认调参）；没有 C500 专属表 | 同左；`_get_device_ap_count` 返回 C550 的 AP 数（family 104 或实际查询）后走非 32 分支 | 设备 mpc/AP count 报 28 时走 C600U 阈值；C600UL AP=32 走 C600UL 阈值（hidden=7168 固定 256/1792，其余 64/512；tokens<128/64 走 baseline） | `mcoplib/mcoplib/tilelang_mhc_post.py:11-18,116-200` |
| Humming MACA 桥 | 不支持（设备名检查拒绝） | 不支持 | 仅 C600-U/C600-UL，W4A8/FP8、bf16 C、无 f16 accum；`num_threads%64==0`、cp.async `num_stages==2`、禁 stream-K/TMA/mbarrier/warp_spec/multi_cast | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-188`、`launcher.py:8-40`、`headers.py:88-128,170-205` |
| DCP peer merge | 不支持（设备名不含 C600 + shape 不匹配） | 不支持 | world4、bf16、rows≤64、shape(64,512)、lse fp32、sink 16；`'C600' in name`；每 group≤8 workspace/64 MiB；graph capture 内不分配/不做 CPU collective | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:1-9,106-169` |
| `scale_dynamic_quant` | PATH A/B 通用；C500 的 AP/带宽阈值未在源码注释中单列 | 同 C500 family；需重测阈值 | C600U 注释给出 28 AP、单 die ~1.26 TB/s copy；int8 M=4 需 token>=8192 && c16>=128；fp8 M=2；NR2 c16>=384；WARP-PER-TOKEN 默认关（SDQ_WARPROW=0） | `mcoplib/op/scale_dynamic_quant.cu:21-30,65-96,570-643` |
| `moe_init_routing_v4` | 通用 `quantize_groups`（block128，CUB BlockReduce）；无 C600U 64-lane 专属 | 同 C500 family；需实测 | C600U 名字门控：mode5 64-lane wave/128 group（2 wave/CTA），mode3/9 四 32-element 组/CTA（128 lane，width32），mode9 direct scatter hidden 4096..8192，inverse sort 形参门控 | `mcoplib/op/moe_init_routing_v4.cu:155-163,320-365,896-920,1857-1914` |
| SGLang `per_token_cast_to_fp8` | `_USE_C600_` 宏选择 BLK=256；**无 C500 专用分支** | 同左；需按实际 `_USE_C600_` 构建状态确认 | `_USE_C600_` 时 BLK=256（默认文件顶部定义 `#define _USE_C600_`）；小 M 走 VEC8，transpose 路径门控 | `mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:20,225-281` |
| Triton K-cache Gluon | `_single_token_num_warps` 对 `METAX C500` 返回 1，`num_tokens>32768 && block_m=4 && nw=1` 时启用 Gluon；否则走 all-groups kernel | 名称 `METAX C550` 不命中，1-warp 快路径不启用 | 同非 C500，返回 4 warp | `mcoplib/mcoplib/triton_quantize_k_cache.py:52-57,557-593` |

**“相反调参”不是噪声，而是源码显式保护的回归结论**：
- chunk delta 的 packed H12 分支注释写：`On C500, the packed H=12 production family benefits from the fused K=128 operand path at BV=32. C600-U regresses on that path, so it and unmeasured devices retain the generic BV=64 kernel.`（`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:875-877`）。迁移时若只把设备门控去掉或把 C600U 也设为 BV32，会把已知回归带进去。
- C500 H8/T8192 用 BV16 的原因在注释里：BV32 只有 32 个 CTA，而 C500 有 104 AP；“Use BV16 on this exact shape to expose 64 independent V tiles/head programs”（`:952-956`）。C600U 的 AP 计数不同，不能按同一 CTA 数推理。
- published `triton_sglang_chunk_delta_h.py:205-214` 还记录 BV32 的 `UNCONDITIONAL_STATE_LOAD` 会让寄存器数到 256、产生 24 spill、回归约 12%，所以 BV32 保留 branch，BV64 才用 unconditional load；换 BV 时必须同时改这一段。
- KDA 的 C500 配置把 `num_warps=2` 与 `num_stages=4` 固定为单 config；非 C500 的 4 个 config 都是 `num_warps=1`。若直接合并 config 集，会改变 Triton autotune 的搜索空间与首遇选择（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:109-143`）。

## 算子/内核移植 checklist

按“先编译/分派，后数值/性能”的顺序执行；每一项都给出通过条件与失败时的检查点。

1. **确认文件归属与构建开关**：mcoplib 按子模块分开编译，改 `op/sglang/` 下的文件必须对应 `BUILD_SGLANG_SUBMODULE=ON`，关掉其他子模块；`c600-optimization-guide.md:440-448` 给出 `BUILD_VLLM_SUBMODULE=OFF BUILD_DEFAULT_OP_SUBMODULE=OFF BUILD_LMDEPLOY_SUBMODULE=OFF BUILD_SGLANG_SUBMODULE=ON` 的示例，并强调“改哪个子模块的文件就打开对应开关”。通过条件：重编后带宽/输出有变化（不能只信 cos_sim，因为 cos 对缩放不变；`c600-optimization-guide.md:65-70`）。
2. **列出构建 target 与运行时实际 arch**：检查 `CMakeLists.txt:300-310` 的 4-target 列表，记录目标机 `__MACA_ARCH__`（编译探针）与 `mcExtDeviceGetAttribute` attr 6/7 的 `xcoreNNNN`；不要在未验证前把 C600U 固定为 `xcore1500` 或 `xcore1600`。通过条件：两个值都有日志、且 FP8 pack/分支门控（例如 `>=1600 && <1700`）与预期一致；否则先解决 target 冲突。
3. **检查设备名门控与 C550/C600UL 变体**：grep 目标文件中的 `props->name`、`strcmp`、`torch.cuda.get_device_name`、`"C600"`/`"C500"` 判断；C600-UL 可能不匹配精确的 `"MetaX C600-U"`，而 DCP 用更宽的 `'C600' in name`。通过条件：每个门控对目标设备字符串有明确 true/false 结果，并记录 C600U vs C600-UL 的差异。
4. **把 warp/shuffle/barrier 假设改为 C600U 物理模型**：检查所有 `__shfl_*_sync` 的 mask/width 与 `__syncwarp`/`__syncthreads` 使用；C600U 是 64-lane wave + 16-lane shuffle 硬件子组，跨 16 的 offset 走慢路径，组内归约后用 lane 0/16/32/48 广播合并（`c600-optimization-guide.md:131-143`），不要用 xor 蝶形合并组（`:136`）。通过条件：使用 `0xffffffffffffffffULL` 全掩码或显式 width/子组 mask；block 线程数为 64 的倍数（`c600-optimization-guide.md:57,182`）。
5. **重算 SMEM / register / occupancy**：C600U 128 KB shared/AP（多 block 平分）、64K 32-bit regs/AP、255 reg/thread；C500/C550 是 64 KiB/131072 regs。检查 `__launch_bounds__(NT, MIN_BLOCKS)` 与 `NUM_REG×VEC_SIZE` 估算；注意 C600U 上“SPB/多行展开越多越糟”（`c600-optimization-guide.md:213`）与“shared 挤占 warp”（`:50`）的反例。通过条件：寄存器/线程未逼近 255 导致 spill，实际 occupancy 与 AP 数匹配；C500 的 `NT=128/reg=4` 甜点不能直接搬（`:176`）。
6. **按访问模式重设带宽目标**：C600U 单 die 连续流式只读 ~1474 GB/s、copy ~1322、RMW ~1326、triad ~1294；gather 算子只有流式墙约 57%（KDA 纯读 gather 838 GB/s，`c600u_triton_kernel_optimize.md:390-403`）。用“S+C”分解区分 kernel 净流率与 ~5 µs graph 发射地板、~29 µs Python 发射开销（`:84-90,416-424`）。通过条件：目标按访问模式设定；小 shape 不盲目追流式墙。
7. **扫描 `num_warps` 与 tile 体积**：纯流式 C600U 上 `num_warps=1` 常胜（BLOCK_H=1024/bf16 时 nw1 每线程 32B ~1553 GB/s，nw8 4B ~410 GB/s，`c600u_triton_kernel_optimize.md:140-156`）；混合 `tl.dot`+scatter 常 nw4（`:157,468`）。同时计算寄存器悬崖：`32×512/64 = 256 > 255` → spill，带宽崩到 157–339 GB/s（`:481`）。通过条件：分类正确（流式 vs 混合 vs gather+LUT），并对 `TT/nw` 做实测扫描。
8. **对照 Triton/MACA 编译器硬限制**：3D 批量 `tl.dot` 会 launch 时报 “memory size or pointer value too large to fit in 32 bit”；`t[0]`/切片 `t[:,a:b]` 不支持；`make_block_ptr` 的 `block_shape` 必须字面量；`num_stages` 在微 MMA 上 inert；`@jit` 内 `list.append` 不支持（`c600u_triton_kernel_optimize.md:369-382`）。通过条件：改写为 join/reshape/permute/split 或 2D dot；若打算用 `num_stages` 隐藏 SFU/MMA，先做探针证伪。
9. **守住平台专属功能边界**：若目标路径依赖 Humming/TMA/cluster/mbarrier/stream-K，先检查 `humming/maca.py:158-188`、`launcher.py:8-40`、`headers.py:88-128,170-205` 的拒绝条件与 error stub；若依赖 DCP peer merge，检查 `dcp_peer_merge_maca.py:131-169` 的 world/shape/rows/workspace/capture 限制。通过条件：不满足时自动 fallback 而不是静默错误；C500/C550 不尝试启用仅 C600U 路径。
10. **重做 C500/C600U 相反调参的 A/B**：至少覆盖 chunk delta 的 packed H12/BV、H8/T8192 BV16/BV32、sigmoid gating 的 xcore 专用路径、KDA config 集、MHC AP 28/32 阈值、scale_dynamic_quant 的 M/NR/WPB 阈值。通过条件：每个分支在目标卡上有独立的精度（cos_sim≥0.9999 或算子契约）与性能记录；不能把 C500 上实测的配置直接当 C600U 默认。
11. **检查内存/memory-order 与特殊 dtype**：C600U 上避免热路径 atomic、禁 `ldg.u8/i8`（用 b32/b64）、每线程 ≥32B、block 为 64 倍数（`c600-optimization-guide.md:54-57`）；涉及 FP8/FP4 时参照 [MACA 低比特量化契约](../../../kernel/shared/guides/maca-lowbit-fp4-mxfp4-fp8-quantization-rounding-contracts.md) 与 [cu-bridge 宏/ABI 参考](../../maca/guides/cu-bridge-cucc-cuda-to-maca-macros-and-abi-reference.md)，不要在 C600U 上假设 C500 的 FP8 内建行为一致。
12. **保留 fallback 与验证边界**：所有 C600U 门控都应 fail-closed（设备名/形状不满足则回退通用路径），并保留 C550 “family-inherited、无主机验证”的标记；发布前需要目标机的 `mx-smi`、设备属性、编译器版本、`__MACA_ARCH__` dump 与至少一组跨卡对照（见未决问题）。

## 硬件约束方程与执行流

### 1) C600U 资源与并行度方程

设每 AP 有 `P = 4` 个 PEU，每 PEU 最多 `8` warp，每 warp `W = 64` 线程，则每 AP 最大线程数：

```text
T_AP = 4 * 8 * 64 = 2048 threads/AP
```

设一个 block 有 `B` 线程、每线程寄存器估计为 `R`（`NUM_REG × VEC_SIZE + 常量`）、动态 shared 为 `S_block` 字节，则 C600U 的占用受三类上限约束（以软件指南口径）：

```text
blocks_by_threads = floor(T_AP / B)                  # B 必须是 64 的倍数
blocks_by_regs    ≈ floor(65536 / (B * R))           # 64K 32-bit regs/AP；且 R <= 255
blocks_by_smem    = floor(128 KiB / S_block)         # 128 KB/AP 由 4 PEU 共享
occupancy_blocks  = min(blocks_by_threads, blocks_by_regs, blocks_by_smem)
```

这只是上界模型，不是实测 occupancy；C600U 指南的 AP 物理数（32 或 64）与设备报告 `mpc=28` 冲突，grid 预算应使用运行时 `multiProcessorCount`/AP 查询值。`c600-optimization-guide.md:32-48`、`:166-176` 给出“小 block + 多驻留掩盖 barrier 气泡”的策略与反例：若一个 warp 独占 128 KB shared，4 个 PEU 上驻留 warp 数退化为 (1,0,0,0)，occupancy 崩塌（`:50`）。

### 2) 每线程字节数、shuffle 与带宽墙

C600U 流式内核的第一原则：

```text
elements_per_thread = BLOCK_H / (num_warps * 64)
bytes_per_thread    = elements_per_thread * dtype_bytes       # 目标 >= 32 B
```

`c600u_triton_kernel_optimize.md:140-156` 的实测（BLOCK_H=1024, bf16=2B）为：nw4 → 8 B → ~820 GB/s；nw2 → 16 B → ~1450 GB/s；nw1 → 32 B → ~1553 GB/s；nw8 → 4 B → ~410 GB/s。该规律只适用于纯流式；混合 `tl.dot`+scatter 的算子 nw=1 会饿死 MMA/scatter，常选 nw4（`:157,468`）。

Shuffle 归约的正确写法（C600U 指南 `c600-optimization-guide.md:131-143`）：

```text
组内：for i in {8,4,2,1}: v = shfl_down_sync_16(0xffffffffffffffffULL, v, i)
合并：g0 = shfl_sync(0xffffffffffffffffULL, v, 0, 64)
      g1 = shfl_sync(..., 16, 64); g2 = ...32...; g3 = ...48...
      result = op(g0, g1, g2, g3)
```

关键不是“64-lane 归约”本身，而是 **16-lane 子是硬件原生快路径**、跨 16 的 offset 走慢路径；组内归约后只有各组 lane0 值正确，必须用广播读合并，不能再用 xor 蝶形（`:133-136`）。C500 侧的历史经验不能直接复用：若 C500 的最优归约是 64-lane 直接树，在 C600U 上会触发跨子组慢路径。

### 3) 发射地板与 S+C 分解

`c600u_triton_kernel_optimize.md:84-90` 与 `:416-424` 给出小 kernel 的口径：

```text
measured(T) = traffic(T) / (traffic(T)/S + C)
C_graph ≈ 5 µs/kernel（graph 内 noop kernel 发射地板，每多一节点再加 ~3.8 µs）
C_python ≈ 29 µs/launch（Triton Python 发射开销）
```

因此 `<1 ms` kernel 必须用 graph 回放计时；`<50 µs` 的 kernel 即使带宽低也可能是发射稀释。案例 C（DSV4 分页 K-cache 反量化）从 67.6 → 1092.8 GB/s，但 S+C 分解显示净流率 S≈1367 GB/s（只读墙 1474 的 93%），T=16384 要测到 1300 GB/s 需要 S≥1720，超过任何实测流式墙，因此“达不到 1300”是物理不可达，不是 kernel 没优化好（`:567-580`）。移植时先做同样的 S+C 分解，不要在小 shape 上反复调 grid。

### 4) 跨芯片移植执行流（ASCII）

```
C500/C550 kernel (已通过)
   │
   ├─ 1. 构建与 target
   │     CMake: xcore1000/xcore1008/xcore1500/xcore1600 全打包?
   │     目标机: __MACA_ARCH__ = ?   xcoreNNNN = ?   device name = ?
   │     └─ 若 C600U target 冲突: 记录两侧值，不写死 xcore1600
   │
   ├─ 2. 门控改写/保留
   │     props->name=="MetaX C600-U" && warpSize==64?
   │     C550/UL: 精确名字可能不匹配; DCP 用 'C600' in name
   │     └─ 不匹配 → 走 generic fallback（不要静默用 C500 分支）
   │
   ├─ 3. 执行模型
   │     warp=64; shuffle subgroup=16; mask 0xffffffffffffffffULL
   │     block = 64 倍数; per-thread bytes >= 32B (流式)
   │     SMEM <=128KB/AP; regs <=255/thread; 看 occupancy 方程
   │     └─ C500 的 64KiB/131072 regs/104 AP 公式不可用
   │
   ├─ 4. 算子配置 A/B
   │     chunk delta: C600U 不启用 packed H12 BV32/C500 BV16
   │     KDA: 非 C500 4 config / num_warps=1（C500 单 config nw2）
   │     MHC: AP=28 vs 32 两套阈值; Humming/DCP 仅 C600U
   │     └─ 任何“相反调参”都重新测量，不继承 C500 默认
   │
   ├─ 5. 精度/内存序/特殊 dtype
   │     FP8/FP4/UE8M0 契约按低比特卡逐项对照
   │     避免 atomic / ldg.u8/i8; 注意 TMA/cluster/mbarrier 不支持
   │     └─ cos_sim 之外做逐字节/边界值检查
   │
   └─ 6. 计时与结论
         大 kernel burst, 小 kernel graph 回放; S+C 分解
         记录 device props / compiler version / arch dump / 对照结果
```

## Trick / 陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| 16-lane shuffle 子组 + 广播合并 | 避免跨 16-lane 慢路径，降归约延迟 | 需要 64-bit 全掩码；只能读组首值再用 `__shfl_sync` 广播；不能 xor 蝶形合并 | 归约结果数学上仍为 max/sum；顺序变化可能影响浮点加法舍入，需按算子容差 | 组内只有部分 lane 有有效值；或误用 xor 合并导致 60 个 lane 拿垃圾 | 设备执行/同步 |
| 小 block、高驻留（`__launch_bounds__(NT,MIN_BLOCKS)`） | 用多 block 掩盖 barrier 气泡，提高 occupancy | 寄存器/thread 预算 `NUM_REG*VEC+常量` 逼近 255 就 spill；shared 多 block 平分 | 无直接数值影响；寄存器 spill 改变性能但不改数学 | block 太大、寄存器过高、shared 独占导致 (1,0,0,0) occupancy 崩塌 | 调度/资源 |
| 纯流式 `num_warps=1`（每线程 ≥32B） | 增大每线程合并访存，减少发射/调度开销 | 只对纯流式有效；混合 `tl.dot`+scatter 常需 nw4；nw1 可能饿死 MMA | 无直接数值影响；tile 变化可能改变累加顺序与精度 | 混合算子、小 tile 无法覆盖寄存器/延迟；`num_stages` 也救不了 | 调度/性能 |
| 把 C500 的 BV16/BV32/H12 调参直接搬到 C600U | 省调参时间 | 源码已记录 C600U 在 packed H12 回归；BV16 是为 C500 104 AP 的 32 CTA 问题设计 | 数学结果通常不变，但不同 BV 改变状态 tile 数量与浮点归约顺序，需验证 | C600U 上 grid 不足/过量、寄存器 spill、性能回退 | 算子配置/性能 |
| C600U 设备名精确门控 | 避免把 C600U 专属优化误用到其他卡 | 对 C600-UL/改名/大小写脆弱；同一文件内门控粒度不一致（有的带 warpSize，有的不带） | 无直接数值影响；走错分支可能调用不支持的 64-lane 路径或错误 fallback | C600-UL 被拒绝；或设备名误报进入未验证分支；应加 ISA 交叉检查 | 运行时/分派 |
| 用 `mxSmlGetDeviceIsaVersion`/`xcoreNNNN` 判代 | 提供比设备名更结构化的识别 | API 返回值映射依赖平台代码（isa>=16→8.9 不代表 FP8 可用）；旧 driver 可能无 attr 6/7 | 无直接数值影响；误判会导致错误 kernel 选择 | 设备返回未知/0/None；或把 CUDA capability 当硬件能力 | 运行时/ABI |
| Humming MACA 桥启用 TMA/cluster/stream-K | 本来可提升 GEMM pipeline | `maca.py:173-181` 直接 assert 禁；headers 把 unsupported 函数改为编译 error；launcher 禁 TMA/cluster、仅 cuLaunchKernel | 无；但错误配置会在编译/Python 检查阶段失败，不是性能优化 | 任何试图开启 TMA/mbarrier/warp_spec/stream-K/multi_cast 的配置；仅 C600U W4A8/FP8 可用 | 编译/平台门禁 |
| 复用 C500 的 FP8/FP4 数值路径 | 减少移植工作 | C600U 的 FP8 报告（8.7）与 `sm_80` 自述并存；pack 宏区间 1600..1700 与 target 冲突；E2M1/UE8M0 语义需逐项核对 | FP8/FP4/E2M1 的舍入、饱和、NaN/负零都可能不同；必须按低比特契约做位级对照 | 直接把 C500 的 `__builtin_mxc_cvt_pk4_f32tof8` 假设/软件 E2M1 搬到 C600U 而不测；或反过来在 C500 用 C600U pack | 数值/编译 |
| DCP peer merge 放进 CUDA Graph 内首次分配 | 省 graph 内分支 | `try_peer_merge` 在 capturing 时直接返回 None，不在 graph 内分配/做 CPU all_gather；workspace 上限 8×64 MiB/group | 无；保证已有 captured pointer 稳定 | 在 graph capture 内首次触发 workspace 分配，返回 fallback 或断开图 | 运行时/图捕获 |
| 只改 `__MACA_ARCH__` 宏或 CMake target 就认为完成迁移 | 省去设备/ISA 检查 | 运行时可能加载其他 image；C600U target 未定；C550 无主机验证 | 无直接数值影响；但错误分支（如 FP8 pack vs software）会改变结果 | 未打印 `__MACA_ARCH__`/xcoreNNNN/device props；未做跨卡 A/B | 构建/验证 |

## 源码证据（固定 HEAD）

以下均为 MetaX-MACA 固定源码快照；正文引用使用 `repo/path:start-end` 形式。

| 来源 | 固定 HEAD | 关键文件/行 | 读到的约束 |
|---|---|---|---|
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:24-57,129-186,211-219,432-448,459-477,1009-1027` | C600U warp64/shuffle16、AP 32/64 冲突、SMEM128KB/L2 2MB/255 regs、build/checklist、FP8 pack 与 `__MACA_ARCH__==1600` |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:57-90,369-382,466-484,531-580` | C600U Triton 硬件表、编译器硬限制、反直觉坑、S+C/发射地板/案例 C |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/CMakeLists.txt:300-310`；`mcoplib/op/scale_dynamic_quant.cu:21-30,65-96,570-643` | 四 target 列表、C600U 28 AP/1.26TB/s 注释、FP8 pack 区间、M/NR/WPB 分派 |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/op/moe_init_routing_v4.cu:155-163,1857-1914` | C600U 设备名/warp64 门控与 mode5/mode3/9/direct scatter 条件 |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:1-51,569-631,1585-1599` | xcore1000/1008=C500 device image、half-W BV32、C500 BV16 Hgemm-PERM 条件 |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:1-69,818-916,952-1021` | xcore1000/1008 探测、C500/C600U 相反调参（H12 packed、BV16、T64/H64、tail-free） |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:1-37`；`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update.py:1165-1180,1303-1365` | xcore1000 专用 sigmoid gating 候选、workspace/base 门控 |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:54-63,109-143` | xcore1000/1008（arch 80）单 config 与其余 4 config |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/tilelang_mhc_post.py:11-18,116-200` | PassConfig 禁 warp-specialized/TMA、register-usage-level10、AP 28/32 两套阈值与 baseline |
| vLLM-metax | `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `vLLM-metax/vllm_metax/platform.py:782-801` | `mxSmlGetDeviceIsaVersion` → capability 8.9/8.6/8.0 映射 |
| sglang | `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-200`；`sglang/python/sglang/srt/layers/quantization/humming/launcher.py:8-40`；`sglang/python/sglang/srt/layers/quantization/humming/headers.py:88-128`、`sglang/python/sglang/srt/layers/quantization/humming/headers.py:170-205` | C600U W4A8/FP8 门控、num_threads%64、cp.async stages2、禁 stream-K/TMA/mbarrier/warp_spec、TMA/cluster 禁用、error stub、shuffle/E8M0 修正 |
| sglang | `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:1-9,106-169` | DCP 限制 rows≤64/8 workspace/64MiB、world4/shape(64,512)/bf16/lse/sink、`'C600' in name`、graph capture 边界、mxcc xcore1610 |
| mcoplib | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:20,225-281`；`mcoplib/mcoplib/triton_quantize_k_cache.py:52-57` | `_USE_C600_` BLK 选择、C500 `METAX C500` 1-warp/其余 4-warp 门控 |

## 未决问题与验证边界

- **无跨卡主机实测**：本卡所有硬件数字来自源码注释/软件指南与现有硬件卡；`status: draft`、`verify.unverified`。C500/C550/C600U 的 AP 数、shared/L2、实际可用 FP8/FP4、bandwidth 墙与 launch 配置都需要在目标机用 `mx-smi`、`torch.cuda.get_device_properties`、`mcExtDeviceGetAttribute` 与微基准重新测量。
- **C600-U 编译 target 未决**：`mcoplib/CMakeLists.txt:300-310` 同时发射 `xcore1000/xcore1008/xcore1500/xcore1600`；`op/scale_dynamic_quant.cu:65-96` 注释把 1600..1700 关联 C600-U，`c600-optimization-guide.md:1019` 又称 C600=`__MACA_ARCH__==1600`，而旧 registry 写 C600-U=`xcore1500`（见 [compiler-targets](compiler-targets.md) 与 [c600u-software-evidence](c600u-software-evidence.md)）。需要在 C600U 上 dump 编译器预定义宏、`mxcc --version`、runtime ISA 与 kernel 实际执行分支，才能选定唯一 target。
- **C600U AP 计数与 mpc 冲突**：指南内部“物理 32 AP” vs “物理 64 AP”，设备 `multiProcessorCount` 报 28，Triton 指南写 64 AP；grid/occupancy 模型只能按实际查询值调，不能按 32 或 64 固定。`mcoplib/mcoplib/tilelang_mhc_post.py:17-18` 又把 28/32 作为 C600U/C600UL 两个 tuning key，说明软件侧已经在用“查询值”而非物理数。
- **C550 证据边界**：C550 的 104 AP/64-lane/2048 thread/64 KiB shared/131072 regs/8 MiB L2/xcore1000 target 仍是 C500 family-inherited；没有 C550 主机验证或独立 offload target 证据（[c550](c550.md)）。C550 与 C600U 不得互推 FP8/FP4 或带宽/容量。
- **C600U capability 与 FP8 报告冲突**：`vllm_metax/platform.py:786-800` 把 `isa>=16` 映射为 CUDA capability 8.9，而 `humming/maca.py:161-164` 注释称 C600U 报告 CUDA 兼容 8.7 但实现 FP8；`c600-optimization-guide.md:26` 又写只支持 `sm_80` 及以下特性。三者是不同层的“兼容级别/能力标签/指南自述”，不能互相替代；需在目标机用实际 `cudaDeviceProp`、runtime ISA、FP8 kernel 运行验证。
- **C600U 硬件参数（shared/L2/reg）来源是软件指南**：`c600-optimization-guide.md` 与 `c600u_triton_kernel_optimize.md` 不是设备查询日志；`c600u-software-evidence.md` 也明确 AP 32/64 冲突与无主机验证。shared 128 KB/AP、L2 2 MB、L1 32 KB、255 reg/thread 只能标记为“C600-U 软件指南口径”，不能当作已测规格。
- **Triton/MACA 版本限制**：`c600u_triton_kernel_optimize.md:369-382` 的硬限制基于 triton 3.6.0 / maca 3.8.2；更高版本是否修复 3D batch dot、static index、`make_block_ptr` 变量、`num_stages` inert、`list.append` 等未确认。移植前应以目标环境的编译器版本重新验证。
- **Humming/DCP 的实验/限制属性**：`humming/maca.py:1-5` 自述 experimental、opt-in；`dcp_peer_merge_maca.py:1-9` 自述 experimental、disabled unless explicitly requested，且 DCP 的 `xcore1610` 编译目标与 `'C600' in name` 不是通用 C600U 支持声明；不要把这些路径当跨卡默认。
- **“相反调参”的泛化边界**：`triton_sglang_chunk_delta_h.py:875-916` 的分支只对 packed H12/T8192/N4 等精确 shape family 有证据；`H8/T8192` BV16 只对 C500 的 32-CTA 问题有解释；C600U 上的最优 grid/BV 仍未知。其他未列 shape 可能需要独立 autotune。
- **数值/精度未在 C600U 复测**：C600U 指南提到的 FP8 pack 与 `__MACA_ARCH__==1600` 只说明软件门控；FP8/FP4/E2M1/UE8M0 的舍入、饱和、NaN/负零一致性需按 [低比特量化契约](../../../kernel/shared/guides/maca-lowbit-fp4-mxfp4-fp8-quantization-rounding-contracts.md) 逐项做位级对照；本卡不做精度承诺。
- **小 kernel 计时口径**：`c600u_triton_kernel_optimize.md:84-90` 的发射地板（graph ~5 µs、Python ~29 µs）来自特定机型/版本；其他环境需重新测 C，S+C 分解仍适用但常数会变。

## 相关卡

- [C500 硬件卡](c500.md)
- [C550 产品档位与继承边界](c550.md)
- [C600-U 软件证据：设备名、构建 target 与 AP 报告冲突](c600u-software-evidence.md)
- [编译器目标与 device link](compiler-targets.md)
- [跨芯片架构约束与宏分派](cross-chip-arch-constraints-and-macro-dispatch.md)
- [MACA 执行模型](maca-execution-model.md)
- [MACA 存储层次](memory-hierarchy.md)
- [cu-bridge / cucc：CUDA→MACA 宏、头文件与 ABI 迁移参考](../../maca/guides/cu-bridge-cucc-cuda-to-maca-macros-and-abi-reference.md)
- [MACA 低比特量化契约：FP8 / MXFP4 / NVFP4 / E2M1](../../../kernel/shared/guides/maca-lowbit-fp4-mxfp4-fp8-quantization-rounding-contracts.md)
- [MACA 算子路线选择：mcBLASLt / mcTlass / mcoplib / mcTriton](../../../kernel/shared/guides/maca-kernel-route-selection-mcblaslt-mctlass-mcoplib-mctriton.md)
- [mxcc 编译参数、LLVM pass 与 spill 诊断](../../../kernel/shared/guides/mxcc-compiler-flags-llvm-passes-and-spill-diagnosis.md)
- [C550 FP4 概念卡](../../maca/concepts/hyp-c550-fp4.md)
