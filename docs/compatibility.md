# 与 cannbot-knowledge 的兼容性说明

本文件记录 MetaX-Knowledge 对本地参考仓 `cannbot-knowledge` 公共 CLI / 安装示例的兼容范围、常用命令与已知差异。实现以 MetaX 的知识卡、治理与索引为主体，不复制 CANN 专用数据或 Skill。

## 支持范围

- 客户端：`codex`、`claude`。
- 模式：`consumer`（默认）与 `contributor`。
- 安装器常用参数：`--knowledge-root`（仅使用已有本地知识仓，不联网克隆/更新）、`--platform`、`--skip-resources`、`--skip-repository-update`、`--prompt-action uninstall|reinstall`、`--uninstall`、`--help`，并保留 MetaX 的 `--json` 输出。`--repository-url`、`--repository-ref`（及其环境变量）和 `--with-mcp` 会被明确拒绝，不会静默忽略或写入 MCP 配置。
- 兼容 Skill CLI 路径与子命令：
  - `.agents/skills/knowledge-query/scripts/knowledge_query.py`：`discover [--json]`、`search --query ...`（`--domain`、`--technology`、`--type`、`--task`、`--tag`、`--platform`、`--include-shared`、`--include-unlocated`、`--all-platforms`、`--source-technology`、`--target-technology`、`--status`、`--match text|literal`、`--alt-query`、`--scope-json/--scope-file`、`--decision`、`-k/--k/--limit`、`--json/--text`、`--receipt`）。
  - `.agents/skills/knowledge-query/scripts/knowledge_index.py`：`build [--tokenizer v3] [--json]`、`verify [--level quick|full] [--json]`。
  - `.agents/skills/knowledge-lint/scripts/knowledge_lint.py`：`--card`、`--strict-navigation`、`--sample`、`--json`。
  - `.agents/skills/knowledge-ingest/scripts/knowledge_ingest.py`：`create`（草稿）、`sync-indexes [--check]`、`build-graph`。
- 兼容脚本的 `--knowledge-root` 可放在子命令前后，并支持 `CANNBOT_KNOWLEDGE_ROOT`、祖先目录 `.cannbot/knowledge.env`、`.metax-knowledge/config.json` 与 `METAX_KNOWLEDGE_ROOT`。这些脚本依赖完整知识仓的相邻 `scripts/metax_knowledge/`，通过安装器符号链接或仓内路径运行；单独复制 Skill 目录不构成完整安装。
- 项目缺省平台：安装时 `--platform <id>` 写入 `.cannbot/knowledge.env` 与 `.metax-knowledge/config.json`；普通 `search` 省略 `--platform` 时按进程环境 `CANNBOT_KNOWLEDGE_PLATFORM` > 项目 env 的优先级回退，显式 `--platform` 优先。平台值大小写归一为小写。

## 常用命令示例

```bash
# 安装（项目路径可含空格）
bash install.sh claude /path/to/project consumer
bash install.sh codex /path/to/project contributor
bash install.sh claude /path/to/project consumer --platform c500
bash install.sh claude /path/to/project consumer --knowledge-root /data/metax-knowledge \
  --skip-resources --skip-repository-update

# 项目配置与环境
cd /path/to/project
cat .cannbot/knowledge.env
source .cannbot/knowledge.env
printf '%s\n' "$CANNBOT_KNOWLEDGE_ROOT/knowledge"
ls -l .agents/skills/knowledge-query .claude/skills/knowledge-query

# 索引与查询（兼容入口，默认 stable）
python3 .agents/skills/knowledge-query/scripts/knowledge_index.py --knowledge-root "$CANNBOT_KNOWLEDGE_ROOT" build
python3 .agents/skills/knowledge-query/scripts/knowledge_index.py --knowledge-root "$CANNBOT_KNOWLEDGE_ROOT" verify --level full
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root "$CANNBOT_KNOWLEDGE_ROOT" discover --json
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py search \
  --query "SGLang SamplingParams" --platform c500 --json
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py search \
  --query "vLLM plugin" --platform c500 --json
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py search \
  --query "C500 RMSNorm" --platform c500 --scope-json '{"framework":"sglang","branch":"v0522"}' --json

# 可选草稿补搜（显式 opt-in）
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py search \
  --query "grouped-gemm" --platform c500 --status draft --json

# Lint / Ingest 兼容入口
python3 .agents/skills/knowledge-lint/scripts/knowledge_lint.py --knowledge-root "$CANNBOT_KNOWLEDGE_ROOT" --json
python3 .agents/skills/knowledge-ingest/scripts/knowledge_ingest.py --knowledge-root "$CANNBOT_KNOWLEDGE_ROOT" sync-indexes --check
```

## 已复现的 JSON 核心字段

