---
type: Guide
title: vLLM-MetaX 参数覆盖（override）与源码判读速查（26 个模型族；v0.17.0 历史静态线索）
description: 固定源仓静态分析：基于 vllm-metax-model-optimization-guide 的源码判读顺序与 vllm_metax 26 个模型族历史文档，整理 models/*.py、customized/layers、v1/attention/backends 的参数覆盖（模型级 override）与历史代码线索（DeepSeek/Qwen/Kimi/MiniMax/Step3.5/FM9G/MTP 等）、“透传 forward_oot=可编辑入口”判读法、PR 历史降权/fallback 规则与安全落地约定（envs.py 开关+白名单+shape/dtype/topology+回退）；仅覆盖 v0.17.0 邻近历史文档，不构成性能结论或设备支持承诺。
tags:
- task.lookup
- task.migration
- topic.model_architecture
- topic.runtime
- task.optimization
- topic.performance
- topic.tooling
- topic.attention
- topic.operators
- topic.quantization
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: local-manifest
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: manifest.tsv（167 个文件）
  role: evidence
- key: guide-src-order
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-metax-model-optimization-guide/SKILL.md#L45-L63
  role: reference
- key: guide-pr-filter
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-metax-model-optimization-guide/SKILL.md#L80-L97
  role: reference
- key: guide-priority
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-metax-model-optimization-guide/SKILL.md#L99-L139
  role: reference
- key: guide-themes
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-metax-model-optimization-guide/SKILL.md#L141-L152
  role: reference
- key: guide-safety
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-metax-model-optimization-guide/SKILL.md#L154-L172
  role: reference
- key: guide-output
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-metax-model-optimization-guide/SKILL.md#L174-L199
  role: reference
- key: step1-rules
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step1-ideas-template.md#L8-L37
  role: reference
- key: step1-template
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step1-ideas-template.md#L46-L101
  role: reference
- key: perf-directions
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/model-pr-performance-directions.md#L1-L47
  role: reference
- key: compile-passes
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L13-L34
  role: reference
- key: compile-triage
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L56-L71
  role: reference
- key: mx-readme
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/README.md#L1-L39
  role: reference
- key: mx-deepseek-v4
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/deepseek-v4/README.zh.md#L10-L99
  role: reference
- key: mx-deepseek-v32
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/deepseek-v32/README.zh.md#L10-L105
  role: reference
- key: mx-deepseek-v3-r1
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/deepseek-v3-r1/README.zh.md#L9-L57
  role: reference
- key: mx-qwen35
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/qwen35/README.zh.md#L10-L84
  role: reference
- key: mx-qwen-vlm
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/qwen-vlm-omni-asr/README.zh.md#L10-L95
  role: reference
- key: mx-kimi
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/kimi/README.zh.md#L10-L78
  role: reference
- key: mx-minimax
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/minimax/README.zh.md#L10-L70
  role: reference
- key: mx-step35
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/step35/README.zh.md#L9-L27
  role: reference
- key: mx-fm9g
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/fm9g/README.zh.md#L9-L32
  role: reference
- key: mx-fm9g7b
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/fm9g7b/README.zh.md#L9-L23
  role: reference
- key: mx-weak-glm45
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/glm45/README.zh.md#L9-L22
  role: reference
- key: mx-weak-internvl
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/internvl35/README.zh.md#L9-L23
  role: reference
- key: mx-weak-mistral
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/mistral-small-4/README.zh.md#L9-L22
  role: reference
- key: mx-weak-llama4
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/llama4/README.zh.md#L9-L37
  role: reference
- key: mx-weak-gemma4
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/gemma4/README.zh.md#L9-L36
  role: reference
- key: mx-weak-granite
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/granite/README.zh.md#L10-L36
  role: reference
- key: mx-weak-smolvlm
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/smolvlm/README.zh.md#L10-L33
  role: reference
- key: mx-weak-florence2
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/florence2/README.zh.md#L10-L33
  role: reference
- key: mx-weak-h2ovl
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/h2ovl/README.zh.md#L10-L33
  role: reference
- key: mx-weak-whisper
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/whisper/README.zh.md#L10-L33
  role: reference
- key: mx-weak-maverick
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/maverick/README.zh.md#L10-L33
  role: reference
- key: mx-weak-nemotron
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/nemotron-super/README.zh.md#L10-L33
  role: reference
- key: mx-weak-bge
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/bge-gte-nomic/README.zh.md#L10-L36
  role: reference
- key: mx-weak-cohere
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/cohere/README.zh.md#L10-L40
  role: reference
- key: mx-weak-phi-vlm
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/phi-vlm/README.zh.md#L1-L38
  role: reference
- key: mx-weak-jina
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/jina-reranker-m0/README.zh.md#L1-L42
  role: reference
aliases:
- model-support-and-overrides
- 参数覆盖速查
- vLLM-MetaX 参数覆盖速查
- vLLM-MetaX 模型级 override 速查
- vllm_metax 模型 override 速查
- vllm_metax model override
- vllm_metax 历史代码线索
platforms:
- unknown
claims:
- id: param-override-overview
  kind: doc
  section: 定位、基线与 26 个模型族
  scope:
    platforms: any
  evidence:
  - local-manifest
  - mx-readme
  - guide-output
  locator: vllm_metax/README.md#L1-L39; vllm-metax-model-optimization-guide/SKILL.md#L174-L199
  note: vllm_metax 历史目录按本地仓库可见的模型族、模板、测试文件和 PR 线索整理，共 26 个模型族（README 列出 22 个主列表 + fm9g + fm9g7b + step35 + deepseek-v3-r1）；所有模型族 README 生成于 2026-05-31，基线是本地 v0.17.0 邻近历史。该卡是参数覆盖（模型级 override）与源码判读、历史线索速查，仅覆盖固定源仓的 v0.17.0 邻近历史静态材料，不构成性能结论或设备支持承诺。
- id: param-override-src-order
  kind: doc
  section: 源码判读顺序与模型命中路径速断
  scope:
    platforms: any
  evidence:
  - guide-src-order
  - step1-rules
  locator: vllm-metax-model-optimization-guide/SKILL.md#L45-L63; vllm-sota-humanize-loop/references/step1-ideas-template.md#L8-L37
  note: 先看 vllm_metax 再查 PR 历史。源码判读顺序：__init__.py/pyproject.toml -> v1/attention/ -> model_executor/ -> patch/optimizations/ 与 patch/model_executor/ -> 量化目录（layers/quantization、quant_config/） -> customized/ops/ 与 customized/layers/ -> models/ -> envs.py。模型命中速断：models/<family>.py 不存在则走上游通用通路；customized/ops 中 forward_oot 若仅 return self.forward_cuda(...) 透传则为强可编辑入口；customized/layers 是否命中实际 layer；v1/attention/backends 与 ops 为 backend/decode 选择面；hotfix/patch 只在前四项都不提供入口时才看。
- id: param-override-deepseek
  kind: doc
  section: DeepSeek 线（V4 / V3.2 / V3-R1 MTP）
  scope:
    platforms: any
  evidence:
  - mx-deepseek-v4
  - mx-deepseek-v32
  - mx-deepseek-v3-r1
  locator: vllm_metax/deepseek-v4/README.zh.md#L10-L99; vllm_metax/deepseek-v32/README.zh.md#L10-L105; vllm_metax/deepseek-v3-r1/README.zh.md#L9-L57
  note: 'DeepSeek-V4：本地模型文件 vllm_metax/models/deepseek_v4.py、customized/pluggable_layer/deepseek_v4_attention.py、sparse_attn_indexer/*、v1/attention/backends/mla/{flashmla_sparse,indexer}.py、csrc/fused_deepseek_v4_qnorm_rope_kv_insert_kernel*.cu；#257（cad4809）是 qnorm+rope+kv insert+fp8 quant 融合 kernel，常量 HEAD_DIM=512/ROPE_DIM=64/NOPE_DIM=448/QUANT_BLOCK=64；#237 在 mla/indexer.py 用 scheduler metadata buffer；#235 把 bf16 DSV32 DSA forward 按 prefill/decode 拆分；#218 适配 v0.18.0。DeepSeek-V3.2：#216 迁移 deepseek_v2.py 与 mla_attention.py；#224 新增 patch/optimizations/speculative_decode_perf.py；#227 修 flashinfer backend 参数 crash；#229 修 int8_w8a8 MLA + chunk_prefill crash（保留 use_fp8_prefill 条件）；#230 把 hybrid FA block size 从通用 MultipleOf(16) 收缩为 [16,32,64,128,256]；#239 在 grouped_topk_router.py 写入 DeepSeek 形状（topk 8/9、num_expert_group=8、topk_group=4）优先走 sgl_fused_moe_gate_opt。DeepSeek-V3-R1/MTP：v0.9.1（9b0ed3a）引入 vllm_metax/models/deepseek_mtp.py 约 282 行，含 SharedHead/DeepSeekMultiTokenPredictorLayer/DeepSeekMTP，eh_proj
    拼接 inputs_embeds 与 previous_hidden_states；后续 #108/#197/#211/#216 持续跟随版本。'
- id: param-override-qwen-kimi-minimax
  kind: doc
  section: Qwen / Kimi / MiniMax / Step3.5 / FM9G 的参数覆盖（模型级 override）
  scope:
    platforms: any
  evidence:
  - mx-qwen35
  - mx-qwen-vlm
  - mx-kimi
  - mx-minimax
  - mx-step35
  - mx-fm9g
  - mx-fm9g7b
  locator: vllm_metax/qwen35/README.zh.md#L10-L84; vllm_metax/qwen-vlm-omni-asr/README.zh.md#L10-L95; vllm_metax/kimi/README.zh.md#L10-L78; vllm_metax/minimax/README.zh.md#L10-L70; vllm_metax/step35/README.zh.md#L9-L27; vllm_metax/fm9g/README.zh.md#L9-L32; vllm_metax/fm9g7b/README.zh.md#L9-L23
  note: Qwen：#112 新增 qwen3_reranker.py（hf_overrides 指定 Qwen3ForSequenceClassification、classifier_from_token=["no","yes"]、is_original_qwen3_reranker=True）、把 only_thinker.py 的 FlexibleArgumentParser 迁到 vllm.utils.argparse_utils、新增 qwen3coder tool template（XML 风格 <tool_call>/<function=>/<parameter=>）；#107/#109/#129 分别是 Qwen2.5-VL、Qwen3-VL 与 Qwen3-VL-3B 样例验证；#216 示例继续随 v0.17.0 迁移。Qwen-VL/Omni：#112 同时重整 flashmla_sparse.py（backend 名 FLASHMLA_SPARSE_VLLM_V1 -> FLASHMLA_SPARSE、删 _lse2_to_lse 与两个 metadata dataclass）；#216 迁移 only_thinker.py 示例。Kimi：vllm_metax/models/kimi_k25.py；#239 在 grouped_topk_router.py 的 maca_fused_grouped_topk() 写入 Kimi 形状（topk 8/9 且 num_expert_group=1、topk_group=1），命中且 mx_envs.VLLM_METAX_USE_SGL_FUSED_MOE_GROUPED_TOPK 打开时优先 mx_ops.sgl_fused_moe_gate_opt；#216 把 self.device 改为 current_platform.current_device() 且 vision tower 包进 _mark_tower_model(vllm_config, "vision_chunk")；#211/#209 是 0.16/0.15 过渡。MiniMax：#216 重写 MacaMMEncoderAttention（显式设置 num_heads/head_size/scale/num_kv_heads/num_queries_per_kv，get_vit_attn_backend，view_qkv_to_4d，并将非目标平台注意力分支标志固定为
    False）；#253 加 self._init_fp8_state()；#38191 修 total_num_kv_heads < tp_size 时 k_norm 切分。Step3.5：#96e6291（v0.17.0）的 step3p5_mtp.py 在 compute_logits 中用 mtp_layer.lm_head.head/hidden_states 而非 shared_head。FM9G/FM9G7B：#96e6291 新增 fm9g.py（约 518 行，含 FM9GMLP/FM9GAttention/FM9GDecoderLayer，rope 显式 float32）与 fm9g7b.py（约 426 行，从 fm9g 导入 FM9GMLP 与 fm9g_model_invariants）。
- id: param-override-weak-evidence
  kind: doc
  section: 仅测试/模板/示例级线索的模型族
  scope:
    platforms: any
  evidence:
  - mx-weak-glm45
  - mx-weak-internvl
  - mx-weak-mistral
  - mx-weak-llama4
  - mx-weak-gemma4
  - mx-weak-granite
  - mx-weak-smolvlm
  - mx-weak-florence2
  - mx-weak-h2ovl
  - mx-weak-whisper
  - mx-weak-maverick
  - mx-weak-nemotron
  - mx-weak-bge
  - mx-weak-cohere
  - mx-weak-phi-vlm
  - mx-weak-jina
  locator: vllm_metax/glm45/README.zh.md#L9-L22; vllm_metax/internvl35/README.zh.md#L9-L23; vllm_metax/mistral-small-4/README.zh.md#L9-L22; vllm_metax/llama4/README.zh.md#L9-L37; vllm_metax/gemma4/README.zh.md#L9-L36; vllm_metax/granite/README.zh.md#L10-L36; vllm_metax/smolvlm/README.zh.md#L10-L33; vllm_metax/florence2/README.zh.md#L10-L33; vllm_metax/h2ovl/README.zh.md#L10-L33; vllm_metax/whisper/README.zh.md#L10-L33; vllm_metax/maverick/README.zh.md#L10-L33; vllm_metax/nemotron-super/README.zh.md#L10-L33; vllm_metax/bge-gte-nomic/README.zh.md#L10-L36; vllm_metax/cohere/README.zh.md#L10-L40; vllm_metax/phi-vlm/README.zh.md#L1-L38; vllm_metax/jina-reranker-m0/README.zh.md#L1-L42
  note: '16 个模型族在 vllm_metax 文档中只有测试、模板或示例级线索：glm45（test_glm4_1v.py）、internvl35（test_internvl.py、test_intern_vit.py）、mistral-small-4（examples/offline_inference/mistral-small.py）、llama4（多模态生成/处理测试 + #181 batched chat templates）、gemma4（#112 gemma3 pythonic tool template 与生成/PPL/reranker 测试）、granite（tool_chat_template_granite*.jinja 与测试）、smolvlm/florence2/h2ovl/whisper/maverick/nemotron-super（各自 multimodal processing/generation 测试）、bge-gte-nomic（pooling/embedding 测试）、cohere（online_serving pooling 示例 #112 迁移与 #216）、phi-vlm（template_vlm2vec_phi3v.jinja 与 Phi 多模态生成/pooling 测试）、jina-reranker-m0（embedding/rerank 示例与测试）。这些记录不能证明存在独立 MetaX kernel patch 或已测性能；文档本身也说明后续需细读 git show 完整 hunk。'
- id: param-override-pr-filter
  kind: doc
  section: PR 历史的提取、降权与 fallback 规则
  scope:
    platforms: any
  evidence:
  - guide-pr-filter
  - step1-rules
  - perf-directions
  - step1-template
  locator: vllm-metax-model-optimization-guide/SKILL.md#L80-L97; vllm-sota-humanize-loop/references/step1-ideas-template.md#L8-L37,L46-L101; vllm-baseline-hotspot-analysis/references/model-pr-performance-directions.md#L1-L47
  note: 只把性能优化类 PR 当方向参考，优先：Performance/Kernel/backend optimization、attention backend/dual-chunk/split-forward/decode path、batch reorder/scheduler/spec decode、quantized linear/quant glue/kv-cache quant、MoE router/expert dispatch/fused moe、runtime sync removal/sampler warmup/graph 稳定化、消除 redundant all-reduce/materialization/layout repair；默认降权 Bugfix/Chore/纯模型接入/纯 loader 兼容，除非明显改变性能路径。exact family 不存在时 fallback 顺序：(a) 同结构 dense/MoE（如 Qwen2.5 dense -> qwen3-core），(b) 同 family 子型号（仅共享底层 op 的 PR），(c) 共享底层 op family；并显式标注 fallback 来源与理由。按 workload 排除不匹配主题（dense 排除 MoE/EP/EPLB，bf16 排除 quant，纯文本排除 VL/Omni/ASR，非 spec decode 排除 MTP/Eagle3，非 LoRA 排除 LoRA）。候选必须满足双锚点（vllm_metax 可编辑信号 + PR 历史/通用经验锚点），强度分强/中/弱。性能方向目录统计 663 张性能 PR 卡、52 个模型族，最高密度含 sglang/deepseek-v3-r1 121 张、sglang/deepseek-v32 77 张、vllm/mixtral-quark-int4fp8-moe 70 张、sglang/kimi 35 张、sglang/qwen3-core 32 张。
- id: param-override-priority-themes
  kind: doc
  section: 目标导向的优先级与常见性能主题
  scope:
    platforms: any
  evidence:
  - guide-priority
  - guide-themes
  - compile-passes
  - compile-triage
  locator: vllm-metax-model-optimization-guide/SKILL.md#L99-L152; vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L13-L34,L56-L71
  note: 目标为 decode throughput 时先怀疑 attention backend/KV cache/split-forward -> scheduler/batch reorder -> 量化 linear -> layout/contiguity/copy repair -> 最后才局部 op dispatch；prefill throughput 顺序为 prefill attention backend -> qkv packing/materialization -> quantized GEMM/scaled mm -> graph capture -> 最后局部 op；MoE 先看 router/grouped topk/shared experts -> fused moe kernel 配置与 dispatch -> expert batch 组织 -> quant mode 与 MoE path 匹配。8 类性能主题：attention backend/decode path、KV cache glue/cache format/update、scheduler/batch reorder、W8A8/FP8/int4 quant path、layout/contiguity/materialization、MoE router/fused moe/expert dispatch、model wiring/packed module/redundant all-reduce removal、runtime sync removal/sampler warmup/benchmark hygiene。vLLM compile fusion 对照（2026-05-15 刷新）含 enable_sp、fuse_gemm_comms、fuse_allreduce_rms、fuse_minimax_qk_norm、fuse_norm_quant、fuse_act_quant、fuse_mla_dual_rms_norm、fuse_rope_kvcache、fuse_rope_kvcache_cat_mla、fuse_attn_quant、enable_qk_norm_rope_fusion 等 pass；命中前先核对 graph range、backend
    支持、dtype、token 数与可用性 guard，缺失融合可能是有意限制。
- id: param-override-safe-landing
  kind: doc
  section: 安全落地形态与输出约定
  scope:
    platforms: any
  evidence:
  - guide-safety
  - guide-output
  - step1-template
  locator: vllm-metax-model-optimization-guide/SKILL.md#L154-L199; vllm-sota-humanize-loop/references/step1-ideas-template.md#L46-L101
  note: 模型专项优化默认在 vllm_metax/envs.py 增加显式开关（如 VLLM_METAX_ENABLE_<MODEL_OPT>）+ 模型白名单/模型判定 + shape/dtype/topology 条件 + 不满足条件完整回退。输出至少含 3–5 个方向、对应 vllm_metax 代码区域、对应性能 PR 主题、暂时不投入的方向；step1 idea mining 落盘 pr_history_notes.md、guide_notes.md、idea_pool.md 三个文件，idea_pool.md 每个候选附后续 profiling 验证点；ideas.md 模板要求填写模型与 vllm_metax 命中路径速断、PR History Notes、Guide Notes、Idea Pool 与至少 6 类显式排除。
- id: param-override-failures-boundaries
  kind: doc
  section: 失败模式、反例与证据边界
  scope:
    platforms: unknown
  evidence:
  - mx-readme
  - mx-weak-granite
  - mx-deepseek-v4
  - mx-deepseek-v32
  - mx-kimi
  - mx-minimax
  - mx-step35
  - mx-qwen35
  - guide-src-order
  - guide-safety
  - mx-weak-phi-vlm
  - mx-weak-jina
  locator: vllm_metax/README.md#L1-L39; vllm_metax/granite/README.zh.md#L10-L36; vllm_metax/deepseek-v4/README.zh.md#L10-L99; vllm_metax/deepseek-v32/README.zh.md#L10-L105; vllm_metax/kimi/README.zh.md#L10-L78; vllm_metax/minimax/README.zh.md#L10-L70; vllm_metax/step35/README.zh.md#L9-L27; vllm_metax/qwen35/README.zh.md#L10-L84; vllm-metax-model-optimization-guide/SKILL.md#L45-L63,L154-L172; vllm_metax/phi-vlm/README.zh.md#L1-L38; vllm_metax/jina-reranker-m0/README.zh.md#L1-L42
  note: '反例与边界：(1) 26 个模型族文档并非同等深度，16 个仅测试/模板/示例级线索，granite 文档自述证据来自标题/文件名/backend 触达范围，需细读 git show hunk；(2) 文档基线为 2026-05-31 的本地 v0.17.0 邻近历史，不覆盖之后版本，且没有实机吞吐、延迟或精度数据；(3) #216 等版本迁移 PR 同时改很多文件，单靠命中文件名不能证明模型专属优化；(4) MiniMax #38191 这类 correctness 修复（k_norm 切分）必须先于性能 patch；DeepSeek #229 保留 int8_w8a8 MLA + chunk_prefill 的临时条件判断；Kimi #239 需环境变量 VLLM_METAX_USE_SGL_FUSED_MOE_GROUPED_TOPK 打开才命中特化；(5) vllm_metax/models/<family>.py 不存在时不能假设有模型私有优化入口，应回到通用 OOT/backend 路径；(6) 任何新增优化都要照 env 开关+白名单+shape/dtype/topology+回退的约定，且不把历史文档当作设备支持或性能结论。'
---
## 定位、基线与 26 个模型族

> **结论**：排查模型参数覆盖（模型级 override）与优化方向时，先按固定顺序扫 `vllm_metax` 源码并确认模型命中路径，再用 PR 历史的降权/fallback 与性能主题选方向；26 个模型族中 16 个仅有测试/模板/示例级线索，全部是 v0.17.0 邻近历史，不代表设备支持或性能结论。

本卡汇总源仓 `vllm_opt_skill` 中的两类材料：一是 `vllm-metax-model-optimization-guide` 的源码判读与安全落地流程，二是 `model-pr-optimization-history/vllm_metax` 的 26 个模型族历史文档（生成于 2026-05-31，基线为本地 v0.17.0 邻近历史）。

> **范围声明**：这些材料是 vLLM-MetaX 仓库源码与历史 PR 的 doc 级参数覆盖（模型级 override）线索，不含本地实测性能。下面只讨论框架源码判读与历史线索；不要把本文档当作 c500/c550/c600u 任一型号的性能结论。

26 个模型族（来自 `vllm_metax/README.md`）：

- 主列表 22 个：`deepseek-v32`、`deepseek-v4`、`qwen35`、`qwen-vlm-omni-asr`、`minimax`、`kimi`、`mistral-small-4`、`llama4`、`glm45`、`internvl35`、`gemma4`、`nemotron-super`、`jina-reranker-m0`、`phi-vlm`、`granite`、`smolvlm`、`florence2`、`h2ovl`、`whisper`、`maverick`、`bge-gte-nomic`、`cohere`
- 追加 4 个：`fm9g`、`fm9g7b`、`step35`、`deepseek-v3-r1`

## 源码判读顺序与模型命中路径速断

原则：**先看 `vllm_metax` 源码，再用 PR 历史补性能先例**；不要先假设需要重写 kernel，也不要因为 `RMSNorm`/`RoPE` 容易 grep 就先改它们。

1. **先判模型类型与目标**：dense decode / dense prefill / 量化（W8A8、FP8、int4）/ MoE / 长上下文 attention 敏感；目标必须明确为 `decode throughput`、`prefill throughput` 或 `latency`。目标不明确时不要先给优化建议。
2. **按固定顺序扫 `vllm_metax` 源码**（不是细读全部，而是回答“命中哪条执行路径、已有哪条 patch 面、应落在公共/customized/model 私有路径哪一层”）：
   1. `vllm_metax/__init__.py`、`pyproject.toml`
   2. `vllm_metax/v1/attention/`
   3. `vllm_metax/model_executor/`
   4. `vllm_metax/patch/optimizations/`、`vllm_metax/patch/model_executor/`
   5. 量化面：`vllm_metax/model_executor/layers/quantization/`、`vllm_metax/quant_config/`
   6. `vllm_metax/customized/ops/`、`vllm_metax/customized/layers/`
   7. `vllm_metax/models/`
   8. `vllm_metax/envs.py`
3. **模型命中路径速断（按顺序判断）**：
   - `vllm_metax/models/<family>.py` 是否存在：不存在则模型走上游通用通路，由通用 OOT/V1 接管（典型如 Qwen2.x、Llama3.x dense 小模型）。
   - `customized/ops/{layernorm,rotary_embedding,apply_rotary_embedding,activation}.py`：看 `forward_oot` 是 SDK fused 替换还是仅 `return self.forward_cuda(...)` 透传。**透传 = 强可编辑入口**。
   - `customized/layers/*.py`：是否已 override 本模型实际使用的 layer（dense 模型常不命中 `unquantized_fused_moe_method.py`/`mm_encoder_attention.py`）。
   - `v1/attention/backends/*.py` 与 `v1/attention/ops/*.py`：attention backend 与 decode kernel 选择面（`python_dispatch` 是合法入口）。
   - `hotfix/*`、`patch/{quant_kernels,v1,triton_support,dp_fix,lora,...}/*`：只在前 4 项都不提供入口时再看。

## DeepSeek 线（V4 / V3.2 / V3-R1 MTP）

- **DeepSeek-V4**（本地文件：`vllm_metax/models/deepseek_v4.py`、`customized/pluggable_layer/deepseek_v4_attention.py`、`customized/layers/sparse_attn_indexer/{sparse_attn_indexer,int8}.py`、`v1/attention/backends/mla/{flashmla_sparse,indexer}.py`、两个 `csrc/fused_deepseek_v4_qnorm_rope_kv_insert_kernel*.cu`）：
  - #257（提交 `cad4809`）：Rebase DeepSeek-V4，把 Q 侧 per-head RMSNorm + GPT-J RoPE 与 KV 侧 GPT-J RoPE + UE8M0 FP8 quant + paged cache insert 融进单 kernel；硬编码形状常量 `HEAD_DIM=512`、`ROPE_DIM=64`、`NOPE_DIM=448`、`QUANT_BLOCK=64`；grid/warp 分工按 `head_slot < num_heads_q` 走 Q branch、`head_slot == num_heads_q` 走 KV branch。
  - #237（提交 `7423154`/`4228853`）：`mla/indexer.py` 使用 scheduler metadata buffer 配合新 metadata 布局。
  - #235（提交 `7b2a58c`）：把 bf16 DSV32 DSA forward 按 prefill/decode 拆分（命中 `sparse_attn_indexer.py` 与 `flashmla_sparse.py`），说明同一 forward 不再假设覆盖两种 phase。
  - #218（提交 `5c577fa`）：版本升级时 sparse MLA backend 与 indexer 跟随接口调整，是后续特化的兼容基线。
- **DeepSeek-V3.2 / V2**：
  - #216（`63abeab`）：大幅改写 `vllm_metax/models/deepseek_v2.py` 并同步迁移 `mla_attention.py`，属于 v0.17.0 基线。
  - #224（`d4ce574`）：新增 `vllm_metax/patch/optimizations/speculative_decode_perf.py` 处理变长 spec decode。
  - #227：修 flashinfer attention backend 参数导致的 crash；#229（`e587de8`）：修 `int8_w8a8` MLA 在 `chunk_prefill` 下的 crash，把 `to(_kv_b_proj_w_dtype)` 收敛到 `use_fp8_prefill` 条件内，并保留“temporary solution for handling int8_wa8a8 case”注释。
  - #230（`21be0cf`）：`flash_attn.py` 的 block size 从通用 `MultipleOf(16)` 改为 `[16, 32, 64, 128, 256]`。
  - #239（`d98bde1`）：`patch/model_executor/layers/grouped_topk_router.py` 写入 DeepSeek 形状判定 `(topk == 8 and num_expert_group == 8 and topk_group == 4) or (topk == 9 and num_expert_group == 8 and topk_group == 4)`，命中时优先 `mx_ops.sgl_fused_moe_gate_opt(...)`。
- **DeepSeek-V3-R1 / MTP**：`vllm_metax/models/deepseek_mtp.py` 在 v0.9.1（`9b0ed3a`）首次引入，约 282 行，定义 `SharedHead`、`DeepSeekMultiTokenPredictorLayer`、`DeepSeekMultiTokenPredictor`、`DeepSeekMTP`；`DeepSeekMultiTokenPredictorLayer` 用 `eh_proj` 拼接 `inputs_embeds` 与 `previous_hidden_states` 再投影回 hidden size；`compute_logits` 走 `mtp_layer.shared_head.head` 与 `mtp_layer.shared_head(hidden_states)`。#108 跟随 deepseek-v32-exp，#197/#211/#216 跟随 v0.14/0.16/0.17。

## Qwen / Kimi / MiniMax / Step3.5 / FM9G 的参数覆盖（模型级 override）

- **Qwen2.5 / Qwen3.5 / Reranker / Omni**：
  - #112（`0a392da`）：新增 `examples/offline_inference/pooling/qwen3_reranker.py`，通过 `hf_overrides` 指定 `architectures=["Qwen3ForSequenceClassification"]`、`classifier_from_token=["no","yes"]`、`is_original_qwen3_reranker=True`，把 reranker 重路由到 sequence classification；同一提交把 `qwen2_5_omni/only_thinker.py` 的 `FlexibleArgumentParser` 导入迁到 `vllm.utils.argparse_utils`，并新增 `examples/tool_chat_template_qwen3coder.jinja`（`<tool_call>`/`<function=...>`/`<parameter=...>` 的 XML 风格函数调用）。
  - #107（`9f10530`）支持 Qwen2.5-VL，#109（`c2f1746`）支持 Qwen3-VL，#129（`559ea83`）验证 Qwen3-VL-3B 并加 sample script，#216 继续在 v0.17.0 保留示例路径。
- **Qwen-VL / Omni / ASR**：
  - #112 同时重整 `vllm_metax/v1/attention/backends/mla/flashmla_sparse.py`：backend 名称 `FLASHMLA_SPARSE_VLLM_V1` -> `FLASHMLA_SPARSE`，删除 `_lse2_to_lse()` 与 `MLASparsePrefillMetadata`、`FlashMLASparseDecodeAndContextMetadata` 两个 dataclass，`Optional[...]` 改为 `X | None`。
  - 提示：Qwen 多模态链路若复用 sparse MLA backend，要遵守新的 metadata 约定，而不是只盯模型名。
- **Kimi（K25）**：
  - 文件：`vllm_metax/models/kimi_k25.py`、`patch/model_executor/layers/grouped_topk_router.py`、`csrc/moe/grouped_topk_kernels.cu`、`tests/kernels/moe/test_grouped_topk.py`。
  - #239（`d98bde1`/`2795849`）：`maca_fused_grouped_topk()` 写入 Kimi 形状判定 `(topk == 8 and num_expert_group == 1 and topk_group == 1) or (topk == 9 and num_expert_group == 1 and topk_group == 1)`；命中且 `mx_envs.VLLM_METAX_USE_SGL_FUSED_MOE_GROUPED_TOPK` 打开时优先 `mx_ops.sgl_fused_moe_gate_opt(...)`，否则回退 `mx_ops.grouped_topk(...)`。
  - #216（`63abeab`）：`KimiK25ForConditionalGeneration` 把 `self.device = torch.cuda.current_device()` 改为 `current_platform.current_device()`；vision tower 构建包进 `with self._mark_tower_model(vllm_config, "vision_chunk"):`；#211 是 0.16.0 过渡、#209 列在覆盖表但无逐 PR 卡。
- **MiniMax**：
  - #216：`customized/layers/mm_encoder_attention.py` 的 `MacaMMEncoderAttention.__init__()` 不再 `super().__init__`，显式设置 `num_heads`、`head_size`、`scale`、`num_kv_heads`、`num_queries_per_kv`；新增 `get_vit_attn_backend(head_size=head_size, dtype=dtype)`；`_forward_fa()` 用 `view_qkv_to_4d(...)` 替代 `maybe_reshape_qkv_to_4d(...)`，并将非目标平台的同类注意力分支标志固定为 `False`；测试面 `test_minimax_vl_01.py`。
  - #253（`48895bc`）：`mm_encoder_attention.py` 初始化尾部补 `self._init_fp8_state()`。
  - #38191（`812b9aa`）：修复 `MiniMaxM2Attention` 在 `total_num_kv_heads < tp_size` 时 `k_norm` 权重切分错误，属 TP 优化前的 correctness 基线。
- **Step3.5**：#96e6291（v0.17.0）纳入 `vllm_metax/models/step3p5_mtp.py`，含 `Step3p5MTP`、`Step3p5AMultiTokenPredictor`、`compute_logits`、`load_weights`；logits 计算实际使用 `mtp_layer.lm_head.head` 与 `mtp_layer.lm_head(hidden_states)`，而不是注释提示的 `shared_head` 结构。
- **FM9G / FM9G7B**：
  - #96e6291 新增 `vllm_metax/models/fm9g.py` 约 518 行（`FM9GMLP`、`FM9GAttention`、`FM9GDecoderLayer`，attention 用 `QKVParallelLinear`、`RowParallelLinear`、`get_rope`、`Attention`，rope 显式 `dtype=torch.float32`）。
  - 同提交新增 `fm9g7b.py` 约 426 行，从 `.fm9g` 导入 `FM9GMLP` 与 `fm9g_model_invariants`，是共享基础组件的 7B 变体；优化 `FM9GAttention`/MLP/TP 逻辑时两者应联动分析。

## 仅测试/模板/示例级线索的模型族

以下 16 个模型族在 vllm_metax 历史文档中**没有独立模型 kernel patch 证据**，只有测试、模板或示例记录：

| 模型族 | 文档中的主要证据 |
|---|---|
| glm45 | `tests/models/multimodal/processing/test_glm4_1v.py`（#216） |
| internvl35 | `test_internvl.py` 与 `test_intern_vit.py`（#216） |
| mistral-small-4 | `examples/offline_inference/mistral-small.py`（#216） |
| llama4 | 多模态生成/处理测试（#216）+ `tools/batched_test/chat_template/tool_chat_template_llama3.{1,2}_json.jinja`（#181，`7ffabe4`） |
| gemma4 | `examples/tool_chat_template_gemma3_pythonic.jinja`（#112，`0a392da`；Gemma 不支持 system message，需拼到首个 user message 前缀，tool-call 为 `func_name(arg=value)` 形式）+ 生成/PPL/reranker 测试（#216） |
| granite | 两个 granite 工具模板 + generation/speech 测试（#216） |
| smolvlm / florence2 / h2ovl / whisper / maverick / nemotron-super | 各自 multimodal processing/generation 测试（#216） |
| bge-gte-nomic | pooling/embedding 测试（#216） |
| cohere | `online_serving/pooling/cohere_rerank_client.py` 示例（#112 迁移 + #216） |
| phi-vlm | `examples/template_vlm2vec_phi3v.jinja`（#112，`0a392da`，要求 embedding 场景一次只处理一条 message、图片转为 `image_n` 占位符）+ PhiMoE/Phi4MM/Phi3V 生成与 pooling 测试（#216） |
| jina-reranker-m0 | `examples/offline_inference/pooling/embed_jina_embeddings_v3.py` 与 `examples/online_serving/pooling/jinaai_rerank_client.py`（#112）+ Jina/JinaVL reranker 测试（#216） |

## PR 历史的提取、降权与 fallback 规则

- **只把性能优化类 PR 当方向参考**：保留 Performance/Kernel/backend optimization、attention backend/dual-chunk/split-forward/decode path、batch reorder/scheduler/spec decode、quantized linear/quant glue/kv-cache quant、MoE router/expert dispatch/fused moe、runtime sync removal/sampler warmup/graph 稳定化、消除 redundant all-reduce/materialization/layout repair。
- **默认降权**：Bugfix、Chore、纯模型接入、纯 loader 兼容；除非它们明显改变了性能路径。
- **PR family fallback 顺序**（`vllm/<exact-family>/` 不存在时，需在 `PR History Notes` 标注来源与原因）：
  1. 同结构 dense / 同结构 MoE（如 Qwen2.5 dense -> `qwen3-core` dense；Llama3.2 -> `llama31` / `llama33-70b`）
  2. 同 family 不同子型号（VL / Omni / ASR / Reranker / Embedding），只取与 dense decode 共享底层 op 的 PR
  3. 共享底层 op family（如 `kimi`、`step35` 触及通用 customop 时）
- **按 workload 过滤**（仅显著改变性能路径才保留）：dense 模型排除 MoE/EP/EPLB；bf16 模型排除 quant；纯文本排除 VL/Omni/ASR；非 spec decode 排除 MTP/Eagle3；非 LoRA 排除 LoRA；纯 bugfix/chore/support/loader 兼容默认降权。
- **双锚点与强度**：每个候选需同时有 (a) `vllm_metax` 可编辑的具体信号（透传 OOT、默认 backend、已存在但未启用的 patch 面）和 (b) PR 历史或通用经验锚点。强度：**强** = 透传 OOT 或默认 backend + 同模型/同结构 dense 性能 PR；**中** = (a) + 同 family 子型号性能 PR 或较强通用主题；**弱** = (a) + 仅通用经验。候选暂不下结论，交给 step3 证据筛选，按强 > 中 > 弱排序。
- **方向目录规模**：`model-pr-performance-directions.md` 快照含 663 张性能 PR 卡、52 个模型族；最高密度包括 `sglang/deepseek-v3-r1` 121 张、`sglang/deepseek-v32` 77 张、`vllm/mixtral-quark-int4fp8-moe` 70 张、`sglang/kimi` 35 张、`sglang/qwen3-core` 32 张。

## 目标导向的优先级与常见性能主题

- **decode throughput 第一怀疑顺序**：① attention backend / KV cache / split-forward ② scheduler / batch reorder / decode-prefill 分流 ③ W8A8/FP8/int4 量化 linear 路径 ④ layout / contiguity / copy repair ⑤ 最后才是局部 op dispatch（RMSNorm/RoPE）。
- **prefill throughput**：① prefill attention backend ② qkv packing / tensor materialization ③ quantized GEMM / scaled mm ④ graph capture 兼容性 ⑤ 最后局部 op。
- **MoE**：① router / grouped topk / shared experts ② fused moe kernel 配置与 dispatch ③ expert batch 组织 ④ quant mode 与 MoE path 匹配。
- **8 类性能主题速查**：① attention backend / decode path ② KV cache glue / cache format / cache update ③ scheduler / batch reorder / decode-prefill 分流 ④ W8A8/FP8/int4 quant path ⑤ layout / contiguity / materialization ⑥ MoE router / fused moe / expert dispatch ⑦ model wiring / packed module / redundant all-reduce removal ⑧ runtime sync removal / sampler warmup / benchmark hygiene。
- **vLLM torch.compile fusion 对照**（参考快照 2026-05-15；按 pass toggle 判断“是否已被上游覆盖”，避免把已有 pass 当新优化）：
  - `enable_sp`：残差/norm 周围 all-reduce 变 reduce-scatter + 本地计算 + all-gather。
  - `fuse_gemm_comms`：GEMM 与 reduce-scatter/all-gather 通过对称内存 collective 重叠。
  - `fuse_allreduce_rms`：all-reduce 后接 RMSNorm（可带 residual add、FP8/NVFP4 quant）。
  - `fuse_minimax_qk_norm`：MiniMax Q/K all-reduce + RMSNorm decode 路径。
  - `fuse_norm_quant`：RMSNorm/fused-add-RMSNorm 后接 FP8/FP4 quant。
  - `fuse_act_quant`：SiLU-and-mul 后接 FP8/NVFP4/block quant。
  - `fuse_mla_dual_rms_norm`：MLA Q 与 KV 分支双 RMSNorm 合并为 `fused_mla_dual_rms_norm`。
  - `fuse_rope_kvcache`：RoPE 后接 paged KV-cache update；`fuse_rope_kvcache_cat_mla`：MLA `q_pe`/`k_pe` RoPE 后接统一 MLA KV-cache update。
  - `fuse_attn_quant`：attention 输出后接 FP8/NVFP4 quant（含 MLA 变体）。
  - `enable_qk_norm_rope_fusion`：packed QKV 上 Q/K RMSNorm + RoPE。
  - 另外还有 `AllReduceFusionPass`、`RMSNormQuantFusionPass`、`AttnQuantFusionPass`、`QKNormRoPEFusionPass` 等对应 pattern 类；判断缺失融合时先核对 graph range、backend 支持检查、dtype、token 数等 guard，缺失可能是有意限制。

## 安全落地形态与输出约定

- 任何模型专项优化默认满足四件套：
  1. 在 `vllm_metax/envs.py` 增加显式开关；
  2. 模型白名单或模型判定（`is_target_model(model_config)`）；
  3. shape / dtype / topology 条件（`shape_matches(...)`、`dtype_matches(...)`）；
  4. 不满足条件时**完整回退**到原路径。
- 推荐开关形态（示意，占位名不是已有变量，源码 0 命中时不得当作已有 patch 面）：

```python
enable = (
    mx_envs.VLLM_METAX_ENABLE_<MODEL_OPT>
    and is_target_model(model_config)
    and shape_matches(...)
    and dtype_matches(...)
)
```

- 输出至少包含：① 当前模型最相关的 3–5 个优化方向；② 每个方向对应的 `vllm_metax` 代码区域；③ 对应的性能 PR 主题；④ 暂时不投入的方向。
- step1 idea mining 默认落盘三个文件：`ARTIFACT_ROOT/ideas/pr_history_notes.md`（只记性能 PR 主题）、`guide_notes.md`（源码路径判断、模型分类与目标优先级）、`idea_pool.md`（收敛后的 3–5 个候选，每个带代码区域与 profiling 验证点）。
- `ideas.md` 模板要求填：模型架构与 `vllm_metax` 命中路径速断（model override 有无、OOT/customized 逐项状态、V1 attention 选择面、hotfix/patch 命中）、PR History Notes、Guide Notes、Idea Pool（含锚点强度）以及至少 6 类显式排除（Quant、MoE/EP、多模态、MTP/Eagle3、LoRA、DP/跨节点等）；占位 env 在源码 0 命中时不能视为已有 patch 面。

## 失败模式、反例与证据边界

- **证据强度不均**：26 个模型族中仅十余个有具体 diff 审计，16 个只有测试/模板/示例；例如 granite 文档明确写证据来自标题、文件名或 backend 触达范围，建议继续细读 `git show 63abeab` 完整 hunk。不要把“出现在版本迁移文件列表里”等同于模型专属优化。
- **基线过时**：所有模型族文档生成于 2026-05-31，基线为本地 v0.17.0 邻近历史；不覆盖后续版本，也没有任何本地吞吐、延迟、精度或实机观测。平台范围保持 `unknown`。
- **前置 correctness 不可跳过**：MiniMax #38191 的 `k_norm` 切分问题在 `total_num_kv_heads < tp_size` 时触发，必须先修对再做 TP 性能；DeepSeek #229 的 `int8_w8a8 MLA + chunk_prefill` crash 修复保留了临时条件判断，改动 MLA 量化 prefill 时不要改回去。
- **条件分支/环境变量未命中**：Kimi #239 的 grouped top-k 特化必须同时满足形状和 `VLLM_METAX_USE_SGL_FUSED_MOE_GROUPED_TOPK`；默认环境变量未打开时回退到通用 `grouped_topk`。类似地，vLLM compile fusion 在 backend/dtype/shape guard 不满足时不会触发，缺失不代表 bug。
- **模型私有入口误判**：`vllm_metax/models/<family>.py` 不存在时应回到上游通用 OOT/V1 路径（如 Qwen2.x/Llama3.x dense 小模型），不要在错误层级硬加 patch；`customized/ops` 的 `forward_oot` 仅透传时是强入口，已被替换为 SDK fused 时则需另找入口。
- **落地风险**：不走 env 开关+白名单+shape/dtype/topology+完整回退的改动会扩大影响面；`ideas.md` 模板也强调占位 env 在源码 0 命中不能视作已有能力。
- **不属于本卡**：具体模型在固定版本来源中的静态接口与适用条件见 [Qwen3.5 源码接口与适用条件](../../models/guides/qwen3-5-vllm-metax.md)、[GLM-5.3-Flash 源码规格与静态接口](../../models/guides/glm-5-3-flash-vllm-metax.md)、[Kimi-K3 源码接口与静态规则](../../models/guides/kimi-k3-vllm-metax-sglang.md) 与各模型历史卡；这些卡同样不提供设备或性能承诺。

### 固定来源与证据边界

- **固定来源范围**：所有模型族文档生成于 2026-05-31，仅对应本地 v0.17.0 邻近历史；不覆盖 v0.17.0 之后的 vLLM-MetaX 版本或新增模型族。
- **证据强度**：26 个模型族中 16 个只有测试/模板/示例级线索，固定来源未提供独立 kernel patch 与性能数据。
- **无实测数据**：固定来源未提供真实 checkpoint、负载、量化精度或吞吐/延迟测量，PR 性能方向未在本地复现；本卡不据此推断设备支持或性能。

## 相关卡

- [模型 PR 优化历史知识库总览](../../models/concepts/model-pr-optimization-history.md)
- [DeepSeek 系模型上游优化历史](../../models/optimizations/deepseek-family-history.md)
- [Qwen 系模型上游优化历史](../../models/optimizations/qwen-family-history.md)
- [GLM 系模型上游优化历史](../../models/optimizations/glm-family-history.md)
- [Kimi 系模型上游优化历史](../../models/optimizations/kimi-family-history.md)
- [MiniMax / Step 3.5 与多模态长尾模型上游优化历史](../../models/optimizations/minimax-step35-multimodal-history.md)
- [模型资产获取工具链与参数量估算（固定源仓静态分析）](../../shared/guides/model-download-tools-and-param-estimate.md)
