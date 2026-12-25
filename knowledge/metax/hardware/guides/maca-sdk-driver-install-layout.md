---
type: Guide
title: MACA SDK 与驱动安装布局、设备节点与就绪校验清单
description: 沉淀 /opt/maca 与 /opt/mxdriver 两条安装树的路径/文件/探针（Version.txt、bin/macainfo、bin/mxcc、samples/0_Introduction/vectorAdd、wheel、tools、kernel_module）、驱动加载与设备节点校验命令（lsmod metax、lspci 9999、mx-smi -L、/dev/mxcd*、/dev/dri/）、安装/固件包格式与 VBIOS 模型优先级，不含 SSH/EULA/重试流程。
tags:
- task.lookup
- task.validation
- task.integration
- topic.tooling
- topic.hardware
- topic.deployment
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: sdk-contract
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxmaca-sdk-check/references/execution-contract.md#L1-L28
- key: sdk-install
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxmaca-install/scripts/run_mxmaca_install.py#L596-L601
- key: sdk-verify
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxmaca-install/scripts/run_mxmaca_install.py#L706-L709
- key: runtime-contract
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax-gpu-runtime-check/references/execution-contract.md#L1-L19
- key: driver-contract
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-driver-install/references/contracts.md#L48-L72
- key: driver-checks
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-driver-install/scripts/run_gpu_install.py#L66-L83
- key: driver-pkg
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-driver-install/scripts/run_gpu_install.py#L729-L738
- key: driver-verify
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-driver-install/scripts/run_gpu_install.py#L887-L912
- key: driver-vbios
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-driver-install/scripts/run_gpu_install.py#L553-L610
- key: driver-firmware
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/gpu-driver-install/scripts/run_gpu_install.py#L914-L999
- key: smi-trouble
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/troubleshooting.md#L9-L45
- key: mxvs-install
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mxvs/references/command-matrix.md#L35-L46
- key: nic-contract
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/nic-driver-install/references/contracts.md#L24-L60
- key: nic-verify
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/nic-driver-install/scripts/run_nic_install.py#L555-L631
- key: nic-apt
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/nic-driver-install/scripts/run_nic_install.py#L717-L740
aliases:
- maca-sdk-driver-install-layout
- MACA SDK 安装布局
- mxdriver 安装布局
- /opt/maca 只读探针
- VBIOS 模型优先级
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: sdk-layout-probes
  kind: code
  section: MACA SDK 布局与只读探针（/opt/maca）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - sdk-contract
  - sdk-install
  - sdk-verify
  locator: metax_atomic_skills/skills/mxmaca-sdk-check/references/execution-contract.md#L1-L24
  note: SDK 树根为 /opt/maca。硬检查 MACA-01 ls -la /opt/maca、MACA-03 ls -la /opt/maca/bin、MACA-05 /opt/maca/bin/macainfo（或工具发现解析出的绝对路径）；确定缺失/失败 FAIL，命令缺失 exit 127 返回 WARN + WARN_EXECUTION_GAP。软检查（缺失只 WARN）：/opt/maca/Version.txt、/opt/maca/samples、固定 PATH 下解析 macainfo、mxcc 版本、$MACA_PATH、$LD_LIBRARY_PATH、dpkg -l | grep -E "libelf1|libnuma1"、/opt/maca/samples/0_Introduction/vectorAdd、/opt/maca/wheel、/opt/maca/tools。源安装脚本把 SDK 包视为 maca-sdk-* 目录内的 ./mxmaca-sdk-install.sh，安装后校验 /opt/maca/bin/macainfo 可执行且 /opt/maca/Version.txt 存在（两项都通过才算 PASS）。只读契约禁止 SDK/软件包安装卸载、apt install、dpkg -i、写 ~/.bashrc 或 /etc/profile。
