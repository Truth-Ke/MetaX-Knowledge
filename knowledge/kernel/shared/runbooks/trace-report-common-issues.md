---
type: Runbook
title: trace-report 常见问题：mcProfiler 代理/端口、kernel filter、mcTracer typo、private_per_thread=0 与 dur=4
description: trace-report 03 常见问题速查：--case-name、CYCLE_TRACE_SAMPLE_MODE=C 与 kernel/repeat/tools.json、tools.json SIGKILL、多个 dpc_N.json、CycleTrace dur=4、kernel-probe plugin 与 source-latency 阶段区分、mcTracer shared_memeory_occupancy typo、private_per_thread=0 PM 溢出、mcProfiler 代理与 PROFILER_PORT 占用、replay 10-100x、MMA/NOP/AP busy Duty、Instruction Distribution cat vs name。
tags:
- task.debugging
- task.integration
- task.validation
- topic.tooling
- topic.runtime
- topic.debugging
status: stable
created_at: '2026-12-22'
updated_at: '2026-12-22'
sources:
- key: common-kernel-filter
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/03-common-issues.md#L14-L74
- key: common-profiler
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/03-common-issues.md#L109-L169
- key: common-metrics
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/03-common-issues.md#L172-L190
aliases:
- trace-report 常见问题
- mcProfiler 代理
- mcProfiler 端口占用
- PROFILER_PORT
- mcTracer typo
- CycleTrace dur=4
- Instruction Distribution cat name
- mcProfiler 缺 JSON
- mcProfiler try to connect
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
symptoms:
- mcProfiler 日志反复 try to connect / Address already in use / Flask 绑定失败或没生成 report JSON
- CycleTrace JSON 过大、kernel filter 后硬件事件为 0、文件含大量 wave token，或 dur=4 / cat vs name 口径不确定
- mcTracer 字段拼写 shared_memeory_occupancy、private_per_thread=0 仍怀疑 PM 溢出，或 profiler 下运行时间明显放大
steps:
- 先按问题分类：代理/端口 → 清代理变量 + NO_PROXY=* + 改 PROFILER_PORT；kernel filter → 核对 sample mode C/args.name/repeat/tools.json；指标口径 → 对照 cat/name、dur=4、AP busy Duty、NOP/MMA 说明。
- 需要改 tools.json 时确认无 SIGKILL/宿主机崩溃，正常退出后核对恢复；共享 workdir 注意检查清理行为。
- kernel 在 profiler 下异常时先在无 profiler 下跑 100 次确认稳定，再降低 --iterations。
- 仍无法解释时转到采集/阶段错误专题卡或指标字典核对字段定义。
exit_criteria:
- 已按常见问题表确认参数/代理/端口/口径原因并给出可验证修正；没有把 dur=4 当作真实延迟、没有用文件大小判断 CycleTrace 有效性。
- 涉及 tools.json/目标环境或参数修改时已说明风险并保留回退路径；需要硬件 duty/冲突时已转到指标字典/分诊卡。
rollback: 将 PROFILER_PORT、CYCLE_TRACE_*、代理环境或 --iterations 等临时改动恢复到上一可用值；若 tools.json 未自动恢复，按备份人工还原；不把 profiler 下异常结果当作稳定性能结论。
claims:
- id: common-issues
  kind: doc
  section: 03 常见问题：kernel filter、mcProfiler 代理/端口、mcTracer typo 与口径
  scope:
    platforms:
    - c500
  evidence:
  - common-kernel-filter
  - common-profiler
  - common-metrics
  locator: metax_atomic_skills/skills/trace-report/references/03-common-issues.md#L14-L74
  note: Kernel filter：--case-name 通常不传（默认 run basename）；CYCLE_TRACE_SAMPLE_MODE=C + 精确 CYCLE_TRACE_KERNEL_NAME + repeat（不设默认 -1；<0 不限；>=0 抽指定 repetition）+ CYCLE_TRACE_TOOLS_JSON；kernelName 用真实 kernel 名（mcTracer/mcProfiler mtreg_occupancy 下方 name/报告/工具输出），不填简称/run 名/猜测；kernel 名不匹配时 MTE/STE/BSM/GLOBAL/ARRIVE/LDU 事件为 0，pipeline 判无效，但文件可能仍有大量 wave start/end token 不一定小；tools.json 正常/失败/INT/TERM 退出恢复，SIGKILL/宿主机崩溃需人工检查恢复；不要为缩小 JSON 盲用 sample mode B/D（工具特定 blit/DIDT 过滤，可能采不到目标 kernel）；small-workgroup recovery 重复 trace 只增加本次命令 launch 次数，不改单次 grid/block/workgroup_count，报告显示 target launch count/invocation scope，聚合 instruction/span 不是单次 latency。mcProfiler：若日志反复 try to connect to server/connect <server>:<port> 或没生成 report_dumped_result.json/report.txt.json，先查 env | grep -i _proxy；标准脚本在 mcProfiler 子进程清 HTTP_PROXY/HTTPS_PROXY/ALL_PROXY/FTP_PROXY 及小写并设 NO_PROXY=*；手工复现同样 env -u ... NO_PROXY=*；端口 Address already in use/127.0.0.1:50123/Flask 绑定失败 → 改 PROFILER_PORT 1..65535 后重跑。mcTracer：shared_memeory_occupancy(%)
    是已知 typo（memeory 非 memory，digest 已处理）；private_per_thread=0 但怀疑 PM 溢出：mcTracer 的 PM 检测是启动时编译器报告，运行时仍可能因寄存器压力溢出，用 mcProfiler Private Read/Write Instructions 或 Compiler Explorer 搜 ldp/stp 双重确认。采集环境：mcProfiler 多次 replay 使运行时间可能比正常长 10-100×（正常）；kernel 在 profiler 下 crash/异常：clock jitter 可影响 timing-sensitive kernel，先在无 profiler 跑 100 次确认稳定，降低 --iterations 减少 replay。指标解读：MMA 占比高（>20%）不等于饱和，查 ap_mma_duty_pct 与 real_ipc；NOP 高+IPC 低提示流水线停顿（memory latency/barrier/bank conflict），用排除法查 smem efficiency + GVM buffer + L2 hit；AP busy Duty=0 可能因 kernel 短/replay 窗口长，关注 Compute Instructions busy Duty；Instruction Distribution 主看 cat（硬件类别），name 只解释子事件（STE 的 S_NOP/Branch、GLOBAL 的 GVM Load/Store）。
