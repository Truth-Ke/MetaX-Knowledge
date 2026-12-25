---
type: Operator
title: 'mcSparse 三角求解、ILU0/IC0 预条件与格式转换：wave-64 SIMT、哈希表与 spin-wait 依赖'
description: '固定源码 mcSparse@d4639412 的三角求解与稀疏格式转换审计：__MACA__ 下 WARP_SIZE=64；CSR SpSV 的 depth-sort 分析仅生成 row_map、solve 用 done_buffer spin-wait 且无 level schedule；CSR SpSM 1 行×256 RHS、BSR SpSV 共享/全局双路径、BSR SpSM 8 列/块；ILU0/IC0 与 BSR 版本在 max_row_nnz 256..4096 时走共享哈希表、否则二分查找，CSR ILU0 boost 为空实现且 zero_pivot 未回写；csr2csc/csr2gebsr/dense2csx/csr2ell 的边界与缺陷；status draft，仅源码核验、未上机。'
tags:
- task.lookup
- task.implementation
- task.optimization
- topic.operators
- topic.data_movement
- topic.hardware
- topic.performance
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mcsparse-config
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/include/mcsp_config.h#L1-L17
  locator: mcsparse/src/include/mcsp_config.h
  role: header
- key: mcsparse-device-kernels
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/include/mcsp_internal_device_kernels.hpp#L153-L211
  locator: mcsparse/src/include/mcsp_internal_device_kernels.hpp
  role: header
- key: mcsparse-hashtable
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/common/mcsp_hashtable_device.hpp#L56-L115
  locator: mcsparse/src/common/mcsp_hashtable_device.hpp
  role: implementation
- key: mcsparse-csrsv-device
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level2/spsv/csr_spsv_device.hpp#L11-L192
  locator: mcsparse/src/kernels/level2/spsv/csr_spsv_device.hpp
  role: implementation
- key: mcsparse-csrsv-analysis
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level2/spsv/csr_trm_analysis.hpp#L8-L81
  locator: mcsparse/src/kernels/level2/spsv/csr_trm_analysis.hpp
  role: implementation
- key: mcsparse-csrsv-host
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level2/spsv/mcsp_csrsv_gpu.cpp#L40-L169
  locator: mcsparse/src/kernels/level2/spsv/mcsp_csrsv_gpu.cpp
  role: implementation
- key: mcsparse-spsm-device
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level3/spsm/csr_spsm_device.hpp#L8-L98
  locator: mcsparse/src/kernels/level3/spsm/csr_spsm_device.hpp
  role: implementation
- key: mcsparse-spsm-host
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level3/spsm/mcsp_spsm_gpu.cpp#L20-L220
  locator: mcsparse/src/kernels/level3/spsm/mcsp_spsm_gpu.cpp
  role: implementation
- key: mcsparse-bsrsv-device
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level2/bsrsv/bsrsv_device.hpp#L7-L277
  locator: mcsparse/src/kernels/level2/bsrsv/bsrsv_device.hpp
  role: implementation
- key: mcsparse-bsrsv-host
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level2/bsrsv/mcsp_bsrsv.cpp#L14-L356
  locator: mcsparse/src/kernels/level2/bsrsv/mcsp_bsrsv.cpp
  role: implementation
- key: mcsparse-bsrsm-device
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level3/bsrsm/bsrsm_device.hpp#L7-L183
  locator: mcsparse/src/kernels/level3/bsrsm/bsrsm_device.hpp
  role: implementation
- key: mcsparse-bsrsm-host
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level3/bsrsm/mcsp_bsrsm.cpp#L123-L346
  locator: mcsparse/src/kernels/level3/bsrsm/mcsp_bsrsm.cpp
  role: implementation
- key: mcsparse-csrilu0-device
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/precond/csrilu0_device.hpp#L9-L193
  locator: mcsparse/src/kernels/precond/csrilu0_device.hpp
  role: implementation
- key: mcsparse-csrilu0-host
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/precond/mcsp_csrilu0.cpp#L105-L222
  locator: mcsparse/src/kernels/precond/mcsp_csrilu0.cpp
  role: implementation
- key: mcsparse-csric0-device
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/precond/csric0_device.hpp#L10-L238
  locator: mcsparse/src/kernels/precond/csric0_device.hpp
  role: implementation
- key: mcsparse-csric0-host
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/precond/mcsp_csric0.cpp#L114-L163
  locator: mcsparse/src/kernels/precond/mcsp_csric0.cpp
  role: implementation
- key: mcsparse-bsrilu0-host
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/precond/mcsp_bsrilu0.cpp#L12-L244
  locator: mcsparse/src/kernels/precond/mcsp_bsrilu0.cpp
  role: implementation
- key: mcsparse-bsric0-host
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/precond/mcsp_bsric0.cpp#L118-L198
  locator: mcsparse/src/kernels/precond/mcsp_bsric0.cpp
  role: implementation
- key: mcsparse-csr2csc
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/conversion/mcsp_csr2csc.cpp#L9-L128
  locator: mcsparse/src/kernels/conversion/mcsp_csr2csc.cpp
  role: implementation
- key: mcsparse-csr2gebsr
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/conversion/mcsp_csr2gebsr.cpp#L13-L191
  locator: mcsparse/src/kernels/conversion/mcsp_csr2gebsr.cpp
  role: implementation
- key: mcsparse-dense2csx-device
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/conversion/dense2csx_device.hpp#L40-L124
  locator: mcsparse/src/kernels/conversion/dense2csx_device.hpp
  role: implementation
- key: mcsparse-dense2csx-host
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/conversion/mcsp_dense2csx.cpp#L13-L95
  locator: mcsparse/src/kernels/conversion/mcsp_dense2csx.cpp
  role: implementation
- key: mcsparse-csr2ell
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/conversion/mcsp_csr2ell.cpp#L8-L85
  locator: mcsparse/src/kernels/conversion/mcsp_csr2ell.cpp
  role: implementation
- key: mcsparse-transpose-sparse
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/common/mcsp_internal_transpose_sparse.hpp#L184-L235
  locator: mcsparse/src/common/mcsp_internal_transpose_sparse.hpp
  role: implementation
