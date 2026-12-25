---
type: Operator
title: 'C550 GDN Prefill 融合预处理与紧凑 Ragged Grid 合约：conv4 BF16 RNE、pad_slot_id 语义与 QSL 扫描'
description: 'GDN prefill 融合预处理（conv4+SiLU+QKV split+q/k L2Norm）的数值/布局合约与紧凑 ragged grid：逐积 BF16 RNE、_silu_fast 3 次 Newton、conv_states [slots,4096,3]、stride 6144/6176 与 16B 对齐、pad_slot_id=0 静默跳过 seq 0 quirk、QSL 扫描消融（1.1795/1.1204x）与 full30 1.0170x；sglang/mcoplib 公开源码核对，draft。'
tags:
- task.implementation
- task.optimization
- task.validation
- topic.operators
- topic.attention
- topic.precision
- topic.graph_execution
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
local_only: true
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
aliases:
- c550-gdn-prefill-fused-preproc
- gdn-conv4-bf16-rne
- gdn-compact-ragged-grid
- gdn-conv-states-shift-layout
- gdn-pad-slot-id-zero-quirk
- gdn-qsl-cumsum-scan
- gdn-prefill-compact-grid-ratio
- conv-split-l2norm-kernel
sources:
- key: exp10-gdn
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/10_gdn_prefill_compact_grid.md#L1-L55
  locator: 10_gdn_prefill_compact_grid.md
  role: evidence
- key: exp-summary-gdn
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/SUMMARY.md#L87-L87
  locator: SUMMARY.md
  role: reference
- key: mc-conv-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_causal_conv1d_fwd.py#L24-L120
  locator: mcoplib/triton_causal_conv1d_fwd.py
  role: implementation
- key: mc-conv-math
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_causal_conv1d_fwd.py#L340-L385
  locator: mcoplib/triton_causal_conv1d_fwd.py
  role: implementation
- key: mc-conv-fn
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_causal_conv1d_fwd.py#L520-L916
  locator: mcoplib/triton_causal_conv1d_fwd.py
  role: implementation
- key: sg-conv-cuh
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh#L190-L575
  locator: python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh
  role: implementation
- key: sg-gdn-proj
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/triton_gdn_fused_proj.py#L20-L460
  locator: python/sglang/kernels/ops/attention/triton_gdn_fused_proj.py
  role: implementation
- key: sg-gdn-proj-split
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/triton_gdn_fused_proj.py#L541-L735
  locator: python/sglang/kernels/ops/attention/triton_gdn_fused_proj.py
  role: implementation
- key: sg-fla-chunk
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/fla/chunk.py#L100-L135
  locator: python/sglang/kernels/ops/attention/fla/chunk.py
  role: implementation
- key: sg-kda-decode
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/attention/kda_fused_decode.cuh#L925-L1000
  locator: python/sglang/kernels/jit/csrc/attention/kda_fused_decode.cuh
  role: implementation
- key: sg-gdn-backend
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/linear/gdn_backend.py#L1027-L1080
  locator: python/sglang/srt/layers/attention/linear/gdn_backend.py
  role: implementation
- key: sg-qsl-cumsum
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/hybrid_linear_attn_backend.py#L478-L492
  locator: python/sglang/srt/layers/attention/hybrid_linear_attn_backend.py
  role: implementation
contracts:
- id: gdn-prefill-preproc-numeric
  operator: gdn_prefill_preproc_candidate
  match: {dtype: bf16, x_layout: '[4096,T] channel-major stride(1)=6144|6176', weight: '[4096,4] contiguous', head_dims: {q: 128, k: 128, v: 128}, activation: silu, l2norm_eps: 1e-6}
  pending: ['C550 上机独立复测逐积 BF16 RNE / _silu_fast 与部署基线逐位一致']
  boundary: 'BF16、16B 对齐、bias=None、activation∈{silu,swish}、head_dim 全 128 且 HG∈{1,2,4}；否则 _baseline_chain'
  semantics: 'conv4 每乘积先 BF16 RNE 再 FP32 累加；_silu_fast(3 Newton)；BF16 cast；q/k L2Norm(rsqrt)；v 原样'
  variants: [gdn-prefill-mctriton-fused, gdn-gdn-proj-sglang]
  evidence: [exp10-gdn, sg-gdn-proj, mc-conv-math, sg-fla-chunk]
- id: gdn-conv-state-shift
  operator: conv_states_update
  match: {shape: '[slots,dim,3]', state_len: 3, dtype: bf16, pad_slot_id: '-1 default'}
  pending: ['0 长度序列与混合 1-token decode 行的 compact QSL 不变式复测']
  boundary: 'chunk 0 更新 3 列并读 has_initial_state；chunk>0 从 x 前 3 token 取窗口；cache_indices 可含哨兵'
  semantics: '移位寄存器保存最近 3 个原始输入 x；state base = STATES + coord*(4096*3) + ch_off*3'
  variants: [gdn-conv-mcoplib-triton, gdn-conv-sglang-jit]
  evidence: [exp10-gdn, sg-kda-decode, sg-conv-cuh, mc-conv-fn]
