---
type: Optimization
title: GLM 系模型上游优化历史（GLM-4.5 / 4.6 / 4.7 / 5 / 5.1 / 4.1V）
description: 汇总源仓 sglang/vllm/vllm_metax 中 GLM-4.5、4.6、4.7、5/5.1 与 GLM-4.1V/4.5V/OCR 的 PR 审计记录：MoE 双流/共享专家融合、FP32 gate/bias、RMSNorm+FP8 quant 融合、EAGLE draft 量化配置、多模态 PP/DP 与 vision 路径，以及各文档的证据边界。
tags:
- task.lookup
- task.optimization
- topic.model_architecture
- topic.performance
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
- key: glm-sg45-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm45/README.zh.md#L17-L24
  role: reference
- key: glm-sg45-ep-tp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm45/README.zh.md#L157-L183
  role: reference
- key: glm-sg45-bias
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm45/README.zh.md#L184-L206
  role: reference
- key: glm-sg45-dual-stream
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm45/README.zh.md#L891-L917
  role: reference
- key: glm-sg45-shared-fusion
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm45/README.zh.md#L918-L959
  role: reference
- key: glm-sg46-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm46-glm47/README.zh.md#L19-L25
  role: reference
- key: glm-sg46-lite
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm46-glm47/README.zh.md#L663-L702
  role: reference
- key: glm-sg46-gate-fp32
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm46-glm47/README.zh.md#L813-L839
  role: reference
- key: glm-sg46-eagle
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm46-glm47/README.zh.md#L916-L942
  role: reference
- key: glm-sg46-rmsnorm-fp8
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm46-glm47/README.zh.md#L979-L1005
  role: reference
- key: glm-sg46-nextn-quant
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm46-glm47/README.zh.md#L1060-L1083
  role: reference
- key: glm-sg5-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm5-glm51/README.zh.md#L30-L36
  role: reference
- key: glm-sg5-dsa
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm5-glm51/README.zh.md#L64-L102
  role: reference
- key: glm-sg5-shared
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm5-glm51/README.zh.md#L103-L126
  role: reference
- key: glm-sg5-dense-threshold
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm5-glm51/README.zh.md#L163-L205
  role: reference
- key: glm-sg5-mxfp4
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm5-glm51/README.zh.md#L430-L463
  role: reference
- key: glm-sg5-profiling
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm5-glm51/README.zh.md#L591-L614
  role: reference
- key: glm-sg5-memfrac
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm5-glm51/README.zh.md#L642-L668
  role: reference
- key: glm-sgvlm-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm-vlm-ocr/README.zh.md#L15-L21
  role: reference
- key: glm-sgvlm-tp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm-vlm-ocr/README.zh.md#L172-L213
  role: reference
- key: glm-sgvlm-fp8
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm-vlm-ocr/README.zh.md#L214-L250
  role: reference
- key: glm-sgvlm-pad-cat
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm-vlm-ocr/README.zh.md#L385-L425
  role: reference
- key: glm-sgvlm-dp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm-vlm-ocr/README.zh.md#L622-L662
  role: reference
- key: glm-sgvlm-pp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm-vlm-ocr/README.zh.md#L690-L730
  role: reference
- key: glm-sgvlm-rope
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm-vlm-ocr/README.zh.md#L903-L939
  role: reference
- key: glm-sgvlm-conv
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm-vlm-ocr/README.zh.md#L1008-L1034
  role: reference
- key: glm-sgvlm-revert
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm-vlm-ocr/README.zh.md#L1035-L1131
  role: reference
- key: glm-sgvlm-tf5
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm-vlm-ocr/README.zh.md#L1132-L1167
  role: reference
- key: glm-vl45-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/glm45/README.zh.md#L15-L21
  role: reference
- key: glm-vl45-bias
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/glm45/README.zh.md#L65-L90
  role: reference
- key: glm-vl45-gate
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/glm45/README.zh.md#L134-L235
  role: reference
- key: glm-vl45-shared
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/glm45/README.zh.md#L293-L319
  role: reference
- key: glm-vl45-mtp
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/glm45/README.zh.md#L343-L400
  role: reference
- key: glm-vl46-overview
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/glm46-glm47/README.zh.md#L17-L23
  role: reference
