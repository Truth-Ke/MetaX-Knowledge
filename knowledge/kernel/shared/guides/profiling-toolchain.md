---
type: Guide
title: MACA（C500）抓 Kernel 用什么 Profiler：mcTracer / mcProfiler / CycleTrace 工具选择与采集入口
description: MACA（C500）抓 Kernel 的 Profiler 选择决策：按粒度比较 mcTracer、mcProfiler、CycleTrace 与 Compiler Explorer、AP 时钟计数器、Perf Counter；给出 trace-report collect-run 标准入口、31 键 active config、执行模式、run 目录/产物、阶段状态机与自动选卡、CycleTrace 有效性与 kernel filter、source-latency/pydpg 专题卡入口，以及双副本差异、默认冲突与无实测边界。
tags:
- task.lookup
- task.optimization
- task.integration
- topic.tooling
- topic.performance
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: profiles-overview
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L9-L26
- key: compiler-explorer
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L29-L35
- key: wiki-summary-tools
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L85-L85
- key: kernel-opt-trace
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L348-L366
- key: env-config-keys
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/env_config.py#L9-L41
- key: top-env-config
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: trace-report/scripts/trace_report/env_config.py#L9-L38
- key: preflight-config
  role: constraint
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/00-preflight.md#L9-L80
- key: top-preflight
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: trace-report/reference/00-preflight.md#L49-L73
- key: env-template
  role: constraint
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report_env.yaml#L17-L50
- key: top-template
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: trace-report/config/trace_report_env.yaml#L17-L38
- key: env-run-template-path
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report_env.py#L45-L64
- key: collection-params
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L119-L164
- key: top-errors-code
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: trace-report/scripts/trace_report/errors.py#L8-L83
- key: top-errors-doc
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: trace-report/reference/09-error-troubleshooting.md#L1-L84
aliases:
- profiling-toolchain
- MACA Profiler 工具选择
- 抓 Kernel 工具选择
- C500 profiling 工具链
- mcTracer mcProfiler CycleTrace
- C500 性能证据采集
platforms:
- c500
claims:
- id: tool-overview-decision
  kind: doc
  section: 工具总览与选择决策
  scope:
    platforms:
    - c500
  evidence:
  - profiles-overview
  - compiler-explorer
  - wiki-summary-tools
  - kernel-opt-trace
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L9-L26
  note: 六类工具与粒度/方法：Compiler Explorer（指令级静态：Occupancy、stp/ldp Private Memory、访存 32/64/128-bit、指令重排）、AP 时钟计数器（Kernel 段插桩）、Perf Counter（Kernel 级采样）、mcTracer（应用级事件追踪）、mcProfiler（Kernel 级统计采样 + Roofline）、Cycle Trace（指令级硬件采样：每周期指令发射）。决策流：mcTracer 先定位耗时活动 → mcProfiler 看 Roofline 与指标判计算/访存 → Cycle Trace 查指令调度/Bank Conflict/延迟隐藏 → Compiler Explorer + AP 计时验证。工具链顺序另见 SUMMARY:85。
- id: copy-differences-evidence-boundary
  kind: doc
  section: 双副本差异、证据边界与反例
  scope:
    platforms:
    - c500
  evidence:
  - env-config-keys
  - top-env-config
  - preflight-config
  - top-preflight
  - env-template
  - top-template
  - env-run-template-path
  - collection-params
  - top-errors-code
  - top-errors-doc
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/env_config.py#L9-L41
  note: 源仓存在两套 trace-report 副本：metax_atomic_skills/skills/trace-report/references/（新版，KNOWN_KEYS 31；91 个 TR ID；有 source-latency/per-kernel/usecase/report_check）与顶层 trace-report/（旧版，KNOWN_KEYS 28，无 AUTO_SELECT_DEVICE_TIMEOUT_SECONDS/SKIP_MCPROFILER/MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD；旧文档 65 个 TR ID，errors.py 57 个正则，旧脚本并集 66（含文档表缺的 TR-WF-005）；模板默认工具路径 /opt/maca-20250727/bin/cycle-trace-ng、/opt/mcProfiler-linux/mcProfiler）。两副本行号和部分字段/编号不可互换；本卡 trace-report 行为以新版 references 路径为准，旧版仅用于核对差异。新版 trace_report_env.py 的 SCRIPT_DIR.parent/config/trace_report_env.yaml 在 references 布局下不存在（模板实际在 references/trace_report_env.yaml），这是副本打包路径缺陷，不能照搬目录假设。全部事实来自文档/脚本/配置原文，源仓无 C500 实测产物与性能数字，不能写成已验证平台行为；默认路径、容器名、用户、主机与挂载参数是示例，执行前按目标环境核对。禁止手工拆分 collect-run 底层阶段或用跨 run/旧 scope 的部分产物继续生成报告；受保护配置未经用户确认不改。
