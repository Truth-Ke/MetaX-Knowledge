---
type: Guide
title: Kernel 阶段耗时分析：AP 时钟计数器 __builtin_mxc_get_time 与 Cycle Trace Wave/PE 视图
description: 用 AP 时钟计数器在 kernel 内插桩拆分逻辑段耗时的四步法（寄存器缓存、结束后打印、编译器重排排查与 __builtin_mxc_get_time 示例），以及用 Cycle Trace 的 Wave Mode/PE Mode、Wave inflight/MMA 利用率/Issue rate 趋势、Model 环境变量、cycle-trace-sampler/cycle-trace 采样解码选项与 Web UI 限制做阶段/指令级定位；含观察点、手算/排错反例与证据边界。
tags:
- task.optimization
- task.debugging
- task.lookup
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: ap-counter
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L39-L55
- key: ct-views
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L164-L191
- key: ct-sampler
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L205-L247
- key: kernel-opt-step2
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L348-L366
- key: tools-overview
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L9-L26
aliases:
- stage-timing-analysis
- AP 时钟计数器
- __builtin_mxc_get_time
- Cycle Trace Wave Mode
- Cycle Trace PE Mode
- cycle-trace-sampler
- 阶段耗时分析
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: ap-clock-counter-steps
  kind: doc
  section: AP 时钟计数器四步法
  scope:
    platforms:
    - c500
  evidence:
  - ap-counter
  - tools-overview
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L39-L55
  note: 在 Kernel 内插桩计时的 4 步：(1) 将 Kernel 按逻辑分块，分别统计各块耗时；(2) 对耗时较多的块继续细分；(3) 使用寄存器缓存统计结果，不要写到内存；(4) 在 Kernel 原逻辑结束后才可 log 打印。示例用 __builtin_mxc_get_time() 取 start/end（uint32_t），cycles = end - start。注意编译器可能重排指令；若统计结果不符合预期，在汇编中搜索 get_time 指令确认位置。源文只给用法，未附 SDK 头文件核实或实测输出样例，符号与时间单位需在目标工具链确认。
- id: ct-wave-pe-mode
  kind: doc
  section: CycleTrace Wave Mode 与 PE Mode
  scope:
    platforms:
    - c500
  evidence:
  - ct-views
  - tools-overview
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L164-L191
  note: CycleTrace 提供交互式 Web UI 与指令级分析：显示 Kernel 指令流、时间线缩放；两种视图模式 Wave Mode（观察每个 Wave 的指令执行）与 PE Mode（Processing Element 视角观察每个 PEU 的工作负载）；GPU 性能趋势包括 Wave inflight 趋势、MMA 利用率趋势、Issue rate 趋势。适用：探查 Thread 同步点、指令何时执行、某时间段统计信息、整体 App 的 Wave 分发情况；Wiki 明示不适合大型 App/模型的细节分析（关注整体 Wave 分发）。工作流：GPU 引擎采集 trace 数据 → .data 原始文件 → 提取/格式化 .pftrace → 上传 Web 页面 → 交互式分析。
- id: ct-model-silicon-workflow
  kind: doc
  section: CycleTrace Model 环境与 Silicon 采样
  scope:
    platforms:
    - c500
  evidence:
  - ct-sampler
  - kernel-opt-step2
  - ct-views
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L205-L247
  note: Model 环境启用 DPG 后运行 Kernel 直接输出原始 trace 文件，环境变量 ENABLE_DPG=1、ENABLE_DPG_DUMP=1、ISU_FASTMODEL=0。GPU Silicon 环境通过 cycle-trace-sampler 显式采集：cycle-trace-sampler <sampler-options> [executable] [program-args]，常用选项 --sample-mode A/B/C/D（默认 A=All 采集所有 Kernel）、--target-peu <bitmask>（4 位 bitmask，默认 0001=PEU0）、--target-ap <n>；解码命令 cycle-trace [input-data.dat] [target-ap] <options>，--pure 截断 Wave end 标记之后的指令标记以保持时序一致。dpg_config.json 放 cycle-trace 根目录，GPU Silicon 建议 pool_size_MB = 4GB / (IOPS × IO_Size × TraceBufferSize)。kernel-optimization 的第二步补充：export ENABLE_DPG=1 ENABLE_DPG_DUMP=1 ISU_FASTMODEL=0 DISABLE_QUEUE_SCHEDULE=ON CYCLE_TRACE_ENABLED=ON；运行 cycle-trace-sampler <应用程序>、cycle-trace ./c-trace_output.dat_dpc_0 0，产生 .pftrace 上传 Web UI。
