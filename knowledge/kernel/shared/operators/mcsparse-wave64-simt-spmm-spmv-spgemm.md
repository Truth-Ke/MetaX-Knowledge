---
type: Operator
title: 'mcSparse wave-64 SIMT 稀疏算子：CSR/COO/ELL SpMV、SpMM 与分桶哈希 SpGEMM'
description: 'mcSparse@d4639412 的 MACA 实现审计：mcSparse/mcsparse/src/include/mcsp_config.h 在 __MACA__ 下把 WARP_SIZE 设为 64；CSR scalar/vector、ELL scalar/vector、COO flat carry-merge 的 SpMV 路由（阈值 avg_nnz>2、ell_k<WARP_SIZE/2）；CSR NN/NT/batched SpMM 的 1 行×8 列 CTA 几何与 warpReduceSum/共享内存树归约；SpGEMM 的 8 个 row_nnz/expand-size 桶、radix sort 分组与 32..8192 哈希表 SMEM；csr2ell 等格式转换；实证 mcSparse 是纯 SIMT wave-64（无 Tensor Core、无 2:4 稀疏 MMA）；status draft，无上机复测。'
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
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/include/mcsp_internal_device_kernels.hpp#L153-L197
  locator: mcsparse/src/include/mcsp_internal_device_kernels.hpp
  role: header
- key: mcsparse-cmake
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/CMakeLists.txt#L1-L33
  locator: mcsparse/CMakeLists.txt
  role: supporting
- key: mcsparse-spmv-csr-vector
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level2/spmv/csr_vector_device.hpp#L22-L79
  locator: mcsparse/src/kernels/level2/spmv/csr_vector_device.hpp
  role: implementation
- key: mcsparse-spmv-csr-scalar
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level2/spmv/csr_scalar_device.hpp#L19-L34
  locator: mcsparse/src/kernels/level2/spmv/csr_scalar_device.hpp
  role: implementation
- key: mcsparse-spmv-ell
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level2/spmv/ell_scalar_device.hpp#L22-L99
  locator: mcsparse/src/kernels/level2/spmv/ell_scalar_device.hpp
  role: implementation
- key: mcsparse-spmv-coo-flat
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level2/spmv/coo_flat_device.hpp#L9-L170
  locator: mcsparse/src/kernels/level2/spmv/coo_flat_device.hpp
  role: implementation
- key: mcsparse-spmv-host
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp#L21-L127
  locator: mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp
  role: implementation
- key: mcsparse-spmv-host-dispatch
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp#L161-L306
  locator: mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp
  role: implementation
- key: mcsparse-spmv-host-threshold
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp#L1025-L1075
  locator: mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp
  role: implementation
- key: mcsparse-spmm-device
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level3/spmm/csr_spmm_device.hpp#L10-L167
  locator: mcsparse/src/kernels/level3/spmm/csr_spmm_device.hpp
  role: implementation
- key: mcsparse-spmm-host
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level3/spmm/mcsp_spmm_gpu.cpp#L19-L80
  locator: mcsparse/src/kernels/level3/spmm/mcsp_spmm_gpu.cpp
  role: implementation
- key: mcsparse-spmm-blockell
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/level3/spmm/mcsp_spmm_gpu.cpp#L240-L307
  locator: mcsparse/src/kernels/level3/spmm/mcsp_spmm_gpu.cpp
  role: implementation
- key: mcsparse-spgemm-device
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp#L32-L178
  locator: mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp
  role: implementation
- key: mcsparse-spgemm-multirow
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp#L260-L330
  locator: mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp
  role: implementation
- key: mcsparse-spgemm-calc
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp#L374-L560
  locator: mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp
  role: implementation
- key: mcsparse-spgemm-host
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/extra/spgemm/mcsp_spgemm_origin_gpu.cpp#L146-L310
  locator: mcsparse/src/kernels/extra/spgemm/mcsp_spgemm_origin_gpu.cpp
  role: implementation
- key: mcsparse-conv-csr2ell
  snapshot: maca-deepdive-mcsparse-d4639412
  resource: https://github.com/MetaX-MACA/mcSparse/blob/d4639412981e3d889e30d12928443813f62a6667/mcsparse/src/kernels/conversion/csr2ell_device.hpp#L9-L58
  locator: mcsparse/src/kernels/conversion/csr2ell_device.hpp
  role: implementation
