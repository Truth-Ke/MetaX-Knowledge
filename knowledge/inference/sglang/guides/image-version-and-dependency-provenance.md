---
type: Guide
title: SGLang 镜像版本与依赖溯源：tag 解析、Manifest、SDK/torch/triton/mcoplib 探针与 Git 区间比较
description: 整理 SGLang 镜像版本核验与依赖溯源流程：从镜像引用解析 maca.ai<version>-torch 版本段、解析 Manifest XML 中 project[@name=sglang] 的 revision/upstream/dest-branch、一次性容器内的 SDK/torch/triton/mcoplib 四段探针、本地 Git merge-base --is-ancestor 可比性与提交区间摘要、SDK ChangeSet previous_version 回溯及 stop_reason、源码准入检查、vLLM CLI --help=all 能力扫描、私有 registry 登录拉取判读、容器运行时三态探测与 docker-pull 契约；内网主机名与凭据不写入正文。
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
- key: changeset-skill
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-sdk-changeset-walk/SKILL.md#L25-L67
  role: primary
- key: changeset-script
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-sdk-changeset-walk/scripts/walk_changeset.py#L17-L215
  role: implementation
- key: precheck
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-source-precheck/scripts/precheck.py#L19-L75
  role: implementation
- key: cli-scan
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-cli-capability-scan/SKILL.md#L13-L86
  role: reference
- key: registry-login
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/registry-image-login-pull/references/registry-image-login-pull.md#L9-L94
  role: constraint
- key: container-runtime
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/container-runtime-capability-check/references/container-runtime-check.md#L7-L40
  role: constraint
- key: docker-ref
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/docker-pull/references/source-v1.md#L40-L149
  role: reference
- key: docker-skill
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/docker-pull/SKILL.md#L54-L173
  role: constraint
aliases:
- SGLang image provenance
- maca.ai image tag
- SGLang Manifest metadata
- SDK ChangeSet walk
- image dependency probe
- SGLang git history compare
platforms:
- c500
- c550
- c600u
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
  note: '探针命令固定：__SDK__ 执行 cat /opt/maca/Version.txt、__PYTORCH__/__TRITON__/__MCOPLIB__ 执行 pip show torch/triton/mcoplib；SDK 版本用正则 \b\d+\.\d+\.\d+\.\d{1,3}\b，包版本取 Version: 行；段存在但无法识别时 version 为 null 且保留 raw。probe_pair 通过 SSH 先验证无密码登录（BatchMode=yes、IdentitiesOnly=yes、ConnectTimeout=10），镜像名不能含空白，workflow id 限 1-64 个 Docker 安全字符；旧/新镜像各 docker pull 一次，然后 docker run --rm --name metax-sglang-manifest-<id>-<role> --label metax.sglang-manifest-analysis.workflow=<id> --entrypoint /bin/sh <image> -lc 输出四段；缺少任一段报 INVALID_PROBE_OUTPUT/MISSING_PROBE_SECTION。normalize 脚本离线解析文件，写 JSON 输出（可选 image），缺文件退出 3、解析错误退出 2、写失败退出 5。'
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
- id: sdk-changeset
  kind: code
  section: SDK ChangeSet 链回溯
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - changeset-skill
  - changeset-script
  locator: metax_atomic_skills/skills/sglang-sdk-changeset-walk/SKILL.md#L25-L67; metax_atomic_skills/skills/sglang-sdk-changeset-walk/scripts/walk_changeset.py#L17-L215
  note: 沿内部 Portal compare/result 的 previous_version 逐段回溯，默认 project=mxc500、build_type=SDK、branch_type=release、max_steps=30（须为正整数）；--old-sdk-version 与 --new-sdk-version 相等时输出空链且 stop_reason=versions_equal、reached_end_version=true。stop_reason 六枚举：versions_equal、reached_old_version、request_failed、chain_ended_before_old_version、cycle_detected、max_steps_reached。步进时 visited 集合防环；某步请求失败记 request_failed 并保留已取得链段，仍成功写出结果文件（partial_result_rule）；previous_version 为空记 chain_ended_before_old_version；previous_version == old_version 记 reached_old_version。输出含 start_version、end_version、version_chain、steps、total_commits、reached_end_version、stop_reason、stop_detail、transitions（from/to/commit_count）、chain；每步含 version、previous_version、transition、changeset_url（内部对象存储地址会被替换为主机基址，正文省略）、commit_count、commits。Portal 无 changeset_url 时回退 compare/result 分页（page size 1000）拉取 object_list 直到 total。内部 Portal/对象存储地址不在正文复制。
