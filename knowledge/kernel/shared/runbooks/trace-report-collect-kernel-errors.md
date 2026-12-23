---
type: Runbook
title: trace-report 采集链路错误：TR-COL-005..013 与 TR-COL-014/015/016/017 plugin / kernel filter 校验
description: trace-report TR-COL 采集错误详解：TR-COL-005..013（mcTracer JSON、CycleTrace DPC、DPG SIGSEGV、mcProfiler JSON/per-kernel occurrence、manifest、COLLECT_TIMEOUT_SECONDS、small-workgroup recovery）与 TR-COL-014/015（kernel-probe plugin 加载失败、mxobjdump --list-elf 127）、TR-COL-016（CYCLE_TRACE_KERNEL_NAME 与 mcTracer args.name 不匹配，候选最多 8 个）、TR-COL-017（invalid mcTracer JSON）。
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
- key: errors-col
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L806-L993
- key: collect-stage-mctracer-cycle
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L1282-L1438
- key: collect-stage-mcprofiler
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L1430-L1544
- key: collect-final
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L1601-L1680
- key: collect-fail-cleanup
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L1149-L1192
- key: artifacts-core
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/artifacts.py#L59-L81
- key: errors-col14-17
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L932-L993
- key: collect-validate-kernel
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L705-L787
- key: collect-tools-json
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L267-L374
- key: options-cycle
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/12-cycle-trace-options.md#L10-L98
aliases:
- TR-COL-014
- TR-COL-015
- TR-COL-016
- TR-COL-017
- CYCLE_TRACE_KERNEL_NAME
- mcTracer args.name
- Load libpython failed
- mxobjdump --list-elf
- trace-report TR-COL
platforms:
- c500
symptoms:
- collect-run 在采集阶段报 TR-COL-005..013，或出现 mcTracer JSON / CycleTrace DPC JSON / mcProfiler JSON / manifest 相关问题
- 日志出现 Load libpython failed、cannot load python plugin 或 mxobjdump --list-elf exit 127，但 cycle-trace-ng 可能仍返回 0
- CYCLE_TRACE_KERNEL_NAME 报不匹配、候选被截断到 8 个、hardware events 为 0，或 mcTracer JSON 校验失败
steps:
- 先按错误码区分 COL-005..013（采集/归档/超时）与 COL-014/015/016/017（plugin 环境或 kernel name/JSON 校验）。
- TR-COL-014/015：查看 <run-dir>/logs/cycle-trace-ng.log；仅由目标管理员确认授权后修复 share/cycle-trace 或 plugin 期望的 mxgpu_llvm bin 软链；不要改 MACA_OBJDUMP_BIN 企图修 plugin。
- TR-COL-016/017：从 tracer_out.json traceEvents[].args.name 复制精确 mangled name，核对 repeat；mcTracer JSON 无效时重跑 OP_EXEC_CMD 并重采，不拼旧 JSON。
- 其余 COL 码按本卡对应错误码段落核对 OP_EXEC_CMD/设备/kernel filter/DPC/PEU/mcProfiler 端口与超时；修复后重跑同 run collect-run，保留已完成阶段产物。
exit_criteria:
- 已定位具体 TR-COL 码、日志证据与修复项；修复后 CycleTrace 产出有效硬件事件、manifest 无 missing_required/invalid_required 或明确记录按 REQUIRE_MCPROFILER/SKIP 的允许边界。
- 未用旧 run/跨 scope/未校验 JSON 继续；TR-COL-014/015 修复经管理员确认；软链/patch 风险已说明。
rollback: 撤回本次未经确认的非保护采集参数（kernel name/repeat/target-peu/dpg-page-num/target-ap/DPC/PROFILER_PORT/超时）到上一可用 active config；若改过目标安装目录软链或 tools.json，按管理员备份恢复；失败阶段残留不当作交付。
claims:
- id: tr-col-core
  kind: doc
  section: TR-COL 采集链路：005/006/007/008/009/010/011/012/013
  scope:
    platforms:
    - c500
  evidence:
  - errors-col
  - collect-stage-mctracer-cycle
  - collect-stage-mcprofiler
  - collect-final
  - collect-fail-cleanup
  - artifacts-core
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L806-L931
  note: 'TR-COL-005 mcTracer 没生成新 JSON 或 JSON 为空（Step 1/4 mcTracer output not found / missing/invalid required output: mcTracer JSON）；查 OP_EXEC_CMD 是否触发 kernel、路径可执行、目录可写，手工采集避免选到旧 tracer_out_*。TR-COL-006 CycleTrace primary DPC JSON 缺失/为空/无硬件事件/JSON 无效（CycleTrace output not found / no traceEvents / no hardware instruction events / JSON is invalid）；不得拼接旧/跨 run 产物；按最小复现检查 OP_EXEC_CMD、MACA_VISIBLE_DEVICES、kernel filter name/repeat、target-peu/dpg-page-num/target-ap/dpc-id；small-workgroup recovery：有效 mcTracer 推 workgroup_count<104 且目标 kernel 唯一时，以 next_power_of_two(ceil(104/workgroup_count)) 重建 trace-only 命令，--iters 按 2 倍增长，共享 absolute deadline 且只计一次恢复尝试，不扫描 AP/不改 shape/case/设备/validation；报告标多 launch 聚合 scope。TR-COL-007 cycle-trace-ng command not found；确认 CYCLE_TRACE_BIN 可执行。TR-COL-008 --format json 不输出文件；确认 ENABLE_DPG=1、ENABLE_DPG_DUMP=1、ISU_FASTMODEL=0（标准脚本已设）。TR-COL-009 DPG 后崩溃：日志出现 *** SIGSEGV DETECT! *** 或先出现 Dispatch ttrace dump start packet / dpc0 copy tokens has done 后崩溃；排查直接跑 OP_EXEC_CMD、device
    可见、试 target-peu 1/3/7/15、必要时增大 dpg-page-num；不要用 mcTracer 部分产物继续。TR-COL-010 mcProfiler 命令失败或输出目录缺失；REQUIRE_MCPROFILER=true 才阻断；查 MC_PROFILER_BIN、目录可写、PROFILER_PORT 端口占用、COLLECT_TIMEOUT_SECONDS 以及大 kernel 采集过久。TR-COL-011 strict 模式 mcProfiler 必需 JSON 缺失/为空/不可解析或 per-kernel 归一化失败；kernel filter 时脚本用 --kernelnames/--per-kernel 且只接受 <idx><kernel>_dumped_result.json / <idx><kernel>.txt.json 目标前缀文件，通用 report_* 不回退；单完整 occurrence 归一到标准文件名；多完整 occurrence 不是失败，主报告 scope=per-kernel-multiple-occurrences 供 split-usecases；仅 occurrence 缺文件/数量不完整/manifest 不一致按错；REQUIRE_MCPROFILER=false 只 warning + N/A。TR-COL-012 归档或最终报告产物缺失，或已有产物 scope 与当前 active config 不匹配；查 manifest missing_required/invalid_required；pipeline 失败清本次报告/analysis 半成品但保留成功且 scope 可信的工具产物；设置 CYCLE_TRACE_KERNEL_NAME 时旧命令级 CycleTrace/mcProfiler/analysis/report 不可复用，只有 tracer_out.json 可跨 scope 复用。TR-COL-013 必需采集超时：三工具共享 COLLECT_TIMEOUT_SECONDS 预算耗尽；mcTracer/cycle-trace-ng 超时必失败，REQUIRE_MCPROFILER=true 时 mcProfiler 超时也失败；脚本终止本次超时工具进程组、清当前失败阶段
    run_dir 半成品与 workdir 临时产物、保留已成功阶段 run_dir 产物；同 run 重试跳过已成功阶段并重新获得一份预算；ENABLE_SOURCE_LATENCY=true 且出现 pydpg warning 按 11-pydpg-bulk 判断。'
