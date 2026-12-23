---
name: maca-knowledge-query
description: 查询 MACA 平台/硬件、执行模型、编译器与跨框架约束。
---

# MACA Knowledge Query

## 触发例
- 问 C500/C550/C600U 规格/限制、wave/shared memory/带宽、mxcc 目标或 MACA 平台判定。
- 需要区分硬件声明、source-reported 与实测观测，或核对 C500 RMSNorm 等平台适用范围。

## 调用命令
```bash
# 默认查询 stable
python3 .metax-knowledge/bin/knowledge_query.py search "C500 RMSNorm" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py search "C500 HBM bandwidth" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py read metax/hardware/guides/c500 --json

# 可选草稿补搜：仅明确需要 draft 时显式 --status draft
python3 .metax-knowledge/bin/knowledge_query.py search --domain metax --status draft --json
```
默认只查 `stable`，不强制 draft；稳定/草稿覆盖以 `discover` 实际计数为准。`--platform c500` 匹配 claim 明确支持 c500 或 `any` 的卡，`unknown` 不命中。

## 首搜偏题时
先按型号过滤，再把口语改为资源名。例如“放得下几块”分查 shared memory 和 occupancy。区分规格、估算和实测。 参见[同范围改写与分解查询](../knowledge-query/references/query-refinement.md)。

## 步骤与证据顺序
1. 明确具体型号（c500/c550/c600u）；未知平台不填猜测值。
2. 先读 hardware 卡与平台指南，核对 evidence/观测、规格口径与限制；跨框架事实看 metax/maca 卡。需要分支/framework/SDK 的声明范围时用 `--scope-json/--scope-file`，约束须在同一 claim 内满足。
3. 区分文档声明、第三方口径、实测和未测；C550/C600U 未被证据覆盖时报告未知。

## 停止条件
- 无目标型号证据、只有 family-inherited/第三方口径、或需要现场实验时停止定量断言。
- stable 零命中时不要静默替换为 draft 结论。

## 正例任务
- 问 C500 HBM 带宽或 C500 RMSNorm 时默认 stable 查询并核对证据口径，标注未复核/推断。

## 反例任务
- 把 C500 指标直接当 C550/C600U 实测；把 C550 FP4/FP8 假设当已支持能力；把 draft 当 stable。