- id: driver-packages-paths
  kind: code
  section: 驱动安装包、内核模块与就绪检查（/opt/mxdriver）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - driver-pkg
  - driver-checks
  - runtime-contract
  - smi-trouble
  locator: metax_atomic_skills/skills/gpu-driver-install/scripts/run_gpu_install.py#L729-L738
  note: 驱动包格式：*.run 直接用包内安装器（源命令形如 sudo -n ./<driver>.run -- -f）；*.tar.xz 解包到同名目录后在其中找第一个 *.run，找不到退出 66；其它后缀报 UNSUPPORTED_DRIVER_FORMAT。驱动路径：/opt/mxdriver/bin/mx-smi（通常已在 PATH，容器内也需 /opt/mxdriver），/opt/mxdriver/kernel_module 与 modinfo metax 用于核对内核模块；mxvs 手册示例检查 /lib/modules/<kernel>/extra/metax.ko 是否存在（示例内核版本 5.4.0-xxx-generic）。mx-smi troubleshooting 的检查路径：/opt/mxdriver/bin/mx-smi、/sys/module/metax、lsmod | grep -i metax、lspci | grep -i metax。安装/卸载/刷写属写操作，本卡只记录布局与风险；SSH/EULA/重试流程不在本卡范围。
- id: driver-readiness-checks
  kind: code
  section: 设备节点与驱动就绪校验命令
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - runtime-contract
  - driver-checks
  - driver-verify
  - driver-contract
  - smi-trouble
  - mxvs-install
  locator: metax_atomic_skills/skills/metax-gpu-runtime-check/references/execution-contract.md#L3-L19
  note: 运行时硬检查：GPU-DRV-04 lspci | grep 9999；GPU-DRV-05 lsmod | grep metax；GPU-DRV-06 mx-smi -L；确定未命中和执行失败 FAIL，工具缺失 127 为 WARN + WARN_EXECUTION_GAP。软观测：uname -m/-r、lsb_release -a 或 /etc/os-release、mx-smi、mx-smi -v、modinfo metax、ls -la /opt/mxdriver、ls -la /opt/mxdriver/kernel_module；缺失只 WARN。GPU-DRV-14 优先复用 mx-smi 列表，不可用时允许 lspci | grep 9999 fallback 但必须标低置信度且不覆盖 GPU-DRV-06。驱动安装后校验：GPU-VERIFY-01 /usr/sbin/lsmod | grep metax、02 lspci | grep 9999、03 /usr/bin/mx-smi（退出码 0 与 26 均可接受）、04 ls -la /dev/mxcd*、05 ls -la /dev/dri/；前三项为硬门禁，后两项为软门禁仅 WARN。运行时契约禁止驱动安装卸载、modprobe、rmmod、reboot、systemctl restart、软件包安装与固件升级/flash。
- id: vbios-selection-rules
  kind: code
  section: VBIOS 固件包格式与模型优先级
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - driver-vbios
  - driver-checks
  - driver-firmware
  - driver-contract
  locator: metax_atomic_skills/skills/gpu-driver-install/scripts/run_gpu_install.py#L553-L610
  note: VBIOS 目录模板 /lib/firmware/metax/mx<小写型号>/，候选为 *.bin；型号从 /usr/bin/mx-smi 文本解析：BIOS Version 匹配 ([0-9]+(\.[0-9]+)+)，GPU 型号匹配 MetaX <Model> 且必须位于白名单 N100/N260/N300/C500/C550/C500X/C588/C600/G100/X206/X301/X302，解析前排除 System Management Interface Log 标题行；同次解析到多个白名单型号或不在白名单直接 FAIL。候选文件名前缀必须为 mxvbios-<当前 BIOS 主版本>.，排除 -VF；模型优先级映射 C500→[C500,C500X]、C550→[C550]、C588→[C588]；同型号先选非 ATS 的 -<MODEL>.BIN，再选 -<MODEL>-ATS.BIN，按字典序取最后一个；无候选 FAIL。固件包为 dpkg 包（源流程 sudo -n dpkg -i <mxfw_filename>）；源刷写命令固定 sudo -n /usr/bin/mx-smi -u <selected_vbios>，刷写成功后重启并回连；源脚本以 flash_exit_code==0 作为 verify_ok，不再做刷写后的二次 mx-smi 版本验证。刷写/安装均属不可逆写操作，本卡只记规则与风险。
