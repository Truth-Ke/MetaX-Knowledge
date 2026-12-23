---
type: Runbook
title: Kernel Hang 与同步死锁排查：mx-report、mx-diagease 运行时日志与最后可见进度分流
description: 面向 Kernel Hang、同步死锁与运行期异常的排查手册：先按最后可见进度在主机、stream/event 依赖、是否 launch、通信与框架间分流；mx-report --dump-queue --pid 导出 hang 进程数据（ARM 不支持）、mx-report 日志导出/级别/模块/envinfo/compare；mx-diagease 诊断模块与默认配置、-m 监控异常文本与 3% counter 阈值、--check 与 log -p EID 解析；容器故障保留、退出条件与回退。
tags:
- task.debugging
- task.validation
- topic.debugging
- topic.tooling
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: mxreport-ops
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L5-L62
- key: mxreport-export
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L89-L148
- key: mxreport-levels
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L157-L232
- key: mxreport-modules-env
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L234-L370
- key: mxdiag-overview
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L36-L46
- key: mxdiag-params
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L85-L147
- key: mxdiag-items
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L157-L290
- key: mxdiag-monitor
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L326-L445
- key: mxdiag-check-log
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L459-L532
- key: container-fault
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/SKILL.md#L130-L136
aliases:
- hang-and-runtime-log-diagnosis
- Kernel Hang 排查
- 同步死锁排查
- Hang 诊断
- mx-report dump-queue
- mx-diagease
- EID 0x2102
- 运行时日志诊断
- 卡死排障
platforms:
- c500
- c550
symptoms:
- 进程异常 Hang 住或长时间无进展，需要保留进程现场（mx-smi --show-process 可见 pid）
- 运行期日志出现 EID（如 0x2102 shader exception illegal_inst）或 SYSTEM ERROR（SMP c2p response invalid）
- 功耗/温度/PCC/Power brake/DI-DT 监控出现 warning/critical 或 counter 采集失败
- 设备 PCIe/MetaXLink/固件状态需要核对，或容器 OOM/异常退出需要保留现场
steps:
- 先保留现场并记录“最后可见进度”：容器异常退出/OOM 时执行 docker logs --tail 50 <name>、mx-smi -L，含 not available 再执行 mx-smi --show-unavailable-reason，保留容器不删除；用 mx-smi --show-process 获取 hang 进程 pid。
- 按最后可见进度分流：主机/进程 → stream/event 依赖 → 是否 launch → 通信 → 框架；只按对应分支收集证据，不用 mx-report/mx-diagease 输出直接断言同步死锁或根因。
- Hang 进程导出：在目标环境执行 mx-report --dump-queue --pid <pid> [-i <device>]（ARM 不支持），将异常进程数据导出为当前目录 <pid>.json 后分析。
- 导出日志并核对级别：用 mx-report --show-loglevel 查 KMD/UMD/Firmware 级别（UMD 需进程启动前设 MACA_PATH 与 MCTX_TARGET_INIT=true）；如确需提高级别（KMD 0-8、UMD 0-6、FW 0-5，默认 info/error/info，重启恢复），应由有权限的操作者在目标管理员授权下评估 --set-loglevel <module,ip,level>；需要细模块日志时先把目标 firmware ip 设为 5:debug 再用 --set-logmodule <ip,state>（每 IP 28 模块）；用 mx-report [--logmodule umd|firmware|kmd|mccl|all] --path <dir> 导出并按需 -p 打包。
- 解析系统日志：mx-diagease log -p -f <logfile> --detail 按 EID/SYSTEM ERROR 分类查看第一条与最后一条详情（MXMACA 3.7.0+），不要只凭关键字下结论。
- 硬件/固件检查：确保设备无其它用户进程（源文档写 mx-smi --show-all-process；若目标版本不识别，用 mx-smi --show-process 并在 mx-smi --help 核对）；用 mx-diagease --check [bdfid] 查 Smp 状态、PCIe/MetaXLink 速率宽度、Vbios；需要稳定性和电源/内存诊断时运行 mx-diagease（可用 --module 选 pcie/mxlk/stress/hbm/mc/pcie_atomic/vswitch 或 --configfile；默认配置约 25-40 分钟，任一 FAIL 则 Final Result FAIL）。
- 持续异常/功耗监控（需授权与权限，在受控设备由操作者评估）：mx-diagease -m -t <seconds|hh:mm:ss>（或省略 -t 直到 Ctrl+C）或 -m -r "<program>" 拉起压测，按异常日志文本与 PCC/PwrBrk/DI-DT counter 3% 阈值记录；退出后保留 healthy/WARNING/CAUTION/CRITICAL 汇总。
- 需要比较环境时：mx-report --get-envinfo 生成 envinfo.json/xlsx、system_power_supply.txt、topo_info.txt（部分需 root；容器需 privileged 与 /sys/kernel、/var/log），多机用 --compare envinfo1.xlsx envinfo2.xlsx（五页对比），单机多卡用 --compare envinfo.xlsx。
exit_criteria:
- 已定位到可复现的证据类别与具体日志/结果：hang dump JSON（<pid>.json）、EID/SYSTEM ERROR 分类、监控 WARNING/CAUTION/CRITICAL 文本与 counter、mx-diagease 诊断模块 PASS/FAIL 或 --check 字段之一，并记录命令、输出路径与目标设备。
- 若证据不足以定位根因，已保存全部现场（容器日志、dump、mx-report 日志包、mx-diagease 日志/CSV）并明确下一步需要用户/厂商确认的项，而不是猜测根因。
- 所有受保护配置未被擅自修改；高日志级别的副作用已记录（重启恢复默认或按原值回设）。
rollback: 停止监控/诊断进程（Ctrl+C 或等待 -t 结束），不删除容器与日志；若调高过日志级别，记录改动并在重启后恢复默认或按原值重设；不擅自重置设备/重装驱动或修改受保护配置，需用户确认后再执行恢复动作。
claims:
- id: mx-report-hang-dump
  kind: doc
  section: mx-report：Hang 进程导出与日志导出
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxreport-ops
  - mxreport-export
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L89-L148
  note: mx-report 是沐曦通用 GPU 日志管理工具，收集 KMD、UMD、Firmware（及 MCCL）日志并查询/设置日志级别；安装于包内（文档默认 /opt/maca/bin），调用格式 mx-report [选项...]。容器内取证可能涉及 --privileged=true 与设备/宿主目录挂载（如 --device=/dev/dri、--device=/dev/mxcd、-v /sys/devices、-v /sys/kernel、-v /opt/maca、-v /var/log、-v /usr/bin/kmd_diagnostic.sh 及端口映射；含义：让容器访问设备节点、宿主日志与内核信息；风险：--privileged 和宿主挂载显著扩大容器权限与可见范围，仅应由目标管理员在受控已授权环境评估，不直接照抄执行）；其中 --privileged + /sys/kernel 用于 xcore_config_id，/var/log 用于日志，kmd_diagnostic.sh 收集 KMD 诊断信息，hostname 建议 <container_ID>-主机名。直接 mx-report 导出所有模块日志及环境信息，默认落当前目录“主机名_时间戳”文件夹；--path <dir> 指定输出并打印地址；--logmodule <umd|firmware|kmd|mccl|all> 选模块（未指定默认全导）；-c/--continue 持续导出（环境信息一次性收集，勿过早 Ctrl+C）；--set-fwlog-capacity <size, number> 设置持续导出时单个 firmware 日志大小与数量（默认 20Mb、4 个）；-p/--pack <folder> 打包（非持续导出时 KMD 日志是软链接，打包推荐用 mx-report -p 以包含真实源文件；容器内取 KMD 日志一般去物理机，确需容器内需挂载 /var/log 与 /proc）。Hang 关键命令：--dump-queue --pid <pid> 在进程异常 Hang 住时把异常进程数据导出到当前目录以 pid 命名的 json；pid 可通过 mx-smi --show-process 获取；-i/--index 指定设备（默认全部设备）；**该命令暂不支持在
    ARM 环境运行**。
