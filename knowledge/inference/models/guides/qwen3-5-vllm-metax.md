---
type: Guide
title: Qwen 模型源码接口与适用条件（vLLM-MetaX v0.29.0 / SGLang 0522）
description: Qwen3.5/Qwen3.5-MoE 在 vLLM-MetaX 与 SGLang 0522 上的源码接口、GDN 权重映射、MTP shared-expert gate 量化加载补丁、FlashAttention KV 规则与 Mamba radix cache/override 适用条件；同时记录 Qwen3-8B 文档部署示例与环境变量约束；仅固定 pin 静态证据，不代表设备或性能结论。
tags:
- task.lookup
- task.integration
- topic.model_architecture
- topic.model_serving
- topic.runtime
- topic.quantization
- task.optimization
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-24'
sources:
- key: qwen-qs
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/getting_started/quickstart/zh.md#L20-L53
  locator: docs/getting_started/quickstart/zh.md#L20-L53
  role: reference
- key: qwen-deploy
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/getting_started/deployment/zh.md#L1-L48
  locator: docs/getting_started/deployment/zh.md#L1-L48
  role: example
- key: qwen-deploy-env
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/getting_started/deployment/zh.md#L64-L80
  locator: docs/getting_started/deployment/zh.md#L64-L80
  role: reference
- key: qwen-supported-qwen
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/models/supported_models.md#L40-L47
  locator: docs/models/supported_models.md#L40-L47
  role: reference
- key: qwen-fa-kv
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/models/supported_models.md#L91-L106
  locator: docs/models/supported_models.md#L91-L106
  role: reference
- key: qwen-release-025
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/release/0.25.0/zh.md#L11-L44
  locator: docs/release/0.25.0/zh.md#L11-L44
  role: reference
- key: qwen-release-026
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/release/0.26.0/zh.md#L11-L49
  locator: docs/release/0.26.0/zh.md#L11-L49
  role: reference
- key: qwen-release-028
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/release/0.28.0/zh.md#L35-L49
  locator: docs/release/0.28.0/zh.md#L35-L49
  role: reference
- key: qwen-release-029-deps
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/release/0.29.0/zh.md#L18-L37
  locator: docs/release/0.29.0/zh.md#L18-L37
  role: reference
- key: qwen-release-029-models
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/release/0.29.0/zh.md#L41-L52
  locator: docs/release/0.29.0/zh.md#L41-L52
  role: reference
- key: qwen-release-029-known
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/release/0.29.0/zh.md#L54-L74
  locator: docs/release/0.29.0/zh.md#L54-L74
  role: constraint
- key: qwen-model-registry
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/SPEC.md#L1-L27
  locator: vllm_metax/models/SPEC.md#L1-L27
  role: reference
- key: qwen-code-layer
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/qwen3_5.py#L125-L190
  locator: vllm_metax/models/qwen3_5.py#L125-L190
  role: implementation
- key: qwen-code-map
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/qwen3_5.py#L223-L296
  locator: vllm_metax/models/qwen3_5.py#L223-L296
  role: implementation
- key: qwen-code-classes
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/qwen3_5.py#L298-L330
  locator: vllm_metax/models/qwen3_5.py#L298-L330
  role: implementation
- key: qwen-mtp-patch
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/models/qwen/qwen3_5_moe_loading.py#L8-L82
  locator: vllm_metax/patch/models/qwen/qwen3_5_moe_loading.py#L8-L82
  role: implementation
- key: qwen-sg-radix
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/overrides.py#L349-L467
  locator: python/sglang/srt/arg_groups/overrides.py#L349-L467
  role: implementation
- key: qwen-sg-override
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/model_overrides/qwen3_5.py#L17-L49
  locator: python/sglang/srt/arg_groups/model_overrides/qwen3_5.py#L17-L49
  role: implementation