- id: ct-observation-and-limits
  kind: doc
  section: 观察点、限制与失效边界
  scope:
    platforms:
    - c500
  evidence:
  - ct-sampler
  - kernel-opt-step2
  - ct-views
  - ap-counter
  locator: metax_kernelopt_wiki/wiki/ref/profiling-tools.md#L233-L247
  note: kernel-optimization 关键观察点：Wave In Flight 看 Wave 并行度；AP1 Per Type 看 AP 各类型指令分布；计算瓶颈看 MTE 占满；访存瓶颈看 ldg 上耗时过多。固定限制：Web UI 最大支持 2GB 文件；不支持 Attach elf；Performance counter 暂不支持显示；ISU starve/user data 暂不支持；MMA 指令显示为 4 cycles（非精确 MMA 指令 cycles）。时间线标注 BaseTS（绝对起始时间）、WindowTS（窗口起始时间）；右上角拖拽缩放、指令切片查看详细信息。反例/停止条件：结果不符合预期时先查编译器重排（汇编搜 get_time）；不要把 MMA 显示的 4 cycles 当精确延迟；不要用 CycleTrace Web UI 分析超过 2GB 的大文件或大型 App 的整体细节；需要硬件 duty/Roofline 时转 mcProfiler，不能用 CycleTrace 指令占比替代。
gaps: []
---
## 直接结论

- 阶段计时有两条路：Kernel 内使用 `__builtin_mxc_get_time()` 分块插桩（结果缓存寄存器、结束后打印，注意编译器可能重排）；CycleTrace 用 Wave Mode 看逐 wave 执行、PE Mode 看 PEU 负载。
- 来源文档只给用法和示例，未在 SDK 头文件核实符号/单位，也没有实测输出；MMA 在 Web UI 显示 4 cycles 并非精确延迟，Web UI 文件上限 2GB。
- 需要确认插桩与完整采集流程关系时跳转 [profiling-toolchain](profiling-toolchain.md)；需要硬件 duty/IPC 解释时用 [c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)。

## AP 时钟计数器四步法

来源文档给出在 Kernel 内插桩计时的四步：

1. **分块**：把 Kernel 按逻辑分块，分别统计各块耗时。
2. **细分**：对耗时较多的块继续细分，缩小热点范围。
3. **寄存器缓存**：统计结果放寄存器，不写内存（避免把测量本身变成额外访存/写回开销）。
4. **结束后打印**：在 Kernel 原逻辑结束后才统一 log，避免在热路径中打印或引入分支。

最小用法（源文示例）：

```cpp
uint32_t start = __builtin_mxc_get_time();
// ... 被测代码 ...
uint32_t end = __builtin_mxc_get_time();
uint32_t cycles = end - start;
```

- 计算：`cycles = end - start`；单位按文档是 cycle（时间戳/频率换算需在目标平台确认）。
- **编译器重排陷阱**：文档明确“编译器可能重排指令”。若统计结果不符合预期，应在汇编中搜索 `get_time` 指令确认实际位置，必要时用依赖/屏障手段约束顺序；不要直接把反常差值当结论。
- **证据边界**：`__builtin_mxc_get_time` 只在该 wiki 文档出现；本仓未核对 SDK 头文件声明，也没有实测输出样例；符号可用性、返回值宽度和时钟域需在目标工具链/设备上确认。

