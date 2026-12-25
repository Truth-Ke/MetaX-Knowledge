---
type: Guide
title: 'MCTlassEx / mcTlass Base C550 能力矩阵与负面索引：attention 空白、Gather int32、softmax epilogue 与 Split-K 边界'
description: C550-PL（MACA 3.10 / mctlassex 0.1.1）MCTlassEx 与 mcTlass Base 的固定能力矩阵：654 个头文件审计中 attention header=0、7 个 softmax 头仅服务 GEMM epilogue/预计算 norm-sum、Gather 迭代器只接受 32 位 int const*、GemmSplitKParallel 无 LSE 合并、TensorReduction 固定 4-D 切片、MCTlassEx MoE/GEMM API 的 dtype/activation/arch 限制，以及新 SDK 到达时的最小重审与恢复条件（不虚构 launch 上限与分配次数）。
tags:
- task.lookup
- task.design
- task.validation
- topic.operators
- topic.architecture
- topic.compilation
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
local_only: true
verification:
  level: unverified
  method: none
  scope_checked: true
  summary: 来源为内部 C550 算子调优经验档案（2026-12-24）与固定公开 mcTlass/mcoplib/vLLM-metax 源码快照；能力矩阵与头文件结论由源码审计支撑，C550 运行时数字未由本仓在物理硬件上重新执行。
sources:
- key: exp-splitkv-weka
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/06_verify_splitkv_weka.md#L3-L59
  locator: 06_verify_splitkv_weka.md
  role: evidence
- key: exp-weka-long
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/07_extend_attn_weka_long.md#L9-L54
  locator: 07_extend_attn_weka_long.md
  role: evidence
- key: exp-extend-prefix
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/05_extend_attention_long_prefix.md#L14-L49
  locator: 05_extend_attention_long_prefix.md
  role: evidence
- key: exp-moe-mega
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/08_moe_mega_large_t.md#L19-L52
  locator: 08_moe_mega_large_t.md
  role: evidence
- key: exp-decode-meta
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/09_decode_metadata_fastpath.md#L30-L52
  locator: 09_decode_metadata_fastpath.md
  role: evidence
- key: exp-extend-p90
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/03_extend_attention_long_p90.md#L20-L52
  locator: 03_extend_attention_long_p90.md
  role: reference
- key: exp-verify-splitkv
  snapshot: c550-operator-experience-20261224
  resource: local-dossier:c550-operator-experience-20261224/04_verify_splitkv.md#L21-L53
  locator: 04_verify_splitkv.md
  role: reference
- key: mt-gather-iter
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/transform/threadblock/predicated_tile_access_iterator.h#L410-L425
  locator: include/mctlass/transform/threadblock/predicated_tile_access_iterator.h
  role: header
- key: mt-gather-get
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/transform/threadblock/predicated_tile_access_iterator.h#L550-L570
  locator: include/mctlass/transform/threadblock/predicated_tile_access_iterator.h
  role: implementation
- key: mt-gather-no-support
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/transform/threadblock/predicated_tile_access_iterator.h#L745-L760
  locator: include/mctlass/transform/threadblock/predicated_tile_access_iterator.h
  role: header
- key: mt-softmax-epi-doc
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/epilogue/threadblock/epilogue_visitor_with_softmax.h#L30-L70
  locator: include/mctlass/epilogue/threadblock/epilogue_visitor_with_softmax.h
  role: header
- key: mt-softmax-epi-write
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/epilogue/threadblock/epilogue_visitor_with_softmax.h#L380-L396
  locator: include/mctlass/epilogue/threadblock/epilogue_visitor_with_softmax.h
  role: implementation
- key: mt-softmax-mainloop
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_softmax_mainloop_fusion_multistage.h#L225-L260
  locator: include/mctlass/gemm/threadblock/mma_softmax_mainloop_fusion_multistage.h
  role: header
- key: mt-softmax-transform
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/warp/softmax_scale_bias_transform.h#L75-L110
  locator: include/mctlass/gemm/warp/softmax_scale_bias_transform.h
  role: implementation
- key: mt-softmax-grouped
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/kernel/gemm_grouped_softmax_mainloop_fusion.h#L412-L426
  locator: include/mctlass/gemm/kernel/gemm_grouped_softmax_mainloop_fusion.h
  role: implementation
- key: mt-softmax-final
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/reduction/kernel/reduce_softmax_final.h#L50-L95
  locator: include/mctlass/reduction/kernel/reduce_softmax_final.h
  role: header
- key: mt-splitk-params
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/kernel/gemm_splitk_parallel.h#L55-L82
  locator: include/mctlass/gemm/kernel/gemm_splitk_parallel.h
  role: implementation
- key: mt-splitk-offset
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/kernel/gemm_splitk_parallel.h#L228-L238
  locator: include/mctlass/gemm/kernel/gemm_splitk_parallel.h
  role: implementation
