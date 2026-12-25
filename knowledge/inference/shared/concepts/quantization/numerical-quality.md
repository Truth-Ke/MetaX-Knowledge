---
type: Concept
title: 数值质量（Numerical Quality）
description: 量化改变的是误差来源与尺度：权重舍入、激活 scale 粒度/钳制、累加精度与批次不变性；需区分“误差小”与“模型质量可接受”。
tags:
- task.validation
- task.debugging
- topic.quantization
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_numerical-quality
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] numerical-quality
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### numerical-quality
- key: mc-group-quant
  role: implementation
  snapshot: serving-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/per_token_group_quant_8bit.cu#L78-L114
  locator: op/sglang/csrc/gemm/per_token_group_quant_8bit.cu:L78-L114
- key: vllm-fp8-block-scales
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/linear_kernels/fp8.py#L40-L74
  locator: vllm_metax/registry/linear_kernels/fp8.py:L40-L74
- key: sg-fp8-config
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/fp8.py#L255-L312
  locator: python/sglang/srt/layers/quantization/fp8.py:L255-L312
- key: sg-fp8-linear
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/fp8.py#L482-L496
  locator: python/sglang/srt/layers/quantization/fp8.py:L482-L496
- key: sg-per-token-quant
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/fp8_utils.py#L2374-L2396
  locator: python/sglang/srt/layers/quantization/fp8_utils.py:L2374-L2396
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/quantization/numerical-quality.md
  locator: knowledge/generic/mechanisms/quantization/numerical-quality.md
aliases:
- mechanism.quantization.numerical
- Quantization Accuracy
- Scale Granularity
- Accumulation Precision
- Batch Invariance
- 数值质量
- 量化数值质量
- 数值误差
- Numerical Quality
- 数值质量（Numerical Quality）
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
  locator: derive_checks.py:check_numerical-quality
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_numerical-quality
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-fp8-config
  - sg-fp8-linear
  - sg-per-token-quant
  locator: python/sglang/srt/layers/quantization/fp8.py:L255-L312; python/sglang/srt/layers/quantization/fp8.py:L482-L496; python/sglang/srt/layers/quantization/fp8_utils.py:L2374-L2396
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-fp8-block-scales
  - pin-audit
  locator: vllm_metax/registry/linear_kernels/fp8.py:L40-L74
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
- id: mcoplib-pin
  kind: code
  section: 跨框架内核与硬件证据
  scope:
    platforms: unknown
  evidence:
  - mc-group-quant
  locator: op/sglang/csrc/gemm/per_token_group_quant_8bit.cu:L78-L114
  note: mcoplib 固定 pin 的内核/辅证事实；不声明未测形状/硬件上的正确性或性能。
gaps: []
---
## 第一性原理与推导

量化输出 `x̂ = Q_s(x)` 的误差由多个环节叠加：权重舍入/scale、激活缩放粒度、钳制/饱和、以及 GEMM 的累加顺序与精度。一个反直觉但可精确证明的点是**批次不变性**：若激活采用 per-tensor 动态 scale，单个 token 的量化结果会随同批其他 token 的 absmax 改变。

