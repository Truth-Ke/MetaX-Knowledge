---
type: Runbook
title: Split-K 累加漂移：未初始化或被清零的 partial
description: K 被切到多 block 累加到同一输出时，在累加 kernel 内做 init 未定义顺序，会把已累加 partial 清零或返回陈旧输出；记录 GPTQ split-K 历史修复、memset+copy 正确模式与测试。
tags:
- task.debugging
- task.validation
- topic.parallelism
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/split-k-accumulation-drift.md
  locator: wiki/patterns/split-k-accumulation-drift.md
- key: gptq-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/q_gemm.cu#L1919-L1935
  locator: op/vllm/quantization/gptq/q_gemm.cu#L190-L196, L1919-L1935
- key: commit-f03
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/f03ec0122fa7.md#L25-L47
  locator: sources/commits/mcoplib/f03ec0122fa7.md#L25-L47
- key: commit-395
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/39511c53f37e.md#L1-L40
  locator: sources/commits/mcoplib/39511c53f37e.md#L1-L40
- key: commit-f325
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/f325795aac1e.md#L1-L40
  locator: sources/commits/mcoplib/f325795aac1e.md#L1-L40
aliases:
- pattern-split-k-accumulation-drift
- split-k-accumulation-drift
- split-k-init-race
- atomic-init
- gptq-acc
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- nondeterministic-output
- error-grows-with-k
- beta-zero-vs-one-mismatch
- stale-output-noop
steps:
- 检查每个 split-K 路径的输出初始化 owner 与 stream 顺序：必须在任何累加 block 运行前由 host memset / 独立 init kernel / 独立 partial buffer 完成。
- 用 double/FP32 参考测试跨越 grid.z 变化的 size_k（如 128、512、4096、14336）与 beta=0/1；重复运行 10 次比较一致性。
- 对 GPTQ 同时独立测试 zero-point 约定（use_v2_format 的 +0/+1）与 split-K 初始化。
- 检查 silent-noop 分支（flag 置位才写）与输出缓冲是否真的被写。
exit_criteria:
- 所有 grid.z 规模与 beta 情况下输出与参考一致且可复现（若重复运行应无竞态差异）。
- 合同明确初始化 owner、stream 顺序、累加 dtype 与归约顺序。
rollback: 回退到 stream 有序 memset+独立 reduce 或 per-split partial buffer+确定性归约；不要保留 kernel 内 blockIdx.z==0 清零。
claims:
- id: gptq-init-fix
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - gptq-src
  - commit-f03
  - old-wiki
  locator: op/vllm/quantization/gptq/q_gemm.cu#L1919-L1935; commits/mcoplib/f03ec0122fa7.md#L25-L47
  note: 本地 mcoplib 39511c53 q_gemm.cu：split-K 路径先 cudaMemsetAsync(temp_space, 0, size_m*size_n*sizeof(float), stream)，再由各 chunk 写入 temp_space，最后 blasMemcpy 到 c。历史提交 f03ec0122fa7 标题 bigfix for gptq_gemm acc error（改 q_gemm.cu/compat.cuh/ops.h/torch_bindings/unit_test），旧 Wiki 称修复 split-K atomic init 与 zero-point；本仓未重跑旧 commit diff。
- id: zero-offset
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - gptq-src
  locator: op/vllm/quantization/gptq/q_gemm.cu#L190-L196
  note: 'q_gemm.cu L194 const int zero_offset = use_v2_format ? 0 : 1; 说明 GPTQ zero-point 有 +1/+0 两种约定，必须与权重格式一起测试；该开关与 split-K 初始化是两个独立失效源。'
gaps: []
---
# Split-K 累加漂移：未初始化或被清零的 partial

## 症状与触发条件

- 误差随 K 或 `grid.z` 增长，小 K 通过；同一形状多次运行结果不同。
- 第一个输出 tile 更错（z=0 与 z>0 竞态）；`beta=0` 与 `beta!=0` 差异无法用数学解释；或 flag 未置位时静默不写返回成功。
- GPTQ/量化 split-K 同时伴随 zero-point 偏移错误的整体偏差。

