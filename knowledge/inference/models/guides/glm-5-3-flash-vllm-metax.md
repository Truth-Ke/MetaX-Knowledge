---
type: Guide
title: GLM 模型源码规格与静态接口（vLLM-MetaX v0.29.0 / SGLang 0522）
description: Glm5Next 在 vLLM-MetaX master pin 的 SPEC 规格契约、W8A8/INT8 权重与 K-pool 稀疏缓存布局、mHC/PP/MTP 执行约束，以及 SGLang 0522 的 DSA 后端/INT8 KV 门控、Mamba radix cache 与环境变量适用条件；仅固定 pin 静态证据，不代表设备或性能结论。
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
updated_at: '2026-12-24'
sources:
- key: glm-spec-identity
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/glm5next/SPEC.md#L1-L11
  locator: vllm_metax/models/glm5next/SPEC.md#L1-L11
  role: primary
- key: glm-spec-diff
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/glm5next/SPEC.md#L13-L29
  locator: vllm_metax/models/glm5next/SPEC.md#L13-L29
  role: reference
- key: glm-spec-deps
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/glm5next/SPEC.md#L31-L43
  locator: vllm_metax/models/glm5next/SPEC.md#L31-L43
  role: reference
- key: glm-spec-weights
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/glm5next/SPEC.md#L45-L52
  locator: vllm_metax/models/glm5next/SPEC.md#L45-L52
  role: constraint
- key: glm-spec-cache
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/glm5next/SPEC.md#L54-L83
  locator: vllm_metax/models/glm5next/SPEC.md#L54-L83
  role: primary
- key: glm-spec-contracts
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/glm5next/SPEC.md#L85-L97
  locator: vllm_metax/models/glm5next/SPEC.md#L85-L97
  role: constraint
- key: glm-spec-porting
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/glm5next/SPEC.md#L99-L116
  locator: vllm_metax/models/glm5next/SPEC.md#L99-L116
  role: constraint
- key: glm-model-registry
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/SPEC.md#L1-L27
  locator: vllm_metax/models/SPEC.md#L1-L27
  role: reference
- key: glm-v029-release
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/release/0.29.0/zh.md#L1-L74
  locator: docs/release/0.29.0/zh.md#L1-L74
  role: reference
- key: glm-v029-quickstart
  snapshot: vllm-metax-2b99eff7-models
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/getting_started/quickstart/zh.md#L20-L53
  locator: docs/getting_started/quickstart/zh.md#L20-L53
  role: reference
- key: glm-sg-radix
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/overrides.py#L349-L467
  locator: python/sglang/srt/arg_groups/overrides.py#L349-L467
  role: implementation
- key: glm-sg-dsa-dtype
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/overrides.py#L470-L534
  locator: python/sglang/srt/arg_groups/overrides.py#L470-L534
  role: implementation
- key: glm-sg-dsa-resolve
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/overrides.py#L558-L792
  locator: python/sglang/srt/arg_groups/overrides.py#L558-L792
  role: implementation
- key: glm-sg-kv-check
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/overrides.py#L1331-L1344
  locator: python/sglang/srt/arg_groups/overrides.py#L1331-L1344
  role: constraint
- key: glm-sg-env-mcoplib
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/environ.py#L1031-L1035
  locator: python/sglang/srt/environ.py#L1031-L1035
  role: reference
- key: glm-sg-env-nextn
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/environ.py#L1125-L1128
  locator: python/sglang/srt/environ.py#L1125-L1128
  role: reference
- key: glm-sg-env-shared
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/environ.py#L1383-L1386
  locator: python/sglang/srt/environ.py#L1383-L1386
  role: constraint
- key: glm-sg-model-swiglu
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/models/glm5_next.py#L156-L160
  locator: python/sglang/srt/models/glm5_next.py#L156-L160
  role: implementation
- key: glm-sg-model-hadamard
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/models/glm5_next.py#L1071-L1084
  locator: python/sglang/srt/models/glm5_next.py#L1071-L1084
  role: implementation
- key: glm-sg-model-env
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/models/glm5_next.py#L1290-L1300
  locator: python/sglang/srt/models/glm5_next.py#L1290-L1300
  role: implementation
- key: glm-sg-glm4-moe
  snapshot: sglang-metax-1c1ca8ba-models
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/arg_groups/model_overrides/glm4_moe.py#L15-L47
  locator: python/sglang/srt/arg_groups/model_overrides/glm4_moe.py#L15-L47
  role: implementation
