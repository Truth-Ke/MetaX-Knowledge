---
type: Optimization
title: 'MACA Attention/MLA 流水线与长序列调度：flashattn、mcFlashMLA、McFlashInfer'
description: 三个固定 pin 的 Attention/MLA 源码级合并：flashattn fwd/bwd/Split-KV+Combine（xcore1000 64 KiB vs xcore1500 128 KiB）、mcFlashMLA 576=512+64 V 吸收 decode 与 64x16/64x32 tile 及 get_mla_metadata 调度、McFlashInfer ragged/paged prefill、paged decode 与 persistent cooperative BatchMLAPagedAttention（MLAPlan/QK_SHARD/grid.sync）；含 SMEM/寄存器逐项方程、GVM/BSM/Slot 2 时序、Trick 五问与对 Seesaw/L2 swizzle/软件 exp2 的纠偏；status draft，无上机复测。
tags:
- task.optimization
- task.design
- task.validation
- topic.attention
- topic.hardware
- topic.performance
- topic.memory
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: flashattn-traits
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h#L90-L100
  locator: csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h
  role: header
- key: flashattn-softmax
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/feature/softmax.h#L77-L141
  locator: csrc/flash_attn/flash_kernel/feature/softmax.h
  role: implementation
- key: flashattn-dispatch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h#L332-L546
  locator: csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h
  role: implementation
- key: flashattn-split
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_api/flash_splitkv.cpp#L27-L183
  locator: csrc/flash_attn/flash_api/flash_splitkv.cpp
  role: implementation
- key: flashattn-bwd
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_hdim128_32x64.h#L355-L591
  locator: csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_hdim128_32x64.h
  role: implementation
- key: mcflashmla-traits
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/kernel_traits.h#L226-L242
  locator: csrc/flash_kernel/kernel_traits.h
  role: header
- key: mcflashmla-launch
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_dispatch/flash_fwd_launch_template.h#L38-L39
  locator: csrc/flash_dispatch/flash_fwd_launch_template.h
  role: implementation
- key: mcflashmla-api
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_api/flash_api.cpp#L28-L95
  locator: csrc/flash_api/flash_api.cpp
  role: implementation
- key: mcflashmla-metadata
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/instantiations/flash_fwd_mla_metadata.cu#L7-L96
  locator: csrc/instantiations/flash_fwd_mla_metadata.cu
  role: implementation
- key: mcflashmla-xc1500
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h#L174-L236
  locator: csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h
  role: implementation
- key: mcflashinfer-prefill
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill.cuh#L423-L652
  locator: include/flashinfer/attention/prefill.cuh
  role: implementation
- key: mcflashinfer-prefill-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill_utils.cuh#L56-L140
  locator: include/flashinfer/attention/prefill_utils.cuh
  role: implementation
- key: mcflashinfer-decode
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/decode.cuh#L398-L599
  locator: include/flashinfer/attention/decode.cuh
  role: implementation
- key: mcflashinfer-mla
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla.cuh#L29-L109
  locator: include/flashinfer/attention/mla.cuh
  role: implementation
- key: mcflashinfer-scheduler
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/scheduler.cuh#L1077-L1385
  locator: include/flashinfer/attention/scheduler.cuh
  role: implementation
- key: mcflashinfer-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/utils.cuh#L405-L421
  locator: include/flashinfer/utils.cuh
  role: header
- key: mcflashinfer-cute
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/cute/arch/copy_sm80.hpp#L39-L40
  locator: 3rdparty/mcTlass/include/cute/arch/copy_sm80.hpp
  role: header
aliases:
- maca-attention-mla-pipelines
- flashattn MACA
- mcFlashMLA
- McFlashInfer
- MLA decode pipeline
- Split-KV combine
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: fa-xcore1000-vs-xcore1500-pipelines
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - flashattn-traits
  - flashattn-dispatch
  - flashattn-softmax
  note: flashattn xcore1000 默认 64×64×4（32 KiB，单 stage K，GMEM→寄存器→SMEM）、xcore1500 默认 128×64×4（48 KiB，K 2-stage，bsm async + barrier_gvm<ldg_K_cnt>）；Num_Stages=(kHeadDim==128||kBlockKSmem==32)?2:1；xcore1000 hdim128 用 softmax_rescale_o<Syncthreads=true> 内嵌 sync_threads 充当 V sts→PV LDS barrier；bwd xcore1000 32×64×4 No_double_buffer=true 32 KiB vs xcore1500 ping-pong 40 KiB。
- id: fa-split-kv-combine
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - flashattn-split
  - flashattn-dispatch
  note: run_mha_fwd 在 num_splits<=1 && !force_split_kernel 走 dense；heuristic 以 0.8*num_SMs 早退、eff>=0.85*max 取最小 splits、max_splits=min(128,num_SMs,num_n_blocks)，num_SMs 实为 AP_nums*block_nums_per_AP；combine 用 sLSE[kMaxSplits][kBlockM+1]、__expf/__logf 与 pk_fma_f32；split 后与 dense 不保证 bitwise 相同。
- id: mlafmla-tile-and-clamp
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcflashmla-traits
  - mcflashmla-launch
  - mcflashmla-api
  - mcflashmla-metadata
  - mcflashmla-xc1500
  note: 576=512 nope+64 rope，V=K[:, :512] 同址转置视图；xcore1000 64×16×8w 用分段 Q（65536+8192 同址）+半宽 Split O（64×256 fp32=65536）并依赖 launch clamp min(kSmemSize,64 KiB)；xcore1500 64×32×8w Split 整宽 O=131072 B、NoSplit 峰值 78336 B 但请求 128 KiB；get_mla_metadata 单 warp 贪心切分，num_sm_parts=max(sm_count/h_k/ceil_div(q_tokens,block_m),1)，fixed_overhead_num_blocks=5。
- id: mcflashinfer-prefill-decode
  kind: code
  section: 数学结构与 Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcflashinfer-prefill
  - mcflashinfer-prefill-utils
  - mcflashinfer-decode
  note: prefill 单 kernel 遍历 KV 做 online softmax，partition_kv 由 PreflightBinarySearchKVChunkSize 决定；SharedStorageQKVO union 让 K+V/Q/O/sync 取 max；Q 必须先 load_q_smem_reg 才能复写；xcore1000 LDGBSM=false/LDS_TRANS=false，xcore1500 启用并 paged 关 LDGBSM；paged decode 用 kv_offset_smem 预计算 + cp_async_bsm_wait<half stages>。
- id: mcflashinfer-mla-persistent
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcflashinfer-mla
  - mcflashinfer-scheduler
  - mcflashinfer-utils
  note: persistent cooperative BatchMLAPagedAttention；smem>=128KiB 用 NUM_STAGES=2/CTA_TILE_KV=32/QK_SHARD=true，>=64KiB 用 NUM_STAGES=1；xcore1000 <1,64> 特化 SharedStorage 恰好 65536 B；MLAPlan 用 f(x) 量化阈值 32/64/128/192/ceil_div(x,256)*256，remaining_len>kv_len_limit 才 split，MinHeap 按 cost_function 贪心；结尾 grid.sync()+DevicePersistentMergeStates。
- id: corrections-and-barriers
  kind: code
  section: 纠偏与未使用性质
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - flashattn-softmax
  - mcflashinfer-cute
  note: Has_cp_async 恒为 false，cute cp.async 用 &&0 关闭；三仓无 Seesaw/O_L/O_R、无 L2 8 MiB 感知 block swizzle、无多项式 exp2（全部 __builtin_exp2f/__expf）；FA 默认 barrier_ex(2)，部分 xcore1500 内核用 id 4，FI 固定 id 4；split-KV 与 dense 不保证逐位一致。
gaps:
- 三仓均无寄存器占用/occupancy 实测，本卡所有 MTREG/STREG 数字为 fragment 下界或静态估算，需编译器报告/上机确认。
- flashattn get_tile_size 对 xcore1000 seqlen_q<=32 与 split dispatch 的 64×64 不一致；xcore1500 hdim256 的 block_nums_per_AP=2 未按 128 KiB 修正，属源码启发式偏差，未实测影响。
- xcore1500 的 LDS_TRANS/fast-bf16-cvt 在 ISA 16.x 的真实能力、FI MLA 在 smem 非 64/128 KiB 时的行为、三仓在 C600-U 上运行均未验证。
---
# MACA Attention/MLA 流水线与长序列调度：flashattn、mcFlashMLA、McFlashInfer

## 核心结论与范围

本卡覆盖 `flashattn@8f279843`（fwd / bwd / Split-KV+Combine）、`mcFlashMLA@82c9f1bb`（DeepSeek MLA decode，576=512+64）、`McFlashInfer@4d23f89f`（ragged/paged prefill、paged decode、persistent cooperative MLA decode）三个固定 pin 的源码级流水与调度。基础参数沿用 [c500](../../../metax/hardware/guides/c500.md)、[c500-vector-unit](../../../metax/hardware/guides/c500-vector-unit.md)、[flash-attention](../operators/flash-attention.md)、[flashmla](../operators/flashmla.md)；与 [async-copy-maca](async-copy-maca.md)、[double-buffering](double-buffering.md)、[swizzling](swizzling.md) 的差异和纠偏在 §纠偏 集中列出。

- **代数骨架只有两类性质被使用**：两次 contraction（`S=QK^T`、`O=PV`）与 online softmax 的同态状态 `(m,l,O_tilde)`；跨 split 的 LSE max-shift 合并利用结合律 + 平移不变性；`alpha*O_prev + P@V` 利用标量乘对求和的分配律。IEEE-754 非结合使 `num_splits`/split 顺序改变逐位结果，也使用 `__builtin_exp2f`/`__expf` 硬件近似（源码无多项式修正）。
- **xcore1000 64 KiB vs xcore1500 128 KiB 的核心差异**：xcore1000 主路径是 GMEM→寄存器→SMEM、单 stage K（`kSmemSize` 单 K 布局），靠 4-wave 轮转与 `softmax_rescale_o<Syncthreads=true>` 隐藏延迟；xcore1500 用 `__builtin_mxc_ldg_b128_bsm` 直接 GMEM→SMEM、K 2-stage ring 与 `barrier_gvm<0/ldg_K_cnt>`，V 用 `LDSB64Trans4x16Atom` 硬件转置；bwd xcore1500 用 sQ/sdO ping-pong。
- **mcFlashMLA xcore1000 的 64 KiB 是“clamp + 分段 Q + 半宽 Split O”三者合力的结果**：traits `kSmemSize=131072` 被 launch `min(kSmemSize, arch==xcore1000?64KiB:128KiB)` 截断；kernel 先让 nope Q（65536 B）与 rope Q（8192 B）顺序复用同址并进寄存器，K/V 2-stage 复用同址，Split epilogue 分两次写 64×256 fp32（65536 B）。xcore1500 64×32 的 131072 B 来自整宽 fp32 Split O，是 128 KiB 的必要性而非冗余。
- **长序列调度不是统一阈值**：FA 用 `num_splits_heuristic`（0.8 早退、0.85 max_efficiency、`AP_nums*block_nums_per_AP` 有效槽位）；mcFlashMLA 用单 warp `get_mla_metadata` 贪心切 batch/block（`payload=ceil_div(total_blocks,num_sm_parts)+5`）；McFlashInfer prefill 用二分 `kv_chunk_size`、decode 用 occupancy 实测的 `max_grid_size` 二分、MLA 用 `MLAPlan` 的量化 `f(x)` + MinHeap。
- **明确不存在/被纠偏的内容**：三仓均无 Seesaw/`O_L`/`O_R`；无 L2 8 MiB 感知 block swizzle/rasterization（只有 grid 维度置换 `block_type 0..5`）；无软件多项式/查表 exp2；`Has_cp_async` 恒 false 且 cute cp.async 编译关闭；无硬件 TMA。

## 数学结构与 Shape-Regime 切换表

### 代数结构（仅源码实际使用的性质）

