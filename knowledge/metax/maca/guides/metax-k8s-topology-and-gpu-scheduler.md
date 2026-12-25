---
type: Guide
title: MetaX K8s GPU 拓扑发现（config/dragonfly/switchbox）与 gpu-scheduler v1/v2 调度语义
description: metax-operator 的 topoDiscovery 三模式（ConfigMap 层级规则与节点标签、dragonfly :9001/cluster_status、switchbox :9001/node_group 与 SuperNodeAbnormal 事件）及 gpu-scheduler v1（Extender gpu-aware+weight.score/loss）与 v2（scheduling framework、GPUAware/sGPU 插件、schedulerName、gpuPolicy/nodePolicy、ignoredResources、重启生效、QoS、metrics 服务）配置与语义。
tags:
- task.lookup
- task.integration
- topic.architecture
- topic.deployment
- topic.parallelism
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: topo-config
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1720-L1859
- key: topo-dragonfly
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1860-L1915
- key: topo-switchbox
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1916-L2009
- key: sched-common
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2012-L2080
- key: sched-v1
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2081-L2195
- key: sched-v2
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2196-L2340
- key: sched-sgpu
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2341-L2572
- key: sched-metrics
  role: reference
  resource: sources/evidence/agent4kernel-ops/manifest.tsv
  observation: obs-agent4kernel-ops-manifest-20261221
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2576-L2676
aliases:
- metax-k8s-topology-and-gpu-scheduler
- topoDiscovery dragonfly switchbox
- metax-gpu-scheduler v2
- gpu-aware Extender
- metax-gpu-scheduler-config
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: k8s-topo-config
  kind: doc
  section: topoDiscovery：config 模式
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - topo-config
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1720-L1859
  note: topoDiscovery 通过 --set topoDiscovery.enabled=true 启用并指定 mode（config/dragonfly/switchbox）；手动 ConfigMap 配置优先级高于自动发现。config 模式用 --set topoDiscovery.mode=config；源文档一处写修改 ConfigMap metax-topo-master-config（L1744），另一处写组件生成 topo-master-config（L1763），名称不一致待核实。ConfigMap JSON 规则：同层节点 kind 一致且 child 数量相同；name 非空且唯一；最底层 kind 必须为 node 且节点在集群存在。源示例层级 switchbox → dragonfly → node（8 节点）；生效后节点标签 metax-tech.com/topology.nodegroup-<kind>=<name>，如 nodegroup-switchbox=switchbox-1、nodegroup-dragonfly=dragonfly-1，几分钟内可见。
- id: k8s-topo-dragonfly
  kind: doc
  section: topoDiscovery：dragonfly 模式
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - topo-dragonfly
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1860-L1915
  note: dragonfly 模式用 --set topoDiscovery.mode=dragonfly 开启；验证：TOPO_MASTER_IP=$(kubectl get pod -n metax-gpu -owide | grep topo-master | awk '{print $6}'); curl $TOPO_MASTER_IP:9001/cluster_status。返回字段：status（init 未开始 / training 发现中 / ready 完成）、total_node、gpu_node、ready_node、node_group_number（一个节点组中节点数量）。示例两节点一组输出 status ready、total_node 2、gpu_node 2、ready_node 2、node_group_number 2。注意：集群内所有 GPU 节点都必须满足 dragonfly 拓扑，否则 gpu_node 与 ready_node 不相等，status 会一直是 training；ConfigMap 手动配置仍具有更高优先级。
- id: k8s-topo-switchbox
  kind: doc
  section: topoDiscovery：switchbox 模式
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - topo-switchbox
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L1916-L2009
  note: switchbox 模式用 --set topoDiscovery.mode=switchbox 开启；安装时必须配置 cluster manager 的地址和用户密码，否则拓扑组件无法正常工作。验证：curl $TOPO_MASTER_IP:9001/node_group（同 dragonfly 的 TOPO_MASTER_IP 取法）。返回嵌套数组，每级含 name、kind（switchbox/dragonfly/node）、child、status（Ready/NotReady）；示例两节点一个 dragonfly 组、两个 dragonfly 一个 switchbox 组。告警语义：cluster manager 上报 SuperNodeAbnormal 事件；switchbox 重启/异常时对应 switchbox 节点组置 NotReady，告警消失恢复 Ready；GPU 服务器或 GPU 链路异常时对应节点置 NotReady，告警消失且链路恢复正常后恢复 Ready。
