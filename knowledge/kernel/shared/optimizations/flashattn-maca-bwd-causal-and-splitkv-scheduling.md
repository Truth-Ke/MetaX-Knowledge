---
type: Optimization
title: 'flashattn MACA 反向与 Split-KV 调度：dQ/dK/dV 分派、因果首尾配对与 Combine'
description: 'flashattn@8f279843 固定源码的反向传播与 Split-KV 深挖：hdim 32–512 的 xcore1000/xcore1500 分派矩阵（32×64×4 单缓冲 32 KiB vs 双缓冲 40 KiB、192/256 变体）、gridtype 0/2/5 维度置换、causal 首尾 KV 块配对与 96/8192 特例、deterministic 下按 blockIdx.x 分槽 dQ_accum + convert_dQ 定序汇总（仍保留 atomicAdd）、死代码 FlashBwdKernels/select_hdim/flash_bwd_work_balance 纠偏；Split-KV 的 0.8/0.85 效率启发式、AP_nums×block_nums_per_AP 槽位、hdim256 paged SMEM 特例与 sLSE/Allreduce/pk_fma 归约；status draft，无上机实测。'
tags:
- task.optimization
- task.design
- task.validation
- topic.attention
- topic.performance
- topic.memory
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: fa-bwd-dispatch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_bwd_dispatch_template.h#L51-L297
  locator: csrc/flash_attn/flash_dispatch/flash_bwd_dispatch_template.h
  role: implementation
- key: fa-bwd-launch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_bwd_launch_template.h#L21-L135
  locator: csrc/flash_attn/flash_dispatch/flash_bwd_launch_template.h
  role: implementation
- key: fa-bwd-launch-param
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_run/flash_launch_parameter.cpp#L3-L80
  locator: csrc/flash_attn/flash_run/flash_launch_parameter.cpp
  role: implementation
- key: fa-bwd-traits
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h#L505-L717
  locator: csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h
  role: header
- key: fa-bwd-xc1000
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_hdim128_32x64.h#L43-L716
  locator: csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_hdim128_32x64.h
  role: implementation
- key: fa-bwd-xc1500
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_hdim128_32x64_4waves_xcore1500.h#L17-L676
  locator: csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_hdim128_32x64_4waves_xcore1500.h
  role: implementation
- key: fa-bwd-xc1500-k64
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_k64_xcore1500.h#L33-L696
  locator: csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_k64_xcore1500.h
  role: implementation
- key: fa-bwd-hub-xc1000
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel.h#L735-L853
  locator: csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel.h
  role: implementation
- key: fa-bwd-hub-xc1500
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel.h#L35-L139
  locator: csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel.h
  role: implementation
- key: fa-bwd-preprocess
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/bwd_kernel/flash_bwd_preprocess_kernel.h#L58-L268
  locator: csrc/flash_attn/flash_kernel/bwd_kernel/flash_bwd_preprocess_kernel.h
  role: implementation
- key: fa-bwd-api
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_api/flash_api_bwd.cpp#L150-L205
  locator: csrc/flash_attn/flash_api/flash_api_bwd.cpp
  role: implementation
- key: fa-grid-dim
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_run/flash_performance_mode.cpp#L3-L214
  locator: csrc/flash_attn/flash_run/flash_performance_mode.cpp
  role: implementation
- key: fa-grid-header
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_run/flash_performance_mode.h#L6-L19
  locator: csrc/flash_attn/flash_run/flash_performance_mode.h
  role: header
- key: fa-bwd-global
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_global/flash_bwd_global.h#L8-L20
  locator: csrc/flash_attn/flash_global/flash_bwd_global.h
  role: header
- key: fa-run-fwd
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_run/run_mha_fwd.cpp#L7-L17
  locator: csrc/flash_attn/flash_run/run_mha_fwd.cpp
  role: implementation
- key: fa-fwd-api
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_api/flash_api_fwd.cpp#L225-L248
  locator: csrc/flash_attn/flash_api/flash_api_fwd.cpp
  role: implementation
- key: fa-split-heuristic
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_api/flash_splitkv.cpp#L21-L183
  locator: csrc/flash_attn/flash_api/flash_splitkv.cpp
  role: implementation
- key: fa-split-dispatch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h#L73-L310
  locator: csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h
  role: implementation
- key: fa-split-launch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h#L18-L114
  locator: csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h
  role: implementation
- key: fa-combine
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/flash_fwd_split_combine_kernel.h#L25-L232
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/flash_fwd_split_combine_kernel.h
  role: implementation
aliases:
- flashattn backward MACA
- flashattn bwd xcore1000 xcore1500
- flash_bwd_work_balance
- flash_bwd96_work_balance
- dQ_accum deterministic split
- split-KV num_splits heuristic
- flash_fwd_split_combine_kernel
- 首尾KV块配对
- 反向确定性dQ汇总
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: bwd-dispatch-matrix
  kind: code
  section: 反向分派矩阵与 xcore1000/xcore1500 差异
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-bwd-dispatch
  - fa-bwd-traits
  - fa-bwd-launch-param
  - fa-bwd-hub-xc1000
  - fa-bwd-hub-xc1500
  locator: flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_dispatch_template.h:97-297
  note: 'hdim32 32×128×4、hdim64 64×64×4、hdim96 32×64×4、hdim128 xc1000 32×64×4（No_double_buffer=true，32 KiB）vs xc1500 32×64×4（No_double_buffer=false，40 KiB）、hdim160/256 32×32×2/8/4、hdim192 v128 32×64×8/4 与 v192 32×32×4/64×64×8；hdim512 两架构均只打印错误返回；xcore1000 gridtype 对 hdim128/64 置 2、32 置 5，xcore1500 仅 hdim64 置 2、hdim128 落入 0；FlashBwdKernels/flash_bwd_kernel_select_hdim* 定义后无调用点。'
- id: causal-balance-deterministic
  kind: code
  section: 因果负载均衡与确定性 dQ 汇总
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-bwd-launch
  - fa-bwd-launch-param
  - fa-bwd-hub-xc1000
  - fa-bwd-hub-xc1500
  - fa-bwd-api
  - fa-bwd-preprocess
  locator: flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_launch_template.h:41-126
  note: 'is_balance 时 gridDimx=num_n_block/2（仅 num_n_block 偶数生效），每 CTA 再算 n_block_max-n_block-1；flash_bwd96_work_balance 条件为 causal && !deterministic && headdim96 && seqlen_k>=2048 && 偶数块，xc1000 另有 8192/8192/d128 特例；flash_bwd_work_balance 未被调用。deterministic 下 gridDimx=ceil(AP/(b*h))、每 CTA 以 n_block+=gridDimx 循环、dQ_accum 为 zeros[nsplits,...] 且按 blockIdx.x*dq_accum_split_stride 分槽 atomicAdd，convert_dQ 固定 s=0..nsplits-1 求和；非 deterministic 由 dot_do_o 清零后单缓冲 atomicAdd，convert_dQ nsplits=1。'
