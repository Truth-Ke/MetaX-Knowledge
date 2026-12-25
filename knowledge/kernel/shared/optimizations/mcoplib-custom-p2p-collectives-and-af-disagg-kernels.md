---
type: Optimization
title: 'mcoplib 原生 P2P 集合通信与 Attention-FFN 解耦内核：1-shot/2-shot allreduce、MNNVL Lamport 的 MACA 边界与 AF 索引搬运'
description: 'mcoplib@39511c53 通信/解耦内核审计：op/all_reduce.cu 实为单卡行内 bf16 规约（32-lane mask）；vLLM CustomAllreduce 的 IPC 指针表、Signal start/end 交替计数（4,864 B）、kMaxBlocks=36、1-stage/2-stage 阈值（512KiB/256KiB）与 VLLM_CUSTOM_ALLREDUCE_ALGO；allgather/reduce_scatter 与 MNNVL Lamport/multimem 变体；mnnvl_lamport.cuh 的 USE_MACA 回退（threadfence+atomicAdd、__syncthreads、volatile 32-bit load、PDL no-op）与 <900 架构 multimem __builtin_trap；AF send/recv 的 per-expert 索引与 bf16 atomicAdd 回写；status draft，无上机复测。'
tags:
- task.optimization
- task.implementation
- task.lookup
- topic.parallelism
- topic.operators
- topic.architecture
- topic.data_movement
- topic.hardware
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: all-reduce-cu
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/all_reduce.cu#L11-L165
  locator: op/all_reduce.cu
  role: implementation
- key: all-reduce-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/all_reduce_kernel.cuh#L1-L162
  locator: kernel/all_reduce_kernel.cuh
  role: header
- key: custom-ar-cu
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/custom_all_reduce.cu#L21-L225
  locator: op/vllm/custom_all_reduce.cu
  role: primary
- key: custom-ar-cuh
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/custom_all_reduce.cuh#L1-L369
  locator: op/vllm/custom_all_reduce.cuh
  role: implementation
- key: collective-common
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/custom_collective_common.cuh#L21-L295
  locator: op/vllm/custom_collective_common.cuh
  role: implementation
- key: ag-rs-cu
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/custom_all_gather_reduce_scatter.cu#L20-L456
  locator: op/vllm/custom_all_gather_reduce_scatter.cu
  role: primary
- key: ag-rs-cuh
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/custom_all_gather_reduce_scatter.cuh#L7-L488
  locator: op/vllm/custom_all_gather_reduce_scatter.cuh
  role: implementation
- key: mnnvl-lamport
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/mnnvl_lamport.cuh#L17-L828
  locator: op/vllm/mnnvl_lamport.cuh
  role: implementation
- key: beam-ar
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/beam/allreduce_norm.cu#L1-L484
  locator: op/vllm/beam/allreduce_norm.cu
  role: implementation
- key: send-pre
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/send_to_attention_node_pre_process.cu#L10-L74
  locator: op/send_to_attention_node_pre_process.cu
  role: implementation
- key: recv-post
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/recv_from_attention_node_post_process.cu#L9-L176
  locator: op/recv_from_attention_node_post_process.cu
  role: implementation
- key: utils-header
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/utils.h#L111-L190
  locator: kernel/utils.h
  role: header
- key: cmake-vllm
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L204-L285
  locator: CMakeLists.txt
  role: supporting
aliases:
- mcoplib custom_all_reduce 2stage
- barrier_at_start barrier_at_end Signal
- VLLM_CUSTOM_ALLREDUCE_ALGO
- custom_all_gather_reduce_scatter
- mnnvl_lamport twoshotAllreduceKernel
- LamportFlags ctaArrive USE_MACA
- send_to_attention_node_pre_process
- recv_from_attention_node_post_process
- all_reduce_max all_reduce_sum 行归约
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: p2p-overview
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - all-reduce-cu
  - custom-ar-cu
  - custom-ar-cuh
  - collective-common
  - ag-rs-cu
  - ag-rs-cuh
  - mnnvl-lamport
  - send-pre
  - recv-post
  - cmake-vllm
  note: 区分单卡行内 all_reduce 与多卡 custom allreduce；列出 1-shot/2-shot、allgather/reduce_scatter、MNNVL Lamport/multimem 的 MACA 回退与 trap 边界、AF send/recv 数据流。
- id: p2p-regime-table
  kind: code
  section: Shape-Regime 与分派切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - custom-ar-cuh
  - ag-rs-cu
  - ag-rs-cuh
  - mnnvl-lamport
  - beam-ar
  - all-reduce-cu
  - send-pre
  - recv-post
  note: 表内给出 1stage/2stage 阈值、world size 集合、对齐约束、MNNVL stage/block 参数、twoshot/beam 网格、AF kernel 几何与切换条件。
- id: p2p-resource-equations
  kind: code
  section: 硬件约束方程与执行时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - custom-ar-cuh
  - collective-common
  - ag-rs-cuh
  - mnnvl-lamport
  - beam-ar
  - all-reduce-cu
  - all-reduce-kernel
  - recv-post
  - send-pre
  - utils-header
  note: 给出 Signal 尺寸推导（4,864 B）、kMaxBlocks=36 与 512 线程、pack 16B、MNNVL 3-stage 缓冲与 bar 计数、AF SMEM=(2E+1)*4 B 与扫描复杂度等可复算方程。
