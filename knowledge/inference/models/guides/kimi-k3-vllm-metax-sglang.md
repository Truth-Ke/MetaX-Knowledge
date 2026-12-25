---
type: Guide
title: Kimi 模型源码接口与静态规则（vLLM-MetaX v0.29.0 / SGLang 0522）
description: Kimi-K3/K3.1 在 SGLang 0522 的模型/config/model_overrides 源码接口、INT8 KV/DCP/DSPARK 校验条件、KDA/Mamba radix cache 与环境变量适用条件，以及 vLLM-MetaX pin 的 Kimi-K3 兼容禁用补丁；仅固定 pin 静态证据，不代表设备或性能结论。
tags:
- task.lookup
- task.integration
- topic.model_architecture
- topic.model_serving
- topic.attention
- topic.quantization
- task.optimization
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: kimi-v029-release-deps
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/release/0.29.0/zh.md#L18-L37
  locator: docs/release/0.29.0/zh.md#L18-L37
  role: reference
- key: kimi-supported
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/models/supported_models.md#L1-L106
  locator: docs/models/supported_models.md#L1-L106
  role: reference
- key: kimi-model-registry
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/SPEC.md#L1-L27
  locator: vllm_metax/models/SPEC.md#L1-L27
  role: reference
- key: kimi-patch-init
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/models/kimi_k3/__init__.py#L1-L14
  locator: vllm_metax/patch/models/kimi_k3/__init__.py#L1-L14
  role: implementation
- key: kimi-patch-gemm
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/models/kimi_k3/disable_gemm_rs_ar.py#L1-L20
  locator: vllm_metax/patch/models/kimi_k3/disable_gemm_rs_ar.py#L1-L20
  role: implementation
- key: kimi-patch-lowlat
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/models/kimi_k3/disable_low_latency.py#L1-L25
  locator: vllm_metax/patch/models/kimi_k3/disable_low_latency.py#L1-L25
  role: implementation
- key: kimi-qs
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/getting_started/quickstart/zh.md#L20-L53
  locator: docs/getting_started/quickstart/zh.md#L20-L53
  role: reference
- key: kimi-sg-model-header
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/models/kimi_k3.py#L1-L8
  locator: python/sglang/srt/models/kimi_k3.py#L1-L8
  role: reference
- key: kimi-sg-model-classes
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/models/kimi_k3.py#L1972-L1973
  locator: python/sglang/srt/models/kimi_k3.py#L1972-L1973
  role: implementation
- key: kimi-sg-model-mla
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/models/kimi_k3.py#L2645-L2646
  locator: python/sglang/srt/models/kimi_k3.py#L2645-L2646
  role: implementation
- key: kimi-sg-model-wrapper
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/models/kimi_k3.py#L4020-L4021
  locator: python/sglang/srt/models/kimi_k3.py#L4020-L4021
  role: implementation
- key: kimi-sg-config
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/configs/kimi_k3.py#L87-L142
  locator: python/sglang/srt/configs/kimi_k3.py#L87-L142
  role: implementation
- key: kimi-sg-override
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/model_overrides/kimi_k3.py#L53-L248
  locator: python/sglang/srt/arg_groups/model_overrides/kimi_k3.py#L53-L248
  role: implementation
- key: kimi-sg-k31-override
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/model_overrides/kimi_k3.py#L251-L291
  locator: python/sglang/srt/arg_groups/model_overrides/kimi_k3.py#L251-L291
  role: implementation
- key: kimi-sg-kv-check
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/overrides.py#L1346-L1418
  locator: python/sglang/srt/arg_groups/overrides.py#L1346-L1418
  role: constraint
- key: kimi-sg-k31-dsa
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/overrides.py#L808-L843
  locator: python/sglang/srt/arg_groups/overrides.py#L808-L843
  role: constraint
- key: kimi-sg-radix
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/overrides.py#L349-L467
  locator: python/sglang/srt/arg_groups/overrides.py#L349-L467
  role: implementation
- key: kimi-sg-env-mcoplib
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/environ.py#L1031-L1035
  locator: python/sglang/srt/environ.py#L1031-L1035
  role: reference
- key: kimi-sg-env-humming
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/environ.py#L1151-L1153
  locator: python/sglang/srt/environ.py#L1151-L1153
  role: reference
- key: kimi-sg-env-shared
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/environ.py#L1383-L1386
  locator: python/sglang/srt/environ.py#L1383-L1386
  role: constraint
- key: kimi-sg-env-dsa-triton
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/environ.py#L1210-L1212
  locator: python/sglang/srt/environ.py#L1210-L1212
  role: reference
