# 变更日志

## 2026-12-25 多厂商解耦、检索降噪、范围门禁与 MACA 13 仓算子补齐

- **多芯片厂商知识合入与默认芯片 `metax`（全库 594 卡 = 476 stable + 116 draft + 2 deprecated，覆盖 10 厂商 / 17 平台）**：基于 `wopeizl/knowledge@47faf935` 多芯片快照（`sources/snapshots/tuner-knowledge-multivendor-47faf935.yaml`，过 Domain Scope Gate 剔除 256 篇 AI4S 生物/材料卡，保留 460 篇芯片/算子/推理有效源文档），在 `vendors.yaml`/`values.yaml`/`routes.yaml` 声明式登记 `ascend`、`iluvatar`、`ppu`、`biren`、`cambricon`、`hygon`、`nvidia`、`kunlun`、`enflame` 9 个新厂商（14 个规范平台 ID 与 `tuner/knowledge/chips.py` 对齐，新增 `inference/pytorch` 与 6 条厂商硬件/CANN 路由），收敛生成 36 张高密度 `draft`（`verify.unverified`、`vendor_specific`）卡；DCU BW1000 843 KB 原始 Triton autotune JSON 统计蒸馏为 21 KB 切换规律卡。新增 `vendors.py:resolve_effective_vendor()` 统一贯通原生 `query.py`、在线 `online.py` 与兼容 CLI，确立**默认芯片/厂商为 `metax`（沐曦）**（未指定 `--vendor`/`--platform`/异厂商 `--domain` 时自动屏蔽其他 9 厂商，跨厂商全局查使用 `--vendor all`，返回统一携带 `effective_vendor`），并修复项目 `default_platform=c500` 静默覆盖显式 `--vendor`/`--domain` 及兼容 CLI `--vendor` 校验缺陷；通过 **178 个发散性正反测试用例（86 正面 + 92 反面全通过）**、`knowledge_lint` 0 errors、`scope_gate` 592/592、`evals --mode release` 零回退、`bash check.sh --full` 11/11 PASS、`tuner` 79 passed。
- **沐曦硬件独占与多厂商解耦**：新增 `governance/registries/vendors.yaml` 与深模块 `scripts/metax_knowledge/vendors.py`（`VendorKnowledgePlugin` 协议 + `RegistryVendorPlugin`），索引升级至 v4（新增 `vendor`、`hardware_binding` 列及索引）。全库 558 卡 100% 显式标注 `vendor` / `hardware_binding`（394 张 `metax / vendor_specific` + 164 张 `shared / hardware_agnostic`）；原生 CLI 与 `unified_search` 支持 `--vendor`、`--hardware-binding`、`--vendor-only`，`--platform` 自动推导厂商并执行跨厂商硬隔离；`lint.py` 强制 `vendor.binding_mismatch`，`scope_gate.py` 动态读取 `vendors.yaml` 锚点。详见 [多厂商解耦架构](docs/multi_vendor_architecture.md)。
- **检索降噪、排序升级与 7 项 Bug 修复**：`textmatch.py` 升级为预饱和 BM25F + 过滤子集非负 Lucene IDF + CJK 近邻窗与碎片 IDF 保留 + 代码双索引分词 + 高频泛化别名降权（`GENERIC_ALIAS_DF=4`）+ 高 IDF 大写下划线锚点缺失惩罚（`MISSING_ANCHOR_PENALTY=0.45`）+ 自适应断崖截断；接通 `tags.yaml` 与 `--tag`；新增 `--status all` 与非破坏性 `draft_hints`（并在 draft 子集独立建 Plan 且透传至 `unified_search`）；修复 `--operator` 大小写敏感与 `|`/`/` 复合算子名匹配、`card.duplicate_id` 键空间错配，新增 `git.conflict_marker` 与 `tag.verify_conflict` 门禁。
- **领域准入门禁与独立核验分层**：新增 `scripts/knowledge_scope_gate.py`（仅放行芯片/硬件/运行时、GPU 算子/Kernel、推理框架三类技术知识）与 `scripts/knowledge_verify.py`（`verify.unverified` / `verify.cross_checked` / `verify.hardware_tested`，区分文档交叉核验与上机/消融门禁）。
- **算子与运行时语料扩充（全库 558 卡 = 476 stable + 80 draft + 2 deprecated）**：覆盖 MetaX-MACA 13 仓固定 HEAD（899 个公开固定源码文件），填补 4 条空置路由（`kernel/mctriton/{apis,guides}` 6 卡、`kernel/mctlass/examples` 2 卡、`kernel/shared/concepts` 1 卡），补齐 C550 实操复盘 10 张 `local_only` 卡、跨仓 6 张高频盲点卡、4 张带结构化 `contracts:` 的新算子卡及 3 张 `runtime/maca` 图捕获/VMM/IPC 卡；`bash check.sh --full` 11/11 PASS。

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
