---
type: Optimization
title: MoE align 的 block 尺寸、barrier 与 sentinel 契约
description: moe_align_block_size 把 per-token top-k 路由整理为 grouped GEMM 消费的排序 token 与 expert id；记录 prefix 发布 barrier、向量填充不能 ceil 越界、-1 路由不得计成 expert 0 及验证方法。
tags:
- task.debugging
- task.optimization
- topic.operators
- topic.model_architecture
- topic.data_movement
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/moe-align-barrier-sentinel.md
  locator: wiki/techniques/moe-align-barrier-sentinel.md
- key: code-moe-align
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/moe_align_kernel.cu#L68-L85
  locator: op/sglang/csrc/moe/moe_align_kernel.cu#L33-L38; L68-L85; L213-L218
- key: commit-align-fix
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/e80a8a19ca1d.md#L1-L30
  locator: sources/commits/mcoplib/e80a8a19ca1d.md#L1-L30
- key: commit-invalid-expert
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/f325795aac1e.md#L1-L30
  locator: sources/commits/mcoplib/f325795aac1e.md#L1-L30
- key: commit-bulk-39511c53
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/39511c53f37e.md#L1-L30
  locator: sources/commits/mcoplib/39511c53f37e.md#L1-L30
aliases:
- technique-moe-align-barrier-sentinel
- moe-align-barrier-sentinel
- moe-align
- routing
- topk
- barrier
- shared-memory
- atomic
- vectorized-loads
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: moe-align-contract
  kind: code
  section: 契约与当前源码证据
  scope:
    platforms:
    - c500
  evidence:
  - code-moe-align
  - commit-align-fix
  - commit-invalid-expert
  note: moe_align_block_size 将 topk_ids（可含 -1）整理为 sorted_token_ids(max_num_tokens_padded，尾部 sentinel)、expert_ids(max_num_moe_blocks，越界为 -1) 与 num_tokens_post_pad；当前 mcoplib 39511c53 源码以 max_num_tokens_padded/VEC_SIZE 做向量填充加标量尾部（L77-82）、ignore_invalid_expert 分支（L33-38）并在 L217-218 写入 prefix 后 __syncthreads。
- id: moe-align-rules
  kind: doc
  section: 规则与验证
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - commit-align-fix
  - commit-invalid-expert
  - commit-bulk-39511c53
  note: 禁止 ceil 向量填越界（最多写 3 个 int 过界）；prefix 写后必须 barrier 再二分；每个 count/histogram/sort 循环都要一致跳过 -1；atomic ticket 结果需检查 < max_num_tokens_padded；sentinel 不得被后续 permute 解析成真实行（无 expert_map 时也重映射 -1，39511c53）。
gaps: []
---
# MoE align 的 block 尺寸、barrier 与 sentinel 契约

`moe_align_block_size` 把 per-token top-k 路由整理成 grouped GEMM 消费的排序 token 与 expert-id 数组。它有三类独立风险：prefix 在其可见前被发布/读取、向量填充越过分配边界、无效路由（`-1`）被计成 expert 0。

## 契约与当前源码证据

- `topk_ids` 可含 `-1`（被丢弃路由）。
- `sorted_token_ids` 恰有 `max_num_tokens_padded` 个 int32；有效 token 之后区域用 sentinel 填充。
- `expert_ids` 有 `max_num_moe_blocks` 个条目；每个 expert 范围之后的 block 为 `-1` sentinel。
- `num_tokens_post_pad` 是有效排序条目数。

固定 mcoplib `39511c53` 的 `op/sglang/csrc/moe/moe_align_kernel.cu` 已包含对应修复结构：

```cpp
// L77-L82：按向量数填充，再显式标量尾部
int32_t total_vecs = max_num_tokens_padded / VEC_SIZE;
for (int32_t i = threadIdx.x; i < total_vecs; i += blockDim.x) {
  out_ptr[i] = fill_vec;
}
for (int32_t i = total_vecs * VEC_SIZE + threadIdx.x; i < max_num_tokens_padded; i += blockDim.x) {
  sorted_token_ids[i] = numel;
}
// L217-L218：跨 warp 查找前发布 prefix 并 barrier
if (tid < num_experts) prefix[tid] = pre + offset;
__syncthreads();
```

