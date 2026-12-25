---
type: Guide
title: mx-diagease 命令参考：诊断模块、默认配置、监控异常文本、无驱动检查与日志解析
description: mx-diagease 578 行命令矩阵的完整整理：安装与版本门限（2.27.0/2.31.0/3.7.0）、-i 选择器与全部参数、7 类诊断模块与 10+ 诊断项目（含 PCIe atomic CSV、vSwitch、ACS/IOMMU/CPU 检查）、diagease-config.json 默认值与 11 类内存测试名称、结果矩阵与 PASS/FAIL 语义、监控模式异常日志与 3% counter 阈值、无驱动 --check 输出字段、log -p/-f/--detail 解析输出与术语表。
tags:
- task.lookup
- task.debugging
- task.validation
- topic.hardware
- topic.debugging
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: diagease-overview
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L34-L149
- key: diagease-items
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L157-L269
- key: diagease-run
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L271-L312
- key: diagease-monitor
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L321-L445
- key: diagease-nodriver
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L454-L496
- key: diagease-log
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L505-L532
- key: diagease-terms
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L541-L570
aliases:
- mx-diagease-command-reference
- mx-diagease 命令参考
- mx-diagease 诊断
- diagease-config.json
- mx-diagease 监控异常
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: diagease-install-scope
  kind: doc
  section: 核心结论：定位、安装与适用边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - diagease-overview
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L34-L73
  note: mx-diagease（沐曦一键诊断工具）对单节点 MetaX GPU 做 PCIe、MetaXLink（如有）、内存、电源功耗诊断和 GPU 压测，并提供监控模式。MXMACA 2.27.0 起 SDK 默认安装到 /opt/maca/bin/mx-diagease 并在 /usr/bin 建软链，随 SDK 卸载自动卸载。使用前需已加载驱动（--check 无驱动检查从 2.31.0 起例外）；一键诊断时需独占设备（源文用 mx-smi –show-all-process 检查用户进程）；不支持虚拟化后的 GPU 与 sGPU 切分；输出示例以 C500 为例；适用产品：MXC500 系列 C500/C500X/C550/C550-PL/C588/N260/X206 与 MXC600 系列 C600/N300/X301/X302。
- id: diagease-params
  kind: doc
  section: 参数、模块选择与日志文件
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - diagease-overview
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L75-L149
  note: 无参数立即诊断所有板卡；-i/--index 支持 0,1,5 / 0-2 / 0-4,6 / all（-L/--list 获取 ID）；--set-loglevel 0 关闭/1 error/2 warn/3 info 默认/4 debug；-m/--monitor 监控模式（Ctrl+C 退出后汇总）；-q/--quiet 诊断模式不打印过程；-t/--time 监控时长支持秒或 hh:mm:ss（省略则持续到 Ctrl+C）；--module pcie|mxlk|stress|hbm|mc|pcie_atomic|vswitch；-r/--run <program> 监控时拉起程序（源示例 sudo mx-diagease -m -r "/opt/maca/bin/mxvs stress --xcore"，拉起压测属占用负载写操作）；-g/--generate-template 生成默认配置；-c/--configfile 指定 JSON 配置；--check [bdfid] 检查 PCIe/MetaXLink 速率、带宽及 smp 状态；log 子命令 -p/--parse、-f/--file、--detail。运行日志默认在运行目录 mxdiag-log/mxdiag_<date>.log，同日期追加不覆盖。
- id: diagease-items-config
  kind: doc
  section: 诊断项目与默认配置文件
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - diagease-items
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L157-L269
  note: 诊断项目：内存（坏页、位错误、高负载稳定性）、PCIe（H2D/D2H/双向/P2P，MB/s）、GPU Stress（GPU+CPU 压测；cpu_stress_enable=0 时只做 GPU 压测；结果对应 stress）、MetaXLink（单/双向带宽 MB/s）、电源管理（功耗/温度/DPM）、PCIe atomic（H2D/D2H/D2D，结果写 diagease_pcie_atomic_test.csv，P=通过 F=失败）、vSwitch 配置、PCIe ACS（建议关闭，ACS 强制 PCIe 流量经 RC 降低 P2P；关 ACS 需关 IOMMU）、IOMMU（建议关闭，影响部分多卡性能测试）、主机 CPU 模式（建议 performance，powersave 难达高频；≥1 个 CPU 非 performance 时随机挑一个打屏并给设置方法）。默认配置由 --generate-template 生成 diagease-config.json：pcie.speed=32（GT/s）、width=16、bw_h2d=47000、bw_d2h=52000、bw_h2d_d2h=77000、bw_uni_p2p=36000、bw_bi_p2p=73000（MB/s）；metaxlink bw_uni_p2p=49000、bw_bi_p2p=90000；memorytest.test_indexes=[0..10]（11 类：Address walking 1 bit / own address / Moving inversions ones&zeros / 8 bit / random / Block move 64 moves / 32 bit / Random number sequence / Modulo 20 random / Bit fade 2 patterns / Memory stress），mc_stress_cycles=20（0 关闭 MC 压测）；stress.runtime=300s、cpu_stress_enable=1、mxlk_stress_enable=1。