- id: gdn-pad-slot-id
  operator: causal_conv1d_pad_slot
  match: {pad_slot_id: 'int; production default -1', idx_seq_check: 'if idx_seq == pad_slot_id: return', coord_check: 'if coord == pad_slot_id: return'}
  pending: ['pad_slot_id=0 若真实出现须移除 idx_seq 层检查并补回归']
  boundary: '连续批处理 conv/compact 内核共享早退规则；公开 sglang/mcoplib 与内部融合内核一致'
  semantics: 'idx_seq 是 program id 序列号；coord 是 cache_indices 查表 slot；均以 pad_slot_id 为哨兵'
  variants: [gdn-conv-mcoplib-triton, gdn-conv-sglang-jit, gdn-prefill-mctriton-fused]
  evidence: [exp10-gdn, mc-conv-kernel, sg-conv-cuh]
- id: gdn-compact-ragged-grid
  operator: conv_split_l2norm_compact_kernel
  match: {nseq: '> 1', grid_chunk_first: true, skew_ratio: 'chunk_blocks*nseq > 1.05*total_blocks', BM: 32, tg: 16}
  pending: ['动态长度 prefill 的 CUDA Graph 捕获未声明（eager；仅 warm replay 与 cold fail-closed）', 'reverse mapping 消融未测']
  boundary: '仅 _COMPACT_ENABLED、nseq>1、GRID_CHUNK_FIRST 且 skew>阈值时 compact；uniform 与 N=1 保持矩形'
  semantics: 'seq-major block：grid=(total_blocks,tg,1)，runtime num_seqs do_not_specialize 的 QSL 扫描定位 (idx_seq,chunk_offset)'
  variants: [gdn-prefill-compact-scan, gdn-prefill-mctriton-fused]
  evidence: [exp10-gdn, sg-gdn-proj-split, sg-gdn-proj]
variants:
- id: gdn-prefill-mctriton-fused
  contract: gdn-prefill-preproc-numeric
  repository: sglang-v26-internal
  source_commit: null
  code_path: python/sglang/kernels/ops/attention/fla/gdn_prefill_fused_preproc_opt.py
  backend: mctriton
  language: triton
  applicability: {chips: [c550], dtypes: [bf16], production_geometry: 'Hg=8, HV=16, dim=4096, BM=32, tg=16, HG=2'}
  correctness: {status: internal_reported}
  performance: {status: measured_internal, claims: ['mixed/skew wall geo 1.1618x AB1 / 1.1587x AB2', 'chain30 1.1831x / 1.1793x；full30 1.0170x / 1.0112x']}
  selection: {status: chosen_route, notes: 'MCTlassEx/Base 无 conv4+SiLU+BF16-round+L2Norm 融合原语'}
  evidence: [exp10-gdn, exp-summary-gdn]
- id: gdn-prefill-compact-scan
  contract: gdn-compact-ragged-grid
  repository: sglang-v26-internal
  source_commit: null
  code_path: gdn_compact_grid_candidate.py
  backend: mctriton
  language: triton
  applicability: {chips: [c550], shapes: ['N>1 ragged/skewed prefill, BM=32, stride 6144/6176']}
  correctness: {status: internal_reported}
  performance: {status: measured_internal, claims: ['scan_default 1.1795x; scan_loop 1.1204x; scan_static 1.1338x; off_rect 0.9997x', 'mixed_p1024_d15 2.1759x; graph-replay 纯内核 1.000']}
  selection: {status: chosen_default, notes: 'Option A scan（runtime num_seqs + 16-seq 向量块 + N<=2 快速路径）'}
  evidence: [exp10-gdn]
- id: gdn-conv-mcoplib-triton
  contract: gdn-conv-state-shift
  repository: mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: mcoplib/triton_causal_conv1d_fwd.py
  backend: maca
  language: triton
  applicability: {chips: [c500, c550, c600u], dtypes: [bf16, fp16, fp32], shapes: ['x (dim,cu_seqlen) channel-last；conv_states (num_slots,dim,width-1)', 'xcore1000/1008: <=32 BM8/BN256/nw4；dim24576&<=64 BM16/BN256/nw2；长 prefill BM32/BN512/nw4']}
  correctness: {status: source_reported}
  performance: {status: source_reported}
  selection: {status: reference}
  evidence: [mc-conv-kernel, mc-conv-math, mc-conv-fn]
- id: gdn-conv-sglang-jit
  contract: gdn-conv-state-shift
  repository: sglang
  source_commit: 1c1ca8ba367ba7ff3032870c30fd197926164d1f
  code_path: python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh
  backend: jit
  language: cuda-cpp
  applicability: {chips: [c500, c550, c600u], dtypes: [bf16, fp16, fp32], shapes: ['weight (dim,width) width 2..4；conv_states (num_slots,dim,state_len)']}
  correctness: {status: source_reported, notes: '注释声明 device kernel 与 AOT 版 bit-identical；pad_slot_id prefill/update 均早退'}
  performance: {status: unmeasured}
  selection: {status: reference}
  evidence: [sg-conv-cuh]
- id: gdn-gdn-proj-sglang
  contract: gdn-prefill-preproc-numeric
  repository: sglang
  source_commit: 1c1ca8ba367ba7ff3032870c30fd197926164d1f
  code_path: python/sglang/kernels/ops/attention/triton_gdn_fused_proj.py
  backend: triton
  language: triton
  applicability: {chips: [c500, c550, c600u], shapes: ['QKVZ/BA unpack + indexed Conv1D decode update', 'fused_qkv_split_gdn_prefill: [T,qkv_dim] -> q/k/v [1,T,H,128]']}
  correctness: {status: source_reported, notes: 'decode 注释保留 causal_conv1d_triton 操作数类型/顺序；valid_slot 把越界 slot 当 padding'}
  performance: {status: unmeasured}
  selection: {status: reference}
  evidence: [sg-gdn-proj, sg-gdn-proj-split]
