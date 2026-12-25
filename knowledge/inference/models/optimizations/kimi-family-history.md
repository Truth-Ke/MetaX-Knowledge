---
type: Optimization
title: Kimi 系模型上游优化历史（K2 / K2.5 / Linear / VL / MXFP4 / W4AFP8）
description: 汇总源仓 sglang/vllm/vllm_metax 中 Kimi K2、K2.5、Kimi-Linear 与 Kimi-VL 的 PR 审计记录：moe_fused_gate 从 CUDA kernel 到 JIT 的演进、dual stream/PCG/EPLB/Eagle3-MLA 路径、W4A16/W4AFP8/NVFP4 权重加载、Kimi-VL 多模态 PP/DP 与 vLLM-MetaX grouped-topk 形状特化；含失败与反例。
tags:
- task.lookup
- task.optimization
- topic.model_architecture
- topic.performance
- topic.operators
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: local-manifest
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: manifest.tsv（167 个文件）
  role: evidence
- key: kimi-sg-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L50-L54
  role: reference
- key: kimi-sg-fused-gate-1
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L755-L796
  role: reference
- key: kimi-sg-fused-gate-apply
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L797-L823
  role: reference
- key: kimi-sg-dual-stream
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L948-L972
  role: reference
- key: kimi-sg-dual-cleanup
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L1013-L1035
  role: reference
- key: kimi-sg-pcg
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L921-L947
  role: reference
- key: kimi-sg-routing
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L1132-L1171
  role: reference
- key: kimi-sg-linear
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L665-L700
  role: reference
- key: kimi-sg-k25
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L1297-L1335
  role: reference
- key: kimi-sg-k25-issues
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L1488-L1563
  role: reference
- key: kimi-sg-k25-pp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L1681-L1707
  role: reference
- key: kimi-sg-k25-pcg
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L1942-L1963
  role: reference
- key: kimi-sg-eagle3
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L1861-L1887
  role: reference
- key: kimi-sg-jit-gate
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L1819-L1860
  role: reference
- key: kimi-sg-kda
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L2001-L2027
  role: reference
- key: kimi-sg-k25-ci-removed
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L2122-L2148
  role: reference
- key: kimi-sg-glm5-gate
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L2273-L2313
  role: reference
- key: kimi-sg-w4afp8
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L2409-L2450
  role: reference
- key: kimi-sg-eagle3-mla
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L2824-L2865
  role: reference
- key: kimi-sg-eagle3-dp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L2866-L2894
  role: reference
- key: kimi-vl-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/kimi/README.zh.md#L32-L34
  role: reference
- key: kimi-vl-k25
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/kimi/README.zh.md#L484-L523
  role: reference
- key: kimi-vl-loading
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/kimi/README.zh.md#L549-L636
  role: reference
- key: kimi-vl-eagle3
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/kimi/README.zh.md#L792-L818
  role: reference
- key: kimi-vl-quant-dtype
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/kimi/README.zh.md#L1118-L1150
  role: reference
- key: kimi-vl-mm-op
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/kimi/README.zh.md#L373-L414
  role: reference
- key: kimi-vl-mm-moonvit
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/kimi/README.zh.md#L452-L483
  role: reference
- key: kimi-mx-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/kimi/README.zh.md#L17-L24
  role: reference
- key: kimi-mx-gate
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/kimi/README.zh.md#L28-L45
  role: reference
- key: kimi-mx-v17
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/kimi/README.zh.md#L46-L74
  role: reference
- key: kimi-sg-pcg-fix
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L1105-L1130
  role: reference
- key: kimi-sg-k25-pp-range
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L1888-L1913
  role: reference
- key: kimi-sg-k25-eplb
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L2028-L2050
  role: reference
- key: kimi-sg-k25-dp-spec
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L2052-L2077
  role: reference
- key: kimi-sg-linear-overlap
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L701-L726
  role: reference
- key: kimi-sg-linear-radix
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L1221-L1246
  role: reference
- key: kimi-sg-linear-pcg
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L1600-L1625
  role: reference
- key: kimi-sg-k25-epd
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L2237-L2271
  role: reference
- key: kimi-sg-k25-vit-cache
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L2451-L2484
  role: reference
- key: kimi-sg-vl-epd
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L2486-L2524
  role: reference
