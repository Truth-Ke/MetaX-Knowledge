---
type: Guide
title: 'C550 8-DPC mod-8 稀疏活性、空 CTA 成本与 ragged grid 几何'
description: C550-PL 调度新观测：104 AP/64 KiB shared/131072 regs/2048 threads/wave 208 的基线几何；矩形 grid.x=chunk_blocks 为 8 的倍数时短行 x=0 CTA 按线性编号 mod-8 全部落到同一 DPC 的稀疏负载失衡；实测空 CTA 约 1.2 ns/个而非历史 24.7 ns 估计（稀疏行 DPC 集中才是主因）；Attention ragged batch=2 旧 grid ~1.89x parity 锁与 head-first (8,batch,nb)/mode1 (nb,8,batch) 的 +3.0–5.6% 长期收益及 small-prefix 0.934x 回归；GDN compact grid=(total_blocks,tg,1) 与 59,392 B→1 CTA/AP vs 32,768 B→2 CTA/AP（wave 208）的 shared 悬崖。
tags:
- task.optimization
- task.design
- task.validation
- topic.hardware
- topic.architecture
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
local_only: true
verification:
  level: unverified
  method: none
  scope_checked: true
  summary: C550 8-DPC mod-8、空 CTA 1.2 ns、ragged grid mode 比值与 shared 悬崖来自内部 C550 算子调优经验档案；C550 基线资源值按 C500 family-inherited，本仓未在物理 C550 上重新跑调度探针或微基准。
sources:
- key: exp-verify-splitkv
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/04_verify_splitkv.md#L30-L40
  locator: 04_verify_splitkv.md
  role: evidence
- key: exp-extend-prefix
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/05_extend_attention_long_prefix.md#L22-L49
  locator: 05_extend_attention_long_prefix.md
  role: evidence
- key: exp-splitkv-weka
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/06_verify_splitkv_weka.md#L29-L33
  locator: 06_verify_splitkv_weka.md
  role: evidence
- key: exp-weka-long
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/07_extend_attn_weka_long.md#L19-L37
  locator: 07_extend_attn_weka_long.md
  role: evidence
- key: exp-gdn-grid
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/10_gdn_prefill_compact_grid.md#L10-L45
  locator: 10_gdn_prefill_compact_grid.md
  role: evidence
- key: sgl-extend-grid
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/extend_attention.py#L480-L500
  locator: python/sglang/kernels/ops/attention/extend_attention.py
  role: implementation
- key: sgl-verify-grid
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/verify_splitkv.py#L155-L162
  locator: python/sglang/kernels/ops/attention/verify_splitkv.py
  role: implementation
- key: mt-triton-arch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_causal_conv1d_fwd.py#L11-L22
  locator: mcoplib/triton_causal_conv1d_fwd.py
  role: implementation
aliases:
- c550-8-dpc-mod8-aliasing
- c550-empty-cta-cost-1p2ns
- c550-ragged-grid-head-first-mode1
- c550-dpc-mod8-sparse-activity
- c550-attention-grid-parity-lock
- c550-smem-32768-two-cta-per-ap
- c550-gdn-compact-ragged-grid
- c550-wave-208-occupancy-geometry
platforms:
- c550
vendor: metax
hardware_binding: vendor_specific
constraints:
- C550 的 104 AP、64 KiB shared、131072×32-bit 寄存器、2048 threads/AP、wave64 与 8 DPC 属 C500 family-inherited 基线；本卡新增的调度行为是 C550-PL 内部经验观测，不是官方架构手册保证。
- 8-DPC mod-8 别名只在矩形 grid 的线性 CTA 编号、DPC 轮转分配与该 grid 维度满足特定倍数关系时出现；换 SGLang/mcTriton 版本、换 grid 轴序或换芯片后必须先做网格探针，不得把本卡公式当作所有 kernel 的普适规则。
- 空 CTA 成本约 1.2 ns/个为实测口径；禁止继续用历史 24.7 ns/空 CTA 或“9–46 ms/30 层”估算来设计调度或宣称收益。
- 任何 compact/remap 改动必须保持输出 bitwise 一致、精确 fallback，并核对 shared 档位与 spills；不得为了消除少量空 CTA 引入新的数值差异或 host 同步。
claims:
- id: c550-baseline-geometry
  kind: doc
  section: "C550 执行几何基线"
  scope:
    platforms:
    - c550
  evidence:
  - exp-verify-splitkv
  - exp-splitkv-weka
  - mt-triton-arch
  locator: "04_verify_splitkv.md#L37-L38; 06_verify_splitkv_weka.md#L31-L31; mcoplib/mcoplib/triton_causal_conv1d_fwd.py:11-22"
  note: "C550-PL 沿用 XCORE 1.0 C500 family 基线：104 AP（8 DPC，每 DPC 13–14 AP 的来源冲突见 hardware-conflict-register）、64 KiB shared/AP、131072×32-bit 寄存器/AP、2048 threads/AP、单 block ≤1024 threads、wave=64 threads、8 waves/PEU；当每 CTA shared ≤32 KiB（如 32768 B）时每个 AP 可驻留 2 CTA/AP，整卡 resident wave=2×104=208 CTA；shared 43008 B 或 512-thread 的此时 1 CTA/AP。mcTriton 在 C550 运行时镜像上以 maca backend arch=80（xcore1000/xcore1008）运行，warp 为 64 lanes，4 warps=256 threads。"
