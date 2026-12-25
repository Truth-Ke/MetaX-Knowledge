---
type: Guide
title: 'MCCL 多机 RDMA / RoCE / InfiniBand 环境变量矩阵与 hang/吞吐诊断'
description: '固定源码 mccl-nccl@157bc6bb 的多机通信配置与诊断手册：NCCL_PARAM 宏实际读取 MCCL_ 前缀而直接 mcclGetEnv 读取 NCCL_ 前缀的前后缀陷阱；IB/RoCE HCA、GID/TC/SL/PKEY、GDR、PXN、CrossNIC、拓扑 XML、socket 接口、buffer/chunk、协议/算法与调试输出默认值；多机 hang/吞吐诊断清单；status draft，源码核验、未上机实测。'
tags:
- task.debugging
- task.integration
- task.lookup
- topic.runtime
- topic.debugging
- topic.parallelism
- topic.architecture
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
aliases:
- mccl-multinode-rdma-diagnostics
- MCCL 多机环境变量矩阵
- MCCL IB RoCE env
- mccl prefix trap MCCL_ vs NCCL_
- mccl pxn cross nic topology
- mccl ib hca gid tc sl
- mccl hang throughput checklist
- mccl buffer chunk tuning
sources:
- key: mccl-param-h
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/include/param.h#L20-L44
  locator: src/include/param.h
  role: header
- key: mccl-param-cc
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/misc/param.cc#L62-L87
  locator: src/misc/param.cc
  role: implementation
- key: mccl-init-buff
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/init.cc#L1037-L1075
  locator: src/init.cc
  role: implementation
- key: mccl-init-comm
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/init.cc#L1953-L1967
  locator: src/init.cc
  role: implementation
- key: mccl-init-config
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/init.cc#L2180-L2232
  locator: src/init.cc
  role: implementation
- key: mccl-init-cap
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/init.cc#L908-L909
  locator: src/init.cc
  role: implementation
- key: mccl-init-cap-use
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/init.cc#L972-L977
  locator: src/init.cc
  role: implementation
- key: mccl-net
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/net.cc#L333-L523
  locator: src/net.cc
  role: implementation
- key: mccl-ext-net
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/ext-net/README.md#L1-L35
  locator: ext-net/README.md
  role: reference
- key: mccl-ib-params
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/transport/net_ib.cc#L83-L111
  locator: src/transport/net_ib.cc
  role: implementation
- key: mccl-ib-init
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/transport/net_ib.cc#L187-L300
  locator: src/transport/net_ib.cc
  role: implementation
- key: mccl-ib-gdr
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/transport/net_ib.cc#L349-L420
  locator: src/transport/net_ib.cc
  role: implementation
- key: mccl-ib-qp
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/transport/net_ib.cc#L693-L755
  locator: src/transport/net_ib.cc
  role: implementation
- key: mccl-ib-qp-setup
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/transport/net_ib.cc#L800-L875
  locator: src/transport/net_ib.cc
  role: implementation
- key: mccl-paths-p2p
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/paths.cc#L277-L369
  locator: src/graph/paths.cc
  role: implementation
- key: mccl-paths-gdr
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/paths.cc#L391-L470
  locator: src/graph/paths.cc
  role: implementation
- key: mccl-paths-pxn
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/paths.cc#L547-L589
  locator: src/graph/paths.cc
  role: implementation
- key: mccl-paths-impl
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/paths.cc#L695-L730
  locator: src/graph/paths.cc
  role: implementation
- key: mccl-paths-mxlink
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/paths.cc#L790-L825
  locator: src/graph/paths.cc
  role: implementation
- key: mccl-search-crossnic
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/search.cc#L16-L16
  locator: src/graph/search.cc
  role: implementation
- key: mccl-search-pxn
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/search.cc#L1198-L1265
  locator: src/graph/search.cc
  role: implementation
- key: mccl-search-graph
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/search.cc#L915-L925
  locator: src/graph/search.cc
  role: implementation
- key: mccl-tuning-match
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/tuning.cc#L34-L52
  locator: src/graph/tuning.cc
  role: implementation
- key: mccl-tuning-env
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/tuning.cc#L269-L322
  locator: src/graph/tuning.cc
  role: implementation
- key: mccl-tuning-threads
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/tuning.cc#L12-L31
  locator: src/graph/tuning.cc
  role: implementation
- key: mccl-enqueue-p2p
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/enqueue.cc#L562-L610
  locator: src/enqueue.cc
  role: implementation
- key: mccl-enqueue-thresholds
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/enqueue.cc#L927-L927
  locator: src/enqueue.cc
  role: implementation
- key: mccl-enqueue-ll128
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/enqueue.cc#L1749-L1752
  locator: src/enqueue.cc
  role: implementation
- key: mccl-topo-env
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/topo.cc#L770-L875
  locator: src/graph/topo.cc
  role: implementation
- key: mccl-topo-mxlink
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/topo.cc#L20-L30
  locator: src/graph/topo.cc
  role: implementation
- key: mccl-topo-h
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/topo.h#L58-L119
  locator: src/graph/topo.h
  role: header
- key: mccl-socket
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/misc/socket.cc#L325-L358
  locator: src/misc/socket.cc
  role: implementation
- key: mccl-net-socket
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/transport/net_socket.cc#L237-L284
  locator: src/transport/net_socket.cc
  role: implementation
- key: mccl-debug
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/debug.cc#L26-L112
  locator: src/debug.cc
  role: implementation
- key: mccl-init-agg
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/init.cc#L541-L553
  locator: src/init.cc
  role: implementation
- key: mccl-shm
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/transport/shm.cc#L38-L46
  locator: src/transport/shm.cc
  role: implementation
- key: mccl-p2p-params
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/transport/p2p.cc#L314-L327
  locator: src/transport/p2p.cc
  role: implementation
- key: vllm-nodes-doc
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/docs/getting_started/deployment/en.md#L96-L117
  locator: docs/getting_started/deployment/en.md
  role: reference
claims:
- id: env-prefix-matrix
  kind: code
  section: 环境变量前后缀矩阵与真实读取路径
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mccl-param-h
  - mccl-param-cc
  - mccl-ib-init
  - mccl-socket
  - mccl-debug
  - mccl-tuning-env
  - vllm-nodes-doc
  note: NCCL_PARAM/MCCL_PARAM 宏传入 mcclLoadParam("MCCL_" env)，所以 IB/Net/P2P/buffer 等数值参数实际读取 MCCL_* 前缀；直接 mcclGetEnv 读取字面 NCCL_*（DEBUG/PROTO/ALGO/TOPO_FILE/SOCKET_IFNAME/COMM_ID/NET 等）；vLLM 部署文档写 MCCL_SOCKET_IFNAME 而源码读 NCCL_SOCKET_IFNAME，MCCL_IB_HCA 则是真实 raw getenv（日志仍写 NCCL_IB_HCA）。
- id: ib-roce-path
  kind: code
  section: 多机 RDMA / RoCE / IB 配置路径
  scope:
    platforms:
    - c550
    - c600u
    - c500
  evidence:
  - mccl-net
  - mccl-ext-net
  - mccl-ib-params
  - mccl-ib-init
  - mccl-ib-gdr
  - mccl-ib-qp
  - mccl-ib-qp-setup
  - mccl-paths-gdr
  note: 网络选择顺序 plugin→IB→Socket；IB 初始化需 OOB IP 接口，MCCL_IB_HCA 支持列表/^取反/=精确；RoCE 用 GID index/TC/SL/PKEY，IB 用 LID/SL；GDR 需 GPU/NIC 双侧支持 + /sys/kernel/mm/memory_peers/mxcd/version，距离阈值由 NCCL_NET_GDR_LEVEL（默认 PXB）控制。
- id: topo-pxn-crossnic
  kind: code
  section: 拓扑、PXN、CrossNIC 与链路诊断
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mccl-topo-env
  - mccl-topo-mxlink
  - mccl-topo-h
  - mccl-paths-p2p
  - mccl-paths-pxn
  - mccl-paths-impl
  - mccl-paths-mxlink
  - mccl-search-crossnic
  - mccl-search-pxn
  - mccl-search-graph
  note: 拓扑 XML 可由 NCCL_TOPO_FILE 覆盖，默认 /var/run/nvidia-topologyd/virtualTopology.xml；MXCC 链接字符串是 MetaxLink；PXN 默认关闭（MCCL_PXN_DISABLE=1），CrossNIC 默认 2 使 graph->crossNic=0（仅 =1 启用）；P2P 默认 level 到 PATH_SYS，Intel/ARM/Zhaoxin CPU 收到 PXB。
- id: proto-buffer-p2p
  kind: code
  section: 协议/算法、buffer 与 P2P 阈值
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mccl-init-buff
  - mccl-tuning-env
  - mccl-tuning-threads
  - mccl-enqueue-p2p
  - mccl-enqueue-thresholds
  - mccl-enqueue-ll128
  - mccl-init-agg
  - mccl-shm
  - mccl-p2p-params
  note: Simple buffer 默认 4 MiB，LL/LL128 由设备常量推导；p2p chunk 默认 net/pci 128 KiB、nvl 512 KiB 且受 buffSizes[SIMPLE]/8 夹紧；LL128 默认自动关闭（MCCL_FAKE_HCCL_CAP=119 + tuning switch），且 enqueue 还要求 MCCL_TOPO_METAXLINK_ALL；MCCL_LL128_FORCE_ENABLE 无读取点；P2P LL 阈值 16 KiB、P2P net 阈值 128 KiB、intranet 阈值 8 MiB。
