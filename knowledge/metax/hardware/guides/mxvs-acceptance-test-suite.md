---
type: Guide
title: mxvs 验收测试套件命令面：PCIe/eye/显存/MetaXLink/P2P/ops/stress/om 的参数、默认值与约束
description: mxvs 1122 行命令矩阵的统一整理：工具部署（AppImage/FUSE、2.31.0 /opt/maca/bin/mxvs、/var/log/mxvs、MXVS_REPORT_DIR）、dashboard 8 个 panel、pcie bandwidth/benchmark/eye、memory bandwidth/benchmark、metaxlink bandwidth/benchmark/eye、p2p（--filter-topo-type/--sdma/--force/--unidirection/--parallel）、ops（precision/models/mode/blas/iteration 与 sGPU 软切分示例）、stress xcore/metaxlink/eth（datatype/metaxlink-mode/panels/00:30）、ETH eye 与 C500X-only 光模块 om（单机/跨机 switch box）。
tags:
- task.lookup
- task.validation
- task.debugging
- topic.hardware
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: mxvs-overview
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L35-L116
- key: mxvs-dashboard
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L133-L180
- key: mxvs-pcie
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L182-L372
- key: mxvs-memory
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L381-L444
- key: mxvs-mxlk
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L460-L586
- key: mxvs-p2p
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L598-L672
- key: mxvs-ops
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L684-L766
- key: mxvs-stress
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L778-L910
- key: mxvs-eth-om
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L927-L1086
- key: mxvs-glossary
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L1095-L1114
aliases:
- mxvs-acceptance-test-suite
- mxvs 命令矩阵
- mxvs pcie benchmark
- mxvs stress xcore
- mxvs om 光模块
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: mxvs-deploy-scope
  kind: doc
  section: 核心结论：定位、部署与公共约束
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxvs-overview
  - mxvs-glossary
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L35-L116
  note: mxvs 是 MetaX Validation Suite，覆盖 PCIe 带宽/眼图、显存带宽、算力、压力测试等；使用前确认已加载驱动（例：/lib/modules/<kernel>/extra/metax.ko 存在），命令需要 root；源文档输出以 C500 为例，适用产品列 MXC500 系列（C500/C500X/C550/C550-PL/C588/N260/X206）与 MXC600 系列（C600/N300/X301/X302）。工具基于 AppImage 封装，需 FUSE（dpkg -l | grep fuse；缺则 apt-get install fuse libnss3）；MXMACA 2.31.0 起 SDK 安装默认放在 /opt/maca/bin/mxvs；日志默认 /var/log/mxvs，可用 export MXVS_REPORT_DIR=<dir> 修改。术语：MetaXLink 为沐曦 GPU D2D 接口总线，SDMA 为 System Direct Memory Access。
- id: mxvs-dashboard-devices
  kind: doc
  section: 设备、dashboard 与日志
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxvs-dashboard
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L107-L180
  note: /opt/maca/bin/mxvs devices 列出所有 CPU/GPU 信息；mxvs dashboard 动态刷新 GPU 状态，-d/--devices 选设备，-p/--panels 面板编号 0 BOARD POWER、1 TEMPERATURE、2 USAGE、3 HBM BANDWIDTH、4 PCIE BANDWIDTH、5 METAXLINK BANDWIDTH、6 PMBUS POWER、7 ETH BANDWIDTH，默认显示 0、1、2。源示例：mxvs dashboard -d 0,1 -p 2,3,4。
- id: mxvs-pcie-memory
  kind: doc
  section: PCIe 与 Memory 测试
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxvs-pcie
  - mxvs-memory
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L182-L372
  note: PCIe 只读速率：mxvs pcie bandwidth --devices <ID>（-d，默认全部；-c 持续监控）。单向：mxvs pcie benchmark unidirection --src-devices <ID> --dst-devices <ID>（均必填，支持单个/多个/all；-s/--data-sizes 默认 7GB，KB/MB/GB；--cpu-affinity；--bref；--json <file>；--pre-malloc；-i/--iteration 默认 100 且随 pre-malloc；--parallel 需配合 --pre-malloc；--monitor-log；--no-check 默认校验开启；--detail）。双向：mxvs pcie benchmark bidirection --devices <devices>（必填，源文写选择两个以上设备，支持 all；其余通用选项同单向，即 data-sizes/cpu-affinity/bref/json/monitor-log/no-check/detail，不含 pre-malloc、-i/--iteration 与 --parallel）。PCIe 眼图：mxvs eye --devices <ID> --phys <PHY_ID> --lanes <LANE_ID>（phys/lanes 范围 0-3，默认全部；眼图前确认无进程占用（源文用 mx-smi --show-all-process），测试中勿 Ctrl+C，结束后建议重启服务器）。Memory 只读：mxvs memory bandwidth --devices <ID>（-c 持续）；Memory 带宽：mxvs memory benchmark --devices <ID>（--kernel-copy 读写方式，默认只读；--data-sizes 默认 10GB，单位 MB/GB；--monitor-log/--bref/--json/--detail）。源 Note 提到跨 NUMA 差异可先 --cpu-affinity，并可 echo 3 > /proc/sys/vm/drop_caches 清缓存（写系统文件，仅记录手册建议）。
