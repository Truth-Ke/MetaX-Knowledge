---
type: Guide
title: Ascend 910B2 PyTorch eager 迁移基线（Phi-3-mini / Pythia-1.4B FP32）与 NPUGraph 回放
description: 记录 Ascend 910B2 单卡 PyTorch eager FP32 迁移案例：Phi-3-mini-4k-instruct 固定历史 12 项最大绝对误差 0.0001945、最小 Top-5 重合 5；Pythia-1.4B 最大绝对误差 0.02259、最小 Top-5 重合 5；并整理 Ascend C 绑定/非连续输入检查与 NPUGraph（npugraph_ex）首次编译/同形回放/变形状边界及离线核对；全部为 reference_only 历史资料。
tags:
- task.migration
- task.validation
- topic.model_serving
- topic.graph_execution
- topic.precision
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: port-phi-3-mini-4k-instruct-pytorch-eager-fp32
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/pytorch/ascend-910b2/port-phi-3-mini-4k-instruct-pytorch-eager-fp32.md
  locator: pytorch/ascend-910b2/port-phi-3-mini-4k-instruct-pytorch-eager-fp32.md
  role: reference
- key: port-pythia-1-4b-pytorch-eager-fp32
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/pytorch/ascend-910b2/port-pythia-1-4b-pytorch-eager-fp32.md
  locator: pytorch/ascend-910b2/port-pythia-1-4b-pytorch-eager-fp32.md
  role: reference
- key: ascend-binding
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/pytorch/ascend/ascend-binding.md
  locator: pytorch/ascend/ascend-binding.md
  role: reference
- key: npugraph-replay
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/pytorch/ascend/npugraph-replay.md
  locator: pytorch/ascend/npugraph-replay.md
  role: reference
platforms:
- ascend-910b2
- ascend-910c
vendor: ascend
hardware_binding: vendor_specific
aliases:
- Ascend 910B2
- Ascend 910C
- 昇腾
- PyTorch eager
- Phi-3-mini
- Phi3ForCausalLM
- Pythia-1.4B
- GPTNeoXForCausalLM
- FP32
- NPUGraph
- npugraph_ex
- 图回放
- Ascend C 绑定
- 非连续输入
- torch_npu
claims:
- id: phi3-mini-eager-fp32
  kind: doc
  section: Phi-3-mini FP32 eager 精度基线
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    framework: pytorch
    vendor: ascend
  evidence:
  - port-phi-3-mini-4k-instruct-pytorch-eager-fp32
  note: microsoft/Phi-3-mini-4k-instruct（Phi3ForCausalLM）在 Ascend 910B2 单卡 PyTorch eager FP32：下载版本 c24c75987b85，运行环境 python 3.12.13、CANN 9.2.0、vllm_ascend 0.30.0rc2、torch 2.10.0+cpu、transformers 5.14.1，镜像 local_id sha256:4b1568985d4579a6b08967701d380491deeb6dd0748b623bdaeaefa65351855b、base_local_id sha256:4d683043e4bdb7056bf69c2064acbd535d7c9587ccf76c14f70c467e4c24e823。固定历史 12 项（prefill/decode_1..3 × 3 例）全部通过：最大绝对误差 0.000194549560546875（decode_3 case2），最小 Top-5 重合 5，余弦约 0.99999999999；阈值 cosine=0.995、max_abs=1.0、top5_overlap=3、top1_margin=0.2。直接与打包生成的输入 token [450,7483,310,3444,338] 均输出 [3681,29889,13]、Top-5 [3681,903,451,856,13]；仅验证前向与生成，不涉及 HTTP 服务吞吐。
- id: pythia-1-4b-eager-fp32
  kind: doc
  section: Pythia-1.4B FP32 eager 精度基线
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    framework: pytorch
    vendor: ascend
  evidence:
  - port-pythia-1-4b-pytorch-eager-fp32
  note: EleutherAI/pythia-1.4b（GPTNeoXForCausalLM）在 Ascend 910B2 单卡 PyTorch eager FP32：下载版本 1c85cba4a3f0，环境与镜像同 Phi-3 案例（python 3.12.13、CANN 9.2.0、vllm_ascend 0.30.0rc2、torch 2.10.0+cpu、transformers 5.14.1；local_id 4b156898...、base_local_id 4d683043...）。固定历史 12 项全部通过：最大绝对误差 0.02258920669555664（prefill case2），最小 Top-5 重合 5，余弦约 0.9999985–0.9999998；阈值同为 cosine=0.995、max_abs=1.0、top5_overlap=3、top1_margin=0.2。直接与打包生成的输入 token [510,5347,273,6181,310] 均输出 [7785,15,187]、Top-5 [7785,253,247,275,671]；不涉及服务吞吐验收。
