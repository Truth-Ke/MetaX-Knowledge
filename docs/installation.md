# MetaX-Knowledge 安装与使用

本仓安装器在保留 MetaX-Knowledge 自有接口的同时，支持 cannbot-knowledge 的常用离线安装方式和 Skill CLI 用法；细节与差异见 [兼容性说明](compatibility.md)。知识库可为 stable/draft/deprecated 混合状态（draft 计数可为 0 或与其它状态混合）：普通查询默认 `stable`，不强制 draft；草稿仅在明确 opt-in 时使用 `--status draft`。`local_only` 是独立于正确性与 status 的来源许可/访问元数据标记：stable 或 draft 技术卡均可 `local_only`。

## 快速开始

前置：Python 3.10+、项目目录已存在、本地知识仓可用。安装器不联网、不克隆或更新仓库、不恢复外部资源、不写入 MCP 配置；支持 Codex 与 Claude 的 `consumer` / `contributor` 模式，模式省略时默认 `consumer`。

```bash
# 常用参考命令（项目路径可包含空格）
bash install.sh claude /path/to/project consumer
bash install.sh codex /path/to/project contributor

# 设置普通 search 的项目缺省平台（显式 --platform 优先）
bash install.sh claude /path/to/project consumer --platform c500

# 指定已有本地知识仓根（只使用本地路径）
bash install.sh codex /path/to/project --knowledge-root /data/metax-knowledge \
  --skip-resources --skip-repository-update

# 只刷新或移除托管说明段，不增删 Skill/配置
bash install.sh claude /path/to/project --prompt-action reinstall
bash install.sh claude /path/to/project --prompt-action uninstall

# 升级/切换模式（重复执行即可）；降级只移除本仓托管且另一客户端不再需要的链接
bash install.sh claude /path/to/project consumer

# 卸载（可重复执行；保留用户改动、另一客户端与共享配置）
bash install.sh codex /path/to/project --uninstall
```

`--repository-url`、`--repository-ref`（及对应环境变量）在本地离线安装器中会被明确拒绝，而不是静默忽略；`--with-mcp` 同样明确报错且不写 `.mcp.json`。`consumer` 安装 8 个查询 Skill：`knowledge-query`、`kernel-`、`mctlass-`、`mctriton-`、`maca-`、`sglang-`、`vllm-`、`model-knowledge-query`。`contributor` 追加 `knowledge-ingest`、`knowledge-lint`、`source-ingest`、`model-knowledge-ingest`。安装器不创建项目目录，不修改知识卡或真实项目外的文件；当前版本不提供参考仓的 CANN 专用 Skill、MCP 或组件机器检索入口。

## 安装产物

| 路径 | 说明 |
|---|---|
| `.metax-knowledge/config.json` | MetaX 项目配置，记录知识仓绝对路径与可选 `default_platform`；MetaX CLI 从项目 CWD 自动发现 |
| `.cannbot/knowledge.env` | cannbot 兼容项目配置，写入 `CANNBOT_KNOWLEDGE_ROOT`、`CANNBOT_KNOWLEDGE_PROFILE` 与可选 `CANNBOT_KNOWLEDGE_PLATFORM`，可在 Bash 中 `source` |
| `.metax-knowledge/codex.json` / `claude.json` | 按客户端保存的托管清单（Skill 链接、说明段摘要、配置与环境文件摘要、模式、创建目录） |
| `.metax-knowledge/bin/knowledge_query.py` | Consumer 起的 MetaX 查询入口；Contributor 追加 `knowledge_index.py`、`knowledge_lint.py`、`knowledge_ingest.py`、`resources.py` 链接 |
| `.agents/skills/<skill>` | 两种客户端都会创建的规范 Skill 链接，指向知识仓 `.agents/skills/<skill>` |
| `.claude/skills/<skill>`（Claude） | 指向项目 `.agents/skills/<skill>` 的客户端适配链接 |
| `AGENTS.md` / `CLAUDE.md` | 带 `BEGIN/END METAX-KNOWLEDGE MANAGED` 标记的托管说明段；原有内容逐字节保留 |