- id: hang-throughput-checklist
  kind: doc
  section: 多机 hang / 吞吐诊断清单
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mccl-debug
  - mccl-net
  - mccl-socket
  - mccl-net-socket
  - mccl-ib-init
  - mccl-init-comm
  - mccl-init-config
  - mccl-topo-env
  note: 诊断按“实际 env 名是否被读取→网络插件/IB/Socket 选中→拓扑 XML 与链路→GDR/PXN/CrossNIC→buffer/chunk→协议/算法→代理/线程/launch mode”顺序；日志中的 NCCL_ 名字不等于实际读取的 env 名，必须对照源码。
---
**直接结论**：排查 MCCL 多机问题，第一件事不是改参数，而是确认**变量名是否被源码读取**。固定快照 `mccl-nccl@157bc6bb` 中，`NCCL_PARAM(...)`/`MCCL_PARAM(...)` 宏实际加载的环境变量名是 `MCCL_<env>`，而 `mcclGetEnv("NCCL_...")` 读取字面 `NCCL_<name>`；因此 `MCCL_IB_TC`/`MCCL_IB_GID_INDEX`/`MCCL_PXN_DISABLE`/`MCCL_CROSS_NIC`/`MCCL_BUFFSIZE` 与 `NCCL_PROTO`/`NCCL_ALGO`/`NCCL_TOPO_FILE`/`NCCL_SOCKET_IFNAME`/`NCCL_NET_GDR_LEVEL` 是两套并存的命名。把标准 `NCCL_IB_*` 或 `NCCL_CROSS_NIC` 直接搬过来，可能完全不生效而且日志不会报错。基础集合通信协议与拓扑卡见 [mccl-nccl 协议、拓扑与 MACA 集合通信](mccl-nccl-protocols-topologies-and-maca-collectives.md)。

## 核心结论

- **前缀陷阱是第一位**：`src/include/param.h:20-44` 的 `NCCL_PARAM` 与 `MCCL_PARAM` 都调用 `mcclLoadParam("MCCL_" env, ...)`；`src/misc/param.cc:62-87` 只做 `getenv(env)` 并缓存解析值，没有 `NCCL_`→`MCCL_` 的别名回退。因此 `NCCL_PARAM(IbTc, "IB_TC", 0)` 读的是 `MCCL_IB_TC`，不是 `NCCL_IB_TC`。
- **哪些是 `NCCL_*`**：直接 `mcclGetEnv` 的项包括 `NCCL_DEBUG`、`NCCL_DEBUG_SUBSYS`、`NCCL_DEBUG_FILE`、`NCCL_PROTO`、`NCCL_ALGO`、`NCCL_TOPO_FILE`、`NCCL_TOPO_DUMP_FILE`、`NCCL_GRAPH_FILE`、`NCCL_GRAPH_DUMP_FILE`、`NCCL_SOCKET_FAMILY`、`NCCL_SOCKET_IFNAME`、`NCCL_COMM_ID`、`NCCL_LAUNCH_MODE`、`NCCL_NET`、`NCCL_NET_PLUGIN`、`NCCL_COLLNET_ENABLE`、`NCCL_P2P_DISABLE`/`NCCL_P2P_LEVEL`、`NCCL_NET_GDR_LEVEL`，以及 `NCCL_TUNING_FILE`/`NCCL_RINGS`/`MCCL_TREES` 的 raw `getenv`。注意 `MCCL_IGNORE_CPU_AFFINITY` 由 `NCCL_PARAM` 声明，实际读的是 `MCCL_` 前缀，不是 `NCCL_`。
- **哪些是 `MCCL_*`**：`MCCL_IB_HCA` 走 raw `getenv("MCCL_IB_HCA")`（`src/transport/net_ib.cc:208-209`）但日志打印 `NCCL_IB_HCA set to ...`；IB 其余参数、GDR、PXN、CrossNIC、P2P 阈值、buffer/chunk、socket threads 等全部走 `MCCL_*` 宏；`MCCL_FAKE_HCCL_CAP` 默认 119（不是 80/90）会覆盖每个 rank 的 `cudaCompCap`，并默认让 LL128 自动使能为 0。
- **默认网络路线**：`mcclNets[3] = { plugin, IB, Socket }`；先 `dlopen("libmccl-net-<NCCL_NET_PLUGIN>.so")` 或 `libmccl-net.so`，找 `mcclNetPlugin_v8/v7/v6/v5`；`mcclNetInit` 逐个检查 `init()` 成功且 `devices()>0`、`NCCL_NET` 名称大小写不敏感匹配、device version 检查；都失败时 `WARN("Error: network %s not found.")` 返回 `mcclInvalidUsage`。
- **多机默认链路开关**：`MCCL_PXN_DISABLE` 默认 1（PXN 关闭），`MCCL_CROSS_NIC` 默认 2 且只有 `==1` 才把 `graph->crossNic` 置 1（默认跨 NIC 关闭）；`NCCL_NET_GDR_LEVEL` 默认 `PATH_PXB`；`MCCL_NET_GDR_READ` 默认 -2（自动）；`MCCL_IB_GID_INDEX/TC/SL/PKEY` 默认全 0；`MCCL_IB_TIMEOUT=18`、`MCCL_IB_RETRY_CNT=7`；`MCCL_IB_QPS_PER_CONNECTION=1`。
- **文档与源码有已知不一致**：vLLM-metax 部署文档写 `MCCL_SOCKET_IFNAME`（`vLLM-metax/docs/getting_started/deployment/en.md:96-117`），但 `mcclFindInterfaces` 实际读 `NCCL_SOCKET_IFNAME`（`src/misc/socket.cc:331-336`）；`MCCL_IB_HCA` 在文档与源码一致（但日志名不一致）。现场配置以源码实际读取名为准。

## 环境变量前后缀矩阵与真实读取路径

