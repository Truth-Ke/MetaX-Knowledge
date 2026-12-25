---
type: Guide
title: vLLM-MetaX 性能采集 companion（固定来源静态工具说明）：源仓 profiling 环境变量、mx-smi 选卡脚本与 printf shape capture
description: 基于固定源仓脚本/文档的静态工具说明（不声明设备支持、实测规格、实测性能或可运行承诺）：run_vllm_profile_dual.sh 文本导出的 5 项工作台 profiling 环境变量与 PATH、mx-smi awk 选卡解析与 fallback、capture_shapes.sh 的环境与 MY_VLLM_OPT_* 开关、源仓文本记载的 MACA/CUDA kernel printf（stdout/ring buffer/图捕获重放打印）、shape capture 与正式 profile 分两次运行，以及源仓 skill 标题/注释标注的 vLLM 0.17.0 与 capture_shapes 旧 flag 漂移。源仓工作台名称与路径只是来源文本，平台范围 unknown；通用双 trace 工作流见 inference/shared/guides/vllm-profiling-and-shape-capture。
tags:
- task.optimization
- task.validation
- topic.performance
- topic.graph_execution
- topic.tooling
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: cudagraph-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/SKILL.md#L6-L104
- key: run-dual-usage
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/scripts/run_vllm_profile_dual.sh#L4-L40
- key: run-dual-env
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/scripts/run_vllm_profile_dual.sh#L104-L138
- key: run-dual-cmd
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/scripts/run_vllm_profile_dual.sh#L140-L197
- key: capture-shapes-env
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/scripts/capture_shapes.sh#L77-L85
- key: capture-shapes-defaults
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/scripts/capture_shapes.sh#L21-L30
- key: capture-shapes-run
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/scripts/capture_shapes.sh#L103-L129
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
- cudagraph-profiling
- vLLM-MetaX profiling companion
- C500 profiling 环境变量
- MACA printf shape capture
- mx-smi 选卡
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: c500-profiling-env
  kind: config
  section: 源仓 profiling 环境变量与基线隔离
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - run-dual-env
  - capture-shapes-env
  - cudagraph-skill
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/scripts/run_vllm_profile_dual.sh#L132-L138
  note: 源仓脚本 run_vllm_profile_dual.sh 文本固定导出 5 项工作台环境变量：MACA_SMALL_PAGESIZE_ENABLE=1、MACA_DIRECT_DISPATCH=1、TRITON_DISABLE_MACA_OPT_MMA_PREFETCH=1、TRITON_ENABLE_MACA_COMPILER_INT8_OPT=True、TRITON_ENABLE_ELEMENTWISE_PK_FMA_OPT=True，并把 conda 环境目录前置到 PATH（源脚本写死绝对路径，本卡不复制本地路径）。capture_shapes.sh 文本另固定 MACA_SMALL_PAGESIZE_ENABLE=1、MACA_DIRECT_DISPATCH=1、CUDA_VISIBLE_DEVICES 默认 0、MY_VLLM_OPT_ENABLE=1、MY_VLLM_OPT_PATCHES 默认 add_rotary,add_silu,add_rmsnorm。这些只是脚本字面量与工具流程记录，源仓未给独立实测量化收益，也不证明 C500 或任何设备支持/运行结果；它们属于选核/codegen 类开关，源仓约定须与上线保持一致，且 baseline formal profiling 不得混入本轮新增的 opt 开关（capture_shapes.sh 的 MY_VLLM_OPT_ENABLE=1 属于 opt 路径，不能当 baseline）。
