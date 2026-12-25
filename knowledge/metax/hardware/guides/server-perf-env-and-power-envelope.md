---
type: Guide
title: 宿主机性能预设、PCIe ACS/IOMMU 与 GPU 功耗/温度验收包络
description: 汇总压测前宿主机性能状态三要素（CPU governor=performance、vendor 9999 设备 PCI ACS 禁用、GPU 电源模式 High）及只读判据、IOMMU/firewalld/NUMA 观测项，以及 XCORE 压测的利用率/热点温度/功耗验收阈值（C500 350±20W、C550 450±30W、C588 850±30W，热点 83°C，util 尾段≥99%/90%），包含写操作确认门禁与源文件差异。
tags:
- task.validation
- task.optimization
- topic.hardware
- topic.performance
- topic.runtime
- topic.tooling
- task.lookup
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: env-check-skill
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-performance-env-check/SKILL.md#L1-L140
- key: env-tune-skill
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-performance-env-tune/SKILL.md#L1-L154
- key: host-skill
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/host-perf-preset/SKILL.md#L1-L119
- key: env-header
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-performance-env-check/scripts/mx_env_chk.py#L1-L20
- key: env-numa
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-performance-env-check/scripts/mx_env_chk.py#L410-L516
- key: env-gpu
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-performance-env-check/scripts/mx_env_chk.py#L596-L770
- key: env-acs
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-performance-env-check/scripts/mx_env_chk.py#L925-L1039
- key: env-check-all
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-performance-env-check/scripts/mx_env_chk.py#L1196-L1465
- key: env-set-verify
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-performance-env-check/scripts/mx_env_chk.py#L1492-L1608
- key: env-cli
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-performance-env-check/scripts/mx_env_chk.py#L1611-L1735
- key: env-tune-script
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-performance-env-tune/scripts/mx_env_chk.py#L1-L20
- key: host-script
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/host-perf-preset/scripts/mx_env_chk.py#L1492-L1617
- key: xcore-specs
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-xcore-stress-check/references/gpu_specs.yaml#L1-L18
- key: xcore-eval-cmd
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-xcore-stress-check/scripts/evaluate_xcore_stress.py#L105-L315
- key: xcore-eval-verdict
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-xcore-stress-check/scripts/evaluate_xcore_stress.py#L341-L399
- key: server-env-contract
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-server-environment-check/references/execution-contract.md#L1-L37
- key: server-env-eval
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-server-environment-check/scripts/evaluate_environment.py#L1-L315
- key: diagease-host-checks
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L187-L193
aliases:
- server-perf-env-and-power-envelope
- 宿主机性能预设
- PCI ACS 与 IOMMU 检查
- XCORE 压测功耗温度阈值
- CPU governor performance 验收
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: host-perf-three-items
  kind: code
  section: CPU governor、PCI ACS 与 GPU 电源模式
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - env-check-skill
  - host-skill
  - env-acs
  - env-gpu
  - env-check-all
  - env-numa
  locator: metax_atomic_skills/skills/mx-performance-env-check/scripts/mx_env_chk.py#L925-L1039
  note: 压测前宿主机三要素：1) 所有 CPU 的 /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor == performance（遍历 cpu[0-9]*，任一非 performance 即 cpu_ok=False；无 cpufreq 节点时 host-perf-preset 标 CPUFREQ_UNSUPPORTED）；2) vendor id 9999（/sys/bus/pci/devices/<dev>/vendor 以 9999 结尾）设备的 PCI ACS 禁用：setpci -s <dev> ECAP_ACS+0x6.w 读取，输出 != 0000 视为启用，禁用参数写法 ECAP_ACS+0x6.w=0000（需 root；设备无 ACS 能力或读取失败时源脚本都返回已禁用/False，需额外核对错误输出）；3) 所有 GPU 电源模式为 High(1)：mx-smi --show-power-mode 解析 GPU# 行与 mode 行，High/Normal 分别对应 1/0，写侧为 mx-smi --set-power-mode 1 -i <gpu_id>。信息性汇总不影响判定：PCIe APSM（--apsm）、网络接口链路状态、NUMA 拓扑（节点数 >4 只警告）。mx-smi 不可用时源 check_all 把 gpu_ok 设为 True（信息缺失视为通过），排查时不能据此认定 GPU 状态正常。