| 实际生效的 env 名 | 声明/读取点 | 默认值 | 作用与诊断要点 |
|---|---|---|---|
| `NCCL_DEBUG` | `mcclGetEnv`（`src/debug.cc:29-43`） | 未设为 `NONE` | `VERSION/WARN/INFO/ABORT/TRACE`（大小写不敏感） |
| `NCCL_DEBUG_SUBSYS` | `mcclGetEnv`（`src/debug.cc:49-91`） | `INIT,ENV` | 逗号列表或 `^INIT,COLL` 取反；支持 `INIT/COLL/P2P/SHM/NET/GRAPH/TUNING/ENV/ALLOC/CALL/PROXY/NVLS/ALL` |
| `NCCL_DEBUG_FILE` | `mcclGetEnv`（`src/debug.cc:101-135`） | stdout | 仅 level > VERSION 生效；支持 `%h`（hostname）、`%p`（pid）、`%%`；`fopen(..., "w")` 截断写入 |
| `NCCL_PROTO` | `mcclGetEnv`（`src/graph/tuning.cc:274-278`） | 全启用，LL128 自动（2） | 逗号列表或 `^` 取反；`LL/LL128/Simple`；只影响带宽选择，不改变实际协议实现 |
| `NCCL_ALGO` | `mcclGetEnv`（`src/graph/tuning.cc:279-283`） | 全启用 | `Tree/Ring/CollNetDirect/CollNetChain/NVLS/NVLSTree`；CollNet/NVLS 还会被拓扑能力强制关闭 |
| `NCCL_TOPO_FILE` | `mcclGetEnv`（`src/graph/topo.cc:773-780`） | 尝试 `/var/run/nvidia-topologyd/virtualTopology.xml` | 覆盖拓扑 XML；不存在时自动探测 GPU/NIC 重建 XML |
| `NCCL_TOPO_DUMP_FILE` | `mcclGetEnv`（`src/graph/topo.cc:871-875`） | 无 | 指定 rank 写出拓扑 XML；配合 `MCCL_TOPO_DUMP_FILE_RANK` |
| `MCCL_TOPO_DUMP_FILE_RANK` | `NCCL_PARAM(TopoDumpFileRank, "TOPO_DUMP_FILE_RANK", 0)`（`src/graph/topo.cc:735`） | 0 | 哪个 rank 写 `NCCL_TOPO_DUMP_FILE` |
| `NCCL_GRAPH_FILE` | `mcclGetEnv`（`src/graph/search.cc:935-943`） | 无 | 从 XML 读用户自定义 graph/channel |
| `NCCL_GRAPH_DUMP_FILE` | `mcclGetEnv`（`src/graph/search.cc:1159-1161`） | 无 | 写出搜索到的 graph |
| `MCCL_GRAPH_DUMP_FILE_RANK` | `NCCL_PARAM(GraphDumpFileRank, "GRAPH_DUMP_FILE_RANK", 0)`（`src/init.cc:1078`） | 0 | 哪个 rank 写 graph dump |
| `NCCL_P2P_DISABLE` | `mcclGetLevel`（`src/graph/paths.cc:307-310`） | 无 | 值为 1 时把 P2P level 置 0（禁用 P2P） |
| `NCCL_P2P_LEVEL` | `mcclGetLevel`（`src/graph/paths.cc:307-310`） | 自动（PATH_SYS 或 CPU 相关 PXB） | 名称 `LOC/PIX/PXB/PHB/SYS` 或旧数字；与 `NCCL_P2P_DISABLE` 一起解析 |
| `NCCL_NET_GDR_LEVEL` | `mcclGetLevel`（`src/graph/paths.cc:433-434`） | `PATH_PXB`（特殊 AMD Rome 拓扑可到 PHB） | GPU 到 NIC 的距离 ≤ level 才启用 GDR |
| `NCCL_SOCKET_FAMILY` | `mcclGetEnv`（`src/misc/socket.cc:90-100`） | 自动 | `AF_INET`/`AF_INET6` |
| `NCCL_SOCKET_IFNAME` | `mcclGetEnv`（`src/misc/socket.cc:331-336`） | 自动顺序 | 用户显式指定；支持 `^` 取反、`=` 精确（`findInterfaces`） |
| `NCCL_COMM_ID` | `mcclGetEnv`（`src/init.cc:2348-2352`、`src/misc/socket.cc:343-349`） | 无 | 根节点 bootstrap 地址；socket 自动选接口时优先同子网接口 |
| `NCCL_LAUNCH_MODE` | `mcclGetEnv`（`src/init.cc:1954-1966`） | `PARALLEL` | 仅 rank0 的 intraRank 读取；`GROUP` 大小写不敏感选择 group launch，其余 PARALLEL |
| `NCCL_NET` | `mcclGetEnv`（`src/init.cc:2213-2222`） | 无（按顺序选第一个可用） | 与插件名大小写不敏感匹配；`IB`/`Socket` 或插件 `name` |
| `NCCL_NET_PLUGIN` | `mcclGetEnv`（`src/net.cc:345-351`） | 无 | 将插件库名变为 `libmccl-net-<name>.so`；未设则为 `libmccl-net.so` |
| `NCCL_COLLNET_ENABLE` | `mcclGetEnv`（`src/init.cc:1565-1571`） | 不支持或不生效 | 必须字面等于 `"1"` 才强制 `collNetSupport=1`；其它值忽略 |
| `NCCL_TUNING_FILE` | raw `getenv`（`src/init.cc:127-130`） | 无 | 需 `MCCL_USE_FILE_TUNING=1`（默认 1）才读 |
| `NCCL_RINGS` / `MCCL_TREES` | raw `getenv`（`src/graph/search.cc:948-949`） | 无 | 用户自定义 ring/tree 顺序；注意两者前缀不一致 |
| `NCCL_HOSTID` | `mcclGetEnv`（`src/misc/utils.cc:104`） | 无 | 覆盖 host hash 的身份源之一 |
| `NCCL_CUDA_PATH` | `mcclGetEnv`（`src/misc/cudawrap.cc:179-183`） | `libcuda.so` | 驱动库路径；MACA 下为兼容层路径 |
| `CUDA_LAUNCH_BLOCKING` / `MACA_LAUNCH_BLOCKING` | `mcclGetEnv`（`src/misc/cudawrap.cc:170-171`、`src/misc/macawrap.cc:47-48`） | 无 | 非空且非 `"0"` 时置 launch blocking |
| `MCCL_IB_HCA` | raw `getenv`（`src/transport/net_ib.cc:208-215`） | 全部活跃 IB/RoCE 端口 | 列表、`^` 取反、`=` 精确；日志写 `NCCL_IB_HCA set to`，实际变量是 MCCL |
| `MCCL_IB_GID_INDEX` | `NCCL_PARAM`（`src/transport/net_ib.cc:83`） | 0 | RoCE GID 索引；IB 不使用 |
| `MCCL_IB_TC` | `NCCL_PARAM`（`src/transport/net_ib.cc:89`） | 0 | RoCE traffic class（`grh.traffic_class`） |
| `MCCL_IB_SL` | `NCCL_PARAM`（`src/transport/net_ib.cc:88`） | 0 | IB/RoCE service level（`ah_attr.sl`） |
| `MCCL_IB_PKEY` | `NCCL_PARAM`（`src/transport/net_ib.cc:86`） | 0 | QP INIT 的 `pkey_index` |
| `MCCL_IB_TIMEOUT` | `NCCL_PARAM`（`src/transport/net_ib.cc:84`） | 18 | QP RTS timeout |
| `MCCL_IB_RETRY_CNT` | `NCCL_PARAM`（`src/transport/net_ib.cc:85`） | 7 | QP RTS retry_cnt；`rnr_retry=7` 硬编码 |
| `MCCL_IB_USE_INLINE` | `NCCL_PARAM`（`src/transport/net_ib.cc:87`） | 0 | 打开 QP `max_inline_data = sizeof(mcclIbSendFifo)` 并使 recv FIFO 用 `IBV_SEND_INLINE` |
| `MCCL_IB_AR_THRESHOLD` | `NCCL_PARAM`（`src/transport/net_ib.cc:90`） | 8192 | 自适应路由（AR）启用时的发送长度阈值 |
| `MCCL_IB_ADAPTIVE_ROUTING` | `NCCL_PARAM`（`src/transport/net_ib.cc:92`） | -2（自动） | IB 默认 1，RoCE 默认 0；非 -2 时覆盖 |
| `MCCL_IB_PCI_RELAXED_ORDERING` | `NCCL_PARAM`（`src/transport/net_ib.cc:91`） | 2 | 1/2 查询 IBV relaxed ordering 能力；决定日志 `[RO]` |
| `MCCL_IB_DISABLE` | `NCCL_PARAM`（`src/transport/net_ib.cc:109`） | 0 | 非 0 直接让 IB init 失败，回落 Socket/plugin |
| `MCCL_IB_MERGE_VFS` / `MCCL_IB_MERGE_NICS` | `NCCL_PARAM`（`src/transport/net_ib.cc:110-111`） | 1 / 1 | VF 归一化和多端口 NIC 合并（同名 PCI 路径+guid+link）；合并后 speed 相加 |
| `MCCL_IB_QPS_PER_CONNECTION` | `NCCL_PARAM`（`src/transport/net_ib.cc:650`） | 1 | 每 connection 的 QP 数（按 merged dev 轮转） |
| `MCCL_IB_SPLIT_DATA_ON_QPS` | `NCCL_PARAM`（`src/transport/net_ib.cc:1316`） | 0 | 数据是否按 QP 拆分，否则按 ndev 分 |
| `MCCL_GDR_FLUSH_DISABLE` | `NCCL_PARAM`（`src/transport/net_ib.cc:975`） | 0 | 关闭 GDR recv buffer 的 flush dummy buffer |
| `MCCL_NET_GDR_READ` | `NCCL_PARAM(NetGdrRead, "NET_GDR_READ", -2)`（`src/graph/paths.cc:391`） | -2 | 0 禁用 read/GDR read；<0 自动；>0 允许（仍受距离/能力限制） |
| `MCCL_NET_FORCE_FLUSH` | `NCCL_PARAM`（`src/graph/paths.cc:473`） | 0 | 控制高算力设备上的 flush 需求（MXCC 分支另有空实现边界） |
| `MCCL_NET_DISABLE_INTRA` | `NCCL_PARAM`（`src/graph/paths.cc:488`） | 1 | 1 时 intranet 路径不启用；MXCC 的 `canConnect` 直接返回可连 |
| `MCCL_PXN_DISABLE` | `NCCL_PARAM`（`src/graph/paths.cc:547`） | 1 | 默认关闭 PXN；非 1 时启用 PXN；插件 v4 会被代码强制关闭 |
| `MCCL_P2P_PXN_LEVEL` | `NCCL_PARAM`（`src/graph/search.cc:1199`） | 2 | 0 关闭 PXN、1 需要时用、2 尽量用；仅在 `mcclPxnDisable()!=1` 时生效 |
| `MCCL_CROSS_NIC` | `NCCL_PARAM(CrossNic, "CROSS_NIC", 2)`（`src/graph/search.cc:16`） | 2 | 只有 `==1` 才令 `graph->crossNic=1`；0/2 都禁用跨 NIC graph |
| `MCCL_NET_SHARED_BUFFERS` / `MCCL_NET_SHARED_COMMS` | `NCCL_PARAM`（`src/transport/net.cc:169-170`） | -2 / 1 | network 共享 buffer/通信开关 |
| `MCCL_GDRCOPY_ENABLE` / `MCCL_GDRCOPY_FIFO_ENABLE` | `NCCL_PARAM`（`src/init.cc:92`、`:552`） | 0 / 1 | GDRCOPY 支持与 workFifo 放到 GDR 内存 |
| `MCCL_GDRCOPY_SYNC_ENABLE` / `MCCL_GDRCOPY_FLUSH_ENABLE` | `NCCL_PARAM`（`src/transport/net.cc:239-241`） | 1 / 0 | RX proxy tail 同步 / PCI-E flush |
| `MCCL_DMABUF_ENABLE` | `MCCL_PARAM`（`src/misc/macawrap.cc:30`） | 0 | 启用 MACA DMA-BUF 路径 |
| `MCCL_NSOCKS_PERTHREAD` / `MCCL_SOCKET_NTHREADS` | `NCCL_PARAM`（`src/transport/net_socket.cc:117-118`） | -2 / -2（自动） | 自动：AWS vendor `0x1d0f` 为 threads=2/socks=8；GCP `0x1ae0` 为 threads=4/socks=1；其余 0/1；上限 threads 16、socks 64 |
| `MCCL_BUFFSIZE` / `MCCL_LL_BUFFSIZE` / `MCCL_LL128_BUFFSIZE` | `NCCL_PARAM`（`src/init.cc:1040-1042`） | -2 → 默认 | -2 哨兵；Simple 默认 `1<<22`=4 MiB；LL/LL128 由设备常量推导 |
| `MCCL_P2P_NET_CHUNKSIZE` / `MCCL_P2P_PCI_CHUNKSIZE` / `MCCL_P2P_NVL_CHUNKSIZE` | `NCCL_PARAM`（`src/init.cc:1044-1046`） | 128 KiB / 128 KiB / 512 KiB | 按 nNodes/MNNVL/all-NVLink 选择；夹紧到 `buffSizes[SIMPLE]/NCCL_STEPS`（`NCCL_STEPS=8`） |
| `MCCL_P2P_LL_THRESHOLD` | `NCCL_PARAM`（`src/enqueue.cc:562`） | 16384 | P2P 小消息用 LL 的字节阈值 |
| `MCCL_P2P_NET_THRESHOLD` | `MCCL_PARAM`（`src/enqueue.cc:927`） | 131072 | 同一 P2P net 调度阈值（注意它用 MCCL_PARAM 也是 `MCCL_` 前缀） |
| `MCCL_INTRANET_THRESHOLD` | `NCCL_PARAM`（`src/enqueue.cc:1913`） | 8388608 | 8 MiB 以上才走 intranet 路径 |
| `MCCL_P2P_USE_CUDA_MEMCPY` / `MCCL_P2P_READ_ENABLE` / `MCCL_P2P_DIRECT_DISABLE` | `NCCL_PARAM`（`src/transport/p2p.cc:112`、`:315-316`） | 0 / -2 / 0 | memcpy 模式、read/write 选择（非 -2 覆盖拓扑默认）、同进程直连禁用 |
| `MCCL_SHM_DISABLE` / `MCCL_SHM_USE_CUDA_MEMCPY` / `MCCL_SHM_MEMCPY_MODE` / `MCCL_SHM_LOCALITY` | `NCCL_PARAM`（`src/transport/shm.cc:40-45`） | 0 / 0 / send_side(1) / recv_side(2) | 共享内存传输开关、memcpy 路径、发送/接收侧工作模式与 locality |
| `MCCL_NTHREADS` / `MCCL_LL128_NTHREADS` / `MCCL_NET_OVERHEAD` | `NCCL_PARAM`（`src/graph/tuning.cc:12-13`、`:109`） | -2 / -2 / -2 | 线程数自动/显式（必须 WARP 倍数）；net overhead 自动按 CPU 厂商 1.0/2.0 |
| `MCCL_FAKE_HCCL_CAP` | `NCCL_PARAM`（`src/init.cc:908`） | 119 | 覆盖所有 rank 的 `cudaCompCap`（`:972-977`），影响 LL128 自动使能与 `AllRankMetax` |
| `MCCL_LL128_FORCE_ENABLE` | 声明于 `src/init.cc:548` | 0 | **无任何读取点**（死参数）；不能靠它打开 LL128 |
| `MCCL_WORK_FIFO_DEPTH` | `NCCL_PARAM`（`src/init.cc:553`） | 262144 | 必须是 2 的幂，否则告警 `NCCL_WORK_FIFO_DEPTH`（日志名）并回退 `64<<10` |
| `MCCL_IGNORE_CPU_AFFINITY` | `NCCL_PARAM`（`src/graph/topo.cc:993`） | 0 | 0 时取进程 affinity 与 GPU 近邻 CPU mask 的交集；1 时直接用 GPU 近邻 mask |
| `MCCL_ENABLE_INTRANET` | `MCCL_PARAM`（`src/graph/paths.cc:734`） | -2 | 设为 1 强制 `MCCL_TOPO_FORCE_INTRA`（不自动删除 intranet 路径） |