- key: kimi-sg-k25-grid-rename
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/kimi/README.zh.md#L2770-L2795
  role: reference
- key: kimi-vl-vit-quant
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/kimi/README.zh.md#L664-L698
  role: reference
aliases:
- kimi-family-history
- Kimi 模型优化历史
- Kimi K2 K2.5 PR history
- Kimi Linear VL history
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: kimi-coverage
  kind: doc
  section: 覆盖范围与文档规模
  scope:
    platforms: any
  evidence:
  - local-manifest
  - kimi-sg-overview
  - kimi-vl-overview
  - kimi-mx-overview
  locator: sglang/kimi/README.zh.md#L50-L54; vllm/kimi/README.zh.md#L32-L34; vllm_metax/kimi/README.zh.md#L17-L24
  note: 'Kimi 系在源仓覆盖 sglang/kimi 90 卡（41 git 追溯 + 49 显式补充）、vllm/kimi 34 卡（29+5）、vllm_metax/kimi 3 张 PR 卡（#239/#216/#211；覆盖表还列出 #209 v0.15.0，但无对应逐 PR 卡）。sglang/vllm 文档行文为 2026-05-19 复核；vllm_metax 文档生成于 2026-05-31，基线本地 v0.17.0 邻近历史且文件覆盖只列 vllm_metax/models/kimi_k25.py 与 grouped_topk_router.py 等。'
- id: kimi-fused-gate-evolution
  kind: doc
  section: K2/K2.5 MoE fused gate：从专用 kernel 到 JIT
  scope:
    platforms: any
  evidence:
  - kimi-sg-fused-gate-1
  - kimi-sg-fused-gate-apply
  - kimi-sg-routing
  - kimi-sg-jit-gate
  - kimi-sg-glm5-gate
  locator: sglang/kimi/README.zh.md#L755-L823,L1132-L1171,L1819-L1860,L2273-L2313
  note: 'sglang #13287 新增 Kimi K2 专用 fused gate kernel：sgl-kernel/csrc/moe/kimi_k2_moe_fused_gate.cu +354 行、测试 +124 行、benchmark +117 行、moe.py 绑定 +35 行（8 文件 +646/-0）；#13332 把 kimi_k2_thinking 接入该 moe_fused_gate；#15347 后续改用 dsv3 风格的 fused_topk_deepseek 替代 moe_fused_gate（说明专用 gate 路线会被通用路由替换/合并）。#19703 将 kimi_k2_moe_fused_gate 迁移到 JIT（jupyter_kernel csrc .cuh +317 行、jit wrapper +63、测试 +84；PR 状态 open）；#22488 进一步用 JIT 把 kimi2 fused moe gate kernel 扩展到 GLM-5 的 256 experts（topk.py +94/-53，新增 moe_fused_gate_ungrouped.cu +344、测试 +276、wrapper +80；PR 状态 open，跨模型复用）。'
- id: kimi-serving-overlap
  kind: doc
  section: K2/K2.5：dual stream、PCG、并行与 EAGLE3
  scope:
    platforms: any
  evidence:
  - kimi-sg-dual-stream
  - kimi-sg-dual-cleanup
  - kimi-sg-pcg
  - kimi-sg-k25
  - kimi-sg-k25-issues
  - kimi-sg-k25-pp
  - kimi-sg-k25-pcg
  - kimi-sg-eagle3
  - kimi-sg-eagle3-mla
  - kimi-sg-eagle3-dp
  - kimi-sg-k25-ci-removed
  - kimi-vl-k25
  - kimi-vl-eagle3
  - kimi-sg-pcg-fix
  - kimi-sg-k25-pp-range
  - kimi-sg-k25-eplb
  - kimi-sg-k25-dp-spec
  locator: sglang/kimi/README.zh.md#L921-L972,L1013-L1035,L1297-L1335,L1488-L1563,L1681-L1707,L1861-L1963,L2122-L2148,L2824-L2894; vllm/kimi/README.zh.md#L484-L523,L792-L818; sglang/kimi/README.zh.md#L1105-L1130,L1888-L1913,L2028-L2077
  note: 'K2 的 dual stream 起初按 token 阈值启用，#9405 改为使用 CUDA graph 时即启用双流（不再依赖 token 阈值），#14337 随后移除 qwen moe/kimi linear 等模型上的多余 dual stream token 阈值；#13466 支持 Kimi-K2（non-Thinking）piecewise CUDA graph，#15306 修复 kimi k2 thinking PCG 的 warp illegal instruction。K2.5：#17789 首次接入（kimi_k25.py +744、config +171、processor +88；11 文件 +1053/-12；vllm #33131 为 16 文件 +1799/-8，含 vit 678 行、model 581 行、config 129 行、reasoning parser 80 行）；#19689 支持 K2.5 Eagle3；#18064 修 moe gemm config 初始化、#18434 支持 PP、#19959 修 PP layer range 暴露以支持 PD、#20747 修 PCG、#21004 支持 EPLB rebalance、#21391 修 dp attention + spec decoding 启动崩溃、#21898 从 8-GPU 测试移除崩溃的 EAGLE3/MTP 变体只保留 TP8 与 TP8+DP8。#24826 新增 kimi-k2.5-eagle3-mla 草稿模型（458 行，[embed_norm, hidden_norm] 拼接输入、aux hidden states 上 fc 投影、单 decoder layer、dense MLP，并复用 DeepSeek-V2 MLA 布局以缩小 draft KV cache）；#25033 修复 draft 在前向中对 MM_PAD_SHIFT_VALUE+hash 哨兵位置调用 embed_tokens 造成 OOB。'
