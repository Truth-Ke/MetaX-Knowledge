---
type: Optimization
title: DeepSeek 系模型上游优化历史（V3/R1 / V3.1 / V3.2 / V4）
description: 基于源仓 4 个 sglang 文档、4 个 vllm 文档与 3 个 vllm_metax 文档的 PR 审计记录，汇总 DeepSeek V3/R1、V3.1、V3.2、V4 的 MLA/MoE/稀疏注意力/MTP/融合内核优化方向、vLLM-MetaX 的 v0.17.0/v0.18.0 本地适配以及 PR 标题级证据边界。
tags:
- task.lookup
- task.optimization
- topic.model_architecture
- topic.attention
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
- key: ds-sg-v3r1-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v3-r1/README.zh.md#L68-L70
  role: reference
- key: ds-sg-v3r1-mtp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v3-r1/README.zh.md#L601-L627
  role: reference
- key: ds-sg-v3r1-gate
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v3-r1/README.zh.md#L1121-L1162
  role: reference
- key: ds-sg-v3r1-shared
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v3-r1/README.zh.md#L1163-L1189
  role: reference
- key: ds-sg-v3r1-align
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v3-r1/README.zh.md#L1217-L1258
  role: reference
- key: ds-sg-v3r1-fuse-qkva
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v3-r1/README.zh.md#L1785-L1811
  role: reference
- key: ds-sg-v3r1-fuse-mla-cache
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v3-r1/README.zh.md#L1901-L1940
  role: reference
- key: ds-sg-v3r1-dual-stream
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v3-r1/README.zh.md#L2095-L2121
  role: reference
- key: ds-sg-v32-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v32/README.zh.md#L73-L75
  role: reference
- key: ds-sg-v32-indexer-size
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v32/README.zh.md#L508-L546
  role: reference
- key: ds-sg-v32-fuse-wk
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v32/README.zh.md#L1287-L1322
  role: reference
- key: ds-sg-v32-mha-path
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v32/README.zh.md#L1440-L1478
  role: reference
- key: ds-sg-v32-tp-dp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v32/README.zh.md#L2044-L2086
  role: reference
- key: ds-sg-v32-indexer-ks
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v32/README.zh.md#L2176-L2215
  role: reference
- key: ds-sg-v32-dual-stream
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v32/README.zh.md#L3442-L3477
  role: reference
- key: ds-sg-v32-weights-proj
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v32/README.zh.md#L5057-L5092
  role: reference
- key: ds-sg-v4-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v4/README.zh.md#L3-L19
  role: reference
- key: ds-sg-v4-mhc
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v4/README.zh.md#L994-L1046
  role: reference
- key: ds-sg-v4-kvcomp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v4/README.zh.md#L1144-L1196
  role: reference
- key: ds-sg-v4-silu-quant
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v4/README.zh.md#L1197-L1225
  role: reference
- key: ds-sg-v4-megamoe
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v4/README.zh.md#L1406-L1459
  role: reference
- key: ds-sg-v4-pp-pd
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v4/README.zh.md#L1589-L1641
  role: reference
- key: ds-sg-v4-autotune
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v4/README.zh.md#L1876-L1906
  role: reference
- key: ds-sg-v4-swigu
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v4/README.zh.md#L644-L670
  role: reference
- key: ds-sg-v4-nan
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v4/README.zh.md#L1961-L1986
  role: reference
- key: ds-vl-v3r1-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v3-r1/README.zh.md#L29-L33
  role: reference
- key: ds-vl-v3r1-mla-qkv
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v3-r1/README.zh.md#L138-L180
  role: reference
- key: ds-vl-v3r1-routed-scale
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v3-r1/README.zh.md#L235-L275
  role: reference
- key: ds-vl-v3r1-indexer-chunk
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v3-r1/README.zh.md#L363-L389
  role: reference
- key: ds-vl-v3r1-topk-row
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v3-r1/README.zh.md#L444-L470
  role: reference
- key: ds-vl-v3r1-sparse-fp8
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v3-r1/README.zh.md#L606-L632
  role: reference
- key: ds-vl-v3r1-minlat
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v3-r1/README.zh.md#L858-L884
  role: reference
- key: ds-vl-v3r1-router-gemm
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v3-r1/README.zh.md#L911-L937
  role: reference
- key: ds-vl-v3r1-qkva-op
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v3-r1/README.zh.md#L938-L964
  role: reference
- key: ds-vl-v3r1-fused-wp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v3-r1/README.zh.md#L1065-L1097
  role: reference
- key: ds-vl-v3r1-persistent-topk
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v3-r1/README.zh.md#L1134-L1160
  role: reference
- key: ds-vl-v3r1-multistream
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v3-r1/README.zh.md#L1161-L1200
  role: reference
- key: ds-vl-v32-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v32/README.zh.md#L24-L28
  role: reference
