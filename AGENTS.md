# MetaX-Knowledge Agent Guide

本仓是一个离线 OKF v0.2 知识 Bundle、查询索引/CLI 与知识治理工具。旧 Wiki 与上游源码仅作固定版本输入；不联网，不自动发布 stable（新卡默认 draft，stable 由维护者在 PR 复核后修改 `status`）。

## 查询与状态视图

- MetaX 入口：`python3 scripts/knowledge_query.py ... --json`；查询根优先级：显式 `--knowledge-root` > 项目 `.metax-knowledge/config.json` > `METAX_KNOWLEDGE_ROOT` > 脚本所在仓根。
- 兼容 cannbot 入口：`python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root <repo> discover|search --json`（索引 `.../knowledge_index.py build|verify`；lint/ingest 兼容入口分别在对应 Skill `scripts/` 下）；根解析还支持 `CANNBOT_KNOWLEDGE_ROOT` 与祖先 `.cannbot/knowledge.env`。普通 `search` 默认 `stable`，不强制 draft；`--status draft` 是显式 opt-in。
- 知识库可以是 stable/draft/deprecated 混合状态，以 `discover` 实际计数为准，不要假设全库只有单一状态或固定卡数。默认 stable 查询示例：`--query "SGLang SamplingParams" --platform c500 --json`、`--query "vLLM plugin" --platform c500 --json`、`--query "C500 RMSNorm" --platform c500 --json`。确需草稿补搜时显式 `--status draft`（或 `--status all` 返回 `stable + draft`，排除 `deprecated`，`draft` 按 `0.85×` 折扣且同分 `stable` 优先）并标明生命周期；默认 `stable` 在零命中或首位低分时返回非破坏性 `draft_hints`（最多 3 条，不混入 `hits`）。
- **多厂商解耦与硬件独占范围**（详见 `docs/multi_vendor_architecture.md`）：厂商元数据统一登记在 `governance/registries/vendors.yaml`，由 `scripts/metax_knowledge/vendors.py`（`VendorKnowledgePlugin` / `vendor_matches`）驱动。每张卡显式声明 `vendor`（`metax` | `shared`）与 `hardware_binding`（`vendor_specific` | `hardware_agnostic`）；原生 CLI 与 `unified_search` 支持 `--vendor`、`--hardware-binding`、`--vendor-only`，`--platform c500` 自动推导 `vendor=metax` 并执行跨厂商硬隔离（异厂商 `vendor_specific` 卡即使 claim 含 `platforms: any` 也永不命中；`vendor: shared` 跨芯片共享卡在非 `--vendor-only` 时可复用）。
- `--platform c500` 按 claim scope 匹配：明确支持 c500 或 claim 为 `any` 的卡命中，`unknown` 不命中。`--scope-json/--scope-file` 支持 MetaX `platforms`/`framework`/`branch`/`sdk`/`commit`，要求同一 claim 同时满足；不支持的维度返回结构化错误。`--operator` 契约匹配大小写不敏感并支持 `|`/`/` 复合算子名拆分；`--tag` 校验 `tags.yaml`。
- `local_only` 标记来源许可/访问元数据受限或未知，与正确性/status 独立：stable 或 draft 技术卡均可标 `local_only`；两种查询入口都在 JSON/文本输出中显式标注 `local_only`。
- 验证分层标签（`verify.unverified` / `verify.cross_checked` / `verify.hardware_tested`）：新建或未验证知识卡默认打 `verify.unverified`，查询返回显式标注 `verification_level`/`unverified` 与告警；独立核验入口 `python3 scripts/knowledge_verify.py --card <id> --evidence <path...> [--run-cmd <cmd>] [--agent claude|codex] [--apply] --json` 按知识类型区分文档交叉核验（`cross_check`）与上机/消融门禁（`hardware_test`/`ablation`，纯文档无实测或缺失项会被确定性门禁拦截为 `needs_hardware_test`，且不修改 `status`）。
- 领域准入门禁（`scripts/knowledge_scope_gate.py`）：仅收录**芯片/硬件/运行时、算子/Kernel、推理框架（vLLM/SGLang/LMDeploy 等）**三类技术知识；允许域与厂商锚点从 `governance/registries/vendors.yaml` 动态加载，新增芯片厂商无需改门禁代码；Agent/Tuner 编排器（Hyperloom/GEAK/OneEvolve/AKH 轮次账本等）、通用报告/CI 状态机、AI4S/纯 CPU 通用算法与标为 `vendor: metax` 的无 MetaX 关联多厂商汇编在 `create`、`promotion`、`knowledge_verify.py` 与 `knowledge_lint.py` 中一律拦截。`lint.py` 同步强制 `vendor.binding_mismatch`、`tag.verify_conflict`、`git.conflict_marker` 与 `card.duplicate_id`。
- 检索排序采用预饱和 BM25F（结构字段低 `b_f`、正文高 `b_body=0.75`）、过滤后子集非负 Lucene IDF、CJK 同字段近邻窗与碎片 IDF 保留、代码双索引分词、高频泛化别名降权（`GENERIC_ALIAS_DF=4`）、高 IDF 大写下划线锚点缺失惩罚（`MISSING_ANCHOR_PENALTY=0.45`）与自适应尾部截断（绝对底线 + 相对阈值 + 断崖截断），JSON 返回归一化 `score` 与 `match_basis`。
- 先 `discover` 看真实覆盖，再 `search` 找候选，`read` 或按 `local_path` 读全文/来源/缺口；不要仅凭标题或搜索摘要作答。
- 引用只给实际读过的卡，标明 ID、`workflow_stage`、`status`、`local_only`、适用范围与未决条件；`workflow_stage` 与 `status` 一致，无独立 `review` 状态。缺证据、scope 不匹配、alias 歧义（退出码 5）、索引异常（退出码 3；兼容查询为 2）时停止推断。
- 已安装项目的 Skills 在 `.agents/skills/`（规范源，Codex/Claude 均链接）与 `.claude/skills/`（Claude 适配链接）；`knowledge-query` 是通用入口，领域 Skill 只在对应领域补充过滤和停止条件。安装支持 Codex/Claude 的 consumer/contributor、`--platform` 项目缺省平台与 `--prompt-action`；不联网、不支持 MCP，`--repository-url/--repository-ref` 会明确拒绝而不是静默忽略。详见 `docs/installation.md` 与 `docs/compatibility.md`。