> **读取路径规则**：`NCCL_PARAM(name, env, def)` → `mcclLoadParam("MCCL_" env, ...)` → `mcclGetEnv("MCCL_" env)` → `getenv`；`MCCL_PARAM` 同前缀但带初始化互斥锁。`mcclGetEnv` 只做 `pthread_once(initEnv); getenv(name)`（`src/misc/param.cc:83-87`）。因此上表“实际 env 名”列已把源码里的 `NCCL_PARAM` 默认前缀计入；源码注释/告警/INFO 里的 `NCCL_*` 名字经常只是模板文本，不能据此推断实际读取名。

## 多机 RDMA / RoCE / IB 配置路径

**1) 网络插件与内置后端选择顺序**

- `mcclNets[3] = { nullptr, &mcclNetIb, &mcclNetSocket }`；plugin 初始化成功时填 `mcclNets[0]`（`src/net.cc:333-402`）。插件库名：设 `NCCL_NET_PLUGIN` 时为 `libmccl-net-<name>.so`，否则 `libmccl-net.so`；`dlopen` 失败或找不到 v5+ 符号时静默回退内建实现（`ext-net/README.md:1-35` 描述同一命名约定）。
- `mcclNetInit`：从 `comm->config.netName` 开始，遍历 3 个后端；`netGetState` 要求 `init(mcclDebugLog)==success` 且 `devices(&ndev)>0`，否则标记 Disabled；`NCCL_NET` 非空时用 `strcasecmp` 比较 `mcclNets[i]->name`；再查 device version（`mcclNetCheckDeviceVersion`），不匹配则跳过；选中后若同索引有 collNet 且 enabled 则同时挂 `comm->mcclCollNet`；都失败 → `WARN("Error: network %s not found.")` 并返回 `mcclInvalidUsage`（`src/net.cc:463-523`）。
- `NCCL_NET` 的覆盖位置在 `envConfigOverride`：若 env 非空则替换 comm config 的 `netName`；`NCCL_NET` 未设时沿用用户 config 或默认 NULL（`src/init.cc:2180-2222`）。
- **诊断含义**：`NCCL_NET=IB` 但 `mcclNets[1]` 初始化失败（如 `MCCL_IB_DISABLE=1` 或找不到 OOB IP 接口）时，不会自动退到 Socket，而会直接报 `Error: network IB not found.`；只有不指定 `NCCL_NET` 时才按 plugin→IB→Socket 顺序选择首个 enabled 后端。

**2) IB/RoCE 设备发现与 HCA 过滤**

- `mcclIbInit` 先 `wrap_ibv_symbols()`，再 `mcclFindInterfaces` 找一个 OOB IP 接口；找不到则 `WARN("NET/IB : No IP interface found.")` 并返回失败（`src/transport/net_ib.cc:187-201`）。注意这个接口发现与 socket 共用 `mcclFindInterfaces`，因此 `NCCL_SOCKET_IFNAME` 也影响 IB 的 OOB 接口选择；文档写 `MCCL_SOCKET_IFNAME` 并不会被读取。
- `MCCL_IB_HCA` 解析（`:208-246`）：支持逗号/前缀列表；前缀 `^` 表示取反；前缀 `=` 表示精确匹配。只接受 `IBV_PORT_ACTIVE` 且 link layer 为 InfiniBand 或 Ethernet（RoCE）的端口；过滤条件为 `matchIfList(...) ^ searchNot`。未设置 `MCCL_IB_HCA` 时接受全部活跃端口（受 `MAX_IB_DEVS=32` 限制）。
- 端口速度由 `active_speed`×`active_width` 查表（SDR 2.5 / DDR 5 / QDR 10 / FDR 14 / EDR 25 / HDR 50 / NDR 100 Gbps；width 1/4/8/12/2）；`MCCL_IB_MERGE_NICS=1` 时按相同 PCI 路径+guid+link 合并最多 2 个 dev（`NCCL_IB_MAX_DEVS_PER_NIC=2`），合并名以 `+` 连接，速度相加；`MCCL_IB_MERGE_VFS=1` 时把 VF 的 PCI 路径低位归零以合并（`:113-184`、`:243-299`）。
- 日志 `INFO(NCCL_INIT|NCCL_NET, "NET/IB : Using ... [RO] ...")` 列出每个 merged dev 是 `IB` 还是 `RoCE`，以及 relaxed ordering 能力；看不到 IB 设备时优先看这条日志与 `MCCL_IB_HCA` 过滤、`MCCL_IB_DISABLE`、OOB IP 接口、端口是否 Active。

**3) RoCE vs IB 的 QP 配置差异**

| 参数 | IB 路径 | RoCE（Ethernet link layer）路径 |
|---|---|---|
| 寻址 | `ah_attr.is_global=0`、`dlid=info->lid` | `is_global=1`、`dgid` 来自 `info->spn/iid`、`sgid_index=MCCL_IB_GID_INDEX`、`traffic_class=MCCL_IB_TC`、`hop_limit=255` |
| L2/L3 字段 | `ah_attr.sl=MCCL_IB_SL` | `ah_attr.sl=MCCL_IB_SL` |
| MTU | `info->mtu`（端口 `active_mtu`） | 同左 |
| PKEY | `pkey_index=MCCL_IB_PKEY`（QP INIT） | 同左 |
| Timeout/Retry | `MCCL_IB_TIMEOUT=18`、`MCCL_IB_RETRY_CNT=7`、`rnr_retry=7` | 同左 |
| 其他 | `max_dest_rd_atomic=1`、`max_rd_atomic=1`、`min_rnr_timer=12` | 同左；连接阶段查询/设置 ECE（`wrap_ibv_set_ece` 日志包含 vendor_id/options/comp_mask） |

- QP 创建：`MCCL_IB_QPS_PER_CONNECTION` 决定每 connection 的 QP 数（`:803`），按 merged dev 轮转分配；`MCCL_IB_SPLIT_DATA_ON_QPS` 决定发送时按全部 QP 拆分还是按 ndev 拆分；`MCCL_IB_USE_INLINE` 打开 inline 小包/recv FIFO；`MCCL_IB_AR_THRESHOLD=8192` 在与 AR 结合时决定何时对发送使用 adaptive routing（`:1345-1375`）。
- 每个 QP 的 log（IB 或 RoCE）包含 qpn/mtu/LID（IB）或 GID、ECE 信息（RoCE）、fifoRkey/fifoLkey；排查 QP 状态、GID 选错、RoCE 路由不通时先筛 `NET/IB` 日志。

