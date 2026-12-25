---
type: Guide
title: Biren BR106M vLLM 模型迁移基线（BirenSUPA 1.10 / vLLM 0.16.0 Port 与 Beacon 快照）
description: 汇总 Biren BR106M（壁仞，BirenSUPA 1.10）25 篇 vLLM 0.16.0 Port/Beacon 历史快照：base/selfbuilt/beacon 镜像族、各模型补丁与 CPU 参考 prefix/top5 观测；2 篇 Beacon 仅原生路径、未绑定补丁、不含独立精度或双模式交付判定；全部为 reference_only 快照。
tags:
- task.migration
- task.validation
- topic.model_serving
- topic.deployment
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: beacon-qwen3-4b
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/beacon-qwen3-4b.md
  locator: vllm/biren-br106m/beacon-qwen3-4b.md
  role: reference
- key: beacon-qwen4-35b-a3b
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/beacon-qwen4-35b-a3b.md
  locator: vllm/biren-br106m/beacon-qwen4-35b-a3b.md
  role: reference
- key: port-deepseek-v2-lite-vllm-model-service-tp2-selfbuilt
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-deepseek-v2-lite-vllm-model-service-tp2-selfbuilt.md
  locator: vllm/biren-br106m/port-deepseek-v2-lite-vllm-model-service-tp2-selfbuilt.md
  role: reference
- key: port-deepseek-v2-lite-vllm-model-service-tp2
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-deepseek-v2-lite-vllm-model-service-tp2.md
  locator: vllm/biren-br106m/port-deepseek-v2-lite-vllm-model-service-tp2.md
  role: reference
- key: port-glm-4-9b-0414-vllm-model-service-tp1-selfbuilt
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-glm-4-9b-0414-vllm-model-service-tp1-selfbuilt.md
  locator: vllm/biren-br106m/port-glm-4-9b-0414-vllm-model-service-tp1-selfbuilt.md
  role: reference
- key: port-glm-4-9b-0414-vllm-model-service-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-glm-4-9b-0414-vllm-model-service-tp1.md
  locator: vllm/biren-br106m/port-glm-4-9b-0414-vllm-model-service-tp1.md
  role: reference
- key: port-internlm2-7b-vllm-model-parity-tp1-19470d7
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-internlm2-7b-vllm-model-parity-tp1-19470d7.md
  locator: vllm/biren-br106m/port-internlm2-7b-vllm-model-parity-tp1-19470d7.md
  role: reference
- key: port-internlm2-7b-vllm-model-parity-tp1-selfbuilt
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-internlm2-7b-vllm-model-parity-tp1-selfbuilt.md
  locator: vllm/biren-br106m/port-internlm2-7b-vllm-model-parity-tp1-selfbuilt.md
  role: reference
- key: port-internlm2-7b-vllm-model-parity-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-internlm2-7b-vllm-model-parity-tp1.md
  locator: vllm/biren-br106m/port-internlm2-7b-vllm-model-parity-tp1.md
  role: reference
- key: port-llama-3-1-8b-instruct-vllm-serving-tp1-19470d7
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-llama-3-1-8b-instruct-vllm-serving-tp1-19470d7.md
  locator: vllm/biren-br106m/port-llama-3-1-8b-instruct-vllm-serving-tp1-19470d7.md
  role: reference
- key: port-llama-3-1-8b-instruct-vllm-serving-tp1-selfbuilt
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-llama-3-1-8b-instruct-vllm-serving-tp1-selfbuilt.md
  locator: vllm/biren-br106m/port-llama-3-1-8b-instruct-vllm-serving-tp1-selfbuilt.md
  role: reference
- key: port-llama-3-1-8b-instruct-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-llama-3-1-8b-instruct-vllm-serving-tp1.md
  locator: vllm/biren-br106m/port-llama-3-1-8b-instruct-vllm-serving-tp1.md
  role: reference
- key: port-qwen2-5-7b-instruct-1m-vllm-serving-tp1-19470d7
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-qwen2-5-7b-instruct-1m-vllm-serving-tp1-19470d7.md
  locator: vllm/biren-br106m/port-qwen2-5-7b-instruct-1m-vllm-serving-tp1-19470d7.md
  role: reference