- id: precheck-cli
  kind: code
  section: 源码准入与 vLLM CLI 参数面扫描
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - precheck
  - cli-scan
  locator: metax_atomic_skills/skills/sglang-source-precheck/scripts/precheck.py#L19-L75; metax_atomic_skills/skills/vllm-cli-capability-scan/SKILL.md#L80-L86
  note: source precheck 只读校验 repo/.git 目录存在、kernel_path 目录存在、refs/heads/<expected_branch> 存在（rev-parse --verify）、<expected_commit> 是 commit 对象（cat-file -e）、commit 可从 branch 到达（merge-base --is-ancestor commit branch）；错误码 SOURCE_NOT_GIT、KERNEL_DIR_MISSING、BRANCH_NOT_FOUND、COMMIT_NOT_REACHABLE、GIT_COMMAND_FAILED、OUTPUT_WRITE_ERROR。输出 status=READY、repo、kernel_path、expected_branch、current_branch（DETACHED 时标记）、branch_status=MATCH/DETACHED/CURRENT_MISMATCH、expected_commit、head_commit、commit_reachable、branch_reachable、kernel_dir_exists；准入通过不代表构建成功。vLLM CLI 能力扫描经 remote_ssh_transport 确认容器运行后执行 command -v vllm 定位可执行文件（无结果为 VLLM_CLI_MISSING/FATAL），采集 <vllm> serve --help=all 与 <vllm> bench serve --help=all；解析产物要求 options（非空 list）、option_names（非空 list）、aliases（非空 object）三要素，任一为空报 HELP_PARSE_FAILED 并附片段转 NEEDS_AGENT，禁止静默产出空参数集；原始 help 默认仅内存解析、不打印进上下文、不落盘，仅 --save-raw-help 显式保存；容器内只读探测，不启动 serve 或压测；状态词表 SUCCESS/FAIL/FATAL/NEEDS_AGENT。
- id: registry-login-pull
  kind: doc
  section: 私有 registry 登录与拉取判读
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - registry-login
  locator: metax_atomic_skills/skills/registry-image-login-pull/references/registry-image-login-pull.md#L9-L94
  note: '输入预检要求 registry/image_full/用户名/secret 非空否则 INPUT_INVALID；image_full 必须含 tag，缺 tag 先问调用方不得默认 latest；凭据仅由本次调用输入提供，不从 .workflow_env/配置文件读取也不回写。先查后登：先经 container_runtime_capability_check 取 exists；exists=true 跳过 login/pull；检查命令本身失败报 REMOTE_UNREACHABLE 且只重发检查，不得据此触发登录/拉取。登录唯一允许模板是 docker login --username ''<USER>'' --password-stdin <REGISTRY>，secret 经 stdin（bash here-string 或 PowerShell 管道），禁止 --password=<secret>、--password <secret>、echo secret | docker login 等命令行明文形态；若目标 docker 不支持 --password-stdin 则停下报告，不回退明文；日志只写脱敏模板（secret 以 ***REDACTED*** 占位）。认证失败 AUTH_FAILED 为 FATAL 零重试；网络超时/中断按瞬时失败重试。docker pull 网络/层下载中断可重试（层缓存续传）；404/manifest unknown 报 IMAGE_NOT_FOUND FATAL 零重试；登录后仍 unauthorized/pull access denied 报 AUTH_FAILED FATAL。拉取后用 docker image inspect 退出码 0 验证，禁止 --format ''{{.Id}}''（SSH 双引号下 brace expansion 会被静默清空），image_id 取 Id 去 sha256: 前缀前 12 位；通道失败报 REMOTE_UNREACHABLE 不判镜像消失。'
