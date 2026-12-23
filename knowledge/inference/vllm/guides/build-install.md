---
type: Guide
title: vLLM-MetaX 构建与安装：容器内 wheel / editable 两条路线、env.sh 与导入同源校验
description: 基于 vllm-metax-build-install 脚本与参考说明容器内重建/安装本地 vLLM-metax 的 wheel 路线（env.sh → use_existing_metax.py → apt/PyPI 内网镜像装 build 与 requirements/build.txt → python -m build -w -n → pip install --force-reinstall --no-deps）与 editable 路线（先卸载再 pip install -v -e . --no-build-isolation --no-deps，仅 --with-deps 才补依赖），以及安装前后 HEAD 记录、__file__/importlib.metadata.version/register()==MacaPlatform 验收、版本串 g<hash> 与源码 HEAD 比对和常见失败检查；内网主机名与个人默认路径不写入正文。
tags:
- task.implementation
- task.debugging
- topic.compilation
- topic.tooling
- topic.deployment
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: build-skill-modes
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-metax-build-install/SKILL.md#L1-L79
  role: primary
- key: build-skill-scripts
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-metax-build-install/SKILL.md#L113-L182
  role: primary
- key: rebuild-sh
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-metax-build-install/scripts/rebuild_vllm_metax.sh#L1-L109
  role: implementation
- key: editable-sh
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-metax-build-install/scripts/dev_install_editable.sh#L1-L91
  role: implementation
- key: verify-sh
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-metax-build-install/scripts/verify_vllm_metax_import.sh#L1-L59
  role: implementation
- key: step0-hash
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step0-checklist-and-templates.md#L21-L65
  role: reference