- key: mt-reduction-rank4
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/reduction/device/tensor_reduce.h#L65-L140
  locator: include/mctlass/reduction/device/tensor_reduce.h
  role: header
- key: vllm-mctlass-import
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/quantization/_python_api_ops.py#L14-L35
  locator: vllm_metax/model_executor/layers/quantization/_python_api_ops.py
  role: example
- key: vllm-mctlass-bf16-moe
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/quantization/_python_api_ops.py#L261-L305
  locator: vllm_metax/model_executor/layers/quantization/_python_api_ops.py
  role: example
aliases:
- mctlass-c550-capability-negative-index
- C550 MCTlassEx 能力矩阵与负面索引
- mctlass-c550-no-attention-header
- mctlass-base-gather-int32-only
- mctlass-softmax-epilogue-vs-attention
- mctlass-splitk-no-lse-merge
- mctlassex-0.1.1-moe-apis
- mctlass-c550-sdk-resume-gate
platforms:
- c550
vendor: metax
hardware_binding: vendor_specific
constraints:
- 本卡的能力矩阵绑定 C550-PL（MACA 3.10.0.15 / mctlassex 0.1.1）上的只读 SDK 审计与公开 mcTlass@3d125cdd 头文件；不同 MACA/mctlassEx 版本必须重新审计，不得把本卡当作未来发行版的永久结论。
- 不得从“缺 attention operator”推导“必须两次 launch”“每次调用都会分配”或具体 workspace 字节数；这些属于未测行为，审计只陈述可直接从头文件/类型/组合顺序证明的缺口。
- 公开 mcTlass@3d125cdd 是 396 个头文件的头文件镜像，不等于容器内 653+1 个文件的完整 SDK；头文件计数与 mctlassEx Python API 限制分别来自内部 C550 审计，不互相替代。
claims:
- id: c550-sdk-audit-scope
  kind: doc
  section: 审计口径与版本快照
  scope:
    platforms:
    - c550
  evidence:
  - exp-splitkv-weka
  - exp-weka-long
  - exp-extend-prefix
  - exp-decode-meta
  locator: 06_verify_splitkv_weka.md#L40-L62; 07_extend_attn_weka_long.md#L24-L36; 05_extend_attention_long_prefix.md#L14-L18
  note: C550-PL 只读审计：mctlassex 0.1.1+metax3.10.0.10、torch 2.10.0+metax3.10.0.10、triton 3.6.0+metax3.10.0.10；mctlass 653 文件 + mctlassEx.h 1 文件 = 654；attention/flash/extend 名称 grep 为空；strict route 3 次 No contract match/exit 3；需逐头检查 iterator/epilogue/split-K/reduction，不能只靠 grep 或 Ex 声明下结论。
- id: softmax-headers-not-attention
  kind: code
  section: 7 个 softmax 头文件的真实职责
  scope:
    platforms:
    - c550
  evidence:
  - mt-softmax-epi-doc
  - mt-softmax-epi-write
  - mt-softmax-mainloop
  - mt-softmax-transform
  - mt-softmax-grouped
  - mt-softmax-final
  - exp-splitkv-weka
  - exp-weka-long
  locator: mcTlass/include/mctlass/epilogue/threadblock/epilogue_visitor_with_softmax.h:30-38; mcTlass/include/mctlass/gemm/warp/softmax_scale_bias_transform.h:84-92; mcTlass/include/mctlass/gemm/kernel/gemm_grouped_softmax_mainloop_fusion.h:419-423
  note: 公开 7 个 softmax 头分三类：EpilogueVisitorSoftmax 在 GEMM epilogue 求每 tile 行 max/sum 并写预分配 ptr_Max_/ptr_Sum_（供后续归约），不归一化也不与 V 收缩；MmaSoftmaxMainloopFusion/GemmGroupedSoftmaxMainloopFusion 依赖预计算 ptr_norm/ptr_sum 与已物化激活，用 SoftmaxScaleBiasTransform 做 h2exp+__hmul2；ApplySoftmaxFinalReduction 仅归约 block_Norm/block_Sum。无 QK^T+online softmax+PV 单核融合。
- id: gather-int32-only
  kind: code
  section: Gather 迭代器：仅 32 位 int const*
  scope:
    platforms:
    - c550
  evidence:
  - mt-gather-iter
  - mt-gather-get
  - mt-gather-no-support
  - exp-splitkv-weka
  - exp-extend-prefix
  locator: mcTlass/include/mctlass/transform/threadblock/predicated_tile_access_iterator.h:414-423,555-567,750-758; 06_verify_splitkv_weka.md#L39-L41; 05_extend_attention_long_prefix.md#L14-L22
  note: PredicatedTileAccessIterator 的 bool Gather 特化硬编码 int const *indices_（32 位），get() 地址为 indices_[strided_index]*params_.stride_*sizeof_bits<Element>/8；若干 layout 特化注释写 no support for gather/scatter。无 int64 迭代器、无 paged-KV/varlen kv_indptr 迭代器；int64 kv_indices 热路径 gather 是首个明确不支持组合（无物化/拷贝约束下）。