- id: bwd-main-loop-pingpong
  kind: code
  section: 主循环与同步：寄存器路径 vs bsm ping-pong
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-bwd-xc1000
  - fa-bwd-xc1500
  - fa-bwd-xc1500-k64
  - fa-bwd-traits
  locator: flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_hdim128_32x64_4waves_xcore1500.h:389-600
  note: 'xc1000 32×64 hdim128 用 copy_multirow_b64→permute_4x4_b16 把 K/V 经寄存器写单 stage smem（sK/sdS 复用 sQ 区、sV/sdSt 复用 sdO 区），cp_async_wait<atomic_add_cnt>+sync_threads、shuffle_4x4、pointwise_mult；xc1500 用 copy_b128_bsm_async + barrier_gvm<0/atomic_add_cnt,4> + sync_threads<4>，sQ/sdO 以 ping_pong 在 ±size(sQ) 间切换双缓冲，QK/PV 走 gemm_prefetch_lds<...,2>（尾部 3）；xc1500 k64（hdim192/256）同一 ping_pong 结构。所有实时 hub 调用都传 Is_first=false, Is_last=false, Seq_parallel=true，因此 dQ 均经 atomicAdd 写入 dQ_accum。'
- id: splitkv-heuristic
  kind: code
  section: Split-KV 启发式与 tile 选择
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-run-fwd
  - fa-fwd-api
  - fa-split-heuristic
  - fa-split-dispatch
  locator: flashattn/csrc/flash_attn/flash_api/flash_splitkv.cpp:27-183
  note: 'run_mha_fwd 在 num_splits<=1 && !force_split_kernel 走 dense；api 对 d=80 两形状强制 split、d=160 seqlen_q64/seqlen_k77 置 num_splits=1，attn_mask 或 head_size!=head_size_v 时 num_splits=1；heuristic 0.8*num_SMs 早退、max_splits=min(128,num_SMs,num_n_blocks)、eligibility 用 ceildiv 去重、取效率>=0.85*max_eff 的最小 splits；num_SMs 实为 AP_nums*block_nums_per_AP（默认 2，hdim128 q<=16/32 用 8/4，hdim64 q<=16/其它用 16/4）；dropout>0 不分配 accum。'
- id: split-smem-combine
  kind: code
  section: Split-KV SMEM 与 Combine 归约
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-split-launch
  - fa-combine
  - fa-split-dispatch
  locator: flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h:24-114
  note: 'Split smem_size = Share ? max((Split?2:1)*Q, KV) : Q+KV；hdim256 且 page_block_size!=1 && (page_block_size/4)%2==0 时改为 max(Q,KV)（shipped 64×64×4 下 2Q=65536=KV，算术冗余）；combine kBlockM_min 按 hdimv%256/128/64 取 4/8/16/32，num_splits<=2..128 映射 Log_max_splits=1..7，256 线程；归一化用 sLSE[kMaxSplits][kBlockM+1]、Allreduce 求 lse_max/lse_sum、__expf/__logf，O 以 Float2+__builtin_mxc_pk_fma_f32 累加后 stg_b64_predicator 写回。'
- id: tricks-and-pitfalls
  kind: code
  section: 技巧与陷阱（Trick 五问）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-bwd-launch-param
  - fa-bwd-xc1500
  - fa-split-heuristic
  - fa-combine
  locator: flashattn/csrc/flash_attn/flash_run/flash_launch_parameter.cpp:30-80
  note: 'gridtype 维度置换（0..5）只改变 blockIdx 映射以适配调度/L2 局部性，不改变计算；deterministic 模式只是把 atomic 写入分散到 nsplits 槽并按固定顺序求和，仍非无原子实现；split 与 dense 不保证逐位一致；compute_params_numsplits 的 get_tile_size 与实际 dispatch 存在 xc1000 64×64 与 hdmi256 block_nums_per_AP 偏差。'
gaps:
- 三仓未提供寄存器占用/occupancy 实测；本卡 SMEM 字节数为 trait 公式逐项核算，未上机验证。
- 192/256 的 xcore1500 k64 与 xcore1000 多 wave 变体未逐行核对其内部全部同步细节，仅覆盖分派参数、ping-pong 与 main-loop 关键行段。
- deterministic 模式与 AP 数、b*h 整除关系以及不同 num_splits 的数值一致性未做上机对拍。
---
# flashattn MACA 反向与 Split-KV 调度：dQ/dK/dV 分派、因果首尾配对与 Combine

## 核心结论与范围

本卡只深挖 `flashattn@8f279843ce18cb5c1c9e695267e28060d0b6273c` 的反向传播（bwd）与 Split-KV/Combine 两段。前向主干、online softmax 代数、`Swizzle<3,2,4>`/`Swizzle<2,4,2>` 布局与 `softmax_rescale_o` 的细节见主卡 [maca-attention-mla-pipelines-and-scheduling](maca-attention-mla-pipelines-and-scheduling.md)；基础硬件约束见 [c500](../../../metax/hardware/guides/c500.md)、[c500-vector-unit](../../../metax/hardware/guides/c500-vector-unit.md)、[cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)；算子契约见 [flash-attention](../operators/flash-attention.md)。