- id: p2p-tricks
  kind: code
  section: Trick 五问速记表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - custom-ar-cuh
  - collective-common
  - mnnvl-lamport
  - send-pre
  - recv-post
  - all-reduce-cu
  note: 表内逐项给出省资源、代价、数值语义、失效条件与层级，包括双计数器 barrier、同 tid 可见性、固定 rank 顺序累加、16B pack、MACA 回退与 multimem trap、AF atomicAdd 与 ScanBlock 风险。
- id: p2p-open-boundaries
  kind: code
  section: 未决问题与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - custom-ar-cu
  - custom-ar-cuh
  - ag-rs-cu
  - mnnvl-lamport
  - beam-ar
  - all-reduce-kernel
  - utils-header
  - send-pre
  - recv-post
  note: 列出 IPC/P2P 硬件前提、__threadfence_system/volatile 自旋、multimem PTX trap、beam PDL 属性、32-lane mask 与 ScanBlock/31 风险、AF 原子序与容量假设等未决项。
---

# mcoplib 原生 P2P 集合通信与 AF 解耦内核

## 核心结论

- **同名不同物**：`op/all_reduce.cu` 的 `all_reduce_max/sum` 是**单卡行内规约**（bf16 `[T,H]→[T]`，grid=T，每 block 一行），不是多卡通信；多卡 P2P allreduce 在 `op/vllm/custom_all_reduce.cu/.cuh`，注册为 `_C_custom_ar` 算子（`mcoplib/op/vllm/torch_bindings.cpp:738-770`）；两者均在扩展源列表（`mcoplib/CMakeLists.txt:204-285`、`:456-471`）。
- `CustomAllreduce` 经 IPC 句柄（`cudaIpcGetMemHandle`/`cudaIpcOpenMemHandle(LazyEnablePeerAccess)`）与设备 `RankData{ptrs[16]}` 做 P2P：`Signal` 含 `start[36][16]`、`end[36][16]` 交替计数 + `_flag[36]` 递增，三者 128 B 对齐；`kMaxCustomCollectiveRanks=16`、`kMaxBlocks=36`、512 threads，实际 kernel 仅 world∈{2,4,6,8}；输入长度须为 `16/sizeof(T)` 的整数倍（`mcoplib/op/vllm/custom_collective_common.cuh:22-88`、`mcoplib/op/vllm/custom_all_reduce.cuh:243-333`）。
- 1-shot vs 2-shot：`world_size_==2` 恒 1-stage；`fully_connected_` 时 `(ws<=4 && bytes<512KiB) || (ws<=8 && bytes<256KiB)` 走 1-stage，否则 2-stage（reduce-scatter 到 peer 的 Signal 尾部临时区 `(P*)(((Signal*)sg)+1)` 再 allgather）；两阶段要求同 tid 以保可见性；`packed_reduce` 固定 rank 0..ngpus-1 顺序 fp32 累加后 downcast，保证位一致；`VLLM_CUSTOM_ALLREDUCE_ALGO=1stage|oneshot|2stage|twoshot` 可强制（`mcoplib/op/vllm/custom_all_reduce.cuh:7-75`、`:295-317`）。
- allgather/reduce_scatter 复用同一 Signal 与 `CustomAllreduce`：allgather 以 `CopyPack=array_t<uint64_t,2>`（16 B）要求 `size_bytes%16==0`，reduce_scatter 要求 `size%(packed*world)==0`；kernel 同构（`barrier_at_start` → 拷贝/归约 → `barrier_at_end<ngpus,true>`），world 仅 {2,4,6,8}（`mcoplib/op/vllm/custom_all_gather_reduce_scatter.cu:20-122`、`:227-344`）。
- MNNVL/Lamport 的 MACA 边界分层：`mnnvl_lamport.cuh` 对 `USE_MACA` 显式回退——`ctaArrive` 跳过 `__CUDA_ARCH__>=900` 的 cluster/`barrier.cta.sync` 改 `__syncthreads()`+`arriveCounter`；`arriveCounter` 用 `__threadfence(); atomicAdd`（注释：cucc 为 MACA device pass 定义 `__CUDA_ARCH__=800` 且 MACA asm 无 64-bit `l` 约束）；`loadPackedVolatile<float4>` 用 4×volatile 32-bit load；PDL helper 在 <900 为 no-op（`mcoplib/op/vllm/mnnvl_lamport.cuh:77-88`、`:242-337`、`:393-415`）。但**multimem PTX 路径**（`store_multimem_lamport_payload`、`multimem_load_reduce_16`、`mnnvl_multimem_publish_flag`）要求 `CUDA_VERSION>=12010/12020 && __CUDA_ARCH__>=900`，否则 `__builtin_trap()`；MACA 800 落入 trap，host 仅 `USE_ROCM` 抛错，故 MACA 上可被调用但设备端失败关闭（`mcoplib/op/vllm/custom_all_gather_reduce_scatter.cuh:58-173`、`:242-260`）。
- Lamport 三阶段缓冲（3 stages/rank，sentinel=每个 32-bit word `0x80000000` 即 FP32 -0.0，dirty_stage=(cur+2)%3）靠轮询同步：CTA `atomicAdd(&epochs[1],1)` 到达，thread 0 自旋等 `epochs[1]>=gridDim.x` 后翻转 `epochs[0]` 并记录字节数与清零量；读端 `wait_lamport_payload` 逐 word 非 sentinel 才消费；`lamport_cta_arrive` 注释明确 MACA/sm80 无 red PTX 而走 `atomicAdd`（`mcoplib/op/vllm/custom_all_gather_reduce_scatter.cuh:175-337`、`:339-486`）。
- `beam/allreduce_norm.cu` 的 `beam_allreduce`/`beam_allreduce_norm` 复用 `mnnvl::twoshotAllreduceKernel<W,T,WaitForResults>`（block=128，grid=(numTokens, ceil((tokenDim/8)/128))），host 固定 `adjustGridConfig(..., useCluster=false, smCount)`（host 不定义 `__CUDA_ARCH__`，sm90 cluster 永不可达），但仍用 `cudaLaunchKernelEx` 设 `ProgrammaticStreamSerialization` 属性；注册为 `_C.beam_allreduce{,_norm}`（`mcoplib/op/vllm/beam/allreduce_norm.cu:329-484`、`mcoplib/op/vllm/torch_bindings.cpp:1001-1044`）。
- AF 解耦两内核（`op/send_to_attention_node_pre_process.cu`、`op/recv_from_attention_node_post_process.cu`，MCOPLIB_EXT_SRC + pybind）：recv 以**每本地专家一个 block** 扫描全部 `batch*work*topk` 路由项，写 `ori_index/new_index/deepep_topk_weights`（`ori_index[2b]=(local_expert,token)`、`new_index[2b]=(expert,槽位)`），再 `move_hidden_status_from_aten` 拷 attention hidden 到 expert-major `deepep_hidden_status`；send 先清零输出，再按 `new_index` 取 DeepEP 专家输出、按 `ori_index` 目标行与权重做 **bf16 atomicAdd** 加权回写 token 行（`mcoplib/op/recv_from_attention_node_post_process.cu:10-149`、`mcoplib/op/send_to_attention_node_pre_process.cu:10-47`、`mcoplib/op/pybind.cpp:165-166`）。

