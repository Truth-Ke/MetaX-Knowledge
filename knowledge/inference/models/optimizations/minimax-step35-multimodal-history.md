---
type: Optimization
title: MiniMax / Step 3.5 与多模态长尾模型上游优化历史（InternVL / Llama 4 / Mistral / Gemma 4）
description: 汇总源仓 sglang/vllm/vllm_metax 中 MiniMax、Step 3.5、InternVL、Llama 4、Mistral Small 4/Large 3、Gemma 4 的 PR 审计记录：RMSNormTP 融合、TP QK norm JIT、MTP 链路、ViT CUDA Graph/encoder DP、Eagle3、路由 kernel 与后端选择；附失败模式与证据边界。
tags:
- task.lookup
- task.optimization
- topic.model_architecture
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: local-manifest
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: manifest.tsv（167 个文件）
  role: evidence
- key: llm-minimax-sg-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/minimax/README.zh.md#L29-L35
  role: reference
- key: llm-minimax-sg-topk
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/minimax/README.zh.md#L248-L266
  role: reference
- key: llm-minimax-sg-rmsnorm
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/minimax/README.zh.md#L309-L333
  role: reference
- key: llm-minimax-sg-parallel
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/minimax/README.zh.md#L336-L360
  role: reference
- key: llm-minimax-sg-allreduce
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/minimax/README.zh.md#L363-L387
  role: reference
- key: llm-minimax-sg-pcg
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/minimax/README.zh.md#L390-L415
  role: reference
- key: llm-minimax-sg-m25
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/minimax/README.zh.md#L1086-L1119
  role: reference
- key: llm-minimax-sg-qknorm
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/minimax/README.zh.md#L1123-L1148
  role: reference
- key: llm-minimax-sg-tf32
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/minimax/README.zh.md#L1150-L1185
  role: reference
- key: llm-minimax-v-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/minimax/README.zh.md#L27-L34
  role: reference
- key: llm-minimax-v-hybrid
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/minimax/README.zh.md#L350-L374
  role: reference
- key: llm-minimax-v-compile
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/minimax/README.zh.md#L404-L428
  role: reference
- key: llm-minimax-v-eagle
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/minimax/README.zh.md#L902-L926
  role: reference
- key: llm-minimax-v-qknorm
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/minimax/README.zh.md#L674-L698
  role: reference
- key: llm-minimax-v-knorm
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/minimax/README.zh.md#L1023-L1048
  role: reference
- key: llm-minimax-v-kernels
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/minimax/README.zh.md#L929-L965
  role: reference
- key: llm-minimax-v-fp8moe
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/minimax/README.zh.md#L1050-L1076
  role: reference
- key: llm-step35-sg-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/step35/README.zh.md#L12-L31
  role: reference
- key: llm-step35-sg-support
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/step35/README.zh.md#L153-L195
  role: reference
- key: llm-step35-sg-mtp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/step35/README.zh.md#L197-L231
  role: reference
- key: llm-step35-sg-allreduce
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/step35/README.zh.md#L255-L280
  role: reference
- key: llm-step35-v-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/step35/README.zh.md#L23-L29
  role: reference
- key: llm-step35-v-support
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/step35/README.zh.md#L45-L84
  role: reference
- key: llm-step35-v-nvfp4
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/step35/README.zh.md#L150-L175
  role: reference
- key: llm-step35-v-encodercg
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/step35/README.zh.md#L254-L305
  role: reference
- key: llm-internvl-sg-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/internvl35/README.zh.md#L14-L20
  role: reference
- key: llm-internvl-sg-preproc
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/internvl35/README.zh.md#L281-L305
  role: reference
- key: llm-internvl-sg-pcg
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/internvl35/README.zh.md#L335-L358
  role: reference
- key: llm-internvl-sg-vitcg
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/internvl35/README.zh.md#L425-L458
  role: reference
- key: llm-internvl-v-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/internvl35/README.zh.md#L13-L19
  role: reference
- key: llm-internvl-v-loading
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/internvl35/README.zh.md#L98-L131
  role: reference
- key: llm-internvl-v-pp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/internvl35/README.zh.md#L171-L194
  role: reference
- key: llm-internvl-v-threads
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/internvl35/README.zh.md#L743-L767
  role: reference
- key: llm-internvl-v-compile
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/internvl35/README.zh.md#L936-L960
  role: reference
- key: llm-llama4-sg-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/llama4/README.zh.md#L25-L31
  role: reference
- key: llm-llama4-sg-topk
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/llama4/README.zh.md#L136-L159
  role: reference
- key: llm-llama4-sg-attn
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/llama4/README.zh.md#L233-L257
  role: reference
- key: llm-llama4-sg-eagle
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/llama4/README.zh.md#L314-L338
  role: reference
- key: llm-llama4-sg-stream
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/llama4/README.zh.md#L721-L745
  role: reference
- key: llm-llama4-sg-qknorm
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/llama4/README.zh.md#L874-L898
  role: reference
- key: llm-llama4-v-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/llama4/README.zh.md#L18-L24
  role: reference
- key: llm-llama4-v-topk
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/llama4/README.zh.md#L288-L311
  role: reference
- key: llm-llama4-v-fp8
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/llama4/README.zh.md#L496-L529
  role: reference
- key: llm-llama4-v-compile
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/llama4/README.zh.md#L1019-L1052
  role: reference
- key: llm-llama4-v-quant
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/llama4/README.zh.md#L1109-L1133
  role: reference
