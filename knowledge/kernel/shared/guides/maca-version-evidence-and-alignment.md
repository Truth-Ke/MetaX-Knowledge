---
type: Guide
title: MACA 版本探测与依赖证据：SDK/driver/torch/triton/mcoplib 与源码 ref 对齐
description: 整理可复用的 MACA 版本证据采集入口：四段依赖探针（__SDK__/__PYTORCH__/__TRITON__/__MCOPLIB__）与解析、SDK/GPU 运行时检查契约（macainfo、/opt/maca/Version.txt、mx-smi/mxcc、版本正则）、vLLM Runtime Environment Evidence 结构化报告字段与截断/超时边界、驱动与 SDK 配套及 vllm/vLLM-metax ref 同名/commit 可达规则，以及 mx-smi 常见故障与写操作权限边界；不含完整兼容矩阵。
tags:
- task.validation
- task.lookup
- topic.runtime
- topic.tooling
- topic.compilation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: probe-parse
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-image-dependency-probe/scripts/probe_images.py#L16-L67
  role: implementation
- key: probe-run
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-image-dependency-probe/scripts/probe_images.py#L118-L168
  role: implementation
- key: normalize-usage
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-image-dependency-normalize/references/usage.md#L1-L9
  role: reference
- key: normalize-script
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-image-dependency-normalize/scripts/normalize_dependency_probe.py#L18-L92
  role: implementation
- key: sdk-check
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/mxmaca-sdk-check/references/execution-contract.md#L5-L28
  role: constraint
- key: runtime-check
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/metax-gpu-runtime-check/references/execution-contract.md#L5-L19
  role: constraint
- key: env-skill
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-runtime-env-evidence/SKILL.md#L1-L168
  role: primary
- key: env-collect-core
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-runtime-env-evidence/scripts/collect_env.py#L27-L67
  role: implementation
- key: env-collect-sources
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-runtime-env-evidence/scripts/collect_env.py#L95-L152
  role: implementation
- key: env-collect-cli
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-runtime-env-evidence/scripts/collect_env.py#L199-L213
  role: implementation
- key: smi-missing
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/troubleshooting.md#L9-L17
  role: reference
- key: smi-permission
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/troubleshooting.md#L19-L36
  role: reference
- key: smi-busy
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/troubleshooting.md#L47-L53
  role: reference
- key: smi-firmware
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/troubleshooting.md#L38-L45
  role: reference
- key: smi-segv-write
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/troubleshooting.md#L55-L77
  role: reference
- key: vllm-build-019
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/maca-vllm-source-build/references/maca-vllm-0.19.0.md#L5-L19
  role: primary
- key: vllm-source
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/maca-vllm-source-build/references/source-v1.md#L5-L38
  role: reference
aliases:
- MACA version probe
- __SDK__ __PYTORCH__ __TRITON__ __MCOPLIB__
- macainfo Version.txt
- vllm runtime env evidence
- mx-smi --show-version
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: probe-four-sections
  kind: code
  section: 四段依赖探针与解析
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - probe-parse
  - probe-run
  - normalize-usage
  - normalize-script
  locator: metax_atomic_skills/skills/sglang-image-dependency-probe/scripts/probe_images.py#L16-L67,L118-L168; metax_atomic_skills/skills/sglang-image-dependency-normalize/scripts/normalize_dependency_probe.py#L18-L92; metax_atomic_skills/skills/sglang-image-dependency-normalize/references/usage.md#L1-L9
  note: 'PROBES 定义四段标记与命令：__SDK__ → cat /opt/maca/Version.txt 2>&1；__PYTORCH__ → pip show torch 2>&1；__TRITON__ → pip show triton 2>&1；__MCOPLIB__ → pip show mcoplib 2>&1。解析要求四段齐全，缺段抛 INVALID_PROBE_OUTPUT（normalize 脚本为 MISSING_PROBE_SECTION）；SDK 版本用正则 \b\d+\.\d+\.\d+\.\d{1,3}\b 提取，包版本取 pip show 的 Version: 行；段存在但版本无法识别时 version 为 null、原文本保留在 raw。probe_pair 对每个镜像 docker pull 后用 docker run --rm --label metax.sglang-manifest-analysis.workflow=<id> --entrypoint /bin/sh <image> -lc 依次 echo 标记并执行命令，workflow id 限 1-64 个 Docker 安全字符，镜像名不能含空白。normalize 脚本输出 JSON（可选 image 字段），错误码/退出：缺探针文件 3、解析错误 2、写输出失败 5。'