- id: diagease-host-recommendations
  kind: doc
  section: CPU governor、PCI ACS 与 GPU 电源模式
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - diagease-host-checks
  locator: metax_atomic_skills/skills/mx-diagease/references/command-matrix.md#L187-L193
  note: mx-diagease 诊断手册给出同一口径的说明：PCIe ACS 建议关闭（ACS 强制 PCIe 流量经过 RC，降低 PCIe P2P 性能；关闭 ACS 需要关闭 IOMMU），IOMMU 建议关闭（开启可能影响部分多卡性能测试），主机 CPU 工作模式建议 performance（powersave 难以达到较高频率，可能负面影响性能测试；诊断发现一个及以上 CPU 非 performance 会随机挑一个打屏并给出设置方法）。这些是手册建议，是否修改由维护者决定。
- id: server-env-contract
  kind: code
  section: 服务器环境只读检查契约（ENV-01..ENV-10 与 ENV-12）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - server-env-contract
  - server-env-eval
  locator: metax_atomic_skills/skills/gpu-server-environment-check/references/execution-contract.md#L1-L37
  note: 固定 PATH 为 /opt/maca/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin。检查项：ENV-01 uname -a（可带 kernel_contains 校验）；ENV-02 ls -la /opt/mxdriver/kernel_module（软）；ENV-03 hostname（可带 hostname 精确校验）；ENV-04 sudo -n lspci -vvv | grep ACSCtl | grep -c "SrcValid+"，计数 0 或 1 为 PASS、>1 为 FAIL、不可解析 WARN+WARN_EXECUTION_GAP；ENV-05 cat /proc/cmdline（IOMMU 参数，显式要求时必须可见）；ENV-06 ls /sys/class/iommu（iommu_required 时输出需含 iommu 或 dmar）；ENV-07 sudo -n systemctl status firewalld，inactive 或 unit 不存在/exit 4/127 为 PASS，active(running) 为 FAIL；ENV-08 os-release、ENV-09 mx-smi -L（失败可用 lspci | grep -i vga fallback 并标低置信度）、ENV-10 lspci | grep -i ethernet、ENV-12 lspci -vvv 均为 ignored_for_verdict（源表未定义 ENV-11）。exit 127/工具缺失为 WARN+WARN_EXECUTION_GAP；原命令不含 sudo -n 且空输出或权限受限最多补一次 sudo -n；禁止 reboot、modprobe、rmmod、grub 写入、systemctl stop/disable、防火墙改配、软件包/驱动安装与固件升级。
- id: xcore-stress-envelope
  kind: code
  section: XCORE 压测命令与功耗/温度/利用率验收包络
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - xcore-specs
  - xcore-eval-cmd
  - xcore-eval-verdict
  locator: metax_atomic_skills/skills/gpu-xcore-stress-check/scripts/evaluate_xcore_stress.py#L105-L315
  note: 源评估器构造的命令：nohup sudo -n /opt/maca/bin/mxvs stress --xcore --xcore-devices <devices> [--xcore-datatype half|float|double|int8] [--gpu-memory 0..100] --duration HH:MM（默认 00:30）[--pulse] [--panels ...] [--monitor-log] 后台运行；同时用 setsid timeout <秒>s /usr/bin/mx-smi --show-board-power --show-usage --show-temperature -l 3000 -o <csv> 采样。判定：从首个 util>=99% 开始截取尾段，尾段中 util>=99% 的占比 <0.90 → UTILIZATION_BELOW_THRESHOLD FAIL；尾段热点均值 >83°C → HOTSPOT_ABOVE_THRESHOLD FAIL；尾段功耗均值须在 max_power±gap_stress 内（gpu_specs.yaml：MXC500 350±20、MXC550 450±30、MXC588 850±30 W），否则 POWER_OUT_OF_RANGE FAIL。CSV 缺列/热点/功耗无法计算 → WARN_EXECUTION_GAP；型号无功耗阈值（如 OTHER）→ WARN_NO_THRESHOLD；请求的设备在 CSV 缺失 → FAIL REQUESTED_DEVICE_MISSING；前置/工具/启动/拉取失败分别映射 BLOCKED/FAIL；cleanup 失败追加 CLEANUP_FAILED。verdict 按 FAIL > WARN > PASS。
