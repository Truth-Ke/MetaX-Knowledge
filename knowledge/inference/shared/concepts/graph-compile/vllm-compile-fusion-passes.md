---
type: Concept
title: vLLM 上游 torch.compile 编译期融合 pass 与 pattern inventory（f3d536059，2026-05-15 刷新）
description: 基于 vllm-baseline-hotspot-analysis 参考文档梳理 vLLM 上游 src 树 origin/main f3d536059（2026-05-15 刷新）经 PassConfig 注册的编译期融合 pass 列表、15 行/12 个源文件的 pattern inventory 与替换线索、trace 分诊规则与 pass guard 边界，以及相关 overlap 家族和 PassConfig/PR 开关；非 MACA 验证、非固定知识仓快照，platforms=unknown。
tags:
- task.optimization
- task.design
- task.lookup
- topic.compilation
- topic.graph_execution
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: fusions-head
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L1-L11
  role: primary
- key: fusions-passes
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L13-L34
  role: primary
- key: fusions-patterns
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L36-L54
  role: primary
- key: fusions-triage
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L56-L71
  role: constraint
- key: overlap-patterns
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L240-L291
  role: reference
- key: overlap-toggles
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L322-L336
  role: constraint
aliases:
- vLLM compile fusion passes
- PassConfig fuse_norm_quant
- RMSNormQuantFusionPass
- AttnQuantFusionPass
- fuse_rope_kvcache_cat_mla
- vLLM pattern inventory
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: snapshot-refresh
  kind: doc
  section: 快照与适用边界
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - fusions-head
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L1-L11
  note: '参考文档刷新时间为 2026-05-15，源树为 vLLM origin/main 提交 f3d536059；文档称 2317682f9 之后在 2026-05-15 刷新时无新增 LLM compile-fusion pass，mainline #40392 的 MLA RoPE + KV-cache cat fusion 已包含。用途是针对 trace 中 split kernels 判断是否已被 vLLM torch.compile pattern matcher 覆盖；在把类似 SGLang 机会称为新方向前应先把它视为上游先例。该源树不是知识仓固定 snapshot，且未在 MACA 上验证；上游 pass 名称/源码路径随版本漂移。'
- id: pass-registration
  kind: doc
  section: PassConfig 注册的编译期融合 pass
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - fusions-passes
  - overlap-toggles
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L13-L34; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L322-L336
  note: vLLM 在 vllm/compilation/passes/pass_manager.py 中经 PassConfig 注册以下 toggle→pass→目标形态（文档列 15 行，含带 AITER 变体的重复 toggle）：enable_sp→SequenceParallelismPass（residual/norm 周围 all-reduce 改 reduce-scatter+本地计算+all-gather）；fuse_gemm_comms→AsyncTPPass（GEMM 与 reduce-scatter/all-gather 经对称内存 collective 重叠）；fuse_allreduce_rms→AllReduceFusionPass 或 ROCm AITER 变体（all-reduce 后接 RMSNorm、可选 residual add、可选 FP8/NVFP4 quant；当前顺序在可用时先跑 AITER add-RMSNorm-pad）；fuse_minimax_qk_norm→MiniMaxQKNormPass；fuse_norm_quant→RMSNormQuantFusionPass（RMSNorm 或 fused-add-RMSNorm 后接 FP8/FP4 quant）及 +AITER→RocmAiterRMSNormQuantFusionPass；fuse_act_quant→ActivationQuantFusionPass（SiLU-and-mul 后接 FP8/NVFP4/block quant）及 +AITER→RocmAiterSiluMulFp8GroupQuantFusionPass；fuse_act_padding +AITER→RocmAiterTritonAddRMSNormPadFusionPass；fuse_mla_dual_rms_norm +AITER→MLADualRMSNormFusionPass（MLA 成对 Q/KV RMSNorm 合并为 fused_mla_dual_rms_norm）；fuse_rope_kvcache→RopeKVCacheFusionPass；fuse_rope_kvcache_cat_mla→MLARoPEKVCacheCatFusionPass（q_pe/k_pe
    RoPE + unified MLA KV-cache update）；fuse_attn_quant→AttnQuantFusionPass 或 MLAAttnQuantFusionPass（attention 输出后 FP8/NVFP4/FP8 group quant）；enable_qk_norm_rope_fusion→QKNormRoPEFusionPass（packed QKV 上 Q/K RMSNorm + RoPE）。
