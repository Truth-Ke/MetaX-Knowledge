---
type: Optimization
title: 基数 top-k 的对齐中段向量化与标量前后缀
description: 起始地址任意的行不能假定 16 字节对齐；记录标量前缀/对齐向量主段/标量尾部模式、radix 阈值与 ticket 规则、验证矩阵及 mcoplib 修复证据。
tags:
- task.optimization
- task.debugging
- topic.data_movement
- topic.operators
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/topk-aligned-vectorization.md
  locator: wiki/techniques/topk-aligned-vectorization.md
- key: code-topk
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/elementwise/topk.cu#L231-L241
  locator: op/sglang/csrc/elementwise/topk.cu#L231-L241; L490-L525
- key: commit-align-fix
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/74deb608248c.md#L1-L30
  locator: sources/commits/mcoplib/74deb608248c.md#L1-L30
- key: commit-topk-ticket
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/ffedb5c11a1c.md#L1-L30
  locator: sources/commits/mcoplib/ffedb5c11a1c.md#L1-L30
- key: commit-bulk-39511c53
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/39511c53f37e.md#L1-L30
  locator: sources/commits/mcoplib/39511c53f37e.md#L1-L30
- key: commit-topk-64lane
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/ee45feb45fa8.md#L1-L30
  locator: sources/commits/mcoplib/ee45feb45fa8.md#L1-L30
aliases:
- technique-topk-aligned-vectorization
- topk-aligned-vectorization
- topk
- vectorized-loads
- aligned
- atomic
- reduction
- sampling
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: aligned-middle-pattern
  kind: code
  section: 对齐模式与当前源码证据
  scope:
    platforms:
    - c500
  evidence:
  - code-topk
  - commit-align-fix
  - commit-topk-ticket
  - commit-bulk-39511c53
  locator: op/sglang/csrc/elementwise/topk.cu#L231-L241; L490-L525
  note: 行起始地址任意时不能直接 reinterpret_cast<const float4*>(row)；当前 mcoplib 39511c53 topk.cu 按 row_addr 对齐余数计算 prefix 并把 float4 主体从 row_input+prefix 开始（L231-241），atomic ticket 结果带 pos < TopK 检查（L490/L525）；历史 commit 74deb608->ffedb5c1 记录未对齐 float4 触发 trap 的修复。
- id: topk-threshold-ticket-rules
  kind: doc
  section: 阈值、ticket 规则与验证
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - commit-topk-ticket
  - commit-topk-64lane
  note: radix 阈值谓词 hist[tx]>=topk && hist[tx+1]<topk 需 threshold_found 标志，未找到时走 fallback；每轮重置 s_last_remain；zero-threshold prepass 仅在 !nonfinite 且 positives<TopK<=positives+zeros 使用；每 atomicAdd ticket 检查 < TopK；测试 4k-1/4k/4k+1、四种 16B 偏移、tie/NaN/±Inf/canary/race 并与排序参考比较集合。
gaps: []
---
# 基数 top-k 的对齐中段向量化与标量前后缀

起始于任意元素偏移的行不能假定 16 字节对齐。快速模式是：**标量前缀 + 对齐向量主体 + 标量尾部**，再配合永不读取陈旧 bin 的阈值谓词。该问题多见于 radix-select top-k 的直方图与筛选阶段。

## 对齐模式与当前源码证据

旧 Wiki 的 anchor（mcoplib `op/sglang/csrc/elementwise/topk.cu:111-130` at `ffedb5c11a1c`）展示旧版去掉 `row_start` 未对齐 `float4` 强转、补显式标量的修复。当前固定 mcoplib `39511c53` 的 `topk.cu` 已采用更完整的对齐前缀形式（`L231-241`）：

```cpp
const int vec4_prefix = ... (alignof(float4) - (row_addr & (alignof(float4) - 1))) / sizeof(float);
const int prefix = (row_addr & (alignof(float4) - 1)) == 0 ? 0 : min(length, vec4_prefix);
const auto* row_vec4 = reinterpret_cast<const float4*>(row_input + prefix);
...
const float4 values = row_vec4[vec_idx];
```

