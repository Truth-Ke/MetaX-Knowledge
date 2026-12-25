---
type: Guide
title: 'mccl-nccl 协议、拓扑与 MACA 集合通信：LL/LL128/Simple、Ring/Tree/MN_MIXED 与 P2P AllReduce'
description: '固定源码 mccl-nccl@157bc6bb 的协议线格式（LL/LL128/Simple 常量与 shmem 方程）、MACA 平台适配（MN_MIXED→WARP_SIZE=64、barrier_by_group+__builtin_mxc_sleep、空 __syncwarp__/__synclds__、nontemporal 访存）、tuning 模型与 FakeHcclCap=119 导致 LL128 默认关闭、Ring/Tree/alltoall_pivot 拓扑，以及 vLLM-metax custom_all_reduce.cu 宿主机 P2P 契约；status draft，源码核验、未上机实测。'
tags:
- task.lookup
- task.validation
- topic.architecture
- topic.parallelism
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mccl-device-header
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/include/device.h#L48-L96
  locator: src/include/device.h
  role: header
- key: mccl-device-work
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/include/device.h#L241-L419
  locator: src/include/device.h
  role: header
- key: mccl-device-shmem
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/include/device.h#L548-L607
  locator: src/include/device.h
  role: header
- key: mccl-device-funcid
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/include/device.h#L636-L692
  locator: src/include/device.h
  role: header
- key: mccl-common
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/common.h#L18-L42
  locator: src/device/common.h
  role: header
- key: mccl-common-kernel
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/common_kernel.h#L17-L54
  locator: src/device/common_kernel.h
  role: header
- key: mccl-primitives
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/primitives.h#L18-L124
  locator: src/device/primitives.h
  role: header
- key: mccl-prims-ll
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/prims_ll.h#L210-L330
  locator: src/device/prims_ll.h
  role: implementation
- key: mccl-prims-ll-ctor
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/prims_ll.h#L617-L659
  locator: src/device/prims_ll.h
  role: implementation
- key: mccl-prims-ll128
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/prims_ll128.h#L13-L130
  locator: src/device/prims_ll128.h
  role: implementation
- key: mccl-prims-ll128-core
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/prims_ll128.h#L230-L253
  locator: src/device/prims_ll128.h
  role: implementation
- key: mccl-prims-ll128-ctor
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/prims_ll128.h#L504-L541
  locator: src/device/prims_ll128.h
  role: implementation
- key: mccl-prims-simple
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/prims_simple.h#L62-L120
  locator: src/device/prims_simple.h
  role: implementation
- key: mccl-op128
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/op128.h#L11-L86
  locator: src/device/op128.h
  role: header
- key: mccl-op128-ldst
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/op128.h#L181-L324
  locator: src/device/op128.h
  role: header
- key: mccl-a2a-pivot
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/alltoall_pivot.h#L11-L82
  locator: src/device/alltoall_pivot.h
  role: implementation
- key: mccl-collectives
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/include/collectives.h#L14-L27
  locator: src/include/collectives.h
  role: header
- key: mccl-topo-paths
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/topo.h#L59-L86
  locator: src/graph/topo.h
  role: header
- key: mccl-tuning
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/tuning.cc#L54-L149
  locator: src/graph/tuning.cc
  role: implementation
- key: mccl-tuning-enable
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/tuning.cc#L269-L322
  locator: src/graph/tuning.cc
  role: implementation
- key: mccl-tuning-time
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/tuning.cc#L414-L447
  locator: src/graph/tuning.cc
  role: implementation
- key: mccl-init
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/init.cc#L541-L549
  locator: src/init.cc
  role: implementation
- key: mccl-fakecap
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/init.cc#L908-L977
  locator: src/init.cc
  role: implementation
- key: mccl-cmake
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/CMakeLists.txt#L459-L461
  locator: CMakeLists.txt
  role: constraint
- key: vllm-car-host
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/custom_all_reduce.cu#L17-L116
  locator: csrc/libtorch_stable/custom_all_reduce.cu
  role: implementation
- key: vllm-car-ipc
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/custom_all_reduce.cu#L157-L202
  locator: csrc/libtorch_stable/custom_all_reduce.cu
  role: implementation
aliases:
- mccl-nccl
- MCCL LL128 默认关闭
- MN_MIXED WARP_SIZE 64
- mccl barrier_by_group
- alltoall_pivot
- FakeHcclCap 119
- vLLM custom_all_reduce P2P
- MCCL Ring Tree Simple 协议
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: protocol-classes-and-wire-format
  kind: code
  section: 协议层：LL / LL128 / Simple 的线格式与步长
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mccl-device-header
  - mccl-primitives
  - mccl-prims-ll
  - mccl-prims-ll128
  - mccl-prims-ll128-core
  - mccl-prims-simple
  - mccl-op128-ldst
  locator: mccl-nccl/src/include/device.h
  note: LL 每 16B mcclLLFifoLine 含 8B data+4B flag 交替（数据率 50%），双 flag 自旋轮询；LL128 每 128B line 为 16×u64，flagThread=tid%4==3 占 1 槽（15/16 数据），ELEMS_PER_THREAD=120、SHMEM_ELEMS_PER_THREAD=8；Simple 直接 reduceCopy 无 flag，数据由 buffSizes[SIMPLE]/NCCL_STEPS 分步，Unroll 在 MXCC 下强制 COLL_UNROLL=2。三者都以 NCCL_STEPS=8 环形步进。
- id: maca-platform-adaptations
  kind: code
  section: MACA 平台适配：WARP_SIZE=64、barrier_by_group 与 nontemporal 访存
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mccl-cmake
  - mccl-device-header
  - mccl-common
  - mccl-primitives
  - mccl-common-kernel
  - mccl-op128
  - mccl-op128-ldst
  - mccl-device-shmem
  locator: mccl-nccl/src/include/device.h
  note: CMake 定义 MN_MIXED 与 __MC_PLATFORM_MXCC__=1；device.h 在 MXCC&&MN_MIXED 下 WARP_SIZE=64、NCCL_MAX_NTHREADS=512；common.h/common_kernel.h 将 __syncwarp() 定义为空、__synclds() 为 arrive 0x3000+barrier；primitives.h 的 barrier_by_group 用 __threadfence+atomicAdd+__builtin_mxc_sleep(1) 自旋；op128/prims_ll/prims_ll128 用 __builtin_nontemporal_load/store 代替 PTX volatile，fence_acq_rel_sys/gpu 为空实现。
