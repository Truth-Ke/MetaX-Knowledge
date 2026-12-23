# OKF v0.2 Bundle 语义（本仓约定）

- 唯一 OKF Bundle 根为 `knowledge/`；仅 `knowledge/index.md` 声明 `okf_version: "0.2"`。
- 每级 `index.md` 只做导航，不建图、不进入全文召回；生成块由 `knowledge_ingest.py sync-indexes` 维护，手写导语保留。
- Concept ID 为 `knowledge/` 下的相对路径去掉 `.md`；旧 Wiki ID 只作为别名。
- `status` 是生命周期与默认查询可见性，`workflow_stage` 与 `status` 一致，无独立 `review` 状态；新卡默认 `draft`，stable 由维护者在 PR 复核后修改 `status`。`verified` 是可选复核记录，两者独立；stable 卡可以省略 `verified`，如存在只记录真实复核人或过程与时间，不得为了“看起来可信”补造 `verified` 或人类 actor。历史 `logs/reviews/` 事件只读、不参与加载。
- `sources` 的 `role` 与证据类型、claims scope 分别表达“正文可回到哪里核验”和“适用于什么范围”，与是否 stable/verified 不互相替代；维护者 PR 复核记录与证据独立。
- 只承诺 OKF 交换语义；MetaX 扩展字段与 CLI 由本仓测试约束。
