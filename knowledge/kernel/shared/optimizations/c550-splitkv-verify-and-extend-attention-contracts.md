---
type: Optimization
title: 'C550 Split-KV Verify Wave Policy 与 Extend-Attention 分组 Online-Softmax 契约'
description: C550-PL EAGLE topk=1 verify 的 int64 最小 chunk 二分（sum min(ceil(tiles/c),BUDGET)<=BUDGET、候选含 lo/hi、不可行返回 hi、漏 hi 致 bs=12 97 vs 96 与 max_abs=2.96875/rel_l2=0.7037）、Att_Out/Att_Lse workspace/槽位/缓存/31 参数 ABI、padded kv_indices 与 8,388,608 pool 边界；C550 extend-attention 的 BF16 GQA 8Q/1KV、D=256、page=1 NHD、INT32/INT64 kv_indices、515,470 pool、sm_scale=0.0625；GROUP=8..128 分组 online-softmax 包络（G64 1.1125x/0.00120、G128 1.1147x/0.00138、nomax 1.144x 但 rel_l2=0.003138>0.003 被拒）与 tl.range(loop_unroll_factor=1) 零 spill。
tags:
- task.optimization
- task.validation
- task.debugging
- topic.attention
- topic.kv_cache
- topic.operators
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
local_only: true
verification:
  level: unverified
  method: none
  scope_checked: true
  summary: wave policy/hi 缺陷、C550 extend 契约、GROUP=8..128 包络与 NO-GO 数字来自内部 C550 算子调优经验档案，并对照公开 sglang extend_attention/verify_splitkv 入口核对；C550 数值未由本仓在物理硬件上重跑。
sources:
- key: exp-extend-p90
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/03_extend_attention_long_p90.md#L8-L28
  locator: 03_extend_attention_long_p90.md
  role: reference
- key: exp-verify-splitkv
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/04_verify_splitkv.md#L7-L25
  locator: 04_verify_splitkv.md
  role: evidence
- key: exp-extend-prefix
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/05_extend_attention_long_prefix.md#L7-L33
  locator: 05_extend_attention_long_prefix.md
  role: evidence
- key: exp-splitkv-weka
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/06_verify_splitkv_weka.md#L7-L41
  locator: 06_verify_splitkv_weka.md
  role: evidence
- key: exp-weka-long
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/07_extend_attn_weka_long.md#L7-L38
  locator: 07_extend_attn_weka_long.md
  role: evidence
- key: sgl-extend-sig
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/extend_attention.py#L925-L1000
  locator: python/sglang/kernels/ops/attention/extend_attention.py
  role: implementation
- key: sgl-extend-grid
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/extend_attention.py#L480-L500
  locator: python/sglang/kernels/ops/attention/extend_attention.py
  role: implementation
- key: sgl-verify-stage1
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/verify_splitkv.py#L120-L175
  locator: python/sglang/kernels/ops/attention/verify_splitkv.py
  role: implementation
- key: sgl-verify-stage2
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/verify_splitkv.py#L279-L360
  locator: python/sglang/kernels/ops/attention/verify_splitkv.py
  role: implementation
- key: sgl-verify-handle
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/verify_splitkv.py#L654-L745
  locator: python/sglang/kernels/ops/attention/verify_splitkv.py
  role: implementation
- key: sgl-triton-backend
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/attention/triton_backend.py#L1795-L1840
  locator: python/sglang/srt/layers/attention/triton_backend.py
  role: implementation
aliases:
- c550-splitkv-verify-split-policy
- c550-extend-attention-serving-contract
- c550-grouped-online-softmax-envelope
- splitkv-policy-minimal-chunk-hi-bug
- c550-extend-attn-page1-nhd-pool
- c550-verify-splitkv-workspace-contract
- c550-online-softmax-group64-precision
- c550-splitkv-wave-budget-208
platforms:
- c550
vendor: metax
hardware_binding: vendor_specific
constraints:
- split_policy 最小 chunk 搜索必须与 Triton 设备内标量搜索逐位一致：候选含 lo 与 hi、用实际候选值收缩区间、不可行返回 hi、int64 防溢出；并行近似须通过 bs=2..64 随机差分与具体 audit 向量。
- Att_Out/Att_Lse 为固定非增长 FP32 缓冲，槽位依赖 compact split；禁止 inactive/poisoned 槽位参与 LSE 合并，active==0 必须跳过或使用中性值。
- C550 extend 服务契约由 host 元数据判定（8Q/1KV、D=256、page=1 NHD、INT32 kv_indptr/INT64 kv_indices、pool≤8,388,608、CPU lens 列表等）；不匹配或冷 capture 必须在写输出前精确 fallback。
- 精度硬门禁为 candidate-vs-baseline rel_l2 < 0.003（及冻结 max_abs 预算）；去掉 row-max/rescale 的 nomax 即使更快也不得通过。
claims:
- id: verify-split-policy-exact-search
  kind: code
  section: "Split-KV verify wave policy：int64 最小 chunk 二分"
  scope:
    platforms:
    - c550
  evidence:
  - exp-verify-splitkv
  - exp-splitkv-weka
  - sgl-verify-stage1
  - sgl-verify-handle
  locator: "04_verify_splitkv.md#L9-L13; 06_verify_splitkv_weka.md#L9-L10; sglang/kernels/ops/attention/verify_splitkv.py:120-175"
  note: "bs>1 且 avg_prefix>8192 时用设备内 per-row wave policy：BUDGET=208（resident CTA wave；bs>208 时 max(bs) 至 256），tiles_i=ceil(seqlen_i/BLOCK_N)，二分最小整数 chunk 使 sum_i min(ceil(tiles_i/chunk),BUDGET)<=BUDGET；sp_i=min(ceil(tiles_i/chunk),BUDGET)，incl=cumsum(sp)、excl=incl-sp、total_splits=sum(sp)。stage1 grid (1,1,budget)，split_gid=pid2 经唯一 hit 区间映射到行，split_id=split_gid-split_start、out_slot=split_gid；stage2 用 split_start=excl[cur_batch]、active=sp[cur_batch] 合并。候选网格须单调且含 lo（group0）与 hi（last group），用实际候选值 [previous+1,first] 缩区间，不可行 hi 返回 hi；tile 计数用 int64 与 ceil(t/c)=(t-1)/c+1。旧并行搜索漏 hi：bs=12 向量 [40513,27462,46193,86208,30093,90567,11043,56874,67899,13819,97489,47875] 上 Triton chunk=96 而旧 stage2 G=32 chunk=97，差分 64/67，audit_concrete_bs12 max_abs=2.96875/rel_l2=0.7037；修复后共享 policy（stage1 256 线程 groups 64/32/16，stage2 128 线程 groups 32/16/8）67/67 通过（bs=2..64 + 具体向量）。"
