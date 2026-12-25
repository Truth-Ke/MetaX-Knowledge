---
type: Guide
title: MetaX GPU 容器设备注入与运行时默认环境变量
description: 按三类说明 MetaX GPU 容器参数：1) 源模板选择（container-create.md、container_exec.py、kernel_build.py、container_lifecycle.py）的固定参数：/dev/dri、/dev/mxcd、--group-add video、host 网络/UTS/IPC、--privileged=true、seccomp/apparmor unconfined、--shm-size、memlock、宿主目录挂载与默认 env；2) 可选的多卡通信/诊断项，包括 /dev/infiniband（先检查存在再挂载）、/dev/mem（部分 profiling/部署场景）与 mx-report 容器采集挂载（/sys/kernel、/var/log、kmd_diagnostic.sh 等）；3) 上述 --privileged=true、seccomp/apparmor unconfined、host namespace 与宿主目录/设备挂载的权限、隔离与暴露风险（不能当作普适安全基线）、禁止 --gpus all/--runtime=nvidia、MACA_VISIBLE_DEVICES 约束、创建后健康校验与故障保留。
tags:
- task.integration
- topic.deployment
- topic.runtime
- topic.tooling
- topic.hardware
- task.lookup
- task.validation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: exec-flags
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-exec/scripts/container_exec.py#L14-L46
- key: exec-run
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-exec/scripts/container_exec.py#L104-L131
- key: exec-cli
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-exec/scripts/container_exec.py#L150-L185
- key: build-flags
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L15-L40
- key: lifecycle-skill
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/SKILL.md#L71-L150
- key: container-create
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/references/container-create.md#L5-L95
- key: lifecycle-device
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L28-L29
- key: lifecycle-build
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L111-L149
- key: lifecycle-health
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L167-L192
- key: lifecycle-create
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L229-L274
- key: lifecycle-cleanup
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L320-L347
- key: report-mount
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L45-L62
- key: report-kmd
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L137-L148
aliases:
- maca-container-device-injection
- MetaX 容器设备注入
- docker 运行 MetaX GPU
- MACA_VISIBLE_DEVICES 容器
- 容器卡在 Created
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: container-device-flags
  kind: code
  section: 源模板参数条件、风险与禁止项
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - exec-flags
  - build-flags
  - lifecycle-device
  - container-create
  locator: metax_atomic_skills/skills/metax-container-lifecycle/references/container-create.md#L5-L17
  note: 源模板 container-create.md 的设备映射清单：--device=/dev/dri、--device=/dev/mxcd、--device=/dev/infiniband，并配合 --group-add video；模板文字规定设备映射缺任一项判定失败，但 /dev/infiniband 必须先 ls /dev/infiniband 确认存在，不存在则去掉该行，否则 docker run 直接失败。--device=/dev/mem 在源模板说明中用于部分 profiling/部署场景（container_exec.py 与 kernel_build.py 的 DOCKER_RUN_FLAGS 默认含它）。禁止 --gpus all 与 --runtime=nvidia：源模板指出这类语法报 could not select device driver 并让容器卡在 Created。源脚本 container_exec.py 与 kernel_build.py 的 DOCKER_RUN_FLAGS 还默认包含 host 网络、seccomp/apparmor unconfined、--privileged=true、--shm-size 100gb、--ulimit memlock=-1 与 /usr/local、/home、/mnt、/data 挂载；这些是模板/脚本选择与风险点，不是硬件强制要求。
