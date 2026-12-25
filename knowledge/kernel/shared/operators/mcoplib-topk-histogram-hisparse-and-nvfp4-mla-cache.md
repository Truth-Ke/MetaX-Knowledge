---
type: Operator
title: 'mcoplib TopK 直方图、HiSparse 热缓存与 NVFP4 DS MLA KV Cache：四区间选择、稳定 tie 与 MACA 可达性'
description: 'mcoplib@39511c53 选择与 KV 算子契约审计：persistent_topk 四区间（trivial、≤8192 2048-bin half、≤32768 256-bin+4 轮、>32768 多 CTA）、FilteredTopK（12-bit 4096-bin 寄存器直方图/5K 双缓冲）、sampled_topk（4096 采样、8192 容量、144KiB 门槛）、region_topk_ids 四模式与 MACA 64-lane ballot、HiSparse hash/LRU 与 gather、nvfp4_ds_mla 352 B 布局与 SM100 门控、paged/merge/dcp_stable_topk 的 lane 边界；status draft。'
tags:
- task.implementation
- task.lookup
- topic.operators
- topic.kv_cache
- topic.quantization
- topic.attention
- topic.data_movement
- topic.precision
- topic.hardware
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
aliases:
- mcoplib TopK 直方图与持久化选择
- region_topk_ids 稳定区域 TopK
- HiSparse 热缓存换入内核
- NVFP4 DS MLA KV Cache 布局
- DCP stable_topk_from_gathered_candidates
sources:
- key: topk-hist
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/topk_histogram_4096.cuh#L1-L537
  locator: op/vllm/topk_histogram_4096.cuh
  role: implementation
- key: persistent-topk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/persistent_topk.cuh#L1-L1657
  locator: op/vllm/persistent_topk.cuh
  role: implementation
- key: topk-host
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/topk.cu#L1-L369
  locator: op/vllm/topk.cu
  role: primary
- key: sampled-topk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/sampled_topk.cuh#L1-L253
  locator: op/vllm/sampled_topk.cuh
  role: implementation
- key: region-topk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/region_topk_ids.cu#L1-L944
  locator: op/vllm/region_topk_ids.cu
  role: implementation
- key: hisparse-kernels
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/hisparse_kernels.cu#L1-L1448
  locator: op/vllm/hisparse_kernels.cu
  role: implementation
- key: nvfp4-kernels
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/nvfp4_ds_mla_cache_kernels.cu#L1-L271
  locator: op/vllm/nvfp4_ds_mla_cache_kernels.cu
  role: implementation
- key: attn-kernels
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/attention/attention_kernels.cuh#L1-L664
  locator: op/vllm/attention/attention_kernels.cuh
  role: implementation
- key: merge-attn
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/attention/merge_attn_states.cu#L1-L362
  locator: op/vllm/attention/merge_attn_states.cu
  role: implementation
- key: dcp-stable-topk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/attention/dcp_stable_topk.cu#L1-L956
  locator: op/vllm/attention/dcp_stable_topk.cu
  role: implementation
- key: bindings-hisparse
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/torch_bindings.cpp#L259-L314
  locator: op/vllm/torch_bindings.cpp
  role: primary
- key: cmake-vllm
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L204-L285
  locator: CMakeLists.txt
  role: constraint
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: persistent-topk-rows
  operator: persistent_topk
  match:
    logits: float32 [rows, stride] stride(1)=1
    lengths: int32 [rows]
    topk: '512 | 1024 | 2048'
    output: int32 [rows, topk]
  pending:
  - determinism_tie_order
  - output_order_not_score_sorted
  - cooperative_residency_occupancy
  boundary: 'seq_len clamp 到 min(stride,max_seq_len)；FilteredTopK 需 optin>=59,392 B、sampled 需 >=144 KiB；多 CTA 需 len>32768 且 workspace>=num_groups*3088 B。'
  semantics: 'len<=TopK 填 0..len-1/-1；<=8192 用 2048-bin 11-bit half+4 轮精炼；<=32768 用 256-bin coarse+4096 项双缓冲+4 轮；>32768 多 CTA 4 轮 8-bit radix。超阈值与末位并列由 atomicAdd 写入，输出非分数有序且并列不稳定。'
  evidence:
  - topk-host
  - persistent-topk
- id: region-topk-ids
  operator: region_topk_ids
  match:
    logits: float32 [rows, seq_regions] stride(1)=1
    lengths: int32 [rows] contiguous
    topk: int32 >= 0
    output: int32 [rows, topk]
  pending:
  - determinism_tie_order
  - candidate_cache_unreachable_for_rows_gt_64
  - triton_dsl_equivalence
  boundary: 'topk>=seq_regions 走 fill_all；USE_MACA 时 kWaveSize=64 且 mask 64-bit，否则 32。'
  semantics: '单 CTA/行。topk==512 且 regions>=4096 用 1024-bin coarse，桶超 3072/4096 项回退整行；rows<=56 且 regions>=18000 缓存候选；rows<=32 且 regions<=3072 缓存 radix keys；visible==topk+1 直接最小规约。tie 按较小 id，64-bit ballot 前缀固定顺序输出。'
  evidence:
  - region-topk
