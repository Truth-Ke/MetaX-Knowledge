# 量化（Quantization）

<!-- BEGIN MANAGED NAVIGATION -->
本主题从权重/激活量化到运行时兼容与数值质量，梳理量化在推理系统中的概念边界。

> 状态（含子目录）：稳定版（stable）5 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 权重与激活量化

#### 稳定版（stable）
- [权重量化（Weight Quantization）](weight-quantization.md)
- [激活量化（Activation Quantization）](activation-quantization.md)

### 量化计算、兼容性与数值质量

#### 稳定版（stable）
- [量化计算（Quantized Compute）](quantized-compute.md)
- [量化运行时兼容性（Quantization Runtime Compatibility）](quant-runtime-compatibility.md)
- [数值质量（Numerical Quality）](numerical-quality.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [激活量化（Activation Quantization）](activation-quantization.md) — 把激活张量按 per-tensor/per-token/per-group 动态或静态缩放到 FP8/INT8；缩放粒度、离群值、钳制与核布局决定精度和收益。 (`inference/shared/concepts/quantization/activation-quantization`, stable)
- [数值质量（Numerical Quality）](numerical-quality.md) — 量化改变的是误差来源与尺度：权重舍入、激活 scale 粒度/钳制、累加精度与批次不变性；需区分“误差小”与“模型质量可接受”。 (`inference/shared/concepts/quantization/numerical-quality`, stable)
- [量化运行时兼容性（Quantization Runtime Compatibility）](quant-runtime-compatibility.md) — 量化可用性是“检查点格式 × 缩放布局 × 内核/后端 × 设备能力 × KV/图捕获/适配器”的合取，注册支持不等于硬件支持。 (`inference/shared/concepts/quantization/quant-runtime-compatibility`, stable)
- [量化计算（Quantized Compute）](quantized-compute.md) — 量化检查点只有被 GEMM/分组 GEMM 直接消费才省流量；打包权重、scale 应用、激活量化与内核布局共同决定收益与可用性。 (`inference/shared/concepts/quantization/quantized-compute`, stable)
- [权重量化（Weight Quantization）](weight-quantization.md) — decode 每步重读权重，权重量化按位宽压缩字节矩阵；scale/zero 元数据、激活量化与 batch 大小决定实际收益。 (`inference/shared/concepts/quantization/weight-quantization`, stable)
<!-- END GENERATED INDEX -->