- id: sdk-runtime-checks
  kind: doc
  section: SDK 与运行时检查项
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sdk-check
  - runtime-check
  locator: metax_atomic_skills/skills/mxmaca-sdk-check/references/execution-contract.md#L5-L28; metax_atomic_skills/skills/metax-gpu-runtime-check/references/execution-contract.md#L5-L15
  note: SDK 检查硬项为 MACA-01 ls -la /opt/maca、MACA-03 ls -la /opt/maca/bin、MACA-05 执行 /opt/maca/bin/macainfo（或工具发现得到的绝对路径）；确定缺失或失败返回 FAIL，命令本身缺失（exit 127）返回 WARN + WARN_EXECUTION_GAP。软项包括 cat /opt/maca/Version.txt、ls /opt/maca/samples、固定 PATH 下解析 macainfo、解析 mxcc --version、echo MACA_PATH/LD_LIBRARY_PATH、dpkg -l 查 libelf1/libnuma1、samples/0_Introduction/vectorAdd、/opt/maca/wheel、/opt/maca/tools；缺失仅 WARN，不覆盖硬项。运行时检查硬项为 GPU-DRV-04 lspci | grep 9999、GPU-DRV-05 lsmod | grep metax、GPU-DRV-06 mx-smi -L；软观测含 uname/os-release、mx-smi/-v、modinfo metax、/opt/mxdriver 与 kernel_module；GPU-DRV-14 优先复用 mx-smi 列表，mx-smi 不可用时才允许 lspci fallback 且标低置信度，不覆盖 GPU-DRV-06 的失败/WARN。两契约均禁止安装/卸载 SDK、驱动或软件包，禁止写持久化环境文件、modprobe/rmmod/reboot/systemctl restart、固件升级或 flash。
- id: env-report-fields
  kind: code
  section: vLLM 运行环境证据报告字段
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - env-skill
  - env-collect-core
  - env-collect-sources
  - env-collect-cli
  locator: metax_atomic_skills/skills/vllm-runtime-env-evidence/SKILL.md#L1-L168; metax_atomic_skills/skills/vllm-runtime-env-evidence/scripts/collect_env.py#L27-L67,L95-L152,L199-L213
  note: collect_env.py 需在目标环境用目标 Python 解释器运行（本地/远端宿主机/远端容器），--execution-location 限 local/remote-host/remote-container，--source-dir 默认当前目录，可选 --metax-source-dir，需输出 JSON 与 text 两条路径。PACKAGE_NAMES=(vllm, vllm-metax, mcoplib, torch, transformers, msprobe, triton)；package_version 先 importlib.metadata.version，PackageNotFound 时 import 取 __version__，否则 not-installed / imported-without-version。command_output 超时 5 秒、stdout 截断 4096；PIP_SHOW_FIELDS 映射 Name/Version/Location/Requires/Required-by。report schema_version=1，含 captured_at、execution_location、python{executable,version}、toolchain{mxcc_version,pip_version}、packages、package_details、source/sources{vllm,(vllm_metax)}、accelerator{raw}、environment_variables、executables{msprobe}。ENV_PREFIXES=(VLLM_,CUDA_,PYTORCH_,NCCL_,HCCL_) 且单值截断 1024 字符；accelerator_info 先尝试 nvidia-smi --query-gpu=name,driver_version，无输出才回退 mx-smi（源脚本文本顺序）；source_revision 先 git branch --show-current，分离头时 for-each-ref --contains HEAD 取首个非 origin/ ref，再 rev-parse HEAD；executables.msprobe
    用 shutil.which，缺省空串。SKILL 失败模式 MISSING_OUTPUT、BAD_EXECUTION_LOCATION、WRITE_FAILED；不采集密码/token/私钥/大日志，只读不装包。
