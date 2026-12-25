---
type: Guide
title: MetaX K8s GPU Operator：gpu-label 标签、gpu-device 模式（native/sgpu/shared/vgpu）、拓扑评分与 sGPU 资源
description: 来自 mx-exporter/references/metrics-guide.md 的 metax-operator 组件手册：组件矩阵与 MinimalMode、podTemplateSpec 覆盖规则、gpu-label 节点标签、gpu-device 健康检查/拓扑最优分配/losses+scores 标签/vfio-gpu、sGPU/shared-gpu/vgpu 模式与 metax-device-config 全部字段、sGPU 分配（sgpu/vcore/vmemory/sgpu-qos-policy）与 driver≥2.32.0 等前提。
tags:
- task.lookup
- task.integration
- topic.architecture
- topic.deployment
- topic.hardware
- topic.parallelism
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: k8s-components
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L19-L73
- key: k8s-podtemplate
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L77-L258
- key: k8s-gpu-label
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L261-L324
- key: k8s-gpu-device
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L326-L516
- key: k8s-device-config
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L517-L811
- key: k8s-sgpu-alloc
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2341-L2572
aliases:
- metax-k8s-gpu-device-modes-and-sgpu
- MetaX K8s gpu-device 模式
- metax-device-config
- sGPU K8s 资源 quota
- vfio-gpu metax
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: k8s-components
  kind: doc
  section: 核心结论：组件与模式
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-components
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L19-L73
  note: metax-operator 组件矩阵：常规模式必选 gpu-label、gpu-device、container-runtime、driver、maca；可选 mx-exporter、topoDiscovery、gpu-scheduler、controller-exporter。MinimalMode 只保留 gpu-label、gpu-device（必选）与四个可选组件，不包含 container-runtime、driver、maca，需手动准备内核驱动和 MACA SDK。
- id: k8s-podtemplate
  kind: doc
  section: podTemplateSpec 与配置优先级
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-podtemplate
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L77-L258
  note: 每个组件 CR 的 podTemplateSpec 覆盖对应 DaemonSet/Deployment 的 Pod 模板，兼容原生 PodSpec（nodeSelector/affinity/tolerations 等）。优先级：组件级单独配置时忽略全局模板；基础类型（字符串/布尔）直接替换；集合类型数组追加、Map 合并且冲突键覆盖。安装配置优先级 --set-file > --set > values.yaml；--set-file 指定的字段为 podTemplateSpecFile（如 maca.podTemplateSpecFile=<yaml>）。离线/独占 GPU 节点的污点需通过 tolerations 显式声明。
- id: k8s-gpu-label
  kind: doc
  section: gpu-label 节点标签
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-gpu-label
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L261-L324
  note: gpu-label 配置位于 ClusterOperator CR 的 spec.gpuLabel，扫描节点 GPU 状态写 metax-tech.com/ 下标签：gpu.installed（bool，false 时其余标签都不创建）、driver.ready（bool）、gpu.driver.major/minor/patch（integer）、gpu.driver.mode（enum native=Host 管理员维护 / cloud=驱动由容器安装管理）、gpu.family、gpu.memory、gpu.product、gpu.sriov（on|off|forbidden）、gpu.vfnum（integer）。
- id: k8s-gpu-device-topology
  kind: doc
  section: gpu-device：健康检查、拓扑分配与 vfio-gpu
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-gpu-device
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L326-L516
  note: gpu-device 配置位于 spec.gpuDevice：周期健康检查把故障 GPU 上报并从 Allocatable 移除；拓扑分配优先级 MetaXLink > PCIe Switch（同时有两者按 MetaXLink；两类剩余资源都能满足时优先 MetaXLink），再尽量同 MetaXLink/PCIe Switch 聚集，最后使剩余资源尽量完整；仍无法完全避免碎片，建议按 1/2/4/8 粒度分配。节点标签 metax-tech.com/gpu.topology.scores 与 losses 为 JSON，以申请卡数为键：node1 scores {"1":0,"2":110,"3":330}、losses {"1":220,"2":220,"3":0}；node2 scores {"1":0,"2":40}、losses {"1":40,"2":0}。scores 越大通信效率越高，losses 越大碎片越多。绑定 vfio-pci 的 GPU 注册为 metax-tech.com/vfio-gpu；KubeVirt 需 featureGates ["HostDevices","GPU"] 且 permittedHostDevices 配置 pciVendorSelector 9999:4000 与 9999:4018（resourceName metax-tech.com/vfio-gpu, externalResourceProvider true），虚拟机 hostDevices 加 deviceName metax-tech.com/vfio-gpu。
