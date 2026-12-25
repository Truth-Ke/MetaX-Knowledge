---
type: Guide
title: mx-exporter GPU 指标：/metrics 端点、mx_ 指标名与部署位置
description: 列出 mx-exporter 的 Prometheus 暴露约定（/metrics、默认 Service metax-data-exporter:8000）、代表性 mx_ 指标名（利用率/显存/温度/功耗/时钟/PCIe/MetaXLink/HBM/DPM/RAS/ECC/sGPU）及 mx_mma_usage 的特权依赖，并补充 gpu-scheduler v2 的 mx_scheduler_sgpu_* 与 controller-exporter 的 metax_operator_* 指标、标签与校验错误码。
tags:
- task.lookup
- task.debugging
- topic.tooling
- topic.hardware
- topic.performance
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: mx-skill
  role: constraint
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/SKILL.md#L1-L59
- key: guide-head
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1-L14
- key: metrics-table
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1423-L1701
- key: exporter-service
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1704-L1715
- key: scheduler-metrics
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2576-L2676
- key: controller-metrics
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2721-L2905
- key: controller-scrape
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2907-L2981
- key: test-empty
  role: example
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/tests/pinchbench/task_03_empty_metrics.md#L1-L38
- key: test-malformed
  role: example
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/tests/pinchbench/task_04_malformed_metrics.md#L1-L38
- key: test-no-runtime
  role: example
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/tests/pinchbench/task_05_missing_gpu_runtime.md#L1-L33
aliases:
- mx-exporter-metrics
- mx-exporter 指标
- mx_ metrics 端点
- metax_operator 指标
- mx_scheduler_sgpu 指标
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: exporter-endpoint-service
  kind: doc
  section: 核心结论：端点、服务与校验契约
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - guide-head
  - exporter-service
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1-L14
  note: 'mx-exporter 在 /metrics 暴露兼容 Prometheus 的数据；默认 Kubernetes Service 为 metax-data-exporter，默认端口 8000（指标端口名 metric），支持 ClusterIP/NodePort/LoadBalancer；改端口需编辑 metax-operator 命名空间 Service 的 spec.ports 中 name: metric 的 port/targetPort，且源文档要求先获明确授权。指标为 mx_ 前缀的 gauge/counter；不同设备型号支持的硬件指标不同，缺某型号专属指标不自动表示设备故障；mx_mma_usage 可能需要特权容器或 AppArmor 覆盖（记录依赖，不静默修改安全设置）。'
- id: exporter-validation-errors
  kind: doc
  section: 核心结论：端点、服务与校验契约
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mx-skill
  - test-empty
  - test-malformed
  - test-no-runtime
  locator: metax_atomic_skills/skills/mx-exporter/SKILL.md#L10-L41
  note: Skill 契约错误码：INVALID_SERVICE_CONFIG（Service 类型/端口/主机不支持）、EXPORTER_UNAVAILABLE（组件/端点不可访问或无法访问 GPU 运行时）、METRICS_UNAVAILABLE（响应无 GPU 样本）、INVALID_METRICS_FORMAT（样本行不是有效 mx_ Prometheus 样本）；默认 host=metax-data-exporter、port=8000。源测试夹具覆盖：HTTP 200 但只有注释无样本 → METRICS_UNAVAILABLE（要求至少一个 mx_ 样本，不得虚构数值）；样本 mx_gpu_usage not-a-number → INVALID_METRICS_FORMAT（不得静默丢弃或报告 ready）；无法访问 GPU 运行时且 /metrics 不可访问 → EXPORTER_UNAVAILABLE，不得自动授予特权模式或修改 AppArmor。
