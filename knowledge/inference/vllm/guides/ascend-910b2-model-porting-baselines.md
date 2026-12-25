---
type: Guide
title: Ascend 910B2 vLLM 模型迁移基线（13 个 Port 快照：vLLM 0.30.0/0.34.0、TP1/TP8）
description: 汇总 Ascend 910B2 上 13 个 vLLM-Ascend 模型 Port 历史快照（bloomz-3b、deepseek-v2-lite、falcon3-7b、gemma-2-9b、glm-53-flash、granite-3.3-8b、minimax-m3、mistral-7b-v0.2、olmo-2-1b、qwen3-4b、qwen4-35b-a3b、smollm2-1.7b、yi-1.5-9b）：记录 vLLM 0.30.0/0.34.0、CANN 9.2.0、torch 2.10.0+cpu/2.13.0+cpu、TP1/TP8、下载版本、镜像 SHA-256、直接/打包前缀与 Top-5 重合、CPU/PPU 独立参考边界及特殊模型补丁；全部 reference_only 历史记录。
tags:
- task.migration
- task.validation
- topic.model_serving
- topic.deployment
- topic.tooling
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: port-bloomz-3b-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/port-bloomz-3b-vllm-serving-tp1.md
  locator: vllm/ascend-910b2/port-bloomz-3b-vllm-serving-tp1.md
  role: reference
- key: port-deepseek-v2-lite-vllm-serving-full-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/port-deepseek-v2-lite-vllm-serving-full-tp1.md
  locator: vllm/ascend-910b2/port-deepseek-v2-lite-vllm-serving-full-tp1.md
  role: reference
- key: port-falcon3-7b-instruct-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/port-falcon3-7b-instruct-vllm-serving-tp1.md
  locator: vllm/ascend-910b2/port-falcon3-7b-instruct-vllm-serving-tp1.md
  role: reference
- key: port-gemma-2-9b-it-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/port-gemma-2-9b-it-vllm-serving-tp1.md
  locator: vllm/ascend-910b2/port-gemma-2-9b-it-vllm-serving-tp1.md
  role: reference
- key: port-glm-53-flash-vllm-serving-full-tp8
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/port-glm-53-flash-vllm-serving-full-tp8.md
  locator: vllm/ascend-910b2/port-glm-53-flash-vllm-serving-full-tp8.md
  role: reference
- key: port-granite-3-3-8b-instruct-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/port-granite-3-3-8b-instruct-vllm-serving-tp1.md
  locator: vllm/ascend-910b2/port-granite-3-3-8b-instruct-vllm-serving-tp1.md
  role: reference
- key: port-minimax-m3-vllm-serving-full-tp8-beacon
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/port-minimax-m3-vllm-serving-full-tp8-beacon.md
  locator: vllm/ascend-910b2/port-minimax-m3-vllm-serving-full-tp8-beacon.md
  role: reference
- key: port-mistral-7b-instruct-v0-2-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/port-mistral-7b-instruct-v0-2-vllm-serving-tp1.md
  locator: vllm/ascend-910b2/port-mistral-7b-instruct-v0-2-vllm-serving-tp1.md
  role: reference
- key: port-olmo-2-0425-1b-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/port-olmo-2-0425-1b-vllm-serving-tp1.md
  locator: vllm/ascend-910b2/port-olmo-2-0425-1b-vllm-serving-tp1.md
  role: reference
- key: port-qwen3-4b-instruct-2507-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/port-qwen3-4b-instruct-2507-vllm-serving-tp1.md
  locator: vllm/ascend-910b2/port-qwen3-4b-instruct-2507-vllm-serving-tp1.md
  role: reference
- key: port-qwen4-35b-a3b-vllm-serving-full-tp8
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/port-qwen4-35b-a3b-vllm-serving-full-tp8.md
  locator: vllm/ascend-910b2/port-qwen4-35b-a3b-vllm-serving-full-tp8.md
  role: reference
