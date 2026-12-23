# Agent Recipe: 本地 Issue 分诊草稿

默认只读本地、不联网、不发帖/评论/关单、不改知识卡、logs/ 或历史审核事件。相关卡读取与展示会按当前 `discover` 状态动态获取，不假设全库只有 draft 或固定卡数。

```bash
python3 .agents/skills/knowledge-issue-handler/scripts/issue_triage.py \
  --text "搜索命令报错：knowledge_query.py search traceback ..." --json
python3 .agents/skills/knowledge-issue-handler/scripts/issue_triage.py \
  --input issue.json --existing prior-issues.jsonl --out artifacts/issues/draft.json --json
```

1. 自动分类 `knowledge_error` / `knowledge_gap` / `tool_defect` / `duplicate` / `stale` / `governance_suggestion`；无法判定为 `unknown`。
2. 材料不足输出 `status: needs-info` 与 `missing` 列表；不要猜测缺失证据。
3. 分类不同，回复草稿与建议动作不同；有卡时附带只读相关卡、来源缺口与单卡 lint 结果；`local_only` 卡保留受限分发提醒，stable/draft 区分展示。
4. `--existing` 按签名识别重复并返回 `duplicate_of`；输出 `external_actions_performed: false`、`posting_allowed: false`、`auto_close: false`。
5. 反例：把分诊草稿直接发到平台/自动关单；把 needs-info 模糊描述当已证错误；修改卡片、logs/ 或历史审核事件代替回复；把 draft 当 stable。