gaps: []
---
## 直接结论

- 参数类高频问题：`--case-name` 通常不传；缩小 CycleTrace 用 `CYCLE_TRACE_SAMPLE_MODE=C` + 精确 `CYCLE_TRACE_KERNEL_NAME` + `CYCLE_TRACE_KERNEL_REPEAT` + `CYCLE_TRACE_TOOLS_JSON`；不要为缩小 JSON 盲用 B/D。
- 指标类口径：`shared_memeory_occupancy(%)` 是已知 typo；`private_per_thread=0` 不等于运行时无 PM 溢出；`dur=4` 是 issue slot 不是真实延迟；Instruction Distribution 主看 `cat`，`name` 只解释子事件。
- mcProfiler 卡代理/缺 JSON 先清代理环境并设 `NO_PROXY=*`；端口占用改 `PROFILER_PORT`（默认 50123，1..65535）；多次 replay 使运行时间可能长 10-100×。
- 采集耗时/崩溃先区分正常 replay 放大与 timing-sensitive kernel；先在无 profiler 下跑 100 次确认稳定，必要时降低 `--iterations`。
- 适用范围与依据：C500（MACA）trace-report / profiler 常见参数与指标口径；依据固定源仓 03-common-issues 文档与脚本口径；replay 耗时/阈值属于文档经验，不是本仓实测。

## 03 常见问题：kernel filter、mcProfiler 代理/端口、mcTracer typo 与口径

- **--case-name**：通常不传，默认 run 目录 basename `<kernel>_v<N>_<tag>`；只有对齐外部 mcProfiler case 名才显式传。
- **CycleTrace JSON 过大只抓目标 kernel/repetition**：在 active config 设 `CYCLE_TRACE_SAMPLE_MODE: "C"`、`CYCLE_TRACE_KERNEL_NAME: "<target_kernel_name>"`、`CYCLE_TRACE_KERNEL_REPEAT: "1"`、`CYCLE_TRACE_TOOLS_JSON: "/opt/maca/etc/tools.json"`；脚本自动备份、临时收敛 `cycleTrace.kernels`、运行 sample-mode C、退出恢复。注意：
  - `kernelName` 用真实 kernel 名（mcTracer/mcProfiler mtreg_occupancy 下方 name/报告/工具输出），不要填算子简称、run 目录名或推测名；
  - `repeat < 0` 不限 repetition；设 kernel 名不设 repeat 时脚本用 `-1`；`repeat >= 0` 指定 repetition；
  - kernel 名不匹配时 MTE/STE/BSM/GLOBAL/ARRIVE/LDU 硬件事件变 0，pipeline 判无效，但文件仍可能含大量 wave start/end 冗余 token，不一定小；
  - tools.json 是全局配置；正常/失败/INT/TERM 退出恢复，**SIGKILL 或宿主机崩溃后需人工检查恢复**；
  - 不要为缩小 JSON 盲用 `CYCLE_TRACE_SAMPLE_MODE=B` 或 `D`（工具特定 blit/DIDT kernel 过滤，可能采不到目标 kernel）；
  - small-workgroup recovery（因 TR-COL-006 重复 trace）重复只增加该次命令内目标 kernel 的 launch 次数，不改变单次 launch 的 grid/block/workgroup_count；报告显示 target launch count 与 invocation scope；聚合 instruction count/span 不能解释成单次 kernel latency。