- id: tr-col-014-015-016-017
  kind: doc
  section: 重点：TR-COL-014/015/016/017
  scope:
    platforms:
    - c500
  evidence:
  - errors-col14-17
  - collect-validate-kernel
  - collect-tools-json
  - options-cycle
  - artifacts-core
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L932-L993
  note: TR-COL-014 kernel-probe Python plugin 加载失败：日志特征 Load libpython failed / cannot acquire createPyPlugin handle / cannot load python plugin, skip kernel probe；ENABLE_SOURCE_LATENCY=true 时即使 cycle-trace-ng 退出 0 也硬失败，因为 collect 脚本在 cycle-trace-ng 非超时退出后扫描日志 check_kernel_probe_plugin_failure。根因通常是 /opt/maca/share/cycle-trace 与当前 CYCLE_TRACE_BIN 对应安装目录的 share/cycle-trace 不匹配；源文档给出的修复思路是建立软链（含义：让 /opt/maca/share/cycle-trace 指向匹配安装目录；风险：会创建/覆盖目标安装目录中的软链并影响目标环境，需由目标管理员确认版本匹配与授权后执行，不应直接照抄示例命令）。TR-COL-015 plugin 已加载但内部 mxobjdump --list-elf 失败：日志特征 `Command '<plugin-expected-mxobjdump> --list-elf <binary>' returned non-zero exit status 127`；ENABLE_SOURCE_LATENCY=true 时硬失败；该错误属于 CYCLE_TRACE_BIN 启动的 cycle-trace-ng --kernel-probe plugin 环境，不是 trace-report 后续 source-latency 阶段；MACA_OBJDUMP_BIN 只控制后处理的 mxobjdump --extract-elf，改它不能修复 plugin 查找路径；源文档给出的修复思路是在 plugin 期望的 mxgpu_llvm bin 目录为 mxobjdump/llvm-objdump 建立指向实际工具目录的软链（含义：补齐 plugin 内部查找路径；风险：会修改目标工具目录软链，需管理员确认授权与路径后再处理，不直接照抄）。TR-COL-016 CYCLE_TRACE_KERNEL_NAME
    与 mcTracer args.name 不匹配：错误文本 CYCLE_TRACE_KERNEL_NAME does not match any mcTracer args.name / current value matches mcTracer display name/top-level name only / candidate mcTracer args.name values / CycleTrace JSON has no hardware instruction events under CYCLE_TRACE_KERNEL_NAME=...；实现 verify_cycle_kernel_name_against_mctracer 从 tracer_out.json（或 artifacts/tracer_out.json）收集 ph=X 且 args 含 grid/block/mem 的唯一 (args.name, 顶层 name)，请求值必须精确等于 args.name；候选最多列前 8 个 + display name 注释，超过 8 个提示去 traceEvents[].args.name 复制完整值；若 name 正确仍无硬件事件，检查 CYCLE_TRACE_KERNEL_REPEAT 是否选了不存在 repetition；pipeline 解析同类过滤错误为 TR-ANA-004。TR-COL-017 mcTracer JSON 可读性/结构校验失败：invalid mcTracer JSON / mcTracer JSON has no traceEvents / has no kernel launch entries with args.grid/args.block/args.mem；validate_mctracer_file 要求 JSON 可解析且至少一个 ph=X 且 args 含 grid/block/mem 的 kernel launch，否则报错（附带 traceEvents/metadataEvents 计数与“命令可能未运行到 kernel”提示）；不要用无效 mcTracer 继续，不要手工拼旧 tracer_out.json；确认 OP_EXEC_CMD 能直接执行并触发目标 kernel 后重跑同 run
    collect-run。另：tools.json 备份/恢复由 configure/restore_cycle_trace_tools_json 与 EXIT/INT/TERM/HUP trap 处理，SIGKILL/崩溃需人工恢复；失败报 TR-COL-004。
