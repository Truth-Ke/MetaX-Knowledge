# ADR 0005：轻量化治理：PR 复核状态与历史事件只读

- 状态：接受
- 日期：2026-12-22
- 关系：部分取代 ADR 0001、0002、0004 中依赖逐卡审核事件的条款；历史决策记录保留，证据与实验门禁继续有效。

## 背景

逐卡 `submit`/`approve` 事件与 digest 匹配把发布依赖放到 `logs/reviews/` 文件上：干净检出缺少匹配事件时会被判为待审，修改正文或别名也要重新生成事件。PR 已能承载差异、来源复核与维护者确认；继续维护事件数据库增加贡献成本，不增加技术证据。

## 决策

1. **状态由 PR 复核驱动**：`status` 直接决定默认查询可见性与 `workflow_stage`（与 `status` 一致，无独立 `review` 状态）。新卡与 ingest 只写 `draft`；作者提交 PR，维护者复核来源、scope、证据与 stable 门禁后修改 `status` 并合并。PR 历史是复核记录，工作树中的手写 `status` 不当作已完成人审的凭证。
2. **退役逐卡事件写流程**：不再要求或生成 `submit`/`approve`/`reject`/`retire` 事件，也不按 digest 门禁加载。`scripts/knowledge_review.py` 写命令过渡期明确报错并提示 PR 流程，不写文件；工作树无需保留 `logs/reviews/`，查询、索引与 lint 不扫描它。新变更只按天记录，已提交的旧记录可从 Git 历史查阅。
3. **`verified` 可选真实记录**：`verified` 与 `status` 独立，可省略；如存在只记录真实复核人或过程与时间（格式有效），不要求匹配历史事件，不得伪造人类 actor。
4. **按日日志**：实质修改按天记录到 `logs/YYYY-MM-DD.md`（改动、影响范围、验证结果）；排版/格式修订不要求日志；查询临时记录写入 `artifacts/`。
5. **门禁保留**：固定提交/路径/行段/原始观测、平台/分支 scope、migration-only、非空 gaps、受控 tags、local_only 一手/非迁移证据、experimental 匹配完整观测与原始哈希等 stable 门禁不变；退役保留理由、`local_only` 与许可元数据。Trace 候选的独立审查队列/回执与来源、平台、实验门禁保持独立，仍拦截自动发布。
6. **第二批写卡简化**：适用范围一致的普通 Concept/Guide 可由作者填写基本字段、明确 scope、来源与正文，兼容工具据此生成最小 claims 草稿供作者核对；缺 scope 保持 `unknown`，不猜 `any`、来源或实验。多版本、硬件观测、API 差异和算子契约保留显式 claims/scope/contracts/variants，正文写结论与边界，声明不抄整节；本轮不批改存量卡。

## 后果

- 干净检出无需补齐或保留匹配事件即可 lint/查询；stable 发布仍依赖来源、scope、实验观测与维护者 PR 复核。
- 旧 ADR 中事件审批条款成为历史；证据门禁、可选 `verified` 与来源/许可标记继续有效。
- 文档、Skills、示例与测试同步到 PR 流程；历史事件仅兼容读取。