- id: mx-smi-autoselect
  kind: code
  section: mx-smi 自动选卡与回退
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - run-dual-env
  - capture-shapes-env
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/scripts/run_vllm_profile_dual.sh#L111-L130
  note: run_vllm_profile_dual.sh 在未传 --gpu 时调用 mx-smi，并用 awk 解析：匹配以 '| <数字> ... MetaX' 开头的行取 GPU 编号，再匹配 '([0-9]+)/[0-9]+ MiB' 取已用显存，按数值升序取最小的 GPU；解析为空时 WARNING 并 fallback 到 GPU 0，然后 export CUDA_VISIBLE_DEVICES。该解析依赖 mx-smi 文本版式，输出格式变化会静默选错或回退（源仓风险项标注为脆弱）；本卡只记录脚本 awk 解析文本行为，不证明设备选卡或兼容性。capture_shapes.sh 不自动选卡，只使用 CUDA_VISIBLE_DEVICES 或默认 0。
- id: maca-printf-protocol
  kind: code
  section: MACA kernel printf 采形协议（源仓文本记载）
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - shape-skill-overview
  - shape-skill-usage
  - shape-skill-notes
  - printf-guide
  - parse-kernel-lines
  - parse-kernel-summary
  - capture-shapes-run
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/references/cuda-printf-guide.md#L1-L111
  note: '在目标 CUDA kernel 中加 printf 行，格式必须为 [CUDA KERNEL] <kernel_name> launched: k=v ...（kernel 名紧跟标识、launched: 后为空格分隔 key=value，建议 num_tokens 放第一位），只在 row==0 && tid==0 时打印一次以免输出爆炸。MACA CUDA 兼容层 printf 写 stdout（不是 stderr），vLLM V1 子进程输出会合并到父进程 stdout；CUDA Graph 的 capture 阶段与 replay 阶段都会执行 printf，因此输出计数=总调用次数。解析脚本提取含 [CUDA KERNEL] 的行、去掉可选 PID 前缀、按 [CUDA KERNEL] 标识后的核名与 launched: 后的 key=value 参数解析；输出 shape_distribution.txt（唯一行计数降序）与 shape_summary.txt（按 kernel 的 total_calls/unique_shapes/参数/占比）。已知限制：printf 为纯副作用不影响正确性但会显著污染 kernel 时间，带 printf 的 profile 不能用于正式性能比较；必须分两次运行（先带 printf 采形，再删 printf/用 #ifdef 重编译后跑正式 profile）。printf ring buffer 大小约 1MB 为文档说法（未测），每次 launch 一行通常不会溢出；输出可能乱序，脚本按唯一行聚合不依赖顺序；不支持 %s 等字符串格式。capture_shapes.sh 只做 bench+parse，不重编译 .so、不加 --profile。以上均为源仓文档/脚本文本记载，未在设备验证；本卡不把 C500/MACA 名称当设备支持证明。'
- id: shape-interpretation
  kind: doc
  section: shape 输出解读与微基准用法
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - shape-skill-notes
  - parse-kernel-summary
  - printf-guide
  locator: vllm_opt_skill/skills/vllm-cuda-shape-capture/SKILL.md#L140-L196
  note: shape_distribution.txt 最左是调用次数；源仓示例中 num_tokens=16、hidden_size=1536 出现 7168 次为 decode 主力 shape，num_tokens=8192 出现 112 次为 prefill shape，num_tokens=1,2,4,... 等小值来自 CUDA Graph capture 阶段；shape_summary.txt 输出每 kernel 的 total_calls、unique_shapes、各体现在行占比。脚本的标注是启发式：占比>50% 标 '← decode 主力'，num_tokens>=1024 标 '← prefill'，只能辅助阅读、不能替代对 workload 的确认。使用方式（源仓文本建议）：用 top-1 shape 作为 micro-bench 脚本默认值，并覆盖 top-N shapes 验证；bench 参数（尤其 --num-prompts）要与线上一致否则 decode batch shape 不同；小 num_tokens decode shape 适合优化 shared memory/warp 效率，大 num_tokens prefill shape 适合访存带宽/向量化。所有示例数字为源仓文本示例，不是本卡测量，也不代表设备实测性能。
