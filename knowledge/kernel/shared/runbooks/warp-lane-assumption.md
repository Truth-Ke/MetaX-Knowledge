---
type: Runbook
title: 手写归约与 scan 中的 32-lane warp 假设
description: C500/C550 硬件 wave=64，但 CUDA 代码常硬编码 32-lane fold；记录 TileOPs segmented scan 在 C500 的实测错误、当前树 WARP_LANES 现状与多段测试规则。
tags:
- task.debugging
- task.validation
- topic.parallelism
- topic.operators
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/warp-lane-assumption.md
  locator: wiki/patterns/warp-lane-assumption.md
- key: exp-scan
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-tileops-scan-segments.md#L50-L85
  locator: sources/experiments/exp-c500-tileops-scan-segments.md#L50-L85
- key: commit-739
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/73995db72b31.md#L25-L53
  locator: sources/commits/tileops-metax/73995db72b31.md#L25-L53
- key: tileops-utils
  role: implementation
  snapshot: practice-tileops-86be53a7
  resource: https://gitee.com/metax-maca/TileOPs-Metax/blob/86be53a72c12b8dedf31edee53683194bd7deaf2/src/tileops/_utils/utils.py#L9-L11
  locator: src/tileops/_utils/utils.py#L9-L11
- key: tileops-cumulative
  role: implementation
  snapshot: practice-tileops-86be53a7
  resource: https://gitee.com/metax-maca/TileOPs-Metax/blob/86be53a72c12b8dedf31edee53683194bd7deaf2/src/tileops/_kernels/reduction/cumulative.py#L30-L66
  locator: src/tileops/_kernels/reduction/cumulative.py#L30-L66, L183-L258, L305-L316
- key: device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L11-L35
  locator: sources/experiments/exp-c500-device-query.md#L11-L35
aliases:
- pattern-warp-lane-assumption
- warp-lane-assumption
- warp-32
- segmented-scan
- warp-lanes
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- first-segment-correct-later-wrong
- scan-reduction-32-lane
- c500-multi-segment-failure
steps:
- grep 硬编码 lane/warp 常量：WARP_LANES、32、0x1f、__shfl_down_sync mask、threadIdx.x % 32、uint32 match mask。
- 从目标后端读取实际 wave 宽度（C500 查询为 64），不要沿用模板/指南的 32。
- 测试跨至少两个 segment 的 scan/reduction（N>segment_size），逐段边界对比 FP32/父提交，不只比最终和。
- 优先使用共享内存树或后端 warp primitive；若保留手写 fold，断言 wave 宽度并加多段回归。
exit_criteria:
- 在目标芯片上跨段/跨 wave 测试与参考一致；wave 常量来自设备/后端而非硬编码 32。
- 若使用共享内存/后端 primitive，验证同步与数值；手写路径记录断言与覆盖范围。
rollback: 回退到使用后端 wave 宽度或共享内存的 scan/reduction 实现；不要从 C500 结果外推其他芯片。
claims:
- id: measured-scan-regression
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
  evidence:
  - exp-scan
  - commit-739
  - device-query
  locator: sources/experiments/exp-c500-tileops-scan-segments.md#L50-L85; sources/commits/tileops-metax/73995db72b31.md#L25-L53
  note: C500 实验（mixed raw/derived；tilelang 0.1.9+maca，child 73995db7 vs parent 2c3d069a）：cumsum(2,65536) 尾值 child 1,065,353,728 vs parent/torch 65,536；cumprod(2,16384)*1.001[0,8190] child inf vs parent 3,594.96/torch 3,594.87；长度 8192 单段正确。旧 Wiki 归因为 per-thread/warp fold 的 32-lane 假设在 64-lane wave 上错位；TileLang 0.1.11/0.1.15 与 C550 未验证。
- id: current-pin-hazard
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
  evidence:
  - tileops-utils
  - tileops-cumulative
  locator: src/tileops/_utils/utils.py#L9-L11; src/tileops/_kernels/reduction/cumulative.py#L30-L66, L183-L258
  note: '本地 TileOPs 固定快照 86be53a7 的 _utils/utils.py 仍定义 WARP_LANES: int = 32、WARP_SHUFFLE_STAGES=log2；cumulative.py 仍用 WARP_LANES 做 warp parts 与 segment fold。该固定快照当前未在本仓用 C500 运行验证，不能把 73995db7 实测失败直接等同于 86be53a7 失败，也不能假设已修复。'
gaps: []
---
# 手写归约与 scan 中的 32-lane warp 假设

## 症状与触发条件

