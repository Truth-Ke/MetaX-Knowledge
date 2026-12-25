---
type: Optimization
title: 'McFlashInfer 规划器、Cascade 状态合并与 MLA 协同持久内核'
description: 'McFlashInfer@4d23f89f 固定源码深挖：MLAPlan 的 cost_function=2*qo+kv、量化 f(x)（32/64/128/192/ceil_div(x,256)*256）、64/128 KiB cta_tile_q 与 cluster_size=2*64/cta 规则、split_kv>kv_len_limit 与 MinHeap 贪心 + short_chunks 回填、19 字段 MLAPlanInfo（报错文本写 18）；BatchMLAPagedAttention 的 128 KiB→2-stage/QK_SHARD、64 KiB→1-stage、nthrs(64,cta/16,2)、cudaLaunchCooperativeKernel 与 grid.sync+DevicePersistentMergeStates；cascade.cuh 的 state_t(m,d,o) 合并、MergeStates/大索引集 cp_async 分阶段与 persistent 变长归约；mla_utils 的 SharedStorageQKVO union/<1,64> 特化、QK_SHARD m_wg/d_wg 交换、fma_f32x2/ptx_exp2、64b/128b 预取；prefill xc1000/1500、permuted_smem、frag_layout_swizzle 与 MACA mma 内建；status draft，无上机复测。'
tags:
- task.optimization
- task.design
- task.validation
- topic.attention
- topic.parallelism
- topic.memory
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: fi-scheduler
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/scheduler.cuh#L780-L1388
  locator: include/flashinfer/attention/scheduler.cuh
  role: implementation
- key: fi-heap
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/heap.h#L30-L62
  locator: include/flashinfer/attention/heap.h
  role: header
- key: fi-mla
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla.cuh#L21-L109
  locator: include/flashinfer/attention/mla.cuh
  role: implementation
- key: fi-mla-base
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_utils_base.cuh#L24-L927
  locator: include/flashinfer/attention/mla_utils_base.cuh
  role: implementation
- key: fi-mla-64b
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_utils_64b.cuh#L18-L417
  locator: include/flashinfer/attention/mla_utils_64b.cuh
  role: implementation
- key: fi-mla-128b
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_utils_128b.cuh#L18-L675
  locator: include/flashinfer/attention/mla_utils_128b.cuh
  role: implementation
- key: fi-mla-xc1000
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_kernels_xcore1000.cuh#L14-L501
  locator: include/flashinfer/attention/mla_kernels_xcore1000.cuh
  role: implementation
- key: fi-mla-xc1500
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla_kernels_xcore1500.cuh#L14-L600
  locator: include/flashinfer/attention/mla_kernels_xcore1500.cuh
  role: implementation
- key: fi-cascade
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/cascade.cuh#L25-L718
  locator: include/flashinfer/attention/cascade.cuh
  role: implementation
- key: fi-state
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/state.cuh#L28-L79
  locator: include/flashinfer/attention/state.cuh
  role: header
- key: fi-prefill
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill.cuh#L318-L649
  locator: include/flashinfer/attention/prefill.cuh
  role: implementation
- key: fi-prefill-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill_utils.cuh#L36-L115
  locator: include/flashinfer/attention/prefill_utils.cuh
  role: header
- key: fi-prefill-xc1000
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill_kernels_xcore1000.cuh#L11-L1092
  locator: include/flashinfer/attention/prefill_kernels_xcore1000.cuh
  role: implementation
- key: fi-prefill-xc1500
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/prefill_kernels_xcore1500.cuh#L11-L596
  locator: include/flashinfer/attention/prefill_kernels_xcore1500.cuh
  role: implementation
- key: fi-permuted-smem
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/permuted_smem.cuh#L32-L179
  locator: include/flashinfer/permuted_smem.cuh
  role: header
- key: fi-frag-swizzle
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/frag_layout_swizzle.cuh#L25-L41
  locator: include/flashinfer/frag_layout_swizzle.cuh
  role: header
- key: fi-mma
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/mma.cuh#L457-L599
  locator: include/flashinfer/mma.cuh
  role: header
- key: fi-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/utils.cuh#L302-L421
  locator: include/flashinfer/utils.cuh
  role: header
- key: fi-cp-async
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/cp_async.cuh#L182-L241
  locator: include/flashinfer/cp_async.cuh
  role: header
aliases:
- MLAPlan
- BatchMLAPagedAttention
- cascade state merge
- state_t m d o merge
- MLAPlanInfo
- DevicePersistentMergeStates
- QK_SHARD m_wg d_wg
- permuted_smem
- McFlashInfer cooperative MLA
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: mlaplan-cost-cluster
  kind: code
  section: MLAPlan 量化代价与 Cluster 持久调度
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-scheduler
  - fi-heap
  - fi-utils
  locator: McFlashInfer/include/flashinfer/attention/scheduler.cuh:992-1388
  note: 'cost_function=2*qo_len+kv_len；f(x): x<=8→32, <=16→64, <=32→128, <=64→192, else ceil_div(x,256)*256；cta_tile_q: smem==128KiB→64, smem==64KiB→(batch<16&&avg_packed_qo_len<=128)?32:64, 其他报错；avg_packed_qo_len>64→cluster_size=2*64/cta_tile_q 否则 1*64/cta_tile_q；num_clusters=num_sm/cluster_size；kv_len_limit=f(max(ceil_div(total_kv_lens,num_clusters),1))；split_kv=remaining_len>kv_len_limit；MinHeap 初始 (i,0) 按 cost 贪心 pop/insert，短尾进 short_chunks 后统一回填；num_qo_chunks=max(remaining_len*cluster_size/kv_len_limit,1)；merge_cta_counter<=num_sm 检查；max_total_num_works=32768；MLAPlanInfo 19 字段但报错文本写 18。'
- id: mla-cooperative-kernel
  kind: code
  section: BatchMLAPagedAttention 协同内核与双阶段合并
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-mla
  - fi-mla-base
  - fi-mla-xc1000
  - fi-mla-xc1500
  locator: McFlashInfer/include/flashinfer/attention/mla.cuh:50-103
  note: 'DISPATCH_SMEM_CONFIG: smem_limit_per_sm>=128KiB→NUM_STAGES=2,CTA_TILE_KV=32,QK_SHARD=true；>=64KiB→NUM_STAGES=1,CTA_TILE_KV=32,QK_SHARD=true；否则报错；nblks=(num_blks_x,num_blks_y)，nthrs=(64,CTA_TILE_Q/16,2)=512(ctq64)/256(ctq32)；cudaLaunchCooperativeKernel 启动；xc1000 ctq64/ctq32，xc1500 NUM_STAGES==1→1stage 否则 multistage；内核末尾 cg::this_grid().sync() 后 DevicePersistentMergeStates；partial_o/partial_lse 只在 partial_indptr!=-1 时写。'
- id: cascade-state-merge
  kind: code
  section: Cascade 状态合并与多索引集归约
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-state
  - fi-cascade
  locator: McFlashInfer/include/flashinfer/attention/cascade.cuh:25-516
  note: 'state_t 维护 o(vec_t<float>), m(最大 logit), d(和)，get_lse=m+log2(d)；merge 用 m=max，d=d_prev*exp2(m_prev-m)+other_d*exp2(other_m-m)，o[i] 同步缩放并加 other_o[i]*exp2(other_m-m)，normalize 用 __fdividef(o,d)；MergeStateKernel 双向合并；MergeStatesKernel 支持 num_index_sets 0/1 快路径；MergeStatesLargeNumIndexSetsKernel 用 cp_async 多 stage 与 threadblock_sync_state；PersistentVariableLengthMergeStatesKernel/AttentionSumKernel 以 grid-stride 处理变长 indptr。'
- id: mla-kernel-dataflow
  kind: code
  section: MLA 内核数据流与 SMEM 布局
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-mla-base
  - fi-mla-64b
  - fi-mla-128b
  - fi-mla-xc1000
  - fi-mla-xc1500
  locator: McFlashInfer/include/flashinfer/attention/mla_utils_base.cuh:24-116
  note: 'KernelTraits: NUM_MMA_Q=CTA_TILE_Q/16, NUM_MMA_KV=CTA_TILE_KV/16, NUM_MMA_KV_PER_WAVE=QK_SHARD?NUM_MMA_KV/2:NUM_MMA_KV, NUM_THREADS=ctq64?512:256, SWIZZLE_MODE_P=CTA_TILE_KV>=64?k128B:k64B；SharedStorageQKVO union 让 q_smem_nope/q_smem_pe/ckv_smem+kpe_p_smem/o_smem 取 max，m_wg/d_wg 单独 union；<1,64> 特化 union=max(32768+4096+512+512+8192=46080, q_nope 65536, o_smem 65536)=65536；update_mdo_states_ QK_SHARD 跨 warpgroup 用 m_wg 交换，o_scale=exp2(m_prev*sm_scale-m*sm_scale)，d*=o_scale，fma_f32x2 缩放 O 与 s_frag 后 ptx_exp2；load_kv_w/compute_mla_qk/pv 分别有 64b 与 128b 版本；xc1500 multistage LDS_TRANS_ENABLE=true/LDGBSM_ENABLE=true，1stage LDS_TRANS=true/LDGBSM=false。'
- id: prefill-swizzle-mma
  kind: code
  section: Prefill 内核、Permuted SMEM 与 MMA 原语
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-prefill
  - fi-prefill-utils
  - fi-prefill-xc1000
  - fi-prefill-xc1500
  - fi-permuted-smem
  - fi-frag-swizzle
  - fi-mma
  - fi-utils
  - fi-cp-async
  locator: McFlashInfer/include/flashinfer/attention/prefill.cuh:318-649
  note: 'FA2DetermineCtaTileQ: is_mla?128:64；num_ctas_per_sm = max_smem_per_sm > 16*HEAD_DIM_QK*sizeof(DTypeQ)*16 ? 2:1；prefill_utils SharedStorageQKVO union 让 k_smem+v_smem、cta_sync_o/md、q_smem、smem_o 取 max；xc1000 ragged/ctk64/paged 无 LDGBSM/LDS_TRANS，用 produce_k_r/w、produce_v_r/w、compute_sfm_v_with_perm；xc1500 ragged LDGBSM+LDS_TRANS，paged LDGBSM=false 但 LDS_TRANS=true；permuted_smem k128B off=i*stride+(j^(i%rows))、k64B=i*stride+(j^((i/2)%4))；frag_layout_swizzle 16b→8b 用 shfl_xor(0x1,0x2)+__byte_perm 0x5410/0x3276，trans 版 0x4/0x8/0x10 与 0x6420/0x3175；mma.cuh 的 MACA 分支调用 __builtin_mxc_mma_16x16x16f16/bf16；utils.cuh sync_threads=arrive_bsmcnt(0)+barrier_ex(4)，cp_async_bsm_wait<N>=arrive_gvmcnt(N)+barrier_ex(4)。'