- key: llm-llama4-v-lora
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/llama4/README.zh.md#L1190-L1214
  role: reference
- key: llm-mistral-sg-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/mistral-small-4/README.zh.md#L33-L39
  role: reference
- key: llm-mistral-sg-eagle
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/mistral-small-4/README.zh.md#L200-L229
  role: reference
- key: llm-mistral-sg-nvfp4
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/mistral-small-4/README.zh.md#L259-L284
  role: reference
- key: llm-mistral-sg-small4
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/mistral-small-4/README.zh.md#L405-L438
  role: reference
- key: llm-mistral-sg-opt
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/mistral-small-4/README.zh.md#L520-L548
  role: reference
- key: llm-mistral-v-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/mistral-small-4/README.zh.md#L34-L40
  role: reference
- key: llm-mistral-v-format
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/mistral-small-4/README.zh.md#L719-L745
  role: reference
- key: llm-mistral-v-large3
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/mistral-small-4/README.zh.md#L775-L814
  role: reference
- key: llm-mistral-v-eagle
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/mistral-small-4/README.zh.md#L1256-L1289
  role: reference
- key: llm-mistral-v-lazy
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/mistral-small-4/README.zh.md#L1575-L1603
  role: reference
- key: llm-mistral-v-eaglemodel
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/mistral-small-4/README.zh.md#L1633-L1662
  role: reference
- key: llm-gemma-sg-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/gemma4/README.zh.md#L21-L27
  role: reference
- key: llm-gemma-sg-new
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/gemma4/README.zh.md#L42-L81
  role: reference
- key: llm-gemma-sg-default
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/gemma4/README.zh.md#L179-L205
  role: reference
- key: llm-gemma-sg-override
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/gemma4/README.zh.md#L208-L234
  role: reference
- key: llm-gemma-v-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/gemma4/README.zh.md#L22-L28
  role: reference
- key: llm-gemma-v-new
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/gemma4/README.zh.md#L57-L97
  role: reference
- key: llm-gemma-v-prefill
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/gemma4/README.zh.md#L190-L214
  role: reference
- key: llm-gemma-v-embed
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/gemma4/README.zh.md#L485-L508
  role: reference
- key: llm-gemma-v-routing
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/gemma4/README.zh.md#L538-L572
  role: reference
- key: llm-gemma-v-vision
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/gemma4/README.zh.md#L602-L626
  role: reference
- key: llm-mx-minimax
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/minimax/README.zh.md#L10-L70
  role: reference
- key: llm-mx-step35
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/step35/README.zh.md#L9-L27
  role: reference
- key: llm-mx-internvl
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/internvl35/README.zh.md#L9-L23
  role: reference
- key: llm-mx-llama4
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/llama4/README.zh.md#L9-L37
  role: reference
- key: llm-mx-mistral
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/mistral-small-4/README.zh.md#L9-L22
  role: reference
- key: llm-mx-gemma4
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/gemma4/README.zh.md#L9-L36
  role: reference
- key: llm-internvl-sg-dp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/internvl35/README.zh.md#L362-L387
  role: reference
- key: llm-llama4-v-revert
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/llama4/README.zh.md#L1136-L1161
  role: reference
- key: llm-llama4-v-restore
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/llama4/README.zh.md#L1163-L1188
  role: reference
- key: llm-minimax-sg-pcgfix
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/minimax/README.zh.md#L417-L442
  role: reference
aliases:
- minimax-step35-multimodal-history
- MiniMax Step3.5 多模态模型优化历史
- InternVL Llama4 Mistral Gemma4 PR history
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: llm-coverage
  kind: doc
  section: 覆盖范围与文档规模
  scope:
    platforms: any
  evidence:
  - local-manifest
  - llm-minimax-sg-overview
  - llm-minimax-v-overview
  - llm-step35-sg-overview
  - llm-step35-v-overview
  - llm-internvl-sg-overview
  - llm-internvl-v-overview
  - llm-llama4-sg-overview
  - llm-llama4-v-overview
  - llm-mistral-sg-overview
  - llm-mistral-v-overview
  - llm-gemma-sg-overview
  - llm-gemma-v-overview
  locator: sglang/minimax/README.zh.md#L29-L35; vllm/minimax/README.zh.md#L27-L34; sglang/step35/README.zh.md#L12-L31; vllm/step35/README.zh.md#L23-L29; sglang/internvl35/README.zh.md#L14-L20; vllm/internvl35/README.zh.md#L13-L19; sglang/llama4/README.zh.md#L25-L31; vllm/llama4/README.zh.md#L18-L24; sglang/mistral-small-4/README.zh.md#L33-L39; vllm/mistral-small-4/README.zh.md#L34-L40; sglang/gemma4/README.zh.md#L21-L27; vllm/gemma4/README.zh.md#L22-L28
  note: '源仓覆盖计数：sglang/minimax 41（26 git 追溯 + 15 显式补充）、vllm/minimax 35（31+4）；sglang/step35 8（4+4）、vllm/step35 7（5+2）；sglang/internvl35 实际 16 张 PR 卡（README 覆盖总览自报 14+3，拆分相加为 17，与总数 16 差 1；按 `### PR #` 清点为 16）、vllm/internvl35 29（28+1）；sglang/llama4 30（28+2）、vllm/llama4 40（37+3）；sglang/mistral-small-4 17（14+3）、vllm/mistral-small-4 52（44+8）；sglang/gemma4 6（1+5）、vllm/gemma4 20（20+0）。'