- `discover`：`schema_version="knowledge-discovery.v1"`、`root`、`cards`、`domains`、`technologies`、`types`、`profiles`、`statuses`、`local_only_cards`、`index`（含 `content_fingerprint`、`governance_fingerprint`、`card_count`、`posting_count` 等）。`discover` 统计实际存在的全部状态卡片，不按默认 stable 过滤。
- `search`：`schema_version="knowledge-search.v5"`（带 `--alt-query` 时为 `v6`）、`request`、`request_sha256`、`query`、`match`、`filters`、`limit`、`count`、`index`、`results`、`hits`；带 `--scope-json/--scope-file` 时 request/filters 记录归一化 `scope`，并返回 `scope_filter` 与命中 `scope_match`。每个命中包含 `rank`、`score`、`match_basis`、`path`、`local_path`、`card_lines`、`card_sha256`、`title`、`description`、`domain`、`technology`、`type`、`profile`、`status`、`local_only`、`distribution_scope`、`verification_level`、`unverified`、`trust_tier`、`platforms`、`tags`、`sources`、`created_at`、`updated_at` 及卡片已有可选字段（如 `vendor`、`hardware_binding`、`aliases`、`verified`、`source_technology`）。顶层另有 `local_only_hit_ids`、`unverified_hit_ids`、`draft_hints`（默认 `stable` 零命中或首位低分时最多 3 条草稿提示）与 `warnings`；受限期命中时 `--text` 输出 `local_only: true` 并打印 `WARNING`。MetaX 原生 CLI（`scripts/knowledge_query.py`）另支持 `--vendor`、`--hardware-binding`、`--vendor-only` 多厂商硬隔离，并按 `--platform` 自动推导厂商归属（见 `docs/multi_vendor_architecture.md`）。
- 错误：非法过滤/scope 维度、缺少平台、索引缺失/过期/损坏、receipt 已存在等返回退出码 `2`，同一结构化错误 JSON 写 stdout 与 stderr。解析错误类型为 `ValueError`。零命中退出码 `0`，`--text` 输出 `no matches`。
- receipt：`--receipt <new-json>` 原子创建 `cannbot-knowledge-search.v3` 文件，拒绝覆盖已有文件/符号链接。
- lint 输出：`root`、`checked`、`findings`（含 `check/tier/path/line/code/message/details`）；当前 MetaX 规则发现的错误按 `P0` 处理并返回 `1`。

## 状态与检索语义

- 兼容 `search` 默认只查 `status=stable`，支持 `draft`/`deprecated`/`all`；不强制 draft。知识库可以是 stable/draft/deprecated 零 draft、混合或仅 draft 状态，实际计数由 `discover` 或安装冒烟读取，不硬编码固定卡数或状态分布；需要草稿内容时必须显式传 `--status draft` 并在回答中标注生命周期。
- `local_only` 是来源许可/访问元数据标记，与正确性/status 独立：stable 或 draft 技术卡均可 `local_only`。兼容 `discover`/`search`、MetaX `discover`/`search`/`read`/`sources` 的 JSON 均显式给出 `local_only` 状态与提示（`warnings` 含 `source license/access metadata` / `来源许可/访问元数据`），文本模式同样标注 `local_only` 并向 stderr 打印提示；不得把 `local_only` 误当作草稿或正确性缺陷。
- 兼容查询与 MetaX 自有 CLI（`scripts/knowledge_query.py`）都按卡片 Frontmatter 的 `status` 过滤，`workflow_stage` 与实际 `status` 一致，无独立 `review` 状态；历史 `logs/reviews/` 事件只读、不参与加载或索引，缺少历史事件不影响 stable 可见性。
- 平台过滤按 claim scope 匹配：`--platform c500` 命中拥有明确支持 c500 的 claim 或 claim 平台为 `any` 的卡，`unknown`/空平台不命中；多条 `--platform` 为 AND；`--include-unlocated` 只用于 `--status draft|all` 且不能与 `--platform` 同用。MetaX 平台注册值为 `c500`、`c550`、`c600u`，不是 CANN 的 `a2`/`a3` 等值。卡片无 claims 时回退读取卡片顶层 `platforms`/`scope`（同样排除 `unknown`）。
- `--scope-json` / `--scope-file` 接受 JSON/YAML 映射，支持 MetaX 维度 `platforms`（或 `platform`）、`framework`（或 `frame`）、`branch`、`sdk`、`commit`；值会按 MetaX 治理归一化并校验（例如 branch 别名/未知值报错）。所有约束（含显式 `--platform`）必须在**同一个 claim** 内同时满足，与当前 MetaX query 的 claim scope 过滤语义一致：平台 `any` 可匹配、`unknown` 不匹配；framework/sdk 的 `any` 可匹配、`unknown`/缺失不匹配；branch 必须是明确匹配的分支。参考仓的 `schema`、`any_of`/`all_of`、`phase`、`objective`、`model_features`、`parallelism` 等不属于 MetaX 维度，会返回结构化错误而不是静默忽略。
- 兼容 ingest `create` 只允许创建 `draft`，不写 `verified`，不自行批准 stable/deprecated；stable/deprecated 由维护者在 PR 复核后修改 `status`。`sync-indexes` 与 `build-graph` 复用 MetaX 知识卡、链接与导航检查。适用范围一致的普通 Concept/Guide 可用 `--doc-claim` 生成最小声明草稿。仅有一个来源时自动引用。提供多个 `--source` 时，必须用 `--doc-claim-evidence 1,3` 等参数指定证据，序号从 1 开始。缺 scope 保持 `unknown`，不默认 `any`，复杂场景保持显式声明。
- 安装器保留用户文件：不覆盖已有 `AGENTS.md`/`CLAUDE.md` 原文和 cannbot 提示标记；检测到未托管的 `.cannbot/knowledge.env`、同名 Skill 链接、bin 路径或另一客户端使用不同知识仓根时预检失败且不写项目文件；卸载恢复原文件与权限并保留用户自定义 env 行。多个客户端共享 `.agents/skills` 规范链接和同一知识根时会保留另一客户端仍需要的链接与共享配置。
- 安装器写入 `.cannbot/knowledge.env`（托管、保留其他行），并同步 `.metax-knowledge/config.json`；未安装时缺失索引会自动构建。`--repository-url`/`--repository-ref` 及对应环境变量被明确拒绝（不静默忽略），因为本地安装器从不克隆或更新仓库。

