---
type: Guide
title: NIC/RDMA 只读观测与双节点吞吐检查：NIC 家族、ibstat/GID、RoCE 参数与 ib_write_bw
description: 汇总 GPU 服务器 NIC/RDMA 的只读检查命令与判据：Mellanox/Broadcom/ZTE 家族探针、ibdev2netdev/ibstat 的 Active+Link-layer 判定、ip -br a/show_gids/MTU 显式期望、/dev/infiniband 与 openibd 状态、RoCE QoS/PFC/ECN/tcp_ecn 观测命令，以及 ib_write_bw 路径与 10 Gbps 验收阈值。
tags:
- task.validation
- task.debugging
- topic.hardware
- topic.tooling
- topic.performance
- task.lookup
- topic.debugging
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: hw-skill
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/nic-hardware-check/SKILL.md#L1-L54
- key: hw-contract
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/nic-hardware-check/references/execution-contract.md#L1-L43
- key: link-skill
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/nic-link-state-check/SKILL.md#L1-L51
- key: link-contract
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/nic-link-state-check/references/execution-contract.md#L1-L23
- key: gid-skill
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/nic-address-gid-check/SKILL.md#L1-L49
- key: gid-contract
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/nic-address-gid-check/references/execution-contract.md#L1-L19
- key: drv-skill
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/nic-driver-state-check/SKILL.md#L1-L49
- key: drv-contract
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/nic-driver-state-check/references/execution-contract.md#L1-L24
- key: roce-skill
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/roce-parameter-observation/SKILL.md#L1-L49
- key: roce-contract
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/roce-parameter-observation/references/execution-contract.md#L1-L18
- key: ib-skill
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/ib-roce-throughput-check/SKILL.md#L1-L54
- key: ib-contract
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/ib-roce-throughput-check/references/execution-contract.md#L1-L29
- key: ib-const
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/ib-roce-throughput-check/scripts/roce_ib_write_bw_test.py#L12-L13
- key: ib-parse
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/ib-roce-throughput-check/scripts/roce_ib_write_bw_test.py#L68-L122
- key: ib-main
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/ib-roce-throughput-check/scripts/roce_ib_write_bw_test.py#L129-L235
aliases:
- network-rdma-observation-checks
- NIC RDMA 只读检查
- ib_write_bw 双节点检查
- RoCE 参数观测
- ibdev2netdev ibstat 判据
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: nic-family-probe
  kind: code
  section: NIC 家族识别（NIC-01..05）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - hw-skill
  - hw-contract
  locator: metax_atomic_skills/skills/nic-hardware-check/references/execution-contract.md#L5-L37
  note: NIC-01 lspci | grep -i Mellanox；NIC-02 lspci | grep -i "Ethernet controller" | grep -i Broadcom；NIC-03 lspci | grep -i "Ethernet controller" | grep -i ZTE | grep -i "NX E316-01R00"；三条家族探针必须全部执行，不得因早期命中/未命中/失败短路。NIC-04 ibdev2netdev 采集 IB device 到 netdev 映射、NIC-05 lspci | grep -Ei "ConnectX-6|ConnectX-7|CX6|CX7|NX E316-01R00" 采集代际提示，二者 ignored_for_verdict=true。判据：任一家族命中 PASS；三家族均确定未命中 FAIL（grep exit 1 且无输出视为确定未命中）；无命中但存在执行缺口 WARN + WARN_EXECUTION_GAP（exit 127 等）；固定远端 PATH 为 /opt/maca/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin；原命令无 sudo -n 且空输出/权限受限最多补一次 sudo -n。
- id: nic-link-state
  kind: code
  section: 链路状态、IP/GID 与 MTU
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - link-skill
  - link-contract
  locator: metax_atomic_skills/skills/nic-link-state-check/references/execution-contract.md#L1-L23
  note: 'NMODE-01 ibdev2netdev 映射行通常形如 mlx5_0 port 1 ==> enp1s0f0 (Up)，优先消费 normalized_mapping，缺失则用当前 run 重新采集（不得用历史 run/全局文件）；提供 expected_mapping_count 且不足返回 WARN，无映射且命令成功返回 FAIL。NMODE-02 ibstat 必须含大小写不敏感的 State: Active 才 PASS；cluster_network_type=RoCE 要求 Link layer: Ethernet，IB 要求 Link layer: InfiniBand，声明与实测冲突返回 NMODE-NETWORK-TYPE FAIL；未声明网络类型时只判活动状态与证据可见性。exit 127/工具不可用返回 WARN + WARN_EXECUTION_GAP，不返回 BLOCKED；禁止 netplan apply、mlxconfig set、mlxfwreset、驱动安装/固件升级/服务重启/reboot。'