- id: container-capability
  kind: doc
  section: 容器运行时能力探测三态
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - container-runtime
  locator: metax_atomic_skills/skills/container-runtime-capability-check/references/container-runtime-check.md#L7-L40
  note: runtime_mode 仅 image 或 container，否则 RUNTIME_MODE_INVALID。image 模式：docker images | grep -F <RUNTIME_VALUE> 判断 exists；再用 docker run --rm <RUNTIME_EXTRA> <image> python3 -c 'import vllm; print(vllm.__version__)' 探测，RUNTIME_EXTRA 必须含 GPU 透传等必要参数；无匹配 exists=false 报 RUNTIME_MISSING；探测非 0/无版本输出 probe_ok=false 并记 stderr 摘要。container 模式：docker ps | grep -F <RUNTIME_VALUE> 判断运行中容器存在性；再用 docker exec <name> bash -lc 'command -v vllm' 探测，可选 docker exec <name> ls <SRC_MODEL_PATH>/config.json 确认模型挂载。输出结构化 JSON 含 exists、probe_ok、details（如 vllm_version）；只读检查，不拉镜像、不装依赖；自定义 probe_cmd 替换引号内探测命令。
- id: docker-pull
  kind: doc
  section: docker-pull 计划与镜像代理
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - docker-ref
  - docker-skill
  locator: metax_atomic_skills/skills/docker-pull/references/source-v1.md#L40-L149; metax_atomic_skills/skills/docker-pull/SKILL.md#L54-L173
  note: docker-pull skill 区分 READY（实际拉取并 inspect 成功，executed=true）、PLANNED（只规划，executed=false）与 FAILED（error 含 code/message/details 与 attempts），输出 image、image_digest、pull_mode=direct|mirror、attempts、commands、artifacts；错误码含 ARTIFACT_MISMATCH/MISSING、AUTH_REQUIRED、COMMAND_FAILED、DEPENDENCY_MISSING、DISK_FULL、IMAGE_NOT_FOUND、IMAGE_VERIFY_FAILED、INVALID_IMAGE/INPUT、IO_ERROR、NETWORK_FAILURE、PULL_FAILED、TIMEOUT 等；仅 Docker 明确返回网络类失败按映射重试一次，认证/磁盘/参数错误与 CLI 观察超时不盲目重试；不修改 Docker daemon 配置、不重启 Docker。参考文档给出网络受限时按源仓库映射到内部镜像代理域名（表格与主机名正文省略），并提到 daemon.json 的 insecure-registries/registry-mirrors 与 systemctl restart docker；后者属整机级高风险操作、会影响其他容器与 daemon，本 skill 不执行，只解释含义与风险而非推荐直接执行；验证用 docker image inspect <IMAGE>（退出 0 即存在，可读 ID），docker images | grep 前缀匹配可能误报。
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
  - changeset-skill
  - registry-login
  - docker-ref
  locator: metax_atomic_skills/skills/sglang-manifest-fetch/scripts/fetch_manifest.py#L17-L20; metax_atomic_skills/skills/sglang-image-dependency-probe/scripts/probe_images.py#L70-L115; metax_atomic_skills/skills/sglang-sdk-changeset-walk/SKILL.md#L65-L67; metax_atomic_skills/skills/registry-image-login-pull/references/registry-image-login-pull.md#L9-L40; metax_atomic_skills/skills/docker-pull/references/source-v1.md#L40-L149
  note: Manifest 默认地址、SDK ChangeSet 的 Portal/对象存储、registry 镜像代理均为内部系统地址，本卡不复制主机名或凭据；这些流程依赖内部网络与既有权限。镜像 tag 解析只适用于含 maca.ai 与 -torch 的命名；Manifest/SDK 链/VLLM CLI 扫描都只产出结构证据，不代表镜像可运行或构建成功；source precheck 仅准入。探针脚本直接调用 ssh，前提是已配置无密码密钥（失败时提示 `ssh-copy-id`；本卡只解释该前提，不提供执行步骤）；凭据仅经 stdin，绝不入日志/报告。本卡未拉取镜像、未访问内部 Portal/对象存储、未运行探针。版本号格式与内部系统行为可能随 release 变化。