- id: llm-minimax-history
  kind: doc
  section: MiniMax：融合、TP/DP/EP 与混合状态
  scope:
    platforms: any
  evidence:
  - llm-minimax-sg-topk
  - llm-minimax-sg-rmsnorm
  - llm-minimax-sg-parallel
  - llm-minimax-sg-allreduce
  - llm-minimax-sg-pcg
  - llm-minimax-sg-m25
  - llm-minimax-sg-qknorm
  - llm-minimax-sg-tf32
  - llm-minimax-v-hybrid
  - llm-minimax-v-compile
  - llm-minimax-v-eagle
  - llm-minimax-v-qknorm
  - llm-minimax-v-knorm
  - llm-minimax-v-kernels
  - llm-minimax-v-fp8moe
  locator: sglang/minimax/README.zh.md#L248-L266,L309-L415,L1086-L1185; vllm/minimax/README.zh.md#L350-L428,L674-L698,L902-L1076
  note: 'MiniMax M2 系列主要优化集中在 MoE topk、TP RMSNorm 融合与 TP QK norm JIT（fused_parallel_qknorm）、PP/DP 支持、piecewise CUDA graph 与 TF32 gate matmul 开关；其中 #20673 为 merged（2026-04-13），#22744 标题为 [NVIDIA] 且状态 open（启用 TF32 matmul，非 MACA 通用），#37045 标题为 Porting the TRTLLM minimax_allreduce_rms kernels（移植 TRTLLM kernel）。vLLM 侧有 hybrid float32 state、compile+piecewise CUDA graph、Eagle3、minimax_allreduce_rms 融合 pass 与 TritonFP8MoE 的 silu_and_mul_per_block_quant 接线。'
- id: llm-step35-history
  kind: doc
  section: Step 3.5：主干、MTP 与多模态
  scope:
    platforms: any
  evidence:
  - llm-step35-sg-support
  - llm-step35-sg-mtp
  - llm-step35-sg-allreduce
  - llm-step35-v-support
  - llm-step35-v-nvfp4
  - llm-step35-v-encodercg
  locator: sglang/step35/README.zh.md#L153-L195,L197-L231,L255-L280; vllm/step35/README.zh.md#L45-L84,L150-L175,L254-L305
  note: 'sglang #18084 新增 Step-3.5-Flash 主干 step3p5.py（1037 行）、MTP step3p5_mtp.py（336 行）与 config（97 行）；#18564 增加 multi-layer MTP（chain_mtp_hidden_states）；#22773 优化 MoE 层 allreduce（+59/-57）。vLLM #33523 引入 step3p5.py（894 行）、MTP（315 行）、tool/reasoning parser；#34478 加 NVFP4 量化支持；#42224 为 Step3VL 启用 encoder CUDA Graph（select_encoder_cudagraph_items）。'
- id: llm-internvl-history
  kind: doc
  section: InternVL：ViT 图、encoder DP 与预处理
  scope:
    platforms: any
  evidence:
  - llm-internvl-sg-preproc
  - llm-internvl-sg-pcg
  - llm-internvl-sg-vitcg
  - llm-internvl-v-loading
  - llm-internvl-v-pp
  - llm-internvl-v-threads
  - llm-internvl-v-compile
  - llm-internvl-sg-dp
  locator: sglang/internvl35/README.zh.md#L281-L305,L335-L358,L425-L458; vllm/internvl35/README.zh.md#L98-L131,L171-L194,L743-L767,L936-L960; sglang/internvl35/README.zh.md#L362-L387
  note: 'sglang #9795 将 InternVL 图像预处理迁到 GPU 侧（processors/internvl.py +141/-129，引入 decord gpu）；#13640 支持 piecewise CUDA graph；#13925 支持 vision encoder data parallel；#16732 新增 InternViTCudaGraphRunner（183 行）与模型接线。vLLM #7067 重构权重加载；#7860 纳入 PP_SUPPORTED_MODELS；#24519 用 set_default_torch_num_threads 限制图像变换 CPU 线程；#38049 给 vision encoder 加 torch.compile。'
- id: llm-llama4-history
  kind: doc
  section: Llama 4：路由、注意力与 vision
  scope:
    platforms: any
  evidence:
  - llm-llama4-sg-topk
  - llm-llama4-sg-attn
  - llm-llama4-sg-eagle
  - llm-llama4-sg-stream
  - llm-llama4-sg-qknorm
  - llm-llama4-v-topk
  - llm-llama4-v-fp8
  - llm-llama4-v-compile
  - llm-llama4-v-quant
  - llm-llama4-v-lora
  - llm-llama4-v-revert
  - llm-llama4-v-restore
  locator: sglang/llama4/README.zh.md#L136-L159,L233-L257,L314-L338,L721-L745,L874-L898; vllm/llama4/README.zh.md#L288-L311,L496-L529,L1019-L1052,L1109-L1133,L1190-L1214; vllm/llama4/README.zh.md#L1136-L1188
  note: 'Llama 4 的早期优化集中在 routing topk 与注意力 scale：sglang #5128 / vllm #16512 用 fast_topk 替换 torch.topk；#5127 用 _mul_attn_scale 与 torch.compile；#12811 在 shared experts overlap 中使用 fast stream 替代 current_stream；#25089 用 strided in-place fused QK RMSNorm 去掉冗余拷贝；#6985 支持 eagle3。vLLM 侧含 ModelOpt FP8 checkpoint 加载、vision encoder compile、量化 Q/K permutation 简化 #34471（后 #34997 revert、#35033 恢复修复）及 mllama4 LoRA tower/connector 支持。'
