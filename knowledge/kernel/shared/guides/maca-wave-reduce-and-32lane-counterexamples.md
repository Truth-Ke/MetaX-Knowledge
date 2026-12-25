---
type: Guide
title: C500 归约/shuffle 建议与 32-lane 反例：源 wiki 与 microbenchmark 对照
description: 源仓补充：hw-limitations 的 Shuffle 延迟大→内置 Reduce/FFT/fast_shuffle 建议与 kernel-reduction 的 __warp_reduce_sum 建议；operator-reduce 页 32-bit mask/offset 16..1 与自身 tl;dr 64-bit 矛盾；3.sgemv kWarpSize=64 但 uint32 mask/offset 16..1；2.reduction WARP_SIZE=32；4.sgemm_tt 5 个版本 kWarpSize=32；microbenchmark 32-lane 硬编码、gWarpSize/gDeviceParams.WarpSize 混用与 wmma_align/cudaDeviceQuery kWarpSize 重定义。
tags:
- task.debugging
- task.validation
- topic.parallelism
- topic.operators
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: hw-shuffle-latency
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L14-L14
- key: reduce-builtin-advice
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/guide/kernel-reduction.md#L98-L98
- key: reduce-correct-fold
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/guide/kernel-reduction.md#L87-L99
- key: op-reduce-tldr
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L3-L3
- key: op-reduce-example
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L75-L85
- key: op-reduce-condition-table
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L96-L96
- key: sgemv-warp
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/3.sgemv/sgemv.cu#L15-L46
- key: sgemm-joint
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/4.sgemm_tt/sgemm_3_joint_tiling.cu#L13-L13
- key: sgemm-128x128
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/4.sgemm_tt/sgemm_3_loop_interchange_128x128x16_16x16_f4.cu#L13-L13
- key: sgemm-64x128
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/4.sgemm_tt/sgemm_3_loop_interchange_64x128x16_8x16_f4.cu#L13-L13
- key: sgemm-bank
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/4.sgemm_tt/sgemm_4_bank_conflict.cu#L13-L13
- key: sgemm-double
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/4.sgemm_tt/sgemm_5_double_buffer.cu#L13-L13
- key: shuffle-warp-fold
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/2.reduction/5_reduction_shuffle.cu#L8-L12
- key: shuffle-warp-size
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/2.reduction/5_reduction_shuffle.cu#L54-L58
- key: mb-shared-latency
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/shared/shared_latency/shared_latency.cu#L11-L11
- key: mb-global-latency
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency/global_latency.cu#L13-L13
- key: mb-global-latency-init-old
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency/global_latency.cu#L82-L82
- key: mb-global-latency-init-new
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency/global_latency.cu#L118-L118
- key: mb-global-latency-sweep
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency_sweep/global_latency_sweep.cu#L13-L13
- key: mb-global-latency-sweep-init
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency_sweep/global_latency_sweep.cu#L99-L99
- key: mb-l2-warp-debug
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/l2_lat_roofline.cu#L16-L16
- key: mb-l2-warp-release
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/l2_lat_roofline.cu#L25-L25
- key: mb-l2-syncwarp
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/l2_lat_roofline.cu#L109-L109
- key: mb-wmma-warp
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma_align/wmma_align.cu#L8-L8
- key: device-query-warp
  role: implementation
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h#L9-L18
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- maca-wave-reduce-and-32lane-counterexamples
- C500 shuffle latency
- fast_shuffle
- warp 32 counterexample
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: builtin-reduce-and-shuffle-latency-guidance
  kind: doc
  section: Shuffle 延迟与内置归约建议
  scope:
    platforms:
    - c500
  evidence:
  - hw-shuffle-latency
  - reduce-builtin-advice
  - reduce-correct-fold
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L14-L14; metax_kernelopt_wiki/wiki/guide/kernel-reduction.md#L98-L98; metax_kernelopt_wiki/wiki/guide/kernel-reduction.md#L87-L99
  note: hw-limitations.md:14 的限制总表写“Shuffle 延迟大 → 使用内置 Reduce 函数、FFT 等优化库、fast_shuffle”（表中未定义 fast_shuffle，源仓也没有其实现/测量）；kernel-reduction.md:98 写“C500 上 __shfl_* 延迟较大，推荐使用内置 __warp_reduce_sum()”。同页 :87-99 给出参考写法：模板 warpReduceSum 在 blockSize>=64 时加 offset=32、再按 16/8/4/2/1 逐步 `__shfl_down_sync(0xffffffffffffffff, sum, offset)` 的 6 步 64-bit mask 版本。这些是文档建议，不是本仓测量；`__warp_reduce_sum` 是否为目标 SDK 内建需按 SDK 头文件确认。
