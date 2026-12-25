---
type: Optimization
title: 64-lane wave 的 16-lane 子组归约与共享内存合并
description: 针对 C500/C600 的 64 线程 wave 与 64-bit shuffle mask，记录两级归约模式、mcoplib warp_absmax/分层统计源码、32-lane 兼容层误用反例与边界测试。
tags:
- task.optimization
- task.debugging
- topic.precision
- topic.operators
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/wave-reduction.md
  locator: wiki/techniques/wave-reduction.md
- key: swiglu-absmax
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_swiglu_dq.cu#L84-L101
  locator: op/moe_swiglu_dq.cu#L84-L101
- key: layernorm
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/layernorm_kernels.cu#L275-L290
  locator: op/vllm/layernorm_kernels.cu#L275-L290
- key: int8-quant
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/int8_quant_kernels.cu#L252-L276
  locator: op/int8_quant_kernels.cu#L252-L276
- key: qk-rmsnorm
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/qk_rms_norm.cu#L16-L17
  locator: op/qk_rms_norm.cu#L16-L17, L84
- key: mla-metadata
  role: implementation
  snapshot: practice-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/instantiations/flash_fwd_mla_metadata.cu#L7-L25
  locator: csrc/instantiations/flash_fwd_mla_metadata.cu#L7-L25
- key: c500-guide
  role: reference
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L150-L170
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L150-L170, L640-L730
- key: c600-guide
  role: reference
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L20
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L20
- key: compat-trap
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/cuda_compat.h#L3
  locator: op/vllm/cuda_compat.h#L3
aliases:
- technique-wave-reduction
- maca
- wave-reduction
- warp-shuffle
- 64-lane
- 16-lane-subgroup
- reduction
- softmax
- rmsnorm
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- reduction-bottleneck
- silent-wrong-answer
- low-throughput
claims:
- id: two-level-pattern
  kind: code
  section: 两级归约模式与源码证据
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - swiglu-absmax
  - layernorm
  - int8-quant
  - qk-rmsnorm
  locator: op/moe_swiglu_dq.cu#L84-L101; op/vllm/layernorm_kernels.cu#L275-L290; op/int8_quant_kernels.cu#L252-L276; op/qk_rms_norm.cu#L16-L17
  note: 本地 mcoplib 39511c53 同时展示两种两级实现：moe_swiglu_dq.cu 的 warp_absmax 用 64-bit mask 的 __shfl_down_sync_16 做 16-lane 归约、64-wide 广播同组结果并用 xor(16)/(32) 合并四组；int8_quant 的 sm_size==64 路径把四组结果写 sm_max 后二次 16-lane 归约；layernorm 的 16-lane 行路径明确只在 LANES_PER_ROW==16 使用 __shfl_down_sync_16，8-lane 组保留通用 xor shuffle。
- id: mask-width-rules
  kind: doc
  section: 硬件形状、mask 与误用反例
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - old-wiki
  - c500-guide
  - c600-guide
  - mla-metadata
  - compat-trap
  locator: wiki/techniques/wave-reduction.md; c500-optimization-guide.md#L150-L170; c600-optimization-guide.md#L20; csrc/instantiations/flash_fwd_mla_metadata.cu#L7-L25; op/vllm/cuda_compat.h#L3
  note: C500/C600U wave 为 64 线程（旧 Wiki 设备查询与指南记录），shuffle/vote mask 须 64-bit 且 width 匹配组大小。FlashMLA metadata kernel 固定 __launch_bounds__(32,1,1) 并以 i+=32 循环，是 32-thread 块；mcoplib cuda_compat.h 定义 WARP_SIZE 32 是上游移植假设；二者都不能作为原生 64-lane 归约模板。
- id: empirical-limits
  kind: doc
  section: 性能记录与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - c500-guide
  - c600-guide
  - old-wiki
  locator: c500-optimization-guide.md#L640-L730; c600-optimization-guide.md#L20
  note: C500 指南记录 subgroup shuffle 归约比共享内存树快 2-3x（来源报告，未复测）；C600 指南记录 moe_softmax_topk 用双调网络将关键路径 shuffle 32→3、带宽 192→277 GB/s（仅 C600-U 记录）。C550 为家族继承，无 C550 运行数据。
