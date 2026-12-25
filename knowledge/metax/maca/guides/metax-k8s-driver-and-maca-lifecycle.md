---
type: Guide
title: MetaX K8s GPU Operator：driver 配置 v1/v2、灰度发布、固件升级策略与多版本 MACA SDK 管理
description: metax-operator 的 driver 与 maca 组件语义：虚拟化前提（BIOS SRIOV/IOMMU/-VF VBIOS）、driver-config v1（内核参数 xcore_page_size/topo_df/topo_type/disable_pci_cpl_timeout、vfnum、metax-vfio-config）、driver config v2 字段与切换、内核驱动灰度发布 upgradePolicy 字段/状态机、fwUpgradePolicy/fwEnableVirt 与 VBIOS 1.12.0.0/NodeNeedReboot 限制、maca payload 多版本与 METAX_MACA_VERSION、container-runtime 注入 /opt/maca-$version。
tags:
- task.lookup
- task.integration
- topic.runtime
- topic.deployment
- topic.hardware
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: k8s-runtime
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L813-L843
- key: k8s-driver-virt
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L845-L996
- key: k8s-driver-v2
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L997-L1082
- key: k8s-rollout
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1083-L1258
- key: k8s-firmware
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1260-L1330
- key: k8s-maca
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1331-L1398
aliases:
- metax-k8s-driver-and-maca-lifecycle
- metax-operator driver 配置
- driver-config v2
- driver upgradePolicy 灰度
- METAX_MACA_VERSION
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: k8s-driver-v1
  kind: doc
  section: 虚拟化前提与 driver config v1
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-driver-virt
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L867-L995
  note: GPU 虚拟化前提：BIOS 开启 SRIOV、操作系统开启 IOMMU、安装带 -VF 后缀的 VBIOS。driver config v1 用两个 ConfigMap：driver-config 与 metax-vfio-config。driver-config 字段：module-params（集群级 xcore_page_size/topo_df/topo_type/disable_pci_cpl_timeout）、node-module-params[].$NODE_NAME（节点级覆盖同名参数）、node-vfnums.nodes[].$NODE_NAME.vfnum（节点上每卡 VF 数）；生效后 metax-tech.com/gpu 资源总数 = N_gpu × M_vfnum，内核参数 /sys/module/metax/parameters/xcore_page_size 按配置生效，metax-gpu-device 开头 Pod 会自动重建（正常现象）。metax-vfio-config 字段 vfio[].nodeName（支持正则）与 vfio[].gpus（GPU 序号逗号列表或 all）；无效 GPU 序号自动忽略；metax-tech.com/vfio-gpu 资源数等于绑定的 GPU 数；节点级参数覆盖集群级；0.11.0 起 vfio-manager 弃用，相关配置迁移至 driver.vfioConfig。
- id: k8s-driver-v2
  kind: doc
  section: driver config v2 与 v1→v2 切换
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-driver-v2
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L997-L1082
  note: 'driver config v2 从 0.11.0 引入，支持单 GPU 粒度虚拟化与驱动绑定。字段：module-params（仅支持 topo_df、disable_pci_cpl_timeout、topo_type、xcore_page_size，0.14.0 起可配）；nodes-config[]：nodeName（逗号分隔或正则）、vfNum（单 GPU 虚拟化实例数）、virtGPUs（开启虚拟化的 GPU 列表，支持序号/BDF/all，未指定默认所有 GPU）、vfioGPUs（绑定 VFIO-PCI 的 GPU 列表）、moduleParams（节点级覆盖）。GPU 序号按 BDF 字典序排列，支持 - 范围（如 0-2）；无效节点/GPU 自动忽略；gpu_model 不能与 gpu-device 的 mode 冲突，0.11.2 后不推荐设置。安装时 --set-file 仅当 v1 配置为空时 v2 生效（driver.driverConfigFile）；运行时 kubectl edit cm driver-config 修改 data.nodes-config 并确保 data.version: v2；v1→v2 初始化可通过 --set 清空 v1（如 driver.vfnumsConfig=null），运行时手动改 data.version 为 v2 并迁移配置到 nodes-config。'