gaps: []
---
## 直接结论

- `TR-COL-005..013` 覆盖三工具采集与归档链路：mcTracer JSON、CycleTrace 主 DPC JSON、CycleTrace/DPG 崩溃、mcProfiler 命令/JSON/per-kernel occurrence、manifest 缺失或 scope 不匹配、超时预算。
- `TR-COL-014/015` 是 `cycle-trace-ng --kernel-probe` plugin 环境问题（即使退出 0 也硬失败）；`TR-COL-016/017` 是 `CYCLE_TRACE_KERNEL_NAME` 与 mcTracer JSON 校验；两类不要混淆，`MACA_OBJDUMP_BIN` 不能修 plugin 查找。
- 修复示例里的软链会创建/覆盖目标安装目录项；需目标管理员确认安装目录、版本与授权后执行，不直接照抄。
- 不得用旧 run、跨 scope 或未校验部分产物继续；`CYCLE_TRACE_KERNEL_NAME` 修改后只有 `tracer_out.json` 可跨 scope 复用，其余 CycleTrace/mcProfiler/analysis/report 必须重采。
- 适用范围与依据：C500（MACA）trace-report 三工具采集链路；依据固定源仓 09 错误文档、collect_trace_profile.sh、CycleTrace 解析/校验实现；无 C500 实测产物，软链修复需目标管理员确认。

## TR-COL 采集链路：005/006/007/008/009/010/011/012/013