aliases:
- kimi-k3-vllm-metax-sglang
- Kimi-K3 静态约束
- Kimi-K3 INT8 KV
- Kimi-K3 DCP DSPARK
- Kimi-K3.1 源码接口与限制
platforms:
- unknown
- any
vendor: metax
hardware_binding: vendor_specific
claims:
- id: kimi-model-combo
  kind: doc
  section: 架构、版本与适用条件
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - kimi-sg-model-header
  - kimi-sg-model-classes
  - kimi-sg-model-mla
  - kimi-sg-model-wrapper
  - kimi-sg-config
  - kimi-v029-release-deps
  locator: python/sglang/srt/models/kimi_k3.py#L1-L8,L1972-L1973,L2645-L2646,L4020-L4021; python/sglang/srt/configs/kimi_k3.py#L87-L142; docs/release/0.29.0/zh.md#L18-L37
  note: 架构、版本与适用条件（固定 pin 静态记录，不是设备或性能结论）：模型 = Kimi-K3 多模态模型，KimiLinear 文本主干 + MoonViT3d vision tower，K3 特性含 Attention Residual（attn_res_block_size）、Latent MoE（routed_expert_hidden_size）、SiTU activation、MLA output gate（mla_use_output_gate）、Full-rank KDA gate（use_full_rank_gate）；入口类 KimiK3ForConditionalGeneration（MoonViT3d tower + KimiK3LinearForCausalLM）、KimiK31ForConditionalGeneration（KimiK3ForConditionalGeneration 子类）与 KimiK3LinearForCausalLM；KimiK3DeltaAttention 为 KDA attention（可选 full-rank gate）；KimiK3MLAAttention 继承 DeepseekV2AttentionMLA 并带 output gate（在 TP-local 空间、o_proj 前应用）。KimiK31Config 文档：Kimi-K3.1 = Kimi-K3 with DSA sparse attention on every MLA layer，若 text_config.dsa_config 非空则把 index_topk、index_n_heads、index_head_dim、index_topk_freq、index_skip_topk_offset 复制到顶层。框架/版本 = SGLang pin 1c1ca8ba（release/v0.5.22）包含上述模型/配置/override 源码接口；vLLM-MetaX pin 2b99eff7 仅有 kimi_k3 兼容禁用补丁，无本地 Kimi model owner（见 vLLM-MetaX 章节）；v0.29.0 文档线记录工具链 MACA 3.9.0.x / PyTorch 2.10.0+metax3.9.0.8 / mcoplib
    0.4.14+gf3794c4.maca3.9.0.31.torch2.10 / transformers >= 5.10.4。
- id: kimi-vllm-metax-patches
  kind: code
  section: vLLM-MetaX 侧：Kimi-K3 兼容禁用补丁
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - kimi-patch-init
  - kimi-patch-gemm
  - kimi-patch-lowlat
  - kimi-model-registry
  - kimi-supported
  - kimi-qs
  locator: vllm_metax/patch/models/kimi_k3/__init__.py#L1-L14; vllm_metax/patch/models/kimi_k3/disable_gemm_rs_ar.py#L1-L20; vllm_metax/patch/models/kimi_k3/disable_low_latency.py#L1-L25; vllm_metax/models/SPEC.md#L1-L27; docs/models/supported_models.md#L1-L106; docs/getting_started/quickstart/zh.md#L20-L53
  note: vLLM-MetaX pin 2b99eff7 的 kimi_k3 patch 入口 __init__.py 导入 disable_low_latency 与 disable_gemm_rs_ar；文件头标注 MetaX patch activation with vLLM 0.32.0（5df63a7203cd），reviewed 2026-11-04，并称其为 Kimi-K3 CUDA-only GEMM workarounds。disable_gemm_rs_ar.py：注释说明 Kimi-K3 GEMM-RS/AR 依赖 NVIDIA CuTe DSL 与 NVLink multicast，MACA 上在导入不支持内核前禁用 initializer，patch maybe_init_gemm_rs_ar 返回 False；受影响 vLLM 0.33.0（4ba787ec9959），移除条件是上游按 backend 能力门控或 MACA 有等价且已验证的 kernel/collective。disable_low_latency.py：禁用 NVIDIA-only low-latency GEMM table，注释明确设备能力匹配不足以证明支持 CuTe DSL/KDA 内核，返回 None 以保留现有 linear methods 与 projection-overlap 设置；受影响版本同为 vLLM 0.33.0（4ba787ec9959）。该 pin 的模型侧内容仅为这两个兼容禁用补丁，无本地 Kimi model owner/实现；quickstart 版本映射将 v0.29.0 对应 maca3.9.0.x/mcoplib 0.4.14，但该行镜像链接文字为 vllm-metax:0.28.0 而 package_name 为 0.29.0（文案笔误）。
- id: kimi-int8-kv-rules
  kind: code
  section: SGLang INT8 KV：后端组合与硬约束
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - kimi-sg-kv-check
  - kimi-sg-override
  locator: python/sglang/srt/arg_groups/overrides.py#L1346-L1418; python/sglang/srt/arg_groups/model_overrides/kimi_k3.py#L53-L83
  note: SGLang pin 1c1ca8ba 对 KimiK3ForConditionalGeneration 且 kv_cache_dtype=int8 的规则：_mla_kv_cache_dtype_checks 要求 attention_backends 满足 Triton prefill/decode，或 prefill in {flashinfer, flashmla} 且 decode == flashmla；否则 ValueError("Kimi-K3 INT8 KV cache requires Triton prefill/decode, or FlashInfer or FlashMLA prefill with FlashMLA decode.")。FlashMLA 路径要求 get_platform().is_maca，否则 ValueError("Kimi-K3 FlashMLA INT8 KV cache requires MACA.")。若同时开启 speculative decoding（flashmla_path）：prefill==flashmla 时要求 speculative_algorithm == DSPARK 且 ragged_verify_mode == STATIC，否则报错；verify_mode = "decode" if dcp_size > 1 and speculative_algorithm == DSPARK else "prefill"，speculative_attention_mode 必须匹配；speculative_draft_kv_cache_dtype 必须为 bf16/bfloat16；DSPARK draft attention backend 必须为 None/triton/flashinfer（使用 BF16 MHA 后端，不用 FlashMLA）。通用限制：dtype 必须为 auto/bfloat16/bf16；不支持 enable_deterministic_inference、--enable-unified-memory、--enable-kv-cache-sharding、host-tiered KV cache（enable_hierarchical_cache
    或 enable_lmcache）。model_overrides/kimi_k3.py：int8 + dcp_size == 1 + 未指定 attention backends 时，MACA 选 flashmla（否则 triton）作 prefill/decode，并在 flashmla 时设 flashinfer_mla_disable_ragged=True；已显式指定 (flashinfer,flashmla) 或 (flashmla,flashmla) 且 dcp_size==1 时只补 flashinfer_mla_disable_ragged=True。