- id: mx-report-levels-modules
  kind: doc
  section: mx-report：日志级别、模块开关与附加选项
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxreport-levels
  - mxreport-modules-env
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L157-L232
  note: 日志级别：KMD 0-8（0 none、1 emerg、2 alert、3 crit、4 error、5 warn、6 notice、7 info、8 debug；默认 info，重启恢复默认）；UMD 0-6（0 none、1 fatal、2 error、3 warn、4 info、5 debug、6 verbose；默认 error，重启恢复）；Firmware 0-5（0 none、1 fatal、2 error、3 warn、4 info、5 debug；默认 info，重启恢复）。--show-loglevel 显示 Firmware（MXC500 IP：smp0/smp1/ccx0/ccx1/ccx2/xcore；MXC600 IP：smp0/smp1/xcore/eth）、KMD 与运行中 UMD 进程的级别；--set-loglevel <moduleName,ipName,loglevel> 指定模块与 ip 设置级别；对 UMD 查询/设置须在启动 UMD 进程前设置 MACA_PATH 与 MCTX_TARGET_INIT=true（拉起 rpc 服务）。日志模块：--show-logmodule 查询 Firmware 日志模块状态，默认 00000001（第一个模块开）；--set-logmodule <ipName,state>，1 开 0 关，f=二进制 1111 打开 4 个模块；每个 IP 共 28 个日志模块（0~0fffffff）；**该设置仅当 Firmware 该 ip 日志级别为 5:debug 时生效**（示例：先查/设 firmware,smp0,5，再 sudo mx-report --set-logmodule smp0,0x1f 开前 5 个模块）。C588 支持 --die 分 die 显示/导出。附加选项：-i/--index ID 指定板卡（0 起始，未指定全板卡，用 -L/--list 查 ID）；--pid <pid> 设置 UMD 日志级别时必填（all 对全部进程），立即/持续导出时加 --pid 会在子目录 umd 下收集该进程内存使用数据 memInfo.csv。副作用：导出/环境采集创建报告；set_loglevel 修改运行时日志配置；需要足够权限。
- id: mx-report-envinfo-compare
  kind: doc
  section: mx-report：envinfo 采集与 compare
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxreport-modules-env
  locator: metax_atomic_skills/skills/mx-report/references/command-matrix.md#L274-L370
  note: mx-report --get-envinfo 仅收集当前设备环境信息到“主机名_时间戳”目录：envinfo.json（全部环境 JSON）、envinfo.xlsx（键值对）、system_power_supply.txt（电源）、topo_info.txt（MetaXLink 拓扑、PCIe、NUMA 等）；部分信息需 root，容器内取证可能需以 --privileged 与 /sys/kernel、/var/log 等宿主挂载收集信息（含义/风险同上：扩大容器权限与可见范围，需管理员授权评估，不直接照抄执行）。对比：两台服务器用 mx-report --compare envinfo1.xlsx envinfo2.xlsx，各页对比 Commoninfo（所有指标差异）、Server_info（排除 mem_used/mem_free/mem_buff/mem_available）、Env_virable_info（已定义环境变量的值差异/单边存在）、Pip_info（Python 包版本差异/单边存在）、Device_info（排除 board_type/board_sn）；同一服务器多 GPU 用 mx-report --compare envinfo.xlsx 对比设备指标差异（Device_info 同样排除 board_type/board_sn）。