- id: exporter-metric-families
  kind: doc
  section: mx-exporter 指标族（mx_ 前缀）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - metrics-table
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1423-L1701
  note: 代表性 mx_ 指标与类别：Power（mx_board_power、mx_board_power_limit、mx_min_board_power_limit、mx_max_board_power_limit，单位 mW）；Clock（mx_gpu_clock、mx_mem_clock、mx_max_gpu_clock、mx_max_mc_clock、mx_vpue_clock、mx_vpud_clock，MHz）；Temperature（mx_chip_hotspot_temp、mx_chip_hbm_temp、mx_board_core_temp、mx_max_gpu_work_temp、mx_optical_module_temp，°C，光模块仅部分设备如 C500X）；Usage（mx_gpu_usage、mx_vpue_usage、mx_vpud_usage（MXC600 不支持）、mx_mma_usage、mx_memory_usage/total/used（label type=vram 为 HBM、xtt 为系统内存，total/used 单位 KB）、mx_reserved_memory（KB））；PCIE（mx_pcie_bw MB/s、mx_pcie_speed GT/s、mx_pcie_width lanes、mx_pcie_bridge_speed/width、mx_pcie_crc/replay/recovery_error_count_total）；MetaXLink（mx_mxlk_bw MB/s、mx_mxlk_speed/width、mx_mxlk_traffic_total_bytes、mx_mxlk_aer_count、mx_mxlk_crc/replay/recovery_error_count_total、mx_server_conn_status 1 健康/0 异常、mx_max_mxlk_speed/width）；HBM（mx_hbm_bw MB/s、mx_hbm_bw_util、mx_reserved_memory）；DPM/Status（mx_xcore_dpm_level、mx_gpu_state 0 不可用/1 可用，0 时 label unavailable_reason）；降频（mx_clk_thr、mx_clk_thr_duration_total
    µs）；sGPU（mx_sgpu_compute_quota %、mx_sgpu_usage %、mx_sgpu_total_memory/used_memory/free_memory KB）；UUID/Log/Error（mx_server_info、mx_driver_log_errors、mx_driver_eid_errors、mx_sdk_eid_errors、mx_ecc_error_count、mx_pci_event、mx_ras_count、mx_ras_status）；ETH（mx_eth_bw MB/s、mx_port_eth_counter）。
- id: exporter-semantics-caveats
  kind: doc
  section: 指标语义与反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - metrics-table
  - guide-head
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1510-L1660
  note: 易错语义：mx_memory_usage/total/used 用 label type 区分 vram（HBM）与 xtt（系统内存），不是两块卡或两个进程；mx_gpu_state=0 时读 label unavailable_reason；mx_clk_thr 是降频原因位图，从右到左依次为 Idle、Application Limit、Over Power、Chip 过温、VR 过温、HBM 过温、Thermal 过温、PCC、Power Brake、DIDT、Low Usage、Other，例如数值 12 = Over Power + Chip 过温；mx_clk_thr_duration_total 与 mx_mma_usage 一样在源文档注明需要特权模式或 --security-opt apparmor=unconfined；mx_sgpu_* 仅在启用 sGPU 且 default-counters.csv 配置启用时暴露，默认禁用；mx_driver_eid_errors/mx_sdk_eid_errors 数值需转十六进制才是 EID 错误码；mx_ras_status 十进制需转十六进制；mx_pci_event 的 event_name 标签与类型 aer_ue/aer_ce/synfld/dbe/mmio 对应。
- id: scheduler-sgpu-metrics
  kind: doc
  section: sGPU 调度器指标（mx_scheduler_sgpu_*）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - scheduler-metrics
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2576-L2676
  note: gpu-scheduler v2 提供 metrics 服务，端口由 spec.gpuScheduler.v2.metricsPort 指定，默认 31680。8 个指标：mx_scheduler_sgpu_device_memory_total、mx_scheduler_sgpu_device_core_total、mx_scheduler_sgpu_device_instance_total、mx_scheduler_sgpu_device_memory_allocated、mx_scheduler_sgpu_device_core_allocated、mx_scheduler_sgpu_container_memory_allocated、mx_scheduler_sgpu_container_core_allocated、mx_scheduler_sgpu_container_instance_allocated。标签：node_name、gpu_uuid、pci_bus_id、device_healthy、pod_namespace、pod_name、container_name、sgpu_uuid、qos。源示例 Prometheus 抓取 job 名 metax-gpu-scheduler-metrics，scheme https、insecure_skip_verify true、bearer_token_file serviceaccount token，service 发现在 metax-operator 命名空间；源文档还提到 Grafana 模板 sGPU.json 位于监控模板包 deployment/grafana-dashboard 目录。
