---
type: Guide
title: C500 vLLM 历史调优配方与模型级杠杆（vLLM 0.30.0 快照）
description: 汇总 8 个 C500 tune 记录、DeepSeek-V4.1-Flash r2 进展、Qwen4-35B-A3B 基线配置与 vLLM V1 调度说明：覆盖图模式、批预算、FP8 活跃专家反量化、ngram/内核覆盖、并发阶梯与调度扫描；全部为 reference_only 历史快照，无本仓实时观测，复测须重建同轮同并发分母。
tags:
- task.optimization
- task.validation
- topic.model_serving
- topic.performance
- verify.unverified
status: stable
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: tune-concurrency
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/tune-concurrency.md
  locator: vllm/metax-c500/tune-concurrency.md
  role: reference
- key: tune-deepseek-v4-1
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/tune-deepseek-v4-1-flash-metax-c500-tp8.md
  locator: vllm/metax-c500/tune-deepseek-v4-1-flash-metax-c500-tp8.md
  role: reference
- key: tune-glm-5-3
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/tune-glm-5-3-flash-fp8-metax-c500-tp8.md
  locator: vllm/metax-c500/tune-glm-5-3-flash-fp8-metax-c500-tp8.md
  role: reference
- key: tune-qwen25-7b
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/tune-qwen25-7b-instruct-1m-ngram-metax-c500-tp1.md
  locator: vllm/metax-c500/tune-qwen25-7b-instruct-1m-ngram-metax-c500-tp1.md
  role: reference
- key: tune-qwen3-5-35b
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/tune-qwen3-5-35b-a3b-metax-c500-tp4.md
  locator: vllm/metax-c500/tune-qwen3-5-35b-a3b-metax-c500-tp4.md
  role: reference
- key: tune-sage-a1-5
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/tune-sage-a1-5-metax-c500-tp4.md
  locator: vllm/metax-c500/tune-sage-a1-5-metax-c500-tp4.md
  role: reference
- key: tune-scheduler
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/tune-scheduler.md
  locator: vllm/metax-c500/tune-scheduler.md
  role: reference
- key: dsv41-metax-r2
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/dsv41-metax-r2.md
  locator: vllm/metax-c500/dsv41-metax-r2.md
  role: reference
- key: workload-qwen4-35b
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/metax-c500/workload-qwen4-35b-a3b-metax-1024x128-c32.md
  locator: vllm/metax-c500/workload-qwen4-35b-a3b-metax-1024x128-c32.md
  role: reference
- key: ref-vllm-core-optimization
  snapshot: tuner-knowledge-47faf935
  resource: https://github.com/wopeizl/knowledge/blob/47faf9358036fd01524cb544ad00fd7fec2eb6c1/vllm/all/ref-vllm-core-optimization.md
  locator: vllm/all/ref-vllm-core-optimization.md
  role: reference
aliases:
- c500-serving-tuning-recipes
- C500 vLLM 历史调优配方
- DeepSeek-V4.1-Flash C500 TP8
- GLM-5.3-Flash FP8 C500 TP8
- Qwen3.5-35B-A3B C500 TP4
- Sage-A1.5 C500 TP4
- C500 并发阶梯调优
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: tuning-snapshot-boundary
  kind: doc
  section: 历史快照与版本边界
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - tune-concurrency
  - tune-deepseek-v4-1
  - tune-glm-5-3
  - tune-qwen3-5-35b
  - tune-sage-a1-5
  - tune-qwen25-7b
  - dsv41-metax-r2
  - ref-vllm-core-optimization
  locator: vllm/metax-c500/tune-deepseek-v4-1-flash-metax-c500-tp8.md#L1-L74
  note: 本卡为 reference_only 历史快照汇总，非实机观测；主要 DeepSeek/GLM/Qwen3.5/Sage/Qwen2.5 记录为 C500 vLLM 0.30.0、PyTorch 2.10.0+metax3.9.0.8、Python 3.12.11、镜像 sha256:02c5c0f75a150691b600967bcffae26cc19cbf481cc0e226611b23898e7436b5；并发与调度表中的 llama-3.1-8b/qwen2.5-7b/qwen3-32b/qwen3-8b 旧行来自 vLLM 0.27.0、PyTorch 2.10.0+metax3.8.2.2，qwen3-32b 调度行为 v0.27.0。案例直接运行、打包运行和独立参考精度须分别核对；复测需重建同轮分母，不能复用历史单请求或旧基线。