1. **两次 contraction**：`S[b,h,q,k]=Q[b,h,q,d]·K[b,h,k,d]^T` 与 `O[b,h,q,dv]=P[b,h,q,k]·V[b,h,k,dv]`，均用 16×16×16（f16/bf16）或 16×16×32（bf16，K=32 扩展）MMA atom（`flashattn/csrc/mctlass/include/cute/arch/mma_sm80.hpp:147-259`；`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:26-42`；`McFlashInfer/include/flashinfer/mma.cuh:457-477,578-601` 的 MACA 分支直接调 `__builtin_mxc_mma_16x16x16{f16,bf16}`）。
2. **online softmax 同态状态**：
   ```
   m_new = max(m_prev, rowmax(S))
   alpha = exp2((m_prev - m_new) * scale_log2)
   P     = exp2(S * scale_log2 - m_new * scale_log2)
   l_new = l_prev * alpha + rowsum(P)
   O_new = O_prev * alpha + P @ V
   ```
   证据：`flashattn/csrc/flash_attn/flash_kernel/feature/softmax.h:77-108`（`scale_apply_exp2`：在 `:91-98` 注释说明用 `scale_log2` 合并乘加、`:103` `__builtin_mxc_pk_fma_f32`、`:104-105` `__builtin_exp2f`）、`:111-141`（`max_scale_exp2_sum`）、`:176-267`（`softmax_rescale_o`）；`mcFlashMLA/csrc/flash_kernel/feature/softmax.h:162-239,241-331,333-362,364-435,437-506`；`McFlashInfer/include/flashinfer/attention/mla_utils_base.cuh:499-574`（QK_SHARD 时 `m_wg` 交换、`o_scale=ptx_exp2(m_prev*sm_scale - m*sm_scale)`、`fma_f32x2` 更新 O 与 P）。
   状态 `(m,l,O_tilde)` 在“拼接两段 KV 的局部状态”下构成结合、有单位元的合并；每步 rescaling 是标量乘法对求和的分配律。