claims:
- id: conv4-bf16-rne-and-silu
  kind: code
  section: 数值与布局合约：conv4 逐积 BF16 RNE、_silu_fast、split 与 Q/K L2Norm
  scope:
    platforms:
    - c550
  evidence:
  - exp10-gdn
  - exp-summary-gdn
  - sg-gdn-proj
  - mc-conv-math
  - sg-fla-chunk
  locator: sglang/python/sglang/kernels/ops/attention/triton_gdn_fused_proj.py
  note: '内部 C550：conv4 每乘积先 _round_bf16_bits（RNE: (b+0x7FFF+lsb)&-65536）再 FP32 累加；_silu_fast 用 16*ln2/2^-16/3 Newton；q/k L2Norm rsqrt(var+eps) 与除法差 <=1 BF16 ULP；公开 triton_gdn_fused_proj.py 保操作数顺序，chunk.py 在 chunk 前调 l2norm_fwd。'
- id: conv-state-shift-layout
  kind: code
  section: conv_states [slots,4096,3] 移位布局与 stride 6144/6176/16B 对齐
  scope:
    platforms:
    - c550
  evidence:
  - exp10-gdn
  - sg-kda-decode
  - sg-conv-cuh
  - mc-conv-fn
  - sg-gdn-backend
  locator: python/sglang/kernels/jit/csrc/attention/kda_fused_decode.cuh
  note: '内部 C550 生产 conv_states [slots,4096,3] BF16 contiguous（stride 6144/6176，8 元素对齐、16B）；公开 kda_fused_decode.cuh {Slots_,3,3*kSeg} strides {-1,-1,1} 与 causal_conv1d.cuh (num_slots,dim,state_len) 交叉核对；chunk 0 更新 3 列，chunk>0 从 x 前 3 token 取种子。'
- id: pad-slot-id-zero-quirk
  kind: code
  section: pad_slot_id 语义与 0 值静默跳过 seq 0 quirk
  scope:
    platforms:
    - c550
  evidence:
  - exp10-gdn
  - mc-conv-kernel
  - sg-conv-cuh
  - sg-gdn-proj
  locator: mcoplib/mcoplib/triton_causal_conv1d_fwd.py
  note: '公开 mcoplib triton_causal_conv1d_fwd.py:83 与 sglang causal_conv1d_triton.py:93 都有 if idx_seq == pad_slot_id: return；默认 -1 惰性，传 0 时 seq 0 被静默跳过。coord==pad_slot_id 与 valid_slot 掩码 state 读写；sglang JIT cuh 在 prefill/update 同样早退。'
- id: compact-grid-qsl-scan
  kind: experiment
  section: 紧凑 Ragged Grid 与 QSL cumsum 扫描：dispatch、消融与收益边界
  scope:
    platforms:
    - c550
  evidence:
  - exp10-gdn
  - exp-summary-gdn
  - sg-gdn-proj-split
  - sg-qsl-cumsum
  locator: sglang/python/sglang/srt/layers/attention/hybrid_linear_attn_backend.py
  note: '内部 C550：compact grid=(total_blocks,tg,1) 在 nseq>1、chunk-first 且 chunk_blocks*nseq > 1.05*total_blocks 启用；scan 向量 1.1795x vs loop 1.1204x vs static 1.1338x；mixed/skew 1.1618/1.1587x，mixed_p1024_d15 2.1759x，full30 1.0170/1.0112x；tiny 被 ~50us host 主导、graph replay 1.000。公开 hybrid_linear_attn_backend.py:478-492 核对 query_start_loc cumsum。'
- id: fallback-matrix
  kind: code
  section: Fallback 矩阵与不支持的几何/布局
  scope:
    platforms:
    - c550
  evidence:
  - exp10-gdn
  - mc-conv-fn
  - sg-gdn-proj
  - sg-fla-chunk
  locator: mcoplib/mcoplib/triton_causal_conv1d_fwd.py
  note: '内部 C550 guard 要求 head_dim 全 128、HG 可整除再被 cap=2 截断、BF16、bias=None、x stride(0)=1 且 stride(1)>=dim 且 &7==0、conv_states [>0,dim,3] contiguous、QSL int32、16B 对齐；任一不满足回 _baseline_chain，43 负向全 fallback；seq_lens_cpu=None 复现部署 TypeError 且不增 D2H。'
---

# C550 GDN Prefill 融合预处理与紧凑 Ragged Grid 合约：conv4 BF16 RNE、pad_slot_id 语义与 QSL 扫描

## 适用边界与核心结论

本卡覆盖 GDN prefill 前置链在 MetaX C550 上的**融合预处理算子**（width-4 深度卷积 → SiLU → QKV 拆分 → Q/K 行 L2Norm）与**紧凑 ragged grid**（skewed batch 上把矩形 `(chunk_blocks,tg,nseq)` 压成 `(total_blocks,tg,1)`）。公开源码锚点来自 `sglang@1c1ca8ba` 与 `mcoplib@39511c53`；C550 部署/实测细节来自受限经验材料（`local_only`、`verify.unverified`）。相关卡：[linear-attention](linear-attention.md)、[maca-linear-attention-gdn-kda-and-mamba-kernels](../optimizations/maca-linear-attention-gdn-kda-and-mamba-kernels.md)、[dispatch-cost-model](../optimizations/dispatch-cost-model.md)。