- id: container-run-template
  kind: doc
  section: 源模板参数与运行时默认环境变量
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - container-create
  - lifecycle-build
  - exec-flags
  locator: metax_atomic_skills/skills/metax-container-lifecycle/references/container-create.md#L19-L60
  note: container-create.md 源模板选择的其它参数：--net=host、--uts=host、--ipc=host、--privileged=true、--group-add video、--security-opt seccomp=unconfined、--security-opt apparmor=unconfined、--shm-size <shm_size>、--ulimit memlock=-1；模板文档另给出 MACA_PATH=/opt/maca、MACA_SMALL_PAGESIZE_ENABLE=1、LD_LIBRARY_PATH=/opt/mxdriver/lib:/opt/maca/lib:/opt/maca/ompi/lib:/opt/maca/mxgpu_llvm/lib、PATH 含 /opt/conda/bin:/opt/maca/bin、MACA_DIRECT_DISPATCH=1，且仅当 MACA 主次版本在 {3.5,3.6} 时注入 DISABLE_MAP2XPU=1（由 IMAGE_TAG 中的 maca.ai<x.y.z.w> 提取 MACA_VERSION）。--privileged、seccomp/apparmor unconfined 与 host namespace 是安全取舍，不是硬件强制要求，也不能当作普适安全基线。注意脚本默认不含这些 env：container_lifecycle.py build_docker_run_cmd 只拼设备/privileged/shm/ulimit/volume/env_extra/MACA_VISIBLE_DEVICES，不自动注入上述变量或 DISABLE_MAP2XPU；shm-size 默认值在不同 Skill 不一致（container_exec/kernel_build 的 100gb，container_lifecycle 脚本默认 32g）。容器名把 / 与空格转 _。
- id: container-runtime-env
  kind: code
  section: 源模板参数与运行时默认环境变量
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - exec-flags
  - exec-run
  locator: metax_atomic_skills/skills/metax-container-exec/scripts/container_exec.py#L40-L46
  note: container_exec.py 的 DEFAULT_CONTAINER_RUNTIME_ENV 默认值：MACA_SMALL_PAGESIZE_ENABLE=1、TRITON_ENABLE_MACA_CHAIN_DOT_OPT=1、TRITON_ENABLE_MACA_OPT_MOVE_DOT_OPERANDS_OUT_LOOP=1、MACA_QUEUE_SCHEDULE_POLICY=1、PYTORCH_ENABLE_PG_HIGH_PRIORITY_STREAM=1；docker exec 时逐个 -e KEY=VALUE（调用方环境变量可覆盖默认值），并附加 FEATURE_MERGE_IN_CONTAINER=1。这些是工作流约定，不是硬件强制要求，环境变量名可能随 TRITON/PyTorch 版本变化。
- id: container-visible-devices
  kind: code
  section: MACA_VISIBLE_DEVICES 与挂载约定
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - container-create
  - lifecycle-build
  - lifecycle-skill
  locator: metax_atomic_skills/skills/metax-container-lifecycle/references/container-create.md#L66-L71
  note: maca_visible_devices 非空时只注入 -e MACA_VISIBLE_DEVICES=<value>，不生成其他运行时的可见性变量；取值只接受 ^[0-9]+(,[0-9]+)*$（禁止空格、范围、负数、通配符、shell 片段，脚本报 INVALID_GPU_DEVICES）；若 DOCKER_RUN_EXTRA_ARGS 中也手写 MACA_VISIBLE_DEVICES 且值不一致，源模板要求按输入冲突报错而不是静默选一。卷映射：~ 不能直接进 -v，docker run 前解析 $HOME；模型/数据/日志等按容器约定路径映射。资源参数 --cpus/--memory/--shm-size 需先 nproc; free -g 按宿主机实情下调（源示例 48C/251G 机器用 --cpus=40 --memory=200g --shm-size 100g）。
- id: container-validation-health
  kind: code
  section: 创建后校验与健康/故障保留
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - container-create
  - lifecycle-create
  - lifecycle-health
  - lifecycle-skill
  - lifecycle-cleanup
  locator: metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L229-L274
  note: '创建后必须校验：docker inspect <name> --format {{json .HostConfig.Devices}} 含设备映射；docker exec <name> mx-smi -L 至少 1 张可用，含 "not available" 判不可用并查 mx-smi --show-unavailable-reason，mx-smi: command not found 判失败。差异提醒：container-create.md 要求三项设备映射，而 container_lifecycle.py 的 device_flags_ok 实际只检查 /dri 与 /mxcd 两项（源实现较文档宽松，待核实）。健康检查读取 State.Status/Running/ExitCode/OOMKilled/Error，分 Running/Stopped/OOMKilled/AbnormalExit/StateError；OOMKilled 或 AbnormalExit 触发 fault_retain：采集 docker logs --tail 50 与 mx-smi 诊断，保留容器不删除（abort）。cleanup 的 teardown 动作含 status-only/kill-serve-only/auto-abort/stop/remove/force-remove（文档写六选一但表格列 5 项，脚本还含 auto-abort），删除后复查容器/端口/进程/显存残留。'
