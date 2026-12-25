---
type: Concept
title: 权重量化（Weight Quantization）
description: decode 每步重读权重，权重量化按位宽压缩字节矩阵；scale/zero 元数据、激活量化与 batch 大小决定实际收益。
tags:
- task.optimization
- task.validation
- topic.quantization
- topic.memory
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_weight-quantization
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] weight-quantization
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### weight-quantization
- key: sg-w8a8-int8-config
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/w8a8_int8.py#L67-L99
  locator: python/sglang/srt/layers/quantization/w8a8_int8.py:L67-L99
- key: sg-gptq
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/gptq/gptq.py#L50-L87
  locator: python/sglang/srt/layers/quantization/gptq/gptq.py:L50-L87
- key: vllm-gptq-config
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/auto_gptq.py#L17-L46
  locator: vllm_metax/registry/quant_config/auto_gptq.py:L17-L46
- key: vllm-mp-kernel
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/linear_kernels/mp.py#L121-L168
  locator: vllm_metax/registry/linear_kernels/mp.py:L121-L168
- key: mc-awq
  role: implementation
  snapshot: serving-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/awq_kernel.cu#L123-L208
  locator: op/sglang/csrc/gemm/awq_kernel.cu:L123-L208
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/quantization/weight-quantization.md
  locator: knowledge/generic/mechanisms/quantization/weight-quantization.md
aliases:
- mechanism.quantization.weight
- INT4 Weight-only
- INT8 Weight-only
- AWQ
- GPTQ
- FP8 Weight
- FP4 Weight
- 权重量化
- W4/W8 权重
- Weight Quantization
- 权重量化（Weight Quantization）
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
  locator: derive_checks.py:check_weight-quantization
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_weight-quantization
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-w8a8-int8-config
  - sg-gptq
  locator: python/sglang/srt/layers/quantization/w8a8_int8.py:L67-L99; python/sglang/srt/layers/quantization/gptq/gptq.py:L50-L87
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-gptq-config
  - vllm-mp-kernel
  - pin-audit
  locator: vllm_metax/registry/quant_config/auto_gptq.py:L17-L46; vllm_metax/registry/linear_kernels/mp.py:L121-L168
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
- id: mcoplib-pin
  kind: code
  section: 跨框架内核与硬件证据
  scope:
    platforms: unknown
  evidence:
  - mc-awq
  locator: op/sglang/csrc/gemm/awq_kernel.cu:L123-L208
  note: mcoplib 固定 pin 的内核/辅证事实；不声明未测形状/硬件上的正确性或性能。
gaps: []
---
## 第一性原理与推导

batch 较小时 decode 每步读取整个权重矩阵，步时下限近似 `weight_bytes / bandwidth`（再叠加 KV/激活读取与 dequant 开销）。权重位宽 `w` 时 `weight_bytes ≈ P·w/8`，另加每组 scale/zero 元数据。

