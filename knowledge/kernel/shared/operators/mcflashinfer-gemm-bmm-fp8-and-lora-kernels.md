---
type: Operator
title: 'McFlashInfer GEMM 门控：bmm_fp8、SegmentGEMM 与 LoRA/BGMV 空壳'
description: 'McFlashInfer@4d23f89f 固定源码深挖：bmm_fp8 是 cuBLASLt 包装而非 MACA kernel（compute 32F/scale 32F/TRANSA=T/TRANSB=N/FAST_ACCUM=1，拒绝 e5m2×e5m2，32 MiB 缓存 workspace，Python 导出被注释、AOT 不编 gemm 模块、JIT 缺 FLASHINFER_ENABLE_FP8_E4M3/E5M2）；SegmentGEMMWrapper 的 auto 后端只按 major==9 选 sm90 否则 sm80，C500 走 Python torch.mm 循环而非 mctlass cutlass_segment_gemm；mctlass CutlassSegmentGEMMRun 的 DefaultGemmGrouped 128×128×32/warp 64×64×32/instr 16×8×16、threadblock_count=4 硬编码、smem>=147968 才 4-stage（C500 64 KiB 与 C600-U 128 KB 都落 2-stage）；group_gemm_sm90 的 cc>=9 门禁与 cutlass:: 命名空间在 vendored mctlass 中不存在（473 文件仅 namespace mctlass，0 个 namespace cutlass），sm90a_nvcc_flags 与 MACA --offload-arch 并列；group_gemm_lora.cuh 与 group_gemv.cuh 只有 TODO，无 SGMV/BGMV 实现；status draft，无上机实测。'
tags:
- task.integration
- task.validation
- task.optimization
- topic.operators
- topic.quantization
- topic.performance
- topic.runtime
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: fi-bmm-fp8
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/gemm/bmm_fp8.cuh#L125-L198
  locator: include/flashinfer/gemm/bmm_fp8.cuh
  role: implementation
- key: fi-bmm-fp8-cu
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/bmm_fp8.cu#L23-L62
  locator: csrc/bmm_fp8.cu
  role: implementation
- key: fi-group-gemm
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/gemm/group_gemm.cuh#L30-L111
  locator: include/flashinfer/gemm/group_gemm.cuh
  role: implementation
- key: fi-lora
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/gemm/group_gemm_lora.cuh#L19-L29
  locator: include/flashinfer/gemm/group_gemm_lora.cuh
  role: implementation
- key: fi-gemv
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/gemm/group_gemv.cuh#L19-L29
  locator: include/flashinfer/gemm/group_gemv.cuh
  role: implementation
- key: fi-sm90
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/gemm/group_gemm_sm90.cuh#L51-L155
  locator: include/flashinfer/gemm/group_gemm_sm90.cuh
  role: implementation
- key: fi-gemm-ops
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/flashinfer_gemm_ops.cu#L18-L30
  locator: csrc/flashinfer_gemm_ops.cu
  role: implementation
- key: fi-sm90-ops
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/flashinfer_gemm_sm90_ops.cu#L18-L27
  locator: csrc/flashinfer_gemm_sm90_ops.cu
  role: implementation
- key: fi-group-gemm-cu
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/group_gemm.cu#L23-L39
  locator: csrc/group_gemm.cu
  role: implementation
- key: fi-group-gemm-sm90-cu
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/group_gemm_sm90.cu#L40-L75
  locator: csrc/group_gemm_sm90.cu
  role: implementation
- key: fi-gemm-py
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/gemm.py#L42-L145
  locator: flashinfer/gemm.py
  role: implementation
- key: fi-gemm-py-run
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/gemm.py#L407-L595
  locator: flashinfer/gemm.py
  role: implementation
- key: fi-gemm-py-bmm
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/gemm.py#L597-L665
  locator: flashinfer/gemm.py
  role: implementation
- key: fi-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/utils.py#L190-L266
  locator: flashinfer/utils.py
  role: reference
- key: fi-triton-gemm
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/triton/gemm.py#L22-L103
  locator: flashinfer/triton/gemm.py
  role: implementation
- key: fi-jit-core
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/jit/core.py#L58-L181
  locator: flashinfer/jit/core.py
  role: implementation
- key: fi-jit-cpp
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/jit/cpp_ext.py#L48-L118
  locator: flashinfer/jit/cpp_ext.py
  role: constraint
- key: fi-jit-env
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/jit/env.py#L47-L50
  locator: flashinfer/jit/env.py
  role: constraint
- key: fi-aot
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/aot.py#L310-L325
  locator: flashinfer/aot.py
  role: implementation
- key: fi-init
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/__init__.py#L53-L54
  locator: flashinfer/__init__.py
  role: reference
- key: fi-custom-backend
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/custom_backend.py#L25-L42
  locator: custom_backend.py
  role: constraint
- key: fi-cutlass-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/cutlass_utils.cuh#L21-L88
  locator: include/flashinfer/cutlass_utils.cuh
  role: header
- key: fi-pytorch-ext
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/csrc/pytorch_extension_utils.h#L25-L145
  locator: csrc/pytorch_extension_utils.h
  role: header
- key: fi-vendored-base-grouped
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/mctlass/gemm/device/base_grouped.h#L206-L445
  locator: 3rdparty/mcTlass/include/mctlass/gemm/device/base_grouped.h
  role: header
aliases:
- McFlashInfer bmm_fp8 cuBLASLt
- SegmentGEMMWrapper torch.mm 回退
- CutlassSegmentGEMM threadblock_count 4
- DISPATCH_SMEM_CONFIG 147968
- McFlashInfer LoRA SGMV 空壳
- group_gemm_sm90 cutlass 命名空间
- FLASHINFER_ENABLE_FP8_E4M3 未定义
- bmm_fp8 FAST_ACCUM
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: bmm-fp8-tensor-scaled
  operator: bmm_fp8
  match:
    batch: strided-3d
    layout_a: row-major
    layout_b: column-major
    dtype_a: fp8_e4m3|fp8_e5m2
    dtype_b: fp8_e4m3|fp8_e5m2
    dtype_out: fp16|bf16
  pending:
  - per-tensor-scale-pointer-numel
  - cublaslt-availability-under-maca
  - workspace-size-sufficiency
  - fp8-enable-macros
  boundary: bmm_fp8 是 cuBLASLt 包装（include/flashinfer/gemm/bmm_fp8.cuh），不是 MACA kernel；Python 顶层导出被注释且 AOT 不编 gemm 模块，默认 JIT 编译 flag 也不含 FLASHINFER_ENABLE_FP8_E4M3/E5M2，因此不能把它当作开箱即用的 MACA FP8 BMM。
  semantics: D = (A * A_scale) @ (B * B_scale)，A [B,M,K] row-major、B [B,K,N] 以 cuBLASLt 列主序视角调用；内部以 TRANSA=T、TRANSB=N 计算 A^T*B，D 为 [B,M,N] fp16/bf16，alpha=1、beta=0。
  fields:
    A: '[B, M, K] fp8_e4m3 或 fp8_e5m2（row-major，contiguous 由调用方保证）'
    B: '[B, K, N] fp8_e4m3 或 fp8_e5m2（列主序语义；两者同为 e5m2 被拒绝）'
    D: '[B, M, N] fp16/bf16（CUBLAS_COMPUTE_32F 累加）'
    scales: 'A_scale/B_scale 为 float* 设备指针，经 CUBLASLT_MATMUL_DESC_A/B_SCALE_POINTER 传入；包装层不校验 numel'
  variants:
  - fi-bmm-fp8-cublaslt
  evidence:
  - fi-bmm-fp8
  - fi-bmm-fp8-cu
  - fi-gemm-py-bmm
- id: segment-gemm-grouped
  operator: segment_gemm
  match:
    grouping: seg-indptr
    layout_x: row-major
    layout_w: column-major-or-row-major
    dtype: fp16|bf16
    weight_indices: optional
  pending:
  - backend-selection-by-major
  - mctlass-4-cta-utilization
  - fp8-dtype-support
  - workspace-buffer-usage
  boundary: SegmentGEMMWrapper.run 的 auto 后端在 major!=9 时走 Python torch.mm 循环，不调用 csrc 的 cutlass_segment_gemm；只有 C++ 直调或显式 mctlass 路径才进入真实 grouped 模板，且 csrc/group_gemm.cu 只分派 fp16/bf16（cutlass_dtype 对 fp8 特化被注释、DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP16 不接受 fp8）。
  semantics: out[seg_indptr[i]:seg_indptr[i+1], :] = x[seg_indptr[i]:seg_indptr[i+1], :] @ W_eff_i，其中 weight_indices[i] 可选选择权重；weight_column_major=true 时 W_i 形状 [N,K] 且按 W_i^T 右乘，否则 W_i 形状 [K,N] 直接右乘。
  fields:
    x: 'packed rows [ΣM_i, K]'
    w: 'per-group 权重；col-major 视角下 layout::ColumnMajor，row-major 视角下 layout::RowMajor'
    y: 'packed rows [ΣM_i, N]；csrc 路径为 C=RowMajor、ElementC=ElementD=DType、float 累加'
    seg_indptr/weight_indices: '由 triton compute_sm80_group_gemm_args / compute_sm90_group_gemm_args 写入 all_problems [batch,3]={m,n,k} 与每段指针/stride'
  variants:
  - fi-group-gemm-mctlass
  - fi-group-gemm-sm90
  evidence:
  - fi-group-gemm
  - fi-group-gemm-cu
  - fi-gemm-py-run
