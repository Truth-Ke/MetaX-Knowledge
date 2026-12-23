---
name: sglang-knowledge-query
description: 查询 SGLang MACA 的能力、约束、recipes、runbooks 与分支范围。
---

# SGLang Knowledge Query

## 触发例
- 问 SGLang SamplingParams、MACA 环境变量、能力支持、PD/量化/MoE 分派、坑与部署配方。
- 需要区分 cr1 与 v0522、或旧 wiki 草稿/本地权限边界。

## 调用命令
```bash
# 默认查询 stable（示例：SGLang SamplingParams）
python3 .metax-knowledge/bin/knowledge_query.py search "SGLang SamplingParams" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py search --domain inference --technology sglang --json
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root <repo> search \
  --query "SGLang SamplingParams" --platform c500 --scope-json '{"framework":"sglang","branch":"v0522"}' --json
python3 .metax-knowledge/bin/knowledge_query.py read inference/sglang/runbooks/pitfall-pd-swa-mismatch --json

# 可选草稿补搜：仅在明确需要 draft 时显式 --status draft
python3 .metax-knowledge/bin/knowledge_query.py search "PD peer draft" --platform c500 --status draft --json
```
默认只查 `stable`，不强制 draft；稳定/草稿覆盖以 `discover` 实际计数为准。`--platform c500` 匹配 claim 明确支持 c500 或 `any` 的卡，`unknown` 不命中；`--scope-json/--scope-file` 在同一 claim 上约束 branch/framework/sdk 等 MetaX 维度，不支持维度会明确报错。

## 首搜偏题时
报错先查去掉地址后的稳定片段，再按子系统和参数名分查。比较两个分支时分别带各自的 scope，逐项核对差异。 参见[同范围改写与分解查询](../knowledge-query/references/query-refinement.md)。

## 步骤与证据顺序
1. 先看 `support_status`/`scope`/`platforms`/branch；未知 scope 不满足显式平台、分支或 SDK 过滤。分支/framework 条件建议用 `--scope-json/--scope-file`，要求同一 claim 同时满足。
2. 能力卡读 constraints/public_api/tests/source_paths；坑读 symptoms/steps/exit_criteria/rollback；recipe 读 scope/config/limitations。
3. 对 `local_only` 卡报告来源许可/访问未清（与 status/正确性独立，stable 或 draft 均可能）；对旧卡只把明确 scope 当过滤事实，正文提及仅作背景。
4. 区分声明、源码可读、实机观测；无部署包/profiler 停止实际执行断言。

## 停止条件
- 分支/平台 scope 不匹配、仅有旧 wiki 文本推断、或 `local_only` 来源许可/访问未清时停止发布/推荐。
- stable 零命中时不要静默改成 draft；需 draft 时显式补搜并标注生命周期。

## 正例任务
- 问 SGLang SamplingParams：默认 stable 查询并读全文，列出平台/分支范围与未决条件。
- 问 `SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT`：按 cr1/v0522 分开给证据；声明本身不证明路径使用。

## 反例任务
- 把 cr1 与 0522 互相当超集；把旧正文提到 0522 自动当 v0522 过滤命中；把 draft 当 stable。