- id: llm-mistral-history
  kind: doc
  section: Mistral Small 4 / Large 3：格式、Eagle3 与 NVFP4
  scope:
    platforms: any
  evidence:
  - llm-mistral-sg-eagle
  - llm-mistral-sg-nvfp4
  - llm-mistral-sg-small4
  - llm-mistral-sg-opt
  - llm-mistral-v-format
  - llm-mistral-v-large3
  - llm-mistral-v-eagle
  - llm-mistral-v-lazy
  - llm-mistral-v-eaglemodel
  locator: sglang/mistral-small-4/README.zh.md#L200-L229,L259-L284,L405-L438,L520-L548; vllm/mistral-small-4/README.zh.md#L719-L745,L775-L814,L1256-L1289,L1575-L1603,L1633-L1662
  note: 'sglang #14466 新增 Mistral Large 3 Eagle（mistral_large_3_eagle.py +105 行）；#14485 NVFP4 支持；#20708 新增 Mistral Small 4（Pixtral）支持并重命名 MistralLarge3EagleModel；#24611 为 Mistral Large 添加 Triton FP8 W8A8 MoE 配置与 server_args 调整（配置文件名含 device_name=NVIDIA_H100_80GB_HBM3，仅 NVIDIA H100 80GB HBM3 专用，不可直接套用 MACA）。vLLM #28659 在存在 mistral 文件时默认走 mistral 格式；#29757 新增 Mistral Large 3/Ministral 3（config remap、tokenizer、Eagle 模型）；#36163 支持 dense-layer Eagle；#40043 避免 eager import mistral_common；#41024 新增 EagleMistralForCausalLM（mistral_eagle.py 166 行）。'
- id: llm-gemma4-history
  kind: doc
  section: Gemma 4：多模态架构、路由与后端选择
  scope:
    platforms: any
  evidence:
  - llm-gemma-sg-new
  - llm-gemma-sg-default
  - llm-gemma-sg-override
  - llm-gemma-v-new
  - llm-gemma-v-prefill
  - llm-gemma-v-embed
  - llm-gemma-v-routing
  - llm-gemma-v-vision
  locator: sglang/gemma4/README.zh.md#L42-L81,L179-L205,L208-L234; vllm/gemma4/README.zh.md#L57-L97,L190-L214,L485-L508,L538-L572,L602-L626
  note: 'sglang #21952 新增 Gemma 4（gemma4_causal.py +1009、mm +878、audio +873、vision +599、detector +445，共 35 文件 +6007/-70）；#25006 在 is_sm100_supported() 为真时把默认 attention backend 设为 trtllm_mha，随后 #25547 改为仅在未显式 override 时按 is_sm100_supported() 选 trtllm_mha、否则 triton，并尊重用户 override（sm100 专用默认，不可当作 MACA 默认）。vLLM #38826 实现 Gemma4（gemma4_mm.py +1341、gemma4.py +1239、tool parser +724，20 文件 +5051/-1）；#38879 Fast Prefill（KVSharingFastPrefillMetadata）；#39234 避免 embed_input_ids 触发 GPU/CPU 同步；#39083 增加 Triton fused Gemma4 routing kernel；#40534 为 sliding layers 增加受 window guard 保护的 bidirectional vision attention。'
- id: llm-metax-history
  kind: doc
  section: vLLM-MetaX 侧证据与边界
  scope:
    platforms: any
  evidence:
  - llm-mx-minimax
  - llm-mx-step35
  - llm-mx-internvl
  - llm-mx-llama4
  - llm-mx-mistral
  - llm-mx-gemma4
  locator: vllm_metax/minimax/README.zh.md#L10-L70; vllm_metax/step35/README.zh.md#L9-L27; vllm_metax/internvl35/README.zh.md#L9-L23; vllm_metax/llama4/README.zh.md#L9-L37; vllm_metax/mistral-small-4/README.zh.md#L9-L22; vllm_metax/gemma4/README.zh.md#L9-L36
  note: vllm_metax 文档生成于 2026-05-31，本地基线为 v0.17.0 邻近历史：MiniMax 有 MMEncoderAttention 重写（#216：显式设置 num_heads/head_size/scale/num_kv_heads/num_queries_per_kv，get_vit_attn_backend，view_qkv_to_4d）、_init_fp8_state（#253）、k_norm 在 total_num_kv_heads < tp_size 时的切分修复（#38191）；Step3.5 MTP 在 compute_logits 中改用 mtp_layer.lm_head.head 而非 shared_head.head；InternVL 仅有 processing/pooling 测试证据；Llama4 仅有 multimodal 测试与 batched chat template；Mistral 仅 offline_inference 示例；Gemma4 仅有 Gemma3 pythonic tool template（不支持 system message，需拼到首个 user 消息前缀）与生成/PPL/reranker 测试。均非独立 MetaX kernel patch 证据。
