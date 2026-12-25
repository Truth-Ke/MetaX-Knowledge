---
type: Runbook
title: MoE expert 不均、padding 与 kernel-M
description: MoE 层慢于总 token 预期可能来自路由偏斜、每 expert M 向上 padding 到 kernel_m 的浪费、或每 expert/tile 调度与前端开销。记录合同术语、filter_expert 正确性语义、诊断指标与 stop 条件。
tags:
- task.debugging
- task.optimization
- topic.operators
- topic.performance
- topic.parallelism
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/moe-expert-imbalance.md
  locator: wiki/patterns/moe-expert-imbalance.md
- key: moe-w4a16
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/moe_fused_w4a16_cuda.cu#L50-L110
  locator: op/sglang/csrc/moe/moe_fused_w4a16_cuda.cu#L50-L56, L87-L105
- key: grouped-int8
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu#L45-L80
  locator: op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu#L45-L80
- key: gate-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/kernel/fused_moe_gate.cuh#L257-L280
  locator: kernel/fused_moe_gate.cuh#L257-L280, L305-L315
- key: c600-guide-src
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L350-L412
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L350-L412, L1165-L1175
- key: kernel-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L12-L28
  locator: sources/docs/metax-kernel-optimization.md#L12-L28
aliases:
- pattern-moe-expert-imbalance
- moe-expert-imbalance
- expert-skew
- kernel-m
- num-tokens-post-padded
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- moe-slower-than-token-count
- low-ap-utilization-expert-gemm
- padding-waste
- frontend-dominates
steps:
- 采集一层一批的 per-expert token 直方图（min/median/mean/max、max/mean、空 expert、重复选中、-1/EP map）。
- 核对 padding 术语：num_tokens_post_padded（含 padding 的 device buffer）、EM、kernel_m、expert_ids/token_ids、filter_expert；计算 padding_inflation 与 active_tile_ratio。
- 看 timeline 把 align/permute/scatter 前端与 expert GEMM 分开；读 wif/DPC/achieved waves 与 occupancy。
- 按原因处理：路由偏斜→调度/负载均衡；padding→kernel_m/tile A/B；静态每 expert 调度→grouped/persistent；前端小 kernel→融合/减少 launch；activation quant→memory-bound 优化。
exit_criteria:
- 确认瓶颈属于 skew/padding/schedule/frontend 中具体项并改善，或证明不是 expert 不均；filter_expert 与 -1 处理正确。
- 同形状正确性、输出压缩/out_size 语义与指标通过。
rollback: 回退到已验证 MoE 路由/GEMM 路径；不要用 filter_expert 走错分支或忽略 -1 导致 trap 来换取性能。
claims:
- id: contract-terms
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - moe-w4a16
  - grouped-int8
  - gate-src
  - old-wiki
  locator: op/sglang/csrc/moe/moe_fused_w4a16_cuda.cu#L50-L56; grouped_gemm_mctlass_int8_cuda.cu#L45-L80; kernel/fused_moe_gate.cuh#L257-L280
  note: 本地 mcoplib 39511c53：mctlass_fused_moe_kernel_w4a16 参数包含 token_ids、expert_ids、num_tokens_post_padded、N/K/EM/num_valid_tokens/topk/mul_routed_weight（L53-56,87-105），内部传 EM 到 mctlassMoeGemm Arguments；grouped_gemm_mctlass_kernel_int8 用 seg_indptr/weight_indices/m_num_tiles_indptr 的 kGroupedContiguous 参数；kernel/fused_moe_gate.cuh L257-280 对 tid>=NUM_EXPERTS 的虚拟 lane 设 idx_and_weight[0]=-INFINITY 且不写 global_score，WAVE_SIZE=64。