- id: splitk-linear-no-lse
  kind: code
  section: Split-K 与归约原语：线性切片，无 split-LSE
  scope:
    platforms:
    - c550
  evidence:
  - mt-splitk-params
  - mt-splitk-offset
  - mt-reduction-rank4
  - exp-splitkv-weka
  - exp-decode-meta
  locator: mcTlass/include/mctlass/gemm/kernel/gemm_splitk_parallel.h:55-82,228-238; mcTlass/include/mctlass/reduction/device/tensor_reduce.h:79-140; 09_decode_metadata_fastpath.md#L32-L35
  note: GemmSplitKParallel 的 Params 只带 splitk_slice_stride，epilogue 前 add_pointer_offset(... * threadblock_tile_offset.k()) 指向线性部分和切片；无 softmax/LSE 合并或 causal draft-chain fold。TensorReduction 硬编码 <4,3> affine reduction、Coord<4>、reduction_index 0..3（3 才 contiguous），不是任意长度序列的标量二分/CSR gather/metadata 搜索原语。
- id: mctlassex-moe-matrix
  kind: code
  section: MCTlassEx 0.1.1 的 MoE/GEMM 能力矩阵
  scope:
    platforms:
    - c550
  evidence:
  - exp-moe-mega
  - exp-weka-long
  - vllm-mctlass-import
  - vllm-mctlass-bf16-moe
  locator: 08_moe_mega_large_t.md#L21-L23; 07_extend_attn_weka_long.md#L34-L36; vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:20-35,261-305
  note: mctlassEx 0.1.1 仅导出 8 个类（ContinuousGroupedGEMM/FusedMoeGEMM/HcPrenormGEMM/MaskedGroupedGEMM/MaskedGroupedGEMMCombine/MegaMaskedGroupedGEMM/ScaledGEMM/SymmBuffer）；FusedMoeGEMM 仅 mul_routed_weight+bias、接受 BF16 但无 activation/combine；ContinuousGroupedGEMM 的 SwiGLU 仅 is_blockwise + float8_e4m3fn；MaskedGroupedGEMMCombine 仅 blockwise 且 arch3/C600（非 C550 arch2/sm80）。vLLM-metax 消费者参数形状一致，无 BF16 activation/combine。
- id: resume-gate-and-no-fabricated-caps
  kind: doc
  section: 最小 SDK 重审与恢复条件
  scope:
    platforms:
    - c550
  evidence:
  - exp-splitkv-weka
  - exp-weka-long
  - exp-extend-prefix
  - exp-extend-p90
  - exp-verify-splitkv
  locator: 06_verify_splitkv_weka.md#L19-L20,56-59; 07_extend_attn_weka_long.md#L34-L37; 03_extend_attention_long_p90.md#L34-L36
  note: 新 MACA/mctlassEx 到来时按序重审：头文件数与 Ex 导出→attention grep→Gather 索引类型/int64/paged-KV→softmax 在线 max/sum 或 split-LSE→SplitK per-row LSE merge→MoE activation/combine dtype 与 arch 门控；正面证据齐备才重开评估。禁止虚构 launch 上限、per-call 分配或 workspace 字节数；不足时保留 BLOCKED/resume。
---

# MCTlassEx / mcTlass Base C550 能力矩阵与负面索引

本卡把 C550-PL 上反复出现的“MCTlass 到底有没有 attention 融合 primitives”问题收敛成一张固定能力矩阵与负面索引。核心结论有两条：**MCTlassEx / mcTlass Base 在 C550 审计快照中没有 attention forward operator**；**7 个带 softmax 的 Base 头文件全部是 GEMM epilogue / 预计算 norm-sum 的辅助组件，不是 QK^T + online softmax + PV 的单核融合**。
本卡只记录可直接从头文件、类型签名与组合顺序证明的负面边界；内部 C550 经验数字统一标注为内部档案证据，未由本仓在物理硬件上重跑。相关接口与元数据约定见 [grouped 元数据](grouped-metadata.md)、[接口选取与构建核验](interface-selection-build.md)、[成功却输出没变](success-but-wrong-output.md)，Split-KV/extend 具体契约见 [C550 Split-KV verify 与 extend-attention 契约](../../shared/optimizations/c550-splitkv-verify-and-extend-attention-contracts.md)。

## 审计口径与版本快照

C550-PL 的可用能力结论不是从单一 grep 推导出来的，而是“固定包版本 + 完整头文件计数 + attention 名称搜索为空 + 逐头读类型/组合”四步叠加。下表冻结当时环境：