- id: tuning-protocol-selection
  kind: code
  section: 调优模型与协议选择：FakeHcclCap=119 与 LL128 开关
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mccl-tuning
  - mccl-tuning-enable
  - mccl-tuning-time
  - mccl-init
  - mccl-fakecap
  locator: mccl-nccl/src/graph/tuning.cc
  note: init.cc 在 MXCC 下把 peerInfo.cudaCompCap 设为 FakeHcclCap=119（min/maxCompCap 取 119），tuning 的 compCapIndex 走 Hopper 表但 LL128 默认开关 switch(minCompCap) 只保留 70/80、default 清零，故 LL128 默认关闭；protoEnable 初值 {1,2,1}，NCCL_PROTO 可覆盖为 1 绕过拓扑/算力检查；LL128ForceEnable 只在 mccl-nccl/src/init.cc:548 定义、无调用点。baseLat/hwLat/llMaxBws/perChMax*、treeCorrectionFactor 与 time=lat*latCount+nBytes/(1000*bw) 构成选路模型。
- id: topology-ring-tree-pivot
  kind: code
  section: 拓扑与算法：Ring / Tree / MN_MIXED / alltoall_pivot
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mccl-topo-paths
  - mccl-collectives
  - mccl-a2a-pivot
  - mccl-device-work
  - mccl-tuning
  - mccl-cmake
  locator: mccl-nccl/src/device/alltoall_pivot.h
  note: topo.h 定义 PATH_LOC..PATH_DIS(9级)；tuning 仅对 ReduceScatter/AllGather 开放 NVLS/CollNetDirect、Broadcast/Reduce 仅 Ring；alltoall_pivot 用双向环 num_bi_rings/num_uni_rings、按 count 的最低 set bit（≤256）切块、num_hops≤nranks/2 做 send→recvSend→directRecv，仅注册 RING+SIMPLE 与 ProtoSimple<2,2>；MN_MIXED 下 CMake 同时编译 Clique 相关 !MN_MIXED 分支被排除，P2pNetDisable 默认 1。
- id: vllm-p2p-custom-allreduce
  kind: code
  section: vLLM-metax P2P 快速路径：custom_all_reduce.cu 宿主机契约
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-car-host
  - vllm-car-ipc
  locator: vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu
  note: init_custom_ar 限制 world_size≤16 且必须偶数，用 IPC 指针数组构造 CustomAllreduce；all_reduce 要求 inp/out 同 dtype/numel 且 weakly-contiguous（存储尾字节等于 numel*element_size），支持 float/half，bf16 受 __CUDA_ARCH__>=800 或非 device 编译保护，否则抛错；allocate_shared_buffer_and_handle 临时切 cudaStreamCaptureModeRelaxed、cudaMalloc+cudaMemsetAsync 后 cudaIpcGetMemHandle；open_mem_handle 用 cudaIpcMemLazyEnablePeerAccess。固定树缺 custom_all_reduce.cuh 且 CMake 源列表未列这两个 .cu。
- id: pitfalls-and-trick-five-questions
  kind: code
  section: 陷阱与 Trick 五问
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mccl-prims-ll128
  - mccl-prims-ll128-core
  - mccl-prims-ll
  - mccl-device-header
  - mccl-common
  - mccl-tuning-enable
  - vllm-car-host
  locator: mccl-nccl/src/device/prims_ll128.h
  note: LL128 默认关闭源于 FakeHcclCap=119+switch default；NCCL_PROTO 强制开启会绕过 typeInter/typeIntra/minCompCap==maxCompCap 安全检查；LL128 每线程 120×u64（240 个 32-bit 寄存器）+ 32 KiB/block shmem，且 WARP_MASK 仍为 0xffffffff（32-lane 口径）与 WARP_SIZE=64 不一致；单 warp(nthreads==64) 时 prims_ll 的 barrier 为空操作、prims_simple 调空 __syncwarp()；custom_all_reduce.cuh 缺失且未入 CMake 源表。
---

# mccl-nccl 协议、拓扑与 MACA 集合通信：LL/LL128/Simple、Ring/Tree/MN_MIXED 与 P2P AllReduce

## 适用边界与关键结论

本卡基于 `mccl-nccl@157bc6bb8bc7dd74fb560cd66932356e927e2834`（分支 `2.20.5`）与 `vLLM-metax@2b99eff74caa80616ad5b9afd20502b34b194ed1`（`master`）的固定源码；所有行号均为本仓行号。C500 的 104 AP、wave=64、64 KiB SMEM、131072×32-bit 寄存器等基础事实沿用 [c500](../../hardware/guides/c500.md) 与 [cross-chip-arch-constraints-and-macro-dispatch](../../hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)，本卡只给集合通信协议、调优、拓扑与 MACA 适配增量。