- id: k8s-driver-rollout
  kind: doc
  section: 内核驱动灰度升级（upgradePolicy）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-rollout
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1083-L1258
  note: CR driver.upgradePolicy：enableRollout（true 开启）、upgradeSteps[].replicas（数量或百分比；百分比时至少升级 1 个 Pod）、pauseDuration（毫秒）、pause、maxParallel（百分比，最大并行=max(1,ROUNDUP(maxParallel*replicas))）、maxUnavailable、maxFailureThreshold、fallback（pause）。示例 YAML：replicas 2/5/8/100%、pauseDuration 10000ms、maxParallel 50%、maxUnavailable 0、maxFailureThreshold 3、fallback pause；源说明文字写第二/三次各为 3 个副本，与 YAML 的 5/8 不一致（以公式与示例字段为准，数字冲突待核实）。仅支持 patch enableRollout 与 pause（强制回滚=enableRollout false、暂停/恢复=pause true/false）。status.upgradeStatus 字段：lastAppliedSpec、lastCoDriverSpec、upgrading、condition[].type（Progressing/Succeed/Failed/Terminating）/status（True/False/Unknown）/lastTransitionTime/reason/message、phase（Idling/Progressing/Terminating/Disabled/Disabling）、message、status.lastPodSpecRevision/upgradingPodSpecRevision/currentStepIndex/currentUpgradeReplicas/currentUpgradeReadyReplicas/currentFailureRetry/currentStepState（StepUpgradeInit/StepUpgrade/StepPaused/StepReady/Completed）/message/totalUpgradeReplicas/totalUpgradeReadyReplicas/lastUpdateTime/recheckTime。提交策略会经
    validating-admission-webhook 校验；升级期间集群必须离线且无运行任务。
- id: k8s-driver-firmware
  kind: doc
  section: 固件升级策略与限制
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-firmware
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1260-L1330
  note: driver.fwUpgradePolicy：PreferCloud（用 payload 镜像中的固件升级）| Never（禁用固件升级）；driver.fwEnableVirt：true（虚拟化版本固件）| false（非虚拟化版本）。配置生效后 driver-manager 自动执行；升级完成后节点事件 NodeNeedReboot，message 为 firmware upgrade done, need reboot machine to take effect，需重启服务器使固件生效，重启后用 mx-smi 验证固件版本。限制：仅物理机环境且仅 PF 固件升级；当前服务器所有 GPU 的 VBIOS 版本不能跨 1.12.0.0（全部 <1.12.0.0 或全部 >=1.12.0.0，建议全部 >=1.12.0.0）；升级过程中不能修改升级参数；不支持多机互联场景；不支持从非虚拟化版本固件升级到虚拟化版本固件。
- id: k8s-maca-payload
  kind: doc
  section: MACA SDK 多版本管理与任务版本选择
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-maca
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1331-L1398
  note: 'maca 组件配置在 CR spec.maca：spec.maca.payload.images 列出需部署的 MACA SDK 版本（示例 maca-native:3.2.1.4-ubuntu20.04-amd64 与 maca:3.7.0.7-ubuntu22.04-amd64）；保存后 maca Pod 自动重启并部署指定版本；节点默认挂载最新版本；部署完成节点自动添加标签 metax-tech.com/maca.ready: true。任务指定版本：Pod 容器 env METAX_MACA_VERSION，值形如 maca-3.2.1.4；若节点未提前部署该版本，Pod 将因依赖缺失启动失败并报错。'