- id: kimi-dcp-dspark
  kind: code
  section: DCP / DSPARK / prefill-cp 与 K3.1 限制
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - kimi-sg-override
  - kimi-sg-k31-override
  - kimi-sg-k31-dsa
  locator: python/sglang/srt/arg_groups/model_overrides/kimi_k3.py#L53-L291; python/sglang/srt/arg_groups/overrides.py#L808-L843
  note: KimiK3ForConditionalGeneration + kv_cache_dtype=int8 + dcp_size>1：要求 get_platform().is_maca 且 attention_backends_of(cfg) in {(None,None), ("flashinfer","flashmla"), ("flashmla","flashmla")}，否则 ValueError("Kimi-K3 INT8 DCP requires MACA and FlashMLA decode.")；speculative_algorithm 必须为 None 或 DSPARK，否则 ValueError("Kimi-K3 INT8 DCP only supports DSPARK speculation.")。Kimi-K3 设置 --enable-prefill-cp 直接 ValueError("Kimi-K3 does not support --enable-prefill-cp yet (Kimi-K3.1 does).")。任意 dcp_size>1 时：若 enable_symm_mem 打开则覆盖为 False（日志说明 decode graph 正确性问题）；若 speculative_algorithm == DSPARK 则要求 SGLANG_RAGGED_VERIFY_MODE=static，并把 speculative_attention_mode 设为 decode。DCP 分支按平台/后端分派：int8 时 prefill_backend 取用户值或 flashmla、decode=flashmla、flashinfer_mla_disable_ragged=True；MACA 上 decode backend 为 flashinfer 或 None 时（非 int8 路径）若同时 DSPARK 则 ValueError("Kimi-K3 DCP + DSPARK is not supported with the MetaX FlashInfer MLA backend.")，否则 prefill/decode 都设为 flashinfer；非 MACA 分支（如其它后端）不适用于 MACA。若 dcp_replicate_q_proj
    为 None 且 dcp_comm_backend in (a2a, fi_a2a) 则默认 True。KimiK31ForConditionalGeneration：--enable-unified-memory 直接 ValueError；dcp_size>1 时要求平台具备 FP8 index-K 与 FlashMLA 能力（错误信息写明 CUDA/MACA），且不支持 speculative decoding、PD disaggregation、HiCache、HiSparse、prefill CP；DCP 还要求 --dsa-topk-backend sgl-kernel 且 SGLANG_OPT_USE_TOPK_V2 与 SGLANG_DSA_FUSE_TOPK 打开；dcp_comm_backend 为 a2a/fi_a2a 时 dcp_replicate_q_proj 默认 True。K3.1 KV dtype 仅接受 auto/fp8_e4m3/bf16/bfloat16/int8，auto 解析为 fp8_e4m3；DSA backend 默认 flashmla_kv（get_platform().is_hip 为真时改用 triton），拒绝 --enable-hisparse。
- id: kimi-radix-env
  kind: code
  section: Mamba radix cache 与环境变量
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - kimi-sg-radix
  - kimi-sg-env-mcoplib
  - kimi-sg-env-humming
  - kimi-sg-env-shared
  - kimi-sg-env-dsa-triton
  locator: python/sglang/srt/arg_groups/overrides.py#L349-L467; python/sglang/srt/environ.py#L1031-L1035,L1151-L1153,L1210-L1212,L1383-L1386
  note: KimiK3ForConditionalGeneration 与 KimiK31ForConditionalGeneration 均在 _MAMBA_RADIX_CACHE_ARCHS 与 _MAMBA_EXTRA_BUFFER_ARCHS 中；extra buffer 注释说明 KDA 与 GDN 共享 MambaPool ping-pong 机制，需要 KDA backend 的 track-snapshot 写入（decode + extend）使 donated slots 在 prefix-cache restore 时持有真实状态。supports_mamba_cache_extra_buffer 在 get_platform().is_xpu 为真时返回 False，否则要求 view.linear_attn_backend == "triton"；auto 策略下若 (overlap 未禁用 或 page_size>1) 且支持 extra_buffer -> extra_buffer，否则 no_buffer + disable_overlap_schedule=True；disable_radix_cache 直接返回 {}。环境变量（均为 pin 1c1ca8ba 通用 MACA 配置，不是 Kimi 专有）：SGLANG_USE_MCOPLIB 默认 True（MACA sgl_kernel、FP8 quant、AWQ dequant 使用 mcoplib）；ENABLE_MACA_SGLANG_FUSED_MOE_MCTLASS_W4A16 默认 False；SGLANG_HUMMING_MACA_EXPERIMENTAL 默认 False（注释：启用 C600U W4A8 indexed MoE 后端）；SGLANG_ENABLE_SHARED_EXPERTS_MULTI_STREAM 默认 False（MACA 上 routed experts 不得覆盖 shared stream 消费的输入）；SGLANG_DSA_TRITON_FLASHMLA_KV 默认 False（注释：用 Triton 读取 packed DSA FP8/INT8 KV，而不是 MACA FlashMLA）。