- id: tricks-and-pitfalls
  kind: code
  section: 技巧与陷阱（Trick 五问）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-scheduler
  - fi-mla
  - fi-mla-base
  - fi-cascade
  - fi-permuted-smem
  locator: McFlashInfer/include/flashinfer/attention/scheduler.cuh:1077-1277
  note: 'MLAPlan 在 host 端完成全部切分与复制，kernel 只做 work 循环；cluster_size 与 num_blks_x 决定 cluster 内两 CTA 的协作；grid.sync 只保证同一 cooperative grid 的所有 CTA 到达，之后直接进入 merge 阶段，不重新分配工作；cascade 的 merge 不保证不同索引集顺序的 bitwise 一致；SharedStorageQKVO 的 union 共存依赖显式 sync_threads。'
gaps:
- 未在 C500/C550/C600-U 上机测 MLAPlan 切分质量、cluster 协作与 merge 耗时；num_sm/cluster_size 的实测占用未知。
- SharedStorageQKVO 的精确 sizeof 仅按 bf16/ctq64/kv32/kpe64/ckv512 逐项核算；其他 head_dim 组合未穷举。
- scheduler.cuh 中与 SM90 相关的 PrefillPlanSM90Info/cost 分支未展开；本卡只覆盖 MLA 相关的 MLAPlan。
- prefill ctk64 变体（xc1000）与 xc1500 paged 的 page_produce 路径只核对了入口与同步标志，未逐行核对其全部寄存器布局。
- 未验证 <1,64> 特化中 q_smem_nope 与 ckv/kpe/q_pe 同址复用的生命周期是否在所有路径（含空 work）都满足 sync 顺序。
---
# McFlashInfer 规划器、Cascade 状态合并与 MLA 协同持久内核

## 核心结论与范围

