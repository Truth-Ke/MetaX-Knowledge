# MetaX-Knowledge

MetaX / MACA 领域知识库，面向 Codex 与 Claude（CLI + Skills）：把固定版本源码、文档、确定性推导与实机观测整理为 OKF v0.2 Markdown 知识卡。安装、项目配置与检索入口对齐 cannbot-knowledge；离线运行，普通安装、查询和源码/概念类结论不需要 GPU 或网络。

## 快速开始

前置：Python 3.10+、PyYAML 6.0.1（见 [`requirements.lock`](requirements.lock)）、已有本地知识仓与目标项目目录。只有设备/性能结论需要对应实机观测，其余使用不要求硬件。

在知识仓根目录安装到项目（项目路径可含空格；`consumer` 安装查询 Skill，`contributor` 追加贡献 Skill）：

```bash
bash install.sh claude /path/to/project consumer
bash install.sh codex  /path/to/project contributor
bash install.sh claude /path/to/project consumer --platform c500   # 写入普通检索缺省平台
```

进入项目后，可直接在 Agent 中让 `knowledge-query` 检索，或使用等价 CLI：

```bash
cd /path/to/project
source .cannbot/knowledge.env

# cannbot-knowledge 兼容入口：普通 search 默认 stable
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py \
  --knowledge-root "$CANNBOT_KNOWLEDGE_ROOT" discover --json
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py \
  --knowledge-root "$CANNBOT_KNOWLEDGE_ROOT" search \
  --query "SGLang SamplingParams" --platform c500 --json

# MetaX 原生 CLI：由项目配置自动定位知识仓
python3 .metax-knowledge/bin/knowledge_query.py discover --json
python3 .metax-knowledge/bin/knowledge_query.py search "C500 RMSNorm" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py search "C500 RMSNorm" --vendor metax --vendor-only --json
python3 .metax-knowledge/bin/knowledge_query.py search "radix cache" --vendor shared --json
python3 .metax-knowledge/bin/knowledge_query.py search "mcTriton wave64" --status all --json
python3 .metax-knowledge/bin/knowledge_query.py read <card-id> --json
```

Agent 提示示例：

> 使用 `knowledge-query` 查看当前知识库覆盖，并查询 c500 上 SGLang SamplingParams 的归一化与校验范围；请阅读全文并给出卡片 ID、适用范围与未决条件。

- 查询根优先级：显式 `--knowledge-root` > 项目 `.metax-knowledge/config.json` > `METAX_KNOWLEDGE_ROOT` > 脚本所在仓根；兼容入口还支持 `CANNBOT_KNOWLEDGE_ROOT` 与祖先目录的 `.cannbot/knowledge.env`。
- 索引缺失或过期时先构建：`python3 scripts/knowledge_index.py build --json`（兼容入口：`.agents/skills/knowledge-query/scripts/knowledge_index.py --knowledge-root "$CANNBOT_KNOWLEDGE_ROOT" build --json`）。卸载：`bash install.sh claude /path/to/project --uninstall`。
- 完整参数、产物、冲突与卸载行为见 [安装与使用](docs/installation.md)；与 cannbot-knowledge 的差异见 [兼容性说明](docs/compatibility.md)。

## 默认 stable 与复核

