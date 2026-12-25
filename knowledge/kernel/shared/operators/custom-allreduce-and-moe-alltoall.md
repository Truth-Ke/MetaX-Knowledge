---
type: Operator
title: custom allreduce、MoE All-to-All 与 mccl-nccl 通信契约：P2P IPC、DeepEP 与载荷分界
description: 覆盖 vLLM-metax custom_all_reduce/all_gather_reduce_scatter、Maca AG-RS / DeepEP HT/LL All-to-All、DeepEP normal 与 low-latency dispatch/combine、mccl-nccl P2P IPC 与 MetaxLink 拓扑、collective 算法协议时间模型，以及 mcoplib row-reduction 命名边界的源码级契约。
tags:
- task.design
- task.lookup
- topic.data_movement
- topic.parallelism
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: src-custom-ar
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/custom_all_reduce.cu#L1-L202
  locator: csrc/libtorch_stable/custom_all_reduce.cu
  role: implementation
- key: src-custom-agrs
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/custom_all_gather_reduce_scatter.cu#L1-L125
  locator: csrc/libtorch_stable/custom_all_gather_reduce_scatter.cu
  role: implementation
- key: src-vllm-platform
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L612-L614
  locator: vllm_metax/platform.py
  role: constraint
- key: src-vllm-communicator
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/device_communicators/cuda_communicator.py#L27-L109
  locator: vllm_metax/distributed/device_communicators/cuda_communicator.py
  role: implementation
- key: src-vllm-all2all
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/device_communicators/all2all.py#L20-L367
  locator: vllm_metax/distributed/device_communicators/all2all.py
  role: implementation
- key: src-deepep-buffer
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/deep_ep/buffer.py#L1-L360
  locator: deep_ep/buffer.py
  role: implementation
- key: src-deepep-cpp
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/deep_ep.cpp#L12-L205
  locator: csrc/deep_ep.cpp
  role: implementation
- key: src-deepep-config
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/config.hpp#L14-L177
  locator: csrc/config.hpp
  role: implementation
- key: src-deepep-consts
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/configs.cuh#L1-L55
  locator: csrc/kernels/configs.cuh
  role: header
- key: src-deepep-launch
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/launch.cuh#L1-L65
  locator: csrc/kernels/launch.cuh
  role: header
- key: src-deepep-intranode
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/intranode.cu#L8-L140
  locator: csrc/kernels/intranode.cu
  role: implementation
- key: src-deepep-internode-ll
  snapshot: maca-deepdive-deepep-3885404f
  resource: https://gitee.com/metax-maca/DeepEP/blob/3885404ffb31a3d9cbd238aa1a366408881bb069/csrc/kernels/internode_ll.cu#L8-L165
  locator: csrc/kernels/internode_ll.cu
  role: implementation
- key: src-mccl-p2p
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/transport/p2p.cc#L10-L320
  locator: src/transport/p2p.cc
  role: implementation
- key: src-mccl-topo
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/topo.cc#L22-L848
  locator: src/graph/topo.cc
  role: implementation
- key: src-mccl-paths
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/paths.cc#L788-L870
  locator: src/graph/paths.cc
  role: implementation
- key: src-mccl-tuning
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/graph/tuning.cc#L48-L450
  locator: src/graph/tuning.cc
  role: implementation
- key: src-mccl-prims
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/device/prims_ll.h#L10-L135
  locator: src/device/prims_ll.h
  role: implementation
- key: src-mccl-comm
  snapshot: maca-deepdive-mccl-nccl-157bc6bb
  resource: https://github.com/MetaX-MACA/mccl-nccl/blob/157bc6bb8bc7dd74fb560cd66932356e927e2834/src/include/comm.h#L35-L325
  locator: src/include/comm.h
  role: header
- key: src-mcoplib-row
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/all_reduce.cu#L1-L170
  locator: op/all_reduce.cu
  role: implementation
- key: src-mcoplib-row-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/all_reduce_kernel.cuh#L1-L162
  locator: kernel/all_reduce_kernel.cuh
  role: implementation
aliases:
- custom allreduce deepep alltoall
- maca custom p2p allreduce
- deepep low latency dispatch combine
- mccl nccl p2p ipc
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: contract-custom-allreduce
  operator: custom_allreduce
  match:
    world_size: '偶数，且不超过 kMaxCustomCollectiveRanks（错误文案为 >16 不支持）'
    dtype: 'float32 / float16 / bfloat16'
    tensor: 'out-of-place；inp 与 out 同 dtype、同 numel，且均满足 _is_weak_contiguous'
    buffer: '若传 _reg_buffer，则 input_size <= reg_buffer_sz_bytes 并先做 D2D memcpy；否则 inp.data_ptr() 必须已 IPC 注册'
  pending: []
  boundary: 'vLLM-metax platform.use_custom_allreduce() 返回 False；init_custom_ar 还接收 fully_connected；Signal 大小由 meta_size() 暴露；图缓冲通过 get_graph_buffer_ipc_meta/register_graph_buffers 注册；共享缓冲经 allocate_shared_buffer_and_handle/open_mem_handle 用 IPC handle 与 LazyEnablePeerAccess 建立。'
  semantics: '基于 IPC signal 的 P2P 反向通信：host 侧把 inp 拷贝到已注册 reg_buffer（或直接用 inp），按 dtype 分派到 CustomAllreduce::allreduce<float/half/nv_bfloat16>；输出写入 out。'
  fields:
    meta_size: 'sizeof(vllm::Signal)'
    weak_contiguous: '允许首维切片/permute 等底层存储连续但非 is_contiguous 的视图，禁止 expand/中间切片'
  variants:
  - v-custom-ar-vllm
  evidence:
  - src-custom-ar
  - src-vllm-platform
- id: contract-all-gather-reduce-scatter
  operator: all_gather_reduce_scatter
  match:
    allgather_size: 'size_bytes 必须是 sizeof(CopyPack) 的整数倍；world_size 只能是 2/4/6/8'
    mnnvl_lamport: 'size_bytes 与 stage_size_bytes 必须是 16B 对齐；world_size 只能是 2/4/6/8/16'
    reduce_scatter: 'size 必须是 packed_size * world_size 的整数倍，即每个输出 shard 的字节数为 16 的倍数'
    buffers: 'input pointer 必须在 buffers_ 中已注册（由 custom allreduce 的缓冲管理建立）'
  pending: []
  boundary: 'mnnvl_lamport_allgather 的 PDL launch 属性仅在非 MACA 条件编译分支启用，MACA 走普通 launch；CustomAllreduce::allgather 仅按 world_size 枚举模板实例化，其他 world_size 抛 runtime_error。'
  semantics: '跨设备 all-gather 与 reduce-scatter 的 P2P 自定义实现：allgather 把每个 rank 的 CopyPack 分片广播到输出；reduce_scatter 把输入分片规约并写到各自 shard 输出。'
  fields:
    CopyPack: 'allgather 的最小粒度单位'
    alignment: 'reduce_scatter 每 shard 16B；mnnvl lamport 16B'
  variants:
  - v-custom-agrs-vllm
  evidence:
  - src-custom-agrs
- id: contract-moe-alltoall-agrs
  operator: moe_alltoall_agrs
  match:
    dispatch: 'hidden_states + router_logits（及 extra_tensors）按 dim=0 通过 all_gatherv 聚合，sizes 由 _get_sizes 生成且本 rank 尺寸必须等于 hidden_states.shape[0]'
    packed: 'topk_weights float32 + topk_ids int32 + 可选 1 个 2D float32 extra 拼接为 [M_local, 2K + S]'
    unpack: 'fused_unpack 输出 topk_weights [M,K] fp32、topk_ids [M,K] int32、scale [M,S] fp32'
  pending: []
  boundary: 'fused_unpack 路径只在 USE_PRECOMPILED_KERNEL 为真且 dtype、extra 形状完全匹配时启用，否则走通用 collective；_pack/_unpack 用 torch.compile 动态形状；dispatch_router_logits 是单独的 gather 路径。'
  semantics: '以 all-gather（dispatch）+ reduce-scatter（combine）实现 MoE All-to-All；dispatch 把 layout 合成 [weights K | ids K | scale S]，unpack 时用自定义 kernel 拆分，减少两次独立通信。'
  fields:
    combined_shape: '[M_local, 2K + S]'
    scale_dtype: 'fused_unpack 仅写 fp32 scale 与 int32 ids'
  variants:
  - v-vllm-agrs-all2all
  evidence:
  - src-vllm-all2all
  - src-vllm-communicator