- id: alignment-rules
  kind: doc
  section: 版本配套与对齐规则
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-source
  - vllm-build-019
  - smi-firmware
  locator: metax_atomic_skills/skills/maca-vllm-source-build/references/source-v1.md#L5-L38; metax_atomic_skills/skills/maca-vllm-source-build/references/maca-vllm-0.19.0.md#L5-L19; metax_atomic_skills/skills/metax_gpu_smi_tool/references/troubleshooting.md#L38-L45
  note: 驱动与 SDK 版本需要配套，参考官方发布说明，不混用不同大版本；升级固件前用 --dump-vbios 保存回滚镜像，用 mx-smi --show-version 核对期望版本，不兼容时按固件升级回滚流程处理。vllm 与 vLLM-metax 的 ref 规范化（剥去 refs/heads/、refs/tags/、origin/）后必须同名；指定 commit 需通过 git merge-base --is-ancestor 可达性校验；仅允许 numpy<2 自动修复。源仓不含完整兼容矩阵，不声明任意 SDK/driver/torch/mcoplib 组合已验证。
- id: smi-troubleshooting
  kind: doc
  section: mx-smi 常见故障与权限边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - smi-missing
  - smi-permission
  - smi-firmware
  - smi-busy
  - smi-segv-write
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/troubleshooting.md#L9-L17,L19-L36,L38-L45,L47-L53,L55-L77
  note: mx-smi 找不到时先查默认路径 /opt/mxdriver/bin/mx-smi、补 PATH 或设 MX_SMI_BIN，必要时 chmod +x；查询通常普通用户可做，复位/配置变更/固件升级需 root，容器需映射 /dev 与驱动设备节点并确认容器内有 /opt/mxdriver（来源也提到 --privileged，属高权限选项，扩大宿主权限面，正文只解释风险）；设备枚举为空时查 lsmod | grep -i metax、/sys/module/metax、lspci | grep -i metax、mx-smi --show-unavailable-reason 与 BIOS PCIe/供电；驱动/固件不匹配用 --show-version 核对并保存 --dump-vbios；执行 mx-smi 段错误时核对 mx-smi 与内核模块版本一致并检查 ldd、dmesg | tail -100，收集 -L 输出与 --json 子命令定位；某些子命令仅特定型号支持（如 --show-board-power-limit 仅 C600/X302、om 仅 C500X、eth 仅 C600），型号不符返回空或报错属正常；写操作默认被 mx_smi.py 拦截（rc 3）；契约要求先备份并传 --operator <姓名> --confirm CONFIRM，高风险固件走独立 runbook，本卡仅解释该保护与风险、不推荐直接执行写操作或固件升级。
- id: boundary
  kind: doc
  section: 边界与未验证项
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - env-skill
  - vllm-source
  - normalize-usage
  locator: metax_atomic_skills/skills/vllm-runtime-env-evidence/SKILL.md#L96-L168; metax_atomic_skills/skills/maca-vllm-source-build/references/source-v1.md#L5-L38; metax_atomic_skills/skills/sglang-image-dependency-normalize/references/usage.md#L1-L9
  note: 源仓没有完整兼容矩阵，版本字符串格式、macainfo/mxcc 输出与 mx-smi 型号子命令可能随 release 变化；四段探针只覆盖 SDK/torch/triton/mcoplib，不采集 GPU 实时负载或 e2e 输出；normalize 只做机械解析，缺段/无法识别分别报错或 null；vllm-runtime-env-evidence 只采证据不做两次环境语义比较；所有内容来自源仓脚本/文档，本卡未执行探针、mx-smi 或版本对比；来源无 Git 元数据，内网镜像/对象存储主机名不写入。
---
# MACA 版本探测与依赖证据

本卡汇总源仓中“先冻结版本证据、再做对照”的几类入口：SGLang 镜像四段依赖探针、SDK/GPU 运行时检查契约、vLLM 运行环境证据报告，以及 `mx-smi` 故障参考。它们是软件栈/文档级事实，不含完整兼容矩阵，也没有本卡实测；来源无 Git 元数据。