- id: deepseek-v4-1-w4a8-tp8
  kind: doc
  section: DeepSeek-V4.1-Flash W4A8 TP8
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - tune-deepseek-v4-1
  - dsv41-metax-r2
  locator: vllm/metax-c500/tune-deepseek-v4-1-flash-metax-c500-tp8.md#L1-L74
  note: 全量 W4A8、64 请求、并发 8、输入 1024、输出 128，种子 127/128/129。stock eager 预算 2048 为 54.3868 tok/s；enforce-eager=false 为 189.3536（约 3.48×）；再加 max-num-batched-tokens=8192 得 202.7813（较上步 +7.09%，保留）；额外 enable-chunked-prefill=false 仅 204.9362（+1.06%，低于 3% 阈值，未采用）。8192 可容纳 8×1024 整批提示，但首 token 延迟中位数 463.40→1268.26 ms、后续每 token 38.23→29.70 ms。保留配置种子 761/762/763 配对倍率 3.7630/3.7347/3.6806，中位数 3.7347×；精度轮 203.5907 tok/s、50/50 单独记录。16384 启动失败，max-num-partial-prefills 不支持，operator audit transfer 超时，目标 1350.51 tok/s 未达到，无最终确认产物；复测需重建本轮分母。Port 单请求 7.560 tok/s 不可与并发 8 基线混算。
- id: glm-5-3-flash-fp8-tp8
  kind: doc
  section: GLM-5.3-Flash FP8 TP8
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - tune-glm-5-3
  locator: vllm/metax-c500/tune-glm-5-3-flash-fp8-metax-c500-tp8.md#L1-L16
  note: FP8 MoE 模型、64 随机请求、并发 8、1024/128、seed 129、关闭 EOS 提前停止、准确率 0.6（30/50）。基线中位数 14.7787 tok/s（强制 eager、前缀缓存与分块预填充开启，默认 MoE 配置且 deepselect 导入失败）；仅增加环境变量 VLLM_METAX_FP8_BLOCK_DEQUANT_ACTIVE_EXPERTS=1 后 19.2050 tok/s，配对比值 1.3093/1.3043/1.3049、中位数 1.3049×，准确率不变；较基线约 +30.5%，低于 2.0× 目标。假设只反量化 top-k 选中路由专家（固定 64 槽位索引填充）而非全部 288 专家；无独立活跃/全量位级等价产物，仅以准确率与贪心输出一致作证。enforce-eager=false 仅 14.9702（+1.30%），在噪声范围内未采用；profiler 容器退出 137，设备侧执行位置尚未核对。
- id: qwen3-5-35b-a3b-tp4
  kind: doc
  section: Qwen3.5-35B-A3B BF16 TP4
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - tune-qwen3-5-35b
  locator: vllm/metax-c500/tune-qwen3-5-35b-a3b-metax-c500-tp4.md#L1-L16
  note: 完整 BF16 文本模型、64 随机请求、并发 8、1024/128、seed 127、关闭 EOS、准确率 0.96。基线中位数 86.0777 tok/s；enforce-eager=false 得 425.3759（准确率 0.98）；再加 max-num-batched-tokens=10240 得 458.0592（准确率 0.96），配对比值 5.0923/4.9956/5.0174、中位数 5.0174×，超过 2.0× 目标。关闭分块预填充并设预算 8192 为 455.3472（较第一级约 +7.05%，保留但未继续采用）；async-scheduling=true 单独 84.0274（-2.38%）；关闭前缀缓存 458.2925（+0.05%）；block-size=64 与 qwen3_5_mtp 投机解码回退或拒绝。missing or invalid External id for gpu_memcpy，设备侧执行位置尚未核对。