- id: hisparse-hot-buffer
  operator: hisparse_resolve_residency / hisparse_gather_plan / hisparse_gather_compact / hisparse_invalidate_written_slots
  match:
    host_cache: pinned CPU 2D [host_rows, row_bytes]
    hot_cache: CUDA 2D staging 或 3D paged
    indices: int32 CUDA [num_rows, top_k]
    row_bytes: '% 16 == 0'
    hot_size: top_k <= hot_size <= 32768
  pending:
  - pinned_host_bandwidth_on_maca
  - lru_eviction_policy_equivalence
  - zero_row_semantics
  boundary: 'region_stride==hot_size；smem_bytes=4*(2*hash_size+2*(nbc+1)+5+nbc)+2*hot_size <= device optin；C500 64 KiB 限制可行 union/hot 组合。'
  semantics: 'resolver 用开放寻址 hash（max_union_rows+1）合并同请求连续行，按 LRU 分命中/淘汰（int16），miss 按首次引用逆序分配；gather_plan 以列 warp 从 pinned host_cache 16B 拷贝 miss 行（g>=host_rows 写零）；gather_compact 拷 compact 行；invalidate 将等于 written_slots 的项置 -1。'
  evidence:
  - hisparse-kernels
- id: nvfp4-ds-mla-cache
  operator: concat_and_cache_mla / cp_gather_and_upconvert_nvfp4_kv_cache
  match:
    kv_c: bfloat16 [tokens, 512]
    k_pe: bfloat16 [tokens, 64]
    kv_cache: uint8 [blocks, block_size, 352]
    dst: bfloat16 [total_tokens, 576]
  pending:
  - maca_sm100_gate
  - fp16_intermediate_rounding
  - cmake_enable_nvfp4_not_set
  boundary: 'entry 352 B=[0,256) e2m1 NoPE+[256,320) e4m3 RoPE+[320,352) 32×e4m3 scale（按 8*(s&3)+(s>>2) 置换）；host 需 !USE_ROCM && ENABLE_NVFP4_SM100 且 major==10，本快照 CMake 未定义该宏。'
  semantics: 'writer 64 thr/token：warp0 32 lane 各管 16 个 NoPE 元素，sf=e4m3(max(amax/6,2^-9))，q=round(x/sf)，8B 写 16 个 e2m1；warp1 转 RoPE。reader 每 token 32-lane warp：8B e2m1×scale 经 FP16 乘法转 bf16，RoPE 转 bf16。NATIVE_CVT=0 时 __trap()。'
  evidence:
  - nvfp4-kernels
- id: dcp-stable-topk
  operator: stable_topk_from_gathered_candidates / stable_topk_gathered
  match:
    gathered: float32 [rows, candidates, 2] (score, token_id)
    topk: int32 >= 0
    out: int32 [rows, topk]
  pending:
  - tie_order_between_two_ops
  - cross_stream_workspace_contract
  - max_smem_candidates_boundary
  boundary: 'gathered 连续 [rows,n,2]；out 行不重叠且不 alias；n==0 填 -1；stable_topk_gathered 与 stable_topk_from_gathered_candidates 是两份实现。'
  semantics: 'dcp 版用 64-bit key=(ordered<<32)|~id；stream（Items 4/8/16/32）、SMEM（n<=chunk_cap）、split-K（chunk 偶数 1024..2048、staging<=128 MiB）三路径；warp64_select_bin 在 256-bin 上选阈值。persistent_topk.cuh 版为 1024 线程、1024-bin、7 轮 radix。'
  evidence:
  - dcp-stable-topk
variants: []
claims:
- id: topk-family-contract
  kind: declaration
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - topk-host
  - persistent-topk
  - region-topk
  - hisparse-kernels
  - nvfp4-kernels
  - attn-kernels
  - merge-attn
  - dcp-stable-topk
  - cmake-vllm
  note: 六个 host TU 均在 VLLM_EXT_SRC 无条件列出；hisparse 与 topk.cu 主体在 USE_ROCM 条件内；nvfp4 TU 无条件编译但宏未定义导致调用抛错、kernel 内 trap。
- id: topk-regime-dispatch
  kind: code
  section: Shape-Regime 与分派切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - topk-host
  - persistent-topk
  - sampled-topk
  - topk-hist
  - region-topk
  - hisparse-kernels
  - merge-attn
  - dcp-stable-topk
  - nvfp4-kernels
  note: 主机按 rows/max_seq_len/optin 选 sampled、FilteredTopK 或 persistent；kernel 按 seq_len 选四区间；region 按 topk/rows/regions 选模式；paged/merge/dcp/nvfp4 各有独立分派。
- id: topk-resource-timing
  kind: code
  section: 硬件约束方程与执行时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - topk-hist
  - persistent-topk
  - sampled-topk
  - region-topk
  - hisparse-kernels
  - dcp-stable-topk
  - attn-kernels
  - merge-attn
  - nvfp4-kernels
  note: 给出 decode 64 KiB、medium 35,968 B、large 2,080 B、FilteredTopK 40 KB 动态与 59,392 B 门槛、sampled Storage>78 KB 与 host 40,960 B 不一致、region/hisparse/paged/merge/dcp/nvfp4 字节方程。
- id: topk-trick-tradeoffs
  kind: code
  section: Trick 五问速记表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - topk-hist
  - persistent-topk
  - region-topk
  - hisparse-kernels
  - dcp-stable-topk
  - merge-attn
  - nvfp4-kernels
  note: 逐项给出省资源、代价、数值语义与失效条件：half-bin 精炼、12-bit 直方图、双缓冲回退、采样回退、多 CTA barrier、region coarse、MACA ballot、HiSparse、NVFP4、merge、DCP stub。
- id: topk-open-boundary
  kind: code
  section: 未决问题与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - topk-host
  - sampled-topk
  - region-topk
  - nvfp4-kernels
  - hisparse-kernels
  - dcp-stable-topk
  - cmake-vllm
  note: 未编译、未上机；列出 sampled 尺寸不一致、输出顺序/tie、region 可达性、hisparse 64 KiB 与 pinned 带宽、NVFP4 CMake/trap、paged 32-lane、DCP multimem 等未决项。
---

## 核心结论

