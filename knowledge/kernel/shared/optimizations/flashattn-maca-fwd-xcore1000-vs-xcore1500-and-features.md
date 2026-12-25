---
type: Optimization
title: 'flashattn 前向 xcore1000 与 xcore1500 分派、SMEM 预算与特性门控'
description: 'flashattn@8f279843 固定源码深挖：xcore1000 与 xcore1500 两套前向/分块 splitkv 分派矩阵（hdim 32 到 512）；Flash_fwd_kernel_traits 的 kBlockKSmem/kBlockKGmem/Num_Stages 规则与 SMEM 峰值（xc1000 hdim192 48 KiB、hdim256/hdim512 64 KiB 顶格；xc1500 hdim192 V=192 96 KiB、hdim256 128 KiB）；xcore1000 的 k32/k64/k64_tail_32/k256 专用内核与有 sink、schedbound 的 k64 三变体；xcore1500 的 k32 与 k64 双路径、K 2-stage 条件与 sMask 复用 sV 的源码级隐患；causal/local/alibi/attn_mask/softmax/dropout/rotary 门控与精度语义；status draft，无上机复测。'
tags:
- task.optimization
- task.design
- task.validation
- topic.attention
- topic.performance
- topic.memory
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: fa-dispatch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h#L74-L546
  locator: csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h
  role: implementation
- key: fa-launch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h#L19-L85
  locator: csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h
  role: implementation
- key: fa-run
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_run_fwd_template_impl.h#L21-L56
  locator: csrc/flash_attn/flash_dispatch/flash_run_fwd_template_impl.h
  role: implementation
- key: fa-traits
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h#L61-L503
  locator: csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h
  role: header
- key: fa-kernel-xc1000
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel.h#L41-L693
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel.h
  role: implementation
- key: fa-k64
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h#L42-L1856
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h
  role: implementation
- key: fa-k32
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k32.h#L32-L557
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k32.h
  role: implementation
- key: fa-tail32
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64_tail_32.h#L30-L601
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64_tail_32.h
  role: implementation
- key: fa-k256
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k256.h#L23-L569
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k256.h
  role: implementation
- key: fa-xc1500-dispatch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel.h#L28-L60
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel.h
  role: implementation
- key: fa-xc1500-k64
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h#L25-L588
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h
  role: implementation
- key: fa-xc1500-k32
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k32_xcore1500.h#L34-L636
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k32_xcore1500.h
  role: implementation
- key: fa-softmax
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/feature/softmax.h#L78-L568
  locator: csrc/flash_attn/flash_kernel/feature/softmax.h
  role: implementation
- key: fa-mask
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/feature/mask.h#L14-L233
  locator: csrc/flash_attn/flash_kernel/feature/mask.h
  role: implementation
- key: fa-attn-mask
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/feature/attn_mask.h#L20-L180
  locator: csrc/flash_attn/flash_kernel/feature/attn_mask.h
  role: implementation
- key: fa-dropout
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/feature/dropout.h#L12-L255
  locator: csrc/flash_attn/flash_kernel/feature/dropout.h
  role: implementation
- key: fa-rotary
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/feature/rotary.h#L22-L527
  locator: csrc/flash_attn/flash_kernel/feature/rotary.h
  role: implementation
- key: fa-split-launch
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h#L57-L105
  locator: csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h
  role: implementation
- key: fa-split-combine
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_kernel/fwd_kernel/flash_fwd_split_combine_kernel.h#L25-L135
  locator: csrc/flash_attn/flash_kernel/fwd_kernel/flash_fwd_split_combine_kernel.h
  role: implementation
- key: fa-utils
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/utils/utils.h#L547-L580
  locator: csrc/flash_attn/utils/utils.h
  role: header
- key: fa-blockinfo
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/utils/block_info.h#L9-L45
  locator: csrc/flash_attn/utils/block_info.h
  role: header
- key: fa-perf-mode
  snapshot: maca-deepdive-flashattn-8f279843
  resource: https://github.com/MetaX-MACA/flashattn/blob/8f279843ce18cb5c1c9e695267e28060d0b6273c/csrc/flash_attn/flash_run/flash_performance_mode.cpp#L37-L100
  locator: csrc/flash_attn/flash_run/flash_performance_mode.cpp
  role: implementation
aliases:
- flashattn 前向 xcore1000 xcore1500 分派
- flash_fwd_dispatch_template hdim 分派矩阵
- xcore1500 k32 sMask 复用 sV
- xcore1500 hdim512 不支持
- kBlockKSmem kBlockKGmem 规则
- Num_Stages hdim128 两级
- xcore1000 k64_opt k64_N128
- attn_mask_merge_ldg 条件
- flashattn 前向 softmax_rescale_o
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: fwd-tile-dispatch
  kind: code
  section: 分派矩阵：xcore1000 与 xcore1500
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-dispatch
  - fa-run
  - fa-traits
- id: smem-budget-equations
  kind: code
  section: SMEM 预算与 Staging 方程
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-traits
  - fa-launch
  - fa-dispatch
  - fa-split-launch
  - fa-xc1500-k32
- id: kernel-specializations
  kind: code
  section: xcore1000 专用内核与 xcore1500 双 k 路径
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-kernel-xc1000
  - fa-k64
  - fa-k32
  - fa-tail32
  - fa-k256
  - fa-xc1500-dispatch
  - fa-xc1500-k64
  - fa-xc1500-k32
- id: feature-gating
  kind: code
  section: 特性门控：mask、dropout、rotary 与 softmax
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-launch
  - fa-softmax
  - fa-mask
  - fa-attn-mask
  - fa-dropout
  - fa-rotary
- id: regime-boundaries
  kind: code
  section: Shape-Regime 与负优化边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fa-dispatch
  - fa-traits
  - fa-launch
  - fa-softmax
  - fa-xc1500-k32
  - fa-split-launch
---

## 核心结论