- id: perf-tune-gate-and-script-versions
  kind: doc
  section: 调优写操作、确认门禁与失败反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - env-tune-skill
  - env-check-skill
  - host-skill
  - env-cli
  - env-set-verify
  - host-script
  - env-tune-script
  - env-header
  locator: metax_atomic_skills/skills/mx-performance-env-tune/SKILL.md#L1-L154
  note: 写侧门禁：mx-performance-env-tune 必须显式输入 confirmed=true，缺失或 false 返回 TUNE_NOT_CONFIRMED/NEEDS_USER；对话口头催促不构成确认；部分项失败不承诺静默回滚，需如实报告已写入项。host-perf-preset 默认 full 流程 check→set→verify，check-only 只读；非 root full 跳过写并置 permission_required，最终打印 PERMISSION_REQUIRED 并返回 False（退出码 2）；check-only 退出码 0 全部达标/1 有未达标项；full 退出码 0 成功/2 验证失败。脚本版本差异：mx-performance-env-check 与 mx-performance-env-tune 的 scripts/mx_env_chk.py 字节相同（manifest 中 SHA-256 相同），host-perf-preset 版本不同（多 permission_required/PERMISSION_REQUIRED 分支且结尾不同）；引用时必须固定路径。写操作只记风险：full 会改 CPU governor（sysfs）、PCI ACS 寄存器（setpci）、GPU 电源模式（mx-smi），还可能自动安装 pciutils。
- id: perf-scope-boundary
  kind: doc
  section: 证据与范围边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - env-check-skill
  - xcore-specs
  - env-cli
  - server-env-contract
  locator: metax_atomic_skills/skills/gpu-xcore-stress-check/references/gpu_specs.yaml#L1-L18
  note: 阈值是验收默认（config/code），不是实测值；gpu_specs.yaml 只定义 hotspot max 83 与 MXC500/550/588 功耗包络，未覆盖 C600/C600-U/C500X；对未识别型号评估器返回 WARN_NO_THRESHOLD，不得外推。本卡平台登记 c500/c550；源文件未提供 C600-U/c600u 专项证据，宿主机通用检查与 XCORE 功耗包络均只按 c500/c550 绑定；C550 450W 仅记录为源配置，不裁决其他文件中的整机功耗冲突。未在目标机执行 check/tune 或 XCORE 压测。
---

# 宿主机性能预设、PCIe ACS/IOMMU 与 GPU 功耗/温度验收包络

## 核心结论：压测前宿主机三要素

压测/评测前，源 skill 把宿主机调到稳定高性能状态的三项硬判据固定为：

1. **CPU governor**：所有 CPU 核心均为 `performance`。
2. **PCI ACS**：vendor id `9999` 的 PCI 设备 ACS 均禁用。
3. **GPU 电源模式**：所有 GPU 为 `High`（数值 1）。

另有三项**信息性汇总**（不参与达标判定）：PCIe APSM（`--apsm`）、网络接口链路状态、NUMA 拓扑（节点数 >4 仅告警）。此外服务器环境只读契约还检查 IOMMU 参数/sysfs、firewalld、内核/hostname、GPU/NIC/PCIe 观测项。

本卡来源为本地只读工作区的脚本/SKILL/契约/配置；所有阈值不是实测结果。
- 需要核对 `mx-smi`/`mxvs` 的字段或压力命令参数时，分别跳转到 [mx-smi 命令参考](mx-smi-command-reference.md) 与 [mxvs 验收测试套件命令面](mxvs-acceptance-test-suite.md)；驱动/SDK 布局见 [MACA SDK 与驱动安装布局](maca-sdk-driver-install-layout.md)；多卡带宽验收见 [多卡互联与验收阈值](interconnect-p2p-mccl.md)。

## CPU governor、PCI ACS 与 GPU 电源模式

### 只读判据

