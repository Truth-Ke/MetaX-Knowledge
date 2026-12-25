---
type: Guide
title: mx-smi 命令参考：查询族、输出字段语义、写操作风险分层与固件回滚
description: 汇总 mx-smi 的只读查询族（-L/-i 选择器、--show-memory 的 vis_vram/vram/xtt、--show-clock/-dpm/-clk-tr、dmon、topo -d/-t/-m/-n、mxlk、ras/ecc/event、--show-unavailable-reason）、配置变更命令与风险分层、高危复位/刷写边界与固件升级回滚流程、常见故障排查锚点（lsmod metax、lspci 9999、/opt/mxdriver），并附 vram 预检/TP 整除性检查的字段解析规则。
tags:
- task.lookup
- task.debugging
- topic.tooling
- topic.hardware
- topic.runtime
- task.validation
- topic.memory
- topic.parallelism
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: smi-commands
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/mx-smi-commands.md#L1-L175
- key: smi-source
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/source-v1.md#L18-L310
- key: smi-trouble
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/troubleshooting.md#L1-L77
- key: smi-fw
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/firmware-upgrade-runbook.md#L1-L93
- key: smi-catalog
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax-gpu-smi-tool/scripts/command_catalog.py#L1-L52
- key: smi-read-policy
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/scripts/mx_smi.py#L1-L104
- key: smi-write-actions
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/scripts/mx_smi.py#L115-L250
- key: smi-apply
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/scripts/mx_smi.py#L303-L470
- key: smi-doctor
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/scripts/mx_smi.py#L473-L577
- key: smi-exec
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/metax-gpu-smi-tool/references/execution.md#L1-L13
- key: env-parse
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-performance-env-check/scripts/mx_env_chk.py#L608-L747
- key: vram-skill
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/vram-capacity-check/SKILL.md#L71-L155
- key: vram-ref
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/vram-capacity-check/references/vram-capacity-check.md#L1-L60
- key: vram-parse
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/vram-capacity-check/scripts/run_vram_capacity_check.py#L59-L120
- key: vram-decide
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/vram-capacity-check/scripts/run_vram_capacity_check.py#L123-L260
- key: tp-skill
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/tensor-parallel-divisibility-check/SKILL.md#L1-L86
- key: tp-ref
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/tensor-parallel-divisibility-check/references/tp-divisibility.md#L1-L41
- key: tp-script
  role: implementation
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/tensor-parallel-divisibility-check/scripts/tp_divisibility.py#L12-L75
aliases:
- mx-smi 命令参考
- mx-smi command reference
- mx-smi 只读查询与风险分层
- mx-smi 固件回滚风险
- vram capacity precheck mx-smi
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: smi-risk-layers
  kind: doc
  section: 核心结论与风险分层
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - smi-commands
  - smi-source
  - smi-fw
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/mx-smi-commands.md#L1-L13
  note: mx-smi 安装路径为 /opt/mxdriver/bin/mx-smi（通常已在 PATH）；源文件按风险分三层：只读（直接查询）、配置变更（改变设备状态，需说明影响与维护窗口并二次确认）、不可逆/高危（Warm reset/FLR/VBIOS 刷写，业务中断或不可恢复，必须走固件升级固定流程）。同一命令在不同驱动版本参数可能不同，执行前用 mx-smi -h 或 mx-smi <子命令> -h 核对。
- id: smi-read-families
  kind: doc
  section: 只读查询族：设备、显存、时钟与错误
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - smi-commands
  - smi-source
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/mx-smi-commands.md#L16-L88
  note: 只读族包括：-L 设备列表、-i 选择器（0 索引/GPU-xxx 序列号/UUID/PCI BDF 0000:03:00.0/组合 0,1,5、0-2、0-4,6/all）；温度/功耗（--show-temperature、--show-board-power、--show-pmbus-power、--show-power-mode、--show-persistence-mode；--show-board-power-limit 仅 C600/X302）；性能/时钟（--show-usage、--show-core-usage、--show-clock、--show-clocks all、--show-dpm cur|all、--show-dpm-max、--show-clk-tr）；显存（--show-memory 的 vis_vram 为 CPU 可访问设备内存、vram 为设备内存、xtt 为设备可访问主机内存）；PCIe/带宽（--show-pcie、--show-pcie-bandwidth、--show-hbm-bandwidth）；版本/硬件/进程/错误（--show-version、--show-vbios、--show-hwinfo、--show-eeprom、--show-sn、--show-sysinfo、--show-process、--show-event aer_ue|aer_ce|synfld|dbe|mmio|all、--count-ecc、--show-unavailable-reason、ras --show-count/--show-status -i 0、misc --show-board-type/--show-critical-event/--show-mmio-state）；dmon 实时监控（--show-temperature/--show-board-power/--show-usage/--show-memory/--total-memory/--show-index/--show-render/--show-pcie-bandwidth/--show-hbm-bandwidth）。
