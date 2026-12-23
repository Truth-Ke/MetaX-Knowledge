# Agent Recipe: 排障与 Runbook

1. 保留原始错误片段（脱敏密钥、令牌与本地路径后）并抽取症状、触发条件、最近变更、环境；不要整段复制原始会话入库。
2. 查询 Runbook/Operator 知识（默认 stable），需要时再用显式 `--status draft` 补搜；先把命中卡全文读完，核对 `symptoms`、步骤、退出条件、适用平台/版本与回退：
   ```bash
   python3 .metax-knowledge/bin/knowledge_query.py search "<error symptom>" --platform c500 --json
   python3 .metax-knowledge/bin/knowledge_query.py search --profile runbooks --json
   python3 .metax-knowledge/bin/knowledge_query.py read <card-id> --json

   # 仅在需要尚未复核的草稿线索时显式 opt-in，并标明 draft/未复核
   python3 .metax-knowledge/bin/knowledge_query.py search --profile runbooks --status draft --json
   ```
   检查 `local_only`：查看来源许可/访问标记；不要假设全库只有 draft 或把草稿当 stable。
3. 需要把新失败经验整理为知识时，用仓内 Trace Producer（不随安装器安装，输出仅本地草稿/待复核，不自动审核或发布）：
   ```bash
   python3 .agents/skills/ops-knowledge-trace-ingest/scripts/trace_ingest.py ingest --input record.json --store artifacts/trace-ops --json
   python3 .agents/skills/ops-knowledge-trace-ingest/scripts/trace_ingest.py review --store artifacts/trace-ops --item <item> --actor <name> --decision draft_ready --json
   python3 .agents/skills/ops-knowledge-trace-ingest/scripts/trace_ingest.py guard --store artifacts/trace-ops --item <item> --action draft --json
   ```
   模型级排障改用 `model-knowledge-trace-ingest`；`publish`/`promote-stable` 恒被拦截，原始 Trace、令牌与本地路径不得入库。
4. 输出：现象、环境、已排除项、根因证据（推测单列）、处理办法、验证结果、适用边界与回退。多个变量一起改完恢复只记录组合恢复。
5. 停止条件：无根因证据、缺退出条件/回退、scope 与当前环境不匹配，或要求自动 stable/发帖/关单时停止；新经验走贡献与 PR 复核流程。