aliases:
- qwen3-5-vllm-metax
- Qwen3.5 vLLM-MetaX
- Qwen3.5-MoE 静态约束
- Qwen3.5 GDN MetaX
- Qwen3.8-Flash-Next 初步接入
platforms:
- unknown
- any
vendor: metax
hardware_binding: vendor_specific
claims:
- id: qwen-combo-fields
  kind: doc
  section: 版本与适用条件
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - qwen-qs
  - qwen-deploy
  - qwen-release-029-deps
  - qwen-release-029-models
  - qwen-release-025
  - qwen-release-026
  locator: docs/getting_started/quickstart/zh.md#L20-L53; docs/getting_started/deployment/zh.md#L1-L48; docs/release/0.29.0/zh.md#L18-L37,L41-L52; docs/release/0.25.0/zh.md#L11-L44; docs/release/0.26.0/zh.md#L11-L49
  note: 版本与适用条件（固定 pin 静态记载，不是设备或性能结论）：Qwen3.5/Qwen3.5-MoE 实现位于 vllm_metax/models/qwen3_5.py；框架/版本 = vLLM-MetaX v0.29.0（发布线 vLLM-metax-0.29.0_rel3.9.0，对齐上游 vLLM v0.29.0；pin 2b99eff7 master 的 docs 同时记录该发布线），工具链 MACA 3.9.0.x / PyTorch 2.10.0+metax3.9.0.8 / mcoplib 0.4.14+gf3794c4.maca3.9.0.31.torch2.10 / transformers >= 5.10.4；部署文档镜像示例为 v0.28.0（vllm-metax:0.28.0-maca.ai3.8.2.401-torch2.10-py310-ubuntu22.04-amd64），不要与 v0.29.0 发布线混用。v0.25/v0.26 记录 Qwen3.5 MoE/W8A8 权重加载修复，v0.29.0 记录 Qwen3.8-Flash-Next 初步 MetaX 接入且生产使用前需用发布权重验证。源码条件：部署示例为 Qwen3-8B TP=1；Qwen3_5ForCausalLMBase 声明 SupportsPP，MoE 在 use_sequence_parallel_moe 且 pipeline_parallel_size == 1 时可走 attn reduce-scatter；MACA 仅提供 FA2，依赖 FA3 的 FP8 KV cache 路径不可用。
- id: qwen-deploy-example
  kind: doc
  section: 部署示例与环境检查
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - qwen-deploy
  - qwen-deploy-env
  - qwen-qs
  - qwen-supported-qwen
  locator: docs/getting_started/deployment/zh.md#L1-L48,L64-L80; docs/getting_started/quickstart/zh.md#L20-L53; docs/models/supported_models.md#L40-L47
  note: 部署文档记录的 Qwen3-8B 单卡推理示例（固定文档静态记载，非本卡实机验证）：模型 Qwen/Qwen3-8B、架构 Qwen3ForCausalLM；部署示例镜像 tag 为 vllm-metax:0.28.0-maca.ai3.8.2.401-torch2.10-py310-ubuntu22.04-amd64；并行 `--tensor-parallel-size 1`；示例未指定量化，不能推断 BF16/W8A8 或 Qwen3.5 量化配置。启动命令 `vllm serve /model_weights/Qwen/Qwen3-8B --served-model-name Qwen3-8B --tensor-parallel-size 1 --host 0.0.0.0 --port 8000`；环境检查 mx-smi、mx-smi topo -m 与 `torch.cuda.is_available()` 返回 True（文档说明）；MACA 环境变量包含 MACA_PATH、CUCC_PATH、CUDA_PATH、CUCC_CMAKE_ENTRY、USE_PRECOMPILED_KERNEL（1 使用配套 mcoplib，0 使用本地 csrc 且构建/运行需一致）、PATH/LD_LIBRARY_PATH。源部署文档的容器示例包含 --privileged=true、--security-opt seccomp=unconfined、--security-opt apparmor=unconfined、宿主机目录挂载与设备透传，会放宽容器隔离并扩大宿主访问面；本卡只解释其含义和风险，不建议直接执行。该示例是 Qwen3-8B，不是 Qwen3.5 权重，只作固定来源部署示例与适用条件。
- id: qwen-gdn-architecture
  kind: code
  section: Qwen3.5 实现：GDN 混合注意力与权重映射
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - qwen-code-layer
  - qwen-code-map
  - qwen-code-classes
  - qwen-model-registry
  locator: vllm_metax/models/qwen3_5.py#L125-L190,L223-L296,L298-L330; vllm_metax/models/SPEC.md#L1-L27
  note: Qwen3_5DecoderLayer 按 layer_type 分派：linear_attention 使用 QwenGatedDeltaNetAttention（gqa_interleaved_layout=False），full_attention 使用 Qwen3NextAttention；qwen3_5_moe_text 的 MLP 为 Qwen3NextSparseMoeBlock，qwen3_5_text 为 Qwen3NextMLP；use_attn_reduce_scatter_for_moe = use_sequence_parallel_moe and pipeline_parallel_size == 1 and is_moe_layer，并传给两分支的 reduce_results=not use_attn_reduce_scatter_for_moe。Qwen3_5Model 的 hf_to_vllm_mapper 用 WeightsMapper orig_to_new_stacked 把 GDN 独立投影合并：in_proj_qkv -> in_proj_qkvz (0,1,2)、in_proj_z -> in_proj_qkvz 3、in_proj_b -> in_proj_ba 0、in_proj_a -> in_proj_ba 1；MoE 模型加载时用 maybe_fuse_shared_experts 处理 mlp.shared_expert（n_shared_experts=1）。Qwen3_5ForCausalLMBase 继承 IsHybrid、SupportsEagle3、SupportsLoRA、SupportsMRoPE、SupportsPP，packed_modules_mapping 含 qkv_proj/gate_up_proj/in_proj_qkvz/in_proj_ba，hf_to_vllm_mapper 剥离 model.language_model. 前缀并丢弃 mtp. 前缀。面向 vLLM v0.34.0 的 models/SPEC.md 当前 registry 表列出 Qwen4ExpForCausalLM 等，不含 Qwen3.5 owner；Qwen3.5 实现位于 vllm_metax/models/qwen3_5.py（master
    pin），说明 master 代码与 v0.29 发布线存在演进差异。