- id: lora-sgmv-bgmv
  operator: lora_group_gemm
  match:
    grouping: seg-indptr-or-request-index
    kernel_family: sgmv|bgmv
    dtype: any
  pending:
  - kernel-implementation
  - adapter-layout
  - zero-length-segment-policy
  boundary: group_gemm_lora.cuh 与 group_gemv.cuh 只有 include guard 和 TODO(Zihao) 注释，没有任何 kernel、host launcher 或 torch op 注册；McFlashInfer 当前不提供 LoRA SGMV/BGMV 计算能力，调用方必须用其它路径（逐段 GEMM、SegmentGEMMWrapper 或框架自带补丁）。
  semantics: 无实现；文件仅占位，不能按名称推断 LoRA 收缩/扩张的数学或索引语义。
  fields:
    sgmv: '未实现（group_gemm_lora.cuh:23 仅 TODO 注释）'
    bgmv: '未实现（group_gemv.cuh:23 仅 TODO 注释）'
  variants: []
  evidence:
  - fi-lora
  - fi-gemv
variants:
- id: fi-bmm-fp8-cublaslt
  contract: bmm-fp8-tensor-scaled
  repository: McFlashInfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: include/flashinfer/gemm/bmm_fp8.cuh
  backend: cublaslt
  language: cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - fp8_e4m3
    - fp8_e5m2
    - fp16
    - bf16
    shape_constraints:
    - 'A [B,M,K] row-major fp8; B [B,K,N] fp8; D [B,M,N] fp16/bf16'
    - 'batch>1 时按 A m*k、B k*n、D m*n 设置 strided batch offset'
    - 'A 与 B 同为 e5m2 时返回 FLASHINFER_ERROR'
  selection:
    default: '仅在显式调用 flashinfer.gemm.bmm_fp8（顶层导出被注释）且 JIT 编译成功时可用'
    caveats: '依赖 cublasLt API 与 -lcublas/-lcublasLt；get_gemm_module 不在 AOT 列表，JIT 缺 FP8 启用宏'
  evidence:
  - fi-bmm-fp8
  - fi-bmm-fp8-cu
- id: fi-group-gemm-mctlass
  contract: segment-gemm-grouped
  repository: McFlashInfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: include/flashinfer/gemm/group_gemm.cuh
  backend: mctlass
  language: cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - 'DefaultGemmGrouped<..., Sm80, GemmShape<128,128,32>, GemmShape<64,64,32>, GemmShape<16,8,16>, LinearCombination<DType,8,float,float>, GemmBatchedIdentityThreadblockSwizzle, NUM_STAGES>'
    - 'threadblock_count 硬编码 4，grid=dim3(4,1,1)'
    - 'NUM_STAGES=4 仅当 smem_limit_per_sm>=147968，否则 2'
  selection:
    default: '只有 C++ CutlassSegmentGEMM 直调才会用此模板；Python SegmentGEMMWrapper 的 sm80 分支走 torch.mm 循环'
    caveats: 'workspace_buffer 参数被接收但未传给 GemmGrouped::initialize（传 nullptr）'
  evidence:
  - fi-group-gemm
  - fi-group-gemm-cu
- id: fi-group-gemm-sm90
  contract: segment-gemm-grouped
  repository: McFlashInfer
  source_commit: 4d23f89fab846c48f40dc096a90fcb2b3ea3e006
  code_path: include/flashinfer/gemm/group_gemm_sm90.cuh
  backend: cutlass-sm90
  language: cpp
  applicability:
    chips:
    - c500
    - c550
    - c600u
    dtypes:
    - fp16
    - bf16
    shape_constraints:
    - 'GetCudaComputeCapability().first >= 9 才继续，否则返回 cudaErrorNotSupported'
    - 'fp8: TileShape 256x128x128 / Cluster 2x2x1 / KernelPtrArrayTmaWarpSpecializedCooperativeFP8FastAccum；非 fp8: 128x128x128 / 2x1x1 / Cooperative'
    - 'row-major 权重 + sizeof(DTypeIn)==1 被 FLASHINFER_ERROR 拒绝'
  selection:
    default: '仅当 determine_gemm_backend 返回 sm90（major==9）且 JIT 能编译通过；MACA 上需验证 major 报告值与 cu-bridge 是否提供 cutlass::'
    caveats: '头文件使用 cutlass:: 命名空间，vendored 3rdparty/mcTlass 只定义 namespace mctlass；sm90a_nvcc_flags 是 NVIDIA 的 -gencode=arch=compute_90a,code=sm_90a'
  evidence:
  - fi-sm90
  - fi-group-gemm-sm90-cu
  - fi-sm90-ops
claims:
- id: bmm-fp8-cublaslt-contract
  kind: code
  section: bmm_fp8：cuBLASLt 包装与导出门控
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-bmm-fp8
  - fi-bmm-fp8-cu
  - fi-gemm-py
  - fi-gemm-py-bmm
  - fi-jit-core
  - fi-init
- id: segment-gemm-backends
  kind: code
  section: SegmentGEMM：auto 后端判定与 Python torch.mm 回退
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-gemm-py-run
  - fi-utils
  - fi-triton-gemm
  - fi-group-gemm-sm90-cu
  - fi-gemm-py
- id: mctlass-grouped-kernel
  kind: code
  section: mctlass Grouped GEMM：4 CTA、2/4 stage 与 smem 阈值
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-group-gemm
  - fi-group-gemm-cu
  - fi-vendored-base-grouped
  - fi-cutlass-utils
  - fi-jit-core
  - fi-jit-cpp
  - fi-jit-env
  - fi-custom-backend
- id: sm90-and-fp8-gates
  kind: code
  section: SM90 路径与命名空间/编译门禁
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-sm90
  - fi-group-gemm-sm90-cu
  - fi-sm90-ops
  - fi-pytorch-ext
  - fi-jit-core
  - fi-jit-cpp
- id: lora-stubs-and-boundary
  kind: code
  section: LoRA SGMV/BGMV 空壳与适配边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fi-lora
  - fi-gemv
  - fi-gemm-ops
  - fi-aot
  - fi-init
  - fi-gemm-py
---

## 核心结论