- id: mxvs-mxlk-p2p
  kind: doc
  section: MetaXLink 与 P2P 测试
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxvs-mxlk
  - mxvs-p2p
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L460-L672
  note: MetaXLink 只读：mxvs metaxlink bandwidth --devices <ID>（-c 持续）。MetaXLink 带宽：mxvs metaxlink benchmark --devices <IDS>（默认全部；--mode ingress=源设备从目的设备拷贝 / egress=源设备向目的设备拷贝，默认 egress；--data-sizes 默认 7GB；--bref/--json/--monitor-log/--detail）。MetaXLink 眼图：mxvs eye --metaxlink --metaxlink-ports <PORTS> --devices <ID> --lanes <LANE> --phys <PHY>；--metaxlink-ports 默认所有正常连接端口 1-7，不能指定未连接端口，需先用 mx-smi mxlk --show 确认；lanes/phys 0-3；同样要求无进程占用、勿中断、建议重启。P2P：mxvs p2p --src-devices <IDS> --dst-devices <IDS>（均必填，支持单个/多个/all；--data-sizes 默认 7GB；--mode ingress|egress 默认 egress；--unidirection 单向发送；--parallel 并行需与 --unidirection 同用，源示例含 0→1,2,3、1,2,3→0、0,2,1,3→2,0,3,1；--json；-f/--force 忽略 TOPO；--filter-topo-type pcie|metaxlink|eth|all 默认 all；--monitor-log；-c 持续；--pre-malloc 与 -i/--iteration 默认 100；--no-check 默认校验开启；--sdma 用 SDMA engine，默认 XCORE）。默认 7GB 双向测试；多源/多目的默认遍历所有指定设备组合。
- id: mxvs-ops-sgpu
  kind: doc
  section: ops 算力测试与 sGPU 软切分
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxvs-ops
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L684-L766
  note: mxvs ops --devices <ID> --models <MODEL_NAME>：-m/--models 支持 int8、bf16、fp16_matrix、fp16_vector、fp32_matrix、fp32_vector、tf32（不同系列支持不同；无后缀默认 matrix；不指定则测试所有支持精度）；-d 默认全部/all；sGPU 场景必须传 --detail 与具体子设备编号（如 -d 0-s0）；--mode 0 全 0 矩阵（默认）/1 随机 sin/cos/2 随机；--blas 用 gemm 执行；-i/--iteration 默认 10000，指定 --blas 时默认 100；--json/--bref/--monitor-log/--detail。sGPU 软切分（仅部分型号，C588 不支持）：示例 mx-smi sgpu --enable -i 0-1；mx-smi sgpu -i 0 --create -n 5（设备 0 创建 5 个默认子设备，显存 4GB、算力父设备 5%）；mx-smi sgpu -i 1 --create --vram 30% --compute 50；mxvs ops -d 0-s2,1-s0 --detail。约束：开启切分后父设备不可用（即使未创建子设备也无算力测试结果）；子设备分配显存必须 >1GB；结果因调度策略不同而不同。
