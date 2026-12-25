---
type: Guide
title: 'mccl-nccl 图子系统：MetaxLink 拓扑发现、BFS 路径预计算、Ring/Tree 图搜索与 MSCCL 解释器'
description: '固定源码 mccl-nccl@157bc6bb 的 graph/MSCCL 子系统审计：maca_smi 的 MetaxLink 发现与 XML <metaxlink>、mcclTopoAddMetaxLink 与 C500_METAXLINK_WIDTH=46.0、BFS 路径带宽/类型预计算、P2P/GDR/PXN 与 allMetaxLink 判定（LL128 只在 METAXLINK_ALL 开放）、site 搜索 speedArray/timeout 与 Ring/Tree 构建、NCCL_TOPO_FILE/NCCL_GRAPH_FILE/NCCL_RINGS/MCCL_TREES 覆盖、XML 导入 metaxLink/metaxlink 大小写不匹配、MSCCL XML 算法/解释器/flag 协议与 barrier() 缺少 MACA 分支；status draft，源码核验、未上机。'
tags:
- task.lookup
- task.validation
- topic.architecture
- topic.parallelism
- topic.performance
- topic.hardware
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mccl-topo-h
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/topo.h#L16-L269
  locator: src/graph/topo.h
  role: header
- key: mccl-graph-h
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/include/graph.h#L30-L128
  locator: src/include/graph.h
  role: header
- key: mccl-xml-h
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/xml.h#L17-L51
  locator: src/graph/xml.h
  role: header
- key: mccl-xml-gpu
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/xml.cc#L636-L729
  locator: src/graph/xml.cc
  role: implementation
- key: mccl-xml-handlers
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/xml.cc#L181-L282
  locator: src/graph/xml.cc
  role: implementation
- key: mccl-xml-graph
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/xml.cc#L984-L1034
  locator: src/graph/xml.cc
  role: implementation
- key: mccl-topo-metaxlink
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/topo.cc#L579-L629
  locator: src/graph/topo.cc
  role: implementation
- key: mccl-topo-system
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/topo.cc#L770-L880
  locator: src/graph/topo.cc
  role: implementation
- key: mccl-paths-p2p
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/paths.cc#L278-L370
  locator: src/graph/paths.cc
  role: implementation
- key: mccl-paths-gdr
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/paths.cc#L394-L470
  locator: src/graph/paths.cc
  role: implementation
- key: mccl-paths-compute
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/paths.cc#L617-L732
  locator: src/graph/paths.cc
  role: implementation
- key: mccl-paths-trim
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/paths.cc#L736-L835
  locator: src/graph/paths.cc
  role: implementation
- key: mccl-paths-channels
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/paths.cc#L845-L900
  locator: src/graph/paths.cc
  role: implementation
- key: mccl-search-linktype
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/search.cc#L1288-L1347
  locator: src/graph/search.cc
  role: implementation
- key: mccl-search-timeouts
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/search.cc#L296-L315
  locator: src/graph/search.cc
  role: implementation
- key: mccl-search-speed
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/search.cc#L896-L911
  locator: src/graph/search.cc
  role: implementation
- key: mccl-search-compute
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/search.cc#L915-L1121
  locator: src/graph/search.cc
  role: implementation
- key: mccl-search-xml
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/search.cc#L760-L879
  locator: src/graph/search.cc
  role: implementation
- key: mccl-search-rec
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/search.cc#L404-L690
  locator: src/graph/search.cc
  role: implementation
- key: mccl-rings
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/rings.cc#L22-L57
  locator: src/graph/rings.cc
  role: implementation
- key: mccl-trees
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/trees.cc#L31-L108
  locator: src/graph/trees.cc
  role: implementation
- key: mccl-connect
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/connect.cc#L17-L220
  locator: src/graph/connect.cc
  role: implementation
- key: mccl-rome-parse
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/rome_models.cc#L897-L1005
  locator: src/graph/rome_models.cc
  role: implementation
- key: mccl-msccl-impl
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/msccl_kernel_impl.h#L1-L434
  locator: src/device/msccl_kernel_impl.h
  role: implementation
- key: mccl-msccl-struct
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/include/msccl/msccl_struct.h#L16-L258
  locator: src/include/msccl/msccl_struct.h
  role: header
- key: mccl-msccl-lifecycle
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/misc/msccl/msccl_lifecycle.cc#L25-L260
  locator: src/misc/msccl/msccl_lifecycle.cc
  role: implementation
- key: mccl-msccl-setup
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/misc/msccl/msccl_setup.cc#L49-L124
  locator: src/misc/msccl/msccl_setup.cc
  role: implementation
- key: mccl-msccl-launch
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/misc/msccl/msccl_setup.cc#L410-L539
  locator: src/misc/msccl/msccl_setup.cc
  role: implementation
- key: mccl-msccl-parser
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/misc/msccl/msccl_parser.cc#L304-L690
  locator: src/misc/msccl/msccl_parser.cc
  role: implementation
- key: mccl-common
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/common.h#L18-L42
  locator: src/device/common.h
  role: header
- key: mccl-device
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/include/device.h#L63-L70
  locator: src/include/device.h
  role: header
- key: mccl-enqueue
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/enqueue.cc#L1742-L1758
  locator: src/enqueue.cc
  role: implementation
aliases:
- mccl-nccl graph search
- mccl topological BFS path search
- mccl metaxlink topology XML
- mccl C500_METAXLINK_WIDTH 46
- mccl speedArrayIntra
- mccl XML graph override
- mccl MSCCL interpreter
- mccl NCCL_SEARCH_GLOBAL_TIMEOUT
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: metaxlink-discovery-and-xml
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mccl-topo-h
  - mccl-xml-gpu
  - mccl-xml-handlers
  - mccl-topo-metaxlink
  note: xml.cc 在 MXCC 分支用 maca_smi_getLinkInfo(dev,i,&type,&hops,&count)，仅对 MXSMI_IOLINK_TYPE_METAXLINK 且 hops==1 创建 <metaxlink target=lowerBusId count=count>；topo.cc 的 mcclTopoAddMetaxLink 读取 count/target/tclass，目标为 GPU/CPU/NVS，并以 mcclTopoMetaxLinkSpeed(mxArch)*count 作为 LINK_NVL 带宽；mcclTopoMetaxLinkSpeed 无条件返回 C500_METAXLINK_WIDTH=46.0。bug：xml.cc 的 GPU handler 只注册 metaxLink（大写 L），而生成与 topo.cc 读取的是 metaxlink（小写 l）；xmlLoadSub 精确 strcmp 且丢弃未匹配子树，因此 NCCL_TOPO_FILE 导入 dump 的 metaxlink 会丢失连接。
- id: topology-paths-and-search-regimes
  kind: code
  section: 拓扑/路径与图搜索 Shape-Regime 表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mccl-paths-p2p
  - mccl-paths-gdr
  - mccl-paths-compute
  - mccl-paths-trim
  - mccl-paths-channels
  - mccl-search-linktype
  - mccl-search-speed
  - mccl-search-timeouts
  - mccl-search-compute
  - mccl-search-rec
  note: 路径预计算从 CPU/GPU/NIC/NVS 做 BFS，bw 取 min 且仅在更短路径上提升；P2P 失败改走本地 CPU，NIC 可走 PXN（条件为 peer NET<=PXB、peer GPU<=NVL、带宽更高或避免 CPU）；GDR 失败改走 CPU；trim 阶段用 mcclTopoGetLinkType 递归检查所有 GPU 对（最多 4 个中间 GPU），全为 LINK_NVL 时置 MCCL_TOPO_METAXLINK_ALL；MXCC 下 speedArrayIntra/Inter 均为 {48..0.12}，搜索超时 3<<20/1<<18/1<<17/1<<10，LL128 仅在 METAXLINK_ALL 时被 enqueue 允许。
- id: search-algorithm-and-equations
  kind: code
  section: 硬件约束方程与执行流
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mccl-paths-channels
  - mccl-search-speed
  - mccl-search-compute
  - mccl-search-rec
  - mccl-rings
  - mccl-trees
  - mccl-connect
  - mccl-enqueue
  note: local GPU 的 PATH_NVL 通道数为 2*max(1, floor(path.bw/46.0))，远程 rank 默认 2 且按 getLocalNetCountByBw 与 while(nChannelsMax*nRanks>p2pChannels*4) 减半；图搜索 pass1 依次重试 sameChannels=0、ccMin>=90 的 balanced→tree、typeIntra/typeInter 放宽、crossNic、降低 speedIndex，pass2 用 mcclTopoDupChannels（bwIntra>=25 且非 NVLS，ccMin>80 时 bwIntra<50 且 nChannels>4 跳过）复制通道并提升 bw；Ring 由 mcclBuildRings 沿 next 走 nranks 步并验证闭环/全 rank，Tree 由 mcclGetBtree/mcclGetDtree 生成镜像/移位双树。
