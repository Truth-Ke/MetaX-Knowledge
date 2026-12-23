---
type: Concept
title: 模型 PR 优化历史知识库（sglang/vllm 通用核心）：结构、规模、查询方式与证据边界
description: 说明 metax_agent4kernel 源仓中 model-pr-optimization-history 的目录结构、155 个 Markdown（153 篇模型历史文档 + 顶层 README/SKILL）/2,552 张 PR 卡的规模与分类统计、query.py 的可用参数与拒绝行为、统一文档结构及 title/文件命中级证据边界，不含实测数字与运行时复现。
tags:
- task.lookup
- task.optimization
- topic.model_architecture
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: local-manifest
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: manifest.tsv（167 个文件）
  role: evidence
- key: mp-readme
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/README.md#L1-L40
  role: primary
- key: mp-skill
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/SKILL.md#L1-L84
  role: primary
- key: mp-sglang-readme
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/README.md#L1-L55
  role: reference
- key: mp-vllm-readme
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/README.md#L1-L55
  role: reference
- key: mp-vllm-metax-readme
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm_metax/README.md#L1-L39
  role: reference
- key: mp-query-frameworks
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/scripts/query.py#L14-L15
  role: implementation
- key: mp-query-dirs
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/scripts/query.py#L54-L90
  role: implementation
- key: mp-query-cards
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/scripts/query.py#L143-L211
  role: implementation
- key: mp-query-cli
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/scripts/query.py#L229-L392
  role: implementation
- key: mp-qwen35-head
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L1-L103
  role: example
- key: mp-qwen35-pr18489
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/sglang/qwen35/README.zh.md#L103-L141
  role: example
- key: mp-deepseek-v4-head
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/model-pr-optimization-history/vllm/deepseek-v4/README.zh.md#L1-L94
  role: example
- key: mp-perf-directions
  resource: sources/evidence/agent4kernel-models/manifest.tsv
  observation: obs-agent4kernel-models-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/model-pr-performance-directions.md#L1-L47
  role: reference
aliases:
- model-pr-optimization-history
- 模型 PR 优化历史知识库
- PR 历史库结构与查询
- model-pr-history structural overview
platforms:
- unknown
claims:
- id: kb-layout-scale
  kind: doc
  section: 知识库结构与规模
  scope:
    platforms: any
  evidence:
  - local-manifest
  - mp-readme
  - mp-skill
  - mp-sglang-readme
  - mp-vllm-readme
  - mp-vllm-metax-readme
  locator: vllm_opt_skill/skills/model-pr-optimization-history/README.md#L1-L40; manifest.tsv
  note: 固定源仓的 model-pr-optimization-history 含 sglang/、vllm/、vllm_metax/ 三个框架目录与 scripts/query.py。按 manifest.tsv 清点：共 155 个 Markdown 与 1 个 query.py；sglang 31 个模型目录/63 个 md、vllm 31/63、vllm_metax 26/27（仅中文 docs）。三框架下的模型历史文档为 153 篇（109,019+74,439+1,239=184,697 行），加顶层 README.md（40 行）与 SKILL.md（84 行）共 155 个 Markdown、184,821 行。README 与 SKILL 均把该目录定义为可查询文档库而非可安装的 per-model skill，并说明 sglang/vllm 尽量双语、vllm_metax 只保证 README.zh.md。
- id: pr-card-inventory
  kind: doc
  section: PR 卡与分类统计
  scope:
    platforms: any
  evidence:
  - local-manifest
  - mp-query-cards
  - mp-query-cli
  - mp-qwen35-pr18489
  - mp-perf-directions
  locator: vllm_opt_skill/skills/model-pr-optimization-history/scripts/query.py#L143-L211; sglang/qwen35/README.zh.md#L103-L141
  note: '按 `### PR #N - 标题` 清点三个框架的 README.zh.md 共 2,552 张 PR 卡（sglang 1,495、vllm 1,020、vllm_metax 37）；query.py 的 --category-summary 只覆盖 sglang+vllm 的 2,515 张：性能/后端优化 663、模型支持/运行时入口 376、模型实现调整 219、缺陷修复 911、文档/测试/CI 346。vllm_metax 37 张 PR 卡在脚本中会落到 本地适配/验证 类别，另有 16 个非 PR 标题（commit/release 条目），合计 53 条。性能方向参考文档把 663 张性能卡归到 52 个模型族，并列出最高密度族。'