- 普通 `search` 默认只返回 `status: stable` 的知识。知识库允许 stable / draft / deprecated 混合存在，实际数量与分布以 `discover --json` 为准（兼容入口返回全部 `statuses`；MetaX 入口按 `--status` 视图计数）；不要写死卡数或假设全库只有一种状态。
- 生命周期由 `status` 决定，`workflow_stage` 与 `status` 一致，没有独立 `review` 状态：新卡默认 `draft`；作者提交 PR，维护者复核来源、scope、证据与 stable 门禁后，在 PR 中把 `status` 改为 `stable` 并合并，PR 历史即复核记录。不再逐卡生成 `submit`/`approve`/`reject`/`retire` 事件；旧 `scripts/knowledge_review.py` 写命令已退役，会非零退出并提示 PR 流程；历史 `logs/reviews/` 事件只读、不参与加载或门禁。
- `verified` 与 `status` 相互独立且可选：如存在只记录真实复核人或过程与时间（如 `process:codex-source-review` 或实际 `human:<id>`），无真实记录就省略，不得伪造。
- 需要尚未复核的草稿线索时显式加 `--status draft`（或 `--status all` 返回 `stable + draft`，排除 `deprecated`，同分 `stable` 优先并对 `draft` 施加 `0.85×` 折扣），并在回答中标注生命周期、`workflow_stage`、`verification_level` 与未决条件；默认 `stable` 视图在零命中或首位低分时仅通过非破坏性 `draft_hints` 字段给出最多 3 条草稿提示，不混入 `hits`。
- 核验分层标签：`verify.unverified` / `verify.cross_checked` / `verify.hardware_tested`（单卡互斥，`tag.verify_conflict` 门禁校验）。新卡默认带 `verify.unverified`；独立核验入口见 `scripts/knowledge_verify.py`，领域准入门禁见 `scripts/knowledge_scope_gate.py`。
- **默认芯片为 `metax`（沐曦）与多厂商解耦**：每张卡在 frontmatter 显式声明 `vendor`（已登记 10 个芯片厂商：`metax`、`ascend`、`iluvatar`、`ppu`、`biren`、`cambricon`、`hygon`、`nvidia`、`kunlun`、`enflame`，或跨芯片 `shared`）与 `hardware_binding`（`vendor_specific` / `hardware_agnostic`），厂商平台、独占域/技术与门禁锚点统一登记在 [`governance/registries/vendors.yaml`](governance/registries/vendors.yaml)（由 [`scripts/metax_knowledge/vendors.py`](scripts/metax_knowledge/vendors.py) 提供 `VendorKnowledgePlugin` 与 `resolve_effective_vendor`）。原生与兼容查询均**默认绑定 `metax`（沐曦）+ `shared`**（未传 `--vendor`/`--platform` 或异厂商 `--domain` 时绝不泄漏其他 9 厂商的 `vendor_specific` 卡或 `draft_hints`）；查询其他芯片请传 `--platform <chip>`、`--vendor <id>` 或独占 `--domain <vendor>`，跨厂商全局检索请显式传 `--vendor all`；结果统一携带 `effective_vendor`。详见 [多厂商解耦架构](docs/multi_vendor_architecture.md)。
- `local_only` 是来源许可/访问元数据标记，不是正确性缺陷或草稿标志：stable 与 draft 都可 `local_only`；查询 JSON/文本会标注 `local_only`。
- 实质修改按天记录在 `logs/YYYY-MM-DD.md`（改动、影响范围与验证结果）；排版修订不要求日志，查询临时记录写入 `artifacts/`。

## 知识导航

[`knowledge/index.md`](knowledge/index.md) 是中文入口，按“领域 → 技术栈 → Profile → 主题”组织（领域包括推理、内核开发、沐曦平台、MACA 运行时，覆盖 `kernel/mctriton/{apis,guides}`、`kernel/mctlass/{apis,guides,examples}`、`kernel/shared/{concepts,operators,optimizations,guides,runbooks,examples,interoperability}` 与 `runtime/maca/{apis,guides,examples}`）。每个目录的 `index.md` 由导航生成器维护，包含中文导语、状态视图、主题分组与稳定版速查；stable / draft 分区展示，计数动态计算。新卡与新目录会被自动发现；需要正式中文标题、导语或主题归类时，在 `governance/registries/navigation.yaml` 登记后运行：

```bash
python3 scripts/navigation.py
python3 scripts/knowledge_ingest.py sync-indexes --check --json
```

不要手改 `BEGIN/END MANAGED NAVIGATION` 与 `BEGIN/END GENERATED INDEX` 标记内的内容；维护细节与限制见 [知识导航维护](docs/navigation.md)。

## 证据等级与引用

| 层级 | 含义 | 示例 |
|---|---|---|
| 固定来源 | claim 绑定固定 snapshot / commit、path 与行段，并声明 `scope`（平台、框架、分支、sdk、commit） | 源码复核的推理卡、API 与概念卡 |
| 确定性推导 | 纯 CPU 算术或边界脚本核对公式、索引与阈值方向，不产生硬件性能结论 | `sources/evidence/general/`、`sources/evidence/serving/` |
| 实机观测 | `sources/observations/` + 复现脚本 + 原始输出哈希；实验性 stable 需匹配 scope 的完整观测 | 下方 C500 观测卡 |
| 复核与状态 | 维护者 PR 复核历史、`status` 与可选真实 `verified`；历史审核事件只读 | stable 卡；复核不代表上机通过 |

- 文档、代码与通用概念不要求硬件观测；只有 experimental / 实验 claim 的 stable 需要匹配 scope 的完整观测与可核验原始哈希。
- 先 `discover` 看真实覆盖，再 `search` 找候选，随后 `read` 全文（或按结果的 `local_path` 读取），核对 `claims`、`sources`、`gaps`、`local_only`、`status` 与 `workflow_stage`；不要仅凭标题或搜索摘要作答。
- 引用只给实际读过的卡，标明卡片 ID、`status`、`local_only`、适用范围与未决条件。缺证据、scope 不匹配、alias 歧义（退出码 5）、索引异常（MetaX 入口退出码 3，兼容入口 2）时停止推断。

## C500 实机观测（2026-12-18）

