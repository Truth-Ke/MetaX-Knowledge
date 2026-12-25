---
type: Optimization
title: 'mcFlashMLA 稀疏解码、DCP 上下文并行与单 warp 元数据调度'
description: 'mcFlashMLA@82c9f1bb 固定源码深挖：576=512 nope+64 rope 下的三组 tile（xc1000 dense 64/32/16×16、xc1500 dense 64×32、两架构 sparse 64×16）与 launch clamp（xcore1000 64 KiB / xcore1500 128 KiB）；单 warp get_mla_metadata 的 total_blocks+5filler、payload 贪心切分与 num_splits 前缀和；dense/sparse hub 的 NoSplit 判定与 combine 早退；DCP 的 Mask actual_col_idx=col*cp_world_size+cp_rank+1 与 BlockInfo tot_seqlen_k；xcore1000 64×16 的分段 Q 复用、K 2-stage、半宽 Split-O 与 64 KiB 峰值；xcore1500 64×32 的 schedbound、sRowMax 与整宽 fp32 Split-O；status draft，无上机复测。'
tags:
- task.optimization
- task.design
- task.validation
- topic.attention
- topic.parallelism
- topic.kv_cache
- topic.memory
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mla-dispatch
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_dispatch/flash_fwd_dispatch_template.h#L67-L150
  locator: csrc/flash_dispatch/flash_fwd_dispatch_template.h
  role: implementation
- key: mla-launch
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_dispatch/flash_fwd_launch_template.h#L17-L148
  locator: csrc/flash_dispatch/flash_fwd_launch_template.h
  role: implementation
- key: mla-traits
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/kernel_traits.h#L46-L242
  locator: csrc/flash_kernel/kernel_traits.h
  role: header
- key: mla-api
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_api/flash_api.cpp#L27-L101
  locator: csrc/flash_api/flash_api.cpp
  role: implementation
- key: mla-api-entry
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_api/flash_api.cpp#L96-L421
  locator: csrc/flash_api/flash_api.cpp
  role: implementation
- key: mla-meta
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/instantiations/flash_fwd_mla_metadata.cu#L7-L96
  locator: csrc/instantiations/flash_fwd_mla_metadata.cu
  role: implementation
- key: mla-dense-hub
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/flash_dense_mla_decode_kernel.h#L31-L85
  locator: csrc/flash_kernel/flash_dense_mla_decode_kernel.h
  role: implementation
- key: mla-sparse-hub
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/flash_sparse_mla_decode_kernel.h#L23-L61
  locator: csrc/flash_kernel/flash_sparse_mla_decode_kernel.h
  role: implementation
- key: mla-combine
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h#L16-L206
  locator: csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h
  role: implementation
- key: mla-xc1000-kernel
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h#L21-L443
  locator: csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h
  role: implementation
- key: mla-xc1500-kernel
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h#L21-L336
  locator: csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h
  role: implementation
- key: mla-sparse-decode-kernel
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/xcore1000/flash_fwd_sparse_mla_kernel_k64_64x16_8waves_xcore1000.h#L23-L274
  locator: csrc/flash_kernel/xcore1000/flash_fwd_sparse_mla_kernel_k64_64x16_8waves_xcore1000.h
  role: implementation
- key: mla-sparse-prefill
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/xcore1000/sparse_prefill_kernel_64x16_8waves_xcore1000.h#L19-L346
  locator: csrc/flash_kernel/xcore1000/sparse_prefill_kernel_64x16_8waves_xcore1000.h
  role: implementation
- key: mla-mask
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/feature/mask.h#L42-L123
  locator: csrc/flash_kernel/feature/mask.h
  role: implementation
- key: mla-blockinfo
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/utils/block_info.h#L11-L46
  locator: csrc/utils/block_info.h
  role: header
- key: mla-switch
  snapshot: maca-deepdive-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/utils/static_switch.h#L143-L196
  locator: csrc/utils/static_switch.h
  role: header
aliases:
- mcFlashMLA sparse decode
- mcFlashMLA DCP
- get_mla_metadata
- num_sm_parts payload
- NoSplit combine early return
- xcore1000 64 KiB launch clamp
- 半宽 Split O
- MLA 上下文并行 mask
- 稀疏 MLA prefill
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: sparse-dcp-dispatch
  kind: code
  section: Tile 分派与 Launch Clamp
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mla-dispatch
  - mla-launch
  - mla-api
  - mla-traits
  locator: mcFlashMLA/csrc/flash_dispatch/flash_fwd_dispatch_template.h:67-150
  note: '576=512 nope+64 rope；xc1000 dense q>=64 64×16×8w stage2、q>=32 32×16×4w stage2、q<32 16×16×4w stage1；xc1500 dense 固定 64×32×8w stage2；sparse decode 两架构均 64×16×8w stage2（仅 xc1000 sparse kernel）；sparse prefill 两架构 64×16×8w stage2 且 assert is_bf16；launch smem_size=min(kSmemSize, xc1000?64KiB:128KiB)。'
- id: metadata-scheduler
  kind: code
  section: 单 warp get_mla_metadata 贪心调度
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mla-meta
  - mla-api
  - mla-api-entry
  - mla-switch
  locator: mcFlashMLA/csrc/instantiations/flash_fwd_mla_metadata.cu:7-96
  note: '单 warp <<<1,32,smem=5*batch+1 ints>>>；total_num_blocks 每 batch 加 num_blocks+fixed_overhead_num_blocks（=5），warp xor 归约；payload=ceil_div(total_num_blocks,num_sm_parts)+5；贪心切分写 5 个 int（begin_idx,begin_block_idx,end_idx,end_block_idx,begin_n_split_idx）与 num_splits 前缀和；assert now_idx==batch_size&&now_block==0&&now_n_split_idx==0；num_sm_parts dense=max(sm_count/h_k/ceil_div(num_q_tokens_per_head_k,block_m),1)，sparse=max((sm_count/2)/h_k/(ceil_div(h_q/h_k,2*64)*s_q),1)；FMLA_SM 可覆盖 sm_count。'
- id: nosplit-and-combine
  kind: code
  section: NoSplit 判定、Dense/Sparse Hub 与 Combine
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mla-dense-hub
  - mla-sparse-hub
  - mla-combine
  - mla-xc1000-kernel
  - mla-xc1500-kernel
  - mla-sparse-decode-kernel
  - mla-sparse-prefill
  locator: mcFlashMLA/csrc/flash_kernel/flash_dense_mla_decode_kernel.h:31-85
  note: 'hub 按 partition_idx=blockIdx.z 取 8-int metadata，循环 batch_id=begin..end，n_block_min/max 由 schedule 裁剪；NoSplit = num_splits[batch+1]-num_splits[batch]==1；dense 分支 5 个 tile，sparse 固定 xc1000 64×16；kernel 内 NoSplit 选择 store 直接写 BF16 O（false）或写 fp32 Oaccum（true）；combine 实际 splits==1 直接 return（:44），按 num_splits 前缀和定位 split 偏移，sLSE+Allreduce+__expf/__logf+pk_fma 归约后 stg_b64_predicator 写 O。另：sparse decode 将 indices_smem 放在 sK 之后（按 4 字节对齐），kBlockTopK=kNThreads*(16/sizeof(int32))=512*4=2048；int4 向量加载 per-q topk indices，每 kBlockN=16 块按 kBlockTopK 边界换缓存，负索引 clamp 0 并 write_b32_sparse；Mask<Is_causal> 以 topk 为 max_seqlen_k；sparse prefill 独立 kernel：bidb=0、grid=(h_q/64)*s_q、n_block_max=ceil_div(topk,16)、无 causal、写 O/max_logits/lse；is_even_topK=topk%16==0。'
