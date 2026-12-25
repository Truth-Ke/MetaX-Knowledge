---
type: Concept
title: GPU 与内核指标（GPU and Kernel Metrics）
description: GPU 利用率、forward occupancy 与 MFU 是三件不同的事：先核对 FLOPs/字节模型与计时窗口，再判断是否算力或访存受限。
tags:
- task.debugging
- task.optimization
- topic.performance
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_gpu-kernel-metrics
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] gpu-kernel-metrics
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### gpu-kernel-metrics
- key: sg-mfu-constants
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/metrics_reporter.py#L532-L594
  locator: python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L532-L594
- key: sg-mfu-tflops
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/metrics_reporter.py#L776-L804
  locator: python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L776-L804
- key: sg-forward-occupancy
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/metrics_reporter.py#L183-L211
  locator: python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L183-L211
- key: vllm-pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: sources/evidence/serving/pin_catalog.md:L166-L179
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/observability/gpu-kernel-metrics.md
  locator: knowledge/generic/mechanisms/observability/gpu-kernel-metrics.md
aliases:
- mechanism.observability.gpu-kernel
- MFU
- GPU utilization
- CUDA graph stats
- kernel timing
- GPU 指标
- 内核指标
- MFU 估计
- GPU and Kernel Metrics
- GPU 与内核指标（GPU and Kernel Metrics）
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: principle
  kind: doc
  section: 第一性原理与推导
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_gpu-kernel-metrics
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_gpu-kernel-metrics
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-mfu-constants
  - sg-mfu-tflops
  - sg-forward-occupancy
  locator: python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L532-L594; python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L776-L804; python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L183-L211
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: doc
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - pin-audit
  locator: pin_catalog.md:### gpu-kernel-metrics
  note: 在 vLLM-metax pin 未找到对应插件实现；该 pin 仅含插件，不存在上游 core 对照断言。
gaps: []
---
## 第一性原理与推导

- `MFU = achieved_FLOPs / (peak_FLOPs × elapsed)`。若不知道或未校准 `peak_FLOPs`，只能报 achieved TFLOPS 与口径，不能冒充 MFU 绝对值。
- 推导算例（与 `derive_checks.py` 一致）：假设模型 `P=1e9` 参数、单步处理 `T=512` token、步时 `10 ms`，则线性部分 `FLOPs≈2·P·T=1.024e12`，achieved `102.4 TFLOP/s`；若假设峰值 `200 TFLOP/s`，MFU 为 `0.512`。同一模型权重 `2 GB` 在假设 1 TB/s 读带宽下仅读权重就要 `2 ms`，说明步时里还含访存与 KV 等项，FLOPs 估算不等于完整耗时。
- 时间占用比（GPU busy / forward occupancy）与 MFU 独立：一个高占用但主要做访存/小 kernel 的 forward 可以有低 MFU。

## 适用条件、反例与假设核验

- **反例（busy≠MFU）**：若 decode 小 batch 的每步时间由权重读取或 KV 读取主导，GPU 时间几乎占满但 MFU 可以很低；反之推断“GPU 忙所以算力用满”是错误结论。
- **假设 [已核对-源码]**：SGLang 的 MFU 是**估计值**：`_init_estimated_perf_constants` 用 hidden/layer/head/intermediate 等估算每 token 线性 FLOPs、attention dot FLOPs、KV 写字节与权重读字节，并注明“KV cache quantization-aware bytes can be added in a follow-up”，即忽略 KV 量化字节差异 （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L532-L594`）。
- **假设 [已核对-源码]**：SGLang 日志同时区分 SoL（用 device timer 的实际 forward span）与 wall-clock 估计的 `est. prefill TFLOPS/s`；源码注释明确后者除以 inter-log gap，与单 forward 设备执行可不同，因此有 SoL 时省略后者 （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L776-L804`）。
- **假设 [已核对-源码]**：`_ForwardOccupancyLogWindow` 的 `fwd_occupancy = gpu_seconds / wall_ns`，分母含整个窗口和 idle gap；另有 `fwd+idle occupancy`，二者不是“有效计算占比” （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L183-L211`）。
- **未验证边界**：本卡假设峰值/带宽并非任何 MetaX 卡实测；KernelWiki 的 C500 带宽条目为 pending（见 roofline 卡），不用于计算 MFU。

## 机制与数据流

1. 模型执行层采集每步 forward 设备时间/事件、kernel 或 CUDA graph 图捕获状态、memory pool 统计。
2. 指标层按模型配置估算 FLOPs/字节（或接收外部 profile），按计时窗口计算 achieved TFLOPS、MFU 估计与 occupancy。
3. 诊断时联合：GPU busy、forward device span、kernel 时间线、attention/GEMM 形状、KV cache 读写、CUDA graph 命中与调度 CPU 时间。
4. 对“batch 满了但吞吐低”的判断，需要区分：内存带宽瓶颈、低效小 kernel、同步/通信等待、CPU 调度瓶颈、或 padding/无效 token。

## SGLang 实现证据（pin dab23465）

- `_init_estimated_perf_constants` 计算 `_linear_flops_per_token`、`_attn_dot_flops_coeff`、`_kv_cache_bytes_per_token`、`_weight_read_bytes_per_token`，并注明暂未计入 KV 量化字节 （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L532-L594`）。
- 日志在 `--enable-mfu-metrics` 下优先报告 SoL；否则报告基于 `gap_latency` 的估计 TFLOPS，并调用 `increment_estimated_perf` 写入估计 FLOPs/读写字节 （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L776-L804`）。
- `_ForwardOccupancyLogWindow` 以 GPU 秒/墙钟秒计算占用并输出含 idle 版本 （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L183-L211`）。
- 这些是估计/计时口径，不是硬件计数器；未在 MetaX 上验证数值准确度。