3. **Split-KV 结合律 merge**：combine 先取 `lse_max`，再 `lse_sum=Σ exp(lse_l - lse_max)`，`lse_logsum=(lse_sum==0||isnan)?INF:__logf(lse_sum)+lse_max`，权重 `exp(lse_accum - lse_logsum)`，O 用 `Float2` + `__builtin_mxc_pk_fma_f32` 累加（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/flash_fwd_split_combine_kernel.h:102-115,149-154,185-207`；`mcFlashMLA/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h:40-44,133-137,160-182,203`）。`num_splits` 变化改变求和结合顺序与 `__expf` 舍入路径，split 与 dense 不 bitwise 相同。
4. **GQA / Paged / varlen**：K/V 头按 `bidh / h_h_k_ratio` 选头（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:107-110`）；varlen 由 `BlockInfo` 从 `cu_seqlens_q/k` 解析每条序列偏移（`flashattn/csrc/flash_attn/utils/block_info.h:12-48`）；paged 按页表间接 gather（`McFlashInfer/include/flashinfer/page.cuh:38-210`、`flashattn/csrc/flash_attn/utils/utils.h:2058-2076`）。
5. **双射 swizzle 与转置**：`Swizzle<3,2,4>`(424)、`Swizzle<2,4,2>`(242)、`Swizzle<3,3,3>`(333) 与 `get_swizzle_offset`（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:141-200`；`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:131-224`；`McFlashInfer/include/flashinfer/permuted_smem.cuh:32-35,58-140`）；`permute_4x4_b16`/`byte_perm` 与 `LDSB64Trans4x16Atom` 是元素置换/转置，必须与 MMA B-operand 的 K-major 期望精确匹配。
6. **未使用/不存在的性质**：无 Seesaw 拆分、无 L2 容量感知 tiling、无软件 exp2、无硬件 cp.async/TMA、无自动调度综合理论；本卡不引用源码中不存在的性质。

### flashattn（fwd / bwd / Split-KV+Combine）

| Shape/Regime 区间 | 硬件瓶颈 | Tile & Stage（xcore1000 / xcore1500） | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| headdim=32（非 split） | SMEM 小、wave 多；`kBlockKSmem=32` → SShift_OPT=3、K 2-stage | xc1000 `128×128×4,T,T`（16 KiB）；xc1500 dropout<1 `128×64×4,T,T`（12 KiB），dropout=1 `128×128×4`（24 KiB） | xc1000 走 `compute_attn_1rowblock_k32`；xc1500 K 2-stage ring（`barrier_gvm<0,4>`/`<ldg_K_cnt,4>`） | `HEADDIM=32` 特化；`params.p_dropout < 1.0f`（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:350-359`） |
| headdim=64 | xc1000 Q+K+V 全单 stage；xc1500 无 Share、Q 另存 | xc1000 `64×64×4,T,T`（16 KiB）；xc1500 `128×64×4,F,F`（32 KiB） | xc1000 `copy_multirow_b64` + `sync_threads<4>` + schedbound；xc1500 bsm async + `barrier_gvm` | `HEADDIM=64` 特化；hub 在 `kHeadDim==64 && kBlockN==128 && !Has_attn_mask` 走 k64_N128（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel.h:659-678`） |
| headdim=96 | 非 64 倍数 → `kBlockKSmem=32`；`kHeadDimV_tail=32` | xc1000 `128×64×4,T,T`（24 KiB，split 用 tail kernel）；xc1500 `128×64×4,T,T`（36 KiB，stage=2） | xc1000 `compute_attn_1rowblock_k64_tail_32` + tail `gemm_rs`；xc1500 bsm async K2 | `HEADDIM=96`；`kHeadDimV_tail = kHeadDimV%64==0?0:32`（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:88`） |
| headdim=128（dense） | SMEM 关键的 64 KiB 档；xc1500 K 2-stage + Q Share | xc1000 `64×64×4,T,T`（32 KiB）；xc1500 `128×64×4,T,T`（48 KiB） | xc1000 hdim128_blockM64：Q/K 经 `copy_global_to_reg`、V 经 `copy_global_to_reg_V`，`softmax_rescale_o<...,Syncthreads=true>` 充当 V store→PV LDS barrier；xc1500 bsm Q/K/V + K ring + `barrier_gvm<ldg_K_cnt>` | `HEADDIM=128`；`Is_Q_in_regs && Share_Q_K_smem` 决定 Share 别名与 Q 进寄存器（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:204-208`） |
| headdim=160 | `kBlockKSmem=32` → SShift_OPT=3、2-stage（xc1500） | xc1000 `64×32×4,T,T`（20 KiB）；xc1500 `128×64×4,T,T`（60 KiB） | xc1000 BN=32 走 `compute_attn_1rowblock_k32_blockN32`；xc1500 bsm async | `HEADDIM=160` 特化（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:464-485`） |
| headdim=192, d_value_rounded=128 | 8 wave 与寄存器压力；V 仅 128 列 | 两者 `128×64×8,T,T, kHeadDimV=128`（48 KiB） | xc1000 `compute_attn_1rowblock_k64_opt`（无 schedbound）；xc1500 `_k64_xcore1500` + schedbound | `HEADDIM=192 && d_value_rounded==128`（`:470-477`；xc1500 `:486-492`） |
| headdim=256 无/有 dropout | xc1000 刚 64 KiB / xc1500 128 KiB exact | xc1000 `64×32×4`（32 KiB）无 dropout / `64×64×4`（64 KiB）有 dropout；xc1500 `128×64×4,F,F`（128 KiB） | xc1000 半宽 V 压 SMEM；xc1500 单 CTA/AP、Q 不在寄存器 | `HEADDIM=256 && !is_dropout`；`p_dropout<1` 才切 64×64（`:504-526`；xc1500 `:520-523`） |
| headdim=512 | xc1000 8 wave + k32 压 SMEM；xc1500 不支持 | xc1000 `64×32×8,T,T`（64 KiB）；xc1500 stderr 返回 | xc1000 `compute_attn_1rowblock_k256`（`gemm_prefetch_lds<...,3>`、sRowMax/sRowSum 跨 warpgroup）；xc1500 不支持 | `HEADDIM=512`；xc1000 `:528-537`；xc1500 `std::cerr` `:539-546` |
| Split-KV（任意 hdim） | 波次不足/长 seqlen_k；Oaccum 需要 fp32 2×Q 或 max(Q,KV) | xc1000 全部 `64×64×4`（hdim512 例外 `32×32×2`）；xc1500 hdim32 `64×64×4`、hdim64 `128×64×4,F,F`、hdim96/160 `64×64×4,T,T`、hdim128 `seqlen_q<=32 → 16×32×1,T,T` 否则 `128×64×4,T,T`、hdim192/256 `128×64×4,F,F`、hdim512 不支持 | xc1000 split hub 按 hdim/paged 分派；xc1500 单 stage `_k64/_k32_xcore1500` | `num_splits>1` 或 `force_split_kernel`（`flashattn/csrc/flash_attn/flash_run/run_mha_fwd.cpp:9-15`）；`get_tile_size`（`flashattn/csrc/flash_attn/flash_api/flash_splitkv.cpp:90-119`） |
| Causal / Local / Varlen / Paged / Softcap / Alibi / AttnMask | 掩码与变长引入分支、OOB 与额外 SMEM（mask） | tile 不变；`Has_attn_mask` 时 hdim64 或 kBlockSmem=32 额外把 mask 放 SMEM | 反向遍历 KV 块，masked iteration 单独循环（`n_masking_steps`）；varlen 用 `BlockInfo` | `EVENK/EVENMN/LOCAL/PAGE_ATTN/SOFTCAP/ALIBI_SWITCH`；`flashattn/csrc/flash_attn/utils/block_info.h:12-48` |
| bwd hdim=32/64/96/128 | hdim128 32 KiB（xc1000）vs 40 KiB（xc1500）；Q/dO bsm async | xc1000 hdim128 `32×64×4,2,2,2,T,F,T`；xc1500 `32×64×4,2,2,1,T,T,F` | xc1000 `[Q,Qt,dO,dOt]` 与 `[K,V]` 共享 smem、Q/dO bsm async；xc1500 ping-pong sQ/sdO + `gemm_prefetch_lds` + `sync_threads<4>` + `barrier_gvm<atomic_add_cnt,4>` | `flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_dispatch_template.h:6-80,97-280` |
| bwd hdim=160/192/256 | 最大 hdim；xc1500 112 KiB（192 v192 64×64×8） | xc1000 `32×32×2/4/8`；xc1500 `32×64×4`（192 v128）、`64×64×8`（192 v192）、`32×32×4`（256） | VarHeadDim/k64；xc1500 Q/dO ping-pong；No_double_buffer 视 hdim | `HEADDIM=160/192/256` 分支（`:199-283`；hc1500 8-wave 256 被注释 `:280`） |
| causal + balance / deterministic | causal 负载不均 / dQ atomic 非确定 | tile 不变；balance 时 gridDimx 减半，每 CTA 处理头+尾配对两块 | balance：`flash_bwd96_work_balance` 或 xc1000 8192/8192 特例；deterministic：`gridDimx=ceil(AP/(b*h))` + per-CTA dq_accum + convert_dQ | `flashattn/csrc/flash_attn/flash_run/flash_launch_parameter.cpp:10-17,39-41`；`flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_launch_template.h:44-53` |
| Split/Combine 后处理 | Oaccum/LSE HBM 读 + 归约 | combine kBlockM∈{4,8,16,32,64}，256 线程；每 block kBlockM 行×kHeadDim | 静态 `sLSE[kMaxSplits][kBlockM+1]`、`Allreduce` 求 max/sum、`pk_fma_f32` 累加 O | `COMBINE_BLOCKM_SWITCH`、`Log_max_splits`（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h:84-108`） |

### mcFlashMLA（576=512 nope+64 rope，V 吸收进 K）

| Shape/Regime 区间 | 硬件瓶颈 | Tile & Stage | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| dense decode xcore1000 `seqlen_q>=64` | 64 KiB 上限；Q 72 KiB/576 需分段 | `64×16×8w, QinR=T, Share=T, Num_Stages=2` | 4×1 冗余 QK（两组各算同一 S）+ 4×2 PV 分 256 列；`gemm_rr`（P 在寄存器、无 P smem）；K 2-stage 寄存器→smem；V 用 `lds4x4_with_swizzle424`+`permute_4x4_b16` | `params.seqlen_q >= 64`（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_dispatch_template.h:104-107`） |
| dense decode xcore1000 `32<=seqlen_q<64` | 同上但 M 减半 | `32×16×4w,T,T,stages=2` | 4 wave 单组 `gemm_rr`，K 2-stage | `seqlen_q >= 32`（`:110-113`） |
| dense decode xcore1000 `seqlen_q<32` | 小 q；SMEM 更小 | `16×16×4w,T,T,stages=1` | 1-stage K（无 ring）；`store_16x16` | else（`:115-118`） |
| dense decode xcore1500（任意 q） | 128 KiB；K 32 列 | `64×32×8w,T,T,stages=2` | QK 4×2 不冗余（`16x16x32`）→ `sP`（4096 B）+ `sync_threads` → PV `LDSB64Trans4x16Atom`；Q 用 333、K 用 K242；`gemm_prefetch_lds<...,4>`；schedbound；`sRowMax` 跨 warpgroup | `run_mla_fwd_splitkv_dispatch<576,xcore1500>` 固定 64×32（`:135-142`）；xcore1500 dense 64×16 分支存在但 instantiation 被注释（`mcFlashMLA/setup.py:350-351`） |
| sparse decode（两 arch 同配置） | topk 稀疏索引 | `64×16×8w,T,T,stages=2` | sparse kernel 处理 indices/topk；xcore1500 sparse 不用 64×32 | `params.is_sparse_attn`（`mcFlashMLA/csrc/flash_api/flash_api.cpp:32-35`；`:121-124,144-147`） |
| sparse prefill（bf16 only） | prefill 形状 | `64×16×8w,T,T,stages=2` | `SparsePrefillParams`；两 arch 同参；`assert(params.is_bf16)` | `run_flash_mla_sparse_prefill_dispatch<576>`（`:72-92`；`setup.py:342-357`） |
| split / no-split | 分区负载（`num_sm_parts`）与 split 尾部 | 只由 `num_sm_parts`/`payload` 决定，不改 tile | metadata kernel 贪心切 batch/block；`NoSplit` 判断；combine 仅 actual_num_splits>1 生效 | `flash_api.cpp:89-93`；`metadata.cu:47`；`flash_dense_mla_decode_kernel.h:59`；`combine_kernel.h:44` |
| cp / dcp | CP world size>1 | tile 不变 | `Is_enable_dcp` 模板 + `Mask<Is_causal,Is_enable_dcp>` | `cp_world_size>1 && cp_tot_seqused_k!=nullptr`（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:45-46`） |

### McFlashInfer（prefill ragged/paged、paged decode、persistent MLA decode）

| Shape/Regime 区间 | 硬件瓶颈 | Tile & Stage | 流水/调度策略 | 源码切换条件 |
|---|---|---|---|---|
| 非 MLA prefill（HEAD_DIM_QK==HEAD_DIM_VO，常见 128） | 64/128 KiB；K/V 与 Q/O 共享 union | CTA_TILE_Q=64；NUM_WARPS_Q=4、NUM_MMA_KV=4、NUM_WARPS_KV=1 → CTA_TILE_KV=64；NUM_MMA_Q=1 | 单 stage K/V（无 ring！每轮 sync 后覆盖）；xcore1000 `produce_k_w`/`produce_v_w` + `compute_sfm_v_with_perm`；xcore1500 `produce_kv`（LDGBSM）+ `compute_sfm_v<true,true>`（LDS_TRANS） | `prefill.cuh:453`（ragged）/`:556`（paged）；`utils.cuh:127-146`；`FA2DetermineCtaTileQ`（`utils.cuh:322-324`） |
| MLA prefill（HEAD_DIM_QK>HEAD_DIM_VO） | MLA 大 head dim；V 转置 | `FA2DetermineCtaTileQ(is_mla=true) → CTA_TILE_Q=128`；arch≥1500 NUM_WARPS_Q=4 否则 8 | 同 union/寄存器 Q 流；V 布局由 `V_THR_LAYOUT` 与 LDS_TRANS 决定；grid 交换 x/z | `HEAD_DIM_QK > HEAD_DIM_VO`（`prefill.cuh:316,531-544`；`utils.cuh:127-146,322-324`） |
| num_ctas_per_sm=2（128 KiB AP 且 `16*HEAD_DIM_QK*sizeof(DTypeQ)*16 < max_smem_per_sm`） | shared 足以 2 CTA | 每 CTA `max_smem_per_block = max_smem_per_sm/2` | 2 CTA/AP 交替隐藏 HBM/同步 | `max_smem_per_sm > (16*HEAD_DIM_QK*sizeof(DTypeQ)*16) ? 2 : 1`（`prefill.cuh:489-491,590-591`） |
| num_ctas_per_sm=1（xcore1000 64 KiB；或 HEAD_DIM_QK=256 严格 `>` 为 false） | 64 KiB 上限 | 整块 AP 归属 1 CTA | — | 同条件；HD=128/fp16→阈值 65536，xc1000 65536 不满足；HD=256→131072，xc1500 131072 不满足 |
| Paged prefill（BatchPrefillWithPagedKVCacheKernel） | 页表间接 + 变长 | tile 同上；`num_mma_kv=4` 固定 | `page_produce_kv/page_produce_k/v` 用预计算 `thr_local_kv_offset`；xcore1000 无 LDGBSM/LDS_TRANS；xcore1500 paged 显式 `LDGBSM_ENABLE=false`、`LDS_TRANS_ENABLE=true` | `BatchPrefillWithPagedKVCacheDispatched`（`prefill.cuh:556-652`）；`prefill_kernels_xcore1500.cuh:342` |
| partition_kv（planner 切 KV chunk） | 波次不足 | 不改 kernel tile；planner 分 `kv_chunk_size`，grid 行数 `Σ ceil_div(packed_qo,cta_tile_q)*ceil_div(kv_len,chunk)` | 写 request/qo/kv tile indices、merge_indptr、o_indptr；kernel 设 partition_kv=true 写 tmp_v/tmp_s；随后 VariableLengthMergeStates/AttentionSum | `PreflightBinarySearchKVChunkSize`（`scheduler.cuh:96-124`）；`prefill.cuh:523-546,627-649` |
| Paged decode（BatchDecodeWithPagedKVCacheKernel） | KV 页表 + GQA group_size | `GROUP_SIZE==1 → tile_size_per_bdx=2` 否则 1；`NUM_STAGES_SMEM` 多 stage | `kv_offset_smem` 预载并刷新下一 stage；`cp_async::load_128b_bsm_pred` + `cp_async_bsm_wait<N>` 双缓冲；`compute_qk`/`update_local_state` | `decode.cuh:398-599`；`scheduler.cuh:160`；`get_heuristic_num_threads`（`decode.cuh:606-616`） |
| Decode split-KV | 波次不足 | `max_grid_size=num_blocks_per_sm*num_sm`；`batch_size*gdy >= max_grid_size` 不 split | 否则 `PartitionPagedKVCacheBinarySearchMinNumPagePerBatch(..., min 128/page_size)`；输出 tmp 后 MergeStates | `scheduler.cuh:160-205`；CUDA graph 下强制 split `:195-200` |
| FI MLA decode smem=128 KiB（xcore1500） | 128 KiB；8 wave；2 stage | `CTA_TILE_Q=64, CTA_TILE_KV=32, NUM_STAGES=2, QK_SHARD=true`；`cluster_size=avg>64?2:1`；`nthrs=(64,4,2)=512` | `xc1500_multistage`：LDS_TRANS=true、LDGBSM=true；`cp_async_bsm_wait<0>`；P 写 `kpe_p_smem`；`grid.sync` + `DevicePersistentMergeStates` | `mla.cuh:51-55`；`scheduler.cuh:1127-1136` |
| FI MLA decode smem=64 KiB（xcore1000） | 64 KiB；1 stage；无 LDS_TRANS | `CTA_TILE_Q=64`（或 batch<16 && avg<=128 时 32）、`CTA_TILE_KV=32, NUM_STAGES=1, QK_SHARD=true`；`<1,64>` 特化 65536 B | `prefetch_kv_indices_64b`（`uint_fastdiv` + `load_32b_pred`）；`load_kv_r`→`load_kv_w`；`compute_mla_qk`；`compute_p` 写 kpe_p_smem；无 LDS_TRANS 的 `compute_mla_pv` | `mla.cuh:56-60`；`scheduler.cuh:1113-1116`；`mla_utils_128b.cuh:282` |
| FI MLA split_kv（remaining_len > kv_len_limit） | 单 cluster 负载超平均 | tile 不变；`num_qo_chunks=max(remaining_len*cluster_size/kv_len_limit,1)` 切 row_tile | 写 merge offsets；kernel 内 partial 写 `partial_o/lse`；`grid.sync()` 后 `DevicePersistentMergeStates` | `scheduler.cuh:1193,1209-1226`；`mla_kernels_xcore1000.cuh:275-282`；`mla_kernels_xcore1500.cuh:302-305,586-589` |

## 硬件约束方程与单轮迭代时序

### flashattn SMEM 字节方程

**fwd dense 通用公式**（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:293-298`；xcore1500 launch 重算 `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:28-32`）：
```
Q_bytes      = kBlockM * kHeadDim * sizeof(Element)            # Element=2B fp16/bf16
K_stage_bytes= kBlockN * kHeadDim * 2 * Num_Stages
V_bytes      = kBlockN * kHeadDimV * 2
Share:  smem = max(Q_bytes, K_stage_bytes + V_bytes)
else :  smem = Q_bytes + K_stage_bytes + V_bytes
Num_Stages = (kHeadDim==128 || kBlockKSmem==32) ? 2 : 1
kBlockKSmem = (kHeadDim%64==0) ? 64 : 32                        # kernel_traits.h:90-100
```
- **xcore1000 dense 实际用单 stage K**（traits `kSmemSize` 用 `SmemLayoutK`，launch 用 traits `kSmemSize`，`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:19`）；kernel 把 K/V 经 `copy_global_to_reg`/`copy_multirow_b64` 进寄存器再写单 stage smem（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_hdim128_blockM64.h:136,188,254,336,421,514`）。**不要把 traits 的 `kSmemKSize_k_stage` 当作 xcore1000 实际分配**。
- **xcore1500 dense** 用 `kSmemVSize + kSmemKSize_k_stage`（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:28-32`），sK 是 3D `SmemLayoutK_k_stage`，`Ksmem_read_index/write_index` 轮换（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:136,202-218,305-308,353-357`）。

**逐项核算（xcore1000 dense，64 KiB 上限）**：

| hdim | Tile（BM×BN×W） | Q | K（单 stage） | V | Share | 合计 | ≤64 KiB |
|---|---|---|---|---|---|---|---|
| 32 | 128×128×4 | 8,192 | 8,192 | 8,192 | max | max(8192,16384)=**16,384 B** | ✓ |
| 64 | 64×64×4 | 8,192 | 8,192 | 8,192 | max | max(8192,16384)=16,384 | ✓ |
| 96 | 128×64×4 | 24,576 | 12,288 | 12,288 | max | max(24576,24576)=24,576 | ✓ |
| 128 | 64×64×4 | 16,384 | 16,384 | 16,384 | max | max(16384,32768)=32,768 | ✓ |
| 160 | 64×32×4 | 20,480 | 10,240 | 10,240 | max | max(20480,20480)=20,480 | ✓ |
| 192 (v128) | 128×64×8 | 49,152 | 24,576 | 16,384 | max | max(49152,40960)=49,152 | ✓ |
| 192 (v192) | 64×64×4 | 24,576 | 24,576 | 24,576 | max | max(24576,49152)=49,152 | ✓ |
| 256（无 dropout） | 64×32×4 | 32,768 | 16,384 | 16,384 | max | max(32768,32768)=32,768 | ✓ |
| 256（有 dropout） | 64×64×4 | 32,768 | 32,768 | 32,768 | max | max(32768,65536)=**65,536** | ✓（=上限） |
| 512 | 64×32×8 | 65,536 | 32,768 | 32,768 | max | max(65536,65536)=65,536 | ✓（=上限） |

**逐项核算（xcore1500 dense，128 KiB 上限；`K_stage` 含 Num_Stages）**：

| hdim | Tile | Num_Stages | Q | K_stage | V | Share | 合计 | ≤128 KiB |
|---|---|---|---|---|---|---|---|---|
| 32 dropout<1 | 128×64×4 | 2 | 8,192 | 8,192 | 4,096 | max | 12,288 | ✓ |
| 32 dropout=1 | 128×128×4 | 2 | 8,192 | 16,384 | 8,192 | max | 24,576 | ✓ |
| 64 | 128×64×4 | 1 | 16,384 | 8,192 | 8,192 | no | 32,768 | ✓ |
| 96 | 128×64×4 | 2 | 24,576 | 24,576 | 12,288 | max | 36,864 | ✓ |
| 128 | 128×64×4 | 2 | 32,768 | 32,768 | 16,384 | max | 49,152 | ✓ |
| 160 | 128×64×4 | 2 | 40,960 | 40,960 | 20,480 | max | 61,440 | ✓ |
| 192 v128 | 128×64×8 | 1 | 49,152 | 24,576 | 16,384 | max | 49,152 | ✓ |
| 192 v192 | 128×64×4 | 1 | 49,152 | 24,576 | 24,576 | no | 98,304 | ✓ |
| 256 | 128×64×4 | 1 | 65,536 | 32,768 | 32,768 | no | **131,072** | ✓（=上限） |
| 512 | — | — | — | — | — | — | 不支持 | n/a |

**Split SMEM 公式**（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h:57-64`）：
```
smem_split = Share_Q_K_smem ? max((Split?2:1)*Q, K+V) : Q+K+V
```
- `2*Q`：Oaccum（fp32）与 Q（bf16）复用同一 SMEM 区（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_split_kernel_k64.h:1183-1247` epilogue）；split kernel K/V 均单 stage（`:1021,1032,1060`）。
- 关键值：xc1000 hdim128 64×64×4 `max(32768,32768)=32768`；hdim256/512 → **65,536 B**（=上限）；xc1500 hdim128 Share=T 64×64×4 `max(65536,32768)=65536`；hdim128 `seqlen_q<=32` 16×32×1 `max(8192,16384)=16384`；xc1500 hdim64/192/256 因 Share=F 退化 `Q+K+V`：64→32,768；192→98,304；256→**131,072**。`if (smem_size >= 32*1024) cudaFuncSetAttribute(MaxDynamicSharedMemorySize)`（`:69-72`）。
- hdim256 paged 特例（`:60-64`）在 shipped 64×64×4 下 `max(Q,KV)=65536` 与主公式一致（0 字节差），只对 Share=true 的 xc1000 生效。

**bwd SMEM 公式**（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:697-717,1093-1103`）：
```
公式 A（hdim 64/96/128/160/32）:
  QdO_b = BM*HD*2B*(No_double_buffer?2:4); KV_b=BN*HD*2B*2; dS_b=BM*BN*2B; P_b=BM*BN*2B; dQ_b=BM*HD*2B
  origin: HD==128 ? KV_b : Is_K_in_regs ? KV_b+dS_b+P_b :
          QdO_b + (Is_V_in_regs ? max(KV_b, KV_b/2+dS_b+P_b) : KV_b+dS_b+P_b)
  kSmemSize1colblock(Ndb=true): HD==96 ? (NWarps==4?32768:16384) : origin
  kSmemSize1colblock(Ndb=false): max(KV_b, QdO_b+P_b+dS_b)
公式 B（VarHeadDim/k64，hdim 32/192/256 与 hdim64+BN128）:
  kSmemSize1colblock = max(Ndb ? Q+dO+dS*2+P : Q*2+dO*2+dS+P, K+V)
```
- 逐项核算（shipped）：xc1000 hdim128 32×64×4 Ndb=T,Kreg=F,Vreg=T → `KV=64*128*2*2=32768`（kernel 手工 smem 别名 `[Q,Qt,dO,dOt]` 4×32×128×2=32768 与 `[K,V]` 相等，是 BN=2BM 的数值巧合，`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_hdim128_32x64.h:106-129`）；xc1500 hdim128 Ndb=F → `max(32768, 32*128*2*4 + 4096 + 4096 = 40960)=40960`；xc1500 hdim192 v192 64×64×8 Ndb=F → `max(114688, 49152)=114688`（112 KiB）；xc1500 hdim256 32×32×4 → `max(69632,32768)=69632`（68 KiB）；xc1000/1500 hdim512 不支持（`:286-297`）。