- **数值等价钉在三个细节**：① conv4 **每个乘积**先 BF16 RNE 再 FP32 累加；② `_silu_fast` 是溢出安全 3 次 Newton 倒数；③ Q/K 行 L2Norm 用 `rsqrt(var+eps)`（`eps=1e-6`），与除法基线差 ≤1 BF16 ULP。
- **`conv_states` 是 `[slots,4096,3]` 的原始输入移位寄存器**：chunk 0 读 `has_initial_state` 并按 `valid_slot` 原地更新；chunk>0 从 `x` 前 3 token 取种子。生产 stride `6144`/`6176`，要求 8 元素对齐与 16B 指针。
- **`pad_slot_id=0` 会静默跳过 `seq 0`**：首行 `if idx_seq == pad_slot_id: return`；默认 `-1` 无害，配成 0 时 `program_id(0)==0` 直接返回，`seq 0` 不写 q/k/v、不更新 state。公开 `mcoplib`/`sglang` 三处实现写法相同。
- **紧凑网格只在明显 skew 时启用**：`nseq>1`、`GRID_CHUNK_FIRST`、`chunk_blocks*nseq > 1.05*total_blocks`（严格 `>`）；uniform 与 N=1 保持矩形；默认 Option A 用 runtime `num_seqs`（`do_not_specialize`）做 QSL 扫描，零新张量/零 H2D。
- **收益受下游与 host 支配**：mixed/skew 单算子 wall geomean `1.1618x/1.1587x`，`mixed_p1024_d15` `2.1759x`；chain30 `1.1831/1.1793x`；full30 仅 `1.0170/1.0112x`；tiny shape 被 ~50µs host 主导，graph-replay 纯内核 `1.000`。内部证据：correctness **136/136**、oracle 111 行 0 失败、compile 12 变体 0 spill / ≤234 regs / ≤2KB shared、graph 17/17 + cold fail-closed、43 负向 fallback、prod 最小 wall `0.9879/0.9857`。

## 数值与布局合约：conv4 逐积 BF16 RNE、_silu_fast、split 与 Q/K L2Norm

| 张量 | 形状 / 布局 | dtype | 约束 |
|---|---|---|---|
| `x` | `[4096,T]` channel-major（`mixed_qkv.transpose(0,1)`） | BF16 | `stride(0)==1`；`stride(1)=6144` 或 `6176`；`(stride(1)&7)==0`；`data_ptr()&15==0` |
| `weight` / `bias` | `[4096,4]` contiguous / 必须 `None` | BF16 | `stride()==(4,1)`；`dim==4096`；非 None 直接 fallback |
| `conv_states` | `[slots,4096,3]` contiguous | BF16 | 就地更新；`slots>0` |
| `query_start_loc` / `seq_lens_cpu` | `[N+1]` contiguous INT32 / `list[int]` 长度 N | INT32 / Python int | `N==len(seq_lens_cpu)`；QSL 为累积和；`sum<=T`、`max>0`（不要求 `sum==T`） |
| `cache_indices` / `has_initial_state` | `[N]` contiguous（可选） | INT32 / BOOL | 生产为 `state_cache_indices` 与 `extend_prefix_lens>0` |
| 输出 `q/k/v` | `q,k [1,T,8,128]`、`v [1,T,16,128]` | BF16 | 全新 contiguous；仅 3 次 `torch.empty` |

生产 head geometry：`Hg=8,Hk=8,HV=16,head_dim=128`；`_head_geometry` 先按可整除性选 `HG=4/2/1`，再被 `_HG_CAP_CONV=2` 截断为 `HG=2` → `CH=256`、`tg=16`、`DIM=4096`。每 CTA 负责一个 HG 组与 `BLOCK_M=32` tokens。

```text
per-block 映射（HG=2, CH=256, pid_hg ∈ [0,16)）
  pid_hg  0..3  -> q heads 2*pid_hg .. +1    q 偏移 pid_hg*256       token stride 1024  (L2Norm)
  pid_hg  4..7  -> k heads 2*(pid_hg-4)..+1  k 偏移 (pid_hg-4)*256   token stride 1024  (L2Norm)
  pid_hg  8..15 -> v heads 2*(pid_hg-8)..+1  v 偏移 (pid_hg-8)*256   token stride 2048  (原样)
  state base = STATES + coord*(4096*3) + ch_off*3
  weight base = W + ch_off*4 + tap*4
  x base      = X + tok*stride_x1 + ch_off
```

**conv4 逐积 BF16 RNE**（与公开 `mcoplib` conv 内核的“取 4 tap、累加、SiLU、写回”结构一致，但逐积舍入点是部署版精确契约）：

```python
def _round_bf16_bits(x):                 # RNE，留在 fp32 表达
    b = bitcast_int32(x); lsb = (b >> 16) & 1
    return bitcast_fp32((b + 0x7FFF + lsb) & -65536)

def _conv4_bits(acc0, a0, a1, a2, a3, w0, w1, w2, w3):
    acc = acc0
    acc += _round_bf16_bits(a0 * w0)
    acc += _round_bf16_bits(a1 * w1)
    acc += _round_bf16_bits(a2 * w2)
    acc += _round_bf16_bits(a3 * w3)
    return acc
```