- id: version-and-script-drift
  kind: doc
  section: vLLM-MetaX 版本约束与脚本漂移
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - cudagraph-skill
  - run-dual-cmd
  - shape-skill-usage
  - capture-shapes-defaults
  - capture-shapes-run
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/SKILL.md#L6-L30
  note: 源仓 skill 标题把工作台版本标为 vLLM 0.17.0；run_vllm_profile_dual.sh 使用 vllm bench throughput --profile、--dataset-name random、--random-input-len/--random-output-len/--random-prefix-len 0、--profiler-config JSON（含 profiler=torch、torch_profiler_dir=<out-dir>、torch_profiler_with_stack=false、torch_profiler_use_gzip=false），--cuda-graph off 时追加 --enforce-eager。capture_shapes.sh 则仍用较旧的 --input-len/--output-len、-tp 1、--dtype bfloat16、末尾 '|| true'，不传 --profile，也不负责重新编译。两脚本参数形态存在漂移，且 --profiler-config/--profile 行为随 vLLM 版本变化；源仓风险项要求核对镜像 vLLM 版本与 --help，但本卡未在目标镜像验证。vLLM 0.17.0 只是源仓 skill 标题/注释文本标注，未提供版本证据；本卡不声明版本兼容性或设备支持。
- id: meta-companion-scope
  kind: doc
  section: 证据与适用边界
  scope:
    platforms: unknown
  evidence:
  - cudagraph-skill
  - printf-guide
  - run-dual-cmd
  locator: vllm_opt_skill/skills/vllm-cudagraph-profiling/SKILL.md#L6-L104
  note: 本卡只整理固定源仓工作台脚本/文档的静态工具说明（环境变量字面量、mx-smi 选卡脚本、printf 文本记载与脚本版本漂移；claim scope platforms unknown + framework vllm；不声明 C500 或其它设备支持、实测规格、实测性能或可运行承诺）。通用双 trace 采集合同、Self CUDA 口径、shape capture 通用协议、compare_profiles/verdict 见共享指南 inference/shared/guides/vllm-profiling-and-shape-capture，服务端 profiler 配置与空 trace 排查见 inference/shared/guides/torch-profiler-capture-vllm-sglang。来源为本地源仓；未运行脚本或目标机采集，源仓无原始实测产物。
---

# vLLM-MetaX 性能采集 companion（固定来源静态工具说明）

## 核心结论

- 本卡只整理固定源仓工作台脚本/文档中的采集环境字面量、选卡脚本、printf 文本记载与脚本版本漂移（静态口径，不声明设备支持、实测规格、实测性能或可运行承诺；平台范围 `unknown`）；通用的 vLLM 双 trace 采集合同、shape capture 协议与 verdict 规则在共享指南 [vLLM 性能采集与 shape capture 通用工作流](../../shared/guides/vllm-profiling-and-shape-capture.md) 中记录。
- 两个工作台脚本的行为不同：`run_vllm_profile_dual.sh` 源仓脚本文本用 `mx-smi` 选最空闲卡、导出 5 项工作台环境变量、固定 `random` dataset + `--random-input-len/--random-output-len`；`capture_shapes.sh` 固定 `CUDA_VISIBLE_DEVICES` 默认 0、打开 `MY_VLLM_OPT_ENABLE=1`、仍用旧 `--input-len/--output-len`，且不重编译 `.so`、不传 `--profile`。
- MACA CUDA kernel printf 写 **stdout**（不是 stderr），CUDA Graph 的 capture 与 replay 都会打印；printf 会污染 kernel 计时，**shape capture 必须与正式 profile 分两次运行**。
- 源仓中的环境变量收益、ring buffer 大小、首请求百分比与 vLLM 版本均为文档/脚本记载，本卡未做目标机复现。
- 何时跳转：若需要通用双 trace 采集合同、Self CUDA 口径与 verdict 规则，跳转 [vLLM 性能采集与 shape capture 通用工作流](../../shared/guides/vllm-profiling-and-shape-capture.md)；若需要服务端 profiler 配置与空 trace 排查，跳转 [vLLM / SGLang Torch Profiler 采集](../../shared/guides/torch-profiler-capture-vllm-sglang.md)；若已有 trace 要做离线类别/busy-idle 分析，跳转 [torch.profiler Chrome trace 离线分析](../../shared/guides/torch-profiler-trace-analysis.md)。