- id: mx-diagease-overview-modules
  kind: doc
  section: mx-diagease：适用范围、诊断模块与日志
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxdiag-overview
  - mxdiag-params
  - mxdiag-items
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L157-L290
  note: 'mx-diagease（沐曦一键诊断工具）对单节点设备做 PCIe、MetaXLink（如有）、内存、电源功耗诊断与 GPU 压测，并提供辅助监控模式持续采集电源与功耗数据。前提：已加载驱动；一键诊断时确保程序单独运行在设备上（可用 mx-smi --show-all-process 查用户进程）；**不支持虚拟化后的 GPU，也不支持 sGPU 切分后检测**；文档适用于 MXC500 系列（C500/C500X/C550/C550-PL/C588/N260/X206）与 MXC600 系列（C600/N300/X301/X302），文档示例输出基于 C500。**选项冲突提示**：源文档写 `mx-smi --show-all-process` 查用户进程，而 hang 流程与 mx-report 使用 `mx-smi --show-process` 获取 pid；两者写法不一致，执行前以目标 `mx-smi --help` 确认实际选项，不把单一文档写法当版本保证。参数：-i <deviceId>（0 起始，支持 0,1,5、0-2、0-4,6、all；未指定全部）；--set-loglevel <[0,4]>（0 关闭、1 error、2 warn、3 info 默认、4 debug）；-m/--monitor 监控模式（Ctrl+C 退出汇总）；-q/--quiet 诊断模式不打印过程；-t/--time <seconds|hh:mm:ss> 监控时长（如 -t 100、-t 01:22:35）；--module <pcie|mxlk|stress|hbm|mc|pcie_atomic|vswitch> 诊断模式下选模块；log 子命令解析日志（-p/--parse、-f/--file、--detail）；-r/--run <program> 监控模式下拉起程序（例 mx-diagease -m -r "/opt/maca/bin/mxvs stress --xcore"）；-g/--generate-template 生成默认指标配置；-c/--configfile 指定 json 配置；--check 检查 PCIe/MetaXLink 速率带宽及 smp 状态（可传 bdfid）；-L/--list 列出设备；-i 未指定默认全部。日志文件默认在运行目录
    mxdiag-log/mxdiag_<date>.log，同日追加不覆盖。诊断项目含内存（坏页/位错误/高负载稳定性）、PCIe（H2D/D2H/HD/P2P 带宽 MB/s）、GPU Stress（可配 cpu_stress_enable=0 只做 GPU）、MetaXLink（单双向带宽 MB/s）、电源管理、PCIe atomic（H2D/D2H/D2D，结果存 diagease_pcie_atomic_test.csv，P 通过/F 失败）、vSwitch、PCIe ACS/IOMMU 状态（建议关闭）、主机 CPU 工作模式（建议 performance，powersave 可能拉低频率影响性能）。默认配置 diagease-config.json：pcie 模板 speed=32 GT/s、width=16、bw_h2d=47000、bw_d2h=52000、bw_h2d_d2h=77000、bw_uni_p2p=36000、bw_bi_p2p=73000；metaxlink bw_uni_p2p=49000、bw_bi_p2p=90000；memorytest test_indexes=[0..10]（11 类：Address test walking 1/own address、Moving inversions ones&zeros/8bit/random/32bit、Block move 64、Random number sequence、Modulo 20 random、Bit fade 2 patterns、Memory stress）、mc_stress_cycles=20；stress runtime=300、cpu_stress_enable=1、mxlk_stress_enable=1（模板值，用户可按实际改）。默认配置诊断约 25-40 分钟；输出 Dev/hbm/MC/pcie/stress/mxlk/power 结果表，任一项 FAIL 则 Final Result: FAIL；服务器无对应诊断项（如无 MetaXLink）默认显示 PASS；默认带宽项无目标值仅确保连通性。'
- id: mx-diagease-monitor-anomalies
  kind: doc
  section: mx-diagease：监控模式、异常文本与 counter 阈值
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxdiag-monitor
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L326-L445
  note: '监控命令 sudo mx-diagease -m -t <time>（-t 支持秒或 hh:mm:ss；不传 -t 则持续到 Ctrl+C 并显示汇总）；监控功耗、温度、PCC、Power brake、DI/DT、Power state(deepsleep) 等，日志同样在 mxdiag-log。异常日志文本（监控项表）：功耗—Device (xxx) power exceeds limit. / get power failed.；过温—vr/chip/board temperature exceeds limit.、chip/board temperature fault.(CTF)、get temperature failed.；PCC—warning Pcc / critical Pcc，warning=单位时间 pcc counter 占比不超过 3%、critical=超过 3%，set/get counter failed: Pcc，cleared counter unexpectedly: Pcc；Power brake—warning/critical Pwrbrk，warning 单位时间 pwrbrk counter 占比不超过 3%、critical 超过 3%，set/get counter failed: Pwrbrk，cleared counter unexpectedly: Pwrbrk；DI/DT—warning/critical Didt，warning 单位时间 counter 占比不超过 3%、critical 超过 3%，set/get counter failed: Didt，cleared counter unexpectedly: Didt；Power state—critical power state error.、get clocks failed.。退出汇总：健康显示 Device xxx is healthy；异常实时打印并汇总为 WARNING/CAUTION/CRITICAL 行（示例 WARNING power exceeds limit、CAUTION warning Didt、CAUTION get temperature info failed、CRITICAL critical power
    state error）。-r/--run 可在监控模式下拉起程序（如 mxvs stress --xcore）。3% 是文档定义的 counter 阈值，不能当作设备健康通用门限外推到其它版本/型号。'
- id: mx-diagease-check-log
  kind: doc
  section: mx-diagease：--check 与 log -p EID 解析
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxdiag-check-log
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L459-L532
  note: 无驱动检查（MXMACA 2.31.0+）：先用 mx-diagease -L 看 BDF ID，再 mx-diagease --check <bdfid> 查看 smp 状态、PCIe/MetaXLink 速率/宽度、固件版本与名称。C500 示例输出：Smp0 Init.All.Finish、PCIe link speed Gen5、PCIe link width x16、MetaX link4/5/6 speed Gen5/width x16、Vbios Version 1.23.0.0-7066、Vbios Binary Name C500；这些是文档示例值，不代表所有板卡。日志解析（MXMACA 3.7.0+）：mx-diagease log -p -f <logfile> --detail 解析 MXMACA 与 Driver 的 EID 信息及系统错误，按分类打印第一条与最后一条详细信息，示例输出 Total log number:110、BDF ID、Type EID 0x2102 log count:10 下 shader exception pasid error_type:illegal_inst、Type SYSTEM ERROR log count:3 下 SMP1/SMP0 c2p response 1：invalid。该命令只解析给定日志文件，不替代实时监控或一键诊断。
