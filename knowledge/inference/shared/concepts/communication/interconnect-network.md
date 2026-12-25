---
type: Concept
title: Interconnect and Network
description: 互连与网络代价：路径瓶颈带宽、逐跳延迟、GPUDirect 与主机中转差值、P2P 非传递性与拓扑对算法选择；SGLang v0522 P2P/NVLink 探测、PCIe-IPC 与 Mooncake 传输源码定位。
tags:
- task.design
- topic.hardware
- topic.data_movement
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-p2p
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/device_communicators/custom_all_reduce_utils.py#L149-L180
  locator: python/sglang/srt/distributed/device_communicators/custom_all_reduce_utils.py#L149-L180
  role: primary
- key: sglang-p2p-cache
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/device_communicators/custom_all_reduce_utils.py#L249-L332
  locator: python/sglang/srt/distributed/device_communicators/custom_all_reduce_utils.py#L249-L332
  role: primary
- key: sglang-nvlink
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/device_communicators/custom_all_reduce_utils.py#L354-L426
  locator: python/sglang/srt/distributed/device_communicators/custom_all_reduce_utils.py#L354-L426
  role: primary
- key: sglang-can-p2p
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/device_communicators/custom_all_reduce_utils.py#L428-L440
  locator: python/sglang/srt/distributed/device_communicators/custom_all_reduce_utils.py#L428-L440
  role: primary
- key: sglang-pcie-env
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1442-L1442
  locator: python/sglang/srt/environ.py#L1442-L1442
  role: primary
- key: sglang-pcie-doc
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/device_communicators/pcie_ipc_ar.py#L1-L25
  locator: python/sglang/srt/distributed/device_communicators/pcie_ipc_ar.py#L1-L25
  role: primary
- key: sglang-disagg-ib
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/disagg.py#L68-L83
  locator: python/sglang/srt/arg_groups/fields/disagg.py#L68-L83
  role: primary
- key: sglang-mooncake
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/device_communicators/mooncake_transfer_engine.py#L131-L140
  locator: python/sglang/srt/distributed/device_communicators/mooncake_transfer_engine.py#L131-L140
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/communication.py
  role: evidence
  locator: interconnect_network
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/communication/interconnect-network.md
  locator: knowledge/generic/mechanisms/communication/interconnect-network.md
  role: reference
aliases:
- mechanism.communication.interconnect
- NVLink
- PCIe
- InfiniBand
- RoCE
- GPUDirect RDMA
- topology
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: network-path-model
  kind: doc
  section: 第一性原理与网络模型
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: interconnect_network
  note: 路径最小带宽、逐跳延迟、GPUDirect 两倍差与 P2P 非传递性；算例由脚本断言。
- id: network-sglang-probes
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-p2p
  - sglang-p2p-cache
  - sglang-nvlink
  - sglang-can-p2p
  locator: custom_all_reduce_utils.py:149-180,249-332,354-426,428-440
  note: P2P 实际探测并缓存；NVLink 全对检查与跨节点 clique 一致性判定。
- id: network-sglang-transport
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-pcie-env
  - sglang-pcie-doc
  - sglang-disagg-ib
  - sglang-mooncake
  locator: environ.py:1442; pcie_ipc_ar.py:1-25; fields/disagg.py:68-83; mooncake_transfer_engine.py:131-140
  note: PCIe-IPC opt-in 且面向无 NVLink 主机；PD 默认 Mooncake，MC_FORCE_TCP 可强制 TCP。
---
## 问题与边界

集合通信或 KV 传输的代价由最慢跳的带宽、逐跳延迟、是否经过主机内存以及拓扑团结构共同决定；只看单条链路规格会严重高估。常见症状：跨节点组吞吐被节点间链路封顶、P2P/NVLink 检测与驱动报告不一致、KV 传输在有 RDMA 的机器上回退 TCP、同机 PCIe 拓扑上集合通信远慢于预期。本卡给出网络代价模型与 SGLang v0522 的拓扑探测/传输选择边界；不声明具体硬件带宽。

