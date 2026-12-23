# Trace 提炼规则

输入是本地记录，可含密钥、失败修复和推测；产物只能是脱敏证据包、待复核队列、复核回执和 draft 候选，**不复制原始会话/令牌/内部路径**，不自动发布或写卡。

| 阶段 | 命令/产物 | 拒绝条件 |
|---|---|---|
| 脱敏与聚类 | `ingest --input ... --store <dir>` → `evidence/<cluster>.json`、`store.json` | 无 symptom 或 fix/root_cause/speculation；store 指向 knowledge/ 或 logs/reviews/ |
| 去重 | 同 input SHA 或同 normalized digest 返回 `duplicate: true`，不改文件 | 重复导入生成重复 occurrence/队列 |
| 复核队列 | `store.json.queue` 状态 `pending_review` | 跳过 review 直接 draft |
| 审核回执 | `review --decision draft_ready|needs_changes --actor <name>` → 独占新 receipt | 覆盖已有回执、篡改回执或 evidence |
| 发布拦截 | `guard --action publish|promote-stable` 恒失败 `trace.publish_blocked` | 自动 stable、自动批准、写卡 verified |
| 草稿允许 | `guard --action draft` 仅当 receipt/evidence digest 匹配且 `draft_ready` | 推测未标注、密钥/路径残留 |

脱敏覆盖 quoted JSON key/value（如 `{"api_key":"..."}`）、`key=value`、`key: value`、嵌套 dict 敏感键（`api_key`/`token`/`secret`/`password`/`authorization` 等，整值替换）及 receipt note；普通文本保留，不复制原始 trace。

Trace 候选的独立审查队列/回执、`guard` 发布拦截保持不变，独立于卡片 `status`；来源、平台、实验门禁仍须在入卡与 PR 复核时满足，卡片 stable 由维护者在 PR 中修改 `status`，不由 trace receipt 产生。

标准化字段：`symptom`、`trigger`、`exclusions`、`root_cause`、`root_cause_evidence`、`fix`、`verification`、`boundaries`、`speculation`、`environment`；算子再加 operator/api/framework/branch/platform/sdk/layer/kernel，模型再加 model/model_revision/quantization/parallel/kv_cache/workload/baseline/metrics。未证因果留 `speculation`/`requires_experiment`；多个变量一起改完后恢复只能记录组合恢复。
