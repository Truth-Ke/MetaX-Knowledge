---
type: Concept
title: Roofline 与算术强度（Roofline and Arithmetic Intensity）
description: 用 FLOPs/字节的算术强度对照硬件峰值算力与带宽的脊点，判断算子/阶段受计算还是访存限制；真实结论依赖经核验的硬件参数与完整流量计数。
tags:
- task.validation
- task.lookup
- topic.performance
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_roofline-and-arithmetic-intensity
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] roofline-and-arithmetic-intensity
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### roofline-and-arithmetic-intensity
- key: sg-mfu-constants
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/metrics_reporter.py#L532-L592
  locator: python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L532-L592
- key: sg-mfu-todo
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/metrics_reporter.py#L550-L558
  locator: python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L550-L558
- key: kw-hw-memory
  role: reference
  snapshot: serving-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/data/hardware-profiles.yaml#L81-L99
  locator: data/hardware-profiles.yaml:L81-L99
- key: kw-hw-bandwidth
  role: reference
  snapshot: serving-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/data/hardware-profiles.yaml#L116-L133
  locator: data/hardware-profiles.yaml:L116-L133
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/concepts/roofline-and-arithmetic-intensity.md
  locator: knowledge/generic/concepts/roofline-and-arithmetic-intensity.md
aliases:
- mechanism.fundamentals.roofline
- roofline model
- compute-bound vs memory-bound
- arithmetic intensity
- ridge point
- Roofline 模型
- 算术强度
- Roofline and Arithmetic Intensity
- Roofline 与算术强度（Roofline and Arithmetic Intensity）
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: principle
  kind: doc
  section: 第一性原理与推导
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_roofline-and-arithmetic-intensity
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_roofline-and-arithmetic-intensity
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
  - sg-mfu-todo
  locator: python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L532-L592; python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L550-L558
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
  locator: pin_catalog.md:### roofline-and-arithmetic-intensity
  note: 在 vLLM-metax pin 未找到对应插件实现；该 pin 仅含插件，不存在上游 core 对照断言。
- id: kernelwiki-pin
  kind: doc
  section: 跨框架内核与硬件证据
  scope:
    platforms:
    - c500
  evidence:
  - kw-hw-memory
  - kw-hw-bandwidth
  locator: data/hardware-profiles.yaml:L81-L99; data/hardware-profiles.yaml:L116-L133
  note: KernelWiki 固定 pin 的硬件档案条目；保留源文件自身的 verified/pending 证据等级，不作性能外推。
gaps: []
---
## 第一性原理与推导

Roofline 模型：`time = max(FLOPs / peak_FLOPs, bytes / bandwidth)`；算术强度 `AI = FLOPs / bytes`；脊点 `ridge = peak_FLOPs / bandwidth`（单位 FLOP/B）。`AI < ridge` 受带宽限制，`AI > ridge` 受算力限制。

- 推导算例（与 `derive_checks.py` 一致）：稠密 GEMM `M=1, N=K=4096, bf16`（2 B），FLOPs `2·M·N·K = 33,554,432`；字节主要为权重 `N·K·2=33,554,432` 加激活/输出各 `M·K·2/M·N·2=8192`，总字节约 33,570,816 B，AI≈`0.9995 FLOP/B`，几乎每条权重只用一次，典型 memory-bound。把 `M` 增到 512：FLOPs `17,179,869,184`，字节≈权重 33.55 MB + 激活 `512·4096·2×2 ≈ 8.39 MB`，AI≈`409.6 FLOP/B`，转为 compute-bound（相对假设脊点 200 FLOP/B）。
- 假设脊点 200 FLOP/B 对应假设 peak=200 TFLOP/s、带宽=1 TB/s；这只是演示，不是任何卡型参数。

## 适用条件、反例与假设核验

- **假设 [已引用-KernelWiki 分级]**：`data/hardware-profiles.yaml` 将 C500 `memory_capacity` 列为 runtime-query/verified，而 `hbm_bandwidth_read_measured` 标明 microbenchmark 且 `verification: pending`（另有 derived/copy 项 pending/conflict 注释）。因此可引用容量查询，但不能把 pending 带宽当作已验证峰值去算“真实 ridge” （KernelWiki pin，`data/hardware-profiles.yaml:L81-L99`） （KernelWiki pin，`data/hardware-profiles.yaml:L116-L133`）。
- **反例（流量计数不完整）**：只数权重会漏掉 KV 读取、激活读写、attention score/临时张量和输出；对 decode/attention，KV 字节可能超过权重字节，AI 会被高估。
- **反例（融合/缓存改变 bytes）**：kernel fusion 减少中间张量写回可提高有效 AI；L2/缓存命中、量化和压缩改变实际流量；“理论 bytes”与硬件实际 DRAM bytes 可能不同。
- **假设 [已核对-源码]**：SGLang MFU 估计器按模型结构估算 linear/attention FLOPs 与 KV/权重读写字节，并注明暂未计入 KV cache 量化字节 （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L532-L592`） （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L550-L558`）；这正是一个“字节模型不完整”的实例，读数时不能当作完整 roofline 输入。
- **未验证边界**：没有本批 MetaX 峰值算力与带宽的完整观测；不计算或宣称特定卡型上的 ridge 点与性能上限。

## 机制与数据流