- id: container-fault-retain
  kind: doc
  section: 容器故障保留与诊断分流边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - container-fault
  - mxdiag-overview
  - mxreport-export
  - mxreport-ops
  locator: metax_atomic_skills/skills/metax-container-lifecycle/SKILL.md#L130-L136
  note: '容器故障保留（fault_retain）：采集 docker logs --tail 50 <name>；执行 docker exec <name> mx-smi -L，若输出含 not available 再执行 mx-smi --show-unavailable-reason；保留容器不删除并返回 abort: true，日志/证据落盘到工作区指定目录（参照 fault-retention 参考）。分流边界：进程 Hang 用 mx-report --dump-queue --pid <pid>（ARM 不支持）与 mx-report 日志导出；设备/电源/温度/PCIe 异常用 mx-diagease --check/诊断/监控与 log -p；容器异常退出/OOM 先保留容器与 logs，再做 GPU/驱动诊断。文档未提供 hang 根因自动分类，任何根因归类必须基于实际 EID、日志、dump 与硬件诊断结果，不能凭工具名或模板猜测。'
gaps: []
---
## 直接结论

- 先记录“最后可见进度”（主机/进程、stream/event 依赖、是否 launch、通信、框架），按下方分流表选择取证入口；`mx-report` 与 `mx-diagease` 提供采集、解析和诊断证据，**不会自动判定同步死锁或 hang 根因**。
- 进程 Hang 的现场导出看 `mx-report --dump-queue --pid`（ARM 不支持）与日志级别；EID/SYSTEM ERROR 看 `mx-diagease log -p -f --detail`；设备/功耗/温度/链路看 `--check`、诊断模块与监控。
- 日志级别修改是运行时副作用且重启恢复；容器内 `--privileged` 与 `/sys/kernel`、`/var/log` 挂载只为取证可见性，风险高，不推荐直接照抄执行。
- 3% counter 阈值、模板带宽值、`--check` 示例输出是文档/模板口径，不是通用健康门限；若需判断 kernel 是否真正启动或继续内核剖析，跳转 [silent-no-launch](silent-no-launch.md) 与 [profiling-toolchain](../guides/profiling-toolchain.md)。

## 分流总览

| 现象 | 首选工具/入口 | 产出 | 关键限制 |
|---|---|---|---|
| 进程 Hang 住、需要保留进程状态 | `mx-report --dump-queue --pid <pid>` | 当前目录 `<pid>.json` | ARM 环境不支持；pid 来自 `mx-smi --show-process` |
| 需要 KMD/UMD/Firmware 日志与级别 | `mx-report --show-loglevel` / `--set-loglevel` / `--logmodule` | 日志目录/打包文件 | UMD 查询/设置需 `MACA_PATH` + `MCTX_TARGET_INIT=true`；级别重启恢复默认 |
| 系统日志中的 EID / SYSTEM ERROR | `mx-diagease log -p -f <log> --detail` | 分类摘要（首条/末条详情） | MXMACA 3.7.0+；只解析给定文件 |
| 功耗/温度/PCC/PwrBrk/DI-DT 异常或压测中监控 | `mx-diagease -m [-t ...] [-r "<program>"]` | 实时异常 + 退出汇总 | 需驱动；3% 是文档 counter 阈值，不是通用健康门限 |
| PCIe/MetaXLink/固件状态、内存/压力诊断 | `mx-diagease --check [bdfid]`；`mx-diagease [--module ...]` | 检查输出/结果表/日志 | 默认诊断约 25-40 分钟；不支持虚拟化/sGPU；需独占设备 |
| 容器 OOM/异常退出 | `docker logs --tail 50` + `mx-smi -L` / `--show-unavailable-reason` | 容器日志与 GPU 不可用原因 | 保留容器不删除（fault_retain） |
| 环境差异对比 | `mx-report --get-envinfo` + `--compare` | envinfo.json/xlsx、拓扑/电源文件、对比表 | 部分信息需 root；容器需挂载 /sys/kernel 与 /var/log |

> 这些工具给出采集与诊断证据；源仓文档**没有 hang 根因自动分类**。不要把现象直接等同于根因，按下列步骤交叉验证。

## 从最后可见进度分流：主机、stream/event、launch、通信与框架

“最后可见进度”指主机日志/标准输出中最后一次出现的阶段或调用、`mx-smi --show-process` 的进程状态、trace 中最后一个可见 kernel/API 事件，以及设备日志中最后一条 EID/SYSTEM ERROR。先固定这些时间点的先后关系，再按下表分流；**本卡一手来源只覆盖 mx-report、mx-diagease 与容器 fault_retain，runtime、通信与框架分支通过已有卡核对，任何工具输出都不自动等于同步死锁或根因。**