本卡覆盖 `McFlashInfer@4d23f89fab846c48f40dc096a90fcb2b3ea3e006` 的 MLA 路径：host 端 `MLAPlan`、`BatchMLAPagedAttention` 协同持久内核、`cascade.cuh` 的状态合并、`mla_utils_*` 的数据搬运与寄存器状态更新、prefill 内核的 xcore1000/1500 分支，以及 `permuted_smem.cuh`/`frag_layout_swizzle.cuh`/`mma.cuh` 的基础原语。ragged/paged prefill、paged decode 与 split-KV 的通用调度见主卡 [maca-attention-mla-pipelines-and-scheduling](maca-attention-mla-pipelines-and-scheduling.md)；硬件约束见 [c500](../../../metax/hardware/guides/c500.md)、[c500-vector-unit](../../../metax/hardware/guides/c500-vector-unit.md)、[cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。

- **MLAPlan 是 host 端确定性贪心**：`cost_function(qo_len, kv_len) = 2*qo_len + kv_len`；`kv_len_limit = f(ceil_div(total_kv_lens, num_clusters))`，其中 `f(x)` 把长序列量化为 32/64/128/192 的 256 倍数档；`MinHeap` 初始 `(i, 0)` 按累计代价 pop/insert，短尾进 `short_chunks` 后统一回填，最终产出每个 cluster 的 work 列表与 `merge_*` 偏移。
- **协同内核两阶段**：stage 1 每个 CTA 遍历 `work_indptr[blockIdx.y]..work_indptr[blockIdx.y+1]`，算 `QK`、online softmax、`PV`，必要时写 `partial_o/partial_lse`；`grid.sync()` 后 stage 2 调 `DevicePersistentMergeStates`，按 `merge_packed_offset_start/end` 与 `merge_partial_stride` 合并各 split 的 partial state。
- **128 KiB 选 2-stage/QK_SHARD，64 KiB 选 1-stage**：`DISPATCH_SMEM_CONFIG` 以 `cudaDevAttrMaxSharedMemoryPerMultiprocessor` 区分；`cta_tile_q` 在 64 KiB 且 `batch<16 && avg_packed_qo_len<=128` 时降为 32，线程数 `nthrs(64, CTA_TILE_Q/16, 2)` 随之从 512 降到 256。
- **Cascade 的状态合并是 `(m,d,o)` 同态合并**：`state_t::merge` 先取 `m=max(m_prev, other_m)`，再以 `exp2(m_prev-m)` 与 `exp2(other_m-m)` 同时缩放 `d` 与每个 `o[i]`；`normalize` 用 `__fdividef(o[i], d)`。多索引集大归约用 `cp_async` 多 stage 与 `threadblock_sync_state` 将各线程的局部 state 合并到线程块级。
- **SMEM 布局靠 union + 同址复用**：`SharedStorageQKVO` 让 Q nope/Q pe/K/V/O 等取 max；`<1,64,CTA_TILE_KV,512,64,...>` 特化的 union 为 `max(46080, 65536, 65536)=65536 B`。xcore1000 64×16 的 Q 分段复用与 xcore1500 64×32 的 `sP/sRowMax` 叠加见主卡；本卡补充 union 与特化细节。

## MLAPlan 量化代价与 Cluster 持久调度

### 输入、尺寸与 cluster

`MLAPlan` 签名（`McFlashInfer/include/flashinfer/attention/scheduler.cuh:1077-1085`）接收 `float_buffer/float_workspace_size_in_bytes`、`int_buffer/page_locked_int_buffer/int_workspace_size_in_bytes`、`MLAPlanInfo& plan_info`、`qo_indptr_h/kv_indptr_h/kv_len_arr_h`、`batch_size/num_heads/head_dim_o/causal/stream`。`num_sm` 来自 `cudaDevAttrMultiProcessorCount`（`:1109-1112`）。`MLAPlanInfo` 有 19 个 `int64_t` 字段（`num_blks_x, num_blks_y, q_indptr_offset, kv_indptr_offset, partial_indptr_offset, merge_packed_offset_start_offset, merge_packed_offset_end_offset, merge_partial_packed_offset_start_offset, merge_partial_packed_offset_end_offset, merge_partial_stride_offset, q_len_offset, kv_len_offset, q_start_offset, kv_start_offset, kv_end_offset, work_indptr_offset, partial_o_offset, partial_lse_offset, cta_tile_q`，`:992-1035`）；`ToVector()` 返回 19 项（`:1036-1058`），但 `FromVector` 的报错文本写成 `vec.size() should be 18, but got`（`:1039-1041`），实际检查 `vec.size() != 19`（`:1037-1038`）——这是源码文案缺陷，不影响校验逻辑。

**cta_tile_q 与 cluster_size**（`:1108-1136`）：

```
smem_size = GetSharedMemorySize()
cta_tile_q = smem_size == 128 KiB ? 64
           : smem_size == 64 KiB ? ((batch_size < 16 && avg_packed_qo_len <= 128) ? 32 : 64)
           : error("Unsupported shared memory size")
plan_info.cta_tile_q = cta_tile_q
cluster_size = avg_packed_qo_len > 64 ? (2 * 64 / cta_tile_q) : (1 * 64 / cta_tile_q)
num_clusters = num_sm / cluster_size
plan_info.num_blks_x = cluster_size
plan_info.num_blks_y = num_clusters
cluster_tile_q = cluster_size * cta_tile_q
```

- `GetSharedMemorySize` 查询 `cudaDevAttrMaxSharedMemoryPerMultiprocessor`（`McFlashInfer/include/flashinfer/utils.cuh:349-355`）；64 KiB 设备上 `cta_tile_q=32` 只在 `batch<16` 且平均 packed qo 长度 ≤128 时启用，否则仍 64。
- `avg_packed_qo_len = accum_packed_qo_len / batch_size`，`packed_qo_len = qo_len * num_heads`（`:1124-1127`）。
- `cluster_size` 为 2 时表示一个 cluster 有 2 个 CTA（`num_blks_x=2`），每个 CTA 负责 `cta_tile_q` 行 Q，合起来 `cluster_tile_q=2*cta_tile_q`；当 `avg_packed_qo_len<=64` 时 `cluster_size=1`，`cluster_tile_q=cta_tile_q`。`num_clusters = num_sm/cluster_size` 向下整除，余数 SM 不参与 MLA kernel 的 cluster 网格（`plan_info.num_blks_y` 只覆盖整 cluster）。
- 对 64 KiB 设备、`cta_tile_q=32`、`avg_packed_qo_len>64`：`cluster_size = 2*64/32 = 4`，`cluster_tile_q=128`；注意 `num_blks_x` 变为 4、`nthrs=(64, 32/16, 2)=(64,2,2)=256`，即 4 个 CTA 共享一个 cluster 的 row tile。这是 64 KiB 批次路径与 128 KiB 路径的关键结构差异。

### causal 有效 KV 长度与量化 f(x)

`packed_causal_kv_end`（`:983-990`）：

```
qo_tile_idx + 1 == num_qo_tiles -> kv_len
kv_len_init = kv_len - qo_len
else -> kv_len_init + (qo_tile_idx + 1) * cluster_tile_q / group_size
```

`total_kv_lens`（`:1141-1158`）遍历每一 batch 的 `num_qo_tiles = ceil_div(packed_qo_len, cluster_tile_q)`（倒序 `qo_tile_idx = num_qo_tiles-1 .. 0`），causal 时用 `packed_causal_kv_end` 否则用 `kv_len` 求和。`f(x)`（`:1150-1161`）：

| 输入 x | 输出 f(x) |
|---|---|
| `x <= 8` | 32 |
| `9..16` | 64 |
| `17..32` | 128 |
| `33..64` | 192 |
| `x > 64` | `ceil_div(x, 256) * 256` |

`kv_len_limit = f(max(ceil_div(total_kv_lens, num_clusters), 1))`（`:1163`）。即它把“平均每 cluster 的 KV 长度”向上取整后，再按上表抬到 32 的倍数或 256 的倍数；这既限制单个 split 的 KV 长度，也决定 `split_kv` 是否触发。

### MinHeap 贪心与 short_chunks

`MinHeap`（`McFlashInfer/include/flashinfer/attention/heap.h:30-62`）构造时把 `capacity` 个槽初始化为 `(i, 0.f)`（`:35-39`），`insert` 用 `push_heap`（比较器 `a.second > b.second` 构造最小堆，`:41-44,57-59`），`pop` 返回最小元素（`:46-51`）。因此初始所有 cluster 的 `accum_cost=0`，`pop` 顺序由比较器相等时堆内部次序决定，不保证严格按 index 顺序。`cluster_cost_heap(num_clusters)` 在 `:1166` 建立。

主循环（`:1180-1273`）：

```
for each batch i, qo_len, kv_len:
  num_qo_tiles = ceil_div(packed_qo_len, cluster_tile_q)
  for qo_tile_idx = num_qo_tiles-1 .. 0:
    remaining_len = causal ? packed_causal_kv_end(...) : kv_len
    split_kv = remaining_len > kv_len_limit
    row_tile_size = min(cluster_tile_q, packed_qo_len - qo_tile_idx * cluster_tile_q)
    if split_kv:
      num_qo_chunks = max(remaining_len * cluster_size / kv_len_limit, 1)
      row_chunk_size = ceil_div(row_tile_size, num_qo_chunks)
      for offset_start in 0 .. row_tile_size step row_chunk_size:
        merge_packed_offset_start[merge_cta_counter] = qo_indptr_h[i]*num_heads + qo_tile_idx*cluster_tile_q + offset_start
        merge_packed_offset_end[merge_cta_counter]   = ... + min(offset_start+row_chunk_size, current_q_tile_end)
        merge_partial_packed_offset_start[merge_cta_counter] = partial_o_nnz + offset_start
        merge_partial_packed_offset_end[merge_cta_counter]   = partial_o_nnz + ceil_div(remaining_len, kv_len_limit) * row_tile_size
        merge_partial_stride[merge_cta_counter] = row_tile_size
        merge_cta_counter++
    zero_kv_len = (remaining_len == 0)
    while remaining_len > 0 || zero_kv_len:
      [cluster_idx, accum_cost] = cluster_cost_heap.pop()
      actual_len = min(remaining_len, kv_len_limit)
      if remaining_len >= kv_len_limit:
        cluster_cost_heap.insert({cluster_idx, accum_cost + cost_function(cluster_tile_q, actual_len)})
        append work(cluster_idx, q_len, kv_len, q_indptr, kv_indptr,
                    split_kv ? partial_o_nnz : -1, qo_tile_idx*cluster_tile_q,
                    kv_start, kv_start + actual_len)
      else:
        cluster_cost_heap.insert({cluster_idx, accum_cost})
        short_chunks.emplace_back(actual_len, qo_len, kv_len, qo_indptr, kv_indptr,
                                  split_kv ? partial_o_nnz : -1,
                                  qo_tile_idx*cluster_tile_q, kv_start, kv_start + actual_len, split_kv)
      if split_kv: partial_o_nnz += row_tile_size
      remaining_len -= actual_len
      kv_start += actual_len
      if zero_kv_len: break
after all batches:
  for op in short_chunks:
    [cluster_idx, accum_cost] = cluster_cost_heap.pop()
    cluster_cost_heap.insert({cluster_idx, accum_cost + cost_function(cluster_tile_q, op.actual_len)})
    append work(cluster_idx, op...)
```

关键点：

- **长块先按 cluster 贪心分配**，`remaining_len >= kv_len_limit` 的 chunk 立即写入 `cluster_q_len/kv_len/q_indptr/kv_indptr/partial_indptr/q_start/kv_start/kv_end` 并在 `:1232-1234` 入堆；只有不足 `kv_len_limit` 的尾部块被延迟到 `short_chunks`，在所有 batch 的主循环结束后再统一回填（`:1275-1287`）。这样短块不会占用大块的早期槽位，同时所有 cluster 的最终 work 列表保持追加顺序。
- **split_kv 的 merge 记录**在 `:1209-1226` 按 `row_chunk_size` 划分 Q 行块，`merge_partial_packed_offset_end = partial_o_nnz + ceil_div(remaining_len, kv_len_limit) * row_tile_size`，`merge_partial_stride = row_tile_size`；`partial_o_nnz` 每处理一个 split chunk 增加 `row_tile_size`（`:1248-1250`）。源码附有 `merge_cta_counter <= num_sm` 的归纳证明注释（`:1197-1208`），运行期用 `FLASHINFER_CHECK(merge_cta_counter <= num_sm)` 兜底（`:1274-1276`）。
- `split_kv` 为真但 `remaining_len` 可能在第一轮就小于 `kv_len_limit`？不会：`split_kv = remaining_len > kv_len_limit` 在进入 while 前算一次，while 每轮 `actual_len = min(remaining_len, kv_len_limit)`；当 `remaining_len` 落到 `< kv_len_limit` 时走 `else` 进 `short_chunks`，`short_chunks` 仍带 `split_kv` 标志，`partial_o_nnz` 也按 `row_tile_size` 累加，因此 merge 记录与 partial 槽位一致。
- `max_total_num_works = 32768`（`:1277`），每个数组 `aligned_alloc_offset` 按此上限分配；`partial_o` 大小为 `2*num_clusters*cluster_tile_q*sizeof_dtype_o*head_dim_o`，`partial_lse` 为 `2*num_clusters*cluster_tile_q*sizeof(float)`（`:1379-1383`，`sizeof_dtype_o=2`，`:1376`）。`AlignedAllocator` 最后用 `cudaMemcpyAsync` 把 `page_locked_int_buffer` 的已分配区间复制到 device `int_buffer`（`:1371-1375`）；float workspace 只记录 offset，不在此处 memcpy。
- `num_blks_x=cluster_size`、`num_blks_y=num_clusters`（`:1133-1134`）写入 `plan_info`，host 端以该二维 grid 启动 `BatchMLAPagedAttention`（`McFlashInfer/include/flashinfer/attention/mla.cuh:70-103`）。

## BatchMLAPagedAttention 协同内核与双阶段合并

### Kernel 选择与启动配置

`BatchMLAPagedAttentionKernel`（`McFlashInfer/include/flashinfer/attention/mla.cuh:28-48`）：

```cpp
#if (__MACA_ARCH__ == 1000)
  if constexpr (KTraits::CTA_TILE_Q == 64) batch_mla_paged_attention_kernel_xc1000_ctq64<KTraits, Params>(params);
  else if constexpr (KTraits::CTA_TILE_Q == 32) batch_mla_paged_attention_kernel_xc1000_ctq32<KTraits, Params>(params);
  else FLASHINFER_RUNTIME_ASSERT("Unsupported CTA_TILE_Q");
#elif (__MACA_ARCH__ == 1500)
  if constexpr (KTraits::NUM_STAGES == 1) batch_mla_paged_attention_kernel_xc1500_1stage<KTraits, Params>(params);
  else batch_mla_paged_attention_kernel_xc1500_multistage<KTraits, Params>(params);
#else
  FLASHINFER_RUNTIME_ASSERT("Unsupported MACA architecture");
#endif
```

`DISPATCH_SMEM_CONFIG`（`:50-66`）与 `BatchMLAPagedAttention`（`:68-103`）：

| `smem_limit_per_sm` | NUM_STAGES | CTA_TILE_KV | QK_SHARD | 说明 |
|---|---|---|---|---|
| ≥128 KiB | 2 | 32 | true | xcore1500 multistage；xcore1000 ctq64（若设备 smem≥128K） |
| ≥64 KiB | 1 | 32 | true | xcore1500 1stage；xcore1000 ctq64/ctq32；<1,64> 特化恰好 65536 B |
| 其它 | — | — | — | 抛 `Unsupported shared memory size` 并返回 `cudaErrorNotSupported` |

- `MASK_MODE == MaskMode::kCustom` 直接返回 `cudaErrorNotSupported`（`:76-78`）；`CAUSAL = MASK_MODE == kCausal`（`:79`）。
- `dim3 nblks(num_blks_x, num_blks_y)`，`dim3 nthrs(64, CTA_TILE_Q / 16, 2)`（`:81-82`）：ctq64 → `512` 线程（8 个 64-lane wave），ctq32 → `256` 线程（4 wave）。`KernelTraits::NUM_THREADS` 也是 `CTA_TILE_Q_==64 ? 512 : 256`（`McFlashInfer/include/flashinfer/attention/mla_utils_base.cuh:82`），与 launch 一致。
- `smem_size = sizeof(typename KTraits::SharedStorage)`（`:92`）；`cudaFuncSetAttribute(..., cudaFuncAttributeMaxDynamicSharedMemorySize, smem_size)`（`:96-97`）；`cudaLaunchCooperativeKernel((void*)kernel, nblks, nthrs, args, smem_size, stream)`（`:99`）。**必须 cooperative launch**，因为内核末尾调用 `cg::this_grid().sync()`（`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1000.cuh:275-276`；`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:302-303`）。
- `BatchMLAPagedAttention` 不显式设置 `params.num_sm`；grid 的 y 维就是 `MLAPlan` 的 `num_blks_y = num_clusters`，`num_blks_x = cluster_size`；两个 CTA 的 cluster 只在同一 `blockIdx.y` 上通过 `gridDim.x` 共享 `cluster_tile_q` 的语义（`cluster_tile_q = gridDim.x * CTA_TILE_Q`，见 `McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1000.cuh:67`、`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:72`），不依赖硬件 cluster launch 属性。

### 两阶段工作流

**Stage 1：每个 CTA 处理 `work_indptr[blockIdx.y]..work_indptr[blockIdx.y+1]`**（`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1000.cuh:70-283`，`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:75-311`）：

```
work_idx = work_indptr[blockIdx.y]
for ; work_idx < work_indptr[blockIdx.y+1]; ++work_idx:
    q_indptr, kv_indptr, partial_indptr, q_len, kv_len, packed_qo_start, kv_start, kv_end
    qo_packed_idx_base = packed_qo_start + blockIdx.x * CTA_TILE_Q
    qo_upperbound = min(q_len, ceil_div(qo_packed_idx_base + CTA_TILE_Q, num_heads))
    init_states_(o_frag, m, d)  // m=-inf, d=1, o_frag=0
    load_q...; sync_threads()
    kv_tile_idx = ceil_div(CAUSAL ? min(kv_end, kv_len - q_len + (packed_qo_start + cluster_tile_q)/num_heads) : kv_end, CTA_TILE_KV)
                  - 1 - (kv_start / CTA_TILE_KV)
    ... loop over KV tiles: prefetch indices -> load_kv -> compute_mla_qk -> logits_mask -> update_mdo_states -> compute_p -> compute_mla_pv ...
    normalize_d_; finalize_m_; write_o(final_o, final_lse, partial_o, partial_lse, ...)
grid.sync()
DevicePersistentMergeStates(...)
```

- `work_indptr` 由 `MLAPlan` 按 cluster 写出（`McFlashInfer/include/flashinfer/attention/scheduler.cuh:1289-1296`）；`blockIdx.y` 是 cluster id，`blockIdx.x` 是 cluster 内 CTA 序号。
- `partial_indptr` 为 `-1` 时 `write_o` 的 `partial_o/partial_lse` 指针为 `nullptr`，直接写 `final_o/final_lse`；非 `-1` 时把未归一化的 `o_frag`、`m`、`d` 写入 `partial_o + partial_indptr*HEAD_DIM_CKV` 与 `partial_lse + partial_indptr`（`McFlashInfer/include/flashinfer/attention/mla_utils_base.cuh:700-894`；xor 写 `partial_lse` 位置 `(blockIdx.x*TILE_RATIO + warp_idx_in_wg)*16 + lane_idx%16`，`:736`；`partial_o` 按行 `warpgroup_idx*(HEAD_DIM_CKV/2)` 分半写入，`:746-761`）。这里 `TILE_RATIO = CTA_TILE_Q/16`（`:713`）。
- `xc1000` 与 `xc1500` 的差异集中在 KV 装载与 P/V 路径：
  - **xc1000 ctq64**（`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1000.cuh:14-283`）：先 `load_q_partial` PE → `sync_threads` → `load_q_smem_reg_pe`，之后在循环前再 `load_q_partial` nope → `sync_threads` → `load_q_smem_reg_nope`（`:100-150` 一带）；KV 用 `prefetch_kv_indices_64b` + `load_kv_r`/`load_kv_w`（`NUM_STAGES=2` 时 `load_kv_w` 写 `kv_tile_idx % NUM_STAGES`，下一块 `load_kv_r` 预取），`compute_mla_qk`/`compute_mla_pv` 走 64b 版本；`compute_p` 写 `kpe_p_smem`；QK_SHARD=true 时跨 warpgroup `m_wg/d_wg` 交换在 `update_mdo_states_`。
  - **xc1000 ctq32**（`:286-501`）：`load_q` 一次加载 nope+pe（`load_q_partial` ×2），sync 后 `load_q_smem_reg`；其余同 64b 路径；`NUM_THREADS=256`。
  - **xc1500 multistage**（`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:14-311`）：`static_assert(NUM_STAGES > 1)`；`LDS_TRANS_ENABLE=true`、`LDGBSM_ENABLE=true`；`get_kv_offset<...,true,true>` 生成 `ckv_smem_offset_w/kpe_smem_offset_w` 与 `ckv_smem_offset_r`；循环头用 `prefetch_kv_indices` + `load_kv`（128b）；三段循环：`for (; kv_tile_idx >= mask_tile_idx && kv_tile_idx > 0; --kv_tile_idx)`、`for (; kv_tile_idx + 1 > NUM_STAGES; --kv_tile_idx)`、`for (; kv_tile_idx >= 0; --kv_tile_idx)`；每次 `compute_mla_pv` 后 `cp_async_bsm_wait<0>()`（`:212,268,282`）；`compute_mla_qk/pv<...,LDS_TRANS_ENABLE,LDGBSM_ENABLE>`。
  - **xc1500 1stage**（`:313-600`）：`assert(NUM_STAGES == 1)`；`LDS_TRANS_ENABLE=true`、`LDGBSM_ENABLE=false`；显式 `load_kv_w<...,true>` 在每次 `compute_mla_qk` 前调用（`:459,506,549`），`compute_mla_qk` 的 `USE_LDGBSM=false`；三层循环同样覆盖 mask/main/last。
- **cluster 内两 CTA 的协作**：`cluster_tile_q = gridDim.x * CTA_TILE_Q` 用于计算 `qo_packed_idx_base` 的因果上界（`CAUSAL ? min(kv_end, kv_len - q_len + (packed_qo_start + cluster_tile_q)/num_heads) : kv_end`）；当 `NUM_STAGES=2` 时 `cluster_size=2`，两 CTA 各自处理同一 cluster_tile_q 的前/后 `cta_tile_q` 行。`merge_packed_offset_*` 以 cluster 为单位的 `merge_cta_counter` 在 `MLAPlan` 中计算，kernel 侧 `DevicePersistentMergeStates` 用 `cta_idx = gridDim.x * blockIdx.y + blockIdx.x`（`McFlashInfer/include/flashinfer/attention/mla_utils_base.cuh:668`），与 launch 的二维 grid 对齐。

**Stage 2：`DevicePersistentMergeStates`**（`McFlashInfer/include/flashinfer/attention/mla_utils_base.cuh:654-697`）：

```
VEC_SIZE = 8; NUM_THRS_PER_ROW = HEAD_DIM_CKV / VEC_SIZE; ROWS_PER_ITERATION = NUM_THREADS / NUM_THRS_PER_ROW
cta_idx = gridDim.x * blockIdx.y + blockIdx.x
thread_id = (threadIdx.z * blockDim.y + threadIdx.y) * blockDim.x + threadIdx.x
offset_start = merge_packed_offset_start[cta_idx]
len = merge_packed_offset_end[cta_idx] - offset_start
partial_offset_start/end = merge_partial_packed_offset_start/end[cta_idx]
stride = merge_partial_stride[cta_idx]
for local_packed_offset = thread_id / NUM_THRS_PER_ROW; local_packed_offset < len; local_packed_offset += ROWS_PER_ITERATION:
    final_packed_offset = offset_start + local_packed_offset
    num_heads.divmod(final_packed_offset, q, r)
    state_t<8> st
    for partial_packed_offset = partial_offset_start + local_packed_offset; partial_packed_offset < partial_offset_end; partial_packed_offset += stride:
        o_partial.cast_load(partial_o + partial_packed_offset*HEAD_DIM_CKV + (thread_id%NUM_THRS_PER_ROW)*8)
        lse_partial = partial_lse[partial_packed_offset]
        st.merge(o_partial, lse_partial, 1)
    st.normalize()
    st.o.cast_store(final_o + q*o_stride_n + r*o_stride_h + (thread_id%NUM_THRS_PER_ROW)*8)
    if (final_lse) final_lse[q*num_heads + r] = st.get_lse()
```

这里 `partial_lse` 是 **base-2 LSE**（`write_o` 中 `ptx_log2(d[j]) + m[j]`），`state_t::merge(o_partial, lse_partial, 1)` 的语义与 `state_t` 的 `(m,d,o)` 表示对应：传入 `other_m=lse_partial, other_d=1, other_o=o_partial`，合并后 `st.normalize()` 再写 `final_o`。`grid.sync()` 保证所有 CTA 的 partial 写完成；`MLAPlan` 只为 `split_kv` 的 work 记录 merge 段，单 split work 的 `partial_indptr=-1`，其 `final_o` 已由 stage 1 直接写出，stage 2 的 `merge_packed_offset_start/end` 在此情况下即使为 0 也不会覆盖已有输出（`len=0` 循环不执行）。

## Cascade 状态合并与多索引集归约

### `state_t` 的代数

`McFlashInfer/include/flashinfer/attention/state.cuh:28-79`：

```
struct state_t<vec_size> {
  vec_t<float, vec_size> o;   // weighted sum of v
  float m;                    // max pre-softmax logit
  float d;                    // sum of exp(logit - m)
  init(): o=0, m=-inf, d=1
  get_lse() = m + ptx_log2(d)
  merge(other_o, other_m, other_d):
      m_prev=m; d_prev=d
      m = max(m_prev, other_m)
      d = d_prev*ptx_exp2(m_prev-m) + other_d*ptx_exp2(other_m-m)
      o[i] = o[i]*ptx_exp2(m_prev-m) + other_o[i]*ptx_exp2(other_m-m)
  merge(other_state): merge(other.o, other.m, other.d)
  normalize(): o[i] = __fdividef(o[i], d)
}
```

`normalize` 只在“未在流式更新时归一化”的路径调用；`o` 是未归一化的 `Σ exp(logit - m) v`（`:30-35,72-78`）。`merge` 对 `m` 用 `max`，然后对 `d` 与 `o[i]` 使用同一个 `exp2` 因子；`ptx_exp2(x)` 是 `__builtin_mxc_exp2f`/math 封装（`McFlashInfer/include/flashinfer/math.cuh:44-61`）。`get_lse()` 返回 `m + log2(d)`，是以 2 为底的 LSE，和 `write_o` 的 `partial_lse` 一致。

### 单/多索引集 kernel

`McFlashInfer/include/flashinfer/attention/cascade.cuh`：

| Kernel | 位置 | 行为 |
|---|---|---|
| `MergeStateKernel` | `:44-71` | 两状态 A/B：`s_max=max(s_a,s_b)`；`s_a_val=ptx_exp2(s_a-s_max)`、`s_b_val=ptx_exp2(s_b-s_max)`；`a_scale=s_a_val/(s_a_val+s_b_val)`、`b_scale`；`v_merged=a*a_scale+b*b_scale`；`s_merged=ptx_log2(sum)+s_max`；`vec_t` 按 `vec_size` 读写 |
| `MergeStateInPlaceKernel` | `:86-116` | 就地合并 `v/s` 与 `v_other/s_other`，`mask[pos]==0` 直接 return；`scale/other_scale` 同上；写回 `v` 与 `s` |
| `threadblock_sync_state` | `:118-135` | 把每线程 `st.o` 写 `v_smem`、`s_smem[ty]=st.get_lse()`，`st.init()`，`__syncthreads()`，循环 `bdy` 次 `st.merge(v, s, 1)`；用于块内跨线程归约 |
| `AttentionSumKernel` | `:156-191` | 对 `num_index_sets` 个 V 求和；0 个输出 0，1 个直接拷贝，否则按 `iter` 累加 `vec_t<float>` 后写 `v_sum`（不归一化） |
| `MergeStatesKernel` | `:193-236` | `num_index_sets` 变长合并；0→0/`-inf`，1→直接拷贝；否则 `state_t` 逐索引集 `st.merge(v,s,1)`，`st.normalize()`，写 `v_merged/s_merged` |
| `MergeStatesLargeNumIndexSetsKernel` | `:250-317` | 大索引集：`cp_async::pred_load` 预取 `num_smem_stages` 个 `bdy` 行到 `v_smem`，`cp_async::wait_group<num_smem_stages-1>()`；每 `bdx` 轮加载一次 `s_smem`，`st.merge(v,s,1)`；结束后 `st.normalize()`、`threadblock_sync_state`、`st.normalize()`、写出 |
| `PersistentVariableLengthMergeStatesKernel` | `:337-439` | `cta_id=blockIdx.x, num_ctas=gridDim.x`，按 `i=cta_id; i<seq_len*num_heads; i+=num_ctas` 遍历 `(pos,head)`，`indptr` 决定每个位置的索引集范围，内部同上多 stage + `threadblock_sync_state` |
| `PersistentVariableLengthAttentionSumKernel` | `:441-516` | 同上遍历，但只做累加求和（`threadblock_sum`） |

**关键行号与语义**：

- `MergeStatesLargeNumIndexSetsKernel` 的 `cp_async` 循环（`:250-317`）使用 `num_smem_stages`、`bdy`、`bdx` 三个模板参数；`v_smem` 位于 `smem` 基址，`s_smem` 紧随 `num_smem_stages*bdy*head_dim*sizeof(DTypeIn)`；`cp_async::pred_load`/`commit_group`/`wait_group` 在 MACA 上的 `cp_async.cuh` 到底映射到哪条指令需结合 `cp_async.cuh`（该文件在 `McFlashInfer/include/flashinfer/cp_async.cuh` 提供 `load_128b_pred` 等 `__builtin_mxc_ldg_b128_predicator` 封装；`cascade.cuh` 的 `cp_async::pred_load` 可能走同一命名空间，未在 `McFlashInfer/include/flashinfer/cp_async.cuh:182-241` 看到 `pred_load` 定义，因此本卡只确认 `cascade.cuh` 调用了该 API，不推断其 MACA 指令映射）。
- `PersistentVariableLengthMergeStatesKernel` 的 `seq_len_ptr` 可为空（CUDA graph 场景：`const uint32_t seq_len = seq_len_ptr ? *seq_len_ptr : max_seq_len;`，`:355`）；`num_index_sets==0/1` 快路径与 `MergeStatesKernel` 一致（`:370-388`）。
- `threadblock_sync_state` 的 `st.init()` 之后循环 `iter=0..bdy-1` 逐线程 `merge(v, s, 1)`；这里 `s` 是 `s_smem[iter]`（base-2 LSE），`st.merge(v, s, 1)` 即把 `other_m=s, other_d=1`；最后调用方再 `normalize()`。
- `MergeStateKernel` 与 `MergeStateInPlaceKernel` 直接用 `s_a_val/(s_a_val+s_b_val)` 做权重而不是 `__fdividef`（`:58-59,103-104`），与 `state_t::normalize` 的 `__fdividef` 略有不同（除法精度路径差异）。

## MLA 内核数据流与 SMEM 布局

### `KernelTraits` 与 `SharedStorageQKVO`

`McFlashInfer/include/flashinfer/attention/mla_utils_base.cuh:24-116`：

```
SharedStorageQKVO<NUM_STAGES, CTA_TILE_Q, CTA_TILE_KV, HEAD_DIM_CKV, HEAD_DIM_KPE, DTypeQ, DTypeKV, DTypeO>:
  union {
    struct {
      q_smem_nope[CTA_TILE_Q * HEAD_DIM_CKV];          // DTypeQ
      q_smem_pe[CTA_TILE_Q * HEAD_DIM_KPE];            // DTypeQ
      struct {
        ckv_smem[NUM_STAGES][CTA_TILE_KV * HEAD_DIM_CKV];       // DTypeKV
        kpe_p_smem[NUM_STAGES][CTA_TILE_KV * max(HEAD_DIM_KPE, CTA_TILE_Q)];  // DTypeKV
      };
    };
    o_smem[CTA_TILE_Q * HEAD_DIM_CKV];                 // DTypeO
  };
  union {
    float m_wg[2][CTA_TILE_Q];   // cross warpgroup sync
    float d_wg[2][CTA_TILE_Q];   // cross warpgroup sync
  };
```

- 通用版本的 union 让 Q nope/pe、K/V（含 P 复用）、O 取最大值；`m_wg` 与 `d_wg` 是独立 union（同一时刻只用其一，因为 `update_mdo_states_` 先用 `m_wg` 归约 max 再算 `o_scale`，`normalize_d_` 用 `d_wg` 归约 sum）。
- `<1,64,CTA_TILE_KV,HEAD_DIM_CKV,HEAD_DIM_KPE,...>` 特化（`:46-60`）：

```
union {
  struct {
    ckv_smem[1][CTA_TILE_KV * HEAD_DIM_CKV];
    kpe_p_smem[1][CTA_TILE_KV * max(HEAD_DIM_KPE, 64)];
    m_wg[2][64]; d_wg[2][64];
    q_smem_pe[64 * HEAD_DIM_KPE];
  };
  q_smem_nope[64 * HEAD_DIM_CKV];
  o_smem[64 * HEAD_DIM_CKV];
};
```

对 `HEAD_DIM_CKV=512, KPE=64, CTA_TILE_KV=32, bf16`：struct 部分 = `ckv 32768 + kpe_p 4096 + m_wg 512 + d_wg 512 + q_pe 8192 = 46080 B`；`q_smem_nope = 64*512*2 = 65536 B`；`o_smem = 65536 B`；union = `max(46080, 65536, 65536) = 65536 B`。**重要**：`q_smem_nope` 与整个 struct（含 ckv/kpe/m_wg/d_wg/q_pe）同址，这是 xcore1000 ctq64 的 Q 分段复用基础：PE 先放进 struct 里的 `q_smem_pe` 并读入 `q_rope_frag`，然后 `sync_threads`，再把 nope 放进 `q_smem_nope`（覆盖整个 union）并读入 `q_nope_frag`，随后 `ckv/kpe` 才能写入同一 union（需 `sync_threads` 保护）。`o_smem` 与 `q_smem_nope` 同址，故 epilogue 写 O 前必须确保 Q 已全部读完；源码在 `write_o` 与 `store` 前后用 `sync_threads`。

- `KernelTraits`（`:62-116`）：

| 字段 | 值 | 说明 |
|---|---|---|
| `NUM_MMA_Q` | `CTA_TILE_Q / 16` | 4（ctq64）或 2（ctq32） |
| `NUM_MMA_Q_PER_WAVE` | 1 | 每 wave 1 个 Q MMA fragment |
| `NUM_MMA_KV` | `CTA_TILE_KV / 16` | 2（kv32） |
| `NUM_MMA_KV_PER_WAVE` | `QK_SHARD ? NUM_MMA_KV/2 : NUM_MMA_KV` | QK_SHARD=true 时 1 |
| `HEAD_DIM_CKV/KPE/ALL` | 512 / 64 / 576 | MLA 576=512+64 |
| `NUM_MMA_D_CKV/KPE` | 32 / 4 | 512/16, 64/16 |
| `NUM_THREADS` | `CTA_TILE_Q_==64 ? 512 : 256` | 与 `nthrs(64, ctq/16, 2)` 一致 |
| `SWIZZLE_MODE_P` | `CTA_TILE_KV>=64 ? k128B : k64B` | kv32 → k64B |
| `SWIZZLE_MODE_Q_NOPE/Q_PE/CKV/KPE/O` | 均 `k128B` | `permuted_smem` 的 k128B 模式 |

### `update_mdo_states_` 的 QK_SHARD 路径

`McFlashInfer/include/flashinfer/attention/mla_utils_base.cuh:498-575`：

```
m_prev = m[0]
if QK_SHARD:
  for mma_kv in 0 .. NUM_MMA_KV/2-1:
      m_local = max(s_frag[mma_kv][0..3]); m[0] = max(m[0], m_local)
  m[0] = max(m[0], shfl_xor_sync(m[0], 32))
  m[0] = max(m[0], shfl_xor_sync(m[0], 16))
  if lane_idx/16 == 0: smem_storage->m_wg[warpgroup_idx][warp_idx_in_wg*16 + lane_idx%16] = m[0]
  sync_threads()
  m[0] = max(m_wg[0][...], m_wg[1][...])
  o_scale = ptx_exp2(m_prev * sm_scale - m[0] * sm_scale)
  d[0] *= o_scale
  for mma_d in 0 .. NUM_MMA_D_CKV/2-1:
      fma_f32x2(&o_frag[mma_d][0], &o_frag[mma_d][0], o_scale)
      fma_f32x2(&o_frag[mma_d][2], &o_frag[mma_d][2], o_scale)
  m_scale = m[0] * sm_scale * -1
  for mma_kv in 0 .. NUM_MMA_KV/2-1:
      fma_f32x2(&s_frag[mma_kv][0], &s_frag[mma_kv][0], sm_scale, m_scale)
      fma_f32x2(&s_frag[mma_kv][2], &s_frag[mma_kv][2], sm_scale, m_scale)
      s_frag[mma_kv][0..3] = ptx_exp2(s_frag[mma_kv][0..3])
else:
  ... full NUM_MMA_KV reduction, shfl_xor 32/16, same O rescale and P update ...
```

要点：

- **QK_SHARD 时两个 warpgroup 各算一半 KV 的 QK**（`NUM_MMA_KV_PER_WAVE=1`），max 通过 `m_wg[warpgroup_idx][warp_idx_in_wg*16 + lane_idx%16]` 交换；`lane_idx/16==0` 的线程写入，写前 `sync_threads()`，读后两个 warpgroup 得到同一个全局 max。这避免了每个 warpgroup 重复计算整块 QK（每 CTA 少一半 QK MMA），代价是一次 `sync_threads()` + smem 512 B。
- `o_scale` 是 base-2 `exp2((m_prev - m)*sm_scale)`；`m` 在 `update_mdo_states_` 中始终是“原始 logit 尺度”（未乘 `sm_scale_log2`），`finalize_m_` 在 epilogue 才把非 `-inf` 的 `m` 乘 `sm_scale_log2`（`:641-652`）。`fma_f32x2` 来自 `McFlashInfer/include/flashinfer/utils.cuh:474-502`，`ptx_exp2` 来自 `McFlashInfer/include/flashinfer/math.cuh:44-60`（MACA 上以 `__builtin_mxc_exp2f`/内建实现，不是软件多项式）。
- 非 SHARD 路径（QK_SHARD=false，用于 `NUM_MMA_KV` 较小或未启用 shard 的特化）在本地先对全部 `NUM_MMA_KV` 求 max，再做 `shfl_xor 32/16`，不做 `m_wg` 交换；`d` 与 `o_frag` 的 rescale 与 SHARD 相同。

### 64b 与 128b 搬运原语

| 原语 | 64b 版本（`mla_utils_64b.cuh`） | 128b 版本（`mla_utils_128b.cuh`） |
|---|---|---|
| 页索引预取 | `prefetch_kv_indices_64b` `:37-98`：`cp_async::load_32b_pred(&kv_page_idx, indices+q, row_mask)`，按 `lane_idx/16 * upcast_size_64b<DTypeKV>()` 算偏移 | `prefetch_kv_indices` `:39-131`：`load_32b_pred(&kv_page_idx, indices+q, row_mask)`，带 `lane_idx%16`/`lane_idx/8` 多布局分支 |
| 寄存器→SMEM 读 | `load_kv_r_partial` `:100-113`：`cp_async::load_64b_pred(frag[mma_d], kv_ptr, row_mask)`，步进 `16*upcast_size_64b<DTypeKV>()` | `load_kv_r_partial` `:133-148`：`cp_async::load_128b_pred(frag[mma_d], kv_ptr, row_mask)`，`frag[mma_d][4]` |
| SMEM 写 | `load_kv_w_partial` `:181-207`：`smem_t.get_permuted_offset_64b<UPCAST_STRIDE_KV>(...)` + `store_64b(...)`，步进 `advance_offset_by_column<16>` | `load_kv_w_partial` `:270-301`：`get_permuted_offset<UPCAST_STRIDE_KV>(...)` + `store_128b(...)`；`LDS_TRANS_ENABLE` 时 `get_permuted_offset<UPCAST_STRIDE_KV, 4>`（`:288-294`） |
| QK | `compute_qk_` `:253-277`：`k_smem.load_64b(k_smem_offset_r[d], k_frag)` + `advance_offset_by_column<16>` | `compute_qk_` `:350-410`：按 `LDS_TRANS_ENABLE`/`USE_LDGBSM` 选择 64b/128b 或 `lds_trans` 路径 |
| PV | `compute_mla_pv` `:311-359`：`p_smem.load_64b`，`ckv_smem.load_64b`，`permute_64bx4(v_frag, perm_v)` | `compute_mla_pv` 对应 128b 版本；`LDS_TRANS_ENABLE` 时读 V 走转置 layout |
| Q 寄存器加载 | `load_q_smem_reg_nope/pe` `:399-417`；`load_q_smem_reg` `:383-397` | `load_q_smem_reg_*` 的 128b 对应版本 |

`McFlashInfer/include/flashinfer/cp_async.cuh:182-241` 的 MACA 封装：`load_128b_pred` → `__builtin_mxc_ldg_b128_predicator`（`:182-189`），`load_32b_pred` → `__builtin_mxc_ldg_b32_predicator`（`:191-197`），`load_64b_pred` → `__builtin_mxc_ldg_b64_predicator`（`:217-224`）；`store_64b_pred`/`store_128b_pred` 分别用 `__builtin_mxc_stg_b64/b128_predicator`（`:226-241`）。`ldg_b128_bsm_predicator`/`ldg_b128_bsm` 在 `:201-215`。这些是“经寄存器”的 pred 加载（`ldg_*_predicator`），不是硬件 cp.async（`Has_cp_async` 恒 false，见主卡纠偏）。

**xcore1500 的 `LDS_TRANS`/`LDGBSM` 开关**：`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:41-42`（multistage）`LDS_TRANS_ENABLE=true, LDGBSM_ENABLE=true`；`:341-342`（1stage）`LDS_TRANS_ENABLE=true, LDGBSM_ENABLE=false`。`get_kv_offset<...,true,true>` 在 `McFlashInfer/include/flashinfer/attention/mla_utils_base.cuh:135-265`，`static_assert(USE_LDGBSM, "Only support ldgbsm.")`（`:142`），且 `LDS_TRANS_ENABLE` 时把 `kv_gmem_offset_r` 以 `lane_idx/32` 异或 1 调整（`:163-167`）；`load_kv_w_partial` 在 `LDS_TRANS_ENABLE` 下使用 `get_permuted_offset<UPCAST_STRIDE_KV, 4>`（`McFlashInfer/include/flashinfer/attention/mla_utils_128b.cuh:288-294`）。`compute_sfm_v`（prefill）与 `compute_mla_pv` 在 `LDS_TRANS_ENABLE` 下按转置布局读取 V，`permute_64bx4` 仅在 64b 路径使用。

## Prefill 内核、Permuted SMEM 与 MMA 原语

### Prefill 调度与 SharedStorage

`McFlashInfer/include/flashinfer/attention/prefill.cuh:318-405`（ragged）、`:450-530`（MLA）、`:553-649`（paged）：

- `cta_tile_q = FA2DetermineCtaTileQ(packed_qo_len, HEAD_DIM_QK > HEAD_DIM_VO)`（`:318`）；`FA2DetermineCtaTileQ` 在 `McFlashInfer/include/flashinfer/utils.cuh:322-327`：`is_mla ? 128 : 64`，与 `avg_packed_qo_len` 无关（原按 `avg_packed_qo_len` 的旧分支已注释，`:331-346`）。
- `num_ctas_per_sm = max_smem_per_sm > (16 * HEAD_DIM_QK * sizeof(DTypeQ) * 16) ? 2 : 1`（`:336,490,590`）；`max_smem_per_threadblock = max_smem_per_sm / num_ctas_per_sm`（`:337,491,591`）。该阈值是 `16*HEAD_DIM_QK*sizeof(DTypeQ)*16`：对 HD=128/bf16 = `16*128*2*16 = 65536`。xcore1000 的 64 KiB `max_smem_per_sm=65536` 不满足 `>`，故 `num_ctas_per_sm=1`；xcore1500 的 128 KiB 满足 `>`，`num_ctas_per_sm=2`。
- `NUM_WARPS_KV = get_num_warps_kv(CTA_TILE_Q) = 1`（`McFlashInfer/include/flashinfer/attention/prefill_utils.cuh:48`）；`NUM_MMA_Q = get_num_mma_q(CTA_TILE_Q) = CTA_TILE_Q / 16 / get_num_warps_q(CTA_TILE_Q)`（`:50-53`）；`NUM_WARPS_Q` 由 `get_num_warps_q` 取 4 或 8（`:36-47`）。
- `DISPATCH_NUM_MMA_KV(CTA_TILE_Q, min(max_num_mma_kv_smem, max_num_mma_kv_reg), NUM_MMA_KV, ...)`（`:350,604`）；`max_num_mma_kv_smem` 由 `max_smem_per_threadblock / (16*HEAD_DIM_QK*sizeof(DTypeQ)) - NUM_MMA_Q*NUM_WARPS_Q` 再除以 `2*NUM_WARPS_KV` 推算（`:346-348,500-502,600-602`）。
- `McFlashInfer/include/flashinfer/attention/prefill_utils.cuh:56-78` 的 `SharedStorageQKVO` 是另一个 union（与 MLA 版不同）：`k_smem[CTA_TILE_KV*HEAD_DIM_QK] + v_smem[CTA_TILE_KV*HEAD_DIM_VO]`、`cta_sync_o_smem/cta_sync_md_smem`（NUM_WARPS_KV==1 时退化为 `float[1]`/`float2[1]`）、`q_smem[CTA_TILE_Q*HEAD_DIM_QK]`、`smem_o[CTA_TILE_Q*HEAD_DIM_VO]` 共处一个 union；`NUM_WARPS_KV==1` 时不需要跨 warpgroup 状态 smem，故 `cta_sync_*` 是占位大小。

### xcore1000 vs xcore1500 prefill kernel

| 项 | xcore1000 | xcore1500 |
|---|---|---|
| ragged 入口 | `batch_prefill_with_ragged_kv_cache_kernel_xc1000`（`McFlashInfer/include/flashinfer/attention/prefill_kernels_xcore1000.cuh:12-393`） | `batch_prefill_with_ragged_kv_cache_kernel_xc1500`（`McFlashInfer/include/flashinfer/attention/prefill_kernels_xcore1500.cuh:12-248`） |
| ctk64 变体 | `..._xc1000_ctk64`（`:433-748`），当 `CTA_TILE_KV==64` 由 `DeviceFunctionSelector<CTA_TILE_KV,false,KTraits>` 选择（`:43`） | 无独立 ctk64 入口；`NUM_MMA_KV` 由 dispatch 选择 |
| paged 入口 | `..._paged_kv_cache_kernel_xc1000`（`:788-1092`） | `..._paged_kv_cache_kernel_xc1500`（`:289-596`） |
| LDS_TRANS / LDGBSM | 无这两个标志；K/V 经 `produce_k_r`/`produce_v_r_` 读寄存器，再 `produce_k_w`/`produce_v_w_` 写 smem；`compute_sfm_v_with_perm` 或 `compute_sfm_v_` | ragged：`LDS_TRANS_ENABLE=true`、`LDGBSM_ENABLE=true`（`:43-44`）；`load_q_global_smem` → `cp_async_bsm_wait<0>` → `load_q_smem_reg`；`produce_kv<false/true>`；`cp_async_bsm_wait<NUM_GROUP_V/K>`；`compute_qk<KTraits,LDGBSM_ENABLE>`；`compute_sfm_v<...,LDS_TRANS_ENABLE,LDGBSM_ENABLE>`（`:197-248`） |
| paged 标志 | 无 LDGBSM/LDS_TRANS；`page_produce_k/page_produce_v` 用预计算 `thr_local_kv_offset`（`:788-1092`） | paged：`compute_sfm_v<KTraits, true, false>`（`:547`），即 `LDS_TRANS_ENABLE=true`、`USE_LDGBSM=false`；`page_produce_k/page_produce_v`（`:542-551`）；注释 `k shares smem with q`（`:444`），故 K 写入前有 `sync_threads()` |
| 同步 | 多处 `sync_threads()` 在 `produce_k_w/v_w` 与 `compute_sfm_v` 之间（`:211,218,232,235,242,263,266,281,309,312,333,351,362,384,389,393`） | `sync_threads()` 在 `:197,232,243,485,512,519,541,550,554`；`cp_async_bsm_wait<0>` 收尾（`:248`） |
| 全局 smem 拷贝 | `copy_global_to_reg` 类同步 ldg 经寄存器写 `sts`；`produce_k_r`/`produce_v_r_` 直接读 gmem 到 frag | `copy_b128_bsm_async`/`page_produce` 类直接 GMEM→SMEM（`__builtin_mxc_ldg_b128_bsm`），`barrier_gvm`/`arrive_gvmcnt` 同步 |

### Permuted SMEM

`McFlashInfer/include/flashinfer/permuted_smem.cuh:32-179`：

- `SwizzleMode { k64B, k128B }`（`:32-35`）；`b128_t = uint4`，`upcast_size<T>() = 16/sizeof(T)`，`upcast_size_64b<T>() = 8/sizeof(T)`（`:37-52`）。
- `get_permuted_offset<stride, rows=8>(i,j)`（`:72-86`）：
  - `k128B`：`rows==4` 时 `i*stride + (j ^ (i % rows)) * 2`（`lds_trans_4x16_b64` 用）；否则 `i*stride + (j ^ (i % rows))`。
  - `k64B`：`static_assert(stride==4)`；`i*stride + (j ^ ((i/2) % 4))`。
- `get_permuted_offset_64b<stride, rows=16>(i,j)`（`:88-107`）：`k128B` `rows==4` → `i*stride + (j^(i%rows))*4`；`rows==8` → `*2`；`rows==16` → `+ (j^(i%rows))`；`k64B` `static_assert(stride==8)` → `i*stride + (j ^ ((i/2)%8))`。
- `get_64bx4_offset<stride>(i,j)`（`:109-113`）：`static_assert(k128B)`；`i*stride*4 + j`。
- `get_swizzle_offset<enable_lds_trans>(offset,i,j)`（`:117-126`）：`k128B` 专用；`enable_lds_trans ? offset + i*8 + (j ^ (i%4))*2 : offset + i*8 + j ^ i`。`get_swizzle_offset_64b`（`:129-138`）：`enable_lds_trans ? offset + i*16 + (j ^ (i%4))*4 : offset + i*16 + j ^ i`。
- `advance_offset_by_column<step_size>(offset, step_idx)`（`:140-159`）：`k128B` `step=2` → `(offset ^ (0x2 + (0x4*(step_idx%2==1)))) + (step_idx%4==3)*8`；`step=4` → `(offset ^ 0x4) + (step_idx%2==1)*8`；`step%8==0` → `offset+step`。`k64B` `static_assert(step==2)` → `(offset ^ 0x2) + (step_idx%2==1)*4`。
- `advance_offset_by_row<step_size,row_stride>(offset)`（`:161-174`）：`k128B` → `offset + step*row_stride`；`k64B` `step==4` → `(offset ^ 0x2) + step*row_stride`，`step%8==0` → `offset + step*row_stride`。
- `ldmatrix_m8n8x4(offset,R)`（`:176-179`）调用 `mma::ldmatrix_m8n8x4`；MACA 分支的 `mma.cuh` 是否提供同名 ldmatrix 封装需以 `McFlashInfer/include/flashinfer/mma.cuh:1-300` 的 `#if` 分支为准（本卡只确认 permuted_smem 的调用点）。

这些公式是 **XOR 双射**：`j ^ (i % rows)` 与 `j ^ ((i/2)%... )` 均为按位异或，具有自逆性；因此写侧与读侧只要使用同一 `stride`/`rows`/`swizzle_mode` 与同一坐标映射即可还原。`k64B` 的 `stride==4`/`8` 是编译期强约束，不能与 `k128B` 混用。

### `frag_layout_swizzle.cuh`

`McFlashInfer/include/flashinfer/frag_layout_swizzle.cuh:25-41`：

- `frag_layout_swizzle_16b_to_8b(uint32_t x)`：两次 `__shfl_xor_sync(0xffffffff, x, 0x1/0x2)` + `__byte_perm(x, tmp, (threadIdx.x & 0x1/0x2)==0 ? 0x5410 : 0x3276)`。把 16-bit lane pair 重排为 8-bit 元素布局，用于低精度 MMA fragment 从 16b 到 8b 的布局转换。
- `frag_layout_swizzle_16b_to_8b_trans(uint32_t x)`：三次 `__shfl_xor_sync(..., 0x4/0x8/0x10)` + `__byte_perm` 掩码 `0x6420/0x3175` 与 `0x5410/0x3276`，是转置布局的 8b fragment 重排。
- 这些函数只依赖 `threadIdx.x` 低位做 lane 交换/字节置换，不改变数值；在 MACA 的 64-lane wave 上，`__shfl_xor_sync(0xffffffff, ...)` 的 mask 位宽是 32-bit，源码未对此做 64-lane 适配说明（实际硬件语义需上机/编译验证，不能按 32-lane warp 外推）。

### MACA MMA 内建

`McFlashInfer/include/flashinfer/mma.cuh:457-477,577-599`：

- `mma_sync_m16n16k16_row_col_f16f16f32` 的 `#else` 分支（未定义 `FLASHINFER_MMA_F16F16F32_M16N8K16_ENABLED` 时）：`half` 用 `__builtin_mxc_mma_16x16x16f16(b, a, {C[0..3]})`（`:458-468`），其他（bf16）用 `__builtin_mxc_mma_16x16x16bf16(b, a, {C[0..3]})`（`:469-476`）；`VectorType = __NATIVE_VECTOR__(2, uint32_t)`，A/B 各 2 个 uint32。
- `m16k32_rowsum_f8f8f32` 的 MACA 分支同样用 `__builtin_mxc_mma_16x16x16f16/bf16` 加 `ones` 向量求行和（`:577-599`）。`#if defined(FLASHINFER_MMA_F16F16F32_M16N8K16_ENABLED)` 分支则是 `mma.sync.aligned.m16n8k16` 汇编路径（`:303-456,526-576`），在 MACA 构建中是否定义需查编译配置；本卡只把 `#else` 内建分支作为 MACA 实际路径引用，不把 m16n8k16 路径当作 MACA 行为。

### 同步原语

`McFlashInfer/include/flashinfer/utils.cuh:405-421`：

```
sync_threads():              __builtin_mxc_arrive_bsmcnt(0); __builtin_mxc_barrier_ex(4);
sync_threads<N=0, M=4>():    __builtin_mxc_arrive_bsmcnt(N); __builtin_mxc_barrier_ex(M);
cp_async_bsm_wait<N>():      __builtin_mxc_arrive_gvmcnt(N); __builtin_mxc_barrier_ex(4);
```

`permute_64bx4`（`McFlashInfer/include/flashinfer/utils.cuh:423-443`）用 `__builtin_mxc_byte_perm` 做 64b×4 元素重排（与 xcore1000 PV 的 `permute_64bx4` 对应，见 `McFlashInfer/include/flashinfer/attention/mla_utils_64b.cuh:347`）。注意 `barrier_ex(4)` 是 FI 的固定 barrier id；FA 默认用 2、部分 xcore1500 内核用 4（主卡纠偏），跨仓不能假定 barrier id 相同。

## 技巧与陷阱（Trick 五问）

| 技巧 | ① 收益 | ② 代价 | ③ 数学/精度 | ④ 何时变负 | ⑤ 作用层级 |
|---|---|---|---|---|---|
| `MLAPlan` MinHeap + `short_chunks` 延后 | 长 KV 块先贪心分摊到各 cluster，短块最后统一回填，减少大块被短块切碎导致的负载不均；`cost=2*qo+kv` 让 Q 行成本高于 KV 行 | host 端 `std::vector` 与 `aligned_alloc_offset` 每个 plan 都重建；`max_total_num_works=32768` 固定上限；`short_chunks` 额外保存 `ClusterInfo` | 无浮点运算；切分只改变工作分配与 `num_splits` 数量，从而改变浮点求和顺序 | 极端长尾 batch（很多短 KV 请求）使 `short_chunks` 很大；`merge_cta_counter>num_sm` 会触发 CHECK 失败；`avg_packed_qo_len>64` 且 `cta_tile_q=32` 时 cluster_size=4，`num_blks_y=num_sm/4` 丢掉余数 SM | host |
| 128 KiB 选 2-stage/QK_SHARD，64 KiB 选 1-stage | 128 KiB 上双缓冲 KV 隐藏 HBM 延迟，QK_SHARD 让两个 warpgroup 各算一半 QK 省一半 MMA；64 KiB 用单缓冲省 smem | 2-stage 多占一份 ckv/kpe；QK_SHARD 需 `m_wg` 交换 + `sync_threads`；1-stage 无预取，K 延迟暴露 | 无；`m_wg` 交换只改变 max 归约的求和/比较顺序 | 小 batch/短 KV 时 2-stage 的 prefetch 收益下降；64 KiB ctq32 时 256 线程、4 wave 的占用与 512 线程不同，需实测 | kernel/CTA |
| `SharedStorageQKVO` union 同址复用 | 让 Q/O/K/V/P 共享一块 smem，把 <1,64> 压到 65536 B；q_smem_nope 与 ckv/kpe/q_pe 同址支持 Q 分段加载 | union 成员同时活跃会数据竞争；必须精确插入 `sync_threads`（load Q 后、写 K 前、写 O 前） | 无 | 任何跳过 `sync_threads` 的重排都会静默错数；`o_smem` 与 `q_smem_nope` 同址，若 write_o 提前覆盖未读完的 Q 会错 | CTA |
| `state_t` 合并 + `cp_async` 多 stage（cascade） | `(m,d,o)` 合并是结合、有单位元的操作，可顺序合并任意索引集；多 stage `cp_async` 把 V 读与 merge 重叠 | `state_t` 每线程 `vec_size` 个 float；大索引集 kernel 需 `num_smem_stages*bdy*head_dim` 的 smem 与 `bdx`/`bdy` 约束 | `exp2(m_prev-m)` 与 `exp2(other_m-m)` 的 base-2 平移；`__fdividef` 与普通除法精度略异；索引集顺序改变不保证 bitwise | `num_index_sets` 很小时 `state_t` 初始化与 `threadblock_sync_state` 的固定开销占优；`num_smem_stages` 过大受 smem 限制 | CTA/线程 |
| `permuted_smem` XOR 双射 + `frag_layout_swizzle` | 无 bank conflict 的 128b/64b 存取；`frag_layout_swizzle` 用 shfl+byte_perm 在寄存器里换 16b↔8b 布局，避免额外 smem 往返 | 每个元素地址需算 XOR/位运算；`k64B` 的 `stride==4/8` 是编译期硬约束；`frag_layout_swizzle` 的 `__shfl_xor_sync` 掩码是 32-bit，64-lane wave 语义待验证 | 双射 XOR 与字节置换不改变数值；但 `i % rows`/`(i/2)%8` 必须与写入侧完全一致 | 小 tile 时地址计算占比高；`k128B`/`k64B` 混用或 `rows` 参数错会静默读错 | 线程/CTA |
| `fma_f32x2` + `ptx_exp2` 的 online softmax | 一条 packed FMA 做 2 个 FP32；`o_scale` 与 `m_scale` 预计算后复用，减少重复乘加 | 依赖 `__NATIVE_VECTOR__(2,float)` 与硬件 exp2 近似；`m` 保持原始 logit 尺度直到 epilogue，调用方需知道 `finalize_m_` 的 `sm_scale_log2` 转换 | `exp2((m_prev-m)*sm_scale)` 的 FMA 融合改变舍入；`ptx_exp2` 非 IEEE 正确舍入 | `m_prev==-inf` 时 `m_prev*sm_scale` 可能产生 NaN？源码 `QK_SHARD` 分支用 `m_prev*sm_scale - m*sm_scale`，首轮 `m_prev=-inf` 且 `m` 也 `-inf` 的全 mask 情况需依赖 `Check_inf`/`logits_mask_` 保证；本卡未实测极端 all-masked | 线程 |

## 纠偏与适用边界

1. **`MLAPlanInfo` 报错文案与字段数不一致**：`FromVector` 检查 `vec.size() != 19`，但错误信息写 `should be 18`（`McFlashInfer/include/flashinfer/attention/scheduler.cuh:1037-1041`）；调用方解析 plan 向量时以 19 个字段为准。
2. **`MLAPlan` 的 cost 是 host 端启发式，不能由 kernel 重排**：`cluster_idx` 与 work 顺序在 host 枚举中固定，kernel 只按 `work_indptr[blockIdx.y]..work_indptr[blockIdx.y+1]` 顺序执行；`min`/`max` 与 `partial_o_nnz` 布局也由 host 写死，不能在 device 端动态改 work 顺序而不改 `merge_*` 偏移。
3. **`q_smem_nope` 与 Q_pe/ckv/kpe 同址（<1,64> 特化）**：不是“额外分配 65536 + 46080”，而是 union 取 max；任何把 `q_smem_nope` 当作独立缓冲并与 `q_smem_pe` 同时使用的改动都会超出 65536 B 并破坏 smem 预算。
4. **`m_wg` 与 `d_wg` 是同一 union 的两个成员**：同一时刻只能用一个；`update_mdo_states_` 用 `m_wg` 做 max 交换、`normalize_d_` 用 `d_wg` 做 sum 交换，调用顺序由 kernel 保证。把二者当独立缓冲会多算 512 B，且同时写会互相覆盖。
5. **`QK_SHARD=false` 路径不经过 `m_wg`**：非 shard 时每个 warpgroup 计算全量 `NUM_MMA_KV` 的 QK，`update_mdo_states_` 只在 warp 内/线程内归约，不写 smem；不能把 SHARD 的同步开销套到非 shard 配置。
6. **`frag_layout_swizzle` 的 32-bit shuffle mask**：源码使用 `__shfl_xor_sync(0xffffffff, ...)` 与 `threadIdx.x & 0x1/0x2/0x4/0x8/0x10`；在 64-lane wave 上是否只对低/高半 warp 生效、是否需要 64-bit mask，源码无说明，需编译/上机确认；本卡不将其行为外推为 MACA 全 wave 语义。
7. **`cp_async::pred_load` 的 MACA 映射未在 `McFlashInfer/include/flashinfer/cp_async.cuh:182-241` 直接给出**：`cascade.cuh` 的 `cp_async::pred_load` 与 `commit_group`/`wait_group` 是该命名空间的独立 API；本卡只确认调用点，不把它等同于 `load_128b_pred`。
8. **`prefill` 的 `cta_tile_q=128` 仅用于 MLA**：`FA2DetermineCtaTileQ` 对 `is_mla=true` 返回 128，与 `avg_packed_qo_len` 无关；`HEAD_DIM_QK > HEAD_DIM_VO` 才判定 MLA。非 MLA 的 prefill 仍为 64。

## 源码证据（固定 HEAD）

| 仓库 | 快照 | 40-char HEAD | 关键路径与行段 |
|---|---|---|---|
| `McFlashInfer` | `maca-deepdive-mcflashinfer-4d23f89f` | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/include/flashinfer/attention/scheduler.cuh:780-790,983-1075,1077-1388`；`McFlashInfer/include/flashinfer/attention/heap.h:30-62`；`McFlashInfer/include/flashinfer/attention/mla.cuh:21-109` |
| `McFlashInfer` | `maca-deepdive-mcflashinfer-4d23f89f` | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/include/flashinfer/attention/mla_utils_base.cuh:24-116,120-265,459-575,607-697,700-894`；`McFlashInfer/include/flashinfer/attention/mla_utils_64b.cuh:18-113,132-235,253-417`；`McFlashInfer/include/flashinfer/attention/mla_utils_128b.cuh:18-131,173-345,347-432` |
| `McFlashInfer` | `maca-deepdive-mcflashinfer-4d23f89f` | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1000.cuh:14-283,286-501`；`McFlashInfer/include/flashinfer/attention/mla_kernels_xcore1500.cuh:14-311,313-600`；`McFlashInfer/include/flashinfer/attention/cascade.cuh:25-135,156-236,250-317,337-516`；`McFlashInfer/include/flashinfer/attention/state.cuh:28-79` |
| `McFlashInfer` | `maca-deepdive-mcflashinfer-4d23f89f` | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/include/flashinfer/attention/prefill.cuh:318-405,450-530,553-649`；`McFlashInfer/include/flashinfer/attention/prefill_utils.cuh:36-115`；`McFlashInfer/include/flashinfer/attention/prefill_kernels_xcore1000.cuh:11-393,433-748,788-1092`；`McFlashInfer/include/flashinfer/attention/prefill_kernels_xcore1500.cuh:11-248,289-596`；`McFlashInfer/include/flashinfer/permuted_smem.cuh:32-179`；`McFlashInfer/include/flashinfer/frag_layout_swizzle.cuh:25-41`；`McFlashInfer/include/flashinfer/mma.cuh:457-477,577-599`；`McFlashInfer/include/flashinfer/utils.cuh:302-421,474-502`；`McFlashInfer/include/flashinfer/cp_async.cuh:182-241`；`McFlashInfer/include/flashinfer/math.cuh:44-63` |

## 未决问题与验证边界

- **上机未验证**：`MLAPlan` 的切分质量、cluster 协作与 merge 耗时、cooperative launch 的占用、`SharedStorageQKVO` 的精确占用均无实测；`smem_limit_per_sm` 在 C500/C550/C600-U 上的实际值需查询，不能由产品名推断。
- **`<1,64>` 特化的生命周期**：`q_smem_nope` 与 `ckv_smem/kpe_p_smem/q_smem_pe` 同址；源码在 `load_q_partial`、`load_q_smem_reg_*`、`load_kv` 之间有 `sync_threads`，但未在每一处组合验证（尤其 `q_len` 很短/空 work 时）；需做代码级竞态审查或用设备端竞态检测工具验证。
- **QK_SHARD 与 `m_wg`/`d_wg` 的边界**：`m_wg` 写入条件 `lane_idx/16==0`，读回 `m_wg[0]`/`m_wg[1]`，`warp_idx_in_wg*16 + lane_idx%16` 的索引范围依赖 `NUM_WARPS_Q` 与 `CTA_TILE_Q/16` 的关系；`cta_tile_q=32` 时 `warpgroup_idx` 数量与 `m_wg[2]` 的上界未逐一验证。
- **`cascade.cuh` 的 `cp_async` 在 MACA 的指令映射**：`pred_load`/`commit_group`/`wait_group` 未在 `McFlashInfer/include/flashinfer/cp_async.cuh:182-241` 中直接看到定义，实际映射需查完整 `cp_async.cuh` 或编译器；本卡只把调用点作为源码事实。
- **prefill 的 `ctk64` 路径**：`xc1000_ctk64` 只在 `CTA_TILE_KV==64` 时启用，与 `NUM_MMA_KV` dispatch 的关系、以及 paged xc1000 的 `kv_chunk_size` 计算（`McFlashInfer/include/flashinfer/attention/prefill_kernels_xcore1000.cuh:850`）未逐行核对。
- **`frag_layout_swizzle` 的 64-lane 行为**：`__shfl_xor_sync` 使用 32-bit mask，与 MACA wave=64 的对应关系未在 CI/上机验证；本卡明确不把其语义外推到 xcore1500/1600。
- **关联卡**：[maca-attention-mla-pipelines-and-scheduling](maca-attention-mla-pipelines-and-scheduling.md)、[maca-reduce-norm-softmax-topk-collectives](maca-reduce-norm-softmax-topk-collectives.md)、[flashmla](../operators/flashmla.md)、[paged-attention](../operators/paged-attention.md)、[persistent-kernels](persistent-kernels.md)。