- id: dpc-mod8-aliasing
  kind: experiment
  section: "8-DPC mod-8 稀疏活性与别名"
  scope:
    platforms:
    - c550
  evidence:
  - exp-gdn-grid
  - exp-extend-prefix
  locator: "10_gdn_prefill_compact_grid.md#L28-L28,37-37; 05_extend_attention_long_prefix.md#L31-L31"
  note: "GDN fused preproc 的矩形 grid=(chunk_blocks, tg=16, N)，x=chunk_blocks 为最内/最快轴、y=head group、z=seq。当 chunk_blocks 是 8 的倍数时，短行（如 1-token running decode 行）只有 x=0 的 CTA 有效，其线性 CTA 编号为 chunk_blocks*(y + 16*z)，恒为 8 的倍数（≡0 mod 8）；按 DPC 轮转分配时这些有效 CTA 全部集中到同一 DPC，造成稀疏行并行度被稀释，而大量空 CTA（公式 16*(chunk_blocks*N - total_blocks)）只是次要尾项。修复方向是 compact grid=(total_blocks, tg, 1) 使全部 CTA 有效且沿 x/y 数据稠密，或避免把 seq 放在 grid x/让 active CTA 以 stride N 间隔；不得简单把 seq 挪到 grid x。"
- id: empty-cta-cost-calibration
  kind: experiment
  section: "空 CTA 成本校准：约 1.2 ns 而非 24.7 ns"
  scope:
    platforms:
    - c550
  evidence:
  - exp-gdn-grid
  - exp-verify-splitkv
  locator: "10_gdn_prefill_compact_grid.md#L12-L12,37-38; 05_extend_attention_long_prefix.md#L22-L24"
  note: "历史研究估计把 mixed 1024/4 的 1984 个空 CTA/layer 与 +1.47 ms/30 层折算为 ~24.7 ns/空 CTA（并外推 8k 9–46 ms/30、32k D15 ~184 ms/30）；C550 实测空 CTA 约 1.2 ns/个，full30 D15 仅 45.05→42.54 ms（+2.52 ms/30），远低于 24.7 ns 先验。真正主导代价是稀疏行有效 CTA 集中到少数 DPC 的 8-DPC 稀释，而非空 CTA 本身；因此空 CTA 数量很小时不应过度工程化 grid compaction。compact 实测收益随尾部 1-token/混合行数与倾斜稀疏度增长：mixed/skew preproc wall geomean 1.1618/1.1587、chain30 1.1831/1.1793、full30 1.0170/1.0112；D=1 行约 1.00x，D=15 在 P=1024 可达 ~2x、8k/32k ~1.26–1.32x，captured skew 1.03–1.15x。"
- id: ragged-attention-grid-modes
  kind: experiment
  section: "Attention ragged grid：head-first 与 mode1/mode3"
  scope:
    platforms:
    - c550
  evidence:
  - exp-extend-prefix
  - sgl-extend-grid
  - sgl-verify-grid
  locator: "05_extend_attention_long_prefix.md#L24-L24,31-31; sglang/kernels/ops/attention/extend_attention.py:480-500"
  note: "C550 mcTriton extend attention 的旧默认 grid=(batch,8,nb)（cur_seq=pid0、cur_head=pid1、cur_block_m=pid2）在 ragged N=2 上出现约 1.89x 的 parity 锁（head-first (8,batch,nb) 的几何平均相对旧 grid 1.8901x）；batch=1 时旧 mode0 (1,8,nb) 与 head-first (8,1,nb) 产生相同 CTA 线性序 head+8*block（hf/mode0 geomean 1.0009）。head-first (8,batch,nb) 本身已消除 N=2 parity 锁；mode3 (8,nb,batch) 对 head-first 仅 geomean 1.0057（0.9975–1.0151）。mode1 (nb,8,batch) 在 17 条 q8192 prefix>=8192 行上比 head-first 快 geomean 1.0390（范围 1.0304–1.0563，即 +3.0–5.6%），但在小 prefix 行 q8192 p512/p1752/p2942 分别 0.9336/0.9648/0.9659，必须由谓词 max_ext>=4096 and prefix_tokens*2>=max_ext 排除；N=3 p19838 行 mode1 比 head-first +7.35%，而 zero/short-prefix ragged 行 mode1 可低至 0.777x。"
