---
type: Optimization
title: 'MACA 收缩类流水线：Dense GEMM、FP8 量化、MoE Grouped 与稀疏 SIMT'
description: 固定 4 仓（mcTlass/mcoplib/mcSparse/DeepEP）的 contraction 类主循环：mcTlass 2-stage MmaMultistage 与 Builtin/MultipleLdg 拷贝原语、mcoplib hgemm_gptq singular/even 16 KiB SMEM 与 gptq_prefer_no_atomic、AWQ 休眠核、FP8 1x128/128x128 量化与 Slot 2 VALU 竞争、MoE grouped/route/quant、PEUS=416 尾波调度、mcSparse wave-64 SpMM/SpMV/SpGEMM，以及 NVIDIA SM80/SM90 门控不可达内核审计；status draft，无 C500 上机复测。
tags:
- task.optimization
- task.design
- task.validation
- topic.operators
- topic.hardware
- topic.performance
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mctlass-multistage
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L601-L608
  locator: include/mctlass/gemm/threadblock/mma_multistage.h
  role: implementation
- key: mctlass-memory
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L417-L455
  locator: include/mctlass/arch/memory_sm80.h
  role: header
- key: mctlass-default-mma
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/default_mma.h#L330-L358
  locator: include/mctlass/gemm/threadblock/default_mma.h
  role: implementation
- key: mctlass-layout
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/layout/tensor_op_multiplicand_sm75.h#L264-L287
  locator: include/mctlass/layout/tensor_op_multiplicand_sm75.h
  role: header
- key: mctlass-sparse
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/mma_sparse_sm80.h#L50-L56
  locator: include/mctlass/arch/mma_sparse_sm80.h
  role: header
- key: mctlass-swizzle
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/threadblock_swizzle.h#L111-L212
  locator: include/mctlass/gemm/threadblock/threadblock_swizzle.h
  role: implementation
- key: mctlass-grouped-visitor
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/kernel/grouped_problem_visitor.h#L223-L343
  locator: include/mctlass/gemm/kernel/grouped_problem_visitor.h
  role: implementation
- key: mcoplib-gptq
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/hgemm_gptq.h#L3661-L3690
  locator: op/vllm/quantization/gptq/hgemm_gptq.h
  role: implementation
- key: mcoplib-gptq-launcher
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/q_gemm.cu#L1578-L1648
  locator: op/vllm/quantization/gptq/q_gemm.cu
  role: implementation
- key: mcoplib-awq
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/awq/Hgemm_nn_128x32x128_8m1n8k_awq.hpp#L245-L315
  locator: op/vllm/quantization/awq/Hgemm_nn_128x32x128_8m1n8k_awq.hpp
  role: implementation
- key: mcoplib-awq-dormant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/awq/gemm_kernels.cu#L25-L30
  locator: op/vllm/quantization/awq/gemm_kernels.cu
  role: implementation
- key: mcoplib-fp8-quant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/quantization/fp8_quantize_kernel.cu#L106-L205
  locator: op/sglang/csrc/quantization/fp8_quantize_kernel.cu
  role: implementation
- key: mcoplib-quant-utils
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh#L55-L100
  locator: op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh
  role: header
- key: mcoplib-fp8-blockwise
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/fp8_blockwise_moe_kernel.cu#L711-L812
  locator: op/sglang/csrc/moe/fp8_blockwise_moe_kernel.cu
  role: implementation
- key: mcoplib-grouped
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/grouped_gemm_cuda.cu#L146-L213
  locator: op/sglang/csrc/moe/grouped_gemm_cuda.cu
  role: implementation
- key: mcoplib-moe-routing
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L227-L296
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: mcoplib-moe-gate
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/fused_moe_gate.cuh#L59-L140
  locator: kernel/fused_moe_gate.cuh
  role: implementation
- key: mcoplib-guides
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L24-L50
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: mcsparse-config
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/include/mcsp_config.h#L4-L8
  locator: mcsparse/src/include/mcsp_config.h
  role: header
- key: mcsparse-spmm
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level3/spmm/csr_spmm_device.hpp#L10-L89
  locator: mcsparse/src/kernels/level3/spmm/csr_spmm_device.hpp
  role: implementation
- key: mcsparse-spgemm
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/extra/spgemm/mcsp_spgemm_origin_gpu.cpp#L185-L293
  locator: mcsparse/src/kernels/extra/spgemm/mcsp_spgemm_origin_gpu.cpp
  role: implementation
aliases:
- maca-contraction-gemm-moe-sparse
- hgemm_gptq
- mcTlass MmaMultistage
- FP8 block-scale MACA
- Grouped GEMM MACA
- mcSparse SpMM SpGEMM
- PEUS 416
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: mctlass-2stage-pipeline
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mctlass-multistage
  - mctlass-memory
  - mctlass-default-mma
  - mctlass-layout
  note: 公有 mcTlass 2.20.2 的 MacaTag=true 特化强制 Stages=2；CacheOperation::Builtin 特化直接调 _vmov_cp_async（不看 MACA_CP_ASYNC_ACTIVATED），MmaMultistage 在 Builtin/Builtin 用 arrive(64*64+128*10)+barrier；MultipleLdg 族用 load_global_async128 + arrive(64+3)，MultipleLdg64/ConflictFree 用 arrive(64)；TensorOpMultiplicand64 用 wave-64 tile stride 64 与 XOR swizzle。
- id: hgemm-gptq-pipeline-and-routing
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcoplib-gptq
  - mcoplib-gptq-launcher
  note: hgemm_gptq 256 线程=4 waves、16 KiB static SMEM、4 CTA/AP；singular(32/40 padding) 与 even(64/72) 双内核；gptq_prefer_no_atomic 默认 (m<=4&&tiles_k<=3&&tiles_n*tiles_k<=8)||(m<=64&&tiles_k<=2)；split-K 用 blocks=PEUS=416 与 iters 回退；无 arrive_gvmcnt，仅同步 predicated LDG 与 barrier_bsm。
- id: fp8-quant-and-slot2
  kind: code
  section: Trick 五问速记
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcoplib-fp8-quant
  - mcoplib-quant-utils
  - mcoplib-fp8-blockwise
  note: 四仓没有融合 block-scale MMA；fp8_blockwise_moe_kernel.cu 是 CUTLASS SM90/SM100 且 host getSMVersion 只允许 90/100/103（C500=80 抛 NOT_IMPLEMENTED）；MACA 原生把 block-scale 拆成独立 VALU 量化 kernel + 软件 fp8_to_float（__maca_cvt_fp8_to_halfraw 在 >=890 损坏）；cvt_pk4_f32tof8 仅 __MACA_ARCH__ 1600..1699；非饱和 >464 变 NaN，需钳 ±448。
- id: grouped-moe-and-ex-boundary
  kind: code
  section: 不可达内核审计与适用边界
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcoplib-grouped
  - mcoplib-moe-routing
  - mcoplib-moe-gate
  note: 默认 grouped GEMM 为 NUM_STREAM=4 逐 expert mcblasGemmEx + events，无 device persistent；MCTlassEx API（mctlassContiguousGroupedGemm/mctlassMoeGemm/MacaMaskedGroupedGemm）不在公有 mcTlass 且无 CMake target；moe_init_routing_v4 先量化再 gather，C600-U 设备名门控 inverse sort/2-row/direct scatter；CUTLASS SM90/100 路径在 C500 不可达。
- id: tail-wave-and-sparse
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mctlass-swizzle
  - mctlass-grouped-visitor
  - mcsparse-config
  - mcsparse-spmm
  - mcsparse-spgemm
  note: c_slots=104*N_cta；mcTlass get_log_tile 2/4/8 分组与 grouped visitor advance(gridDim.x)（kDeviceOnly 用 32-lane mask，在 wave64 有风险）；四仓无 Stream-K；hgemm blocks=PEUS=416 把尾波摊入 iters；mcSparse WARP_SIZE=64、512 线程=8 waves、1 行×8 列 SpMM，SpGEMM 9 桶哈希 H=8192 numeric 96 KiB(float) 超 C500 64 KiB。
