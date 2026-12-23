# ADR 0003：受控标签、来源角色与本地材料路径

- 状态：接受
- 日期：2026-12-18

## 背景

旧迁移 draft 有大量历史标签和纯 URL 来源；新 stable 需要可检索的受控标签与来源角色，但贡献者也需要引用仓库内本地材料（如证据/观测文件）。

## 决策

1. 新增 `governance/registries/tags.yaml`，受控标签使用 `task.*` / `topic.*` 前缀，包含 `task.validation`、`topic.precision`；仅对新 stable 强制注册与双维度要求，旧 draft 保留历史标签；卡片实现适配注册表，不新增未登记标签。
2. `sources[]` 增加可选 `role`：`primary`、`reference`、`supporting`、`example`、`constraint`、`implementation`、`evidence`、`header`；省略时按 `reference` 参考来源语义理解。
3. 远程来源仍须登记 snapshot/observation 并固定 SHA；本地材料允许仓内安全相对路径（如 `sources/evidence/...`、`evidence/...`），无需伪造 snapshot/observation，但文件必须存在、不得越界或经符号链接，claim 须以 evidence key 引用。

## 后果

- 现有迁移 draft 与旧来源无需回填即可通过 lint。
- 新 stable 使用 legacy/未知标签会被 `tag.unknown`/`tag.task`/`tag.topic` 拦截；非法来源 role 被 schema/registry 拦截。
