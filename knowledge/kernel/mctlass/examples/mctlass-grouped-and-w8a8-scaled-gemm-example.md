---
type: Example
title: mcTlass Grouped/Masked Grouped GEMM 与 W8A8/FP8 缩放 GEMM 实例：元数据缓冲、scale epilogue 与平台门卫
description: 固定快照中的可核对实例：mcoplib/SGLang 的 MaskedGroupedGEMM 与 ContinuousGroupedGEMM int8 路径、vLLM-metax W8A8 scaled_mm/azp 的 shape/stride/alignment 检查、FP8 block-scale 的 group_size 与 layout kwargs、scale epilogue 枚举，以及 C500/C550/C600-U 设备名与 capability 门卫。
tags:
- task.implementation
- task.lookup
- topic.operators
- topic.quantization
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
sources:
- key: src-grouped-config
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/include/gemm_tn_configure.h#L26-L95
  locator: op/sglang/include/gemm_tn_configure.h
  role: implementation
- key: src-grouped-int8
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu#L16-L79
  locator: op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu
  role: implementation
- key: src-scaledmm-c2x
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cu#L14-L324
  locator: csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cu
  role: implementation
- key: src-scaledmm-cuh
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cuh#L6-L13
  locator: csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cuh
  role: header
- key: src-scaledmm-entry
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_entry.cu#L28-L175
  locator: csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_entry.cu
  role: implementation
- key: src-cutlass-ops
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/quantization/_cutlass_ops.py#L8-L86
  locator: vllm_metax/model_executor/layers/quantization/_cutlass_ops.py
  role: example
- key: src-python-api-ops
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/quantization/_python_api_ops.py#L341-L445
  locator: vllm_metax/model_executor/layers/quantization/_python_api_ops.py
  role: example
- key: src-sglang-cutlass-mm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/aot/python/sgl_kernel/cutlass_mm.py#L8-L95
  locator: python/sglang/kernels/aot/python/sgl_kernel/cutlass_mm.py
  role: example
- key: src-sglang-test-int8
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/aot/tests/test_int8_gemm.py#L50-L72
  locator: python/sglang/kernels/aot/tests/test_int8_gemm.py
  role: evidence
- key: src-sglang-ep-moe
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L31-L36
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py
  role: example
- key: src-sglang-fused-moe
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L57-L63
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: example
- key: src-sglang-humming
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/quantization/humming/maca.py#L158-L183
  locator: python/sglang/srt/layers/quantization/humming/maca.py
  role: constraint
- key: src-vllm-platform
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L598-L610
  locator: vllm_metax/platform.py
  role: constraint
- key: src-mcoplib-arch-gate
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quantize_k_cache.py#L52-L62
  locator: mcoplib/triton_quantize_k_cache.py
  role: constraint
- key: src-mcflashinfer-group
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/gemm/group_gemm.cuh#L39-L110
  locator: include/flashinfer/gemm/group_gemm.cuh
  role: example
- key: src-mctlass-base-grouped
  snapshot: maca-deepdive-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/device/base_grouped.h#L145-L435
  locator: include/mctlass/gemm/device/base_grouped.h
  role: implementation
aliases:
- masked grouped gemm w8a8 example
- mctlassEx w8a8 scaled mm azp example
- mctlass int8 grouped gemm example
- fp8 block scale gemm example
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: grouped-config-and-adapter
  kind: code
  section: Grouped/Masked Grouped GEMM 配置与 kwargs
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-grouped-config
  - src-mctlass-base-grouped
  locator: mcoplib/op/sglang/include/gemm_tn_configure.h:26-95
  note: gemm_tn_configure.h 以 int8 A RowMajor、int8 B ColumnMajor、maca_bfloat16 C、int32 accumulator、float compute、OpClassTensorOp、Sm80 实例化 MacaDefaultMaskedGroupedGemm；形状为 Threadblock 128x128x256、Warp 64x64x256、Instruction 16x16x16；epilogue 为 MacaLinearCombinationScale<ElementAccumulator,4,ElementCompute,ElementOutput,ScaleAvBv>；swizzle 为 GemmBatchedIdentityThreadblockSwizzle，4 stages；设备适配器为 MacaMaskedGroupedGemmAdapter。