**结论与跳转**：这些入口只产出版本/运行环境证据与检查契约，不能推导某 SDK/driver/torch/mcoplib 组合已验证；若你要从镜像 tag/Manifest 自动抽取依赖或解释镜像溯源流程，跳转到 [SGLang 镜像版本与依赖溯源](../../../inference/sglang/guides/image-version-and-dependency-provenance.md)；若要按采集到的信息真正执行双仓构建，跳到 [MACA 构建环境变量、cu-bridge 工具链与容器设备注入](maca-environment-and-build-vars.md)；若只涉及容器内重装当前 vLLM-metax checkout，见 [vLLM-MetaX 构建与安装](../../../inference/vllm/guides/build-install.md)。

## 四段依赖探针与解析

`probe_images.py` 的 `PROBES` 定义四个独立段标记与命令（`sglang-image-dependency-probe/scripts/probe_images.py:16-22`）：

| 标记 | 命令 | 字段 |
|---|---|---|
| `__SDK__` | `cat /opt/maca/Version.txt 2>&1` | `sdk` |
| `__PYTORCH__` | `pip show torch 2>&1` | `pytorch` |
| `__TRITON__` | `pip show triton 2>&1` | `triton` |
| `__MCOPLIB__` | `pip show mcoplib 2>&1` | `mcoplib` |

`probe_pair()` 对每个镜像先 `docker pull`，再以 `docker run --rm --label metax.sglang-manifest-analysis.workflow=<id> --entrypoint /bin/sh <image> -lc` 执行依次输出标记与命令的 shell 串；workflow id 必须匹配 `^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$`，镜像引用不能含空白（`probe_images.py:118-168`、`probe_images.py:31-35`）。探针输出由 `split_sections()` 按行首独立标记切分；缺少任意一段抛 `INVALID_PROBE_OUTPUT`（normalize 脚本为 `MISSING_PROBE_SECTION`）。SDK 版本用正则 `\b\d+\.\d+\.\d+\.\d{1,3}\b` 提取，包版本取 `^Version:\s*(.+)$`（忽略大小写）；段存在但无法识别时 `version` 为 `null`，原始文本留给 `raw`（`probe_images.py:38-67`、`normalize_dependency_probe.py:18-92`、`normalize_dependency_probe.py` 参考 `usage.md:1-9`）。

`normalize_dependency_probe.py --probe-file probe.txt [--image '...'] --output dependency.json` 可离线重解析已有探针文本；缺文件返回 3，解析错误 2，写输出失败 5，成功打印输出路径。

## SDK 与运行时检查项

**SDK 检查契约**（`mxmaca-sdk-check/references/execution-contract.md:5-24`）：

- 硬检查：`MACA-01 ls -la /opt/maca`、`MACA-03 ls -la /opt/maca/bin`、`MACA-05 /opt/maca/bin/macainfo`（或工具发现解析出的绝对路径）。确定缺失或执行失败返回 `FAIL`；命令本身缺失（exit 127）返回 `WARN + WARN_EXECUTION_GAP`。
- 软检查（仅 `WARN`，不覆盖硬失败）：`cat /opt/maca/Version.txt`、`ls -la /opt/maca/samples`、固定 PATH 下解析 `macainfo`、解析 `mxcc` 并执行版本命令、`echo "$MACA_PATH"`、`echo "$LD_LIBRARY_PATH"`、`dpkg -l | grep -E "libelf1|libnuma1"`、`ls -la /opt/maca/samples/0_Introduction/vectorAdd`、`/opt/maca/wheel`、`/opt/maca/tools`。
- 禁止项：安装/卸载 SDK 或软件包、`apt install`、`dpkg -i`、写 `~/.bashrc`/`/etc/profile` 等持久化文件。

**GPU 运行时检查契约**（`metax-gpu-runtime-check/references/execution-contract.md:5-15`）：