- id: xml-overrides-and-rome
  kind: code
  section: XML/GEXF 覆盖与 MSCCL 解释器
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mccl-xml-graph
  - mccl-search-xml
  - mccl-topo-system
  - mccl-rome-parse
  - mccl-msccl-impl
  - mccl-msccl-struct
  - mccl-msccl-lifecycle
  - mccl-msccl-setup
  - mccl-msccl-launch
  - mccl-msccl-parser
  - mccl-common
  - mccl-device
  note: NCCL_GRAPH_FILE 先于搜索加载 XML 图（version=1，graph 属性 id/pattern/crossnic/nchannels/speedintra/speedinter/typeintra/typeinter/samechannels，channel 下 net/gpu dev），若 nChannels>0 直接返回；NCCL_RINGS/MCCL_TREES 走 parseGraph/parseGraphLight；NCCL_TOPO_FILE 支持 XML 拓扑导入但存在 metaxLink/metaxlink 大小写问题。MSCCL 需 COMPILE_MSCCL_KERNEL，默认 MSCCL_ENABLE=1、MSCCL_FORCE_ENABLE=0，需 topo->mscclEnabled 或 force；解释器按 msccclTB 的 nSteps 执行 send/recv/reduce/localCopy，依赖用 64-bit flag COMPUTE_FLAG(workIndex,iter,step) 自旋，mscclSetupKernel 拒绝 fullOps 并仅编译 Sum/Prod/MinMax；barrier() 只有 AMD/PTX 分支，无 MACA 分支。
- id: pitfalls-and-maca-boundaries
  kind: code
  section: Trick / 陷阱五问速记表
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mccl-xml-handlers
  - mccl-xml-gpu
  - mccl-topo-system
  - mccl-msccl-impl
  - mccl-msccl-launch
  - mccl-common
  - mccl-device
  - mccl-enqueue
  note: 陷阱包括 metaxLink/metaxlink 大小写导致拓扑 XML 回读丢边、mcGetDeviceProperties(&devProp,0) 恒查设备 0、MXCC&&!MN_MIXED 的 dev/socket +8 映射与 WARP_SIZE=32（仅 MXCC&&MN_MIXED 才 64）、LL128 被 METAXLINK_ALL 门控、全 GPU LINK_NVL 判定含最多 4 个中间 GPU、speedArray/timeout 为搜索步数步数配额而非墙钟、MSCCL barrier 缺 MACA 分支且 workFifo/capture 状态复杂。
---

# mccl-nccl 图子系统：MetaxLink 拓扑、路径预计算、图搜索与 MSCCL

本卡聚焦 `mccl-nccl@157bc6bb8bc7dd74fb560cd66932356e927e2834` 的 `src/graph/` 与 `src/device/msccl_*`：MACA 如何发现 MetaxLink/NIC、如何把拓扑变成带带宽/类型的路径表、如何搜索 Ring/Tree/NVLS 图，以及 MSCCL 的可编程 collective 解释器。协议层（LL/LL128/Simple）与 tuning 见 [mccl-nccl 协议/拓扑卡](mccl-nccl-protocols-topologies-and-maca-collectives.md)；C500 硬件口径见 [C500 硬件卡](../../hardware/guides/c500.md)。本卡不把 NVIDIA 的 NVLink/NVLS 语义直接套到 C500。

## 核心结论

- **MACA 拓扑发现走 `maca_smi` + MetaxLink XML**：`mccl-nccl/src/graph/xml.cc:636-729` 在 MXCC 分支调用 `maca_smi_getLinkInfo(dev, i, &mxsmi_type, &hops, &count)`，只有 `mxsmi_type == MXSMI_IOLINK_TYPE_METAXLINK && hops == 1` 时才用 `maca_smi_getDevicePciBusIdString` 取对端 busId（转小写）并创建 `<metaxlink target=... count=...>`；`mccl-nccl/src/graph/topo.cc:579-629` 把该 XML 节点转成 `LINK_NVL`，带宽为 `count * mcclTopoMetaxLinkSpeed(mxArch)`，而 `mcclTopoMetaxLinkSpeed` 在 `src/graph/topo.h:238-241` 无条件返回 `C500_METAXLINK_WIDTH=46.0`（不看 `mxArch`）。
- **XML 导入存在大小写不匹配 bug**：`mccl-nccl/src/graph/xml.cc:265-282` 的 GPU handler 只注册 `"metaxLink"`（大写 L），但生成节点名是 `"metaxlink"`（小写 l，`xml.cc:720-724`），`mcclTopoAddMetaxLink` 也按 `"metaxlink"` 读取（`topo.cc:581`）。`xmlLoadSub` 用精确 `strcmp` 匹配 handler，未命中时只递归丢弃子树且不挂到 `head->subs`（`xml.cc:181-224`）。因此 `NCCL_TOPO_DUMP_FILE` 导出后再用 `NCCL_TOPO_FILE` 导入会丢失 MetaxLink 连接；运行时自动探测的内存 XML 不经过 handler 匹配，不受此 bug 影响。
- **路径预计算是带类型/带宽的 BFS，不是简单最短路**：`mccl-nccl/src/graph/paths.cc:617-732` 从 CPU/GPU/NIC/NVS 分别跑 `mcclTopoSetPaths`；`bw=min(path.bw, link.bw)`，只有更短或当前不可达且带宽更高时才更新；GPU 只能作为 1 跳中间节点；P2P 不可用会把 GPU 对路径改走本地 CPU；NIC 可经 PXN（需 peer GPU 与 NIC 距离 <=PXB、与当前 GPU <=NVL，且带宽更高或避免 CPU）；GDR 不可用则把 GPU↔NIC 改走 CPU。
- **`allMetaxLink` 与 LL128 门控**：`mccl-nccl/src/graph/paths.cc:736-835` 用 `mcclTopoGetLinkType`（`search.cc:1288-1347`，允许最多 `MAX_METAXLINK_INTER_GPUS=4` 个中间 GPU 递归）检查所有 GPU 对；全为 `LINK_NVL` 时置 `MCCL_TOPO_METAXLINK_ALL`（32），且只在 `!allMetaxLink` 时才可能置 `MCCL_TOPO_GDR_ALL`；`src/enqueue.cc:1742-1758` 只在 `topo->type == MCCL_TOPO_METAXLINK_ALL` 时允许 `NCCL_PROTO_LL128`。因此全 MetaxLink 拓扑会打开 LL128 候选，但 `mcclTopoGetLinkType` 把任意链路类型为 `LINK_NVL` 的路径都算作 MetaxLink（包括经中间 GPU 的路径），需要结合拓扑验证。
- **图搜索是带步数配额的回溯搜索**：`mccl-nccl/src/graph/search.cc:896-911` 在 MXCC 下把 `speedArrayIntra` 与 `speedArrayInter` 都设为 `{48,24,20,18,15,12,10,9,7,6,5,4,3,2.4,1.2,0.24,0.12}`；`search.cc:298-309` 的超时 `NCCL_SEARCH_GLOBAL_TIMEOUT=3<<20`、`NCCL_SEARCH_TIMEOUT=1<<18`、`NCCL_SEARCH_TIMEOUT_TREE=1<<17`、`NCCL_SEARCH_TIMEOUT_SAMECHANNELS=1<<10` 是**搜索步数步数配额**（递归入口 `(*time)--`），不是墙钟超时。`mcclTopoCompute`（`search.cc:915-1121`）先读 `NCCL_GRAPH_FILE`，再读 `NCCL_RINGS`/`MCCL_TREES`，否则按 pass1（sameChannels/树型/type/crossNic/降速）与 pass2（dup channels/升速）搜索，最后无解时退回简单顺序 `nChannels=1,bw=0.1,type=SYS`。
- **通道数由 46.0 GB/s 与网络通道公式决定**：`mccl-nccl/src/graph/paths.cc:845-887` 对本地 `PATH_NVL` 用 `2*max(1, floor(path.bw / mcclTopoMetaxLinkSpeed(mxArch)))`，即 C500 46 GB/s 单链路 -> 2 通道、2 链路(92) -> 4 通道、4 链路(184) -> 8 通道；远程 rank 默认 2 通道，结合 `getLocalNetCountByBw` 并当 `nChannelsMax*nRanks > p2pChannels*4` 时反复减半。
- **MSCCL 是可选编译的可编程 collective**：`src/misc/msccl/msccl_lifecycle.cc:25-62` 用 `MSCclEnabled`/`MSCCL_ENABLE` 默认 1，但只有 `COMPILE_MSCCL_KERNEL` 定义时才可能为 true；`mscclSetupKernel`（`msccl_setup.cc:410-522`）拒绝 `fullOpMask`（RECV_COPY_SEND/RECV_REDUCE_SEND/RECV_REDUCE_COPY_SEND/RECV_REDUCE_COPY）并仅注册 Sum/Prod/MinMax；解释器（`src/device/msccl_kernel_impl.h:246-378`）按 `mscclThreadBlock` 的 transmissions 执行 send/recv/reduce/localCopy，依赖用 64-bit `COMPUTE_FLAG(workIndex,iter,step)` 自旋；`barrier()` 在 `msccl_kernel_impl.h:50-57` 只有 AMD 与 PTX 两个分支，**没有 `__MACA__` 分支**，在 C500 上是否可编译/运行未验证。