- id: kimi-failures-gaps
  kind: doc
  section: 适用条件、限制与证据边界
  scope:
    platforms: unknown
  evidence:
  - kimi-supported
  - kimi-model-registry
  - kimi-patch-init
  - kimi-patch-gemm
  - kimi-patch-lowlat
  - kimi-sg-kv-check
  - kimi-sg-override
  - kimi-sg-k31-override
  - kimi-sg-k31-dsa
  - kimi-sg-radix
  locator: docs/models/supported_models.md#L1-L106; vllm_metax/models/SPEC.md#L1-L27; vllm_metax/patch/models/kimi_k3/__init__.py#L1-L14; vllm_metax/patch/models/kimi_k3/disable_gemm_rs_ar.py#L1-L20; vllm_metax/patch/models/kimi_k3/disable_low_latency.py#L1-L25; python/sglang/srt/arg_groups/overrides.py#L1346-L1418; python/sglang/srt/arg_groups/model_overrides/kimi_k3.py#L53-L291; python/sglang/srt/arg_groups/overrides.py#L808-L843,L349-L467
  note: 适用条件、限制与证据边界（静态来源）：(1) vLLM-MetaX pin 2b99eff7 只有 kimi_k3 的两个兼容禁用补丁（disable_low_latency、disable_gemm_rs_ar），无本地 Kimi 模型实现或 owner；受影响 vLLM 0.33.0，移除需上游按 backend 能力门控或 MACA 提供等价且已验证内核。(2) 与既有 cap-int8-kv.md（旧快照 dab23465）记录的“Kimi-K3 override 在 int8 KV 下拒绝 DCP”不同：pin 1c1ca8ba 的源码校验接受 int8 + DCP 输入，但要求 MACA + FlashMLA decode、attention backend 组合为 (None,None)/(flashinfer,flashmla)/(flashmla,flashmla)、spec 仅 None 或 DSPARK；这是代码接口条件，引用旧结论前需确认 pin。(3) INT8 非 DCP 未指定 backend 时，MACA 选 flashmla、其它平台选 triton；显式 backend 不满足 Triton 全路径或 FlashInfer/FlashMLA prefill + FlashMLA decode 会报 ValueError；FlashMLA 路径仅 MACA 允许；DCP+DSPARK 在 MACA 的 FlashInfer MLA backend 下直接不支持；Kimi-K3 不支持 prefill-cp。(4) Kimi-K3.1 在 dcp>1 时禁用 spec/PD/HiCache/HiSparse/prefill CP 并要求 sgl-kernel topk env；K3.1 auto KV 解析为 fp8_e4m3、DSA backend 默认 flashmla_kv（is_hip 时 triton）、拒绝 --enable-hisparse 与 --enable-unified-memory。(5) INT8 KV 下禁用 deterministic、unified memory、kv-cache-sharding、hierarchical/lmcache；draft KV 必须是 bf16/bfloat16；DSPARK
    draft 需 BF16 MHA backend。(6) 证据边界：全部为固定 pin 文档/代码静态阅读，无实机运行；源码接口条件不代表设备或性能结论。
- id: kimi-static-declaration
  kind: declaration
  section: 静态接口声明：SGLang 入口与解析条件
  scope:
    platforms: any
  evidence:
  - kimi-sg-model-header
  - kimi-sg-model-classes
  - kimi-sg-model-wrapper
  - kimi-sg-config
  - kimi-sg-kv-check
  - kimi-sg-override
  - kimi-sg-k31-override
  locator: python/sglang/srt/models/kimi_k3.py#L1-L8; python/sglang/srt/models/kimi_k3.py#L1972-L1973; python/sglang/srt/models/kimi_k3.py#L4020-L4021; python/sglang/srt/configs/kimi_k3.py#L87-L142; python/sglang/srt/arg_groups/overrides.py#L1346-L1418; python/sglang/srt/arg_groups/model_overrides/kimi_k3.py#L53-L248; python/sglang/srt/arg_groups/model_overrides/kimi_k3.py#L251-L291
  note: 固定来源的硬件无关静态接口声明：SGLang pin 1c1ca8ba 静态入口：python/sglang/srt/models/kimi_k3.py 定义 KimiK3ForConditionalGeneration、KimiK31ForConditionalGeneration、KimiK3LinearForCausalLM 类；python/sglang/srt/configs/kimi_k3.py 的 KimiK3Config 将 text_config.quantization_config 提升到顶层，KimiK31Config 在 text_config.dsa_config 非空时复制 index_topk、index_n_heads、index_head_dim、index_topk_freq、index_skip_topk_offset 到顶层配置。静态解析条件：overrides.py 的 _mla_kv_cache_dtype_checks 对 KimiK3ForConditionalGeneration + int8 要求 Triton prefill/decode，或 prefill 为 flashinfer/flashmla 且 decode 为 flashmla；model_overrides/kimi_k3.py 静态列出 INT8+DCP 的 backend 集合 {(None, None), ("flashinfer", "flashmla"), ("flashmla", "flashmla")} 与 spec 仅 None/DSPARK，并含 verify_mode = "decode" if dcp_size > 1 and speculative_algorithm == "DSPARK" else "prefill"；KimiK31ForConditionalGeneration 分支拒绝 --enable-unified-memory，DCP 分支要求 dsa_topk_backend == "sgl-kernel" 且 SGLANG_OPT_USE_TOPK_V2 与 SGLANG_DSA_FUSE_TOPK 打开；radix extra_buffer 条件为 linear_attn_backend ==
    "triton"（is_xpu 为真时返回 False）。本 claim 仅复述源码接口、条件和表达式，与硬件型号、设备能力和可运行性无关，不改变其余 claims 的 unknown 平台过滤或技术适用性。
