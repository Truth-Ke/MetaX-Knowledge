---
type: Concept
title: 模型优化方向目录：12 个性能 PR 方向族与 vLLM torch.compile 融合 pass/pattern 清单
description: 基于所引来源材料的模型 PR 优化史与 vLLM torch.compile 资料，汇总 663 张性能 PR 卡/52 个模型族的 12 个优化方向族、quick mapping、op_plan 字段枚举、vLLM compile fusion pass/pattern 与“先查已有家族”原则；同时给出代表 PR 审计卡样例与证据边界（上游 PR 启发式、非 MACA 实测）。
tags:
- task.optimization
- task.lookup
- topic.performance
- topic.operators
- topic.graph_execution
- topic.model_architecture
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-directions-overview
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/model-pr-performance-directions.md#L1-L30
- key: a4k-directions-quickmap
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/model-pr-performance-directions.md#L32-L47
- key: a4k-dir-fam1-3
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/model-pr-performance-directions.md#L51-L168
- key: a4k-dir-fam4-6
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/model-pr-performance-directions.md#L171-L284
- key: a4k-dir-fam7-9
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/model-pr-performance-directions.md#L287-L392
- key: a4k-dir-fam10-12
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/model-pr-performance-directions.md#L395-L489
- key: a4k-dir-op-plan
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/model-pr-performance-directions.md#L492-L526
- key: a4k-compile-fusions
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L1-L71
- key: a4k-fuse-catalog-intro
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L1-L39
- key: a4k-overlap-catalog-intro
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/overlap-catalog.md#L1-L39
- key: a4k-metax-themes
  role: supporting
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-metax-model-optimization-guide/SKILL.md#L141-L152
- key: a4k-pr-watch-sglang
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/README.md#L39-L55
- key: a4k-pr-watch-vllm
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/README.md#L39-L55
- key: a4k-pr-dsv3-mla
  role: evidence
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v3-r1/README.zh.md#L574-L599
- key: a4k-pr-dsv3-mtp
  role: evidence
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/deepseek-v3-r1/README.zh.md#L601-L626
- key: a4k-pr-dsv4-topk
  role: evidence
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L96-L136
- key: a4k-pr-dsv4-tile
  role: evidence
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L560-L590
- key: a4k-pr-kimi-gate
  role: evidence
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L155-L195
- key: a4k-pr-kimi-topk
  role: evidence
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L728-L753
- key: a4k-pr-qwen-gdn
  role: evidence
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-next/README.zh.md#L489-L517
- key: a4k-pr-qwen-graph
  role: evidence
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen3-next/README.zh.md#L592-L617
- key: a4k-pr-vlm-memcpy
  role: evidence
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen-vlm-omni-asr/README.zh.md#L768-L798
- key: a4k-pr-vlm-rope
  role: evidence
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/qwen-vlm-omni-asr/README.zh.md#L1079-L1104
aliases:
- 模型优化方向目录
- 12 个性能 PR 方向族
- model-pr-performance-directions
- vLLM compile fusion pass 清单
platforms:
- unknown
claims:
- id: catalog-scope-and-density
  kind: doc
  section: 方向目录与使用边界
  scope:
    platforms: any
  evidence:
  - a4k-directions-overview
  - a4k-directions-quickmap
  note: 目录来自本地 model-pr-optimization-history 快照，聚焦标记为性能/后端优化的 PR 卡：663 张性能卡、52 个模型族；密度最高为 sglang/deepseek-v3-r1 121、sglang/deepseek-v32 77、vllm/mixtral-quark-int4fp8-moe 70、sglang/kimi 35、sglang/qwen3-core 32。使用顺序是 hotspot→映射方向族→先复用已有 PR 思路→只有不匹配才称新方向；它是方向先验不是 changelog，也不是 recipe。