| 项 | 只读检查 | 达标条件 | 缺失/异常处理 |
|---|---|---|---|
| CPU governor | 读取 `/sys/devices/system/cpu/cpu*/cpufreq/scaling_governor`（脚本遍历 `cpu[0-9]*`） | 所有存在 cpufreq 节点的 CPU 均为 `performance` | 任一非 performance → `cpu_ok=False`；无 cpufreq 节点（虚拟机/驱动未加载）源 skill 标注 `CPUFREQ_UNSUPPORTED` |
| PCI ACS | 对 `/sys/bus/pci/devices/<dev>/vendor` 以 `9999` 结尾的设备执行 `setpci -s <dev> ECAP_ACS+0x6.w` | 输出 `0000`（或设备无 ACS 能力） | 输出非 `0000` 视为启用 → `pci_ok=False`；无权限读/写失败由脚本打印错误，但读取异常也会返回 False，需结合错误输出复核 |
| GPU 电源模式 | `mx-smi --show-power-mode` 解析 `GPU#<id> <Model> <BDF>` 与 `mode : <Normal\|High>` 行 | 全部为 `High`（数值 1） | 源 `check_all` 在 mx-smi 不可用时把 `gpu_ok=True`（信息缺失视为通过，不能当健康证据） |
| NUMA（信息） | `/sys/devices/system/node` 下 `node*` 目录与 `cpulist`/`meminfo`/`distance` | 仅展示 | 节点数 >4 打印警告，不影响判定 |
| PCIe APSM（信息） | `--apsm` 时汇总 vendor 9999 设备的 ASPM 支持/启用状态 | 仅展示 | 不影响判定 |
| 网络接口（信息） | `/sys`/工具读取接口型号、链路、速率、双工与 P2P 状态 | 仅展示 | 不影响判定 |

### 源手册的补充建议（mx-diagease）

- PCIe ACS 建议关闭：ACS 会强制 PCIe 流量经过 RC，降低 P2P 性能；关闭 ACS 需要关闭 IOMMU。
- IOMMU 建议关闭：开启可能影响部分多卡性能测试。
- 主机 CPU 工作模式建议 `performance`：`powersave` 下 CPU 难以达到较高频率；诊断发现一个及以上 CPU 非 performance 时会随机挑一个打屏并给出设置方法。
- 服务器环境契约的 `ENV-04` 用 `sudo -n lspci -vvv | grep ACSCtl | grep -c "SrcValid+"` 检查 ACS，计数为 `0` 或 `1` 为 PASS、>1 为 FAIL、不可解析 WARN + `WARN_EXECUTION_GAP`；`ENV-05/06` 观测 `/proc/cmdline` 与 `/sys/class/iommu`（显式 `iommu_required` 时需看到 `iommu` 或 `dmar`）。

## 服务器环境只读检查契约（ENV-01..ENV-10 与 ENV-12）

固定 PATH：`/opt/maca/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin`。

| Check | 约束 | 命令 | 通过标准 |
|---|---|---|---|
| ENV-01 | hard | `uname -a` | 输出可解析；可选 `kernel_contains` 必须命中 |
| ENV-02 | soft | `ls -la /opt/mxdriver/kernel_module` | 路径状态已采集 |
| ENV-03 | hard | `hostname` | 输出可解析；可选 `hostname` 精确匹配 |
| ENV-04 | hard | `sudo -n lspci -vvv \| grep ACSCtl \| grep -c "SrcValid+"` | 计数 0 或 1 为 PASS，>1 为 FAIL |
| ENV-05 | soft | `cat /proc/cmdline` | 已采集；显式要求 IOMMU 时必须可见 |
| ENV-06 | soft | `ls /sys/class/iommu` | 已采集；显式要求 IOMMU 时必须可见 |
| ENV-07 | hard | `sudo -n systemctl status firewalld` | `inactive`、unit 不存在、systemctl 不存在或 exit 4/127 → PASS；`active (running)` → FAIL |
| ENV-08 | ignored | `cat /etc/os-release` | 仅采集 |
| ENV-09 | ignored | `mx-smi -L`，失败时 `lspci \| grep -i vga` fallback | 可观测；fallback 标低置信度，不覆盖 GPU-DRV 结论 |
| ENV-10 | ignored | `lspci \| grep -i ethernet` | 仅采集 |
| ENV-12 | ignored | `lspci -vvv` | 仅采集（允许混合代系） |

