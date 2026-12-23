---
type: Guide
title: LMCache 的 MetaX 适配与构建验证：7 类源码适配规则、env.sh/+maca 版本、wheel 与 c_ops 溯源检查
description: '整理 lmcache-source-adapt 与 lmcache-build-verify 两个 skill：7 类适配规则（csrc __CUDA_ARCH__ guard 剥离保留 #else、env.sh 模板、requirements 按表注释、setup.py base_version+MACA_AI_VERSION 生成 +maca 版本、CUDAExtension cxx/nvcc 追加 -U__CUDA_NO_HALF_* flags、受管路径与 history/NEEDS_USER 机制），plan/apply 绑定与历史参考 diff，以及构建验证六阶段（env.sh 环境、mx-smi -L、torch cuda 断言、pip wheel --no-deps --no-build-isolation、METADATA Version、lmcache/c_ops 扩展摘要与同目录校验）。'
tags:
- task.migration
- task.implementation
- task.validation
- topic.kv_cache
- topic.compilation
- topic.tooling
- task.lookup
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: patterns-meta
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/lmcache-source-adapt/scripts/patterns.py#L1-L19
  role: primary
- key: patterns-env
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/lmcache-source-adapt/scripts/patterns.py#L84-L151
  role: implementation
- key: patterns-csrc
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/lmcache-source-adapt/scripts/patterns.py#L180-L231
  role: implementation
- key: patterns-req
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/lmcache-source-adapt/scripts/patterns.py#L246-L303
  role: implementation
- key: patterns-setup
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/lmcache-source-adapt/scripts/patterns.py#L306-L399
  role: implementation
- key: patterns-compile
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/lmcache-source-adapt/scripts/patterns.py#L402-L456
  role: implementation
- key: adapt-run
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/lmcache-source-adapt/scripts/run.py#L15-L88
  role: implementation
- key: adapt-exec
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/lmcache-source-adapt/references/execution.md#L3-L4
  role: constraint
- key: build-run
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/lmcache-build-verify/scripts/run.py#L10-L63
  role: implementation
- key: build-exec
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/lmcache-build-verify/references/execution.md#L1-L10
  role: constraint
aliases:
- LMCache MetaX fork
- lmcache-source-adapt
- lmcache-build-verify
- MACA_AI_VERSION +maca
- __CUDA_NO_HALF_OPERATORS__
platforms:
- c500
- c550
- c600u
claims:
- id: adapt-rules-overview
  kind: code
  section: 七类适配规则与漂移处理
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - patterns-meta
  - patterns-env
  - patterns-csrc
  - patterns-req
  - patterns-setup
  - patterns-compile
  locator: metax_atomic_skills/skills/lmcache-source-adapt/scripts/patterns.py#L1-L19,L84-L151,L180-L231,L306-L399,L402-L456
  note: 'patterns.py docstring 自述规则归纳自 MetaX LMCache fork 历史上 13 次 Adapt version X.Y.Z support 提交（0.3.11→0.5.2），不匹配 anchors 的文件报 NEEDS_USER 而不盲改；脚本无网络，只操作 --repo-dir。七类规则：1) csrc/**/*.cu 删除两臂 #ifdef __CUDA_ARCH__ ... #else ... #endif 块并只保留 #else 分支，嵌套/非两臂由 run.check_guards 判为 NEEDS_USER；2) 生成规范 env.sh；3) 按表注释 requirements 中厂商专属依赖（详见 requirements 规则）；4) setup.py 更新/注入 base_version、build_number=MACA_AI_VERSION（默认 0.0.0.0）、version=f''{base_version}+maca{build_number}'' 并传 version=version；5) setup_extensions/build_profiles/cuda.py（否则 setup.py 中含 CUDAExtension）的 cxx 与 nvcc 列表同时追加 -U__CUDA_NO_HALF_OPERATORS__、-U__CUDA_NO_HALF_CONVERSIONS__、-U__CUDA_NO_HALF2_OPERATORS__；6) MANAGED_PATHS 限制可触碰路径为 env.sh、setup.py、setup_extensions/build_profiles/cuda.py、四个 requirements 文件及 csrc/*.cu；7) 历史 “Adapt version” 提交 diff 作为参考产物保存，未知项进入 unresolved。env.sh 模板为 export MACA_PATH=${1}、CUCC_PATH=${MACA_PATH}/tools/cu-bridge、CUDA_PATH=${CUCC_PATH}、PATH 前置 ${CUDA_PATH}/bin、${MACA_PATH}/mxgpu_llvm/bin、${MACA_PATH}/bin、${CUCC_PATH}/tools、${CUCC_PATH}/bin，LD_LIBRARY_PATH
    前置 ${MACA_PATH}/lib、${MACA_PATH}/ompi/lib、${MACA_PATH}/mxgpu_llvm/lib，并 export BUILD_WITH_CUDA=1；注意其 CUDA_PATH 与 vLLM/SGLang 构建脚本默认值不同。'