- **反向只有两套主路径**：xcore1000 用 `copy_multirow_b64` 把 K/V 经寄存器重排后写入单 stage smem（`No_double_buffer=true`），以 `cp_async_wait<atomic_add_cnt>` + `sync_threads` 串行化；xcore1500 用 `copy_b128_bsm_async` 直接 GMEM→SMEM、`barrier_gvm<0/atomic_add_cnt,4>` 计数等待，并对 sQ/sdO 做 `±size(sQ)` 的 ping-pong 双缓冲，配 `gemm_prefetch_lds` 预取 LDS。
- **反向 dQ 汇总始终经过 `atomicAdd`**：实时 dispatch 的 `compute_dq_dk_dv_seqk_parallel` 对全部 headdim 都传 `Is_first=false, Is_last=false, Seq_parallel=true`（`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel.h:800-844`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel.h:84-132`）。`deterministic` 并不去掉 atomic，而是把 `dq_accum` 扩成 `[nsplits, ...]`、按 `blockIdx.x * dq_accum_split_stride` 分槽，再由 `convert_dQ` 按 `s=0..nsplits-1` 固定顺序求和。
- **causal 负载均衡是首尾 KV 块配对**：`is_balance` 时 `gridDimx=num_n_block/2`，每个 CTA 依次计算 `n_block` 与 `n_block_max - n_block - 1` 两块（`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel.h:92-96`）。只有 `flash_bwd96_work_balance` 与 xcore1000 的 8192/8192/d128 特例启用；`flash_bwd_work_balance`、`FlashBwdKernels` 枚举与 `flash_bwd_kernel_select_hdim*` 是未调用死代码。
- **Split-KV 由显式阈值触发**：`run_mha_fwd` 在 `num_splits <= 1 && !force_split_kernel` 时走 dense（`flashattn/csrc/flash_attn/flash_run/run_mha_fwd.cpp:7-15`）；启发式以 `0.8*num_SMs` 早退、`0.85*max_efficiency` 取最小 splits、上限 128，且把 `AP_nums * block_nums_per_AP` 当作有效槽位数。

## 反向分派矩阵与 xcore1000/xcore1500 差异

`run_mha_bwd_dispatch<Headdim, Arch>` 在 `flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_dispatch_template.h:97-297` 以模板参数
`<kHeadDim, kBlockM, kBlockN, kNWarps, AtomLayoutMSdP, AtomLayoutNdKV, AtomLayoutMdQ, Is_V_in_regs, Is_K_in_regs, No_double_buffer, elem_type, kHeadDimV>` 实例化；所有分支的 `launch_params.performance_mode=false`，随后 `run_flash_bwd_template` 调用 `flash_bwd_compute_launch_parameter<Arch>`（`flashattn/csrc/flash_attn/flash_dispatch/flash_run_bwd_template_impl.h:26-37,58-69`）。

| hdim | xcore1000 模板（BM×BN×W；Atom M/KV/Q；V/K 在寄存器；No_db） | xcore1500 模板 | 源码行 |
|---|---|---|---|
| 32 | 32×128×4；(2,2,2)；T,T,T | 同左 | `flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_dispatch_template.h:98-116` |
| 64 | 64×64×4；(4,1,4)；T,T,T | 同左 | `:121-139` |
| 96 | 32×64×4；(2,2,2)；T,T,T | 同左 | `:144-162` |
| 128 | 32×64×4；(2,2,2)；T,F,T（`__USE_128_32x32` 时 32×32×2，T,T,T） | 32×64×4；(2,2,1)；T,T,F | `:167-194` |
| 160 | 32×32×2；(2,2,2)；T,T,T | 同左 | `:200-219` |
| 192, d_value_rounded=128 | 32×64×8；(2,2,2)；T,T,T；HeaddimV=128 | 32×64×4；(1,2,1)；T,T,F；HeaddimV=128 | `:224-257` |
| 192, 其他 | 32×32×4；(2,1,2)；T,T,T | 64×64×8；(2,4,2)；T,T,F | `:230-254` |
| 256 | 32×32×8；(2,2,2)；T,T,T | 32×32×4；(2,2,2)；T,T,F | `:263-282` |
| 512 | stderr 返回，不支持 | stderr 返回，不支持 | `:287-297` |

**gridtype 的跨架构差异**（`flashattn/csrc/flash_attn/flash_run/flash_launch_parameter.cpp:22-80`）：

- xcore1000：`deterministic` → `gridtype_=0`；否则 `headdim==128 || headdim==64` → `2`，`headdim==32` → `5`，其余（96/160/192/256）→ `0`。
- xcore1500：`headdim==64` → `2`，`headdim==32` → `5`，其余（包括 hdim128）→ `0`。
- 环境变量 `MHA_DEBUG_BWD_GTYPE` 可覆盖默认值（`:47-48,75-76`）。

`block_type` 的语义是 **grid 维度置换**，不是 L2 swizzle（`flashattn/csrc/flash_attn/flash_run/flash_performance_mode.cpp:18-35`）：

| type | dim.x | dim.y | dim.z | 反向 kernel 解包（`flashattn/csrc/flash_attn/flash_run/flash_performance_mode.h:6-13`） |
|---|---|---|---|---|
| 0 | n_block | h | b | bidx=x, bidh=y, bidb=z |
| 1 | n_block | b | h | bidx=x, bidh=z, bidb=y |
| 2 | h | n_block | b | bidx=y, bidh=x, bidb=z |
| 3 | b | n_block | h | bidx=y, bidh=z, bidb=x |
| 4 | b | h | n_block | bidx=z, bidh=y, bidb=x |
| 5 | h | b | n_block | bidx=z, bidh=x, bidb=y |

因此 hdim128 上 xcore1000 默认把 head 放在 `blockIdx.x`、n_block 放在 `blockIdx.y`，而 xcore1500 保持 `n_block=x, head=y`。`UNPACK_GRID` 只做坐标还原，不引入任何分块重排。

**死代码纠偏**：`enum class FlashBwdKernels` 与 `flash_bwd_kernel_select_hdim128/96`（`flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_dispatch_template.h:51-78`）只在该文件定义，全仓无调用点；`flash_bwd_work_balance`（`flashattn/csrc/flash_attn/flash_run/flash_launch_parameter.cpp:3-10`）除头文件声明外无调用。实时生效的是 `flash_bwd96_work_balance`（`:12-19`，被 `:30` 与 `:62` 调用）与 xcore1000 的 `seqlen_q==8192 && seqlen_k==8192 && d==128`（`:32-34`）。

## 因果负载均衡与确定性 dQ 汇总

### 首尾 KV 块配对

`run_flash_bwd_seqk_parallel`（`flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_launch_template.h:41-55`）计算：

```
num_m_block = ceil_div(seqlen_q, kBlockM)
grid_m = (num_m_block, h, b)
num_n_block = ceil_div(seqlen_k, kBlockN)
is_balance &= (num_n_block % 2 == 0)
gridDimx = is_balance ? num_n_block / 2 : num_n_block
if deterministic: gridDimx = ceil_div(AP, b * h)   // 覆盖上面
grid_n = flash_bwd_compute_grid_dim(gridDimx, h, b, launch_params.block_type)
```

kernel 内 `compute_dq_dk_dv_seqk_parallel` 在 `Is_balance` 分支里对同一 CTA 调用两次 1colblock 函数：先算 `n_block`，再算 `n_block_max - n_block - 1`（`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel.h:92-96,101-106,111-116,127-131`；xcore1000 对应 `flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel.h:800-835`）。这使 causal 下前半段（较少 mask）与后半段（全 mask 或半 mask）的 KV 块配对到同一 CTA，避免 `gridDimx` 减半后尾部块集中在少数 CTA。注意 `num_n_block` 为奇数时强制关闭 balance（`flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_launch_template.h:47-48`），因此最短/最长块无法配对时会退回每 CTA 单块。

### deterministic 路径

| 环节 | 非 deterministic | deterministic | 源码 |
|---|---|---|---|
| `dq_accum` 分配 | `empty({b, seqlen_q_rounded, h, d_rounded})` | `zeros({nsplits, b, seqlen_q_rounded, h, d_rounded})`，`nsplits=ceil_div(AP, b*h)` | `flashattn/csrc/flash_attn/flash_api/flash_api_bwd.cpp:150-157` |
| `dq_accum_split_stride` | 0 | `dq_accum.stride(0)` | `flashattn/csrc/flash_attn/flash_api/flash_api_bwd.cpp:197` |
| `dot_do_o` | `Clear_dQaccum=true`，预清零 | `Clear_dQaccum=false`（`zeros` 已清） | `flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_launch_template.h:57-61`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/flash_bwd_preprocess_kernel.h:135-147` |
| CTA 遍历 | `n_block = blockIdx.x` 单块 | `for (n_block = blockIdx.x; n_block < num_n_block; n_block += gridDim.x)` | `flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel.h:49-80`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel.h:751-787` |
| dQ 累加 | 单缓冲 `atomicAdd` | `atomicAdd` 到 `blockIdx.x * dq_accum_split_stride` 偏移的独立槽 | `flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_hdim128_32x64.h:65-69,587`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_hdim128_32x64_4waves_xcore1500.h:76-80,597` |
| 转换回写 | `convert_dQ(params, 1)` | `convert_dQ(params, gridDimx)`，按 `s=0..nsplits-1` 固定顺序累加 | `flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_launch_template.h:120-126`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/flash_bwd_preprocess_kernel.h:187-248` |

`convert_dQ` 的 `for (int s = 0; s < nsplits; ++s)` 把每槽累加器相加后再乘 `scale_softmax_rp_dropout`（`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/flash_bwd_preprocess_kernel.h:243-250`）。所以 deterministic 的可复现性来自 **固定槽位 + 固定求和顺序**；它没有消除 atomic 指令，也没有改变 `kBlockM/kBlockN` 的 tile 形状。`convert_dQ` 以 `grid_m=(num_m_block,h,b)` 启动，`m_block* kBlockM >= actual_seqlen_q` 直接 return。

**`Is_first`/`Is_last` 说明**：1colblock 函数体中仍保留 `if (Is_first) ...`、`if (!Is_last) __syncthreads()` 等分支（`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_hdim128_32x64.h:320,353,397,545,580,601,638,644`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_hdim128_32x64_4waves_xcore1500.h:334,630`），但实时 hub 调用全部传 `false, false, true`，这些分支在 shipped 路径成为编译期死分支；`Seq_parallel=true` 同时把 `GmemLayoutAtomdQaccum` 选为 `GmemTiledCopydQaccumAtomicAdd`（`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_hdim128_32x64.h:137-143`）。