aliases:
- glm-5-3-flash-vllm-metax
- GLM-5.3-Flash 规格约束
- Glm5Next MetaX
- GLM-5.3-Flash INT8 KV
- GLM-5.3-Flash W8A8
platforms:
- unknown
- any
vendor: metax
hardware_binding: vendor_specific
claims:
- id: glm-combo-fields
  kind: doc
  section: 版本与规格契约
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - glm-spec-identity
  - glm-spec-deps
  - glm-spec-weights
  - glm-model-registry
  - glm-v029-release
  - glm-v029-quickstart
  locator: vllm_metax/models/glm5next/SPEC.md#L1-L11,L31-L52; vllm_metax/models/SPEC.md#L1-L27; docs/release/0.29.0/zh.md#L1-L74; docs/getting_started/quickstart/zh.md#L20-L53
  note: 版本与规格契约（固定 pin 静态记载，不是设备或性能结论）：模型 = GLM-5.3-Flash / Glm5Next 系列，SPEC 注册架构 Glm5NextForCausalLM、Glm5NextForConditionalGeneration、Glm5NextMTPModel，范围含文本主干、vision tower/processor、KDA hybrid attention、K-pool sparse indexer、MTP、mHC。代码/版本 = vLLM-MetaX master pin 2b99eff7 的 vllm_metax/models/glm5next/SPEC.md 明确 target vLLM v0.34.0（62d4bc3c7e33b1b6c906e233e6af2d3506c482ca），prior v0.33.0（4ba787ec9959e566d3b587a796dff07673324da5）；vllm_metax/models/SPEC.md 的 v0.34 registry 表列 Glm5NextForCausalLM/Glm5NextForConditionalGeneration/Glm5NextMTPModel -> vllm_metax.models.glm5next。v0.29.0 文档线（MACA 3.9.0.x / PyTorch 2.10.0+metax3.9.0.8 / mcoplib 0.4.14+gf3794c4.maca3.9.0.31.torch2.10）与 SPEC target 分属不同版本线，不能把 SPEC 当作 v0.29.0 运行行为。权重变体 = SPEC 记载 W8A8 compressed-tensors（static channelwise weights + dynamic tokenwise activations）与 BF16/INT8；SPEC 文档写 Use BF16/INT8 on C500（规格声明）；并行 = SPEC 记载 PP 的 mHC 残差流形状契约，MegaMoE 分支需 EP、TP=1 及其 block-scale loader；量化/后端见后续章节。
- id: glm-weights-quant
  kind: doc
  section: 权重、量化与 C500 规格声明
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - glm-spec-weights
  - glm-spec-diff
  - glm-spec-porting
  locator: vllm_metax/models/glm5next/SPEC.md#L13-L29,L45-L52,L99-L116
  note: SPEC §4：W8A8 checkpoint 路径使用 compressed-tensors static channelwise 权重与 dynamic tokenwise 激活；保留 fused routing、shared experts、KDA convolution/state 映射、multimodal projection、checkpoint 名称与 post-load repacking；SPEC 文档写“Use BF16/INT8 on C500”（规格声明，非实测/发布支持），FP8/FP4 分支需要匹配 kernel 及支持其 cache/activation 格式。§2 差异矩阵：K-pool index cache 在 MACA 默认解析为 INT8，也允许 BF16 或设备支持的 FP8，并绑定匹配 cache backend 与 tail writer；W8A8 启用 static symmetric channelwise INT8 权重 + dynamic symmetric tokenwise INT8 激活，INT8 目标权重与 scales 交给常规量化 loader；prefill 解包 unscaled query tuple，拒绝该后端上的 scaled MXFP4 tuple，并先舍入 BF16 logits 再交给 MetaX top-k。§7：SPEC 写 C500 使用常规 MACA W8A8 experts；上游 MegaMoE 分支需要兼容后端、EP、TP=1 及自己的 block-scale loader；复用已加载 INT8 权重并保留 checkpoint scales，加载后构建/刷新 FP32 head-gate derived tensor 再供 indexer 使用。
- id: glm-kpool-cache
  kind: doc
  section: K-pool 稀疏索引器与缓存契约
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - glm-spec-cache
  - glm-spec-diff
  - glm-spec-porting
  locator: vllm_metax/models/glm5next/SPEC.md#L13-L29,L54-L83,L99-L116
  note: Sparse K-pool pages：所有 128-byte INT8 quantized rows 存放于 page 前部，每行一个 FP32 scale 存于 value 区域之后；row 即 pool slot（以 stored-state 为单位）。一个 pool 为 index_kpool 个连续 token keys；INT8 路径先做 Hadamard-128 rotation，materialize BF16，再用 symmetric INT8 round-half-away-from-zero。BF16 query 路径使用与 pooled keys 相同的 normalized Hadamard-128 basis 且不带 scale；真实 BF16/INT8 cache 的 dtype 检查在 profiling 分配 typed workspace 后执行（profiling 初始看到 BF16 placeholder）。不完整 tail 存在 BF16 cache [num_blocks, 2, ring_size, 128]，keys 与 gate scores 分平面；ring 至少容纳一个 pool 加 speculative tokens，向上取整到 2 的幂个 pool；token tail slot = block * ring_size + pos % ring_size，pool completion 使用 pos % index_kpool，主 KV pages 使用 allocator block stride。GLM-5.3 样例 top-k buffer width = round_up(2048 + 4 - 1, 128) == 2176，元素 int32，decode 在逻辑 top-k history 后保留 kpool-1 tail columns。block table/physical slot/cache position 使用 stored pool 单位，主 KV 使用 token 单位，仅在文档化 attention 边界展开。MACA kernel pages 存 64 stored states；kpool=4 时 indexer 每 kernel page 声明 256 token
    positions 以匹配 native INT8 paged MQA kernel。flat BF16 sparse MLA prefill kernel 的 masked indices 可能加载 KV row zero，paged-cache 路径在调用前清除保留行避免 NaN。