知识仓索引缺失、过期或损坏时，安装器会用当前知识仓自动构建 `artifacts/index/knowledge.sqlite3`（兼容参考路径由 Skill CLI 独立提供，见下）。项目已有未托管的 `.cannbot/knowledge.env`、同名 Skill 链接（例如先安装了 cannbot-knowledge），或另一客户端使用不同知识仓根时，安装器在写入前失败并保留原文件，不会覆盖或破坏未托管 `.cannbot` 配置。

## 兼容 Skill CLI 与默认平台

为复现 cannbot-knowledge 常用查询入口，仓库在既有 Skill 下提供实际可执行脚本：

```bash
python3 .agents/skills/knowledge-query/scripts/knowledge_index.py --knowledge-root <repo> build --json
python3 .agents/skills/knowledge-query/scripts/knowledge_index.py --knowledge-root <repo> verify --level full --json
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root <repo> discover --json
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root <repo> search \
  --query "SGLang SamplingParams" --platform c500 --json
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root <repo> search \
  --query "vLLM plugin" --platform c500 --json
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py --knowledge-root <repo> search \
  --query "C500 RMSNorm" --platform c500 --json
python3 .agents/skills/knowledge-lint/scripts/knowledge_lint.py --knowledge-root <repo> --json
python3 .agents/skills/knowledge-ingest/scripts/knowledge_ingest.py --knowledge-root <repo> sync-indexes --check
```

- `--knowledge-root` 可放在子命令前后；也支持 `CANNBOT_KNOWLEDGE_ROOT`、从当前目录向上发现的 `.cannbot/knowledge.env`、`.metax-knowledge/config.json` 与 `METAX_KNOWLEDGE_ROOT`。
- 普通 `search` 默认只查 `status=stable`，不会强制 draft；需要草稿补搜时显式传 `--status draft`（`all`/`deprecated` 同样可用），并在回答中标明生命周期。`discover` 输出各实际状态计数与 `local_only_cards`。
- `local_only` 是来源许可/访问元数据标记，与正确性/status 独立：stable 或 draft 技术卡均可 `local_only`。兼容查询 JSON 给出命中 `local_only`/`distribution_scope`、顶层 `local_only_hit_ids` 与 `warnings`，文本输出显示 `local_only: true` 并向 stderr 打印提示；MetaX 入口的 `search`/`read`/`sources` JSON 与文本输出同样显式标注。
- `--platform c500` 按 claim scope 匹配：明确支持 c500 或 claim 为 `any` 的卡命中，`unknown` 不命中；`--include-unlocated` 仅用于显式 `--status draft|all`。
- `--scope-json/--scope-file` 支持 MetaX `platforms`/`framework`/`branch`/`sdk`/`commit`，约束必须在同一 claim 内同时满足；不支持的维度（如参考仓的 phase/objective/model_features/parallelism/any_of）会返回结构化错误。
- 安装时 `--platform c500` 写入项目配置后，普通 `search` 可省略 `--platform`；进程环境 `CANNBOT_KNOWLEDGE_PLATFORM` 优先于项目配置，显式 `--platform` 始终优先。
- 兼容查询输出 `knowledge-discovery.v1` 或 `knowledge-search.v5/v6` 核心 JSON 字段；解析/平台/索引错误结构化写入 stdout 与 stderr 并退出 `2`。
- 混合状态知识库中，default stable 视图与安装冒烟都读取 `discover` 的实际 stable/draft 计数，不写死固定卡数或状态分布；零命中退出码 `0`。

## 冒烟与状态报告

安装器写入完成后会实际执行冒烟（在项目目录、不传 `--knowledge-root`，清除可能干扰的根环境变量）：

1. MetaX 查询入口 `status --json` 验证项目配置解析与索引可用；
2. 通过已链接的兼容 `knowledge-query` Skill 运行 `discover --json`，读取实际 `stable`/`draft` 计数；
3. 存在 draft 卡时运行显式 `--status draft` 的诊断冒烟（混合状态也仅验证显式草稿路径，不改变默认 stable 视图）；无 draft 时跳过；
4. 记录真实 stable/draft 数量并输出动态说明（例如 `Default stable view has N card(s); draft cards (M) require explicit --status draft.`）；stable 零命中时如实报告零命中（全库无 draft 时说明 `Default stable view has 0 card(s).`），`--status draft` 仅为显式选项。

