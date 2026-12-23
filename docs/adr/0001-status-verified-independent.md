# ADR 0001：status 与 verified 独立

- 状态：接受
- 日期：2026-12-18

## 背景

旧实现把 stable 与 `verified` 字段绑定，容易把审核状态变成卡片自证的 YAML 字段，也容易在缺少人类审核者时伪造 `human:*` 身份或伪造 verified。

## 决策

1. `status` 只表示生命周期与默认查询可见性：`draft`、`stable`、`deprecated`，由 `logs/reviews/` 中的 submit/approve/reject/retire 事件与显式 review CLI 驱动。
2. `verified` 是可选信任记录。stable 卡可以省略；如存在，必须等于最新有效 approve 事件的 `{by, at}` 投影。draft 禁止手写 `verified`。
3. 审核 actor 记录真实身份：`process:codex-source-review`（Codex 完成独立来源复核后）或实际 `human:<id>`；CLI 不默认、不编造、不改写 actor。旧 stable 回退为 draft 修订时可保留与历史 approve 一致的 `verified`，新 approve 时由 CLI 投影更新。
4. 证据/能力（sources、claims scope、support_status）与发布状态/信任独立；文档、代码与通用概念 stable 不需要硬件观测。

## 后果

- lint 移除“stable 必须有 verified”的要求，保留 draft forged_verified 与投影不一致检查。
- 审核 CLI approve 只切换 status 并写 approve 事件，不自动生成 verified。
- 现有带 verified 的测试夹具必须与 approve 事件 actor/at 一致；新流程可不写 verified。