### mcFlashMLA SMEM 字节方程

traits（`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:226-242`）：
```
kSmemOSize  = size(SmemLayoutO)*4      # (kBlockM,512) fp32 视图
kSmemQSize  = kBlockM*576*2
kSmemKSize  = kBlockN*576*Num_Stages*2
kSmemVSize  = kBlockN*512*2            # 仅参与 kSmemKVSize，不参与 kSmemSize
kSmemSize   = Share ? max(max(kSmemQSize,kSmemKSize), kSmemOSize)
                    : max(kSmemQSize+kSmemKSize, kSmemOSize)
```
Launch clamp（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:38-39`）：`max_smem_size = arch==xcore1000 ? 64*1024 : 128*1024; smem_size = min(kSmemSize, max_smem_size)`。

| 配置 | arch | Q 阶段 | K/V 阶段（别名） | P/RowMax | O epilogue 阶段 | 实际峰值 | traits→clamp | ≤64/128 KiB |
|---|---|---|---|---|---|---|---|---|
| dense 64×16×8w stages=2 | xc1000 | sNopeQ 64·512·2=65,536；sRopeQ 64·64·2=8,192（同址顺序） | sK 16·576·2·2=36,864；sVt 视图 512·16·2·2=32,768≤36,864（alias 于 sK） | 无（P/rowmax 在寄存器） | NoSplit 64·512·2=65,536；Split 半宽 64·256·4=65,536（`store_64x16` 两次 256 列） | **65,536 B** | traits max(73728,36864,131072)=131072 → clamp 65,536 | ✓ 恰好 64 KiB（依赖分段 Q + 半宽 Split 写） |
| dense 32×16×4w stages=2 | xc1000 | 32·512·2=32,768；rope 4,096 | K 36,864；Vt 32,768 | 无 | NoSplit 32,768；Split 半宽 32·256·4=32,768 | **36,864 B** | traits 65,536 → clamp 65,536 | ✓ |
| dense 16×16×4w stages=1 | xc1000 | 16·512·2=16,384；rope 2,048 | K 16·576·1·2=18,432；Vt 16,384 | 无 | 16,384 | **18,432 B** | traits 32,768 → clamp 32,768 | ✓ |
| dense 64×32×8w stages=2 | xc1500 | sQ 整宽 64·576·2=73,728（一次 bsm） | sK 32·576·2·2=73,728；sVt 512·32·2·2=65,536 | sP 64·32·2=4,096；sRowMax 2·64·4=512 | NoSplit 65,536；**Split 整宽 64·512·4=131,072** | Split **131,072 B**；NoSplit max(73728,78336,65536)=**78,336 B** | traits 131072 → clamp 131,072 | ✓ Split 恰 128 KiB；NoSplit 请求 128 KiB → 1 CTA/AP |
| sparse decode 64×16×8w stages=2 | xc1500 | 64·576·2=73,728 | K 36,864；Vt 32,768 | 按 xc1500 布局 | Split 整宽 131,072；NoSplit 65,536 | Split **131,072 B** | clamp 131,072 | ✓ |

> 不要用 `kSmemKVSize=kSmemKSize+kSmemVSize` 求和：V 与 K 同址，`kSmemSize` 用的是 `kSmemKSize` + Q/O，不是 KV 和。

### McFlashInfer SMEM 字节方程

**Prefill `SharedStorageQKVO` union**（`McFlashInfer/include/flashinfer/attention/prefill_utils.cuh:56-77,87,100`）：
```
union { { k_smem[CTA_TILE_KV*HEAD_DIM_QK]; v_smem[CTA_TILE_KV*HEAD_DIM_VO]; };
        { cta_sync_o_smem[NUM_WARPS_KV==1?1:NUM_WARPS_KV*CTA_TILE_Q*HEAD_DIM_VO];
          cta_sync_md_smem[NUM_WARPS_KV==1?1:NUM_WARPS_KV*CTA_TILE_Q]; };
        q_smem[CTA_TILE_Q*HEAD_DIM_QK]; smem_o[CTA_TILE_Q*HEAD_DIM_VO]; }
sizeof = max(K+V bytes, sync bytes, Q bytes, O bytes)          # union 取 max，不是求和
CTA_TILE_KV = NUM_MMA_KV * NUM_WARPS_KV * 16；NUM_THREADS = NUM_WARPS_Q*NUM_WARPS_KV*64
```
- HD_QK=HD_VO=128, CTA_TILE_Q=64, NV_KV=1 → KV=64；k_smem/v_smem 各 16,384 B → K+V=32,768 B；q_smem 16,384；smem_o 16,384；sizeof=**32,768 B**。xcore1000 64 KiB→1 CTA/AP；xcore1500 131072 > 16*128*2*16=65536 → **2 CTA/AP**（每 CTA 预算 65536）。
- HD=128, CTA_TILE_Q=128（MLA 同维演示）→ q_smem/o_smem=32,768；K+V=32,768；sizeof=32,768。
- HD=256, CTA_TILE_Q=64 → K+V=65,536；q/o=32,768；sizeof=**65,536 B**；条件 131072 > 16*256*2*16=131072 为 **false** → 1 CTA/AP。
- HD=192 → K+V=49,152；sizeof=49,152；131072 > 98304 → 2 CTA/AP（预算 65536）。
- fp8 KV（DTypeKV 1B, HD_VO=64）：KV_SWIZZLE=k64B；K/V 按 `DTypeKV==1 && HEAD_DIM_VO==64` 切换（`prefill_utils.cuh:102-116,126-133`）。

**Paged decode**（`McFlashInfer/include/flashinfer/attention/decode.cuh:430-438`；`scheduler.cuh:160-166`）：
```
smem_size = 2*NUM_STAGES_SMEM*tile_size_per_bdx*bdy*bdz*HEAD_DIM*sizeof(DTypeKV)
          + max(tile_size_per_bdx*num_threads*sizeof(DTypeKV*), 2*bdy*bdz*sizeof(float))
tile_size_per_bdx = GROUP_SIZE==1 ? 2 : 1
```
第一项 2 为 K/V 两份；第二项为 `kv_offset_smem` 与 `smem_md` 取较大者。`cp_async_bsm_wait<num_stages_smem/2 * tile_size_per_bdx * 2>()` 按一半 stage 计数等待 GVM（`decode.cuh:533,581`）。

**FI MLA `SharedStorage`**（`McFlashInfer/include/flashinfer/attention/mla_utils_base.cuh:24-60`）：
```
union { { q_smem_nope[CTA_TILE_Q*512]; q_smem_pe[CTA_TILE_Q*64]; }        # DTypeQ 2B
        { ckv_smem[NUM_STAGES][CTA_TILE_KV*512];
          kpe_p_smem[NUM_STAGES][CTA_TILE_KV*max(64,CTA_TILE_Q)]; }        # DTypeKV 2B，KPE 复用为 P fp16
        o_smem[CTA_TILE_Q*512]; }