- key: port-qwen2-5-7b-instruct-1m-vllm-serving-tp1-selfbuilt
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-qwen2-5-7b-instruct-1m-vllm-serving-tp1-selfbuilt.md
  locator: vllm/biren-br106m/port-qwen2-5-7b-instruct-1m-vllm-serving-tp1-selfbuilt.md
  role: reference
- key: port-qwen2-5-7b-instruct-1m-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-qwen2-5-7b-instruct-1m-vllm-serving-tp1.md
  locator: vllm/biren-br106m/port-qwen2-5-7b-instruct-1m-vllm-serving-tp1.md
  role: reference
- key: port-qwen3-4b-instruct-2507-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-qwen3-4b-instruct-2507-vllm-serving-tp1.md
  locator: vllm/biren-br106m/port-qwen3-4b-instruct-2507-vllm-serving-tp1.md
  role: reference
- key: port-qwen3-4b-vllm-model-parity-tp1-selfbuilt
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-qwen3-4b-vllm-model-parity-tp1-selfbuilt.md
  locator: vllm/biren-br106m/port-qwen3-4b-vllm-model-parity-tp1-selfbuilt.md
  role: reference
- key: port-qwen3-4b-vllm-model-parity-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-qwen3-4b-vllm-model-parity-tp1.md
  locator: vllm/biren-br106m/port-qwen3-4b-vllm-model-parity-tp1.md
  role: reference
- key: port-qwen3-4b-vllm-serving-tp1-beacon-20261215
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-qwen3-4b-vllm-serving-tp1-beacon-20261215.md
  locator: vllm/biren-br106m/port-qwen3-4b-vllm-serving-tp1-beacon-20261215.md
  role: reference
- key: port-qwen3-8b-vllm-model-parity-tp1-beacon
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-qwen3-8b-vllm-model-parity-tp1-beacon.md
  locator: vllm/biren-br106m/port-qwen3-8b-vllm-model-parity-tp1-beacon.md
  role: reference
- key: port-qwen3-8b-vllm-serving-tp1-19470d7
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-qwen3-8b-vllm-serving-tp1-19470d7.md
  locator: vllm/biren-br106m/port-qwen3-8b-vllm-serving-tp1-19470d7.md
  role: reference
- key: port-qwen3-8b-vllm-serving-tp1-beacon
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-qwen3-8b-vllm-serving-tp1-beacon.md
  locator: vllm/biren-br106m/port-qwen3-8b-vllm-serving-tp1-beacon.md
  role: reference
- key: port-qwen3-8b-vllm-serving-tp1-selfbuilt
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-qwen3-8b-vllm-serving-tp1-selfbuilt.md
  locator: vllm/biren-br106m/port-qwen3-8b-vllm-serving-tp1-selfbuilt.md
  role: reference
- key: port-qwen3-8b-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-qwen3-8b-vllm-serving-tp1.md
  locator: vllm/biren-br106m/port-qwen3-8b-vllm-serving-tp1.md
  role: reference
- key: port-qwen4-35b-a3b-vllm-serving-tp4-beacon-20261215
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/biren-br106m/port-qwen4-35b-a3b-vllm-serving-tp4-beacon-20261215.md
  locator: vllm/biren-br106m/port-qwen4-35b-a3b-vllm-serving-tp4-beacon-20261215.md
  role: reference
aliases:
- Biren
- BR106M
- BirenSUPA
- supa-cpp
- brcc
- 壁仞
- biren-br106m-model-porting-baselines
- BR106M vLLM port 基线
- Biren Beacon 原生路径
platforms:
- biren-br106m
vendor: biren
hardware_binding: vendor_specific
claims:
- id: biren-port-toolchain-path-families
  kind: doc
  section: 工具链、镜像与路径族边界
  scope:
    platforms:
    - biren-br106m
    vendor: biren
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-vllm-model-service-tp2
  - port-qwen4-35b-a3b-vllm-serving-tp4-beacon-20261215