## 诊断证据与机制

**机制：累加 kernel 内初始化与其它 split block 无序。** `if (blockIdx.z == 0) out[...] = 0;` 不是初始化：z>0 block 可先累加，随后 z=0 清零已有部分和（旧 Wiki 归因提交 `f03ec0122fa7`）。正确做法是让初始化在所有累加前完成：

1. **stream 有序 device memset + 独立 reduce/copy**：本地 mcoplib `39511c53` `op/vllm/quantization/gptq/q_gemm.cu:1919-1935` 在 split-K 路径先 `cudaMemsetAsync(temp_space, 0, int64_t(size_m)*size_n*sizeof(float), stream)`，各 chunk 写入 `temp_space`，最后由 `blasMemcpy` 写回 `c`。这证明当前固定树采用“host 侧 memset+独立 copy”模式；历史提交 `f03ec0122fa7`（bigfix for gptq_gemm acc error）记录早期修复。
2. **同一 stream 上的独立 init kernel**：在 GEMM 前 launch 清零。
3. **per-split partial buffers + 确定性归约**：不原地 atomic 加，不做 kernel 内 init。

还需明确：
- 累加 dtype：FP32 累加与输出 dtype 累加的漂移不同；即使在输出 dtype 中累加，初始化正确也可能随 `grid.z` 漂移。
- 归约顺序：atomic 模式顺序不定，低比特可能变化；需要确定性时用 partial+reduce。
- GPTQ zero-point：本地 `q_gemm.cu:194` `zero_offset = use_v2_format ? 0 : 1`。错误的约定会改变所有权重，应与初始化竞态分开测试。

## 处置步骤

1. 审核每个 split-K kernel：初始化由谁负责、是否与累加在同一 stream 严格先行、是否有未初始化窗口。
2. 对 `size_k` 跨越不同 `grid.z`（128/512/4096/14336 等）与 `beta=0`/`beta=1`（预填输出）做 double 参考对比。
3. 每个形状连续运行 ≥10 次并比较输出/bitwise 差异；一次确定性通过不证明无 race。
4. 检查 no-op 分支：flag 条件是否导致不写输出；对 `f03ec0122fa7` 修复后的路径确认 temp buffer 分配/清零/回写全链路。
5. GPTQ 分别固定 `use_v2_format` 测试 zero-point 约定，不与 split-K 初始化混因。

## 退出条件与回滚

- 退出条件：所有 K 分区与 beta 组合通过参考，重复运行无异常差异（确定性模式应稳定）；合同写明 init owner、stream 顺序、累加 dtype 与归约顺序。
- 回滚：恢复 stream 有序 memset+reduce 或确定性 partial 归约；不要用更大容差掩盖 race。

## 反例与停止条件

- **反例：单次单 K 通过。** 竞态与清零次序只在某些调度下出现，必须多次运行并跨 grid.z。
- **反例：认为 `beta=0` 已覆盖初始化。** `beta=0` 仍需在正确位置清零；`beta=1` 需要保留预填输出，测试两者语义。
- **反例：用 zero-point 容差修正初始化错误。** 两者影响分布不同：初始化错误影响子集/不稳定，zero-point 错误影响全部权重。
- **停止条件：** 没有明确初始化 owner/stream 顺序的 split-K 路径，不得进入正确性或性能报告。

## 参考与旧链接

- 旧 Wiki 页面：[split-k-accumulation-drift](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/split-k-accumulation-drift.md)（`pattern-split-k-accumulation-drift`，`confidence: source-reported`）
- 相关卡：[split-k](../optimizations/split-k.md)、[atomic-contention](atomic-contention.md)、[fine-grained-quantization](../optimizations/fine-grained-quantization.md)、[silent-no-launch](silent-no-launch.md)

## 旧链接保留

- [pattern-silent-wrong-answer](silent-wrong-answer.md)
- [kernel-dense-gemm](../operators/dense-gemm.md)
- [kernel-quantization](../operators/quantization.md)