- id: container-mx-report-mount
  kind: doc
  section: 容器内 mx-report 挂载要求
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - report-mount
  - report-kmd
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L45-L62
  note: 在容器中用 mx-report 收集日志/环境时，源手册列出的采集条件包括 --device=/dev/dri --device=/dev/mxcd、-v /sys/devices:/sys/devices、-v /sys/kernel:/sys/kernel、-v /opt/maca:/opt/maca、-v /var/log:/var/log、-v /usr/bin/kmd_diagnostic.sh:/usr/bin/kmd_diagnostic.sh、-p 0.0.0.0:<hostPort>:<container_port>、--hostname <container_ID>-主机名、--privileged=true；/sys/kernel + privileged 用于收集 xcore_config_id，/var/log 用于收集日志，kmd_diagnostic.sh 用于 KMD 诊断。这些是诊断采集条件，不是普通容器运行必需；--privileged 与宿主路径/端口挂载会扩大权限和暴露面。源手册建议 KMD 日志一般在物理机采集；若确需在容器内获取需把 /var/log 与 /proc 挂进容器。
- id: container-scope-boundary
  kind: doc
  section: 失败/反例与证据边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - lifecycle-skill
  - container-create
  - exec-cli
  locator: metax_atomic_skills/skills/metax-container-lifecycle/SKILL.md#L71-L150
  note: 除设备节点外，privileged、shm-size、mounts、默认 env 均属工作流约定与安全取舍，不是硬件强制要求；不同 Skill 的 shm-size 默认（32g vs 100gb）与脚本校验宽度存在差异；容器名冲突、缺 /dev/infiniband、误加 --gpus all/--runtime=nvidia 是源文件列出的典型失败。container_exec.py 输出 status=FAIL 时返回命令退出码，--output-json 写结果；源文件未在 C600-U 或其他新 SKU 实机验证，跨平台适用仅表示注入机制同源，不外推具体性能。
---

# MetaX GPU 容器设备注入与运行时默认环境变量

## 核心结论：源模板选择、条件项与风险边界

- **源模板选择**：`container-create.md` 与 `container_exec.py`/`kernel_build.py`（以及 `container_lifecycle.py`）选择设备映射、`--group-add video`、`--net=host --uts=host --ipc=host`、`--privileged=true`、`--security-opt seccomp=unconfined`/`apparmor=unconfined`、`--shm-size`、`--ulimit memlock=-1`、部分宿主目录挂载与默认 env；这些是模板/脚本的选择与安全取舍，不是硬件强制要求，也不能当作普适安全基线。
- **可选的多卡通信/诊断项**：`/dev/infiniband` 必须先 `ls /dev/infiniband` 确认存在，不存在则从模板去掉该行，否则 `docker run` 失败；`/dev/mem` 仅在部分 profiling/部署场景按需；容器内 `mx-report` 采集另有 `/sys/kernel`、`/var/log`、`kmd_diagnostic.sh` 等挂载条件（见后文）。
- **禁止项与排查**：禁止 `--gpus all` 与 `--runtime=nvidia`；这类语法会报 `could not select device driver ""` 并让容器卡在 `Created`，应与 `/dev/infiniband` 缺失导致的 `docker run` 失败分别排查。
- 来源为本地只读工作区文件（无 `.git`）；卡片描述的是源脚本/模板的机制，未在目标机执行容器运行验证。
- 需要核对宿主机驱动/设备节点时跳到 [MACA SDK 与驱动安装布局](../../../metax/hardware/guides/maca-sdk-driver-install-layout.md)；需要在容器内查设备字段时跳到 [mx-smi 命令参考](../../../metax/hardware/guides/mx-smi-command-reference.md)；容器内日志采集挂载见 [mx-report 命令参考](../../../metax/hardware/guides/mx-report-command-reference.md)。

## 源模板参数条件、风险与禁止项

