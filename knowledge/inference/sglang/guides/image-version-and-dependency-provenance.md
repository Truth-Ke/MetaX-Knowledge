---
type: Guide
title: SGLang 镜像版本与依赖溯源：tag 解析、Manifest、SDK/torch/triton/mcoplib 探针与 Git 区间比较
description: 整理 SGLang 镜像版本核验与依赖溯源：从镜像引用解析 maca.ai<version>-torch 版本段、解析 Manifest XML 中 project[@name=sglang] 的 revision/upstream/dest-branch、镜像内 SDK/torch/triton/mcoplib 四段探针与离线归一键解析、以及本地 Git merge-base --is-ancestor 可比性与提交区间摘要；内网主机名与凭据不写入正文。
tags:
- task.migration
- task.validation
- topic.tooling
- topic.runtime
- topic.deployment
- task.integration
- task.lookup
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: fetch-tag-url
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-manifest-fetch/scripts/fetch_manifest.py#L17-L65
  role: implementation
- key: fetch-materialize
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-manifest-fetch/scripts/fetch_manifest.py#L67-L131
  role: implementation
- key: parse-metadata
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-manifest-metadata-parse/scripts/parse_manifest_metadata.py#L21-L65
  role: implementation
- key: probe-parse
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-image-dependency-probe/scripts/probe_images.py#L16-L67
  role: implementation
- key: probe-run
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-image-dependency-probe/scripts/probe_images.py#L70-L168
  role: implementation
- key: normalize-script
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-image-dependency-normalize/scripts/normalize_dependency_probe.py#L18-L92
  role: implementation
- key: git-compare
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-git-history-compare/scripts/compare_git_history.py#L39-L130
  role: implementation
- key: git-compare-cli
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-git-history-compare/scripts/compare_git_history.py#L133-L167
  role: implementation
aliases:
- SGLang image provenance
- maca.ai image tag
- SGLang Manifest metadata
- image dependency probe
- SGLang git history compare
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: image-tag-manifest
  kind: code
  section: 镜像 tag 与 Manifest 元数据
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fetch-tag-url
  - fetch-materialize
  - parse-metadata
  locator: metax_atomic_skills/skills/sglang-manifest-fetch/scripts/fetch_manifest.py#L17-L65,L67-L131; metax_atomic_skills/skills/sglang-manifest-metadata-parse/scripts/parse_manifest_metadata.py#L21-L65
  note: manifest_version 从镜像引用中取字符串 maca.ai 之后、-torch 之前的子串，缺标记或结束位置 <= 起始位置报 INVALID_IMAGE。Manifest 默认从内部对象存储按 MultiBuild-<version>.xml 模板获取（地址正文省略），也可用 --source-file 读本地文件；远程模式会清理代理环境变量，超时必须为正；HTTP 404 或响应含 NoSuchKey 报 MANIFEST_NOT_FOUND（退出 3）；其它 ManifestFetchError 错误码（INVALID_INPUT、INVALID_IMAGE、SOURCE_NOT_FOUND、MANIFEST_FETCH_FAILED、SOURCE_READ_ERROR、OUTPUT_WRITE_ERROR）退出 2；成功返回 image、manifest_version、manifest_url、manifest_file、source、byte_count。Manifest XML 必须含 project[@name='sglang']，且同时具备 revision、upstream、dest-branch 三个属性，缺任一报 INVALID_MANIFEST，无 sglang 项目报 MISSING_SGLANG_PROJECT；解析结果输出 image、manifest_version、sglang{revision,upstream,dest_branch}。
