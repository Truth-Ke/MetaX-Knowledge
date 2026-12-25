---
type: Concept
title: 激活量化（Activation Quantization）
description: 把激活张量按 per-tensor/per-token/per-group 动态或静态缩放到 FP8/INT8；缩放粒度、离群值、钳制与核布局决定精度和收益。
tags:
- task.implementation
- task.validation
- topic.quantization
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_activation-quantization
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] activation-quantization
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### activation-quantization
- key: sg-w8a8-int8
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/w8a8_int8.py#L67-L114
  locator: python/sglang/srt/layers/quantization/w8a8_int8.py:L67-L114
- key: sg-int8-apply
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/w8a8_int8.py#L219-L241
  locator: python/sglang/srt/layers/quantization/w8a8_int8.py:L219-L241
- key: mc-fp8-per-token
  role: implementation
  snapshot: serving-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/per_token_quant_fp8.cu#L36-L86
  locator: op/sglang/csrc/gemm/per_token_quant_fp8.cu:L36-L86
- key: mc-fp8-per-tensor
  role: implementation
  snapshot: serving-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/per_tensor_quant_fp8.cu#L31-L59
  locator: op/sglang/csrc/gemm/per_tensor_quant_fp8.cu:L31-L59
- key: vllm-input-quant
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/custom_ops/layers/quantization/input_quant_fp8.py#L7-L30
  locator: vllm_metax/registry/custom_ops/layers/quantization/input_quant_fp8.py:L7-L30
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/quantization/activation-quantization.md
  locator: knowledge/generic/mechanisms/quantization/activation-quantization.md
aliases:
- mechanism.quantization.activation
- W8A8
- FP8 Activation
- Dynamic Scale
- Static Scale
- Per-token Scale
- 激活量化
- W8A8/FP8 激活
- Activation Quantization
- 激活量化（Activation Quantization）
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
  locator: derive_checks.py:check_activation-quantization
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_activation-quantization
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-w8a8-int8
  - sg-int8-apply
  locator: python/sglang/srt/layers/quantization/w8a8_int8.py:L67-L114; python/sglang/srt/layers/quantization/w8a8_int8.py:L219-L241
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-input-quant
  - pin-audit
  locator: vllm_metax/registry/custom_ops/layers/quantization/input_quant_fp8.py:L7-L30
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
- id: mcoplib-pin
  kind: code
  section: 跨框架内核与硬件证据
  scope:
    platforms: unknown
  evidence:
  - mc-fp8-per-token
  - mc-fp8-per-tensor
  locator: op/sglang/csrc/gemm/per_token_quant_fp8.cu:L36-L86; op/sglang/csrc/gemm/per_tensor_quant_fp8.cu:L31-L59
  note: mcoplib 固定 pin 的内核/辅证事实；不声明未测形状/硬件上的正确性或性能。
gaps: []
---
## 第一性原理与推导

对称量化：`scale = absmax / qmax`，量化 `q = clamp(round(x/scale), -qmax, qmax)`，反量化 `x̂ = q·scale`。若未触发 claming（钳制），舍入误差上界约 `scale/2`；若输入超过静态标定范围则额外产生钳制误差。

