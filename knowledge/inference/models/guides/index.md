# 模型源码与接口指南

<!-- BEGIN MANAGED NAVIGATION -->
每张指南绑定固定提交/发布线、源码接口与适用条件，不把单模型实现外推到其他型号或其他 SKU；引用前先核对版本、条件与证据边界。

> 状态（含子目录）：稳定版（stable）3 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 固定版本源码接口

#### 稳定版（stable）
- [Qwen 模型源码接口与适用条件（vLLM-MetaX v0.29.0 / SGLang 0522）](qwen3-5-vllm-metax.md)
- [GLM 模型源码规格与静态接口（vLLM-MetaX v0.29.0 / SGLang 0522）](glm-5-3-flash-vllm-metax.md)
- [Kimi 模型源码接口与静态规则（vLLM-MetaX v0.29.0 / SGLang 0522）](kimi-k3-vllm-metax-sglang.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [GLM 模型源码规格与静态接口（vLLM-MetaX v0.29.0 / SGLang 0522）](glm-5-3-flash-vllm-metax.md) — Glm5Next 在 vLLM-MetaX master pin 的 SPEC 规格契约、W8A8/INT8 权重与 K-pool 稀疏缓存布局、mHC/PP/MTP 执行约束，以及 SGLang 0522 的 DSA 后端/INT8 KV 门控、Mamba radix cache 与环境变量适用条件；仅固定 pin 静态证据，不代表设备或性能结论。 (`inference/models/guides/glm-5-3-flash-vllm-metax`, stable)
- [Kimi 模型源码接口与静态规则（vLLM-MetaX v0.29.0 / SGLang 0522）](kimi-k3-vllm-metax-sglang.md) — Kimi-K3/K3.1 在 SGLang 0522 的模型/config/model_overrides 源码接口、INT8 KV/DCP/DSPARK 校验条件、KDA/Mamba radix cache 与环境变量适用条件，以及 vLLM-MetaX pin 的 Kimi-K3 兼容禁用补丁；仅固定 pin 静态证据，不代表设备或性能结论。 (`inference/models/guides/kimi-k3-vllm-metax-sglang`, stable)
- [Qwen 模型源码接口与适用条件（vLLM-MetaX v0.29.0 / SGLang 0522）](qwen3-5-vllm-metax.md) — Qwen3.5/Qwen3.5-MoE 在 vLLM-MetaX 与 SGLang 0522 上的源码接口、GDN 权重映射、MTP shared-expert gate 量化加载补丁、FlashAttention KV 规则与 Mamba radix cache/override 适用条件；同时记录 Qwen3-8B 文档部署示例与环境变量约束；仅固定 pin 静态证据，不代表设备或性能结论。 (`inference/models/guides/qwen3-5-vllm-metax`, stable)
<!-- END GENERATED INDEX -->