- id: smi-doc-parsing
  kind: code
  section: 只读查询族：设备、显存、时钟与错误
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - env-parse
  locator: metax_atomic_skills/skills/mx-performance-env-check/scripts/mx_env_chk.py#L608-L747
  note: '源脚本消费 mx-smi 文本的稳定锚点：--show-power-mode 输出以 GPU#<id> <Model> <BDF> 行开头，下一段以 mode : <Normal|High> 给电源模式；--show-pcie 输出含 Current Speed/Current Width/Max Speed/Max Width 行，按 GPU# 行归属到各 GPU 的 BDF。缺少 mx-smi 或解析为空时源脚本把信息缺失视为不阻塞（见 server-perf 卡），不要把空输出当成健康。'
- id: smi-topo-subsystems
  kind: doc
  section: 拓扑、MetaXLink、虚拟化与型号专属子命令
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - smi-commands
  - smi-source
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/mx-smi-commands.md#L90-L148
  note: 拓扑 topo -d/-t/-m/-n；MetaXLink mxlk --show/--show-peer/--show-state/--show-traffic-stat/--show-aer（--set-state {0|1} 为写操作）；虚拟机 vm --show-vf（--enable-vf n/--disable-vf 为写操作）；sGPU 仅 C500（sgpu、--show-mode/--show-usage/--show-memory/--show-remain；--enable/--disable/--create/--set/--remove/--set-timeslice/--set-sched-class 为写操作）；光模块 om 仅 C500X（--show-status/--show-info/--show-rx-status）；eth 仅 C600（--show-bandwidth/--show-usage/--show-mac-addr/--show-ras-count/--show-status）；Firmware 日志 IP 列表 C500 为 smp0,smp1,ccx0,ccx1,ccx2,xcore，C600 为 smp0,smp1,xcore,eth。
- id: smi-output-container
  kind: doc
  section: 输出选项、JSON/CSV 与容器内执行
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - smi-commands
  - smi-source
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/mx-smi-commands.md#L99-L112
  note: 输出选项：-j 输出 JSON（source-v1 记作 -j/--json，两处文档对长选项写法不完全一致，待核实，优先查本机 -h）；-o <file> 导出 CSV（示例 --show-memory -o memory.csv）；-l <ms> 循环间隔、-c <n> 采样次数、-t <s> 超时。容器内只读示例：docker exec <容器名> mx-smi -L、mx-smi -i 0 --show-memory、mx-smi dmon --show-temperature -l 1000；需容器内可见 mx-smi 与设备节点。
