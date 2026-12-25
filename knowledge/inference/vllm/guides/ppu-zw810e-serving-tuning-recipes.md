---
type: Guide
title: PPU-ZW810E vLLM 服务调优与历史观测记录
description: 汇总 PPU-ZW810E（平头哥 T-Head）8 篇 vLLM 0.27.0 / PyTorch 2.13.0（PPU SDK 2.2.0 镜像）服务调优/观测历史快照：glm-4.5-air、qwen3.5-35b-a3b、qwen3-8b、sage-a1-5、sage-evolve-35b 的配对倍率与回退项，调度 token 预算扫描、rejected/基线失败观测与 MiniMax-M3 AWQ 240.3 GiB/TP4/block-size 128 负载规格；全部为 reference_only 历史数据，含未验证设备门禁，尚未在当前目标机复验。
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
- key: tune-glm-4-5-air-ppu-zw810e-tp8
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/tune-glm-4-5-air-ppu-zw810e-tp8.md
  locator: vllm/ppu-zw810e/tune-glm-4-5-air-ppu-zw810e-tp8.md
  role: reference
- key: tune-observations
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/tune-observations.md
  locator: vllm/ppu-zw810e/tune-observations.md
  role: reference
- key: tune-qwen3-5-35b-a3b-ppu-zw810e-tp4
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/tune-qwen3-5-35b-a3b-ppu-zw810e-tp4.md
  locator: vllm/ppu-zw810e/tune-qwen3-5-35b-a3b-ppu-zw810e-tp4.md
  role: reference
- key: tune-qwen3-8b-ppu-zw810e-tp1
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/tune-qwen3-8b-ppu-zw810e-tp1.md
  locator: vllm/ppu-zw810e/tune-qwen3-8b-ppu-zw810e-tp1.md
  role: reference
- key: tune-sage-a1-5-ppu-zw810e-tp2
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/tune-sage-a1-5-ppu-zw810e-tp2.md
  locator: vllm/ppu-zw810e/tune-sage-a1-5-ppu-zw810e-tp2.md
  role: reference
- key: tune-sage-evolve-35b-ppu-zw810e-tp4
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/tune-sage-evolve-35b-ppu-zw810e-tp4.md
  locator: vllm/ppu-zw810e/tune-sage-evolve-35b-ppu-zw810e-tp4.md
  role: reference
- key: tune-scheduler
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/tune-scheduler.md
  locator: vllm/ppu-zw810e/tune-scheduler.md
  role: reference
- key: workload-minimax-m3-ppu-1024x128-c32
  snapshot: tuner-knowledge-multivendor-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/ppu-zw810e/workload-minimax-m3-ppu-1024x128-c32.md
  locator: vllm/ppu-zw810e/workload-minimax-m3-ppu-1024x128-c32.md
  role: reference
aliases:
- PPU
- ZW810E
- T-Head
- 平头哥
- ppu-zw810e-serving-tuning-recipes
- PPU vLLM 调优
- ZW810E serving tune
platforms:
- ppu-zw810e
vendor: ppu
hardware_binding: vendor_specific
claims:
- id: ppu-tune-conditions
  kind: doc
  section: 评测条件与镜像边界
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
    framework: vllm
  evidence:
  - tune-glm-4-5-air-ppu-zw810e-tp8
  - tune-observations
  - tune-qwen3-5-35b-a3b-ppu-zw810e-tp4
  - tune-qwen3-8b-ppu-zw810e-tp1
  - tune-sage-a1-5-ppu-zw810e-tp2
  - tune-sage-evolve-35b-ppu-zw810e-tp4
  - tune-scheduler
  - workload-minimax-m3-ppu-1024x128-c32
- id: ppu-tune-accepted
  kind: doc
  section: 终验接受配方
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
    framework: vllm
  evidence:
  - tune-glm-4-5-air-ppu-zw810e-tp8
  - tune-qwen3-5-35b-a3b-ppu-zw810e-tp4
  - tune-qwen3-8b-ppu-zw810e-tp1
  - tune-sage-a1-5-ppu-zw810e-tp2
  - tune-sage-evolve-35b-ppu-zw810e-tp4
