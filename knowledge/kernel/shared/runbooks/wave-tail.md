---
type: Runbook
title: Wave tail 与 Grid 量化
description: kernel 平均吞吐远低于每 block 工作量暗示值，最后波次多数 AP 空闲；记录 104 AP/4 PEU/8 waves-per-PEU 几何、105 块例子、persistent/ReLU 反例、split-K/调度选择和 tail 指标。
tags:
- task.debugging
- task.optimization
- topic.parallelism
- topic.performance
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/wave-tail.md
  locator: wiki/patterns/wave-tail.md
- key: device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L11-L51
  locator: sources/experiments/exp-c500-device-query.md#L11-L51
- key: arch-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L17-L41
  locator: sources/docs/metax-c500-architecture.md#L17-L41
- key: kernel-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L12-L28
  locator: sources/docs/metax-kernel-optimization.md#L12-L28
- key: trace-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-trace-report.md#L16-L27
  locator: sources/docs/metax-trace-report.md#L16-L27
- key: c500-guide
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L250-L262
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L250-L262
aliases:
- pattern-wave-tail
- wave-tail
- grid-quantization
- tail-effect
- load-balancing
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- last-wave-idle-aps
- throughput-below-per-block-work
- 105-blocks-tail
steps:
- 计算 grid_blocks 与每 AP 可驻留 block 数的关系；查 grid%104（或 208 等实际倍数）与每 block 耗时差异。
- 读 wif_p75/p25>2、dpc_compute_imbalance>20%、achieved vs dispatched waves 与 timeline 最后 blocks 的 start/end；不要用 effective_occupancy 判 tail。
- 按原因处理：tile 数不足→split-K/小 tile；每块成本不同→动态/持久调度或 grouped persistent；静态不均→atomic tile counter/元数据调度；边缘 tile→小 tile/专用 edge kernel；ragged→按估算块数分桶。
- 对照最近 104 倍数/persistent 版本并在同形状 A/B；若时间不动，tail 非限制因素，回 roofline/launch 诊断。
exit_criteria:
- tail 指标与 A/B 表明末波 imbalance 显著下降，且整体时间/正确性通过；或排除 tail 根因。
- 调度器不超常驻容量、不依赖非驻留 CTA，且 workspace/grid 合同一致。
rollback: 回退到原调度/grid；若 split-K/persistent 增加 combine/占用成本使结果更差，撤销并回到已测基线。
claims:
- id: geometry-and-conventions
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - device-query
  - arch-notes
  - kernel-notes
  - trace-notes
  - c500-guide
  locator: sources/experiments/exp-c500-device-query.md#L11-L51; sources/docs/metax-c500-architecture.md#L17-L41; c500-optimization-guide.md#L250-L262
  note: 运行时：104 AP、wave64、2048 threads/AP；architecture：4 PEU/AP、8 resident waves/PEU。旧 Wiki 公式 block_waves=ceil(grid_blocks/(104*blocks_per_ap))，每 AP 1 block 时 105 blocks 需 2 波且第二波只 1 block。当前 c500 guide L250-262 建议 multiples of 104 但注释写 108（A100 遗留），103/104 公式与 108 注释矛盾，应以运行时 104 与实测为准。
- id: tail-signals-and-cases
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - old-wiki
  - trace-notes
  - c500-guide
  locator: wiki/patterns/wave-tail.md; sources/docs/metax-trace-report.md#L16-L27
  note: 旧 Wiki trace 约定：wif_p75/wif_p25>2、dpc_compute_imbalance>20%、achieved vs dispatched waves、Average Wave life cycles；AP busy Duty 单位不明确仅作语境。旧 Wiki 记录 ReLU 0.472/0.463/0.455（persistent104/1664/full8192）反例与 BF16 GEMM 0.66x-1.98x 形状表（当前 mcoplib 39511c53 指南不含该节，未本地复现）。
gaps: []
---
# Wave tail 与 Grid 量化

## 症状与触发条件

- 平均吞吐远低于每 block 工作量暗示值，最后一批 block 只剩少数 AP 活跃。
- 典型：105 个等成本 block 跑在 104 AP；decode GEMM 仅 3 M-tiles × 64 N-tiles；grouped GEMM 某 expert token 4× 于其余；attention decode 每 sequence 一 block。
- Tail 是**时间域不均**，不是驻留问题：即使每 block 内 occupancy 完美，末波也可能浪费近半时间；反过来 grid 是 104 倍数也可能因每 block 成本不同而 tail。

## 诊断证据与机制

### Wave 算术

C500（`exp-c500-device-query.md:11-51`、`metax-c500-architecture.md:17-41`）：104 AP、4 PEU/AP、8 resident waves/PEU、wave=64、2048 threads/AP；一个 block 映射一个 AP 并分 wave 到其 PEU。

```
block_waves = ceil(grid_blocks / (104 * blocks_per_ap))
```

每 AP 1 block 时，105 blocks 需要 2 个 block-waves：第二个仅 1 block、103 AP 空闲。若每 AP 可驻留 2 block，有用倍数是 208 而非 104，由 shared/寄存器决定。旧 Wiki 提示“用 104 的倍数”只是必要条件；当前 `c500-optimization-guide.md:250-262` 公式用 104，但代码注释写 "Round up to multiple of 108"（与运行时 104 冲突，108 是遗留），不得按 108 规划。