aliases:
- mcSparse wave 64
- WARP_SIZE 64 __MACA__
- mcspSpmvCsrVectorKernel
- mcspSpmvEllVectorKernel
- mcspSpmvCooBodyKernel carries merge
- mcspSpmmCsrNnKernel warpReduceSum
- mcspSpgemmNnzWarpRowAKernel hash 32
- SpGEMM 8 row_nnz buckets
- mcSparse 纯 SIMT 无 Tensor Core
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: csr-spmv-row-parallel
  operator: spmv
  match:
    format: csr
    layout: row-major
    dtype: fp32|fp64|fp16|bf16|complex
    index_dtype: int32|int64
    duplicate_indices: not_applicable
  pending:
  - determinism
  - index_base
  - short_row_lane_utilization
  boundary: y = alpha*A*x + beta*y；CSR row_ptr/col_idx/values 与 x/y 长度按 row_num/col_num 校验；trans 由 host working_format 处理；MACA 下 WARP_SIZE=64。
  semantics: CSR SpMV 按 avg_nnz=(nnz+row_num-1)/row_num 是否 >2 选 CSR vector（1 个 64-lane wave/行、SMEM 树归约、lane==0 写回）或 CSR scalar（1 线程/行顺序扫描）；显式 mcspSpmvCsrVectorTemplate 也可绕过阈值。
  fields:
    reference: y = alpha * A @ x + beta * y（CSR 行主序，非转置；转置由 host 切 CSC/转置后处理）
    formula: avg_nnz = (nnz + row_num - 1) / row_num
  evidence:
  - mcsparse-spmv-host-dispatch
  - mcsparse-spmv-csr-vector
  - mcsparse-spmv-csr-scalar
  - mcsparse-spmv-host-threshold
- id: csr-spmm-warp-tile
  operator: spmm
  match:
    format: csr
    layout: row-major-A
    dtype: fp32|fp64|fp16|bf16|complex|int8
    index_dtype: int32|int64
    duplicate_indices: not_applicable
  pending:
  - determinism
  - beta_nonzero_inplace
  - orderB_orderC
  boundary: A 为 CSR（非转置），B 行/列由 orderB/trans_B 与 ldb 决定，C 由 orderC/ldc 决定；BLOCK_SIZE=512 时每 CTA 处理 1 行 × 8 列（每列 1 个 64-lane wave），grid 向 32 取整。
  semantics: 每个 (row,col) 输出由一个 64-lane wave 分摊行内 nonzeros（j=row_start+lane; j<row_end; j+=64），NN 用 warpReduceSum<64> 的 __shfl_up 前缀和并由 lane==63 写回；NT 用动态 SMEM vals[blockDim.x] 树归约（跳过 __syncwarp）由 lane==0 写回；batched 版增加 blockIdx.z。
  fields:
    reference: C[row,col] = beta*C[row,col] + alpha * Σ_{j∈row} A[row,j]*B[j,col]
  evidence:
  - mcsparse-spmm-device
  - mcsparse-spmm-host
  - mcsparse-device-kernels
variants: []
claims:
- id: wave64-simt-contract
  kind: code
  section: 核心结论与范围
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcsparse-config
  - mcsparse-device-kernels
  - mcsparse-cmake
  note: mcSparse/mcsparse/src/include/mcsp_config.h:4-8 在 defined(__MACA__) 时定义 WARP_SIZE 64，否则 32；所有 kernel 的 row=tid/WARP_SIZE、col_inner=tid/WARP_SIZE、lane=tid&(WARP_SIZE-1) 几何随之变为 8 waves/512-thread CTA。warpReduceSum<blockSize> 在 MACA 分支改用 __shfl_up(sum,1/2/4/8/16/32) 并去掉每步 __syncwarp()（非 MACA 用 __shfl_up_sync + __syncwarp）；源码中也没有任何 mma/wmma/tensor-core/2:4 稀疏指令引用，mcSparse 是纯 SIMT + shuffle/SMEM 树实现。
- id: spmv-regime-table
  kind: code
  section: Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcsparse-spmv-host
  - mcsparse-spmv-host-dispatch
  - mcsparse-spmv-host-threshold
  - mcsparse-spmv-csr-vector
  - mcsparse-spmv-csr-scalar
  - mcsparse-spmv-ell
  - mcsparse-spmv-coo-flat
  note: CSR SpMV host 阈值 kRowAverageElementNumThreshold=2（avg_nnz>2 走 vector，否则 scalar）；ELL 由 ell_k<WARP_SIZE/2（MACA=32）选 scalar，否则 vector；MACA 下 nElem 统一由 1024 降为 512（CSR scalar/vector、ELL）。COO flat 采用 2009 carry-merge：COO_BLOCK_SIZE=512（MACA，非 MACA 1024）、interval_len=16*WARP_SIZE（MACA=1024）、stage 为 scaling → body(每 warp 一段 nnz) → carries reduce(grid 1) → tail(grid 1)，需要行主序 COO。
- id: spmm-launch-geometry
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcsparse-spmm-device
  - mcsparse-spmm-host
  - mcsparse-spmm-blockell
  - mcsparse-device-kernels
  note: mcspCsrSpmmTemplate 默认 BLOCK_SIZE=512、nElem=512、gElem=nElem/WARP_SIZE=8、b_round=32；nblock_x=ceil(m/32)*32，nblock_y=ceil(n/8) 再向 32 取整，grid 为 2D；launch 后 host 调 mcStreamSynchronize。NN 路径每列用 warpReduceSum<WARP_SIZE> 的 shfl_up 前缀和，lane==WARP_SIZE-1 写出；NT 与 batched 路径用动态 SMEM 树（for i=WARP_SIZE>>1..1，MACA 跳过 __syncwarp）。BLOCK ELL SpMM 用 16x16 线程块绑定 (n,m) 块（BLOCKELL_SIZE=16）。
