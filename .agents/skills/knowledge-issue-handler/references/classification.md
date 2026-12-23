# Issue 分类与材料要求

所有分类均为离线只读草稿；默认不发帖、不评论、不关单、不改卡。材料不足时 `status: "needs-info"`，`missing` 列出缺口，仍可生成询问草稿。

| 分类 | 判定线索 | 必需材料 | 缺失示例 |
|---|---|---|---|
| knowledge_error | 错误/不准确/不符/矛盾/wrong/conflict | 卡片 ID 或路径 + 证据/预期行为/来源 | 无卡号、无来源证据 |
| knowledge_gap | 缺少/未覆盖/找不到/gap/missing | 明确主题 + 使用场景/上下文 | 只有“缺卡片”无场景 |
| tool_defect | 工具/脚本/CLI/命令/异常/traceback/退出码 | 可复现命令 + 错误输出（环境建议附上） | 缺命令或错误输出 |
| duplicate | 重复/duplicate/已有相同问题 | 可关联的已有记录/Issue ID | 仅说重复但无引用 |
| stale | 过期/失效/outdated/旧 pin/分支变化 | 卡片 + 版本/pin 或变化来源 | 无版本/pin |
| governance_suggestion | 治理/流程/复核/许可/规则建议 | 建议范围或方案 | 无具体建议范围 |
| unknown | 无明确线索 | 需补充问题类型与材料 | issue_type |

## 重复检测

`--existing` 接受单个 JSON/YAML、对象列表或 JSONL。签名基于规范化文本（+ 显式卡 ID/已有 signature 字段）的 SHA-256；命中即 `duplicate_of`，不重复生成新问题。

## 来源与工具检查

- 有卡 ID 时只读读取本地仓库卡、别名（多目标列 `alias_candidates`）、`gaps` 和来源状态（blocked/pending/verified_remote/observation partial）。
- 有卡时只读运行 lint 并附带该卡 `lint_findings`；不修复文件。
- 输出脱敏：密钥与用户主目录/临时/挂载等本地绝对路径替换为 `<REDACTED>`/`<PATH>`，计数记录在 `materials.redactions`。