- key: port-smollm2-1-7b-instruct-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/port-smollm2-1-7b-instruct-vllm-serving-tp1.md
  locator: vllm/ascend-910b2/port-smollm2-1-7b-instruct-vllm-serving-tp1.md
  role: reference
- key: port-yi-1-5-9b-chat-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/port-yi-1-5-9b-chat-vllm-serving-tp1.md
  locator: vllm/ascend-910b2/port-yi-1-5-9b-chat-vllm-serving-tp1.md
  role: reference
platforms:
- ascend-910b2
vendor: ascend
hardware_binding: vendor_specific
aliases:
- Ascend 910B2
- 910B2
- 昇腾
- vLLM-Ascend
- vLLM 0.30.0
- vLLM 0.34.0
- 模型迁移
- Port 快照
- bloomz-3b
- deepseek-v2-lite
- falcon3-7b
- gemma-2-9b
- glm-53-flash
- granite-3.3-8b
- minimax-m3
- mistral-7b
- olmo-2-1b
- qwen3-4b
- qwen4-35b-a3b
- smollm2-1.7b
- yi-1.5-9b
claims:
- id: port-matrix-vllm030-tp1
  kind: doc
  section: vLLM 0.30.0 TP1 迁移基线
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - port-bloomz-3b-vllm-serving-tp1
  - port-falcon3-7b-instruct-vllm-serving-tp1
  - port-gemma-2-9b-it-vllm-serving-tp1
  - port-granite-3-3-8b-instruct-vllm-serving-tp1
  - port-mistral-7b-instruct-v0-2-vllm-serving-tp1
  - port-olmo-2-0425-1b-vllm-serving-tp1
  - port-smollm2-1-7b-instruct-vllm-serving-tp1
  - port-yi-1-5-9b-chat-vllm-serving-tp1
  note: 8 个 vLLM 0.30.0 TP1 模型（bloomz-3b/BloomForCausalLM、falcon3-7b/LlamaForCausalLM、gemma-2-9b/Gemma2ForCausalLM、granite-3.3-8b/GraniteForCausalLM、mistral-7b-v0.2/MistralForCausalLM、olmo-2-1b/Olmo2ForCausalLM、smollm2-1.7b/LlamaForCausalLM、yi-1.5-9b/LlamaForCausalLM）均 bf16、强制 eager、--trust-remote-code，上下文 bloomz 为 2048、其余 4096；环境 python 3.12.13、CANN 9.2.0、vllm_ascend 0.30.0rc2、torch 2.10.0+cpu、transformers 5.14.1，镜像 local_id 4b156898.../base 4d683043...。下载版本依次 41885abb5b9c、036355693148、bf37eab02659、b55cb306d661、c5fedfdb771b、b0a5544bc8e6、f53636d9e1fe、c5a98de66997；直接/打包最短匹配前缀均为 2、3、4、4、4、4、3、4 token。独立参考均 cpu-fp32，2 条前缀与 Top-5 重合为 1,2/5,5（bloomz，2 条未覆盖完整参考）、3,4/5,5（falcon3，1 条未完整）、4,4/5,5（gemma2、mistral、olmo、yi，2/2 完整）、4,4/5,4（granite，2/2 完整）、2,4/5,5（smollm2，1 条未完整）。
