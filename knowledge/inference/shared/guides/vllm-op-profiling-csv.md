---
type: Guide
title: vLLM 逐算子 CSV profiling 静态采集契约
description: vLLM 逐算子 CSV 采集的固定来源静态契约：compile 开/cudagraph 关、online/offline 对齐、profiler-config、9/10 列 CSV 与流水线陷阱。CSV 字段契约是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。
tags:
- task.optimization
- task.validation
- task.testing
- topic.performance
- topic.tooling
- topic.operators
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: profiler-csv-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/SKILL.md#L1-L44
- key: profiler-manual
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/profiler_manual.md#L1-L88
- key: step01-profile
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/step01_profile.md#L1-L25
- key: test-doc
  role: reference
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/测试说明文档.md#L61-L95
- key: common-env
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/common_env.sh#L1-L90
- key: online-serve
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/online_serve.sh#L1-L28
- key: online-bench
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/online_bench.sh#L1-L30
- key: offline-sh
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/offline.sh#L1-L34
- key: run-two-csv
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/run_two_csv.sh#L1-L116
- key: ana-shape
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/ana_shape.sh#L1-L56
aliases:
- vllm-op-profiling-csv
- vllm-profiler-csv
- profiler_OP_res1_tagged.csv
- torch.compile 开 cudagraph 关
- vLLM 逐算子 CSV
platforms:
- unknown
- any
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: compile-on-cudagraph-off
  kind: config
  section: 编译开、cudagraph 关铁律与 online/offline 对齐
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - profiler-csv-skill
  - profiler-manual
  - common-env
  - online-serve
  - offline-sh
  - test-doc
  - run-two-csv
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/common_env.sh#L53-L62
  note: '铁律：torch.compile 开、cudagraph 关——COMPILATION_CONFIG=''{"cudagraph_mode":"NONE"}'' 且 ENFORCE_EAGER=0，绝不使用 --enforce-eager。原因：只关图捕获让 profiler 能逐 kernel 归因，同时保留与上线一致的编译态融合核（triton 融合的 rms/silu/rope）；--enforce-eager 会连编译一起砍掉，抓到原生 _C:: 核而非上线融合核，导致 shape/算子构成错。online 优先：vllm serve + bench --profile 复现真实上线算子构成（连续批处理、编译融合核），对 MoE 等特殊模型尤其重要；offline（vllm bench throughput --profile）是补充/交叉验证，同一套开关、单个大 batch。online_serve.sh/online_bench.sh/offline.sh 均 source common_env.sh，改一次变量三处同步；online 与 offline 复用同一 CUDA_VISIBLE_DEVICES 先后串行跑。common_env.sh 默认值：CUDA_VISIBLE_DEVICES 默认 0、MYOPT_ENABLE 默认 0、MYOPT_STATS 默认 1、VLLM_ENABLE_V1_MULTIPROCESSING 默认 0、INPUT_LEN=128、OUTPUT_LEN=256、NUM_PROMPTS=10、MAX_MODEL_LEN=16384、MAX_NUM_BATCHED_TOKENS=8192、GPU_MEM_UTIL=0.92、PORT=7013、PROFILER_RECORD_SHAPES=true、PROFILER_USE_GZIP=false；MACA_LAUNCH_BLOCKING 默认 0，MXLOG_LEVEL 默认不启用（仅在 gemm 专用 shape 路线临时开启，会串行化 launch/打日志扭曲计时）。新版 vLLM 已移除 VLLM_ATTENTION_BACKEND 环境变量，改用服务端 CLI --attention-backend；源仓文档记录某 attention 后端在 warmup
    因缺 kv cache update 接口报错的文本说法；该记载仅属源仓文本，未提供镜像或运行证据，本卡不作设备支持/可用性结论。'
