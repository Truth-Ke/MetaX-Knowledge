---
type: Guide
title: mx-report 命令参考：日志导出/级别/模块位图、envinfo 采集与对比、die/pid 选项
description: mx-report 386 行命令矩阵的完整整理：默认导出目录语义、--path/--logmodule(umd|firmware|kmd|mccl|all)/-c 持续导出/--set-fwlog-capacity(20Mb×4)/-p 打包与 KMD 软链、KMD 0-8/UMD 0-6/FW 0-5 级别表与默认值、--show-logmodule/--set-logmodule（28 模块 0~0fffffff、需 FW 5:debug）、--get-envinfo 四产物、--compare 五 sheet 与排除字段（单机多卡+双机）、-i/-L/--die/--pid（memInfo.csv）、--dump-queue ARM 限制、容器挂载与卸载。
tags:
- task.lookup
- task.debugging
- topic.runtime
- topic.debugging
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: report-install
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L27-L62
- key: report-export
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L64-L148
- key: report-loglevel
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L151-L232
- key: report-logmodule
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L234-L272
- key: report-envinfo
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L274-L298
- key: report-compare
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L300-L340
- key: report-extra
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L342-L378
aliases:
- mx-report-command-reference
- mx-report 命令参考
- mx-report 日志级别
- mx-report envinfo compare
- mx-report logmodule
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: report-install-container
  kind: doc
  section: 核心结论：安装、默认导出目录与容器
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - report-install
  - report-extra
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L27-L62
  note: mx-report 是 MetaX GPU 日志管理工具，收集 KMD/UMD/Firmware（及 MCCL）日志并查询/设置日志级别；随驱动/GPU 软件包默认安装到 /opt/maca/bin/mx-report，驱动卸载自动卸载，root 也可直接删除 /opt/maca/bin/mx-report 卸载。容器内使用需增加 --device=/dev/dri --device=/dev/mxcd、-v /sys/devices:/sys/devices、-v /sys/kernel:/sys/kernel、-v /opt/maca:/opt/maca、-v /var/log:/var/log、-v /usr/bin/kmd_diagnostic.sh:/usr/bin/kmd_diagnostic.sh、-p 端口映射、--hostname <host_name>、--privileged=true；/sys/kernel+privileged 用于 xcore_config_id，/var/log 收集日志，kmd_diagnostic.sh 收集 KMD 诊断；推荐 hostname 为 <container_ID>-主机名。
- id: report-export-options
  kind: doc
  section: 日志导出选项与持续导出
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - report-export
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L64-L148
  note: 裸 mx-report 导出当前 GPU 所有模块日志及环境信息，默认放当前目录“主机名_时间戳”文件夹；--path <dir> 指定目录；--logmodule umd|firmware|kmd|mccl|all 指定模块，未指定默认 KMD/UMD/Firmware/MCCL 全导；-c/--continue 持续导出（可配 --logmodule），环境信息一次性收集、勿过早 Ctrl+C；--set-fwlog-capacity <size, count> 设置持续导出时 Firmware 单文件大小与数量，默认 20Mb、4 个文件；-p/--pack <folder> 打包导出文件夹。Note：非持续导出时 KMD 日志是软链接，推荐用 mx-report -p 打包以包含源文件；容器场景一般不建议获取 KMD 日志（应在物理机获取），确需时启动挂载 /var/log 与 /proc。--dump-queue --pid <pid> 在进程 Hang 住时导出异常进程数据到当前目录以 pid 命名的 json，pid 来自 mx-smi --show-process，可用 -i 指定设备（默认所有），暂不支持 ARM 环境。