- id: twelve-direction-families
  kind: doc
  section: 12 个方向族与典型动作
  scope:
    platforms: any
  evidence:
  - a4k-dir-fam1-3
  - a4k-dir-fam4-6
  - a4k-dir-fam7-9
  - a4k-dir-fam10-12
  note: '12 族覆盖 norm/RoPE/KV write 融合（QK norm+RoPE、RoPE+KV write、RMSNorm+quant、projection glue）、MoE router/gate/fused-expert、量化低比特（FP8/MXFP4/NVFP4/W4A16/W4A4/Quark/compressed-tensors/GPTQ/ModelOpt）、通信融合、attention backend/MLA 替换、CUDA Graph 与 graph-safe persistent、KV/metadata/cache hierarchy、多模态 encoder/video、spec decode/MTP、硬件/后端特定调优、GEMM epilogue/projection glue/launch reduction、serving schedule/topology/recipe；每族给出典型 trace 模式、动作与代表 PR 编号（如 #21458、#40392、#5440 系列、#12508、#13081、#14377、#17973）。'
- id: quick-mapping-and-usage
  kind: doc
  section: 从热点到方向：Quick Mapping 与使用步骤
  scope:
    platforms: any
  evidence:
  - a4k-directions-quickmap
  - a4k-directions-overview
  note: Quick Mapping 将 12 类热点形态映射到方向族（如 norm/rope/cache write 小核 → 族 1；router/topk/shared experts → 族 2；FP8/MXFP4/NVFP4/W4A16/scales → 族 3；allreduce/DeepEP/EP/TP/CP → 族 4；MLA/sparse MLA 后端 → 族 5；metadata/page table/KV gather-store → 族 7；ViT/video → 族 8；MTP/Eagle → 族 9；PP/PD/scheduler/offload/warmup → 族 12）。目录要求先由 Kernel Table/adjacency/metax-status 确认热点，再映射方向；未映射前不要把候选视为结论。
- id: torch-compile-fusion-catalog
  kind: doc
  section: vLLM torch.compile 融合 pass 与 pattern 清单
  scope:
    platforms: any
  evidence:
  - a4k-compile-fusions
  note: 固定刷新日 2026-05-15、源码树 vLLM main@f3d536059；通过 PassConfig 注册。核心 toggle→pass：enable_sp→SequenceParallelismPass；fuse_gemm_comms→AsyncTPPass；fuse_allreduce_rms→AllReduceFusionPass（及后端专用变体）；fuse_minimax_qk_norm→MiniMaxQKNormPass；fuse_norm_quant→RMSNormQuantFusionPass；fuse_act_quant→ActivationQuantFusionPass；fuse_rope_kvcache→RopeKVCacheFusionPass；fuse_rope_kvcache_cat_mla→MLARoPEKVCacheCatFusionPass；fuse_attn_quant→AttnQuantFusionPass/MLAAttnQuantFusionPass；enable_qk_norm_rope_fusion→QKNormRoPEFusionPass；AITER 专用项：fuse_norm_quant+AITER→RocmAiterRMSNormQuantFusionPass、fuse_act_quant+AITER→RocmAiterSiluMulFp8GroupQuantFusionPass、fuse_act_padding+AITER→RocmAiterTritonAddRMSNormPadFusionPass、fuse_mla_dual_rms_norm+AITER→MLADualRMSNormFusionPass（AllReduceFusionPass 另有 ROCm AITER 变体，可用时先跑 AITER add-RMSNorm-pad）。Triage：split norm/add/quant 先比 RMSNormQuant/AllReduceFusion；attention 后 quant 先比 AttnQuant；Q/K norm+RoPE/cache 先比 QKNormRoPE/RopeKVCacheCat/MLA 专属 pass；TP decode 可见 collective 时检查 enable_sp/fuse_gemm_comms；缺
    pass 可能是图范围/后端/dtype/token 数/可用性 guard 不满足。
- id: existing-family-first
  kind: doc
  section: 先查已有家族：fuse/overlap 目录原则
  scope:
    platforms: any
  evidence:
  - a4k-fuse-catalog-intro
  - a4k-overlap-catalog-intro
  note: fuse-overlap-catalog 与 overlap-catalog 只收录可映射到单个融合内核家族、融合 collective+kernel 家族或 profiler 可见 stream 重叠的条目；host-only scheduler/event-loop/executor/offload/load-path 模式被有意排除。流程是先匹配 triage 表与 Trace keywords/Primary code；命中已有行则报告为“已有路径缺失/禁用/回归/后端不支持/可复用到当前 shape”，命中 PR-backed/in-flight 行也按上游或进行中模式报告，只有不匹配任何行才称 novel；vLLM-origin 段作为上游同类参考，不代表当前 checkout 一定有。