1. **入口先按 `Headdim` 与 `Arch` 静态选择模板，再套 `Is_dropout`/`Is_causal` 开关**：`Xcore1000::run_flash_fwd_template` 与 `Xcore1500::run_flash_fwd_template` 用 `Flash_fwd_kernel_traits<kHeadDim,kBlockM,kBlockN,kNWarps,Is_Q_in_regs,Share_Q_K_smem,elem_type,kHeadDimV>` 实例化，最后进入 `run_flash_fwd<Kernel_traits,Is_dropout,Is_causal,arch>`（`flashattn/csrc/flash_attn/flash_dispatch/flash_run_fwd_template_impl.h:21-56`）。分派模板的五个数字/布尔实参依次是 `(kBlockM, kBlockN, kNWarps, Is_Q_in_regs, Share_Q_K_smem)`；前向分派固定 `rowblock_parallel=0, block_type=5`，splitkv 固定 `block_type=2`（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:334-345`、`:74-90`）。
2. **xcore1000 前向以 `Share_Q_K_smem=true + Q 进寄存器` 为默认**：Q 与 K/V 共用 SMEM，SMEM 取 `max(Q, K+V)`，所以 64×64/128×64 级别的小 tile 就足以覆盖 hdim 32/64/96/128/160；只有 hdim192 V=128（128×64×8）、hdim256 dropout（64×64×4）与 hdim512（64×32×8）触及 48/64 KiB 高水位（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:61-100`、`:292-299`）。
3. **xcore1500 按 hdim 走 k32 或 k64 两条内核**：hdim 32/96/160 走 `k32_xcore1500`，hdim 64/128/192/256 走 `k64_xcore1500`；`Num_Stages=(kHeadDim==128 || kBlockKSmem==32)?2:1` 使 K 阶段在 hdim32/96/128/160 为 2-stage，其余为 1-stage（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel.h:28-60`、`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:99-100`）。
4. **hdim512 在 xcore1500 上两条路径都被显式拒绝**：前向输出 `Xcore1500 currently does not support headdim 512.`，splitkv 输出 `Xcore1500 splitkv currently does not support headdim 512.` 后直接返回；xcore1000 则用 64×32×8（前向）与 32×32×2（splitkv），两者 SMEM 都是 64 KiB 顶格（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:530-546`、`:294-312`）。
5. **xcore1500 的 launch 直接覆盖 SMEM 预算**：`KV=kSmemVSize+kSmemKSize_k_stage`，`smem=Share?max(Q,KV):Q+KV`，覆盖了此前 xcore1000 才生效的 attn_mask 补算；因此 hdim192 V=192（F/F）与 hdim256（F/F）在 xcore1500 需要 96 KiB / 128 KiB，超过 C500 每 block 64 KiB 的物理上限（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:19-32`、[c500.md](../../../metax/hardware/guides/c500.md)）。
6. **特性门控与两个源码级隐患**：causal/local/alibi/attn_mask 通过 `*_SWITCH` 互相消减模板维（例如 causal 会把 local/attn_mask 关掉），`attn_mask_merge_ldg` 要求 `col_shape%4==0 && col_stride==1`；softmax 用 `__builtin_mxc_pk_fma_f32`+`__builtin_exp2f`；`xcore1500 k32` 的 `sMask` 与 `sV` 同址且 V 先以 async copy 落入 sV，mask 随后写入同一地址，形成待上机确认的覆盖/竞态隐患（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:42-85`、`flashattn/csrc/flash_attn/flash_kernel/feature/softmax.h:78-110`、`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k32_xcore1500.h:138-205`、`:333-353`、`:413`）。

## 分派矩阵：xcore1000 与 xcore1500

下表只列前向（fwd）与 splitkv 的静态分派；`T/T` 表示 `(Is_Q_in_regs, Share_Q_K_smem)`，`F/F` 表示两者皆 false。SMEM 为 bf16 下按公式手算的 `max(Q,K+V)` 或 `Q+K+V`，未计 mask top-up（见下节）。

| hdim | xcore1000 fwd（BM×BN×W，标志，SMEM） | xcore1500 fwd（BM×BN×W，标志，SMEM） | xcore1000 splitkv（BM×BN×W，SMEM） | xcore1500 splitkv（BM×BN×W，SMEM） |
|---|---|---|---|---|
| 32 | 128×128×4，T/T，16 KiB | dropout 128×64×4 / 否则 128×128×4，均 T/T，12 / 24 KiB | 64×64×4，T/T，8 KiB | 64×64×4，T/T，12 KiB |
| 64 | 64×64×4，T/T，16 KiB | 128×64×4，F/F，32 KiB | 64×64×4，T/T，16 KiB | 64×64×4，F/F，24 KiB |
| 96 | 128×64×4，T/T，24 KiB | 128×64×4，T/T，36 KiB | 64×64×4，T/T，24 KiB | 64×64×4，T/T，36 KiB |
| 128 | 64×64×4，T/T，32 KiB | 128×64×4，T/T，48 KiB | 64×64×4，T/T，32 KiB | `seqlen_q<=32`→16×32×1，否则 128×64×4，均 T/T，24 / 48 KiB |
| 160 | 64×32×4，T/T，20 KiB | 128×64×4，T/T，60 KiB | 64×64×4，T/T，40 KiB | 64×64×4，T/T，60 KiB |
| 192 | V=128→128×64×8，否则 64×64×4，均 T/T，48 KiB | V=128→128×64×8 T/T 48 KiB；V=192→128×64×4 F/F 96 KiB | 64×64×4，T/T，48 KiB | 128×64×4，F/F，96 KiB |
| 256 | 无 dropout 64×32×4 / dropout 64×64×4，均 T/T，32 / 64 KiB | 128×64×4，F/F，128 KiB | 64×64×4，T/T，64 KiB | 128×64×4，F/F，128 KiB |
| 512 | 64×32×8，T/T，64 KiB | **拒绝**（`Xcore1500 currently does not support headdim 512.`） | 32×32×2，T/T，64 KiB | **拒绝**（`Xcore1500 splitkv currently does not support headdim 512.`） |

分派来源：前向 hdim32/64/96/128/160/192/256/512 分别在 `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:338-360`、`:370-390`、`:395-415`、`:420-438`、`:444-465`、`:470-493`、`:505-525`、`:534-546`；splitkv 在 `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:93-115`、`:121-143`、`:149-171`、`:177-203`、`:210-233`、`:240-262`、`:268-290`、`:296-312`。`CHECK_HDIM(x)` 是 `#if CHECK_HDIM(32)` 等条件编译开关（`flashattn/csrc/flash_attn/utils/static_switch.h:5`）。