| 最后可见进度 | 可观察信号（先记录什么） | 退出条件（何时换分支） | 下一步 / 已有卡 |
|---|---|---|---|
| 主机/进程层 | `mx-smi --show-process` 是否可见目标 pid；进程是否已退出、容器是否 OOM/异常退出；`docker logs --tail 50 <name>` 的最后一行与日志是否停止增长；`mx-smi -L` 与 `--show-unavailable-reason` 是否有设备不可用原因；`mx-report --dump-queue --pid <pid>` 是否产出 `<pid>.json`（ARM 不支持）；`mx-report --show-loglevel` 与模块日志是否可采。 | 进程已退出或设备不可用时，先保留容器并走 `mx-diagease --check`/诊断；进程存活且现场已保存时，带最后进度进入 launch/stream/通信/框架分支。`--dump-queue` 成功不等于已证明死锁。 | 非 ARM 才执行 `mx-report --dump-queue --pid <pid>`，保存容器日志、pid、dump 与 `mx-report` 日志包；容器异常先保留不删。平台就绪与设备/OOM 线索跳 [MACA 服务就绪与健康检查](../../../metax/maca/guides/maca-serving-readiness-and-health.md)，框架阶段判定跳 [Serving 运行时故障排查](../../../inference/shared/guides/serving-runtime-failure-triage.md)。 |
| stream/event 依赖 | 最后进度是否停在同步/等待调用或某条 stream 的 kernel 之前；代码中是否有 `mcEventRecord` 与 `mcStreamWaitEvent` 的跨流依赖、是否混用 `mcStreamNonBlocking` 流与 NULL 流（无隐式同步）、等待点之后 trace 是否还有后续活动。注意 `mcEventSynchronize` 对从未 record 的事件会立即返回，`mcStreamDestroy` 也不是同步点，“调用返回成功”不等于事件已被记录或依赖已满足。 | 若没有跨流 event/wait 依赖、单流顺序与显式同步边界已核对，记录核对结果并退出本分支，转 launch/通信/框架；若存在未满足的 event 等待，做最小单流或显式同步复现，不能直接称“同步死锁”。 | 核对事件/流 API 语义与 fork/join 样例跳 [Event](../../../runtime/maca/apis/event.md)、[Stream](../../../runtime/maca/apis/stream.md)、[流回调与错误通知](../../../runtime/maca/apis/stream-callback.md)；需要看等待点前后的 timeline/事件时按 [profiling-toolchain](../guides/profiling-toolchain.md) 采集 mcTracer 等 trace。 |
| 是否 launch | 输出仍是哨兵/旧值，trace 中无预期 kernel 或 launch 事件，或 launch 后 `mcGetLastError()` 非 `mcSuccess`；API 返回成功仍可能选中空 specialization 或空操作路径。`mcLaunchKernel` 的 `args` 必须是参数地址数组；`mcModuleLaunchKernel` 的 `kernelParams`/`extra` 存在头文件与样本冲突且未实测，需小探针验证。 | 确认没有预期 launch/kernel 或输出未被改写时，停在“未启动/空路径”，不要继续按 hang/死锁归因；若预期 launch/kernel 已在 trace/输出中出现，退出本分支，带上 kernel 名称与 stream 信息转 stream/通信/框架或设备诊断。 | 先做哨兵输出与启动后检查，跳 [静默不启动与空操作路径](silent-no-launch.md) 与 [MACA Runtime 内核启动](../../../runtime/maca/apis/launch.md)；确认确实运行后再用 [profiling-toolchain](../guides/profiling-toolchain.md) 抓 kernel。 |
| 通信 | 多卡/多进程最后日志停在通信原语或集合调用前后，某 rank 未到而其他 rank 在等待，或日志出现 rank/timeout/通信错误；可导出 MCCL 模块日志（`mx-report --logmodule mccl`，本卡源支持），并按链接卡核对通信字节量、时延与带宽。单进程/单卡任务不进入此分支。 | 若任务没有通信边界，或各 rank 最后进度不在通信区，退出本分支转 launch/框架；若停在通信边界，保留各 rank 日志、MCCL 日志与指标并用最小集合通信复现，不能仅凭超时断言“死锁”或网络根因。 | 通信原语与失效模式跳 [通信原语](../../../inference/shared/concepts/communication/communication-primitives.md)，字节量/时延/带宽口径跳 [通信指标](../../../inference/shared/concepts/observability/communication-metrics.md)；需要跨 rank 日志与复现合同跳 [Serving 运行时故障排查](../../../inference/shared/guides/serving-runtime-failure-triage.md)。 |
| 框架 | SGLang/vLLM 等日志停在启动、模型加载、KV cache、graph capture、warmup 或 request 等阶段，endpoint/health 未就绪，进程存活但日志长时间不增长或进程退出；按链接卡记录阶段与 watchdog 静默预算（`MODEL_LOAD` 1800s、其它阶段 300s，脚本边界以链接卡为准），并结合 `mx-smi`/容器日志看设备状态。 | 最后可见进度在框架阶段且日志/设备输出没有对应 kernel 或设备错误时，先按框架 triage 固化完整日志与复现，不直接归因 kernel；只有日志、trace 或设备 EID 指向设备/kernel 时，才转本卡 mx-diagease 分支或 launch/stream 分支。 | 先按 [Serving 运行时故障排查](../../../inference/shared/guides/serving-runtime-failure-triage.md) 取首个可信主失败与阶段；就绪/健康判定跳 [服务就绪与健康](../../../inference/shared/guides/serving-readiness-and-health.md)；MACA 的 mx-smi 与设备/OOM 线索跳 [MACA 服务就绪与健康检查](../../../metax/maca/guides/maca-serving-readiness-and-health.md)。 |

> 无论落在哪个分支，都先记录最后可见进度、命令、输出路径、目标设备与时间顺序；只有能闭合到具体 kernel、事件、通信阶段、框架阶段或 EID 的证据才进入下一步，否则按 `exit_criteria` 保留现场并明确未决项。

## mx-report：Hang 进程导出与日志导出

- 工具定位：沐曦通用 GPU 日志管理工具，收集 KMD、UMD、Firmware（及 MCCL）日志并查询/设置三模块日志级别；软件包安装后默认位于 `/opt/maca/bin`。
- 容器内取证权限/挂载示例（仅解释含义与风险）：源文档列出 `--device=/dev/dri`、`--device=/dev/mxcd`、`-v /sys/devices:/sys/devices`、`-v /sys/kernel:/sys/kernel`、`-v /opt/maca:/opt/maca`、`-v /var/log:/var/log`、`-v /usr/bin/kmd_diagnostic.sh:/usr/bin/kmd_diagnostic.sh`、`--privileged=true` 与端口映射。
  - 含义：`--privileged` + `/sys/kernel` 用于收集 `xcore_config_id`；`/var/log` 用于容器内收集日志；`kmd_diagnostic.sh` 用于收集 KMD 诊断信息；hostname 设为 `<container_ID>-主机名` 便于区分物理机。
  - 风险：`--privileged` 与宿主目录挂载会显著扩大容器权限与可见范围，可能影响宿主与其他租户；仅在目标管理员确认授权与隔离边界后由操作者处理，不推荐直接照抄执行。