- id: pr-audit-cards-examples
  kind: doc
  section: 模型审计卡与代表 PR 样例
  scope:
    platforms: any
  evidence:
  - a4k-pr-watch-sglang
  - a4k-pr-watch-vllm
  - a4k-pr-dsv3-mla
  - a4k-pr-dsv3-mtp
  - a4k-pr-dsv4-topk
  - a4k-pr-dsv4-tile
  - a4k-pr-kimi-gate
  - a4k-pr-kimi-topk
  - a4k-pr-qwen-gdn
  - a4k-pr-qwen-graph
  - a4k-pr-vlm-memcpy
  - a4k-pr-vlm-rope
  note: 'sglang/vllm README 的 watch 表（refresh 2026-05-26）提供跨模型导航（如 rebase 跟踪、NVFP4 MoE、NSA top-k、PDL、batched GPU-to-CPU sync）；逐 PR 审计卡含链接、状态/时间、反查来源、diff 已读范围、动机/类别（性能/后端优化、缺陷修复等）、实现要点、关键 diff 摘录、已读文件与验证风险。代表：sglang/deepseek-v3-r1 PR #3550（FlashInfer MLA attention）与 #3582（NextN MTP，+437/-7 7 文件）；vllm/deepseek-v4 PR #40811（persistent topK BF16 输入，+777/-347 5 文件）与 #41255（Tile Kernels head_compute_mix_kernel，+153/-9 2 文件）；sglang/kimi PR #5440（fused_moe_gate 支持 n_shared_experts，+140/-38 5 文件）与 #13150（biased topk，+71/-14）；sglang/qwen3-next PR #12508（GDN 融合，标题自报最高 0.85% e2e）与 #13081（piecewise CUDA Graph，+112/-3 6 文件）；vllm/qwen-vlm-omni-asr PR #14377（减少 cudaMemcpyAsync）与 #17973（rotary 加速，+121/-83）。这些是历史审计卡，不是在本仓库复现的性能结果。'
- id: op-plan-fields-and-themes
  kind: doc
  section: op_plan 映射字段与常见性能主题
  scope:
    platforms: any
  evidence:
  - a4k-dir-op-plan
  - a4k-metax-themes
  note: op_plan 建议字段：direction_family（12 族之一）、evidence_type（kernel-share / adjacency / metax pass-through / backend mismatch / quant path / topology / recipe）、expected_patch_shape（fuse existing kernels / switch backend / enable existing fast path / retune kernel config / fix graph safety / reduce launch glue / adjust runtime topology）；无法映射说明候选仍太模糊。cautions：并非所有性能 PR 都是 kernel PR；热点必须由 trace 验证；模型专属方向（DeepSeek MLA、Qwen3 GDN、Kimi fused gate、VLM ViT）不要过早折叠为通用桶；trace 已显示 hidden 时不因历史 PR 多就提升方向。明确 MetaX 工作台的 8 条常见性能主题速查（attention backend/decode path、KV cache glue/format/update、scheduler/batch reorder/decode-prefill 分流、W8A8/FP8/int4 quant path、layout/contiguity/materialization、MoE router/fused moe/expert dispatch、model wiring/packed module/冗余 all-reduce、runtime sync removal/sampler warmup/benchmark hygiene）。
- id: catalog-boundaries
  kind: doc
  section: 证据边界与局限
  scope:
    platforms: any
  evidence:
  - a4k-directions-overview
  - a4k-dir-op-plan
  - a4k-compile-fusions
  note: 全部为所引来源材料的上游 PR 历史与文档摘录：PR 计数与方向族归类来自标题/类别标签的启发式汇总，可能误分类；不含 MACA 实测、收益数据或可运行 recipe；vLLM compile 清单是 2026-05-15 的 f3d536059 快照，不是当前 KB 固定 commit，也不代表 vLLM-MetaX fork 的实际启停；不得据此宣称某方向在 C500/C550/C600U 上已有性能收益。
