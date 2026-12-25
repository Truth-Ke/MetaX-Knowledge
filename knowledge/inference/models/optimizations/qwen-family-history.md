---
type: Optimization
title: Qwen 系模型上游优化历史（Qwen2.5/3/3.5/Next/VL/Omni/Reranker/Coder）
description: 汇总源仓 sglang/vllm/vllm_metax 中 Qwen2.5、Qwen3、Qwen3.5、Qwen3-Next、Qwen3-VL、Qwen2.5-Omni/Qwen3-Omni、Qwen3-Coder 与 Qwen3-Reranker 的 PR 审计记录：GDN 混合架构、融合 norm/qk_norm_rope/KV 写入、双流/共享专家、ViT chunk/CUDA Graph、多模态与工具调用，以及 vLLM-MetaX v0.17.0 示例/模板级证据。
tags:
- task.lookup
- task.optimization
- topic.model_architecture
- topic.performance
- topic.quantization
- topic.attention
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: local-manifest
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: manifest.tsv（167 个文件）
  role: evidence
- key: qw-sg35-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L38-L40
  role: reference
- key: qw-sg35-add
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L103-L141
  role: reference
- key: qw-sg35-tp-bug
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L265-L291
  role: reference
- key: qw-sg35-pp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L403-L429
  role: reference
- key: qw-sg35-flatten
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L466-L490
  role: reference
- key: qw-sg35-alog
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L585-L607
  role: reference
- key: qw-sg35-pp-fixes
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L671-L828
  role: reference
- key: qw-sg35-gdn-fuse
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L698-L724
  role: reference
- key: qw-sg35-gdn-ba
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L1149-L1188
  role: reference
- key: qw-sg35-mtp-cache
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L1346-L1372
  role: reference
- key: qw-sg35-fp8-skip
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L1452-L1478
  role: reference
- key: qw-sg35-fp8-scale
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L1627-L1663
  role: reference
- key: qw-sg35-nixl
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L1027-L1053
  role: reference
- key: qw-sg3core-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-core/README.zh.md#L17-L19
  role: reference
- key: qw-sg3core-norm-stream
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-core/README.zh.md#L627-L662
  role: reference
- key: qw-sg3core-fused-qkrope
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-core/README.zh.md#L1904-L2071
  role: reference
- key: qw-sg3core-kv-rope
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-core/README.zh.md#L1581-L1607
  role: reference
- key: qw-sg3core-allreduce
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-core/README.zh.md#L1486-L1512
  role: reference
- key: qw-sg3core-jit-rope
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-core/README.zh.md#L2613-L2732
  role: reference
- key: qw-sg3core-swa
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-core/README.zh.md#L2855-L2881
  role: reference
- key: qw-sg3next-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-next/README.zh.md#L23-L25
  role: reference
- key: qw-sg3next-gdn-fast
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-next/README.zh.md#L489-L569
  role: reference
- key: qw-sg3next-pcg
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-next/README.zh.md#L592-L713
  role: reference
- key: qw-sg3next-gdn-fuse
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-next/README.zh.md#L1585-L1650
  role: reference
- key: qw-sg3next-fixes
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-next/README.zh.md#L1839-L1976
  role: reference
- key: qw-sg-vlm-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen-vlm-omni-asr/README.zh.md#L43-L45
  role: reference
- key: qw-sg-vlm-pcg
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen-vlm-omni-asr/README.zh.md#L848-L883
  role: reference
- key: qw-sg-vlm-chunkvit
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen-vlm-omni-asr/README.zh.md#L1125-L1285
  role: reference
- key: qw-sg-vlm-audio
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen-vlm-omni-asr/README.zh.md#L1903-L1929
  role: reference
- key: qw-sg-vlm-chunkaware
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen-vlm-omni-asr/README.zh.md#L2146-L2186
  role: reference
- key: qw-sg-vlm-misc
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen-vlm-omni-asr/README.zh.md#L1659-L1776
  role: reference
- key: qw-sg-coder-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-coder/README.zh.md#L1-L2
  role: reference
- key: qw-sg-coder-moe
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-coder/README.zh.md#L433-L528
  role: reference
- key: qw-vl35-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen35/README.zh.md#L28-L30
  role: reference
- key: qw-vl35-add
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen35/README.zh.md#L145-L228
  role: reference
- key: qw-vl35-gdn
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen35/README.zh.md#L499-L525
  role: reference
- key: qw-vl35-quant
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen35/README.zh.md#L553-L625
  role: reference
- key: qw-vl35-mtp-bugs
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen35/README.zh.md#L694-L745
  role: reference
- key: qw-vl35-nvfp4-mtp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen35/README.zh.md#L884-L937
  role: reference