- id: requirements-rules
  kind: code
  section: requirements 清理规则明细
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - patterns-env
  - patterns-req
  locator: metax_atomic_skills/skills/lmcache-source-adapt/scripts/patterns.py#L91-L117,L246-L303
  note: REQUIREMENTS_RULES 按文件给出 confirmed 正则（行首匹配、strip 后，命中即行首加 "# " 注释）与 uncertain 正则（列入 NEEDS_USER 交人工决定）；未命中但命中 DRIFT_HINTS=(cuda|nvidia|cupy|nvtx|cufile|nixl|xformers|^torch\b，忽略大小写) 的行也列入 NEEDS_USER（疑似上游新增厂商依赖）。已确认规则：requirements/common.txt 注释 cufile-python、nvtx、torch、transformers>=...；uncertain 为 huggingface_hub>=...。requirements/cuda.txt 注释 -r cuda13_core.txt、-r nixl.txt、ray>=...、nvidia-ml-py*、torch、torchvision、xformers。requirements/cuda12_core.txt 注释 cupy-cuda12x、nixl-cu12*、nixl ;...、nixl。requirements/cuda13_core.txt 注释 cupy-cuda13x、nixl-cu13*、nixl>=...。文件缺失记 NOT_PRESENT；无待处理项记 ALREADY_DONE。
- id: setup-version-flags
  kind: code
  section: setup.py 版本后缀与半精度编译 flags
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - patterns-setup
  - patterns-compile
  - patterns-env
  locator: metax_atomic_skills/skills/lmcache-source-adapt/scripts/patterns.py#L129-L147,L306-L399,L402-L456
  note: 'adapt_setup_py 优先匹配 base_version = "..." 并替换为目标版本；若无该行则在 \ndef _read_requirements( 锚点前插入 base_version = "<target>"、build_number = os.environ.get(''MACA_AI_VERSION'', ''0.0.0.0'')、version = f''{base_version}+maca{build_number}'' 三行（缺 import os 时在文件头补 import os）；找不到锚点记 NEEDS_USER。随后把 setup() 中的 version=<expr>, 替换为 version=version, 或向 setup( 调用插入；找不到 setup( 记 NEEDS_USER。adapt_compile_flags 依次查找 setup_extensions/build_profiles/cuda.py 与 setup.py 中含 CUDAExtension( 的文件，用正则匹配 "cxx": [...] 与 "nvcc": [...] 两段，缺失任一锚点且 HALF_FLAGS 不全在文本中则 NEEDS_USER；两段均合并 HALF_FLAGS（-U__CUDA_NO_HALF_OPERATORS__、-U__CUDA_NO_HALF_CONVERSIONS__、-U__CUDA_NO_HALF2_OPERATORS__）并去重，已有则 ALREADY_DONE。env.sh 模板见上；LMCache env.sh 的 CUDA_PATH=${CUCC_PATH} 与 vLLM/SGLang 构建脚本变体不同，迁移时应记录所用变体。'
