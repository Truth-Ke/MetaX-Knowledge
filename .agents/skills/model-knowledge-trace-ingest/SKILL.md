---
name: model-knowledge-trace-ingest
description: 模型级优化 Trace Producer：脱敏、聚类、证据包、复核队列/回执与发布拦截，保留环境、并行、量化、KV、负载、基线和边界。
---

# 模型级 Trace Ingest

## 触发例
- 有一次模型级优化/部署排障记录，包含环境、量化、并行拓扑、负载、失败修复或推测。
- 需要把模型经验整理成 draft Optimization/Runbook 候选并保留可复核证据。

## 调用命令
```bash
python3 .agents/skills/model-knowledge-trace-ingest/scripts/trace_ingest.py ingest --input model-session.json --store artifacts/trace-model --json
python3 .agents/skills/model-knowledge-trace-ingest/scripts/trace_ingest.py review --store artifacts/trace-model --item <item_id> --actor <reviewer> --decision draft_ready --json
python3 .agents/skills/model-knowledge-trace-ingest/scripts/trace_ingest.py guard --store artifacts/trace-model --item <item_id> --action draft --json
```
字段与拒绝规则见 [trace-workflow.md](../trace-knowledge-ingest/references/trace-workflow.md)。

## 步骤与证据顺序
1. 记录模型/版本、revision、框架、芯片、量化、TP/DP/EP/PP、KV、并发/负载、基线、观测与边界；缺失列 gaps。
2. `ingest` 脱敏并丢弃原始会话/令牌/路径；相同记录重复导入去重，同模型/症状聚类。
3. 区分实测、源码/声明与推测；性能结论必须绑定同环境基线、shape/并发/预热/重复次数与观测哈希。
4. 复核队列/回执是独立的候选证据审查，只表示 evidence 可做 draft 候选；`publish`/`promote-stable` 恒被拦截，来源、平台与实验门禁保留；卡片 stable 由维护者在 PR 复核后修改 `status`。
5. 不得跨模型/硬件外推 speedup；模型级优化输出 draft 候选，不自动写卡。

## 停止条件
- 缺模型身份/部署条件/原始观测、把猜测当根因、泄漏密钥/路径、回执或证据被篡改、或要求自动发布时停止。

## 正例任务
- DeepSeek-like 量化/并行记录：保留环境、基线、观测与边界；推测标注；重复导入无重复项；publish 拒绝。
- 失败后修复记录串成同一排障簇，保留失败路线与验证条件。

## 反例任务
- 把其它模型/硬件的 speedup 写成当前模型推荐；无观测却填 performance verified；复制原始会话入仓。
