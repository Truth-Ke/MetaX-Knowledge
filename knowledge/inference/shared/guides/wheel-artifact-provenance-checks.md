---
type: Guide
title: Python wheel 产物与加载溯源校验：版本期望、原生扩展摘要与同目录一致性（通用）
description: 从 lmcache-build-verify 抽出的通用 Python 打包验证规则：pip wheel --no-deps --no-build-isolation 构建、恰一个 wheel、从 .dist-info/METADATA 读取 Version 并与显式期望或规则（如 base+后缀）比对、wheel 内原生扩展（示例 lmcache/c_ops*.so|.pyd）存在性与 sha256、pip install --no-deps --force-reinstall 后 import 校验实际加载扩展摘要与 wheel 一致且包与扩展同目录；构建产物与日志必须在源码树外。适用于任何 Python 原生扩展发布/加载排查。
tags:
- task.validation
- task.debugging
- task.implementation
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: build-run
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/lmcache-build-verify/scripts/run.py#L18-L63
  role: implementation
- key: build-skill-errors
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/lmcache-build-verify/SKILL.md#L193-L247
  role: constraint
aliases:
- wheel provenance check
- wheel METADATA Version check
- extension sha256 check
- STALE_EXTENSION
- STALE_PACKAGE
- pip wheel verification
platforms:
- unknown
claims:
- id: wheel-check-chain
  kind: code
  section: 构建产物与安装加载检查链
  scope:
    platforms: any
  evidence:
  - build-run
  locator: metax_atomic_skills/skills/lmcache-build-verify/scripts/run.py#L18-L63
  note: '检查链以请求与源码快照绑定开始：source head_sha 与 tree_digest 必须匹配请求（SOURCE_MISMATCH），产物/工作目录不得位于源码树内（PATH_SCOPE），env.sh 必须存在（ENV_MISSING）。构建用 <python> -m pip wheel --no-deps --no-build-isolation --wheel-dir <run_dir>/wheel <repo>（默认 timeout 1800）；要求 wheel 目录恰有 1 个 .whl（BUILD_OUTPUT_INVALID）；用 zipfile 检查包内恰有 1 个 *.dist-info/METADATA，取以 "Version: " 开头的行并与期望比较（必须显式给期望 value 或规则如 rule=base+maca 生成 base_version+''+maca''+build_version，否则 VERSION_EXPECTATION_MISSING；不等则 VERSION_MISMATCH）；要求 wheel 含匹配原生扩展（示例 lmcache/c_ops*.so|.pyd，否则 EXTENSION_MISSING），记录每个扩展成员名到 sha256 的映射。随后 <python> -m pip install --no-deps --force-reinstall <wheel>（默认 timeout 1800），用 python_probe 校验包版本等于期望且扩展模块可导入（否则 LOAD_FAILED）；实际加载的扩展文件名必须在期望映射中且文件 sha256 等于 wheel 内同名成员（否则 STALE_EXTENSION）；包模块文件父目录必须等于扩展文件父目录（否则 STALE_PACKAGE）。'
- id: failure-codes
  kind: code
  section: 失败分类与排查
  scope:
    platforms: any
  evidence:
  - build-skill-errors
  - build-run
  locator: metax_atomic_skills/skills/lmcache-build-verify/SKILL.md#L193-L247; metax_atomic_skills/skills/lmcache-build-verify/scripts/run.py#L18-L63
  note: 合同错误码与对应症状：SOURCE_MISMATCH（构建前源码 HEAD/tree 已变，重新取快照）；PATH_SCOPE（工作/产物在源码树内，移到源码外）；ENV_MISSING（env.sh 或既有 torch/setuptools/wheel/MACA 路径缺失，先修环境）；ENV_INVALID（source env.sh 未产出可用环境）；BUILD_FAILED（构建步骤非零退出，查看对应 step 日志与 run.json）；BUILD_OUTPUT_INVALID（wheel 数量非 1 或缺少唯一 .dist-info/METADATA）；VERSION_EXPECTATION_MISSING/VERSION_MISMATCH（未给期望或 wheel Version 不等）；EXTENSION_MISSING（wheel 内无匹配原生扩展，说明编译未产生产物或包布局不符）；LOAD_FAILED（安装后包/扩展导入失败或版本不符）；STALE_EXTENSION（import 加载的扩展与刚构建 wheel 内摘要不同，通常旧安装残留/PYTHONPATH 指向另一处）；STALE_PACKAGE（包与扩展来自不同安装目录）；STALE_PLAN（plan 与当前请求/源码不一致）；TIMEOUT（步骤超时先检查原作业与副作用再重试）；另有 ARTIFACT_MISMATCH/ARTIFACT_MISSING/IO_ERROR 等产物校验/IO 错误。