- id: llm-failures-boundaries
  kind: doc
  section: 失败模式、反例与证据边界
  scope:
    platforms: any
  evidence:
  - llm-minimax-sg-topk
  - llm-minimax-sg-parallel
  - llm-minimax-sg-pcg
  - llm-minimax-v-qknorm
  - llm-minimax-v-knorm
  - llm-internvl-v-threads
  - llm-llama4-v-quant
  - llm-mistral-sg-opt
  - llm-gemma-sg-override
  - llm-mx-minimax
  - llm-mx-gemma4
  - llm-minimax-sg-rmsnorm
  - llm-minimax-sg-allreduce
  - llm-minimax-sg-pcgfix
  - llm-gemma-sg-default
  - llm-llama4-v-revert
  - llm-llama4-v-restore
  locator: sglang/minimax/README.zh.md#L248-L266,L336-L360,L390-L415; vllm/llama4/README.zh.md#L1109-L1133; sglang/mistral-small-4/README.zh.md#L520-L548; sglang/gemma4/README.zh.md#L208-L234; vllm_metax/minimax/README.zh.md#L10-L70; vllm_metax/gemma4/README.zh.md#L9-L36; sglang/minimax/README.zh.md#L309-L387,L417-L442; sglang/gemma4/README.zh.md#L179-L205; vllm/llama4/README.zh.md#L1136-L1188
  note: '失败/反例：MiniMax 早期 topk 使用 use_grouped_topk=True 的临时写法后在 #14047 移除；#17826 在 #14416/#16483 之后才补 PP/DP 支持，说明融合 kernel 与并行支持需按版本核对；#18217 支持 piecewise graph 后 #18310（open）又修复 Dynamo 追踪 outplace_all_reduce 导致的 CUDA Graph+compile 崩溃。Llama4 量化 Q/K permutation 简化 #34471 被 revert 后由 #35033 重新带回；Gemma4 默认 attention backend 在 #25006（仅 is_sm100_supported() 时设 trtllm_mha）与 #25547（尊重 override，sm100 用 trtllm_mha、否则 triton）间调整；MiniMax #38191 的 k_norm 切分问题属于 correctness 前置条件。vllm_metax 证据多为测试/模板/单提交 diff，非完整性能或支持矩阵。'
---
## 覆盖范围与文档规模

> **结论**：MiniMax 的 RMSNormTP/QK norm 融合与并行支持需按版本核对（#20673 merged、#17826 open、#18310 open）；Step 3.5 以主干/MTP/多模态图为主；InternVL/Llama4/Mistral/Gemma4 各有 vision、量化与后端选择反例。其中 #22744（NVIDIA）、#37045（TRTLLM 移植）、#25006/#25547（sm100/trtllm_mha）与 NVIDIA H100 调优配置属其他平台专用，不能当作 MACA 通用能力；vllm_metax 侧仅测试/模板/示例级证据。

| 模型线 | sglang 卡数 | vllm 卡数 | vllm_metax 侧证据 |
|---|---:|---:|---|
| MiniMax | 41（26+15） | 35（31+4） | 3 张 PR 卡（#216/#253/#38191） |
| Step 3.5 | 8（4+4） | 7（5+2） | 仅 v0.17.0 MTP 提交记录 |
| InternVL 3.5 | 16（实际 PR 卡；源文档拆分 14+3 与总数 16 差 1） | 29（28+1） | processing/pooling 测试 |
| Llama 4 | 30（28+2） | 40（37+3） | multimodal 测试 + batched chat template |
| Mistral Small 4 / Large 3 | 17（14+3） | 52（44+8） | 离线推理示例 |
| Gemma 4 | 6（1+5） | 20（20+0） | Gemma3 tool template + 测试 |

统计来自各目录 README.zh.md 的“PR 覆盖总览”；vllm_metax 文档基线为本地 v0.17.0 邻近历史，生成时间 2026-05-31。

## MiniMax：融合、TP/DP/EP 与混合状态

- **MoE 路由清理**：sglang #14047 从 `minimax_m2.py` 的 topk 调用中删除 `use_grouped_topk=True`、`num_expert_group=1`、`topk_group=1` 三行临时兼容参数（+0/-3，涉及 `python/sglang/srt/layers/moe/topk.py`）。反例提示：分组 top-k 标志在早期代码里只是为硬编码 sigmoid 评分临时使用，不应无条件透传给 MiniMax。
- **TP RMSNorm 融合与通信**：
  - #14416（+189/-2）在 `minimax_m2.py` 内新增 `rmsnorm_sumsq_kernel_serial`、`rmsnorm_apply_kernel_serial`、`rms_sumsq_serial`、`rms_apply_serial`，把 TP 下 RMSNorm 的 sum-of-squares 与 apply 融合成 Triton kernel。
  - #16483（+8/-2）进一步在 `rms_sumsq_serial` 中用自定义 `sglang::cross_device_reduce_1stage` all-reduce 替换默认通信调用；来源注释称该一阶段 reduce 比通用 all-reduce 更快，但这是 PR 自述而非本地测量。
  - #20673（11 文件 +923/-82，`minimax_m2.py` +113/-21，merged / 2026-04-13）新增 `MiniMaxM2QKRMSNorm` 与 JIT `fused_parallel_qknorm`（来自 `sglang.jit_kernel.all_reduce`），把 TP QK norm 与 reduce 融合。