分派参数经 `flash_run_fwd_template_impl.h` 进入 `Flash_fwd_kernel_traits`，其中 `Is_Q_in_regs = Is_Q_in_regs_ || Share_Q_K_smem`、`kNWarps` 决定 `kNThreads = kNWarps*64`（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:83-90`）。

### Splitkv combine 的二次分派

`params.num_splits > 1` 时，split launch 先按 `kHeadDimV % 256/128/64` 选 `kBlockM_min`（4/8/16/32），再用 `COMBINE_BLOCKM_SWITCH` 选 combine 的 kBlockM，`num_splits<=2/4/8/16/32/64/128` 分别走 `Log_max_splits=1..7` 的 `flash_fwd_splitkv_combine_kernel`，combine 固定 256 线程，并以 `SINK_SWITCH` 区分 `s_aux_ptr`（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h:85-105`）。combine 内的 sink 处理在 `flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/flash_fwd_split_combine_kernel.h:25-135`。超过 128 splits 没有分支；`num_splits` 的生成不在本文件，需调用方保证（见 [flashattn-maca-bwd-causal-and-splitkv-scheduling.md](flashattn-maca-bwd-causal-and-splitkv-scheduling.md)）。

## SMEM 预算与 Staging 方程

### 形状常量与 staging 规则

来自 `Flash_fwd_kernel_traits`（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:91-101`）：

```
kBlockKSmem   = (hdim % 64 == 0) ? 64 : 32          # K/V 的 SMEM 行宽
kBlockKSmemV  = (hdimV % 64 == 0) ? 64 : 32
kBlockKGmem   = (hdim % 128 == 0) ? 128 : ((hdim % 64 == 0) ? 64 : 32)
kSwizzle      = (kBlockKSmem == 32) ? 2 : 3
SShift_OPT    = (kBlockKSmem == 32) ? 3 : 4         # K 布局 bank-conflict-free 偏移
LDSTRANSBSizzle = (kBlockKSmem == 32) ? 1 : 2       # V^T LDS 布局
Num_Stages    = (hdim == 128 || kBlockKSmem == 32) ? 2 : 1
kHeadDimV_tail = (hdimV % 64 == 0) ? 0 : 32
kHeadDimV_pre  = hdimV - kHeadDimV_tail
```

注释声称 `only C600 hdim128 && K32 support 2-stage`（`:99-100`），但有效表达式是“`hdim==128` 或 `kBlockKSmem==32` 就 2-stage”，因此 hdim32/96/160（K 行宽 32）在 xcore1500 同样获得 2-stage；hdim64/192 immutable 1-stage（hdim256 的 K 行宽 64 也 1-stage）。

### SMEM 方程

令 `E=sizeof(Element)`（bf16/fp16 为 2）：

```
Q      = BM * hdim * E
K      = BN * hdim * E
V      = BN * hdimV * E
Kstage = Num_Stages * K
Mask   = BM * BN * E

# xcore1000 launch:
smem = Share ? max(Q, K + V) : Q + K + V
if ((hdim == 64 || (hdim/32) % 2 == 1) && has_attn_mask)
    smem = max(smem, K + Mask)          # 仅 hdim 64 或 hdim/32 为奇数（32/96/160）补算

# xcore1500 launch（无条件覆盖上面的结果）:
smem = Share ? max(Q, Kstage + V) : Q + Kstage + V
```

对应源码：`kSmemSize` 定义在 `flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:292-299`，launch 的 mask 补算与 xcore1500 覆盖在 `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:19-32`，splitkv 的 `(Split?2:1)*Q` 与 hdim256 特例在 `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h:57-75`。当 `smem_size >= 32 KiB` 时 launch 调 `cudaFuncSetAttribute(..., MaxDynamicSharedMemorySize, smem_size)`（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:82-85`）。

**硬件约束**：C500 每 AP、每 block 的共享内存上限均为 64 KiB（另见 [c500.md](../../../metax/hardware/guides/c500.md) 与 [cross-chip-arch-constraints-and-macro-dispatch.md](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)）。因此：

- xcore1000 hdim512 fwd（64×32×8）与 splitkv（32×32×2）都恰好 64 KiB，`LDS/STS` 之外没有任何 mask 余量；hdim256 dropout 64×64 也恰好 64 KiB。
- xcore1500 hdim192 V=192 F/F=96 KiB、hdim256 F/F=128 KiB：只能落在动态 SMEM 128 KiB 的 xcore1500 目标上，C500 64 KiB block 无法承载。
- hdim96 xcore1000 在 `Has_attn_mask` 时由 24 KiB 升到 `K+Mask=12+16=28 KiB`；hdim32 由 16 KiB 升到 `K+Mask=8+32=40 KiB`（BM=128, BN=128）。

### ASCII 流水线（xcore1500 k64，2-stage vs 1-stage）

xcore1500 k64 的 K 以 `SmemLayoutK_k_stage` 放在 `sQ.data()`（Share 时）或 `sQ+size(sQ)`，V 紧跟 `sK+size(sK)`，V^T 视图复用 V 地址；`Ksmem_read_index`/`Ksmem_write_index` 仅在 `Num_Stages==2` 时异或切换，1-stage 用 `flash::barrier()`（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:133-139`、`:206-256`）：

```
2-stage (Num_Stages==2，如 hdim 128):
  ldgbsmK(0) barrier_gvm<0>
    -> gemmQK(sK[rd])
    -> ldgbsmV -> softmax_rescale_o(acc_s, acc_o)  [AddVec=true]
    -> barrier_gvm<ldg_K_cnt>  (下一轮 K 已在途)
    -> Ksmem_read_index ^= 1; gemm_rs(acc_o, rP, sVt)

1-stage (Num_Stages==1，如 hdim 64/192/256):
  ldgbsmK barrier_gvm<0>
    -> gemmQK
    -> ldgbsmV -> softmax_rescale_o
    -> barrier_gvm<0> -> ldgbsmK(next)
    -> gemm_rs(acc_o, rP, sVt)