- **三种协议的共同骨架**：都以 `NCCL_STEPS=8` 环形缓冲步进，buffer 按 `buffSizes[proto]/NCCL_STEPS` 切片；协议类 `ProtoSimple<SlicePerChunk, StepPerSlice, Unroll>`、`ProtoLL`、`ProtoLL128` 把 bytePerStep / bytePerGrain / group 宽度做成编译期/半编译期常量（`mccl-nccl/src/device/primitives.h:75-124`）。
- **MACA 构建是 `MN_MIXED`**：`CMakeLists.txt` 同时定义 `MN_MIXED` 与 `__MC_PLATFORM_MXCC__=1`（`mccl-nccl/CMakeLists.txt:459-461`），由此 `WARP_SIZE=64`、`NCCL_MAX_NTHREADS=512`（`mccl-nccl/src/include/device.h:63-70`）；不使用该宏时退回 `WARP_SIZE=32`、最大 640 线程。
- **LL128 在默认配置下被关闭**：`FakeHcclCap=119` 让 `minCompCap=119`，tuning 的 `switch (minCompCap)` 只对 70/80 打开 LL128，`default` 清零（`mccl-nccl/src/graph/tuning.cc:306-322`）；`LL128ForceEnable` 宏定义后无调用点（`mccl-nccl/src/init.cc:548`）。
- **vLLM `custom_all_reduce.cu` 在本快照只有宿主机 ABI 可核验**：它 `#include "custom_all_reduce.cuh"`，但固定树中没有该头文件，且 `CMakeLists.txt` 的 `VLLM_STABLE_EXT_SRC` 未列该 `.cu`（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:10`）。

## 协议层：LL / LL128 / Simple 的线格式与步长

### 常量与线格式对照

| 维度 | LL | LL128 | Simple |
|---|---|---|---|
| 协议类 | `ProtoLL`（`Id=NCCL_PROTO_LL`） | `ProtoLL128`（`Id=NCCL_PROTO_LL128`） | `ProtoSimple<SlicePerChunk, StepPerSlice, Unroll, ...>` |
| 行/槽单位 | `union mcclLLFifoLine` = 16 B：`{data1, flag1, data2, flag2}` / `uint64_t v[2]` / `int4 i4` | 128 B line = `NCCL_LL128_LINEELEMS=16` 个 u64，其中 1 个 flag → `DATAELEMS=15` | FIFO 由 `mcclConnFifo`/`connStepPtr` 驱动，数据本身无 per-line flag |
| 有效数据比 | 8 B data / 16 B line = **50%** | 15/16 = **93.75%** | 100%（head/tail 用独立计数器/FIFO） |
| 每线程粒度 | `NCCL_LL_LINES_PER_THREAD=8`；`calcBytePerGrain()=sizeof(uint64_t)` | `NCCL_LL128_ELEMS_PER_THREAD=120`；`calcBytePerGrain()=8*15*8/16=60 B` | `calcBytePerGrain()=8`（占位值，注释 “Bogus value? Nobody queries this metric for simple”） |
| `calcBytePerStep()` | `buffSizes[LL]/NCCL_STEPS/2`（一半是数据） | `buffSizes[LL128]/NCCL_STEPS * 15/16` | `buffSizes[SIMPLE]/NCCL_STEPS` |
| 每 warp 动态 shmem | 0 | `NCCL_LL128_SHMEM_ELEMS_PER_THREAD(8) * WARP_SIZE * 8 B` | `(mcclCollUnroll(arch)*WARP_SIZE + 1)*16 B` |
| 线程上限 | `NCCL_LL_MAX_NTHREADS=512` | `NCCL_LL128_MAX_NTHREADS=640` | `NCCL_SIMPLE_MAX_NTHREADS=512` |
| 组宽度 | `MaxGroupWidth=1` | `MaxGroupWidth=1` | `MaxGroupWidth=1` |

证据：`mccl-nccl/src/include/device.h:48-96`；`mccl-nccl/src/device/primitives.h:75-124`。

### 关键实现细节

- **LL 双 flag 自旋**：`readLLFinish` 在两个 `uint32_t` flag 都等于 `recvFlag(i)` 前循环读；MACA 分支用两次 `__builtin_nontemporal_load(src->v)` / `__builtin_nontemporal_load(src->v+1)` 读取两个 u64（`mccl-nccl/src/device/prims_ll.h:226-231`），NVIDIA 分支才是 `ld.volatile.global.v4.u32`。`storeLL` 把 `val` 拆成低/高 32 位并复制同一 flag，再两次 `__builtin_nontemporal_store`（`mccl-nccl/src/device/prims_ll.h:249-258`）。
- **LL 的元素级访存**：`Primitives<..., ProtoLL>::load/store` 按 `sizeof(U)` 选择 1/2/4/8 B 的 `__builtin_nontemporal_load/store`（`mccl-nccl/src/device/prims_ll.h:276-330`）；`DataLoader::loadBegin` 对 ≤2 B 类型先按 4 B 对齐地址读 u32[] 并处理 `misalign`，避免非对齐元素访问（`mccl-nccl/src/device/prims_ll.h:340-358`）。
- **LL128 flag thread 与寄存器分相**：`flagThread((tid % 4) == 3)`（`mccl-nccl/src/device/prims_ll128.h:513`）；`loadRegsBegin` 让 flag thread 只载一半数据，随后 `loadRegsFinish` 把 flag 寄存器挪到空位（`mccl-nccl/src/device/prims_ll128.h:124-181`）。`recvReduceSendCopy` 在 `__syncwarp()` 后以 2 个 u64 为一组非临时加载 `ptr + u*WARP_SIZE (+1)`，通过 `__any(needReload)` 判定是否重载（`mccl-nccl/src/device/prims_ll128.h:230-253`）。`MCCL_USE_WBINVL1_VOL` 在 MXCC 下默认 1（`mccl-nccl/src/device/prims_ll128.h:15-21`）。
- **Simple 的 reduceCopy**：`Primitives<..., ProtoSimple<...>>` 通过 `reduceCopy<Unroll, RedOp, T, ...>` 与 `mcclShmem.groups[group].srcs/dsts` 描述符数组做多源多目的聚合（`mccl-nccl/src/device/prims_simple.h:133-430` 多处调用；入口签名见 `mccl-nccl/src/device/prims_simple.h:621-631`）。`Unroll` 在 MXCC 分支固定为 `COLL_UNROLL=2`（`mccl-nccl/src/device/common.h:18-22`），否则为 `mcclCollUnroll()`（arch≥800 为 8）。

### 协议步进与构造/析构约定

- `Primitives` 构造函数按 `peers` 数组载入 recv/send buffer 与 `step`，并保存 `barriers`/`barrier_next`；析构把更新后的 `step` 写回 `recvConn->step`/`sendConn->step` 并做一次 `barrier()`（`mccl-nccl/src/device/prims_ll.h:617-659`、`mccl-nccl/src/device/prims_ll128.h:505-541`）。
- `mcclWorkElem` 在 MACA 下用位域 `nWarps:7` + `useRwkSimpleBuffer:1` 复用原 8-bit 字段（`mccl-nccl/src/include/device.h:322-327`）；`mcclWorkElemP2p` 在 MACA 下重排为 `useRwkSimpleBuffer/peer:27/connIndex:2/proto:2` + flag 位域 + `opCount:12`，并保持 28 B 大小（`mccl-nccl/src/include/device.h:355-391`）。`mcclWork` 固定 512 B，最多 9 个 coll elem / 8 个 p2p elem / 2 个 reg elem（`mccl-nccl/src/include/device.h:409-419`）。

## MACA 平台适配：WARP_SIZE=64、barrier_by_group 与 nontemporal 访存

### 构建宏与线程/访存口径

| 适配点 | 固定源码事实 | 证据 |
|---|---|---|
| 构建定义 | `target_compile_definitions(mccl PRIVATE MN_MIXED)` 与 `__MC_PLATFORM_MXCC__=1` | `mccl-nccl/CMakeLists.txt:459-461` |
| WARP / 线程上限 | `(MXCC || MCC || MXCC) && MN_MIXED` → `WARP_SIZE 64`、`NCCL_MAX_NTHREADS 512`；否则 32 / 640 | `mccl-nccl/src/include/device.h:63-70` |
| `COLL_UNROLL` | MACA 宏分支固定 `2`；否则 `mcclCollUnroll()`（arch≥800 为 8，arch 默认值来自 `NCCL_CUDA_ARCH`） | `mccl-nccl/src/device/common.h:18-22`；`mccl-nccl/src/include/device.h:581-584` |
| 空 `__syncwarp` | `common.h` 与 `common_kernel.h` 都把 `__syncwarp()` 定义为空 | `mccl-nccl/src/device/common.h:26`；`mccl-nccl/src/device/common_kernel.h:24` |
| `__synclds()` | MACA：`asm volatile("arrive 0x3000 \n barrier");` | `mccl-nccl/src/device/common.h:28-34` |
| 原子读写 | 非 `__GFX9__` 下 `STORE(DST,SRC)` 用 `__atomic_store_n(..., __ATOMIC_SEQ_CST)` | `mccl-nccl/src/device/common.h:36-42` |
| `loadInt` | MACA：`atomicAdd((unsigned long long*)ptr, 0)` | `mccl-nccl/src/device/common_kernel.h:29-38` |
| `fence_acq_rel_*` | `fence_acq_rel_sys/gpu` 函数体为空（原 asm 被注释） | `mccl-nccl/src/device/op128.h:319-324` |

### `barrier_by_group()` 的软件组屏障

MACA 没有直接使用命名 `bar.sync`（NVIDIA 分支在 `mccl-nccl/src/device/prims_ll.h:76`），而是（`mccl-nccl/src/device/primitives.h:18-32`）：

```text
w   = threadIdx.x / WARP_SIZE
wid = threadIdx.x % WARP_SIZE
__threadfence();
if (nthreads == NCCL_MAX_NTHREADS) {
    __syncthreads();                       // 满 512 线程走硬件 CTA 同步
} else {
    if (wid == 0) {                        // 每个 warp 的 lane0 代表本 warp
        barrier_next[w] += nthreads / WARP_SIZE;
        atomicAdd(barriers, 1);
        while (atomicAdd(barriers, 0) < barrier_next[w])
            __builtin_mxc_sleep(1);        // 自旋 + sleep 让出调度
    }
}
```

- **单 warp 组边界**：`mccl-nccl/src/device/prims_ll.h:71-78` 的 `barrier()` 在 MACA 下是 `if (nthreads != WARP_SIZE) barrier_by_group();`——当 `nthreads == 64`（1 个物理 wave）时**什么都不做**；`mccl-nccl/src/device/prims_simple.h:77-83` 则调用空 `__syncwarp()`。因此不要把单 warp 原语组当作已同步；需要跨 lane 同步时应显式使用 `__synclds()`/barrier 或保证所有消费者在同一 wave 且只依赖 lane 内数据。
- **nthreads 必须是 WARP_SIZE 的整数倍**：`warp = threadIdx.x / WARP_SIZE` 与 `barrier_next[w] += nthreads/WARP_SIZE` 假设每 warp 满 64 线程且线程数整除；`mccl-nccl/src/device/prims_simple.h:79` 还单独判断 `nthreads == WARP_SIZE`。非 64 倍数线程会漏计数或死等。
- **group 语义**：`barriers`/`barrier_next` 来自 `mcclShmem.groups[group]`（`mccl-nccl/src/device/prims_ll.h:629-630`、`mccl-nccl/src/device/prims_simple.h:628-629`），`NCCL_MAX_GROUPS=16`（`mccl-nccl/src/include/device.h:406-407`）；`prims_simple.h` 注释 “Don't use barrier 0 as it's used by the final sync”。

### 动态共享内存方程（含 C500 64 KiB 约束）

`mcclShmemScratchWarpSize` 取 LL/LL128/SIMPLE/NVLS 四种 scratch 的最大值并 16 B 对齐（`mccl-nccl/src/include/device.h:593-602`）；`mcclShmemDynamicSize = mcclShmemScratchWarpSize * (NCCL_MAX_NTHREADS / WARP_SIZE)`（`mccl-nccl/src/include/device.h:604-607`）。在 MACA 默认（WARP_SIZE=64、NCCL_MAX_NTHREADS=512、COLL_UNROLL=2）下：

| 项 | 计算 | 每 warp | 每 block（8 warps） |
|---|---|---:|---:|
| LL | 0 | 0 B | 0 B |
| LL128 | `8 * WARP_SIZE * 8` | 4096 B | **32 KiB** |
| Simple | `(COLL_UNROLL*WARP_SIZE + 1) * 16 = (2*64+1)*16` | 2064 B | **16,512 B ≈ 16.1 KiB** |
| 若 Simple 用 arch≥800 的 unroll=8 | `(8*64+1)*16` | 8208 B | **65,664 B = 64.125 KiB** |

> **这解释了 `COLL_UNROLL 2` 的必要性**：C500 每 AP/block 上限 64 KiB（见 [c500](../../hardware/guides/c500.md)），若沿用 NVIDIA arch≥800 的 unroll=8，仅 Simple 的动态 shmem 就达到 65,664 B，超过 64 KiB 会直接 launch 失败。MACA 分支强制 `COLL_UNROLL=2` 后 Simple 降到 16.1 KiB；LL128 的 32 KiB 也占一半 SMEM，加上每线程 120×u64 寄存器，occupancy 会显著下降。

### 非临时访存与 128-bit 操作

- `op128.h` 在文件首 `#include "common/__clang_macac_math.h"`（`mccl-nccl/src/device/op128.h:11`）；`load128/store128` 拆成两次 `__builtin_nontemporal_load/store`（`:13-21`）；`loadShmem128/storeShmem128` 为普通指针读写（`:27-35`）；`cvta_to_shared/cvta_to_global` 是恒等类型转换（`:70-86`）。
- 通用 1/2/4/8 B 与 16 B 的 `ld_*`/`ld_volatile_*`/`st_*` 宏在 MACA 编译器下统一落到 `__builtin_nontemporal_load` / `__builtin_nontemporal_store` / 普通赋值（`mccl-nccl/src/device/op128.h:182-263`）；`ld_volatile_global`/`st_volatile_global` 也映射到 nontemporal 内建（`:282-314`）；`ld_acquire_sys_global`/`st_release_sys_global` 用 `__atomic_*` SEQ_CST（`:303-317`）。
- `common_kernel.h` 的 `reduceCopyPacks` 在 MACA 下跳过 `BytePerPack==0` 的 `__trap()`（`mccl-nccl/src/device/common_kernel.h:51-54`），并把 `#pragma unroll (MinSrcs-1+...)` 换成 `#pragma unroll Unroll`（`:109-113`、`:158-162`），以规避编译器对复杂 unroll 表达式或 `__trap()` 的差异。