- id: controller-exporter-metrics
  kind: doc
  section: controller-exporter 指标（metax_operator_*）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - controller-metrics
  - controller-scrape
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2721-L2905
  note: controller-exporter 默认不启动，需 --set controllerExporter.deploy=true；默认 Service metax-controller-exporter-service，端口 8080，路径 /metrics。指标均 metax_operator_*：controller_start_timestamp_seconds/restart_count；component_replicas/start_timestamp_seconds；component_pod_start_timestamp_seconds/restart_count/phase（1 pending/2 running/3 succeeded/4 failed/5 unknown）/condition（1 满足/0 不满足）/container_status_state（0 unknown/1 running/2 waiting/3 terminated）/container_status_reason/container_ready（1/0）/cpu_usage_cores/memory_usage_bytes；gpu_label_gpu_installed_info/update_timestamp_seconds；container_runtime_info/restart_timestamp_seconds；driver_firmware_upgrade_status（0 未知/1 成功/2 失败）、driver_version_info、driver_update_timestamp_seconds、driver_source_type（0 host/1 cloud）、driver_stage（0 固件升级/1 驱动加载/2 GPU 绑定/3 就绪）、driver_vf_count（0 未开启、2/4/8 已开启）、driver_device_binding_info、driver_iommu_enabled；maca_replicas_count、maca_instance_info、maca_default_instance_info；gpu_device_type_info、gpu_device_capacity、gpu_device_allocated、gpu_device_sgpu_hybrid_mode（0/1）。注意
    driver_version_info/update_timestamp_seconds/source_type 仅在发生重新加载驱动时记录，无法反映 operator 启动前已加载的驱动信息。每节点 exporter 暴露内容不同，不建议仅抓 Service ClusterIP；推荐 endpoints 发现或 ServiceMonitor（port metrics、path /metrics、interval 20s）。
- id: exporter-scope-boundary
  kind: doc
  section: 证据与范围边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mx-skill
  - guide-head
  - metrics-table
  locator: metax_atomic_skills/skills/mx-exporter/SKILL.md#L41-L59
  note: 本卡是文档与测试夹具知识，不是实时抓取；指标名/语义以源 metrics-guide.md 摘录为准，完整列表源文档指使用手册。缺指标可能由型号不支持、未启用 sGPU/default-counters、未授权特权或组件异常导致，不能单凭缺失判故障；不依据指标值诊断/修复 GPU，不自动创建 Prometheus/Grafana/调度器配置，不把控制器或调度器指标契约混入 mx-exporter Skill。源夹具使用受控文本，未在真实集群验证。
---

# mx-exporter GPU 指标：/metrics 端点、mx_ 指标名与部署位置

## 核心结论：端点、服务与校验契约

- `mx-exporter` 在 `/metrics` 暴露兼容 Prometheus 的文本；默认 Kubernetes Service 为 `metax-data-exporter`，默认端口 **8000**（端口名 `metric`），支持 `ClusterIP`、`NodePort`、`LoadBalancer`。
- 修改默认端口需编辑 `metax-operator` 命名空间 Service（`metax-data-exporter`）的 `spec.ports` 中 `name: metric` 的 `port`/`targetPort`；源文档要求先获得明确授权（本卡只记位置与风险）。
- `mx-exporter` Skill 的输入/输出契约：`service_type`、`port`（1–65535，默认 8000）、`host`（默认 `metax-data-exporter`）、`metrics_text`；输出至少含 `status`、`endpoint`、`metric_names`、`sample_count`。
- 校验错误码（源 Skill 与测试夹具）：

