---
type: Optimization
title: GEMM 与 Attention 的 wave 填充 tile 选择
description: 选择能填满整数个 wave 的 tile；更大 tile 只在其 grid 仍不超过一个 wave 时更好。记录 one-wave 守卫、形状规则、TileOPs/FlashMLA 锚点与 H200 收益不可迁移。
tags:
- task.optimization
- task.design
- topic.performance
- topic.operators
- topic.attention
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/wave-filling-tiles.md
  locator: wiki/techniques/wave-filling-tiles.md
- key: commit-tileops-selector
  role: implementation
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/60437414d718.md#L1-L30
  locator: sources/commits/tileops-metax/60437414d718.md#L1-L30
- key: tileops-heuristics
  role: implementation
  snapshot: practice-tileops-86be53a7
  resource: https://gitee.com/metax-maca/TileOPs-Metax/blob/86be53a72c12b8dedf31edee53683194bd7deaf2/src/tileops/_kernels/gemm/heuristics.py#L339-L355
  locator: src/tileops/_kernels/gemm/heuristics.py#L339-L355
- key: commit-tileops-varlen
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/f4b5d3e1e566.md#L1-L30
  locator: sources/commits/tileops-metax/f4b5d3e1e566.md#L1-L30
- key: commit-flashmla-small-bs
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/flashmla/30f7561775f7.md#L1-L30
  locator: sources/commits/flashmla/30f7561775f7.md#L1-L30
- key: exp-c500-device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L57-L117
  locator: sources/experiments/exp-c500-device-query.md#L57-L117
aliases:
- technique-wave-filling-tiles
- wave-filling-tiles
- tile-selection
- kernel-selection
- gemm
- attention
- roofline
- tile-scheduling
- occupancy-tuning
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: one-wave-guard
  kind: code
  section: one-wave 守卫与形状规则
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - commit-tileops-selector
  - tileops-heuristics
  - exp-c500-device-query
  note: TileOPs 历史 heuristics 中 64x192 tile 仅在不 split、grid 不超一个 wave 且 m>=8 时提供；本地 TileOPs 86be53a7 heuristics.py:339-355 仍有 one_wave_192 守卫（行号较旧 pin 漂移）。规则：grid=ceil(M/bm)*ceil(N/bn)，选择 grid<=waves_per_ap*APs 的最大 tile；小 M 先缩 block_m（FlashMLA s_q>=64->64、>=32->32、否则 16），窄 N 先缩 block_n。
- id: wave-filling-pitfalls
  kind: doc
  section: 反例与边界
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - commit-flashmla-small-bs
  - commit-tileops-varlen
  - exp-c500-device-query
  note: FlashMLA 30f75617 启发式按 block_m=32 而 dispatch 选 16 暴露不一致（只影响 num-splits 估计，非数值）；64x576 Q 在 72 KiB 对 64 KiB 上限会超共享内存；H200 的 435->133.5us 等收益为 source-reported 且不迁移到 C500/C550；one-wave guard 是只读源码的 shape-only 规则，未在 C500 实测。
gaps: []
---
# GEMM 与 Attention 的 wave 填充 tile 选择

选择能填满整数个 wave 的 tile；更大的 tile 只在其 grid 仍能放进一个 wave 时更好。该规则独立于 TMA/WGMMA，适用于 C500/C550（xcore1000，wave 64）；C500 运行时查询确认 wave 64 与 104 AP，C550 为 family-inherited 起点。

## one-wave 守卫与形状规则

旧 Wiki 的 anchor 来自 TileOPs `src/tileops/_kernels/gemm/heuristics.py:256-262` at `91622187`：

```python
# 64x192 is offered only unsplit, where its grid fits one wave and m holds at
# least 8 rows; split, past one wave or below 8 rows other tiles are faster.
one_wave_192 = bn == 192
if one_wave_192 and (
    bm != 64 or m < 8 or math.ceil(m / bm) * math.ceil(n / bn) > sm_count
):
    continue
if one_wave_192:
    rings = [(128, 3)] if nt else [(64, 5)]
```

该片段是真实 one-wave 守卫，不是 benchmark 结果；commit body 中的 H200 收益为 source-reported，不迁移到 C500/C550。本地 TileOPs 固定 clone `86be53a7` 的 `heuristics.py:339-355` 仍可见 `one_wave_192 = bn == 192` 守卫，但行号已相对旧 pin 漂移。

**规则：**
1. 计算 grid：`ceil(M/block_m) * ceil(N/block_n)`（attention 还乘 batch/heads），与 `waves_per_ap * APs` 比较。
2. 选择 grid **≤ 一个 wave** 的最大 tile；若问题需要多个 wave，优先较小/较多 tile。
3. 小 M 时先缩小 `block_m`（FlashMLA：`s_q >= 64 -> 64`、`s_q >= 32 -> 32`，否则 16）。
4. 窄 N 时先缩小 `block_n`；按 M 分层的 `block_n`（如 64/128/256）可在不改 M tiling 的前提下保持 wave 填充。
5. 不要在 cost 未计入归约流量时使用依赖 `M < 8` 或 split-K 归约的 tile（见 [technique-dispatch-cost-model](dispatch-cost-model.md)）。

```text
grid = ceil(M / block_m) * ceil(N / block_n)
waves = grid / (waves_per_ap * APs)
rule: block_m/block_n 需满足 waves <= 1 才选大 tile
```

## 反例与边界

- **启发式与 dispatch 不一致**：FlashMLA `30f7561775f7` 为 `seq_len_q < 32` 增加 16×16/4-wave tile，dispatch 按 `s_q` 分档选 blockM 64/32/16；但对 `s_q` 17..31 的 num-splits 启发式仍用 `block_m=32`，与 dispatch 选择 16 不一致——只影响 heuristic 的 split 估计与选择，不是数值 bug，但说明两份逻辑必须共享参数。
- **共享内存超限**：一个形状下填满一个 wave 的 tile 对另一形状可能超共享内存（旧 Wiki 例子：64×576 Q 需 72 KiB 超过 64 KiB 上限）。C500 每 AP/block 64 KiB 是运行时查询事实；C600U 的 128 KB/AP 不适用。
- **收益不可迁移**：TileOPs GQADense 在 H200 把行从 435→133.5 us、434→82.6 us；varlen packing 报告 3.0×/3.6× 与 9% overhead 模型——都是 H200/source-reported，不是 C500/C550 结果。
- **只读规则的边界**：one-wave/M>=8 与按 M 分层 block_n 规则是从源码读出的 shape-only 规则，未在 C500/C550 实测；在目标芯片做基准前不要启用更大 tile 或宣称收益。

## 参考与旧链接

- 旧 Wiki 页面：[wave-filling-tiles](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/wave-filling-tiles.md)（`technique-wave-filling-tiles`）
- 相关卡：[technique-occupancy-tuning](occupancy-tuning.md)、[technique-tail-effect](tail-effect.md)、[technique-persistent-kernels](persistent-kernels.md)、[technique-dispatch-cost-model](dispatch-cost-model.md)、[kernel-dense-gemm](../operators/dense-gemm.md)、[kernel-flash-attention](../operators/flash-attention.md)
- 旧来源：`commit-tileops-metax-60437414d718`、`commit-tileops-metax-f4b5d3e1e566`、`commit-flashmla-30f7561775f7`、`exp-c500-device-query`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`、`prerequisites`：kernel tile 形状是编译期或 dispatch 参数；已知目标 grid 形状与 wave size（xcore1000 为 64）。
