---
type: Optimization
title: Epilogue 融合与 scaled 输出
description: 把 bias、activation、scale、quantization 融进 GEMM epilogue，避免最大张量的额外写回再读；约束是 dtype 与 scale 布局契约，记录线性组合、MacaLinearCombinationScale、量化输出误区与未构建路径。
tags:
- task.optimization
- task.design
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
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/epilogue-fusion.md
  locator: wiki/techniques/epilogue-fusion.md
- key: doc-mcoplib-gemm-tn-configure
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-gemm-tn-configure.md#L1-L30
  locator: sources/docs/mcoplib-gemm-tn-configure.md#L1-L30
- key: doc-mcoplib-moe-w4a16
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-moe-w4a16.md#L1-L28
  locator: sources/docs/mcoplib-moe-w4a16.md#L1-L28
- key: code-gemm-tn-configure
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/include/gemm_tn_configure.h#L40-L95
  locator: op/sglang/include/gemm_tn_configure.h#L40-L95
- key: public-mctlass-epilogue
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/epilogue/thread/linear_combination.h#L55-L78
  locator: include/mctlass/epilogue/thread/linear_combination.h#L55-L78
- key: mcflashinfer-gemm
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/gemm.py#L574-L589
  locator: flashinfer/gemm.py#L574-L589
- key: repo-mcflashinfer-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcflashinfer/README.md#L1-L99
  locator: sources/repos/mcflashinfer/README.md#L1-L99
- key: repo-mctlass-readme-mx
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md#L1-L101
- key: repo-mcoplib-readme
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcoplib/README.md#L1-L27
  locator: sources/repos/mcoplib/README.md#L1-L27
- key: sdk-env
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md#L1-L80
aliases:
- technique-epilogue-fusion
- epilogue-fusion
- epilogue
- kernel-fusion
- elementwise-fusion
- gemm
- moe
- quantization
- mctlass
- mctlass-ex
- mma
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- register-pressure
- shared-memory-pressure
- numerical-mismatch
- low-throughput
claims:
- id: epilogue-contract
  kind: code
  section: 机制：线性组合、scaled epilogue 与量化输出
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - public-mctlass-epilogue
  - code-gemm-tn-configure
  - doc-mcoplib-gemm-tn-configure
  locator: include/mctlass/epilogue/thread/linear_combination.h#L55-L78; op/sglang/include/gemm_tn_configure.h#L40-L95
  note: 公开 mcTlass LinearCombination 计算 D=alpha*acc+beta*source+uniform，kCount 控制每次宽写；mcoplib gemm_tn_configure.h 实例化 MacaDefaultMaskedGroupedGemm + MacaLinearCombinationScale<ElementAccumulator,4,ElementCompute,ElementOutput,ScaleAvBv>（CTA 128x128x256/warp 64x64x256/instr 16x16x16/4 stages），但该 .cu 未在快照构建引用中。
- id: epilogue-quant-caveat
  kind: doc
  section: 失败模式与版本边界
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - doc-mcoplib-moe-w4a16
  - mcflashinfer-gemm
  - repo-mcflashinfer-readme
  - sdk-env
  note: mctlassEx ScaledGEMM 契约在旧记录中输出 bf16，BLOCKWISE1D1D/1D2D 是 scale 模式不是 FP8 输出；McFlashInfer SegmentGEMMWrapper 的 sm80 分支是 per-segment torch.mm（即存在 mcTlass 代码不代表高层执行它）；bias dtype 须匹配 C，azp shape 是契约一部分，mctlassEx 不支持组合可返回 None；C550 无运行。
gaps: []
---
# Epilogue 融合与 scaled 输出

## 问题

GEMM 后再跑独立 bias、activation、scale、quantization kernel 会把完整 GEMM 输出写回全局内存、再读回，并为每个操作启动一次 kernel。对 `[tokens, hidden]` 输出，这是对层内最大张量额外一次写+读，在 decode 形状下常比 GEMM 本身还大。Epilogue 是天然融合点：累加器 fragment 已在寄存器，输出只写一次。约束主要在 dtype 与 scale 布局契约，而不是算术。

## 机制：线性组合、scaled epilogue 与量化输出

**Linear combination**：公开 mcTlass `include/mctlass/epilogue/thread/linear_combination.h:55-78` 计算（注释原文）：

```text
D = alpha * accumulator + beta * source + uniform
```