1. **McFlashInfer@4d23f89f 没有自研的 GEMM/BMM 计算 kernel 来替代框架库**：`bmm_fp8` 是 `cuBLASLt` 包装（`cublasLtMatmulDescCreate` + `cublasLtMatmulAlgoGetHeuristic` + `cublasLtMatmul`）；`CutlassSegmentGEMMRun` 是 `mctlass::gemm::device::GemmGrouped` 模板的宿主包装；SM90 版本是 `cutlass::` 命名空间的 Hopper TMA warp-specialized 模板（`McFlashInfer/include/flashinfer/gemm/bmm_fp8.cuh:125-198`、`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:48-111`、`McFlashInfer/include/flashinfer/gemm/group_gemm_sm90.cuh:51-155`）。
2. **LoRA 的 SGMV/BGMV 在源码里完全是空壳**：`group_gemm_lora.cuh` 只有 `// TODO(Zihao): port punica's sgmv kernel`，`group_gemv.cuh` 只有 `// TODO(Zihao): port punica's bgmv kernel`，两者没有 kernel、没有 host 函数、没有 `TORCH_LIBRARY_FRAGMENT` 注册；McFlashInfer 不提供 LoRA 分组 GEMV/GEMM 算子（`McFlashInfer/include/flashinfer/gemm/group_gemm_lora.cuh:19-29`、`McFlashInfer/include/flashinfer/gemm/group_gemv.cuh:19-29`、`McFlashInfer/csrc/flashinfer_gemm_ops.cu:18-30`）。
3. **`SegmentGEMMWrapper.run` 在 C500 上不会调用 mctlass grouped kernel**：`determine_gemm_backend` 只看 `torch.cuda.get_device_capability().major == 9`——是则 `"sm90"`，否则一律 `"sm80"`；`"sm80"` 分支是 `for i in range(batch_size): torch.mm(...)` 的 Python 循环（`McFlashInfer/flashinfer/utils.py:190-194`、`:261-266`、`McFlashInfer/flashinfer/gemm.py:537-592`）。`launch_compute_sm80_group_gemm_args` 虽然存在并调用 Triton `compute_sm80_group_gemm_args` 填 `all_problems/指针/stride`，但在 `run` 中未被使用（`McFlashInfer/flashinfer/gemm.py:232-283`、`:537-592`）。
4. **mctlass grouped 路径的关键硬编码**：`DefaultGemmGrouped` 用 `DType` A/B/C/D、`RowMajor` A/C、`float` 累加、`OpClassTensorOp`/`arch::Sm80`、Threadblock `128×128×32`、Warp `64×64×32`、Instruction `16×8×16`、`LinearCombination<DType,8,float,float>`、`GemmBatchedIdentityThreadblockSwizzle`；`NUM_STAGES` 由 `smem_limit_per_sm >= 147968 ? 4 : 2` 决定；`Arguments` 的 `threadblock_count` 硬编码为 **4**（`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-46`、`:60-110`），而 vendored `BaseGrouped::get_grid_shape` 与 `run` 都把 grid 设为 `dim3(args.threadblock_count, 1, 1)`，即总共只发 4 个 CTA（`McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/device/base_grouped.h:206-209`、`:426-440`）。
5. **SM90 路径在 vendored 源码上不可编译/不可用**：`CutlassSegmentGEMMSM90Run` 先检查 `GetCudaComputeCapability().first < 9` 返回 `cudaErrorNotSupported`，随后全部使用 `cutlass::` 命名空间类型（`cutlass::gemm::GroupProblemShape`、`cutlass::arch::Sm90`、`cutlass::epilogue::collective::CollectiveBuilder`、`cutlass::gemm::device::GemmUniversalAdapter`），但 `custom_backend.py` 把 `3rdparty/mcTlass` 链到 `cutlass` 目录后，该树只有 `namespace mctlass`（473 个文件含 `namespace mctlass`，0 个含 `namespace cutlass`）；`gen_gemm_sm90_module` 还使用 NVIDIA 专用 `sm90a_nvcc_flags=["-gencode=arch=compute_90a,code=sm_90a"]`（`McFlashInfer/include/flashinfer/gemm/group_gemm_sm90.cuh:57-62`、`:64-115`、`McFlashInfer/custom_backend.py:25-38`、`McFlashInfer/flashinfer/jit/core.py:72`、`McFlashInfer/flashinfer/gemm.py:148-162`）。
6. **FP8 门控与默认导出都关着**：`get_gemm_module` 级 JIT 的 `cuda_cflags` 只给 `-DFLASHINFER_ENABLE_F16/-DFLASHINFER_ENABLE_BF16/-D__FAST_HALF_CVT__`，没有 `FLASHINFER_ENABLE_FP8_E4M3/E5M2`；而 `DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP8` 的 E4M3/E5M2 case 只有在这些宏定义时才展开（否则 switch 只有 default → `TORCH_CHECK(false)`）。同时 `flashinfer/__init__.py` 把 `bmm_fp8` 顶层导出注释掉，`flashinfer/aot.py` 把 `gen_gemm_module()` 注释掉（`McFlashInfer/flashinfer/jit/core.py:126-155`、`McFlashInfer/csrc/pytorch_extension_utils.h:85-145`、`McFlashInfer/flashinfer/__init__.py:53-54`、`McFlashInfer/flashinfer/aot.py:317-319`）。

## bmm_fp8：cuBLASLt 包装与导出门控

### API 与调用链

`flashinfer.gemm.bmm_fp8(A, B, A_scale, B_scale, dtype, out=None)`（`McFlashInfer/flashinfer/gemm.py:597-665`）：

```
out = empty([B, M, N], dtype=dtype)（若 out=None）
workspace = _get_cache_buf("bmm_fp8_workspace", 32 MiB, A.device)
get_gemm_module().bmm_fp8(workspace, A, B, out, A_scale, B_scale)
  └─ torch custom op "flashinfer::bmm_fp8"（get_gemm_module 注入）
       cublas_handle = torch.cuda.current_blas_handle()
       module.bmm_fp8.default(A, B, out, A_scale, B_scale, workspace, cublas_handle)
         └─ csrc/bmm_fp8.cu:
             校验 3D、batch、A.size(2)==B.size(1)、A.size(1)==D.size(1)、B.size(2)==D.size(2)
             DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP8(B) -> (A) -> FP16(D)
             bmm_fp8_internal_cublaslt(workspace, size, B, A, D, batch, n, m, k, B_scale, A_scale, handle, stream)
```

（`McFlashInfer/flashinfer/gemm.py:54-80`、`McFlashInfer/csrc/bmm_fp8.cu:23-62`、`McFlashInfer/flashinfer/gemm.py:662-663`。）

### cuBLASLt 内部语义

`bmm_fp8_internal_cublaslt` 的固定属性（`McFlashInfer/include/flashinfer/gemm/bmm_fp8.cuh:140-198`）：

- `CuBlasLtMatmulDescriptor(CUBLAS_COMPUTE_32F, CUDA_R_32F)`：compute type 32F、scale type 32F；
- `CUBLASLT_MATMUL_DESC_TRANSA = CUBLAS_OP_T`、`TRANSB = CUBLAS_OP_N`、`FAST_ACCUM = 1`；
- `A_SCALE_POINTER = A_scale`、`B_SCALE_POINTER = B_scale`（`float*`）；
- `get_cuda_data_type<T>` 支持 `__nv_fp8_e4m3→CUDA_R_8F_E4M3`、`__nv_fp8_e5m2→CUDA_R_8F_E5M2`、`__nv_bfloat16→CUDA_R_16BF`、`half→CUDA_R_16F`，其他类型 `FLASHINFER_ERROR("Unsupported type")`；
- 拒绝 `AT=e5m2 && BT=e5m2` 的组合（保留 e4m3×e5m2、e5m2×e4m3 与 e4m3×e4m3）；
- 布局：`CuBlasLtMatrixLayout(a_type, m, k, k, true)`（A 转置，列主序视角）、`(b_type, k, n, k)`、`(d_type, m, n, m)`；batch>1 时 `a/b/d` 的 `BATCH_COUNT=batch_size`、`STRIDED_BATCH_OFFSET` 分别是 `m*k`、`k*n`、`m*n`；
- `preference.setAttribute(MAX_WORKSPACE_BYTES, workspace_size_in_bytes)`；`cublasLtMatmulAlgoGetHeuristic(..., 1, &heuristic_result, &returned_result)`，若 `returned_result==0` 返回 `CUBLAS_STATUS_NOT_SUPPORTED`；
- 最终 `cublasLtMatmul(..., &alpha=1.0f, A, a_desp, B, b_desp, &beta=0.0f, nullptr, d_desp, D, d_desp, &heuristic_result.algo, workspace, workspace_size, stream)`。

`csrc/bmm_fp8.cu` 的换序：注释写 `A ^ T * B = D, so D ^ T = B ^ T * A`，所以传给 internal 的参数顺序是 `B, A` 且维度换为 `(batch, n, m, k)`、scale 顺序换为 `(B_scale, A_scale)`（`McFlashInfer/csrc/bmm_fp8.cu:36-56`）。因此 Python 文档说 B “should be column major” 是指 torch 视角的 B 通常由 `weight.transpose(-2,-1)` 得到（`McFlashInfer/flashinfer/gemm.py:620-655`）；包装层本身不做 stride/contiguity 检查，只检查维度和 batch。

### 导出门控

- 顶层 `flashinfer/__init__.py`：`from .gemm import SegmentGEMMWrapper as SegmentGEMMWrapper` 保留，`# from .gemm import bmm_fp8 as bmm_fp8` 被注释（`McFlashInfer/flashinfer/__init__.py:53-54`）。
- `gen_gemm_module` 把 `csrc/bmm_fp8.cu` 和 `csrc/group_gemm.cu` 编入，并设 `extra_ldflags=["-lcublas", "-lcublasLt"]`；`get_gemm_module` 懒加载，首次调用时 JIT 编译并注册 `flashinfer::bmm_fp8` 与 `flashinfer::cutlass_segment_gemm`（`McFlashInfer/flashinfer/gemm.py:42-145`）。
- AOT 中 `# jit_specs.append(gen_gemm_module())` 被注释；只有 `if has_sm90: jit_specs.append(gen_gemm_sm90_module())`（`McFlashInfer/flashinfer/aot.py:317-319`）。
- JIT flags：`gen_jit_spec` 的 `cuda_cflags` 含 `-DUSE_MACA -DFLASHINFER_ENABLE_F16 -DFLASHINFER_ENABLE_BF16 -D__FAST_HALF_CVT__ -Xclang -menable-no-nans -mllvm -metaxgpu-disable-bsm-offset=0` 与 `--offload-arch=xcore1000 --offload-arch=xcore1500`，没有 `FLASHINFER_ENABLE_FP8_E4M3/E5M2`（`McFlashInfer/flashinfer/jit/core.py:58-65`、`:126-155`）。
- `DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP8` 的两个 FP8 case 都由 `#ifdef FLASHINFER_ENABLE_FP8_E4M3/E5M2` 包住；未定义时 case 展开为空，只有 default 的 `TORCH_CHECK(false, "...failed to dispatch fp8 data type...")`，因此即便 JIT 编过，bmm_fp8 在运行期也会对 fp8 tensor 抛错（`McFlashInfer/csrc/pytorch_extension_utils.h:92-142`）。这还没考虑 `bmm_fp8.cuh` 无条件 `#include <cuda_fp8.h>` 与 `<cublasLt.h>` 在 MACA cu-bridge 头文件环境中是否存在（未验证）。