- id: nic-ofed-check
  kind: code
  section: NIC/OFED 就绪校验与冲突边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - nic-contract
  - nic-verify
  - nic-apt
  locator: metax_atomic_skills/skills/nic-driver-install/scripts/run_nic_install.py#L555-L631
  note: NIC 就绪校验：sudo /etc/init.d/openibd status 返回 0 与 test -d /dev/infiniband && ls -A /dev/infiniband 非空两项同时满足才 already_installed=true；源契约另写“NIC 验证命令固定为 sudo /etc/init.d/openibd restart”并要求 /dev/infiniband 为硬验收项，与脚本实际使用 status 不一致（待核实，重启属写操作）。预卸载栈（脚本内部步骤）含从 /opt/maca/Version.txt 提取版本、/opt/maca-<version>/bin/mxmaca-sdk-install.sh -U、回退 /opt/maca/bin/mxmaca-sdk-install.sh -U、rmmod metax/mxgvm、dpkg -r metax-linux mxgvm mxfw mxsmt、dpkg --configure -a、/etc/init.d/openibd stop ib_uverbs、apt-get remove mlnx-ofed-* rdma-core、OFED uninstall.sh；这些是写操作，仅记录边界。Kylin 主机或 maca/metax 与 OFED 依赖冲突在源契约中进入 MANUAL_REQUIRED + BLOCKED。
- id: install-layout-boundary
  kind: doc
  section: 失败/反例与证据边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - sdk-contract
  - runtime-contract
  - driver-contract
  - smi-trouble
  locator: metax_atomic_skills/skills/metax-gpu-runtime-check/references/execution-contract.md#L17-L19
  note: 常见反例：只查 /opt/maca 目录存在就判 SDK 就绪（还必须 macainfo 与 Version.txt）；把 lspci fallback 当 mx-smi 可用（fallback 只标低置信度）；用 /dev/mxcd* 缺失单独判驱动失败（源实现为 WARN 软门禁）；把旧内核版本示例 5.4.0-xxx-generic 当作固定版本要求；忽略 VBIOS 版本跨越或混用不同主版本。来源为本地只读工作区的 contracts/scripts/手册；未执行安装/刷写/重启，路径与默认值可能随 SDK/驱动版本变化；平台登记 c500/c550，源白名单中的 C588/C600 等型号仅作选择规则列举，不外推为支持结论。
---

# MACA SDK 与驱动安装布局、设备节点与就绪校验清单

## 核心结论：两条安装树与就绪判据

- **MACA SDK 树**：根 `/opt/maca`，由 `Version.txt`、`bin/macainfo`、`bin/mxcc`、`samples/0_Introduction/vectorAdd`、`wheel`、`tools` 等组成；就绪判据不是“目录存在”这么简单，硬检查要求 `/opt/maca`、`/opt/maca/bin` 与 `macainfo` 可用。
- **驱动树**：`/opt/mxdriver`（含 `bin/mx-smi`、`kernel_module`），内核模块经 `lsmod | grep metax`、`modinfo metax`、`/sys/module/metax` 观察，PCI 识别用 `lspci | grep 9999`，设备节点 `/dev/mxcd*` 与 `/dev/dri/` 为软门禁。
- 本卡只做**布局、只读探针、包格式与选择规则**；安装、卸载、刷写、重启等写操作只记风险与门禁，不提供执行步骤。SSH/EULA/重试流程不在本卡范围。
- 来源为本地只读工作区文件。
- 若要把设备节点/驱动就绪状态用于容器运行，见 [MetaX GPU 容器设备注入](../../../kernel/shared/guides/maca-container-device-injection.md)；若需查设备字段或故障，见 [mx-smi 命令参考](mx-smi-command-reference.md)；压测前宿主机性能设置见 [宿主机性能预设与功耗包络](server-perf-env-and-power-envelope.md)。

## MACA SDK 布局与只读探针（/opt/maca）

### 只读探针清单