---
# SGLang 镜像版本与依赖溯源

> **mcoplib 导入异常：先核对三点**
>
> SGLang 启动时若出现 mcoplib 导入异常，先核对以下三点。
>
> 1. **包元数据**：`__MCOPLIB__` 探针执行 `pip show mcoplib`，只能确认已安装分发元数据与版本字符串，不能证明实际导入成功、ABI 匹配或 SGLang 可启动。
> 2. **实际导入**：核对启动环境中实际导入的完整异常和退出码；`pip show` 有输出不等于实际导入成功。
> 3. **回溯定位**：查看 traceback 最内层的文件与行号，按实际调用栈判断。若调用栈落在 v0522 `layernorm.py` 的 mcoplib 顶层导入处，参见 [导入即失败：mcoplib 顶层硬依赖（v0522 layernorm.py:50-52）](../runbooks/pitfall-mcoplib-import.md)。该 Runbook 仅覆盖 `v0522` 的 `layernorm.py` 对应调用栈，`platforms: unknown`，不是全分支实测，也不代表所有 SGLang/mcoplib 导入异常；相关行为与修复步骤以该 Runbook 为准。

本卡汇总源仓中与 SGLang 镜像版本、Manifest、依赖探针、Git/SDK 变更比较、源码准入、CLI 能力扫描、私有 registry 拉取与容器能力检查相关的工作流脚本和契约。它们依赖内部对象存储/Portal/镜像仓库与既有权限，属于内部流程事实而非公开机理；本卡按来源要求脱敏，不写入内网主机名、凭据或个人路径，也没有本卡的实测样本。

**结论与跳转**：这些入口只产出版本、Manifest、提交区间与参数面的结构证据，不证明镜像可运行或构建成功，也依赖内部网络与权限；若目标是确定“镜像里的 SDK/torch/triton/mcoplib 版本及源码提交区间”，按本卡的 Manifest → 探针 → Git/ChangeSet 顺序留证；若你更需要理解探针字段、主机 SDK/驱动检查或把证据与环境对齐，跳转到 [MACA 版本探测与依赖证据](../../../kernel/shared/guides/maca-version-evidence-and-alignment.md)；若要对比的是主机/容器内的版本兼容规则而非镜像获取流程，见 [MACA 构建环境变量、cu-bridge 工具链与容器设备注入](../../../kernel/shared/guides/maca-environment-and-build-vars.md)。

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