- id: spgemm-bucket-hash
  kind: code
  section: Shape-Regime 切换表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcsparse-spgemm-device
  - mcsparse-spgemm-multirow
  - mcsparse-spgemm-calc
  - mcsparse-spgemm-host
  note: SpGEMM 两阶段（符号 row_nnz + 数值 calc），行先按 row_nnz 分 8 桶（<=16/32/256/512/1024/2048/4096/>4096）或用 expand-size 分桶（<=32/64/512/1024/2048/4096/8192/>8192），以 radix_sort_pairs_range8 聚组并读回 h_group_size；小桶用 mcspSpgemmNnzWarpRowAKernel（HASH_SIZE 32/64，512 线程、g_elem=8，SMEM=g_elem*HASH_SIZE*4 B），中桶用 BlockRowA（BLOCK 256/512，HASH 512..8192，SMEM=HASH*4 B），最大桶用 MultiRowA（BLOCK 512、CHUNK_SIZE 2048、静态 shared table/table_bak/val_table/thread_nnz）；calc 阶段对应 WarpRow/BlockRow/MultiRow 做哈希累加 + radix 排序列索引。
- id: conversion-and-smem-budget
  kind: code
  section: 硬件约束方程与单轮迭代时序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcsparse-conv-csr2ell
  - mcsparse-spmv-coo-flat
  - mcsparse-config
  - mcsparse-spmv-csr-vector
  - mcsparse-spmm-device
  - mcsparse-spgemm-multirow
  note: csr2ell 先用 mcspCsr2EllWidthKernel<BLOCK_SIZE,LOOP_CNT> 对每行 nnz 做块级 max 归约得到 ell_k，再用 warp-per-row 的 mcspCsr2EllKernel 以 ell_idx=i*m+row 填充（越界写 val=0、col=-1 哨兵）。SMEM 方程：COO body smem1=512*3/2*sizeof(idxType)+smem2=512*sizeof(computeType)（int32/float 合计 5120 B）；CSR/ELL vector 动态 SMEM=nElem*sizeof(computeType)=512*4=2048 B（fp32）；SpMM NT/Batched 动态 SMEM=BLOCK_SIZE*sizeof(valType)=2048 B（fp32）；SpGEMM warp-row 为 8*HASH*4 B（HASH 32→1024 B、64→2048 B），block-row 为 HASH*4 B（512→2048 B … 8192→32768 B），multi-row 静态 shared=2*CHUNK_SIZE*2 + CHUNK_SIZE*sizeof(smType) + BLOCK_SIZE*4（CHUNK=2048 时 float 约 18,432 B）。
---

# mcSparse wave-64 SIMT 稀疏算子

## 核心结论与范围

- 固定快照 `mcSparse@d4639412` 是独立稀疏库（CSR/COO/BSR/ELL 的 level1/2/3、格式转换、预条件、重排与 extra SpGEMM/CsrGeAM），通过 `cmake/compile_maca.cmake` 的 `add_subdirectory(mcsparse)` 进入 MACA 构建（`mcSparse/mcsparse/CMakeLists.txt:23-33`）。本卡聚焦 `mcsparse/src/kernels/` 的 SpMV/SpMM/SpGEMM 与格式转换。
- 全库是**纯 SIMT** 实现：源码里没有 `mma`/`wmma`/`tensor core`/`2:4`/`mctlass`/CUTLASS 引用；所有计算靠线程级 FMA、warp shuffle、共享内存树归约与 SMEM 哈希表完成。不要把“稀疏”自动等同于 2:4 稀疏 Tensor Core——MACA 仓内没有这类指令路径（对照 [mctlass-maca-cp-async-swizzle-and-epilogue](../optimizations/mctlass-maca-cp-async-swizzle-and-epilogue.md) 中 `#if 0` 关闭的稀疏 MMA）。
- 唯一的“架构开关”是 `mcSparse/mcsparse/src/include/mcsp_config.h` 的 `#if defined(__MACA__) #define WARP_SIZE 64`（`mcSparse/mcsparse/src/include/mcsp_config.h:4-8`）。它同时改变行列映射（512 线程 = 8 waves 而非 16）、归约步数（`warpReduceSum` 含 `blockSize>=64` 的 `__shfl_up(...,32)` 步）、以及完全省略 `__syncwarp()` 的代码路径。
- 与既有卡关系：C500 wave=64 与资源见 [c500](../../../metax/hardware/guides/c500.md)；wave 假设陷阱见 [warp-lane-assumption](../runbooks/warp-lane-assumption.md) 与 [wave64-partial-mask](../runbooks/wave64-partial-mask.md)；较宽的扫描/前缀卡见 [maca-scan-prefix-and-linear-attention-pipelines](../optimizations/maca-scan-prefix-and-linear-attention-pipelines.md)。
- 范围边界：下文阈值、launch 几何与 SMEM 字节均为固定 HEAD 静态阅读；没有在 C500/C550/C600U 上跑稀疏单测或做性能测量；不声称任何加速比。

