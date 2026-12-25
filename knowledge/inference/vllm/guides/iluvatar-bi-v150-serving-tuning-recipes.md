---
type: Guide
title: Iluvatar BI-V150 vLLM 服务调优与调度预算历史记录
description: 汇总 Iluvatar BI-V150（天数智芯 CoreX 4.4.0）8 篇 vLLM 服务调优历史快照：vLLM 0.24.0（sage-a1-5 为 0.11.2）/PyTorch 2.7.1，覆盖 deepseek-v2-lite、glm-4.5-air、qwen3-32b、qwen3-4b-instruct-2507、sage-a1-5、sage-evolve-35b 的配对倍率与 accepted/rejected 状态、调度 token 预算扫描与 observed 记录；全部为 reference_only 历史数据，含未验证设备门禁，尚未在当前目标机复验。
tags:
- task.optimization
- task.validation
- topic.model_serving
- topic.performance
- topic.deployment
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: tune-deepseek-v2-lite-iluvatar-bi-v150-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/tune-deepseek-v2-lite-iluvatar-bi-v150-tp1.md
  locator: vllm/iluvatar-bi-v150/tune-deepseek-v2-lite-iluvatar-bi-v150-tp1.md
  role: reference
- key: tune-glm-4-5-air-iluvatar-bi-v150-tp8
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/tune-glm-4-5-air-iluvatar-bi-v150-tp8.md
  locator: vllm/iluvatar-bi-v150/tune-glm-4-5-air-iluvatar-bi-v150-tp8.md
  role: reference
- key: tune-observations
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/tune-observations.md
  locator: vllm/iluvatar-bi-v150/tune-observations.md
  role: reference
- key: tune-qwen3-32b-iluvatar-bi-v150-tp4
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/tune-qwen3-32b-iluvatar-bi-v150-tp4.md
  locator: vllm/iluvatar-bi-v150/tune-qwen3-32b-iluvatar-bi-v150-tp4.md
  role: reference
- key: tune-qwen3-4b-instruct-2507-iluvatar-bi-v150-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/tune-qwen3-4b-instruct-2507-iluvatar-bi-v150-tp1.md
  locator: vllm/iluvatar-bi-v150/tune-qwen3-4b-instruct-2507-iluvatar-bi-v150-tp1.md
  role: reference
- key: tune-sage-a1-5-iluvatar-bi-v150-tp4
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/tune-sage-a1-5-iluvatar-bi-v150-tp4.md
  locator: vllm/iluvatar-bi-v150/tune-sage-a1-5-iluvatar-bi-v150-tp4.md
  role: reference
- key: tune-sage-evolve-35b-iluvatar-bi-v150-tp4
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/tune-sage-evolve-35b-iluvatar-bi-v150-tp4.md
  locator: vllm/iluvatar-bi-v150/tune-sage-evolve-35b-iluvatar-bi-v150-tp4.md
  role: reference
- key: tune-scheduler
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/iluvatar-bi-v150/tune-scheduler.md
  locator: vllm/iluvatar-bi-v150/tune-scheduler.md
  role: reference
aliases:
- Iluvatar
- BI-V150
- CoreX
- ivcore
- 天数智芯
- iluvatar-bi-v150-serving-tuning-recipes
- BI-V150 vLLM 调优
- CoreX vLLM serving tune
platforms:
- iluvatar-bi-v150
vendor: iluvatar
hardware_binding: vendor_specific
claims:
- id: iluvatar-tune-toolchain-workloads
  kind: doc
  section: 工具链、镜像与工作负载口径
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
    framework: vllm
  evidence:
  - tune-deepseek-v2-lite-iluvatar-bi-v150-tp1
  - tune-glm-4-5-air-iluvatar-bi-v150-tp8
  - tune-observations
  - tune-qwen3-32b-iluvatar-bi-v150-tp4
  - tune-qwen3-4b-instruct-2507-iluvatar-bi-v150-tp1
  - tune-sage-a1-5-iluvatar-bi-v150-tp4
  - tune-sage-evolve-35b-iluvatar-bi-v150-tp4
  - tune-scheduler