- id: k8s-sched-common-v1
  kind: doc
  section: gpu-scheduler v1（Extender）
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - sched-common
  - sched-v1
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2012-L2195
  note: CR spec.gpuScheduler：deploy 默认 false；version 默认 v1，可选 v2；用 v1 时 v1 配置生效、v2 配置失效，反之亦然。v1 镜像示例 kube-scheduler v1.27.16 + gpu-aware 0.15.3（v2 镜像 gpu-scheduler 0.15.3，metricsPort 默认 31680）。v1 基于原生 kube-scheduler 的 Extender 插件 gpu-aware（标准 HTTP 接口默认端口 8080）：kube-scheduler 执行原生过滤后调用 gpu-aware 做 GPU 资源过滤与优先级排序；权重在 ConfigMap metax-gpu-scheduler-config（同时含 leaderElection/profiles/Extender URL/TLS 等）：weight.score 通信分数权重（越大越倾向通信高效节点）、weight.loss 资源损失权重（越大越规避碎片化节点）。修改配置 5-10 分钟内自动同步，无需重启；需集群 Admin 权限独立部署（Operator 权限不足无法管理）；需提前部署 driver 与 maca 组件；仅允许通过 Helm 修改 kube-scheduler.image 与 gpu-aware.image 版本；卸载只支持整体卸载 metax-operator。
- id: k8s-sched-v2
  kind: doc
  section: gpu-scheduler v2（scheduling framework）与 sGPU 调度
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - sched-v2
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2196-L2340
  note: 'v2 用 --set gpuScheduler.deploy=true --set gpuScheduler.version=v2 开启，基于 scheduling framework，实现 GPU 拓扑感知与 sGPU 调度。使用其特性需在任务 Pod 指定 schedulerName: metax-gpu-scheduler。配置在 ConfigMap metax-gpu-scheduler-config 的 data gpu-scheduler-config（KubeSchedulerConfiguration，apiVersion kubescheduler.config.k8s.io/v1）：leaderElection leaderElect false、resourceName metax-gpu-scheduler、resourceNamespace metax-operator；profiles schedulerName metax-gpu-scheduler，plugins multiPoint enabled GPUAware 与 sGPU；pluginConfig GPUAware args score/loss（示例 score 1、loss 0.5，仅示例值不是推荐调参）、sGPU schedulingPolicy gpuPolicy/nodePolicy、NodeResourcesFit ignoredResources [metax-tech.com/sgpu, metax-tech.com/vcore, metax-tech.com/vmemory]。修改配置后必须手动重启 gpu-scheduler Pod 生效。'
- id: k8s-sched-sgpu-metrics
  kind: doc
  section: gpu-scheduler v2（scheduling framework）与 sGPU 调度
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - sched-sgpu
  - sched-metrics
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2341-L2572
  note: sGPU 调度相关：gpuPolicy 默认 spread、可选 binpack（尽量不同/同一 GPU）；nodePolicy 默认 binpack（源文档拼写误为 binapck）、可选 spread（尽量同/不同节点）；配置改后需重启 gpu-scheduler Pod。QoS annotation metax-tech.com/sgpu-qos-policy：best-effort（默认）、fixed-share、burst-share。sGPU 申请资源 metax-tech.com/sgpu（必填）、vcore 1~100%、vmemory Gi/Mi；不支持 privileged 容器与 init 容器。metrics 服务端口 spec.gpuScheduler.v2.metricsPort 默认 31680，暴露 8 个 mx_scheduler_sgpu_* 指标（device/container 的 memory/core/instance total/allocated）与标签 node_name、gpu_uuid、pci_bus_id、device_healthy、pod_namespace、pod_name、container_name、sgpu_uuid、qos；Prometheus 抓取示例 job metax-gpu-scheduler-metrics（https、insecure_skip_verify、serviceaccount token、service 发现限定 metax-operator）。