- id: biren-port-beacon-native
  kind: doc
  section: 原生路径 Beacon 记录边界
  scope:
    platforms:
    - biren-br106m
    vendor: biren
    framework: vllm
  evidence:
  - beacon-qwen3-4b
  - beacon-qwen4-35b-a3b
- id: biren-port-model-matrix
  kind: doc
  section: 模型迁移矩阵
  scope:
    platforms:
    - biren-br106m
    vendor: biren
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-vllm-model-service-tp2-selfbuilt
  - port-deepseek-v2-lite-vllm-model-service-tp2
  - port-glm-4-9b-0414-vllm-model-service-tp1-selfbuilt
  - port-glm-4-9b-0414-vllm-model-service-tp1
  - port-internlm2-7b-vllm-model-parity-tp1-19470d7
  - port-internlm2-7b-vllm-model-parity-tp1-selfbuilt
  - port-internlm2-7b-vllm-model-parity-tp1
  - port-llama-3-1-8b-instruct-vllm-serving-tp1-19470d7
  - port-llama-3-1-8b-instruct-vllm-serving-tp1-selfbuilt
  - port-llama-3-1-8b-instruct-vllm-serving-tp1
  - port-qwen2-5-7b-instruct-1m-vllm-serving-tp1-19470d7
  - port-qwen2-5-7b-instruct-1m-vllm-serving-tp1-selfbuilt
  - port-qwen2-5-7b-instruct-1m-vllm-serving-tp1
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1
  - port-qwen3-4b-vllm-model-parity-tp1-selfbuilt
  - port-qwen3-4b-vllm-model-parity-tp1
  - port-qwen3-4b-vllm-serving-tp1-beacon-20261215
  - port-qwen3-8b-vllm-model-parity-tp1-beacon
  - port-qwen3-8b-vllm-serving-tp1-19470d7
  - port-qwen3-8b-vllm-serving-tp1-beacon
  - port-qwen3-8b-vllm-serving-tp1-selfbuilt
  - port-qwen3-8b-vllm-serving-tp1
  - port-qwen4-35b-a3b-vllm-serving-tp4-beacon-20261215
- id: biren-port-patch-constraints
  kind: code
  section: 模型特定补丁与兼容约束
  scope:
    platforms:
    - biren-br106m
    vendor: biren
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-vllm-model-service-tp2
  - port-glm-4-9b-0414-vllm-model-service-tp1
  - port-internlm2-7b-vllm-model-parity-tp1
  - port-qwen3-4b-vllm-serving-tp1-beacon-20261215
  - port-qwen4-35b-a3b-vllm-serving-tp4-beacon-20261215
- id: biren-port-precision-observations
  kind: doc
  section: 精度对照与观测边界
  scope:
    platforms:
    - biren-br106m
    vendor: biren
    framework: vllm
  evidence:
  - port-deepseek-v2-lite-vllm-model-service-tp2
  - port-llama-3-1-8b-instruct-vllm-serving-tp1
  - port-qwen3-4b-vllm-serving-tp1-beacon-20261215
  - port-qwen4-35b-a3b-vllm-serving-tp4-beacon-20261215
- id: biren-port-gaps
  kind: doc
  section: 复测缺口
  scope:
    platforms:
    - biren-br106m
    vendor: biren
    framework: vllm
  evidence:
  - beacon-qwen3-4b
  - beacon-qwen4-35b-a3b
  - port-qwen2-5-7b-instruct-1m-vllm-serving-tp1
  - port-qwen4-35b-a3b-vllm-serving-tp4-beacon-20261215
gaps:
- 全部 25 篇为 reference_only 历史 Port/Beacon 快照，未在当前目标机复验；直接/打包运行与参考精度须分别核对。
- base/19470d7/selfbuilt/beacon 可能复用同一候选，输出相同也不能互移参考精度；公有 wheel 重建需核对构建脚本与插件导入；Beacon 2 篇仅原生路径、candidate_sha256 为空，无独立精度或双模式交付判定。
- 前缀/Top-5 仅覆盖少量提示（多数 2 条、qwen3-4b beacon 3 条），多条 1/2 或 2/2 未覆盖完整参考；llama-3.1-8b 仅服务验证，qwen2.5-1m 长上下文不能由短提示推得。
- 各模型补丁（torch MLA、partial RoPE、embed_input_ids 别名、QKV 步长、Qwen4 CPU Gloo 归约/M-RoPE 限制）取决于实际加载路径；镜像摘要仅标识配置。
---