gaps: []
---
# 64-lane wave 的 16-lane 子组归约与共享内存合并

C500 的硬件 wave 是 64 线程，不是 CUDA 的 32 线程 warp。用 `0xffffffff` mask 调 `__shfl_down_sync` 只会涵盖半个 wave，lane 32-63 留下垃圾或旧值；这是静默错误而非仅性能问题。即便 mask 正确，对 64 lane 做共享内存树也会付出多次 barrier 与 bank conflict。常见高效模式是：先在 16-lane 子组内归约，再合并四个子组 leader。

## 两级归约模式与源码证据

以 64-lane absmax/sum 为例：

1. 每个 lane 先归约私有值。
2. 用 `width=16` 执行 `offset = 8, 4, 2, 1` 的 down shuffle；此后每个 16-lane 组内 lane 0 持有组结果。
3. 合并四个组 leader，有两种做法：
   - **共享内存合并**：每 16 线程写一个 partial 到 `sm_*[NUM_THREADS>>4]`，`__syncthreads()` 后再用 16-lane shuffle 归约；必要时再写第二层 partial。
   - **纯 shuffle 合并**：在组内广播 leader（`__shfl_sync(mask, v, (threadIdx.x & 48), 64)`），再用 `__shfl_xor_sync(..., 16/32, 64)` 合并四组。

本地 mcoplib `39511c53` 的 `op/moe_swiglu_dq.cu:84-101` 使用第二种：

```cpp
#define WARP 64
__device__ __forceinline__ float warp_absmax(float v) {
    v = fmaxf(v, __shfl_down_sync_16(0xffffffffffffffffULL, v, 8));
    v = fmaxf(v, __shfl_down_sync_16(0xffffffffffffffffULL, v, 4));
    v = fmaxf(v, __shfl_down_sync_16(0xffffffffffffffffULL, v, 2));
    v = fmaxf(v, __shfl_down_sync_16(0xffffffffffffffffULL, v, 1));
    v = __shfl_sync(0xffffffffffffffffULL, v, (threadIdx.x & 48), 64);
    v = fmaxf(v, __shfl_xor_sync(0xffffffffffffffffULL, v, 16, 64));
    v = fmaxf(v, __shfl_xor_sync(0xffffffffffffffffULL, v, 32, 64));
    return v;
}
```

注意该文件是本地源码原样（`__shfl_down_sync_16` 是 mcoplib 的封装）；若在独立 C500 translation unit 复现，需展开为 `__shfl_down_sync(mask, v, delta, 16)` 并使用 64-bit mask。

本地 `op/int8_quant_kernels.cu:252-276` 展示共享内存合并路径：`sm_size = NUM_THREADS >> 4`，在 `sm_size == 64` 时先做 16-lane down shuffle，由 `lane_id==0` 写入 `sm_max[group_id]`，`__syncthreads()` 后对 `sm_max` 再执行 16-lane 归约。`op/vllm/layernorm_kernels.cu:275-290` 则明确区分组宽：只有 `LANES_PER_ROW == 16` 使用 `__shfl_down_sync_16` 并广播 lane 0；更窄的 8-lane 组必须保留通用 xor shuffle，否则 16-lane 原语会跨入相邻行。`op/qk_rms_norm.cu:16-17,84` 使用 xor 封装 `__shfl_xor_sync_16`。

## 硬件形状、mask 与误用反例