- 日志导出：
  - 直接 `mx-report`：导出当前 GPU 所有模块日志及环境信息；未指定 `--path` 时落当前目录“主机名_时间戳”文件夹。
  - `--path <target_path>`：指定输出目录并在完成时打印地址。
  - `--logmodule <umd|firmware|kmd|mccl|all>`：选模块；未指定默认导出 KMD、UMD、Firmware、MCCL 全部。
  - `-c/--continue`：持续导出；环境信息一次性收集，**不要过早 Ctrl+C** 以免不完整；可配合 `--logmodule`。
  - `--set-fwlog-capacity <log file size, log files number>`：持续导出时设置 Firmware 单文件大小与文件数，默认 **20Mb、4 个文件**。
  - `-p/--pack <target file folder>`：打包日志目录。非持续导出时 KMD 日志是软链接，推荐用 `mx-report -p` 保证打包的是软链接指向的源文件。
  - 容器场景：一般不建议在容器内取 KMD 日志，应去物理机取；确需容器内获取须在启动时把 `/var/log` 与 `/proc` 挂载进容器。
- **Hang 导出**：`mx-report --dump-queue --pid <pid>` — 进程异常 Hang 住时把异常进程数据导出到当前目录以 pid 命名的 JSON 文件，便于进一步分析；`pid` 通过 `mx-smi --show-process` 获取；`-i` 可指定设备（未指定默认收集所有设备）；**注意该命令暂不支持在 ARM 环境运行**。

## mx-report：日志级别、模块开关与附加选项

> 权限与风险：`--set-loglevel` / `--set-logmodule` 会修改目标运行时日志配置（重启后恢复默认）且需要 root 或相应权限；仅在用户授权与受控设备上由操作者评估执行，不要把示例命令当作无条件推荐。

| 模块 | 级别表（数值: 名称） | 默认级别（重启恢复默认） |
|---|---|---|
| KMD | 8 debug、7 info、6 notice、5 warn、4 error、3 crit、2 alert、1 emerg、0 none | info |
| UMD | 6 verbose、5 debug、4 info、3 warn、2 error、1 fatal、0 none | error |
| Firmware | 5 debug、4 info、3 warn、2 error、1 fatal、0 none | info |

- `--show-loglevel`：显示 Firmware（MXC500 IP：`smp0,smp1,ccx0,ccx1,ccx2,xcore`；MXC600 IP：`smp0,smp1,xcore,eth`）、KMD 与运行中 UMD 进程的日志级别。
- `--set-loglevel <moduleName,ipName,loglevel>`：先 `--show-loglevel` 查可用 ip；Firmware 0-5、KMD 0-8、UMD 0-6。**对 UMD 进程查询/设置须在启动 UMD 进程前设置 `MACA_PATH` 与 `MCTX_TARGET_INIT=true`**（拉起 rpc 服务）。
- `--show-logmodule`：查板卡 Firmware 日志模块状态；默认 `00000001`（该 ip 第一个模块开）；C588 可用 `--die` 分 die 显示。
- `--set-logmodule <ipName,state>`：`1` 开、`0` 关、`f`=二进制 `1111` 打开 4 个模块；每个 ip 共 **28 个日志模块（0~0fffffff）**；**仅当该 ip 的 Firmware 日志级别为 `5:debug` 时生效**。示例（仅说明参数形式；修改运行时配置需权限与授权）：`mx-report --show-loglevel` 确认 `smp0` 为 debug → 否则 `mx-report --set-loglevel firmware,smp0,5` → `mx-report --set-logmodule smp0,0x1f` 打开前 5 个模块。
- 附加选项：
  - `-i ID, --index ID`：指定板卡（0 起始，未指定全部；`-L/--list` 查 ID）。
  - `--die DIE_ID`：分 die 导出，未指定全部。
  - `--pid <pid>`：设置 UMD 级别时必填（`pid=all` 对全部进程）；立即/持续导出时加 `--pid` 会同时收集进程内存使用数据，写入子目录 `umd/memInfo.csv`。
- 副作用：导出/环境采集创建报告；`set_loglevel` 修改运行时日志配置（需要足够权限，重启恢复默认）。

## mx-report：envinfo 采集与 compare

- `mx-report --get-envinfo`：仅收集当前设备环境信息到“主机名_时间戳”目录：
  - `envinfo.json`：全部环境信息 JSON；
  - `envinfo.xlsx`：仅键值对形式；
  - `system_power_supply.txt`：系统电源信息；
  - `topo_info.txt`：MetaXLink 拓扑、PCIe 信息、NUMA 信息等。
  部分信息需 root 才能获取；容器内取证可能需以 `--privileged` 与 `/sys/kernel`、`/var/log` 等宿主挂载收集信息（含义与风险同上：提升容器权限并暴露宿主目录，需管理员授权评估，不直接照抄执行）；建议 `--hostname` 标明来源物理机。
- 对比：
  - 两台服务器：`mx-report --compare envinfo1.xlsx envinfo2.xlsx`，页签：`Commoninfo`（所有指标差异）、`Server_info`（排除 `mem_used/mem_free/mem_buff/mem_available`）、`Env_virable_info`（按预定义环境变量列表对比值不同/单边存在）、`Pip_info`（Python 包版本差异/单边存在）、`Device_info`（排除 `board_type/board_sn`）。
  - 同一服务器多 GPU：`mx-report --compare envinfo.xlsx`（设备数 >1 时对比不同 GPU 指标差异；`Device_info` 同样排除 `board_type/board_sn`）。

