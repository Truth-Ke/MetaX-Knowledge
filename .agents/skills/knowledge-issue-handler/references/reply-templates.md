# 回复草稿模板规则

每种分类产生不同结构的本地 Markdown 草稿，统一包含：分类、状态、未执行外部操作声明、问题材料、相关卡、来源缺口、建议动作、缺失材料（needs-info）。末尾固定注明“仅本地回复草稿；不发送、不评论、不关闭 Issue、不修改知识卡、logs/ 或历史审核事件”。

| 分类 | 专属段落/建议动作 |
|---|---|
| knowledge_error | 复现与证据/期望与实际 -> 回查固定来源准备 draft 更正，人工审核前不改卡不发布 |
| knowledge_gap | 缺口描述/场景 -> 用对应 Producer 固定来源建 draft（可 local_only），保留缺口，不能按卡数宣布覆盖 |
| tool_defect | 命令/错误输出/环境 -> 仓库工具流程复现、修复补回归测试并运行 `bash check.sh` |
| duplicate | 关联已有记录 -> 合并证据并保留重复引用，不重复建单 |
| stale | 版本/固定 pin -> 本地 version scan 生成复核任务，保留旧 pin 人工确认 |
| governance_suggestion | 建议范围 -> 治理评审与正反例；不绕过审核改变发布状态 |
| unknown / needs-info | 待分类或需要补充 `missing` 列表 -> 请求具体材料后重新 triage |

默认输出键：`classification`、`status` (`needs-info` / `draft-ready`)、`missing`、`related_cards`、`source_gaps`、`lint_findings`、`suggested_action`、`reply_draft`、`external_actions_performed: false`、`posting_allowed: false`、`auto_close: false`。