- id: contract-deepep-dispatch-combine
  operator: deepep_dispatch_combine
  match:
    x: 'bf16 [num_tokens, hidden]；或元组 (float8_e4m3fn [num_tokens, hidden], float scales [num_tokens, hidden//128])'
    topk_idx: '[num_tokens, num_topk] int64，-1 表示未选择'
    topk_weights: '[num_tokens, num_topk] float'
    buffer: 'num_nvl_bytes / num_rdma_bytes 为 128B 的倍数；num_ranks < 8 或为 8 的倍数；rdma>0 需 num_ranks>8 或 low_latency_mode'
    ranks: '2/4/8（intranode）；RDMA ranks 只支持 2/3/4/8/16/18/20'
    hidden: '正常 HT kernel 只支持 2560/5120/7168，dtype 支持 bf16/float32'
  pending: []
  boundary: '固定 DeepEP 快照是上游 NVSHMEM/IBGDA/NVLink 实现（包含 nvshmem.h、mlx5dv.h、ibgda 头），没有 MACA 原生端口；vLLM-metax 适配层要求设置 MXSHMEM_LIB_PATH，并注释掉 allow_nvlink_for_low_latency_mode/allow_mnnvl；低延迟模式要求 num_qps_per_rank 等于 local experts，num_sms 必须为偶数，num_channels=num_sms/2；正常 internode 要求 AR 关闭。'
  semantics: '正常高吞吐模式：intranode 走 NVLink，internode 走 RDMA（无 AR），使用 cooperative launch 与 persistent channel；低延迟模式：走 RDMA 且支持 AR，发送阶段做 per-128-channel FP8 cast 与 IBGDA put，接收阶段按 counter/flag 聚合；combine 对各 rank 贡献做不带权重的加法归约。'
  fields:
    num_sms_default: 20
    NUM_MAX_NVL_PEERS: 8
    NUM_MAX_RDMA_PEERS: 20
    NUM_WORKSPACE_BYTES: '32 MiB'
    low_latency_msg: 'dispatch: hidden + scales*4 + int4；combine: int4 + hidden*bf16'
  variants:
  - v-deepep-buffer-runtime
  - v-deepep-cpp-buffer
  - v-deepep-intranode
  - v-deepep-internode-ll
  - v-vllm-deepep-ht
  - v-vllm-deepep-ll
  evidence:
  - src-deepep-buffer
  - src-deepep-cpp
  - src-deepep-config
  - src-deepep-consts
  - src-deepep-launch
  - src-deepep-intranode
  - src-deepep-internode-ll
  - src-vllm-all2all
- id: contract-mccl-p2p
  operator: mccl_p2p
  match:
    connect: 'MXCC 平台要求双方 hasFineGrain；不同 host/shmDev 直接返回 0；需通过拓扑 p2p 检查、net veto 与 mcDeviceCanAccessPeer；p2p==0 返回不可连接'
    ipc_buffer: 'cuMem 模式走 CUmem handle/file descriptor；legacy 模式在 MXCC 用 mcDeviceMallocFinegrained 分配并 mcIpcGetMemHandle，接收方 mcIpcOpenMemHandle(..., mcIpcMemLazyEnablePeerAccess)'
    min_ipc: 'CUDA_IPC_MIN = 2097152UL（2 MiB）'
  pending: []
  boundary: 'P2P 类型包括 P2P_DIRECT/P2P_INTERMEDIATE/P2P_IPC/P2P_CUMEM；P2P_READ_ENABLE 可切换读写方向；拓扑层把 MetaxLink 映射为 LINK_NVL，路径亦记 MetaxLink；CUDA_IPC_MIN 与缓存的 legacyIPC 探测仅在特定平台宏分支。'
  semantics: '连接判定决定能否用 P2P 直连或 IPC 共享缓冲；可共享缓冲通过 cuMem 或 legacy IPC 导出/导入，供 P2P_DIRECT/P2P_IPC 传输使用。'
  fields:
    P2pReadEnable: 'NCCL_PARAM 环境变量 P2P_READ_ENABLE，默认 -2'
    p2pType: 'DIRECT / INTERMEDIATE / IPC / CUMEM'
  variants:
  - v-mccl-p2p
  - v-mccl-topo
  - v-mccl-paths
  evidence:
  - src-mccl-p2p
  - src-mccl-topo
  - src-mccl-paths
- id: contract-mccl-collective-dispatch
  operator: mccl_collective_dispatch
  match:
    protocols: 'LL / LL128 / Simple；thread thresholds 默认 8/8/64，Ring/LL 乘 nRanks'
    ll128_default: 'protoEnable 初值 {1,2,1}，LL128 仅在 typeInter<=PXB（或 compCap>=90 且 <=PXN）、typeIntra<=NVB、minCompCap==maxCompCap 且 compCap 70/80 时启用，否则清零并规避静默数据损坏'
    env: 'NCCL_PROTO、NCCL_ALGO、NCCL_NTHREADS、NCCL_THREAD_THRESHOLDS 可覆盖'
    time_model: 'time = lat * latCount + nBytes / (1000 * bw)；Tree 在 64B..256MB 的 23 个档位乘 treeCorrectionFactor；Ring Simple AllReduce 在多节点且 nBytes/(channels*ranks) >= 64 时 lat 乘 1.9/1.4'
  pending: []
  boundary: '固定快照的 tuning 表与路径模型继承上游拓扑模型；MetaxLink 归入 LINK_NVL 计算带宽；当所有 GPU 通过 MetaxLink 连接时设置 MCCL_TOPO_METAXLINK_ALL 且不设置 GDR_ALL；GDR 需要 NIC 的 ptrSupport 含 CUDA 或 DMABUF。'
  semantics: 'collective 调度在 Ring/Tree/Collnet/NVLS 与 LL/LL128/Simple 之间按延迟+带宽模型选时；常用启发式是小载荷选 LL、中等载荷选 LL128、大载荷选 Simple，具体边界由数据、通道数与拓扑表共同决定，不是单一固定字节阈值。'
  fields:
    baseLat: 'Tree LL 6.8us, LL128 14.0us；Ring LL 6.6us, LL128 14.0us, Simple 8.4us'
    hwLat_NVLINK_Ring: 'LL 0.6us, LL128 1.9us, Simple 3.4us'
    hwLat_NET_Ring: 'LL 2.7us, LL128 4.0us, Simple 14.0us'
  variants:
  - v-mccl-tuning
  - v-mccl-prims
  evidence:
  - src-mccl-tuning
  - src-mccl-prims
  - src-mccl-comm
- id: contract-mcoplib-row-reduce
  operator: mcoplib_row_reduce
  match:
    input: '[num_tokens, hidden_size]，dtype 仅 bfloat16'
    output: '[num_tokens] 的逐行 max 或 sum'
    alignment: 'hidden_size 整除 ELTS_PER_LDG（bf16 下 16B/2B=8）时走向量核，否则走标量核'
  pending: []
  boundary: '这是单卡内按 token 行做的 max/sum reduction，不是跨 rank allreduce 集合通信；标量路径 launch 使用 blockDim=MAX_DIM=512，而不是前面计算的 min(MAX_DIM, hidden_size)。'
  semantics: '每个 block 负责一行：向量路径用 16B AlignedArrayI4 加载后在块内 BlockReduceMax/BlockReduceSum 归约；sum 路径以 float 累加再 __float2bfloat16 写回。'
  fields:
    WARP_SIZE: '32'
    MAX_DIM: '512'
    grid_dim: 'num_tokens'
  variants:
  - v-mcoplib-row-reduce
  evidence:
  - src-mcoplib-row
  - src-mcoplib-row-kernel
variants:
- id: v-custom-ar-vllm
  contract: contract-custom-allreduce
  repository: MetaX-MACA/vLLM-metax
  source_commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  code_path: csrc/libtorch_stable/custom_all_reduce.cu
  language: cpp
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    dtypes: [float32, float16, bfloat16]
    world_size: '偶数；kMaxCustomCollectiveRanks 上限（错误文案 >16）'
  selection:
    platform_gate: 'platform.use_custom_allreduce() 返回 False'
    buffer_mode: '_reg_buffer null 时要求输入已 IPC 注册，否则先 D2D memcpy'
  evidence:
  - src-custom-ar
  - src-vllm-platform
- id: v-custom-agrs-vllm
  contract: contract-all-gather-reduce-scatter
  repository: MetaX-MACA/vLLM-metax
  source_commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  code_path: csrc/libtorch_stable/custom_all_gather_reduce_scatter.cu
  language: cpp
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    allgather_world: [2, 4, 6, 8]
    mnnvl_world: [2, 4, 6, 8, 16]
  selection:
    alignment: 'allgather 按 CopyPack；reduce_scatter 每 shard 16B；mnnvl lamport 16B'
    maca_launch: 'PDL launch attr 被 USE_MACA 条件分支排除'
  evidence:
  - src-custom-agrs