- id: qwen-mtp-quant-patch
  kind: code
  section: MTP shared-expert gate 量化加载补丁与发布修复
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - qwen-mtp-patch
  - qwen-release-025
  - qwen-release-026
  locator: vllm_metax/patch/models/qwen/qwen3_5_moe_loading.py#L8-L82; docs/release/0.25.0/zh.md#L11-L44; docs/release/0.26.0/zh.md#L11-L49
  note: qwen3_5_moe_loading.py 头注释标注受影响版本 vLLM 0.30.0（ced6857afa0e），reviewed 2026-10-12：把 checkpoint 中被量化但 quantization config 忽略的 Qwen3.5 MTP shared-expert gates 在加载时反量化。补丁替换 AutoWeightsLoader.load_weights，仅当 module 的类型模块为 vllm.model_executor.models.qwen3_5_mtp 且类名为 Qwen3_5MultiTokenPredictor 时，对以 .mlp.shared_expert_gate.weight 结尾且 dtype==torch.int8 的权重与其 _scale 配对，执行 quantized.float() * scale.float() 并转回 scale.dtype；不完整配对会 raise ValueError。发布侧：v0.25.0 补充 Qwen3.5 MoE / W8A8 权重加载修复，v0.26.0 保留 MoE 权重加载修复；v0.25/v0.26 还有 PyTorch 依赖、tilelang/TVM FFI 版本冲突已知问题，升级需按发布说明对齐。
- id: qwen-fa-kv-rules
  kind: doc
  section: FlashAttention KV cache 规则与 MACA 限制
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - qwen-fa-kv
  - qwen-release-028
  - qwen-release-029-known
  locator: docs/models/supported_models.md#L91-L106; docs/release/0.28.0/zh.md#L35-L49; docs/release/0.29.0/zh.md#L54-L74
  note: Worker 选择至少 8 token 的 2 的幂 FlashAttention kernel block size，且必须整除 KV cache manager block size；层紧凑布局（如 LBNHC）的 hybrid attention/GDN 模型可用 528 或 784 token manager block 配 16-token attention kernel block。Head size：FA2 支持 8 到 256 的 8 的倍数及精确 512；FA3 BF16 支持 64/128/192/256；FA3 FP8 支持 64/96/128/192/256；三行都支持 QK/V pair 192/128；FA2 范围适用于 packed/paged 且 QK/V head size 相等，head size <32 的 paged FA2 使用 Triton KV cache writer。MACA 限制：v0.28.0 与 v0.29.0 发布说明均写 MACA 当前只提供 FA2，依赖 FA3 的上游 FP8 KV cache 路径不可用。因此 Qwen3.5 混合 GDN 模型选 KV dtype/block 时应按 FA2 路径与 528/784+16 规则核对，不能假设 FA3 FP8 KV 可用。