| 级别 | Check | 命令 | 判定 |
|---|---|---|---|
| 硬 | MACA-01 | `ls -la /opt/maca` | 确定缺失/失败 FAIL；命令 127 → WARN + `WARN_EXECUTION_GAP` |
| 硬 | MACA-03 | `ls -la /opt/maca/bin` | 同上 |
| 硬 | MACA-05 | `/opt/maca/bin/macainfo`（或工具发现绝对路径） | 同上 |
| 软 | MACA-02 | `cat /opt/maca/Version.txt` | 缺失只 WARN |
| 软 | MACA-04 | `ls -la /opt/maca/samples` | 缺失只 WARN |
| 软 | MACA-06 | 固定 PATH 下解析 `macainfo` | 缺失只 WARN |
| 软 | MACA-07 | 解析并执行 `mxcc` 版本命令 | 缺失只 WARN |
| 软 | MACA-08 | `echo "$MACA_PATH"` | 缺失只 WARN |
| 软 | MACA-09 | `echo "$LD_LIBRARY_PATH"` | 缺失只 WARN |
| 软 | MACA-10 | `dpkg -l \| grep -E "libelf1\|libnuma1"` | 缺失只 WARN |
| 软 | MACA-11 | `ls -la /opt/maca/samples/0_Introduction/vectorAdd` | 缺失只 WARN |
| 软 | MACA-12 | `ls -la /opt/maca/wheel` | 缺失只 WARN |
| 软 | MACA-13 | `ls -la /opt/maca/tools` | 缺失只 WARN |

- 源安装脚本的包格式事实：SDK 包解包为 `maca-sdk-*` 顶层目录，内含 `./mxmaca-sdk-install.sh`；安装后校验固定检查两项：`/opt/maca/bin/macainfo >/dev/null 2>&1` 返回 0 且 `/opt/maca/Version.txt` 存在，任一失败记 `VERIFY_FAILED`。
- 只读契约明确禁止：SDK/软件包安装卸载、`apt install`、`dpkg -i`、写入 `~/.bashrc` / `/etc/profile` 或其他持久化环境文件。

## 驱动安装包、内核模块与就绪检查（/opt/mxdriver）

### 安装包格式与路径事实（只记格式与风险）

| 包后缀 | 源脚本处理事实 | 风险/注意 |
|---|---|---|
| `.run` | 在远端资源目录内对 `.run` 赋可执行并带 `-- -f` 参数调用安装器 | 写操作，需授权/维护窗口，本卡不提供步骤 |
| `.tar.xz` | 解包到同名目录，查找第一个 `*.run`；找不到退出 66；找到后同 `.run` | 解包失败/包内无 `.run` 是常见失败 |
| 其它后缀 | 返回 `UNSUPPORTED_DRIVER_FORMAT` | 不支持 |

- 驱动路径与探针：
  - `/opt/mxdriver/bin/mx-smi`（通常已在 PATH；容器内同样需要 `/opt/mxdriver` 与设备节点）
  - `/opt/mxdriver/kernel_module`（`ls -la` 软观测）
  - `modinfo metax`、`lsmod | grep metax`、`ls /sys/module/metax`、`lspci | grep 9999`
  - mxvs 手册示例用 `/lib/modules/<kernel>/extra/metax.ko` 确认内核模块存在（源示例内核为 `5.4.0-xxx-generic`，不是固定要求）
  - 源码中安装后还会做重启回连与 180 秒等待；这属于写操作流程，本卡只记录其为耗时/中断风险点，不写执行步骤。

## 设备节点与驱动就绪校验命令

### 运行时只读契约（GPU-DRV）

```bash
lspci | grep 9999            # GPU-DRV-04（硬）
lsmod | grep metax           # GPU-DRV-05（硬）
mx-smi -L                    # GPU-DRV-06（硬，解析后的绝对路径或 PATH）
uname -m; uname -r
cat /etc/os-release
mx-smi; mx-smi -v
modinfo metax
ls -la /opt/mxdriver; ls -la /opt/mxdriver/kernel_module
ls /dev/mxcd*; ls -la /dev/dri/
```