- id: ppu-tune-rejected
  kind: doc
  section: 回退与拒绝项
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
    framework: vllm
  evidence:
  - tune-glm-4-5-air-ppu-zw810e-tp8
  - tune-qwen3-5-35b-a3b-ppu-zw810e-tp4
  - tune-qwen3-8b-ppu-zw810e-tp1
  - tune-sage-a1-5-ppu-zw810e-tp2
  - tune-sage-evolve-35b-ppu-zw810e-tp4
  - tune-observations
- id: ppu-tune-scheduler-observations
  kind: doc
  section: 调度预算扫描与观测记录
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
    framework: vllm
  evidence:
  - tune-scheduler
  - tune-observations
- id: ppu-tune-minimax-workload
  kind: doc
  section: MiniMax-M3 AWQ 负载规格
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
    framework: vllm
  evidence:
  - workload-minimax-m3-ppu-1024x128-c32
- id: ppu-tune-gaps
  kind: doc
  section: 复测缺口
  scope:
    platforms:
    - ppu-zw810e
    vendor: ppu
    framework: vllm
  evidence:
  - tune-glm-4-5-air-ppu-zw810e-tp8
  - tune-observations
  - tune-qwen3-5-35b-a3b-ppu-zw810e-tp4
  - tune-qwen3-8b-ppu-zw810e-tp1
  - tune-sage-a1-5-ppu-zw810e-tp2
  - tune-sage-evolve-35b-ppu-zw810e-tp4
  - tune-scheduler
  - workload-minimax-m3-ppu-1024x128-c32
gaps:
- 全部 8 篇为 reference_only 历史 Tune 快照，尚未在当前目标机独立复验；accepted/rejected/observed 不是当前交付结论。
- 配对中位数与单臂中位数口径不同，seed/并发/请求数/长度/EOS 设置不完全一致，不能跨模型或跨负载比较基线或倍率。
- 设备侧门禁在多数记录为 unverified（profiler lost or incomplete trace 或 missing or invalid External id for gpu_memcpy）或未尝试；sage-a1-5 未达 2.0× 目标。
- sage-a1-5 早期 8.1994× 未收录于原始文件、此前 4 轮被拒收；调度扫描候选未通过原筛选门槛且缺测未补齐；minimax 观测均为负结论。
- MiniMax-M3 AWQ 负载的 240.3 GiB 权重、4 卡 TP4、block-size 128、Marlin/WNA16 与 50 题算术集须保持一致；镜像摘要仅标识配置。
---

# PPU-ZW810E vLLM 服务调优与历史观测记录

> 边界声明：本卡整理 8 篇 reference_only 历史 Tune 快照（源快照 `wopeizl/knowledge@47faf935`），仅用于查找复测条件；accepted/rejected/observed 状态与历史停止原因不能替代当前目标机的独立验收，不跨负载比较基线。

## 评测条件与镜像边界

- 主工具链：vLLM 0.27.0、PyTorch 2.13.0、镜像前缀 `sha256:55454f6df5e6…`（`tune-scheduler` 中 qwen3-8b 的 torch 为 `unknown`，python 3.12，其余两模型 python 3.12.3 [GCC 13.3.0]）。
- 模型工作负载：

| 模型 | TP | 请求/并发/输入/输出/seed | 准确率与其他条件 |
|---|---:|---|---|
| glm-4.5-air | TP8 | 128 req / c32 / 1024 / 128 / seed127 | 关闭 EOS 提前停止；指标 output_throughput；50 题算术 0.92 |
| qwen3.5-35b-a3b | TP4 | 64 req / c8 / 1024 / 128 / seed127 | 关闭 EOS 提前停止；准确率 0.96 |
| qwen3-8b | TP1 | 128 req / c32 / 1024 / 128 / seed129 | 关闭 EOS 提前停止；准确率 0.44；基线强制 eager |
| sage-a1-5 | TP2 | 64 req / c8 / 1024 / 128 / seed127（双方各 8 提示预热） | 早期固定 4096 上下文、mem 0.9、48/50；后续配对轮 64 req c8 |
| sage-evolve-35b | TP4 | 64 req / c8 / 1024 / 128 / seed127 | 关闭 EOS 提前停止；基线 acc 0.94；尝试阶段 acc 0.92（降 0.02，在 0.02 上限内） |
| MiniMax-M3 AWQ | TP4 | 128 req / c32 / 1024 / 128 / seed127 | 负载规格见下节；历史记录无最终接受 |