下表按“条件—作用—风险/排查”汇总源模板与脚本中的设备与隔离参数，仅说明参数含义和风险，不是可直接复制执行的 `docker run` 命令：

| 参数/条件 | 源模板/脚本选择与作用 | 风险、边界与排查 |
|---|---|---|
| `--device=/dev/dri`、`--device=/dev/mxcd` | 源模板设备映射清单与 `container_lifecycle.py`、`container_exec.py`、`kernel_build.py` 均包含；供容器访问 GPU 设备节点。`container-create.md` 规定设备映射缺项判定失败；`container_lifecycle.py` 实际只校验 `/dri` 与 `/mxcd` 两项（与文档三项要求不一致，待核实/改进）。 | 缺失或映射错误会导致创建校验失败（`DEVICE_MAPPING_MISSING`）或容器内看不到设备；`docker inspect` 的 `HostConfig.Devices` 可核对，`mx-smi -L` 可确认 GPU 是否可用。 |
| `--device=/dev/infiniband` | 源模板把 `/dev/infiniband` 列入设备映射，但要求先 `ls /dev/infiniband` 确认存在，不存在则去掉该行；`container_lifecycle.py` 未校验该节点。 | 不存在时直接挂载会使 `docker run` 失败；属于 IB/RDMA 多卡通信/诊断相关节点，是否挂载取决于节点实际设备与负载通信需求；创建后可用 inspect 核对。 |
| `--device=/dev/mem` | `container-create.md` 说明部分推理后端 profiling/部署场景需要；`container_exec.py` 与 `kernel_build.py` 的 `DOCKER_RUN_FLAGS` 默认包含，`container_lifecycle.py` 固定设备列表未包含。 | 暴露宿主物理内存边界，属于高风险设备访问；源脚本虽默认包含，但不是普通运行的硬件必需项，是否使用应按 profiling/诊断场景评估。 |
| `--group-add video` | 源模板、`container_exec.py`、`kernel_build.py`、`container_lifecycle.py` 均包含；提供 `video` 组设备权限。 | 缺失可能影响设备访问；该组权限不等同于 root/privileged，但仍需按任务评估设备访问范围。 |
| `--net=host`、`--uts=host`、`--ipc=host` | 源模板与脚本选择；共享宿主机网络、UTS 与 IPC 命名空间。 | 削弱网络、主机名与 IPC 隔离，容器可接触宿主网络/进程通信面；不是硬件强制要求，按部署安全策略评估。 |
| `--privileged=true` | 源模板与脚本选择（`container-create.md`、`container_exec.py`、`kernel_build.py`、`container_lifecycle.py`）；提供广泛容器权限与设备/宿主访问。 | 明显削弱容器隔离与权限边界，属高风险参数；这是源模板的权限取舍，不能当作普适安全基线，实际是否采用需按负载与宿主机安全策略评估。 |
| `--security-opt seccomp=unconfined`、`--security-opt apparmor=unconfined` | 源模板与脚本选择；关闭 seccomp 与 AppArmor 限制。 | 削弱系统调用过滤与强制访问控制，属安全取舍而非硬件要求；是否保留隔离或改用受限策略需按环境评估。 |
| `--shm-size <shm_size>` | 源模板占位参数；`container_exec.py`、`kernel_build.py` 固定 `100gb`，`container_lifecycle.py` 默认 `32g`；共享内存工作流约定。 | 大值会占用宿主机内存/`/dev/shm`，不同源文件默认值不一致；引用时必须说明来源脚本，不是硬件必需项。 |
| `--ulimit memlock=-1` | 源模板与脚本选择；解除锁定内存限制。 | 允许进程锁定大量内存，影响宿主机内存资源；属工作流约定。 |
| `-v /usr/local/:/usr/local/`、`/home/:/home/`、`/mnt/:/mnt/`、`/data/:/data/` | `container_exec.py`、`kernel_build.py` 的 `DOCKER_RUN_FLAGS` 默认加入；`container-create.md` 以 `<volume_mounts>` 占位映射模型/数据/代码，并要求 `~` 先解析为 `$HOME`。 | 宿主目录可能被广泛读取/写入，暴露敏感文件并扩大影响面；需按任务和宿主机环境评估挂载范围。 |
| `--gpus all`、`--runtime=nvidia` | 源模板明确禁止的非沐曦/NVIDIA 语法；不会按沐曦设备节点挂载。 | 报错 `could not select device driver ""`，容器停在 `Created`；这是旗标配错，不是宿主机 Docker 故障。 |

