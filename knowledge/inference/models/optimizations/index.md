# 模型族优化历史

<!-- BEGIN MANAGED NAVIGATION -->
本目录按模型族汇总 PR 审计记录；均为 doc 级历史线索，不含本地实测或支持承诺。

> 状态（含子目录）：稳定版（stable）5 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 模型族历史

#### 稳定版（stable）
- [DeepSeek 系模型上游优化历史（V3/R1 / V3.1 / V3.2 / V4）](deepseek-family-history.md)
- [GLM 系模型上游优化历史（GLM-4.5 / 4.6 / 4.7 / 5 / 5.1 / 4.1V）](glm-family-history.md)
- [Qwen 系模型上游优化历史（Qwen2.5/3/3.5/Next/VL/Omni/Reranker/Coder）](qwen-family-history.md)
- [Kimi 系模型上游优化历史（K2 / K2.5 / Linear / VL / MXFP4 / W4AFP8）](kimi-family-history.md)
- [MiniMax / Step 3.5 与多模态长尾模型上游优化历史（InternVL / Llama 4 / Mistral / Gemma 4）](minimax-step35-multimodal-history.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [DeepSeek 系模型上游优化历史（V3/R1 / V3.1 / V3.2 / V4）](deepseek-family-history.md) — 基于源仓 4 个 sglang 文档、4 个 vllm 文档与 3 个 vllm_metax 文档的 PR 审计记录，汇总 DeepSeek V3/R1、V3.1、V3.2、V4 的 MLA/MoE/稀疏注意力/MTP/融合内核优化方向、vLLM-MetaX 的 v0.17.0/v0.18.0 本地适配以及 PR 标题级证据边界。 (`inference/models/optimizations/deepseek-family-history`, stable)
- [GLM 系模型上游优化历史（GLM-4.5 / 4.6 / 4.7 / 5 / 5.1 / 4.1V）](glm-family-history.md) — 汇总源仓 sglang/vllm/vllm_metax 中 GLM-4.5、4.6、4.7、5/5.1 与 GLM-4.1V/4.5V/OCR 的 PR 审计记录：MoE 双流/共享专家融合、FP32 gate/bias、RMSNorm+FP8 quant 融合、EAGLE draft 量化配置、多模态 PP/DP 与 vision 路径，以及各文档的证据边界。 (`inference/models/optimizations/glm-family-history`, stable)
- [Kimi 系模型上游优化历史（K2 / K2.5 / Linear / VL / MXFP4 / W4AFP8）](kimi-family-history.md) — 汇总源仓 sglang/vllm/vllm_metax 中 Kimi K2、K2.5、Kimi-Linear 与 Kimi-VL 的 PR 审计记录：moe_fused_gate 从 CUDA kernel 到 JIT 的演进、dual stream/PCG/EPLB/Eagle3-MLA 路径、W4A16/W4AFP8/NVFP4 权重加载、Kimi-VL 多模态 PP/DP 与 vLLM-MetaX grouped-topk 形状特化；含失败与反例。 (`inference/models/optimizations/kimi-family-history`, stable)
- [MiniMax / Step 3.5 与多模态长尾模型上游优化历史（InternVL / Llama 4 / Mistral / Gemma 4）](minimax-step35-multimodal-history.md) — 汇总源仓 sglang/vllm/vllm_metax 中 MiniMax、Step 3.5、InternVL、Llama 4、Mistral Small 4/Large 3、Gemma 4 的 PR 审计记录：RMSNormTP 融合、TP QK norm JIT、MTP 链路、ViT CUDA Graph/encoder DP、Eagle3、路由 kernel 与后端选择；附失败模式与证据边界。 (`inference/models/optimizations/minimax-step35-multimodal-history`, stable)
- [Qwen 系模型上游优化历史（Qwen2.5/3/3.5/Next/VL/Omni/Reranker/Coder）](qwen-family-history.md) — 汇总源仓 sglang/vllm/vllm_metax 中 Qwen2.5、Qwen3、Qwen3.5、Qwen3-Next、Qwen3-VL、Qwen2.5-Omni/Qwen3-Omni、Qwen3-Coder 与 Qwen3-Reranker 的 PR 审计记录：GDN 混合架构、融合 norm/qk_norm_rope/KV 写入、双流/共享专家、ViT chunk/CUDA Graph、多模态与工具调用，以及 vLLM-MetaX v0.17.0 示例/模板级证据。 (`inference/models/optimizations/qwen-family-history`, stable)
<!-- END GENERATED INDEX -->