- key: ds-vl-v32-25999
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v32/README.zh.md#L113-L139
  role: reference
- key: ds-vl-v32-26763
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v32/README.zh.md#L167-L193
  role: reference
- key: ds-vl-v32-27532
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v32/README.zh.md#L389-L415
  role: reference
- key: ds-vl-v32-38684
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v32/README.zh.md#L954-L986
  role: reference
- key: ds-vl-v32-37421
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v32/README.zh.md#L1023-L1049
  role: reference
- key: ds-vl-v32-35968
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v32/README.zh.md#L1050-L1089
  role: reference
- key: ds-sg-v31-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v31/README.zh.md#L26-L30
  role: reference
- key: ds-vl-v4-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L3-L43
  role: reference
- key: ds-vl-v4-topk-bf16
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L96-L137
  role: reference
- key: ds-vl-v4-multistream
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L321-L356
  role: reference
- key: ds-vl-v4-bugs
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L384-L532
  role: reference
- key: ds-vl-v4-fusions
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L560-L827
  role: reference
- key: ds-vl-v4-late1
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L917-L1047
  role: reference
- key: ds-vl-v4-late2
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L1210-L1299
  role: reference
- key: ds-vl-v4-late3
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L1416-L1451
  role: reference
- key: ds-vl-v4-late4
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L1721-L1914
  role: reference
- key: ds-vl-v31-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v31/README.zh.md#L14-L18
  role: reference
- key: ds-vl-v31-deepgemm
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v31/README.zh.md#L61-L208
  role: reference
- key: ds-mx-v4
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/deepseek-v4/README.zh.md#L21-L99
  role: reference
- key: ds-mx-v32
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/deepseek-v32/README.zh.md#L10-L105
  role: reference
- key: ds-mx-v3r1
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/deepseek-v3-r1/README.zh.md#L1-L57
  role: reference
- key: ds-vl-v4-fp4-cvt
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L497-L531
  role: reference
aliases:
- deepseek-family-history
- DeepSeek 模型优化历史
- DeepSeek-V3.2 PR history
- DeepSeek-V4 PR history
- DeepSeek MLA MTP 优化历史
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: coverage-lines
  kind: doc
  section: 覆盖范围与版本线
  scope:
    platforms: any
  evidence:
  - local-manifest
  - ds-sg-v3r1-overview
  - ds-sg-v32-overview
  - ds-sg-v4-overview
  - ds-vl-v3r1-overview
  - ds-vl-v32-overview
  - ds-vl-v4-overview
  - ds-vl-v31-overview
  - ds-mx-v4
  - ds-mx-v32
  - ds-mx-v3r1
  locator: sglang/deepseek-v3-r1/README.zh.md#L68-L70; sglang/deepseek-v32/README.zh.md#L73-L75; sglang/deepseek-v4/README.zh.md#L3-L19; vllm/deepseek-v4/README.zh.md#L3-L43; vllm_metax/deepseek-v4/README.zh.md#L21-L99
  note: '源仓 PR 历史覆盖 sglang 的 deepseek-v3-r1(240 卡)、v3.1(31)、v3.2(244)、v4(53)，vllm 的 deepseek-v3-r1(40)、v3.1(5)、v3.2(38)、v4(44)，以及 vllm_metax 的 deepseek-v4(4 张 PR 卡：#257/#237/#235/#218)、deepseek-v32(6 张 PR 卡)、deepseek-v3-r1(以 5 个提交/版本条目记录 MTP)。sglang/deepseek-v3-r1 与 deepseek-v31 的 README 覆盖总览拆分项相加（128+113、6+26）比自报总数（240、31）各多 1，按实际 `### PR #` 清点为 240/31；本卡以实际卡数记录并注明源文档差额。sglang/vllm 文档头声明 2026-05-19 按上游快照复核；vllm_metax 文档生成于 2026-05-31，基线为本地 vllm_metax v0.17.0 邻近历史。'
