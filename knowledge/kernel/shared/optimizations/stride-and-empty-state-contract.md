---
type: Optimization
title: 透传调用者 stride 并显式处理空状态
description: 内核按逻辑形状推导地址或合并权重而忽略调用者传入的布局/空状态会产生静默错误；记录 stride 透传规则、-inf 空状态分支、验证矩阵与修复提交证据。
tags:
- task.optimization
- task.design
- task.debugging
- topic.data_movement
- topic.attention
- topic.debugging
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/stride-and-empty-state-contract.md
  locator: wiki/techniques/stride-and-empty-state-contract.md
- key: commit-merge-stride
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/f325795aac1e.md#L1-L30
  locator: sources/commits/mcoplib/f325795aac1e.md#L1-L30
- key: commit-rmsnorm-rank
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/bb5fab97837e.md#L1-L30
  locator: sources/commits/mcoplib/bb5fab97837e.md#L1-L30
- key: commit-merge-empty
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/c41be95f5d95.md#L1-L30
  locator: sources/commits/mcoplib/c41be95f5d95.md#L1-L30
- key: code-merge-attn
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/attention/merge_attn_states.cu#L92-L125
  locator: op/vllm/attention/merge_attn_states.cu#L92-L125
- key: code-rms-norm
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/rms_norm_vllm.cuh
  locator: kernel/rms_norm_vllm.cuh
aliases:
- technique-stride-and-empty-state-contract
- stride-and-empty-state-contract
- layout
- strided
- contiguous
- softmax
- rmsnorm
- attention
- debugging
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: stride-empty-failure
  kind: code
  section: 规则一：透传 stride，不要推断
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - commit-merge-stride
  - commit-rmsnorm-rank
  - code-merge-attn
  - code-rms-norm
  locator: op/vllm/attention/merge_attn_states.cu#L92-L125
  note: mcoplib merge_attn_states 曾按逻辑形状索引 LSE，转置 [T,H] 视图给出错误 merge 权重；修复后当前 39511c53 源码使用 prefix/suffix_lse_head_stride 与 token_stride 索引（L92-103）。RMSNorm rank-3/4 曾用单一 stride(-2) 扁平化行，修复加 rank dispatch 与向量化连续拷贝。
- id: empty-state-branch
  kind: code
  section: 规则二：空状态是一等分支
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - commit-merge-empty
  - code-merge-attn
  locator: op/vllm/attention/merge_attn_states.cu#L105-L125
  note: 当两侧 LSE 都为 -inf 时 max_lse=-inf 且 -inf-(-inf)=NaN；当前源码在 exp 前检查 std::isinf(max_lse)，输出 prefix_state/0 并返回 -inf LSE（commit c41be95f5d95）。单侧 -inf（权重 0）与零长 prefix 也需覆盖，保证不全 -inf 的随机测试不会触及该分支。
gaps: []
---
# 透传调用者 stride 并显式处理空状态

两类失败共享同一根因：kernel 按逻辑形状推导地址或合并权重，而调用者提供了不同的内存布局或空状态。两者都是静默错误——不崩溃但输出错误。

## 规则一：透传 stride，不要推断

- **二维 LSE/prefix 状态**：传入 `stride(0)` 与 `stride(1)`，按 `base + token * stride(0) + head * stride(1)` 索引。旧实现用 `lse[head * T + token]` 假设连续 `[H,T]`；传入转置 `[T,H]` 视图时 merge 权重错误（KernelWiki commit `f325795aac1e`）。当前固定 mcoplib `39511c53` 的 `op/vllm/attention/merge_attn_states.cu:92-103` 已使用 `prefix_lse_head_stride`/`prefix_lse_token_stride` 与 suffix 对应 stride：

```cpp
float p_lse = prefix_lse[head_idx * prefix_lse_head_stride +
                         token_idx * prefix_lse_token_stride];
float s_lse = suffix_lse[head_idx * suffix_lse_head_stride +
                         token_idx * suffix_lse_token_stride];
```

- **RMSNorm rank 2/3/4**：按 rank 分发，用 `size(-2/-3)` 与 `stride(-2/-3)` 分解 `(batch, seq, head)`；用单一 `stride(-2)` 扁平化行在 rank-3/4 视图上是错的（commit `bb5fab97837e`，修复加 rank dispatch 与向量化连续拷贝）。
- 若通用 stride 形式代价过高，用 `TORCH_CHECK` 显式拒绝，而不是静默误读。先 `.contiguous()` 再算是一种行为改变：会分配内存、改变延迟与别名关系；若采用需在契约中说明。Host 端先确保最后维连续再取 stride 的模式：

```cpp
auto lse = lse_.contiguous();            // only if last dim is not contiguous
int64_t s0 = lse.stride(0), s1 = lse.stride(1);
// device
float v = lse[token * s0 + head * s1];
```

## 规则二：空状态是一等分支

Attention merge 计算 `w = exp(lse_side - max_lse)`。两侧都为 `-inf` 时 `max_lse = -inf`，`-inf - (-inf) = NaN`，整个输出变成 NaN（commit `c41be95f5d95`）。必须在指数前检查状态；当前源码（`merge_attn_states.cu:105-125`）先把 inf 归一为 `-inf`，取 `max_lse = fmaxf(p_lse, s_lse)`，并在 `std::isinf(max_lse)` 时输出 prefix 结果与 `-inf` LSE：

```cpp
if (std::isinf(max_lse)) {          // both sides empty
  output = prefix_state;            // or zero
  out_lse = -INFINITY;
  return;
}
```

还需处理单侧 `-inf`（该侧权重 0）与零长度 prefix。若测试总是保证“两侧不全为 `-inf`”，该分支永远不会被执行。

## 验证与反例

- 对每个张量参数测试 `.t()`、`x[::2]`、`x[:, 1:]`、`as_strided` 视图与 storage-offset 切片；对照连续 float 参考。
- 对 merge 测试：(a) 两侧 LSE 均 `-inf`；(b) 单侧 `-inf`；(c) 转置 LSE；(d) prefix/suffix head stride 不同；(e) 非连续输出 LSE。
- debug 构建打印 kernel 收到的 stride，并断言与假设布局一致。
- **边界**：stride 处理与 `-inf` 分支是必要条件而非充分条件；必须在精确 view 与空状态配置下与 float 参考逐项对比，并且不要用“随机测试未覆盖全空”当作该分支已验证。

## 参考与旧链接

- 旧 Wiki 页面：[stride-and-empty-state-contract](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/stride-and-empty-state-contract.md)（`technique-stride-and-empty-state-contract`）
- 相关卡：[pattern-strided-layout-misread](../runbooks/strided-layout-misread.md)、[pattern-attention-merge-empty-state](../runbooks/attention-merge-empty-state.md)、[technique-vectorized-loads](vectorized-loads.md)、[technique-wave-reduction](wave-reduction.md)
- 旧来源：`commit-mcoplib-bb5fab97837e`、`commit-mcoplib-f325795aac1e`、`commit-mcoplib-c41be95f5d95`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`、`prerequisites`：任意张量参数可能是 view（转置/切片/storage offset/rank 3-4）；对 log-sum-exp 的 merge 必须处理两侧均为 `-inf`。