## Shape-Regime 切换表

### SpMV：格式/稀疏度 → kernel 路由

| 输入格式与条件 | 选中 kernel | 线程/归约几何（MACA） | 判据与出处 |
|---|---|---|---|
| CSR，`avg_nnz=(nnz+row_num-1)/row_num > 2` | `mcspSpmvCsrVectorKernel`（及 mixed real/complex、low-precision complex） | `nElem=512`、`gElem=8` 行/block；`row=tid/64`、`lane=tid&63`；每行循环 `j=row_start+lane; j<row_end; j+=64`，结果写动态 SMEM `vals[threadIdx.x]` 做 `i=32→16→…→1` 树归约（MACA 跳过 `__syncwarp()`），`lane==0` 写 `y[row]` | `kRowAverageElementNumThreshold=2`（`mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:21`、`mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:1025-1075`）；kernel `mcSparse/mcsparse/src/kernels/level2/spmv/csr_vector_device.hpp:22-79`；host `mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:204-260` |
| CSR，`avg_nnz <= 2` | `mcspSpmvCsrScalarKernel` | 1 线程/行，顺序 `for j=row_start..row_end`；`nElem=512`（非 MACA 1024） | `mcSparse/mcsparse/src/kernels/level2/spmv/csr_scalar_device.hpp:19-34`；host `mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:161-200` |
| ELL，`ell_k < WARP_SIZE/2`（MACA=32） | `mcspSpmvEllScalarKernel` | 1 线程/行，循环 `j<ell_k`，`ell_idx=j*row_num+ix`，`col==-1` 跳过填充槽 | `mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:290-305`；`mcSparse/mcsparse/src/kernels/level2/spmv/ell_scalar_device.hpp:22-40` |
| ELL，`ell_k >= 32` | `mcspSpmvEllVectorKernel<512>` | `row=blockIdx.x*64+lane`，按 `group=threadIdx.x/64` 分摊列块（步长 `group_num*row_num`，`group_num=8`），块级 SMEM 树归约（`i=256→…≥64` 每步 `__syncthreads`），`output_id=group+group_num*lane` 写回 | host `mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:290-305`；kernel `mcSparse/mcsparse/src/kernels/level2/spmv/ell_scalar_device.hpp:57-99` |
| COO（需 row-major 顺序） | `mcspSpmvCooBodyKernel` + `mcspSpmvCooCarriesReduceKernel` + `mcspSpmvCooTailKernel`（前后各有 scaling/tail），共 3–4 次 launch | `thread_per_block=512`（非 MACA 1024）、`n_per_thread=16`、`interval_len=16*WARP_SIZE`（MACA=1024）、`n_warp=n_block*512/64`；每个 warp 扫一段 nnz，在 SMEM `rows_inner`/`vals` 内合并相邻行，跨 warp 换行时写 `carries_rows/carries` 由单 block reduce 合并，不满一整块的尾部用单 block tail kernel | host `mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:23-127`；kernel `mcSparse/mcsparse/src/kernels/level2/spmv/coo_flat_device.hpp:9-170` |

- 所有 SpMV 入口都检查 `descr` 为 GENERAL/FULL/NON_UNIT（ELL 还要求 zero index base），`nnz==0` 或 `alpha==0 && beta==1` 直接返回（`mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:278-288`、`mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:40-49`）；COO 每次调用若未命中 buffer pool 会 `mcMalloc` 临时 `carries_rows/carries`（`mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:69-76`），是 host 侧隐式分配点。
- 显式入口 `mcspScsrSpmv` 等走阈值选择（`mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:1025-1075`）；`mcspCsrmvImpl` 直接走 `mcspSpmvCsrVectorTemplate` 绕过阈值（`mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:946-953`）。CSC 输入由 host 交换 rows/cols 并翻转 trans 后按 CSR 处理（`mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:734-740`）。

### SpGEMM：两阶段 + 8 桶 + 哈希规模