- Scan/reduction 在短行（单 segment）正确，长行（多 segment）从第二段起漂移；第一段/块正确，后续错误。
- 无 launch 错误，数值看似合理但明显错误（有时 `inf` 或远大于真值）；同一代码在 NVIDIA 32-lane 目标上正确而在 MACA 失败。

## 诊断证据与机制

**已测 C500 案例（限定于固定 pin/toolchain）：** `exp-c500-tileops-scan-segments.md:50-85` 记录 TileOPs `73995db72b31` 在 C500 + `tilelang 0.1.9+maca` 上以手写 warp fold 替换编译器 reduction 后：

| 用例 | child `73995db7` | parent `2c3d069a` / torch |
|---|---|---|
| cumsum last `(2,65536)` | 1,065,353,728 | 65,536 |
| cumprod `[0,8190]` `(2,16384)`, 1.001 | `inf` | 3,594.96 / 3,594.87 |
| cumsum last `(2,8192)` | 8,192 | 8,192 |

第一段正确、后续段错误，定位到 `_segment_totals_kernel` 的 fold；旧 Wiki 归因为 `WARP_LANES=32` 假设与后端 64-lane wave（`exp-c500-device-query.md:11-35` wave_size=64）不匹配。该记录为 mixed raw/derived 证据，raw log 部分遗失后重跑保留 stdout/stderr；TileLang 0.1.11/0.1.15 与 C550 未验证。

**当前固定树现状：** 本地 TileOPs `86be53a7` 的 `src/tileops/_utils/utils.py:9-11` 仍定义 `WARP_LANES: int = 32`，`cumulative.py:30,65-66,183-258` 仍以其做 warp parts/segment fold。这是潜在同源风险；本仓未在 C500 运行该固定快照，不能断言必然失败或已修复，需按当前 toolchain 重新实测。旧 Wiki 还记录 mcTlass 厂商副本同时存在 64-thread warp 与 32-lane epilogue map（dormant slices），列为代码审查线索而非已测失败。

## 处置步骤

1. 搜索手写 fold 中的硬编码：`WARP_LANES`、`32`、`0x1f`、32-bit shuffle mask、`threadIdx.x % 32`、`uint32 __match_any_sync`。
2. 从设备查询/后端常量获取实际 wave 宽度；不要从 CUDA 模板的 `NUM_THREADS_PER_WARP` 推断。
3. 至少测试跨两个 segment 的输入（`N > segment_size`），逐段检查前缀/后缀边界与最终值；与父提交或 torch FP32 参考做 differential。
4. 若移植手写 fold，优先改成后端 wave 宽度、显式断言，或换用 `T.sync_threads` 共享内存树/后端 warp primitive；在 C500 上复测。

## 退出条件与回滚

- 退出条件：多段 scan/reduction 在目标芯片与参考一致，wave 常量来自设备/后端；若采用替代实现，记录其同步与性能证据。
- 回滚：撤回 32-lane 手写 fold，恢复父提交/共享内存实现；不要把单段 8192 通过当回归依据。

## 反例与停止条件

- **反例：单段或小 shape 通过。** 失效只在跨 segment/wave 后出现；必须测多段。
- **反例：模板里写 `NUM_THREADS_PER_WARP` 即适配后端。** 需确认后端实际 wave 宽度与 fold 分组一致。
- **反例：把 73995db7 的实测失败直接推广到所有 TileOPs 版本。** 需在当前 pin/toolchain 复测；反之也不能因当前 pin 未测就认为安全。
- **停止条件：** 未在多段输入上验证且未核对 wave 常量，不得签收 scan/reduction 改写。

## 源仓补充证据

本地源仓 `metax_kernelopt_wiki` 中 `operator-reduce`/sgemv/`4.sgemm_tt`/`2.reduction`/microbenchmark 的 32-lane 假设反例与 64-lane 正确写法对照另见补充卡 [maca-wave-reduce-and-32lane-counterexamples](../guides/maca-wave-reduce-and-32lane-counterexamples.md)；本卡原有公共来源、症状/步骤与 claims 保持不变。

## 参考与旧链接

- 旧 Wiki 页面：[warp-lane-assumption](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/warp-lane-assumption.md)（`pattern-warp-lane-assumption`，`confidence: source-reported`）
- 相关卡：[wave-reduction](../optimizations/wave-reduction.md)、[wave64-partial-mask](wave64-partial-mask.md)、[host-device-geometry-parity](../optimizations/host-device-geometry-parity.md)、[load-balancing](../optimizations/load-balancing.md)

## 旧链接保留

- [kernel-reduction-scan](../operators/reduction-scan.md)
- [hw-maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)