## 拓扑/路径与图搜索 Shape-Regime 表

| 阶段/配置区间 | 输入/触发 | 关键参数/常数 | 决策逻辑 | 源码位置 |
|---|---|---|---|---|
| 自动拓扑发现（MXCC） | 无 `NCCL_TOPO_FILE` 或文件不完整 | `NCCL_TOPO_XML_VERSION=2`；`MAX_NODES=1024`、`MAX_SUBS=32`、`MAX_ATTR_COUNT=16`、`MAX_STR_LEN=255`；`maca_smi` link `hops==1` | 枚举设备：`mcGetDeviceProperties(&devProp,0)` 取 sm/mxArch/arch（恒 device 0）；对每个其他设备查 `maca_smi_getLinkInfo`，MetaxLink 且 hops==1 才建 `<metaxlink>`；NIC 由 collNet 或 net 属性建 `<net>`；`mcclTopoTrimXml` 删除无 `keep=1` 的分支 | `mccl-nccl/src/graph/xml.cc:636-729`、`752-847`；`topo.cc:770-880` |
| XML 拓扑导入 | `NCCL_TOPO_FILE` 指定 | 文件版本必须等于 `NCCL_TOPO_XML_VERSION=2`；`mcclTopoXmlLoadGpu` 只认 `"metaxLink"`（大写 L） | 从 `<system>` 读 `<cpu>`，CPU 下读 `<pci>`/`<nic>`，GPU 下读 `<metaxLink>`；`mcclTopoGetSystemFromXml` 再调用 `mcclTopoAddMetaxLink`（期望 `"metaxlink"` 小写 l）→ 大小写不匹配时 MetaxLink 子树被丢弃 | `xml.cc:181-282`、`307-325`；`topo.cc:579-629`、`713-733` |
| XML 拓扑 dump | `NCCL_TOPO_DUMP_FILE` + rank==`NCCL_TOPO_DUMP_FILE_RANK` | `mcclTopoDumpXmlToFile` 输出 `<metaxlink>` 小写 | dump 的 XML 想再次作为 `NCCL_TOPO_FILE` 导入时会触发上述 handler 不匹配；只适合人工查看 | `topo.cc:871-875`；`xml.cc:230-259` |
| 路径 BFS（`mcclTopoSetPaths` / `mcclTopoComputePaths`） | 拓扑系统构建完成后 | 起点 `LOC_BW=5000`；link 类型 `LINK_LOC=0,LINK_NVL=1,LINK_PCI=3,LINK_SYS=7,LINK_NET=8`；路径类型 `PATH_LOC=0,NVL=1,NVB=2,PIX=3,PXB=4,PXN=5,PHB=6,SYS=7,NET=8,DIS=9` | 从 CPU、GPU、NIC、NVS 分别 BFS；更新条件 `(remPath.bw==0 || remPath.count>path.count) && remPath.bw<bw`；GPU 中间节点最多 1 跳；P2P=0 用 `addInterStep` 改走本地 CPU；P2P/SHM 均不可达标 `PATH_NET`；NIC 侧按 PXN 条件插入中间 GPU；GDR=0 改走 CPU | `mccl-nccl/src/graph/paths.cc:617-732`；`topo.h:58-86` |
| P2P 检查 | 每个 GPU 对 | `NCCL_P2P_DISABLE`/`NCCL_P2P_LEVEL` 覆盖；默认 `p2pLevel=PATH_SYS`；ARM/Intel/Zhaoxin CPU 调低至 `PATH_PXB` | `path->type <= p2pLevel` 则 p2p=1；MXCC 分支跳过 NVML 的 P2P 状态校验（非 MACA 分支才用 `mcclNvmlDevicePairs`）；`PATH_NVL` 时若两个 GPU 的 `cudaCompCap==80` 才置 `read=1`（NVIDIA 遗留条件） | `paths.cc:278-370` |
| GDR 检查 | 每个 GPU-NIC 对 | `NCCL_NET_GDR_READ`、`NCCL_NET_GDR_LEVEL`；默认 `netGdrLevel=PATH_PXB` | 要求 net.gdrSupport 与 gpu.gdrSupport 非 0；`read` 时按 `gdrReadParam` 开关；MXCC 跳过 pre-Ampere 的 NVLink 限制；PXN 时用 proxy GPU 的 NIC 距离；`distance > netGdrLevel` 则 GDR=0 | `paths.cc:394-470` |
| PXN 插入 | GPU→NIC 路径 | `NCCL_PXN_DISABLE`、`NCCL_P2P_PXN_LEVEL`；`NCCL_TOPO_MAX_LINKS=36`（MXCC） | 若 `mcclPxnDisable(comm)!=1`，找 NIC 本地 GPU `localGpuIndex!=g`；要求 `peerNode->paths[NET][n].type <= PATH_PXB`、`peerNode->paths[GPU][g].type <= PATH_NVL`，且 peer NIC 带宽更高或当前路径 >PATH_PXB，则 `addInterStep(GPU,localGpuIndex,GPU,g,NET,n)` | `paths.cc:695-718` |
| Trim / allMetaxLink | 拓扑构建后、通信建立前 | `MCCL_TOPO_GDR_ALL=4`、`MCCL_TOPO_FORCE_INTRA=16`、`MCCL_TOPO_METAXLINK_ALL=32`；`MAX_METAXLINK_INTER_GPUS=4` | 移除跨 domain GPU；同 asic NIC 只留高 bw；对所有 GPU 对调 `mcclTopoGetLinkType`；全 `LINK_NVL` 置 `METAXLINK_ALL`；`gdr && !allMetaxLink` 才置 `GDR_ALL`；`mcclParamEnableIntranet()==1` 置 `FORCE_INTRA` 并保留 NIC；若 `GPU count==nRanks && remove` 或 `MNNVL` 删除所有 NET | `paths.cc:736-835`；`search.cc:1288-1347` |
| 图搜索（Ring/Balanced/Split/Tree/NVLS） | `mcclTopoCompute` 无 XML/RINGS/TREES 覆盖 | patterns `BALANCED_TREE=1,SPLIT_TREE=2,TREE=3,RING=4,NVLS=5`；MXCC speed 数组 17 档 `48..0.12`；timeout `3<<20/1<<18/1<<17/1<<10` | pass1：`sameChannels=0` 重试（AMD x86+PATH_SYS 除外）→ ccMin>=90 时 balanced 降为 tree → 增大 typeIntra/typeInter → crossNic → 降 speedIndex；pass2：`mcclTopoDupChannels` 复制通道、升速；无解则 `intra=PCI顺序, inter=0, bw=0.1, type=SYS, nChannels=1` | `search.cc:896-1121`；`search.cc:404-690` |
| 搜索排序/网络选择 | `mcclTopoSearchNextGpuSort`、`mcclTopoSelectNets` | GPU score 依次比较 interBw、interPciBw、interNhops、intraBw、intraNhops、startIndex；`NVS` 存在时 ring 先 next/prev、tree 先 prev/next | `mcclTopoSelectNets` 先按 GPU 本地 NIC 顺序加入，再按 `typeInter` 从 0 到 typeInter 补 NIC；`mcclTopoSearchRecNet` 对每个 NIC 扣减同 asic+port 的 bw，先 PCI 顺序试（budget `1<<10`），再本地 GPU；`crossNic` 时奇偶通道绑定不同 NET | `search.cc:230-294`、`439-490`、`589-681` |
| XML 图覆盖 | `NCCL_GRAPH_FILE` 设置 | 版本 `NCCL_GRAPH_XML_VERSION=1`；`graph` 属性 `id,pattern,crossnic,nchannels,speedintra,speedinter,latencyinter,typeintra,typeinter,samechannels`；`channel` 子节点 `net/gpu dev` | `mcclTopoGetXmlGraphFromFile` 解析 `<graphs><graph><channel><net|gpu>`；`mcclTopoCompute` 先跑 XML 导入，`nChannels>0` 直接返回；`NCCL_RINGS`/`MCCL_TREES` 走 `parseGraph`/`parseGraphLight`；XML 图与搜索可互相替代 | `xml.cc:984-1034`；`search.cc:760-879`、`935-964` |
| `NCCL_RINGS` / `MCCL_TREES` | 环境变量设置 | `parseGraph` 语法：GPU 编号序列用 `|` 分通道，`N<k>` 表示 NIC；`parseGraphLight` 只解析树 | `parseGraph` 校验 GPU 数、无重复、NET 数为偶；重映射 gpu_map/net_map，reverse 可翻转顺序与首尾 NIC；`bwIntra=bwInter=system->totalBw/nChannels`；`MCCL_TREES` 设 `system->treeDefined=true` | `search.cc:948-964`；`rome_models.cc:897-1005` |
| Ring 构建 | 图搜索完成后 | `mcclBuildRings(nrings, rings, rank, nranks, prev, next)` | 对每个 channel 从 rank 开始沿 `next[r*nranks+current]` 走 nranks 步；验证回到 rank 且所有 rank 出现一次；`mcclTopoPreset` 把 ring/tree/collNet 映射到 channel 的 send/recv/prev/next | `rings.cc:22-57`；`connect.cc:17-220` |
| Tree 构建 | 图搜索完成后 | `mcclGetBtree`/`mcclGetDtree` | 二叉树按二进制位求父/子；双树第二棵：nranks 偶数镜像 `nranks-1-rank`，奇数移位 `(rank+1)%nranks`；`connectTrees` 把双树映射到 channel | `trees.cc:31-108`；`connect.cc:17-220` |
| MSCCL 调度/算法 | `MSCCL_ENABLE=1` + `COMPILE_MSCCL_KERNEL` + `topo->mscclEnabled` 或 `MSCCL_FORCE_ENABLE=1` | `MSCCL_MAX_NUM_STEPS=64`、`MSCCL_MAX_NUM_THREAD_BLOCKS_PER_CHANNEL=32`、`MSCCL_MAX_NUM_THREAD_BLOCKS=64`、`MSCCL_MAX_COUNT=72`、`MSCCL_MAX_REDUCE_FUSION=16`、`MSCCL_MAX_NUM_ALGOS=1024` | 读取 `MSCCL_ALGO_DIR` 或 `msccl-algorithms` 下 XML meta；`MSCCL_SCHEDULER` 可加载外部 `libmsccl-scheduler.so`；内部调度按 `count % nChunksPerLoop`、`nBytes` 的 `minBytes/maxBytes`、`nRanks`、`func`、`inPlace/outOfPlace` 选择；`op >= mcclAvg` 不支持（pre/post op）；不支持 `fullOps` | `msccl_lifecycle.cc:25-260`、`269-327`；`msccl_struct.h:16-65`；`msccl_setup.cc:410-522` |