- key: glm-vl46-tunings
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/glm46-glm47/README.zh.md#L39-L77
  role: reference
- key: glm-vl46-lite
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/glm46-glm47/README.zh.md#L201-L239
  role: reference
- key: glm-vl46-parser
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/glm46-glm47/README.zh.md#L240-L284
  role: reference
- key: glm-mx45
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/glm45/README.zh.md#L1-L22
  role: reference
- key: glm-sgvlm-support
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/glm-vlm-ocr/README.zh.md#L108-L148
  role: reference
aliases:
- glm-family-history
- GLM 模型优化历史
- GLM-4.5 GLM-4.6 GLM-5 history
- GLM-4.1V GLM-4.5V history
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: coverage-glm
  kind: doc
  section: 覆盖范围与文档规模
  scope:
    platforms: any
  evidence:
  - local-manifest
  - glm-sg45-overview
  - glm-sg46-overview
  - glm-sg5-overview
  - glm-sgvlm-overview
  - glm-vl45-overview
  - glm-vl46-overview
  - glm-mx45
  locator: sglang/glm45/README.zh.md#L17-L24; sglang/glm46-glm47/README.zh.md#L19-L25; sglang/glm5-glm51/README.zh.md#L30-L36; sglang/glm-vlm-ocr/README.zh.md#L15-L21; vllm/glm45/README.zh.md#L15-L21; vllm/glm46-glm47/README.zh.md#L17-L23; vllm_metax/glm45/README.zh.md#L1-L22
  note: GLM 系在源仓的覆盖：sglang/glm45 40 卡(9 git+31 补充)、glm46-glm47 32(11+21)、glm5-glm51 19(7+12)、glm-vlm-ocr 36(8+28)；vllm/glm45 13(10+3)、glm46-glm47 7(5+2)；vllm_metax/glm45 仅 1 张 PR 卡(#216)。sglang/vllm 历史为 2026-05-19 复核；vllm_metax 文档生成于 2026-05-31，基线本地 v0.17.0 邻近历史。
- id: glm45-moe-fusions
  kind: doc
  section: GLM-4.5/4.6：MoE 双流、共享专家与 gate 数值
  scope:
    platforms: any
  evidence:
  - glm-sg45-ep-tp
  - glm-sg45-bias
  - glm-sg45-dual-stream
  - glm-sg45-shared-fusion
  - glm-vl45-bias
  - glm-vl45-gate
  - glm-vl45-shared
  - glm-vl45-mtp
  - glm-vl46-tunings
  locator: sglang/glm45/README.zh.md#L157-L206,L891-L959; vllm/glm45/README.zh.md#L65-L90,L134-L235,L293-L400; vllm/glm46-glm47/README.zh.md#L39-L77
  note: 'GLM-4.5/4.6 的优化集中在 MoE：sglang #8647 在 expert parallelism 下对 GLM-4.5 shared experts 禁用 TP（glm4_moe.py +73/-5，涉及 forward_normal_dual_stream/forward_normal）；#13786 用双流重叠 GLM MoE GEMM（+47/-3，增加 alt_stream 分支与 hidden_states.shape[0]>0 判断）；#13873（merged）为 GLM-4.6 支持 shared experts fusion（glm4_moe.py +74/-19，改 fused_moe_triton_config.py），并新增 Triton MoE 调优配置，其文件名含 device_name=NVIDIA_H200；该调优配置仅对应 NVIDIA H200，不可直接套用 MACA。数值与 gate：sglang #8729 将 GLM-4.5 的 e_score_correction_bias 改为 fp32（1 行）；vllm #22143 融合 fp32 e_score_correction_bias、#22203 更新 self.gate dtype、#22832 调整 glm4_moe gate 实现（+10/-10）、#24849 把 SharedFusedMoE 应用到 glm4_moe（+55/-30）。vllm #27597/#28805 连续两次修复 glm4_moe_mtp 加载 GLM-4.6 权重（glm4_moe_mtp.py load_weights）；vllm/glm46-glm47 #26818 标题为 on NVidia B200，新增 device_name=NVIDIA_B200 的 GLM 4.6-FP8 / 4.5 Air MoE 调优配置（E=32/N=1408、E=40/N=1536 fp8_w8a8、E=64/N=1408），仅其他平台专用，不可当作 MACA 通用优化。'
- id: glm47-quant-and-lite
  kind: doc
  section: GLM-4.7 / GLM-4.7-Flash：FP8/量化与 EAGLE draft 配置
  scope:
    platforms: any
  evidence:
  - glm-sg46-lite
  - glm-sg46-gate-fp32
  - glm-sg46-eagle
  - glm-sg46-rmsnorm-fp8
  - glm-sg46-nextn-quant
  - glm-vl46-lite
  - glm-vl46-parser
  locator: sglang/glm46-glm47/README.zh.md#L663-L702,L813-L839,L916-L942,L979-L1083; vllm/glm46-glm47/README.zh.md#L201-L284
  note: 'GLM-4.7 主线：sglang #21403（标题 [AMD]，merged）为 GLM-4.7-FP8 融合 RMSNorm + FP8 per-token quant（glm4_moe.py +58/-3，新增 _detect_fp8_per_token_quant 与 _detect_attn_quant_format），属 AMD 专用融合，不能当作 MACA 通用优化；#21660 在 GLM-V 与 GLM-4.7 的 gate projection 前 cast 到 FP32（+6/-1）；#19040（open，2026-02-20）新增 Glm4MoeLiteConfig 并修 GLM-4.7-Flash 的 enable_a2a_moe，尚未合入；vllm #31386 为 GLM-4.7 增加 GLM-Lite 实现（glm4_moe_lite.py +642 行、glm4_moe_lite_mtp.py +464 行）。EAGLE/MTP 量化配置反例：sglang #22315（closed，2026-04-08）记录 GLM-4.7-FP8 EAGLE accept_len 异常为 1.00，根因是 draft model 加载了错误 quant_config（glm4_moe_nextn.py +7/-5）；#22823（merged）改为保留自动探测的 quant_config（+2/-1）。'
- id: glm5-glm51
  kind: doc
  section: GLM-5/5.1：DSA 路径、融合共享专家与 MXFP4 兼容
  scope:
    platforms: any
  evidence:
  - glm-sg5-dsa
  - glm-sg5-shared
  - glm-sg5-dense-threshold
  - glm-sg5-mxfp4
  - glm-sg5-profiling
  - glm-sg5-memfrac
  locator: sglang/glm5-glm51/README.zh.md#L64-L205,L430-L463,L591-L614,L642-L668
  note: 'GLM-5/5.1：sglang #18521 支持 GlmMoeDsaForCausalLM（configs/model_config.py 的 is_deepseek_nsa/from_server_args 与 glm4_moe.py 的 set_eagle3_layers_to_capture，server_args.py +10/-1）；#18804 修复 GLM-5 fused shared expert（determine_num_fused_shared_experts）；#20062 用环境变量控制 V3.2/GLM5 是否走 dense attention 的阈值（server_args.py +26/-3，nsa_backend.py +3/-46）；#22543 修复 GLM-5/5.1 MXFP4 checkpoint 推理兼容（post_load_weights、_get_quantization_config、_handle_missing_default_values 各加少量逻辑）；#23060 修复 GLM-5 动态 chunking profiling 崩溃（scheduler_pp_mixin.py +3）。部署数值参考：sglang #25453 将 GLM-5.1 FP8 8-GPU 测试的 --mem-fraction-static 下调到 0.85。'
- id: glm-vlm
  kind: doc
  section: GLM-4.1V/4.5V/OCR：多模态 PP/DP 与 vision 路径
  scope:
    platforms: any
  evidence:
  - glm-sgvlm-tp
  - glm-sgvlm-fp8
  - glm-sgvlm-pad-cat
  - glm-sgvlm-dp
  - glm-sgvlm-pp
  - glm-sgvlm-rope
  - glm-sgvlm-conv
  - glm-sgvlm-revert
  - glm-sgvlm-tf5
  - glm-sgvlm-support
  locator: sglang/glm-vlm-ocr/README.zh.md#L172-L250,L385-L425,L622-L730,L903-L939,L1008-L1167; sglang/glm-vlm-ocr/README.zh.md#L108-L148
  note: '多模态 GLM 的 PR：sglang #8798 支持 GLM-4.1V/4.5V；#9059 为 vision transformer 增加 num_dummy_head 支持，使 max tp 从 4 提到 8（vision_utils.py +65，glm4v.py +52）；#9349 增加 GLM-4.5V FP8 支持（新增 E=128,N=352 的 fp8_w8a8 Triton MoE 配置）；#14097 支持 GLM-V vision model DP；#14720 支持 GLM-4.6V/4.1V Pipeline Parallelism；#17420 优化 GLM4v 的 get_rope_index；#20033 用 Linear 替换 GLM4V 的 Conv3d patch merger（copy_conv3d_weight_to_linear、Glm4vPatchMerger）；#11388 用 cat 替代 pad 以改善性能。反例：#20463 修 GLM-4.6V vision 回退后在 #20740 被整体 revert；#21134 处理 transformers 5.x 字段探测与 MTP omission。'
- id: metax-glm-evidence
  kind: doc
  section: vLLM-MetaX 侧证据与边界
  scope:
    platforms: any
  evidence:
  - glm-mx45
  locator: vllm_metax/glm45/README.zh.md#L1-L22
  note: 'vllm_metax/glm45 仅 1 张 PR 卡：PR #216（提交 63abeab，v0.17.0 迁移）修改 tests/models/multimodal/processing/test_glm4_1v.py；文档结论明确写为“模板 + 处理测试覆盖”而非独立 MetaX 算子 patch。该文档无性能数据、无最新版本组合；GLM-4.5/4.6/4.7/5 在 MetaX 平台的实际支持与性能需另查固定版本材料与实机证据（参见 GLM-5.3-Flash 固定版本指南）。'
- id: glm-failures-boundary
  kind: doc
  section: 反例、失败模式与证据边界
  scope:
    platforms: any
  evidence:
  - glm-sgvlm-revert
  - glm-sg46-eagle
  - glm-sgvlm-tp
  - glm-sg5-dense-threshold
  - glm-mx45
  - glm-sg46-nextn-quant
  locator: sglang/glm-vlm-ocr/README.zh.md#L1035-L1131; sglang/glm46-glm47/README.zh.md#L916-L942; sglang/glm5-glm51/README.zh.md#L163-L205; vllm_metax/glm45/README.zh.md#L1-L22; sglang/glm46-glm47/README.zh.md#L1060-L1083
  note: '反例：vision 修复 #20463 被 #20740 revert；EAGLE draft 用错 quant_config 导致 accept_len=1.00（sglang #22315 closed、#22823 merged）；#20062 把 dense attention 阈值从硬编码改成环境变量，说明阈值依赖模型/后端组合；#9059 的 max tp 8 需要 vision dummy head 配置配合。全部为文档级 PR 审计记录，无本地运行时测量；PR 标题中的性能推断不能当作实测结论，跨平台支持不得由上游 PR 外推。'
---
## 覆盖范围与文档规模

> **结论**：GLM-4.5/4.6 主线是 MoE 双流、共享专家融合与 gate 数值；GLM-4.7/Flash 以量化与 EAGLE draft 配置为主（#19040 open、#22315 closed）；GLM-5/5.1 涉及 DSA/shared expert/MXFP4 兼容。部分调优配置或修复带有 AMD、NVIDIA B200/H200 平台限定或未合入状态，不能直接套用到 MACA。

源仓 PR 历史中 GLM 系共 7 篇相关中文文档：

| 框架/目录 | PR 卡数 | 构成 |
|---|---:|---|
| sglang/glm45 | 40 | 9 git 追溯 + 31 显式补充 |
| sglang/glm46-glm47 | 32 | 11 + 21 |
| sglang/glm5-glm51 | 19 | 7 + 12 |
| sglang/glm-vlm-ocr | 36 | 8 + 28 |
| vllm/glm45 | 13 | 10 + 3 |
| vllm/glm46-glm47 | 7 | 5 + 2 |
| vllm_metax/glm45 | 1 | #216 迁移测试改动 |

sglang/vllm 文档为 2026-05-19 复核；vllm_metax 文档为 2026-05-31 生成、基线是本地 v0.17.0 邻近历史。所有内容均为文档级 PR 审计记录。

## GLM-4.5/4.6：MoE 双流、共享专家与 gate 数值

- **EP 下 shared experts 布局**：sglang #8647 标题为 “Disable tp for shared experts under expert parallelism for GLM4.5 model”，在 `glm4_moe.py` 改 73 行（涉及 `forward_normal_dual_stream` / `forward_normal`），属于 MoE 并行布局优化。
- **双流重叠 MoE GEMM**：sglang #13786 在 `glm4_moe.py` 的 `forward` 加入 `alt_stream` 分支（+47/-3），当 `alt_stream` 存在且 `hidden_states.shape[0] > 0` 时走 `forward_normal_dual_stream`。
- **共享专家融合**：sglang #13873（merged）为 GLM-4.6 支持 shared experts fusion（`glm4_moe.py` +74/-19，改 `fused_moe_triton_config.py` 等 7 文件 +252/-24），并新增 `E=161,N=192,dtype=fp8_w8a8,per_channel_quant=True` 的 Triton MoE 调优配置；该配置文件名带 `device_name=NVIDIA_H200`，仅对应 NVIDIA H200，不可直接套用 MACA；vllm #24849 也把 `SharedFusedMoE` 应用到 `glm4_moe`（+55/-30）。
- **gate/bias 数值**：sglang #8729 把 GLM-4.5 的 `e_score_correction_bias` 改为 fp32（1 行替换）；vllm #22143 融合 fp32 `e_score_correction_bias`，#22203 更新 `self.gate` dtype，#22832 修改 gate 实现（+10/-10）。
- **MTP 权重加载缺陷**：vllm #27597 与 #28805 连续修复 `glm4_moe_mtp.py` 的 `load_weights`（先 +11/-4 再 +3/-4），根因在 GLM-4.6 checkpoint 权重名/结构映射。
- **MoE 调优配置**：vllm #26818 标题为 `[Kernel][MoE] Add MoE tunings for GLM 4.6-FP8 and GLM 4.5 Air on NVidia B200`，新增 `device_name=NVIDIA_B200` 的多组 MoE 调优配置（`E=32,N=1408`、`E=40,N=1536,dtype=fp8_w8a8`、`E=64,N=1408` 等）；这是 NVIDIA B200 专用配置，不可当作 MACA 通用优化。

## GLM-4.7 / GLM-4.7-Flash：FP8/量化与 EAGLE draft 配置

- **融合 RMSNorm + FP8 quant**：sglang #21403 标题为 `[AMD] Fuse RMSNorm + FP8 per-token quant for GLM-4.7-FP8`（merged），在 `glm4_moe.py` 加 58 行（`forward_prepare`、`_detect_fp8_per_token_quant`、`_detect_attn_quant_format`），把 RMSNorm 与 per-token FP8 量化融合；属 AMD 专用融合，不能当作 MACA 通用优化。
- **gate 前 FP32 cast**：sglang #21660 在 GLM-V 与 GLM-4.7 中对 gate projection 前输入 cast 到 FP32（+6/-1）。
- **GLM-Lite / Flash 配置**：sglang #19040（open，2026-02-20）新增 `Glm4MoeLiteConfig` 并修复 GLM-4.7-Flash 的 `enable_a2a_moe`（新增 config 47 行），尚未合入；vllm #31386 新增 `glm4_moe_lite.py`（+642 行）与 `glm4_moe_lite_mtp.py`（+464 行）。
- **EAGLE draft 量化配置陷阱**：sglang #22315（closed，2026-04-08）的标题指出 GLM-4.7-FP8 的 EAGLE `accept_len` 异常为 1.00，原因是 draft model 加载了错误的 `quant_config`（`glm4_moe_nextn.py` +7/-5）；#22823（merged）进一步保留自动探测的 `quant_config`（+2/-1）。使用 MTP/EAGLE 时需核对 draft 与主模型的量化配置一致性。

## GLM-5/5.1：DSA 路径、融合共享专家与 MXFP4 兼容

- **DSA 架构接入**：sglang #18521 支持 `GlmMoeDsaForCausalLM`（`model_config.py` 的 `is_deepseek_nsa`/`from_server_args`、`glm4_moe.py` 的 `set_eagle3_layers_to_capture`，`server_args.py` +10/-1）。
- **融合共享专家修复**：sglang #18804 修复 GLM-5 fused shared expert（`determine_num_fused_shared_experts`，+2/-1）。
- **dense attention 阈值**：sglang #20062 将 V3.2/GLM5 何时走 dense attention 的阈值从硬编码改成环境变量（`server_args.py` +26/-3，`nsa_backend.py` 删 46 行）。
- **MXFP4 兼容**：sglang #22543 修复 GLM-5/5.1 MXFP4 checkpoint 推理兼容（`post_load_weights`、`_get_quantization_config`、`_handle_missing_default_values` 各补逻辑）。
- **运行时缺陷与部署数值**：sglang #23060 修复 GLM-5 动态 chunking profiling 崩溃（`scheduler_pp_mixin.py` +3）；#25453 将 GLM-5.1 FP8 8-GPU 测试的 `--mem-fraction-static` 调到 0.85。

## GLM-4.1V/4.5V/OCR：多模态 PP/DP 与 vision 路径

- **接入与 TP 扩展**：sglang #8798 支持 GLM-4.1V 与 GLM-4.5V；#9059 为 vision transformer 增加 `num_dummy_head` 支持，使 max tp 从 4 提升到 8（新增 `vision_utils.py` 65 行，`glm4v.py` +52，`update_vit_attn_dummy_heads_config`/`pad_vit_attn_dummy_heads`）。
- **FP8 与并行**：sglang #9349 增加 GLM-4.5V FP8 支持（新增 `E=128,N=352` 的 fp8_w8a8 Triton 配置）；#14097 支持 GLM-V vision model DP；#14720 支持 GLM-4.6V/4.1V Pipeline Parallelism；#11388 用 `cat` 替代 `pad` 优化性能。
- **vision 计算优化**：sglang #17420 优化 GLM4v 的 `get_rope_index`；#20033 用 Linear 替换 Conv3d patch merger（`copy_conv3d_weight_to_linear`、`Glm4vPatchMerger`）。
- **回退与兼容**：sglang #20463 修 GLM-4.6V vision 回退，随后在 #20740 被 revert；#21134 处理 transformers 5.x 字段探测与 MTP omission。

## vLLM-MetaX 侧证据与边界

- `vllm_metax/glm45/README.zh.md` 仅 1 张 PR 卡：用来记录 PR #216（提交 `63abeab`）修改 `tests/models/multimodal/processing/test_glm4_1v.py`，即 v0.17.0 迁移时 GLM-4.1V 多模态处理被显式测试覆盖。
- 文档结论明确写着：GLM 线当前更像“模板 + 处理测试覆盖”，而不是独立 MetaX 算子 patch。该文档不提供 GLM-4.5/4.6/4.7/5 的 MetaX 量化、并行或后端组合，也不提供性能结果；需要具体组合时另查厂商固定版本材料与 [GLM-5.3-Flash 厂商指南](../guides/glm-5-3-flash-vllm-metax.md)。

## 反例、失败模式与证据边界

- **revert 反例**：GLM-4.6V vision 修复 #20463 被 #20740 整体回退，说明该改动在上游被判定为回归；不能把被 revert 的提交当作现行行为。
- **draft 量化错配**：GLM-4.7-FP8 EAGLE accept_len=1.00（#22315 closed）由 draft model 的 `quant_config` 错误导致，#22823（merged）保留自动探测 `quant_config`；MTP/EAGLE 路径必须单独校验量化配置。
- **阈值/配置依赖**：dense attention 阈值被改成环境变量（#20062），说明行为随模型、配置与环境变化；GLM-5.1 FP8 8-GPU 测试需要把 `mem-fraction-static` 调到 0.85（#25453），是测试配置而非通用建议。
- **证据边界**：全部为 doc 级 PR 审计记录，无运行时测量，PR 标题中的性能表述未本地复现；vllm_metax 仅测试覆盖，不能外推 MetaX 支持或性能。这些历史只说明框架代码层线索，不代表 C500/C550/C600U 认证。

## 相关卡

- [模型 PR 优化历史知识库总览](../concepts/model-pr-optimization-history.md)
- [DeepSeek 系模型上游优化历史](deepseek-family-history.md)
- [Kimi 系模型上游优化历史](kimi-family-history.md)
- [vLLM-MetaX 参数覆盖与源码判读速查](../../vllm/guides/model-support-and-overrides.md)
- [vLLM-MetaX 上的 GLM-5.3-Flash（Glm5Next）组合与约束](../guides/glm-5-3-flash-vllm-metax.md)