查询示例（MetaX 自有接口与兼容接口可并存）：

```bash
cd /path/to/project
python3 .metax-knowledge/bin/knowledge_query.py status --json
python3 .metax-knowledge/bin/knowledge_query.py discover --json
python3 .metax-knowledge/bin/knowledge_query.py search "C500 RMSNorm" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py search "SGLang SamplingParams" --platform c500 --json
python3 .metax-knowledge/bin/knowledge_query.py read kernel/shared/operators/rmsnorm --json

python3 .agents/skills/knowledge-query/scripts/knowledge_query.py discover --json
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py search \
  --query "vLLM plugin" --platform c500 --json

# 可选草稿补搜（显式 opt-in）：仅在明确需要 draft 时
python3 .metax-knowledge/bin/knowledge_query.py search "grouped-gemm" --status draft --json
python3 .agents/skills/knowledge-query/scripts/knowledge_query.py search \
  --query "grouped-gemm" --status draft --platform c500 --json
```

Claude 项目也可使用 `.claude/skills/knowledge-query/scripts/knowledge_query.py`；两者链接同一份知识仓定义。库内 `knowledge_index.py`、`knowledge_ingest.py`、`knowledge_lint.py` 保持 MetaX 原有接口（`plan`/`apply`、`sync-indexes --check`、`--path` 等）不变。

## 冲突、回滚与移动仓根

- 安装前预检失败（同名非托管 Skill、未托管 `.cannbot/knowledge.env`、另一客户端使用不同知识根、被修改的托管说明段、非法 `.metax-knowledge` 内容、路径符号链接、非法平台参数、`--repository-url/--repository-ref`）不会写入任何项目文件。
- 写入后冒烟失败会回滚本次全部写入与创建目录；已有文件的权限/内容在正常卸载时恢复。
- 用户修改托管说明段后：重新安装会失败并保留修改；卸载会保留被修改的说明段并给出 warning，不删除用户内容。
- 同名非托管 Skill、已修改托管 Skill 链接、非托管 bin 路径会阻止覆盖；`--uninstall` 只移除指向本知识仓且未被修改的链接，并在另一客户端仍需要共享规范 Skill 链接时保留它。
- 卸载时移除本次安装创建的链接、配置、托管说明段、兼容 env 文件（保留用户自定义行）及安装器创建且已为空的目录，原项目文件逐字节恢复；项目原有空目录保留；卸载一个客户端时保留另一客户端与共享配置。
- 知识仓移动后，项目配置会报 `root.not_found`（不会静默回退到其它目录）；从新位置重新运行 `install.sh` 会更新配置、链接与 env 并重做冒烟。
- 安装器只管理自身标记与 `.metax-knowledge`、`.cannbot/knowledge.env`、Skill/bin 链接；不会执行真实客户端二进制，客户端实测与 CLI 冒烟分列报告。

## 使用与贡献

- 查询工作流见 `recipes/knowledge-query.md`；兼容差异见 `docs/compatibility.md`；可选审计见 `recipes/retrieval-audit.md`；贡献/校验流程见 `recipes/knowledge-contribution.md`。
- 图导出：`python3 .agents/skills/knowledge-ingest/scripts/knowledge_graph.py --json --out artifacts/graph/knowledge-graph.json`；兼容入口 `knowledge_ingest.py build-graph` 也可生成同源图；`--check` 可校验可重复再生。
- 候选关系：`python3 .agents/skills/knowledge-ingest/scripts/api_operator_links.py --json` 仅输出未复核候选，`verified_call_edges` 恒为空。
- 依赖许可、贡献流程、发布门禁与本地交接见：`README.md`、`CONTRIBUTING.md`、`docs/licenses.md`、`docs/release.md`、`docs/handover.md`。