- id: report-loglevels
  kind: doc
  section: 日志级别表与 UMD 进程前提
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - report-loglevel
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L151-L232
  note: 级别（均重启恢复默认）：KMD 8 debug、7 info、6 notice、5 warn、4 error、3 crit、2 alert、1 emerg、0 none，默认 info；UMD 6 verbose、5 debug、4 info、3 warn、2 error、1 fatal、0 none，默认 error；FW 5 debug、4 info、3 warn、2 error、1 fatal、0 none，默认 info。--show-loglevel 显示 Firmware IP（MXC500 系列 smp0,smp1,ccx0,ccx1,ccx2,xcore；MXC600 系列 smp0,smp1,xcore,eth）、KMD 及运行中 UMD 进程级别；--set-loglevel <moduleName,ipName,loglevel> 设置（模块名+IP+级别）。UMD 进程的级别查询/设置需在启动 UMD 进程前设置环境变量 MACA_PATH 与 MCTX_TARGET_INIT=true（拉起 rpc 服务）。
- id: report-logmodule
  kind: doc
  section: 日志模块位图与生效条件
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - report-logmodule
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L234-L272
  note: --show-logmodule 查询板卡 Firmware 日志模块状态，默认 00000001（该 IP 第一个模块打开）；C588 支持 --die 分 die 显示。--set-logmodule <ipName,state> 设置：1 打开、0 关闭，f（二进制 1111）打开 4 个模块；每个 IP 共 28 个日志模块（0~0fffffff）；仅当 Firmware 该 IP 日志级别为 5:debug 时生效。源示例：先 mx-report --show-loglevel 检查 smp0 是否为 5:debug，不是则 sudo mx-report --set-loglevel firmware,smp0,5，再用 sudo mx-report --set-logmodule smp0,0x1f 开启前 5 个模块。
- id: report-envinfo-compare
  kind: doc
  section: envinfo 采集与 compare 对比
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - report-envinfo
  - report-compare
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L274-L340
  note: mx-report --get-envinfo 仅收集当前设备环境信息到“主机名_时间戳”文件夹，四产物：envinfo.json（全部环境信息）、envinfo.xlsx（键值对形式）、system_power_supply.txt（系统电源信息）、topo_info.txt（MetaXLink 拓扑、PCIe、NUMA 等）；部分信息需 root；容器内需 --privileged -v /sys/kernel:/sys/kernel（同时收日志加 -v /var/log:/var/log），建议 --hostname <container_ID>-主机名；C588 支持 --die。--compare：双机 mx-report --compare envinfo1.xlsx envinfo2.xlsx，五 sheet：Commoninfo（全部差异）、Server_info（排除 mem_used/mem_free/mem_buff/mem_available）、Env_virable_info（已定义环境变量：值不同或一方缺失，源拼写 virable）、Pip_info（python 包版本差异/缺失）、Device_info（排除 board_type/board_sn）。单机多卡：mx-report --compare envinfo.xlsx，GPU 数 >1 时对比设备 Device_info（排除 board_type/board_sn）。
- id: report-extra-options
  kind: doc
  section: -i/-L/--die/--pid 与 --dump-queue
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - report-extra
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L342-L378
  note: -i ID/--index ID：指定板卡进行日志导出或日志级别查询/设置，未指定默认全部；ID 从 0 起，可用 -L/--list 获取。--die DIE_ID：指定 die 进行日志导出，未指定默认所有 die。--pid <pid>：设置 UMD 日志级别（moduleName=umd）时必须指定，pid=all 表示所有进程；立即或持续导出日志时加 --pid 会把与进程相关的内存使用数据收集到子目录 umd/memInfo.csv。卸载：驱动卸载自动卸载 mx-report，或 root 删除 /opt/maca/bin/mx-report。
