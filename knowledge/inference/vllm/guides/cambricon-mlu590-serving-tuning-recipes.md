---
type: Guide
title: Cambricon MLU590 vLLM 服务调优历史记录与调度实验（2 篇 tune-* 快照）
description: 汇总寒武纪 MLU590 的 2 篇 vLLM 历史调优记录：Qwen3-8B 与 DeepSeek V2 Lite 在 vLLM 0.24.0/0.8.3 下的 rejected/draft 停止原因与负载指纹，以及 1024x32-c32 / 1024x128-c32 的 max-num-batched-tokens 调度实验；全部为 reference_only 历史快照，不构成验收结论。
tags:
- task.optimization
- task.validation
- topic.model_serving
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: tune-observations
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/cambricon-mlu590/tune-observations.md
  locator: vllm/cambricon-mlu590/tune-observations.md
  role: reference
- key: tune-scheduler
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/cambricon-mlu590/tune-scheduler.md
  locator: vllm/cambricon-mlu590/tune-scheduler.md
  role: reference
aliases:
- cambricon-mlu590-serving-tuning-recipes
- Cambricon MLU590 vLLM tuning
- MLU590 调度实验
- MLU590 max-num-batched-tokens
- 寒武纪 vLLM 调优
- Cambricon
- MLU590
- MLU
- 寒武纪
platforms:
- cambricon-mlu590
vendor: cambricon
hardware_binding: vendor_specific
claims:
- id: mlu590-tune-observations
  kind: doc
  section: 历史调优记录与停止原因
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
    framework: vllm
  evidence:
  - tune-observations
  note: 5 条记录：Qwen3-8B 0.24.0 draft 与 0.8.3 rejected、deepseek-v2-lite-chat 0.24.0 draft 与 0.24.0/0.8.3 rejected，停止原因均为循环预算耗尽（未记录非空参数）；5 个指纹 01bc07f5/64df9a39/777b3b96/780f0173/80d94872 及镜像 d15dddb3/b9e29a59、workload 指纹；null speedup 不等于零性能，不能跨负载比较。
- id: mlu590-tune-scheduler
  kind: doc
  section: 历史调度实验
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
    framework: vllm
  evidence:
  - tune-scheduler
  note: 每行仅记录内比较；deepseek-v2-lite 1024x32-c32 stock 4.51 tok/s → max-num-batched-tokens=32768 3.43（0.761×）；qwen3-8b 1024x128-c32 stock 14.47 → 32768 缺测，enable-chunked-prefill=False+32768 缺测；参数节选 server_args；依赖 Python 3.12.13/Clang 22.1.3/torch 2.11.0+cpu/vllm 0.24.0。
- id: mlu590-tune-boundary
  kind: doc
  section: 历史边界与复测建议
  scope:
    platforms:
    - cambricon-mlu590
    vendor: cambricon
    framework: vllm
  evidence:
  - tune-observations
  - tune-scheduler
  note: reference_only 历史记录；rejected/draft 非验收结论；空倍率非零性能，缺测不可推断；无目标机复验/配对基线/SLA；仅同记录内部复现比较。
gaps:
- 2 篇源文档为固定快照 47faf935 的 reference_only 历史调优记录，未在 MLU590 目标机独立复验；rejected 与 draft 均不是验收通过结论。
- tune-observations 中 speedup_vs_baseline 为空（null）不代表零性能；不同镜像/框架版本/负载指纹的记录不能合并为同一轮。
- tune-scheduler 每行只在原记录内部比较，不能跨行推断芯片或模型速度；缺测保留为缺测，未记录值不得推定为默认版本。
---
# Cambricon MLU590 vLLM 服务调优历史记录与调度实验（2 篇 tune-* 快照）

本卡保留 MLU590 上 2 份 **reference_only 历史调优快照**，用于查找复测条件与负载指纹，不得当作性能或验收结论。rejected 表示未接受，draft 不能作为终验。

## 历史调优记录与停止原因

- **记录清单**（模型 · 框架版本 · 状态 · 停止/结论 · 非空参数）：`Qwen/Qwen3-8B` · vLLM 0.24.0 · draft · 无终验结论 · 未记录非空参数；`Qwen/Qwen3-8B` · vLLM 0.8.3 · rejected · 循环预算耗尽 · 未记录非空参数；`deepseek-v2-lite-chat` · vLLM 0.24.0 · draft · 无终验结论；`deepseek-v2-lite-chat` · vLLM 0.24.0 · rejected · 循环预算耗尽；`deepseek-v2-lite-chat` · vLLM 0.8.3 · rejected · 循环预算耗尽。
- **指纹与镜像**（不同指纹观测不能合并为同一轮）：`01bc07f5d8bcebd1`（deepseek 0.8.3 rejected，镜像 `d15dddb3…`，负载 `d6a90915…`）；`64df9a3943d1b2f8`（Qwen3-8B 0.24.0 draft，镜像 `b9e29a59…`，负载 `494afe5e…`）；`777b3b96b4440720`（Qwen3-8B 0.8.3 rejected，镜像 `d15dddb3…`，负载 `da68199d…`）；`780f017352178ce3`（deepseek 0.24.0 rejected，镜像 `b9e29a59…`，负载 `45131678…`）；`80d9487244758ed7`（deepseek 0.24.0 draft，镜像 `b9e29a59…`，负载 `45131678…`）。
- **解读边界**：框架记录与结果摘要可能描述同一次运行；`speedup_vs_baseline: null` 不代表零性能；仅用于查找复验条件，不跨负载比较基线。

## 历史调度实验

- 调整单批 token 预算会改变预填充与解码共享调度器的方式；下表在每份记录内部比较，**不能跨行推断芯片速度**；各行的有效候选均未通过原筛选门槛，缺测保留为缺测。

| 芯片和模型 | 工作负载 | stock tok/s | 参数与候选 tok/s（相对 stock） |
|---|---|---:|---|
| cambricon-mlu590 · deepseek-v2-lite | 1024x32-c32 | 4.51 | `max-num-batched-tokens=32768` → 3.43（**0.761×**） |
| cambricon-mlu590 · qwen3-8b | 1024x128-c32 | 14.47 | `max-num-batched-tokens=32768` → 缺测；`enable-chunked-prefill=False, max-num-batched-tokens=32768` → 缺测 |

- **参数节选**：两份候选配置（`prefill_batch_32768.json`）均在 `server_args` 设置 `max-num-batched-tokens: 32768`，仅用于复测。
- **依赖信息**：deepseek-v2-lite · vllm-serving-1024x32-c32 记录 Python 3.12.13（Clang 22.1.3）、torch 2.11.0+cpu；qwen3-8b · vllm-serving-1024x128-c32 记录 Python 3.12.13、torch 2.11.0+cpu、vllm 0.24.0。相同模型的其他提交可能不同，未记录值不得推定为默认版本。

## 历史边界与复测建议

- 本卡全部内容为固定快照 `47faf935` 的 **reference_only 历史记录**；rejected 表示未接受，draft/observed 不能作为验收结论。
- 复测前先核对镜像、框架版本、负载指纹与模型；空倍率不代表零性能；缺测不能当零延迟或默认值。
- 没有 BW/目标机独立复验、配对基线或端到端 SLA 结论；调度候选仅可在同一记录内部复现比较。