- id: operator-reduce-page-contradiction
  kind: doc
  section: operator-reduce 页自相矛盾的 32-lane 示例
  scope:
    platforms:
    - c500
  evidence:
  - op-reduce-tldr
  - op-reduce-example
  - op-reduce-condition-table
  locator: metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L3-L3; metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L75-L85; metax_kernelopt_wiki/wiki/operators/operator-reduce.md#L96-L96
  note: operator-reduce.md 的 tl;dr（:3）写 C500 WarpSize=64、使用 `__shfl_down_sync` 与 0xFFFFFFFFFFFFFFFF 64-bit mask；使用条件表（:96）也写 C500 Warp=64 应使用 64-bit mask。但同一页“优化后”代码（:75-85）的循环是 `for (int offset = 16; offset > 0; offset /= 2)`，并调用 `__shfl_down_sync(0xffffffff, res, offset)`——32-bit mask 且 offset 从 16 到 1，只覆盖 32-lane fold，缺少 offset=32 与 64-bit mask。这是源页自身矛盾（内联代码不可直接照搬到 C500）；正确参考用 kernel-reduction.md:87-99 的 6 步写法或目标 SDK 内建。未编译验证。
- id: sgemv-32lane-mask-and-offset
  kind: code
  section: sgemv 示例：kWarpSize=64 但 32-bit mask 与 offset 16..1
  scope:
    platforms:
    - c500
  evidence:
  - sgemv-warp
  locator: metax_kernelopt_wiki/wiki/code/3.sgemv/sgemv.cu#L15-L46
  note: sgemv.cu 行 15-17 仍保留注释掉的 32-lane 常量（kWarpSize=32、kFullMask=0xffffffff）；生效配置行 19-21 把 kWarpSize 设为 64、kBlockSize=256，但 kFullMask 仍是 uint32_t 0xffffffff。warpReduceSum（:38-46）用 `__shfl_xor_sync(0xffffffff, sum, 16/8/4/2/1, kWarpSize)`，共 5 个 xor 阶段、起始 offset=16，既没有 offset=32，mask 仍是 32-bit；在 64-lane wave 下按源码字面只会在 32-lane 子组内交换，无法完成 64-lane 全归约（除非调用方另有组合，源文件片段未显示）。这是静态代码反例，未编译/运行，不能断言作者实际运行结果或所有用法都错。
- id: sgemm-and-reduction-shuffle-32lane-examples
  kind: code
  section: 4.sgemm_tt 与 2.reduction 示例中的 32-lane 常量
  scope:
    platforms:
    - c500
  evidence:
  - sgemm-joint
  - sgemm-128x128
  - sgemm-64x128
  - sgemm-bank
  - sgemm-double
  - shuffle-warp-fold
  - shuffle-warp-size
  locator: metax_kernelopt_wiki/wiki/code/4.sgemm_tt/sgemm_3_joint_tiling.cu#L13-L13; metax_kernelopt_wiki/wiki/code/4.sgemm_tt/sgemm_3_loop_interchange_128x128x16_16x16_f4.cu#L13-L13; metax_kernelopt_wiki/wiki/code/4.sgemm_tt/sgemm_3_loop_interchange_64x128x16_8x16_f4.cu#L13-L13; metax_kernelopt_wiki/wiki/code/4.sgemm_tt/sgemm_4_bank_conflict.cu#L13-L13; metax_kernelopt_wiki/wiki/code/4.sgemm_tt/sgemm_5_double_buffer.cu#L13-L13; metax_kernelopt_wiki/wiki/code/2.reduction/5_reduction_shuffle.cu#L8-L12; metax_kernelopt_wiki/wiki/code/2.reduction/5_reduction_shuffle.cu#L54-L58
  note: metax_kernelopt_wiki/wiki/code/4.sgemm_tt/ 下五个示例文件（sgemm_3_joint_tiling.cu、sgemm_3_loop_interchange_128x128x16_16x16_f4.cu、sgemm_3_loop_interchange_64x128x16_8x16_f4.cu、sgemm_4_bank_conflict.cu、sgemm_5_double_buffer.cu）都在第 13 行定义 `constexpr int kWarpSize = 32`，并在第 21 行用 `kBlockDim >= 4 * kWarpSize` 做 static_assert；5_reduction_shuffle.cu 的 warpReduceSum（:8-12）也是 0xffffffff mask 与 offset 16..1 五步；:54 定义 `const int WARP_SIZE = 32`，:58 调用 `warpReduceSum<32>`。这些文件是从 32-lane 体系移植/借用的示例，不能当作 C500 64-lane 正确模板；未编译/运行。
