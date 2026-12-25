# MetaX-Knowledge 上下文

本仓是离线 OKF v0.2 知识 Bundle、查询索引/CLI 与知识治理工具。旧 Wiki 与上游源码只作固定版本输入；不联网、不自动发布、不自动提升 stable。新卡与 ingest 默认只写 draft，stable 由维护者在 PR 复核后修改 `status`；查询默认使用 stable 视图，`--status draft` 仅在需要查看草稿时显式使用。历史 `logs/reviews/` 事件只读，不参与加载或门禁。

## 两条独立轴

| 轴 | 字段/记录 | 含义 |
|---|---|---|
| 生命周期与可见性 | `status: draft / stable / deprecated` | 默认查询是否返回；直接决定可见性与 `workflow_stage`（与 `status` 一致，无独立 `review` 状态）；维护者在 PR 复核后修改 |
| 信任记录（可选） | `verified: {by, at}` | 可选，只在确有真实复核人或过程与时间时填写；stable 可省略，不得伪造或补造人类 actor；不要求匹配历史事件 |
| 支持状态 | `support_status` | `supported / partially_supported / experimental / internal_only / unsupported / unknown`，与发布状态独立 |
| 验证分层 | `verify.*` / `verification` | `verify.unverified` / `verify.cross_checked` / `verify.hardware_tested` 单卡互斥；新卡默认 `verify.unverified`，独立核验入口见 `scripts/knowledge_verify.py` |
| 厂商与硬件绑定 | `vendor` / `hardware_binding` | 具体厂商（当前已登记 10 厂商：`metax`/`ascend`/`iluvatar`/`ppu`/`biren`/`cambricon`/`hygon`/`nvidia`/`kunlun`/`enflame`）+ `vendor_specific` 表示硬件独占，`shared` + `hardware_agnostic` 表示跨芯片共享；查询默认芯片为 `metax`（沐曦，含 `shared`），需查其他芯片时显式指定 `--platform`/`--vendor`/`--domain`，跨厂商全局查用 `--vendor all` |

- **证据与复核独立**：`sources` + `claims[].scope/evidence` 说明结论可回到哪里、适用于哪里；维护者 PR 复核（及可选 `verified`）说明是否经过复核。文档、代码与通用概念不需要硬件观测；只有 experimental/实验 claim 的 stable 需要匹配 scope 的完整观测与可核验原始哈希。
- **目录与信任独立**：`knowledge/<domain>/<technology>/<profile>/<topic>/<slug>.md` 只表达主题归属与 Profile 类型；主题目录不表达来源批次或发布状态。

## 规则与工具事实源

- `governance/schemas/card.schema.json`、`observation.schema.json` 等：字段形状；`review.schema.json` 仅约束只读历史事件。
- `governance/profiles/cards.yaml`、`registries/routes.yaml`、`values.yaml`、`tags.yaml`、`vendors.yaml`：Profile/type、路径组合、受控值、标签（`task.*`/`topic.*`/`verify.*`）与芯片厂商注册表（平台、独占域/技术、动态门禁锚点）。
- `governance/specs/` 与 `docs/multi_vendor_architecture.md`：语义解释（frontmatter、paths、okf、review）与多厂商解耦/新芯片接入规范。
- `scripts/metax_knowledge/loader.py`、`lint.py`、`vendors.py`、`scope_gate.py`、`verify.py`：严格 YAML、仓库模型、厂商插件接口、领域准入门禁、独立核验、全库 lint（含 `vendor.binding_mismatch`、`tag.verify_conflict`、`git.conflict_marker`、`card.duplicate_id`）与 stable 资格检查；`status` 决定可见性与 `workflow_stage`，不扫描历史审核事件。
- `scripts/knowledge_review.py`：旧 `submit/approve/reject/retire` 写命令已退役，非零退出并提示 PR 流程，不写文件；必要只读历史兼容保留。
- `logs/YYYY-MM-DD.md`：按天记录实质修改（改动、影响范围、验证结果）；`logs/reviews/` 历史事件只读存档，不参与加载或门禁。

## 贡献与停止条件

- 先查已有卡：默认 stable 视图 `python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root . discover --json`（同法 `search`/`read`）；仅在需要查看草稿时显式加 `--status draft`。区分“知识提案（新增/合并）”与“知识纠错（修正/退役）”，模板见 `.github/ISSUE_TEMPLATE/` 与 `.github/PULL_REQUEST_TEMPLATE.md`。
- 来源必须固定完整 revision/路径；本地材料可用仓库相对路径（`sources/evidence/...`、`evidence/...`），不得越界/绝对/符号链接。`local_only` 标记来源许可/访问元数据受限或未知，不代表正确性：local_only 卡经过真实技术复核、完整 stable 资格、维护者 PR 复核、非 migration claim 具备一手/非迁移证据后可成为 stable；保留 `local_only` 与来源许可元数据。历史假设可退役并说明理由。仅未引用（不在 claim evidence 中）且 `role: reference` 的旧 Wiki 迁移 provenance URL 元数据不触发 local_only；证据使用该来源、实际受限 observation 或显式 local_only 仍保留标记。
- 写卡：单一来源、单一范围的普通 Concept/Guide 可只填基本字段、明确 scope、来源与正文；兼容工具可生成最小 claims 草稿供作者核对，缺 scope 保持 `unknown` 不默认 `any`，读路径不凭空生成证据或扩大覆盖。多版本、硬件观测、API 差异和算子契约保留显式 claims/scope/contracts/variants；固定提交、路径、行段与原始观测保留，不按零引用自动删除快照或观测。
- 运行 `python3 scripts/knowledge_lint.py --json`、`python3 scripts/knowledge_ingest.py sync-indexes --check --json`、`bash check.sh`；提交前 diff 只包含目标文件。实质修改按天记录 `logs/YYYY-MM-DD.md`，排版修订不要求日志；查询临时记录写入 `artifacts/`。
- 贡献流程：作者提交 draft PR；维护者复核来源、scope、证据与门禁后在 PR 中把 `status` 改为 `stable`/`deprecated` 并合并，PR 历史承载复核记录，不生成逐卡审核事件；ingest/migration 永不自动 promote stable。旧 `knowledge_review.py` 写命令会报错指向 PR 流程。
- 缺证据、scope 不匹配、alias 歧义、索引异常或 stable 门禁未清除时停止写入/发布；lint 通过不代表已完成 PR 复核。
- 发布与回退门禁见 `docs/release.md`；贡献流程见 `CONTRIBUTING.md` 与 `recipes/knowledge-contribution.md`；决策记录见 `docs/adr/`。