- id: plan-apply-binding
  kind: code
  section: plan/apply 绑定、历史参考 diff 与未决项
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - adapt-run
  - adapt-exec
  locator: metax_atomic_skills/skills/lmcache-source-adapt/scripts/run.py#L15-L88; metax_atomic_skills/skills/lmcache-source-adapt/references/execution.md#L3-L4
  note: 输入 operation 仅 plan/apply，target_version 匹配 ^\d+\.\d+\.\d+(?:[a-zA-Z0-9.+-]*)?$，work_dir 必须在源码 checkout 之外（PATH_SCOPE）；要求完整历史（shallow 报 SHALLOW_HISTORY）；base_ref 默认 v<target_version>，要求 base 是 HEAD 祖先（merge-base --is-ancestor，否则 BASE_MISMATCH）；base..HEAD 已提交改动与当前 dirty 路径都必须落在受管路径（env.sh/setup.py/cuda.py/4 个 requirements/csrc/*.cu），否则 PATH_SCOPE；受管路径不得为符号链接。用 git log --all --grep='Adapt version' -i 找历史提交（排除当前 HEAD），把首个提交对受管路径的 show --patch 保存为 reference-<sha>.patch，无历史参考进入 unresolved（history-reference）。影子临时副本上应用规则；嵌套/不支持 guard 被跳过并记 NEEDS_USER；NEEDS_USER 与 NOT_PRESENT（仅 setup.py/csrc/）需 resolutions（规则 id 含 category:file:digest8，绑定 file_digest/decision/reason；decision=keep 仅适用于 requirements 的不确定行）才能 RESOLVED；否则 status=NEEDS_INPUT 并带 NEEDS_RESOLUTION。plan 前后校验 tree_digest/head_sha/index_digest 不变，否则 CONCURRENT_CHANGE。apply 必须提供与当前任务一致的 plan_ref（kind/repo_dir/target_version/base_sha）、expected_tree_digest 与 source digests 与 HEAD/index 全部匹配（STALE_PLAN/PLAN_MISMATCH）、changes/resolutions
    与重算一致且无 unresolved，写入前再次校验 snapshot，原子写入变更；本脚本不提交代码；输出 plan、diff patch、history patch 等 artifacts。
- id: build-verify
  kind: code
  section: 构建验证六阶段与溯源校验
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - build-run
  - build-exec
  locator: metax_atomic_skills/skills/lmcache-build-verify/scripts/run.py#L10-L63; metax_atomic_skills/skills/lmcache-build-verify/references/execution.md#L1-L10
  note: 'lmcache-build-verify 的 operation 为 plan/execute；work_dir 必须在源码树外（PATH_SCOPE）；source head_sha 与 tree_digest 必须匹配请求（SOURCE_MISMATCH）；env.sh 必须存在（ENV_MISSING）；maca_path 与 python_executable 需为绝对路径；plan spec 含 repo_dir/source_sha/tree_digest/maca_path/python_executable/build_version 与 env_sha256=sha(env.sh)，execute 时读取 plan_ref 必须精确等于 spec（STALE_PLAN）。expected_package_version_or_rule 必须给精确 value 或 rule=base+maca（此时 expected=base_version+''+maca''+build_version），否则 VERSION_EXPECTATION_MISSING。环境构造：bash -c ''set -e; source "$1" "$2"; exec "$3" -c "import os,json; print(json.dumps(dict(os.environ)))"'' build-env <repo>/env.sh <maca_path> <python>，解析失败 ENV_INVALID，并把 MACA_AI_VERSION 设为 build_version。六阶段：1) mx-smi -L；2) python_probe 检查 torch 含 cuda 符号、setuptools、wheel；3) torch-device 执行 python -I -c ''import torch; assert torch.cuda.is_available(); print(torch.cuda.get_device_name(0))''；4) wheel-build 执行 pip wheel --no-deps --no-build-isolation --wheel-dir <run_dir>/wheel <repo>（默认 timeout
    1800），要求 wheel_dir 恰一个 .whl（BUILD_OUTPUT_INVALID）；zip 内恰一个 .dist-info/METADATA，解析 Version: 行必须严格等于 expected（VERSION_MISMATCH），且存在 lmcache/c_ops*.so 或 .pyd（EXTENSION_MISSING），计算这些扩展成员的 sha256；5) install-wheel 执行 pip install --no-deps --force-reinstall <wheel>（默认 timeout 1800）；6) 用 python_probe 检查 lmcache version==expected 与 lmcache.c_ops 可导入（LOAD_FAILED），实际加载扩展文件 digest 必须等于 wheel 内同名扩展（STALE_EXTENSION），且扩展文件父目录等于 lmcache 包文件父目录（STALE_PACKAGE）。步骤日志脱敏后写入 run_dir/<step>.log，run.json 记录 source/expected_version/steps/artifacts，超时标 UNKNOWN 且提示先观察原作业；不改全局 pip、不装驱动。'
- id: boundary
  kind: doc
  section: 边界与未验证项
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - patterns-meta
  - adapt-exec
  - build-exec
  locator: metax_atomic_skills/skills/lmcache-source-adapt/scripts/patterns.py#L1-L19; metax_atomic_skills/skills/lmcache-source-adapt/references/execution.md#L3-L4; metax_atomic_skills/skills/lmcache-build-verify/references/execution.md#L1-L10
  note: 13 次 Adapt version 提交与 0.3.11→0.5.2 版本范围是脚本 docstring 自述，未在真实 LMCache 历史/提交对象上验证；requirements 规则与上游依赖演进可能漂移，脚本用 uncertain 与 DRIFT_HINTS 兜底转人工；env.sh 的 CUDA_PATH 与其他构建 skill 变体不同；未在真实 LMCache 版本上执行适配或构建验证。本卡不声明 LMCache 任何版本已适配或 C500/C550/C600-U 上已实测；未复制源码原文或大表。
---
# LMCache 的 MetaX 适配与构建验证

本卡整理 `lmcache-source-adapt` 与 `lmcache-build-verify` 两个 skill 的规则/契约：前者把历史上归纳出的 7 类源码适配规则应用到已克隆的 LMCache checkout 并产出 plan/apply 与未决项，后者在目标环境验证 env.sh、构建 wheel、安装并核对包版本与原生扩展同源。它们是源仓脚本与文档级知识，未在真实 LMCache 版本上复跑。

**结论与跳转**：适配与构建验证都应先产证据、保留未决项再写入；若你要排查的是通用 Python 原生扩展 wheel 的 METADATA、扩展摘要或旧安装残留，或要把同一检查链用于非 LMCache 包，跳到 [Python wheel 产物与加载溯源校验](wheel-artifact-provenance-checks.md)；若你只需确认 MACA/cu-bridge 环境变量或容器设备 flags，跳到 [MACA 构建环境变量、cu-bridge 工具链与容器设备注入](../../../kernel/shared/guides/maca-environment-and-build-vars.md)。

## 七类适配规则与漂移处理

`patterns.py` 声明规则来自 MetaX LMCache fork 历史上 13 次 “Adapt version X.Y.Z support” 提交（0.3.11 → 0.5.2）的机械归纳；任何当前内容不匹配预期 anchors 的文件都报 `NEEDS_USER`，不盲改；脚本无网络，只操作本地 `--repo-dir`（`lmcache-source-adapt/scripts/patterns.py:1-19`）。

1. **csrc guard 剥离**：对 `csrc/**/*.cu` 中非嵌套两臂形如 `#ifdef __CUDA_ARCH__ ... #else ... #endif` 的块，删除该 guard 并**只保留 `#else` 分支**；文件含 `#ifdef __CUDA_ARCH__` 但正则匹配数为 0（如嵌套 guard）报 `NEEDS_USER`；无 guard 报 `ALREADY_DONE`（`patterns.py:124-127,180-231`）。`run.py` 的 `check_guards` 更严格：若 `#ifdef __CUDA_ARCH__` 到对应 `#endif` 之间缺 `#else` 或出现嵌套/`#if`/`#ifdef`/`#ifndef`/`#elif`，判为不支持并跳过该文件、写入 `NEEDS_USER`（`run.py:15-20,45-50`）。
2. **env.sh 模板**：生成规范化 `env.sh`（`patterns.py:84-90,234-243`）：

