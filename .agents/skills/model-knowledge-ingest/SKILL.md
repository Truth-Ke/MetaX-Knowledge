---
name: model-knowledge-ingest
description: 贡献模式：整理模型级优化/部署草稿并保留环境、基线、观测缺口。
---

# Model Knowledge Ingest

## 触发例
- 新增/更新模型优化、部署 recipe 或模型能力卡。
- 需要记录模型 revision、并行拓扑、量化、KV、工作负载、基线、结果与限制。

## 调用命令
```bash
python3 .metax-knowledge/bin/knowledge_ingest.py plan --input <manifest.yaml> --out artifacts/plans/model --json
python3 .metax-knowledge/bin/knowledge_ingest.py apply --plan artifacts/plans/model --json
python3 .metax-knowledge/bin/knowledge_lint.py --path knowledge/inference/sglang/recipes/ --json
```

## 步骤与证据顺序
1. 记录模型/版本、框架、硬件、量化、TP/DP/EP/PP、KV、通信、并发与负载；缺项列 gaps。
2. 性能结论必须绑定同环境基线、shape/并发/预热/重复次数/精度与原始观测；未测保持 unmeasured/unknown。
3. 仅写 draft；`local_only` 是来源许可/访问标记，与正确性/status 独立，用于未授权/受限材料；stable/deprecated 由维护者在 PR 复核后修改 `status`，不生成逐卡审核事件。模型版本、并行/量化、硬件观测等复杂卡保持显式 claims、scope 与观测绑定，不套用极简声明。

## 停止条件
- 缺模型身份/部署条件/原始观测、跨模型套用收益、或试图自动发布 stable 时停止。

## 正例任务
- 新增模型 recipe 同时记录 scope、baseline、result、limitations 与 gaps。

## 反例任务
- 把其它模型/硬件的 speedup 写入本模型推荐；无观测却标 performance verified。