- id: smi-write-wrapper
  kind: code
  section: 配置变更与写操作：只记风险与白名单边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - smi-read-policy
  - smi-write-actions
  - smi-apply
  - smi-exec
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/scripts/mx_smi.py#L1-L104
  note: 源封装 scripts/mx_smi.py 设计为白名单：只读查询 READ_METRICS；写操作 WRITE_ACTIONS 分 risk=config（power-mode/persistence-mode/ecc-state/op-mode/dpm-max/board-power-limit/fw-loglevel/gpu-enable/gpu-disable/mxlk-state/vm-enable-vf/vm-disable-vf/sgpu-enable/sgpu-disable/clear-pcie-event/dump-vbios）与 risk=irreversible（reset/flr/firmware-upgrade/firmware-force）；参数校验 choices/regex/file 存在性，索引拒绝 ; | & ` $ > < 空格与换行并匹配 ^[A-Za-z0-9][A-Za-z0-9_,.:\-]*$；apply 缺 --operator 报错，缺 --confirm CONFIRM 默认只打印目标设备/影响/命令并返回 3；--dry-run 返回 0；backup 生成 JSON+LOG 快照，verify 对比变更前后输出；doctor 检查 euid、mx-smi 路径、mx-smi -L（15s）与 /sys/module/metax、mx_driver。execution.md 约定默认仅规划、execute=true 才观测、拒绝 reset、主机与容器分别观察、未知输出格式返回 GPU_QUERY_FAILED。
- id: smi-firmware-flow
  kind: doc
  section: 固件/VBIOS 备份、二次确认与回滚（高危）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - smi-fw
  - smi-commands
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/firmware-upgrade-runbook.md#L1-L93
  note: 高危动作仅记风险与门禁：Warm reset（mx-smi -i 0 -r）、FLR（-i 0 --flr）、导出 VBIOS（--dump-vbios <file> -i 0）、全设备刷写（-u <vbios.bin>）、指定设备强制刷写（-U <vbios.bin> -i 0）。源 runbook 强制前置：变更授权与维护窗口、用 -L 确认目标设备且禁止用 all 误刷、--show-version/--show-vbios 记录当前版本、目标固件型号匹配且校验哈希、doctor 确认驱动加载、供电稳定/停机/记录操作者；强制先备份状态快照并导出 VBIOS 到设备之外；必须向人工展示目标设备/当前版本/目标版本/文件哈希/影响/回滚镜像并取得显式 CONFIRM；升级后回读版本、比对快照、确认设备枚举与不可用原因。回滚风险：报错但设备可用时用备份镜像回写并回读；设备不可用或无法枚举时冷重启/查 BIOS/联系支持；断电或刷写中断禁止反复上电；回滚本身同样是不可逆高危操作需再次确认。卡片不提供执行步骤。
- id: smi-troubleshooting
  kind: doc
  section: 故障排查锚点与常见反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - smi-trouble
  - smi-catalog
  - smi-doctor
  - smi-exec
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/troubleshooting.md#L1-L77
  note: 排查锚点：command not found 查 /opt/mxdriver/bin/mx-smi、PATH、MX_SMI_BIN、可执行位；权限不足通常只影响写/复位/固件（查询一般普通用户可做），容器需 /opt/mxdriver 与设备节点；设备不存在查 lsmod | grep -i metax、ls /sys/module/metax、lspci | grep -i metax、--show-unavailable-reason 与 BIOS 插槽/供电；版本不兼容用 --show-version 核对并依赖已备份 VBIOS 回滚；device busy 查 --show-process；段错误查 ldd 与 dmesg tail；空输出先核对索引与型号专属子命令（--show-board-power-limit 仅 C600/X302、om 仅 C500X、eth 仅 C600）。command_catalog.py 提供 list_gpus/summary/version/temperature/usage/memory/topology/process/ecc 的只读命令目录；write apply 返回 3 是预期安全拦截。
- id: smi-vram-precheck
  kind: code
  section: 显存预检：mx-smi --show-memory 字段解析
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - vram-skill
  - vram-ref
  - vram-parse
  - vram-decide
  locator: metax_atomic_skills/skills/vram-capacity-check/references/vram-capacity-check.md#L1-L60
  note: vram-capacity-check 输入环境变量 MODEL_ID、MODEL_DIR、SERVING_BACKEND（vllm/sglang）、TENSOR_PARALLEL_SIZE、SGLANG_MEM_FRACTION（默认 1.0）。权重估算优先统计 MODEL_DIR 下 *.safetensors/*.bin/*.pt/*.pth 字节换算 GiB（precision=weight_file_size）；无权重文件时从 MODEL_ID+目录名正则 (?i)(\d+(?:\.\d+)?)\s*b 提取参数量，按 params_b*2.0*1.2（FP16×1.2 开销）估算（precision=param_count_estimate）；都失败 NEEDS_AGENT。解析 mx-smi --show-memory：按 GPU[#\s:]*\d+ 行分卡，只识别 ^vram free/total/used（忽略 vis_vram/xtt），单位 KiB/Kib/KB/MiB/Mib/MB/GiB/Gib/GB 折 GiB（KiB/KB 除以 1024^2，MiB/MB 除以 1024）；可用显存优先 vram free，否则 vram total-vram used（仅 total>used）。预算取前 min(tp,卡数) 卡中的最小可用显存；仅 sglang 且 0<fraction<=1 时乘以 mem_fraction；weight_ratio=(weight/tp)/budget（budget<=0 为 inf）；>1.0 FAIL（退出码 2）、>=0.85 WARN（退出码 0）、否则 PASS（0）；解析/输入问题统一 NEEDS_AGENT（退出码 2），不等同显存不够。
- id: smi-tp-divisibility
  kind: code
  section: TP 整除性检查
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - tp-skill
  - tp-ref
  - tp-script
  locator: metax_atomic_skills/skills/tensor-parallel-divisibility-check/references/tp-divisibility.md#L1-L41
  note: tensor-parallel-divisibility-check 对 config.json 的四个维度键 num_attention_heads、num_key_value_heads、intermediate_size、moe_intermediate_size 要求被 TP 整除，不能整除产生 hard_failures（code=TP_NOT_DIVISIBLE，passed=false）；vocab_size 不能整除仅产生 warnings（VOCAB_NOT_DIVISIBLE），不影响 passed。缺失键跳过判定；四键与 vocab_size 全缺失或值非整数报 INVALID_CONFIG；tp<1 或非整数报 INVALID_TP；判定只读不改 config，不得在 config 中除以 TP；多模态模型需上层先取 text_config 再传入。
- id: smi-scope-boundary
  kind: doc
  section: 适用范围与证据边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - smi-source
  - smi-trouble
  - vram-skill
  locator: metax_atomic_skills/skills/metax_gpu_smi_tool/references/source-v1.md#L18-L310
  note: 本卡来源于本地只读工作区的厂商手册摘录、脚本与契约；非目标机实测。型号专属能力按源文件标注（--show-board-power-limit 仅 C600/X302、om 仅 C500X、eth 仅 C600、sgpu 仅 C500），不将单型号参数外推。源文件内部差异保留待核实：--show-process（mx-smi 手册）与 --show-all-process（mxvs/mx-diagease 手册）并存；-j 与 --json 长选项写法；vram-check SKILL 中 weight_precision 枚举字符串与脚本实际输出字符串/内部 1/2 编码不一致。本卡绑定的源文件未给出“显存<10%、util<5%、进程归属”等空闲卡判据，因此不提供空闲卡判定，也不据此推断设备空闲。
---

# mx-smi 命令参考：查询族、输出字段语义、写操作风险分层与固件回滚

## 核心结论与风险分层

- `mx-smi` 是 MetaX GPU 管理命令行工具，安装路径 `/opt/mxdriver/bin/mx-smi`（通常已在 `PATH`）。源文件按风险分三层：
  - **只读**：直接查询，无副作用。
  - **配置变更**：改变设备状态，需说明影响、建议维护窗口并二次确认。
  - **不可逆/高危**：Warm reset、FLR、VBIOS 刷写，触发业务中断或刷写固件，必须走固定流程 + 双确认 + 备份回滚。
- 同一条命令在不同驱动版本下参数可能不同；执行前用 `mx-smi -h` / `mx-smi <子命令> -h` 核对本机实际支持项。卡片内容来自本地只读工作区文件，不是目标机实测。
- 容器内执行边界见 [MetaX GPU 容器设备注入](../../../kernel/shared/guides/maca-container-device-injection.md)；多卡拓扑/验收阈值见 [多卡互联与验收阈值](interconnect-p2p-mccl.md)；持续监控指标见 [mx-exporter 指标](mx-exporter-metrics.md)。

## 只读查询族：设备、显存、时钟与错误

### 通用与设备选择

```bash
mx-smi -h          # 帮助
mx-smi -v          # 版本
mx-smi -j          # JSON 输出（与查询组合）
mx-smi -L          # 列出所有 GPU 及 ID
mx-smi -i 0        # 0-based 索引
mx-smi -i 0,1,2,3  # 多个 GPU
mx-smi -i all      # 所有 GPU
mx-smi             # 概要
```

`-i/--index` 支持：索引 `0`、序列号 `GPU-xxx`、UUID、PCI 地址 `0000:03:00.0`、组合 `0,1,5` / `0-2` / `0-4,6` / `all`。

### 温度、功耗、性能与时钟

```bash
mx-smi --show-temperature
mx-smi --show-board-power        # 板级电压/电流/功率
mx-smi --show-pmbus-power        # 芯片级电压/电流/功率
mx-smi --show-power-mode         # Normal/High
mx-smi --show-persistence-mode
mx-smi --show-board-power-limit  # 仅 C600/X302
mx-smi --show-usage
mx-smi --show-core-usage
mx-smi --show-clock               # 常用 IP 时钟（XCORE、MC 等）
mx-smi --show-clocks all
mx-smi --show-dpm cur
mx-smi --show-dpm all
mx-smi --show-dpm-max
mx-smi --show-clk-tr              # 降频原因
```

### 显存、PCIe、版本与错误

```bash
mx-smi --show-memory              # 字段：vis_vram / vram / xtt
mx-smi --show-pcie
mx-smi --show-pcie-bandwidth      # MB/s
mx-smi --show-hbm-bandwidth       # MB/s
mx-smi --show-version             # MACA/BIOS/驱动/固件
mx-smi --show-vbios
mx-smi --show-hwinfo
mx-smi --show-eeprom
mx-smi --show-sn
mx-smi --show-sysinfo
mx-smi --show-process
mx-smi --show-event aer_ue        # 也可 aer_ce|synfld|dbe|mmio|all
mx-smi --count-ecc
mx-smi --show-unavailable-reason
mx-smi ras --show-count -i 0
mx-smi ras --show-status -i 0
mx-smi misc --show-board-type
mx-smi misc --show-critical-event
mx-smi misc --show-mmio-state
mx-smi dmon --show-temperature --show-board-power --show-usage -l 500
```

- `--show-memory` 三字段语义（源手册原文口径）：`vis_vram` = CPU 可访问设备内存；`vram` = 设备内存；`xtt` = 设备可访问的主机内存。
- `dmon` 还支持 `--show-memory`、`--total-memory`、`--show-index`、`--show-render`、`--show-pcie-bandwidth`、`--show-hbm-bandwidth`。
- 源脚本 `mx_env_chk.py` 解析 `--show-power-mode` 时按 `GPU#<id> <Model> <BDF>` 行取设备，再读 `mode : <Normal|High>`；解析 `--show-pcie` 时读 `Current Speed` / `Current Width` / `Max Speed` / `Max Width` 行。输出为空或 mx-smi 不可用时应视为信息缺失，不能当健康。