- 判定口径：每轮以 3 对交错 A/B 的配对中位数为结论；初筛单臂中位数与配对值口径不同（如 glm 第 3 轮单臂 1677.0804 / 341.1134 ≈ 4.916×，配对中位数为 3.4998×，不能互替）。3% 噪声门槛以下回退；目标 2.0×；glm 与 sage-evolve 明确准确率下降超过 0.02 即判失败。终验准确率与基线一致或下降在 0.02 内才通过。
- 历史记录中的设备侧门禁多为 unverified（profiler lost or incomplete trace）或未尝试（时间预算耗尽），复测前应核对设备执行位置与执行追踪。

## 终验接受配方

| 模型/轮次 | 基线中位 tok/s | 候选配置 | 候选中位 tok/s | 终验三组配对倍率 | 终验中位数 | 终验准确率 |
|---|---:|---|---:|---|---:|---:|
| glm-4.5-air 第 1 轮 | 346.8571 | `enforce-eager=false` | 1462.7456 | 2.8713 / 2.8713 / 2.8881 | **2.8713×** | 0.92 |
| glm-4.5-air 第 2 轮 | 332.2292 | `enforce-eager=false`, `max-num-batched-tokens=16384` | 1291.9249 | 2.5107 / 2.5019 / 2.4470 | **2.5019×** | 0.92 |
| glm-4.5-air 第 3 轮 | 341.1134 | `enforce-eager=false`, `max-num-batched-tokens=32768` | 1677.0804 | 3.4998 / 3.5456 / 3.4883 | **3.4998×** | 0.92 |
| qwen3.5-35b-a3b | 83.6876 | `enforce-eager=false` | 581.6449 | 6.9285 / 7.0326 / 7.0544 | **7.0326×** | 0.96 |
| qwen3-8b | 690.3090 | `enforce-eager=false` | 744.1559 | 1.0798 / 1.0882 / 1.0868 | **1.0868×** | 0.44 |
| sage-a1-5 后续第 1 轮 | 86.0302 | `enforce-eager=false` | 700.9976 | 8.1756 / 8.1600 / 8.1572 | **8.1600×** | 48/50 |
| sage-a1-5 后续第 2 轮 | 85.5246 | `enforce-eager=false` | 700.6494 | 8.2181 / 8.2130 / 8.2421 | **8.2181×** | 48/50 |
| sage-a1-5 后续第 3 轮 | 83.3499 | `enforce-eager=false` | 700.4611 | 8.3873 / 8.2437 / 8.1287 | **8.2437×** | 48/50 |
| sage-evolve-35b | 83.0010 | `enforce-eager=false` | 597.1414 | 7.1418 / 6.9766 / 7.0657 | **7.0657×** | 0.94 |

- glm-4.5-air：三轮均 accepted 且均达 2.0× 目标；第 2 轮同时保留 `compilation-config cudagraph_mode=FULL_DECODE_ONLY, mode=none` 的 1374.9645 但未晋升。`async-scheduling`、关闭前缀缓存、`block-size=64/32`、`max-num-seqs=32`、多种编译融合与图捕获组合均低于 3% 噪声门槛而回退；`glm4_moe_mtp` 与 `ngram_gpu` 投机解码因新路径被拒。前两轮设备侧门禁 unverified（profiler lost or incomplete trace），第三轮未尝试（时间预算耗尽），复测应核对设备执行位置。
- qwen3.5-35b-a3b：accepted 且达 2.0× 目标；单独 `async-scheduling=true` 84.1029 保留未晋升；`async-scheduling` 叠加编译栈 580.4742（-0.2%）、增加图捕获尺寸 577.4962（-0.7%）、`enable_qk_norm_rope_fusion` 578.8257（-0.5%）均回退；`qwen3_5_mtp` 因新路径被拒；设备侧门禁 unverified（profiler lost or incomplete trace）。
- qwen3-8b：accepted 且 improved（增益 1.0868× 超过 3% 门槛但未达 2.0× 目标）；尝试的 `enable-chunked-prefill=true`、`max-num-batched-tokens=2048`、`max-num-seqs=32` 组合 732.1558（较候选 -1.6%）；对齐到 8224、seqs 显式 32、关闭分块预填充到 8192 等低于 3% 门槛或回退；设备侧门禁 unverified（missing or invalid External id for gpu_memcpy）。
- sage-a1-5：早期一次进展记录（未通过最终验收）中 eager 3 次中位 85.4501、默认图编译 2 次中位 700.6432，初筛 8.1994×，50 题逐 token 一致（含两道错题）；后续 QK Norm+RoPE 融合 701.22（约 +0.08%）未过噪声门槛；该次试验未收录于 #112 原始文件，不作为草稿加速依据，原目标 1229.07 tok/s 未达到。后续 3 次独立运行（2026-12-20 至 2026-12-22，上表）均 accepted；此前还有 4 轮同配置运行测得 8.1795×、8.2234×、8.2271×、8.2358×，因设备追踪未验证或复核问题被拒收；MTP 投机解码、额外图捕获尺寸、QK Norm/RoPE 融合、sequence parallel、async scheduling 叠加、关闭分块预填充与 `block-size=64` 等均低于 3% 阈值、测量失败或被拒；设备侧门禁仍缺独立有效验证。
- sage-evolve-35b：accepted 且达 2.0× 目标；试过的 `async-scheduling=true` 单独 84.4460（+2.6%，低于 3% 门槛）、与图编译叠加 592.0057（-0.86%）、`compilation-config.pass_config.enable_sp=true` 597.0012（约 -0.02%）均回退；设备侧门禁 unverified（profiler lost or incomplete trace）。

