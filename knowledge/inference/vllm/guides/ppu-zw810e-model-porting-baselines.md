---
type: Guide
title: PPU-ZW810E vLLM 模型迁移基线（PPU SDK 2.2.0 / vLLM 0.27.0 Port 快照）
description: 汇总 PPU-ZW810E（平头哥 T-Head）8 篇 vLLM 模型迁移 Port 历史快照：常规 BF16 栈（vLLM 0.27.0、torch 2.13.0、镜像 55454f6d）与 AWQ 量化专用镜像（deepseek-v4-flash awq-w8a8、minimax-m3-awq），含启动参数、量化插件配方、CPU 参考 prefix/top5 观测；全部为 reference_only 历史快照，尚未在当前目标机复验。
tags:
- task.migration
- task.validation
- topic.model_serving
- topic.quantization
- topic.deployment
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: port-deepseek-v2-lite-vllm-serving-full-tp1-164929
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/port-deepseek-v2-lite-vllm-serving-full-tp1-164929.md
  locator: vllm/ppu-zw810e/port-deepseek-v2-lite-vllm-serving-full-tp1-164929.md
  role: reference
- key: port-deepseek-v2-lite-vllm-serving-full-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/port-deepseek-v2-lite-vllm-serving-full-tp1.md
  locator: vllm/ppu-zw810e/port-deepseek-v2-lite-vllm-serving-full-tp1.md
  role: reference
- key: port-deepseek-v4-flash-vllm-serving-awq-w8a8-tp8
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/port-deepseek-v4-flash-vllm-serving-awq-w8a8-tp8.md
  locator: vllm/ppu-zw810e/port-deepseek-v4-flash-vllm-serving-awq-w8a8-tp8.md
  role: reference
- key: port-glm-45-air-vllm-serving-full-tp8
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/port-glm-45-air-vllm-serving-full-tp8.md
  locator: vllm/ppu-zw810e/port-glm-45-air-vllm-serving-full-tp8.md
  role: reference
- key: port-minimax-m3-awq-vllm-serving-full-tp8
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/port-minimax-m3-awq-vllm-serving-full-tp8.md
  locator: vllm/ppu-zw810e/port-minimax-m3-awq-vllm-serving-full-tp8.md
  role: reference
- key: port-qwen3-4b-instruct-2507-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/port-qwen3-4b-instruct-2507-vllm-serving-tp1.md
  locator: vllm/ppu-zw810e/port-qwen3-4b-instruct-2507-vllm-serving-tp1.md
  role: reference
- key: port-qwen3-8b-vllm-serving-full-tp1-181526
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/port-qwen3-8b-vllm-serving-full-tp1-181526.md
  locator: vllm/ppu-zw810e/port-qwen3-8b-vllm-serving-full-tp1-181526.md
  role: reference
- key: port-qwen3-8b-vllm-serving-full-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/port-qwen3-8b-vllm-serving-full-tp1.md
  locator: vllm/ppu-zw810e/port-qwen3-8b-vllm-serving-full-tp1.md
  role: reference
aliases:
- PPU
- ZW810E
- T-Head
- 平头哥
- ppu-zw810e-model-porting-baselines
- PPU vLLM port 基线
- ZW810E AWQ vLLM 0.27
platforms:
- ppu-zw810e
vendor: ppu
hardware_binding: vendor_specific
claims:
- id: ppu-port-toolchain-recipes
  kind: doc
  section: 工具链、镜像与量化配方边界
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-vllm-serving-full-tp1-164929
  - port-deepseek-v2-lite-vllm-serving-full-tp1
  - port-deepseek-v4-flash-vllm-serving-awq-w8a8-tp8
  - port-glm-45-air-vllm-serving-full-tp8
  - port-minimax-m3-awq-vllm-serving-full-tp8
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1
  - port-qwen3-8b-vllm-serving-full-tp1-181526
  - port-qwen3-8b-vllm-serving-full-tp1
