---
type: Concept
title: Kernel Fusion
description: 算子融合：中间张量读写/launch 节省公式、融合收益与寄存器/共享内存占用边界；SGLang v0522 SiluAndMul、RMSNorm 与 fused_qk_norm_rope 源码定位及 KernelWiki 参考说明。
tags:
- task.optimization
- topic.operators
- topic.data_movement
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-activation
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/activation.py#L131-L160
  locator: python/sglang/srt/layers/activation.py#L131-L160
  role: primary
- key: sglang-rmsnorm
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/layernorm.py#L513-L600
  locator: python/sglang/srt/layers/layernorm.py#L513-L600
  role: primary
- key: sglang-rmsnorm-native
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/layernorm.py#L917-L940
  locator: python/sglang/srt/layers/layernorm.py#L917-L940
  role: primary
- key: sglang-qk-rope
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/fused_qknorm_rope.py#L37-L150
  locator: python/sglang/kernels/ops/attention/fused_qknorm_rope.py#L37-L150
  role: primary
- key: kernelwiki-fusion
  snapshot: general-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/kernel-fusion.md#L1-L51
  locator: wiki/techniques/kernel-fusion.md#L1-L51
  role: reference
- key: derivation
  resource: sources/evidence/general/scripts/graph_kernel.py
  role: evidence
  locator: kernel_fusion
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kernel-gpu/kernel-fusion.md
  locator: knowledge/generic/mechanisms/kernel-gpu/kernel-fusion.md
  role: reference
aliases:
- mechanism.kernel-gpu.fusion
- Operator Fusion
- Epilogue Fusion
- Fused Norm
- Fused RoPE
- 算子融合
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: fusion-traffic-model
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: kernel_fusion
  note: 融合节省中间张量读写与 launch 的公式及占用率边界；算例由脚本断言。
- id: fusion-sglang-ops
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-activation
  - sglang-rmsnorm
  - sglang-rmsnorm-native
  - sglang-qk-rope
  locator: activation.py:131-160; layernorm.py:513-600,917-940; fused_qknorm_rope.py:37-150
  note: SiluAndMul/RMSNorm 为 BaseFusedOp，融合 QK-norm+RoPE 有显式门控。
- id: fusion-kernelwiki
  kind: doc
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
  evidence:
  - kernelwiki-fusion
  locator: wiki/techniques/kernel-fusion.md:1-51
  note: KernelWiki 参考文档说明相邻算子融合前提为寄存器/共享内存预算；source-reported，非实测。
---
## 问题与边界

相邻算子 \(y=f(x)\)、\(z=g(y)\) 未融合时需两次 launch 与 `read x + write y + read y + write z` 流量；融合后一次 launch、`read x + write z`，省去中间写回与重读。融合收益来自中间张量足够大且算力/访存比低（逐元素、归一化、RoPE、量化/反量化、残差加等）；不利场景是融合核超出寄存器/共享内存预算、占用率下降或迫使串行化原本可并行的工作。融合还可能改变浮点归约顺序导致数值差异。

## 第一性原理与公式

若中间张量 \(Y\) 大小为 \(S_Y\) 字节，未融合相对融合多传输 \(2S_Y\)（写+读），另多一次 launch \(t_l\)：

\[
\Delta T\approx \frac{2S_Y}{BW}+t_l
\]

但融合核可能提高寄存器压力 \(R_{fused}\) 使占用率 \(O\propto R_{limit}/R_{fused}\) 下降，若降得过低反而变慢；因此融合判据：

\[
\Delta T>\Delta T_{occupancy}+C_{extra\_compute}
\]

对反复读写的逐元素链（如激活、norm+quant）收益最直接；对计算量大、中间张量小的核收益有限。

## 数值算例

中间张量 \(T=4096\) 个 token、隐藏维 4096、bf16 → \(4096\times4096\times2=32\) MiB。未融合写回+重读 64 MiB；假设 2 TB/s HBM 带宽，单这一项约 33.55 us；再加省一次 launch 约 3 us。若融合使占用率从 8 块/SM 降到 2 块/SM，访存延迟隐藏变差，可能抵消收益——需用 profiler 比较而非只看理论流量。数值由 `graph_kernel.py::kernel_fusion` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `SiluAndMul` 继承 `BaseFusedOp`；`forward_cuda` 分配输出并调用 `silu_and_mul`，在行宽向量对齐时走 JIT 激活核，否则回退 AOT `sgl_kernel` 实现；AITER/CPU/NPU/XPU 各有变体由 op 分发器选择：`python/sglang/srt/layers/activation.py:131-160`。
- `RMSNorm` 也是 `BaseFusedOp`，`forward_cuda` 处理空输入、variance 覆盖、batch-invariant 模式与融合 residual+量化路径后调用所选 norm 核；另有 `forward_native` 供对照：`python/sglang/srt/layers/layernorm.py:513-600`、`python/sglang/srt/layers/layernorm.py:917-940`。
- `fused_qk_norm_rope` 把 QK RMSNorm 与 RoPE 融合在单个 JIT 核；`can_use_fused_qk_norm_rope` 按 head dim/布局/dtype 门控：`python/sglang/kernels/ops/attention/fused_qknorm_rope.py:37-150`。

补充参考（MACA 文档口径，source-reported 非本卡实测）：MetaX-KernelWiki 将 kernel fusion 归为共享数据相邻算子合并，前提是融合核仍满足寄存器/共享内存预算：`wiki/techniques/kernel-fusion.md:1-51`。

## 失效模式与反例

- **profile 仍见两个核**：融合路径未选中（门控/dtype/对齐不满足）或后端回退；检查 op backend 与输入对齐。
- **启用融合后 logits 变化**：归约顺序/舍入或融合量化精度改变；与 `forward_native` 对照并检查确定性/精度门控。
- **融合后反而更慢**：占用率下降/寄存器溢出/共享内存限制；减少融合范围或分块。
- **只算流量忽略 compute**：中间张量小或计算重时，省流量收益低于额外核开销。
- **对齐/尾部处理错误**：行宽非向量对齐时未走回退路径导致越界/错值；测试尾部形状。

## 未验证项与限制

本卡未运行融合核性能测试；数值为假设带宽/launch 参数。KernelWiki 文档为 source-reported 参考，不等同于实测；MACA 具体融合支持需以固定源码与设备验证。旧 Wiki 中部分行号已漂移，以本卡固定提交定位为准。

## 相关概念

- [Memory Access](memory-access.md)
- [GEMM and GEMV](gemm-gemv.md)
- [torch.compile](../graph-compile/torch-compile.md)
- [CUDA Graph](../graph-compile/cuda-graph.md)
- [Numerical Quality](../quantization/numerical-quality.md)
- [GPU Kernel Metrics](../observability/gpu-kernel-metrics.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kernel-gpu.fusion`（`knowledge/generic/mechanisms/kernel-gpu/kernel-fusion.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
