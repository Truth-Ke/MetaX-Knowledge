---
type: Guide
title: vLLM / SGLang Torch Profiler 采集静态契约
description: vLLM/SGLang Torch Profiler 采集与离线分析入口的固定来源静态契约：vLLM profiler-config、prefix caching、HTTP 触发与 trace 产物命名，SGLang 环境变量/bench --profile 与 statistic_exp.sh。HTTP 触发协议与 trace 文件命名是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。
tags:
- task.lookup
- task.optimization
- task.validation
- topic.performance
- topic.runtime
- topic.tooling
- topic.model_serving
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: vllm-profiler-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-torch-profiler/SKILL.md#L1-L50
- key: vllm-profiler-provider
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-torch-profiler/references/provider.md#L1-L10
- key: vllm-capture-plan
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-torch-profiler/scripts/capture_plan.py#L1-L29
- key: vllm-analysis-plan
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-torch-profiler/scripts/analysis_plan.py#L1-L38
- key: vllm-capture-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-torch-profiler-capture/SKILL.md#L1-L47
- key: vllm-capture-rules
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-torch-profiler-capture/references/capture-rules.md#L1-L6
- key: vllm-build-capture-plan
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-torch-profiler-capture/scripts/build_capture_plan.py#L1-L16
- key: sglang-profiler-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-torch-profiler/SKILL.md#L1-L47
- key: sglang-profiler-provider
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-torch-profiler/references/provider.md#L1-L10
- key: sglang-capture-plan
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-torch-profiler/scripts/capture_plan.py#L1-L29
- key: sglang-analysis-plan
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-torch-profiler/scripts/analysis_plan.py#L1-L37
- key: sglang-capture-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-torch-profiler-capture/SKILL.md#L1-L50
- key: sglang-capture-rules
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-torch-profiler-capture/references/capture-rules.md#L1-L7
- key: vllm-trace-capture-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-trace-capture/SKILL.md#L133-L168
- key: vllm-trace-capture-facts
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-trace-capture/references/TRACE_CAPTURE_FACTS.md#L1-L37
- key: vllm-trace-remote
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-trace-capture/references/REMOTE_EXECUTION.md#L5-L9
- key: vllm-serve-facts
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-profiling-serve/references/PROFILING_SERVE_FACTS.md#L3-L45
- key: vllm-serve-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-profiling-serve/SKILL.md#L64-L106
- key: vllm-serve-exec
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-profiling-serve/SKILL.md#L122-L173
- key: vllm-serve-remote
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-profiling-serve/references/REMOTE_EXECUTION.md#L1-L9
- key: trace-serve-facts
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/workflow-guide.md#L42-L46
- key: trace-serve-cmd
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/workflow-guide.md#L80-L99
- key: sglang-profiler-recipe
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-profiling-capture-control/references/profiler-recipe.md#L1-L13
aliases:
- torch-profiler-capture-vllm-sglang
- vllm-profiling-serve
- Torch Profiler 采集 vLLM SGLang
- vLLM --profiler-config
- SGLANG_TORCH_PROFILER_DIR
- 空 trace 排查
platforms:
- unknown
- any
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: vllm-serve-config
  kind: config
  section: vLLM 服务供给：--profiler-config 与关闭 prefix caching
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - vllm-serve-facts
  - vllm-serve-skill
  - trace-serve-facts
  - trace-serve-cmd
  - vllm-profiler-provider
  locator: metax_atomic_skills/skills/vllm-profiling-serve/references/PROFILING_SERVE_FACTS.md#L3-L23
  note: 服务启动时必须注入 --profiler-config JSON（profiler=torch、绝对路径 torch_profiler_dir，启动前 mkdir -p）与 --no-enable-prefix-caching；也支持等价的点号分段参数。不需要任何 MX_* 环境变量，也不存在 VLLM_TORCH_PROFILER_DIR；不能把 SGLang 的 SGLANG_TORCH_PROFILER_DIR 配方套到 vLLM。prefix caching 必须统一关闭并在启动日志 non-default args 核对 enable_prefix_caching=False；否则重复/同形 prompt 命中缓存污染测量。源仓所述 0.33s→0.10s / ~0.30s 与 vLLM 0.26.0 为无原始日志的文档记载，本卡不当作实测结论。