## 硬件约束方程与执行流

### 1. 拓扑 XML 节点与限制

- XML 结构（`src/graph/xml.h:17-51`）：`MAX_NODES=1024`、`MAX_SUBS=32`、`MAX_ATTR_COUNT=16`、`MAX_STR_LEN=255`；`NCCL_TOPO_XML_VERSION=2`、`NCCL_GRAPH_XML_VERSION=1`。节点由 `xmlLoadSub` 递归解析，每个节点在 `xml->nodes` 中占一个槽；未匹配 handler 的节点只被递归丢弃（`xml.cc:181-224`）。
- 拓扑系统（`src/graph/topo.h:16-41`、`69`）：`NCCL_TOPO_MAX_NODES=64`、`NCCL_TOPO_MAX_HOPS=64*7=448`；`NCCL_TOPO_MAX_LINKS` 在 MXCC 下为 36（非 MXCC 32）；`MAXCHANNELS=32`；`MAX_METAXLINK_INTER_GPUS=4`（`src/include/graph.h:39`）。
- `mcclTopoGetXmlFromGpu`（`xml.cc:636-729`）：`sm`、`mxArch`、`arch` 都从 `mcGetDeviceProperties(&devProp, 0)` 取，**总是 device 0**；`MxArchNameFormat` 把 `gfx908:sramecc+:xnack-` 类似字符串截成前缀，`convertMxArchToMxArchName` 再转成 MACA 名称；这些属性写入 XML 后供 `mcclTopoAddMetaxLink` 的 `gpu->gpu.mxArch` 与 `tclass` 使用。
- `mcclTopoAddMetaxLink`（`topo.cc:579-629`）：要求节点名 `"metaxlink"`；读 `count` 与 `tclass`；`tclass` 用 `kvDictPciClass` 转成 GPU/CPU/其他；GPU 目标按 `target` busId 找节点，CPU 目标用 `findLocalCpu`，其他目标创建/复用 `NVS id=0`；然后 `mcclTopoConnectNodes(gpu, remote, LINK_NVL, count * mcclTopoMetaxLinkSpeed(gpu->gpu.mxArch))`。
- `mcclTopoGetSystem`（`topo.cc:770-880`）：`NCCL_TOPO_FILE` 优先，否则尝试 `/var/run/nvidia-topologyd/virtualTopology.xml`；无 XML 时创建 `<system version=2>`；对本机 rank 调 `mcclTopoFillGpu` 设置 `keep=1/rank`；MXCC 且 `!MN_MIXED` 时额外设 `dev = cudaDev + (fabricDesc.info.subId==0?0:8)`、`socket = socketId + (subId==0?0:8)`；`dragonFlyMatch` 的远程 GPU 用 `fakeUniqueBusId` + `mcclTopoFillRemoteGpu`；NIC 先 collNet 后 net 设备；最后 `mcclTopoTrimXml` 并按 `NCCL_TOPO_DUMP_FILE` 导出。

### 2. 路径 BFS 与带宽/类型方程

`mcclTopoSetPaths`（`paths.cc:37-116`，由 `mcclTopoComputePaths` 调用）的核心是带最小带宽约束的 BFS：

```
mcclTopoSetPaths(base):
  init all paths[type][i] with bw=0, count=0, type=LOC
  queue <- base; path(bw=LOC_BW=5000, type=PATH_LOC, count=0)
  while queue not empty:
    node = pop()
    for link in node->links:
      rem = link->remNode
      if node != base && node->type == GPU &&
         (NvbDisable || link->type != LINK_NVL || rem->type != GPU || path->count > 1): continue
      bw = min(path->bw, link->bw)
      if (remPath->bw == 0 || remPath->count > path->count) && remPath->bw < bw:
        remPath->bw = bw; remPath->count = path->count + 1
        remPath->type = max(path->type, linkToPathType(link->type))
        copy path list; enqueue rem if rem->type != GPU
```

- **路径类型映射**：`LINK_LOC -> PATH_LOC`；`LINK_NVL -> PATH_NVL`；`LINK_PCI -> PATH_PIX`（如果链路一端是 CPU 则为 `PATH_PHB`）；`LINK_SYS -> PATH_SYS`；`LINK_NET -> PATH_NET`；`PATH_NVB` 的代码被注释掉，因此多跳 GPU 的 `LINK_NVL` 路径会落到 `PATH_NVL` 但 `count>1`（`mcclTopoGetLinkType` 会把它当作 MetaxLink）。`INTEL_P2P_OVERHEAD(bw)=bw*6/5` 只用于 `PATH_PHB`、起点为 GPU、Intel x86 CPU 的 P2P 流量（`topo.h:33-35`、`search.cc:70-105`）。
- **P2P/GDR**：`mcclTopoCheckP2p` 默认 `p2pLevel=PATH_SYS`，`path->type <= p2pLevel` 即 P2P=1；ARM/Intel/Zhaoxin CPU 把 `p2pLevel` 降为 `PATH_PXB`；MXCC 分支跳过 NVML 的 P2P 读写状态检查（`paths.cc:329-363`）。`mcclTopoCheckGdr` 要求 NIC 与 GPU 都声明 `gdrSupport`，默认 `netGdrLevel=PATH_PXB`，可用 `NCCL_NET_GDR_LEVEL` 覆盖；`PATH_PXN` 时用中间 proxy GPU 的 NIC 距离；`distance > netGdrLevel` 则 GDR=0（`paths.cc:394-470`）。
- **PXN**：当 `mcclPxnDisable(comm)!=1`，且存在 NIC 的本地 GPU `localGpuIndex != g`、`peerNode->paths[NET][n].type <= PATH_PXB`、`peerNode->paths[GPU][g].type <= PATH_NVL`，并且 `peerNode->paths[NET][n].bw > gpu->paths[NET][n].bw` 或 `gpu->paths[NET][n].type > PATH_PXB` 时，插入 GPU 中间步（`paths.cc:695-718`）。PXN 只改 GPU→NIC 方向（源码注释明确 “Only enabling it in the GPU->NIC direction for now”）。
- **`mcclTopoGetNchannels`**：本地 `PATH_NVL` 时 `nChannels = 2 * max(1, (int)(path.bw / 46.0))`；远程 rank 时 `nNetChannels` 默认 2，`netCountByBw = getLocalNetCountByBw(system,g)`，`nChannelsMax = nNetChannels`，`while (nChannelsMax*nRanks > p2pChannels*4 && nChannelsMax>1) nChannelsMax/=2`，最后 `nNetChannels=max(netCountByBw,nChannelsMax)`（`paths.cc:845-887`）。

### 3. 图搜索状态机与 Ring/Tree