- id: scope-example
  kind: code
  section: 适用范围与例子
  scope:
    platforms: any
  evidence:
  - build-run
  - build-skill-errors
  locator: metax_atomic_skills/skills/lmcache-build-verify/scripts/run.py#L44-L63; metax_atomic_skills/skills/lmcache-build-verify/SKILL.md#L193-L247
  note: 该模式适用于任意 Python 原生扩展 wheel 的“产物—安装—加载”同源核对，不依赖 MetaX 硬件或框架：源码快照（HEAD+tree digest）→ 产物目录在源码外 → 期望版本（显式值或固定规则）→ 恰好一个 wheel 与一个 METADATA → wheel 内扩展摘要 → no-deps/force-reinstall 安装 → import 后包版本、扩展摘要、包/扩展同目录三项核对。示例中的扩展路径 lmcache/c_ops*.so|.pyd 与规则 base+maca（base_version+'+maca'+build_version）是来源案例，通用实现需按目标包名、版本规则与扩展路径替换，并按实际 wheel 成员布局核对；安装使用 --no-deps --force-reinstall 隔离依赖树与旧版本残留。
- id: boundary
  kind: doc
  section: 与来源卡关系及边界
  scope:
    platforms: any
  evidence:
  - build-run
  - build-skill-errors
  locator: metax_atomic_skills/skills/lmcache-build-verify/scripts/run.py#L18-L63; metax_atomic_skills/skills/lmcache-build-verify/SKILL.md#L193-L247
  note: 与来源卡关系：LMCache 专属的 env.sh、MACA_AI_VERSION、requirements 适配与 csrc/flags 规则在 lmcache-metax-adaptation-and-build 卡。本卡规则摘自 lmcache-build-verify 源码/合同，本卡未实际构建或安装任何 wheel，也未验证其他构建后端（如 hatchling/flit）的产物布局；示例中的扩展成员匹配与版本规则带来源包特殊性，迁移时须替换。检查只验证本地产物/加载同源，不替代安全签名或来源供应链审计；不修改全局 pip 配置、不安装驱动。
---
# Python wheel 产物与加载溯源校验

本卡从 `lmcache-build-verify` 的脚本与合同抽出**通用**的 Python wheel 产物与加载溯源校验规则，适用于任何自带原生扩展的包在构建、安装与 import 排查时的“产物—加载同源”核对。示例里的 `lmcache/c_ops*.so|.pyd` 与 `+maca` 版本规则来自来源案例，不代表通用包必须使用相同名称或后缀；本卡未实际构建/安装任何 wheel。

**结论与跳转**：排查“安装后 import 到的不是刚构建的扩展”时，按本卡的源码快照→wheel 版本/扩展摘要→安装后加载摘要与同目录核对顺序定位；若问题出在 LMCache 专用的 `+maca` 版本注入、requirements 或 csrc/flags，跳转到 [LMCache 的 MetaX 适配与构建验证](lmcache-metax-adaptation-and-build.md)，不要把来源案例的扩展路径和版本规则硬套到其他包。

## 构建产物与安装加载检查链

来源实现（`lmcache-build-verify/scripts/run.py:18-63`）按以下顺序校验，任一失败即停止并分类：

1. **源码快照绑定**：请求携带 `source_sha` 与 `tree_digest`，构建前当前 repo 必须与之一致（`SOURCE_MISMATCH`）；工作目录/产物目录 `work_dir` 不得位于源码 checkout 内部（`PATH_SCOPE`）；`env.sh` 必须存在（`ENV_MISSING`）。
2. **版本期望**：调用方必须给 exact `value`，或给规则（来源示例 `rule=="base+maca"` 时 `expected = base_version + '+maca' + build_version`）；否则 `VERSION_EXPECTATION_MISSING`。
3. **构建 wheel**：`<python> -m pip wheel --no-deps --no-build-isolation --wheel-dir <run_dir>/wheel <repo>`（默认 timeout 1800）。`--no-deps` 不解析依赖，`--no-build-isolation` 不创建临时 build 环境。
4. **产物数量与布局**：`wheel_dir` 必须恰好包含 1 个 `.whl`（`BUILD_OUTPUT_INVALID`）。
5. **METADATA 版本**：用 `zipfile` 打开 wheel，要求恰好 1 个 `*.dist-info/METADATA` 成员（否则 `BUILD_OUTPUT_INVALID`）；读取以 `"Version: "` 开头的行并 strip，必须严格等于 expected（`VERSION_MISMATCH`）。
6. **原生扩展成员**：要求 wheel 内存在匹配原生扩展的成员（示例 `n.startswith('lmcache/c_ops') and n.endswith(('.so', '.pyd'))`，缺失则 `EXTENSION_MISSING`），并用 `hashlib.sha256(z.read(n))` 计算每个成员摘要，记录 `{basename: sha256}`。
7. **安装**：`<python> -m pip install --no-deps --force-reinstall <wheel>`（默认 timeout 1800），避免补依赖与旧安装残留。
8. **加载与版本**：用 python_probe 导入目标包与扩展模块，要求包版本等于 expected 且扩展可导入（否则 `LOAD_FAILED`）。
9. **扩展同源**：`loaded_extension.module_file` 的 basename 必须在期望映射中，且磁盘文件 sha256 等于 wheel 内同名成员摘要（否则 `STALE_EXTENSION`，说明 import 到的不是刚构建的扩展）。
10. **包/扩展同目录**：扩展文件父目录必须等于包模块文件父目录（否则 `STALE_PACKAGE`，说明包与扩展来自不同安装位置）。