- id: kimi-linear-vl
  kind: doc
  section: Kimi-Linear、Kimi-VL 与多模态路径
  scope:
    platforms: any
  evidence:
  - kimi-sg-linear
  - kimi-sg-kda
  - kimi-sg-w4afp8
  - kimi-vl-loading
  - kimi-vl-quant-dtype
  - kimi-vl-mm-op
  - kimi-vl-mm-moonvit
  - kimi-sg-linear-overlap
  - kimi-sg-linear-radix
  - kimi-sg-linear-pcg
  - kimi-sg-k25-epd
  - kimi-sg-k25-vit-cache
  - kimi-sg-vl-epd
  - kimi-sg-k25-grid-rename
  - kimi-vl-vit-quant
  locator: sglang/kimi/README.zh.md#L665-L700,L2001-L2027,L2409-L2450; vllm/kimi/README.zh.md#L373-L414,L452-L483,L549-L636,L1118-L1150; sglang/kimi/README.zh.md#L701-L726,L1221-L1246,L1600-L1625,L2237-L2271,L2451-L2524,L2770-L2795; vllm/kimi/README.zh.md#L664-L698
  note: 'Kimi-Linear：sglang #12469 支持 Kimi Linear，#12660 重叠 shared 与 routed expert 计算，#17506 重构为 RadixLinearAttention，#18849 支持 PCG，#20396 在 KDA 路径把 einops rearrange 换成原生 torch.unflatten（kimi_linear.py +4/-3，7 行改动）。量化与加载：sglang #22806（open）为 K2.5 W4AFP8 新增 KimiW4AFp8Config（w4afp8.py +155/-2、deepseek_weight_loader.py +15/-4、fused_moe_triton/layer.py +13/-2，新增 363 行测试，改写 input_scale 命名兼容 w1/w2/w3 与 Kimi checkpoint）；vllm #33346 重构 K2.5 权重加载（+40/-176，修正 vision tower prefix 为 f"{prefix}.linear_1/2"），#33876 修 NVFP4 checkpoint 权重加载（引入 SupportsQuant 等），#34501 给 K2.5 ViT 加 quant_config，#42869 在量化时跳过 vision tower 的 dtype 强制转换（检查 _maybe_ignore_quant_config）。多模态：vllm #30125 将 MMEncoderAttention 抽成 CustomOp 替换 QwenVisionAttention 后端，#31738 让 MoonViT 改用 MMEncoderAttention；sglang #22269/#22490 支持 K2.5/Kimi-VL EPD，#22858 按图像缓存 ViT 并避免 TP 下创建 CUDA context，#23501 修复 image_grid_thw 重命名。'