在单张空闲 MetaX C500（GPU 0，65536 MiB）的现有容器内完成，未安装/下载或写持久文件；GPU 设备用例共 **3 + 3 + 5**，另加 **37** 个 CPU 用例：

| 范围 | 执行上下文 | 用例 | 结果 | 卡片 |
|---|---|---|---|---|
| `mcoplib.op.rms_norm` BF16 | C500 GPU 0 | 3 个形状 `[1,4096]`、`[4,4096]`、`[3,3584]` | 3/3 通过 | [rmsnorm](knowledge/metax/maca/guides/observations/c500-mcoplib-rmsnorm-bf16.md) |
| `mcoplib.op.rotary_embedding` BF16 packed QKV | C500 GPU 0 | 3 组配置（NeoX rotate-half，FP32 cos/sin） | 3/3 通过 | [rope](knowledge/metax/maca/guides/observations/c500-mcoplib-rope-bf16.md) |
| `sglang.kernels.ops.sampling` 的 `top_p_renorm_probs` / `top_k_renorm_probs` | C500 `cuda:0` + CPU FP32 参考 | 5 组输入（float32 `[3,16]`，seed `20261218`） | 5/5 通过 | [sampling](knowledge/metax/maca/guides/observations/c500-sglang-sampling-params-op.md) |
| `SamplingParams` 构造与校验 | CPU/Python-only（无 torch tensor、无设备核） | 37 个用例（greedy、无效 `top_p`/limits 等） | 37/37 通过 | 同上 |

固定环境：MetaX C500 GPU 0；KMD 2.15.9、mx-smi 3.100.0、MACA 3.10.1.11、BIOS 1.25.1.0、mxcc 1.0.0 (a4e493749b)、Python 3.12.11、torch 2.10.0+metax3.10.1.3；`mcoplib 0.4.13+g7419a0a.maca3.9.0.31.torch2.10`（`op.so` SHA256 `e645d538015ca6f108f4ae52c90b1d32dbbaa7d3d808ae82bdbc2aadb0641e23`）；`SGLang 0.5.19+512ddff883.maca3.10.1.13`、`sglang_kernel 0.4.6.post1+maca3.10.1.13.torch2.10.0`、`flashinfer 0.2.6+metax3.10.1.3torch2.10`；seed `20261218`。

- 证据：[mcoplib RMSNorm/RoPE README](sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/README.md)（`repro.py`、`raw-output.txt`）、[SGLang sampling README](sources/evidence/c500-sglang-sampling-20261218/README.md)（两个 repro 脚本、`raw-output.txt`）；结构化观测见 [`obs-c500-mcoplib-rmsnorm-rope-20261218.yaml`](sources/observations/obs-c500-mcoplib-rmsnorm-rope-20261218.yaml) 与 [`obs-c500-sglang-sampling-20261218.yaml`](sources/observations/obs-c500-sglang-sampling-20261218.yaml)。
- 边界：仅绑定记录的二进制 SHA256 与精确输入/配置；wheel 只报告短提交，完整 40 位源码提交未知；不覆盖 C550/C600U、其他形状/dtype、残差/fused-add、服务器/KV cache 或性能结论。三张卡片为 `status: stable` 且 `local_only: true`（来源许可/访问元数据受限或未知）。
- 查询与复现（复现命令要求记录中的硬件与安装环境，不是使用知识库的前置条件）：

```bash
python3 .metax-knowledge/bin/knowledge_query.py search "C500 RMSNorm" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py search "SGLang SamplingParams" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py read metax/maca/guides/observations/c500-mcoplib-rmsnorm-bf16 --json

CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 python3 - < sources/evidence/c500-mcoplib-rmsnorm-rope-20261218/repro.py
CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 python3 - < sources/evidence/c500-sglang-sampling-20261218/repro_sampling_params_cpu.py
CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 python3 - < sources/evidence/c500-sglang-sampling-20261218/repro_sampling_op_device.py
```

## 安装内容、Skills 与工作流

| 模式 | 安装的 Skills |
|---|---|
| `consumer`（默认） | 8 个查询 Skill：`knowledge-query`、`kernel-knowledge-query`、`mctlass-knowledge-query`、`mctriton-knowledge-query`、`maca-knowledge-query`、`sglang-knowledge-query`、`vllm-knowledge-query`、`model-knowledge-query` |
| `contributor` | 追加 `knowledge-ingest`、`knowledge-lint`、`source-ingest`、`model-knowledge-ingest` |