- id: glm-execution-contracts
  kind: doc
  section: 执行契约：mHC、PP、MTP 与并行
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - glm-spec-contracts
  - glm-spec-porting
  - glm-spec-diff
  locator: vllm_metax/models/glm5next/SPEC.md#L13-L29,L85-L97,L99-L116
  note: 保留 KDA recurrent state、mHC post/pre fusion、multimodal tower projection、shared-expert routing、MTP iteration 行为。PP 边界：完成最后一层 deferred mHC post 操作并发送 [tokens, hc_mult, hidden_size] residual stream，接收端以 standalone mHC pre 开始；非 mHC 模型及 layer 0 之前或 final contraction 之后的边界发送 [tokens, hidden_size]；PP transport 前先 gather sequence-parallel shards，下一 stage 再按完整 token 轴分片。MTP 使用相同 sparse top-k buffer 契约与 cache-position 单位；sequence/context-parallel exchange 在 top-k exchange 前预留 transient rows，并使用 cache_interleave_size / index_kpool 作为 pool 单位。移植配方：KDA merged QKV convolution 与 parameter shard loader 一起移植，保留 MACA Triton prefill 路径及 L2 normalization warmup；tail ring 按 pool size 与 speculative width 分配并对 BF16/INT8 writer 传同一 ring size；graph decode 把 padded tokens 放入 disposable request row；ShardQ prefill 用相同 token indices 收集 Q、scales、weights、positions；MTP 注册与 expert-prefix 选择与父模型对齐。
- id: glm-sglang-overrides
  kind: code
  section: SGLang 配置解析：DSA 后端与 INT8 KV 门控
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - glm-sg-dsa-dtype
  - glm-sg-dsa-resolve
  - glm-sg-kv-check
  locator: python/sglang/srt/arg_groups/overrides.py#L470-L534,L558-L792,L1331-L1344
  note: SGLang pin 1c1ca8ba（release/v0.5.22）：glm53_flash_int8 = (view.kv_cache_dtype == "int8" and model_arch == "Glm5NextForConditionalGeneration")。_check_dsa_backend_constraints：kv_cache_dtype=int8 时允许集合为 {flashmla_sparse, flashmla_kv}，仅 allow_tilelang_int8（即 GLM-5.3-Flash）才加入 tilelang；不匹配时错误提示 GLM-5.3-Flash 需 TileLang，否则需 flashmla_sparse/flashmla_kv。_dsa_split_backend_resolution 仅对架构集合 _DEEPSEEK_FAMILY_ARCHS（含 Glm5NextForConditionalGeneration）且 is_deepseek_dsa(hf_config) 为真时进入。GLM-5.3 分支：glm53_flash_int8 为真时把未显式设置的 dsa_prefill_backend/dsa_decode_backend 设为 tilelang/tilelang；随后对 is_maca() 且非 glm53_flash_int8 时未显式设置的后端字段改写为 prefill=flashmla_sparse、decode=flashmla_kv（不覆盖用户显式值）；_mla_kv_cache_dtype_checks 要求 Glm5NextForConditionalGeneration + kv_cache_dtype=int8 必须 (dsa_prefill_backend, dsa_decode_backend) == ("tilelang", "tilelang")，否则 ValueError("GLM-5.3-Flash INT8 KV requires TileLang prefill and decode")。_dsa_kv_cache_dtype_default：auto 在 device major >=10 且无 learnable sink 时解析为 fp8_e4m3，否则
    bfloat16；允许 bfloat16/fp8_e4m3/int8；learnable sink 强制 bfloat16；显式指定 dsa backend 但 kv_cache_dtype 仍为 auto 会告警，建议显式设置。反例：若用户给 GLM-5.3-Flash int8 显式指定非 tilelang 的 DSA backend，最终校验会报错；若 kv dtype 不是 int8，则 MACA 默认回到 flashmla_sparse/flashmla_kv。
- id: glm-sglang-radix
  kind: code
  section: SGLang Mamba radix cache 与模型实现细节
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - glm-sg-radix
  - glm-sg-model-swiglu
  - glm-sg-model-hadamard
  - glm-sg-model-env
  locator: python/sglang/srt/arg_groups/overrides.py#L349-L467; python/sglang/srt/models/glm5_next.py#L156-L160,L1071-L1084,L1290-L1300
  note: Glm5NextForConditionalGeneration 在 _MAMBA_RADIX_CACHE_ARCHS 与 _MAMBA_EXTRA_BUFFER_ARCHS 中；supports_mamba_cache_extra_buffer 在 get_platform().is_xpu 为真时返回 False，否则返回 view.linear_attn_backend == "triton"。auto 策略：若 (overlap 未禁用 或 page_size > 1) 且支持 extra_buffer -> extra_buffer，否则 no_buffer + disable_overlap_schedule=True；disable_radix_cache 为真直接 {}。glm5_next.py：swiglu_clamped 对 gate 取 clamp(max=limit)，对 up 取 clamp(min=-limit, max=limit)；prenorm_hadamard_rotation 由 get_online_rotation_module_config 构造，仅在最后 PP rank 且配置存在时启用；Glm5NextForConditionalGeneration 从环境变量 MX_ENABLE_DEQUANT_BF16 决定 self.enable_dequant_bf16（设置即 True，否则 False）；use_dsa = is_deepseek_dsa(text_config)；且 fuse_qkv_a_proj 在非 encoder_only 且 q_lora_rank 存在时为 True。
