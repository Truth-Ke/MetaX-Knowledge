# 贡献指南

本文说明贡献流程、设计约束与检查门禁。字段/路径/复核与发布规则的机器事实源在 `governance/`，本仓离线运行、不联网、不自动发布 stable。

## 1. 先分清贡献类型

| 类型 | 适用 | 入口 |
|---|---|---|
| 知识提案（proposal） | 新增、补充、合并、拆分知识 | [Proposal Issue 模板](.github/ISSUE_TEMPLATE/knowledge_proposal.yml) → 关联 PR |
| 知识纠错（correction） | 技术错误、过时、scope 外推、证据/来源问题、退役替代 | [Correction Issue 模板](.github/ISSUE_TEMPLATE/knowledge_correction.yml) → 关联 PR |
| 轻量修复 / 文档 | 明确笔误、链接、导航或工具小 bug | 直接 PR，说明复现/修正依据 |
| 治理/工具变更 | Schema、Registry、lint、测试 | PR 说明兼容性、迁移与拒绝样例 |

PR 一律按 [PR 模板](.github/PULL_REQUEST_TEMPLATE.md) 提供问题、改动、证据、检查与日志材料；只改目标文件，不混入无关文件。

## 2. 关键设计

- **status 与 verified 独立**：`status` 为 `draft | stable | deprecated`，直接决定默认查询可见性与 `workflow_stage`（与 `status` 一致，无独立 `review` 状态）；新卡与 ingest 只写 `draft`。维护者在 PR 中复核来源、scope、证据与门禁后修改 `status` 并合并，PR 历史承载复核记录；不再逐卡生成 `submit`/`approve` 事件或要求 digest 匹配。`verified` 可选，如存在只记录真实复核人或过程与时间（如 `process:codex-source-review` 或实际 `human:<id>`），无真实记录就省略，不得伪造。
- **证据与信任独立**：`sources` + `claims[].scope/evidence` 说明结论可回到哪里与适用范围；PR 复核（及可选 `verified`）说明是否经过复核，与证据独立。**文档、代码与通用概念不要求硬件观测**；只有 experimental/实验 claim 的 stable 需要匹配 scope 的完整观测和可核验原始哈希。
- **路径**：`knowledge/<domain>/<technology>/<profile>/<topic>/<slug>.md`；主题目录可多级，只表达归属不表达来源批次或信任。合法组合见 [paths](governance/specs/paths.md)。
- **标签**：新 stable 必须使用 `governance/registries/tags.yaml` 受控标签，并至少含 `task.*` 与 `topic.*`（含 `task.validation`、`topic.precision`；以注册表为准，卡片实现适配，不新增临时标签）。新草稿与未核验卡默认带 `verify.unverified`（单卡最多携带一个 `verify.*` 标签，违反触发 `tag.verify_conflict`），可通过 `scripts/knowledge_verify.py` 走文档交叉核验或上机实测升级核验标签。
- **厂商归属与硬件绑定（多芯片解耦）**：所有活跃/草稿卡须显式声明 `vendor`（已登记厂商如 `metax`，或 `shared`）与 `hardware_binding`（`vendor_specific` | `hardware_agnostic`）。芯片硬件/MACA/SDK/mcTlass/mcTriton/沐曦框架适配等强硬件相关卡一律标为 `vendor: metax` + `hardware_binding: vendor_specific`；真正跨芯片通用的上游概念与方法学卡标为 `vendor: shared` + `hardware_binding: hardware_agnostic`。独占路由或含具体厂商平台（`c500`/`c550`/`c600u`）的卡禁止标 `shared`/`hardware_agnostic`（`vendor.binding_mismatch`）。厂商注册表与新芯片接入清单见 [多厂商解耦架构](docs/multi_vendor_architecture.md)。
- **领域范围门禁**：`scripts/knowledge_scope_gate.py` 与 `knowledge_lint.py` 仅放行芯片硬件/运行时、GPU 算子/Kernel、推理框架三类技术知识，拦截外部编排器/CI 状态机/AI4S/纯 CPU 通用算法及未解决合并冲突标记（`git.conflict_marker`）。
- **来源**：`sources[]` 必填 `key/resource`，可选 `role`（`primary/reference/supporting/example/constraint/implementation/evidence/header`，参考来源语义见 [frontmatter](governance/specs/frontmatter.md)）。远程 URL 必须固定到 snapshot/observation 与 40 位 SHA；本地材料可直接用仓库相对路径（`sources/evidence/...`、`evidence/...`），文件须存在、不得绝对/越界/符号链接。`local_only: true` 标记来源许可/访问元数据受限或未知，不是正确性捷径：未复核草稿不能 stable；经真实技术复核、完整 stable 资格、维护者 PR 复核、非 migration claim 具备一手/非迁移证据后可成为 stable，并保留 `local_only` 与来源许可元数据。仅作旧 Wiki 迁移 provenance、`role: reference` 且未被任何 claim evidence 引用的 URL 元数据不触发 local_only；证据使用、实际受限 observation 或显式 local_only 仍保留标记。
- **stable 门禁**：禁止 migration-only、非空 `gaps`、伪造 `verified` 或 actor、experimental 缺少匹配完整观测或原始哈希不一致；local_only stable 额外要求一手/非迁移证据，并保留 `local_only` 与许可元数据。详见 [复核与发布规范](governance/specs/review.md) 与 [ADR](docs/adr/README.md)。
- **简单草稿** 使用 `create --doc-claim --dry-run` 预览。多来源需用 `--doc-claim-evidence` 选择实际支撑结论的来源序号，见[示例](.agents/skills/knowledge-ingest/SKILL.md)。
- **写卡粒度**：适用范围一致的普通 Concept/Guide，作者填基本字段、明确 scope、来源与正文即可；兼容工具可据此生成最小 claims 草稿供作者核对，缺 scope 保持 `unknown`，不得默认 `any`，读路径不凭空生成证据或扩大覆盖。多版本、硬件观测、API 差异和算子契约保留显式 `claims`、`scope`、`contracts`/`variants`；正文写结论与边界，声明只做定位、范围和证据映射，不抄整节。通用框架行为与 MetaX 特化按证据划分，不按库名判断；固定提交、路径、行段与原始观测保留，外部源码与可再生成物留在 `artifacts/`，不得按零引用自动删除快照或观测。