- id: qwen-sglang-radix
  kind: code
  section: SGLang 侧：Mamba radix cache 与 Qwen3.5 override
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - qwen-sg-radix
  - qwen-sg-override
  locator: python/sglang/srt/arg_groups/overrides.py#L349-L467; python/sglang/srt/arg_groups/model_overrides/qwen3_5.py#L17-L49
  note: SGLang pin 1c1ca8ba（release/v0.5.22）：Qwen3_5ForConditionalGeneration、Qwen3_5MoeForConditionalGeneration、Qwen3_5ForCausalLM、Qwen3_5MoeForCausalLM 均在 _MAMBA_RADIX_CACHE_ARCHS 与 _MAMBA_EXTRA_BUFFER_ARCHS 中；supports_mamba_cache_extra_buffer 在 get_platform().is_xpu 为真时直接返回 False，否则要求 architectures 命中该集合（或 linear_attn spec 支持）且 view.linear_attn_backend == "triton"。_mamba_radix_cache_resolution 在 mamba_radix_cache_strategy == "auto" 时：若 (overlap 未禁用 或 page_size>1) 且 supports_mamba_cache_extra_buffer 为真 -> extra_buffer；否则 -> no_buffer 并 disable_overlap_schedule=True。model_overrides/qwen3_5.py 的 _qwen3_5_hybrid_overrides 仅在 get_platform().is_sm100 为真且 attention_backend 为 None 时生效，按 get_default_attn_backend 与 mamba_extra_buffer/spec 状态选择 attention_backend/page_size（page_size 视分支为 64 或 1）；MACA 的 is_sm100 为 False，返回 {}，不应用此 override。
- id: qwen-status-gaps
  kind: doc
  section: 适用条件、限制与证据边界
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - qwen-qs
  - qwen-deploy
  - qwen-release-026
  - qwen-release-029-known
  locator: docs/getting_started/quickstart/zh.md#L20-L53; docs/getting_started/deployment/zh.md#L1-L48; docs/release/0.26.0/zh.md#L44-L49; docs/release/0.29.0/zh.md#L54-L74
  note: 适用条件、限制与反例（静态来源）：(1) 版本/镜像错位：quickstart v0.29.0 行的链接文字写 vllm-metax:0.28.0，实际 package_name 为 vllm-metax:0.29.0-torch2.10；deployment 文档明确以 v0.28.0 为镜像示例，引用镜像时按实际 tag/参数核对。(2) 依赖/回归约束：v0.26.0 源码快照 build.txt 固定 PyTorch 2.10.0+metax3.8.0.7 而运行依赖固定 2.10.0+metax3.8.2.2，maca.txt 与 maca_private.txt 的 tilelang/TVM FFI 版本不同；v0.29.0 升级后需回归 LoRA MoE 与推测解码，LoRA MoE 小批量可暂设 --max-lora-rank 128，部分 DeepSeek-R1 W4A8/MLA+MTP 配置在 warmup decode 可能触发 ATU fault，MiniMax-M3 QK-norm fusion 默认关闭；这些是平台级已知问题，不代表 Qwen3.5 已实测通过。(3) 证据边界：以上均来自固定 pin 文档/代码静态阅读，无实机运行；固定来源不含 Qwen3.5 吞吐/延迟/精度测量，不能据此推断设备支持或性能。
- id: qwen-static-declaration
  kind: declaration
  section: 静态接口声明：SGLang 入口与解析公式
  scope:
    platforms: any
  evidence:
  - qwen-sg-radix
  - qwen-sg-override
  locator: python/sglang/srt/arg_groups/overrides.py#L349-L467; python/sglang/srt/arg_groups/model_overrides/qwen3_5.py#L17-L49
  note: 固定来源的硬件无关静态接口声明：SGLang pin 1c1ca8ba 的 overrides.py 将 Qwen3_5ForConditionalGeneration、Qwen3_5MoeForConditionalGeneration、Qwen3_5ForCausalLM、Qwen3_5MoeForCausalLM 等列入 _MAMBA_RADIX_CACHE_ARCHS 与 _MAMBA_EXTRA_BUFFER_ARCHS；supports_mamba_cache_extra_buffer 在 get_platform().is_xpu 为真时返回 False，否则对命中架构要求 view.linear_attn_backend == "triton"；auto 解析在（overlap 未禁用 或 page_size > 1）且支持 extra_buffer 时取 extra_buffer，否则取 no_buffer 并置 disable_overlap_schedule=True；model_overrides/qwen3_5.py 的 _qwen3_5_hybrid_overrides 仅在 get_platform().is_sm100 为真且 attention_backend is None 时返回默认 backend/page_size 字典，MACA 的 is_sm100 为 False 时不应用。本 claim 仅复述源码静态入口与解析条件，与硬件型号、设备能力和可运行性无关，不改变其余 claims 的 unknown 平台过滤或技术适用性。
---
## 版本与适用条件

> **结论（静态分析边界）**：本卡只记录固定版本来源中可核查的源码实现、接口条件与版本约束，不提供硬件可运行或性能承诺。固定 pin 可确认 vLLM-MetaX 的 Qwen3.5 实现、MTP 加载补丁以及 SGLang pin 的 radix/override 代码接口；实际部署仍需在目标环境核对版本、权重与运行条件。