- `probe_pair()` 要求 `--key-path` 指向已存在的私钥文件且远端支持无密码 SSH（脚本用 `ssh -i ... -o BatchMode=yes -o IdentitiesOnly=yes -o ConnectTimeout=10` 验证；失败时提示需要预配置无密码密钥并提到 `ssh-copy-id`，这只是失败提示，本卡不提供配置密钥的执行建议），镜像引用不能含空白，`workflow_id` 匹配 `^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$`。
- 对 old/new 两个镜像分别 `docker pull`，随后以 `docker run --rm --name metax-sglang-manifest-<workflow>-<role> --label metax.sglang-manifest-analysis.workflow=<workflow> --entrypoint /bin/sh <image> -lc` 执行带 `echo __MARKER__; <cmd>` 的脚本；pull 与 probe 原始输出追加到日志文件，结构化结果含 `docker_machine`、`workflow_id`、`old_version`/`new_version`（各自含 `image` 与四个组件 `{version, raw}`）。
- 解析用行首独立标记 `^__(SDK|PYTORCH|TRITON|MCOPLIB)__$` 分段，缺任一段报 `INVALID_PROBE_OUTPUT`（normalize 脚本报 `MISSING_PROBE_SECTION`）；SDK 版本匹配 `\b\d+\.\d+\.\d+\.\d{1,3}\b`，包版本匹配 `^Version:\s*(.+)$`（忽略大小写）；识别不到时 `version` 为 `null`，原始文本保留在 `raw`。
- `normalize_dependency_probe.py --probe-file <file> [--image <ref>] --output <json>` 可离线重解析；缺探针文件退出 3，解析/读取错误 2，写输出失败 5，成功打印输出路径。

## Git 提交区间比较

`compare_git_history.py` 接受两种互斥输入：`--old-commit` 与 `--new-commit` 成对给出，或 `--version-diff-json`（从 `old_version.sglang.revision` 与 `new_version.sglang.revision` 读取）；两者同时给或都不给报 `INVALID_INPUT`（退出 2），rev 为空字符串报 `VERSION_DIFF_JSON_ERROR`（`compare_git_history.py:133-167`、`52-67`）。

`collect_history()` 行为（`compare_git_history.py:39-130`）：

1. 对 old/new 分别执行 `git cat-file -e <rev>^{commit}`，不可用报 `COMMIT_NOT_FOUND`（退出 4）。注意这要求本地仓库对象完整，浅克隆可能缺失。
2. 执行 `git merge-base --is-ancestor old new`：返回码 1 → 输出 `comparison_status="not_comparable"`、`reason` 说明两者不在同一条祖先到后代链上、`commits: []`；这是有效结论，不是错误。返回码既非 0 也非 1 → `GIT_COMMAND_FAILED`。
3. 可比时执行 `git log --reverse --format=%H%x1f%ct%x1f%ae%x1f%s%x1e old..new`，产出每条 commit 的 `timestamp`（本地时区 `YYYY-MM-DD HH:MM`）、`commit_id`（前 12 位）、`commit_comment`、`author_email` 与 `summary`。
4. `summary` 用 subject 小写关键词与 diff-tree 文件状态启发式：含 fix/bug/issue/错误/修复 → 修复缺陷；含 feat/feature/support/enable/新增/支持 → 新增或扩展功能；存在 `A\t` 新文件 → 新增实现或资源；含 refactor/clean/chore/ci/doc/test → 维护、重构、测试或文档更新；否则实现调整；末尾附涉及文件数与最多前 3 个文件。

## SDK ChangeSet 链回溯

`walk_changeset.py` 沿内部 Portal 的 `previous_version` 逐段回溯两个 SDK 版本之间的变更（`sglang-sdk-changeset-walk/SKILL.md:25-67`、`walk_changeset.py:98-166`）：