| 项 | 观测值 | 来源类型 | 使用注意 |
|---|---|---|---|
| `mctlassex` | `0.1.1+metax3.10.0.10.dsv41torch2.10` | 内部 C550 容器只读审计 | Python 包只导出 GEMM/MoE 包装器；C++ `__mctlassExIn__` 为不透明 pybind 模块 |
| `torch` | `2.10.0+metax3.10.0.10.dsv41` | 内部 C550 容器只读审计 | 与 MACA 3.10.0.15 栈配套 |
| `triton` | `3.6.0+metax3.10.0.10.dsv41torch2.10` | 内部 C550 容器只读审计 | mcTriton 路线另见 [mctriton](../../shared/guides/mctriton.md) |
| Base 头文件 | `/opt/maca/include/mctlass` 653 个 | 内部 C550 审计 | 顶层目录只有 GEMM/conv/layout/epilogue/reduction/blas3/thread/transform 等 |
| Ex 头文件 | `/opt/maca/include/mctlassEx/mctlassEx.h` 1 个 | 内部 C550 审计 | 合计 **654** 个；只有 umbrella 声明，无 attention 目录 |
| attention 名称搜索 | `grep -rliE 'flash.?attention|extend_attention|flash_attn|verify_splitkv|softmax_attention|attention_forward'` → 空 | 内部 C550 审计 | 只证明没有这些命名；负面结论还依赖下节的逐头检查 |
| strict route 查询 | `--route mctlass --strict` 对 flash-attention / extend-attention / attention 均 `No contract match.`（exit 3） | 内部 C550 审计 | 另查 `--route mctlass --api-kind ex-api` 仅 4 个 GEMM/MoE/linear-scale API 页 |

> **版本边界**：公开 `mcTlass@3d125cdd` 快照只有 396 个头文件，是头文件镜像而非容器内完整 653+1 树；本卡用公开头文件核对类型/组合细节（可复核行号），用内部审计记录完整 SDK 计数与 `mctlassEx` Python 包装器限制。两者不能互相冒充。

## 7 个 softmax 头文件的真实职责

在 654 个头文件中，名称含 softmax 的只有 7 个；公开 `mcTlass@3d125cdd` 也保留同一组 7 个头文件。它们解决的是“GEMM 之后或 GEMM 主循环里的 softmax 辅助”，不是 attention：

| 头文件 | 实际角色 | 前置输入 / 产物 | 为什么不等于 fused attention softmax |
|---|---|---|---|
| `epilogue/threadblock/epilogue_visitor_with_softmax.h` | `EpilogueVisitorSoftmax` 求每 tile 行 max/sum | row-major tile → 预分配 `ptr_Max_`/`ptr_Sum_`（带 `column_offset_`/`batch_stride_Max/Sum`） | 头文件写 partial 结果用于 further full reduction；只存原始结果，不归一化、不与 V 收缩 |
| `gemm/threadblock/mma_softmax_mainloop_fusion_multistage.h` | 将 scale/bias 变换嵌进多 stage MMA 主循环 | 模板参数 `IteratorNormSum_`，从全局读 norm/sum | 消费**预计算** norm/sum 与物化激活，非在线 row-max/sum |
| `gemm/threadblock/default_mma_softmax_mainloop_fusion.h` | 上述主循环的默认策略装配 | 选择 `IteratorNormSum` 与 warp 变换 | 仍是 norm/sum 驱动，不含 QK/PV 两个 GEMM 的融合 |
| `gemm/warp/softmax_scale_bias_transform.h` | warp 级 `SoftmaxScaleBiasTransform`：`h2exp(act - norm) * sum`（`__hsub2`/`h2exp`/`__hmul2`） | 激活 fragment + `NormSumOperand`（`__half2` 成对 norm/sum） | 只做逐元素 affine-exp 变换；非 online、无 row-max 统计、无 LSE |
| `gemm/kernel/gemm_grouped_softmax_mainloop_fusion.h` | grouped GEMM 主循环融合 kernel | `Params` 带 `ptr_norm`/`ptr_sum`，每 problem 构造 `iterator_norm_sum(...)` | 需预计算 norm/sum；无 causal mask/paged gather/PV |
| `gemm/kernel/default_gemm_grouped_softmax_mainloop_fusion.h` | grouped softmax-fused GEMM 的默认 type 装配 | 组合默认 Mma/Epilogue/Swizzle | 仍是 GEMM epilogue/mainloop 组合件 |
| `reduction/kernel/reduce_softmax_final.h` | `ApplySoftmaxFinalReduction`：对 partial max/sum 做最终归约 | `Arguments` 含 `block_Norm`、`block_Sum`、`offset_Norm_Device`、`offset_Sum_Device`、`batch_stride_Max/Sum` | 只归约已存在的 partial 统计，不产生分数矩阵，不做 QK/PV |

**判定公式**：若需求同时包含 `QK^T → 在线行 max/sum → 归一化/指数化 → PV`，且不允许物化 `R × total_prefix` 分数或额外 reduction kernel，那么这 7 个头文件没有一项可单独或直接组合替代。可证明的正面能力只有“GEMM epilogue partial max/sum”“预计算 norm/sum 的 mainloop 变换”“partial 最终归约”。