---
**直接结论**：先用当前模型的 trace 热点映射到 12 个方向族，回查该族已有 PR 与上游融合家族后再决定是否称“new”；本卡只提供方向先验，不证明任何方向在当前 checkout 或 MACA 上可用、更快。需要把方向候选落成可执行优化步骤与验收门禁时，跳转 [evidence-driven-optimization-loop](../../shared/guides/evidence-driven-optimization-loop.md)；需要继续追查 vLLM compile 融合 pass 的归属与模式时，跳转 [vllm-compile-fusion-passes](../../shared/concepts/graph-compile/vllm-compile-fusion-passes.md)。

## 方向目录与使用边界

本卡把所引来源材料里的模型 PR 优化史与 vLLM `torch.compile` 资料整理成“方向先验索引”，回答“看到这类热点时，历史上已经有哪些可复用的优化家族”。它不提供 recipe、不包含硬件实测，也不替代当前模型的 trace 证据。

- 快照口径：`model-pr-performance-directions.md` 记录的本地快照含 **663 张性能 PR 卡、覆盖 52 个模型族**；密度最高为 `sglang/deepseek-v3-r1` 121、`sglang/deepseek-v32` 77、`vllm/mixtral-quark-int4fp8-moe` 70、`sglang/kimi` 35、`sglang/qwen3-core` 32。
- 使用顺序固定为：从 `Kernel Table`、adjacency 与 metax-status 取得热点证据 → 映射到 12 族之一 → 先复用该族已有 PR 思路 → 只有不匹配任何族/已有行时才称为“new”。
- 该资料是 direction catalog，不是按时间排列的 changelog；它有意把大量 PR 聚合为可复用主题。
- 本卡通过 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录来源；不复制源仓大表或源码。

## 12 个方向族与典型动作