## 拓扑、MetaXLink、虚拟化与型号专属子命令

```bash
mx-smi topo -d                    # GPU 距离矩阵
mx-smi topo -t                    # 拓扑树
mx-smi topo -m                    # 通信矩阵（含 CPU 亲和）
mx-smi topo -n                    # GPU 与网卡矩阵
mx-smi mxlk --show                # MetaXLink 带宽/速率
mx-smi mxlk --show-peer           # 对端设备
mx-smi mxlk --show-state          # up/down
mx-smi mxlk --show-traffic-stat
mx-smi mxlk --show-aer
mx-smi vm --show-vf
mx-smi sgpu                       # 仅 C500
mx-smi om --show-status -i 0      # 仅 C500X
mx-smi eth --show-status          # 仅 C600
```

- sGPU（仅 C500）只读：`sgpu`、`--show-mode`、`--show-usage`、`--show-memory`、`--show-remain`。
- 光模块 `om` 仅 C500X：`--show-status`、`--show-info`、`--show-rx-status`；`eth` 仅 C600：`--show-bandwidth`、`--show-usage`、`--show-mac-addr`、`--show-ras-count`、`--show-status`。型号不符时返回空或报错属于正常，不是故障。
- Firmware 日志 IP 列表：C500 为 `smp0,smp1,ccx0,ccx1,ccx2,xcore`；C600 为 `smp0,smp1,xcore,eth`。

