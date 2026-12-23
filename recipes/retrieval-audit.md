# Agent Recipe: 可选检索审计（receipt → state → outcome）

在知识仓根或已安装项目根运行；Claude 项目把 `.agents/skills` 换成 `.claude/skills`。

审计仅用于复杂任务或需要可复查轨迹时，普通问答不需要。所有写入目标必须是不存在的新路径，已有文件、符号链接或并发写入会失败；不写回卡片 `verified`，不替代独立审核。

```bash
mkdir -p /tmp/audit

# 1) 记录脱敏查询条件与候选（默认 stable；index_fingerprint 自动取当前索引）
python3 .agents/skills/knowledge-query/scripts/retrieval_state.py receipt \
  --out /tmp/audit/receipt.json \
  --query "SGLang SamplingParams" --filter platform=c500 \
  --candidate inference/sglang/concepts/sampling-params/params-normalization --json

# 2) 记录已读卡哈希与必读证据组（group=card1,card2）
python3 .agents/skills/knowledge-query/scripts/retrieval_state.py state \
  --receipt /tmp/audit/receipt.json --out /tmp/audit/state.json \
  --read inference/sglang/concepts/sampling-params/params-normalization \
  --required-group core=inference/sglang/concepts/sampling-params/params-normalization --json

# 3) 绑定任务结果与已读引用
python3 .agents/skills/knowledge-query/scripts/retrieval_outcome.py \
  --state /tmp/audit/state.json --out /tmp/audit/outcome.json \
  --result verified --cite inference/sglang/concepts/sampling-params/params-normalization --json
```

- 只有显式补搜草稿时才加 `--filter status=draft`，并在收据/回答中标明 draft 生命周期；不要默认把草稿混入 stable 审计。
- 拒绝条件：修改 receipt 或 state 后再生成 outcome、引用未在 state 记录的卡、必读组缺失、目标已存在/是符号链接、并发写同名文件；`outcome` 仅记录任务结果，不是知识卡审核。
- `local_only` 命中需保留来源标记提醒；审计记录不得包含原始 Trace、令牌或本地绝对路径。