- 部署链由独立 `causal_conv1d_triton` 产出 BF16 卷积张量，故需逐积舍入复现其顺序；公开 `sglang/python/sglang/kernels/ops/attention/triton_gdn_fused_proj.py:437` 注释也强调不强制 FP32 乘法、保留操作数类型/顺序。
- **`_silu_fast(y)`**：`OFFSET=11.090354888959125 (16*ln2)`、`INV=2^-16`；`es=exp(OFFSET-|y|)`；`neg=y<0`；`r=rcp_nr(1+es*INV, 3)`（初值 `0x7EF311C3 - bitcast(d)`，3 次 `r=r*(2-d*r)`）；输出 `where(neg, y*es*INV, y) * r`，避免大负值溢出。
- **BF16 cast + 行 L2Norm**：conv+SiLU 后先 cast 到 BF16（匹配部署 conv_out），再对 q/k 每 128 宽 head 行归一：`var=sum(x_fp32^2, axis=128)`、`rstd=rsqrt(var+eps)`（`RSQRT=True`）或 `1/sqrt(var+eps)`、`y=x*rstd`。公开 `sglang/python/sglang/kernels/ops/attention/fla/chunk.py:100-135` 在 chunk 前调 `l2norm_fwd`；融合内核把该步前移，省去未归一化 q/k 中间张量。
- **`_preserve_zero_sign`**：MACA 上 `num_warps=1` 的负 SiLU 下溢会把 `-0.0` 规范化成 `+0.0`，部署基线（`num_warps=4`）保留 `-0.0`；对原始可观测输出（v 与 `NORM_QK=False`）把输入 `y_in` 符号位 OR 回恰好为 0 的结果。`x.stride(1)` 作为 `STRIDE_X_TOKEN` constexpr（6144/6176），全部 head group 共用；`SLOTS_T=1`；plan key 含 stride、geometry、init/cache/norm flags、BM/warps/stages/style/rsqrt/chunk_first。

## conv_states [slots,4096,3] 移位布局与 stride 6144/6176/16B 对齐

公开源码对三维布局有直接契约：

- `sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh:540-575`：`conv_states` 可选 `(num_slots, dim, state_len)`，写回每条序列末尾 `width-1` 个 tap；`cache_indices` 指定 slot；`pad_slot_id` 命中即跳过。
- `sglang/python/sglang/kernels/jit/csrc/attention/kda_fused_decode.cuh:925-1000`：`TensorMatcher({Slots_, 3, 3*kSeg}).with_dtype<bf16_t>().with_strides({-1, -1, 1})`，即 `[slots,3,conv_dim]` 内层 dim 连续、slot pitch 任意。GDN 生产把 `dim=4096` 放中轴形成 `[slots,4096,3]` contiguous；融合内核对此有硬校验，其余形状 fallback。
- `sglang/python/sglang/srt/layers/attention/linear/gdn_backend.py:1027-1080`：state pool 非连续时先 `conv_states[cache_indices].contiguous()` gather，并把 `state_cache_indices` 设为 `arange(N)`，执行后 scatter 回原 pool；prefill 传给融合预处理的就是 `conv_states_contig` 与 `state_cache_indices`。

| 阶段（`state_len=3`） | 行为 |
|---|---|
| `chunk_offset==0` 且 `has_initial_state[idx_seq]=True` | 读 `conv_states[coord]` 3 列作前序种子（最旧 tap 为 `col2`，最新为 `col0`）；参与本块卷积后更新 state |
| `chunk_offset==0` 且无初始 state | 3 列视为 0，不读旧 state |
| chunk 0 更新 | 取本序列最后 3 个输入 token（`seqlen>=3`）或把旧 state 左移再补 `x` 前段（`seqlen<3`）写入 3 列；**写入的是原始 x，不是 conv 输出** |
| `chunk_offset>0` | 直接从 `x` 的 `token_offset-1/-2/-3` 读前序 token，不访问 `conv_states`；只有 chunk 0 写 state |
| 零长度序列 | `seqlen=0` → `segment_len<=0` 提前 return；state/输出不动；compact 贡献 0 block |

**对齐与 stride 门禁**：`x` 为 channel-major，`stride(0)==1`，`stride(1)` 真实 pitch 为 `6144`/`6176`，要求 `(stride_x1&7)==0` 且 `data_ptr()&15==0`；`weight` `[4096,4]` `stride()==(4,1)`；`conv_states`/`query_start_loc`/`cache_indices`/`has_initial_state` 均连续且 16B 对齐。任一不满足**不报错**，而是回 `_baseline_chain`（staged conv → split → 2×l2norm）。公开 `mcoplib/mcoplib/triton_causal_conv1d_fwd.py:796-916` 的 C500 几何可作对照：xcore1000/1008（`backend=="maca" and arch==80`）下 `max_seq<=32` 用 `BM8/BN256/nw4`、`dim==24576 & <=64` 用 `BM16/BN256/nw2`、长 prefill 用 `BM32/BN512/nw4`，其余 `BM32/BN512/nw2`；它是独立 conv kernel，融合预处理则是 `BM32/nw1/STYLE=2` 组合。

## pad_slot_id 语义与 0 值静默跳过 seq 0 quirk

**公开源码的同一早退模式**（三处独立实现一致）：