- id: sage-a1-5-tp4
  kind: doc
  section: Sage-A1.5 BF16 TP4
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - tune-sage-a1-5
  locator: vllm/metax-c500/tune-sage-a1-5-metax-c500-tp4.md#L1-L16
  note: 完整 BF16 文本模型、64 随机请求、并发 8、1024/128、seed 127、关闭 EOS、准确率 0.96。基线中位数 82.2226 tok/s；候选 enforce-eager=false、async-scheduling=true、compilation-config.cudagraph_mode=FULL_AND_PIECEWISE（捕获尺寸 1,2,4,8,16,32,64,128,256,512,2048,4096,8192）、enable-chunked-prefill=false、gpu-memory-utilization=0.8，候选中位数 509.0844 tok/s，配对比值 5.6432/5.6726/5.6166、中位数 5.6432×，准确率 0.96。同配置另两轮 5.7225× 与 5.9410× 结果不一致，只作复测线索。关闭前缀缓存 507.4922（-0.31%）；enable-chunked-prefill=true 加 8192 预算 522.7587（+2.69%，回退）；disable-log-stats -1.04%；block-size=64 -0.58%；qwen3_5_mtp 被拒。missing or invalid External id for gpu_memcpy，设备侧执行位置尚未核对。
- id: qwen2-5-7b-ngram-progress
  kind: doc
  section: Qwen2.5-7B-Instruct-1M TP1
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - tune-qwen25-7b
  locator: vllm/metax-c500/tune-qwen25-7b-instruct-1m-ngram-metax-c500-tp1.md#L1-L16
  note: 128 随机请求、并发 32、1024/128、seed 127、准确率 0.68（34/50）。基线中位数 1186.9042 tok/s。ngram 候选 speculative-config method=ngram、num_speculative_tokens=8、prompt_lookup_max=4、prompt_lookup_min=1 尝试中位数 2237.2270（+88.49%，准确率 0.68）；5 个投机 token 时 2133.2891（+79.74%）；三轮配对比值 1.3625/1.3398/1.3451、中位数 1.3451×（约 +34.5%），准确率 0.68，但该轮噪声阈值 0.7683 高于配对增益，不能作为可确认收益。enforce-eager=false 图编译中位数 1278.8761（+7.75%）同样低于噪声阈值。内核覆盖：Triton 分块 BF16 GEMM 替换目标算子 mcblas__Mck_bf16gemm_tn_128x128x128_4m1n8k_256t_4stage_bf16_bf16_fp32_sb_0_0，8 数值用例通过，未验证微基准倍率 0.3929，端到端增益 -0.5139（-51.39%），未复现收益而回退；复核指出目标应指向调用点 torch.nn.functional.linear 而非模块（触发循环导入），_MAX_FAST_N=65536 排除 N=152064 LM head，tile/warp 参数为解析值非自动调优。
- id: concurrency-ladder
  kind: doc
  section: 并发阶梯与调度预算扫描
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - tune-concurrency
  locator: vllm/metax-c500/tune-concurrency.md#L1-L101
  note: 7 个模型并发阶梯；原实验以单并发 stock 为总倍率分母，后三列为单并发 stock、同并发 stock、候选输出 tok/s，最后一列必须用同并发交错配对数据，不能替代为前三列中位数。llama-3.1-8b-instruct c64 L0b 67.12/1974.62/1977.01 配对 0.999×；qwen2.5-7b-instruct-1m c64 L0b 77.78/1176.04/1175.31 0.999×；qwen3-0.6b c256 L0b 174.62/4556.66/4846.13 1.006×；qwen3-30b-a3b-instruct-2507 c64 L0b 86.75/1918.37/1938.58 1.004×；qwen3-32b c32 L0b 49.23/1024.19/1026.80 0.998×；qwen3-8b c64 L4b kv-cache-dtype=fp8 58.84/926.49/1082.33 0.540× 回归；qwen3.5-35b-a3b c64 L2 enable-chunked-prefill=true 与 max-num-batched-tokens=16384 75.14/669.36/952.96 1.423×。版本：llama/qwen2.5 为 vLLM 0.27.0/PyTorch 2.10.0+metax3.8.2.2/Python 3.10.10，其余为 vLLM 0.30.0/PyTorch 2.10.0+metax3.9.0.8/Python 3.12.11。