- **TR-COL-005**：mcTracer 没生成新 JSON 或 JSON 为空（`[Step 1/4] mcTracer output not found: tracer_out_*/tracer_out-*.json`、`missing/invalid required output: mcTracer JSON`）。确认 OP_EXEC_CMD 触发目标 kernel、mcTracer 路径可执行、目标目录可写；手工采集避免选到旧 `tracer_out_*`。
- **TR-COL-006**：CycleTrace primary DPC JSON 缺失、为空、无硬件事件或 JSON 无效（`[Step 2/4] CycleTrace output not found: c-trace_output_dpc_<N>.json`、`missing/invalid required output: CycleTrace JSON`、`CycleTrace JSON has no traceEvents`、`no hardware instruction events`、`is invalid`）。
  - 不要手工拼接旧数据、跨 run 产物或未校验部分产物；允许底层脚本复用同 run 已验证阶段产物。
  - 按原流程最小复现并分类：验证 OP_EXEC_CMD、MACA_VISIBLE_DEVICES、kernel filter name/repeat、`--target-peu`、`--dpg-page-num`、`--target-ap`、`--dpc-id`。
  - **Small-workgroup recovery campaign（文档约定）**：先从有效 mcTracer 的 `args.grid`/`args.block`/`args.name` 推导并交叉验证 workgroup_count（源码 launch 信息可作附加交叉证据，不是前置条件）；mcoplib AP count 固定按整卡 **104**（不得用 TARGET_AP 或 DPC 范围代替）；若 `workgroup_count = grid.x×grid.y×grid.z < 104` 且目标 kernel 唯一，优先以 `next_power_of_two(ceil(104/workgroup_count))` 重建首个 trace-only 命令；仍无事件时总 `--iters` 按 2 倍增长，任一候选得到有效硬件事件 JSON 即停止；**不得扫描 AP、改变 workload shape/case/设备或 validation 命令**；所有候选共享一个由 COLLECT_TIMEOUT_SECONDS 导出的 absolute deadline，不每次重置；起点放不进预算记录 budget insufficient；整个 campaign 只计一次恢复尝试；若 workgroup_count>=104、无可用 grid、目标 kernel 不唯一或 deadline 耗尽，继续按 kernel filter/DPC/PEU/sample mode/工具配置排查。报告要标明重复命令的多 launch scope：instruction count 与 span 是聚合采样证据，不是单次 launch latency。
- **TR-COL-007**：`cycle-trace-ng: command not found`；确认 CYCLE_TRACE_BIN 指向目标环境可执行文件。
- **TR-COL-008**：`--format json` 不输出任何文件（`cycle-trace-ng --format json did not produce a primary CycleTrace JSON file`）；确认 `ENABLE_DPG=1 ENABLE_DPG_DUMP=1 ISU_FASTMODEL=0`（标准脚本已设），仍失败按 TR-COL-006 最小复现。
- **TR-COL-009**：`cycle-trace-ng` 在 DPG 后崩溃；日志特征 `*** SIGSEGV DETECT! ***`，或先出现 `Dispatch ttrace dump start packet` / `dpc0 copy tokens has done` 后崩溃；报错 `cycle-trace-ng failed after DPG trace activity; inspect SIGSEGV or DPG dump logs`。排查：直接运行 OP_EXEC_CMD、确认 device 可见、试 `--target-peu` 的 `1/3/7/15`、必要时增大 `--dpg-page-num`；不要用 mcTracer 部分产物继续分析；重跑同 run collect-run 复用已成功阶段。
- **TR-COL-010**：mcProfiler 命令失败或输出目录缺失；`REQUIRE_MCPROFILER=true` 阻断，否则 warning + N/A。确认 MC_PROFILER_BIN 可执行、目录可写；日志 `Address already in use`/`127.0.0.1:50123`/Flask 绑定失败改 PROFILER_PORT；大 kernel 采集久可增大 COLLECT_TIMEOUT_SECONDS。
- **TR-COL-011**：strict 模式 mcProfiler 必需 JSON 缺失/为空/不可解析或 per-kernel 归一化失败。`CYCLE_TRACE_KERNEL_NAME` 设置时脚本用 `--kernelnames <name> --per-kernel`，只接受 `<idx><kernel>_dumped_result.json` / `<idx><kernel>.txt.json` 目标前缀文件，通用 `report_*` 不回退；单完整 occurrence 归一为标准 `mcprofiler_report_*`；多完整 occurrence 不是失败，主报告进入 `mcprofiler_scope=per-kernel-multiple-occurrences`（标准 JSON 不生成，occurrence 保留在 `artifacts/mcprofiler_per_kernel/` 供 split-usecases）；只有 occurrence 缺文件/数量不完整/manifest 不一致按本错误；REQUIRE_MCPROFILER=false 时同类问题只 warning + N/A。
- **TR-COL-012**：归档或最终报告产物缺失，或已有产物 scope 与当前 active config 不匹配。查 `artifacts/collection_manifest.json` 的 `missing_required`/`invalid_required` 与最后失败步骤；pipeline 失败清本次生成的报告/analysis 半成品但保留已成功且 scope 可信的工具产物；若设置 CYCLE_TRACE_KERNEL_NAME，旧无 kernel/命令级 CycleTrace、mcProfiler、analysis、report 不能复用，**只有 mcTracer `tracer_out.json` 可跨 scope 复用**；重跑同 run collect-run。
- **TR-COL-013**：必需采集阶段超时（`trace tool collection timed out... current limit COLLECT_TIMEOUT_SECONDS=<N>s`）。三工具共享预算；mcTracer/cycle-trace-ng 超时一定失败，REQUIRE_MCPROFILER=true 时 mcProfiler 超时也失败；脚本终止本次超时工具进程组、清当前失败阶段 run_dir 半成品与 workdir 临时产物、保留已完成阶段 run_dir 标准化产物；下次同 run 重试跳过已成功阶段并重新获得一份预算；按需增大 COLLECT_TIMEOUT_SECONDS、缩短 OP_EXEC_CMD 或减少采集范围；若 ENABLE_SOURCE_LATENCY=true 且日志有 `pydpg bulk fast path is not enabled` warning，按 pydpg bulk 卡判断是否显式安装 helper（collect-run 不自动安装）。