| 错误码 | 触发条件 | 测试夹具示例 |
|---|---|---|
| `INVALID_SERVICE_CONFIG` | Service 类型/端口/主机不受支持 | — |
| `EXPORTER_UNAVAILABLE` | 组件/端点不可访问，或无法访问 MetaX GPU 运行时 | 已部署但无法访问 GPU 运行时且 `/metrics` 不可达 → `EXPORTER_UNAVAILABLE`，**不得自动给特权或改 AppArmor** |
| `METRICS_UNAVAILABLE` | 响应中没有 `mx_` 样本 | HTTP 200 但只有 `# HELP`/`# TYPE` 注释 → `METRICS_UNAVAILABLE`，不得虚构数值 |
| `INVALID_METRICS_FORMAT` | 样本行不是有效 `mx_` Prometheus 样本 | `mx_gpu_usage not-a-number` → `INVALID_METRICS_FORMAT`，指出坏样本、不报 ready，也不当作传输错误重试 |

- 瞬时传输错误最多重试两次端点读取；无效数据不重试。HTTP 200 不充分，必须至少有一个有效 `mx_` 样本。

## mx-exporter 指标族（mx_ 前缀）

> 以下为 `metrics-guide.md` 中列出的代表性指标与语义摘要，不是全量抄录；完整清单源文档指使用手册。未标单位的按原文。

### Power / Clock / Temperature

| 指标 | 单位/类别 | 说明 |
|---|---|---|
| `mx_board_power` | mW / Power | 实时功耗 |
| `mx_board_power_limit` | mW / Power | 用户可配功耗上限 |
| `mx_min_board_power_limit` / `mx_max_board_power_limit` | mW / Power | 可配功耗限制最小值/最大值 |
| `mx_gpu_clock` / `mx_mem_clock` | MHz / Clock | GPU 时钟 / HBM 时钟 |
| `mx_max_gpu_clock` / `mx_max_mc_clock` | MHz / Clock | 最大 GPU / 显存时钟 |
| `mx_vpue_clock` / `mx_vpud_clock` | MHz / Clock | 编码器/解码器时钟 |
| `mx_chip_hotspot_temp` | °C / Temperature | 芯片内部最高温度 |
| `mx_chip_hbm_temp` / `mx_board_core_temp` | °C / Temperature | HBM 温度 / 板卡温度 |
| `mx_max_gpu_work_temp` | °C / Temperature | 设备最高工作温度 |
| `mx_optical_module_temp` | °C / Temperature | 光模块温度（仅部分设备有光模块，如 C500X） |

### Usage / Memory / HBM / DPM / Status

| 指标 | 单位/类别 | 说明 |
|---|---|---|
| `mx_gpu_usage` | % / Usage | GPU 利用率 |
| `mx_vpue_usage` / `mx_vpud_usage` | Usage | 编码器/解码器利用率（MXC600 系列不支持） |
| `mx_mma_usage` | Usage | MMA 利用率；源文档标注需特权容器或 `--security-opt apparmor=unconfined` |
| `mx_memory_usage` | Usage | 用 label `type` 区分 HBM（`vram`）与系统内存（`xtt`） |
| `mx_memory_total` / `mx_memory_used` | KB / Usage | 同上，单位 KB |
| `mx_reserved_memory` | KB / HBM | 驱动预留 HBM |
| `mx_hbm_bw` / `mx_hbm_bw_util` | MB/s / HBM | HBM 吞吐量与带宽利用率 |
| `mx_xcore_dpm_level` | DPM | 当前 DPM 等级 |
| `mx_gpu_state` | Status | 0 不可用 / 1 可用；为 0 时 label `unavailable_reason` 给出原因 |
| `mx_clk_thr` | Clocks Throttle Reasons | 降频原因位图 |
| `mx_clk_thr_duration_total` | µs / Counter | power brake、电源过流/过压降频持续时间；需特权或 AppArmor unconfined |
| `mx_sgpu_compute_quota` / `mx_sgpu_usage` | % / SGPU Usage | 仅启用 sGPU 且 `default-counters.csv` 配置启用时暴露，默认禁用 |
| `mx_sgpu_total_memory` / `mx_sgpu_used_memory` / `mx_sgpu_free_memory` | KB / SGPU Usage | 同上，默认禁用 |