- 以上表格只解释参数条件与风险；本卡不提供完整 `docker run` 命令示例。缺 `/dev/infiniband` 与误加 `--gpus all`/`--runtime=nvidia` 是两种不同失败，应分别排查。

## 源模板参数与运行时默认环境变量

### 模板层（`container-create.md`）

- 源模板除设备映射外还选择 `--net=host --uts=host --ipc=host`、`--privileged=true`、`--group-add video`、`seccomp=unconfined`、`apparmor=unconfined`、`--shm-size <shm_size>`、`--ulimit memlock=-1`；其中特权、隔离放宽与宿主挂载的风险见上表，均属模板选择而非硬件强制要求。
- 模板给出的常用环境变量：
  - `MACA_PATH=/opt/maca`
  - `MACA_SMALL_PAGESIZE_ENABLE=1`
  - `LD_LIBRARY_PATH=/opt/mxdriver/lib:/opt/maca/lib:/opt/maca/ompi/lib:/opt/maca/mxgpu_llvm/lib`
  - `PATH=/opt/conda/bin:/opt/maca/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin`
  - `MACA_DIRECT_DISPATCH=1`
  - 仅当 MACA 主次版本属于 `{3.5, 3.6}` 时额外注入 `-e DISABLE_MAP2XPU=1`；版本从 `IMAGE_TAG` 的 `maca.ai<x.y.z.w>` 段提取（如 `maca.ai3.7.1.12` → `3.7.1.12`），主次版本取前两段。
- `--shm-size` 默认值在源文件中不一致：`container_exec.py` 与 `kernel_build.py` 的 flags 固定 `100gb`，`container_lifecycle.py` 的 `--shm-size` 默认 `32g`（`container-create.md` 模板用 `<shm_size>` 占位）。引用时必须说明取值来自哪个脚本常量。
- **文档模板与脚本实现差异**：上述 `MACA_PATH`、`LD_LIBRARY_PATH`、`PATH`、`MACA_DIRECT_DISPATCH` 与 `DISABLE_MAP2XPU` 来自 `container-create.md` 模板；`container_lifecycle.py` 的 `build_docker_run_cmd` 默认只生成设备、privileged、video 组、seccomp/apparmor、shm、memlock、volume、`env_extra` 与 `MACA_VISIBLE_DEVICES`，不会自动注入这些 env 或条件变量，需要时须经 `env_extra` 显式传入。
- 资源建议：`--cpus`、`--memory`、`--shm-size` 需先 `nproc; free -g` 按宿主机实情下调（源示例：48C/251G 机器用 `--cpus=40 --memory=200g --shm-size 100g`）；根分区使用率 >95% 时 overlay/`/tmp` 不可写，需把临时目录放到大盘并注入 `TMPDIR`/`XDG_CACHE_HOME`。

### 执行层默认环境变量（`container_exec.py`）

`DEFAULT_CONTAINER_RUNTIME_ENV`（`docker exec -e` 注入，调用方环境变量可覆盖默认值）：

| 变量 | 默认值 |
|---|---|
| `MACA_SMALL_PAGESIZE_ENABLE` | `1` |
| `TRITON_ENABLE_MACA_CHAIN_DOT_OPT` | `1` |
| `TRITON_ENABLE_MACA_OPT_MOVE_DOT_OPERANDS_OUT_LOOP` | `1` |
| `MACA_QUEUE_SCHEDULE_POLICY` | `1` |
| `PYTORCH_ENABLE_PG_HIGH_PRIORITY_STREAM` | `1` |

`docker_exec` 还附加 `FEATURE_MERGE_IN_CONTAINER=1`，并只对非空值传 `-e KEY=VALUE`。这些是工作流约定，环境变量名可能随 TRITON/PyTorch 版本变化。

## MACA_VISIBLE_DEVICES 与挂载约定