每一步的 argv、起止时间、退出码与脱敏日志写入 `run_dir/<step>.log`，`run.json` 记录 `source`、`expected_version`、`steps`、`artifacts`；超时步骤标 `UNKNOWN` 并提示先检查原作业，不自动重复写操作。

## 失败分类与排查

| 错误码 | 典型原因 | 排查/处置 |
|---|---|---|
| `SOURCE_MISMATCH` | 构建前源码 HEAD/tree 变化 | 重新冻结源码快照与 plan |
| `PATH_SCOPE` | 工作目录或产物落在源码树内 | 移到源码 checkout 之外 |
| `ENV_MISSING` / `ENV_INVALID` | `env.sh` 缺失、source 失败或既有 torch/setuptools/wheel/MACA 路径缺失 | 先修复环境，不盲目重试构建 |
| `BUILD_FAILED` | 某构建步骤非零退出 | 查看对应 step 日志与 `run.json` |
| `BUILD_OUTPUT_INVALID` | wheel 数量不是 1，或 `.dist-info/METADATA` 缺失/不唯一 | 清理旧产物后重建，核对构建后端输出布局 |
| `VERSION_EXPECTATION_MISSING` / `VERSION_MISMATCH` | 未给期望版本/规则，或 wheel Version 不等 | 核对版本注入逻辑与期望值 |
| `EXTENSION_MISSING` | wheel 未包含匹配的原生扩展 | 检查编译产物是否被打包、包路径/后缀是否匹配 |
| `LOAD_FAILED` | 安装后导入失败或版本不符 | 检查安装解释器、依赖与二进制兼容性 |
| `STALE_EXTENSION` | import 到的扩展并非新 wheel 内那份 | 检查旧安装残留、`PYTHONPATH`、多环境、是否真的 force-reinstall |
| `STALE_PACKAGE` | 包与扩展来自不同安装目录 | 统一卸载后仅从新 wheel 安装 |
| `STALE_PLAN` | plan 与当前请求/源码不一致 | 重新生成 plan |
| `TIMEOUT` | 步骤超时 | 先观察已有运行与副作用，再决定是否重试 |

合同列出的错误码还包括 `ARTIFACT_MISMATCH`、`ARTIFACT_MISSING`、`COMMAND_FAILED`、`CONCURRENT_CHANGE`、`CONNECTION_MISSING`、`DEPENDENCY_MISSING`、`IO_ERROR`、`INVALID_INPUT`、`JOB_UNCERTAIN`、`LOAD_MISMATCH`、`MISSING_RUNTIME`、`NOT_REPOSITORY`、`REF_MISSING` 等，分别对应产物校验、执行环境、并发变化与状态不明（`lmcache-build-verify/SKILL.md:193-247`）。

## 适用范围与例子

- **通用模式**：源码快照指纹（HEAD + tree digest）→ 产物/工作目录在源码外 → 版本期望（显式值或规则）→ 恰一 wheel 与恰一 METADATA → wheel 内扩展摘要 → `--no-deps --force-reinstall` 安装 → import 后核对版本、扩展摘要、包/扩展同目录。此模式不依赖 MetaX 硬件、框架或特定 CDN，可用于任何 Python 原生扩展发布与加载排障。
- **来源示例**：`expected` 规则 `base_version + '+maca' + build_version` 与扩展匹配 `lmcache/c_ops*.so|.pyd` 来自 LMCache 的构建验证；通用使用时需替换为目标包的版本规则与扩展路径。不同构建后端（如 setuptools/hatchling/flit）的 wheel 成员布局可能不同，应以实际解包的成员为准。
## 与来源卡关系及边界

- **与来源卡关系**：若你处理的是 LMCache 专属的 env.sh、`MACA_AI_VERSION`、requirements 适配或 csrc/flags 规则，跳转到 [LMCache 的 MetaX 适配与构建验证](lmcache-metax-adaptation-and-build.md)；本卡只保留与硬件无关的产物/加载校验。
- **边界**：只证明本地产物与当前 import 同源，不提供签名/供应链安全；不修改全局 pip 配置、不安装驱动；本卡未实际构建/安装任何 wheel，未验证其他构建后端。

## 相关卡

- [LMCache 的 MetaX 适配与构建验证](lmcache-metax-adaptation-and-build.md)
- [PyTorch 自定义算子接入契约](torch-custom-op-contract.md)
- [MACA 构建环境变量、cu-bridge 工具链与容器设备注入](../../../kernel/shared/guides/maca-environment-and-build-vars.md)
- [MACA 版本探测与依赖证据](../../../kernel/shared/guides/maca-version-evidence-and-alignment.md)
