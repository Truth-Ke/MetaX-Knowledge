---
type: Runbook
title: Attention 状态合并：空状态 NaN 与跨步 LSE
description: Chunked prefill/MLA 合并 prefix 与 suffix 在线 softmax 状态时，两侧 LSE 均为 -inf 会产生 NaN；LSE 或输出跨步不一致会读错权重。记录 mcoplib merge_attn_states 源码行为与最小测试。
tags:
- task.debugging
- task.validation
- topic.attention
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/attention-merge-empty-state.md
  locator: wiki/patterns/attention-merge-empty-state.md
- key: merge-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/attention/merge_attn_states.cu#L101-L150
  locator: op/vllm/attention/merge_attn_states.cu#L54-L59, L101-L150
- key: commit-c41
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/c41be95f5d95.md#L1-L40
  locator: sources/commits/mcoplib/c41be95f5d95.md#L1-L40
- key: commit-f325
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/f325795aac1e.md#L28-L40
  locator: sources/commits/mcoplib/f325795aac1e.md#L28-L40
aliases:
- pattern-attention-merge-empty-state
- attention-merge-empty-state
- merge-attn-states
- lse-empty
- chunked-prefill
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- nan-on-empty-chunk
- wrong-merge-weights
- noncontiguous-lse
steps:
- 构造两侧 LSE 均为 -inf、单侧 -inf、均为有限值的输入并对比 FP32 参考。
- 用转置/非连续 LSE [T,H]→[H,T]、非连续 output_lse 以及 prefix/suffix 不同 head stride 的输入测试。
- 检查输出整张量与 FP32 参考，覆盖首个/最后一个 chunk 与空 prefix hit 的 batch。
- 在 kernel 合同中写明空状态分支与 stride 规则，不接受“测试保证不会同时为 -inf”的假设。
exit_criteria:
- 两侧 -inf 返回 prefix_output 与 -inf LSE，不产生 NaN；单侧 -inf 权重为 0。
- 任意支持布局的 LSE/output 按实际 strides 索引，结果与参考一致。
rollback: 回退到空状态特判或连续布局路径；不要用 NaN-safe clamp 掩盖 stride 索引错误。
claims:
- id: empty-state-branch
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - merge-src
  - commit-c41
  locator: op/vllm/attention/merge_attn_states.cu#L105-L150
  note: 本地 mcoplib 39511c53 的 merge_attn_states.cu：将 ±inf 归一化为 -inf，取 max_lse；当 isinf(max_lse) 时若在 prefix 范围写出 prefix_output（fp8 时转换）并写 output_lse=max_lse 后返回，避免 exp(-inf-(-inf)) 的 NaN。
- id: stride-args
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - merge-src
  locator: op/vllm/attention/merge_attn_states.cu#L22-L29, L54-L59
  note: 当前实现接收 prefix/suffix/output 的 head/token stride 并按显式 stride 索引 LSE；但 L54-59 的 suffix_head_ptr 沿用 src_head_offset（由 prefix_head_stride 计算），因此 prefix/suffix 输出 head stride 不同时需额外检查或拒绝。
gaps: []
---
# Attention 状态合并：空状态 NaN 与跨步 LSE

## 症状与触发条件

- Chunked prefill/MLA 合并两个在线 softmax 状态时，部分 batch/chunk 输出 NaN，常见于没有 prefix hit 的首/末 chunk，而其他 batch 完全正确。
- LSE 是转置或切片视图时输出看似合理但权重错误，误差随两侧 log-sum-exp 差值变化。
- kernel 返回成功，只有整张量对比才能发现；只查 `C[0,0]` 或随机非 -inf 输入会漏掉。

## 诊断证据与机制

**机制 1：两侧 LSE 均为 -inf。** 旧公式 `max_lse = max(p_lse, s_lse)`、`w = exp(lse - max_lse)` 在两侧都 -inf 时得到 `exp(-inf - -inf)=NaN`，随后全部输出为 NaN。本地 mcoplib `39511c53` 的 `op/vllm/attention/merge_attn_states.cu:105-150` 显示当前修复：

