---
type: Optimization
title: 'MACA Reduce 类流水线：Wave-64 归约、Norm/Softmax、Top-K 与 Collectives'
description: 跨 mcPytorch/mcoplib/sglang/vLLM-metax/mccl-nccl 的 reduce 类合并：16-lane 子组与 64-lane 6 步 butterfly、64-bit mask 的 __reduce_*_sync 与 32-lane 陷阱、Welford/online softmax 单遍与 __builtin_mxc_rcpf、RMSNorm/LayerNorm、block/radix/bitonic Top-K、mccl-nccl LL/LL128/Simple/Tree/Ring 与 MetaX barrier/MN_MIXED/custom_all_reduce；含 SMEM/寄存器方程、GVM/BSM/Slot2 时序、Trick 五问与证据；status draft，无上机复测。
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
- key: mcpytorch-layernorm
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh#L32-L80
  locator: aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh
  role: implementation
- key: mcpytorch-softmax
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh#L1-L30
  locator: aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh
  role: implementation
- key: mcpytorch-softmax2
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh#L60-L110
  locator: aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh
  role: implementation
- key: mcpytorch-topk
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh#L230-L278
  locator: aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh
  role: implementation
- key: vllm-layernorm
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/layernorm_kernels.cu#L253-L275
  locator: csrc/libtorch_stable/layernorm_kernels.cu
  role: implementation
- key: vllm-topk
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/moe/topk_softmax_kernels.cu#L652-L680
  locator: csrc/libtorch_stable/moe/topk_softmax_kernels.cu
  role: implementation
- key: vllm-persistent-topk
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/persistent_topk.cuh#L23-L46
  locator: csrc/libtorch_stable/persistent_topk.cuh
  role: implementation
- key: vllm-custom-allreduce
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/custom_all_reduce.cu#L17-L120
  locator: csrc/libtorch_stable/custom_all_reduce.cu
  role: implementation
- key: vllm-minimax-reduce
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/minimax_reduce_rms_kernel.cu#L35-L78
  locator: csrc/libtorch_stable/minimax_reduce_rms_kernel.cu
  role: implementation
- key: sglang-norm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/include/sgl_kernel/impl/norm.cuh#L33-L127
  locator: python/sglang/kernels/jit/include/sgl_kernel/impl/norm.cuh
  role: header
- key: sglang-fast-topk
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/elementwise/fast_topk.cuh#L15-L213
  locator: python/sglang/kernels/jit/csrc/elementwise/fast_topk.cuh
  role: implementation
- key: sglang-dcp-merge
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py#L32-L71
  locator: python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py
  role: implementation
- key: mcoplib-guides
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L145-L176
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: mcoplib-silu-quant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu#L644-L715
  locator: op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu
  role: implementation
- key: mccl-device
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/include/device.h#L62-L98
  locator: src/include/device.h
  role: header
- key: mccl-prims-ll128
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/prims_ll128.h#L134-L230
  locator: src/device/prims_ll128.h
  role: implementation
- key: mccl-allreduce
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/all_reduce.h#L22-L106
  locator: src/device/all_reduce.h
  role: implementation
- key: mccl-tuning
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/tuning.cc#L140-L185
  locator: src/graph/tuning.cc
  role: implementation
aliases:
- maca-reduce-norm-softmax-topk
- wave64 reduction
- Welford LayerNorm MACA
- PersistentSoftmax
- TensorTopK
- mccl-nccl collectives
- custom_all_reduce
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: wave64-reductions-and-masks
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcpytorch-softmax
  - mcpytorch-softmax2
  - sglang-norm
  - mcoplib-guides
  note: mcPytorch 用 64-bit mask __reduce_add_sync/max_sync(0xffffffffffffffff) 与 C10_WARP_SIZE=64；16-lane 硬件子组在 C600 指南明确（跨 16 步长走慢路径，off<=8 原语快，合并 4 组需 shfl_sync lane0/16/32/48）；vLLM 默认 `WARP_SIZE=32` 与 32-bit mask 在 wave64 上存在半 wave 风险。
- id: layernorm-welford-rcpf
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcpytorch-layernorm
  - vllm-layernorm
  - sglang-norm
  - mcoplib-guides
  note: mcPytorch Welford 单遍用 rcpf(new_count)（USE_MACA），条件 N<=2*warp_size/4*warp_size/vec_h*warp_size 走 wave1，fp32<=2048、bf16<=4096 走 pass1，SMEM=3*pow2_y*4<=96 B；vLLM 锁 block=1024 保 batch-invariant；sglang kDim>256 走 CTA（smem 132 B），否则 32-lane 逻辑 warp 0 SMEM；C600 指南 16-lane 单 barrier 实测 924→1257 GB/s。
- id: softmax-single-pass-and-merge
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcpytorch-softmax
  - sglang-dcp-merge
  note: mcPytorch PersistentSoftmax dispatch dim<=128/256/512/1024/combine_load 520..1016/dim49/dim32；64-lane wave 单遍 max+sum，rcpf(sum) 归一化；dcp_peer_merge_maca 用 max(sink,l0..l3)、exp(l_i-m) 加权合并；不同宽度/顺序不 bitwise。
- id: topk-block-radix-bitonic
  kind: code
  section: Trick 五问速记
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcpytorch-topk
  - vllm-topk
  - vllm-persistent-topk
  - sglang-fast-topk
  note: mcPytorch TensorTopK dim 8..64 单 wave bitonic、128/256 用 WARP=(dim/64)*k 的 block-merge 且 int32=(idx<<16)|weight_bits；vLLM topk_softmax 2 的幂路径 0 SMEM + width=shuffle；persistent_topk medium 需 max_smem>=128KiB（C500 64 KiB 不可）；sglang fast_topk 8-bit radix 最多 3 轮、length<=k 走 naive。
- id: mccl-collectives-and-custom-ar
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mccl-device
  - mccl-prims-ll128
  - mccl-allreduce
  - mccl-tuning
  - vllm-custom-allreduce
  - vllm-minimax-reduce
  note: mccl MN_MIXED 才 WARP_SIZE=64；FakeHcclCap=119 走 Hopper tuning 表并使 LL128 自动关闭；LL128 每线程 120×u64=240 regs、WARP_MASK=0xffffffff、SMEM 40KiB/32KiB；Simple 512 线程=8 waves，barrier_by_group 用 atomicAdd+__builtin_mxc_sleep(1)；vLLM custom_all_reduce 仅 ≤16 rank 且 MACA 分支被排除；minimax Lamport 三缓冲。
gaps:
- mccl-nccl 无运行实测；FakeHcclCap=119 的 Hopper 表、LL128 强制开启、WARP_MASK 0xffffffff 在 wave64 上的语义未验证。
- 多数实现未显式用 16-lane intrinsic；shfl width=16/32 与 64-lane 掩码混合在 cu-bridge 上的行为需实测。
- topk/key 的 tie-break 与 block merge 顺序改变末位；deterministic 模式在不同 PARTIAL blocks/排序网络下仍需逐位核对。
---
# MACA Reduce 类流水线：Wave-64 归约、Norm/Softmax、Top-K 与 Collectives

## 核心结论与范围