- id: v3r1-mla-moe
  kind: doc
  section: V3/R1：MLA 融合、MoE 路由与 MTP
  scope:
    platforms: any
  evidence:
  - ds-sg-v3r1-mtp
  - ds-sg-v3r1-gate
  - ds-sg-v3r1-shared
  - ds-sg-v3r1-align
  - ds-sg-v3r1-fuse-qkva
  - ds-sg-v3r1-fuse-mla-cache
  - ds-sg-v3r1-dual-stream
  - ds-vl-v3r1-mla-qkv
  - ds-vl-v3r1-routed-scale
  - ds-vl-v3r1-minlat
  - ds-vl-v3r1-router-gemm
  - ds-vl-v3r1-qkva-op
  - ds-mx-v3r1
  locator: sglang/deepseek-v3-r1/README.zh.md#L601-L627,L1121-L1258,L1785-L1811,L1901-L1940,L2095-L2121; vllm/deepseek-v3-r1/README.zh.md#L138-L180,L235-L275,L858-L964; vllm_metax/deepseek-v3-r1/README.zh.md#L21-L57
  note: 'V3/R1 的可复用优化主线是：①MTP/NextN：sglang #3582 在 deepseek_v2.py 增加 is_nextn 与 target_verify/draft_extend 分支；vllm_metax 的 deepseek_mtp.py 在 v0.9.1 首次引入约 282 行，含 SharedHead/DeepSeekMultiTokenPredictorLayer/DeepSeekMultiTokenPredictor/DeepSeekMTP，eh_proj 拼接 inputs_embeds 与 previous_hidden_states，compute_logits 经 shared_head.head 再进 logits_processor。②MLA 侧：sglang #5619 将 q_a_proj 与 kv_a_proj 合为 fused_qkv_a_proj_with_mqa，输出维 q_lora_rank+kv_lora_rank+qk_rope_head_dim；#5748 把 MLA set kv cache 写入融进 set_mla_kv_buffer_kernel（memory_pool +87 行）；#5977 用 alt_stream 双流重叠 qk norm；vllm #21116 加 MergedReplicatedLinear 做 fused MLA QKV + strided layernorm。③MoE 侧：sglang #4530 新增 deepseek 风格 fused moe group gate kernel（moe_fused_gate.cu +447 行）；#4918 支持 shared experts fusion；#5086 重写 moe_align_block_size_kernel 降低小批量开销；vllm #23123 把 routed_scaling_factor 传入 grouped topk；#35751 用 custom op + fake impl 包装 QKVAProj GEMM 以便 torch.compile；#34758/#34302 标题分别声称 0.5% E2E 与 6% B1 收益（#34302 标题为 [ModelBash][DSV3] Add
    TRTLLM DSV3 Router GEMM kernel，属 TRTLLM 路径；收益数字为上游标题声明，未本地复现，不是 MACA 通用实现）。'
- id: v31-notes
  kind: doc
  section: V3.1：以解析/适配为主，DeepGEMM 尺度修复
  scope:
    platforms: any
  evidence:
  - ds-sg-v3r1-overview
  - ds-vl-v31-overview
  - ds-vl-v31-deepgemm
  - ds-vl-v3r1-indexer-chunk
  - ds-vl-v3r1-topk-row
  - ds-vl-v3r1-sparse-fp8
  - ds-vl-v3r1-persistent-topk
  - ds-vl-v3r1-multistream
  - ds-mx-v3r1
  - ds-sg-v31-overview
  locator: vllm/deepseek-v31/README.zh.md#L14-L18,L61-L101,L181-L208; sglang/deepseek-v31/README.zh.md#L26-L30
  note: 'V3.1 在 vllm 只有 5 张卡，重点在量化尺度：PR #23666 标题为 [Feature] Add Hopper DeepGEMM E8M0 for DeepSeekV3.1 scale_fmt，diff 把 is_blackwell_deep_gemm_e8m0_used 改为 is_deep_gemm_e8m0_used；该 PR 属于 Hopper/特定 GPU 的 DeepGEMM E8M0 路径，不能当作 MACA 通用优化。#32361 修复 DeepSeek-V3.1 与 DeepGEMM 不兼容的 scale shape，另有 #29867 修复静态 per-tensor scaling 溢出；sglang 的 31 张 V3.1 卡以 thinking/tool parser、模板与评测为主，不是性能主线。V3.2 的 indexer prefill chunking(#25999)、top_k_per_row(#26763)、FP8 KV 稀疏 prefill(#27532)、Persistent TopK(#37421)、multi-stream indexer overlap(#35968) 在 vllm/deepseek-v3-r1 文档中也归在下游覆盖。'
