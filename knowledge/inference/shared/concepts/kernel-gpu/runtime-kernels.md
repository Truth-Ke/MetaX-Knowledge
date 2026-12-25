---
type: Concept
title: Runtime Kernels
description: 运行时小内核：launch-bound 判据、采样/温度 softmax/renorm 两段归约与 vocab 带宽、惩罚稀疏更新；SGLang v0522 Sampler、sampling 注册与 temperature softmax 源码定位。
tags:
- task.optimization
- topic.operators
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-sampler
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/sampler.py#L146-L200
  locator: python/sglang/srt/layers/sampler.py#L146-L200
  role: primary
- key: sglang-sampler-probs
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/sampler.py#L392-L420
  locator: python/sglang/srt/layers/sampler.py#L392-L420
  role: primary
- key: sglang-sampler-logits
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/sampler.py#L682-L700
  locator: python/sglang/srt/layers/sampler.py#L682-L700
  role: primary
- key: sglang-sampling-init
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/sampling/__init__.py#L38-L105
  locator: python/sglang/kernels/ops/sampling/__init__.py#L38-L105
  role: primary
- key: sglang-temp-softmax
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/sampling/temperature_softmax.py#L14-L100
  locator: python/sglang/kernels/ops/sampling/temperature_softmax.py#L14-L100
  role: primary
- key: sglang-renorm
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/sampling/renorm_triton.py#L15-L60
  locator: python/sglang/kernels/ops/sampling/renorm_triton.py#L15-L60
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/graph_kernel.py
  role: evidence
  locator: runtime_kernels
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kernel-gpu/runtime-kernels.md
  locator: knowledge/generic/mechanisms/kernel-gpu/runtime-kernels.md
  role: reference
aliases:
- mechanism.kernel-gpu.runtime-kernels
- Sampling Kernels
- RoPE Kernel
- RMSNorm Kernel
- KV Copy
- MoE Router Kernel
- 运行时内核
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: runtime-kernel-launch-model
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: runtime_kernels
  note: launch-bound 判据、两段 softmax 与词表读流量公式；算例由脚本断言。
- id: runtime-kernel-sglang
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-sampler
  - sglang-sampler-probs
  - sglang-sampler-logits
  - sglang-sampling-init
  - sglang-temp-softmax
  - sglang-renorm
  locator: sampler.py:146-200,392-420,682-700; sampling/__init__.py:38-105; temperature_softmax.py:14-100; renorm_triton.py:15-60
  note: Sampler 分派、sampling 注册/两段 softmax 与 renorm 实现可定位；旧引用文件不存在。
- id: runtime-kernel-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: runtime_kernels
  note: 小核 launch、批大小一致性、首次 JIT、惩罚全表流量与 CPU 同步是边界。
---
## 问题与边界

每步除大 GEMM/注意力外还有大量小内核（RMSNorm、RoPE、KV 写、采样、惩罚等）。在约 2–5 us/launch 的开销下，50 个小核（150 us）可超过一个 200 us 的 GEMM；解码 TPOT 常被 launch 数与行局部往返支配而非算力。采样是词表归约+选择：softmax 过 \(V\)（常 128k–256k）、top-k/top-p 过滤、再采样或 argmax；词表归约是访存受限（每行 \(V\times\) 元素字节），需分块归约/两段核。惩罚/偏置是稀疏更新；对全 logits 张量读写会付出每行 \(V\) 的流量。

## 第一性原理与公式

launch-bound 判据：若小核总时间 \(\sum t_i\) 中 \(N_{launch}\cdot t_l\) 占比高，融合/减少 launch 收益最大。采样温度 softmax 分两段：

\[
m=\max_j(z_j/T),\quad S=\sum_j e^{(z_j/T-m)},\quad p_j=e^{(z_j/T-m)}/S
\]

两段/分块减少单块寄存器与中间写回；top-k 可用基数选择/阈值划分避免全排序 \(O(V\log V)\)；top-p 需要排序或迭代阈值。词表读流量 \(Bytes=V\cdot b\cdot B\)（按行批大小）；采样与惩罚应尽量留在设备上并避免 CPU 同步。

## 数值算例

50 个小核各 3 us → 150 us，对比 200 us GEMM，launch 占比高；应优先融合 norm/RoPE/quant。词表 \(V=128{,}000\)、float32 每行 512 KB；批 32 行读取 16.38 MB，假设 2 TB/s 约 8.19 us（读一次，未计多遍）。若惩罚对全 logits 做读写，每行 2×512 KB≈0.98 MiB，稀疏更新可省大部分流量。数值由 `graph_kernel.py::runtime_kernels` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `Sampler` 类与 `forward`：处理自定义 logit 处理器/NaN 清理、greedy/sampling 掩码、TP 同步，并分派 `_sample_from_probs` 或 `_sample_from_logits`：`python/sglang/srt/layers/sampler.py:146-200`、`python/sglang/srt/layers/sampler.py:392-420`、`python/sglang/srt/layers/sampler.py:682-700`。
- sampling 操作注册与封装：`softmax`（可带温度；ROCm 温度路径走 `temperature_softmax`）、`top_k_renorm_probs`/`top_p_renorm_probs` 通过 `get_kernel("sampling.*", KernelBackend.AOT)` 调 `sgl_kernel.sampling`：`python/sglang/kernels/ops/sampling/__init__.py:38-105`。
- 温度 softmax 分块实现（partial max/sumexp、combine、normalize 核）：`python/sglang/kernels/ops/sampling/temperature_softmax.py:14-100`；renorm Triton 实现（mask+partial sum、normalize）：`python/sglang/kernels/ops/sampling/renorm_triton.py:15-60`。

**与旧 Wiki 的差异**：旧稿引用的 `topk.py`、`softmax_triton.py`、`penalty_counts.py` 在固定提交 `dab23465` 树中不存在（目录已重组为 `sampling/__init__.py`、`temperature_softmax.py`、`renorm_triton.py` 等）；本卡只引用固定树实际路径。

## 失效模式与反例

- **TPOT 被小核支配**：统计每步 launch 数，寻找未融合 norm/RoPE/quant 与逐行多遍核；融合/合并行局部处理。
- **不同批大小采样结果不一致**：归约顺序/融合采样器差异；关闭融合采样器或用确定性路径对照。
- **首 token 慢**：JIT/后端加载首次解析与编译；服务前预热，不在首请求测量稳态。
- **惩罚开销大**：对全词表读写而非稀疏更新/设备内计数；检查惩罚实现路径。
- **top-k/top-p 结果偏差**：阈值/哨兵或全排序截断不同；与 CPU/参考实现按同一掩码语义对比。
- **CPU 同步隐藏成本**：采样后同步/拷贝回 CPU 打断流水；尽量在设备侧完成直到必要输出边界。

## 未验证项与限制

本卡未测采样/惩罚内核性能或正确性边界，数值为假设参数；不同采样后端（AOT/JIT/Triton/FlashInfer 等）支持与语义差异需按固定环境核对。旧引用缺失文件不纳入证据。

## 相关概念

- [Sampling](../sampling-structured-output/sampling.md)
- [Kernel Fusion](kernel-fusion.md)
- [Memory Access](memory-access.md)
- [Kernel Dispatch](kernel-dispatch.md)
- [Request KV Lifecycle](../kv-cache-state/kv-lifecycle.md)
- [Recurrent State Pool](../kv-cache-state/recurrent-state-pool.md)
- [GPU Kernel Metrics](../observability/gpu-kernel-metrics.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kernel-gpu.runtime-kernels`（`knowledge/generic/mechanisms/kernel-gpu/runtime-kernels.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合，并更新固定树采样路径）。