来源 pin：vLLM-MetaX `2b99eff74caa80616ad5b9afd20502b34b194ed1`（2026-12-04 master，docs 同时包含 v0.29.0 发布线说明）与 SGLang `1c1ca8ba367ba7ff3032870c30fd197926164d1f`（release/v0.5.22）。

- **模型与实现**：Qwen3.5 / Qwen3.5-MoE 实现位于 `vllm_metax/models/qwen3_5.py`；v0.29.0 文档记录 Qwen3.8-Flash-Next“增加初步 MetaX 接入；生产使用前需用发布权重完成验证”。
- **框架与工具链**：vLLM-MetaX v0.29.0（发布线 `vLLM-metax-0.29.0_rel3.9.0`，上游基线 vLLM v0.29.0）；MACA 3.9.0.x；PyTorch `2.10.0+metax3.9.0.8`；mcoplib `0.4.14+gf3794c4.maca3.9.0.31.torch2.10`；transformers `>= 5.10.4`。部署文档镜像示例为 v0.28.0（`vllm-metax:0.28.0-maca.ai3.8.2.401-torch2.10-py310-ubuntu22.04-amd64`），不要与 v0.29.0 发布线混用。
- **权重与量化**：Qwen3.5 / Qwen3.5-MoE；v0.25.0 补充 MoE/W8A8 权重加载修复，v0.26.0 保留 MoE 修复；MTP shared-expert gate 的 int8 反量化补丁仅标注受影响版本 vLLM 0.30.0。
- **并行与后端**：`Qwen3_5ForCausalLMBase` 声明 `SupportsPP`；MoE 在 `use_sequence_parallel_moe` 且 `pipeline_parallel_size == 1` 时可走 attn reduce-scatter；MACA 仅提供 FA2，依赖 FA3 的 FP8 KV cache 路径不可用；SGLang Mamba radix cache `extra_buffer` 依赖 `linear_attn_backend == "triton"`。

如果要从上游 PR 历史寻找 Qwen GDN/融合线索，跳转 [Qwen 系模型上游优化历史](../optimizations/qwen-family-history.md)；要把 checkpoint 下载、校验或估算参数量，跳转 [模型资产获取工具链与参数量估算（固定源仓静态分析）](../../shared/guides/model-download-tools-and-param-estimate.md)；需要 vLLM-MetaX 参数覆盖（模型级 override）与源码入口判读法时，跳转 [vLLM-MetaX 参数覆盖与源码判读速查](../../vllm/guides/model-support-and-overrides.md)。

## 静态接口声明：SGLang 入口与解析公式

本节对应的 `qwen-static-declaration` claim 为 `kind: declaration`、`platforms: any`，只复述 SGLang 固定 pin 的入口类与解析条件；其余 claims 保持原有的 `platforms: unknown`、framework/commit 过滤与技术适用性，不因本节扩大。

- **SGLang 静态入口与解析公式**：pin 1c1ca8ba 的 `overrides.py` 将 `Qwen3_5ForConditionalGeneration`、`Qwen3_5MoeForConditionalGeneration`、`Qwen3_5ForCausalLM`、`Qwen3_5MoeForCausalLM` 等列入 `_MAMBA_RADIX_CACHE_ARCHS` 与 `_MAMBA_EXTRA_BUFFER_ARCHS`；`supports_mamba_cache_extra_buffer` 在 `get_platform().is_xpu` 为真时返回 False，否则对命中架构要求 `view.linear_attn_backend == "triton"`；auto 解析在（overlap 未禁用 或 page_size > 1）且支持 extra_buffer 时取 `extra_buffer`，否则取 `no_buffer` 并置 `disable_overlap_schedule=True`。`model_overrides/qwen3_5.py` 的 `_qwen3_5_hybrid_overrides` 仅在 `get_platform().is_sm100` 为真且 `attention_backend is None` 时返回默认 backend/page_size 字典；MACA 的 `is_sm100` 为 False，不应用此 override。
- **边界**：上述内容只是源码静态接口与条件文本；不证明权重加载、设备能力、性能或可运行性。

## 部署示例与环境检查

部署文档以 **Qwen3-8B 单卡推理** 为例（不是 Qwen3.5 特定示例）。固定来源记载的适用条件如下：

- **模型/架构**：`Qwen/Qwen3-8B`、`Qwen3ForCausalLM`。
- **版本/镜像**：部署文档示例为 `vllm-metax:0.28.0-maca.ai3.8.2.401-torch2.10-py310-ubuntu22.04-amd64`；quickstart v0.29.0 行链接文字误写为 `vllm-metax:0.28.0`，实际 `package_name` 为 `vllm-metax:0.29.0-torch2.10`，镜像示例与 v0.29.0 版本线不能混用。
- **并行/量化**：`--tensor-parallel-size 1`（单卡）；示例命令未指定量化 dtype 或量化方案，不能由该示例推断 Qwen3.5 的量化配置。