aliases:
- mcSparse triangular solve
- mcspCsrTrmDepthKernel
- mcspCsrSpsvSolveKernel
- mcSparse ILU0 IC0 hash preconditioner
- mcspCsr2BsrKernel
- mcSparse csr2csc csr2ell dense2csx
- mcSparse BSR SpSV SpSM
- mcSparse format conversion audit
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: csr-spsv-spin-dag
  operator: spsv
  match:
    format: csr
    layout: row-major
    dtype: fp32|fp64|fp16|bf16|complex
    index_dtype: int32|int64
    diag: unit|non_unit
  pending:
  - determinism
  - deadlock_with_oversubscribed_blocks
  - numeric_zero_pivot_output
  boundary: CSR SpSV 要求 GENERAL、FULL、非 ANALYSIS_POLICY_REUSE；trans 通过交换 LOWER/UPPER 处理；row_map 先按 depth 升序重排，但 solve 无 level schedule，每个 row 一个 64-lane wave 并对 done_buffer[col] spin-wait。
  semantics: 每个行 wave 计算 rhs=alpha*x[row]，非 unit 下三角累加 [row_start,diag_ind)、上三角累加 [diag_ind+1,row_end)，unit 版本扫描整行并跳过 col>=row 或 col<=row；lane 对所有依赖列 spin 等待 done_buffer[col]!=0 后 __threadfence 再读 y[col]；共享内存树归约后 lane0 写 y[row]=(rhs-sum)/diag 或 rhs-sum，并 atomicOr(done_buffer[row],1)。
  fields:
    reference: y = alpha * A^{-1} * x（按 lower/upper 与 unit/non-unit 解释）
    formula: 'rhs = alpha * x[row]; y[row] = (rhs - Σ_{j∈interval} A[row,j] * y[j]) / diag'
    row_map: radix_sort_pairs(depth, perm) → row_map
  evidence:
  - mcsparse-csrsv-device
  - mcsparse-csrsv-analysis
  - mcsparse-csrsv-host
- id: csr-spsm-row-tile
  operator: spsm
  match:
    format: csr
    layout: row-major-A
    dtype: fp32|fp64|fp16|bf16|complex
    index_dtype: int32|int64
    rhs_tile: '256'
  pending:
  - determinism
  - conj_transpose_support
  - sorted_input_requirement
  boundary: CSR SpSM 每 CTA 处理 1 个行 × 最多 256 个 RHS 列（block=256，grid=tile_n*m）；非 NT 的 trans_B 先经 mcspDenseTransposeKernel<32,8> 转置 B，再以 ldbt=nrhs 求解，最后转置回；CONJUGATE_TRANSPOSE 被拒绝。
  semantics: 行内 col/val 每 256 项预取到 __shared__ smem_col/smem_val；tid0 对每个前驱列 spin done_buffer[offset_col+A_local_col]，__syncthreads + __threadfence 后全 block 计算 local_sum = -A_local_val*B[Xij]+local_sum；对角取倒数后写 B[Bij]，最后 tid0 atomicOr(done_buffer[offset_col+row],1)。
  fields:
    reference: B := A^{-1} * B 或按 trans_B 的三角求解
    smem_prefetch: '2 * 256 * sizeof(idx) + 2 * 256 * sizeof(val)'
  evidence:
  - mcsparse-spsm-device
  - mcsparse-spsm-host
- id: bsr-sparse-triangular
  operator: bsrsv|bsrsm
  match:
    format: bsr
    layout: block-row-major
    dtype: fp32|fp64|fp16|bf16|complex
    block_dim: '1..32'
    rhs_cols: 'bsrsm 每次最多 8 列（MACA）'
  pending:
  - determinism
  - deadlock_with_oversubscribed_blocks
  - within_diagonal_serial_throughput
  boundary: BSR SpSV 在 block_dim*WARP_SIZE<=512（MACA 即 block_dim<=8）时走 shared_y 路径，否则走每 block 只做 1 行的 global 路径；BSR SpSM 固定 block=512、n_col=512/WARP_SIZE=8（MACA），grid=(mb*block_dim, ceil(n/8))。
  semantics: BSR SpSV 每个 warp 绑定一行，只有 cur_row==0 等待 done_buffer[bsr_col] 并写 shared_y，__syncthreads 后所有 row 计算，warpReduceSum<WARP_SIZE> 的总量在 lane WARP_SIZE-1；lane WARP_SIZE-1 串行解 block_dim 对角块并写 row_done。BSR SpSM 每个 warp 负责一个 bx_col，块内按 lane 跨步累加，warpReduceSum 后由 lane WARP_SIZE-1 串行检查对角块 cur_done。
  fields:
    reference: BSR 块三角求解 Y := A^{-1} X
    shared_y_smem: '(WARP_SIZE + 1) * block_dim * sizeof(valType)'
  evidence:
  - mcsparse-bsrsv-device
  - mcsparse-bsrsv-host
  - mcsparse-bsrsm-device
  - mcsparse-bsrsm-host
- id: ilu0-ic0-hash-bsearch
  operator: csrilu0|csric0|bsrilu0|bsric0
  match:
    format: csr|bsr
    storage: general|full
    index_dtype: int32|int64
    max_row_nnz_hash: '<256|<512|<1024|<2048|<4096|else bsearch'
  pending:
  - zero_pivot_propagation_csr_ilu0
  - boost_semantics_csr_vs_bsr
  - csric0_divergence_hang
  boundary: CSR 版本 n_elem=WARP_SIZE、n_block=m（1 warp/行）；BSR 版本 1 warp/BSR 行。max_row_nnz 小于 256/512/1024/2048/4096 时分别实例化 HASH_SIZE=256..4096 的哈希内核，否则走 Bsearch 内核。
  semantics: 哈希键哈希为 (key*79)&(HASH_SIZE-1)，atomicCAS 线性探测最多 2*HASH_SIZE 插入，atomicAdd 累加值，读取最多探测 HASH_SIZE；CSR ILU0 按行 spin row_done_flag[col]，val_cur/=diag 后更新 csr_vals；IC0 用 std::conj 与 sqrt(abs(temp_val))；BSR 版本做块级乘加并有 boost 分支。
  fields:
    reference: CSRLU0/CSRIC0 作用于上/下三角；BSRILU0/BSRIC0 作用于块三角
    smem_csrilu: '2 * HASH_SIZE * sizeof(idxType)'
    smem_csric0: '2 * HASH_SIZE * sizeof(idxType) + WARP_SIZE * sizeof(valType)'
  evidence:
  - mcsparse-hashtable
  - mcsparse-csrilu0-device
  - mcsparse-csrilu0-host
  - mcsparse-csric0-device
  - mcsparse-csric0-host
  - mcsparse-bsrilu0-host
  - mcsparse-bsric0-host
- id: sparse-format-conversions
  operator: csr2csc|csr2gebsr|dense2csx|csr2ell|gebsr2gebsc
  match:
    format: csr|coo|dense|ell|bsr
    storage_mode: sorted_required_for_csr2gebsr
    dtype: fp32|fp64|complex|half|bf16
  pending:
  - int32_buffer_overflow
  - symbolic_async_sync
  - ballot_width_on_wave64
  boundary: csr2csc 支持 int32/uint32/int64/uint64，数值路径按 csr_cols radix sort；csr2gebsr 仅接受 STORAGE_MODE_SORTED；dense2csx 以 segment_size=32、segments_per_block=16 组织 32-lane 段，并在 MACA 分支用 64-bit __ballot；csr2ell 的 width 内核用 512×4 线程块规约最大行 nnz。
  semantics: csr2csc 数值路径 coo/radix_sort_pairs → csr2coo → mcspCsr2CscKernel<512> 填 csc_rows/csc_val，符号路径只恢复结构；csr2gebsr 由 mcspCsr2BsrNnzKernel<512> 每线程处理一个 BSR 行、扫描 CSR 行并做 inclusive_scan，再由 mcspCsr2BsrKernel<512> 填块；dense2csx 以谓词 |value|>|tol| 计数并写 csr 行列；csr2ell 通过最大行 nnz 决定 ell_width。
  fields:
    reference: 稀疏格式之间的结构/数值等价转换
    csr2csc_buffer: 'radix_sort_buffer + 4 * nnz * sizeof(idxType)（block 常量 csr2csc_buffer_block）'
    csr2ell_layout: 'ELL 列主序 ell_idx = i * m + row，padding 为 0/-1'
  evidence:
  - mcsparse-csr2csc
  - mcsparse-csr2gebsr
  - mcsparse-dense2csx-device
  - mcsparse-dense2csx-host
  - mcsparse-csr2ell
  - mcsparse-transpose-sparse
