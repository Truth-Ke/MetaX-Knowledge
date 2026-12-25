---
type: Runbook
title: 跨步视图误读：在非连续张量上用形状算术
description: kernel 用逻辑 shape（head*T+token、row*stride(-2)+idx）计算地址，而调用方传入 transpose、slice、storage offset 或 rank-3/4 视图；记录 merge LSE 与 RMSNorm 修复及显式 stride 规则。
tags:
- task.debugging
- task.validation
- topic.data_movement
- topic.memory
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/strided-layout-misread.md
  locator: wiki/patterns/strided-layout-misread.md
- key: merge-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/attention/merge_attn_states.cu#L22-L29
  locator: op/vllm/attention/merge_attn_states.cu#L22-L29, L54-L59, L101-L118
- key: rms-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/layernorm_kernels.cu#L1223-L1233
  locator: op/vllm/layernorm_kernels.cu#L1223-L1233
- key: commit-f325
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/f325795aac1e.md#L1-L40
  locator: sources/commits/mcoplib/f325795aac1e.md#L1-L40
- key: commit-bb5
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/bb5fab97837e.md#L25-L43
  locator: sources/commits/mcoplib/bb5fab97837e.md#L25-L43
- key: commit-d664
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/d664aeb3731e.md#L25-L44
  locator: sources/commits/mcoplib/d664aeb3731e.md#L25-L44
aliases:
- pattern-strided-layout-misread
- strided-layout-misread
- noncontiguous
- lse-stride
- storage-offset
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- contiguous-passes-view-fails
- head-or-row-shift
- rank3-rank4-wrong
steps:
- 对每个张量参数运行 .t()、x[::2]、x[:,1:]、as_strided、storage-offset 切片，并与连续 FP32 参考比较。
- 调试构建打印 kernel 实际收到的 strides；核对地址公式用的是显式 stride 而非 size()。
- 若通用 stride 开销太大，用 TORCH_CHECK 明确拒绝不支持布局，不静默假定 contiguous。
- 需要 .contiguous() 时保留临时张量生命周期并记录分配/延迟/别名变化。
exit_criteria:
- 支持任意 strides 的路径按实际 stride 索引并与参考一致；或明确拒绝非支持布局。
- 向量对齐从 data_ptr()+storage offset 后的实际地址计算。
rollback: 回退到显式 stride 索引或调用 .contiguous() 并记录合同变化；不要仅用 stride(-1)==1 检查放行。
claims:
- id: stride-args-src
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - merge-src
  - rms-src
  locator: merge_attn_states.cu#L22-L29, L54-L59, L101-L118; layernorm_kernels.cu#L1223-L1233
  note: 本地 mcoplib 39511c53 merge_attn_states 显式接收 prefix/suffix/output 的 LSE 与输出 head/token stride；L54-59 suffix 输出复用 prefix_head_stride。layernorm_kernels 计算 input_stride_d2=input.stride(-2)，num_dims>=3 时另取 stride(-3)/stride(-4) 与 shape(-2)/(-3)，按 rank 分解地址；num_tokens==0 在 launch 前 return。
- id: historical-strided-fixes
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - old-wiki
  - commit-bb5
  - commit-d664
  - commit-f325
  locator: wiki/patterns/strided-layout-misread.md; commits/mcoplib/bb5fab97837e.md#L25-L43; commits/mcoplib/d664aeb3731e.md#L25-L44
  note: 旧 Wiki 记录：merge LSE 曾用 lse[head*T+token] 对 [T,H] 转置视图读错权重，f325795aac1e 后改传 strides；RMSNorm rank-3/4 非连续输入曾只用 stride(-2)，bb5fab97837e 修复 qwen3 精度与 rms_norm 非连续支持（改 layernorm_kernels.cu/batch_invariant.hpp）；d664aeb3731e 修 fused_mla_absorb_rotary_emb 精度。旧提交细节本仓未逐行 diff 重放。
gaps: []
---
# 跨步视图误读：在非连续张量上用形状算术

## 症状与触发条件

