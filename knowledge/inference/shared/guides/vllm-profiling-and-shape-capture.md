---
type: Guide
title: vLLM 性能采集与 shape capture 静态契约
description: vLLM 双 trace、kernel printf shape capture 与 Self CUDA 口径的固定来源静态脚本契约。内核 printf 日志行格式与解析正则是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。
tags:
- task.optimization
- task.validation
- topic.performance
- topic.graph_execution
- topic.tooling
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: cudagraph-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/SKILL.md#L1-L104
- key: run-dual-usage
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/scripts/run_vllm_profile_dual.sh#L4-L40
- key: run-dual-cmd
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/scripts/run_vllm_profile_dual.sh#L140-L197
- key: shape-skill-overview
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/SKILL.md#L1-L30
- key: shape-skill-usage
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/SKILL.md#L63-L138
- key: shape-skill-notes
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/SKILL.md#L140-L196
- key: capture-shapes-script
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/scripts/capture_shapes.sh#L1-L132
- key: parse-kernel-lines
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/scripts/parse_kernel_printf.py#L25-L64
- key: parse-kernel-summary
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/scripts/parse_kernel_printf.py#L121-L157
- key: printf-guide
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/references/cuda-printf-guide.md#L1-L111
aliases:
- vllm-profiling-and-shape-capture
- vLLM 双 trace
- mapping trace formal trace
- Self CUDA time total
- shape capture printf
platforms:
- unknown
- any
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: profiling-contract
  kind: doc
  section: 参数合同、baseline 与 mapping/formal 双 trace 纪律
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - cudagraph-skill
  - run-dual-usage
  - run-dual-cmd
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/SKILL.md#L8-L30
  note: '用户提供的 benchmark/profiling 命令模板、workload 与模型路径优先，只做最小必要规范化（模型路径、输出目录、用户明确指定的 workload 参数）；若用户合同本身不合法（如 max_model_len < input_len + output_len）先报告 blocker，不要擅自换 workload。baseline 必须是 CUDA Graph 开启的 vLLM，禁止用 --enforce-eager；baseline formal profiling 不得包含本轮新增优化 patch 或新增优化 env。离线采集用 vllm bench throughput --profile，不需要启动 server；固定 --dataset-name random 并显式传 --random-input-len/--random-output-len（脚本另传 --random-prefix-len 0），不要只传 --input-len/--output-len 后依赖默认值。双 trace 用途：mapping trace（graph-off，等价 --enforce-eager）保留可读 kernel 名用于 kernel→源码/scope 映射；formal trace（graph-on）保留图捕获时序，反映线上真实调度与隐藏/headroom。两次采集的模型与所有 benchmark 参数必须一致，以日志打印的 ''Effective workload: Sampling input_len ... output_len ...'' 为最终生效 workload；后续 optimized run 也必须一致。'
- id: dual-trace-acceptance
  kind: code
  section: 双 trace 验收与 Self CUDA 口径
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - cudagraph-skill
  - run-dual-usage
  - run-dual-cmd
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/scripts/run_vllm_profile_dual.sh#L162-L197
  note: 源仓脚本默认参数：--model 必填、--cuda-graph on|off 必填；TP=1、max_model_len=4096、input_len=1024、output_len=512、num_prompts=16、gpu_memory_util=0.6，可选 --trust-remote-code 与 --out-dir（默认按模型名/TP/graph 或 eager 自动生成）。--cuda-graph off 追加 --enforce-eager；on 不追加。使用 --profiler-config JSON（profiler=torch、torch_profiler_dir=输出目录、torch_profiler_with_stack=false、torch_profiler_use_gzip=false）。每次产出 profile_stdout.txt 与 rank0.<timestamp>.pt.trace.json。验收：formal 的 profile_stdout 必须出现 'Capturing CUDA graphs' 且 engine config 的 enforce_eager=False；mapping 必须出现 enforce_eager=True 或 'Cudagraph is disabled under eager mode'；两边 Sampling input_len/output_len 行必须一致；Self CUDA time total 必须记录，并作为 baseline_self_cuda_total_ms 的唯一来源。
