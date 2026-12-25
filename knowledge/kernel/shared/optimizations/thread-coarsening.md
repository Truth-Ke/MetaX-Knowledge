---
type: Optimization
title: 线程粗化（Thread coarsening）
description: C500 线程发射率高但每线程访存效率有限；工作台建议每线程处理 2–4 个元素或 32+ 字节，记录模式、权衡、带宽包络与不适用场景。
tags:
- task.optimization
- topic.data_movement
- topic.memory
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/thread-coarsening.md
  locator: wiki/techniques/thread-coarsening.md
- key: doc-kernel-optimization
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L1-L28
  locator: sources/docs/metax-kernel-optimization.md#L1-L28
- key: doc-hw-limitations
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-hw-limitations.md#L1-L31
  locator: sources/docs/metax-c500-hw-limitations.md#L1-L31
- key: exp-gpubenchmark-memory
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-gpubenchmark-memory.md#L1-L38
  locator: sources/experiments/exp-c500-gpubenchmark-memory.md#L1-L38
- key: code-utils-vector
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/utils.cuh#L33-L36
  locator: kernel/utils.cuh#L33-L36
- key: exp-c500-device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L57-L117
  locator: sources/experiments/exp-c500-device-query.md#L57-L117
aliases:
- technique-thread-coarsening
- thread-coarsening
- coarsening
- vectorized-loads
- coalescing
- occupancy-tuning
- optimization-guide
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: coarsening-rationale
  kind: doc
  section: 原因与模式
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - doc-kernel-optimization
  - doc-hw-limitations
  - exp-gpubenchmark-memory
  note: 工作台记录 C500 线程发射率约 85 threads/cycle，16 B/thread 只有峰值约 50-70% 有效带宽，建议每线程 2-4 元素或 32+ B；实测带宽包络为只读 1558 GB/s、d2d 读写 1358 GB/s（单次均值，无锁频）。
- id: coarsening-tradeoffs
  kind: code
  section: 权衡与不适用场景
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - code-utils-vector
  - exp-c500-device-query
  note: 粗化减少 block 数需保持足够 block 填满 104 AP；过度粗化减少延迟隐藏并抬高寄存器压力；归约粗化改变部分和树需重查 64-lane 归约；float4 需 16 B 对齐、尾部标量；mcoplib kernel/utils.cuh 用 __NATIVE_VECTOR__(2/4, uint32_t/float) 等原生向量类型。
gaps: []
---
# 线程粗化（Thread coarsening）

C500 的线程发射率高，但每线程访存效率有限。工作台指导是让每线程处理 **2–4 个元素**（或 32+ 字节），而不是只搬 1/2/4 字节的一个元素。

## 原因与模式

- C500 发射模型可持续约 85 threads/cycle（旧记录：512 threads / 6 cycles）。
- 每线程 16 B 时有效带宽只有峰值约 50–70%；32+ B/thread 是推荐起点。
- 每元素线程数减少也降低索引算术与调度/launch 开销。
- 本页 Wiki 记录的 C500 带宽包络：只读 1558 GB/s、d2d 读写计数 1358 GB/s（`exp-c500-gpubenchmark-memory`，单次 mean、无锁频、共享主机，中等置信度）；每线程 1 元素的 kernel 很少接近这些包络。

```cpp
// 每线程用一个向量加载处理 4 个连续元素
using Vec = __NATIVE_VECTOR__(4, float);
const int tid = blockIdx.x * blockDim.x + threadIdx.x;
const int base = tid * 4;
if (base + 3 < n) {
    Vec v = *reinterpret_cast<const Vec*>(input + base);
    // ... 计算 4 个元素 ...
    *reinterpret_cast<Vec*>(output + base) = v;
} else {
    for (int i = base; i < n; ++i) output[i] = f(input[i]);
}
```

`__NATIVE_VECTOR__(4, float)` 的拼写在 mcoplib 固定源码 `kernel/utils.cuh:33-36` 可见（`using b128VecType = __NATIVE_VECTOR__(4, uint32_t)`、`Float4VecType = __NATIVE_VECTOR__(4, float)`）；旧 Wiki 写作单下划线 `__NATIVE_VECTOR_`，实际编译前按目标 SDK/编译器核对拼写。

## 权衡与不适用场景

- **Block 数量**：粗化减少 block 总数；C500 有 104 AP，需保证剩余 block 足以填满设备（同时考虑每个 AP 每 wave 的线程数）。
- **寄存器与延迟隐藏**：每线程工作过多会降低延迟隐藏并抬高寄存器压力，可能 spill；参见 [technique-register-budgeting](register-budgeting.md)。
- **归约**：粗化改变部分和树，必须重新检查 64-lane 归约/掩码与确定性；不能只把循环步长乘 4。
- **对齐**：`float4`/128-bit 加载要求 16 B 对齐；尾部必须走标量路径，且向量跨行时不能误用 `idx % hidden_size`。
- **不适用**：极小张量（尾部主导）；已经受共享内存/MMA 而非 load issue 限制的 kernel；无法向量化的不规则 gather 访问。

**证据与边界**：85 threads/cycle、16 B/thread 效率、2–4× 粗化与 32+ B/thread 均来自工作台/指南的 source-reported 记录；带宽包络是 C500 单次实测均值，不能当 pass/fail 阈值或 C550 峰值。C550 仅家族继承；C600U 的 128 KB/AP、向量宽度结论不可套用。

## 源仓补充证据

本地源仓 `metax_kernelopt_wiki` 的 `thread_capacity` 字节阶梯、channel 维粗化、Softmax 跨行 VPT 与 LayerNorm 归约维 VPT 语义、Reduce/Torch 粗化另见补充卡 [ppl-thread-coarsening-patterns](ppl-thread-coarsening-patterns.md)；本卡原有公共来源、正文与 claims 保持不变。

## 参考与旧链接

- 旧 Wiki 页面：[thread-coarsening](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/thread-coarsening.md)（`technique-thread-coarsening`）
- 相关卡：[technique-vectorized-loads](vectorized-loads.md)、[technique-occupancy-tuning](occupancy-tuning.md)、[technique-wave-reduction](wave-reduction.md)、[pattern-memory-bound](../runbooks/memory-bound.md)
- 旧来源：`doc-metax-kernel-optimization`、`doc-metax-c500-hw-limitations`、`doc-metax-c500-architecture`、`exp-c500-gpubenchmark-memory`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`、`prerequisites`：逐元素/归约 kernel 有足够并行度让每线程处理多元素；数据对齐连续使向量加载合法。