```text
mcTlass Base 现有 softmax 组合能力（非 attention 单核）
  [GEMM tile] --EpilogueVisitorSoftmax--> partial Max/Sum (global arrays)
                                              |
                                              v
                                    ApplySoftmaxFinalReduction
  [已物化激活 + 预计算 norm/sum] --SoftmaxScaleBiasTransform--> [下一 GEMM]
                                      exp(act - norm) * sum
  缺口：没有把 QK^T 分数留在片上并做 online softmax + PV 的 kernel
```

## Gather 迭代器：仅 32 位 int const*

`PredicatedTileAccessIterator` 支持 `bool Gather` 模板开关，但索引类型写死为 32 位：

```cpp
// mcTlass/include/mctlass/transform/threadblock/predicated_tile_access_iterator.h:414-421
/// offset = contiguous_offset + indices[strided_offset]
/// Gather indices
int const *indices_;
```

实际寻址在 `get()` 中展开为 `indices_[strided_index] * params_.stride_ * sizeof_bits<Element>/8`，返回值叠加到 `pointer_ + contiguous_offset + strided_offset`。其他 layout 特化的构造签名虽然也接收 `int const *indices = nullptr`，但注释明确写 `note no support for gather/scatter at this specialization`；也就是说 `Gather` 只在一部分 dense row/col-major 迭代器路径上成立，而不是通用间接访存。

| 需求 | 现有 Iterator 是否支持 | 证据 |
|---|---|---|
| 32 位 `int const*` 按行/列 gather | 是（部分特化） | `indices_` 类型固定 `int const *`；`get()` 直接做 32 位下标乘法 |
| int64 `kv_indices` 直接 gather | 否 | 无 int64 iterator；需先把索引转成 int32 并写回设备缓冲，构成额外拷贝/物化 |
| ragged `kv_indptr` / paged-KV 变长每行表 | 否 | 只有 `indices_` 单表与固定 `params_.stride_`，没有 per-batch 起点或页表语义 |
| 无拷贝热路径 gather | 否（当输入为 int64） | 类型转换需要设备 kernel 与中间缓冲；违反禁止额外分配/拷贝的调用契约时无法满足 |

**直接后果**：C550 的 verify/extend 场景若使用 INT64 `kv_indices`（page_size=1 NHD 槽位表），在“不物化、不额外拷贝”的约束下，MCTlass Base gather 路线在入口就失败——这是比“softmax 不好融合”更早的不可满足点。不能把它描述成“只需两次 launch”或“只在某次调用里多一次分配”。

## Split-K 与归约原语：线性切片，无 split-LSE

### `GemmSplitKParallel` 只写线性部分和

`GemmSplitKParallel::Params` 含 TensorRef 与 `int64_t splitk_slice_stride`、`gemm_k_size`；构建 D iterator 后执行：

```cpp
iterator_D.add_pointer_offset(params.splitk_slice_stride * threadblock_tile_offset.k());
```

即每个 K-slice CTA 把结果写到按 `k` 分隔的线性 workspace 区域，再由独立串行 reduction kernel 求和；没有 per-row `(max,sum)`、LSE 权重或 causal draft-chain fold。

### `TensorReduction` 固定 4-D affine 语义

`reduction/device/tensor_reduce.h` 的 `TensorReduction` 在类型层固定：

```cpp
using ReductionDeviceStridedOperator   = TensorReductionAffineStrided<   4, 3, ...>;
using ReductionDeviceContiguousOperator = TensorReductionAffineContiguous<4, 3, ...>;
Coord<4> extent_affine;
switch (reduction_index) { case 0: ... case 3: ... }
```

也就是说 rank 固定为 4、reduced rank 固定为 3，`reduction_index` 只能在 0..3 中选，`reduction_index == 3` 才走 contiguous 变体，其余走 strided 变体。它能做固定 4-D 张量的 affine 归约（以及 split-K workspace 语义），但不能表达：

- 对变长序列长度向量做标量整数二分搜索、`cdiv`、clamp 与分支优先级；
- 按运行时 row stride 的 CSR 索引 gather/copy；
- 任意 active split 数上的 per-row LSE merge；
- 运行时 `num_seqs` 驱动的 metadata 搜索或 block 表生成。

### 负面索引（C550 审计快照）