- id: kimi-metax-history
  kind: doc
  section: vLLM-MetaX grouped-topk 形状特化与版本迁移
  scope:
    platforms: any
  evidence:
  - kimi-mx-overview
  - kimi-mx-gate
  - kimi-mx-v17
  locator: vllm_metax/kimi/README.zh.md#L17-L24,L28-L45,L46-L74
  note: 'vllm_metax/kimi 的来源记录：PR #239（提交 d98bde1/2795849）在 grouped_topk_router.py 的 maca_fused_grouped_topk() 直接写入 Kimi 形状判定 kimi = (topk == 8 and num_expert_group == 1 and topk_group == 1) or (topk == 9 and num_expert_group == 1 and topk_group == 1)；命中且环境变量 mx_envs.VLLM_METAX_USE_SGL_FUSED_MOE_GROUPED_TOPK 打开时优先走 mx_ops.sgl_fused_moe_gate_opt(...)，否则回退 mx_ops.grouped_topk(...)。PR #216（提交 63abeab，v0.17.0）把 KimiK25ForConditionalGeneration 的 self.device 从 torch.cuda.current_device() 改为 current_platform.current_device()，并把 vision tower 构建放进 with self._mark_tower_model(vllm_config, "vision_chunk"):；#211 是 v0.16.0 过渡桥接。文档结论：Kimi 优化的第一优先是确认是否命中 Kimi 专用 fused grouped-topk 分支。'
- id: kimi-failures-boundaries
  kind: doc
  section: 失败模式、反例与证据边界
  scope:
    platforms: any
  evidence:
  - kimi-sg-k25-ci-removed
  - kimi-sg-eagle3-dp
  - kimi-sg-routing
  - kimi-sg-glm5-gate
  - kimi-vl-quant-dtype
  - kimi-vl-loading
  - kimi-mx-overview
  - kimi-vl-vit-quant
  locator: sglang/kimi/README.zh.md#L1132-L1171,L2122-L2148,L2273-L2313,L2866-L2894; vllm/kimi/README.zh.md#L549-L636,L1118-L1150; vllm_metax/kimi/README.zh.md#L17-L24; vllm/kimi/README.zh.md#L664-L698
  note: '反例与失败路径：EAGLE3/MTP 变体在 K2.5 8-GPU 测试中曾崩溃，PR #21898 直接移除这些变体（保留 TP8/TP8+DP8 基线），说明 K2.5 的投机解码组合存在未经稳定验证的分支；#25033 修复多模态哨兵值导致的 embed OOB；vllm #33876/#34501/#42869 都是 K2.5 量化（NVFP4/W4A16 等）与 ViT dtype/权重加载的不兼容修复；#33346 修正 vision tower prefix；sglang #15347 用 fused_topk_deepseek 取代专用 moe_fused_gate，说明后者的适用范围会随通用路由演进而变化；#22488 扩展 GLM-5 的 JIT gate 仍为 open。以上均为 doc 级 PR 审计记录，不含本地运行时测量；vllm_metax 文档仅覆盖本地 v0.17.0 邻近历史且只记录 K25，不代表最新版本或全部 Kimi 型号在 MetaX 的支持。'
---
## 覆盖范围与文档规模

> **结论**：Kimi 历史主线是 K2/K2.5 的 fused gate、双流/图捕获/并行和 EAGLE3-MLA 草稿模型，以及 Kimi-Linear/VL 的量化与多模态并行；open/closed 状态（#19703/#22488/#22806 open、#21898 merged 等）、CI 移除崩溃变体和 vLLM-MetaX v0.17.0 只做 K25 grouped-topk 特化都需保留，不能把上游实现当作最新版本支持。

| 框架/目录 | PR 卡数 | 构成/备注 |
|---|---:|---|
| sglang/kimi | 90 | 41 git 追溯 + 49 显式补充；覆盖 K2/K2.5/Linear/VL |
| vllm/kimi | 34 | 29 + 5；含 Kimi-VL、Kimi-Linear、K2.5 |
| vllm_metax/kimi | 3 张 PR 卡 | #239 grouped topk、#216 v0.17.0、#211 v0.16.0；覆盖表另列 #209 |

sglang/vllm 文档为 2026-05-19 复核；vllm_metax 文档生成于 2026-05-31，基线是本地 v0.17.0 邻近历史。

## K2/K2.5 MoE fused gate：从专用 kernel 到 JIT

