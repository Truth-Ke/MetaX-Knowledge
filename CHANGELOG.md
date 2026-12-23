# 变更日志

## 2026-12-18 最终交付

- **默认 stable 与动态状态**：普通查询默认只返回经独立审核的 `stable` 知识；`--status draft` 仅作为显式草稿补搜并标注生命周期。文档不再假设全库只有 draft 或写死状态数量，实际分布由 `discover` 动态读取（原迁移卡逐张复核、新卡同流程，状态会持续变化）。
- **逐卡独立审核**：固定源码推理卡由 `process:codex-source-review` 逐卡核对固定提交、文件哈希与行段后 `approve`；C500 观测卡由 `process:codex-evidence-review` 核对观测、复现脚本与原始输出哈希后 `approve`，最终事件以 `local-only` 理由记录内部受限使用。审核事件追加到 `logs/reviews/`，`status` 与可选 `verified` 分离，未经审核内容保持 draft。
- **C500 实机观测（2026-12-18）**：单张 C500 GPU 0 的固定环境完成 mcoplib `rms_norm` BF16 3 形状、`rotary_embedding` BF16 3 配置、SGLang 采样 renorm 核 5 个设备用例（3+3+5 GPU），以及 `SamplingParams` 37 个 CPU/Python-only 用例；证据在 `sources/evidence/` 与 `sources/observations/`，三张观测卡为 stable + `local_only: true`。
- **中文导航与文档**：README、交接、发布回退、许可清单、配方与交付日志刷新；说明中文导航、证据等级、审核与 `verified` 独立、贡献治理、Skills 安装与卸载，统一使用 cannbot-knowledge 风格的安装与查询入口。
- **来源标记**：`local_only` 是来源许可/访问元数据标记（stable 与 draft 均可），未知权利或受限来源保留标注；stable / 对外发布 / 真实客户端矩阵等外部动作与本地检查分开记录。
- **工具与验证**：混合状态查询与 stable 检索评估、Codex/Claude 安装器（consumer/contributor、兼容 CLI、卸载恢复）、独立副本与安装器测试、对账报告更新；外部旧仓依赖检查在缺件时显式 `blocked`。

## 此前里程碑（摘要）

- **2026-12-17 固定与迁移**：只读基线清单、OKF v0.2 治理 Schema、查询索引与 CLI、来源恢复与固定 snapshot、旧 Wiki 批量迁移与初始旧题诊断、受保护草稿与对象/边对账。
- **2026-12-18 持续维护与消费**：Producer 规则与源码/模型 Trace（脱敏、聚类、证据包、复核队列、发布拦截）、本地只读 Issue 分诊、离线版本扫描、查询与贡献 Skills、安装器兼容层、检索审计、正反图与 API/operator 候选导出、依赖锁与离线检查入口。

现行维护流程见 [维护指南](docs/handover.md)。