## 第一性原理与网络模型

- **有效带宽是路径最小跳带宽**：跨节点组受节点间链路限制，即使节点内是高速 NVLink；多 GPU 共享 NIC 时每 GPU 可用带宽再按活跃流分摊。
- **延迟逐跳累加**：PCIe 交换、NIC store-and-forward、主机协议栈都计入；one-shot 只付一次路径延迟，ring 每轮都付。
- **GPUDirect RDMA**：允许 NIC 直接读写设备显存，路径字节 \(S\)；无 GPUDirect 时数据经主机 bounce buffer，同 \(S\) 字节要 traversing PCIe 两次（约 \(2S\)），再加 CPU 拷贝。
- **P2P 非传递性**：GPU A 与 B、B 与 C 可 P2P 不代表 A 与 C 可 P2P；驱动报告可能错误，必须实际探测并缓存（按可见设备集合区分缓存键）。
- **拓扑决定算法**：全 NVLink 团适合多播/one-shot/对称内存；PCIe 树适合最小生成集上的 ring 或专用 PCIe-IPC 内核；跨节点同 NVLink 域（MNNVL）可用对称内存；否则走分层/分层集合通信。

时间模型：
\[
T_{path}\approx bytes\cdot\max_{hops}\frac{1}{B_{hop}}+\sum_{hops}\delta_{hop}\ (\text{+ 协议/排队项})
\]

## 数值算例

取 \(S=128\) MiB、PCIe 25 GB/s、NIC 50 GB/s、NVLink 400 GB/s（均为假设值）：

- 节点内 NVLink：\(134{,}217{,}728/400\text{ GB/s}=0.3355\) ms；
- 经 NIC 的 GPUDirect RDMA：受 min(PCIe 25, NIC 50)=25 GB/s 限制，\(S/25\text{ GB/s}=5.3687\) ms；
- 主机中转：\(2S/25\text{ GB/s}=10.7374\) ms，恰为直接路径两倍（尚未计主机拷贝/上下文切换）。
- 共享 NIC：一张 25 GB/s NIC 给 2 个活跃 GPU 时每 GPU 约 12.5 GB/s；总吞吐不因多卡而增加。
- 逐跳延迟：假设 3 跳、每跳 2 us，单次路径多 6 us；ring 14 轮若每轮都跨这些跳，延迟项比 one-shot 多 \(13\times6=78\) us（合计 ring 侧 84 us vs one-shot 6 us），小消息时足以改变算法优劣。

以上由 `communication.py::interconnect_network` 断言核对。

## 机制与边界