variants:
- id: csr-spsv-wave64
  contract: csr-spsv-spin-dag
  repository: MetaX-MACA/mcSparse
  source_commit: d4639412981e3d889e30d12928443813f62a6667
  code_path: mcsparse/src/kernels/level2/spsv/csr_spsv_device.hpp
  backend: maca_simt
  language: cpp/maca
  evidence:
  - mcsparse-csrsv-device
  - mcsparse-csrsv-host
- id: csr-spsm-tile256
  contract: csr-spsm-row-tile
  repository: MetaX-MACA/mcSparse
  source_commit: d4639412981e3d889e30d12928443813f62a6667
  code_path: mcsparse/src/kernels/level3/spsm/csr_spsm_device.hpp
  backend: maca_simt
  language: cpp/maca
  evidence:
  - mcsparse-spsm-device
  - mcsparse-spsm-host
- id: bsr-spsv-shared-global
  contract: bsr-sparse-triangular
  repository: MetaX-MACA/mcSparse
  source_commit: d4639412981e3d889e30d12928443813f62a6667
  code_path: mcsparse/src/kernels/level2/bsrsv/bsrsv_device.hpp
  backend: maca_simt
  language: cpp/maca
  evidence:
  - mcsparse-bsrsv-device
  - mcsparse-bsrsv-host
- id: ilu0-ic0-hash-bsearch
  contract: ilu0-ic0-hash-bsearch
  repository: MetaX-MACA/mcSparse
  source_commit: d4639412981e3d889e30d12928443813f62a6667
  code_path: mcsparse/src/kernels/precond/csrilu0_device.hpp
  backend: maca_simt
  language: cpp/maca
  evidence:
  - mcsparse-csrilu0-device
  - mcsparse-csric0-device
- id: format-conversions-maca
  contract: sparse-format-conversions
  repository: MetaX-MACA/mcSparse
  source_commit: d4639412981e3d889e30d12928443813f62a6667
  code_path: mcsparse/src/kernels/conversion/mcsp_csr2csc.cpp
  backend: maca_simt
  language: cpp/maca
  evidence:
  - mcsparse-csr2csc
  - mcsparse-csr2gebsr
  - mcsparse-csr2ell
claims:
- id: wave64-simt-base
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcsparse-config
  - mcsparse-device-kernels
  - mcsparse-hashtable
  note: mcSparse/mcsparse/src/include/mcsp_config.h:1-17 在 defined(__MACA__) 时定义 WARP_SIZE=64、ALIGNED_SIZE=128、MIN_BUFFER_SIZE=128；warpReduceSum<blockSize> 在 MACA 分支用无 width 参数的 __shfl_up(sum,delta) 且去掉 __syncwarp()，总量落在 lane blockSize-1；当调用方用 blockSize=32 而硬件 warp=64 时，第二段 32 lane 可能被第一段污染（源码走读，未上机复现）。
- id: csr-solve-regime
  kind: code
  section: Shape-Regime 与分派切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcsparse-csrsv-device
  - mcsparse-csrsv-analysis
  - mcsparse-csrsv-host
  - mcsparse-spsm-device
  - mcsparse-spsm-host
  note: CSR SpSV 分析拒绝 GENERAL/FULL 之外的矩阵与 ANALYSIS_POLICY_REUSE；diag 内核 n_elem=256（MACA 4 行/block），depth 内核对上三角反向遍历行并 spin 等 depth_buffer[col] 非零；solve 不按 depth 做 level schedule，而是所有行各自 spin done_buffer[col]，因此 row_map 只是重排启动顺序。CSR SpSM 固定 block=256、每 CTA 1 行×256 RHS 列，非 NT 先转置 B，CONJUGATE_TRANSPOSE 被拒绝。
- id: bsr-geometry-and-occupancy
  kind: code
  section: 硬件约束方程与执行流
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcsparse-bsrsv-device
  - mcsparse-bsrsv-host
  - mcsparse-bsrsm-device
  - mcsparse-bsrsm-host
  note: BSR SpSV shared 路径在 block_dim*64<=512（MACA block_dim<=8）启用，动态 SMEM=(64+1)*block_dim*sizeof(valType)，block=block_dim*64；global 路径 grid=mb*block_dim、block=64。BSR SpSM block=512、n_col=512/64=8（MACA），grid=(mb*block_dim, ceil(n/8))；每 warp 一个 RHS 列，对角块内由 lane WARP_SIZE-1 串行求解并写 cur_done。
- id: precond-hash-boundaries
  kind: code
  section: Trick / 陷阱五问速记表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcsparse-hashtable
  - mcsparse-csrilu0-device
  - mcsparse-csrilu0-host
  - mcsparse-csric0-device
  - mcsparse-csric0-host
  - mcsparse-bsrilu0-host
  - mcsparse-bsric0-host
  note: CSR ILU0/IC0 的 max_row_nnz 阈值 256/512/1024/2048/4096 决定 HASH_SIZE，超过 4096 回退 Bsearch；CSR ILU0 的 mcspXcsrilu02_boostImpl 直接返回 SUCCESS，且 solve 后不回写 info->zero_pivot_lead；CSR IC0 会回写 zero_pivot，其 hash/bsearch 内核在 lane0 发现 diag==0 时仅 lane0 break 出循环而其余 lane 仍进入 intra_block_reduce 的 __syncthreads，存在 block 内分歧/挂起风险。
- id: conversion-boundaries
  kind: code
  section: 格式转换与边界条件
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcsparse-csr2csc
  - mcsparse-csr2gebsr
  - mcsparse-dense2csx-device
  - mcsparse-dense2csx-host
  - mcsparse-csr2ell
  - mcsparse-transpose-sparse
  note: csr2csc 数值路径用 radix_sort_pairs(csr_cols) 后 coo2csr/csr2coo 与 mcspCsr2CscKernel<512>，符号路径仅恢复结构，仅支持 int32/uint32/int64/uint64；csr2gebsr 要求 STORAGE_MODE_SORTED，否则 NOT_IMPLEMENTED；dense2csx 以 segment_size=32、segments_per_block=16 分段并在 MACA 分支用 64-bit __ballot 与 __popcll；csr2ell 的 width 内核以 512×4 线程块规约最大行 nnz，ELL 存储为列主序并填充 0/-1。
---

# mcSparse 三角求解、ILU0/IC0 预条件与格式转换