- id: smem-cliff-and-occupancy
  kind: experiment
  section: "Shared memory 悬崖与占用率"
  scope:
    platforms:
    - c550
  evidence:
  - exp-splitkv-weka
  - exp-weka-long
  - exp-extend-prefix
  - exp-verify-splitkv
  locator: "06_verify_splitkv_weka.md#L31-L31; 07_extend_attn_weka_long.md#L21-L21; 05_extend_attention_long_prefix.md#L32-L32; 04_verify_splitkv.md#L37-L37"
  note: "C550-PL 的 shared 容量 64 KiB/AP 存在关键 occupancy 悬崖：32768 B/CTA 可 2 CTA/AP（104 AP → 208 resident CTA wave，如 verify v6 stage1 shared 32768 B、256 regs/5 spills、2 blocks/AP），而 43008 B（AOT extend GQA normal/split，242 MTREG/0 spill）或 59392 B 则因每 CTA 占用超过 32 KiB 落到 1 CTA/AP；qdirect 变体 shared 59392 B 直接编译被拒（指令数 2783 vs 2715）。pln2 配置 67584 B > 65536 B 触发 OOM。verify stage2 4096 B shared 为 2 blocks/AP；fused 34816 B 为 1 block/AP；512-thread CTA（8 waves）在 staticMaxWarps/PEU=2 时也是 1 CTA/AP。occupancy 必须同时检查 shared、MTREG/STREG、warp/thread 与 scratch，而不是只看 blockDim。"
---

# C550 8-DPC mod-8 稀疏活性、空 CTA 成本与 ragged grid 几何

C550-PL 的基础执行几何与 C500 同属 XCORE 1.0：**104 AP、64 KiB shared/AP、131072×32-bit 寄存器/AP、2048 threads/AP、wave=64 threads、8 waves/PEU**；C550 的独立信息主要来自内部算子调优中观察到的**调度层现象**。本卡只讲这些在 2026-12 内部 C550 实践中新暴露、且会直接改变 kernel grid 设计的机制：

1. 矩形 grid 在 `grid.x` 为 8 的倍数时，短行 `x=0` CTA 因线性编号 mod-8 同余而集中到同一 DPC；
2. 空 CTA 的真实成本约 **1.2 ns/个**，不是历史研究的 **24.7 ns/个**；过度的 grid compaction 常常收益为负；
3. Attention 的 ragged grid 轴序（旧 `(batch,8,nb)` vs head-first `(8,batch,nb)` vs mode1 `(nb,8,batch)`）在不同 batch/prefix 下收益方向相反；
4. Shared memory 在 32,768 B 与 43,008/59,392 B 之间存在 2 CTA/AP → 1 CTA/AP 的占用率悬崖，直接决定 resident wave 是 208 还是 104。

基线数值的家族继承与来源冲突见 [C500 硬件画像](c500.md)、[C550 产品画像](c550.md)、[MACA 执行模型](maca-execution-model.md) 与 [硬件冲突登记](hardware-conflict-register-and-verification-plan.md)；grid 轴语义可对照下方源码证据表中的公开 `extend_attention.py` 片段。

## C550 执行几何基线

### 资源与 resident wave

| 项 | C550-PL 基线值 | 来源/边界 | 调度含义 |
|---|---|---|---|
| AP 数 | **104** | C500 runtime-verified，C550 family-inherited | 1 CTA/AP 的满波为 104 CTA；2 CTA/AP 的满波为 **208 CTA** |
| DPC | **8**（每 DPC 13–14 AP 的源资料冲突见登记卡） | C500 源资料 + 登记卡 | CTA 调度可按 8 DPC 轮转/分组理解；mod-8 别名由此产生 |
| wave | **64 lanes** | C500 runtime-verified | CTA 线程数为 64×warps；256 线程 = 4 waves，512 线程 = 8 waves |
| threads/AP | **2048** | C500 runtime-verified；单 block ≤1024 | 8×64-lane wave/PEU × 4 PEU/AP |
| shared/AP | **64 KiB** | C500 runtime-verified（与 per-block 16 KiB 源冲突并列登记） | 32768 B/CTA → 2 CTA/AP；>32 KiB → 1 CTA/AP；>65536 B → OOM/拒编 |
| 寄存器/AP | **131072×32-bit**（每 lane 上限 256 MTREG；STREG 上限 104 源冲突） | C500 runtime-verified 家族值 | regs 242–256 的 512-thread CTA 常见 1 CTA/AP；spills 会直接把性能拉崩 |
| L2 | 8 MiB | C500 runtime-verified 家族值 | 小 batch 长前缀 attention 的 L2 residency 影响显著（另一路线可测） |
| mcTriton 目标 | `backend="maca"`, `arch=80`（xcore1000/xcore1008） | 公开 mcoplib Triton 代码；C550-PL 运行时镜像 | `num_warps=4` = 256 threads；`num_warps=1` = 64 threads |

**occupancy 速算**（以 CTA 为单位）：

```text
CTAs_per_AP = min(
    floor(64 KiB / shared_bytes_per_CTA),
    floor(2048 / threads_per_CTA),
    floor(8 waves_per_PEU / ceil(threads_per_CTA / 64)),   # PEU 级 wave 上限
    floor(131072 / (threads_per_CTA * MTREG_per_thread))   # 粗略 MTREG 上限
)
resident_wave = CTAs_per_AP * 104 AP
```