- id: k8s-device-config-modes
  kind: doc
  section: gpu-device 运行模式：native/sgpu/shared/vgpu
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-device-config
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L517-L811
  note: ConfigMap metax-device-config（示例 namespace metax-operator）data version v1，含 cluster-config 与 nodes-config（YAML 字符串）；节点级配置优先于集群级，二者都无则用默认；节点配置生效/变更需几分钟，修改模式前需确保节点无业务。mode 可选 native（默认）、sgpu、shared、vgpu。公共字段：sgpuHybrid 默认 true（sgpu 模式申请整卡时分配 native 实例，仅普通任务生效）、deviceAllocationStrategy 默认 native（cdi-annotations/cdi-cri/cdi-env，仅 native 与 sgpu 支持，cdi-env 需 container-runtime）、shareNums 默认 4 最大 64（shared 模式，超过 64 自动截断）、rdmaDeviceMode 默认 disabled|exclusive。0.15.3 起配置几分钟内自动同步无需重启；之前修改 sGPUHybrid/shareNums/deviceAllocationStrategy 需重启 gpu-device。模式资源：native→metax-tech.com/gpu（开启 SRIOV 后仍上报 gpu）；sgpu→metax-tech.com/sgpu（单物理 GPU 最多 16 实例，需 container-runtime 与 HAMi 调度器或 metax-gpu-scheduler，driver≥2.32.0；源示例 allocatable 16 与 128 上下文不同，待核实节点卡数）；shared→metax-tech.com/shared-gpu（实例超额分配，仅单卡任务；示例 8 卡 shareNums 8 得 64）；vgpu→metax-tech.com/vgpu-<Product>-<Memory>（示例 vgpu-mxc500-64gb/32gb/16gb/8gb；未开 SRIOV 时数量为 0 且节点不上报，开 SRIOV vf_num=2 的 8 卡节点 vgpu-mxc500-32gb 为 16）。
- id: k8s-sgpu-allocation
  kind: doc
  section: sGPU 资源申请、QoS 与限制
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-sgpu-alloc
  - k8s-device-config
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2341-L2572
  note: sGPU 使用前提：driver 版本 ≥2.32.0，gpu-device mode 设为 sgpu；源示例集群配置 mode sgpu、sgpuHybrid false、deviceAllocationStrategy cdi-env，节点 allocatable metax-tech.com/sgpu 示例 128（上下文未给节点卡数）。任务资源 limits：metax-tech.com/sgpu 必填且值不大于节点 GPU 数量；metax-tech.com/vcore 为完整 GPU 算力百分比 1~100（缺省完整算力）；metax-tech.com/vmemory 为每张 sGPU 显存，默认 Gi、可 Mi/Gi（缺省完整显存）；示例 sgpu 1、vcore 60、vmemory 4。需设置 schedulerName metax-gpu-scheduler。调度策略经 metax-gpu-scheduler-config：gpuPolicy spread（默认）|binpack，nodePolicy binpack（默认，源文档误写 binapck）|spread；改配置后需重启 gpu-scheduler Pod。QoS annotation metax-tech.com/sgpu-qos-policy：best-effort（默认，不限制算力）、fixed-share（固定配额且不可超用）、burst-share（固定配额+空闲算力可用）。不支持 privileged 容器与 init 容器申请 sGPU。
- id: k8s-gpu-device-boundary
  kind: doc
  section: 失败/反例与版本边界
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - k8s-components
  - k8s-device-config
  - k8s-gpu-device
  - k8s-sgpu-alloc
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L646-L650
  note: 版本边界：operator 0.11.0/0.11.2/0.14.0/0.15.3 行为差异需按文档门限核对；0.15.3 前改 sGPUHybrid/shareNums/deviceAllocationStrategy 必须重启 gpu-device，0.15.3 起自动同步。风险/反例：配置模式前未清空节点业务；节点级/集群级字段优先级理解错误；把 sgpu 的 16 与 128 allocatable 示例当同一节点；未部署 container-runtime/HAMi 或 metax-gpu-scheduler 就启用 sgpu；未开 SRIOV 期待 vgpu 资源；把 shared 用于多卡任务；对 privileged/init 容器申请 sGPU；快照/字段随 operator 版本变化，源文档未逐型号列出支持矩阵（C588 等），也未在真实集群验证。
---