- id: workspace-and-slot-contract
  kind: code
  section: "Split-KV workspace、槽位与缓存契约"
  scope:
    platforms:
    - c550
  evidence:
  - exp-verify-splitkv
  - exp-splitkv-weka
  - exp-weka-long
  - sgl-verify-stage1
  - sgl-verify-stage2
  locator: "04_verify_splitkv.md#L9-L13; 07_extend_attn_weka_long.md#L18-L19; sglang/kernels/ops/attention/verify_splitkv.py:279-360"
  note: "workspace 为 Att_Out[budget,R,D] FP32 partial 与 Att_Lse[budget,R] FP32 natural-log LSE（公开 stage1/2 同样以 fp32 做 logsumexp 合并）；follow-up 改为固定非增长、按 (device,budget,r,d) 键控，H_Q=8/D=256 为 [208,32,256]。stage1 v6 9 runtime+8 constexpr、stage2 v6 9 runtime+9 constexpr；部署 verify_splitkv_fwd 为 30 个 extend 参数+尾随 max_bs=31 参数。configure/clear_split_workspace 必须清 _SPLIT_DISPATCH_CACHE，否则 too-small 测试残留 S=1 False，后续报 predicted_split:false、too_small.route=_fwd_kernel_splitkv exact:false、cold_capture_fail_closed:false。stage2 不读 inactive/poisoned 槽位（active==0 跳过；空 prefix 得 lse_prefix=-inf、o_prefix=0），每 CTA 只算一次 causal draft-draft 块；冷 capture 与 capture 中增长必须 fail-closed。"
- id: c550-extend-serving-contract
  kind: config
  section: "C550 extend-attention 服务契约"
  scope:
    platforms:
    - c550
  evidence:
  - exp-extend-prefix
  - exp-weka-long
  - exp-extend-p90
  - sgl-extend-sig
  - sgl-extend-grid
  locator: "05_extend_attention_long_prefix.md#L29-L32; 07_extend_attn_weka_long.md#L18-L19,34-36; sglang/kernels/ops/attention/extend_attention.py:925-1000"
  note: "生产契约：BF16 GQA 8Q/1KV、D=256、page_size=1 NHD pool [515470,1,256]（stride=(256,256,1)）、INT32 kv_indptr、INT64 kv_indices、sm_scale=0.0625（=1/sqrt(256)，公开 ABI 默认 1/sqrt(Lq)）、q/o=[total_q,8,256]、extend_seq_lens_cpu 为 Python list、max_len_extend 正整数。pool 上限 8,388,608 槽（kv_loc.to(tl.int32)、kv_base=kv_loc*256；6 条 bs3 p220k/p250k 行用确定性扩展池 661024/751024 槽并记 provenance）。AOT 覆盖路线用 cached pinned workspace（FP32 partial [S,T,8,256]+stats [S,T,8,2]，cap 1 GiB、最多 4 个 unpinned LRU）；fp16/non-contiguous/缺 CPU lens/prefix0/small-q/page!=1/int32 kv_indices/strided/sinks/logit_cap/window/xai/lse/skip/score/aux/identity/池超限均在写输出前精确 fallback。padded kv_indices（如 capacity 262144 对 actual 88768）必须用 slots_actual 写 cache、由 padded 槽位生成冻结图谱 kv_indices，不能把 padded 槽位当有效 KV 写缓存。"
- id: grouped-online-softmax-envelope
  kind: experiment
  section: "分组 online-softmax 的 GROUP=8..128 速度-精度包络"
  scope:
    platforms:
    - c550
  evidence:
  - exp-weka-long
  - sgl-extend-sig
  locator: "07_extend_attn_weka_long.md#L9-L9,21-21,36-36; sglang/kernels/ops/attention/extend_attention.py:925-1000"
  note: "每 GROUP tile 内保留逐 tile row-max，p=exp2(qk-e_max_old) 累加到未缩放 FP32 累加器，组末只做一次 acc_t*=exp2(e_max_old-gmax) 与 deno 重标定；数学等价但消除每 tile 64-fp32/thread rescale 依赖链。q8192_p114688（baseline 94.55 ms、240 regs、0 spill、32768 B）：G8 1.0691x/0.000832；G16 1.0934/0.000927；G32 1.1067/0.001049；G64 1.1125x/0.001199（选中）；G128 1.1147x/0.001380。G64 vs golden 0.002629 vs baseline vs golden 0.002543；secondary q1024_p32768 G64 1.1253x/0.001608、G128 1.1289x。static_range G2/G4 0.9562/0.8164x、spills=36/46；动态 tl.range(loop_unroll_factor=1) 0 spill。nomax_bf16 1.144x 但 rel_l2=0.003138>0.003（p0 max_abs 0.015625 亦超容差）被拒；nomax_fp32pv 1.062x/0.002603、nomax_fp16 1.0831x/0.002579、base_fp16 0.9537x 未胜。"