- id: contiguous-int8-grouped
  kind: code
  section: 连续分组 int8 与 SGLang MoE 调用
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-grouped-int8
  - src-sglang-ep-moe
  - src-sglang-fused-moe
  locator: mcoplib/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:16-79
  note: grouped_gemm_mctlass_int8_cuda.cu 用 mctlassContiguousGroupedGemm<int8 RowMajor, int8 ColumnMajor, maca_bfloat16 RowMajor, float, Sm80, ScaleAvBv> 与 GemmUniversalMode::kGroupedContiguous；Arguments 携带 seg_indptr/weight_indices/m_num_tiles_indptr 三个元数据缓冲与 lda=ldb=k/ldc=n；SGLang ep_moe_kernels.py 用 ContinuousGroupedGEMM，先 get_blocksize_m 再 compute_m_num_tiles_indptr 后调用；fused_moe_triton_kernels.py 用 FusedMoeGEMM 且对输出格式设 mctlass_output_supported 门禁。
- id: w8a8-scaled-mm-entry
  kind: code
  section: W8A8 scaled_mm 与 azp 变体
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-scaledmm-c2x
  - src-scaledmm-cuh
  - src-scaledmm-entry
  - src-cutlass-ops
  - src-python-api-ops
  - src-sglang-cutlass-mm
  locator: vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_entry.cu:28-175
  note: scaled_mm_c2x 用 int8 A/B、int32 accumulator、float compute、Sm80、ScaleAvBv 或 ScaleAvBvBias；entry 检查 a/b/c 形状、scale numel、Row/Column major stride、c.stride(0)%16 与 b.stride(1)%16 的 16B 对齐以及 azp/azp_adj/bias 的 1D 与 int/输出同 dtype；Python 侧 cutlass_ops 在 b 不满足 16 倍数时回退 triton_scaled_mm，否则调 torch.ops._C.cutlass_scaled_mm；SGLang cutlass_mm 要求 MACA 输出只能是 BF16，2D 走 mctlassExHandleWrapper().mctlass_w8a8_scaled_mm_azp，3D 逐组调用 ScaledGEMM。
- id: fp8-block-scale-contract
  kind: code
  section: FP8 block-scale 与 scale epilogue 参数
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-python-api-ops
  - src-sglang-fused-moe
  - src-grouped-config
  locator: vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:404-445
  note: mctlass_fp8_block_scaled_mm 仅接受 group_size in (32,128)；group_size=32 要求 As/Bs 为 float32、K%32==0、As=[M,K/32]、Bs=[ceil(N/32),K/32]；随后把 As/Bs 转置为连续布局并传 is_blockwise=True、use_fp8=True、is_scale_a_1d=True、is_scale_b_1d=False、scale_a_layout=m-major、scale_b_layout=n-major；fused_moe_triton_kernels 的 fp8_w8a8 block_shape 分支执行相同转置并传同样 kwargs；gemm_tn_configure.h 列出 ScaleAvBv/ScaleAvBvBias 及 AzpPerToken 等 scale epilogue 枚举选项。
- id: platform-dispatch-guards
  kind: config
  section: C500/C550 与 C600-U 分派门卫
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - src-sglang-humming
  - src-vllm-platform
  - src-mcoplib-arch-gate
  - src-mcflashinfer-group
  - src-sglang-test-int8
  locator: sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-183
  note: humming MACA 移植以设备名 MetaX C600-U/C600-UL 门卫 FP8 验证并仅支持 W4A8/FP8，要求 num_threads%64==0、cp_async stages==2、禁用 Stream-K/TMA/mbarrier/warp_spec；vLLM-metax platform.supports_fp8 以 capability>=8.9 判定；mcoplib 以设备名区分 C500（单 warp 覆盖 128 值）与 C600-U；McFlashInfer grouped 以 smem_limit_per_sm>=147968 切换 4/2 stages；SGLang int8 测试在 metax 上跳过 FP16 输出。