- **算子族与绑定**：`topk.cu` 暴露 `persistent_topk`（k=512/1024/2048）与 `stable_topk_gathered`；`region_topk_ids.cu` 暴露 `region_topk_ids`；`hisparse_kernels.cu` 暴露 4 个 HiSparse op（绑定在 `#ifndef USE_ROCM` 内）；`attention/paged_attention_v1.cu`、`v2.cu`、`merge_attn_states.cu` 暴露 paged attention/合并；`attention/dcp_stable_topk.cu` 另暴露 `stable_topk_from_gathered_candidates`。全部源在 `VLLM_EXT_SRC` 无条件列出，未见 `#if 0` 或 NVIDIA 专属门控（`mcoplib/CMakeLists.txt:213-273`、`mcoplib/op/vllm/torch_bindings.cpp:395-417`）。
- **TopK 主内核四区间**：1024 线程（16 waves）单块按 `seq_len` 选：`<=TopK` 填 `0..len-1/-1`；`<=8192` 用 2048-bin（FP16 有序 key>>5，11-bit）+4 轮 8-bit 精炼；`<=32768` 用 256-bin coarse + 4 轮精炼、4096 项双缓冲；`>32768` 多 CTA 4 轮 8-bit radix、`RadixRowState` 三缓冲 + spin barrier（`mcoplib/op/vllm/persistent_topk.cuh:841-927`、`mcoplib/op/vllm/persistent_topk.cuh:633-760`）。主机 `rows>64 && max_seq_len>=kMinSampledLength<K> && optin>=144 KiB` 走 `sampled_topk_kernel`；`rows>32 && optin>=59,392 B` 走 `FilteredTopKRaggedTransform`（单 CTA/行、1024 线程、40 KB 动态 SMEM）；其余 persistent（`mcoplib/op/vllm/topk.cu:43-73`）。
- **FilteredTopK 与并列处理**：`len<=32768` 调 `histogram_4096_topk<MAX_K,12,8>`：每线程 8 个 `float4`（32 元素、128 B 寄存器），12-bit 4096-bin 直方图；并列 ≤32 用 warp ballot 全比较、≤64 每线程 2 tie、更大走 4 轮 256-bin `tie_handle`（tie 较小 index 稳定）；`len>32768` 用 8-bit coarse + 4 轮精炼与 5K 双缓冲（40,960 B），溢出时 `CheckOverflow=false` 回退整行（`mcoplib/op/vllm/topk_histogram_4096.cuh:290-523`、`mcoplib/op/vllm/persistent_topk.cuh:1034-1045`、`mcoplib/op/vllm/persistent_topk.cuh:1180-1235`）。
- **region_topk_ids 稳定选择**：单 CTA/行，threads 取 1024（rows≤56）/512（rows≤64 或 `topk==512 && regions<=1024`）/256；`topk==512 && regions>=4096` 用 1024-bin coarse（`ordered_float_key` 高 10 bit），桶超 3072（256 线程）或 4096（≥512 线程）项回退整行；`regions>=18000` 可在 rows≤56 缓存候选 keys；`regions<=3072` 可在 rows≤32 缓存全部 radix keys；`visible==topk+1` 直接规约最小项；否则 4 轮 256-bin radix，最终按有序 key 与较小 id 稳定，前缀用 64-bit ballot（`USE_MACA` 时 wave=64）（`mcoplib/op/vllm/region_topk_ids.cu:48-126`、`mcoplib/op/vllm/region_topk_ids.cu:155-211`、`mcoplib/op/vllm/region_topk_ids.cu:832-902`）。
- **HiSparse 热缓存协议**：`hisparse_resolve_residency_kernel`（`__launch_bounds__(1024)`）单 CTA 解析一个请求连续行：动态 SMEM 建开放寻址并集 hash（容量 `max_union_rows+1`，Knuth 乘 2654435761），按 LRU 分命中/可淘汰（int16 槽），miss 按 `(row,top-k)` 首次引用逆序分配；`gather_plan`（1024 线程）以列 warp 从 pinned `host_cache` 16B 拷贝 miss 行到 `hot_cache`（`g>=host_rows` 写零）；`gather_compact`（512 线程）只拷 compact miss 行；`invalidate_written_slots`（256 线程）把等于 `written_slots` 的 `device_global_indices` 项置 -1（`mcoplib/op/vllm/hisparse_kernels.cu:298-755`、`mcoplib/op/vllm/hisparse_kernels.cu:763-819`、`mcoplib/op/vllm/hisparse_kernels.cu:856-883`）。
- **NVFP4 DS MLA 与可达性**：352 B/token = 512×e2m1 NoPE（2/byte，低 nibble 偶数元素）+ 64×e4m3 RoPE（无缩放）+ 32×e4m3 NoPE scale（每 16 元素一个，按 `8*(s&3)+(s>>2)` 置换）；writer 每 token 64 线程，reader 每 token 一个 32-lane warp 输出 `[tokens,576]` bf16（FP16 乘法后转 bf16）。本快照 CMake 未定义 `ENABLE_NVFP4_SM100`/`ENABLE_NVFP4_SM120`，`cache_kernels.cu` 的 nvfp4 分支全部落入 `TORCH_CHECK(false)`；`nvfp4_ds_mla_cache_kernels.cu` 仍被无条件编译，但 `VLLM_NVFP4_NATIVE_CVT=0` 时 kernel 执行 `__trap()`；torch 绑定无条件注册（`mcoplib/op/vllm/nvfp4_ds_mla_cache_kernels.cu:24-53`、`mcoplib/op/vllm/cache_kernels.cu:1440-1523`、`mcoplib/op/vllm/cache_kernels.cu:2429-2494`、`mcoplib/op/vllm/torch_bindings.cpp:860-873`）。
- **Attention/DCP 的 lane 与数值语义**：`attention_kernels.cuh` 从 `cuda_compat.h` 取 `WARP_SIZE=32`（与 C500 64-lane wave 不同），paged v1/v2 用 128 线程与 `THREAD_GROUP_SIZE=max(32/BLOCK_SIZE,1)`；`merge_attn_states` 用 `out=(p*exp(p_lse-m)+s*exp(s_lse-m))/sum`，`p_lse=s_lse=-inf` 时输出 prefix 与 `-inf`，可选 FP8；`dcp_stable_topk.cu` 以 `warp64_select_bin` 按 64-lane 归约，key 保留 -0/NaN 位模式并按较小 id 稳定；`dcp_direct_common.cuh` 的 multimem/release 在 MACA 为普通 `*ptr=value`，`load_acquire_system`=load+`__threadfence_system()`，自旋上限 1e8 次（`mcoplib/op/vllm/attention/merge_attn_states.cu:100-203`、`mcoplib/op/vllm/attention/dcp_stable_topk.cu:32-87`）。

