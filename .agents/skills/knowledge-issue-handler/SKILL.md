---
name: knowledge-issue-handler
description: 仓内只读 Issue 分诊：从本地文本生成分类、复现、相关卡、来源缺口、建议动作与回复草稿；材料不足标 needs-info，默认不发帖/不关单/不改卡。
---

# Knowledge Issue Handler（只读草稿）

本 Skill 保持仓内使用，不依赖 GitCode API，不执行任何外部发帖、评论、关闭或审核操作。

## 触发例
- 用户提交知识错误、覆盖缺口、重复、内容过期、工具缺陷或治理建议，需要本地分诊与回复草稿。
- 需要检查材料是否足以生成草稿（不足标 `needs-info`），或识别已有重复 Issue。

## 调用命令
```bash
python3 .agents/skills/knowledge-issue-handler/scripts/issue_triage.py \
  --text "卡片 kernel/shared/operators/rmsnorm 结论错误：来源 commit 不符" --json
python3 .agents/skills/knowledge-issue-handler/scripts/issue_triage.py \
  --input issue.json --existing prior-issues.jsonl --out artifacts/issues/draft.json --json
```
分类与材料要求见 [classification.md](references/classification.md)，草稿结构见 [reply-templates.md](references/reply-templates.md)。

## 步骤与证据顺序
1. 读取本地文本/JSON，脱敏密钥与本地路径；不联网。
2. 先与 `--existing` 已有记录比较签名识别重复；再按关键词分类 `knowledge_error`、`knowledge_gap`、`tool_defect`、`duplicate`、`stale`、`governance_suggestion`；无法判断为 `unknown`。
3. 检查该类必需材料（卡/证据/场景/命令/错误/版本/重复引用/建议范围）；缺失即 `status: needs-info` 并列出 `missing`。
4. 回查本地仓库相关卡、来源状态与 lint（只读）；生成该类型专用回复草稿、建议动作和来源缺口。
5. 输出 JSON/草稿文件只写调用者指定新路径；`external_actions_performed: false`、`posting_allowed: false`、`auto_close: false`。

## 停止条件
- 材料不足只能输出 needs-info 草稿；不猜测缺失证据、不自动发帖/评论/关单、不修改知识卡、logs/ 或历史审核事件、不把问题草稿当已复核 stable。
- 指定卡不存在或别名歧义时保留候选并标缺口。

## 正例任务
- 知识错误、覆盖缺口、工具缺陷分别产生不同分类与回复草稿；缺卡号/证据的输入标 needs-info。
- 相同文本/已有记录命中 duplicate，引用 `duplicate_of` 并建议合并证据。

## 反例任务
- 直接把分诊草稿发到外部平台或自动关闭 Issue；把材料不足的模糊描述当成已证知识错误；用回复草稿改卡。