- id: report-boundary
  kind: doc
  section: 失败/反例与证据边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - report-install
  - report-export
  - report-loglevel
  - report-logmodule
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L137-L148
  note: 风险/反例：--dump-queue 不支持 ARM；容器场景 KMD 日志建议在物理机采集（容器内取 KMD 需挂 /var/log 与 /proc）；--show-loglevel 的 Firmware IP 列表区分 C500 与 C600 系列；所有日志级别与模块设置重启后恢复默认；--set-logmodule 仅在对应 Firmware IP 日志级别为 5:debug 时生效（否则看似成功但无效果）；UMD 级别查询/设置需在启动 UMD 进程前设置 MACA_PATH 与 MCTX_TARGET_INIT=true；--pid 为 UMD 级别设置必填；非持续导出 KMD 日志是软链接，直接拷文件夹可能漏源文件；导出/采集/设置日志级别属收集或运行时配置操作，设置类应作为维护变更并评估影响。来源为本地只读工作区 command-matrix.md；未在目标机执行。
---

# mx-report 命令参考：日志导出/级别/模块位图、envinfo 采集与对比、die/pid 选项

## 核心结论：安装、默认导出目录与容器

- `mx-report` 是 MetaX GPU 日志管理工具：负责收集 KMD、UMD、Firmware（及 MCCL）日志，并查询/设置三类模块日志级别。
- 安装：随 GPU 软件包/驱动安装默认放在 `/opt/maca/bin/mx-report`；驱动卸载后自动卸载；源手册也记录可由 root 直接删除该二进制完成卸载（破坏性操作，仅记事实，不提供步骤）。
- 默认导出：裸 `mx-report` 导出当前 GPU 所有模块日志及环境信息，默认存到当前目录下 **`主机名_时间戳`** 文件夹；`--path <target_path>` 可指定目录。
- 容器内使用需增加以下挂载/参数（源文档）。其中 `--privileged=true`、`/sys/kernel`、`/var/log` 挂载和宿主二进制映射会扩大容器权限与信息暴露；这里只解释采集用途与风险，不是推荐直接执行的步骤：

```text
--device=/dev/dri --device=/dev/mxcd
-v /sys/devices:/sys/devices -v /sys/kernel:/sys/kernel
-v /opt/maca:/opt/maca -v /var/log:/var/log
-v /usr/bin/kmd_diagnostic.sh:/usr/bin/kmd_diagnostic.sh
-p 0.0.0.0:<hostPort>:<container_port>
--hostname <host_name> --privileged=true <image ID> /bin/bash
```

  - `-v /sys/kernel:/sys/kernel` + `--privileged=true` 用于收集 `xcore_config_id`；
  - `-v /var/log:/var/log` 用于收集日志；
  - `-v /usr/bin/kmd_diagnostic.sh:/usr/bin/kmd_diagnostic.sh` 用于收集 KMD 诊断信息；
  - 推荐 `--hostname` 使用 `<container_ID>-主机名`，便于区分物理机；容器设备注入与最小权限边界见 [MetaX GPU 容器设备注入](../../../kernel/shared/guides/maca-container-device-injection.md)。
- 来源为本地只读工作区 `command-matrix.md`。

## 日志导出选项与持续导出

| 选项 | 行为 |
|---|---|
| `mx-report` | 导出当前 GPU 所有模块日志及环境信息到当前目录 `主机名_时间戳` 文件夹 |
| `--path <target_path>` | 指定导出目录，完成后打印存放地址 |
| `--logmodule <umd\|firmware\|kmd\|mccl\|all>` | 仅导出指定模块；未指定默认 KMD、UMD、Firmware、MCCL 全部 |
| `-c, --continue` | 持续导出 KMD/UMD/Firmware/MCCL 日志及环境信息，可配合 `--logmodule`；环境信息一次性收集，**勿较早 Ctrl+C** 以免收集不全 |
| `--set-fwlog-capacity <size, count>` | 持续导出时设置 Firmware 单文件大小与文件数量；默认 `20Mb`、`4` 个文件 |
| `-p, --pack <target file folder>` | 将导出文件夹打包 |
| `--dump-queue --pid <pid>` | 进程 Hang 住时导出异常进程数据到当前目录以 pid 命名的 json；pid 来自 `mx-smi --show-process`；`-i` 选设备（默认所有）；**暂不支持 ARM** |