- 默认 `project=mxc500`、`build_type=SDK`、`branch_type=release`、`max_steps=30`（非正整数报 `INVALID_INPUT`）；输入 `old_sdk_version`、`new_sdk_version`、`output`。
- `old_sdk_version == new_sdk_version` 时直接输出空链：`version_chain: []`、`steps: 0`、`total_commits: 0`、`reached_end_version: true`、`stop_reason: "versions_equal"`。
- 否则每步查询 `compare/result`（flag=1）取 `previous_version` 与 `changeset_url`；有 URL 时把主机替换为对象存储基址后 GET JSON 数组，无 URL 时回退 `compare/result` 分页（page size 1000）汇总 `object_list` 直到 `total`；内部 Portal/对象存储主机名在正文省略。
- `stop_reason` 六枚举：`versions_equal`、`reached_old_version`（`previous_version == old_version`）、`request_failed`（某步 GET/响应失败，保存 `stop_detail` 并保留已取得链段）、`chain_ended_before_old_version`（`previous_version` 为空）、`cycle_detected`（visited 集合命中）、`max_steps_reached`。
- 输出含 `start_version`、`end_version`、`project`、`build_type`、`branch_type`、`version_chain`、`steps`、`total_commits`、`reached_end_version`、`stop_reason`、`stop_detail`、`transitions[{from,to,commit_count}]`、`chain`（每步含 `version`、`previous_version`、`transition`、`changeset_url`、`commit_count`、`commits`）。边界明确：不得按版本号大小猜测可比性、重排端点，或把部分结果伪装成完整链；部分结果仍是成功写出的文件。

## 源码准入与 vLLM CLI 参数面扫描

**source precheck**（`sglang-source-precheck/scripts/precheck.py:26-56`）：只读检查 `repo/.git` 是目录、`kernel_path` 是目录、`git rev-parse --verify refs/heads/<expected_branch>` 存在、`git cat-file -e <expected_commit>^{commit}` 存在、`git merge-base --is-ancestor <expected_commit> <expected_branch>` 返回 0（否则 `COMMIT_NOT_REACHABLE`）。输出 `status: READY`、`repo`、`kernel_path`、`expected_branch`、`current_branch`（detached 时为 `DETACHED`）、`branch_status`（`MATCH`/`DETACHED`/`CURRENT_MISMATCH`）、`expected_commit`、`head_commit`、`commit_reachable`、`branch_reachable`、`kernel_dir_exists`。错误码包括 `SOURCE_NOT_GIT`、`KERNEL_DIR_MISSING`、`BRANCH_NOT_FOUND`、`COMMIT_NOT_REACHABLE`、`GIT_COMMAND_FAILED`、`OUTPUT_WRITE_ERROR`。注意：这只是准入检查，不代表构建或测试成功。

**vLLM CLI 能力扫描**（`vllm-cli-capability-scan/SKILL.md:80-86`）：

- 通过 `remote_ssh_transport` 先 `docker inspect` 确认容器运行态（否则 `CONTAINER_NOT_RUNNING`/NEEDS_AGENT），再 `docker exec <container> bash -lc 'command -v vllm'` 定位可执行文件（无结果 `VLLM_CLI_MISSING`/FATAL）。
- 采集 `<VLLM_BIN> serve --help=all` 与 `<VLLM_BIN> bench serve --help=all`，在内存中解析为两个 capability JSON；每个必须满足 `options`（非空 list）、`option_names`（非空 list）、`aliases`（非空 object）三要素，任一为空报 `HELP_PARSE_FAILED` 并附片段转 NEEDS_AGENT，禁止静默产出空参数集。
- 原始 help 默认只在内存解析，不打印进对话、不落盘；仅 `--save-raw-help` 时额外保存；不启动 `vllm serve`、不发请求、不跑压测；状态词统一 SUCCESS/FAIL/FATAL/NEEDS_AGENT；`REMOTE_EXEC_TRANSIENT` 可重试一次，FATAL/NEEDS_AGENT 零重试；Windows/PowerShell 调用前设 `PYTHONIOENCODING=utf-8`。

## 私有 registry 登录与拉取判读

`registry-image-login-pull` 参考（`registry-image-login-pull.md:13-94`）：

