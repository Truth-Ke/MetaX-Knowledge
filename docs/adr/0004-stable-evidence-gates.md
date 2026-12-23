# ADR 0004：stable 资格门禁

- 状态：接受
- 日期：2026-12-18

## 背景

迁移草稿、带缺口/本地受限内容、自证审批与没有硬件观测的 experimental 结论都不应因为文件里写了 stable 就被消费。

## 决策

lint 与 review CLI 共用 stable 资格检查并阻断：

1. 只有 `kind: migration` claim 的 migration-only 卡；
2. 非空 `gaps`（`local_only` 不是正确性 blocker，而是来源许可/访问元数据标记；local_only stable 另需一手/非迁移证据）；
3. 伪造/无效审批：缺少匹配 submit、自审、reject 后未重新 submit、digest 不匹配、verified 投影不符；
4. `support_status: experimental` 或实验 claim 没有匹配 claim scope 的完整观测（`verification_status` 为 `verified`/`complete` 且 `gaps` 为空），或 `original_material.sha256` 与本地材料实际哈希/固定 snapshot 文件 sha256 不一致。

同时明确：文档、代码与通用概念不要求硬件观测；固定来源即可满足证据要求。

## 后果

- 无需硬件即可为文档/代码/通用概念准备 stable，但必须通过独立来源复核与审核事件。
- 实验性 stable 必须能回溯到完整观测与原始哈希；证据或观测变化会改变 digest，使旧审批失效需重新送审。