- key: qw-vl35-ep
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen35/README.zh.md#L991-L1121
  role: reference
- key: qw-vl3core-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen3-core/README.zh.md#L1-L2
  role: reference
- key: qw-vl3core-fusions
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen3-core/README.zh.md#L119-L317
  role: reference
- key: qw-vl3core-moe
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen3-core/README.zh.md#L390-L493
  role: reference
- key: qw-vl3next-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen3-next/README.zh.md#L1-L2
  role: reference
- key: qw-vl3next-perf
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen3-next/README.zh.md#L234-L540
  role: reference
- key: qw-vl3next-gdn
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen3-next/README.zh.md#L639-L924
  role: reference
- key: qw-vl-vlm-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen-vlm-omni-asr/README.zh.md#L45-L47
  role: reference
- key: qw-vl-vlm-perf
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen-vlm-omni-asr/README.zh.md#L768-L866
  role: reference
- key: qw-vl-vlm-vit
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen-vlm-omni-asr/README.zh.md#L1178-L1445
  role: reference
- key: qw-vl-vlm-misc
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen-vlm-omni-asr/README.zh.md#L1681-L1862
  role: reference
- key: qw-vl-vlm-misc2
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen-vlm-omni-asr/README.zh.md#L1982-L2116
  role: reference
- key: qw-vl-vlm-misc3
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen-vlm-omni-asr/README.zh.md#L2560-L2595
  role: reference
- key: qw-mx35
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/qwen35/README.zh.md#L1-L84
  role: reference
- key: qw-mx-vlm
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/qwen-vlm-omni-asr/README.zh.md#L1-L95
  role: reference
- key: qw-sg3next-gdn-cute
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-next/README.zh.md#L877-L916
  role: reference
- key: qw-sg3next-gdn-rmsnorm
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-next/README.zh.md#L1408-L1433
  role: reference
- key: qw-sg-coder-fp8kv
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-coder/README.zh.md#L630-L670
  role: reference
- key: qw-vl3core-sharedmoe
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen3-core/README.zh.md#L626-L651
  role: reference
- key: qw-sg-vlm-pp-skip
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen-vlm-omni-asr/README.zh.md#L2079-L2104
  role: reference
- key: qw-sg-vlm-asr
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen-vlm-omni-asr/README.zh.md#L2228-L2265
  role: reference
- key: qw-sg-vlm-eagle3
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen-vlm-omni-asr/README.zh.md#L2335-L2360
  role: reference
- key: qw-vl-vlm-rote
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen-vlm-omni-asr/README.zh.md#L1079-L1104
  role: reference
- key: qw-vl-vlm-fastpos1
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen-vlm-omni-asr/README.zh.md#L1473-L1498
  role: reference
- key: qw-vl-vlm-fastpos2
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen-vlm-omni-asr/README.zh.md#L1500-L1525
  role: reference
- key: qw-vl35-gdn-revert
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen35/README.zh.md#L445-L470
  role: reference
aliases:
- qwen-family-history
- Qwen 模型优化历史
- Qwen3.5 GDN PR history
- Qwen3-VL Omni history
- Qwen3-Reranker history
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: qwen-coverage
  kind: doc
  section: 覆盖范围与文档规模
  scope:
    platforms: any
  evidence:
  - local-manifest
  - qw-sg35-overview
  - qw-sg3core-overview
  - qw-sg3next-overview
  - qw-sg-vlm-overview
  - qw-sg-coder-overview
  - qw-vl35-overview
  - qw-vl3core-overview
  - qw-vl3next-overview
  - qw-vl-vlm-overview
  - qw-mx35
  - qw-mx-vlm
  locator: sglang/qwen35/README.zh.md#L38-L40; sglang/qwen3-core/README.zh.md#L17-L19; sglang/qwen3-next/README.zh.md#L23-L25; sglang/qwen-vlm-omni-asr/README.zh.md#L43-L45; vllm/qwen35/README.zh.md#L28-L30; vllm/qwen-vlm-omni-asr/README.zh.md#L45-L47; vllm_metax/qwen35/README.zh.md#L1-L84
  note: Qwen 系文档覆盖：sglang/qwen35 52 卡(33+19)、qwen3-core 92(38+54)、qwen3-next 61(23+38)、qwen-vlm-omni-asr 79(41+38)、qwen3-coder 19 卡（标题文件行见 L1-L2 与完整目录）、vllm/qwen35 36(29+7)、qwen3-core 27 卡、qwen3-next 31 卡、qwen-vlm-omni-asr 108(102+6)，以及 vllm_metax/qwen35 与 qwen-vlm-omni-asr 各 5 张 PR 卡（#107/#109/#112/#129/#216）。sglang/vllm 文档 2026-05-19 复核；vllm_metax 文档 2026-05-31 生成，基线本地 v0.17.0 邻近历史。
