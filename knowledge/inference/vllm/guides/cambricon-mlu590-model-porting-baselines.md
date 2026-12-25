---
type: Guide
title: Cambricon MLU590 vLLM 模型迁移基线（vLLM 0.8.3 / vllm-mlu：DeepSeek V2 Lite、GLM-4.5-Air、Qwen3 4B/8B/30B-A3B）
description: 汇总寒武纪 MLU590 上 8 篇 vLLM 0.8.3 / vllm-mlu 历史迁移快照：运行环境与依赖清单、统一启动参数与逐 token 前缀/Top-5 判定契约、8 个模型（DeepSeek V2 Lite、GLM-4.5-Air、Qwen3 4B/8B/30B-A3B TP1/TP2/TP4）证例矩阵、补丁片段与单流中位数；全部为 reference_only 历史快照。
tags:
- task.migration
- task.validation
- topic.model_serving
- topic.deployment
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: port-deepseek-v2-lite-vllm-serving-full-native-config
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/cambricon-mlu590/port-deepseek-v2-lite-vllm-serving-full-native-config.md
  locator: vllm/cambricon-mlu590/port-deepseek-v2-lite-vllm-serving-full-native-config.md
  role: reference
- key: port-glm-4-5-air-vllm-serving-full
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/cambricon-mlu590/port-glm-4-5-air-vllm-serving-full.md
  locator: vllm/cambricon-mlu590/port-glm-4-5-air-vllm-serving-full.md
  role: reference
- key: port-qwen3-30b-a3b-instruct-2507-vllm-serving-tp4
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/cambricon-mlu590/port-qwen3-30b-a3b-instruct-2507-vllm-serving-tp4.md
  locator: vllm/cambricon-mlu590/port-qwen3-30b-a3b-instruct-2507-vllm-serving-tp4.md
  role: reference
- key: port-qwen3-30b-a3b-vllm-serving-tp2-beacon-20261216
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/cambricon-mlu590/port-qwen3-30b-a3b-vllm-serving-tp2-beacon-20261216.md
  locator: vllm/cambricon-mlu590/port-qwen3-30b-a3b-vllm-serving-tp2-beacon-20261216.md
  role: reference
- key: port-qwen3-4b-instruct-2507-vllm-serving-tp1-beacon-20261216
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/cambricon-mlu590/port-qwen3-4b-instruct-2507-vllm-serving-tp1-beacon-20261216.md
  locator: vllm/cambricon-mlu590/port-qwen3-4b-instruct-2507-vllm-serving-tp1-beacon-20261216.md
  role: reference
- key: port-qwen3-4b-instruct-2507-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/cambricon-mlu590/port-qwen3-4b-instruct-2507-vllm-serving-tp1.md
  locator: vllm/cambricon-mlu590/port-qwen3-4b-instruct-2507-vllm-serving-tp1.md
  role: reference
- key: port-qwen3-8b-vllm-serving-tp1-beacon-20261216
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/cambricon-mlu590/port-qwen3-8b-vllm-serving-tp1-beacon-20261216.md
  locator: vllm/cambricon-mlu590/port-qwen3-8b-vllm-serving-tp1-beacon-20261216.md
  role: reference
- key: port-qwen3-8b-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/cambricon-mlu590/port-qwen3-8b-vllm-serving-tp1.md
  locator: vllm/cambricon-mlu590/port-qwen3-8b-vllm-serving-tp1.md
  role: reference