## SegmentGEMM：auto 后端判定与 Python torch.mm 回退

### 后端判定

`determine_gemm_backend(device)`：

```
major, _ = torch.cuda.get_device_capability(device)   # get_compute_capability 封装
if major == 9: return "sm90"
else: return "sm80"
```

（`McFlashInfer/flashinfer/utils.py:190-194`、`:261-266`）。C500 的兼容计算能力为 8.0（见 [c500.md](../../../metax/hardware/guides/c500.md) 与 [cross-chip-arch-constraints-and-macro-dispatch.md](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)），因此 `major==8 → "sm80"`。C600-U 的 `torch.cuda.get_device_capability` 返回值未在源码中固定，需实测；若返回 8 或 10 则 `"sm80"`，若返回 9 则进入 sm90 路径（编译层见下节）。

### `SegmentGEMMWrapper.run` 的真实分支

`SegmentGEMMWrapper` 维护 `_float_workspace_buffer`（构造时传入）与 `_int_workspace_buffer`（构造时 `torch.empty(1024*1024, dtype=int8)`）；`run(...)` 处理 `x`、`weights`、`seg_indptr`、`weight_indices`、`weight_column_major` 和可选 `out`，在 `out is None` 时根据 `is_float8(x)` 决定 `out_dtype=bf16` 或 `x.dtype`，并 `torch.zeros((cumulative_batch_size, d_out))`（`McFlashInfer/flashinfer/gemm.py:356-530`）。随后：

- `backend == "auto"` → `determine_gemm_backend(x.device)`；显式 `self.backend` 只能是 `"sm90"`/`"sm80"`/`"auto"`（`McFlashInfer/flashinfer/gemm.py:537-541`）。
- **`backend == "sm90"`**：调 `launch_compute_sm90_group_gemm_args`（Triton kernel `compute_sm90_group_gemm_args[(batch_size,)]` 填 `all_problems`、每段 `x/w/y` 指针与 `x_stride/w_stride/y_stride`），再 `get_gemm_sm90_module().cutlass_segment_gemm_sm90(...)`（`McFlashInfer/flashinfer/gemm.py:542-572`、`McFlashInfer/flashinfer/gemm.py:294-350`、`McFlashInfer/flashinfer/triton/gemm.py:65-103`）。
- **`backend == "sm80"`**：`for i in range(batch_size):` 取 `x[seg_indptr[i]:seg_indptr[i+1]]`，若 `weight_indices.numel()==0` 则 `torch.mm(x_data, weights[i].T if weight_column_major else weights[i])`，否则用 `weights[weight_indices[i]]`；写回 `out[seg_indptr[i]:seg_indptr[i+1]]`（`McFlashInfer/flashinfer/gemm.py:573-591`）。这里的 `torch.mm` 是 PyTorch 算子，**不是** McFlashInfer 的 kernel，也不是 mctlass `cutlass_segment_gemm`。
- `launch_compute_sm80_group_gemm_args` + Triton `compute_sm80_group_gemm_args` 在文件中定义，但字符串检索显示 `run` 中没有调用它们（`McFlashInfer/flashinfer/gemm.py:232-283`、`:520-595`、`McFlashInfer/flashinfer/triton/gemm.py:22-60`）。Triton `compute_sm80_group_gemm_args` 与 `compute_sm90_group_gemm_args` 的唯一实质差别是后者写 `x_stride/w_stride/y_stride`，前者写 `x_ld/w_ld/y_ld`；两者都把 `w` 指针设为 `w + w_i * k * n`，`x` 指针设为 `x + indptr * k`，`y` 指针设为 `y + indptr * n`，并在 `w_column_major` 时 `w_ld=k`、否则 `w_ld=n`（`McFlashInfer/flashinfer/triton/gemm.py:22-103`）。

### csrc `cutlass_segment_gemm` 的真实行为

`csrc/group_gemm.cu:23-39` 的 `CutlassSegmentGEMM`：

- `batch_size = x_ptr.size(0)`（`x_ptr` 是每段指针数组，长度=batch）；
- `DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP16(empty_x_data.scalar_type(), c_type, ...)` → `cutlass_dtype_t<c_type>` → `CutlassSegmentGEMMRun<cutlass_t>(workspace, all_problems, batch_size, x, w, y, x_ld, w_ld, y_ld, weight_column_major, stream)`；
- `DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP16` 只接受 Half/BFloat16，fp8 会落到 default `TORCH_CHECK`；`cutlass_dtype` 也只有 `half→mctlass::half_t`、`maca_bfloat16→mctlass::bfloat16_t` 两个特化，`__nv_fp8_e4m3/e5m2` 特化被注释（`McFlashInfer/csrc/group_gemm.cu:30-38`、`McFlashInfer/include/flashinfer/cutlass_utils.cuh:47-73`）。所以即使调用 C++ op，当前也只支持 fp16/bf16 输入。

## mctlass Grouped GEMM：4 CTA、2/4 stage 与 smem 阈值

### 模板实例化

`CutlassSegmentGEMMRun<DType>`（`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:48-111`）在 `DISPATCH_WEIGHT_LAYOUT(weight_column_major)` 与 `DISPATCH_SMEM_CONFIG(smem_limit_per_sm)` 两层宏内实例化：

```
DefaultGemmGrouped<
  DType,        RowMajor,  kNone, align=8,        # ElementA, LayoutA, transform, granularity
  DType,        WEIGHT_LAYOUT, kNone, align=8,    # ElementB, LayoutB, transform, granularity
  DType,        RowMajor,                          # ElementC/D, LayoutC/D
  float,                                           # ElementAccumulator
  OpClassTensorOp, arch::Sm80,
  GemmShape<128,128,32>,                           # ThreadblockShape
  GemmShape<64,64,32>,                             # WarpShape
  GemmShape<16,8,16>,                              # InstructionShape
  LinearCombination<DType,8,float,float>,          # EpilogueOutputOp
  GemmBatchedIdentityThreadblockSwizzle,           # ThreadblockSwizzle
  NUM_STAGES                                       # 2 or 4
>::GemmKernel
```

`weight_column_major=true` → `WEIGHT_LAYOUT=mctlass::layout::ColumnMajor`，false → `RowMajor`（`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:30-37`）。`DISPATCH_SMEM_CONFIG` 阈值来自设备属性 `cudaDevAttrMaxSharedMemoryPerMultiprocessor`：

```
smem_limit_per_sm >= 147968  -> NUM_STAGES = 4
else                         -> NUM_STAGES = 2
```

（`:39-46`、`:55-61`）。**硬件代入**：C500 每 SM/AP 共享内存 64 KiB = 65536 < 147968 → 2-stage；C600-U 源码报告 128 KB = 131072 < 147968 → 仍 2-stage（见 [c500.md](../../../metax/hardware/guides/c500.md)、[c600u-software-evidence.md](../../../metax/hardware/guides/c600u-software-evidence.md)）。因此 4-stage 分支在当前 MACA 两个已知 SKU 上都不可达（它面向 per-SM 共享内存 ≥144.5 KiB 的目标，例如 228 KiB 级 SM）。注意这里读的是 `cudaDevAttrMaxSharedMemoryPerMultiprocessor`，不是动态 shared memory 上限。

### 参数与网格

`Arguments`（`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:84-95`）：

- `all_problems` 强制转成 `mctlass::gemm::GemmCoord*`（每个 problem 3 个 int: m,n,k）；
- `problem_count=(int)batch_size`；
- `threadblock_count=4`（硬编码，注释即 `/*threadblock_count=*/4`）；
- `epilogue_op(1.0, 1.0)`；
- `A=x`、`B=w`、`C=y`、`D=y`（C 与 D 同指针，输出覆盖输入）、`lda=x_ld`、`ldb=w_ld`、`ldc=y_ld`、`ldd=y_ld`；
- 调 `gemm.initialize(args, nullptr, stream)`（workspace=nullptr），再 `gemm.run(stream)`。