- id: v-vllm-agrs-all2all
  contract: contract-moe-alltoall-agrs
  repository: MetaX-MACA/vLLM-metax
  source_commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  code_path: vllm_metax/distributed/device_communicators/all2all.py
  language: python
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    backend_names: [naive, allgather_reducescatter]
  selection:
    fused_unpack: 'USE_PRECOMPILED_KERNEL 且 weights fp32/ids int32/可选单 2D fp32 extra'
    env_switch: 'VLLM_METAX_OPTIMIZED_DP_ALL2ALL'
  evidence:
  - src-vllm-all2all
  - src-vllm-communicator
- id: v-deepep-buffer-runtime
  contract: contract-deepep-dispatch-combine
  repository: MetaX-MACA/DeepEP
  source_commit: 3885404ffb31a3d9cbd238aa1a366408881bb069
  code_path: deep_ep/buffer.py
  language: python
  backend: cuda
  applicability:
    platforms: [c500, c550, c600u]
    modes: 'intranode NVLink HT、internode RDMA HT、low-latency RDMA'
  selection:
    num_sms_default: 20
    low_latency_env: 'NVSHMEM_DISABLE_P2P=1, NVSHMEM_IB_ENABLE_IBGDA=1, QP_DEPTH=1024, CUMEM_GRANULARITY=2^29'
  evidence:
  - src-deepep-buffer
- id: v-deepep-cpp-buffer
  contract: contract-deepep-dispatch-combine
  repository: MetaX-MACA/DeepEP
  source_commit: 3885404ffb31a3d9cbd238aa1a366408881bb069
  code_path: csrc/deep_ep.cpp
  language: cpp
  backend: cuda
  applicability:
    alignment: 128
    fifo_slots: 32768
    workspace_bytes: 33554432
  selection:
    checks: 'num_nvl_bytes/num_rdma_bytes 128B 对齐；num_ranks<8 或 8 的倍数；IPC buffer 用 cudaIpcGetMemHandle/OpenMemHandle'
  evidence:
  - src-deepep-cpp
  - src-deepep-consts
- id: v-deepep-intranode
  contract: contract-deepep-dispatch-combine
  repository: MetaX-MACA/DeepEP
  source_commit: 3885404ffb31a3d9cbd238aa1a366408881bb069
  code_path: csrc/kernels/intranode.cu
  language: cuda
  backend: cuda
  applicability:
    ranks: [2, 4, 8]
    hidden: [2560, 5120, 7168]
  selection:
    channels: 'num_channels = num_sms / 2'
  evidence:
  - src-deepep-intranode
  - src-deepep-launch
- id: v-deepep-internode-ll
  contract: contract-deepep-dispatch-combine
  repository: MetaX-MACA/DeepEP
  source_commit: 3885404ffb31a3d9cbd238aa1a366408881bb069
  code_path: csrc/kernels/internode_ll.cu
  language: cuda
  backend: cuda
  applicability:
    low_latency: true
    fp8_cast: 'per-128-channel, margin 1e-4, amax 448'
  selection:
    send: 'nvshmemi_ibgda_put_nbi_warp（跨 rank）或 UNROLLED_WARP_COPY（本 rank）'
    message: 'dispatch msg = hidden + scales*4 + int4；layout [expert_local][rank][max_tokens][msg]'
  evidence:
  - src-deepep-internode-ll
  - src-deepep-config
- id: v-vllm-deepep-ht
  contract: contract-deepep-dispatch-combine
  repository: MetaX-MACA/vLLM-metax
  source_commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  code_path: vllm_metax/distributed/device_communicators/all2all.py
  language: python
  backend: maca
  applicability:
    backend_name: deepep_high_throughput
  selection:
    num_qps: 'internode 时 num_sms // 2，否则 1'
    buffer: 'num_nvl_bytes/num_rdma_bytes = VLLM_DEEPEP_BUFFER_SIZE_MB * 1 MiB'
    env: 'MXSHMEM_LIB_PATH 必填'
  evidence:
  - src-vllm-all2all
- id: v-vllm-deepep-ll
  contract: contract-deepep-dispatch-combine
  repository: MetaX-MACA/vLLM-metax
  source_commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  code_path: vllm_metax/distributed/device_communicators/all2all.py
  language: python
  backend: maca
  applicability:
    backend_name: deepep_low_latency
  selection:
    num_qps: 'num_local_experts'
    rdma_bytes: 'deep_ep.Buffer.get_low_latency_rdma_size_hint(...)'
    shared_handle: 'VLLM_METAX_DEEPEP_LL_BUFFER_MAX_TOKENS/EXPERTS + geometry 校验'
    disabled_opts: 'allow_nvlink_for_low_latency_mode 与 allow_mnnvl 被注释'
  evidence:
  - src-vllm-all2all
- id: v-mccl-p2p
  contract: contract-mccl-p2p
  repository: MetaX-MACA/mccl-nccl
  source_commit: 157bc6bb8bc7dd74fb560cd66932356e927e2834
  code_path: src/transport/p2p.cc
  language: cpp
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    p2p_types: [P2P_DIRECT, P2P_INTERMEDIATE, P2P_IPC, P2P_CUMEM]
  selection:
    ipc_alloc: 'MXCC 下用 mcDeviceMallocFinegrained；legacy IPC 用 mcIpcOpenMemHandle + LazyEnablePeerAccess'
    env: 'P2P_READ_ENABLE, P2P_DIRECT_DISABLE'
  evidence:
  - src-mccl-p2p
- id: v-mccl-topo
  contract: contract-mccl-p2p
  repository: MetaX-MACA/mccl-nccl
  source_commit: 157bc6bb8bc7dd74fb560cd66932356e927e2834
  code_path: src/graph/topo.cc
  language: cpp
  backend: maca
  applicability:
    link_types: ['MetaxLink', 'PCI', 'SYS', 'NET']
  selection:
    metaxlink: 'XML <metaxlink> 解析，按 LINK_NVL 连接，带宽 mcclTopoMetaxLinkSpeed(gpu.mxArch)'
  evidence:
  - src-mccl-topo
- id: v-mccl-paths
  contract: contract-mccl-p2p
  repository: MetaX-MACA/mccl-nccl
  source_commit: 157bc6bb8bc7dd74fb560cd66932356e927e2834
  code_path: src/graph/paths.cc
  language: cpp
  backend: maca
  applicability:
    flags: [MCCL_TOPO_METAXLINK_ALL, MCCL_TOPO_GDR_ALL]
  selection:
    nvl_channels: 'LINK_NVL 路径按 path->bw / metaxlink_speed 计算 channels'
  evidence:
  - src-mccl-paths
- id: v-mccl-tuning
  contract: contract-mccl-collective-dispatch
  repository: MetaX-MACA/mccl-nccl
  source_commit: 157bc6bb8bc7dd74fb560cd66932356e927e2834
  code_path: src/graph/tuning.cc
  language: cpp
  backend: maca
  applicability:
    protocols: [LL, LL128, Simple]
    algorithms: [Ring, Tree, CollnetDirect, CollnetChain, NVLS, NVLSTree]
  selection:
    ll128: '默认仅在 NVLink 类型与 compCap 70/80 条件满足时启用'
    time_model: 'lat*latCount + nBytes/(1000*bw) + tree correction + ring simple plateau'
  evidence:
  - src-mccl-tuning
- id: v-mccl-prims
  contract: contract-mccl-collective-dispatch
  repository: MetaX-MACA/mccl-nccl
  source_commit: 157bc6bb8bc7dd74fb560cd66932356e927e2834
  code_path: src/device/prims_ll.h
  language: cuda
  backend: maca
  applicability:
    protocol: LL
  selection:
    barrier: 'MXCC 下 nthreads != WARP_SIZE 走 barrier_by_group；send head 读取用 atomicAdd(...,0)'
  evidence:
  - src-mccl-prims
  - src-mccl-comm
- id: v-mcoplib-row-reduce
  contract: contract-mcoplib-row-reduce
  repository: MetaX-MACA/mcoplib
  source_commit: 39511c53f37e309128284b5fd0097cbe3ee721de
  code_path: op/all_reduce.cu
  language: cuda
  backend: maca
  applicability:
    platforms: [c500, c550, c600u]
    dtype: bfloat16
  selection:
    vec_path: 'hidden_size & (ELTS_PER_LDG - 1) == 0 时使用 16B 向量核'
    scalar_path: '否则使用标量核，launch blockDim=512'
  evidence:
  - src-mcoplib-row
  - src-mcoplib-row-kernel
