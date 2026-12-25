# Agent Recipe: 知识查询

MetaX-Knowledge 提供两套并存的查询入口：兼容 cannbot-knowledge 的 Skill 脚本与原有 MetaX 脚本/项目 bin（保留既有接口）。普通查询默认 `stable`，`--status draft` 为显式 opt-in；stable/draft 计数以 `discover` 为准。完整差异见 [兼容性说明](../docs/compatibility.md)。

1. 明确问题对象（API/算子/能力/模型/错误片段）、目标平台/分支/版本；缺关键条件时先列出未知，不猜测。
2. 在项目根运行（`.agents/skills` 与 `.claude/skills` 链接同一份定义；可显式 `--knowledge-root`）：
   - 兼容入口（默认 stable）：
     - `python3 .agents/skills/knowledge-query/scripts/knowledge_query.py discover --json` 查看实际覆盖与各状态计数；
     - `python3 .agents/skills/knowledge-query/scripts/knowledge_query.py search --query "SGLang SamplingParams" --platform c500 --json`（也可查 `vLLM plugin`、`C500 RMSNorm`）；省略平台时使用安装 `--platform` 写入的项目缺省平台；
     - 需要 MetaX 分支/framework/SDK 约束时用 `--scope-json '{"framework":"sglang","branch":"v0522"}'` 或 `--scope-file <file>`，约束在同一 claim 内同时满足，不支持维度会明确报错；
     - `--platform c500` 匹配 claim 明确支持 c500 或 claim 为 `any` 的卡，`unknown` 不命中；`--include-unlocated` 仅限显式 `--status draft|all`；
     - 索引维护：`python3 .agents/skills/knowledge-query/scripts/knowledge_index.py --knowledge-root <repo> build|verify --level full --json`。
   - MetaX 原有入口（默认 stable）：
     - `python3 .metax-knowledge/bin/knowledge_query.py status --json` 检查根与索引；
     - `discover --json` 确认真实覆盖与状态计数；
     - `search "C500 RMSNorm" --platform c500 --json`、`search "SGLang SamplingParams" --platform c500 --json` 等默认 stable 查询；**默认芯片/厂商为 `metax`（沐曦）**（省略 `--vendor`/`--platform` 与异厂商 `--domain` 时仅返回 `metax` + `shared`，不泄漏其他 9 厂商）；支持 `--vendor <id|shared|all>`、`--hardware-binding`、`--vendor-only` 与 `--tag` 过滤，传 `--platform` 或厂商独占 `--domain` 时自动推导厂商并隔离异厂商 `vendor_specific` 卡，跨厂商全局检索传 `--vendor all`（详见 [多厂商解耦架构](../docs/multi_vendor_architecture.md)）；
     - 需要算子契约时用原始符号/别名/operator+contract；`--operator` 大小写不敏感且支持 `|`/`/` 复合算子名拆分；不带 `--contract` 时可返回显式 `operator_usages` 标注的 `match_level: operator_usage` 使用命中（`operator_usage_only: true`，`matched_contracts`/`variant_ids` 为空，按 claim scope 过滤）；它不是 contract/variant，`--contract` 或 `--strict` 不会被绕过，也不从正文/note 推断。
   - 可选草稿补搜（仅明确需要 draft 内容时）：
     - 默认 `stable` 在零命中或首位低分时返回非破坏性 `draft_hints`（最多 3 条草稿提示，不混入 `hits`）；确需阅读草稿时显式传 `--status draft` 或 `--status all`（`stable + draft`，排除 `deprecated`，`draft` 按 `0.85×` 折扣且同分 `stable` 优先）：
     - `python3 .metax-knowledge/bin/knowledge_query.py search "grouped-gemm" --operator grouped-gemm --contract grouping=contiguous --status draft --json`；
     - 兼容入口同样可显式 `--status draft` / `--status all`，回答中必须标注 `status`、`verification_level`/`unverified`、`vendor`/`hardware_binding` 与边界。
3. 读候选全文：兼容 `search` 结果含 `path` 与 `local_path`，选中后直接读取本地卡全文；MetaX 入口用 `read <id> --json`，检查 `status`、`workflow_stage`、`local_only`、`matched_claims`、`matched_operator_usages`（usage 命中）、`pending`、`gaps`；必要时 `sources`、`related --hops 1`。`local_only` 是来源许可/访问元数据标记，与正确性/status 独立：stable 或 draft 技术卡均可能标记；两种查询入口都会在 JSON/文本中显式标注并给出 `warnings`，回答中应保留该标注。
4. 停止与回答：证据足够才给结论；引用实际读过的卡 ID、hash、来源与边界。零命中保留过滤并说明范围与未知；alias 歧义（exit 5）、索引异常（兼容入口 exit 2 / MetaX 入口 exit 3）、缺部署包/观测时停止。`--receipt` 只写调用者指定的全新路径，不覆盖已有文件或符号链接。
5. 正反示例：问 RMSNorm residual=false 应只读 `rmsnorm-textbook` 及相关 variant，不混入 fused-add；问 cr1 开关时按分支分别引用，不把旧正文提及当权限/分支保证；stable 零命中时不要把 draft 静默当 stable。