# Biren BR106M vLLM 模型迁移基线

> 边界声明：本卡整理 25 篇 reference_only 历史 Port 快照（源快照 `wopeizl/knowledge@47faf935`，23 篇含 `port-*` 模型服务记录与 2 篇 Beacon 原生路径记录），仅用于复测，尚未在当前目标机复验。直接运行、打包运行与独立参考精度须分别核对；前缀与 Top-5 数字按原始请求顺序列出，是观测值，不是验收结论。

## 工具链、镜像与路径族边界

- 统一栈：vLLM 0.16.0（`vllm_br 0.16.0+br1xx`）、`torch 2.9.0+cpu` + `torch_br 1.8.7.20900+br1xx`、Python 3.10.12、Transformers 4.57.1（qwen4-35b-a3b 两篇为 5.20.2）、Triton 3.1.0；工具链 `birensupa_sdk 1.10.0.0-24387.lkg`、`brsmi 1.11.0`、`driver 1.11.1.0.rc1`；qwen4 另含 safetensors 0.8.0、tokenizers 0.23.3。
- 镜像族（前缀）：厂商底座 `sha256:46a9f927f42d…`（多数 base / 19470d7 / beacon 记录）；公有 wheel 重建 `sha256:2282d255fb50…`（`-selfbuilt`，基于 46a9f927 底座，核对构建脚本与插件导入）；`sha256:64d4d18002d7…`（qwen4-35b-a3b TP4 beacon，base 为 46a9f927）。
- 路径族：同一模型可能有厂商栈、公有 wheel 重建、不同批次与 beacon 原生记录；先核对镜像与插件加载顺序再比较输出，即使两份记录返回相同文本，也不能把其中一份的参考精度移给另一份。下载版本：deepseek `d36b648c8348`、glm `0cdc503e9b9f`、internlm2 `263ce44692ab`、qwen2.5-1m `175138a8e0f7`、qwen3-4b-2507 `2de2439ea21b`、qwen3-4b parity/beacon `2c54d5a09e7e`、qwen3-8b `26028140be3e`、qwen4 `be841953a262`；llama-3.1-8b 无下载版本记录（仅服务检查）。
- 独立参考：deepseek 为 CPU bf16 eager（官方远程建模代码）；glm 为 CPU bf16 eager（teacher-forced）；internlm2 为 CPU FP32 greedy（或 19470d7 flow）；qwen2.5-1m 与 qwen3-8b serving 为 cpu-fp32；qwen3-4b parity、qwen3-8b parity/beacon 为 CPU FP32 greedy；qwen4 为 CPU FP32 eager greedy；llama-3.1-8b 仅服务验证、独立模型精度未确认。

## 原生路径 Beacon 记录边界

- `beacon-qwen3-4b`：只记录原生服务路径；2 条 `native` 结果 SHA-256 `51ec3c525a0893bc01ea537f43221247bf279010fa084c66f35591dbc43f5aed`、`f1c733feda01507f0596ed2391136a3c8a5bdd4aab40fc70e24ee7f5cef21bab`；`framework: vllm`、`model: qwen3-4b`、`outcome: native`、`phase: native`、`scope: service`、`candidate_sha256: null`；协议前缀 `0b434b48…` / `f1f8f10c…`。
- `beacon-qwen4-35b-a3b`：只记录原生服务路径；1 条 `native` 结果 SHA-256 `c1e45f9512b45c3d770fd5a60874d5c4ce0dabe87eb2c6b1b6b71fdc48a60d9a`；`framework: vllm`、`model: qwen4-35b-a3b`、`outcome: native`、`phase: native`、`scope: model_service`、`candidate_sha256: null`；协议前缀 `4699fb47…`。
- 明示边界：Beacon 仅记录原生服务路径，**未绑定补丁**（`candidate_sha256` 为空），**不含独立精度记录，也不含双模式交付判定**；先复查模型和运行栈再决定是否需要补丁，缺少独立精度记录时只能复用原生启动的排查顺序。

