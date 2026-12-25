---
type: Concept
title: 量化运行时兼容性（Quantization Runtime Compatibility）
description: 量化可用性是“检查点格式 × 缩放布局 × 内核/后端 × 设备能力 × KV/图捕获/适配器”的合取，注册支持不等于硬件支持。
tags:
- task.integration
- task.debugging
- topic.quantization
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_quant-runtime-compatibility
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] quant-runtime-compatibility
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### quant-runtime-compatibility
- key: vllm-supported-quant
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L152-L176
  locator: vllm_metax/platform.py:L152-L176
- key: vllm-verify-quant
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L601-L619
  locator: vllm_metax/platform.py:L601-L619
- key: vllm-quant-init
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/quant_config/__init__.py#L3-L15
  locator: vllm_metax/registry/quant_config/__init__.py:L3-L15
- key: sg-quant-choices
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/choices.py#L30-L64
  locator: python/sglang/srt/arg_groups/choices.py:L30-L64
- key: sg-quant-dispatch
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/__init__.py#L173-L199
  locator: python/sglang/srt/layers/quantization/__init__.py:L173-L199
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/quantization/quant-runtime-compatibility.md
  locator: knowledge/generic/mechanisms/quantization/quant-runtime-compatibility.md
aliases:
- mechanism.quantization.compatibility
- Kernel Backend Support
- Quantization Fallback
- Graph Compatibility
- 量化兼容性
- 量化后端支持
- Quantization Runtime Compatibility
- 量化运行时兼容性（Quantization Runtime Compatibility）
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
  locator: derive_checks.py:check_quant-runtime-compatibility
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_quant-runtime-compatibility
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-quant-choices
  - sg-quant-dispatch
  locator: python/sglang/srt/arg_groups/choices.py:L30-L64; python/sglang/srt/layers/quantization/__init__.py:L173-L199
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-supported-quant
  - vllm-verify-quant
  - vllm-quant-init
  - pin-audit
  locator: vllm_metax/platform.py:L152-L176; vllm_metax/platform.py:L601-L619; vllm_metax/registry/quant_config/__init__.py:L3-L15
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

量化 recipe 不是单一开关，而是一组必须同时满足的维度：`compatible = format_ok ∧ kernel_ok ∧ capability_ok ∧ layout_ok ∧ kv_dtype_ok ∧ graph/adapter_ok ...`。任一为假就应明确报错或走已声明的 fallback，而不是静默产出错误数值。

- 推导算例（与 `derive_checks.py` 一致）：把 5 个维度取简单布尔组合（4 种格式 × 2 内核 × 2 能力 × 2 图模式 × 3 种 KV dtype = 96 种组合）。示例配置 `fp8_block + kernel available + arch unsupported + graph ok + kv bf16` 因能力不满足而 `compatible=false`。组合数只是说明“多维合取”，不是任何框架实际支持表。
- 重要原则：**注册表支持列表（platform supported_quantization）与设备能力检查是两层**。vLLM-metax 源码注释明确“注册与执行设备无关，在 verify_quantization 中先拒绝不支持的硬件再构造模型” （vLLM-metax pin，`vllm_metax/platform.py:L152-L176`）。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：vLLM-metax `MacaPlatformBase.supported_quantization` 列出插件登记格式（auto_awq、awq、auto_gptq、gptq、compressed-tensors、mxfp4、fp8、moe_wna16 等）；`verify_quantization` 对 `fp8`/`deepseek_v4_fp8` 额外检查 `supports_fp8()`，不满足则报错 （vLLM-metax pin，`vllm_metax/platform.py:L152-L176`） （vLLM-metax pin，`vllm_metax/platform.py:L601-L619`）。
- **假设 [已核对-源码]**：插件量化配置模块按格式注册（auto_awq/compressed_tensors/auto_gptq/moe_wna16/fp8/mxfp4/...），不同格式可能走不同 linear/MoE 方法 （vLLM-metax pin，`vllm_metax/registry/quant_config/__init__.py:L3-L15`）。
- **假设 [已核对-源码]**：SGLang 维护 `QUANTIZATION_CHOICES`（awq、fp8、mxfp8、gptq、compressed-tensors、mxfp4 等）；`get_quantization_config` 先查注册表，并在 out-of-tree 平台调用平台覆盖，否则回退平台无关配置 （SGLang pin，`python/sglang/srt/arg_groups/choices.py:L30-L64`） （SGLang pin，`python/sglang/srt/layers/quantization/__init__.py:L173-L199`）。
- **反例（格式/kernel 约束）**：块缩放 FP8 要求特定 block size/scale dtype；quantized MoE 的 `moe_backend` 映射有限（未知后端名直接 `ValueError`）；量化 KV/indexer dtype 可能需要单独扩展（如插件单独 patch 支持 int8 indexer dtype）；不能把“支持 fp8”当成所有 fp8 变体/所有层都可运行。
- **反例（静默 fallback 误判）**：回退到非量化/非融合/eager 路径可能仍能跑，但性能与数值路径已不同；需要看实际选择的 backend/kernel 与日志，而不能只看“服务启动成功”。
- **未验证边界**：本卡不声明任何 MetaX 卡支持某量化格式；硬件能力与 kernel 正确性必须在目标设备实测。

## 机制与数据流