## Shape-Regime 与分派切换表

| Shape/Regime 或配置区间 | 硬件瓶颈 | Tile/块/协议参数 | 调度/流水策略 | 源码切换条件 |
|---|---|---|---|---|
| persistent：rows≤32 或 optin<59,392 | SMEM 与协同 barrier 驻留 | 1024 thr=16 waves；动态 smem≥64 KiB | 每组 `ctas_per_group` CTA 轮流处理行，仅 CTA0 处理小行 | `mcoplib/op/vllm/topk.cu:59-73`、`mcoplib/op/vllm/topk.cu:103-112` |
| persistent：rows>32 且 optin≥59,392 | 40 KB 动态 + 静态索引 | FilteredTopK 单 CTA/行 1024 thr；short 12-bit 4096-bin、8 float4/thread；long 5K×2 缓冲 | 短行寄存器直方图；长行 coarse 后阈值桶双缓冲精炼 | `mcoplib/op/vllm/topk.cu:59-72`、`mcoplib/op/vllm/persistent_topk.cuh:1000-1045` |
| persistent：rows>64 && max_seq_len≥65536/98304 && optin≥144 KiB | 采样与候选存储 | sampled 1024 thr；kSample=4096、kCapacity=8192、2048-bin 11-bit | 每 32 元素一块均匀采样，compaction 后精确选，超容量或不足 K 回退全行 | `mcoplib/op/vllm/topk.cu:43-58`、`mcoplib/op/vllm/sampled_topk.cuh:20-36`、`mcoplib/op/vllm/sampled_topk.cuh:173-250` |
| persistent kernel：seq_len ≤ TopK | 无 | 1024 thr；写 `0..len-1` 与 `-1` | 单次线性写 | `mcoplib/op/vllm/persistent_topk.cuh:903-910` |
| persistent kernel：TopK<seq_len≤8192 | 2048-bin 原子与寄存器 | 1024 thr；`MAX_ITEMS_PER_THREAD=8`；`DBUF=7804` ints；SBASE=16376 | float4 加载→2048-bin→CUB BlockScan→warp(64) ballot 写超阈值/相等项→溢出或未取满走 4 轮精炼 | `mcoplib/op/vllm/persistent_topk.cuh:137-408`、`mcoplib/op/vllm/persistent_topk.cuh:911-912` |
| persistent kernel：8192<seq_len≤32768 | 256-bin 直方图与桶内重扫 | 1024 thr；`MAX_BUFFERED_ITEMS=4096`；实际 35,968 B、保留 65,536 B | FP16 高 8 bit coarse→suffix sum→阈值桶双缓冲→4 轮 8-bit 精炼 | `mcoplib/op/vllm/persistent_topk.cuh:420-589`、`mcoplib/op/vllm/persistent_topk.cuh:913-915` |
| persistent kernel：seq_len>32768 | cooperative 驻留 + 全局状态 | 每组 `ctas_per_group` CTA；chunk 依 `effective_smem` 与 vec 1/2/4；`kFixedSmemLarge=2,080 B` | chunk 载入 SMEM 为有序 uint32→4 轮 radix，三缓冲全局 hist + arrival/output barrier | `mcoplib/op/vllm/topk.cu:77-237`、`mcoplib/op/vllm/persistent_topk.cuh:633-760` |
| region_topk：topk≥seq_regions | 无 | 256 thr；每行独立 fill | 写 `slot<visible` 取 slot，否则 `-1` | `mcoplib/op/vllm/region_topk_ids.cu:137-150`、`mcoplib/op/vllm/region_topk_ids.cu:852-857` |
| region_topk：rows≤56 且 regions>256 | HBM 扫描与 SMEM 桶 | 1024 thr，candidate_ids 512 项，coarse keys 4096 项 | topk==512 且 regions≥4096 coarse；regions≥18000 缓存候选；否则 rows≤32 且 regions≤3072 缓存 radix keys；其余 general | `mcoplib/op/vllm/region_topk_ids.cu:875-884`、`mcoplib/op/vllm/region_topk_ids.cu:155-199` |
| region_topk：rows>56（57..64 或 topk==512 且 regions≤1024） | HBM 扫描 | 512 thr（rows≤64）或 256 thr；coarse keys 3072/4096 项 | rows57..64 仅 coarse/general；rows>64 仅 topk==512&&regions>=4096 时 coarse，否则 general 4 轮 radix | `mcoplib/op/vllm/region_topk_ids.cu:870-900` |
| HiSparse resolve / gather / invalidate | SMEM 哈希与 LRU / pinned 拷贝 | resolve 1024 thr、int16 lru_out；plan 1024 thr、grid=(rows,min(chunks,max(1,256/rows)))；compact 512；invalidate 256、grid=tokens | 连续请求首行解析；命中/淘汰按 LRU、miss 逆序；每列 warp 16B 拷贝，列按 gridDim.y 交错 | `mcoplib/op/vllm/hisparse_kernels.cu:1010-1048`、`mcoplib/op/vllm/hisparse_kernels.cu:1361-1389`、`mcoplib/op/vllm/hisparse_kernels.cu:1432-1441` |
| paged v1 / v2 / merge / dcp topk | SMEM logits / 分区 / 1D pack / key 存储 | v1 128 thr、head 32..256、block 8/16/32；v2 PARTITION=512；merge 128 thr、pack=16/sizeof；dcp 256 thr、kChunkCap=4096 keys | v1 线程组 4/2/1 lane/token；v2 分区+reduce；merge 逐 pack 合并；dcp 寄存器 stream→smem→split-K | `mcoplib/op/vllm/attention/paged_attention_v1.cu:80-127`、`mcoplib/op/vllm/attention/paged_attention_v2.cu:84-132`、`mcoplib/op/vllm/attention/merge_attn_states.cu:286-325`、`mcoplib/op/vllm/attention/dcp_stable_topk.cu:799-875` |
| NVFP4 cache writer/reader | SM100 专用转换指令 | writer 64 thr/token（1 wave）；reader 256 thr/block=8 warps、每 warp 一 token | writer warp0=32×16 元素、warp1=RoPE；reader 8B e2m1+1B scale→bf16、RoPE 2B→bf16 | `mcoplib/op/vllm/nvfp4_ds_mla_cache_kernels.cu:126-178`、`mcoplib/op/vllm/nvfp4_ds_mla_cache_kernels.cu:180-237` |