- C500/C600U wave 为 64 线程（旧 Wiki 记录设备查询 64 wave、2048 threads/AP、104 AP）；`__shfl_sync`、`__shfl_up/down/xor_sync` 与 vote intrinsics 在 C500 上使用 64-bit mask，shuffle width 必须是 2 的幂且不超过 `warpSize=64`。
- 16-lane 子组的好处：四步而非六步；一个 wave 可并行处理四个 token/group 归约；跨共享内存只有四个 leader，shared 流量显著降低，适合 per-token 量化与 per-head 归一化。
- **反例：半 wave mask**。`0xffffffff` 只覆盖 lane 0-31，C500 上会产生“半个 wave 异常”的精度错误；必须用 `0xffffffffffffffffULL` 或准确的活动 lane mask。
- **反例：width/mask 不匹配**。width 不整除组大小、或 mask 未精确覆盖参与 lane，会得到看似合理但错误的结果；divergent lane 调 `__shfl_*_sync` 结果未定义。
- **反例：32-lane 兼容层**。本地 `mcFlashMLA 82c9f1bb` 的 `csrc/instantiations/flash_fwd_mla_metadata.cu:7-25` 固定 `__launch_bounds__(32, 1, 1)` 且循环 `i += 32`，因此该处 32 线程/32-bit mask 只在其块内合法；本地 mcoplib `op/vllm/cuda_compat.h:3` 的 `#define WARP_SIZE 32` 是上游 vLLM 代码移植假设，不是 C500 wave 宽度证据。不要复制到原生 64-lane kernel。
- 原子累加到输出 tile 增加竞争并改变 FP32 低位；只在跨 block 累加（split-K、全局直方图）使用，或改为每 block 写 partial 后确定性归约。

## 性能记录与验证边界

- 本地 mcoplib C500 指南（`c500-optimization-guide.md:150-170, 640-730`）记录：16-thread sub-warp shuffle 相比 full 64-thread shuffle 可减少执行气泡与同步停顿；fused quant 案例中 warp-shuffle subgroup 归约比共享内存树快 2-3x（来源报告，本仓未复现），但它也指出 hidden==128 单组时共享内存/block 专用路径仍可能更好。
- 本地 mcoplib C600 指南（`c600-optimization-guide.md:20`）记录 `moe_softmax_topk` 用双调排序网络把串行 8 轮 argmax 的关键路径 shuffle 从 32 降到 3，带宽 192→277 GB/s；仅 C600-U 记录，不迁移到 C500/C550。
- C550：64-lane wave / 16-lane 子组为家族继承假设，先重新查询设备 wave 并复测已知归约再发布。

**验证清单：**

1. 覆盖 lane 0..63 全参与、部分子组参与与最后一组不足 16 的尾部；比较逐元素参考。
2. 测试组宽 8/16/32/64 及 `LANES_PER_ROW` 不能整除 block 的情况；确认没有跨行串扰。
3. 对全零行、极大/极小值、NaN/±Inf 测试 absmax/softmax 归约定义。
4. 若使用 `__shfl_*_sync` 条件分支，检查收敛与 mask 精确性；可用 canary 捕获半 wave 未更新。
5. 对比 shuffle 与共享内存树在少行/多行、不同 hidden/group 形状下的延迟与吞吐；不要把一个形状的 2-3x 外推。

## 参考与旧链接

- 旧 Wiki 页面：[wave-reduction](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/wave-reduction.md)（`technique-wave-reduction`）
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`；前置条件：硬件 wave 为 64 线程，mask 与 shuffle width 匹配归约组。
- 相关卡：[persistent-kernels](persistent-kernels.md)、[split-k](split-k.md)、[fine-grained-quantization](fine-grained-quantization.md)、[vectorized-loads](vectorized-loads.md)、[standalone row-ops 模板](../examples/operator-template-standalone-row-ops.md)、[rmsnorm](../operators/rmsnorm.md)
- 旧来源：`doc-metax-mxmaca-language-compiler`、`doc-metax-kernel-optimization`、`doc-metax-c500-hw-limitations`、`doc-metax-c500-architecture`、`doc-mcoplib-c500-optimization-guide`、`exp-c500-device-query`、`repo-mcoplib-readme`、`repo-flashattn-readme`

## 旧链接保留

- [improvement record](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/docs/kernelwiki-improvement-plan-2026-12.md)