本卡是 [mcSparse wave-64 SpMV/SpMM/SpGEMM 卡](mcsparse-wave64-simt-spmm-spmv-spgemm.md) 的续篇，聚焦 **level2/level3 三角求解（SpSV/SpSM/BSRSV/BSRSM）、ILU0/IC0 预条件与格式转换**。所有结论来自固定 HEAD `d4639412981e3d889e30d12928443813f62a6667` 的源码走读；C500 的 wave=64、2048 threads/AP、64 KiB SMEM/block、1024 threads/block 等硬件口径见 [C500 硬件卡](../../../metax/hardware/guides/c500.md)。本卡不把 NVIDIA 32-lane 行为外推到 MACA。

## 核心结论

- **wave-64 SIMT 是全局前提**：`mcsparse/src/include/mcsp_config.h:1-17` 在 `__MACA__` 下把 `WARP_SIZE` 设为 64，所有 `row = tid / WARP_SIZE`、`lane = tid % WARP_SIZE` 的行-波映射随之变为 64 lane；`warpReduceSum<blockSize>` 在 MACA 分支使用无 width 的 `__shfl_up(sum,delta)`，调用方必须按 `blockSize=64` 或确认 32-lane 段不会被跨段污染（`mcsparse/src/include/mcsp_internal_device_kernels.hpp:153-211`）。
- **CSR SpSV 是 spin-wait 依赖图，不是 level schedule**：分析阶段计算行 nnz、对角线缺失与 depth，并用 `radix_sort_pairs(depth, perm→row_map)` 重排行顺序，但 solve 阶段每个行 wave 只是对每个前驱列 `while(!atomicOr(&done_buffer[col],0)); __threadfence();` 自旋，没有按 depth 分层的同步波次（`mcsparse/src/kernels/level2/spsv/csr_trm_analysis.hpp:8-81`、`mcsparse/src/kernels/level2/spsv/csr_spsv_device.hpp:101-192`）。
- **CSR SpSM 固定 1 行 × 256 RHS 列/CTA**：`block=256`、`grid=tile_n*m`，行内 col/val 每 256 项预取到 `__shared__ smem_col/smem_val`；非 NT 的 `trans_B` 先转置 B 再按 `ldbt=nrhs` 求解，最后转置回，`CONJUGATE_TRANSPOSE` 直接拒绝（`mcsparse/src/kernels/level3/spsm/csr_spsm_device.hpp:8-98`、`mcsparse/src/kernels/level3/spsm/mcsp_spsm_gpu.cpp:111-220`）。
- **BSR 三角求解有共享/全局两条路径**：SpSV 在 `block_dim*WARP_SIZE<=512`（MACA 即 `block_dim<=8`）时用 `shared_y + row_done` 动态 SMEM 的 block-per-block-row 路径，否则每条 BSR 行只起一个 64-thread block；BSR SpSM 固定 `block=512`、`n_col=512/64=8`，grid 为 `(mb*block_dim, ceil(n/8))`（`mcsparse/src/kernels/level2/bsrsv/bsrsv_device.hpp:7-150`、`mcsparse/src/kernels/level3/bsrsm/bsrsm_device.hpp:7-183`）。
- **ILU0/IC0 依赖共享哈希表或二分查找**：CSR 版本 1 warp/行，`max_row_nnz` 落在 `<256/<512/<1024/<2048/<4096` 时分别实例化 `HASH_SIZE=256..4096` 的哈希内核，否则回退 Bsearch；哈希函数为 `(key*79)&(HASH_SIZE-1)`，`atomicCAS` 线性探测最多 `2*HASH_SIZE`（`mcsparse/src/common/mcsp_hashtable_device.hpp:56-115`、`mcsparse/src/kernels/precond/mcsp_csrilu0.cpp:105-141`）。
- **源码级缺陷/边界必须记账**：CSR ILU0 的 `mcspXcsrilu02_boostImpl` 是直接返回 `MCSP_STATUS_SUCCESS` 的空实现，且 solve 后不回写 `info->zero_pivot_lead`；CSR IC0 会回写 zero_pivot，但其 hash/bsearch 内核在 lane0 发现 `diag==0` 时只让 lane0 `break`，其余 lane 仍进入 `intra_block_reduce<WARP_SIZE>` 的 `__syncthreads`，有分歧/挂起风险（`mcsparse/src/kernels/precond/mcsp_csrilu0.cpp:218-222`、`mcsparse/src/kernels/precond/mcsp_csric0.cpp:160-162`、`mcsparse/src/kernels/precond/csric0_device.hpp:10-124`）。

## Shape-Regime 与分派切换表