- id: pattern-inventory
  kind: doc
  section: Pattern inventory 与替换线索
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - fusions-patterns
  - overlap-patterns
  - overlap-toggles
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L36-L54; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L240-L291,L322-L336
  note: '文档表列 15 行、覆盖 12 个不同源文件的 pattern classes 与 trace clue/replacement：fusion/allreduce_rms_fusion.py（AllReduceRMSNormPattern、AllReduceFusedAddRMSNormPattern、AllReduceFusedRMSNormStaticQuantFP8Pattern、AllReduceFusedAddRMSNormStaticQuantFP8Pattern、AllReduceFusedRMSNormStaticQuantNVFP4Pattern、AllReduceFusedAddRMSNormStaticQuantNVFP4Pattern 共 6 个；trace clue 为 TP all-reduce 直接接 RMSNorm/residual-add/quant；替换为 flashinfer_trtllm_fused_allreduce_norm + FlashInfer pattern codes）；fusion/rms_quant_fusion.py（RMSNormStaticQuant/FusedAddRMSNormStaticQuant/DynamicQuant/GroupQuant 等 6 个；替换 _C.rms_norm_*_quant、fused_add_rms_norm_*_quant 或 per-block quant custom op）；fusion/rocm_aiter_fusion.py（Aiter RMSNorm/fused-add quant 4 个、AiterSiluMulFp8GroupQuant、AddAiterRMSNormPad、MLADualRMSNormPattern；替换 AITER 对应 fused custom ops 与 torch.ops.vllm.fused_mla_dual_rms_norm）；fusion/act_quant_fusion.py（SiluMulFp8StaticQuant/SiluMulNvfp4Quant/SiluMulBlockQuant；替换 fused activation-plus-quant op）；fusion/qk_norm_rope_fusion.py（QkNormRopePattern；替换
    _C.fused_qk_norm_rope）；fusion/rope_kvcache_fusion.py（RopeReshapeKVCachePattern；替换 vllm.fused_rope_and_unified_kv_cache_update）；fusion/mla_rope_kvcache_cat_fusion.py（MLARoPEKVCacheCatPattern；替换 vllm.fused_rope_unified_mla_kv_cache_update，底层 concat_and_cache_mla_rope_fused）；fusion/attn_quant_fusion.py（AttnFp8StaticQuant/AttnNvfp4Quant）；fusion/mla_attn_quant_fusion.py（MLAAttnFp8StaticQuant/Nvfp4Quant/Fp8GroupQuant）；fusion/minimax_qk_norm_fusion.py（MiniMaxQKNormPattern；替换 vllm.minimax_qk_norm_fused / Lamport fused kernel）；fusion/sequence_parallelism.py（First/Middle AllReduceRMSNorm 及 StaticFP8 共 4 pattern；替换为 sequence-parallel reduce-scatter/本地 norm/all-gather staging）；fusion/collective_fusion.py（GEMM/AllGather/ScaledMM/CutlassScaledMM/FlashInferBMM FP8 的 ReduceScatter 与 AllGather 共 8 pattern；替换 symmetric-memory fused matmul+collective）。fuse-overlap-catalog 还记录相关 overlap 家族：AsyncTP GEMM+collective（fuse_gemm_comms）、Sequence Parallelism staging（enable_sp）、shared-expert aux_stream、DCP async
    all-to-all；以及 PR-backed/in-flight 线索（如 #35968 DSV3.2 多流 indexer overlap、#37110 Triton attention+per-group FP8、#38445 MiniMax-M2 FP32 gate、#38621 QK norm+RoPE+cache+quant、#37646 ROCm AITER allreduce+RMSNorm、#36413 FlashInfer RMSNorm+FP4、#39301 GLM5 router GEMM PDL、#41455 ROCm WMMA、#41263 DSV4 norm+router、#41428 DSV4 indexer Q quant、#41255 DSV4 Tile、#41441 AR+mhc_post、#41446/#39748 GatedDeltaNet、#41433/#41434/#41429/#40561 GPU-CPU sync removal、#36823 vLLM IR fused_add_rms_norm overload 可见性影响下游 norm+quant fusion 是否匹配）。'