- 推导算例（与 `derive_checks.py` 一致）：INT8 对称 `qmax=127`，被观察 token 的值 `x=0.25`。批次 A 全局 absmax=1 → `scale=1/127`，反量化 `round(0.25·127)/127 = 0.251969`；批次 B 含离群值使 absmax=10 → `scale=10/127`，反量化 `round(0.25·127/10)·10/127 = 3×10/127 = 0.236220`。同一 token 在两批的差 `0.015748`（约 6.3% 相对）。若改为 per-token（该 token absmax=0.5），反量化 `0.251969` 且不随其他请求变化。
- 一般误差上界（未钳制）：均匀对称量化 `|x - x̂| ≤ Δ/2`，其中 `Δ = scale`；但 FP8 为非均匀浮点格式，且钳制/饱和会破坏该界。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：mcoplib `per_token_group_quant_8bit` 在 group 维度求 `local_absmax`，按 `y_s = local_absmax / max_8bit` 量化；可选 `SCALE_UE8M0` 分支把 scale 取 2 的幂（`exp2f(ceil(log2(...)))`）并编码为 UE8M0 式字节 （mcoplib pin，`op/sglang/csrc/gemm/per_token_group_quant_8bit.cu:L78-L114`）。
- **假设 [已核对-源码]**：vLLM-metax 的 MCTlass block-FP8 kernel 说明 block-32/128 的 scale 处理：block-32 需要 FP32 scale 并把 UE8M0/uint8 scale 上转为 FP32；要求 `As/Bs` 为 FP32，且校验 group scale shape （vLLM-metax pin，`vllm_metax/registry/linear_kernels/fp8.py:L40-L74`）。
- **假设 [已核对-源码]**：SGLang `Fp8Config` 支持 per-channel/per-tensor 权重与 per-token/per-tensor 激活等方案，并限定 block-wise checkpoint/动态激活等组合；具体 `Fp8LinearMethod` 注释列出方案 （SGLang pin，`python/sglang/srt/layers/quantization/fp8.py:L255-L312`） （SGLang pin，`python/sglang/srt/layers/quantization/fp8.py:L482-L496`）。
- **反例（误差小≠任务达标）**：当任务对某些 token/层敏感、或误差在多层/长序列中累积时，单层小最大误差仍可能造成显著分布偏移；必须用任务指标/评测验证，不能用“max error 小”替代。
- **反例（批次不变性破坏复现性）**：per-tensor 动态激活 scale 使相同请求在不同批组成下得到不同 logits/采样结果；对固定 seed 复现、A/B 测试与逐请求回归测试是实际障碍。
- **未验证边界**：本卡不提供任何模型 perplexity/精度数字；不同 GPU/内核的累加顺序、归约树与舍入也会影响结果。

## 机制与数据流

1. 权重加载/预处理：按 checkpoint 方案量化或重排（scale/zero/block layout），必要时上转/重打包 scale 以匹配内核。
2. 每步前向：激活按粒度计算 scale（可能带归约）、量化、与权重 scale 一起做 scaled GEMM；累加通常 FP32。
3. 反量化/输出：epilogue 应用 scale/偏置，写回模型 dtype；MoE/attention 可能在不同边界重复量化/反量化。
4. 误差与复现性观测：对比精度测试、逐层误差、批次不变性实验、固定 seed 回归。

## SGLang 实现证据（pin dab23465）

- `Fp8Config` 定义 FP8 检查点/动态激活/block 约束，`Fp8LinearMethod` 文档列出 per-channel/per-tensor 权重与 per-token/per-tensor 激活方案 （SGLang pin，`python/sglang/srt/layers/quantization/fp8.py:L255-L312`） （SGLang pin，`python/sglang/srt/layers/quantization/fp8.py:L482-L496`）。
- SGLang 激活量化辅助函数（如 `sglang_per_token_quant_fp8` 调用）与具体后端 kernel 绑定 （SGLang pin，`python/sglang/srt/layers/quantization/fp8_utils.py:L2374-L2396`）。
- 以上为 pin 源码；未做精度评测。

## vLLM-metax 实现证据（pin 2b99eff7）

- `registry/linear_kernels/fp8.py` 的块缩放 FP8 实现要求 FP32 block scale，处理 e8m0/uint8 scale 上转与 expected scale shape 校验 （vLLM-metax pin，`vllm_metax/registry/linear_kernels/fp8.py:L40-L74`）。
- 插件量化配置/内核只覆盖固定方案；其他格式/后端可能走不同或回退路径（见 quant-runtime-compatibility 卡）。
- 上游 vLLM 数值实现不在本 pin；不声明上游行为。

## 跨框架内核与硬件证据

- mcoplib per-token-group 8bit kernel 展示 per-group absmax 与可选 UE8M0 二次幂 scale 编码；这是 scale 粒度/表示影响误差与兼容性的具体实现例子 （mcoplib pin，`op/sglang/csrc/gemm/per_token_group_quant_8bit.cu:L78-L114`）。
- 它不提供 MetaX 上的模型精度结论；不同 group size 与 dtype 的误差/性能需实测。

## 配置与对照

- 精度相关维度：权重粒度（per-tensor/per-channel/group）、激活粒度（per-tensor/per-token/per-group）、scale dtype（FP32/UE8M0/FP16）、KV dtype、累加 dtype、是否用 block-scaled kernel（block 32 vs 128）。
- 复现性相关：动态 scale 是否依赖 batch；per-token/per-group 通常是逐 token/块独立（更接近批次不变），per-tensor 动态则不是。
- 上线前应同时跑：任务评测、固定 seed 回归、不同 batch 组成的一致性检查、极端输入/离群值测试。