- id: nic-address-gid-mtu
  kind: code
  section: 链路状态、IP/GID 与 MTU
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - gid-skill
  - gid-contract
  locator: metax_atomic_skills/skills/nic-address-gid-check/references/execution-contract.md#L1-L19
  note: NMODE-04 ip -br a 要求目标接口为 UP 且具有 IP/CIDR；NMODE-05 show_gids 证据必须非空并满足显式 expected_gid_values；NMODE-MTU 仅在调用方提供 expected_mtu 时执行 ip link show 并逐接口比较，缺失 expected_mtu 时完全跳过 MTU 判定，即使输出 MTU 1500 也不得默认要求 9000；提供期望值时不等即 FAIL。mapping 仅用于定位 netdev；exit 127 返回 WARN + WARN_EXECUTION_GAP；禁止 ip addr add/del、ip link set、netplan apply、驱动安装/服务重启/reboot。
- id: nic-driver-state
  kind: code
  section: 驱动状态与 IB 前提（NDRV）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - drv-skill
  - drv-contract
  locator: metax_atomic_skills/skills/nic-driver-state-check/references/execution-contract.md#L1-L24
  note: NDRV-03 ls -la /dev/infiniband 是硬约束（满足 required_nodes PASS，确定缺失 FAIL，命令不可用 WARN+WARN_EXECUTION_GAP）；NDRV-04 优先 systemctl status openibd，必要时只读回退 /etc/init.d/openibd status，状态不可采集时 WARN 非硬失败；未提供 cluster_network_type 跳过 IB 契约；显式 IB 时 NDRV-IB-01 ibdev2netdev 与 NDRV-IB-02 ibstat 必须均可用，任一缺失使 NDRV-IB-CONTRACT FAIL。原命令无 sudo -n 且空输出/权限受限最多补一次 sudo -n（禁止第三次）；禁止 mlnxofedinstall、openibd restart、安装软件包、重启服务、模块加载卸载、改网与 reboot。
- id: roce-parameter-observation
  kind: code
  section: RoCE 参数观测（ROCE-01..04）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - roce-skill
  - roce-contract
  locator: metax_atomic_skills/skills/roce-parameter-observation/references/execution-contract.md#L1-L18
  note: ROCE-01 mlnx_qos -i <iface> --show（QoS/PFC）；ROCE-02 cat /sys/class/net/<iface>/ecn/roce_np/enable/5；ROCE-03 cat /proc/sys/net/ipv4/tcp_ecn；ROCE-04 环境可用的只读 ToS 查询。四项必须来自当前 run；exit 127/失败/空输出为检查级 WARN + WARN_EXECUTION_GAP；显式 expected_values 不一致为检查级 FAIL；所有检查均 ignored_for_verdict=true，实际调用完成后总体 verdict 固定 PASS、步骤级 warning_codes 为空（检查级差异只作报告明细）。禁止 mlnx_qos --trust/--pfc 写操作、sysctl -w、systemctl enable/start/stop/restart、ip link set、驱动安装/固件升级/reboot。
- id: ib-roce-throughput
  kind: code
  section: 双节点 ib_write_bw 吞吐检查（PERF-10）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - ib-skill
  - ib-contract
  - ib-const
  - ib-parse
  - ib-main
  locator: metax_atomic_skills/skills/ib-roce-throughput-check/references/execution-contract.md#L1-L29
  note: 'PERF-10-01 主测试机 ibstat 至少一个 CA 同时 State: Active 且 Link layer: Ethernet；PERF-10-02 show_gids 非空（否则 WARN + WARN_EXECUTION_GAP）；PERF-10-03 通过 remote-ssh 先 upload scripts/roce_ib_write_bw_test.py 到 /tmp/roce_ib_write_bw_test.py，再 exec python3 ... --expected_gbps 10，执行后保留远端脚本不得 rm。脚本常量 ib_write_bw=/opt/maca/samples/mccl_tests/ib_perf/tests/ib_write_bw；server 命令 -a -F --report_gbits -d <dev> --use_maca=0，client 同参数加 peer_ip；未指定 --ssh_dev/--peer_dev 时从 ibstat 选第一个 Active Ethernet CA；解析 client 输出最后一个匹配 ^\d+\s+ 的数据行第 4 列（bw_average_last_gbps）。实际 >=10 PASS、<10 FAIL；领域脚本因阈值不足退出 2 仍按解析值判 FAIL；upload 失败、远端缺 python3、FileNotFoundError、连接/执行失败或无法解析为 WARN+WARN_EXECUTION_GAP；主测与 peer 同地址报 IBROCE_INPUT_INVALID，缺 peer 凭据为执行缺口。脚本默认 --expected_gbps 100，但调用命令必须显式传 10。'