- id: pipeline-and-csv-contract
  kind: code
  section: 在线/离线采集流水线与 CSV 契约
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - profiler-csv-skill
  - profiler-manual
  - step01-profile
  - common-env
  - online-serve
  - online-bench
  - offline-sh
  - ana-shape
  - run-two-csv
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/profiler_manual.md#L15-L75
  note: 流水线：模型 → 采集（online：vllm serve 带 --no-enable-prefix-caching、--compilation-config COMPILATION_CONFIG、--profiler-config JSON，等待 'Application startup complete'；online_bench.sh / run_two_csv.sh 施加负载并 --profile）→ trace（rank0.*.pt.trace.json）→ allshape_script/ana_shape.sh：阶段1 调 GetProfilerInfo_FromLargeFile_opt.py 写 profiler_OP_res1.csv（9 列：phase, cpu_kernel_name, gpu_kernel_name, input_dims, input_type, count, dur_avg (us), tflops, bandwidth_gbs）；阶段2 调 tag_backend 追加 backend 列写 profiler_OP_res1_tagged.csv（10 列）与 _backend_summary.txt。下游只需 phase, cpu_kernel_name, gpu_kernel_name, input_dims, count, dur_avg, backend，多出列无害。profiler_config_json() 生成 JSON：profiler=torch、torch_profiler_dir=<out_dir>、torch_profiler_use_gzip=false、torch_profiler_record_shapes=true；online 目录为 output_<MODEL_TAG>_online，offline 为 output_<MODEL_TAG>_offline。online_serve.sh 前台 tee 到 profile_stdout.txt；offline.sh 用 vllm bench throughput --profile --dataset-name random --random-input-len --random-output-len --random-prefix-len
    0 同套参数。ana_shape.sh：BASE_DIR 默认脚本父目录（放 output_* 的根，可用环境变量覆盖），glob 参数默认 output_*_online；阶段1 若 CSV 已存在则 SKIP，否则选目录下 *rank0*.pt.trace.json（忽略 async_llm trace）解析；阶段2 若阶段1未产出则跳过。run_two_csv.sh：默认 ONLY=both 跑 OFF(MYOPT_ENABLE=0) 与 ON(MYOPT_ENABLE=1) 两遍，其余负载/模型/端口同值；TAG 默认 basename(MODEL)，TARGET_N 默认 17920；启动前 fuser -k PORT/tcp、删除旧 output 目录，setsid 起 online_serve，最多 900 秒等待日志出现 'Application startup complete'；压测用内建 vllm bench serve --host 127.0.0.1 --port ... --model ... --dataset-name random --random-input-len ... --random-output-len ... --num-prompts ... --max-concurrency NUM_PROMPTS --profile；结束后用 fuser -k PORT/tcp 停服务并等 6 秒让 trace flush（注释提醒不要 pkill -f 'vllm serve' 以免杀父 shell）；核对 *rank0*.pt.trace.json 存在后运行 allshape ana_shape，最后按 TARGET_N grep OFF/ON tagged CSV 的 decode 行对比。
- id: csv-boundary-and-classification
  kind: doc
  section: CSV 契约、边界与 gemm 专用部分隔离
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - profiler-csv-skill
  - profiler-manual
  - step01-profile
  - ana-shape
  - run-two-csv
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/SKILL.md#L30-L44
  note: 本卡只整理固定源仓脚本/文档中的 vLLM 逐算子 CSV profiling 采集纪律与 CSV 交付契约（静态口径，不声明设备支持、实测性能或可运行承诺）：CSV 基线 9 列（phase, cpu_kernel_name, gpu_kernel_name, input_dims, input_type, count, dur_avg (us), tflops, bandwidth_gbs），随后由独立分类步骤基于 GPU kernel 名+CPU op 名追加 backend 列产出 10 列 profiler_OP_res1_tagged.csv 与 _backend_summary.txt；backend 分类是对 GPU kernel 名 + CPU op 名做有序正则分类，其具体规则表（13 条正则 + 其他兜底）与平台后端名见 ../../vllm/guides/vllm-gemm-op-profiling-csv.md，本卡不复制正则。本卡不展开、由相关卡覆盖的内容：1) gemm 专用 BLAS 日志路线与 gemm-only shape 解析（见 vllm-gemm-op-profiling-csv）；2) MACA 内核名/后端分类正则（见 vllm-gemm-op-profiling-csv）；3) CSV→GEMM 单测生成契约（shape 筛选、目录与测试约定、精度门、模板等，见 gemm-casegen-ut-contract）。本卡只保留采集边界原则：主采集不打开串行化 launch/BLAS 日志类开关（它们仅服务于 gemm-only 交叉验证），解析以全算子为主、gemm-only 仅作补充。