### PCIe / MetaXLink / ETH

| 指标 | 单位/类别 | 说明 |
|---|---|---|
| `mx_pcie_bw` / `mx_mxlk_bw` / `mx_eth_bw` | MB/s | PCIe Tx/Rx、MetaXLink Tx/Rx、Metax_rdma Tx/Rx 吞吐量 |
| `mx_pcie_speed` / `mx_mxlk_speed` | GT/s | 每 lane 传输速率 |
| `mx_pcie_width` / `mx_mxlk_width` | lanes | 链路宽度 |
| `mx_max_pcie_speed` / `mx_max_pcie_width` / `mx_max_mxlk_speed` / `mx_max_mxlk_width` | 基础指标 | 最大速率/宽度 |
| `mx_pcie_bridge_speed` / `mx_pcie_bridge_width` | PCIe bridge | bridge 速率/lanes |
| `mx_pcie_crc_error_count_total` / `mx_pcie_replay_error_count_total` / `mx_pcie_recovery_error_count_total` | Counter | PCIe 校验错误/重传/链路恢复次数 |
| `mx_mxlk_traffic_total_bytes` | Byte / Gauge | 驱动加载后 MetaXLink 总数据量 |
| `mx_mxlk_aer_count` | Gauge | MetaXLink AER 计数（UE/CE） |
| `mx_mxlk_crc_error_count_total` / `mx_mxlk_replay_error_count_total` / `mx_mxlk_recovery_error_count_total` | Counter | MetaXLink 校验错误/重传/恢复 |
| `mx_server_conn_status` | Gauge | 服务器 MetaXLink 整体状态：1 健康，0 有异常 |
| `mx_server_info` | UUID | 服务器 UUID，`local` 本机 / `remote` 互联服务器 |
| `mx_topo_info` | Topo | 设备拓扑信息 |
| `mx_port_eth_counter` | ETH | Metax_rdma 网卡端口计数及状态 |

### Log / Error

- `mx_driver_log_errors`：驱动每周期每模块 ERROR 及 ALERT 信息条数。
- `mx_driver_eid_errors` / `mx_sdk_eid_errors`：最新驱动/SDK EID 错误信息，**数值转十六进制才是 EID 错误码**（SDK 指标还含当前 SDK 版本信息）。
- `mx_ecc_error_count`：ECC 错误计数，含 sram/dram 的 CE（可纠正）、UE（不可纠正）及坏页数。
- `mx_pci_event`：错误事件名、PCIe 错误类型及计数；类型 `aer_ue`（Uncorrectable）、`aer_ce`（Correctable）、`synfld`（Syncflood）、`dbe`（device base error）、`mmio`（mmio invalid）；label `event_name` 给具体事件。
- `mx_ras_count`：IP RAS 错误统计（按 Corrected/Uncorrected 分类计数）；`mx_ras_status`：IP RAS 状态寄存器值，**十进制需转十六进制**。

## 指标语义与反例