- id: diagease-run-verdict
  kind: doc
  section: 诊断执行、结果矩阵与 PASS/FAIL
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - diagease-run
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L271-L312
  note: 执行 mx-diagease [--configfile] 需 sudo；默认配置诊断约 25-40 分钟；使用默认程序配置（不传 --configfile）时带宽相关诊断项无目标值，仅确保连通性；服务器无某诊断项对应配置（如无 MetaXLink）时该项结果默认显示 PASS。结果矩阵列为 Dev | hbm | MC | pcie | stress | mxlk | power，任一检查显示 FAIL 则 Final Result 为 FAIL（源示例：Dev0 hbm/MC/pcie/power PASS、stress FAIL、mxlk SKIP → Final Result FAIL）；日志在运行目录 mxdiag-log/。
- id: diagease-monitor
  kind: doc
  section: 监控模式异常文本与 3% 阈值
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - diagease-monitor
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L321-L445
  note: '命令 mx-diagease -m -t <time> 需 sudo；-t 支持秒或 hh:mm:ss，省略则持续到 Ctrl+C 后输出汇总。监控异常日志：功耗超限 Device (xxx) power exceeds limit / get power failed；过温 vr|chip|board temperature exceeds limit / chip|board temperature fault(CTF) / get temperature failed；PCC warning/critical Pcc，单位时间 pcc counter 占比 <=3% 为 warning、>3% 为 critical，set/get counter failed: Pcc、cleared counter unexpectedly: Pcc；Power brake warning/critical Pwrbrk，单位时间 pwrbrk counter 占比 <=3% warning / >3% critical，counter 失败/异常清除；DI/DT warning/critical Didt，warning 单位时间 counter 占比不超过 3%、critical 超过 3%，counter 失败/异常清除；Power state（deepsleep）critical power state error 与 get clocks failed。健康设备汇总显示 Device x is healthy；异常汇总显示 WARNING/CAUTION/CRITICAL 行（如 WARNING power exceeds limit、CAUTION warning Didt、CRITICAL critical power state error）。'
- id: diagease-nodriver-log
  kind: doc
  section: 无驱动检查（--check）与日志解析（log）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - diagease-nodriver
  - diagease-log
  - diagease-terms
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L454-L532
  note: 无驱动检查（MXMACA ≥2.31.0，未加载驱动时）：先 mx-diagease -L 查看 BDF ID，再 mx-diagease --check <bdfid>；输出示例含 Smp0 Init.All.Finish、PCIe link speed Gen5、PCIe link width x16、MetaX link4/5/6 speed Gen5 width x16、Vbios Version 1.23.0.0-7066、Vbios Binary Name C500。日志解析（MXMACA ≥3.7.0）：mx-diagease log -p -f <file> --detail 输出 Total log number、BDF ID、按类型统计（如 Type EID 0x2102 log count:10，内容 shader exception pasid error_type illegal_inst；Type SYSTEM ERROR log count:3，内容 SMP1/SMP0 c2p response invalid）并打印每类第一条/最后一条详情。术语：ACS Access Control Service、AP Accelerated Processor、CTF Critical Temperature Fault、D2H/H2D、DI/DT 电流变化率、MXMACA 软件栈、P2P、PCC Peak Current Control、PCIe、IOMMU。
- id: diagease-boundary
  kind: doc
  section: 失败/反例与证据边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - diagease-overview
  - diagease-items
  - diagease-monitor
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L40-L48
  note: 风险/反例：默认配置示例为 C500，不能当所有型号通用目标；源手册未标工具版本（只有 SDK 门限 2.27.0/2.31.0/3.7.0）；进程查询用 mx-smi –show-all-process，而 mx-smi 工具手册用 --show-process，命名不一致待核实；诊断会独占设备并写日志，不可与业务并行；虚拟化/sGPU 不支持检测；未传 --configfile 时带宽项无目标值仅连通性；某硬件不存在时该项默认 PASS（不等于该硬件通过测试）；监控 -r 会拉起压测程序（写/占用负载）。来源为本地只读工作区 command-matrix.md；未在目标机执行。