- **专用 kernel 初版**：sglang #13287（`[opt kimi k2 1/n]`）新增 `kimi_k2_moe_fused_gate.cu`（+354 行）、测试 +124 行、benchmark +117 行，`sglang/srt/layers/moe/topk.py` 与 `sgl_kernel/moe.py` 接线（8 文件 +646/-0）。
- **接入 thinking 路由**：#13332 把 `kimi_k2_thinking` 的 `moe_fused_gate` 切到该 kernel；#13374 继续优化 kernel；#13587 删除 `sgl_moe_align_block_size` 中多余的 pad kernel。
- **路线切换**：#15347 改用 DeepSeek-V3 风格的 `fused_topk_deepseek` 取代 `moe_fused_gate`，说明专用 gate 的调用面会被通用路由替代，优化前要先确认当前版本实际调用点。
- **JIT 化与跨模型复用**：#19703（open）把 `kimi_k2_moe_fused_gate` 迁到 JIT（`.cuh` +317、wrapper +63、测试 +84）；#22488（open）用 JIT 把同一 kernel 扩展到 GLM-5 的 256 experts（`topk.py` +94/-53，新增 `moe_fused_gate_ungrouped.cu` +344、测试 +276）。

## K2/K2.5：dual stream、PCG、并行与 EAGLE3

- **dual stream 开关语义**：#9405 把 DeepSeek MoE 的 dual stream 从“按 token 阈值启用”改为“使用 CUDA graph 时启用”；#14337 清理 qwen moe、kimi linear 等模型上不再需要的 dual stream token 阈值。
- **piecewise CUDA graph**：#13466 支持 Kimi-K2（non-Thinking），#15306 修复 kimi k2 thinking PCG 的 warp illegal instruction，#20747 修复 K2.5 PCG。
- **K2.5 模型接入与并行**：sglang #17789（11 文件 +1053/-12：`kimi_k25.py` +744、config +171、processor +88）；vllm #33131（16 文件 +1799/-8：`kimi_k25_vit.py` +678、`kimi_k25.py` +581、config +129、reasoning parser +80，类别被启发式归为文档/测试/CI）。后续 #18064 修 MoE GEMM config 初始化、#18434 支持 PP、#19959 暴露 PP layer range 供 PD 使用、#21004 支持 EPLB rebalance、#21391 修 dp attention + spec decoding 启动崩溃、#21898 从 8-GPU CI 移除崩溃的 EAGLE3/MTP 变体只保留 TP8 与 TP8+DP8。
- **EAGLE3-MLA 草稿模型**：sglang #24826 新增 `kimi_k25_eagle3.py`（458 行），使用拼接 `[embed_norm, hidden_norm]` 的 pre-attention 输入、对多层 aux hidden states 做 fc 投影、单 decoder layer 与 dense MLP，并复用 DeepSeek-V2 MLA 布局以缩小 draft KV cache。#25033 修复 draft forward 对 `input_ids` 中多模态哨兵值（`MM_PAD_SHIFT_VALUE+hash`，远大于 vocab_size）调用 `embed_tokens` 导致的越界。
- **权重/量化加载**：vllm #33346 重构 K2.5 权重加载（+40/-176，vision tower prefix 改为 `f"{prefix}.linear_1"`/`linear_2`）；#33876 修复 NVFP4 checkpoint 权重加载（引入 `SupportsQuant` 等）；#34501 为 K2.5 ViT 添加 `quant_config`；#36361 增加 MLA-based EAGLE3 接口（`SupportsEagle`/`SupportsEagle3`）；#42869 在量化时跳过 vision tower 的 dtype 强制转换（通过 `_maybe_ignore_quant_config(quant_config)` 判断）。

## Kimi-Linear、Kimi-VL 与多模态路径