- id: k8s-sched-boundary
  kind: doc
  section: 配置生效、重启与失败/反例
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - topo-config
  - sched-common
  - sched-v1
  - sched-v2
  - sched-sgpu
  locator: metax_atomic_skills/skills/mx-exporter/references/metrics-guide.md#L2141-L2194
  note: 常见反例：把 topoDiscovery 的 ConfigMap 名称 metax-topo-master-config 与 topo-master-config 当成同一个（源文不一致，待核实）；config 模式违反同层 kind 一致/child 数相同/name 唯一/叶子为现存 node 任一条；dragonfly 有 GPU 节点不满足拓扑却期待 ready；switchbox 未配 cluster manager 地址与密码；v1/v2 配置混用（version 决定另一套失效）；修改 v2 配置后不重启 gpu-scheduler（v1 是 5-10 分钟自动同步，v2 需手动删除 Pod 重启）；在 v1 期待只改 Helm 与 ConfigMap 之外字段；把 pluginConfig 的 loss 0.5/score 1 当推荐调参；忽略 v1 需集群 Admin 与 driver/maca 前置；忽略 nodePolicy 默认值拼写笔误 binapck。文档只给示例值，未在真实集群验证；平台按 c500/c550 登记，不外推 C600-U。
---

# MetaX K8s GPU 拓扑发现（config/dragonfly/switchbox）与 gpu-scheduler v1/v2 调度语义

## 核心结论：拓扑发现与调度器分工

- `topoDiscovery`：自动发现或手动配置集群节点拓扑，写节点标签 `metax-tech.com/topology.nodegroup-*`，为 GPU 拓扑感知调度提供节点分组；三种模式 `config` / `dragonfly` / `switchbox`，手动 ConfigMap 优先级更高。
- `gpu-scheduler`：`v1` 基于原生 kube-scheduler + Extender 插件 `gpu-aware`（HTTP 默认 8080），提供拓扑感知的过滤与优先级；`v2` 基于 scheduling framework（schedulerName `metax-gpu-scheduler`），支持拓扑感知 + sGPU 调度 + metrics 服务（默认 31680）。
- 本卡来自本地只读工作区 `mx-exporter/references/metrics-guide.md`；文档示例未在真实集群验证。拓扑与调度器配置会改变集群调度和节点标签，以下 YAML/命令仅说明字段与生效方式，不构成执行步骤。
- 要核对 sGPU 资源申请与 `gpu-device` 模式，跳转到 [gpu-device 模式与 sGPU](metax-k8s-gpu-device-modes-and-sgpu.md)；driver/MACA 生命周期见 [driver 与 MACA 生命周期](metax-k8s-driver-and-maca-lifecycle.md)；指标语义见 [mx-exporter 指标](../../hardware/guides/mx-exporter-metrics.md)。

## topoDiscovery：config 模式

- 启用：`--set topoDiscovery.enabled=true` 且 `--set topoDiscovery.mode=config`。
- 配置载体名称在源文档中前后不一致：一处写修改名为 `metax-topo-master-config` 的 ConfigMap（L1744），另一处写拓扑组件部署后生成 `topo-master-config`（L1763）——待核实，实际以集群内生成的 ConfigMap 为准。
- ConfigMap 多层级分组规则：
  - 同层级节点的 `kind` 必须一致，且 `child` 下节点数量相同；
  - `name` 必须非空且唯一；
  - 最底层节点 `kind` 必须是 `node`，且该节点在集群中存在。
