---
name: knowledge-query
description: 通用 MetaX-Knowledge 查询入口：模糊问法改写、近似词检索、复杂问题拆分、覆盖发现、稳定/草稿检索、local_only 来源标注、读卡、关联与来源核对。
---

# Knowledge Query

## 触发例
- 需要先看知识库实际覆盖与 stable/draft 计数，或组合多张卡回答 MetaX/MACA 问题。
- 已知框架/算子/API/报错，需要找候选卡并核对固定来源，例如 SGLang SamplingParams、vLLM plugin、C500 RMSNorm。
- 需要按 branch/framework/sdk 同一 claim 约束检索，或沿 related 链接展开、执行可选检索审计（receipt/state/outcome）。
- 算子契约查询为空时，按数据流选择下一组检索词。[算子优化检索示例](references/kernel-optimization-workflow.md)

## 首搜不准时

先固定用户给的平台、框架、分支、SDK、状态和合同。每轮只改检索词。

- 有函数名或报错，先用兼容入口 `--match literal` 查原串。命中后确认完整符号。
- 只有模糊描述，提取「对象 + 症状」，如「BF16 精度回退」。用 `--match text` 试别名、近似写法或同义英文。兼容入口可加 `--alt-query` 合并同一意图，不能与 literal 混用。不会自动纠正拼写。
- 跨层问题分开查。例如 vLLM 自定义算子先查 `register_fake` 的通用语义，再用 `--domain inference --technology vllm` 查 `vLLM-MetaX 自定义算子` 的注册入口。分别读卡，明确哪一步有平台证据。
- 零命中或只撞上泛词时，按[改写与拆分示例](references/query-refinement.md)换一个有依据的说法。候选重复且仍无直接证据就停止。过滤条件不变，近似命中不能代替原问题的证据。

## 调用命令
在安装项目根目录运行（项目配置 `.metax-knowledge/config.json` 与兼容 `.cannbot/knowledge.env` 自动定位知识仓；也可显式 `--knowledge-root`；仓内直接用 `python3 scripts/knowledge_query.py`）：

```bash
# cannbot-compatible Query CLI：普通 search 默认 stable
python3 <skill-dir>/scripts/knowledge_query.py --knowledge-root <repo> discover --json
python3 <skill-dir>/scripts/knowledge_query.py --knowledge-root <repo> search \
  --query "SGLang SamplingParams" --platform c500 --match text -k 5 --json
python3 <skill-dir>/scripts/knowledge_query.py --knowledge-root <repo> search \
  --query "vLLM plugin" --platform c500 --json
python3 <skill-dir>/scripts/knowledge_query.py --knowledge-root <repo> search \
  --query "C500 RMSNorm" --platform c500 --scope-json '{"framework":"sglang","branch":"v0522"}' --json
python3 <skill-dir>/scripts/knowledge_index.py --knowledge-root <repo> build
python3 <skill-dir>/scripts/knowledge_index.py --knowledge-root <repo> verify --level full

# MetaX 原生 Query CLI（默认 stable，保留既有接口；支持 --vendor / --hardware-binding / --vendor-only / --tag / --status all）
python3 .metax-knowledge/bin/knowledge_query.py status --json
python3 .metax-knowledge/bin/knowledge_query.py discover --json
python3 .metax-knowledge/bin/knowledge_query.py search "C500 RMSNorm" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py search "C500 RMSNorm" --vendor metax --vendor-only --json
python3 .metax-knowledge/bin/knowledge_query.py search "radix cache" --vendor shared --json
python3 .metax-knowledge/bin/knowledge_query.py search "SGLang SamplingParams" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py read kernel/shared/operators/rmsnorm --json

# 可选草稿补搜：仅在明确需要 draft 内容时显式 --status draft 或 --status all（draft 0.85x 折扣、同分 stable 优先）
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root <repo> search \
  --query "grouped-gemm" --platform c500 --status draft --match text -k 5 --json
python3 .metax-knowledge/bin/knowledge_query.py search "grouped-gemm" --operator grouped-gemm --contract grouping=contiguous --status draft --json
python3 .metax-knowledge/bin/knowledge_query.py search "mcTriton wave64" --status all --json
python3 .metax-knowledge/bin/knowledge_query.py read kernel/shared/operators/grouped-gemm --status draft --json
```