- id: extend-dispatch-and-measurement-limits
  kind: experiment
  section: "调度阈值、尾部与诚实 NO-GO 边界"
  scope:
    platforms:
    - c550
  evidence:
  - exp-weka-long
  - exp-extend-prefix
  - exp-extend-p90
  locator: "07_extend_attn_weka_long.md#L9-L9,21-21,35-37; 05_extend_attention_long_prefix.md#L9-L9,24-24; 03_extend_attention_long_p90.md#L22-L28"
  note: "grouped kernel 谓词：block_m==64、SPLIT_MASK、has_prefix、max_len_extend>=1024、prefix_tokens=kv_indices.shape[0]>=32768；其余保持原 _fwd_kernel_v2。WeKa 冻结 31 production+10 edge=41 行（12,553 calls/1,028 签名），AB1/AB2 long-prefix production-weighted wall=1.10818/1.10828x、全 production 1.07103x、floor 最小 production wall 0.99348，未达 1.2x 目标而诚实 NO-GO；29 变体与 roofline（84.04→93.14 TFLOP/s，1358 vs 1558 GB/s）支撑 active-bound。verify v6（D/2-split PV、BN32/ns1/nw4、stage2 dt4/bs128、31 参 ABI）58 行 production call-weighted wall 1.4525/1.4527、batched-long 1.3235/1.3294、stage1 1.3387x；AOT stage1 门禁 1.2023x/1.1658x、full-call 1.15731x，stage2 修复后 57/57 corr_ok、min 1.1186x、geomean 1.5831x；production 资格仍受 MCTlass attention 缺口阻断。"
---

# C550 Split-KV Verify Wave Policy 与 Extend-Attention 分组 Online-Softmax 契约

C550-PL 上 EAGLE `topk==1` verify 与长前缀 extend 共享 BF16 GQA 8Q/1KV、D=256、page_size=1 NHD KV pool 与“split prefix → LSE 合并”的算法骨架。最易踩坑的不是 MMA 指令，而是边界契约：verify 的 `split_policy` 必须与 Triton 设备内 int64 二分**逐位一致**（漏 `hi` 即选错 chunk/slot，输出 `max_abs=2.96875 / rel_l2=0.7037`）；workspace 槽位、padded `kv_indices`、dispatch cache 与 cold capture 必须配套；extend 的 grouped online-softmax 则是速度-精度折中（GROUP 越大越快但 `rel_l2` 上升，`nomax` 最快却越过 0.003 门禁）。

底层网格/占用率见 [C550 8-DPC 调度与 ragged grid](../../../metax/hardware/guides/c550-dpc-scheduling-empty-cta-and-ragged-grid.md)，编译/launch 门禁见 [mcTriton 启动 Binder 与布局门禁](../guides/mctriton-c550-launch-binder-abi-and-layout-gates.md)，MCTlass 不可用边界见 [MCTlassEx/MCTlass Base C550 能力矩阵](../../mctlass/guides/mctlass-c550-capability-and-negative-index.md)。

## Split-KV verify wave policy：int64 最小 chunk 二分

### 公式与预算

verify 面向 `topk=1` 因果 draft chain：每 batch 有 `L_EXT∈1..4` 个 draft query，prefix 长度由设备 `kv_indptr` 给出且可 ragged；resident CTA 预算 `BUDGET=208`（2 CTA/AP × 104 AP；`bs>208` 可放宽至 `max(bs)` 至 256）。设 `tiles_i = ceil(seqlen_i / BLOCK_N)`（空 prefix 为 0），则选最小整数 `chunk>=1` 使：

```text
S(chunk) = Σ_i min( ceil(tiles_i / chunk), BUDGET ) <= BUDGET
sp_i     = min( ceil(tiles_i / chunk), BUDGET )
incl_i   = Σ_{j<=i} sp_j;   excl_i = incl_i - sp_i;   total_splits = incl_{bs-1}
```

C550 部署实现的 host 预算与模式选择：

```text
avg_prefix = total_prefix // bs
stage_cap  = 16  if avg_prefix <= 1024
             32  if avg_prefix <= 4096
             64  if avg_prefix <= 16384
             128 if avg_prefix <= 65536
             256 otherwise
host_tile_bound = max(bs, ceil(total_prefix / 32) + bs)
budget = max(bs, min(min(max(208, bs), host_tile_bound, bs * stage_cap), 256))
wave_policy = not (bs == 1 or avg_prefix <= 8192)
```

`bs==1` 或 `avg_prefix<=8192` 用 uniform no-policy（host 固定 `n_splits = budget` 或 `budget//bs`），避免设备策略开销并保短行 floor；其余 batch 在 stage1/stage2 内各自重算同一策略（无额外 policy kernel、无 offset workspace）。

### 两种模式的槽位映射

