---
type: Guide
title: Ascend 910B2 vLLM 服务调优与对照实验（Qwen3-8B DP2/跨框架、DeepSeek-V4.1-Flash TP8、调度参数与冻结负载）
description: 汇总 Ascend 910B2 上 6 篇 vLLM 服务调优历史记录：Qwen3-8B 七组并行/算子/跨框架对照（仅 DP2 通过，配对总吞吐 1.2272×）、延迟与算子微基准、DeepSeek-V4.1-Flash TP8 进展（22.5125→159.3265 tok/s，约 7.08×，状态 rejected）、BF16 direct-mm-a1 数值通过但端到端回退、调度参数实验与 Qwen4-35B-A3B 冻结负载；全部 reference_only 历史资料。
tags:
- task.optimization
- task.validation
- topic.model_serving
- topic.performance
- topic.parallelism
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: qwen3-8b-serving-comparison
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/qwen3-8b-serving-comparison.md
  locator: vllm/ascend-910b2/qwen3-8b-serving-comparison.md
  role: reference
- key: tune-deepseek-v41-flash-ascend-910b2-tp8
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/tune-deepseek-v41-flash-ascend-910b2-tp8.md
  locator: vllm/ascend-910b2/tune-deepseek-v41-flash-ascend-910b2-tp8.md
  role: reference
- key: tune-direct-mm-a1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/tune-direct-mm-a1.md
  locator: vllm/ascend-910b2/tune-direct-mm-a1.md
  role: reference
- key: tune-observations
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/tune-observations.md
  locator: vllm/ascend-910b2/tune-observations.md
  role: reference
- key: tune-scheduler
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/tune-scheduler.md
  locator: vllm/ascend-910b2/tune-scheduler.md
  role: reference
- key: workload-qwen4-35b-a3b-ascend-1024x128-c32
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ascend-910b2/workload-qwen4-35b-a3b-ascend-1024x128-c32.md
  locator: vllm/ascend-910b2/workload-qwen4-35b-a3b-ascend-1024x128-c32.md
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
- Qwen3-8B
- DP2
- TP2
- SGLang
- LMDeploy
- DeepSeek-V4.1-Flash
- W4A8
- HCCL_BUFFSIZE
- Qwen4-35B-A3B
- 调度参数
- max-num-batched-tokens
- chunked prefill
- GPU 利用率
claims:
- id: qwen3-8b-comparison
  kind: doc
  section: Qwen3-8B 并行/算子/跨框架对照
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - qwen3-8b-serving-comparison
  note: 2026-12-03T10:15+08:00 汇总七组对照，另有 TP2 默认图模式启动失败：两个 NPU rank 完成权重分片后于 ACL Graph 捕获结束触发 ERR00100，无有效吞吐，汇总时不得填 0 参与平均。目标 Ascend 910B2，同一 Qwen3-8B BF16 权重；负载为 256 随机请求、1024 输入、512 强制输出、并发 32、种子 0、预热 32；GSM8K 固定前 200 题、允许下降 2 个百分点；vLLM 0.30.0 + vLLM-Ascend 0.30.0rc2，SGLang 固定镜像 v0.5.13.post1-cann9.0.0-910b，LMDeploy 0.8.0 Ascend PyTorch eager、上下文上限 2048。仅 DP2 通过吞吐、精度与三对复测门禁：1,064.72→1,198.64 tok/s（GSM8K 92.0%→92.5%）、初筛 +12.58%/门槛 4.60%、三对 1.2272×/1.2292×/1.1986×、配对中位 1.2272×；相对 DP1 总吞吐提升约 22.7%、每卡 61.4%，未达 1.5× 目标。TP2 eager（0.8333×）、批 token 上限 4096（0.9798×）、关闭前缀缓存、BF16 Linear→MatMul、vLLM→SGLang（0.9558×）、vLLM→LMDeploy（0.5245×）均未通过。DP2 TTFT p50/p99 464.72/2,056.03→346.23/810.85 ms、TPOT 29.08/30.84→25.98/29.34 ms。卡 7 独立热点采样 MatMulV2 39.48%、MatMulV3 27.60%；4 组显式 torch.mm 微基准数值通过但均略慢（118.80→123.20、113.27→115.01、180.23→182.61、252.68→256.97 μs）。离线核对：DP2 三对比值排序中位 1.2272，/2=0.6136；初筛 1198.64/1064.72≈1.1258 与三对口径不同。