- id: dependency-probe
  kind: code
  section: 镜像依赖四段探针
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - probe-parse
  - probe-run
  - normalize-script
  locator: metax_atomic_skills/skills/sglang-image-dependency-probe/scripts/probe_images.py#L16-L67,L92-L168; metax_atomic_skills/skills/sglang-image-dependency-normalize/scripts/normalize_dependency_probe.py#L18-L92
  note: '探针命令固定：__SDK__ 执行 cat /opt/maca/Version.txt、__PYTORCH__/__TRITON__/__MCOPLIB__ 执行 pip show torch/triton/mcoplib；通过 echo __MARKER__; <cmd> 分段输出并在镜像内执行四段采集；SDK 版本用正则 \b\d+\.\d+\.\d+\.\d{1,3}\b，包版本取 Version: 行；段存在但无法识别时 version 为 null 且保留 raw；缺少任一段报 INVALID_PROBE_OUTPUT/MISSING_PROBE_SECTION。normalize 脚本离线解析文件，写 JSON 输出（可选 image），缺文件退出 3、解析错误退出 2、写失败退出 5。'
- id: git-compare
  kind: code
  section: Git 提交区间比较
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - git-compare
  - git-compare-cli
  locator: metax_atomic_skills/skills/sglang-git-history-compare/scripts/compare_git_history.py#L39-L130,L133-L167
  note: CLI 二选一：同时给 --old-commit/--new-commit，或给 --version-diff-json（读取 old_version.sglang.revision 与 new_version.sglang.revision）；两者同时给或都不给报 INVALID_INPUT（退出 2）。collect_history 先用 git cat-file -e <rev>^{commit} 验证两端存在（缺失报 COMMIT_NOT_FOUND，退出 4），再执行 git merge-base --is-ancestor old new：返回 1 时 comparison_status=not_comparable 并给出中文原因、commits=[]（这是有效结论而非错误）；其它非零退出报 GIT_COMMAND_FAILED。可比时用 git log --reverse --format=%H%x1f%ct%x1f%ae%x1f%s%x1e old..new 产出 timestamp、commit_id（前 12 位）、commit_comment、author_email 与按 subject/changed_files 启发式生成的 summary（修复缺陷/新增或扩展功能/新增实现或资源/维护重构测试文档/实现调整；附涉及文件数与前 3 个文件）。
- id: boundary
  kind: doc
  section: 边界与反例
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fetch-tag-url
  - probe-run
  - git-compare
  locator: metax_atomic_skills/skills/sglang-manifest-fetch/scripts/fetch_manifest.py#L17-L20; metax_atomic_skills/skills/sglang-image-dependency-probe/scripts/probe_images.py#L70-L115; metax_atomic_skills/skills/sglang-git-history-compare/scripts/compare_git_history.py#L39-L130
  note: Manifest 默认地址为内部对象存储，本卡不复制主机名或凭据；流程依赖内部网络与既有权限。镜像 tag 解析只适用于含 maca.ai 与 -torch 的命名；Manifest/依赖探针/Git 区间比较都只产出结构证据，不代表镜像可运行或构建成功。本卡未拉取镜像、未访问内部对象存储、未运行探针。版本号格式与内部系统行为可能随 release 变化。
---
# SGLang 镜像版本与依赖溯源

> **mcoplib 导入异常：先核对三点**
>
> SGLang 启动时若出现 mcoplib 导入异常，先核对以下三点。
>
> 1. **包元数据**：`__MCOPLIB__` 探针执行 `pip show mcoplib`，只能确认已安装分发元数据与版本字符串，不能证明实际导入成功、ABI 匹配或 SGLang 可启动。
> 2. **实际导入**：核对启动环境中实际导入的完整异常和退出码；`pip show` 有输出不等于实际导入成功。
> 3. **回溯定位**：查看 traceback 最内层的文件与行号，按实际调用栈判断。若调用栈落在 v0522 `layernorm.py` 的 mcoplib 顶层导入处，参见 [导入即失败：mcoplib 顶层硬依赖（v0522 layernorm.py:50-52）](../runbooks/pitfall-mcoplib-import.md)。该 Runbook 仅覆盖 `v0522` 的 `layernorm.py` 对应调用栈，`platforms: unknown`，不是全分支实测，也不代表所有 SGLang/mcoplib 导入异常；相关行为与修复步骤以该 Runbook 为准。