- 注意：**非持续导出时 KMD 日志文件是软链接**，直接复制文件夹可能漏掉源文件；推荐用 `mx-report -p` 打包。
- 容器场景一般不建议获取 KMD 日志，应到对应物理机获取；若确需在容器内获取，需在启动时把 `/var/log` 与 `/proc` 挂载进容器。
- 日志导出与环境采集会写文件夹/文件；`--dump-queue` 用于异常排查，属收集操作但可能产生较大文件。

## 日志级别表与 UMD 进程前提

| 模块 | 级别取值（高→低） | 默认 | 说明 |
|---|---|---|---|
| `kmd` | 8 debug、7 info、6 notice、5 warn、4 error、3 crit、2 alert、1 emerg、0 none | info | 重启后恢复默认 |
| `umd` | 6 verbose、5 debug、4 info、3 warn、2 error、1 fatal、0 none | error | 重启后恢复默认 |
| `firmware` | 5 debug、4 info、3 warn、2 error、1 fatal、0 none | info | 重启后恢复默认 |

- `--show-loglevel`：显示 Firmware（MXC500 系列 IP：`smp0,smp1,ccx0,ccx1,ccx2,xcore`；MXC600 系列 IP：`smp0,smp1,xcore,eth`）、KMD 及运行中 UMD 进程的日志级别。
- `--set-loglevel <moduleName,ipName,loglevel>`：设置指定模块与 IP 的级别（IP 可先用 `--show-loglevel` 查看）。属运行时配置写操作，需权限与影响评估；本卡只记语义与风险。
- **UMD 进程前提**：对 UMD 进程做日志级别查询/设置前，需在启动 UMD 进程前设置环境变量 `MACA_PATH` 和 `MCTX_TARGET_INIT=true`（拉起 rpc 服务）。

## 日志模块位图与生效条件

- `--show-logmodule`：查询板卡 Firmware 日志模块状态，默认 **`00000001`**（该 IP 第一个模块开关打开）；C588 支持 `--die` 分 die 显示。
- `--set-logmodule <ipName,state>`：设置指定 IP 日志模块状态：
  - `1` = 打开；`0` = 关闭；`f` = 二进制 `1111`，打开 4 个模块；
  - 每个 IP 共 **28 个日志模块**（位图范围 `0~0fffffff`）；
  - **仅当 Firmware 该 IP 日志级别为 `5:debug` 时生效**。
- 源示例流程（运行时写操作，仅作生效条件说明，不是执行步骤）：
  1. `mx-report --show-loglevel` 查看 SMP0 是否 `5:debug`；
  2. 若不是，`sudo mx-report --set-loglevel firmware,smp0,5`；
  3. 再 `sudo mx-report --set-logmodule smp0,0x1f` 打开 SMP0 前 5 个模块。

## envinfo 采集与 compare 对比

### `--get-envinfo`

```bash
mx-report --get-envinfo
```

- 仅收集当前设备环境信息，输出到当前目录 `主机名_时间戳` 文件夹；部分信息需 root；C588 支持 `--die`。
- 四个产物：
  - `envinfo.json`：全部环境信息（JSON）；
  - `envinfo.xlsx`：键值对形式环境信息；
  - `system_power_supply.txt`：系统电源信息；
  - `topo_info.txt`：设备 MetaXLink 拓扑、PCIe 信息、NUMA 等。
- 容器内采集需 `--privileged -v /sys/kernel:/sys/kernel`；如同时收集日志再加 `-v /var/log:/var/log`；建议 `--hostname <container_ID>-主机名`。

### `--compare`

```bash
mx-report --compare envinfo1.xlsx envinfo2.xlsx   # 两台服务器
mx-report --compare envinfo.xlsx                  # 同一服务器多 GPU
```

- 双机对比 sheet：