| Shape/Regime 或配置区间 | 硬件瓶颈 | Tile/块/协议参数 | 调度/流水策略 | 源码切换条件 |
|---|---|---|---|---|
| CSR SpSV，任意 m/nnz | 前驱依赖延迟、spin 占用 warp | diag 内核 `n_elem=256`、MACA 4 行/block；solve 1 wave(64 lane)/行 | depth 排序后按 row_map 启动；每行对 `done_buffer[col]` spin，共享内存树归约，lane0 写回并置 done | 非 GENERAL/FULL 或 `ANALYSIS_POLICY_REUSE` 返回 NOT_IMPLEMENTED；`trans` 交换 LOWER/UPPER |
| CSR SpSV 数值对角为 0 | 错误发现延迟 | solve 内 `atomicMin(zero_pivot,row+base)`；host 在 kernel 后 `mcStreamSynchronize` + D2H 拷贝 zero_pivot | 核内仍可能执行除法并写出 Inf/NaN，随后 host 才返回 ZERO_PIVOT；下一次调用会被分析/入口拒绝 | `mcsparse/src/kernels/level2/spsv/mcsp_csrsv_gpu.cpp:91-169` |
| CSR SpSM，`nrhs` 任意 | 行内稀疏读取、RHS 列并行度 | `block=256`，每 CTA 1 行 × 最多 256 RHS 列；`grid=m*ceil(nrhs/256)` | 行 col/val 每 256 项预取到 SMEM；tid0 spin 前驱，`__syncthreads` 后全 block 更新；对角求倒数 | `CONJUGATE_TRANSPOSE` 拒绝；非 NT 先转置 B；通用 API 仅 CSR/COO |
| BSR SpSV，`block_dim<=8`（MACA） | 块内串行对角求解、SMEM 占用 | `block=(block_dim*64)` threads；动态 SMEM `(64+1)*block_dim*sizeof(valType)` | 每 warp 一行；仅 `cur_row==0` 等待前驱并写 `shared_y`；`__syncthreads` 后所有 row 计算；lane 63 串行解对角块 | `mcsparse/src/kernels/level2/bsrsv/mcsp_bsrsv.cpp:206-356` |
| BSR SpSV，`block_dim>8`（MACA） | 行并行度低但无 block 内串行对角 | 每 block 仅 `block=64` 处理一行；grid `mb*block_dim` | global kernel 等待 `done_buffer[bsr_row]` 与 `done_row[bsr_row*block_dim+col]`，每 warp 负责一行 | host 在 `block_dim*WARP_SIZE>512` 时附加 `mb*block_dim*idx` solved-row 缓冲 |
| BSR SpSM，`nrhs` 任意 | 块内乘加与 RHS 列并行 | `block=512`、`n_col=512/64=8`（MACA）；`grid=(mb*block_dim, ceil(n/8))` | 每 warp 一个 `cur_bx_col`；lane 跨步遍历块列；warpReduceSum 后 lane 63 串行解对角块并置 `cur_done` | `mcsparse/src/kernels/level3/bsrsm/bsrsm_device.hpp:7-183` |
| CSR ILU0/IC0，`max_row_nnz<256..4096` | 每行哈希表 SMEM 与探测 | 1 warp/行，`block=64`；SMEM `2*HASH_SIZE*sizeof(idx)`，IC0 另加 `64*sizeof(val)` | 每行内串行更新对角、哈希插入/查表、spin 前驱 `row_done_flag[col]`；IC0 用 `intra_block_reduce<64>` 每层一次 `__syncthreads` | 阈值 256/512/1024/2048/4096 依次选 HASH_SIZE；`mcsparse/src/kernels/precond/mcsp_csrilu0.cpp:111-141` |
| CSR ILU0/IC0，`max_row_nnz>=4096` | 无 SMEM 哈希表，二分查找延迟 | 1 warp/行，`block=64`；IC0 仍需 `64*sizeof(val)` 归约 SMEM | Bsearch 在 `[row_start+1,row_end-1]` 内二分查列；其余依赖与更新逻辑同哈希路径 | `mcsparse/src/kernels/precond/mcsp_csrilu0.cpp:137-140` |
| BSR ILU0/IC0，任意 `block_dim` | 块矩阵乘加与对角块 update | 1 warp/BSR 行；哈希/二分阈值同上 | 下三角块按 `row_done_flag[block_col]` spin；块内 `b_k` lane 跨步；对角块求逆/开方并写回；BSRILU0 可 boost | `mcsparse/src/kernels/precond/mcsp_bsrilu0.cpp:185-244` |
| `csr2csc`，数值/符号 | radix sort 带宽与临时缓冲 | 数值路径 `radix_sort_pairs` + `coo2csr/csr2coo` + `mcspCsr2CscKernel<512>`；缓冲 `radix + 4*nnz*sizeof(idx)` | 数值路径同步一次 radix sort 再写 csc；符号路径只恢复结构并在最后 sync | `mcsparse/src/kernels/conversion/mcsp_csr2csc.cpp:9-128` |
| `csr2gebsr`，CSR 已排序 | 每 BSR 行串行扫描，小 `bsr_mb` 并行度低 | `block=512`，每线程一个 BSR 行；`grid=ceil(bsr_mb/512)` | 先 `mcspCsr2BsrNnzKernel<512>` 计数、host sync + inclusive_scan、回读 nnzb；再 `mcspCsr2BsrKernel<512>` 填块并清零目标 | 非 `STORAGE_MODE_SORTED` 返回 NOT_IMPLEMENTED；`mcsparse/src/kernels/conversion/mcsp_csr2gebsr.cpp:13-191` |
| `dense2csx`，m×n 稠密 | 谓词压缩与分段前缀和 | `block=512`，`segment_size=32`、`segments_per_block=16`；grid `ceil(per_num/16)` | `FillRowDevice<512>` 填每行 nnz，`inclusive_scan` 求行偏移；主核按 32-lane 段用 64-bit ballot/popc 计数 | `mcsparse/src/kernels/conversion/dense2csx_device.hpp:40-124`、`mcsparse/src/kernels/conversion/mcsp_dense2csx.cpp:40-86` |
| `csr2ell`，CSR→ELL | 最大行 nnz 规约与 ELL 列主序写 | width 内核 `block=512`、每线程扫描 4 行；main 内核 1 warp/行 | 先 shared-memory reduce 求最大行 nnz，再按 `ell_k` 跨步写 ELL 列主序 `i*m+row`，padding 0/-1 | `mcsparse/src/kernels/conversion/mcsp_csr2ell.cpp:26-85` |

### 三角求解的依赖与执行流

CRC/BSR 求解的公共模式是 **“行内点积 + 前驱完成标志”**；CSR SpSV 没有把 depth 变成块级调度，而是让每个 row wave 在全局内存上自旋等待。下面的时序按单个 solve 行与一个前驱列展开：

```
CSR SpSV solve（1 wave = 64 lanes / row，row=row_map[gid]）
  rhs = alpha * x[row]
  [lower, non-unit] interval = [row_start, diag_ind)
  [upper, non-unit] interval = [diag_ind+1, row_end)
  for each lane j in interval (lane-strided):
      while (!atomicOr(&done_buffer[col_j], 0)) ;   // 前驱行未完成则自旋
      __threadfence();
      local_sum += y[col_j] * val_j;
  shared-tree reduce(local_sum) -> lane0
  if (zero_pivot detected) atomicMin(zero_pivot, row+base)
  lane0: y[row] = (rhs - sum) / diag  // unit: (rhs - sum)
  __threadfence();
  lane0: atomicOr(&done_buffer[row], 1);

CSR SpSM（1 CTA = 1 row × 256 RHS cols）
  tid0: spin done_buffer[offset_col + A_local_col] -> __syncthreads -> __threadfence
  all threads: local_sum = -A_local_val * B[Xij] + local_sum (每线程一个 RHS 列)
  prefetch next 256 row col/val -> __syncthreads
  diag reciprocal; write B[Bij]; __threadfence; tid0 atomicOr(done_buffer[offset_col+row],1)
```

**关键推论**：solve 的 grid 顺序由 `row_map` 按 depth 升序排列，但 GPU block 调度不保证全局顺序；当活跃 block 数小于依赖行数、或驱动调度器把高 depth 行提前驻留时，低 depth 行的完成依赖高 depth 行释放资源，存在 **前向进展死锁** 风险。C500 单 AP 最多 64 KiB shared、1024 threads/block、2048 threads/AP；CSR SpSV 每 block 64 threads（或 256 threads 分析核），一个 AP 可驻留多个 block，真正限制不是线程而是依赖链长度与 spin 占用的调度槽。该风险尚未在物理 C500 上复现，属于源码级待验证项。

## 硬件约束方程与执行流

### 1. CSR/BSR 三角求解的线程与 SMEM 方程