- id: ppu-port-bf16-matrix
  kind: doc
  section: BF16 全模型迁移矩阵
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-vllm-serving-full-tp1-164929
  - port-deepseek-v2-lite-vllm-serving-full-tp1
  - port-deepseek-v4-flash-vllm-serving-awq-w8a8-tp8
  - port-glm-45-air-vllm-serving-full-tp8
  - port-minimax-m3-awq-vllm-serving-full-tp8
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1
  - port-qwen3-8b-vllm-serving-full-tp1-181526
  - port-qwen3-8b-vllm-serving-full-tp1
- id: ppu-port-awq-recipes
  kind: code
  section: AWQ 量化镜像配方
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
    framework: vllm
  evidence:
  - port-deepseek-v4-flash-vllm-serving-awq-w8a8-tp8
  - port-minimax-m3-awq-vllm-serving-full-tp8
- id: ppu-port-precision-observations
  kind: doc
  section: 精度对照与判定口径
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-vllm-serving-full-tp1-164929
  - port-deepseek-v2-lite-vllm-serving-full-tp1
  - port-deepseek-v4-flash-vllm-serving-awq-w8a8-tp8
  - port-glm-45-air-vllm-serving-full-tp8
  - port-minimax-m3-awq-vllm-serving-full-tp8
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1
  - port-qwen3-8b-vllm-serving-full-tp1-181526
  - port-qwen3-8b-vllm-serving-full-tp1
- id: ppu-port-gaps
  kind: doc
  section: 复测缺口
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-vllm-serving-full-tp1-164929
  - port-deepseek-v2-lite-vllm-serving-full-tp1
  - port-deepseek-v4-flash-vllm-serving-awq-w8a8-tp8
  - port-glm-45-air-vllm-serving-full-tp8
  - port-minimax-m3-awq-vllm-serving-full-tp8
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1
  - port-qwen3-8b-vllm-serving-full-tp1-181526
  - port-qwen3-8b-vllm-serving-full-tp1
gaps:
- 全部 8 篇为 reference_only 历史 Port 快照，尚未在当前目标机独立复验；直接运行、打包运行与独立参考精度须分别核对。
- 常规 BF16 模型使用已有模型类与厂商设备插件，无模型专属内核改写证据；前缀/Top-5 仅覆盖每例 2 条提示。
- 两个 AWQ 量化配方（ppu_bf16_wo_a、ppu_deep_gemm、INT4 模块/启动钩子、W4A16 解包）需在目标机重验；通用 BF16 镜像不能替代。
- 量化案例各有 1/2 条对照未覆盖完整参考长度（前缀 1、8 或 3、8）；镜像摘要仅标识配置，常规 BF16 记录依赖清单字段不完整。
- device_sdk PPU SDK 2.2.0-663c22 / driver T-Head PPU 1.4.0-5d1e31 / Transformers 5.14.1 仅在量化记录中完整给出；缺少长上下文、吞吐与显存验证。
---

# PPU-ZW810E vLLM 模型迁移基线

> 边界声明：本卡整理 8 篇 reference_only 历史 Port 快照（源快照 `wopeizl/knowledge@47faf935`），仅用于复测，尚未在当前目标机复验。案例中直接运行、打包运行和独立参考精度须分别核对；前缀与 Top-5 数字按原始请求顺序列出，是观测值，不是验收结论。

## 工具链、镜像与量化配方边界