- **并行与图捕获**：
  - #17826（+167/-70，open）支持 MiniMax-M2 的 Pipeline/Data Parallel，扩展 `MiniMaxM2RMSNormTP` 的 `weight_loader`/`ebias_weight_loader`；#20067 在 M2.5 增加 dp attention、dp reduce scatter、FP4 all gather 与 AR fusion（`forward_normal`/`forward_prepare`）；#18217 支持 piecewise CUDA graph，随后 #18310（open，2026-02-05）修复 `outplace_all_reduce` 被 Dynamo 追踪导致 CUDA Graph + `torch.compile` 崩溃。
  - #22744（open，标题为 [NVIDIA] Support TF32 matmul to improve MiniMax gate gemm performance）为 MiniMax gate GEMM 增加 `--enable-tf32-matmul`（默认 `False`），在 `server_args.py`、`model_runner.py` 与文档中加入开关；实现通过 `torch.set_float32_matmul_precision("high")` 启用 TF32，属 NVIDIA 平台相关开关且尚未合入，不能当作 MACA 通用优化。
- **混合状态与编译（vLLM）**：#22928 为 Hybrid 模型（含 MiniMax）增加 float32 state 支持（`get_state_dtype`/`get_state_shape`）；#22589 为 MiniMax-Text 启用 compile 与 piecewise CUDA graph。
- **Kernel 与量化**：#31493 优化 MiniMax-M2/M2.1 QKNorm；#37045（merged，标题为 `[Kernel] Porting the TRTLLM minimax_allreduce_rms kernels`）新增 `minimax_qk_norm_fusion.py`（+340 行）与测试（+152 行），把 QK allreduce + RMS norm 替换为 Lamport 融合 kernel `minimax_allreduce_rms_qk`（面向 decode 小 batch）；这是移植 TRTLLM kernel 的实现，不是 MACA 专有或已验证 kernel；#42497 将 `silu_and_mul_per_block_quant` 接入 `TritonFP8MoE`（triton_moe.py +31/-12）；#37512 增加 Eagle3；#38191 修复 `total_num_kv_heads < tp_size` 时 k_norm 权重切分错误。

## Step 3.5：主干、MTP 与多模态

- **sglang 接入**：#18084 新增 `step3p5.py`（+1037 行：`Step3p5MLP`/`Step3p5MoEMLP`）、`step3p5_mtp.py`（+336 行：`SharedHead`、`get_spec_layer_idx_from_weight_name`）与 `configs/step3p5.py`（+97 行）。
- **多 token predictor**：#18564 为 Step3p5 实现标准 multi-layer MTP：在 `multi_layer_eagle_worker_v2.py` 增加 `self.chain_mtp_hidden_states = draft_arch in ["Step3p5MTP"]`，并在 `multi_layer_eagle_draft_extend_cuda_graph_runner.py` 的 `run_once` 中传递链式隐状态（两个文件 +21/-2 与 +10/-0）。
- **MoE allreduce**：#22773 优化 `step3p5.py` 的 MoE 层 allreduce（+59/-57），给相关模块增加可选 `tp_size` 参数。
- **vLLM 接入**：#33523 新增 `step3p5.py`（+894 行，含 `FP32ReplicatedLinear`）、`step3p5_mtp.py`（+315 行，`Step3p5AMultiTokenPredictorLayer`）、`step3p5_tool_parser.py`（+1511 行）、reasoning parser（+153 行）与 config（+100 行）；后续 #33690 修复 MTP 下 tool parser，#33755 整理 `Step3p5ForCausalLM` 测试。
- **量化与多模态图**：#34478 为 Step3.5-Flash 增加 NVFP4 量化支持（`step3p5.py` +71/-1，涉及 `load_weights`，测试面 `test_nvfp4_moe.py`）；#42224 为 Step3VL 启用 encoder CUDA Graph：`step3_vl.py` +323/-2，并在 `interfaces.py` 新增 `select_encoder_cudagraph_items` 接口。

## InternVL：ViT 图、encoder DP 与预处理

- **GPU 预处理**：sglang #9795 重写 `multimodal/processors/internvl.py`（+141/-129，`build_transform`/`resize_image`/`to_tensor`），把图像预处理从 CPU 路径迁到设备侧，引入 `decord` 的 GPU reader。
- **图捕获与并行**：#13640 支持 InternVL piecewise CUDA graph（5 文件 +103/-13）；#13925 支持 vision encoder data parallel（`internvl.py` +83/-25）；#16732 新增 `InternViTCudaGraphRunner`（+183 行）并接入模型 forward（+27/-3），把 ViT 前向做成 CUDA Graph。
- **vLLM 侧**：#7067 解耦并重构权重加载（`internvl.py` +28/-54、`intern_vit.py` +10/-1）；#7860 将 `InternVLChatModel` 纳入 `PP_SUPPORTED_MODELS`；#24519 用 `set_default_torch_num_threads` 限制图像变换时的 CPU 线程数以降低 CPU 争用（+16/-1）；#38049 通过 `@support_torch_compile` 与 `should_torch_compile_mm_encoder` 为 vision encoder 开启 `torch.compile`（`intern_vit.py` +11/-2）。
- **失败与注意**：来源记录显示 InternVL 历史上有 #8067（InternVL3 加载）、#9381（InternS1 图像 token）、#10375（normalization 精度）、#15086（embedding assignment）等正确性修复；使用 GPU 预处理与 ViT CUDA Graph 时要把这些前置修复纳入版本核对。

## Llama 4：路由、注意力与 vision