## 主循环与同步：寄存器路径 vs bsm ping-pong

### xcore1000 32×64 hdim128（No_double_buffer=true）

smem 逻辑布局注释为 `|Q|Qt|dO|dOt|`（`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_hdim128_32x64.h:106-112`），但实际分区是：

- `sQ` 位于 `smem_` 基址；`sQt` 紧接 `sQ`；`sdO` 紧接 `sQt`；`sdOt` 紧接 `sdO`（`:108-115`）。每个 Q/dO 块 `32×128×2 = 8192 B`，四个合计 `32768 B`。
- `sK` 复用 `sQ` 基址，`sV` 为 `sK + size(sK)`（`:118-119`）；`sK` 单块 `64×128×2 = 16384 B`，`sV` 同尺寸，合计正好占满 `32768 B`。
- `sdS` 复用 `sQ` 基址，`sP` 为 `sdS + size(sdS)`（`:122-123`）；`sdSt` 复用 `sdO` 基址（`:127`）。`sP` 还与 `sdQ` 同址的注释见前向主卡；反向中 `sdQ` 并非独立分配，故 `P` 的写与 `dQ` 计算靠顺序满足。

主循环（`:391-591`）的同步顺序：

1. `cp_async_wait<atomic_add_cnt>()`，`atomic_add_cnt = size(tdQgdQaccum)`（`:391,397`）；随后 `SWIZZLE_STORE_QDO(tQsQt,tQrQ,tQsQ)` 与 `sync_threads()`（`:399-400`）。
2. `gemm<false,true>` 计算 `acc_s = Q·K^T`（`:407-408`），mask/alibi/softcap 后 `scale_apply_exp2<false>`（`:501-502`）。
3. `SWIZZLE_STORE_QDO(tdOsdOt, tdOrdO, tdOsdO)` + `sync_threads()`（`:517-518`），`shuffle_4x4(tPaP)` 后写 `tPsP`（`:519-521`）。
4. `gemm<false,true>` 计算 `acc_dp = dO·V^T`（`:526-529`），逐元素 `pointwise_mult<Is_dropout>(scores, dS, dP_sum)`（`:535-541`）。
5. 计算 `dQ`：`tdQgdQaccum` 前移 `-kBlockM*h*d_rounded`（`:544`），`Is_first||Seq_parallel` 时清零 `acc_dq`（`:545-547`），`CONVERT_TENSOR_TYPE` 后写 `sdS` 并 `shuffle_4x4`（`:551-555`），`sync_threads` 后复制到转置 `sdSt`（`:557-559`）；随后预取下一块 `dO` 与 `Q`（`:560-579`）。
6. `gemm` 计算 `acc_dv` 与 `acc_dq`（`:565-588`），对 `acc_dq` 逐元素 `atomicAdd`（`:587`）；`acc_dk` 在 `permute_4x4_b16` 后计算（`:590-592`）。

注意 `sK/sV` 与 `Q/dO` 的分区在时间上交错复用：进入循环前用 `copy_multirow_b64` 把 K/V 写进 `sK/sV`（`:325-333`），写之前需要等上一轮（或 prologue）对 `sQ/sQt` 的读取结束，这就是 `if ((!Is_first && !Seq_parallel) || params.deterministic) __syncthreads()`（`:320`）和 prologue 中连续 `sync_threads()`（`:361,367,370,373`）的来源。

### xcore1500 32×64 hdim128（No_double_buffer=false）

smem 分区（`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_hdim128_32x64_4waves_xcore1500.h:118-141`）：