| 阶段 | 桶（row_nnz 或 expand size） | 选中 kernel 与参数（MACA 下 `g_elem=512/64=8`） | SMEM |
|---|---|---|---|
| 符号（行 nnz 版） | `<=16` | `mcspSpgemmNnzWarpRowAKernel<HASH=32>`（n_elem=512，每 block 8 行） | `8*32*4 = 1024 B` |
| 符号 | `<=32` | `WarpRowA<HASH=64>` | `2048 B` |
| 符号 | `<=256 / <=512 / <=1024 / <=2048 / <=4096` | `BlockRowA<BLOCK,HASH>`：`256/512`、`256/1024`、`256/2048`、`512/4096`、`512/8192`（每 block 1 行） | `HASH*4 B`：2048 / 4096 / 8192 / 16384 / 32768 B |
| 符号 | `>4096` | `NnzMultiRowAKernel<BLOCK=512, CHUNK_SIZE=2048>`（按列块 CHUNK 扫描，表用 `short table[CHUNK_SIZE]` + `thread_nnz[BLOCK_SIZE]`） | `table` 4 KiB + `thread_nnz` 2 KiB |
| 数值（expand-size 版） | `<=32 / <=64` | `CalcWarpRowA<BLOCK=128/256, HASH=16/32>`（每 warp 一行，含 `idx+val+2×short radix` SMEM） | `g_elem*HASH*(sizeof(idx)+sizeof(val)+2*sizeof(short))` |
| 数值 | 中桶 / `>8192` | `CalcBlockRowA` / `CalcMultiRowA<BLOCK=512, CHUNK_SIZE=2048>` | `2*CHUNK_SIZE*2 + CHUNK_SIZE*sizeof(smType) + BLOCK_SIZE*4`（float 约 18,432 B） |

- 桶定义在设备端：`mcspSpgemmNnzSizeGroupKernel` 按 row_nnz 分 8 档（`mcSparse/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp:32-56`）；`mcspSpgemmExpandSizeKernel` 按 `Σ row_nnz_B + row_nnz_C` 分 8 档（`mcSparse/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp:58-113`）。host 先做 `mcspSpgemmNnzSizeGroup`/`mcspSpgemmExpandSize` → `mcprim::radix_sort_pairs_range8` 把同桶聚到一起 → `mcspSpgemmGroupOffset` 得到 `group_offset[9]/group_size[8]`，再按 `h_group_size[i]>0` 逐桶 launch 并在末尾 `mcStreamSynchronize` 读回结果（`mcSparse/mcsparse/src/kernels/extra/spgemm/mcsp_spgemm_origin_gpu.cpp:146-310`）。
- 哈希插入统一用 `mcspInsertHashTableKey<HASH_SIZE, 79>` / `mcspInsertHashTablePairs<HASH_SIZE, 79, ...>`；warp 内 `row_nnz` 归约在非 MACA 用 `__shfl_xor_sync(UINT32_BIT_MASK, row_nnz, i)`，MACA 用 `__shfl_xor(row_nnz, i)`（`mcSparse/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp:116-178`）；数值 kernel 在哈希表后做 SMEM 基数排序（`stride=1..<HASH_SIZE*2` 的前缀计数与 `stride=HASH_SIZE..1` 的回填）以输出有序列索引（`mcSparse/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp:374-560`）。
- 复用/原始/generic 变体（`mcSparse/mcsparse/src/kernels/extra/spgemm/mcsp_spgemm_reuse_gpu.cpp`、`mcSparse/mcsparse/src/kernels/extra/spgemm/mcsp_spgemm_raw_gpu.cpp`、`mcSparse/mcsparse/src/kernels/extra/spgemm/mcsp_spgemm_generic_gpu.cpp`）共用 `mcSparse/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp` 的 device kernel；本卡只审计共享 kernel 与 origin host 主路径。

## 硬件约束方程与单轮迭代时序

### SMEM 字节方程（显式）

- **COO SpMV body**（`mcSparse/mcsparse/src/kernels/level2/spmv/coo_flat_device.hpp:69-72`）：`smem1 = COO_BLOCK_SIZE * 3/2 * sizeof(idxType)`、`smem2 = COO_BLOCK_SIZE * sizeof(computeType)`。MACA（512 线程、int32/fp32）= `512*1.5*4 + 512*4 = 3,072 + 2,048 = 5,120 B`；非 MACA（1024 线程）= `6,144 + 4,096 = 10,240 B`。`inner_idx = WARP_SIZE/2*(threadIdx.x/WARP_SIZE+1)+threadIdx.x` 使相邻 warp 的共享行/值槽错开半个 warp。
- **CSR vector SpMV**（`mcSparse/mcsparse/src/kernels/level2/spmv/csr_vector_device.hpp:27-28`、host 242-253）：动态 SMEM = `nElem * sizeof(computeType)` = `512*4 = 2,048 B`（fp32）或 `512*8 = 4,096 B`（fp64）；低精度复数/混合路径用 `nElem*compute_type_size`。
- **ELL vector SpMV**（`mcSparse/mcsparse/src/kernels/level2/spmv/ell_scalar_device.hpp:61-62`）：动态 SMEM = `BLOCK_SIZE*sizeof(valType)` = 2,048 B（fp32）。
- **CSR SpMM NT/Batched**（`mcSparse/mcsparse/src/kernels/level3/spmm/csr_spmm_device.hpp:47-48`、`:97-98`、`:177-178`）：动态 SMEM = `BLOCK_SIZE*sizeof(valType)`（512×4=2,048 B fp32；512×2=1,024 B fp16/bf16）。NN 路径无 SMEM（仅寄存器 + shuffle）。
- **SpGEMM**：见上表；warp-row 用 `g_elem*HASH_SIZE*sizeof(idxType)`（1024/2048 B），block-row 用 `HASH_SIZE*sizeof(idxType)`（2–32 KiB），multi-row 用静态 `volatile __shared__ short table[2048]` + `table_bak[2048]` + `val_table[2048]` + `thread_nnz[512]`（`mcSparse/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp:260-275`、`mcSparse/mcsparse/src/kernels/extra/spgemm/mcsp_spgemm_origin_gpu.cpp:283-294`）。按 float smType 计 = 4,096+4,096+8,192+2,048 = **18,432 B**；half smType = 14,336 B。