- **Kimi-Linear**：sglang #12469 接入；#12660 重叠 shared 与 routed expert 计算；#17506 重构为 `RadixLinearAttention`；#18849 支持 piecewise CUDA graph；#20396 在 KDA 路径把 `einops.rearrange` 换成原生 `torch.unflatten`（`kimi_linear.py` +4/-3，7 行）。
- **W4AFP8 配置**：sglang #22806（open）为 Kimi K2.5 新增 `KimiW4AFp8Config`（`w4afp8.py` +155/-2、`deepseek_weight_loader.py` +15/-4、`fused_moe_triton/layer.py` +13/-2；新增 363 行测试），并在权重加载中兼容 w1/w2/w3 与 Kimi checkpoint 的 `input_scale` 命名。
- **Kimi-VL 接入与并行**：vllm #16387 支持 Kimi-VL；#17156 修 float16；#23114 为 `Kimi-VL-A3B-Thinking-2506` 加 PP；#23817 加 ViT DP；#30125 把 `MMEncoderAttention` 抽成 CustomOp，#31738 让 MoonViT 使用它；sglang #5383 接入 Kimi-VL、#22269/#22490 支持 K2.5/Kimi-VL EPD、#22858 按图像缓存 ViT 并避免 TP 下创建上下文、#23501 修正 `grid_thws -> image_grid_thw` 重命名。
- **多模态量化坑**：vllm #42081 修 `mm_projector_forward` 的 dtype 问题；#42869 显示量化模型下把 vision tower 强转成 `model_config.dtype` 会破坏量化权重，因此量化时只迁设备不改 dtype。

## vLLM-MetaX grouped-topk 形状特化与版本迁移

vllm_metax/kimi 仅 3 张 PR 卡记录 v0.17.0 邻近历史：

- **PR #239**（提交 `d98bde1`/`2795849`）：在 `vllm_metax/patch/model_executor/layers/grouped_topk_router.py` 的 `maca_fused_grouped_topk()` 中直接写入 Kimi 形状判定：
  - `kimi = (topk == 8 and num_expert_group == 1 and topk_group == 1) or (topk == 9 and num_expert_group == 1 and topk_group == 1)`。
  - 命中且 `mx_envs.VLLM_METAX_USE_SGL_FUSED_MOE_GROUPED_TOPK` 打开时优先走 `mx_ops.sgl_fused_moe_gate_opt(...)`，否则回退 `mx_ops.grouped_topk(...)`。
  - 文档结论：Kimi 优化第一优先是确认是否命中专用的 fused grouped-topk 路由分支。
- **PR #216**（提交 `63abeab`，v0.17.0）：`KimiK25ForConditionalGeneration` 的 `self.device` 从 `torch.cuda.current_device()` 改为 `current_platform.current_device()`；vision tower 构建放进 `with self._mark_tower_model(vllm_config, "vision_chunk"):`，纳入新版 tower 生命周期管理。
- **PR #211**（0.16.0 unstable）：Kimi K25 的过渡接口桥接；覆盖表还列出 #209（0.15.0），但无对应逐 PR 卡。

## 失败模式、反例与证据边界

- **投机解码分支曾崩溃**：sglang #21898 直接删除 K2.5 8-GPU 测试中的 EAGLE3/MTP 变体、保留 TP8 与 TP8+DP8，说明 K2.5 的投机解码组合存在不稳定的历史状态；引用 EAGLE3-MLA 时必须区分“有 PR 实现”与“测试稳定通过”。
- **多模态哨兵值越界**：K2.5 EAGLE3 draft 对远大于词表的 `MM_PAD_SHIFT_VALUE+hash` 调用 `embed_tokens` 会 OOB（#25033 修复）。
- **量化加载错配**：vllm #33876/#34501/#42869 分别修复 NVFP4 权重加载、ViT quant_config 与量化时 vision tower dtype 强制转换；sglang #22806 的 W4AFP8 配置仍为 open。
- **路由路线变化**：sglang #15347 用通用 `fused_topk_deepseek` 取代专用 `moe_fused_gate`；优化前需核对目标版本与配置实际走哪条分支。
- **证据边界**：全部为 doc 级 PR 审计，无本地实测；PR 标题中的性能字样未复现。vllm_metax 文档只覆盖本地 v0.17.0 邻近历史与 K25，不覆盖 K2/K3 最新组合；MetaX 具体型号组合见 [Kimi-K3 厂商指南](../guides/kimi-k3-vllm-metax-sglang.md)。

## 相关卡

- [模型 PR 优化历史知识库总览](../concepts/model-pr-optimization-history.md)
- [DeepSeek 系模型上游优化历史](deepseek-family-history.md)
- [GLM 系模型上游优化历史](glm-family-history.md)
- [vLLM-MetaX 参数覆盖与源码判读速查](../../vllm/guides/model-support-and-overrides.md)
- [Kimi-K3 在 vLLM-MetaX 与 SGLang 上的组合与约束](../guides/kimi-k3-vllm-metax-sglang.md)