- **探测而非信任**：P2P 能力通过真实打开对端 IPC 句柄/访问测试确认；NVLink 拓扑通过 NVML 对所有有序对检查一跳 P2P 状态；跨节点团通过 fabric clique 查询并全 gather 一致性判定。探测结果按可见设备集合缓存，避免换卡/换进程后沿用旧矩阵。
- **PCIe-IPC 专用内核**：面向无 NVLink、无多播、所有对端经 CPU root complex 的机器，内核把推送分阶段以避免多块并发写导致的拥塞；依赖 FlashInfer、bf16 限制、world size 与 autotune 缓存；在 NVLink 主机上不应抢占自定义 all-reduce。
- **PD 传输后端**：Mooncake 是默认分离传输后端，NIXL 为备选；IB 设备配置支持单设备、逗号列表、每 GPU JSON 映射或 JSON 文件；`MC_FORCE_TCP=1` 会清空 HCA 强制 TCP 回退（常被误认为 RDMA 故障）。NIXL/UCX 的 `UCX_NET_DEVICES` 非空时优先于 CLI 的 IB 设备参数。
- **失败回退是可观测的**：拓扑不满足时通常静默回退到 NCCL/torch.distributed/TCP，功能正确但性能骤降，必须检查实际选中的后端。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 实际 P2P 探测 `can_actually_p2p`：`python/sglang/srt/distributed/device_communicators/custom_all_reduce_utils.py:149-180`；`gpu_p2p_access_check` 使用按 `CUDA_VISIBLE_DEVICES` 命名的缓存文件并在未命中时探测：`python/sglang/srt/distributed/device_communicators/custom_all_reduce_utils.py:249-332`；`can_p2p` 遍历所有对端并在 `SGLANG_SKIP_P2P_CHECK=1` 时退化为信任驱动报告：`python/sglang/srt/distributed/device_communicators/custom_all_reduce_utils.py:428-440`。
- `is_full_nvlink` 对所有有序 GPU 对查询 NVML NVLink P2P 状态，失败或非 OK 即返回 False：`python/sglang/srt/distributed/device_communicators/custom_all_reduce_utils.py:354-394`；`is_one_nvlink_clique` 通过 `_gpu_fabric_clique` 与 all-gather object 判断所有 rank 是否在同一 NVLink fabric clique（跨节点 MNNVL 域），查询失败或节点不一致返回 False：`python/sglang/srt/distributed/device_communicators/custom_all_reduce_utils.py:396-426`。
- PCIe-IPC 启用开关 `SGLANG_ENABLE_PCIE_IPC_ALLREDUCE` 默认 False：`python/sglang/srt/environ.py:1442`；模块说明其目标是 switch-free intra-node 主机、经 CPU root complex 且无多播，内核采用分阶段推送与 4+4 岛分解减少跨 socket 流量：`python/sglang/srt/distributed/device_communicators/pcie_ipc_ar.py:1-25`（源码头注释中的单机对比数字未在本卡引用或外推）。
- 分离传输后端默认 `"mooncake"`，IB 设备可单/列表/每 GPU JSON/JSON 文件：`python/sglang/srt/arg_groups/fields/disagg.py:68-83`；`MC_FORCE_TCP=1` 设置 `ib_device=""` 走 TCP：`python/sglang/srt/distributed/device_communicators/mooncake_transfer_engine.py:131-140`。

## 失效模式与反例

- **有 NVLink 却未启用 custom AR**：跑实际 P2P 探测并检查缓存矩阵；换可见设备集合后旧缓存可能残留。
- **有 RDMA 却走 TCP**：检查 `--disaggregation-ib-device`/每 GPU 映射、进程是否能看到 HCA、`MC_FORCE_TCP` 与 `UCX_NET_DEVICES` 优先级。
- **跨节点对称内存/多播被拒**：NVML/fabric clique 检查失败，组不在同一 NVLink 域；不要强行假定 MNNVL 可用。
- **多节点 TP 传输挂起/慢**：每 rank NIC 分配不匹配或共享 NIC 过载；按路径 min 带宽与活跃流分摊估算。
- **小消息选 ring 跨多跳**：逐跳延迟按轮数放大；应减少轮数或尽量把组限制在单跳域内。
- **host-staged 带宽减半而误判链路故障**：无 GPUDirect 时 PCIe 往返两次，属机制而非链路规格下降。

## 未验证项与限制

本卡不声明任何具体 GPU、NVLink、InfiniBand/RoCE 或 PCIe 代际的实测带宽/延迟；数值均为假设算例。pcie_ipc_ar 源码头中的对比结果是仓库作者记录，本卡未复现也不外推。未在本地固定源码核验的 vLLM 行号不纳入证据。

## 相关概念

- [Collective Algorithms](collective-algorithms.md)
- [P/D Transfer Optimization](../disaggregation/pd-transfer-optimization.md)
- [Communication Metrics](../observability/communication-metrics.md)
- [Communication Primitives](communication-primitives.md)
- [Topology-Aware Parallelism](../parallelism/topology-aware-parallelism.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.communication.interconnect`（`knowledge/generic/mechanisms/communication/interconnect-network.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