- **初始化**：`mcclTopoSearchInit` 计算 `system->maxBw`（每 GPU 到 NET 或 GPU 的最大路径 bw）与 `system->totalBw`（`getTotalBw` 取 `max(pciBw, nvlinkBw)` 之和/最大值；源码是 `max(pciBw, nvlinkBw)`）；单 GPU 无 NIC 时 `maxBw=LOC_BW`（`search.cc:20-53`）。
- **pass1/pass2**：`mcclTopoCompute`（`search.cc:994-1110`）先按 `speedArray[0]` 初始化 `bwIntra=bwInter`，并保证不超过 `maxBw` 与 `totalBw/minChannels`；`search` 标签处计算本轮 `time` 步数配额，调用 `mcclTopoSearchRec`；`time == -1`（达到 `maxChannels`）视为最优直接 `done`；若 `graph->nChannels*bwInter >= totalBw` 也 `done`。pass1 依次尝试：`sameChannels=0`、`ccMin>=90` 的 balanced→tree、放宽 `typeIntra`/`typeInter`、`crossNic=1`、降低 `speedIndex`；pass2 调 `mcclTopoDupChannels` 复制通道、尝试提升 `bwIntra/bwInter`。
- **`mcclTopoDupChannels`**（`search.cc:881-894`）：`nChannels==0` 或 NVLS 直接返回；`bwIntra<25` 返回；`ccMin>80 && bwIntra<50 && nChannels>4` 返回；`dupChannels=min(nChannels*2,maxChannels)`，复制 `intra/inter`，`bwIntra/=DIVUP(dup,old)`、`bwInter/=DIVUP(dup,old)`。这是用带宽换通道数的显式近似。
- **递归搜索**（`search.cc:492-690`）：`mcclTopoSearchRecGpu` 在 `step==ngpus` 时 `nChannels++`、`mcclTopoCompareGraphs` 决定是否保存；`step==backToNet` 时回 NIC（TREE 要求同一 NIC；crossNic 奇偶通道绑定不同 NET/port；BALANCED_TREE 首两步各计半带宽）；`step<ngpus-1` 按 `mcclTopoSearchNextGpuSort`（或 PCI/Replay 顺序）尝试下一 GPU；`step==backToFirstRank` 时回连首 GPU 形成环；`mcclTopoSearchRecNet` 对每个 NIC 消耗同 `asic+port` 的 bw，先 try PCI 顺序（步数配额 `1<<10`），再按最本地/最大带宽 GPU 尝试。
- **比较规则**（`search.cc:404-428`）：优先 `nChannels*bwIntra` 更大；相等时 `nHops` 更少；再相等时 `mcclTopoCountMetaxLink` 更多；NVLS 特判按 `nChannels*bwInter` 与 `nChannels<=GPU count`。源码注释提到 “5% perf bonus to paths not crossing nics”，但当前比较函数没有显式 5% 乘法，以代码为准。
- **Ring/Tree**：`mcclBuildRings` 沿 `next[r*nranks+current]` 走 nranks 步，验证回到起点且每个 rank 出现（`rings.cc:22-57`）。`mcclGetBtree` 用最小置位 bit 计算父/子：`up=(rank^bit)|(bit<<1)`，若 `up>=nranks` 则 `up=rank^bit`；`down0=rank-lowbit`（若 `lowbit=0` 则 -1），`down1=rank+lowbit`（超界则 halve `lowbit`）；`mcclGetDtree` 第二棵树在偶数 nranks 时镜像 `nranks-1-rank`，奇数时移位 `(rank-1+nranks)%nranks`（`trees.cc:31-108`）。`connect.cc` 的 `mcclTopoPreset`/`connectRings`/`connectTrees`/`connectCollNet` 把图映射到通道的 prev/next/parent/child（`connect.cc:17-220`）。

### 4. XML/RINGS/TREES 覆盖

- **`NCCL_GRAPH_FILE`**：`mcclTopoCompute` 在搜索前调用 `mcclTopoGetXmlGraphFromFile` → `mcclTopoGetGraphFromXml`；`mcclTopoGetGraphFromXmlSub` 读 `id`、`crossnic`、`pattern`、`nchannels`、`speedintra`、`speedinter`、`latencyinter`（可选）、`typeintra`/`typeinter`（`LOC/NVL/NVB/PIX/PXB/PXN/PHB/SYS` 字典）、`samechannels`；每个 `<channel>` 下 `<net dev>` 依次写入 `inter[2c]`/`inter[2c+1]`，`<gpu dev>` 按 `gpu.dev` 找 rank 写入 `intra[ngpus*c+g]`；`nChannels = xmlGraph->nSubs`；若 `nChannels>0` 直接返回，跳过搜索（`search.cc:760-879`、`935-945`；`xml.cc:984-1034`）。
- **`NCCL_RINGS` / `MCCL_TREES`**：`parseGraph` 解析字符串中由 `|` 分隔的通道，`N<k>` 表示 NIC；校验 `gpu==ngpus`、NET 数偶数、GPU 无重复/越界；`reverse` 翻转通道内 GPU 顺序与首尾 NIC；`graph->bwIntra=bwInter=system->totalBw/nChannels`；`MCCL_TREES` 用 `parseGraphLight` 并置 `system->treeDefined=true`（`search.cc:948-964`、`rome_models.cc:897-1005`）。`MCCL_MODEL_MATCHING_DISABLE` 可避开 Rome 模型匹配（`search.cc:913`）。
- **`mcclTopoCompareGraphs` 的 metaxlink 计数**：`mcclTopoCountMetaxLink` 在同带宽/同通道时偏向 MetaxLink 连接更多的图；这与 `allMetaxLink` 的 `mcclTopoGetLinkType` 递归判定共同影响最终图选择（`search.cc:404-428`）。

### 5. MSCCL 解释器与 XML 算法

- **生命周期**：`mscclEnabled()` 只有在 `COMPILE_MSCCL_KERNEL` 定义时才返回 `mcclParamMscclEnabled()`（`MSCCL_ENABLE` 默认 1），否则恒 false；`mscclForceEnabled()` 同理读 `MSCCL_FORCE_ENABLE`（默认 0）；`mscclAvailable() = mscclEnabled() && mscclInitialized`；`mscclCommCompatible(comm)` 要求同一 hostHash 下没有重复 pidHash（同一进程不能有多个 rank）；`mscclSchedulerInit` 先尝试 `MSCCL_SCHEDULER`/`libmsccl-scheduler.so`，否则用内部 scheduler，扫描 `MSCCL_ALGO_DIR` 或 `libmccl.so` 同级的 `msccl-algorithms`/`../share/mccl/msccl-algorithms`，读所有 XML meta（`msccl_lifecycle.cc:25-199`）。
- **调度匹配**：内部 scheduler 拒绝 `op >= mcclAvg`（不支持 pre/post op）；计算 `nBytes=count*mcclTypeSize(dataType)*m.sizeMultiplier`；要求 `count>0 && count%nChunksPerLoop==0 && nBytes>=minBytes && (maxBytes==0 || nBytes<=maxBytes)`，再匹配 `nRanks`、`func`、`inPlace/outOfPlace`；`mscclSchedulerSelectAlgo` 还要求 `comm->topo->mscclEnabled || mscclForceEnabled()`（`msccl_lifecycle.cc:269-327`）。`mscclEnqueueCheck` 在 non-group/group 状态下把参数保存到 `savedSchedulerParams`，匹配成功走 `mscclRunSavedParams`，失败走 `mscclFallBackSavedParams` 调原生 mccl 集合（`msccl_lifecycle.cc:460-514`）。
- **算法 XML**：`mscclGetAlgoFromXmlFile` 读 `<algo nchunksperloop nchannels ngpus proto coll minBytes maxBytes inplace outofplace>`；`coll` 支持 reduce/broadcast/allreduce/reducescatter/allgather/send/recv/gather/scatter/alltoall/alltoallv；`reducescatter`/`allgather`/`alltoall` 的 `sizeMultiplier=nGpus`，其余 1；`<gpu id>` 下 `<tb id sendpeer recvpeer channel>` 下 `<step s srcoff srcbuf dstoff dstbuf cnt type depid deps hasdep>`；`type` 映射 `s/r/rcs/rrs/rrc/rrcs/cpy/re/nop`；`srcbuf/dstbuf` 为 input/output/scratch；`MSCCL_MAX_NUM_STEPS=64`、`MSCCL_MAX_NUM_THREAD_BLOCKS=64`、每通道最多 32 个 peer、`count` 1..71；reduction 可链式合并到 `numReductions`（上限 `MSCCL_MAX_REDUCE_FUSION=16`）；块 id 必须连续（`msccl_parser.cc:304-690`）。
- **解释器执行**（`msccl_kernel_impl.h:246-378`）：`mscclRunInterpreter` 先把 `algo->mscclTBs[bid]` 复制到 shared `mscclShmem.mscclTB`，前三 warp 分别把 `mcclDevComm`、`mcclDevChannel`、`mscclWork` 复制到 shared，`__synclds()` 发布；`sizePerMscclChunk` 以 `chunkSize` 步进；每个 `mscclTransmission` 先等待 `numDependencies` 个依赖：`goalFlag = COMPUTE_FLAG(workIndex, iter, dependentStep)`，`while (curFlag < goalFlag || GET_WORKINDEX_FROM_FLAG(curFlag) != workIndex)` 自旋（load 用 relaxed 或 acquire，取决于 `srcBuffer` 是否为 OUTPUT），随后 `barrier(nthreads)`；再按 `t->type` 执行 `prims.send/recv`、`mscclReduce`（16B 打包 + 尾部 `sizeof(T)`）、`fullOps` 的 `recvCopySend/recvReduceSend/recvReduceCopySend/recvReduceCopy`、`prims.localCopy`；若 `hasDependence`，`tid==nthreads-1` 用 release 写 `mscclFlags[bid].flag=COMPUTE_FLAG(workIndex,iter,step)`（scratch dst 用 relaxed）。
- **MSCCL work 启动**：`mscclSetupCount` 计算 `stepSize=buffSizes[protocol]/NCCL_STEPS`、`chunkSteps/sliceSteps`（SIMPLE 用 algo 值，其他协议 1）、`chunkEffectiveSize`（LL 除 2，LL128 按 `NCCL_LL128_LINEELEMS/DATAELEMS` 折算）、`nBytes=count*typeSize*sizeMultiplier`、`maxAllowedCount=clamp(chunkEffectiveSize / DIVUP(nBytes,nChunksPerLoop),1,71)`；`mscclSetupKernel` 设 `work.sizePerMscclChunk=count*sizeMultiplier/nChunksPerLoop`、`workIndex=status.workIndex`，在 `workFifo` 环形队列写入 `nBlocks` 个 work，每个 block 对应 `workFifoDone` 槽；`mscclWaitWorkFifoAvailable` 轮询 host mapped `workFifoDone`；`hipExtLaunchKernel(func, grid={nBlocks}, block={NCCL_MAX_NTHREADS}, args={&devComm,&devAlgo,&workPtr}, 0, stream, NULL, comm->doneEvent, 0)` 启动；`status.workIndex++`；`fullOpMask` 或 `MSCCL_FORCE_FULLOPS` 直接返回 `mcclInternalError`（`msccl_setup.cc:49-124`、`410-539`）。
- **MSCCL 常量与内存布局**：`mscclThreadBlock` 约 5384 B（`transmissions[64]` 4 KiB + dependentBid 256B + dependentStep 512B + reductionSrcOffsets 512B + peer/step/channel 字段）；`mscclFlag` 为 `uint64_t flag` + 3×`uint64_t align`（32B，防 false sharing）；`mscclWork` 16B 对齐；`MSCCL_MAX_ITER=65536`、`COMPUTE_FLAG = 65536*64*workIndex + (iter*64+step)`；`MSCCL_MAX_NUM_ALGOS=1024`；`NCCL_MAX_NTHREADS` 在 MXCC&&MN_MIXED 下为 512、否则 640（`device.h:63-70`）；`WARP_SIZE` 在 MXCC&&MN_MIXED 下为 64、否则 32；`common.h:28-34` 在 MXCC 下把 `__synclds()` 定义为 `asm volatile("arrive 0x3000 \n barrier")`，非 MXCC 用 `s_waitcnt/s_barrier`。