- id: iluvatar-tune-accepted
  kind: doc
  section: 终验接受记录
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
    framework: vllm
  evidence:
  - tune-deepseek-v2-lite-iluvatar-bi-v150-tp1
  - tune-qwen3-4b-instruct-2507-iluvatar-bi-v150-tp1
  - tune-sage-a1-5-iluvatar-bi-v150-tp4
- id: iluvatar-tune-rejected
  kind: doc
  section: 未通过终验与进展记录
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
    framework: vllm
  evidence:
  - tune-glm-4-5-air-iluvatar-bi-v150-tp8
  - tune-qwen3-32b-iluvatar-bi-v150-tp4
  - tune-sage-evolve-35b-iluvatar-bi-v150-tp4
  - tune-observations
  - tune-scheduler
- id: iluvatar-tune-gaps
  kind: doc
  section: 复测缺口
  scope:
    platforms:
    - iluvatar-bi-v150
    vendor: iluvatar
    framework: vllm
  evidence:
  - tune-deepseek-v2-lite-iluvatar-bi-v150-tp1
  - tune-glm-4-5-air-iluvatar-bi-v150-tp8
  - tune-observations
  - tune-qwen3-32b-iluvatar-bi-v150-tp4
  - tune-qwen3-4b-instruct-2507-iluvatar-bi-v150-tp1
  - tune-sage-a1-5-iluvatar-bi-v150-tp4
  - tune-sage-evolve-35b-iluvatar-bi-v150-tp4
  - tune-scheduler
gaps:
- 全部 8 篇为 reference_only 历史 Tune 快照，尚未在当前目标机独立复验；accepted/rejected/observed 不是当前交付结论。
- 配对中位数与单臂中位数口径不同，负载/seed/并发/请求数/EOS 设置不完全一致，不能跨模型或跨负载比较基线或倍率。
- sage-a1-5 使用 vLLM 0.11.2 与不同镜像，其余多为 0.24.0；镜像摘要仅标识配置，复测前须核对工具链与运行时组件。
- deepseek-v2-lite、qwen3-4b、sage-a1-5 的设备侧门禁为 unverified（missing or invalid External id for gpu_memcpy）；sage-a1-5 未达 2.0× 目标。
- glm-4.5-air 仅初筛无终验；sage-evolve-35b 仅单次尝试无终验配对；qwen3-32b 有配对仍 rejected；调度候选均未通过原筛选门槛且缺测未补齐。
---

# Iluvatar BI-V150 vLLM 服务调优与调度预算历史记录

> 边界声明：本卡整理 8 篇 reference_only 历史 Tune 快照（源快照 `wopeizl/knowledge@47faf935`），仅用于查找复测条件，不跨负载比较基线；accepted/rejected/observed 状态不能替代当前目标机的独立验收，draft 与 observed 不能作为验收结论。

## 工具链、镜像与工作负载口径

- 模型调优记录（除特别注明外均为 128 随机请求、并发 32、输入 1024/输出 128、seed 127，部分记录关闭 EOS 提前停止）：

| 模型 | 并行 | vLLM / PyTorch | 镜像（前缀） | 工作负载与准确率 |
|---|---|---|---|---|
| deepseek-v2-lite | TP1 | 0.24.0 / 2.7.1 | `sha256:fe0f412eb8b5…` | 128 req c32 1024/128 seed127；acc 0.36（18/50） |
| glm-4.5-air | TP8 | 0.24.0 / 2.7.1 | `sha256:fe0f412eb8b5…` | 128 req c32 1024/128 seed127；acc 0.92 |
| qwen3-32b | TP4 | 0.24.0 / 2.7.1 | `sha256:56ec0b0acdd2…` | 128 req c32 1024/128 seed127；acc 0.7（35/50） |
| qwen3-4b-instruct-2507 | TP1 | 0.24.0 / 2.7.1 | `sha256:56ec0b0acdd2…` | 128 req c32 1024/128 seed127；acc 0.74（37/50） |
| sage-a1-5 | TP4 | 0.11.2 / 2.7.1 | `sha256:b2e505cf2aaf…` | 64 req c8 1024/128 seed127，关闭 EOS 提前停止；acc 0.96 |
| sage-evolve-35b | TP4 | 0.24.0 / 2.7.1 | `sha256:fe0f412eb8b5…` | 128 req c32 1024/128 seed127；acc 0.94（47/50） |
| deepseek-v2-lite（观测） | — | 0.24.0 / — | `sha256:c5f9e2b5fd36…` | observed，无终验结论，未记录非空参数；workload 指纹 `053d7da5…` |