## 硬件约束方程与执行时序

按 [c500 硬件卡](../../../metax/hardware/guides/c500.md) 口径：单 AP 2048 threads（4 PEU×8 waves×64）、64 KiB shared、每 wave 上限 256 MTREG/104 STREG；保守使用 `StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`（`c500.md:178`，`streg=104` 得 7 waves/PEU，低于硬件 8 waves，需编译器占用率报告确认）。64 线程=1 wave、128=2、256=4、512=8、1024=16；每 PEU 8 waves（AP 4×8=32 waves），`__launch_bounds__(1024,2)` 的 minBlocks 目标与 64 KiB/2048 线程约束需实测（`mcoplib/op/vllm/persistent_topk.cuh:841`）。

**字节/线程方程（可复算）**

- **persistent decode（≤8192）**：`decode_smem` 布局 `[0, SBASE+8)`，`SBASE=16376`，总 `16384 ints = 65,536 B`，恰好占满 64 KiB AP shared；`n_vec=(seq_len+3)>>2`，1024 线程每线程最多 2 次迭代×4 元素=8 元素，`reg_bins[8]`=16 B/thread；CUB `BlockScan<int,1024>::TempStorage` 复用 `decode_smem+2048`（8,192 B 起）。`BOFF=768`、`DBUF=(16376-768)/2=7804`（注释写 7808 与表达式差 4，但两缓冲末尾正好接 `SBASE`）；阈值桶溢出后用 `refine[2][384]` 自 `decode_smem` 起始做 4 轮精炼（`mcoplib/op/vllm/persistent_topk.cuh:146-158`、`mcoplib/op/vllm/persistent_topk.cuh:299-407`）。
- **persistent medium（8192<len≤32768）**：`kMediumHistBytes=3,072 B`、标量 20 B、`kMediumHeaderSize=3,200 B`，接 `buffered_indices[2][4096]`=32,768 B，总计 **35,968 B**；主机动态 smem 取 `max(65,536, 2,080+4*chunk)`（`mcoplib/op/vllm/persistent_topk.cuh:29-39`、`mcoplib/op/vllm/topk.cu:111-112`），实际保留 64 KiB、浪费约 28.3 KiB；注释写 8K–64K 但代码上限 `RADIX_THRESHOLD=32768`（`mcoplib/op/vllm/persistent_topk.cuh:410-423`）。
- **persistent large（len>32768）**：`kFixedSmemLarge=align16((256+256+5)*4)=2,080 B`；`chunk_size` 为 vec（`stride%4==0?4: stride%2==0?2:1`）倍数且 ≤`(effective_smem-2080)/4`；`effective_smem`：rows≤4 取 `min(optin,64 KiB)`、rows≤8 取 `min(optin,48 KiB)`、其余 optin。`RadixRowState=3*256*4+4*4=3,088 B/group`，`state_bytes=num_groups*3088`；cooperative 路径对 workspace `cudaMemsetAsync` 清零（`arrival_counter` 必须归零）（`mcoplib/op/vllm/topk.cu:77-237`、`mcoplib/op/vllm/persistent_topk.cuh:96-102`）。
- **FilteredTopK**：short 每线程 8×`float4`=32 元素=128 B 寄存器，总容量 32,768；`Histogram4096Smem` 约 16.7 KiB（`union{histogram[4096]=16,384 B, tie_buffer[max(TopK,1024)]×8 B}`，TopK=2048 时均 16,384 B）。long 动态 `int[2][5120]`=40,960 B，静态 `FilteredTopKStorage` 含 2×384 int 直方图（3,072 B）+`indices[MAX_K]`+128 B 对齐；门槛 `kFilteredTopKMinSmem=2*7*1024*4+2048=59,392 B`（`mcoplib/op/vllm/topk_histogram_4096.cuh:290-302`、`mcoplib/op/vllm/persistent_topk.cuh:997-1011`、`mcoplib/op/vllm/topk.cu:43`）。
- **sampled 尺寸不一致（静态发现）**：`Storage` 含 `uint2 candidates[8192]`=65,536 B、`histogram[2048]`=8,192 B、CUB `BlockScan<int,1024>` 临时区（约 4 KiB 级）与 4 标量，合计 **>78 KB**；主机只请求 40,960 B 且要求 optin≥144 KiB（`mcoplib/op/vllm/sampled_topk.cuh:28-36`、`mcoplib/op/vllm/topk.cu:43-55`）。无 `static_assert(sizeof(Storage)<=...)`，若该分支可达会有动态 smem 小于结构体的越界风险。
- **region_topk_ids**：SMEM = `histogram[256]`（1,024 B）+ 两个 wave 计数数组（各 `kWaves` ints，MACA 64-lane 下 1024 线程 16 waves=128 B）+ `candidate_ids`（block>256 时 512 项=2,048 B，256 线程时 4 项）+ `coarse_histogram[1024]`（4,096 B）+ `coarse_candidate_keys`（≥512 线程 4,096 项=16,384 B；256 线程 3,072 项=12,288 B）+ 标量，最大约 **20 KB**（`mcoplib/op/vllm/region_topk_ids.cu:168-199`）。
- **HiSparse resolve**：`smem_bytes=4*(2*hash_size+2*(nbc+1)+5+nbc)+2*hot_size`，`hash_size=max_union_rows+1`、`lru_out` 为 int16。C500 64 KiB 下需 `8*hash_size+2*hot_size+12*nbc+约 32 <= 65,536`，大 union（如 8K）与 `hot_size=8K` 组合会被 host optin 检查拒绝；>48 KiB 时调 `cudaFuncSetAttribute`（`mcoplib/op/vllm/hisparse_kernels.cu:1226-1260`）。
- **paged / merge / dcp / NVFP4**：v1 128 线程（4 warps），`smem=max(padded_max_seq_len*4, (NUM_WARPS/2)*head_size*4)`，head_size=256 时输出区 2,048 B，64 KiB 下 `padded_max_seq_len≤16,384`；`THREAD_GROUP_SIZE=max(32/BLOCK_SIZE,1)`（4/2/1），bf16 `VEC_SIZE=max(16/(TGS*2),1)`（2/4/8），K cache `x=16/sizeof(cache_t)=8`；v2 `PARTITION_SIZE=512`、主 smem=`max(2048,2*H*4)`、reduce smem=`2*max_num_partitions*4`。merge 每线程 16 B 输入 pack（bf16/fp16 `pack=8`，fp32 `pack=4`），`head_size%pack==0`，输出 `uint`/`uint2`，`fp8_scale_inv=1/output_scale`，`output_lse` 仅 `pack_idx==0` 写，`out_lse=logf(out_se)+max_lse`。dcp 256 线程=4 waves，`kChunkCap=4096` keys×8 B=32 KiB，`static_assert(4096*8+8*1024<=64*1024)`；`chunk_cap=min(4096,max(1024,(optin-8192)/8),max(1024,(smem_per_sm/2-4096)/8))`；stream Items 对应 32..256 B 寄存器键；split-K chunk 偶数 ∈[1024,min(chunk_cap,2048)]，staging `min(n,8192,16 MiB/rows)` keys/行（总 ≤128 MiB）。NVFP4 entry 352 B（NoPE 256 B、RoPE 64 B、scale 32 B）；writer 64 线程=1 wave，reader 256 线程=4 waves，lane 读 8 B e2m1+1 B scale、写 36 B。DCP direct `kSpinLimit=100,000,000` 次自旋，MACA 下 multimem/release 为普通 `*ptr=value`（`mcoplib/op/vllm/attention/attention_kernels.cuh:127-190`、`mcoplib/op/vllm/attention/merge_attn_states.cu:31-66`）。