## 调优模型与协议选择：FakeHcclCap=119 与 LL128 开关

### 代价模型（`src/graph/tuning.cc`）

| 表/参数 | 内容 | 证据 |
|---|---|---|
| `baseLat[algo][proto]` | Tree: LL 6.8 / LL128 14.0 / Simple 0 µs；Ring: LL 6.6 / LL128 14.0 / Simple 8.4 µs | `mccl-nccl/src/graph/tuning.cc:54-59` |
| `hwLat[3][algo][proto]` | NVLINK/PCI/NET × Tree/Ring/CollNet/NVLS；如 NVLINK Ring Simple 3.4、Tree Simple 28（µs） | `mccl-nccl/src/graph/tuning.cc:65-78` |
| `llMaxBws` / `perChMax*LL128Bws` / `perChMaxTreeBws` | LL 带宽上限与 LL128 每通道上限（按 Volta/Ampere/Hopper × N1/N2/N4） | `mccl-nccl/src/graph/tuning.cc:85-106` |
| `NCCL_PARAM(Nthreads)` / `Ll128Nthreads` | 默认 -2（未设）；`getNthreads` 校验是 `WARP_SIZE` 倍数、落在 [min,max]，否则 WARN 并回落默认 | `mccl-nccl/src/graph/tuning.cc:12-32` |
| `maxThreads` | Ring/Tree Simple 默认 `bwIntra*nChannels <= PCI_BW ? 256 : 512`；Tree Simple 512；LL 512；LL128 640 | `mccl-nccl/src/graph/tuning.cc:120-133` |
| `bandwidths` 细化 | Ring LL `min(llMaxBw, busBw*1/4 或 1/3)`；Ring LL128 `min(busBw*0.92, nCh*perChMaxRingLL128)`；Tree LL `busBw/3.8`；Tree LL128 `min(busBw*7/9 或 120/128, nCh*perChMaxTreeLL128)`；tree pattern 再 ×0.85 | `mccl-nccl/src/graph/tuning.cc:180-186` |
| `treeCorrectionFactor` | 3×23（64 B..256 MB）静态修正 | `mccl-nccl/src/graph/tuning.cc:414-418` |
| `mcclTopoGetAlgoTime` | `logSize = log2i(nBytes>>6)`；`time = lat*latCount + nBytes/(1000*bw)`；`latCount = Ring ? numPipeOps : DIVUP(numPipeOps, NCCL_MAX_WORK_ELEMENTS)` | `mccl-nccl/src/graph/tuning.cc:420-447` |