- id: unreachable-nvidia-gates
  kind: code
  section: 不可达内核审计与适用边界
  scope:
    platforms:
    - c500
  evidence:
  - mcoplib-fp8-blockwise
  - mctlass-sparse
  note: marlin/qserve/dsv3_fused_a_gemm/router/fp8_blockwise/nvfp4_blockwise 受 host getSMVersion 或 __CUDA_ARCH__ 门控；mxcc 不定义 __CUDA_ARCH__ 使 device body 为空；mcTlass 2:4 sparse 被 #if 0 禁用；不得作为 MACA C500 活跃路径。
gaps:
- 本卡所有周期/字节模型为静态指令序与公式推导，未在 C500 上实测；源码注释中的 3.8us/launch、扫描 -2.3%/-30.1%/-110..-238%、split_k ~2^-13 偏差等数字均为 source-reported。
- mcTlass GroupedProblemVisitor 的 kDeviceOnly 32-lane 掩码在 MACA wave64 上的运行行为未验证；mcSparse SpGEMM H=8192 桶在 C500 上的 launch 失败与 csr2csr_compress ballot 64-lane 语义未实机确认。
- 公有 mcTlass 2.20.2 不是 SDK 头集合；真实编译以已安装 MACA SDK 头与 consumer 副本为准。
---
# MACA 收缩类流水线：Dense GEMM、FP8 量化、MoE Grouped 与稀疏 SIMT

## 核心结论与范围

本卡合并 4 个固定仓（`mcTlass@3d125cdd`、`mcoplib@39511c53`、`mcSparse@d4639412`、`DeepEP@3885404f`）的 contraction（矩阵收缩/稀疏收缩）证据，所有非矩阵/调度类内容见 [cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md) 与 [maca-gather-scatter-paged-kv-moe-ep-overlap](maca-gather-scatter-paged-kv-moe-ep-overlap.md)。基础硬件预算沿用 [c500](../../../metax/hardware/guides/c500.md)、[c500-vector-unit](../../../metax/hardware/guides/c500-vector-unit.md)、[double-buffering](double-buffering.md)、[async-copy-maca](async-copy-maca.md)、[swizzling](swizzling.md)。

- **C500 上真正可编译且 MACA-native 的 dense GEMM 主循环**只有三类：mcoplib 手写 `hgemm_gptq`（W4/W8×W16A16，已接入 `q_gemm.cu`）、mcoplib 休眠的 AWQ `Hgemm_nn_128x32x128_8m1n8k_awq`（include 被注释、无调用点）、以及公有 mcTlass 的模板族（供上层库调用）；mcoplib 这些文件本身不调用公有 mcTlass GEMM。
- **FP8 block-scale 在四仓中没有融合进 MMA 的主循环**：`op/sglang/csrc/moe/fp8_blockwise_moe_kernel.cu` 是 CUTLASS SM90/SM100 且 host 门控拒绝 C500；MACA 原生把 block-scale 拆成独立的 VALU 量化 kernel（`fp8_quantize_kernel.cu`、`scale_dynamic_quant.cu`、`fused_silu_mul_block_quant.cu` 等）与软件 `fp8_to_float` 解码（`quant_utils.cuh`）。
- **Slot 2 是 4-bit/FP8 权重反量化的真正瓶颈**：hgemm_gptq 每 K-slice 约 200 条 VALU 对 16 条 MMA（`I_valu/I_mma≈12.5`）；AWQ 每 K-tile 约 240–272 条 VALU 对 32 条 MMA（≈8:1）；软件 FP8 解码 + BF16 MMA 估算约 48–66 条 VALU/MMA（≈12–16:1）。
- **MCTlassEx 不存在于公有 mcTlass 2.20.2**：`GemmUniversalMode` 只有 kGemm/kGemmSplitKParallel/kBatched/kArray/kInvalid；`mctlassContiguousGroupedGemm`/`mctlassMoeGemm`/`MacaDefaultMaskedGroupedGemm`/`MacaMaskedGroupedGemmAdapter` 均为 SDK-only，mcoplib 也没有对应 CMake target。
- **mcSparse 是纯 SIMT/warp-shuffle**：无 2:4、无 Tensor Core；`WARP_SIZE=64`（`__MACA__`），去掉了每步 `__syncwarp()`；SpMM/SpMV 每行/列以 wave 分块，SpGEMM 按 row-A nnz 9 桶哈希；固定 HEAD 有 C500 SMEM 越界风险（H=8192 numeric 桶 96 KiB float / 80 KiB half）。

## 数学结构与 Shape-Regime 切换表

### 代数结构（仅源码实际使用的性质）

1. **仿射量化反量化**：`W = s_g * (q - z_g)`；hgemm_gptq 对每个权重显式做 `(q−z)*s` 后喂 bf16/fp16 MMA，**没有把 scale 提到 K 求和之外**（不做 `s·Σxq − s·z·Σx` 因式分解），因此 VALU 反量化是主路径（`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:440-485`）；AWQ 在 int16/整数域做 `q−z`，转 half 后 `__hmul` 乘 fp16 scale（`mcoplib/op/vllm/quantization/awq/awq_4bits.cuh:88-151`）。源码注释明确 split-K 会重复反量化同一 B（`hgemm_gptq.h:28-29`）。
2. **按组独立与 K 分块结合律**：`quant_group=32/64/128/2^n`，K 可切成 `BLOCKS_K=quant_group/SLICE_K` 子步无需跨组通信；`TileManager` 以 K-first 顺序遍历 `tiles_k`，使同一 N 列的连续 K tile 复用 scales/zeros（`hgemm_gptq.h:224-318`）。K 分块相加满足结合律，但 split-K 跨 block 用 FP32 `atomicAdd` 合并，IEEE-754 非结合使结果随 block 完成顺序变化（`hgemm_gptq.h:1116-1127,1919-1930`）。
3. **MoE 专家独立**：`Y_e = X_e W_{1,e}` 与 `O_e = A_e W_{2,e}` 按 expert 分段，不同 expert 间无数据依赖，可把 E 个 GEMM 作为 grouped/batched 问题；combine 是每个 token 的 topk 项 FP32 加权和，顺序按 rank/topk 固定（`mcoplib/op/sglang/csrc/moe/grouped_gemm_cuda.cu:146-213`）。
4. **量化与路由可交换**：`moe_init_routing_v4` 明确 “Quantize once per input token, then gather the encoded row K times. This is valid for these expert-independent quantizers and avoids K repeated reductions”（`mcoplib/op/moe_init_routing_v4.cu:227-229`）；该交换仅在 per-token/per-group 量化（不依赖跨 token 归一化）时成立。
5. **Top-k 排序网络**：`warpSortDescending` 是 `(weight,index)` 打包值的 compare-exchange 网络（bitonic 变体，width=2..WARP_SIZE，`__shfl_xor_sync`），纯寄存器/shuffle；tie 按 `weight_eq` 分支与 index 规则确定（`mcoplib/kernel/fused_moe_gate.cuh:59-140`）。
6. **稀疏行独立与哈希合并**：SpMM 每行 `Σ_{j∈nz(i)} a_ij B[j,col]` 按行分块/按列分 wave，行内 nonzeros 用步长 `WARP_SIZE` 分给 lane 再归约（`mcSparse/mcsparse/src/kernels/level3/spmm/csr_spmm_device.hpp:10-89`）；SpGEMM 在共享内存建 `(col→acc)` 哈希，遍历 A 行非零与 B 行乘加后压缩（`mcSparse/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp`、`mcsparse/src/kernels/extra/spgemm/mcsp_spgemm_origin_gpu.cpp:185-293`）。哈希/遍历顺序决定 FP 加法顺序，但对固定输入与固定桶配置确定。
7. **双射 swizzle / packing**：mcTlass `TensorOpMultiplicand64` 的 XOR 地址置换与 `CrossOffset=bid^group_id`（`mcTlass/include/mctlass/layout/tensor_op_multiplicand_sm75.h:344-372`、`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:212-222`）、AWQ `SWIZZLE_INDEX(index,phase)=index^phase`（`Hgemm_nn_128x32x128_8m1n8k_awq.hpp:16`）都是对合双射，不改变逻辑元素与累加顺序；hgemm `shuffle_gptq_4bit_word` 是打包字列重排（双射）。

