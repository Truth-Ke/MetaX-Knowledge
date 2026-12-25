---
type: Guide
title: mcTracer / mcProfiler / CycleTrace 原生用法：选项、产物、采样模式与限制
description: MACA C500 原生 profiler 工具契约：mcTracer 安装/libmcToolsExt.so、--odname/--name/--mctx、tracer_out JSON 与 docker 权限风险；mcProfiler GUI+perf_exec、Metrics/Execute Loop、代理与 PROFILER_PORT；CycleTrace .data→.pftrace、ENABLE_DPG/ISU_FASTMODEL、cycle-trace-sampler --sample-mode A/B/C/D、--target-peu/--target-ap、--pure、dpg_config.json 与 Web UI 2GB 等限制。
tags:
- task.lookup
- task.optimization
- task.integration
- topic.tooling
- topic.performance
- topic.runtime
status: stable
created_at: '2026-12-22'
updated_at: '2026-12-22'
sources:
- key: mctracer
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L59-L121
- key: profiles-overview
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L9-L26
- key: mcprofiler
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L125-L160
- key: collect-mcprofiler-stage
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L1430-L1544
- key: common-03-profiler
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/03-common-issues.md#L120-L148
- key: collection-params
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L119-L164
- key: cycletrace-tools
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L164-L247
- key: kernel-opt-trace
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L348-L366
aliases:
- mcTracer 选项
- mcTracer --odname
- mcProfiler perf_exec
- CycleTrace native limits
- profiling native tools
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: mctracer-contract
  kind: doc
  section: mcTracer：安装、选项与产物
  scope:
    platforms:
    - c500
  evidence:
  - mctracer
  - profiles-overview
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L59-L121
  note: mcTracer 位于 MACA 安装的 bin 目录（文档默认 /opt/maca/bin），依赖 libmcToolsExt.so；Linux 命令行采样端 + win-perf-kit 内的 Windows UI viewer。抓取 Runtime API、Kernel、MCTX（--mctx）、CPU 活动、显存活动；选项 --help/--debug/--odname <name>（默认 tracer_out_${timestamp}）/--name <prefix>（默认 tracer_out-${pid}.json）/--mctx；运行结束在当前路径生成 tracer_out_${timestamp}/tracer_out-${pid}.json。Docker 容器为访问设备/采集可能需 --device=/dev/dri --device=/dev/mxcd --group-add video --privileged 及 MACA_PATH/CUCC_PATH/PATH/LD_LIBRARY_PATH 环境变量（含义：授予容器设备节点访问与高权限；风险：--privileged 会显著扩大容器对宿主的影响面，仅应由目标管理员在受控、已授权环境评估使用，不应直接照抄执行）。
- id: mcprofiler-contract
  kind: doc
  section: mcProfiler：GUI+Linux 采样流程与约束
  scope:
    platforms:
    - c500
  evidence:
  - mcprofiler
  - collect-mcprofiler-stage
  - common-03-profiler
  - collection-params
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L125-L160
  note: mcProfiler 是 Windows GUI + Linux 采样的可视化指标工具：Exec Perf 建任务，选 Metrics（越多越慢）、Env、Command Line（多条命令用 ; 分隔）、Case Name 与 Remote IP；状态 executing→done，多指标触发多轮 Execute Loop n，Case Report 给 Roofline/SOL/Memory/Computing/Scheduling。需要 Linux 侧 SSH 端口与 Windows 网络权限（建议关防火墙拦截）。trace-report 采集端以 mcProfiler perf_exec --cmdline（前缀 export MACA_PATH=/opt/maca/; export LD_LIBRARY_PATH=/opt/maca/lib/:${LD_LIBRARY_PATH}; 后接 OP_EXEC_CMD）--casename <run-basename> --output mcprofiler_raw_<tag> --port <PROFILER_PORT=50123> 调用；标准脚本清 HTTP(S)/ALL/FTP_PROXY 及小写与 NO_PROXY=* 防代理劫持，非 strict 时追加 --timeout-warning-only，内核过滤时追加 --kernelnames <name> --per-kernel。