## Shape-Regime 与分派切换表

| 算子 / 配置区间 | 硬件瓶颈 | Tile/块/协议参数 | 调度/流水策略 | 源码切换条件 |
|---|---|---|---|---|
| `all_reduce_max/sum` 行内规约：`hidden%8==0` | 每 token 行读 2×hidden B；block 小则 AP 填充差 | ELTS_PER_LDG=8（16 B）；num_vec=hidden/8；block=min(512,num_vec)；grid=num_tokens | 每线程 stride blockDim 扫 `AlignedArrayI4<T,8>` 16 B，块内 `BlockReduceMax/Sum`（REDUCE_WARP_SIZE=32）后 thread 0 写 1 个 bf16 | `hidden_size & (ELTS_PER_LDG-1) == 0`（`mcoplib/op/all_reduce.cu:99-114`、`:116-133`） |
| `all_reduce_max/sum` 行内规约：标量回退 | 同上；hidden 非 8 倍数 | block=512（max 路径；sum 的标量路径计算 block_dim 后仍启动 MAX_DIM=512）；grid=num_tokens | 每线程 stride 512 直接标量读；sum 用 fp32 累加后 `__float2bfloat16`；max 用 bf16 `max_` | `hidden%8 != 0`；仅 bf16（其它 dtype TORCH_CHECK）（`mcoplib/op/all_reduce.cu:63-96`、`:135-165`） |
| CustomAllreduce 1-shot | 小消息延迟；每 block 读全 peer | threads=512（8 waves）；blocks=min(36, ceil(size/512))；每 pack 16 B（8 bf16/4 fp32/8 fp16） | `barrier_at_start` → grid-stride 读 ngpus peer 指针 fp32 累加（固定 rank 序）→ `barrier_at_end<ngpus,true>`（final 无 fence） | ws==2 恒 1stage；fully_connected 且 `(ws<=4 && bytes<512KiB) || (ws<=8 && bytes<256KiB)`；或 env 强制（`mcoplib/op/vllm/custom_all_reduce.cuh:295-317`） |
| CustomAllreduce 2-shot | 大消息每 block 读 ngpus 份的跨卡流量 | 同上 blocks；临时区 `(P*)(Signal+1)` 需 `largest_part*16` B；part=size/ngpus；largest_part=part+size%ngpus | 阶段 1：分片 `[rank*part,end)` 归约写 `tmps[0]` → 非 final `barrier_at_end`（release/acquire）；阶段 2：同 tid 从各 rank 临时区 gather `result[rank*part+idx]` | 非 1stage 的 fully_connected 大消息；world∈{2,4,6,8} 其它抛错（`mcoplib/op/vllm/custom_all_reduce.cuh:30-75`、`:319-330`） |
| CustomAllreduce dtype/ABI | 16 B pack 对齐；IPC 注册检查 | 长度须 `%(16/sizeof(T))==0`；dtype float/half/bf16（bf16 受 `#if (__CUDA_ARCH__>=800 || !defined(__CUDA_ARCH__))`）；PyTorch stable ABI | `_is_weak_contiguous` 允许 storage 跨度等于 numel 的 slice/permute；`reg_buffer` 非空先 D2D 拷贝，空则要求 input 已注册 | 未注册地址抛错；`size%d!=0` 抛错（`mcoplib/op/vllm/custom_all_reduce.cu:43-125`） |
| CustomAllreduce CUDA Graph | 捕获期 peer 指针未知 | 捕获时 `ptrs=d_rank_data_base_+graph_unreg_buffers_.size()` 并压栈 input；`register_graph_buffers` 回填 RankData | `get_graph_buffer_ipc_meta` 按 allocation base 用 `cuPointerGetAttribute(RANGE_START_ADDR)` 导出 handle+offset；`register_buffer` 写 `RankData` 并 H2D | `cudaStreamIsCapturing==Active`（`mcoplib/op/vllm/custom_all_reduce.cuh:158-232`、`:257-271`） |
| `custom_all_gather` | 每 pack 16 B 拷贝；小 size 时 block 不足 | CopyPack=16 B；`size_per_rank=size_bytes/16`；blocks=min(36, ceil(size_per_rank*world/512))；threads=512 | 同 barrier 模板；对每个 src_rank 拷贝 `size_per_rank` 个 CopyPack 到 `result+src_rank*size_per_rank`；final barrier | `size_bytes%16==0`；`inp.numel()*world==out.numel()`；reg_buffer 非空；world∈{2,4,6,8}（`mcoplib/op/vllm/custom_all_gather_reduce_scatter.cu:20-49`、`:227-246`） |
| `custom_reduce_scatter` | shard 归约读 ngpus 份；输出 shard 对齐 | `size_per_rank = inp.numel()/packed/world`；blocks=min(36, ceil(size_per_rank/512))；线程 512 | 每 block 归约 `[rank*size_per_rank, +size_per_rank)` 到本地 `result`（按 rank 顺序 fp32 累加）；同 barrier 模板 | `size % (packed_size*world)==0`；`out.numel()*world==inp.numel()`；world∈{2,4,6,8}（`mcoplib/op/vllm/custom_all_gather_reduce_scatter.cu:93-122`、`:300-344`、`:37-53`） |
| MNNVL Lamport allgather | 3-stage 轮询与 mcast 写；仅 16 B pack | `kMnnvlLamportAgThreads=128`；blocks=ceil(size_per_rank/128)；要求 `size_bytes%16==0`、`input_size*world<=stage_sz_bytes`；world∈{2,4,6,8,16} | 写本 rank 段到 multicast stage → `lamport_cta_arrive(&epochs[1])` → 清 dirty stage → 逐 rank `wait_lamport_payload` 轮询 → thread0 等计数=gridDim 后翻 epoch；stage 轮转 `(cur+1)%3` | 入口 `mnnvl_lamport_all_gather`；multimem PTX 在 `<900` trap（MACA=800）（`mcoplib/op/vllm/custom_all_gather_reduce_scatter.cuh:339-406`、`:51-91`） |
| MNNVL Lamport reduce_scatter | 同 AG；每 rank 写 peer 并本 rank 归约 | `kMnnvlLamportRsThreads=256`；blocks=ceil(size_per_rank/256)*world；要求 `size%(packed*world)==0`；world∈{2,4,6,8,16} | `dst_rank=blockIdx.x%ngpus`、`tile=blockIdx.x/ngpus`；非本 rank 段写入 peer `dp.ptrs[dst_rank]`；本 rank 段 `reduce_lamport_payloads`；ngpus==4 且 `size_per_rank<=8192` 预取全 rank，否则流式 | 入口 `mnnvl_lamport_reduce_scatter`；同一 multimem trap 边界（`mcoplib/op/vllm/custom_all_gather_reduce_scatter.cuh:408-486`、`:124-167`） |
| MNNVL multimem reduce_scatter | NVLS multicast 读归约；无同类映射 | 1024 线程、`block_limit<=8`、16 B 向量、unroll 8；world∈{2,4,8}；要求 `size_bytes%(16*world)==0` | host 起 `mnnvl_multimem_barrier_kernel<true>`（1×1）→ `multimem.ld_reduce...` 16B 读归约并 store → `<false>` barrier（`multimem.st.release`+`fence.proxy.alias`） | host 仅 `USE_ROCM` 抛错；设备 PTX 需 `CUDA_VERSION>=12020 && __CUDA_ARCH__>=900`，MACA 800 → `__builtin_trap()`（`mcoplib/op/vllm/custom_all_gather_reduce_scatter.cuh:60-173`、`.cu:169-216`） |
| `beam_allreduce`（twoshot） | token 行×stage 轮询；host 固定 cluster=1 | block=128；grid=(numTokens, ceil((tokenDim/8)/128))；float4/bf16 → 8 bf16/thread；`adjustGridConfig(...,useCluster=false)` 且需 `loads==1`、`threads*clusters*8==tokenDim` | 两阶段 SCATTER/BROADCAST（`WaitForResults=true` 本 kernel poll 后写 output）；`beam_allreduce_norm` 用 `WaitForResults=false`+`finalizeScatter`/`finishTwoshot` 融合 epilogue；world∈{2,4,8} | `cudaLaunchKernelEx` 设 `ProgrammaticStreamSerialization`；kernel 内 PDL 在 MACA no-op（`mcoplib/op/vllm/beam/allreduce_norm.cu:329-484`、`mcoplib/op/vllm/mnnvl_lamport.cuh:736-828`） |
| AF `recv_from_attention_node_post_process` | 全路由表扫描 O(E·T·topk) 与 per-expert 索引 | kernel1：grid=E 个 block，block=128，SMEM=`(2E+1)*4` B；kernel2：grid=max_index_size，block=512 | kernel1 每 block 全量扫描路由项：共享 `expert_cnt[E]` 原子计数+线程目标计数；`ScanBlock(cum_sum,128)` 专家前缀；`ScanWarp64` 线程前缀（128=2 waves）；写 `ori_index/new_index/deepep_topk_weights`；kernel2 按 `new_index` 拷 hidden | bf16 only；`topk=topk_idx.size(-1)`、`batch_size=topk_idx.numel()/(topk*work_count)`；`batch_size==0` 返回（`mcoplib/op/recv_from_attention_node_post_process.cu:35-149`） |
| AF `send_to_attention_node_pre_process` | 多专家写同一 token 行的 atomicAdd 冲突 | 清零 grid=output_row×512（每 block `hidden/8` 个 uint4，共 output_row*hidden 元素）；加权 grid=max_index_size，block=min(512,hidden) | 先清零；每 bidx 读 `new_index[2b]`(batch)、`new_index[2b+1]`(row)、`ori_index[2b+1]`(目标 token)；`w=deepep_topk_weights[src_batch*num_tokens+src_row]`；逐元素 `atomicAdd(out[tar*h+i], hidden[src]*w)` | 仅 bf16；`num_local_experts==0` 返回；清零按 hidden，假设 `output_col==hidden`（`mcoplib/op/send_to_attention_node_pre_process.cu:10-74`） |