---
## 架构、版本与适用条件

> **结论（静态分析边界）**：本卡只记录固定版本来源中可核查的源码接口、兼容补丁、版本约束与运行条件，不提供硬件可运行或性能承诺。vLLM-MetaX pin 2b99eff7 只有 `kimi_k3` 兼容禁用补丁、无本地 Kimi 模型实现/owner；SGLang pin 1c1ca8ba 含 Kimi-K3/K3.1 模型、config 与严格 INT8/DCP 规则；代码路径存在不等于设备可用性或性能结论。需要旧快照的 INT8 KV 门控与几何时，跳转 [INT8 主 KV cache（0522：几何、默认与模型门控）](../../sglang/capabilities/cap-int8-kv.md)（注意其 pin 为 dab23465，与本卡差异见反例）；需要 Kimi K2/K2.5 的上游 PR 演进与融合线索时，跳转 [Kimi 系模型上游优化历史](../optimizations/kimi-family-history.md)。

| 维度 | 固定来源接口 / 适用条件 |
|---|---|
| 模型与入口 | Kimi-K3 多模态（KimiLinear 文本主干 + MoonViT3d vision tower；Attention Residual、Latent MoE、SiTU、MLA output gate、full-rank KDA gate）；Kimi-K3.1 = Kimi-K3 with DSA sparse attention on every MLA layer；入口类 `KimiK3ForConditionalGeneration`、`KimiK31ForConditionalGeneration`、`KimiK3LinearForCausalLM` |
| 框架/代码版本 | SGLang pin `1c1ca8ba367ba7ff3032870c30fd197926164d1f`（release/v0.5.22）含 Kimi-K3/K3.1 模型、config、model_overrides 与 INT8/DCP 规则；vLLM-MetaX pin `2b99eff74caa80616ad5b9afd20502b34b194ed1`（master）含 `vllm_metax/patch/models/kimi_k3/` 兼容补丁；vLLM-MetaX 无本地 Kimi 模型实现/owner |
| 权重与量化条件 | SGLang config 可读取 `text_config.quantization_config`；INT8 KV 规则与 BF16 输入要求；具体 checkpoint/权重变体名称未在固定来源给出 |
| 并行与量化 | SGLang 支持 DCP 规则（见下），DCP+DSPARK、replicate Q proj 默认值、K3.1 token-sharded DCP 限制；K3.1 KV dtype 仅 auto/fp8_e4m3/bf16/bfloat16/int8（auto→fp8_e4m3） |
| 后端门控 | INT8：Triton prefill/decode 或 FlashInfer/FlashMLA prefill + FlashMLA decode；FlashMLA 路径要求 MACA；非 INT8/非 DCP 走通用分支（MACA 上 override 返回空） |

> **证据边界**：vLLM-MetaX 固定 pin 的 Kimi-K3 侧只有兼容禁用补丁；SGLang 规则基于 pin 1c1ca8ba，和既有 0522 capability 卡使用的旧快照 dab23465 存在行为差异（见反例）；全部为固定 pin 静态阅读，无实机运行或性能结论。

## 静态接口声明：SGLang 入口与解析条件

本节对应的 `kimi-static-declaration` claim 为 `kind: declaration`、`platforms: any`，只复述 SGLang 静态入口与解析条件；其余 claims 保持原有的 `platforms: unknown`、framework/branch 过滤与技术适用性，不因本节扩大。

- **SGLang 静态入口**：`python/sglang/srt/models/kimi_k3.py` 定义 `KimiK3ForConditionalGeneration`、`KimiK31ForConditionalGeneration`、`KimiK3LinearForCausalLM` 入口类；`python/sglang/srt/configs/kimi_k3.py` 的 `KimiK3Config` 会把 `text_config.quantization_config` 提升到顶层，`KimiK31Config` 在 `text_config.dsa_config` 非空时复制 `index_topk`、`index_n_heads`、`index_head_dim`、`index_topk_freq`、`index_skip_topk_offset` 到顶层配置。
- **SGLang 静态解析条件**：`overrides.py` 的 `_mla_kv_cache_dtype_checks` 对 `KimiK3ForConditionalGeneration` + int8 要求 backend 为 Triton prefill/decode，或 prefill 为 `flashinfer`/`flashmla` 且 decode 为 `flashmla`；`model_overrides/kimi_k3.py` 静态列出 INT8+DCP 允许的 backend 集合 `{(None, None), ("flashinfer", "flashmla"), ("flashmla", "flashmla")}` 与 spec 仅 `None`/`DSPARK`，含 `verify_mode = "decode" if dcp_size > 1 and speculative_algorithm == "DSPARK" else "prefill"` 的表达式；`KimiK31ForConditionalGeneration` 分支拒绝 `--enable-unified-memory`，DCP 分支要求 `dsa_topk_backend == "sgl-kernel"` 且两个 top-k env 打开；radix `extra_buffer` 条件为 `linear_attn_backend == "triton"`（`is_xpu` 为真时返回 False）。
- **边界**：以上只是源码接口/条件文本；不证明权重加载、设备能力、性能或可运行性。