### 单轮/单阶段时序（ASCII）

**CSR vector SpMV（每行 1 wave，MACA 64 lanes）**
```
tid = blockIdx.x*512 + threadIdx.x; row = tid/64; lane = tid&63
  ├─ load row_start,row_end (csr_row_ptr[row], [row+1])
  ├─ vals[threadIdx.x]=0
  ├─ for j=row_start+lane; j<row_end; j+=64 : vals += A[j]*x[col[j]]   (Slot3 load + Slot2 FMA)
  ├─ tree: i=32,16,8,4,2,1: (MACA: no __syncwarp) if(lane<i) vals += vals[i]
  └─ lane==0: y[row] = beta*y[row] + alpha*vals[0]   (lazy/fast conversion for fp16/bf16/int8 tensor paths)
```

**SpMM CSR NN（每 CTA 1 行 × 8 列 = 8 waves）**
```
grid=(round_up_x(m,32), round_up_y(ceil(n/8),32)); block=512
row_id=blockIdx.x; col_id=blockIdx.y*8 + threadIdx.x/64; lane=threadIdx.x&63
  ├─ tmp=0; for j=row_start+lane; j<row_end; j+=64:
  │     tmp += csr_vals[j] * B[col_id*ldb + (csr_cols[j]-base)]
  ├─ tmp = warpReduceSum<64>(tmp)      // __shfl_up 1,2,4,8,16,32 (prefix at lane 63)
  └─ lane==63: C[col_id + row_id*ldc] = beta*C + alpha*tmp
```

**SpMM CSR NT（另有 SMEM 树）**
```
vals[threadIdx.x]=0; for j=row_start+lane; j<row_end; j+=64:
    vals[threadIdx.x] += csr_vals[j]*B[(csr_cols[j]-base)*ldb + col_id]
tree: for i=32..1: (MACA no __syncwarp) if(lane<i) vals[idx]+=vals[idx+i]
lane==0: C[...] = beta*C + alpha*vals[idx]
```

**COO flat SpMV（carry-merge）**
```
stage1 scaling: y[row] *= beta (grid=ceil(row_num/512), block=512)
stage2 body: n_block = floor(nnz/(16*512)) blocks; 512 threads/block
   每个 warp 负责 interval_len=1024 个 nnz；lane 交错步进 64
   同行相邻 lane 合并；换行把上一行部分和写 y += val；行尾写入 carries_rows/carries
stage3 carries reduce: grid=1, block=512; 合并 n_warp 个跨 warp carry 到 y
stage4 tail: grid=1, block=512; 处理 nnz % (16*512) 的剩余非零元
```

- **数值语义与确定性**：CSR scalar 每行顺序累加（固定顺序）；CSR vector 行内按 `lane` 分块后按固定 `i` 序列树归约，顺序固定但可能与 scalar 结果差 ulp（加法结合律不同）；SpMM NN 的 `shfl_up` 前缀和只在 `lane==63` 取总和，顺序固定；SpMM NT 用 SMEM 树顺序固定；SpGEMM 每行哈希插入哈希表、排序后按列输出，float 累加顺序由 `j` 遍历顺序决定（MultiRow 按 CHUNK 分块，跨 CHUNK 顺序固定）。所有路径都不依赖 atomic 顺序（SpMV/SpMM 无 atomicAdd；SpGEMM 符号/数值也按行分派）。
- **占用与尾效应**：512 线程/block 在 C500 每 AP 2048 线程下最多 4 个 resident block（64 threads/wave × 8 waves = 512 threads = 1/4 AP 线程额度）；SpMV CSR vector 每 block 覆盖 8 行（`gElem=8`），当 `row_num < 8` 或每行 avg_nnz 远小于 64 时大量 lane 空闲；SpMM NN grid 的 x/y 都向 32 取整（`b_round=32`），小 m/n 时产生空 block，换来实现上对齐到 32-block 尾差。
- **host 同步与临时分配（陷阱）**：SpMM host 在每次 launch 后调用 `mcStreamSynchronize(stream)`（`mcSparse/mcsparse/src/kernels/level3/spmm/mcsp_spmm_gpu.cpp:75`、`mcSparse/mcsparse/src/kernels/level3/spmm/mcsp_spmm_gpu.cpp:304`），阻塞流水；CSR SpMM 在 `trans_B==TRANSPOSE` 时先 `mcMalloc` + `mcMemsetAsync` + dense transpose 再同步（`:53-64`）；COO 若池不可用也会 `mcMalloc`/`mcFree` 临时 carry（`mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:69-76`、`:120-124`）。这些是 host 延迟来源，不是设备并行度问题。