启动命令与请求示例（按部署文档）：

```bash
vllm serve /model_weights/Qwen/Qwen3-8B \
    --served-model-name Qwen3-8B \
    --tensor-parallel-size 1 \
    --host 0.0.0.0 --port 8000

curl http://localhost:8000/v1/completions \
    -H "Content-Type: application/json" \
    -d '{"model":"Qwen3-8B","prompt":"Hello, my name is","max_tokens":32}'
```

- 运行时检查：`mx-smi`、`mx-smi topo -m`、`python -c 'import torch; print(torch.__version__); print(torch.cuda.is_available())'`；后一条应返回 `True`。拓扑中 `MX` 表示 MetaXLink，`SYS` 表示跨 PCIe/NUMA 连接。
- MACA 环境变量：`MACA_PATH`、`CUCC_PATH`、`CUDA_PATH`、`CUCC_CMAKE_ENTRY`、`USE_PRECOMPILED_KERNEL`、`PATH`/`LD_LIBRARY_PATH`；`USE_PRECOMPILED_KERNEL=1` 使用配套 mcoplib，`=0` 使用本地 csrc 且构建与运行时必须一致。
- **容器与挂载风险**：源部署文档的容器示例通过挂载宿主机目录到 `/model_weights`、透传 `--device=/dev/dri --device=/dev/mxcd` 与 `--shm-size 100gb` 运行，同时包含 `--privileged=true`、`--security-opt seccomp=unconfined`、`--security-opt apparmor=unconfined` 等高权限参数。这些参数会放宽容器隔离、扩大设备与宿主机文件访问面；本卡只解释其含义和风险，不建议直接复制执行，生产环境应按最小权限原则限制挂载与设备访问并遵循集群安全策略。

> 注意：以上命令/检查项均为源文档示例的静态摘录，不是本卡在设备上的运行结论；该示例是 Qwen3-8B，不是 Qwen3.5 权重。

## Qwen3.5 实现：GDN 混合注意力与权重映射

`vllm_metax/models/qwen3_5.py`（pin 2b99eff7）的核心路径：

- **Decoder 层分派**：`Qwen3_5DecoderLayer` 按 `config.layer_types` 的 `linear_attention` / `full_attention` 分别构建 `QwenGatedDeltaNetAttention`（`gqa_interleaved_layout=False`）与 `Qwen3NextAttention`；`qwen3_5_moe_text` 的 MLP 为 `Qwen3NextSparseMoeBlock`，`qwen3_5_text` 为 `Qwen3NextMLP`。
- **reduce-scatter 条件**：`use_attn_reduce_scatter_for_moe = use_sequence_parallel_moe and pipeline_parallel_size == 1 and is_moe_layer`；该值控制两个 attention 分支的 `reduce_results=not use_attn_reduce_scatter_for_moe`。
- **GDN 投影权重合并**：`Qwen3_5Model.hf_to_vllm_mapper` 以 `orig_to_new_stacked` 映射：
  - `in_proj_qkv` -> `in_proj_qkvz` 的 (0,1,2)，`in_proj_z` -> `in_proj_qkvz` 的 3；
  - `in_proj_b` -> `in_proj_ba` 的 0，`in_proj_a` -> `in_proj_ba` 的 1。
  - 代码注释说明 Qwen3.5 checkpoint 把 GDN in_proj 分开存储（qwen3-next 已预融合），加载时在 qwen3-next 的 QKV/gate_up 映射之上再融合。
- **MoE 共享专家**：加载时若 `"moe" in config.model_type`，`maybe_fuse_shared_experts(...)` 按 `fused_shared_expert_layers`、`n_routed_experts=config.num_experts`、`n_shared_experts=1`、`ckpt_prefix="mlp.shared_expert"` 重路由共享专家，再交给 `AutoWeightsLoader` 并带 `hf_to_vllm_mapper`。
- **类能力声明**：`Qwen3_5ForCausalLMBase` 继承 `HasInnerState`、`IsHybrid`、`SupportsEagle3`、`SupportsLoRA`、`SupportsMRoPE`、`SupportsPP`；`packed_modules_mapping` 含 `qkv_proj`、`gate_up_proj`、`in_proj_qkvz`、`in_proj_ba`；`hf_to_vllm_mapper` 把 `model.language_model.` 前缀剥成 `model.` 并丢弃 `mtp.`（兼容社区文本 checkpoint 的 VL 前缀残留）。
- **版本差异**：`vllm_metax/models/SPEC.md` 当前（upstream baseline vLLM 62d4bc3c / v0.34.0 设计稿）registry 表列出 DeepSeek/Qwen4Exp/Glm5Next/MiniMax 等 owner，未列 Qwen3.5 owner，说明该 SPEC 面向后续 master 结构；Qwen3.5 实现仍以 `vllm_metax/models/qwen3_5.py` 为准。

