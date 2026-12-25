---
type: Optimization
title: 逐元素融合（Elementwise fusion）
description: 把 add、multiply、activation、quantization 等逐元素操作融合为一次遍历，消除中间结果全局写回；需权衡寄存器压力、精确语义与量化契约。
tags:
- task.optimization
- topic.data_movement
- topic.operators
- topic.quantization
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/elementwise-fusion.md
  locator: wiki/techniques/elementwise-fusion.md
- key: doc-kernel-optimization
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L1-L28
  locator: sources/docs/metax-kernel-optimization.md#L1-L28
- key: c500-guide
  role: primary
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L78-L102
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L78-L102; L59-L77; L612-L735
- key: code-fused-bias-gelu
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_bias_gelu.cu
  locator: op/fused_bias_gelu.cu; kernel/fused_gelu_kernel.h
- key: code-fused-silu-quant
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu
  locator: op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu
- key: repo-mcoplib-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcoplib/README.md#L1-L27
  locator: sources/repos/mcoplib/README.md#L1-L27
aliases:
- technique-elementwise-fusion
- elementwise-fusion
- kernel-fusion
- vectorized-loads
- memory-bound
- elementwise
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: elementwise-fusion-pattern
  kind: code
  section: 模式与适用条件
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - c500-guide
  - code-fused-bias-gelu
  note: 逐元素链在同一遍历中完成多步操作、省中间全局写；mcoplib fused_bias_gelu 与 fused_silu_mul_per_group_quant 展示向量化逐元素与 SwiGLU+分组量化融合，SREG 单读模式把值留寄存器供归约与量化复用。
- id: fusion-tradeoffs
  kind: doc
  section: 证据、权衡与反例
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - doc-kernel-optimization
  - c500-guide
  note: 融合减少内存流量但抬高寄存器压力，溢出后可能慢于两个简单 kernel；必须保持 in-place/residual 语义与 scale/zero-point 契约；C500 指南的 fused SwiGLU 量化把 siLU*up 与离群 clamp 放在 absmax 前，再单遍量化。
gaps: []
---
# 逐元素融合（Elementwise fusion）

逐元素融合把 add、multiply、activation 与 quantization 等操作合并到一次遍历中，消除中间结果的全局内存写回与再次读取。它在 C500/C550 上属于内存流量优化；C550 仅家族继承，参考收益需在 C550 重测。

## 模式与适用条件

**前提**：两个及以上逐元素操作共享同一形状与遍历顺序；融合后的表达式能放进寄存器；没有跨元素依赖（若有行/组归约则属于 row-reduction 或 SREG 模式）。

```cpp
for (int i = tid; i < n; i += stride) {
    float x = in0[i] + in1[i];
    float y = x * rsqrtf(x * x + eps);
    out[i] = y * scale;
}
```

- 使用向量加载与 2–4× 线程粗化；尾部保持标量处理。
- **SREG（单读）模式**：mcoplib C500 指南对多遍算法（先求 absmax 再量化）建议第一次 128-bit 读入后把源值留在寄存器数组，第二遍直接用寄存器值量化，避免二次全局读（`c500-optimization-guide.md:59-77`）。
- 归约优先用 warp/子 warp 归约（C500 指南用 `__shfl_down_sync_16` 对 head-wise/分组 absmax 做 16-lane 子 warp 归约），再跨组合并；不是所有逐元素融合都适用子 warp 模式。

## 证据、权衡与反例

mcoplib 固定快照中的两个实际实现：

- `op/fused_bias_gelu.cu`（配 `kernel/fused_gelu_kernel.h`）：bias + GELU 融合逐元素路径，可作为 bias/activation 融合的结构样例（固定源码见 `practice-mcoplib-39511c53`）。
- `op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu` 与 `c500-optimization-guide.md:612-735`：把 SwiGLU（`silu(gate)*up`）、可选 `swiglu_limit` clamp、每 128 连续元素分组 absmax 与动态 int8/fp8 量化合并为一次 launch，消除一次 `[tokens, hidden]` 全局往返。要点：clamp 在 `silu*up` 之后、absmax 之前，先限制离群值以免单个极值破坏组内 127 个元素的量化分辨率；value 在寄存器内同时用于 absmax 与量化（SREG）；向量 kernel 用 warp-shuffle 子组归约替代共享内存归约。
- 指南同时给出反例：对 `fused_silu_mul_per_group_quant` 这类每 group 独立求 absmax 的算子不要硬套多 stage 流水线——没有可预先推进的 K 维独立 tile，absmax 归约是下一 tile 无法跨越的 barrier（`c500-optimization-guide.md:947-949`）。

**不要得出：**
- 融合减少流量不等于必然更快：融合 kernel 可能增加寄存器压力，**发生 spill 时可能比两个简单 kernel 更慢**；先看资源报告与 `ldp`/`.local`。
- in-place 与 residual 语义必须逐位保持；参考实现不能因融合改变原地更新顺序或别名行为。
- 量化融合必须匹配原 scale/zero-point/rounding 契约（例如 int8 qmax=127 与 fp8_e4m3fn qmax=448 不能混用）。
- 单形状的 fused case 不是普适收益；指南中的 C600-U 数字属于相邻芯片，不可外推到 C500/C550。

## 参考与旧链接

- 旧 Wiki 页面：[elementwise-fusion](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/elementwise-fusion.md)（`technique-elementwise-fusion`）
- 相关卡：[technique-kernel-fusion](kernel-fusion.md)、[technique-vectorized-loads](vectorized-loads.md)、[pattern-memory-bound](../runbooks/memory-bound.md)
- 旧来源：`doc-metax-kernel-optimization`、`doc-mcoplib-c500-optimization-guide`、`repo-mcoplib-readme`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`、`prerequisites`：两个及以上逐元素操作同形状同遍历顺序；融合表达式能放入寄存器。