### `FakeHcclCap=119` 引发的协议选择链

```text
mccl-nccl/src/init.cc:908  NCCL_PARAM(FakeHcclCap, "FAKE_HCCL_CAP", 119)
mccl-nccl/src/init.cc:973-977  #if MXCC  info->cudaCompCap = mcclParamFakeHcclCap();
mccl-nccl/src/init.cc:1478-1479 comm->minCompCap = min(peerInfo[].cudaCompCap); maxCompCap = max(...)
mccl-nccl/src/graph/tuning.cc:140 compCapIndex = minCompCap >= 90 ? HOPPER : (>=80 ? AMPERE : VOLTA)  → 119 走 HOPPER 表
mccl-nccl/src/graph/tuning.cc:271 protoEnable = {1, 2, 1}   // LL=1, LL128=2(仅默认条件开), Simple=1
mccl-nccl/src/graph/tuning.cc:306-319 if (pEnable == 2 && p == LL128) {
    pEnable = 1;
    pEnable &= (typeInter <= PXB || (minCompCap>=90 && typeInter <= PXN));
    pEnable &= (typeIntra <= NVB);
    pEnable &= (minCompCap == maxCompCap);
    switch (minCompCap) { case 70: pEnable &= 1; break;
                         case 80: pEnable &= 1; break;
                         default: pEnable &= 0; break; }   // 119 → 0
}
```

- **结论**：MACA 的 `FakeHcclCap=119` 让 `compCapIndex` 用 Hopper 带宽/延迟表，但同一数值落进 `switch(minCompCap)` 的 `default`，把 LL128 的 `pEnable` 清零；因此默认配置下只有 LL 与 Simple 可用。`mccl-nccl/src/graph/tuning.cc:309` 的注释称默认仅在 Volta/Ampere/Hopper+NVLink 开启，其他情况 “not tested and may cause silent data corruption”。
- **覆盖开关**：`NCCL_PROTO`（`parseList` 支持 `^` 取反）可直接把 `protoEnable[LL128]` 设为 1，从而**跳过整个 `pEnable == 2` 分支**（包括 `typeInter/typeIntra/minCompCap==maxCompCap` 检查），强行启用 LL128（`mccl-nccl/src/graph/tuning.cc:274-283`、`mccl-nccl/src/graph/tuning.cc:306-322`）。
- **`LL128ForceEnable` 无效**：`MCCL_PARAM(LL128ForceEnable, "LL128_FORCE_ENABLE", 0)` 只在 `mccl-nccl/src/init.cc:548` 定义，全仓没有读取它；不要依赖该环境变量（`mccl-nccl/src/init.cc:545-549`）。
- **其他 MACA 默认值**：`P2pNetDisable` 在 `MXCC && MN_MIXED` 下默认 1（`mccl-nccl/src/init.cc:542-546`）；`PivotAlltoallEnable` 默认 1（`:547`）；`FakeExtCcl` 默认 0（`:909`）。
- **算法可用性兜底**：CollNet 不支持时禁用 CollNetDirect/Chain（`collNetSupport==0`），若所有算法带宽都 0，则回退把 Ring 带宽写回（`mccl-nccl/src/graph/tuning.cc:288-338`）。

## 拓扑与算法：Ring / Tree / MN_MIXED / alltoall_pivot

### 拓扑路径与结构

- `topo.h` 定义路径等级：`PATH_LOC=0, PATH_NVL=1, PATH_NVB=2, PATH_PIX=3, PATH_PXB=4, PATH_PXN=5, PATH_PHB=6, PATH_SYS=7, PATH_NET=8, PATH_DIS=9`（`mccl-nccl/src/graph/topo.h:59-86`）。LL128 的默认门控要求 `typeIntra <= PATH_NVB`（2）与 `typeInter <= PATH_PXB`（4），Hopper 可放宽到 `PXN`（5）（`mccl-nccl/src/graph/tuning.cc:311-312`）。
- 通道结构 `mcclDevChannel` 同时持有 `ring`、`tree`、`collnetChain`、`collnetDirect`、`binTree`、`nvls` 与 `workFifoDone`（`mccl-nccl/src/include/device.h:493-502`）；`mcclRing` 存 `prev/next/userRanks/index`（`:149-160`）；`mcclTree` 上限 `NCCL_MAX_TREE_ARITY_TOP=2`、内部 `NCCL_MAX_TREE_ARITY=3`（`:163-171`）；Direct/NVLS arity 分别为 7/8（`:173-200`）。
- **算法-集合约束**：`tuning.cc` 对 Broadcast/Reduce 只允许 Ring；ReduceScatter/AllGather 允许 Ring/NVLS/CollNetDirect；所有集合都支持 Ring/Tree（以及 NVLS 在单节点时）——见 `mccl-nccl/src/graph/tuning.cc:166-173`。`algoEnable` 初值全 1，`NCCL_ALGO` 可覆盖（`:272-283`）；NVLS_TREE 在单节点或 MNNVL 下禁用（`:286`）。
- **`MN_MIXED` 分支**：`mccl-nccl/src/include/device.h:241-312` 的 `fcParam`/`fcBuffer` 结构只在 `MXCC && !MN_MIXED` 下编译；`init.cc` 的 `hasFineGrain` 探测在 `MN_MIXED` 下失败直接返回 `mcclInvalidUsage`（`mccl-nccl/src/init.cc:948-967`）；`common.h`/`prims_*.h` 中大量 MACA 特化都带 `(__MC_PLATFORM_MXCC__ || __MCC__ || __MXCC__)` 守卫（未要求 `MN_MIXED`，只有 `WARP_SIZE`/平台默认值处要求）。因此 `MN_MIXED` 主要是“MXCC 平台 + 混合编译路径”的构建开关，不能从宏名推断具体运行时拓扑。