- Codex 使用项目 `.agents/skills/`；Claude 使用 `.claude/skills/` 链接到同一份 `.agents/skills/` 定义。安装器同时写入项目 `.metax-knowledge/config.json`、兼容 `.cannbot/knowledge.env` 与 `AGENTS.md` / `CLAUDE.md` 托管说明段，不复制 `knowledge/` 正文；卸载保留用户改动、另一客户端与未托管冲突。
- 仓内专用 Skills（不随安装器安装）：`ops-knowledge-vv-ingest`、`ops-knowledge-cv-ingest`、`ops-knowledge-trace-ingest`、`model-knowledge-trace-ingest`、`trace-knowledge-ingest`、`knowledge-issue-handler` 等。Trace / Issue / 版本扫描输出只写本地草稿或待复核队列，不自动审核或发布。
- 离线安装器不克隆或更新仓库、不联网、不支持 MCP；`--repository-url`、`--repository-ref`、`--with-mcp` 会明确报错而不是静默忽略。`--platform c500` 写入项目缺省平台，显式 `--platform` 始终优先。
- 任务配方：[查询](recipes/knowledge-query.md) · [贡献](recipes/knowledge-contribution.md) · [API/源码追踪](recipes/api-source-trace.md) · [排障](recipes/troubleshooting.md) · [检索审计](recipes/retrieval-audit.md) · [版本扫描](recipes/version-scan.md) · [Issue 分诊](recipes/issue-triage.md)。

## 贡献与治理

- 贡献类型：知识提案（新增、补充、合并）与知识纠错（错误、过时、scope 外推、证据问题、退役替代）分别使用 [Proposal Issue 模板](.github/ISSUE_TEMPLATE/knowledge_proposal.yml) / [Correction Issue 模板](.github/ISSUE_TEMPLATE/knowledge_correction.yml) 并关联 PR；轻量修复可直接提交 PR。完整流程见 [CONTRIBUTING.md](CONTRIBUTING.md) 与 [贡献配方](recipes/knowledge-contribution.md)。
- 来源必须固定完整 revision 与 path，并登记/核对 `sources/registry/`、`sources/snapshots/`、`sources/observations/`；文档、代码与通用概念按固定来源复核，实验性结论需要匹配 scope 的完整观测与原始哈希。
- 贡献流程：新卡以 `draft` 提 PR，已发布卡片直接提交修订差异；维护者复核来源、scope、证据与门禁后在 PR 中修改 `status`（stable/deprecated）并合并，PR 历史即复核记录。适用范围一致的普通 Concept/Guide 可只填基本字段、明确 scope、来源与正文（工具可生成最小 claims 草稿供核对，缺 scope 保持 `unknown`，不默认 `any`）；多版本、硬件观测、API 差异和算子契约保留显式 claims/scope/contracts/variants。`local_only` 卡晋升 stable 仍需一手/非迁移证据并保留 `local_only` 与许可元数据；不要伪造 `verified` 或人类 actor。历史 `logs/reviews/` 事件只读、不参与加载，实质修改按天记录 `logs/YYYY-MM-DD.md`。
- 字段、路径、受控值、标签与发布复核规则的事实源在 `governance/`：[OKF Bundle](governance/specs/okf.md)、[Frontmatter 与证据](governance/specs/frontmatter.md)、[复核与发布规范](governance/specs/review.md)、[ADR](docs/adr/README.md)；Producer 规则见 [`producers.yaml`](.agents/skills/knowledge-ingest/references/producers.yaml)。
- 提交前运行：

```bash
python3 scripts/knowledge_lint.py --json
python3 scripts/knowledge_ingest.py sync-indexes --check --json
python3 scripts/navigation.py --check --json
bash check.sh
```

## 仓库结构、验证与报告

| 路径 | 内容 |
|---|---|
| `knowledge/` | OKF v0.2 知识卡与中文导航索引 |
| `governance/` | Schema、规范、注册表、受控值、Profile 与 ADR |
| `sources/` | 来源 registry、固定 snapshot、observation 与脱敏证据 |
| `scripts/` | 查询、索引、lint、ingest、导航与安装工具 |
| `.agents/skills/` | 规范 Skill 源（Codex/Claude 共用），`.claude/skills` 链接到同一份定义 |
| `docs/` | 安装、兼容性、多厂商解耦架构、导航、许可、发布回退与交接 |
| `recipes/` | 查询、贡献、源码追踪、排障、审计、版本扫描与 Issue 分诊配方 |
| `evals/` | 当前 stable 知识检索评测与安装测试 |
| `logs/` | 按日记录实质变更 |

### 检查当前知识库

- 写卡后运行 `bash check.sh`。检查语法、编译、知识、导航、索引和查询。
- 只看检索质量时运行 `python3 evals/run_retrieval.py --json`。
- 合并前或在 CI 运行 `bash check.sh --full`，追加单元测试、静态与依赖检查、检索评测和安装测试。无需检出旧 Wiki。

详见[发布与回退](docs/release.md)、[维护指南](docs/handover.md)和[依赖与许可](docs/licenses.md)。