本卡汇总源仓中与 SGLang 镜像版本、Manifest、依赖探针与 Git 提交区间比较相关的脚本和契约。Manifest 获取依赖内部对象存储与既有权限；本卡按来源要求脱敏，不写入内网主机名、凭据或个人路径，也没有本卡的实测样本。

**结论与跳转**：这些入口只产出版本、Manifest 与提交区间的结构证据，不证明镜像可运行或构建成功，也依赖内部网络与权限；若目标是确定“镜像里的 SDK/torch/triton/mcoplib 版本及源码提交区间”，按本卡的 Manifest → 探针 → Git 区间比较顺序留证；若你更需要理解探针字段、主机 SDK/驱动检查或把证据与环境对齐，跳转到 [MACA 版本探测与依赖证据](../../../kernel/shared/guides/maca-version-evidence-and-alignment.md)；若要对比的是主机/容器内的版本兼容规则而非镜像获取流程，见 [MACA 构建环境变量、cu-bridge 工具链与容器设备注入](../../../kernel/shared/guides/maca-environment-and-build-vars.md)。

## 镜像 tag 与 Manifest 元数据

`fetch_manifest.py` 的 `manifest_version(image)` 从镜像引用中取 `maca.ai` 之后到 `-torch` 之前的子串（`sglang-manifest-fetch/scripts/fetch_manifest.py:38-49`）：

- 缺 `maca.ai` 或找不到后续 `-torch`、或结束位置不大于起始位置 → `INVALID_IMAGE`。
- 默认远端模板为内部对象存储上的 `MultiBuild-{version}.xml`（具体主机名与路径前缀正文省略）；`--source-file` 可读本地文件；`--timeout` 必须 >0。
- 远程模式先清除当前进程的 `HTTP_PROXY/HTTPS_PROXY/ALL_PROXY` 等代理变量；HTTP 404 或内容含 `NoSuchKey` → `MANIFEST_NOT_FOUND`（CLI 退出 3），其它 `ManifestFetchError`（`INVALID_INPUT`、`INVALID_IMAGE`、`SOURCE_NOT_FOUND`、`MANIFEST_FETCH_FAILED`、`SOURCE_READ_ERROR`、`OUTPUT_WRITE_ERROR`）退出 2。成功输出 `image`、`manifest_version`、`manifest_url`、`manifest_file`、`source`（local/remote）、`byte_count`（`fetch_manifest.py:67-131`）。

`parse_manifest_metadata.py` 用 ElementTree 解析 Manifest XML，要求存在 `project` 且 `name="sglang"`，并读取 `revision`、`upstream`、`dest-branch` 三个属性；缺属性报 `INVALID_MANIFEST`，无 sglang 项目报 `MISSING_SGLANG_PROJECT`，XML 解析失败也报 `INVALID_MANIFEST`；成功输出 `image`、`manifest_version`、`sglang{revision,upstream,dest_branch}`（`parse_manifest_metadata.py:21-65`）。

## 镜像依赖四段探针

探针与解析契约（`probe_images.py:16-67,118-168`、`normalize_dependency_probe.py:18-92`）：

| 段标记 | 在镜像内执行的命令 |
|---|---|
| `__SDK__` | `cat /opt/maca/Version.txt 2>&1` |
| `__PYTORCH__` | `pip show torch 2>&1` |
| `__TRITON__` | `pip show triton 2>&1` |
| `__MCOPLIB__` | `pip show mcoplib 2>&1` |