- 判定口径：以 3 对交错 A/B 的配对中位数为结论；初筛单臂中位数与配对值口径不同（例如候选单臂 167.1846 对基线 55.2975 约 3.023×，配对中位数为 3.0599×）；配对倍率超过 3% 噪声门槛才考虑接受，目标为 2.0×（未达到时如实标注 improved）。准确率需保持基线水平（sage-a1-5 0.96、qwen3-4b 0.74、deepseek 0.36）。
- 调度记录（`tune-scheduler`）：deepseek-v2-lite 1024x128-c32 的 stock 为 56.80 tok/s；`max-num-batched-tokens=16384` → 57.43（1.011×），`32768` → 58.19（1.024×）。各行只在记录内部比较，不能跨行推断芯片速度；有效候选均未通过原筛选门槛，缺测保留为缺测；参数节选来自 `prefill_budget_16384.json`，依赖为 corex 4.4.0 / ix_ml 4.4.0 / python 3.10.18 / torch 2.7.1+corex.4.4.0 / transformers 5.20.2 / triton 3.1.0+corex.4.4.0 / vllm 0.24.0。
- 观测记录（`tune-observations`）：仅 1 条 deepseek-v2-lite · vLLM 0.24.0 · `observed` · 无终验结论 · 未记录非空参数；指纹前缀 `dea12cfcfa20e76c`，image `sha256:c5f9e2b5fd365628277ef24366e5368cfe9ce9f3053b9da38380b09d212a970c`，workload_fingerprint `053d7da5a3bd62c53e9efa7e5c840577daed857d253588f6d66b49feb2351ec3`。不同指纹的观测不能合并为同一轮；空倍率不代表零性能；rejected/draft/observed 不能作为验收结论。

## 终验接受记录

| 模型/轮次 | 基线中位 tok/s | 候选配置 | 候选中位 tok/s | 终验三组配对倍率 | 终验中位数 | 准确率 |
|---|---:|---|---:|---|---:|---:|
| deepseek-v2-lite 第 1 轮 | 55.7977 | `enforce-eager=false`, `max-num-batched-tokens=16384` | 160.5867 | 2.9303 / 2.9619 / 2.9401 | **2.9401×** | 0.36 |
| deepseek-v2-lite 第 2 轮 | 55.2975 | `enforce-eager=false`, `max-num-batched-tokens=32768` | 167.1846 | 3.0579 / 3.0599 / 3.0687 | **3.0599×** | 0.36 |
| qwen3-4b-instruct-2507 | 120.3288 | `enable-chunked-prefill=true`, `max-num-batched-tokens=2048`, `max-num-seqs=32` | 220.2724 | 1.8243 / 1.8380 / 1.8131 | **1.8243×** | 0.74 |
| sage-a1-5 第 1 轮 | 92.8171 | `async-scheduling=true`, `max-num-batched-tokens=8192`, `max-num-seqs=16` | 96.3754 | 1.0478 / 1.0674 / 1.0369 | **1.0478×** | 0.96 |
| sage-a1-5 第 2 轮 | 92.2851 | 同上 | 96.6334 | 1.0331 / 1.0462 / 1.0462 | **1.0462×** | 0.96 |