```

xcore1000 k32/k64 走寄存器中转的 V 路径：`copy_multirow_b32/b64` 先把 V 读入 `tVrV`，mask 写 sMask（与 sV 起点同址）并读入 `tSrMask` 寄存器后，才 `cp_async_wait<ldg_V_cnt>()`/`cp_async_wait<0>()` 再 `cute::copy(tVrV_view, tVsV)` 写回 sV（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k32.h:286-332`、`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h:1531-1560`、`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64_tail_32.h:332-345`）。

**对比：xcore1500 k32 的 sMask 与 sV 直接同址且无寄存器中转**。`sV=sK.data()+size(sK)`、`sMask=sK.data()+size(sK)`；循环内先 `copy_b128_bsm_async` 把 V 写入 sV，随后 `cute::copy(gmem_tiled_copy_mask, tMaskrMask, tMasksMask)` 把 mask 写入 sMask，再 `apply_attn_mask`，最后 `gemm_rs` 读 `sVt`（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k32_xcore1500.h:138-147`、`:194-205`、`:333-353`、`:413`）。从源码顺序看 mask 会覆盖同址的 V；而 xcore1500 launch 的 smem 覆盖又只按 `Kstage+V` 计算，不含 mask 尺寸（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:28-32`）。本卡不把它当成已证实缺陷，列为必须上机验证的边界（见末节）。

## xcore1000 专用内核与 xcore1500 双 k 路径

### xcore1000 `compute_attn` 的 switch 结构

`xcore1000` 的 `compute_attn` 先按 `Kernel_traits::kHeadDim` 与 `kBlockM/kBlockN/kNWarps` 选择专用内核（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel.h:588-693`）：

- hdim32/160：`blockN==32` 且走 `k32_blockN32`，否则 `k32`；hdim96：`k64_tail_32`；hdim256：`opt_hdim256`。
- hdim192：`kHeadDimV==128` 走 `k64_opt`，否则 `opt_hdim192`；hdim128：`kBlockM==64` 走 `blockM64`，否则 `blockM128`。
- hdim64：`kBlockM==128 && Has_attn_mask && kNWarps==4` 走 `opt_hdim64`；否则 `kBlockN==128 && !Has_attn_mask` 走 `k64_N128`；否则 `k64_base`。
- hdim512：`k256`；其余落到通用 `compute_attn_1rowblock`。对当前分派表里出现的 hdim，通用函数是死兜底（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel.h:41-584`，具体分支在 `:606-689`）。

`k64` 三个变体的边界（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h`）：

- `k64_opt`（`:42`）带 `static_assert(kBlockM==128 && kBlockN==64 && kNWarps==8 && kHeadDimV==128)`，即固定 128×64×8、V=128 的 hdim192 特化（`:45-50`）。
- `k64_N128`（`:609`）与 `k64_base`（`:1270`）支持 `has_sink`（`params.s_aux_ptr != nullptr`）与 `max_logit` 写回，并在 `load_attn_mask`/ldgV 前后插入 `__builtin_mxc_schedbound_begin/end` 防止编译器把 mask ldg 排到 V ldg 之后（`k64_N128`：`:808-814`、`:914-919`、`:985-987`、`:1042-1047`、`:1161-1166`；`k64_base`：`:1497-1503`、`:1576-1581`、`:1663-1668`、`:1747-1752`）。
- hdim96 的 `k64_tail_32` 把 head_dim 拆成 `kHeadDim_pre=hdim-32` 与 `kHeadDim_tail=32`（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64_tail_32.h:30` 起），其 `sMask` 同样位于 `sK.data()+size(sK)`（`:202-213`），依赖寄存器中转规避 V 覆盖。
- hdim512 的 `k256` 要求 `hdimV%256==0`，用 8 warps、`SmemLayoutK424`、`copy_b64` 与 `sRowMax/sRowSum/sP`（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k256.h:23-45`）。

### xcore1500 双内核的布局差异

- **k64（hdim 64/128/192/256）**：`sK` 用 `SmemLayoutK_k_stage`，`sV` 用 `SmemLayoutV242`，`sVt` 复用 V 地址并用 `SmemLayoutVtransposed`；GMEM→SMEM 用 `GmemTiledCopyBsm` 与 `copy_b128_bsm_async`；Q/K 的 LDS 用 `UniversalCopyAtomB128`，V 的 LDS 用 `LDSB64Trans4x16Atom`；主循环里 `barrier_gvm<ldg_K_cnt>()` 用于 2-stage 的 K 在途计数（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:46`、`:133-190`、`:206-256`、`:332-356`、`:430`）。attn_mask 在 k64 中不经过 sMask，而是直接从 gmem/寄存器加到 scores（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:260-300`）。`softmax_rescale_o` 的后续迭代用 `get_row_max` + `schedbound` 包住 `softmax_rescale_o_without_row_max`（`:403-411`），`return_max_logit` 在末尾写回（`:563-565`）。
- **k32（hdim 32/96/160）**：`sK` 固定在 `sQ.data()`（恒 Share），`sV=sK.data()+size(sK)` 用 `SmemLayoutVtNoSwizzle`，`sVt` 用 `SmemLayoutVtransposed`；TiledMma_S 为 16×16×32（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k32_xcore1500.h:138-148`、`:34-60` 头部注释说明 2-stage/1-stage 流水）。代码注释给出两种流水（`:315-320`）：

```
2 stage: Sw=0 ldgbsmK2Sw Sw^=1 | arrive(0) ldgbsmV gemmQK row_max ldgbsmK2Sw Sw^=1 sft arrive(ldgK_cnt) gemmPV
1 stage: ldgbsmK | arrive(0) ldgbsmV gemmQK row_max sft arrive(0) ldgbsmK gemmPV
```

xcore1500 k32 没有 `schedbound`，mask 走 sMask（与 sV 同址）→ `tSrMask` → `apply_attn_mask`（`:349-353`、`:443-447`）；这也是上节所述隐患的落点。

### 两套架构的 shape-regime 对照