- id: microbenchmark-warp-hardcoding-and-redefinition
  kind: code
  section: microbenchmark 32-lane 硬编码、混用与 kWarpSize 重定义
  scope:
    platforms:
    - c500
  evidence:
  - mb-shared-latency
  - mb-global-latency
  - mb-global-latency-init-old
  - mb-global-latency-init-new
  - mb-global-latency-sweep
  - mb-global-latency-sweep-init
  - mb-l2-warp-debug
  - mb-l2-warp-release
  - mb-l2-syncwarp
  - mb-wmma-warp
  - device-query-warp
  locator: metax_kernelopt_wiki/wiki/code/microbenchmark/src/shared/shared_latency/shared_latency.cu#L11-L11; metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency/global_latency.cu#L13-L13; metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency/global_latency.cu#L82-L82; metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency/global_latency.cu#L118-L118; metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency_sweep/global_latency_sweep.cu#L13-L13; metax_kernelopt_wiki/wiki/code/microbenchmark/src/memory/global_latency_sweep/global_latency_sweep.cu#L99-L99; metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/l2_lat_roofline.cu#L16-L16; metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/l2_lat_roofline.cu#L25-L25; metax_kernelopt_wiki/wiki/code/microbenchmark/src/cache/l2_lat_roofline/l2_lat_roofline.cu#L109-L109; metax_kernelopt_wiki/wiki/code/microbenchmark/src/compute/wmma_align/wmma_align.cu#L8-L8;
    metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h#L9-L18
  note: '(1) 硬编码 32：shared_latency.cu:11 kThreadsPerWarp=32；global_latency.cu:13 kThreadsPerWarp=32；global_latency_sweep.cu:13 kThreadsPerWarp=32；l2_lat_roofline.cu 的 DEBUG 与非 DEBUG 两个分支都在 :16/:25 设 ThreadsPerWarp=32，且 :109 调 __syncwarp()（按 32-lane 语义同步）；wmma_align.cu:8 定义 constexpr int kWarpSize=32。(2) 新旧常量混用：global_latency.cu:82 的旧 initArray 启动用 gWarpSize*8，:118 新路径改成 gDeviceParams.WarpSize*8，而 block 配置仍用 kThreadsPerWarp；global_latency_sweep.cu:99 仍用 gWarpSize*8。(3) 重定义冲突：wmma_align.cu include cudaDeviceQuery.h，而后者在 :12-16 为 #ifdef _NVIDIA 分支定义 constexpr unsigned kWarpSize=32、#elif defined(_METAX) 分支定义 64、两者都未定义时走 #else #error（:9-10 两个宏默认被注释）；wmma_align 再定义同名 constexpr int kWarpSize=32，按 C++ 规则构成同名重定义/类型冲突（编译期错误而非静默错值），且若目标为 _METAX 其数值也与 64 不符。以上均为静态读源码，未编译验证。'