每个输出 fragment 应用；`beta` + source 实现 residual/累加到 C，`alpha` 缩放 GEMM 结果。`Count` 让一次操作覆盖宽 store（通常 `128 / sizeof(Output)`）；类族包含 ReLU、GELU、SiLU、clamp、bias、residual 与通用 functor 变体。融合 op 在最后一次 MMA 之后、全局 store 之前执行，因此没有中间张量。

**Scaled epilogue**：`MacaLinearCombinationScale` 在 linear combination 上扩展 per-row/per-column scale、bias 与非对称 zero-point；旧 Wiki 记录的 `Params`：`scale_a`（`[m,1]` 或标量）、`scale_b`（`[n,1]` 或标量）、`bias [n]`、`azp_adj [n]`、`azp [m]`，顺序为 `out = scale_m * (scale_n * (acc - azp_term)) + bias`。scale-type 枚举选择向量（Av/Bv）与 per-token（As/Bs）A/B 缩放，可选 bias、非对称 zero-point 与 per-token zero-point；这是 INT8/W8A8 输出路径：int32 累加在 store 前缩放为 bf16。

**当前源码实例（mcoplib `39511c53` `op/sglang/include/gemm_tn_configure.h`，本任务已核对 L40-95）：**

```cpp
using ShapeMMAThreadBlock = mctlass::gemm::GemmShape<128, 128, 256>;
using ShapeMMAWarp       = mctlass::gemm::GemmShape<64, 64, 256>;
using ShapeMMAOp         = mctlass::gemm::GemmShape<16, 16, 16>;
mctlass::epilogue::thread::ScaleType::ScaleBiasKind const scaleType =
    mctlass::epilogue::thread::ScaleType::ScaleAvBv; // 其它枚举注释列出 pass 测试过
using GemmKernel = typename mctlass::gemm::kernel::MacaDefaultMaskedGroupedGemm<...,
  mctlass::epilogue::thread::MacaLinearCombinationScale<
      ElementAccumulator, 4, ElementCompute, ElementOutput, scaleType>,
  mctlass::gemm::threadblock::GemmBatchedIdentityThreadblockSwizzle, 4>::GemmKernel;
using mctlassGemm = mctlass::gemm::device::MacaMaskedGroupedGemmAdapter<GemmKernel>;
```
这些数值是一个真实配置，不是普适最优；KernelWiki `doc-mcoplib-gemm-tn-configure` 记录对应 `.cu`（`grouped_gemm_mctlass_int8_cuda.cu`、`moe_fused_w4a16_cuda.cu`）在快照中未发现 CMake/setup 构建引用，标 source-reported/unbuilt。

**量化输出误区**：真正量化的 epilogue（写 FP8/INT8 而非 bf16）需要 kernel 契约显式暴露量化 C type 与 scale。旧 Wiki 记录 mctlassEx `ScaledGEMM` 契约对 W8A8/W8A16/W4A16 与 blockwise FP8 列 bf16 C；量化输出融合由单独 mcoplib 逐元素 kernel 完成（SwiGLU+quant、RMSNorm+quant、cache+quant）。不要把 `BLOCKWISE1D1D`/`BLOCKWISE1D2D` epilogue 名当成 FP8 输出——它们描述 scale 模式。宣称量化 GEMM epilogue 前先核对 C dtype。

## MACA 实现与未构建路径

- **Base mcTlass**：在 `DefaultGemm`/`DefaultGemmGrouped` 的 Epilogue 模板参数实例化 `LinearCombination<ElementOutput, Count, ElementAccumulator, ElementCompute, Scale>`；epilogue 直接写输出 iterator，除非所选 policy 使用共享内存累加器。
- **mcoplib INT8 masked grouped**：`ElementA/ElementB=int8_t`、`ElementC=maca_bfloat16`、`ElementAccumulator=int32_t`、`ElementCompute=float`，`MacaLinearCombinationScale<...,4,...>`，CTA 128×128×256、warp 64×64×256、instr 16×16×16、4 stages；文件未构建，source-reported。
- **McFlashInfer group GEMM**：旧记录 `LinearCombination<DType,8,float,float>` 在 `DefaultGemmGrouped` 内、CTA 128×128×32、warp 64×64×32、instr 16×8×16、2 或 4 stages；高层 `SegmentGEMMWrapper` 在 sm90 分支调用 cutlass_segment_gemm，sm80 分支是 per-segment `torch.mm`（本地 `flashinfer/gemm.py:574-589` 可见 `torch.mm` 调用，`repo-mcflashinfer-readme` 也记录 non-sm90 回退），因此 mcTlass epilogue 只有直接调用注册 op 才可能到达；存在代码不是执行证据。
- **mctlassEx epilogue 枚举（旧 Wiki 记录）**：`DEFAULT`、`BIAS`、`{Av,As}×{Bv,Bs}` 家族（`_BIAS`、`_BIAS_AZP`、`_BIAS_AZP_PERTORKEN`）以及 `BIAS_PERGROUP`、`BLOCKWISE1D1D`、`BLOCKWISE1D2D`；frontend 校验 dtype/layout，不支持的组合可返回 `None`。
- mcoplib 的 fused elementwise kernels（如 `fused_silu_mul_dq_quant`）效果类似 epilogue（中间量留寄存器、一次量化写），但不是 GEMM epilogue，应归入逐元素融合。