- 注册面：custom allreduce 的 `init_custom_ar/all_reduce/dispose/meta_size/register_buffer/get_graph_buffer_ipc_meta/register_graph_buffers/allocate_shared_buffer_and_handle/open_mem_handle/free_shared_buffer` 定义于 `op/vllm/torch_bindings.cpp` 的 `_C_custom_ar`（`mcoplib/op/vllm/torch_bindings.cpp:738-770`）；`custom_all_gather/custom_reduce_scatter/mnnvl_lamport_all_gather/mnnvl_lamport_reduce_scatter/mnnvl_multimem_reduce_scatter` 注册于 `op/vllm/custom_all_gather_reduce_scatter_ops.cpp:8-34`；AF 两入口通过 pybind 暴露（`mcoplib/op/pybind.cpp:165-166`）。

## 硬件约束方程与执行时序

按 [c500 硬件卡](../../../metax/hardware/guides/c500.md)：AP=2048 threads（4 PEU×8 waves×64）、64 KiB shared、每 wave 上限 256 MTREG/104 STREG；保守占用上限公式 `StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`（`c500.md:178`，104 STREG→7 waves/PEU）。集合通信 kernel 默认 512 线程=8 waves=单 AP 满额；block 上限 36 blocks（`kMaxBlocks`）按源码注释来自对 A100/A10/A30/T4/V100 的 grid search（“too many SMs will cause contention on NVLink bus”），该数字并非 MACA 调参结果。