- **CSR SpSV 分析**：diag 内核 `n_elem=256`，每 block 处理 `256/64=4` 行（MACA）；depth 内核同样 1 warp/行，但上三角时反向遍历行号并在 `depth_buffer[col]` 上自旋。分析后的 `row_map` 由 `radix_sort_pairs(depth, perm)` 产生（`mcsparse/src/kernels/level2/spsv/csr_trm_analysis.hpp:8-81`）。
- **CSR SpSV solve**：每 row 起 1 个 64-lane wave，grid=`row_num`（实际由 host launch 的 `n_elem=256` 与 `n_block=ceil(row_num/4)` 决定每个 block 4 行，每行 1 warp）；共享内存树归约占 `WARP_SIZE*sizeof(valType)`，即 float 256 B / double 512 B / complex float 512 B。
- **CSR SpSV 共享内存**：host 动态 SMEM=`n_elem*sizeof(valType)`；MACA `n_elem=256` → float 1024 B、double 2048 B、complex float 2048 B；C500 每 AP 64 KiB shared，最多 4 CTAs/AP（1024 threads 上限），SMEM 不构成瓶颈。
- **CSR SpSM**：`block=256`，每 CTA 固定 `2*256*sizeof(idx)+2*256*sizeof(val)` 的 `smem_col/smem_val` 预取区（float+int32 时约 4 KiB）；C500 每 AP 1024 threads 上限 → 最多 4 CTAs/AP，受 RHS tile 数 `ceil(nrhs/256)` 与行数共同决定 grid。
- **BSR SpSV shared 路径**：`block_dim*64` threads；动态 SMEM=`(64+1)*block_dim*sizeof(valType)`。`block_dim=8` 时 512 threads、float 2080 B / double 4160 B；C500 1024 threads/block 上限与 512 threads/CTA → 每 AP 最多 2 CTAs；`block_dim=16` 时 1024 threads（NVIDIA 阈值），但 MACA 已在 `block_dim*64>512`（即 `block_dim>8`）切到 global 路径。
- **BSR SpSM**：`block=512`，`n_col=512/64=8`（MACA）；每 AP 1024 threads → 最多 2 CTAs；grid 的第二维 `ceil(n/8)` 决定 RHS 列并行度，第一条维 `mb*block_dim` 决定块行并行度。

**Occupancy 速算**：C500 的 `StaticActiveWarp = min(floor(2048/mtreg), floor(800/streg))`（口径见 [C500 硬件卡](../../../metax/hardware/guides/c500.md)）用于寄存器受限场景；本卡这些 SIMT 求解核主要受 `threads/block` 与动态 SMEM 限制，寄存器数未在源码中固定（无 `__launch_bounds__`），因此实际驻留 block 数需在 C500 上用 `mx-smi`/profiler 复核，不能仅按 threads 上限推断。

### 2. 预条件哈希表 SMEM 方程

- CSR ILU0：`SMEM_ilu0 = 2 * HASH_SIZE * sizeof(idxType)`；`HASH_SIZE=256,512,1024,2048,4096` 对应 int32 的 2 KiB、4 KiB、8 KiB、16 KiB、32 KiB；int64 翻倍为 4/8/16/32/64 KiB。
- CSR IC0：`SMEM_ic0 = 2 * HASH_SIZE * sizeof(idxType) + WARP_SIZE * sizeof(valType)`；MACA `WARP_SIZE=64`。当 `idxType=int64`、`HASH_SIZE=4096`、`valType=float` 时：`2*4096*8 + 64*4 = 65,536 + 256 = 65,792 B > 65,536 B`（C500 64 KiB/block 上限），**该组合在 C500 上不可启动**。`idxType=int32` 时为 `32,768+256=33,024 B`，可启动但只剩约一半 SMEM。
- BSR ILU0/IC0：动态 SMEM 同样为 `2*HASH_SIZE*sizeof(idxType)`，1 warp/BSR 行；若 BSR 块内矩阵较大，还应叠加 `block_dim^2*sizeof(valType)` 的局部工作集（源码以寄存器/局部数组实现，未显式占动态 SMEM）。
- **哈希探测上限**：插入最多 `2*HASH_SIZE` 次线性探测，读取最多 `HASH_SIZE` 次；哈希表满或键不存在时退化为长探测链，`atomicCAS` 争用随行内 nnz 增大（`mcsparse/src/common/mcsp_hashtable_device.hpp:56-115`）。

### 3. 格式转换的字节/带宽方程

- `csr2csc` 数值路径缓冲：`radix_sort_pairs` 的临时缓冲 + `csr2csc_buffer_block * nnz * sizeof(idxType)`；源码 `csr2csc_buffer_block` 参与 `4*nnz*sizeof(idx)` 量级布局，但局部变量使用 `idxType` 存储字节数，**int32 索引下大 nnz 的字节偏移存在 32-bit 溢出风险**；数值路径结束没有最终 `mcStreamSynchronize`，调用方需自行同步或依赖后续 API（`mcsparse/src/kernels/conversion/mcsp_csr2csc.cpp:9-128`）。
- `csr2gebsr`：`nnzb = bsr_row[bsr_mb] - bsr_row[0]` 在 host 读取，随后 `mcMemsetAsync(bsr_val,0,nnzb*row_block_dim*col_block_dim*sizeof(valType))`；若 `row_block_dim*col_block_dim*nnzb` 很大，清零带宽与随后 `mcspCsr2BsrKernel` 写块是主要成本；每线程处理一个 BSR 行，`grid=ceil(bsr_mb/512)`，`bsr_mb` 小时并行度不足（`mcsparse/src/kernels/conversion/mcsp_csr2gebsr.cpp:13-191`）。
- `dense2csx`：`Predicate = |value| > |tol|`；每个 32-lane 段用 `uint64_t wavefront_mask` 与 `__popcll` 统计段内前缀，`__shfl(count,31,32)` 把段总数传给下一段；MACA 下 `__ballot` 必须返回 64-bit（源码按 `const uint64_t wavefront_mask = __ballot(predicate)` 使用），若编译器返回 32-bit 会破坏高位段计数（`mcsparse/src/kernels/conversion/dense2csx_device.hpp:40-124`）。
- `csr2ell`：width 内核每线程扫描 `CSR2ELL_LOOP_CNT=4` 行，`block=512`、`grid=ceil(m/(512*4))`；main 内核 `n_elem=512`、`n_block=ceil(m/(512/64))=ceil(m/8)`，每 warp 处理一行并循环 `ell_k` 次，ELL 索引 `ell_idx=i*m+row`（列主序）（`mcsparse/src/kernels/conversion/mcsp_csr2ell.cpp:26-85`）。