## XML/GEXF 覆盖与 MSCCL 解释器

### 1. XML 图与拓扑的导入/导出边界

- **Graph XML**：`mcclTopoGetXmlGraphFromFile` 用 `<graphs version="1">` 根、`<graph>` 子节点、`<channel>` 子节点；`mcclTopoGetGraphFromXmlSub` 要求 `graph->id` 匹配，读取 `crossnic`，若 `NCCL_CROSS_NIC=0` 且 XML `crossnic=1` 则忽略；`typeintra/typeinter` 通过 `kvDictLinkType`（LOC/NVL/NVB/PIX/PXB/PXN/PHB/SYS）解析；`channel` 下 `net` 按出现顺序写 `inter`，`gpu` 按 `gpu.dev` 找 rank 写 `intra`；`nChannels` 等于 `xmlGraph->nSubs`（`search.cc:760-817`）。导出函数 `mcclTopoGetXmlFromGraphs` 写回 `version=1`，每个 channel 先 net(inter[0])，再所有 gpu，最后 net(inter[1])（`search.cc:820-879`）。
- **Graph XML 与 RINGS/TREES 的优先级**：`NCCL_GRAPH_FILE` 先处理，`graph->nChannels>0` 直接返回；否则才看 `NCCL_RINGS` 与 `MCCL_TREES`；两者都无则搜索。`NCCL_RINGS` 走 `parseGraph`，`MCCL_TREES` 走 `parseGraphLight`；`parseGraph` 的 `reverse` 参数来自 `system->hostIdx % 2`（Rome 模型路径），用于多主机奇偶通道翻转（`search.cc:935-964`、`rome_models.cc:1620-1650`）。
- **拓扑 XML 回读 bug**：`xmlLoadSub` 对每个节点按 `handlers` 数组精确 `strcmp`；`mcclTopoXmlLoadGpu` 在 MXCC 下只注册 `{ "metaxLink", mcclTopoXmlLoadNvlink }`（`xml.cc:274-281`），但 `mcclTopoGetXmlFromGpu` 添加的节点名是 `"metaxlink"`（`xml.cc:720-724`），`mcclTopoAddMetaxLink` 也只处理 `"metaxlink"`（`topo.cc:581`）。因此 dump→load 回读时 `<metaxlink>` 不会被 handler 接受，`xmlLoadSub` 只记录 “Ignoring element metaxlink” 并递归丢弃，不会挂到 `gpuNode->subs`；`mcclTopoAddMetaxLink` 也看不到该边。自动探测（内存中直接 `xmlAddNode`）不经过 `xmlLoadSub`，所以同一次运行内链路仍工作；只有 `NCCL_TOPO_FILE` 导入 dump 时失效。修复需统一大小写（建议 handler 用 `"metaxlink"`）。
- **设备属性取自 device 0**：`mcclTopoGetXmlFromGpu` 中 `sm`、`mxArch`、`arch` 三次 `mcGetDeviceProperties(&devProp, 0)`（`xml.cc:658-696`），不按当前 `dev` 查询；同构 C500 节点上通常一致，但多 SKU/异构或 `MN_MIXED`（多 sub-die）场景会把 device 0 的 arch 写到所有 GPU 节点，影响 `mcclTopoMetaxLinkSpeed`（虽然当前恒 46.0）与后续 tuning。
- **`MXCC && !MN_MIXED` 的 dev/socket 偏移**：`mcclTopoGetSystem` 在 `MXCC && !MN_MIXED` 时把 `dev` 与 `socket` 设置为 `cudaDev + (fabricDesc.info.subId==0 ? 0 : 8)` 与 `socketId + (subId==0 ? 0 : 8)`（`topo.cc:798-801`、`806-825`）；`MN_MIXED` 下不执行此偏移，且 `device.h:63-70` 在 `MXCC && MN_MIXED` 时把 `WARP_SIZE=64`、`NCCL_MAX_NTHREADS=512`，否则 32/640。这两个宏共同决定拓扑与 kernel 几何，移植/调参时必须确认编译时是否定义 `MN_MIXED`。
- **Rome 模型/`parseGraph`**：`parseGraph` 支持 0..9 的 GPU 数字与 `N<digits>` 的 NIC 记号、`|` 分隔通道、`reverse` 翻转；`graph->bwIntra=bwInter=system->totalBw/nChannels`；`graph->id==1` 时还会按本地 NIC 重写部分 `inter`（`rome_models.cc:897-1005`）。`MCCL_MODEL_MATCHING_DISABLE` 设为 1 可跳过 rome 模型匹配，直接用通用搜索（`search.cc:913`）。

### 2. MSCCL 解释器的同步与屏障

```
MSCCL kernel (nBlocks = algo->nBlocks, block = NCCL_MAX_NTHREADS):
  copy algo->mscclTBs[bid] -> shared mscclShmem.mscclTB
  copy mcclDevComm/mcclDevChannel/mscclWork -> shared (warps 0/1/2)
  __synclds(); // MXCC: asm "arrive 0x3000 \n barrier"
  for gridOffset in 0..sizePerMscclChunk step chunkSize:
    for each transmission t in mscclTB[0..nSteps-1]:
      if t.numDependencies > 0:
        tid<numDependencies: spin mscclFlags[dependentBid].flag >= COMPUTE_FLAG(workIndex,iter,dependentStep)
        barrier(nthreads)
      for c in 0..t.count step maxAllowedCount:
        send/recv/reduce/localCopy via Primitives
      if t.hasDependence && tid==nthreads-1:
        store release mscclFlags[bid].flag = COMPUTE_FLAG(workIndex,iter,step)
      step++
```