- id: profiling-pipeline-pitfalls
  kind: doc
  section: 失败模式与常见反例
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - profiler-manual
  - profiler-csv-skill
  - common-env
  - online-bench
  - run-two-csv
  - ana-shape
  - test-doc
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/profiler_manual.md#L82-L88
  note: 常见坑：1) 在 'Application startup complete' 之前就发 bench，会打到冷/不存在服务，抓不到 trace；2) vLLM 可能同时产出真正的 rank0 trace 与 async_llm trace，ana_shape 已选 *rank0*.pt.trace.json，不要手解析另一个；3) 同一目录已存在 profiler_OP_res1.csv 时阶段1 会跳过，重新抓取后想重解析必须先删除旧 CSV；4) --enforce-eager 仅当上线本身也是 eager（ENFORCE_EAGER=1）时使用，否则保持 0；5) 主采集保持 MACA_LAUNCH_BLOCKING/MXLOG 关闭，它们只用于 gemm-only 交叉验证路线，开启会扭曲计时；6) 脚本漂移：online_bench.sh 仍调用 vendored benchmark_serving.py（固定切到某工作目录，含 --profile），而 run_two_csv.sh 改用内建 vllm bench serve --profile，注释说明 vendored 版本与 vLLM 0.17.0 不兼容（AnyTokenizer ImportError）；源仓注释提示按当前镜像选择入口（本卡未验证镜像兼容性）；7) 测试说明文档建议模型推理抓取时遍历随机 batch/input、decode 输出可限短（示例固定 10），而 common_env 默认 INPUT_LEN=128、OUTPUT_LEN=256，实际 workload 需按目标并且 online/offline 保持一致；8) run_two_csv 的 fuser -k 会清理该端口服务，注意共享端口；启动与解析耗时长（源脚本注释解析 ~1GB trace 约 10–13 分钟、serve 就绪等待预算 15 分钟/900s 轮询），不要误判卡死。
- id: vllm-op-csv-scope
  kind: doc
  section: 证据与适用边界
  scope:
    platforms: unknown
  evidence:
  - profiler-csv-skill
  - profiler-manual
  - test-doc
  - step01-profile
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/SKILL.md#L1-L44
  note: '本卡只整理固定源仓脚本/文档中的 vLLM 逐算子 CSV 采集工具流程与文件契约（静态口径，claim scope platforms unknown + framework: vllm；不声明设备支持、实测性能或可运行承诺），与 trace→CSV 聚合契约卡 inference/shared/guides/torch-profiler-op-csv-aggregation 配套；双 trace formal/mapping 与 shape capture 见 inference/shared/guides/vllm-profiling-and-shape-capture；源仓工作台脚本记录见 inference/vllm/guides/cudagraph-profiling（仅静态文本，非设备已测规格）。来源为本地源仓；源仓无原始 trace/CSV 运行产物，本卡未执行采集脚本。 新增静态声明 claim（static-csv-column-contract）为 platforms:any，仅复述文档 CSV 列契约；本 scope claim 及其余 claim/来源范围保持 unknown。'
- id: static-csv-column-contract
  kind: declaration
  section: 静态声明：CSV 字段契约
  scope:
    platforms: any
    framework: vllm
  evidence:
  - profiler-manual
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/profiler_manual.md#L15-L19
  note: 源仓 profiler_manual 文档固定的 CSV 字段契约：profiler_OP_res1.csv 表头 9 列 phase、cpu_kernel_name、gpu_kernel_name、input_dims、input_type、count、dur_avg (us)、tflops、bandwidth_gbs；tag_backend 追加 backend 列产出 10 列 profiler_OP_res1_tagged.csv；下游消费 phase、cpu_kernel_name、gpu_kernel_name、input_dims、count、dur_avg、backend，多余列无害。本 claim 仅复述固定文档的静态 CSV 列契约，与硬件型号、设备能力、执行结果或性能无关。
---

# vLLM 逐算子 CSV profiling（通用）

## 核心结论