---

# mx-diagease 命令参考：诊断模块、默认配置、监控异常文本、无驱动检查与日志解析

## 核心结论：定位、安装与适用边界

- `mx-diagease`（沐曦一键诊断工具）对单节点 MetaX GPU 做 PCIe、MetaXLink（如有）、内存、电源功耗诊断与 GPU 压测，另提供持续监控模式、无驱动检查和日志解析。
- 安装与版本门限（源手册）：
  - 从 **MXMACA 2.27.0** 起，SDK 安装默认把工具放到 `/opt/maca/bin/mx-diagease`，并在 `/usr/bin` 创建软链接；SDK 卸载时自动卸载。
  - 无驱动 `--check` 需要 **MXMACA ≥ 2.31.0**。
  - `log` 日志解析需要 **MXMACA ≥ 3.7.0**。
- 使用边界：
  - 使用前确认已加载 MetaX 驱动（`--check` 例外）；
  - 一键诊断时需**独占设备**（源文用 `mx-smi –show-all-process` 检查用户进程，进程命令命名待核实）；
  - **不支持**虚拟化后的 GPU 与 sGPU 切分后的检测；
  - 源文输出示例均为 C500；适用产品：MXC500 系列（C500、C500X、C550、C550-PL、C588、N260、X206）与 MXC600 系列（C600、N300、X301、X302）。
- 来源为本地只读工作区 `command-matrix.md`。
- `mx-diagease` 的一键诊断/监控需要 sudo 并占用 GPU、写入运行目录日志；`--check` 与 `log` 虽不依赖驱动或只做日志解析，也应按维护窗口与授权使用。以下命令为源手册语法与字段事实，不构成在业务机直接执行的建议。
- 若需要配套的 `mx-report` 日志导出/环境采集，跳转到 [mx-report 命令参考](mx-report-command-reference.md)；宿主机 governor/ACS/电源与压测温度包络见 [宿主机性能预设与功耗包络](server-perf-env-and-power-envelope.md)；多卡带宽验收见 [多卡互联与验收阈值](interconnect-p2p-mccl.md)。

## 参数、模块选择与日志文件

| 参数 | 说明 |
|---|---|
| 无参数 | 立即对所有板卡执行诊断 |
| `-i <ids>` / `--index` | 支持 `0,1,5`、`0-2`、`0-4,6`、`all`；ID 从 0 起，可用 `-L/--list` 查看 |
| `-L, --list` | 列出所有设备 |
| `--set-loglevel <0-4>` | 工具日志级别：0 关闭、1 error、2 warn、3 info（默认）、4 debug |
| `-m, --monitor` | 监控模式，持续监控并实时打印异常，Ctrl+C 退出后汇总 |
| `-q, --quiet` | 诊断模式不打印过程输出 |
| `-t <time>` / `--time` | 监控时长，支持 `[seconds]` 或 `[hh:mm:ss]`；省略则持续到 Ctrl+C |
| `--module <...>` | 诊断模式选择模块：`pcie`、`mxlk`、`stress`、`hbm`、`mc`、`pcie_atomic`、`vswitch` |
| `-r <program>` / `--run` | 监控模式下拉起程序并监控（源示例 `sudo mx-diagease -m -r "/opt/maca/bin/mxvs stress --xcore"`；压测属占用负载操作） |
| `-g, --generate-template` | 生成默认 `diagease-config.json` |
| `-c, --configfile` | 指定 JSON 指标配置文件 |
| `--check [bdfid]` | 检查 PCIe/MetaXLink 速率、带宽及 smp 状态；≥2.31.0 无驱动可用 |
| `log -p -f <file> --detail` | 解析日志（MXMACA ≥3.7.0） |

- 运行日志默认写入运行目录 `mxdiag-log/mxdiag_<date>.log`，同一天日志追加不覆盖。

## 诊断项目与默认配置文件

### 诊断项目（10+ 项）