- id: printf-shape-capture
  kind: code
  section: Kernel printf shape capture 协议
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - shape-skill-overview
  - shape-skill-usage
  - shape-skill-notes
  - capture-shapes-script
  - parse-kernel-lines
  - parse-kernel-summary
  - printf-guide
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/references/cuda-printf-guide.md#L1-L111
  note: '协议：在目标 kernel 里加 printf，格式 [CUDA KERNEL] <kernel_name> launched: k=v ...，只在 row==0 && tid==0 打印一次；printf 走 stdout（不是 stderr），子进程（如 vLLM V1 EngineCore_DP0）输出会合并到父进程 stdout；CUDA Graph capture 与 replay 都会执行 printf，输出计数等于 kernel 总调用次数。解析脚本提取 [CUDA KERNEL] 行，去掉可选 PID 前缀，解析 kernel 名与空格分隔 key=value 参数，输出 shape_distribution.txt 与按 kernel 的 shape_summary.txt。限制：printf 会显著污染 kernel 时间，带 printf 的 profile 不能用于正式性能比较；必须分两次运行，先带 printf 采形，再移除 printf 或 #ifdef 关闭并重编译后做正式 profile。源仓 capture_shapes.sh 只等价于 bench+parse，不重编译 .so，也不加 --profile；手动方式需先确保 .so 为最新。输出缓冲有限（源仓文档称约 1MB，未实测）；格式不支持 %s 字符串；不同 stream 输出可能乱序，按唯一行聚合不受影响。'
- id: profile-failures
  kind: doc
  section: 失败模式与反例
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - cudagraph-skill
  - shape-skill-notes
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/SKILL.md#L8-L30; vllm_opt_skill/skills/vllm-cuda-shape-capture/SKILL.md#L140-L196
  note: 反例：用户合同 max_model_len < input_len + output_len 仍硬跑；baseline 带本轮新 opt env 或优化 patch；baseline/optimized 用 --enforce-eager（变成 graph-off 结果）；用 mapping trace 做端到端性能结论；两次采集 workload 不一致；带 printf 的 profile 用来比性能；把 capture_shapes.sh 输出当带 trace 的 profile；只测一个 shape 的 micro-bench；profiler stdout 表格列格式变化时解析正则可能静默漏行，先核对原始 stdout 表格完整。参数合同不合法时应停下而不是换 workload。
- id: generic-scope
  kind: doc
  section: 证据与适用边界
  scope:
    platforms: unknown
  evidence:
  - cudagraph-skill
  - shape-skill-notes
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/SKILL.md#L1-L104
  note: 本卡只整理固定源仓脚本/文档中的 vLLM 性能采集、双 trace 与 kernel printf 采形契约（静态口径，不声明设备支持、实测性能或可运行承诺）；源仓工作台脚本记录的 5 项 profiling 环境变量、mx-smi 自动选卡与 printf stdout/ring buffer 文本说明见 inference/vllm/guides/cudagraph-profiling（非设备已测规格）。来源为本地源仓，平台范围 unknown；本卡未运行采集脚本，源仓数字（如首请求 ~10%）无原始产物。 新增静态声明 claim（static-kernel-printf-record-format）为 platforms:any，仅复述日志行格式与解析正则；本 scope claim 及其余 claim/来源范围保持 unknown。
- id: static-kernel-printf-record-format
  kind: declaration
  section: 静态声明：内核 printf 日志行格式
  scope:
    platforms: any
    framework: vllm
  evidence:
  - parse-kernel-lines
  - printf-guide
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/scripts/parse_kernel_printf.py#L39-L64; vllm_opt_skill/skills/vllm-cuda-shape-capture/references/cuda-printf-guide.md#L24-L29
  note: '源仓 cuda-printf-guide 文档规定 kernel printf 日志行须包含 [CUDA KERNEL]、后接 kernel 名与 launched: 及空格分隔 key=value；parse_kernel_printf.py 按固定正则提取该前缀后的 kernel 名、launched: 后的 key=value 参数并去除可选 PID 前缀。本 claim 仅复述静态日志文本格式与解析正则，不声明 printf 输出位置、设备行为、运行结果或性能。'
---

# vLLM 性能采集与 shape capture 通用工作流

## 核心结论