- id: scheduler-token-budget
  kind: doc
  section: 并发阶梯与调度预算扫描
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - tune-scheduler
  locator: vllm/metax-c500/tune-scheduler.md#L1-L64
  note: 1024x128-c32 调度扫描，行内比较不可跨行推断芯片速度：deepseek-v2-lite stock 715.22，16384→678.19（0.948×），32768→672.00（0.940×）；glm-5.3-flash stock 180.03，16384→165.93（0.922×），32768 缺测；qwen3-32b stock 606.02，16384 缺测；qwen3-8b stock 1249.84，16384→1028.14（0.823×），32768→1024.76（0.820×）。各有效候选均低于 stock 基线，缺测保留为缺测；deepseek/glm 记录为 vLLM 0.30.0+metax3.9.0.8，qwen3-32b/qwen3-8b 记录为 vLLM 0.27.0+metax3.8.2.2。
- id: qwen4-baseline-contract
  kind: doc
  section: Qwen4 基线与 V1 调度规则
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - workload-qwen4-35b
  locator: vllm/metax-c500/workload-qwen4-35b-a3b-metax-1024x128-c32.md#L1-L79
  note: Qwen4-35B-A3B 1024x128-c32 历史基线配置：完整 40 层 BF16 多模态 checkpoint、4 卡 TP4、language_model_only 去掉视觉塔；model config 源 SHA 14f1a743；vllm_config/config.json 仅把 model_type 改为 qwen4_exp 以加载 Qwen4ExpConfig，tokenizer-compat 提供文本分词。基线参数 distributed-executor-backend=mp、dtype=bfloat16、hf-config-path=/model/vllm_config、hf-overrides={architectures:[Qwen4ExpForConditionalGeneration],language_model_only:true,model_type:qwen4_exp}、max-model-len=4096、model-impl=vllm、tensor-parallel-size=4、tokenizer=/model/tokenizer-compat。可调标志 max-num-seqs、max-num-batched-tokens、enable-chunked-prefill；基准 random、ignore_eos=true、input_len=1024、max_concurrency=32、num_prompts=128、output_len=128、seed=127、warmup_prompts=32。
- id: vllm-v1-scheduling-rule
  kind: doc
  section: Qwen4 基线与 V1 调度规则
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - ref-vllm-core-optimization
  locator: vllm/all/ref-vllm-core-optimization.md#L1-L12
  note: vLLM v0.30.0 资料（2026-12-17 快照）：V1 启用分块预填充时优先安排解码，剩余 token 预算用于预填充；较小 max_num_batched_tokens 抑制长预填充干扰解码，较大预算可能改善 TTFT 与吞吐。关闭分块预填充时该版本文档要求 max_num_batched_tokens > max_model_len，避免启动无法容纳整条请求而失败。出现 KV 抢占时同时记录可用缓存、活跃序列与重算次数，分别试减 max_num_seqs 与 token 预算，观察吞吐、TTFT 与 TPOT；保持模型、并发、长度与精度不变，单独计入编译与预热成本；迁移前核对实际版本。
---
# C500 vLLM 历史调优配方与模型级杠杆（vLLM 0.30.0 快照）

本卡整理 C500 上 `tune-*` 历史调优记录、DeepSeek-V4.1-Flash r2 进展、Qwen4-35B-A3B 基线配置与 vLLM V1 调度说明。所有数字均为固定提交 `47faf9358036fd01524cb544ad00fd7fec2eb6c1` 中的 **reference_only 历史快照**，不是本仓设备观测；复测前须按同模型、同镜像、同负载重建同轮基线。

