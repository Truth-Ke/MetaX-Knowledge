---
name: knowledge-ingest
description: 贡献模式：用 plan/apply 安全导入草稿、同步导航，并再生图/候选关系。
---

# Knowledge Ingest

## 触发例
- 从固定来源增补或更新知识卡，需要生成计划、候选补丁与导航。
- 需要重放迁移、验证人工编辑不被覆盖，或导出图与 API/operator 候选。
- 固定源码/SDK 变更后需要离线扫描并生成待复核任务队列。

## 调用命令
```bash
# cannbot-compatible ingest CLI（--knowledge-root；create 仅写 draft）
python3 <skill-dir>/scripts/knowledge_ingest.py --knowledge-root <repo> create \
  --path knowledge/inference/shared/guides/example.md --title "..." --description "..." \
  --tag example --platform c500 --body-file <body.md> --dry-run
python3 <skill-dir>/scripts/knowledge_ingest.py --knowledge-root <repo> sync-indexes --check
python3 <skill-dir>/scripts/knowledge_ingest.py --knowledge-root <repo> sync-indexes
python3 <skill-dir>/scripts/knowledge_ingest.py --knowledge-root <repo> build-graph

# MetaX 原生接口
python3 .metax-knowledge/bin/knowledge_ingest.py plan --input "$MANIFEST" --out artifacts/plans/check --json
python3 .metax-knowledge/bin/knowledge_ingest.py apply --plan artifacts/plans/check --json
python3 .metax-knowledge/bin/knowledge_ingest.py sync-indexes --check --json
python3 .metax-knowledge/bin/knowledge_ingest.py sync-indexes --json
python3 .agents/skills/knowledge-ingest/scripts/knowledge_graph.py --json --out artifacts/graph/knowledge-graph.json
python3 .agents/skills/knowledge-ingest/scripts/api_operator_links.py --json
python3 .agents/skills/knowledge-ingest/scripts/version_scan.py --old <old-snapshot-or-manifest> --new <new-manifest> --out artifacts/scan/report.json --queue artifacts/scan/queue.json --json
```

兼容 `create` 只支持 `draft`，不写卡片 `verified`/`cann_versions`；stable/deprecated 由维护者在 PR 复核后修改 `status`，不再生成逐卡审核事件；`sync-indexes --check` 发现过期导航返回 `1`，索引检查通过返回 `0`。
（Claude 项目把 `.agents/skills` 换成 `.claude/skills`；显式 `--knowledge-root` 可覆盖项目配置。）

## 单范围简单草稿

普通 Concept 或 Guide 的结论共用一个适用范围时，可给 create 加 `--doc-claim`。作者只填基本字段、范围一次（`--platform` 或 `--scope-file`）、来源和正文；工具生成最小 `claims` 草稿并打印到 stderr 供核对，生成卡不重复写可选的顶层 `scope`。未指定平台时保留 `unknown`。

- 单一 `--source`：保持原行为，claim 证据自动为 `source-1`。
- 多个 `--source`：必须显式给 `--doc-claim-evidence`，用 1-based 来源序号（逗号分隔或重复选项），如 `--doc-claim-evidence 1,2`；不默认把所有来源当证据，也不用重复写来源路径。

```bash
python3 .agents/skills/knowledge-ingest/scripts/knowledge_ingest.py create \
  --path knowledge/inference/shared/concepts/example.md \
  --title "示例概念" --description "说明机制及适用条件" --tag task.lookup --tag topic.memory \
  --platform c500 --source "$SOURCE_1" --source "$SOURCE_2" \
  --doc-claim --doc-claim-evidence 1,2 \
  --body-file "$BODY_FILE" --dry-run
```

多分支/多范围、设备实测与实验、API 差异、算子契约仍需分别写出显式 claims/scope/contracts/variants 与对应证据，不套用 `--doc-claim`。

## 步骤与证据顺序
1. 先 `plan` 看 `counts`、`pending`、`lint_errors`、冲突；不要跳过冲突。
2. `apply` 前确认目标状态为 draft、无 verified；人工修改冲突时停止并保留本地文件。单范围的普通 Concept/Guide 可复用极简字段、明确 scope/sources 与正文；单来源 `--doc-claim` 沿用 `source-1`，多来源须用 `--doc-claim-evidence` 显式选择 1-based 来源序号；如工具生成最小 claims 草稿须展示给作者核对，缺 scope 保持 `unknown`，不猜 `any`/来源/实验/跨范围，多版本、观测、API 差异与算子契约保留显式声明。
3. 改卡后运行 `knowledge_lint.py --json` 与 `sync-indexes --check`；显式修复才写导航，最后重建索引。
4. 图只从同一 Markdown 链接源重算正反图；api_operator 输出仅为 `status: candidate`、`reviewed: false`，绝不能标已证调用边或自动写卡。
5. 保持原始基线/快照只读；未授权/受限来源标记 `local_only`（不因正确或 stable 解除）；固定提交/路径/行段与原始观测保留，不按零引用自动删除快照或观测，外部源码与可再生成物留在 `artifacts/`。
6. 十类 Producer（Kernel、MCTlass、mcTriton、MACA、Framework、Model、API、Version、Trace、Runbook）的输入/动作/拒绝样例见 `references/producers.yaml` 与 `references/producers.md`；变更扫描见 `references/version-scan.md`。Trace/Issue 保持仓内使用（`../ops-knowledge-trace-ingest/SKILL.md`、`../model-knowledge-trace-ingest/SKILL.md`、`../knowledge-issue-handler/SKILL.md`），不随安装器安装。

## 领域准入门禁（Domain Scope Gate）
MetaX-Knowledge **仅收录**三类技术知识，其余一律拒绝入库：
1. **芯片 / 硬件 / 运行时 / 工具链**：MetaX 芯片架构（C500/C550/C600-U、AP/PEU/VPG/Wave64/MMA/HBM/互联/编译目标）、MACA Runtime API、驱动与剖析/诊断工具链。
2. **算子 / Kernel**：算子流水、融合、分块、向量化、归约、数值精度契约、算子编程语言（MACA-C/mcTriton/TileLang/mctlass/mcoplib、CUDA→MACA 迁移）与微基准。
3. **推理框架 / 模型服务**：vLLM / SGLang / LMDeploy / LMCache / Mooncake 等推理框架的调度、KV Cache、量化、MoE、MTP、图捕获、PD/跨芯片 KV 传输、部署调优与排障。

**明确拒收**：Agent/Tuner 编排器内部实现（如 Hyperloom/GEAK/OneEvolve/AKH 轮次账本/sealed JSON/搜索预算）、通用 LLM 报告模板或 CI 测试状态机、无关 AI4S 物理领域/纯 CPU 通用算法/通用 Python 打包流程、无 MetaX 关联的独立非 MetaX 厂商汇编。

导入或修改卡片前可单独运行门禁检查（`create`、`promotion`、`knowledge_verify.py` 与 `knowledge_lint.py` 均已自动强制校验）：
```bash
python3 scripts/knowledge_scope_gate.py --file <draft.md> --json
python3 scripts/knowledge_scope_gate.py --json
```

## 停止条件
- 计划有 conflict、lint 错误、人工编辑被检测、stable 门禁 blocker 未清除、或来源权限/版本未固定时停止 apply/发布。

## 正例任务
- 批量迁移重放得到全部 `skip`；编辑某卡后 plan 报 `conflict`，apply 保持人工文本。

## 反例任务
- 用 ingest 直接写 `status: stable` 或 `verified`；把候选关系写成已证调用边；覆盖手工编辑；为复杂卡套用极简声明或猜 `any`。