## 输出选项、JSON/CSV 与容器内执行

```bash
mx-smi --show-memory -o memory.csv
mx-smi -l 1000     # 每 1s 循环
mx-smi -c 10       # 采样 10 次
mx-smi -t 60       # 超时 60s
```

- 容器内只读示例（需容器内可见 mx-smi 与设备节点）：

```bash
docker exec <容器名> mx-smi -L
docker exec <容器名> mx-smi -i 0 --show-memory
docker exec <容器名> mx-smi dmon --show-temperature -l 1000
```

- 源文件写作 `-j`（mx-smi-commands）或 `-j, --json`（source-v1），长选项写法待用本机 `-h` 核实。
- `mx_smi.py` 的 `doctor` 会检查当前 euid、mx-smi 路径（PATH 或 `MX_SMI_BIN`）、运行 `mx-smi -L`（15s 超时）以及 `/sys/module/metax`、`/sys/module/mx_driver` 是否存在；失败返回 1。

## 配置变更与写操作：只记风险与白名单边界

> 以下只记录风险分层、校验门禁与失败语义，不提供写操作执行步骤；写操作会改变设备状态，必须维护窗口、说明影响并二次确认，复位/刷写需 root。

| 风险类别 | 源文件列出的动作族 | 源脚本校验/门禁要点 |
|---|---|---|
| 配置变更（`config`） | 电源模式、持久模式、ECC 开关、运维模式、DPM 上限、板卡功耗上限（仅 C600/X302）、固件日志级别、GPU 启用/禁用、MetaXLink 状态、VF 创建/移除、sGPU 启用/禁用、清除 PCIe 事件、导出 VBIOS | 白名单生成参数；枚举值/正则在脚本内固定（如模式 0/1、dpm-max `<ip>,<level>`、fw-loglevel level 1-5、功耗数字）；索引字符集限制；缺 `--operator` 报错；缺 `--confirm CONFIRM` 只打印计划并返回 3 |
| 不可逆/高危（`irreversible`） | Warm reset（`-i <id> -r`）、函数级复位 FLR（`-i <id> --flr`）、全设备 VBIOS 升级（`-u <file>`）、指定设备强制升级（`-i <id> -U <file>`） | 源 Skill/runbook 默认禁止自动执行；reset/FLR 触发业务中断，固件操作必须走 `firmware-upgrade-runbook.md` 固定流程与显式二次确认，并先备份/导出 VBIOS |