- id: v32-sparse-attn
  kind: doc
  section: V3.2：稀疏注意力/DSA indexer 路径
  scope:
    platforms: any
  evidence:
  - ds-sg-v32-indexer-size
  - ds-sg-v32-fuse-wk
  - ds-sg-v32-mha-path
  - ds-sg-v32-tp-dp
  - ds-sg-v32-indexer-ks
  - ds-sg-v32-dual-stream
  - ds-sg-v32-weights-proj
  - ds-vl-v3r1-indexer-chunk
  - ds-vl-v3r1-topk-row
  - ds-vl-v3r1-sparse-fp8
  - ds-vl-v3r1-fused-wp
  - ds-vl-v3r1-persistent-topk
  - ds-vl-v3r1-multistream
  - ds-mx-v32
  - ds-vl-v32-25999
  - ds-vl-v32-26763
  - ds-vl-v32-27532
  - ds-vl-v32-38684
  - ds-vl-v32-37421
  - ds-vl-v32-35968
  locator: sglang/deepseek-v32/README.zh.md#L508-L546,L1287-L1322,L1440-L1478,L2044-L2086,L2176-L2215,L3442-L3477,L5057-L5092; vllm/deepseek-v32/README.zh.md#L113-L139; vllm/deepseek-v32/README.zh.md#L167-L193; vllm/deepseek-v32/README.zh.md#L389-L415; vllm/deepseek-v32/README.zh.md#L954-L986; vllm/deepseek-v32/README.zh.md#L1023-L1049; vllm/deepseek-v32/README.zh.md#L1050-L1089
  note: 'V3.2 的优化集中在 NSA/DSA indexer 与稀疏 attention：sglang #11309 把 indexer KV cache 计入 KV 容量估算（改 model_runner.py/memory_pool.py/server_args.py）；#12094 在 FP4 路径把 indexer 的 wk 与 weight_proj 融合；#11892 增加短序列 prefill 的自适应 MHA 路径；#13646 支持 pure TP 与部分 DP attention；#13812 用融合 Triton kernel 优化 indexer K/S buffer 访问（index_buf_accessor.py +318 行，新增 554 行测试）；#16637 在 dual_stream decode 中重叠 indexer weights_proj；#19041 通过去 FP32 精度损失改进 weights_proj 质量。vllm 对应有 #25999 indexer prefill chunking、#26763 top_k_per_row 精简（+13/-49，sparse_attn_indexer 删 8 行）、#27532 FP8 KV cache 走 sparse prefill kernel、#38684 indexer 融合 weights projection、#37421 CUDAGraph-safe persistent TopK（标题称 dynamic per-row dispatch）、#35968 multi-stream indexer overlap（closed 未合并）。'
- id: v4-fusions
  kind: doc
  section: V4：MHC/KV 压缩/融合内核与预填充路径
  scope:
    platforms: any
  evidence:
  - ds-sg-v4-mhc
  - ds-sg-v4-kvcomp
  - ds-sg-v4-silu-quant
  - ds-sg-v4-megamoe
  - ds-sg-v4-pp-pd
  - ds-sg-v4-autotune
  - ds-sg-v4-swigu
  - ds-sg-v4-nan
  - ds-vl-v4-topk-bf16
  - ds-vl-v4-multistream
  - ds-vl-v4-fusions
  - ds-vl-v4-late1
  - ds-vl-v4-late2
  - ds-vl-v4-late3
  - ds-vl-v4-late4
  - ds-vl-v4-fp4-cvt
  locator: sglang/deepseek-v4/README.zh.md#L994-L1046,L1144-L1196,L1197-L1225,L1406-L1459,L1589-L1641,L1876-L1906,L644-L670,L1961-L1986; vllm/deepseek-v4/README.zh.md#L96-L137,L321-L356,L560-L646,L781-L827,L917-L1047,L1210-L1299,L1416-L1451,L1721-L1914; vllm/deepseek-v4/README.zh.md#L497-L531
  note: 'V4 在 sglang/vllm 两侧都出现细粒度融合与稳定性并行的模式：sglang #24775 优化 MHC pipeline（DeepGemm、fused norm、fused hc_head，+512/-73）；#24890 移植 KV Compression V2（23 文件 +5201/-438，新增 c128_online_v2.cuh 等）；#24897 把 SiLU+clamp+FP8 quant 融合到 deepseek_v2.py；#25052 加入 w4a4 MegaMoE；#24704 补 PP/PD 支持；#25569 增加 fused MoE Triton autotune；sglang #25733 标题限定 on Blackwell，通过把 fp8_einsum 输入 scale 转 ue8m0 修复 V4-Pro NaN（Blackwell 平台特定修复，不能当作 MACA 通用修复）；#23776 为 DeepseekV2MLP 增加 swiglu_limit clamp。vllm 对应 #40811 persistent topK 增加 BF16 输入（open）、#41061 pre-attn GEMM 双流重叠、#41015 用 cvt PTX 做 FP32->FP4（PTX/CUDA 专属，MACA 不可直接套用）、#41255 head_compute_mix_kernel、#41443 pre-attn GEMM 开关、#41428 改进 fused Indexer Q quant、#41263 低时延 norm+router 融合、#41536 fused mhc_post_pre、#40392 MLA RoPE+KV cache+q_concat 融合、#42604 为 DeepSeekV4-Pro 开启 full/piecewise CUDA graph、#43004-#43077 将模型迁移至 vllm/models/deepseek_v4/。'
