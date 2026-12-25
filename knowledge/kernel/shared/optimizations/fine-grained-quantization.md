---
type: Optimization
title: 细粒度量化与 scale 布局
description: 每张量单一 scale 便宜但在 token/channel 动态范围相差数个数量级时精度差；细粒度量化按 token/channel/group/block 设 scale，算术简单，难点在 scale 粒度/dtype/内存序/打包与 GEMM 契约匹配。
tags:
- task.optimization
- task.design
- topic.quantization
- topic.precision
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/fine-grained-quantization.md
  locator: wiki/techniques/fine-grained-quantization.md
- key: c600-guide
  role: primary
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L967-L1064
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L967-L1064
- key: c500-guide
  role: supporting
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L265-L414
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L265-L414
- key: code-int8-quant
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/int8_quant_kernels.cu#L200-L211
  locator: op/int8_quant_kernels.cu#L200-L211
- key: code-scale-quant
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L67-L90
  locator: op/scale_dynamic_quant.cu#L67-L90
- key: code-swiglu-quant
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_swiglu_dq.cu
  locator: op/moe_swiglu_dq.cu; op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu
- key: doc-moe-w4a16
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-moe-w4a16.md#L1-L28
  locator: sources/docs/mcoplib-moe-w4a16.md#L1-L28
- key: doc-gemm-tn-configure
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-gemm-tn-configure.md#L1-L30
  locator: sources/docs/mcoplib-gemm-tn-configure.md#L1-L30
- key: sdk-env
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md#L1-L80
- key: repo-mcoplib-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcoplib/README.md#L1-L27
  locator: sources/repos/mcoplib/README.md#L1-L27
aliases:
- technique-fine-grained-quantization
- fine-grained-quantization
- quantization
- block-scaling
- per-token-quantization
- per-channel
- per-group
- pack-unpack
- weight-only-quantization
- w8a8
- w4a16
- int8
- fp8
- fp4
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- numerical-mismatch
- precision-loss
- low-throughput
- memory-bound
claims:
- id: quant-contract-granularity
  kind: doc
  section: 机制：粒度、格式与打包契约
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - doc-moe-w4a16
  - doc-gemm-tn-configure
  note: scale 粒度按 per-tensor/per-token/per-channel/per-group/blockwise 划分，消费方 scale dtype 与内存序固定（W8A8 fp32、W8A16/W4A16 bf16 b_scales、FP8 blockwise fp32）；W4A16 pack_factor=2、MoE gate K%32==0&&N%2==0/group_size>=32 且 2 的幂；W8A16/W4A16 universal gate K%16==0 且 group_size None 或 <=128 的 16 倍数；FP8 blockwise 当前仅 batch=1 且仅 1D A scale。
- id: quant-maca-implementation
  kind: code
  section: MACA 实现、芯片与失败模式
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - code-int8-quant
  - code-scale-quant
  - c500-guide
  - c600-guide
  - code-swiglu-quant
  - sdk-env
  locator: op/int8_quant_kernels.cu#L200-L211; op/scale_dynamic_quant.cu#L67-L90
  note: mcoplib per-token INT8 用 __builtin_mxc_rcpf 计算 127*rcpf(absmax) 并把 scale=absmax*0.0078740157 存下（定点化 1/127）；scale_dynamic_quant.cu 在 __MACA_ARCH__>=1600&&<1700 用 __builtin_mxc_cvt_pk4_f32tof8 打包 4 路 fp8，C500 fallback 标量；C600U 案例数字仅 C600U；mctlassEx 不支持组合可返回 None，C500/C600 wrapper 会转置到 k-major。
gaps: []
---
# 细粒度量化与 scale 布局

## 问题

每张量一个 scale 很便宜，但当 token 或 channel 的动态范围相差数个数量级时精度变差。细粒度量化按 token、channel、group 或 block 分配 scale，可使用 INT8、FP8 或 packed 4-bit 权重。算术简单，难点在**契约**：scale 粒度、scale dtype、scale 内存序、packing factor、group size 与 batch 限制必须与消费 GEMM 完全一致。算对了 scale 但布局错，会产生“看起来合理但错误”的输出，或消费方静默回退。