gaps: []
---
## 直接结论

- 在 MACA/C500 上抓 Kernel，先按要回答的问题选 Profiler 工具：应用级事件/同步与最耗时活动看 mcTracer，Kernel 级统计与 Roofline 看 mcProfiler，周期/指令级硬件采样看 CycleTrace；静态指令/寄存器看 Compiler Explorer，Kernel 分段耗时看 AP 时钟计数器，硬件计数器采样看 Perf Counter。
- 本卡是工具选择入口与 trace-report 标准采集路径索引；原生工具选项/限制、collect-run 配置/产物、阶段状态机/自动选卡、CycleTrace 有效性与 kernel filter、source-latency/pydpg 已拆到下方专题卡，避免单卡过长。
- 源仓只有文档/脚本/模板，无 C500 实测产物；默认工具路径与样例容器/挂载参数不可直接照抄，受保护配置与高风险权限操作需目标管理员确认。
- 标准采集走 `trace_report_env.py collect-run` 与 active config（新版 31 键）；source-latency、kernel filter 与 pydpg fast path 都是有条件的附加路径。拿到产物后按指标/阈值分流见 [c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md) 与 [profiling-bottleneck-triage](../runbooks/profiling-bottleneck-triage.md)；遇到 `TR-*` 失败见 [trace-report-troubleshooting](../runbooks/trace-report-troubleshooting.md)。

## 工具总览与选择决策

| 工具 | 粒度 | 方法 | 主要用途 | 关键检查 |
|---|---|---|---|---|
| Compiler Explorer | 指令级 | 静态 | 看汇编与 Occupancy | Occupancy 报告；出现 `stp`/`ldp` 表示变量落入 Private Memory（片外，代价接近 Global）；访存指令 32/64/128-bit；指令重排 |
| AP 时钟计数器 | Kernel 段 | 插桩 | 分段耗时 | `__builtin_mxc_get_time()` 取起止差值（用法见 [stage-timing-analysis](stage-timing-analysis.md)） |
| Perf Counter | Kernel 级 | 采样 | 硬件性能计数器 | 结合性能建模发现瓶颈 |
| mcTracer | 应用级 | 事件追踪 | 端到端活动与同步排查 | 先定位最耗时活动、判断 GPU kernel 还是 CPU 调度 |
| mcProfiler | Kernel 级 | 统计采样 | 指标 + Roofline | 判断算得慢还是拷贝慢、缓存命中、Bank Conflict |
| Cycle Trace | 指令级 | 硬件采样 | 每周期指令发射 | 指令调度、Wave 分发、PEU 利用率、Bank Conflict、延迟隐藏 |

### 抓 Kernel 工具选择（按问题选）

| 要解决的问题 | 首选入口 | 交付的证据/粒度 | 何时换工具或停止 |
|---|---|---|---|
| 先看整段应用里 kernel 调用顺序、同步等待、CPU/GPU 活动谁最耗时 | mcTracer | 应用级 Runtime API/Kernel/MCTX/CPU/显存时间线 | 定位到单个 kernel 后换 mcProfiler 看指标；要继续抓逐指令时间线换 CycleTrace |
| 判断这个 kernel 是算得慢还是搬运慢，看 Roofline、缓存命中、Bank Conflict | mcProfiler | Kernel 级统计采样与 Roofline 维度 | 指标指向指令调度/延迟隐藏时换 CycleTrace；想看编译产物换 Compiler Explorer |
| 下钻每个 wave/PEU 的指令发射、调度与延迟隐藏 | CycleTrace | 指令级硬件采样（Wave Mode/PE Mode） | 遇到无硬件事件或 kernel name 不匹配先修复有效性条件；源文档指出不适合大型 App/模型的细节分析时停止外推 |
| 静态查看编译产物的寄存器、Private Memory 与访存宽度 | Compiler Explorer | 指令级静态汇编与 Occupancy | 需要实测耗时或硬件计数器时转 AP 时钟计数器、Perf Counter 或 mcProfiler |
| 只取 kernel 内分段耗时或单 kernel 硬件计数器采样 | AP 时钟计数器 / Perf Counter | 插桩计时 / Kernel 级采样 | 需要完整指标与 Roofline 时转 mcProfiler；需要标准采集流程与报告时用 `trace-report collect-run` |