**字节/线程方程（可复算）**

- **Signal 大小**：`FlagType=uint32_t`；`start[36][16]`=2,304 B、`end[36][16]`=2,304 B（均 128 的倍数）、`_flag[36]`=144 B；总 `sizeof(Signal)=4,864 B`（4,752 向上取 128 倍数），`meta_size()` 返回该值；2-stage 临时缓冲紧跟 Signal，另需 `largest_part*16` B（`mcoplib/op/vllm/custom_collective_common.cuh:58-62`、`mcoplib/op/vllm/custom_all_reduce.cu:133`）。
- **pack 与 blocks**：`P=array_t<T,16/sizeof(T)>`、`A=array_t<float,16/sizeof(T)>`；`size/=d`（`d=P::size`），`bytes=size*16`（=原 `numel*sizeof(T)`）；`blocks=min(block_limit≤36, ceil(size/512))`；1-stage 每 pack 读 ngpus 份 16 B，是大消息切 2-stage 的根因（`mcoplib/op/vllm/custom_all_reduce.cuh:81-88`、`:273-275`）。
- **2-stage 分片**：`part=size/ngpus`；`start=rank*part`；`end=rank==ngpus-1 ? size : start+part`；`largest_part=part+size%ngpus`；阶段 2 中 `idx<part` 拷贝所有 rank，末 rank 额外处理到 `largest_part`（`mcoplib/op/vllm/custom_all_reduce.cuh:38-74`）。
- **allgather / reduce_scatter**：allgather `size_per_rank=size_bytes/16`、`total=size_per_rank*world`、`blocks=min(36, ceil(total/512))`；reduce_scatter `size_per_rank=inp.numel()/d/world`（shard 字节=`size_per_rank*16`）、`blocks=min(36, ceil(size_per_rank/512))`、归约偏移 `rank*size_per_rank`（`mcoplib/op/vllm/custom_all_gather_reduce_scatter.cu:20-49`、`:93-122`）。
- **MNNVL Lamport 缓冲**：每 rank 3 buffer（`sNumLamportBuffers=3`），每 buffer 可含 `numStages` 个 stage，每 stage `bytesPerBuffer/numStages` B，`getTotalBytes=numStages*(bytesPerBuffer/numStages)*3`；AG 用 128 线程、blocks=ceil(size_per_rank/128)；RS 用 256 线程、blocks=ceil(size_per_rank/256)*world；`kMnnvlLamportConcurrentPollMaxPacks=8192` 决定 ngpus=4 时预取全 rank 或流式；multimem RS 每 block 每轮 1024×8×16 B=131,072 B（`mcoplib/op/vllm/mnnvl_lamport.cuh:180-197`；`mcoplib/op/vllm/custom_all_gather_reduce_scatter.cuh:7-15`、`:455-477`）。
- **twoshot allreduce**：`kELTS_PER_THREAD=sizeof(float4)/sizeof(T)=8`；`packedIdx=blockIdx.y*128+tid`；`tokenOffset=packedIdx*8`；`destRank=token%WorldSize`；scatter 偏移 `destTokenOffset*tokenDim*WorldSize+rank*tokenDim`；`bytesToClear={round_up(numTokens,W)*tokenDim*sizeof(T), numTokens*tokenDim*sizeof(T),0,0}`；`WaitForResults` 时先 `ctaArrive()` 再轮询 broadcast，`waitAndUpdate` 以全 CTA 计数翻 flag（`mcoplib/op/vllm/mnnvl_lamport.cuh:747-828`、`mcoplib/op/vllm/beam/allreduce_norm.cu:450-484`）。
- **AF 几何**：recv kernel1 SMEM=`(2E+1)*4` B（E=64→516 B，E=128→1,028 B），block=128=2 waves，每线程扫 `vpt=ceil(batch*work*topk/128)` 项（步长 128），每个 block 都全量扫描路由表 → O(E·T·topk)；`ScanWarp64` 6 步（1,2,4,8,16,32），128 线程用 `if(tid==63) warp_1=...; if(tid>63) += warp_1` 拼两 wave；send 清零 grid=output_row×512（每 block `hidden/8` 个 uint4），加权 block=min(512,hidden)，每元素 1 次 bf16 atomicAdd（`mcoplib/op/recv_from_attention_node_post_process.cu:35-149`、`mcoplib/op/send_to_attention_node_pre_process.cu:10-47`、`mcoplib/kernel/utils.h:136-163`）。
- **`all_reduce.cu` 行内规约**：`ELTS_PER_LDG=8`、`MAX_DIM=512`；hidden=4096→num_vec=512→block=512（8 waves，每线程 1 次 16B）；hidden=128→block=16（不足 1 wave）；标量路径 max 用 512 线程、sum 计算 block_dim 后仍启 512；`BlockReduceSum/Max` 用 `REDUCE_WARP_SIZE=32`、`smem[32]`、`WARP_SHFL_DOWN` 默认 width=32（`mcoplib/op/all_reduce.cu:99-133`、`mcoplib/kernel/all_reduce_kernel.cuh:1-139`）。