- id: ascend-c-binding
  kind: doc
  section: Ascend C 绑定与非连续输入
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    framework: pytorch
    vendor: ascend
  evidence:
  - ascend-binding
  note: 主机入口检查设备、dtype、格式、有效 stride、可选参数与输出设备；显式建立连续副本时把成本计入整轮，异步执行期间保持临时张量和工作区存活，使用调用方当前流；分开检查算子注册成功和真实设备路径命中。离线核对：形状 [2,3] 连续数据 0..5 转置为 [3,2]，按第一轴逐行求和预期 [3,5,7]；直接把原地址当连续 [3,2] 会得到 [1,5,9]。
- id: npugraph-replay
  kind: doc
  section: NPUGraph 图捕获、重编译与回放
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    framework: pytorch
    vendor: ascend
  evidence:
  - npugraph-replay
  note: 在 config.mode="npugraph_ex" 时先确认 eager 输出，再固定输入 shape、dtype、stride 与设备；记录首次编译、同形状回放和变形状处理；独立验证动态输入、地址更新、图外回退与状态重置；不要把首次编译时间并入稳态延迟。离线核对：x+1 同形状依次输入 [1,2] 与 [3,4] 回放结果应为 [4,5]；若首次 101 ms、后续两次各 1 ms，稳态均值 1 ms，三次总体均值约 34.33 ms。
- id: pytorch-history-boundary
  kind: doc
  section: 历史边界与复测条件
  scope:
    platforms:
    - ascend-910b2
    - ascend-910c
    framework: pytorch
    vendor: ascend
  evidence:
  - port-phi-3-mini-4k-instruct-pytorch-eager-fp32
  - port-pythia-1-4b-pytorch-eager-fp32
  - ascend-binding
  - npugraph-replay
  note: 全部为 reference_only 历史资料；案例中的 env/镜像 SHA-256、固定提示与阈值只能按原配置复测，不能外推到其他精度/服务并发；绑定与图回放条目需在目标版本重新验证。
gaps:
- 两篇 port 案例与两篇框架注记均为固定快照 47faf9358036fd01524cb544ad00fd7fec2eb6c1 中的 reference_only 历史资料，未在当前 Ascend 910B2/910C 目标机独立复验。
- Phi-3-mini 与 Pythia-1.4B 仅验证单卡 PyTorch eager FP32 前向与生成，不涉及 HTTP 服务吞吐、并发或流式协议验收；参考阈值只适用于原固定历史与种子。
- NPUGraph 回放与 Ascend C 绑定条目来自框架笔记，缺少配对性能基线；首次编译时间不能并入稳态延迟。
---
# Ascend 910B2 PyTorch eager 迁移基线（Phi-3-mini / Pythia-1.4B FP32）与 NPUGraph 回放