| 族 | 典型 trace 形态 | 常见优化动作 | 代表 PR 样例 |
|---|---|---|---|
| 1 norm/RoPE/KV write 融合 | rmsnorm/layernorm/qk_norm、rope/mrope、reshape/cat/cache write/quant write 等相邻小核 | 融合 QK norm+RoPE、RoPE+KV cache write、RMSNorm+quant、投影 glue（split/reshape/cat/flatten） | qwen3-core #19059/#21458/#14093；deepseek-v4 #40392/#41263；qwen3-core #17735；glm46-glm47 #21403 |
| 2 MoE router/gate/fused-expert | router GEMM、topk/grouped-topk、dispatch/combine、shared expert append/merge | fused router、fused grouped-topk/gate、shared expert fusion、fused expert runner、去 pad/slice glue | mixtral #2542/#2769/#7766；deepseek-v3-r1 #4530/#4918/#5371/#20089；kimi #13287/#13332/#13374；qwen3-core #32082 |
| 3 量化低比特 | FP8/MXFP4/NVFP4/W4A16/W4A4/Quark/compressed-tensors/GPTQ/ModelOpt 的 quant/dequant/scale/layout 路径 | RMSNorm+quant、FP8 KV write/dequant/gather 融合、低比特 MoE runner、weight-load/scale-layout 修复、per-token/per-block quant | mixtral #4244/#4343/#5039；deepseek-v3-r1 #12689/#13617/#15315/#15380/#21529；qwen3-core #27492；minimax #42497 |
| 4 通信融合与分布式 | allreduce/reduce-scatter/all-gather、DeepEP dispatch/combine、TP/EP/CP/DP 协调、collective 紧邻 norm/gate | allreduce+norm/epilogue 融合、低延迟 FP8 通信、dispatch/combine 后端替换、RS/CP/EP 路径修复 | qwen3-core #9973；qwen35 #19889；deepseek-v32 #22390/#21249；deepseek-v3-r1 #14162/#22316；gpt-oss #23819 |
| 5 attention backend 替换与 MLA 特化 | 多种 attention/MLA 后端（FlashInfer、FlashMLA、FA3、TokenSpeed、sparse prefill/NSA 等）的可见 prep 核 | prefill/decode 切后端、接入专用 MLA kernel 家族、按代际拆路径、sparse prefill/indexer kernel | deepseek-v3-r1 #4472/#4514/#4831/#6109；deepseek-v4 #24925；deepseek-v3-r1 #27532/#41778 |
| 6 CUDA Graph 与 graph-safe persistent | launch 过多、graph fallback/eager-only 小岛、每 token 重复 metadata 核 | piecewise CUDA Graph、graph-safe persistent/metadata/indexer、warmup/precompile/launch 修复 | kimi #13466/#15100；deepseek-v3-r1 #15531/#22128/#37421；deepseek-v32 #16841；qwen3-next #25743 |
| 7 KV cache/metadata/cache hierarchy | metadata setup、page table/indexer/K-cache gather/store、radix/HiCache/offload/cache strip | 融合 metadata/store/gather、启用 radix/HiCache/cache-aware scheduler、裁剪无用 token | deepseek-v32 #17554/#19148/#22850；deepseek-v4 #42236/#24691；qwen-vlm-omni-asr #5349；deepseek-v3-r1 #23315 |
| 8 多模态 encoder/video | ViT attention/vision encoder/video token 预处理、MRoPE、ViT DP/encoder cache | ViT full CUDA Graph、ViT DP、ViT 后端选择、video 预处理清理、缓存正确性解锁快路径 | qwen-vlm-omni-asr #24955/#25445/#35963/#38061/#12240；deepseek-ocr #40830/#41736/#42151；kimi #22858 |
| 9 speculative decoding/MTP | draft model 路径、MTP/NextN/EAGLE/spec steps、accept/reject 控制核 | 启用 MTP/EAGLE、修 draft 加载保持 spec 路径、spec graph-safe、自适应 speculative steps | deepseek-v3-r1 #3582/#11652/#21599/#23336；qwen3-core #26485；gpt-oss #25246；minimax #37512；qwen3-next #26437；kimi #24826 |
| 10 硬件/后端特定调优 | 仅在某代际或后端出现的 decode 性能悬崖、small-M 退化 | 按硬件/后端调 fused-MoE 配置、small-M decode 调优、backend dispatch、按设备代际选 JIT/tile | deepseek-v3-r1 #17133/#18624；kimi #22208；deepseek-v4 #24816；glm46-glm47 #26818；deepseek-v32 #18319；minimax #22300 |
| 11 GEMM epilogue/projection glue/launch reduction | rearrange/reshape/split/cat/copy/flatten 等非 matmul glue、launch 多但单核短 | 去掉无用 pad/slice、rearrange 换 flatten/index_select/布局感知操作、packs 吸收进一个 kernel、projection 与 quant/routing 重叠 | qwen35 #20386/#42311；deepseek-v32 #12094；deepseek-v3-r1 #17688/#38684；gpt-oss #30647 |
| 12 serving schedule/topology/recipe | PP/PD/CP/DP/EP 启用、HiCache/offload/host pool、warmup/precompile、cookbook 选错 checkpoint/后端 | 核对 topology/recipe/warmup 后再动 kernel；修 host pool 布局、编译+CUDA Graph、fused MoE autotune 支持 | deepseek-v4 #23756/#23883/#24704/#25282/#25569；minimax #22589；qwen-vlm-omni-asr #13075；internvl35 #23909 |

## 从热点到方向：Quick Mapping 与使用步骤

- **Quick Mapping（按热点形态查族）**：norm/rope/cache write 周边许多 tiny elementwise → 族 1；router/topk/shared experts/fused MoE 主导 → 族 2；FP8/MXFP4/NVFP4/W4A16/scale 主导 → 族 3；AllReduce/DeepEP/EP/TP/CP 开销主导 → 族 4；attention backend（尤其 MLA/sparse MLA）问题 → 族 5；graph capture 阻断 overlap 或 launch 过多 → 族 6；KV cache/metadata 核主导 → 族 7；ViT/video encoder 主导 → 族 8；spec decode/MTP/Eagle trace 主导 → 族 9；small-M decode/某后端性能悬崖 → 族 10；大 matmul/projection glue 碎片化 → 族 11；性能依赖 PP/PD/scheduler/offload/warmup → 族 12。
- **先验证再归类**：热点仍必须由 trace 证据验证；一个热点可能同时像多个族（如 norm+quant 既像族 1 也像族 3），先查两个族已有的 PR/目录行，仍不能解释再加入 watchlist 或写新方向。
- **不要把模型专属方向过早通用化**：DeepSeek MLA、Qwen3 GDN、Kimi fused gate、VLM ViT 路径有强模型特征；先查模型专属审计卡，再考虑折叠进通用族。
- **hidden 不因历史多而升级**：如果 trace 显示某操作已隐藏在 graph replay 或其他路径下，不要仅因该族历史 PR 多就把它提升为候选。