- `mx_smi.py apply` 缺 `--confirm CONFIRM` 返回 3 是**预期安全拦截**，不是故障；`--dry-run` 只打印计划返回 0。
- `mx_smi.py backup --output <dir>` 记录关键只读指标（list、version、hwinfo、vbios、dpm-max、power-mode、persistence-mode、ecc-state、op-mode、board-power-limit、fw-loglevel）到 `mx-smi-backup-<ts>.json/.log`；`verify --backup <json>` 采集同组指标并列出变化项。
- `metax-gpu-smi-tool` 的 `execution.md` 约定：默认仅规划，`execute=true` 才观察当前执行域；拒绝 reset；`minimum_count` 仅用于 list_gpus；主机与容器分别观察；未知输出格式返回 `GPU_QUERY_FAILED`，不把表头或提示文字当设备。
- 源脚本中写操作对非 root 仅给出权限提示；实际是否成功仍取决于权限，不能把封装返回 0 当作回读已校验。

## 固件/VBIOS 备份、二次确认与回滚（高危）

源 `firmware-upgrade-runbook.md` 是低自由度固定流程，任何固件升级/降级/强制刷写不得跳步；本卡只提炼门禁与风险：

- **前置门禁**：已获授权与维护窗口；用 `mx-smi -L` 确认目标设备并记录索引/序列号/UUID，禁止用 `all` 误刷；用 `--show-version`、`--show-vbios` 确认当前版本；目标固件与型号匹配且来源可信、校验哈希；驱动已加载且 `doctor` 通过；供电稳定、升级过程严禁断电/热插拔/并发业务；停止该卡进程并记录操作者。
- **备份强制**：先记录关键状态快照，并把当前 VBIOS 导出为回滚镜像保存到升级设备之外；后续回滚与回读都依赖这些备份。
- **人工二次确认强制**：必须展示目标设备、当前版本、目标版本、文件与 sha256、影响（设备将重启、业务中断、失败可能导致不可用）、回滚镜像路径，等待显式 `CONFIRM`；未确认禁止执行。单设备路径优先，全设备刷写风险最高、源流程强烈不建议。
- **升级后回读**：核对 `--show-version` / `--show-vbios` 生效、与备份快照比对、检查 `mx-smi -L` 与 `--show-unavailable-reason`。
- **失败/回滚风险**：
  - 升级报错但设备仍可用：保留日志，必要时用备份镜像回写并回读；回滚本身是不可逆高危操作，需再次二次确认。
  - 设备不可用/无法枚举：断电冷重启，确认 BIOS 是否识别，仍失败联系支持并提供 `-L`、`dmesg`、升级日志。
  - 升级后业务异常：先回滚固件，配置项问题用备份快照恢复。
  - 断电/刷写中断：禁止反复上电尝试，保持现场按官方恢复流程处理。

## 故障排查锚点与常见反例

