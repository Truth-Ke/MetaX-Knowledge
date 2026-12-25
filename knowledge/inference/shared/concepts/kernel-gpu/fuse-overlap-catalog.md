---
type: Concept
title: 上游融合与重叠家族速查（SGLang/vLLM/FlashInfer/TensorRT-LLM）：已有路径判定表与 trace 解释开关
description: 把 vllm_opt_skill 的 fuse-overlap-catalog / overlap-catalog 整理为跨框架判定表：先匹配已有融合/重叠家族与 PR-backed 行，命中则不得称 novel；覆盖 SGLang 主线融合/重叠/VLM/Diffusion、FlashInfer 主线与 PR、TensorRT-LLM AutoDeploy 多流、vLLM-origin 融合与重叠、PR-backed 行、影响 trace 解释的 toggles/caveats 与刷新命令；快照时间 2026-05-15（fuse）/2026-04-22（overlap），不是 MetaX 实测。
tags:
- task.optimization
- task.lookup
- topic.operators
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: fuse-catalog
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L1-L381
- key: overlap-catalog
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/overlap-catalog.md#L1-L180
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- fuse-overlap-catalog
- 融合重叠目录
- fuse overlap lookup
- novel fuse checklist
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: novelty-gate-workflow
  kind: doc
  section: 判定流程：已有家族 / PR-backed / 才算新
  scope:
    platforms:
    - any
  evidence:
  - fuse-catalog
  - overlap-catalog
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L14-L37; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/overlap-catalog.md#L11-L22; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/overlap-catalog.md#L24-L27; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/overlap-catalog.md#L29-L39
  note: 源目录规定使用流程（fuse-overlap-catalog.md:14-27）：先从三张 triage 表出发，把 trace 热点按 Trace keywords 与 Primary code 匹配到下面的行；命中已有主线行时，应报告为“已有优化路径缺失/禁用/回退/当前后端不支持”或“已知家族需复用到当前模型形状”；还要检查 mainline 对比段与 PR-backed/in-flight 段，命中则不得称 novel；只有主线与 PR-backed 都不匹配时才叫 new。vLLM-origin 段落是 comparative reference，不一定存在于当前 SGLang 树，但也要先当作上游或类比家族检查。overlap-catalog.md:11-22 的 5 步流程相同（主线→已有 overlap 家族缺失/禁用/回退/不支持；PR-backed→上游模式；只有两文件都不匹配才叫 new）；:24-27 另行说明 vLLM-origin 段落是 comparative reference。两个目录的快照刷新注记分别是 fuse 2026-05-15 与 overlap 2026-04-22，PR 状态会变，把 in-flight 当 shipped 前必须复核（fuse:31-37；overlap:29-39）。