- id: triage-rules
  kind: doc
  section: Trace 分诊规则与 pass guard
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - fusions-triage
  - overlap-patterns
  - overlap-toggles
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L56-L71; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L291-L291,L322-L336
  note: 分诊规则：trace 出现拆分的 norm/add/quant 时先对比 RMSNormQuantFusionPass、AITER 变体与 AllReduceFusionPass；出现 attention 输出后接 quant kernel 时对比 AttnQuantFusionPass 或 MLAAttnQuantFusionPass（不要只看手写 attention kernel）；出现 Q/K norm 后接 RoPE 或 cache update 时分别对比 QKNormRoPEFusionPass、RopeKVCacheFusionPass 与 MLA 专用的 MLARoPEKVCacheCatFusionPass（三个独立 pass）；TP decode trace 出现 collective 时检查 enable_sp 与 fuse_gemm_comms 是否可把同一区域变为 sequence-parallel 或 AsyncTP overlap。缺失 vLLM compile fusion 可能是有意：graph range、backend support check、dtype、token count 或 AITER/FlashInfer 可用性不满足 pass-specific guard。PassConfig 相关开关（fuse-overlap-catalog:322-336）：fuse_allreduce_rms、fuse_norm_quant、fuse_act_quant、fuse_attn_quant、fuse_mla_dual_rms_norm、enable_qk_norm_rope_fusion、fuse_rope_kvcache（按 token count 限范围）、fuse_rope_kvcache_cat_mla、fuse_minimax_qk_norm、fuse_act_padding、enable_sp、fuse_gemm_comms（有效时自动启用 enable_sp）；#36823 指出 vLLM IR 的 fused_add_rms_norm overload 可见性可能影响下游融合是否命中。
- id: boundary
  kind: doc
  section: 证据边界与限制
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - fusions-head
  - fusions-triage
  - overlap-patterns
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/vllm-torch-compile-fusions.md#L1-L11,L56-L71; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L240-L291
  note: 全部内容来自上游 vLLM 参考文档（f3d536059@2026-05-15 刷新与 fuse-overlap-catalog），非知识仓固定快照、非 MACA 验证、无本卡运行或性能数据；pass 名称、源码路径、PR 状态与 guard 条件随上游版本漂移，需按目标 checkout 复核。现有公开卡 inference/shared/concepts/graph-compile/torch-compile 保持不变，本卡作为补充卡单向链接主卡（主卡当前未回链）；不使用平台过滤命中（claim platforms=unknown），不声明 C500/C550/C600-U 支持。未复制原文档大表全文。
---
# vLLM 上游 torch.compile 编译期融合 pass 与 pattern inventory

本卡作为 [torch.compile](torch-compile.md) 的补充卡，只记录 vLLM 上游参考文档中的编译期融合 pass、pattern inventory 与分诊线索，不修改主卡。源文档刷新于 2026-05-15，源树为 vLLM `origin/main` 提交 `f3d536059`；文档称自 `2317682f9` 后无新增 LLM compile-fusion pass，mainline `#40392` 的 MLA RoPE + KV-cache cat fusion 已包含（`vllm-torch-compile-fusions.md:1-11`）。该源树不是知识仓注册快照，也**不是 MACA 验证**；所有 claim 的 scope 为 `platforms: unknown, framework: vllm`。

**结论与跳转**：trace 中出现拆分的 norm/add/quant、RoPE/KV-cache 或 TP collective 时，先用本卡的 pass inventory 与 trace 分诊规则核对这些上游先例和 guard，再判断是否为 SGLang/MetaX 的新机会；若你要查的是 PyTorch 通用 `torch.compile` 机制而不是 vLLM 特定融合 pass 清单，跳转到 [torch.compile](torch-compile.md)。本卡只作上游文档先例，不构成 MACA 当前版本支持声明。

## 快照与适用边界

- 用途：trace 中出现拆分 kernel 时，判断该 shape 是否已由 vLLM `torch.compile` 的 pattern matcher 覆盖；把类似机会称为新方向前，先检查这些上游先例。
- 时间边界：刷新日为 2026-05-15，源树 `f3d536059`；pass 名称、源码路径与 PR 状态随上游演进，需按目标 checkout 复核。
- 不属于：本卡不说明 SGLang/MetaX 的当前实现、不给出实测收益，也不把上游 pass 当作所有后端都启用；具体启用取决于 `PassConfig`、后端支持、dtype、token count 与依赖（AITER/FlashInfer）等 guard。

## PassConfig 注册的编译期融合 pass

vLLM 在 `vllm/compilation/passes/pass_manager.py` 中经 `PassConfig` 注册（`vllm-torch-compile-fusions.md:13-34`）：