**执行时序（1-stage / 2-stage allreduce；AF recv→send）**

```
cross_device_reduce_1stage<T, ngpus>  (blocks=min(36, ceil(size/512)), 512 threads)
  dp = *_dp                                         // 16 peer ptrs 读入寄存器
  barrier_at_start<ngpus>:  flag=_flag[blk]+1
      tid<ngpus: volatile store peer.start[blk][rank]=flag
                 spin while volatile load self.start[blk][tid] != flag
      __syncthreads(); tid==0: _flag[blk]=flag
  for idx = tid; idx < size; idx += grid*512:
      result[idx] = packed_reduce(peer ptrs, idx)   // fp32 upcast，rank0..ngpus-1 顺序累加
  barrier_at_end<ngpus,true>: 同上但用 end[blk] 且 final 分支无 release/acquire fence

cross_device_reduce_2stage<T, ngpus>
  part=size/ngpus; start=rank*part; end=(rank==ngpus-1)?size:start+part; largest=part+size%ngpus
  ptrs[i]=_dp->ptrs[(rank+i)%ngpus]; tmps[i]=(P*)(sg.signals[(rank+i)%ngpus]+1)
  barrier_at_start
  stage1: for idx in [start,end): tmps[0][idx-start] = packed_reduce(ptrs, idx)   // 写本 rank Signal 尾部
  barrier_at_end<ngpus>                        // 非 final：release/acquire fence
  stage2: for idx = tid; idx < largest; idx += stride:  // 必须保持 tid 与 stage1 一致
            for i=0..ngpus-1: gather_from=(rank+i)%ngpus
              if gather_from==ngpus-1 || idx<part: result[gather_from*part+idx]=tmps[i][idx]

AF 解耦 (注意力侧 recv_post → FFN 侧 send_pre)
  recv: 对于每个 local expert e (block e, 128 threads, smem=(2E+1)*int):
         扫描全部 topk 项 -> shared_expert_cnt[e]+=1 (atomicAdd) / thread_expert_count++
         ScanBlock 得专家前缀；ScanWarp64 得线程前缀；写 ori_index/new_index/deepep_topk_weights
        move_attention_to_deepep: grid=max_index_size, 512 threads, 逐 hidden 拷贝
  send: set_zero(output) grid=output_row×512
        move_ffn_to_token: grid=max_index_size, block=min(512,H)
          w = deepep_topk_weights[src_batch*num_tokens+src_row]
          for idx: atomicAdd(output[tar_row*H+idx], moe_hidden_status[src*H+idx] * bf16(w))
```

