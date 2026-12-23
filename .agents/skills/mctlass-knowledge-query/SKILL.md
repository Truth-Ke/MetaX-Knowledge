---
name: mctlass-knowledge-query
description: 查询 MCTlass/mcTlassEx API 契约、SDK 边界、模板实例与 consumer 定位。
---

# MCTlass Knowledge Query

## 触发例
- 问 MCTlassEx contiguous/masked grouped GEMM、layout/dtype/threadblock 形状、SDK 与 public header 差异。
- 需要区分 SGLang wrapper 行为与 MCTlass SDK 保证，或按 SDK 版本过滤 claim。
- 分别核对 MCTlassEx 接口和 Base 布局约束，再设计对照实验。[算子优化检索示例](../knowledge-query/references/kernel-optimization-workflow.md)

## 调用命令
```bash
# 默认查询 stable
python3 .metax-knowledge/bin/knowledge_query.py search --domain kernel --technology mctlass --json
python3 .metax-knowledge/bin/knowledge_query.py search --operator scaled-gemm-w8a8 --contract layout=TNT --json
python3 .metax-knowledge/bin/knowledge_query.py read kernel/mctlass/apis/mctlass-ex-masked-grouped-gemm --json

# 显式 SDK scope（同一 claim 约束）
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root <repo> search \
  --query "mctlass" --platform c500 --scope-json '{"sdk":"3.8.2.6"}' --json

# 可选草稿补搜：仅明确需要 draft 时显式 --status draft
python3 .metax-knowledge/bin/knowledge_query.py search --domain kernel --technology mctlass --status draft --json
```
默认只查 `stable`，不强制 draft；`--status draft` 为显式 opt-in。`--scope-file/--scope-json` 支持 MetaX branch/framework/sdk/platforms 且要求同一 claim 同时满足；不支持的维度会明确报错。

## 首搜偏题时
符号记不全时分查类名和成员名，如 device::Gemm 与 can_implement。再回到同一特化核对签名、布局和返回路径。 参见[同范围改写与分解查询](../knowledge-query/references/query-refinement.md)。

## 步骤与证据顺序
1. 先定位 API 卡（`--domain kernel --technology mctlass` 或 operator/contract 过滤）。
2. 读 constraints、public_api、source_paths 与旧字段中的 SDK/public header 定位；核对版本/布局/dtype。
3. 跨层调用只引用明确 consumer 证据；同名 API 不自动等价于可替换/实际调用；M=0 等 wrapper 检查不等于 SDK 保证。
4. 无本地 SDK/头文件证据时停在接口层并列出缺口。

## 停止条件
- 只有同名符号、缺 SDK 版本/布局证据、或版本/平台未确认时停止替换结论。
- stable 零命中时不得静默以 draft 结果替代。

## 正例任务
- masked vs contiguous：按 contract 区分，列出待确认边界与来源；按 SDK scope 过滤时核对同一 claim。

## 反例任务
- 把 `ContinuousGroupedGEMM` 在 SGLang 的 wrapper 语义当成 MCTlass SDK 内部保证；或把公开 header 行为套用到安装 SDK；或把 draft 当 stable。