- id: boundaries
  kind: declaration
  section: 边界与未决条件
  scope:
    platforms:
    - any
  evidence:
  - src-grouped-config
  - src-scaledmm-c2x
  locator: mcoplib/op/sglang/include/gemm_tn_configure.h:68-95
  note: 固定 mcTlass 快照不包含 MacaDefaultMaskedGroupedGemm、MacaMaskedGroupedGemmAdapter、MacaLinearCombinationScale 与 mctlass_ex.h 定义；这些符号只在消费方头文件与 PyTorch 扩展包装中被引用，内部模板默认值不可核验。
gaps:
- 固定 mcTlass 快照不含 mctlass_ex.h 及 Maca* grouped/scale 封装头，MacaDefaultMaskedGroupedGemm 与 MacaLinearCombinationScale 的具体实现无法核对。
- SGLang 与 vLLM-metax 的 mctlassEx 扩展属于预编译产物；本卡未验证任何实际数值误差、吞吐或 C600-U 上 FP8 路径是否通过设备端运行。
- C600-U 报告 CUDA compatibility 8.7（见 humming 注释），而 vLLM-metax platform.supports_fp8 要求 8.9；两者是否在同一部署路径冲突未证实。
---

## Grouped/Masked Grouped GEMM 配置与 kwargs

本卡整理固定快照中与 **Grouped/Masked Grouped GEMM** 和 **W8A8/FP8 scaled GEMM** 直接相关的设备实例化、元数据缓冲与 scale 参数。它接续稠密 GEMM 卡 `mctlass-dense-and-splitk-gemm-example.md`，侧重分组、量化 scale 与平台门卫；未上机验证。

`mcoplib/op/sglang/include/gemm_tn_configure.h` 给出一套完整的 masked grouped int8 配置（`mcoplib/op/sglang/include/gemm_tn_configure.h:26-95`）：

| 项 | 取值 | 依据 |
| --- | --- | --- |
| ElementA / LayoutA | `int8_t` / RowMajor | `mcoplib/op/sglang/include/gemm_tn_configure.h:29-30` |
| ElementB / LayoutB | `int8_t` / ColumnMajor | `mcoplib/op/sglang/include/gemm_tn_configure.h:29-30` |
| ElementC / ElementOutput | `maca_bfloat16` / `maca_bfloat16` | `mcoplib/op/sglang/include/gemm_tn_configure.h:31-34` |
| ElementAccumulator / Compute | `int32_t` / `float` | `mcoplib/op/sglang/include/gemm_tn_configure.h:32-33` |
| OperatorClass / ArchTag | `OpClassTensorOp` / `Sm80` | `mcoplib/op/sglang/include/gemm_tn_configure.h:37-40` |
| Threadblock / Warp / Instruction | 128x128x256 / 64x64x256 / 16x16x16 | `mcoplib/op/sglang/include/gemm_tn_configure.h:42-47` |
| ScaleType | `ScaleAvBv`（注释列出 `ScaleAvBvBias`、`ScaleAvBvBiasAzp*` 等） | `mcoplib/op/sglang/include/gemm_tn_configure.h:49-66` |
| Kernel | `MacaDefaultMaskedGroupedGemm<...>` + `MacaLinearCombinationScale<int32,4,float,bf16,scaleType>` | `mcoplib/op/sglang/include/gemm_tn_configure.h:68-93` |
| Swizzle / Stages | `GemmBatchedIdentityThreadblockSwizzle` / 4 | `mcoplib/op/sglang/include/gemm_tn_configure.h:91-92` |
| 设备适配器 | `MacaMaskedGroupedGemmAdapter<GemmKernel>`，别名 `mctlassGemm` | `mcoplib/op/sglang/include/gemm_tn_configure.h:95-96` |