例如：256-thread、32768 B shared、256 MTREG → `min(2, 8, 8, 2) = 2` → wave = **208**；512-thread、43008 B shared、242 MTREG → `min(1, 4, 2, 1) ≈ 1` → wave = **104**；256-thread、32768 B shared、256 threads 8 waves、256 MTREG 的 verify stage1 同为 2 blocks/AP、wave 208。注意 `MTREG` 与 `STREG` 的精确占用模型需以 `--resource-usage` / `staticMaxWarps/PEU` 为准；上式为设计期估算，不是硬件保证。

## 8-DPC mod-8 稀疏活性与别名

### 矩形 grid 的线性编号如何击中 mod-8

以 GDN fused preproc 生产特化为例：`tg=16`（head group）、`BLOCK_M=32`、`chunk_blocks = ceil(max_seq / 32)`，矩形 grid 为 `(chunk_blocks, 16, N)`，其中 x 最内、z 最外。一个 CTA 的线性编号（按 CUDA/MACA 的 x→y→z 展开）是：

```text
linear_id = x + chunk_blocks * (y + 16 * z)
```

对于 mixed `[P] + [1]*D` 场景（D 条 1-token running decode 行，`N = D + 1`）：

- 只有 prefill 行（`z=0`）有 `ceil(P/32)` 个有效 x；
- 每个短行 `z=1..D` 只有 `x=0` 有效；
- 若 `chunk_blocks % 8 == 0`，则短行所有有效 CTA 的 `linear_id = chunk_blocks * (y + 16*z)` **恒为 8 的倍数**（≡0 mod 8）。

```text
假设 DPC = linear_id mod 8（轮转分配），chunk_blocks = 256（8 的倍数），tg = 16
  z=0 prefill: x=0..255 → linear_id 0..255 均匀覆盖 8 个 DPC
  z=1 short  : x=0 only  → linear_id = 256*y (y=0..15) → 全部 ≡0 mod 8 → DPC 0
  z=2 short  : x=0 only  → linear_id = 256*(y+16)     → 全部 ≡0 mod 8 → DPC 0
  ...
  z=D short  : 全部有效 CTA 集中到 DPC 0；其余 7 个 DPC 只能跑少量 prefill 尾 CTA 或空 CTA
```

这就是“**8-DPC mod-8 稀疏活性**”：有效 CTA 数量并不少（`D*16` 个），但它们在 8 个 DPC 上的分布极度偏斜，吞吐受限于单 DPC 的 AP 数；与此同时，矩形 grid 还按公式 `16 * (chunk_blocks * N - total_blocks)` 启动大量空 CTA（短行的 `x=1..chunk_blocks-1` 全部早退）。例如 `P=8192, D=15` 时 `chunk_blocks=256`，总 CTA `262,144`、有效 CTA `4,336`、空 CTA `61,200`；`P=32768, D=15` 时空 CTA 245,520。空 CTA 只是次要尾项，**主要损失来自有效 CTA 全挤在同一 DPC**。

### 避免别名：compact grid 与轴序约束

| 方案 | grid | 有效 CTA 分布 | 是否推荐 |
|---|---|---|---|
| 矩形（旧） | `(chunk_blocks, 16, N)` | 短行有效 CTA 集中同一 DPC（chunk_blocks 为 8 倍数时） | 仅保留给 uniform/纯 N=1/低倾斜行 |
| 把 seq 放到 grid x | `(N, chunk_blocks, 16)` 或 interleave active seq at stride N | active CTA 以 stride N 分布，可触发 mod-8 稀释（前序 full-attention v2 失败模式） | **不推荐** |
| Compact 融合 grid | `(total_blocks, 16, 1)`，`total_blocks = Σ ceil(len_i/32)`，零空 CTA | 全部 CTA 有效，x/y 稠密连续，无 mod-8 空槽 | 推荐；须在 host 由 CPU lens 计算 `total_blocks`，无 D2H |

Compact 的关键约束：

- `total_blocks` 仅用 CPU `extend_seq_lens_cpu`（`seq_lens_cpu`）纯 Python 算术求和，不分配元数据张量、不 `.item()`/`.cpu()`/同步；`seq_lens_cpu=None`（gpu_only）保持精确矩形/fallback。
- 映射在 kernel 内用 runtime `num_seqs`（`do_not_specialize`）扫描 QSL 完成：`seq-major`、16-seq 向量 chunk + `N<=2` 标量快速路径；也可以选择 host 构建 `(total_blocks, 2)` int32 表（`table` 每次调用计建表+H2D，`table_reuse` 按 `(dev, lens_tuple, BM)` 缓存——适合 once-per-forward 多 layer 复用）。实测：`scan_default` 1.1795x、`scan_loop` 1.1204x、`scan_static` 1.1338x、`table_charged_each_call` 0.8857x（负收益）、`table_reuse_cached` 1.1847x。
- 派发阈值：`chunk_blocks * N > ratio * total_blocks`（默认 ratio **1.05**，严格 `>`；uniform ratio=1.0 与 N=1 走矩形）；参数化无 shape 白名单。
- `tg=16` 生产 fork 的 compact grid 用 3-tuple `(total_blocks, tg, 1)` 传给 direct launcher（即使只读 pid0/1）；若 kernel 需要 z 维度语义，必须显式改写。