- 三项硬检查确定未命中或执行失败为 FAIL；工具本身缺失（exit 127）为 WARN + `WARN_EXECUTION_GAP`；软观测缺失只 WARN，不覆盖硬检查失败。
- `GPU-DRV-14` 优先复用 `mx-smi -L`；不可用时允许 `lspci | grep 9999` fallback，必须标记低置信度，且不得覆盖 `GPU-DRV-06` 的 WARN/FAIL。
- 禁止项（运行时契约）：驱动安装/卸载、`modprobe`、`rmmod`、`reboot`、`systemctl restart`、软件包安装、任何固件升级或 flash 命令。

### 驱动安装后校验（GPU-VERIFY）

| Check | 命令 | 类型 |
|---|---|---|
| GPU-VERIFY-01 | `/usr/sbin/lsmod \| grep metax` | 硬 |
| GPU-VERIFY-02 | `lspci \| grep 9999` | 硬 |
| GPU-VERIFY-03 | `/usr/bin/mx-smi` | 硬（退出码 0 与 26 均可接受） |
| GPU-VERIFY-04 | `ls -la /dev/mxcd*` | 软（WARN） |
| GPU-VERIFY-05 | `ls -la /dev/dri/` | 软（WARN） |

- 硬检查任一失败会导致驱动验证失败；`/dev/mxcd*` 或 `/dev/dri/` 缺失仅记录 WARN，不单独触发失败。这是排查时容易误判的点：节点缺失应继续看硬门禁与驱动加载，而不是直接等同安装失败。

## VBIOS 固件包格式与模型优先级

> 以下只提炼源契约/脚本的包格式、选择规则与风险，不是刷写或卸载步骤；VBIOS 刷写、驱动/NIC 安装卸载、重启和依赖修复均属写操作或不可逆操作，禁止按本卡在业务机上直接执行。

源契约与脚本的文件选择规则（仅记录规则；刷写是不可逆高危动作）：

1. **解析来源**：对 `/usr/bin/mx-smi` 文本解析 `BIOS Version`（正则 `([0-9]+(\.[0-9]+)+)`）与 `MetaX <Model>`；解析前排除包含 `System Management Interface Log` 的标题行，避免把标题中的词误当型号。
2. **型号白名单**：`N100`、`N260`、`N300`、`C500`、`C550`、`C500X`、`C588`、`C600`、`G100`、`X206`、`X301`、`X302`；同次解析到多个白名单型号直接失败；不在白名单直接失败；解析不到 BIOS Version 或 GPU 型号也失败。
3. **目录与文件格式**：目录 `/lib/firmware/metax/mx<gpu_model 小写>/`，候选为 `*.bin`；文件名必须以 `mxvbios-<当前 BIOS 主版本>.` 开头（主版本不一致直接排除），并排除文件名含 `-VF` 的候选。
4. **模型优先级**：`C500 → [C500, C500X]`、`C550 → [C550]`、`C588 → [C588]`；在同一模型内优先非 ATS 的 `-<MODEL>.BIN`，其次 `-<MODEL>-ATS.BIN`，按字典序排序取最后一个；无匹配 FAIL。
5. **固件包与刷写**：固件包为 dpkg 包（源流程调用 `sudo -n dpkg -i <mxfw_filename>`）；VBIOS 写命令源固定为 `sudo -n /usr/bin/mx-smi -u <selected_vbios>`，之后重启并等待回连；源脚本将 `flash_exit_code == 0` 直接视为 `verify_ok`，不再做刷写后二次版本验证（如需版本确认应另行只读核对 `mx-smi --show-version/--show-vbios`）。
6. **风险**：刷写属不可逆/业务中断操作；源契约还要求记录命中的原始型号行 `parsed_gpu_model_line` 用于审计。本卡不提供刷写步骤。

## NIC/OFED 就绪校验与冲突边界

