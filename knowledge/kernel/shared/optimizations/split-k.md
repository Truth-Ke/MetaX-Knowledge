---
type: Optimization
title: Split-K 与 split-KV：为不足的平面并行度切开归约维
description: 小 M/头数、大 K/序列长度的 decode 场景把 K 切给额外 block，再归约 partial；记录 GEMM atomic/reduction 两模式、FlashMLA combine 与 mcoplib paged_attention_v2 源码证据、分桶权衡及 32-lane 兼容层陷阱。
tags:
- task.optimization
- task.debugging
- topic.parallelism
- topic.attention
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/split-k.md
  locator: wiki/techniques/split-k.md
- key: gemm-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-gemm-optimization.md
  locator: sources/docs/metax-gemm-optimization.md#L1-L22
- key: flashmla-combine
  role: implementation
  snapshot: practice-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h#L20-L44
  locator: csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h#L20-L44; 文件共 208 行
- key: mcoplib-paged-v2
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/attention/paged_attention_v2.cu#L44-L50
  locator: op/vllm/attention/paged_attention_v2.cu#L44-L50, L80-L96; op/vllm/cuda_compat.h#L3
- key: mctlass-splitk
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/reduction/kernel/reduce_split_k.h#L151-L170
  locator: include/mctlass/reduction/kernel/reduce_split_k.h#L151; include/mctlass/gemm/kernel/gemm_splitk_parallel.h#L55-L80; include/mctlass/gemm/device/gemm_splitk_parallel.h#L1-L40
aliases:
- technique-split-k
- maca
- split-k
- paged-attention
- flash-mla
- attention
- reduction
- tile-scheduling
- decode
- gemm
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- reduction-bottleneck
- atomic-contention
- wave-tail
- low-throughput
claims:
- id: gemm-modes
  kind: doc
  section: GEMM 两种模式
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - gemm-notes
  locator: wiki/techniques/split-k.md; sources/docs/metax-gemm-optimization.md#L1-L22
  note: 旧 Wiki 记录的 GEMM 两种 split-K 模式（atomicAdd 与独立 partial buffer 归约）、K tail 变量 kslice/ksplit/kbegin/ktail=(k-1)%32+1 与 bidz 映射来自来源摘要，未在本仓本地固定源码中复现对应 GEMM 实现。
- id: flashmla-combine
  kind: code
  section: Attention split-KV 与源码证据
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - flashmla-combine
  locator: csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h#L20-L44
  note: 本地 mcFlashMLA 82c9f1bb 94 行 combine 头显示 kMaxSplits=1<<Log_max_splits、kNThreads 按 kBlockM=1/2/其余取 64/128/256、sLSE[kMaxSplits][kBlockM+1]、actual_num_splits==1 时 early return；这是独立 combine 启动，head 按 kBlockM 切分。
- id: paged-attn-v2
  kind: code
  section: Attention split-KV 与源码证据
  scope:
    platforms:
    - c500
  evidence:
  - mcoplib-paged-v2
  locator: op/vllm/attention/paged_attention_v2.cu#L44-L50, L80-L96; op/vllm/cuda_compat.h#L3
  note: 本地 mcoplib 39511c53 launcher 默认 PARTITION_SIZE=512，max_num_partitions=ceil(max_seq_len/512)，主 grid=(num_heads,num_seqs,max_num_partitions)，reduce grid=(num_heads,num_seqs)，reduce 共享内存 2*max_num_partitions*sizeof(float)；cuda_compat.h 定义 WARP_SIZE 32，NUM_WARPS=NUM_THREADS/WARP_SIZE；该端口未见单元测试。
- id: mctlass-splitk
  kind: code
  section: Attention split-KV 与源码证据
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mctlass-splitk
  locator: include/mctlass/reduction/kernel/reduce_split_k.h#L151; include/mctlass/gemm/kernel/gemm_splitk_parallel.h#L55
  note: 公开 mcTlass 3d125cdd 提供 GemmSplitKParallel 与 ReduceSplitK 头，属于独立 partial 缓冲区归约路径；属于公开 2.20.2 分支快照，不等同 SDK MCTLASS。