## 图、审计与权限

- 图：`.agents/skills/knowledge-ingest/scripts/knowledge_graph.py` 从卡片 Markdown 链接再生正反图（兼容入口 `knowledge_ingest.py build-graph` 同源）；不手改派生图。
- API/operator 候选：`.agents/skills/knowledge-ingest/scripts/api_operator_links.py` 只输出 `status: candidate`、`reviewed: false`，绝不当已证调用边。
- 审计可选：`.agents/skills/knowledge-query/scripts/retrieval_state.py`（receipt/state）与 `retrieval_outcome.py`；只写调用者指定的新路径，不覆盖、不写卡片 `verified`、不替代维护者 PR 复核。
- 迁移/更新：`scripts/knowledge_ingest.py plan` 先看冲突/lint，`apply` 保留人工编辑；`scripts/knowledge_lint.py` 与 `sync-indexes --check` 是提交前门禁。新卡与兼容 ingest `create` 只写 draft；stable 由维护者在 PR 中复核来源、scope、证据与门禁后修改 `status`，不再逐卡生成审核事件。历史 `logs/reviews/` 事件只读、不参与加载或门禁；实质修改按天记录 `logs/YYYY-MM-DD.md`（排版修订不要求日志），查询临时记录写入 `artifacts/`。

## 开发与验证

- 日常只运行相关测试或 `bash check.sh`（语法、编译、知识校验、导航、索引、查询冒烟）。完整单测、安装、检索评估由 CI 或显式 `bash check.sh --full` 运行。本地默认低优先级串行，避免并行启动多套检查。
- 安装：`bash install.sh codex|claude <project> [consumer|contributor]`（省略模式默认 consumer）；卸载 `--uninstall`；兼容参数见 `docs/installation.md` 与 `docs/compatibility.md`。安装器只管理自己的链接、配置、env 与说明段，保留用户改动、另一客户端和未托管冲突，不覆盖他人 `.cannbot` 配置。
- 不要提交凭据、本地绝对路径或未授权内容；新增来源必须固定完整修订并记录许可/访问状态；不得按零引用自动删除快照或观测。