- id: mxvs-stress-eth-om
  kind: doc
  section: stress 压力测试、ETH 眼图与光模块 om
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxvs-stress
  - mxvs-eth-om
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L778-L1086
  note: XCORE 压测：mxvs stress --xcore --xcore-devices <IDS>；--xcore-datatype half|float|double|int8（MXC600 系列默认 int8，其他 GPU 默认 half）；--gpu-memory 0-100（百分比，100 时因系统预留 dashboard 不会显示 100%）；--duration HH:MM 默认 00:30，长测建议 nohup 后台；--pulse；--panels 默认 0 BOARD POWER 与 2 USAGE；--monitor-log。MetaXLink 压测：--metaxlink --metaxlink-mode 默认 1（0 XCORE 打流；1 x16 链路 XCORE+x8 链路 SDMA；2 SDMA）；--duration 默认 00:30；--pulse；--panels 默认 0、2、3 METAXLINK BANDWIDTH；--monitor-log。ETH 压测：--eth --panels 默认 0、2、4 ETH BANDWIDTH；--duration 默认 00:30；--pulse；--monitor-log。ETH 眼图：mxvs eye --eth --devices <ID> --lanes <LANE>（lanes 0-3；无进程占用、勿中断、建议重启）。光模块 om 仅适用 C500X：单机 mxvs om client --src-devices --dst-devices（设备间需 MetaXLink 连接；--data-sizes KB/MB 默认 128MB、最大 1024MB；-l/--loop SDMA copy 次数默认 1 取 N 次平均；-c/--continually 仅支持单一 data-size；--check 校验一致性）；跨机需先启 om server（-P/--mxvs-port 默认 9601，-p/--mem-port 默认 9600），client 必填 --dst-addr、可选 --src-addr（默认本机）、--data-sizes/--loop/--continually/--check、-w/--switch 0 双机默认/1 switch box 形态
    1/2 switch box 形态 2（形态 2 还需 --bar，BAR 值见交换机配置后生成的 /etc/metax.conf；源表格写 --bars，正文写 --bar，命名不一致待核实）。
- id: mxvs-boundary
  kind: doc
  section: 失败/反例与证据边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mxvs-overview
  - mxvs-pcie
  - mxvs-ops
  - mxvs-stress
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L876-L910
  note: 源文档问题与反例：手册未标版本；ETH stress 示例命令误写 --metaxlink（应使用 --eth）；OCR/排版有若干瑕疵（如表格/代码块未闭合、part 行）；om 仅 C500X；C588 不支持软切分；--parallel 必须配合 --pre-malloc；--iteration 默认值随 --blas 变化（10000 vs 100）；data-sizes 7GB/10GB/128MB 等是大数据量默认，不是性能阈值；眼图测试需无进程占用、勿中断并建议重启；文档未在设备上复核。所有门限/阈值验收口径见多卡互联与验收阈值卡；本卡只整理命令面与默认值。来源为本地只读工作区 command-matrix.md；未执行任何 mxvs 命令。
---

# mxvs 验收测试套件命令面：PCIe/eye/显存/MetaXLink/P2P/ops/stress/om 的参数、默认值与约束

## 核心结论：定位、部署与公共约束

- `mxvs` 是 MetaX Validation Suite，覆盖 PCIe 带宽与眼图、显存带宽、算力、压力测试等验收场景；本文是 1122 行命令矩阵的整理摘要，不是全量抄录。
- 使用前确认：
  - 已加载驱动（源示例检查 `/lib/modules/<kernel>/extra/metax.ko` 是否存在，内核版本 `5.4.0-xxx-generic` 只是示例）；
  - 需要 **root** 权限；
  - 工具基于 AppImage 封装，需 FUSE：`dpkg -l | grep fuse`，缺则源文档给出 `sudo apt-get install fuse libnss3`（安装属写操作，仅记来源说明）。
- 部署与日志：MXMACA `2.31.0` 起 SDK 安装默认把 mxvs 放到 `/opt/maca/bin/`；日志默认 `/var/log/mxvs`，可用 `export MXVS_REPORT_DIR=<dir>` 覆盖。
- 适用产品（源文档）：MXC500 系列（C500、C500X、C550、C550-PL、C588、N260、X206）与 MXC600 系列（C600、N300、X301、X302）；文档输出示例为 C500。卡片平台按 c500/c550 登记。
- 术语：`MetaXLink` 是沐曦 GPU D2D 接口总线，`SDMA` 是 System Direct Memory Access。验收阈值见 [多卡互联与验收阈值](interconnect-p2p-mccl.md)。

## 设备、dashboard 与日志

```bash
/opt/maca/bin/mxvs devices                 # 列出所有 CPU 和 GPU 信息
/opt/maca/bin/mxvs dashboard               # 动态刷新 GPU 状态
/opt/maca/bin/mxvs dashboard -d 0,1 -p 2,3,4
```