- id: glm-sglang-env
  kind: code
  section: SGLang 环境变量与 GLM-4.5/4.6 相邻 override
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - glm-sg-env-mcoplib
  - glm-sg-env-nextn
  - glm-sg-env-shared
  - glm-sg-glm4-moe
  locator: python/sglang/srt/environ.py#L1031-L1035,L1125-L1128,L1383-L1386; python/sglang/srt/arg_groups/model_overrides/glm4_moe.py#L15-L47
  note: SGLang pin 1c1ca8ba 相关 env：SGLANG_USE_MCOPLIB 默认 True（MACA sgl_kernel、FP8 quantization、AWQ dequantization 使用 mcoplib）；SGLANG_GLM_NEXTN_MOE_PTPC 默认 False（加载时把 GLM NextN MTP draft layer 的 bf16 fused MoE cast 为 per-channel FP8）；SGLANG_ENABLE_SHARED_EXPERTS_MULTI_STREAM 默认 False，注释说明在 MACA 上 routed experts 不得覆盖 shared stream 消费的输入。model_overrides/glm4_moe.py 只注册给 Glm4MoeForCausalLM（GLM-4.5/4.6），不注册 Glm5Next：它无条件把 enable_tf32_matmul 设为 True 以提升 GLM4Moe gate GEMM（注释与日志），另仅在 get_platform().is_sm100 为真时按 quantization_config.quant_method 自动补 quantization，并在 quantization 为 modelopt_fp4/None、moe_a2a_backend == "none"、moe_runner_backend == "auto" 时把 moe_runner_backend 设为 "flashinfer_trtllm"；MACA 不满足 is_sm100 时仅 enable_tf32_matmul=True 生效。不要把 glm4_moe.py 的 TF32 或量化默认值套到 Glm5NextForConditionalGeneration。
- id: glm-failures-gaps
  kind: doc
  section: 限制、反例与证据边界
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - glm-spec-identity
  - glm-spec-weights
  - glm-spec-cache
  - glm-spec-contracts
  - glm-spec-porting
  - glm-v029-release
  - glm-sg-dsa-resolve
  - glm-sg-kv-check
  - glm-sg-radix
  locator: vllm_metax/models/glm5next/SPEC.md#L1-L116; docs/release/0.29.0/zh.md#L1-L74; python/sglang/srt/arg_groups/overrides.py#L558-L792,L1331-L1344
  note: 限制、反例与证据边界（静态来源）：(1) 版本线：SPEC target 是 vLLM v0.34.0（62d4bc3c），prior v0.33.0；v0.29.0 文档线（MACA 3.9.0.x）与 Glm5Next SPEC 分属不同版本，固定来源未提供两者兼容性运行验证，不能把 v0.29.0 工具链声称为 Glm5Next 已验证环境。(2) SPEC 文档写 Use BF16/INT8 on C500（规格声明）；固定来源不含 checkpoint 名称、权重文件、吞吐/延迟/精度数据。(3) kv_cache_dtype 必须精确为 int8 才命中 glm53_flash_int8 的 TileLang 前后端分支；显式非 tilelang DSA backend 会触发 ValueError；非 int8 在 MACA 默认 flashmla_sparse/flashmla_kv。(4) K-pool tail ring/top-k width 2176 依赖 index_kpool=4 与样例参数；SPEC 自身要求 incomplete tail mandatory，且 profiling 初始 BF16 placeholder 会导致 dtype 检查时机延后。(5) MegaMoE 需要 EP、TP=1 与 block-scale loader，不能与常规 MACA W8A8 experts 混用；PP 边界必须按 mHC/hc_mult 与非 mHC 形状分别传递并先 gather sequence-parallel shards。(6) SGLang glm4_moe.py 的 enable_tf32_matmul=True 只属于 Glm4MoeForCausalLM（GLM-4.5/4.6），不是 Glm5Next 的默认值；SGLANG_ENABLE_SHARED_EXPERTS_MULTI_STREAM 在 MACA 注释下默认 False。(7) Glm5Next 的 radix extra_buffer 需要 linear_attn_backend == triton，否则 auto 策略退化为 no_buffer 并关闭 overlap schedule。(8) 证据边界：全部为固定 pin 文档/代码静态阅读，无实机运行或性能结论。
- id: glm-static-declaration
  kind: declaration
  section: 静态接口声明：SPEC 公式与 SGLang 入口
  scope:
    platforms: any
  evidence:
  - glm-spec-cache
  - glm-sg-dsa-dtype
  - glm-sg-dsa-resolve
  - glm-sg-kv-check
  - glm-sg-radix
  locator: vllm_metax/models/glm5next/SPEC.md#L54-L83; python/sglang/srt/arg_groups/overrides.py#L470-L534; python/sglang/srt/arg_groups/overrides.py#L558-L792; python/sglang/srt/arg_groups/overrides.py#L1331-L1344; python/sglang/srt/arg_groups/overrides.py#L349-L467
  note: 固定来源的硬件无关静态接口声明：vllm_metax/models/glm5next/SPEC.md 第 56–74 行给出 K-pool page 布局（前部 128-byte INT8 rows，value 区域后每行 1 个 FP32 scale）、tail slot 公式 block * ring_size + pos % ring_size、pool completion 公式 pos % index_kpool，以及 GLM-5.3 样例 round_up(2048 + 4 - 1, 128) == 2176（元素 int32，decode 在逻辑 top-k history 后保留 kpool-1 tail columns）。SGLang pin 1c1ca8ba 静态接口：overrides.py 定义 glm53_flash_int8 = (view.kv_cache_dtype == "int8" and model_arch == "Glm5NextForConditionalGeneration")；_check_dsa_backend_constraints 在 int8 时基础集合为 {flashmla_sparse, flashmla_kv}，仅 allow_tilelang_int8=True 加入 tilelang；_dsa_split_backend_resolution 在架构属于 _DEEPSEEK_FAMILY_ARCHS 且 is_deepseek_dsa(hf_config) 时进入，glm53_flash_int8 为真时把未显式设置的 prefill/decode 设为 tilelang；_mla_kv_cache_dtype_checks 要求该架构 int8 的 (dsa_prefill_backend, dsa_decode_backend) == ("tilelang", "tilelang")，否则抛出 ValueError("GLM-5.3-Flash INT8 KV requires TileLang prefill and decode")；_dsa_kv_cache_dtype_default 在 auto 下按 device major >= 10 且无 learnable sink
    取 fp8_e4m3，否则 bfloat16；radix supports_mamba_cache_extra_buffer 在 is_xpu 为真时返回 False，否则要求 view.linear_attn_backend == "triton"，auto 策略按 overlap/page_size 条件取 extra_buffer 或 no_buffer。本 claim 仅复述 SPEC 公式与源码静态接口/条件，与硬件型号、设备能力和可运行性无关，不改变其余 claims 的 unknown 平台过滤或技术适用性。