- id: metax-fork-adaptation
  kind: doc
  section: vLLM-MetaX 侧适配（v0.17.0 邻近历史）
  scope:
    platforms: any
  evidence:
  - ds-mx-v4
  - ds-mx-v32
  - ds-mx-v3r1
  locator: vllm_metax/deepseek-v4/README.zh.md#L32-L99; vllm_metax/deepseek-v32/README.zh.md#L23-L105; vllm_metax/deepseek-v3-r1/README.zh.md#L21-L57
  note: 'vllm_metax 文档记录的真实 diff 以 v0.17.0 邻近基线为限：①DeepSeek-V4 #257（提交 cad4809）新增 fused_deepseek_v4_qnorm_rope_kv_insert_kernel.cu 与 bf16 版本、pluggable_layer/deepseek_v4_attention.py、models/deepseek_v4.py；kernel 常量 HEAD_DIM=512、ROPE_DIM=64、NOPE_DIM=448、QUANT_BLOCK=64，Q side 做 per-head RMSNorm+GPT-J RoPE，KV side 做 GPT-J RoPE+UE8M0 FP8 quant+paged cache insert，grid/warp 以 head_slot < num_heads_q 走 Q 分支、== 走 KV 分支；#237 在 mla/indexer.py 配合新 deep_gemm 的 scheduler metadata buffer；#235 将 DSV32 bf16 sparse MLA forward 按 prefill/decode 拆分；#218 跟随 v0.18.0 升级 sparse MLA/indexer。②DeepSeek-V3.2 #229 修 int8_w8a8 MLA chunk_prefill 崩溃（仅 use_fp8_prefill 时做 to(_kv_b_proj_w_dtype)，注释称临时方案）；#230 把 FA block size 从 MultipleOf(16) 枚举为 [16,32,64,128,256]；#239 在 grouped_topk_router.py 对 topk==8/9、num_expert_group==8、topk_group==4 的 DeepSeek 形状优先调用 mx_ops.sgl_fused_moe_gate_opt；#224 新增 speculative_decode_perf.py 处理变长投机解码；#227 修 FlashInfer attention backend 参数崩溃；#216 迁移到 v0.17.0。'
- id: failures-and-boundaries
  kind: doc
  section: 失败模式、反例与证据边界
  scope:
    platforms: any
  evidence:
  - ds-vl-v4-bugs
  - ds-vl-v3r1-multistream
  - ds-sg-v4-swigu
  - ds-sg-v4-nan
  - ds-mx-v32
  - ds-mx-v4
  - ds-vl-v4-late1
  - ds-vl-v4-late2
  locator: vllm/deepseek-v4/README.zh.md#L384-L532; vllm/deepseek-v3-r1/README.zh.md#L1161-L1200; sglang/deepseek-v4/README.zh.md#L644-L670,L1961-L1986; vllm_metax/deepseek-v32/README.zh.md#L62-L105; vllm/deepseek-v4/README.zh.md#L917-L1047,L1210-L1299
  note: '反例与失败路径：vllm #41090 AOT compile cache 加载导致 DeepseekV4 import error；#41135 触发 inductor error（fused_inv_rope_fp8_quant.py）；#41148 修复 DSv4 RoPE cache 重复初始化；#42169 修复未对齐 max-model-len 的 topk 数值问题；#42320 修复 MTP HC state 处理；#35968 multi-stream indexer overlap 处于 closed，不应视为已合并方案；sglang #25733 是标题限定 on Blackwell 的 V4-Pro NaN 修复（把 fp8_einsum 输入 scale 转 ue8m0；仅该平台限定，不能当作 MACA 通用修复）；#23776 是 swiglu_limit clamp 缺失导致输出异常数字的修复。vllm_metax #229 注释自述是临时方案，vllm_metax 文档以标题/文件级证据为主且无运行时测量。这些 PR 记录不能外推为当前上游版本或 MetaX 平台上的已验证性能/支持。'
---
## 覆盖范围与版本线

> **结论**：可复用优化主线集中在 V3/R1 的 MLA/MoE/MTP 与 V3.2 的 DSA indexer；V3.1 偏解析器与量化尺度修复；V4 融合 kernel 多来自上游且带平台限定（Hopper/Blackwell/TRTLLM/PTX），vLLM-MetaX 侧仅 v0.17.0 邻近历史。引用时必须保留平台与状态限定，不能外推为 MACA 实测支持。

本卡汇总源仓 `model-pr-optimization-history` 中 DeepSeek 系 11 篇中文历史文档（sglang 4、vllm 4、vllm_metax 3）的 PR 审计记录：

| 框架 | 模型线 | PR 卡数 | 文档基线/备注 |
|---|---|---:|---|
| sglang | deepseek-v3-r1 | 240 | 源文档拆分 128 + 113（相加 241，与自报总数 240 差 1）；按实际 `### PR #` 清点 240；2026-05-19 复核 |
| sglang | deepseek-v31 | 31 | 源文档拆分 6 + 26（相加 32，与自报总数 31 差 1）；按实际 `### PR #` 清点 31 |
| sglang | deepseek-v32 | 244 | 120 + 124；2026-05-19 复核 |
| sglang | deepseek-v4 | 53 | 23 + 30；2026-05-19 复核 |
| vllm | deepseek-v3-r1 | 40 | 35 + 5；文档内还收录 V3.2 相关 PR |
| vllm | deepseek-v31 | 5 | 1 + 4 |
| vllm | deepseek-v32 | 38 | 29 + 9 |
| vllm | deepseek-v4 | 44 | 11 + 33；2026-05-19 复核 |
| vllm_metax | deepseek-v4 / v32 / v3-r1 | 4 / 6 / 5 条目 | 2026-05-31 生成，基线本地 v0.17.0 邻近历史 |