claims:
- id: custom-allreduce-contract
  kind: code
  section: custom_allreduce：P2P IPC 契约、world 约束与启用边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-custom-ar
  - src-vllm-platform
  locator: vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:17-202
  note: init_custom_ar 要求 world_size 偶数、<=kMaxCustomCollectiveRanks（错误文案 >16 不支持）且 rank 合法；all_reduce 仅支持 float32/float16/bfloat16、inp/out 同 dtype 同 numel 且 weak contiguous；reg_buffer 为空时要求 inp 已是 IPC registered，否则先 D2D memcpy 到 reg_buffer；platform.use_custom_allreduce() 在 MACA 返回 False。
- id: custom-agrs-and-agent
  kind: code
  section: custom allgather/reduce_scatter 与 MoE AG-RS All-to-All
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-custom-agrs
  - src-vllm-all2all
  - src-vllm-communicator
  locator: vLLM-metax/csrc/libtorch_stable/custom_all_gather_reduce_scatter.cu:13-125
  note: allgather 要求 size_bytes 为 CopyPack 倍数且 world in (2,4,6,8)；mnnvl lamport 要求 16B 对齐且 world in (2,4,6,8,16)，MACA 分支不走 PDL launch attr；reduce_scatter 要求每 shard 字节为 16 倍数；MacaAgRsAll2AllManager 在 VLLM_METAX_OPTIMIZED_DP_ALL2ALL 下替换 naive/allgather_reducescatter 后端，fused_unpack 仅用于 precompiled kernel + fp32 weights/int32 ids/单个 2D fp32 extra，packed 布局 [weights K | ids K | scale S]。
- id: deepep-contract
  kind: code
  section: DeepEP：高吞吐与低延迟 Dispatch/Combine 契约
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-deepep-buffer
  - src-deepep-cpp
  - src-deepep-config
  - src-deepep-consts
  - src-deepep-launch
  - src-deepep-intranode
  - src-deepep-internode-ll
  - src-vllm-all2all
  locator: DeepEP/deep_ep/buffer.py:13-140
  note: DeepEP 支持 intranode NVLink HT、internode RDMA HT（禁用 AR）与 low-latency RDMA（支持 AR）；Buffer 默认 num_sms=20，nvl/rdma bytes 必须 128B 对齐，num_ranks<8 或 8 的倍数，rdma>0 需 num_ranks>8 或 low_latency；低延迟要求 num_qps_per_rank==local experts 且设置 NVSHMEM_DISABLE_P2P/IBGDA/QP_DEPTH=1024/CUMEM_GRANULARITY=2^29；HT kernel 支持 ranks 2/4/8、hidden 2560/5120/7168、bf16/fp32；vLLM-metax 适配层要求 MXSHMEM_LIB_PATH 且注释掉 allow_nvlink_for_low_latency_mode/allow_mnnvl。
- id: mccl-p2p-contract
  kind: code
  section: mccl-nccl：P2P 传输、IPC 共享缓冲与拓扑路径
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-mccl-p2p
  - src-mccl-topo
  - src-mccl-paths
  locator: mccl-nccl/src/transport/p2p.cc:116-315
  note: p2pCanConnect 在 MXCC 平台要求 hasFineGrain，拒绝跨 host/shmDev，经拓扑 p2p/net 检查与 mcDeviceCanAccessPeer；共享缓冲 cuMem 模式用 CUmem handle/fd，legacy 模式 MXCC 用 mcDeviceMallocFinegrained + mcIpcGetMemHandle，导入用 mcIpcOpenMemHandle(LazyEnablePeerAccess)；拓扑将 MetaxLink 映射 LINK_NVL 并按 mcclTopoMetaxLinkSpeed 算带宽，全部 MetaxLink 时置 MCCL_TOPO_METAXLINK_ALL 而不置 GDR_ALL；CUDA_IPC_MIN=2MiB。
- id: mccl-collective-tuning
  kind: code
  section: mccl-nccl：collective 算法/协议与载荷分界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-mccl-tuning
  - src-mccl-prims
  - src-mccl-comm
  locator: mccl-nccl/src/graph/tuning.cc:54-106
  note: baseLat/hwLat 表按 NVLINK/PCI/NET x LL/LL128/Simple 给延迟；LL128 默认只在 NVLink 类型与 compCap 70/80 条件满足时启用，否则禁用避免静默数据损坏；threadThresholds 默认 LL/LL128/Simple = 8/8/64 且 Ring/LL 乘 nRanks；mcclTopoGetAlgoTime 用 lat*latCount + nBytes/(1000*bw)，Tree 乘 23 档 correction，Ring Simple AllReduce 在多节点 nBytes/(channels*ranks)>=64 时 lat 乘 1.9/1.4；LL primitives 在 MXCC 下用 barrier_by_group 与 atomicAdd(...,0) 读 send head。
- id: mcoplib-row-reduce-boundary
  kind: code
  section: mcoplib row reduction 的命名边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-mcoplib-row
  - src-mcoplib-row-kernel
  locator: mcoplib/op/all_reduce.cu:98-165
  note: all_reduce.cu 实际是单卡内逐 token 行的 max/sum reduction，不是跨 rank allreduce；只支持 bfloat16 [num_tokens, hidden_size]，向量条件 hidden_size & (ELTS_PER_LDG-1)==0，sum 用 float 累加后转 bf16；标量路径 launch 忽略 block_dim 而固定用 MAX_DIM=512。
- id: boundaries
  kind: declaration
  section: 未决条件
  scope:
    platforms:
    - any
  evidence:
  - src-custom-ar
  - src-deepep-consts
  - src-vllm-all2all
  locator: vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:17-35
  note: custom_all_reduce.cuh 不在固定 vLLM-metax 快照中，kMaxCustomCollectiveRanks 与 CustomAllreduce 类实现不可核验；DeepEP 固定快照是上游 NVSHMEM/IBGDA/NVLink 代码，无 MACA 原生 kernel，vLLM-metax 适配层只是包装并要求外部 MXSHMEM。
gaps:
- 固定 vLLM-metax 快照缺少 custom_all_reduce.cuh，kMaxCustomCollectiveRanks 的具体数值仅能从错误文案推断为 16；CustomAllreduce 核心 kernel 不在快照内。
- 固定 DeepEP 快照依赖 nvshmem.h、mlx5dv.h 与 IBGDA 设备头，是上游 NVLink/RDMA 实现；本卡不证明它在 MACA 上可编译或已运行，vLLM-metax 仅提供要求 MXSHMEM_LIB_PATH 的适配壳。
- mccl-nccl tuning 表继承上游模型，本卡没有实测某载荷下 MACA 的真实算法切换点；只能确认公式、表格与 LL128 启用条件。
- mcoplib/op/all_reduce.cu 与集合通信无关，引用时不能混用为跨 rank allreduce 的实现证据。
- 本卡未做硬件测试或性能测量；platforms 仅表示这些源码在对应平台快照中存在。
---

## custom_allreduce：P2P IPC 契约、world 约束与启用边界

### Host 初始化与张量契约

`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu` 提供自定义 P2P allreduce 的 host 入口（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:17-35`）：

- `init_custom_ar(fake_ipc_ptrs, rank_data, rank, fully_connected)`：`world_size = fake_ipc_ptrs.size()`，若 `world_size > vllm::kMaxCustomCollectiveRanks` 抛 `world size > 16 is not supported`；若 `world_size % 2 != 0` 抛 `Odd num gpus is not supported for now`；若 rank 越界抛异常。随后把 fake IPC 指针转换为 `vllm::Signal*` 并构造 `CustomAllreduce`（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:17-35`）。

**注**：`custom_all_reduce.cuh` 不在固定快照中，`kMaxCustomCollectiveRanks` 的真实定义只能从错误文案反推为 16（见 `gaps`）。

### all_reduce 的输入输出契约