union { float m_wg[2][CTA_TILE_Q]; float d_wg[2][CTA_TILE_Q]; }
sizeof = max(Q_branch, KV_branch, O_branch) + m/d union 字节
```
- xc1500 2-stage, CTA_TILE_Q=64：Q_branch 65,536+8,192=73,728；KV_branch 2*(32*512*2)=65,536 + 2*(32*64*2)=8,192 → 73,728；O 65,536；m/d 512 → **74,240 B (72.5 KiB)**；请求 ≤131072，1 CTA/AP（cluster=2 时每 AP 只 1 CTA）。
- xc1000 1-stage `<1,64,...>` 特化：q_nope=65,536；o_smem=65,536；branch1 = ckv 32,768 + kpe_p 4,096 + m_wg 512 + d_wg 512 + q_pe 8,192 = 46,080 → **sizeof=65,536 B 恰好卡满 64 KiB**（`mla_utils_base.cuh:46-60`）。
- xc1000 1-stage CTA_TILE_Q=32（通用结构）：Q=32,768+4,096=36,864；KV=32,768+4,096=36,864；O=32,768；m/d=256 → **37,120 B**。

### 寄存器与 StaticActiveWarp（fragment 下界，MTREG）

公式与口径：`StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`（每 PEU；104 STREG → 7 waves/PEU）；每 wave 上限 256 MTREG / 104 STREG；MTREG 2048/AP=512/PEU，STREG 800/PEU；见 [c500](../../../metax/hardware/guides/c500.md) 与 [memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)。三仓无编译器 occupancy 报告，下表为由 tile/fragment 定义推出的必要下界。

| 仓库/芯片/tile | kNThreads | acc_o(f32) | acc_s(f32) | rP(16b regs) | Q(16b regs) | 数据下界 (MTREG) | 与 256/线程比较 |
|---|---|---|---|---|---|---|---|
| FA xc1000 hdim128 64×64×4, QinR=T | 256 | 32 | 16 | 16 | 16 | 80（+K/V 暂存 16+16≈112） | ≤256；smem 32 KiB 可容 2 CTA，2 CTA(8w) 需 STREG≤100 |
| FA xc1500 hdim128 128×64×4, QinR=T | 256 | 64 | 32 | 16 | 32 | 144（+LDS/V 暂存） | ≤256；2 CTA=96 KiB≤128，需 STREG≤100 |
| FA xc1500 hdim256 128×64×4, QinR=F | 256 | 128 | 32 | 16 | 0 | 176 | ≤256；SMEM 128 KiB → 1 CTA/AP=4 wave |
| FA xc1000 hdim512 64×32×8, QinR=T | 512 | 64 | 4 | 2 | 32 | ≈102 | ≤256；8 wave 主要受 STREG≤100 |
| FA xc1500 hdim192 v128 128×64×8, QinR=T | 512 | 32 | 16 | 8 | 24 | 80 | ≤256；8 wave 的直接理由 |
| MLA xc1000 64×16×8 (576/512) | 512 | 64 | 2 | 1 | 36 | ≈103 | ≤256；Q 在 4-wave 组内各一份（冗余） |
| MLA xc1500 64×32×8 | 512 | 64 | 4 | 2 | 36 | ≈106（+s_frag/临时） | ≤256；STREG≤100 是 8 wave 关键 |
| FI MLA 64×32, 512 线程(64×4×2) | 512 | 64（o_frag[16][4]） | 4（s_frag[1][4]） | — | 36 | ≈116 | ≤256；STREG≤100 需实测 |
| FI prefill CTA_TILE_Q=64, HD=128 | 256 | o_frag 量级 32–64 | s_frag 16 | — | 16–32 | ≈80–112（+源码守卫 96<256） | 4 wave 可行 |

### 单轮迭代时序：GVM / BSM / Slot 2 / Barrier

**(A) flashattn xcore1000 hdim128 64×64×4**（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_hdim128_blockM64.h:342,363,428,519`；`softmax_rescale_o<Syncthreads=true>` 见 `softmax.h:194,221`）：
```text
cycle→   |0         T_HBM/ldg K     ...   T_smem/sts K   T_MMA(QK)  T_VALU(max/exp2) T_exp   T_smem/sts V   T_MMA(PV)  |
GVM      |[ldg_b128 K/V 同步到寄存器（无 arrive；GVM 计数接口 cp_async_wait<M>() 仅作计数器）································]|
BSM      |                            [sts K ...........]                                [sts V (≤16 条目, 隔周期)·····]|
Slot2    |  VALU/ADD(极小)                       |===== MMA QK =====|  ==== VALU: max/scale/exp2 (T_VALU+T_exp) ====|== MMA PV ==|
Barrier  |                                                              ^sync_threads() 藏在 softmax_rescale_o (softmax.h:221)|
         |   下一轮 K 的 ldg 可与本轮 PV MMA 重叠（寄存器双缓冲）→ T_iter ≈ max(T_MMA_QK+T_MMA_PV, T_VALU+T_exp, T_HBM) |
```
关键：此路径**没有** `barrier_gvm`；Q/K/V 走同步 `ldg` + 寄存器（`flashattn/csrc/flash_attn/utils/utils.h:854-872`），`sts` 完成由 `sync_threads` 的 `arrive_bsmcnt(0)` 保证（`utils.h:556-561`）。若 `T_VALU+T_exp` 超过 `2*T_MMA`，Slot2 被 Vector 占满、MMA 等 Slot2 → 长 seqlen_k 趋于 VALU/exp2-bound。

**(B) flashattn xcore1500 hdim128 128×64×4**（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:204-218,240-256,330-360,390-430`）：
```text
cycle→ |prologue Q bsm | barrier_gvm<0> | LDS Q | sync | K0 bsm |================ main iter i ================| PV(i) |
GVM    |[Q bsm........]                ^q done         [K(i) bsm + V(i) bsm + K(i+1) bsm 同一 GVM 队列]^barrier_gvm<ldg_K_cnt>: 只留 K(i+1) 的 ldg_K_cnt 个请求|
BSM    |(xcore1500 用 ldg_b128_bsm 直接 GMEM→SMEM，不产生 BSM sts 队列；同步用 barrier_gvm)|
Slot2  |                                  |== MMA QK(i) ==| schedbound |== VALU: rowmax/schedbound/K-load-issue | VALU: exp2/scale/convert |== MMA PV(i) ==|
Barrier|                                  (barrier_ex(2) 在 barrier_gvm 内)                     ^barrier_ex(2) @ :430   (next iter barrier :240/332)|
```
计数：`ldg_K_cnt=size<1>(tKgK)*size<2>(tKgK)` 是每线程一块 K 的 ldg_b128 向量数；`barrier_gvm<ldg_K_cnt>()` 让 `arrive_gvmcnt(ldg_K_cnt)` 等待至多 `ldg_K_cnt` 个未完成 GVM 事件——“下一块 K 可以还在飞，本轮 V 必须到齐”。若未完成事件 >12 进入 GVM 拥塞区，等待变长。`__builtin_mxc_schedbound_begin/end()`（`:404-410`）把下块 K 的发射塞进 QK MMA 之后的空档；xcore1500 k32 的 2-stage/1-stage 源码注释见 `flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k32_xcore1500.h:315-320`（barrier id 4）。

**(C) flashattn xcore1500 bwd hdim128 ping-pong**（`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_hdim128_32x64_4waves_xcore1500.h:389-597`）：
```text
cycle→ |ping-pong A: bsm Q/dO → sQ_A/sdO_A | barrier_gvm<atomic_add_cnt,4> | == S (gemm_prefetch_lds) == | exp2 VALU | sync<4> | == dP/dV/dQ/dK (prefetch_lds) == | ping^=1 |
GVM    |[Q_A bsm, dO_A bsm in GVM queue]    ^ wait atomic GVM drain (atomic_add_cnt)   (下一轮 B 缓冲的 bsm 与本轮 dQ/dK MMA 重叠)                    [atomicAdd 写 dQaccum····]|
BSM    |(bsm 路径 ldg_b128_bsm 直接入 smem；无 sts 队列；dS/P 的 smem 读经 LDS/LDS_TRANS)|
Slot2  |                                        |== MMA S ==|=== VALU exp2 (T_VALU+T_exp) ===| |== MMA dP ==|== MMA dV ==|== MMA dQ ==|== MMA dK ==|
Barrier|                                        ^barrier_ex(4) in barrier_gvm                                     ^sync_threads<4>                                                              |
```

**(D) mcFlashMLA xcore1000 64×16×8w**（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:343-432`）：
```text
cycle→ |prefetch page idx (VALU)| copy K reg→smem (sts→BSM) | sync_threads | ldg_b32 next K (GMEM, 同步) | == QK MMA (4×1, 两组重复) == | mask+softmax (VALU+T_exp) | lds4x4 V (LDS from sVt) | permute_4x4 (VALU) | == PV MMA gemm_rr (4×2) == | read^=1 |
GVM    |[ldg_b32 K next（无 arrive；同步 ldg，HBM 延迟部分被 MMA 掩盖）···············································]|
BSM    |                         [sts K (16 entries, 隔周期)........]                                                                                              |
Slot2  | VALU: idx/offset       |  (sts/ldg control)             |             |                    |==== MMA QK ====|==== VALU exp2/scale/converts ====================|== MMA PV ==|
Barrier|                                                        ^barrier_ex(2) (sync_threads :406)                                                                 |
共享   | sK stage0/1 轮换；sVt 与 sK 同址同 stage（前 512 列）；O 在寄存器累积，epilogue 才经 smem 写出（NoSplit 65536 / Split 半宽 65536） |
```
特点：无 GVM 队列压力（`copy_b32_page_one` 走普通 ldg_b32 到寄存器）、无 bsm async；每轮仅 1 次 `sync_threads`（K 的 sts 后）；P 不落 smem；QK 冗余 2× 与 PV 4×2 并行填充 8 wave。

**(E) mcFlashMLA xcore1500 64×32×8w**（`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:255-326`）：
```text
cycle→ |barrier_gvm<0>| == QK gemm_prefetch_lds (4×2, K=32 atom) == |schedbound| mask+rowmax (sRowMax) | K next bsm (warps<4) | softmax_without_rowmax (VALU+T_exp) | P→sP (sts) | sync_threads | == PV gemm (P from sP, V LDS_TRANS) == | read^=1 |
GVM    |^wait prev K/V bsm |                                            [K next bsm（GVM 队列；深度约束 ≤12 安全 / 13-16 拥塞 / ≥17 严重）]                ^ next iter barrier_gvm<0> 等它    |
BSM    |                                                                                       |[P sts (≤16 entries)···]|                                         |
Slot2  |                       |====== MMA QK (no redundancy) ======|  (K issue) |=== VALU mask/exp2/scale/convert (T_VALU,T_exp) ===|          |===== MMA PV =====|
Barrier|                       ^barrier_ex(2) in barrier_gvm<0>                                                     ^sync_threads (barrier_ex 2) :319                                  |
```
xcore1500 用 1 次 `barrier_gvm<0>`（等 GVM）+1 次 `sync_threads`（等 BSM）覆盖两个异步队列；QK 不冗余，改用 4 KiB sP + 全 CTA barrier 换跨 warpgroup 的 P 共享；V 用 `LDS_TRANS` 直接转置读免去 `permute_4x4`。

**(F) McFlashInfer prefill xcore1000 vs xcore1500**（`McFlashInfer/include/flashinfer/attention/prefill_kernels_xcore1000.cuh:236-393`；`prefill_kernels_xcore1500.cuh:134-245`）：
```text
xcore1000（LDGBSM=false, LDS_TRANS=false）:
cycle→ |sync| lds K | produce V (GMEM→reg→sts) | == QK MMA == | produce K next (GMEM→reg→sts) | sync | lds K next | compute_sfm_v_with_perm (V LDS + permute VALU + PV MMA) | produce V next | sync | ... |
GVM    |[ldg K/V 经寄存器，非 async 队列；HBM 延迟暴露在 ldg]|
BSM    |        [sts V (≤16 entries, 隔周期)····]              |[sts K next····················]|
Slot2  |        | VALU/ldg |               |== MMA QK ==| VALU/ldg (produce) |        |== VALU: LDS/permute + MMA PV（交替）==|
Barrier| ^sync_threads                                       |                                    ^sync_threads                                         |
xcore1500（LDGBSM=true, LDS_TRANS=true；paged 时 LDGBSM=false）:
cycle→ |LDGBSM Q | LDS Q→reg | sync | produce K,V (ldg_b128_bsm → SMEM, GVM queue) | == QK MMA == | sync | produce K next | compute_sfm_v<LDS_TRANS> (V load_64b_trans + PV MMA) | sync | produce V next |
GVM    |[Q bsm + K/V bsm in GVM queue (arrive_gvmcnt via load_128b_bsm)··············································]|
BSM    | 无 sts 队列（LDGBSM 直接入 SMEM；sync_threads 仅作 CTA barrier 与 GVM/复用分隔）                                                                                  |
Slot2  |              | VALU |      | ldg_b128_bsm 发射 (control) |====== MMA QK ======|      | ldg 发射 |== VALU + MMA PV（LDS_TRANS 在 LDS 侧，无 permute VALU）==|           |
Barrier|                                            ^sync :197         ^sync :232                                            ^sync :243                                          |
```
xcore1500 把每轮 sync_threads 从 xc1000 的 2–4 次降到 2 次；paged xcore1500 `LDGBSM_ENABLE=false` 但 `LDS_TRANS_ENABLE=true`，V 用 `compute_sfm_v<true,false>`（`prefill_kernels_xcore1500.cuh:342,547`）。