## vLLM torch.compile 融合 pass 与 pattern 清单

来源固定为刷新日 `2026-05-15`、上游 vLLM `origin/main@f3d536059` 的 `vllm-torch-compile-fusions.md`；这些 pass 由 `vllm/compilation/passes/pass_manager.py` 的 `PassConfig` 注册。把它当作“上游已有 pattern 先例”，判断新机会前先对照。

| Toggle | Pass | 目标 shape |
|---|---|---|
| `enable_sp` | `SequenceParallelismPass` | residual/norm 周围 all-reduce 改写为 reduce-scatter + 本地计算 + all-gather |
| `fuse_gemm_comms` | `AsyncTPPass` | GEMM 与 reduce-scatter/all-gather 通过 symmetric-memory collective 重叠 |
| `fuse_allreduce_rms` | `AllReduceFusionPass`（及 ROCm AITER 变体） | all-reduce 后接 RMSNorm、可选 residual add、可选 FP8/NVFP4 quant；来源说明当前 pass ordering 在可用时先运行 AITER add-RMSNorm-pad 再走本融合 |
| `fuse_minimax_qk_norm` | `MiniMaxQKNormPass` | MiniMax Q/K all-reduce + RMSNorm decode 路径 |
| `fuse_norm_quant` | `RMSNormQuantFusionPass` | RMSNorm 或 fused-add-RMSNorm 后接 FP8/FP4 quant |
| `fuse_norm_quant` + AITER | `RocmAiterRMSNormQuantFusionPass` | ROCm AITER RMSNorm / fused-add-RMSNorm 后接 AITER 或 vLLM quant |
| `fuse_act_quant` | `ActivationQuantFusionPass` | SiLU-and-mul 后接 FP8/NVFP4/block quant |
| `fuse_act_quant` + AITER | `RocmAiterSiluMulFp8GroupQuantFusionPass` | AITER SiLU-and-mul 后接 FP8 group quant |
| `fuse_act_padding` + AITER | `RocmAiterTritonAddRMSNormPadFusionPass` | AITER fused-add-RMSNorm 后接 padding 到下一 layout |
| `fuse_mla_dual_rms_norm` + AITER | `MLADualRMSNormFusionPass` | MLA Q/KV 成对 RMSNorm 融合为 `fused_mla_dual_rms_norm` |
| `fuse_rope_kvcache` | `RopeKVCacheFusionPass` | RoPE + paged KV-cache update（在 split cleanup pass 之后） |
| `fuse_rope_kvcache_cat_mla` | `MLARoPEKVCacheCatFusionPass` | MLA `q_pe`/`k_pe` RoPE + unified MLA KV-cache update（融合 concat/cache op） |
| `fuse_attn_quant` | `AttnQuantFusionPass` / `MLAAttnQuantFusionPass` | attention 输出后接 FP8/NVFP4/FP8 group quant |
| `enable_qk_norm_rope_fusion` | `QKNormRoPEFusionPass` | packed QKV 上的 Q/K RMSNorm + RoPE |

Pattern inventory 覆盖 `fusion/allreduce_rms_fusion.py`、`rms_quant_fusion.py`、`act_quant_fusion.py`、`qk_norm_rope_fusion.py`、`rope_kvcache_fusion.py`、`mla_rope_kvcache_cat_fusion.py`、`attn_quant_fusion.py`、`mla_attn_quant_fusion.py`、`minimax_qk_norm_fusion.py`、`sequence_parallelism.py`、`collective_fusion.py` 等（以及后端专用融合文件）。