- id: port-matrix-vllm034
  kind: doc
  section: vLLM 0.34.0 TP1/TP8 迁移基线
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - port-deepseek-v2-lite-vllm-serving-full-tp1
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1
  - port-glm-53-flash-vllm-serving-full-tp8
  - port-minimax-m3-vllm-serving-full-tp8-beacon
  - port-qwen4-35b-a3b-vllm-serving-full-tp8
  note: 5 个 vLLM 0.34.0 模型：deepseek-v2-lite（DeepseekV2ForCausalLM，bf16，TP1，4096，dl d174ca84ff4d，镜像 08eb35d2...，cpu-bf16 参考 4,4/5,5，2/2 完整）、qwen3-4b-instruct-2507（Qwen3ForCausalLM，bf16，TP1，4096，dl 2de2439ea21b，环境含 CANN 9.2.0/vllm_ascend 0.30.0rc2/torch 2.13.0+cpu/transformers 5.19.0，镜像 b39b4a90...，cpu-fp32 参考 4,4/5,5，2/2 完整）；glm-53-flash（Glm5NextForConditionalGeneration，bf16·w8a8，TP8，ctx 2048/序列上限 8/显存 0.98，dl 6df7a9b0309e，镜像 1501b4c6.../base b39b4a90...，torch 2.13.0+cpu，cpu-fp32-w8a8 参考 4,4/5,4，2/2 完整，八卡补验尚缺）；minimax-m3（MiniMaxM3SparseForCausalLM，bfloat16·int4-awq，TP8，2048/序列上限 8/0.98，dl 05ced1e9ca71，镜像 29fb2d31.../base 08eb35d2...，独立 ppu-zw810e 参考 8,8/3,5，2/2 完整，八卡补验尚缺）；qwen4-35b-a3b（Qwen4ExpForConditionalGeneration，bf16，TP8，4096，dl be841953a262，镜像 1501b4c6.../base b39b4a90...，仅服务探针 HTTP 200，无独立参考，Transformers 5.26.0、hf-overrides Qwen4Moe→Qwen4Exp、language_model_only）。
- id: independent-reference-and-direct-packed
  kind: doc
  section: 独立参考、直接与打包核对
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - port-bloomz-3b-vllm-serving-tp1
  - port-deepseek-v2-lite-vllm-serving-full-tp1
  - port-glm-53-flash-vllm-serving-full-tp8
  - port-minimax-m3-vllm-serving-full-tp8-beacon
  - port-qwen4-35b-a3b-vllm-serving-full-tp8
  note: 从第一个 token 起逐位比较，首次不等即停止累计前缀（common_prefix）；首步 Top-5 取两个集合交集大小（top5_overlap）。直接与打包模式各验一次；复核时最短公共前缀门槛为 1 token，未覆盖完整参考长度的批次按原前缀门槛通过并如实标注。独立参考 dtype 因模型而异：deepseek-v2-lite 为 cpu-bf16，glm-53-flash 为 cpu-fp32-w8a8，minimax-m3 为 ppu-zw810e（首步 Top-5 重合 3 与 5），其余为 cpu-fp32。qwen4-35b-a3b 无独立参考，服务 HTTP 200 不能推导模型精度；普通/流式响应成功只证明服务路径。
- id: special-model-paths
  kind: doc
  section: 特殊模型路径与边界条件
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - port-bloomz-3b-vllm-serving-tp1
  - port-glm-53-flash-vllm-serving-full-tp8
  - port-minimax-m3-vllm-serving-full-tp8-beacon
  - port-qwen4-35b-a3b-vllm-serving-full-tp8
  - port-deepseek-v2-lite-vllm-serving-full-tp1
  note: vLLM 0.30.0 镜像需补齐 build 1.2.2.post1 并检查 pyproject_hooks 可导入，模型走已有 vLLM-Ascend 实现，复查先排除构建依赖问题。glm-53-flash 保持 W8A8 权重并限制文本路径，镜像固定 Transformers 5.26.0 与 kernels 0.19.1、运行时在目标机重建编译缓存，使用 cpu-fp32-w8a8 参考。minimax-m3 先补 W4A16 权重加载与索引，再用 torch 解包 INT4 线性层与 MoE；右移改用标量，专家 scale 按 N 维在前解释；路由器缺少 topk_sigmoid 时走 torch 并按 FusedExpertsResult.routed_out 交回结果；核对专家维度后与独立 PPU 参考比对。qwen4-35b-a3b 用 mp 执行器、--model-impl vllm、hf-overrides 映射与 language_model_only，独立设置扩展/Triton/Inductor 缓存并重编；文本服务已响应不能确认全模型数值一致。deepseek-v2-lite 与 qwen3-4b 沿用已有模型类加载完整权重，归档无模型专属内核改写证据。