注意 `ScaleType` 一节保留了大量注释备选（`ScaleAvBvBias`、`ScaleAsBv`、`ScaleAsBs`、`ScaleAvBs`、`ScaleBiasKind::NoScaleAsBs` 以及多种 `*Azp*` / `*AzpPerTorken` 组合），说明 scale epilogue 是编译期枚举而非运行时开关；注释中的 `// pass` 只是原作者标注，不能当作跨平台回归结论（`mcoplib/op/sglang/include/gemm_tn_configure.h:49-66`）。mcTlass 侧 `BaseGrouped` 提供 grouped 通用接口：`can_implement`、workspace/grid 计算、`maximum_active_blocks`（64KiB 阈值）、`sort_problems`、`sufficient` 与 `initialize/run`（`mcTlass/include/mctlass/gemm/device/base_grouped.h:145-435`）。

## 连续分组 int8 与 SGLang MoE 调用

`mcoplib/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu` 是连续分组 int8 的直接实例（`mcoplib/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:16-79`）：

- 类型与架构：`int8_t` A（RowMajor）、`int8_t` B（ColumnMajor）、`maca_bfloat16` C（RowMajor）、`ElementCompute=float`、`ArchTag=Sm80`、`ScaleType::ScaleAvBv`（`mcoplib/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:16-28`）。
- 模板：`mctlassContiguousGroupedGemm<ElementA, LayoutA, ElementB, LayoutB, ElementC, LayoutC, ElementCompute, ArchTag, scale_type>`（`mcoplib/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:33-43`）。
- 元数据：`get_block_size_m(batch_size, m, n, k)` 调 `get_blocksize_m`（`mcoplib/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:45-50`）；kernel 参数含 `seg_indptr`、`weight_indices`、`m_num_tiles_indptr`、`scale_a`、`scale_b`（`mcoplib/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:52-65`）。
- 调用：`Arguments` 模式为 `GemmUniversalMode::kGroupedContiguous`，附带 `{scale_a_ptr, scale_b_ptr}` 与 `{a, b, c, c, seg_indptr, weight_indices, m_num_tiles_indptr, batch_size, m, n, k, lda, ldb, ldc, ldc}`，其中 `lda = k`、`ldb = k`、`ldc = n`；最后 `mctlass_op(arguments, NULL, stream)`（`mcoplib/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:67-79`）。

SGLang 侧有两条分组 int8 入口：