| 现象 | 只读排查入口 | 注意 |
|---|---|---|
| `mx-smi: command not found` / 无输出 | `ls -l /opt/mxdriver/bin/mx-smi`、检查 `PATH` 与 `MX_SMI_BIN` | 先确认驱动已装；调整 PATH 或可执行位属环境变更，先核实来源与权限 |
| 权限不足 / `Permission denied` | 查询通常普通用户可做；写操作/复位/固件升级需 root；容器需特权/设备节点和 `/opt/mxdriver` | 不要绕过权限限制自动提权 |
| `mx-smi -L` 为空 / 找不到设备 | `lsmod \| grep -i metax`、`ls /sys/module/metax`、`lspci \| grep -i metax`、`mx-smi --show-unavailable-reason` | 检查 BIOS PCIe 插槽与供电 |
| 驱动/固件版本不兼容 | `mx-smi --show-version`；升级前 `--dump-vbios` 备份 | 按官方匹配版本，不混用大版本 |
| 设备忙 / 配置变更失败 | `mx-smi --show-process` | 维护窗口操作 |
| 直接段错误 | 核对 mx-smi 与驱动版本一致、`ldd /opt/mxdriver/bin/mx-smi`、`dmesg \| tail -100` | 记录现场提交支持 |
| 查询无数据/输出为空 | 核对索引与型号专属子命令 | `--show-board-power-limit` 仅 C600/X302、`om` 仅 C500X、`eth` 仅 C600 |
| 写操作被脚本拦截返回 3 | 缺 `--confirm CONFIRM` 或 `--operator` | 预期安全行为 |

- 命名差异反例：mx-smi 手册与 runbook 用 `mx-smi --show-process`，而 mxvs/mx-diagease 手册写 `mx-smi --show-all-process` 确认占用进程；源文件未给统一说明，实际应以本机 `-h` 为准（待核实）。
- `command_catalog.py` 只读目录覆盖 `list_gpus`/`summary`/`version`/`temperature`/`usage`/`memory`/`topology`/`process`/`ecc`；它只生成命令规划，不执行硬件验证。

## 显存预检：mx-smi --show-memory 字段解析

`vram-capacity-check` 的只读预检流程与硬编码阈值（源脚本）：

1. 输入（环境变量）：`MODEL_ID`、`MODEL_DIR`、`SERVING_BACKEND`（`vllm`/`sglang`）、`TENSOR_PARALLEL_SIZE`、`SGLANG_MEM_FRACTION`（默认 1.0）。
2. 权重估算：
   - `MODEL_DIR` 下递归统计 `*.safetensors` / `*.bin` / `*.pt` / `*.pth` 字节总和，`weight_vram_gb = weight_bytes / 1024^3`，`precision=weight_file_size`。
   - 无权重文件时从 `MODEL_ID + 目录名` 正则 `(?i)(\d+(?:\.\d+)?)\s*b` 提取 `params_b`，按 `params_b * 2.0 * 1.2`（FP16 权重 ×1.2 开销）估算，`precision=param_count_estimate`。
   - 都拿不到 → `NEEDS_AGENT` / `cannot_estimate_model_parameters`（不是显存不够）。
3. 解析 `mx-smi --show-memory` 文本（`parse_gpu_available`）：
   - 遇 `\bGPU[#\s:]*\d+\b` 行作为 GPU 边界并 flush 当前卡。
   - 只匹配行首 `^vram free`、`^vram total`、`^vram used`，单位支持 `KiB/Kib/KB/MiB/Mib/MB/GiB/Gib/GB`；`KiB/KB` 除以 `1024^2`，`MiB/MB` 除以 `1024`，`GiB/GB` 原值。
   - **忽略 `vis_vram` 与 `xtt`**；一张卡可用显存优先取 `vram free`，否则取 `vram total - vram used`（仅 `total > used`）；无法区分 GPU 时返回空列表 → `NEEDS_AGENT`。
   - 源 self-test 例子：`vram total 67108864 KB`、`vram used 65456184 KB` 得到约 1.57 GiB 可用；`vis_vram total/used`、`xtt total/used` 与 `System Memory Free` 都不参与。