aliases:
- cambricon-mlu590-model-porting-baselines
- Cambricon MLU590 vLLM porting
- MLU590 vllm-mlu 模型迁移
- 寒武纪 Qwen3 vLLM
- MLU590 GLM-4.5-Air
- Cambricon
- MLU590
- MLU
- 寒武纪
platforms:
- cambricon-mlu590
vendor: cambricon
hardware_binding: vendor_specific
claims:
- id: mlu590-vllm-env-contract
  kind: doc
  section: 运行环境与统一复测契约
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-vllm-serving-full-native-config
  - port-glm-4-5-air-vllm-serving-full
  - port-qwen3-30b-a3b-instruct-2507-vllm-serving-tp4
  - port-qwen3-30b-a3b-vllm-serving-tp2-beacon-20261216
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1-beacon-20261216
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1
  - port-qwen3-8b-vllm-serving-tp1-beacon-20261216
  - port-qwen3-8b-vllm-serving-tp1
  note: vLLM 0.8.3 / vllm_mlu 0.8.3+mlu0.8.0.pt26、Python 3.10.8、torch 2.6.0+cpu、transformers 4.50.3、torch_mlu 1.26.1+torch2.6.0、torch_mlu_ops 1.5.0+torch2.6.0、triton 3.2.0+mlu1.5.1；cnnl 2.1.2-1、cntoolkit 4.1.2-1、host_driver 6.2.11；镜像 698e476b... 与 d15dddb3...；统一启动 --trust-remote-code --dtype bfloat16 --enforce-eager --max-model-len 4096；先确认解释器导入 MLU 推理环境与架构注册；逐个 token 前缀与首步 Top-5 交集判定，门槛 1 或 4 token。
- id: mlu590-vllm-port-matrix
  kind: doc
  section: 模型迁移证例矩阵与匹配结果
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-vllm-serving-full-native-config
  - port-glm-4-5-air-vllm-serving-full
  - port-qwen3-30b-a3b-instruct-2507-vllm-serving-tp4
  - port-qwen3-30b-a3b-vllm-serving-tp2-beacon-20261216
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1-beacon-20261216
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1
  - port-qwen3-8b-vllm-serving-tp1-beacon-20261216
  - port-qwen3-8b-vllm-serving-tp1
  note: 8 个模型案例：DeepSeek V2 Lite TP2、GLM-4.5-Air TP4、Qwen3-30B-A3B TP4/TP2、Qwen3-4B TP1（beacon/普通）、Qwen3-8B TP1（beacon/普通）；下载版本 d174ca84ff4d/0876fc4bacf0/e840b8a04a01/ae659febe817/2de2439ea21b/26028140be3e；直接/打包最短前缀均 4/4，2 条对照前缀 4,4，Top-5 重合 4–5，2/2 覆盖完整参考；单流中位数 4B 23.1922、8B 24.1181、30B TP2 3.8127 tok/s，不跨规模相除。
- id: mlu590-vllm-patch-layers
  kind: doc
  section: 实现摘录与故障分层
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
    framework: vllm
  evidence:
  - port-glm-4-5-air-vllm-serving-full
  - port-qwen3-30b-a3b-instruct-2507-vllm-serving-tp4
  - port-qwen3-30b-a3b-vllm-serving-tp2-beacon-20261216
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1-beacon-20261216
  - port-qwen3-8b-vllm-serving-tp1
  note: 残差式 block forward；Qwen3 MoE qkv 切分/每头 QK norm/rope/attn/o_proj；residual RMSNorm FP32 variance 计算与 dtype 回切；空 IntermediateTensors hidden_states+residual；故障区分模型类不识别与加载后输出不一致，注意 head_dim、检查点映射、TP 切分。
- id: mlu590-vllm-history-gaps
  kind: doc
  section: 历史边界与证据缺口
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-vllm-serving-full-native-config
  - port-qwen3-8b-vllm-serving-tp1
  note: reference_only 历史快照；直接/打包/独立参考分别核对；参考 cpu、2/2 完整覆盖但无配对基线吞吐或验收结论；补丁为局部摘录，归档未提供模型专属 kernel 改写证据。
gaps:
- 8 篇源文档为固定快照 47faf935 的 reference_only 历史迁移快照，未在 MLU590 目标机独立复验；直接运行、打包运行与独立参考精度需分别核对。
- 所有独立参考为 cpu，只比较原请求响应的 token 前缀与首步 Top-5；无配对基线或端到端吞吐验收，单流中位数不能跨模型规模相除当加速比。
- 归档补丁为局部逻辑摘录（是否执行取决于实际加载路径），不等同于完整实现；未提供各模型专属 MLU kernel 改写证据（除厂商 vllm-mlu 既有实现）。
---
# Cambricon MLU590 vLLM 模型迁移基线（vLLM 0.8.3 / vllm-mlu：DeepSeek V2 Lite、GLM-4.5-Air、Qwen3 4B/8B/30B-A3B）