适用：需要知道 kernel 内部哪一段/哪个循环/哪个分支最耗时，或验证某个改动是否真的改变了该段耗时。不适用：需要硬件流水线 duty、cache/bank conflict 或指令级 stall 归因（转 [mcProfiler 指标字典](../../../metax/maca/guides/c500-profiler-metrics.md) 与 [CycleTrace 视图](#cycletrace-wave-mode-与-pe-mode)）。

## CycleTrace Wave Mode 与 PE Mode

CycleTrace 分析 Kernel 在 GPU 上执行的性能信息，提供交互式 Web UI，分析粒度为指令级：

| 能力 | 内容 |
|---|---|
| 指令流 | 显示 Kernel 核函数的指令流，支持时间线缩放 |
| Wave Mode | Wave 视角：观察每个 Wave 的指令执行 |
| PE Mode | Processing Element 视角：观察每个 PEU 的工作负载 |
| GPU 性能趋势 | Wave inflight 趋势、MMA 利用率趋势、Issue rate 趋势 |
| 交互 | Open trace file 上传 `.pftrace`；右上角拖拽缩放时间线；右侧点击指令切片看详情；时间线标注 BaseTS（绝对起始时间）与 WindowTS（窗口起始时间）；支持键盘快捷键 |

适用场景：探查 Thread 同步点、指令何时执行、某时间段的统计信息、观察整体 App 的 Wave 分发情况。**文档同时给出限制**：不适合大型 App/模型的细节分析（只关注整体 Wave 分发）。

与其它工具的分工：CycleTrace 看指令级事件与 wave/PE 视图；硬件 duty、Roofline、bank conflict 计数用 mcProfiler；端到端活动先看 mcTracer；静态汇编/occupancy 用 Compiler Explorer。完整工具链见 [profiling-toolchain](profiling-toolchain.md)。

## CycleTrace Model 环境与 Silicon 采样

工作流：

```text
1. 从 GPU 引擎采集 trace 数据 → .data 原始文件
2. 提取格式化 trace 数据 → .pftrace 格式文件
3. 上传 .pftrace 到 Cycle Trace Web 页面
4. 通过交互式 Web UI 分析性能数据
```

- **Model 环境**：启用 DPG 模块后，运行 Kernel 直接输出原始 trace 文件：

```bash
export ENABLE_DPG=1
export ENABLE_DPG_DUMP=1
export ISU_FASTMODEL=0
```

- **GPU Silicon 环境**：需显式调用采样器：

```bash
cycle-trace-sampler <sampler-options> [executable] <program-args>
```

  常用选项：

| 选项 | 含义 |
|---|---|
| `--sample-mode A/B/C/D` | 采样模式；默认 `A`（All），采集所有 Kernel |
| `--target-peu <bitmask>` | 选择被采样的 PEU；4 位 bitmask，默认 `0001`（PEU0） |
| `--target-ap <n>` | 目标 AP 编号 |

- **解码/格式化**：`cycle-trace [input-data.dat] [target-ap] <options>`；`--pure` 截断 Wave end 标记之后的指令标记，保持时序一致。
- **dpg_config.json**：放在 cycle-trace 根目录；GPU Silicon 环境建议 `pool_size_MB = 4GB / (IOPS × IO_Size × TraceBufferSize)`（按目标盘/缓冲参数手算，不要照搬固定值）。
- **kernel-optimization 的第二步补充**（更完整的环境与命令）：

```bash
export ENABLE_DPG=1
export ENABLE_DPG_DUMP=1
export ISU_FASTMODEL=0
export DISABLE_QUEUE_SCHEDULE=ON
export CYCLE_TRACE_ENABLED=ON

cycle-trace-sampler <应用程序>
cycle-trace ./c-trace_output.dat_dpc_0 0
# 产生 .pftrace 文件，上传到 Cycle Trace Web UI
```

> 命令中的路径/文件名按目标环境与版本实际产物核对；源文仅为文档示例，无配套实测产物。

## 观察点、限制与失效边界

**关键观察点**（kernel-optimization）：

- **Wave In Flight**：Wave 并行度（并行 wave 是否足够）。
- **AP1 Per Type**：AP 各类型指令分布（看计算/访存/同步类别是否与预期一致）。
- **计算瓶颈**：MTE 占满（vector/MTE 路径成为主要压力）。
- **访存瓶颈**：`ldg` 上耗时过多（global load 指令占主要时间）。

这些观察点用于把“慢”定位到并行度、指令类型或 MTE/访存路径；最终根因仍需结合 [roofline-and-metric-interpretation](roofline-and-metric-interpretation.md) 的单指标不证明根因原则与同 shape A/B 验证。

**限制（必须写进边界）**：

- Web UI 最大支持 **2GB** 文件；超限需减少采集范围/拆分（例如调整采样 kernel/PEU/AP，具体以工具支持为准）。
- 不支持 Attach elf。
- Performance counter 暂不支持显示。
- ISU starve/user data 暂不支持。
- MMA 指令显示为 **4 cycles**（非精确 MMA 指令 cycles）；不能把该显示值当真实 MMA 延迟。
- 大型 App/模型不适合做细节分析，只适合关注整体 Wave 分发。

**反例与停止条件**：

- **反例：AP 计数结果异常就下结论。** 编译器可能重排 `get_time`；先在汇编确认指令位置，再解释差值。
- **反例：用 MMA 显示的 4 cycles 估延迟。** 文档明确非精确；真实延迟看 mcProfiler 的周期口径或源码行模型（见 [c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)）。
- **反例：把 CycleTrace 指令占比当流水线利用率。** 指令占比只反映事件构成；硬件 duty/conflict/IPC 需 mcProfiler。
- **反例：拿 Model 环境变量去 Silicon 采集。** Model 环境靠 DPG dump；GPU Silicon 必须走 `cycle-trace-sampler` 显式采样。
- **停止条件**：没有匹配到目标 kernel 的有效硬件事件（空/metadata-only）、超出 Web UI 文件限制、或 kernel 名/参数配置不确定时，先停止分析并修正采集（见 [trace-report-troubleshooting](../runbooks/trace-report-troubleshooting.md)）。

## 相关卡

**何时跳转**：当你要把插桩/时间线发现接入标准采集与报告流程时跳到 [profiling-toolchain](profiling-toolchain.md)；当需要用硬件 duty/IPC 解释瓶颈时跳到 [c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)。其余相关主题见下方。

- 工具总览与 trace-report collect-run：[profiling-toolchain](profiling-toolchain.md)
- 指标字段/公式与阈值：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
- 指标解释方法论：[roofline-and-metric-interpretation](roofline-and-metric-interpretation.md)
- 单 kernel 过滤与 kernel-probe：[trace-report-kernel-filter-and-usecase-split](../../../metax/maca/guides/trace-report-kernel-filter-and-usecase-split.md)、[trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)
- 相关瓶颈 runbook：[pipeline-stalls](../runbooks/pipeline-stalls.md)、[wave-tail](../runbooks/wave-tail.md)、[memory-bound](../runbooks/memory-bound.md)、[compute-bound](../runbooks/compute-bound.md)、[launch-bound](../runbooks/launch-bound.md)