```bash
export MACA_PATH=${1}
export CUCC_PATH=${MACA_PATH}/tools/cu-bridge
export CUDA_PATH=${CUCC_PATH}
export PATH=${CUDA_PATH}/bin:${MACA_PATH}/mxgpu_llvm/bin:${MACA_PATH}/bin:${CUCC_PATH}/tools:${CUCC_PATH}/bin:${PATH}
export LD_LIBRARY_PATH=${MACA_PATH}/lib:${MACA_PATH}/ompi/lib:${MACA_PATH}/mxgpu_llvm/lib:${LD_LIBRARY_PATH}
export BUILD_WITH_CUDA=1
```

注意该模板 `CUDA_PATH=${CUCC_PATH}`，与 vLLM/SGLang 构建脚本的 `/root/cu-bridge/CUDA_DIR` 变体不同；使用哪种 env.sh 取决于工具链来源。

3. **requirements 清理**：按文件表注释厂商专属依赖（见下节）。
4. **setup.py 版本**：更新/注入 `base_version`、`build_number=os.environ.get('MACA_AI_VERSION','0.0.0.0')` 与 `version=f'{base_version}+maca{build_number}'`，并在 `setup(...)` 中传 `version=version`（见后文）。
5. **编译 flags**：在 `setup_extensions/build_profiles/cuda.py`（否则 `setup.py` 中含 `CUDAExtension` 的文件）的 `"cxx"` 与 `"nvcc"` 参数列表同时追加 `-U__CUDA_NO_HALF_OPERATORS__`、`-U__CUDA_NO_HALF_CONVERSIONS__`、`-U__CUDA_NO_HALF2_OPERATORS__`。
6. **受管路径**：`MANAGED_PATHS = {env.sh, setup.py, setup_extensions/build_profiles/cuda.py, 四个 requirements 文件}`，另加 `csrc/*.cu`；受管范围外的 dirty/已提交改动触发 `PATH_SCOPE`，防止覆盖无关工作（`patterns.py:139-151`）。
7. **历史参考与人工分流**：从 git 历史提取 `Adapt version` 提交 diff 作为参考；无法匹配规则或不确定项进入 `unresolved`，由调用方提供绑定 file digest 的 resolution；未决时不执行 apply。

