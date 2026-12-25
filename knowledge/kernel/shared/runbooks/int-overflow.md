---
type: Runbook
title: 偏移、页步长与 top-k 边界的整数溢出
description: 长上下文/paged kernel 的页索引乘步长、token×head×dim 与 batch×heads×partitions 乘积可能在 32 位有符号/无符号中溢出；记录 mcoplib MLA 实测、FlashMLA 修复记录与边界检测。
tags:
- task.debugging
- task.validation
- topic.runtime
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/int-overflow.md
  locator: wiki/patterns/int-overflow.md
- key: exp-mla-offset
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-mcoplib-mla-offset.md#L17-L42
  locator: sources/experiments/exp-c500-mcoplib-mla-offset.md#L17-L42
- key: mla-bmm
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/include/bmm.cuh#L90-L100
  locator: op/sglang/include/bmm.cuh#L95-L98, L214-L217
- key: mla-fused
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/include/fused_mla_impl.cuh#L30-L32
  locator: op/sglang/include/fused_mla_impl.cuh#L30-L32, L104-L105
- key: infer-page
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/page.cuh#L286-L301
  locator: include/flashinfer/page.cuh#L286-L301; csrc/page.cu
- key: commit-flashmla-2e7
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/flashmla/2e747f0a42c7.md#L25-L45
  locator: sources/commits/flashmla/2e747f0a42c7.md#L25-L45
- key: commit-flashmla-d4d
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/flashmla/d4d889febbf6.md#L1-L40
  locator: sources/commits/flashmla/d4d889febbf6.md#L1-L40
- key: commit-mcoplib-f325
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/f325795aac1e.md#L1-L40
  locator: sources/commits/mcoplib/f325795aac1e.md#L1-L40
aliases:
- pattern-int-overflow
- int-overflow
- offset-overflow
- block-table
- mla-offset
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- wrong-long-context
- offset-overflow
- sparse-oob
- reducer-tail-dropped
steps:
- 为输入合同计算最大中间乘积：pages×page_stride、tokens×hidden、batch×heads×max_partitions；在乘法前提升到 int64_t/size_t。
- 在最大支持尺寸及其刚超过旧测试点各加一个边界测试（如 mean_sk=32768、大 block table、top-k 跨 2048 窗）。
- 检查消费端接口的索引类型：若契约要求 int32，仅在确认范围后收窄，否则连同输出缓冲和消费者一起扩为 64 位。
- 对 sparse/top-k 断言 topk<=window 或处理余窗；用 canary/OOB sanitizer 验证最后页与尾部。
exit_criteria:
- 所有已接受输入尺寸的中间地址运算在宽类型中计算且与 FP32/参考一致，边界用例通过。
- 在接口/合同记录支持的索引范围、索引类型与超限行为（拒绝或 64 位）。
rollback: 回退到 64 位地址版本或缩小支持范围/拒绝超限输入；不要只改一处乘法而保留其他 32 位中间量。
claims:
- id: mla-offset-lab
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
  evidence:
  - exp-mla-offset
  - mla-bmm
  - mla-fused
  locator: sources/experiments/exp-c500-mcoplib-mla-offset.md#L17-L42; bmm.cuh#L95-L98; fused_mla_impl.cuh#L30-L32
  note: C500 实验记录：mcoplib 39511c53 bmm.cuh 的 packed store 地址 token*heads*576+head*576+lane_offset 与 fused_mla_impl.cuh 的 q_input_offset 使用 32 位项；65,536×128 与 1,048,576×8 基线 q_input cosine 约 0.86/0.89，64 位候选 normalized margin 0.9992，另记录 1,048,576×32 溢出。属于该主机/形状/提交记录。
- id: page-offset-conversion
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
  evidence:
  - infer-page
  locator: include/flashinfer/page.cuh#L286-L301
  note: 本地 McFlashInfer 4d23f89 的 BlockSparseIndicesToVectorSparseOffsetsKernel 以 IdType 计算 block_sparse_indices[indptr[b]+q]*stride_block + r*stride_n；输出/输入索引类型由模板 IdType 决定，csrc/page.cu 提供 stride/int64 上下文。v20 C500 replay 使用 int32 输出且输入有界，不能据此推广大索引。
- id: historical-cases
  kind: doc
  section: 反例与停止条件
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - commit-flashmla-2e7
  - commit-flashmla-d4d
  - commit-mcoplib-f325
  - old-wiki
  locator: sources/commits/flashmla/2e747f0a42c7.md#L25-L45; wiki/patterns/int-overflow.md
  note: FlashMLA 2e747f0a42c7 提交标题为 fix large input length offset overflow（改动 flash_api/dispatch/utils/kernel_traits）；旧 Wiki 记录其 block_table[page]*page_stride 在 int 溢出（总缓存 token×576>2^31），d4d889febbf6 修复 sparse decode top-k 跨 2048 窗 OOB，mcoplib f325 修复 grid.y 16-bit 上限截断 reducer 尾行；这些为提交记录/旧 Wiki 归因，本仓未逐 diff 复现。