`dashboard` 面板编号：`0` BOARD POWER、`1` TEMPERATURE、`2` USAGE、`3` HBM BANDWIDTH、`4` PCIE BANDWIDTH、`5` METAXLINK BANDWIDTH、`6` PMBUS POWER、`7` ETH BANDWIDTH；默认显示 `0`、`1`、`2`。`-d/--devices` 选择 GPU ID（默认全部）。

## PCIe 与 Memory 测试

### PCIe

```bash
# 实时速率（只读观测）
/opt/maca/bin/mxvs pcie bandwidth --devices 0
# 单向带宽
/opt/maca/bin/mxvs pcie benchmark unidirection --src-devices 0 --dst-devices 1
# 双向带宽（源文：选择两个以上设备，或 all）
/opt/maca/bin/mxvs pcie benchmark bidirection --devices 0,1
# 眼图
/opt/maca/bin/mxvs eye --devices 0 --phys 0 --lanes 0
```

- `pcie bandwidth`：`-d/--devices`、`-c/--continuous`。
- `pcie benchmark unidirection`：`--src-devices`、`--dst-devices` 必填（单个、多个或 `all`）；`-s/--data-sizes` 默认 `7GB`（支持 `1KB,1MB,1GB` 形式）；`--cpu-affinity`、`--bref`、`--json <file>`、`--pre-malloc`、`-i/--iteration`（随 `--pre-malloc`，默认 100）、`--parallel`（**需指定 `--pre-malloc`**）、`--monitor-log`、`--no-check`（默认校验开启）、`--detail`。
- `pcie benchmark bidirection`：`-d/--devices` 必填（源文“选择两个以上设备”，即至少 2 张或 `all`）；其余通用选项同单向（data-sizes 默认 7GB、cpu-affinity、bref、json、monitor-log、no-check、detail；不含 `--pre-malloc`、`-i/--iteration` 与 `--parallel`）。
- `eye`：`--devices`、`--phys`（0–3，默认全部）、`--lanes`（0–3，默认全部）、`--bref`。源 Note：眼图前确认无进程占用（源文用 `mx-smi --show-all-process`），测试中勿按 Ctrl+C 中断，结束后建议重启服务器。
- 源 Note 提到跨 NUMA 节点带宽异常可先试 `--cpu-affinity`，或用 `echo 3 > /proc/sys/vm/drop_caches` 清缓存（写系统文件，仅记录手册建议，不作执行指令）。

### Memory

```bash
/opt/maca/bin/mxvs memory bandwidth --devices 0     # 实时带宽（-c 持续）
/opt/maca/bin/mxvs memory benchmark --devices 0     # 默认只读方式；--kernel-copy 改为读写
```

- `memory benchmark`：`-d/--devices`、`--kernel-copy`（默认只读）、`--data-sizes` 默认 `10GB`（MB/GB）、`--monitor-log`、`--bref`、`--json`、`--detail`。

## MetaXLink 与 P2P 测试

### MetaXLink

```bash
/opt/maca/bin/mxvs metaxlink bandwidth --devices 0
/opt/maca/bin/mxvs metaxlink benchmark --devices 0 --mode egress
/opt/maca/bin/mxvs eye --metaxlink --metaxlink-ports 4,5 --devices 0 --lanes 0 --phys 0
```

- `metaxlink benchmark`：`--devices` 默认全部/`all`；`--mode ingress|egress`（默认 `egress`；`ingress` 为源设备从目的设备拷贝，`egress` 为源设备向目的设备拷贝）；`--data-sizes` 默认 7GB；`--bref`、`--json`、`--monitor-log`、`--detail`。
- `eye --metaxlink`：`--metaxlink-ports` 默认所有**正常连接**端口 `1-7`；不能指定非连接状态端口，需先用 `mx-smi mxlk --show` 确认；`-d`、`-l/--lanes` 0–3、`-p/--phys` 0–3、`--bref`。同样要求无进程占用、勿中断、建议重启服务器。

### P2P

```bash
/opt/maca/bin/mxvs p2p --src-devices 0 --dst-devices 1,2,3 --unidirection --parallel
```

