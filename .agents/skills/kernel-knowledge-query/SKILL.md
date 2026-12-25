---
name: kernel-knowledge-query
description: 按算子契约（operator/contract/variant）查询算子知识、契约与源码边界。
---

# Kernel Knowledge Query

## 触发例
- 问某算子/contract 的 match 条件、pending、variant 选择或未测/未验证状态。
- 需要区分 grouped-gemm contiguous/masked、C500 RMSNorm plain/fused-add、layout/dtype。
- 需要按 MetaX 分支/framework/SDK 约束核对同一 claim 的适用范围。
- 核对实际分派，区分功能关闭、运行时回退和缺少观测。[算子优化检索示例](../knowledge-query/references/kernel-optimization-workflow.md)

## 调用命令
```bash
# 默认查询 stable（示例：C500 RMSNorm）
python3 .metax-knowledge/bin/knowledge_query.py search "C500 RMSNorm" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py search --operator rmsnorm --contract residual=false --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py read kernel/shared/operators/rmsnorm --json

# 可选中英双搜 / 显式 scope（同一 claim 约束）
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root <repo> search \
  --query "C500 RMSNorm" --platform c500 --scope-json '{"framework":"sglang","branch":"v0522"}' --json

# 可选草稿补搜：仅在明确需要 draft 时显式 --status draft 或 --status all（draft 0.85x 折扣）
python3 .metax-knowledge/bin/knowledge_query.py search --operator grouped-gemm --contract grouping=contiguous --contract dtype=int8 --platform c500 --status draft --json
python3 .metax-knowledge/bin/knowledge_query.py search "mcTriton wave64" --vendor metax --vendor-only --status all --json
```
默认只查 `stable`，不强制 draft；稳定/草稿覆盖以 `discover` 实际计数为准。`--platform c500` 自动推导 `vendor=metax` 并隔离异厂商 `vendor_specific` 卡，同时匹配 claim 明确支持 c500 或 `any` 的卡，`unknown` 不命中；`--operator` 大小写不敏感并支持 `|`/`/` 复合算子名拆分；原生入口支持 `--vendor`、`--hardware-binding`、`--vendor-only` 与 `--tag`。默认 `stable` 零命中/低分时附非破坏性 `draft_hints`；显式查草稿须传 `--status draft` 或 `--status all` 并标注 `verify.unverified`。

## 首搜偏题时
把算子名、布局和症状拆开查。例如先定位 grouped GEMM，再查 seg_indptr 和空组。保留原 contract，原语命中只提供线索。 参见[同范围改写与分解查询](../knowledge-query/references/query-refinement.md)。

## 步骤与证据顺序
1. 先按 `--operator` + 同一 contract 的 `--contract key=value` 查；不要拼接不同 contract/variant 的能力。需要平台/分支/SDK 边界时用 `--scope-json/--scope-file`，约束必须在同一 claim 内同时满足。
2. 读 `matched_contracts`、`variant_ids`、`match_level`（exact 仍可带 pending）、`pending`。
3. 读卡片 contracts/variants 的 `correctness`、`performance`、`selection` 与来源定位；区分 source-reported、unverified、unmeasured。
4. 只有证据支持时才说“已验证/推荐”；证据边界不足时给出 pending 与需补实验。

## 停止条件
- contract 命中但 variant 平台/dtype 不匹配、零命中、或 correctness/performance 未测时停止推荐。
- 不把 old `verified_at` 或迁移草稿当人工审核/实机结论。

## 正例任务
- C500 RMSNorm residual=false：默认 stable 查询只返回 `rmsnorm-textbook` 与适用 variant；说明 4 项 pending，不混入 fused-add/qk/backward。可选草稿补搜需显式 `--status draft`。

## 反例任务
- 用 `grouped-mcoplib-mctlass-int8` 推断所有 grouped-gemm variant 支持 int8/c600u；或把 unmeasured 当更快；或把 draft 默认混入 stable 答案。