- 做 vLLM 性能优化对比时，先守两条合同：**用户给出的命令模板/workload 合同优先**；**baseline 必须是 graph-on**，且不得混入本轮新增的优化开关或 patch。
- 采集分两种用途：**mapping trace**（graph-off，源脚本用 `--enforce-eager`）只用于 kernel 名可读和源码/scope 映射；**formal trace**（graph-on）才是真实线上调度与性能口径。两者 workload 必须完全一致。
- 关键指标是 profiler stdout 中的 **`Self CUDA time total`**，它是 `baseline_self_cuda_total_ms` 的唯一来源；kernel 级变化通过对比两份 profiler stdout 表格中逐 kernel 的 Self CUDA 数值与 calls 得出，且必须先人工核对两侧 graph-on 证据。
- shape capture 与正式 profile 是两次运行：先带 kernel `printf` 提取真实 shape，再删除/关闭 printf 重编译后跑正式 profile；带 printf 的 trace 不能当性能结论。
- 何时跳转：若需要源仓工作台 profiling 环境变量、mx-smi 自动选卡与 printf ring buffer 文本说明，跳转 [vLLM-MetaX 性能采集 companion](../../vllm/guides/cudagraph-profiling.md)；若需要服务端 profiler 配置与空 trace 排查，跳转 [vLLM / SGLang Torch Profiler 采集](../../shared/guides/torch-profiler-capture-vllm-sglang.md)；若已有一版或两版 trace 要做离线类别/busy-idle 分析，跳转 [torch.profiler Chrome trace 离线分析](../../shared/guides/torch-profiler-trace-analysis.md)；若只需通用逐算子 CSV 采集与聚合，跳转 [vLLM 逐算子 CSV profiling](../../shared/guides/vllm-op-profiling-csv.md) 与 [trace → 逐算子 CSV 聚合契约](../../shared/guides/torch-profiler-op-csv-aggregation.md)。

## 参数合同、baseline 与 mapping/formal 双 trace 纪律

- **客户合同优先**：先读取用户给出的 `vllm bench` 命令模板、模型路径和 workload；只做最小必要规范化（当前 case 的模型路径、artifact 输出目录、用户明确指定的 workload 参数），不要先切换到另一套脚本或工作流。
- **合法性检查**：例如 `max_model_len < input_len + output_len`、graph-on/graph-off 语义不清、baseline 误带本轮新增 opt env，都应先报告 blocker 并要求修正输入合同，不要擅自换 workload 继续跑。
- **baseline 纪律**：
  - baseline 必须是 CUDA Graph 开启的 vLLM，**不允许 `--enforce-eager`**；
  - baseline formal profiling 必须代表未注入本轮新优化 patch / 新优化 env（例如任何 `VLLM_METAX_ENABLE_<NEW_OPT>` 类型开关）的真实基线；
  - 离线采集用 `vllm bench throughput --profile`，不需要启动 server；
  - 固定 `--dataset-name random`，并显式传 `--random-input-len` / `--random-output-len`（脚本还传 `--random-prefix-len 0`），避免只传 `--input-len`/`--output-len` 后被 vLLM 默认 random 参数覆盖。
- **双 trace 分工**：
  - mapping trace：`--cuda-graph off`（脚本追加 `--enforce-eager`），只用于建立 kernel→源码映射、恢复不可读 kernel 名、辅助验证；
  - formal trace：`--cuda-graph on`，保留图捕获与真实调度时序，hidden/headroom 与性能结论只信 formal trace；
  - 两次采集的 `--model` 与所有 benchmark 参数（`--input-len`、`--output-len`、`--num-prompts` 等）必须完全一致；以日志自动抽取的 `Effective workload: Sampling input_len ... output_len ...` 为最终生效 workload；后续 optimized run 同样必须一致。
- 源仓脚本默认值（`run_vllm_profile_dual.sh`）：`--model` 必填；`--cuda-graph` 必填 `on|off`；`TP=1`、`MAX_MODEL_LEN=4096`、`INPUT_LEN=1024`、`OUTPUT_LEN=512`、`NUM_PROMPTS=16`、`GPU_MEMORY_UTIL=0.6`；可选 `--trust-remote-code`、`--out-dir`（未给出时按模型名/TP/`graph` 或 `eager` 自动生成输出目录）。注意这些是源脚本默认值，不是通用最优配置。

## 双 trace 验收与 Self CUDA 口径

