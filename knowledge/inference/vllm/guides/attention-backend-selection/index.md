# vLLM attention-backend-selection

<!-- BEGIN MANAGED NAVIGATION -->
本主题以固定 2b99eff7 的公开主卡说明注意力后端优先级与选择逻辑；历史 PR 备注卡为补充材料，未对 2b99eff7 复核的内容只作历史线索。

> 状态（含子目录）：稳定版（stable）2 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 固定快照实现与历史备注

#### 稳定版（stable）
- [vLLM-MetaX（MACA fork，pin 2b99eff7）注意力后端：优先级列表、有效性校验与显式选择回退](backend-priority.md)
- [vLLM-MetaX 注意力后端历史 PR 备注（v0.17.0 期，doc 级，未对 2b99eff7 源码复核）](vllm-metax-attention-pr-history.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [vLLM-MetaX（MACA fork，pin 2b99eff7）注意力后端：优先级列表、有效性校验与显式选择回退](backend-priority.md) — 基于 vLLM-MetaX MACA fork 固定提交 2b99eff7 说明 MLA/非 MLA 后端优先级、注册表映射、validate_configuration 过滤、block-size 警告及 ViT 后端边界；平台 scope 为 unknown。 (`inference/vllm/guides/attention-backend-selection/backend-priority`, stable)
- [vLLM-MetaX 注意力后端历史 PR 备注（v0.17.0 期，doc 级，未对 2b99eff7 源码复核）](vllm-metax-attention-pr-history.md) — 从 model-pr-optimization-history 的 vllm_metax README 整理的注意力/MLA 相关历史 PR 备注：#230 flash_attn block_size 由 MultipleOf(16) 改为显式 [16,32,64,128,256]；#227 FlashInfer 后端参数契约崩溃；#112（v0.11.1）flashmla_sparse backend 名与 metadata 精简；#229 int8_w8a8 MLA chunk_prefill 条件修复。这些是 doc 级历史摘要（无 diff hunk），尚未对现有卡固定的提交 2b99eff7 复核，只作补充说明，不覆盖主卡的 2b99eff7 现状。 (`inference/vllm/guides/attention-backend-selection/vllm-metax-attention-pr-history`, stable)
<!-- END GENERATED INDEX -->