- SDK 2.2.0 的常规 BF16 服务与带量化插件的专用镜像分开记录；复查时先核对量化格式、加载入口和设备数，随后检查相同解码设置的原始响应。
- 常规 BF16 栈：`vLLM 0.27.0`、Python 3.12.3、`torch 2.13.0`，镜像前缀 `sha256:55454f6df5e6…`；`port-qwen3-4b-instruct-2507` 记录为 `vllm 0.27.0+v0.1.0.ppu2.2.0` 与 `torch 2.13.0+v0.1.0.ppu2.2.0`，Transformers 5.14.1。
- 量化专用镜像：`sha256:a57fe7cc8061…`（deepseek-v4-flash AWQ-W8A8 TP8）与 `sha256:80d56b885af4…`（minimax-m3-awq TP8）。两例环境给出 `device_sdk PPU SDK 2.2.0-663c22`、`driver T-Head PPU 1.4.0-5d1e31 (PPU-SMI 1.13)`、Python 3.12.3、torch 2.13.0、Transformers 5.14.1、vLLM 0.27.0。
- 通用 BF16 镜像不能替代量化配方：`deepseek-v4-flash` 依赖 `ppu_bf16_wo_a` 插件与 `ppu_deep_gemm` 专家后端，`minimax-m3-awq` 依赖 INT4 模块与 Python 启动钩子；复查须同时检查插件加载与量化模型标识。
- 迁移边界：常规 BF16 模型使用已有模型类加载完整权重，沿用厂商设备插件；迁移检查集中在模型路径、设备映射与服务限制，归档没有提供这些模型专属内核改写的证据（量化/插件例外见下表与“AWQ 量化镜像配方”）。
- 共同请求口径：每例 2 条对照（普通/流式提示），从第一个 token 起逐位比较，首次不等停止累计前缀；首步 Top-5 取参考与目标集合交集大小；独立参考为 CPU（`cpu-fp32`/`cpu-bf16`）；下载版本与启动选项见下表和源文档。

## BF16 全模型迁移矩阵

| 案例（源 key） | 模型/架构 | 并行/上下文与关键启动选项 | 参考与精度观测 | 镜像/下载版本 |
|---|---|---|---|---|
| `port-deepseek-v2-lite-vllm-serving-full-tp1-164929`、`port-deepseek-v2-lite-vllm-serving-full-tp1` | DeepseekV2ForCausalLM · bf16 | TP1；ctx 4096；eager；`--trust-remote-code`；两篇为同配置不同批次记录 | cpu-bf16；2/2 全覆盖；前缀 4、4；Top-5 5、5 | 55454f6d… / d174ca84ff4d |
| `port-glm-45-air-vllm-serving-full-tp8` | Glm4MoeForCausalLM · bf16 | TP8；ctx 4096；eager；`--trust-remote-code` | cpu-fp32；2/2 全覆盖；前缀 4、4；Top-5 5、5 | 55454f6d… / 0876fc4bacf0 |
| `port-qwen3-4b-instruct-2507-vllm-serving-tp1` | Qwen3ForCausalLM · bfloat16 | TP1；ctx 4096；eager；`--trust-remote-code` | cpu-fp32；2/2 全覆盖；前缀 4、4；Top-5 5、5 | 55454f6d… / 2de2439ea21b |
| `port-qwen3-8b-vllm-serving-full-tp1-181526`、`port-qwen3-8b-vllm-serving-full-tp1` | Qwen3ForCausalLM · bf16 | TP1；ctx 4096；eager；`--trust-remote-code`；两篇为同配置不同批次记录 | cpu-fp32；2/2 全覆盖；前缀 4、4；Top-5 5、5 | 55454f6d… / 26028140be3e |
| `port-deepseek-v4-flash-vllm-serving-awq-w8a8-tp8` | DeepseekV4ForCausalLM · bfloat16 · awq-w8a8 | TP8；ctx 8192；seqs 4；batched 2048；mem 0.80；eager；前缀缓存关；`--block-size 256`、`--kv-cache-dtype fp8`、`--tokenizer-mode deepseek_v4`、`--trust-remote-code` | cpu-bf16；前缀 1、8；Top-5 5、4；1 条未覆盖完整参考长度，按原前缀门槛通过 | a57fe7cc… / fd2806572dfa |
| `port-minimax-m3-awq-vllm-serving-full-tp8` | MiniMaxM3SparseForConditionalGeneration · int4-awq | TP8；ctx 4096；eager；`--block-size 128` | cpu-bf16；前缀 3、8；Top-5 4、5；1 条未覆盖完整参考长度，按原前缀门槛通过 | 80d56b88… / 05ced1e9ca71 |

## AWQ 量化镜像配方