- `sK` 位于基址，`SmemLayoutKV_swz242`，`64×128×2 = 16384 B`；`sV` 紧随其后，`SmemLayoutKV_swz333`，`16384 B`，合计 `32768 B`。
- `sQ` 复用 `sK` 基址，`SmemLayoutQdO_swz242`，双缓冲：`sdO` 起点为 `sQ + (Double_buffer?2:1)*size(sQ)`（`:132`），`sP` 起点为 `sdO + 2*size(sdO)`（`:137`），`sdS` 紧接 `sP`（`:141`）。
- `kSmemQdOSize = size(SmemLayoutQdO) * (No_double_buffer ? 2 : 4) * sizeof(Element)`（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:697`）：`4×32×128×2 = 32768 B`（2 Q + 2 dO）；`kSmemKVSize = 2×64×128×2 = 32768 B`（`:698`）；`kSmemdSSize = kSmemPSize = 32×64×2 = 4096 B`（`:699-700`）。`No_double_buffer=false` 时 `kSmemSize1colblock = max(kSmemKVSize, kSmemQdOSize + kSmemPSize + kSmemdSSize) = max(32768, 40960) = 40960 B`（`:715-717`），与 master 卡记录的 40 KiB 一致。

主循环（`:389-600`）的差异：

1. `const int sQdO_offset = ping_pong == 0 ? size(sQ) : -size(sQ);`（`:394`）；`barrier_gvm<atomic_add_cnt, 4>()` 等预取 Q/dO 与上一轮 atomic 均落盘（`:396`）。
2. 只在 `m_block > m_block_min` 时推进 `tQsQ/tdOsdO` 并 `copy_b128_bsm_async` 预取下一块 Q/dO（`:398-409`）。
3. QK 用 `gemm_prefetch_lds<false,true,2>`（`:417-420`）；`sQ/sdO` 指针按 `sQdO_offset` 在前后半区切换（`:576-586`），`ping_pong ^= 1`（`:587`）。
4. PV 用 `gemm_prefetch_lds<false,false,2>`（`:571-574`），`dK`/`dV` 用 `gemm_prefetch_lds<false,true,2/3>`（`:580-592`）；`sync_threads<4>()` 出现在 `:568,630,653`。
5. `atomicAdd` 在 `:597`；prologue 用 `barrier_gvm()`（`:355,362`）和 `sync_threads<4>()`（`:366`）。

xcore1500 hdim192/256 走 `compute_dq_dk_dv_1colblock_k64_xcore1500`，相同 ping-pong 结构见 `flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_k64_xcore1500.h:398-430,578-598,608`。

### 单轮时序示意（xcore1500 hdim128）

```
GVM   [Q(i)/dO(i) bsm 预取 ·······································································]
Slot2 |== MMA QK(i) ==| VALU mask/softmax/exp2 |== MMA PV(i) ==| == dK MMA == |== dV/dQ MMA ==|
SMEM  | sK/sV(prev)  →  sQ/sdO(ping) 写/读  →  sP/sdS 写/读  →  sQ/sdO(pong) 预取下一块  |
Sync  barrier_gvm<atomic_add_cnt,4>()  →  ...  →  sync_threads<4>()  →  ...  →  atomicAdd(dQ)
```

（Stage 顺序据 `:389-600` 整理；真实指令由编译器调度，`gemm_prefetch_lds` 只是发起 LDS 预取，不改变依赖顺序。）

## 硬件约束与 SMEM 方程

反向 traits 的通用公式（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:697-717`）：

```
kSmemQdOSize   = size(SmemLayoutQdO) * (No_double_buffer ? 2 : 4) * sizeof(Element)
kSmemKVSize    = size(SmemLayoutKV) * 2 * sizeof(Element)
kSmemdSSize    = kSmemPSize = size(SmemLayoutPdS) * sizeof(Element)
kSmemdQSize    = size(SmemLayoutdQ) * sizeof(Element)

# No_double_buffer=true
kSmemSize1colblock_origin =
    (kHeadDim == 128) ? kSmemKVSize
    : Is_K_in_regs ? (kSmemKVSize + kSmemdSSize + kSmemPSize)
                   : kSmemQdOSize + (!Is_V_in_regs ? kSmemKVSize + kSmemdSSize + kSmemPSize
                        : max(kSmemKVSize, kSmemKVSize/2 + kSmemdSSize + kSmemPSize))
kSmemSize1colblock_hdim96 = (kNWarps == 4) ? 32*1024 : 16*1024
kSmemSize1colblock = No_double_buffer
    ? ((kHeadDim == 96) ? kSmemSize1colblock_hdim96 : kSmemSize1colblock_origin)
    : max(kSmemKVSize, kSmemQdOSize + kSmemPSize + kSmemdSSize)
```

`run_flash_bwd_seqk_parallel` 对 `headDim ∈ {256,192,32}` 或 `headDim==64 && kBlockN==128` 使用 `Kernel_traits::VarHeadDim::kSmemSize1colblock`，其他用 `Kernel_traits::kSmemSize1colblock`（`flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_launch_template.h:68-72`）；`smem >= 48 KiB` 时设 `cudaFuncAttributeMaxDynamicSharedMemorySize`（`:105-108`）。代表配置逐项核算：

| 配置 | BN×W | No_db | kSmemQdOSize | kSmemKVSize | P+dS | 公式结果 | 说明 |
|---|---|---|---|---|---|---|---|
| xc1000 hdim128 32×64×4 | 64×4 | T | 16384（2×8192） | 32768 | 2×4096 | `origin` 取 `kSmemKVSize=32768` | 实测 32 KiB；Q/dO 区与 K/V、P/dS 交错复用 |
| xc1500 hdim128 32×64×4 | 64×4 | F | 32768（2Q+2dO） | 32768 | 8192 | `max(32768, 32768+4096+4096)=40960` | 40 KiB；ping-pong 额外占 8 KiB |
| xc1000 hdim192 v192 32×32×4 | 32×4 | T | 32×192×2×2=24576 | 2×32×192×2=24576 | 2×2048 | `Is_K_in_regs`：24576+2048+2048=28672 | 28 KiB |
| xc1500 hdim192 v192 64×64×8 | 64×8 | F | 64×192×4×2=98304 | 2×64×192×2=49152 | 2×8192 | `max(49152, 98304+8192+8192)=114688` | 112 KiB，逼近 128 KiB 上限 |
| xc1000 hdim256 32×32×8 | 32×8 | T | 32×256×2×2=32768 | 2×32×256×2=32768 | 2×2048 | `Is_K_in_regs`：32768+2048+2048=36864 | 36 KiB（8 wave） |
| xc1500 hdim256 32×32×4 | 32×4 | F | 32×256×4×2=65536 | 2×32×256×2=32768 | 2×2048 | `max(32768, 65536+2048+2048)=69632` | 68 KiB |

**寄存器/波形约束**：`StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`，8 wave 常驻需 `mtreg ≤ 256` 且 `streg ≤ 100`；xcore1500 hdim192 v192 的 8-wave 64×64×8 配置在 112 KiB smem 下每 AP 最多 1 个 CTA（131072/114688），因此实际驻留取决于编译器寄存器分配。源码未提供 `ptxas -v` 报告，本表不把 fragment 数量当作实测占用；Fragment 下界与 GVM/BSM/Slot 2 的完整推导见主卡 [maca-attention-mla-pipelines-and-scheduling](maca-attention-mla-pipelines-and-scheduling.md)。