- 推导算例（与 `derive_checks.py` 一致）：7B 参数模型，BF16 权重 `7e9×2 = 14.0 GB`；W4（4 bit）权重 `3.5 GB`，group=128、每 group 一个 FP16 scale 时 scale 约 `7e9/128×2 = 109.4 MB`，合计 `3.609 GB`，scale 开销占权重 `3.12%`。若假设 1 TB/s 带宽（仅假设），单请求 batch=1 仅读权重的下限从 `14.0 ms` 降到约 `3.61 ms`（未计 KV/激活/dequant/反量化与 kernel 效率）。
- 当 batch 增大，同一权重读取可服务更多 token，读取被摊薄；瓶颈可能转向计算、KV 读取或激活量化开销，权重量化的相对收益下降。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `W8A8Int8Config` 同时定义权重与激活量化配置（激活可动态 per-token），区别于仅权重量化 （SGLang pin，`python/sglang/srt/layers/quantization/w8a8_int8.py:L67-L99`）；GPTQ 在 SGLang 有独立配置/scheme 模块 （SGLang pin，`python/sglang/srt/layers/quantization/gptq/gptq.py:L50-L87`）。
- **假设 [已核对-源码]**：vLLM-metax `MacaAutoGPTQConfig.get_quant_method` 对线性层用 `AutoGPTQLinearMethod`，对 MoE 层回退到 `MoeWNA16`；AWQ 类似（MoE 可回退 WNA16）。说明不同层类型的量化内核选择可以不同 （vLLM-metax pin，`vllm_metax/registry/quant_config/auto_gptq.py:L17-L46`）。
- **假设 [已核对-源码]**：`MacaExllamaLinearKernel` 处理 mixed-precision 线性路径，注释要求 zero points（AWQ/GPTQ 权重重排需要 scale/zero）并做 dtype/repack 处理 （vLLM-metax pin，`vllm_metax/registry/linear_kernels/mp.py:L121-L168`）。
- **反例（batch 大时收益衰减）**：大 batch/prefill 阶段权重读取被多 token 摊薄，计算或 KV 成为瓶颈；只量化权重而激活仍 BF16 时，若内核需要先反量化权重，可能仍有额外转换成本。
- **反例（group size 与布局）**：group 越小精度/离群值隔离越好，但 scale 元数据越多；AWQ/GPTQ 可能要求特定 group size、pack order、zero-point 布局，内核不支持则报错或回退。
- **反例（精度代价）**：低比特权重舍入误差会跨层累积；本卡不证明 W4/W8 无损。
- **未验证边界**：14GB→3.61GB 与时间下限是算术示例，未计 MetaX 实际带宽、反量化/激活量化成本、KV/激活读取与 kernel 效率。

## 机制与数据流

1. 加载/预处理：按 checkpoint 格式解包权重（GPTQ/AWQ/compressed-tensors/等）并重排到 kernel 期望布局；可预计算 scale/zero 或打包。
2. 前向：读取量化权重与 scale；若 kernel 直接支持 packed 运算则原地反量化/乘加，否则先反量化到高精度临时张量。
3. 输出累加到模型 dtype；MoE/attention 的权重可能走各自量化方法（如 MoE 用 WNA16/INT8/FP8 等）。
4. 权重常驻 HBM；权重量化直接减少权重占用与读取流量，也可能释放 HBM 给 KV（需按规划核对）。

## SGLang 实现证据（pin dab23465）

- `W8A8Int8Config` 定义权重/激活量化配置及动态 per-token 激活设定 （SGLang pin，`python/sglang/srt/layers/quantization/w8a8_int8.py:L67-L99`）；GPTQ 有独立 config/scheme 实现 （SGLang pin，`python/sglang/srt/layers/quantization/gptq/gptq.py:L50-L87`）。
- 不同量化方法在 SGLang 中经 `QUANTIZATION_CHOICES`/registry 选择（见 quant-runtime-compatibility 卡）；KV/激活量化是独立维度。
- 以上为 pin 源码；未运行权重仅量化基准。

## vLLM-metax 实现证据（pin 2b99eff7）

- `MacaAutoGPTQConfig` 在线性层使用 `AutoGPTQLinearMethod`，MoE 层可回退 `MoeWNA16Config`；AWQ 也有相应配置与线性/kernel 适配 （vLLM-metax pin，`vllm_metax/registry/quant_config/auto_gptq.py:L17-L46`）。
- `MacaExllamaLinearKernel` 的 mixed-precision 路径校验/重排 scale 与 zero points（注释注明需要 zero points） （vLLM-metax pin，`vllm_metax/registry/linear_kernels/mp.py:L121-L168`）。
- 上游 vLLM 权重量化加载/内核调度核心不在本 pin；不声明上游实现。

## 跨框架内核与硬件证据