## 明确不支持或与参考仓不同的部分

- 不执行在线安装、Git 克隆/快进、`get_resources.sh` 资源恢复、Python 依赖安装或任何网络操作；`--skip-resources`、`--skip-repository-update` 被接受但不触发动作，`--knowledge-root` 必须指向已有本地仓。
- 不支持 MCP：`--with-mcp` / `--with-mcp=true` 明确报错且不写 `.mcp.json`；`--with-mcp=false` 等价关闭。
- 不提供参考仓的组件机器检索 `component_search.py` 入口，也不安装 `ascendc-api-knowledge-query`、`runtime-api-knowledge-query`、`ops-knowledge-*-ingest` 等 CANN 专用 Skill；本仓安装自有查询/贡献 Skill，兼容脚本位于 `knowledge-query`、`knowledge-lint`、`knowledge-ingest` 下。
- 安装器仅支持 `codex`/`claude`；参考仓的 `opencode`/`trae`/`cursor`/`copilot` 适配未实现。
- 兼容索引构建实际复用 MetaX 索引文件 `artifacts/index/knowledge.sqlite3`（不是 `artifacts/indexes/knowledge.sqlite3`）；`--tokenizer subword` 不支持并报错；原生/兼容检索引擎均已内置 `camelCase`/`snake_case`/数字边界双索引代码分词与预饱和 BM25F 打分，评分细节与参考实现近似但以本仓 `textmatch.py` 为准。
- 兼容查询的 scope 只支持 MetaX 平面维度（平台/framework/branch/sdk/commit）；不支持参考仓的 model.inference Scope Schema、`any_of`/`all_of`、phase/objective/model_features/parallelism 等维度。`--all-platforms` 仍按 `--domain runtime` 校验（本仓现已覆盖 `runtime/maca/{apis,guides,examples}`）；原生入口的 `--tag` 严格校验 `governance/registries/tags.yaml`，兼容入口 `--task`/`--tag` 做标签集合过滤。
- 兼容 lint 将 MetaX `lint_repo` 发现映射为参考输出形状（`check="metax"`、`tier="P0"`、`line=null`），不执行参考仓的 governance/contract 精确检查项；`--strict-navigation` 被接受，导航检查始终启用。
- 兼容 `create` 不写参考仓专有字段（如 `cann_versions`），日期使用 MetaX schema 的 `YYYY-MM-DD`；`--verified-by/--verified-at` 与 `--cann-version` 明确报错；`sources` 只写 `key` + `resource`，需按 MetaX 治理后续登记 snapshot/observation。
- 参考仓审计入口 `retrieval_state.py <state.json> --require-ready --receipt` / `retrieval_outcome.py <outcome.json> --require-complete --receipt` 的 cannbot state/outcome 形状未实现；本仓保留自身 opt-in `retrieval_state.py receipt|state` 与 `retrieval_outcome.py` 接口。
- 安装器其他差异：卸载为 MetaX 扩展（参考安装器没有完整卸载）；`.metax-knowledge/bin/` 入口、`--json` 输出与 `.metax-knowledge` 清单为本仓保留能力；`--prompt-action` 只操作本仓托管说明段。
