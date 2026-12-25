---
type: Optimization
title: host 启动几何与 device 分支谓词共享同一几何函数
description: 当 host grid 与 device 分支边界各自独立书写时会漂移，导致行被跳过或重复写；用共享常量/static_assert 保持两端口径一致，并注意无符号下溢与 block 对齐。
tags:
- task.optimization
- task.design
- task.debugging
- topic.architecture
- topic.debugging
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/host-device-geometry-parity.md
  locator: wiki/techniques/host-device-geometry-parity.md
- key: commit-mcoplib-d63f1b4d27c5
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/d63f1b4d27c5.md#L1-L30
  locator: sources/commits/mcoplib/d63f1b4d27c5.md#L1-L30
- key: commit-mcoplib-d664aeb3731e
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/d664aeb3731e.md#L1-L30
  locator: sources/commits/mcoplib/d664aeb3731e.md#L1-L30
- key: commit-mcoplib-8aada6c7bfcc
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/8aada6c7bfcc.md#L1-L30
  locator: sources/commits/mcoplib/8aada6c7bfcc.md#L1-L30
- key: commit-mcoplib-39511c53
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/39511c53f37e.md#L1-L30
  locator: sources/commits/mcoplib/39511c53f37e.md#L1-L30
- key: code-fused-mla-impl
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/include/fused_mla_impl.cuh#L85-L100
  locator: op/sglang/include/fused_mla_impl.cuh#L85-L100
aliases:
- technique-host-device-geometry-parity
- host-device-geometry-parity
- geometry-parity
- moe
- rope
- attention
- launch-bound
- thread-coarsening
- debugging
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: geometry-drift-bugs
  kind: code
  section: 漂移问题与共享几何规则
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - commit-mcoplib-d63f1b4d27c5
  - commit-mcoplib-d664aeb3731e
  - commit-mcoplib-8aada6c7bfcc
  - commit-mcoplib-39511c53
  - code-fused-mla-impl
  note: mcoplib MLA absorb+RoPE 曾因 host grid 与 device branch N-block 计数不一致导致 acc 错，后续提交统一为 KV_LORA_RANK/256；GLM MoE gate 用未对齐 64-lane 的专家数与 0.0 sentinel 导致错 expert/NaN/hang；39511c53 的 bulk 假设 128 heads。当前 mcoplib 39511c53 fused_mla_impl.cuh:85-100 可见统一后的分支边界与无符号 bidx 减法。
- id: geometry-parity-checklist
  kind: doc
  section: 边界与反例
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - code-fused-mla-impl
  note: 共享 per-phase block 计数常量并 static_assert 总和等于 grid；先范围检查再做无符号 bidx 减法；block=ceil(needed_lanes/64)*64 且用低于真实值的 sentinel 守卫无效 lane；检查 grid 上限与 stride loop；测试最小/非倍数形状并打印段计数；parity 只保证不跳/不重复，不证明每阶段数学与内存边界。
gaps: []
---
# host 启动几何与 device 分支谓词共享同一几何函数

当 host grid 与 device 分支边界各自独立书写时，两者会漂移：host 启动 `N` 个 block，device 却期望 `a + b + c` 个，同一个 `blockIdx` 被算成不同阶段，于是部分行被跳过、另一些被写两次。这是一类静默错误数据（不是必然崩溃）的常见根因。

## 漂移问题与共享几何规则

**旧 Wiki 记录的真实修复案例（mcoplib 历史提交）：**
- MLA absorb+RoPE：`d63f1b4d27c5` 中 device 分支按 4 个 N-block 计算，而 host grid 按 `kv_lora_rank/256`，导致精度错误；随后的 `d664aeb3731e` 统一使用 `KV_LORA_RANK/256`。当前固定 mcoplib `39511c53` 的 `op/sglang/include/fused_mla_impl.cuh:85-100` 仍可见统一后的写法：