**(G) FI MLA xcore1500 multistage / xcore1000 1-stage**（`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:98-230`；`mla_kernels_xcore1000.cuh:70-255`）：
```text
xcore1500 multistage（NUM_STAGES=2, LDS_TRANS=true, LDGBSM=true）:
cycle→ |get_kv_offset + prefetch indices (uint_fastdiv) | load_kv_w stage1 (ldg_b128_bsm→smem) | cp_async_bsm_wait<0> | sync | == compute_mla_qk (LDS K + MMA) == | update_mdo_states (m_wg sync + exp2 + fma_f32x2) | compute_p (rowsum + P→kpe_p_smem + sync) | == compute_mla_pv (LDS P + LDS_TRANS V + MMA) == | cp_async_bsm_wait<0> | prefetch next stage |
GVM    |[Q/KV bsm (LDGBSM)·································································]                                                        [next stage bsm·····························]|
BSM    |                                                                                      [P sts? (compute_p 用 smem store → BSM)····]                              |
Slot2  | VALU: divmod/offset 计算      | ldg 发射/control               |               |======= MMA QK (2 warpgroup 各半 KV) =====|== VALU: m/d + exp2 + fma_f32x2 ==| VALU: rowsum/cast/store |====== MMA PV ======|             | ldg 发射 |
Barrier|                                                          ^cp_async_bsm_wait<0> = arrive_gvmcnt(0)+barrier_ex(4) |                    ^sync_threads in compute_p (allgather P across warpgroups)                                   |
xcore1000 1-stage ctq64（LDS_TRANS=false, LDGBSM=false）:
cycle→ |work loop start | load_kv_r (ldg_b64_pred GMEM→regs) | load_kv_w (regs→smem sts) | == compute_mla_qk (load_128b K + MMA) == | update_mdo_states | compute_p (rowsum + P→kpe_p_smem + sync) | == compute_mla_pv (P load_64b + V load_128b + MMA) == | prefetch indices next | load_kv_r next |
GVM    |[load_32b_pred indices + ldg_b64 KV··········································································································]|
BSM    |                                              [load_kv_w 的 sts·········]                                    |[P sts···]                                                                  |
Slot2  | VALU divmod/offset | VALU/ldg | VALU/ldg |        |====== MMA QK =====|== VALU m/d/exp2 ===| VALU rowsum/cast |====== MMA PV ======|                                                       |
Barrier|                                                                                              ^sync_threads inside compute_p (QK_SHARD allgather P)                                                               |
```
`cp_async_bsm_wait<0>()` = `arrive_gvmcnt(0)+barrier_ex(4)`（`McFlashInfer/include/flashinfer/utils.cuh:405-421`）；QK_SHARD 让两 warpgroup 按 KV 分片各算一半 S，`compute_p` 把 P 写入 KPE 已用完的 `kpe_p_smem`（`mla_utils_base.cuh:576-612`），PV 再读该缓冲（`mla_utils_128b.cuh:531-555`）。

## Trick 五问速记