| Shape 维度 | xcore1000 行为 | xcore1500 行为 |
|---|---|---|
| 小 hdim（32） | BN=128、4 warps，`k32_blockN32` 当 BN=32 | 非 dropout BN=128，dropout BN=64，k32 且 2-stage |
| 中 hdim（64/128） | 保守 64×64，SMEM 16/32 KiB | BN=64，kBlockM=128；hdim64 F/F，hdim128 T/T + 2-stage |
| 含 32 非倍数（96/160） | hdim96 走 tail_32 拆分，hdim160 用 BN=32 | 走 k32，K 行宽 32 → 2-stage，BN=64 |
| 大 hdim（192/256） | V=128 特化混用 128×64×8；hdim256 无 dropout 用 BN=32 | V=192/hdim256 用 F/F 128×64，SMEM 96/128 KiB |
| hdim512 | 64×32×8 + splitkv 32×32×2，64 KiB 顶格 | fwd 与 splitkv 均拒绝 |
| splitkv 小 seqlen_q | 固定 64×64（hdim512 32×32） | hdim128 在 `seqlen_q<=32` 时切 16×32×1（1 warp），其余 64×64 或 128×64 |
| dropout | 仅影响模板 `Is_dropout`/返回 softmax，不改变 tile | hdim32 的 BN 由 128 降为 64；k32 的 mc_apply_dropout 按 16×64 块 |

## 特性门控：mask、dropout、rotary 与 softmax

### 开关消减与网格

`run_flash_fwd` 在 launch 时嵌套 `EVENK_SWITCH / LOCAL_SWITCH / RETURN_SOFTMAX_SWITCH / EVENMN_SWITCH / ALIBI_SWITCH / ATTN_MASK_SWITCH / MERGE_ATTN_MASK_LDG_SWITCH / ROWNUM_SWITCH / SOFTCAP_SWITCH`，模板注释给出消减规则：causal 时 local/attn_mask 关闭；local 时 attn_mask 关闭；alibi 时 attn_mask 关闭；非 even_K 时 even_MN 关闭；return_softmax 时 even_MN 关闭；非 dropout 时 return_softmax 关闭；dropout 时 softcap 关闭（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:56-76`）。网格由 `flash_fwd_compute_grid_dim(num_m_block, h, b, rowblock_parallel, block_type)` 决定（`:42`、`flashattn/csrc/flash_attn/flash_run/flash_performance_mode.cpp:37-100`）。`ROWNUM_SWITCH` 把 `rowblock_parallel` 映射到 `Rowblock_Parallel_Num`；前向分派把 `rowblock_parallel` 固定为 0（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:340-360`）。

### causal / local / alibi / attn_mask

- `Mask<Is_causal,Is_local,Has_alibi>::apply_mask` 的 `Need_masking = Has_alibi || Causal_mask || Is_local || !Is_even_MN`；越界列写 `-INFINITY`。causal 被实现为 `apply_mask_local<HasWSLeft=false>(..., window_left=-1, window_right=0)`（`flashattn/csrc/flash_attn/flash_kernel/feature/mask.h:57-80`、`:130-160`）。
- local 的左右界：`col_idx_limit_left=max(0, row + max_seqlen_k - max_seqlen_q - window_left)`，`col_idx_limit_right=min(max_seqlen_k, row + 1 + max_seqlen_k - max_seqlen_q + window_right)`（`flashattn/csrc/flash_attn/flash_kernel/feature/mask.h:40-70`）。alibi 的自定义路径使用 `__builtin_mxc_sqrtf` 计算斜率；默认 `slope*col` 或 `-slope*abs(row+sk-sq-col)`（`:160-233`）。
- attn_mask：`use_attn_mask_merge_ldg` 要求 `attn_mask_col_shape % 4 == 0 && attn_mask_col_stride == 1`（`flashattn/csrc/flash_attn/flash_kernel/feature/attn_mask.h:20-33`）。merge 路径用 64-bit 向量加载 4 个 bias（`__builtin_mxc_ldg_b64_predicator` 在非 evenly 时带 mask），普通路径逐元素 `bias / softmax_scale` 加到 score；另有 `apply_attn_mask(acc_s, tSrMask, softmax_scale)` 以 `pk_fma_f32` 批量融合（`:34-126`、`:100-126`）。`load_attn_mask` 从 gmem 载入寄存器供 `tSrMask` 使用（`:128-180`）。

### softmax 数值语义

`scale_apply_exp2` 把 `exp2(x*scale - max*scale)` 融合成 `__builtin_mxc_pk_fma_f32(x_vec, scale_vec, -max_scaled)` + 两次 `__builtin_exp2f`；`max(mi)==-INFINITY` 时 `max_scaled=0` 以避免 `-inf - (-inf)` 产生 NaN（`flashattn/csrc/flash_attn/flash_kernel/feature/softmax.h:78-110`）。`softmax_rescale_o` 的两个重载分别维护 `row_max/row_sum` 或带 `sRowMax`（用于 split-K/combine 兼容）；`Check_inf=true` 时把 `-inf` 的 `row_max` 映射到 0；`scores_scale=exp2((prev-cur)*softmax_scale_log2)` 重缩放 `row_sum` 与 `acc_o`，`acc_o` 的缩放同样用 `pk_fma_f32`（`:177-268`、`:270-383`）。`max_scale_exp2_sum` 首轮就地求 max、`Allreduce<4>` 跨 quad 归约、再求 sum（`:112-141`）。`get_row_max`/`softmax_rescale_o_without_row_max` 把 max 与 rescale 拆开（`:385-481`），`normalize_softmax_lse` 在 `sum==0`/NaN 时写 `+INF` 并在 Split 时处理 `-INF`（`:483-568`）。`has_sink` 时 `load_s_aux` 支持 `ngroups==1` 与按行 `row%ngroups + bidh*ngroups` 读取 sink 值，并把初始 `row_max` 设为 sink 的缩放值（`:155-175`、`:183-199`）。

### dropout、rotary 与 max_logit