## 空 CTA 成本校准：约 1.2 ns 而非 24.7 ns

### 两个数字的来源与差距

内部经验文档在启动前引用了一份研究先验：mixed `1024/4` 每层 1,984 个空 CTA、30 层 GDN delta 增加 +1.47 ms，推出“约 **24.7 ns/空 CTA 有效成本**”，并线性外推：

| 行 | 每层空 CTA | 历史先验 30 层估计 | C550 实测/基线对照 |
|---|---:|---:|---|
| `P=1024, D=4` (`[1024,1,1,1,1]`) | 1,984 | +1.47 ms/30 | preproc mixed/skew geomean 1.1618x/1.1587x；full30 D15 45.05→42.54 ms（+2.52 ms/30） |
| `[8189,1,1,1]` (D=3) | 12,240 | 9–12 ms/30 | 远低于先验；主要提升来自 DPC 稀释消除 |
| `P=8192, D=15` | 61,200 | ~46 ms/30 | 同上 |
| `P=32768, D=4` | 49,104 | ~37 ms/30 | 同上 |
| `P=32768, D=15` | 245,520 | ~184 ms/30 | 同上 |

实测结论（内部 C550 档案）：**空 CTA 成本约 1.2 ns/个**，与 24.7 ns 相差 20 倍；历史数字来自不同平台/不同 kernel 旧实验折算，不能套用于 C550 的 fused preproc。完整 30 层 GDN D=15 链仅节省 2.52 ms（45.05→42.54 ms），而不是先验预期的 9–46 ms。

### 什么时候值得做 grid compaction

| 场景 | 空 CTA 占比 | 主要瓶颈 | 决策 |
|---|---|---|---|
| 纯 N=1（`[P]`） | 0 | kernel 自身工作量/带宽 | 保持矩形；compact 只增加 prologue/扫描成本 |
| 均匀 ragged（`[2048]*4`, `[128]*11`） | 0 | 同矩形 | `ratio <=1.05` 判为矩形；不改 |
| 尾部有 1-token 短行（D=1） | 较少 | 少量 DPC 稀释 + host floor | 收益约 1.00x；**不要**为 D=1 特意重构 grid |
| mixed/skew 且 `D>=4` 或高度倾斜 | 大量 | **8-DPC mod-8 有效 CTA 集中** | 值得 compact；收益随 D/倾斜增长（P1024 D15 ~2x、8k/32k D15 1.26–1.32x） |
| 小 T（≤1024） | 视 D | ~50 µs host/Python wrapper + tiny kernel | 先做静态 launch 缓存/graph-replay 对照；preproc 收益上限被 host 吞噬（full30 1.0170/1.0112） |

**反例**：把“空 CTA 约 1.2 ns”误当成“空 CTA 为零成本”而不做 compact，在 D=15/倾斜行上会损失 25–200% preproc 时间；反过来，把 24.7 ns 当成本，在 D=1 或纯 N=1 上做复杂重映射，会把 host 开销和编译变体数提上去而收益约 0。判断依据应是**有效 CTA 的 DPC 分布 + 实测 row/chain 收益**，不是单一空 CTA 计数。

## Attention ragged grid：head-first 与 mode1/mode3

### 三种 grid 轴序

对 C550 mcTriton extend attention（BM/BN、tile 配置相同，只改 grid 轴序与 program_id 映射）：

| grid 模式 | grid 形状 `(x, y, z)` | program_id 映射 | 等价线性序（示例） |
|---|---|---|---|
| 旧 mode0（frozen baseline） | `(batch, 8, num_blocks)` | `cur_seq=pid0, cur_head=pid1, pid_m=pid2` | `seq + batch*head + batch*8*block` |
| head-first（staging 默认） | `(8, batch, num_blocks)` | `cur_head=pid0, cur_seq=pid1, pid_m=pid2` | `head + 8*seq + 8*batch*block` |
| mode1 | `(num_blocks, 8, batch)` | `pid_m=pid0, cur_head=pid1, cur_seq=pid2` | `block + nb*head + nb*8*seq` |
| mode3 | `(8, num_blocks, batch)` | `cur_head=pid0, pid_m=pid1, cur_seq=pid2` | `head + 8*block + 8*nb*seq` |

公开 `sglang@1c1ca8ba` 的 `extend_attention.py:480-500` 基线仍用 `cur_seq=program_id(0)`、`cur_head=program_id(1)`、`cur_block_m=program_id(2)`（即 seq-first 的旧轴序），并在入口按 `cur_block_m * BLOCK_M >= cur_seq_len_extend` 提前返回；这解释了为什么 ragged 多序列时不同轴序会改变空/短 CTA 与有效 CTA 的排布。

### 实测结果与选择谓词

内部 C550 的 64 行 covered-v2 grid probe（5 行 fallback 跳过；graph-replay device 时间中位数，非正式 AB 验收；hf=head-first `(8,batch,nb)`）：