Triage 规则（来自同一文件）：

- split norm/add/quant：先比 `RMSNormQuantFusionPass`、后端变体与 `AllReduceFusionPass`。
- attention 输出后 quant：先比 `AttnQuantFusionPass` / `MLAAttnQuantFusionPass`，不要只盯着手写 attention kernel。
- Q/K norm 后 RoPE 或 cache update：`QKNormRoPEFusionPass`、`RopeKVCacheFusionPass`、`MLARoPEKVCacheCatFusionPass` 是三个不同 pass，分别比对。
- TP decode trace 可见 collective：检查 `enable_sp` / `fuse_gemm_comms` 是否会把同一区域变成 sequence-parallel 或 AsyncTP overlap。
- 缺少某个 vLLM compile fusion 可能是有意的：图范围、后端支持检查、dtype、token 数或后端可用性不满足对应 pass guard。

**反例**：把“trace 中有 split norm+quant”直接判为 novel，跳过对照 pass 清单；或者把上游 vLLM 的 pass 名称直接当成 MetaX/vLLM-MetaX 已启用的能力。该清单基于 2026-05-15 特定源码树，非当前知识仓固定 commit，也未在 MACA 验证。

## 先查已有家族：fuse/overlap 目录原则

`fuse-overlap-catalog.md` 与 `overlap-catalog.md` 是“source-backed lookup table”，使用步骤一致：

1. 从 triage 表或 overlap-opportunity 表开始，按 `Trace keywords`/`Primary code` 或可见 kernel window、collective window、stream 级重叠匹配行。
2. 命中 mainline 行 → 报告为已有优化/重叠家族在当前后端缺失、禁用、回归或不支持；命中 `PR-backed / in-flight` 行 → 报告为上游或进行中模式，不称 novel。
3. 只有不匹配任何 mainline、PR-backed 或 vLLM-origin 行时才称 “new”。`vLLM-origin` 是上游对比参考，不一定存在于当前 checkout，但仍应作为同类家族先核查。
4. 两个目录有意排除 host-only scheduler、event-loop、executor、offload、load-path 模式；它们只收可映射到单个融合 GPU/NPU kernel 家族、融合 collective+kernel 家族或 profiler 可见 stream 重叠的条目。

`overlap-catalog.md` 的 2026-04-22 刷新记录还提到：关闭未合并的参考 PR 会从 PR-backed 区移除，因此“目录里没有”不等于历史上从未出现，需按当前刷新状态理解。

## 模型审计卡与代表 PR 样例

- `sglang/README.md` 与 `vllm/README.md` 的 watch 表（refresh `2026-05-26`）是跨模型导航提示：例如 rebase 跟踪、NVFP4 CUTLASS MoE 的 fused SiLU+Mul 量化、NSA top-k 后端选择、skip redundant TileLang decode cat/copy、torch.compile local compilation、PDL for selected kernels、batched GPU-to-CPU sync 等。表内状态/信号只是“先检查”，不是性能保证。
- 逐 PR 审计卡结构一致：标题含 PR 编号；字段包括链接、状态/时间、反查来源、代码 diff 已读范围（文件数/增删/可读 patch 行数）、动机（标题、模型线、类别、主要 diff、技术摘要）、实现要点（文件级 hunk/符号）、关键 diff 摘录、已读文件、验证与风险。类别除“性能/后端优化”外还有缺陷修复、模型支持/运行时入口、文档/测试/CI 等，需要按类别过滤。
- 代表样例（均可回查上面的 source locator）：
  - `sglang/deepseek-v3-r1` PR `#3550`（FlashInfer MLA attention，merged 2025-02-14，12 文件 +296/-132）与 PR `#3582`（NextN MTP speculative decoding，merged 2025-02-14，7 文件 +437/-7，引入 `is_nextn` 并在 forward 增加 `is_target_verify`/`is_draft_extend` 条件）。
  - `vllm/deepseek-v4` PR `#40811`（persistent topK BF16 输入，open 2026-04-24，5 文件 +777/-347；`sparse_attn_indexer` 增加 `use_bf16_scores`、`logits_dtype` 在 bfloat16/float32 间选择）与 PR `#41255`（Tile Kernels `head_compute_mix_kernel`，merged 2026-05-01，2 文件 +153/-9；`hc_head` 与 `mhc.py` 的 `tilelang.jit`）。
  - `sglang/kimi` PR `#5440`（`fused_moe_gate` 支持 `n_shared_experts`，merged 2025-04-18，5 文件 +140/-38，测试参数化 `[0,1,8,16]`）与 PR `#13150`（`kimi_k2_thinking` biased topk，+71/-14，`kimi_k2_biased_topk_impl` 使用 `torch.compile(dynamic=True)`）。
  - `sglang/qwen3-next` PR `#12508`（把 `b.sigmoid()`、`fused_gdn_gating`、unsqueeze 融合为一个 kernel，标题自报最高 0.85% e2e，3 文件 +71/-51）与 PR `#13081`（piecewise CUDA Graph，6 文件 +112/-3）。
  - `vllm/qwen-vlm-omni-asr` PR `#14377`（减少 `cudaMemcpyAsync`，2 文件 +70/-24）与 PR `#17973`（rotary position embedding 加速，1 文件 +121/-83，含 `lru_cache`）。