**执行流（persistent_topk 主机分派）**

```
launch_persistent_topk<TopK> (topk.cu:23-243)
  rows>64 && max_seq_len>=kMinSampledLength<TopK> && optin>=144KiB
      -> sampled_topk_kernel<TopK> (1024 thr, smem=40,960 B[? Storage>78KB])
  else rows>32 && optin>=59,392
      -> FilteredTopKRaggedTransform<TopK> (1 CTA/row, 1024 thr, 40KB dyn)
  else persistent_topk_kernel<TopK,VEC> (1024 thr, grid=num_groups*ctas_per_group)
      len <= TopK        -> [cta0] trivial fill
      len <= 8192        -> [cta0] 2048-bin decode + 4-round refine
      len <= 32768       -> [cta0] 256-bin medium + 4-round refine
      else               -> [all CTAs] load chunk as ordered u32
                            for round 0..3: 256-bin local hist -> atomic into
                            state.hist[global_round%3] -> arrival barrier ->
                            suffix_sum -> prefix/remaining_k
      non-leader CTAs exit immediately if max_seq_len<=32768
```

**执行流（HiSparse 一次 swap-in 协议）**

```
host: hisparse_resolve_residency(...) grid=launch_rows, block=1024
  A: global indices -> union of host rows in open-address hash
  B: scan hot slots (LRU) -> hits tagged; others evictable
  C: walk (row, top_k) first references: miss -> assign evict slot (reverse
     order); write hot/attention/device_global_indices/miss_mask/stats
  -> hisparse_gather_plan(pinned host_cache, hot_cache) block=1024,
     grid=(rows, min(chunks, max(1,256/rows))); warp/column: 16B copy or zero
  -> hisparse_invalidate_written_slots(...) grid=tokens, block=256: match -> -1
```