**为什么 4 CTA 是总网格**：`GemmGrouped` 是 `BaseGrouped<GemmKernel_>` 的别名（`mcFlashInfer` 未直接给出定义，但 vendored `3rdparty/mcTlass/include/mctlass/gemm/device/base_grouped.h` 的 `get_grid_shape` 返回 `dim3(args.threadblock_count, 1, 1)`、`run` 也以 `dim3 grid(params_.threadblock_count, 1, 1)` 启动，`:206-209`、`:420-440`）。`threadblock_count` 不是“每个 SM 的 block 数”，而是 grid.x 的绝对值；因此 `CutlassSegmentGEMMRun` 在 104 AP 的 C500 上最多只用 4 个 CTA（若每 CTA 独占一个 AP，则 AP 利用率上界 4/104≈3.85%），且 persistent grouped kernel 的 visitor 需要靠 `gridDim.x` 步进（`problem_visitor.advance(gridDim.x)`），4 个 CTA 轮流覆盖所有 tiles——这是严重欠并行。正式应走 `BaseGrouped::sufficient()`/`maximum_active_blocks()` 计算 threadblock_count，但 `group_gemm.cuh` 没有调用（`mcTlass/include/mctlass/gemm/device/base_grouped.h:357-395` 的 `initialize` 不调用 `sufficient`；vendored 版本同样保留该结构，仅以 `:206-209`、`:426` 直接启动）。

**workspace 形同虚设**：`CutlassSegmentGEMMRun` 接收 `workspace_buffer/workspace_buffer_size_in_bytes`，但 `group_gemm.cuh` 内没有任何使用，`initialize` 传 `nullptr`；`csrc/group_gemm.cu` 只是把 buffer 指针与字节数传进来，未参与计算（`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:49-52`、`:87-101`、`McFlashInfer/csrc/group_gemm.cu:32-35`）。若未来切到需要 workspace 的 grouped 调度（`kHostPrecompute` 等），需重新接线。

### instruction shape 与 MACA atom 映射

`GemmShape<16,8,16>` 在独立 mcTlass@3d125cdd 的 `arch/mma_sm80.h` 中有 `Mma<16,8,16,half,half,float>` 与 `Mma<16,8,16,bf16,bf16,float>` 特化，分别调用 `__builtin_mxc_mma_16x16x16f16` / `__builtin_mxc_mma_16x16x16bf16`（`mcTlass/include/mctlass/arch/mma_sm80.h:397-460`、`:539-600`），并且 `Mma` 的 `#if defined(__MACA_ARCH__)` 启用 `__clang_maca_mma_functions.h` 的 builtin（`mcTlass/include/mctlass/arch/mma_sm80.h:53-59`）。这说明 `16×8×16` 逻辑 instruction shape 在 MACA 上落到 `16×16×16` 硬件 MMA atom（每 lane 4 个 half/bf16 与 4 个 float 累加，见 `mcTlass/include/mctlass/arch/mma_sm80.h:2600-2795`）；但 McFlashInfer 自带 vendored mcTlass 是否与本仓独立的 mcTlass@3d125cdd 完全一致未逐行比对，使用时应以 vendored 树实际模板为准。

### JIT 头文件路径

`gen_jit_spec` 的 include dirs 把 `jit_env.CUTLASS_INCLUDE_DIRS`（`<package>/data/cutlass/include` 与 `data/cutlass/tools/util/include`）加入 `system_includes`（`McFlashInfer/flashinfer/jit/cpp_ext.py:48-60`、`McFlashInfer/flashinfer/jit/env.py:47-50`）；`custom_backend.py` 把 `3rdparty/mcTlass` 符号链接到 `data/cutlass`（`McFlashInfer/custom_backend.py:35`）。因此 `cutlass_utils.cuh` 的 `#include "mctlass/..."` 能找到 vendored 树；但 `#include "cutlass/..."` 风格不存在（因为符号链接目录名是 `cutlass`，其下是 `include/mctlass`，所以 `cutlass/...` 也解析不到 `mctlass/...`——除非另有 include 布局；`CUTLASS_INCLUDE_DIRS` 指向 `data/cutlass/include`，其内顶层是 `mctlass/` 与 `cute/`）。`nvcc` 命令取 `PYTORCH_NVCC` 或 `$cuda_home/bin/cucc`（`McFlashInfer/flashinfer/jit/cpp_ext.py:102-103`）。

## SM90 路径与命名空间/编译门禁

### `CutlassSegmentGEMMSM90Run`

`McFlashInfer/include/flashinfer/gemm/group_gemm_sm90.cuh:51-155`：

1. `auto compute_capacity = GetCudaComputeCapability(); if (compute_capacity.first < 9) { cerr << "requires compute capability of at least 9.0"; return cudaErrorNotSupported; }`；`GetCudaComputeCapability()` 用 `cudaDeviceGetAttribute(cudaDevAttrComputeCapabilityMajor/Minor)` 读取（`McFlashInfer/include/flashinfer/utils.cuh:302-309`）。
2. 全部类型在 `cutlass::` 下：`cutlass::gemm::GroupProblemShape<Shape<int,int,int>>`、`cutlass::arch::Sm90`、`cutlass::arch::OpClassTensorOp`、`cutlass::gemm::collective::StageCountAuto`、`cutlass::gemm::KernelPtrArrayTmaWarpSpecializedCooperativeFP8FastAccum`（fp8）/`...Cooperative`（非 fp8）、`cutlass::epilogue::PtrArrayNoSmemWarpSpecialized`、`cutlass::epilogue::collective::CollectiveBuilder`、`cutlass::gemm::collective::CollectiveBuilder`、`cutlass::gemm::kernel::GemmUniversal`、`cutlass::gemm::device::GemmUniversalAdapter`、`cutlass::KernelHardwareInfo`。
3. Tile/Cluster：`is_fp8 = sizeof(DTypeIn)==1`；fp8 → `TileShape=Shape<256,128,128>`、`ClusterShape=Shape<2,2,1>`；非 fp8 → `128×128×128`、`2×1×1`。fp8 且 `weight_column_major=false`（即 `RowMajor`）被 `FLASHINFER_ERROR("Row-major layout is not supported for fp8 data type")` 拒绝（`:69-75`）。
4. 参数：`GemmUniversalMode::kGrouped`，`problem_count=batch_size`，`all_problems` 转 `ProblemShape::UnderlyingProblemShape*`；A/B/C/D 指针与 stride；`hw_info.sm_count` 由 `cutlass::KernelHardwareInfo::query_device_multiprocessor_count` 查询；`params(1.f, 0.f)`；workspace 从 `float_buffer` 以 64B 对齐分配；`can_implement`→`initialize`→`run`（`:122-150`）。
5. `csrc/group_gemm_sm90.cu` 的 dtype 分派宏 `DISPATCH_PYTORCH_INPUT_OUTPUT_DTYPE`：输入输出同 dtype → `DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP16`；不同 → 输出走 FP16，输入走 `DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP8`（`McFlashInfer/csrc/group_gemm_sm90.cu:22-35`、`:58-74`）。后者在默认 JIT flags（无 FP8 enable 宏）下只有 default `TORCH_CHECK`，所以 fp8→fp16/bf16 的分支在本构建配置下运行期报错；同 dtype fp16/bf16 分支可用（前提是前面能编译）。

### 为什么 SM90 头在 vendored 树上编译不过

- `custom_backend.py` 只链接 `3rdparty/mcTlass` 到 `data/cutlass`（`McFlashInfer/custom_backend.py:35`）；vendored 树所有头文件使用 `namespace mctlass`（473 个文件），**没有任何文件定义 `namespace cutlass`（0 个）**。`group_gemm_sm90.cuh` 却直接 `using namespace cute;` 后使用 `cutlass::layout::ColumnMajor/RowMajor`、`cutlass::Status`、`cutlass::gemm::...` 等（`McFlashInfer/include/flashinfer/gemm/group_gemm_sm90.cuh:29-49`、`:64-115`）；同样，`cutlass_utils.cuh` 的 `CUTLASS_CHECK` 也引用 `cutlass::Status` 与 `cutlassGetStatusString`（`McFlashInfer/include/flashinfer/cutlass_utils.cuh:80-88`），如果该头被单独包含也会遇到 `cutlass::Status` 未定义（除非 cu-bridge 额外提供了 NVIDIA 兼容头；本仓源码中无此证据）。
- `gen_gemm_sm90_module()` 使用 `extra_cuda_cflags=sm90a_nvcc_flags`，而 `sm90a_nvcc_flags=["-gencode=arch=compute_90a,code=sm_90a"]` 是 NVIDIA NVCC 的 arch 语法；`gen_jit_spec` 在其基础上仍追加 MACA 的 `--offload-arch=xcore1000 --offload-arch=xcore1500` 与 `-DUSE_MACA`（`McFlashInfer/flashinfer/gemm.py:148-162`、`McFlashInfer/flashinfer/jit/core.py:58-72`、`:126-155`）。在 MACA 的 `cucc` 下 `-gencode=arch=compute_90a` 是否被接受、是否与 `--offload-arch=xcore1000/xcore1500` 冲突，未验证，但源码层面两套 arch flag 已并列。
- `aot.py` 只在 `has_sm90`（`any("compute_90" in flag for flag in gencode_flags)`）时加入 `gen_gemm_sm90_module()`（`McFlashInfer/flashinfer/aot.py:317-319`、`:478`）。MACA 的 wheel/AOT 构建使用 `get_maca_arch()` 的 `--offload-arch=xcore1000/xcore1500`，不含 `compute_90`，因此 AOT 也不会把 sm90 模块编进去。