- **routing topk**：sglang #5128 与 vllm #16512 在 `custom_routing_function` 中用 `fast_topk(gating_output, topk, dim=-1)` 替换 `torch.topk`，其中 vLLM 版本针对 `topk=1` 优化并新增 `fast_topk` 导入。
- **attention 与编译**：sglang #5127 把 `_get_attn_scale`/`_mul_attn_scale` 整理为独立方法并用 `torch.compile` 包裹（+18/-12）；#25089 使用 strided in-place fused QK RMSNorm，去掉一次冗余拷贝（+22/-7）。
- **shared expert overlap**：sglang #12811 把 `alt_stream.wait_stream(self.device_module.current_stream())` 改为 `get_current_device_stream_fast()`（+3/-2），减少在共享专家与路由专家重叠路径上的 stream 获取开销。
- **投机解码与多模态**：sglang #6985 为 Llama 4 增加 eagle3 支持（7 文件 +139/-19，涉及 `set_eagle3_layers_to_capture`、`get_embed_and_head`）；vLLM #20419 支持 ModelOpt Llama4 FP8 checkpoint 部署（5 文件 +501/-35，包含权重重命名、KV cache 量化检查）；#30709 为 Llama4 vision encoder 加 compile；#35147 支持 mllama4 LoRA tower/connector（`get_mm_mapping` 等）。
- **量化反例**：vLLM #34471 简化量化 self-attn 的 Q/K permutation 逻辑（+29/-68），随后 #34997 revert，再由 #35033 带回并修复 Maverick 测试；说明量化权重重排改动需要同时覆盖多模型/多量化配置回归。

## Mistral Small 4 / Large 3：格式、Eagle3 与 NVFP4

- **sglang**：#14466 新增 Mistral Large 3 Eagle（`mistral_large_3_eagle.py` +105 行，`MistralLarge3ForCausalLMEagle`）；#14485 增加 NVFP4 支持；#20708 新增 Mistral Small 4（Pixtral）支持，并调整 `mistral_detector.py` 与 `MistralLarge3EagleModel` 命名；#21620 修复 config/weight 格式不匹配；#24611 为 Mistral Large 增加 Triton FP8 W8A8 MoE 调优配置（两份 146 行 JSON 配置与 `server_args.py` 调整，配置文件名含 `device_name=NVIDIA_H100_80GB_HBM3`，仅 NVIDIA H100 80GB HBM3 专用，不可直接套用 MACA）。
- **vLLM**：#28659 当目录中存在相关文件时默认把 load/config/tokenizer 切到 `mistral` 格式；#29757 新增 Mistral Large 3 与 Ministral 3（16 文件 +724/-30，新增 `mistral_large_3_eagle.py` +165、`mistral_large_3.py` +63、config remap 与 tokenizer 改动）；#33939 为 `Mistral3ForConditionalGeneration` 启用 Eagle3；#36163 支持 dense-layer Eagle 配置（`_remap_moe_args`/`_remap_mistral_mla_args` +23）；#40043 以 lazy import 避免 eager 导入 `mistral_common`；#41024 新增 `EagleMistralForCausalLM`（`mistral_eagle.py` +166 行）。
- **注意**：Mistral 线有大量 parser（tool/reasoning）修复与 `mistral_common` 版本适配（#19193、#26358、#36971 等），优化或改模型时应把这些版本依赖纳入验证。

## Gemma 4：多模态架构、路由与后端选择

- **sglang 接入**：#21952 新增 Gemma 4（35 文件 +6007/-70）：`gemma4_causal.py` +1009、`gemma4_mm.py` +878、`gemma4_audio.py` +873、`gemma4_vision.py` +599、`gemma4_detector.py` +445，另有 processor 与测试面；`Gemma4Router` 与 `get_attention_sliding_window_size` 是文本路径的核心符号。
- **attention backend 默认值变化**：#25006 在 `server_args.py` 的模型特定调整中，仅当 `is_sm100_supported()` 为真时为 Gemma4 设 `attention_backend = "trtllm_mha"`（否则沿用 triton）；#25547 改成仅在未显式 override 时按 `is_sm100_supported()` 选 `trtllm_mha`、否则 `triton`，并尊重用户显式 override（+22/-5）。这是“默认值覆盖用户参数”的典型反例，也是 sm100 专用默认，不能当作 MACA 默认。
- **vLLM 实现与优化**：#38826 实现 Gemma4 架构（MoE、多模态、reasoning、tool-use；20 文件 +5051/-1，含 `gemma4_mm.py` +1341、`gemma4.py` +1239、tool parser +724、utils +292）；#38879 启用 Fast Prefill 优化（`KVSharingFastPrefillMetadata`，+369/-47）；#39234 修复 `embed_input_ids` 中触发 GPU/CPU 同步的问题（+3/-2）；#39083 新增 Triton fused Gemma4 routing kernel（`_gemma4_routing_kernel`/`gemma4_fused_routing_kernel_triton`，+122/-16，测试 +57）；#40534 为 sliding layers 增加 bidirectional vision attention 与 window guard（+59 行）。
- **失败与修复**：#40411 修复 multimodal embedder norm 顺序与 HF 参考不一致；#41206 修复 MoE expert 权重重映射；#39842 修复 PT 模型重复输出（dynamic BOS injection）。

## vLLM-MetaX 侧证据与边界

这些证据只说明 v0.17.0 邻近的测试/模板/示例级覆盖，不构成当前版本支持；若要在源码层面核对模型 override 与支持面，跳转 [vLLM-MetaX 参数覆盖与源码判读速查](../../vllm/guides/model-support-and-overrides.md)；若要把权重下载或参数量估算纳入复现实验，跳转 [模型下载工具与参数量/精度估算指南](../../shared/guides/model-download-tools-and-param-estimate.md)。