`all_reduce(_fa, inp, out, _reg_buffer, reg_buffer_sz_bytes)`（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:63-116`）：

- 注释明确 out-of-place：`inp` 与 `out` 必须同 dtype、同 numel，且均满足 `_is_weak_contiguous`（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:63-81`）。
- `_is_weak_contiguous` 的定义允许 `t.is_contiguous()`，或允许“底层 storage 从 offset 到末尾恰好覆盖 numel 字节”的视图（例如首维切片、permute），但拒绝 `expand`、中间切片等（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:37-61`）。
- **IPC 注册要求**：若 `_reg_buffer` 非空，要求 `input_size <= reg_buffer_sz_bytes`，并用 `cudaMemcpyAsync(..., cudaMemcpyDeviceToDevice, stream)` 先把 `inp` 拷入 `reg_buffer`；若为空，注释明确假设 `inp.data_ptr()` 已经是 IPC-registered（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:63-90`）。
- 支持 dtype：`float`、`half`，以及 `__CUDA_ARCH__ >= 800 || !defined(__CUDA_ARCH__)` 条件编译下的 `nv_bfloat16`；其他类型抛 `custom allreduce only supports float32, float16 and bfloat16`（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:91-115`）。
- 分派到 `fa->allreduce<...>(stream, reg_buffer, out, out.numel())`（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:91-110`）。

### 辅助接口与 IPC 缓冲管理

- `dispose` 释放对象；`meta_size()` 返回 `sizeof(vllm::Signal)`；`register_buffer` 要求 `fake_ipc_ptrs.size() == fa->world_size_` 后调用 `fa->register_buffer(ipc_ptrs)`（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:118-132`）。
- 图捕获：`get_graph_buffer_ipc_meta` 返回 handle 字节与 offsets；`register_graph_buffers` 按 handle 列表注册 `fa->register_graph_buffers`（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:134-155`）。
- 共享缓冲：`allocate_shared_buffer_and_handle(size)` 在 relaxed capture mode 下 `cudaMalloc` + `cudaMemsetAsync(0)` + `cudaStreamSynchronize`，用 `cudaIpcGetMemHandle` 生成 handle 返回；`open_mem_handle` 以 `cudaIpcOpenMemHandle(..., cudaIpcMemLazyEnablePeerAccess)` 打开；`free_shared_buffer` 调 `cudaFree`（`vLLM-metax/csrc/libtorch_stable/custom_all_reduce.cu:157-202`）。

### 平台启用边界

`vLLM-metax/vllm_metax/platform.py` 中 `use_custom_allreduce()` 直接返回 `False`（`vLLM-metax/vllm_metax/platform.py:612-614`）。因此固定快照里虽然存在 custom_all_reduce 的 csrc 与绑定，但 MACA 平台默认不走该路径；启用前必须确认实际调用方与平台配置，而不是仅凭 csrc 存在推断“已启用”。

## custom allgather/reduce_scatter 与 MoE AG-RS All-to-All

### custom allgather / reduce_scatter

`custom_all_gather_reduce_scatter.cu` 实现同一 `CustomAllreduce` 类型的集合操作（`vLLM-metax/csrc/libtorch_stable/custom_all_gather_reduce_scatter.cu:13-125`）：

- **allgather**：要求 `size_bytes % sizeof(CopyPack) == 0`，否则抛异常；`size_per_rank = size_bytes / sizeof(CopyPack)`，`total_size = size_per_rank * world_size_`；`blocks = min(block_limit, (total_size + threads - 1) / threads)`；`world_size_` 只实例化 2/4/6/8，其他抛 `only supports num gpus in (2,4,6,8)`（`vLLM-metax/csrc/libtorch_stable/custom_all_gather_reduce_scatter.cu:13-42`）。
- **MNNVL Lamport allgather**：要求 `size_bytes` 与 `stage_size_bytes` 均为 16B 的倍数（按 `packed_t<T>::P` 大小），`world_size_` 支持 2/4/6/8/16；PDL 的 `cudaLaunchAttributeProgrammaticStreamSerialization` 仅在非 MACA 且 `CUDA_VERSION >= 12000` 的条件编译分支启用，MACA 走普通 `<<<>>>` launch（`vLLM-metax/csrc/libtorch_stable/custom_all_gather_reduce_scatter.cu:44-101`）。
- **reduce_scatter**：要求 `size % (packed_size * world_size_) == 0`，错误文案说明“each output shard byte size to be a multiple of 16”；`size_per_rank = size / packed_size / world_size_`；world_size 支持 2/4/6/8（`vLLM-metax/csrc/libtorch_stable/custom_all_gather_reduce_scatter.cu:103-125`）。
- 所有操作都通过 `buffers_.at(input)` 取注册缓冲指针，因此前提是输入缓冲区此前已由 custom allreduce 的缓冲管理登记（`vLLM-metax/csrc/libtorch_stable/custom_all_gather_reduce_scatter.cu:20-21`；`vLLM-metax/csrc/libtorch_stable/custom_all_gather_reduce_scatter.cu:112-113`）。

### MacaAgRsAll2AllManager

`vllm_metax/distributed/device_communicators/all2all.py` 定义 `MacaAgRsAll2AllManager`（`vLLM-metax/vllm_metax/distributed/device_communicators/all2all.py:20-166`）：

- `dispatch_router_logits`：把 `hidden_states`、`router_logits` 与可选 `extra_tensors` 放入列表，调用 `dist_group.all_gatherv(tensors_to_gather, dim=0, sizes=sizes)`；断言 `sizes[dist_group.rank_in_group] == hidden_states.shape[0]`（`vLLM-metax/vllm_metax/distributed/device_communicators/all2all.py:26-53`）。
- `_pack`：`topk_ids.to(torch.float32)`，若 `extra_tensors` 恰好 1 个则 `cat([topk_weights, topk_id_float, extra_tensors[0]], dim=1)`，否则 `cat([topk_weights, topk_id_float], dim=1)`；函数用 `@torch.compile(dynamic=True, ...)`（`vLLM-metax/vllm_metax/distributed/device_communicators/all2all.py:55-68`）。
- `_unpack`：把 gathered 第二张量按 `n = packed.shape[1] - 2*topk` 拆分，分配 `topk_weights` fp32、`topk_ids` int32、`scale` fp32，调用 `torch.ops._C.fused_unpack(packed, topk, n, topk_weights, topk_ids, scale)`；`extra_tensors` 为 None 时返回 `(hidden_states, topk_weights, topk_ids)`，恰 1 个时返回 `[scale]`，否则返回原始 `gathered_tensors[2:]`（`vLLM-metax/vllm_metax/distributed/device_communicators/all2all.py:70-96`）。
- `dispatch`：只有 `mx_envs.USE_PRECOMPILED_KERNEL` 为真、`topk_weights.dtype == float32`、`topk_ids.dtype == int32`，且额外张量（若有）恰 1 个、2D、fp32 时才走 `_pack + all_gatherv + _unpack` 融合路径；否则回退 `super().dispatch(...)` 通用 collective（`vLLM-metax/vllm_metax/distributed/device_communicators/all2all.py:98-163`）。注释明确 `fused_unpack` 只写 FP32 weights/scales 与 INT32 IDs（`vLLM-metax/vllm_metax/distributed/device_communicators/all2all.py:119-122`）。

通信器选择：`MacaCommunicator.__init__` 在 `use_all2all` 时按 env 与 backend 替换 manager——`VLLM_METAX_OPTIMIZED_DP_ALL2ALL` 且 backend 为 `naive`/`allgather_reducescatter` 用 `MacaAgRsAll2AllManager`；`deepep_high_throughput` 用 `MacaDeepEPHTAll2AllManager`；`deepep_low_latency` 用 `MacaDeepEPLLAll2AllManager`（`vLLM-metax/vllm_metax/distributed/device_communicators/cuda_communicator.py:49-84`）。`all_gather` 在 MACA 上直接回退到基类实现，注释标注“workaround for the issue of multi node inference hanging”（`vLLM-metax/vllm_metax/distributed/device_communicators/cuda_communicator.py:105-109`）。

## DeepEP：高吞吐与低延迟 Dispatch/Combine 契约

### Buffer 模式与配置检查

`DeepEP/deep_ep/buffer.py` 文档列出三种模式（`DeepEP/deep_ep/buffer.py:13-28`）：

1. 高吞吐 intranode all-to-all（dispatch/combine，使用 NVLink）；
2. 高吞吐 internode all-to-all（使用 RDMA，**不支持 AR**）；
3. 低延迟 all-to-all（使用 RDMA，**支持 AR**）。

`Buffer.__init__` 与同步流程（`DeepEP/deep_ep/buffer.py:30-95`）：