- id: rdma-scope-boundary
  kind: doc
  section: 失败/反例与只读边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - hw-contract
  - link-contract
  - ib-contract
  locator: metax_atomic_skills/skills/nic-hardware-check/references/execution-contract.md#L39-L43
  note: 所有能力为只读观测/当前 run 证据，禁止复用历史 run 证据；禁止驱动安装、固件升级、模块加载卸载、服务重启、网卡配置写入、mlnxofedinstall、openibd restart、mlnx_qos --trust/--pfc、sysctl -w、ip link set、netplan apply 与 reboot。常见反例：只跑命中即停的家族探针（必须三条全跑）；把 grep exit 1 无输出当执行失败（它是确定未命中）；把 mapping/代际提示缺口当步骤失败（ignored）；把 MTU 默认期望 9000（只在显式 expected_mtu 时比较）；把 RoCE 检查级 FAIL 汇聚为总体 FAIL（总体固定 PASS）；把 ib_write_bw 脚本默认 100 Gbps 当验收线（调用必须显式 10）。来源为 contracts/SKILL/脚本；未在双节点实机执行。
---

# NIC/RDMA 只读观测与双节点吞吐检查：NIC 家族、ibstat/GID、RoCE 参数与 ib_write_bw

## 核心结论：只读观测族与判据

- 本卡覆盖 GPU 服务器 NIC/RDMA 的 6 组只读能力：NIC 家族识别、链路状态、地址/GID/MTU、驱动状态、RoCE 参数观测、双节点 `ib_write_bw` 吞吐验收。
- 所有能力都是**只读观测 + 当前 run 证据**；多数结果分“硬判定”“软观测/ignored_for_verdict”“执行缺口 WARN_EXECUTION_GAP”，不要把它们混成一个总 FAIL。
- 固定远端 PATH：`/opt/maca/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin`。原命令不含 `sudo -n` 且输出为空或出现 `Operation not permitted`/`Permission denied` 时，最多补一次 `sudo -n`；已有 `sudo -n` 的命令禁止再重试。
- 来源为本地只读工作区的 SKILL/contracts/脚本；未在真实双节点执行。
- 若需和 GPU 侧 MetaXLink/P2P 带宽验收对照，跳转到 [多卡互联与验收阈值](interconnect-p2p-mccl.md)；若需确认驱动与 `/dev/infiniband` 的宿主机就绪前提，跳转到 [MACA SDK 与驱动安装布局](maca-sdk-driver-install-layout.md)；通信指标概念见 [通信指标](../../../inference/shared/concepts/observability/communication-metrics.md)。

## NIC 家族识别（NIC-01..05）

```bash
lspci | grep -i Mellanox                                              # NIC-01
lspci | grep -i "Ethernet controller" | grep -i Broadcom              # NIC-02
lspci | grep -i "Ethernet controller" | grep -i ZTE | grep -i "NX E316-01R00"  # NIC-03
ibdev2netdev                                                          # NIC-04（映射，ignored）
lspci | grep -Ei "ConnectX-6|ConnectX-7|CX6|CX7|NX E316-01R00"        # NIC-05（代际提示，ignored）
```

- NIC-01/02/03 必须**全部执行**，早期命中、未命中或失败都不得短路后续探针。
- 判据：
  - 任一家族探针命中 → `NIC-FAMILY-01=PASS`、步骤 `PASS`。
  - 三个家族均确定未命中 → `NIC-FAMILY-01=FAIL`、步骤 `FAIL`。
  - 无命中但至少一个探针存在执行缺口（exit 127 等无法确定“未命中”）→ `NIC-FAMILY-01=WARN`、步骤 `WARN` + `WARN_EXECUTION_GAP`。
  - `grep` 正常返回 exit 1 且无输出 = 该家族确定未命中；不能当工具失败。
- NIC-04/05 的 WARN 不参与步骤 verdict 与步骤级 `warning_codes` 聚合。
- 固定命令之外的安装/改配被禁止；前置门禁、`BLOCKED` 由上层 Workflow 生成。

## 链路状态、IP/GID 与 MTU

### 链路状态（NMODE-01/02）

```bash
ibdev2netdev   # 映射行形如 mlx5_0 port 1 ==> enp1s0f0 (Up)
ibstat         # 需含 State: Active；RoCE 需 Link layer: Ethernet，IB 需 InfiniBand
```