- id: dcp-context-parallel
  kind: code
  section: DCP 上下文并行：Mask、BlockInfo 与 API 契约
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mla-mask
  - mla-blockinfo
  - mla-launch
  - mla-api-entry
  locator: mcFlashMLA/csrc/flash_kernel/feature/mask.h:42-123
  note: 'IsEnableDcp 由 BOOL_SWITCH(cp_world_size>1 && cp_tot_seqused_k!=nullptr) 决定；Mask<Is_causal,Is_enable_dcp> 中 col_idx_limit_right=min(tot_seqlen_k, row_idx/ngroups+1+tot_seqlen_k-max_seqlen_q/ngroups)，DCP 下 actual_col_idx=col_idx*cp_world_size+cp_rank+1，超限或 col_idx>=max_seqlen_k 置 -INF；BlockInfo 的 tot_seqlen_k 在 cp_world_size==1 或 cp_tot_seqused_k==nullptr 时取 actual_seqlen_k，否则取 cp_tot_seqused_k[bidb]；API 校验 cp_world_size>0、size==1 时 rank==0、cp>1 时提供 cp_tot_seqused_k。'
- id: xc1000-64k-and-xc1500-128k
  kind: code
  section: xcore1000 64 KiB 峰值与 xcore1500 128 KiB 需求
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mla-traits
  - mla-xc1000-kernel
  - mla-xc1500-kernel
  - mla-launch
  locator: mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:21-208
  note: 'traits kSmemSize=max(max(kSmemQSize=64×576×2=73728, kSmemKSize=16×576×2×2=36864), kSmemOSize=64×512×4=131072)=131072；xc1000 实际把 sNopeQ(65536) 与 sRopeQ(8192) 同址顺序搬入寄存器后 concat，sK/sV/sVt 复用该区（K 36864、Vt 32768），Split epilogue 分两次写 64×256 fp32=65536（gOaccum 步长 kHeadDimV，第二次偏移 kHeadDimV/2），峰值 65536，依赖 launch clamp；xc1500 64×32 循环期 sK 73728+sP 4096+sRowMax 512=78336，但 Split 需整宽 64×512 fp32 Oaccum=131072，故 kSmemSize=131072。'
- id: tricks-and-pitfalls
  kind: code
  section: 技巧与陷阱（Trick 五问）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mla-meta
  - mla-xc1000-kernel
  - mla-xc1500-kernel
  - mla-combine
  - mla-dense-hub
  locator: mcFlashMLA/csrc/instantiations/flash_fwd_mla_metadata.cu:46-84
  note: 'metadata 的 payload 含 fixed_overhead_num_blocks=5，切分时先扣 5 再按 remaining_len 贪心；5 个 filler 既覆盖元数据开销也影响短序列放置；merge/partial 缓冲区按 batch+num_sm_parts 分配而非 num_splits 总和；launch clamp 不是实际 smem 计算，必须与 kernel 内同址复用核对；hub 的 #else defined(...) 是异常预处理写法。'
gaps:
- 未上机测 xcore1000 64 KiB / xcore1500 128 KiB 配置的 occupancy 与真实 smem 占用；traits kSmemSize 是上界而非实测。
- sparse 路径未测 topk 非 16 倍数（IsEvenTopK=false）的正确性与性能；xcore1500 sparse decode 复用 xc1000 kernel 的行为未在 xcore1500 上跑。
- DCP 的 cp_world_size/cp_rank 组合（非 1、非 4）与 cp_tot_seqused_k 的边界语义未做上机验证；xcore1610 设备名未出现在本卡源码路径中。
- 稀疏 prefill 的 h_q 必须 64 倍数、q shape 为 [s_q,h_q,576] 而非 batch 维；批量化调用契约未验证。
---
# mcFlashMLA 稀疏解码、DCP 上下文并行与单 warp 元数据调度

## 核心结论与范围