```cpp
p_lse = std::isinf(p_lse) ? -std::numeric_limits<float>::infinity() : p_lse;
s_lse = std::isinf(s_lse) ? -std::numeric_limits<float>::infinity() : s_lse;
const float max_lse = fmaxf(p_lse, s_lse);
if (std::isinf(max_lse)) {
  // 写出 prefix_output（为空时预期为 0；FP8 输出时做转换）
  // 并以 max_lse 写 output_lse 后 return
}
```

注释说明 MLA 在 chunked prefill 无 prefix hit 时可能产生 `p_lse=s_lse=-inf`。当前源码只对 `max_lse` 为 inf 的分支全量返回；单侧 -inf 时 `exp(-inf - finite)` 仍需结合权重公式验证其严格为 0。历史修复见 `commit-mcoplib-c41be95f5d95`/`f325795aac1e` 记录（旧 Wiki 归因，未逐提交重跑）。

**机制 2：LSE/output 跨步。** 当前函数显式接收 `prefix_lse_head_stride`、`prefix_lse_token_stride`、`suffix_lse_*`、`output_lse_*` 等参数（`merge_attn_states.cu:22-29`），索引 LSE 使用显式 stride。但 `L54-59` 中 `suffix_head_ptr = suffix_output + src_head_offset`，而 `src_head_offset` 由 `prefix_head_stride` 计算；若前缀与后缀输出布局的 head stride 不同，需在调用方检查或拒绝。旧 `[H,T]` 连续索引 `lse[head*T+token]` 对 `[T,H]` 转置视图会静默错位。

## 处置步骤

1. 先验证空状态分支：两侧 -inf；单侧 -inf + 有限值；两侧有限值；以及空 chunk 位于首/尾。
2. 再验证布局：转置 LSE `[T,H]` 视图、非连续 output_lse、带 storage offset/切片视图、prefix 与 suffix 不同 head stride。
3. 检查输入 LSE 中 ±inf 的规范化与 `isinf(max_lse)` 分支；确认 fp8 输出路径下 prefix_output 转换与 LSE 写一致。
4. 用 FP32 参考比较整张量，报告 max_abs/RMSE/cosine；不要用共享同一 stride 假设的另一个 kernel 做参考。

## 退出条件与回滚

- 退出条件：上述空状态与跨步矩阵全部通过 FP32 参考，且合同写清空状态返回值、stride 要求与不支持组合的报错。
- 回滚：保留/恢复显式 `isinf(max_lse)` 分支与显式 stride 索引；不要通过把输出 clamp 成有限值来掩盖 NaN。

## 反例与停止条件

- **反例：随机测试避开 -inf。** 只测有限 LSE 无法覆盖 NaN 路径。
- **反例：单侧 -inf 靠算术“碰巧”得 0。** 仍需显式测试与合同说明；当 LSE 含 +inf/NaN 时行为未定义。
- **反例：prefix/suffix stride 不同仍复用同一 offset。** 当前源码的 `src_head_offset` 只基于 prefix stride，不能假定两输出布局相同。
- **停止条件：** 连续 LSE 或单形状通过不构成证明；空状态与布局合同必须分别覆盖。

## 参考与旧链接

- 旧 Wiki 页面：[attention-merge-empty-state](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/attention-merge-empty-state.md)（`pattern-attention-merge-empty-state`，`confidence: source-reported`）
- 相关卡：[strided-layout-misread](strided-layout-misread.md)、[silent-wrong-answer](silent-wrong-answer.md)、[stride-and-empty-state-contract](../optimizations/stride-and-empty-state-contract.md)、[wave-reduction](../optimizations/wave-reduction.md)、[kernel-flashmla](../operators/flashmla.md)、[kernel-flash-attention](../operators/flash-attention.md)