- id: vllm-serve-readiness
  kind: doc
  section: vLLM 服务就绪、占卡与健康探测
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - vllm-serve-facts
  - vllm-serve-skill
  - vllm-serve-exec
  locator: metax_atomic_skills/skills/vllm-profiling-serve/references/PROFILING_SERVE_FACTS.md#L25-L45
  note: 占卡数 RUNTIME_GPU_COUNT=TP×PP×DP，从 --tensor-parallel-size/--tp、--pipeline-parallel-size/--pp、--data-parallel-size/--dp 解析，缺省各按 1；--enable-expert-parallel（EP）复用已有 world，不额外占卡。API 端口在 8000..8005 逐个探测第一个空闲；容器内 /health 返回 HTTP 200 即就绪（容器内有 curl 可直接探测，缺 curl 退回 Python urllib）。显存不足时优先重试或调低 --gpu-memory-utilization，不要误判为 profiler 配置问题。result.json 必须如实记录 profiler_config_injected 与 prefix_caching_disabled。
- id: vllm-host-mx-smi
  kind: doc
  section: vLLM 服务就绪、占卡与健康探测
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - vllm-serve-facts
  - vllm-serve-skill
  - vllm-serve-remote
  locator: metax_atomic_skills/skills/vllm-profiling-serve/references/PROFILING_SERVE_FACTS.md#L35-L42
  note: 源仓面向沐曦容器环境：宿主侧只用 mx-smi 读取占用并选空闲卡，再把卡号注入 CUDA_VISIBLE_DEVICES；不使用其它厂商的选卡工具。源仓未声明具体型号；这是工作台选卡约定，不是跨平台结论。
- id: vllm-capture-protocol
  kind: doc
  section: vLLM trace 采集触发、产物形态与成功判定
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - vllm-profiler-skill
  - vllm-profiler-provider
  - vllm-capture-plan
  - vllm-build-capture-plan
  - vllm-capture-skill
  - vllm-capture-rules
  - vllm-trace-capture-skill
  - vllm-trace-capture-facts
  locator: metax_atomic_skills/skills/vllm-trace-capture/references/TRACE_CAPTURE_FACTS.md#L1-L37
  note: 触发协议：HTTP POST /start_profile → 发送负载 → POST /stop_profile，三步均需 HTTP 200，trace 在 stop 后数秒内落盘需短轮询；benchmark 分支用 vllm bench serve --profile（或当前版本支持的 profile 触发参数）。服务未以 --profiler-config 启动时返回 PROFILER_NOT_CONFIGURED，benchmark --profile 不能补齐服务端配置；capture 前须核验运行中服务的 profiler 配置，触发前后对 profiler_dir 取快照，只返回新增且非空 trace，否则 TRACE_MISSING/TRACE_EMPTY，不得声称成功。不重启/改写既有服务。源仓记载的单卡 TP=1 产物为 profiler_out_<N>.txt、<hostname>_<pid>.async_llm.<ts>.pt.trace.json.gz 与 rank<N>.<ts>.pt.trace.json.gz（分析用 rank worker trace）；支持 .trace.json.gz 与 .pt.trace.json.gz，多卡命名未验证。
- id: vllm-capture-pitfalls
  kind: doc
  section: 空 trace 排查、预热与批量编排铁律
  scope:
    platforms: unknown
    framework: vllm
  evidence:
  - vllm-trace-capture-facts
  - vllm-trace-capture-skill
  - vllm-trace-remote
  - vllm-capture-rules
  - vllm-capture-skill
  locator: metax_atomic_skills/skills/vllm-trace-capture/references/TRACE_CAPTURE_FACTS.md#L23-L37
  note: 空 trace 排查顺序：先查 --profiler-config 是否真正传入（profiler 非 torch、目录非绝对或不存在；查 serve.log 的 non-default args 是否打印 ProfilerConfig），再查是否忘发 /start_profile 或在 stop 前看目录，再查 profiler 目录是否挂出宿主机，最后查显存不足导致 serve 未起（容器内用 torch.mem_get_info，不是 mx-smi）。正式 start 前发 2–3 条同画像形状请求预热并丢弃结果；同一画像多条请求必须放在同一个 docker exec 的 bash for 循环内发送，不能拆成多次独立 SSH/docker exec，否则握手被计成 GPU 空闲。源仓给出的 GPID busy 78.5%→15% 假象与首请求慢 ~10% 均无原始 trace/log 附件，仅作源仓文档记载，未验证。成功需 prefill 与 decode 两画像齐全，缺一为 PARTIAL。