- 连续输入正确，`.t()`、切片、`as_strided`、storage offset 或 rank-3/4 视图错误；误差随 batch/head/行数增长而非最后维。
- 仅一个 head/一行错位，其他正确；同一张量先 `.contiguous()` 后结果改变。
- `TORCH_CHECK(stride(-1)==1)` 通过却仍错，因为外层 stride 未传入/未使用。

## 诊断证据与机制

| 布局 | 典型错误 | 证据 |
|---|---|---|
| LSE 转置 `[T,H]` | 以 `lse[head*T+token]` 读取，merge 权重随 LSE 差出错 | 旧 Wiki 记录 f325795aac1e 修复；本地 `merge_attn_states.cu:22-29` 已接收 head/token 显式 stride |
| suffix/prefix stride 不同 | `suffix_head_ptr` 复用 `src_head_offset`（由 `prefix_head_stride` 算），`merge_attn_states.cu:54-59` | 本地源码显示当前仍如此；调用方需检查/拒绝不同 head stride |
| RMSNorm rank-3/4 | 展平行共用单一 `stride(-2)`，缺 batch/seq/head 分解 | 旧 Wiki 记录 `bb5fab97837e`（改 `layernorm_kernels.cu`、`batch_invariant.hpp`）；本地 `layernorm_kernels.cu:1223-1233` 当前按 `num_dims` 取 `stride(-2)/(-3)/(-4)` 与对应 shape |
| 切片/步长/存储偏移 | 行起点不在元素 0，向量对齐与地址都错；`data_ptr()` 已含 storage offset 又重复加 | 通用边界规则；本地 topk/store 向量路径参见 vector-access-boundary-fault |

## 处置步骤

1. 对每个张量参数构造 `.t()`、`x[::2]`、`x[:,1:]`、`as_strided`、storage-offset 切片，与连续 FP32 参考整张量比较。
2. 在 kernel 入口/调试打印实际 strides；核对地址公式显式使用 `stride(0/1/-2/-3/-4)`，不依赖 `size()`。
3. 不能避免通用 stride 开销时，用 `TORCH_CHECK` 明确拒绝不支持的布局（含 prefix/suffix stride 不一致），不能静默假设连续。
4. 若调用 `.contiguous()`：保留局部临时对象直到 kernel 完成，记录其分配/延迟/别名影响，并写入合同。
5. 向量化时从 `data_ptr()`（已含 storage offset）计算对齐余数，不假设基址零偏移对齐。

## 退出条件与回滚

- 退出条件：测试矩阵中任意支持布局与 FP32 参考一致，或不被支持的布局被显式拒绝；合同说明“任意 stride 的算术”或“必须 contiguous 且已检查”。
- 回滚：回退到显式 stride 索引或插入 `.contiguous()`（记录变化）；不要放宽检查允许未知布局。

## 反例与停止条件

- **反例：仅按最后维 stride==1 判断 contiguous。** rank-3/4 或切片视图的最后维仍可能 stride=1，但外层 stride 非紧凑。
- **反例：两个 kernel 互相比较通过。** 若共享同一连续假设，两者可同错；用独立连续布局参考。
- **反例：连续输入单测即签收。** 该 bug 只在视图出现，必须使用非连续测试。
- **停止条件：** 合同未说明支持 stride 范围且未测试 transposed/sliced/rank 视图时，不得声称布局安全。

## 参考与旧链接

- 旧 Wiki 页面：[strided-layout-misread](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/strided-layout-misread.md)（`pattern-strided-layout-misread`，`confidence: source-reported`）
- 相关卡：[attention-merge-empty-state](attention-merge-empty-state.md)、[silent-wrong-answer](silent-wrong-answer.md)、[stride-and-empty-state-contract](../optimizations/stride-and-empty-state-contract.md)、[vectorized-loads](../optimizations/vectorized-loads.md)

## 旧链接保留

- [pattern-cache-layout-mismatch](cache-layout-mismatch.md)
- [kernel-rmsnorm](../operators/rmsnorm.md)
- [kernel-flashmla](../operators/flashmla.md)
- [kernel-flash-attention](../operators/flash-attention.md)
