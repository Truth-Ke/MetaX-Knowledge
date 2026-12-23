# 知识导航维护

本页说明 `knowledge/**/index.md` 的导航分层、机器可读注册表与生成器边界。导航只负责“找到卡”，不复制卡片正文、不修改卡片 frontmatter、Concept ID 或旧别名，也不会把 draft 提升为 stable。

## 文件与职责

- [governance/registries/navigation.yaml](../governance/registries/navigation.yaml)：导航注册表。登记目录中文标题、入口摘要、导语与主题分组；`directories` 的键是相对 `knowledge/` 的路径（根索引用 `knowledge`），卡片引用使用完整 Concept ID，目录引用使用相对 `knowledge/` 的目录路径。
- [scripts/navigation.py](../scripts/navigation.py)：生成器。读取注册表与卡片 frontmatter，调用现有的 `knowledge_ingest.py sync-indexes` 刷新 `<!-- BEGIN/END GENERATED INDEX -->` 生成块，再只替换 `<!-- BEGIN MANAGED NAVIGATION -->` 与 `<!-- END MANAGED NAVIGATION -->` 之间的托管导航；标记外内容原样保留。生成块内容与格式仍由 loader/sync-indexes 决定，未被修改。
- [tests/test_navigation.py](../tests/test_navigation.py)：覆盖幂等性、链接闭合、卡片无遗漏、人工导语/附录保留、`--check` 只读、旧索引引导（bootstrap）、sync-indexes 保留导航，以及新嵌套 stable/draft 卡片与 vLLM/SGLang 动态标题。
- `knowledge/**/index.md`：页面结构为“根 frontmatter（仅根索引）+ 标题与人工内容 + 托管导航区块 + 生成块 + 可选人工附录”。只有两个注释标记内部由工具维护；标记外的人工导语、标题和附录会保留。

注册表主题用 `title` 命名，`cards` 与 `dirs` 列表只能引用当前目录或当前页的子目录；同一页内同一卡片或目录只能出现一次，空主题不会渲染。`status_labels` 与 `dir_titles` 分别提供状态中文标签和未登记目录名的回退中文标题。

### 索引结构与标记

```markdown
# 推理

人工导语（可选，生成器保留）

<!-- BEGIN MANAGED NAVIGATION -->
（按注册表生成的状态视图与主题导航）
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
（由 sync-indexes 维护的目录/直属卡清单）
<!-- END GENERATED INDEX -->

人工附录（可选，生成器保留）
```

- 根索引的 frontmatter（包括自定义字段与 `okf_version`）保持在文件开头，不被移动或重写。
- 首次在旧格式页面（H1 为 loader 自动生成的目录名，如 `# inference`，且没有托管标记）上运行时，生成器会把该自动标题升级为注册表或回退中文标题一次，并把托管导航插在生成块之前；不会同时保留 `# inference` 与 `# 推理` 两个标题。已有自定义标题或正文不会被替换。
- 已存在托管标记的页面只替换两个标记之间的内容；人类在标记外新增的导语、段落或附录会保留。需要手改导航内容时请改注册表或卡片，不要直接改标记内区块。
- `--check` 只读取并比较，不调用 `sync-indexes`、不创建目录、不改写任何文件；存在待迁移旧页面、生成块过期或托管导航不一致时返回非零。

## 稳定版与草稿展示

- 状态计数、根索引的状态视图与“稳定版卡片速查”均从卡片 frontmatter 动态计算，不在脚本或注册表中写死总数或“全部 draft”。
- 每个目录索引显示子树状态汇总；卡片主题按 `稳定版（stable）`、`草稿（draft）`、`已废弃（deprecated）` 分区。主题内同时出现 stable 与 draft 时先列 stable。
- 目录条目显示子树卡片数与状态分布；混合状态时按“含稳定版卡片 / 仅草稿卡片”分组。
- 草稿结论不代表维护者复核通过；stable 卡片由维护者在 PR 复核后修改 `status`，`verified` 可选且不是展示前置条件；本工具只展示 frontmatter 中已存在的状态，不自行审批或改状态。

## 新增卡片与自动发现

其他维护者或代理新增卡片后（包括新嵌套目录、新 profile 或经 PR 复核的 stable 卡片），运行：

```bash
python3 scripts/navigation.py
python3 scripts/knowledge_ingest.py sync-indexes --check --json
python3 scripts/knowledge_lint.py --json
```

生成器会：

1. 调用 `sync-indexes` 为新目录创建索引并刷新生成块；
2. 为未在注册表登记的目录生成回退中文标题与自动导语（`dir_titles` 覆盖常见 profile 与推理主题；`inference/vllm`、`inference/sglang` 下的动态子目录会自动组合为“vLLM 指南”“SGLang 注意力”等中文标题，未知目录名才退回原目录名），并把直属卡放在“目录直属卡片”、子目录放在“子主题”；
3. 在已登记目录中把未覆盖的新直属卡放入“新增或未归类卡片”，把新子目录放入“自动发现的子主题”；
4. 动态更新全部状态计数，并在存在 stable 卡片时自动生成根索引速查。

自动发现保证新卡不会丢，但回退标题与自动分组只是临时入口。需要正式中文标题、导语或主题归类时，在 `governance/registries/navigation.yaml` 对应 `directories.<路径>` 下补充即可；不要修改卡片内容或生成标记。

## 常用命令

```bash
python3 scripts/navigation.py                      # 刷新知识索引导航
python3 scripts/navigation.py --check --json       # 只检查是否需要更新
python3 scripts/navigation.py --json               # 输出 changed / unresolved_refs / status_counts
python3 scripts/knowledge_ingest.py sync-indexes --check --json
python3 -m unittest discover -s tests -p 'test_navigation*.py' -v
```

`--knowledge-root` 与其他 CLI 一致，可显式指定知识仓根目录。`--check` 在索引缺失、与生成结果不一致或注册表存在无法解析的引用时返回非零；`unresolved_refs` 会列出被跳过且未生成链接的注册表引用。

## 限制

- 生成器只写 `knowledge/**/index.md`，不改卡片、来源、日志或查询索引；查询结果与 stable 发布仍以查询 CLI 与维护者 PR 复核为准。
- 生成结果是当前卡片与注册表的快照，新增或改状态后需重跑生成器才能更新计数与稳定版速查。
- 未登记的新目录在补登记前使用 `dir_titles` 回退标题（vLLM/SGLang 子目录自动带技术栈前缀），仍缺映射时退回目录名；不会凭空生成领域事实，也不写死卡片总数或状态数量。
- 人工主题导航只生成 Bundle 内相对链接；`BEGIN/END GENERATED INDEX` 生成块中的卡片摘要沿用卡片 frontmatter，卡片原有摘要若含相对链接会原样保留，其目标是否存在取决于对应卡片与仓内资源，不由导航生成器改写。
