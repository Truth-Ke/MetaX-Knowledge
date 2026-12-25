---
type: Operator
title: Row gather and standalone scatter-add
description: 行 gather 与独立 scatter-add：row-major FP32/int32 索引/允许重复索引的契约、原子序不确定性、共享内存合并/热行归约策略与 C500 固定 artifact 证据边界。
tags:
- task.lookup
- task.implementation
- topic.operators
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/gather-scatter.md#L1-L48
  locator: wiki/kernels/gather-scatter.md
  role: reference
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: scatter-artifact
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-scatter-add/README.md#L1-L29
  locator: artifacts/templates/standalone-scatter-add/README.md
  role: example
- key: scatter-replay
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-scatter-add/replay-c500/benchmark.json#L1-L738
  locator: artifacts/templates/standalone-scatter-add/replay-c500/benchmark.json
  role: evidence
- key: scatter-correctness
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-scatter-add/replay-c500/correctness.json#L1-L180
  locator: artifacts/templates/standalone-scatter-add/replay-c500/correctness.json
  role: evidence
aliases:
- kernel-gather-scatter
- atomic
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: scatter-add-rows-fp32
  operator: scatter-add
  match:
    layout: row-major
    dtype: fp32
    index_dtype: int32
    duplicate_indices: allowed
  pending:
  - output_rows
  - determinism
  boundary: Indices lie in [0,C). Accumulation uses FP32. Atomic ordering can vary with duplicates.
  semantics: Zero out[C,D], then add src[T,D] into destination rows selected by int32 idx[T].
  fields:
    reference: np.add.at(out, idx, src) on a freshly zeroed out.
  evidence:
  - wiki
variants: []
claims:
- id: contract-scatter-add-rows-fp32
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
  evidence:
  - wiki
  - scatter-artifact
  - scatter-replay
  locator: wiki/kernels/gather-scatter.md#L19
  note: 契约 scatter-add-rows-fp32：zero out[C,D] 后按 int32 idx[T] 把 src[T,D] 加到目标行，FP32 累加，允许重复索引但原子序可变；参考 np.add.at；pending output_rows/determinism；无注册 variants。
- id: scatter-artifact-boundary
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
  evidence:
  - wiki
  - scatter-artifact
  - scatter-replay
  - scatter-correctness
  locator: artifacts/templates/standalone-scatter-add/replay-c500/benchmark.json
  note: 旧 Wiki 记录 Round-8 hybrid dispatch 与 C500 模板重建通过独立参考/KDA check，并在主 workload 测 1.44× 相对 task baseline；为历史 artifact 记录（未在本仓重跑），C550 未验证，不外推性能、无 preferred。
---
# Row gather and standalone scatter-add

## 核心结论

- 契约 `scatter-add-rows-fp32`：先清零 out[C,D]，再把 src[T,D] 按 int32 idx[T] 加到选中的目标行；参考为 `np.add.at(out, idx, src)`。索引必须落在 [0,C)，使用 FP32 累加，重复索引允许但原子顺序可变。
- 实现策略：gather 让相邻 lane 映射到选中源行的相邻列；scatter-add 先清零目标，通用重复情况使用原子操作；小目标可先放 shared memory 合并再刷回全局，单热点行则直接对整段做归约；需要逐位可重复时使用固定归约顺序。
- 待确认契约项：output_rows、determinism；没有变体条目（variants=[]），不要把旧 Wiki 模板记录当作已注册 variant。
- 旧 Wiki 记录 Round-8 `scatter-add-rows-fp32/run_001` 验证独立 hybrid dispatch，C500 上重建模板通过独立参考与 KDA benchmark evidence check，并在主 workload 相对 task baseline 测到 1.44×；这是历史模板 artifact 记录，不是本仓新观测或通用性能。

## 适用条件与反例

- 重复索引下不要假设确定性顺序：原子顺序可变；需逐位重复性时明确固定归约顺序或使用确定性实现。
- 索引越界、未覆盖输出行与奇数 D 是必须测试的边界；不要只测均匀小索引。
- scatter-add 参考必须用 freshly zeroed out 与 `np.add.at`；不能用简单循环覆盖写代替累加。
- C500-only 平台记录（无 C550）；1.44× 为特定主 workload 的历史模板比较，不外推其他 shape/硬件，不选 preferred。

## 契约与变体核对

| contract | operator | match / pending / boundary | 说明 |
|---|---|---|---|
| `scatter-add-rows-fp32` | `scatter-add` | `match={"dtype": "fp32", "duplicate_indices": "allowed", "index_dtype": "int32", "layout": "row-major"}`; `pending=['output_rows', 'determinism']`; boundary=Indices lie in [0,C). Accumulation uses FP32. Atomic ordering can vary with duplicates. | Zero out[C,D], then add src[T,D] into destination rows selected by int32 idx[T]. |

## 证据与验证边界

- 旧 Wiki 固定快照 `wiki/kernels/gather-scatter.md` 与 `artifacts/templates/standalone-scatter-add/README.md`、`replay-c500/benchmark.json`、`replay-c500/correctness.json` 记录模板重建/验证与 C500 对比（2026-11-30 前后）；本仓未重跑模板。
- 契约与边界来自旧 Wiki 固定记录的 `contract_or_variant_extras`；无本地源码 variant 文件可哈希核对。
- SDK 3.8.2.6 environment 仅作历史编译环境参考，不包含该模板的运行证明。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/gather-scatter.md#L1-L48)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：无 variants 条目，只有契约与旧 Wiki 模板 artifact；未在本仓编译/运行 scatter-add/gather；output_rows、determinism 仍 pending；重复索引/单热行/奇数 D 边界未在当前设备重新测试；C550 无验证；1.44× 是旧模板特定 workload 的历史比较，不能外推或作为当前性能声明。

## 详细技术参考（固定旧 Wiki 快照）

For gather, assign adjacent lanes to adjacent columns of the selected source
row. For scatter-add, zero the destination first. Use atomics for the general
duplicate case. If a small destination fits in shared memory, combine there
before flushing global atomics. For a single hot row, reduce the whole segment
directly. Use a fixed reduction order if the caller needs bitwise repeatability.

Cover duplicates, a single hot index, untouched output rows and an odd column
count. Compare with `np.add.at` using the contract's tolerance. Round-8
`scatter-add-rows-fp32/run_001` verifies the standalone hybrid dispatch.
See [archetype](../examples/kernel-archetypes.md#gather-and-scatter).

## Worked template

The [FP32 scatter-add template](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-scatter-add/README.md)
was rebuilt on C500, passed the independent reference and KDA benchmark
evidence check, and measured 1.44× on its main workload against its task
baseline. See the [replay record](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-scatter-add/replay-c500/benchmark.json).

## 相关卡与参考

- [template-kernel-archetypes](../examples/kernel-archetypes.md)
- [pattern-atomic-contention](../runbooks/atomic-contention.md)
- 旧 Wiki 固定来源：`wiki/kernels/gather-scatter.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, atomic, cuda-cpp。