```text
Uniform no-policy: stage1 grid=(bs,1,n_splits); slot=cur_batch*n_splits+split_id
  active=min(n_splits, ceil(seqlen/BLOCK_N)); seqlen==0 或 split_id>=active 早退（不写/不读 Q）

Wave policy: stage1 grid=(1,1,budget), split_gid=program_id(2)
  split_gid -> 唯一命中行 i (excl_i <= split_gid < incl_i)
  split_id = split_gid - excl_i; out_slot = split_gid（compact 连续槽）
  split_gid >= total_splits 早退
  stage2(batch i): split_start = excl_i, active = sp_i, 合并 [split_start, split_start+active)
```

stage1 对每行做均衡 tile 切分：`base_tiles=n_tiles//active_eff`、`extra_tiles=n_tiles%active_eff`，`tile_start=split_id*base_tiles+min(split_id,extra_tiles)`，tile 数 `base_tiles+(split_id<extra_tiles)`；完整 tile 无 mask，余数走单个 masked tail tile。LSE 为 natural-log `(e_max_log2+log2(e_sum))*ln2`；PV 累加器拆 D/2 两半（`acc0/acc1`）把 BN32 shared 控制在 ≤32 KiB（2 CTA/AP = 208-CTA wave）。

### 为什么必须包含 `hi` 并返回 `hi`

旧并行实现用固定候选网格做分组最小化，但**漏掉 `hi`** 并用近似区间收缩；某些 ragged vector 上 chunk 比 Triton 标量搜索大 1 或落入不同槽位：

| 项目 | Triton 参考 | 旧并行（pre-fix） | 后果 |
|---|---|---|---|
| bs=12 具体向量 | chunk=**96** | stage2 G=32 chunk=**97** | `split_start/active` 与 tile 边界错位，stage2 读错槽位 |
| 该向量差分 | 67/67 应一致 | 64/67（含向量失败） | `audit_concrete_bs12` stage2 `max_abs=2.96875`、`rel_l2=0.7037` |
| 其他向量 | — | 另 2 个 ragged 失败 | stage1 G=64 恰好匹配，但其他 group 配置不同 → 必须共享实现 |

修复后的共享 `verify_splitkv_maca_policy.cuh`：候选网格**单调**且**精确含 `lo`（group 0）与 `hi`（最后一组）**；用实际候选值收缩为 `[previous+1, first]`；若 `hi` 不可行（`S(hi)>BUDGET`）返回 `hi` 匹配 Triton 标量搜索；tile 计用 int64 前缀差与 `ceil(t/c)=(t-1)/c+1`；stage1（256 线程，GROUPS 64/32/16）与 stage2（128 线程，GROUPS 32/16/8）共享 routine；随机差分覆盖 bs=2..64 + 具体向量，67/67 通过。

**最小差分模板**：构造 `bs∈{2..64}` 的随机/边界 `seqlen` 向量（全 0、单长行、极短行、prefix 跨 16k/32k/64k），同时跑 Triton baseline 与候选；除比较输出/LSE 容差外，**逐行断言 `(chunk, active, split_start, slot)` 完全一致**；故意从候选网格删除 `hi` 能复现至少一个不一致向量。

## Split-KV workspace、槽位与缓存契约

| 组件 | 布局 / 参数 | 约束 |
|---|---|---|
| 部分输出 | `Att_Out[budget,R,D]` FP32 | 每 split 的归一化/未归一化 partial；`R` 为 grouped-head 行数（如 32） |
| 部分 LSE | `Att_Lse[budget,R]` FP32 | natural-log LSE；空/无效 split 以 `-inf` 表示（权重 0） |
| 公开 upstream 形态 | stage1 输出 `Att_Out[BS,H_Q,N_SPLITS,L_EXT,Dv]`、`Att_Lse[...,L_EXT]`；stage2 logsumexp 合并 + draft-draft causal 写 `O_Out`（`verify_splitkv.py:279-360`） | C550 follow-up 改为 compact slot 的 `[budget,R,D]/[budget,R]` |
| C550 follow-up workspace | 固定非增长，键 `(device,budget,r,d)`；H_Q=8,D=256 为 `[208,32,256]`/`[208,32]` FP32 | 无 `cap_bs`/`ensure`/retirement；capture 中分配 fail-closed；`prewarm_plans` 预分配 decode 桶 |
| stage1/stage2 launcher | v6 stage1 9 runtime+8 constexpr；stage2 9 runtime+9 constexpr | 占位总数=runtime+constexpr；以 kernel_metadata 签名核对 |
| 部署入口 ABI | `verify_splitkv_fwd(...)` 31 参数 = 30 个 extend 参数 + 尾随 `max_bs=None` | 与 `extend_attention_fwd` 顺序一致，drop-in 返回 bool（True 已写/False exact fallback） |
| 公开 upstream 入口 | 23 参（q..max_bs，见 `verify_splitkv.py:743-857`） | C550 版补齐 `lse_extend/skip_prefix/skip_extend/page_size/score_mod/aux_tensors/extend_seq_lens_cpu/identity_kv_indices` 至 31 参 |

### 必须一起清理的缓存与 padded `kv_indices`