## LoRA SGMV/BGMV 空壳与适配边界

- `include/flashinfer/gemm/group_gemm_lora.cuh`（29 行）与 `group_gemv.cuh`（29 行）在 include guard 与 namespace 内都只有一行 `// TODO(Zihao): port punica's sgmv kernel` / `// TODO(Zihao): port punica's bgmv kernel`（`McFlashInfer/include/flashinfer/gemm/group_gemm_lora.cuh:19-29`、`McFlashInfer/include/flashinfer/gemm/group_gemv.cuh:19-29`）。没有任何 `__global__`、`cudaError_t` host 函数、模板函数或 torch op。
- `csrc/flashinfer_gemm_ops.cu` 只注册 `cutlass_segment_gemm` 与 `bmm_fp8` 两个 op；`csrc/flashinfer_gemm_sm90_ops.cu` 只注册 `cutlass_segment_gemm_sm90`（`McFlashInfer/csrc/flashinfer_gemm_ops.cu:25-30`、`McFlashInfer/csrc/flashinfer_gemm_sm90_ops.cu:24-27`）。没有 `sgmv`、`bgmv`、`lora` 相关 op。
- `flashinfer/gemm.py` 的 `gemm_fp8_nt_groupwise`（docstring 明确 `Currently only supported on NVIDIA Blackwell architecture`）调用 `get_gemm_sm100_module()`，不是 MACA 路径；`sm100a_nvcc_flags=["-gencode=arch=compute_100a,code=sm_100a"]`（`McFlashInfer/flashinfer/gemm.py:667-691`、`:757`、`McFlashInfer/flashinfer/jit/core.py:73`）。
- 因此，若 caller 需要 LoRA 的多适配器（SGMV/BGMV）计算，必须使用框架自带实现、逐段 `torch.mm`、或 `SegmentGEMMWrapper`（其在 C500 上就是 `torch.mm` 循环）。不要把 `group_gemm_lora.cuh` 的存在当作 McFlashInfer 支持 punica 风格 LoRA kernel 的证据。

## Shape-Regime 与硬件约束方程

| 路径/入口 | 形状与 dtype 契约 | 实际执行 | 关键约束 / 失效条件 |
|---|---|---|---|
| `bmm_fp8` (Python → csrc → cuBLASLt) | A `[B,M,K]` fp8 e4m3/e5m2；B `[B,K,N]` fp8；D `[B,M,N]` fp16/bf16；A_scale/B_scale float | `cublasLtMatmul`（compute 32F，TRANSA=T, TRANSB=N，FAST_ACCUM=1，alpha=1 beta=0） | 顶导出被注释、AOT 不编、JIT 缺 FP8 enable 宏（dispatch 运行期抛错）、依赖 `<cublasLt.h>`/`<cuda_fp8.h>` 与 `-lcublas/-lcublasLt`；A、B 同为 e5m2 被内部拒绝；heuristic 返回 0 个结果时返回 `CUBLAS_STATUS_NOT_SUPPORTED`（`McFlashInfer/include/flashinfer/gemm/bmm_fp8.cuh:140-198`、`McFlashInfer/flashinfer/gemm.py:42-50`、`:662-663`） |
| `SegmentGEMMWrapper.run` backend auto（C500） | x packed `[ΣM,K]` fp16/bf16，weights 按列/行主序，seg_indptr 长度 batch+1，weight_indices 可选 | `determine_gemm_backend` → `"sm80"` → Python `for` 循环 `torch.mm` | 每段一个 torch.mm，batch 越大 launch 数越多；无 mctlass 融合；不消费 `_float_workspace_buffer`/`_int_workspace_buffer`（`McFlashInfer/flashinfer/gemm.py:537-592`、`McFlashInfer/flashinfer/utils.py:261-266`） |
| `SegmentGEMMWrapper.run` backend `"sm90"` | DTypeIn/DTypeOut 相同（fp16/bf16）或 fp8→fp16/bf16 | `compute_sm90_group_gemm_args` Triton → `cutlass_segment_gemm_sm90` → `CutlassSegmentGEMMSM90Run` | `GetCudaComputeCapability().first<9` 返回 `cudaErrorNotSupported`；头文件 `cutlass::` 命名空间在 vendored mctlass 缺失、`sm90a_nvcc_flags` 与 MACA arch 冲突；fp8 输入需 FP8 enable 宏（默认无）且 row-major fp8 权重被拒（`McFlashInfer/include/flashinfer/gemm/group_gemm_sm90.cuh:57-75`、`McFlashInfer/csrc/group_gemm_sm90.cu:22-35`、`McFlashInfer/flashinfer/jit/core.py:72`） |
| csrc `cutlass_segment_gemm` 直调（mctlass） | fp16/bf16（`cutlass_dtype` 只对 half/bf16 特化；FP16 dispatch 宏拒绝 fp8）；weight col-major→`ColumnMajor`，row-major→`RowMajor`；A/C RowMajor；y 同时作 C/D | `DefaultGemmGrouped` 128×128×32 / warp 64×64×32 / instr 16×8×16，fp32 累加，`LinearCombination<DType,8,float,float>` | `threadblock_count=4` → 网格仅 4 个 CTA；`NUM_STAGES` 4/2 由 `smem_limit_per_sm>=147968` 决定（C500 65536、C600-U 131072 都→2）；workspace 参数未使用（`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-110`、`McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/device/base_grouped.h:206-209`） |
| LoRA SGMV/BGMV | 无实现 | 无 | 任何调用都会找不到符号/函数；头文件只有 TODO（`McFlashInfer/include/flashinfer/gemm/group_gemm_lora.cuh:23`、`McFlashInfer/include/flashinfer/gemm/group_gemv.cuh:23`） |
| `gemm_fp8_nt_groupwise` | docstring: NVIDIA Blackwell only；a row-major、b col-major、per-block scale granularity `(1,128,128)` | `get_gemm_sm100_module()` | 非 MACA 路径；sm100a_nvcc_flags 为 `compute_100a`（`McFlashInfer/flashinfer/gemm.py:667-691`、`:757`、`McFlashInfer/flashinfer/jit/core.py:73`） |

### 硬件/资源方程

```
# 1) stage 选择（mctlass grouped）
NUM_STAGES = (cudaDevAttrMaxSharedMemoryPerMultiprocessor >= 147968) ? 4 : 2
C500: 65536  -> 2
C600-U: 131072 -> 2

# 2) grouped 网格（BaseGrouped）
grid = dim3(threadblock_count, 1, 1) = (4, 1, 1)        # group_gemm.cuh 硬编码
active_AP_upper_bound = min(threadblock_count, num_AP) = 4
# 若每 CTA 独占一个 AP，C500(104 AP) 的 AP 利用上界 = 4/104 ≈ 3.85%

# 3) 单 CTA 资源（由模板推断，未实测）
CTA threads = kThreadCount = 64 * WarpCount::kCount
WarpCount = (128/64, 128/64, 32/32) = (2, 2, 1) -> 4 warps -> 256 threads = 4 waves
# shared memory: 两 stage 的 A(128x32) + B(32x128) bf16 ≈ 2 * (8 KiB + 8 KiB) = 32 KiB + epilogue
# C500 每 block 64 KiB、每 AP 2048 threads；故 occupancy 上限受 smem 与 epilogue 影响（未实测）
```

（`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-82`、`McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/device/base_grouped.h:206-209`、`:426-440`；C500 资源见 [c500.md](../../../metax/hardware/guides/c500.md)。）

### ASCII 决策流

```
SegmentGEMMWrapper.run(...)
   │
   ├─ backend == "auto" → determine_gemm_backend(x.device)
   │        major == 9 ? "sm90" : "sm80"
   │
   ├─ "sm90" → launch_compute_sm90_group_gemm_args (Triton, 1 program/segment)
   │            → cutlass_segment_gemm_sm90 → CutlassSegmentGEMMSM90Run
   │                 cc.first < 9 → cudaErrorNotSupported
   │                 else cutlass:: Sm90 TMA WS kernel  [vendored tree has no namespace cutlass]
   │
   ├─ "sm80" → for i in range(batch):
   │              out[seg_i:seg_{i+1}] = torch.mm(x_seg, W_i.T or W_i)
   │              (不调用 mctlass cutlass_segment_gemm)
   │
   └─ csrc cutlass_segment_gemm 直调:
          DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP16 (half/bf16 only)
          → CutlassSegmentGEMMRun<cutlass_dtype_t>
              dispatch weight layout (ColumnMajor/RowMajor)
              dispatch NUM_STAGES (smem_limit>=147968 ? 4 : 2)
              DefaultGemmGrouped<128x128x32, warp 64x64x32, instr 16x8x16>
              Arguments(..., threadblock_count=4, ...)
              initialize(args, nullptr) → run(stream) with grid=(4,1,1)
```