## 重点：TR-COL-014/015/016/017

### TR-COL-014（kernel-probe Python plugin 加载失败）

- 匹配信息：`Load libpython failed`、`cannot acquire createPyPlugin handle`、`cannot load python plugin, skip kernel probe`。
- **关键**：`ENABLE_SOURCE_LATENCY=true` 时这是硬错误，**即使 `cycle-trace-ng` 返回 0 也必须停止**——`collect_trace_profile.sh` 在 cycle-trace-ng 非超时退出后调用 `check_kernel_probe_plugin_failure` 扫描 `<run-dir>/logs/cycle-trace-ng.log` 并按 TR-COL-014 返回失败；工具自身可能跳过 kernel probe 继续执行。
- 背景：某些 MACA 安装中 `cycle-trace-ng` 按 `MACA_PATH` 或默认 `/opt/maca` 查找 bundled `cycle-trace/python` 与 plugin 资源；若 `CYCLE_TRACE_BIN` 来自另一安装目录而 `/opt/maca/share/cycle-trace` 不存在/指向不匹配版本，就会出现该日志。
- **含义与风险**：确认 `CYCLE_TRACE_BIN` 对应安装目录存在 `share/cycle-trace`，源文档思路是让 `/opt/maca/share/cycle-trace` 指向匹配目录。该操作会创建/覆盖目标安装目录中的软链，可能影响同机其他工具使用者；需先由目标管理员核对安装目录、版本与授权再处理。下面仅保留源文档示例以说明链接关系，不推荐直接照抄执行：

```bash
docker exec <container> bash -lc 'ln -sfn <cycle-trace-install>/share/cycle-trace /opt/maca/share/cycle-trace'
```

  源文档中的容器名与安装路径只是示例，按目标实际核对；背景见 03-common-issues，source-latency 后处理见 10-source-latency。

### TR-COL-015（plugin 内部 mxobjdump --list-elf 127）

- 匹配信息：`Command '<plugin-expected-mxobjdump> --list-elf <binary>' returned non-zero exit status 127`。
- **关键区分**：该错误来自 `CYCLE_TRACE_BIN` 启动的 `cycle-trace-ng --kernel-probe` Python plugin 自身环境，**不是** trace-report 后续 `source-latency` 后处理阶段；`MACA_OBJDUMP_BIN` 只控制后处理的 `mxobjdump --extract-elf`，**修改 MACA_OBJDUMP_BIN 不能修复 plugin 内部查找路径**。plugin 已成功加载（区别于 TR-COL-014）。
- **含义与风险**：源文档思路是在 plugin 期望的 mxgpu_llvm bin 目录为 `mxobjdump` 与 `llvm-objdump` 建立指向目标环境实际工具目录的软链；该操作会创建/覆盖目标工具目录项，需管理员确认目标目录、版本与授权后处理。下面仅保留源文档示例说明工具路径关系，不应直接照抄执行：