- `mcoplib/mcoplib/triton_causal_conv1d_fwd.py:83`：`if idx_seq == pad_slot_id: return`；`:108-109` 再查 `conv_state_batch_coord == pad_slot_id`。
- `sglang/python/sglang/kernels/ops/mamba/causal_conv1d_triton.py:93`：同样 `idx_seq == pad_slot_id` 早退；`:121` 查 `conv_state_batch_coord == pad_slot_id`。
- `sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh:204-206`：`cache_index == params.pad_slot_id` 早退；update 内核 `:432-434` 同样检查。
- 内部 v26 融合内核 `:604` 与 `:620-623` 两层检查完全保留，并加 `valid_slot=(0<=coord<num_cache_lines)`；公开 `sglang/python/sglang/kernels/ops/attention/triton_gdn_fused_proj.py:413-416` 的 decode 融合内核也把越界 slot 当 padding：`(state_slot != PAD_SLOT_ID) & (state_slot >= 0) & (state_slot < NUM_STATE_SLOTS)`。

| 变量 | 含义 | 生产取值 | `pad_slot_id=0` 时后果 |
|---|---|---|---|
| `idx_seq` | program id 序列编号 0..N-1 | 0..N-1 | **seq 0 全部 CTA 提前 return**：q/k/v 不写、state 不更新 → 静默丢数据 |
| `coord` | `cache_indices[idx_seq]` 的 state slot | 恒等或带哨兵 | 正常掩码：slot 0 被视为 padding，state 读写被掩码 |
| `valid_slot` | `0 <= coord < num_cache_lines` | 正常 True | 防负值/越界 `cache_indices` 写坏 state |

- **默认 `-1` 安全**：`PAD_SLOT_ID=-1`（`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:8`；`gdn_backend.forward_extend` 不传参）；program id 非负，`idx_seq==-1` 永假，只有 `coord==-1` 的哨兵行跳过。
- **不要把默认值改成 0 来“支持 slot 0”**：若调度确会传 0，必须移除 `idx_seq` 层检查（只留 `coord` 检查）并补回归；内部 C550 用 `pad_slot_id=0` 对照行验证部署版同样有此 quirk，融合候选保持逐位一致（保留 bug 对齐基线，不是修复）。`has_initial_state` 的混合 1-token decode 行（prefix>0）走 chunk-0 读初态+更新 state，compact 须为其分配恰好一个 block。

## 紧凑 Ragged Grid 与 QSL cumsum 扫描：dispatch、消融与收益边界

**矩形网格的问题**：部署 `grid=(chunk_blocks,tg,N)`，`chunk_blocks=ceil(max_seq/BM)`。batch 内一条长序列 + 若干短序列时，短序列绝大多数 CTA 在 `segment_len<=0` 空转；C550 上稀疏活跃 CTA 还按 8-DPC mod-8 聚集到少数 DPC（见 [maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)），尾部空 CTA 代价为 `chunk_blocks*N - total_blocks`。

```text
nseq = len(seq_lens_cpu); BM = 32
chunk_blocks = ceil(max_seq / BM)
total_blocks = sum_i ceil(len_i / BM)              # 纯 Python int，零 tensor op
compact iff _COMPACT_ENABLED and nseq > 1 and GRID_CHUNK_FIRST
            and chunk_blocks * nseq > 1.05 * total_blocks          # 默认 min ratio 1.05，严格 >
compact   grid = (total_blocks, tg, 1)             # 3-tuple 直传 C launcher
rect      grid = (chunk_blocks, tg, nseq)          # 部署几何不变

compact kernel 内定位（seq-major blocks，零长度 seq 占 0 block）：
  Option A default scan:  runtime num_seqs (do_not_specialize)
                          16-seq 向量 QSL 扫描块 + N<=2 标量快速路径；一个编译变体覆盖所有 N
  scan_loop   (消融):     runtime 标量循环
  scan_static (消融):     num_seqs constexpr（按 N 特化）
  Option B table/table_reuse (消融): host 建 (total_blocks,2) int32 block table
                          table 每次计建表+H2D；table_reuse 按 (dev,lens tuple,BM) 缓存
```

- **阈值边界**：`ratio=chunk_blocks*nseq/total_blocks`；ratio=1.05 精确走矩形，1.06 走 compact（严格 `>`）。零长度序列不增加 `total_blocks` 但抬高 ratio；`max_seq<=0` 在 guard 直接 fallback。
- **host-only 分派**：`nseq`/`max_seq`/`total_blocks` 全部来自 `seq_lens_cpu`（scheduler 已有 Python list），无 `.item()`/D2H/新 tensor；compact plan key 含 variant kind、`COMPACT_TABLE`、`SCAN_STYLE`、`NUM_SEQS_STATIC`、stride、geometry、init/cache/norm flags、BM/warps/stages/style/rsqrt；launch 元数据由 `_CONV_STATIC_CACHE` 缓存。
- **Prewarm**：部署只 warm N=1（T=4/512，双 stride）；候选扩展为 N=1 矩形 + mixed N=2/5/16 compact（小 T / 8k，init1/c1 与 init0/c0，双 stride），实测 6 变体 9.62s。`_launch_or_compile` 在 CUDA Graph 捕获期拒绝首次编译，故 compact 变体必须提前 warm；compact 路由标签含 `compact_{mode}_{route_cfg}_hg{hg}_{norm|nonorm}_init{0|1}_c{0|1}_dl{0|1}`，guard miss 为 `fallback`。