## Trick / 陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| `row_map` 按 depth 排序 | 试图减少 spin 等待 | 只改启动顺序，solve 无 level schedule；仍可能死锁 | 不改变数值结果；只改变行处理顺序 | 活跃 block 少于依赖行数；高 depth 行先占资源 | 分析/调度 |
| 每行 1 个 64-lane wave + 共享树归约 | 行内并行、避免 block 级同步 | 短行 lane 利用率低；需 `done_buffer` 全局标志 | 浮点加法顺序固定为树归约，与串行不同；复数按分量归约 | 行 nnz<64 时大部分 lane 空转；跨行依赖自旋 | kernel 几何 |
| CSR SpSM 256 项 SMEM 预取 | 摊薄全局行数据读取 | 每 256 项一次 `__syncthreads`；仅 256 RHS 列/CTA | 不改变数值语义；`-A*B` 累加顺序按列固定 | RHS 列数 <<256 时线程利用率低；`CONJUGATE_TRANSPOSE` 不支持 | 访存/同步 |
| 哈希表 + `atomicCAS` 线性探测 | 避免二分查找 O(log nnz) | 2*HASH_SIZE 探测上限；SMEM 随 HASH_SIZE 增长 | 哈希只影响更新顺序；浮点 atomicAdd 顺序影响末位 | `idx=8,HASH=4096,IC0` 超 64 KiB；长行表冲突 | 预条件 |
| Bsearch 回退 | 省 SMEM（0 动态哈希区） | O(log row_nnz) 每列查找，行内串行 | 二分查找仅定位列，不改变数值公式 | `max_row_nnz>=4096` 且行内多更新时延迟高 | 预条件 |
| BSR 对角块串行求解 | 省 block 间同步与额外线程 | lane 63 串行 `block_dim` 步；小 block_dim 串行短 | 块内串行顺序固定；与并行消元数值不同 | `block_dim` 大（如 16/32）时一条 lane 成瓶颈 | kernel 几何 |
| 64-bit `__ballot` + `__popcll` 段压缩 | 免 shared 前缀和、降低同步 | 依赖 MACA `__ballot` 64-bit 语义；仅 32-lane 段 | 谓词阈值 `|v|>|tol|`，tol=0 时只丢精确 0 | `__ballot` 仅 32-bit 时高段计数错 | 格式转换 |
| `csr2gebsr` 每线程一个 BSR 行 | 省原子计数与块内协作 | 行内串行扫描；`bsr_mb` 小时并行度低；必须先排序 | 仅结构转换；不改变数值 | 未排序 CSR 返回 NOT_IMPLEMENTED；大块清零成本高 | 格式转换 |

## 格式转换与边界条件

- **`csr2csc`**：`mcsparse/src/kernels/conversion/mcsp_csr2csc.cpp:9-128` 的数值路径先 `radix_sort_pairs` 排 `csr_cols`，再用 `coo2csr/csr2coo` 生成 `csc_cols` 与转置行，最后 `mcspCsr2CscKernel<512>` 写 `csc_rows/csc_val`；符号路径只排序结构并在最后 `mcStreamSynchronize`。支持 `int32/uint32/int64/uint64`，其他索引类型返回 NOT_IMPLEMENTED；MACA 下额外暴露 half/half2/bf16/bf162/int8 的 `csr2csc` 包装（`mcsparse/src/kernels/conversion/mcsp_csr2csc.cpp:211-237`）。
- **`csr2gebsr`**：`mcsparse/src/kernels/conversion/mcsp_csr2gebsr.cpp:13-191` 强制 `storage_mode==MCSPARSE_STORAGE_MODE_SORTED` 且矩阵类型 GENERAL；`mcspCsr2BsrNnzKernel<512>` 每线程扫描一个 BSR 行，host 在 kernel 后同步、做 inclusive_scan、回读 nnzb，再启动 `mcspCsr2BsrKernel<512>`。块方向 `ROW/COLUMN` 会影响写回的 `bsr_col` 与块内布局；目标 `bsr_val` 先整体清零，依赖 CLEAR 语义防止未写位置残留。
- **`dense2csx` / `dense2csc`**：`mcsparse/src/kernels/conversion/mcsp_dense2csx.cpp:13-95` 先 `FillRowDevice<512>` 填 `[idx+1]=nnz_per_row[idx]`、`[0]=base`，再做 `inclusive_scan`；主核按 `dir` 与 `A_order` 选择 `dense2csrKernel` 或 `dense2cscKernel`，`segment_size=32`、`segments_per_block=16`。MACA 分支的 `__ballot(predicate)` 赋给 `uint64_t`，若实际返回宽度不足会破坏跨 32-lane 段计数。
- **`csr2ell`**：`mcsparse/src/kernels/conversion/mcsp_csr2ell.cpp:26-85` 只接受 GENERAL；width 内核 `mcspCsr2EllWidthKernel<512,4>` 用共享内存规约最大行 nnz，`mcsp::reduce maximum` 后拷回 host；main 内核按 ELL 列主序写 `ell_vals/ell_cols`，空位填 0/-1，调用方需保证 `ell_width >= max_row_nnz`。
- **转置辅助**：`mcsparse/src/common/mcsp_internal_transpose_sparse.hpp:184-235` 的 `mcspGetCsrTransExBuffersize` 固定 `assist_index_buffer_size=ALIGN((n+1+nnz)*sizeof(mcspInt),128)`、`fixed_length_buffer_size=assist+ALIGN(nnz*sizeof(valType),128)`；generic 转置还会增加 COO→CSR 与非 NT 的转置缓冲。BSR 转置经 `gebsr2gebsc` + `transposeBsrBlockKernel<512>`（`mcsparse/src/common/mcsp_internal_transpose_sparse.hpp:424-515`）。

## 源码证据（固定 HEAD）

固定源码：`mcSparse@d4639412981e3d889e30d12928443813f62a6667`。