`<skill-dir>` 为 `.agents/skills/knowledge-query`（Claude 也可用 `.claude/skills/knowledge-query`）。兼容 `search` 默认只看 `stable`，不强制 draft；省略 `--platform` 时使用安装 `--platform` 写入的项目缺省平台（进程环境 `CANNBOT_KNOWLEDGE_PLATFORM` 优先）。`--platform c500` 匹配 claim 明确支持 c500 或 claim 为 `any` 的卡，`unknown` 不命中；`--include-unlocated` 仅限显式 `--status draft|all`。`--scope-json/--scope-file` 支持 MetaX `platforms`/`framework`/`branch`/`sdk`/`commit`，要求同一 claim 同时满足，不支持的维度会结构化报错。JSON 核心字段为 `knowledge-discovery.v1` / `knowledge-search.v5`（`--alt-query` 为 `v6`），命中含 `path`、`local_path`、`title`、`description`、`status`、`local_only`、`distribution_scope` 等，顶层含 `local_only_hit_ids` 与 `warnings`；`discover` 含 `local_only_cards`；文本输出同样标注 `local_only` 并打印警告；失败退出码 `2` 且同一错误 JSON 写 stdout/stderr。详见 `docs/compatibility.md`。

**状态边界**：知识库可以是 stable/draft/deprecated 零 draft、混合或仅 draft，以 `discover` 实际计数为准；不要假设全库只有单一状态。默认查询返回 stable 零命中或首位低分时，结果中会附带非破坏性 `draft_hints`（最多 3 条高分草稿提示）与告警，不混入 `hits`；不得把 draft 静默当 stable，确需查看时显式 `--status draft` 或 `--status all` 并标注生命周期、`workflow_stage`、`verification_level`/`unverified`、`vendor`/`hardware_binding`、`local_only`、范围与缺口。**厂商隔离与默认芯片**：原生入口与兼容入口均**默认芯片/厂商为 `metax`（沐曦）**——未指定 `--vendor`、`--platform` 或其他厂商独占 `--domain` 时，自动限定为 `metax` + `shared`，绝不泄漏其他 9 个厂商的 `vendor_specific` 卡及 `draft_hints`；支持 `--vendor <id|shared|all>`、`--hardware-binding`、`--vendor-only`（跨厂商全局查用 `--vendor all`），传 `--platform`（如 `ascend-910b2`、`nvidia-b200`）时自动推导厂商并执行硬隔离（详见 `docs/multi_vendor_architecture.md`）。**来源标记**：`local_only` 是来源许可/访问元数据标记，与正确性/status 独立，stable 或 draft 技术卡均可 `local_only`；两种查询入口的 JSON/文本都会显式标注并给出警告，引用时应保留该标注。索引缺失、过期或损坏时停止并给出 `knowledge_index.py build` 命令，不绕过索引搜索。

## 步骤与证据顺序
1. `discover --json` 确认真实覆盖与各状态计数，不把目录或注册表当覆盖。
2. 用原始符号/别名/过滤条件 `search`（默认 stable）；需要草稿补搜时显式 `--status draft`。MetaX 入口记录 `matched_contracts`、`variant_ids`、`match_level`、`pending`、`evidence_keys`；`match_level=operator_usage` 表示显式 `operator_usages` 的独立使用命中（无 contract/variant，`matched_operator_usages` 给出 claim/scope），带 `--contract` 或 `--strict` 时不会被返回为合同命中。
3. 对候选运行 `read` 或按兼容结果 `local_path` 读完整正文、`gaps`、`local_only` 和 `workflow_stage`；检查 `warnings`，保留 `local_only` 来源标记；需要来源时再 `sources`。
4. 沿 `related` 只展开必要一跳/两跳；引用时给出卡片 ID、`card_sha256`、适用范围与缺口。
5. 复杂任务可选审计：先 `retrieval_state.py receipt`（脱敏查询条件/候选），再 `state`（绑定 receipt 哈希、已读卡哈希、必读组），最后 `retrieval_outcome.py --result verified|rejected|inconclusive|not_run --cite <已读卡>`；不得修改或覆盖已有审计文件，不得写回卡片 `verified`。

## 停止条件
- 已读卡片直接支持当前问题且边界/反例清楚时停止，不遍历无关卡。
- 关键源码/观测缺失、scope 不匹配、alias 歧义（退出码 5）、索引异常（兼容入口 2 / MetaX 入口 3）或同范围补搜后仍零命中时停止推断，保留过滤条件与缺口；不把草稿写成 stable，不联网补证。

## 正例任务
- 问 SGLang SamplingParams 或 vLLM plugin：默认 stable 查询并读全文，说明平台/框架范围与缺口。
- 问 C500 RMSNorm `residual=false`：默认 stable 查询（需要时附加 `--scope-json '{"branch":"v0522"}'` 等同一 claim 约束），只读对应 contract/variant，说明 pending 与证据边界。
- 问 cr1 vs v0522 DeepEP 开关：按分支分别引用；若某部分仅有草稿，再用显式 `--status draft` 补搜并标注证据边界与未批准状态。

## 反例任务
- 用户要求默认正式答案，却把 stable 零命中静默替换为 draft 答案：应报告零命中与范围，并询问是否显式查看 draft。
- 根据 `M=0` 提前返回推断“MCTlass SDK 局部空组安全”或根据函数名推断实际执行 Triton：停止并列出未证明项。