需要按标准流程把 mcTracer、CycleTrace、mcProfiler 串起来并产出可核对报告时，走 `trace_report_env.py collect-run` 与 active config；不要手工拆阶段。工具原生选项/命令/限制见 [mcTracer / mcProfiler / CycleTrace 原生用法](profiling-native-tools.md)。

决策顺序（source：profiling-tools 工具选择决策）：先用 mcTracer 快速定位最耗时活动；再用 mcProfiler 看 Roofline 与指标确定计算/访存瓶颈；深度调优用 Cycle Trace 查指令级行为；微架构验证用 Compiler Explorer + AP 时钟计数器核对编译器行为。SUMMARY 给出的工具链顺序是：`cucc`/`mxcc` 编译 → mcTracer（端到端）→ mcProfiler（Kernel 级指标）→ Cycle Trace（指令级）→ Compiler Explorer（汇编）。

## trace-report 标准入口与专题卡导航

| 问题 / 参数 | 直达专题卡 |
|---|---|
| 标准入口命令、`--config`/`--set`/`--force`、31 个 `KNOWN_KEYS`、默认值与模板冲突、四执行模式、受保护配置、`TRACE_REPORT_SSH_PASSWORD`、run 目录与产物、`collection_manifest`、清理 | [trace-report collect-run 配置与产物](trace-report-collect-run-config.md) |
| `collect-run` 阶段顺序与状态机（`validate`→`collect`→`source-latency`→`refresh-report`→`check-report`→`split-usecases`→`workflow-summary`）、失败清理、`COLLECT_TIMEOUT_SECONDS`、三工具底层命令、`MACA_VISIBLE_DEVICES=-1` 自动选卡 | [trace-report collect-run 阶段状态机与自动选卡](trace-report-collect-stages-and-autoselect.md) |
| CycleTrace 硬件事件有效性、`CYCLE_TRACE_KERNEL_NAME`/`args.name`（TR-COL-016）、`CYCLE_TRACE_SAMPLE_MODE` A/B/C/D、`CYCLE_TRACE_TOOLS_JSON` 改写与 SIGKILL 风险、`CYCLE_TRACE_TARGET_PEU`/`AP`/`DPC_ID` | [trace-report CycleTrace 有效性与 kernel filter](trace-report-cycletrace-validity-kernel-filter.md) |
| `ENABLE_SOURCE_LATENCY=true`、`MACA_SOURCE_FILE`/`MACA_LINEINFO_BINARY`/`MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD`、`--kernel-probe`、固定 cycle 模型、pydpg bulk 安装与注入 | [trace-report source-latency 与 pydpg bulk 入口](trace-report-source-latency-pydpg-entry.md) |
| 原生 mcTracer/mcProfiler/CycleTrace 选项、采样模式、产物与限制 | [mcTracer / mcProfiler / CycleTrace 原生用法](profiling-native-tools.md) |

## 双副本差异、证据边界与反例