## 回退与拒绝项

- 调度预算扫描（`tune-scheduler`，1024x128-c32，行内比较）：

| 模型 | stock tok/s | `max-num-batched-tokens=16384` | `max-num-batched-tokens=32768` |
|---|---:|---|---|
| deepseek-v2-lite | 643.60 | 597.64（0.929×） | 612.17（0.951×） |
| qwen3-32b | 187.50 | 208.31（1.111×） | 208.44（1.112×） |
| qwen3-8b | 2073.65 | 1471.77（0.710×） | 1470.19（0.709×） |

各行有效候选均未通过原筛选门槛，缺测保留为缺测；不能跨行推断芯片速度；参数节选来自 `batch_tokens_16k.json`（deepseek）、`prefill_budget_16k.json`（qwen3-32b）、`batch_tokens_16384.json`（qwen3-8b）；依赖见评测条件。
- 历史观测记录（`tune-observations`）：`minimax-m3-ppu-1024x128-c32` 共 5 条完整运行摘要，accepted 均为 False，final 均为 `no_selected_candidate` / `not_attempted`：`3f8a26ac…`（baseline.accuracy 0.38，baseline.median 159.08116797607644，轮次耗尽停止）、`4b0772cf…`（0.44，158.3381652008837，轮次耗尽停止）、`7288ffdf…`（基线失败停止）、`b009669e…`（基线失败停止）、`dcdb5466…`（0.42，158.00864373817498，轮次耗尽停止）。
- `tune-observations` 另列出 8 条 rejected 记录：Sage-A1.5 ×1、MiniMax-M3 AWQ INT4 compressed-tensors ×3、Qwen/Qwen3-32B ×1、Qwen/Qwen3-8B ×2、deepseek-v2-lite-chat ×1，均为 vLLM 0.27.0 rejected、未记录非空参数；按原记录前缀：`336b476d89c40bf6`（Qwen3-8B, wf `dc26d132…`）、`3c349c40b61f1b91`（MiniMax-M3 AWQ, wf `39fcb559…`）、`6888cfbf35dfcf20`（Qwen3-32B, wf `2e76041b…`）、`6faccd16e291f0ab`（deepseek-v2-lite-chat, wf `1f72328e…`）、`7122d7f32892a4fe`（MiniMax-M3 AWQ, 同 wf）、`82563a24741c7f57`（Sage-A1.5, wf `a368e311…`）、`9aaa5e3262efc19a`（Qwen3-8B, wf `773bdd87…`）、`b562b31a44cb6c04`（MiniMax-M3 AWQ, 同 wf）；image 均为 `55454f6d…`、speedup_vs_baseline 均为 null。
- 观测边界：不同指纹不能合并为同一轮；空倍率不代表零性能；rejected/draft/observed 不能作为验收结论。

## 调度预算扫描与观测记录