**4) GDR（GPU Direct RDMA）与 DMA-BUF**

- `mcclIbGdrSupport`：MXCC 分支检查 `/sys/kernel/mm/memory_peers/mxcd/version` 是否存在（存在=1，不存在=0）（`src/transport/net_ib.cc:349-367`）；`mcclIbGetProperties` 若 GDR 支持则 `ptrSupport |= NCCL_PTR_CUDA`，若 DMA-BUF 测试通过则 `|= NCCL_PTR_DMABUF`（`:403-420`）。
- `mcclGpuGdrSupport`：驱动 >=11030 时查 `cudaDevAttrGPUDirectRDMSupported`；否则做注册/连接试验；MXCC 分支在 `ptrSupport & NCCL_PTR_CUDA` 时直接判定 GDR 支持（`src/net.cc:525-554`）。
- 拓扑侧 `mcclTopoCheckGdr`：GPU 与 NIC 双侧 `gdrSupport==0` 直接禁用；read 路径再受 `MCCL_NET_GDR_READ` 限制；距离默认阈值为 `PATH_PXB`，可由 `NCCL_NET_GDR_LEVEL` 覆盖（AMD Rome 特例可能设为 `PATH_PHB`）；若路径是 `PATH_PXN`，用 intermediate GPU 到 NIC 的距离；距离 > 阈值时打印 `GPU Direct RDMA Disabled ... (distance d > level)`（`src/graph/paths.cc:394-470`）。
- 若 GDR 被禁用，拓扑会把流量绕到本地 CPU（`addInterStep(CPU, ...)`），这会显著改变吞吐与延迟特征；日志中的 `NET/IB : GPU Direct RDMA Enabled/Disabled` 与 `[RO]` 是定位吞吐下降的重要信号（`src/graph/paths.cc:719-728`、`src/graph/topo.cc:842-865`）。
- `MCCL_DMABUF_ENABLE` 默认 0（`src/misc/macawrap.cc:30`），是否走 DMA-BUF 由 `mcclIbDmaBufSupport` 的 dummy `reg_dmabuf_mr` 测试与配置共同决定；不要假设启用 GDR 就等于启用 DMA-BUF。

## 拓扑、PXN、CrossNIC 与链路诊断

**1) 拓扑来源与 MetaxLink 表达**

- 拓扑 XML 优先 `NCCL_TOPO_FILE`；否则尝试 `/var/run/nvidia-topologyd/virtualTopology.xml`；文件不存在时自动探测本机 GPU/NIC 并构建 XML（`src/graph/topo.cc:770-866`）。`NCCL_TOPO_DUMP_FILE` + `MCCL_TOPO_DUMP_FILE_RANK=0` 可导出拓扑供核对（`:871-875`）。
- 在 MXCC 编译分支，link/path 字符串表的 index 1 是 `MetaxLink`，不是 `NVL`：`topoLinkTypeStr = {"LOC","MetaxLink","", "PCI", ..., "SYS","NET"}`，`topoPathTypeStr = {"LOC","MetaxLink","NVB","PIX","PXB","PXN","PHB","SYS","DIS"}`（`src/graph/topo.cc:20-30`）；对应 `PATH_NVL=1`、`PATH_NVB=2`、`PATH_PIX=3`、`PATH_PXB=4`、`PATH_PXN=5`、`PATH_PHB=6`、`PATH_SYS=7`（`src/graph/topo.h:58-87`）。
- `mcclTopoConnectGpus` 在 MXCC 下调用 `mcclTopoAddMetaxLink`（不是 `AddNvLinks`）；XML 中 `MetaxLink` 子节点按 GPU busId 建 `LINK_NVL` 边并加 `count * mcclTopoMetaxLinkSpeed(mxArch)` 带宽（`src/graph/topo.cc:580-625`、`:720-725`）。`mcclTopoMetaxLinkSpeed` 当前直接返回 `C500_METAXLINK_WIDTH`（不按 mxArch 区分，`src/graph/topo.h:238-241`），所以 C500/C550/C600-U 若沿用该常量，拓扑建模带宽会相同。
- 全部 GPU 两两直连 MetaxLink 时置 `MCCL_TOPO_METAXLINK_ALL`（bit 32）；`mcclTopoGetNchannels` 对本地 `PATH_NVL` 按 `2 * max(1, path.bw / nvlBw)` 计算 channel 数，非 MetaxLink 本地路径固定 2（`src/graph/paths.cc:790-808`、`:845-862`）。
- `MCCL_TOPO_GDR_ALL` 只在“所有 GPU 到 NIC 的 GDR 都可用且**不是** all-MetaxLink”时置位（`if (gdr && !allMetaxLink)`）；`MCCL_TOPO_4P2H_ROME + MCCL_TOPO_GDR_ALL` 且 `MCCL_P2P_NET_DISABLE=0` 时允许同节点 P2P 走网络（`src/graph/paths.cc:794-819`、`src/init.cc:1644-1651`）。在纯 MetaxLink 拓扑上，不要期待 `MCCL_TOPO_GDR_ALL` 被置位。

**2) P2P level 与 P2P read/write 选择**

- 默认 `p2pLevel = PATH_SYS`；ARM CPU、Intel x86、Zhaoxin x86 默认降到 `PATH_PXB`；用户可用 `NCCL_P2P_DISABLE=1`（等价 level 0）或 `NCCL_P2P_LEVEL` 覆盖（名称或旧数字；旧数字映射 `LOC,PIX,PXB,PHB,SYS,SYS`）（`src/graph/paths.cc:216-249`、`:303-327`）。
- `p2p` 仅在 `path->type <= p2pLevel` 时为 1；在非 MXCC 分支还会查询 NVML P2P 状态；MXCC 编译分支跳过 NVML 检查（`src/graph/paths.cc:329-363`）。`MCCL_IGNORE_DISABLED_P2P=0/1/2` 只影响该非 MXCC 检查段。
- `mcclTopoCheckP2p` 在 `PATH_NVL` 且两端 `cudaCompCap` 相同且等于 80 时把 `*read` 设为 1（`src/graph/paths.cc:365-369`）；默认 MACA `MCCL_FAKE_HCCL_CAP=119` 不等于 80，所以不会自动置 read；`MCCL_P2P_READ_ENABLE` 非 -2 时强制覆盖（`src/transport/p2p.cc:320-327`）。
- 同进程内 P2P 直连要求 `MCCL_P2P_DIRECT_DISABLE=0` 且未启用 `MCCL_P2P_USE_CUDA_MEMCPY`（`src/transport/p2p.cc:408`、`:474`、`:822`）；`MCCL_P2P_LL_THRESHOLD=16384` 决定小消息用 LL 还是 Simple（`src/enqueue.cc:585-586`）。

**3) PXN：默认关闭，启用后改变 GPU→NIC 代理路径**

- `mcclPxnDisable` 默认读 `MCCL_PXN_DISABLE=1`，所以 **PXN 默认关闭**；若 net plugin 版本为 v4，代码还会直接置 1（`src/graph/paths.cc:547-562`）。
- `MCCL_PXN_DISABLE != 1` 时，拓扑路径为 GPU→GPU（≤ `PATH_NVL`/MetaxLink）→NIC（≤ `PATH_PXB`），或能避免走 CPU、提升到 NIC 带宽时加入 PXN 中间步，仅用于 GPU→NIC 方向以保持本地接收/远端发送（`src/graph/paths.cc:695-718`）；初始化时为 PXN ranks 建立额外 proxy 连接（`src/init.cc:1942-1951`）。
- P2P 层的 `MCCL_P2P_PXN_LEVEL` 默认 2：0 不使用，1 当路径 ≤ `PATH_PXN` 时使用，2 尽可能用 PXN 以聚合（`src/graph/search.cc:1198-1262`）。因此要启用 PXN 至少需要 `MCCL_PXN_DISABLE=0`（或非 1 值）；只设 `MCCL_P2P_PXN_LEVEL=2` 不够，因为 `mcclPxnDisable()==1` 会把 pxnLevel 强行设为 0。
- PXN 关闭时若多机拓扑依赖某 GPU 代理另一 GPU 的网卡，会退回本地 NIC；这可能是“拓扑 XML 显示 rail-local 但实际吞吐低”的原因。`NCCL_GRAPH_DUMP_FILE` 可用于核对 graph 的 `PXN` 选择。

**4) CrossNIC：默认值 2 实际关闭**

- `NCCL_PARAM(CrossNic, "CROSS_NIC", 2)` 读 `MCCL_CROSS_NIC`，默认 2；`mcclTopoCompute` 中 `graph->crossNic = crossNic == 1 ? 1 : 0`，且只在 NET 节点 >1 且 pattern 为 RING/BALANCED_TREE/SPLIT_TREE 时考虑（`src/graph/search.cc:16`、`:915-921`）。所以：
  - 默认 `MCCL_CROSS_NIC=2` → `crossNic=0`（不跨 NIC 选路）；
  - 只有 `MCCL_CROSS_NIC=1` → 才允许跨 NIC；
  - `NCCL_CROSS_NIC=1`（标准名字）在此快照中**不会被读取**。