## 契约与变体核对

- 契约 `csr-spmv-row-parallel`：`y = alpha*A*x + beta*y`，CSR 行主序，非转置；CSC/转置由 host 交换 rows/cols 与翻转 trans 处理；精度与索引 base 由 `descr` 校验（要求 GENERAL/FULL/NON_UNIT、zero base；ELL 强制 zero base）。待确认项：determinism、index_base（非零 base 在部分 kernel 通过 `-idx_base` 支持、ELL 拒绝）、短行 lane 利用率。
- 契约 `csr-spmm-warp-tile`：A 固定 CSR 非转置；B 的 order/trans 与 C 的 order 由 host 参数决定，legacy `trans_B==TRANSPOSE` 走额外 dense transpose 缓冲；待确认项：determinism、beta 非零 in-place、orderB/orderC 组合覆盖。
- 变体：`variants: []`——本卡不登记可调参数变体；host 模板实例（dtype×index×layout×compute type）与桶对应关系已在 Shape-Regime 表列出，不属于已测加速变体。
- 实现边界：库内同时存在 `level2/bsrmv`、`level2/spmv`、`level3/bsrmm`、`level3/spmm`、`level3/spsm`、`extra/spgemm`、`extra/csrgeam` 与 `precond`/`conversion`/`reordering`（`mcSparse/mcsparse/CMakeLists.txt:1-21`）；本卡只深挖 SpMV/SpMM/SpGEMM 与 csr2ell。BSR/预条件/重排仅按目录证据记录，未逐 kernel 审计。

## Trick 五问速记

| Trick | 省什么 | 代价 | 适用与反例 |
|---|---|---|---|
| `__MACA__` 下 `WARP_SIZE=64` + 去掉 `__syncwarp()` | 一套代码匹配 64-lane wave；省每步 warp sync 指令 | 所有几何（512/64=8 行/列）与阈值（ELL 32）随之变化；`__shfl_up` 依赖硬件 wave 内显式执行序 | 适用于全部 mcSparse kernel；移植到 32-lane 目标需恢复 `WARP_SIZE=32` 与 sync；不要在外部按 32 核对 SMEM `vals[idx+i]` 下标 |
| CSR SpMV 阈值 `avg_nnz > 2` + ELL `ell_k < WARP_SIZE/2` | 短行 scalar（无归约开销、无空洞 lane）；长行 vector 摊行内并行 | 阈值固定 2 与 32；短行 vector 或长行 scalar 都会退化；CSR vector 每行需 1 wave（8 行/block） | 适用于 CSR/ELL 显式入口；显式 `mcspSpmvCsrVectorTemplate` 绕过阈值；均匀短行用 ELL scalar/vector 更合适，但 ELL 仅 zero base |
| COO flat carry-merge（512 线程、interval=1024） | 无需 CSR 转换即可按 nnz 均匀分工，跨 warp 行边界只在 carries 阶段处理 | 4 次 launch（含两次单 block 归约/tail）、需要 row-major COO、临时缓冲管理 | 适用于 row-major COO 且行很长；行很短或乱序 COO 需先 coosort/coo2csr，否则 body 内行合并收益低 |
| SpMM NN `warpReduceSum<64>`（`__shfl_up` 前缀和） | 无 SMEM、无 `__syncthreads`，1 行×8 列/CTA | 仅 lane==63 得到总和并写出；`warpReduceSum` 是前缀和而非全规约，用错 `lane==0` 会得到单 lane 部分和 | 适用于 NN 行主序 B；NT 需要不同 B 访问模式，改用 SMEM 树（`vals[idx]`）并 `lane==0` 写出；batched 同 NT 树 |
| SpGEMM 8 桶 + 哈希表（32..8192）+ SMEM radix 排序 | 小行用 warp-level 哈希（高并行/低 SMEM），大行用 block/multi-row 防溢出；排序后列索引有序 | 符号阶段需 `mcStreamSynchronize` 把 8 桶大小读回 host；桶边界硬编码；哈希冲突依赖 `HASH_MAGIC_NULL_VAL` 哨兵 | 适用于常规 CSR×CSR；极端超宽行（>8192 且 CHUNK 扫不动）或极小 nnz 网格会低效；不要把 SpGEMM 哈希表当有序 map |

## 源码证据（固定 HEAD）