- **MiniMax**：v0.17.0 邻近历史包含三条具体记录：
  - #216（提交 `63abeab`）：`MacaMMEncoderAttention.__init__()` 不再走父类构造，而是显式设置 `num_heads`、`head_size`、`scale`、`num_kv_heads`、`num_queries_per_kv`；新增 `get_vit_attn_backend(head_size, dtype)`；`_forward_fa()` 用 `view_qkv_to_4d` 替代 `maybe_reshape_qkv_to_4d`，并将非目标平台的同类注意力分支标志固定为 False；同时带 `test_minimax_vl_01.py` 测试。
  - #253（提交 `48895bc`）：在 `mm_encoder_attention.py` 初始化尾部新增 `self._init_fp8_state()`，补齐 FP8 多模态 attention 状态。
  - #38191（提交 `812b9aa`）：修复 `MiniMaxM2Attention` 在 `total_num_kv_heads < tp_size` 时 `k_norm` 权重切分错误，属于 correctness 前置基线而非性能 patch。
- **Step 3.5**：#96e6291（v0.17.0）的 `vllm_metax/models/step3p5_mtp.py` 中，`compute_logits` 从注释提示的 `mtp_layer.shared_head.head` 改为实际使用 `mtp_layer.lm_head.head` 与 `mtp_layer.lm_head(hidden_states)`，说明 MTP 头接线在 MetaX 分支被改过。
- **InternVL / Llama 4 / Mistral / Gemma 4**：仅测试、模板或示例级证据：
  - InternVL：v0.17.0 改动覆盖 `test_internvl.py` 与 `test_intern_vit.py`（processing 与 pooling），无独立模型 patch。
  - Llama 4：v0.17.0 带过 `test_mllama.py`/`test_llama4.py`/`test_mllama4.py` 等多模态生成与处理测试；#181（提交 `7ffabe4`）新增 `tool_chat_template_llama3.1_json.jinja` 与 `tool_chat_template_llama3.2_json.jinja` 两个 batched e2e 工具调用模板。
  - Mistral：v0.17.0 纳入 `examples/offline_inference/mistral-small.py`。
  - Gemma 4：#112（提交 `0a392da`）新增 `examples/tool_chat_template_gemma3_pythonic.jinja`，模板说明 Gemma 不支持 system message，需要把 system 内容拼到首个 user message 前缀，并要求 Python 风格 tool-call（`func_name(arg=value)`）；#216 改动只覆盖 Gemma 生成、PPL、reranker/pooling 测试。

## 失败模式、反例与证据边界

- **融合 kernel 与并行支持不同步**：MiniMax 的 RMSNormTP/QKNorm 融合在 #14416/#16483/#20673（merged），#17826（open）才补 PP/DP；#18217 支持 piecewise graph 后 #18310（open）紧接着修复 Dynamo 追踪 outplace all_reduce 导致的 CUDA Graph+compile 崩溃。移植融合前需先确认目标版本的并行与图捕获分支。
- **临时参数/默认值覆盖**：#14047 删除 `use_grouped_topk=True` 等临时 topk 参数，说明早期 MiniMax 路由配置是权宜实现；Gemma4 #25006 在 `is_sm100_supported()` 为真时设置 `trtllm_mha`，#25547 才改为尊重用户 override，并在非 sm100 时回退 `triton`。
- **量化重排的回归风险**：Llama4 #34471 的 Q/K permutation 简化被 revert（#34997）后重新落地（#35033）；Gemma4 #40411/#41206 分别修复 vision embedder norm 顺序与 MoE expert 权重重映射；Gemma4 #39234 修复 `embed_input_ids` 的 GPU/CPU 同步——这些都属于“功能正确但实现细节易错”的路径。
- **预处理与线程争用**：InternVL #24519 显示图像变换默认线程可能引发 CPU 争用；#9795 虽把预处理迁到设备侧，但同时引入 `decord` GPU reader 依赖。
- **版本/基线边界**：vllm_metax 文档仅覆盖本地 v0.17.0 邻近历史，且 MiniMax #216 重写的是多模态 encoder attention、Step3.5 只记录 MTP 头接线；不能据此推断这些模型在最新 vLLM-MetaX 的验证状态或性能。sglang/vllm 文档为 2026-05-19 复核的 PR 审计，类别由启发式脚本生成，个别模型支持 PR 会被归为文档/测试/CI；PR 标题中的性能描述未在本地复现。
- **未覆盖**：本卡不含 Qwen、DeepSeek、GLM、Kimi 线（见各自历史卡）；不含实际 checkpoint 权重、机器 SKU、吞吐/延迟实测与量化精度数值。

## 相关卡

- [模型 PR 优化历史知识库总览](../concepts/model-pr-optimization-history.md)
- [Qwen 系模型上游优化历史](qwen-family-history.md)
- [DeepSeek 系模型上游优化历史](deepseek-family-history.md)
- [GLM 系模型上游优化历史](glm-family-history.md)
- [Kimi 系模型上游优化历史](kimi-family-history.md)
- [vLLM-MetaX 参数覆盖与源码判读速查](../../vllm/guides/model-support-and-overrides.md)
- [模型下载工具与参数量/精度估算指南](../../shared/guides/model-download-tools-and-param-estimate.md)