- 非空 `maca_visible_devices` 只生成 `-e MACA_VISIBLE_DEVICES=<value>`，**不生成其他运行时的可见性变量**。
- 取值只允许 `^[0-9]+(,[0-9]+)*$`（数字与逗号；禁止空格、范围、负数、通配符、shell 片段）；`container_lifecycle.py` 校验不通过报 `INVALID_GPU_DEVICES`。
- 若附加参数中同时手写了 `MACA_VISIBLE_DEVICES` 且与 `gpu_visible_devices` 不一致，源模板要求视为输入冲突返回错误，不得静默选其一。
- 卷映射约定：`~` 不能直接进入 `-v`，先解析 `$HOME`；模型/数据集/日志/prompt 等按容器内约定路径映射；宿主路径不要直接注入容器环境变量。容器名把 `/`、空格替换为 `_`；重建时只允许清理同名容器（`docker ps -a --filter name=<name>` → `docker stop` → `docker rm -f`），不得扩大到其他容器。

## 创建后校验与健康/故障保留

### 校验（源文档 vs 源脚本）

源文档要求：

```bash
docker inspect <container_name> --format '{{json .HostConfig.Devices}}'
# 要求含 /dev/dri、/dev/mxcd、/dev/infiniband 三项
docker exec <container_name> mx-smi -L
# available_gpu_count >= 1；含 "not available" 判不可用，再执行 mx-smi --show-unavailable-reason
```

- 源脚本 `container_lifecycle.py` 的 `cmd_create` 校验：解析 `HostConfig.Devices` 后检查 `/dri` 与 `/mxcd` 存在，`gpu_ok = mx-smi -L 成功且 stdout 不含 "not available"`；失败分别返回 `DEVICE_MAPPING_MISSING` 或 `GPU_NOT_DISCOVERED`。
- **证据边界**：脚本实际只校验 `/dri` 与 `/mxcd` 两项，未校验 `/dev/infiniband`（与文档要求三项不一致，待核实/改进）；`mx-smi: command not found` 在文档中视为失败。

### 健康状态与故障保留

- `docker inspect --format '{{.State.Status}}|{{.State.Running}}|{{.State.ExitCode}}|{{.State.OOMKilled}}|{{.State.Error}}'` 解析五类状态：`Running`、`Stopped`、`OOMKilled`、`AbnormalExit`、`StateError`。
- OOMKilled（OOM）或 `AbnormalExit`（非 0 退出）触发故障保留：采集 `docker logs --tail 50`、`mx-smi -L`（含 `not available` 时补 `mx-smi --show-unavailable-reason`），**保留容器不删除**（`abort: true`），等待上层决定。
- 复用/进入时若容器已停止先 `docker start` 并等待就绪；`reuse` 会尝试 `pip list` 检查环境但因错误处理返回 `pip_available` 字段。
- 清理的 teardown 动作：`status-only`、`kill-serve-only`、`auto-abort`（脚本支持）、`stop`、`remove`、`force-remove`；文档称六选一但表格只列 5 项且脚本还含 `auto-abort`（待统一）。删除成功后复查容器名残留；中止保留路径容器保留属预期。

## 容器内 mx-report 挂载要求

若需在容器内使用 `mx-report` 收集日志和环境信息，源手册列出的采集条件如下。这些是诊断采集条件，不是普通容器运行必需；其中 `--privileged=true`、`/sys/kernel`、`/var/log`、`/usr/bin/kmd_diagnostic.sh` 等宿主挂载会扩大权限与暴露面，仅说明用途和风险，不是推荐直接执行的步骤：