| 仓库 @ SHA | 文件与行号 | 证明内容 |
|---|---|---|
| mcSparse `d4639412981e3d889e30d12928443813f62a6667` | `mcSparse/mcsparse/src/include/mcsp_config.h:1-17` | `__MACA__` → `WARP_SIZE 64`；`ALIGNED_SIZE 128`、`MIN_BUFFER_SIZE 128` |
| 同上 | `mcSparse/mcsparse/src/include/mcsp_internal_device_kernels.hpp:153-197` | `warpReduceSum`：非 MACA `__shfl_up_sync + __syncwarp`；MACA `__shfl_up`（含 blockSize>=64 步） |
| 同上 | `mcSparse/mcsparse/src/kernels/level2/spmv/csr_vector_device.hpp:22-79` | CSR vector SpMV：row/lane 映射、动态 SMEM `vals`、树归约、`lane==0` 写回 |
| 同上 | `mcSparse/mcsparse/src/kernels/level2/spmv/csr_scalar_device.hpp:19-34` | CSR scalar SpMV：1 线程/行顺序扫描 |
| 同上 | `mcSparse/mcsparse/src/kernels/level2/spmv/ell_scalar_device.hpp:22-99` | ELL scalar/vector kernel、哨兵 -1、块级 SMEM 归约 |
| 同上 | `mcSparse/mcsparse/src/kernels/level2/spmv/coo_flat_device.hpp:9-170` | `COO_BLOCK_SIZE` 512/1024；COO body SMEM 布局与 carry-merge |
| 同上 | `mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:21-127` | `kRowAverageElementNumThreshold=2`；COO flat host 3–4 阶段 launch |
| 同上 | `mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:161-306` | CSR scalar/vector `nElem=512`、`gElem=8`、动态 SMEM；ELL 自适应阈值 |
| 同上 | `mcSparse/mcsparse/src/kernels/level2/spmv/mcsp_spmv_gpu.cpp:1025-1075` | `mcspScsrSpmv` 等按 avg_nnz 阈值分派 |
| 同上 | `mcSparse/mcsparse/src/kernels/level3/spmm/csr_spmm_device.hpp:10-167` | SpMM CSR NN/NT/batched 与低精度复数：wave 几何、warpReduceSum、SMEM 树 |
| 同上 | `mcSparse/mcsparse/src/kernels/level3/spmm/mcsp_spmm_gpu.cpp:19-80` | `BLOCK_SIZE=512`、`gElem=8`、grid 取整到 32、launch 后同步 |
| 同上 | `mcSparse/mcsparse/src/kernels/level3/spmm/mcsp_spmm_gpu.cpp:240-307` | `BLOCKELL_SIZE=16` 的 block-ELL SpMM 网格 |
| 同上 | `mcSparse/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp:32-178` | 8 桶 row_nnz/expand 大小；warp-row/block-row NNZ 哈希 kernel；MACA `__shfl_xor` |
| 同上 | `mcSparse/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp:260-330` | multi-row NNZ kernel（`short table[CHUNK_SIZE]` + `thread_nnz[BLOCK_SIZE]`） |
| 同上 | `mcSparse/mcsparse/src/kernels/extra/spgemm/csr_spgemm_device.hpp:374-560` | calc warp-row 哈希 + SMEM radix 排序输出 |
| 同上 | `mcSparse/mcsparse/src/kernels/extra/spgemm/mcsp_spgemm_origin_gpu.cpp:146-310` | radix sort 分桶、`group_offset[9]/group_size[8]`、各桶 HASH/BLOCK/CHUNK 与 launch |
| 同上 | `mcSparse/mcsparse/src/kernels/conversion/csr2ell_device.hpp:9-58` | `mcspCsr2EllWidthKernel` 块级 max；`mcspCsr2EllKernel` warp-per-row 填充与 -1 哨兵 |
| 同上 | `mcSparse/mcsparse/CMakeLists.txt:1-33` | 全部 kernel 子目录与 MACA 链接配置 |

## 未决问题与验证边界

- 未上机验证：`warpReduceSum` 的 `__shfl_up` 前缀和在 64-lane 物理 wave 上的精确 lane 分布（代码声称总和在最后一 lane）需在 C500/C550/C600U 跑 N=1 行测试确认；C600U 的 wave 宽度与 AP 数未在本卡实测。
- `mcStreamSynchronize`（SpMM host 与 SpGEMM 符号阶段）会串行化调用流；与 Graph/多流重叠使用时需改异步方案，但本快照未提供异步版本。
- 边界与回退：SpMV/SpMM 的 `descr` 要求 GENERAL/FULL/NON_UNIT；ELL 额外拒绝非零 base；CSR SpMM host 拒绝 `trans_A != NON_TRANSPOSE`；SpGEMM 依赖 `mcprim::radix_sort_pairs_range8` 与 buffer 大小计算，本卡未审计 bufferSizeImpl 的完整字节覆盖。
- 性能声明：没有本快照 benchmark/实测数据；不做任何“比 32-lane 快 X”或跨格式性能外推。稀疏度极低时 scalar 可能优于 vector，仅由阈值 2 粗略划分。
- 2:4/硬件稀疏：全库 grep 无 mma/wmma/tensor core/2:4 命中；若未来引入 Tensor Core 稀疏 MMA，需重新评估本卡全部几何与契约。