| Trick | ① 省哪种硬件资源 | ② 付什么代价 | ③ 数学性质与精度/确定性 | ④ 负优化场景 | ⑤ 层级 |
|---|---|---|---|---|---|
| FA `Q_in_regs` + `Share_Q_K_smem` | 省 SMEM（hdim128 64×64 省 16 KiB；hdim192 v128 省 48 KiB）与每轮 LDS Q；hdim256 全靠它落 128 KiB | Q 常驻寄存器（约 16–36 MTREG/线程，挤占 256 上限）；Share 时 Q 先读完再写 K，prologue 同步占比高 | 无代数变化；精度不变 | 大 D（256/512）或 8-wave 小寄存器预算→spill；K 极短时 prologue 同步占比高 | CTA/wave |
| FA xc1500 K 2-stage ring（`SmemLayoutK_k_stage` 3D + read/write index） | 隐藏 `T_HBM`（下一块 K 与本轮 QK/PV 重叠） | K SMEM×2（64×128×2×2=32 KiB；hdim256 会超 128 KiB 故退 1-stage）；read/write 索引与双 `barrier_gvm` 变体 | 无代数变化；QK tile 累加顺序不变 | SMEM 紧张（xc1000 64 KiB、xc1500 hdim192/256/64）或 K 极短时 prologue 占比高；Num_Stages=1 是 hdim≠128 且 kBlockKSmem=64 的默认 | CTA |
| FA `__builtin_mxc_schedbound_begin/end` 包住 K 预取 | 减少 Slot2 MMA 与 VALU 指令交错造成的依赖停顿 | 编译器调度自由度受限；包太多会挡好重叠（如 mask ldg 挡在 ldgV 后，`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h:1527`） | 不改数值；若影响 FMA 融合顺序可能改舍入（源码把 schedbound 放在 get_row_max 与 without_row_max 之间） | 迭代本身 VALU 为主或 K 已寄存器预取好时，额外调度块反引 barrier/插入 | wave/线程 |
| FA `softmax_rescale_o<Syncthreads=true>` 内嵌 `sync_threads()` | 省一次独立 barrier 指令；保证上轮 V 的 `sts`（BSM 队列）清空后本轮 PV 才 LDS 读，实现 V 双缓冲 | 把 softmax 内归约与全 CTA barrier 串行化；xcore1500 `Syncthreads=false` 路径不能复用 | 不改数值（同步点不重排浮点归约） | CTA 内各 wave 负载不均（causal mask 仅部分 wave 有活）时快 wave 等慢 wave | CTA |
| FA `barrier_gvm<M>()` 计数等待（`arrive_gvmcnt(M)+barrier_ex(N)`） | 省 GVM 队列排空 bubble（只等必须到齐者，允许下块 K 仍 in-flight） | 必须精确知道每线程未完成事件数（`ldg_K_cnt` 与 bsm copy 发射数一致，否则数据竞争） | 无；计数错会读未落盘 K/V → 不确定数值错误 | `ldg_K_cnt` 大（BN 大/warp 少）→ 等待≈全等；小 tile 下 barrier 开销占比高；barrier id 仅 2/4 滥用冲突 | CTA/wave |
| FA `Swizzle<3,2,4>/<2,4,2>/<3,3,3>` + `get_swizzle_offset` | 使 128b/64b LDS/STS 无 SMEM bank conflict；省地址计算 | 每线程计算 swizzle 偏移；GMEM 指针也要加同一偏移 | 双射 XOR，可逆，不改数值；swizzle 与 `permute_4x4_b16` 布局必须一致 | tile 宽不是 swizzle 周期（kBlockKSmem=32 时 424 不适用，改 242/333）或小 tile 抵消不了偏移 | 线程/CTA |
| FA V 的 `permute_4x4_b16`/`byte_perm` vs xc1500 `LDSB64Trans4x16Atom` | xc1000 省一次显式 V 转置/额外 SMEM；xc1500 省寄存器与 VALU permute | xc1000 多寄存器暂存+字节置换 VALU；xc1500 依赖 `MACA_ARCH_LDS_TRANS_ENABLED` 与特定对齐/layout | 可逆元素置换/转置，无近似；顺序必须匹配 MMA B-operand 期望 | xc1000 用 LDS_TRANS 会因宏未定义/断言退回慢路径；V 维非 64 倍数（hdim96 tail32）需额外 `gemm_rs` tail | 线程/CTA |
| FA packed FMA + `__builtin_exp2f`（`scale_apply_exp2`/`max_scale_exp2_sum`） | 省 VALU 指令（一指令 2 FP32）与一次中间舍入；`scale_log2` 折入 FMA | 依赖 packed 指令与硬件 exp2 近似；`scale_log2=sm_scale*log2e` 预计算 | 分配律 `exp2(x*s-m*s)` 单 FMA + 平移不变性；FMA 减少一次舍入但与非融合结果不同；`__builtin_exp2f` 非 IEEE 正确舍入 | 长序列/FP16/bf16 输出/极端 logits 下硬件 exp2 近似 + FMA 差异可能超参考；softcap/alibi 增分支与模板副本 | 线程 |
| FA `Allreduce`/`Partialreduce`（`__shfl_xor_sync` 48/32/16） | 省 SMEM/shared 归约与 barrier（wave 内 64 lane 归约） | 64-lane wave 需按 offset 48/32/16 分级；跨 warpgroup 仍需 SMEM 交换 | max/sum 结合交换；shuffle 顺序固定、确定但不同于顺序求和 | 跨 warpgroup（>64 lane）需 sRowMax 交换；假定 wave=64，移植到 32-lane 会错 | wave/线程 |
| FA `copy_global_to_reg`/`copy_reg_to_share`（xc1000）vs `copy_b128_bsm_async`（xc1500） | xc1000 可在寄存器做 `swap_swz334`/permute、不占 bsm；xc1500 省寄存器（GMEM 直入 SMEM）与 LDS | xc1000 占寄存器暂存 K/V，sts 受 BSM 16 条目与非连续发射限制；xc1500 不能在寄存器任意 permute，靠 LDS_TRANS/swizzle | 均不改数值；bsm `arrive` 参数必须与 `barrier_gvm` 配套（`flashattn/csrc/flash_attn/utils/utils.h:1544-1557`） | xc1000 在小寄存器预算下 bsm 更省寄存器但仅 k32/k64_tail_32 启用；xc1500 在 V 需复杂重排时不如寄存器路径灵活 | 线程/CTA |
| Split-KV heuristic（0.8/0.85 + eligible splits + `AP*bn`） | 把不足 1 wave 的 `batch*h*m_blocks` 补成多 split 填满 104 AP | Oaccum 额外 HBM 写读 + combine kernel 启动；`get_tile_size` 对 xc1000 seqlen_q<=32 不一致 | `eff=n_waves/ceil(n_waves)` 是负载模型；split 后结合顺序改变，与 dense 不 bitwise 相同 | `batch*h*m_blocks>=0.8*有效槽位` 直接 return 1；`num_n_blocks` 小（短 seqlen_k）时 max_splits 被压小、收益低而 combine 固定开销高 | Grid/多 CTA |
| Split Oaccum 复用 Q SMEM（`(Split?2:1)*Q` 同址） | 省 SMEM 峰值（hdim128 单 Q 16 KiB×2=32 KiB 同时容纳 Q 与半/全宽 fp32 O） | epilogue 按行块分两次/半宽写 smem→gmem，需保证 Q 已不再使用 | 无代数；fp32 Oaccum 保持未归一化 `O_tilde`，combine 做 LSE 缩放，精度优于 fp16 中间 | hdim256 Share=false 时 2Q=64 KiB 与 KV 64 KiB 相等；paged special 正为此 | CTA |
| Split combine `sLSE` 静态共享 + `Allreduce` | 省寄存器（每线程仅持 kNLsePerThread 个 LSE），`+1` 避免 bank conflict | 一次 full-CTA sync + `__expf/__logf` 标量超越函数 | LSE 合并是 max-shift 后的 log-sum-exp；`lse_sum==0||isnan → INF` 处理全 -inf；结果依赖 split 顺序与 `__expf` 近似 | num_splits 接近 128 时静态 smem 与 Oaccum 读主导；kBlockM 小（4/8）时 combine 波次多 | CTA/Grid |
| xc1500 `seqlen_q<=32` 1-warp split tile（16×32×1） | 省 SMEM（16 KiB）与寄存器（1 wave），短-q decode 可 2+ CTA/AP | 1 warp=64 lane 只做 16×32 tile，MMA 效率低；`get_tile_size` 未对 xc1500 同步 | 无 | seqlen_q 稍大（>32）直接跳 128×64×4（64 KiB），中间无 64×32 档 | CTA/Grid |
| FA causal head-tail 配对（`is_balance`） | 省 causal 尾 wave 空转（头尾块工作量互补） | gridDimx 减半、每 CTA 顺序做两份；并发 CTA 减半可能降 occupancy | causal mask 下工作量随 n_block 单调；不改变每块数值 | `num_n_block` 奇数/`b*h` 很大/grid 不足 104 AP 时负优化；hdim96 要求 seqlen_k≥2048 且偶数块；xc1000 hdim128 仅 8192/8192 特例 | Grid |
| FA deterministic 模式（per-CTA dq_accum + grid-stride） | 去浮点 atomic 非确定；`gridDimx=ceil(AP/(b*h))` 对齐 AP | dq_accum 缓冲变大、grid-stride 降并行度；`dot_do_o` 仍用非确定版本 | 固定顺序累加确定，但依赖 gridDim.x（AP 数）与 b*h 整除 → 跨芯片不 bitwise 相同 | `b*h > AP` 时 gridDimx=1 每 CTA 串行所有 n_block（严重降速）；极小 b*h 时每 CTA 只 1 块 | Grid/CTA |
| MLA 矩阵吸收（V=K[:, :512]，sVt 与 sK 同址转置视图） | 省 V 的 GMEM→SMEM 流量与每 stage SMEM（64×32 省 32 KiB/stage）及一份页表 | PV 的 B 必须转置读：xc1000 `lds4x4_with_swizzle424`+`permute_4x4_b16`；xc1500 `LDSB64Trans4x16Atom`（仅 1500/1600） | V 前 512 列就是 K 的 nope 部分是精确恒等（无近似） | 非 MLA（V≠K 前缀）不可用；xc1500 若 LDS_TRANS 未启用需退回 permute/寄存器路径 | CTA/SMEM+线程 |
| MLA `Share_Q_K_smem`+`Is_Q_in_regs` | 省 Q 常驻 SMEM（xc1000 64×16 Q+K 若并存需 110,592 B >64 KiB；共享后 max(Q 分段,K)=65,536） | Q 常驻寄存器（xc1000 72 MTREG with 4×1 冗余；xc1500 36）；prologue 2–4 次 sync_threads + barrier_gvm<0> | 无 | Q 大（576）+寄存器紧或 K 很长时 prologue 同步摊薄；Share=false 会超 64 KiB | CTA/线程 |
| MLA xc1000 8-wave “QK 冗余 2× + PV 4×2 分列” | 省跨 warpgroup S/P 交换（无 sP、无 QK→PV barrier、无 sRowMax 交换）与 P smem 的 BSM/T_smem | QK MMA 与 Q 寄存器在两组重复（2× QK、2× Q 寄存器 72 MTREG） | 同一 S 由两组独立算出必须 bitwise 一致（同 MAc 顺序）；源码依赖该确定性 | QK 占比高（长 KV、小 PV）时冗余 MMA 成本显著；SMEM 紧的 64 KiB 芯片才适合 | wave/CTA |
| MLA xc1500 `TiledMmaS_16x16x32_4x2` + sP 4 KiB + LDS_TRANS | 省 QK 冗余（8 wave 各算不同 4×2 S 块）；LDS_TRANS 省 `permute_4x4` VALU | P 写 sP（4096 B）+ `sync_threads` 全 CTA barrier；P 的 sts 进 BSM（16 条目、隔周期） | 无；P 从 fp32 转 bf16 写 sP 与 xc1000 rP 寄存器路径精度同 | sP 写/同步成本超过 2× QK 冗余节省（小 KV 块或 VALU 满载）、或 LDS_TRANS 关闭则负优化 | CTA/wave |
| MLA `get_mla_metadata` 单 warp 贪心 scheduler + `fixed_overhead_num_blocks=5` | 省 CPU 端/多 kernel 切分开销（单 warp 32 线程生成 tile_scheduler_metadata 与 num_splits），num_sm_parts 含 h_k 与 q-token 维度 | payload 贪心把 batch 切到最多 num_sm_parts 段，split 端写 oaccum/lseaccum（行数 batch_size+num_sm_parts），combine 必启但 actual_num_splits==1 立即 return | payload=ceil_div(total_blocks,num_sm_parts)+5；split 合并结合律；非结合使 split>1 与 split=1 不 bitwise 相同 | batch 很小或 seqlens_k 很短时 fixed_overhead=5 相对块数太大；num_sm_parts 未计 b，大 batch 时一个 part 顺序多 batch | Grid（metadata 1 warp） |
| MLA `store_64x16` 半宽 Split 写回（xc1000 forced Split） | fp32 整宽 O 需 64·512·4=131,072 B 超 64 KiB；半宽 64·256·4=65,536 恰好放入 | epilogue 分两次（k=0..1,2..3），两次 sync_threads + 两次 gmem 写，比 xc1500 整宽慢 | Split 时 ElementO=ElementAccum(fp32) 保存未归一化 O_tilde，combine 用 `__expf(lse-lse_logsum)` 加权，保持 fp32 精度 | NoSplit 不需半宽（Element 2B 整宽 65,536）；head dim V 更大则半宽仍超 64 KiB | CTA（SMEM epilogue） |
| FI `SharedStorageQKVO` union + Q 先搬寄存器 | 省 SMEM：HD=128/CTA_TILE_Q=64 时 32,768 B 而非 49,152 B，使 2 CTA/AP 成为可能 | Q 必须在写 K/V 前完整 `load_q_smem_reg`，增 prologue 同步 | 无；Q 寄存器副本与 smem 布局/swizzle 必须一致 | 大 HEAD_DIM（256）K+V=65,536 已占 2 CTA 预算上限，union 省下的 Q/O 用不上，退 1 CTA/AP；MLA Q/O 也大 | CTA |
| FI `num_ctas_per_sm` 阈值 `max_smem_per_sm > 16*HEAD_DIM_QK*sizeof(DTypeQ)*16` | 把 64/128 KiB 平台统一到 2/1 CTA，使 xc1500 HD≤192 跑 2 CTA、xc1000 1 CTA | 阈值是启发式（注释 TODO），与真实 sizeof(SharedStorage) 未必一致 | 无 | HD=256 时严格 `>` 使条件 false 退 1 CTA（保守）；HD=64 阈值小、2 CTA 可行 | Grid/CTA |
| FI `max_num_mma_kv_reg`/`max_num_mma_kv_smem` + `IsInvalid()` 守卫 | 防寄存器/smem 溢出（NUM_MMA_KV 限制在 8/NUM_MMA_Q 或 2，并校验寄存器预算<256） | 小 CTA_TILE_Q（16）只能 NUM_MMA_KV=1；部分 HEAD_DIM_VO/RoPE 组合只能 2 | 无 | `DISPATCH_NUM_MMA_KV` 对 64 要求 max_mma_kv≥2 否则报错；高吞吐组合受限 | CTA/编译期 |
| FI LDGBSM（`load_128b_bsm_pred`）vs 寄存器 produce | xc1500 省寄存器并把每轮 sync_threads 从 2–4 次降到 2 次；xc1000 无 LDGBSM 走寄存器 | 依赖 GVM 队列计数（`arrive_gvmcnt`/`barrier_ex`），对齐/swizzle 偏移必须正确 | 无 | paged xcore1500 显式关 LDGBSM；xc1000 宏未定义不可用 | 线程/CTA |
| FI `compute_sfm_v<LDS_TRANS_ENABLE, USE_LDGBSM>` 三分支 | 省 V 转置存储/permute：`load_64b_trans` 在 LDS 侧转置 | LDS_TRANS 需特定 swizzle/layout（`V_THR_LAYOUT`）与 xc1500/1600；`!LDGBSM` 偏移推进不同 | 可逆置换/转置 | xc1000 无 LDS_TRANS；`!LDGBSM` 时（paged xc1500）偏移计算不同，布局不匹配会错 | 线程/CTA |
| FI decode `kv_offset_smem` 预计算 + `cp_async_bsm_wait<half stages>` | 把页表 divmod/indirect 从主循环移到每 stage 预计算；等待计数减半保留另一半 in-flight | `kv_offset_smem` 占 `tile*num_threads*sizeof(ptr)` 或 `2*bdy*bdz*float` 较大者；每迭代刷新 offset | 无；`uint_fastdiv` 除法精确 | 短 KV（stage 少）时预计算/刷新占比高；GROUP_SIZE 大时 tile_size_per_bdx 变小 | 线程/CTA |
| FI MLA `QK_SHARD` + `kpe_p_smem` 复用为 P allgather | 每 warpgroup 只算 NUM_MMA_KV/2 个 KV 分片，S 无需跨组求和；P 复用已用完的 KPE 缓冲 | `compute_p` 内一次 sync_threads 做 allgather；`m_wg/d_wg` 需跨 warpgroup 交换 | max/sum 跨组归约满足结合律；`d_wg[0]+d_wg[1]` 顺序固定 | `CTA_TILE_Q==32` 时 LDS_TRANS 不支持（static_assert）；`CTA_TILE_KV/16<=warpgroup 数` 时 QK_SHARD 必须 false | CTA/warpgroup |
| FI MLA `MLAPlan` 的量化 `f(x)` + `kv_len_limit` + MinHeap | `f(x)` 把每 cluster 平均 KV 长度量化到 32/64/128/192/256 档，只有 remaining_len>kv_len_limit 才 split；证明保证 merge_cta_counter≤num_sm | host 端 O(batch×tiles) 规划 + 向量拷贝/H2D；partial O/LSE 写回（2*num_clusters*cluster_tile_q） | `cost_function` 是启发式；split 合并依赖结合律；`f(x)` 的 ceil 量化保证 `kv_len_limit*num_clusters >= total_kv_lens` | batch 小、avg<=64 时 cluster_size=1；total_kv_lens 很小时 kv_len_limit=32 偏大导致少 split | Grid（host planner） |
| FI MLA 128 vs 64 KiB `DISPATCH_SMEM_CONFIG` + `<1,64>` 特化 | 64 KiB 平台用特化把 q_pe 与 KV 求和（46,080 B）并让 q_nope/o_smem 各 65,536；128 KiB 平台 2 stage 隐藏 HBM | 64 KiB 失去 K/V 双缓冲（NUM_STAGES=1），每轮 load_kv_w 覆盖后再计算 | 无 | smem 非 64/128 KiB 直接 `cudaErrorNotSupported`；CTA_TILE_Q=32 + LDS_TRANS 被 static_assert 禁 | CTA/SMEM |
| FI MLA persistent cooperative kernel + `grid.sync()` + `DevicePersistentMergeStates` | 省多次 kernel launch 与 host merge 调度；split partial O/LSE 同一 grid 合并 | cooperative 受 `gridDim<=num_blocks_per_sm*num_sm` 限制；`grid.sync` 需全部 CTA 同时到达；`num_clusters=num_sm/cluster_size` | merge 用 LSE 结合律（LSE 归并 + 加权 O 求和） | `num_sm<cluster_size` 时 num_clusters=0 未防；非 cooperative 启动 grid.sync 会失败 | Grid/多 CTA |
| FI MLA `prefetch_kv_indices_64b` 的 `uint_fastdiv.divmod` + `load_32b_pred` | 把页表查表从主循环移出并异步预取，一次算出 ckv/kpe int64 offset | 每 mma_kv 一份 int64 offset 数组（STREG 压力）；Q=32/64 步长不同 | `uint_fastdiv` 是精确快速除法 | page_size=1 时 kv_page_offset 恒 0；大 page_size 时 divmod VALU 占比高；Is_even_MN=false 需 row_mask | 线程/wave |

## 纠偏与未使用性质