- id: padding-and-cases
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - old-wiki
  - c600-guide-src
  - kernel-notes
  locator: wiki/patterns/moe-expert-imbalance.md; c600-optimization-guide.md#L350-L412, L1165-L1175; sources/docs/metax-kernel-optimization.md#L12-L28
  note: 旧 Wiki 定义 num_tokens_post_padded 为含 padding 的 int32[1] device buffer、EM 为可能最大 GEMM_M、kernel_m 为 get_kernel_m 选出的 M tile；padding_inflation=sum ceil(M_e/kernel_m)*kernel_m / sum M_e。filter_expert=true 支持 -1 并压缩输出、false 对 processed block 中 -1 trap（旧来源合同，未本地运行）。本地 C600-U 指南 L350-412 记录 moe_swiglu_dynamic_quantize 101→593 GB/s（原 expert-centric 仅 32 blocks 等），L1165-1175 记录 moe_softmax_topk latency-bound 192→277 GB/s；均为 C600-U 记录，不是 C500 阈值。
gaps: []
---
# MoE expert 不均、Padding 与 kernel-M

## 症状与触发条件

- MoE 层远慢于总 token 数暗示，且不随字节/FLOPs 变化；grouped expert GEMM AP 利用率低、长尾，或少数热点 expert 占用大部分 GPU。
- 即使直方图“平衡”，每 expert 的 M 向上取整到 kernel tile 仍可能浪费多数 padded 行；前端 align/permute/scatter 也可能主导时间。

三个机制必须分开：**路由偏斜**（热点 expert）、**padding/tile 量化**（`ceil(M_e/kernel_m)*kernel_m` 浪费）、**调度/launch 形态**（每 expert 一 launch/tile 或静态划分，及前端）。

## 诊断证据与机制

### 数据采集

对一层一批采集：

- selected expert 直方图：min/median/mean/max、`max/mean`、空 expert 数、`<kernel_m` 的 expert、重复选中、top-k 权重是否重归一化；EP 下 physical map 与 `-1`。
- `max/mean > 2-4×` 表示路由偏斜；直方图平坦仍慢则查 padding/调度。
- 合同术语（本地 mcoplib 源码与旧 Wiki）：
  - `num_tokens_post_padded`：**含 padding** 后的实际 token 数，int32[1] device buffer；不要当真实 token 数，与原始 selected 计数比较。
  - `EM`：padding 后可能最大 `GEMM_M`，上界；本地 `op/sglang/csrc/moe/moe_fused_w4a16_cuda.cu:53-56,87-105` 将其作为 `mctlassMoeGemm` 参数传入。
  - `kernel_m`：库 `get_kernel_m` 选出的 M tile（随 dtype/量化/shape 变）；浪费 `ceil(M_e/kernel_m)*kernel_m - M_e`。
  - `expert_ids`/`token_ids`：per-block/per-token int32 路由；`filter_expert`：是否允许处理块出现 `-1`，是正确性开关。
  - 本地 `kernel/fused_moe_gate.cuh:257-280`（WAVE_SIZE=64）对虚拟 padding lane 设 `-INFINITY` 且不写 `global_score`，避免参与 top-k；W4A16 mctlassMoE 文件存在但旧 Wiki 指无 build 引用，需构建+测试才能当真。
  - 本地 `grouped_gemm_mctlass_int8_cuda.cu:45-80` 用 `kGroupedContiguous` + `seg_indptr/weight_indices/m_num_tiles_indptr` 的 contiguous grouped 路径。

派生：
```
padding_inflation = sum_e ceil(M_e/kernel_m)*kernel_m / sum_e M_e
active_tile_ratio  = #groups with M_e>0 / #groups issued
```
两者都接近 1 则查调度或前端。旧 Wiki 指出可见代码不验证 `num_tokens_post_padded % kernel_m == 0`；`filter_expert=true` 支持 `-1` 且压缩输出（out_size 变化），`false` 只允许 >=0、processed block 中 `-1` 会 trap（tail 超出 `num_tokens_post_padded` 的 -1 例外）——这些为合同/旧来源，未本地运行验证。

### 指标与 C600-U 参考