## Split-KV 启发式与 tile 选择

### 触发条件

`run_mha_fwd`（`flashattn/csrc/flash_attn/flash_run/run_mha_fwd.cpp:7-15`）：

```cpp
if (params.num_splits <= 1 && !force_split_kernel) run_mha_fwd_dispatch<kHeadDimension,kArch>(...);
else mcFlashAttn::run_mha_fwd_splitkv_dispatch<kHeadDimension,kArch>(...);
```

API 侧（`flashattn/csrc/flash_attn/flash_api/flash_api_fwd.cpp:225-246`）：

- `params.d == 80 && seqlen_q == 131 && seqlen_k == 131 && b == 128 && p_dropout >= 1.f` → `force_split_kernel=true`；
- `params.d == 80 && seqlen_q == 1024 && seqlen_k == 77` → `force_split_kernel=true`；
- `params.d == 160 && seqlen_q == 64 && seqlen_k == 77` → `num_splits=1`；
- 若提供 `attn_mask` 或 `head_size != head_size_v` → `num_splits=1` 强制 dense；
- 默认 `num_splits=0`，交给 `compute_params_numsplits` 计算。

`num_splits_heuristic`（`flashattn/csrc/flash_attn/flash_api/flash_splitkv.cpp:27-64`）的精确逻辑：

```
if (batch_nheads_mblocks >= 0.8f * num_SMs) return 1;
max_splits = min({max_splits, num_SMs, num_n_blocks});
eligible(s) = (s == 1) || (ceil_div(num_n_blocks,s) != ceil_div(num_n_blocks,s-1));
for s in 1..max_splits:
    if eligible(s):
        n_waves = float(batch_nheads_mblocks) * s / num_SMs;
        eff = n_waves / ceil(n_waves);
        max_efficiency = max(max_efficiency, eff);
for s in 1..max_splits:
    if eligible(s) && efficiency[s-1] >= 0.85f * max_efficiency: return s;
return 1;
```

`compute_params_numsplits` 的槽位参数（`:121-165`）：`AP_nums = multiProcessorCount`；`block_nums_per_AP` 默认 2，`head_size_rounded==128` 时 `seqlen_q<=16` 用 8、`<=32` 用 4；`head_size_rounded==64` 时 `seqlen_q<=16` 用 16、其余用 4。调用为 `num_splits_heuristic(batch*h*num_m_blocks, AP_nums*block_nums_per_AP, num_n_blocks, 128)`（`:160-161`）。`num_splits > 128` 在分配时 `TORCH_CHECK`（`:85`）；`p_dropout > 0`（`p_dropout==1.f`）时不分配 accum（`:78,142`）。

`get_tile_size`（`:90-119`）是启发式的 `block_m/block_n` 估算：

| hdim_rounded | seqlen_q | block_m×block_n |
|---|---|---|
| 256 / 512 | 任意 | 64×32 |
| 128 | ≤16 | 16×16 |
| 128 | ≤32 | 32×32 |
| 128 | >32 | 64×64 |
| 64 | ≤16 | 16×16 |
| 64 | >16 | 64×64 |
| 其它 | 任意 | 64×64 |

**与实际 dispatch 的偏差**（需以 dispatch 为准）：xc1000 split 模板除 hdim512 用 `kBlockM=32,kBlockN=32,kNWarps=2` 外全部固定 `64×64×4`（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:93-101,177-185,210-218,238-249,266-277,294-305`）；xc1500 只有 hdim128 `seqlen_q <= 32` 用 `16×32×1`、否则 `128×64×4`（`:194-203`），hdim64/96/160 用 `64×64×4`，hdim192/256 用 `128×64×4`（`Is_Q_in_regs=false, Share=false`）。因此 `get_tile_size` 的 16×16/32×32 仅是 xc1500 split hdim128 的近似；x1000 若 seqlen_q<=32 时用 64×64 实际 tile 与启发式 block_m 不一致。`block_nums_per_AP` 对 hdim256 未按 128 KiB 单 CTA 修正，属于源码启发式偏差。

## Split-KV SMEM 与 Combine 归约

### Split kernel 的 SMEM

`run_flash_splitkv_fwd`（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h:24-75`）：

```cpp
const int num_m_block = ceil_div(params.seqlen_q, Kernel_traits::kBlockM);
dim3 grid = flash_fwd_splitkv_compute_grid_dim(num_m_block, params.num_splits, params.h, params.b, block_type);
size_t smem_size = Kernel_traits::Share_Q_K_smem
    ? std::max((Split ? 2 : 1) * Kernel_traits::kSmemQSize, Kernel_traits::kSmemKVSize)
    : Kernel_traits::kSmemQSize + Kernel_traits::kSmemKVSize;
if constexpr (Split && Kernel_traits::kHeadDim == 256) {
    if (params.page_block_size != 1 && (params.page_block_size / 4) % 2 == 0) {
        smem_size = Kernel_traits::Share_Q_K_smem
            ? std::max(Kernel_traits::kSmemQSize, Kernel_traits::kSmemKVSize)
            : Kernel_traits::kSmemQSize + Kernel_traits::kSmemKVSize;
    }
}
```

其中 `Split` 来自 `SPLIT_SWITCH(params.num_splits > 1, ...)`（`:38`），`smem_size >= 32 KiB` 时设动态 smem 属性（`:69-72`）。在 shipped xc1000 64×64×4 hdim128 配置下 `kSmemQSize = 64×128×2 = 16384`、`kSmemKVSize = 2×64×128×2 = 32768`，`Share_Q_K_smem=true` 时 `2Q = 32768 = KV`，hdim256 特例在 64×64 下同样满足 `2Q = 65536 = KV`（hdim256 的 Q=64×256×2=32768、KV=2×64×256×2=65536，`2Q=65536`），因此该特例在 shipped tile 下数值不变，是防御性条件而非当前配置的必需分支（与主卡结论一致）。

grid 维度由 `flash_fwd_splitkv_compute_grid_dim` 计算（`flashattn/csrc/flash_attn/flash_run/flash_performance_mode.cpp:169-214`）：`num_splits==1` 走 `flash_fwd_splitkv_compute_grid_dim_numsplits_one` 的 `(num_m_block,h,b)` 置换；`num_splits>1` 时 `block_type 0..5` 把 `num_splits`、`h*b`、`num_m_block` 分配到 x/y/z（例如 type 0 为 `(num_splits, h*b, num_m_block)`，type 2 为 `(h*b, num_splits, num_m_block)`）。split dispatch 入口统一设 `launch_params.block_type = 2`（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:84,100,113,128,141,156,169,184,196,201,217,230,245,258,273,286,301`），因此默认 `grid = (h*b, num_splits, num_m_block)`，节点映射由 `get_bidInfo<Split>`（`flashattn/csrc/flash_attn/utils/utils.h:91-144`）还原。

### Combine

`run_flash_splitkv_fwd` 在 `params.num_splits > 1` 时启动 `flash_fwd_splitkv_combine_kernel`（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h:84-113`）：