- 推导算例（与 `derive_checks.py` 一致）：INT8 对称 `qmax=127`。两 token：`t1=[0.1,0.2,-0.3]`，`t2=[10,-5,0]`。per-tensor `scale=10/127=0.07874`，`t1` 反量化最大误差 `0.03622`；per-token 对 `t1` 用 `scale=0.3/127=0.002362`，最大误差仅 `0.000787`，误差比 `46×`。
- 粒度权衡：per-tensor 只有 1 个 scale（省元数据、核简单），但一个离群 token 会放大小值误差；per-token 隔离 token 间尺度；per-group（如每 128 通道）进一步隔离通道/块，但增加 scale 存储与核内归约。
- 动态量化在运行时按当前张量算 scale；静态量化使用预先标定的 scale，省归约但可能钳制分布漂移的激活。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `W8A8Int8Config` 文档写明激活为 dynamic、per-token、symmetric；`W8A8Int8LinearMethod.apply` 调用 `per_token_quant_int8(x)` （SGLang pin，`python/sglang/srt/layers/quantization/w8a8_int8.py:L67-L114`） （SGLang pin，`python/sglang/srt/layers/quantization/w8a8_int8.py:L219-L241`）。
- **假设 [已核对-源码]**：mcoplib 的 per-token FP8 kernel 先 warp reduce 求 token absmax，`scale = warp_max / FP8_E4M3_MAX`，第二遍乘倒数并钳制到 `±FP8_E4M3_MAX` 后转 FP8 （mcoplib pin，`op/sglang/csrc/gemm/per_token_quant_fp8.cu:L36-L86`）；per-tensor FP8 kernel 用全局 atomic max 求 absmax 再统一量化 （mcoplib pin，`op/sglang/csrc/gemm/per_tensor_quant_fp8.cu:L31-L59`）。
- **反例（FP8 不是等步长）**：e4m3 尾数只有 3 位、指数范围有限，接近小值分辨率随指数变化且最大可表示值有限；用 INT8 的 `scale/2` 线性误差模型无法精确描述 FP8 舍入/饱和。
- **反例（静态标定失效/离群值）**：激活分布随请求/层漂移或出现远大于标定范围的离群值时，静态 per-tensor 会钳制；动态 per-token 可缓解但增加内核归约与同步。
- **假设 [已核对-源码]**：vLLM-metax `QuantFP8` OOT 覆盖类注释记录了一个未解决的 C600-U breakable CUDA Graph warmup ATU fault，并暂时把 `forward_oot` 路由到 `forward_cuda`；这说明激活量化路径与图捕获/平台组合存在未解决的实现边界 （vLLM-metax pin，`vllm_metax/registry/custom_ops/layers/quantization/input_quant_fp8.py:L7-L30`）。
- **未验证边界**：未在 MetaX 上测不同粒度/数据类型的精度或速度；本卡不声称某量化方案无损或加速。

## 机制与数据流

1. GEMM 前对激活张量计算缩放（per-tensor 全局归约 / per-token 行归约 / per-group 块归约），产生量化值与 scale（或 UE8M0/打包 scale）。
2. 使用打包/量化格式与权重 scale 一起送入量化 GEMM；GEMM 内核按 epilogue/主循环应用 scale 并累加（通常 FP32 累加）。
3. 输出反量化/写回；在 MoE 等路径还需在 dispatch/combine 边界对齐 scale 布局与量化 dtype。
4. 可选静态 scale 从 checkpoint/标定加载；动态 scale 每步计算；图捕获要求 shape/内存布局稳定。

## SGLang 实现证据（pin dab23465）

- `W8A8Int8Config` 与 `W8A8Int8LinearMethod` 定义动态 per-token 对称激活 INT8 量化的 apply 路径 （SGLang pin，`python/sglang/srt/layers/quantization/w8a8_int8.py:L67-L114`） （SGLang pin，`python/sglang/srt/layers/quantization/w8a8_int8.py:L219-L241`）。
- SGLang FP8 路径与 attention/MoE 还会走各自 kernel/scale 约束（见 numerical-quality 与 quantized-compute 卡）。
- 以上为 pin 源码；未运行量化精度实验。

## vLLM-metax 实现证据（pin 2b99eff7）

- `registry/custom_ops/layers/quantization/input_quant_fp8.py` 覆盖 `QuantFP8`，注释记录 C600-U warmup 的 ATU fault 未解决并将 OOT 调用导向 `forward_cuda` （vLLM-metax pin，`vllm_metax/registry/custom_ops/layers/quantization/input_quant_fp8.py:L7-L30`）。
- `fused_moe` 与 `source_packed_dispatch` 等路径会对激活量化/打包以便 dispatch（见 expert-parallelism / quantized-compute 卡）。
- 上游 vLLM 通用量化算子不在本 pin；不声明上游实现。