- trace：`wif_p75/wif_p25 > 2` 长尾；`dpc_compute_imbalance > 20%` DPC 不均；achieved vs dispatched waves 低；occupancy<25%；mcTracer 分离前端小 kernel。
- 本地 C600-U 指南 `L350-412`：`moe_swiglu_dynamic_quantize` 从 expert-centric 32 blocks/101 GB/s 改 token-centric 达 593 GB/s（逐元素 silu 依赖链使 940 GB/s 的“去 exp”探针不可保精度）；`L1165-1175`：`moe_softmax_topk` 为 latency-bound，192→277 GB/s。均为 C600-U 案例，不是 C500 阈值。
- 旧 Wiki 提及 mctlassEx Masked Group GEMM "SBO" 选项但无定义/语义；只能同形状 A/B，不能当文档化修复。

## 处置步骤

1. 查 per-expert M 直方图与 EP map/无效 id；计算 `padding_inflation`、`active_tile_ratio`。
2. 用 mcTracer 看 step/kernel 时间拆分：前端 align/permute/scatter 是否占主导；expert GEMM 是否只有少数 tile/launch。
3. 按原因处理：
   - 路由偏斜：负载均衡/动态 tile 调度；分组 persistent 跨 expert 取 tile；
   - padding 浪费：允许时 A/B `kernel_m`/tile 大小（大 kernel_m 少 tile 多 padding，小 kernel_m 多 tile/调度开销）；
   - 每 expert 静态 launch：grouped persistent / masked grouped GEMM / split-K（小 M 深 K）；
   - 前端：融合或减少小 launch；activation/quant 是独立 memory-bound pass 时按其优化。
4. 检查 `filter_expert` 与 `-1` 合同：`true`+EP map 时验证压缩输出/out_size；`false` 确认无 processed `-1`。
5. 若 `E` 不在 dispatch 表（旧 Wiki 例 fused_moe_gate_deepseek E∈{256,320,384,448}）或 ep/tp 通信主导，记录为独立限制，不在本地 grouped GEMM 内归因。
6. 同形状正确性/性能 A/B，先排除 memory/compute/wave-tail 通用 bound。

## 退出条件与回滚

- 退出条件：定位并改善具体 skew/padding/schedule/frontend 因素，或证明 expert 不均非限制项；输出压缩/正确性与硬件指标通过。
- 回滚：恢复原 MoE 路由/GEMM 配置；不要用错误 `filter_expert` 分支或丢弃 -1 行换取性能。

## 反例与停止条件

- **反例：“MoE 慢就是 expert 不均”。** 需 token 直方图、padded counts 与 timeline 一致；平坦直方图也可因 padding/launch 慢。
- **反例：把 `num_tokens_post_padded` 当真实 token 数。** 它含 padding；需与 raw selected 计数、EM、kernel_m 对比。
- **反例：SBO 等未定义选项当既定修复。** 无文档语义，必须受控 A/B。
- **反例：把 C600-U 593/940/277 GB/s 当 C500 门槛或跨 kernel 比较。** 只是相邻芯片案例。
- **反例：per-expert launch 之外忽视前端。** align/permute/scatter 多小 kernel 可能主导 step。
- **停止条件：** 未采集直方图/padding 比与时间线拆分，或未确认 `filter_expert` 语义前，不做“expert 不均优化”结论。

## 参考与旧链接

- 旧 Wiki 页面：[moe-expert-imbalance](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/moe-expert-imbalance.md)（`pattern-moe-expert-imbalance`，`confidence: source-reported`）
- 相关卡：[grouped-gemm-persistent](../optimizations/grouped-gemm-persistent.md)、[load-balancing](../optimizations/load-balancing.md)、[persistent-kernels](../optimizations/persistent-kernels.md)、[split-k](../optimizations/split-k.md)、[tail-effect](../optimizations/tail-effect.md)、[fine-grained-quantization](../optimizations/fine-grained-quantization.md)、[moe-routing-corruption](moe-routing-corruption.md)、[wave-tail](wave-tail.md)

## 旧链接保留

- [pattern-launch-bound](launch-bound.md)
- [pattern-atomic-contention](atomic-contention.md)
- [pattern-compute-bound](compute-bound.md)
- [hw-c500](../../../metax/hardware/guides/c500.md)
- [hw-c550](../../../metax/hardware/guides/c550.md)
- [kernel-moe](../operators/moe.md)
- [kernel-grouped-gemm](../operators/grouped-gemm.md)