### `alltoall_pivot` 算法

证据：`mccl-nccl/src/device/alltoall_pivot.h:12-82` 与 `mccl-nccl/src/include/collectives.h:26-27`。

```text
num_bi_rings = args->pivotA2ANumBiRings
num_uni_rings = 2 * num_bi_rings
num_chunks    = args->nChannels / 2
chunk_id      = (bid % num_bi_rings) + (bid / num_uni_rings) * num_bi_rings
pivot_dir     = (bid % num_uni_rings) / num_bi_rings
elem_size     = min(256, count & (~count + 1))     // count 的最低 set bit（≤256）
num_elems     = count / elem_size
chunk_offset  = elem_size * (num_elems/num_chunks*chunk_id + min(chunk_id, remainder))
for num_hops = 0 .. nranks/2:
    src_rank = ring->userRanks[(nranks - num_hops) % nranks]
    dst_rank = ring->userRanks[num_hops]
    if num_hops == 0 && sendbuff != recvbuff:
        reduceCopy<COLL_UNROLL, ...>(send_offset → recv_offset, send_recv_size)
    else:
        prims.send(send_offset, nelem)
        repeat num_hops-1 times: prims.recvSend(nelem)
        prims.directRecv(recv_offset, nelem)
```

- `RunWorkElement<mcclFuncAllToAllPivot, T, RedOp, NCCL_ALGO_RING, NCCL_PROTO_SIMPLE>` 用 `ProtoSimple<ALLTOALL_PIVOT_CHUNKSTEPS/ALLTOALL_PIVOT_SLICESTEPS (=4/2=2), ALLTOALL_PIVOT_SLICESTEPS (=2)>`（`mccl-nccl/src/device/alltoall_pivot.h:76-82`）；即 pivot A2A 只注册 Ring+Simple，不走 LL/LL128。
- 当 `src_rank == dst_rank` 时把 `send_recv_size` 按 `pivot_direction` 切成 `chunk_size/2` 与 `chunk_size - chunk_size/2`，两个方向各处理一半（`:41-49`）。`mcclWorkElem` 在 A2A pivot 下复用 `pivotA2ANumBiRings` 字段（`mccl-nccl/src/include/device.h:337-349`）。

## vLLM-metax P2P 快速路径：custom_all_reduce.cu 宿主机契约

> **先读边界**：`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:10` 包含 `"custom_all_reduce.cuh"`，但固定仓库树中没有该头文件；`custom_all_reduce.cu` 与 `custom_all_gather_reduce_scatter.cu` 也未出现在 `vLLM-metax/CMakeLists.txt:210-249` 的 `VLLM_STABLE_EXT_SRC` 列表。因此只能核验宿主机 ABI 与资源管理契约，无法从本快照证明其 kernel、信号布局或通信算法是否被编入扩展。

| 函数 | 契约/行为 | 证据 |
|---|---|---|
| `init_custom_ar(fake_ipc_ptrs, rank_data, rank, fully_connected)` | 要求 `world_size ≤ vllm::kMaxCustomCollectiveRanks`（源码报错信息 “world size > 16 is not supported”）、`world_size % 2 == 0`（“Odd num gpus is not supported for now”）、`0 ≤ rank < world_size`；把 `int64_t` 指针数组转成 `vllm::Signal*` 后 `new vllm::CustomAllreduce(ipc_ptrs, rank_data.mutable_data_ptr(), rank_data.numel(), rank, world_size, fully_connected)` | `vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:17-35` |
| `_is_weak_contiguous(t)` | 先查 `is_contiguous()`；否则用 `aoti_torch_get_storage_size` 取 `storage_nbytes`，要求 `storage_nbytes - storage_offset*element_size == numel*element_size`（允许切片/转置，要求扁平覆盖） | `vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:53-61` |
| `all_reduce(_fa, inp, out, _reg_buffer, reg_buffer_sz_bytes)` | `DeviceGuard` + 当前 stream；要求 inp/out `scalar_type` 与 `numel` 相等且都 weakly-contiguous；若 `_reg_buffer` 非空，检查 `input_size ≤ reg_buffer_sz_bytes` 并 `cudaMemcpyAsync(reg_buffer, inp, input_size, D2D, stream)`，否则用 `inp.mutable_data_ptr()`；按 dtype 调 `fa->allreduce<float|half|bf16>`；bf16 分支受 `#if (__CUDA_ARCH__ >= 800 || !defined(__CUDA_ARCH__))` 保护；其他 dtype 抛 `runtime_error("custom allreduce only supports float32, float16 and bfloat16")` | `vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:70-116` |
| `meta_size()` / `dispose()` / `register_buffer()` | `meta_size()` 返回 `sizeof(vllm::Signal)`；`register_buffer` 要求指针个数等于 `world_size_`；`dispose` 直接 `delete CustomAllreduce` | `vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:118-132` |
| `get_graph_buffer_ipc_meta` / `register_graph_buffers` | 返回 `(handle bytes, offsets)` 两个 `int64_t` 向量；注册时把每 rank 的 handle 字节拼成 string 调 `fa->register_graph_buffers` | `vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:134-155` |
| `allocate_shared_buffer_and_handle(size)` | 临时 `cudaThreadExchangeStreamCaptureMode(cudaStreamCaptureModeRelaxed)`；`cudaMalloc(size)` → `cudaMemsetAsync(buffer, 0, size, stream)` → `cudaStreamSynchronize` → 恢复 capture mode；返回 `(buffer, sizeof(cudaIpcMemHandle_t) Byte CPU tensor)`，handle 由 `cudaIpcGetMemHandle` 生成 | `vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:157-189` |
| `open_mem_handle` / `free_shared_buffer` | `cudaIpcOpenMemHandle(&ipc_ptr, handle, cudaIpcMemLazyEnablePeerAccess)`；freed 用 `cudaFree(buffer)` | `vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:191-202` |

- **与集合通信的关系**：这是 vLLM 侧基于 IPC 点对点映射的自定义 allreduce 快速路径（P2P 语义，不是 mccl 的 Ring/Tree channel）；host 层只负责 IPC handle、graph buffer 注册与 dtype/形状校验，真正算法在缺失的 `custom_all_reduce.cuh` 中。
- **使用约束**：偶数 world size、≤16 rank、仅 f32/f16/bf16；输入必须 weak-contiguous；graph 捕获前应先用 relaxed 模式分配并清零共享缓冲；非对齐/切片张量会在 `STD_TORCH_CHECK` 处失败。