- id: query-cli-contract
  kind: code
  section: 查询脚本能力与限制
  scope:
    platforms: any
  evidence:
  - mp-query-frameworks
  - mp-query-dirs
  - mp-query-cards
  - mp-query-cli
  - mp-readme
  locator: vllm_opt_skill/skills/model-pr-optimization-history/scripts/query.py#L14-L15,L54-L90,L143-L211,L229-L392
  note: 'query.py 的 FRAMEWORKS 仅有 (''sglang'',''vllm'')，--framework 的 argparse choices 因此会以 invalid choice 拒绝 vllm_metax；--list 输出 62 个模型 slug（31+31）。--model 先按 slug 目录精确匹配，不存在时按 slug token 子串匹配目录；--lang en|zh|both 默认 en；--paths-only 只打印路径；--limit 默认 10；--category-summary 与 --experience 只聚合 README.zh.md，且当 --lang 为默认 en 时会把聚合语言切到 zh；PR 卡提取依赖 `### PR #N - 标题` 块与 `- 动机: ... 模型线: ...；类别: ...；主要 diff: ...` 字段，vllm_metax 文档无查询支持，需直接读文件。'
- id: doc-structure-heuristic
  kind: doc
  section: 文档卡片结构与启发式分类
  scope:
    platforms: any
  evidence:
  - mp-readme
  - mp-skill
  - mp-qwen35-head
  - mp-qwen35-pr18489
  - mp-deepseek-v4-head
  locator: sglang/qwen35/README.zh.md#L1-L103,L103-L141; vllm/deepseek-v4/README.zh.md#L1-L94; SKILL.md#L1-L84
  note: '每篇模型历史先列模型实现文件覆盖表与 PR 覆盖总览（git 追溯 PR 数 + 原文档显式引用补充 PR 数 = 当前文档总 PR 数，例如 sglang/qwen35 33+19=52、vllm/deepseek-v4 11+33=44），再列时间线，最后是逐 PR diff 审计卡（链接/状态时间/反查来源/已读范围/动机/实现要点/代码摘录/已读文件/验证与风险）。类别来自动机文本中的 `类别:` 字段抽取而非平台标签：例如 Qwen3.5 接入 PR #18489 标题为 Adding Support for Qwen3.5 Models，却被归为 文档/测试/CI；引用时需按类别与原始文件双重核对。'
- id: evidence-boundary-usage
  kind: doc
  section: 证据边界与使用方式
  scope:
    platforms: any
  evidence:
  - mp-readme
  - mp-skill
  - mp-vllm-metax-readme
  - mp-perf-directions
  - mp-deepseek-v4-head
  locator: SKILL.md#L35-L84; vllm_metax/README.md#L36-L39; model-pr-performance-directions.md#L1-L47; vllm/deepseek-v4/README.zh.md#L1-L94
  note: 这些历史文档是 PR 审计记录而非实测报告：sglang/vllm 文档头声明 2026-05-19 按上游快照与 PR files API 复核，vllm_metax 文档生成时间 2026-05-31 且大量条目只有标题/文件/测试命中证据，不含运行时测量或复现命令；上游 PR 标题内出现的百分比（如 0.5%、6% speedup）只是上游标题声明，本地未复现。SKILL 要求先按模型识别 slug、SGLang 补丁先读 sglang 历史、vLLM 作为对照时读 vllm 历史，只提取实现文件/符号、热路径 PR、融合/量化/并行/缓存/采样器/loader 主题与验证风险，不把长 PR 卡整段复制进结论。
---
## 知识库结构与规模

> **结论**：这套库适合快速查找 PR 线索、模型覆盖和优化方向，不是运行时实测结论；`query.py` 只支持 sglang/vllm，且分类字段来自标题/动机启发式，引用前必须回看原始 PR 卡与标题。

固定源仓 `metax_agent4kernel_all-master` 下 `vllm_opt_skill/skills/model-pr-optimization-history/` 是一套按服务框架分区的 PR 历史文档库，不是可安装的 per-model skill（`README.md:1-40`、`SKILL.md:1-84`）：