## Trick 五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| start/end 双计数器数组 + `_flag` 递增 | 避免 peer 提前到第二 barrier 覆盖第一 barrier 计数 | Signal 占 4,864 B/rank 且 128 B 对齐；每 block 需 ngpus 线程写 flag；每 barrier 两次 `__syncthreads` | 仅同步语义；uint32 回绕按无符号定义 | world>16 或 blocks>36 越界；`fully_connected_=false && ws!=2` 时 switch 无可用分支 | 同步协议 |
| 1-stage / 2-stage 自适应 | 1-stage 省临时区与 barrier；2-stage 把每 block 的 ngpus 份读限于分片 | 2-stage 需 Signal 后临时空间且两阶段同 tid；1-stage ≥256/512 KiB 时每 pack 读 ngpus 份放大带宽 | 两路径均 fp32 累加后 downcast 且 rank 序固定 → 位一致 | ws=4 在 256–512 KiB、ws=6/8 在 <256 KiB 仍 1-stage；env 强制 2stage 在小消息增加 barrier/临时写 | 算法/内存 |
| 固定 rank 顺序 fp32 累加（`packed_reduce`） | 避免各 rank 用树形/原子顺序导致位差 | 每元素串行 ngpus 次 fp32 add（无向量化 FMA 合并）；upcast/downcast 对 bf16/fp16 有转换开销 | 保证所有 rank 对同一地址输出位相同；`upcast` bf16/fp16→fp32、`downcast` 一次舍入 | ngpus 大时 fp32 链延迟线性增长；对 fp32 输入 downcast 为 no-op | 数值/协议 |
| 16 B packed_t + `ld.128/st.128` 意图 | 减少指令数与事务数；8 bf16/4 fp32 一包 | 要求元素数可被 16/sizeof(T) 整除（host `size%d!=0` 抛错）；对齐由 IPC 缓冲/张量保证 | 包内各元素独立累加，不改变语义 | 不整除或未 16 B 对齐的输入直接拒绝；小 size 时 blocks 少、AP 利用不足 | 访存 |
| `VLLM_CUSTOM_ALLREDUCE_ALGO` 强制算法 | 便于在真实拓扑上对比 1stage/2stage 或绕过自动阈值 | 环境变量逐次 `getenv`（allreduce 调用内，未缓存）；非法值抛错；支持 `1stage/oneshot/2stage/twoshot` | 不改变数值语义（两算法都固定 rank 序） | 强制 2stage 用于极小消息会多一次全块 barrier 与临时写；强制 1stage 用于大消息会放大跨 rank 读流量 | host 策略 |
| MACA 的 mnnvl_lamport 回退（`USE_MACA`：threadfence+atomicAdd、`__syncthreads`、volatile 32-bit load、PDL no-op） | 绕过 MACA asm 不支持 64-bit `l` 约束与 sm90 PTX，保持 release/acquire 语义 | `ctaArrive` 用全块 `__syncthreads` 比 `barrier.cta.sync` 更重；PDL 失效使 kernel 保持普通流顺序；volatile load 需 4 次 32-bit | `__threadfence()` 替代 `red.release` 的发布序；sentinel 位精确比较 `0x80000000`（避免 FTZ 把负 subnormal 误判）；`sanitizeLamportPayload` 把 sentinel 替换为 0 | 若数据本身舍入为精确 -0.0 会被 sanitize 成 +0.0（数值上等价）；若 `__threadfence` 不足以保证跨 GPU 可见性则轮询会脏读/死等；multimem 路径在 arch 800 直接 `__builtin_trap()` | 同步/架构 |
| AF recv 的 per-expert 索引构建 + `ScanWarp64` 两 wave 拼接 | 一次扫描同时产出 `ori_index/new_index/deepep_topk_weights`；descriptor 形状固定便于图捕获 | 每 local expert 一个 block 都全量扫描 topk 表（O(E·T·topk)）；SMEM=(2E+1)*4 B；必须 bf16 | `ori_index[2b]=(local_expert, token_idx)`、`new_index[2b]=(expert, expert 内槽位)`；`deepep_topk_weights` 按 `[local_expert, batch*work]` 紧凑存储；`ScanWarp64` 用 `0xffffffffffffffff` 64-lane 前缀 | E 大、batch 大时扫描重复开销远超拷贝；`ScanBlock` 存在 `/31` 与 smem[0] 未写风险（见未决） | host/kernel 索引 |
| AF send 的 bf16 `atomicAdd` 加权散射 | 多专家输出合并到同一 token 行无需额外归约 kernel；一次清零 + 一次散射完成 | 每个元素一次 bf16 atomicAdd → 高争用（topk 个专家写同一 token 行）；输出清零假设 `output_col==hidden`；仅 bf16 | 数值上等价于 `Σ_e hidden[e] * bf16(weight[e])`，累加顺序由原子调度决定（非确定、bf16 舍入逐步累积） | token 行被多专家同时命中时原子竞争严重；`valid_idx_size[0]` 之外 block 直接 return；`new_index`/`ori_index` 约定错位会写错行且无越界检查 | kernel/内存 |

## 源码证据（固定 HEAD）

固定快照 `maca-deepdive-mcoplib-39511c53`，仓库 `mcoplib`，完整修订 `39511c53f37e309128284b5fd0097cbe3ee721de`（GitHub `https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/<path>#L<s>-L<e>`）。

| 文件（repo/path:start-end） | 固定 SHA | 关键内容 |
|---|---|---|
| `mcoplib/op/all_reduce.cu:11-165` | 39511c53f37e309128284b5fd0097cbe3ee721de | 行内规约 vec/scalar kernels、launch 与 bf16 host 入口 |
| `mcoplib/kernel/all_reduce_kernel.cuh:1-162` | 39511c53f37e309128284b5fd0097cbe3ee721de | REDUCE_WARP_SIZE=32、shfl width 32、BlockReduceSum/Max |
| `mcoplib/op/vllm/custom_all_reduce.cu:21-225` | 39511c53f37e309128284b5fd0097cbe3ee721de | IPC init/register、reg_buffer all_reduce、graph meta 与共享缓冲 |
| `mcoplib/op/vllm/custom_all_reduce.cuh:1-369` | 39511c53f37e309128284b5fd0097cbe3ee721de | 1stage/2stage kernels、Signal 类、阈值与 env 分派 |
| `mcoplib/op/vllm/custom_collective_common.cuh:21-295` | 39511c53f37e309128284b5fd0097cbe3ee721de | Signal/RankData/packed_t、flag 原语、barrier 与 packed_reduce |
| `mcoplib/op/vllm/custom_all_gather_reduce_scatter.cu:20-456` | 39511c53f37e309128284b5fd0097cbe3ee721de | ag/rs/MNNVL/multimem host 入口与对齐检查 |
| `mcoplib/op/vllm/custom_all_gather_reduce_scatter.cuh:7-488` | 39511c53f37e309128284b5fd0097cbe3ee721de | CopyPack、ag/rs kernels、Lamport sentinel/epoch、multimem trap 与三阶段 kernels |
| `mcoplib/op/vllm/mnnvl_lamport.cuh:17-828` | 39511c53f37e309128284b5fd0097cbe3ee721de | MACA 回退、LamportFlags、volatile load、32-lane 归约、adjustGridConfig、twoshot kernel |
| `mcoplib/op/vllm/beam/allreduce_norm.cu:1-484` | 39511c53f37e309128284b5fd0097cbe3ee721de | beam_allreduce/norm host 与 one-shot/finalize/twoshot 调度 |
| `mcoplib/op/send_to_attention_node_pre_process.cu:10-74` | 39511c53f37e309128284b5fd0097cbe3ee721de | 清零 kernel 与 bf16 atomicAdd 加权散射 |
| `mcoplib/op/recv_from_attention_node_post_process.cu:9-176` | 39511c53f37e309128284b5fd0097cbe3ee721de | per-expert 索引构建、ScanBlock/ScanWarp64、hidden 拷贝 |
| `mcoplib/kernel/utils.h:111-190` | 39511c53f37e309128284b5fd0097cbe3ee721de | ScanWarp(32)、ScanWarp64(64)、ScanBlock（`/31`）定义 |
| `mcoplib/CMakeLists.txt:204-285` | 39511c53f37e309128284b5fd0097cbe3ee721de | vllm 扩展源列表（含 custom_all_reduce/ag_rs/beam） |