## 陷阱与 Trick 五问

### 陷阱清单（按风险排序）

1. **LL128 默认关闭且强制开启会绕过安全检查（P0）**：`FakeHcclCap=119` 走 `switch(minCompCap) default` 把 LL128 清零（`mccl-nccl/src/graph/tuning.cc:306-319`、`mccl-nccl/src/init.cc:908`）；`NCCL_PROTO=LL128` 把 `pEnable` 置 1 后会跳过拓扑/算力条件（`mccl-nccl/src/graph/tuning.cc:274-283`）。源码注释明确 “Other cases are not tested and may cause silent data corruption”（`mccl-nccl/src/graph/tuning.cc:309`）。
2. **`LL128ForceEnable` 是死开关（P0）**：只在 `mccl-nccl/src/init.cc:548` 定义 `MCCL_PARAM`，全仓无引用；不要以为设置该 env 就会打开 LL128。
3. **LL128 在 MACA 的寄存器/SMEM/掩码三重压力（P0）**：每线程 `NCCL_LL128_ELEMS_PER_THREAD=120` 个 `uint64_t`（240 个 32-bit 寄存器）在 `recvReduceSendCopy` 中声明为 `vr[120]`/`v[120]` 等（`mccl-nccl/src/device/prims_ll128.h:232-236`）；每 block 32 KiB shmem（`mccl-nccl/src/include/device.h:594-607`）；`mccl-nccl/src/device/prims_ll128.h:230` 仍写 `#define WARP_MASK 0xffffffff`（32-bit），而 `MN_MIXED` 下 `WARP_SIZE=64`（`mccl-nccl/src/include/device.h:63-70`）。在 wave64 上使用 32-bit 掩码/旧 shuffle 语义前必须审计。
4. **单 warp 组 barrier 为空操作（P0）**：`mccl-nccl/src/device/prims_ll.h:71-78` 在 MACA 下仅 `nthreads != WARP_SIZE` 才调用 `barrier_by_group()`；`mccl-nccl/src/device/prims_simple.h:77-83` 在 `nthreads == WARP_SIZE` 时调用空的 `__syncwarp()`（`mccl-nccl/src/device/common.h:26`）。64 线程的原语组实际上没有跨 lane 同步保障。
5. **`__syncwarp()`/内存 fence 语义不完整（P1）**：`mccl-nccl/src/device/common.h:26` 与 `mccl-nccl/src/device/common_kernel.h:24` 把 `__syncwarp()` 定义为空；`mccl-nccl/src/device/op128.h:319-324` 的 `fence_acq_rel_sys/gpu` 是空函数；可用的同步原语是 `__synclds()`（`arrive 0x3000 + barrier`，`mccl-nccl/src/device/common.h:28-30`）与 `barrier_by_group()`（atomic+`__builtin_mxc_sleep(1)`，`mccl-nccl/src/device/primitives.h:18-32`）。依赖 acquire/release 或 warp 内 fence 的代码在 MACA 上可能读到陈旧数据。
6. **`COLL_UNROLL=2` 是 64 KiB SMEM 约束下的硬要求（P1）**：MACA 强制 `COLL_UNROLL 2`（`mccl-nccl/src/device/common.h:18-22`）；若按 NVIDIA arch≥800 用 unroll=8，Simple 每 block scratch = `(8*64+1)*16*8 = 65,664 B > 64 KiB`，在 C500 上 launch 失败。改 unroll 必须同步重算 `mcclShmemScratchWarpSize`/`mcclShmemDynamicSize`（`mccl-nccl/src/include/device.h:593-607`）。
7. **`WARP_MASK`、`NCCL_LL128_MAX_NTHREADS=640` 与 `WARP_SIZE=64` 的不一致（P1）**：LL128 最大线程仍是 640（=10 个 64-lane wave，`mccl-nccl/src/include/device.h:92`），而 Simple/LL 最大 512（8 wave，`mccl-nccl/src/include/device.h:66`）；`mccl-nccl/src/graph/tuning.cc:131-133` 允许 `NCCL_LL128_NTHREADS` 到 640，需确认 group barrier 的 `barrier_next[w]` 数组容量与 `mcclShmem.groups[].barrier` 布局能容纳 10 warp。
8. **vLLM `custom_all_reduce.cu` 在本快照不可构建（P1）**：缺 `#include "custom_all_reduce.cuh"` 目标文件且不在 `VLLM_STABLE_EXT_SRC`；`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:10`、`vLLM-metax/CMakeLists.txt:210-249`。不要根据这个 `.cu` 推断当前扩展已启用 IPC allreduce，需向上游/构建产物核对。
9. **`NCCL_PROTO` 与 `NCCL_ALGO` 解析（P2）**：`parseList` 用 `^` 前缀表示“默认开启、列出的关闭”，否则“默认关闭、列出的开启”（`mccl-nccl/src/graph/tuning.cc:34-52`）；`NCCL_THREAD_THRESHOLDS` 的 6 个数按 `{Tree, Ring} × {LL, LL128, Simple}` 解析（`:387-398`）。配置错误会静默落入默认（`:274-283` 的 WARN 仅针对非法值）。
10. **`__synclds` 的 `arrive 0x3000 \n barrier` 是内联汇编（P2）**：`mccl-nccl/src/device/common.h:28-30` 在 MACA 分支直接发 `arrive 0x3000` 与 `barrier`；这是源码级约定（0x3000 位编码未在本仓展开文档），不要与 `__builtin_mxc_arrive_*` 的 64/4096 编码混用，见 [maca-async-copy-barrier-and-schedbound-mechanics](../../../kernel/shared/optimizations/maca-async-copy-barrier-and-schedbound-mechanics.md)。

### Trick 五问速查