- **输入预检**：registry、image_full、username、secret 任一为空 → `INPUT_INVALID`（NEEDS_USER）；image_full 必须含仓库前缀与 tag，缺 tag 向调用方确认，不得默认 `latest`；凭据只由本次调用输入提供、用后即弃，不从 `.workflow_env` 或配置文件读取、不回写。
- **先查后登**：消费 `container_runtime_capability_check`（runtime_mode=image）取 exists。`exists=true` 跳过登录与拉取直接验证；`exists=false` 才登录；检查命令本身失败（SSH 通道/docker daemon 不可达）报 `REMOTE_UNREACHABLE`（FAIL 级瞬时），只重发检查命令，**禁止**据此触发登录/拉取。
- **登录**：唯一允许形态 `docker login --username '<USER>' --password-stdin <REGISTRY>`，secret 经 bash here-string 或 PowerShell 管道送入 stdin，不进入本地 argv 与远端进程列表；日志只记录脱敏模板（secret 一律 `***REDACTED***`）；认证失败 `AUTH_FAILED` 为 FATAL 零重试；网络超时/中断为 FAIL 可重试；禁止 `--password=<secret>`、`--password <secret>`、把 secret 拼进命令字符串、`echo <secret> | docker login`；若目标 docker 不支持 `--password-stdin` 或 wrapper stdin 转发不生效，停下报告，不回退到命令行传参（该模板仅说明凭据安全边界，不是含真实凭据的可直接执行命令）。
- **拉取判读**：网络中断/超时/分层下载中断为 FAIL 可重试（docker pull 层缓存可续传）；404 / manifest unknown → `IMAGE_NOT_FOUND` FATAL 零重试；登录后仍 unauthorized / pull access denied → `AUTH_FAILED` FATAL 零重试。
- **验证与 image_id**：`docker image inspect <IMAGE_FULL>` 退出 0 即通过；禁止使用 `--format '{{.Id}}'`（SSH 双引号传参时 `{{}}` 会被远端 bash brace expansion 静默清空）；image_id 取 `Id` 字段去掉 `sha256:` 前缀后的前 12 位；通道失败报 `REMOTE_UNREACHABLE`，不判“镜像消失”。
- **留痕**：结果回传 image_exists / image_id / pulled；attempt 日志按 `error.attempt-<N>.log` 留存，记录时间、步骤、退出码、脱敏命令模板与错误摘要；凭据/secret 不入日志、result 或报告。

## 容器运行时能力探测三态

`container-runtime-capability-check` 参考（`container-runtime-check.md:7-40`）：

- `runtime_mode` 仅 `image|container`，否则 `RUNTIME_MODE_INVALID`。
- **image 模式**：`docker images | grep -F <RUNTIME_VALUE>` 判存在性；`docker run --rm <RUNTIME_EXTRA> <RUNTIME_VALUE> python3 -c 'import vllm; print(vllm.__version__)'` 做镜像内探测，`RUNTIME_EXTRA` 必须提供 GPU 透传等必要参数（漏透传会让验证阶段 vLLM 启动失败）。无匹配 → `exists=false`、`RUNTIME_MISSING`；探测非 0/无版本输出 → `probe_ok=false`，details 记 stderr 摘要。
- **container 模式**：`docker ps | grep -F <RUNTIME_VALUE>` 判运行中容器；`docker exec <RUNTIME_VALUE> bash -lc 'command -v vllm'` 探测；可选 `docker exec ... ls <SRC_MODEL_PATH>/config.json` 确认模型挂载。无匹配 → `RUNTIME_MISSING`；探测无输出/非零 → `probe_ok=false`。
- 结构化输出形如 `{"exists": true, "probe_ok": true, "details": {"vllm_version": "0.26.0"}}`；自定义 `probe_cmd` 时替换引号内探测命令；只读检查，不拉镜像、不装依赖。

## docker-pull 计划与镜像代理

`docker-pull` skill 的 Service Definition（`docker-pull/SKILL.md:125-173`）与参考（`docker-pull/references/source-v1.md:41-106`）：

