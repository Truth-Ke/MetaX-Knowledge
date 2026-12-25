---
type: Runbook
title: 向量访问边界故障：对齐、尾部与 ticket 越界
description: 向量 load/store 假定对齐、整数个向量和索引不越界；记录未对齐 float4 trap、ceil 向量尾部越界写与 atomic ticket 无界索引三类机制及验证模式。
tags:
- task.debugging
- task.validation
- topic.data_movement
- topic.memory
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/vector-access-boundary-fault.md
  locator: wiki/patterns/vector-access-boundary-fault.md
- key: topk-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/elementwise/topk.cu#L231-L241
  locator: op/sglang/csrc/elementwise/topk.cu#L231-L241, L490, L525
- key: align-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/moe_align_kernel.cu#L73-L84
  locator: op/sglang/csrc/moe/moe_align_kernel.cu#L73-L84
- key: commit-74d
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/74deb608248c.md#L1-L40
  locator: sources/commits/mcoplib/74deb608248c.md#L1-L40
- key: commit-ffed
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/ffedb5c11a1c.md#L1-L40
  locator: sources/commits/mcoplib/ffedb5c11a1c.md#L1-L40
- key: commit-e80
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/e80a8a19ca1d.md#L1-L40
  locator: sources/commits/mcoplib/e80a8a19ca1d.md#L1-L40
- key: commit-395
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/39511c53f37e.md#L1-L40
  locator: sources/commits/mcoplib/39511c53f37e.md#L1-L40
aliases:
- pattern-vector-access-boundary-fault
- vector-access-boundary-fault
- misaligned-float4
- tail-overrun
- ticket-bound
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- kernel-trap-misaligned
- tail-elements-stale
- adjacent-buffer-corruption
steps:
- 测试行长 4k-1/4k/4k+1 与行起始 base%16∈{0,4,8,12}；对每个输出分配尾部 canary。
- 对所有向量 load/store 审查：对齐前缀、完整向量数、标量尾部是否齐备；不要用 ceil(N/4) 写。
- 对所有 atomicAdd ticket 结果在写入前检查 pos<capacity；用 race checker 与越界 canary。
- 内存检查工具/竞态检查器在目标芯片可用时运行；检查对齐规则是否被 -O3 改变。
exit_criteria:
- 任意长度/对齐余数下无 trap、无越界写、所有元素被正确计算，canary 不变。
- ticket/索引上界在源码中证明并测试饱和计数场景。
rollback: 回退到标量/对齐前缀+尾部安全实现；不要把 -O3 或默认对齐测试当作安全证明。
claims:
- id: local-vector-safety
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - topk-src
  - align-src
  locator: op/sglang/csrc/elementwise/topk.cu#L231-L241, L490, L525; moe_align_kernel.cu#L73-L84
  note: 本地 mcoplib 39511c53 topk.cu L231-241 按 row_addr 对齐余数算 prefix 并从 row_input+prefix 起做 float4 主体；L490/L525 对 ticket 结果做 pos<TopK 边界检查。moe_align_kernel.cu L73-84 用 max_num_tokens_padded/VEC_SIZE 个 int4 + 标量余数填充，避免最后 int4 越过逻辑边界。
- id: historical-boundary-fixes
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - old-wiki
  - commit-74d
  - commit-ffed
  - commit-e80
  - commit-395
  locator: wiki/patterns/vector-access-boundary-fault.md; commits/mcoplib/74deb608248c.md; commits/mcoplib/ffedb5c11a1c.md; commits/mcoplib/e80a8a19ca1d.md
  note: 旧 Wiki 记录 74deb608248c->ffedb5c11a1c 去掉 row_start 未对齐 float4 强转、补标量并加 ticket 边界；e80a8a19ca1d 修复 ceil-sized int4 sentinel 写越过 sorted_token_ids；39511c53 批量更新。历史 diff 未本仓逐行重放，但当前固定源码可见对应安全模式。
gaps: []
---
# 向量访问边界故障：对齐、尾部与 ticket 越界

## 症状与触发条件

- 仅在部分行起始或长度出现 “kernel trap”、misaligned-address/illegal access。
- 行末几个元素保持陈旧/sentinel；相邻输出缓冲间歇性损坏。
- 原子 ticket 派生的输出索引超过输出长度，或仅在大批量/tie 时触发。