# MetaX K8s GPU Operator：gpu-label 标签、gpu-device 模式（native/sgpu/shared/vgpu）、拓扑评分与 sGPU 资源

## 核心结论：组件与模式

| 组件 | 常规模式 | MinimalMode |
|---|---|---|
| `gpu-label` | 必选 | 必选 |
| `gpu-device` | 必选 | 必选 |
| `container-runtime` | 必选 | 不包含 |
| `driver` | 必选 | 不包含 |
| `maca` | 必选 | 不包含 |
| `mx-exporter` | 可选 | 可选 |
| `topoDiscovery` | 可选 | 可选 |
| `gpu-scheduler` | 可选 | 可选 |
| `controller-exporter` | 可选 | 可选 |

- 常规模式安装完整组件（驱动管理、运行时、拓扑发现等）；MinimalMode 只保留最小运行组件，不包含驱动与私有运行时，需手动准备内核驱动和 MACA SDK。
- 本卡来自本地只读工作区的 `mx-exporter/references/metrics-guide.md` 组件手册；未在真实集群验证。ConfigMap/标签示例只说明字段结构；修改模式、设备分配或节点标签前需停业务并走变更评审。
- 驱动与 MACA 生命周期见 [driver 与 MACA 生命周期](metax-k8s-driver-and-maca-lifecycle.md)；调度器配置与拓扑发现见 [拓扑发现与 gpu-scheduler](metax-k8s-topology-and-gpu-scheduler.md)；对应指标见 [mx-exporter 指标](../../hardware/guides/mx-exporter-metrics.md)。

## podTemplateSpec 与配置优先级

- 每个组件 CR 都提供 `podTemplateSpec`，覆盖对应工作负载（DaemonSet/Deployment）的 Pod 模板，兼容 Kubernetes 原生 PodSpec 字段（`nodeSelector`、`affinity`、`tolerations` 等）。
- 覆盖规则：
  - 组件级单独配置时**忽略全局模板**（组件级优先）；
  - 基础类型（字符串、布尔等）直接替换；
  - 集合类型：数组追加、Map 合并（冲突键覆盖）。
- 安装配置优先级：`--set-file` > `--set` > 编辑 `values.yaml`；`--set-file` 方式指定字段 `podTemplateSpecFile`（例如 `maca.podTemplateSpecFile=<file>.yaml`）。
- 运行时可通过 `kubectl edit clusteroperators.gpu.metax-tech.com cluster-operator` 调整全局/组件级配置；离线/独占 GPU 节点的污点需在 tolerations 显式声明。配置冲突可用 `kubectl describe` 检查 Pod/DaemonSet 实际配置。

## gpu-label 节点标签

配置位于 ClusterOperator CR `spec.gpuLabel`；gpu-label 扫描节点 GPU 状态生成 `metax-tech.com/` 下标签：

| 标签 | 类型 | 含义 |
|---|---|---|
| `gpu.installed` | bool | 节点有 MetaX GPU 为 `true`，否则 `false`；为 `false` 时下列标签都不创建 |
| `driver.ready` | bool | 已安装内核驱动为 `true` |
| `gpu.driver.major` / `minor` / `patch` | integer | 内核驱动主/次/补丁版本 |
| `gpu.driver.mode` | enum | `native`：Host 上由管理员维护；`cloud`：驱动由容器安装管理 |
| `gpu.family` | string | 显卡系列 |
| `gpu.memory` | string | 显卡内存大小 |
| `gpu.product` | string | 显卡型号 |
| `gpu.sriov` | string | SR-IOV 状态：`on`、`off` 或 `forbidden` |
| `gpu.vfnum` | integer | 显卡虚拟化配置 |

## gpu-device：健康检查、拓扑分配与 vfio-gpu

配置位于 CR `spec.gpuDevice`：

- **健康检查**：周期性检查节点每个 GPU，故障资源状态上报后由 Kubernetes 从 `Allocatable` 移除，避免调度到故障卡。
- **拓扑最优分配**（按优先级）：
  1. `MetaXLink` 优先级高于 `PCIe Switch`：两卡同时存在两种连接时按 MetaXLink；两类剩余资源都能满足作业时优先 MetaXLink。
  2. 分配的 GPU 尽可能位于相同 MetaXLink 或 PCIe Switch 下。
  3. 分配后使剩余资源尽可能完整。
  - 源文档明确说明仍无法完全杜绝碎片，建议集群按 `1`、`2`、`4`、`8` 粒度分配。