- 在 old/new 两个镜像内执行带 `echo __MARKER__; <cmd>` 的四段命令；结构化结果含 `old_version`/`new_version`（各自含 `image` 与四个组件 `{version, raw}`）。
- 解析用行首独立标记 `^__(SDK|PYTORCH|TRITON|MCOPLIB)__$` 分段，缺任一段报 `INVALID_PROBE_OUTPUT`（normalize 脚本报 `MISSING_PROBE_SECTION`）；SDK 版本匹配 `\b\d+\.\d+\.\d+\.\d{1,3}\b`，包版本匹配 `^Version:\s*(.+)$`（忽略大小写）；识别不到时 `version` 为 `null`，原始文本保留在 `raw`。
- `normalize_dependency_probe.py --probe-file <file> [--image <ref>] --output <json>` 可离线重解析；缺探针文件退出 3，解析/读取错误 2，写输出失败 5，成功打印输出路径。

## Git 提交区间比较

`compare_git_history.py` 接受两种互斥输入：`--old-commit` 与 `--new-commit` 成对给出，或 `--version-diff-json`（从 `old_version.sglang.revision` 与 `new_version.sglang.revision` 读取）；两者同时给或都不给报 `INVALID_INPUT`（退出 2），rev 为空字符串报 `VERSION_DIFF_JSON_ERROR`（`compare_git_history.py:133-167`、`52-67`）。

`collect_history()` 行为（`compare_git_history.py:39-130`）：

1. 对 old/new 分别执行 `git cat-file -e <rev>^{commit}`，不可用报 `COMMIT_NOT_FOUND`（退出 4）。注意这要求本地仓库对象完整，浅克隆可能缺失。
2. 执行 `git merge-base --is-ancestor old new`：返回码 1 → 输出 `comparison_status="not_comparable"`、`reason` 说明两者不在同一条祖先到后代链上、`commits: []`；这是有效结论，不是错误。返回码既非 0 也非 1 → `GIT_COMMAND_FAILED`。
3. 可比时执行 `git log --reverse --format=%H%x1f%ct%x1f%ae%x1f%s%x1e old..new`，产出每条 commit 的 `timestamp`（本地时区 `YYYY-MM-DD HH:MM`）、`commit_id`（前 12 位）、`commit_comment`、`author_email` 与 `summary`。
4. `summary` 用 subject 小写关键词与 diff-tree 文件状态启发式：含 fix/bug/issue/错误/修复 → 修复缺陷；含 feat/feature/support/enable/新增/支持 → 新增或扩展功能；存在 `A\t` 新文件 → 新增实现或资源；含 refactor/clean/chore/ci/doc/test → 维护、重构、测试或文档更新；否则实现调整；末尾附涉及文件数与最多前 3 个文件。

## 边界与反例

- **内部依赖**：Manifest 获取依赖内部对象存储，本卡不复制内网主机名/凭据/路径；流程假设调用方有相应网络与权限，离线时无法工作。
- **命名前提**：镜像 tag 解析只适用于含 `maca.ai` 与 `-torch` 的 SGLang 镜像命名；Manifest 必须含 `name="sglang"` 项目及三个属性。
- **结论边界**：probe 结果只是版本采集；`image inspect` 不验证镜像可运行或 GPU 可用。
- **反例**：缺 tag 默认 latest；对 `not_comparable` 强行线性比较或按版本号排序；探针段存在但格式漂移时把无法识别的原始文本误当版本号。
- **未验证**：本卡未拉取镜像、未访问内部对象存储、未运行探针/比较脚本；所有条目为源仓脚本/文档级整理，格式与行为随版本可能变化。

## 相关卡

- [导入即失败：mcoplib 顶层硬依赖（v0522 layernorm.py:50-52）](../runbooks/pitfall-mcoplib-import.md)
- [MACA 版本探测与依赖证据](../../../kernel/shared/guides/maca-version-evidence-and-alignment.md)
- [MACA 构建环境变量、cu-bridge 工具链与容器设备注入](../../../kernel/shared/guides/maca-environment-and-build-vars.md)
- [SGLang 构建差异与工具链](build.md)
- [SGLang 平台判定与版本](platform.md)
- [SGLang 总览](overview.md)