- 类属性 `num_sms: int = 20`；`num_qps_per_rank` 在低延迟模式必须等于 local experts 数量（`DeepEP/deep_ep/buffer.py:30-45`）。
- 同步 device IDs、IPC handles；当 `get_num_rdma_ranks() > 1` 或 `low_latency_mode` 时同步 NVSHMEM unique ID（`DeepEP/deep_ep/buffer.py:57-95`）。
- 低延迟模式设置环境：`NVSHMEM_DISABLE_P2P=1`、`NVSHMEM_IB_ENABLE_IBGDA=1`、`NVSHMEM_IBGDA_NIC_HANDLER=gpu`、`NVSHMEM_IBGDA_NUM_RC_PER_PE=num_qps_per_rank`、`NVSHMEM_QP_DEPTH=1024`（注释：确保 QP 深度大于在途 WR 以跳过 WQ slot 检查）、`NVSHMEM_CUMEM_GRANULARITY=2**29`（注释：NVSHMEM 初始化至少需要 256 MiB）（`DeepEP/deep_ep/buffer.py:69-83`）。
- 统一设置 `NVSHMEM_IB_ENABLE_RELAXED_ORDERING=0`，注释说明避免乱序消息；并注释“确保普通 kernel 运行时 AR 关闭，因为代码无法验证 AR 状态”（`DeepEP/deep_ep/buffer.py:82-86`）。
- `set_num_sms(new_num_sms)` 要求 `new_num_sms % 2 == 0`（`DeepEP/deep_ep/buffer.py:97-107`）。

C++ 侧构造约束（`DeepEP/csrc/deep_ep.cpp:16-79`）：

- `num_nvl_bytes` 与 `num_rdma_bytes` 必须是 `NUM_BUFFER_ALIGNMENT_BYTES`（128）的倍数；`num_rdma_bytes` 在非 low-latency 模式不能超过 int 上限（`DeepEP/csrc/deep_ep.cpp:26-28`）。
- `0 <= rank < num_ranks`，且 `num_ranks <= NUM_MAX_NVL_PEERS * NUM_MAX_RDMA_PEERS`（或 low-latency）；`num_ranks < 8` 或 `num_ranks % 8 == 0`；`num_rdma_bytes > 0` 时要求 `num_ranks > 8` 或 low-latency（`DeepEP/csrc/deep_ep.cpp:29-32`）。
- rank 拆分：`rdma_rank = rank / 8`、`nvl_rank = rank % 8`、`num_rdma_ranks = max(1, num_ranks/8)`、`num_nvl_ranks = min(num_ranks, 8)`（`DeepEP/csrc/deep_ep.cpp:34-37`）。
- 分配：local IPC buffer 带 task FIFO 与 GPU pointers，`cudaIpcGetMemHandle` 导出；32 MiB `workspace`；host-mapped `moe_recv_counter`、`moe_recv_expert_counter`（最多 1024 local experts）与 `moe_recv_rdma_counter`（`DeepEP/csrc/deep_ep.cpp:43-78`）。
- 固定常量：`NUM_MAX_NVL_PEERS=8`、`NUM_MAX_RDMA_PEERS=20`、`NUM_MAX_FIFO_SLOTS=32768`、`NUM_WORKSPACE_BYTES=32 MiB`、`NUM_MAX_LOCAL_EXPERTS=1024`、`NUM_BUFFER_ALIGNMENT_BYTES=128`；超时 100s/200G cycles，等待 500ns（`DeepEP/csrc/deep_ep.cpp:1-60`；`DeepEP/csrc/kernels/configs.cuh:1-13`）。

### 正常高吞吐路径

- `Config` 包含 `num_sms`、nvl/rdma 的 chunked send/recv token 上限；构造断言 `send < recv` 且 rdma recv 对齐到 send 的倍数（`DeepEP/csrc/config.hpp:18-39`）。
- `get_nvl_buffer_size_hint` 以 `num_channels = num_sms / 2`、`num_nvl_ranks`、`2*num_rdma_ranks+3` 张量、`num_max_nvl_chunked_recv_tokens`、`hidden_bytes`、source meta、topk int64/float 与 scales float 计算，最后 128B 对齐；`get_rdma_buffer_size_hint` 在 `num_ranks <= 8` 时返回 0，否则按 `num_rdma_ranks = num_ranks/8` 与 `num_channels = num_sms/2` 计算（`DeepEP/csrc/config.hpp:41-87`）。
- `launch.cuh`：`SETUP_LAUNCH_CONFIG` 设置 `cudaLaunchAttributeCooperative`；`SWITCH_RANKS` 仅 2/4/8；`SWITCH_RDMA_RANKS` 仅 2/3/4/8/16/18/20；`SWITCH_TYPES` 仅 bf16/float；`SWITCH_HIDDEN` 仅 2560/5120/7168（`DeepEP/csrc/kernels/launch.cuh:5-60`）。
- `notify_dispatch`：`kNumThreads = 128`，断言 `num_experts % num_ranks == 0` 且每 rank expert 数与 ranks 均 `<= kNumThreads`；grid 为 `1 + num_ranks`（`DeepEP/csrc/kernels/intranode.cu:115-137`）。kernel 里 sm_id 0 做 barrier、per-rank/per-expert 计数、前缀和与 `expert_alignment` 向上取整，其余 sm 按 channel 统计每 dst rank 的 token 数并做 channel 前缀和（`DeepEP/csrc/kernels/intranode.cu:11-113`）。

### 低延迟路径

`internode_ll.cu`（`DeepEP/csrc/kernels/internode_ll.cu:8-165`）：

- `clean_low_latency_buffer` 在清理前后各调用一次 `nvshmemx_barrier_all_block()`（`DeepEP/csrc/kernels/internode_ll.cu:10-37`）。
- 低延迟 dispatch kernel 按 `phases` 位区分 SEND/RECV；发送部分把 warp 分为“FP8 cast + 发送 top-k token”的前 `num_warps - 1` 个 warp 与最后一个负责读 `topk_idx`/计数的 warp；token 循环为 persistent：`for (token_idx = sm_id; token_idx < num_tokens; token_idx += num_sms)`（`DeepEP/csrc/kernels/internode_ll.cu:39-90`）。
- FP8 cast：每 `kNumPerChannels = 128` 通道一组，`kFP8Margin = 1e-4`、`kFP8Amax = 448`；半 warp 归约 amax 后 `scale = 448 / amax`、`scale_inv = amax / 448`，用 `__nv_cvt_float2_to_fp8x2(..., __NV_SATFINITE, __NV_E4M3)` 打包（`DeepEP/csrc/kernels/internode_ll.cu:60-128`）。
- 消息布局：`num_bytes_per_msg = kHidden + num_scales * sizeof(float) + sizeof(int4)`；接收地址按 `[dst_expert_local][rank][max_tokens][msg]` 排列，`slot_idx` 由 `atomicAdd(atomic_counter_per_expert + dst_expert_idx, 1)` 取得；跨 rank 用 `nvshmemi_ibgda_put_nbi_warp`，本 rank 用 `UNROLLED_WARP_COPY(8, ...)`；随后 `atomic_add_release_global(atomic_finish_counter_per_expert + ...)` 增加完成计数（`DeepEP/csrc/kernels/internode_ll.cu:131-154`）。
- 最后一个 warp 在 `sm_id == 0` 时断言 `ibgda_get_state()->num_rc_per_pe == num_local_experts` 并清理 `next_clean`（`DeepEP/csrc/kernels/internode_ll.cu:156-165`）。
- `LowLatencyLayout` 说明 dispatch/combine 使用 2 份奇偶对称的 send/recv/signaling 缓冲；dispatch 消息 `hidden + scales*4 + int4`，combine 消息 `int4 + hidden*bf16`；`get_low_latency_rdma_size_hint` 返回按 128B 向上对齐的总字节（`DeepEP/csrc/config.hpp:117-175`）。

### Python API 与 vLLM-metax 适配