- `run_vllm_profile_dual.sh` 内部构造命令：`vllm bench throughput --model <MODEL> -tp <TP> --dataset-name random --max-model-len <N> --random-input-len <IN> --random-output-len <OUT> --random-prefix-len 0 --num-prompts <N> --gpu-memory-utilization <F> --profile --profiler-config '{"profiler":"torch","torch_profiler_dir":"<OUT_DIR>","torch_profiler_with_stack":false,"torch_profiler_use_gzip":false}'`；仅当 `--cuda-graph off` 时追加 `--enforce-eager`。
- 产出（两次采集各自生成）：`profile_stdout.txt` 与 `rank0.<timestamp>.pt.trace.json`。
- 采集后验收：
  - formal trace 的标准输出必须出现 `Capturing CUDA graphs`，且 engine config 中 `enforce_eager=False`；
  - mapping trace 的标准输出必须出现 `enforce_eager=True` 或 `Cudagraph is disabled under eager mode`；
  - 两边 `Sampling input_len ... output_len ...` 行必须一致，optimized run 也一致；
  - `Self CUDA time total` 必须记录下来，作为后续对比脚本的 `baseline_self_cuda_total_ms` 唯一来源。
- 对应 grep 模板（源仓 SKILL 示例）：
  - formal：`grep -E "Capturing CUDA graphs|enforce_eager|Sampling input_len|Self CUDA time total" <formal>/profile_stdout.txt`；
  - mapping：`grep -E "enforce_eager|Cudagraph is disabled|Sampling input_len|Self CUDA time total" <mapping>/profile_stdout.txt`。
- 验收不通过（缺 graph 证据、workload 不一致、缺 Self CUDA total）应视为采集无效，先修采集，不要进入对比结论。

## Kernel printf shape capture 协议

- 目标：采集真实推理进入自定义 kernel 时的输入 shape（如 `num_tokens`、维度、dtype），用于写准确 micro-bench 和指导优化。
- kernel 侧：
  - 在 kernel 加 `printf("[CUDA KERNEL] <kernel_name> launched: k=v ...\n", ...)`；
  - 必须在名称里包含 `[CUDA KERNEL]`，后接 kernel 名，`launched:` 后是空格分隔 `key=value`，建议 `num_tokens` 放第一；
  - 只在 `if (row == 0 && tid == 0)` 内打印一次，避免每线程输出爆炸；
  - 常见格式限制：支持 `%d`/`%f`/`%llu` 等，不支持 `%s` 字符串。
- 运行行为：
  - 在 MACA/兼容环境里 printf 写 **stdout**，不是 stderr；手动采集必须捕获 stdout（`capture_shapes.sh` 同时保存 stdout/stderr）；
  - 子进程（如 vLLM V1 的 `EngineCore_DP0`）的 printf 会合并到父进程 stdout；
  - CUDA Graph **capture 与 replay 都会执行 printf**，因此统计到的是 kernel 被调用总次数（含 capture 阶段的多个小 batch shape 与 replay 的正式调用），这正是 shape 频率的来源；
  - 不同 stream 输出可能乱序，但解析按唯一行聚合，不依赖顺序。
- 解析（`parse_kernel_printf.py`）：
  - 提取所有含 `[CUDA KERNEL]` 的行，`strip()` 后去掉可选 PID 前缀 `^\(.*?\)\s*`；
  - 用正则提取 kernel 名（`\[CUDA KERNEL\]\s+(\S+)\s+launched:\s*(.*)`）和键值对（`(\w+)=([^\s]+)`）；
  - `shape_distribution.txt`：按完整行计数降序，`count` 在最左；
  - `shape_summary.txt`：按 kernel 汇总 `total_calls`、`unique_shapes`，按首条参数键输出各 shape 的 count/参数/占比，并对占比 >50% 标 `← decode 主力`、`num_tokens >= 1024` 标 `← prefill`（启发式标签）。
- 使用与反例：
  - 用 top-1 shape 写 micro-bench 默认参数，同时覆盖 top-N shapes 验证，不要只测一个 shape；
  - `--num-prompts` 等 bench 参数必须与线上一致，否则 decode batch shape 不同；
  - **带 printf 的 profile 不能用于正式性能比较**：printf 会显著污染 kernel 时间。推荐两阶段：第一次带 printf 只拿 `shape_distribution.txt`；第二次删掉 printf（或用 `#ifdef DEBUG_SHAPE_CAPTURE` 包裹关闭）并重新编译，再跑 `--profile` 正式采集；
  - `capture_shapes.sh` 只等价于 bench+parse：不重编译 `.so`，不传 `--profile`，因此不会产出 `profiler_out_0.txt` 或 `rank0.*.pt.trace.json`；需要最新 `.so` 时先自行 `make`；
  - printf 输出缓冲大小有限（源仓指南称通常约 1MB，属文档说法、未实测），每次 launch 只打一行通常不会溢出；若打印过多可能覆盖旧输出。