- id: deepseek-v41-flash-tp8-and-direct-mm
  kind: doc
  section: DeepSeek-V4.1-Flash TP8 进展与回退记录
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - tune-deepseek-v41-flash-ascend-910b2-tp8
  - tune-direct-mm-a1
  note: DeepSeek-V4.1-Flash-W4A8-PerChannel 在 Ascend 910B2 TP8、vLLM 0.34.0、PyTorch 2.13.0+cpu、镜像 sha256:1501b4c6... 上：64 随机请求、并发 8、输入 1024/输出 128、seed 127、关闭 EOS 提前停止、准确率 1.0（50/50）。基线中位 22.5125 tok/s；候选 async-scheduling=true、compilation-config={"cudagraph_mode":"FULL_DECODE_ONLY","mode":3}、enforce-eager=false、swa-bounded-replay=false 中位 159.3265 tok/s（约 7.08×）；HCCL_BUFFSIZE=4096 单独 24.0154（相对基线 +6.68%）；噪声阈值 0.0438；dspark 投机解码 5 tokens 为 20.4089（相对基线 −9.34%）回退；额外 NPU graph+多流重叠组合被拒（new_path）；本轮停在 final_reserve_reached、没有终验配对与复核，状态 rejected。Qwen3-8B BF16 direct-mm-a1 的 8 个数值用例均通过，未独立验证的微基准倍率约 0.975，端到端增益约 −0.55%（−0.005485198029761329），按低于噪声门槛（below-noise-threshold）规则回退，状态 rejected；记录 SHA-256 2935195e...，source_sha256 22a63f13...。
- id: scheduler-and-frozen-workload
  kind: doc
  section: 调度参数与 Qwen4-35B-A3B 冻结工作负载
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - tune-scheduler
  - workload-qwen4-35b-a3b-ascend-1024x128-c32
  note: 调度实验（deepseek-v2-lite 与 glm-5.3-flash，负载 1024x128-c32，python 3.12.13、torch 2.13.0+cpu）：deepseek-v2-lite stock 414.97 tok/s，enable-chunked-prefill=True+max-num-batched-tokens=32768+max-num-seqs=32 → 422.88（1.019×），16384+32 → 423.27（1.020×）；glm-5.3-flash stock 151.28 → max-num-batched-tokens=32768 得 151.67（1.003×）、16384 得 152.15（1.006×）；有效候选均未通过原筛选门槛，行内比较不可跨行推断芯片速度。Qwen4-35B-A3B 冻结负载（wopeizl/tuner@c83909d4 的 workloads.json，SHA256 e0d7ea41...）：4 卡基线、完整 40 层 BF16 Qwen4-35B-A3B 多模态权重、TP4、language_model_only（无视觉塔）；model config 源 SHA-256 14f1a743，vllm_config/config.json 仅改 model_type=qwen4_exp 以加载 Qwen4ExpConfig，tokenizer-compat 提供文本分词器；需可写 runtime-config 路径供 vllm-ascend 0.34 可观测，线性注意力层在 ACL 全图参数更新下无可执行 attention backend 故强制 eager。可调 flags：max-num-seqs、max-num-batched-tokens、enable-chunked-prefill。测量：128 随机 prompts、输入 1024/输出 128、并发 32、seed 127、warmup 32、holdout_seed 761、ignore_eos=true、metric=output_throughput、target_speedup 2.0；算术检查 50 题（如 arithmetic-01→9、arithmetic-17→48、arithmetic-29→4、arithmetic-42→9、arithmetic-50→78），max_drop 0.02、max_tokens 24、算术集 SHA-256 6a010c72...。基线参数含 distributed-executor-backend=mp、dtype=bfloat16、enforce-eager=true、hf-config-path=/model/vllm_config、hf-overrides、max-model-len=4096、model-impl=vllm、tensor-parallel-size=4、tokenizer=/model/tokenizer-compat。