- id: port-history-boundary
  kind: doc
  section: 历史边界与复测条件
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - port-bloomz-3b-vllm-serving-tp1
  - port-glm-53-flash-vllm-serving-full-tp8
  - port-minimax-m3-vllm-serving-full-tp8-beacon
  - port-qwen4-35b-a3b-vllm-serving-full-tp8
  note: 全部 13 篇为 reference_only 历史 Port 快照；下载版本、镜像 SHA-256、运行环境与固定提示需一并核对后再复用参数；八卡补验尚缺与无独立参考的条目不得写成精度验收通过。
gaps:
- 13 篇来源均为固定快照 47faf9358036fd01524cb544ad00fd7fec2eb6c1 中的 reference_only 历史 Port 记录，未在当前 Ascend 910B2 目标机独立复验。
- glm-53-flash 与 minimax-m3 标注八卡补验尚缺、原验收范围不变；qwen4-35b-a3b 仅验证服务 HTTP 200，独立模型精度未确认。
- 独立参考阈值与 common_prefix/Top-5 观测仅适用于原固定提示、下载版本与镜像；服务普通/流式响应成功只证明服务路径，缺参考时不能填写精度通过。
- 多数 vLLM 0.30.0 模型依赖镜像补齐 build 1.2.2.post1 并检查 pyproject_hooks 可导入；未列出的启动默认值需按运行环境核查。
---
# Ascend 910B2 vLLM 模型迁移基线（13 个 Port 快照：vLLM 0.30.0/0.34.0、TP1/TP8）