| 缺失原语 | 典型需求 | 为什么现有组件不可直接替代 | 不应声称 |
|---|---|---|---|
| attention forward operator | BF16 GQA 8Q/1KV、D=256、causal extend + paged prefix gather | 无 attention 目录/头文件；GEMM+softmax 组件无法在一次 kernel 内完成 QK^T→softmax→PV | 不能声称“支持 attention 但要走 2-launch”或“已经支持 C550” |
| int64 / paged-KV gather operand | verify split-KV / extend 的 INT64 `kv_indices` | `Gather` 仅 `int const*`，无 per-row indptr/page 表 | 不能声称“加一个 int64 特化即可零拷贝” |
| online-softmax / split-LSE epilogue or reduction | split-KV 合并、causal draft fold | 只有 partial max/sum 与线性 split-K 归约 | 不能声称“epilogue partial max/sum 就是 LSE 合并” |
| metadata 搜索 / CSR gather / scalar policy 原语 | `split_policy` 最小 chunk 二分、`kv_indices` 生成 | `TensorReduction` 固定 4-D affine；无 gather/copy 模板 | 不能声称“可用 TensorReduction 表达 <=32 序列的整数二分” |
| BF16 activation / combine epilogue | MoE front silu、shared gate、combine | `mctlassEx 0.1.1` 只有 `mul_routed_weight`/bias；SwiGLU 仅 FP8 blockwise | 不能声称“FusedMoeGEMM 自带 SwiGLU/combine” |

## MCTlassEx 0.1.1 的 MoE/GEMM 能力矩阵

`mctlassEx` 是独立于 Base 头文件的 Python 包装层。C550 审计确认它只导出有限算子：`ContinuousGroupedGEMM`、`FusedMoeGEMM`、`HcPrenormGEMM`、`MaskedGroupedGEMM`、`MaskedGroupedGEMMCombine`、`MegaMaskedGroupedGEMM`、`ScaledGEMM`、`SymmBuffer` 与日志/包装器；没有独立 `mctlass` Python 包。

| API | 支持的 dtype/布局路径 | 输出侧变换 | activation/combine | arch / 平台约束 | C550 判断 |
|---|---|---|---|---|---|
| `FusedMoeGEMM` | BF16 A/B/C（以及 W4A8/W4A16 等量化调用形状） | 仅 `mul_routed_weight`（逐 token scale）与可选 `bias` | 无 silu/combine/任意 epilogue hook；`get_kernel_m` 只查 tile/block 大小 | C550 现有 routed MoE stage1/2 有效 | 不能承担 router/top-k/align/SiluAndMul front 融合；BF16 routed GEMM 可用但无激活融合 |
| `ContinuousGroupedGEMM` | 非 blockwise：BF16/int8；blockwise：FP8 | 无默认 activation | activation 仅 `none/swiglu/gelu` 且门控在 `is_blockwise`；需 `C.dtype==float8_e4m3fn` 与 `activation_quant_scale` | C550 快照 | SwiGLU 仅在 FP8 blockwise 量化 epilogue，不是 BF16 activation |
| `MaskedGroupedGEMMCombine` | 仅 `__call__` 的 `is_blockwise` masked/combine | `topk_weights`/mask/packed recv/blockwise scales | 无 BF16 非 blockwise combine；需跨 rank 对称 IPC buffer | **arch3/C600**，非 C550 arch2/sm80 | 不能用于 C550 的 `sigmoid(gate)*shared + Σ routed` |
| `MaskedGroupedGEMM` / `MegaMaskedGroupedGEMM` / `ScaledGEMM` / `HcPrenormGEMM` | blockwise masked/scaled GEMM 或 HC prenorm | 量化/缩放/预归一化 | 无 router/top-k/align/silu/combine 表面 | C550 快照 | 不覆盖 MoE front；仅可作既有 GEMM/prenorm 组件 |
| 独立 split-K/combine 导出 | — | — | — | — | 审计确认 **未导出**独立 split-K/combine primitive |

**消费者交叉核对**：在固定快照 `vLLM-metax@2b99eff7` 中，`_python_api_ops.py` 通过 `from mctlassEx import FusedMoeGEMM` / `ScaledGEMM` 实例化，并传入 `scale_a`、`scale_b`、`bias`、`topk_weights`、`token_ids`、`expert_ids`、`num_tokens_post_padded`、`mul_routed_weight`、`filter_expert`；模块 docstring 明确 `filter_expert=True` 处理 processed blocks 中的 `-1` expert id，`False` 时要求非负 id，否则 kernel 可能崩溃。该调用形状与上表一致：BF16 fused MoE GEMM 存在，但没有任何 activation/silu/combine 参数。

```text
mctlassEx 0.1.1 能力边界（C550-PL 审计）
  router logits ──?──> top-k ids/weights ──?──> align scatter ──?──> SiluAndMul ──?──> routed combine
                         (无 API)              (无 API)          (BF16 无 API)        (无 API)
  FusedMoeGEMM:  [A, B] -> [C] * mul_routed_weight [+ bias]       (仅 GEMM + per-token scale)
  ContinuousGroupedGEMM: SwiGLU 仅 is_blockwise + FP8 C
  MaskedGroupedGEMMCombine: 仅 blockwise symmetric-buffer, arch3/C600
```

## 最小 SDK 重审与恢复条件