| 项目 | 内容/说明 |
|---|---|
| 内存诊断 | 发现坏页、位错误等硬件问题，并在高负载下验证稳定性/可靠性；对应结果列 `hbm`/`MC` |
| PCIe 诊断 | H2D 单向、D2H 单向、双向、设备间 P2P 带宽（MB/s） |
| GPU Stress | GPU+CPU 压测；`cpu_stress_enable=0` 时只做 GPU 压测；配置/结果对应 `stress` |
| MetaXLink 诊断 | 设备间单/双向带宽（MB/s） |
| 电源管理诊断 | 功耗、温度及动态电源管理指标 |
| PCIe atomic 诊断 | H2D、D2H、D2D 原子测试；结果写入 `diagease_pcie_atomic_test.csv`，`P` 通过、`F` 失败 |
| vSwitch 诊断 | 检查 vSwitch 配置是否正确 |
| PCIe ACS 检查 | 建议关闭；ACS 强制 PCIe 流量经过 RC 降低 P2P 性能；关闭 ACS 需要关闭 IOMMU；开启时诊断打屏并给参考关闭方法 |
| IOMMU 检查 | 建议关闭；开启可能影响部分多卡性能测试；开启时打屏并给参考方法 |
| 主机 CPU 工作模式检查 | 建议 `performance`；`powersave` 很难达到较高频率，可能负面影响性能测试；发现一个及以上 CPU 非 performance 会随机挑一个打屏并给参考设置方法 |

### 默认配置（`diagease-config.json`）

```json
{
  "pcie": {
    "speed": 32, "width": 16,
    "bw_h2d": 47000, "bw_d2h": 52000, "bw_h2d_d2h": 77000,
    "bw_uni_p2p": 36000, "bw_bi_p2p": 73000
  },
  "metaxlink": {"bw_uni_p2p": 49000, "bw_bi_p2p": 90000},
  "memorytest": {"test_indexes": [0,1,2,3,4,5,6,7,8,9,10], "mc_stress_cycles": 20},
  "stress": {"runtime": 300, "cpu_stress_enable": 1, "mxlk_stress_enable": 1}
}
```

- 单位：PCIe `speed` 为 GT/s，PCIe/MetaXLink 带宽为 MB/s。
- 内存诊断 11 类（`test_indexes` 默认全测）：
  - `0` Address test, walking 1 bit；`1` Address test, own address；`2` Moving inversions, ones&zeros；`3` Moving inversions, 8 bit pattern；`4` Moving inversions, random pattern；`5` Block move, 64 moves；`6` Moving inversions, 32 bit pattern；`7` Random number sequence；`8` Modulo 20, random pattern；`9` Bit fade test, 2 patterns；`10` Memory stress。
- `mc_stress_cycles` 为 0 时关闭 MC 压测；`stress.runtime` 默认 300 秒；可用 `--configfile` 传入自定义配置。

## 诊断执行、结果矩阵与 PASS/FAIL

- 命令：`mx-diagease [--configfile]`，执行需要 `sudo`；默认配置诊断约需 **25–40 分钟**。
- 未传 `--configfile` 时使用程序默认配置：其中带宽相关诊断项**无目标值**，仅确保连通性（不要把默认运行当成带宽门限验收）。
- 服务器没有某诊断项对应配置（如无 MetaXLink）时，该项结果默认显示 `PASS`（不等于该项硬件经过测试）。
- 结果矩阵列：`Dev | hbm | MC | pcie | stress | mxlk | power`；**任一检查显示 FAIL，最终结果为 FAIL**。源示例：

```
| Dev | hbm  | MC   | pcie | stress | mxlk | power |
| 0   | PASS | PASS | PASS | FAIL   | SKIP | PASS  |
Final Result: FAIL
```

- 日志位于运行目录 `mxdiag-log/`。

## 监控模式异常文本与 3% 阈值

- 命令：`mx-diagease -m -t <time>`（需 sudo）；`-t` 支持秒数或 `hh:mm:ss`，不传则持续到 Ctrl+C 后打印汇总。
- 监控项与异常日志文本（源表）：

| 监测类别 | 异常 | 源日志文本/阈值 |
|---|---|---|
| 功耗 | 超功耗 / 获取失败 | `Device (xxx) power exceeds limit.` / `get power failed.` |
| 过温 | 过温 / CTF / 获取失败 | `vr|chip|board temperature exceeds limit.`、`chip|board temperature fault.`、`get temperature failed.` |
| PCC | 出现 PCC / counter 失败 / 异常清除 | `warning Pcc` / `critical Pcc`；**单位时间 pcc counter 占比 ≤3% 为 warning，>3% 为 critical**；`set/get counter failed: Pcc`、`cleared counter unexpectedly: Pcc` |
| Power brake | 出现 Pwrbrk / counter 失败 / 异常清除 | `warning Pwrbrk` / `critical Pwrbrk`；**单位时间 pwrbrk counter 占比 ≤3% warning，>3% critical**；`set/get counter failed: Pwrbrk`、`cleared counter unexpectedly: Pwrbrk` |
| DI/DT | 出现 Didt / counter 失败 / 异常清除 | `warning Didt` / `critical Didt`；**单位时间 counter 占比 ≤3% warning，>3% critical**；`set/get counter failed: Didt`、`cleared counter unexpectedly: Didt` |
| Power state（deepsleep） | 状态异常 / 获取时钟失败 | `critical power state error.` / `get clocks failed.` |