- 硬检查：`GPU-DRV-04 lspci | grep 9999`、`GPU-DRV-05 lsmod | grep metax`、`GPU-DRV-06 mx-smi -L`；工具本身缺失（exit 127）记 `WARN + WARN_EXECUTION_GAP`。
- 软观测：`uname -m`、`uname -r`、`lsb_release -a` 或 `/etc/os-release`、`mx-smi`、`mx-smi -v`、`modinfo metax`、`ls -la /opt/mxdriver` 与 `/opt/mxdriver/kernel_module`。
- `GPU-DRV-14` 优先复用 `mx-smi` 列表；不可用时才允许 `lspci | grep 9999` fallback，且必须标低置信度，不能覆盖 `GPU-DRV-06` 的 WARN/FAIL。
- 禁止项：驱动安装/卸载、`modprobe`、`rmmod`、`reboot`、`systemctl restart`、软件包安装、固件升级或 flash。

注意：真实检查契约中 `/opt/maca/Version.txt` 属于 SDK **软检查**，硬检查是目录/二进制与 `macainfo`；不要把它误述为唯二硬条件。

## vLLM 运行环境证据报告字段

`vllm-runtime-env-evidence/scripts/collect_env.py` 是只依赖标准库的自包含采集器，必须在**目标 Python 环境**中运行（本机/远端宿主机/远端容器），否则包版本无证据意义（`SKILL.md:83-140`）：

```bash
"$TARGET_PYTHON" scripts/collect_env.py \
  --execution-location remote-container \
  --source-dir /workspace/vllm \
  --metax-source-dir /workspace/vLLM-metax \
  --output-json /work/env/env-report.json \
  --output-text /work/env/env-report.txt
```

报告字段（`collect_env.py:27-67,95-152,199-213`）：

- `schema_version: 1`、`captured_at`、`execution_location`（`local | remote-host | remote-container`）、`python{executable,version}`。
- `toolchain{mxcc_version,pip_version}`：`command_output` 每个命令超时 5 秒、stdout 截断 4096，失败为 `unavailable`。
- `packages`：`PACKAGE_NAMES = (vllm, vllm-metax, mcoplib, torch, transformers, msprobe, triton)`；`package_version` 先 `importlib.metadata.version`，`PackageNotFoundError` 时尝试 import 取 `__version__`，否则 `not-installed` 或 `imported-without-version`。
- `package_details`：对每个包执行 `pip show`，抽取 `Name/Version/Location/Requires/Required-by` 映射到 `name/version/location/requires/required_by`，并保留截断后的 raw。
- `source` 与 `sources`：`source_revision` 取 `git branch --show-current`、分离头时 `git for-each-ref --format=%(refname:short) --contains HEAD refs/heads refs/remotes` 取首个非 `origin/`，再 `git rev-parse HEAD`；缺 Git 记 `unavailable`。`sources.vllm` 恒有，提供 `--metax-source-dir` 时增加 `sources.vllm_metax`。
- `accelerator.raw`：先试 `nvidia-smi --query-gpu=name,driver_version --format=csv,noheader`，无输出才回退 `mx-smi`（源脚本的实际顺序，属实现怪癖；在 MetaX 环境并不保证跳过 nvidia-smi 探测）。
- `environment_variables`：仅收集 `VLLM_`、`CUDA_`、`PYTORCH_`、`NCCL_`、`HCCL_` 前缀，单值截断 1024 字符，按 key 排序。
- `executables.msprobe`：`shutil.which("msprobe")`，未找到为空串；调用方据此决定是否阻止后续 compare。

同时写配对 JSON 与可读文本；失败模式为 `MISSING_OUTPUT`、`BAD_EXECUTION_LOCATION`、`WRITE_FAILED`。SKILL 明确只读采集：不修改环境、不装/卸包、不切分支、不推理、不采集 GPU 实时负载或排队任务、不下 MATCH/MISMATCH 结论、不执行 SSH/SCP，也不采集密码/token/私钥/大日志。

## 版本配套与对齐规则