## 模型迁移矩阵

| 案例（源 key） | 模型/运行时 | 并行/上下文/启动要点 | 补丁与约束 | 参考/前缀/Top-5 | 镜像/下载版本 |
|---|---|---|---|---|---|
| `port-deepseek-v2-lite-vllm-model-service-tp2`、`...-selfbuilt` | DeepseekV2ForCausalLM · bf16 | TP2；ctx 2048；seqs 2；mem 0.90；eager；`--trust-remote-code` | 厂商 MLA 接口与上游输出缓冲约定不一致→torch MLA、按 slot 读写分页 KV、保留 DeepSeek YaRN；专家 softmax 前六 + torch 路由/FFN；`_gather_cached` 按 block_table 展行；selfbuilt 为公有 wheel 重建（核对构建脚本与插件导入） | CPU bf16 eager；2 对照；前缀 1、4；Top-5 5、5；1 条未覆盖完整参考 | base 46a9f927… / selfbuilt 2282d255…；dl d36b648c8348 |
| `port-glm-4-9b-0414-vllm-model-service-tp1`、`...-selfbuilt` | Glm4ForCausalLM · bf16 | TP1；ctx 2048；seqs 2；mem 0.90；eager；`--trust-remote-code` | GLM4 仅旋转 128 维中 64 维，厂商算子 profile 拒绝该布局→模型专用启动钩子接入原生部分 RoPE、保留其余通道；`rotate` 切分 rot/pas 并 `cat(-second, first)`；selfbuilt 公有 wheel 重建 | CPU bf16 eager（teacher-forced）；前缀 2、2；Top-5 5、4；2 条未覆盖完整参考 | base 46a9f927… / selfbuilt 2282d255…；dl 0cdc503e9b9f |
| `port-internlm2-7b-vllm-model-parity-tp1`、`...-19470d7`、`...-selfbuilt` | InternLM2ForCausalLM · bf16 | TP1；ctx 4096；eager；`--trust-remote-code` | 厂商前向调用 `get_input_embeddings`，新版类提供 `embed_input_ids`；先导入 `vllm_br` 再在同一类补旧方法别名，避免后加载插件覆盖修正 | CPU FP32 greedy / 19470d7 flow；前缀 1、2；Top-5 5、5；1 条未覆盖完整参考 | base/19470d7 46a9f927…，selfbuilt 2282d255…；dl 263ce44692ab |
| `port-llama-3-1-8b-instruct-vllm-serving-tp1`、`...-19470d7`、`...-selfbuilt` | LlamaForCausalLM · bf16 | TP1；ctx 4096；eager；`--trust-remote-code` | 已有模型类 + 厂商设备插件；无模型专属内核改写证据 | 仅服务验证（健康/就绪/模型枚举/普通与流式通过）；独立模型精度未确认；无前缀/Top-5 | 46a9f927… / 2282d255…（selfbuilt）；dl — |
| `port-qwen2-5-7b-instruct-1m-vllm-serving-tp1`、`...-19470d7`、`...-selfbuilt` | Qwen2ForCausalLM · bf16 | TP1；ctx 4096；eager；`--trust-remote-code` | 保留 1M 完整权重、按服务窗口运行；长上下文需独立长输入与 KV 容量验证，不能由固定短提示推得 | cpu-fp32；前缀均 8、8；Top-5 base 4、4 / 19470d7 5、5 / selfbuilt 4、4；均 2/2 全覆盖 | 46a9f927… / 2282d255…；dl 175138a8e0f7 |
| `port-qwen3-4b-instruct-2507-vllm-serving-tp1` | Qwen3ForCausalLM · bf16 | TP1；ctx 4096；seqs 1；eager；前缀缓存关；`--trust-remote-code` | 已有模型类 + 厂商设备插件；无模型专属内核改写证据 | cpu-fp32；前缀 4、4；Top-5 5、5；2/2 全覆盖 | 46a9f927… / 2de2439ea21b |
| `port-qwen3-4b-vllm-model-parity-tp1`、`...-selfbuilt` | Qwen3ForCausalLM · bf16 | TP1；ctx 2048；seqs 4；mem 0.80；eager；`--trust-remote-code` | 把拆分后的 Q/K/V 切片整理为连续存储，避免多 token 行步长沿用合并张量；随后 QK 归一化与 FP32 RoPE；仅调 RoPE 精度不能排除步长差异，需同时核对直接/打包输出 | CPU FP32 greedy decode；前缀 4、4；Top-5 5、5；2/2 全覆盖 | base 46a9f927… / selfbuilt 2282d255…；dl 2c54d5a09e7e |
| `port-qwen3-4b-vllm-serving-tp1-beacon-20261215` | Qwen3ForCausalLM · bf16 | TP1；ctx 4096；eager；`--trust-remote-code` | 同 QKV 连续化 + QK 归一化 + FP32 RoPE；`rotate` 补丁按 `rotary_dim` 切分并拼接 passthrough | cpu-fp32；3 条对照；前缀 4、4、4；Top-5 4、5、5；3/3 全覆盖 | 46a9f927… / 2c54d5a09e7e |
| `port-qwen3-8b-vllm-serving-tp1`、`...-19470d7`、`...-selfbuilt`、`...-beacon` | Qwen3ForCausalLM · bf16 | TP1；ctx 4096；eager；`--trust-remote-code` | 已有模型类 + 厂商设备插件；无模型专属内核改写证据 | cpu-fp32；前缀 4、4；Top-5 5、5；2/2 全覆盖（各篇） | base/19470d7/beacon 46a9f927…，selfbuilt 2282d255…；dl 26028140be3e |
| `port-qwen3-8b-vllm-model-parity-tp1-beacon` | Qwen3ForCausalLM · bf16 | TP1；ctx 4096；eager；`--trust-remote-code` | 已有模型类 + 厂商设备插件；无模型专属内核改写证据 | CPU FP32 greedy decode；前缀 2、2；Top-5 5、5；2/2 全覆盖 | 46a9f927… / 26028140be3e |
| `port-qwen4-35b-a3b-vllm-serving-tp4-beacon-20261215` | Qwen4ExpForConditionalGeneration · bfloat16 | TP4；ctx 512；seqs 1；batched 512；mem 0.95；eager；前缀缓存关；`--distributed-executor-backend mp`、`--model-impl vllm` | vLLM 0.16 上加入文本/注册项/配置补丁；二维 M-RoPE 与 `_compact_positions` 不兼容→限制上下文、跳过 QSA/视觉/MTP 分支；TP>2 SCCL 归约挂起→关融合归约、改 CPU Gloo FP32 归约（非全程设备端）；`patch_once` 锚点唯一 | CPU FP32 eager greedy reference；前缀 2、2；Top-5 4、4；2/2 全覆盖 | 64d4d180… / be841953a262 |