| 消融配置 | target wall geo | target event geo | bitwise parity |
|---|---:|---:|---|
| `off_rect`（关闭 compact） | 0.9997 | 0.9996 | True |
| `scan_default_min1.05`（向量扫描默认） | **1.1795** | 1.1810 | True |
| `scan_loop_min1.05`（标量循环） | 1.1204 | 1.1231 | True |
| `scan_static_min1.05`（按 N constexpr） | 1.1338 | 1.1352 | True |

| 正式指标（AB1 / AB2） | 数值 |
|---|---|
| mixed/skew 单算子 wall geomean（21 行） | 1.1618x / 1.1587x（event 1.1634x / 1.1602x） |
| `mixed_p1024_d15` / `mixed_p8192_d15` / `mixed_p32768_d15` | 2.1759x / 1.2510x / 1.3140x（AB1）；`p1024_d15_p6176` 2.1050x；`pure_p1024` 1.1096x |
| `chain30` / `full30` wall geomean | 1.1831/1.1793x；1.0170/1.0112x（`mixed8192_d15_fp16` 45.052→42.536ms，+2.516ms） |
| prod 最小 wall | 0.9879 / 0.9857（prod 行 <0.98 为 0） |

- **`full30` 只有 ~1.01x**：完整链含 preproc+gating+cumsum+intra/chunk_h/chunk_o+norm，下游逐位不变；`full30` D15 绝对值省 ~2.5ms，比例被摊薄；`chain30`（仅 preproc）才 ~1.18x。
- **tiny shape 的 host 地板**：`pure_T8192` 类小行被约 50µs Python/ATen wrapper 主导（tiny base 50.39µs / cand 51.35µs）；静态 launch 缓存后 `pure_p1024` wall 1.1096x，而 **graph-replay 纯内核 1.000**（65.5→65.6µs）。评估 compact 应同时报 graph-replay 与 host 对照（见 [c550-kernel-and-serving-benchmark-noise-and-attribution](../../../metax/maca/guides/c550-kernel-and-serving-benchmark-noise-and-attribution.md)）。
- **QSL cumsum 对照**：`sglang/python/sglang/srt/layers/attention/hybrid_linear_attn_backend.py:478-492` 用 `query_start_loc[1:] = torch.cumsum(extend_seq_lens[:-1], dim=0)`；紧凑内核把 QSL 扫描融进 preproc（16-seq 向量桶）以消除独立 launch。

## Fallback 矩阵与不支持的几何/布局

`_conv_split_check` 只放行窄生产/对照形状；任一不满足返回 `None` → `_baseline_chain`（精确部署链），**绝不做静默降精度或隐式 D2H**：

| 维度 | 放行条件 | 不满足时 |
|---|---|---|
| kwargs / validate_data / bias / activation / eps | 无额外 kwargs、`validate_data=False`、`bias is None`；`silu`/`swish` 或 truthy bool；严格 bool `use_qk_l2norm_in_kernel`；finite `l2norm_eps` | fallback（保留 TypeError 语义） |
| head dims / counts | 所有 head_dim==128；head count>0；选 HG=4/2/1 再按 `_HG_CAP_CONV`（默认 2）截断 | **head_dim=64** 或其它非 128 直接 fallback |
| dtype / device / 布局 / 对齐 | x/weight/conv_states 全 BF16 且同 device、`dev.index==current_device`；`x` `[4096,T]` `stride(0)==1`、`stride(1)>=dim`、`(stride_x1&7)==0`；`weight stride (4,1)`；全部 `data_ptr()&15==0` | FP16/FP32/跨卡/非 channel-major/非 8 元素对齐/row-major/未对齐 → fallback（部分 FP16/FP32 在部署链本身报 CompilationError，候选复现同异常） |
| `conv_states` / QSL | `[>0,dim,3]` contiguous BF16；QSL 1D contiguous INT32 | 错 shape/非连续/int64 → fallback |
| `seq_lens_cpu` | list/tuple 非空、严格 Python int `>=0`、`len==qsl.shape[0]-1`、`sum<=T`、`max>0` | `None`（gpu_only）、长度不符、`sum>T`、`max<=0` → fallback；`None` 复现部署 `max(seq_lens_cpu)` TypeError，不增 D2H |
| `cache_indices` / `has_initial_state` / `pad_slot_id` | 可选 1D contiguous INT32/BOOL 长度 `nseq`；`type(pad_slot_id) is int` | 错类型/长度 → fallback |
| compact / non-MACA | compact 仅 `_COMPACT_ENABLED`、N>1、chunk-first、ratio>1.05；non-MACA 走 `causal_conv1d_fn`+split | 任意 miss → 精确 baseline chain；43/43 负向 |

- **公开实现分流**：`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:619-916`（width≠4 或 conv_states 为 None 走通用 `causal_conv1d_fn`）；`sglang/python/sglang/kernels/ops/attention/triton_gdn_fused_proj.py:541-638`（width∈[2,4]、dtype 匹配、activation∈{None,silu,swish}、末维连续）；`sglang/python/sglang/kernels/ops/attention/fla/chunk.py:100-135`（`cu_seqlens` 组装 `chunk_indices`，按开关调 `l2norm_fwd`）。
- **图/流与正确性**：当前 stream；无 `.cpu/.item/.tolist/synchronize`、无 stream 切换与 copy/transpose；timed `_conv_split_run` 仅 3 次 `torch.empty`；cold CUDA Graph 捕获在首次编译处 `RuntimeError`，warm capture/replay 17/17 逐位一致。136 行全通过（compact 71 / rect 41 / fallback 24）；112 fast 行验证 compact block 多重集==矩形非空 block 集且 grid==`(total_blocks,tg,1)`；8 个部署抛错行候选抛相同异常。