## 跨框架内核与硬件证据

- mcoplib per-token/per-tensor FP8 kernel 给出两种粒度实现：token 级 warp reduce + per-token scale 输出；tensor 级 atomic max + 统一 scale （mcoplib pin，`op/sglang/csrc/gemm/per_token_quant_fp8.cu:L36-L86`） （mcoplib pin，`op/sglang/csrc/gemm/per_tensor_quant_fp8.cu:L31-L59`）。
- 这证明两种粒度在算子层均有实现，但不证明在特定 MetaX 卡/dtype/shape 上的吞吐或精度；需实测。

## 配置与对照

- SGLang：`--quantization w8a8_int8`、FP8/MXFP8 等 method 选择（choices 见 quant-runtime-compatibility）；具体激活粒度/静态-动态由对应 QuantizationConfig/内核决定 （SGLang pin，`python/sglang/srt/layers/quantization/w8a8_int8.py:L67-L114`）。
- 对照：per-tensor 最省 metadata 但受离群值影响；per-token 适合 token 方差大；per-group/block 适合细粒度但增加 scale 读写与 kernel 约束。
- 参数选择应先确认 GEMM kernel 支持的 scale layout/block size 与 dtype，再谈精度/速度。

## 诊断与限制

- 症状：量化后偶发精度下降/溢出 → 检查是否存在超范围离群值、静态 scale 标定、是否发生钳制或 FP8 饱和；对比 per-token 与 per-tensor。
- 症状：图捕获/warmup 失败或回退未量化路径 → 检查该类/后端是否命中已知未解决路径（如上述 QuantFP8 注释）以及图捕获约束。
- 限制：误差算例是 toy INT8；不声明任何量化方案在具体模型上的精度/吞吐。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [Weight Quantization](weight-quantization.md)
- [Quantized Compute](quantized-compute.md)
- [Kernel Fusion](../kernel-gpu/kernel-fusion.md)
- [Numerical Quality](numerical-quality.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.quantization.activation`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/quantization/activation-quantization.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `quantization` / `activation`
- 旧结构化字段（历史）：`domain=quantization`；`family=activation-quant`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/269fca48a1463ccb13c61739b1fbbb25a180327e>
- <https://github.com/sgl-project/sglang/commit/2d193077f70fbd6dba25977b4acbc9b77aa46a8f>
- <https://github.com/sgl-project/sglang/commit/2ad35d4535927c23fcd55fa05e329e981261a24d>
- <https://github.com/sgl-project/sglang/commit/db680c5b801ee234cd514f8eba2c0adbc6980963>
- <https://github.com/vllm-project/vllm/commit/4cc24f01b1f1a3e4fc0e740979ebecee0980fbe8>
- <https://github.com/vllm-project/vllm/commit/5985e3427dc4a10b8483fd08013fa8df563f04fb>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `activation-quantization` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-w8a8-int8`：SGLang `python/sglang/srt/layers/quantization/w8a8_int8.py:L67-L114`（W8A8 INT8 config: dynamic per-token symmetric activation）。
- `sg-int8-apply`：SGLang `python/sglang/srt/layers/quantization/w8a8_int8.py:L219-L241`（apply calls per_token_quant_int8 on activations）。
- `mc-fp8-per-token`：mcoplib `op/sglang/csrc/gemm/per_token_quant_fp8.cu:L36-L86`（per-token FP8 max scale and clamp）。
- `mc-fp8-per-tensor`：mcoplib `op/sglang/csrc/gemm/per_tensor_quant_fp8.cu:L31-L59`（per-tensor absmax global scale）。
- `vllm-input-quant`：vLLM-metax `vllm_metax/registry/custom_ops/layers/quantization/input_quant_fp8.py:L7-L30`（OOT QuantFP8 override routes native/forward_cuda; records unresolved warmup trap）。