## 诊断证据与机制

| 机制 | 错误形态 | 本地固定源码/记录 |
|---|---|---|
| 未对齐向量强转 | `reinterpret_cast<const float4*>(row + row_start)` 在 `row_start%4!=0` 时 trap；`-O3` 不保证拆分合法 | 本地 `topk.cu:231-241` 按 `alignof(float4)` 与 `row_addr` 算标量 prefix，再对齐向量主体；历史修复链 `74deb608248c -> ffedb5c11a1c`（旧 Wiki） |
| Ceil 尾部越界 | `ceil(N/4)` 向量 store 写超过 N 元素分配；或 int4 sentinel 填充跨逻辑边界 | 本地 `moe_align_kernel.cu:73-84` 用 `max_num_tokens_padded/VEC_SIZE` 完整 int4 + 标量 tail；提交 e80a8a19ca1d 记录修复 |
| Ticket 无界 | `atomicAdd(&counter,1)` 直接作索引，当通过谓词线程数超过容量时越界 | 本地 `topk.cu:490,525` 带 `pos >= 0 && pos < TopK` 检查；历史 ffedb5c11a1c 记录修复 |

通用安全模式：

```cpp
uintptr_t base = reinterpret_cast<uintptr_t>(row);
int prefix = (alignof(float4) - base % alignof(float4)) % alignof(float4) / sizeof(float);
int vecs   = (len >= prefix) ? (len - prefix) / 4 : 0;
int tail   = len - prefix - 4 * vecs;
// 标量 [0,prefix) → 对齐 float4 主体 [prefix, prefix+4*vecs) → 标量尾部
int pos = atomicAdd(&counter, 1);
if (pos >= 0 && pos < capacity) out[pos] = value;
```

若使用更大向量类型，把 `float4`/4 换成对应 `Vec`/`VecElems`，保证 `prefix + VecElems*vecs + tail == len`。

## 处置步骤

1. 建立长度/对齐矩阵：长度 `V*k-1, V*k, V*k+1`，基址 `base%alignof(V) ∈ {0, ...}`；覆盖空行/短于一个向量与末尾页。
2. 每个输出分配后放 canary（含相邻 buffer）；运行后检查 canary 与逐元素参考。
3. 审查 atomic/计数器派生索引：写入前是否有 `< capacity` 与 `>=0` 检查；是否可能多个线程通过谓词多于槽位。
4. 用内存/竞态检查器与多线程压力；注意 canary 必须在合法分配之外、由专用检查步骤读取。

## 退出条件与回滚

- 退出条件：长度/对齐矩阵无 trap/越界、全部元素正确且 canary 未变；ticket 在饱和/大量 tie 下有界。
- 回滚：恢复对齐 prefix+向量主体+标量尾部实现与 ticket 上界检查；不要靠缩小测试形状或改对齐分配器规避。

## 反例与停止条件

- **反例：`-O3` 会把未对齐 load 拆开。** 不同目标代码生成不同，属于未定义/陷阱风险；必须写标量前缀/尾部。
- **反例：默认对齐单测。** PyTorch 分配器常给对齐基址，但切片/行偏移可能破坏自然对齐；需显式构造偏移。
- **反例：注释写“最多 TopK 个 ticket”但不检查。** 竞争/浮点 tie 可让更多线程通过；检查必须在存储路径。
- **停止条件：** 未覆盖非对齐起点和 `4k±1` 长度、或未检查 canary 时，不得宣称向量访问安全。

## 参考与旧链接

- 旧 Wiki 页面：[vector-access-boundary-fault](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/vector-access-boundary-fault.md)（`pattern-vector-access-boundary-fault`，`confidence: source-reported`）
- 相关卡：[topk-aligned-vectorization](../optimizations/topk-aligned-vectorization.md)、[moe-align-barrier-sentinel](../optimizations/moe-align-barrier-sentinel.md)、[vectorized-loads](../optimizations/vectorized-loads.md)、[moe-routing-corruption](moe-routing-corruption.md)

## 旧链接保留

- [pattern-int-overflow](int-overflow.md)
- [pattern-wave64-partial-mask](wave64-partial-mask.md)
- [pattern-silent-wrong-answer](silent-wrong-answer.md)
- [kernel-moe](../operators/moe.md)
- [kernel-sampling](../operators/sampling.md)