- **`barrier(nthreads)` 的 MACA 缺口**：`msccl_kernel_impl.h:50-57` 为 AMD 条件分支写 `s_waitcnt vmcnt(0) lgkmcnt(0)\ns_barrier`，`#else` 分支写 `bar.sync %1, %0;`；没有 `__MACA__`/`MXCC` 分支。`common.h:28-34` 已为 MXCC 定义了 `__synclds()` 的 `arrive 0x3000 \n barrier`，但 `barrier()` 未同步适配；在 MACA 上使用 MSCCL 时需要补 `__MACA__` 分支或改用 compiler intrinsic，否则可能编译失败/生成错误同步。`__synclds()` 在 MXCC 下是 `asm volatile("arrive 0x3000 \n barrier")`，与 `barrier()` 的 PTX/SASS 语义也不同。
- **依赖 flag 协议**：`COMPUTE_FLAG(workIndex, gridOffsetIter, step) = MSCCL_MAX_ITER*MSCCL_MAX_NUM_STEPS*workIndex + (iter*MSCCL_MAX_NUM_STEPS + step)`，即 `65536*64*workIndex + (iter*64+step)`；`GET_WORKINDEX_FROM_FLAG = flag/(65536*64)`。生产者 `tid==nthreads-1` 在 transmission 完成后写 `mscclFlags[bid].flag`；消费者在依赖 tile 的 `srcBuffer != OUTPUT` 时用 `__ATOMIC_RELAXED`，`srcBuffer == OUTPUT` 时用 `__ATOMIC_ACQUIRE`；写 flag 时 `dstBuffer != SCRATCH` 用 `__ATOMIC_RELEASE`，否则 relaxed。`mscclFlag` 32B 对齐防 false sharing；`MSCCL_MAX_ITER=65536` 限制 workIndex 的循环，`mscclSetupSyncFlags` 在 capture 新图或 workIndex 接近 32-bit 上限时清零 flags 并重置 `workIndex=1`（`msccl_kernel_impl.h:20-48`、`246-378`；`msccl_setup.cc:76-85`）。
- **原语分派**：`mscclReduce<T,RedOp,16>` 用 16B 打包（`BytePack<16>`）再加尾元素 `sizeof(T)`；`fullOps` 仅当模板参数 `fullOps=true` 才处理 `RECV_COPY_SEND`/`RECV_REDUCE_SEND`/`RECV_REDUCE_COPY_SEND`/`RECV_REDUCE_COPY`，但 `mscclSetupKernel` 遇到 `typeMask & fullOpMask` 或 `MSCCL_FORCE_FULLOPS` 直接报错 “this version ... doesn't support full Ops”，且 `mscclKernelEntries` 只实例化 `fullOps=false` 的 Sum/Prod/MinMax（`msccl_setup.cc:318-356`、`426-435`；`msccl_kernel_impl.h:396-432`）。
- **算法 XML 与解释器映射**：parser 的 `type` 字符串到 `mscclTransmission.type` 的映射为 `s→SEND(0)`、`r→RECV(1)`、`rcs→RECV_COPY_SEND(2)`、`rrs→RECV_REDUCE_SEND(3)`、`rrc→RECV_REDUCE_COPY(4)`、`rrcs→RECV_REDUCE_COPY_SEND(5)`、`cpy→LOCAL_COPY(6)`、`re→REDUCE(7)`、`nop→-1`；`re` 且相邻同 dst/src 会合并为 `numReductions` 链（上限 16）；`mscclCheckBufferBounds` 校验 `srcOffset/dstOffset` 是否落在 `nInputChunks/nOutputChunks/nScratchChunks` 内；`blockExists` 要求 thread block id 连续；`nBlocks` 为最大连续块数（`msccl_parser.cc:470-690`；`msccl_struct.h:26-51`）。

## Trick / 陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| `maca_smi` MetaxLink 发现 + 46.0 GB/s | 自动发现 C500 链路，免手写 XML | `hops==1` 才算直连；`mcclTopoMetaxLinkSpeed` 忽略 `mxArch` 恒 46.0；`NCCL_TOPO_MAX_LINKS=36` | 只影响拓扑带宽/通道数，不影响数值 | `hops>1` 或多跳链路不被发现；不同 SKU 带宽差异被抹平 | 拓扑发现 |
| XML `<metaxlink>` + `mcclTopoAddMetaxLink` | 允许手工覆盖/导出拓扑 | handler `"metaxLink"` vs 节点 `"metaxlink"` 大小写不匹配；`tclass` 依赖 sysfs PCI class；目标可为 GPU/CPU/NVS | 不改变数值；只改变路径类型/带宽 | `NCCL_TOPO_FILE` 导入 dump 丢 MetaxLink 边；`mcGetDeviceProperties(...,0)` 恒查 device 0 | XML/拓扑 |
| BFS 路径预计算（min bw / 1-hop GPU） | 一次性预计算所有 GPU/NIC/CPU 路径，搜索 O(1) 取路径 |  GPU 只允许 1 个中间 hop（`path->count>1` 跳过）；P2P/GDR/PXN 改写路径；`PATH_NVB` 代码注释掉 | 路径带宽取 min；不影响数值，但影响算法/协议选择 | 多跳 GPU 拓扑被截断；P2P=0 改走 CPU 可能高估延迟；PXN 只改 GPU→NIC | 路径/拓扑 |
| `allMetaxLink` + LL128 门控 | 全 MetaxLink 拓扑才开放 LL128 高吞吐 | `mcclTopoGetLinkType` 递归最多 4 个中间 GPU，路径类型为 LINK_NVL 就算；全链路判定可能把多跳路径算入 | 影响协议选择/压缩格式，不改变集合语义 | 非全 MetaxLink 时 LL128 被跳过；全 MetaxLink 但链路实际不直连可能误开 | 拓扑/协议选择 |
| `speedArrayIntra/Inter` 17 档 + 步数步数配额 | 把连续带宽搜索离散化，限制搜索爆炸 | MXCC 下 intra/inter 相同 `{48..0.12}`；timeout 是递归步数步数配额（`3<<20` 等），不是墙钟；`search` 注释称“1 秒” | 只影响启发式搜索，不改变集合数学 | 步数步数配额耗尽可能返回次优图；速度数组与原 NVLink/NVLS 语义不同 | 图搜索 |
| `mcclTopoDupChannels` 带宽换通道 | 在通道不足时复制通道提升并行 | NVLS 跳过；`bwIntra<25` 跳过；ccMin>80 且 bwIntra<50 且 nChannels>4 跳过；复制后 bw 除以 `DIVUP(dup,old)` | 带宽近似按比例摊薄，不改变传输数据 | 重复通道后单通道 bw 下降，可能影响 tuning 估算 | 图搜索 |
| Ring/Tree 构造器 | 把搜索结果映射为通道 prev/next/parent/child | `mcclBuildRings` 要求闭环且覆盖所有 rank；`mcclGetDtree` 偶数镜像/奇数移位；`connect.cc` 需与 `mcclTopoPreset` 对齐 | 不改变数值；决定通信拓扑 | 图不合法时返回 internal error；treeBase 为空/树未定义时退化 | 图构建 |
| `NCCL_GRAPH_FILE` / `NCCL_RINGS` / `MCCL_TREES` | 跳过搜索，固定/复用图 | XML 版本 1；channel 下 net/gpu；`NCCL_RINGS` 字符串语法含 `N<k>`、`|`；`MCCL_TREES` 只 parseGraphLight | 不改变数值；固定图可能非最优 | XML 属性/通道数错配、`graph->id` 不匹配、`crossNic=0` 时忽略 crossnic 图 | 图覆盖 |
| MSCCL XML 算法解释器 | 用可编程 bytecode 实现自定义 collective，无需写新 kernel | 需 `COMPILE_MSCCL_KERNEL`、topo->mscclEnabled/force；不支持 fullOps、pre/post op；`MSCCL_MAX_STEPS=64`、blocks=64、count=71；`fullOpMask` 直接拒绝 | 按 XML 的 send/recv/reduce/localCopy 语义；支持 Sum/Prod/MinMax 与 LL/LL128/Simple 协议 | 复杂依赖/减少链超限、fullOps 请求、无匹配算法时 fallback 到原生 mccl；barrier 缺 MACA 分支 | MSCCL |
| 64-bit flag `COMPUTE_FLAG` 依赖 | 免全局 barrier，支持跨 block 细粒度依赖 | flag 32B 对齐防 false sharing；`workIndex` 递增，capture/回绕时靠 `mscclSetupSyncFlags` 清零 | 只影响同步；不改变归约顺序 | 不同 workIndex 的旧 flag 未清零会误判；workIndex 回绕/长 capture 需清零 | MSCCL |
| `MN_MIXED` 宏 | 同时决定 WARP_SIZE=64 与拓扑 dev/socket 映射 | 仅 `MXCC && MN_MIXED` 时 WARP_SIZE=64/MAX_NTHREADS=512；否则 32/640；`!MN_MIXED` 时 dev/socket 加 8 | 影响 kernel 几何与调参；不改变集合数学 | 编译宏不一致会导致拓扑与 kernel 假设错位 | 编译/拓扑 |

## 源码证据（固定 HEAD）

固定源码：`mccl-nccl@157bc6bb8bc7dd74fb560cd66932356e927e2834`。