PR 号在 sglang、vllm、vllm_metax 三个命名空间下分别编号；同一上游 PR 可能同时出现在 v3-r1 与 v3.2 文档中。所有记录是文档级 PR 审计证据，不是运行时基准。需要把历史线索对应到 vLLM-MetaX 当前源码入口/override 判读时，跳转 [vLLM-MetaX 参数覆盖（override）与源码判读速查](../../vllm/guides/model-support-and-overrides.md)；需要 PR 库结构、查询脚本与分类统计规则时，跳转 [模型 PR 优化历史知识库总览](../concepts/model-pr-optimization-history.md)。

## V3/R1：MLA 融合、MoE 路由与 MTP

- **MLA 融合**：sglang #5619 把 `q_a_proj` 与 `kv_a_proj` 合并为 `fused_qkv_a_proj_with_mqa`，输出维改为 `q_lora_rank + kv_lora_rank + qk_rope_head_dim`（`deepseek_v2.py` +78/-25，涉及 `__init__`、`forward_normal`、`forward_absorb`）。sglang #5748 把 MLA set KV cache 写入融进 `set_mla_kv_buffer_kernel`/`set_mla_kv_buffer_triton`（`memory_pool.py` +87 行）。vllm #21116 在 `linear.py` 新增 `MergedReplicatedLinear`，做 fused MLA QKV + strided layernorm（7 文件 +214/-66）。
- **双流重叠**：sglang #5977 在 `deepseek_v2.py` 加 `alt_stream` 参数并在 `forward_absorb` 重叠 qk norm（+26/-6）；vllm #35968 也尝试 multi-stream indexer overlap，但状态为 closed。
- **MoE 路由与 grouped gate**：sglang #4530 新增 `moe_fused_gate.cu`（+447 行）与 `biased_grouped_topk_org`/`moe_fused_gate` 绑定；#4918 支持 shared experts fusion（`deepseek_v2.py` +81/-5，14 文件 +536/-36）；#5086 重写 `moe_align_block_size_kernel` 降低小批量模式开销（`moe_align_kernel.cu` +111/-44）。vllm #23123 把 `routed_scaling_factor` 传入 MoE grouped topk（19 文件 +77/-4）。
- **MTP**：sglang #3582 在 `deepseek_v2.py` 增加 `is_nextn` 与 target-verify/draft-extend 分支；vllm_metax #deepseek-v3-r1 记录 `deepseek_mtp.py` 在 v0.9.1 首次引入约 282 行，定义 `SharedHead`、`DeepSeekMultiTokenPredictorLayer`、`DeepSeekMultiTokenPredictor`、`DeepSeekMTP`，用 `eh_proj` 拼接 `inputs_embeds` 与 `previous_hidden_states`，`compute_logits` 通过 `shared_head.head` 后接 `logits_processor`。
- **最小延迟 GEMM 与 router GEMM**：vllm #34758 标题声称 BF16 min-latency QKV A GEMM 带来 0.5% E2E 收益；#34302 标题为 `[ModelBash][DSV3] Add TRTLLM DSV3 Router GEMM kernel (6% B1 Speedup)`，是 TRTLLM 路径的 Router GEMM，6% B1 收益来自上游标题且未在本仓复现；#35751 用 custom op + fake impl 包装 `QKVAProj` GEMM 以配合 `torch.compile`。

## V3.1：以解析/适配为主，DeepGEMM 尺度修复

- vllm 的 V3.1 只有 5 张卡：PR #23666 标题为 `[Feature] Add Hopper DeepGEMM E8M0 for DeepSeekV3.1 scale_fmt`，为 `scale_fmt` 增加 Hopper DeepGEMM E8M0 支持（diff 将 `is_blackwell_deep_gemm_e8m0_used` 改为 `is_deep_gemm_e8m0_used`），属特定 GPU 路径，不能当作 MACA 通用优化；PR #32361 修复 DeepSeek-V3.1 与 DeepGEMM 的 scale shape 不兼容；#29867 修复静态 per-tensor scaling 溢出。它们都落在量化/Gemm scale 契约上。
- sglang 的 V3.1 共 31 张卡，内容以 thinking/tool parser、模板与评测为主（如 #9446、#9895、#11223 等），不是注意力/MoE 性能主线。
- V3.2 的 indexer prefill chunking（vllm #25999）、top_k_per_row 精简（#26763）、FP8 KV 稀疏 prefill（#27532）、Persistent TopK（#37421）与 multi-stream indexer（#35968）在 vllm/deepseek-v3-r1 文档中也记录在下游覆盖中。