| 行类别 | 说明 | 结果 |
|---|---|---|
| batch=1 全部行（51 行） | 旧 mode0 `(1,8,nb)` vs hf `(8,1,nb)` | 线性 CTA 序完全相同（`head + 8*block`），hf/mode0 geomean **1.0009**（0.09% 噪声内） |
| batch=1 q8192 长前缀（17 行，prefix≥8192） | mode1 vs hf | geomean **1.0390**，范围 **1.0304–1.0563**（+3.0–5.6%）；例：p16384 28052.2→26555.9 µs (1.0563)、p32768 52169.1→50561.7 (1.0318)、p40960 64163.1→61071.7 (1.0506)、p114688 172016.9→166838.2 (1.0310) |
| batch=1 q8192 小 prefix | mode1 vs hf | p512 **0.9336**、p1752 **0.9648**、p2942 **0.9659** → mode1 回归；谓词 `max_ext>=4096 and prefix_tokens*2>=max_ext` 排除 |
| ragged batch=2（3 行） | 旧 mode0 vs hf | hf/mode0 geomean **1.8901**（即 ~1.9x parity 锁：旧 grid 约慢一倍） |
| ragged batch=2（3 行） | mode3 vs hf | geomean **1.0057**（0.9975–1.0151）→ 几乎无增量 |
| ragged batch=2（3 行） | mode1 vs hf | 0.9814 / 0.9707 / 1.0265（prefix=3014 行偏好 mode1） |
| ragged batch=3 `q=3815/3137/1240 p=19838` | mode1 vs hf | **+7.35%**（14232.4 vs 15278.8 µs；+6.1% vs 旧 mode0 15097.2 µs） |
| ragged batch=3 `q=2641/3121/2430 p=2705` | mode3 vs hf | +2.11%（2780.4 vs 2839.2 µs） |
| ragged batch=3 `q=4680/2290/1222 p=3618` | mode1 vs hf | +1.46% |
| ragged batch=3 p0 / N=4 p0 / N=11 p0 | mode1 / 旧 mode0 | mode1 在 N3 p0 仅 **0.777x** vs hf；N11 旧 mode0 59.3 vs hf 60.0 µs（hf 慢 1.2%，可忽略） |

**部署建议**：

1. 默认保留 head-first `(8, batch, num_blocks)`，不要回退旧 `(batch,8,num_blocks)`：N=2 ragged 的 ~1.9x 收益几乎全部来自 head-first 本身。
2. 只对 `batch==1` 且 `max_ext>=4096 and prefix_tokens*2>=max_ext` 的长前缀行走 mode1 `(num_blocks,8,batch)`，拿到 +3.0–5.6% 额外收益；不要对小 prefix（prefix < 2×extend）或 ragged 短行启用 mode1，否则有 0.93x / 0.78x 级回归。
3. mode3 可选用于 batch=2 长不等的行（相对 hf 最多 +1.5%，不回归超过 0.2%），若追求最小代码面可直接删除，由 head-first 覆盖主体收益。
4. 轴序改动必须同步更新 host dispatch/predictor/网格缓存键（如 `select_v2_grid_mode`/`_V2_DISPATCH_CACHE`），否则预测量到的 route 与实际 launch 不一致；还要保持 grid 尺寸在非默认 stream / CUDA Graph 下稳定。

### 与可选 verify split-KV 的轴序对比

公开 `verify_splitkv.py:155-162` 的 stage1 grid 为 `(bs, head_blocks=1, n_splits)`，`cur_batch=pid0`、`cur_head=pid1`、`split_kv_id=pid2`，即在 `bs` 较大时沿 batch 最内轴铺开；在 C550 的 variant 中把 `BUDGET=208` 的 resident CTA 波次按每行 active splits 重新分配（见 [C550 Split-KV verify 与 extend-attention 契约](../../../kernel/shared/optimizations/c550-splitkv-verify-and-extend-attention-contracts.md)），网格 seam 与 attention 的 `(batch,8,nb)` 同属“决定性轴放最内会放大短行集中”的一类问题。

## Shared memory 悬崖与占用率

### 32,768 B 档位为什么重要

C550 shared 64 KiB/AP 下，**每 CTA 32768 B 恰好允许 2 CTA/AP**；一旦超过 32768 B，哪怕只多 2 KiB，也会掉到 1 CTA/AP，resident wave 从 208 腰斩到 104：