- id: k8s-container-runtime-injection
  kind: doc
  section: container-runtime 注入与失败/反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-runtime
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L813-L843
  note: container-runtime 配置位于 spec.runtime；调度 GPU 任务时自动注入 MACA SDK 到容器并配置环境变量：SDK 部署路径 /opt/maca-$version，同时提供 /opt/maca 符号链接；mxdriver 资源包在 /opt/mxdriver（默认集成 mx-smi 等工具）。注意：启用私有运行时环境时，运行时 Pod 会自动修改宿主机高级容器运行时配置，必须确保这些配置正常以免影响运行时功能。
- id: k8s-driver-boundary
  kind: doc
  section: 失败/反例与版本边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-driver-virt
  - k8s-driver-v2
  - k8s-rollout
  - k8s-firmware
  - k8s-maca
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1255-L1258
  note: 常见反例：混用 driver config v1 字段（driver-config/metax-vfio-config）与 v2（nodes-config/moduleParams）；认为 --set-file v2 配置总会覆盖 v1（仅 v1 为空时生效）；把 gpu_model 与 gpu-device mode 冲突配置；忽略 metax-gpu-device Pod 重建（正常现象）；灰度升级不满足离线要求或试图修改 enableRollout/pause 之外的字段；灰度示例 replicas 说明文字（3）与 YAML（5/8）不一致；固件升级跨 VBIOS 1.12.0.0 或尝试非虚拟化→虚拟化；固件升级后不重启（NodeNeedReboot）；任务用 METAX_MACA_VERSION 指定未部署版本；忽略 container-runtime 修改宿主机运行时配置的副作用。operator 版本演进快（0.11.0/0.11.2/0.14.0/0.15.3），固件限制来自厂商文档且未在真实集群验证；平台按 c500/c550 登记，不外推 C600-U。
---

# MetaX K8s GPU Operator：driver 配置 v1/v2、灰度发布、固件升级策略与多版本 MACA SDK 管理

## 核心结论：driver、maca 与 container-runtime 分工

- `driver`：GPU 内核驱动与固件全生命周期（安装、升级、卸载、灰度发布、固件升级），支持 PreferCloud/PreferHost 驱动策略、Native GPU 与 sGPU、VFIO-PCI 绑定。
- `maca`：MACA SDK 全生命周期管理，支持多版本 SDK 同节点部署与任务级版本选择。
- `container-runtime`：把 MACA SDK 与 mxdriver 注入任务容器并配置环境变量（`/opt/maca-$version` + `/opt/maca` 符号链接，`/opt/mxdriver`）。
- 本卡来自本地只读工作区 `mx-exporter/references/metrics-guide.md`；内容为文档机制，未在真实集群验证。涉及驱动灰度、固件升级、ConfigMap/CR 修改和容器运行时改动的段落只说明机制、门禁与风险，不构成执行步骤。
- 要查看 `gpu-device` 模式与 sGPU 资源，跳转到 [gpu-device 模式与 sGPU](metax-k8s-gpu-device-modes-and-sgpu.md)；要查看调度器与拓扑发现，跳转到 [拓扑发现与 gpu-scheduler](metax-k8s-topology-and-gpu-scheduler.md)；监控指标见 [mx-exporter 指标](../../hardware/guides/mx-exporter-metrics.md)。

## 虚拟化前提与 driver config v1

- 开启 GPU 虚拟化的前提（缺一不可）：
  1. BIOS 开启 SRIOV；
  2. 操作系统开启 IOMMU；
  3. 安装带 `-VF` 后缀的 VBIOS 固件。
- v1 使用两个 ConfigMap 控制工作节点：`driver-config`（虚拟化 VF 数、内核参数）与 `metax-vfio-config`（VFIO-PCI 绑定设备）。
- **`driver-config` 字段**：

| 字段 | 说明 |
|---|---|
| `module-params.xcore_page_size` | 全局：xcore 页大小 |
| `module-params.topo_df` | 全局：多 GPU 的 df 拓扑配置 |
| `module-params.topo_type` | 全局：多 GPU 拓扑类型配置 |
| `module-params.disable_pci_cpl_timeout` | 全局：禁用 PCIe 完成超时机制（bool） |
| `node-module-params[].$NODE_NAME.*` | 节点级覆盖上述四个参数 |
| `node-vfnums.nodes[].$NODE_NAME.vfnum` | 节点上每张 GPU 的 VF 实例数 |

