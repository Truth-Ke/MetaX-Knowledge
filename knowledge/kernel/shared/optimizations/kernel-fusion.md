---
type: Optimization
title: 内核融合（Kernel fusion）
description: 把相邻操作放进同一内核以消除中间全局内存流量与 launch 开销；融合可能增加寄存器、共享内存或同步成本，需先核对中间结果去向与数值契约。
tags:
- task.optimization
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
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/kernel-fusion.md
  locator: wiki/techniques/kernel-fusion.md
- key: doc-kernel-optimization
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L1-L28
  locator: sources/docs/metax-kernel-optimization.md#L1-L28
- key: c500-guide
  role: primary
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L612-L735
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L612-L735; L736-L949
- key: code-fused-add-quant
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/fused_add_layernorm_per_token_quant_padding_output.cu
  locator: op/fused_add_layernorm_per_token_quant_padding_output.cu; op/fused_rms_norm_dq.cu
- key: doc-operator-manual
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-operator-manual.md#L1-L33
  locator: sources/docs/mcoplib-operator-manual.md#L1-L33
aliases:
- technique-kernel-fusion
- kernel-fusion
- fusion
- epilogue-fusion
- elementwise-fusion
- launch-bound
- memory-bound
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: fusion-forms
  kind: doc
  section: 常见融合形态
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - c500-guide
  - code-fused-add-quant
  note: 常见形态包括逐元素链、GEMM+epilogue、Attention+RoPE/KV 写与 MoE routing+top-k+gather；mcoplib fused_silu_mul_per_group_quant 以单遍消除中间 global 往返，fused_add_layernorm/rms_norm 量化算子展示 norm+quant 融合实现。
- id: fusion-checks
  kind: doc
  section: 融合前检查与反例
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - doc-kernel-optimization
  - c500-guide
  - doc-operator-manual
  note: 融合前需确认中间结果确实写回全局、融合不超寄存器/共享预算、归约顺序/舍入未改变数值、in-place/residual 与操作契约一致；操作手册是签名/契约来源而非行为证明（例如 manual 含上游复制错误），多 stage pipeline 不适用于无独立 K tile 的单组归约。
gaps: []
---
# 内核融合（Kernel fusion）

内核融合把相邻操作放到同一个 kernel 中计算，以消除中间结果的全局内存流量与 launch 开销。它并非免费：融合 kernel 可能需要更多寄存器、共享内存或同步，也可能改变数值结果。C550 无实测，以下 C500 指南与源码只作家族继承起点。

## 常见融合形态

- **逐元素链**：add + norm + activation + quantize。
- **GEMM + epilogue**：bias、activation、scale、store 融进 epilogue（细节见 [technique-epilogue-fusion](epilogue-fusion.md)）。
- **Attention + RoPE / KV-cache write**。
- **MoE routing + top-k + gather**。

```cpp
// 概念：fused add + RMSNorm + per-token quant
// 一次读 x 与 residual，一次归约，一次量化写回
```

mcoplib 固定快照中的实现样例：
- `op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu`（指南 `c500-optimization-guide.md:612-735`）：SwiGLU、分组 absmax、动态 int8/fp8 量化合成一次 launch，省掉一次 `[tokens, hidden]` 全局往返；SREG 让同一寄存器值服务归约与量化。
- `op/fused_add_layernorm_per_token_quant_padding_output.cu` 与 `op/fused_rms_norm_dq.cu`：add + norm + per-token quant 类融合路径，可作为源码结构参考；具体契约与支持 dtype 需对照操作手册与单元测试。

## 融合前检查与反例

1. **中间结果是否真的回到全局内存？** 若本来就在寄存器/fragment 中，融合省不了流量，只增加复杂度。
2. **是否超出寄存器/共享内存预算？** 查看编译器资源报告；C500 每 AP 64 KiB 共享内存与每 wave 寄存器上限是硬约束，spill 可能抵消收益。
3. **是否改变数值？** 归约顺序、累加精度、舍入位置（FP32 累加后一次舍入 vs 中间舍入）都可能改变低位；融合不能悄悄改参考契约。
4. **算子契约是否保持？** in-place 别名、residual 更新顺序、padding 输出布局、量化 scale/zero-point 必须与原始算子一致。
5. **并行结构是否适合流水线？** C500 指南明确指出：对每 group 独立求 absmax 的算子硬套多 stage 流水线无效，因为没有独立的 K 维 tile 可预取，absmax barrier 无法跨过（`c500-optimization-guide.md:947-949`）；这正是逐元素/归约类与 GEMM 类融合策略的分界。

**证据边界与反例：**
- `doc-mcoplib-operator-manual` 是签名/输入输出契约的最佳来源，但不是行为证明：手册存在上游复制错误（例如 `fused_moe_gate_deepseek` 页写 A100/H100；若干页漏写实际 dtype），必须对照 `.cu` 与单元测试。
- 指南中的 C600-U 案例（如 423 GB/s 寄存器反例）属于相邻芯片，不能写成 C500/C550 规则。
- 本记录没有通用融合加速比；融合收益依赖形状、寄存器预算与是否真实省掉全局往返，需同形状 A/B 实测。

## 参考与旧链接

- 旧 Wiki 页面：[kernel-fusion](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/kernel-fusion.md)（`technique-kernel-fusion`）
- 相关卡：[technique-epilogue-fusion](epilogue-fusion.md)、[technique-elementwise-fusion](elementwise-fusion.md)、[pattern-launch-bound](../runbooks/launch-bound.md)、[pattern-memory-bound](../runbooks/memory-bound.md)
- 旧来源：`doc-metax-kernel-optimization`、`doc-mcoplib-c500-optimization-guide`、`doc-mcoplib-operator-manual`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`、`prerequisites`：相邻操作共享数据且可表达于一次 launch；融合后仍满足寄存器/共享内存预算。