| 芯片 | 证据 | 备注 |
|---|---|---|
| C500 | mcTlass epilogue 头；mcoplib INT8 masked grouped 配置 | 配置 `.cu` 在快照中未构建 |
| C600U | McFlashInfer group GEMM；C600 fused-quant 案例 | 仅 C600U 数字 |
| C550 | 家族继承 C500 scale-type 契约；无 C550 运行 | 需在 C550 构建确认所选 epilogue |

适合：同形状 bias/activation/scale 的 GEMM/MoE 输出；输出写占比较大的 decode GEMM；带 per-channel B scale 的 INT8 W8A8。不适合：需要跨 tile 归约的 epilogue、需要 transpose 的不同布局输出、融合 activation 抬高寄存器反而损失 occupancy 的情况。

## 失败模式与版本边界

- **bias dtype 必须匹配 C**：float bias 配 bf16 C 会被拒绝或误转换。
- `azp_adj`/`azp` 形状与 dtype 是契约的一部分：`azp_adj` 是 int32 行向量、`azp` 是 int32 `(M,1)`；per-token zero point 是独立 scale type，不是运行时开关。
- mctlassEx 对不支持的 dtype/layout 组合可静默返回 `None`：检查返回值与 dtype gate。
- 大 epilogue tile 抬高寄存器压力并可能降低 occupancy；int32 累加器上 `Count=4` 是折中而非通用宽度。
- 量化输出假设对 ScaledGEMM 文档契约不成立（列 bf16）；从 epilogue 写 FP8 需要 kernel 显式暴露该 C type。
- 需要跨 tile 归约的融合 epilogue 无法在 per-thread output op 内完成，需要独立 reduce（见 [technique-split-k](split-k.md)）。
- **成功/边界记录**：旧 Wiki 称 C500 指南的 fused SiLU+quant 案例中间量不落全局；C600U SwiGLU+quant 从 101→593 GB/s 是 C600U 上融合+内存调度的增益，不是 GEMM epilogue 收益；mcoplib INT8 masked grouped 配置是真实实例化但未构建。
- **版本**：`MacaLinearCombinationScale`、scale-type 枚举与 mctlassEx 枚举绑定已安装 SDK/mctlassEx（本地记录 `0.1.1+metax3.8.2.2torch2.10`，但本任务环境无 `/opt/maca`）；公开 mcTlass 3d125cdd 含 Base epilogue 头但非 SDK 副本。McFlashInfer 属 FlashInfer 0.2.6 at `4d23f89f`，高层回退意味着存在不等于执行。C550 无测量，C500 epilogue 契约仅家族继承。

## 参考与旧链接

- 旧 Wiki 页面：[epilogue-fusion](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/epilogue-fusion.md)（`technique-epilogue-fusion`）
- 相关卡：[technique-elementwise-fusion](elementwise-fusion.md)、[technique-kernel-fusion](kernel-fusion.md)、[technique-split-k](split-k.md)、[lang-mctlass](../guides/mctlass.md)
- 旧来源：`doc-mcoplib-gemm-tn-configure`、`doc-mcoplib-moe-w4a16`、`repo-mctlass-readme-mx`、`repo-mcflashinfer-readme`、`repo-mcoplib-readme`、`sdk-maca-3-8-2-6`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`、`symptoms: [register-pressure, shared-memory-pressure, numerical-mismatch, low-throughput]`

## 旧链接保留

- [technique-fine-grained-quantization](fine-grained-quantization.md)
- [technique-persistent-kernels](persistent-kernels.md)
- [technique-vectorized-loads](vectorized-loads.md)