- **驱动/SDK/固件**：驱动与 SDK 版本需配套，参考官方发布说明，不混用不同大版本；固件升级前用 `mx-smi --dump-vbios` 保存回滚镜像，用 `mx-smi --show-version` 核对驱动/固件期望版本，不兼容时按固件升级回滚流程处理（`metax_gpu_smi_tool/references/troubleshooting.md:38-45`）。
- **vllm 与 vLLM-metax**：两个 ref 规范化后必须同名（剥去 `refs/heads/`、`refs/tags/`、`origin/`）；指定 commit 时用 `git merge-base --is-ancestor <commit> <ref>` 确认可达；构建顺序与边界见构建环境卡；仅允许自动执行 `pip install 'numpy<2'`（`maca-vllm-source-build/references/source-v1.md:5-22`）。
- **不含兼容矩阵**：源仓没有“某 SDK + driver + torch + triton + mcoplib 组合已验证”的矩阵，版本对齐只能作为采集/配套规则，不能推导具体组合支持。

## mx-smi 常见故障与权限边界

`metax_gpu_smi_tool/references/troubleshooting.md` 记录（`troubleshooting.md:9-17,38-45,55-77`）：

- **command not found**：查默认路径 `/opt/mxdriver/bin/mx-smi`、补 `PATH`、用 `MX_SMI_BIN=/opt/mxdriver/bin/mx-smi` 指定，文件存在但不可执行则 `chmod +x`；先跑 `python3 scripts/mx_smi.py doctor`。
- **权限不足**：查询通常普通用户可做；复位、配置变更、固件升级需 root；容器映射 `/dev` 与驱动设备节点并确认容器内也有 `/opt/mxdriver`（来源也提到 `--privileged`，属高权限选项、会扩大宿主权限面；本卡只解释含义与风险，不推荐直接使用，优先最小设备挂载并由管理员确认）；操作前用 `--show-process` 确认无占用，复位/升级应在维护窗口。
- **设备枚举为空**：查 `lsmod | grep -i metax`、`/sys/module/metax`、`lspci | grep -i metax`、`mx-smi --show-unavailable-reason` 与 BIOS PCIe/供电；缺失/未加载内核模块按驱动文档处理。
- **固件版本不兼容**：来源建议用 `mx-smi --show-version` 核对期望版本、使用官方匹配固件包、升级前 `--dump-vbios` 备份；固件升级属高风险维护操作，本卡只说明来源流程，不推荐直接执行。
- **运行段错误**：确认 `mx-smi` 与驱动/内核模块版本一致、检查 `ldd /opt/mxdriver/bin/mx-smi`、收集 `dmesg | tail -100` 与 `mx-smi -L`，可分别用 `--json`/子命令定位崩溃点。
- **查询无数据**：核对真实设备索引/序列号；部分子命令仅特定型号支持（如 `--show-board-power-limit` 仅 C600/X302、`om` 仅 C500X、`eth` 仅 C600），型号不符返回空或报错属正常。
- **写操作默认拦截**：`mx_smi.py apply` 未提供有效确认时返回 3，这是预期安全行为；契约要求先备份，再传 `--operator <姓名> --confirm CONFIRM`，高风险固件操作走 `references/firmware-upgrade-runbook.md` 完整流程；本卡只解释该保护与风险，不提供直接执行建议。

## 边界与未验证项

- 本卡汇集的是检查/采集契约与排障文本，不是兼容矩阵；版本号规则、命令输出与子命令支持度可能随 release 变化。
- 四段探针只采集 SDK/torch/triton/mcoplib 版本，不采集设备动态状态；vllm-runtime-env-evidence 只产出证据，不做两次环境语义比较。
- `accelerator_info` 先 nvidia-smi 后 mx-smi 是源脚本顺序，可能造成意外探测开销或结果混淆，使用时应知悉。
- 本卡未执行上述探针、版本命令或 mx-smi；所有结论来自源仓文件（无 Git 元数据），具体主机操作需在目标环境复核并以官方发布说明为准。

## 相关卡

- [MACA 构建环境变量、cu-bridge 工具链与容器设备注入](maca-environment-and-build-vars.md)
- [mxcc 编译器与 MACA 目标](mxcc.md)
- [MACA 编译目标与模型映射](../../../metax/hardware/guides/compiler-targets.md)
- [SGLang 镜像版本与依赖溯源](../../../inference/sglang/guides/image-version-and-dependency-provenance.md)
- [vLLM-MetaX 构建与安装](../../../inference/vllm/guides/build-install.md)
- [SGLang 平台判定与版本](../../../inference/sglang/guides/platform.md)