- `kBlockM_min`：`kHeadDimV % 256 == 0 ? 4 : (kHeadDimV % 128 == 0 ? 8 : (kHeadDimV % 64 == 0 ? 16 : 32))`（`:87`）。
- `COMBINE_BLOCKM_SWITCH(params.b, params.h, params.seqlen_q, kBlockM_min, kBlockM, ...)` 由 `b,h,seqlen_q` 选 `kBlockM`；grid 为 `(b*h*seqlen_q + kBlockM - 1)/kBlockM`，线程数固定 256（`:89-91`）。
- `num_splits` 分段映射 `Log_max_splits = 1..7`（`num_splits<=2,4,8,16,32,64,128`），`kMaxSplits = 1 << Log_max_splits`（`:94-108`）；`combine_attn_seqk_parallel` 内 `static_assert(kMaxSplits <= 128)` 与 `static_assert(kBlockM ∈ {4,8,16,32,64})`（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/flash_fwd_split_combine_kernel.h:35-36`）。

`combine_attn_seqk_parallel` 的归约步骤（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/flash_fwd_split_combine_kernel.h:25-232`）：

1. `__shared__ ElementAccum sLSE[kMaxSplits][kBlockM + 1]`（`:41`）；从 `softmax_lseaccum_ptr` 读 `[kMaxSplits, kBlockM]`，`row >= params.num_splits` 或 `col >= lse_size - bidx*kBlockM` 的位置填 `-INFINITY`（`:72-78`）；转置后每线程持 `kNLsePerThread` 个 LSE（`:80-99`）。
2. `lse_max = max(...)` 后 `Allreduce<kRowsPerLoadTranspose>` 求全块 max；全 `-INFINITY` 时改写 `lse_max=0.0f`（`:101-107`）。
3. `lse_sum = Σ __expf(lse_accum(l) - lse_max)`（`:108-111`），`lse_sum = Allreduce<...>(Sum)`（`:112`）；`lse_logsum = (lse_sum == 0.f || isnan) ? INFINITY : __logf(lse_sum) + lse_max`（`:115`）。`Has_sink` 分支把 `exp(sink)` 并入 `lse_logsum_sink` 后 `__logf`（`:116-137`）。
4. 把 `__expf(lse_accum(l) - lse_logsum)` 写回 `sLSE[row][col]`（`:148-154`）。
5. 逐 split 用 `copy_b128` 读 `Oaccum`（fp32，stride `lse_size*d_rounded`），对每个 `Float2` 调 `__builtin_mxc_pk_fma_f32(x_vec, lse_scale_vec, y_vec)` 累加（`:159-207`）。
6. `CONVERT_TENSOR_TYPE` 转输出元素类型，按 `(batch, head, row)` 拆索引，用 `__builtin_mxc_stg_b64_predicator` 写回 `O`（`:184-231`）。

**数值边界**：`__expf`/`__logf` 是硬件近似实现（源码未做多项式修正）；`lse_max` 先归约避免了 `exp` 溢出，但 `num_splits` 改变求和结合顺序与每次 `exp` 的参数，因此 split 结果与 dense、不同 `num_splits`、不同 `blockM` 的 combine 均不保证逐位一致。combine 只在 `params.num_splits > 1` 时启动；`num_splits==1` 的 dense 路径不经过该归约。

## 技巧与陷阱（Trick 五问）

| 技巧 | ① 收益 | ② 代价 | ③ 数学/精度 | ④ 何时变负 | ⑤ 作用层级 |
|---|---|---|---|---|---|
| `No_double_buffer` + `Is_Q_in_regs`（xcore1000 128 用 T,F,T） | 把 32×64 hdim128 bwd 压到 32 KiB（`kSmemSize1colblock_origin = kSmemKVSize`），Q/dO 不进额外 smem 或只留单份 | Q/dO 读 miss 直接打断主循环；`sK/sV` 与 `sdS/sP` 必须时序复用 `sQ/sdO`，依赖 `sync_threads` | 无数值变化 | hdim128 时 Q/dO 双缓冲可隐藏加载；强行 `No_db=true` 会把 HBM 延迟暴露在循环内（xcore1500 因此选 F） | CTA/kernel 模板参数 |
| xcore1500 `ping_pong` sQ/sdO + `barrier_gvm<atomic_add_cnt,4>` | 双份 Q/dO 使下一块预取与当前 MMA 重叠，`barrier_gvm` 只等 V 与上一轮 atomic，不等下一块 K | 额外 8 KiB smem（40 KiB vs 32 KiB），`atomic_add_cnt` 计算必须与 `size(tdQgdQaccum)` 一致 | 无 | `m_block == m_block_min` 最后一轮不能预取，ping-pong 切换的收益下降；`atomic_add_cnt` 过大时 barrier 近似全等 | CTA/wave |
| `is_balance` 首尾配对 | causal 下让短/长 KV 块落在同一 CTA，gridDimx 减半后仍平衡 | `num_n_block` 奇数时完全失效；每 CTA 需重算 `m_block_min` 与二次循环开销 | 无；两次 `atomicAdd` 的槽位仍不同或同槽，求和顺序变化会影响末位（与 deterministic 相同） | 非 causal 或 deterministic 下自动关闭 | CTA/grid |
| deterministic 分槽 `dQ_accum` | 去掉 `atomicAdd` 的跨块竞争（同一槽仍块内 atomic）并获得固定 `convert_dQ` 求和顺序 | `dq_accum` 从 1 份变 `nsplits` 份，显存和清零成本按 `ceil_div(AP,b*h)` 放大；`gridDimx` 可能小于 `num_n_block` 导致每 CTA 循环多块 | 不改变浮点运算序列，只改变求和顺序；不同 AP 数的 `nsplits` 会改变结果 | 小 `b*h`（如 decode）时 `nsplits` 很大，显存放大；大 `b*h` 时 `nsplits=1`，仍单缓冲 atomic | kernel/grid |
| `num_splits_heuristic` 0.8/0.85 规则 | 以 wave 效率为代理，避免在已有足够并行时引入额外 HBM 读写 | `num_SMs` 被放大为 `AP*bpA`（bpA 实测经验值），`get_tile_size` 与实际 tile 不一致会产生偏差 | 不改单 split 语义，但改变累加顺序 | 长 seqlen_k 但 batch*head 已接近 0.8*槽位：直接 1 split；hdim256 的 bpA=2 与 128 KiB 单 CTA 不匹配 | host heuristic |
| Combine `sLSE[kMaxSplits][kBlockM+1]` + `pk_fma_f32` | `+1` 降 bank conflict；`pk_fma_f32` 一条指令做 2 路 FP32 乘加；`Allreduce` 用 wave 内 reduce 代替额外 smem | `sLSE` 大小随 `kMaxSplits` 增长（最大 128×65×4≈33 KB）；`Float2` 打包要求偶数元素与对齐 | `__expf`/`__logf` 近似；FMA 融合改变舍入；不同 split 顺序不 bitwise | `kBlockM=4` 时 `kMaxSplits=128`，smem 约 2 KB 但每 block 行数少；`num_splits` 大时 Oaccum 带宽成为主瓶颈 | CTA/线程 |