| Shape/Regime 区间 | 硬件瓶颈 | Tile & Stage | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| mcTlass 默认 half/bf16/int8/fp32 GEMM（任意 MNK） | Slot 2 MMA + Slot 4 LDS + HBM/occupancy | InstructionShape `GemmShape<16,16,32/sizeof(ElementA)>`；`kStages=2`（MacaTag 强制） | 2-stage ping-pong；Builtin `cp_async`→`_vmov_cp_async`，copy 前 `arrive(64)`，stage 切换 `barrier()`；warp frag 双缓冲 | `mcTlass/include/mctlass/gemm/threadblock/default_mma.h:330-358,392-420`；`mma_multistage.h:711,1399,2078,2703` |
| mcTlass MultipleLdg / MultipleLdg64 / ConflictFree layout | Slot 4 bank 冲突 / 寄存器压力 / GVM 阈值 | Stages=2 | `load_global_async128` 进寄存器缓冲再显式 STS；MultipleLdg `arrive(64+3)`（GVM≤3），MultipleLdg64/ConflictFree `arrive(64)`（GVM≤0）；MultipleLdg64 用 `share_offset_64` 奇偶 warp 偏移 | `mma_multistage.h:3341,4101,4796,5519`；`default_mma_core_sm80.h:3744-3761,3870-3887,4013-4017` |
| mcTlass `Stages ≠ 2` | 深流水隐藏 HBM，但 SMEM 线性增长 | `S_cta = Stages*(TileM+TileN)*TileK*bytes` | 仅 `MacaTag=false`/直接实例化的非 16×16×16 指令透传 Stages；若 CacheOp=Global/Always 则 cp_async 退化为同步 store + `__syncthreads` | `default_mma.h:627-659`；`mma_multistage.h:601-608` |
| hgemm_gptq decode/small-k（no-atomic） | 3-launch 固定开销（源码注释 ~3.8us/launch）+ B 权重 HBM；VALU dequant 次之 | `BM=1..2, BN=16(256 N), BK=quant_group/32≤4`；16 KiB static SMEM 单 stage 寄存器双缓冲 | `gptq_prefer_no_atomic()` 为真 → `grid=(1,chunks,tiles_n)`，块内顺序 K + 单次 `write_c_pre`；省 clean_zero/all_reduce | `hgemm_gptq.h:3684-3689`；`q_gemm.cu:1592-1606`；`hgemm_gptq.h:3723-3784` |
| hgemm_gptq 一般 prefill / 大 K（split-K） | K 方向并行 + HBM/L2 + FP32 atomic；VALU 与 MMA 争 Slot 2 | `BM=1..4, BN=16/8, BK=1/2/4`；singular(BK odd)/even(BK even) | split-K atomic：`grid=(blocks≤416, chunks, 1)`，`blocks=PEUS=416`，`iters=ceil(total_tiles/PEUS)` 并 while 回退；K-first 合并写回 | `hgemm_gptq.h:3765-3784,3821-3834`；`q_gemm.cu:1716-1775` |
| hgemm_gptq 大 M（m>64） | 输出写回 + A 读；B 在 chunks 间 L2 复用 | BM 被 host 硬限 ≤4（一次最多 64 行） | host 分成 `chunks=total_m_blocks/4` 与余数两次 launch；`blockIdx.y=chunks` 连续分块 | `q_gemm.cu:1584-1590,1716-1775` |
| hgemm_gptq 非支持 shape（bit=2/3 或 group_size 非 2 的幂/<32） | — | — | 退化到标量 `gemm_q_grouped_kernel`（每线程 1 列，逐 group 串行，无 MMA） | `q_gemm.cu:1868-1871` |
| AWQ 128×32×128（休眠） | Slot 2 VALU（~272 VALU vs 32 MMA）+ HBM | 固定 tileM=128,tileN=32,tileK=128；32 KiB SMEM；4 slots×64 wave | 同步式双缓冲：B 用 `ldg_b128_bsm_async`（GVM→BSM 直达），A 用 `ldg_b32_reg_async`；`arrive_gvmcnt(8/4/0)` 与 `arrive_bsmcnt(0)`；`SWIZZLE_INDEX` | `Hgemm_nn_128x32x128_8m1n8k_awq.hpp:109-143,245-315`；`gemm_kernels.cu:25-30` |
| FP8/INT8 per-token/per-group 量化（1×128、group 16..128） | Slot 2 VALU（expf/rcpf/cvt_pk4/shfl）+ HBM bf16→8-bit | 16-lane 子组或 64-lane wave/行；每线程 8–32 元素（16–32B）；无 MMA | 寄存器常驻整组 / epilogue 融合（SiLU*mul+quant、SwiGLU+dq+scatter）；16-lane shuffle 归约；arch1600 `cvt_pk4_f32tof8` | `fp8_quantize_kernel.cu:106-205`；`scale_dynamic_quant.cu:49-95`；`per_token_group_quant.cu:204-341,370-377` |
| FP8/INT8 blockwise MoE（CUTLASS SM90/100） | —（C500 不可达） | SM90 `<128,1,128>`/`<1,128,128>`；SM100 256×32×128/128×128×128/64×128×128 | host `getSMVersion()` 仅允许 90/100/103，否则 `TORCH_CHECK_NOT_IMPLEMENTED`；C500=80 直接失败 | `fp8_blockwise_moe_kernel.cu:302-324,462-495,711-812`；`op/sglang/include/utils.h:249-257` |
| Grouped GEMM 默认（bf16/fp16/fp32，b=[E,in,out]） | 小 M_e 的库 launch/尾波；4×L2 工作集 | 无显式 tile（交给 mcblas） | `NUM_STREAM=4` pool streams + per-expert `mcblasGemmEx` 轮转 `i%4`；current stream event 前后同步；单调用 grouped-batched 被注释 | `grouped_gemm_cuda.cu:14,38-128,146-213,400-460` |
| MCTlassEx masked/contiguous grouped（本快照不构建） | 若可用：int8 MMA + epilogue `ScaleAvBv` | masked 配置 threadblock 128×128×256、warp 64×64×256、instr 16×16×16；int8 单 stage 64 KiB | `mctlassContiguousGroupedGemm`/`mctlassMoeGemm`/`MacaDefaultMaskedGroupedGemm` 需 `mctlass_ex.h`；无 CMake target | `grouped_gemm_mctlass_int8_cuda.cu:1-80`；`moe_fused_w4a16_cuda.cu:1-115`；`gemm_tn_configure.h:17-24,42-94` |
| MoE gate/route/scatter/swiglu（MACA 原生） | Slot 2 shuffle sort/exp + HBM；smem hash/counts | `fused_deepseek_topk<256,8,2,8>`；1-group 用 WAVE_SIZE=64；`moe_init_routing_v4` 256 线程；`moe_swiglu_dq` 64-lane/row | 32/64-lane bitonic sort；16-lane shfl max；CUB sort+scan；`quantize_groups`（BlockReduce 128）；C600-U 设备名门控 warp-group/2-row/direct scatter；`wave_counts` 无 barrier 归约 | `fused_moe_gate.cuh:142-340,395-436`；`moe_init_routing_v4.cu:155-162,227-296,1850-1990`；`moe_swiglu_dq.cu:68-110,187-217` |
| mcSparse SpMM CSR NN/NT/batched/Blocked-ELL | HBM gather + 归约；短行并行度不足 | 512 线程=8 waves：1 行×8 列（每列 1 个 64-lane wave）；NN 无 smem、NT 动态 smem `512*sizeof(valType)` | NN：每 lane `j=row_start+lane;j+=WARP_SIZE` 累加 + `warpReduceSum<64>`（MACA 无 `__syncwarp`），lane==63 写；NT：smem 树归约 | `csr_spmm_device.hpp:10-89,91-222`；`mcsp_spmm_gpu.cpp:55-78,101-160,251-308` |
| mcSparse SpMV scalar/vector/ELL | 短行串行 / 长行 HBM + smem 树 | scalar `nElem=512`（MACA；非 MACA 1024）；vector `nElem=512,gElem=8` | scalar 每线程 1 行串行；vector 每行 1 wave + smem 树；ELL `ell_k < WARP_SIZE/2`（MACA 32）走 scalar 否则 vector | `mcsp_spmv_gpu.cpp:185-198,213-260,290-305`；`csr_vector_device.hpp:26-76` |
| mcSparse SpGEMM 9 桶哈希 | HBM + 哈希 smem；C500 上 H=8192 numeric 96 KiB(float)/80 KiB(half) 超 64 KiB | WarpRow `<128,16>`,`<256,32>`；BlockRow `<128,256>`…`<512,8192>`；>8192 MultiRow `CHUNK=2048` | nnz 阶段与 numeric 阶段按 row-A nnz 分桶，host 读回 8 桶大小后逐桶 launch；smem=`H*(idx+val+2*short)` | `mcsp_spgemm_origin_gpu.cpp:185-293,440-730` |
| NVIDIA 来源 GEMM/sparse（marlin/qserve/dsv3/router/fp8_blockwise/nvfp4） | —（C500 不可达/非 MACA 原生） | 4-stage PTX / m16n8k32 s8 / SM90 TMA+WGMMA | host `getSMVersion()` 或 `__CUDA_ARCH__` 门控；mxcc 不定义 `__CUDA_ARCH__`，device body 为空 | `marlin.cuh:24-28,56-95`；`qserve_w4a8_per_chn_gemm.cu:30,40-59,76,129,677-678`；`dsv3_fused_a_gemm.cu:34,536,582-597,658-659`；`op/vllm/dsv3_fused_a_gemm.cu:42-57,67,884` |
| mcTlass 2:4 稀疏 | — | — | `#if 0 //mctlass not support sparse mma` 禁用；无 MACA builtin | `mcTlass/include/mctlass/arch/mma_sparse_sm80.h:50-56` |