- 目标是把一次真实 vLLM 前向 trace 转成逐算子 CSV `profiler_OP_res1_tagged.csv`：每行是 `(phase, cpu_kernel_name, gpu_kernel_name, input_dims, count, dur_avg, backend)` 等统计，供后续挑算子/shape 使用。
- 采集铁律：**torch.compile 开、cudagraph 关**（`COMPILATION_CONFIG='{"cudagraph_mode":"NONE"}'` + `ENFORCE_EAGER=0`），**绝不 `--enforce-eager`**；这样既能逐 kernel 归因，又保留上线一致的编译融合核。注意这与“mapping trace 用 `--enforce-eager`”是不同用途：mapping 只用于读核名/映射，逐算子构成采集不能用它。
- **online 优先、offline 补充**：online 用 `vllm serve` + `vllm bench serve --profile` 复现连续批处理与编译融合核的真实算子构成（MoE 等模型尤其重要）；offline 用 `vllm bench throughput --profile` 单大 batch 做交叉验证。两者共用 `common_env.sh`、同卡串行、参数一致。
- 读法建议：本卡只覆盖通用采集、CSV 交付契约与流水线陷阱；若需要平台后端分类正则表（13 条正则 + 其他兜底）、gemm 专用 BLAS 日志路线与 MACA 专用 CSV，跳转 [vLLM-MetaX 逐算子 CSV profiling](../../vllm/guides/vllm-gemm-op-profiling-csv.md)；若需要由 CSV 生成 GEMM 单测，跳转 [GEMM step2 单测生成契约](../../vllm/guides/gemm-casegen-ut-contract.md)；若已有 trace/CSV 需要聚合或排查解析 bug，跳转 [trace → 逐算子 CSV 聚合契约](../../shared/guides/torch-profiler-op-csv-aggregation.md)。

## 编译开、cudagraph 关铁律与 online/offline 对齐

- 铁律（`common_env.sh`、`profiler_manual.md`、`SKILL.md`）：
  - `COMPILATION_CONFIG='{"cudagraph_mode":"NONE"}'`；
  - `ENFORCE_EAGER=0`（只有上线本身也是 eager 时才设 1 并加 `--enforce-eager`）；
  - **绝不能用 `--enforce-eager` 来关图**：它会连 `torch.compile` 一起砍掉，导致抓到原生 `_C::` 核而非上线的 triton 融合核（rms/silu/rope 等），挑出来的 shape 与算子构成是错的。
- 设计解释：`cudagraph_mode: NONE` 只关闭 CUDA Graph 捕获，保留 `torch.compile` 的编译态融合核；每个 kernel 单独 launch，profiler 才能逐 kernel 归因。
- online vs offline：
  - **online（默认优先）**：起 `vllm serve`，用 `online_bench.sh` 或 `run_two_csv.sh` 发 `--profile` 负载；复现真实上线的连续批处理与融合核，对 MoE 等特殊模型更准。
  - **offline（补充/交叉验证）**：`vllm bench throughput --profile` 单进程单大 batch；同一套开关，用来印证 online 的 shape/构成。
  - 三个脚本 `online_serve.sh` / `online_bench.sh` / `offline.sh` 都 `source common_env.sh`，只改一处变量即可保持 online/offline 对齐；online 与 offline 复用同一张卡（同一 `CUDA_VISIBLE_DEVICES`）先后串行执行，不并行。
- `common_env.sh` 主要默认值：

| 变量 | 默认值 |
|---|---|
| `CUDA_VISIBLE_DEVICES` | `${CUDA_VISIBLE_DEVICES:-0}` |
| `MYOPT_ENABLE` / `MYOPT_STATS` | `0` / `1` |
| `VLLM_ENABLE_V1_MULTIPROCESSING` | `0` |
| `INPUT_LEN` / `OUTPUT_LEN` / `NUM_PROMPTS` | `128` / `256` / `10` |
| `MAX_MODEL_LEN` / `MAX_NUM_BATCHED_TOKENS` | `16384` / `8192` |
| `GPU_MEM_UTIL` / `PORT` | `0.92` / `7013` |
| `PROFILER_RECORD_SHAPES` / `PROFILER_USE_GZIP` | `true` / `false` |
| `MACA_LAUNCH_BLOCKING` | `0`（主采集关闭；仅 gemm 专用交叉验证路线临时打开） |

- `common_env.sh` 文本还列出源仓工作台 MACA/TRITON 选核环境变量（源仓注释称与线上一致），其静态说明见 [vLLM-MetaX 性能采集 companion](../../vllm/guides/cudagraph-profiling.md)（非设备支持/实测证明）；主采集不要打开 `MACA_LAUNCH_BLOCKING` 或 `MXLOG_LEVEL`，它们只用于 gemm-only 日志路线且会串行化 launch/写日志、扭曲计时。
- attention backend：源仓文档记录新版 vLLM 已移除 `VLLM_ATTENTION_BACKEND` 环境变量，改用服务端 CLI 参数 `--attention-backend`（`attn_flag()` 在变量非空时生成该 flag）；源仓工作台文本记录某 attention 后端在 warmup 时报缺 `do_kv_cache_update` 接口失败；该记载仅属源仓文本，本卡不据此声明设备支持或可用性，也不将镜像记录当实测结论。