| Kernel / 变体 | shared/CTA | regs（MTREG / STREG / spills） | CTA/AP | resident wave / 备注 |
|---|---:|---|---:|---|
| verify splitkv v6 stage1（D/2-split PV） | **32768 B** | 256 / 5 spills | 2 | **wave 208**；BN32 + D/2 PV 使 shared 停在 32 KiB 档 |
| verify splitkv v6 stage2 | 4096 B | 246 / 0（n_splits≤104；s208 为 256/42） | 2 | 合并 kernel |
| verify fused stage2 | 34816 B | — | 1 | 超过 32 KiB 档 |
| extend attention `_fwd_kernel_v2` / `_fwd_kernel_v2_group` | 32768 B | 240/246 MTREG / 0 spill | 2 | 2 CTA/AP；group64 1.1125x |
| extend attention `_fwd_kernel_v2` qdirect 变体 | **59392 B** | — | 1 | 编译被拒（shared 超档；指令 2783 vs 2715） |
| AOT extend GQA normal/split（512 thread） | 43008 B | 242 MTREG / 52 STREG / 0 spill | 1 | staticMaxWarps/PEU=2（8 waves/AP）→ 1 CTA/AP；q8192 p≥32k 1.45x |
| AOT extend GQA merge | 0 B | 36 MTREG / 40 STREG | — | 纯合并 |
| GDN compact scan | 1024–2048 B | ≤234 regs / 0 spill | 多 CTA/AP | 12 变体 max 234 regs、0 spill、shared ≤2 KiB、scratch 0 |
| GDN `pln2` 配置 | **67584 B** | — | — | >65536 B → OOM |

### 设计检查清单

1. **先算 shared 档位再看 tile**：目标 `2 CTA/AP` 时把每 CTA shared 控制在 ≤32768 B；超出后收益必须按“wave 由 208 降至 104”重新估算，而不是沿用原 A/B 对比。
2. **检查 512-thread CTA 的 wave 占用**：512 thread = 8 waves/CTA；在 `staticMaxWarps/PEU=2` 下每 AP 只能放 1 个 8-wave CTA，因此即便 shared 是 32 KiB，AOT 512-thread 路径的 resident wave 也是 104 而非 208。把 CTA 改成 256 thread（4 waves）时，shared/寄存器也随之变化，必须整体重算。
3. **shared 不是唯一悬崖**：regs 242–256 已贴近每 lane 256 MTREG 上限；256-thread 时 `2048/256=8`、`131072/(256*256)=2` → 仍可为 2 CTA/AP，但只要 regs 提升或 spills 出现（例如某些 verify stage2 s208 为 256 regs/42 spills），实际占有与吞吐会先被寄存器/spill 吞掉。
4. **tile 涨幅按比例检查**：BN16→BN32 或增加 stages 会让 shared 近似翻倍/线性涨；例如 BN32 + D/2 PV 之所以停在 32 KiB，是因为把 PV 的 D 维拆成两半（每个 CTA 只装 D/2 的 V 半块）；若改回整 D 或加 Q 直加载（qdirect），会立刻突破 32768 B 档。
5. **记录 metadata 而不是凭感觉**：每个快路径编译变体都应落盘 `shared`、`n_regs`、`n_spills`、`staticMaxWarps/PEU`、`scratch`、`mcfatbin`，并在日志里写明预期 CTA/AP；与 [mcTriton 布局/寄存器门禁](../../../kernel/shared/guides/mctriton-c550-launch-binder-abi-and-layout-gates.md) 的 gate 保持一致。

## Trick / Pitfall 五问表

| 触发信号 | 可能误判 | 应做决策 | 最小验证 | 停止条件 |
|---|---|---|---|---|
| mixed/skew 行在 `chunk_blocks` 为 8 的倍数时明显变慢，但空 CTA 数并不巨大 | 只按空 CTA 数判断，认为不值得 compact | 计算短行有效 CTA 的线性编号 mod 8；若集中到同一 DPC，优先 compact 或改轴序 | 打印 `total_blocks`、有效/空 CTA 表；跑 compact vs rect 的 row/chain A/B | 有效 CTA 已均匀分布或 D=1/均匀行（ratio≤1.05）时停止做 compact |
| 看到历史资料写“~24.7 ns/空 CTA、9–46 ms/30 层” | 直接按先验写收益目标，或把空 CTA 当唯一瓶颈 | 以实测 ~1.2 ns/空 CTA 与 full30 实测（+2.52 ms D15）为准；查有效 CTA 的 DPC 集中度 | 二行长扫描/空 CTA 校准 + chain30/full30 绝对 ms 对照 | 任何未实测的空 CTA 单价不得写进估算或卡 |
| batch=2 ragged 沿用旧 `(batch,8,nb)` grid | 以为必须设计复杂 mode3 才能提速 | 先切 head-first `(8,batch,nb)`；N=2 的 ~1.89x 收益主要来自它；mode3 仅 +0.57% | 对比旧 mode0/hf/mode3 的 N=2 三行 device 时间 | batch=1 时不要用 mode1 对短 prefix 行（0.934x）；无长前缀谓词时禁用 mode1 |
| 想把 mode1 `(nb,8,batch)` 作为全局默认 | 只看到 q8192 长前缀 +3–5.6% | 加谓词 `max_ext>=4096 and prefix_tokens*2>=max_ext`；排除小 prefix 与 ragged 短行 | 复跑 q8192 p512/p1752/p2942（应排除）与 N3 p0（0.777x）与控制行 | 谓词未覆盖或出现任意 production 行 <0.98 时不得上线 mode1 |
| shared 从 32768 B 微调到 34816/43008/59392 B 后吞吐骤降 | 只看 tile 时间或寄存器，不看占用率档位 | 重算 CTA/AP 与 resident wave（208→104 或 1 CTA/AP）；超过 32768 B 就按新 wave 重做屋顶线/AB | kernel metadata 的 shared/regs/静态 warp + per-row/chain 实测 | 无法回到 ≤32768 B 档或 2 CTA/AP 收益不足时拒绝该变体（如 qdirect 59392 B 直接拒编） |