```bash
docker exec <container> bash -lc 'mkdir -p <plugin-expected-mxgpu-llvm-bin-dir> && \
  ln -sfn <actual-mxgpu-llvm-bin-dir>/mxobjdump <plugin-expected-mxgpu-llvm-bin-dir>/mxobjdump && \
  ln -sfn <actual-mxgpu-llvm-bin-dir>/llvm-objdump <plugin-expected-mxgpu-llvm-bin-dir>/llvm-objdump'
```

  例如 plugin 期望 `/opt/maca/mxgpu_llvm/bin`、实际工具在 `/opt/maca/restricted/Tools/mxgpu_llvm/bin` 时按该实际路径替换。

### TR-COL-016（CYCLE_TRACE_KERNEL_NAME 与 mcTracer args.name 不匹配）

- 匹配信息：`CYCLE_TRACE_KERNEL_NAME does not match any mcTracer args.name`、`current value matches mcTracer display name/top-level name only; use args.name for cycleTrace.kernels[].kernelName`、`candidate mcTracer args.name values:`、`CycleTrace JSON has no hardware instruction events under CYCLE_TRACE_KERNEL_NAME=...`。
- 实现：`verify_cycle_kernel_name_against_mctracer` 读 `$run_dir/tracer_out.json`（缺失则 `artifacts/tracer_out.json`），调用 `cycle_kernel_candidates_from_tracer`：只收 `ph=="X"`、args 为 dict、args 至少含 `grid/block/mem` 的事件，按 `(args.name, 顶层 name)` 去重；请求值必须精确等于某候选的 `mangled_name`（`args.name`）。不匹配时：先提示是否只匹配了 display/top-level name，再逐行打印最多 **8 个**候选（格式 `- <args.name>  # display name: <display>`）；候选超过 8 个会提示去 `tracer_out.json traceEvents[].args.name` 复制完整精确值；无任何候选 kernel launch 也报同码。
- 处理：填写 mangled/internal kernel name，不填顶层 demangled/display name；若名称正确仍无硬件事件，检查 `CYCLE_TRACE_KERNEL_REPEAT` 是否选了不存在的 repetition。pipeline 解析阶段同类过滤错误对应 TR-ANA-004。

### TR-COL-017（mcTracer JSON 无效）

- 匹配信息：`invalid mcTracer JSON`、`mcTracer JSON has no traceEvents`、`mcTracer JSON has no kernel launch entries with args.grid/args.block/args.mem`。
- 实现：`validate_mctracer_file` 尝试 JSON 解析（失败打印 invalid <label>）；要求至少一个 `ph=="X"` 且 args 含 grid/block/mem 的 kernel launch；否则打印 `traceEvents=<n>, metadataEvents=<m>` 并提示“被 profile 命令可能在 mcTracer 看到 kernel 前退出，或目标未启动预期 custom op”，以 `[TR-COL-017]` 报错（error 或 warning 取决于调用点）。
- 处理：不用该 mcTracer 结果继续诊断，不手工拼接旧 `tracer_out.json`；确认 OP_EXEC_CMD 在目标 workdir 可直接执行并能触发目标 kernel；检查 mcTracer 原始输出目录与 `<run-dir>/tracer_out.json` 是否来自本次 run；修复后重跑同 run collect-run。

> tools.json：`configure_cycle_trace_tools_json` 备份后只替换 `cycleTrace.kernels`，`restore_cycle_trace_tools_json` 由 EXIT/INT/TERM/HUP trap 调用；相关备份/更新/校验失败报 **TR-COL-004**。SIGKILL/宿主机崩溃不会恢复，需人工检查。

## 相关卡

- 排错入口与错误族路由：[trace-report 排错入口](trace-report-troubleshooting.md)
- 配置/SSH/目标环境错误：[trace-report 配置 / SSH / 目标环境错误](trace-report-config-ssh-target-errors.md)
- 阶段码与报告质量门：[trace-report 阶段码与报告质量门](trace-report-workflow-report-errors.md)
- CycleTrace 有效性、kernel filter 与 tools.json：[trace-report CycleTrace 有效性与 kernel filter](../guides/trace-report-cycletrace-validity-kernel-filter.md)
- 单 kernel 过滤与 usecase 拆分：[trace-report-kernel-filter-and-usecase-split](../../../metax/maca/guides/trace-report-kernel-filter-and-usecase-split.md)
- source-latency 归因（TR-COL-014/015 后处理区分）：[trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)
- pydpg bulk 错误与安装：[cycle-trace-pydpg-bulk](../../../metax/maca/guides/cycle-trace-pydpg-bulk.md)