## 源仓 profiling 环境变量与基线隔离

- `run_vllm_profile_dual.sh` 固定导出：
  - `MACA_SMALL_PAGESIZE_ENABLE=1`
  - `MACA_DIRECT_DISPATCH=1`
  - `TRITON_DISABLE_MACA_OPT_MMA_PREFETCH=1`
  - `TRITON_ENABLE_MACA_COMPILER_INT8_OPT=True`
  - `TRITON_ENABLE_ELEMENTWISE_PK_FMA_OPT=True`
  - 并把 conda 环境目录前置到 `PATH`（源脚本写死绝对路径，本卡不复制本地路径）。
- `capture_shapes.sh` 固定：
  - `MACA_SMALL_PAGESIZE_ENABLE=1`、`MACA_DIRECT_DISPATCH=1`；
  - `CUDA_VISIBLE_DEVICES="${CUDA_VISIBLE_DEVICES:-0}"`；
  - `MY_VLLM_OPT_ENABLE=1`、`MY_VLLM_OPT_PATCHES` 默认 `add_rotary,add_silu,add_rmsnorm`；
  - `PATH` 同样前置 conda 目录。
- 这些变量控制“跑哪个 kernel、生成什么 codegen”，不是观测开关；源仓原则：上线开就两边同开、两版对比保持同值，**baseline formal profiling 不得包含本轮准备新增的优化 env**。因此 `capture_shapes.sh` 自带的 `MY_VLLM_OPT_ENABLE=1` 只能用于采形/插件路径，不能直接把它的运行结果当 baseline。
- 源仓没有为这 5 项环境变量提供独立实测收益；不要据此宣称某项变量提升性能。

## mx-smi 自动选卡与回退

- `run_vllm_profile_dual.sh` 在未指定 `--gpu` 时执行选卡 awk（源文件 L111–L130）：
  - 匹配 `| <数字> ... MetaX` 行记录 GPU 编号；
  - 匹配 `([0-9]+)/[0-9]+ MiB` 取已用显存（MiB 前数字）；
  - 输出 `used gpu` 排序取第一行（已用最小），取 GPU 编号；
  - 解析为空时打印 `WARNING` 并回退到 `GPU=0`；最后 `export CUDA_VISIBLE_DEVICES="${GPU}"`。
- **脆弱点/反例**：awk 依赖 `mx-smi` 文本版式；若输出格式或表头变化，可能选错卡或静默回退 0 号卡。选卡后建议记录实际 `CUDA_VISIBLE_DEVICES` 与 `mx-smi` 快照；共享主机上显存占用会瞬时变化，占用状态需要在启动前再看一次。
- `capture_shapes.sh` 不自动选卡：只继承 `CUDA_VISIBLE_DEVICES`，未设置时为 0；与双 trace 脚本混用时注意不要把自动选卡结果和默认 0 混跑在同一对比中。
- 源仓脚本面向其工作台文本环境，只使用 `mx-smi` 系列工具；本卡不声明对任何平台或型号的设备支持/适用。

## MACA kernel printf 采形协议（源仓文本记载）

- kernel 侧格式（`references/cuda-printf-guide.md`）：
  - 标识必须包含 `[CUDA KERNEL]`，后紧跟 kernel 名；
  - 随后是 `launched:` 与空格分隔的 `key=value` 参数；
  - 建议 `num_tokens` 放第一位（通常是 `gridDim.x`，代表 batch tokens）；
  - 只在 `if (row == 0 && tid == 0)` 内打印一次，避免 1024 blocks × 512 threads 产生海量输出；
  - 只支持 `%d`、`%f`、`%llu` 等，不支持 `%s` 打印字符串。