| 文件 | 行段 | 说明 |
|---|---|---|
| `mcSparse/mcsparse/src/include/mcsp_config.h:1-17` | 1-17 | `__MACA__` 下 `WARP_SIZE=64`、`ALIGNED_SIZE=128`、`MIN_BUFFER_SIZE=128` |
| `mcSparse/mcsparse/src/include/mcsp_internal_device_kernels.hpp:153-211` | 153-211 | `warpReduceSum<blockSize>` 的 MACA/非 MACA shuffle 分支 |
| `mcSparse/mcsparse/src/kernels/level2/spsv/csr_spsv_device.hpp:11-41` | 11-41 | 对角线扫描、缺失对角写 `zero_pivot`、`__any` |
| `mcSparse/mcsparse/src/kernels/level2/spsv/csr_spsv_device.hpp:44-98` | 44-98 | depth 内核反向遍历、自旋 `depth_buffer`、`atomicOr` |
| `mcSparse/mcsparse/src/kernels/level2/spsv/csr_spsv_device.hpp:101-192` | 101-192 | solve 的 spin-wait、树归约、`done_buffer` 置位 |
| `mcSparse/mcsparse/src/kernels/level2/spsv/csr_trm_analysis.hpp:8-81` | 8-81 | 分析缓冲、diag 内核、`radix_sort_pairs(depth,perm)` |
| `mcSparse/mcsparse/src/kernels/level2/spsv/mcsp_csrsv_gpu.cpp:40-88` | 40-88 | 分析 API 的 GENERAL/FULL/REUSE 拒绝与转置 |
| `mcSparse/mcsparse/src/kernels/level2/spsv/mcsp_csrsv_gpu.cpp:91-169` | 91-169 | solve API 的 zero_pivot 同步回读与后置检查 |
| `mcSparse/mcsparse/src/kernels/level3/spsm/csr_spsm_device.hpp:8-98` | 8-98 | CSR SpSM 的 256 项 SMEM 预取与块内 spin |
| `mcSparse/mcsparse/src/kernels/level3/spsm/mcsp_spsm_gpu.cpp:20-56` | 20-56 | SpSM 缓冲布局、done 数组与转置 B 缓冲 |
| `mcSparse/mcsparse/src/kernels/level3/spsm/mcsp_spsm_gpu.cpp:111-220` | 111-220 | SpSM 非 NT 转置路径与 launch |
| `mcSparse/mcsparse/src/kernels/level2/bsrsv/bsrsv_device.hpp:7-150` | 7-150 | BSR SpSV shared 路径与 `warpReduceSum` |
| `mcSparse/mcsparse/src/kernels/level2/bsrsv/bsrsv_device.hpp:153-277` | 153-277 | BSR SpSV global 路径 |
| `mcSparse/mcsparse/src/kernels/level2/bsrsv/mcsp_bsrsv.cpp:14-87` | 14-87 | BSR SpSV 缓冲大小与 `block_dim*WARP_SIZE>512` 分支 |
| `mcSparse/mcsparse/src/kernels/level2/bsrsv/mcsp_bsrsv.cpp:206-356` | 206-356 | BSR SpSV solve、动态 SMEM 与转置 |
| `mcSparse/mcsparse/src/kernels/level3/bsrsm/bsrsm_device.hpp:7-183` | 7-183 | BSR SpSM 的 `block=512`、`n_col=8` 与 warp 归约 |
| `mcSparse/mcsparse/src/kernels/level3/bsrsm/mcsp_bsrsm.cpp:123-346` | 123-346 | BSR SpSM 分析/求解与缓冲 |
| `mcSparse/mcsparse/src/kernels/precond/csrilu0_device.hpp:9-157` | 9-157 | CSR ILU0 hash/bsearch 内核 |
| `mcSparse/mcsparse/src/kernels/precond/csrilu0_device.hpp:160-193` | 160-193 | 对角线/零主元信息收集 |
| `mcSparse/mcsparse/src/kernels/precond/mcsp_csrilu0.cpp:105-222` | 105-222 | 阈值分派、boost 空实现 |
| `mcSparse/mcsparse/src/kernels/precond/csric0_device.hpp:10-124` | 10-124 | CSR IC0 hash 内核、`intra_block_reduce`、lane0 break |
| `mcSparse/mcsparse/src/kernels/precond/csric0_device.hpp:127-238` | 127-238 | CSR IC0 bsearch 内核 |
| `mcSparse/mcsparse/src/kernels/precond/mcsp_csric0.cpp:114-163` | 114-163 | IC0 阈值分派与 zero_pivot 回写 |
| `mcSparse/mcsparse/src/kernels/precond/bsrilu0_device.hpp:9-288` | 9-288 | BSR ILU0 hash/bsearch 与 boost |
| `mcSparse/mcsparse/src/kernels/precond/mcsp_bsrilu0.cpp:12-244` | 12-244 | BSR ILU0 boost 配置与 solve 回写 |
| `mcSparse/mcsparse/src/kernels/precond/bsric0_device.hpp:10-338` | 10-338 | BSR IC0 hash/bsearch |
| `mcSparse/mcsparse/src/kernels/precond/mcsp_bsric0.cpp:118-198` | 118-198 | BSR IC0 solve 与 zero_pivot 回写 |
| `mcSparse/mcsparse/src/common/mcsp_hashtable_device.hpp:56-115` | 56-115 | 哈希函数、线性探测 `atomicCAS`、读取 |
| `mcSparse/mcsparse/src/kernels/conversion/mcsp_csr2csc.cpp:9-128` | 9-128 | csr2csc 缓冲/数值/符号路径 |
| `mcSparse/mcsparse/src/kernels/conversion/mcsp_csr2gebsr.cpp:13-191` | 13-191 | csr2gebsr 排序要求、nnz/scan/填块 |
| `mcSparse/mcsparse/src/kernels/conversion/dense2csx_device.hpp:40-124` | 40-124 | 32-lane 段、64-bit ballot、popc 前缀 |
| `mcSparse/mcsparse/src/kernels/conversion/mcsp_dense2csx.cpp:13-95` | 13-95 | dense2csx 行偏移 scan 与主核分派 |
| `mcSparse/mcsparse/src/kernels/conversion/mcsp_csr2ell.cpp:8-85` | 8-85 | csr2ell width 规约与主核 launch |
| `mcSparse/mcsparse/src/common/mcsp_internal_transpose_sparse.hpp:184-235` | 184-235 | 转置缓冲尺寸公式 |
| `mcSparse/mcsparse/src/common/mcsp_internal_transpose_sparse.hpp:424-515` | 424-515 | BSR 转置与 raw transpose |

## 未决问题与验证边界

1. **未编译、未上机**：本卡未在物理 C500/C550/C600-U 上编译或运行 mcSparse；所有阈值、SMEM 字节数、spin 行为均来自源码。`__MACA__` 下 `__shfl_up(sum,delta)` 的实际 lane 语义需用最小 kernel 实测。
2. **CSR/BSR solve 死锁**：依赖 `done_buffer` 自旋且无 level schedule。需构造 “活跃 block 数 < 依赖行数” 的矩阵（例如长链下三角 + 大行数）复现；若 C500 调度器按 blockIdx 顺序驻留，风险降低但并未从源码上消除。
3. **numeric zero pivot 的输出**：CSR SpSV 在 solve 内检测到 diag==0 时虽写 `atomicMin(zero_pivot,row+base)`，但核内仍会执行除法；host 在 kernel 后同步并回读 `zero_pivot` 才返回 ZERO_PIVOT。输出 y 是否含 Inf/NaN、下一次调用是否必然拒绝，需实机验证。
4. **CSR IC0 分歧**：`csric0_device.hpp` 中 lane0 发现 `diag==0` 时仅 lane0 `break`，其余 lane 仍进入 `intra_block_reduce<WARP_SIZE>` 的 `__syncthreads`。是否在 MACA 编译器/硬件上挂起或仅产生错误结果，尚未复现。
5. **CSR ILU0 zero_pivot/boost 缺口**：`mcspXcsrilu02_boostImpl` 空实现；solve 未把 `csrilu0_info->zero_pivot_lead` 回写到 `info->zero_pivot_lead`，而 `mcspXcsrilu02_zeroPivotImpl` 读取的是 mat info；`ZeroPivot` 是否始终返回 -1 需实机确认。BSRILU0 有 boost 与 zero_pivot 回写，二者语义不一致。
6. **格式转换**：`csr2csc` 局部 `idxType` 存字节大小在 int32 索引/大 nnz 下可能溢出；数值路径无最终 stream sync；`csr2gebsr` 仅支持 sorted CSR；`dense2csx` 依赖 MACA `__ballot` 64-bit 返回；`csr2ell` 的 `ell_width` 必须由调用方先运行 width API。均未在 C500 验证。
7. **通用 API 覆盖**：SpSM generic 路径仅 CSR/COO（且只支持 MACA_R_32F/R_64F/C_32F/C_64F 四种类型）；BSR SpSM 只覆盖 `bsrsm2` 路径；`ANALYSIS_POLICY_REUSE` 未实现；`solve_policy` 未参与调度。C550/C600-U 的 64 KiB SMEM/block 口径与 C500 是否一致需另行核实。