1. **`configure_split_workspace`/`clear_split_workspace` 清 `_SPLIT_DISPATCH_CACHE`**：内部 C550 事件——先注册 too-small workspace 验证容量失败，再注册大 workspace 仍报 `predicted_split:false`、`too_small.route=_fwd_kernel_splitkv exact:false`、`cold_capture_fail_closed:false`；根因是 cache 残留旧 `S=1, False`。所有影响 split/组大小/容量选择的缓存（含 `_SPLIT_DISPATCH_CACHE`、`_COMPACT_*`）都须随 workspace 变更失效。
2. **padded `kv_indices` 不能回写有效 KV 缓存**：q4 verify 容量行 `kv_indices` capacity=262144、实际 `slots=88768`；用 padded `slots_cpu` 当有效槽位写 cache 触发 `AssertionError: kv_indices shape (88768,) != [262144]`。正确：用 `slots_actual` 写 cache，由 padded 槽位（重复/哨兵索引）生成供 graph 回放的 `kv_indices`。
3. **inactive/poisoned 槽位安全**：stage1 对 `seqlen==0` 或 `split_id>=active` 在加载 Q 前早退；stage2 `active==0` 跳过合并；`denom_b==0`/`has_b` 掩码防 `0*NaN`；空 prefix 得 `lse_prefix=-inf`、`o_prefix=0`。
4. **cold/growth fail-closed**：未预热 workspace/plan 的 capture 在编译/分配前失败；warm capture/replay 零分配、零 sync、当前 stream；`max_bs` 每次调用（含 cache 命中）检查 `bs<=max_bs`，缺失/非正/非 int 拒绝。
5. **draft-draft 只算一次**：每 CTA 只算 `L_EXT<=4` causal draft 块（q/k_extend/v_extend），FP32 softmax 与 prefix LSE 合并后写 BF16，不按 d_tile/head chunk 重载 Q/K。

## C550 extend-attention 服务契约

### 生产契约表

| 维度 | C550 服务契约 | 违反时行为 / 反例 |
|---|---|---|
| dtype / 布局 | Q/K/V/O/Cache 全 BF16、contiguous、指针 16 B 对齐 | fp16/non-contiguous/stride 不匹配 → 精确 fallback，不写部分输出 |
| GQA | `H_Q=8`, `H_KV=1`, `D=256` | `hd128` 等其他 head_dim 走各自 fallback/opt；内部曾因 hd128 误用 D256 probe 触发 illegal memory/Xnack Error |
| KV pool | NHD `[515470,1,256]`，stride `(256,256,1)`，page_size=1 | 6 条 bs3 p220k/p250k 行用确定性扩展池 `max(515470,total_prefix+1024)`=661024/751024 槽并记 per-row provenance |
| 索引 | `kv_indptr` INT32 `[bs+1]`；`kv_indices` INT64 `[capacity]`（1-D 可 padded）；`qo_indptr` INT64 | INT32 `kv_indices`、identity、page!=1、strided → fallback；`kv_indices` 值不做 host 越界校验（信任调用方） |
| pool 上界 | `k_buffer/v_buffer.shape[0] <= 8,388,608`；内核 `kv_loc.to(tl.int32); kv_base=kv_loc*256` | 超限走 `_fwd_kernel_opt_t` 精确 fallback，防 int32 偏移溢出 |
| scale / 长度 | `sm_scale=0.0625`（=1/sqrt(256)）；`k_scale=v_scale=1.0`；`max_len_extend` Python 正整数；`extend_seq_lens_cpu` Python list | 缺 CPU lens/ragged 不匹配/非有限或非 1 scale → fallback（AOT 路线显式拒绝） |
| 特性开关 | `is_causal=True`、`custom_mask=None`、`mask_indptr=None`、`skip_prefix_custom_mask=True`、`skip_prefix/skip_extend=False`；sinks/window/xai/lse/score_mod/aux_tensors 为 None/默认；`logit_cap<=0`；`sliding_window_size<=0` | 任一命中 → baseline exact 路径，不得为性能忽略 mask/sink/window |
| 输出与 stream | 原地写 `o_extend`；当前 stream；无 hot alloc/copy/sync/D2H/H2D，data_ptr 不变；cold capture 必 `RuntimeError` | 热路径新增分配/同步/copy 破坏 CUDA Graph 与 fallback |
| 工作区 | caller 预分配缓存；AOT `[S,T,8,256]+[S,T,8,2]`，cap 1 GiB、pinned 不淘汰、最多 4 个 unpinned LRU | 缺/错/过小 workspace 走 exact fallback、不写 workspace/输出；capture 外 prewarm |

### `sm_scale=0.0625` 与数值边界

C550 生产 `D=256` 时 `sm_scale = 1/sqrt(256) = 0.0625`；公开 `extend_attention_fwd`（`extend_attention.py:925-1000`）在 `sm_scale=None` 时用 `1.0/(Lq**0.5)`，故 256 维默认正好 0.0625；公开 `_verify_prefix_stage1` 把 `sm_scale` 作为 runtime 标量，QK 分数乘 `sm_scale*k_scale` 后再 online softmax。AOT extend GQA 的 `sm_scale=None` 也归一化为 `1/sqrt(256)=0.0625`，`SM_CONST` 特化只用于精确 0.0625。