## 历史快照与版本边界

- 主要模型记录的环境为 C500、`vLLM 0.30.0`、`PyTorch 2.10.0+metax3.9.0.8`、Python 3.12.11、镜像 `sha256:02c5c0f75a150691b600967bcffae26cc19cbf481cc0e226611b23898e7436b5`。
- 并发阶梯与调度扫描中，`llama-3.1-8b-instruct`、`qwen2.5-7b-instruct-1m`、`qwen3-32b`、`qwen3-8b` 的旧行来自 `vLLM 0.27.0`、`PyTorch 2.10.0+metax3.8.2.2`（Python 3.10.10）；不可与 0.30.0 同环境混算。
- 案例的直接运行、打包运行和独立参考精度须分别核对；单请求吞吐不可作为并发负载的加速比分母；目标达成仍须排除精度回退、提前停止与噪声。

## DeepSeek-V4.1-Flash W4A8 TP8

- 固定负载：64 请求、并发 8、输入 1024、输出 128；三次提交共享同一运行，种子 127/128/129，每行只比较当步变化。
- 梯度结果：stock eager 批次预算 2048 为 **54.3868 tok/s**；`enforce-eager=false` 关闭强制 eager、允许图捕获回放为 **189.3536 tok/s**（约 3.48×）；再加 `max-num-batched-tokens=8192` 得 **202.7813**（较上一步 +7.09%，保留）；额外 `enable-chunked-prefill=false` 仅 **204.9362**（+1.06%，低于 3% 阈值，未采用）。
- 取舍：8192 可容纳 8×1024 整批提示；与仅开图模式相比，首 token 延迟中位数 **463.40 → 1268.26 ms**，后续每 token 时间 **38.23 → 29.70 ms**，交互延迟需单独评估。
- 复测边界：保留配置在种子 761/762/763 的配对倍率为 3.7630/3.7347/3.6806，中位数 **3.7347×**；最终精度轮 203.5907 tok/s、50/50 单独记录。`max-num-batched-tokens=16384` 启动阶段失败，`max-num-partial-prefills` 不支持，算子审计归档与最终审核缺失，原目标 1350.51 tok/s 未达到，**无最终确认产物**。Port 单请求 7.560 tok/s 不能与 Tune 并发 8 基线混算；r2 进展记录同样未完成独立复测，复测须重建本轮分母并核对模型清单 SHA-256 `91dddd608368f1daa57d3183eedc1c9c9858d3c5b2773ae74f88bbe17cf2a383` 与六项补丁。

## GLM-5.3-Flash FP8 TP8

- 固定 TP8、FP8 MoE 模型、64 随机请求、并发 8、输入 1024/输出 128、seed 129、关闭 EOS 提前停止；基线准确率 0.6（30/50）。基线中位数 **14.7787 tok/s**，记录显示基线强制 eager、开启前缀缓存与分块预填充，并存在默认 MoE 配置与 deepselect 导入失败。
- 唯一候选变量 `VLLM_METAX_FP8_BLOCK_DEQUANT_ACTIVE_EXPERTS=1` 后中位数 **19.2050 tok/s**；配对比值 1.3093/1.3043/1.3049，中位数 **1.3049×**，准确率保持 0.6。较基线约 +30.5%，低于 2.0× 目标。
- 机制假设：仅对 top-k 选中的路由专家做 FP8 块反量化（按固定 64 槽位索引填充），不反量化全部 288 个专家；复核称全部为设备侧操作，但**没有独立的活跃/全量位级等价产物**，只能以准确率一致与贪心输出一致作证。
- `enforce-eager=false` 图模式仅 14.9702 tok/s（+1.30%），在噪声范围内未采用；该轮 profiler 容器退出 137，设备侧执行位置尚未核对。

## Qwen3.5-35B-A3B BF16 TP4