## 源码与实践证据

| 事实 | 公开源码锚点（固定快照） | 内部经验锚点 | 级别 |
|---|---|---|---|
| conv4 累加/SiLU 结构与 C500 launch | `mcoplib/mcoplib/triton_causal_conv1d_fwd.py:340-385`、`:520-617`、`:796-916` | `10` §4.1（逐积 BF16 RNE、`_silu_fast`） | 公开源码 + C550 实测 |
| decode 投影+conv 融合、QKV split、pad 检查 | `sglang/python/sglang/kernels/ops/attention/triton_gdn_fused_proj.py:20-106`、`:363-460`、`:541-735` | `10` §1/§4.1 | 公开源码 |
| `conv_states` 布局与文档 | `sglang/python/sglang/kernels/jit/csrc/attention/kda_fused_decode.cuh:925-1000`、`sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh:540-575` | `10` §2-2/§4.1（`[slots,4096,3]`） | 公开源码 + C550 实测 |
| `pad_slot_id` 双检查 quirk | `mcoplib/mcoplib/triton_causal_conv1d_fwd.py:83`、`sglang/python/sglang/kernels/ops/mamba/causal_conv1d_triton.py:93`、`sglang/python/sglang/kernels/jit/csrc/mamba/causal_conv1d.cuh:204-206` | `10` §2（`pad_slot_id=0` quirk） | 公开源码 + C550 实测 |
| Q/K L2Norm 与 state gather | `sglang/python/sglang/kernels/ops/attention/fla/chunk.py:100-135`、`sglang/python/sglang/srt/layers/attention/linear/gdn_backend.py:1027-1080` | `10` §4.1（`_norm_rows_bf16`、rsqrt） | 公开源码 + C550 实测 |
| QSL `torch.cumsum` | `sglang/python/sglang/srt/layers/attention/hybrid_linear_attn_backend.py:478-492` | `10` §2-3/§4.1（16-seq 扫描） | 公开源码 + C550 实测 |
| compact dispatch/消融/正式数字、正确性、graph/compile | —（v26 私有候选） | `10` §1/§2/§4.1、`SUMMARY` §3.1-6/§4 | 内部 C550 实测（待复测） |

## 陷阱与 Trick 五问

| 问题 | 现象 | 根因 | 修复 / Trick | 验证 |
|---|---|---|---|---|
| 为什么不能 FP32 卷积后只舍入一次？ | 与部署基线 1 ULP 或更差 | 部署 conv 输出落 BF16；融合必须复现逐积 RNE | `_round_bf16_bits` 对每个 `a*w` 单独舍入再 FP32 累加；保 `_silu_fast` 原式 | 136/136 行，124 非异常行 bitwise 0 diff |
| `pad_slot_id=0` 为何少算一行？ | seq 0 的 q/k/v 未写、state 未更新且不报错 | 首行 `if idx_seq == pad_slot_id: return`，program id 0 被误当 padding | 保持默认 `-1`；若确需 0，移除 `idx_seq` 检查并补回归 | 内部 `pad_slot_id=0` 对照行 bitwise 一致 |
| head_dim=64 / 非对齐 stride 为何慢？ | route=fallback | guard 仅放行 head_dim=128、BF16、16B 对齐、8 元素 pitch | 不放宽 guard；修布局或走 staged 链；用 route 字段统计 fast/fallback | 43 负向 fallback；edge route 正确 |
| 均匀 batch 为什么无收益？ | ratio≈1.0，多一次 host 判断 | 均匀 batch 矩形本无空 CTA；阈值严格 `>` 挡住 | 保持 `min_ratio=1.05`，仅明显 skew 启用；N=1 永远矩形 | `off_rect` 0.9997；ratio 边界检查 |
| 30 层端到端为何只 1.01x？ | 单算子 1.16x、chain30 1.18x、full30 1.017x | 下游 chunk-scan/norm 占比大；tiny 被 ~50µs host 支配 | 分三档报告（算子/chain30/full30）+ graph-replay 纯内核对照 | full30 1.0170/1.0112；graph-replay 1.000 |

## 未决问题与验证边界

- C550 数值/性能全部来自内部受限经验材料（`c550-operator-experience-20261224`），**未由本知识仓在物理 C550 上独立复跑**；接入前需复测逐积 BF16 RNE/`_silu_fast`、compact block 多重集、warm graph 回放与 cold fail-closed。
- 公开 `sglang@1c1ca8ba` 不含 v26 的 `gdn_prefill_fused_preproc_opt.py`；本卡以公开 `mcoplib`/`sglang` 源码交叉核对布局、pad_slot_id、L2Norm 与 state gather，融合内核逐行差异未独立审计。
- 动态长度 prefill 的 CUDA Graph 捕获**未声明**（prefill eager）；只验证 warm capture/replay 与 cold capture fail-closed。reverse mapping 与 Option B block table 消融未测（默认 Option A 零新张量）。
- 非 C550/MACA、非 BF16/非 128 head_dim、非连续状态池未验证；`gpu_only`（`seq_lens_cpu=None`）保持部署 TypeError，不引入 D2H。完整 30 层链收益受下游 kernel 支配（`full30` 1.0170/1.0112x），下游改动后比例需重测；生产 floor 0.98 与 fallback 行应分开统计。