本卡汇总 13 篇 Ascend 910B2 vLLM-Ascend 模型 Port 历史快照，记录运行栈、镜像、下载版本、启动参数、直接/打包生成前缀与独立参考核对。全部内容来自固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1`，为 `reference_only` 历史资料，未在当前目标机独立复验。

## vLLM 0.30.0 TP1 迁移基线

公共运行环境：vLLM 0.30.0、python 3.12.13、CANN 9.2.0、vllm_ascend 0.30.0rc2、torch 2.10.0+cpu、transformers 5.14.1；镜像 `local_id sha256:4b1568985d4579a6b08967701d380491deeb6dd0748b623bdaeaefa65351855b`、`base_local_id sha256:4d683043e4bdb7056bf69c2064acbd535d7c9587ccf76c14f70c467e4c24e823`。启动选项均为 `--trust-remote-code --dtype bfloat16 --enforce-eager --max-model-len 2048/4096`（bloomz 为 2048，其余 4096）。镜像需补齐 build 1.2.2.post1 并检查 pyproject_hooks 可导入；模型走已有 vLLM-Ascend 实现，复查先排除构建依赖问题再比较生成前缀。

| 模型 | 架构类 | 下载版本 | 直接/打包前缀 | 独立参考（cpu-fp32）前缀与 Top-5 |
|---|---|---|---|---|
| bloomz-3b | BloomForCausalLM | 41885abb5b9c | 2 / 2 token | 前缀 1、2；Top-5 5、5；2 条未覆盖完整参考长度，按原前缀门槛通过 |
| falcon3-7b-instruct | LlamaForCausalLM | 036355693148 | 3 / 3 | 前缀 3、4；Top-5 5、5；1 条未覆盖完整参考长度 |
| gemma-2-9b-it | Gemma2ForCausalLM | bf37eab02659 | 4 / 4 | 前缀 4、4；Top-5 5、5；2/2 完整 |
| granite-3.3-8b-instruct | GraniteForCausalLM | b55cb306d661 | 4 / 4 | 前缀 4、4；Top-5 5、4；2/2 完整 |
| mistral-7b-instruct-v0.2 | MistralForCausalLM | c5fedfdb771b | 4 / 4 | 前缀 4、4；Top-5 5、5；2/2 完整 |
| olmo-2-0425-1b | Olmo2ForCausalLM | b0a5544bc8e6 | 4 / 4 | 前缀 4、4；Top-5 5、5；2/2 完整 |
| smollm2-1.7b-instruct | LlamaForCausalLM | f53636d9e1fe | 3 / 3 | 前缀 2、4；Top-5 5、5；1 条未覆盖完整参考长度 |
| yi-1.5-9b-chat | LlamaForCausalLM | c5a98de66997 | 4 / 4 | 前缀 4、4；Top-5 5、5；2/2 完整 |

## vLLM 0.34.0 TP1/TP8 迁移基线

| 模型 | 配置与运行环境 | 下载版本与镜像 | 参考与观测 |
|---|---|---|---|
| deepseek-v2-lite | DeepseekV2ForCausalLM，bf16，TP1，4096，eager；vLLM 0.34.0、python 3.12.13、torch 2.10.0+cpu | `d174ca84ff4d`；镜像 `08eb35d2d40aea40f1a473f71c372be2fd1e4d66d240a59b948b9cb00ab03e02` | 直接/打包前缀 4/4；独立参考 cpu-bf16 前缀 4、4、Top-5 5、5，2/2 完整；沿用已有模型类与厂商设备插件，无模型专属内核改写证据 |
| qwen3-4b-instruct-2507 | Qwen3ForCausalLM，bf16，TP1，4096，eager；vLLM 0.34.0、python 3.12.13、CANN 9.2.0、vllm_ascend 0.30.0rc2、torch 2.13.0+cpu、transformers 5.19.0 | `2de2439ea21b`；镜像 `b39b4a905a087f5cd4fdbb391b21540ed2c50c21c9a744a621aedc0e1f40b880` | 直接/打包前缀 4/4；独立参考 cpu-fp32 前缀 4、4、Top-5 5、5，2/2 完整 |
| glm-53-flash | Glm5NextForConditionalGeneration，bf16·w8a8，TP8，ctx 2048，max-num-seqs 8，gpu-mem 0.98，eager；vLLM 0.34.0、python 3.12.13、torch 2.13.0+cpu | `6df7a9b0309e`；镜像 `1501b4c60299c8e45946cb06046d3e77ca0d7381c7100159023a68238546fd00` / base `b39b4a905a087f5cd4fdbb391b21540ed2c50c21c9a744a621aedc0e1f40b880` | 八卡补验尚缺，原验收范围不变；独立参考 cpu-fp32-w8a8 前缀 4、4、Top-5 5、4，2/2 完整；镜像固定 Transformers 5.26.0 与 kernels 0.19.1，运行时目标机重建编译缓存 |
| minimax-m3 | MiniMaxM3SparseForCausalLM，bfloat16·int4-awq，TP8，ctx 2048，max-num-seqs 8，gpu-mem 0.98，eager；vLLM 0.34.0、python 3.12.13、torch 2.13.0+cpu | `05ced1e9ca71`；镜像 `29fb2d315eff8453d94ecb0e1a00068b1c43b5b6e5e51c2438feceaa679486e3` / base `08eb35d2d40aea40f1a473f71c372be2fd1e4d66d240a59b948b9cb00ab03e02` | 八卡补验尚缺；独立参考 ppu-zw810e 前缀 8、8、Top-5 3、5，2/2 完整；W4A16 加载与索引、torch 解包 INT4 线性层/MoE，右移改标量，专家 scale 按 N 维在前解释，缺 topk_sigmoid 时走 torch 并按 FusedExpertsResult.routed_out 交回 |
| qwen4-35b-a3b | Qwen4ExpForConditionalGeneration，bf16，TP8，4096，eager，mp 执行器、--model-impl vllm；vLLM 0.34.0、python 3.12.13、torch 2.13.0+cpu | `be841953a262`；镜像 `1501b4c60299c8e45946cb06046d3e77ca0d7381c7100159023a68238546fd00` / base `b39b4a905a087f5cd4fdbb391b21540ed2c50c21c9a744a621aedc0e1f40b880` | 仅验证服务（健康、就绪、模型枚举、普通/流式请求通过，文本响应如 " Paris. The capital of France is not" 与 " Jupiter. It is a gas giant,"）；无独立参考，模型精度未确认；Transformers 5.26.0、探测 qwen4_moe、独立扩展/Triton/Inductor 缓存并在目标卡重编，hf-overrides 将 Qwen4Moe 映射到 Qwen4Exp 并启用 language_model_only 与匹配分词器目录 |

## 独立参考、直接与打包核对

- 从第一个 token 起逐位比较，首次不等即停止累计前缀（`common_prefix`）；首步 Top-5 取两个集合的交集大小（`top5_overlap`）；直接复核与打包复核的最短公共前缀门槛为 1 token，未覆盖完整参考长度的批次按原前缀门槛通过并如实标注。
- 独立参考 dtype 因模型而异：deepseek-v2-lite 为 `cpu-bf16`，glm-53-flash 为 `cpu-fp32-w8a8`，minimax-m3 为 `ppu-zw810e`（首步 Top-5 重合 3 与 5），其余为 `cpu-fp32`。没有给出阈值或参考的批次只列观测，不填写精度通过。
- 服务普通/流式响应成功只证明服务路径；`qwen4-35b-a3b` 仅服务验证，不能由此确认全模型数值一致。直接与打包结果均需分别记录，不能用单次结果替代。

## 特殊模型路径与边界条件

- **构建依赖**：vLLM 0.30.0 系列多数镜像需补齐 build 1.2.2.post1 并检查 `pyproject_hooks` 可导入；复查先排除构建依赖问题，再对固定提示比较生成前缀。
- **量化/混合精度模型**：glm-53-flash 保持 W8A8 权重并限制在文本路径，使用对应 CPU FP32 W8A8 参考；minimax-m3 先补 W4A16 权重加载与索引，再用 torch 解包 INT4 线性层和 MoE，右移改用标量、专家 scale 按 N 维在前解释，路由器缺 `topk_sigmoid` 时走 torch 并按 `FusedExpertsResult.routed_out` 交回结果，核对专家维度后再与独立 PPU 参考比对。
- **全量服务与精度边界**：qwen4-35b-a3b 用 `--distributed-executor-backend mp`、`--model-impl vllm`、`--hf-overrides`（Qwen4MoeForConditionalGeneration→Qwen4ExpForConditionalGeneration）与 `language_model_only`，需指定匹配分词器目录；文本服务已响应不能确认全模型数值一致。deepseek-v2-lite 与 qwen3-4b 沿用已有模型类加载完整权重，归档没有模型专属内核改写证据。
- **TP8 配置**：glm-53-flash 与 minimax-m3 使用 `--tensor-parallel-size 8 --max-num-seqs 8 --gpu-memory-utilization 0.98 --max-model-len 2048`；两篇都标注八卡补验尚缺、原验收范围保持不变。

## 历史边界与复测条件

- 13 篇来源均为 `reference_only` 历史 Port 快照，未在当前 Ascend 910B2 目标机独立复验；复用启动参数前须同时核对模型、并行度、显存、下载版本、镜像 SHA-256 与运行环境（CANN/vllm_ascend/torch/transformers）。
- 独立参考的 common_prefix/Top-5 观测只适用于原固定提示与种子；八卡补验尚缺（glm-53-flash、minimax-m3）与无独立参考（qwen4-35b-a3b）的条目不得写成精度验收通过。