## 硬件约束方程与单轮迭代时序

### SMEM 字节方程（逐项可复算）

1. **mcTlass MmaMultistage**：`S_stage = (ThreadblockShape::kM + ThreadblockShape::kN) * ThreadblockShape::kK * sizeof(ElementAB)`，`S_cta = kStages * S_stage`（MmaMultistage 只用 shared_storage 存 A/B 多 stage，无额外 epilogue smem）。
   - `128×128×32` half：`S_stage = (128+128)*32*2 = 16,384 B`；2 stage = **32,768 B** → `floor(65536/32768)=2 CTA/AP`；4 stage = 65,536 B → 1 CTA 且无余量；3 stage = 49,152 B → 1 CTA。
   - `128×128×64` int8：`S_stage=256*64*1=16,384 B`（同上）；`128×128×32` float：`S_stage=256*32*4=32,768 B`，2 stage=65,536 B → 1 CTA。
   - `64×64×32` half：`S_stage=128*32*2=8,192 B`；2 stage=16,384 → 4 CTA/AP；4 stage=32,768 → 2 CTA/AP。
   - 约束：`Shape::kK % (512 / sizeof_bits<Element>) == 0`（512-bit / 64B 对齐；half kK%32、int8 kK%64、float kK%16），见 `mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:783,1457-1459,2765,3397,4191`。
2. **mcoplib hgemm_gptq（singular，`smem_base[0x4000]` = 16,384 B）**：
   - A 区：`PAD_SLICE_K=40` half/行，每行 40/2=20 FragA（4B）=80 B；`S_A = 16*BM*20*4 = 1,280*BM B`（BM=1..4 → 1,280/2,560/3,840/5,120 B，均 ≤0x2000=8,192 B）。
   - scales 预留 `0x2000..0x3000` 4,096 B，实际 `64*N_ITERS*2 ≤512 B`；zeros 预留 `0x3000..0x4000` 4,096 B，实际 `64*N_ITERS*4 = 1,024 B`（N_ITERS=4）。
   - 实际合计 `1,280*BM + 512 + 1,024 B`，BM=4 最大 **6,656 B**；含预留最大偏移 `0x3400=13,312 B < 16,384 B` → 每 AP 64 KiB 允许 4 CTA。