| 路线 | 关键设计 | 覆盖 / fallback | 实测要点 |
|---|---|---|---|
| mcTriton `_fwd_kernel_v2` / `_fwd_kernel_v2_group` / `splitkv_compact` | BM64/BN16/nw4/st3/pln1，32768 B shared，0 spill；grouped online-softmax；`_try_fast_v2`/`_try_fast_split`/`splitkv_compact` | 非长前缀/未覆盖 feature 保持 baseline v2/opt/generic 精确路径；compact 需 `seq_lens_cpu` 且 ratio 1.05 门控 | p90 compact 原轮 q8192 long 1.1611/1.1618 vs target 1.40 未达（NO-GO）；长前缀 grouped G64 1.10818/1.10828x vs 1.2 未达（NO-GO），floor 全过（min production wall 0.99348） |
| mcoplib AOT GQA extend（阶段 0/1） | 8-wave/512-thread CTA（2 query head × 64 rows 共享 1 KV head）、BN=32、FP32 online softmax、BF16 Q/P/PV MMA、stride-36 P、split S∈{1,2,4,8} 由 `base_ctas*S>=4*104` 选 | 仅 BF16 causal page=1 NHD H_Q8/H_KV1 D256、CPU extend lens、`max_q>=1024 && max_prefix>=4096`；其余 None 走精确 Triton 链；覆盖 162/232 frozen rows（88 S1/42 S2/24 S4/8 S8），70 fallback 精确一致 | 136 长行 q8192≥32k geomean 1.4501/1.4499x、min 1.2488/1.2474；frozen232 covered geomean 1.4242x；最差 max_abs 0.00390625、rel_l2 0.002647；per-split BF16 P 使 candidate-vs-baseline rel_l2 ~2.6e-3（仍 <3e-3） |

**共同风险**：split-KV 各 split 的 BF16 P 舍入相位不同，相对整段 softmax baseline 的 `rel_l2` 基线约 2.5–2.7e-3；改 P 精度或去 row-max 的提速都须重测。

## 分组 online-softmax 的 GROUP=8..128 速度-精度包络

### 机制

标准 online softmax 每 KV tile 都做 `m_new=max(m_old,rowmax)`、`acc*=exp2(m_old-m_new)`、`deno*=...`，对 64 fp32/thread 累加器形成每 tile 一条 rescale 依赖链。grouped 版本在 GROUP 个 tile 内：

```text
for g in range(0, n_tiles, GROUP):                 # dynamic tl.range(loop_unroll_factor=1)
    gmax = e_max_old
    for t in range(g, min(g+GROUP, n_tiles)):
        qk = QK^T(t) * sm_scale_log2
        gmax = max(gmax, rowmax(qk))
        p = exp2(qk - e_max_old)                  # 相对组初 max，非 gmax
        acc += PV(p, V(t)); deno += rowsum(p)
    acc *= exp2(e_max_old - gmax); deno *= exp2(e_max_old - gmax)
    e_max_old = gmax
```

数学上仍是精确 online softmax，但把组内局部 max 延迟合并，减少每 tile rescale 指令与串行依赖；代价是 `p` 用组初 max，组内出现远大于旧 max 的分数时 `p` 暂时偏大（FP32/BF16 量化误差增大），这是 `rel_l2` 随 GROUP 单调上升的来源。

### 实测包络（q8192_p114688）

| 变体 | 设备时间 | speedup | max_abs | rel_l2 | regs / spills / shared | 判定 |
|---|---:|---:|---:|---:|---|---|
| baseline（BM64/BN16/nw4/st3/pln1） | 94.55 ms | 1.000x | 0 | 0 | 240 / 0 / 32768 B | 对照 |
| G8 dynamic `tl.range` | 88.428 ms | 1.0691x | — | 0.000832 | 246 / 0 / 32768 | 可通过，收益小 |
| G16 dynamic | 86.47 ms | 1.0934x | — | 0.000927 | 246 / 0 / 32768 | 可通过 |
| G32 dynamic | 85.462 ms | 1.1067x | — | 0.001049 | 246 / 0 / 32768 | 可通过 |
| **G64 dynamic（选中）** | 84.985 ms | **1.1125x** | 6.10352e-05 | **0.00119942** | 246 / 0 / 32768 | 收益/精度平衡 |
| G128 dynamic | 84.858 ms | 1.1147x | 6.10352e-05 | **0.00137964** | 246 / 0 / 32768 | 略快但精度余量小，未选 |
| G2 `static_range` 展开 | 98.93 ms | 0.9562x | — | 0.000716995 | 256 / **36 spills** / 32768 | 拒绝（spills） |
| G4 `static_range` 展开 | 115.82 ms | 0.8164x | — | 0.00076372 | 256 / **46 spills** / 32768 | 拒绝（spills） |
| nomax_bf16 | 82.75 ms | **1.144x** | 6.10352e-05 | **0.003138** | 240 / 0 / 32768 | **拒绝：rel_l2>0.003**（p0 max_abs 0.015625 亦超容差） |
| nomax_fp32pv | 89.02 ms | 1.062x | 6.10352e-05 | 0.002603 | — | 拒绝（更慢） |
| nomax_fp16 | 87.35 ms | 1.0831x | — | 0.00257895 | 240 / 0 / 32768 | 拒绝（更慢） |
| base_fp16 | 99.18 ms | 0.9537x | — | 0.00254006 | 238 / 0 / 32768 | 拒绝（更慢） |
| vload_transpose_group64 | 90.926 ms | 1.0399x | — | 0.00119942 | 256 / 3 spills / 32768 | 拒绝（spills） |

**精度口径**：主探针 baseline-vs-golden `rel_l2=0.00254318`，G64-vs-golden `0.0026291`（max_abs 6.10352e-05）；secondary `q1024_p32768` baseline-vs-golden `0.0026196`、G64 1.1253x/`rel_l2=0.0016082`、G128 1.1289x、max_abs 0.00012207。门禁必须同时对 **candidate-vs-baseline** 与 **candidate-vs-golden** 设阈值（frozen 预算 `rel_l2<0.003` + 行 ULP/max_abs）。