- `sglang/`：31 个模型族目录、63 篇 Markdown（31 篇 `README.zh.md` + 31 篇 `README.en.md` + 顶层 `README.md`），共 109,019 行。
- `vllm/`：31 个模型族目录、63 篇 Markdown（同上），共 74,439 行。
- `vllm_metax/`：26 个模型族目录、27 篇 Markdown（仅中文 `README.zh.md` + 顶层 `README.md`），共 1,239 行。
- `scripts/query.py`：本地检索/聚合脚本，不在安装产物中。

按本地清单 `sources/evidence/agent4kernel-models/manifest.tsv` 汇总，三框架模型历史文档 153 篇共 184,697 行，加顶层 `README.md`（40 行）与 `SKILL.md`（84 行）共 155 个 Markdown、184,821 行；清单只存相对路径、原始字节 SHA-256 与行数，不复制原文。

## PR 卡与分类统计

按 `### PR #N - 标题` 统计三个框架的 `README.zh.md`：

| 框架 | PR 卡数 | 说明 |
|---|---:|---|
| sglang | 1,495 | 31 个模型族（2026-05-19 按上游快照复核） |
| vllm | 1,020 | 31 个模型族（2026-05-19 按上游快照复核） |
| vllm_metax | 37 | 另有 16 个非 `### PR #` 的 commit/release 标题，共 53 条 |
| 合计 | 2,552 | 同一 PR 会被多个模型族目录重复收录，去重后 sglang 1,248、vllm 902、vllm_metax 18 个 PR 号 |

`query.py --category-summary` 只在 sglang+vllm 的 2,515 张卡上聚合，得到：

- 性能/后端优化 663 张（`model-pr-performance-directions.md:9-18` 列出覆盖 52 个模型族，最高密度为 `sglang/deepseek-v3-r1` 121、`sglang/deepseek-v32` 77、`vllm/mixtral-quark-int4fp8-moe` 70、`sglang/kimi` 35、`sglang/qwen3-core` 32）。
- 模型支持/运行时入口 376 张，模型实现调整 219 张，缺陷修复 911 张，文档/测试/CI 346 张。
- vllm_metax 的 37 张 PR 卡不在脚本默认框架内；若被抽取，类别固定为“本地适配/验证”。

这些数字是文档元数据统计，不是性能结论或支持承诺；PR 号命名空间也混用（vllm_metax 文档既有本地 gitee PR 号如 `#257`，也引用过上游 PR 号如 `#38191`）。

## 查询脚本能力与限制

`query.py` 的入口与行为（`scripts/query.py:14-15,54-90,143-211,229-392`）：

```bash
python3 scripts/query.py --list                       # 仅列出 sglang/vllm 共 62 个模型 slug
python3 scripts/query.py --framework sglang --model qwen3-core --paths-only
python3 scripts/query.py --framework vllm "DeepSeek-V4 fused norm router" --limit 5
python3 scripts/query.py --category-summary --limit 5
python3 scripts/query.py --framework sglang --experience "qwen3" --limit 8
```

具体参数与限制：

- **框架限制**：`FRAMEWORKS = ("sglang", "vllm")`，`--framework vllm_metax` 会被 argparse 以 `invalid choice` 拒绝；vllm_metax 文档必须直接按路径阅读。
- **模型匹配**：`--model` 先按 slug 精确匹配目录名，不存在时按 slug token 子串筛选目录，可能一次匹配多个模型族。
- **语言与检索**：`--lang en|zh|both` 默认 `en`；普通搜索对文件名/模型名加权并对全文做小写词项计数；`--paths-only` 只输出路径；`--limit` 默认 10。
- **聚合模式**：`--category-summary` 与 `--experience` 只收集 `README.zh.md` 中的 PR 卡，且默认 `--lang en` 时实际聚合语言切到 `zh`；解析依赖固定 Markdown 结构，卡片变形会导致漏抽。
- **经验输出**：`--experience` 按模型名 token 匹配卡片文本，再按类别、框架与模型 slug 分组打印摘要；类别顺序硬编码为性能/后端优化、模型支持/运行时入口、模型实现调整、缺陷修复、文档/测试/CI、本地适配/验证、未分类。

## 文档卡片结构与启发式分类