- **节点拓扑标签**：`metax-tech.com/gpu.topology.scores` 与 `metax-tech.com/gpu.topology.losses` 为 JSON，以申请卡数为键；源示例：

| 节点 | scores | losses |
|---|---|---|
| node1 | `{"1":0,"2":110,"3":330}` | `{"1":220,"2":220,"3":0}` |
| node2 | `{"1":0,"2":40}` | `{"1":40,"2":0}` |

  `scores` 越大通信效率越高；`losses` 越大本次分配造成的碎片越多。

- **vfio-gpu 资源申请**：绑定 `vfio-pci` 驱动的 GPU 注册为 `metax-tech.com/vfio-gpu`。
  - KubeVirt CR 的 `featureGates` 加 `HostDevices`、`GPU`；`permittedHostDevices.pciHostDevices` 配 `pciVendorSelector: "9999:4000"` 与 `"9999:4018"`、`resourceName: "metax-tech.com/vfio-gpu"`、`externalResourceProvider: true`。
  - 虚拟机 `hostDevices` 添加 `deviceName: metax-tech.com/vfio-gpu`；启动后可在虚拟机内 `lspci | grep 9999` 看到设备（源示例 `Device 9999:4000`）。

## gpu-device 运行模式：native/sgpu/shared/vgpu

通过 ConfigMap `metax-device-config`（示例 namespace `metax-operator`）配置，`cluster-config` 与 `nodes-config` 为 YAML 字符串，`version: v1`：

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: metax-device-config
  namespace: metax-operator
data:
  version: v1
  cluster-config: |
    mode: "native"
  nodes-config: |
    - nodeName: "sample-node1"
      mode: "sgpu"
```

- 节点级配置优先于集群级；两者都无时用默认配置；配置生效/变更需几分钟（0.15.3 起自动同步无需重启；之前修改 `sGPUHybrid`、`shareNums`、`deviceAllocationStrategy` 需重启 gpu-device）。
- **修改模式前必须确保节点上没有业务运行。**
- 字段（cluster/nodes 同义，nodes 覆盖 cluster）：

| 字段 | 默认 | 取值/语义 |
|---|---|---|
| `mode` | `native` | `native` / `sgpu` / `shared` / `vgpu` |
| `sgpuHybrid` | `true` | sgpu 模式申请整卡时分配 native 实例；false 时分配 sgpu 实例；仅普通任务生效（源文：对在离线任务不生效） |
| `deviceAllocationStrategy` | `native` | `cdi-annotations` / `cdi-cri` / `cdi-env`；仅 native 与 sgpu 模式支持；cdi-cri 需 K8s 支持在 CRI 转发 CDI 请求，cdi-env 需配合 container-runtime |
| `shareNums` | `4`（最大 64） | 仅 shared 模式，实例超额分配数量；超过 64 自动截断为 64 |
| `rdmaDeviceMode` | `disabled` | `disabled` / `exclusive`（跟随 GPU 分配独占 RDMA 设备） |

### 模式与资源名

| 模式 | 注册资源 | 要点/示例 |
|---|---|---|
| `native` | `metax-tech.com/gpu` | 默认模式；开启 SRIOV 后 GPU 仍上报为 `gpu` |
| `sgpu` | `metax-tech.com/sgpu` | 单物理 GPU 最多 16 个虚拟实例；依赖 container-runtime 与 HAMi 调度器或 metax-gpu-scheduler；driver ≥ 2.32.0；示例 allocatable 16（配置示例）与 128（另一示例）上下文不同，源文未给节点卡数，待核实 |
| `shared` | `metax-tech.com/shared-gpu` | 实例超额分配；仅支持单卡任务；8 卡节点 `shareNums: 8` 示例 allocatable 64 |
| `vgpu` | `metax-tech.com/vgpu-<Product>-<Memory>` | Product 为型号、Memory 为每卡可用显存；源示例 `vgpu-mxc500-64gb/32gb/16gb/8gb`；未开 SRIOV 时各键为 0 且节点不上报；开 SRIOV `vf_num=2` 的 8 卡节点 `vgpu-mxc500-32gb` 为 16 |

## sGPU 资源申请、QoS 与限制

- 前提：`driver` 版本 ≥ 2.32.0；`gpu-device` 模式设为 `sgpu`；源示例 ConfigMap 加 `sgpuHybrid: false` 与 `deviceAllocationStrategy: "cdi-env"`，节点 `metax-tech.com/sgpu` allocatable 示例为 128（上下文未给节点卡数）。
- 任务必须使用 `schedulerName: metax-gpu-scheduler`；`limits` 资源：

| 资源 | 说明 |
|---|---|
| `metax-tech.com/sgpu` | sGPU 数量，必填，值不可大于节点 GPU 数量 |
| `metax-tech.com/vcore` | 每张 sGPU 使用完整 GPU 的算力百分比，1~100，缺省为完整算力 |
| `metax-tech.com/vmemory` | 每张 sGPU 的显存，默认单位 Gi，可指定 Mi/Gi，缺省为完整显存 |

```yaml
resources:
  limits:
    metax-tech.com/sgpu: 1
    metax-tech.com/vcore: 60
    metax-tech.com/vmemory: 4