- 固定 TP4、完整 BF16、64 随机请求、并发 8、1024/128、seed 127、关闭 EOS；基线准确率 0.96、中位数 **86.0777 tok/s**。
- 第一级 `enforce-eager=false` 中位数 **425.3759**（准确率 0.98）；第二级再加 `max-num-batched-tokens=10240` 中位数 **458.0592**（准确率 0.96）。配对比值 5.0923/4.9956/5.0174，中位数 **5.0174×**，超过 2.0× 目标。
- 保留但未继续采用：关闭分块预填充并设预算 8192 得 455.3472（较第一级约 +7.05%）。`async-scheduling=true` 单独 84.0274（-2.38%）；关闭前缀缓存 458.2925（+0.05%）；`block-size=64` 与 `qwen3_5_mtp` 投机解码均回退或拒绝。该轮 missing or invalid External id for gpu_memcpy，设备侧执行位置尚未核对。

## Sage-A1.5 BF16 TP4

- 固定 TP4、完整 BF16、64 随机请求、并发 8、1024/128、seed 127、关闭 EOS；基线准确率 0.96、中位数 **82.2226 tok/s**。
- 候选组合：`enforce-eager=false`、`async-scheduling=true`、`compilation-config.cudagraph_mode=FULL_AND_PIECEWISE`（捕获尺寸 1,2,4,8,16,32,64,128,256,512,2048,4096,8192）、`enable-chunked-prefill=false`、`gpu-memory-utilization=0.8`；候选中位数 **509.0844 tok/s**，配对比值 5.6432/5.6726/5.6166，中位数 **5.6432×**，准确率 0.96。
- 同配置另两轮测得 5.7225× 与 5.9410×，结果不一致，仅作复测线索。本轮 `enable-prefix-caching=false` 为 507.4922（-0.31%）；`enable-chunked-prefill=true, max-num-batched-tokens=8192` 为 522.7587（+2.69%，回退）；`disable-log-stats` -1.04%；`block-size=64` -0.58%；`qwen3_5_mtp` 被拒。设备侧执行位置尚未核对。

## Qwen2.5-7B-Instruct-1M TP1

- 固定 TP1、BF16、128 随机请求、并发 32、1024/128、seed 127、准确率 0.68（34/50）；基线中位数 **1186.9042 tok/s**。
- `speculative-config={"method":"ngram","num_speculative_tokens":8,"prompt_lookup_max":4,"prompt_lookup_min":1}` 尝试中位数 **2237.2270**（+88.49%，准确率 0.68）；5 个投机 token 为 2133.2891（+79.74%）。三轮配对比值 1.3625/1.3398/1.3451，中位数 **1.3451×**（约 +34.5%），准确率 0.68，但该轮噪声阈值 0.7683（76.8%）高于配对增益，**不能作为可确认收益**。`enforce-eager=false` 图编译中位数 1278.8761（+7.75%）同样低于噪声阈值。
- 内核覆盖进展：用 Triton 分块 BF16 GEMM 替换 `torch:nn.functional.linear`（目标算子 `mcblas__Mck_bf16gemm_tn_128x128x128_4m1n8k_256t_4stage_bf16_bf16_fp32_sb_0_0`）。8 个数值用例通过，未验证微基准倍率 0.3929，端到端增益 -0.5139（-51.39%），未复现收益而回退。复核指出目标应指向调用点 `torch.nn.functional.linear` 而非 `torch.nn.functional`（否则在 torch 初始化中途触发循环导入），实现用 `_MAX_FAST_N=65536` 排除 N=152064 的 LM head 并限制小 M 范围，tile/warp 参数为解析值而非自动调优。

## 并发阶梯与调度预算扫描

**并发阶梯（7 模型，必须使用同并发配对分母）**：