| 文件 | 行段 | 说明 |
|---|---|---|
| `mccl-nccl/src/graph/topo.h:16-269` | 16-269 | 带宽/路径/节点常数、`MCCL_TOPO_*` 标志、`mcclTopoMetaxLinkSpeed=46.0`、`NCCL_TOPO_MAX_LINKS=36` |
| `mccl-nccl/src/graph/topo.h:238-268` | 238-268 | `mcclTopoMetaxLinkSpeed`、`mcclTopoNVLinkBw`、`isPow2`/`mirrorBits` |
| `mccl-nccl/src/graph/xml.h:17-51` | 17-51 | XML 节点限制、版本常量 |
| `mccl-nccl/src/graph/xml.cc:181-282` | 181-282 | `xmlLoadSub` 精确匹配与 handler 注册（`metaxLink`） |
| `mccl-nccl/src/graph/xml.cc:636-729` | 636-729 | `maca_smi_getLinkInfo`/`metaxlink` 生成、`mcGetDeviceProperties(...,0)` |
| `mccl-nccl/src/graph/xml.cc:984-1034` | 984-1034 | Graph XML 解析入口 |
| `mccl-nccl/src/graph/topo.cc:579-629` | 579-629 | `mcclTopoAddMetaxLink` 读取 `metaxlink`/`count`/`tclass` |
| `mccl-nccl/src/graph/topo.cc:713-880` | 713-880 | `mcclTopoGetSystemFromXml`、`mcclTopoGetSystem`、`MXCC&&!MN_MIXED` 偏移、NIC/XML dump |
| `mccl-nccl/src/graph/paths.cc:278-370` | 278-370 | `mcclTopoCheckP2p`（MXCC 跳过 NVML 检查） |
| `mccl-nccl/src/graph/paths.cc:394-470` | 394-470 | `mcclTopoCheckGdr` |
| `mccl-nccl/src/graph/paths.cc:617-732` | 617-732 | `mcclTopoComputePaths`、P2P/PXN/GDR 路径改写 |
| `mccl-nccl/src/graph/paths.cc:736-835` | 736-835 | `mcclTopoTrimSystem`、allMetaxLink、GDR_ALL/FORCE_INTRA |
| `mccl-nccl/src/graph/paths.cc:845-900` | 845-900 | `mcclTopoGetNchannels`（46.0/远程通道公式） |
| `mccl-nccl/src/graph/search.cc:298-310` | 298-310 | MXCC/非 MXCC 搜索超时常数 |
| `mccl-nccl/src/graph/search.cc:404-690` | 404-690 | 比较器、NIC 选择、`mcclTopoSearchRecGpu`/`RecNet` |
| `mccl-nccl/src/graph/search.cc:760-879` | 760-879 | Graph XML channel/graph 导入导出 |
| `mccl-nccl/src/graph/search.cc:896-911` | 896-911 | MXCC speed arrays |
| `mccl-nccl/src/graph/search.cc:915-1121` | 915-1121 | `mcclTopoCompute` pass1/pass2、fallback |
| `mccl-nccl/src/graph/search.cc:1288-1347` | 1288-1347 | `mcclTopoGetLinkType` 递归中间 GPU |
| `mccl-nccl/src/graph/rings.cc:22-57` | 22-57 | `mcclBuildRings` 闭环校验 |
| `mccl-nccl/src/graph/trees.cc:31-108` | 31-108 | `mcclGetBtree`/`mcclGetDtree` |
| `mccl-nccl/src/graph/connect.cc:17-220` | 17-220 | `mcclTopoPreset`/ring/tree/collNet 连接 |
| `mccl-nccl/src/graph/rome_models.cc:897-1005` | 897-1005 | `parseGraph` 语法与映射 |
| `mccl-nccl/src/enqueue.cc:1742-1758` | 1742-1758 | LL128 仅在 `MCCL_TOPO_METAXLINK_ALL` 下开放 |
| `mccl-nccl/src/device/msccl_kernel_impl.h:1-434` | 1-434 | MSCCL 解释器、barrier、flags、kernel 表 |
| `mccl-nccl/src/include/msccl/msccl_struct.h:16-258` | 16-258 | MSCCL 常量、transmission/threadBlock/work/flag 结构 |
| `mccl-nccl/src/misc/msccl/msccl_lifecycle.cc:25-260` | 25-260 | `MSCCL_ENABLE`/force、兼容性、调度器/算法加载 |
| `mccl-nccl/src/misc/msccl/msccl_setup.cc:49-124` | 49-124 | `mscclSetupCount`、connections、sync flags |
| `mccl-nccl/src/misc/msccl/msccl_setup.cc:410-539` | 410-539 | `mscclSetupKernel`、workFifo、`hipExtLaunchKernel` |
| `mccl-nccl/src/misc/msccl/msccl_parser.cc:304-690` | 304-690 | 算法 XML 属性/step/type/依赖解析 |
| `mccl-nccl/src/device/common.h:18-42` | 18-42 | `COLL_UNROLL=2`、`__synclds` MXCC 分支 |
| `mccl-nccl/src/include/device.h:63-70` | 63-70 | `MXCC && MN_MIXED` 下 `WARP_SIZE=64`/`NCCL_MAX_NTHREADS=512` |

## 未决问题与验证边界

1. **未编译、未上机**：本卡仅做固定源码走读，没有在 C500/C550/C600-U 上编译或运行 mccl-nccl graph/MSCCL；`maca_smi` 返回值、`mcGetDeviceProperties`、MetaxLink XML、搜索性能和 MSCCL 解释器均未实测。
2. **MetaxLink XML 大小写**：`metaxLink`/`metaxlink` 不匹配是源码确定的；需要确认实际 `NCCL_TOPO_FILE` 导入路径是否另有外部预处理把大小写改写；如果没有，dump→load 回读会丢失 MetaxLink 连接，建议在 C500 上导出后用 `NCCL_TOPO_FILE` 复跑并打印 `mcclTopoGetLinkType`/`MCCL_TOPO_METAXLINK_ALL` 标志确认。
3. **`mcclTopoGetLinkType` 递归语义**：该函数把任意 `LINK_NVL` 路径（包括 `count>1` 的中间 GPU 路径）算作 MetaxLink，且递归最多 4 个中间 GPU；`allMetaxLink` 因此可能把“多跳可达”判成“全 MetaxLink”。C500 多卡拓扑下需打印每个 GPU 对的 `path->type/count` 与 `allMetaxLink` 结果，确认 LL128 门控是否符合预期。
4. **`mcGetDeviceProperties(...,0)`**：同构 C500 节点可能无影响；若存在多 SKU、异构 GPU 或 `MN_MIXED` 多 sub-die，所有 GPU XML 的 `sm/mxArch/arch` 都来自 device 0，可能导致拓扑带宽或 tuning 误判；需在目标机器验证。
5. **46.0 GB/s 常数**：`mcclTopoMetaxLinkSpeed` 忽略 `mxArch` 恒返回 46.0；C550/C600-U 的 MetaxLink 实际带宽未在源码中区分。`mcclTopoGetNchannels` 的 2×通道公式与 `speedArray` 的 48.0 顶层值都依赖此常数，需按硬件规格/实测校准。
6. **C500 `MN_MIXED` 与 WARP_SIZE**：`device.h:63-70` 只有在 `MXCC && MN_MIXED` 时 `WARP_SIZE=64`、`NCCL_MAX_NTHREADS=512`；多数 MSCCL/collective 代码以 `NCCL_MAX_NTHREADS` 为块大小。C500 构建是否定义 `MN_MIXED`、以及不定义时 32-lane 假设是否与硬件 64-lane wave 兼容，需查构建日志并实测。
7. **MSCCL `barrier()` 与 MACA**：`msccl_kernel_impl.h:50-57` 只有 AMD 与 PTX 分支；`common.h:28-34` 的 `__synclds()` 有 MXCC 分支但 `barrier()` 没有。需要确认 MACA 编译器是否接受 `bar.sync` PTX，或补 `__MACA__` 分支；在此之前不能假定 MSCCL kernel 可在 C500 编译/运行。
8. **MSCCL 功能边界**：`COMPILE_MSCCL_KERNEL` 是否在默认 MACA 构建中开启、`topo->mscclEnabled` 在 C500 默认模型里是否为 true（Rome 模型 `options` 中有 `mscclEnabled=1` 的条目，但通用 C500 拓扑可能不走 Rome 匹配）、`MSCCL_FORCE_ENABLE` 是否可用、`fullOps`/pre-post op 不支持、`MSCCL_MAX_NUM_THREAD_BLOCKS=64`/`MSCCL_MAX_COUNT=72`/`MSCCL_MAX_STEPS=64`/`MSCCL_MAX_REDUCE_FUSION=16` 的限制，都需要在 C500 上逐项验证。
9. **性能与搜索步数配额**：`NCCL_SEARCH_GLOBAL_TIMEOUT=3<<20` 等是递归步数步数配额而非墙钟；在 C500 多卡/多 NIC 拓扑上搜索耗时、是否因步数配额耗尽返回次优图、`mcclTopoDupChannels` 复制通道后的实际带宽，均未测量。
10. **XML/JSON 导出**：`NCCL_TOPO_DUMP_FILE` 与 `NCCL_GRAPH_FILE` 的版本号（topology 2、graph 1）、属性字段与外部工具兼容性未验证；`latencyinter` 在导入时可选、导出时总是写；`mcclTopoGetXmlFromGraphs` 输出每个 channel 的 net/gpu 顺序与解析器假设需对照检查。