- id: scope-and-evidence-boundary
  kind: doc
  section: 证据边界与适用范围
  scope:
    platforms:
    - c500
  evidence:
  - hw-shuffle-latency
  - reduce-correct-fold
  - sgemv-warp
  - device-query-warp
  - evidence-manifest
  locator: metax_kernelopt_wiki/wiki/arch/hw-limitations.md#L14-L14; metax_kernelopt_wiki/wiki/guide/kernel-reduction.md#L87-L99; metax_kernelopt_wiki/wiki/code/3.sgemv/sgemv.cu#L15-L46; metax_kernelopt_wiki/wiki/code/microbenchmark/common/include/cudaDeviceQuery.h#L9-L18; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 本卡把“源 wiki 自身的 32-lane 示例”作为“不要照抄示例”的可复核反例，并附正确 64-lane 写法对照；这些文件的 32-lane 行为是否在 C500 上产生实际错误数值取决于编译器对 __shfl_xor_sync 32-bit mask/width 参数的实际语义，本仓未运行任何 kernel 或 microbenchmark，不能把 sgemv 片段直接判定为已测缺陷。microbenchmark 文件的 32-lane 常量还会影响其测量口径（若在 64-lane 实际硬件上运行，线程组与指标缩放需重新核对）。本卡来源为本地源仓，仅路径/SHA-256/行段，未编译未运行。
---
# C500 归约/shuffle 建议与 32-lane 反例：源 wiki 与 microbenchmark 对照

**直接结论：C500 手写归约不要照抄源仓库里的 32-lane 示例（`0xffffffff` mask + offset 16..1）；先确认 SDK 内建或使用 64-lane mask 与 offset=32..1，microbenchmark 中的 32-lane 常量也会影响测量口径。**

本卡是公开 runbook [reduction-bottleneck](../runbooks/reduction-bottleneck.md) 与 [warp-lane-assumption](../runbooks/warp-lane-assumption.md) 的补充。它记录本地源仓 `metax_kernelopt_wiki` 中的两条 shuffle 归约建议、源页示例自身存在的 32-lane 假设反例，以及 microbenchmark 代码里的 32-lane 硬编码与常量重定义。

## Shuffle 延迟与内置归约建议

- `arch/hw-limitations.md:14` 的限制总表把“Shuffle 延迟大”的优化策略写成：**使用内置 Reduce 函数、FFT 等优化库、fast_shuffle**。源仓没有给出 `fast_shuffle` 的定义、实现或测量。
- `guide/kernel-reduction.md:98` 写：“C500 上 `__shfl_*` 延迟较大，推荐使用内置 `__warp_reduce_sum()`”。
- 同页 `:87-99` 给出 64-lane 参考写法：模板 `warpReduceSum` 在 `blockSize >= 64` 时先加 `offset=32`，然后 16/8/4/2/1，全部用 `__shfl_down_sync(0xffffffffffffffff, sum, offset)` 的 64-bit mask，共 6 步。

这些是文档建议；`__warp_reduce_sum` 是否为所用 SDK/编译器内建、延迟与收益是否成立，需要按目标 SDK 头文件与实际测量确认。

## operator-reduce 页自相矛盾的 32-lane 示例

`operators/operator-reduce.md` 同时写着两套口径：

- tl;dr 行 `:3` 与使用条件表 `:96`：C500 WarpSize=64，应使用 `__shfl_down_sync(0xffffffffffffffff, ...)` 的 64-bit mask。
- 但“优化后”示例代码 `:75-85`：`for (int offset = 16; offset > 0; offset /= 2)`，调用 `__shfl_down_sync(0xffffffff, res, offset)`——mask 是 32-bit，offset 只到 16，没有 32 步。

也就是说同一页文字说 64-lane、代码却是 32-lane fold。照抄该代码会在 64-lane 硬件上漏掉上半 wave 或合并错误（具体表现取决于 mask/width 语义，本仓未运行）。正确参考是 `kernel-reduction.md:87-99` 的 6 步写法或 SDK 内建。

## sgemv 示例：kWarpSize=64 但 32-bit mask 与 offset 16..1

`code/3.sgemv/sgemv.cu`：

- `:15-17` 是注释掉的 32-lane 配置片段（`kWarpSize=32`、`kFullMask=0xffffffff`）。
- `:19-21` 活跃配置是 `kWarpSize=64`、`kBlockSize=256`，但 `kFullMask` 仍是 `uint32_t 0xffffffff`。
- `:38-46` 的 `warpReduceSum` 用 `__shfl_xor_sync(0xffffffff, sum, 16/8/4/2/1, kWarpSize)`：5 个 xor 阶段、offset 从 16 开始，没有 32。

