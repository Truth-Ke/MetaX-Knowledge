---
type: Guide
title: Kunlun 昆仑芯 P800 vLLM 迁移与调优记录（vLLM 0.25.1：Qwen3 4B/8B、Qwen3-32B、Qwen3.5-35B-A3B）
description: 汇总昆仑芯 P800 的 6 篇 vLLM 0.25.1 历史快照：Qwen3-4B/8B 迁移环境与 token 级匹配结果、Qwen3-32B 与 Qwen3.5-35B-A3B 的 TP1 调优终验倍率与噪声阈值回退、历史调度实验与停止原因；全部为 reference_only 历史快照，不构成验收结论。
tags:
- task.migration
- task.optimization
- topic.model_serving
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: port-qwen3-4b-instruct-2507-vllm-serving-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/kunlun-p800/port-qwen3-4b-instruct-2507-vllm-serving-tp1.md
  locator: vllm/kunlun-p800/port-qwen3-4b-instruct-2507-vllm-serving-tp1.md
  role: reference
- key: port-qwen3-8b-vllm-serving-full-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/kunlun-p800/port-qwen3-8b-vllm-serving-full-tp1.md
  locator: vllm/kunlun-p800/port-qwen3-8b-vllm-serving-full-tp1.md
  role: reference
- key: tune-observations
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/kunlun-p800/tune-observations.md
  locator: vllm/kunlun-p800/tune-observations.md
  role: reference
- key: tune-qwen3-32b-kunlun-p800-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/kunlun-p800/tune-qwen3-32b-kunlun-p800-tp1.md
  locator: vllm/kunlun-p800/tune-qwen3-32b-kunlun-p800-tp1.md
  role: reference
- key: tune-qwen3-5-35b-a3b-kunlun-p800-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/kunlun-p800/tune-qwen3-5-35b-a3b-kunlun-p800-tp1.md
  locator: vllm/kunlun-p800/tune-qwen3-5-35b-a3b-kunlun-p800-tp1.md
  role: reference
- key: tune-scheduler
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/kunlun-p800/tune-scheduler.md
  locator: vllm/kunlun-p800/tune-scheduler.md
  role: reference
aliases:
- kunlun-p800-vllm-porting-and-tuning
- Kunlun P800 vLLM porting
- P800 vLLM tuning
- 昆仑芯 P800 Qwen3 调优
- Kunlun
- Kunlunxin
- P800
- 昆仑芯
platforms:
- kunlun-p800
vendor: kunlun
hardware_binding: vendor_specific
claims:
- id: p800-vllm-env
  kind: doc
  section: 运行环境与迁移检查点
  scope:
    platforms:
    - kunlun-p800
    vendor: kunlun
    framework: vllm
  evidence:
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1
  - port-qwen3-8b-vllm-serving-full-tp1
  note: P800 vLLM 0.25.1；4B 环境 driver 5.0.21.26/Python 3.10.19/torch 2.9.0/transformers 5.5.3/triton 3.5.0；8B 环境 vllm 0.25.1/Python 3.10.19/torch 2.9.0+cu128；镜像 571375cb...；bfloat16/TP1/context 4096/eager；启动 --trust-remote-code --dtype bfloat16 --enforce-eager --max-model-len 4096；使用已有模型类与厂商设备插件，检查路径/设备映射/服务限制，无专属 kernel 改写证据；参考 cpu-fp32。
- id: p800-vllm-migration-results
  kind: doc
  section: Qwen3 4B/8B 迁移结果
  scope:
    platforms:
    - kunlun-p800
    vendor: kunlun
    framework: vllm
  evidence:
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1
  - port-qwen3-8b-vllm-serving-full-tp1
  note: 4B 下载 2de2439ea21b，参考/目标 token [12095,13,576,6722]，common_prefix 4、Top-5 5，2/2 完整覆盖；8B 下载 26028140be3e，两提示参考/目标 token 与 Top-5 5，前缀 4,4、2/2 完整覆盖；直接/打包最短前缀 4/4。
- id: p800-vllm-tuning
  kind: doc
  section: Qwen3-32B 与 Qwen3.5-35B-A3B 调优
  scope:
    platforms:
    - kunlun-p800
    vendor: kunlun
    framework: vllm
  evidence:
  - tune-qwen3-32b-kunlun-p800-tp1
  - tune-qwen3-5-35b-a3b-kunlun-p800-tp1
  note: 共同 workload 64 请求/并发 8/1024/128/seed 127/关 EOS；32B 基线 201.1953 → 候选四环境变量 323.1568 tok/s，终验 1.6084/1.5774/1.6231 中位 1.6084×，准确率 0.7；XPU 图捕获 +11.76%（0.1176）低于噪声阈值 0.1199 回退；block-size=32 与冻结环境冲突被拒；35B 基线 175.2583 → 8208/8 187.2636，终验 1.0655/1.0667/1.0642 中位 1.0655×，准确率 0.96；21 组合、4104+8 185.5287 未晋升、更早 1.0737× 被拒收；两例均超 3% 未达 2.0×，accepted，设备校验 unverified（worker 覆盖不完整）。