- id: framework-fused-and-overlap-families
  kind: doc
  section: 融合与重叠家族速查（按框架分组）
  scope:
    platforms:
    - any
  evidence:
  - fuse-catalog
  - overlap-catalog
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L39-L291; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/overlap-catalog.md#L41-L125
  note: 目录按框架/来源分组，完整行见源文件（不要在卡内复制大表）：(A) SGLang 主线融合（fuse:39-80）：fused_add_rmsnorm 系列、FlashInfer allreduce_fusion 与其他后端 allreduce fusion、SwiGLU/GeGLU activation-and-mul、Grok dual residual RMSNorm、in-place QK RMSNorm、TorchInductor combo_kernels、MiniMax TP 融合 QK RMSNorm、QK RMSNorm+RoPE、QK RoPE reshape+KV cache write、RoPE+KV store、decode metadata setup、NSA metadata copy、DeepSeek MLA 投影+norm+RoPE、QK RoPE concat+MLA cache、Qwen3 decode 融合 QK norm+3D mRoPE+cache、FP8 quant+paged KV write、MLA KV cache write+FP8 quant、FusedMoeRouter/grouped-topk/gate、shared-expert append、MoE dispatch/permute/combine、MoE sum+allreduce、MoE activation+quant、DeepSeek comm-prep RMSNorm+quant/flatten-quant、NSA top-k transform、NSA quantize+indexed K-cache store、sampling temperature+softmax、logit softcap、GDN/KDA/Mamba/linear-attn 融合、staging gather/scatter；SGLang 重叠（fuse:82-95 / overlap:41-53）：SBO、Q/K norm alt_stream、DeepSeek shared/routed、Llama4/Exaone/Grok 双流、NSA 双流、MoriEP comm stream、heterogeneous TP staging scatter、通用
    alt_stream 家族；VLM（fuse:97-103 / overlap:62-67）：vision QK norm aux_stream、ViT graph 关闭 aux_stream、fused multimodal RoPE；Diffusion（fuse:105-126 / overlap:68-72）：residual+norm+scale+shift、norm+scale+shift、Triton scale/shift/gate-select、add-RMSNorm one-pass、diffusion QK norm+RoPE、Z-Image norm*tanh+shift、Nunchaku fused GELU MLP、Ulysses/USP all-to-all、Turbo-layer async A2A、TorchInductor compute/comm reorder、dual-stream diffusion。(B) FlashInfer 主线（fuse:158-174 / overlap:80-90）：activation/gate epilogues、norm/residual/quant epilogues、allreduce+post-op 融合、RoPE+FP8 quant/cache update、fused DeepSeek grouped-topk、fused MoE expert execution、two-stage MoE、FP4/groupwise GEMM 选择、routing_replay_out；重叠：PDL launch-overlap、MoE aux-stream async-memset、green-context SM partition。(C) TensorRT-LLM-origin（fuse:190-216 / overlap:98-108）：Activation/gate 与 RMSNorm epilogues、residual+RMSNorm、Triton fused add+RMSNorm+FP8 quant、RoPE cos/sin cache、cached paged attention、MLA prefill/decode（吸收 W_kn/W_v）、FlashInfer fused
    MoE、cached SSM/Mamba；重叠：multi-stream MLA attention、multi-stream MoE shared-vs-routed、multi-stream FP8 GEMM fork。(D) vLLM-origin（fuse:226-261 / overlap:110-117）：fused add+RMSNorm、AllReduce+RMSNorm(+quant)、RMSNorm(+residual)+quant、SiLU+Mul+quant、MetaX mcoplib INT8 融合家族（另见 mcoplib-fused-op-dispatch 卡）、add+RMSNorm+pad、attention+output quant、QK RMSNorm+RoPE、reshape+KV cache write、RoPE+KV cache update、MLA RoPE+unified KV cache update、grouped top-k/top-k softmax/sigmoid router、DSV3 router GEMM、DSV4 norm+router GEMM、DSV4 MHC fused、GPT-OSS router GEMM、DSV3 QKV-A projection、DSV3.2 indexer projections、TokenSpeed MLA backend、MiniMax allreduce_rms、scaled MM epilogue、fused MoE expert execution、fused MoE LoRA、ViT bilinear pos-embed；重叠：AsyncTP GEMM+collective、Sequence Parallelism staging、shared-expert aux-stream、DCP async all-to-all。部分行绑定特定硬件后端/实验后端（本卡不展开硬件名），使用前回源文件对应行并复核 PR 状态。