本卡汇总 MLU590 上基于 **vLLM 0.8.3 / vllm-mlu** 的 8 个模型迁移历史快照（**reference_only**）。核心是统一环境、启动参数与 token 级判定契约，以及逐模型补丁分层；不是吞吐验收或通用性能结论。

## 运行环境与统一复测契约

- **环境基线**（GLM-4.5-Air 与 Qwen3 各例的依赖清单一致）：Python 3.10.8、torch 2.6.0+cpu、transformers 4.50.3；toolchain：cnnl 2.1.2-1、cntoolkit 4.1.2-1、host_driver 6.2.11，部分记录带 image_label_driver 6.5.17-1；vendor_packages：torch_mlu 1.26.1+torch2.6.0、torch_mlu_ops 1.5.0+torch2.6.0、triton 3.2.0+mlu1.5.1、vllm_mlu 0.8.3+mlu0.8.0.pt26。DeepSeek V2 Lite 清单为 cntoolkit 4.1.2-1、driver 6.2.11、torch_mlu 1.26.1、torch 2.6.0+cpu、transformers 4.50.3。
- **镜像身份**：本地镜像多为 `sha256:698e476bc5d010f381b6c757c8f72161142b0c293b1fb18c9782eab206635ece`（GLM、Qwen3 各例及 DeepSeek base）；DeepSeek V2 Lite 与 Qwen3-30B-A3B TP4 使用 `sha256:d15dddb3e1442fda90f5195c373e3cac0e1702d0d86a5012cffb18993abebb29`（ID 内注明 base 为 698e476b…）。复用前先核对构建版本与镜像身份。
- **统一启动参数**：`--trust-remote-code`、`--dtype bfloat16`、`--enforce-eager`、`--max-model-len 4096`；`--tensor-parallel-size` 按案例取 1/2/4。未列出的默认值需按上述运行环境核查。
- **前提与判定**：先确认解释器实际导入 MLU 推理环境，再检查架构注册；厂商 vLLM 0.8.3 能识别 DeepSeek V2，但 Qwen3 与 GLM MoE 需要单独实现；模型类可导入后还要检查权重映射与前向结果。判定从第一个 token 起逐位比较，首次不等即停止累计前缀；首步 Top-5 取集合交集大小；部分批次门槛 1 token、部分为 4 token，未给阈值批次只列观测。

## 模型迁移证例矩阵与匹配结果

| 模型 / 架构 / 并行 | 下载版本 | 关键迁移动作 | 直接/打包最短前缀 | 2 条对照前缀 | 首步 Top-5 重合 | 完整参考覆盖 |
|---|---|---|---|---|---|---|
| deepseek-v2-lite · DeepseekV2ForCausalLM · bf16 · TP2 | `d174ca84ff4d` | 清空原入口、将预装推理 venv 置 PATH 前；用已注册 DeepseekV2 的 vLLM+vllm-mlu 0.8.3 保持原生配置跑双卡 MLA | 4 / 4 | 4, 4 | 5, 5 | 2/2 |
| glm-4.5-air · Glm4MoeForCausalLM · bf16 · TP4 | `0876fc4bacf0` | 厂商栈缺 `glm4_moe`：补推理类与权重映射；首层 dense 后按 sigmoid 分组路由到专家并合入共享专家；注意 QKV bias、半维 RoPE、路由校正偏置 | 4 / 4 | 4, 4 | 5, 5 | 2/2 |
| qwen3-30b-a3b-instruct-2507 · Qwen3MoeForCausalLM · bf16 · TP4 | `e840b8a04a01` | 增加 Qwen3 MoE 注册与权重加载；显式传递残差；按上游命名映射专家参数；分别核对注意力投影与专家分片，勿混用 TP2/TP4 切分 | 4 / 4 | 4, 4 | 4, 5 | 2/2 |
| qwen3-30b-a3b · Qwen3MoeForCausalLM · bf16 · TP2 | `ae659febe817` | 同 Qwen3 MoE；复核 residual RMSNorm 与权重映射（本轮直接/打包门槛 4 token） | 4 / 4 | 4, 4 | 4, 4 | 2/2 |
| qwen3-4b-instruct-2507 · Qwen3ForCausalLM · bf16 · TP1（beacon） | `2de2439ea21b` | sitecustomize 注册 Qwen3 配置与模型类；沿用 MLU 原语；显式处理 head_dim、每头 Q/K RMSNorm、检查点映射 | 4 / 4 | 4, 4 | 5, 5 | 2/2 |
| qwen3-4b-instruct-2507 · Qwen3ForCausalLM · bf16 · TP1 | `2de2439ea21b` | 同上（直接/打包门槛 1 token） | 4 / 4 | 4, 4 | 5, 4 | 2/2 |
| qwen3-8b · Qwen3ForCausalLM · bf16 · TP1（beacon） | `26028140be3e` | sitecustomize 注册 Qwen3 配置与模型类；head_dim、每头 Q/K RMSNorm、检查点映射（门槛 4 token） | 4 / 4 | 4, 4 | 5, 5 | 2/2 |
| qwen3-8b · Qwen3ForCausalLM · bf16 · TP1 | `26028140be3e` | 12 月 14 日排查曾报训练环境缺少 vLLM → 先选中推理解释器；其余同上（门槛 1 token） | 4 / 4 | 4, 4 | 5, 5 | 2/2 |
- **单流测量观测**：4B、8B、30B TP2 的中位数依次为 **23.1922 / 24.1181 / 3.8127 输出 token/s**；三组均在两题上匹配前四个 token。这里只比较各自原始响应，**不把不同规模的吞吐相除作为加速比**。
- **提示词与观测顺序**：主要提示为 `The capital of France is`（Qwen3-30B/8B 与部分 4B 另含 `The largest planet in our solar system is`）；前缀与 Top-5 数字按原始请求顺序列出，是观测值。

