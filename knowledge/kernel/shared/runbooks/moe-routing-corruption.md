---
type: Runbook
title: MoE 路由损坏：错误 expert id、偏移与排序行
description: 当 expert GEMM 数值本身正确而输入行已损坏时，定位 align/gate/permute/scatter/prefix 发布环节：记录 -1 路由处理、sentinel 填充越界、prefix barrier、部分 wave 排序与流同步证据及断言。
tags:
- task.debugging
- task.validation
- topic.operators
- topic.precision
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/moe-routing-corruption.md
  locator: wiki/patterns/moe-routing-corruption.md
- key: align-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/moe_align_kernel.cu#L66-L84
  locator: op/sglang/csrc/moe/moe_align_kernel.cu#L33-L41, L66-L84, L102-L110, L216-L218, L326-L390
- key: gate-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/moe_softmax_topk.cuh#L10-L11
  locator: kernel/moe_softmax_topk.cuh#L10-L11, L328-L335
- key: commit-e80
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/e80a8a19ca1d.md#L1-L40
  locator: sources/commits/mcoplib/e80a8a19ca1d.md#L1-L40
- key: commit-8a
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/8aada6c7bfcc.md#L1-L40
  locator: sources/commits/mcoplib/8aada6c7bfcc.md#L1-L40
- key: commit-f325
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/f325795aac1e.md#L1-L40
  locator: sources/commits/mcoplib/f325795aac1e.md#L1-L40
aliases:
- pattern-moe-routing-corruption
- moe-routing-corruption
- moe-align
- sorted-token-ids
- expert-histogram
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- expert-histogram-mismatch
- duplicate-or-missing-tokens
- adjacent-buffer-corruption
steps:
- 导出 topk_ids（含 -1）、门控 per-expert 直方图、align prefix/cumsum、sorted_token_ids[0:num_tokens_post_pad] 及尾部、expert_ids、num_tokens_post_padded、permute expert_first_token_offset。
- 先比较门控直方图与 align 后直方图：不等则停在 gate/align；直方图相等而 offset 不符查 prefix/permute；offset 相符但行陈旧查 launch/流同步。
- 对 num_experts∈{160,288,320,448}（非 64 倍数）、max_num_tokens_padded%4!=0、全负分值、topk_ids 含 -1（有/无 expert_map）、非默认流分别复现。
- 在 sorted_token_ids 尾部与相邻缓冲区放 canary，并做竞态检查；比较 ids/per-expert 行数而非只看 GEMM cosine。
exit_criteria:
- aligned 直方图等于有效 topk 计数（排除被忽略的 -1）；expert_ids 单调且 padding 为 -1。
- sorted_token_ids 每项为有效 token 或明确 sentinel，无越界/未初始化；prefix/offset 在同步后可复现。
rollback: 回退到已验证的 align/permute 实现或禁用 ignore_invalid_expert 之外的未验证路径；保留失败形状的 dump 供复核。
claims:
- id: align-fixes
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - align-src
  - commit-e80
  locator: op/sglang/csrc/moe/moe_align_kernel.cu#L33-L41, L73-L84, L102-L218; commits/mcoplib/e80a8a19ca1d.md#L1-L40
  note: 本地 mcoplib 39511c53 的 align kernel：topk_ids<0 在 ignore_invalid_expert 时跳过（L38,105,285,318）；sentinel 填充按 max_num_tokens_padded/VEC_SIZE 做 int4 批量并单独标量处理余数，注释明确不让最后 int4 越过逻辑分配边界（L73-84）；prefix 在共享内存计算后直接发布并 __syncthreads() 再供二分查找（L216-218）。提交 e80a8a19ca1d 标题为修复 moe_align_kernel prefix 同步，防止意外 expert_ids 传入 moe GEMM。
- id: gate-and-stream
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - old-wiki
  - commit-8a
  - commit-f325
  - gate-src
  locator: wiki/patterns/moe-routing-corruption.md; commits/mcoplib/8aada6c7bfcc.md#L1-L40; commit f325795aac1e
  note: 旧 Wiki 记录：GLM MoE 在 NUM_EXPERTS%64!=0 时对部分 64-lane 排序用全 mask 与 0.0 sentinel，导致 padding lane 参与真实 w/bias 比较并写全局 score，产生错误 expert/NaN（提交 8aada6c7bfcc 改 fused_moe_gate.cuh/moe_fused_gate_opt.cu）；f325795aac1e 增加 ignore_invalid_expert，并记录默认流与调用者流不同步导致 permute 读陈旧 ids；-1 路由在 expert_map 为空时未重映射的条目来自旧 Wiki，本仓未逐行复核。
gaps: []
---
# MoE 路由损坏：错误 expert id、偏移与排序行

## 症状与触发条件