通用模式如下：

```cpp
uintptr_t base = reinterpret_cast<uintptr_t>(row);
int prefix = (alignof(float4) - base % alignof(float4)) % alignof(float4) / sizeof(float);
int vecs   = (len - prefix) / 4;
int tail   = len - prefix - 4 * vecs;
// 标量前缀 [0, prefix), float4 主体 [prefix, prefix+4*vecs), 标量尾部
```

未对齐 `reinterpret_cast<const float4*>(row)` 在 MACA 上会 trap；`-O3` 不会让它合法——编译器可能在一个目标上拆分而在另一个目标上不拆分（commit `74deb608248c -> ffedb5c11a1c`）。当前源码中 ticket 结果带边界检查，如 `if (pos >= 0 && pos < TopK) index[pos] = idx;`（`topk.cu:490,525` 等）。

## 阈值、ticket 规则与验证

- **Radix 阈值谓词**：`hist[tx] >= topk && hist[tx+1] < topk`；保留 `threshold_found` 标志，若扫描结束仍未命中（精确累计 tie 或非有限值），走 fallback 路径而不是使用陈旧 bin。
- **Ticket 边界**：每个 `atomicAdd(&counter, 1)` 的结果在用为输出索引前检查 `pos < TopK`；未检查 ticket 会写到输出之后（`ffedb5c11a1c`）。
- **每轮状态复位**：每轮开始时重置 `s_last_remain` 等 per-round 状态；陈旧共享变量会静默改变阈值。当前源码可见 `s_last_remain = topk - s_histogram[tx + 1]`（`topk.cu:750`）并在循环中重置。
- **Zero-threshold prepass**：仅在 `!nonfinite && positives < TopK && positives + zeros >= TopK` 时使用；显式处理 `-0.0` 与 NaN。
- **Warp 预留 ticket**：若按 warp 预留区间，按值返回未用 ticket；不要让 warp 无界索引全局计数器。
- 历史记录：旧 Wiki 提到 `39511c53` 包含 top-k 边界处理与 padding sentinel 变化；`ee45feb45fa8` 为 per-row 64-lane top-k 优化（C500 wave 64 背景，但需按具体提交与形状验证）。

**验证：**
- 长度 `4k-1`、`4k`、`4k+1`；行起始 `base % 16 ∈ {0,4,8,12}`。
- 精确累计 tie（阈值累计数恰等于 TopK）；全零行、`-0.0`、NaN、`+Inf`、`-Inf`。
- 输出后放 canary；对 ticket 计数器跑 race checker。
- 与基于排序的参考比较 top-k 值与索引；值相等时索引顺序可合法不同，比较集合。

**边界/反例**：该模式避免未对齐与越界 ticket，但不证明 tie、`-0.0`、NaN、Inf 的行为正确；优化不是 correctness proof。当前 `topk.cu` 有多处新优化分支（如 8 floats/线程 `VEC8_STRIDE`、SMEM 输入缓存），其索引与覆盖范围需按具体 kernel 路径审查，不能只凭对齐修复推断全部正确。

## 参考与旧链接

- 旧 Wiki 页面：[topk-aligned-vectorization](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/topk-aligned-vectorization.md)（`technique-topk-aligned-vectorization`）
- 相关卡：[pattern-vector-access-boundary-fault](../runbooks/vector-access-boundary-fault.md)、[pattern-moe-routing-corruption](../runbooks/moe-routing-corruption.md)、[technique-vectorized-loads](vectorized-loads.md)、[technique-wave-reduction](wave-reduction.md)
- 旧来源：`commit-mcoplib-74deb608248c`、`commit-mcoplib-ffedb5c11a1c`、`commit-mcoplib-39511c53f37e`、`commit-mcoplib-ee45feb45fa8`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`、`prerequisites`：行起点是任意元素偏移而非 16 字节对齐；radix 阈值是累计计数，恰在 TopK 处的 tie 合法。