- 输出位置与生命周期：
  - MACA CUDA 兼容层下 printf 走 **stdout**，不是 stderr；手动运行时必须同时保存 stdout；
  - vLLM V1 的 `EngineCore_DP0` 子进程 printf 会合并到父进程 stdout；
  - CUDA Graph **capture 阶段和 replay 阶段都会执行 printf**，输出量等于 kernel 被调用总次数（含 capture+replay）；不同 stream 输出可能乱序，解析按唯一行聚合不依赖顺序。
- 解析脚本（`parse_kernel_printf.py`）：
  - 读取含 `[CUDA KERNEL]` 的行，strip 后去掉可选 PID 前缀 `^\(.*?\)\s*`；
  - 用 `\[CUDA KERNEL\]\s+(\S+)\s+launched:\s*(.*)` 取 kernel 名与参数字符串；
  - 用 `(\w+)=([^\s]+)` 提取 key/value；
  - `shape_distribution.txt` 按整行计数降序写入；`shape_summary.txt` 按 kernel 汇总 `total_calls`、`unique_shapes`、参数列与占比。
- 已知限制（必须遵守）：
  - printf 是纯副作用，不改变结果，但会**显著污染 kernel 时间**；带 printf 的 profile 不能作为正式性能结论，也不能和干净 profile 直接比时间。
  - 推荐两阶段：第一次带 `printf` 只拿 `shape_distribution.txt`；第二次删掉 printf（或用 `#ifdef DEBUG_SHAPE_CAPTURE` 包裹关闭宏）并重新编译，再跑 `--profile` 正式采集。
  - ring buffer 约 1MB 是源仓文档说法，未验证；每次 launch 仅一行通常不溢出，但极高频打印可能覆盖旧输出。
  - `capture_shapes.sh` 不会自动执行 `make` 重编译 `.so`，也不会加 `--profile`；执行前需自行确认编译产物最新。

## shape 输出解读与微基准用法

- `shape_distribution.txt` 最左列是调用次数，右侧是完整 `[CUDA KERNEL] ...` 行。源仓示例（单模型工作台样例，不是通用结论）：
  - `num_tokens=16 hidden_size=1536` 出现约 7168 次，为 decode 主力；
  - `num_tokens=8192 hidden_size=1536` 出现约 112 次，为 prefill shape；
  - `num_tokens=1,2,4,...,256` 等小值来自 CUDA Graph capture 阶段的不同 batch size。
- `shape_summary.txt` 按 kernel 输出总调用数、唯一 shape 数与各 shape 占比；脚本用启发式打标：占比 >50% 标 `← decode 主力`，`num_tokens >= 1024` 标 `← prefill`。这只是辅助阅读标签，不能代替 workload 确认。
- 使用 shapes：
  1. 用 top-1（dominant）shape 作为 micro-bench 脚本默认参数；
  2. 覆盖 top-N shapes 做回归，不要只测一个 shape；
  3. decode 小 `num_tokens` shape 重点看 shared memory/warp 效率，prefill 大 `num_tokens` shape 重点看访存带宽/向量化；
  4. bench 参数（尤其 `--num-prompts`）必须与线上一致，因为并发数决定 decode batch shape；
  5. 指标口径：micro-bench 与端到端 formal profile 是两套基线，不要互相替代（端到端以正式 profile 的 `Self CUDA time total` 为准，见共享指南）。

## vLLM-MetaX 版本约束与脚本漂移

