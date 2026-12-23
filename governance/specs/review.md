# 发布状态、PR 复核与历史事件

## 状态与可见性

- `status` 为 `draft | stable | deprecated`，直接决定默认查询可见性与 `workflow_stage`；`workflow_stage` 等于 `status`，没有独立 `review` 状态。
- 新卡与 ingest/兼容 `create` 只写 `draft`。作者提交 PR；维护者复核来源、scope、证据、gaps 与 diff 后，在 PR 中把 `status` 改为 `stable` 并合并；PR 历史承载复核记录。
- lint/loader 只校验结构、`verified` 格式与 stable 资格，不把工作树中的手写 `status` 当作已完成人审的凭证，也不要求逐卡审核事件或匹配 digest。
- 退役卡改为 `deprecated`，在 PR/卡片说明中写清理由并保留 `replaced_by`（如适用）；`local_only` 退役卡保留 `local_only` 与来源许可/访问元数据。
- 修改已合并 stable：在 PR 展示修订差异，由维护者重新复核后合并；旧版本由 Git/PR 历史保留，无需重新生成事件。

## 历史审核事件

- `logs/reviews/<event_id>.yaml` 是历史追加式审核事件（原 schema 见 `governance/schemas/review.schema.json`），仅兼容读取已有记录，新仓库无需此目录。
- 查询、索引与 lint 不加载、不扫描历史事件，也不因缺少事件或旧 digest 不匹配而阻断加载；历史文件名/内容仅作用历史追溯。
- 旧 `scripts/knowledge_review.py` 的 `submit`/`approve`/`reject`/`retire` 写命令已退役：运行会非零退出并提示 PR 流程，不写文件；`history` 可读取本地已有的旧记录。新变更只按天记录，已提交的旧记录可从 Git 历史查阅。

## `verified` 与 stable 门禁

- `verified` 与 `status` 独立且可选：如存在，形式为 `{by, at}`，只记录真实复核人或过程与时间，格式有效；没有真实记录就省略，不要求匹配历史事件，不得伪造 `human:*`。`verified` 不替代维护者 PR 复核。
- stable 资格检查由 lint 与维护者共用：禁止仅有 `kind: migration` claim 的 migration-only 卡；`gaps` 必须为空；新 stable 必须使用受控 tags；`support_status: experimental` 或实验 claim 必须引用匹配当前 claim scope 的完整观测（`verification_status` 为 `verified`/`complete` 且 `gaps` 为空），且 `original_material.sha256` 与本地材料实际哈希或固定 snapshot 文件 sha256 一致。文档、代码与通用概念不要求硬件观测。
- `local_only` 与正确性/`status` 分离：`local_only` 卡不因标记本身强制 draft 或 gaps；但 `local_only` stable 必须同时满足全部 stable 资格、维护者 PR 复核，且非 migration claim 必须有一手/非迁移证据（旧 Wiki 迁移 snapshot 不算）；保留 `local_only: true` 与来源许可元数据。历史假设等 `local_only` 内容可退役并说明理由。仅作旧 Wiki 迁移 provenance、`role: reference` 且未被任何 claim evidence 引用的 URL 元数据不触发 `local_only` 要求；被 claim evidence 使用、实际受限 observation 或显式 `local_only: true` 仍保留该标记。
- PR 复核至少核对：固定 commit/path/行段或本地相对材料、claim scope（平台/分支/framework/sdk）、反例与 gaps、`local_only` 与许可元数据、实验观测与原始哈希、检查结果与日志；不得只凭标题或摘要改 stable。

## 日志与写卡粒度

- 实质修改按天记录到 `logs/YYYY-MM-DD.md`（改动、影响范围、验证结果）；排版/格式修订不要求日志；查询临时记录写入 `artifacts/`。历史 `logs/reviews/` 事件只读，不作为运行时输入。
- 适用范围一致的普通 Concept/Guide 可由作者填写基本字段、明确 scope、来源与正文，工具据此生成最小 claims 草稿供作者核对；缺 scope 保持 `unknown`，不默认 `any`；读路径不凭空生成证据或扩大覆盖。多版本、硬件观测、API 差异和算子契约保留显式 claims/scope/contracts/variants；声明只做定位、范围与证据映射。

## Trace 候选独立审查

- Trace Producer 的脱敏/聚类证据包、`pending_review` 队列、独立复核回执（`draft_ready | needs_changes`）与 `guard`（`publish`/`promote-stable` 恒拦截）属于候选证据审查，独立于卡片 `status`，不是卡片批准或 stable 发布。
- 该独立审查及其来源、平台、实验门禁保持不变；候选后续按贡献流程入卡并提交 PR，stable 仍由维护者按本节门禁复核；Trace 产物不写入 `logs/reviews/`。