| Toggle | Pass | 目标形态 |
|---|---|---|
| `enable_sp` | `SequenceParallelismPass` | residual/norm 周围 all-reduce 变为 reduce-scatter、本地计算、all-gather |
| `fuse_gemm_comms` | `AsyncTPPass` | GEMM 与 reduce-scatter/all-gather 通过对称内存 collective 重叠 |
| `fuse_allreduce_rms` | `AllReduceFusionPass` 或 ROCm AITER 变体 | all-reduce 后接 RMSNorm、可选 residual add、可选 FP8/NVFP4 quant；可用时顺序先跑 AITER add-RMSNorm-pad |
| `fuse_minimax_qk_norm` | `MiniMaxQKNormPass` | MiniMax Q/K all-reduce 加 RMSNorm decode 路径 |
| `fuse_norm_quant` | `RMSNormQuantFusionPass` | RMSNorm 或 fused-add-RMSNorm 后接 FP8/FP4 quant |
| `fuse_norm_quant` + AITER | `RocmAiterRMSNormQuantFusionPass` | ROCm AITER RMSNorm/fused-add-RMSNorm 后接 AITER 或 vLLM quant |
| `fuse_act_quant` | `ActivationQuantFusionPass` | SiLU-and-mul 后接 FP8/NVFP4/block quant |
| `fuse_act_quant` + AITER | `RocmAiterSiluMulFp8GroupQuantFusionPass` | AITER SiLU-and-mul 后接 FP8 group quant |
| `fuse_act_padding` + AITER | `RocmAiterTritonAddRMSNormPadFusionPass` | AITER fused-add-RMSNorm 后 padding 到下一布局 |
| `fuse_mla_dual_rms_norm` + AITER | `MLADualRMSNormFusionPass` | MLA 成对 Q/KV RMSNorm 合并为 `fused_mla_dual_rms_norm` |
| `fuse_rope_kvcache` | `RopeKVCacheFusionPass` | RoPE 加 paged KV-cache update（在 split cleanup pass 之后） |
| `fuse_rope_kvcache_cat_mla` | `MLARoPEKVCacheCatFusionPass` | MLA `q_pe`/`k_pe` RoPE 加 unified MLA KV-cache update（fused concat/cache op） |
| `fuse_attn_quant` | `AttnQuantFusionPass` | attention 输出后接 FP8/NVFP4 quant |
| `fuse_attn_quant` | `MLAAttnQuantFusionPass` | MLA attention 输出后接 FP8/NVFP4/FP8 group quant |
| `enable_qk_norm_rope_fusion` | `QKNormRoPEFusionPass` | packed QKV 上的 Q/K RMSNorm 加 RoPE |

文档共列 15 行（含同 toggle 的不同 pass/变体）；其中 AITER 相关行仅适用于带 AITER 的后端，属于条件性先例而非通用保证。

## Pattern inventory 与替换线索

`vllm-torch-compile-fusions.md:36-54` 列出 15 行 pattern、覆盖 12 个不同源文件（其中 `rocm_aiter_fusion.py` 占 4 行）的 pattern classes；按融合族归纳如下（完整类名与逐行表以来源为准）：