- 调度扫描表的适用负载固定为 `1024x128-c32`、随机数据集，模型与依赖分别记录；deepseek-v2-lite 与 qwen3-32b 依赖为 Python 3.12.3 (main, Oct 3 2026, 12:08:36) [GCC 13.3.0]、torch 2.13.0、vLLM 0.27.0；qwen3-8b 为 Python 3.12、torch unknown、vLLM 0.27.0。
- 扫描中 deepseek-v2-lite 与 qwen3-8b 的 16384/32768 预算相对 stock 均回退，仅 qwen3-32b 出现 1.111×/1.112× 的初筛提升，但该行有效候选仍未通过原筛选门槛；各行只在记录内部比较，不能据此跨模型推断芯片速度或确定默认预算。
- 观测记录部分给出 `minimax-m3-ppu-1024x128-c32` 的 accepted=False 与 `no_selected_candidate` / `not_attempted` 状态；其中两条因基线失败停止（无可评估基线），三条记录基线 accuracy 0.38/0.44/0.42 与 baseline.median 约 159.08/158.34/158.01 后以轮次耗尽停止。该负载的 5 条完整摘要与 8 条 rejected 指纹均保留在源文档，复测应重建同一负载与门槛。

## MiniMax-M3 AWQ 负载规格

- 资源与模型：完整 MiniMax-M3 AWQ INT4 checkpoint（compressed-tensors pack-quantized，240.3 GiB）运行在 4 张 PPU-ZW810E 卡上；`language_model_only` 跳过视觉塔，使冻结文本基准跑在完整 60 层语言模型上。`VLLM_PPU_ENABLE_MOE_MARLIN=1` 在 PPU 上为非对称 INT4 MoE 权重启用 Marlin；默认 WNA16 模拟路径要求对称权重。
- 注意力与 KV：MiniMax-M3 使用混合注意力，其稀疏注意力 kernel 要求 block size 为 128，因此 KV cache 初始化需 `--block-size 128` 而非默认 16。
- 基线参数：`{"block-size":128,"dtype":"bfloat16","language-model-only":true,"max-model-len":4096,"quantization":"compressed-tensors","tensor-parallel-size":4,"trust-remote-code":true}`；框架可调标志为 `max-num-seqs`、`max-num-batched-tokens`、`enable-chunked-prefill`；路径 `/model` 为模型挂载点。
- 测量与判定条件：数据集 random，`holdout_seed=761`、`ignore_eos=true`、`input_len=1024`、`max_concurrency=32`、`num_prompts=128`、`output_len=128`、`seed=127`、`warmup_prompts=32`；指标 `output_throughput`，次要指标 `median_ttft_ms`、`p99_ttft_ms`、`median_tpot_ms`、`p99_tpot_ms`；准确率模式 arithmetic、concurrency 1、max_tokens 24、max_drop 0.02、sha256 `6a0102c720dbef0f2c75cb6a8860c3a8b1204dff83b372a0913b03904a7c3e17`；目标加速比 2.0；原文档列明 50 题算术检查集（`arithmetic-01`…`arithmetic-50`，如 16-7=9、6×14-6=78），验收仍需原评分规则。

## 复测缺口

- 全部 8 篇为 reference_only 历史快照，尚未在当前目标机复验；accepted/rejected/observed 均为源记录状态，不是当前交付结论。
- 配对中位数与单臂中位数口径不同；seed/并发/请求数/长度/EOS 设置不同（64 或 128 请求、c8 或 c32、seed 127 或 129），不能跨模型或跨负载比较基线或倍率。
- 设备侧门禁在 glm、qwen3.5-35b-a3b、qwen3-8b、sage-a1-5、sage-evolve-35b 中多为 unverified（profiler lost or incomplete trace 或 missing or invalid External id for gpu_memcpy）或未尝试；sage-a1-5 的 2.0× 目标未达到。
- sage-a1-5 早期 8.1994× 未收录于原始文件、不作为草稿依据；此前 4 轮因设备追踪未验证或复核问题被拒收；MTP/投机解码与多数编译组合被拒或低于噪声门槛。
- 调度扫描候选未通过原筛选门槛、缺测未补齐；观测记录中 minimax-m3 的 5 条完整摘要均为负结论（含基线失败与轮次耗尽），不能写成 accepted 收益。
- MiniMax-M3 AWQ 的 240.3 GiB 权重、4 卡 TP4、`block-size 128`、Marlin/WNA16 与 50 题算术集规格须与原负载一致；缺测的 `benchmark` 结果需重跑。