gaps: []
---
# 偏移、页步长与 top-k 边界的整数溢出

## 症状与触发条件

- 短/中序列正确，超过阈值后变错或崩溃（旧 Wiki 例：576 宽 MLA KV 总 token 约 3.7M）。
- 单测 `mean_sk=32768` 失败而 4096/8192 通过；最后几页越界写或少数行 NaN。
- sparse/top-k 在 `topk` 跨 2048 窗口且不整除时 fault。
- reducer/网格的 16-bit 维度上限导致尾部行未归约却无报错。

## 诊断证据与机制

| 机制 | 证据 | 说明 |
|---|---|---|
| MLA absorb 地址 32 位 | C500 实验 `exp-c500-mcoplib-mla-offset.md:17-42`；本地 `bmm.cuh:95-98,214-217` 的 `uint32_t offset = out_dim0 * (KV_LORA_RANK + QK_ROPE_HEAD_DIM) * NUM_LOCAL_HEADS + ...`；`fused_mla_impl.cuh:30-32` 的 `uint32_t q_input_offset` | 实验在 65,536×128、1,048,576×8 观察到基线 cosine≈0.86/0.89，64 位候选 margin 0.9992；并记录 1,048,576×32 溢出。固定 mcoplib 源码仍可见 32 位偏移表达，需按实际形状评估 |
| Paged-KV block table 偏移 | 旧 Wiki 与 `commit-flashmla-2e747f0a42c7`（标题：fix large input length offset overflow；改动 flash_api/dispatch/utils/kernel_traits） | `block_table[page] * page_stride` 用 `int` 时，总缓存 token×576 可超 2^31；修复属于旧提交记录，未在本仓重放 |
| Sparse decode top-k 窗口 | 旧 Wiki 与 `commit-flashmla-d4d889febbf6` | 重载 top-k 索引窗口缺少上界，`2048 < topk` 且 `topk % 2048 != 0` 时 OOB；本仓未重跑 |
| Sparse 偏移转换类型 | 本地 McFlashInfer `include/flashinfer/page.cuh:286-301` 的 `BlockSparseIndicesToVectorSparseOffsetsKernel<IdType>` 用模板 IdType 做 `indices[indptr[b]+q] * stride_block + r * stride_n`；`csrc/page.cu` 传 int64 stride | v20 C500 replay 使用 **int32 输出 offsets 且有界输入**；不能把该结果当成大索引安全证明 |
| 16-bit grid 维度上限 | 旧 Wiki 与 `commit-mcoplib-f325795aac1e` 记录 | reducers 行数超过 `warps_per_block * 65535` 时尾行未归约（16-bit grid 维度限制） |

## 处置步骤

1. 列出所有地址乘积与中间量：`page * page_stride`、`block_id * stride_block + r * stride_n`、`token * heads * 576`、`batch * heads * partitions`、scale 索引。先计算最大输入下的中间值，**在乘法前**转 `int64_t`/`size_t`。
2. 检查每个消费端签名：输出偏移/索引缓冲若为 int32，则要么证明范围，要么扩宽缓冲与 API；不能只改生产端乘法。
3. 添加边界测试：最大支持输入、最大页表/页号、`mean_sk=32768` 类型长上下文、sparse `topk` 跨窗口余数、reducer 行数跨 grid 维度上限。
4. 用 canary/内存检查工具验证最后页与输出尾部；跨分支对比 patch 前后的 diff。

## 退出条件与回滚

- 退出条件：在合同声明的最大输入及边界用例上无 OOB/错误，地址运算全程宽类型，索引范围与类型记录到接口合同。
- 回滚：回退到已验证的 64 位地址实现，或显式拒绝超限输入；不要只修一个公式保留其他 32 位乘积。

## 反例与停止条件

- **反例：短序列通过即认为索引安全。** 溢出只在页号/行号大时出现，必须测试接近上限的输入。
- **反例：v20 int32 offset replay 证明 int32 足够。** 实验明确使用有界输入与 int32 输出，需单独测试消费者范围。
- **反例：看到 `uint32_t` 就认为比 `int` 安全。** 无符号 32 位按 2^32 回绕，同样产生错误地址；选择能覆盖范围的类型并检查上限。
- **停止条件：** 任何可能超过类型范围的中间量未加宽或未拒绝，就停止宣称支持该输入规模。

## 参考与旧链接

- 旧 Wiki 页面：[int-overflow](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/int-overflow.md)（`pattern-int-overflow`，`confidence: source-reported`）
- 相关卡：[silent-wrong-answer](silent-wrong-answer.md)、[vectorized-loads](../optimizations/vectorized-loads.md)、[topk-aligned-vectorization](../optimizations/topk-aligned-vectorization.md)、[kernel-flashmla](../operators/flashmla.md)、[kernel-kv-cache](../operators/kv-cache.md)、[kernel-paged-attention](../operators/paged-attention.md)

## 旧链接保留

- [Round-9 C500 evidence](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-mcoplib-mla-offset.md)