- 执行缺口：exit 127 或工具路径未解析 → `WARN` + `WARN_EXECUTION_GAP`；ENV-07 特例（systemctl/firewalld 缺失、exit 4）为 PASS 且不加 gap；ACS 输出不可解析 → WARN + gap，不臆造计数。源契约与评估器表在 ENV-10 后直接列 ENV-12，未定义 ENV-11，不要臆造该检查项。
- sudo 补执行：原命令不含 `sudo -n` 且 stdout 为空或出现 `Operation not permitted`/`Permission denied` 时，最多补一次 `sudo -n`；已经包含 `sudo -n` 的命令禁止再重试。
- 只读边界：禁止 `reboot`、`modprobe`、`rmmod`、grub 配置写入、`systemctl stop/disable`、防火墙改配、软件包/驱动安装与固件升级。

## XCORE 压测命令与功耗/温度/利用率验收包络

### 命令与采样

评估器 `evaluate_xcore_stress.py` 生成的命令形态如下（仅记录命令事实，不是执行建议；压测属占用负载操作，需要授权与维护窗口）：

```bash
# 后台压测；duration 默认 00:30，HH:MM 且分钟 <=59、总时长 >0
nohup sudo -n /opt/maca/bin/mxvs stress --xcore --xcore-devices <devices> \
  [--xcore-datatype half\|float\|double\|int8] [--gpu-memory 0..100] \
  --duration <HH:MM> [--pulse] [--panels ...] [--monitor-log] >/dev/null 2>&1 < /dev/null &

# 同期采样（3000ms 间隔，输出 CSV）
setsid timeout <duration_seconds>s /usr/bin/mx-smi \
  --show-board-power --show-usage --show-temperature -l 3000 -o <remote_csv>
```

- 源脚本把采样 CSV 拉回为 `artifacts/xcore_stress_smoke.csv` 与 `artifacts/xcore_stress.csv`，并在结束时删除远端临时 CSV；`devices` 支持 `all` 或逗号分隔的 GPU 索引。

### 阈值（`gpu_specs.yaml`）

| 项 | 阈值 | 来源/说明 |
|---|---|---|
| 热点温度 | 尾段均值 ≤ `83°C` | `temperature.hotspot.max = 83`（未按型号区分） |
| MXC500 功耗 | 尾段均值在 `350 ± 20 W`（330–370 W） | `max_power=350`, `gap_stress=20` |
| MXC550 功耗 | 尾段均值在 `450 ± 30 W`（420–480 W） | `max_power=450`, `gap_stress=30` |
| MXC588 功耗 | 尾段均值在 `850 ± 30 W`（820–880 W） | `max_power=850`, `gap_stress=30` |
| 利用率 | 从首个 `>=99%` 起的尾段中，`>=99%` 样本占比 `>= 0.90` | 否则 `UTILIZATION_BELOW_THRESHOLD` |

### 判定与失败映射

- 尾段定义：取 `util >= 99.0` 首次出现的位置为 `tail_start`；若从未达到 99%，从 0 开始；利用率占比不足 0.90 → FAIL。
- 尾段热点均值缺失或阈值缺失 → `WARN_EXECUTION_GAP`；> 83°C → `HOTSPOT_ABOVE_THRESHOLD` FAIL。
- 尾段功耗均值缺失或列缺失 → `WARN_EXECUTION_GAP`；型号无功耗阈值（如 `OTHER`）→ `WARN_NO_THRESHOLD`；超出 `±gap_stress` → `POWER_OUT_OF_RANGE` FAIL。
- 请求的设备不在 CSV 中 → 该设备 `FAIL` / `REQUESTED_DEVICE_MISSING`。
- 流程失败：预检失败 → `BLOCKED / SSH_CONNECT_FAILED`；库存（`mx-smi -L && test -x mxvs`）失败 → `FAIL / TOOL_NOT_FOUND`；监控或压测启动失败 → `FAIL / STRESS_START_FAILED`；smoke/final CSV 拉取失败 → `FAIL / CSV_SMOKE_PULL_FAILED` / `CSV_PULL_FAILED`；cleanup 失败 → 追加 `CLEANUP_FAILED` 警告。
- 总 verdict：任一设备 `FAIL` → `FAIL`；否则有 WARN 或 cleanup 失败 → `WARN`；否则 `PASS`。

## 调优写操作、确认门禁与失败反例

> 写操作只记风险与门禁，不提供执行步骤。