## MTP shared-expert gate 量化加载补丁与发布修复

- **补丁目的**（`vllm_metax/patch/models/qwen/qwen3_5_moe_loading.py`）：checkpoint 把某些被 quantization config 忽略的 MTP shared-expert gates 存成 int8 + scale，导致加载后反量化不一致。文件头标注受影响版本 **vLLM 0.30.0 (`ced6857afa0e`)**，reviewed 2026-10-12。
- **触发条件**：替换 `AutoWeightsLoader.load_weights`；仅当 `type(self.module).__module__ == "vllm.model_executor.models.qwen3_5_mtp"` 且 `__name__ == "Qwen3_5MultiTokenPredictor"` 时处理。
- **反量化逻辑**：匹配 `.mlp.shared_expert_gate.weight`（`torch.int8`）与对应的 `_scale`（后缀 `weight_scale`），按任意先后顺序缓存配对，执行 `quantized.float() * scale.float()` 后转回 `scale.dtype` 并打印 warning；遍历结束仍有未配对 weight/scale 时 `raise ValueError`。
- **发布侧线索**：v0.25.0（2026-09-04，对齐 vLLM v0.25.0）模型表写 Qwen3.5 补充 MoE / W8A8 权重加载修复；v0.26.0（2026-09-15）保留 MoE 权重加载修复；v0.25.0 已知问题提醒转置 fused W8A8 权重要检查 per-channel scale 形状和方向并保留配套加载补丁；v0.26.0 升级说明称环境变量不再默认强制覆盖，自定义部署需显式设置所需变量。

## FlashAttention KV cache 规则与 MACA 限制

- **内核 block 与 manager block**：worker 选择至少 8 token 的 2 的幂 FlashAttention kernel block size，且必须整除 KV cache manager block size。对 `LBNHC` 这类层紧凑布局，hybrid attention/GDN 模型可使用 528 或 784 token 的 manager block 搭配 16-token attention kernel block。
- **Paged attention head size 支持**：

| Kernel | 支持范围 |
|---|---|
| FA2 | 8 到 256 之间 8 的倍数，以及精确 512 |
| FA3 BF16 | 64、128、192、256 |
| FA3 FP8 | 64、96、128、192、256 |

- 三行也都支持 QK/V pair `192/128`；FA2 范围适用于 packed 与 paged 中 QK/V head size 相等的场景；paged FA2 对 head size <32 使用 Triton KV cache writer。
- **MACA 限制**：v0.28.0 与 v0.29.0 发布说明都明确“MACA 当前只提供 FA2；依赖 FA3 的上游 FP8 KV cache 路径不可用”。因此不要为 Qwen3.5 混合模型启用依赖 FA3 的 FP8 KV 路径；KV block 选择同时满足 FA2 head size 与 528/784 manager block 约束。

## SGLang 侧：Mamba radix cache 与 Qwen3.5 override

SGLang pin `1c1ca8ba`（release/v0.5.22）包含独立的 hybrid 配置解析：

- **架构集合**：`Qwen3_5ForConditionalGeneration`、`Qwen3_5MoeForConditionalGeneration`、`Qwen3_5ForCausalLM`、`Qwen3_5MoeForCausalLM`（以及 `Qwen3NextForCausalLM`）都在 `_MAMBA_RADIX_CACHE_ARCHS` 与 `_MAMBA_EXTRA_BUFFER_ARCHS` 中；注释说明 `Qwen3.8-2.4T-A95B` 以 `Qwen3_5MoeForCausalLM` 形态发布。
- **extra_buffer 条件**：`supports_mamba_cache_extra_buffer(view, hf_config)` 在 `get_platform().is_xpu` 为真时直接返回 `False`；否则对命中架构（或 linear-attn spec 支持）返回 `view.linear_attn_backend == "triton"`。
- **auto 策略**：`mamba_radix_cache_strategy == "auto"` 时：
  - 若（未禁用 overlap schedule 或 page_size > 1）且支持 extra_buffer → `mamba_radix_cache_strategy = "extra_buffer"`；
  - 否则 → `no_buffer` 且 `disable_overlap_schedule = True`。
  - `disable_radix_cache` 为真时直接返回 `{}`，不走该解析。