- `mcclTopoGetNetDev`：当 `MCCL_CROSS_NIC==0` 或 `pxnLevel!=0` 时，它会按本地/远端 preferred device 选择；`MCCL_CROSS_NIC==0` 时如果 peer 需要的 NIC 本地不存在则 `WARN("Rank %d requires NIC %d but that NIC is not available for rank %d")` 并返回 `mcclInvalidUsage`（`src/graph/search.cc:1220-1238`）。这常出现在跨节点 NIC 编号不一致的集群。
- 诊断顺序建议：先导出 graph 看 `crossNic`/`pattern`/`nChannels`/`typeInter`（`INFO`/`NCCL_GRAPH_DUMP_FILE`），再决定是否设 `MCCL_CROSS_NIC=1`；不要用标准 `NCCL_CROSS_NIC` 试探。

## 协议/算法、buffer 与 P2P 阈值

**1) 协议与算法的默认启用逻辑**

- `protoEnable = {1, 2, 1}`（对应 LL、LL128、Simple）；`algoEnable = {1,1,1,1,1,1}`（Tree/Ring/CollNetDirect/CollNetChain/NVLS/NVLSTree）。`NCCL_PROTO`/`NCCL_ALGO` 通过 `parseList` 解析；`^` 开头表示“除此以外全开”，否则“仅列出的开”（`src/graph/tuning.cc:34-52`、`:269-283`）。
- 拓扑能力强制：
  - `MCCL_MNNVL`（默认 -2，自动判断 clique；需 cuMem/fabric）或 `nNodes==1` 时禁 `NVLS_TREE`；
  - `collNetSupport==0` 时禁 CollNetDirect/Chain；多节点或 MNNVL 时还禁 NVLS；若把 Ring/Tree/NVLS 全禁则强制恢复 Ring/Tree；
  - `nvsCount==0` 时禁 CollNetDirect（`:285-304`）。
- LL128 自动使能（`pEnable==2`）要求：`graphs[a]->typeInter <= PATH_PXB` 或 (`minCompCap>=90 && typeInter <= PATH_PXN`)；`typeIntra <= PATH_NVB`；`minCompCap == maxCompCap`；`switch(minCompCap)` 只接受 70/80，其它（含默认 `MCCL_FAKE_HCCL_CAP=119`）一律置 0（`:306-322`）。此外 `enqueue.cc:1749-1750` 还有一道硬门：`p == NCCL_PROTO_LL128 && topo->type != MCCL_TOPO_METAXLINK_ALL` 直接跳过。**因此默认 `MCCL_FAKE_HCCL_CAP=119` 下 LL128 不启用；即便改 `MCCL_FAKE_HCCL_CAP=80`，还要求 topo 为 all-MetaxLink 才进 enqueue 候选**。`MCCL_LL128_FORCE_ENABLE` 声明在 `init.cc:548` 但没有读取点，是死参数。
- `MCCL_FAKE_HCCL_CAP` 的实际用法：`fillInfo` 把每个 rank 的 `info->cudaCompCap` 设为该值（`src/init.cc:972-977`），后续 min/maxCompCap 来自 peerInfo（`src/init.cc:1478-1479` 附近），`AllRankMetax` 检查所有 peer 的 `cudaCompCap` 是否等于该值（`src/init.cc:3055-3067`）。它同时会改变 LL128/P2P read 等基于 compCap 的判断，不能把它当成“只影响日志”。
- `mcclTopoGetAlgoTime` 的模型：`time = lat * latCount + nBytes / (1000 * bw)`；Ring Simple 多节点 AllReduce 且单通量 ≥64 时有 plateau latency 修正（`lat *= minCompCap < 80 ? 1.9 : 1.4`）；Tree 对大消息应用 `treeCorrectionFactor`（`src/graph/tuning.cc:420-446`）。这是选路/选协议的启发式，不是实测保证。

**2) 线程、buffer 与 chunk 方程**

- Simple buffer 默认 `DEFAULT_BUFFSIZE = 1 << 22 = 4,194,304 B (4 MiB)`；`MCCL_BUFFSIZE`/`MCCL_LL_BUFFSIZE`/`MCCL_LL128_BUFFSIZE` 仅在值不为 `-2` 时覆盖（`src/init.cc:1037-1057`）。
  - `DEFAULT_LL_BUFFSIZE = NCCL_LL_LINES_PER_THREAD × NCCL_LL_MAX_NTHREADS × NCCL_STEPS × sizeof(union mcclLLFifoLine)`；常量 `8 × 512 × 8 × 16 B = 524,288 B (512 KiB)`（`src/include/device.h:32,48-60,76`；`NCCL_LL_MAX_NTHREADS=512`）。
  - `DEFAULT_LL128_BUFFSIZE = 120 × 640 × 8 × 8 B = 4,915,200 B (4.6875 MiB)`（`src/include/device.h:92-93`；`NCCL_STEPS=8`）。
- `p2pChunkSize` 选择：非 MNNVL 且 nNodes>1 → `MCCL_P2P_NET_CHUNKSIZE`（默认 128 KiB）；MNNVL 或 all-NVLink → `MCCL_P2P_NVL_CHUNKSIZE`（512 KiB）；否则 `MCCL_P2P_PCI_CHUNKSIZE`（128 KiB）。随后夹紧：`if (p2pChunkSize * NCCL_STEPS > buffSizes[SIMPLE]) p2pChunkSize = buffSizes[SIMPLE] / NCCL_STEPS`（`NCCL_STEPS=8`，默认 Simple buffer 下上限 512 KiB）；多 comm 共享资源时取 `min(p2pChunkSize, sharedRes->tpP2pChunkSize)`（`src/init.cc:1059-1074`）。
- 线程数：`MCCL_NTHREADS`（-2 自动）；`getNthreads` 要求正值是 `WARP_SIZE` 倍数，否则告警并取 max；Ring Simple 自动值：`bwIntra * nChannels <= PCI_BW` 时 256，否则 `NCCL_SIMPLE_MAX_NTHREADS`（512）；Tree Simple 默认 512；LL/LL128 默认 512/640（`src/graph/tuning.cc:15-31`、`:120-133`）；`MCCL_LL128_NTHREADS` 有效范围 `NCCL_LL128_MAX_NTHREADS/4=160` 到 640。
- P2P 阈值：`MCCL_P2P_LL_THRESHOLD=16384`（≤16 KiB 且有 LL buffer 时用 LL，否则 Simple，`src/enqueue.cc:585-586`）；`MCCL_P2P_NET_THRESHOLD=131072`（`src/enqueue.cc:927`；用于 `scheduleP2pTasksToPlan` 中 `comm->p2pNet && sendBytes/recvBytes > threshold` 分支）；`MCCL_INTRANET_THRESHOLD=8388608`（8 MiB，`src/enqueue.cc:1913`）。这些阈值的 env 全部是 `MCCL_` 前缀（因为 `NCCL_PARAM`/`MCCL_PARAM` 宏）。
- SHM/P2P 开关：`MCCL_SHM_DISABLE=0`、`MCCL_SHM_USE_CUDA_MEMCPY=0`、`MCCL_SHM_MEMCPY_MODE=1`（send side）、`MCCL_SHM_LOCALITY=2`（recv side）；`MCCL_P2P_USE_CUDA_MEMCPY=0`、`MCCL_P2P_DIRECT_DISABLE=0`、`MCCL_P2P_READ_ENABLE=-2`（`src/transport/shm.cc:40-45`、`src/transport/p2p.cc:314-327`）。

## 多机 hang / 吞吐诊断清单

1. **先验证 env 名**：对照上表确认实际读取的是 `MCCL_*` 还是 `NCCL_*`；用 `NCCL_DEBUG=INFO NCCL_DEBUG_SUBSYS=ENV,INIT,NET,GRAPH` 看 `mcclLoadParam` 的 `... set by environment` 回显（`src/misc/param.cc:62-80`），不要只看启动脚本。
2. **确认网络后端**：日志搜 `Using network`、`NET/Plugin`、`NET/IB : Using`、`NET/Socket : Using`、`Error: network`；若 fallback 到 Socket，检查 `MCCL_IB_DISABLE`、`MCCL_IB_HCA`、OOB 接口（`NCCL_SOCKET_IFNAME` 或自动）、端口 state/link layer。
3. **确认拓扑与 rail**：搜 `NCCL INFO` 的 `=== System`、`Paths from`、`Pattern ... crossNic ... type ...`、`MCCL enabled same node P2P over network`、`GPU Direct RDMA [Enabled|Disabled]`、`[RO]`；必要时 `NCCL_TOPO_DUMP_FILE` + `NCCL_GRAPH_DUMP_FILE` 导出比对。
4. **确认 GDR/PXN/CrossNIC**：核对 `NCCL_NET_GDR_LEVEL`（默认 PXB）、`MCCL_NET_GDR_READ`、`/sys/kernel/mm/memory_peers/mxcd/version`、`MCCL_PXN_DISABLE`（默认 1）、`MCCL_P2P_PXN_LEVEL`、`MCCL_CROSS_NIC`（默认 2 实际关，仅 1 开）。
5. **确认 LL128/协议**：默认 `MCCL_FAKE_HCCL_CAP=119` + enqueue 的 all-MetaxLink 门控使 LL128 关闭；若日志显示大消息仍走 Simple，检查 `NCCL_PROTO`、`NCCL_ALGO` 以及 `MCCL_LL128_FORCE_ENABLE`（死参数，无读取点）。
6. **确认 buffer/chunk**：日志搜 `P2P Chunksize set to`；若期望 512 KiB 但实际更小，检查 `MCCL_BUFFSIZE`/`MCCL_LL_BUFFSIZE` 与 clamp `buffSizes[SIMPLE]/8`；多 comm split 还受 `sharedRes->tpP2pChunkSize` 影响。
7. **确认启动/连接卡点**：启动 hang 看 `NCCL_COMM_ID`（rank0 bootstrap 地址）、`NCCL_SOCKET_IFNAME` 选择、proxy 连接日志、QP 的 `qpn/mtu/LID/GID/ECE/fifoRkey` 是否成对出现；单 rank 卡在 `mcclNetInit` 多为 `NCCL_NET` 名称不匹配或 IB 初始化失败。
8. **确认传输入口**：吞吐异常但拓扑正常时，核对 QP 参数（`MCCL_IB_TC/SL/GID_INDEX/PKEY/TIMEOUT/RETRY_CNT/QPS_PER_CONNECTION/SPLIT_DATA_ON_QPS`）、`MCCL_IB_MERGE_NICS` 是否把多口合成一个 dev（日志设备名含 `+`、speed 相加）、`MCCL_P2P_LL_THRESHOLD`/`MCCL_P2P_NET_THRESHOLD`/`MCCL_INTRANET_THRESHOLD`，并用小/大消息 A/B 判断是协议选择还是链路问题。

