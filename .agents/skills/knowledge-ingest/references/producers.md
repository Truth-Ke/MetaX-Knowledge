# 十类 Producer 规则

所有 Producer 只产出 `status: draft` 候选或待复核任务，不自动写 stable、不自动发帖/批准；stable/deprecated 由维护者在 PR 复核后修改 `status`。输入必须固定来源与版本；缺证据时保留 `gaps` / `pending` / `unknown`，不得补造。

| Producer | 输入 | 期望动作 | 拒绝样例 |
|---|---|---|---|
| kernel | 固定 KernelWiki 卡、contract/variant | 拆契约/变体，保留 pending 与未测 | 拼接不同 contract 能力 |
| mctlass | 固定源码/SDK、API 签名 | 区分 public header/SDK/wrapper | 同名 API 推断可替换 |
| mctriton | mctriton pin、平台/分支 | 记录 lowering/编译约束 | 把 CUDA Triton 行为套用 |
| maca | 芯片/环境/观测材料 | 区分声明、源码、实测 | 跨芯片外推指标 |
| framework | SGLang/vLLM pin 与参数链 | 参数→默认→覆写→后端→实际调用 | 分支范围靠正文猜测 |
| model | 模型 revision、量化、并行、KV、负载、基线 | 绑定环境与观测，缺口留未知 | 跨模型套用收益 |
| api | 固定符号/签名/layout/fallback | 分派/直接/混合调用逐层回查 | 只按名称判实际 kernel |
| version | old/new 本地快照或清单 | 离线差异 + 待复核任务 | 缺件时声称无变化 |
| trace | 本地脱敏前记录 | 脱敏、聚类、证据包、复核队列/回执、发布拦截 | 原始会话/密钥/路径入库 |
| runbook | 症状、触发、排除、根因证据、修复/回退 | 症状/步骤/退出条件/回退/反例 | 推测当根因、无回退 |

结构化规则见 [producers.yaml](producers.yaml)。专用入口：[VV](../../ops-knowledge-vv-ingest/SKILL.md) / [CV](../../ops-knowledge-cv-ingest/SKILL.md)、[ops trace](../../ops-knowledge-trace-ingest/SKILL.md)、[model trace](../../model-knowledge-trace-ingest/SKILL.md)、[version scan](version-scan.md)。