## 模型架构与多模态实现

- **Kimi-K3 形态**（`python/sglang/srt/models/kimi_k3.py` 文件头）：Kimi-K3 是多模态模型，文本主干为 KimiLinear，视觉塔为 MoonViT3d；在 KimiLinear 基础上增加：
  - Attention Residual（`attn_res_block_size`）
  - Latent MoE（`routed_expert_hidden_size`）
  - SiTU activation
  - MLA output gate（`mla_use_output_gate`）
  - Full-rank KDA gate（`use_full_rank_gate`）
- **核心类**：
  - `KimiK3DeltaAttention`：KDA attention，可选 full-rank gate。
  - `KimiK3MLAAttention`：继承 `DeepseekV2AttentionMLA`，带 K3 output gate；docstring 注明 gate 在 TP-local 空间、`o_proj` 前应用。
  - `KimiK3ForConditionalGeneration`：K3 多模态 wrapper，MoonViT3d tower + `KimiK3LinearForCausalLM`。
  - `KimiK31ForConditionalGeneration`：继承 `KimiK3ForConditionalGeneration`。
  - `EntryClass` 还包含 `KimiK3LinearForCausalLM`。
- **Kimi-K3.1 配置**（`python/sglang/srt/configs/kimi_k3.py`）：
  - `KimiK3Config` 默认 `text_config=KimiLinearConfig()`、`vision_config=KimiK3VisionConfig()`；若 `text_config` 带 `quantization_config`，提升到顶层 `self.quantization_config`。
  - `KimiK31Config` 文档写明是 Kimi-K3 with DSA sparse attention on every MLA layer；若 `text_config.dsa_config` 非空，把 `index_topk`、`index_n_heads`、`index_head_dim`、`index_topk_freq`、`index_skip_topk_offset` 复制到顶层配置。

## vLLM-MetaX 侧：Kimi-K3 兼容禁用补丁

- **补丁激活**：`vllm_metax/patch/models/kimi_k3/__init__.py` 导入 `disable_low_latency` 与 `disable_gemm_rs_ar`。文件头标注：MetaX patch activation with **vLLM 0.32.0 (`5df63a7203cd`)**，reviewed 2026-11-04；注释称其为“Kimi-K3 CUDA-only GEMM workarounds”。
- **禁用 GEMM-RS/AR 初始化**：`disable_gemm_rs_ar.py` 注释说明 Kimi-K3 的 GEMM-RS/AR 依赖 NVIDIA CuTe DSL 与 NVLink multicast，MACA 上在导入不支持的内核前禁用 initializer；受影响 **vLLM 0.33.0 (`4ba787ec9959`)**；补丁把 `maybe_init_gemm_rs_ar(vllm_config, use_sequence_parallel)` 固定返回 `False`；移除条件为上游按 backend 能力门控或 MACA 提供等价且已验证的 kernel/collective。
- **禁用 low-latency GEMM 表**：`disable_low_latency.py` 注释说明该 low-latency 表为 NVIDIA-only；**仅设备能力匹配不足以证明其上 CuTe DSL/KDA 内核可用**；补丁把 `_low_latency_table()` 固定返回 `None`，从而保留现有 linear methods 与 projection-overlap 设置，不在权重加载时安装外部计划；受影响 **vLLM 0.33.0 (`4ba787ec9959`)**；移除条件为上游按真实 backend 能力门控或 MACA 提供等价且已验证低延迟内核。
- **适用边界**：`vllm_metax/models/SPEC.md` 的 v0.34.0 registry 表无 Kimi owner；vLLM-MetaX pin 2b99eff7 只有上述两个兼容禁用补丁，不含 Kimi 模型实现；`docs/models/supported_models.md` 中没有任何 Kimi 行。固定来源不含 Kimi-K3 在 vLLM-MetaX 上的启动示例或发布镜像。

## SGLang INT8 KV：后端组合与硬约束

SGLang pin `1c1ca8ba` 对 `KimiK3ForConditionalGeneration` 且 `kv_cache_dtype == "int8"` 执行两条路径的校验：