- id: historical-stop-reasons-and-baselines
  kind: doc
  section: 历史停止原因、噪声门槛与回退规则
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - tune-observations
  note: 历史运行摘要（Result SHA-256 965c33ed...）：accepted=False、baseline.accuracy=0.86、baseline.median=140.10584925432966、final_verification.reason=no_selected_candidate、status=not_attempted、停止原因字段为 cycles_exhausted；6 个模型（MiniMaxAI/MiniMax-M3、Qwen/Qwen4-35B-A3B、Qwen3-8B、deepseek-v2-lite-chat、metax-tech--GLM-5.3-Flash-W8A8、zai-org/GLM-5.3-BF16）均为 vLLM 0.34.0、rejected，其中 Qwen3-8B 停止原因为 final_reserve_reached。各条 speedup_vs_baseline 为 null（空倍率不代表零性能），不同 workload_fingerprint/image_id 的观测不能合并为同一轮；rejected 表示未接受，draft/observed 不能作为验收结论。
- id: serving-tuning-history-boundary
  kind: doc
  section: 历史边界与复测条件
  scope:
    platforms:
    - ascend-910b2
    framework: vllm
    vendor: ascend
  evidence:
  - qwen3-8b-serving-comparison
  - tune-deepseek-v41-flash-ascend-910b2-tp8
  - tune-direct-mm-a1
  - tune-scheduler
  - tune-observations
  - workload-qwen4-35b-a3b-ascend-1024x128-c32
  note: 以上均为 reference_only 历史记录；结论只适用记录的单机模型、软件栈与负载（Qwen3-8B 未测 PP、更高并行度、量化、多机、不同前缀复用率与其他调参）；rejected/未终验的候选不得写成 accepted，冻结负载规格只是历史上下文。
gaps:
- 6 篇来源均为固定快照 47faf9358036fd01524cb544ad00fd7fec2eb6c1 中的 reference_only 历史调优记录，未在当前 Ascend 910B2 目标机独立复验。
- Qwen3-8B 对照的随机请求生成器、请求原文与逐请求样本未留存，无法重算分位数或复现请求；缺随机负载生成器时不能复原该轮。
- DeepSeek-V4.1-Flash TP8 为 rejected 进展记录，无终验配对与复核；Qwen4-35B-A3B 为冻结历史负载规格，需按当前请求的有效 flags 核对。
- tune-scheduler 各行有效候选均未通过原筛选门槛，缺测保留为缺测，不能跨行推断芯片速度；tune-observations 中 speedup_vs_baseline 为空不代表零性能。
---
# Ascend 910B2 vLLM 服务调优与对照实验（Qwen3-8B DP2/跨框架、DeepSeek-V4.1-Flash TP8、调度参数与冻结负载）