- 源仓 `vllm-cudagraph-profiling/SKILL.md` 标题标注 `vLLM 0.17.0`；该版本信息只来自源仓 skill 标题/注释文本，本卡未安装核对，源仓未提供目标镜像版本或 `--help` 证据；本卡只记录该文本标注，不声明版本兼容性或设备支持。
- `run_vllm_profile_dual.sh` 关键参数：必填 `--model` 与 `--cuda-graph on|off`；默认 `TP=1`、`MAX_MODEL_LEN=4096`、`INPUT_LEN=1024`、`OUTPUT_LEN=512`、`NUM_PROMPTS=16`、`GPU_MEMORY_UTIL=0.6`；使用 `--dataset-name random --random-input-len --random-output-len --random-prefix-len 0`；`--profiler-config` JSON 包含 `profiler=torch`、`torch_profiler_dir=<out-dir>`、`torch_profiler_with_stack=false`、`torch_profiler_use_gzip=false`；`--cuda-graph off` 才追加 `--enforce-eager`。默认输出目录按 `<model_slug>_tp<TP>_<graph|eager>` 命名（源脚本写有绝对根路径，本卡不复制本地路径）。
- `capture_shapes.sh` 的参数与默认值：`--model` 必填；`INPUT_LEN=1024`、`OUTPUT_LEN=512`、`NUM_PROMPTS=16`、`OUTPUT_DIR=output`（相对）、`GPU_UTIL=0.6`、`MAX_MODEL_LEN=4096`、`PLUGIN_PATCHES=add_rotary,add_silu,add_rmsnorm`、`DTYPE=bfloat16`；调用 `vllm bench throughput` 时使用 `--input-len/--output-len` 旧式 flag、`-tp 1`、`|| true`（忽略 bench 退出状态），且不加 `--profile`。源仓风险项已标注这是旧 flag、固定 tp1 与吞错行为；若镜像只认 `--random-input-len/--random-output-len` 或需要非 tp1，必须按目标版本改写命令，不能盲跑。
- 两处脚本对 workload 的写法不一致：双 trace 脚本固定 `random` dataset 并显式传 `--random-*-len`（避免 vLLM 默认 random 参数覆盖用户 workload），shape capture 脚本仍走旧 `--input-len/--output-len`；做端到端对比时以正式双 trace 脚本/用户合同为准。

## 证据与适用边界

- 本卡只整理固定源仓工作台脚本/文档的静态工具说明，claim scope 的 platforms 保持 `unknown` + `framework: vllm`；不声明 C500 或其它平台/型号的设备支持、实测规格或可运行结论。
- 通用采集合同（baseline graph-on、mapping trace、参数合法性、`Self CUDA time total`、`compare_profiles`/verdict）与 MACA printf 通用协议分别见 [vLLM 性能采集与 shape capture 通用工作流](../../shared/guides/vllm-profiling-and-shape-capture.md)、[vLLM / SGLang Torch Profiler 采集](../../shared/guides/torch-profiler-capture-vllm-sglang.md)；trace 解读见 [torch.profiler Chrome trace 离线分析](../../shared/guides/torch-profiler-trace-analysis.md)。
- 来源为本地源仓 `metax_agent4kernel_all-master`，文件哈希与路径见 `sources/evidence/agent4kernel-perf/manifest.tsv`；不复制源码或大表，不带本地绝对路径与敏感信息。
- 本卡未运行脚本或目标机采集；环境变量收益、printf ring buffer、首请求耗时差、vLLM 版本与选卡脚本健壮性均无源仓实测记录。

### 静态分析边界与未验证项

- 口径：本卡只静态阅读固定源仓脚本/文档（工具流程与源码口径），未运行脚本或目标机采集；平台范围保持 `unknown`；不声明任何设备支持、实测规格、实测性能或可运行承诺。源仓 skill 标题/注释中的“MACA C500 / vLLM 0.17.0”只作文本标注，不是设备已测规格或支持证明。
- 源仓未提供这 5 项 profiling 环境变量的独立 A/B 测量收益或与上线一致性的核对记录；本卡只记录脚本导出的变量字面量，不把变量当性能收益依据。
- vLLM 0.17.0 版本号仅来自源仓 skill 标题/注释文本，源仓未提供目标镜像实际版本与 `--help` 证据；capture_shapes.sh 的旧 flag/tp1/|| true 与主脚本不一致。
- printf ring buffer 约 1MB、首请求慢 ~10% 等均为源仓文档/脚本文字说法，源仓无实测记录或原始日志；本卡未验证。
- mx-smi awk 解析依赖输出格式，源仓未提供其它 mx-smi 版本的验证记录；本卡不把 awk 选卡流程当设备兼容性保证。