## 模型特定补丁与兼容约束

- DeepSeek-V2-Lite：厂商 MLA 接口与上游输出缓冲约定不一致→torch MLA、按 slot 读写分页 KV、保留 DeepSeek YaRN；专家按 softmax 前六 + torch 路由/FFN；CPU 参考另行处理缓存 API，固定历史逐步对比。`_gather_cached` 用 `blocks*block_size+offsets` 展开槽位并截取 `seq_len`。
- GLM-4-9B-0414：仅旋转 128 维中的 64 维，厂商算子在 profile 阶段拒绝该布局；模型专用启动钩子接入原生部分 RoPE 并保留其余通道。`rotate(tensor)` 展平为 float，切出 `rot=[:dim]` 与 `pas=[dim:]`，对 `rot` 做 `cat(-second, first)` 后与 `pas` 拼接并回转原 dtype；`dim` 是部分旋转维（64），不是 `head_size`。
- InternLM2-7B：厂商前向仍调用 `get_input_embeddings`，新版类提供 `embed_input_ids`；先导入 `vllm_br` 让厂商替换生效，再在同一类补旧方法别名，避免后加载插件覆盖修正；通用 greedy、19470d7 flow 与 selfbuilt 分别核对。
- Qwen3-4B：parity 与 beacon 记录均强调 Q/K/V 切片连续化以避免多 token 行步长沿用合并张量，随后 QK 归一化与 FP32 RoPE；仅调 RoPE 精度不能排除步长差异，需核对直接/打包输出；beacon 的 `rotate` 补丁保留 passthrough 通道。
- Qwen4-35B-A3B（TP4 beacon）：vLLM 0.16 上加入文本/注册项/配置补丁；12 月 15 日调试指出二维 M-RoPE 与 `_compact_positions` 不兼容；限定上下文、跳过 QSA/视觉/MTP 分支，按短文本路径核验；TP>2 SCCL 归约挂起，关融合归约并改 CPU Gloo FP32 归约，不能声称全程设备端执行。`patch_once` 锚点非唯一时 `SystemExit`，记录 before/after sha256 与 already/patched 状态。
- 其余 BF16 模型（qwen2.5/qwen3-8b/llama-3.1 等）：使用已有模型类加载完整权重，沿用厂商设备插件，无模型专属内核改写证据；启动配置只证明入口，逐 worker 加载路径、权重布局、forward 签名与不支持形状的拒绝行为需额外核实。