- 源脚本的 NIC 就绪判定（只读事实）：`sudo /etc/init.d/openibd status` 返回 0 且 `test -d /dev/infiniband && ls -A /dev/infiniband` 成功（目录存在且非空），两者都满足才 `already_installed=true`。
- **源不一致**：NIC 契约文字写“NIC 验证命令固定为 `sudo /etc/init.d/openibd restart`，同时仍要求 `/dev/infiniband` 为硬验收项”，而脚本实际使用 `openibd status`；`restart` 属写操作、会中断在用连接，待核实/统一。
- 源预卸载栈（写操作，仅记边界）：从 `/opt/maca/Version.txt` 提取版本并调用 `/opt/maca-<version>/bin/mxmaca-sdk-install.sh -U`（失败回退 `/opt/maca/bin/mxmaca-sdk-install.sh -U`）、`rmmod metax`/`mxgvm`、`dpkg -r metax-linux mxgvm mxfw mxsmt`、`dpkg --configure -a`、`/etc/init.d/openibd stop ib_uverbs`、`apt-get remove --purge mlnx-ofed-* rdma-core`、OFED `uninstall.sh`。
- 依赖修复命令（源脚本）：`sudo -n apt-get install -y -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold dh-autoreconf make bzip2 quilt gcc debhelper pkg-config`，失败分类后仅临时性失败重试 1 次。
- Kylin 主机或 maca/metax 与 OFED 依赖冲突，源契约进入 `MANUAL_REQUIRED + BLOCKED`；NIC 驱动安装成功标准仍要求 `/dev/infiniband`。

## 失败/反例与证据边界

- **反例 1（目录即就绪）**：只看 `/opt/maca` 存在就判 SDK 就绪是错的；硬检查还要求 `/opt/maca/bin` 与 `macainfo`，且安装后校验要求 `Version.txt` 存在。
- **反例 2（lspci 当 mx-smi）**：`lspci | grep 9999` 只能作为低置信度 fallback，不能覆盖 `mx-smi -L` 失败或缺失的 WARN/FAIL。
- **反例 3（节点缺失即驱动失败）**：`/dev/mxcd*`、`/dev/dri/` 在源实现里是软门禁 WARN，不单独判失败；硬门禁是 lsmod/lspci/mx-smi。
- **反例 4（示例版本当要求）**：`/lib/modules/5.4.0-xxx-generic/extra/metax.ko` 只是 mxvs 手册示例路径，不能写成固定内核版本要求。
- **反例 5（VBIOS 选择）**：忽略 `-VF` 排除、忽略 BIOS 主版本前缀、或混用不同型号优先级都会选错镜像；源脚本对多型号/非法型号直接失败。
- **证据边界**：全部来自 contracts/scripts/手册的静态文本（`manifest.tsv` 记录 SHA-256/行数）；未在 C500/C550 主机执行安装、刷写、重启或 NIC 卸载；路径/文件名规则可能随 SDK/驱动版本变化。平台登记 c500/c550，源白名单中的 C588/C600/X 系列仅作为规则列举，不代表本卡支持矩阵。

## 相关卡与参考

- 要核对平台硬件背景或编译目标，跳到 [C500 硬件画像](c500.md)、[C550 产品画像](c550.md) 与 [MACA 编译目标](compiler-targets.md)。
- 要在宿主机/容器里查设备字段、日志或运行诊断，分别跳到 [mx-smi 命令参考](mx-smi-command-reference.md)、[mx-report 命令参考](mx-report-command-reference.md)、[mxvs 验收测试套件命令面](mxvs-acceptance-test-suite.md)；容器设备与权限边界见 [MetaX GPU 容器设备注入](../../../kernel/shared/guides/maca-container-device-injection.md)。
- 要对宿主做性能预设、NIC 观测或 K8s driver/MACA 生命周期管理，跳到 [宿主机性能预设与功耗包络](server-perf-env-and-power-envelope.md)、[NIC/RDMA 只读观测](network-rdma-observation-checks.md) 与 [MetaX K8s driver 与 MACA 生命周期](../../maca/guides/metax-k8s-driver-and-maca-lifecycle.md)。
- 来源清单：`sources/evidence/agent4kernel-ops/manifest.tsv`。