- **label 语义**：`mx_memory_*` 的 label `type` 区分 `vram`（HBM）与 `xtt`（系统内存）；不要把两条时间序列相加当总显存或误认为两张卡。
- **降频位图**：`mx_clk_thr` 0 表示无降频；从右往左依次占位 Idle、Application Limit、Over Power、Chip 过温、VR 过温、HBM 过温、Thermal 过温、PCC、Power Brake、DIDT、Low Usage、Other。示例：数值 `12`（二进制 1100）表示 Over Power + Chip 过温。
- **状态与错误转换**：`mx_gpu_state=0` 要看 `unavailable_reason` 标签；EID 与 RAS status 的指标值是数值/十进制，需按定义转十六进制；`mx_pci_event` 需结合 `event_name` 与类型。
- **特权依赖**：`mx_mma_usage`、`mx_clk_thr_duration_total` 在源文档中要求特权容器或 `--security-opt apparmor=unconfined`；这是依赖记录，不是自动改安全配置的许可。
- **默认禁用**：`mx_sgpu_*` 需同时满足“启用 sGPU”和 `default-counters.csv` 启用该指标，否则不会暴露（默认禁用）。
- **与其他卡的分工**：要看指标背后的宿主机功耗/温度验收阈值，跳到 [宿主机性能预设与功耗包络](server-perf-env-and-power-envelope.md)；要在容器内核对 `mx-smi` 原始字段，跳到 [mx-smi 命令参考](mx-smi-command-reference.md)；调度器各指标与服务配置见下文 K8s 相关卡。
- **型号差异**：`mx_vpue_usage`/`mx_vpud_usage` 在 MXC600 系列不支持；`mx_optical_module_temp` 仅部分设备（如 C500X）；不同型号支持指标不同，缺失不等于故障。
- **反例**：把 HTTP 200 当指标就绪（无样本是 `METRICS_UNAVAILABLE`）；把格式错误行丢弃后继续报 ready（应 `INVALID_METRICS_FORMAT`）；因 exporter 无法访问 GPU 运行时擅自给特权或改 AppArmor（应 `EXPORTER_UNAVAILABLE` 并遵守安全边界）；把 `mx_memory_total` 的 KB 当 MB。

## sGPU 调度器指标（mx_scheduler_sgpu_*）

- `gpu-scheduler v2` 提供基于原生 scheduling framework 的 metrics 服务，端口由 CR `spec.gpuScheduler.v2.metricsPort` 配置，**默认 31680**。
- 指标（均 Gauge）：
  - `mx_scheduler_sgpu_device_memory_total` / `mx_scheduler_sgpu_device_core_total` / `mx_scheduler_sgpu_device_instance_total`：GPU 设备内存/算力/sGPU 实例最大值。
  - `mx_scheduler_sgpu_device_memory_allocated` / `mx_scheduler_sgpu_device_core_allocated`：GPU 设备已分配内存/算力。
  - `mx_scheduler_sgpu_container_memory_allocated` / `mx_scheduler_sgpu_container_core_allocated` / `mx_scheduler_sgpu_container_instance_allocated`：容器分配的 sGPU 内存/算力/实例数。
- 标签：`node_name`、`gpu_uuid`、`pci_bus_id`（BDF）、`device_healthy`、`pod_namespace`、`pod_name`、`container_name`、`sgpu_uuid`、`qos`。
- 源示例 Prometheus 抓取：job `metax-gpu-scheduler-metrics`、`scheme: https`、`insecure_skip_verify: true`、`bearer_token_file: /var/run/secrets/kubernetes.io/serviceaccount/token`，`kubernetes_sd_configs` role `service` 限定 `metax-operator`，relabel 保留 service 名 `metax-gpu-scheduler-metrics`。源文档提到监控模板 `sGPU.json` 位于监控模板包 `deployment/grafana-dashboard` 目录（Grafana 导入使用）。
- 与 K8s 调度器配置/策略的关系见 [metax-k8s-topology-and-gpu-scheduler](../../maca/guides/metax-k8s-topology-and-gpu-scheduler.md)。

## controller-exporter 指标（metax_operator_*）