## 硬件约束方程与执行流

**诊断/初始化时序（ASCII）**：

```text
[进程启动]
  ├─ initEnv(): 读 ~/.mccl.conf、/etc/mccl.conf -> 环境变量（mcclGetEnv 只 getenv）
  ├─ mcclNetPluginInit(): dlopen(libmccl-net[-<NCCL_NET_PLUGIN>].so)
  │      └─ 失败/无 v5+ 符号 -> 回退内置 IB/Socket
  ├─ mcclIbInit(): MCCL_IB_DISABLE? -> 找 OOB IP 接口(NCCL_SOCKET_IFNAME/自动)
  │      -> MCCL_IB_HCA 过滤 -> 遍历 active IB/RoCE port -> merge NIC/VF
  ├─ mcclNetInit(): 按 plugin -> IB -> Socket 检查 enabled && NCCL_NET name match
  │      └─ 失败: "Error: network <name> not found." (mcclInvalidUsage)
  ├─ mcclTopoGetSystem(): NCCL_TOPO_FILE / 默认 XML -> 自动探测 GPU/NIC
  │      -> MetaxLink 边 -> mcclTopoComputePaths -> GDR/PXN/CPU 绕行修正
  ├─ mcclTopoCompute(): ring/tree/collNet/nvls graph -> crossNic/PXN/channel 搜索
  ├─ mcclTopoTuneModel(): NCCL_PROTO/NCCL_ALGO/LL128 自动 -> 带宽/延迟矩阵
  ├─ computeBuffSizes(): MCCL_BUFFSIZE/LL/LL128 + P2P chunk + clamp
  └─ envConfigOverride(): NCCL_NET/launch mode/CGA/CTAs
        │
        ▼
[运行期慢/挂诊断分支]
  ├─ 找不到 NIC/IB -> 看 NET/IB 日志、MCCL_IB_HCA、NCCL_SOCKET_IFNAME、OOB 接口
  ├─ 多机慢/绕 CPU -> 看 GPU Direct RDMA Enabled/Disabled、NCCL_NET_GDR_LEVEL、MCCL_DMABUF_ENABLE
  ├─ 只有部分 rank 慢/不等 -> 看 graph dump (crossNic/PXN/typeInter)、MCCL_CROSS_NIC、MCCL_PXN_DISABLE
  ├─ 小消息延迟高/大消息低 -> 看 P2P threshold/buffer/LL128 是否被自动关
  └─ 启动即 hang -> 看 NCCL_DEBUG=INFO 的 bootstrap（NCCL_COMM_ID）、代理连接、QP 状态
        │
        ▼
[单轮通信流水（示意）]
 GPU compute  : [reduce/collective chunk k] ──► [wait for slot k] ──► [next chunk]
 GVM/BSM      :   [load/store staged buffer] ──► [GDR or CPU-bounce / PXN relay]
 Net/IB       :      [QP post send/WR] ──► [RDMA/RoCE wire] ──► [CQ completion]
 Proxy/Barrier:         [proxy progress / P2P FIFO] ──► [conn head/tail update]
```

**可核算约束**：

- P2P chunk 上限：`p2pChunkSize <= min(configured, buffSizes[SIMPLE] / NCCL_STEPS)`，默认 `NCCL_STEPS=8`，故默认 Simple buffer 下上限 `4 MiB / 8 = 512 KiB`；设 `MCCL_P2P_NVL_CHUNKSIZE=512 KiB` 恰好达上限（`src/init.cc:1064-1066`；`NCCL_STEPS` 见 `src/include/device.h:32`）。
- LL/LL128 buffer 尺寸：LL `8 lines/thread × 512 threads × 8 steps × 16 B = 512 KiB`；LL128 `120 elems/thread × 640 threads × 8 steps × 8 B = 4.6875 MiB`（`src/init.cc:1037-1038`、`src/include/device.h:48-60,76,92-93`）。
- 线程上限/约束：`MCCL_NTHREADS` 的显式值必须是 `WARP_SIZE` 倍数，否则 `getNthreads` 告警并取 max（Simple max 512、LL max 512、LL128 max 640）；`MCCL_WORK_FIFO_DEPTH` 必须是 2 的幂否则回退 64 KiB（`src/graph/tuning.cc:15-31`、`src/init.cc:742-745`）。
- 选路距离：`p2p` 判据 `path->type <= p2pLevel`；`gdr` 判据 `distance <= netGdrLevel`（默认 `PATH_PXB=4`；`PATH_PXN` 时改用 intermediate GPU 到 NIC 的距离）；all-MetaxLink 时不会置 `MCCL_TOPO_GDR_ALL`（`src/graph/paths.cc:302-327`、`:431-469`、`:809-818`）。

## Trick / 陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| 设 `MCCL_IB_*`（不是 `NCCL_IB_*`） | 正确控制 IB/RoCE 参数（GID/TC/SL/PKEY/timeout/retry/QP） | 只有 `MCCL_` 前缀被宏读取；标准 `NCCL_IB_*` 静默忽略 | 不改变数学语义，只影响路径/重传/队列 | 写错前缀 → 日志“正常”但值未生效；误以为已调 TC/SL | 环境配置 |
| `MCCL_IB_HCA` 列表/`^`/`=` | 选对 HCA/端口，避免跨 rail 绕行 | raw getenv 且日志叫 `NCCL_IB_HCA`；默认所有 active 端口；合并 NIC 后设备名变 `a+b` | 无 | 设为 `^mlx5_0` 会选除 mlx5_0 外所有端口；只写 `=` 精确前缀时设备名不匹配会没设备 | 环境配置 |
| `NCCL_SOCKET_IFNAME` | 固定 OOB/IP 接口，避免自动选到 docker/lo | vLLM 文档写的 `MCCL_SOCKET_IFNAME` 不生效；自动顺序为 ib→COMM_ID 子网→^docker,lo→docker→lo | 无 | 接口名错 → `No IP interface found`/socket 绑定失败；IB OOB 亦依赖此接口发现 | 环境配置 |
| `NCCL_NET=IB/Socket/<plugin>` | 避免自动回落到慢后端 | 明确指定后不回退；失败直接 `Error: network ... not found.`；大小写不敏感 | 无 | 设了 `NCCL_NET=IB` 但 `MCCL_IB_DISABLE=1` 或 HCA 为空 → 初始化失败而非回落 | 网络选择 |
| `MCCL_CROSS_NIC=1` | 多 NIC 节点上跨 NIC 选路（仅 RING/TREE 类 pattern） | 默认 2 实际为关闭（`crossNic=0`）；标准 `NCCL_CROSS_NIC` 不被读；与 PXN 交互 | 无 | 设 `=1` 但 peer 所需 NIC 本地不存在 → `mcclInvalidUsage`；只想用本地 rail 时不应开 | 拓扑/选路 |
| `MCCL_PXN_DISABLE=0` + `MCCL_P2P_PXN_LEVEL` | 允许经同机 GPU 代理远端 NIC，可能提高 rail 聚合/带宽 | 默认 PXN 关闭；插件 v4 强制关闭；PXN 增加代理连接和本地 GPU↔NIC 依赖 | 无 | 只设 P2P_PXN_LEVEL 不关 PXN_DISABLE 无效；缺 rail-local 拓扑时可能增加 hop/延迟 | 拓扑/选路 |
| `NCCL_NET_GDR_LEVEL` + `MCCL_NET_GDR_READ` | 控制 GDR 是否启用；减少 CPU bounce | 需 GPU/NIC 双侧 GDR；默认 level PXB；距离 PXN 时看 intermediate GPU；MXCC `mcclTopoNeedFlush` 分支无赋值 | 无直接精度影响；禁用 GDR 会改变路径与延迟 | 误设 level 太低 → 走 CPU bounce 带宽大降；太高但硬件不支持/驱动未加载 `/sys/.../mxcd/version` 仍失败 | 传输路径 |
| `MCCL_BUFFSIZE` & P2P chunk | 增大/减小 RDMA/P2P ring buffer 与 chunk | chunk 受 `buffSizes[SIMPLE]/NCCL_STEPS`（默认 512 KiB）夹紧；共享 comm 取 min | 无 | 只调 chunk 不调 buffer 会被上限截断；buffer 过大可能挤压显存/初始化内存 | buffer 配置 |
| `MCCL_NTHREADS`/`MCCL_SOCKET_NTHREADS` | 调整传输/kernel 线程与 socket 并发 | `MCCL_NTHREADS` 必须 WARP 倍数，越界钳到 max；socket 线程上限 16、socket 总数上限 64；AWS/GCP 自动 threads/socks | 无 | 非对齐值被静默取 max；socket 线程过多可能争用 CPU/内存带宽 | 线程/性能 |
| `MCCL_FAKE_HCCL_CAP=80` | 可能打开 LL128 自动候选（仍需 all-MetaxLink） | 默认 119；影响 `AllRankMetax`、P2P read（需 80）及 tuning 分支；`MCCL_LL128_FORCE_ENABLE` 无效 | 无直接数值语义；LL128 曾有 silent corruption 注释 | 在非 all-MetaxLink 拓扑或跨很多节点时，强改 compCap 会走非预期模型分支；不建议线上随意改 | 协议选择 |
| `NCCL_DEBUG=INFO` + `NCCL_DEBUG_SUBSYS=INIT,NET,GRAPH,ENV` + `NCCL_DEBUG_FILE=%h-%p.log` | 获取拓扑/网络/QP/环境回显，便于多机对照 | 日志量大；`NCCL_DEBUG_FILE` 用 `"w"` 覆盖写；只有 rank0 读部分配置（如 `NCCL_LAUNCH_MODE`） | 无 | 只开 WARN 看不到选路与 GDR 细节；全开 TRACE 可能改变时序/磁盘 IO | 诊断 |
| `NCCL_TOPO_FILE` / `NCCL_TOPO_DUMP_FILE` | 固定或导出拓扑，复现/核对 rail 与 MetaxLink 连接 | 只有 `MCCL_TOPO_DUMP_FILE_RANK`（默认 0）写 dump；默认路径 `/var/run/nvidia-topologyd/virtualTopology.xml` | 无 | 拓扑 XML 与真实 NIC PCI 路径不匹配 → 误删 NIC/路径；自动探测覆盖 | 拓扑 |