- id: pr-backed-and-toggles
  kind: doc
  section: PR-backed 行、关键开关与 trace 解释
  scope:
    platforms:
    - any
  evidence:
  - fuse-catalog
  - overlap-catalog
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L128-L157; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L218-L225; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L272-L291; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L293-L336; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/overlap-catalog.md#L126-L146
  note: '代表性 PR-backed 行（细节见源行）：SGLang #21877 fused grouped down-GEMM+combine（会主动禁用 SBO）、#21889 BF16→FP4 quant+paged KV write 与 FP4 dequant→FP8+page-table remap、#21491 TRTLLM FP8 MoE fused shared experts、#22005 add+RMSNorm+per-token FP8 quant、#20667 Qwen3.5 QK norm+RoPE+KV cache、#22392 FP8 GEMM 替换、#18612 FP4 MoE fused SiLU+Mul+quant、#22918 per-token FP4 MoE、#22851 NSA top-k backend、#24125 GLM5 NSA decode CatArrayBatchedCopy 移除、#24007 MoE LoRA virtual experts、#24150 torch.compile local decode；PR overlap：#23965 PDL、#21878 torch.compile TTFT/TPOT、#24168 batched GPU→CPU sync。FlashInfer PR #2720 PDL runtime API 迁移；TensorRT-LLM PR #12525/#12544/#12738/#12557。vLLM PR #35968 DSV3.2 双流 indexer、#37110 attention+per-group FP8 quant、#38445 MiniMax-M2 FP32 gate、#38621 fused QK norm+RoPE+cache+quant、#37646 fused allreduce+RMSNorm、#36413 RMSNorm+FP4 quant、#39301 router GEMM+PDL、#41455 paged prefill/split-K decode、#41263/#41428/#41255/#41441 系列 DSV4 融合、indexer-Q quant 与 AR+mhc_post、#41446 GatedDeltaNet
    FLA、#39748 dual-stream GDN input projection、#41433/#41434/#41429/#40561 GPU/CPU sync removal、#36823 vLLM IR fused_add_rms_norm overload。关键开关对 trace 解释的影响（fuse:293-336 / overlap:126-146）：SGLang enable_flashinfer_allreduce_fusion、enable_deterministic_inference（可能故意关闭/改变快融合，split kernel 可预期）、enable_single_batch_overlap、enable_fused_moe_sum_all_reduce、SGLANG_NSA_FUSE_TOPK、SGLANG_DISAGG_STAGING_BUFFER、SGLANG_STAGING_USE_TORCH、SGLANG_VIT_ENABLE_CUDA_GRAPH（开启可故意禁用 vision aux_stream）、SGLANG_ENABLE_FUSED_QKNORM_ROPE、enable_torch_compile（编译器融合/重排会隐藏手写 kernel 名，缺 custom kernel 不等于没融合）、enable_fused_grouped_gemm_combine（会禁用 SBO）；FlashInfer enable_pdl/launch_with_pdl（改变 launch 分组与同流重叠）、trigger_completion_at_end（False 才允许 allreduce 后下游 PDL 重叠，True 去掉该窗口）、use_cuda_graph（预分配 buffer 与 aux-stream async-memset 重叠）、split_device_green_ctx*（SM 分区而非全设备流）；TensorRT-LLM rmsnorm_backend、insert_cached_attention.backend、insert_cached_mla_attention.backend、TRTLLM_GEN_FUSED_MOE_USE_FLASHINFER、multi_stream_moe、multi_stream_mla_attn、multi_stream_gemm、mlir_elementwise_fusion（可吸收
    merge add）、TRTLLM_ENABLE_PDL；vLLM PassConfig.fuse_allreduce_rms、fuse_norm_quant、fuse_act_quant、fuse_attn_quant、fuse_mla_dual_rms_norm、enable_qk_norm_rope_fusion、fuse_rope_kvcache、fuse_rope_kvcache_cat_mla、fuse_minimax_qk_norm、fuse_act_padding、enable_sp（常是 overlap 前置）、fuse_gemm_comms（valid 时自动 enable_sp）、AttentionBackendEnum.TOKENSPEED_MLA 及稀疏 MLA 后端选择开关。'
- id: refresh-and-evidence-boundary
  kind: doc
  section: 刷新方法、证据边界与未决
  scope:
    platforms:
    - any
  evidence:
  - fuse-catalog
  - overlap-catalog
  - evidence-manifest
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L338-L381; vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/overlap-catalog.md#L148-L180; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 刷新方法：源页提供仅给维护者重扫本地源树的命令，使用可选 sibling checkouts 环境变量 FLASHINFER_REPO/TRTLLM_REPO/VLLM_REPO 与 rg/git log 关键词（fuse:338-365；overlap:148-168）；另含 MetaX SDK fused-op 清单命令（fuse:366-370：对 mcoplib/op.cpython-*.so 做 nm -D --defined-only + c++filt/grep，再 rg mcoplib 算子名与 $VLLM_METAX_SRC），并声明 triage 脚本运行时不调用这些命令。证据边界：两文件是 2026-05-15 / 2026-04-22 的跨框架快照，不是固定源码 pin，PR 状态、文件路径与开关名可能变化；表中有部分行针对其他硬件/实验后端，不能当作当前 MetaX/MACA 已支持；本卡仅做查表与判定流程，不代表任何一条在 MetaX 上实测或已合入。本卡来源为本地源仓 Markdown，未运行命令、未联网复核 PR。
---
# 上游融合与重叠家族速查（SGLang/vLLM/FlashInfer/TensorRT-LLM）：已有路径判定表与 trace 解释开关

**直接结论：看到一个融合/重叠热点时，先按 trace keyword 与 primary code 匹配本卡对应的主线与 PR-backed 目录行；命中任一已有/上游家族就报告为“已有路径缺失/禁用/回退/不支持”或“可复用家族”，只有两个目录都不匹配才称 new。**

本卡整理本地源仓 `vllm_opt_skill` 的两个参考目录：`fuse-overlap-catalog.md`（刷新注记 2026-05-15，381 行）与 `overlap-catalog.md`（刷新注记 2026-04-22，180 行）。它们不是 MetaX 实测/源码 pin，而是调优前判断“某个融合或重叠是否早已是上游家族”的查表与判定规则。