---
## 版本与规格契约

> **结论（静态分析边界）**：本卡只记录固定版本来源中可核查的规格契约、代码门控与适用条件，不提供硬件可运行或性能承诺。vLLM-MetaX master（目标上游 vLLM v0.34.0）的 Glm5Next SPEC/registry 与 SGLang pin 1c1ca8ba 的配置/模型代码给出规格契约（W8A8、K-pool、TileLang INT8、mHC/PP 等）；SPEC 是目标版本的设计/移植规格，不能当作 v0.29.0 发布线行为。需要从上游 PR 历史寻找 GLM 优化线索时，跳转 [GLM 系模型上游优化历史](../optimizations/glm-family-history.md)；需要核对 SGLang INT8 KV 的通用门控与缓存几何时，跳转 [INT8 主 KV cache（0522：几何、默认与模型门控）](../../sglang/capabilities/cap-int8-kv.md)（注意其快照 pin 与本文不同）。

关键事实分属两个固定 pin：vLLM-MetaX master `2b99eff74caa80616ad5b9afd20502b34b194ed1`（2026-12-04，含 v0.29.0 发布文档与 v0.34.0 目标的 Glm5Next SPEC/代码）与 SGLang `1c1ca8ba367ba7ff3032870c30fd197926164d1f`（release/v0.5.22）。

| 维度 | 固定来源规格 / 适用条件 |
|---|---|
| 模型与入口 | GLM-5.3-Flash / Glm5Next；SPEC 注册 `Glm5NextForCausalLM`、`Glm5NextForConditionalGeneration`、`Glm5NextMTPModel`；GLM-4.5/4.6 属于 `Glm4MoeForCausalLM` 的另一条实现线 |
| 框架/代码版本 | vLLM-MetaX `vllm_metax/models/glm5next/` 实现与 SPEC 针对 vLLM **v0.34.0**（`62d4bc3c…`），prior v0.33.0（`4ba787ec…`）；`vllm_metax/models/SPEC.md` 的 v0.34 registry 表列 Glm5Next owner；SGLang pin 1c1ca8ba 的 overrides 支持 `Glm5NextForConditionalGeneration`；v0.29.0 文档线与 SPEC target 分属不同版本线 |
| 权重与量化 | W8A8 compressed-tensors（static channelwise weights + dynamic tokenwise activations）；BF16/INT8；SPEC 文档写 `Use BF16/INT8 on C500`（规格声明）；INT8 K-pool 在 MACA 默认解析，允许 BF16 或设备支持 FP8；SGLang env `SGLANG_GLM_NEXTN_MOE_PTPC` 默认 False |
| 并行与执行 | PP 有 mHC 残差流形状契约（`hc_mult`）与 sequence-parallel shard gather 要求；MegaMoE 分支需 EP、TP=1 与 block-scale loader；C500 使用常规 MACA W8A8 experts（SPEC 规格声明） |
| 后端门控 | SGLang：GLM-5.3-Flash INT8 KV 要求 TileLang prefill+decode；非 INT8 的 MACA DSA 默认 `flashmla_sparse`/`flashmla_kv`；radix extra_buffer 需 `linear_attn_backend == "triton"` |

> **证据边界**：`vllm_metax/models/glm5next/SPEC.md` 是目标版本的设计/移植规格；全部内容来自固定 pin 的文档与源码静态阅读，无实机运行或性能结论。

## 静态接口声明：SPEC 公式与 SGLang 入口

本节对应的 `glm-static-declaration` claim 为 `kind: declaration`、`platforms: any`，只复述 SPEC 公式、SGLang 静态入口与解析条件；其余 claims 保持原有的 `platforms: unknown`、framework/commit/branch 过滤与技术适用性，不因本节扩大。

- **SPEC 静态公式**：`vllm_metax/models/glm5next/SPEC.md` 第 56–74 行给出 K-pool page 布局（前部 128-byte INT8 rows，value 区域后每行 1 个 FP32 scale）、tail slot 公式 `block * ring_size + pos % ring_size`、pool completion 公式 `pos % index_kpool`，以及 GLM-5.3 样例 `round_up(2048 + 4 - 1, 128) == 2176`（元素 `int32`，decode 在逻辑 top-k history 后保留 `kpool-1` tail columns）。
- **SGLang 静态入口与解析条件**：`overrides.py` 定义 `glm53_flash_int8 = (view.kv_cache_dtype == "int8" and model_arch == "Glm5NextForConditionalGeneration")`；`_check_dsa_backend_constraints` 在 int8 时基础集合为 `{flashmla_sparse, flashmla_kv}`，仅 `allow_tilelang_int8=True` 加入 `tilelang`；`_dsa_split_backend_resolution` 在架构属于 `_DEEPSEEK_FAMILY_ARCHS` 且 `is_deepseek_dsa(hf_config)` 时进入，`glm53_flash_int8` 为真时把未显式设置的 prefill/decode 设为 `tilelang`；`_mla_kv_cache_dtype_checks` 要求该架构 int8 的 `(dsa_prefill_backend, dsa_decode_backend) == ("tilelang", "tilelang")`，否则抛出 `ValueError("GLM-5.3-Flash INT8 KV requires TileLang prefill and decode")`；`_dsa_kv_cache_dtype_default` 在 auto 下按 `device major >= 10` 且无 learnable sink 取 `fp8_e4m3`，否则 `bfloat16`；radix `supports_mamba_cache_extra_buffer` 在 `is_xpu` 为真时返回 False，否则要求 `view.linear_attn_backend == "triton"`，auto 策略按 overlap/page_size 条件取 `extra_buffer` 或 `no_buffer`。
- **边界**：以上只是 SPEC 公式和源码静态接口/条件文本；不证明权重加载、设备能力、性能或可运行性。