## 在线/离线采集流水线与 CSV 契约

- 产物与列契约：
  - 阶段 1（解析 trace）写 `profiler_OP_res1.csv`，9 列：`phase, cpu_kernel_name, gpu_kernel_name, input_dims, input_type, count, dur_avg (us), tflops, bandwidth_gbs`；
  - 阶段 2（追加 `backend` 列）写 `profiler_OP_res1_tagged.csv`，10 列，并生成 `_backend_summary.txt`（按 phase 的后端耗时占比说明）；
  - 下游消费主列：`phase, cpu_kernel_name, gpu_kernel_name, input_dims, count, dur_avg, backend`；多余列无害。
  - `phase` 由解析器启发式生成：首个输入维 `input_dims[0][0] > 1024` 记 prefill，否则 decode（M 恰好=1024 的 prefill 会误判为 decode）；完整字段定义、合并键与 dtype/公式陷阱见 [trace → 逐算子 CSV 聚合契约](../../shared/guides/torch-profiler-op-csv-aggregation.md)。
- 在线流水线：
  1. `online_serve.sh`（前台）：`vllm serve "${MODEL}" --trust-remote-code --max-model-len ... --max_num_batched_tokens ... --port ... --gpu_memory-utilization ... --no-enable-prefix-caching $(eager_flag) $(attn_flag) --compilation-config "${COMPILATION_CONFIG}" --profiler-config "$(profiler_config_json "${OUT_DIR}")"`，stdout tee 到 `output_<tag>_online/profile_stdout.txt`；等到 `Application startup complete` 再进行下一步。
  2. `online_bench.sh`（或 `run_two_csv.sh`）：施加负载并触发 profiler；`profiler_config_json` 内容为 `{"profiler":"torch","torch_profiler_dir":"<out_dir>","torch_profiler_use_gzip":false,"torch_profiler_record_shapes":true}`；`online_bench.sh` 仍调用 vendored `benchmark_serving.py --profile`（内部切到固定工作目录，源仓不可直接照搬绝对路径），而 `run_two_csv.sh` 改用内建 `vllm bench serve --profile`（见下方漂移说明）。
  3. 停止服务让 profiler flush trace：源脚本用 `fuser -k <PORT>/tcp`（`run_two_csv.sh` 停后 sleep 6），注释提醒不要用 `pkill -f "vllm serve"` 以免杀掉父 shell；trace 落为 `rank0.*.pt.trace.json`。
  4. 解析：`cd allshape_script && bash ana_shape.sh [glob]`。`BASE_DIR` 默认脚本父目录（放 `output_*` 的根），可用 `BASE_DIR=/path` 覆盖；glob 默认 `output_*_online`；Python 解析脚本路径独立于 CWD。
- `ana_shape.sh` 两阶段：
  - 阶段 1：若 `<dir>/profiler_OP_res1.csv` 已存在则 `SKIP-1`（**重抓后要重解析必须先删旧 CSV**）；否则选目录下 `*rank0*.pt.trace.json`（忽略 async_llm trace），调 `GetProfilerInfo_FromLargeFile_opt.py --json-path ... --save-path ...`；
  - 阶段 2：若阶段 1 未产出 CSV 则跳过；否则调 `tag_backend.py <csv>` 生成 tagged CSV 与 backend summary。