当新的 MACA / mctlassEx 发行版到来时，不要沿用旧卡的“无 attention”结论，也不要凭发布说明直接宣称可用。按以下固定顺序重审，并把每条证据落到头文件/导出/类型：

| 步骤 | 检查命令 / 证据 | 通过标准 | 失败处理 |
|---:|---|---|---|
| 1 | 统计 `find /opt/maca/include/mctlass -type f` 与 `mctlassEx/` 文件数；记录包版本 | 完整列出 Base/Ex 文件数并与旧快照比对 | 记录新版本头文件计数；不能只凭版本号推定能力 |
| 2 | `grep -rliE 'flash.?attention|extend_attention|flash_attn|verify_splitkv|softmax_attention|attention_forward'` | 命中真实 attention forward 头文件或权威 authoring 模板 | 为空则进入第 3 步逐原语检查 |
| 3 | 读 `predicated_tile_access_iterator.h` 及其特化 | Gather 支持 int64 与 ragged `kv_indptr`/paged 表，且无 host/device 额外转换 | 仅 int32 或无 gather/scatter 则继续记录 int64 缺口 |
| 4 | 读 7 个 softmax 头及任何新头 | 存在 per-row online max/sum 或 split-LSE epilogue/reduction，可在不物化全分数下完成 | 只有预计算 norm/sum 或 partial max/sum 则仍不可替代 attention softmax |
| 5 | 读 `gemm_splitk_parallel.h`/`reduce_split_k.h`/导出列表 | split-K 支持 per-row LSE 与动态 split 合并 | 只有线性切片则不可替代 verify stage2 |
| 6 | 检查 `mctlassEx` 导出与各 API 签名 | BF16 activation/combine 或 router/top-k/align 原语出现且 arch 含 C550 | SwiGLU 仅 FP8 blockwise、combine 仅 arch3/C600 则维持 BLOCKED |
| 7 | 形成评估记录：失败组合、证据行号、恢复条件 | 不写“需要两次 launch”“每次调用分配 N 字节”等未证结论 | 信息不足保留 blocked/not_started |

**最小证据模板（四项缺一不可）**：

1. **Header/Type**：准确包版本、头文件计数、目标头文件路径与行段、关键模板/成员类型。
2. **Composition**：是否可组合；若组合会引入分数/中间张量物化、额外 kernel、host sync 或热路径分配，逐项写出字节/同步代价来源，而不是猜测 launch 上限。
3. **Arch/Dtype gate**：明确 `arch2/sm80`（C550-PL）与 `arch3/C600`、BF16/FP8、blockwise/非 blockwise 的区别。
4. **Resume condition**：写成可验证的“若新 SDK 提供 X（类型/签名/dtype/arch），则重开评估”；不要写成“后续版本支持”这类无判据表述。

**恢复判定的布尔条件**（任一不满足则保持现有 mcTriton/mcoplib 路线）：

- `has_attention_forward_op`：存在正式 attention/extend forward operator 或官方 authoring 模板，能接受目标 GQA/BF16/D=256/causal+paged 契约；
- `has_int64_or_paged_gather`：若仍走组合路线，Gather 迭代器或新 operand 必须直接接受 int64/ragged `kv_indptr`/页表，且热路径不产生新的显式拷贝或分配；
- `has_online_softmax_or_lse_merge`：在线 softmax 或 split-LSE 合并原语能在不物化 `R × total_prefix` 分数的前提下承载任意 active split 数；
- `has_bf16_activation_or_combine`：MoE/GEMM 侧若被要求融合 front，必须有 BF16 activation/combine epilogue 或显式路由/对齐原语；
- `arch_includes_c550`：能力表的架构门控覆盖 C550-PL（arch2/sm80），而不是仅 C600。

## 反例、Trick/Pitfall 五问表

| 触发信号 | 可能误判 | 应做决策 | 最小验证 | 停止条件 |
|---|---|---|---|---|
| `--route mctlass --strict` 返回 `No contract match.` | 以为“加个 route 标志就能匹配”或“SDK 一定能组合” | 把查询结果当作负面线索，再按头文件逐项确认 | 重跑 strict query + header grep + 关键头行号 | 无 attention 头/无 int64 gather 时停止推导，记录 BLOCKED + resume |
| 只 grep attention 名称并看到 0 命中 | 漏掉 `Gather`/softmax/split-K 组合可行性，被审查驳回 | 必须追加 iterator、epilogue、split-K、reduction 四类类型检查 | 读 `indices_` 类型、`ptr_Max_/ptr_Sum_`、`splitk_slice_stride`、`Coord<4>` | 任一原语不能表达目标语义时停止“组合可用”推断 |
| 看到 `EpilogueVisitorSoftmax` / `MmaSoftmaxMainloopFusion` | 误以为已有 fused attention softmax | 明确区分“GEMM epilogue partial 统计”“预计算 norm/sum 变换” | 检查 `ptr_norm/ptr_sum` 输入与输出是否含 PV 收缩 | 若仍需物化分数或第二个 GEMM，停止把它写成 attention primitive |
| 看到 `FusedMoeGEMM` 接受 BF16 | 误以为自带 SwiGLU/combine | 核对 `__call__` 签名与 `ContinuousGroupedGEMM` activation 门控 | 检查 `mul_routed_weight`、`is_blockwise`、`C.dtype == float8_e4m3fn` | BF16 无 activation/combine 时停止把 MoE front 挂到该 API |
| 写评估文档时想补“最多 N 次 launch / 每次分配 M 字节” | 形成无来源数字，后续被审查当作伪造证据 | 只写可从头文件/类型证明的缺口；未测项标未测 | 每项结论能回指具体文件行段或明确标“未测” | 无法给出行号/类型证据时删除该数字，保留停止条件 |