## 权重、量化与 C500 规格声明

- **checkpoint 路径**：W8A8 使用 compressed-tensors static channelwise 权重 + dynamic tokenwise 激活；保留 fused routing、shared experts、KDA convolution/state 映射、multimodal projection、checkpoint 名称与 post-load repacking。
- **SKU 量化限定**：SPEC 写“Use BF16/INT8 on C500”（仅是规格声明，不是实测或发布支持）；FP8/FP4 分支需要匹配 kernel 以及支持其 cache/activation 格式。固定来源只点名 C500，c550/c600u 未提及，本卡不据此推断 SKU 支持。
- **K-pool 默认与量化细节**（SPEC §2 差异矩阵）：
  - MACA 将 K-pool index cache 默认解析为 **INT8**，同时允许 BF16 或设备支持的 FP8，并绑定匹配的 cache backend 与 tail writer。
  - W8A8 采用 static symmetric channelwise INT8 权重与 dynamic symmetric tokenwise INT8 激活；INT8 目标权重与 scales 交给常规量化 loader。
  - prefill 解包 unscaled query tuple，在该后端拒绝 scaled MXFP4 tuple，并先把请求的 BF16 logits 舍入，再以 FP32 送入 MetaX top-k。
- **移植约束**（SPEC §7）：C500 使用常规 MACA W8A8 experts；上游 MegaMoE 分支需要兼容后端、EP、TP=1 及其自己的 block-scale loader；复用已加载 INT8 权重并保留 checkpoint scales；加载后构建/刷新 FP32 head-gate derived tensor 再交给 indexer。

## K-pool 稀疏索引器与缓存契约

- **page 布局**：Sparse K-pool page 前部存所有 128-byte INT8 quantized rows，value 区域之后每行存一个 FP32 scale；row 即 pool slot（以 stored-state 为单位）。
- **pool 与量化算法**：一个 pool 是 `index_kpool` 个连续 token keys。INT8 路径先应用 **Hadamard-128 rotation**，materialize BF16，再采用 symmetric INT8 round-half-away-from-zero。BF16 query 路径使用与 pooled keys 相同的 normalized Hadamard-128 basis，但不带 scale。真实 BF16/INT8 cache 的 dtype 检查在 profiling 分配 typed workspace 后执行（profiling 初期看到 BF16 placeholder）。
- **不完整 tail 缓存**：tail 存于 BF16 cache `[num_blocks, 2, ring_size, 128]`，keys 与 gate scores 分两个平面；ring 至少容纳一个 pool 加 speculative tokens，并向上取整到 2 的幂个 pool。token 的 tail slot 为 `block * ring_size + pos % ring_size`；pool completion 仍用 `pos % index_kpool`；主 KV pages 使用 allocator 的 block stride。
- **GLM-5.3 样例 top-k 宽度**：`round_up(2048 + 4 - 1, 128) == 2176`，元素类型 `int32`；decode 在逻辑 top-k history 之后保留 `kpool - 1` 个 tail columns。
- **单位换算与页对齐**：compressed block tables、physical slot IDs、cache positions 使用 stored pool 单位，主 KV 使用 token 单位，只在文档化的 attention 边界展开。MACA kernel page 存 64 个 stored states；当 kpool=4 时，indexer 每个 kernel page 声明 256 个 token positions，使 hybrid KV block 对齐能选中匹配 native INT8 paged MQA kernel 的页。
- **保留行清零**：flat BF16 sparse MLA prefill kernel 的 masked indices 可能加载 KV row zero；paged-cache 路径在调用前清除该 reserved row，避免 masked load 把 NaN 引入 attention 输出。

## 执行契约：mHC、PP、MTP 与并行

- **保留项**：KDA recurrent state、mHC post/pre fusion、multimodal tower projection、shared-expert routing、MTP iteration 行为。
- **PP 边界**：在 pipeline 边界完成最后一层 deferred mHC post 操作，发送 `[tokens, hc_mult, hidden_size]` residual stream；接收端从 standalone mHC pre 开始。非 mHC 模型、layer 0 之前或 final contraction 之后发送 `[tokens, hidden_size]`。PP transport 前先 gather sequence-parallel shards，使下一 stage 能再按完整 token 轴分片。
- **MTP 与 CP/SP exchange**：MTP 使用相同 sparse top-k buffer 契约与 cache-position 单位；sequence/context-parallel exchange 在 top-k exchange 前预留 transient rows，并以 `cache_interleave_size / index_kpool` 为 pool 单位。
- **移植配方**：KDA merged QKV convolution 与 parameter shard loader 一起移植；保留 MACA Triton prefill 路径及其 L2 normalization warmup；使用本地 GLM-4.1V vision helpers 与 attention selector；预采样视频使用给定 frame indices 作为时间戳。tail ring 按 pool size 与 speculative width 分配，BF16 与 INT8 writer 传同一 `ring_size`；physical history 用 logical position mod ring size，压缩用 mod pool size；graph decode 把 padded tokens 放进 disposable request row；ShardQ prefill 用同一 token indices 收集 Q、scales、weights、positions。MTP 注册与 expert-prefix 选择需与父模型一致。