- 源示例拓扑结构：`switchbox-1`（kind switchbox）下有两个 `dragonfly`（各含 2 个 node），共 8 节点；生效后（传递需几分钟）节点标签示例：

| 节点 | 标签 |
|---|---|
| sample-node1 | `metax-tech.com/topology.nodegroup-switchbox=switchbox-1`、`metax-tech.com/topology.nodegroup-dragonfly=dragonfly-1` |
| sample-node3 | `...-switchbox=switchbox-1`、`...-dragonfly=dragonfly-2` |
| sample-node5 | `...-switchbox=switchbox-2`、`...-dragonfly=dragonfly-3` |

## topoDiscovery：dragonfly 模式

- 启用：`--set topoDiscovery.mode=dragonfly`；用于 dragonfly 架构拓扑发现。
- 验证接口：

```bash
TOPO_MASTER_IP=$(kubectl get pod -n metax-gpu -owide | grep topo-master | awk '{print $6}')
curl $TOPO_MASTER_IP:9001/cluster_status
```

响应字段：

| 字段 | 含义 |
|---|---|
| `status` | `init` 未开始 / `training` 发现中 / `ready` 完成 |
| `total_node` | 集群所有节点数 |
| `gpu_node` | GPU 节点数 |
| `ready_node` | 已完成拓扑发现的节点数 |
| `node_group_number` | 一个节点组中的节点数量 |

- 示例（两节点一组）：`{"status":"ready","total_node":2,"gpu_node":2,"ready_node":2,"node_group_number":2}`。
- **失败反例**：集群内所有 GPU 节点都必须满足 dragonfly 拓扑，否则 `gpu_node` 与 `ready_node` 不相等，`status` 会一直停在 `training`。
- dragonfly 模式同样支持 ConfigMap 手动配置，且手动配置优先级更高（规则见 config 模式）。

## topoDiscovery：switchbox 模式

- 启用：`--set topoDiscovery.mode=switchbox`；**安装时必须配置 cluster manager 的地址和用户密码**，否则拓扑组件无法正常工作。
- 验证接口：`curl $TOPO_MASTER_IP:9001/node_group`（`TOPO_MASTER_IP` 取法同上）。
- 返回嵌套数组（示例：一个 switchbox 含两个 dragonfly、每个 dragonfly 含两个 node），每级字段：`name`、`kind`（`switchbox`/`dragonfly`/`node`）、`child`、`status`（`Ready`/`NotReady`）。
- 告警与状态联动：
  - cluster manager 上报告警时，拓扑组件在集群中上报 `SuperNodeAbnormal` 事件；
  - switchbox 重启或异常：对应 switchbox 节点组置 `NotReady`，告警消失后恢复 `Ready`；
  - GPU 服务器异常或 GPU 链路异常：对应节点置 `NotReady`，告警消失且链路恢复正常后恢复 `Ready`。

## gpu-scheduler v1（Extender）

### CR 与部署

```yaml
spec:
  gpuScheduler:
    deploy: true
    version: v1          # 默认 v1；可选 v2
    v1:
      image: {name: kube-scheduler, version: v1.27.16, ...}
      gpuAware: {name: gpu-aware, version: 0.15.3, ...}
    v2:
      image: {name: gpu-scheduler, version: 0.15.3, ...}
      metricsPort: 31680
```

- `deploy` 默认 `false`；`version` 默认 `v1`，可选 `v2`；使用 v1 时 v1 配置生效、v2 配置失效，反之亦然。
- 部署要求：需要集群 **Admin 权限**（Operator 因权限不足无法管理）；使用 `gpuScheduler.deploy=true` 启用；需提前部署 `driver` 与 `maca` 组件；仅允许通过 Helm 修改 `kube-scheduler.image` 与 `gpu-aware.image` 版本；卸载只支持整体卸载 metax-operator。
- 运行机制：kube-scheduler 执行原生过滤（节点标签、资源配额、反亲和等），再调用 gpu-aware 插件完成 GPU 专属过滤（按需求与节点 GPU 属性/可用 VF 数/固件版本等）与优先级排序，返回节点优先级列表；gpu-aware 提供标准 Extender 接口（filter/prioritize，**默认端口 8080**），显式管理 `metax-tech.com/gpu` 资源。
- 权重配置在 ConfigMap `metax-gpu-scheduler-config`（含原生调度器配置如 `leaderElection`/`profiles` 与 Extender 参数 URL/TLS）：
  - `weight.score`：通信分数权重，越大越倾向通信高效节点；
  - `weight.loss`：资源损失权重，源文表述为越大越规避碎片化节点。