| Trick | ① 省哪种硬件资源 | ② 付什么代价 | ③ 数学性质与精度/确定性 | ④ 负优化场景 | ⑤ 层级 |
|---|---|---|---|---|---|
| `barrier_by_group()` 软件组屏障（`mccl-nccl/src/device/primitives.h:18-32`） | 规避 MACA 命名 barrier 限制，允许不同 `group` 独立同步 | atomicAdd + 自旋 `__builtin_mxc_sleep(1)`；每 warp lane0 串行；要求 nthreads 为 64 倍数 | 不改数值；同步错误会造成读写竞态 | 单 warp（64 线程）走空分支等于无同步；非 64 倍数线程漏计数/死等；高争用下 atomic 慢 | CTA / warp 组 |
| `COLL_UNROLL=2`（`mccl-nccl/src/device/common.h:18-22`） | 把 Simple 动态 shmem 从 65,664 B 压到 16,512 B，满足 C500 64 KiB/block | 每线程 unroll/ILP 下降，长消息吞吐可能低于 unroll=8 的 NVIDIA 路径 | 不改数值；只改变循环展开与访存批大小 | 非 wave64 平台可恢复更大 unroll；若误改大就会 launch 失败 | 编译期/CTA |
| LL128 120-elem/thread + 15/16 线效率（`mccl-nccl/src/include/device.h:88-96`、`mccl-nccl/src/device/prims_ll128.h:230-253`） | 极低同步频率与高线利用率（93.75%），减少 flag 轮询 | 240 个 32-bit 寄存器/线程、32 KiB/block shmem、flagThread 负载不均、32-bit WARP_MASK 风险 | 不改变归约结合顺序；但 flag 错配/掩码错会静默错值或挂起 | 默认被 tuning 关闭；强制开启在大消息外可能因寄存器溢出/占空比跌值 | wave / CTA |
| `FakeHcclCap=119` 复用 Hopper 模型（`mccl-nccl/src/init.cc:908`、`mccl-nccl/src/graph/tuning.cc:140`） | 免维护独立硬件调优表，直接复用 Hopper 带宽/延迟参数 | 与 MACA 实际链路不符；同一数值使 LL128 默认关闭（switch default） | 无 | 若链路实际为多机 PCI/SYS，Hopper 模型可能高估算带宽并选错算法 | Grid/主机选路 |
| LL 双 flag FIFO（`mccl-nccl/src/include/device.h:48-61`、`mccl-nccl/src/device/prims_ll.h:226-263`） | 小消息低延迟，无需 commit/wait 组语义；数据+flag 同线 | 数据率仅 50%（8 B data / 16 B line）；接收端自旋轮询；MACA 用两次 64-bit nontemporal 而非 128-bit 单指令 | 不改变归约结果；flag 写入顺序固定 data 后 flag | 大消息带宽只有 Simple 的一半；高并发下自旋占用 Slot/VALU | 线程/跨卡 FIFO |
| vLLM `custom_all_reduce.cu` IPC 寄存器缓冲（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:70-116`） | 走 IPC 点对点映射，绕开通用集合库的 channel 建立开销 | 仅支持 ≤16、偶数 rank、f32/f16/bf16、weak-contiguous；缺头文件在本树无法核验 | 同 dtype 累加顺序由缺失内核决定（非结合，跨 rank 固定顺序才可复现） | 奇数卡/>16 卡直接抛错；非连续输入失败；图捕获前分配需 relaxed 模式 | 主机/跨卡 P2P |

## 源码证据（固定 HEAD）

| 仓库 | 40-char HEAD | 分支 | 快照 |
|---|---|---|---|
| `mccl-nccl` | `157bc6bb8bc7dd74fb560cd66932356e927e2834` | `2.20.5` | `maca-deepdive-mccl-nccl-157bc6bb` |
| `vLLM-metax` | `2b99eff74caa80616ad5b9afd20502b34b194ed1` | `master` | `maca-deepdive-vllm-metax-2b99eff7` |

### 关键行段索引

- **协议/设备结构**：`mccl-nccl/src/include/device.h:48-96`；`mccl-nccl/src/include/device.h:241-419`；`mccl-nccl/src/include/device.h:548-607`；`mccl-nccl/src/include/device.h:636-692`；`mccl-nccl/src/device/primitives.h:18-124`；`mccl-nccl/src/include/collectives.h:14-27`。
- **LL/LL128/Simple 实现**：`mccl-nccl/src/device/prims_ll.h:210-330`；`mccl-nccl/src/device/prims_ll.h:617-659`；`mccl-nccl/src/device/prims_ll128.h:13-130`；`mccl-nccl/src/device/prims_ll128.h:230-253`；`mccl-nccl/src/device/prims_ll128.h:504-541`；`mccl-nccl/src/device/prims_simple.h:62-120`；`mccl-nccl/src/device/op128.h:11-86`；`mccl-nccl/src/device/op128.h:181-324`。
- **MACA 适配与构建**：`mccl-nccl/CMakeLists.txt:459-461`；`mccl-nccl/src/device/common.h:18-42`；`mccl-nccl/src/device/common_kernel.h:17-54`；`mccl-nccl/src/device/primitives.h:18-32`；`mccl-nccl/src/device/prims_ll.h:71-78`；`mccl-nccl/src/device/prims_simple.h:77-83`。
- **调优/拓扑/初始化**：`mccl-nccl/src/graph/tuning.cc:12-149`；`mccl-nccl/src/graph/tuning.cc:166-186`；`mccl-nccl/src/graph/tuning.cc:269-322`；`mccl-nccl/src/graph/tuning.cc:414-447`；`mccl-nccl/src/graph/topo.h:59-86`；`mccl-nccl/src/init.cc:541-549`；`mccl-nccl/src/init.cc:908-977`；`mccl-nccl/src/init.cc:1478-1479`；`mccl-nccl/src/device/alltoall_pivot.h:11-82`。
- **vLLM P2P**：`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:17-116`；`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:118-202`；`vLLM-metax/CMakeLists.txt:210-249`。

## 未决问题与验证边界

- **无上机实测**：本卡没有在 C500/C550/C600-U 上运行 `mccl` 通信或 vLLM P2P allreduce；带宽/延迟数值只来自源码中的模型表（`baseLat`/`hwLat`/`llMaxBws`），不是实测结果。
- **`MN_MIXED` 的完整语义未在本仓文档化**：只能确认它控制 `WARP_SIZE=64`、`P2pNetDisable` 默认 1、Clique 结构体编译排除与 `hasFineGrain` 失败路径；混合模式的具体拓扑行为需结合构建系统与运行日志确认。
- **LL128 强制开启的可行性未验证**：`WARP_MASK 0xffffffff` 在 64-lane wave 上的 imprecise 语义、`NCCL_LL128_MAX_NTHREADS=640` 与 10-warp barrier 数组容量、32 KiB shmem + 240 寄存器/线程的 occupancy，都需要目标机编译 + 小消息/大消息正确性对照。
- **vLLM 自定义 allreduce**：`custom_all_reduce.cuh` 与 `custom_all_gather_reduce_scatter.cu` 的配套头不在本快照，无法确认 kernel 实现、信号/flag 协议与是否被稳定扩展编译；需回查实际构建清单或上游源。
- **关联基线**：`[c500](../../hardware/guides/c500.md)`、`[interconnect-p2p-mccl](../../hardware/guides/interconnect-p2p-mccl.md)`、`[cross-chip-arch-constraints-and-macro-dispatch](../../hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)`、`[maca-reduce-norm-softmax-topk-collectives](../../../kernel/shared/optimizations/maca-reduce-norm-softmax-topk-collectives.md)`、`[maca-async-copy-barrier-and-schedbound-mechanics](../../../kernel/shared/optimizations/maca-async-copy-barrier-and-schedbound-mechanics.md)`。