## SGLang 配置解析：DSA 后端与 INT8 KV 门控

SGLang pin `1c1ca8ba`（release/v0.5.22）的 `overrides.py` 对 GLM-5.3-Flash 的关键规则：

- **识别条件**：`glm53_flash_int8 = (view.kv_cache_dtype == "int8" and model_arch == "Glm5NextForConditionalGeneration")`。
- **DSA backend 允许集合**：`_check_dsa_backend_constraints` 在 `kv_cache_dtype == "int8"` 时基础允许 `{flashmla_sparse, flashmla_kv}`；只有 `allow_tilelang_int8=True`（即 GLM-5.3-Flash）才把 `tilelang` 加入集合。不匹配时错误信息区分“TileLang for GLM-5.3-Flash”和“flashmla_sparse or flashmla_kv”。
- **进入条件与默认解析流程** `_dsa_split_backend_resolution`：只有架构在 `_DEEPSEEK_FAMILY_ARCHS`（含 `Glm5NextForConditionalGeneration`）且 `is_deepseek_dsa(hf_config)` 为真时继续；
  - `glm53_flash_int8` 为真时，若用户未显式设置，把 `dsa_prefill_backend` 与 `dsa_decode_backend` 都设为 `tilelang`；
  - 对其它 int8 模型（非 GLM-5.3-Flash）默认 `flashmla_sparse` / `flashmla_kv`；
  - 对 `is_maca()` 且非 `glm53_flash_int8`，未显式设置的字段默认 prefill=`flashmla_sparse`、decode=`flashmla_kv`（不覆盖用户显式设置）；
  - 最后调用 `_check_dsa_backend_constraints(allow_tilelang_int8=glm53_flash_int8)` 校验。
- **强校验**：`_mla_kv_cache_dtype_checks` 在 `Glm5NextForConditionalGeneration` + `kv_cache_dtype == "int8"` 时要求 `(dsa_prefill_backend, dsa_decode_backend) == ("tilelang", "tilelang")`，否则 `ValueError("GLM-5.3-Flash INT8 KV requires TileLang prefill and decode")`。
- **KV dtype 默认**：`_dsa_kv_cache_dtype_default` 在 `auto` 时按 device capability（major >= 10 且无 learnable sink 取 `fp8_e4m3`，否则 `bfloat16`）解析；允许 `bfloat16`、`fp8_e4m3`、`int8`；learnable sink 强制 bfloat16。若用户指定了 `--dsa-prefill-backend`/`--dsa-decode-backend` 但 `kv_cache_dtype` 仍为 auto，会告警并建议显式设置 KV dtype。
- **反例**：
  - GLM-5.3-Flash int8 KV 下显式指定非 `tilelang` 的 DSA backend 会触发最终校验 ValueError；
  - 非 int8 KV 不会命中 `glm53_flash_int8`，MACA DSA 默认回到 `flashmla_sparse` / `flashmla_kv`；
  - 若上层同时设置 `enable_hisparse`，HiSparse 分支也调用同一约束检查并传入 `allow_tilelang_int8=glm53_flash_int8`，但 TileLang FP8 KV 与 HiSparse 的组合另有禁止规则（FP8 场景）。

## SGLang Mamba radix cache 与模型实现细节

- **radix cache 架构集合**：`Glm5NextForConditionalGeneration` 在 `_MAMBA_RADIX_CACHE_ARCHS` 与 `_MAMBA_EXTRA_BUFFER_ARCHS` 中。
- **extra_buffer 条件**：`supports_mamba_cache_extra_buffer` 在 `get_platform().is_xpu` 为真时返回 False，否则对命中架构返回 `view.linear_attn_backend == "triton"`。
- **auto 策略**：`mamba_radix_cache_strategy == "auto"` 时，若（overlap 未禁用 或 `page_size > 1`）且支持 extra_buffer → 设为 `extra_buffer`；否则设为 `no_buffer` 并 `disable_overlap_schedule=True`；`disable_radix_cache` 为真时直接返回 `{}`。
- **模型侧细节**（`python/sglang/srt/models/glm5_next.py`，pin 1c1ca8ba）：
  - `swiglu_clamped(y, limit)`：把 `y` 分成 gate/up，gate 取 `clamp(max=limit)`，up 取 `clamp(min=-limit, max=limit)`（带 `@torch.compile`）。
  - `prenorm_hadamard_rotation`：由 `get_online_rotation_module_config` 构造，仅在最后 PP rank 且配置非空时启用，否则为 None。
  - `Glm5NextForConditionalGeneration`：`self.enable_dequant_bf16 = True if os.getenv("MX_ENABLE_DEQUANT_BF16") else False`；`self.use_dsa = is_deepseek_dsa(text_config)`；`fuse_qkv_a_proj = (not encoder_only) and q_lora_rank is not None`。

## SGLang 环境变量与 GLM-4.5/4.6 相邻 override

- **环境变量**（pin 1c1ca8ba）：
  - `SGLANG_USE_MCOPLIB` 默认 `True`（MACA sgl_kernel、FP8 quantization、AWQ dequantization 使用 mcoplib）。
  - `SGLANG_GLM_NEXTN_MOE_PTPC` 默认 `False`：加载时把 GLM NextN MTP draft layer 的 bf16 fused MoE cast 为 per-channel FP8；开启前需明确量化精度与权重影响。
  - `SGLANG_ENABLE_SHARED_EXPERTS_MULTI_STREAM` 默认 `False`，注释说明在 MACA 上 routed experts 不得覆盖 shared stream 消费的输入。
