---
type: Optimization
title: 寄存器预算与避免溢出
description: C500 每 AP 有两类寄存器文件与每 wave 上限，超额会溢出到片外 Private Memory；记录容量、实用规则、检测与权衡，反例包括按文档误读与 launch_bounds 强制溢出。
tags:
- task.optimization
- topic.memory
- topic.hardware
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/register-budgeting.md
  locator: wiki/techniques/register-budgeting.md
- key: doc-c500-architecture
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L1-L41
  locator: sources/docs/metax-c500-architecture.md#L1-L41
- key: doc-hw-limitations
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-hw-limitations.md#L1-L31
  locator: sources/docs/metax-c500-hw-limitations.md#L1-L31
- key: doc-kernel-optimization
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L1-L28
  locator: sources/docs/metax-kernel-optimization.md#L1-L28
- key: exp-c500-device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L1-L117
  locator: sources/experiments/exp-c500-device-query.md#L1-L117
- key: c600-guide
  role: evidence
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L176-L256
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L176-L256
- key: c500-guide
  role: supporting
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L59-L77
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L59-L77
aliases:
- technique-register-budgeting
- register-budgeting
- register-pressure
- private-memory
- occupancy-tuning
- optimization-guide
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: register-limits
  kind: doc
  section: 容量与限制
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - doc-c500-architecture
  - doc-hw-limitations
  - exp-c500-device-query
  note: C500 运行时查询给出 131072×32-bit 寄存器/AP；旧架构文档记录 MTREG 2048/AP（512/PEU，每 MTREG 2048-bit）、STREG 3200/AP（800/PEU，32-bit）与每 wave 上限 256 MTREG/104 STREG（source-reported，存在冲突旧说法），溢出到片外 Private Memory 表现为 ldp/.local/st.local。
- id: register-budget-rules
  kind: doc
  section: 实用规则、检测与权衡
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - doc-hw-limitations
  - doc-kernel-optimization
  - c600-guide
  note: 缓解手段为 __forceinline__、原生向量类型替代栈数组、缩短生命周期、具体循环边界、__launch_bounds__；资源报告/反汇编/profiler 可检测 spill，launch_bounds 只是 hint 且可能强制 spill；C600U fused_add_rmsnorm 的 NT=64 reg=8 崩到 423 GB/s 是相邻芯片反例，不可外推 C500。
gaps: []
---
# 寄存器预算与避免溢出

C500 每 AP 有两类寄存器文件与每 wave 上限；超过上限的值会溢出到片外 Private Memory（`ldp`/`stp`），虽然名字叫 Private 但访问延迟属于全局内存级别。C550 属同 XCORE 1.0 家族但无实测，以下 C500 数据只作家族继承起点。

## 容量与限制

- **运行时查询**：每 AP `131072 × 32-bit` 寄存器（`exp-c500-device-query`）。
- **架构文档（source-reported）**：MTREG 每 AP 2048、每 PEU 512；每个 MTREG 是 2048-bit（32 bit × 64 lane），每线程访问一个 32-bit slice。STREG 每 AP 3200、每 PEU 800，32-bit，仅 LDU 可访问。
- **每 wave 上限**：256 MTREG、104 STREG（`doc-c500-architecture`/`doc-c500-hw-limitations`；旧速查表中的 256 STREG 说法是冲突来源，勿混用）。
- 两组预算的占用率公式：`min(floor(2048/mtreg), floor(800/streg))` waves（`doc-metax-kernel-optimization` 摘要）。

## 实用规则、检测与权衡

**规则：**
- 缩短 live value 生命周期，复用累加器；避免 epilogue 值跨主循环长期存活。
- 优先原生向量类型而非栈数组；避免运行期索引的局部数组（`float tmp[N]` 可能落 `.local`）。
- 仅在观察到 spill 后用 `__launch_bounds__` 限制寄存器并提升 occupancy，然后复核资源报告；它只是 hint，不保证达到请求 occupancy。
- 对小 helper 用 `__forceinline__` 避免调用帧 spill；把循环条件变量替换成具体边界。
- `SREG` 缓存模式（C500 指南 `c500-optimization-guide.md:59-77`）：把一次读入的数据留寄存器供后续遍复用，是减少二次全局读的手段，但同样消耗寄存器预算，需与 occupancy 一起权衡。

```cpp
__global__ void __launch_bounds__(256, 8) reduce_kernel(const float* in, float* out, int n) {
    // 256 线程，目标 8 blocks/AP；编译器必须在该寄存器预算内分配
}
```

**检测：**
- 编译器资源报告：registers/thread、shared bytes、`staticMaxWarps/PEU`（MACA samples 记录 `sharedMemory` 样本 48 MT/24 ST、2048 B shared、staticMaxWarps/PEU=8）。
- 反汇编：`ld.local`/`st.local` 或 `ldp` 表示 Private Memory 访问（`doc-hw-limitations`）。
- profiler：高 local-memory 流量或长 stall 且无全局内存压力时注意 spill；C500 溢出检测与缓解列表见 `doc-hw-limitations`。

**权衡与反例：**
- 限制寄存器可能增加指令数或强制 spill；两种配置都必须同形状 A/B 实测。
- 总寄存器固定时，更多线程/block 会减少每线程预算。
- `__launch_bounds__` 不是性能保证；为追求 occupancy 压寄存器可能让 kernel 更慢。
- **C600U 反例（不可外推到 C500）**：`c600-optimization-guide.md:223-256` 的 `fused_add_rmsnorm` 中 `NT=128, reg=4` 是甜点（1257 GB/s），推到 `NT=64, reg=8`（64 寄存器/线程 + 单 warp 无法掩盖延迟）掉到 423 GB/s；这是 C600-U 特定案例，只作寄存器预算重要性的例证。
- 旧卡片引用 C500 ReLU 8 元素/线程比值 0.671 vs 4 元素 0.455 属旧 Wiki/指南 source-reported 测量，未在本任务重测，且归因（寄存器压力）无 profiler spill dump 证实。
- `private_per_thread == 0` 不证明运行期无 spill；向量类型（如 128-bit）仍占 4 个 32-bit 槽，减少的是寻址而非容量。

## 参考与旧链接

- 旧 Wiki 页面：[register-budgeting](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/register-budgeting.md)（`technique-register-budgeting`）
- 相关卡：[technique-occupancy-tuning](occupancy-tuning.md)、[technique-thread-coarsening](thread-coarsening.md)、[pattern-register-pressure](../runbooks/register-pressure.md)、[pattern-low-occupancy](../runbooks/low-occupancy.md)
- 旧来源：`doc-metax-c500-architecture`、`doc-metax-c500-hw-limitations`、`doc-metax-kernel-optimization`、`exp-c500-device-query`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`