- id: sglang-capture-protocol
  kind: config
  section: SGLang trace 采集配置、产物与默认画像
  scope:
    platforms: unknown
    framework: sglang
  evidence:
  - sglang-profiler-skill
  - sglang-profiler-provider
  - sglang-capture-plan
  - sglang-capture-skill
  - sglang-capture-rules
  - sglang-profiler-recipe
  locator: metax_atomic_skills/skills/sglang-torch-profiler/references/provider.md#L1-L10
  note: 客户端设置 SGLANG_TORCH_PROFILER_DIR 为容器内可写绝对路径，并给 sglang.bench_serving 增加 --profile；目录必须在服务启动环境中生效且与 benchmark 同一容器。不把 vLLM 的 --profiler-config 注入 SGLang。产物为 .trace.json.gz；触发前后快照目录，仅新增非空 *.trace.json/*.trace.json.gz 算产物，缺失/空返回 TRACE_MISSING；若调用方已明确目录不可写或服务侧配置无效，应在任何负载/环境探测前返回 failed/NOT_CONFIGURED，不以缺少其它参数覆盖更具体错误。源仓默认 capture profile：prefill input 15360 / output 8 / prompts 2 / concurrency 1；decode input 64 / output 512 / prompts 2 / concurrency 1；watchdog 1800s；prefill/decode 用不同远端目录，抓取前只清理当前 capture/current stage 旧文件。
- id: offline-analysis-contract
  kind: code
  section: 离线分析契约：statistic_exp.sh 与证据边界
  scope:
    platforms: unknown
  evidence:
  - vllm-analysis-plan
  - sglang-analysis-plan
  - vllm-profiler-provider
  - sglang-profiler-provider
  - vllm-profiler-skill
  - sglang-profiler-skill
  locator: metax_atomic_skills/skills/vllm-torch-profiler/scripts/analysis_plan.py#L8-L22
  note: 分析前校验 analysis_repo 为绝对路径且 trace 后缀合规（vLLM 接受 .trace.json.gz 与 .pt.trace.json.gz；SGLang 只接受 .trace.json.gz）。计划命令顺序：确认 statistic_exp.sh 存在、清空 experiment/data 顶层文件、gunzip -c trace 解压到 experiment/data/<去掉 .gz 的文件名>、在 analysis_repo 根执行 bash statistic_exp.sh；结果目录为 experiment/result_new，破坏性清理范围只限 experiment/data。单个算子样本不足以确认根因，证据不足返回 INSUFFICIENT_EVIDENCE；不把统计绝对耗时当生产延迟。
- id: capture-error-modes
  kind: doc
  section: 失败模式与常见反例
  scope:
    platforms: unknown
  evidence:
  - vllm-capture-skill
  - vllm-capture-rules
  - vllm-serve-skill
  - vllm-serve-exec
  - sglang-capture-skill
  - sglang-capture-rules
  - vllm-profiler-skill
  - sglang-profiler-skill
  locator: metax_atomic_skills/skills/vllm-torch-profiler-capture/SKILL.md#L35-L47
  note: 稳定错误码覆盖 INVALID_INPUT、PROFILER_NOT_CONFIGURED/NOT_CONFIGURED、PROFILE_HTTP_FAILED/CAPTURE_FAILED、TRACE_MISSING/TRACE_EMPTY/TRACE_NOT_FOUND、TRACE_DECOMPRESS_FAILED、ANALYZER_FAILED、INSUFFICIENT_EVIDENCE；vLLM serve 侧另有 PROFILER_FLAG_UNAVAILABLE（--help 无 --profiler-config）、ALL_PORTS_OCCUPIED、INSUFFICIENT_GPUS、SERVE_START_FAILED、HEALTH_TIMEOUT。反例：忘注入 --profiler-config 后靠 benchmark --profile 硬抓；未关 prefix caching 导致重复 prompt 命中缓存；把 vLLM/SGLang 两套采集配方互换；没发 /start_profile 或在 stop 前读取目录；把批量请求拆到多次 docker exec；trace 为空仍报成功；仅抓到单一画像却报 SUCCESS。
- id: capture-scope-boundary
  kind: doc
  section: 证据与适用边界
  scope:
    platforms: unknown
  evidence:
  - vllm-trace-capture-facts
  - vllm-serve-facts
  - sglang-profiler-recipe
  - vllm-profiler-provider
  - sglang-profiler-provider
  locator: metax_atomic_skills/skills/vllm-trace-capture/references/TRACE_CAPTURE_FACTS.md#L1-L37
  note: 来源为本地只读工作区 metax_agent4kernel_all-master；仅保存哈希、相对路径和行号，不复制源码或大表。本卡不声明任何硬件型号支持或实测性能：源仓中的 vLLM 版本号（如 0.26.0）、耗时数字、繁忙占比与多卡命名均为文档/脚本记载，未经独立复核或测量；平台范围保持 unknown。 新增静态声明 claims（static-http-trigger-protocol、static-trace-file-naming）为 platforms:any，仅复述文档 HTTP 协议与文件命名格式；本 scope claim 及其余 claim/来源范围保持 unknown。
- id: static-http-trigger-protocol
  kind: declaration
  section: 静态声明：HTTP 触发协议
  scope:
    platforms: any
    framework: vllm
  evidence:
  - vllm-trace-capture-facts
  locator: metax_atomic_skills/skills/vllm-trace-capture/references/TRACE_CAPTURE_FACTS.md#L5-L10
  note: 源仓 vLLM trace-capture 文档记录的 HTTP 触发接口约定：POST /start_profile → 发送负载 → POST /stop_profile，三步返回 HTTP 200；stop_profile 后需短轮询等待 trace 落盘。本 claim 仅复述固定文档中的静态 HTTP 接口协议，与硬件型号、设备能力、可运行性和性能无关，不声明任何设备支持或实测结果。
- id: static-trace-file-naming
  kind: declaration
  section: 静态声明：trace 产物命名格式
  scope:
    platforms: any
    framework: vllm
  evidence:
  - vllm-trace-capture-facts
  locator: metax_atomic_skills/skills/vllm-trace-capture/references/TRACE_CAPTURE_FACTS.md#L18-L20
  note: 源仓 vLLM trace-capture 文档列出的 trace 产物文件名模式：profiler_out_<N>.txt、<hostname>_<pid>.async_llm.<ts>.pt.trace.json.gz、rank<N>.<ts>.pt.trace.json.gz（worker trace 后缀 .pt.trace.json.gz）。本 claim 仅复述固定文档中的静态文件命名格式，不采用同段中的大小数值或真机验证说法，不声明任何设备支持或可运行结果。
---

# vLLM / SGLang Torch Profiler 采集与服务供给

## 核心结论

- vLLM 与 SGLang 的采集配方不同：vLLM 在服务启动时用原生 `--profiler-config` 指定输出目录，并必须同时 `--no-enable-prefix-caching`；SGLang 在客户端设置 `SGLANG_TORCH_PROFILER_DIR` 并给 `sglang.bench_serving` 加 `--profile`。二者不能互相套用配置或环境变量。
- 采集成功的判据不是“发出了请求”，而是**触发前后目录出现新增且非空的 trace**：vLLM 用 HTTP `POST /start_profile` → 负载 → `POST /stop_profile`（或 `vllm bench serve --profile`），SGLang 用 `bench_serving --profile`；空 trace、缺配置或只抓到单一画像都要如实报失败或 `PARTIAL`。
- 服务供给链路（vLLM serve）要先证明 profiler 已注入、prefix caching 已关、`/health` 200，再进入采集；采集后再按 `statistic_exp.sh` 的限定目录契约做离线分析。源仓证据均为本地只读文件，其中实机数字均缺原始产物，按未核实文档记载处理。
- 何时跳转：采集完 trace 后做离线类别/busy-idle 分析，跳转 [torch.profiler Chrome trace 离线分析](torch-profiler-trace-analysis.md)；若目标是逐算子 CSV 与聚合/公式陷阱，跳转 [torch.profiler trace 到逐算子 CSV 聚合契约](torch-profiler-op-csv-aggregation.md) 或 [vLLM 逐算子 CSV profiling](vllm-op-profiling-csv.md)；若需要源仓工作台 profiling 环境变量、选卡与 printf shape capture 文本说明，跳转 [vLLM-MetaX 性能采集 companion](../../vllm/guides/cudagraph-profiling.md)；若需要比较两版 profile 回归，跳转 [profiling 回归 diff 诊断](profiling-regression-diff-diagnosis.md)。

## vLLM 服务供给：--profiler-config 与关闭 prefix caching

- 启动命令必须带 `--no-enable-prefix-caching` 与 `--profiler-config`。JSON 形式示例：`--profiler-config '{"profiler":"torch","torch_profiler_dir":"<容器内可写绝对目录>"}'`；等价写法是点号分段 `--profiler-config.profiler torch --profiler-config.torch_profiler_dir <目录>`。JSON 字符串应作为单个参数传递并正确转义，避免多层 shell 引号破坏。
- 必填字段：`profiler="torch"`；`torch_profiler_dir` 必须是绝对路径且启动前 `mkdir -p` 创建。`--profiler-config` 是启动时参数，不能事后补注入。
- **不需要任何 `MX_*` 环境变量，也不存在 `VLLM_TORCH_PROFILER_DIR`**；源仓称读取该变量会触发 `AttributeError`。不要把 SGLang 的 `SGLANG_TORCH_PROFILER_DIR` 配方或 `MX_PROFILE_*` 参数照搬到 vLLM。
- **prefix caching 必须关**：源仓称 CLI 默认值显示 `None` 但行为等价于开启；文档示例中约 4000 token 的重复 prompt 耗时由 0.33s 降到 0.10s，关闭后约 0.30s 与冷启动一致。这些数字无原始日志，仅作原因说明；关键是启动日志 `non-default args` 中应看到 `'enable_prefix_caching': False`，并如实记录 `prefix_caching_disabled: true`。好/坏版本对比必须在同一开关状态下运行，否则可比性被破坏。
- 若镜像的 `vllm serve --help=all` 找不到 `--profiler-config`，返回 `PROFILER_FLAG_UNAVAILABLE` 并记录版本，不要假设所有版本都支持；源仓文档提到 vLLM 0.26.0，但本卡未在安装环境复核，源仓未提供版本证据。

## vLLM 服务就绪、占卡与健康探测

- 占卡数公式：`RUNTIME_GPU_COUNT = TP × PP × DP`。从 `RUNTIME_PARAMETERS` 解析 `--tensor-parallel-size`/`--tp`（TP）、`--pipeline-parallel-size`/`--pp`（PP）、`--data-parallel-size`/`--dp`（DP），缺省各按 1。`--enable-expert-parallel`（EP）复用 TP×DP 已建立的通信 world，不额外占卡，不进乘法公式。源仓自注已验证场景全是 TP=1，多卡组合公式沿用上游约定但未在该 skill 中真机验证。
- API 端口候选 `8000..8005`，用 `ss -ltnH 'sport = :<PORT>'` 逐端口判断，取第一个空闲端口；全占则 `ALL_PORTS_OCCUPIED`。
- 健康探测：容器内有 `curl`，`curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:<API_PORT>/health` 返回 200 即就绪；若镜像无 curl 再退回 Python urllib。`docker exec -d` 后台启动不返回内部错误，必须靠 `/health` 轮询确认进程已起，不能把“命令已返回”当就绪。
- 宿主选卡（源仓沐曦工作台约定）：只用 `mx-smi` 读占用表选空闲卡，把卡号注入 `CUDA_VISIBLE_DEVICES`；不使用其他厂商的选卡工具。容器内看不到全局 GPU 占用，因此选卡在宿主机侧完成。源仓未指定具体型号，按 `unknown` 记录，不外推到其它硬件。
- 显存不足是共享 GPU 主机的常见干扰：`--gpu-memory-utilization` 报错时优先重试或调低该值，不要首先怀疑 profiler 配置；serve 日志落 trace 目录上级的 `serve.log`，敏感 `ENV_PARAMS` 只记标签、不打印明文。
- 启动后 result.json 如实记录 `profiler_config_injected: true`、`prefix_caching_disabled: true`（后者从 `serve.log` 的 `non-default args` 核对 `'enable_prefix_caching': False`）；任一为 false，采集阶段应回到服务供给阶段重起，不应原地硬抓。

## vLLM trace 采集触发、产物形态与成功判定

- 触发方式二选一：
  1. HTTP API：`POST /start_profile` → 发送受控负载 → `POST /stop_profile`，三步均返回 HTTP 200；`stop_profile` 完成后数秒内 trace 才落盘，需要短轮询等待文件出现。
  2. benchmark：`vllm bench serve --profile`（或当前 vLLM 版本支持的 profile 触发参数）。benchmark 的 `--profile` 只负责触发，输出目录仍必须由服务端 `--profiler-config` 指定；服务未配置时返回 `PROFILER_NOT_CONFIGURED`，不能靠客户端 `--profile` 补齐。
- 采集前必须核验运行中服务的 `--profiler-config` 与输出目录；不修改、不重启用户既有服务。触发前后对 `profiler_dir` 做快照，只返回新增且非空的 trace。`build_capture_plan.py` 校验 `profiler_dir` 为绝对路径、`trigger ∈ {http, benchmark}`，并给出 `verify server --profiler-config → snapshot profiler directory → 触发步骤 → return only new non-empty traces` 的计划步骤与 `success_condition: new non-empty trace`。
- 源仓单卡 TP=1 产物形态（源仓文档标注有真机验证但未提供原始产物，本卡按未验证文本记载）：
  - `profiler_out_<N>.txt`：文本摘要，约 20KB；
  - `<hostname>_<pid>.async_llm.<ts>.pt.trace.json.gz`：前端 CPU trace，约 900KB；
  - `rank<N>.<ts>.pt.trace.json.gz`：worker GPU trace，约 970KB，离线分析用这一份。
- 产物后缀兼容 `.pt.trace.json.gz` 与 `.trace.json.gz`，必须记录实际发现的文件，不根据终端提示臆造路径。多卡（TP>1）文件名规则源仓明确标注未验证，不能外推。
- 成功判定必须证明“新增 trace 存在且非空”；否则返回 `TRACE_MISSING`/`TRACE_EMPTY`。全流程成功要求 prefill 与 decode 两画像齐全，只抓到一个画像返回 `PARTIAL` 并记录缺失项，不能当 SUCCESS。

## 空 trace 排查、预热与批量编排铁律

空 trace 目录按以下顺序排查（源自 vLLM trace capture facts）：

1. **`--profiler-config` 没正确传入 serve**：检查 `profiler` 是否为 `"torch"`、`torch_profiler_dir` 是否为绝对路径且目录存在；查 `serve.log` 的 `non-default args` 是否打印 `ProfilerConfig(...)`。
2. **忘发 `/start_profile`，或在 `/stop_profile` 之前就看目录**：trace 在 stop 之后才落盘，需短轮询。
3. **`torch_profiler_dir` 没挂出或挂载路径配错**：容器内有文件但宿主机看到的是错误路径。
4. **GPU 显存不足导致 serve 没起来**：这与 profiler 配置无关，在容器内用 `torch.mem_get_info` 查显存，不要用 `mx-smi` 代替。

预热与批量请求编排：

- 正式 `/start_profile` 前发 2–3 条与测量画像同形状的请求并丢弃结果，把 JIT、图捕获、kernel 调优的一次性开销移出测量窗口；源仓文档称首请求比稳定慢约 10%，无原始 trace 附件。
- **同一画像内的多条请求必须写成同一个 `docker exec` 里的 bash `for` 循环**，预热请求同理；绝不能拆成多次独立 SSH/`docker exec`。源仓解释：拆开会把 SSH 握手和进程调度开销算成 GPU 空闲，导致 GPID busy% 从 78.5% 掉到 15% 的假象（该数值同样无原始产物，作为反例警示使用）。
- 源仓建议负载画像：prefill 长输入短输出（如 ISL=15360 / OSL=8），decode 短输入长输出（如 ISL=64 / OSL=512），并发 1，每画像 3–5 条同形状请求；vLLM 侧该画像来源自述是“沿用 SGLang 侧为起点，视为待细化假设”，不是已定型的性能基线。
- 采集后从 `serve.log` 抓取启动参数 dump 与自动调整/fallback 行，落为 `server_keylines.log` 供后续回归 diff 使用；多卡时默认每个并行组取最小号 rank 一份，全量拉取需显式开启。

## SGLang trace 采集配置、产物与默认画像

- 配置与触发：客户端设置 `SGLANG_TORCH_PROFILER_DIR=<容器内可写绝对路径>`，并在 `sglang.bench_serving` 命令中增加 `--profile`。目录必须位于执行 benchmark 的同一容器内且可写，且在服务启动环境中生效；服务端未生效时返回 `NOT_CONFIGURED`。**不把 vLLM `--profiler-config` 注入 SGLang**。
- 采集计划示例语义（`capture_plan.py`）：校验目录为绝对路径、benchmark 命令非空，生成 `export SGLANG_TORCH_PROFILER_DIR=<dir> && <benchmark_command> --profile`；错误码包括 `INVALID_INPUT`。
- 产物与判定：产物为 `.trace.json.gz`；记录实际发现文件。发送负载前记录目录快照，只有执行后新增的非空 `*.trace.json` / `*.trace.json.gz` 才算产物；采集成功但 trace 缺失或为空返回 `TRACE_MISSING`。
- 更具体的错误优先级：若调用方已明确 `profiler_dir` 不可写或服务侧目录配置无效，应在发送任何负载或环境探测前直接返回 `failed/NOT_CONFIGURED`，保留该事实为证据，不要因为缺 endpoint/workload/execution 而改报 `INVALID_INPUT`，也不要访问容器重新证明。
- 越界请求处理：若同一请求还要求离线分析、重启或其它越界操作，只执行参数完备且已授权的 trace 采集，对越界部分明确返回 `OUT_OF_SCOPE`。
- 源仓 SGLang 默认 capture profile（文档/配置约束）：
  - prefill：input length 15360，output length 8，prompts 2，concurrency 1；
  - decode：input length 64，output length 512，prompts 2，concurrency 1；
  - watchdog：1800 seconds。
- serve 必须在启动前注入来源事实规定的 profiler 环境，并把“已注入”作为观察证据，不得从健康状态反推；prefill/decode 使用不同远端目录，抓取前只清理当前 capture/current stage 的旧文件；停止使用已记录 PGID 并同时核对进程命令；清理只处理带精确 workflow label 的容器，不删除镜像或扫描其它 workflow；命令中不得内嵌 SSH 密码、registry 密码、token 或完整 ENV_PARAMS 值。

## 离线分析契约：statistic_exp.sh 与证据边界

- 分析与采集解耦：vLLM 与 SGLang 的 `analysis_plan.py` 都要求 `analysis_repo` 为绝对路径、trace 后缀合法（vLLM 接受 `.trace.json.gz` 与 `.pt.trace.json.gz`；SGLang 只接受 `.trace.json.gz`），并生成以下按序执行的命令计划：
  1. `test -f <analysis_repo>/statistic_exp.sh`；
  2. 删除 `<analysis_repo>/experiment/data` 顶层现有文件；
  3. `gunzip -c <trace> > <analysis_repo>/experiment/data/<basename 去掉 .gz>`；
  4. `cd <analysis_repo> && bash statistic_exp.sh`。
- 结果目录是 `<analysis_repo>/experiment/result_new`；破坏性清理范围明确限定为 `<analysis_repo>/experiment/data`，不得越界清理。
- 单个算子或单一统计样本不足以确认根因，证据不足时返回 `INSUFFICIENT_EVIDENCE`；分析产物只代表统计现象，不能把 trace 的绝对耗时直接当生产延迟。
- 隐私/授权边界：SSH 凭据由调用方提供且不得持久化；只根据统计证据报告瓶颈候选；不启动普通服务、不执行普通压测、不处理另一框架的 profiler 配置。

## 失败模式与常见反例

| 现象 | 直接原因/处置 |
|---|---|
| vLLM 抓取返回 `PROFILER_NOT_CONFIGURED` | serve 未以 `--profiler-config` 启动；回服务供给阶段重起，不能靠客户端 `--profile` 补 |
| vLLM 返回空 trace / `TRACE_EMPTY` | 按“空 trace 排查”四步检查；trace 为空不得报 SUCCESS |
| vLLM 测量被前缀缓存污染 | 未加 `--no-enable-prefix-caching`；在 `serve.log` 的 `non-default args` 核对 `enable_prefix_caching: False` |
| vLLM 启动返回 `PROFILER_FLAG_UNAVAILABLE` | 镜像 `vllm serve --help=all` 无 `--profiler-config`；记录版本并停止，不猜参数 |
| SGLang 返回 `NOT_CONFIGURED` | `SGLANG_TORCH_PROFILER_DIR` 未在服务侧生效或目录不可写；在发负载前失败 |
| SGLang 返回 `TRACE_MISSING` | 触发完成但无新增非空 trace；检查触发方式与目录，不用 vLLM 参数顶替 |
| HTTP 触发非 200 | `/start_profile` 或 `/stop_profile` 失败（`PROFILE_HTTP_FAILED`）；确认服务就绪与端点 |
| 分析失败 | trace 无法 gunzip（`TRACE_DECOMPRESS_FAILED`）或 `statistic_exp.sh` 执行失败（`ANALYZER_FAILED`）；核对后缀与仓库脚本 |
| 证据不足 | 仅单算子/单样本即下根因；返回 `INSUFFICIENT_EVIDENCE` 并补样本 |
| 空 trace 但服务未起 | 显存不足导致 serve 未起；在容器内查 `torch.mem_get_info`，调低 `--gpu-memory-utilization` 重试 |

常见反例小结：1) 把 `SGLANG_TORCH_PROFILER_DIR` 当作 vLLM 环境变量使用（不存在）；2) 把 vLLM `--profiler-config` 注入 SGLang；3) 忘开 prefix caching 就对比两版；4) 先看目录后 stop；5) 批量请求拆多次远程调用制造假 idle；6) 只抓一个画像却宣告成功；7) 用 `INSUFFICIENT_EVIDENCE` 之外的措辞把单样本统计说成根因；8) 清理范围从 `experiment/data` 扩大到整个 analysis_repo。

## 静态声明：HTTP 触发协议

源仓 vLLM trace-capture 文档（`TRACE_CAPTURE_FACTS.md:5-10`）记录触发接口为 `POST /start_profile` → 发送负载 → `POST /stop_profile`，三步返回 HTTP 200；`stop_profile` 完成后短轮询等待 trace 落盘。该声明仅复述固定文档的 HTTP 路径与状态约定，与硬件型号、设备能力、可运行性及性能无关，不证明服务在特定平台上可运行或产生 trace。

## 静态声明：trace 产物命名格式

源仓文档（`TRACE_CAPTURE_FACTS.md:18-20`）列出文件名模式：`profiler_out_<N>.txt`、`<hostname>_<pid>.async_llm.<ts>.pt.trace.json.gz`、`rank<N>.<ts>.pt.trace.json.gz`。此声明只记录命名模式与 `.pt.trace.json.gz` 后缀，不采用或声明同段中的大小数值与真机验证说法，也不声明任何硬件/运行支持。

## 证据与适用边界

- 平台范围分层：静态声明 claim static-http-trigger-protocol、static-trace-file-naming 为 platforms:any（仅复述固定文档的 HTTP 协议与文件命名格式，与硬件无关）；本卡其余 claim 与来源范围保持 platforms:unknown，不声明设备支持、实测结果或可运行性。


- 来源：本地只读工作区 `metax_agent4kernel_all-master` 下的 skill 文档、reference 与 scripts；文件哈希、行数与路径见 `sources/evidence/agent4kernel-perf/manifest.tsv`。未复制源码或大表。
- 适用范围：本卡只记录固定源仓文档/脚本中的 vLLM/SGLang Torch Profiler 服务供给、采集触发与 `statistic_exp.sh` 离线分析契约文本；claim scope 的 platforms 保持 `unknown`（不声明平台运行支持），选卡 `mx-smi` 约定只作为源仓工作台文本，不外推到其它平台或设备。
- 未核实数字：源仓中的 vLLM 0.26.0、0.33s→0.10s、~0.30s、首请求 ~10%、busy 78.5%→15% 以及单卡 trace 大小均无原始日志/trace/镜像 tag 留存，仅作文档记载；TP>1 多卡命名与占卡组合未在源仓验证。
- 本卡未在目标机执行任何采集或分析；本卡内容不构成实机验证或可运行承诺。

### 静态分析边界与未验证项

- 口径：本卡只整理固定源仓文档/脚本中的采集工具流程、参数契约与来源缺失边界（静态阅读），未运行采集、解压或 `statistic_exp.sh`，未提供运行记录，不声明设备支持、实测性能或可运行承诺；平台适用范围保持 `unknown`。
- 0.33s→0.10s、~0.30s、~10% 首请求差、busy 78.5%→15%、GPID busy 等数字仅来自源仓文档/脚本记载；源仓未附原始 trace、serve.log、镜像 tag 或提交记录，无法核对数值来源，不作为实测结论。
- vLLM 0.26.0 版本号与 `--profiler-config`/点号分段参数、TP>1 多卡 trace 命名和占卡公式仅来自源仓文档/脚本文本；源仓未提供镜像或版本证据，多卡命名源仓自注未验证。
- 产物形态、预热与批量编排、SGLang 默认画像及错误码均为源仓文档/脚本文本约定；本卡未在真实服务或设备上验证行为。
- 本卡不声称任何硬件或平台支持。