- `Buffer.dispatch` 的文档规定：`x` 为 bf16 `[num_tokens, hidden]`，或元组 `(float8_e4m3fn [num_tokens, hidden], float scales [num_tokens, hidden//128])`；`topk_idx` 为 int64 `[num_tokens, num_topk]`（`-1` 表示未选）；`topk_weights` 为 float `[num_tokens, num_topk]`；intranode 要求所有 rank 通过 NVLink 可见，internode 要求节点内 NVLink 可见且同 GPU index 通过 RDMA 可见，**AR 必须关闭**；返回 `recv_x`、`recv_topk_idx`、`recv_topk_weights`、每 local expert 接收计数（对齐 `expert_alignment`）、handle 与 event（`DeepEP/deep_ep/buffer.py:239-283`）。
- `Buffer.combine` 文档：`x` 为 bf16 `[num_tokens, hidden]`，必须提供 dispatch 返回的 handle，`topk_weights` 可选；combine 是**不带权重的加法归约**（`addition without weights`），internode 同样要求 AR 关闭（`DeepEP/deep_ep/buffer.py:313-356`）。
- `get_dispatch_config`：`num_ranks <= 8` 返回 `Config(num_sms, 6, 256, 6, 128)`；internode 支持 16/24/32/64/128/144/160 的固定配置表；`get_combine_config` 同理（`DeepEP/deep_ep/buffer.py:153-207`）。
- vLLM-metax `MacaDeepEPHTAll2AllManager`：要求 `MXSHMEM_LIB_PATH` 非空；`num_nvl_bytes = VLLM_DEEPEP_BUFFER_SIZE_MB * 1 MiB`；internode 且未强制 intra-node 时 `num_rdma_bytes` 同样按 MB 分配、`num_qps_per_rank = num_sms // 2`，否则 `num_rdma_bytes=0`、`num_qps_per_rank=1`；`low_latency_mode=False`；`explicitly_destroy=True` 被注释（不支持），destroy 仅清 handle cache（`vLLM-metax/vllm_metax/distributed/device_communicators/all2all.py:169-213`）。
- vLLM-metax `MacaDeepEPLLAll2AllManager`：可共享 LL handle，按 `VLLM_METAX_DEEPEP_LL_BUFFER_MAX_TOKENS` / `VLLM_METAX_DEEPEP_LL_BUFFER_MAX_EXPERTS` 分配并校验 geometry（rank 列表、设备、hidden、ranks、expert_capacity）；`num_nvl_bytes` 按 MB 配置、`num_qps_per_rank = num_local_experts`、`num_rdma_bytes = deep_ep.Buffer.get_low_latency_rdma_size_hint(...)`、`low_latency_mode=True`；`allow_nvlink_for_low_latency_mode=True` 与 `allow_mnnvl=...` 两行被注释（`vLLM-metax/vllm_metax/distributed/device_communicators/all2all.py:216-367`）。

**重要边界**：固定 `DeepEP` 快照的 `configs.cuh` 直接包含 `nvshmem.h`、`nvshmemx.h`、`infiniband/mlx5dv.h`、NVSHMEM IBGDA 设备头（`DeepEP/csrc/kernels/configs.cuh:43-50`），说明该快照是上游 NVSHMEM/IBGDA/NVLink 内核实现；固定快照没有 MACA 原生 DeepEP kernel，vLLM-metax 只能通过 `MXSHMEM_LIB_PATH` 适配壳接入，且禁用了部分 NVLink/MNNVL 低延迟选项。引用 DeepEP 性能结论时必须标注该边界。

## mccl-nccl：P2P 传输、IPC 共享缓冲与拓扑路径

### 连接判定与 IPC 缓冲

`mccl-nccl/src/transport/p2p.cc`（`mccl-nccl/src/transport/p2p.cc:116-315`）：

- P2P 类型：`P2P_DIRECT`、`P2P_INTERMEDIATE`、`P2P_IPC`、`P2P_CUMEM`（`mccl-nccl/src/transport/p2p.cc:17-17`）。
- `p2pCanConnect` 顺序检查（`mccl-nccl/src/transport/p2p.cc:116-214`）：
  1. MXCC 平台宏下，双方 `hasFineGrain` 任一为假即返回不可连接（`mccl-nccl/src/transport/p2p.cc:119-123`）。
  2. 跨 host 先检查 fabric 与 MNNVL；不同 host 或不同 `shmDev` 直接返回 0（`mccl-nccl/src/transport/p2p.cc:125-141`）。
  3. `mcclTopoCheckP2p` 查拓扑；若存在中间 rank 且启用 memcpy 则禁用 P2P（`mccl-nccl/src/transport/p2p.cc:143-150`）。
  4. `mcclTopoCheckNet` 认为网络更优时返回 0（`mccl-nccl/src/transport/p2p.cc:152-158`）。
  5. 转换 busId 为本地设备号后调用 `mcDeviceCanAccessPeer(&p2p, cudaDev1, cudaDev2)`；失败或 `p2p == 0` 返回 0（`mccl-nccl/src/transport/p2p.cc:160-213`）。
  6. 非 MXCC 分支还有 legacy IPC 能力探测（`mccl-nccl/src/transport/p2p.cc:183-205`）。
- 共享缓冲（`mccl-nccl/src/transport/p2p.cc:223-312`）：
  - cuMem 路径：`mcclCuMemAlloc` 后按 handle 类型导出 `cuMemExportToShareableHandle`；导入时 `cuMemImportFromShareableHandle` + `cuMemAddressReserve` + `cuMemMap` + `cuMemSetAccess`（`mccl-nccl/src/transport/p2p.cc:224-241`；`mccl-nccl/src/transport/p2p.cc:266-300`）。
  - legacy 路径：MXCC 且非混合构建下用 `mcclCudaCalloc(..., mcDeviceMallocFinegrained)` 分配并 `mcIpcGetMemHandle`；其他平台用普通 `mcclCudaCalloc` 与 `mcIpcGetMemHandle`；导入统一 `mcIpcOpenMemHandle(..., mcIpcMemLazyEnablePeerAccess)`（`mccl-nccl/src/transport/p2p.cc:241-256`；`mccl-nccl/src/transport/p2p.cc:304-307`）。
- 环境变量：`P2P_READ_ENABLE`（非零时 P2P 使用 read 而非 write）、`P2P_DIRECT_DISABLE`（`mccl-nccl/src/transport/p2p.cc:314-316`）；`NCCL_P2P_USE_CUDA_MEMCPY` 控制 CE memcpy 支持（`mccl-nccl/src/transport/p2p.cc:111-114`）。
- `CUDA_IPC_MIN = 2097152UL`（2 MiB）作为 legacy IPC 探测最小分配（`mccl-nccl/src/include/comm.h:35-38`）。

### 拓扑：MetaxLink 与路径

- `topoLinkTypeStr`/`topoPathTypeStr` 在 MXCC 平台宏下把第二项命名为 `MetaxLink`（非 MACA 为 `NVL`）（`mccl-nccl/src/graph/topo.cc:24-31`）。
- `mcclTopoAddMetaxLink` 解析 XML `<metaxlink>`，按 `tclass` 找目标 GPU/CPU/NVS，带宽用 `mcclTopoMetaxLinkSpeed(gpu->gpu.mxArch)`，并以 `LINK_NVL` 连接（GPU↔GPU 双向）（`mccl-nccl/src/graph/topo.cc:579-629`）。系统解析时 MXCC 调 `mcclTopoAddMetaxLink`，其他平台调 NVLinks（`mccl-nccl/src/graph/topo.cc:715-725`）。
- GDR 支持判断为 `(props.ptrSupport & NCCL_PTR_CUDA) || (comm->dmaBufSupport && (props.ptrSupport & NCCL_PTR_DMABUF))`（`mccl-nccl/src/graph/topo.cc:842-844`）。
- 路径检测（`mccl-nccl/src/graph/paths.cc:794-819`）：遍历所有 GPU 对，用 `mcclTopoGetLinkType` 判断是否全部由 MetaxLink 连接；若是则置 `MCCL_TOPO_METAXLINK_ALL`；GDR 在所有 GPU 可用且 `!allMetaxLink` 时才置 `MCCL_TOPO_GDR_ALL`（`mccl-nccl/src/graph/paths.cc:794-819`）。
- 通道数：本地 rank 若路径类型为 `PATH_NVL`，`nvlBw = mcclTopoMetaxLinkSpeed(mxArch)`，`nChannels = 2 * max(1, (int)(path->bw / nvlBw))`；否则 `nChannels = 2`（`mccl-nccl/src/graph/paths.cc:855-862`）。MNNVL 路径同理用 `mcclTopoNVLinkBw`（`mccl-nccl/src/graph/paths.cc:863-867`）。

## mccl-nccl：collective 算法/协议与载荷分界

### 延迟与带宽表

`mccl-nccl/src/graph/tuning.cc` 的注释写明单位为 latency us、bandwidth GB/s（`mccl-nccl/src/graph/tuning.cc:54-106`）：

- `baseLat`：Tree LL 6.8、Tree LL128 14.0；Ring LL 6.6、Ring LL128 14.0、Ring Simple 8.4（其他算法为 0）（`mccl-nccl/src/graph/tuning.cc:56-59`）。
- `hwLat[NVLINK][Ring]`：LL 0.6、LL128 1.9、Simple 3.4；`hwLat[PCI][Ring]`：LL 1.0、LL128 2.5、Simple 5.7；`hwLat[NET][Ring]`：LL 2.7、LL128 4.0、Simple 14.0（`mccl-nccl/src/graph/tuning.cc:61-78`）。
- `treeCorrectionFactor` 提供 64B 到 256MB 的 23 个幂次档位修正因子（`mccl-nccl/src/graph/tuning.cc:412-418`）。