- 生效行为：
  - `metax-tech.com/gpu` 资源总数 = `N_gpu × M_vfnum`；
  - 节点内核参数 `/sys/module/metax/parameters/xcore_page_size` 按配置生效；
  - 期间以 `metax-gpu-device` 开头的 Pod 会自动重建，属于正常现象；
  - 内核参数优先级：节点级（`node-module-params`）覆盖集群级（`module-params`）。
- **`metax-vfio-config` 字段**：
  - `vfio[].nodeName`：目标节点名，支持正则表达式（例 `worker-node\d+`）；
  - `vfio[].gpus`：GPU 序号列表，支持逗号分隔与 `all`；
  - 无效 GPU 序号自动忽略；`metax-tech.com/vfio-gpu` 资源数等于绑定的 GPU 数量。
- 版本变化：从 `0.11.0` 起 `vfio-manager` 组件弃用，相关配置迁移至 `driver.vfioConfig`。

## driver config v2 与 v1→v2 切换

- v2 从 `0.11.0` 引入，支持**单 GPU 粒度**的虚拟化与驱动绑定配置：

| 字段 | 说明 |
|---|---|
| `module-params` | 集群级内核参数，当前仅支持 `topo_df`、`disable_pci_cpl_timeout`、`topo_type`、`xcore_page_size`（0.14.0 起可配） |
| `nodes-config[].nodeName` | 节点名，支持逗号分隔或正则表达式 |
| `nodes-config[].vfNum` | 单 GPU 虚拟化实例数（开启虚拟化时生效） |
| `nodes-config[].virtGPUs` | 开启虚拟化的 GPU 列表，支持序号、BDF、`all`；需与 `vfNum` 配合，未指定默认所有 GPU |
| `nodes-config[].vfioGPUs` | 绑定 VFIO-PCI 驱动的 GPU 列表，支持序号、BDF、`all` |
| `nodes-config[].moduleParams` | 节点级内核参数（覆盖集群级） |

- 源注记：
  1. GPU 序号按 BDF 字典序排序，支持 `-` 指定范围（如 `0-2`）；
  2. 无效配置（不存在节点/GPU）自动忽略；
  3. `gpu_model` 不能与 `gpu-device` 的 `mode` 配置冲突，0.11.2 后不推荐设置；
  4. 四个内核参数仅在 0.14.0 起支持配置。
- 切换方式：
  - 初始化：`--set-file` 配置 v2 **仅当 v1 配置为空时生效**（如 `--set-file driver.driverConfigFile=driver_config_v2.yaml`）；或修改 `values.yaml` 的 `driver.driverConfig.nodesConfig/moduleParams`；
  - 运行时：`kubectl edit cm driver-config`，修改 `data.nodes-config` 并确保 `data.version: v2`；
  - v1→v2：初始化时用 `--set` 清空 v1（如 `driver.vfnumsConfig=null`）；运行时手动把 `data.version` 改为 `v2` 并迁移 v1 配置到 `nodes-config`。

## 内核驱动灰度升级（upgradePolicy）

配置位于 CR `driver.upgradePolicy`：

| 字段 | 说明 |
|---|---|
| `enableRollout` | `true` 开启灰度 |
| `upgradeSteps[]` | 每批次参数；`replicas` 为该批次完成后新版本副本数（数量或百分比；百分比时系统确保至少 1 个 Pod 被升级）；`pauseDuration` 为批次后自动等待毫秒数 |
| `pause` | 暂停状态 |
| `maxParallel` | 最大并行百分比；实际最大并行数 `max(1, ROUNDUP(maxParallel * replicas))` |
| `maxUnavailable` / `maxFailureThreshold` / `fallback` | 不可用上限、失败阈值、失败回退策略（示例 `pause`） |