## requirements 清理规则明细

`REQUIREMENTS_RULES`（`patterns.py:91-117`）对每个文件区分 `confirmed`（可安全注释）与 `uncertain`（交人工确认）；`DRIFT_HINTS = cuda|nvidia|cupy|nvtx|cufile|nixl|xformers|^torch\b`（忽略大小写）用于发现匹配不到已知规则但看起来厂商/CUDA 专属的新上游依赖，命中也进入 `NEEDS_USER`（`patterns.py:119-122,246-303`）：

| 文件 | confirmed（行首匹配，注释掉） | uncertain（NEEDS_USER） |
|---|---|---|
| `requirements/common.txt` | `cufile-python`、`nvtx`、`torch`、`transformers>=...` | `huggingface_hub>=...` |
| `requirements/cuda.txt` | `-r cuda13_core.txt`、`-r nixl.txt`、`ray>=...`、`nvidia-ml-py*`、`torch`、`torchvision`、`xformers` | 无 |
| `requirements/cuda12_core.txt` | `cupy-cuda12x`、`nixl-cu12*`、`nixl ;...`、`nixl` | 无 |
| `requirements/cuda13_core.txt` | `cupy-cuda13x`、`nixl-cu13*`、`nixl>=...` | 无 |

已注释行前加 `"# "`；空行与已有 `#` 行跳过；文件不存在记 `NOT_PRESENT`；无待处理项记 `ALREADY_DONE`。源 docstring 说明 `huggingface_hub>=*` 在不同版本历史上不一致，故列为 uncertain。

## setup.py 版本后缀与半精度编译 flags

`adapt_setup_py`（`patterns.py:306-399`）：

- 若文本匹配 `base_version\s*=\s*"([^"]+)"`：与目标版本相同记 `ALREADY_DONE`，否则替换第一处为目标版本并记 `APPLIED`。
- 若无 `base_version`：寻找 `\ndef _read_requirements\(` 锚点，在其前插入 `base_version = "<target>"`、`build_number = os.environ.get('MACA_AI_VERSION', '0.0.0.0')`、`version = f'{base_version}+maca{build_number}'` 三行；缺少 `^import os$` 时在文件头插入 `import os`；找不到锚点报 `NEEDS_USER`。
- 随后把 `setup(` 调用内形如 `version=<expr>,` 的行替换为 `version=version,`；若文本无 `version=version,`，有 `setup(` 则缩进插入 `version=version,`，否则 `NEEDS_USER`。
- 文本发生变化时按 apply 写回或 dry-run 仅记录。

`adapt_compile_flags`（`patterns.py:402-456`）：