## V3.2：稀疏注意力/DSA indexer 路径

- **容量估算**：sglang #11309 将 indexer KV cache 计入 KV 容量估算（改 `model_runner.py`、`memory_pool.py`、`server_args.py`，+25/-7），避免只按主 KV 估算容量。
- **indexer 融合**：sglang #12094 在 FP4 路径融合 indexer 的 `wk` 与 `weight_proj`（`nsa_indexer.py` +45/-22，`deepseek_v2.py` +65/-0，新增 `is_nsa_indexer_wk_and_weights_proj_fused`）；sglang #13812 用融合 Triton kernel 优化 K/S buffer 访问（`index_buf_accessor.py` +318/-2，新增 554 行测试）；vllm #38684 在 `deepseek_v2.py`/`deepseek_mtp.py` 做 indexer fused weights projection。
- **自适应路径**：sglang #11892 为短序列 prefill 增加自适应 MHA 路径（`nsa_indexer.py` +84、`nsa_backend.py` +61/-2）；#13646 支持 pure TP 与部分 DP attention（`nsa_indexer.py` +95/-14、`nsa_backend.py` +72/-7）。
- **双流与精度**：sglang #16637 在 dual_stream decode 中重叠 indexer `weights_proj`；#19041 修复 `weights_proj` 的 FP32 精度损失以改进模型质量。
- **top-k 与 decode**：vllm #26763 精简 `top_k_per_row`（+13/-49，`sparse_attn_indexer` 删除 8 行）；#37421 实现 CUDAGraph-safe persistent TopK scheduler；#27532 让 FP8 KV cache 走 sparse prefill kernel。
- **vllm_metax 本地 diff**：PR #229 修 `int8_w8a8` MLA `chunk_prefill` 崩溃（`mla_attention.py` 仅在 `use_fp8_prefill` 时做 `to(_kv_b_proj_w_dtype)`，注释自述临时方案）；#230 将 FA block size 从 `MultipleOf(16)` 改为显式 `[16, 32, 64, 128, 256]`；#239 在 `grouped_topk_router.py` 对 DeepSeek 形状 `(topk==8 and num_expert_group==8 and topk_group==4)` 或 `(topk==9 ...)` 优先走 `mx_ops.sgl_fused_moe_gate_opt`；#224 新增 `speculative_decode_perf.py` 优化变长投机解码；#227 修 FlashInfer attention backend 参数崩溃。

## V4：MHC/KV 压缩/融合内核与预填充路径

- **sglang 侧**：#24775 优化 MHC pipeline（DeepGemm、fused norm、fused `hc_head`，4 文件 +512/-73）；#24890 移植 KV Compression V2（23 文件 +5201/-438，新增 `c128_online_v2.cuh`、`c_plan.cuh`、`main_norm_rope.cuh` 等）；#24897 将 SiLU+clamp+FP8 quant 融合进 `deepseek_v2.py`；#25052 增加 w4a4 MegaMoE；#24704 补 PP 与 PD 支持；#25569 增加 fused MoE Triton autotune。
- **vllm 侧**：#40811 为 persistent topK 增加 BF16 输入支持（open）；#41061 开启 pre-attn GEMM 双流；#41015 标题为 `[DSv4] Use cvt PTX for FP32->FP4 conversion`，使用 PTX/CUDA 专属指令，MACA 不能直接套用；#41255 集成 `head_compute_mix_kernel`；#41443 加 pre-attn GEMM 开关；#41428 改进 fused Indexer Q quant；#41263 在低时延场景融合 norm 与 router；#41536 增加 `fused mhc_post_pre`；#40392 增加 MLA RoPE+KV cache+q_concat 融合 pass；#42604 为 DeepSeekV4-Pro 启用 full/piecewise CUDA graph；#43004-#43077 把 DeepSeek V4 重构迁移到 `vllm/models/deepseek_v4/`。
- **Blackwell 限定修复**：sglang #25733 标题为 `[Bug] Fix V4-Pro NaN on Blackwell by converting fp8_einsum input scale to ue8m0`，是把 `fp8_einsum` 输入 scale 转为 ue8m0 的 Blackwell 平台修复，不能当作 MACA 通用修复；其 scale 契约可作参考，但需在目标平台另行验证。
- **vllm_metax 侧（#257，提交 cad4809）**：新增 `fused_deepseek_v4_qnorm_rope_kv_insert_kernel.cu`（及 bf16 版）与 `models/deepseek_v4.py`、`pluggable_layer/deepseek_v4_attention.py`。kernel 硬编码 `HEAD_DIM=512`、`ROPE_DIM=64`、`NOPE_DIM=448`、`QUANT_BLOCK=64`；Q side 做 per-head RMSNorm + GPT-J RoPE，KV side 做 GPT-J RoPE + UE8M0 FP8 quant + paged cache insert；grid/warp 以 `head_slot < num_heads_q` 走 Q 分支、`head_slot == num_heads_q` 走 KV 分支。#237 在 `mla/indexer.py` 配合新 deep_gemm 的 scheduler metadata buffer；#235 将 DSV32 bf16 sparse MLA forward 按 prefill/decode 拆分；#218 跟随 v0.18.0 升级 sparse MLA/indexer。