- 映射来源：优先调用方传入 `normalized_mapping`；缺失时用当前 run 的 `ibdev2netdev` 重新采集，**不得使用历史 run 或全局文件**。
- 若提供 `expected_mapping_count`，解析/规范化后的映射数量不足返回 WARN；无映射且命令确定成功返回 FAIL；工具缺失/exit 127 返回 WARN + `WARN_EXECUTION_GAP`。
- `ibstat` 必须包含大小写不敏感的 `State: Active` 才算活动链路 PASS；`cluster_network_type=RoCE` 要求 `Link layer: Ethernet`，`IB` 要求 `Link layer: InfiniBand`；声明与实测冲突返回 `NMODE-NETWORK-TYPE=FAIL`；未声明网络类型时只判断活动状态与证据可见性。

### 地址、GID 与 MTU（NMODE-04/05/MTU）

```bash
ip -br a        # 目标接口必须 UP 且带 IP/CIDR
show_gids       # GID 证据必须非空，并满足显式 expected_gid_values
ip link show    # 仅在调用方提供 expected_mtu 时执行
```

- **MTU 反例**：`expected_mtu` 缺失时完全跳过 MTU 判定，即使 `ip link show` 显示 MTU 1500，也不得默认要求 9000；提供 `expected_mtu` 时每个目标 netdev 实测值必须相等，不匹配 FAIL。
- 禁止 `ip addr add/del`、`ip link set`、`netplan apply`、驱动安装和服务重启。exit 127 返回 WARN + `WARN_EXECUTION_GAP`，不返回 `BLOCKED`。

## 驱动状态与 IB 前提（NDRV）

| 检查 | 命令 | 判定 |
|---|---|---|
| NDRV-03 | `ls -la /dev/infiniband` | 硬约束：满足 `required_nodes` PASS；确定缺失 FAIL；命令不可用 WARN + gap |
| NDRV-04 | `systemctl status openibd`，只读回退 `/etc/init.d/openibd status` | 非硬状态检查：可采集 PASS；工具或状态不可采集 WARN |
| NDRV-IB-01/02 | 仅显式 `cluster_network_type=IB`：`ibdev2netdev` + `ibstat` | 两者必须可用；任一缺失 → `NDRV-IB-CONTRACT=FAIL` |

- 未提供 `cluster_network_type` 时跳过 IB 契约，不因此改变 verdict。
- 权限受限时最多一次 `sudo -n` 补充尝试，evidence 保留 attempts 全量命令与结果；禁止第三次。
- 禁止 `mlnxofedinstall`、`openibd restart`、软件包安装、服务重启、模块加载/卸载、改网与 `reboot`。

## RoCE 参数观测（ROCE-01..04）

```bash
mlnx_qos -i <iface> --show                        # ROCE-01 QoS/PFC
cat /sys/class/net/<iface>/ecn/roce_np/enable/5   # ROCE-02 ECN 队列
cat /proc/sys/net/ipv4/tcp_ecn                    # ROCE-03 TCP ECN
# ROCE-04：环境可用的只读 ToS 查询命令
```

- 四项结果必须来自当前 run；exit 127、其他命令失败或空输出形成检查级 WARN + `WARN_EXECUTION_GAP`；显式 `expected_values` 与输出不一致形成检查级 FAIL。
- **重要语义**：所有检查 `ignored_for_verdict=true`，只要本能力被实际调用并完成评估，总体 verdict 固定 `PASS`、步骤级 `warning_codes` 为空；检查级 WARN/FAIL 仅作报告明细与建议。
- 禁止 `mlnx_qos --trust=...`、`mlnx_qos --pfc ...` 写操作、`sysctl -w`、任何 `systemctl enable/start/stop/restart`、`ip link set`、驱动安装、固件升级与 `reboot`。

## 双节点 ib_write_bw 吞吐检查（PERF-10）

### 检查项与执行顺序

- `PERF-10-01`：主测试机 `ibstat`，至少存在一个 `State: Active` 且 `Link layer: Ethernet` 的 CA；明确非 Active Ethernet 时 FAIL。
- `PERF-10-02`：主测试机 `show_gids`，采集非空 GID/IP 映射；缺失或空输出 WARN + `WARN_EXECUTION_GAP`。
- `PERF-10-03`：通过公共 `remote-ssh` **严格先 upload 后 exec**：

```yaml
- operation: upload
  local_path: scripts/roce_ib_write_bw_test.py
  remote_path: /tmp/roce_ib_write_bw_test.py
- operation: exec
  command: python3 /tmp/roce_ib_write_bw_test.py ... --expected_gbps 10
```