1. 选一个算子/阶段（GEMM/GEMV/attention/collective），列出其 FLOPs 与必须经过的内存层级字节（权重、激活、KV、输出）。
2. 从平台证据获取 peak_FLOPs 与有效 bandwidth（注意 dtypes、稀疏/量化、clock、微基准与理论值差异）。
3. 计算 AI 与脊点位置；为算子/阶段选择优化方向：memory-bound 优先减字节（量化、融合、复用/KV 压缩），compute-bound 优先提高算力利用（shape/并行/kernel）。
4. 用 profiler/实测验证方向；模型级 MFU 估计需注明估算公式与遗漏项。

## SGLang 实现证据（pin dab23465）

- `_init_estimated_perf_constants` 给出 MFU 估计中的 linear/attention FLOPs 系数与 KV/权重读字节系数；`metrics_reporter` 用它们估算每步 FLOPs/读写字节 （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L532-L592`）。
- 源码注释明确 `_kv_cache_bytes_per_token` 以当前 dtype 估算、尚未加入 KV 量化字节差异 （SGLang pin，`python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L550-L558`）；因此量化 KV 场景的“估算 AI”会偏离真实流量。
- 这些是估计器实现，不是 roofline 实测；未在 MetaX 上校准。

## vLLM-metax 实现证据（pin 2b99eff7）

- `pin_catalog.md` 审计：插件源码没有 roofline/MFU 计算实现（`mfu|prometheus` 无命中相关计算）；插件主要是模型/算子适配、量化和通信路径。
- 上游 vLLM 的性能模型/指标不在本 pin；不声明上游 roofline 实现。

## 跨框架内核与硬件证据

- KernelWiki hardware profile 的 `c500-memory-capacity` 为 runtime-query/verified，可用于容量类预算（见 gpu-memory-planning 卡） （KernelWiki pin，`data/hardware-profiles.yaml:L81-L99`）；其 HBM 带宽 read/copy/derived 条目带 pending/说明，不能作为已验证带宽峰值 （KernelWiki pin，`data/hardware-profiles.yaml:L116-L133`）。
- 该文件自身区分 runtime-query、microbenchmark、source-report 与 verification 状态；引用时应保留这些分级，而不是只抄数值。

## 配置与对照

- Roofline 本身不是运行时开关，而是分析框架；需要平台 profile（peak FLOPs/BW）与 workload 参数（shape、dtype、batch、KV 长度、量化）。
- 对照：GEMM M=1（decode GEMV）常 memory-bound；大 M GEMM/prefill 可 compute-bound；attention 随序列增长 KV 读取/score 算力变化；collective 受网络带宽/延迟。
- 优化映射：memory-bound → 权重量化/激活量化、算子融合、KV 量化/压缩、增加 M（batch/投机）；compute-bound → 提升 kernel 效率、并行、使用匹配 dtype 的算力。

## 诊断与限制

- 症状：改 dtype/quantization/batch 后吞吐方向与 FLOPs 直觉不符 → 重新计算字节与 AI，检查 KV/激活/临时张量流量与硬件实际带宽。
- 限制：本卡算例使用假设峰值/带宽；不把 KernelWiki pending 带宽或任何未测参数用于性能承诺；不发明 MetaX 卡型峰值或支持结论。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [prefill-vs-decode](prefill-vs-decode.md)
- [memory-hierarchy](memory-hierarchy.md)
- [gemm-gemv](kernel-gpu/gemm-gemv.md)
- [kernel-fusion](kernel-gpu/kernel-fusion.md)
- [weight-quantization](quantization/weight-quantization.md)
- [latency-throughput-goodput](latency-throughput-goodput.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.fundamentals.roofline`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/concepts/roofline-and-arithmetic-intensity.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `fundamentals` / `roofline`
- 旧结构化字段（历史）：`domain=fundamentals`；`family=cost-model`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/2b7fcbf52782f8729fd6ce6c9ab803617d72897b>
- <https://github.com/vllm-project/vllm/commit/19069bcbd5be607a9c502e007951d8325d6a340e>
- <https://github.com/vllm-project/vllm/commit/559d6710bf45e6fb3d48429855702b6ff24bdfe0>
- <https://github.com/vllm-project/vllm/commit/269fca48a1463ccb13c61739b1fbbb25a180327e>
- <https://github.com/vllm-project/vllm/commit/136d750f5f421ca5be2e24b0a913e813d99bb831>
- <https://github.com/sgl-project/sglang/commit/58484246d26523eaf1a7f16ab524deee288d2120>
- <https://github.com/sgl-project/sglang/commit/ed037608a6843bd4b269ca0652540dbbc78c26a0>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `roofline-and-arithmetic-intensity` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-mfu-constants`：SGLang `python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L532-L592`（estimator combines linear FLOPs, attention dot FLOPs and KV/weight bytes）。
- `sg-mfu-todo`：SGLang `python/sglang/srt/managers/scheduler_components/metrics_reporter.py:L550-L558`（estimator explicitly does not account for quantized KV bytes yet）。
- `kw-hw-memory`：KernelWiki `data/hardware-profiles.yaml:L81-L99`（C500 memory capacity runtime-query claim; verified）。
- `kw-hw-bandwidth`：KernelWiki `data/hardware-profiles.yaml:L116-L133`（C500 HBM read bandwidth microbenchmark claim explicitly verification: pending）。