- 配置更新：修改 `metax-gpu-scheduler-config` 后 **5–10 分钟内自动同步**到所有节点，无需重启组件。

## gpu-scheduler v2（scheduling framework）与 sGPU 调度

### 启用与任务要求

```bash
helm install oci://DOMAIN/PROJECT/metax-operator ... \
  --set gpuScheduler.deploy=true --set gpuScheduler.version=v2
```

- 只有任务 Pod 指定 `schedulerName: metax-gpu-scheduler` 才会使用 v2 特性。
- 配置位于 ConfigMap `metax-gpu-scheduler-config` 的 `data.gpu-scheduler-config`（KubeSchedulerConfiguration，`apiVersion: kubescheduler.config.k8s.io/v1`）：

```yaml
profiles:
- schedulerName: metax-gpu-scheduler
  plugins:
    multiPoint:
      enabled:
      - name: GPUAware
      - name: sGPU
  pluginConfig:
  - args: {score: 1, loss: 0.5}
    name: GPUAware
  - args:
      schedulingPolicy:
        gpuPolicy: spread
        nodePolicy: binpack
    name: sGPU
  - args:
      ignoredResources:
      - metax-tech.com/sgpu
      - metax-tech.com/vcore
      - metax-tech.com/vmemory
    name: NodeResourcesFit
```

- `leaderElection` 示例：`leaderElect: false`、`resourceName: metax-gpu-scheduler`、`resourceNamespace: metax-operator`。
- 权重：`score` 通信分数权重、`loss` 资源损失权重；**示例中的 `score: 1`、`loss: 0.5` 只是示例值，不是推荐调参**。
- **修改配置后必须手动重启 gpu-scheduler Pod**（如 `kubectl delete pod -n metax-operator <gpu-scheduler-pod>`），与 v1 的自动同步不同。
- 节点资源过滤示例：`ignoredResources` 忽略 `metax-tech.com/sgpu`、`vcore`、`vmemory`（由 sGPU 插件自行处理）。

### sGPU 调度策略与 QoS

- `gpuPolicy`：默认 `spread`（尽量把任务分到不同 GPU），可选 `binpack`（尽量同 GPU）。
- `nodePolicy`：默认 `binpack`（尽量同节点；源文档默认值文字误拼为 `binapck`），可选 `spread`（尽量不同节点）。
- QoS annotation `metax-tech.com/sgpu-qos-policy`：
  - `best-effort`（默认）：不限制算力；
  - `fixed-share`：固定配额，不可超用；
  - `burst-share`：固定配额，GPU 有空闲算力时可使用。
- sGPU 任务资源：`metax-tech.com/sgpu`（必填）、`metax-tech.com/vcore`（1–100%）、`metax-tech.com/vmemory`（默认 Gi，可 Mi/Gi）；**不支持 privileged 容器与 init 容器申请 sGPU**。资源/模式细节见 [metax-k8s-gpu-device-modes-and-sgpu](metax-k8s-gpu-device-modes-and-sgpu.md)。

### metrics 服务