- 远端脚本执行后**必须保留用于诊断**，不得删除或追加 `rm` 清理。主测与 peer 地址相同属于 `IBROCE_INPUT_INVALID`；缺少 peer 凭据属于可报告执行缺口。

### 领域脚本事实（`roce_ib_write_bw_test.py`）

- 常量：`IB_WRITE_BW = /opt/maca/samples/mccl_tests/ib_perf/tests/ib_write_bw`。
- 脚本参数：`--ssh_ip`、`--ssh_user`、`--ssh_pass`、`--peer_ip`、`--peer_user`、`--peer_pass` 必填，`--expected_gbps` 默认 **100.0**（调用命令必须显式传 10，禁止依赖默认值），`--timeout_sec` 默认 1000，可选 `--ssh_dev`/`--peer_dev`。依赖 `ssh` 与 `sshpass`；源脚本通过 `sshpass -p` 传递密码，凭据可能出现在进程参数中，仅记录风险。
- NIC 选择：指定 `--ssh_dev`/`--peer_dev` 时直接用；否则在两端执行 `ibstat`，解析第一个同时具备 `State: Active` 与 `Link layer: Ethernet` 的 CA（`parse_ibstat_device`），找不到报错。
- 实测命令：server 与 client 都使用 `ib_write_bw -a -F --report_gbits -d <dev> --use_maca=0`，client 末尾加 `<peer_ip>`；server 在后台线程启动，等待 2s 后运行 client。
- 带宽解析：取 client 输出中最后一个匹配 `^\d+\s+` 的数据行，按空白切分取第 4 列（`extract_last_bw_average`）为 `bw_average_last_gbps`。
- 判分：`actual >= 10` PASS（退出码 0），`actual < 10` FAIL（脚本退出码 2）；领域脚本因阈值不足退出 2 时评估器仍按解析值判 FAIL，不误判为执行缺口；upload 失败、远端缺 python3、`FileNotFoundError`、连接/执行失败或无法解析时 `PERF-10-03 WARN` + `WARN_EXECUTION_GAP`。

## 失败/反例与只读边界

- **家族探针短路**：只跑到第一个命中的 `lspci` 就停会让其他家族/映射/代际证据缺失；契约要求三条探针都执行。
- **grep exit 1**：是确定未命中，不是命令执行失败；不要映射成 `WARN_EXECUTION_GAP`。
- **mapping/代际缺口**：NIC-04/05 是 ignored 观测，缺失不覆盖三家族结论；链路映射缺口影响 NMODE-01（WARN/FAIL 按上述规则）。
- **默认 MTU 9000**：只有显式 `expected_mtu` 才比较 MTU。
- **RoCE 检查级 FAIL 不是步骤 FAIL**：roce-parameter-observation 总体 verdict 固定 PASS；差异仅供报告明细。
- **脚本默认 100 Gbps**：调用命令必须显式 `--expected_gbps 10`，否则域脚本默认阈值与验收契约不一致。
- **写操作禁止**：本卡所有能力只读；源契约明确禁止驱动/固件/服务/网卡配置写入与 `reboot`（包括 `openibd restart`、`mlnxofedinstall`、`mlnx_qos --trust/--pfc`、`sysctl -w`、`ip link set`、`netplan apply`、`mlxfwreset`）。
- **证据边界**：全部来自 contracts/SKILL/脚本静态文本与本地哈希清单（`manifest.tsv`），未在 C500/C550 真实 NIC/双节点上执行；源 Skill 注明真实服务器执行需单独放行，验证仅基于受控 fixture。

## 相关卡与参考

- 要把 NIC/RDMA 观测与 GPU 侧互联带宽验收对照，跳到 [多卡互联与验收阈值](interconnect-p2p-mccl.md)；要确认驱动与 `/dev/infiniband` 前提，跳到 [MACA SDK 与驱动安装布局](maca-sdk-driver-install-layout.md)。
- 需要查 GPU 字段、跑诊断或验收工具时，跳到 [mx-smi 命令参考](mx-smi-command-reference.md)、[mx-diagease 命令参考](mx-diagease-command-reference.md) 与 [mxvs 验收测试套件命令面](mxvs-acceptance-test-suite.md)。
- 需要平台硬件背景或框架通信指标概念时，跳到 [C500 硬件画像](c500.md)、[C550 产品画像](c550.md)、[互连与网络机制](../../../inference/shared/concepts/communication/interconnect-network.md) 与 [通信指标](../../../inference/shared/concepts/observability/communication-metrics.md)。
- 来源清单：`sources/evidence/agent4kernel-ops/manifest.tsv`。