| 模型 | 并发 | 最佳梯级与配置 | 单并发 stock / 同并发 stock / 候选 tok/s | 同并发配对 |
|---|---:|---|---|---:|
| llama-3.1-8b-instruct | c64 | L0b 未增加参数 | 67.12 / 1974.62 / 1977.01 | 0.999× |
| qwen2.5-7b-instruct-1m | c64 | L0b 未增加参数 | 77.78 / 1176.04 / 1175.31 | 0.999× |
| qwen3-0.6b | c256 | L0b 未增加参数 | 174.62 / 4556.66 / 4846.13 | 1.006× |
| qwen3-30b-a3b-instruct-2507 | c64 | L0b 未增加参数 | 86.75 / 1918.37 / 1938.58 | 1.004× |
| qwen3-32b | c32 | L0b 未增加参数 | 49.23 / 1024.19 / 1026.80 | 0.998× |
| qwen3-8b | c64 | L4b `kv-cache-dtype=fp8` | 58.84 / 926.49 / 1082.33 | **0.540×** 回归 |
| qwen3.5-35b-a3b | c64 | L2 `enable-chunked-prefill=true`, `max-num-batched-tokens=16384` | 75.14 / 669.36 / 952.96 | **1.423×** |

- 最后一列使用同并发交错配对数据，不能直接用前三列中位数替代；`qwen3-8b` 的 `kv-cache-dtype=fp8` 在输出 tok/s 看似更高的同时同并发配对仅 0.540×，说明必须用配对分母。

**调度 token 预算扫描（1024x128-c32，行内比较）**：

| 模型 | stock tok/s | `max-num-batched-tokens` 候选 |
|---|---:|---|
| deepseek-v2-lite | 715.22 | 16384 → 678.19（0.948×）；32768 → 672.00（0.940×） |
| glm-5.3-flash | 180.03 | 16384 → 165.93（0.922×）；32768 缺测 |
| qwen3-32b | 606.02 | 16384 缺测 |
| qwen3-8b | 1249.84 | 16384 → 1028.14（0.823×）；32768 → 1024.76（0.820×） |

- 各有效候选 tok/s 均低于 stock 基线；缺测保留为缺测，不可跨行推断芯片速度。

## Qwen4 基线与 V1 调度规则

- **Qwen4-35B-A3B TP4 历史基线配置**：完整 40 层 BF16 多模态 checkpoint、4 卡 TP4、`language_model_only=true` 去掉视觉塔；model config 源 SHA-256 `14f1a743`；`vllm_config/config.json` 为全量副本，仅改 `model_type=qwen4_exp` 以加载 `Qwen4ExpConfig`，`tokenizer-compat` 提供文本分词。基线参数含 `distributed-executor-backend=mp`、`dtype=bfloat16`、`hf-config-path=/model/vllm_config`、`hf-overrides={"architectures":["Qwen4ExpForConditionalGeneration"],"language_model_only":true,"model_type":"qwen4_exp"}`、`max-model-len=4096`、`model-impl=vllm`、`tensor-parallel-size=4`、`tokenizer=/model/tokenizer-compat`。可调标志为 `max-num-seqs`、`max-num-batched-tokens`、`enable-chunked-prefill`；基准负载为 random、`ignore_eos=true`、`input_len=1024`、`max_concurrency=32`、`num_prompts=128`、`output_len=128`、`seed=127`、`warmup_prompts=32`。
- **V1 调度规则（v0.30.0 文档快照）**：启用分块预填充时优先安排解码，剩余 token 预算用于预填充；较小 `max_num_batched_tokens` 可抑制长预填充对解码的干扰，较大预算可能改善首 token 与吞吐。**关闭分块预填充时，该版本文档要求 `max_num_batched_tokens > max_model_len`**，避免启动阶段无法容纳整条请求而失败。出现 KV 抢占时同时记录可用缓存、活跃序列与重算次数，分别试减 `max_num_seqs` 与 token 预算，观察吞吐、首 token 与相邻 token 间隔；保持模型、并发、长度与精度不变，单独计入编译与预热成本。

## 相关卡

- [c500-model-porting-baselines](c500-model-porting-baselines.md)
- [vLLM serve 参数规划](../../shared/guides/vllm-serve-params-planning.md)