- 退出汇总示例：健康设备显示 `Device x is healthy`；异常设备打印如 `WARNING, power exceeds limit`、`CAUTION, warning Didt`、`CAUTION, get temperature info failed`、`CRITICAL, critical power state error`。

## 无驱动检查（--check）与日志解析（log）

### 无驱动检查（MXMACA ≥ 2.31.0）

未加载驱动时仍可查看 smp 状态、PCIe/MetaXLink 信息、固件版本及名称：

```bash
mx-diagease -L                 # 查看设备 BDF ID
mx-diagease --check <bdfid>    # 检查指定设备
```

输出字段示例：

```
Smp0 Init.All.Finish
PCIe link speed: Gen5
PCIe link width: x16
MetaX link4 speed: Gen5
MetaX link4 width: x16
MetaX link5 speed: Gen5
MetaX link5 width: x16
MetaX link6 speed: Gen5
MetaX link6 width: x16
Vbios Version: 1.23.0.0-7066
Vbios Binary Name: C500
```

### 日志解析（MXMACA ≥ 3.7.0）

```bash
mx-diagease log -p -f <log_file> --detail
```

- `-p/--parse` 解析 MXMACA 与 Driver 的 EID 信息、系统错误等；`-f/--file` 指定完整路径；`--detail` 打印每类第一条和最后一条日志详情。
- 输出示例字段：`Total log number`、`BDF ID`、`Type EID 0x2102,log count:10`（内容如 `shader exception,pasid:xxx error_type:illegal_inst`）、`Type SYSTEM ERROR,log count:3`（内容如 `SMP1 c2p response 1：invalid`）。

### 术语（源附录）

`ACS` Access Control Service（访问控制服务）、`AP` Accelerated Processor、`CTF` Critical Temperature Fault、`D2H`/`H2D`、`DI/DT` 电流变化率、`MXMACA` MetaX Advanced Compute Architecture（软件栈）、`P2P` Peer-to-Peer、`PCC` Peak Current Control、`PCIe`、`IOMMU`。

## 失败/反例与证据边界

- **默认配置是 C500 示例**：不能当所有型号通用目标；自定义配置需按设备调整并明确单位（PCIe speed GT/s，带宽 MB/s）。
- **版本门限**：`--check` 需 SDK ≥2.31.0、`log` 需 ≥3.7.0；源手册未标 mx-diagease 自身版本。
- **进程检查命名不一致**：源文用 `mx-smi –show-all-process`（还使用非 ASCII 破折号），而 mx-smi 手册/runbook 用 `--show-process`；待核实，以本机 `-h` 为准。
- **无目标值 ≠ 达标**：不传 `--configfile` 时带宽项只确保连通性；无对应硬件项默认 PASS 也不代表测试通过。
- **不支持场景**：虚拟化 GPU 与 sGPU 不支持检测；诊断会占用设备并写日志，不能与业务并发。
- **写/负载操作**：`-r` 拉起压测、`--set-loglevel` 调整工具日志属运行配置；本卡只记录参数语义与风险。
- **证据边界**：来源为本地只读工作区 command-matrix.md；未在 C500/C550 上执行诊断或监控。

## 相关卡与参考

- 要查原始设备字段、进程或拓扑状态，跳到 [mx-smi 命令参考](mx-smi-command-reference.md)；要导出日志/环境信息，跳到 [mx-report 命令参考](mx-report-command-reference.md)。
- 要把诊断前后与带宽/压力验收结合，跳到 [多卡互联与验收阈值](interconnect-p2p-mccl.md)、[mxvs 验收测试套件命令面](mxvs-acceptance-test-suite.md) 与 [宿主机性能预设与功耗包络](server-perf-env-and-power-envelope.md)。
- 需要平台硬件背景时跳到 [C500 硬件画像](c500.md) 与 [C550 产品画像](c550.md)。
- 来源清单：`sources/evidence/agent4kernel-ops/manifest.tsv`。