- id: qwen35-gdn
  kind: doc
  section: Qwen3.5/Qwen3-Next：GDN 混合架构与融合
  scope:
    platforms: any
  evidence:
  - qw-sg35-add
  - qw-sg35-tp-bug
  - qw-sg35-pp
  - qw-sg35-flatten
  - qw-sg35-alog
  - qw-sg35-pp-fixes
  - qw-sg35-gdn-fuse
  - qw-sg35-gdn-ba
  - qw-sg35-mtp-cache
  - qw-sg35-fp8-skip
  - qw-sg35-fp8-scale
  - qw-sg35-nixl
  - qw-sg3next-gdn-fast
  - qw-sg3next-pcg
  - qw-sg3next-gdn-fuse
  - qw-sg3next-fixes
  - qw-vl35-add
  - qw-vl35-gdn
  - qw-vl35-quant
  - qw-vl35-mtp-bugs
  - qw-vl35-nvfp4-mtp
  - qw-vl35-ep
  - qw-vl3next-perf
  - qw-vl3next-gdn
  - qw-sg3next-gdn-cute
  - qw-sg3next-gdn-rmsnorm
  - qw-vl35-gdn-revert
  locator: sglang/qwen35/README.zh.md#L103-L141,L265-L291,L403-L490,L585-L828,L1149-L1188,L1346-L1372,L1452-L1478,L1627-L1663,L1027-L1053; sglang/qwen3-next/README.zh.md#L489-L569,L592-L713,L1585-L1650,L1839-L1976; vllm/qwen35/README.zh.md#L145-L228,L499-L525,L553-L625,L694-L745,L884-L937,L991-L1121; vllm/qwen3-next/README.zh.md#L234-L540,L639-L924; sglang/qwen3-next/README.zh.md#L877-L916,L1408-L1433; vllm/qwen35/README.zh.md#L445-L470
  note: 'Qwen3.5/Next 是 GDN(linear_attention)+full_attention 混合架构：sglang #18489 新增 qwen3_5.py(1310 行)、qwen3_5_mtp.py(415 行)、configs/qwen3_5.py(113 行)；vllm #34110 接入并 #34198 采用 ChunkGatedDeltaRule、#34200 修 mamba cache dtype。优化与修复：sglang #20386 将 GatedDeltaNet 的 einops rearrange 换成 torch.flatten（+1/-2）；#21019 用 Triton kernel 融合 GDN projection 的 split/reshape/cat（3 文件 +597/-202，qwen3_5.py +285/-65）；sglang/qwen3-next #12508 把 b.sigmoid()/fused_gdn_gating/unsqueeze 融合为单 kernel（标题称 up to 0.85% e2e）；#12892 投机解码时避免 SSM 与 conv state copy（标题称 up to 9.47% e2e）；#19321 融合 GDN 的 qkvz_proj 与 ba_proj；#19434 支持 gdn fused_rms_norm_gated，#15631 引入 CuTe DSL GDN decode kernel（使用 cutlass/cuda.bindings，属 CUDA/CUTLASS 系 JIT 路径，固定材料未显示 MACA 适配，不可直接当作 MACA 可用 kernel）。数值/并行坑：sglang #19070 修 Qwen3.5 dense 在 TP>1 的精度问题；#19961 把 linear attention 的 a_log 改成 fp32；#22312 让 GDN 支持非连续 B/A tensor 输入，修复 Qwen3.5-27B 精度回归；#19670/#21070/#21448 修 PP 支持/层切分与 PP 下 MoE 加载、Mamba cache 分片；#22908 标题为 [AMD] Resolve Qwen3.5 MTP (speculative
    decoding) radix cache conflict，diff 仅在 is_hip()/ROCm 分支处理 extra_buffer（AMD/ROCm 专用，不是 MACA 通用修复）；#23467 修 FP8 modules_to_not_convert 的 dot-boundary 匹配；#23062 在 FP8 _make_packed_weight_loader 广播 per-tensor scale；#22240 支持 NIXL 异构 TP 的 Mamba state slice 传输。vllm #34683 先 revert GDN projector fusion，#34697 重做（Redo）；#35777 增加 fused_sigmoid_gating_delta_rule_update kernel；#36795 开启 Qwen3 输入投影双流；#38832 修 NVFP4+MTP 崩溃（强制 mtp.fc 不量化）；#37448 修量化模型下 GDN AttributeError；#39181 修 EP 精度；#42311 用 flatten 优化 GDN 输出投影；#35289 修 FP8 tuple shard_id 权重加载。'