## 纠偏与适用边界

1. **`flash_bwd_dispatch_template.h` 的死枚举**：`FlashBwdKernels` 与 `flash_bwd_kernel_select_hdim128/96` 的 `seqlen` 特判（如 `seqlen_k==4096 && b==2 && h_k==56`）不会在运行时生效；实际只按 `headdim` 选模板。不要把该枚举当作分派逻辑。
2. **`flash_bwd_work_balance` 未被调用**：不要把它写成默认 causal balance 开关；生效条件是 `flash_bwd96_work_balance` 与 xcore1000 的 8192/8192/d128。
3. **`Is_first`/`Is_last` 不在实时 hub 调用中传 true**：所有已实例化的 `compute_dq_dk_dv_seqk_parallel` 都以 `Seq_parallel=true` 调用 1colblock，dQ 都走 `atomicAdd`。deterministic 不是“无原子”实现。
4. **`get_bidInfo`/`UNPACK_GRID` 的 grid 置换**：`block_type 0..5` 仅交换 `(n_block, h, b)` 在 `blockIdx.x/y/z` 的落位；`flash_bwd_compute_grid_dim` 与 `UNPACK_GRID` 必须成对使用，否则会读错 head/batch。
5. **Split-KV 推导偏差**：`get_tile_size` 与 dispatch 的 tile 不同（见上表），`block_nums_per_AP` 对 hdim256 未考虑 128 KiB 单 CTA；`num_splits_heuristic` 的 `max_splits=min(128,num_SMs,num_n_blocks)` 在 `num_SMs` 已放大时实际上限常由 `num_n_blocks` 或 128 决定。
6. **hdim512 bwd 不支持**：xcore1000/xcore1500 都在 `run_mha_bwd_dispatch<512>` 打印错误并 `return`（`:287-297`），源码无 512 反向 kernel；前向 hdim512 的 8-wave `k256` 路径不能反推到反向。
7. **xcore1500 hdim128 默认 gridtype 0**：与 xcore1000 的 2 不同，不能按 xcore1000 的 `(h, n_block, b)` 布局理解 xcore1500 的 block 分布；两者都只在 `MHA_DEBUG_BWD_GTYPE` 未设置时按源码默认。

## 源码证据（固定 HEAD）

| 仓库 | 快照 | 40-char HEAD | 关键路径与行段 |
|---|---|---|---|
| `flashattn` | `maca-deepdive-flashattn-8f279843` | `8f279843ce18cb5c1c9e695267e28060d0b6273c` | `flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_dispatch_template.h:51-78,97-297`；`flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_launch_template.h:21-135`；`flashattn/csrc/flash_attn/flash_run/flash_launch_parameter.cpp:3-80`；`flashattn/csrc/flash_attn/flash_run/flash_performance_mode.cpp:3-35,103-214`；`flashattn/csrc/flash_attn/flash_run/flash_performance_mode.h:6-19` |
| `flashattn` | `maca-deepdive-flashattn-8f279843` | `8f279843ce18cb5c1c9e695267e28060d0b6273c` | `flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:505-717`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel_hdim128_32x64.h:43-135,300-610`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1000/flash_bwd_kernel.h:735-853`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel.h:35-139`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_hdim128_32x64_4waves_xcore1500.h:17-142,330-600`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/xcore1500/flash_bwd_kernel_k64_xcore1500.h:33-130,390-610`；`flashattn/csrc/flash_attn/flash_kernel/bwd_kernel/flash_bwd_preprocess_kernel.h:58-150,184-268`；`flashattn/csrc/flash_attn/flash_global/flash_bwd_global.h:8-20`；`flashattn/csrc/flash_attn/flash_api/flash_api_bwd.cpp:150-205` |
| `flashattn` | `maca-deepdive-flashattn-8f279843` | `8f279843ce18cb5c1c9e695267e28060d0b6273c` | `flashattn/csrc/flash_attn/flash_run/run_mha_fwd.cpp:7-17`；`flashattn/csrc/flash_attn/flash_api/flash_api_fwd.cpp:225-248`；`flashattn/csrc/flash_attn/flash_api/flash_splitkv.cpp:21-183`；`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:73-310`；`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h:18-114`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/flash_fwd_split_combine_kernel.h:25-232`；`flashattn/csrc/flash_attn/utils/utils.h:91-144,2883-2890` |

## 未决问题与验证边界

- **无上机实测**：本卡所有 SMEM 字节数、wave 数和时间线均为源码公式推导与静态阅读；未在 C500/C550/C600-U 上跑 bwd/Split-KV 基准或数值对拍，寄存器占用与 occupancy 未测量。
- **`__USE_128_32x32` 未验证**：该宏在 hdim128 xcore1000 分支中若定义会切到 32×32×2 模板（`flashattn/csrc/flash_attn/flash_dispatch/flash_bwd_dispatch_template.h:172-175`）；本仓构建是否定义该宏、32×32 路径的 SMEM/性能未核实。
- **deterministic 数值可复现范围**：`convert_dQ` 按 `s=0..nsplits-1` 固定顺序求和，但 `nsplits` 由设备 AP 数和 `b*h` 决定，跨设备或跨形状不保证一致；仍未验证同一设备重复运行的 bitwise 一致性。
- **Split 路径的 xc1000 tile 与启发式不一致**：见“Split-KV 启发式与 tile 选择”的偏差说明；实际 split 耗时、combine 占比与 `block_nums_per_AP` 调优值需上机测量。
- **`flash_fwd_split_combine_kernel.h` 的无分支屏障**：`:160-161` 的 `sync_threads(); barrier();` 是源码保留的额外屏障（注释称去掉会在 hdim256 kblockM4 失败）；原因未在源码中定位，本卡沿用源码行为，不做推测。
- **与相邻卡关系**：前向/dense/SMEM 公式与 Trick 见 [maca-attention-mla-pipelines-and-scheduling](maca-attention-mla-pipelines-and-scheduling.md)；Split-KV 与 PagedAttention 的算子契约见 [flash-attention](../operators/flash-attention.md)、[paged-attention](../operators/paged-attention.md)、[split-k](split-k.md)。