- **GLM-4.5/4.6 的 `glm4_moe.py` override**（只注册 `Glm4MoeForCausalLM`，不是 Glm5Next）：
  - 无条件设置 `overrides["enable_tf32_matmul"] = True`，日志说明用于提升 GLM4Moe gate GEMM。
  - 仅在 `get_platform().is_sm100` 为真时：根据 `quantization_config.quant_method` 自动补 quantization，并在 quantization 为 `modelopt_fp4`/None、`moe_a2a_backend == "none"`、`moe_runner_backend == "auto"` 时把 `moe_runner_backend` 设为 `flashinfer_trtllm`。
  - MACA 不满足 `is_sm100` 门控时，只保留 `enable_tf32_matmul=True` 这一项；不要把该值或量化推导当成 GLM-5.3-Flash 的配置。

## 限制、反例与证据边界

- **版本线**：SPEC 的 target 是 vLLM v0.34.0（`62d4bc3c...`），prior 为 v0.33.0（`4ba787ec...`）；v0.29.0 文档线（MACA 3.9.0.x）与 Glm5Next SPEC 分属不同版本，固定来源未提供两者兼容性运行验证，不能把 v0.29.0 工具链声称为 Glm5Next 已验证环境。
- **规格与数据边界**：SPEC 文档写 `Use BF16/INT8 on C500`（规格声明）；固定来源不含具体 checkpoint、权重文件、吞吐、延迟、精度或显存实测数据。
- **INT8 门控反例**：`glm53_flash_int8` 严格依赖 `kv_cache_dtype == "int8"` 且架构为 `Glm5NextForConditionalGeneration`；显式指定非 tilelang DSA backend 会 ValueError；非 int8 时 MACA 默认回到 `flashmla_sparse`/`flashmla_kv`；不能把 GLM-5.3 的 TileLang INT8 规则套到 GLM-4.5/4.6 或其他 DSA 模型。
- **缓存契约反例**：top-k width `2176` 依赖 `index_kpool=4` 的 GLM-5.3 样例（`round_up(2048+4-1,128)`）；SPEC 明确 incomplete trailing pool is mandatory；tail ring 必须容纳至少一个 pool + speculative tokens 且为 2 的幂个 pool；profiling 初始看到 BF16 placeholder，因此真实 dtype 校验只能在 typed workspace 分配后执行。遗漏任何一项都可能导致 masked load NaN（reserved KV row 未清）或 pool 对齐错误。
- **执行约束**：MegaMoE 分支需要兼容后端、EP、TP=1 与 block-scale loader，不能与常规 MACA W8A8 experts 混用；PP 边界必须按 mHC（`hc_mult`）与非 mHC 形状分别传递，并在 PP transport 前 gather sequence-parallel shards。
- **SGLang 相邻配置误用**：`glm4_moe.py` 的 `enable_tf32_matmul=True` 只属于 `Glm4MoeForCausalLM`（GLM-4.5/4.6）；`SGLANG_ENABLE_SHARED_EXPERTS_MULTI_STREAM` 在 MACA 注释下默认 False；Glm5Next 的 radix `extra_buffer` 依赖 `linear_attn_backend == "triton"`，否则 auto 策略退化为 `no_buffer` 并关闭 overlap schedule。
- **证据边界**：每一条均来自固定 pin 的文档/代码静态阅读，不是实机运行；SPEC 中的“MACA kernel pages 64 stored states / partial tail / C500”是规格声明；本卡不据此推断设备支持或性能。

## 版本分离的 C500 历史调优交叉引用

- 本卡的源码规格与静态接口来自 vLLM-MetaX v0.29.0 文档线与 Glm5Next SPEC（target v0.34.0 / prior v0.33.0），是版本固定的静态证据，不代表设备或性能结论；以下历史快照与它们分属不同版本，不构成冲突。
- `vLLM 0.30.0 / PyTorch 2.10.0+metax3.9.0.8` 的 C500 历史调优记录：GLM-5.3-Flash FP8 TP8 仅增加 `VLLM_METAX_FP8_BLOCK_DEQUANT_ACTIVE_EXPERTS=1` 得配对复测中位数 1.3049×、准确率 30/50 不变（profiler 容器退出 137，设备侧执行位置尚未核对）；W8A8 port 基线为 TP8、上下文 2048、序列上限 8、强制 eager，独立 CPU FP32 W8A8 参考前缀 4/Top-5 5。两者均为 **reference_only 历史快照**，复测须重建同轮分母。详见 [c500-serving-tuning-recipes](../../vllm/guides/c500-serving-tuning-recipes.md) 与 [c500-model-porting-baselines](../../vllm/guides/c500-model-porting-baselines.md)。

## 相关卡

- [GLM 系模型上游优化历史](../optimizations/glm-family-history.md)
- [模型 PR 优化历史知识库总览](../concepts/model-pr-optimization-history.md)
- [vLLM-MetaX 参数覆盖与源码判读速查](../../vllm/guides/model-support-and-overrides.md)
- [INT8 主 KV cache（0522：几何、默认与模型门控）](../../sglang/capabilities/cap-int8-kv.md)
- [W8A8 LL 量化能力（0522）](../../sglang/capabilities/cap-w8a8-ll.md)
- [模型资产获取工具链与参数量估算（固定源仓静态分析）](../../shared/guides/model-download-tools-and-param-estimate.md)