- id: qwen3-dense-moe
  kind: doc
  section: Qwen3/Qwen2.5/Coder：融合算子、双流与 MoE 调优
  scope:
    platforms: any
  evidence:
  - qw-sg3core-norm-stream
  - qw-sg3core-fused-qkrope
  - qw-sg3core-kv-rope
  - qw-sg3core-allreduce
  - qw-sg3core-jit-rope
  - qw-sg3core-swa
  - qw-sg-coder-moe
  - qw-vl3core-fusions
  - qw-vl3core-moe
  - qw-vl3next-perf
  - qw-vl3next-gdn
  - qw-sg-coder-fp8kv
  - qw-vl3core-sharedmoe
  locator: sglang/qwen3-core/README.zh.md#L627-L662,L1581-L1607,L1486-L1512,L1904-L2071,L2613-L2732,L2855-L2881; sglang/qwen3-coder/README.zh.md#L433-L528; vllm/qwen3-core/README.zh.md#L119-L317,L390-L493; vllm/qwen3-next/README.zh.md#L234-L540,L639-L924; sglang/qwen3-coder/README.zh.md#L630-L670; vllm/qwen3-core/README.zh.md#L626-L651
  note: 'Qwen3/Qwen2.5 通用优化主线：①norm/rope/cache 融合：sglang #7740 为 qwen3 加 two stream norm（qwen3.py +24/-5，涉及 Qwen3Attention/_apply_qk_norm）；#10749 把 KV buffer 写入融进 rope kernel（qwen3_moe 等 +22/-2，models/utils.py 新增 51 行）；#13998/#15835/#19059/#21654 走 fused qk_norm_rope JIT kernel 并去重 interleave RoPE 的 sincosf；vllm #17735 对 qwen3 系列使用 fused rmsnorm，#21924 为 Qwen3 开启 dual-chunk-attention。②MoE/通信：sglang #9973 对 qwen3-moe 使用 fused allreduce；vllm #23169 删除 Qwen3MoeSparseMoeBlock 冗余 all-reduce；#26440/#27578 在 FusedMoE 内并发 shared_experts 与 selected_experts（对应 qwen3-next/qwen3 输入投影双流）；#32082 为 Qwen3MoE 增加 SharedFusedMoE。③配置/特性：sglang #22529 支持 Qwen3 sliding window attention；Qwen3-Coder 的 #17965 增加 device_name=NVIDIA_H200 的 FP8/TP MoE SwapAB Triton 配置，#18195 增加 Qwen3-Coder-Next-FP8 在 NVIDIA H100 TP=2 下的 MoE fused config，#18224 支持 Qwen3-Next Coder NVFP4；#17965/#18195 为其他平台专用调优配置，不可直接套用 MACA；#18882 为 Triton attention 增加 FP8 KV cache 支持（qwen3-coder 文档交叉条目）。'
- id: qwen-vlm-omni
  kind: doc
  section: Qwen-VL/Omni/ASR：ViT 分块、CUDA Graph 与多模态路径
  scope:
    platforms: any
  evidence:
  - qw-sg-vlm-pcg
  - qw-sg-vlm-chunkvit
  - qw-sg-vlm-audio
  - qw-sg-vlm-chunkaware
  - qw-sg-vlm-misc
  - qw-vl-vlm-perf
  - qw-vl-vlm-vit
  - qw-vl-vlm-misc
  - qw-vl-vlm-misc2
  - qw-vl-vlm-misc3
  - qw-vl35-ep
  - qw-sg-vlm-pp-skip
  - qw-sg-vlm-asr
  - qw-sg-vlm-eagle3
  - qw-vl-vlm-rote
  - qw-vl-vlm-fastpos1
  - qw-vl-vlm-fastpos2
  locator: sglang/qwen-vlm-omni-asr/README.zh.md#L848-L883,L1125-L1285,L1659-L1776,L1903-L1929,L2146-L2186; vllm/qwen-vlm-omni-asr/README.zh.md#L768-L866,L1178-L1445,L1681-L1862,L1982-L2116,L2560-L2595; sglang/qwen-vlm-omni-asr/README.zh.md#L2079-L2104,L2228-L2265,L2335-L2360; vllm/qwen-vlm-omni-asr/README.zh.md#L1079-L1104,L1473-L1498,L1500-L1525
  note: '多模态 Qwen 的优化面：sglang #13055 为 Qwen2.5-VL 支持 piecewise CUDA graph（qwen2_5_vl.py +38/-7，get_input_embeddings 等）；#14907 支持 chunked ViT attention（qwen3_vl.py +97/-8，mm_utils.py 新增 266 行 chunked prefill embedding 逻辑）；#15320 为 Qwen3-VL 支持 ViT piecewise CUDA Graph（qwen3_vl.py +52/-1，引入 ViTCudaGraphRunner）；#22038 改为 chunk-aware ViT 编码 + 每图像缓存 + 延迟设备传输（qwen3_vl.py +10/-104，multimodal_cache.py +7）；#19135 修复 Qwen3-VL MoE 在 PP 下跳过其他 rank 的 expert 权重加载；#16781 优化 Qwen3-VL position encoding 插值；#18185 将 Qwen3-Omni AudioEncoder 的 fc1/fc2 改为 ColumnParallelLinear；#22073/#19242 增加 Qwen3-ASR；#22230 支持 Qwen3-VL eagle3。vllm 侧：#14377 减少 Qwen2-VL 的 cudaMemcpyAsync；#15273 恢复 attention mask 预计算优化；#17973 加速 rotary position embedding 常量计算；#22184 改用 Fused RMS norm；#24741 消除 Qwen2.5-VL 的 CUDA sync；#24727 支持 Qwen3-VL 系列；#25055 用 Triton kernel 实现 interleaved MRoPE；#25337/#25347 优化 fast_pos_embed_interpolate；#26000 增加 Qwen3-VL text-only 模式；#25550 增加 Qwen3-Omni MoE thinker；#28271 删除 QwenVL split_qkv 中冗余 TP gather/split；#27705
    修 torch.compile 后 Qwen3VL/Qwen3Omni 接口变化；#32126 用 mm_position 计算 mrope positions。'