- mcoplib `awq_kernel.cu` 包含 `dequantize_s4_to_fp16x2` 与 `awq_dequantize` 等 4bit 权重反量化/打包实现，说明低比特权重在算子层需要特定解包顺序与 scale/zero 组合 （mcoplib pin，`op/sglang/csrc/gemm/awq_kernel.cu:L123-L208`）。
- 不据此推断任何 MetaX 卡上 W4 GEMM 的吞吐或精度。

## 配置与对照

- 方案差异：W4/W8 权重量化（group/zero-point）、W8A8/FP8 激活量化、KV cache 量化是不同配置层；checkpoint 格式与 kernel 支持必须匹配。
- 对应框架入口：SGLang `--quantization` 选择方法、模型 checkpoint 的 quant config；vLLM-metax 平台 `supported_quantization`/quant_config 注册与 `verify_quantization` 能力检查（见 quant-runtime-compatibility 卡）。
- 评估：测不同 batch/上下文长度的 TTFT/TPOT 与显存、任务精度；关注是否实际走 packed kernel 与 MoE 回退路径。

## 诊断与限制

- 症状：W4 模型显存下降但吞吐无提升 → 检查是否先反量化、batch 是否已使计算/KV 主导、scale 布局/kernel 是否命中。
- 症状：加载报错或精度异常 → 核对 checkpoint quantization_config、group size、zero-point/pack 格式与 kernel 要求。
- 限制：不声明 W4/W8 在 MetaX 上的性能或精度；不将 batch=1 带宽下限外推到服务吞吐。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [Weight Loading](../weight-memory/weight-loading.md)
- [Quantized Compute](quantized-compute.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.quantization.weight`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/quantization/weight-quantization.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `quantization` / `weight`
- 旧结构化字段（历史）：`domain=quantization`；`family=weight-quant`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/32eb0da808ea162a2d6758ff0bd9bdd0934b5fd5>
- <https://github.com/vllm-project/vllm/commit/fa2a33b893d8ede4234911f912738ade601738ac>
- <https://github.com/vllm-project/vllm/commit/8d4f54966cdb8f1d0768fbe5319e400047877a3d>
- <https://github.com/vllm-project/vllm/commit/889da130e747b1382268ed428352f2e73e51a30b>
- <https://github.com/vllm-project/vllm/commit/ff9b7d3ae3abb3f71cffba5e2bc1ff5d2c4f33c5>
- <https://github.com/sgl-project/sglang/commit/577dbc4ab9761ba1f0548e97fa83ca4b70eb134b>
- <https://github.com/sgl-project/sglang/commit/e33bbbb467e45680f44869801ff2d087e6e354fa>
- <https://github.com/sgl-project/sglang/commit/1a6e97577acb017fa9c25daf8a533969e941aa09>
- <https://github.com/sgl-project/sglang/commit/5c165be56fb75343179962ea340c565e724cd58f>
- <https://github.com/sgl-project/sglang/commit/874fc07d9bbbb714a71e5d4cbe5e005a885168ef>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `weight-quantization` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-w8a8-int8-config`：SGLang `python/sglang/srt/layers/quantization/w8a8_int8.py:L67-L99`（weight-only vs W8A8: weight quant config）。
- `sg-gptq`：SGLang `python/sglang/srt/layers/quantization/gptq/gptq.py:L50-L87`（GPTQ config/schemes in SGLang）。
- `vllm-gptq-config`：vLLM-metax `vllm_metax/registry/quant_config/auto_gptq.py:L17-L46`（MACA AutoGPTQ config delegates linear to AutoGPTQLinearMethod and MoE to WNA16）。
- `vllm-mp-kernel`：vLLM-metax `vllm_metax/registry/linear_kernels/mp.py:L121-L168`（AWQ/GPTQ mixed-precision linear kernel with scale/zero-point repack）。
- `mc-awq`：mcoplib `op/sglang/csrc/gemm/awq_kernel.cu:L123-L208`（AWQ dequantize weights kernel and entry）。