## 失败模式与反例

| 反例/失败 | 后果与处置 |
|---|---|
| 用户合同 `max_model_len < input_len + output_len` 仍硬跑 | workload 非法；先报 blocker 修正合同 |
| baseline 带本轮新 opt env 或优化 patch | 对比失去基线意义；formal baseline 只能含未改动状态 |
| baseline/optimized 用 `--enforce-eager` | 变成 graph-off 结果；formal 必须出现 `Capturing CUDA graphs` 且 `enforce_eager=False` |
| 用 mapping trace 做端到端性能结论 | mapping 只为可读核名/映射，真实时序用 formal |
| profiler stdout 表格列格式变化 | 解析正则可能静默漏行；先核对原始 stdout 表格完整与 Self CUDA time total |
| 两次采集 workload 不一致 | 可比性破坏；核对 Sampling input_len/output_len 与所有参数 |
| 带 printf 的 profile 用来比性能 | printf 污染 kernel 时间；必须删 printf 重编译后另跑正式 profile |
| 把 capture_shapes.sh 输出当带 trace 的 profile | 脚本不传 `--profile`，不会产 trace；两者分开 |
| 只测一个 shape 的 micro-bench | 覆盖不足；至少覆盖 top-N shapes 并保持线上 bench 参数 |

## 静态声明：内核 printf 日志行格式

源仓 `cuda-printf-guide.md`（L24-29）规定日志行须含 `[CUDA KERNEL]`，后接 kernel 名与 `launched:`，其后为空格分隔 `key=value`；`parse_kernel_printf.py`（L39-64）用正则 `\[CUDA KERNEL\]\s+(\S+)\s+launched:\s*(.*)` 提取 kernel 名，用 `(\w+)=([^\s]+)` 提取参数字典，并去除可选 PID 前缀。该声明仅复述静态日志记录格式与解析正则，不声明 printf 输出位置、设备行为、运行结果或性能。

## 证据与适用边界

- 平台范围分层：静态声明 claim static-kernel-printf-record-format 为 platforms:any（仅复述日志行文本格式与解析正则，与硬件无关）；本卡其余 claim 与来源范围保持 platforms:unknown，不声明设备支持、实测结果或可运行性。


- 本卡只整理固定源仓脚本/文档中的 vLLM 性能采集合同、双 trace 与 kernel printf 采形契约（静态契约；claim scope 的 platforms 保持 `unknown` + `framework: vllm`；不声明设备支持、实测性能或可运行承诺）；源仓工作台脚本记录的环境变量、`mx-smi` 自动选卡与 printf 文本说明见 [vLLM-MetaX 性能采集 companion](../../vllm/guides/cudagraph-profiling.md)（仅静态文本，非设备已测规格）。
- 服务端 profiler 配置、prefix caching 与空 trace 排查见 [vLLM / SGLang Torch Profiler 采集](../../shared/guides/torch-profiler-capture-vllm-sglang.md)；离线 trace 分析见 [torch.profiler Chrome trace 离线分析](../../shared/guides/torch-profiler-trace-analysis.md)。
- 来源为本地源仓 `metax_agent4kernel_all-master`，文件哈希与路径见 `sources/evidence/agent4kernel-perf/manifest.tsv`，未复制源码或大表，不带本地绝对路径。
- 本卡未运行采集脚本；vLLM 版本依赖、printf 计时污染幅度与源仓数字（如首请求 ~10%）均无源仓实测记录。

### 静态分析边界与未验证项

- 口径：本卡只整理固定源仓脚本/文档中的双 trace 与 printf shape capture 契约（静态阅读），未运行采集脚本，不声明设备支持、实测性能或可运行承诺；平台适用范围保持 `unknown`。
- 对比两份 profiler stdout 时未强制 graph-on 证据校验，需按上文验收项人工核对两侧 graph 证据，这是静态阅读结论而非运行验证。
- capture_shapes.sh 的旧 flag/tp1/|| true 漂移与源仓工作台环境说明见 MetaX companion；源仓未提供目标 vLLM 版本的执行验证记录。
- 源仓未提供 printf ring buffer 容量（文档称约 1MB）、printf 对计时的定量影响、首请求 ~10% 等数字的实测附件或原始日志。
- 双 trace 与 shape capture 之间没有自动一致性校验；本卡不声称任何硬件或平台支持。