1. **`ep_moe_kernels.py`** 从 `mctlassEx` 导入 `MaskedGroupedGEMM` 与 `ContinuousGroupedGEMM`，开关 `ENABLE_MACA_SGLANG_GROUPED_GEMM_MCTLASS_INT8` 默认 `"1"`（`sglang/python/sglang/kernels/ops/moe/ep_moe_kernels.py:31-36`）。w4a8 分支里 `b` 以 `view(torch.quint4x2)` 表示 int4，`scale_b` 为 `(batch_size, N, 1)` float32、输出 bf16（`sglang/python/sglang/kernels/ops/moe/ep_moe_kernels.py:3042-3074`）。int8 分支先准备 `a_quant_val/a_quant_scale`，当 scale 缺失时补 `ones`，把 `seg_indptr/weight_indices/m_num_tiles_indptr` 转为 int32，再执行 `get_blocksize_m → compute_m_num_tiles_indptr → gemm([M,N,K], ...)`（`sglang/python/sglang/kernels/ops/moe/ep_moe_kernels.py:3075-3098`）；关闭开关时回退到 Triton `grouped_gemm_triton_kernel_int8`（`sglang/python/sglang/kernels/ops/moe/ep_moe_kernels.py:3099-3105`）。
2. **`fused_moe_triton_kernels.py`** 在 `_is_maca` 且 `ENABLE_MCTLASS_FUSED_MOE_PYTHON_API`（默认 `"1"`）时导入 `FusedMoeGEMM` 并构造全局 `gemm`（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:57-63`）。`mctlass_output_supported` 要求 `bias is None`、`C` 连续、`C.dtype == bfloat16`，且未启用 `c_sorted`、`fuse_add_to_output`、`mask_output`、`lora_preserve_base`、`fuse_sum_all_reduce`、`fuse_swiglu`（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:856-868`）。int8 路径按 `gemm(A.shape[0], B.shape[1], A.shape[1], B.shape[0], sorted_token_ids.shape[0], top_k, A, B, C1, A_scale, B_scale, None, topk_weights, sorted_token_ids, expert_ids, num_tokens_post_padded, mul_routed_weight, filter_expert=...)` 调用（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:979-983`）；fp8 路径在 `block_shape` 非空时把 `A_scale` 转置连续、`B_scale` transpose(1,2) 连续，并追加 `is_blockwise=True, group_size, is_scale_a_1d=True, is_scale_b_1d=False, scale_a_layout="m-major", scale_b_layout="n-major"`（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:984-1020`）。

## W8A8 scaled_mm 与 azp 变体

### C++ 侧 mctlassGemmScale

`scaled_mm_c2x.cu` 包含 `mctlass/mctlass_ex.h`（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cuh:6-13`），主路径用 int8 A/B、输出 `half_t` 或 `maca_bfloat16`、`ElementAccumulator=int32`、`ElementCompute=float`、`ArchTag=Sm80`，epilogue 为 `ScaleAvBv` 或 `ScaleAvBvBias`（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cu:14-57`）。`Arguments` 组装 A/B/C/D 指针、M/N/K、ld、scales 与可选 bias/azp（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cu:58-74`），设备端调用 `mctlass_op(arguments, nullptr, stream)`（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cu:75`）；azp 变体在 `vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_c2x.cu:162-324`。

### Entry 层契约

`scaled_mm_entry.cu` 的声明式门卫：

