---
type: Guide
title: trace-report source-latency 与 pydpg bulk 入口：ENABLE_SOURCE_LATENCY、lineinfo 与固定 cycle 模型
description: trace-report 严格 source-latency 与 pydpg fast path 入口：ENABLE_SOURCE_LATENCY=true、MACA_SOURCE_FILE/MACA_LINEINFO_BINARY、MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD、--kernel-probe、-lineinfo --kernel-probe 0、固定 cycle 模型（MTE 4/Transcendental 16、LDU 64、MMA 16、wrapped latency 排除）、pydpg bulk 安装条件与 CYCLE_TRACE_USE_PYDPG_BULK/CYCLE_TRACE_PYDPG_BULK_STRICT 注入与慢路径 warning。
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
- key: source-latency-costs
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/source_latency.py#L22-L37
- key: collection-source-latency
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L336-L348
- key: preflight-validation
  role: constraint
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/00-preflight.md#L111-L157
- key: pydpg-guide
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/11-pydpg-bulk.md#L10-L63
- key: pydpg-install
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/install_cycle_trace_pydpg_bulk.sh#L51-L154
- key: pydpg-patch
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/install_cycle_trace_pydpg_bulk.sh#L249-L307
- key: collect-pydpg
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L789-L842
aliases:
- trace-report source-latency 入口
- source-latency 固定 cycle 模型
- MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD
- pydpg bulk 入口
platforms:
- c500
claims:
- id: source-latency-pydpg-entry
  kind: doc
  section: source-latency 与 pydpg fast path 入口
  scope:
    platforms:
    - c500
  evidence:
  - source-latency-costs
  - collection-source-latency
  - preflight-validation
  - pydpg-guide
  - pydpg-install
  - pydpg-patch
  - collect-pydpg
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L336-L348
  note: ENABLE_SOURCE_LATENCY=true 时：mcTracer/mcProfiler 仍跑 OP_EXEC_CMD；CycleTrace 执行 MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD（为空回退 MACA_LINEINFO_BINARY）并追加运行期 --kernel-probe；三工具与常规报告成功后严格运行 source-latency 并刷新报告，缺失/不可解析/未被报告吸收均返回非零；不会自动重编译。lineinfo binary 应带 -lineinfo 与编译期 --kernel-probe 0（与运行期 --kernel-probe 配对），preflight 只检查存在/可执行，不反推编译 flags。固定 cycle cost：有有效 latency(cycles) 用采样值；无 latency 的 MTE Transcendental Function=16、其他 MTE/STE/ARRIVE/SNOP=4、LDU=64、MMA=16；未配置类别列未建模；WRAPPED_LATENCY_MIN=1<<63 的 wrapped latency 排除；默认 objdump 路径 /opt/maca/restricted/Tools/mxgpu_llvm/bin/mxobjdump，llvm-objdump 从同目录派生。pydpg bulk 是可选 fast path：install_cycle_trace_pydpg_bulk.sh 为 ensure 型，检查 code_mapper.py/pydpg.so/pydpg_bulk.cpp/pydpg_bulk.so 非空、code_mapper.py 含 CYCLE_TRACE_USE_PYDPG_BULK 与 pydpg_bulk.apply_mapped_tokens、bundled python 可执行时 import pydpg/pydpg_bulk；否则用 CycleTrace bundled Python3.12 headers + pybind11 编译 pydpg_bulk.so、patch DPGMap.apply 前备份 code_mapper.py.bak_<ts>_before_pydpg_bulk；--print-env
    成功时 stdout 仅两行 export CYCLE_TRACE_USE_PYDPG_BULK=1 与 CYCLE_TRACE_PYDPG_BULK_STRICT=1；标准 collect-run 不自动安装，只在 ENABLE_SOURCE_LATENCY=true 且 resolve 到 CYCLE_TRACE_BIN 对应 install/share/cycle-trace 且完整安装时自动注入两变量，未安装打印 warning 继续慢路径。
gaps: []
---
## 直接结论

- `ENABLE_SOURCE_LATENCY=true` 时 trace-report 走严格 source-latency 路径：CycleTrace 用 `MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD`（为空回退 `MACA_LINEINFO_BINARY`）并追加运行期 `--kernel-probe`；mcTracer/mcProfiler 仍跑 `OP_EXEC_CMD`。
- lineinfo binary 必须由带 `-lineinfo --kernel-probe 0` 的 kernel compile flags 生成；preflight 只检查存在/可执行，不反推编译 flags，也不会自动重编译。
- 固定 cycle 模型用于无有效 latency 的指令；wrapped latency `>= 1<<63` 被排除；未配置类别记 `unmodeled_no_fixed_cycle`，不混入 modeled totals。
- pydpg bulk 是可选 fast path，不是标准 collect-run 必需步骤；标准流程不自动安装，只在完整安装且 `ENABLE_SOURCE_LATENCY=true` 时自动注入 `CYCLE_TRACE_USE_PYDPG_BULK=1` 与 `CYCLE_TRACE_PYDPG_BULK_STRICT=1`，未安装打印 warning 继续慢路径。
- 适用范围与依据：C500（MACA）trace-report source-latency 与 pydpg 入口；依据固定源仓 02/11 文档、source_latency.py 与安装脚本；未在 C500 实机验证，pydpg 不是必需步骤。