- **反例**：只按 PR 标题关键词统计热点、不看逐 PR diff/风险字段；或者把某模型审计卡里的一条改动当成通用规则（每张卡的“验证与风险”都指出需要 checkpoint/mock smoke 与准确/数值回归）。

## op_plan 映射字段与常见性能主题

`model-pr-performance-directions.md` 建议每个 shortlist 候选先回答：

- `direction_family`：上面 12 族之一。
- `evidence_type`：`kernel-share`、`adjacency`、`metax pass-through`、`backend mismatch`、`quant path`、`topology / recipe`。
- `expected_patch_shape`：`fuse existing kernels`、`switch backend`、`enable existing fast path`、`retune kernel config`、`fix graph safety`、`reduce launch glue`、`adjust runtime topology`。
- 若候选无法映射到这些字段，说明它仍太模糊，不应进入实现。

同一文件的 Important Cautions：

- 不是所有性能 PR 都是 kernel PR；有些是部署 recipe、分布式 topology 或 graph-safety 修复。
- 热点必须由 trace 证据验证；方向目录只是先验。
- 模型专属方向（DeepSeek MLA、Qwen3 GDN、Kimi fused gate、VLM ViT）不要过早折叠进通用桶。
- trace 显示 “already hidden” 时，不要因为历史 PR 多就提升该方向。

`vllm-metax-model-optimization-guide` 的 8 条常见性能主题速查（作为方向类别而非具体 patch 结论）：1 attention backend/decode path；2 KV cache glue/format/update；3 scheduler/batch reorder/decode-prefill 分流；4 W8A8/FP8/int4 quant path；5 layout/contiguity/materialization；6 MoE router/fused moe/expert dispatch；7 model wiring/packed module/冗余 all-reduce 移除；8 runtime sync removal/sampler warmup/benchmark hygiene。

## 证据边界与局限

- **数据是启发式汇总**：663 卡/52 族与方向族归类来自性能 PR 卡的标题/类别标签聚合；同一 PR 可能落在多个族或误分类，计数只用于判断“哪类问题历史上反复出现”，不能当覆盖率或收益估计。
- **非 MACA 实测**：全部资料是上游 vLLM/SGLang 等框架的 PR 历史与文档摘录，不含 MACA/C500/C550/C600U 实测、吞吐/延迟收益或可运行配方；引用到 MetaX 前必须在目标环境用 trace 复核。
- **版本快照**：方向目录的 watch 表是 2026-05-26，vLLM compile fusion 清单是 2026-05-15 的 `f3d536059`，均非知识仓固定 Git revision；后续源码可能已变化。
- **与家族历史卡的关系**：本卡只作“跨模型方向索引”，具体 Qwen/GLM/Kimi/DeepSeek 等家族历史卡若仓内已有，应与本目录联动查阅；不要把本目录当作某家族的完整 PR 清单。
- **来源**：本卡通过 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录相对路径/SHA256/行数，不复制源仓大表或源码。