1. 解析命令行/模型配置中的 quantization method 与 checkpoint 的 `quantization_config`。
2. 检查 method 是否在注册表；out-of-tree 平台查询平台覆盖；再检查设备能力（如 FP8 支持）。
3. 模型构造时为每层选择 quant config/linear/MoE 方法；加载/重排权重与 scale layout。
4. 执行阶段按层/形状/图模式选择 kernel；不满足时可报错或走已声明 fallback；KV cache dtype 与 indexer dtype 独立校验。
5. 若使用 speculative draft 或适配器，各自量化配置/加载路径还需单独兼容。

## SGLang 实现证据（pin dab23465）

- `QUANTIZATION_CHOICES` 列出 CLI 可选量化方法（awq/fp8/mxfp8/gptq/compressed-tensors/mxfp4 等） （SGLang pin，`python/sglang/srt/arg_groups/choices.py:L30-L64`）。
- `get_quantization_config` 在注册表查找；若 `current_platform.is_out_of_tree()` 且平台提供配置则用平台配置，否则用内置映射 （SGLang pin，`python/sglang/srt/layers/quantization/__init__.py:L173-L199`）。
- 以上为 pin 源码；未在 MetaX 上验证任何 method。

## vLLM-metax 实现证据（pin 2b99eff7）

- `supported_quantization` 列表与 `verify_quantization` 能力检查分离（注册不依赖当前设备，构造前拒绝不支持硬件） （vLLM-metax pin，`vllm_metax/platform.py:L152-L176`） （vLLM-metax pin，`vllm_metax/platform.py:L601-L619`）。
- `registry/quant_config/__init__.py` 导入各格式配置模块（auto_awq、compressed_tensors、auto_gptq、moe_wna16、fp8、deepseek_fp8、mxfp4、minimax_m3 等） （vLLM-metax pin，`vllm_metax/registry/quant_config/__init__.py:L3-L15`）。
- 上游 vLLM 量化调度/通用配置解析不在本 pin；不声明上游支持矩阵。

## 配置与对照

- 检查清单：1) method 在平台注册表；2) 当前设备通过能力检查（如 FP8）；3) checkpoint 的 scale 布局/block size/量化 dtype 与 kernel 匹配；4) MoE backend 名在映射表内；5) KV/indexer dtype 被支持；6) 图捕获/投机 draft/适配器与量化路径兼容；7) 确认实际命中内核而非静默回退。
- SGLang 侧配置入口：`--quantization` 等（choices 见 （SGLang pin，`python/sglang/srt/arg_groups/choices.py:L30-L64`））；KV/attention 相关 dtype 还需各自参数与后端支持。
- vLLM-metax 侧：quant_config 注册目录与平台 `supported_quantization`/`verify_quantization` 是两个必须同时检查的层 （vLLM-metax pin，`vllm_metax/platform.py:L152-L176`） （vLLM-metax pin，`vllm_metax/registry/quant_config/__init__.py:L3-L15`）。

## 诊断与限制

- 症状：模型加载报量化方法无效 → 查注册表/CLI choices；症状：启动时报 FP8 不支持 → 查 `supports_fp8()` 能力检查，而不是修改注册表绕过。
- 症状：能跑但吞吐/精度异常 → 查实际选中的 kernel/backend、是否回退 eager/未量化路径、scale layout 与 KV dtype。
- 限制：不声明任何 MetaX 卡支持某量化格式；摆放矩阵需逐版本/逐卡由独立观测验证。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [Weight Quantization](weight-quantization.md)
- [Quantized Compute](quantized-compute.md)
- [Kernel Dispatch](../kernel-gpu/kernel-dispatch.md)
- [CUDA Graph](../graph-compile/cuda-graph.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.quantization.compatibility`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/quantization/quant-runtime-compatibility.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `quantization` / `compatibility`
- 旧结构化字段（历史）：`domain=quantization`；`family=quantized-compute`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/32eb0da808ea162a2d6758ff0bd9bdd0934b5fd5>
- <https://github.com/vllm-project/vllm/commit/1096717ae9e0b414ad625c1a12354dd1d949ffb1>
- <https://github.com/vllm-project/vllm/commit/9499c949be17a8a10ac4176a33843e82469d2ff5>
- <https://github.com/vllm-project/vllm/commit/8530a778f78dc7cd9a31e108ebc035c4b27ceb3c>
- <https://github.com/vllm-project/vllm/commit/9f2aee118e02c30405611c41f60f5318ee51d158>
- <https://github.com/sgl-project/sglang/commit/fbdec2855a6b47fd2139ba7c2105c46797ebc8cc>
- <https://github.com/sgl-project/sglang/commit/72078cd7f5169cb82e6b25ac38309c51e794214d>
- <https://github.com/sgl-project/sglang/commit/8642dbe41601fd6a9cf5ba7f5667b8fc648b9bfd>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `quant-runtime-compatibility` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `vllm-supported-quant`：vLLM-metax `vllm_metax/platform.py:L152-L176`（plugin supported quantization registry; hardware check deferred to verify_quantization）。
- `vllm-verify-quant`：vLLM-metax `vllm_metax/platform.py:L601-L619`（FP8/deepseek_v4_fp8 requires supports_fp8 capability）。
- `vllm-quant-init`：vLLM-metax `vllm_metax/registry/quant_config/__init__.py:L3-L15`（plugin quant-config registry modules）。
- `sg-quant-choices`：SGLang `python/sglang/srt/arg_groups/choices.py:L30-L64`（SGLang accepted --quantization choices）。
- `sg-quant-dispatch`：SGLang `python/sglang/srt/layers/quantization/__init__.py:L173-L199`（quantization method registry lookup and OOT platform override hook）。