- 必填 `--src-devices`、`--dst-devices`（单个、多个或 `all`）。
- 常用参数：`-s/--data-sizes` 默认 7GB；`--mode ingress|egress` 默认 egress；`--unidirection`；`--parallel`（需与 `--unidirection` 同用）；`--json`；`-f/--force`（不考虑 TOPO 强制执行）；`--filter-topo-type pcie|metaxlink|eth|all` 默认 `all`；`--monitor-log`；`-c/--continuous`；`--pre-malloc` 与 `-i/--iteration` 默认 100；`--no-check`（默认校验开启）；`--sdma`（使用 SDMA engine，默认 XCORE）。
- 源示例：GPU0→GPU1,2,3 并行；GPU1,2,3→GPU0 并行；`--src-devices 0,2,1,3 --dst-devices 2,0,3,1` 同时双向拷贝。
- 源 Note：默认以 7GB 数据流做双向测试；指定多个源/目的设备时默认遍历所有设备组合。

## ops 算力测试与 sGPU 软切分

```bash
/opt/maca/bin/mxvs ops --devices 0 --models bf16 --mode 0 --json result.json
/opt/maca/bin/mxvs ops -d 0-s2,1-s0 --detail      # sGPU 子设备需 --detail
```

- `-m/--models`：`int8`、`bf16`、`fp16_matrix`、`fp16_vector`、`fp32_matrix`、`fp32_vector`、`tf32` 等；不同系列支持精度不同；无后缀默认 `matrix`；不指定则测试所有支持精度。
- `-d/--devices`：默认全部；sGPU 场景必须传 `--detail` 与具体子设备编号（如 `-d 0-s0`）。
- `--mode`：`0` 全 0 矩阵（默认）、`1` 随机值 sin/cos、`2` 随机值。
- `--blas`：用 gemm 执行算力测试；`-i/--iteration` 默认 10000，指定 `--blas` 时默认 100。
- 其余：`--bref`、`--json`、`--monitor-log`、`--detail`。

### sGPU 软切分示例（**C588 不支持**）

> 以下命令仅为源文档示例语法；软切分会改变设备资源注册并使父设备不可用，属于配置变更，不是推荐执行步骤。

```bash
mx-smi sgpu --enable -i 0-1                      # 对设备 0-1 使能软切分
mx-smi sgpu -i 0 --create -n 5                   # 设备 0 创建 5 个默认子设备（4GB 显存、父设备 5% 算力）
mx-smi sgpu -i 1 --create --vram 30% --compute 50
/opt/maca/bin/mxvs ops -d 0-s2,1-s0 --detail     # 测试指定子设备
```

- 约束：设备一旦开启切分功能，无论是否创建子设备，**父设备不可用**（无算力测试结果）；分配给子设备的显存必须 >1GB；算力结果因调度策略不同而不同；sGPU 仅 C500 等支持，C588 不支持。软切分命令属配置变更，本卡只记参数与约束。

## stress 压力测试、ETH 眼图与光模块 om

### XCORE / MetaXLink / ETH 压力测试

> 以下压力测试会占用 GPU/互联/网络并对硬件施加负载；只整理命令面与默认值，不在本卡执行。

| 类型 | 命令 | 关键参数与默认值 |
|---|---|---|
| XCORE | `mxvs stress --xcore --xcore-devices <IDS>` | `--xcore-datatype half\|float\|double\|int8`（MXC600 系列默认 `int8`，其他 GPU 默认 `half`）；`--gpu-memory` 0–100（百分比；设 100 时因系统预留 dashboard 不会显示 100%）；`--duration HH:MM` 默认 `00:30`（长测建议 nohup 后台）；`--pulse`；`--panels` 默认 `0` BOARD POWER 与 `2` USAGE；`--monitor-log` |
| MetaXLink | `mxvs stress --metaxlink` | `--metaxlink-mode` 默认 `1`：`0` XCORE 打流、`1` x16 链路 XCORE + x8 链路 SDMA、`2` SDMA；`--duration` 默认 00:30；`--pulse`；`--panels` 默认 `0`、`2`、`3`（METAXLINK BANDWIDTH）；`--monitor-log` |
| ETH | `mxvs stress --eth` | `--duration` 默认 00:30；`--pulse`；`--panels` 默认 `0`、`2`、`4`（ETH BANDWIDTH）；`--monitor-log` |

> **源文档笔误反例**：ETH 压力测试的 `--duration` 说明示例写成了 `mxvs stress --metaxlink --duration 12:00`（从 MetaXLink 段落复制），按原文执行会跑错压力类型；应以 `--eth` 为准。