### 协议启用与线程阈值

- `protoEnable = {1, 2, 1}`、`algoEnable = {1,1,1,1,1,1}`；`NCCL_PROTO`、`NCCL_ALGO` 环境变量可覆盖（`mccl-nccl/src/graph/tuning.cc:269-283`）。
- `LL128`（`pEnable == 2`）默认启用条件：`pEnable &= (typeInter <= PATH_PXB || (minCompCap >= 90 && typeInter <= PATH_PXN))`，`pEnable &= (typeIntra <= PATH_NVB)`，`pEnable &= (minCompCap == maxCompCap)`，并且 compCap 只能是 70 或 80；其他情况清零。注释明确“其他情况未测试且可能导致静默数据损坏”（`mccl-nccl/src/graph/tuning.cc:306-322`）。
- `NVLS_TREE` 在单节点或 MNNVL 时禁用；CollNet 在不支持时禁用（`mccl-nccl/src/graph/tuning.cc:285-304`）。
- 线程阈值默认：LL / LL128 / Simple 分别为 8 / 8 / 64（`mccl-nccl/src/include/comm.h:39-42`）；`Ring[LL]` 乘 `nRanks`；Collnet Direct/Chain Simple 为 512；`NCCL_THREAD_THRESHOLDS` 可覆盖（`mccl-nccl/src/graph/tuning.cc:377-408`）。
- 每线程 work 的 maxThreads 由 `NCCL_NTHREADS`/`NCCL_LL128_NTHREADS` 与协议上限决定（`mccl-nccl/src/graph/tuning.cc:120-133`）。

### 载荷分界模型

`mcclTopoGetAlgoTime` 给出调度时间模型（`mccl-nccl/src/graph/tuning.cc:420-447`）：

```text
time = lat * latCount + nBytes / (1000 * bw)
```

- Tree 算法在 `log2(nBytes>>6) < 23` 时乘 `treeCorrectionFactor[protocol][logSize]`（`mccl-nccl/src/graph/tuning.cc:436-437`）。
- 若 `nChannels != 0`，`bw = bw / comm->nChannels * nChannels`（按实际通道缩放）（`mccl-nccl/src/graph/tuning.cc:438-438`）。
- Ring + Simple + AllReduce 且非 MNNVL、多节点、`nBytes/(channels*ranks) >= 64` 时，`lat *= minCompCap < 80 ? 1.9 : 1.4`，注释为“Ring 的 plateau effect”（`mccl-nccl/src/graph/tuning.cc:439-442`）。
- `latCount`：Ring 使用 `numPipeOps`，其他算法用 `DIVUP(numPipeOps, NCCL_MAX_WORK_ELEMENTS)`（`mccl-nccl/src/graph/tuning.cc:443-445`）。
- 协议带宽修正包含：Ring LL 乘 1/4（多节点/AllReduce/Reduce）或 1/3 并受 `llMaxBw` 限制；Ring LL128 乘 0.7（ppn<2）或 0.92；Tree LL 乘 1/3.8；Tree LL128 单节点乘 7/9、多节点 120/128（`mccl-nccl/src/graph/tuning.cc:180-186`）。

结论：**没有单一固定字节阈值**；算法与协议的边界由 `baseLat/hwLat`、拓扑带宽表、通道数、节点数、`nBytes` 与修正因子共同计算。上表说明：小载荷更偏向低延迟的 LL、LL128（其启用受限），大载荷偏向 Simple 与 Ring/Tree 的带宽项；但精确切换点应通过 `mcclGetEnv("NCCL_ALGO")`/`NCCL_PROTO` 覆盖或 profiler 验证，不能从本卡抄一个常数。

### LL primitives 的低延迟细节

`prims_ll.h` 的 LL 原语（`mccl-nccl/src/device/prims_ll.h:13-130`）：

- MXCC 平台宏下若 `nthreads != WARP_SIZE` 则走 `barrier_by_group()`，否则用 PTX `bar.sync`（`mccl-nccl/src/device/prims_ll.h:71-78`）。
- `waitSend` 在 `sendConnHeadPtr` 存在时循环等待 `sendConnHeadCache + NCCL_STEPS < sendConnHead + 1`；MXCC 下用 `atomicAdd((unsigned long long*)sendConnHeadPtr, 0)` 做 atomic read，其他平台直接读（`mccl-nccl/src/device/prims_ll.h:91-115`）。
- `LL128` 的 slice 几何：`WireWordPerSlice = WARP_SIZE * NCCL_LL128_SHMEM_ELEMS_PER_THREAD`，`DataEltPerSlice = (WireWordPerSlice - WireWordPerSlice/NCCL_LL128_LINEELEMS) * (sizeof(uint64_t)/sizeof(T))`（`mccl-nccl/src/device/prims_ll128.h:341-342`）。

## mcoplib row reduction 的命名边界

`mcoplib/op/all_reduce.cu` 的函数名虽然是 `all_reduce_max`/`all_reduce_sum`，但它是**单卡内按 token 行的归约**，不是跨 rank 集合通信（`mcoplib/op/all_reduce.cu:1-165`）：

- 输入/输出：`input [num_tokens, hidden_size]`、`output [num_tokens]`，仅支持 `bfloat16`，其他 dtype `TORCH_CHECK` 拒绝（`mcoplib/op/all_reduce.cu:135-166`）。
- 向量路径：当 `(hidden_size & (ELTS_PER_LDG - 1)) == 0` 时，`WARP_SIZE=32`、`BYTES_PER_LDG=16`、`ELTS_PER_LDG = 16/sizeof(T)`（bf16 为 8）；`num_vec = ceil(hidden_size / ELTS_PER_LDG)`；`block_dim = min(MAX_DIM, num_vec)`，`MAX_DIM=512`，`grid_dim = num_tokens`（`mcoplib/op/all_reduce.cu:98-114`）。
- max 向量核：每线程用 `AlignedArrayI4<T, ELTS_PER_LDG>` 批量加载并维护局部 max，最后 `BlockReduceMax` 写回 `output[blockIdx.x]`（`mcoplib/op/all_reduce.cu:11-34`）。
- sum 向量核：读入 bf16 后转 float 累加到 `val_f`，`BlockReduceSum<float>` 后 `__float2bfloat16` 写回（`mcoplib/op/all_reduce.cu:36-60`）。
- 标量路径：max/sum 同样按 `threadIdx.x` 跨步遍历 hidden 后块归约（`mcoplib/op/all_reduce.cu:62-96`）。注意标量 launch 中虽然计算了 `block_dim = min(MAX_DIM, hidden_size)`，实际启动使用 `MAX_DIM`（`mcoplib/op/all_reduce.cu:130-132`）。
- 块归约实现于 `mcoplib/kernel/all_reduce_kernel.cuh`：`REDUCE_WARP_SIZE = 32`，`WarpReduceMax/Sum` 用 `__shfl_down_sync`，`WarpAllReduce*` 用 `__shfl_xor_sync`，`BlockReduce*` 以 `smem[32]` 汇总各 warp（`mcoplib/kernel/all_reduce_kernel.cuh:1-162`）。

## 未决条件

- **custom_allreduce 核心头缺失**：固定 vLLM-metax 快照没有 `custom_all_reduce.cuh`，`CustomAllreduce` 类、`kMaxCustomCollectiveRanks` 定义与 kernel 都不可核验；且 `platform.use_custom_allreduce()` 在 MACA 返回 False，不能仅凭 csrc 存在推断可使用。
- **DeepEP 非 MACA 原生**：固定 DeepEP 快照是上游 NVSHMEM/IBGDA/NVLink 代码，依赖 `nvshmem.h`/`mlx5dv.h`；没有 MACA 原生 kernel。vLLM-metax 适配层只是要求 `MXSHMEM_LIB_PATH` 的包装，且禁用了部分低延迟选项，本卡未验证其在 MACA 上的可运行性。
- **mccl-nccl 阈值非实测**：`mcclTopoGetAlgoTime` 是上游解析模型；LINK_NVL 映射 MetaxLink 与 `mcclTopoMetaxLinkSpeed` 的具体数值随架构表变化，本卡未做某载荷下的实测切换点。
- **命名误用风险**：`mcoplib/op/all_reduce.cu` 仅做行内 max/sum，不应作为跨 rank allreduce 的实现引用。
- 关联阅读：`../optimizations/mcoplib-custom-p2p-collectives-and-af-disagg-kernels.md`、`../optimizations/maca-gather-scatter-paged-kv-moe-ep-overlap.md`、`../operators/moe.md`。