## 未决问题与验证边界

- 本卡为固定 HEAD 静态审计，**未编译、未在 C500/C550/C600-U 上运行**。仓内存在 `unit_test/test_all_reduce.py`、`unit_test/test_beam_numerics.py`、`unit_test/test_send_to_attention_node_pre_process.py`、`unit_test/test_recv_from_attention_node_post_process.py` 等测试文件，均未执行。
- **MACA IPC/P2P 前提未验证**：依赖 `cudaIpcGetMemHandle`/`cudaIpcOpenMemHandle(LazyEnablePeerAccess)`、`cuPointerGetAttribute` 与 D2D memcpy；MACA 运行时对 CUDA IPC/peer 访问、拓扑是否 `fully_connected_`、`cudaStreamIsCapturing` 语义均未确认；`kMaxBlocks=36` 来自非 MACA 经验（104 AP 仅覆盖约 1/3）。
- **内存序**：非 `USE_ROCM` 分支的 `st_flag_release`/`ld_flag_acquire` 两个 `__CUDA_ARCH__` 子分支实现相同（`__threadfence_system()`+普通写 / 先读后 fence）；`barrier_at_start` 与 final `barrier_at_end` 用 volatile 无 fence；MACA 上跨 GPU 对等可见性与 volatile 自旋安全性需实测/规范确认。
- **MNNVL/Lamport 可达性**：PDL 与 `barrier.cta.sync`/cluster 在 `__CUDA_ARCH__=800` 被 guard 掉，但 multimem PTX 落入 `__builtin_trap()`；host 的 `mnnvl_multimem_reduce_scatter` 只查 `USE_ROCM` 不查架构，MACA 调用会设备端 trap 而非 host 报错。`twoshotAllreduceKernel` 写 `mcastPtr` 广播缓冲用普通 store，与文件头“multicast 映射只能用 multimem PTX”矛盾（是否传本地别名待确认）；`beam_allreduce` 在 MACA 仍通过 `cudaLaunchKernelEx` 传 PDL 属性，运行时是否接受未验证。
- **32-lane 与 64-lane 混用**：`all_reduce_kernel.cuh` 与 `mnnvl_lamport.cuh` 的 block 归约用 32-lane、width=32、32-bit mask `0xffffffff`；64-lane wave 下 mask 语义必须核对；RS 的 ngpus=4 8192-pack 阈值与 `wait_lamport_payloads` 预取 `P values[ngpus]` 的寄存器压力未测。
- **AF 索引/同步风险**：`kernel/utils.h:166-185` 的 `ScanBlock` 用 `warp_id = threadIdx.x / 31`（非 /32），`lane==31` 首次在 tid=31→`warp_id=1`，`smem[0]` 从未写入，而 `tid < ceil(block/32)=4` 读取 `smem[0..3]` 并把第 4 段写到 `smem[4]` 未消费；`ScanWarp` 用 32-bit mask 32-lane 前缀。recv kernel1 依赖 `ScanBlock(cum_sum,128)`，正确性存疑（需单测/上机复核）。`move_hidden_status_from_ffn` 的 bf16 atomicAdd 结果依赖调度顺序（非确定）；`set_zero_kernel` 只清 `output_row*hidden` 个元素，`output_col!=hidden` 会漏清。
- **容量/边界假设**：recv 输出偏移 `expert_id*batch*work_count*hidden` 而 `tgt_row` 来自专家累计槽位（可能达 `batch*work*topk`），host 未校验 `deepep_hidden_status` 容量；send 的 `ori_index/new_index` 无范围校验；send 权重索引 `deepep_topk_weights[src_batch*num_tokens+src_row]` 与 recv 写入 `[local_expert, batch*work]` 对齐的前提是 `num_tokens==batch*work`（调用方保证）。
- **性能与拓扑**：未测 1/2-stage 阈值在 MACA P2P 带宽下的得失、MNNVL 三阶段轮询延迟、AF atomicAdd 争用，以及 `all_reduce.cu` 小 hidden 下 block<64 的 wave 浪费；本卡不提供实测加速比。
