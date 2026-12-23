# Pull Request

## 贡献类型与关联

- [ ] 知识提案（新增 / 补充 / 合并 / 拆分；关联 Proposal Issue：）
- [ ] 知识纠错（修正 / 补充反例 / 退役；关联 Correction Issue：）
- [ ] 治理规则 / Schema / Registry / lint / 历史事件工具
- [ ] 脚本、测试、安装、文档或配方

## 变更说明

- 问题与目标：
- 改动文件与范围（保持最小、不混入无关文件）：
- 处理决定（create/update/merge/split/deprecate/defer）或工具行为变化：
- 影响、剩余限制与回退方式：

## 证据与审核

- 来源（固定 revision/路径/行段，或本地材料 `sources/evidence/...` / `evidence/...` 相对路径及角色）：
- claim scope 与失效边界：
- 是否涉及 stable：
  - [ ] 否（保持 draft 或仅工具/文档变更）
  - [ ] 是：维护者已复核来源、scope、证据与 stable 门禁，并在 PR 中确认修改 `status`；不再生成逐卡审核事件
  - [ ] `verified` 省略（默认）或仅记录真实复核人或过程与时间；未伪造人类身份
- [ ] 若涉及 local_only：保留 `local_only` 与来源许可元数据（未删除）；如 stable，非 migration claim 有 first-party 证据
- 复核说明（在 PR 中记录复核结论）：
  - 维护者/复核过程、核对来源与结论边界：

## 检查与日志

- [ ] `python3 scripts/knowledge_lint.py --json` 通过
- [ ] `python3 scripts/knowledge_ingest.py sync-indexes --check --json` 通过
- [ ] `python3 scripts/knowledge_index.py build --json` 如涉及检索
- [ ] `bash check.sh` 通过（提交前；如需本地全量 `bash check.sh --full`）
- [ ] 导航/链接按需更新；实质修改已按天记录 `logs/YYYY-MM-DD.md`（排版修订可不记）
- [ ] 未提交密钥、令牌、私有绝对路径、原始 Trace 或可重建 artifacts

## 评审重点

请评审者重点核对：来源是否支持正文、scope/反例是否越界、stable 门禁（migration-only/gaps/local_only/tags/experimental 观测与原始哈希）是否满足、`status` 是否由维护者在 PR 中确认、日志是否按天记录。
