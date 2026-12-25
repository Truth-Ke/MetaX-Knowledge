---
type: Concept
title: GEMM and GEMV
description: GEMM/GEMV：FLOPs 与字节/算术强度随 M 的标度、tiling/split-K/small-M 内核边界；SGLang v0522 线性层委托、BF16 GEMM 后端选择与 tiny_gemm 源码定位。
tags:
- task.design
- topic.operators
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-linear-col
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/linear.py#L616-L640
  locator: python/sglang/srt/layers/linear.py#L616-L640
  role: primary
- key: sglang-linear-row
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/linear.py#L1755-L1780
  locator: python/sglang/srt/layers/linear.py#L1755-L1780
  role: primary
- key: sglang-linear-classes
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/linear.py#L399-L430
  locator: python/sglang/srt/layers/linear.py#L399-L430
  role: primary
- key: sglang-bf16-gemm
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/unquant.py#L214-L295
  locator: python/sglang/srt/layers/quantization/unquant.py#L214-L295
  role: primary
- key: sglang-tiny-gemm
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/gemm/tiny_gemm.py#L54-L100
  locator: python/sglang/kernels/ops/gemm/tiny_gemm.py#L54-L100
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/graph_kernel.py
  role: evidence
  locator: gemm_gemv
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kernel-gpu/gemm-gemv.md
  locator: knowledge/generic/mechanisms/kernel-gpu/gemm-gemv.md
  role: reference
aliases:
- mechanism.kernel-gpu.gemm
- Matrix Multiplication
- Tiling
- Split-K
- Grouped GEMM
- Small-M GEMM
- 矩阵乘
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: gemm-intensity
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: gemm_gemv
  note: GEMM FLOPs/字节/AI 与 tiling/split-K/小矩阵边界；算例由脚本断言。
- id: gemm-sglang-backend
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-linear-col
  - sglang-linear-row
  - sglang-linear-classes
  - sglang-bf16-gemm
  - sglang-tiny-gemm
  locator: linear.py:399-430,616-640,1564-1580,1755-1780; unquant.py:214-295; tiny_gemm.py:54-100
  note: 线性层由 quant_method 决定 GEMM；BF16 后端按硬件/形状选择；tiny_gemm 处理小矩阵。
- id: gemm-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: gemm_gemv
  note: 小 M 大 tile、整除/后端约束、split-K 确定性与硬件门控是边界。
---
## 问题与边界

GEMM 计算 \(C[M,N]=A[M,K]B[K,N]\)（或 \(A B^\top\) 用于行主序权重 \([N,K]\)），FLOPs \(2MNK\)，最小元素访问 \(MK+KN+MN\)。算术强度随 \(M\) 增长：\(M=1\)（GEMV/decode）时权重读取主导，访存受限；大 \(M\) prefill 时计算受限。内核选择要处理 tiling（CTA 计算 \(BLOCK_M\times BLOCK_N\) 输出块、沿 \(K\) 流水）、小 \(M\) 的 split-K（把 \(K\) 切给多 CTA 再归约）、以及 router/head 等微小矩阵的专用内核（避免完整 tile 大量填充）。

## 第一性原理与公式

\[
FLOPs=2MNK,\qquad Bytes\approx b\,(MK+KN+MN),\qquad AI=\frac{FLOPs}{Bytes}
\]

若硬件 ridge point \(F_{peak}/BW_{HBM}\) 高于 \(AI\)，该形状 memory-bound；反之 compute-bound。Tiling 约束：\(BLOCK_M\times BLOCK_N\) 足够大以摊薄 A/B 加载，且多级共享内存流水不超过 SM 预算；K 不被 tile 整除时产生尾部浪费。Split-K：输出块数太少（小 M）时沿 K 并行，代价是部分和的第二归约/原子与额外缓冲。小形状（router/head）用单块/小 tile 专用核避免 \(BLOCK_M\gg M\) 的填充。

## 数值算例

取 \(N=K=4096\)、bf16（2 B）：

- \(M=1\)：FLOPs \(2\times1\times4096^2=33{,}554{,}432\)；字节 \(2\times(4096+4096^2+4096)=33{,}570{,}816\) B；AI≈0.9995 FLOP/B。
- \(M=512\)：FLOPs \(2\times512\times4096^2=17.18\times10^9\)；AI≈409.6 FLOP/B。
- 若 ridge point 示例为 300 TFLOP/s ÷ 2 TB/s=150 FLOP/B，则 \(M=1\) 明显访存受限，\(M=512\) 计算受限；说明 decode 应尽量走 GEMV/小 M 内核或减少权重读取（量化/批内复用），而 prefill 关注 tile 与张量核效率。数值由 `graph_kernel.py::gemm_gemv` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 稠密线性层很薄：`ColumnParallelLinear.forward` 与 `RowParallelLinear.forward` 调 `quant_method.apply`，由量化/未量化方法决定 GEMM 选择，TP 分片已在此之前应用：`python/sglang/srt/layers/linear.py:616-640`、`python/sglang/srt/layers/linear.py:1755-1780`；类定义 `python/sglang/srt/layers/linear.py:399-430`、`python/sglang/srt/layers/linear.py:1564-1580`。
- BF16 GEMM 后端选择 `initialize_bf16_gemm_config`：读取 `--bf16-gemm-backend`，按后端校验硬件（如 gemv 要求 SM90、cutedsl 要求 SM100/SM103 且对 batch size 依赖等），选择 split-K 或 CuTeDSL/FlashInfer/torch 路径：`python/sglang/srt/layers/quantization/unquant.py:214-295`。
- `tiny_gemm` 用于 router/head 尺寸矩阵：按 `(N,K,arch)` 选择 SIMT+`mma.sync` 变体并检查 N/K 整除、线程块与 warp 约束：`python/sglang/kernels/ops/gemm/tiny_gemm.py:54-100`。

## 失效模式与反例

- **prefill 张量核利用率低**：tile 太小、K 不可整除或未选对后端；检查实际 BLOCK_M/N/K 与达到的 TFLOPs。
- **decode 延迟被 GEMM launch/权重读主导**：小 M 却调用大 tile GEMM；检查是否选中 skinny/GEMV 路径或 split-K。
- **形状整除断言失败**：tiny_gemm 要求 K/N 满足线程/元素整除约束；不满足应回退通用路径而非硬跑。
- **split-K 精度/确定性漂移**：部分和归约顺序变化；确定性模式需核对路径。
- **后端与硬件不匹配**：如要求 SM90/SM100 的后端在别处启动报错；按源码校验选择。

## 未验证项与限制

本卡未测任何 GEMM 吞吐/延迟，AI 数值为解析计算；不同后端在具体 GPU 上的最优 tile/split 需实测标定，不能从 ridge point 直接推性能。旧 Wiki 中部分行号已漂移，本卡以固定提交定位为准。

## 相关概念

- [Tensor Parallelism](../parallelism/tensor-parallelism.md)
- [Quantized Compute](../quantization/quantized-compute.md)
- [Memory Access](memory-access.md)
- [Expert Compute](../moe/expert-compute.md)
- [Kernel Fusion](kernel-fusion.md)
- [GPU Kernel Metrics](../observability/gpu-kernel-metrics.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kernel-gpu.gemm`（`knowledge/generic/mechanisms/kernel-gpu/gemm-gemv.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