- 候选文件依次为 `setup_extensions/build_profiles/cuda.py`、`setup.py`；选第一个存在且文本含 `CUDAExtension(` 的文件；都没有报 `NEEDS_USER`。
- 用正则匹配 `"cxx": [...]` 与 `"nvcc": [...]` 两段；匹配不到时，若三个 HALF_FLAGS 都已在文本中记 `ALREADY_DONE`，否则 `NEEDS_USER` 并给出需手工添加的 flags。
- 命中时用 `_merge` 给两段分别去重追加 `"-U__CUDA_NO_HALF_OPERATORS__"`、`"-U__CUDA_NO_HALF_CONVERSIONS__"`、`"-U__CUDA_NO_HALF2_OPERATORS__"`；两段都已含全部 flags 记 `ALREADY_DONE`，否则重建 `"cxx": [...]`/`"nvcc": [...]` 块并写回（dry-run 只记录）。

## plan/apply 绑定、历史参考 diff 与未决项

`lmcache-source-adapt/scripts/run.py`（`run.py:15-88`、`references/execution.md:3-4`）：

- **输入校验**：`operation` 仅 `plan|apply`；`target_version` 匹配 `^\d+\.\d+\.\d+(?:[a-zA-Z0-9.+-]*)?$`；`work_dir` 不得位于 `repo_dir` 内（`PATH_SCOPE`）；要求 repo 历史完整（shallow 报 `SHALLOW_HISTORY`）。
- **基线与范围**：`base_ref` 默认 `v<target_version>`；要求 `base` 是 `HEAD` 祖先（`git merge-base --is-ancestor base HEAD` 返回 0，否则 `BASE_MISMATCH`）；`base..HEAD` 的已提交路径与当前 dirty 路径必须全部是受管路径（`PATH_SCOPE`）；受管路径不得为符号链接。
- **历史参考 diff**：`git log --all --format=%H --grep=Adapt version -i` 找历史提交（排除当前 HEAD）；取首个提交对受管路径的 `git show --format=fuller --stat --patch` 保存为 `reference-<sha12>.patch` 产物并记 `historical_diff`；找不到时把 `{rule_id: history-reference}` 加入 `unresolved`。
- **dry-run 与未决项**：把受管文件复制到 `work` 下临时目录，跳过嵌套 guard 文件（保留原内容并记 `NEEDS_USER`），在其上依次运行 csrc/env.sh/requirements/setup.py/compile_flags 适配；为每个 action 生成 `rule_id`（`NEEDS_USER` 时附加 detail 摘要前 8 位，以便绑定 resolution）；`NEEDS_USER` 或 `NOT_PRESENT`（仅当 file 为 `setup.py` 或 `csrc/`）需匹配 `resolutions`（`rule_id`、`file_digest`、`decision`、`reason`；`decision=keep` 仅允许 requirements 类），匹配后状态记 `RESOLVED`，否则进入 `unresolved`。
- **plan/apply 一致性**：生成 plan 前对比前后 `tree_digest`、`head_sha`、`index_digest` 必须一致（`CONCURRENT_CHANGE`）。`apply` 需提供 `plan_ref`，读回的 plan 必须 `kind=='lmcache-adaptation-v2'`、`repo_dir`/`target_version`/`base_sha` 相同、`source.tree_digest == expected_tree_digest == 当前 tree_digest`、`head_sha`/`index_digest` 匹配（`STALE_PLAN`/`PLAN_MISMATCH`）、重算的 `changes` 与 `resolutions` 等于 plan 中内容、`unresolved` 为空（否则 `NEEDS_RESOLUTION`），写入前再做一次 snapshot 校验；随后对每个 change 原子写入。脚本不提交代码；输出 plan JSON、`changes-<hash>.patch`、`reference-*.patch` 等 artifacts。

## 构建验证六阶段与溯源校验

`lmcache-build-verify/scripts/run.py`（`run.py:10-63`、`references/execution.md:1-10`）：