### 选择谓词与 spill 边界

```text
select_v2_group(batch, max_len_extend, prefix_tokens, block_m, split_mask, has_prefix):
    return 64 iff block_m==64 and split_mask and has_prefix
                 and max_len_extend>=1024 and prefix_tokens(=kv_indices.shape[0])>=32768
    else 0     # 原 _fwd_kernel_v2 精确路径
```

- 不用 `static_range` 展开 GROUP：G2/G4 已 36/46 spills，性能反低于 baseline；动态 nested `tl.range(loop_unroll_factor=1)` 才 0 spill（G64 246 regs）。
- 不把 `nomax` 当精度旋钮：删掉 max/rescale 后 1.144x 的代价是 `rel_l2=0.003138>0.003`；更快需求应改布局/流水（见 [mcTriton 布局门禁](../guides/mctriton-c550-launch-binder-abi-and-layout-gates.md)）。

## 调度阈值、尾部与诚实 NO-GO 边界

### 实测收益与目标差距

WeKa 长前缀任务冻结真实 hook 语料（12,553 calls/1,028 签名）为 31 production+10 edge=41 行、33 契约：

| 指标 | AB1 | AB2 | 说明 |
|---|---:|---:|---|
| long-prefix production-weighted wall | 1.10818x | 1.10828x | 目标 ≥1.2x，**未达** → 诚实 NO-GO |
| 全 production wall/event | 1.07103x | — | 31 行 12,553 calls 加权 |
| floor（production wall ≥0.99） | 全过（min 0.99348） | 全过 | 未用放宽 floor 换目标 |
| 正确性 | 41/41 行、33/33 契约 | — | candidate-vs-baseline max_abs 4.8828e-4、rel_l2 max 1.9866e-3 |
| 消融/屋顶线 | 29 变体；84.04→93.14 TFLOP/s；1358 vs 1558 GB/s | — | 支撑 active-bound（指令/依赖链 + 32 KiB shared）而非 HBM 饱和 |

- 非生产短行/极小行在 cache/binder/噪声下可现 <0.99（甚至 0.82x 级）瞬时行；门禁只统计 production floor（0.99），非生产行须保留解释。
- `_fwd_kernel_v2_group` 只对长前缀谓词行生效，其余保持 baseline `_fwd_kernel_v2`；group 谓词或缓存键漏字段（如 `_V2_FAST_CACHE`/`_V2_WARMED_KEYS` 未含 `group`）会使冷 capture/短行拿到错误 kernel 身份。
- verify 同源风险是 `_SPLIT_WARMED_KEYS`/`_MERGE_WARMED_KEYS` 与 workspace 缓存未同步；“too-small→扩容”必须覆盖 configure_split_workspace 清 `_SPLIT_DISPATCH_CACHE`。

### verify split-KV 独立实测补充

| 路线/阶段 | 指标 | 数值 | 边界 |
|---|---|---|---|
| mcTriton v6（D/2-split PV、BN32/ns1/nw4、stage2 dt4/bs128、31 参 ABI） | 58 行 production call-weighted wall | AB1 1.4525x / AB2 1.4527x | 非生产短行回归 0.71–0.89x（明确披露） |
| 同上 | batched-long wall | 1.3235x / 1.3294x | stage1 batched-long call-weighted 1.3387x（目标 ≥1.25） |
| mcoplib AOT stage2（修复后） | 57 行 stage2 隔离微基准 | 57/57 corr_ok，min 1.1186x，geomean 1.5831x | pre-fix 数值作废 |
| mcoplib AOT stage1 | 6 个 `<D,R>` kernel 门禁 | 24 例 out max_abs 3.576e-7/LSE 9.537e-7；microbench batched/ragged geomean 1.2023x、min 1.1658x；full-call 1.15731x | 0 spill、max 248 regs、20768 B shared、2 blocks/AP；production 资格仍受 MCTlass attention 缺口阻断 |

## Trick / Pitfall 五问表

| 触发信号 | 可能误判 | 应做决策 | 最小验证 | 停止条件 |
|---|---|---|---|---|
| bs=12 等 ragged 向量 stage2 错大值（max_abs 2.97/rel_l2 0.70） | 以为 LSE 合并公式或 workspace 布局错 | 先核对每行 `(chunk,active,split_start)` 是否与 Triton 逐项一致；查并行候选是否漏 `hi`/用近似区间 | audit bs=12 向量 + 删除 hi 复现 + 67 例差分 + full output | 策略映射未逐项一致前停止调 stage2 合并/容差 |
| too-small workspace 测试后，大 workspace 仍 predicted_split:false | 以为容量公式错 | 检查 configure/clear 是否清 `_SPLIT_DISPATCH_CACHE`（及 `_COMPACT_*`） | 小 ws→失败→大 ws→重选 S 且 cold capture ok | 缓存未清致 S=1 粘滞时不得发布容量自适应 |
| padded `kv_indices`（262144）写 cache 触发 shape AssertionError | 以为 kernel/golden 维度不匹配 | 区分 `slots_actual`（88768）与 padded 容量：actual 写 cache、padded 生成 kv_indices | 打印 shapes/capacity；复跑容量行 correctness；核对写入范围 | 有效/padded 槽位混写时停止 graph/容量测试 |
| nomax 1.144x 很诱人 | 只看速度或 golden max_abs 6e-5 就放行 | 对照 frozen 门禁：candidate-vs-baseline rel_l2=0.003138>0.003，且 p0 max_abs 超容差 | 重跑 candidate-vs-baseline 与 candidate-vs-golden 双阈值 | 越 rel_l2/max_abs 门槛即拒绝，不接受 2.5% 提速换精度 |
| static_range G2/G4 展开或 vload_transpose 后变慢/溢出 | 以为 GROUP 越大越好或展开可消分支 | 查 spills/regs（36/46）；改动态 `tl.range(loop_unroll_factor=1)` 保持 0 spill 再比 GROUP | kernel_metadata spills/regs/shared + 同探针行 A/B | 任快路径 spills≠0 时停止该变体 |
| 短 prefix/小 q 误走 grouped kernel | 只按 `block_m==64` 选路径 | 谓词须含 split_mask/has_prefix/max_len_extend>=1024/prefix_tokens>=32768 | 逐行 route 预测=观测；短 prefix/edge 回归 | 任一 production 行低于 floor 或谓词外命中时关闭 grouped |