## 判定流程：已有家族 / PR-backed / 才算新

- 先从 triage 表出发，把 trace 热点按 **Trace keywords** 与 **Primary code** 两列匹配到目录行。
- **命中主线行** → 报告为“已有优化路径缺失、被禁用、回归、或当前后端不支持”，或“这是已知家族，应该把该模式复用到当前模型形状”；不要叫 novel。
- **命中 PR-backed / in-flight 行** → 报告为上游/in-flight 模式，同样不得叫 novel；把 in-flight 当 shipped 前要复核 PR 状态。
- **vLLM-origin 段落**是 comparative reference，不一定在当前 SGLang 树中，但要先当作上游/类比家族检查。
- 只有主线与 PR-backed 都不匹配时，才称为 **new**。`overlap-catalog.md` 采用完全对称的 5 步流程（先查两个文件，只有都不匹配才叫 new）。
- 两个目录都声明“kernel-scoped”：只收录可见的 kernel 家族、collective+kernel 或 profiler 可见的流重叠；host-only 调度、事件循环、executor、offload 与 load-path 不在目录范围。

## 融合与重叠家族速查（按框架分组）

源目录按框架/来源分节；完整行（含 Trace keywords、Primary code、Existing path、结论）请回源文件对应行，本卡只列家族轮廓：

**SGLang 主线融合**（`fuse-overlap-catalog.md:39-80`）：

- norm/激活 epilogue：fused residual add+RMSNorm（含 Gemma 变体）、FlashInfer allreduce_fusion 与其他后端 allreduce fusion、SwiGLU/GeGLU activation-and-mul、Grok fused dual residual RMSNorm、in-place QK RMSNorm、TorchInductor combo_kernels、MiniMax TP fused QK RMSNorm。
- attention/KV prep：fused QK RMSNorm+RoPE、fused QK RoPE reshape+KV cache write、fused RoPE+KV store、fused decode metadata setup、NSA fused metadata copy、DeepSeek MLA fused proj+norm+RoPE、Fused QK RoPE concat+MLA cache write、Qwen3 decode QK norm+3D mRoPE+cache、TRTLLM FP8 KV kernel、MLA KV cache write+FP8 quant。
- MoE/router：FusedMoeRouter、fused grouped-topk/gate、shared-expert append、MoE dispatch/permute/combine、MoE sum+allreduce、MoE activation+quant、DeepSeek comm-prep fused RMSNorm+quant/flatten-quant、NSA top-k transform、NSA quantize+indexed K-cache store。
- 杂项：fused sampling temperature+softmax、fused logit softcap、linear-attention（GDN/KDA/Mamba）packed projection/gating/chunk KKT/state update 融合、Mamba state gather/scatter、staging-buffer fused gather/scatter。

**SGLang 重叠**（`fuse-overlap-catalog.md:82-95`、`overlap-catalog.md:41-53`）：Single-batch overlap（SBO，combine/down-gemm/shared-expert/显式 SM partitioning 与 events）、Q/K norm 不同流（`alt_stream`）、DeepSeek shared-vs-routed、Llama4/ExaoneMoE/Grok 双分支、NSA dual-stream、MoriEP 专用 comm stream、heterogeneous-TP staging `scatter_stream`、通用 `alt_stream` 模型家族。

**VLM 与 Diffusion**（`fuse-overlap-catalog.md:97-126`、`overlap-catalog.md:62-72`）：vision QK norm aux_stream、ViT CUDA graph 故意禁用 vision aux_stream、fused multimodal RoPE；diffusion 的 residual+norm+scale+shift、norm+scale+shift、Triton scale/shift/gate-select、fused add-RMSNorm/one-pass RMSNorm、fused diffusion QK norm+RoPE、Z-Image norm*tanh+shift 与下一层 norm-scale、Nunchaku fused GELU MLP；overlap 的 Ulysses/USP all-to-all、Turbo-layer async all-to-all pipeline、TorchInductor compute/comm reorder、dual-stream diffusion。

**FlashInfer 主线**（`fuse-overlap-catalog.md:158-174`、`overlap-catalog.md:80-90`）：activation/gate epilogues、norm/residual/quant epilogues、allreduce+post-op 融合、RoPE+FP8 quant/cache update、fused DeepSeek grouped-topk routing、fused MoE expert execution、two-stage MoE、FP4/groupwise GEMM heuristics、routing_replay_out；overlap：PDL launch-overlap、MoE aux-stream async-memset、green-context SM partition。