从源码字面看，它仍停留在 32-lane fold（mask 32-bit、最大 offset=16），与 `kWarpSize=64` 不一致；是否在运行时产生错误还要结合 `__shfl_xor_sync` 的 `width` 参数行为与调用点，本仓未编译、未运行，仅作为静态反例。

## 4.sgemm_tt 与 2.reduction 示例中的 32-lane 常量

- `metax_kernelopt_wiki/wiki/code/4.sgemm_tt/` 五个示例文件（`sgemm_3_joint_tiling.cu`、`sgemm_3_loop_interchange_128x128x16_16x16_f4.cu`、`sgemm_3_loop_interchange_64x128x16_8x16_f4.cu`、`sgemm_4_bank_conflict.cu`、`sgemm_5_double_buffer.cu`）都在第 13 行定义 `constexpr int kWarpSize = 32`，第 21 行 `static_assert(kBlockDim >= 4 * kWarpSize, ...)` 也用 32 计算。
- `code/2.reduction/5_reduction_shuffle.cu`：`:8-12` 的 warpReduceSum 是 0xffffffff mask + offset 16..1 五步；`:54` 定义 `const int WARP_SIZE = 32`；`:58` 调 `warpReduceSum<32>`（文件开头注明部分改编自外部 reduction 教程）。

这些示例不能当作 C500 64-lane 的正确模板；它们恰好说明“源仓库示例也存在 32-lane 残留”。本仓未编译/运行。

## microbenchmark 32-lane 硬编码、混用与 kWarpSize 重定义

- **硬编码 32**：`shared_latency.cu:11`、`global_latency.cu:13`、`global_latency_sweep.cu:13` 都设 `kThreadsPerWarp = 32`；`l2_lat_roofline.cu` 的 DEBUG（`:16`）与非 DEBUG（`:25`）两分支都设 `ThreadsPerWarp = 32`，`:109` 还调用 `__syncwarp()`；`wmma_align.cu:8` 定义 `constexpr int kWarpSize = 32`。
- **新旧常量混用**：`global_latency.cu:82` 的旧 `initArray` 启动使用 `gWarpSize * 8`，`:118` 新路径改用 `gDeviceParams.WarpSize * 8`，但 block 配置仍用 `kThreadsPerWarp`；`global_latency_sweep.cu:99` 仍用 `gWarpSize * 8`。
- **kWarpSize 重定义**：`cudaDeviceQuery.h:12-16` 为 `#ifdef _NVIDIA` 分支定义 `constexpr unsigned kWarpSize = 32`、`#elif defined(_METAX)` 分支定义 64、两者都未定义时走 `#else #error`（`:9-10` 两个宏默认被注释）；`wmma_align.cu` include 该头文件后又在 `:8` 定义 `constexpr int kWarpSize = 32`。同一全局命名空间同名的 constexpr 定义按 C++ 规则是重定义/类型冲突，属于编译期错误而不是静默错值；若目标宏是 `_METAX`，其 32 也与头文件的 64 冲突。以上为静态读源码，未编译。

## 证据边界与适用范围

- 本卡只对 C500 上下文做记录（源页与宏 `_METAX` 对应 64-lane）；C550/C600U 只通过既有公开卡继承，不在这里新增测试结论。
- 未运行任何 kernel/microbenchmark；“32-bit mask 在 C500 上的实际语义”未验证，不能把 sgemv 片段直接当作已测缺陷。
- microbenchmark 的 32-lane 常量还会影响测量口径与指标缩放，引用其结果时必须核对所用版本。
- 来源为本地源仓，只保存路径、SHA-256 与行段；没有编译、profiling 或性能数据。

## 相关卡

- [reduction-bottleneck](../runbooks/reduction-bottleneck.md)、[warp-lane-assumption](../runbooks/warp-lane-assumption.md)：公开主卡与排障步骤。
- [wave-reduction](../optimizations/wave-reduction.md)、[wave64-partial-mask](../runbooks/wave64-partial-mask.md)。