- id: qwen-metax-history
  kind: doc
  section: vLLM-MetaX 侧示例/模板级证据
  scope:
    platforms: any
  evidence:
  - qw-mx35
  - qw-mx-vlm
  locator: vllm_metax/qwen35/README.zh.md#L1-L84; vllm_metax/qwen-vlm-omni-asr/README.zh.md#L1-L95
  note: 'vllm_metax 的 Qwen 历史分两篇、各 5 张 PR 卡：#107 支持 qwen2.5-vl、#109 支持 qwen3-vl、#129 验证 Qwen3-VL-3B 并加样例、#112（提交 0a392da）新增 qwen3_reranker.py 并在 Qwen3-Reranker 上使用 hf_overrides（architectures=["Qwen3ForSequenceClassification"]、classifier_from_token=["no","yes"]、is_original_qwen3_reranker=True），同时把 qwen2_5_omni/only_thinker.py 的 argparse 导入改到 vllm.utils.argparse_utils、新增 qwen3coder tool template（XML 风格 <tool_call>/<function=...>/<parameter=...>），并在 v1/attention/backends/mla/flashmla_sparse.py 将 backend 名 FLASHMLA_SPARSE_VLLM_V1 改为 FLASHMLA_SPARSE、删除 _lse2_to_lse 与两个 metadata dataclass；#216 迁移到 v0.17.0。文档明确结论：最明确的真实 diff 是 #112，Qwen 多模态链路必须同时盯住复用的 MLA/sparse backend 路径。'
- id: qwen-failures-boundary
  kind: doc
  section: 失败模式、反例与证据边界
  scope:
    platforms: any
  evidence:
  - qw-sg35-tp-bug
  - qw-sg35-gdn-ba
  - qw-sg35-mtp-cache
  - qw-sg35-fp8-skip
  - qw-sg35-fp8-scale
  - qw-vl35-gdn
  - qw-vl35-quant
  - qw-vl35-nvfp4-mtp
  - qw-vl35-ep
  - qw-sg3next-fixes
  - qw-vl-vlm-misc2
  - qw-mx-vlm
  - qw-vl35-gdn-revert
  - qw-vl35-mtp-bugs
  locator: sglang/qwen35/README.zh.md#L265-L291,L1149-L1188,L1346-L1372,L1452-L1478,L1627-L1663; sglang/qwen3-next/README.zh.md#L1839-L1976; vllm/qwen35/README.zh.md#L499-L525,L553-L625,L884-L937,L991-L1121; vllm/qwen-vlm-omni-asr/README.zh.md#L1982-L2116; vllm_metax/qwen-vlm-omni-asr/README.zh.md#L1-L95; vllm/qwen35/README.zh.md#L445-L470,L694-L745
  note: '反例与失败路径：Qwen3.5 dense 在 TP>1 出现精度 bug（#19070）；GDN 对非连续 B/A 输入引发 Qwen3.5-27B 精度回归（#22312）；Qwen3.5 MTP 与 radix cache 冲突（#22908，标题 [AMD]，diff 仅 is_hip()/ROCm 分支；AMD/ROCm 专用，不能当作 MACA 通用修复）；FP8 modules_to_not_convert 的 dot-boundary 匹配错误（#23467）与 packed weight loader 未广播 per-tensor scale（#23062）；vllm #34683 revert GDN projector fusion 后 #34697 才重做；#38832 NVFP4+MTP 崩溃（mtp.fc 需保持未量化）；#37448 量化模型下 GDN AttributeError；#39181 EP 精度问题；sglang #22458 Qwen3 Next MTP 的 AllGather 挂起；#23075 mixed chunk 下 query_start_loc 与 mamba_cache_indices 不一致；vllm #27705 torch.compile 改动后 Qwen3VL/Qwen3Omni 接口修复。以上均为文档级 PR 审计记录，无实测；PR 标题中的百分比（0.85%、9.47%）为上游标题声明，未本地复现；vllm_metax 文档只有示例/模板与版本迁移证据，不能外推 MetaX 性能或支持。'