**TensorRT-LLM-origin**（`fuse-overlap-catalog.md:190-216`、`overlap-catalog.md:98-108`）：FlashInfer activation/gate 与 RMSNorm epilogues、residual+RMSNorm、Triton fused residual add+RMSNorm+FP8 quant、RoPE shared cos/sin cache、cached paged attention、MLA prefill/decode（吸收 W_kn/W_v）、FlashInfer fused MoE、cached SSM/Mamba update；overlap：multi-stream MLA attention、multi-stream MoE shared-vs-routed、multi-stream FP8 GEMM fork。

**vLLM-origin**（`fuse-overlap-catalog.md:226-261`、`overlap-catalog.md:110-117`）：fused add+RMSNorm、AllReduce+RMSNorm(+residual/quant)、RMSNorm(+residual)+quant、SiLU+Mul+quant、MetaX mcoplib INT8 融合家族（详见 [mcoplib-fused-op-dispatch](../../../vllm/guides/mcoplib-fused-op-dispatch.md)）、add+RMSNorm+pad、attention+output quant、QK RMSNorm+RoPE、reshape+KV cache write、RoPE+KV cache update、MLA RoPE+unified KV cache update、grouped top-k/biased grouped top-k router、top-k softmax/sigmoid router、DSV3 router GEMM、DSV4 norm+router GEMM、DSV4 MHC fused kernels、GPT-OSS router GEMM、DSV3 min-latency QKV-A projection、DSV3.2 fused indexer projections、TokenSpeed MLA backend、MiniMax allreduce_rms、scaled MM epilogue、fused MoE expert execution、fused MoE LoRA、ViT bilinear pos-embed interpolation；overlap：AsyncTP GEMM+collective、Sequence Parallelism staging、shared-expert aux-stream、DCP async all-to-all。

> 说明：源表里有若干行绑定特定硬件后端或实验性后端，本卡不展开这些硬件名；需要时回源文件对应行，并记住它们不代表 MetaX/MACA 当前支持。

## PR-backed 行、关键开关与 trace 解释

**代表性 PR-backed / in-flight 行**（完整见 `fuse-overlap-catalog.md:128-157,218-225,272-291` 与 `overlap-catalog.md:74-79,92-97,119-125`）：

- SGLang：`#21877` fused grouped down-GEMM+combine（启用时主动禁用 SBO）、`#21889` BF16→FP4 quant+paged KV write 与 FP4 paged dequant→FP8+page-table remap、`#21491` FlashInfer TRTLLM FP8 MoE fused shared experts、`#22005` fused add+RMSNorm+per-token FP8 quant、`#20667` Qwen3.5 QK norm+RoPE+KV cache、`#22392` FP8 GEMM 替换并移除 per-launch memset 气泡、`#18612` FP4 MoE fused SiLU+Mul+quant、`#22918` per-token FP4 MoE、`#22851` NSA top-k backend、`#24125` GLM5 NSA decode CatArrayBatchedCopy 移除、`#24007` MoE LoRA virtual experts、`#24150` torch.compile local decode；PR overlap：`#21877`、`#23965` PDL、`#21878` TTFT/TPOT torch.compile、`#24168` batched GPU→CPU sync。
- FlashInfer：`#2720` PDL runtime-API 迁移。
- TensorRT-LLM：`#12525`、`#12544`、`#12738`/`#12557`。
- vLLM：`#35968` DSV3.2 multi-stream indexer、`#37110` attention+per-group FP8 quant、`#38445` MiniMax-M2 FP32 gate、`#38621` fused QK norm+RoPE+cache+quant、`#37646` fused allreduce+RMSNorm、`#36413` RMSNorm+FP4 quant、`#39301` router GEMM+PDL、`#41455` paged prefill/split-K decode、`#41263`/`#41428`/`#41255`/`#41441` 系列 DSV4 融合、indexer-Q quant 与 AR+mhc_post、`#41446` GatedDeltaNet FLA prefill、两层 GDN input projection 双流 `#39748`、`#41433`/`#41434`/`#41429`/`#40561` GPU/CPU sync removal、`#36823` vLLM IR fused_add_rms_norm overload。

**改变 trace 解释的关键开关/警告**（`fuse-overlap-catalog.md:293-336`、`overlap-catalog.md:126-146`）：