4. 预算与判定：
   - `gpu_count_for_tp = min(tp, len(gpu_available))`；取前 `min(tp, 卡数)` 卡中的最小可用显存为 `per_gpu_available_gb`。
   - 仅当 `serving_backend == "sglang"` 且 `0 < sglang_mem_fraction <= 1` 时，预算 = 可用显存 × fraction；否则预算 = 整卡可用显存。
   - `per_gpu_weight_gb = weight_vram_gb / tp`；`weight_ratio = per_gpu_weight_gb / budget`（budget ≤ 0 时为 `inf`）。
   - `weight_ratio > 1.0` → `FAIL`（退出码 2，`weight_estimate_exceeds_available_vram`）；`>= 0.85` → `WARN`（退出码 0）；否则 `PASS`（退出码 0）。输入/环境不足（tp 非法、无法估算、mx-smi 失败、无法解析）统一 `NEEDS_AGENT`（退出码 2）。
- 反例：把 `vis_vram` 或 `xtt` 当显存容量会让预检严重偏乐观/偏悲观；只识别 `vram` 字段是源脚本的固定边界。
- 源文件口径差异：`SKILL.md` 写 `weight_precision` 枚举为 `weight_file_size`/`param_count_estimate`，脚本 stdout 直接打印 `MODEL_WEIGHT_PRECISION=<precision>`，而 `compute()` 内部 metrics 映射为 1/2；消费时以实际输出字段为准（待核实）。

## TP 整除性检查

`tensor-parallel-divisibility-check` 用于权重分片/serve 启动前的只读准入：

- 受检维度键与判定：
  - 硬失败：`num_attention_heads`、`num_key_value_heads`、`intermediate_size`、`moe_intermediate_size` 存在且 `value % tp != 0` → `hard_failures`（`code: TP_NOT_DIVISIBLE`，`passed=false`）。
  - 软告警：`vocab_size % tp != 0` → `warnings`（`code: VOCAB_NOT_DIVISIBLE`），不影响 `passed`（源注释说明框架按 TP 对 vocab padding）。
- 缺失键跳过判定且不出现在 `checked_dimensions`；四个受检键与 `vocab_size` 全缺失，或维度值非整数，报 `INVALID_CONFIG`；`tp < 1` 或非整数报 `INVALID_TP`。
- 输出结构 `{passed, hard_failures, warnings, checked_dimensions}`；命令行 `tp_divisibility.py <CONFIG_PATH> --tp N`。
- 反例：不得在 config 中把维度除以 TP（TP 切分发生在并行层内部，config 保持完整数值）；多模态模型（源文点名 qwen3_5 系如 Qwen3.8-27B）受检键可能嵌在 `text_config`，需上层先取子对象，否则命中 `INVALID_CONFIG`。

## 适用范围与证据边界

- 本卡平台登记 c500/c550，引用源文档中的型号专属差异（C500X/C600/C588 等）时按具体型号限定，不外推。
- 来源是本地只读工作区的工具文档、脚本与 runbook；**未在目标机执行验证**，所有命令与门限均来自文件文本。
- 源文件存在若干内部不一致，已保留待核实：`--show-process` 与 `--show-all-process`；`-j` 与 `--json` 长选项；vram 预检 `weight_precision` 表示形式。
- **空闲卡判据缺口**：本卡所绑定的源文件没有“显存<10%、util<5%、进程归属”等空闲卡判定规则；不能据此推断设备空闲，需要空闲判定时应另找明确契约或人工确认。

## 相关卡与参考

- 需要平台硬件背景或编译器/存储层次时，跳到 [C500 硬件画像](c500.md)、[C550 产品画像](c550.md)、[MACA 存储层次](memory-hierarchy.md) 与 [mxcc 编译器](../../../kernel/shared/guides/mxcc.md)。
- 要做多卡带宽验收、压力测试、诊断或日志导出，跳到 [多卡互联与验收阈值](interconnect-p2p-mccl.md)、[mxvs 验收测试套件命令面](mxvs-acceptance-test-suite.md)、[mx-diagease 命令参考](mx-diagease-command-reference.md)、[mx-report 命令参考](mx-report-command-reference.md) 与 [宿主机性能预设与功耗包络](server-perf-env-and-power-envelope.md)。
- 要消费持续指标，跳到 [mx-exporter 指标](mx-exporter-metrics.md)；容器内执行边界见 [MetaX GPU 容器设备注入](../../../kernel/shared/guides/maca-container-device-injection.md)。
- 来源清单：`sources/evidence/agent4kernel-ops/manifest.tsv`。