## 源码与实践证据

| 来源 key | 文件 / 行段 | 核对结论 |
|---|---|---|
| `mt-gather-iter` / `mt-gather-get` / `mt-gather-no-support` | `mcTlass/include/mctlass/transform/threadblock/predicated_tile_access_iterator.h:410-425,550-570,745-760` | `Gather` 索引固定 `int const *indices_`；`get()` 用 32 位下标乘 stride；其他特化注释无 gather/scatter |
| `mt-softmax-epi-doc` / `mt-softmax-epi-write` | `mcTlass/include/mctlass/epilogue/threadblock/epilogue_visitor_with_softmax.h:30-70,380-396` | epilogue 只求 partial max/sum，写入预分配 `ptr_Max_`/`ptr_Sum_`，供后续 full reduction |
| `mt-softmax-mainloop` / `mt-softmax-transform` / `mt-softmax-grouped` / `mt-softmax-final` | `mma_softmax_mainloop_fusion_multistage.h:225-260`; `softmax_scale_bias_transform.h:75-110`; `gemm_grouped_softmax_mainloop_fusion.h:412-426`; `reduce_softmax_final.h:50-95` | mainloop 依赖 `IteratorNormSum`；变换是 `h2exp(act-norm)*sum`；grouped kernel 读 `ptr_norm/ptr_sum`；final reduction 仅归约 partial |
| `mt-splitk-params` / `mt-splitk-offset` | `mcTlass/include/mctlass/gemm/kernel/gemm_splitk_parallel.h:55-82,228-238` | `splitk_slice_stride` 线性切片；无 LSE/online-softmax 合并 |
| `mt-reduction-rank4` | `mcTlass/include/mctlass/reduction/device/tensor_reduce.h:65-140` | 固定 `<4,3>` affine reduction、`Coord<4>`、`reduction_index` 0..3 |
| `vllm-mctlass-import` / `vllm-mctlass-bf16-moe` | `vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:14-35,261-305` | 消费者只调用 `FusedMoeGEMM`/`ScaledGEMM`；BF16 MoE 参数含 `mul_routed_weight`/`filter_expert`，无 activation/combine |
| `exp-splitkv-weka` / `exp-weka-long` / `exp-extend-prefix` / `exp-moe-mega` / `exp-decode-meta` | 内部 C550 经验档案 06/07/05/08/09 的 SDK 审计与能力缺口段落 | 记录 653+1=654 头、0 attention、7 softmax 头、`mctlassEx 0.1.1` 导出限制与 `--strict` 查询结果 |

## 未决问题与验证边界

- **证据来源边界**：本卡引用的 `c550-operator-experience-20261224` 数字、包版本、头文件计数与 `mctlassEx 0.1.1` Python 导出结论来自**内部 C550 算子调优经验档案（2026-12-24）**，本仓未在物理 C550 硬件上重新安装该版本 SDK、重新 grep 654 个头文件或运行 `mctlassEx` 探针；这些条目统一以 `local_only: true`、`status: draft`、`verify.unverified` 提供。
- **公开源码可核部分**：`mcTlass@3d125cdd` 的 Gather、7 个 softmax 头、GemmSplitKParallel、TensorReduction 行号已在公开快照中核对；但公开树只有 396 个头文件，且不含 `mctlassEx` Python 包与容器私有 `frontend_op/`，因此不能把公开树当作完整 SDK 副本。
- **未测/不推断项**：未验证不同 `mctlassEx` 版本（>0.1.1）或更高 MACA 版本是否新增 attention/gather/LSE epilogue；未测组合路线在放开“允许物化分数/额外拷贝”后的可行性与性能；未测显卡 arch2 以外平台的运行时行为；不从“缺失原语”推断任何具体 launch 次数超限或每次调用分配字节数。
- **落地前检查**：把 MCTlass 方案写进任务/PR 前，按 [最小 SDK 重审与恢复条件](#最小-sdk-重审与恢复条件) 7 步重跑并保留头文件路径/行号/版本；新外部来源须固定完整修订并记录许可/访问状态。
