---
name: knowledge-lint
description: 贡献模式：运行全库/单卡 lint 与导航检查，解释确定性错误。
---

# Knowledge Lint

## 触发例
- 新卡/改卡后需要检查 Schema、路径、来源、claim scope、链接、状态/门禁和导航。
- 需要只检查单卡/前缀或定位导航漂移。

## 调用命令
```bash
# cannbot-compatible lint CLI（--card / --sample / --strict-navigation / --json）
python3 <skill-dir>/scripts/knowledge_lint.py --knowledge-root <repo> --json
python3 <skill-dir>/scripts/knowledge_lint.py --knowledge-root <repo> --card knowledge/kernel/shared/operators/rmsnorm.md --json
python3 <skill-dir>/scripts/knowledge_lint.py --knowledge-root <repo> --sample 1 --json

# MetaX 原生接口
python3 .metax-knowledge/bin/knowledge_lint.py --json
python3 .metax-knowledge/bin/knowledge_lint.py --path knowledge/kernel/shared/operators/rmsnorm.md --json
python3 .metax-knowledge/bin/knowledge_ingest.py sync-indexes --check --json
python3 scripts/knowledge_scope_gate.py --json
```

兼容入口输出 `root`/`checked`/`findings`，当前 MetaX 规则错误按 `P0` 返回退出码 `1`；输入/根错误返回 `2`。原生 lint 同步覆盖领域范围门禁（`scope_gate.*`）、厂商绑定一致性（`vendor.binding_mismatch`）、验证标签互斥（`tag.verify_conflict`）、合并冲突标记（`git.conflict_marker`）与重复 ID（`card.duplicate_id`）。

## 步骤与证据顺序
1. 先跑全库 `--json`；单卡可用 `--path`，但提交前必须全库通过。
2. 按 `code/path/field/message/hint` 修复确定性错误；导航漂移用 `sync-indexes --json` 显式修复，不以手改摘要绕过。
3. 区分工具故障与内容发现；lint 不扫描历史审核事件，也不把工作树手写 `status` 当人审凭证；不要把 lint 通过当作技术结论已复核或维护者 PR 复核。

## 停止条件
- 存在 lint 错误、导航漂移、未处理 conflict 或索引不一致时停止提交/发布。

## 正例任务
- 修改来源或 scope 后 lint 检出来源 SHA/锚点错误并给出路径字段。

## 反例任务
- 把 lint 通过当成维护者 PR 复核或 stable 批准；通过修改导航生成块绕过检查。