```

- **调度策略**（`metax-gpu-scheduler-config`，修改后需手动重启 gpu-scheduler Pod）：
  - `gpuPolicy`：默认 `spread`，可选 `binpack`（尽量同 GPU / 不同 GPU）。
  - `nodePolicy`：默认 `binpack`（源文档拼写误为 `binapck`），可选 `spread`（尽量同节点 / 不同节点）。
- **QoS**：annotation `metax-tech.com/sgpu-qos-policy`：
  - `best-effort`（默认）：sGPU 不限制算力；
  - `fixed-share`：固定算力配额且不能超过；
  - `burst-share`：固定配额，GPU 有空闲算力时可使用。
- **不支持**：`privileged` 容器与 init 容器申请 sGPU 资源。
- 完整调度器 v1/v2 配置与拓扑发现见 [metax-k8s-topology-and-gpu-scheduler](metax-k8s-topology-and-gpu-scheduler.md)；sGPU 指标见 [mx-exporter 指标](../../hardware/guides/mx-exporter-metrics.md)。

## 失败/反例与版本边界

- **版本盲区**：operator 在 0.11.0/0.11.2/0.14.0/0.15.3 等版本行为有差异；0.15.3 之前改 `sGPUHybrid`/`shareNums`/`deviceAllocationStrategy` 需重启 gpu-device，之后自动同步。引用前核对集群 operator 版本与 CR 字段。
- **配置模式时未停业务**：源文档反复强调设置/切换模式前确保节点无业务。
- **示例上下文混淆**：同一份文档中 sgpu allocatable 出现 16 与 128 两个示例，节点卡数未完整写明；不得当作同一配置结果或推荐值。
- **依赖缺失**：sgpu 模式需要 container-runtime 与 HAMi/metax-gpu-scheduler；未部署就配置 sgpu 不会得到可用资源。
- **SRIOV/vgpu 误判**：vgpu 只在启用 SRIOV 的 GPU 节点上报；未开 SRIOV 时资源为 0 且节点不上报，不是插件故障。
- **shared 误用**：shared 超额分配目前仅支持单卡任务，不适用于多卡任务。
- **QoS 限制**：privileged 容器和 init 容器不支持申请 sGPU。
- **来源边界**：文档只提供 K8s 集群部署视角，未逐型号列出支持矩阵（C588 等），未在真实集群验证；卡片平台按 c500/c550 登记，不外推其他型号。

## 相关卡与参考

- 要理解 driver config v1/v2 字段、灰度升级、固件策略与 MACA 多版本，跳到 [MetaX K8s GPU Operator：driver 与 MACA 生命周期](metax-k8s-driver-and-maca-lifecycle.md)；要理解拓扑发现与 gpu-scheduler v1/v2，跳到 [MetaX K8s GPU Operator：拓扑发现与 gpu-scheduler](metax-k8s-topology-and-gpu-scheduler.md)。
- 要查 `metax_operator_*` / `mx_scheduler_sgpu_*` 指标的准确语义，跳到 [mx-exporter 指标](../../hardware/guides/mx-exporter-metrics.md)；要查原始 `mx-smi` 设备字段或 SDK/驱动布局，跳到 [mx-smi 命令参考](../../hardware/guides/mx-smi-command-reference.md) 与 [MACA SDK 与驱动安装布局](../../hardware/guides/maca-sdk-driver-install-layout.md)。
- 要对照手工容器设备注入或拓扑感知并行概念，跳到 [MetaX GPU 容器设备注入](../../../kernel/shared/guides/maca-container-device-injection.md) 与 [拓扑感知并行](../../../inference/shared/concepts/parallelism/topology-aware-parallelism.md)；目录入口见 [MACA 指南索引](index.md)。
- 来源清单：`sources/evidence/agent4kernel-ops/manifest.tsv`。