- **多个 dpc_N.json**：N 对应 `--dpc-id`；标准采集要求 `CYCLE_TRACE_DPC_ID` 中请求的每个 DPC 文件都存在并归档；digest/report 只读取逗号列表第一个 DPC（如 `2,3` 归档两个但只分析 `2`）；怀疑 DPC 负载不均可用 Web UI 看全部归档 DPC，或在用户授权后调 DPC 重采。
- **为什么所有指令 dur=4**：CycleTrace 不记录真实延迟，`dur=4` 是 issue slot 计数不是执行周期；真实延迟从 mcProfiler `MTE_4CYCLES/MTE_16CYCLES/MMA_16CYCLES/MMA_32CYCLES` 获取。
- **kernel-probe plugin / source-latency 两阶段区分**：采集阶段问题出现在 `logs/cycle-trace-ng.log`（TR-COL-014/015）；后处理阶段使用 MACA_LINEINFO_BINARY/MACA_OBJDUMP_BIN/llvm-objdump 生成源码行归因，修改 MACA_OBJDUMP_BIN 只影响后处理 `mxobjdump --extract-elf`，不能修 CYCLE_TRACE_BIN plugin。
- **mcTracer `shared_memeory_occupancy(%)`**：已知 typo（`memeory` 非 `memory`），digest/parsers 已回退处理。
- **`private_per_thread = 0` 但怀疑 PM 溢出**：mcTracer 的 PM 检测是启动时编译器报告，运行时仍可能因寄存器压力溢出；用 mcProfiler `Private Read/Write Instructions` 或 Compiler Explorer 搜 `ldp`/`stp` 双重确认。
- **mcProfiler 卡在代理地址/缺 JSON**：日志反复 `try to connect to server`/`connect to <ip>:<port>` 或没生成 `report_dumped_result.json`/`report.txt.json` 时，先 `env | grep -i '_proxy'`；标准脚本在 mcProfiler 子进程清 `HTTP_PROXY/HTTPS_PROXY/ALL_PROXY/FTP_PROXY` 及小写并设 `NO_PROXY=*`；手工复现同样用 `env -u ... NO_PROXY='*' no_proxy='*'`。
- **mcProfiler 端口被占用**：日志 `Address already in use`、`127.0.0.1:50123` 或 Flask 绑定失败 → 改 active config 的 `PROFILER_PORT`（默认 50123，范围 1..65535）后重跑 collect-run。
- **Profiling 导致 kernel 运行时间爆炸**：mcProfiler 多次 replay 采集 counter batch，运行时间可能比正常长 **10-100×**（正常现象，文档经验）。
- **Kernel 在 profiler 下 crash 或不正常**：clock jitter 可影响 timing-sensitive kernel；先在无 profiler 下跑 100 次确认正确性稳定；降低 `--iterations` 减少 replay。
- **MMA 占比高（>20%）但 performance 差**：MMA 指令多不代表 MMA 流水线饱和，可能被 memory 依赖停顿；查 `profiler.ap_mma_duty_pct` 与 `profiler.real_ipc`。
- **NOP 占比高**：C500 没有逐 warp stall 计数器；NOP 高 + IPC 低提示流水线停顿（可能 memory latency、barrier、bank conflict），用排除法先查 smem efficiency + GVM buffer + L2 hit rate。
- **AP busy Duty = 0.00% 但 kernel 在跑**：该指标是 AP busy / Total Cycles；kernel 短或 profiling 窗口长（尤其多次 replay）时会很低；关注 `Compute Instructions busy Duty` 更有意义。
- **Instruction Distribution 看 cat 还是 name**：主分类看 `cat`（事件在哪类 C500 硬件执行）；`name` 只解释子事件（STE 中 S_NOP/Branch、GLOBAL 中 GVM Load/GVM Store）。

## 相关卡

- 排错入口与错误族路由：[trace-report 排错入口](trace-report-troubleshooting.md)
- 采集链路 TR-COL 与 plugin 错误：[trace-report 采集链路错误](trace-report-collect-kernel-errors.md)
- CycleTrace 有效性与 kernel filter：[trace-report CycleTrace 有效性与 kernel filter](../guides/trace-report-cycletrace-validity-kernel-filter.md)
- 指标字典入口：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
- 前门分诊：[profiling-bottleneck-triage](profiling-bottleneck-triage.md)
- 工具链与配置：[profiling-toolchain](../guides/profiling-toolchain.md)
- 系统资料与执行模型边界：[maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)