- **`Has_cp_async=false` 且 cute cp.async 编译关闭**：`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:22`、`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:21`；`CUTE_ARCH_CP_ASYNC_SM80_ENABLED` 用 `&& 0` 关闭（`flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:39-45`、`mcFlashMLA/csrc/mctlass/include/cute/arch/copy_sm80.hpp:37-43`、`McFlashInfer/3rdparty/mcTlass/include/cute/arch/copy_sm80.hpp:39-40`），`cp_async_fence/wait` 为空操作；`MACA_CP_ASYNC_CACHEGLOBAL` 调 `_vmov_cp_async`（`flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:132-156`）。**McFlashInfer vendored 树也处于同一关闭状态**。
- **无 Seesaw / `O_L` / `O_R`**：三仓全仓 grep 无该符号；`double-buffering.md` 中 Seesaw 拆分在本地 pin 的 Attention 实现中不存在，效果由 xcore1500 bwd 的 sQ/sdO ping-pong（`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_k64_xcore1500.h:398-419,598`）和波次交错近似实现。
- **无 L2 8 MiB 感知 block swizzle/rasterization**：Attention grid 只做维度置换（`block_type 0..5`，`flashattn/csrc/flash_attn/flash_run/flash_performance_mode.cpp:18-26,40-101,103-214`）、split-KV 与 rowblock；mcTlass 的 `ThreadblockSwizzle` 仅用于 conv，不被 attention 调用。长序列 L2 局部性只来自逆序 n_block 遍历与 split 顺序，不能从源码推导 L2 tiling 公式。
- **无软件多项式 exp2**：所有仓库在 packed FMA 后直接调 `__builtin_exp2f` 或 `__expf`（`flashattn/csrc/flash_attn/flash_kernel/feature/softmax.h:103-105`；`mcFlashMLA/csrc/flash_kernel/feature/softmax.h` 同构；`McFlashInfer/include/flashinfer/math.cuh:44-63`）。
- **`Rowblock_Parallel_Num` 恒为 1**：dense/split dispatch 全部硬编码 `launch_params.rowblock_parallel = 0`（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:338` 起各特化；split `:82`），grid 公式的 `(num_m_block+1)/2` 分支永不触发（`flashattn/csrc/flash_attn/flash_run/flash_performance_mode.cpp:40-101`）。
- **bwd 死代码**：`FlashBwdKernels` 枚举与 `flash_bwd_kernel_select_hdim128/96` 定义后未调用（`flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_dispatch_template.h:51-78`）；`flash_bwd_work_balance` 定义未调用（`flashattn/csrc/flash_attn/flash_run/flash_launch_parameter.cpp:3-8`），真正启用 balance 的是 `flash_bwd96_work_balance`（`:10-17`）与 xc1000 8192/8192 d=128 特例（`:39-41`）。
- **barrier id 跨仓差异**：FA `sync_threads<N=2>` 默认 `barrier_ex(2)`、`barrier_gvm<M,N=2>`（`flashattn/csrc/flash_attn/utils/utils.h:556-572`），部分 xcore1500 内核显式 `barrier_ex(4)`（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k32_xcore1500.h:333,378-390`）；FI `sync_threads()` 默认 `arrive_bsmcnt(0)+barrier_ex(4)`、`cp_async_bsm_wait<N>`=`arrive_gvmcnt(N)+barrier_ex(4)`（`McFlashInfer/include/flashinfer/utils.cuh:405-421`）。
- **hdim/arch 不支持矩阵**：xcore1500 不支持 hdim512 dense/split（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:291-297,539-546`）；xcore1500 dense hdim256 只有 `128×64×4,QinR=F,Share=F`（`:520-523`）；xcore1000 dense hdim256 无 dropout `64×32×4` / 有 dropout `64×64×4`（`:507-512`）。

## 源码证据（固定 HEAD）

### 固定提交与快照

| 仓库 | 40-char HEAD | 分支 | 快照 |
|---|---|---|---|
| `flashattn` | `8f279843ce18cb5c1c9e695267e28060d0b6273c` | `2.25.2` | `maca-deepdive-flashattn-8f279843` |
| `mcFlashMLA` | `82c9f1bbda344cef2d17c67e3f4de14b235e4959` | `mcFlashMLA` | `maca-deepdive-mcflashmla-82c9f1bb` |
| `McFlashInfer` | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `master` | `maca-deepdive-mcflashinfer-4d23f89f` |

### 关键行段索引

- **flashattn traits/layout/softmax**：`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:22,82,88,90-100,104-112,141-200,221-298,603-653,697-717,1093-1103`；`flashattn/csrc/flash_attn/flash_kernel/feature/softmax.h:77-141,176-267,269-382,384-480,482-566`；`flashattn/csrc/flash_attn/utils/utils.h:240-314,332-393,551-572,830-936,1016-1100,1490-1561,1606-1739,1825-1854,1880-1966,2058-2135,2199-2382,2388-2531,2796-2809,2883-2890`；`flashattn/csrc/flash_attn/utils/block_info.h:12-48`；`flashattn/csrc/flash_attn/flash_kernel/feature/mask.h:12-100`。
- **flashattn fwd**：`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:74-311,332-546`（具体 `194-203,264-308,350-359,414-436,464-485,497-526,528-546`）；`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:19,28-32`；`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h:36,57-75,84-108`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel.h:606-686`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_hdim128_blockM64.h:47-50,107-129,136,188,254,336-363,421-428,514-519`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h:42-605,833-850,914-985,1527,1572-1668`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k32.h:241-398`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64_tail_32.h:267-436`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k256.h:131-138,269,323,377,448,503`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_split_kernel.h:696-776`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_split_kernel_k64.h:1021,1032,1060,1102,1118,1180-1247`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:136-236,240-260,298-437`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k32_xcore1500.h:310-393,432-555`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_split_kernel_k32_xcore1500.h:113-166,326-329,392-493`。
- **flashattn split/combine**：`flashattn/csrc/flash_attn/flash_api/flash_splitkv.cpp:27-183`；`flashattn/csrc/flash_attn/flash_run/run_mha_fwd.cpp:7-15`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/flash_fwd_split_combine_kernel.h:25-232`；`flashattn/csrc/flash_attn/flash_run/flash_performance_mode.cpp:1-214`。
- **flashattn bwd**：`flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_dispatch_template.h:6-80,97-280`；`flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_launch_template.h:44-75,105-125`；`flashattn/csrc/flash_attn/flash_run/flash_launch_parameter.cpp:3-94`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel.h:736-846`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_hdim128_32x64.h:106-129,355-591`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel.h:35-130`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_hdim128_32x64_4waves_xcore1500.h:334-597`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_k64_xcore1500.h:343-640`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/flash_bwd_preprocess_kernel.h:24-59`；`flashattn/csrc/flash_attn/flash_kernel/feature/mask.h:12-100`。
- **flashattn cute**：`flashattn/csrc/mctlass/include/cute/arch/copy_sm80.hpp:39-52,132-213`；`flashattn/csrc/mctlass/include/cute/arch/mma_sm80.hpp:147-259`；`flashattn/csrc/mctlass/include/cute/swizzle.hpp:506-527`；`flashattn/setup.py:135-210`。
- **mcFlashMLA**：`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:21-42,46-113,115-242`；`mcFlashMLA/csrc/flash_dispatch/flash_fwd_dispatch_template.h:40-151`；`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:25-75`；`mcFlashMLA/csrc/flash_kernel/flash_dense_mla_decode_kernel.h:18-87`；`mcFlashMLA/csrc/flash_api/flash_api.cpp:28-95,105-115,244,263-268,388-416`；`mcFlashMLA/csrc/instantiations/flash_fwd_mla_metadata.cu:7-96`；`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:22-208,211-441`；`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_32x16_4waves_xcore1000.h:212-460`；`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_16x16_4waves_stage1_xcore1000.h:224,394-466`；`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:21-110,112-336`；`mcFlashMLA/csrc/flash_kernel/feature/softmax.h:162-239,241-331,333-362,364-435,437-506`；`mcFlashMLA/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h:40-205`；`mcFlashMLA/csrc/utils/utils.h:112-196,261-278,352-492,519-857`；`mcFlashMLA/csrc/mctlass/include/cute/arch/copy_sm80.hpp:37-43,183-197`；`mcFlashMLA/setup.py:31,111,147-162,272-278,339-378`。
- **McFlashInfer**：`McFlashInfer/include/flashinfer/attention/prefill.cuh:50-420,423-652`；`McFlashInfer/include/flashinfer/attention/prefill_utils.cuh:34-140,250-800,836-1000,1076-1154,1369,1506-1688,1869-1948,2015-2069`；`McFlashInfer/include/flashinfer/attention/prefill_kernels_xcore1000.cuh:45-393,466-1092`；`McFlashInfer/include/flashinfer/attention/prefill_kernels_xcore1500.cuh:41-245,340-596`；`McFlashInfer/include/flashinfer/attention/decode.cuh:66-160,398-599,606-616,789-1073`；`McFlashInfer/include/flashinfer/attention/cascade.cuh:600-619`；`McFlashInfer/include/flashinfer/attention/mla.cuh:29-109`；`McFlashInfer/include/flashinfer/attention/mla_utils_base.cuh:12-116,123-574,576-644`；`McFlashInfer/include/flashinfer/attention/mla_utils_64b.cuh:18-113`；`McFlashInfer/include/flashinfer/attention/mla_utils_128b.cuh:19-345,347-432,434-604`；`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1000.cuh:14-283,286-501`；`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:14-336,340-600`；`McFlashInfer/include/flashinfer/attention/scheduler.cuh:69-125,160-205,490-591,985-1061,1077-1385`；`McFlashInfer/include/flashinfer/page.cuh:38-210,413-646`；`McFlashInfer/include/flashinfer/permuted_smem.cuh:32-35,58-281`；`McFlashInfer/include/flashinfer/cp_async.cuh:43-263`；`McFlashInfer/include/flashinfer/mma.cuh:34-38,300-478,523-601`；`McFlashInfer/include/flashinfer/math.cuh:30-63,140-152`；`McFlashInfer/include/flashinfer/utils.cuh:82-146,322-421,474-502`；`McFlashInfer/csrc/batch_mla_run.cu:25-125`；`McFlashInfer/3rdparty/mcTlass/include/cute/arch/copy_sm80.hpp:39-40,47-144`。

## 未决问题与验证边界

- **寄存器/occupancy 未实测**：本卡 MTREG/STREG 均为 fragment 下界或静态估算（三仓无寄存器报告）；8-wave 的真正约束是 STREG≤100（地址/循环变量），需 `ptxas -v`/`mcobjdump` 或上机确认。
- **启发式偏差**：`get_tile_size`（`flash_splitkv.cpp:90-119`）按 seqlen_q<=16/<=32 返回 16×16/32×32 仅用于 xcore1500 split dispatch hdim128 分支（`flash_fwd_dispatch_template.h:194-203`）；xcore1000 split dispatch 固定 64×64×4，xc1000 的 num_splits 估算在 seqlen_q<=32 时 block_m 与实际 tile 不一致；hdim256 默认 block_nums_per_AP=2 未按 128 KiB SMEM 修正（源码未按 hdim256 修正）。
- **xcore1000/xcore1500 硬件边界**：xcore1000 值为 C500 runtime-verified 或基线卡 source-reported；xcore1500 的 128 KiB 上限来自 FlashMLA/flashattn launch 与 cute 门控，无器件查询；C600-U/C600 上运行行为（LDS_TRANS、fast bf16 cvt、V_THR_LAYOUT 1500||1600）未验证。
- **数值边界**：`__builtin_exp2f`/`__expf` 非 IEEE 正确舍入；split-KV 与 dense、不同 num_splits、不同 combine 顺序不保证 bitwise 一致；deterministic bwd 虽去 atomic，但结果仍依赖 AP 数与 `b*h` 整除关系；FI MLA 的 QK_SHARD `m_wg`/`d_wg` 归约与 `MergeStates`/`DevicePersistentMergeStates` 顺序由 cluster/work 划分固定但依赖 num_sm/cluster_size。
- **关联卡**：[flash-attention](../operators/flash-attention.md)、[flashmla](../operators/flashmla.md)、[paged-attention](../operators/paged-attention.md)、[async-copy-maca](async-copy-maca.md)、[double-buffering](double-buffering.md)、[swizzling](swizzling.md)、[maca-gather-scatter-paged-kv-moe-ep-overlap](maca-gather-scatter-paged-kv-moe-ep-overlap.md)、[maca-reduce-norm-softmax-topk-collectives](maca-reduce-norm-softmax-topk-collectives.md)。