| 参数/条件 | 用途（源手册） | 风险/边界 |
|---|---|---|
| `--device=/dev/dri`、`--device=/dev/mxcd` | 在容器内访问 GPU 设备 | 设备访问权限；普通容器同样需要 |
| `-v /sys/devices:/sys/devices` | 源手册列出的挂载项（原文未单独解释用途） | 暴露宿主 sysfs 设备信息，按采集需求评估 |
| `-v /sys/kernel:/sys/kernel` + `--privileged=true` | 收集 `xcore_config_id` | `--privileged` 提供广泛权限，sysfs 暴露内核信息；不是普通运行必需 |
| `--privileged=true` | 源手册容器采集示例要求配合 `/sys/kernel` 等使用 | 广泛权限与宿主访问，属高风险采集条件 |
| `-v /opt/maca:/opt/maca` | 源手册列出的 SDK/工具路径挂载 | 暴露宿主安装树（默认读写挂载），注意写入影响与权限 |
| `-v /var/log:/var/log` | 在容器内收集日志 | 暴露宿主日志（可能含敏感信息），按需挂载 |
| `-v /usr/bin/kmd_diagnostic.sh:/usr/bin/kmd_diagnostic.sh` | 收集 KMD 诊断信息 | 挂载宿主可执行文件，需确认来源与权限 |
| `-p 0.0.0.0:<hostPort>:<container_port>` | 源手册容器模板的端口映射参数 | 端口暴露到所有接口，注意网络策略与暴露面 |
| `--hostname <container_ID>-主机名` | 便于区分物理机与追溯 | 命名约定，不是隔离控制 |

- 源手册建议 KMD 日志一般在物理机采集；若确需在容器内获取，需把 `/var/log` 与 `/proc` 挂进容器。
- `mx-report --get-envinfo` 在容器内同样需要 `--privileged` 与 `-v /sys/kernel:/sys/kernel`；需要日志时再加 `-v /var/log:/var/log`；`--hostname <container_ID>-主机名` 便于追溯物理机。

## 失败/反例与证据边界

- **误用其他厂商语法**：加 `--gpus all` 或 `--runtime=nvidia` 会卡在 `Created`，不是 GPU 驱动没装；源模板改用设备映射与 `--group-add video`，同时注意源模板中的特权/隔离与宿主挂载风险（见参数表）。
- **缺 `/dev/infiniband`**：不先检查存在就直接挂载会使 `docker run` 直接失败；应检查后决定是否去掉该挂载。
- **把约定当硬约束**：`--shm-size` 的 32g/100gb、`--privileged`、默认 env 都是工作流约定；不同源文件默认值不同，引用时须注明来源脚本。
- **只信脚本校验**：`container_lifecycle.py` 只查 `/dri` 与 `/mxcd`，不查 `/dev/infiniband`；若需要完整三项校验，应使用文档步骤或 inspect 输出人工核对（待核实）。
- **覆盖可见性变量**：手写 `MACA_VISIBLE_DEVICES` 与参数冲突应报错；不要同时生成或覆盖其他运行时的可见性变量。
- **证据边界**：本地来源无 Git 元数据；未在 c500/c550/c600u 实机跑过容器创建/健康/清理；源模板未按型号区分，c600u 仅是容器注入机制层面的适用推断，不代表源文或实机已验证。

## 相关卡与参考

- 先核对宿主机驱动、SDK 与设备节点是否就绪时，跳到 [MACA SDK 与驱动安装布局](../../../metax/hardware/guides/maca-sdk-driver-install-layout.md)；需要在容器内查询设备字段或排查设备忙/权限时，跳到 [mx-smi 命令参考](../../../metax/hardware/guides/mx-smi-command-reference.md)。
- 要在容器内收集日志、环境信息或确认挂载风险时，跳到 [mx-report 命令参考](../../../metax/hardware/guides/mx-report-command-reference.md)。
- 若 GPU 任务由 Kubernetes 自动注入 SDK/设备而非手工 `docker run`，跳到 [MetaX K8s GPU Operator：driver 与 MACA 生命周期](../../../metax/maca/guides/metax-k8s-driver-and-maca-lifecycle.md) 以及 [gpu-device 模式与 sGPU](../../../metax/maca/guides/metax-k8s-gpu-device-modes-and-sgpu.md)。
- 需要端到端部署步骤或平台背景时，跳到 [SGLang 部署检查清单](../../../inference/sglang/guides/deploy-checklist.md)、[SGLang 硬件 C500 指南](../../../inference/sglang/guides/hardware-c500.md) 与 [SGLang 硬件 C600-U 指南](../../../inference/sglang/guides/hardware-c600u.md)；目录入口见 [kernel/shared 指南索引](index.md)。
- 来源清单：`sources/evidence/agent4kernel-ops/manifest.tsv`。