## 机制：粒度、格式与打包契约

| 方案 | scale 形状 | 典型用途 |
|---|---|---|
| Per-tensor | 一个标量 | 范围一致的激活/权重 |
| Per-token（动态） | `(M,1)` 或 `(M,)` | linear/MoE 激活量化 |
| Per-channel | `(1,N)` 或 `(N,)` | 沿输出通道的权重量化 |
| Per-group | `(N, K/group_size)` | W4A16/W8A16 权重，group 32/64/128 |
| Blockwise 1×128 / 128×128 | `(m,k/128)`、`(n,k/128)` | FP8 block-scaled GEMM |

- per-token scale 由运行时行 absmax 计算；per-channel 通常随权重预计算；block scale 按 `block_m×block_k` tile 计算。消费方 scale dtype 不是自由的：旧 Wiki 记录 mctlassEx W8A8 用 fp32 scale，W8A16/W4A16 用 bf16 `b_scales`，FP8 blockwise 用 fp32 scale。
- **数值格式**：INT8 对称 `scale=absmax/127`、`q=round(x*(127/absmax))` 并夹到 `[-127,127]`，mcoplib 用 `__builtin_mxc_rcpf` 避免除法；FP8 e4m3 有限范围约 `[-448,448]`，标量 fallback 显式 clamp；FP4/e2m1 材料中仅 TileKernels-Metax 有 cast 代码（commit `0266ab740980`），该仓面向 NVIDIA、无 MACA 构建/CI，不是可用 MACA FP4 证据。
- **打包与内存序契约**：
  - W4A16 pack 因子 2（每字节两个 4-bit 权重）；`pack_factor=1` 意味着 8-bit。旧 Wiki 记录 mctlassEx MoE W4A16 gate：`K%32==0 && N%2==0`、`pack_factor==2`、`group_size>=32` 且为 2 的幂；通用 W8A16/W4A16 gate：`K%16==0`、`group_size` 为 `None` 或 `<=128` 的 16 倍数。
  - FP8 blockwise 旧记录支持 batch size 1 且目前仅 1D A scale；`b_scales` 可为 1D `(n,k/128)` 或 2D `(n/128,k/128)`。
  - mctlassEx Python wrapper 在 arch 80/86（C500/C600）强制把 scale 转成 k-major（通过转置）；其他 arch 保留调用方布局。传错 major order 是静默正确性 bug，把已转置 buffer 再传一次会翻回错误。
  - scale 可随数据打包（如 masked-grouped 行带 4 个额外 scale 字节）或单独传；按具体 frontend，不要从一个约定推断另一个。
  - pack/unpack 是契约一部分：mcoplib 量化 kernel 把 8 个 int8 写成 1 个 int64（或 4 个成 uint32），W4A16 每字节两个 nibble 由 GEMM 解包，packed UE8M0 scale 每字组合多个 scale；打包/nibble 顺序错不是 scale 值能补救的数值 bug。

## MACA 实现、芯片与失败模式

- **mcoplib per-token INT8**（固定源码 `op/int8_quant_kernels.cu:200-211`）：向量读行后用归约求 absmax，`scale[token_idx] = block_absmax_val * 0.0078740157`（即 `1/127` 的近似常数），再用 `tmp_scale = 127.0f * __builtin_mxc_rcpf(block_absmax_val)` 量化并存储；`__builtin_mxc_rcpf` 避免热循环除法：

```cpp
if (tid == 0) {
  block_absmax_val = block_absmax_val_maybe;
  scale[token_idx] = block_absmax_val * 0.0078740157;
}
__syncthreads();
float const tmp_scale = 127.0f * __builtin_mxc_rcpf(block_absmax_val);
for (int i = tid; i < hidden_size; i += blockDim.x) {
  out[token_idx * hidden_size + i] = float_to_int8_rn(
      static_cast<float>(input[token_idx * hidden_size + i]) * tmp_scale);
}
```

