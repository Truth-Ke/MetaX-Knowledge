# ADR 0002：独立 submit/approve 事件与显式 review CLI

- 状态：接受
- 日期：2026-12-18

## 背景

需要可审计的 stable 发布路径，同时禁止 ingest/migration 自动提升，且 Codex 可在真实完成独立来源复核后作为进程评审者记录事件。

## 决策

1. 保留 `logs/reviews/<event_id>.yaml` 追加式事件与 digest（覆盖 ID、正文、除 status/verified 外字段及引用快照/观测摘要）。
2. stable 需要同一 digest 的独立 submit 与 approve：approve 前需有匹配 submit、无后续 reject、approve actor 与 submit actor 不同；禁止自审；digest mismatch 直接失败且不写文件。
3. 新增 `scripts/knowledge_review.py`，提供 `submit`、`approve`、`reject`、`retire`、`history`，要求 `--actor` 与 `--reason`，只接受显式指定的 Concept ID。
4. `approve` 在通过 stable 资格门禁后切换 draft→stable 并同步导航索引；`reject` 保持 draft 并保留历史，后续需重新 submit；`retire` 切到 deprecated、可设 `replaced_by` 并记录匹配最终 digest 的 retire 事件。
5. ingest/apply、扫描、Trace/Issue 工具不调用 review CLI，不自动 promote stable。

## 后果

- 审核事件成为唯一发布路径；历史事件不修改/不删除，退役后或旧 stable 修订被新有效 submit+approve 取代后，旧 digest 事件作为历史保留。
- 实现不自动创建真实审核事件；测试夹具仅写临时目录。