- id: shape-limits
  kind: doc
  section: 分桶、形状与平台边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - old-wiki
  locator: wiki/techniques/split-k.md
  note: 分桶过少仍欠并行、过多使 combine 与 partial 流量成为瓶颈；变量长/ragged 批次需按估算工作块分配。C550 为家族继承适用，无 C550 运行记录；C600U 的 split 选择需按具体 kernel 与形状复测。
gaps: []
---
# Split-K 与 split-KV：为不足的平面并行度切开归约维

Decode GEMM 的 M 很小（token 数少），attention 的头数/批大小也可能很小，而 K 或 KV 长度很大。只按 MxN 切 tile 时，可能只有少量 block，填不满 104 个 AP，但每个 block 又有大量工作。Split-K 把 K 维分给额外 block：每个 block 计算一段 K 的 partial，再通过第二步归约。它以 workspace、额外全局流量和归约步骤换取并行度，只在平面并行度不足时值得使用。

## GEMM 两种模式

旧 Wiki 记录两类模式：

- **AtomicAdd 模式**：先 `C0 = C0 * beta`，各 K 分区用原子加把 `partial * alpha` 累加到 `C0`。不需要 workspace，但结果依赖原子顺序，分区越多竞争越重。
- **Reduction 模式**：每个分区写独立的 `C[1..nk]`，再由 `CalcDstReduction` 求和。没有原子竞争且可复现，但需要 `nk` 份输出缓冲和一次归约。

旧记录还要求支持 K tail（`K % 32 != 0`），并列出分区变量 `kslice`、`ksplit`、`kbegin`、`ktail = (k-1)%32+1` 与 `bidz` 到 K 分区的映射。这些细节来自来源摘要，本仓没有本地固定 GEMM 源码逐行核对；推荐用于深 K、窄 N，而不是默认开启。

公开 mcTlass `3d125cdd` 的快照里存在 `GemmSplitKParallel`、`gemm_splitk_parallel.h` 与 `ReduceSplitK`（`reduce_split_k.h:151` 的 kernel 入口），对应独立 partial 缓冲区路线；它属于公开 2.20.2 分支快照，不是 SDK 内 MCTLASS 的同版本证据。

## Attention split-KV 与源码证据

Attention 沿 KV 轴切分。每个 split 计算局部输出与局部 log-sum-exp（LSE），combine 按 `exp(lse_i - lse_total)` 重缩放后求和。归约规模是 `splits * head_dim`，split 数既要填满 AP，也不能让 combine 变成新瓶颈。

本地 mcFlashMLA `82c9f1bb` 的 combine 头（`csrc/flash_kernel/flash_fwd_splitkv_mla_combine_kernel.h`，共 208 行）给出直接约束（`L20-44`）：

```cpp
constexpr int kMaxSplits = 1 << Log_max_splits;
constexpr int kNThreads = kBlockM == 1 ? 64 : (kBlockM == 2 ? 128 : 256);
static_assert(kBlockM == 1 || kBlockM == 2 || kBlockM == 4 || kBlockM == 8 || kBlockM == 16 || kBlockM == 32, ...);
__shared__ ElementAccum sLSE[kMaxSplits][kBlockM + 1];
const int split_offset = params.num_splits_ptr[batch_idx];
const int actual_num_splits = params.num_splits_ptr[batch_idx + 1] - split_offset;
FLASH_DEVICE_ASSERT(actual_num_splits <= kMaxSplits);
if (actual_num_splits == 1) return;
```

- `+1` 用于减少 LSE 共享内存的 bank conflict。
- 短序列可被元数据调度器分到 1 个 split，此时 combine 直接 early return。
- combine 是普通独立 grid launch，不属于常驻主 kernel；其 launch 成本也计入 split-K 权衡。
- 旧 Wiki 记录的 FlashMLA 元数据计算 `num_splits` 与 tile-scheduler 区间、partial 缓冲形状 `[batch + num_sm_parts, heads, seqlen_q, ...]` 及 dispatch log 1..8，属于同族接口描述；具体形状沿 `Kernel_traits` 与元数据 ABI 绑定，跨 commit 混用会破坏调度。

本地 mcoplib `39511c53` 的 vLLM split-KV 移植 `op/vllm/attention/paged_attention_v2.cu`（`L44-50, L80-96`）显示：