## 精度对照与观测边界

- 判定方法：从第一个 token 起逐位比较，首次不等停止累计前缀；首步 Top-5 取两个集合交集大小；两侧依次为参考和目标；没有阈值的批次只列观测。
- 覆盖与阈值：多数 port 为 2 条对照、前缀门槛 1 token（部分 2 或 4）；qwen3-4b beacon 为 3 条、门槛 4 token。未覆盖完整参考：deepseek 两篇 1/2、glm 两篇 2/2、internlm2 三篇 1/2；qwen2.5-1m、qwen3-4b-2507、qwen3-4b parity 两篇、qwen3-8b 各篇、qwen4 均 2/2 全覆盖。
- 逐模型观测：deepseek 1、4 / 5、5；glm 2、2 / 5、4；internlm2 1、2 / 5、5；llama-3.1-8b 仅服务、无独立精度；qwen2.5-1m 8、8，Top-5 base/19470d7/selfbuilt 为 4、4 / 5、5 / 4、4；qwen3-4b-instruct-2507 4、4 / 5、5；qwen3-4b parity 4、4 / 5、5，beacon 4、4、4 / 4、5、5；qwen3-8b 各篇 4、4（parity beacon 2、2）/ 5、5；qwen4 2、2 / 4、4。（格式：前缀 / Top-5。）
- 变体差异与限制：qwen2.5-1m 的 base/selfbuilt Top-5 为 4、4，`-19470d7` 为 5、5；qwen3-8b serving 初始/复核批次曾出现 Top-5 4 与 5 的差异（汇总记录 5、5）；这些是原始批次观测，不能把一份参考精度移给另一份记录。Qwen4 依赖 CPU Gloo 归约（非全程设备端）；llama-3.1-8b 三篇只有服务六项通过，独立模型精度未确认。

## 复测缺口

- 全部 25 篇为 reference_only 历史快照，尚未在当前目标机复验；直接/打包运行与独立参考精度须分别核对，镜像摘要只标识配置。
- base/19470d7/selfbuilt/beacon 可能复用同一候选，输出相同也不能互移参考精度；公有 wheel 重建需核对构建脚本与插件导入；Beacon 2 篇仅原生路径、candidate_sha256 为空，不含独立精度或双模式交付判定。
- 前缀/Top-5 仅覆盖少量提示（多数 2 条、qwen3-4b beacon 3 条），多条 1/2 或 2/2 未覆盖完整参考；llama-3.1-8b 无独立精度；qwen2.5-1m 的 1M 长上下文需独立长输入与 KV 容量验证。
- 各模型补丁取决于实际加载路径；Qwen4 的 CPU Gloo 归约、M-RoPE 限制、导入顺序/头维/步长问题需重验；`patch_once` 仅在锚点唯一时应用。