- id: p800-vllm-scheduler-obs
  kind: doc
  section: 历史调度实验与调优观察
  scope:
    platforms:
    - kunlun-p800
    vendor: kunlun
    framework: vllm
  evidence:
  - tune-scheduler
  - tune-observations
  note: qwen3-32b 1024x128-c8 stock 198.86，16384→194.13（0.976×），4096→192.00（0.966×），params server_args 16384，依赖 Python 3.10/torch unknown/vllm 0.25.1；Qwen3-32B vLLM 0.25.1 rejected（循环预算耗尽），指纹 92c7da16f32323a9、镜像 571375cb、workload c81c4ffa、null speedup 非零性能，不能跨行/跨负载推断。
- id: p800-vllm-boundary
  kind: doc
  section: 历史边界与证据缺口
  scope:
    platforms:
    - kunlun-p800
    vendor: kunlun
    framework: vllm
  evidence:
  - port-qwen3-4b-instruct-2507-vllm-serving-tp1
  - port-qwen3-8b-vllm-serving-full-tp1
  - tune-observations
  - tune-qwen3-32b-kunlun-p800-tp1
  - tune-qwen3-5-35b-a3b-kunlun-p800-tp1
  - tune-scheduler
  note: 6 篇 reference_only 历史快照；迁移直接/打包/独立参考分别核对；调优仅固定 workload、未达 2.0×、设备校验 unverified（worker 覆盖不完整）；无端到端吞吐/配对基线或专属 kernel 改写证据。
gaps:
- 6 篇源文档为固定快照 47faf935 的 reference_only 历史快照，未在 P800 目标机独立复验；直接运行、打包运行与独立参考需分别核对。
- 迁移两例仅验证模型路径、设备映射与服务限制，归档没有提供该模型专属内核改写的证据；独立参考为 cpu-fp32，无配对基线吞吐。
- 调优记录仅在固定 workload（64 请求、并发 8、1024/128、seed 127）下成立；该轮设备校验状态为 unverified（worker 覆盖不完整），且未达到 2.0× 目标。
---
# Kunlun 昆仑芯 P800 vLLM 迁移与调优记录（vLLM 0.25.1：Qwen3 4B/8B、Qwen3-32B、Qwen3.5-35B-A3B）

本卡汇总昆仑芯 P800 上 **vLLM 0.25.1** 的 6 篇 **reference_only 历史快照**：两篇迁移验证与四篇调优/调度记录。数字均为原记录观测；rejected/draft 不等于验收通过，调优倍率仅限指定 workload。

## 运行环境与迁移检查点

- **P800 栈**：vLLM **0.25.1**；Qwen3-4B 环境为 driver 5.0.21.26、Python 3.10.19、torch 2.9.0、transformers 5.5.3、triton 3.5.0、vllm 0.25.1；Qwen3-8B 环境为 vllm 0.25.1、Python 3.10.19、torch 2.9.0+cu128；镜像均为 `sha256:571375cb01d77a3beebca6d43eefb4a4d0705d06df9b6f60b0405e96ce6d4fa9`。
- **统一配置**：两例均 bfloat16、TP1、上下文 4096、强制 eager；启动参数 `--trust-remote-code --dtype bfloat16 --enforce-eager --max-model-len 4096`。
- **迁移检查点**：使用已有模型类加载完整权重，沿用厂商设备插件；检查集中在模型路径、设备映射与服务限制；归档未提供模型专属内核改写证据。独立参考为 **cpu-fp32**；2 条对照均覆盖完整参考序列。

## Qwen3 4B/8B 迁移结果

- **Qwen3-4B-Instruct-2507**（下载版本 `2de2439ea21b`）：`The capital of France is` 的 stream=false/true 与打包初测/复核中，参考与目标 token 均为 `[12095,13,576,6722]`，common_prefix=4，首步 Top-5 交集=5；2 条对照前缀 4,4、Top-5 5,5，2/2 覆盖完整参考序列。
- **Qwen3-8B**（下载版本 `26028140be3e`）：`The capital of France is` 参考 `[12095,13,576,6722]`、目标 `[12095,13,576,6722,315,15344,374,21718]`，Top-5 交集 5；`The largest planet in our solar system is` 参考 `[49689,13,1084,702]`、目标 `[49689,13,1084,702,264,3072,315,220]`，Top-5 交集 5；2 条对照前缀 4,4、Top-5 5,5，2/2 覆盖完整参考序列。
- 两例直接/打包最短匹配前缀均为 4/4 token；判定从第一个 token 起逐位比较，首次不等即停止累计前缀，Top-5 取集合交集大小。