## 诊断与限制

- 症状：同请求换 batch 后输出变化 → 检查是否有 per-tensor 动态激活 scale、跨请求归约或非确定性 kernel；用批次不变性实验定位。
- 症状：量化后某些层/样本异常 → 检查离群值、钳制/饱和、scale 粒度与 block 布局；对照 FP32 参考逐层误差。
- 限制：本卡不含精度基准；不声明某方案在 MetaX 上无损或误差阈值；不把 toy 例子外推到真实模型。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其余以库内现状为准）：
- [Weight Quantization](weight-quantization.md)
- [Activation Quantization](activation-quantization.md)
- [Quantized Compute](quantized-compute.md)
- [Kernel Fusion](../kernel-gpu/kernel-fusion.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.quantization.numerical`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/quantization/numerical-quality.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `quantization` / `numerical`
- 旧结构化字段（历史）：`domain=quantization`；`family=numerical-quality`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/b2f78cbad4e86c484a0fcc518c9e8e3cded0e2cd>
- <https://github.com/vllm-project/vllm/commit/57371c4e283c65b348303829b7f515ea74a94fb2>
- <https://github.com/vllm-project/vllm/commit/9f2aee118e02c30405611c41f60f5318ee51d158>
- <https://github.com/vllm-project/vllm/commit/9f20ef655b9c638768cbbc2a63e5f4d321ae64fc>
- <https://github.com/sgl-project/sglang/commit/c2e95cec0db0f9ee067357f30341c2df62f745ca>
- <https://github.com/sgl-project/sglang/commit/a187006c248259154c9707fa341ec260a9ca6d79>
- <https://github.com/vllm-project/vllm/commit/e0317b28ce3ba4c9bd2ff69d885e3f34688a6d71>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `numerical-quality` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `mc-group-quant`：mcoplib `op/sglang/csrc/gemm/per_token_group_quant_8bit.cu:L78-L114`（per-token-group absmax scale, optional UE8M0 power-of-two scale rounding）。
- `vllm-fp8-block-scales`：vLLM-metax `vllm_metax/registry/linear_kernels/fp8.py:L40-L74`（block-32/128 scale expectations, e8m0 upcast, FP32 scales required）。
- `sg-fp8-config`：SGLang `python/sglang/srt/layers/quantization/fp8.py:L255-L312`（FP8 schemes: per-channel/per-tensor weights + per-token/per-tensor activations; block size constraints）。
- `sg-fp8-linear`：SGLang `python/sglang/srt/layers/quantization/fp8.py:L482-L496`（FP8 linear method supports per-channel/per-tensor weights and per-token/per-tensor activations）。
- `sg-per-token-quant`：SGLang `python/sglang/srt/layers/quantization/fp8_utils.py:L2374-L2396`（SGLang activation quant helper dispatch）。

## 验证与排查入口（互链）

本卡只覆盖数值质量的误差来源、适用边界与反例；“单层误差小”到“任务质量可接受”的工程验证与排查入口由以下独立卡片维护：

- 正确性验证阶梯（API 冒烟、参考问答采集、固定 6 题语义判分、CEval、固定问答 sanity；区分执行 `status` 与精度 `conclusion`）：[accuracy-verification-ladder](../../guides/accuracy-verification-ladder.md)
- 精度回归排查流程、problem dump 与 msprobe compare 工具契约（含 verdict 与证据归一化边界）：[precision-regression-msprobe-triage](../../guides/precision-regression-msprobe-triage.md)、[msprobe-dump-compare-contract](../../guides/msprobe-dump-compare-contract.md)
- ONNX 工件 ABI 检查与输出比较阈值（其中记录通过规则以及 `cosine_distance` 与 `cos_sim` 的量纲区别）：[onnx-output-compare-abi-contract](../../guides/onnx-output-compare-abi-contract.md)
- 量化/转换失败分诊与 FP8→BF16 反量化：[quantize-failure-triage](../../guides/quantize-failure-triage.md)、[fp8-bf16-conversion-deepseek](../../guides/fp8-bf16-conversion-deepseek.md)