## mx-diagease：适用范围、诊断模块与日志

- 定位：单节点设备一键诊断（PCIe、MetaXLink 如有、内存、电源功耗诊断、GPU 压测）+ 辅助监控模式（持续采集电源/功耗相关数据）。
- 前置条件：已加载驱动；一键诊断时确保诊断程序**单独运行在设备上**（源文档写可用 `mx-smi --show-all-process` 查用户进程；该写法与 `mx-smi --show-process` 不同，需按目标 `mx-smi --help` 确认）；**不支持虚拟化后的 GPU，也不支持 sGPU 切分后检测**。
- 文档适用产品：MXC500 系列（C500、C500X、C550、C550-PL、C588、N260、X206）与 MXC600 系列（C600、N300、X301、X302）；文档输出示例基于 C500。**本卡仅覆盖 C500/C550，不外推其它型号的阈值或输出细节。**
- 常用参数：

| 参数 | 说明 |
|---|---|
| `-i <deviceId>` | 指定板卡，0 起始；支持 `0,1,5`、`0-2`、`0-4,6`、`all`；未指定诊断/监控全部 |
| `--set-loglevel <[0,4]>` | 0 关闭日志、1 error、2 warn、3 info（默认）、4 debug |
| `-m, --monitor` | 进入监控模式，持续监控并实时打印异常，Ctrl+C 退出后汇总 |
| `-q, --quiet` | 诊断模式不打印过程输出（默认打印当前诊断项） |
| `-t, --time <time>` | 监控时长，格式 `[seconds]` 或 `[hh:mm:ss]`；不传则持续到 Ctrl+C；例 `-t 100`、`-t 01:22:35` |
| `--module <pcie\|mxlk\|stress\|hbm\|mc\|pcie_atomic\|vswitch>` | 诊断模式下只执行指定模块 |
| `log -p -f <file> --detail` | 解析日志的 EID/系统错误并打印每类第一条/最后一条详情 |
| `-r, --run <program>` | 监控模式下拉起程序并监控（例 `mx-diagease -m -r "/opt/maca/bin/mxvs stress --xcore"`） |
| `-g, --generate-template` | 生成默认指标配置文件 `diagease-config.json` |
| `-c, --configfile` | 指定 json 指标配置 |
| `--check [bdfid]` | 检查 PCIe/MetaXLink 速率带宽及 smp 状态，可传 bdfid |
| `-L, --list` | 列出所有设备 |

- 日志：默认在运行目录 `mxdiag-log/mxdiag_<date>.log`，同一日期追加不覆盖。
- 诊断项目（默认配置）：
  - **内存诊断**：坏页/位错误定位 + 高负载稳定性；11 类 test_indexes `[0..10]`（Address test walking 1 bit / own address、Moving inversions ones&zeros / 8 bit / random / 32 bit、Block move 64 moves、Random number sequence、Modulo 20 random pattern、Bit fade test 2 patterns、Memory stress）；`mc_stress_cycles` 控制 MC 压测循环次数（0 关闭）。
  - **PCIe 诊断**：H2D/D2H/HD 双向/P2P 带宽（MB/s）；模板目标值 `speed=32` GT/s、`width=16`、`bw_h2d=47000`、`bw_d2h=52000`、`bw_h2d_d2h=77000`、`bw_uni_p2p=36000`、`bw_bi_p2p=73000`（**默认配置模板值，非所有环境通用门限**）。
  - **GPU Stress**：GPU+CPU 压测；模板 `runtime=300` 秒、`cpu_stress_enable=1`（0 只做 GPU）、`mxlk_stress_enable=1`。
  - **MetaXLink**：单/双向设备间带宽（模板 `bw_uni_p2p=49000`、`bw_bi_p2p=90000`）。
  - **电源管理**、**PCIe atomic**（H2D/D2H/D2D，结果写 `diagease_pcie_atomic_test.csv`，P 通过 / F 失败）、**vSwitch**（配置检查）、**PCIe ACS**（建议关闭；开启会强制流量经 RC 降低 P2P 性能，关闭需关 IOMMU）、**IOMMU**（建议关闭，开启可能影响多卡性能测试）、**主机 CPU 工作模式**（建议 `performance`，`powersave` 难达高频）。
- 运行：`mx-diagease [--configfile]`（需 sudo）；默认配置约 **25-40 分钟**；默认带宽项无目标值仅确保连通性；无对应诊断项（如无 MetaXLink）默认显示 `PASS`。输出结果表列 `Dev / hbm / MC / pcie / stress / mxlk / power`，**任一项 FAIL 则 Final Result: FAIL**。

## mx-diagease：监控模式、异常文本与 counter 阈值

- 命令：`mx-diagease -m -t <time>`（需 sudo）；`-t` 支持秒或 `hh:mm:ss`；不传 `-t` 则持续到 Ctrl+C 并打印汇总。
- 监控项目与异常文本：

| 监测类别 | 异常 | 异常日志信息 |
|---|---|---|
| 功耗 | 超功耗 / 获取功耗失败 | `Device (xxx) power exceeds limit.` / `Device (xxx) get power failed.` |
| 过温 | 过温 / CTF / 获取温度失败 | `vr/chip/board temperature exceeds limit.`；`chip/board temperature fault.`；`get temperature failed.` |
| PCC | warning/critical/操作 counter 失败/计数异常清除 | `Device (xxx) warning Pcc` / `critical Pcc`；warning 单位时间 pcc counter 占比不超过 3%，critical 超过 3%；`set/get counter failed: Pcc`；`cleared counter unexpectedly: Pcc` |
| Power brake | 同上 | `warning Pwrbrk` / `critical Pwrbrk`；warning 单位时间 pwrbrk counter 占比不超过 3%，critical 超过 3%；`set/get counter failed: Pwrbrk`；`cleared counter unexpectedly: Pwrbrk` |
| DI/DT | 同上 | `warning Didt` / `critical Didt`；warning 单位时间 counter 占比不超过 3%，critical 超过 3%；`set/get counter failed: Didt`；`cleared counter unexpectedly: Didt` |
| Power state(deepsleep) | 状态异常 / 获取时钟失败 | `critical power state error.` / `get clocks failed.` |