3. **hgemm_gptq（even）**：`DOUBLE_SLICE_K=64`、`DOUBLE_PAD_SLICE_K=72` half/行（每行 36 FragA=144 B）；`S_A = 16*BM*144 = 2,304*BM B`（BM=1..4 → 2,304/4,608/6,912/**9,216 B** ≤0x3000=12,288 B）；scales 在 `0x3000`（预留 1 KiB）、zeros 在 `0x3400`（≤1 KiB），总预留 15,360 B < 16,384。
   - **BM=8 潜在越界**：`S_A(BM=8)=18,432 B > 12,288 B` 甚至 >16 KiB；实例化表含 BM=8 配置，但 host `max_blocks_m` 默认 4 且硬 clamp，实际不可从 `launch_gemm_gptq` 到达（`q_gemm.cu:1573,1584-1590`）。
4. **AWQ 128×32×128**：`smem_base[0x8000] = 32,768 B`；B 主缓冲 `tileK*tileN*2 = 128*32*2 = 8,192 B`；zeros 在 `+8192`：16 个 u32 = 64 B；scales 在 `+8192+64`：64 个 half? `tid<64` 各 2 half（b32）=256 B；C epilogue 复用 `smem_base` 前 8,192 B。`N_cta_max_smem = floor(65536/32768)=2`（C500）/`floor(131072/32768)=4`（C600）。
5. **量化 kernel**：`per_token_group_quant` group=128 regs 路径 SMEM=0，每线程 `regs[1][8]` bf16（4×32-bit）+ 8 float 中间 ≈ 20–28 regs/thread；`fused_silu_mul_block_quant` 无 smem（fallback `shared_max[GROUP_SIZE]` = 128×4=512 B），每线程约 90–130 regs；`moe_swiglu_dq` 256 线程/block、约 60–70 regs/thread、smem 仅 expert 边界 64×8=512 B。
6. **mcSparse**：SpMM NT 动态 smem = `BLOCK_SIZE*sizeof(valType)` = 512×4=2 KiB(float)/4 KiB(double)；SpMV vector `nElem*compute_type_size` = 512×4=2 KiB(float)/4 KiB(double)；SpGEMM BlockRow numeric `smem = HASH*(sizeof(idx)+sizeof(val)+2*sizeof(short))`：float 12 B/项 → H=512 6,144 B、H=1024 12,288 B、H=2048 24,576 B、H=4096 49,152 B、**H=8192 98,304 B（1.5×C500 64 KiB）**；half 10 B/项 → H=8192 81,920 B（仍 >64 KiB）。WarpRow smem = `g_elem*HASH*sizeof(idx)`（MACA g_elem=8，H=32→1,024 B；numeric H=16 float→8*16*12=1,536 B）。

### 寄存器与 StaticActiveWarp（每 AP/PEU 口径）

- 公式：`StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`（每 PEU；C500 104 STREG → 7 waves/PEU；MTREG 2048/AP=512/PEU，STREG 800/PEU；见 [c500](../../../metax/hardware/guides/c500.md) 与 [memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)）。
- **hgemm_gptq**（逻辑数组估算）：`BM=2,N_ITERS=4` 约 84–86 个逻辑 reg（local_a 8、local_b/cache 各 4、deq4 16、deq8 16、output 32、temp 2–4、scales/zeros 2）+ 地址/循环 20–30 → **约 105–120 regs/thread**（源码注释要求 MTRegisters <128，`hgemm_gptq.h:15-21`）；`BM=4,N_ITERS=2` 约 95–110。`mtreg=128 → floor(2048/128)=16 waves/AP`，256 线程=4 waves/CTA → `N_cta_max_reg=4`；SMEM 16 KiB → `N_cta_max_smem=4`，**双约束在 4 CTAs/AP（=416 槽）对齐**；STREG 需 ≤ `floor(800/16)=50` 才不成为新瓶颈。
- **AWQ**：逻辑数组 `rgC[16]` float4=64 regs、`rgA[16]` b64=32、`rgB[4]` b64=8、`rgCi[4]`=8、`rga[8]` u32=8、zeros/scales/rgb≈5–13 + 地址 10–20 → **~135–155 regs/thread**；`mtreg=140 → floor(2048/140)=14 waves/AP`，4 waves/CTA → 3 CTA 寄存器可容，但 SMEM 只允许 2 CTA → **SMEM 绑定 2 CTA/AP（8 waves/AP）**。
- **mcTlass MmaMultistage**：`WarpShape.kM*kWarpShape.kN/64` floats（WarpShape 64×64 → 64 regs 累加器）+ A/B 双缓冲 16–32 regs（fp16）+ 地址 16–24 → 约 **96–128 regs/thread**；128×128 tile 4 warps/CTA，2 CTA=8 waves≤16；64×64 tile 1 warp/CTA，SMEM 绑定 4 CTA/AP。
- **mcSparse SpMM**：每线程少量索引/累加（约 8–16 regs），512 线程=8 waves/CTA；`mtreg≈32→64 waves/AP` 但线程上限 2048/AP → 4 CTA/AP（32 waves），无需 smem 的 NN 路径可行。
- 以上 regs 均为源码逻辑数组下界/估算，未用 `ptxas -v`/`mcobjdump` 实测；三仓均无寄存器/occupancy 报告。

### 单轮迭代时序：GVM / BSM / Slot 2（MMA vs VALU）/ Barrier

**(A) mcoplib hgemm_gptq（BM=2, BN=16, N_ITERS=4, singular 4-bit）** — 所有加载是同步 predicated LDG（`ldg_b*_reg_noasync`），无 `arrive_gvmcnt`，跨线程同步只靠 `barrier_bsm=barrier_ex(1)`（`hgemm_gptq.h:806-925,1417-1461`）：

```text
cycle →  |0          T_HBM(ldg_b128 B + ldg_b32 A×2)        T_BSM(sts_a×2)   T_MMA(16 mma)   next K-slice
GVM      |[同步 LDG scoreboard：无 arrive；寄存器双缓冲 local_b_cache→swap_b_cache；在飞 ≤3/线程 ≪12 安全区]|
BSM      |                                 [sts_a×2（与 dequant 交错，不连续发射；≤16 条目）]====barrier_bsm====|
Slot 2   |[VALU dequant: ~200 条 CVT_B/pk_fma/f32x2_cvt_bf16x2 (~12.5× MMA)] [mma0..15] [next slice dequant ...]|
Slot 3   |[ldg_b128(k+1)] [ldg_b32 A x2(k+1)]                                                              |
Slot 4   |[lds_a(0)] [lds_a(1)] ... [lds_scales]                                                              |
Barrier  |                                         ^barrier_bsm(barrier_ex(1)) 在每个 K-slice 末，可见性由它保证  |
HBM      每 CTA 每 K-slice（BM=2）读 A 2,048 B + B 4,096 B=6,144 B；按 AP 均摊 ~11.8 B/cycle ≈520 cycles > Slot2 ~216 cycles → 小 M 偏 HBM/L2 受限；
         T_exp/TPE 不适用；T_slot2_shared = I_mma + I_valu ≈ 16+200 = 216（静态估算，未含发射重叠）。
```

**(B) mcTlass MmaMultistage（128×128×32 half，2-stage，Builtin CpAsyncCrosswise TN）** — 源码用 `arrive(64)`/`barrier()` 代替 CUDA `cp.async.commit/wait`（`mma_multistage.h:1126-1338`）：

```text
cycle →  |prologue: stage0 frag load        |================ main K-tile (kWarpGemmIterations) ================| epilogue drain |
GVM      |[Builtin _vmov_cp_async stage s+1 16 KiB/stage；copy 前 arrive(64) -> GVM≤0；若 MultipleLdg 则 arrive(64+3)]|
BSM      |[Builtin/Builtin 使用 arrive(64*64+128*10) -> BSM≤10；无逐条 STS（cp_async 不占 STS slot）]                 |
Slot 2   |                                    |== MMA m16n16k16/k32 × kWarpGemmIterations（fp16/bf16/int8 无 VALU 反量化）==| next |
Slot 4   |[warp_tile_iterator.load frag A/B] [LDS frag 双缓冲] [MultipleLdg 时显式 STS 与 LDS 错开，sts 非连续]        |
Barrier  |                                    ^__builtin_mxc_barrier() 在 stage 切换处；kStages==2 的 arrive 两处触发         |
HBM      每 CTA 每 K-tile 读 A+B = 2*128*32*2 = 16,384 B；2 CTA/AP 均摊 ~694 cycles/CTA（若无 L2 复用），8 MiB L2 命中后瓶颈回到 Slot2/4。
```

**(C) FP8/INT8 量化 kernel（`fused_silu_mul_block_quant` GROUP=128, LANES=4, ELEMS=32；或 `moe_swiglu_dq` 64-lane/行）** — 无 MMA，Slot 2 全归 VALU；无 BSM（vec 快路径 0 SMEM）：

```text
cycle →  |0             ~200                ~300              ~320
Slot 3   |[load 32 gate + 32 x: 4×float4 each (bf16/half)]  [store 32 fp8: 2×pk4 + 16B store]
Slot 2   |[32× silu: expf + add + rcpf + mul][32× gate*mul][32× fmax][2× shfl_xor (4-lane)]
         |[scale + inv=rcpf(scale) lane0 broadcast][32× mul*inv][8× cvt_pk4_f32tof8]
Slot 4   |(fallback only: shared_max[128] tree + __syncthreads)
GVM      |同步 vector load；若用 mcoplib gg 路径的 ldg_b*_async 则需按 arrive_gvmcnt(n) 控制在飞 ≤12
BSM      |快路径 0 条；写回为普通 STG；fallback smem 树每层 ~log2(128)=7 步 sts/lds
Barrier  |快路径无 barrier；fallback 每层 __syncthreads
T_exp/TPE 是主项（每元素 1 exp + 1 rcpf + ~2 mul + cvt/4）；执行单元为 Vector ALU，无 MMA 共用 Slot 2。
```

**(D) mcoplib AWQ（32 KiB，GVM→BSM 直达）**：`arrive_gvmcnt(4)` 在 `PERM_A` 前把 GVM 在飞压到 ≤4，`LDG_A`（8 条 b32 async）后再 `arrive_gvmcnt(8)` 与 `barrier()` 等 B 落地，每次 LDS 后 `arrive_bsmcnt(0)` 回收 BSM 条目；GVM 在飞峰值界于 8–12，严格在 ≤12 安全区（`Hgemm_nn_128x32x128_8m1n8k_awq.hpp:255-314`）。

**(E) mcSparse SpMM CSR NN（512 线程=8 waves：1 行×8 列）**：每列 1 个 64-lane wave，`j=row_start+lane; j+=64` 读 A/B 并累加，最后 `warpReduceSum<64>` 6 步 `__shfl_up`（MACA 无 `__syncwarp()`），`lane==63` 写 C；无 smem、无 barrier；A 行被 8 个 wave 重复读（L2 复用），B 按 `csr_cols` gather（`csr_spmm_device.hpp:10-40`）。

## Trick 五问速记

| Trick | ① 省哪种硬件资源 | ② 付什么代价 | ③ 数学性质与精度/确定性 | ④ 负优化场景 | ⑤ 层级 |
|---|---|---|---|---|---|
| mcTlass `CacheOperation::Builtin` `_vmov_cp_async` + `arrive(64)`/`arrive(64*64+128*10)` | 真异步 GVM→SMEM，不占寄存器与 STS slot；BSM 保留 10 条余量 | 仅 16B 向量；需手写 arrive+barrier 同步；`Global/Always` 分支仍走同步 fallback | 纯搬运；MMA K 顺序不变，确定性 | 选了 Global/Always（MacaTag=false/非 Builtin MmaCore）则双缓冲退化为同步 store+__syncthreads；非 16B layout 不适用 | 线程/CTA |
| mcTlass MultipleLdg `arrive(64+3)` vs MultipleLdg64/ConflictFree `arrive(64)` | 支持 per-lane `cross_offset`、寄存器级重组与 `share_offset_64` 减 bank 冲突；`64+3` 保留 3 条在飞 | 额外 `reg_ptr_A_/B_`（8–32 regs/线程）；占 Slot 4 STS（非连续周期）和 BSM 槽位 | 地址偏移只改排布，不改累加 | 大 tile 寄存器溢出；小 K prologue 占比高；`arrive(64)` 版在 HBM 高延迟时比 `64+3` 慢 | 线程/CTA |
| mcTlass `MacaTag` 强制 `Stages=2` | 128×128×32 half 只占 32 KiB → 2 CTA/AP；省寄存器 | 深 K 失去更深预取；1 CTA/AP 大 tile 时 HBM 延迟暴露 | 不改数学/K 序，确定性 | 大 tile（128×128×64 half 或 float）2 stage 就占满 64 KiB → 1 CTA/AP 且无法加 stage；深 K+L2 miss 时负优化 | CTA/Grid |
| `TensorOpMultiplicand64` XOR swizzle + `CrossOffset=bid^group_id` | Slot 4 bank 冲突；128-bit 向量跨 64-lane wave 无冲突 | 地址计算多 XOR/除法；512-bit K 对齐 static_assert；tile stride 写 64 而非注释 32 | 对合双射，逻辑元素不变；不改累加顺序 | TileK 不满足 512-bit 对齐编译失败；非 MACA bank 几何下常量不匹配 | 线程/CTA |
| hgemm_gptq 16 KiB SMEM + 256 线程 + `PEUS=416` | 每 AP 容 4 CTA（4×16 KiB=64 KiB），把 104 AP 用满；每块 4 waves 填 PEU | tile 小（BM≤4, TILE_N≤256）、只能单 stage（无 SMEM 多缓冲）；大 M/N 重复读 A/B | 无 | 大 M/N 高算术强度时小 tile 指令/带宽效率低；K 大且 tiles_k 大时 no-atomic 会崩 | CTA/Grid |
| `gptq_prefer_no_atomic` 三选一路由 | small decode 省 2 次 launch（~7.6us）+ clean/reduce HBM 往返；大 K 保留 split-K 并行度 | 4 namespace 代码膨胀；阈值硬编码 + env 覆盖；切换点依赖主机形状 | atomic 路径 FP32 加法非结合→run-to-run 非确定；no-atomic 与 atomic 在相消输入差 ~2^-13 | `tiles_k>=4` 用 no-atomic 会 −110..−238%；`tiles_n*tiles_k>8` 的 decode 形状 no-atomic −2.3%；`tiles_k<=2,m<=64` 区域反向 | Grid/launch |
| hgemm singular/even K 双内核（BK odd/even） | even 一次 load 64-k，屏障/预取次数减半，A 双缓冲 | even padding 更大（72 vs 40）；BM=8 越界；多一套模板实例 | K 分块粒度 32→64，跨 quant_group 时需整除校验；不改数值 | `TILE_K % quant_group != 0` 直接报错；BM=8 配置不可达但越界；quant_group=32 且 BLOCKS_K 偶数需逐片 scales/zeros | CTA/线程 |
| `pk_fma_f32` + `CVT_B*TOF32` + 手工 `f32x2_cvt_bf16x2` | Slot 2 发射数（2-wide FP32 FMA；字节直接转浮点；bf16 用 3 整数+1 byte_perm） | 需 FP32 中间寄存器；手工 RNE 7 指令/2 值 | 先 `q−z` 再乘 `s` 两次 packed FMA；bf16 是 RNE；与 `q*s−z*s` 可差 1 ulp（量化契约的有意选择） | half 目标走常规 cvt；需无 BF16 舍入的高精度场景不可接受 | 线程/VALU |
| AWQ `ldg_b128_bsm_async` + `arrive_gvmcnt(8/4/0)` + `arrive_bsmcnt(0)` | B 不经寄存器中转（省 8–16 KiB 寄存器/SMEM 拷贝）；`SWIZZLE_INDEX=index^phase` 零 padding 减 bank 冲突 | 需区分 GVM/BSM 两套计数器并细调阈值；`SWIZZLE_INDEX` 两端一致 | 对合 XOR 双射，不改数值；4-bit 解包顺序固定 | 只用同步路径时 GVM 深度小且延迟暴露；调错阈值易竞态；B tile 超 BSM 条目会阻塞；当前内核休眠无调用点 | 线程/wave |
| FP8 `cvt_pk4_f32tof8`（arch1600）+ Markstein 除法 + ±448 clamp | Slot 2 VALU 发射数 ÷4；Markstein 2 FMA 修正 fast-math 除法 1 ulp 偏差 | 仅 `__MACA_ARCH__` 1600..1699；VEC%4==0；>464 非饱和输出 NaN 需先钳；`rcpf` subnormal flush 在 absmax>~8.5e37 把整组清零 | e4m3fn RNE；`q=round(v*inv)` 确定性；Markstein 得正确舍入 RN(a/448)；`fmaxf`-first 把 NaN 折成 -448 | C500（1000/1008）走软件回退；VEC 非 4 倍数不可用；-use_fast_math 下普通除法破 bit parity；`absmax` 极大需先除再 rcp | 线程/VALU |
| 16-lane 子组 shuffle 归约 + 寄存器常驻整组 | 省 SMEM/barrier 与慢 shuffle；每线程 8–32 元素常驻寄存器，免 smem staging | 需 16/64 对齐；跨 64-lane 的 4 组需额外 `__shfl_sync` 合并；group_size 非 128 退回 smem 路径 | max 结合交换；fmaxf 的 NaN 语义与 IEEE 不同；归约树顺序改变末位 | 组 <16 或非 2 的幂需 fallback；LANES>16 禁止；大 hidden + 高 VEC 寄存器溢出（C600 指南 593→615/454 GB/s 回退） | 线程/wave |
| epilogue 融合（SiLU*mul+quant、SwiGLU+dq+scatter、routing+quant） | 一次 HBM 往返（省中间 bf16/fp32 写回再读）；省 launch | kernel 复杂、模板/分支多；寄存器与指令混合（expf+rcpf+cvt）；moe_swiglu_dq 需二分 128 experts | 只改变计算位置，不改变公式顺序；expf 近似与独立 op 一致 | hidden 非 64/32/16 对齐不可用；下游只需 bf16 时融合量化多余；C600-U 专属 2-row 路径在 C500 禁用 | 线程/warp/CTA |
| `moe_init_routing_v4` 先量化再 gather | 每 token 只量化一次再 gather K 次，省 K 倍归约；少一次中间 HBM 往返 | 要求 quantizer 仅依赖 token；gather 放大 HBM 写 K 次；mode 9 额外 `packed_values[32]` 同步 | 交换成立依赖逐 token 独立量化；MX scale 由 BF16 指数推导（低 16 位清零）；确定性 | scale 跨 token/全局时不可交换；hidden 不整除 group 走谓词；C600-U warp-group 路径在 C500 退回通用 | CTA/warp/Grid |
| `NUM_STREAM=4` 逐 expert `mcblasGemmEx` | M_e 小的 decode 把最多 4 个 expert GEMM 同时塞进 104 AP，减尾波/空泡；绕开 grouped-batched 变 M 限制 | 每次 create/destroy 4 events + 4 pool streams；3*E 指针 memcpy；4× L2 工作集 | 每 expert K 归约顺序固定，跨 expert 无归约；多 stream 交错不改数值 | group_count 很小（2–4）或单 expert M_e 已填满 AP；`4*W_e > 8 MiB` 时 L2 无复用；event 开销在小 K 占比高 | Grid/多 stream |
| `PEUS=416` + `blocks/iters` while 回退 | 把 split-K tile 压进一波 416 槽（104 AP×4 CTA），每块连续 iters 个相邻 K tile，减尾波空槽与跨块原子次数 | `iters` 增大→单块串行 K 长；while 只保证 tile 空转 < iters，不保证 block 槽满 | K-first 块内顺序确定；跨 block 原子合并非确定 | T_total 很小时 blocks 降到 <416 空转；tiles_k 太大 iters 大、块内串行化（−110..−238% 分界）；AWQ 无持久调度 | Grid/launch |
| mcTlass `get_log_tile` N-tile 分组 + grouped visitor `advance(gridDim.x)` | 改善 8 MiB L2 内 A/B 复用；持久 grid-stride 合并各 group 尾波为一个总尾波 | grid.x 乘 tile 可能产生 no-op CTA；group visitor kDeviceOnly 用 32-lane 掩码（MACA wave64 风险）；前缀和/smem 预取成本 | 块索引重排是双射；不改每个 tile 的 MMA K 顺序 | `tiled_n` 小/非 tile 倍数空转；K 很大时 B_working≈8 MiB 仍被 A 挤出；新硬件下 32-lane 掩码需重写 | Grid/CTA |
| mcSparse `WARP_SIZE=64` + 去 `__syncwarp()` + 9 桶哈希 | 匹配 64-lane wave 的 2× lane 并行；NN 用 warp shfl 归约无 smem；9 桶按行 nnz 自适应 hash/block | 行 nnz<64 大量 lane 空闲；去 `__syncwarp` 依赖 wave 锁步与编译器不重排；host 同步读回桶大小 | 归约树顺序固定确定；哈希累加顺序取决于冲突探测但同配置确定；不同桶/hash 大小可差 ulp | 短行/极稀疏应走 scalar SpMV 或合并行；H=8192 numeric 96 KiB 超 C500 64 KiB 无 fallback；9 次 launch 开销；`csr2csr_compress` ballot 64-lane 语义未验证 | wave/CTA/Grid |
| `#if 0` 禁用 2:4 sparse mma | 避免误用未实现路径 | 无法获得 2:4 稀疏 2× 算力 | 2:4 压缩合并不可用 | 所有稀疏 GEMM 需求在公有 mcTlass 无路径（需 MCTlassEx 或自写） | 仓库/硬件 |
| NVIDIA-gated 内核（marlin/qserve/dsv3/fp8_blockwise）不可达 | —（不应作为优化资产） | 误当作 MACA 证据会误导选型；mxcc 下 device body 可能为空或 host 直接报错 | — | C500 `getSMVersion()=80`；`__CUDA_ARCH__` 未定义；`dsv3_fused_a_gemm` 的 225 KiB SMEM 断言远超 64 KiB | 仓库/构建 |

## 源码证据（固定 HEAD）

### 固定提交与快照

| 仓库 | 40-char HEAD | 分支 | 快照 |
|---|---|---|---|
| `mcTlass` | `3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d` | `2.20.2` | `maca-deepdive-mctlass-3d125cdd` |
| `mcoplib` | `39511c53f37e309128284b5fd0097cbe3ee721de` | `main` | `maca-deepdive-mcoplib-39511c53` |
| `mcSparse` | `d4639412981e3d889e30d12928443813f62a6667` | `2.25.2` | `maca-deepdive-mcsparse-d4639412` |
| `DeepEP` | `3885404ffb31a3d9cbd238aa1a366408881bb069` | `main` | `maca-deepdive-deepep-3885404f` |

### 关键行段索引

- **mcTlass**：`mcTlass/include/mctlass/arch/memory_sm80.h:44-53,133-150,379-392,417-455`；`mcTlass/include/mctlass/arch/mma_sm80.h:196,264,324,397,539,722,783,1097,1583,2484,2546,2600,2662,2722,2781,461-468`；`mcTlass/include/mctlass/arch/mma_sparse_sm80.h:50-56`；`mcTlass/include/mctlass/gemm/threadblock/mma_multistage.h:92-123,212-222,601-608,711,1126-1127,1196,1228-1229,1269-1281,1337,1399,2078,2703,3341,4101,4796,5519,3559,3594,3765,4346,4381,4488,5031,5175,5209,5317,5337-5408,5777,5875,5986`；`mcTlass/include/mctlass/gemm/threadblock/default_mma.h:330,358,392,420,627-659,699,727,767,795`；`mcTlass/include/mctlass/gemm/threadblock/default_mma_core_sm80.h:3073-3086,3345-3362,3744-3761,3870-3887,4013-4017`；`mcTlass/include/mctlass/layout/tensor_op_multiplicand_sm75.h:264-287,344-372`；`mcTlass/include/mctlass/gemm/gemm.h:404-410`；`mcTlass/include/mctlass/gemm/threadblock/threadblock_swizzle.h:111-212`；`mcTlass/include/mctlass/gemm/kernel/grouped_problem_visitor.h:51-55,161-163,223-343,370-437`；`mcTlass/include/mctlass/gemm/kernel/gemm_grouped.h:477`；`mcTlass/include/mctlass/gemm/kernel/default_gemm_grouped.h:107`。
- **mcoplib hgemm_gptq / AWQ**：`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:15-56,60,110,121,134,188-198,200-210,217-220,224-318,440-485,806-836,858-925,1098-1113,1116-1127,1197-1329,1408-1464,1508-1510,1919-1930,2653-2656,2903-2948,3334-3337,3660-3690,3723-3790,3821-3860`；`mcoplib/op/vllm/quantization/gptq/q_gemm.cu:1573,1578-1648,1716-1775,1868-1871`；`mcoplib/op/vllm/quantization/gptq/Hgemm_common.cuh:25-96`；`mcoplib/kernel/utils.cuh:136-215`；`mcoplib/op/vllm/quantization/awq/Hgemm_nn_128x32x128_8m1n8k_awq.hpp:16,20-105,109-143,150-224,245-315,320-363,371-392`；`mcoplib/op/vllm/quantization/awq/awq_4bits.cuh:10-28,52-65,88-151`；`mcoplib/op/vllm/quantization/awq/gemm_kernels.cu:25-30`。
- **FP8/INT8 量化与 block-scale 审计**：`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:106-205`；`mcoplib/op/scale_dynamic_quant.cu:11-31,49-95,100-112,168-205,242-252,493-606`；`mcoplib/op/vllm/quantization/w8a8/fp8/per_token_group_quant.cu:28-37,111-170,176-199,204-341,358-377`；`mcoplib/op/vllm/quantization/fused_kernels/fused_silu_mul_block_quant.cu:41,63-98,140-186,262,272-311,467-482,567-600`；`mcoplib/op/vllm/quantization/w8a8/fp8/metax/quant_utils.cuh:55-100`；`mcoplib/op/sglang/include/vec_dtypes.cuh:140-335,197-204,219-327`；`mcoplib/op/sglang/csrc/moe/fp8_blockwise_moe_kernel.cu:302-324,344-425,462-495,512-610,711-812`；`mcoplib/op/sglang/csrc/moe/nvfp4_blockwise_moe.cu:637-696`；`mcoplib/op/sglang/include/utils.h:249-257`；`mcoplib/op/moe_scatter_dynamic_quant.cu:20-31,52-93,96-141,285-320`；`mcoplib/op/moe_swiglu_dq.cu:68-110,121,187-217,268-283,398`。
- **Grouped / MoE**：`mcoplib/op/sglang/csrc/moe/grouped_gemm_cuda.cu:14,38-128,146-213,215-362,400-460`；`mcoplib/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:1-80`；`mcoplib/op/sglang/csrc/moe/moe_fused_w4a16_cuda.cu:1-115`；`mcoplib/op/sglang/include/gemm_tn_configure.h:17-24,42-94`；`mcoplib/kernel/fused_moe_gate.cuh:59-140,142-256,257-340,343-395,395-436`；`mcoplib/kernel/moe_softmax_topk.cuh:1043-1060,1779-1797,1853-1859,2378-2382`；`mcoplib/op/moe_init_routing_v4.cu:20-23,151-169,155-162,227-296,320-365,1850-1990`；`mcoplib/op/vllm/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.cu:68-137,189,263`；`mcoplib/op/vllm/moe/permute_unpermute_kernels/moe_permute_unpermute_kernel.inl:3-51,54-78,80-148,150-175`。
- **调度/L2/尾波**：`mcoplib/op/vllm/quantization/gptq/hgemm_gptq.h:194-197,3684-3689,3700-3762,3765-3784,3821-3834`；`mcoplib/op/vllm/quantization/awq/Hgemm_nn_128x32x128_8m1n8k_awq.hpp:117-143,371-392`；`mcoplib/op/scale_dynamic_quant.cu:11-31`；`mcoplib/op/sglang/csrc/quantization/fp8_quantize_kernel.cu:117-130,199-205`；`mcoplib/CMakeLists.txt:235-247,300-308,459-468,497,516-523,538,552,600-640`。
- **mcSparse**：`mcSparse/mcsparse/src/include/mcsp_config.h:4-8`；`mcSparse/mcsparse/src/include/mcsp_internal_device_kernels.hpp:153-197`；`mcSparse/mcsparse/src/kernels/level3/spmm/csr_spmm_device.hpp:10-40,42-89,91-167,169-222`；`mcSparse/mcsparse/src/kernels/level3/spmm/blockell_spmm_device.hpp:8-67`；`mcSparse/mcsparse/src/kernels/level3/spmm/mcsp_spmm_gpu.cpp:55-78,101-104,104-160,251-308,313-421,490-560`；`mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:55-77,185-198,213-260,290-305,361-780`；`mcSparse/mcsparse/src/kernels/level2/spmv/csr_vector_device.hpp:26-76`；`mcSparse/mcsparse/src/kernels/extra/spgemm/mcsp_spgemm_origin_gpu.cpp:185-293,440-730`；`mcSparse/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp`；`mcSparse/mcsparse/src/kernels/conversion/csr2csr_compress_device.hpp`。
- **不可达 NVIDIA 来源**：`mcoplib/op/sglang/csrc/gemm/marlin/marlin.cuh:24-28,56-95`；`mcoplib/op/sglang/csrc/gemm/marlin/marlin_template.h:37-50,89-131,646-658,811-816`；`mcoplib/op/sglang/csrc/gemm/qserve_w4a8_per_chn_gemm.cu:30,40-59,76,129,288-360,677-678,711`；`mcoplib/op/sglang/csrc/gemm/qserve_w4a8_per_group_gemm.cu:85,751-752,796`；`mcoplib/op/sglang/csrc/gemm/dsv3_fused_a_gemm.cu:34,536,582-597,640-644,658-659`；`mcoplib/op/vllm/dsv3_fused_a_gemm.cu:42-57,67,91,884`；`mcoplib/op/sglang/csrc/gemm/dsv3_router_gemm_entry.cu:127-128,133-157`；`mcoplib/op/sglang/csrc/gemm/dsv3_router_gemm_bf16_out.cu:48-74,113-115,168-172`；`mcoplib/CMakeLists.txt:497`。

## 不可达内核审计与适用边界

### 明确不可作为 MACA C500 活跃路径的代码

| 文件/特性 | 门控与证据 | C500 上的实际结果 |
|---|---|---|
| `op/sglang/csrc/moe/fp8_blockwise_moe_kernel.cu`（CUTLASS SM90/SM100 block-scale grouped GEMM） | `getSMVersion()`：SM100/103 走 `:711-717`，SM90 走 `:767`，其余 `TORCH_CHECK_NOT_IMPLEMENTED` `:812`；C500 返回 80（`op/sglang/include/utils.h:249-257`） | host 直接报错；即使绕过，CUTLASS SM90 `Sm90BlockwiseScaleConfig<128,1,128>`/`<1,128,128>` 的 TMA/WGMMA 在 MACA 无对应指令 |
| `op/sglang/csrc/moe/nvfp4_blockwise_moe.cu` | 仅 `sm_version==100/103/120`，否则 NOT_IMPLEMENTED（`:637-696`） | C500 不可达 |
| `op/sglang/csrc/gemm/marlin/*` + `op/gptq_marlin.cu` | CMake 仅 `GLOBAL_ENABLE_BUILD_GPTQ_MARLIN` 时构建（`CMakeLists.txt:497`）；device 用 `mma.sync.aligned.m16n8k16` 内联 PTX 与 `cp.async` 4-stage，仅 `#if __CUDA_ARCH__ < 800` 占位 | mxcc 不定义 `__CUDA_ARCH__`，`<800` 为假，进入 NVIDIA PTX 而非 MACA builtin；非 MACA 原生 |
| `op/sglang/csrc/gemm/qserve_w4a8_per_chn_gemm.cu` / `qserve_w4a8_per_group_gemm.cu` | host `if (sm_version >= 80)` 通过（80≥80，`:677-678`/`:751-752`），但 `WARP_SIZE 32` 且 device helper `#if defined(__CUDA_ARCH__) && __CUDA_ARCH__ >= 800` 包住 `mma.sync.aligned.m16n8k32...s8`（`:76,129`） | host 检查过但 device 为 NVIDIA PTX、部分 helper 为空；不能当 MACA i8 MMA 路径 |
| `op/sglang/csrc/gemm/dsv3_fused_a_gemm.cu` | host `TORCH_CHECK(sm >= 90)`（`:658-659`）；device body `#if __CUDA_ARCH__>=900`（`:34,66` 等）；`static_assert ((tile_m*a_elem+tile_n*b_elem)*tile_k*stage_cnt <= 225*1024)`（`:536`） | C500 host 直接失败；225 KiB SMEM 断言面向 Hopper 量级，与 64 KiB 不符 |
| `op/vllm/dsv3_fused_a_gemm.cu` | 复制版把 host 检查注释掉（`:884`），device body 同样 `#if __CUDA_ARCH__>=900`（`:67,91` 等） | host 可过但 device 编译为空，不可用 |
| `op/sglang/csrc/gemm/dsv3_router_gemm_entry.cu` + `dsv3_router_gemm_bf16_out.cu` | host `TORCH_CHECK(sm >= 90)`（entry `:127-128`）；`warpSize=32`（bf16_out `:113`） | host 失败，且 32-lane 假设与 MACA wave64 不符 |
| `mcTlass` 2:4 sparse | `include/mctlass/arch/mma_sparse_sm80.h:50-56` 用 `#if 0 //mctlass not support sparse mma` 包住 `MCTLASS_ARCH_SPARSE_MMA_SM80_SUPPORTED` | 无稀疏 MMA MACA builtin；mcSparse 也无 2:4 kernel；mcoplib 只有 Python 打包工具 |
| 公有 mcTlass grouped / MCTlassEx | `include/mctlass/gemm/gemm.h:404-410` 的 `GemmUniversalMode` 无 `kGroupedContiguous`；`mctlassContiguousGroupedGemm`/`mctlassMoeGemm`/`MacaDefaultMaskedGroupedGemm` 需要 `mctlass/mctlass_ex.h` 等 SDK-only 头；`CMakeLists.txt:609-640` 无 `sgl_moe_fused_w4a16`/`sgl_grouped_gemm_mctlass_int8` target | 只是悬空调用点；公有 mcTlass 2.20.2 不提供这些 API |

### 适用边界与未决问题

- **可编译路径**：mcoplib `hgemm_gptq`（`q_gemm.cu` 接入）、休眠 AWQ（include 注释，需放开并 host 选核）、公有 mcTlass MmaMultistage 模板族；mcoplib 自身不使用公有 mcTlass GEMM 作为这些文件的调用目标。
- **Ex 配置的 SMEM**：masked grouped int8 128×128×256 threadblock 单 stage `(128+128)*256*1 = 65,536 B`，C500 只够 1 stage 无流水余量，C600 128 KiB 恰 2 stage；尾参 `4` 在公有仓无定义，不能确认是否 stage 数。
- **未实测**：mcTlass `GroupedProblemVisitor`（`kDeviceOnly`）使用 `kThreadsPerWarp=32` 与 `0xffffffff` mask，在 MACA wave64 上可能只覆盖低 32 lanes；mcSparse H=8192 桶在 C500 上未实际 launch 验证报错；AWQ 的 `ldg_b*_bsm_async` 完成计数（GVM vs BSM）按源码顺序推断。
- **数值确定性**：split-K atomic 路径 run-to-run 非确定；no-atomic 直存与 atomic 在对抗相消输入可差 ~2^-13（源码注释 `hgemm_gptq.h:3674-3681`）；mcTlass 单 GEMM 无 atomic，K 累加顺序固定；mcSparse 不同桶/hash 配置可能差 ulp。
- **关联卡**：[mctlass-optimization-map](mctlass-optimization-map.md)、[fine-grained-quantization](fine-grained-quantization.md)、[grouped-gemm-persistent](grouped-gemm-persistent.md)、[split-k](split-k.md)、[persistent-kernels](persistent-kernels.md)、[tail-effect](tail-effect.md)、[moe-align-barrier-sentinel](moe-align-barrier-sentinel.md)。