每篇模型历史的统一骨架（示例见 `sglang/qwen35/README.zh.md:1-103` 与 `vllm/deepseek-v4/README.zh.md:1-94`）：

1. **模型实现文件覆盖**表：文件 `↔` git 追溯到的 PR 列表。
2. **PR 覆盖总览**：`git 追溯 PR 数 + 原文档显式引用补充 PR 数 = 当前文档总 PR 数`（sglang/qwen35 为 33+19=52；vllm/deepseek-v4 为 11+33=44）。
3. **时间线**表：日期、PR、状态、标题、主要文件。
4. **逐 PR diff 审计卡**：链接、状态/时间、反查来源、已读范围、动机（模型线/类别/主要 diff）、实现要点、代码摘录、已读文件、验证与风险。

**分类是标题/动机启发式，不是独立标注**：`scripts/query.py:168-177` 从 `- 动机:` 行内正则抽取 `模型线/类别/主要 diff`，没有该模式时 vllm_metax 才默认“本地适配/验证”。具体反例是 `sglang/qwen35/README.zh.md:103-141` 的 PR #18489：标题为 `[MODEL] Adding Support for Qwen3.5 Models`（实际新增 `qwen3_5.py` 1310 行、`qwen3_5_mtp.py` 415 行、`qwen3_5.py` 配置 113 行），但 `类别` 被抽为“文档/测试/CI”。因此按类别筛 PR 时需回看标题与实现要点，不能只信分类字段。

## 证据边界与使用方式

- **doc 级证据**：历史文档是 PR 审计资料；sglang/vllm 文档头声明 2026-05-19 按上游快照与 PR files API 复核，vllm_metax 文档生成时间为 2026-05-31 且以本地 v0.17.0 邻近历史为基线。文档不含运行时测量、复现命令或硬件观测；PR 标题中的百分比只是上游标题声明，本地未复现。
- **vllm_metax 覆盖偏薄**：许多 vllm_metax 条目只有标题、文件名或测试覆盖证据（如 glm45 仅记录 `tests/models/multimodal/processing/test_glm4_1v.py` 在 #216 被修改），不能外推为独立算子/内核 patch 或性能收益。
- **使用顺序**：`SKILL.md:35-84` 建议先按模型 id/路径推断 slug，SGLang 补丁先读 `sglang/<slug>`，vLLM 作为对照或迁移来源时读 `vllm/<slug>`；只提取实现文件与符号、热路径 PR、融合/量化/并行/缓存/采样器/loader 主题、开放 PR 与验证风险；保存短笔记到运行产物而不是复制整段 PR 卡。
- **不是实时镜像**：不得把 2.5k 张 PR 卡镜像进知识仓，也不得把文档中的历史状态当作当前上游或 MetaX 平台的已测支持；涉及 MetaX 具体版本组合应另查固定版本材料与实机证据。
- **何时跳转其他卡**：需要把历史 PR 线索落到源码入口与模型 override 判读时，跳转 [vLLM-MetaX 参数覆盖与源码判读速查](../../vllm/guides/model-support-and-overrides.md)；需要固定版本的 Qwen3.5、GLM-5.3-Flash 或 Kimi-K3 源码接口与适用条件时，分别跳转 [Qwen3.5 指南](../guides/qwen3-5-vllm-metax.md)、[GLM-5.3-Flash 指南](../guides/glm-5-3-flash-vllm-metax.md)、[Kimi-K3 指南](../guides/kimi-k3-vllm-metax-sglang.md)。

## 相关卡

- [DeepSeek 系模型上游优化历史](../optimizations/deepseek-family-history.md)
- [GLM 系模型上游优化历史](../optimizations/glm-family-history.md)
- [Kimi 系模型上游优化历史](../optimizations/kimi-family-history.md)
- [Qwen 系模型上游优化历史](../optimizations/qwen-family-history.md)
- [长尾与多模态模型族上游优化历史](../optimizations/minimax-step35-multimodal-history.md)
- [vLLM-MetaX 参数覆盖与源码判读速查](../../vllm/guides/model-support-and-overrides.md)
- [Qwen3.5 在 vLLM-MetaX 上的部署组合与约束](../guides/qwen3-5-vllm-metax.md)