- 输出示例：健康退出显示 `Device xxx is healthy`；异常实时打印并汇总为 `WARNING`/`CAUTION`/`CRITICAL` 行（如 `WARNING, power exceeds limit`、`CAUTION, warning Didt`、`CAUTION, get temperature info failed`、`CRITICAL, critical power state error`）。
- `-m -r "<program>"` 可拉起程序（如 `mxvs stress --xcore`）并在监控下记录异常；结束后同样保留汇总与日志。
- 阈值边界：3% 是文档定义的 counter 占比阈值；不能当作所有软件版本或硬件的通用告警门限。

## mx-diagease：--check 与 log -p EID 解析

- 无驱动检查（MXMACA 2.31.0 及之后版本，未加载驱动时可用）：
  1. `mx-diagease -L` 查看设备 BDF ID；
  2. `mx-diagease --check <bdfid>` 检查 smp 状态、PCIe/MetaXLink 速率与宽度、固件版本及名称。
  示例输出（C500 文档示例，非通用值）：

```text
Smp0 Init.All.Finish
PCIe link speed: Gen5
PCIe link width: x16
MetaX link4/5/6 speed: Gen5
MetaX link4/5/6 width: x16
Vbios Version: 1.23.0.0-7066
Vbios Binary Name: C500
```

- 日志解析（MXMACA 3.7.0 及之后版本）：`mx-diagease log -p -f <logfile> --detail` 解析指定日志中的 MXMACA 与 Driver EID 信息及系统错误，按分类打印第一条和最后一条详细信息。输出结构：`Total log number:<N>`、`BDF ID`；每个 `Type` 下给 `log count` 与首/末样例，例如 `Type EID 0x2102,log count:10` 与 `shader exception,pasid:xxx error_type:illegal_inst(xx)`，`Type SYSTEM ERROR,log count:3` 与 `SMP1/SMP0 c2p response 1：invalid`。
- 使用边界：`log` 只解析调用者提供的日志文件；没有对应日志时不能编造 EID；不同版本/驱动可能产生不同 EID 文本，需保留原始日志上下文。

## 容器故障保留与诊断分流边界

- 容器故障保留（`metax-container-lifecycle` `fault_retain`）：
  - 采集 `docker logs --tail 50 <name>`；
  - 生成全局 GPU 诊断：`docker exec <name> mx-smi -L`；若含 `not available` 再执行 `mx-smi --show-unavailable-reason`；
  - **保留容器不删除**，返回 `abort: true` 供上层决定后续动作；
  - 日志/证据落盘到工作区指定目录。
- 分流规则：
  - App/进程 Hang：优先 `mx-report --dump-queue --pid <pid>` + `mx-smi --show-process` + `mx-report` 日志（注意 ARM 不支持 dump-queue）；
  - 运行期 EID/系统错误：`mx-diagease log -p -f <log> --detail`；
  - 硬件/电源/温度/链路：`mx-diagease --check` / 诊断 / 监控；
  - 容器 OOM/异常退出：先 `fault_retain`，不要清理容器。
- **证据边界与反例**：
  - 文档没有 hang 根因自动分类；“Hang”只是症状，必须靠 dump、日志、EID、监控与硬件诊断定位。
  - `mx-report`/`mx-diagease` 不会自动判定同步死锁：`--dump-queue` 导出 `<pid>.json`、日志解析出 EID/SYSTEM ERROR、某 rank 停在通信等待或跨流 event 未闭合都只是分流证据；结论必须能落到具体代码/事件/通信阶段/框架阶段或硬件证据，并保留最小复现，不能凭“hang”或单条日志臆造根因。
  - `--dump-queue` 不支持 ARM；ARM 环境不要照搬该命令。
  - `mx-diagease` 不支持虚拟化/sGPU；一键诊断需独占设备，不能与其他进程并发以免结果受干扰。
  - 文档中的 Vbios 版本、Gen5 x16、25-40 分钟、3% counter 阈值、模板带宽与 runtime 数值是示例/模板默认，不是所有机器的固定门限或保证。
  - 高日志级别/模块开关会修改运行时配置，重启恢复默认；操作前记录原值，避免忘记回退。
  - 受保护配置（`OP_EXEC_CMD`、`REMOTE_WORKDIR` 等）只报告不改；本卡不涉及任何配置修改授权。

## 相关卡

**何时跳转**：进程 hang 后先按最后可见进度分流：怀疑 kernel 没有启动看 [silent-no-launch](silent-no-launch.md)，停在跨流等待看 [Event](../../../runtime/maca/apis/event.md)/[Stream](../../../runtime/maca/apis/stream.md)，多 rank 停在通信边界看 [通信指标](../../../inference/shared/concepts/observability/communication-metrics.md)，停在服务阶段看 [Serving 运行时故障排查](../../../inference/shared/guides/serving-runtime-failure-triage.md)；确认进程在跑并需要采集/剖析入口时看 [profiling-toolchain](../guides/profiling-toolchain.md)。其余相关主题见下方。

- 工具链与采集：[profiling-toolchain](../guides/profiling-toolchain.md)
- 静默不启动（无 kernel/输出未变）：[silent-no-launch](silent-no-launch.md)
- 流水线停顿：[pipeline-stalls](pipeline-stalls.md)
- 指标字典与报告分诊：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)、[profiling-bottleneck-triage](profiling-bottleneck-triage.md)
- 通用报告证据契约：[profiling-report-evidence-contract](../guides/profiling-report-evidence-contract.md)