- 离线流水线：`offline.sh` 用同一份 `common_env.sh`，执行 `vllm bench throughput --model ... --dataset-name random --random-input-len --random-output-len --random-prefix-len 0 --num-prompts ... --gpu-memory-utilization ... --no-enable-prefix-caching --max-model-len ... --max_num_batched_tokens ... --profile $(eager_flag) $(attn_flag) --compilation-config ... --profiler-config ...`，输出到 `output_<tag>_offline/`，同样用 `ana_shape.sh 'output_*_offline'` 解析。
- `run_two_csv.sh`（OFF/ON 对拍包装）：
  - 默认 `ONLY=both` 依次跑 `MYOPT_ENABLE=0`（OFF）与 `MYOPT_ENABLE=1`（ON），其余负载/模型/端口只来自 `common_env.sh`；
  - 变量：`ONLY ∈ {both,on,off}`、`TARGET_N` 默认 `17920`、`TAG` 默认 `basename(MODEL)`；
  - 每遍：`fuser -k PORT/tcp`、删除旧输出目录、`setsid bash online_serve.sh` 后台启动；用 `seq 1 900` 每秒检查日志是否出现 `Application startup complete`（超时打印日志尾部并失败）；然后执行内建 `vllm bench serve --host 127.0.0.1 --port ... --model ... --dataset-name random --random-input-len ... --random-output-len ... --num-prompts ... --max-concurrency NUM_PROMPTS --profile`；再 `fuser -k PORT/tcp` 停服务、sleep 6、检查 `*rank0*.pt.trace.json` 存在；最后运行 `allshape_script/ana_shape.sh` 解析并打印 CSV 路径；末尾对比两份 tagged CSV 中 `TARGET_N` 的 decode 行。
  - 源脚本注释说明：`run_two_csv.sh` 改内建命令是因为 vendored `benchmark_serving.py` 与 vLLM 0.17.0 不兼容（会 `ImportError: AnyTokenizer`）；解析约 1GB trace 注释耗时约 10–13 分钟，serve 就绪+编译预算约 15 分钟，属于正常长任务。
- 测试说明文档（参考）建议：抓 shape 时使用随机 batch/input 组合遍历、decode 输出固定较短（示例 output size 固定为 10，注：大模型 decode 重复内容不需要太长）；并明确主解析以“解析所有算子”为准、“只解析 gemm”为补充验证。实际默认 `common_env.sh` 的 `INPUT_LEN=128/OUTPUT_LEN=256` 与测试文档不同，需按优化目标选择并保持 online/offline 一致。

## CSV 契约、边界与 gemm 专用部分隔离

- 本卡维护的通用边界：
  - 采集配置（compile 开/cudagraph 关、common_env 对齐、profiler-config JSON、prefix caching 关闭）；
  - 在线/离线流水线脚本和 `ana_shape.sh` 的目录约定、`rank0` trace 选择、已存在 CSV 跳过行为；
  - CSV 9 列基线 + 追加 `backend` 列后的 10 列契约与交付路径。
- 明确**不由本卡展开**（见相关卡）：
  1. **后端分类正则（13 条正则 + 其他兜底）**：`backend` 列由独立分类步骤基于 GPU kernel 名 + CPU op 名做有序正则匹配、首个命中返回、默认「其他」；其具体正则见 [vLLM-MetaX 逐算子 CSV profiling](../../vllm/guides/vllm-gemm-op-profiling-csv.md)，本卡不复制。
  2. **gemm 专用 BLAS 日志路线**：靠串行化 launch 与 BLAS 日志解析 gemm-only shape；主采集必须保持相关开关关闭，避免扭曲计时，具体步骤与参数见 [vLLM-MetaX 逐算子 CSV profiling](../../vllm/guides/vllm-gemm-op-profiling-csv.md)。
  3. **CSV→GEMM 单测生成契约**：从 CSV 按算子/shape 筛选生成 GEMM 单测的目录、命名、测试约定、精度门与模板等，见 [GEMM step2 单测生成契约](../../vllm/guides/gemm-casegen-ut-contract.md)。
- trace → CSV 的解析算法细节（cpu_op/kernel 关联、合并键、phase 启发式、公式与 dtype 陷阱）见 [torch.profiler trace 到逐算子 CSV 聚合契约](../../shared/guides/torch-profiler-op-csv-aggregation.md)。

## 失败模式与常见反例