## 源码证据（固定 HEAD）

| 固定 HEAD（40 位） | 仓库/文件:行段 | 说明 |
|---|---|---|
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/include/param.h:20-44`、`mccl-nccl/src/misc/param.cc:62-87` | `NCCL_PARAM`/`MCCL_PARAM` 读取 `MCCL_` 前缀；`mcclGetEnv` 直接 `getenv` |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/init.cc:1037-1075`、`mccl-nccl/src/init.cc:541-553`、`mccl-nccl/src/init.cc:908-909` | buffer chunk 默认/夹紧、P2P 开关、FakeHcclCap 与死参数 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/init.cc:972-977`、`mccl-nccl/src/init.cc:1478-1479`、`mccl-nccl/src/init.cc:3055-3067` | `cudaCompCap` 覆盖、min/max、`AllRankMetax` |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/init.cc:1953-1967`、`mccl-nccl/src/init.cc:2180-2232`、`mccl-nccl/src/init.cc:2344-2352` | launch mode、`NCCL_NET`/config override、`NCCL_COMM_ID` |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/net.cc:333-402`、`mccl-nccl/src/net.cc:463-523` | plugin 加载与 `mcclNetInit` 顺序/失败路径 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/transport/net_ib.cc:83-111`、`mccl-nccl/src/transport/net_ib.cc:187-300`、`mccl-nccl/src/transport/net_ib.cc:349-420` | IB 参数默认、HCA 过滤/合并、GDR/DMA-BUF 探测 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/transport/net_ib.cc:693-755`、`mccl-nccl/src/transport/net_ib.cc:800-875` | QP INIT/RTR/RTS 字段、RoCE/IB 差异、merged dev 循环 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/graph/paths.cc:216-249`、`mccl-nccl/src/graph/paths.cc:277-369` | level 解析、P2P level、compCap read 逻辑 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/graph/paths.cc:391-470`、`mccl-nccl/src/graph/paths.cc:547-589`、`mccl-nccl/src/graph/paths.cc:695-730`、`mccl-nccl/src/graph/paths.cc:790-825` | GDR/ENV、PXN、路径修正、all-MetaxLink 与 GDR_ALL |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/graph/search.cc:16-16`、`mccl-nccl/src/graph/search.cc:915-925`、`mccl-nccl/src/graph/search.cc:1198-1265` | CrossNIC 默认 2/仅 1 启用、PXN level 与 netdev 选择 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/graph/tuning.cc:12-31`、`mccl-nccl/src/graph/tuning.cc:269-322`、`mccl-nccl/src/graph/tuning.cc:420-446` | 线程范围、PROTO/ALGO/LL128 自动关、时间模型 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/enqueue.cc:562-610`、`mccl-nccl/src/enqueue.cc:927-927`、`mccl-nccl/src/enqueue.cc:1749-1752`、`mccl-nccl/src/enqueue.cc:1913-1913` | P2P LL/net/intranet 阈值、LL128 all-MetaxLink 门槛 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/graph/topo.cc:20-30`、`mccl-nccl/src/graph/topo.cc:770-875`、`mccl-nccl/src/graph/topo.h:58-119` | MetaxLink 字符串、拓扑 XML 读取/dump、PATH 常量与拓扑位 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/misc/socket.cc:325-358`、`mccl-nccl/src/transport/net_socket.cc:237-284` | socket 接口选择顺序、NSOCKS/NTHREADS 自动检测与上限 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/debug.cc:26-112`、`mccl-nccl/src/debug.cc:142-142` | debug level/subsys/file、WARN_ENABLE_DEBUG_INFO 默认 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/transport/shm.cc:38-46`、`mccl-nccl/src/transport/p2p.cc:314-327`、`mccl-nccl/src/transport/p2p.cc:822-822` | SHM/P2P 参数默认 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/transport/net.cc:169-174`、`mccl-nccl/src/transport/net.cc:238-241` | NetShared / GDRCOPY 参数 |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/src/misc/macawrap.cc:30-48`、`mccl-nccl/src/misc/cudawrap.cc:170-183` | DMABUF/LAUNCH_BLOCKING/CUDA_PATH 环境 |
| `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `vLLM-metax/docs/getting_started/deployment/en.md:96-117` | 消费文档：`MCCL_SOCKET_IFNAME`/`MCCL_IB_HCA`（前者与源码不符） |
| `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `mccl-nccl/ext-net/README.md:1-35` | 插件库名/符号约定文档 |

## 未决问题与验证边界

- **未在物理多机集群执行任何命令**：本卡所有默认值、分支与日志均来自 `mccl-nccl@157bc6bb` 源码；没有验证 C500/C550/C600-U 实际 NIC、IB/RoCE 固件、GID 索引或内核模块（`/sys/kernel/mm/memory_peers/mxcd/version`）行为。
- **环境变量前缀陷阱基于当前快照**：`NCCL_PARAM`/`MCCL_PARAM` 都加 `MCCL_` 是此版本 `param.h` 的实现；未来版本可能改回 `NCCL_` 或引入别名。升级 MCCL 后必须重新确认 `param.h`/`mcclGetEnv` 与日志名，不能直接沿用配置文件。
- **文档与源码不一致范围可能更大**：已确认 `MCCL_SOCKET_IFNAME`（文档）vs `NCCL_SOCKET_IFNAME`（源码）、`NCCL_IB_HCA`（日志）vs `MCCL_IB_HCA`（实际）两处；其它文档中的 `NCCL_CROSS_NIC`、`NCCL_IB_TC` 等标准名在当前源码中也可能被忽略，需按表核对。
- **`NCCL_DEBUG_FILE` 覆盖写**：源码以 `"w"` 打开并禁用缓冲，多进程共享同一路径会互相覆盖；`%h`/`%p` 必须填在路径中。未验证高并发 TRACE 下的性能影响。
- **MXCC 分支的空/特殊实现**：`mcclTopoNeedFlush` 的 MXCC 分支没有给 `*flush` 赋值（依赖调用方初始化）；`canConnect` 在 MXCC 下不检查同 host 的 net；`mcclGpuGdrSupport` 也在 `NCCL_PTR_CUDA` 时直接判定 GDR。这些源内实现差异说明某些标准 NCCL 行为（如 intra-node net 禁用、flush）在 MACA 上可能与直觉不同，需以实际拓扑日志为准。
- **GDR/PXN/CrossNIC 相互作用**：PXN 距离改用 intermediate GPU 距离，且 all-MetaxLink 不置 GDR_ALL，可能与 `MCCL_CROSS_NIC`、`MCCL_P2P_PXN_LEVEL` 组合出非预期 graph；本卡给出源码判据，但没有在真实多 rail 集群上验证吞吐/正确性。
- **LL128 默认关闭结论**：来自 `MCCL_FAKE_HCCL_CAP=119` 的 tuning switch 与 enqueue 的 all-MetaxLink 硬门；若部署修改了 `MCCL_FAKE_HCCL_CAP=80` 或拓扑全部 MetaxLink，行为会变化；未上机验证 LL128 在该版本 MACA 上的正确性。

## 相关卡

- [mccl-nccl 协议、拓扑与 MACA 集合通信](mccl-nccl-protocols-topologies-and-maca-collectives.md)
- [mccl-nccl 图搜索、拓扑路径与 MSCCL](mccl-nccl-graph-topology-path-search-and-msccl.md)
- [Host NIC / RDMA 观测检查](../../hardware/guides/network-rdma-observation-checks.md)
- [C500 硬件卡](../../hardware/guides/c500.md)
- [跨芯片架构约束与宏分派](../../hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)