- **AllReduce + RMSNorm（`fusion/allreduce_rms_fusion.py`）**：`AllReduceRMSNormPattern`、`AllReduceFusedAddRMSNormPattern`、`AllReduceFusedRMSNormStaticQuantFP8Pattern`、`AllReduceFusedAddRMSNormStaticQuantFP8Pattern`、`AllReduceFusedRMSNormStaticQuantNVFP4Pattern`、`AllReduceFusedAddRMSNormStaticQuantNVFP4Pattern` 共 6 类；trace 线索是 TP all-reduce 紧接 RMSNorm、residual-add RMSNorm 或 quant；替换为 `flashinfer_trtllm_fused_allreduce_norm` 配合 FlashInfer pattern codes。
- **RMSNorm + quant（`fusion/rms_quant_fusion.py`）**：`RMSNormStaticQuantPattern`、`FusedAddRMSNormStaticQuantPattern`、`RMSNormDynamicQuantPattern`、`FusedAddRMSNormDynamicQuantPattern`、`RMSNormGroupQuantPattern`、`FusedAddRMSNormGroupQuantPattern` 6 类；trace clue 为 RMSNorm/fused-add 后接 static FP8、dynamic per-token FP8、FP8 group quant 或 NVFP4；替换 `_C.rms_norm_*_quant`、`_C.fused_add_rms_norm_*_quant` 或 per-block quant custom op。
- **AITER 系列（`fusion/rocm_aiter_fusion.py`）**：AITER RMSNorm/fused-add dynamic quant 与 FP8 group quant 4 类、`AiterSiluMulFp8GroupQuantPattern`、`AddAiterRMSNormPadPattern`、`MLADualRMSNormPattern`；替换 AITER 对应 fused RMSNorm-quant/`act_mul_fused_fp8_group_quant`/add-RMSNorm-pad 与 `torch.ops.vllm.fused_mla_dual_rms_norm`。
- **Activation + quant（`fusion/act_quant_fusion.py`）**：`SiluMulFp8StaticQuantPattern`、`SiluMulNvfp4QuantPattern`、`SiluMulBlockQuantPattern`；trace clue 为 SiLU-and-mul 输出立即量化；替换 fused activation-plus-quant custom op。
- **Q/K norm + RoPE（`fusion/qk_norm_rope_fusion.py`）**：`QkNormRopePattern`（Q/K RMSNorm、split/getitem reshape、再 RoPE）；替换 `_C.fused_qk_norm_rope`。
- **RoPE + KV cache（`fusion/rope_kvcache_fusion.py`）**：`RopeReshapeKVCachePattern`（RoPE 输出接 reshape/cache update）；替换 `vllm.fused_rope_and_unified_kv_cache_update`。
- **MLA RoPE + KV cache cat（`fusion/mla_rope_kvcache_cat_fusion.py`）**：`MLARoPEKVCacheCatPattern`（`q_pe`/`k_pe` MLA RoPE 流入 `unified_mla_kv_cache_update`）；替换 `vllm.fused_rope_unified_mla_kv_cache_update`，底层 `concat_and_cache_mla_rope_fused`（即刷新说明中的 #40392）。
- **Attention + quant（`fusion/attn_quant_fusion.py`、`fusion/mla_attn_quant_fusion.py`）**：`AttnFp8StaticQuantPattern`、`AttnNvfp4QuantPattern`、`MLAAttnFp8StaticQuantPattern`、`MLAAttnNvfp4QuantPattern`、`MLAAttnFp8GroupQuantPattern`；替换为支持融合输出量化的 backend attention op。
- **MiniMax QK norm（`fusion/minimax_qk_norm_fusion.py`）**：`MiniMaxQKNormPattern`（`forward_qk` 中 Q/K variance all-reduce 除 TP world size 后 RMS apply）；替换 `vllm.minimax_qk_norm_fused` / Lamport fused kernel。
- **Sequence parallelism（`fusion/sequence_parallelism.py`）**：`FirstAllReduceRMSNormPattern`、`MiddleAllReduceRMSNormPattern` 及 StaticFP8 共 4 类；trace clue 为 full-graph TP 模型中 all-reduce 与 norm 块；替换为 sequence-parallel reduce-scatter、本地 norm、all-gather 分阶段。
- **Collective fusion（`fusion/collective_fusion.py`）**：`GEMMReduceScatterPattern`、`AllGatherGEMMPattern`、`ScaledMMReduceScatterPattern`、`AllGatherScaledMMPattern`、`CutlassScaledMMReduceScatterPattern`、`AllGatherCutlassScaledMMPattern`、`FlashInferBMMFP8ReduceScatterPattern`、`FlashInferAllGatherBMMFP8Pattern` 8 类；trace clue 为 matmul/scaled-mm/FlashInfer BMM 紧邻 TP collective；替换为 symmetric-memory fused matmul+reduce-scatter 或 all-gather+matmul。

`fuse-overlap-catalog.md:240-291` 补充的相关上游先例/overlap 家族：attention 输出量化（`fuse_attn_quant`、`merge_attn_states`）、QK RMSNorm+RoPE（`fused_qk_norm_rope`）、reshape+KV cache write、RoPE+KV cache、MLA RoPE+unified KV-cache update、grouped top-k router、top-k softmax/sigmoid router、DSV3 router GEMM、DSV4 norm+router GEMM、DSV4 MHC、GPT-OSS router GEMM、DSV3 fused QKV-A、DSV3.2 indexer projections、ROCm AITER sparse-MLA paged MQA logits、ROCm DSV4 sparse MLA Triton、DSV4 dequant gather K cache、TokenSpeed MLA、MiniMax allreduce_rms、CUTLASS scaled MM epilogue、fused MoE、fused MoE LoRA、ViT bilinear pos-embed；以及 AsyncTP GEMM+collective、Sequence Parallelism staging、shared-expert aux_stream、DCP async all-to-all 四个 overlap 家族。PR-backed/in-flight 行包括 `#35968`、`#37110`、`#38445`、`#38621`、`#37646`、`#36413`、`#39301`、`#41455`、`#41263`、`#41428`、`#41255`、`#41441`、`#41446`、`#39748`、`#41433/#41434/#41429/#40561`（GPU/CPU sync removal）与 `#36823`（vLLM IR `fused_add_rms_norm` overload 可见性）。