- 源示例（10 工作节点）：YAML 的 `upgradeSteps` replicas 为 `2`、`5`、`8`、`100%`，`pauseDuration` 对中间批次 `10000`，`maxParallel: 50%`，`maxUnavailable: 0`，`maxFailureThreshold: 3`，`fallback: pause`。说明文字按 `replicas=2 → 并行 1`、`第二/三次表示 3 → 并行 2`、`100% → 实际升级 2` 描述——其中第二/三次的“3”与 YAML 的 5/8 不一致（源文冲突，待核实，以字段与公式为准）。
- 动态调整仅支持两项：`enableRollout`（置 false 为强制回滚）与 `pause`（true 暂停 / false 恢复）；其它字段需通过提交新策略并过 `validating-admission-webhook`。
- 状态查看：`kubectl get clusteroperators.gpu.metax-tech.com cluster-operator -o jsonpath={.status.upgradeStatus}`。

| 状态字段 | 取值/语义 |
|---|---|
| `lastAppliedSpec` / `lastCoDriverSpec` | 升级前 metax-driver DaemonSet 配置 / CR spec.driver 配置 |
| `upgrading` | 是否正在灰度升级（bool） |
| `condition[].type` | `Progressing` / `Succeed` / `Failed` / `Terminating` |
| `condition[].status` | `True` / `False` / `Unknown` |
| `condition[].reason` / `message` / `lastTransitionTime` | 变化原因、消息、时间 |
| `phase` | `Idling` / `Progressing` / `Terminating` / `Disabled` / `Disabling` |
| `status.lastPodSpecRevision` / `upgradingPodSpecRevision` | 升级前/后 Pod Spec 版本 |
| `status.currentStepIndex` / `currentUpgradeReplicas` / `currentUpgradeReadyReplicas` / `currentFailureRetry` | 当前批次索引/副本/就绪/失败重试 |
| `status.currentStepState` | `StepUpgradeInit` / `StepUpgrade` / `StepPaused` / `StepReady` / `Completed` |
| `status.totalUpgradeReplicas` / `totalUpgradeReadyReplicas` / `lastUpdateTime` / `recheckTime` | 总副本/就绪/更新时间/自动进入下一阶段时间 |

- 强约束：**执行灰度升级时集群必须处于离线状态，无运行中的任务**；提交策略开启 `enableRollout` 时由 `validating-admission-webhook` 校验参数，异常会失败。

## 固件升级策略与限制

- `driver.fwUpgradePolicy`：`PreferCloud`（使用 payload 镜像中的固件升级）或 `Never`（禁用固件升级）。
- `driver.fwEnableVirt`：`true` 使用虚拟化版本固件，`false` 使用非虚拟化版本固件。
- 流程：配置生效后 `driver-manager` 自动执行；完成后节点上报事件 `NodeNeedReboot`，消息 `firmware upgrade done, need reboot machine to take effect`，需重启服务器使固件生效，重启后通过 `mx-smi` 验证固件版本。
- 限制（源文档）：
  - 仅支持物理机环境，且仅 PF 固件升级；
  - 当前服务器所有 GPU 的 VBIOS 版本**不能跨 1.12.0.0**（全部 `< 1.12.0.0` 或全部 `>= 1.12.0.0`），建议所有 GPU 版本不小于 1.12.0.0；
  - 不支持在固件升级过程中修改升级参数；
  - 目前不支持多机互联场景；
  - 不支持从非虚拟化版本固件升级到虚拟化版本固件（虚拟化固件对服务器要求较高，需人工确认服务器型号支持）。

## MACA SDK 多版本管理与任务版本选择

- CR `spec.maca.payload.images` 列出需在节点部署的 MACA SDK 版本，例如：

```yaml
spec:
  maca:
    payload:
      images:
      - maca-native:3.2.1.4-ubuntu20.04-amd64
      - maca:3.7.0.7-ubuntu22.04-amd64
```