本卡合并 `mcPytorch@eda08b2f`、`mcoplib@39511c53`、`sglang@1c1ca8ba`、`vLLM-metax@2b99eff7`、`mccl-nccl@157bc6bb` 的 reduce 类证据：归约统计量（RMSNorm/LayerNorm）、softmax 与在线状态合并、Top-K/MoE 门控，以及多卡 collectives。基础硬件/寄存器口径沿用 [c500](../../../metax/hardware/guides/c500.md)、[c500-vector-unit](../../../metax/hardware/guides/c500-vector-unit.md)、[memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)；跨芯片宏/陷阱见 [cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。

- **归约的两层粒度**：wave=64 lane，4 PEU/AP、每 PEU 8 waves；`__reduce_add_sync/__reduce_max_sync` 接受 **64-bit 掩码** `0xffffffffffffffff`（mcPytorch 实际用法，`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:7,17`、`SoftMax.cuh:68,98`）；32-bit 掩码只覆盖半 wave（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh:68` 与 `vLLM-metax/csrc/core/cuda_compat.h:35-37` 的 32 定义形成风险对照）。C600 指南明确 **shuffle 硬件子组是 16 lane**：off≤8 走原生快路径、off≥16 走慢路径，合并 4 组需 `__shfl_sync` 读 lane 0/16/32/48 而不是 xor 蝶形（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:35,131-143,466`）；C500 指南也有 “Sub-Warp (SIMD-16) Reduction”（`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:152-165`）。
- **`__builtin_mxc_rcpf` 是统一但非 IEEE 正确舍入的倒数**：mcPytorch Welford 用 `rcpf(new_count)`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:32-70`），softmax 用 `x*rcpf(sum)`（`PersistentSoftmax_maca.cuh:177,216`），mcoplib 指南把 `rcpf` 列为最高杠杆内建（`c600-optimization-guide.md:188-196,206`；`c500-optimization-guide.md:707-714`）。均值/归一化因此与 `1/x` 有 ulp 级差异。
- **Top-K 三条路线**：mcPytorch TensorTopK 的 bitonic + block-merge（`WARP=(dim/64)*k`）、vLLM/sglang 的 radix-select/persistent_topk、以及 sglang minimax/moe 的 64-lane ballot/bitonic；`(idx<<16)|weight_bits` 打包、整数键保序与 radix 桶计数决定确定性与 tie-break。
- **collectives 不是单一 ring**：mccl-nccl 有 LL（低延迟行内 flag）、Simple、LL128（128B 行 120B 数据+8B flag）、Tree/Ring；`MN_MIXED` 才把 `WARP_SIZE` 设为 64（`mccl-nccl/CMakeLists.txt:459`、`mccl-nccl/src/include/device.h:62-69`）；`FakeHcclCap=119` 把 tuning 指向 Hopper 表并让 LL128 默认关闭（`mccl-nccl/src/init.cc:908,974`、`mccl-nccl/src/graph/tuning.cc:140,271-317`）。vLLM 侧另有 `custom_all_reduce`（IPC flag，≤16 rank）与 minimax 的 Lamport 三缓冲跨 CTA 归约。
- **确定性/精度边界**：加法/最大值结合律允许分块并行，但 IEEE-754 非结合使不同 lane 分组/宽度/归约树改变逐位结果；vLLM 以 `batch-invariant` 锁 block=1024（`vLLM-metax/csrc/libtorch_stable/layernorm_kernels.cu:323-329`），sglang topk 用确定性 tie 规则（`sglang/python/sglang/kernels/jit/include/sgl_kernel/deepseek_v4/topk_impl.cuh:464-540`），gpuBenchmark thrust_reduce 用全 1 输入规避（`gpuBenchmark/benchmarks/Algorithm/thrust_reduce/main.cu:12-56`）。

## 数学结构与 Shape-Regime 切换表

### 代数结构（仅源码实际使用的性质）

1. **Welford 在线合并**：`cuWelfordOnlineSum` / `cuWelfordCombine` 利用 `(count, mean, sigma2)` 单遍可合并统计量（群同态合并），避免两遍读；代价是每元素一次 `rcpf(new_count)` 与 `delta` 依赖链 → 非结合，不同 `blockDim.y` 并行切分产生不同舍入（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:32-70`）。RMSNorm 只需 `Σx²`，单遍平方和 + 一次广播 `rsqrt`。
2. **Softmax max-shift + 在线合并**：`softmax(x)=exp(x-m)/Σexp(x-m)` 利用缩放不变性/平移不变性；在线合并 `m_new=max(m1,m2)`、`l_new=l1·exp(m1-m_new)+l2·exp(m2-m_new)`、`O_new=O1·exp(m1-m_new)+O2·exp(m2-m_new)`（`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:149-169`；`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:43-60` 的 4-rank 合并把 sink 作为额外 logit 项）。不同 split 数/合并树顺序改变 `m` 选择与求和顺序 → 逐位不同。
3. **Top-K 全序与计数不变性**：保序整数键把 fp32 位模式双射到单调 uint32（`sglang/python/sglang/kernels/jit/include/sgl_kernel/deepseek_v4/topk_impl.cuh:107-182`；`vLLM-metax/csrc/libtorch_stable/persistent_topk.cuh:52-56`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:77-102`）；radix-select 每轮 8-bit 直方图只依赖阈值以上桶计数，与桶间顺序无关（`sglang/python/sglang/kernels/jit/csrc/elementwise/fast_topk.cuh:41-213`；`vLLM-metax/csrc/libtorch_stable/persistent_topk.cuh:604-822`）；bitonic 网络是精确全序排序（Batcher），只对特定 k 严格成立（`c600-optimization-guide.md:1244-1263` 警示 top-8 只对 k=8 数学成立，k=16 cos=0.90）。
4. **collectives 分块结合/交换律**：AllReduce=⊕_r x_r；Ring 把数据切 n 块做 `2(n-1)` 步 reduce-scatter+all-gather，环形置换 `chunk = ringIx + nranks - j mod nranks` 是双射；Tree 做 reduce-up+broadcast-down（`2 log` 级）；LL128 用 128B 行内 15/16 数据 + 1 flag 的线性前缀协议（`mccl-nccl/src/include/device.h:90-98`）。Ring/Tree 归约顺序不同 → AllReduce 逐位不同；确定性需固定 algo/proto/通道。
5. **非确定性来源**：`rcpf` 近似、`__expf`/`__logf` 近似、归约顺序、overlap/atomic 分配 rank（如 sglang moe_align 的 atomicAdd 决定 expert 内 token 顺序，下游 MoE 排列不敏感但逐位复现失败）、cross-CTA 自旋/atomic。

### Norm / Softmax 的 Shape-Regime 切换表

| Shape/Regime 区间 | 硬件瓶颈 | Tile & Stage | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| mcPytorch LN `N ≤ 128` | 延迟受限（单 wave） | 每行 1 wave：`threads=(N/2,1)`、vec=2；无 SMEM | wave1 内核：每线程 2 元素，warp 内 6 步 `WARP_SHFL_DOWN`，无 `__syncthreads`；1 block/行 | `cond0 = N <= 2*warp_size`（`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:2097,2104-2110`） |
| mcPytorch LN `N ≤ 256` | 延迟受限 | `threads=(N/4,1)`、vec=4；无 SMEM | 同上；每线程 4 元素（bf16 8B） | `cond1 = N <= 4*warp_size`（`:2098,2112-2117`） |
| mcPytorch LN `bf16 && N ≤ 512` | 延迟/带宽过渡 | `threads=(N/8,1)`、vec=8；无 SMEM | 同上；每线程 8 元素（16B） | `cond2 = is_half && N <= vec_h*warp_size`（`:2099,2119-2124`） |
| mcPytorch LN `fp32 && 512<N≤2048` | 带宽（两遍 stats+write） | `threads=(64, ceil((N/4)/64))`, vec=4, y≤8；SMEM `3*pow2_y*4 ≤96 B` | pass1：每 warp 负责 64×4=256 元素条带，6 步 shuffle→SMEM 部分和→二级树→`rcpf(N)`→每线程读回 μ/σ² 再写 | `cond3 = is_float && N <= 4*512`（`:2101,2126-2133`） |
| mcPytorch LN `bf16 && 512<N≤4096` | 带宽 | `threads=(64, ceil((N/8)/64))`, vec=8, y≤8；SMEM≤96 B | 同 pass1；每线程 8 bf16=16B | `cond4 = is_half && N <= 8*512`（`:2102,2135-2142`） |
| mcPytorch LN `N > 4096` 或非对齐 | 带宽/寄存器 | 通用 `vectorized_layer_norm_kernel_opt<vec=16/sizeof(T)>`；SMEM ≤96 B | 复用 Welford pass；非对齐走 tail 路径 | 否则（`:2144-2160`）；`min_pow2` 断言 n≤64（`:72-80`） |
| vLLM RMSNorm | 带宽 | `num_tokens<256 → max_block=1024` 否则 256；`block=min(hidden/gcd(16,sizeof), max_block)`；bf16 vec=8(16B)、fp32 vec=4；1 行/block | 单遍平方和 + 广播 rsqrt；`batch-invariant` 时锁 block=1024 | `vLLM-metax/csrc/libtorch_stable/layernorm_kernels.cu:253-275,323-329,344-373` |
| sglang `rmsnorm_cta` | 带宽 | `kDim>256`（支持 256 倍数至 8192）；`threads=(kDim/256)*32`（4096→512，每线程 16B） | `__shared__ float smem[33]`=132 B（第 33 槽存 rsqrt） | `sglang/python/sglang/kernels/jit/csrc/elementwise/rmsnorm.cuh:25-45`；`sglang/python/sglang/kernels/jit/include/sgl_kernel/impl/norm.cuh:37-47,95-127` |
| sglang `rmsnorm_warp` | 延迟 | `kDim≤256`；1 逻辑 warp=32 线程，每线程 `kDim/64` packed_t | 无 SMEM | `rmsnorm.cuh:185-201`；`impl/norm.cuh:33-45,100-104` |
| sglang `fused_add_rmsnorm` | 带宽 | 128B vec：`vec_hidden=hidden/(16B/sizeof)`，`threads=ceil(vec_hidden/32)*32` | 每线程 16B input+residual+weight+out 全寄存器；`shared_memory[32]`=128 B；`cooperative_groups::reduce(tiled_partition<32>)` 再跨 32 组二次归约（1 `__syncthreads`） | `sglang/python/sglang/kernels/jit/csrc/elementwise/fused_add_rmsnorm.cuh:57-135` |
| mcoplib C600-U 案例 A | 带宽/延迟 | `NT=128, reg=4`（32 元素/线程，128B load），`__launch_bounds__(NT, MIN_BLOCKS=8)` | `sm_size=NT>>4=8` → `float sm_sum[8]`=32 B（16-lane 分组 + 单 barrier）；实测 924→1257 GB/s（+36%），NT=64/reg=8 反例 423 GB/s | `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:145-161,225-252` |
| mcoplib C600-U 案例 F | 带宽 | 16 线程/头、VecSize=8（32B/线程）、head_dim=128 | 16-lane `__shfl_xor_sync(0xffffffffffffffffULL, v, off, ThreadsPerHead)` + `rcpf(sqrtf(...))`，扁平网格、0 SMEM/0 syncthreads；285→929 GB/s（3.26×） | `c600-optimization-guide.md:609-698` |
| mcPytorch PersistentSoftmax `dim≤128`（2 的幂） | 延迟 | 1 wave 处理 2 行（WARP_BATCH=2）；`WARP_ITERATIONS=2/4` | 通用 `softmax_warp_forward_opt2_nd<log2, vec=2/4>`；64-lane `warp_reduce`（`__reduce_max_sync/add_sync` 64-bit） | `mcPytorch/aten/src/ATen/native/cuda/PersistentSoftmax.cuh:475-513`；`PersistentSoftmax_maca.cuh:73-225` |
| mcPytorch Softmax `dim=512/1024 f32`、`512/1024 bf16` | 带宽 | 1 行/wave；f32 每线程 8/16 个=2/4×float4；16-bit 每线程 8/16 个=1/2×16B | 专用 `softmax_warp_forward_{512,1024}_{float32,half_bhalf}`；64-lane 归约 | `PersistentSoftmax.cuh:514-549`；`PersistentSoftmax_maca.cuh:227-608` |
| mcPytorch Softmax `dim∈{520..1016}` 步长 8、16-bit 对齐 | 带宽 | 1 行/wave；`middle_thread=elements/8-64-1`：前段读 16 元素、其余 8 | 专用 `softmax_warp_forward_combine_load_nd`（8/16 混合粒度） | `is_opt_combine_load`（`PersistentSoftmax.cuh:492-497,594-599`；`PersistentSoftmax_maca.cuh:610-738`） |
| mcPytorch Softmax `dim=49` 16-bit 偶 batch | 延迟 | 1 wave 2 行；lanes 0-16/47-63 各读 2，17-46 读 1（98 元素） | `warp_reduce_32_threads`（offsets 16..1，不跨 bit5 边界，两行各占半 wave） | `PersistentSoftmax.cuh:498,566-570`；`PersistentSoftmax_maca.cuh:740-847` |
| mcPytorch Softmax `dim=32` 偶 batch 4B 对齐 | 延迟 | 缩小逻辑 warp：f32 warp_size=8（8 lanes×4）；16-bit warp_size=4（4 lanes×8）；block 128 → 16/32 行/block | `softmax_warp_forward_dim_32_{float32,half_bhalf}`；`warp_reduce_8_threads/4_threads` | `PersistentSoftmax.cuh:499,571-593`；`PersistentSoftmax_maca.cuh:849-986` |
| mcPytorch Softmax 其余（masked/fp64/非对齐/非 2 幂） | 回退 | `torch_size=min(next_pow2,64)`，WARP_BATCH=(next_pow2≤128)?2:1 | 通用 `softmax_warp_forward`（支持 mask）/`softmax_warp_forward_double` | `PersistentSoftmax.cuh:600-649` |
| vLLM `merge_attn_states` | 延迟/带宽 | 128 线程/block，grid=`ceil(total_threads/128)`；每线程在寄存器合并 prefix/suffix | `p_scale=p_se/out_se`，`o=p·p_scale+s·s_scale`；可选 FP8 输出先用 1/scale 预倒数 | `vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:149-169,173-180` |
| sglang `dcp_peer_merge_maca` 4-rank MLA | 延迟 | Triton grid=(b,16)；每 (b,h) 一个 CTA | rank0..3 的 partial out/LSE/sink 经 IPC 表读取；`m=max(sink,l0..l3)`、`denom=exp(sink-m)+Σexp(li-m)`、`acc=Σvi·exp(li-m)` | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:43-60` |

### Top-K 的 Shape-Regime 切换表

| 实现 / Regime 区间 | 硬件瓶颈 | Tile & Stage | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| mcPytorch TensorTopK `dim_size∈{8,16,32,64}` | 延迟（1 wave/行） | `block=round_up(dim,64)`（64 线程=1 wave）；`if(tid>=WARP) return`；0 SMEM | `gather_topk_kernel_wave<WARP=8/16/32/64, MASK=0xff/0xffff/0xffffffff/0xffffffffffffffff>`；每线程 1 元素打包 int32；`warpSortDescending` 双调（W=8/16/32/64 → 6/10/15/21 级） | `mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:299-342` |
| TensorTopK `dim_size=128, k∈{2,4,8}` | 归约合并 | 2 waves/行（block=128）；`WARP=2k=4/8/16`；SMEM=`WARP*4B`=16/32/64 B | 每 wave 64-lane 双调排序保留前 k（`tid_in_warp<k` 写 shared）；首 wave 读 2k 项二次双调 | `TensorTopK.cuh:343-375`；kernel `:239-278` |
| TensorTopK `dim_size=256, k∈{2,4,8}` | 归约合并 | 4 waves/行（block=256）；`WARP=4k=8/16/32`；SMEM=32/64/128 B | 4 wave 各写 k 项 → 首 wave 归并 4k 项；`WARP=(dim/64)*k` | `TensorTopK.cuh:376-408` |
| TensorTopK 其他 dim/k | 通用 | `gatherTopK_opt`：block≤1024，`__shared__ int smem[64]`（MACA 分支 256 B） | Radix-select 找阈值 + 两轮 `exclusiveBinaryPrefixScan` | `TensorTopK.cuh:32-163,49-53` |
| vLLM `topk_softmax` `num_experts` 2 的幂（64/128/256/512） | 延迟/带宽 | 1 wave 打包 `ROWS_PER_WARP=WARP*VPT/EXPERTS` 行；`THREADS_PER_ROW=EXPERTS/VPT`；VPT=8 bf16 | 每行 16/32/8 lane（E=128/256/64）；`__shfl_xor_sync(..., width=THREADS_PER_ROW)` 做 max/sum 与 argmax；0 SMEM（寄存器 row_chunk） | `vLLM-metax/csrc/libtorch_stable/moe/topk_softmax_kernels.cu:652-680,768-772` |
| vLLM `topk_softmax` 非 2 幂 / 大 E | 带宽 + workspace | 通用 `moeSoftmax/moeTopK/moeTopKFast`（TPB 线程/block，CUB BlockReduce） | 写 workspace 再 top-k | `needs_workspace = !is_pow_2 || num_experts>256`（`:869-871`） |
| vLLM `grouped_topk`（DeepSeek 分组门控） | 延迟 | 1 warp/组；`num_warps≥n_group`；dynamic SMEM `val_bytes+idx_bytes` round_up 256 | `warp_topk::warpSelect` 每组 top-2，`__ballot_sync(FULL_WARP_MASK=0xffffffff, equal_to_max)` tie 计数；跨 warp 汇总后 warp0 选 topk_group | `vLLM-metax/csrc/libtorch_stable/moe/grouped_topk_kernels.cu:488,505-600` |
| vLLM `persistent_topk`（k∈{512,1024,2048}） | 带宽/SMEM | `kThreadsPerBlock=1024`；Decode(2048 bins, seq≤8192)/Medium(256 bins+4 轮 FP32 refine, seq≤32768)/Large(多 CTA 4 轮全局直方图) | 单 CTA 持久化；`cub::BlockScan<int,1024>` 桶前缀和；warp-aggregated atomic；`kSmemMedium=35968 B`、`kFixedSmemLarge=2064 B`；host 门控 `max_smem_per_block>=128 KiB` 才可走 medium（C500 64 KiB 不可，C600-U 128 KiB 恰可） | `vLLM-metax/csrc/libtorch_stable/topk.cu:41-47,61`；`persistent_topk.cuh:36,196-204,604-822,869` |
| sglang `fast_topk`（radix-select） | 带宽 | `kThreadsPerBlock=1024`；`s_histogram_buf[2][256+128]`；`s_input_idx[][SMEM_INPUT_SIZE]` 动态 | 8-bit 粗直方图→阈值桶→高于桶直接写出 + 桶内候选下一轮 8-bit refine（最多 3 轮）；`length<=kTopK` 走 `naive_topk` | `sglang/python/sglang/kernels/jit/csrc/elementwise/fast_topk.cuh:15-16,41-61,62-95,124-213,225-286` |
| sglang `moe_topk_softmax` | 延迟 | 同 vLLM 结构（`THREADS_PER_ROW` 整除 `WARP_SIZE=32`）；E=128→128/VPT | `SGLANG_SHFL_XOR_SYNC_WIDTH`（`:41`）；寄存器 row_chunk；`topk==1` 走 `moeTopKFast` | `sglang/python/sglang/kernels/jit/csrc/moe/moe_topk_softmax.cuh:41,301-478,480-623` |
| sglang `moe_fused_gate` | 延迟 | `moe_fused_gate_kernel_small_token`：多 warp/行（≤12）+ SMEM `warp_maxs/warp_experts/selected_experts[kMaxTopK]`；`moe_fused_gate_kernel`：1 warp/行，`shared_mem=warp_id*num_experts*2*4B` | 串行 `topk_routed` 轮 argmax-and-mask（每轮 `__shfl_down_sync` 归约 + `__syncwarp`）；选完 `warp::reduce_sum<kMaxTopK>` 重归一化；`kMaxTopK≤kWarpThreads=32` static_assert | `sglang/python/sglang/kernels/jit/csrc/moe/moe_fused_gate.cuh:13-19,61-160,187-274` |
| sglang `minimax_decode_topk`（k≤64） | 延迟 | `kCTASize=512`；3 档：`num_blocks≤8*kNumWarps`（O(n²) rank）/`≤512`（4-pass 8-bit radix,1 elem/thread）/`≤16384`（4-pass radix 多元素寄存） | 输出排序：`__MACACC__` 分支用 64-lane ballot `__ballot_sync(0xffffffffffffffffULL, tie<target)`+`__popcll`，lane64==0 写 `out[rank]`；CUDA 分支 32-lane/`__popc` | `sglang/python/sglang/kernels/jit/csrc/minimax/minimax_decode_topk.cuh:30-56,580-640,615-626` |
| mcoplib C600-U 案例 L（MoE top-8 实测） | 延迟 | warp=64；双调网络 + `SHFL_XOR_8` | 串行 8 轮 argmax（关键路径 32 shuffle）→ 本地寄存器双调排序（k=8）+3 步双调归约合并；仅 `topk==8 && E==128 && fp32` 启用；192→277 GB/s（+44%），k=4 tournament 回退、k=16 错 | `mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:1165-1264` |

### Collectives 的 Shape-Regime 切换表

| 区间 | 硬件瓶颈 | Tile & Stage | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| 极小消息 | 延迟/flag 握手 | **LL**：`stepLines=buffSize/8/16`；`NCCL_LL_LINES_PER_THREAD=8`；`NCCL_STEPS=8` | 每线程 `storeLL` 写 `{data1,flag1,data2,flag2}` 16B 带 flag；`recvReduceSend` 自旋等 flag；`NCCL_LL_CLEAN_MASK=0x7ffffff8` 周期清 flag | `bytes <= mcclParamP2pLLThreshold()`（`mccl-nccl/src/enqueue.cc:586`）；或 `NCCL_PROTO=LL` |
| 中等消息 | 带宽 | **Simple**：`stepSize=buffSizes[SIMPLE]/8/sizeof(T)`；block 512 线程（8 waves=64 lane） | `prims.send/recvReduceSend/directRecv` 按 chunk；MetaX `__synclds()`=`arrive 0x3000; barrier`（`mccl-nccl/src/device/common.h:28-30`）；`barrier()`：nthreads==512→`__syncthreads`，否则 `barrier_by_group()` 自旋 shared atomic + `__builtin_mxc_sleep(1)` | 默认 `protoEnable={1,2,1}`；`mccl-nccl/src/device/primitives.h:18-32` |
| 大消息、单机 | 带宽/flag 开销 | **LL128**：128B 行=15×u64 数据+1×u64 flag（`NCCL_LL128_LINEELEMS=16, DATAELEMS=15, ELEMS_PER_THREAD=120, SHMEM_ELEMS_PER_THREAD=8`）；MetaX lane 排布 `ix=g*WARP_SIZE-16*(g/2)+wid-(g%2)*(wid/4)` | `flagThread=(tid%4)==3`；`__builtin_nontemporal_load/store`；`WARP_MASK 0xffffffff` | **默认关闭**：FakeHcclCap=119→`minCompCap=119`→tuning 的 `switch(minCompCap){case 70/80:…; default:pEnable&=0}`；`MCCL_LL128_FORCE_ENABLE` 无调用点；仅用户 `NCCL_PROTO=LL128` 强制 | `mccl-nccl/src/device/prims_ll128.h:16-100,134,228,341-372,409-430,511-540`；`mccl-nccl/src/graph/tuning.cc:271-317` |
| 多机 | 网络 | Tree（`runTreeUpDown/runTreeSplit`）/Ring（`runRing`）；CollNet/NVLS 在 MetaX 无硬件支持 | `runRing`：`nelem=min(chunkCount, remCount-chunkOffset)` 循环；`prims.recvReduceSend` 等 | `cpu` algoEnable；`NCCL_ALGO` 覆盖；allreduce 默认 `runTreeUpDown`/`runRing` 由 tuning bandwidths 选（`mccl-nccl/src/graph/tuning.cc:143-230`） |
| 通道/线程数 | — | `MAXCHANNELS=32`、`CHANNEL_LIMIT=16`；Simple/LL max nthreads=512；LL128 max 640（但 `NCCL_MAX_NTHREADS=512` under MN_MIXED；源码自相矛盾，launch bounds 512） | `args->nWarps*WARP_SIZE`(64) | `mccl-nccl/src/include/device.h:62-69,92`；`mccl-nccl/src/graph/tuning.cc:121-133` |
| vLLM `custom_all_reduce` | 单机 ≤16 rank（`world_size>16` 抛异常） | IPC 指针数组；`Signal` meta（`sizeof(vllm::Signal)`） | 每 rank 写自身 buffer + Signal flag，无 NCCL；支持 graph 注册/IPC meta；构建部分分支仅 `#if !defined(USE_ROCM) && CUDA_VERSION>=12000 && !defined(USE_MACA)`（`:61`） | `vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:17-202` |
| vLLM minimax Lamport | Q/K per-token RMS + 跨 rank AllReduce（NRanks 模板） | `__launch_bounds__(1024)`；grid=`min(max_grid, cluster_num*cluster_size)`（sm90+）或 `grid_size` | **Lamport 三缓冲**：`flag_value%3` 选 data slot、`(flag+2)%3` 清 slot；`atomicAdd(counter_ptr,1)` 进入；block0 等 `counter==gridDim.x` 后推进 flag；每 token 写 NRanks 份 partial 到各 rank buffer，自旋 `ld_global_volatile` 读齐 | `vLLM-metax/csrc/libtorch_stable/minimax_reduce_rms_kernel.cu:35-78,132-183,236-330,658-695` |

## 硬件约束方程与单轮迭代时序

### SMEM 与寄存器方程

- **mcPytorch LayerNorm pass1**（N=4096 bf16, `threads=(64,8)`=512 线程=8 waves）：
  ```
  row data 4096*2=8192 B 留在寄存器/直接 global 读，不占 SMEM
  meansigmabuf[2*pow2_y] = 2*8*4 = 64 B
  countbuf[pow2_y/2]     = 4*4 = 16 B
  remaining=0（N=4096 时 y=8 恰为 2 的幂）
  合计 = 3*pow2_y*4 = 3*8*4 = 96 B  <= 64 KiB/AP
  寄存器：Welford(mean,sigma2,count)=3 fp32 + vec_t data[8] bf16=4 + out[8]=4 ≈11–16 fp32 + 下标 ≈24–32 regs/thread
  512 线程/block × 32 = 16384 regs/block；131072 regs/AP → 8 block 可容；但 threads 2048/AP → 4 block/AP=32 waves（满载）
  若 STREG/MTREG 保守取 104 → 7 waves/PEU = 28 waves/AP → 有效 3.5 → 3 block/AP
  ```
  sglang `rmsnorm_cta` SMEM `float smem[33]`=132 B；`fused_add_rmsnorm` `shared_memory[32]`=128 B；mcoplib C600 案例 A `sm_size=NT>>4=8` → `float sm_sum[8]`=32 B；案例 F 0 B。
- **mcPytorch Softmax dim=1024 bf16**（64-lane wave，block=`threads=(64,2)`=128 线程=2 waves）：
  ```
  SMEM = 0 B（全寄存器 + shuffle）
  elements[1][16] fp32=16 regs；pack 2×8 bf16=8 regs；max/sum/rcpf+指针 ≈30–36 regs/thread
  128*36=4608 regs/block；131072/AP → 28 block 寄存器可容；threads 2048/AP → 16 block/AP=32 waves
  每行数据量 1024*2=2048 B 读 + 2048 B 写
  ```
- **Top-K**：
  - `TensorTopK dim=128,k=8`：`__shared__ int32_t idx_and_weight_all[16]`=64 B；每线程 1 个打包 int32 + float 别名 <8 regs；block=128=2 waves；双调比较级数 wave 64:6+5+4+3+2+1=21 步，归并 16:4+3+2+1=10 步。
  - `vLLM topk_softmax E=128 bf16`：每行 128×2=256 B；1 wave(64 lanes) 处理 4 行→1024 B/wave；每线程 `THREADS_PER_ROW=16`、VPT=8=16B；SMEM=0；寄存器约 24 regs/thread；512 线程 block → 12288 regs/block，131072/AP → 10 block 可容，threads 2048/AP → 4 block。
  - `vLLM persistent_topk`：`kFixedSmemLarge=2064 B` + `chunk_size*4`；`kSmemMedium=35968 B`；host 门控 128 KiB（medium）/144 KiB（sampled，且 `#ifndef USE_MACA`）。
- **mccl-nccl**：
  - LL：`stepLines=buffSizes[LL]/8/sizeof(mcclLLFifoLine=16)`；每线程写 8 行→8×16=128 B 带 flag。
  - LL128：每线程 120 个 u64 数据（960 B）分布在 128B 行（16 u64，最后 1 u64 flag）→ 有效载荷比 15/16=93.75%；SMEM `NCCL_LL128_SHMEM_SIZE = 8*NCCL_LL128_MAX_NTHREADS = 8*640 = 5120 u64 = 40,960 B (40 KiB)`（`mccl-nccl/src/include/device.h:90-98`）；若按 MN_MIXED 实际 512 线程 → 8*512*8=32,768 B（32 KiB）；C500 64 KiB/AP → 32 KiB 至多 2 block/AP，40 KiB → 1 block/AP；C600-U 128 KiB → 32 KiB 可 4 block/AP。寄存器：`regs[NCCL_LL128_ELEMS_PER_THREAD=120]` u64 = 240×32-bit regs/线程 → 接近 per-wave 256 MTREG 上限与 C600 255/thread 上限；512×240=122880 仅 1 block/AP 且无余量，这是 LL128 默认关闭的实际代价之一。
  - Simple 单步 `T_step ≈ T_wait_flag + T_load(stepSize/nthreads) + T_reduce + T_store + T_barrier`；Ring AllReduce 总步数 `2(n-1)`（`mccl-nccl/src/device/all_reduce.h:22-106`）。

### 单轮迭代时序：GVM / BSM / Slot 2 / Barrier

**(A) mcPytorch LayerNorm pass1（N=4096 bf16, `threads=(64,8)`, 512 线程=8 waves，2 waves/PEU）**：
```text
cycle →    0        100       200       300       400       500       600
GVM/ldg:   [load 16B×8 per warp0..7（8 warps×64 lanes×16B=8192 B；同步 LDG）·····································]
Slot2:     [welford cmp + rcpf 依赖链 per thread（delta→rcpf→mean）···································]  [rcpf(N)]
shuffle:                                      [6×SHFL_DOWN (64-lane 或 16-lane 子组)                    ]
SMEM/BSM:                                     [write partials]|[__syncthreads]|[tree L1]|[sync]|[tree L2]|[sync]  (SMEM 96 B；sts 不连续)
VALU:                                                             [read μ,σ²][out=γ(x-μ)/σ+β]
STG:                                                                       [16B×8 vec store           ]
HBM/L2:    |>------------- 8192 B read -------------->|                       |>---- 8192 B write ---->|
Barrier:                                                 ^__syncthreads ×3（若用 16-lane 单 barrier 方案降为 1）
T_smem/T_HBM: 96 B smem 从不构成瓶颈；瓶颈是串行 Welford 依赖链（每元素 1 rcpf + 2 fma）与 6 次 shuffle；
再说明：同 AP 其余 3 个 resident block 在 sync/rcpf 间隙发 load/store，AP 级 HBM 流水不断。
```

**(B) mcPytorch PersistentSoftmax dim=1024 bf16（1 wave=1 行，64 lanes，block=128=2 waves）**：
```text
cycle: 0     40     80    120    160    200    240    280
GVM/ldg: [16B×2 per lane: 2048 B total]│
Slot2:                  [local16 cmp]│[__reduce_max_sync(0xffffffffffffffff) 64-lane]
exp:                                [__expf ×16 ────────────]  (T_exp/TPE)
sum:                                                   [add15][__reduce_add_sync 64-bit][rcpf][mul16]
STG:                                                                                [16B×2 store]
Barrier: 无 __syncthreads（单 wave/行；无 BSM sts；无 MMA，Slot2 由 Vector ALU/TPE 独占）
```

**(C) TensorTopK dim=128,k=8（WARP=16,MASK=0xffff,block=128=2 waves,SMEM=64 B）**：
```text
wave0 (lanes 0..63): [load 64 elems][bitonic 64 (21 steps, shfl_xor + 3 cmp)──────────────][store top8→smem]
wave1 (lanes 64..127):[load 64 elems][bitonic 64 (21 steps)──────────────────────────────][store top8→smem]
BSM/SMEM:                                                                                   [sts top8 ×2 waves (64 B)]
Barrier:                                                                                    ^__syncthreads
warp0 (lanes 0..15):                                                                          [load 16][bitonic 16 (10 steps)][store k=8 out]
GVM: 每线程 1 元素 load，依赖链短；T 关键路径≈31 次 shfl + 2 barrier（延迟主导，无 MMA/exp）。
```

**(D) vLLM topk_softmax E=128 bf16（wave=64 lanes = 4 rows ×16 lanes；Slot2 为 VALU）**：
```text
cycle: 0      30     60     90    120    150    180    210    240
GVM/ldg: [1×16B per lane → 1024 B/wave]
max:          [7 cmp][shfl_xor×4 (width=16)]
softmax:              [__expf×8][add7][shfl_xor×4][rcpf][mul×8]
topk:                                  [k=2: argmax+shfl_xor×4 ×2 ────────]
STG:                                                              [weights(2×4B)+idx]
Barrier: 无 smem/无 syncthreads（4 subgroup 并行）；GVM 同步 LDG；无 BSM sts。
```

**(E) mccl-nccl Simple ring AllReduce（单机 n=8, nthreads=512→8 waves=64 lane）**：
```text
step:      0        1        2        3        4        5
GPU0:  [SEND c0][   ][RRS c3][RRS c2][DRRCS c1][DRCS c3][DR c2]
GPU1:  [RRS c0][SEND c1][     ][RRS c3][RRS c2][DRRCS c1][DRCS c3]...
GVM/ldg: 每步 load stepSize/nthreads 个 T（SIMPLE buff，双缓冲 input/output）
SMEM/BSM: Simple 无 flag 行；`__synclds()` = arrive 0x3000 + barrier（common.h:28-30）；LL128 为 128B 行内 15 u64 数据+1 flag
Slot2:    VALU reduce（1 op/element）；无 MMA；T_slot2 ≈ T_reduce
Barrier:  nthreads==512 → __syncthreads()；否则 barrier_by_group() = __threadfence + atomicAdd + while 自旋 + __builtin_mxc_sleep(1)
HBM/L2:   每步 [prev GPU store+flag] ─► [自旋读 flag] ─► [load+reduce] ─► [store next+flag] ─► barrier
LL128（若强制开）：每线程 120 u64 数据/128B 行；240 32-bit regs/thread；512×240=122880 → 仅 1 block/AP；WARP_MASK 0xffffffff 在 64-lane wave 风险。
```
MetaX 差异：LL 读取在 MXCC 下用 `atomicAdd(ptr,0)` 代替普通 volatile load（`mccl-nccl/src/device/prims_ll.h:101-104`）；拓扑带宽 `mcclTopoMetaxLinkSpeed` 恒返回 `C500_METAXLINK_WIDTH 46.0`（`mccl-nccl/src/graph/topo.h:31,239-241`），不区分代数。

## Trick 五问速记

| Trick | ① 省哪种硬件资源 | ② 付什么代价 | ③ 数学性质与精度/确定性 | ④ 负优化场景 | ⑤ 层级 |
|---|---|---|---|---|---|
| 16-lane 子组单 barrier 归约（`c600-guide:145-176`；`mcPytorch SoftMax.cuh:68` 的 BlockReduce_opt） | 省 SMEM（`sm_size=NT/16`，NT=128→32 B）与 2 个 `__syncthreads`（3→1）；省 shuffle 慢路径 | 归约组必须 16 倍数；跨组合并每线程循环读 partial（NT=512→32 次）；`sm_size==32` 时需两级 shared 否则反慢（`c600-guide:319`） | 加法/最大值结合律；IEEE 非结合使 16-lane 树 + 串行合并与 64-lane 蝶形末位不同；Welford `rcpf(new_count)` 在非 2 幂处加相对误差 | hidden≤256 且 block=1 warp 时优势消失（`c500-guide:717` hidden==128 用 SMEM 树）；NT=64/reg=8 溢出→423 GB/s；block 非 64 倍数半 warp 空转慢 2× | 线程/wave/CTA |
| 64-bit mask `__reduce_add_sync/max_sync(0xffffffffffffffff, ...)` | 1 条硬件归约替代 6 次 shuffle+ALU；一次覆盖整个 64-lane wave | 仅 float/half 特化；mask 必须 64-bit；硬件树顺序与软件蝶形不同 | 结合/交换；硬件加法树顺序固定（比 64 累加顺序不同）；漏高 32 lane 会静默错值 | 32-lane 逻辑子组（dim=32 用 warp_reduce_4/8_threads）误用全 mask 会卷进其它行→结果错；32-bit 掩码默认在 wave64 只覆盖半 wave | wave |
| `__builtin_mxc_rcpf` + `x*rcpf` 归一化 | 去每元素慢除法（16 次/线程→1 rcpf+16 mul） | 精度 ~1–2 ulp，`Σ softmax` 不必严格为 1；subnormal flush | 缩放分配律 `exp/Σ=exp·(1/Σ)`；近似倒数破坏严格性但相对误差 ≪ 尾部 | sum 极小/极大时误差放大；batch-invariant/严格确定性场景不可用（vLLM 锁 block=1024 仍不能恢复 IEEE 舍入） | 线程 |
| 寄存器驻留整行 `pack[vec_num][vec]` | 一次 16B load 后注册保留，写回不再读 global（省一巡 HBM） | `vec_num*vec` 寄存器（1024 bf16=16 fp32）；>1024 无专用 kernel | 无（数据流保持） | elements>1024 寄存器升到通用 2048 路径；非 8 倍数无法对齐 | 线程 |
| 缩小逻辑 warp 处理小行（dim=32：warp_size 4/8；dim=49 合并 load） | 行并发 ×8/×16（128 线程 block 从 2 行→16/32 行）；合并 8/16 粒度提高带宽 | vec 变宽（16-bit 8 元素/线程=16B）；batch_count%2==0 与 4B 对齐硬约束 | 仅 max/add 结合律；非 16-lane 快路径；非结合与 64-lane 归约逐位不同 | dim 非 32 或未对齐/奇数 batch 落通用；dim=49 非 2 幂无 combine_load 则向量化失效 | wave 子组 |
| mcPytorch Welford 单遍 + `rcpf` | 避免两遍读（1 次 HBM 遍代替 stats+write 两遍） | 每元素 1 rcpf + delta 依赖链；不同 blockDim.y 改变舍入 | Welford 合并代数等价（(count,mean,sigma2) 群同态）；rcpf 近似与加法顺序使结果非 bitwise | `N≤512` bf16 走 wave1 不受益；`-use_fast_math`/近似倒数破坏 bit parity；非对齐 N 走 tail 路径 | 线程/CTA |
| TensorTopK 打包 `int32=(idx<<16)\|weight_bits` | 1 次 `__shfl_xor_sync` 同时搬 weight+index；单寄存器比较省 ALU | 仅 16-bit dtype（Half/BF16）可用；idx 限 16-bit（dim≤65535） | half/bf16 位模式在非 NaN 上保序（符号位翻转）；低位拼 idx 实现 weight 降序、同值 idx 升序全序 → 确定性 tie-break | fp32（无空位）、NaN/±0 边界未处理；dim>65535 不可用 | 线程/寄存器 |
| TensorTopK `WARP=(dim/64)*k` 的 block-merge | 128/256 行不必整行排序（省 log² 深度）；每 wave 只留 k 项，SMEM 16–128 B | 依赖 `C10_WARP_SIZE==64`；在 32-lane 设备上 warp 数翻倍而槽只开 `(dim/64)*k` → 越界/丢项（文件位于 maca_kernels/ 仅 MACA 路径编译） | `topk(A∪B)=topk(topk(A)∪topk(B))`（单调全序下的过滤同态） | k 非 {2,4,8} 或 dim 非 64 幂时回退 radix；SMEM 槽数与 wave 数绑定 | wave+CTA |
| Radix-select 分遍阈值（sglang fast_topk / vLLM persistent_topk / TensorTopK gatherTopK_opt） | 避免全排序 O(n log n)；8-bit 直方图 O(n) 计数，后轮只处理阈值桶候选；Large 路径跨 CTA 4 轮 | 每轮直方图 SMEM 清零/atomic（sglang 用 256+128 双缓冲乒乓）；跨 CTA 需 atomicAdd+barrier；SMEM 35968 B（medium） | 单调整数键 + 计数分位（与元素顺序无关）；tie 需额外精确 round（`topk_impl.cuh:464-540` 的 radix_tie_select）；确定性模式 | length≤k 或小 batch 时比 naive/bitonic 慢；C500 64 KiB 不满足 128 KiB → persistent_topk medium 不可用；直方图 atomic 顺序影响 token rank | CTA/Grid |
| Bitonic 网络替代串行 argmax（C600 案例 L / TensorTopK） | 把 k 轮串行依赖链（k·logW shuffle，关键路径 32）换成固定 log²W 网络（关键路径 3） | 比较数固定 logW(logW+1)/2 级；只对特定 k（top-8）数学成立，需严格 dispatch | Batcher 双调排序网络是精确全序排序（cos=1.0） | k=4 时 Tournament 更快（330 vs 264 GB/s）；k 不是网络宽度时静默错误（k=16 cos=0.90）；E≠128/topk≠8 需新实例化 | wave |
| 64-lane ballot + 64-bit mask（sglang minimax_decode_topk / topk_impl） | 一次完成 64 项排名，比半 wave 两次 ballot 合并少一半指令 | 必须 `__MACACC__` 条件分支；`0xffffffffffffffffULL` 在 32-lane 设备不合法；topk>64 需多轮 | 排名=计数（全序置换） | topk_impl 的半 wave 移位在 32-lane 硬件上 half=0 恒成立（依赖 `__lane_id()`） | wave |
| mccl LL/Simple/LL128/Tree/Ring 协议选择 | LL/LL128 把 flag 与数据同事务，省额外 atomic/flag 往返；Tree 2 log 级 | LL128 240 regs/线程、WARP_MASK 0xffffffff、MetaX 默认关；LL 依赖 NIC/RDMA 8B 原子性与 flag-after-data；Tree/Ring 需要 buffer 划分 | 分块结合/交换；Ring/Tree 归约顺序不同→逐位不同；确定性需固定 algo/proto/channel | LL128 强制开打爆 occupancy；多机算法选择偏 Hopper 表不匹配 MetaX 拓扑；小消息 LL 自旋开销；FP 非结合导致 run-to-run 差异 | 多卡 |
| MetaX 软件分组 barrier（`barrier_by_group`） | nthreads≠512（256/384）时不能用 `__syncthreads`，改用 shared barriers 计数 + `__builtin_mxc_sleep(1)` 自旋 | 每 barrier 需 `__threadfence`+atomicAdd+自旋，延迟远高于硬件 bar；nthreads 越小参与 warp 越少自旋越久 | 计数到达即同步（线性化点=atomicAdd）；sleep 让出调度 | 满 512 线程走 `__syncthreads` 快路径；非 512 block 频繁同步会拖慢 | CTA |
| `FakeHcclCap=119 → Hopper 表` | 复用厂商 tuning 模型，免维护独立数表 | 带宽/延迟模型是异构链路口径（`perChMaxTreeBws[2]=38.7 GB/s` 等），与 C500 实测 MetaxLink 46 GB/s 既近似又不同源；LL128 自动门控被默认关 | 无 | 多机算法可能偏向 Tree/Ring 中不适配拓扑的一侧；LL128 需手动 env | Grid/多卡调度 |
| Lamport 三缓冲跨 CTA 归约（vLLM minimax） | 避免 kernel 间 launch 与 NCCL 握手；`flag%3` 环形 buffer 实现无锁、免清零跨 rank 交换 | 需 cooperative grid（`__launch_bounds__(1024)` 且 grid≤max_grid）；每 token 自旋等最慢 rank | 加法结合/交换（跨 rank 顺序=r 顺序）；neg-zero sentinel 编码未写入 | grid 超可常驻 block 会死锁；无 `cg::grid_group` 时退化为普通 grid；多机不可用 | Grid+多卡 |
| IPC Signal AllReduce（vLLM custom_all_reduce） | 绕过 NCCL proxy/网络栈，直接 P2P 读写对端显存（单机 ≤16 rank） | 每 rank 注册 buffer/signal；graph 捕获需预注册；`world_size>16` 不支持 | 按 rank 固定顺序累加（确定性） | 跨机不可用；MACA 侧分支被 `#if ... !defined(USE_MACA)` 排除（`:61`），源码未见 MACA 替代 graph 批处理路径 | 多卡（单机） |

## 源码证据（固定 HEAD）

### 固定提交与快照

| 仓库 | 40-char HEAD | 分支 | 快照 |
|---|---|---|---|
| `mcPytorch` | `eda08b2f4982b7009704c3d53bdcacfa402e74cb` | `2.10.0-maca3.8.0` | `maca-deepdive-mcpytorch-eda08b2f` |
| `mcoplib` | `39511c53f37e309128284b5fd0097cbe3ee721de` | `main` | `maca-deepdive-mcoplib-39511c53` |
| `sglang` | `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `release/v0.5.22` | `maca-deepdive-sglang-1c1ca8ba` |
| `vLLM-metax` | `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `master` | `maca-deepdive-vllm-metax-2b99eff7` |
| `mccl-nccl` | `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `2.20.5` | `maca-deepdive-mccl-nccl-157bc6bb` |

### 关键行段索引

- **mcPytorch Norm/Softmax/TopK**：`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/layer_norm_kernel_opt.cuh:7,32-80,107-179,183-250,280-415,435-470,548-660,2071-2249`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/PersistentSoftmax_maca.cuh:1-71,73-225,227-295,297-384,386-517,519-608,610-738,740-847,849-986`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/SoftMax.cuh:1-70,87-110,118-160,168-245,328-355`；`mcPytorch/aten/src/ATen/native/cuda/PersistentSoftmax.cuh:449-649`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/TensorTopK.cuh:32-163,165-205,208-278,281-413,416-429`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/SortingRadixSelect.cuh`；`mcPytorch/aten/src/ATen/native/cuda/maca_kernels/LoopsUtils.h:10-108,232,293-296`；`mcPytorch/aten/src/ATen/cuda/CUDAContext.cpp:38-40`。
- **vLLM-metax Norm/TopK/AllReduce**：`vLLM-metax/csrc/libtorch_stable/layernorm_kernels.cu:14-100,106-210,253-275,323-329,344-373`；`vLLM-metax/csrc/libtorch_stable/layernorm_quant_kernels.cu:22-84,87-200,229-260,292-309`；`vLLM-metax/csrc/libtorch_stable/attention/merge_attn_states.cu:16-180,257-330`；`vLLM-metax/csrc/libtorch_stable/moe/topk_softmax_kernels.cu:278-470,479-600,604-680,688-772,860-930`；`vLLM-metax/csrc/libtorch_stable/moe/grouped_topk_kernels.cu:42-43,56-390,433-600,689`；`vLLM-metax/csrc/libtorch_stable/moe/topk_softplus_sqrt_kernels.cu:108,143-182,470,562-564`；`vLLM-metax/csrc/libtorch_stable/topk.cu:28-175,256-300`；`vLLM-metax/csrc/libtorch_stable/persistent_topk.cuh:23-46,52-56,119-390,399-570,604-822`；`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:17-202`；`vLLM-metax/csrc/libtorch_stable/minimax_reduce_rms_kernel.cu:35-78,132-183,236-330,658-695`；`vLLM-metax/csrc/core/cuda_compat.h:35-37`。
- **sglang Norm/Softmax/TopK**：`sglang/python/sglang/kernels/jit/csrc/elementwise/rmsnorm.cuh:25-201`；`sglang/python/sglang/kernels/jit/include/sgl_kernel/impl/norm.cuh:33-47,60-127,139-160`；`sglang/python/sglang/kernels/jit/csrc/elementwise/fused_add_rmsnorm.cuh:57-135`；`sglang/python/sglang/kernels/jit/csrc/elementwise/fast_topk.cuh:15-16,41-61,62-95,124-213,225-286`；`sglang/python/sglang/kernels/jit/csrc/moe/moe_topk_softmax.cuh:41,301-478,480-623`；`sglang/python/sglang/kernels/jit/csrc/moe/moe_fused_gate.cuh:13-19,61-160,187-274`；`sglang/python/sglang/kernels/jit/csrc/minimax/minimax_decode_topk.cuh:30-56,580-640,615-626`；`sglang/python/sglang/kernels/jit/include/sgl_kernel/deepseek_v4/topk_impl.cuh:107-182,464-540`；`sglang/python/sglang/kernels/jit/include/sgl_kernel/warp.cuh:23-24,42-127`；`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:32-71,95-160`。
- **mcoplib 指南/实现**：`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:35,131-143,145-176,188-196,206,225-252,319,466,609-698,1165-1264`；`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:152-165,173-188,707-714,717`；`mcoplib/op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu:644-690,693-715`；`mcoplib/op/qk_rms_norm.cu:1-327`；`mcoplib/kernel/rms_norm_vllm.cuh:1-537`；`mcoplib/kernel/moe_softmax_topk.cuh:1043-1060,2378-2382`；`mcoplib/unit_test/test_cp_gather_indexer_k_cache.py:12-24`。
- **mccl-nccl**：`mccl-nccl/src/device/all_reduce.h:22-106,113-470,484-497`；`mccl-nccl/src/device/reduce.h:12-76`；`mccl-nccl/src/device/reduce_scatter.h:14-56`；`mccl-nccl/src/device/prims_ll.h:61-78,91-141,147-265,276-330,605-680`；`mccl-nccl/src/device/prims_ll128.h:16-100,134,228,341-372,409-430,511-540`；`mccl-nccl/src/device/prims_simple.h:30-110`；`mccl-nccl/src/device/primitives.h:18-60`；`mccl-nccl/src/device/common.h:18-46,132-139,255-330`；`mccl-nccl/src/device/common.cu:13-24`；`mccl-nccl/src/device/op128.h:12-90`；`mccl-nccl/src/device/reduce_kernel.h:20-110`；`mccl-nccl/src/include/device.h:32,47-51,62-98`；`mccl-nccl/src/init.cc:542-549,908,974,1399-1404`；`mccl-nccl/src/graph/tuning.cc:55-105,121-133,140-185,271-317`；`mccl-nccl/src/graph/topo.h:31,239-241`；`mccl-nccl/CMakeLists.txt:459`。

## 未决问题与验证边界

- **数值确定性**：`__reduce_*_sync` 硬件树、16-lane 子组树、64-lane 蝶形与串行合并顺序不同；Welford `rcpf`、softmax `__expf`/`rcpf` 近似；radix/topk tie-break 与 block merge 顺序；collectives Ring/Tree 归约顺序——同一输入在不同配置下不保证 bitwise 一致。vLLM `batch-invariant` 锁 block=1024 只固定一种切分，不恢复 IEEE 正确舍入。
- **mask/width 风险**：vLLM 默认 `WARP_SIZE=32`（`vLLM-metax/csrc/core/cuda_compat.h:35-37`）与 sglang `kFullMask=0xffffffff`（`warp.cuh:23-24`）在 64-lane wave 上的行为、`__shfl_*_sync(width=16/32)` 的 cu-bridge 语义、`mccl` `WARP_MASK 0xffffffff` 与 LL128 32-lane lane 排布均未在 C500/C600-U 实机验证；mcoplib 测试明确记录 `__syncwarp()` 在 64-lane/32 定义下的 stale batch_idx bug（`mcoplib/unit_test/test_cp_gather_indexer_k_cache.py:12-24`）。
- **mccl-nccl 边界**：`FakeHcclCap=119` 使 tuning 走 Hopper 表（`tuning.cc:140`）；LL128 自动门控在 default 关闭（`:307-317`）；`LL128ForceEnable` 定义无调用点（`init.cc:548`）；`NCCL_LL128_MAX_NTHREADS=640` 与 `NCCL_MAX_NTHREADS=512`（MN_MIXED）内部矛盾；`mcclTopoMetaxLinkSpeed` 恒 46.0 GB/s 不区分代数；无多机实测。
- **vLLM custom_all_reduce**：`world_size>16` 抛异常；构建分支 `#if !defined(USE_ROCM) && CUDA_VERSION>=12000 && !defined(USE_MACA)`（`custom_all_reduce.cu:61`）在 MACA 上不走；graph 捕获需预注册；不覆盖多机。
- **未重测**：本卡所有 GB/s 数字（924→1257、423、285→929、192→277、330 vs 264 等）均为 mcoplib C600 指南的 source-reported 实测，非本仓复测，不得外推到 C500；所有周期/字节模型为静态估算。
- **关联卡**：[rmsnorm](../operators/rmsnorm.md)、[layernorm](../operators/layernorm.md)、[activation](../operators/activation.md)、[sampling](../operators/sampling.md)、[maca-wave-reduce-and-32lane-counterexamples](../guides/maca-wave-reduce-and-32lane-counterexamples.md)、[wave-reduction](wave-reduction.md)、[row-wise-norm-softmax-specialization](row-wise-norm-softmax-specialization.md)。