---
## 覆盖范围与文档规模

> **结论**：Qwen 历史主线是 Qwen3.5/Next 的 GDN 混合架构与投影/门控融合、Qwen3/Qwen2.5 的 norm/rope/MoE 融合、Qwen-VL/Omni 的 ViT 图与多模态路径；但 #22908（AMD/ROCm）、#17965/#18195（NVIDIA H200/H100 配置）与 #15631（CuTe DSL）带平台限定，不能套用到 MACA；vllm_metax 侧仅为 v0.17.0 示例/模板级证据。

| 框架/目录 | PR 卡数 | 构成/备注 |
|---|---:|---|
| sglang/qwen35 | 52 | 33 git 追溯 + 19 显式补充 |
| sglang/qwen3-core | 92 | 38 + 54 |
| sglang/qwen3-next | 61 | 23 + 38 |
| sglang/qwen-vlm-omni-asr | 79 | 41 + 38 |
| sglang/qwen3-coder | 19 | 工具调用解析与 MoE 配置 |
| vllm/qwen35 | 36 | 29 + 7 |
| vllm/qwen3-core | 27 | 融合算子与 MoE |
| vllm/qwen3-next | 31 | GDN/混合注意力 |
| vllm/qwen-vlm-omni-asr | 108 | 102 + 6 |
| vllm_metax/qwen35 与 qwen-vlm-omni-asr | 各 5 | #107/#109/#112/#129/#216 |

sglang/vllm 文档为 2026-05-19 复核；vllm_metax 文档为 2026-05-31 生成、基线为本地 v0.17.0 邻近历史。

## Qwen3.5/Qwen3-Next：GDN 混合架构与融合

- **接入与结构**：sglang #18489 新增 `qwen3_5.py`（1310 行，`Qwen3_5GatedDeltaNet`、`fix_query_key_value_ordering`）、`qwen3_5_mtp.py`（415 行，`Qwen3_5MultiTokenPredictor`）与 `configs/qwen3_5.py`（113 行）；vllm #34110 接入 Qwen3.5，#34198 采用 `ChunkGatedDeltaRule`，#34200 修 mamba cache dtype。
- **融合与小算子**：sglang #20386 将 GatedDeltaNet 的 `einops.rearrange` 替换为 `torch.flatten`（+1/-2）；#21019 用 Triton kernel 融合 GDN projection 的 split/reshape/cat（3 文件 +597/-202，`qwen3_5.py` +285/-65）；sglang/qwen3-next #12508 把 `b.sigmoid()`、`fused_gdn_gating` 与 `unsqueeze` 融合为单 kernel（标题称 up to 0.85% e2e，未本地复现）；#12892 在投机解码中避免 SSM 与 conv state copy（标题称 up to 9.47% e2e）；#19321 融合 GDN 的 `qkvz_proj` 与 `ba_proj`；#19434 支持 `gdn fused_rms_norm_gated`；#15631 引入 CuTe DSL GDN decode kernel（基于 cutlass/cuda.bindings，属 CUDA/CUTLASS 系 JIT 路径，固定材料未显示 MACA 适配，不能直接当作 MACA 可用 kernel）；#18917 在 prefill 也启用 `fused_qkvzba_split_reshape_cat`。
- **并行与数值**：sglang #19070 修 Qwen3.5 dense 在 `TP_SIZE>1` 的精度 bug；#19961 把 linear attention 的 `a_log` 改为 fp32；#22312 让 GDN 支持非连续 B/A tensor 输入，修复 Qwen3.5-27B 精度回归；#19670 支持 PP，#21070 修 PP layer splitting，#21448 修 PP 下 MoE 加载与 Mamba cache 分片，#22908 标题为 [AMD] 的 Qwen3.5 MTP 与 radix cache 冲突修复（diff 仅在 is_hip()/ROCm 分支处理 extra_buffer，属 AMD/ROCm 专用，不是 MACA 通用修复），#22240 支持 NIXL 异构 TP 的 Mamba state slice 传输。
- **FP8/量化**：sglang #23467 修 FP8 `modules_to_not_convert` 的 dot-boundary 匹配；#23062 在 `_make_packed_weight_loader` 广播 per-tensor scale；vllm #35289 修 FP8 tuple `shard_id` 权重加载；#38832 修 NVFP4+MTP 崩溃（强制 `mtp.fc` 不量化）；#37448 修量化模型 GDN AttributeError；#39181 修 EP 精度。
- **vllm 侧重构**：vllm #34683 先 revert Qwen3.5 GDN `qkvz_proj`/`ba_proj` 融合，#34697 随后重做（`qwen3_5.py` +43/-170）；#35777 增加 `fused_sigmoid_gating_delta_rule_update` kernel；#36795 开启 Qwen3 输入投影双流；#42311 用 flatten 优化 GDN 输出投影。
- **Qwen3-Next**：sglang #10233 接入；#13081/#14502 支持并优化 piecewise CUDA graph；#16488 支持 Two-Batch Overlap；#22458 修 MTP AllGather 挂起；#23075 修 mixed chunk 下 `query_start_loc` 与 `mamba_cache_indices` 一致性；#23619 支持 MoE all-reduce fusion。