```cpp
// BMM branch: (Q_LEN+15)/16 M-blocks * (KV_LORA_RANK/256) N-blocks per head.
if (bidx < (Q_LEN + 15)/16*(KV_LORA_RANK/256)*NUM_LOCAL_HEADS) {
    do_bmm<...>(...);
} else if (bidx < ((Q_LEN+3)/4 + (Q_LEN + 15)/16*(KV_LORA_RANK/256)) * NUM_LOCAL_HEADS) {
    bidx -= (Q_LEN + 15)/16*(KV_LORA_RANK/256)*NUM_LOCAL_HEADS;
```

注意 `bidx` 是无符号 `uint32_t`，若范围检查与减法使用不同边界，下溢会变成巨大索引，表现为越界而非负数。
- GLM MoE gate（`8aada6c7bfcc`）：host block 为 `max(E,128)`，device 全 mask 排序要求 64-lane 对齐，非整倍数时有无效 lane；配合 0.0 sentinel 产生错误 expert/NaN/hang（详见 [pattern-wave64-partial-mask](../runbooks/wave64-partial-mask.md)）。
- mcoplib 39511c53 bulk 更新：某些 K 行偏移只对 128 heads 有效，其他 head 数读错行。

**规则：**

1. 把每个阶段的 block 计数放到 host/device 共享的头文件：`constexpr int kPhaseA = ...; static_assert(kGrid == kPhaseA + kPhaseB + ...);`。
2. device 用同一组常量比较 `bidx`，只在范围检查通过后做减法；绝不用另一公式重算边界。无符号 `bidx` 若减错段起点会回绕到巨大索引。
3. `block = ceil(needed_lanes / 64) * 64`；用低于所有真实值的 sentinel（如 `-inf`、类型最大值）守卫 `tid >= valid_lanes`，max/sort 中不要用 `0.0` 当占位值。
4. 若某个 grid 维度有上限（如传统 `grid.y <= 65535`），加 stride loop 或强制 block size 覆盖所有逻辑单元。
5. 测试最小/非整倍形状与每个输出区域；debug 构建打印 host 各段计数并断言 `segmentA + segmentB + segmentC == grid.x`；实例化至少一个非默认模板配置（硬编码常量容易藏在默认参数里）。

```cpp
// 共享头文件中的最小检查
constexpr int kBlocksA = ...;
constexpr int kBlocksB = ...;
static_assert(kLaunchBlocks == kBlocksA + kBlocksB, "host/device geometry drift");
```

## 边界与反例

- 几何一致性只防止区域被跳过或重复覆盖，**不证明每阶段的数学、数值精度或内存越界安全**；必须配合整输出参考检查、尾形与越界测试。
- 不要只在默认模板参数下测试：很多几何常量是模板参数推导出的，默认值可能恰好对齐。
- 无符号偏移下溢看起来像“越界 block”而非“负 block”；测试时检查 NaN/重复写/缺行，不要只看是否崩溃。
- 本页修复证据来自 KernelWiki 固定的 mcoplib commit 记录与当前 `39511c53` 源码；历史 commit 的完整 diff 见对应 KernelWiki commit 页，不能假定本地未检出的旧提交文件行号与当前一致。

## 参考与旧链接

- 旧 Wiki 页面：[host-device-geometry-parity](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/host-device-geometry-parity.md)（`technique-host-device-geometry-parity`）
- 相关卡：[pattern-silent-wrong-answer](../runbooks/silent-wrong-answer.md)、[pattern-wave64-partial-mask](../runbooks/wave64-partial-mask.md)、[technique-stride-and-empty-state-contract](../optimizations/stride-and-empty-state-contract.md)
- 旧来源：`commit-mcoplib-d63f1b4d27c5`、`commit-mcoplib-d664aeb3731e`、`commit-mcoplib-8aada6c7bfcc`、`commit-mcoplib-39511c53f37e`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`

## 旧链接保留

- [technique-thread-coarsening](thread-coarsening.md)
- [technique-occupancy-tuning](occupancy-tuning.md)
- [kernel-moe](../operators/moe.md)
