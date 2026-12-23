---
name: model-knowledge-query
description: 查询模型级优化、量化分派与性能观测。
---

# Model Knowledge Query

## 触发例
- 问 DeepSeek/Kimi/GLM 等模型的量化分派、并行取舍与性能基线。
- 需要核对模型 revision、TP/DP/EP/PP、KV、负载与基线是否齐全。
- 需要核对 SGLang SamplingParams 等模型侧参数与稳定卡适用范围。

## 调用命令
```bash
# 默认查询 stable
python3 .metax-knowledge/bin/knowledge_query.py search "SGLang SamplingParams" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py search "DeepSeek-V4 W4A8 W8A8 normal low_latency" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py read inference/sglang/guides/quantization --json

# 可选草稿补搜：仅明确需要 draft 时显式 --status draft
python3 .metax-knowledge/bin/knowledge_query.py search "GLM-5.3-flash" --status draft --json
```
默认只查 `stable`，不强制 draft；稳定卡覆盖以 `discover` 实际计数为准。草稿补搜需显式 `--status draft` 并标注生命周期。

## 首搜偏题时
按量化分派、并行策略和测量条件分开查，分别读实现和观测记录，避免把历史优化写成当前配置保证。 参见[同范围改写与分解查询](../knowledge-query/references/query-refinement.md)。

## 步骤与证据顺序
1. 明确模型/版本、框架、硬件、量化、并行与负载；缺项列出。`--platform` 只匹配 claim 明确支持或 `any` 的卡，`unknown` 不命中。
2. 读能力/recipe/optimization 卡；核实具体实现，不从其它模型外推收益。分支/framework/SDK 约束可用 `--scope-json/--scope-file`，同一 claim 同时满足。
3. 性能结论必须绑定环境、基线、shape/并发与观测；未测/无数据保持未知。

## 停止条件
- 模型不在覆盖内、缺模型 revision/部署环境、或只有通用机制无模型证据时停止推荐。
- stable 零命中时不要静默改成 draft；需 draft 证据时显式补搜并报告边界。

## 正例任务
- 问 SGLang SamplingParams：默认 stable 查询并读全文，列出框架/平台范围与缺口。
- 问量化权重加载路径时先查 stable；确需草稿再用 `--status draft` 并明确标注。

## 反例任务
- 把 DeepSeek 部署 recipe 直接套给 GLM/Kimi；按卡数宣布模型全覆盖；把 draft 当 stable。