## vLLM-MetaX 侧适配（v0.17.0 邻近历史）

- **DeepSeek-V4**：vllm_metax 文档记录 #257（提交 `cad4809`）新增 `fused_deepseek_v4_qnorm_rope_kv_insert_kernel.cu`（及 bf16 版本）、`models/deepseek_v4.py`、`pluggable_layer/deepseek_v4_attention.py` 与 sparse MLA/indexer 路径；kernel 硬编码 `HEAD_DIM=512`、`ROPE_DIM=64`、`NOPE_DIM=448`、`QUANT_BLOCK=64`，Q 侧做 per-head RMSNorm + GPT-J RoPE，KV 侧做 GPT-J RoPE + UE8M0 FP8 quant + paged cache insert；#237 在 `mla/indexer.py` 配合 scheduler metadata buffer；#235 将 DSV32 bf16 sparse MLA forward 按 prefill/decode 拆分；#218 跟随 v0.18.0 升级 sparse MLA/indexer。
- **DeepSeek-V3.2**：vllm_metax 文档记录 #229 修 `int8_w8a8` MLA `chunk_prefill` 崩溃（仅在 `use_fp8_prefill` 时做 `to(_kv_b_proj_w_dtype)`，注释自述临时方案）；#230 将 FA block size 从 `MultipleOf(16)` 枚举为 `[16, 32, 64, 128, 256]`；#239 在 `grouped_topk_router.py` 对 DeepSeek 形状（`topk==8/9`、`num_expert_group==8`、`topk_group==4`）优先走 `mx_ops.sgl_fused_moe_gate_opt`；#224 新增 `speculative_decode_perf.py`；#227 修 FlashInfer attention backend 参数崩溃；#216 迁移到 v0.17.0。
- **DeepSeek-V3-R1 MTP**：vllm_metax `deepseek_mtp.py` 在 v0.9.1 首次引入约 282 行，定义 `SharedHead`、`DeepSeekMultiTokenPredictorLayer`、`DeepSeekMultiTokenPredictor`、`DeepSeekMTP`，用 `eh_proj` 拼接 `inputs_embeds` 与 `previous_hidden_states`，`compute_logits` 走 `shared_head.head` 与 `shared_head(hidden_states)`；后续 #108/#197/#211/#216 持续跟随版本。
- **边界**：以上来自 2026-05-31 生成的 vllm_metax 本地 v0.17.0 邻近历史文档，标题/文件级证据为主，无本地实测，不代表当前版本或具体 SKU 支持。

## 失败模式、反例与证据边界

- **编译与初始化失败**：vllm #41090 因 AOT compile cache 加载触发 DeepseekV4 import error；#41135 触发 inductor error（`fused_inv_rope_fp8_quant.py`）；#41148 修复 RoPE cache 重复初始化；#42169 修复未对齐 `max-model-len` 的 topk 数值问题；#42320 修复 MTP HC state 处理。
- **数值与输出异常**：sglang #25733 是标题限定 **Blackwell** 的 V4-Pro NaN 修复（把 `fp8_einsum` 输入 scale 转为 ue8m0），不能当作 MACA 通用修复；#23776 为 `DeepseekV2MLP` 增加 `swiglu_limit` clamp 修复输出异常数字；vllm_metax #229 的 MLA dtype 条件被提交者注为临时方案，改动 MLA 量化 prefill 前需回查。
- **未合入方案**：vllm #35968（multi-stream indexer overlap）为 closed；引用时不能当作上游既有行为。
- **证据边界**：以上均为 PR 审计文档摘录；sglang/vllm 文档不含运行时测量；vllm_metax 文档以 v0.17.0 邻近历史的标题/文件级证据为主，缺少可复现实验与最新版本验证。这里只说明框架/代码层历史，不代表在 C500/C550/C600U 上已支持或已验证性能。

## 相关卡

- [模型 PR 优化历史知识库总览](../concepts/model-pr-optimization-history.md)
- [vLLM-MetaX 参数覆盖（override）与源码判读速查](../../vllm/guides/model-support-and-overrides.md)
- [GLM 系模型上游优化历史](glm-family-history.md)
- [Kimi 系模型上游优化历史](kimi-family-history.md)
- [注意力后端优先级](../../vllm/guides/attention-backend-selection/backend-priority.md)