aliases:
- vllm-metax build install
- rebuild_vllm_metax
- dev_install_editable
- vllm_metax editable install
- vllm_metax wheel install
platforms:
- c500
- c550
- c600u
claims:
- id: two-routes
  kind: doc
  section: 两条安装路线与适用场景
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - build-skill-modes
  - build-skill-scripts
  locator: vllm_opt_skill/skills/vllm-metax-build-install/SKILL.md#L22-L79
  note: 脚本提供 wheel 与 editable 两条路线且建议按改动类型选择、不要混用：wheel 适合验证最终安装包、改打包逻辑/entry point/依赖、需要固定可分发的安装结果；editable 适合高频改 vllm_metax/*.py、patch/customized/models/envs.py，避免每次 build wheel。默认原则：不默认重装依赖树、用 --no-deps 避免去公网补依赖、不直接手改 site-packages、脚本只把当前 checkout 接入容器不修改源码、安装前后记录目标仓库 git rev-parse HEAD（及回退 tag）、若依赖模型专项 env var 则安装后校验与 benchmark 前显式记录取值。最终安装验证优先 wheel，Python 级迭代优先 editable。
- id: wheel-flow
  kind: code
  section: wheel 模式流程与验收
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - rebuild-sh
  - build-skill-scripts
  locator: vllm_opt_skill/skills/vllm-metax-build-install/scripts/rebuild_vllm_metax.sh#L44-L109; vllm_opt_skill/skills/vllm-metax-build-install/SKILL.md#L113-L158
  note: rebuild_vllm_metax.sh 接受 --container/--repo（脚本内置仅为示例默认值，必须显式覆盖）。流程：preflight 检查 repo、env.sh、use_existing_metax.py、requirements/build.txt、python/pip；容器内把 apt sources 指向内网镜像（主机名正文省略）并在缺 git 时 apt update && apt install -y git；git config --global --add safe.directory <repo>；记录/检查 HEAD（按 SKILL 要求前后各记录一次）；source ./env.sh；python use_existing_metax.py；用内网 PyPI 源 pip install build 与 pip install -r requirements/build.txt（--index-url/--trusted-host 传入，主机名省略）；python -m build -w -n；确认 dist/*.whl 存在；PIP_INDEX_URL/PIP_TRUSTED_HOST 下 pip install --force-reinstall --no-deps dist/*.whl；验证 import vllm_metax、__file__、__version__、importlib.metadata.version('vllm_metax')、register() 与 pip show。
- id: editable-flow
  kind: code
  section: editable 模式流程与验收
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - editable-sh
  - build-skill-scripts
  locator: vllm_opt_skill/skills/vllm-metax-build-install/scripts/dev_install_editable.sh#L49-L91; vllm_opt_skill/skills/vllm-metax-build-install/SKILL.md#L129-L165
  note: dev_install_editable.sh 同样接受 --container/--repo 与可选 --with-deps。preflight 检查 repo/env.sh/use_existing_metax.py 与 python/pip；git safe.directory；source env.sh；python use_existing_metax.py；先执行 pip uninstall -y vllm_metax || true；默认 pip install -v -e . --no-build-isolation --no-deps（仅 --with-deps 时去掉 --no-deps，允许 pip 解析依赖）；随后导入打印 vllm_metax.__file__、__version__、md.version、register()。验收额外要求 __file__ 指向目标源码仓而非 site-packages、修改 Python 文件后重启 Python 进程即生效、默认不改动容器既有依赖树、安装流程不引入新的源码修改（工作树变化须停止并确认来源）。
- id: verify-hash
  kind: code
  section: 导入校验与同源哈希
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - verify-sh
  - step0-hash
  - build-skill-scripts
  locator: vllm_opt_skill/skills/vllm-metax-build-install/scripts/verify_vllm_metax_import.sh#L41-L59; vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step0-checklist-and-templates.md#L21-L65; vllm_opt_skill/skills/vllm-metax-build-install/SKILL.md#L150-L165
  note: verify_vllm_metax_import.sh 在容器内打印 vllm.__version__、vllm_metax.__file__、importlib.metadata.version('vllm_metax')、m.register() 结果，并用 Path(m.__file__).resolve().is_relative_to(repo.resolve()) 输出 in_repo。step0 检查容器 pip show vllm_metax 的 Version 与 Location：Version 形如 0.17.0+g14d1f8.dYYYYMMDD.maca...，取 g<hash> 段与源码 HEAD 短 hash 比对；不相等说明容器跑的不是源码当前 commit，源码改动后必须 pip install -e . 或重装 wheel，否则 import 仍是旧版本、优化看不到效果。wheel 验收要求 dist/*.whl 生成、安装成功、前后 HEAD 与预期一致（变化须解释）、import vllm_metax 成功、metadata.version 为新版本、register() 返回 vllm_metax.platform.MacaPlatform。
- id: failure-boundary
  kind: doc
  section: 失败排查与边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - build-skill-scripts
  - rebuild-sh
  - editable-sh
  locator: vllm_opt_skill/skills/vllm-metax-build-install/SKILL.md#L167-L182; vllm_opt_skill/skills/vllm-metax-build-install/scripts/rebuild_vllm_metax.sh#L4-L8; vllm_opt_skill/skills/vllm-metax-build-install/scripts/dev_install_editable.sh#L4-L8
  note: 构建失败优先检查 env.sh 是否正确加载、容器内 MetaX apt 源是否可访问、内网 pip 源是否可访问、git 是否缺失、当前源码分支是否与容器内 vllm==0.17.0 兼容；保留完整日志按报错定位，不要先切回 editable。editable 安装后若仍指向 site-packages，检查是否真的执行 pip uninstall -y vllm_metax、当前 Python 解释器是否与安装时一致、是否有额外 PYTHONPATH 污染、容器内是否多个环境。脚本内置的 --container/--repo 默认值是示例性个人环境值，使用前必须传入实际值；本卡不复制这些默认路径/容器名，也不复制内网镜像主机名。与 VLLM_TARGET_DEVICE=empty 从 vLLM 源码构建插件的路线可能属于不同场景（见 SGLang/vLLM 差异卡与构建环境卡），需按目标 checkout 复核。
---
# vLLM-MetaX 构建与安装

本卡整理 `vllm_metax-build-install` 的参考说明与三个容器脚本，覆盖修改 `vllm_metax` 源码（Python 代码、setup.py/env.sh、plugin 注册或打包逻辑）后在容器内重新构建/安装并验证实际导入来源的两条路线。脚本默认值含个人容器名与宿主路径，本文不复制这些默认值；内网 apt/PyPI 镜像主机名也不写入正文。本卡无实测。

**结论与跳转**：只改 `vllm_metax` Python 代码时选 editable，需要验证可分发产物选 wheel，并始终用 `__file__`、metadata 版本与 `g<hash>` 校验实际导入同源；如果你做的是上游 `vLLM` + `vLLM-metax` 双仓源码构建，而不是当前 checkout 的容器内重装，跳转到 [MACA 构建环境变量、cu-bridge 工具链与容器设备注入](../../../kernel/shared/guides/maca-environment-and-build-vars.md)；若要先采集主机/容器的 SDK 与版本证据，跳到 [MACA 版本探测与依赖证据](../../../kernel/shared/guides/maca-version-evidence-and-alignment.md)。

## 两条安装路线与适用场景

按改动类型选择，不混用（`vllm-metax-build-install/SKILL.md:22-79`）：

- **wheel 模式**（`scripts/rebuild_vllm_metax.sh`）：验证最终安装包、修改打包逻辑/entry point/依赖、需要固定且可分发的安装结果时使用。
- **editable 模式**（`scripts/dev_install_editable.sh`）：高频修改 `vllm_metax/*.py`、`patch/`、`customized/`、`models/`、`envs.py`，想避免每次 build wheel 时使用。
- 安装后用 `scripts/verify_vllm_metax_import.sh` 确认当前导入来源。

默认原则：不要默认重新安装依赖树；不要让 `pip install dist/*.whl` 去公网补依赖，优先 `--no-deps`；不要直接手改 `site-packages`；脚本职责是把当前 checkout 接入容器，不负责修改源码内容；安装前后都记录目标仓库 `git rev-parse HEAD`（若已创建回退 tag，也记录 tag 名与 commit）；若优化依赖模型专项 env var，安装后校验与 benchmark 前都要显式记录取值。最终安装验证优先 wheel，Python 级迭代优先 editable。

## wheel 模式流程与验收

`scripts/rebuild_vllm_metax.sh`（`rebuild_vllm_metax.sh:44-109`、`SKILL.md:113-158`）接受 `--container <name>` 与 `--repo <path>`（脚本内默认是示例个人环境，必须覆盖）：

1. **Preflight**：容器内检查 `--repo` 目录、`env.sh`、`use_existing_metax.py`、`requirements/build.txt` 存在，打印 `python --version` 与 `pip --version`。
2. **apt 源与 git**：将 `/etc/apt/sources.list` 改为内部 apt 镜像（主机名正文省略）的 jammy 主/更新/backports/security 源；若容器无 `git` 则 `apt update && apt install -y git`，再打印 `git --version`。
3. **构建 wheel**：`git config --global --add safe.directory <repo>`；进入 repo；`source ./env.sh`；`python use_existing_metax.py`；用内网 PyPI 源（`-i <index-url> --trusted-host <host>`，主机名省略）执行 `python -m pip install build` 与 `pip install -r requirements/build.txt`；`python -m build -w -n`；`ls -1 dist/*.whl`。
4. **重装 wheel**：`PIP_INDEX_URL=<...> PIP_TRUSTED_HOST=<...> pip install --force-reinstall --no-deps dist/*.whl`。
5. **验证**：导入 `vllm_metax`，打印 `__file__`、`getattr(m,'__version__',None)`、`importlib.metadata.version('vllm_metax')`、`m.register()`；再 `pip show vllm_metax`。
6. **HEAD 记录**：SKILL 要求安装前后记录仓库 HEAD；若前后 HEAD 与预期 revision 不一致必须明确解释原因（脚本主体当前在 preflight/构建段不打印 HEAD，实践时应按 SKILL 补记）。

**验收标准**（`SKILL.md:150-165`）：`dist/*.whl` 成功生成；`pip install --force-reinstall --no-deps dist/*.whl` 成功；安装前后 HEAD 与预期一致；`import vllm_metax` 成功；`importlib.metadata.version("vllm_metax")` 返回新版本；`vllm_metax.register()` 返回 `vllm_metax.platform.MacaPlatform`；安装流程本身不应引入新的源码修改（工作树变化须停止并确认来源）。

## editable 模式流程与验收

`scripts/dev_install_editable.sh`（`dev_install_editable.sh:49-91`、`SKILL.md:129-165`）接受 `--container`、`--repo` 与可选 `--with-deps`：

1. **Preflight**：容器内检查 repo 目录、`env.sh`、`use_existing_metax.py`、python/pip 版本。
2. **安装**：`git config --global --add safe.directory <repo>`；进入 repo；`source ./env.sh`；`python use_existing_metax.py`；`pip uninstall -y vllm_metax || true`；默认执行 `PIP_INDEX_URL=<...> PIP_TRUSTED_HOST=<...> pip install -v -e . --no-build-isolation --no-deps`；只有显式 `--with-deps` 才去掉 `--no-deps` 允许 pip 补依赖。
3. **验证**：导入 `vllm_metax` 并打印 `__file__`、`__version__`、metadata version 与 `register()`。

**验收标准**：`vllm_metax.__file__` 指向目标源码仓而非 `site-packages`；修改 Python 文件后重启 Python 进程即可观察到新行为；默认不改动容器内既有依赖树；安装流程不引入新源码修改。若 editable 后导入路径仍指向 `site-packages`，优先检查：是否真的执行 `pip uninstall -y vllm_metax`、当前 Python 解释器是否与安装时一致、是否有额外 `PYTHONPATH` 污染、容器内是否存在多个环境（`SKILL.md:177-182`）。

## 导入校验与同源哈希

`scripts/verify_vllm_metax_import.sh` 在容器内执行（`verify_vllm_metax_import.sh:41-59`）：

```python
import importlib, importlib.metadata as md, vllm
from pathlib import Path
repo = Path('<repo>').resolve()
m = importlib.import_module('vllm_metax')
mod_path = Path(m.__file__).resolve()
print('vllm_version', vllm.__version__)
print('vllm_metax_file', mod_path)
print('vllm_metax_version', md.version('vllm_metax'))
print('register', m.register())
print('in_repo', mod_path.is_relative_to(repo))
```

`vllm-sota-humanize-loop` 的 step0 进一步把容器安装版本与源码 commit 绑定（`step0-checklist-and-templates.md:39-51`）：

- 执行 `pip show vllm_metax | grep -E "Version|Location"`；`Version` 形如 `0.17.0+g14d1f8.dYYYYMMDD.maca...`，读出 `g<hash>` 段。
- 若 `g<hash>` 不等于源码 `git rev-parse HEAD` 的短 hash，说明容器里跑的不是当前源码 commit；源码改动后必须 `pip install -e .` 或重装 wheel，否则 `import vllm_metax` 仍加载旧版本，优化看不到效果；相等则 baseline 与源码同源。
- step0 还要求源码 git 状态无 tracked 修改（或用户明确同意 reset）、`.humanize*` 在 `.gitignore`、记录 HEAD 与 tag/branch，以及 CLI flag 规范化为全 hyphen（如 `--random-input-len`、`--max-model-len`、`--num-prompts`、`--gpu-memory-utilization`），否则记为 blocker。

## 失败排查与边界

- **构建失败优先检查**（`SKILL.md:167-176`）：`env.sh` 是否正确加载；容器内 MetaX apt 源是否可访问；内网 pip 源是否可访问；`git` 是否缺失；当前源码分支是否与容器内 `vllm==0.17.0` 兼容。失败时保留完整日志并按报错定位，不要先切回 editable。
- **环境/路径假设**：脚本通过 `docker exec <container> bash -lc` 操作既有容器，不创建容器；`--container`/`--repo` 必须显式传入，脚本内的默认值只是个人环境示例，本卡已省略。`env.sh` 与 `use_existing_metax.py` 的具体内容不在本来源中，执行前应检查其行为。
- **与其它路线的关系**：本卡描述的是 `vLLM-metax` 仓库自构建/自安装；与从上游 `vLLM` 源码通过 `VLLM_TARGET_DEVICE=empty` 构建插件或 `maca-vllm-source-build` 的双仓构建流程属于不同场景，需按目标 checkout 与文档复核（见 [SGLang 构建差异与工具链](../../sglang/guides/build.md) 与 [MACA 构建环境变量](../../../kernel/shared/guides/maca-environment-and-build-vars.md)）。
- **未验证**：本卡未执行任何容器构建/安装/导入；版本串格式、容器内 vLLM 版本兼容结论与内网镜像可达性均来自源仓文档/脚本，需在目标环境复核。

## 相关卡

- [MACA 构建环境变量、cu-bridge 工具链与容器设备注入](../../../kernel/shared/guides/maca-environment-and-build-vars.md)
- [MACA 版本探测与依赖证据](../../../kernel/shared/guides/maca-version-evidence-and-alignment.md)
- [SGLang 构建差异与工具链](../../sglang/guides/build.md)
- [SGLang 分支差异](../../sglang/guides/differences.md)
- [mxcc 编译器与 MACA 目标](../../../kernel/shared/guides/mxcc.md)
- [vLLM-MetaX 插件入口点](plugin-registration/entrypoints.md)
- [vLLM-MetaX 平台配置钩子](platform-hooks/platform-config.md)