- **在 `Application startup complete` 前发起 bench**：打到冷或不存在服务，抓不到 trace；必须等就绪。
- **解析了错误的 trace 文件**：vLLM 可能同时生成 `async_llm` 前端 trace 与真正的 `rank0` worker trace；`ana_shape.sh` 已选 `*rank0*.pt.trace.json`，不要手动解析另一个。
- **重跑 `ana_shape.sh` 不重解析**：阶段 1 发现旧 `profiler_OP_res1.csv` 会跳过；重新抓取后要先删除旧 CSV。
- **用 `--enforce-eager` 关图**：会砍掉 torch.compile，改变融合核/算子构成；仅在线上本身是 eager 时才允许 `ENFORCE_EAGER=1`。
- **主采集打开 `MACA_LAUNCH_BLOCKING`/`MXLOG_LEVEL`**：会串行化 launch 或写大量日志、扭曲计时；它们只用于 gemm-only 形状交叉验证。
- **脚本漂移**：`online_bench.sh` 仍调用 vendored `benchmark_serving.py`，而 `run_two_csv.sh` 已改用内建 `vllm bench serve --profile`（前者与 vLLM 0.17.0 不兼容）；直接跑 `online_bench.sh` 前先核对目标镜像兼容性。
- **强制不兼容的 attention 后端**：源工作台镜像记录 warmup 阶段因缺 `do_kv_cache_update` 接口崩溃；不要盲设 `--attention-backend`，先核验镜像支持。
- **workload 不一致**：测试说明文档建议与 `common_env.sh` 默认参数（随机 batch/input、output 10 vs 默认 128/256）不同；两遍对比必须保持同一套负载与开关，只翻转目标优化开关。
- **端口误杀/长耗时误判**：`fuser -k PORT/tcp` 会结束该端口进程；serve 就绪等待 900s、解析大 trace 10–13 分钟属源脚本注释预期，不是必然 hang。
- **标准输出与日志**：`online_serve.sh`/`offline.sh` 已 `tee` 到 `profile_stdout.txt`，排障先看 `Application startup complete`、启动参数与 `--profile` 是否生效。

## 静态声明：CSV 字段契约

源仓 `profiler_manual.md`（L15-19）写明 `profiler_OP_res1.csv` 表头 9 列：`phase, cpu_kernel_name, gpu_kernel_name, input_dims, input_type, count, dur_avg (us), tflops, bandwidth_gbs`；`tag_backend` 追加 `backend` 列产出 10 列 `profiler_OP_res1_tagged.csv`；下游消费 `phase, cpu_kernel_name, gpu_kernel_name, input_dims, count, dur_avg, backend`，多余列无害。该声明仅复述文档静态 CSV 列契约，与硬件、执行结果或性能无关。

## 证据与适用边界

- 平台范围分层：静态声明 claim static-csv-column-contract 为 platforms:any（仅复述固定文档的 CSV 列名/字段契约，与硬件无关）；本卡其余 claim 与来源范围保持 platforms:unknown，不声明设备支持、实测结果或可运行性。


- 本卡只整理固定源仓脚本/文档中的 vLLM 逐算子 CSV 采集工具流程与文件契约（静态口径，claim scope platforms `unknown` + `framework: vllm`；不声明设备支持、实测性能或可运行承诺）；与 [trace → 逐算子 CSV 聚合契约](../../shared/guides/torch-profiler-op-csv-aggregation.md) 配套；双 trace formal/mapping 与 shape capture 见 [vLLM 性能采集与 shape capture 通用工作流](../../shared/guides/vllm-profiling-and-shape-capture.md)；源仓工作台脚本记录与 mx-smi 选卡文本说明见 [vLLM-MetaX 性能采集 companion](../../vllm/guides/cudagraph-profiling.md)（仅静态文本，非设备已测规格）。
- 来源为本地源仓 `metax_agent4kernel_all-master`，文件哈希与路径见 `sources/evidence/agent4kernel-perf/manifest.tsv`；未复制源码或大表，不带本地绝对路径和敏感信息。
- 本卡未运行 vLLM serve/bench/解析脚本；vLLM 0.17.0 兼容性、命令漂移、解析耗时与 attention 后端可用性均无源仓实测记录，本卡未在目标镜像验证。后端分类正则表、gemm-only 日志路线与 GEMM 单测契约见上文链接的相关卡。

### 静态分析边界与未验证项

- 口径：本卡只静态阅读固定源仓脚本/文档中的采集流程、参数与文件契约，未运行 vLLM serve/bench/解析脚本；不声明设备支持、实测性能或可运行承诺；平台适用范围保持 `unknown`。
- 源仓注释提到 vLLM 0.17.0，且 online_bench.sh 与 run_two_csv.sh 存在 vendored/内建命令漂移；源仓未提供目标镜像兼容性、版本证据或 `--attention-backend` 可用性验证记录。
- common_env.sh 默认参数与测试说明文档建议（随机 batch/input、output=10）不完全一致；正文保留两组源值，不合并为单一默认。
- 后端分类正则表（13 条正则 + 其他兜底）、gemm 专用 BLAS 日志路线与 CSV→GEMM 单测契约见 vllm-gemm-op-profiling-csv 与 gemm-casegen-ut-contract 卡，本卡未展开其模式细节。
- 解析耗时/等待时长等数字仅来自源脚本/文档注释，源仓未提供实测记录；本卡不声称任何硬件或平台支持。