- **FP8 packed 转换**（`op/scale_dynamic_quant.cu:67-90`）：注释说明 fp8_e4m3 4-wide HW pack 是 arch 1600（C600U）；源码 gate `#if defined(__MACA_ARCH__) && (__MACA_ARCH__ >= 1600) && (__MACA_ARCH__ < 1700)` 下用 `__builtin_mxc_cvt_pk4_f32tof8(a)` 把 4 个 f32 打成 4 个 e4m3；C500 走标量 clamp/cast fallback。C600U 无 signed packed int8 转换，旧 C600 指南解释某 cache 案例 int8 仅为 fp8 速率的 79%。
- **融合量化**（`op/moe_swiglu_dq.cu`、`op/sglang/csrc/quantization/fused_silu_mul_per_group_quant.cu`）：在寄存器算 scale 并一次写 packed 输出，避免中间 bf16 张量；属于逐元素融合而非 GEMM epilogue。
- mctlassEx `ScaledGEMM`/`MaskedGroupedGEMM`/`FusedMoeGEMM` 拥有 scale 契约；不支持 dtype/layout 可返回 `None` 或抛泛化 `TypeError`，应检查返回值与 dtype gate。

| 芯片 | 证据 | 边界 |
|---|---|---|
| C500 | mcoplib int8/fp8 kernel；mctlassEx arch 80 scale 转置 | 无 FP8 packed 转换；scalar fallback |
| C600U | `__MACA_ARCH__==1600` packed fp8；C600 指南案例 | 仅 C600U 数字 |
| C550 | 家族继承 C500 量化契约；FP8 attention/KV 受限；无 C550 运行 | 起点，需在 C550 验证 |

适合：行范围变化的激活（per-token）、通道范围变化的权重（per-channel/group）、128 元素 K block 的 FP8 GEMM。不适合：K 太小使 128 block 无样本、当前 FP8 blockwise frontend 的 batch>1、违反 `K%32`/`N%2`/`group_size` gate 的形状。

**失败模式/反例：**
- FP8 blockwise batch>1 或 2D A scale 当前 mctlassEx frontend 不支持，调用可失败或返回空结果。
- C500/C600 上 scale major order 错是静默错误（wrapper 转置到 k-major；再传转置 buffer 会翻转）。
- W4A16 `pack_factor!=2`、`K%32!=0`、N 奇数、group size 小于 32 或非 2 的幂会被拒绝或误读。
- per-token scale 放错 offset（独立张量 vs packed tail）会污染下一行。
- 全零行会除零，除非显式 guard；mcoplib SwiGLU 路径对全零设 `tmp_scale=0`。
- 从 NVIDIA 复制的 FP4 kernel 在此 MACA 环境不能构建；固定语料没有已验证 MACA e2m1 路径。
- **C600U 指南案例数字**（`scale_dynamic_quant` 974→1092 GB/s、`reshape_and_cache` fp8 289→479/int8 417 GB/s、`moe_swiglu_dynamic_quantize` 101→593 GB/s）都是 C600U source-reported，不可写成 C500/C550 结论。

**版本**：本地记录栈 MACA 3.8.2.6 + mctlassEx `0.1.1+metax3.8.2.2torch2.10`（本任务本地无 `/opt/maca`），Python 契约属于版本表面；`__MACA_ARCH__>=1600` gate 使 packed FP8 转换仅 C600U；mcoplib wheel 版本与 repo 快照可能不同，逐 op 检查可用性；C550 未表征。

## 参考与旧链接

- 旧 Wiki 页面：[fine-grained-quantization](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/fine-grained-quantization.md)（`technique-fine-grained-quantization`）
- 相关卡：[technique-epilogue-fusion](epilogue-fusion.md)、[technique-vectorized-loads](vectorized-loads.md)、[pattern-memory-bound](../runbooks/memory-bound.md)
- 旧来源：`doc-mcoplib-c500-optimization-guide`、`doc-mcoplib-c600-optimization-guide`、`doc-mcoplib-moe-w4a16`、`doc-mcoplib-gemm-tn-configure`、`sdk-maca-3-8-2-6`、`repo-mcoplib-readme`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`、`symptoms: [numerical-mismatch, precision-loss, low-throughput, memory-bound]`

## 旧链接保留

- [technique-wave-reduction](wave-reduction.md)
- [technique-shared-memory-tiling](shared-memory-tiling.md)