本卡汇总 6 篇 Ascend 910B2 vLLM 服务调优历史记录。全部内容来自固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1`，为 `reference_only` 历史资料，未在当前目标机独立复验；rejected 表示未接受，历史停止原因只用于查找复验条件。

## Qwen3-8B 并行/算子/跨框架对照

- **口径**：2026-12-03T10:15+08:00 汇总七组对照，另保留 TP2 默认图模式启动失败（两个 NPU rank 完成权重分片后于 ACL Graph 捕获结束触发 ERR00100，无有效候选吞吐，计算平均时不得填 0）。目标 Ascend 910B2，同一 Qwen3-8B BF16 权重；负载 256 个随机请求、1024 输入、512 强制输出、并发 32、种子 0、预热 32；GSM8K 固定前 200 题，允许准确率下降 2 个百分点；vLLM 0.30.0 + vLLM-Ascend 0.30.0rc2，DP2 用默认图模式与两个本地副本；TP eager 两侧启用 eager 并关闭自定义 all-reduce；SGLang 用固定镜像 `v0.5.13.post1-cann9.0.0-910b`；LMDeploy 0.8.0 用 Ascend PyTorch eager、上下文上限 2048、同一 no-thinking 模板。初筛吞吐门槛取 3% 与三倍基线变异系数的较大值；并行及跨框架组即使初筛未过也完成三对复测。

| 对照 | 卡 | 基线 → 候选 tok/s | GSM8K | 初筛增益 / 门槛 | 三对加速比 | 配对中位 | 门禁 |
|---|---|---|---|---|---|---|---|
| DP2 | 0→0、5 | 1,064.72 → 1,198.64 | 92.0% → 92.5% | +12.58% / 4.60% | 1.2272× / 1.2292× / 1.1986× | 1.2272× | 通过 |
| TP2 eager | 3→3、4 | 392.48 → 365.68 | 93.0% → 92.0% | −6.83% / 3.95% | 0.8917× / 0.8333× / 0.8246× | 0.8333× | 未通过 |
| 批 token 上限 4096 | 6 | 1,046.44 → 1,080.44 | 91.5% → 93.5% | +3.25% / 3.00% | 0.9798× / 0.8825× / 1.0198× | 0.9798× | 未通过 |
| 关闭前缀缓存 | 5 | 1,044.94 → 1,062.17 | 92.0% → 91.5% | +1.65% / 3.00% | 初筛后结束 | — | 未通过 |
| BF16 Linear → MatMul | 7 | 1,081.00 → 1,066.41 | 92.5% → 92.5% | −1.35% / 4.26% | 初筛后结束 | — | 未通过 |
| vLLM → SGLang | 2 | 1,038.06 → 960.43 | 92.0% → 92.5% | −7.48% / 6.33% | 0.9799× / 0.9558× / 0.9387× | 0.9558× | 未通过 |
| vLLM → LMDeploy | 1 | 1,046.92 → 575.97 | 91.5% → 92.0% | −44.98% / 5.96% | 0.5263× / 0.5159× / 0.5245× | 0.5245× | 未通过 |

- **结论**：DP2 是本轮唯一通过吞吐、精度和三对复测门禁的候选；相对 DP1 配对总吞吐提升约 22.7%，每卡吞吐为 61.4%，未达到预设 1.5× 总吞吐目标。延迟（ms，请求级 p50/p99，跨重复测量取中位）：DP2 TTFT 464.72/2,056.03 → 346.23/810.85、TPOT 29.08/30.84 → 25.98/29.34；TP2 eager TTFT 409.77/2,111.90 → 375.65/1,341.00、TPOT 80.35/82.61 → 86.85/87.75；批 token 上限 4096 为 401.10/2,036.94→657.26/1,848.26（TPOT 29.67/30.85→28.47/29.81）；关闭前缀缓存 401.14/2,041.13→401.87/2,052.72；BF16 Linear→MatMul 400.16/2,031.33→400.18/1,932.38；vLLM→SGLang 401.75/2,048.90→1,475.84/6,041.57；vLLM→LMDeploy 400.65/2,067.99→3,139.16/3,848.86。
- **算子微基准与失败证据**：固定候选对 bias-free 二维 BF16 输入显式使用 `torch.mm`，形状 1×6144×4096（118.80→123.20 μs）、8×4096×4096（113.27→115.01）、32×4096×12288（180.23→182.61）、128×24576×4096（252.68→256.97），数值检查均通过但服务未过初筛。卡 7 独立热点采样中 MatMulV2 与 MatMulV3 分别占采样算子耗时 39.48% 与 27.60%，原生优化流程在产出补丁前超时。LMDeploy 首次实测暴露 streaming usage 兼容问题，复测统一 usage 帧规范化；SGLang 与 vLLM 镜像的框架依赖和 CANN 运行时不同，跨框架结果只适用于记录的完整软件栈。
- **离线核对**：DP2 三对总吞吐比排序后中位 1.2272，除以 2 得每卡 0.6136；初筛 `1198.64/1064.72≈1.1258` 与三对复测口径不同；TP2 图捕获失败时不得填 0 参与平均。随机请求生成器、请求原文与逐请求样本缺失，不能复原请求或重算分位数。

## DeepSeek-V4.1-Flash TP8 进展与回退记录

- **DeepSeek-V4.1-Flash（rejected 进展记录）**：Ascend 910B2 TP8、vLLM 0.34.0、PyTorch 2.13.0+cpu、镜像 `sha256:1501b4c60299c8e45946cb06046d3e77ca0d7381c7100159023a68238546fd00`；DeepSeek-V4.1-Flash-W4A8-PerChannel，64 个随机请求、并发 8、输入 1024/输出 128、seed 127、关闭 EOS 提前停止、准确率 1.0（50/50）。基线中位 **22.5125 tok/s**；候选 `async-scheduling=true`、`compilation-config={"cudagraph_mode":"FULL_DECODE_ONLY","mode":3}`、`enforce-eager=false`、`swa-bounded-replay=false` 中位 **159.3265 tok/s**（约 **7.08×** 基线）；`HCCL_BUFFSIZE=4096` 单独 24.0154（相对基线约 +6.68%）；噪声阈值 0.0438，两者均越过阈值。`dspark` 投机解码 5 tokens 中位 20.4089（相对基线约 −9.34%）回退；额外 NPU graph 与多流重叠组合被拒（new_path）。本轮停在 final_reserve_reached、没有终验配对与复核，状态 rejected；不能写成 accepted。
- **Qwen3-8B BF16 direct-mm-a1**：8 个数值用例均通过；未独立验证的微基准倍率约 0.975，端到端增益约 −0.55%（`-0.005485198029761329`），按低于噪声门槛（below-noise-threshold）规则回退，状态 rejected；记录 SHA-256 `2935195e0586041b5bebf7fbb0c5cd47d9d34c09f9fb889a01c56325d523b0b7`，source_sha256 `22a63f136f38c1b6487f4fb1a11fdda6cc96e88bd5722841411cbb79695984c2`。数值规则与整模回退需要分开复核。

## 调度参数与 Qwen4-35B-A3B 冻结工作负载

| 芯片与模型 | 工作负载 | stock tok/s | 参数与候选 tok/s（相对 stock） |
|---|---|---|---|
| ascend-910b2 · deepseek-v2-lite | 1024x128-c32 | 414.97 | `enable-chunked-prefill=True, max-num-batched-tokens=32768, max-num-seqs=32` → 422.88（1.019×）；同参数 16384 → 423.27（1.020×） |
| ascend-910b2 · glm-5.3-flash | 1024x128-c32 | 151.28 | `max-num-batched-tokens=32768` → 151.67（1.003×）；`16384` → 152.15（1.006×） |

- 调度表的每份记录只在行内比较、不能跨行推断芯片速度；各有效候选均未通过原筛选门槛，缺测保留为缺测。两行环境均为 python 3.12.13（GCC 11.4.0）、torch 2.13.0+cpu，相同模型的其他提交可能不同，未记录值不得推定为默认版本。
- **Qwen4-35B-A3B 冻结负载**（`qwen4-35b-a3b-ascend-1024x128-c32`，来自 wopeizl/tuner@c83909d4af31e6269d90dddde23c8f09f8ae12ae 的 config/workloads.json，SHA256 `e0d7ea41fe04f2285404b05cfbec8d3ca468e64c22c04fe4c2a557fc238ddac0`）：完整 40 层 BF16 Qwen4-35B-A3B 多模态 checkpoint、四卡张量并行、`language_model_only`，使完整文本图不运行视觉塔。模型 config 保留源 SHA-256 `14f1a743`；`vllm_config/config.json` 是完整 config 副本，唯一改动 `model_type=qwen4_exp`，让 vLLM 加载 Qwen4ExpConfig，`tokenizer-compat` 提供文本分词器。只读源挂载需要可写 runtime-config 路径供 vllm-ascend 0.34 可观测；由于 ACL 全图参数更新对线性注意力层没有可执行 attention backend，必须启用 eager。tuning flags：`max-num-seqs`、`max-num-batched-tokens`、`enable-chunked-prefill`。
- **基线参数与测量**：`{"distributed-executor-backend":"mp","dtype":"bfloat16","enforce-eager":true,"hf-config-path":"/model/vllm_config","hf-overrides":{"architectures":["Qwen4ExpForConditionalGeneration"],"language_model_only":true,"model_type":"qwen4_exp"},"max-model-len":4096,"model-impl":"vllm","tensor-parallel-size":4,"tokenizer":"/model/tokenizer-compat"}`（`/model` 表示模型挂载点，原运行时配置路径不是可移植参数）。测量：accuracy concurrency 1、max_drop 0.02、max_tokens 24、mode arithmetic、sha256 `6a010c72...`；benchmark dataset random、holdout_seed 761、ignore_eos=true、input_len 1024、output_len 128、max_concurrency 32、num_prompts 128、seed 127、warmup_prompts 32；metric output_throughput；gate target_speedup 2.0；secondary metrics 为 median/p99 TTFT、median/p99 TPOT。算术检查集共 50 题（如 arithmetic-01："Maya has 16 pencils and gives 7 to Leo. How many pencils does Maya have left?" 期望 9；arithmetic-17：边长 12 正方形周长 48；arithmetic-29：24 纸杯蛋糕半数巧克力、三分之一香草、其余柠檬 → 4；arithmetic-42：周日 15 km、周一为一半加 1.5 km → 9；arithmetic-50：六层每层 14 间、关闭 6 间 → 78），题目按原表顺序给出，验收仍需原评分规则。

## 历史停止原因、噪声门槛与回退规则

- **历史运行摘要**（Result SHA-256 `965c33ed33b08a6a0c9d9fae2eb5602979a82a88da84e285b8d6da3d259c778a`）：accepted=False、baseline.accuracy=0.86、baseline.median=140.10584925432966、final_verification.reason=no_selected_candidate、final_verification.status=not_attempted、停止原因字段为 `cycles_exhausted`。
- **6 个模型均为 rejected（vLLM 0.34.0）**：MiniMaxAI/MiniMax-M3（镜像 b39b4a90...，fingerprint 9748d336...）、Qwen/Qwen4-35B-A3B（镜像 1501b4c6...，fingerprint d5e6565a...）、Qwen3-8B（镜像 b39b4a90...，fingerprint 6ad0a179...，停止原因 `final_reserve_reached`）、deepseek-v2-lite-chat（镜像 1501b4c6...，fingerprint 4ff32acd...）、metax-tech--GLM-5.3-Flash-W8A8（镜像 1501b4c6...，fingerprint a8a70462...）、zai-org/GLM-5.3-BF16（镜像 b39b4a90...，fingerprint af2a3d9d...）；各条 speedup_vs_baseline 为 null（空倍率不代表零性能）。不同指纹的观测不能合并为同一轮；rejected 表示未接受，draft 和 observed 不能作为验收结论。
- **噪声与判定规则**：初筛吞吐门槛取 3% 与三倍基线变异系数的较大值；DeepSeek-V4.1-Flash 记录噪声阈值 0.0438；direct-mm-a1 的端到端 −0.55% 按低于噪声门槛规则回退。微基准倍率未独立验证时不能替代整模对照。

## 历史边界与复测条件

- 6 篇来源均为 `reference_only` 历史记录，未在当前 Ascend 910B2 目标机独立复验；Qwen3-8B 结论仅适用记录的单机模型与负载，未测 PP、更高并行度、量化、多机、不同前缀复用率与候选框架内部其他调参。
- 冻结工作负载只是历史上下文，实际复测须核对当前请求的有效 flags；rejected/未终验候选（DeepSeek-V4.1-Flash、direct-mm-a1）不得写成 accepted；`Qwen4-35B-A3B` 原配置中的挂载位置不是可移植参数。