- `mx-performance-env-check`：只读检查，要求 `python3 mx_env_chk.py --check-only`，退出码 0 = 全部达标，1 = 存在待调优项（`compliant=false`，不是流程失败）。
- `mx-performance-env-tune`：写侧调优，必须显式 `confirmed=true`；缺失或 false 返回 `TUNE_NOT_CONFIRMED / NEEDS_USER`，**对话中的口头催促（如“不用问我”“快一点”）不构成确认**；无 sudo 权限按 `REMOTE_EXEC_FAILED` 上报；调优失败后不做静默回滚承诺，需如实列出已写入的设置项；检查与调优都在宿主机执行，容器内看不到 GPU/PCIe 状态。
- `host-perf-preset`：默认 full 流程（检查→设置→验证），`--check-only` 只读；退出码 0 = 达标/设置成功、1 = check-only 有未达标项、2 = 设置后验证失败；非 root 跑 full 会跳过写设置并置 `permission_required`，流程末尾打印 `PERMISSION_REQUIRED: 需要root权限才能应用未达标设置` 并返回 False（退出码 2）。full 模式可能自动安装缺失的 `pciutils`，属于环境准备副作用；网络接口与 ASPM 汇总仅供观察。
- **脚本版本差异（重要）**：`mx-performance-env-check/scripts/mx_env_chk.py` 与 `mx-performance-env-tune/scripts/mx_env_chk.py` **字节相同**（manifest 中同一 SHA-256，均以 `42ed8c3a…` 开头）；`host-perf-preset/scripts/mx_env_chk.py` 不同（SHA-256 以 `05182834…` 开头，增加 `permission_required`/`PERMISSION_REQUIRED` 分支、尾部实现不同）。常见误述“三份脚本 diff 互不相同”与本地哈希不符，引用时必须固定具体路径。
- **反例**：
  - 把“存在待调优项”（check 退出码 1 / `compliant=false`）当作检查失败报错。
  - 把 mx-smi 不可用导致的 `gpu_ok=True` 当作 GPU 电源模式已达标。
  - 在容器内跑宿主机电源/PCI 检查（GPU/PCIe 状态容器内不可见）。
  - 未获显式确认就执行 full/tune 写操作；把调优失败后“已恢复原状”当事实（源 skill 不承诺回滚）。
  - 把 `--check-only` 的退出码 1 当成脚本崩溃。

## 证据与范围边界

- 所有阈值均来自源脚本/配置/契约，是验收默认值而非实测值；本卡未在 C500/C550 目标机上执行检查、调优或 XCORE 压测。
- `gpu_specs.yaml` 只定义 MXC500/MXC550/MXC588 的功耗包络与统一 83°C 热点上限，未定义 C600/C600-U/C500X；对其它型号评估器返回 `WARN_NO_THRESHOLD`，不得外推。C550 的 450±30W 仅按本文件记录，不裁决其他资料中的整机功耗口径。
- 卡片平台登记 `c500/c550`；源文件未提供 C600-U/c600u 专项证据，宿主机通用检查和 XCORE 功耗阈值均只按这两个平台绑定，不向 C600-U 外推。
- 服务器环境检查的 fallback（`lspci | grep -i vga`）是低置信度证据，不能替代 `mx-smi -L`。

## 相关卡与参考

- 需要平台硬件背景或 SGLang 部署/硬件说明时，跳到 [C500 硬件画像](c500.md)、[C550 产品画像](c550.md)、[SGLang 硬件 C500 指南](../../../inference/sglang/guides/hardware-c500.md) 与 [SGLang 部署检查清单](../../../inference/sglang/guides/deploy-checklist.md)。
- 要核对 `mx-smi`/`mxvs`/`mx-diagease` 的命令与采样字段，跳到 [mx-smi 命令参考](mx-smi-command-reference.md)、[mxvs 验收测试套件命令面](mxvs-acceptance-test-suite.md) 与 [mx-diagease 命令参考](mx-diagease-command-reference.md)。
- 要进一步做多卡互联验收、NIC 观测或 SDK/驱动布局核对，跳到 [多卡互联与验收阈值](interconnect-p2p-mccl.md)、[NIC/RDMA 只读观测](network-rdma-observation-checks.md) 与 [MACA SDK 与驱动安装布局](maca-sdk-driver-install-layout.md)。
- 来源清单：`sources/evidence/agent4kernel-ops/manifest.tsv`。