## Qwen3/Qwen2.5/Coder：融合算子、双流与 MoE 调优

- **norm/rope/KV 写入融合**：sglang #7740 为 Qwen3 加 two stream norm（`qwen3.py` +24/-5，涉及 `Qwen3Attention`/`_apply_qk_norm`）；#10749 将 KV buffer 写入融进 rope kernel（`qwen3_moe.py` +22/-2，新增 `models/utils.py` 51 行）；#13998/#15835/#19059/#21654 使用 `fused_qk_norm_rope` JIT kernel 并去重 interleave RoPE 的 sincosf；vllm #17735 对 Qwen3 系列改用 fused rmsnorm，#21924 为 Qwen3 开启 dual-chunk-attention。
- **通信与 MoE**：sglang #9973 对 Qwen3-MoE 使用 fused allreduce；vllm #23169 删除 `Qwen3MoeSparseMoeBlock` 中的冗余 all-reduce；vllm #26440/#27578 在 FusedMoE 中并发 shared_experts 与 selected_experts；vllm #32082 为 Qwen3MoE 增加 `SharedFusedMoE`；sglang #6598 为 Qwen3MoE 支持 Two-Batch Overlap。
- **特性与配置**：sglang #22529 支持 Qwen3 sliding window attention；Qwen3-Coder 的 #17965 标题为 `[Fix] Triton TP MoE Dpsk V3/Qwen3 Coder with SwapAB`，新增 `device_name=NVIDIA_H200` 的 SwapAB Triton 配置并修改 `is_h20_device_and_sm90_supported` 等判断；#18195 标题为 `Add MoE fused config for Qwen3-Coder-Next-FP8 on H100 TP=2`，新增 `device_name=NVIDIA_H100_80GB_HBM3` 配置；两者均为其他平台专用调优配置，不可直接套用 MACA；#18224 支持 Qwen3-Next Coder NVFP4；Qwen3-Coder 的 PR 还覆盖 XML 工具调用解析器（#8260）、未知工具调用透传（#12226）与流式 tool_call 参数（#21829）。

## Qwen-VL/Omni/ASR：ViT 分块、CUDA Graph 与多模态路径

- **ViT CUDA Graph 与分块**：sglang #13055 为 Qwen2.5-VL 支持 piecewise CUDA graph（`qwen2_5_vl.py` +38/-7）；#14907 支持 chunked ViT attention（`qwen3_vl.py` +97/-8，`mm_utils.py` 新增 266 行）；#15320 为 Qwen3-VL 支持 ViT piecewise CUDA Graph（`qwen3_vl.py` +52/-1，引入 `ViTCudaGraphRunner`）；#22038 改为 chunk-aware ViT 编码 + 每图像缓存 + 延迟设备传输（`qwen3_vl.py` +10/-104，`multimodal_cache.py` +7）。
- **多模态并行与音频**：sglang #19135 修复 Qwen3-VL MoE 在 PP 下跳过其他 rank 权重；#16781 优化 Qwen3-VL position encoding 插值；#18185 将 Qwen3-Omni AudioEncoder 的 `fc1/fc2` 改为 `ColumnParallelLinear`；#22073/#19242 增加 Qwen3-ASR；#22230 支持 Qwen3-VL eagle3；#22038 与 #21849 支持 encoder disaggregation / Qwen3.5。
- **vllm 侧优化**：#14377 减少 Qwen2-VL 的 `cudaMemcpyAsync`；#15273 恢复 attention mask 预计算；#17973 加速 rotary position embedding 常量计算；#22184 改用 Fused RMS norm；#24741 消除 Qwen2.5-VL 的 CUDA sync；#24727 支持 Qwen3-VL 系列；#25055 用 Triton kernel 实现 interleaved MRoPE；#25337/#25347 优化 `fast_pos_embed_interpolate`；#26000 增加 Qwen3-VL text-only 模式；#25550 增加 Qwen3-Omni MoE thinker；#28271 删除 QwenVL `split_qkv` 中冗余 TP gather/split；#27705 修 torch.compile 改动后的 Qwen3VL/Qwen3Omni；#32126 用 `mm_position` 计算 mrope positions；#36887 增加 ColQwen3.5 4.5B 支持。