## vLLM-metax 实现证据（pin 2b99eff7）

- `pin_catalog.md` 审计：插件源码中 `mfu|prometheus` 无命中；`metrics` 仅 PD proxy `/metrics` 转发和 `pymxsml` 的 GPM 结构体绑定。插件本身不提供引擎级 GPU/MFU 指标实现。
- 插件侧与 kernel 相关的可观测性更偏向具体模型/算子路径（例如等待/profiling 注释，见源文件），不构成通用 kernel 指标；上游 vLLM 的 GPU/MFU 指标不在本 pin 仓库内，不能给行号级断言。

## 配置与对照

- SGLang：`--enable-mfu-metrics`（估计 MFU 相关 Prometheus 指标）、`--enable-metrics`、`--enable-forward-pass-metrics`（每迭代 ZMQ 发布调度指标）、`--show-time-cost` 等（见 `fields/observability.py`）。
- Profiling 对照：NVTX/阶段计时、device timer 与外部 profiler；比较时锁定同一模型/dtype/batch/序列分布与图捕获状态。
- 读取指标时要标注口径：设备时间 vs wall-clock gap、是否含 idle、是否含 KV 量化、按 rank 还是聚合。

## 诊断与限制

- 症状：batch 满、GPU 利用率高、吞吐低 → 先看是否 memory-bound/小 kernel/等待，而不是直接调大 batch；检查实际 kernel 时间与字节量。
- 症状：MFU 估计突然下降 → 检查输入长度分布、KV 量化配置、是否启用/失效 CUDA graph、是否有 padding/空转与通信等待。
- 限制：本卡无硬件实测，不给 MFU 目标值；估计公式与实际 kernel FLOPs 的偏差需用 profiler/计数器校准。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [GPU and kernel execution](../kernel-gpu/gemm-gemv.md)
- [CUDA Graph](../graph-compile/cuda-graph.md)
- [Microbatch Overlap](../scheduling/microbatch-overlap.md)
- [Diagnosis Maps](diagnosis-maps.md)
- [End-to-end Metrics](end-to-end-metrics.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.observability.gpu-kernel`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/observability/gpu-kernel-metrics.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `observability` / `gpu`
- 旧结构化字段（历史）：`domain=observability`；`family=metrics`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/a0b782f9ccd02add3516f074de163c9847686066>
- <https://github.com/vllm-project/vllm/commit/b24eda7127a9c5c317f699db3f580135eec7322b>
- <https://github.com/vllm-project/vllm/commit/69520bc695ff8fa7fda66ef7c1a16761824ad354>
- <https://github.com/sgl-project/sglang/commit/010dc955be76cfb07693d2b988023f6b7d30130e>
- <https://github.com/sgl-project/sglang/commit/4a4dad1cf119ba48627419d0689afbf1378d260d>
- <https://github.com/sgl-project/sglang/commit/890a9605ce4f90766ba9005b03d9ff90d3c6e59b>
- <https://github.com/sgl-project/sglang/commit/5081c063c0105363ac01acf051fd94dd44ddd915>
- <https://github.com/sgl-project/sglang/commit/c32ee488863a3950e98750320b7ddfcb07b99783>
- <https://github.com/sgl-project/sglang/commit/b0a511560cbd2f020387fad95ea97a82a21416cd>
- <https://github.com/sgl-project/sglang/commit/e86fb427361b2a1269c0e21248a1cc0a6b62d2cc>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `gpu-kernel-metrics` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-mfu-constants`：SGLang `python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L532-L594`（estimated per-token linear/attention FLOPs, KV/weight read bytes; ignores KV-quant bytes）。
- `sg-mfu-tflops`：SGLang `python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L776-L804`（MFU metrics are estimates vs wall-clock/log gap or device timer）。
- `sg-forward-occupancy`：SGLang `python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L183-L211`（forward occupancy is time ratio, not FLOP utilization）。
- `vllm-pin-audit`：`sources/evidence/serving/pin_catalog.md:L166-L179`（pin keyword audit: no Prometheus/MFU implementation in vLLM-metax plugin）。