### 指标与判读

| 信号 | 规则（旧 Wiki trace 约定） | 判读 |
|---|---|---|
| `wif_p75 / wif_p25 > 2` | wave-in-flight 四分位差 | 末波负载明显更少 |
| `dpc_compute_imbalance > 20%` | DPC 级 compute cycle 差 | 8 DPC×13-14 AP；tail 表现为 DPC 不均 |
| `achieved waves` vs `dispatched waves` | 并发实际运行比例 | 小 grid 下大差距为调度/tail 特征 |
| `Average Wave life cycles` | 每 wave 时长 | 末波短、前波长 |
| mcTracer blocks 时间线 | 每 block 起止 | 最后 block 独自完成 |
| `effective_occupancy_pct` | **不用于 tail** | 只测驻留，不测驻留持续多久 |

旧 Wiki 记录的反例：ReLU `[1024,16384]` fp32 C500 上 persistent 104 blocks 0.472、grid 1664 0.463、full 8192 0.455；104 与 1664 都是 104 倍数，非倍数 8192 反而更好，因为流式 kernel 已带宽受限，调度无法改善（当前 mcoplib 39511c53 指南不含该节，未本地复现）。BF16 GEMM 形状表（旧 Wiki）0.66x（narrow N）到 1.98x（wide N）说明极端 aspect ratio 下 tile 量化/调度可造成约 2×差异。decode `gate_up_proj`（M=10,K=1536,N=17920）M=10 仅少数 M-tile，同时因需读全权重也是 memory-bound 候选——先分类再选 split-K/persistent。

### 候选调度（按机制）

- M×N tile 数不足（small M/N、decode）：`split-k` 增加 K 并行，代价 workspace/combine；或更小 tile 增加块数。
- 每块成本变化（grouped/MoE 变长 expert）：分组 persistent + 动态 claim/tile counter 或元数据分片；避免每 expert 一次 launch。
- 静态分区不等：atomic tile counter、metadata-aware 调度；注意调度 atomic 成本（atomic-contention）。
- 边缘 tile 浪费：减小 tile 或专用 edge kernel；ragged batch 按估计 block 数而非每序列固定 split 分桶。
- ≤104 的网格不自动差（小 kernel 可能 launch-bound），也不自动无 tail。

## 处置步骤

1. 算 `block_waves`、grid 与每 AP 驻留 block 数；在波形不同位置（104/105/208/1664/8192 或当前 shape）测 A/B。
2. 用 mcTracer 看最后 blocks 起止及 kernel 间 gap（区分 launch-bound）；读 WIF 四分位/DPC imbalance/achieved-dispatched waves。
3. 先排除 memory/compute roof：若已达包络，tail 修不越过 roof。
4. 按原因选 split-K、persistent/dynamic 调度、tile reshape 或 grouped persistent；设计静态/atomic/metadata 调度时验证常驻容量与 workspace/grid 一致。
5. 同形状正确性与时间 A/B；若时间不动，回到其他 bound。

## 退出条件与回滚

- 退出条件：末波 imbalance 指标与 A/B 时间改善，或证据表明 kernel 不在 tail 限制；调度器不越常驻容量、不依赖非驻留 CTA。
- 回滚：撤销无效 split-K/persistent；若 combine 成为新 tail 或 occupancy 降低导致更慢，恢复基线。

## 反例与停止条件

- **反例：104 的倍数即无 tail。** 1664 块实测劣于 8192（旧 Wiki 记录）；驻留、tile 成本与 roof 决定。
- **反例：AP 数是 108。** 运行时查询 104；108 出现在指南遗留注释/“round up to 108”。
- **反例：split-K 免费并行。** 加 workspace、partial 流量与 combine；split 过多 combine 成新 tail。
- **反例：用 occupancy 诊断 tail。** 它测驻留不是持续时间；用 WIF/DPC/timeline。
- **反例：小 shape 一定 tail-bound。** 可能是 launch-bound（kernel 间 gap）。
- **反例：104 AP/8 waves 是 C550 实测。** 家族继承起点，C550 需复测。
- **停止条件：** 未测 tail 指标与近邻 grid/persistent A/B 前，不把性能问题归因于 wave tail。

## 参考与旧链接

- 旧 Wiki 页面：[wave-tail](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/wave-tail.md)（`pattern-wave-tail`，`confidence: source-reported`）
- 相关卡：[low-occupancy](low-occupancy.md)、[launch-bound](launch-bound.md)、[moe-expert-imbalance](moe-expert-imbalance.md)、[tail-effect](../optimizations/tail-effect.md)、[wave-filling-tiles](../optimizations/wave-filling-tiles.md)、[split-k](../optimizations/split-k.md)、[persistent-kernels](../optimizations/persistent-kernels.md)

## 旧链接保留

- [pattern-compute-bound](compute-bound.md)
- [hw-maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)
- [hw-c500](../../../metax/hardware/guides/c500.md)
- [kernel-grouped-gemm](../operators/grouped-gemm.md)
- [kernel-flashmla](../operators/flashmla.md)