## Trick 五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| FP16 11-bit coarse bin（decode 2048-bin） | 省 SMEM/原子 | 同 bin 并列多，需 4 轮 8-bit 精炼 | FP16 有序 key 仅粗分，阈值最终由 FP32 有序 key 决定 | len>8192 不适用；大量重复值重扫桶 | kernel |
| 12-bit 4096-bin 寄存器直方图 | 省全局重读与 SMEM 原子 | 每线程 8×float4=128 B 寄存器 | 粗分后 `tie_handle` 4 轮 256-bin 精炼到完整 FP32 key，tie 较小 index 稳定 | len>32768 或寄存器 spill | kernel |
| FilteredTopK 5K 双缓冲 long 路径 | 限定动态 SMEM 40 KB | 阈值桶超 5K 溢出，`CheckOverflow=false` 回退整行 | 超阈值元素与阈值桶分开，回退保证不丢元素 | 阈值桶拥挤导致反复整行扫描 | kernel |
| sampled_topk 4096 采样 + 8192 容量 | 避免整行扫描 | 采样低估 cutoff → 幸存>8192 或不足 K 回退全行 | cutoff 由 11-bit half 构造，幸存集内精确选；并列由 atomicSub 任意顺序 | optin<144 KiB 不可达；host 40,960 B 与 Storage>78 KB 不一致风险 | kernel+host |
| 多 CTA 三缓冲全局 RadixRowState | 放宽单 CTA SMEM 到整行 | 需全部 CTA 同时驻留；`arrival_counter` 必须清零；3,088 B/group | 4 轮 8-bit MSB-first 有序 key 选择，masked emit 原子写，非稳定分数序 | occupancy 高估或 workspace 未 memset → barrier 误通过/死锁 | kernel+host |
| region_topk 1024-bin coarse + 候选缓存 | 把宽行 HBM 重扫缩到边界桶 | 桶超 4096/3072 项回退；candidate cache 仅 rows≤56；radix-key cache 仅 rows≤32 | `ordered_float_key` 使 -0.0/+0.0 同 key；tie 保持较小 region id | topk≠512 或 rows>64 不走 coarse/cache；-0/NaN 需对照 DSL | kernel+host |
| MACA 64-bit ballot + popcll 前缀 | 省 SMEM Blelloch scan（约 20 barriers→2） | 依赖 `USE_MACA` 精确定义 `kWaveSize=64` | 前缀只决定输出槽位，不改变阈值选择；tie 由较小 id 决定 | 32-lane 编译/错误 mask 会导致计数错 | kernel |
| HiSparse 开放寻址 hash + int16 LRU | 单 CTA 完成 residency，免全局原子表 | SMEM=8×hash+2×hot；hash 满报错 | hash 只决定 residency，gather 按位置输出；miss 逆序分配确定；`g>=host_rows` 写零 | union/hot 组合超 optin；pinned host 带宽瓶颈 | kernel+host |
| NVFP4 e2m1 + 置换 e4m3 scale | 352 B/token 压缩 | 需 SM100 原生 cvt；MACA 上抛错/trap | `sf=e4m3(max(amax/6,2^-9))`、`q=round(x/sf)`、scale 字节 `8*(s&3)+(s>>2)`；reader FP16 乘法后 bf16 | `ENABLE_NVFP4_SM100` 未定义 ⇒ 不可达；FP16 中间双舍入 | kernel+host |
| merge_attn_states -inf 保护 + 预取 FP8 倒数 | 避免 NaN；乘法替代除法 | `head_size%pack==0`；只写一次 lse；FP8 需 output_scale | `isinf(lse)->-inf`；max=-inf 输出 prefix 原值+-inf；否则加权合并，out_lse=log(se)+max | 无保护在 chunked prefill 产生 NaN；prefix 期望为零 | kernel |
| dcp_stable_topk 寄存器 stream + split-K | 减少 key 往返；split-K 提升少行并行 | Items 4..32 寄存器增长；staging ≤128 MiB；跨流 workspace 契约 | 64-bit key `(ordered<<32)|~id`，保留 -0/NaN 位模式；tie 较小 id 稳定 | n 过大且超驻留回退 global stream；跨流并发无外部排序 | kernel+host |
| DCP multimem 普通 store stub | 避开不可用 PTX multimem | 无硬件复制、无 release（需显式 threadfence） | 仅 threadfence_system + atomic completion + epoch 自旋（1e8 上限） | 真正跨卡 multicast 语义不成立；超时只 printf | header/kernel |

## 源码证据（固定 HEAD）

固定 HEAD：`39511c53f37e309128284b5fd0097cbe3ee721de`（下表各文件均同一 SHA）。