- **plan/execute 绑定**：`operation` 仅 `plan|execute`；`work_dir` 在源码树外（`PATH_SCOPE`）；`source_sha` 与 `tree_digest` 必须匹配当前 repo（`SOURCE_MISMATCH`）；`env.sh` 必须存在（`ENV_MISSING`）；`maca_path` 与 `python_executable` 必须为绝对路径；spec 含 `repo_dir/source_sha/tree_digest/maca_path/python_executable/build_version` 与 `env_sha256=sha(env.sh)`；plan 输出六阶段占位（environment、gpu-and-build-dependencies、torch-device、wheel-build、install-wheel、package-and-extension-verify），不执行。execute 读 `plan_ref` 必须精确等于 spec（`STALE_PLAN`）。
- **版本期望**：`expected_package_version_or_rule` 必须提供精确 `value`，或 `rule=="base+maca"` 且给 `base_version`（此时 expected = `base_version + '+maca' + build_version`）；否则 `VERSION_EXPECTATION_MISSING`。
- **环境构造**：以 `bash -c 'set -e; source "$1" "$2"; exec "$3" -c "import os,json; print(json.dumps(dict(os.environ)))"' build-env <repo>/env.sh <maca_path> <python>` 取环境，失败 `ENV_INVALID`；把 `MACA_AI_VERSION` 设为 `build_version` 后执行各步骤。
- **六阶段**（`build_env` 后依次执行，每步记录 argv/起止时间/exit_code/脱敏日志到 run_dir，失败 `BUILD_FAILED` 并记录 run.json；超时标 UNKNOWN 并提示先检查原作业）：

1. `mx-smi -L`（阶段名 gpu）。
2. `python_probe` 检查 `torch`（必须含 `cuda` 符号）、`setuptools`、`wheel`，失败 `ENV_MISSING`。
3. torch 设备：`<python> -I -c 'import torch; assert torch.cuda.is_available(); print(torch.cuda.get_device_name(0))'`。
4. 构建 wheel：`<python> -m pip wheel --no-deps --no-build-isolation --wheel-dir <run_dir>/wheel <repo>`（默认 timeout 1800）；要求 wheel 目录恰有 1 个 `.whl`（`BUILD_OUTPUT_INVALID`）；zip 内恰 1 个 `.dist-info/METADATA`，其 `Version: ` 行必须严格等于 expected（`VERSION_MISMATCH`）；必须有匹配 `lmcache/c_ops*.so` 或 `.pyd` 的成员（`EXTENSION_MISSING`），并记录其成员名→sha256。
5. 安装：`<python> -m pip install --no-deps --force-reinstall <wheel>`（默认 timeout 1800）。
6. 加载校验：`python_probe` 检查 `lmcache` 版本等于 expected 且 `lmcache.c_ops` 可导入（`LOAD_FAILED`）；实际加载扩展文件名必须在 expected_hashes 中且文件 sha256 等于 wheel 内同名扩展（`STALE_EXTENSION`）；扩展文件父目录必须等于 `lmcache` 包文件父目录（`STALE_PACKAGE`）。阶段日志脱敏保存，`plan.json`、`run.json`、wheel、日志作为 artifacts。

## 边界与未验证项

- **自述证据**：13 次 Adapt version 提交与 0.3.11→0.5.2 范围来自 `patterns.py` docstring 自述，本卡未在真实 LMCache 历史/提交对象上验证。
- **漂移风险**：requirements 规则随上游依赖演进可能失效（脚本用 uncertain 与 DRIFT_HINTS 兜底转人工）；env.sh 的 `CUDA_PATH=${CUCC_PATH}` 与 vLLM/SGLang 构建脚本默认值不同；嵌套 CUDA guard 需人工处理。
- **未实测**：本卡没有克隆或修改 LMCache，也没有构建 wheel、加载扩展或运行 torch 设备检查；因此不声明任何 LMCache 版本已适配，也不声明 C500/C550/C600-U 实测或支持（平台字段仅为软件栈通用背景）。
- **通用化**：当你需要把同一检查链用于非 LMCache 包，或排查 wheel METADATA、扩展摘要、旧安装残留时，跳转到 [Python wheel 产物与加载溯源校验](wheel-artifact-provenance-checks.md)；本卡保留 LMCache 与 MACA_AI_VERSION/+maca 的具体规则。

## 相关卡

- [Python wheel 产物与加载溯源校验](wheel-artifact-provenance-checks.md)
- [MACA 构建环境变量、cu-bridge 工具链与容器设备注入](../../../kernel/shared/guides/maca-environment-and-build-vars.md)
- [PyTorch 自定义算子接入契约](torch-custom-op-contract.md)
- [MACA 版本探测与依赖证据](../../../kernel/shared/guides/maca-version-evidence-and-alignment.md)