- `Dropout` 的 offset 为 `offset + (bid*nheads + hid)*64 + tid%64`，与 64-lane wave 对应；`mc_apply_dropout` 以 16×64 块为单位用 Philox，`encode_dropout_in_sign_bit=true` 时把丢弃元素写成 `-val`（用于 `Return_softmax` 输出保留符号编码）（`flashattn/csrc/flash_attn/flash_kernel/feature/dropout.h:12-25`、`:93-145`）。xfwd kernel 实际调用 `mc_apply_dropout`（如 `flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h:339-346`、`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k32_xcore1500.h:401-409`）。
- `apply_dropout` 的 f16/bf16 分支存在源码级风险：`uint32_t mask;` 后紧跟被注释掉的 `set.le.u32.f16x2` asm，随后直接 `tensor_uint32(i) &= mask;`（`flashattn/csrc/flash_attn/flash_kernel/feature/dropout.h:58-72`）。前向 kernel 使用 `mc_apply_dropout` 而非此函数，因此不把它算作前向缺陷，但若其他路径调用 `apply_dropout<false>`，结果未定义。
- rotary 的 `copy_rotary_interleaved`（`rotary.h:22`）与 `copy_rotary_contiguous`（`:100`）在 `to_reg`/`to_global` 间做旋转，支持 cos/sin cache 与位置索引（`flashattn/csrc/flash_attn/flash_kernel/feature/rotary.h:22-190`、`:270-440`）。
- `max_logit` 在 k64_opt、k64_N128、k64_base 与 xcore1500 k64 中返回（如前向 hdim192 V=128 的 `k64_opt` 与 xcore1500 k64 的 `return_max_logit` 写回），不是所有内核路径都支持（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h:48`、`:583`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:563-565`）。

## Shape-Regime 与负优化边界

| 场景 | 何时受益 / 应选 | 何时变负或不可用 | 依据 |
|---|---|---|---|
| xc1000 hdim32 大 tile | `kBlockN=128` 摊薄 K/V 读取，`Share_Q_K_smem` 使 SMEM 仅 16 KiB | `has_attn_mask` 使 SMEM 升到 40 KiB（`K+Mask`），降低同 AP 驻留；`N==32` 时另走 `k32_blockN32` | `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:338-345`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel.h:606-617` |
| xc1000 hdim192 V=192 | `64×64` + Share，SMEM 48 KiB，4 warps | 未用 128×64×8 的大 tile；V=128 时才有 128×64×8 且 SMEM 48 KiB | `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:470-477` |
| xc1000 hdim256 | 无 dropout 用 64×32 仅 32 KiB；有 dropout 用 64×64 恰 64 KiB | 64 KiB 顶格，occupancy 只剩每 AP 1 CTA 档（shared-only 受限），且无 mask 余量 | `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:505-515`；[c500.md](../../../metax/hardware/guides/c500.md) |
| xc1000 hdim512 | 唯一支持的 512 路径：fwd 64×32×8、splitkv 32×32×2，均 64 KiB | 每 block 64 KiB 顶格，K/V mask 不能进 smem；xcore1500 完全拒绝 | `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:530-546`、`:296-312` |
| xc1500 hdim64/192V192/256 | F/F（Q 与 K/V 分址）换更宽的 BM=128/BN=64 | SMEM 32/96/128 KiB：96/128 KiB 超过 C500 64 KiB block 上限，只在 128 KiB 目标可用 | `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:28-32` |
| xc1500 hdim128 2-stage | `Num_Stages=2` 掩蔽 K 延迟；`seqlen_q<=32` 时有 16×32×1 小 tile | 小 tile 只有 1 warp（64 线程），并行度低；SMEM 24 KiB | `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:197-203`；`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:99-100` |
| xc1500 k32 + Has_attn_mask | 走 sMask 快速路径时可省 gmem 反复读 bias | sMask 与 sV 同址、V 先 async 写入，且 xc1500 launch 不计 mask 尺寸；有覆盖/竞态风险，需上机验证后再用 | `flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k32_xcore1500.h:146-194`、`:333-353`、`:413` |
| splitkv num_splits | 2..128 有 combine 模板；hdim128 小 q 有 16×32×1 专用 | >128 无 combine 分支；hdim256 页表条件特例会改变 split 的 smem 预算；hdim512 xc1500 拒绝 | `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h:61-105` |
| dropout 与 return_softmax | `encode_dropout_in_sign_bit=true` 复用符号位 | 与 softcap 互斥（dropout 时 softcap 关闭）；`dropout.h` 旧 `apply_dropout` f16 分支 mask 未初始化 | `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:67-76`；`flashattn/csrc/flash_attn/flash_kernel/feature/dropout.h:58-72` |
| 非 64 对齐 seqlen | causal/even_MN 模板消减，mask 才评估（`Need_masking=false` 时不写 -inf） | 非 even 时多一个 masking step（`n_masking_steps = ceil_div(BM,BN)+1`），且 even_MN 模板维关闭会损失部分融合 | `flashattn/csrc/flash_attn/flash_kernel/feature/mask.h:130-160`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k32.h:263-274` |

