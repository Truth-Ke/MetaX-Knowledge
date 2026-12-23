---
name: vllm-knowledge-query
description: 查询 vLLM/SGLang 通用推理机制、差异与跨框架迁移知识。
---

# vLLM Knowledge Query

## 触发例
- 问 vLLM 与 SGLang 共同机制（通信、调度、KV、量化）、vLLM plugin、参数隔离或框架差异。
- 需要避免把 SGLang/MACA 分支配置套到 vLLM。

## 调用命令
```bash
# 默认查询 stable（示例：vLLM plugin）
python3 .metax-knowledge/bin/knowledge_query.py search "vLLM plugin" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py search "communication cost" --framework vllm --json
python3 .metax-knowledge/bin/knowledge_query.py search "vLLM SGLang" --domain inference --technology shared --json
python3 .metax-knowledge/bin/knowledge_query.py read inference/shared/concepts/communication-cost --json

# 可选草稿补搜：仅在明确需要 draft 时显式 --status draft
python3 .metax-knowledge/bin/knowledge_query.py search "vLLM SGLang" --domain inference --technology shared --status draft --json
```
默认只查 `stable`，不强制 draft。`--platform` 只匹配 claim 明确支持该平台或 claim 为 `any` 的卡，`unknown` 不命中；通用机制卡若平台未知不要伪造平台，使用 `--domain/--technology/--framework` 或显式 opt-in draft 查询并标注范围。

## 首搜偏题时
遇到框架与设备混在一起的问题，分查 torch.compile 的上游行为与 vLLM-MetaX 的插件入口，分别注明版本和来源。 参见[同范围改写与分解查询](../knowledge-query/references/query-refinement.md)。

## 步骤与证据顺序
1. 用 `--framework vllm` 或 `--domain inference --technology shared` 找通用概念/指南；需要同一 claim 的分支/framework/SDK 约束时用 `--scope-json/--scope-file`。
2. 读正文 Implementation/Comparison/Config 章节，核对 source pins 与适用框架；旧 wiki 来源可能为 undefined license 的 `local_only` 卡（stable 或 draft 均可能），查询输出会显式标注并提示。
3. 跨框架差异用 SGLang/MACA 专门卡交叉核对，参数与环境变量不可互套。

## 停止条件
- 只有 SGLang MACA 特定证据、无 vLLM 固定来源、或平台未知却要求硬件结论时停止推断。
- stable 零命中时不要静默以 draft 结果替代。

## 正例任务
- 问 vLLM plugin：默认 stable 查询并核对插件接口、平台与来源边界。
- 问 vLLM/SGLang 通信成本模型时列出共同概念卡与边界。

## 反例任务
- 把 vLLM 参数/SGLang 开关混合使用；把 generic 卡当已验证 c500 实机结论；把 draft 当 stable。