- DeepSeek-V4-Flash AWQ-W8A8（TP8，`--block-size 256`）：`ppu_bf16_wo_a` 插件把输出投影的 BF16 `wo_a` 路径改为逆 RoPE 加分组 bmm，以匹配 FlexSMQ AWQ-W8A8 的布局；专家后端选择 `ppu_deep_gemm`，关闭前缀缓存。复查时同时检查插件加载与量化模型标识，通用 BF16 镜像不能替代该配方。
- 补丁局部逻辑 `inverse_rope(layer, output, positions)`：厂商 primitive 会原地更新输入，模型可能传入带填充注意力工作区的切片，因此先 `output.clone(memory_format=torch.contiguous_format)` 得到自有连续张量，再调用 `ops.rotary_embedding(positions, rotated, None, layer.head_dim, layer.rotary_emb.cos_sin_cache, is_neox=False, rope_dim_offset=layer.nope_head_dim, inverse=True)`。
- MiniMax-M3 AWQ（TP8，`--block-size 128`）：镜像安装 INT4 模块与 Python 启动钩子，让线性层与 MoE 共用 W4A16 解包路径；核对量化权重、专家 scale 和反量化输出，再对照 CPU BF16 参考。
- 两个量化案例的 2 条对照中各有 1 条未覆盖完整参考长度（DeepSeek-V4-Flash 前缀 1、8；MiniMax-M3 前缀 3、8），原记录按原前缀门槛通过；Top-5 重合分别 5、4，不是完整序列一致性结论。

## 精度对照与判定口径

- 判定方法：从第一个 token 起逐位比较，首次不等停止累计前缀；首步 Top-5 取两个集合交集大小；无阈值批次只列观测；参考为 CPU fp32/bf16（本卡无跨目标参考）。
- 逐例摘要：deepseek-v2-lite 两篇均 cpu-bf16、2/2 全覆盖、前缀 4、4、Top-5 5、5；glm-45-air cpu-fp32、2/2、4、4、5、5；qwen3-4b-instruct-2507 cpu-fp32、2/2、4、4、5、5；qwen3-8b 两篇 cpu-fp32、2/2、4、4、5、5；deepseek-v4-flash cpu-bf16、前缀 1、8、Top-5 5、4、1 条未覆盖完整参考；minimax-m3-awq cpu-bf16、前缀 3、8、Top-5 4、5、1 条未覆盖完整参考。
- 直接运行与打包运行：各例直接/打包记录均给出相同的最短匹配前缀（源文档给出成对观测）；原始请求 token、reference/target top-5、common_prefix 与 top5_overlap 数组见各源文档。`deepseek-v2-lite` 与 `qwen3-8b` 的 `-164929`/`-181526` 后缀篇与无后缀篇除标题/缩进外同配置，仍须作为独立记录分别核对。
- `minimax-m3-awq` 的启动选项未列出 `--trust-remote-code`，而 `deepseek-v4-flash` 显式列出；复查时按各源文档的显式选项 JSON 重放，不补默认值。

## 复测缺口

- 全部 8 篇为 reference_only 历史快照，尚未在当前目标机复验；直接运行、打包运行与独立参考精度须分别核对，镜像摘要仅标识配置。
- 常规 BF16 模型只使用已有模型类与厂商设备插件，归档未提供模型专属内核改写证据；不能把这些记录当作融合算子或性能结论。
- 两个量化配方的插件加载顺序、量化格式标识、专家后端（`ppu_deep_gemm`）、`ppu_bf16_wo_a` 的逆 RoPE/分组 bmm 与 W4A16 解包路径须在目标机重验；通用 BF16 镜像不能替代。
- 量化案例各有 1/2 条对照未覆盖完整参考长度；所有前缀/Top-5 只覆盖 2 条提示；缺少当前机器的长上下文、吞吐、显存与稳定性验证。
- `device_sdk PPU SDK 2.2.0-663c22` / driver `T-Head PPU 1.4.0-5d1e31` / Transformers 5.14.1 等版本仅在两篇量化记录中完整给出；常规 BF16 记录的依赖字段不完整（如仅 framework/vllm/python/torch），复测需补齐运行时清单。
