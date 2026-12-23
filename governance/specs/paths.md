# 路径与 Profile

路径为 `knowledge/<domain>/<technology>/<profile>/<可选主题>/<slug>.md`（主题主题目录可多级，如 `inference/shared/concepts/scheduling/chunked-prefill.md`）。
目录层级只表达知识归属与适用技术，不表达来源批次、发布日期或审核状态；证据强度与复核状态由 claim/sources 与维护者 PR 复核记录（可选 `verified`）独立表达。

合法 domain/technology/profile 组合由 `registries/routes.yaml` 枚举，Profile → OKF type 由 `profiles/cards.yaml` 固定；禁止从任意层级猜类型。
`index.md` 只允许为导航；非 index 文件必须扩展名 `.md` 且位于合法 route 下；每一级目录都有由 `sync-indexes` 生成维护的索引并保留手写导语。
Concept ID 为 `knowledge/` 下相对路径去掉 `.md`；路径或主题目录变化必须同步链接、导航与 `replaced_by`。