- `cutlass_scaled_mm_supports_fp8(capability)` 仅在 `ENABLE_SCALED_MM_C2X` 且 `75 <= capability < 90` 时为真；`cutlass_scaled_mm_supports_block_fp8` 与 `cutlass_group_gemm_supported` 恒返回 `false`（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_entry.cu:28-38`）。
- `cutlass_scaled_mm_azp` 检查：`a/b/c` 均为 2D，`c.size(0)==a.size(0)`、`a.size(1)==b.size(0)`、`b.size(1)==c.size(1)`；`a_scales.numel()` 为 1 或 `a.size(0)`，`b_scales.numel()` 为 1 或 `b.size(1)`（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_entry.cu:119-125`）。
- 布局与对齐：`a.stride(1)==1 && c.stride(1)==1`（RowMajor），`b.stride(0)==1`（ColumnMajor），`c.stride(0)%16==0 && b.stride(1)%16==0`（16B 对齐），两 scales 必须连续（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_entry.cu:127-132`）。
- 1D 参数：`bias` 与 `azp_adj` 长度为 N，`azp` 长度为 M；`azp_adj` 与 `azp` 必须是 Int 标量类型，`bias`  dtype 必须等于输出 dtype；未传 bias 时构造 `{batchsize, n}` 的零 bias（`vLLM-metax/csrc/libtorch_stable/quantization/w8a8/cutlass/scaled_mm_entry.cu:134-168`）。

### Python 包装与回退

`_cutlass_ops.py` 文档说明扩展的 scale 广播规则：`scale_a.shape * [1,128] == a.shape`、`scale_b.shape * [128,128] == b.shape`（`vLLM-metax/vllm_metax/model_executor/layers/quantization/_cutlass_ops.py:23-38`）。`cutlass_scaled_mm` 要求 `out_dtype` 为 bf16/fp16、bias 长度等于 N 且 dtype 等于输出；当 `b` 不满足 `b.shape[0]%16==0 and b.shape[1]%16==0` 时回退到 `triton_scaled_mm`，否则分配输出并调用 `torch.ops._C.cutlass_scaled_mm`（`vLLM-metax/vllm_metax/model_executor/layers/quantization/_cutlass_ops.py:39-57`）。`cutlass_scaled_mm_azp` 断言 `b` 两维均为 16 倍数、`azp` 为 None 或 `numel()==a.shape[0]`，调用 `torch.ops._C.cutlass_scaled_mm_azp`（`vLLM-metax/vllm_metax/model_executor/layers/quantization/_cutlass_ops.py:60-86`）。

`_python_api_ops.py` 的 `mctlassEx_w8a8_scaled_mm_azp` 处理 1D bias/scale：bias 为 1D 时 `unsqueeze(0)`，`scale_a`/`scale_b` 为 1D 时 `unsqueeze(1)`；调用 `mctlass_scaled_gemm([M,N,K], a, b.T.contiguous().T, out, scale_a, scale_b.T, bias, azp_adj=..., azp=...)`（`vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:341-374`），并注册为 `mctlassEx_w8a8_scaled_mm_azp` custom op（`vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:390-400`）。

SGLang 的 `cutlass_mm.py` 在 MACA 上强制 BF16 输出，FP16 直接抛 `NotImplementedError`（`sglang/python/sglang/kernels/aot/python/sgl_kernel/cutlass_mm.py:8-13`）；把 scales 扩展为连续形状 `(*a.shape[:-1], 1)` 与 `(*b.shape[:-2], 1, b.shape[-1])`（`sglang/python/sglang/kernels/aot/python/sgl_kernel/cutlass_mm.py:22-33`）；2D 输入调用 `mctlassExHandleWrapper().mctlass_w8a8_scaled_mm_azp(...)`（`sglang/python/sglang/kernels/aot/python/sgl_kernel/cutlass_mm.py:39-53`），3D 输入因 mctlassEx 批 GEMM 当前跨组共享 bias 而逐组调用 `ScaledGEMM`（`sglang/python/sglang/kernels/aot/python/sgl_kernel/cutlass_mm.py:55-65`）。测试明确在 metax 上跳过 FP16（`sglang/python/sglang/kernels/aot/tests/test_int8_gemm.py:50-72`）。

## FP8 block-scale 与 scale epilogue 参数

`mctlass_fp8_block_scaled_mm` 的约束（`vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:404-445`）：

- `group_size` 只允许 `32` 或 `128`，否则 `ValueError`（`vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:416-417`）。
- `group_size == 32`：`As`/`Bs` 必须为 `torch.float32`，`K % 32 == 0`，`As.shape == (M, K//32)`，`Bs.shape == (ceil(N/32), K//32)`（`vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:418-424`）。
- 传给 `mctlass_scaled_gemm` 前 `scale_a_trans = As.T.contiguous()`、`scale_b_trans = Bs.T.contiguous()`，kwargs 为 `is_blockwise=True, use_fp8=True, is_scale_a_1d=True, is_scale_b_1d=False, scale_a_layout="m-major", scale_b_layout="n-major", group_size=group_size`（`vLLM-metax/vllm_metax/model_executor/layers/quantization/_python_api_ops.py:426-444`）。

同一套 layout/blockwise kwargs 在 SGLang `FusedMoeGEMM` 的 fp8 路径中被镜像使用（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:984-1020`）。epilogue 枚举的完整清单可在 `mcoplib/op/sglang/include/gemm_tn_configure.h:49-66` 核对：`ScaleAvBv`、`ScaleAsBv`、`ScaleAsBs`、`ScaleAvBs`、`ScaleAvBvBias`、`ScaleAsBvBias`、`ScaleAsBsBias`、`ScaleAvBsBias`、`NoScaleAsBs` 以及对应的 `*Azp`、`*AzpPerTorken` 变体。

## C500/C550 与 C600-U 分派门卫

固定快照里与 GEMM/量化相关、按平台或共享内存区分的门卫如下：

| 门卫 | 判定 | 行为 | 依据 |
| --- | --- | --- | --- |
| C600-U FP8 验证 | 设备名必须精确为 `MetaX C600-U` 或 `MetaX C600-UL` | 仅支持 `float8e4m3` A、`float4e2m1` B、bf16 C，禁 `use_f16_accum`，要求 `use_fused_e8m0_scale` | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:158-169` |
| C600-U 配置 | `num_threads % 64 == 0`；`use_cp_async` 时 `num_stages == 2`；`not use_stream_k` | 不满足直接 assert 失败；同时禁 `use_tma/use_mbarrier/use_warp_spec`，multicast 必须为 1 | `sglang/python/sglang/srt/layers/quantization/humming/maca.py:173-182` |
| vLLM FP8 capability | `has_device_capability(89)` | `fp8`/`deepseek_v4_fp8` 在不满足时抛 `ValueError("... requires device capability >= 8.9")` | `vLLM-metax/vllm_metax/platform.py:598-610` |
| C500 vs 其他设备 Triton warp 数 | 设备名以 `METAX C500` 开头 → 1 warp；否则 4 | 单个 128 值 reduction 在 C500 的 64-lane warp 内一次覆盖，避免跨 warp | `mcoplib/mcoplib/triton_quantize_k_cache.py:52-62` |
| Grouped stages | `smem_limit_per_sm >= 147968` → 4 stages，否则 2 | 以硬件查询而非硬编码平台名适配 64KiB/128KiB 档共享内存 | `McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-46` |
| SGLang int8 输出类型 | `metax` 版本字符串 + `out_dtype == float16` | 测试跳过 FP16，仅验证 BF16 | `sglang/python/sglang/kernels/aot/tests/test_int8_gemm.py:50-72` |

注意 humming 注释明确写道：C600-U 报告 CUDA compatibility 8.7 但实现了 FP8，该门卫启用的是编译器验证而非“已证明 kernel 支持”的声明（`sglang/python/sglang/srt/layers/quantization/humming/maca.py:161-164`）。这与 vLLM-metax `supports_fp8` 要求 capability>=8.9 的判断形成显式口径差异；在使用 vLLM FP8 量化配置前应先确认具体设备上报值（`vLLM-metax/vllm_metax/platform.py:598-610`）。

## 边界与未决条件

- 固定 `mcTlass` 快照不包含 `mctlass_ex.h`、`MacaDefaultMaskedGroupedGemm`、`MacaMaskedGroupedGemmAdapter`、`MacaLinearCombinationScale` 等定义；它们在 `mcoplib` 与 `vLLM-metax` 消费方头文件中被引用，但 `mcoplib` 的 include 路径（`mcoplib/op/sglang/include/gemm_tn_configure.h:68-95`）指向额外扩展头，内部默认模板与 `ScaleType` 行为无法核验。
- `mctlass_scaled_gemm`、`ScaledGEMM`、`mctlass_w8a8_scaled_mm_azp` 由预编译的 `mctlassEx` 提供；本卡只记录调用契约与参数校验，不验证其数值误差、是否使用特定 split-K 或是否在 C550/C600-U 上可用。
- 未验证任何实测吞吐、指令数或硬件行为；`platforms` 仅表示源码声明覆盖这些设备档位。
- 关联阅读：`mctlass-dense-and-splitk-gemm-example.md`、`../../shared/operators/grouped-gemm.md`、`../../shared/operators/quantization.md`。