- **双副本不可混用**：源仓同时有新版 `metax_atomic_skills/skills/trace-report/references/` 与旧版顶层 `trace-report/`。新版 31 个 KNOWN_KEYS（多 `AUTO_SELECT_DEVICE_TIMEOUT_SECONDS`、`SKIP_MCPROFILER`、`MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD`），有 source-latency/per-kernel/usecase/report_check；旧版 28 键，无这些能力。两副本行号、部分默认路径（cycle-trace-ng 20250727 vs 20260505、mcProfiler `/opt/mcProfiler-linux` vs restricted 路径）与错误编号/集合（新版 91 个 TR ID；旧版文档 65 个 ID、errors.py 57 正则、脚本并集 66，含文档表缺的 TR-WF-005）均不同，引用时必须固定副本路径与 sha256（见 `sources/evidence/agent4kernel-trace/manifest.tsv`），不可用一版行号读另一版。
- **模板路径缺陷**：新版 `trace_report_env.py` 位于 `references/`，但 `SCRIPT_DIR.parent / "config/trace_report_env.yaml"` 指向不存在的 `config/`，实际模板在 `references/trace_report_env.yaml`；复制/调用时要按真实目录传模板或修路径，不能假设与旧顶层目录布局一致。
- **无实测产物**：源仓只有文档、脚本与模板，没有 C500 实机采集的 `.json`/`.pftrace` 或性能数字；本卡所有默认值/路径/阈值均为文档与脚本级事实，不构成平台实测结论或版本兼容承诺。
- **反例：只凭文件大小判断 CycleTrace 有效性。** kernel name 不匹配时硬件事件为 0，但 JSON 仍可能包含大量 wave start/end token，文件不一定小；必须检查硬件 cat 计数。
- **反例：把模板/sample 值当目标默认。** 模板 YAML 中的容器名、用户、主机、挂载路径、绝对 workdir 是样例；`00-preflight` 与模板的 `MACA_VISIBLE_DEVICES`/`SKIP_MCPROFILER` 默认互相冲突；按目标 active config 与安装目录核对。
- **反例：把 SIGKILL 当正常退出。** tools.json 备份只在脚本退出 trap 中恢复；被 SIGKILL 或宿主机崩溃后必须人工检查恢复，否则后续 `cycle-trace-ng` 会继续带着被改写的 `cycleTrace.kernels`。
- **反例：在共享 workdir 直接跑采集。** 成功/失败退出都会按名清理 workdir 顶层 `tracer_out_*`、`.2*.db`、`c-trace*.json` 及 `.out`；共享目录可能误删他人同名产物。
- **停止条件**：`collection_manifest.json` 的 `missing_required`/`invalid_required` 非空、CycleTrace 无硬件事件、kernel name 不匹配（TR-COL-016）、`REQUIRE_MCPROFILER=true` 而 mcProfiler 缺/无效、`ENABLE_SOURCE_LATENCY=true` 而 source-latency 任一阶段失败，均应停止并修复，不得拿部分产物出高置信报告。

## 相关卡

**何时跳转**：当你要解释 `metrics_all` 的字段/阈值时跳到 [c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)；当采集命令失败、需要按 `TR-*` 定位阶段时跳到 [trace-report-troubleshooting](../runbooks/trace-report-troubleshooting.md)。其余相关主题见下方。

- 原生工具选项与限制：[profiling-native-tools](profiling-native-tools.md)
- 指标字段、派生公式、阈值与冲突：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
- 报告前门分诊与 A–H 模式：[profiling-bottleneck-triage](../runbooks/profiling-bottleneck-triage.md)
- TR-* 错误码与排错：[trace-report-troubleshooting](../runbooks/trace-report-troubleshooting.md)
- 单 kernel 过滤、per-kernel occurrence 与 usecase 拆分：[trace-report-kernel-filter-and-usecase-split](../../../metax/maca/guides/trace-report-kernel-filter-and-usecase-split.md)
- source-latency 归因模型：[trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)
- pydpg bulk 安装与启用：[cycle-trace-pydpg-bulk](../../../metax/maca/guides/cycle-trace-pydpg-bulk.md)
- 阶段耗时插桩与 Wave/PE 视图：[stage-timing-analysis](stage-timing-analysis.md)
- Hang 与运行时日志分流：[hang-and-runtime-log-diagnosis](../runbooks/hang-and-runtime-log-diagnosis.md)
- 指标解释方法论：[roofline-and-metric-interpretation](roofline-and-metric-interpretation.md)
- 通用报告契约：[profiling-report-evidence-contract](profiling-report-evidence-contract.md)
- 已有内核瓶颈 runbook：[compute-bound](../runbooks/compute-bound.md)、[memory-bound](../runbooks/memory-bound.md)、[pipeline-stalls](../runbooks/pipeline-stalls.md)、[low-occupancy](../runbooks/low-occupancy.md)、[shared-memory-pressure](../runbooks/shared-memory-pressure.md)、[register-pressure](../runbooks/register-pressure.md)、[wave-tail](../runbooks/wave-tail.md)
