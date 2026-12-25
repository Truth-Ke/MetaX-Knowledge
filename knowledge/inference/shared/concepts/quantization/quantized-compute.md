---
type: Concept
title: 量化计算（Quantized Compute）
description: 量化检查点只有被 GEMM/分组 GEMM 直接消费才省流量；打包权重、scale 应用、激活量化与内核布局共同决定收益与可用性。
tags:
- task.design
- task.optimization
- topic.quantization
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_quantized-compute
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] quantized-compute
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### quantized-compute
- key: vllm-fp8-kernel
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/linear_kernels/fp8.py#L29-L76
  locator: vllm_metax/registry/linear_kernels/fp8.py:L29-L76
- key: vllm-int8-kernel
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/registry/linear_kernels/int8.py#L25-L73
  locator: vllm_metax/registry/linear_kernels/int8.py:L25-L73
- key: mc-grouped-int8
  role: implementation
  snapshot: serving-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu#L12-L80
  locator: op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:L12-L80
- key: sg-moe-quant
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/quantization/w8a8_int8.py#L240-L277
  locator: python/sglang/srt/layers/quantization/w8a8_int8.py:L240-L277
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/quantization/quantized-compute.md
  locator: knowledge/generic/mechanisms/quantization/quantized-compute.md
aliases:
- mechanism.quantization.compute
- FP8 GEMM
- FP4 GEMM
- Block-scaled GEMM
- Grouped GEMM
- Quantized MoE
- 量化计算
- 量化 GEMM
- 块缩放计算
- Quantized Compute
- 量化计算（Quantized Compute）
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
  locator: derive_checks.py:check_quantized-compute
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_quantized-compute
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-moe-quant
  locator: python/sglang/srt/layers/quantization/w8a8_int8.py:L240-L277
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-fp8-kernel
  - vllm-int8-kernel
  - pin-audit
  locator: vllm_metax/registry/linear_kernels/fp8.py:L29-L76; vllm_metax/registry/linear_kernels/int8.py:L25-L73
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
- id: mcoplib-pin
  kind: code
  section: 跨框架内核与硬件证据
  scope:
    platforms: unknown
  evidence:
  - mc-grouped-int8
  locator: op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:L12-L80
  note: mcoplib 固定 pin 的内核/辅证事实；不声明未测形状/硬件上的正确性或性能。
gaps: []
---
## 第一性原理与推导

GEMM 的乘加 FLOPs 不因量化改变（`2·M·N·K`），改变的是读取的字节与所需算力类型/指令。块缩放 W4 group=128 的权重字节约 `N·K·0.5` 加 scale：每 128 权重一个 16-bit scale → `(N·K/128)·2` 字节。

- 推导算例（与 `derive_checks.py` 一致）：`M=32, N=K=4096`。BF16 权重 `4096×4096×2 = 33.55 MB`；W4 权重 `8.39 MB` 加 scale `0.262 MB` → `8.65 MB`，压缩比约 `3.879×`；GEMM FLOPs `2×32×4096×4096 = 1.074 GFLOPs`。若假设 100 TFLOP/s 与 1 TB/s（仅假设），计算时间约 `10.74 µs`，BF16 权重读取约 `33.55 µs`（访存受限），W4+scale 读取约 `8.65 µs`（转为计算/反量化受限或接近平衡）。这解释了量化 GEMM 的收益条件：**省下的字节必须大于反量化/scale/小 tile 的开销，且算术强度跨过新瓶颈**。
- 分组 GEMM（MoE）：按 token 分桶/专家分段执行多个小 GEMM，量化输入/权重与每段 scale 必须与分组布局匹配；moE 还常需激活量化/打包与 dispatch/combine 对齐。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：vLLM-metax `MctlassFp8BlockScaledMMKernel` 使用 MCTlass 块缩放 FP8 kernel，处理 group_size、FP32 scale 要求与 scale 形状检查 （vLLM-metax pin，`vllm_metax/registry/linear_kernels/fp8.py:L29-L76`）；`MctlassScaledMMLinearKernel` 走 `scaled_int8_quant` 与 `cutlass_scaled_mm`（含 azp 分支） （vLLM-metax pin，`vllm_metax/registry/linear_kernels/int8.py:L25-L73`）。
- **假设 [已核对-源码]**：mcoplib `grouped_gemm_mctlass_kernel_int8` 以 int8 A/B、FP32 scale（`ScaleAvBv`）、BF16 输出执行 grouped contiguous GEMM，并按 `batch_size/m/n/k/seg_indptr/weight_indices` 等参数调度 （mcoplib pin，`op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:L12-L80`）。
- **假设 [已核对-源码]**：SGLang 定义 `W8A8Int8MoEMethod` 处理动态/静态激活 scale 的 MoE 量化，说明 MoE 量化不只是 linear kernel 问题 （SGLang pin，`python/sglang/srt/layers/quantization/w8a8_int8.py:L240-L277`）。
- **反例（仅打包不直接消费）**：若权重虽以 4bit 存放但每层先反量化回 BF16 再做普通 GEMM，则仍要读放大后的字节/临时张量，收益可能消失甚至变慢；量化计算要求内核直接读 packed 值并融合 dequant/scale。
- **反例（小块/小 M 效率）**：`M` 很小（decode 单请求）时，W4/INT8 kernel 的 dequant/scale 指令、tile 利用率与 launch 开销可能主导；分组 GEMM 中 token 桶很小也会降低 tensor core 利用率。
- **反例（scale 布局/硬件能力）**：block-32/128、UE8M0 与内核对齐要求不同；不支持的 shape/dtype/布局会报错或回退；量化算力峰值也不是 BF16 峰值，不能用同一数值比较。
- **未验证边界**：本卡不声明任何量化内核算力/吞吐；示例时间为假设值，未含 dequant 指令成本、内存延迟与 kernel 效率。