- 输出 `status` 为 `READY`（实际拉取并 inspect 成功，executed=true）、`PLANNED`（只规划，executed=false；计划输出不代表镜像已下载）或 `FAILED`；`error` 含 code/message/details；同时给出 `image`、`image_digest`、`pull_mode`（direct/mirror）、`attempts`、`commands`、`artifacts` 等。
- 错误码覆盖 `ARTIFACT_MISMATCH`/`ARTIFACT_MISSING`、`AUTH_REQUIRED`、`COMMAND_FAILED`、`CONNECTION_MISSING`、`DEPENDENCY_MISSING`、`DISK_FULL`、`IMAGE_NOT_FOUND`、`IMAGE_VERIFY_FAILED`、`INVALID_IMAGE`/`INVALID_INPUT`、`IO_ERROR`、`MISSING_ARGUMENT`、`NETWORK_FAILURE`、`PULL_FAILED`、`TIMEOUT`。
- 副作用只写目标 daemon 镜像缓存，不改 daemon 配置、不重启 Docker；仅当 Docker 明确返回网络类失败时按映射重试一次，认证/磁盘/参数错误与 CLI 观察超时不盲目重试。
- 网络受限时参考文档按源仓库映射到内部镜像代理域名（映射表与主机名正文省略），并提到可修改 `/etc/docker/daemon.json` 的 `insecure-registries`/`registry-mirrors` 后执行 `systemctl restart docker`；这属于整机级、会影响其他容器与 daemon 的高风险操作，本卡只解释含义与风险，不推荐直接执行，实际变更由用户按环境变更流程决定。
- 验证：`docker image inspect <IMAGE>` 成功即确认镜像存在并可读取 ID；`docker images` 或 `docker image ls | grep <IMAGE_NAME>` 仅作辅助，grep 前缀匹配可能误报；常见错误包括网络不通、SSL 证书未知、DNS `no such host`、镜像不存在、磁盘空间不足（来源文档提到 `docker system prune`；它会删除未使用的镜像/容器/缓存，属破坏性清理操作，本卡仅解释含义与风险，不推荐直接执行）。

## 边界与反例

- **内部依赖**：Manifest 获取、SDK ChangeSet、镜像代理、DevOps Portal 都是内部系统，本卡不复制内网主机名/凭据/路径；流程假设调用方有相应网络与权限，离线时无法工作。
- **命名前提**：镜像 tag 解析只适用于含 `maca.ai` 与 `-torch` 的 SGLang 镜像命名；Manifest 必须含 `name="sglang"` 项目及三个属性。
- **结论边界**：probe 结果只是版本采集；source precheck 仅准入；CLI 能力扫描只是参数面事实；docker-pull 的 `PLANNED` 不代表已下载；`image inspect` 不验证镜像可运行或 GPU 可用；`grep` 前缀匹配可能误报。
- **反例**：把 `docker inspect` 通道失败当成镜像被清理而触发重拉；用 `--password=<secret>` 或 echo 管道泄露 secret；用 `--format '{{.Id}}'` 取 ID 得到空串；缺 tag 默认 latest；对 `not_comparable` 强行线性比较或按版本号排序；把 ChangeSet 的 `request_failed` 部分结果当完整链；解析失败仍产出空参数集；CLI 扫描时把 help 原文打进上下文或落盘。
- **未验证**：本卡未拉取镜像、未访问任何内部系统、未运行探针/比较/CLI 扫描；所有条目为源仓脚本/文档级整理，格式与行为随版本可能变化。

## 相关卡

- [导入即失败：mcoplib 顶层硬依赖（v0522 layernorm.py:50-52）](../runbooks/pitfall-mcoplib-import.md)
- [MACA 版本探测与依赖证据](../../../kernel/shared/guides/maca-version-evidence-and-alignment.md)
- [MACA 构建环境变量、cu-bridge 工具链与容器设备注入](../../../kernel/shared/guides/maca-environment-and-build-vars.md)
- [SGLang 构建差异与工具链](build.md)
- [SGLang 平台判定与版本](platform.md)
- [SGLang 总览](overview.md)