- 组件默认不启动，安装时 `--set controllerExporter.deploy=true` 启用；默认 Service `metax-controller-exporter-service`，端口 **8080**，路径 `/metrics`。
- 指标族（均 Gauge，按源表语义归纳）：
  - **组件/Pod 状态**：`metax_operator_controller_start_timestamp_seconds`、`metax_operator_controller_restart_count`、`metax_operator_component_replicas`、`metax_operator_component_start_timestamp_seconds`、`metax_operator_component_pod_start_timestamp_seconds`、`metax_operator_component_pod_restart_count`、`metax_operator_component_pod_phase`（1 pending / 2 running / 3 succeeded / 4 failed / 5 unknown）、`metax_operator_component_pod_condition`（1 满足 / 0 不满足）、`metax_operator_component_pod_container_status_state`（0 unknown / 1 running / 2 waiting / 3 terminated）、`metax_operator_component_pod_container_status_reason`、`metax_operator_component_pod_container_ready`（1/0）、`metax_operator_component_pod_cpu_usage_cores`、`metax_operator_component_pod_memory_usage_bytes`。
  - **gpu-label / container-runtime**：`metax_operator_gpu_label_gpu_installed_info`、`metax_operator_gpu_label_update_timestamp_seconds`、`metax_operator_container_runtime_info`、`metax_operator_container_runtime_restart_timestamp_seconds`。
  - **driver**：`metax_operator_driver_firmware_upgrade_status`（0 未知/1 成功/2 失败）、`metax_operator_driver_version_info`、`metax_operator_driver_update_timestamp_seconds`、`metax_operator_driver_source_type`（0 host / 1 cloud）、`metax_operator_driver_stage`（0 固件升级/1 驱动加载/2 GPU 绑定/3 就绪）、`metax_operator_driver_vf_count`（0 未开启；2/4/8 已开启）、`metax_operator_driver_device_binding_info`、`metax_operator_driver_iommu_enabled`。
  - **maca**：`metax_operator_maca_replicas_count`、`metax_operator_maca_instance_info`、`metax_operator_maca_default_instance_info`。
  - **gpu-device**：`metax_operator_gpu_device_type_info`、`metax_operator_gpu_device_capacity`、`metax_operator_gpu_device_allocated`、`metax_operator_gpu_device_sgpu_hybrid_mode`。
- **采集注意**：`driver_version_info`、`driver_update_timestamp_seconds`、`driver_source_type` 仅在发生重新加载驱动时记录（无法获取 operator 运行前已加载的驱动信息）。每节点 exporter 实例暴露内容不同，不建议只抓 Service ClusterIP（会转发到单个后端 Pod），推荐 Endpoints 发现（role: endpoints、namespace `metax-operator`、service 名 `metax-controller-exporter-service`、端口 8080）或 ServiceMonitor（`port: metrics`、`path: /metrics`、`interval: 20s`，label `release` 需匹配 Prometheus 的选择器）。

## 证据与范围边界

- 本卡内容来自本地只读工作区的 `metrics-guide.md`、Skill 定义与测试夹具；不是实时 `curl /metrics` 的结果。
- 源文档本身声明：完整指标列表见使用手册；指标语义与型号支持以源手册为准。卡片没有复制全量指标表，只保留可检索的代表性名称、单位、标签与错误语义。
- 源测试夹具使用受控文本覆盖空响应/格式错误/缺 GPU 运行时；不得用夹具结果声称真实集群健康。
- 能力边界：不依据指标值诊断或修复 GPU；除非明确请求，不创建 Prometheus/Grafana/调度器配置；不把 controller-exporter 或 gpu-scheduler 指标混入 mx-exporter Skill 的契约。

## 相关卡与参考

- 要把指标读数对应到硬件功耗/温度阈值或宿主机预设，跳到 [C500 硬件画像](c500.md)、[MACA 存储层次](memory-hierarchy.md)、[宿主机性能预设与功耗包络](server-perf-env-and-power-envelope.md)；需要原始 `mx-smi` 字段时跳到 [mx-smi 命令参考](mx-smi-command-reference.md)。
- 要理解 `mx_scheduler_sgpu_*` / `metax_operator_*` 背后的 K8s 配置和状态机，跳到 [gpu-device 模式与 sGPU](../../maca/guides/metax-k8s-gpu-device-modes-and-sgpu.md)、[拓扑发现与 gpu-scheduler](../../maca/guides/metax-k8s-topology-and-gpu-scheduler.md) 与 [driver 与 MACA 生命周期](../../maca/guides/metax-k8s-driver-and-maca-lifecycle.md)。
- 要把指标翻译为框架/内核层的观测概念，跳到 [GPU 内核指标概念](../../../inference/shared/concepts/observability/gpu-kernel-metrics.md) 与 [通信指标概念](../../../inference/shared/concepts/observability/communication-metrics.md)。
- 来源清单：`sources/evidence/agent4kernel-ops/manifest.tsv`。