## 机制与数据流

1. checkpoint 加载：解包/重排权重到内核期望布局（例如 int8/FP8/W4 打包、scale 排列），可选合并 scale 以匹配 tile。
2. 前向：激活量化（per-token/per-group、可能打包）→ 量化/块缩放 GEMM（乘权重、应用 scale、FP32 累加、写 BF16 输出）。
3. MoE：gate 路由后按专家/token 分组，量化激活与专家权重进入 grouped GEMM / 融合激活量化 kernel，再 combine。
4. 选择路径需核对 kernel 支持的 dtype/shape/block/scale 布局；不满足时走 fallback（可能未量化）。

## SGLang 实现证据（pin dab23465）

- `W8A8Int8MoEMethod` 覆盖 MoE 的动态/静态激活量化方法定义 （SGLang pin，`python/sglang/srt/layers/quantization/w8a8_int8.py:L240-L277`）；SGLang 还通过 `quantization` choices 与各 scheme 配置选择具体路径（见 quant-runtime-compatibility 卡）。
- 具体 kernel 常来自 sglang kernel/mcoplib 等；本批只引用 mcoplib 分组 int8 源码作为跨框架内核证据。
- 以上为 pin 源码结构；未运行量化 GEMM。

## vLLM-metax 实现证据（pin 2b99eff7）

- 插件 linear kernel registry 注册 `MctlassFp8BlockScaledMMKernel` 与 `MctlassScaledMMLinearKernel`（int8），分别处理块 FP8 与 int8 scaled-MM 路径 （vLLM-metax pin，`vllm_metax/registry/linear_kernels/fp8.py:L29-L76`） （vLLM-metax pin，`vllm_metax/registry/linear_kernels/int8.py:L25-L73`）。
- MoE 侧插件通过 oracle/后端映射选择 Triton/batched/DeepGEMM 专家实现，且 W4/W8 打包路径与 dispatch 适配存在（见 expert-parallelism 卡）。
- 上游 vLLM 量化线性/MoE 调度核心不在本 pin；不声明上游。

## 跨框架内核与硬件证据

- mcoplib grouped int8 内核实现 int8 A/B、FP32 scale、BF16 输出的 grouped GEMM；它说明“量化计算”在算子层是权重/激活/scale 布局与分段调度的联合体 （mcoplib pin，`op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:L12-L80`）。
- 该源码不提供 MetaX 卡上实测吞吐或所有 shape 的正确性；仅作为 pin 固定内核实现证据。

## 配置与对照

- 维度：权重位宽（INT8/FP8/W4）、激活位宽/粒度、block/group size、scale dtype（FP32/UE8M0/FP16）、输出 dtype、grouped/MoE 排布、是否融合激活量化/激活函数。
- 对照：W4A16 只量化权重（GEMM 需反量化到 FP16 或融合）；W8A8/FP8 同时量化激活；不同方案流量、精度与内核可用性不同。
- 评估顺序：先确认 kernel 支持格式/形状，再用算术估字节/FLOPs 判断是否 memory 或 compute 受限，最后实测。

## 诊断与限制

- 症状：量化后吞吐无提升 → 检查是否真的调用 packed GEMM（而非先反量化）、是否 compute/dequant 受限、M/group 是否过小、scale 读写是否成主项。
- 症状：输出数值错误/形状报错 → 核对 scale layout、block size、输出 dtype 与 kernel 要求。
- 限制：不声明量化加速比或 MetaX 硬件峰值；W4/INT8 算力与 dequant 成本需独立实测。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [Weight Quantization](weight-quantization.md)
- [GEMM and GEMV](../kernel-gpu/gemm-gemv.md)
- [Expert Compute](../moe/expert-compute.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.quantization.compute`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/quantization/quantized-compute.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `quantization` / `compute`
- 旧结构化字段（历史）：`domain=quantization`；`family=quantized-compute`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/a7dcc62086ea751b46b4821c2811cf8ac83711bf>
- <https://github.com/vllm-project/vllm/commit/111af1fa2c4fdb2d83b466935a327b1a5009874a>
- <https://github.com/vllm-project/vllm/commit/2409a8f844e9af4664e604c39c9846846c770f14>
- <https://github.com/sgl-project/sglang/commit/732cd768c695b42dfd79f902e58d679ad2728820>
- <https://github.com/sgl-project/sglang/commit/af80e8ce0dcf59197814fe216a7bf3976dbc1e07>
- <https://github.com/sgl-project/sglang/commit/51401babd16ead3e5ea39f6c5a4daba050066872>
- <https://github.com/vllm-project/vllm/commit/94febce7563ae2d67a062dc0f8ab408cd817f66c>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `quantized-compute` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `vllm-fp8-kernel`：vLLM-metax `vllm_metax/registry/linear_kernels/fp8.py:L29-L76`（MCTlass block-FP8 scaled-MM kernel class and scale constraints）。
- `vllm-int8-kernel`：vLLM-metax `vllm_metax/registry/linear_kernels/int8.py:L25-L73`（MCTlass int8 scaled-MM kernel; dynamic/static quant, azp path）。
- `mc-grouped-int8`：mcoplib `op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:L12-L80`（int8 A/B, fp32 scales, bf16 output contiguous grouped GEMM kernel）。
- `sg-moe-quant`：SGLang `python/sglang/srt/layers/quantization/w8a8_int8.py:L240-L277`（SGLang W8A8 INT8 MoE method）。