### ETH 眼图

```bash
/opt/maca/bin/mxvs eye --eth --devices 0 --lanes 0
```

- `--eth` 必填开关；`-d/--devices`；`-l/--lanes` 0–3（默认全部）；`--bref`。同样要求无进程占用、勿中断、结束后建议重启服务器。

### 光模块验收测试工具（仅适用 C500X）

```bash
# 单机（设备间需 MetaXLink 连接）
/opt/maca/bin/mxvs om client --src-devices 0 --dst-devices 1
# 跨机：远端先启 server，再在 client 指定 --dst-addr
/opt/maca/bin/mxvs om server
/opt/maca/bin/mxvs om client --dst-addr <DST_ADDR> --src-devices 0 --dst-devices 1 -w 0
```

- 单机/跨机共同选项：`--src-devices`、`--dst-devices` 必填（MetaXLink 连接）；`--data-sizes` 单位 KB/MB，默认 `128MB`，最大 `1024MB`；`-l/--loop` SDMA copy 次数默认 1（为 N 时取 N 次平均）；`-c/--continually` 持续监控且仅支持单一 data-size；`--check` 开启一致性校验。
- 跨机 server 参数：`-P/--mxvs-port` 默认 `9601`，`-p/--mem-port` 默认 `9600`。
- 跨机 client：`--dst-addr` 必填；`--src-addr` 可选（默认本机测试）；`-w/--switch` 必填：`0` 双机测试（默认）、`1` switch box 形态 1、`2` switch box 形态 2（形态 2 还需指定 `--bar`；源文档称交换机配置完成后服务器生成 `/etc/metax.conf` 记录设备信息及 BAR 信息）。注意源表格写 `--bars`、正文写 `--bar`（待核实）。仅 C500X 适用，其他平台不适用。

## 失败/反例与证据边界

- **误跑压力类型**：ETH 段示例笔误含 `--metaxlink`，复制示例会跑错测试；以 `--eth` 为准。
- **参数组合错误**：`pcie unidirection --parallel` 必须配合 `--pre-malloc`；`p2p --parallel` 需与 `--unidirection` 同用；`--iteration` 默认随 `--blas` 变化（10000 vs 100）。
- **默认值 ≠ 阈值**：`data-sizes` 的 7GB/10GB/128MB 是测试数据量默认值，不是性能验收阈值；验收门限见 [多卡互联与验收阈值](interconnect-p2p-mccl.md)。
- **sGPU 反例**：C588 不支持软切分；开启切分后父设备无算力结果（不是工具故障）；子设备显存 ≤1GB 不合法；不同调度策略结果不同；用 `ops -d 0-s0` 不加 `--detail` 不符合源要求。
- **眼图风险**：源手册要求测试前确认无占用、过程中不要中断、结束后建议重启；这是高干扰测试，不是只读查询。
- **om 型号边界**：仅 C500X 适用；`-w 2` 需 `--bar` 与 `/etc/metax.conf`，源文件 `--bar`/`--bars` 命名不一致待核实。
- **工具定位**：源文档未标手册版本，未在设备上复核；部分表格/代码块有排版瑕疵（如软切分示例代码块结尾未闭合）；本卡未执行任何 mxvs 命令，平台按 c500/c550 登记，源适用列表中的其他型号仅作原文引用。

## 相关卡与参考

- 要把测试结果套入验收阈值（P2P/MCCL/ops/PCIe）或查原始设备字段，跳到 [多卡互联与验收阈值](interconnect-p2p-mccl.md) 与 [mx-smi 命令参考](mx-smi-command-reference.md)。
- 要在压测前后检查宿主机性能预设、功耗/温度包络或诊断日志，跳到 [宿主机性能预设与功耗包络](server-perf-env-and-power-envelope.md)、[mx-diagease 命令参考](mx-diagease-command-reference.md) 与 [mx-report 命令参考](mx-report-command-reference.md)。
- 需要平台背景或驱动/SDK 安装布局时，跳到 [C500 硬件画像](c500.md)、[C550 产品画像](c550.md) 与 [MACA SDK 与驱动安装布局](maca-sdk-driver-install-layout.md)。
- 来源清单：`sources/evidence/agent4kernel-ops/manifest.tsv`。