## Qwen3-32B 与 Qwen3.5-35B-A3B 调优

- **共同 workload**：TP1、BF16、64 个随机请求、并发 8、输入 1024、输出 128、seed 127、关闭 EOS 提前停止；基线强制 eager 且无快路径环境变量。
- **Qwen3-32B**（vLLM 0.25.1，PyTorch 2.9.0+cu128，镜像 `571375cb…`）：基线中位数 **201.1953 tok/s**；候选 `FAST_RANDOM_SAMPLE=1`、`XFT_USE_FAST_SWIGLU=1`、`XMLIR_ENABLE_FAST_FC=1`、`XPU_USE_FAST_SWIGLU=1` → **323.1568 tok/s**；终验三对参考/候选 `187.56→301.68`、`187.90→296.40`、`187.86→304.92`，倍率 **1.6084 / 1.5774 / 1.6231**，中位数 **1.6084×**；终验准确率 0.7（35/50）。超过 3% 门槛但**未达到 2.0× 目标（accepted）**。
- **Qwen3-32B 边界实验**：单独 `XMLIR_FORCE_USE_XPU_GRAPH=1` 中位数 361.1621（较上一级 +11.76%），但该轮记录噪声阈值 0.1199，增益 0.1176 低于阈值而**回退**，不能写成 +11.76% 收益；叠加 `XPU_USE_TRITON_KERNEL` / `FUSED_QK_ROPE_OP` 分别为 359.7559 / 360.3675；`block-size=32` 因与冻结工作负载环境冲突被拒。该轮设备校验状态为 unverified（worker 覆盖不完整）。
- **Qwen3.5-35B-A3B**（完整 BF16 文本模型，同环境）：基线中位数 **175.2583 tok/s**；候选 `max-num-batched-tokens=8208`、`max-num-seqs=8` → **187.2636 tok/s**；终验倍率 **1.0655 / 1.0667 / 1.0642**，中位数 **1.0655×**；准确率 0.96 不变；超过 3% 门槛但**未达到 2.0× 目标（accepted）**。共尝试 21 个组合：`4104+max-num-seqs=8` 得 185.5287（约 +5.86%）保留未晋升；最大序列数 9/10/11/12/14/16 或批次预算 16392/12288/6144/3080 等大多低于门槛或测量失败；更早同配置曾给 1.0737× 终验但被拒收。该轮设备校验状态为 unverified（worker 覆盖不完整）。
- **离线核对**：32B `323.1568/201.1953≈1.606`，终验 1.608409/1.577377/1.623136 中位数 1.608409；XPU 图捕获增益 `0.1176 < 0.1199` 必须回退；35B 基线冻结 stock 批次预算 2048、序列上限 8，候选对齐 `8×1024+16=8208` 并保持序列上限 8，`187.2636/175.2583≈1.0685`，终验中位数 1.065484，准确率 0.96 不变。

## 历史调度实验与调优观察

- **调度实验**（每行只在原记录内部比较，不能跨行推断芯片速度）：`kunlun-p800 · qwen3-32b` · 1024x128-c8 · stock **198.86 tok/s**；`max-num-batched-tokens=16384` → **194.13（0.976×）**；`max-num-batched-tokens=4096` → **192.00（0.966×）**；参数节选 `server_args: max-num-batched-tokens=16384`（`prefill_budget_headroom.json`）。依赖记录 Python 3.10、torch unknown、vllm 0.25.1；相同模型其他提交可能不同，未记录值不得推定为默认版本。
- **观察记录**：`Qwen/Qwen3-32B` · vLLM 0.25.1 · rejected · 循环预算耗尽 · 未记录非空参数；指纹 `92c7da16f32323a9`，镜像 `571375cb…`，workload `c81c4ffa…`，`speedup_vs_baseline: null` 不代表零性能；rejected 表示未接受。

## 历史边界与证据缺口

- 6 篇均为固定快照 `47faf935` 的 **reference_only 历史快照**；迁移例的直接运行、打包运行与独立参考精度须分别核对；调优例仅在固定 workload 下成立。
- 调优两例仅记录 accepted 状态与终验倍率，均未达到 2.0× 目标且设备校验状态 unverified（worker 覆盖不完整）；不能写成验收通过或跨工作负载收益。
- 迁移一例仅证明模型路径、设备映射与 token 级输出匹配，无端到端吞吐或配对基线结论；无模型专属内核改写证据。