## Trick 五问表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| bmm_fp8 走 cuBLASLt（而非自研 MACA kernel） | 省自写 FP8 BMM 的模板与调优；复用库级 heuristic 与 fast-accum | 依赖 `<cublasLt.h>`/`-lcublasLt` 与 `torch.cuda.current_blas_handle()`；32 MiB 固定缓存 workspace；每次调用走一次 heuristic；仅接受 3D strided batch | compute 32F、scale 32F、`FAST_ACCUM=1`；`TRANSA=T TRANSB=N` 与 `A^T*B` 换序等价；scale 通过 descriptor 指针做 per-tensor 缩放；alpha=1 beta=0 | JIT 缺 FP8 enable 宏时 dispatch 运行期抛错；A/B 同为 e5m2 被拒；heuristic 无结果（返回 0）报 `CUBLAS_STATUS_NOT_SUPPORTED`；未校验 stride/contiguity，非连续输入可能被库按默认 ld 读错 | host/library |
| `SegmentGEMMWrapper` auto 后端按 `major==9` 二分 | 省判断：C500 上直接走 PyTorch 现成 GEMM 路径，不触发未验证的 mctlass grouped 模板 | major==9 走 sm90（vendored 树无 cutlass 命名空间）；major!=9 走 Python 逐段 `torch.mm`；`launch_compute_sm80_group_gemm_args` 定义了却未调用 | 逐段 `torch.mm` 与 grouped GEMM 数学等价；fp32 累加由 PyTorch kernel 决定；`w_column_major` 用 `.T` 切回 row-major 权重 | batch 大时 Python 循环与每次 mm 的 launch 开销线性增长；若 `weight_indices` 非空但长度不足会下标越界；major 并非 9 的 Hopper 兼容设备也不会走 sm90 | host/python |
| Triton `compute_sm80/sm90_group_gemm_args` 单 program/segment | 省 host 循环：一个 Triton kernel 填好全部 `all_problems[m,n,k]`、每段指针与 stride | 仅生成参数，不触发 C++ grouped kernel（sm80 分支未调用它）；`k,n` 假设每段同一权重矩阵内维度固定为 `d_in,d_out` | 不涉及数值；只计算数组元数据；`all_problems` 每项按 `(m,n,k)` 存 int32，`w_ptr = w + w_i*k*n` | 若各段 weight 大小不一或需要 per-group k/n，`w + w_i*k*n` 会指向错误位置；sm80 的结果表被浪费 | triton/params |
| mctlass `DefaultGemmGrouped` 128×128×32（warp 64×64×32，instr 16×8×16） | 省模板选择：固定大 tile 提高每 CTA 的 MMA 密度与数据复用 | tile 固定，无 shape-aware 选择；`threadblock_count=4` 只发 4 个 CTA；`LinearCombination<...,8,...>` 每线程 8 元素 epilogue；128×128×32 对小 segment 可能浪费 | fp32 累加，epilogue `LinearCombination<DType,8,float,float>` 默认 `(1,1)`（`epilogue_op(1.0,1.0)`）即 `D = alpha*acc + beta*C`，C=D 同址；不同 tile 尺寸会改变 MMA 归约顺序与末位 | 小 M/N 段（如 MoE 少 token、LoRA rank 小）整块 tile 空转；4 CTA 无法喂满 104 AP；`NUM_STAGES` 在 C500/C600-U 永远 2，无法用 4-stage 藏延迟 | kernel/config |
| `NUM_STAGES` 由 `smem_limit_per_sm>=147968` 选 4 | 省寄存器/SMEM：大共享内存目标（≥144.5 KiB）才开 4-stage；小目标退回 2-stage 避免 SMEM 溢出 | 阈值是硬编码的字节数，不看实际 `sizeof(SharedStorage)`；C600-U 的 128 KB 刚低于阈值 | 不改数学；stage 只改加载时序与累加前的等待 | 在 128 KiB 目标仍只能用 2-stage，无法通过该宏获得 4-stage；若硬件共享内存报告值受 carveout 影响可触发意外切换 | host/compile |
| SM90 路径用 `cutlass::` + TMA warp-specialized 模板 | 省在 Hopper 上重写 kernel；fp8 tile 256×128×128 / cluster 2×2×1 提高吞吐 | 与 vendored `mctlass` 命名空间不兼容；`sm90a_nvcc_flags` 与 MACA `--offload-arch` 并列；要求 cc>=9；fp8 row-major 权重被拒 | fp8 fast-accum 语义来自 `KernelPtrArrayTmaWarpSpecializedCooperativeFP8FastAccum`；非 fp8 用 fp32 累加；alpha=1 beta=0；具体数值行为需硬件/库验证 | MACA 上若 `GetCudaComputeCapability` 报 major<9 直接 `cudaErrorNotSupported`；报 >=9 也会因 `namespace cutlass` 缺失无法编译；AOT 不编（无 compute_90 flag） | compile/library |
| `bmm_fp8` 32 MiB 缓存 workspace（`_get_cache_buf`） | 省每次分配/释放；够 cublasLt heuristic 选择 workspace | 固定 32 MiB 常驻缓存；未校验 heuristic 实际需要的 workspace 是否超过 32 MiB，只把 32 MiB 作为 `MAX_WORKSPACE_BYTES` 上限；多设备各缓存一份 | 不改数学；若 heuristic 选择的 algo 需要更多 workspace，可能选到较慢或次优 algo（库内部决定） | 64 MiB 大 BMM 被限制在 32 MiB 可用；缓存不会被释放；workspace 与 stream 并发共享需调用方保证不重入 | host/memory |

## 纠偏与适用边界

1. **`bmm_fp8` 不是 MACA kernel**：它全部委托 `cublasLtMatmul`，没有一行 MACA MMA/异步拷贝；仓库里也没有自定义 FP8 BMM kernel。把它当作“McFlashInfer 提供的 MACA FP8 BMM”是错误归类（`McFlashInfer/include/flashinfer/gemm/bmm_fp8.cuh:140-198`）。
2. **`SegmentGEMMWrapper` 在 C500 上不调用 `cutlass_segment_gemm`**：`run` 的 `"sm80"` 分支就是逐段 `torch.mm`；`launch_compute_sm80_group_gemm_args`、`csrc/group_gemm.cu`、`mctlass` grouped 模板都不在 `auto` 路径的 C500 上被执行。做性能评估时若把 `SegmentGEMMWrapper` 当 mctlass grouped 的入口，会测到 PyTorch GEMM 的开销（`McFlashInfer/flashinfer/gemm.py:537-592`）。
3. **`threadblock_count=4` 是总 CTA 数，不是每 SM 的 CTA 数**：vendored `BaseGrouped::get_grid_shape` 直接返回 `dim3(args.threadblock_count,1,1)`、`run` 直接以该 grid 启动；`initialize` 也不把 `threadblock_count` 与 `sufficient()` 结果关联（`McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/device/base_grouped.h:206-209`、`:420-440`；独立 mcTlass 的 `initialize` 见 `mcTlass/include/mctlass/gemm/device/base_grouped.h:357-395`）。在 104 AP 的 C500 上这是确定性的欠并行来源。
4. **`smem_limit_per_sm` 阈值 147968 在 MACA 已知 SKU 上都落 2-stage**：C500 `65536`、C600-U `131072`（源码报告）都 `< 147968`；且这里读的是 `cudaDevAttrMaxSharedMemoryPerMultiprocessor`，不是 `MaxDynamicSharedMemorySize`。若设备报告值因驱动/模式变化，需要实测而非按 SKU 名称推断（`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-46`、`:55-58`）。
5. **`group_gemm_sm90.cuh` 是 NVIDIA Hopper 形状的移植残留**：`cutlass::` 命名空间在 vendored `3rdparty/mcTlass` 中不存在（473 文件 `namespace mctlass`，0 文件 `namespace cutlass`），`sm90a_nvcc_flags` 是 `-gencode=arch=compute_90a,code=sm_90a`；即便 `GetCudaComputeCapability` 在 MACA 上返回 major=9，该头也无法用 vendored mctlass 编译。它不是 MACA SM90 支持证明（`McFlashInfer/include/flashinfer/gemm/group_gemm_sm90.cuh:29-155`、`McFlashInfer/custom_backend.py:35`、`McFlashInfer/flashinfer/jit/core.py:72`）。
6. **FP8 enable 宏决定 FP8 是否为运行期可 dispatch**：`FLASHINFER_ENABLE_FP8_E4M3/E5M2` 在整仓只出现在 `pytorch_extension_utils.h` 的条件编译与测试文件里，`gen_jit_spec` 没有定义它们，也没有其它构建脚本追加（`grep` 范围内的 `flashinfer/*.py`、`csrc/*.cu/*.cuh/*.h`）。因此任何走 `DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP8` 的 C++ op（`bmm_fp8`、`cutlass_segment_gemm_sm90` 的 fp8 分支）默认都会在 fp8 dtype 上落到 default `TORCH_CHECK`（`McFlashInfer/csrc/pytorch_extension_utils.h:92-142`、`McFlashInfer/flashinfer/jit/core.py:126-155`）。
7. **`cutlass_dtype` 的 fp8 特化被注释**：`include/flashinfer/cutlass_utils.cuh:62-70` 的 `__nv_fp8_e4m3/e5m2 → mctlass::float_e4m3_t/e5m2_t` 映射是注释状态，因此即便绕过 `DISPATCH_PYTORCH_DTYPE_TO_CTYPE_FP16`，`cutlass_dtype_t<__nv_fp8_e4m3>` 也只剩主模板 `using type = T`（得到 `__nv_fp8_e4m3` 本身，而不是 mctlass 类型），不能直接喂给 mctlass grouped 模板（`McFlashInfer/include/flashinfer/cutlass_utils.cuh:47-73`）。
8. **不要用 `group_gemm_lora.cuh`/`group_gemv.cuh` 推断 LoRA 支持**：两个文件均 29 行且只有 TODO 注释；没有 kernel 注册。需要 LoRA SGMV/BGMV 时要另找实现（`McFlashInfer/include/flashinfer/gemm/group_gemm_lora.cuh:19-29`、`McFlashInfer/include/flashinfer/gemm/group_gemv.cuh:19-29`、`McFlashInfer/csrc/flashinfer_gemm_ops.cu:25-30`）。