## Trace 分诊规则与 pass guard

`vllm-torch-compile-fusions.md:56-71` 给出四条分诊规则：

1. trace 出现拆分的 norm/add/quant：先对比 `RMSNormQuantFusionPass`、AITER 变体与 `AllReduceFusionPass`。
2. trace 出现 attention 输出后接 quant kernel：对比 `AttnQuantFusionPass` 或 `MLAAttnQuantFusionPass`，不要只看手写 attention kernel。
3. trace 出现 Q/K norm 后接 RoPE 或 cache update：分别对比 `QKNormRoPEFusionPass`、`RopeKVCacheFusionPass` 与 MLA 专用 `MLARoPEKVCacheCatFusionPass`（三个独立 pass，不要混为一个）。
4. TP decode trace 出现可见 collective：检查 `enable_sp` 与 `fuse_gemm_comms` 是否会把同一区域变成 sequence-parallel 或 AsyncTP overlap。

**缺失融合可能是有意的**：doc 明确当 graph range、backend support check、dtype、token count，或 AITER/FlashInfer 可用性不满足 pass-specific guard 时，相关融合不会出现；不要仅凭 trace 缺 pass 判断功能缺失或 bug。

**相关开关与 caveat**（`fuse-overlap-catalog.md:322-336`）：

- `PassConfig.fuse_allreduce_rms`（ROCm 上 AITER 变体与 add-RMSNorm-pad 顺序会改变可见 kernel 拆分）、`PassConfig.fuse_norm_quant`、`PassConfig.fuse_act_quant`、`PassConfig.fuse_attn_quant`（需合适 backend/graph 可见性，拆分仍可能预期）、`PassConfig.fuse_mla_dual_rms_norm`（ROCm AITER）、`PassConfig.enable_qk_norm_rope_fusion`、`PassConfig.fuse_rope_kvcache`（受 token count 限范围）、`PassConfig.fuse_rope_kvcache_cat_mla`、`PassConfig.fuse_minimax_qk_norm`、`PassConfig.fuse_act_padding`（需 AITER）、`PassConfig.enable_sp`（把 all-reduce 重写为 sequence-parallel staging，常是 overlap 的前置条件）、`PassConfig.fuse_gemm_comms`（有效时自动启用 `enable_sp`）。
- `PR #36823`：vLLM IR lowering 使 `fused_add_rms_norm` 变体对后续 compile fusion 可见；若 norm/quant 融合缺失，需考虑是否 IR 可见性问题（`fuse-overlap-catalog.md:291`）。

## 证据边界与限制

- 来源是 vLLM 上游参考文档（`f3d536059` @ 2026-05-15 刷新与 `fuse-overlap-catalog`），**不是**知识仓固定 snapshot，也未在 MACA 上验证；无运行、trace 或性能实验。
- pass 名称、源码路径、PR 状态与 guard 条件随上游 vLLM 版本漂移；引用前需按目标 checkout 复核，尤其不要断言 `2b99eff7`/SGLang v0522/MetaX fork 当前存在同样的 pass。
- 现有公开卡 [torch.compile](torch-compile.md) 保持不变，本卡单向链接主卡；两卡分处不同证据域（主卡为 PyTorch v2.10.0 通用机制，本卡为上游 vLLM 参考文档摘要）。本文不声明 C500/C550/C600-U 平台支持（claim `platforms: unknown`），不复制原文档大表全文。

## 相关卡

- [torch.compile](torch-compile.md)
- [PyTorch 自定义算子与 register_fake](custom-op-fake.md)
- [CUDA Graph](cuda-graph.md)
- [Kernel Fusion](../kernel-gpu/kernel-fusion.md)
- [PyTorch 自定义算子接入契约](../../guides/torch-custom-op-contract.md)