1. **`_mla_kv_cache_dtype_checks`**（`overrides.py`）：
   - 允许的 attention 后端组合：
     - `triton` prefill 与 decode（`prefill_backend == decode_backend == "triton"`）；
     - 或 prefill 为 `flashinfer`/`flashmla`，decode 为 `flashmla`。
   - 不满足时报错：`Kimi-K3 INT8 KV cache requires Triton prefill/decode, or FlashInfer or FlashMLA prefill with FlashMLA decode.`
   - **FlashMLA 路径要求 MACA**：`get_platform().is_maca` 为 False 时触发 ValueError `Kimi-K3 FlashMLA INT8 KV cache requires MACA.`。
   - **投机解码叠加约束**（FlashMLA 路径下）：
     - 若 prefill 为 `flashmla`：要求 `speculative_algorithm == "DSPARK"` 且 `SGLANG_RAGGED_VERIFY_MODE=static`，否则 ValueError；
     - `verify_mode = "decode"` if `dcp_size > 1 and speculative_algorithm == "DSPARK"` else `"prefill"`；`speculative_attention_mode` 必须等于该值，否则 ValueError；
     - `--speculative-draft-kv-cache-dtype` 必须为 `bf16`/`bfloat16`，否则 ValueError；
     - DSPARK draft attention backend 必须为 None/`triton`/`flashinfer`（即 BF16 MHA 后端，不能是 FlashMLA），否则 ValueError。
   - **通用禁止项**：模型 dtype 必须为 `auto`/`bfloat16`/`bf16`；INT8 KV 不支持 deterministic inference、`--enable-unified-memory`、`--enable-kv-cache-sharding`、host-tiered KV（`enable_hierarchical_cache` 或 `enable_lmcache`）。
2. **`model_overrides/kimi_k3.py` 的默认与补全**：
   - `kv_cache_dtype == "int8"` 且 `dcp_size == 1` 且用户未指定 attention backend 时：MACA 选 `flashmla`（其它平台选 `triton`）作为 prefill/decode；若选 `flashmla`，补 `flashinfer_mla_disable_ragged=True`。
   - `dcp_size == 1` 且显式指定 `("flashinfer","flashmla")` 或 `("flashmla","flashmla")` 时，只补 `flashinfer_mla_disable_ragged=True`。
   - 反例：若只设置其中一个 backend 或不满足上述组合，最终 `_mla_kv_cache_dtype_checks` 仍会报错；在非 MACA 平台使用 FlashMLA INT8 会直接报 MACA 要求。

## DCP / DSPARK / prefill-cp 与 K3.1 限制

- **Kimi-K3 INT8 + DCP（`dcp_size > 1`）**：
  - 要求 `get_platform().is_maca` 且 `attention_backends_of(cfg)` 属于 `(None, None)`、`("flashinfer","flashmla")`、`("flashmla","flashmla")`，否则 ValueError `Kimi-K3 INT8 DCP requires MACA and FlashMLA decode.`
  - `speculative_algorithm` 必须为 `None` 或 `DSPARK`，否则 ValueError `Kimi-K3 INT8 DCP only supports DSPARK speculation.`
- **Kimi-K3 prefill-cp**：设置 `--enable-prefill-cp` 直接 ValueError `Kimi-K3 does not support --enable-prefill-cp yet (Kimi-K3.1 does).`
- **通用 DCP 分支（任意 kv dtype）**：
  - 若 `--enable-symm-mem` 打开，override 将其置 False（日志：decode graph 正确性问题）。
  - 若 `speculative_algorithm == "DSPARK"`：要求 `SGLANG_RAGGED_VERIFY_MODE=static`，否则 ValueError；并把 `speculative_attention_mode` 设为 `"decode"`。
  - `kv_cache_dtype == "int8"` 时：`prefill_attention_backend = prefill_backend or "flashmla"`，`decode_attention_backend = "flashmla"`，`flashinfer_mla_disable_ragged=True`。
  - 非 int8 且 decode backend 为 `flashinfer` 或 None、平台为 MACA 时：若同时 `DSPARK` 则 ValueError `Kimi-K3 DCP + DSPARK is not supported with the MetaX FlashInfer MLA backend.`；否则 prefill/decode 都设为 `flashinfer`。
  - 若 `dcp_replicate_q_proj is None` 且 `dcp_comm_backend in ("a2a", "fi_a2a")`，默认设为 True。
- **Kimi-K3.1（`KimiK31ForConditionalGeneration`）**：
  - `--enable-unified-memory` 直接 ValueError（Kimi-K3.1 尚不支持）。
  - `dcp_size > 1` 时：要求平台具备 FP8 index-K 与 FlashMLA（错误信息写“CUDA/MACA FP8 index-K and FlashMLA”）；不支持 speculative decoding、PD disaggregation、HiCache、HiSparse、prefill CP（任一开启即 ValueError）。
  - DCP 还要求 `--dsa-topk-backend sgl-kernel` 且 `SGLANG_OPT_USE_TOPK_V2` 与 `SGLANG_DSA_FUSE_TOPK` 均打开，否则 ValueError。
  - `dcp_comm_backend in ("a2a","fi_a2a")` 时 `dcp_replicate_q_proj` 默认 True。
  - KV dtype 仅接受 `auto`/`fp8_e4m3`/`bf16`/`bfloat16`/`int8`，`auto` 解析为 `fp8_e4m3`。
  - DSA backend 默认 `flashmla_kv`（`get_platform().is_hip` 为真时改用 `triton`），并要求用户显式设置也匹配；`--enable-hisparse` 直接 ValueError（尚不支持）。

## Mamba radix cache 与环境变量

