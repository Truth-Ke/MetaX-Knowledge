---
name: ops-knowledge-trace-ingest
description: 算子排障 Trace Producer：脱敏、聚类、生成证据包与待复核队列/回执，只允许 draft 候选并拦截自动发布；不复制原始会话。
---

# 算子 Trace Ingest

## 触发例
- 有一次算子开发/排障本地记录（含密钥、失败修复与推测），需要提炼可复用 Runbook 草稿。
- 需要验证脱敏、重复导入去重、聚类、复核回执或发布拦截。

## 调用命令
```bash
python3 .agents/skills/ops-knowledge-trace-ingest/scripts/trace_ingest.py ingest --input session.json --store artifacts/trace-ops --json
python3 .agents/skills/ops-knowledge-trace-ingest/scripts/trace_ingest.py review --store artifacts/trace-ops --item <item_id> --actor <reviewer> --decision draft_ready --json
python3 .agents/skills/ops-knowledge-trace-ingest/scripts/trace_ingest.py guard --store artifacts/trace-ops --item <item_id> --action draft --json
python3 .agents/skills/ops-knowledge-trace-ingest/scripts/trace_ingest.py guard --store artifacts/trace-ops --item <item_id> --action publish --json
```
字段与拒绝规则见 [trace-workflow.md](../trace-knowledge-ingest/references/trace-workflow.md)。

## 步骤与证据顺序
1. 输入固定在调用者本地；`ingest` 只保存脱敏后的 symptom/trigger/exclusions/root_cause/fix/verification/boundaries/speculation 等字段，不复制原始 transcript。
2. 同 input SHA 或 normalized digest 重复导入返回 `duplicate: true`，不重复入队；相似记录聚到同 cluster。
3. 复核队列 `pending_review`；复核只写独占新回执 `draft_ready|needs_changes`，是独立的候选证据审查，不是卡片批准或 stable 发布；来源、平台、实验门禁保留。
4. `guard --action draft` 检查 evidence/receipt digest；`publish`/`promote-stable` 恒被拦截。
5. 只有人工后续按贡献流程创建 draft 候选并提 PR，卡片 stable 由维护者复核后修改 `status`；组合修复不能自动归因到单变量，推测保留标注。

## 停止条件
- 缺 symptom 或 fix/root_cause/speculation、输出落在 knowledge/ 或 logs/reviews/（历史只读）、回执/证据篡改、key 泄漏或要求自动发布时停止。

## 正例任务
- 含令牌与会话原文的失败+修复记录导入后，输出不含密钥/路径、重复导入无新增、review 后只允许 draft、publish 被拒。
- 同类失败多次出现聚成同一 cluster，保留失败反例和 speculation 标记。

## 反例任务
- 把原始会话直接复制进知识仓；忽略推测标记写成已证根因；或用 review 回执自动发布 stable。