- id: cycletrace-contract
  kind: doc
  section: CycleTrace：流程、采样、解码与限制
  scope:
    platforms:
    - c500
  evidence:
  - cycletrace-tools
  - kernel-opt-trace
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L164-L247
  note: CycleTrace 流程：GPU 采集 .data → 提取 .pftrace → 上传 Web UI 交互分析；Wave Mode 看每个 wave 指令执行，PE Mode 看每个 PEU 负载，趋势含 Wave inflight/MMA 利用率/Issue rate。Model 环境设 ENABLE_DPG=1、ENABLE_DPG_DUMP=1、ISU_FASTMODEL=0；GPU Silicon 用 cycle-trace-sampler <app>（--sample-mode A/B/C/D 默认 A；--target-peu 4 位 bitmap 默认 0001；--target-ap）显式采集，cycle-trace [data] [target-ap] 解码（--pure 截断 Wave end 之后标记）；dpg_config.json 的 pool_size_MB 建议 4GB/(IOPS×IO_Size×TraceBufferSize)。限制：Web UI 最大 2GB、不支持 Attach elf、不显示 Performance counter、不支持 ISU starve/user data、MMA 指令显示 4 cycles（非精确）。kernel-optimization 另加 DISABLE_QUEUE_SCHEDULE=ON、CYCLE_TRACE_ENABLED=ON、cycle-trace ./c-trace_output.dat_dpc_0 0，观察点 Wave In Flight/AP1 Per Type/MTE 占满/ldg 耗时；Wiki 同时指出不适合大型 App/模型细节分析。
gaps: []
---
## 直接结论

- 三个原生工具定位不同：mcTracer 抓应用级 Runtime API/Kernel/MCTX/CPU/显存时间线；mcProfiler 做 Kernel 级统计采样与 Roofline；CycleTrace 做指令级硬件采样（Wave Mode/PE Mode）。需要静态汇编/occupancy 时用 Compiler Explorer，分段耗时用 AP 时钟计数器，硬件计数器采样用 Perf Counter。
- 本页只讲原生工具的安装/选项/产物/限制；走标准 `trace-report collect-run` 流程见 [profiling-toolchain](profiling-toolchain.md) 与 collect-run 配置/阶段卡。
- 容器设备/`--privileged` 示例与默认工具路径仅解释含义与风险，执行前按目标环境核对并由管理员授权。
- 适用范围与依据：MACA（C500）原生 mcTracer / mcProfiler / CycleTrace；依据固定源仓 profiling-tools 文档与采集脚本；默认路径、容器权限示例需按目标环境核对，未在 C500 实机复跑。

## mcTracer：安装、选项与产物

- 来源与依赖：MACA 软件包内置，文档默认位于 `/opt/maca/bin`；依赖 `libmcToolsExt.so`。
- 组成：Linux 命令行采样端 `mcTracer` + win-perf-kit 内的 Windows UI `mcTracer-Viewer`；viewer 直接打开 `tracer_out-${pid}.json` 查看 Timeline trace。
- 抓取类型：Runtime API、Kernel、MCTX 自定义标签段（需 `--mctx`）、CPU 活动、显存活动。
- 命令行：`mcTracer [选项] <user program> [args]`；选项包括 `--help`、`--debug`（输出自身调试信息）、`--odname <name>`（自定义输出目录名，默认 `tracer_out_${timestamp}`）、`--name <prefix>`（自定义文件名前缀，默认 `tracer_out-${pid}.json`）、`--mctx`。
- 产物：程序结束后在当前路径生成 `tracer_out_${timestamp}/tracer_out-${pid}.json`。trace-report 采集时按**本次 marker 之后**生成的最新 `tracer_out_*/tracer_out-*.json` 复制为 `<run-dir>/tracer_out.json`，避免误取旧目录。
- Docker 权限/挂载示例（仅解释含义与风险）：源文档列出 `--device=/dev/dri --device=/dev/mxcd --group-add video --privileged` 及 `MACA_PATH`/`CUCC_PATH`/`PATH`/`LD_LIBRARY_PATH` 四组环境（路径以目标安装为准）。`--privileged` 与设备挂载会让容器获得设备访问与高权限，可能扩大对宿主的影响面；是否使用及如何限制权限需目标环境管理员确认，不要直接照抄执行。

适用场景：探查同步/协同问题、活动发生时间与关联性、快速摸排最耗时活动、判断瓶颈在 GPU kernel 还是 CPU 调度。它不是 kernel 内指令或硬件计数器工具；需要硬件 duty/conflict 时转 mcProfiler，需要逐指令时间线时转 Cycle Trace。

## mcProfiler：GUI+Linux 采样流程与约束

- 架构：Windows GUI + Linux 采样节点。使用流程：`+Exec Perf` 建任务 → 选择 Metrics（指标越多采集轮数与耗时越大）→ 填 Environment Variables（如 `MACA_PATH`、`LD_LIBRARY_PATH`）→ 填 Command Line（目标程序命令，多条用 `;` 分隔）→ Case Name 与 Remote IP → 状态 `executing`→`done`（多指标会执行多轮测量 `Execute Loop n`）→ Case Report 查看 Roofline 与各维度指标。
- 核心页面/功能：Roofline（SOL）、Memory（缓存/内存效率）、Computing（计算单元与指令调度效率）、Scheduling（Block/Wave 调度）、深层次资源使用与指标。
- 前置条件：Linux 采样端需开放 SSH 端口；Windows 侧需相应网络权限并建议关闭防火墙拦截。
- trace-report 采集侧（`collect_trace_profile.sh`）：通过 `perf_exec` 传
  `--cmdline "<export MACA_PATH=/opt/maca/; export LD_LIBRARY_PATH=/opt/maca/lib/:${LD_LIBRARY_PATH}; <OP_EXEC_CMD>>"`、`--casename <run 目录 basename>`、`--output <run-dir>/mcprofiler_raw_<tag>`、`--port <PROFILER_PORT>`；当 `REQUIRE_MCPROFILER != true` 时追加 `--timeout-warning-only`；设置 `CYCLE_TRACE_KERNEL_NAME` 时追加 `--kernelnames <name> --per-kernel`。