- 自动更新：保存后 maca Pod 自动重启并部署指定版本；节点默认挂载最新版本；部署完成后节点自动加标签 `metax-tech.com/maca.ready: true`。
- 任务指定版本：在 Pod 容器 env 设置 `METAX_MACA_VERSION`（示例 `value: "maca-3.2.1.4"`）；若节点未提前部署该版本，Pod 会因依赖缺失启动失败并报错。
- 任务仍需申请 `metax-tech.com/gpu: 1` 资源（源示例）。

## container-runtime 注入与失败/反例

- `container-runtime` 配置位于 CR `spec.runtime`；调度 GPU 任务时自动注入 MACA SDK 并配置环境变量：
  - MACA SDK 部署路径 `/opt/maca-$version`，同时提供 `/opt/maca` 符号链接简化访问；
  - mxdriver 资源包在 `/opt/mxdriver`，默认集成 `mx-smi` 等工具。
- 注意：启用私有运行时环境时，运行时 Pod 会**自动修改宿主机高级容器运行时配置**，必须确认这些配置处于正常状态，避免影响运行时功能。
- 与容器手工注入（`--device`、环境变量等）的区别见 [MetaX GPU 容器设备注入](../../../kernel/shared/guides/maca-container-device-injection.md)。

## 失败/反例与版本边界

- **v1/v2 字段混用**：`driver-config`/`metax-vfio-config` 属于 v1；`nodes-config`/`moduleParams` 属于 v2。混用会静默不生效或行为异常。
- **v2 覆盖错觉**：`--set-file` 指定 v2 仅当 v1 配置为空时生效；运行时需显式 `data.version: v2` 并迁移配置。
- **Pod 重建误判**：修改 driver-config 后 `metax-gpu-device` 开头的 Pod 自动重建是正常现象。
- **灰度升级示例冲突**：源说明文字的 `replicas=3` 与 YAML 的 5/8 不一致（待核实）；最大并行公式以 `max(1, ROUNDUP(maxParallel * replicas))` 为准；不要在线上升级，源文档要求集群离线。
- **固件限制**：跨 VBIOS 1.12.0.0、物理机以外/PF 以外、多机互联、非虚拟化→虚拟化均不支持；升级后必须重启才能生效（`NodeNeedReboot`）。
- **任务版本缺失**：`METAX_MACA_VERSION` 指向节点未部署版本会启动失败；节点默认版本是最新 payload 版本。
- **版本演进**：operator 在 0.11.0/0.11.2/0.14.0/0.15.3 有行为门限，文档未逐型号列出支持矩阵；卡片平台按 c500/c550 登记，不外推 C600-U，也未在真实集群验证。

## 相关卡与参考

- 要理解节点 GPU 资源注册、native/sgpu/shared/vgpu 模式与 sGPU 配额，跳到 [MetaX K8s GPU Operator：gpu-device 模式与 sGPU](metax-k8s-gpu-device-modes-and-sgpu.md)；要理解拓扑发现和 gpu-scheduler v1/v2，跳到 [MetaX K8s GPU Operator：拓扑发现与 gpu-scheduler](metax-k8s-topology-and-gpu-scheduler.md)。
- 要核对手工容器设备注入与 SDK/驱动布局，跳到 [MetaX GPU 容器设备注入](../../../kernel/shared/guides/maca-container-device-injection.md) 与 [MACA SDK 与驱动安装布局](../../hardware/guides/maca-sdk-driver-install-layout.md)；要查 `mx-smi` 字段与 `mx-exporter` 指标，跳到 [mx-smi 命令参考](../../hardware/guides/mx-smi-command-reference.md) 与 [mx-exporter 指标](../../hardware/guides/mx-exporter-metrics.md)。
- 目录入口见 [MACA 指南索引](index.md)。
- 来源清单：`sources/evidence/agent4kernel-ops/manifest.tsv`。