## Trick 五问表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| `Share_Q_K_smem=true` + `Is_Q_in_regs` | 省 SMEM：Q 与 K/V 共用，峰值取 `max(Q,K+V)` 而非 `Q+K+V` | Q 必须常驻寄存器（`Is_Q_in_regs` 强制为真），占用大量寄存器；Share 时 `sQ` 与 `sK` 同址，题目要求 Q 先读入寄存器 | 不改变数值；只改变 Q 在寄存器/SMEM 间的驻留 | 寄存器压力大或 Q 不能常驻时（xc1500 hdim64/192V192/256 选 F/F）改用分址；Share 时误当 `Q+K+V` 估 SMEM 会低估峰值 | kernel/traits |
| `Num_Stages=2`（hdim128 或 K 行宽 32） | 省 K 的 gmem 延迟：双缓冲把下一 K 的 async copy 与当前 QK/PV 重叠 | 仅部分 hdim 获得；1-stage 只能 `barrier()` 等 K；2-stage 需要 `Ksmem_read_index ^= 1` 轮转与 `ldg_K_cnt` 计数 | 不改变结果；累加顺序不变（stages 只改搬运时序） | hdim64/192/256 无 2-stage（K 行宽 64）；`ldg_K_cnt` 与实际 copy 数量不一致会过早等待或漏等 | kernel/traits |
| `kBlockKSmem`/`kBlockKGmem` 分离与 swizzle 偏移 | 省 bank conflict 与地址计算：K 行宽 64/32 决定 swizzle `(3/2)` 与 SShift_OPT `(4/3)` | 32 行宽下 swizzle 阶数变小，`LDSTRANSBSizzle` 随之变化，布局必须成对使用 | 不改数学；swizzle 仅重排 SMEM 物理地址 | 直接按 64 行宽访问 32 行宽布局会产生错位读出；非 64 整除 hdim 退到 32 行宽，不能假设 `kBlockKSmem=64` | memory layout |
| xcore1000 专用内核（k32/k64/k64_tail_32/k256） | 省无效计算与寄存器：按 hdim/BM/BN 选择固定 tile 与特化循环 | 代码路径多；`k64_opt` 有 static_assert 锁死 128×64×8 V=128；tail_32 把 d 拆成 pre+tail 两段 | 数值上 tail_32 把 head_dim 拆成两段做点积再合并，与整维点积在 fp32 累加下等价但累加次序不同 | hdim 或 tile 不满足特化断言时只能回落 `k64_base`/`compute_attn_1rowblock`；通用 `compute_attn_1rowblock` 对已配置 hdim 是死路径 | kernel 分派 |
| xcore1500 k32 kwarp=1 小 tile（hdim128, seqlen_q<=32） | 省空转：小 q 时用 1 warp、16×32 减少浪费 | 1 warp 并行度低；HDIM 128 走 16×32 的小矩阵，MMA 效率下降 | 不变（同一 QK^T 与 PV 计算，只是 tile 更小） | seqlen_q>32 时该分支不触发；若强行用 16×32 处理长 q，tile 数暴增且每 block 仅 64 线程 | launch/kernel |
| softmax `pk_fma_f32` + `exp2f` 融合 | 省指令数与寄存器：`exp2(x*s - max*s)` 用一个 packed FMA 与两次 exp2 | 需要 `x` 按 2 元素向量排布；`max==-inf` 需单独置 0 | 将 `exp(x*scale - max*scale)` 改为 `exp2(x*scale_log2 - max*scale_log2)`；数学等价，但舍入路径与直接 `exp` 不同；`Check_inf` 防止 `-inf - (-inf)` NaN | 非 even 列或 `max` 为 `-inf` 时若未开 `Check_inf` 会出 NaN；`AddVec` 路径与普通 sum 累加顺序不同，末位可能有差 | kernel/数值 |
| `schedbound_begin/end` 包住 mask ldg | 省调度错序：防止编译器把 attn_mask ldg 排到 V ldg 之后，保证 mask 与 V 的加载顺序 | 仅包住 mask ldg 区域；xcore1500 k32 没有该保护 | 不改数学；只约束编译期调度 | 指令调度受阻可能降低 ILP；若同址复用（sMask=sV）仅靠顺序保证安全，编译器重排一旦发生即数据竞争 | kernel/compiler |
| `mc_apply_dropout` 的 16×64 块 + 符号位编码 | 省 RNG 次数与额外缓冲：每 Philox 产出 16 个 uint8 覆盖 16×64 块；符号位编码复用输出 tensor | 要求列按 64 对齐（注释 `Need col to be multiples of 64`）；`encode_dropout_in_sign_bit=true` 时丢弃元素不是 0 而是 `-val` | 保留正负号编码丢弃信息；dropout 掩码语义为 `rnd_8 <= p_dropout`；不同 block 偏移与 fwd 的 RNG 模式耦合以与 bwd 对齐 | 列非 64 倍数时块偏移错位；`Return_softmax` 若未按符号位解码会把 `-val` 当作负值；与 softcap 互斥 | kernel/数值 |

## 纠偏与适用边界

1. **`kBlockKSmem` 决定 swizzle，不等同 `kBlockKGmem`**：`kBlockKGmem` 只有 128/64/32 三档，用于 gmem 侧布局；SMEM 布局按 `kBlockKSmem`（64/32）选择 Swizzle 阶数。不要把两者混用（`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:91-101`）。
2. **`Num_Stages` 不是“只有 hdim128 才 2-stage”**：源码条件包含 `kBlockKSmem == 32`，故 hdim32/96/160 在 xcore1500 也是 2-stage（`:99-100`）。注释中 `only C600 hdim128 && K32` 只是对 C600 hdim128 的补充说明。
3. **SMEM 表是公式推导，不是上机测量**：所有 KiB 数字均按 bf16 `E=2` 与 `kSmemSize` 公式推算；`cudaFuncSetAttribute` 只设上限，不等于能在 C500 实际驻留（64 KiB 是 block 上限，是否还能与 L1 共享取决于硬件配置，见 [c500.md](../../../metax/hardware/guides/c500.md)）。
4. **hdim512 的 xcore1500 拒绝是显式行为**：不是回退到较小 tile，而是打印错误并 `return`，调用方若仅按 `arch` 选择 xcore1500 会遇到静默不执行；xcore1000 的 64 KiB 顶格路径才是 hdim512 的可用路径（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:541-546`、`:307-310`）。
5. **`sMask` 复用 `sV` 是三类 xcore1000 内核的既有设计**：xcore1000 k32（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k32.h:143` 与 `:183`）、k64_base（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h:1416`）、k64_tail_32（`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64_tail_32.h:149` 与 `:202`）都把 sMask 放在 `sK+size(sK)`，靠“V 先进寄存器、mask 读完再写 sV”的顺序成立。xcore1500 k32 没有寄存器中转，不能直接照搬该结论（见末节）。
6. **`apply_attn_mask` 的缩放是 `bias / softmax_scale`**：merge 与非 merge 路径都用除法把 bias 除以 `softmax_scale`（非 `log2e` 缩放），随后 `apply_attn_mask(acc_s,tSrMask)` 用 `1/softmax_scale` 作为 FMA 系数；若调用方已把 scale 乘进 Q，需要核对 bias 是否按同一尺度（`flashattn/csrc/flash_attn/flash_kernel/feature/attn_mask.h:55-90`、`:100-126`）。
7. **dropout 的 `apply_dropout` 与 `mc_apply_dropout` 不是同一实现**：前向 kernel 调用后者；旧 `apply_dropout` 的 f16 分支有未初始化 `mask` 风险，不能因为它名字更“通用”就当作等效替代（`flashattn/csrc/flash_attn/flash_kernel/feature/dropout.h:58-72`、`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h:339-346`）。
8. **splitkv combine 的 `kBlockM_min` 与 hdim256 特例**：`kBlockM_min` 只决定 combine 的最小并行粒度，不决定 splitkv 主 kernel 的 tile；hdim256 的 `page_block_size != 1 && (page_block_size/4)%2==0` 特例会改变 `smem_size` 的 Split 加倍公式，分页 KV 场景需单独核对（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h:57-75`、`:87-100`）。