- **model override 门控**：`model_overrides/qwen3_5.py` 的 `_qwen3_5_hybrid_overrides` 只在 `get_platform().is_sm100` 为真且用户未设置 `attention_backend` 时生效；它调用 `get_default_attn_backend(...)`，依据 `use_mla_backend` 与 mamba extra_buffer / disable_radix_cache / speculative_algorithm 状态选择 attention backend（`triton` 或 `trtllm_mha`）与 page_size（64 或 1）。MACA 的 `is_sm100` 为 `False`，返回 `{}`，不改变默认。
- **与旧快照差异**：既有 [Qwen/ MiMo FlashInfer workspace 预算（0522）](../../sglang/capabilities/cap-qwen-workspace.md) 基于 `dab23465` 记录 FlashInfer workspace 512MB 覆盖逻辑；本卡基于较新 pin `1c1ca8ba`，只声明该 pin 可见的 radix cache 与 override 行为，不重复或修改旧卡结论；需要旧快照 workspace 规则时读该卡，需要新 pin radix/override 规则时读本卡。

## 适用条件、限制与证据边界

- **文档笔误与版本错位**：quickstart v0.29.0 行的链接文字是 `vllm-metax:0.28.0`，实际链接 `package_name=vllm-metax:0.29.0-torch2.10`；部署指南以 v0.28.0 镜像为例。引用镜像时按实际 tag/链接参数核对，不能照抄表格文字。
- **依赖/回归坑**：v0.26.0 已知源码快照 `build.txt` 固定 PyTorch `2.10.0+metax3.8.0.7` 而运行依赖固定 `2.10.0+metax3.8.2.2`，且 `maca.txt` 与 `maca_private.txt` 的 tilelang/TVM FFI 版本不同；v0.29.0 升级后需回归 LoRA MoE 和推测解码，LoRA MoE 小批量可暂设 `--max-lora-rank 128`，部分 DeepSeek-R1 W4A8 / MLA+MTP 配置在 warmup decode 可能触发 ATU fault（不要纳入 v0.29.0 基线），MiniMax-M3 QK-norm fusion 默认关闭。这些是平台级已知问题，不代表 Qwen3.5 已实测通过。
- **证据边界**：以上条目均来自固定 pin 的文档/代码静态阅读，不是实机运行；固定来源不含 Qwen3.5 的实际 checkpoint、吞吐/延迟/精度测量或设备验证，本卡不据此推断设备支持或性能；Qwen3-8B 文档示例不能替代 Qwen3.5。

## 版本分离的 C500 历史调优交叉引用

- 本卡的源码接口与静态约束来自 vLLM-MetaX v0.29.0 文档线、v0.34.0 SPEC 设计稿与 SGLang 0522 pin，是静态证据，不代表设备或性能结论；以下历史快照分属 vLLM 0.30.0 运行时线，不构成冲突。
- `vLLM 0.30.0 / PyTorch 2.10.0+metax3.9.0.8` 的 C500 历史调优记录：Qwen3.5-35B-A3B BF16 TP4 在 `enforce-eager=false` 加 `max-num-batched-tokens=10240` 下配对复测中位数 5.0174×、准确率 0.96（设备侧执行位置尚未核对）；Qwen3-8B TP1 v0.30.0 port 记录独立 CPU FP32 参考前缀 4/Top-5 5；Qwen2.5-7B-Instruct-1M ngram 投机进展因配对增益 1.3451×（+34.5%）低于噪声阈值 76.8%（0.7683），不能作为可确认收益。以上均为 **reference_only 历史快照**，其中 Qwen3-8B 文档示例和 vLLM 0.30.0 调优数字不能替代 Qwen3.5 静态规格或实机验证。详见 [c500-serving-tuning-recipes](../../vllm/guides/c500-serving-tuning-recipes.md) 与 [c500-model-porting-baselines](../../vllm/guides/c500-model-porting-baselines.md)。

## 相关卡

- [Qwen 系模型上游优化历史](../optimizations/qwen-family-history.md)
- [模型 PR 优化历史知识库总览](../concepts/model-pr-optimization-history.md)
- [vLLM-MetaX 参数覆盖与源码判读速查](../../vllm/guides/model-support-and-overrides.md)
- [Qwen/ MiMo FlashInfer workspace 预算（0522）](../../sglang/capabilities/cap-qwen-workspace.md)
- [模型资产获取工具链与参数量估算（固定源仓静态分析）](../../shared/guides/model-download-tools-and-param-estimate.md)