`L33-38` 与 `L105` 的 `if (ignore_invalid_expert && topk_ids[i] < 0) continue;` 在当前源码中可见。历史修复记录：`e80a8a19ca1d` 的 ceil-int4 填超界与缺 barrier；`f325795aac1e` 增加 `ignore_invalid_expert`（默认 false 保留旧契约；gate 输出 `-1` 时应传 true）；`39511c53` 即使无 `expert_map` 也重映射 `-1` 路由。

## 规则与验证

1. **按向量数填充，绝不用 ceil**：`full = max_padded / 4` 个 int4 store，再从 `4 * full` 到 `max_padded` 做标量尾部。`ceil(max_padded/4)` 最多写 3 个 int 越过分配（旧 commit `e80a8a19`）。
2. **prefix 发布要 barrier**：`tid < num_experts` 写 `prefix[tid]`，`__syncthreads()` 后再二分查找。把 prefix 复制到另一缓冲再查而没有第二个 barrier 也是错的——复制可能仍在途。
3. **一致跳过无效 id**：`if (ignore_invalid_expert && topk_ids[i] < 0) continue;` 必须出现在每个 count、histogram 与 sort 循环；把 `-1` 计成 expert 0 会把被丢弃 token 路由进真实 expert。
4. **检查 atomic ticket**：二分结果用作排序索引前需检查 `< max_num_tokens_padded`；饱和计数器不是合法索引。
5. **sentinel 不得进入 GEMM**：sentinel 条目的 token index 不能被后续 permute/scatter 解析为真实行；`expert_map` 为空时也要把 `-1` 重映射为 sentinel（`39511c53`）。

```cpp
int full = max_padded / 4;
for (int v = tid; v < full; v += blockDim.x) vec4_store(&sorted[4 * v], SENTINEL);
for (int i = 4 * full + tid; i < max_padded; i += blockDim.x) sorted[i] = SENTINEL;
__syncthreads();   // 二分查找前确保 prefix 可见
```

**验证（修复片段本身不证明 C500 结果，验证是门槛）：**
- 在 `sorted_token_ids` 分配后放 canary 字，kernel 后检查；对 `max_num_tokens_padded % 4 ∈ {0,1,2,3}` 运行。
- 对比 gate 直方图与对齐后直方图：`sum(hist) == numel - invalid_count`；`ignore_invalid_expert` 开启时输入中每个 `-1` 不得出现在直方图。
- 检查 `expert_ids` 除 `-1` sentinel 外非递减，`num_tokens_post_pad` 等于有效 token 数。
- 用 race checker 跑至少两个 block——缺 barrier 是间歇性的。
- 覆盖 `num_experts ∈ {160,288,320,448,512}` 与全负 `sigmoid+bias` 分数（全部路由无效）。
- **边界**：barrier 与 sentinel 规则防止路由损坏，但不证明 GEMM 结果；晋升前须完成直方图、canary 与 race 检查。

## 参考与旧链接

- 旧 Wiki 页面：[moe-align-barrier-sentinel](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/moe-align-barrier-sentinel.md)（`technique-moe-align-barrier-sentinel`）
- 相关卡：[pattern-moe-routing-corruption](../runbooks/moe-routing-corruption.md)、[pattern-vector-access-boundary-fault](../runbooks/vector-access-boundary-fault.md)、[technique-vectorized-loads](vectorized-loads.md)、[technique-grouped-gemm-persistent](grouped-gemm-persistent.md)
- 旧来源：`commit-mcoplib-e80a8a19ca1d`、`commit-mcoplib-f325795aac1e`、`commit-mcoplib-39511c53f37e`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`、`prerequisites`：一个 block 在共享内存计算每 expert prefix，其他 block/线程二分查找；`sorted_token_ids` 恰按 `max_num_tokens_padded` 个 int32 分配。