## 实现摘录与故障分层

- **残差式 Transformer block**（GLM-4.5-Air、Qwen3-4B 补丁）：`residual is None` 时令 `residual = hidden_states` 并仅对 `hidden_states` 做 `input_layernorm`；否则返回 `(hidden_states, residual)` 双输出；随后 `self_attn` → `post_attention_layernorm` → `mlp`，最终返回 `(hidden_states, residual)`。
- **Qwen3 MoE 注意力**（Qwen3-30B TP4 补丁）：`qkv_proj` 后按 `[q_size, kv_size, kv_size]` 切分，`v` 连续化，q/k 展平为 `(-1, num_heads/kv_heads, head_dim)` 后分别调用 `q_norm.forward_native` / `k_norm.forward_native`，再走 `rotary_emb.forward_native`、`attn` 与 `o_proj`。
- **residual RMSNorm**（Qwen3-30B TP2 补丁）：若 `residual is not None` 先 `x = x + residual` 并更新 `residual = x`；保留 `input_dtype` 后在 FP32 计算 `variance = x.pow(2).mean(dim=-1, keepdim=True)`，`x * torch.rsqrt(variance + variance_epsilon)`，再乘权重并转回输入 dtype；无 residual 时返回单值，否则返回 `(x, residual)`。
- **空中间张量**（Qwen3-4B/8B 补丁）：`_make_empty_intermediate_tensors` / `make_empty_intermediate_tensors` 返回含 `hidden_states` 与 `residual` 两个零张量（`batch_size × hidden_size`、给定 dtype/device）的 `IntermediateTensors`。
- **故障分层**：区分“模型类型不识别”（需 sitecustomize 注册配置/模型类或补架构类）与“已加载但输出不一致”（查 head_dim、每头 Q/K RMSNorm、检查点权名映射、残差传递、TP 切分）。补丁均为局部摘录，是否执行取决于实际加载路径。

## 历史边界与证据缺口

- 8 篇均为固定快照 `47faf935` 的 **reference_only 历史快照**，仅用于复测；案例中直接运行、打包运行和独立参考精度须分别核对。
- 独立参考全部为 `cpu`；2 条对照均覆盖完整参考序列，但无配对基线吞吐、无端到端 SLA 或正式验收结论；单流中位数为观测记录。
- 厂商栈对 DeepSeek V2 原生识别，但 Qwen3 与 GLM MoE 需补注册/实现；归档补丁不代表完整可用实现，也不提供模型专属 kernel 改写证据。