## 3. 贡献流程

1. **查询与去重**：默认使用 stable 视图；`--status draft` 仅在需要查看尚未复核的草稿时显式 opt-in；stable 为空不代表无草稿，但不得把 draft 当 stable：
   ```bash
   python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root . discover --json
   python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root . search "<关键词>" --json
   python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root . read <card-id> --json
   # 可选：显式查看草稿
   python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root . discover --status draft --json
   ```
2. **固定来源与证据**：登记/核对 `sources/registry`、`sources/snapshots`、`sources/observations`；写清 locator/行段、平台/分支 scope 与反例。资料不足写入 `gaps` 并保持 draft。
3. **写 draft**：按 Profile 与受控值编辑卡片与正文；新卡与 ingest 产物保持 `status: draft`，迁移/批量用 `knowledge_ingest.py plan/apply`，冲突停止并保留人工文本，ingest 绝不写 stable/verified。简单 Concept/Guide 如由工具生成最小 claims 草稿，须展示给作者核对；缺 scope 保持 `unknown`，不猜 `any`、来源或实验；复杂卡保持显式声明。
4. **本地校验**：
   ```bash
   python3 scripts/knowledge_lint.py --json
   python3 scripts/knowledge_ingest.py sync-indexes --json   # 显式修复导航（保留手写导语）
   python3 scripts/knowledge_index.py build --json
   bash check.sh
   ```
5. **PR 复核与状态**：作者提交 PR（新卡保持 `draft`），按 [PR 模板](.github/PULL_REQUEST_TEMPLATE.md) 写清来源、scope、反例、gaps、检查与日志。维护者复核差异与证据（回到固定 commit/path:lines 或本地 `sources/evidence/...` / `evidence/...` 材料），确认来源、适用边界与 stable 门禁后，在 PR 中把 `status` 改为 `stable` 并合并；PR 历史承载复核记录，不再逐卡生成 `submit`/`approve`/`reject`/`retire` 事件或要求 digest 匹配。
   - 旧 `scripts/knowledge_review.py` 写命令已退役：运行会非零退出并提示 PR 流程，不写文件。已提交的审核事件可从 Git 历史查阅。
   - 修改已合并 stable：在 PR 展示差异并由维护者重新复核后合并，Git 与 PR 历史保留旧版本，无需重新生成事件或 digest。`verified` 可选，如存在只记录真实复核人或过程与时间（如 `process:codex-source-review` 或实际 `human:<id>`）；无真实记录就省略，不得伪造。
   - 更新或退役：修正保持 draft 走 PR；退役在 PR 中改为 `deprecated`，写清理由、`replaced_by`（如适用）并保留 `local_only` 与许可元数据。存在缺口、未固定来源、scope 外推、实验缺完整观测/哈希或 `local_only` 缺一手证据时不得改为 stable。
6. **记录与发布门禁**：实质修改按天记录到 `logs/YYYY-MM-DD.md`，包含改动、影响范围与验证结果；排版/格式修订不要求日志，查询临时记录写入 `artifacts/`。外部发布/回退步骤见 [docs/release.md](docs/release.md)，发布前须完成许可与维护者 PR 复核，仓库脚本不执行发布。

## 4. 日志与产物边界

- `logs/YYYY-MM-DD.md` 按天记录实质修改；无需维护 `logs/reviews/`。
- Trace 证据包、扫描队列、Issue 草稿写到调用者指定临时/忽略目录，不写入 `logs/reviews/`，不提交原始 Trace、令牌、凭据或本地绝对路径；Trace 候选的独立审查回执与发布拦截保持独立。
- 派生物（`artifacts/`）可重建，不提交；查询临时记录与外部源码/可再生成物留在 `artifacts/`。

## 5. 停止条件与不接受

- 未定位断言、缺一手证据/固定来源、scope 与来源不符、alias 歧义、索引异常、stable 门禁未清除时停止；不要把 lint 通过当作技术结论已复核或维护者 PR 复核。
- 不接受无来源结论、跨平台/分支/语言外推、把未经复核的 draft/local_only 当 stable、伪造 `verified` 或人类 actor、删除 `local_only`/许可元数据、自动发布/提交/改卡、静默删除历史事件或旧 pin、绕过 PR 复核直接提升 stable。
- 相关入口：[查询配方](recipes/knowledge-query.md) · [贡献配方](recipes/knowledge-contribution.md) · [发布与回退](docs/release.md) · [安装](docs/installation.md) · [上下文](CONTEXT.md)