| 框架 | 关键开关（示例） | 对 trace 解释的影响 |
|---|---|---|
| SGLang | `enable_flashinfer_allreduce_fusion`、`enable_deterministic_inference`、`enable_single_batch_overlap`、`enable_fused_moe_sum_all_reduce`、`SGLANG_NSA_FUSE_TOPK`、`SGLANG_DISAGG_STAGING_BUFFER`、`SGLANG_STAGING_USE_TORCH`、`SGLANG_VIT_ENABLE_CUDA_GRAPH`、`SGLANG_ENABLE_FUSED_QKNORM_ROPE`、`enable_torch_compile`、`enable_fused_grouped_gemm_combine` | 确定性模式可能故意禁用/改变快融合；ViT graph 会故意禁用 vision aux_stream；`enable_torch_compile` 生成的融合会隐藏手写 kernel 名（缺 custom kernel 不等于没融合）；`enable_fused_grouped_gemm_combine` 会禁用 SBO |
| FlashInfer | `enable_pdl` / `launch_with_pdl`、`trigger_completion_at_end`、`use_cuda_graph`、`split_device_green_ctx*` | PDL 改变 launch 分组与同流重叠；`trigger_completion_at_end=False` 才允许 allreduce 后下游 PDL 重叠，`True` 去掉该窗口；`use_cuda_graph` 启用预分配 buffer 与 aux-stream async-memset 重叠；green-context 把 SM 分区成独立 stream 而非全设备双流 |
| TensorRT-LLM AutoDeploy | `rmsnorm_backend`、`insert_cached_attention.backend`、`insert_cached_mla_attention.backend`、`TRTLLM_GEN_FUSED_MOE_USE_FLASHINFER`、`multi_stream_moe`、`multi_stream_mla_attn`、`multi_stream_gemm`、`mlir_elementwise_fusion`、`TRTLLM_ENABLE_PDL` | backend 选择决定 norm/attention/MoE 是否走融合路径；multi_stream_* 控制三类重叠家族；`mlir_elementwise_fusion` 会把 merge add 吸收进大 kernel，trace 中缺少显式 merge 可能是有意的 |
| vLLM | `PassConfig.fuse_allreduce_rms`、`fuse_norm_quant`、`fuse_act_quant`、`fuse_attn_quant`、`fuse_mla_dual_rms_norm`、`enable_qk_norm_rope_fusion`、`fuse_rope_kvcache`、`fuse_rope_kvcache_cat_mla`、`fuse_minimax_qk_norm`、`fuse_act_padding`、`enable_sp`、`fuse_gemm_comms`、`AttentionBackendEnum.TOKENSPEED_MLA` 等 | 每个 PassConfig 决定对应 compile-time 融合；`enable_sp` 常是 overlap 的前置，`fuse_gemm_comms` 在 valid 时自动 enable_sp；backend 选择会改变注意力/MoE 路径 |

## 刷新方法、证据边界与未决

- **刷新命令**：源页提供仅给维护者使用的重扫命令（使用 `FLASHINFER_REPO`/`TRTLLM_REPO`/`VLLM_REPO` 环境变量指向可选 sibling 树，配合 `rg` 与 `git log` 关键词；另有 MetaX SDK fused-op 检查：`nm -D --defined-only` 过滤 `mcoplib/op.cpython-*.so` 导出符号、`rg` 搜索 mcoplib 与 `$VLLM_METAX_SRC`）。triage 脚本运行时不会调用这些命令；本卡未执行它们，也未联网复核 PR。
- **快照日期**：fuse 2026-05-15、overlap 2026-04-22；PR 状态、文件路径和开关名都可能变化，引用 in-flight 行前必须复核。
- **证据边界**：两个目录是文档，不是固定源码 pin；部分行涉及特定硬件或实验后端，不能当作 MetaX/MACA 已支持；本卡只是查表与结论模板，不证明任何行已在 MetaX 运行或产生收益。
- 仅保存相对路径、SHA-256 与行段。

## 相关卡

- [kernel-fusion](kernel-fusion.md)、[kernel-dispatch](kernel-dispatch.md)
- [communication-overlap](../communication/communication-overlap.md)、[microbatch-overlap](../scheduling/microbatch-overlap.md)
- [torch-compile](../graph-compile/torch-compile.md)、[attention-backend-dispatch](../attention/attention-backend-dispatch.md)
- [mcoplib-fused-op-dispatch](../../../vllm/guides/mcoplib-fused-op-dispatch.md)