## 源码证据（固定 HEAD）

固定 HEAD：`4d23f89fab846c48f40dc096a90fcb2b3ea3e006`（快照 `maca-deepdive-mcflashinfer-4d23f89f`）。

| 仓库 | 快照 | 40-char HEAD | 关键路径与行段 |
|---|---|---|---|
| `McFlashInfer` | `maca-deepdive-mcflashinfer-4d23f89f` | `4d23f89fab846c48f40dc096a90fcb2b3ea3e006` | `McFlashInfer/include/flashinfer/gemm/bmm_fp8.cuh:19-20,59-138,140-198`；`McFlashInfer/csrc/bmm_fp8.cu:23-62`；`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:30-111`；`McFlashInfer/include/flashinfer/gemm/group_gemm_lora.cuh:19-29`；`McFlashInfer/include/flashinfer/gemm/group_gemv.cuh:19-29`；`McFlashInfer/include/flashinfer/gemm/group_gemm_sm90.cuh:29-49,51-155`；`McFlashInfer/csrc/flashinfer_gemm_ops.cu:18-30`；`McFlashInfer/csrc/flashinfer_gemm_sm90_ops.cu:18-27`；`McFlashInfer/csrc/group_gemm.cu:23-39`；`McFlashInfer/csrc/group_gemm_sm90.cu:22-35,40-75`；`McFlashInfer/flashinfer/gemm.py:42-145,232-350,407-595,597-665,667-691,757`；`McFlashInfer/flashinfer/utils.py:190-194,261-266`；`McFlashInfer/flashinfer/triton/gemm.py:22-103`；`McFlashInfer/flashinfer/jit/core.py:58-73,126-155`；`McFlashInfer/flashinfer/jit/cpp_ext.py:48-60,102-103`；`McFlashInfer/flashinfer/jit/env.py:47-50`；`McFlashInfer/flashinfer/aot.py:317-319,478`；`McFlashInfer/flashinfer/__init__.py:53-54`；`McFlashInfer/custom_backend.py:25-38`；`McFlashInfer/include/flashinfer/cutlass_utils.cuh:21-88`；`McFlashInfer/csrc/pytorch_extension_utils.h:25-145`；`McFlashInfer/3rdparty/mcTlass/include/mctlass/gemm/device/base_grouped.h:206-209,420-440` |
| `mcTlass` | `maca-deepdive-mctlass-3d125cdd` | `3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d` | `mcTlass/include/mctlass/arch/mma_sm80.h:53-59,397-460,539-600,2600-2795`；`mcTlass/include/mctlass/gemm/device/base_grouped.h:357-395` |

## 未决问题与验证边界

- **未上机验证**：以上全部来自 `4d23f89f` 固定源码；`bmm_fp8` 与 `cutlass_segment_gemm`/`group_gemm_sm90` 在 C500/C550/C600-U 上的编译（cucc 是否接受 `-gencode=arch=compute_90a`、是否有 `<cublasLt.h>`/`<cuda_fp8.h>`、vendored mctlass 与独立 `mcTlass@3d125cdd` 的模板差异）与运行均未实测。`bmm_fp8` 的 `A_scale/B_scale` 是否要求 1 元素 tensor、32 MiB workspace 是否够 heuristic 选择的 algo，未验证（`McFlashInfer/include/flashinfer/gemm/bmm_fp8.cuh:145-196`、`McFlashInfer/flashinfer/gemm.py:662`）。
- **C600-U 的 `torch.cuda.get_device_capability()` 与 `cudaDevAttrMaxSharedMemoryPerMultiprocessor` 实际返回值**：前者决定 `determine_gemm_backend` 走 `"sm90"` 还是 `"sm80"`，后者决定 `DISPATCH_SMEM_CONFIG` 是否可能进入 4-stage（阈值 147968）。C600-U 的 AP/SMEM 报告在源码层面存在 128 KB（131072）记录，但设备属性未实测；若运行时报告值不同，2/4-stage 与 sm90 分支均可能翻转（`McFlashInfer/flashinfer/utils.py:190-194`、`McFlashInfer/include/flashinfer/gemm/group_gemm.cuh:39-46`、[c600u-software-evidence.md](../../../metax/hardware/guides/c600u-software-evidence.md)）。
- **`SegmentGEMMWrapper` 的 fp8 `empty_x_data` 与 `x.dtype`**：`out_dtype` 在 `is_float8(x)` 时设为 bf16，但 `x` 本身是 fp8 时 `launch_compute_sm90_group_gemm_args` 的 Triton kernel 仍以 `x` 的 dtype 计算指针（`triton/gemm.py:22-103` 只做地址算术），随后 csrc 的 `DISPATCH_PYTORCH_INPUT_OUTPUT_DTYPE` 进入 fp8 分支并因缺 FP8 enable 宏报错；这条 fp8 路径在 MACA 上是否设计可用、还是仅 NVIDIA 保留，需要看原始上游 FlashInfer 的构建脚本。
- **`threadblock_count=4` 的来源**：`group_gemm.cuh:89` 硬编码 4，没有读取 `sm_count` 或 `maximum_active_blocks()`；这可能是从上游示例/测试复制的最小可运行值，而非调优结果。真正应取的 `threadblock_count` 需结合 `BaseGrouped::sufficient()` 与 `GemmGroupedProblemVisitor` 的调度方式验证（本卡只按 vendored `get_grid_shape` 事实推算 4 CTA）。
- **vendored mctlass 与独立 mcTlass 的差异**：`McFlashInfer/3rdparty/mcTlass` 是完整树（`base_grouped.h` 478 行 vs 独立 479 行）；`group_gemm.cuh` 的 `DefaultGemmGrouped` 模板参数（`arch::Sm80`、`GemmShape<16,8,16>`）能在 vendored 树编译与否未实测；`DefaultMma` 在 `InstructionShape=16×8×16` 下选择 `Maca*` 布局与 `MacaTag` 的条件在 vendored 版本是否与独立 mcTlass 一致未逐行比对。若要在真实构建中确认，应直接编译 `csrc/group_gemm.cu` 或查看 `3rdparty/mcTlass/include/mctlass/gemm/threadblock/default_mma*.h`。
- **LoRA 实现缺口**：只有 TODO 注释，没有任何参数/布局/数值约定；若后续移植 punica SGMV/BGMV，需要重新定义 contract（请求索引、adapter 分组、zero-length 段、混合 dtype 等），本卡不推测其实现。
- **关联卡**：[mcflashinfer-sampling-and-rejection-kernels.md](mcflashinfer-sampling-and-rejection-kernels.md)（同仓库的采样与拒绝内核）、[mcflashinfer-norm-rope-activation-and-page-primitives.md](mcflashinfer-norm-rope-activation-and-page-primitives.md)（同仓库的 norm/RoPE/activation/page 原语）、[mcflashinfer-planner-cascade-and-mla-cooperative.md](../optimizations/mcflashinfer-planner-cascade-and-mla-cooperative.md)、[mctlass-integration.md](mctlass-integration.md)、[mctlass-maca-cp-async-swizzle-and-epilogue.md](../optimizations/mctlass-maca-cp-async-swizzle-and-epilogue.md)、[c500.md](../../../metax/hardware/guides/c500.md)、[cross-chip-arch-constraints-and-macro-dispatch.md](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。
