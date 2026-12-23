---
name: trace-knowledge-ingest
description: 仓内 Trace 路由：按算子或模型选择专用 Trace Producer；共用脱敏、聚类、复核队列/回执和发布拦截规则。
---

# Trace Knowledge Ingest（仓内路由）

Trace 与 Issue 技能保持仓内使用，不随项目安装器安装；不复制原始 trace，不自动发布或批准。Trace 候选的独立复核队列/回执、来源/平台/实验门禁保持不变，独立于卡片 `status`。

## 触发例
- 不确定一条排障记录该走算子 Trace 还是模型 Trace。
- 需要查看共同的脱敏、证据包、复核回执和拦截规则。

## 调用命令
```bash
# 通用入口必须显式 --kind ops|model
python3 .agents/skills/trace-knowledge-ingest/scripts/trace_ingest.py --kind ops ingest --input record.json --store artifacts/trace --json
# 专用入口
python3 .agents/skills/ops-knowledge-trace-ingest/scripts/trace_ingest.py ingest --input ops.json --store artifacts/trace-ops --json
python3 .agents/skills/model-knowledge-trace-ingest/scripts/trace_ingest.py ingest --input model.json --store artifacts/trace-model --json
```

## 步骤与证据顺序
1. 含模型 revision/量化/并行/KV/负载/基线 -> model；算子/API/kernel/layout/fallback -> ops。
2. 使用专用 Skill 或 `--kind` 调通用入口；输出 evidence pack 与 pending review queue。
3. 独立人工复核写入新 receipt；draft guard 验证 digest；publish/stable 恒拦截；卡片 stable 由维护者在 PR 复核后修改 `status`，不由 receipt 产生。
4. 规则与字段见 [trace-workflow.md](references/trace-workflow.md)。

## 停止条件
- 记录缺 symptom 或 fix/root_cause/speculation、要求复制原始会话、输出到 knowledge/ 或 logs/reviews/（历史只读）、或要求自动发布时停止。

## 正例任务
- 同一份带密钥和推测的记录分别按 ops/model 规则脱敏，重复导入去重，publish 被拒。

## 反例任务
- 不区分模型/算子字段；把通用 Trace 当发布通道；跳过 review 生成 draft。