## 源码证据（固定 HEAD）

固定 HEAD：`8f279843ce18cb5c1c9e695267e28060d0b6273c`（快照 `maca-deepdive-flashattn-8f279843`）。

| 仓库 | 快照 | 40-char HEAD | 关键路径与行段 |
|---|---|---|---|
| `flashattn` | `maca-deepdive-flashattn-8f279843` | `8f279843ce18cb5c1c9e695267e28060d0b6273c` | `flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_dispatch_template.h:74-90,93-312,334-546`；`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:19-85`；`flashattn/csrc/flash_attn/flash_dispatch/flash_run_fwd_template_impl.h:21-56`；`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_split_launch_template.h:57-105`；`flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits.h:61-101,125-299,320-445`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel.h:41-693`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64.h:42-70,609-620,808-814,914-919,1270-1305,1416-1427,1497-1581,1663-1752`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k32.h:138-194,255-348`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k64_tail_32.h:149-213,290-345`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1000/flash_fwd_kernel_k256.h:23-45`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel.h:28-60`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k64_xcore1500.h:46,133-190,206-256,260-300,332-356,403-411,430,563-565`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/xcore1500/flash_fwd_kernel_k32_xcore1500.h:34-60,138-205,286-353,356-413,432-496`；`flashattn/csrc/flash_attn/flash_kernel/feature/softmax.h:78-110,112-141,146-199,177-268,270-383,385-481,483-568`；`flashattn/csrc/flash_attn/flash_kernel/feature/mask.h:14-80,112-233`；`flashattn/csrc/flash_attn/flash_kernel/feature/attn_mask.h:20-126,128-180`；`flashattn/csrc/flash_attn/flash_kernel/feature/dropout.h:12-25,58-72,93-145`；`flashattn/csrc/flash_attn/flash_kernel/feature/rotary.h:22-190,270-440`；`flashattn/csrc/flash_attn/flash_kernel/fwd_kernel/flash_fwd_split_combine_kernel.h:25-135`；`flashattn/csrc/flash_attn/flash_run/flash_performance_mode.cpp:37-100`；`flashattn/csrc/flash_attn/utils/block_info.h:9-45`；`flashattn/csrc/flash_attn/utils/utils.h:547-580`；`flashattn/csrc/flash_attn/utils/static_switch.h:5` |

## 未决问题与验证边界

- **未上机验证**：本卡的分派、SMEM 与流水结论全部来自固定 HEAD 的静态源码；C500/C550/C600-U 上的实际 occupancy、`cudaFuncSetAttribute` 是否成功、xcore1500 128 KiB 目标的真实可用性均未实测。`cudaFuncSetAttribute` 只在 `smem_size >= 32 KiB` 时调用（`flashattn/csrc/flash_attn/flash_dispatch/flash_fwd_launch_template.h:82-85`），而 96/128 KiB 的 xcore1500 路径需要目标支持大于 64 KiB 的动态 SMEM；需在具体型号上跑一次能触发 `MaxDynamicSharedMemorySize` 的用例。
- **xcore1500 k32 + attn_mask 的 sMask/sV 同址**：源码顺序显示 V 先 `copy_b128_bsm_async` 到 sV，随后 mask 写入同一地址的 sMask，且 launch 的 smem 公式不含 mask 尺寸；是否因 `barrier_gvm`/调度或实际路径不触发 `Has_attn_mask` 而被规避，需用 hdim32/96/160 且 `has_attn_mask=true` 的用例对拍 PyTorch 参考输出。该隐患仅由源码阅读推断，未拿到失败日志。
- **`kBlockKSmem=32` 的 2-stage 在 hdim96/160 的实际收益**：`Num_Stages` 条件使这些 hdim 也进入 2-stage 分支，但 hdim96/160 还会走 `k64_tail_32`（仅 xc1000）或 k32（xc1500）；2-stage 是否真的降低延迟、是否增加 bank conflict，需 profiling 对照。
- **hdim192 V=128 的 `k64_opt` 与 xcore1500 k64 的 `max_logit`/sink**：已看到 `max_logit` 写回与 `has_sink` 分支，但 sink 的 `ngroups` 语义与 combine 中的 sink 处理（`flash_fwd_split_combine_kernel.h:25-135`）如何衔接、`s_aux_ptr` 在 splitkv 下如何参与归一化，未完整追到 API 侧；需要结合 `flashattn/csrc/flash_attn/flash_api/flash_api.cpp` 与调用方核对（本文件仅 19 行，API 细节不在本卡展开）。
- **`dropout.h` 旧函数**：`apply_dropout` 的 f16/bf16 分支中 `mask` 未初始化（`flashattn/csrc/flash_attn/flash_kernel/feature/dropout.h:58-72`）是否被任何编译路径实例化、是否会导致编译错误或运行错误，未验证；前向 kernel 使用 `mc_apply_dropout`，但不能据此断言仓库内无其他调用者。
- **关联卡**：[flashattn-maca-bwd-causal-and-splitkv-scheduling.md](flashattn-maca-bwd-causal-and-splitkv-scheduling.md)（bwd 与 split-KV 调度）、[maca-async-copy-barrier-and-schedbound-mechanics.md](maca-async-copy-barrier-and-schedbound-mechanics.md)（`barrier_gvm`/`schedbound` 机制）、[mctlass-maca-cp-async-swizzle-and-epilogue.md](mctlass-maca-cp-async-swizzle-and-epilogue.md)（cp.async/swizzle 布局）、[c500.md](../../../metax/hardware/guides/c500.md)、[cross-chip-arch-constraints-and-macro-dispatch.md](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。