- deepseek-v2-lite：两轮均 accepted；第一轮先尝试只关 eager 得 152.1814，再保留 16384；第二轮先保留 16384 的 160.4394 再晋升 32768。第二轮工作负载带冻结的 `iluvatar_corex_graph_moe` 兼容层，对基线和候选同等应用，不属于候选差异。两轮设备侧门禁为 unverified（missing or invalid External id for gpu_memcpy）。
- qwen3-4b-instruct-2507：accepted，超过 3% 门槛但未达 2.0× 目标；同时保留但未晋升 `max-num-batched-tokens=8192`（219.9306，约 +82.77%）；批次预算 1056/2560/3104/4128/16384 或序列上限 40/48/64 均低于门槛回退（16384 时 214.0477，较候选 -2.83%）；设备侧门禁 unverified（missing or invalid External id for gpu_memcpy）。
- sage-a1-5：两轮均 accepted，未达到 2.0× 目标；第二轮还保留 `max-num-batched-tokens=16384` 的 96.5983（未晋升）；MTP/ngram 投机解码、partial-prefill 和 `compilation-config.mode=3` 因测量失败回退；`disable-log-stats` -0.46%、关闭分块预填充 +0.24%、priority 调度 -0.84%、`block-size=256` -0.58% 均回退；两轮设备侧门禁 unverified。

## 未通过终验与进展记录

- glm-4.5-air（rejected，仅初筛、无终验配对）：基线 27.6008；`max-num-seqs=16` → 44.3157；再加 `max-num-batched-tokens=4096`、`max-num-seqs=32` → 68.6735（约 2.49×）；再加 `enable-chunked-prefill=true`、`max-num-batched-tokens=8192` → 72.2256（较上一级约 +5.17%）；批次预算继续提高到 16384 时降至 18.5978（回退）；准确率保持 0.92；复测应重新做交错配对。
- qwen3-32b（rejected，尽管已有配对倍率）：三次基线中位数 44.0599 / 44.0231 / 44.0336；`max-num-seqs=32` → 110.1273（约 2.50×）；叠加 `enable-chunked-prefill=true` 与 `max-num-batched-tokens=8192` 或 `2048` → 约 110.2–110.8；两轮终验配对中位数 2.4870（2.5078 / 2.4645 / 2.4870）和 2.5020（2.5020 / 2.5109 / 2.4973）；准确率保持 0.7（35/50）；预算 16384、序列数 48/64 无进一步增益；最终状态仍为 rejected，不能当作已验收收益。
- sage-evolve-35b（rejected，进展记录）：基线 14.1603；唯一尝试 `enable-chunked-prefill=true`、`max-num-batched-tokens=2048`、`max-num-seqs=32` → 20.5526（约 +45.14%），准确率 0.94；门槛 3%；仅一次尝试后停止、无终验配对；基线明显偏低，复测前先核对基线启动参数。

## 复测缺口

- 全部 8 篇为 reference_only 历史快照，尚未在当前目标机复验；状态 accepted/rejected/observed 均为源记录结论，不是当前交付结论。
- 配对中位数与单臂中位数口径不同；seed/并发/输入输出长度/请求数不同（64 vs 128、c8 vs c32、EOS 开/关），不能跨模型或跨负载比较基线或倍率。
- sage-a1-5 使用 vLLM 0.11.2（其他为 0.24.0），镜像 `b2e505cf2aaf…` 不同；多个记录使用不同镜像摘要，复测前须逐项核对工具链。
- 设备侧门禁在 deepseek-v2-lite、qwen3-4b、sage-a1-5 为 unverified（missing or invalid External id for gpu_memcpy），sage-a1-5 的 2.0× 目标未达到；复测需核对设备执行位置与冻结门禁。
- sage-evolve-35b 仅有单次尝试、无终验配对；glm-4.5-air 仅有初筛；qwen3-32b 虽有多组配对仍为 rejected；不得把这些记录写成 accepted 收益。
- 调度记录的有效候选均未通过原筛选门槛，缺测保留为缺测；`tune-observations` 仅 1 条 observed 记录，无终验结论。