## vLLM-MetaX 侧示例/模板级证据

vllm_metax 的 Qwen 历史分两篇、各 5 张 PR 卡：

- **#112（提交 `0a392da`）**：新增 `qwen3_reranker.py`，对 Qwen3-Reranker 使用 `hf_overrides`：`architectures=["Qwen3ForSequenceClassification"]`、`classifier_from_token=["no","yes"]`、`is_original_qwen3_reranker=True`；把 `qwen2_5_omni/only_thinker.py` 的导入从 `vllm.utils.FlexibleArgumentParser` 改为 `vllm.utils.argparse_utils.FlexibleArgumentParser`；新增 `tool_chat_template_qwen3coder.jinja`，使用 `<tool_call>`/`<function=...>`/`<parameter=...>` 风格；同一提交在 `v1/attention/backends/mla/flashmla_sparse.py` 将 backend 名 `FLASHMLA_SPARSE_VLLM_V1` 改为 `FLASHMLA_SPARSE`，删除 `_lse2_to_lse()` 与 `MLASparsePrefillMetadata`、`FlashMLASparseDecodeAndContextMetadata` 两段 dataclass。
- **#107/#109/#129**：分别对应 Qwen2.5-VL 支持、Qwen3-VL 支持与 Qwen3-VL-3B 样例验证。
- **#216（v0.17.0）**：Qwen2.5-Omni thinker 示例与 v0.17.0 接口迁移。
- 文档结论：最明确的真实 diff 是 #112，Qwen 多模态链路必须同时盯住复用的 MLA/sparse backend 路径；这些记录是示例/模板与版本迁移证据，不是性能数据。

## 失败模式、反例与证据边界

- **精度与一致性回归**：Qwen3.5 dense TP>1 精度 bug（#19070）；GDN 非连续 B/A 输入导致 Qwen3.5-27B 精度回归（#22312）；Qwen3.5 MTP 与 radix cache 冲突（#22908，标题 [AMD]，diff 仅 is_hip()/ROCm 分支；AMD/ROCm 专用，不能当作 MACA 通用修复）；vllm #39181 EP 精度。
- **FP8/量化边界**：sglang #23467 `modules_to_not_convert` 的 dot-boundary 匹配错误；#23062 packed weight loader 未广播 per-tensor scale；vllm #35289 FP8 `shard_id` 权重加载；#37448 量化下 GDN AttributeError；#38832 NVFP4+MTP 崩溃，需强制 `mtp.fc` 不量化。
- **融合回退**：vllm #34683 先 revert Qwen3.5 GDN projector fusion，#34697 才重做，说明投影融合对权重命名/布局敏感。
- **MTP/调度挂起**：sglang #22458 Qwen3 Next MTP AllGather 挂起；#23075 mixed chunk 下 `query_start_loc` 与 `mamba_cache_indices` 不一致；vllm #27705 torch.compile 改动后 Qwen3VL/Qwen3Omni 出现接口问题。
- **证据边界**：全部为 doc 级 PR 审计，无本地运行时测量；PR 标题中的 0.85%/9.47% 为上游标题声明，未复现。vllm_metax 文档只覆盖 v0.17.0 邻近历史，且仅为示例/模板/版本迁移证据。具体 Qwen3.5 版本化组合见 [Qwen3.5 厂商指南](../guides/qwen3-5-vllm-metax.md)。

## 相关卡

- [模型 PR 优化历史知识库总览](../concepts/model-pr-optimization-history.md)
- [DeepSeek 系模型上游优化历史](deepseek-family-history.md)
- [GLM 系模型上游优化历史](glm-family-history.md)
- [Kimi 系模型上游优化历史](kimi-family-history.md)
- [vLLM-MetaX 参数覆盖与源码判读速查](../../vllm/guides/model-support-and-overrides.md)