## source-latency 与 pydpg fast path 入口

- `ENABLE_SOURCE_LATENCY=true` 严格路径：preflight 要求 `MACA_SOURCE_FILE` 与 `MACA_LINEINFO_BINARY` 非空且目标存在；`MACA_LINEINFO_CYCLE_TRACE_EXEC_CMD` 可含参数，为空回退 `MACA_LINEINFO_BINARY`；CycleTrace 采集追加运行期 `--kernel-probe`；三工具与基础报告成功后执行 `trace_profile_pipeline.py source-latency --binary "$MACA_LINEINFO_BINARY"`，输出 `analysis/source_latency_<tag>.{md,csv,json}`，再严格刷新报告；任一缺失/不可解析/未吸收返回非零（TR-WF-005/006）。不会自动重编译目标程序；lineinfo binary 必须由含 `-lineinfo --kernel-probe 0` 的 kernel compile flags 生成，preflight 不反推编译 flags。
- 固定 cycle 模型（`source_latency.py`）：有效 `latency(cycles)` 优先；`latency(cycles) >= 1<<63` 视为 wrapped 并排除；否则 MTE `Transcendental Function`=16、其他 MTE=4、STE=4、ARRIVE=4、SNOP=4、LDU=64、MMA=16；未配置固定 cost 的类别记 `unmodeled_no_fixed_cycle`，不混入 modeled totals。详见 [trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)。
- pydpg bulk 是可选 fast path，不属于标准 collect-run 必需步骤：`install_cycle_trace_pydpg_bulk.sh` 先查 `--cycle-trace-dir`/`CYCLE_TRACE_DIR`（默认依次找 `/opt/maca/share/cycle-trace` 与 `/opt/maca-*/share/cycle-trace` 中包含 `code_mapper.py` 与 `pydpg.so` 的目录）；已安装条件包括 `pydpg_bulk.so` 非空、`pydpg_bulk.cpp` 存在、`code_mapper.py` 含 `CYCLE_TRACE_USE_PYDPG_BULK` 与 `pydpg_bulk.apply_mapped_tokens`、且 bundled `python/bin/python3.12` 可执行时 `import pydpg; import pydpg_bulk` 成功（不可执行则跳过 import 校验）。未安装时用 bundled Python 3.12 headers 与 pybind11 编译 `pydpg_bulk.so`，`DPGMap.apply` 原地 patch 前备份 `code_mapper.py.bak_<ts>_before_pydpg_bulk`；`--print-env` 成功时 stdout 只输出两行 export，日志走 stderr；失败格式 `[pydpg-bulk] ERROR: ...`，不映射 TR-*。标准 collect-run 不自动安装，只在 `ENABLE_SOURCE_LATENCY=true` 且 `CYCLE_TRACE_BIN` 对应 `install/share/cycle-trace` 检测到完整安装时自动注入 `CYCLE_TRACE_USE_PYDPG_BULK=1` 与 `CYCLE_TRACE_PYDPG_BULK_STRICT=1`（strict=1 失败抛错，否则 warning 回退 Python 路径）。详见 [cycle-trace-pydpg-bulk](../../../metax/maca/guides/cycle-trace-pydpg-bulk.md)。

## 相关卡

- 工具选择入口：[profiling-toolchain](profiling-toolchain.md)
- 配置/SSH/目标环境错误（TR-PF-019/020、TR-TGT-007/008）：[trace-report 配置 / SSH / 目标环境错误](../runbooks/trace-report-config-ssh-target-errors.md)
- 阶段码与报告质量门（TR-WF-005/006/009/010、TR-REP-004/007）：[trace-report 阶段码与报告质量门](../runbooks/trace-report-workflow-report-errors.md)
- source-latency 归因输入/模型/门禁：[trace-report-source-latency-attribution](../../../metax/maca/guides/trace-report-source-latency-attribution.md)
- pydpg bulk 安装与启用：[cycle-trace-pydpg-bulk](../../../metax/maca/guides/cycle-trace-pydpg-bulk.md)
- 指标字典与 source-latency 摘要字段：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