## 源码与实践证据

| 来源 key | 文件 / 行段 | 核对结论 |
|---|---|---|
| `sgl-extend-sig` / `sgl-extend-grid` | `sglang/python/sglang/kernels/ops/attention/extend_attention.py:925-1000,480-500` | 公开 `extend_attention_fwd` 30 参数顺序、`sm_scale = sm_scale or 1/sqrt(Lq)`、lse_extend/skip_prefix/score_mod/identity_kv_indices 文档；`_fwd_kernel` grid 轴映射与 `cur_block_m*BLOCK_M >= cur_seq_len_extend` 早退 |
| `sgl-verify-stage1` / `sgl-verify-stage2` | `sglang/python/sglang/kernels/ops/attention/verify_splitkv.py:120-175` 与 `:279-360` | stage1 用 fp32 `Att_Out`/`Att_Lse`、int64 `kv_indices`、`sm_scale` 与 constexpr；stage2 做 logsumexp 合并（`m_p=max(lse)`、`w=exp(lse-m_p)`、`o_prefix=sum(ao*w)/denom_p`、`lse_prefix=m_p+log(denom_p)`）与 causal draft-draft，写 `O_Out` |
| `sgl-verify-handle` / `sgl-triton-backend` | `sglang/python/sglang/kernels/ops/attention/verify_splitkv.py:654-745`; `sglang/python/sglang/srt/layers/attention/triton_backend.py:1795-1840` | `can_handle` 只做静态 shape/dtype/Python 标量门控（无 device→host sync、不读 tensor 值）；调用方 topk==1 门控；target-verify 先调 `verify_fwd(...)`，False 再回退 `extend_attention_fwd` |
| `exp-verify-splitkv` / `exp-splitkv-weka` | 内部 C550 经验档案 04/06 split policy/workspace/stage 数字 | hi 端点缺陷、bs=12 向量、max_abs 2.96875/rel_l2 0.7037、67/67 差分、v6 设计/ABI、workspace 清理与 padded kv_indices 事件 |
| `exp-extend-prefix` / `exp-weka-long` / `exp-extend-p90` | 内部 C550 经验档案 05/07/03 extend 契约、消融与 NO-GO | BF16 GQA 8Q/1KV、D=256、515470 池、sm_scale 0.0625、8,388,608 guard、padded kv_indices、GROUP 包络、nomax 拒绝、29 变体 1.10818x NO-GO、AOT 136/232 行覆盖与 rel_l2 边界 |

## 未决问题与验证边界

- **证据来源边界**：bs=12 audit 向量、`max_abs=2.96875/rel_l2=0.7037`、67/67 差分、GROUP=8..128 全部时间/rel_l2、nomax 1.144x/0.003138、G64 1.1125x/0.00120、G128 1.1147x/0.00138、1.10818x NO-GO、verify v6 1.4525x、515,470 pool 与 8,388,608 边界、padded `kv_indices` 88768 vs 262144、`_SPLIT_DISPATCH_CACHE` 事件等均来自**内部 C550 算子调优经验档案（2026-12-24）**；本仓未在物理 C550 重跑这些基准/数值，统一 `local_only: true`、`status: draft`、`verify.unverified`。
- **公开源码可核部分**：`sglang@1c1ca8ba` 的 `extend_attention.py` 参数签名/默认 scale/grid 映射与 `verify_splitkv.py` stage1/stage2 布局、LSE 合并、`can_handle` 门控已在固定快照核对；C550 部署版 `verify_splitkv_maca.py`、MACA extend 分支与任务内 AOT 源码不在公开快照中，31 参数 ABI、515470 池与 v6 数值仅由内部档案支撑。
- **未测/不推断项**：未验证 G64 在更短 prefix（<32768）或更大 D/其他 dtype 下的精度包络；未验证 nomax 放宽门槛后的可用性（当前明确拒绝）；未验证 515470 之外大池（近 8,388,608 上限）的 int32 偏移边界与性能；未验证 page_size>1/INT32 kv_indices/ragged extend 的新路径（当前要求 fallback）；未验证 C550 以外 DPC/grid 几何对 BUDGET=208 的影响（绑定 104 AP × 2 CTA/AP）。
- **落地前检查**：上线前须附 split policy 逐行 `(chunk,active,split_start)` 与 Triton 差分（bs=12 向量 + 随机 bs=2..64）、workspace 扩容/清理与 padded `kv_indices` 回归、cold CUDA Graph fail-closed 与 warm replay 零分配、candidate-vs-baseline 与 golden 双精度门禁、production floor 0.98 与 route 一致性；缺项不得写成端到端/生产资格声明。