- 默认模板参数 `NUM_THREADS = 128, PARTITION_SIZE = 512`；
- `max_num_partitions = DIVIDE_ROUND_UP(max_seq_len, PARTITION_SIZE)`；
- 主 grid `(num_heads, num_seqs, max_num_partitions)`，reduce grid `(num_heads, num_seqs)`；
- reduce 共享内存 `2 * max_num_partitions * sizeof(float)`；主 kernel 共享内存取 `max(PARTITION_SIZE*sizeof(float), (NUM_WARPS/2)*head_size*sizeof(float))`。

**兼容层陷阱**：`op/vllm/cuda_compat.h:3` 定义 `#define WARP_SIZE 32`，而 `NUM_WARPS = NUM_THREADS / WARP_SIZE`（`paged_attention_v2.cu:84`）。这是上游 32-lane CUDA 代码移植假设，不是 C500 原生 wave 宽度证据；不要把其中的 reduction mask 搬进原生 64-lane kernel。该文件旧记录还指出 mcoplib 中没有 `paged_attention_v2` 单元测试，因此它是源码证据而非已验证运行结论。

旧 Wiki 还记录了 flashattn `8f279843` 的 `flash_fwd_splitkv_kernel` + `combine_attn_seqk_parallel`、`Split/Append_KV/Is_page_attn` 标志、combine 固定 256 线程及 hdim256/kBlockM4 的 FIXME barrier；这些未在本仓本地固定树逐行复核，作为待核验旧来源保留。

## 分桶、形状与平台边界

- **split 过少**：原来的欠利用仍在。
- **split 过多**：partial 输出、LSE 与 combine 启动线性增长；每个 split 还要重读 query 与其 K 桶元数据。
- **分桶不均**（变长序列、ragged batch）：固定每序列 split 会留尾部；调度器应按估计 block 数分配。
- **确定性**：atomic 模式省 workspace 但顺序不定；reduction 模式多花内存和一次 launch/归约。

| 平台 | 证据 | 边界 |
|---|---|---|
| C500 | 本地 FlashMLA combine、mcoplib paged_attention_v2；公开 mcTlass split-K 头 | split 数随形状/dtype/源 commit 变化，需实测；paged v2 无本地单元测试 |
| C600U | 旧 Wiki 记录 flashmla/flashattn xcore1500 split kernel 与 combine | 未在本仓本地固定源码复核，不能照搬 C500 split 数 |
| C550 | 家族继承适用性 | 无 C550 运行记录；需复测 wave 与 split 阈值 |

适合：长 KV 的 decode attention、深 K 窄 N GEMM、静态分块留尾的 ragged batch。不适合：prefill 或大 batch GEMM（MxN 已铺满 AP）、浅 K、输出极小而 combine 成本与主 kernel 相当。

## 验证与反例

1. 对 `actual_num_splits == 1`、2、`kMaxSplits` 及超出断言值分别测试，确认 combine 早退与 partial 索引。
2. 比较 reduce 前后输出与 LSE，覆盖变长 batch 与短序列。
3. 若使用 atomic mode，重复多次检查低比特差异并确认竞态检查器无告警。
4. K tail `K % 32 != 0` 与 row tail 必须谓词化，防止越界读；验证 L2/内存检查器。
5. 不要在没有 64-lane 原生实现的情况下移植 `WARP_SIZE 32` 归约；先确认当前设备 wave 宽度。
6. 以 `PARTITION_SIZE=512` 为例，native 侧应测量 combine 与主 kernel 时间占比；旧 Wiki 无 split-K benchmark，不能引用未复测的加速比。

## 参考与旧链接

- 旧 Wiki 页面：[split-k](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/split-k.md)（`technique-split-k`）
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`；前置条件：MxN/头×批平面 tiles 不足以铺满 104 AP，且有 workspace 与 combine/reduce 步骤。
- 相关卡：[persistent-kernels](persistent-kernels.md)、[wave-reduction](wave-reduction.md)、[double-buffering](double-buffering.md)、[epilogue-fusion](epilogue-fusion.md)
- 旧来源：`doc-metax-gemm-optimization`、`repo-flashmla-kernel-traits`、`repo-flashmla-readme`、`repo-flashattn-kernel-traits`、`repo-mcoplib-readme`、`repo-mctlass-readme-mx`