## 源码与实践证据

| 来源 key | 文件 / 行段 | 核对结论 |
|---|---|---|
| `sgl-extend-grid` | `sglang/python/sglang/kernels/ops/attention/extend_attention.py:480-500` | 公开基线 `_fwd_kernel` 使用 `cur_seq=program_id(0)`/`cur_head=program_id(1)`/`cur_block_m=program_id(2)` 与按 `cur_block_m*BLOCK_M >= cur_seq_len_extend` 早退；轴序是调度行为的直接来源之一 |
| `sgl-verify-grid` | `sglang/python/sglang/kernels/ops/attention/verify_splitkv.py:155-162` | split-KV stage1 grid `(bs, 1, n_splits)` 的 `cur_batch=pid0`/`cur_head=pid1`/`split_kv_id=pid2` 映射；对比 C550 wave-budget 重排 |
| `mt-triton-arch` | `mcoplib/mcoplib/triton_causal_conv1d_fwd.py:11-22` | MACA Triton backend 的 capability 80 = xcore1000/xcore1008，与 C550-PL 运行时镜像一致 |
| `exp-verify-splitkv` | 内部 C550 经验档案 04 第 37 行 | 资源基线：104 AP、64 KiB shared、131072 regs、2048 threads、wave 208、occupancy 计算 |
| `exp-extend-prefix` | 内部 C550 经验档案 05 第 24、31–32 行 | N2 hf/mode0 1.89x、mode1/hf +3.9%、N3 p19838 +7.35%、small-prefix 0.934x、59392 B→1 CTA/AP、pln2 67584 B>65536 B |
| `exp-splitkv-weka` | 内部 C550 经验档案 06 第 31 行 | v6 D/2-split PV：stage1 shared 32768 B→2 blocks/AP、wave 208、regs 256/5 spills；stage2 4096 B |
| `exp-weka-long` | 内部 C550 经验档案 07 第 21、35 行 | qdirect shared 59392 B 编译拒；32768 B→2 CTA/AP；BM128/nw8 318 spills/0.0486x |
| `exp-gdn-grid` | 内部 C550 经验档案 10 第 12、28、37–38 行 | 8-DPC mod-8 机制；空 CTA 实测 ~1.2 ns vs 历史 24.7 ns；full30 D15 +2.52 ms；mixed/skew/chain30 收益；tiny host ~50 µs |

## 未决问题与验证边界

- **证据来源边界**：本卡的 C550-PL 实测数字——8-DPC mod-8 别名、空 CTA 约 1.2 ns/个、full30 D15 +2.52 ms、mixed/skew 1.1618/1.1587、chain30 1.1831/1.1793、full30 1.0170/1.0112、N2 旧 grid ~1.89x、head-first/mode1/mode3 比值、59392 B/32768 B/67584 B 档位——来自**内部 C550 算子调优经验档案（2026-12-24）**；本仓未在物理 C550 上重新跑 grid probe、空 CTA 校准或延迟基准，统一以 `local_only: true`、`status: draft`、`verify.unverified` 提供。
- **基线继承边界**：104 AP、64 KiB shared、131072 寄存器、2048 threads、wave64、8 DPC 为 C500 runtime-verified / C550 family-inherited；C550-PL 上的具体设备查询与 SKU 差异仍需上机核实；8 DPC 的每 DPC 13 vs 13–14 AP 冲突仍列在 [硬件冲突登记](hardware-conflict-register-and-verification-plan.md) 未裁决。
- **机制推断边界**：8-DPC mod-8 的“linear_id → DPC = mod 8”是对观测到的稀疏活性集中的合理解释与设计约束来源，但 C550 的硬件 CTA 分发器在多个 resident wave/抢占/异构 CTA 资源下的精确映射未由硬件计数器直接证明；ragged N=2 的“parity 锁”同样来自观测比值，AP/DPC 级逐 CTA 计时未采样。网关/编译器版本变化后应重跑 grid probe 验证谓词。
- **未测/不推断项**：未测不同 `tg`（head group）或 `BLOCK_M` 下 mod-8 别名的阈值变化；未测 >16-seq 的非 16 倍数 tg 配置；未测 C600-U 或其他 arch 上的 DPC/波长差异（C600-U mpc=28/32 不可照搬 104/208 常数）；未测空 CTA 在极小 kernel（<20 µs）与共享主机 load 下的噪声贡献；未把 1.2 ns 外推到其他芯片或 DMA/通信 kernel。
- **落地前检查**：新增 compact/mode 谓词前，必须附：CTA/空 CTA 计数表、有效 CTA 分布（或 grid probe）、ratio/prefix 谓词边界行（含 D=1、uniform、N=3 p0、小 prefix）、编译 metadata（shared/regs/spills/staticMaxWarps）与 production 行 floor 0.98 检查；缺任一项不得把调度改动写成通用结论。