本卡汇总 4 篇 Ascend 910B2 单卡 PyTorch eager 迁移案例与框架注记：Phi-3-mini-4k-instruct、Pythia-1.4B 的 FP32 eager 精度基线，以及 Ascend C 绑定与 NPUGraph 回放约束。全部内容来自固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1`，为 `reference_only` 历史资料，未在当前目标机独立复验。

## Phi-3-mini FP32 eager 精度基线

- **模型与路径**：`microsoft/Phi-3-mini-4k-instruct`（`Phi3ForCausalLM`）、`fp32`、单卡 PyTorch eager；下载版本 `c24c75987b85`。部分 rotary 模型在 vLLM-Ascend 内核路径受限，改用 PyTorch 单卡 FP32 eager，直接比较 CPU 与 NPU 在固定历史下的 logits 与 Top-5；这里验证前向及生成，不涉及 HTTP 服务吞吐。
- **运行环境与镜像**：python 3.12.13、CANN 9.2.0、vllm_ascend 0.30.0rc2、torch 2.10.0+cpu、transformers 5.14.1；镜像 `local_id` `sha256:4b1568985d4579a6b08967701d380491deeb6dd0748b623bdaeaefa65351855b`，`base_local_id` `sha256:4d683043e4bdb7056bf69c2064acbd535d7c9587ccf76c14f70c467e4c24e823`。
- **判定方式**：按输入 token 固定上下文，逐步强制追加指定 token；余弦与 Top-5 重叠数设下限，最大绝对误差设上限，首位差距达门槛时另查 Top-1。阈值 `{"cosine":0.995,"max_abs":1.0,"top5_overlap":3,"top1_margin":0.2}`；固定历史（prefill、decode_1、decode_2、decode_3 各 3 例，共 12 项）全部 `passed=true`、`stable_top1_passed=true`、`top5_overlap=5`、余弦约 `0.99999999999`。
- **关键观测**：固定历史最大绝对误差 **0.0001945**（精确 `0.000194549560546875`，decode_3 case2）；prefill 三例 `0.000141143798828125 / 0.000171661376953125 / 0.000164031982421875`，decode_1 三例 `0.0001239776611328125 / 9.5367431640625e-05 / 0.00016021728515625`，decode_2 三例 `0.000148773193359375 / 0.000152587890625 / 0.00017547607421875`，decode_3 三例 `0.00019073486328125 / 0.00018310546875 / 0.000194549560546875`。prefill case0 Top-5 `[3681,903,451,856,13]`（top1 margin 3.5309）；其余各 stage 的 Top-5 均与参考一致。直接生成与打包生成一致：prompt "The capital of France is"，input `[450,7483,310,3444,338]` → generated `[3681,29889,13]`、top5 `[3681,903,451,856,13]`。
- **边界**：使用 PyTorch eager 单卡路径，以 FP32 前向为核对边界，不适用 vLLM 服务并发或流式协议验收。

## Pythia-1.4B FP32 eager 精度基线

- **模型与路径**：`EleutherAI/pythia-1.4b`（`GPTNeoXForCausalLM`）、`fp32`、单卡 PyTorch eager；下载版本 `1c85cba4a3f0`。运行环境与镜像同 Phi-3 案例（python 3.12.13、CANN 9.2.0、vllm_ascend 0.30.0rc2、torch 2.10.0+cpu、transformers 5.14.1；镜像 `local_id 4b156898...`、`base_local_id 4d683043...`）。
- **判定结果**：固定历史（prefill/decode_1..3 × 3 例，共 12 项）全部通过，最小 Top-5 重合数 **5**，余弦约 `0.9999985–0.9999998`；阈值同为 `cosine=0.995, max_abs=1.0, top5_overlap=3, top1_margin=0.2`。
- **关键观测**：固定历史最大绝对误差 **0.02259**（精确 `0.02258920669555664`，prefill case2）。prefill 三例 `0.016315996646881104 / 0.014380455017089844 / 0.02258920669555664`；decode_1 `0.014050483703613281 / 0.01368570327758789 / 0.012483477592468262`；decode_2 `0.0217742919921875 / 0.009631633758544922 / 0.014527559280395508`；decode_3 `0.015555977821350098 / 0.011767387390136719 / 0.014646410942077637`。直接与打包生成一致：input `[510,5347,273,6181,310]` → generated `[7785,15,187]`、top5 `[7785,253,247,275,671]`。

## Ascend C 绑定与非连续输入

- **检查顺序**：主机入口检查设备、dtype、格式、有效 stride、可选参数与输出设备；显式建立连续副本时把成本计入整轮；异步执行期间保持临时张量和工作区存活，并使用调用方当前流；分开检查算子注册成功和真实设备路径命中。
- **离线核对**：形状 `[2,3]` 的连续数据 0 到 5 转置成 `[3,2]`，按第一轴逐行求和预期 `[3,5,7]`；直接把原地址当连续 `[3,2]` 会得到 `[1,5,9]`。

## NPUGraph 图捕获、重编译与回放

- **流程**：在 `config.mode = "npugraph_ex"` 配置中，先确认 eager 输出，再固定输入 shape、dtype、stride 和设备；记录首次编译、同形状回放和变形状处理；独立验证动态输入、地址更新、图外回退与状态重置。
- **延迟口径**：不要把首次编译时间并入稳态延迟。
- **离线核对**：示例执行 `x+1`，同形状依次输入 `[1,2]` 和 `[3,4]`，回放结果应为 `[4,5]`；若首次 101 ms、后续两次各 1 ms，稳态均值 1 ms，三次总体均值约 34.33 ms。

## 历史边界与复测条件

- 4 篇来源均为 `reference_only` 历史资料，未在当前目标机独立复验；Phi-3-mini 与 Pythia-1.4B 的数值仅适用于记录的环境（CANN 9.2.0 / torch 2.10.0+cpu / transformers 5.14.1）、镜像 SHA-256、固定提示与阈值。
- 两个案例只验证 PyTorch eager 单卡前向/生成，不覆盖 vLLM 服务吞吐、并发或流式协议；绑定与 NPUGraph 条目需按目标版本重新核验，且不把首次编译时间计入稳态延迟。
