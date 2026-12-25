# Agent Recipe: 知识贡献、PR 复核与退役

适用于新卡、纠错、补充证据与 stable 发布。先确定是 proposal（新增/合并）还是 correction（修正/纠错/退役）；两者都要保留来源、PR 与历史记录。

## 1. 查询与范围

默认使用 stable 视图；`--status draft` 仅在需要查看草稿时显式 opt-in（stable 为空不代表无草稿，不得把 draft 当 stable）：

```bash
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root . discover --json
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root . search "<关键词>" --json
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root . read <card-id> --json
# 可选查看草稿
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root . discover --status draft --json
```
不要仅凭标题/摘要作答；确认 create/update/merge/split/deprecate/defer 决定与适用 domain/technology/profile/topic（`knowledge/<domain>/<technology>/<profile>/<topic>/<slug>.md`）。

## 2. 准备来源与证据

- 固定远程来源：登记 `sources/registry`、`sources/snapshots`（完整 40 位 SHA、blob/sha256/行段）或 `sources/observations`；卡内 `resource` SHA 必须与 snapshot 一致。
- 本地材料：可用仓内相对路径（`sources/evidence/...`、`evidence/...`、`sources/observations/...`），文件必须存在且不得绝对/越界/符号链接；`sources[].role` 可选 `primary/reference/supporting/example/constraint/implementation/evidence/header`。
- 文档、代码、通用概念不需要硬件观测；实验结论须记录完整观测（`verification_status: verified/complete`、`gaps: []`、匹配 claim scope 的 environment、`original_material.sha256` 与本地文件或固定 snapshot 一致）。
- `local_only: true` 标记来源许可/访问元数据受限或未知，不是正确性捷径：真实技术复核后，经完整 stable 资格、维护者 PR 复核、非 migration claim 具备一手/非迁移证据才可成为 stable；保留 `local_only` 与来源许可元数据；未复核或证据不足保持 draft，历史假设可退役并说明理由。仅未引用且 `role: reference` 的旧 Wiki 迁移 provenance URL 元数据不触发 local_only；claim evidence 使用、实际受限 observation 或显式 local_only 仍保留标记。

## 3. 写卡与校验

- 新卡必须声明 `vendor`（`governance/registries/vendors.yaml` 已登记厂商如 `metax`，或 `shared`）与 `hardware_binding`（`vendor_specific` | `hardware_agnostic`）；硬件/MACA/SDK/沐曦适配强相关卡标 `metax / vendor_specific`，跨芯片通用卡标 `shared / hardware_agnostic`（独占路由或具体厂商平台禁止标 `shared`，详见 [多厂商解耦架构](../docs/multi_vendor_architecture.md)）。
- 新卡与未核验卡默认携带 `verify.unverified`（单卡最多一个 `verify.*` 标签，违反触发 `tag.verify_conflict`）；新 stable 标签必须来自 `governance/registries/tags.yaml`，至少一个 `task.*` 与一个 `topic.*`（如 `task.validation`、`topic.precision`）。独立核验入口见 `scripts/knowledge_verify.py`，领域准入门禁见 `scripts/knowledge_scope_gate.py`。
- 单一来源、单一范围的普通 Concept/Guide 可只填基本字段、明确 scope/sources 与正文；工具可生成最小 claims 草稿供作者核对，缺 scope 保持 `unknown`，不默认 `any`。多版本、硬件观测、API 差异和算子契约保留显式 claims、section 标题锚点、scope（platforms/分支/framework/sdk）、evidence keys、反例/限制；正文写结论和边界，声明只做定位、范围与证据映射，不抄整节；缺口写 `gaps`。
- 迁移/批量更新：`knowledge_ingest.py plan --input <manifest> --out <dir> --json` 看 counts/conflicts/lint；仅无冲突且 draft 时 `apply`；人工冲突保留本地文本；ingest 不会提升 stable 或写 verified；复杂场景不套用极简声明。

```bash
python3 scripts/knowledge_lint.py --json
python3 scripts/knowledge_ingest.py sync-indexes --json
python3 scripts/knowledge_index.py build --json
bash check.sh
```

## 4. PR 复核与状态

- 新卡保持 `status: draft` 提交 PR；修改已合并 stable 在 PR 展示差异并由维护者重新复核。维护者按 [PR 模板](../.github/PULL_REQUEST_TEMPLATE.md) 核对来源、scope、反例、gaps、stable 门禁与差异，确认后由维护者在 PR 中把 `status` 改为 `stable`（退役改为 `deprecated`）并合并。PR 历史承载复核记录，不再逐卡生成 `submit`/`approve`/`reject`/`retire` 事件或要求 digest；`knowledge_review.py` 写命令已退役，会非零退出并提示 PR 流程，不写文件。
- `verified` 可选，如存在只记录真实复核人或过程与时间（如 `process:codex-source-review` 或实际 `human:<id>`）；没有真实记录就省略，不得伪造。
- stable 门禁：非 migration-only、无 `gaps`、受控 tags、experimental 匹配完整观测与原始哈希；`local_only` 另需一手/非迁移证据并保留标记与许可元数据。文档/代码/通用概念不要求硬件观测。
- 修改已合并 stable：在 PR 展示差异并由维护者重新复核，旧内容由 Git 与 PR 历史保留，无需重新生成事件或 digest。
- 纠错/退役：修正保持 draft 走 PR；退役在 PR 中改为 `deprecated`，写清理由、`replaced_by`（如适用）并保留 `local_only` 与许可元数据。
- 历史 `logs/reviews/` 事件只读保留，不参与加载或门禁，不手改/删除；不再新增事件。实质修改按天记录 `logs/YYYY-MM-DD.md`（改动、影响范围、验证结果）；排版修订不要求日志；查询临时记录写 `artifacts/`。

## 5. 其他流程与发布

- Producer 规则见 `.agents/skills/knowledge-ingest/references/producers.yaml`；源码 Producer、变更扫描、排障/Trace、Issue 分诊见 [版本扫描](version-scan.md)、[排障](troubleshooting.md)、[Issue 分诊](issue-triage.md)、[API 追踪](api-source-trace.md)。
- 提交前 `bash check.sh`；本地全量 `bash check.sh --full`。真实发布、许可复核与回退门禁见 [docs/release.md](../docs/release.md)，仓库工具不联网、不自动发布。
- 停止条件：lint/导航错误、来源未固定、权限不明、stable 门禁 blocker 未清除、或试图绕过维护者 PR 复核直接改 stable 时停止。