| Sheet | 对比内容 |
|---|---|
| `Commoninfo` | 所有存在差异的指标值 |
| `Server_info` | 服务器指标差异，排除 `mem_used`、`mem_free`、`mem_buff`、`mem_available` |
| `Env_virable_info` | 已定义环境变量列表：均包含但值不同，或一方包含另一方不包含（源拼写为 `Env_virable_info`） |
| `Pip_info` | Python 安装包：版本不同或一方缺失 |
| `Device_info` | 设备指标差异，排除 `board_type`、`board_sn` |

- 单机多卡：`mx-report --compare envinfo.xlsx`；GPU 数 >1 时对比不同 GPU 设备的 `Device_info`（排除 `board_type`、`board_sn`）。

## -i/-L/--die/--pid 与 --dump-queue

| 选项 | 说明 |
|---|---|
| `-i ID, --index ID` | 指定板卡进行日志导出或日志级别查询/设置；未指定默认全部板卡；ID 从 0 起，可用 `-L/--list` 查看 |
| `-L, --list` | 获取板卡 ID 信息 |
| `--die DIE_ID` | 指定 die 进行日志导出；未指定默认所有 die（C588 支持） |
| `--pid <pid>` | 设置 UMD 日志级别（`moduleName=umd`）时必填，`all` 表示所有进程；立即/持续导出日志时添加该参数会把进程相关内存使用数据收集到子目录 `umd/memInfo.csv` |
| `--dump-queue --pid <pid>` | 进程 Hang 时导出异常进程数据到 pid 命名 json；不支持 ARM；`-i` 选设备 |

## 失败/反例与证据边界

- **`--dump-queue` 不支持 ARM**：在 ARM 环境不可用不是命令拼写错误。
- **KMD 日志容器边界**：容器内一般不建议取 KMD 日志，应到物理机；确需时挂 `/var/log` 与 `/proc`。
- **软链接陷阱**：非持续导出的 KMD 日志是软链接，不用 `-p` 打包会漏源文件。
- **IP 列表随型号不同**：`--show-loglevel` 的 Firmware IP：MXC500 系列 `smp0,smp1,ccx0,ccx1,ccx2,xcore`；MXC600 系列 `smp0,smp1,xcore,eth`，不要混用。
- **级别重启丢失**：KMD/UMD/FW 级别设置重启后恢复默认（info/error/info），不能当成持久化配置。
- **logmodule 静默无效**：`--set-logmodule` 仅在对应 IP 的 Firmware 日志级别为 `5:debug` 时生效；先查再设，否则可能“设置成功”但无日志变化。
- **UMD 前提**：UMD 级别查询/设置需启动前设置 `MACA_PATH` 与 `MCTX_TARGET_INIT=true`；设置 UMD 级别必须带 `--pid`。
- **操作性质**：`--set-loglevel`/`--set-logmodule` 是运行时配置写操作，需权限与变更评估；`--get-envinfo` 部分项需 root；本卡只记录语义与风险。
- **证据边界**：来源为本地只读工作区 command-matrix.md；未在 C500/C550 目标机执行。

## 相关卡与参考

- 需要与 `mx-report` 配套的 `mx-smi` 查询/风险分层或 `mx-diagease` 诊断，跳到 [mx-smi 命令参考](mx-smi-command-reference.md) 与 [mx-diagease 命令参考](mx-diagease-command-reference.md)。
- 要在容器内采日志或核对设备注入，跳到 [MetaX GPU 容器设备注入](../../../kernel/shared/guides/maca-container-device-injection.md)；要核对 SDK/驱动布局，跳到 [MACA SDK 与驱动安装布局](maca-sdk-driver-install-layout.md)。
- 要把环境/功耗信息用于压测验收，跳到 [宿主机性能预设与功耗包络](server-perf-env-and-power-envelope.md) 与 [mxvs 验收测试套件命令面](mxvs-acceptance-test-suite.md)。
- 来源清单：`sources/evidence/agent4kernel-ops/manifest.tsv`。