- expert GEMM 用参考权重验证正确，但整层精度漂移或出现 NaN；`expert_ids` 直方图与门控直方图不同。
- 少数 block 收到不可能的 expert，或 token 出现两次；`sorted_token_ids` 相邻缓冲偶发非法访问。
- 少量 token 从输出缺失而其余精确；只在 `num_experts` 非 64 倍数、padding 长度非 4 倍数、`topk_ids` 含 -1、非默认 stream 或 racy 运行时出现。

## 诊断证据与机制

| 机制 | 效果 | 证据/边界 |
|---|---|---|
| `-1` 无效路由计成 expert 0 | 被丢弃 token 进入真实 expert，直方图偏移 | 本地 `moe_align_kernel.cu:38,105,...` 在 `ignore_invalid_expert` 时跳过 `<0`；旧 Wiki 记录 f325795aac1e 新增该开关 |
| ceil 长度 int4 sentinel 填充越界 | 最多写 3 个 int 到 `sorted_token_ids` 外，破坏相邻缓冲 | 本地 `moe_align_kernel.cu:73-84` 已拆成 `max_num_tokens_padded/VEC_SIZE` 个 int4 + 标量余数；提交 e80a8a19ca1d 记录修复 prefix 同步，旧 Wiki 将 ceil sentinel 越界归到同一修复 |
| prefix 无 barrier 发布 | 二分查找读到半写前缀，offset 错误且不稳定 | 本地 `moe_align_kernel.cu:216-218` 直接写 `prefix[tid]=pre+offset; __syncthreads();` 后才进入 expert 查找；提交 e80a8a19ca1d 标题即 prefix 同步修复 |
| 64-lane 排序含 padding lane | 0.0 sentinel 参与比较，错误 expert/NaN/越界 | 旧 Wiki 与提交 `8aada6c7bfcc`（GLM MoE 精度修复）；对应 gate 代码在 `kernel/fused_moe_gate.cuh`，本仓固定树未把该文件列入快照校验 |
| 流不同步/未重映射 | permute 读陈旧 ids 或 sentinel 被解析为 row 0 | 旧 Wiki 记录 f325795aac1e；`fused_moe_gate` 默认流与调用者流需核对，未本地复现 |

## 处置步骤

1. **先抓数据**：对失败形状导出 (1) 含 `-1` 的 `topk_ids`，(2) 门控 per-expert 直方图，(3) align prefix/cumsum，(4) `sorted_token_ids[0:num_tokens_post_pad]` 与尾部，(5) `expert_ids[0:num_m_blocks]`，(6) `num_tokens_post_pad`，(7) permute `expert_first_token_offset`。
2. **分层判定**：门控直方图 ≠ aligned 直方图 → 查 gate/align（`-1`、64-lane padding）；直方图同但 offsets 不同 → 查 prefix barrier/二分；offsets 同但行陈旧 → 查流同步/launch/permute。
3. **最小复现**：`num_experts` 160/288/320/448；`max_num_tokens_padded % 4 != 0`；全负 sigmoid+bias；`topk_ids` 含 -1 且 `expert_map` 空/非空；非默认 CUDA stream；两块竞态发布 prefix。
4. 在 `sorted_token_ids` 尾部与相邻缓冲放 canary，检查 sentinel 是否等于真实 token 之外的值；用竞态检查器跑 prefix。

## 退出条件与回滚

- 退出条件：`sum(gate_hist) == numel - invalid_count`；被跳过的 invalid 不出现在 aligned 直方图；`expert_ids` 非递减且 padding 为 -1；`sorted_token_ids` 每项 `< numel` 或明确 sentinel；`expert_first_token_offset` 非递减并终止于有效行数；canary 与竞态检查通过。
- 回滚：回退到已验证的 align/gate 修复版本；不要通过绕过 `ignore_invalid_expert` 或忽略尾部 canary 让测试通过。

## 反例与停止条件

- **反例：GEMM cosine 高即认为路由正确。** 路由错误可能只影响少量 token；必须比较 ids 与 per-expert 行数。
- **反例：直方图正确即认为 sentinel/尾部正确。** 尾部未初始化或越界写不改变直方图。
- **停止条件：** 任一 histogram/ids/offset/canary/stream 测试未覆盖，或修复只在默认流/单形状验证时，不得标为完成。

## 参考与旧链接

- 旧 Wiki 页面：[moe-routing-corruption](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/moe-routing-corruption.md)（`pattern-moe-routing-corruption`，`confidence: source-reported`）
- 相关卡：[moe-align-barrier-sentinel](../optimizations/moe-align-barrier-sentinel.md)、[wave64-partial-mask](wave64-partial-mask.md)、[topk-aligned-vectorization](../optimizations/topk-aligned-vectorization.md)、[grouped-gemm-persistent](../optimizations/grouped-gemm-persistent.md)

## 旧链接保留

- [pattern-silent-wrong-answer](silent-wrong-answer.md)
- [pattern-silent-no-launch](silent-no-launch.md)
- [kernel-moe](../operators/moe.md)
- [kernel-grouped-gemm](../operators/grouped-gemm.md)