- 代理与端口排错：子进程清 `HTTP_PROXY/HTTPS_PROXY/ALL_PROXY/FTP_PROXY` 及小写同名变量并设 `NO_PROXY=*`；出现 `Address already in use`、`127.0.0.1:50123` 或 Flask 绑定失败时，修改 active config 的 `PROFILER_PORT` 为未占用 1..65535 端口后重跑。
- 严格性：`REQUIRE_MCPROFILER=false` 时 mcProfiler 失败/超时/缺 JSON 只 warning，报告相关指标写 `N/A`；`true` 时命令级两个 JSON（`mcprofiler_report_dumped.json`、`mcprofiler_report.txt.json`）必须完整可解析，kernel 过滤下以完整 per-kernel occurrence 规则为准（详见 [trace-report 采集链路错误](../runbooks/trace-report-collect-kernel-errors.md)、[C500 profiler 指标字典](../../../metax/maca/guides/c500-profiler-metrics.md)）。

## CycleTrace：流程、采样、解码与限制

- 分析流程：GPU 引擎采集 trace 数据生成 `.data` → 提取格式化 `.pftrace` → 上传 Cycle Trace Web 页面 → 交互式缩放/切片分析（时间线标注 BaseTS 绝对起始、WindowTS 窗口起始）。
- 视图与趋势：Wave Mode 看每个 Wave 的指令执行；PE Mode 看每个 PEU 的负载；GPU 性能趋势含 Wave inflight、MMA 利用率、Issue rate。
- Model 环境：`ENABLE_DPG=1`、`ENABLE_DPG_DUMP=1`、`ISU_FASTMODEL=0`（打开 DPG 后运行 Kernel 直接输出原始 trace 文件）。
- GPU Silicon 环境：必须通过 `cycle-trace-sampler <sampler-options> [executable] [program-args]` 显式采集；选项 `--sample-mode A/B/C/D`（默认 A=All 采集所有 Kernel）、`--target-peu <bitmask>`（4 位，默认 `0001` 采 PEU0）、`--target-ap <n>`。
- 解码：`cycle-trace [input-data.dat] [target-ap] <options>`，`--pure` 截断 Wave end 标记之后的指令标记以保持时序一致；`dpg_config.json` 放 cycle-trace 根目录，GPU Silicon 建议 `pool_size_MB = 4GB / (IOPS × IO_Size × TraceBufferSize)`。
- 已知限制（必须写进边界）：Web UI 最大 2GB 文件；不支持 Attach elf；Performance counter 暂不支持显示；ISU starve/user data 暂不支持；MMA 指令显示为 4 cycles（非精确 MMA cycles）；Wiki 同时说明不适合大型 App/模型的细节分析（只关注整体 Wave 分发）。
- `kernel-optimization` 的深度分析入口另设 `ENABLE_DPG=1 ENABLE_DPG_DUMP=1 ISU_FASTMODEL=0 DISABLE_QUEUE_SCHEDULE=ON CYCLE_TRACE_ENABLED=ON`，运行 `cycle-trace-sampler <app>` 后 `cycle-trace ./c-trace_output.dat_dpc_0 0` 产出 `.pftrace`；观察点：Wave In Flight（并行度）、AP1 Per Type（AP 指令分布）、计算瓶颈看 MTE 占满、访存瓶颈看 `ldg` 耗时过多。

## 相关卡

- 工具选择入口：[profiling-toolchain](profiling-toolchain.md)
- trace-report collect-run 配置与产物：[trace-report collect-run 配置与产物](trace-report-collect-run-config.md)
- 阶段状态机与自动选卡：[trace-report collect-run 阶段状态机与自动选卡](trace-report-collect-stages-and-autoselect.md)
- CycleTrace 有效性与 kernel filter：[trace-report CycleTrace 有效性与 kernel filter](trace-report-cycletrace-validity-kernel-filter.md)
- 阶段耗时与 Wave/PE 视图：[stage-timing-analysis](stage-timing-analysis.md)
- 指标字典入口：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