- 端口由 `spec.gpuScheduler.v2.metricsPort` 指定，**默认 31680**。
- 暴露 8 个指标：`mx_scheduler_sgpu_device_memory_total`、`mx_scheduler_sgpu_device_core_total`、`mx_scheduler_sgpu_device_instance_total`、`mx_scheduler_sgpu_device_memory_allocated`、`mx_scheduler_sgpu_device_core_allocated`、`mx_scheduler_sgpu_container_memory_allocated`、`mx_scheduler_sgpu_container_core_allocated`、`mx_scheduler_sgpu_container_instance_allocated`。
- 标签：`node_name`、`gpu_uuid`、`pci_bus_id`、`device_healthy`、`pod_namespace`、`pod_name`、`container_name`、`sgpu_uuid`、`qos`。
- Prometheus 抓取示例：job `metax-gpu-scheduler-metrics`，`scheme: https`、`insecure_skip_verify: true`、`bearer_token_file: /var/run/secrets/kubernetes.io/serviceaccount/token`，`kubernetes_sd_configs` role `service` 限定 `metax-operator`，relabel 保留 service 名 `metax-gpu-scheduler-metrics`。指标语义摘要与 controller-exporter 见 [mx-exporter 指标](../../hardware/guides/mx-exporter-metrics.md)。

## 配置生效、重启与失败/反例

| 组件/版本 | 配置变更生效方式 | 易错点 |
|---|---|---|
| topoDiscovery config | 修改 ConfigMap 后几分钟节点打标签 | ConfigMap 名源文两处不一致（`metax-topo-master-config` vs `topo-master-config`） |
| topoDiscovery dragonfly | 自动发现；ConfigMap 优先 | 非全部 GPU 节点满足拓扑则 `status` 永远 `training` |
| topoDiscovery switchbox | 自动发现；需 cluster manager 地址与用户密码 | 未配置 cluster manager 导致组件无法工作；`SuperNodeAbnormal` 事件需看告警 |
| gpu-scheduler v1 | 修改 `metax-gpu-scheduler-config` 5–10 分钟自动同步，无需重启 | v1/v2 配置混用；需要 Admin；需先部署 driver+maca |
| gpu-scheduler v2 | 修改配置后**手动重启** gpu-scheduler Pod | 忘记设置 `schedulerName: metax-gpu-scheduler`；把示例 loss 0.5/score 1 当推荐值；`nodePolicy` 默认值文档拼写 `binapck` |

- **配置互斥**：CR `gpuScheduler.version` 决定 v1/v2 哪套生效，另一套配置失效；不要把 v1 的 `weight.score/loss` 位置与 v2 的 `pluginConfig` 字段混写。
- **前置缺失**：v1 需 driver 与 maca 组件已部署（否则 GPU 资源状态无法被识别）；v1 独立部署需要集群 Admin 权限。
- **示例非推荐**：pluginConfig 的 `loss: 0.5`、`score: 1` 与拓扑标签示例数值都不是调参建议；源文未给出性能验证结论。
- **依赖边界**：文档只给示例，未在真实集群验证；未列逐型号支持矩阵，卡片平台按 c500/c550 登记，不外推 C600-U。
- **来源边界**：本地只读工作区 `metrics-guide.md`。

## 相关卡与参考

- 要理解 `gpu-device` 的运行模式、资源注册与 sGPU 配额，跳到 [MetaX K8s GPU Operator：gpu-device 模式与 sGPU](metax-k8s-gpu-device-modes-and-sgpu.md)；要理解 driver/MACA 生命周期与配置 v1/v2，跳到 [MetaX K8s GPU Operator：driver 与 MACA 生命周期](metax-k8s-driver-and-maca-lifecycle.md)。
- 要查调度器/控制器指标语义或原始设备字段，跳到 [mx-exporter 指标](../../hardware/guides/mx-exporter-metrics.md) 与 [mx-smi 命令参考](../../hardware/guides/mx-smi-command-reference.md)；要理解框架侧拓扑感知并行，跳到 [拓扑感知并行](../../../inference/shared/concepts/parallelism/topology-aware-parallelism.md)。
- 目录入口见 [MACA 指南索引](index.md)。
- 来源清单：`sources/evidence/agent4kernel-ops/manifest.tsv`。