本卡基于 `mcFlashMLA@82c9f1bbda344cef2d17c67e3f4de14b235e4959` 的固定源码，覆盖 dense decode、sparse decode、sparse prefill、Split-KV combine、DCP mask 与 `get_mla_metadata` 调度。576=512 nope + 64 rope 的 Q/K/V 吸收、online softmax 与 xcore1000/xcore1500 主流水的基础推导见主卡 [maca-attention-mla-pipelines-and-scheduling](maca-attention-mla-pipelines-and-scheduling.md)；算子契约见 [flashmla](../operators/flashmla.md)；基础硬件见 [c500](../../../metax/hardware/guides/c500.md) 与 [cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。

- **三组 tile 覆盖全部路径**：xc1000 dense 按 `seqlen_q >= 64 / >= 32 / < 32` 选 `64×16×8w(stage2)`、`32×16×4w(stage2)`、`16×16×4w(stage1)`；xc1500 dense 固定 `64×32×8w(stage2)`；sparse decode 两架构都走 `64×16×8w(stage2)`，sparse prefill 两架构都走 `64×16×8w(stage2)` 且只支持 bf16（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_dispatch_template.h:67-150`）。
- **launch 的 64/128 KiB clamp 是必要保护**：traits 的 `kSmemSize` 取 `max(kSmemQSize, kSmemKSize, kSmemOSize)`，其中 `kSmemOSize = 64×512×4 = 131072`；`run_flash_splitkv_fwd_mla` 才用 `min(kSmemSize, arch==xcore1000 ? 64*1024 : 128*1024)` 截断（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:36-39`）。xcore1000 64×16 实际峰值 64 KiB 依赖“Q nope/rope 同址顺序加载 + sK/sV 复用 + Split O 半宽分两次写”。
- **调度是单 warp 贪心**：`get_mla_metadata_kernel` 用 `<<<1,32,smem>>` 计算 `total_num_blocks = Σ(num_blocks + 5)`、`payload = ceil_div(total_num_blocks, num_sm_parts) + 5`，再按 `batch_id` 贪心切块写 5 个 int 的 metadata 与 `num_splits` 前缀和（`mcFlashMLA/csrc/instantiations/flash_fwd_mla_metadata.cu:7-96`）。
- **NoSplit 贯穿 hub 与 combine**：每个 work 的 `NoSplit` 定义为 `num_splits[batch+1] - num_splits[batch] == 1`（`mcFlashMLA/csrc/flash_kernel/flash_dense_mla_decode_kernel.h:59`）；kernel 据此选择直接写 BF16 `O` 或写 fp32 `Oaccum`；combine 对 `actual_num_splits == 1` 的 batch 直接 `return`（`mcFlashMLA/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h:44`）。
- **DCP 只改 mask 与总长度**：`IsEnableDcp` 在 `cp_world_size > 1 && cp_tot_seqused_k != nullptr` 时为真；mask 用 `actual_col_idx = col_idx * cp_world_size + cp_rank + 1` 与 `tot_seqlen_k` 比较，`BlockInfo` 用 `cp_tot_seqused_k[bidb]` 提供 `tot_seqlen_k`（`mcFlashMLA/csrc/flash_kernel/feature/mask.h:97-116`；`mcFlashMLA/csrc/utils/block_info.h:24`）。tile 与流水不变。

## Tile 分派与 Launch Clamp

`run_mla_fwd_splitkv_dispatch<576, Arch>`（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_dispatch_template.h:94-150`）与 `get_tile_size`（`mcFlashMLA/csrc/flash_api/flash_api.cpp:28-49`）必须对应：

| 路径 | 条件 | xcore1000 | xcore1500 | 模板参数（QinR, Share, IsSplits, V=512, Stages） | 源码 |
|---|---|---|---|---|---|
| dense | `seqlen_q >= 64` | 64×16×8w | 64×32×8w（固定） | `true, true, true, 2` | `mcFlashMLA/csrc/flash_dispatch/flash_fwd_dispatch_template.h:103-107,138-142` |
| dense | `32 <= seqlen_q < 64` | 32×16×4w | —（仅 64） | `true, true, true, 2` | `:109-113` |
| dense | `seqlen_q < 32` | 16×16×4w | —（仅 64） | `true, true, true, 1` | `:114-119` |
| sparse decode | `params.is_sparse_attn` | 64×16×8w | 64×16×8w | `true, true, true, 2`；仅 xc1000 sparse kernel | `:120-125,143-148` |
| sparse prefill | `SparsePrefillParams` | 64×16×8w | 64×16×8w | `true, true, true, 2`；`mctlass::bfloat16_t`；`assert(is_bf16)` | `:67-93` |

**API 端的一致性**：`get_tile_size(arch, seqlen_q, is_sparse_attn)` 在 sparse 时返回 `(64,16)`（注释称 xcore1500 sparse decode 复用 xcore1000 kernel）；dense 且 `arch>=1500` 返回 `(64,32)`；否则按 `seqlen_q>=64/32/<32` 返回 `64/32/16 × 16`（`mcFlashMLA/csrc/flash_api/flash_api.cpp:28-49`）。`arch = dprops.major*100 + dprops.minor`（`:115`），与 `get_attn_impl_meta` 的 `num_sm_parts` 计算共享同一 tile 尺寸（`:57-93`）。

**launch 模板**（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:17-77,79-119`）：

```cpp
constexpr int max_smem_size = arch == Arch::xcore1000 ? 64 * 1024 : 128 * 1024;
constexpr int smem_size = std::min(Kernel_traits::kSmemSize, max_smem_size);
const int num_m_block = cute::ceil_div(params.seqlen_q, Kernel_traits::kBlockM);
dim3 grid(num_m_block, params.h, params.num_sm_parts);
static_assert(Kernel_traits::kHeadDim == 576 && Kernel_traits::kHeadDimV == 512);
```

dense kernel 额外用 `BOOL_SWITCH(params.cp_world_size > 1 && params.cp_tot_seqused_k != nullptr, IsEnableDcp, ...)` 选择 DCP 实例（`:47`）；sparse kernel 无 `IsEnableDcp`（sparse decode kernel 的 mask 只有 `Is_causal`，见 `mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_sparse_mla_kernel_k64_64x16_8waves_xcore1000.h:219`）。`smem_size >= 32 KiB` 时才设置 `cudaFuncAttributeMaxDynamicSharedMemorySize`（dense `:56-59`，sparse `:100-103`，sparse prefill `:139-142`），但当前 576/512 配置下所有路径的 `smem_size` 都 ≥ 64 KiB。

**Combine launch**（dense `:64-75`，sparse `:107-118`）：`COMBINE_BLOCKM_SWITCH(params.b, params.h, params.seqlen_q, kBlockM, ...)` 选 `kBlockM`，grid 为 `(b*h*seqlen_q + kBlockM - 1)/kBlockM`，线程数 `kBlockM==1 ? 64 : (kBlockM==2 ? 128 : 256)`；`NUMSPLITS_SWITCH(params.num_sm_parts, kLogMaxSplits)` 按 `num_sm_parts` 映射 `Log_max_splits<=8`（`mcFlashMLA/csrc/utils/static_switch.h:143-170`）。`COMBINE_BLOCKM_SWITCH` 的规则：`totl_qo_num = seqlen_q*h`；`totl_qo_num==2` → 2；`<16 且 %4==0` → 4；否则 `tot_block_num=b*h*seqlen_q >= 1024 && %16==0` → 16，`%4==0` → 4，否则 1（`mcFlashMLA/csrc/utils/static_switch.h:172-196`）。sparse prefill 不启 combine：`run_sparse_prefill` 只启动一个 `sparse_attn_global_fwd_kernel`，grid `(h_q/kBlockM)*s_q`，`is_causal=false` 硬编码（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:121-148`）。

## 单 warp get_mla_metadata 贪心调度

### 参数与接口

- `TileSchedulerMetaDataSize = 8`（`mcFlashMLA/csrc/flash_api/flash_mla.h:187`）；每个 `num_sm_parts` 写 8 个 int，实际只使用前 5 个。
- `get_mla_decoding_metadata`（`mcFlashMLA/csrc/flash_api/flash_api.cpp:359-421`）：`seqlen_q = num_q_tokens_per_head_k * h_k`；sparse 时要求 `h_q` 存在；`sm_count = multiProcessorCount`，环境变量 `FMLA_SM` 可覆盖（`:388-391`）；`DecodingAttnImplMeta {num_sm_parts, fixed_overhead_num_blocks, k_block_size}`（`:51-55`）。
- `get_attn_impl_meta`（`:57-93`）：
  - sparse：拒绝 fp8，检查 `h_q % h_k == 0`；`s_q = num_q_tokens_per_head_k * h_k / h_q`；`num_sm_parts = max((sm_count/2) / h_k / (ceil_div(h_q/h_k, 2*64) * s_q), 1)`；`fixed_overhead_num_blocks=5`；`k_block_size=block_n`。
  - dense：拒绝 fp8；`num_sm_parts = max(sm_count / h_k / ceil_div(num_q_tokens_per_head_k, block_m), 1)`；`fixed_overhead_num_blocks=5`；`k_block_size=block_n`。
- `fwd_kvcache_mla`（`:96-281`）：把 Q 从 `[b, seqlen_q_ori, h_q, 576]` reshape/transpose 为 `[b, seqlen_q, h_k, 576]`，`seqlen_q = seqlen_q_ori * ngroups`（`:157-165`）；`seqlen_q_ori==1` 时强制 `is_causal=false`（`:157`）；sparse 要求 `num_heads_ori >= 64 || seqlen_q_ori == 1`（`:161-163`）；`head_size == 576`（`:273`）；alloc accum 形状 `[batch_size + num_sm_parts, h, seqlen_q]`（lse fp32）与 `[batch_size + num_sm_parts, h, seqlen_q, head_size_v]`（O fp32）（`:265-266`）；`params.num_sm_parts = tile_scheduler_metadata.size(0)`（`:263`）。
- `sparse_prefill_fwd`（`:283-357`）：Q `[s_q, h_q, 576]` bf16、KV `[s_kv, h_kv, 576]` bf16、indices `[s_q, h_kv, topk]` int32、`indices_all_valid_per_q` `[s_q,1]` bool；`h_q % 64 == 0 && h_q >= 64`；输出 O `[s_q,h_q,d_v]`、`max_logits [s_q,h_q]` fp32、`lse [s_q,h_q]` fp32（`:283-357`）。

### 调度内核

`get_mla_metadata_kernel` 的 `__launch_bounds__(32,1,1)`，shared memory 为 `5*batch_size + 1` 个 int（`batch` 个 `num_blocks`、`batch+1` 个 `num_splits`、`batch` 个 `seqlens_k`、`batch` 个 `first_block_idx`、`batch` 个 `last_block_idx`），单线程块 `<<<1, 32, smem>>>` 启动（`mcFlashMLA/csrc/instantiations/flash_fwd_mla_metadata.cu:7-23,92-96`）。

```
cur_s_k = (topk == -1) ? seqlens_k[i] : topk
last_token_idx = max(cur_s_k - 1, 0)
cur_first_block_idx = 0 / block_size_n = 0
cur_last_block_idx = last_token_idx / block_size_n
num_blocks[i] = last - first + 1
total_num_blocks += num_blocks[i] + fixed_overhead_num_blocks      // 每 batch 加 5
... warp __shfl_xor_sync 归约 total_num_blocks ...
payload = ceil_div(total_num_blocks, num_sm_parts) + fixed_overhead_num_blocks
```

（`:25-47`）。注意 sparse 时 `cur_s_k = topk`，因此块数只由 `topk` 与 `block_size_n` 决定，不读 `seqlens_k`（`:26`）；`seqlens_k_shared` 仍写入，用于 `end_block_idx` 在 `seqlens_k==0` 时的修正（`:76-79`）。

切分循环（`:46-84`）：

```
now_idx = 0, now_block = 0, now_n_split_idx = 0, cum_num_splits = 0
num_splits[0] = 0
for i in 0 .. num_sm_parts-1:
    meta[0] = now_idx
    meta[1] = now_block + first_block_idx[now_idx]
    meta[4] = now_n_split_idx
    remain_payload = payload
    while now_idx < batch_size:
        remain_blocks = num_blocks[now_idx] - now_block
        if remain_payload >= remain_blocks + fixed_overhead_num_blocks:
            cum_num_splits += now_n_split_idx + 1
            num_splits[now_idx + 1] = cum_num_splits
            remain_payload -= remain_blocks + fixed_overhead_num_blocks
            ++now_idx; now_block = 0; now_n_split_idx = 0
        else:
            if remain_payload - fixed_overhead_num_blocks > 0:
                now_block += remain_payload - fixed_overhead_num_blocks
                ++now_n_split_idx; remain_payload = 0
            break
    meta[2] = now_block > 0 ? now_idx : now_idx - 1
    meta[3] = now_block > 0 ? now_block + first_block_idx[now_idx]
                             : (seqlens_k[now_idx-1]==0 ? 0 : last_block_idx[now_idx-1] + 1)
    write meta[0..3] via int4, meta[4] separately
    assert(now_idx == batch_size && now_block == 0 && now_n_split_idx == 0)
```

`num_splits_ptr[0..batch_size]` 在最后 32 线程循环写出（`:87-89`）。`TileSchedulerMetaDataSize=8` 留出 3 个 int 未用（`meta[5..7]` 不写）。**语义要点**：

- `meta` 的前 4 个 int 是 `[begin_idx, sched_begin_block_idx, end_idx, sched_end_block_idx]`，第 5 个是 `begin_n_split_idx`；hub 用 `int4` 读前 4 个、再单独读第 5 个（`mcFlashMLA/csrc/flash_kernel/flash_dense_mla_decode_kernel.h:40-49`）。
- `fixed_overhead_num_blocks=5` 同时进入 `total_num_blocks`、`payload` 与每个 batch 的 `remain_blocks + 5` 比较，决定一个 SM partition 是否跨到下一条序列。
- 同一 batch 的剩余块会按 `remain_payload - 5` 切为多段，`now_n_split_idx` 递增；`cum_num_splits += now_n_split_idx + 1` 把单 batch 的多个 split 累计进前缀和（`:61`）。`NoSplit` 因此在 hub/kernel 中只需检查相邻前缀差是否为 1。
- `FMLA_LOG` 会打印 `block_size_m, num_q_tokens_per_head_k, h_k, seqlen_q, sm_count, sm_parts`（`mcFlashMLA/csrc/flash_api/flash_api.cpp:396-398`）；`FMLA_SM` 可覆盖 `sm_count`，但 `num_sm_parts` 仍是 host 端按 `sm_count` 算出的 `tile_scheduler_metadata.size(0)`，必须与 metadata 核的 `params.num_sm_parts` 一致，否则最后一个 partition 可能未写完或越界。

## NoSplit 判定、Dense/Sparse Hub 与 Combine

### Dense hub

`compute_attn_1rowblock_splitkv_mla`（`mcFlashMLA/csrc/flash_kernel/flash_dense_mla_decode_kernel.h:31-85`）：

```
m_block = blockIdx.x; bidh = blockIdx.y; partition_idx = blockIdx.z
meta = *(int4*)(tile_scheduler_metadata_ptr + partition_idx * 8)
begin_idx = meta.x; sched_begin_block_idx = meta.y
end_idx = meta.z; sched_end_block_idx = meta.w
if (begin_idx >= params.b || begin_idx < 0) return
begin_n_split_idx = tile_scheduler_metadata_ptr[4]
for batch_id = begin_idx .. end_idx:
    n_split_idx = (batch_id == begin_idx) ? begin_n_split_idx : 0
    seqlen_k = params.cu_seqlens_k[batch_id]
    n_block_min = (batch_id == begin_idx) ? sched_begin_block_idx : 0
    n_block_max = (batch_id == end_idx) ? sched_end_block_idx : ceil_div(seqlen_k, kBlockN)
    if (n_block_max <= n_block_min) continue
    NoSplit = (num_splits[batch_id+1] - num_splits[batch_id] == 1)
    if (batch_id > begin_idx) __syncthreads()
    dispatch compute_attn_1rowblock_splitkv_mla_k64_<tile>(params, batch_id, bidh, m_block,
        n_split_idx, n_block_min, n_block_max, NoSplit)
```

注意每个 work 处理的是 **一个 `batch_id` 区间**（`[begin_idx, end_idx]`），`partition_idx` 只决定该 CTA 负责哪段 metadata；`m_block` 来自 `blockIdx.x`、`bidh` 来自 `blockIdx.y`，grid 为 `(num_m_block, h, num_sm_parts)`（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:41-43`）。`__syncthreads()` 只在 `batch_id > begin_idx` 时触发，防止上一个 batch 的 tile 写 smem 与下一个 batch 的读重叠（`:60-62`）。

dense 的 5 个 kernel 分支（`:63-82`）：
- `#if defined(__MACA_ARCH__) && (__MACA_ARCH__ == 1500)`：`kBlockM==64 && kBlockN==16 && kNWarps==8` 走 `flash_fwd_mla_kernel_k64_64x16_8waves_xcore1500.h`；`kBlockM==64 && kBlockN==32 && kNWarps==8` 走 `flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h`。
- `#else defined(__MACA_ARCH__) && (__MACA_ARCH__ == 1000)`：`kBlockM==32 && kBlockN==16 && kNWarps==4` 走 `flash_fwd_mla_kernel_k64_32x16_4waves_xcore1000.h`；`kBlockM==64 && kBlockN==16 && kNWarps==8` 走 `flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h`；`kBlockM==16 && kBlockN==16 && kNWarps==4` 走 `flash_fwd_mla_kernel_k64_16x16_4waves_xcore1000.h`。

**源码异常**：`:71` 写作 `#else defined(__MACA_ARCH__) && (__MACA_ARCH__ == 1000)`，`#else` 行尾带多余 token 不符合标准预处理语法（多数编译器报 extra tokens 警告或错误）；其意图是“非 1500 分支”，实际选中与否取决于编译器对 `#else` 的宽容度。构建/行为需在目标 SDK 上验证，本卡不把它当作可移植写法。

### Sparse hub

`compute_attn_1rowblock_splitkv_sparse_mla`（`mcFlashMLA/csrc/flash_kernel/flash_sparse_mla_decode_kernel.h:23-61`）与 dense hub 结构相同，差异：

- `n_block_max = (batch_id == end_idx) ? sched_end_block_idx : ceil_div(params.topk, kBlockN)`（`:46`），不使用 `seqlen_k` 作为块上界；
- 只调用 `compute_attn_1rowblock_splitkv_sparse_mla_k64_64x16_8waves_xcore1000`（`:58`），不按 arch 分支；
- `n_split_idx`/`NoSplit` 计算与 dense 相同（`:43,49`）；同样有 `if (batch_id > begin_idx) __syncthreads()`（`:50-52`）。

### Sparse decode kernel 细节

`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_sparse_mla_kernel_k64_64x16_8waves_xcore1000.h:23-274`：

- `kBlockTopK = Kernel_traits::kBlockTopK = kNThreads * (16 / sizeof(int32_t)) = 512 * 4 = 2048`（`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:90`）；`indices_smem_ptr` 位于 `smem_ + (size(sK)*sizeof(Element)+3)/4*4`（`:101`），即紧贴 sK 之后。
- `indices_start_block = (n_block * kBlockN) / kBlockTopK * kBlockTopK`，每个线程从 `indices_start_block + tidx*4` 用 `int4` 一次加载 4 个索引；不足 4 个时逐元素补 `-1`；写入 `indices_smem_ptr[offset % kBlockTopK]`（`:188-202`）。
- 每块 `n_block` 的 K 物理 index：`row_offset = tidx/32 + n_block*kBlockN`；`topk_sparse_idx = indices_smem_ptr[row_offset % kBlockTopK]`，`<0` 时取 0（`:166,206-207`）；`flash::copy_b32_sparse<..., true>(gK, ..., params.d, n_block, params.topk - n_block*kBlockN)`（`:208-211,252`）。
- 当 `(n_block*kBlockN) % kBlockTopK == 0 && n_block > n_block_min` 时重新装填下一组 `kBlockTopK` 的索引（`:235-241`），并用 `sync_threads()` 保证 smem 索引写完再被读（`:203,241`）。
- `Mask<Is_causal> mask(params.topk, binfo.actual_seqlen_q, params.ngroups)`（`:219`）；`mask.apply_sparse_attn_mask<kBlockTopK,false>(acc_s, n_block*kBlockN, indices_smem_ptr, indices_all_valid_per_q)`（`:233`）；`indices_all_valid_per_q == true` 时跳过 `indices<0` 的逐元素检查（`mcFlashMLA/csrc/flash_kernel/feature/mask.h:125-140`）。
- 其余 Q 顺序加载、K 2-stage、`lds4x4_with_swizzle424`、`permute_4x4_b16`、`gemm_rr` 与 dense 64×16 相同（`:90-180,223-264`）；epilogue 复用 `store_64x16_xcore1000`，`NoSplit` 选 `Split=false/true`（`:268-271`）。

### Sparse prefill kernel

`sparse_attn_fwd_kernel`（`mcFlashMLA/csrc/flash_kernel/xcore1000/sparse_prefill_kernel_64x16_8waves_xcore1000.h:19-346`）：

- `bidb = 0`，`h_q_idx = blockIdx.x % (h_q / kBlockM)`，`s_q_idx = blockIdx.x / (h_q / kBlockM)`，`q_block_idx = h_q_idx * kBlockM`（`:55-58`），grid 为 `(h_q/64)*s_q`（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:126`）。Q 的行偏移是 `q_block_idx * q_head_stride + s_q_idx * q_row_stride`（`:72`），即 Q 维为 `[s_q, h_q, 576]`；KV 是 `[s_kv, 1, 576]`，无 batch/head 维。
- `n_block_min = 0`，`n_block_max = ceil_div(params.topk, kBlockN)`（`:62-63`）；`row_offset_k = (n_block_max-1)*kBlockN*k_row_stride`（`:73`）。
- 索引读取与 sparse decode 相同（`:188-205`）；索引 smem 位于 sK 之后（`:102`）；每块 `apply_sparse_attn_mask<kBlockTopK,false>`（`:233`）。
- 只有 `Is_causal` 模板参数，但 launch 硬编码 `false`（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:138`）；无 `__syncthreads()` between batches（单 batch）。
- 输出由 `GmemTiledCopyO` 写 `out`，并在 API 分配的 `max_logits/lse` 写统计量（`mcFlashMLA/csrc/flash_api/flash_api.cpp:287-291,343-356`）。

### Combine

`combine_attn_seqk_parallel_splitkv_mla`（`mcFlashMLA/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h:16-206`）：

1. `hs = h * seqlen_q`；`batch_idx = (bidx*kBlockM)/hs`，`hs_idx = (bidx*kBlockM)%hs`（`:37-39`）；`split_offset = num_splits[batch_idx]`，`actual_num_splits = num_splits[batch_idx+1] - split_offset`（`:40-41`）；`FLASH_DEVICE_ASSERT(actual_num_splits <= kMaxSplits)`（`:43`）。
2. `if (actual_num_splits == 1) return;`（`:44`）——NoSplit 行的 O 已由 store 直接写 `params.o_ptr`，combine 只处理多 split 行；但 combine kernel 仍按 `b*h*seqlen_q` 全量启动，NoSplit 行只消耗索引/分支成本。
3. `row_offset_lseaccum = split_offset * hs + hs_idx`（`:48`）；从 `softmax_lseaccum_ptr` 读 `[kMaxSplits, kBlockM]`、`-INF` 填充、转置（`:50-98`）；`lse_max` + `Allreduce<kRowsPerLoadTranspose>`（`:101-106`）；全 `-INF` 时 `lse_max=0`（`:106`）；`__expf` 求和（`:107-111`）；`lse_logsum = (sum==0||isnan) ? INFINITY : __logf(sum)+lse_max`（`:114`）；写 `gLSE`（`:115-124`）；权重 `__expf(lse - lse_logsum)` 写回 `sLSE`（`:126-131`）。
4. `row_offset_oaccum = (split_offset*hs + hs_idx) * d_v`（`:133`）；逐 split `copy_b128` 读 `Oaccum`（stride `hs*d_v`，`:160-182`）；`Float2` + `pk_fma_f32` 累加（`:168-179`）；`CONVERT_TENSOR_TYPE` 到 `ElementO`（`:185`）；按 `idx = hs_idx + row` 映射 `head_idx = idx/seqlen_q`、`row = idx%seqlen_q` 写 `o_ptr`，最后用 `stg_b64_predicator` 带 pred（`idx < lse_size && (Is_even_K || col < params.d_v)`）写回（`:186-205`）。

**布局注意**：`row_offset_oaccum`（`:133`）与 `store_64x32_xcore1500` 中的 `row_offset_oaccum` 公式（`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:66-70`）不同：xc1500 用 `(((split_offset + n_split_idx) * h + bidh) * seqlen_q + m_block*kBlockM) * d_v`，combine 用 `(split_offset*hs + hs_idx) * d_v` 并按 `hs` 行步进；两者都等价于把 `[split][h][seqlen_q][d_v]` 展平，因为 `hs = h*seqlen_q`，`(split*h + head)*seqlen_q + row == split*hs + head*seqlen_q + row`。`xc1000` 的 `store_64x16` 使用同样展平（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:120-128`）。

## DCP 上下文并行：Mask、BlockInfo 与 API 契约

### API 契约

`fwd_kvcache_mla` 的末尾参数 `cp_world_size`、`cp_rank`、`cp_tot_seqused_k_`（`mcFlashMLA/csrc/flash_api/flash_api.cpp:110-112,179-184,246-251`）：

```
params.cp_world_size = cp_world_size;               // uint? int
params.cp_rank = cp_rank;
params.cp_tot_seqused_k = cp_tot_seqused_k_.has_value() ? data_ptr<int>() : nullptr;
TORCH_CHECK(cp_world_size > 0, ...);
TORCH_CHECK(cp_world_size != 1 || cp_rank == 0, ...);
TORCH_CHECK(cp_world_size == 1 || cp_tot_seqused_k_.has_value(), ...);
```

- `cp_tot_seqused_k_` 必须是每 batch 一个 int32 的连续张量（`:179-184`）。
- 未启用时约定传 `cp_world_size=1, cp_rank=0, cp_tot_seqused_k_=None`；`params.cp_tot_seqused_k=nullptr` 使得 `IsEnableDcp=false`（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:47`）。
- `BlockInfo` 的 `tot_seqlen_k` 定义（`mcFlashMLA/csrc/utils/block_info.h:24`）：

```
tot_seqlen_k = (cp_tot_seqused_k == nullptr || cp_world_size == 1)
               ? actual_seqlen_k
               : cp_tot_seqused_k[bidb]
```

其中 `actual_seqlen_k = (seqused_k ? seqused_k[bidb] - leftpad_k : seqlen_k_cache + (knew_ptr ? seqlen_knew : 0))`（`:22-23`）。因此 DCP 下每个 rank 的本地 `actual_seqlen_k` 只是分片长度，全局可见长度由 `tot_seqlen_k` 给出。

### Mask 数学

`Mask<Is_causal, Is_enable_dcp>`（`mcFlashMLA/csrc/flash_kernel/feature/mask.h:42-123`）的构造参数：`max_seqlen_k, max_seqlen_q, ngroups, tot_seqlen_k, cp_world_size, cp_rank`。`apply_mask<Causal_mask, Is_even_MN, Elem_per_thread>` 在 `Need_masking = Causal_mask || !Is_even_MN` 时把 `scores` reshape 为 `(nrow=(2,MMA_M), ncol=(2,MMA_N))`（`:66-70`）。

因果限制（`:97`）：

```
col_idx_limit_right = min(tot_seqlen_k,
                          row_idx / ngroups + 1 + tot_seqlen_k - max_seqlen_q / ngroups)
```

- 非 DCP（`:111-116`）：`col_idx >= col_idx_limit_right` 置 `-INFINITY`（仅当 `Is_causal`，`Col_idx_only` 时只处理越界列）。
- DCP（`:104-110`）：`actual_col_idx = col_idx * cp_world_size + cp_rank + 1`；`actual_col_idx > col_idx_limit_right || col_idx >= max_seqlen_k` 置 `-INFINITY`。
- 非 causal 且 `!Is_even_MN`（`Col_idx_only=true`）：只把 `col_idx >= max_seqlen_k` 置 `-INFINITY`（`:74-89`）。

**解释**：DCP 的 KV 切分是“交错分片”——全局因果位置 `t`（从 1 开始）落在 `t = col_idx * cp_world_size + cp_rank + 1` 的 rank/col 上；因此列 `col_idx` 的局部 tile 只覆盖全局序列中属于本 rank 的每 `cp_world_size` 个 token。`col_idx_limit_right` 用 `ngroups` 修正 GQA 下同一 KV head 被 `ngroups` 个 Q head 共享的行偏移，且用 `tot_seqlen_k` 而非本地 `actual_seqlen_k` 作为全局上界；`col_idx >= max_seqlen_k` 是本 rank 分片的本地越界保护。

**各 kernel 的实例化**：dense kernel 模板 `<Kernel_traits, Is_causal, Is_even_MN, Is_even_K, Is_enable_dcp>`（`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:17-20`），`Is_even_MN` 固定传 `false`（`:55`）；xc1000 64×16、32×16、16×16 与 xc1500 64×16、64×32 均在函数体内构造 `flash::Mask<Is_causal, Is_enable_dcp> mask(binfo.actual_seqlen_k, binfo.actual_seqlen_q, params.ngroups, binfo.tot_seqlen_k, params.cp_world_size, params.cp_rank)`（例如 `mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:279`；`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:392`）。sparse 路径不实例化 DCP（mask 仅 `Is_causal`），因此 sparse + DCP 组合不在本 pin 的实现范围内；若传入 `cp_world_size>1` 且 `is_sparse_attn=true`，sparse kernel 不使用 `tot_seqlen_k`，调用方需自行避免。

## xcore1000 64 KiB 峰值与 xcore1500 128 KiB 需求

### Traits 的上界公式

`Flash_fwd_kernel_traits`（`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:237-242`）：

```
kSmemOSize = size(SmemLayoutO) * sizeof(ElementAccum)      // [64,512] fp32 = 131072
kSmemQSize = size(SmemLayoutQ) * sizeof(Element)           // [64,576] bf16 = 73728
kSmemKSize = size(SmemLayoutK424) * sizeof(Element)        // [16,576,2] bf16 = 36864
kSmemVSize = size(SmemLayoutV) * sizeof(Element)           // [16,512] bf16 = 16384
kSmemSize  = Share_Q_K_smem
    ? max(max(kSmemQSize, kSmemKSize), kSmemOSize)
    : max(kSmemQSize + kSmemKSize, kSmemOSize)
```

`Share_Q_K_smem=true` 时 `kSmemSize = max(max(73728, 36864), 131072) = 131072`。`kSmemVSize` 未计入 `kSmemSize`，因为 V 与 K 同址复用（`sV = sK.data()`）。launch 端再用 `min(kSmemSize, 64/128 KiB)` 得到请求值。

### 实际逐项峰值（bf16，Q/K/V 同址复用）

| 阶段 | xcore1000 64×16×8w | xcore1500 64×32×8w |
|---|---|---|
| Q nope | `64×512×2 = 65536 B`，`sNopeQ` 在 `smem_` 基址 | `64×512×2 = 65536 B`（`sQ` 的 nope 部分） |
| Q rope | `64×64×2 = 8192 B`，`sRopeQ` 复用同一基址，nope 读入寄存器后才写 rope | `64×64×2 = 8192 B`，与 nope 同属 `SmemLayoutQ`（连续 576 列） |
| K（2 stage） | `16×576×2×2 = 36864 B`，`sK` 复用 `sNopeQ.data()` | `32×576×2×2 = 73728 B`，`sK` 复用 `sQ.data()` |
| V transposed | `512×16×2×2 = 32768 B`，`sV/sVt` 复用 `sK.data()` | `512×32×2×2 = 65536 B`，复用 `sK.data()` |
| P / RowMax | 无独立 P smem（`gemm_rr`，P 在寄存器） | `sP = 64×32×2 = 4096 B` 位于 `sK + size(sK)`；`sRowMax` 位于 `sP + size(sP)` 之后，`2×64` fp32 = `512 B` → 循环期峰值 `73728 + 4096 + 512 = 78336 B` |
| 循环期峰值 | `max(65536, 36864, 32768) = 65536 B` | `78336 B`（K/P/RowMax，不含 epilogue O） |
| Epilogue O | NoSplit：`64×512×2 = 65536 B`（bf16）；Split：分两次写 `64×256×4 = 65536 B`（fp32，`gOaccum` 步长 `kHeadDimV`，第二次 `data() += kHeadDimV/2`） | NoSplit：`64×512×2 = 65536 B`；Split：`64×512×4 = 131072 B` 整宽 fp32 |
| 请求 smem | `min(131072, 65536) = 65536 B` | `min(131072, 131072) = 131072 B` |

xcore1000 的 `sNopeQ`/`sRopeQ`/`sK`/`sV`/`sVt` 同址（`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:68-77`）；`store_64x16_xcore1000` 的 Split 分支把 `acc_o` 分为 `k=0,1` 两次写 `accOsmem`（`kHeadDimV/2/64 = 4` 的 `tOsOaccum` 布局），每次只覆盖 smem 前 64 KiB，第二次再用 `tOgOaccum.data() += kHeadDimV/2` 写后 256 列（`:119-206`）。这是“traits 131072、launch clamp 65536、kernel 实占 65536”三者的配合关系；**不能把 traits 的 `kSmemSize` 当作实际占用，也不能把 launch 的 64 KiB 当作 kernel 不需要更多 smem 就会自动正确**——若 `kHeadDimV`/`kBlockM` 变化导致半宽写放大，clamp 会截断并造成越界写。

xcore1500 `store_64x32_xcore1500` 的 Split 分支直接用 `SmemLayoutO`（`[64,512]` fp32 = 131072）一次性写 `sOaccum`，`gOaccum` 形状 `[64,512]`、stride `kHeadDimV`，`ElementO = ElementAccum`（`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:45-70`）；这是 128 KiB 请求的根本原因，而不是 loop 期 78336 B。

### xcore1000 64×16 的数据流要点

- **分段 Q**：先加载 `gNopeQ`→`tNopeQrNopeQ`→`sNopeQ`，`sync_threads` 后 `copy(smem_tiled_copy_Q, tSsNopeQ, tSrNopeQ)`；再 `gRopeQ`→`sRopeQ`（同一基址），`sync_threads` 后读入 `tSrRopeQ`；`flash::concat(tSrNopeQ, tSrRopeQ, tSrQ)` 在寄存器拼接（`:146-158`）。两次 smem 写入间有 4 个 `sync_threads()`（`:150,152,155,157`），保证 nope 全部读出后 rope 才能覆盖基址。
- **K 2-stage**：`Ksmem_read_index/write_index` 轮换（`:163,195,431`）；每块先把 `tKrK` 写 `tKsK(_,_,Ksmem_write_index)`（`:403-404`），`sync_threads()`（`:406`）后发下一块 K 的 `copy_b32_page_one` 预取（`:198-202`），`gemm<Is_Q_in_regs>` 读 `Ksmem_read_index`（`:414-418`）。
- **4×1 冗余 QK**：`tidx_mma_s = tidx & 0xFF`，注释称 `gemm S is 4x1 wave layout, wave(n) compute the same S with wave(n+4)`（`:92-93`）；即 8 wave 中前后 4 个 wave 各算同一份 `S`，以配合后续 4×2 PV 的 O 列切分。
- **V 转置读**：`lds4x4_with_swizzle424(tOsVt(_,_,Ksmem_read_index), tOrVt)`（`:423`）后 `permute_4x4_b16`（`:427`），`gemm_rr(acc_o, tOrP, tOrVt, tiled_mma_o)`（`:430`）；P 在寄存器，不写 smem，故无 `sP`。
- **伪因果检查**：`softmax_rescale_o<..., Check_inf = Is_causal || !Is_even_MN>`（`:421`）；`Mask<Is_causal, Is_enable_dcp>`（`:392`）。

### xcore1500 64×32 的数据流要点

- **schedbound 分隔 QK/PV**：`__builtin_mxc_schedbound_begin()` 在 `gemm_prefetch_lds<...,4>` QK 之后、mask/softmax 之前（`:288-297`）；注释称“separate gemmQK and gemmPV into two scheduling blocks, bring opportunity to lds prefetching”（`:294-296`）。
- **行 max 与延迟 rescale**：`get_row_max<Is_first=false>(acc_s, scores_max_prev, sRowMax, scale_softmax_log2)`（`:306`），只在 `n_block > n_block_min && warp_idx < 4` 时预取下一块 K（`:308-313`），随后 `softmax_rescale_o_without_row_max<false, Check_inf, true>(acc_s, acc_o, scores_max_prev, ...)`（`:314`）。
- **P 写 smem + `sync_threads`**：`CONVERT_TENSOR_TYPE` 后 `copy(smem_tiled_copy_S, rP, tPsP)` 与 `sync_threads()`（`:315-319`），PV 用 `gemm<false,false>` 读 `tOsP/tOsVt`（`:321-326`）；V 读用 `LDSB64Trans4x16Atom`（`:233-236`）。
- **K 页拷贝**：`copy_page` + `copy_b128_page_bsm_async`（`:271-275,310-312`）带 `swz242_swap_offset`（`:192-197`）；`barrier_gvm<0>()` 在循环头（`:289`）。

## 技巧与陷阱（Trick 五问）

| 技巧 | ① 收益 | ② 代价 | ③ 数学/精度 | ④ 何时变负 | ⑤ 作用层级 |
|---|---|---|---|---|---|
| `min(kSmemSize, 64/128 KiB)` launch clamp | xcore1000 64×16 可用 64 KiB smem 启动，允许更多 CTA/AP 驻留 | clamp 只是请求上界；kernel 必须自己把峰值压到 clamp 内，否则越界；xc1500 的循环期 78336 B 仍请求 128 KiB，浪费 49.6 KiB | 无 | 任何新增 smem 布局（如增大 kHeadDimV/多 stage）都会破坏 clamp 自洽；xc1000 的 16×16/32×16 路径未逐一核算峰值 | host launch / CTA |
| xcore1000 Q nope/rope 同址顺序加载 | 省 8 KiB 的 Q 额外分配（max(65536,8192)=65536 而非 73728），并让 Q 常驻寄存器 | 需要 4 次 `sync_threads` 串行 nope→rop→concat；`sQ` 与 `sK` 同址意味着 K 必须等 Q 全部读完才能写 | 无（顺序读取与拼接是精确的） | 短 seqlen_k（n_block 很少）时 prologue 占比高；Q 寄存器占用 72 个 bf16/线程（576/8）挤占 MTREG | CTA/wave |
| xcore1000 Split O 半宽两段写 | 把 Split epilogue 峰值从 131072 压到 65536，是 64 KiB clamp 成立的关键之一 | 两次 `sync_threads` + 两次 swizzled 写；第二次需 `tOgOaccum += kHeadDimV/2` 并复用同一 smem 区；O_swizzle 映射必须两段一致 | 无；对 fp32 Oaccum 两次写列方向互补，不改变数值；但 `gOaccum` stride 用 `kHeadDimV`，第二段从 `+kHeadDimV/2` 开始 | 若 kHeadDimV 不是 128 倍数或 `kHeadDimV/2` 不足 64 的倍数，`tOsOaccum` 的 `Int<kHeadDimV/2/64>` 会退化/报错；NoSplit 的 bf16 路径仍占 65536 | CTA/线程 |
| `NoSplit` 快路径 + combine early return | 单 split batch 直接写 BF16 O，不走 fp32 Oaccum 也不做 combine 归约；省 HBM 带宽与一次 kernel 工作量 | combine 仍按全量 `b*h*seqlen_q` 启动，NoSplit 行有空跑分支；Oaccum 缓冲区仍按 `batch+num_sm_parts` 分配（比实际 split 总数保守） | 无；单 split 时 BF16 舍入同一路径；多 split 仍 fp32 归约 | 多 split 占比高时 early return 少，combine 成为尾部；`num_sm_parts` 很小但序列长时 Oaccum 按 `batch+num_sm_parts` 行分配，可能低估 | kernel/host |
| 单 warp metadata + `fixed_overhead=5` | 一个 warp 完成全 batch 切分与 `num_splits` 前缀和，边际开销极低；5 块 filler 覆盖元数据与控制流开销 | 单 warp 串行 `while(now_idx < batch_size)` 在 batch 很大时是 O(batch*num_sm_parts) CPU 式循环；`num_sm_parts` 由 host 预判，必须与 metadata 一致 | 无；切分只影响工作分配与 `num_splits` 数量，从而改变浮点求和顺序（不同 `num_sm_parts` 不保证 bitwise） | `batch` 很大（如 >1k）时单 warp 延迟上升；`FMLA_SM` 覆盖只改 `sm_count`，若与传入 `tile_scheduler_metadata.size(0)` 不一致会越界或漏写 | host/launch |
| DCP mask 交错分片 | 不改变 kernel tile 与流水，只在 mask 用 `col*cp_world_size+cp_rank+1` 与 `tot_seqlen_k` 做全局因果裁剪 | `IsEnableDcp` 为模板布尔，DCP 与非 DCP 生成两套 kernel；`tot_seqlen_k` 与 `actual_seqlen_k` 必须由调用方同时给对，否则因果边界错 | 精确的全局因果位置映射；`tot_seqlen_k` 由 `cp_tot_seqused_k[bidb]` 提供，不能外推为本地长度 | sparse + DCP 未被 sparse kernel 支持；`cp_world_size==1` 时 `cp_rank` 必须 0；`cp_tot_seqused_k` 缺省则 DCP 静默关闭 | kernel 模板/host API |

## 纠偏与适用边界

1. **sparse decode 不按 xcore1500 特化**：`get_tile_size` 注释与 sparse dispatch 都说明 xcore1500 复用 xc1000 64×16 kernel；`flash_fwd_sparse_mla_kernel_k64_64x16_8waves_xcore1000.h` 的宏保护是 `__MACA_ARCH__ == 1000`（该文件无 xc1500 版本），在 xcore1500 上是否被编译/运行取决于 `#if` 守卫与 dispatch 对 `run_flash_splitkv_fwd_sparse_mla` 的实例化，需实测确认。不要把 dense 64×32 的结论套到 sparse。
2. **`kBlockTopK=2048` 是 smem 索引缓存，不是 topk 上限**：sparse decode/prefill 用 `kBlockTopK = kNThreads*(16/4) = 512*4 = 2048` 作为 `indices` 的环形缓存大小；实际 `topk` 由 `params.topk` 决定（`kBlockTopK` 只在换块边界与 `apply_sparse_attn_mask<kBlockTopK,...>` 中使用）。`IsEvenTopK = topk % kBlockN == 0`（`kBlockN=16`）。
3. **`#else defined(...)` 预处理器异常**：`mcFlashMLA/csrc/flash_kernel/flash_dense_mla_decode_kernel.h:71` 行尾 token 不符合标准；不要把该行当作条件编译开关依据，应以 `__MACA_ARCH__` 实际编译结果为准。
4. **xcore1000 `kSmemSize` 与实际不一致**：traits 131072 是“最大布局上界”，实际由分段 Q、K/V 同址、半宽 Split O 压到 64 KiB；修改布局或 tile 时需重新逐项核算，不能直接信任 traits 值或 launch clamp。
5. **`fixed_overhead=5` 与 `num_sm_parts` 的 host 预判**：`get_attn_impl_meta` 的 dense/sparse 公式不同（sparse 用 `(sm_count/2)/h_k/(ceil_div(h_q/h_k, 2*64)*s_q)`），且 `FMLA_SM` 只覆盖 `sm_count`；`num_sm_parts` 必须与 `tile_scheduler_metadata.size(0)` 一致，否则 metadata 核的 `now_idx` 断言或越界风险由调用方承担。
6. **`sparse_prefill` 的 Q/KV 形状**：Q 是 `[s_q, h_q, 576]`、KV 是 `[s_kv, 1, 576]`，不是 paged KV；`h_q` 必须是 64 的倍数，`h_q % h_k` 不由 kernel 检查（API 只查 `dtype/stride/shape`）。不要按 `fwd_kvcache_mla` 的 batch/head 维套用。
7. **DCP 不是稀疏路径的一部分**：sparse kernel 的 `Mask<Is_causal>` 不接收 `tot_seqlen_k/cp_world_size/cp_rank`；带 DCP 的调用必须走 dense `fwd_kvcache_mla` 路径。

## 源码证据（固定 HEAD）

| 仓库 | 快照 | 40-char HEAD | 关键路径与行段 |
|---|---|---|---|
| `mcFlashMLA` | `maca-deepdive-mcflashmla-82c9f1bb` | `82c9f1bbda344cef2d17c67e3f4de14b235e4959` | `mcFlashMLA/csrc/flash_dispatch/flash_fwd_dispatch_template.h:67-150`；`mcFlashMLA/csrc/flash_dispatch/flash_fwd_launch_template.h:17-148`；`mcFlashMLA/csrc/flash_kernel/kernel_traits.h:46-115,237-242`；`mcFlashMLA/csrc/flash_api/flash_api.cpp:27-101,96-281,283-357,359-421` |
| `mcFlashMLA` | `maca-deepdive-mcflashmla-82c9f1bb` | `82c9f1bbda344cef2d17c67e3f4de14b235e4959` | `mcFlashMLA/csrc/instantiations/flash_fwd_mla_metadata.cu:7-96`；`mcFlashMLA/csrc/flash_kernel/flash_dense_mla_decode_kernel.h:31-85`；`mcFlashMLA/csrc/flash_kernel/flash_sparse_mla_decode_kernel.h:23-61`；`mcFlashMLA/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h:16-206`；`mcFlashMLA/csrc/utils/static_switch.h:143-196` |
| `mcFlashMLA` | `maca-deepdive-mcflashmla-82c9f1bb` | `82c9f1bbda344cef2d17c67e3f4de14b235e4959` | `mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_mla_kernel_k64_64x16_8waves_xcore1000.h:21-208,210-443`；`mcFlashMLA/csrc/flash_kernel/xcore1500/flash_fwd_mla_kernel_k64_64x32_8waves_xcore1500.h:21-90,112-336`；`mcFlashMLA/csrc/flash_kernel/xcore1000/flash_fwd_sparse_mla_kernel_k64_64x16_8waves_xcore1000.h:23-274`；`mcFlashMLA/csrc/flash_kernel/xcore1000/sparse_prefill_kernel_64x16_8waves_xcore1000.h:19-346`；`mcFlashMLA/csrc/flash_kernel/feature/mask.h:42-123`；`mcFlashMLA/csrc/utils/block_info.h:11-46`；`mcFlashMLA/csrc/flash_api/flash_mla.h:187` |

## 未决问题与验证边界

- **上界 vs 实测**：traits `kSmemSize=131072`、launch clamp 65536/131072 与逐项峰值均为公式推导；未在 C500/C550/C600-U 上查询 `cudaDevAttrMaxSharedMemoryPerMultiprocessor` 或实际 occupancy，xc1000 64×16 是否真能常驻 2 CTA/AP 未验证。
- **sparse xc1500 可执行性**：sparse kernel 文件位于 `xcore1000/` 且带 1000 宏守卫；xcore1500 sparse dispatch 是否通过编译与运行需实测，本卡只确认 dispatch 模板选择。
- **sparse prefill 批量化**：`bidb=0` 且 Q/KV 为无 batch 维；API 的 `s_q` 语义是 token 数还是 batch 维、与上层调用方（DeepSeek V4.1）如何拼接，本仓无调用样例可核。
- **`FMLA_SM` 覆盖的一致性**：`get_mla_decoding_metadata` 用 `FMLA_SM` 计算 `num_sm_parts` 并分配 `tile_scheduler_metadata`；若调用方自行构造 metadata 或 `sm_count` 与 `params.num_sm_parts` 不一致，断言/越界行为未验证。
- **`#else defined(...)` 编译行为**：未在当前 MACA 编译器上确认是 warning 还是 error；若为 error，则 `flash_dense_mla_decode_kernel.h` 需在目标工具链修复后才能用于 xcore1000 dense 路径。
- **DCP 正确性**：未验证 `cp_world_size` 不为 2/4、`cp_tot_seqused_k` 与 `seqlens_k` 不同步、以及 GQA `ngroups>1` 下 `col_idx_limit_right` 的边界；也未验证 `cp_world_size>1 && is_sparse_attn=true` 时 sparse kernel 的静默忽略是否会由上层拦截。
- **关联卡**：[maca-attention-mla-pipelines-and-scheduling](maca-attention-mla-pipelines-and-scheduling.md)、[maca-gather-scatter-paged-kv-moe-ep-overlap](maca-gather-scatter-paged-kv-moe-ep-overlap.md)、[flashmla](../operators/flashmla.md)、[paged-attention](../operators/paged-attention.md)、[split-k](split-k.md)。