| 文件 | 关键行范围 | 证据要点 |
|---|---|---|
| `mcoplib/op/vllm/topk_histogram_4096.cuh` | `mcoplib/op/vllm/topk_histogram_4096.cuh:1-537` | 12-bit 4096-bin 寄存器直方图、tie_handle、predicated 变体 |
| `mcoplib/op/vllm/persistent_topk.cuh` | `mcoplib/op/vllm/persistent_topk.cuh:1-1657` | decode/medium/large radix、FilteredTopK、stable_topk_gathered（1024-bin 7 轮） |
| `mcoplib/op/vllm/topk.cu` | `mcoplib/op/vllm/topk.cu:1-369` | 主机分派、workspace/occupancy 查询 |
| `mcoplib/op/vllm/sampled_topk.cuh` | `mcoplib/op/vllm/sampled_topk.cuh:1-253` | Storage、采样/compaction、threshold/emit、回退 |
| `mcoplib/op/vllm/region_topk_ids.cu` | `mcoplib/op/vllm/region_topk_ids.cu:1-944` | 四模式、coarse/candidate/radix 缓存、MACA wave64、host 分派 |
| `mcoplib/op/vllm/hisparse_kernels.cu` | `mcoplib/op/vllm/hisparse_kernels.cu:1-1448` | resolve_residency、gather_plan/compact、invalidate、host smem 检查 |
| `mcoplib/op/vllm/nvfp4_ds_mla_cache_kernels.cu` | `mcoplib/op/vllm/nvfp4_ds_mla_cache_kernels.cu:1-271` | 352 B 布局、writer/reader、`__trap()` 门控 |
| `mcoplib/op/vllm/cache_kernels.cu` | `mcoplib/op/vllm/cache_kernels.cu:1322-1343`；`mcoplib/op/vllm/cache_kernels.cu:1440-1523`；`mcoplib/op/vllm/cache_kernels.cu:2429-2494` | NVFP4 reshape/concat/cp_gather 编译门控 |
| `mcoplib/op/vllm/attention/attention_kernels.cuh` | `mcoplib/op/vllm/attention/attention_kernels.cuh:1-664` | paged kernel 线程组、v2 reduce |
| `mcoplib/op/vllm/attention/paged_attention_v1.cu` | `mcoplib/op/vllm/attention/paged_attention_v1.cu:1-190` | 128 线程、head_size 32..256、block_size 8/16/32、smem |
| `mcoplib/op/vllm/attention/paged_attention_v2.cu` | `mcoplib/op/vllm/attention/paged_attention_v2.cu:1-200` | PARTITION_SIZE=512、分区 grid、reduce smem |
| `mcoplib/op/vllm/attention/merge_attn_states.cu` | `mcoplib/op/vllm/attention/merge_attn_states.cu:1-362` | pack 向量化、-inf 保护、FP8 输出与 host dispatch |
| `mcoplib/op/vllm/attention/dcp_stable_topk.cu` | `mcoplib/op/vllm/attention/dcp_stable_topk.cu:1-956` | 64-bit key、warp64_select_bin、三路径、workspace |
| `mcoplib/op/vllm/torch_bindings.cpp` | `mcoplib/op/vllm/torch_bindings.cpp:49-91`；`mcoplib/op/vllm/torch_bindings.cpp:259-314`；`mcoplib/op/vllm/torch_bindings.cpp:395-417`；`mcoplib/op/vllm/torch_bindings.cpp:503-510`；`mcoplib/op/vllm/torch_bindings.cpp:860-873` | paged/merge、hisparse、topk/region/stable、DCP topk、NVFP4 注册 |
| `mcoplib/CMakeLists.txt` | `mcoplib/CMakeLists.txt:204-285` | VLLM_EXT_SRC 无条件列出上述 TU；无 ENABLE_NVFP4_SM100 |

## 未决问题与验证边界

- **未编译、未上机**：所有阈值（8192/32768、59,392 B、144 KiB、4096/18000/3072、chunk 1024..2048）均为源码静态常量；occupancy 返回值、64 KiB 下驻留 CTA 数与 cooperative 余量未验证。
- **sampled_topk 尺寸不一致**：`Storage`（candidates 64 KiB + histogram 8 KiB + CUB TempStorage）大于主机传入的 40,960 B；C500 64 KiB 与注释所称 C600U 128 KiB optin 都低于 144 KiB，该分支可能不可达。需 `sizeof(Storage)` 断言或上机确认；sampled 回退用 32-lane `0xffffffff` ballot，persistent decode 用 64-lane `0xffffffffffffffff` mask，混用对 MACA 64-lane wave 的行为未验证。
- **输出顺序与 tie**：persistent/FilteredTopK 超阈值与并列通过 `atomicAdd`/`atomicAdd(-1)` 占位，输出非分数有序、并列顺序不确定；region_topk_ids 与 dcp_stable_topk 按较小 id 稳定。调用方是否要求 sorted/stable 需确认，并对照参考实现在 -0.0、NaN、重复值下的行为。
- **FilteredTopK 与多 CTA**：optin<59,392 B 时 `rows>32` 直接抛错；阈值桶溢出回退整行增加最坏耗时。`needs_cooperative` 仅当 `max_seq_len>32768` 开启，occupancy 高估会死锁；`cudaMemsetAsync` 仅在 cooperative 路径调用，workspace 复用未保证时 barrier 可能被污染。
- **region_topk_ids 可达性**：`kCoarseFilterAndCachedCandidates` 仅 `rows<=56` 分支选中，`rows>64` 永不启用 candidate cache；`kCachedRadixKeys` 仅 `rows<=32 && regions<=3072`；`visible==topk+1` 与 ordered compaction fast path 的 tie/NaN 未上机对照。
- **HiSparse / NVFP4 边界**：pinned host_cache 在 MACA 的读带宽与页锁未测；64 KiB shared 对 `max_union_rows`/`hot_size` 组合需按 `smem_bytes` 方程核对；`g>=host_rows` 写零与负 `request_state_indices` padding 需集成测试。本快照 CMake 未定义 `ENABLE_NVFP4_SM100/120` 且无 sm_100 目标，host 分支走 `TORCH_CHECK(false)`，绑定无条件注册故调用报错；绕过 host 启动 kernel 时 `NATIVE_CVT=0` 执行 `__trap()`；FP16 中间与双舍入误差未对拍。
- **Attention 与 DCP 边界**：paged v1/v2 用 `WARP_SIZE=32` 与 `uint32_t(-1)` mask，在 MACA 64-lane wave 上的归约/`red_smem` 需实测；v2 reduce `block_sum` 亦 32-lane；`DISPATCH_BY_KV_CACHE_DTYPE` 只支持 auto/e4m3/e5m2；block sparse 仅 `blocksparse_vert_stride>1`。DCP multimem 在 MACA 为普通 store、无 release、超时只 printf；真实跨卡语义未测。两份 stable topk 的 7 轮 10-bit vs 3 路径 64-bit 选择差异需调用方验证。