- **radix cache 集合**：`KimiK3ForConditionalGeneration` 与 `KimiK31ForConditionalGeneration` 都在 `_MAMBA_RADIX_CACHE_ARCHS` 与 `_MAMBA_EXTRA_BUFFER_ARCHS` 中；extra buffer 注释说明这是 KDA-based（与 GDN 共享 MambaPool ping-pong 机制），需要 KDA backend 在 decode 与 extend 时写 track-snapshot，使 donated slots 在 prefix-cache restore 时保存真实状态。
- **extra_buffer 门控**：`supports_mamba_cache_extra_buffer` 在 `get_platform().is_xpu` 为真时返回 False，否则返回 `view.linear_attn_backend == "triton"`。
- **auto 策略**：`mamba_radix_cache_strategy == "auto"` 时，若（overlap 未禁用 或 `page_size > 1`）且支持 extra_buffer → `extra_buffer`；否则 → `no_buffer` 且 `disable_overlap_schedule=True`；`disable_radix_cache` 为真时直接返回 `{}`。
- **相关环境变量**（pin 1c1ca8ba 的通用 MACA 配置，不是 Kimi 专有支持声明）：
  - `SGLANG_USE_MCOPLIB` 默认 `True`：MACA 的 sgl_kernel、FP8 quantization、AWQ dequantization 使用 mcoplib。
  - `ENABLE_MACA_SGLANG_FUSED_MOE_MCTLASS_W4A16` 默认 `False`。
  - `SGLANG_HUMMING_MACA_EXPERIMENTAL` 默认 `False`：注释为启用 C600U 的 W4A8 indexed MoE 后端（平台级，不构成 Kimi-K3 支持证据）。
  - `SGLANG_ENABLE_SHARED_EXPERTS_MULTI_STREAM` 默认 `False`：注释说明在 MACA 上 routed experts 不得覆盖 shared stream 消费的输入。
  - `SGLANG_DSA_TRITON_FLASHMLA_KV` 默认 `False`：注释说明用 Triton 读取 packed DSA FP8/INT8 KV，而不是 MACA FlashMLA。

## 适用条件、限制与证据边界

- **补丁与实现边界**：vLLM-MetaX pin 2b99eff7 只有 `kimi_k3` 的两个禁用补丁，无 Kimi 模型实现/owner；`docs/models/supported_models.md` 无 Kimi 行，`models/SPEC.md` v0.34 registry 无 Kimi owner；不能据此宣称 vLLM-MetaX 上已有 Kimi-K3 可运行实现。
- **源码接口与平台条件**：SGLang pin 的 `is_maca`/`is_hip`/`is_xpu`、INT8/DCP/FlashMLA 校验错误信息中的 MACA 字样是代码分支/校验条件；`SGLANG_HUMMING_MACA_EXPERIMENTAL` 的 C600U 注释是通用平台级 env 说明；这些不是逐 SKU 验证记录。
- **快照差异反例**：既有 `cap-int8-kv.md` 基于旧快照 `dab23465`，记录“Kimi-K3 override 在 int8 KV 下拒绝 DCP”；本卡基于 pin `1c1ca8ba`，该 pin 的源码校验不拒绝 int8 + DCP 组合（仍要求 MACA + FlashMLA decode）、特定 backend 组合、spec 仅 None/DSPARK；这是代码接口条件。引用旧结论前必须先确认 pin。
- **INT8 组合反例**：
  - 非 DCP、未指定 backend 时 MACA 选 `flashmla`、其它平台选 `triton`；显式 backend 必须满足 Triton 全路径或 FlashInfer/FlashMLA prefill + FlashMLA decode，否则 ValueError。
  - FlashMLA INT8 只在 MACA 允许；在其它平台使用会报错。
  - DCP+DSPARK 在 MACA 的 FlashInfer MLA backend 下不支持；DCP+DSPARK 还要求 `SGLANG_RAGGED_VERIFY_MODE=static` 且 `speculative_attention_mode` 匹配；draft KV 必须是 bf16/bfloat16；DSPARK draft 不能使用 FlashMLA。
  - INT8 KV 下 deterministic、unified memory、kv-cache-sharding、hierarchical/lmcache、非 BF16 输入均禁止。
- **K3.1 反例**：K3.1 的 DCP 与 K3 不同，DCP 下禁用 speculative/PD/HiCache/HiSparse/prefill CP，并要求 `--dsa-topk-backend sgl-kernel` 与两个 env；K3.1 不支持 `--enable-unified-memory` 与 `--enable-hisparse`；K3.1 KV dtype 不含 fp8_e5m2 等；K3.1 auto→fp8_e4m3、DSA backend 默认 `flashmla_kv`（`is_hip` 时 `triton`）。
- **证据边界**：全部为固定 pin 的文档/代码静态阅读，无实机运行；SGLang 规则来自配置解析与校验逻辑，不能替代权重加载、attention kernel 与性能验证；本卡不据此推断设备支持或性能。

## 相关卡

- [Kimi 系模型上游优化历史](../optimizations/kimi-family-history.md)
- [模型 PR 优化历史知识库总览](../concepts/model-pr-optimization-history.md)
- [vLLM-MetaX 参数覆盖与源码判读速查](../../vllm/guides/model-support-and-overrides.md)
- [INT8 主 KV cache（0522：几何、默认与模型门控）](../../sglang/capabilities/cap-int8-kv.md)
- [W4A8 LL 量化能力（0522）](../../sglang/capabilities/cap-w4a8-ll.md)
- [模型资产获取工具链与参数量估算（固定源仓静态分析）](../../shared/guides/model-download-tools-and-param-estimate.md)
