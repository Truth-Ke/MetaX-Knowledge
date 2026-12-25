---
type: Guide
title: 'gpuBenchmark 计算与算子内核审计：FFT1D_512、gemmEx/testBlas、cyclic matrixMulti 与 Op attention/cooling/cross/layout/zeropoint'
description: '固定源码 gpuBenchmark@c036397f 的 Compute/Op 用例深读：common.mk 的 CC=cucc/METAX_GPU_ARCH 与 64-lane 假设；FFT1D_512 的 64-thread/block、8 元素/线程、8×8×9 shared 与 66/72 stride 转置，以及 forward+inverse 时间双计导致 GB/s 减半；gemmEx 的列主序换参、fp16 ComputeType=16F 与 goldenfC 未初始化比较 bug；testBlas 的 config 12 字段读取、isSB/verify/ldc 边界与 TIME(us) 量纲；matrixMulti-f32 实为循环相关的非 GEMM 计算；attention 无 max 减法/单 float atomicAdd/d_query 泄漏；cooling T<0 NaN 盲检；cross/layout 流量与 AoS 非合并访存；zeropoint 单边 scale 校验与流量低估；status draft，仅源码核验、未上机。'
tags:
- task.lookup
- task.validation
- task.optimization
- topic.performance
- topic.operators
- topic.hardware
- topic.tooling
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: gpubench-common-mk
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/common.mk#L6-L28
  locator: benchmarks/common.mk
  role: constraint
- key: gpubench-fft-kernel
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/fft/fft1D_512.h#L1-L65
  locator: benchmarks/Compute/fft/fft1D_512.h
  role: implementation
- key: gpubench-fft-ifft
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/fft/ifft1D_512.h#L1-L67
  locator: benchmarks/Compute/fft/ifft1D_512.h
  role: implementation
- key: gpubench-fft-main
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/fft/main.cu#L125-L215
  locator: benchmarks/Compute/fft/main.cu
  role: implementation
- key: gpubench-gemmex
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/gemmEx/main.cu#L27-L295
  locator: benchmarks/Compute/gemmEx/main.cu
  role: implementation
- key: gpubench-gemmex-utils
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/gemmEx/utils.h#L7-L66
  locator: benchmarks/Compute/gemmEx/utils.h
  role: implementation
- key: gpubench-testblas
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/testBlas/testBlas.cu#L33-L686
  locator: benchmarks/Compute/testBlas/testBlas.cu
  role: implementation
- key: gpubench-testblas-config
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/testBlas/config.txt#L1-L5
  locator: benchmarks/Compute/testBlas/config.txt
  role: reference
- key: gpubench-matrixmulti
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Compute/matrixMulti-f32/main.cu#L13-L145
  locator: benchmarks/Compute/matrixMulti-f32/main.cu
  role: implementation
- key: gpubench-attention
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Op/attention/main.cu#L10-L195
  locator: benchmarks/Op/attention/main.cu
  role: example
- key: gpubench-cooling
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Op/cooling/main.cu#L12-L209
  locator: benchmarks/Op/cooling/main.cu
  role: example
- key: gpubench-cross
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Op/cross/main.cu#L16-L212
  locator: benchmarks/Op/cross/main.cu
  role: example
- key: gpubench-layout
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Op/layout/main.cu#L34-L160
  locator: benchmarks/Op/layout/main.cu
  role: example
- key: gpubench-zeropoint
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Op/zeropoint/main.cu#L12-L174
  locator: benchmarks/Op/zeropoint/main.cu
  role: example
- key: gpubench-zeropoint-ref
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Op/zeropoint/reference.h#L1-L63
  locator: benchmarks/Op/zeropoint/reference.h
  role: implementation
- key: gpubench-mem-full
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Memory/global_load_full_block/main.cu#L12-L79
  locator: benchmarks/Memory/global_load_full_block/main.cu
  role: example
- key: gpubench-mem-single
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Memory/global_load_single_block/main.cu#L11-L76
  locator: benchmarks/Memory/global_load_single_block/main.cu
  role: example
- key: gpubench-thrust
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/benchmarks/Algorithm/thrust_reduce/main.cu#L12-L91
  locator: benchmarks/Algorithm/thrust_reduce/main.cu
  role: example
- key: gpubench-timer
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/utils/gpu_timer.h#L44-L78
  locator: utils/gpu_timer.h
  role: implementation
- key: gpubench-devicequery
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/utils/cudaDeviceQuery.h#L9-L91
  locator: utils/cudaDeviceQuery.h
  role: header
- key: gpubench-runner
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/tools/run_bench_cases.py#L23-L183
  locator: tools/run_bench_cases.py
  role: implementation
- key: gpubench-cases
  snapshot: maca-deepdive-gpubenchmark-c036397f
  resource: https://gitee.com/metax-maca/gpuBenchmark/blob/c036397faf50b02173820f4ceba61771c473c181/tools/bench_cases.yaml#L1-L355
  locator: tools/bench_cases.yaml
  role: reference
aliases:
- gpuBenchmark FFT1D_512
- gpuBenchmark gemmEx fp16 verify
- gpuBenchmark testBlas readlist
- gpuBenchmark matrixMulti cyclic
- gpuBenchmark Op attention cooling cross
- gpuBenchmark layout zeropoint
- gpuBenchmark compute metrics
- gpuBenchmark verification bugs
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: fft-and-common-build
  kind: code
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - gpubench-common-mk
  - gpubench-devicequery
  - gpubench-fft-kernel
  - gpubench-fft-main
  - gpubench-timer
  note: common.mk 默认 CC=nvcc/ARCH=sm_80，只有 CC=cucc 时加 -DMETAX_GPU_ARCH；cudaDeviceQuery.h 在 METAX 下 kWarpSize=64、CoreFrequency 硬编码 1125；FFT1D_512 以 64 threads/block、每线程 8 个复数、8×8×9 shared 完成 512 点 FFT，grid=n_ffts；main.cu 把 forward 与 inverse 的 timed 总时间都累加到 total_time 后除以 passes，导致平均时间是单方向 2 倍、GB/s 为单方向一半。
- id: compute-op-regime-table
  kind: code
  section: Compute/Op 用例 Shape-Regime 与分派表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - gpubench-fft-kernel
  - gpubench-gemmex
  - gpubench-testblas
  - gpubench-testblas-config
  - gpubench-matrixmulti
  - gpubench-attention
  - gpubench-cooling
  - gpubench-cross
  - gpubench-layout
  - gpubench-zeropoint
  - gpubench-cases
  note: 各用例的 shape/分派为 FFT probSizes[4]={1,8,96,256}MB、passes=100；gemmEx 4096^3、100 iters、type 0..3；testBlas 5 条 config（fp16/bf16/i8/tf32/fp32），runner 以 [2,1000,type] 启动；matrixMulti-f32 固定 N=1024、NUM_RUNS=1000；attention 默认 n=65536,d=2048,repeat=100；cooling num=5e7,repeat=1000；cross nrows=5e7,repeat=1000；layout TREE_NUM=16384/TREE_SIZE=16384/iterations=1000；zeropoint size=1e7,repeat=100。
- id: byte-and-geometry-equations
  kind: code
  section: 硬件约束方程与执行流
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - gpubench-fft-kernel
  - gpubench-fft-main
  - gpubench-gemmex
  - gpubench-testblas
  - gpubench-attention
  - gpubench-layout
  - gpubench-zeropoint
  - gpubench-mem-full
  - gpubench-mem-single
  note: FFT 的 shared 为 8*8*9*sizeof(T)（double 4608B/float 2304B），64 threads/block 在 C500 wave=64 下恰为 1 wave，SMEM 限 14 个 double block/AP；gemmEx 的 2mnk/秒*1e-9 先得 GFLOP/s，>=1000 才除 1000 标 TFLOP/s；testBlas 的 Time(us) 与 2mnk/1e9/µs*1000 量纲为 TFLOP/s；attention 的 exp_sum 是单 float atomicAdd，默认 shape 可能溢出；layout 1 GiB AoS 每线程跨 64 KiB 访存；zeropoint 读 2 写 2 但只按 1×size_bytes 计 MB/s。
- id: verification-defects
  kind: code
  section: 验证/计分缺陷与反例
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - gpubench-gemmex
  - gpubench-testblas
  - gpubench-matrixmulti
  - gpubench-attention
  - gpubench-cooling
  - gpubench-zeropoint
  - gpubench-runner
  - gpubench-cases
  note: 关键缺陷包括 gemmEx fp16 比较用未初始化的 goldenfC 而非已计算的 goldenhC；testBlas 的 readlist 每行读 12 个字段但 config 只有 11 个字段、第 12 个 temp 复用旧值，verify 用 row-major hC[i*n+j] 索引且 batched 只校验第一批，BF16/I8/TF32 非 Ex 直接 exit(3)；matrixMulti-f32 的 kernel 是 (j+k)%16 循环相关而非矩阵乘；attention 无 max 减法、单 float atomicAdd 可溢出、d_query 未释放；cooling 的 T 从 -275 到 +275 产生 NaN 且 fabs 比较对 NaN 为 false；zeropoint 的 scale 校验只查 scale-scale_ref>1e-3（单边）。
- id: pitfalls-table
  kind: code
  section: Trick / 陷阱五问速记表
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - gpubench-fft-kernel
  - gpubench-fft-main
  - gpubench-gemmex
  - gpubench-testblas
  - gpubench-attention
  - gpubench-mem-full
  - gpubench-mem-single
  - gpubench-runner
  note: 速记表覆盖 shared stride 66/72 与 64-thread 映射、forward+inverse 双计、fp16 goldenfC 未初始化、testBlas config/readlist 与 batched verify、attention atomicAdd 与溢出、cooling NaN 盲检、memory sink 守卫恒假与 L2 尺寸 footprint、runner warmup/异常路径 res 未初始化。
---

# gpuBenchmark 计算与算子内核审计

本卡是 [gpuBenchmark/maca-samples 微基准方法论](../../../metax/hardware/guides/gpubenchmark-and-maca-samples-microbench-methodology.md) 的 Compute/Op 深读，固定源码 `gpuBenchmark@c036397faf50b02173820f4ceba61771c473c181`。它重点回答三个问题：每个 compute/op kernel 到底算什么、如何映射到 C500 的 64-lane/线程/SMEM 约束、以及它的计时/校验哪些地方会给出误导性 PASS 或数字。C500 硬件口径见 [C500 硬件卡](../../../metax/hardware/guides/c500.md)。

## 核心结论

- **构建与宏**：`benchmarks/common.mk:6-28` 默认 `CC=nvcc`、`ARCH=sm_80`；只有 `CC=cucc` 时才追加 `-DMETAX_GPU_ARCH`，但 `-arch=$(ARCH)` 仍是 `sm_80`。`utils/cudaDeviceQuery.h:9-91` 在 `METAX_GPU_ARCH` 下把 `kWarpSize` 设为 64、`CoreFrequency` 硬编码为 1125；`tools/run_bench_cases.py:23-57` 在 `--platform metax` 时给 make 命令追加 `CC=cucc`。
- **FFT1D_512 是 64-thread/block 的 512 点 FFT**：`benchmarks/Compute/fft/fft1D_512.h:1-65` 用 `__shared__ T smem[8*8*9]`，每线程 8 个复数、64 线程共 512 点；两次 `FFT8` + 两次 shared-memory 转置（stride 66/72），每个 block 恰好是 C500 的 1 个 64-lane wave。`main.cu:186-207` 把 forward 与 inverse 的 timed 时间累加到同一个 `total_time` 后只除以 `passes`，因此 `avg_time` 是单方向的 2 倍，打印的 GB/s 只有单方向的一半（`benchmarks/Compute/fft/main.cu:125-215`）。
- **gemmEx 映射与 fp16 校验 bug**：`benchmarks/Compute/gemmEx/main.cu:27-114` 用列主序 cuBLAS 通过交换 A/B 与 m/n 计算行主序 C=A×B；fp16 的 `ComputeType` 设为 `CUDA_R_16F`（不是 32F 累加），且 `type==2` 分支虽然用 `cblas_sgemm` 填了 `goldenhC`，RMSE 比较却使用未初始化的 `goldenfC`（`benchmarks/Compute/gemmEx/main.cu:230-253`）。
- **testBlas 配置与校验边界**：`benchmarks/Compute/testBlas/testBlas.cu:207-261` 的 `msecMean` 实为微秒（打印 `Time(us)`），`ips1=2mnk/1e9/µs*1000` 量纲正确给出 TFLOP/s；但 `readlist` 每行读 12 个整数而 `config.txt` 每行只有 11 个字段，第 12 个 `temp` 失败后保留第 11 个值（`ldc`），且 `verify()` 用 `hC[i*n+j]` 索引、batched 只校验第一批（`testBlas.cu:628-646`、`198-205`）。BF16/I8/TF32 的 non-Ex 路径直接 `exit(3)`。
- **matrixMulti-f32 不是矩阵乘**：`benchmarks/Compute/matrixMulti-f32/main.cu:21-46` 的 `matrixMultiplyKernel` 对 `sum.data[j] += a.data[k] * b.data[(j+k)%16]` 做循环相关，输出不是 `A×B`；`verifyResult` 复现同一公式，因此 PASS 只证明“与自身定义一致”。`ips = 2N^3/1000/avg_time` 又按 GEMM 的 FLOPs 计分，语义与单位都不匹配。
- **Op 用例有多个数值/验证陷阱**：attention 的 softmax 没有减 max，`kernel1` 对单个 float `exp_sum` 做 65536 次 `atomicAdd`，默认 `n=65536,d=2048` 下 `expf(dot)` 可溢出为 inf，CPU reference 用相同 float 公式会同样溢出/得 0，最终 RMSE 仍可能 PASS；`d_query` 未释放（`benchmarks/Op/attention/main.cu:12-46`、`84-146`）。cooling 的 `T[i]=-275+i*550/num` 覆盖负温与 0，`1/sqrt(T)`、`exp(-470000/T)`、`log(T)` 产生 NaN/Inf，而 `fabs(r-h_r)>1e-3` 对 NaN 为 false，PASS 无效（`benchmarks/Op/cooling/main.cu:13-123`、`151-201`）。
- **流量/带宽口径普遍偏低**：cross 只按 1×`size_bytes` 计 GiB/s，但 `cross3_kernel` 读 2 个向量写 1 个向量（3×流量）；zeropoint 读 `min/max` 2 个 float、写 `scale/zp` 2 个数组（4×流量），却只按 1×`size_bytes` 计 MB/s；layout 的 AoS `AppleTree` 每棵树 64 KiB，相邻线程跨 64 KiB 访存，1 GiB 输入下带宽受非合并访存限制（`benchmarks/Op/cross/main.cu:72-212`、`benchmarks/Op/zeropoint/main.cu:136-158`、`benchmarks/Op/layout/main.cu:34-138`）。

## Compute/Op 用例 Shape-Regime 与分派表

| 用例 | 形状/参数（bench_cases.yaml） | 算法/分派 | 计时/计分 | 关键限制与校验 |
|---|---|---|---|---|
| FFT1D_512 | `probSizes[4]={1,8,96,256}` MB；`passes=100`；runner `[3,100]` | 每 block 64 threads、每线程 8 个复数，共 512 点；`FFT8` → twiddle → stride-66 转置 → `FFT8` → twiddle → stride-72 转置 → `FFT8`；`ifft1D_512` 最后除 512 | `total_time` 累加 forward 与 inverse 两次 timed 循环，`avg_time=total_time/passes`；`performance=probSize/avg_time*1000/1024` 标 GB/s | forward+inverse 双计导致平均值 2×；校验只做一次 forward+inverse 往返的逐点误差 `EPISON`（double 1e-6/float 1e-4）；`T2` 为 double 时 `smem` 为 4608B（`benchmarks/Compute/fft/main.cu:19-47`、`125-215`） |
| gemmEx fp64/fp32/fp16/int8 | `4096×4096×4096`，`iterations=100`，`type=0/1/2/3`；runner 同 | `cublasGemmEx` 以列主序换参（`B,A`、`n,m,k`）；fp64/fp32 `ComputeType=对应精度`，fp16 `ComputeType=16F`，int8 `AType/BType=8I, CType/ComputeType=32I` | warmup 10；timed 100 次跳过 i==0；`avg_time=total/(iteration-1)`；`performance=2mnk/avg_time_s*1e-9`，≥1000 才除 1000 标 TFLOP/s | fp16 RMSE 比较未初始化 `goldenfC`；int8 `cblas_sgemm` golden 是 float；fp64 阈值 1e-6、fp32 1e-4、fp16 1e-4、int8 1e-6；`cublasCreate` 未检查、`cublasDestroy` 缺失（`benchmarks/Compute/gemmEx/main.cu:27-114`、`179-294`） |
| testBlas FP16/BF16/I8/TF32/FP32 | `config.txt` 5 行：m/n/k/lda/ldb/ldc 分别为 13696/4096/8192、13696/4096/8192、3328/2048/49152、4864³、2048/7680/4096；runner `[2,1000,type]` | `blasTest<TA,TB,TC,TScalar>`；`isEx=1,isSB=0`（config 第 2/3 值），`transA=0,transB=1`；FP16/BF16/I8/TF32/FP32 分别用 `cublasGemmEx`/`cublasGemmStridedBatchedEx`；FP16/FP32 支持 non-Ex，其余 non-Ex `exit(3)` | warmup 10（`WARMUPNUM`），timed `test_iter=1000`；`msecMean` 微秒；`ips1` 为 `2mnk/1e9/µs*1000`；打印 `Average Blas <type> kernel Tflops/Tops` | `readlist` 12 字段 vs config 11 字段；`verify` 的 `CheckA/B/C` 用 float，`hC[i*n+j]` 索引，batched 只校验首批；RMSE 阈值 FP16 1e-2、BF16 1e-1、I8 1e-6、TF32 1e-2、FP32 1e-4（`testBlas.cu:33-261`、`281-486`、`628-686`） |
| matrixMulti-f32 | 无参数；`N=1024`、`NUM_RUNS=1000` | `v16F32` 16 floats（64 B）；grid `((N/16+31)/32, (N+31)/32)=(2,32)`、block 32×32；每线程 `sum[j]+=a[k]*b[(j+k)%16]` 循环相关 | warmup 10；timed 1000；`ips=N^3*2/1000/avg_time` 打印 `Average matrixMultiplyKernel flops` | 非 GEMM；`N^3*2` 次操作数与循环相关不匹配；`avg_time` 为 ms 时 `ips` 比 FLOP/s 小 1e6 倍（若按 FLOP/s 解释）；verify 同公式（`benchmarks/Compute/matrixMulti-f32/main.cu:13-145`） |
| attention | `n=65536`、`d=2048`、`repeat=100`；runner 同 | kernel1：每 row 点积 `key[i*d+j]*query[j]`，`atomicAdd(exp_sum,expf(sum))`；kernel2：`score[i]=expf(dot)/exp_sum[0]`；kernel3：每列 j 累加 `score[i]*value[i*d+j]` | 三个 kernel 分别 warmup 10 + timed 100，`avg_time` 为三者平均时间之和；`performance=(n*d*4/1024^2)/avg_time*1000/1024` 标 GB/s | 无 max 减法；单 float atomicAdd 串行化；默认 shape 的 `expf` 和可溢出；`d_query` 未释放；计数只含一个 `n*d` float 数组（实际读 key+value 并写中间量）；RMSE 阈值 1e-6（`benchmarks/Op/attention/main.cu:12-146`、`150-195`） |
| cooling | `num=50,000,000`、`repeat=1000`；runner 同 | 每线程一个点，调用 `primordial_cool(n,T[i],heat_flag)`；Katz 1996 冷却率 + `heat_flag` 20 次 Newton 迭代；`Real=double` | warmup 10 用 `heat_flag=0`；timed `repeat` 用 `heat_flag=1`；`performance=size_bytes/1024^2/avg_time*1000/1024` 标 GB/s | `T[i]=-275+i*550/num` 含 T<=0 → 数学域错误/NaN；reference 同公式；`fabs(r-h_r)>1e-3` 对 NaN 为 false → NaN 盲检；`size_bytes` 只计一个数组（实际读+写 2×）；计算密集（pow/exp/sqrt/log）（`benchmarks/Op/cooling/main.cu:13-123`、`151-201`） |
| cross | `nrows=50,000,000`、`repeat=1000`、`type=0/1`（fp32/fp64）；runner 同 | `cross3_kernel` grid=`ceil(nrows/256)`、block=256、grid-stride；每线程算 3D 叉积；`cross_kernel`/`cross2_kernel` 只在验证时跑一次 | warmup 10；timed `cross3_kernel`；`performance=size_bytes*1000/1024^3/avg_time` 标 GB/s；FP64 分支只打印 GB/s 不打印 ms | `size_bytes=nrows*3*sizeof(T)`；实际读 a/b 写 o = 3×流量；`o_cpu` 未释放；验证同时比较 cross1/cross2/cross3/CPU，绝对误差 1e-3（`benchmarks/Op/cross/main.cu:72-212`） |
| layout | `TREE_NUM=16384`、`TREE_SIZE=16384`、`GROUP_SIZE=256`；`iterations=1000` | `AppleTree{int apples[16384]}`（64 KiB/树）；`AoSKernel` 每线程一棵树，grid 64、block 256，顺序累加 16384 个 int；相邻线程跨 64 KiB | warmup 10；timed `iterations`；`performance=1000*inputSize/1024^3/avg_time` 标 GB/s | 总输入 16384*64 KiB=1 GiB；AoS 跨越导致相邻 lane 的访问相隔 64 KiB，非合并；输出仅 64 KiB；`treeNumber%256==0` 检查；无错误检查（`benchmarks/Op/layout/main.cu:34-145`） |
| zeropoint | `size=10,000,000`、`repeat=100`；runner 同 | `zero_point` 每线程处理一对 `(min,max)`：对称缩放（qmin=-127,qmax=127、symmetric_qmin=-128/symmetric_qmax=127）、扩展到含 0、`scale=(max-min)/254`、scale==0/inf 时设 0.1、按 min/max 误差选零点、对称时取中点、clamp+`nearbyint` | warmup `repeat` 次（不是 WARMUPNUM）；timed `repeat`；`performance=size_bytes/1024^2/(total_time/1000)/repeat` 标 MB/s | 读 2 写 2（4×流量）却按 1×`size_bytes`；`d_zp` 按 `sizeof(float)*size` 分配（int32 同宽但语义不严谨）；校验 `zp!=zp_ref || scale-scale_ref>1e-3` 是单边 scale 检查；`min/max` 独立均匀随机（min 可大于 max）；无错误检查（`benchmarks/Op/zeropoint/main.cu:12-174`、`reference.h:1-63`） |

## 硬件约束方程与执行流

### 1. FFT1D_512 的线程/SMEM/transpose 方程

- **线程映射**：block=64 threads（`benchmarks/Compute/fft/main.cu:161` 启动 `fft1D_512<<<n_ffts,64>>>`），每线程 `tid=threadIdx.x`、`gid=blockIdx.x*512+tid`、`hi=tid>>3`（0..7）、`lo=tid&7`（0..7），加载 `work[gid + i*64]`（i=0..7）；因此一个 block 覆盖 512 个复数（64×8），`n_ffts` 个 block 覆盖 `N=n_ffts*512` 个复数（`benchmarks/Compute/fft/fft1D_512.h:1-15`）。
- **SMEM 方程**：`smem` 为 `T smem[8*8*9]` = 576 个标量；float 2304 B，double 4608 B。C500 每 AP 64 KiB shared、2048 threads/AP、1024 threads/block：按 shared 限 `floor(65536/4608)=14` 个 double block/AP；按线程限 `floor(2048/64)=32` 个 block/AP；实际驻留还受 block 上限与寄存器约束。64 threads/block 在 C500 上恰好是 1 个 64-lane wave（NVIDIA 上是 2 个 32-lane warp），`__syncthreads` 即一次 wave 内同步。
- **转置 stride**：第一次转置写 `smem[hi*8+lo+i*66]`、读 `smem[lo*66+hi+i*8]`，对 x 和 y 各一次（4 个 `__syncthreads`）；第二次转置写 `smem[hi*8+lo+i*72]`、读 `smem[hi*72+lo+i*8]`，对 x 和 y 各一次（3 个 `__syncthreads`，最后一次读后直接 `FFT8`，无额外屏障）。最大索引 `7*72+7+7*8=567<576`；stride 66/72 的 padding 避免 shared bank conflict（`benchmarks/Compute/fft/fft1D_512.h:25-64`）。
- **FFT8/twiddle**：`FFT8`/`IFFT8` 宏在 `main.cu:72-116` 展开为 8 点蝶形；`exp_i` 直接调 `cos/sin`（`main.cu:47`），没有 twiddle 表；每个元素做 7 次 twiddle 乘法（`j=1..7`），两次转置之间共 14 次复数乘法/线程。`ifft1D_512` 最后把 x/y 各除以 512。
- **计时方程**：`probSizes[4]={1,8,96,256}` MB → `bytes=probSizes[select]*1024*1024`；`half_n_ffts=bytes/(512*sizeof(T2)*2)`、`n_ffts=2*half_n_ffts`、`used_bytes=half_n_ffts*512*2*sizeof(T2)=bytes`；warmup 10 次 forward，timed `passes` 次 forward；warmup 10 次 inverse，timed `passes` 次 inverse；`total_time = T_forward + T_inverse`，`avg_time = total_time/passes`。因此 `avg_time` ≈ `(T_fwd+T_inv)/passes` 是单方向平均的 2 倍，`performance=probSizes[select]/avg_time*1000/1024` 是单方向有效带宽的一半（`benchmarks/Compute/fft/main.cu:129-211`）。若 `T2` 为 double，单次 FFT 的读写流量至少为 `2*used_bytes`（读+写 256 MB 问题）且实际是 in-place 两次访问；脚本把 `probSizes[select]` 当作单次字节数，忽略了 forward+inverse 双计与 read+write 因子。

### 2. gemmEx 的列主序换参与评分

- `test_gemm` 对 `C=A×B`（行主序 m×n，A m×k，B k×n）调用 `cublas_gemm_ex(handle, CUBLAS_OP_N, CUBLAS_OP_N, n, m, k, B, A, C, lda=n, ldb=k, ldc=n, ...)`；由于 cuBLAS 是列主序，`C^T = B^T × A^T` 对应行主序 `C=A×B`（`benchmarks/Compute/gemmEx/main.cu:58-84`）。
- **precision 分派**：fp64 `CUDA_R_64F`；fp32 `CUDA_R_32F`；fp16 `CUDA_R_16F` 且 `ComputeType=CUDA_R_16F`（半精度累加）；int8 `AType/BType=CUDA_R_8I`、`CType/ComputeType=CUDA_R_32I`（`benchmarks/Compute/gemmEx/main.cu:27-51`）。因此 fp16 的误差不仅来自输入量化，还来自 FP16 累加；用 1e-4 RMSE 阈值偏紧，但当前比较用错数组导致结果不可信。
- **评分公式**：`avg_time` 来自 `GpuTimer::duration(1)`（ms）；传给 `performance()` 时乘 `1e-3` 转秒；`perf=2*m*n*k/seconds*1e-9` = GFLOP/s；`if (perf>=1000) {perf/=1000; scale="T";}` → 打印 TFLOP/s。所以单位逻辑正确，但只在 `avg_time` 为 ms 且 `iteration-1` 次计时都成功时有效（`benchmarks/Compute/gemmEx/utils.h:7-20`、`main.cu:89-112`）。
- **校验代码**：fp64 比较 `dC-goldendC`，fp32 比较 `fC-goldenfC`，fp16 计算 `goldenhC` 但比较 `hC` 与 `goldenfC`（未初始化 `malloc`）；int8 比较 `iC` 与 `goldeniC`（float golden）。`fp16_to_fp32` 手动实现 half→float，遇到 subnormal 时循环左移 mantissa（`benchmarks/Compute/gemmEx/utils.h:31-66`）。

### 3. testBlas 的配置/校验/量纲

- **配置解析**：`readlist` 每行 `for index=0..11` 读取 12 个 `long long`；`config.txt` 每行只有 11 个值（`type isEx isSB transA transB m n k lda ldb ldc`），第 12 次 `ss >> temp` 失败但不清空 `temp`，所以 `elem[11]` 保留第 11 个值（`ldc`）。当 `isSB=0` 时 `batch` 不参与 `szA/szB/szC` 与 kernel 调用，因此当前 5 行配置不受影响；若未来把 `isSB` 置 1，batch 会错误地等于 ldc（`benchmarks/Compute/testBlas/testBlas.cu:628-646`、`benchmarks/Compute/testBlas/config.txt:1-5`）。
- **字段语义**：`blasTestFP16 current(bool(elem[1]), bool(elem[2]), elem[3], elem[4], elem[5],..., elem[11], 1.0, 0.0)`；即 `isEx=elem[1]=1`、`isSB=elem[2]=0`、`transA=elem[3]=0`、`transB=elem[4]=1`；当前全部走 `cublasGemmEx`（非 batched），`cublasHgemm`/`cublasSgemm` 的 non-Ex 分支未触发；BF16/I8/TF32 的 non-Ex 分支直接 `exit(3)`（`testBlas.cu:359-486`、`488-686`）。
- **计时/评分**：`runTest(warmup=100, iters=200)` 默认参数被 `main` 覆盖为 `warmup_iter=WARMUPNUM=10`、`test_iter=argv[2]=1000`；每个 iteration 都 `timer.stop_and_wait()`，`msecMean += duration(1)*1000`；`duration(1)` 是 ms，乘 1000 得 µs，因此变量名为 `msecMean` 但实际是 µs，打印 `Time(us)`。`ips1 = (isSB ? m*k*n*batch*2 : m*k*n*2)/1e9/1e6?` 具体为 `/1000/1000/1000` = `/1e9`，再 `/msecMean*1000`；若 `msecMean` 为 µs，则结果为 TFLOP/s（`testBlas.cu:207-261`）。
- **verify 边界**：基类 `verify()` 用 `cblas_sgemm(CblasColMajor, ..., m,n,k, alpha, CheckA,lda, CheckB,ldb, beta, CheckC,ldc)`；`CheckA/B/C` 是 float 数组，由 `convert(hA/hB/hC)` 得到；然后 `hC` D2H。子类 RMSE 用 `hC[i*n+j]` 遍历 `m*n` 个元素；当 `ldc==m` 且 `isSB==0` 时两个数组都是同一 column-major 线性布局，比较线性索引仍覆盖全部元素；当 `ldc>m` 时 `hC` 有 padding，循环会漏掉尾部；当 `isSB==1` 时 `szC=ldc*n*batch`，循环只覆盖第一批，且没有按 `strideC` 遍历 batch（`testBlas.cu:198-205`、`281-356`）。
- **初始化**：`init_type=1` 用 `rand()` 转 `__half`/`__nv_bfloat16`，值域 0..32767，可能接近 half 上限；`init_type=2` 用 `sin(rand())*10`（int8 分支 `sin*10` 仍为 float 转 int8，范围 ±10）；runner 用 `init_type=2`，避免 `rand()` 大值溢出，但 `init_type=1` 仍可能在 half 上失真（`testBlas.cu:106-123`）。

### 4. Op/attention、cooling、cross、layout、zeropoint 的执行流

```
attention (n=65536, d=2048):
  kernel1: n blocks×256 threads; each thread dot(key[row], query) -> dot_product[row]
           atomicAdd(exp_sum, expf(dot))      // 65536 atomicAdds to 1 float
  kernel2: score[row] = expf(dot_product[row]) / exp_sum[0]   // no max subtraction
  kernel3: d blocks×256; each thread j sums over i=0..n-1 score[i]*value[i*d+j]
  time = avg(k1)+avg(k2)+avg(k3); perf = (n*d*4 / 1024^2) / time * 1000/1024  // GB/s label

cooling (num=5e7):
  T[i] = -275 + i*550/num  // includes negative and 0 Kelvin
  cool_kernel: r[i] = primordial_cool(n, T[i], heat_flag=1)
     n_e Newton 20 iterations tol 1e-6; rates use 1/sqrt(T), exp(-c/T), log(T)
  verify: fabs(r[i]-h_r[i]) > 1e-3 -> error   // NaN comparisons false

cross (nrows=5e7):
  cross3_kernel: each i reads x1[3i..3i+2], x2[3i..3i+2], writes out[3i..3i+2]
  time cross3 only; perf = (nrows*3*sizeof(T))/GiB / avg_time   // 1/3 actual traffic

layout (16384 trees × 16384 ints = 1 GiB):
  AoSKernel: gid = blockIdx*256+tid; thread sums trees[gid].apples[0..16383]
  adjacent lanes read addresses 64 KiB apart -> uncoalesced AoS

zeropoint (size=1e7):
  each thread: symmetric rescale if min<0<max && preserve_sparsity
               extend [min,max] to include 0; scale=(max-min)/254; if scale==0||isinf(1/scale) ->0.1
               zero_point = argmin error or midpoint; clamp/nearbyint
  verify: zp==zp_ref && scale-scale_ref <= 1e-3  // one-sided
```

- **attention 数值**：`query[i%d]` 由 `value[i]+key[i]` 或 `value[i]-key[i]` 初始化（0.4 或 0.2），`key` 全 0.1、`value` 全 0.3；`dot=Σ_{j<d} key[i*d+j]*query[j]`，对 d=2048、query=0.4 时 dot≈81.92，`expf(81.92)`≈3.7e35，65536 个原子加中只要有一个 0.4 项就接近/超过 FLT_MAX 3.4e38；`exp_sum` 变 inf 后 `score=expf(dot)/inf=0`（或 `inf/inf=NaN`），CPU reference 同样用 float 也会溢出，最终 `hout` 与 `dout` 可能都是 0 或 NaN；`sqrtf(rmse/d)>1e-6` 在 NaN 时为 false → PASS。`d_query` 分配于 line 61 但未释放；`d_dot_product`/`d_score` 等释放。`performance` 只按 `n*d*4` 计算，实际 kernel1 读 key+query 写 dot/exp_sum，kernel2 读 dot 写 score，kernel3 读 score+value 写 output，总流量至少 3×`n*d*4`（`benchmarks/Op/attention/main.cu:12-46`、`137-146`、`160-188`）。
- **cooling 数值**：`T` 覆盖 -275..275，步长 550/num=1.1e-5；在 `T=0` 附近有至少一个点（i=num/2 时 T=0），`1/sqrt(T)` 为 inf、`exp(-470000/T)` 在 T<0 时指数为正且可能溢出、`log(T)` 在 T<0 为 NaN；`primordial_cool` 还会做 `1/T`、`pow(T,-0.397)` 等，负温/零温产生 NaN/Inf。reference 在 CPU 上同样调用该函数，验证 `fabs(r[i]-h_r[i])>1e-3`：若两者都 NaN，`fabs(NaN)>1e-3` 为 false，PASS。这是典型的 NaN 盲检。`heap_flag=1` 时还有 20 次 Newton 迭代，计算量远大于内存访问，用 GB/s 评价 cooling 会掩盖算力瓶颈（`benchmarks/Op/cooling/main.cu:13-123`、`151-201`）。
- **cross 数值**：`cross3_kernel` 是标准 3D 叉积 `(a1*b2-a2*b1, a2*b0-a0*b2, a0*b1-a1*b0)`；`cross_kernel`/`cross2_kernel` 用 stride 访问同一数据，验证时比较三者与 CPU `cal`。`performance` 的 `size_bytes` 只含一个 3D 向量长度（nrows*3*sizeof(T)），而 kernel 读 a、b 写 o，应乘 3；`fp64` 分支只打印 GB/s，不打印平均时间，隐藏了耗时；`o_cpu` 泄漏（`benchmarks/Op/cross/main.cu:99-212`）。
- **layout 数值/访存**：`data[j+i*treeSize]=j+i*treeSize`，reference `Σ_{j} (i*treeSize+j)`；`AoSKernel` 每线程读 `trees[gid].apples[0..16383]`，`sizeof(AppleTree)=16384*4=65536 B`；一个 warp 的 32 个线程同一 `i` 访问的地址相隔 65536 B，无法合并，且 1 GiB 输入远超 C500 8 MiB L2，必然走 HBM；`performance` 只按 `inputSize` 计，不考虑 64 KiB 输出与重复读；`treeNumber` 必须是 256 的倍数，否则提前返回（`benchmarks/Op/layout/main.cu:34-145`）。
- **zeropoint 数值**：`min`/`max` 独立均匀 [-1,1]，不保证 `min<=max`；若两者同号，扩展到含 0 后 scale 仍为正；若 `min<0<max` 且 `preserve_sparsity=true`，先对称重缩放（`symmetric_qmin=-128`、`symmetric_qmax=127`），再扩展含 0；`scale==0` 或 `1/scale` inf 时强制 0.1；零点由 `zero_point_from_min_error` 与 `from_max_error` 较小者决定，对称时强制 `(qmin+qmax)/2=-0`（整数 0）；最后 clamp 到 [-127,127] 后 `nearbyint`。校验 `scale[i]-scale_ref[i]>1e-3f` 是单边：设备值比 reference 小多少都通过，只有大超过 1e-3 才失败；`zp` 等值比较；`d_zp` 用 `sizeof(float)*size` 分配（与 int32 同 4B，但类型错配）；`performance` 只按 `size_bytes`（一个 float 数组）计，实际 4 个数组流量（`benchmarks/Op/zeropoint/main.cu:12-174`、`reference.h:1-63`）。

### 5. Memory/Thrust 对照与 C500 约束

- `benchmarks/Memory/global_load_full_block/main.cu:12-79`：`DataType=uint64_t`、`kIter=512`、`kWarpPerBlock=16`、`kMaxStride=32`、`BlockNum=2*NumSM`；在 C500（NumSM=104、kWarpSize=64）上 `BlockNum=208`、`ThreadsPerBlock=1024`；`total_byte=208*1024*8*512*32`≈26 GiB，但 timed kernel 使用 `stride=1`，实际 footprint=`208*1024*8*512`≈832 MiB；`sink` 守卫 `if (tid > blockDim.x*gridDim.x)` 对最大 `tid=blockDim*gridDim-1` 永不成立，编译器可能把 load 当死代码消除；`bw_sec=footprint_MByte/total_time`（MiB/ms，标签 GB/s；1 MiB/ms=1.048576 GB/s）；`max_bw=2*MemFrequency/1000*MemBitWidth/8` 计算了但未打印/使用（`benchmarks/Memory/global_load_full_block/main.cu:37-74`）。
- `global_load_single_block/main.cu:11-76`：`DataType=uint32_t`、`kIter=2048`、`BlockNum=1`、`ThreadsPerBlock=1024`（MACA）；footprint=`1*1024*4*2048`/1024²=8 MiB，**恰好等于 C500 L2 容量 8 MiB**；warmup 10 次后数组留在 L2，timed 100 次测的是 L2 命中带宽而非 HBM；同样 sink 守卫恒假、sink 仅分配 `kWarpSize*sizeof(uint32)=256 B`（`benchmarks/Memory/global_load_single_block/main.cu:13-71`）。这两个 memory 用例的详细方法论已在 [gpuBenchmark/maca-samples 微基准方法论](../../../metax/hardware/guides/gpubenchmark-and-maca-samples-microbench-methodology.md) 中讨论，这里只作为 compute/op 流量计分的对照。
- `Algorithm/thrust_reduce/main.cu:12-91`：`warmup_num=10`、`run_num=1000`、`element_value=1`；`performance=size_bytes*1000/1024^3/avg_time` GiB/s；验证 `gpu_result == size_scale*element_value` 是精确浮点比较，float/double 在 `size_scale`>2^24 或非整数累加时可能失败；int32 在 size_scale>2^31 时溢出；默认 runner `[268435456,0..3]`（1 GiB int32）在 int32 下总和 268435456 不溢出，但 float 在 2^24 后丢失单位精度（`benchmarks/Algorithm/thrust_reduce/main.cu:16-56`）。
- **runner 行为**：`Benchmark.warmup()` 用 `if not self.warmup:` 判断方法本身（恒为真），因此总是先完整运行一次 benchmark 再 `run()`；`run()` 以 `'FAIL' in out` 判失败、用 `re.findall(self.res_regex,out)` 取所有匹配并 `float` 求和；若 `subprocess.run` 抛异常，`except` 分支引用未赋值的 `res`，可能再抛 `UnboundLocalError`，被 main 循环的 `except` 吞掉而丢弃该结果；编译用 `multiprocessing.Pool(20)`，`gpu_name` 从 `mx-smi --show-memory` 的 `GPU#\d+  ([A-Za-z0-9]+)` 取第一个（`gpuBenchmark/tools/run_bench_cases.py:117-183`、`275-343`）。

## 验证/计分缺陷与反例

- **fp16 gemmEx 未初始化 golden**：`goldenfC` 是 `malloc` 未初始化；`goldenhC` 在 line 239-240 用 `cblas_sgemm` 计算但比较用 `goldenfC`（line 244）。结果可能随机 PASS/FAIL，且在 C500 上无法据此判断 fp16 正确性（`benchmarks/Compute/gemmEx/main.cu:230-253`）。
- **fp16 ComputeType**：`cublas_gemm_ex` 对 fp16 设 `ComputeType=CUDA_R_16F`；如果目标是验证 Tensor Core FP32 累加，应该用 `CUBLAS_COMPUTE_32F`（或更高）；当前测的是半精度累加，精度阈值 1e-4 与 `testBlas` 的 FP16 阈值 1e-2 不一致（`benchmarks/Compute/gemmEx/main.cu:36-40`、`benchmarks/Compute/testBlas/testBlas.cu:340-356`）。
- **testBlas config 读取**：`readlist` 12 次读取 vs 11 个字段；`elem[11]`（batch）保留 `ldc`；`isSB=0` 时不触发。若开启 batched，`blasTest` 构造 `strideA/strideB/strideC` 并使用 `cublasGemmStridedBatchedEx`，但 `verify()` 仍是单个 `cblas_sgemm` 且只比较前 `m*n` 个元素，不验证 batch>1（`testBlas.cu:89-97`、`198-205`、`628-646`）。
- **testBlas verify 的 `CheckA/B`**：`CheckA` 是 float，但 `cblas_sgemm` 用 float 计算；对于 FP16/BF16，`CheckA` 来自 `convert(hA)`，即输入已量化的值；对于 I8，`convert(int8_t)` 得 float；对于 TF32，`AType` 仍是 `CUDA_R_32F` 但 `computeType=CUBLAS_COMPUTE_32F_FAST_TF32`，而 `CheckA` 是完整 float，因此 golden 使用完整 FP32 而非 TF32 截断，RMSE 阈值 1e-2 放宽以吸收差异（`testBlas.cu:488-550`）。
- **matrixMulti-f32 的 `N^3*2` 计分**：kernel 执行的是循环相关（`(j+k)%16`），每个输出 16 元素做 `(n/16)*16*16` 次 FMA；总 FMA 数 = `(N*N/16) * (N/16) * 256 = N^3`，乘 2 得 `2N^3`，与 GEMM 的 `2N^3` 巧合相同，但数学语义不是 GEMM；`verifyResult` 同公式，PASS 不代表矩阵乘正确（`benchmarks/Compute/matrixMulti-f32/main.cu:21-85`）。
- **attention reference 可能同样溢出**：`attention_host` 与 device 使用相同的无 max 减法 softmax；两边的 `expf`、`atomicAdd` 顺序不同，但都可能 overflow；RMSE 校验无法区分“正确溢出”和“错误实现”；此外 `kernel1` 的 `atomicAdd` 在 65536 个线程上竞争单个地址，计时包含严重原子串行化（`benchmarks/Op/attention/main.cu:12-46`、`84-138`）。
- **cooling NaN 盲检**：`T=0` 与负温让 `primordial_cool` 产生 NaN/Inf；`fabs(NaN)>1e-3` 为 false，`error` 保持 false → PASS；同时 `averageTime` 计时包含 20 次 Newton 迭代（`heat_flag=1`），不是纯内存 kernel（`benchmarks/Op/cooling/main.cu:13-123`、`151-201`）。
- **cross/zeropoint 单边校验**：cross 用 `fabs` 双边比较 `o/o2/o3/o_cpu`，但只对 `cross3` 计时；zeropoint 的 `scale[i] - scale_ref[i] > 1e-3f` 是单边，负偏差（设备更小）通过，且 `zp` 精确比较；`min/max` 独立随机可能出现 min>max，reference 与 device 同实现所以仍可能 PASS（`benchmarks/Op/cross/main.cu:204-212`、`benchmarks/Op/zeropoint/main.cu:100-158`）。
- **runner 的 warmup/异常**：`Benchmark.warmup()` 不是空操作，而是完整运行一次并忽略其输出/失败；`run()` 异常分支 `res` 未赋值；对 `FAIL` 的检测是字符串 `'FAIL' in out`，如果程序输出包含 `FAIL` 的调试信息或 `FAILED` 也会判失败；regex 匹配多个值会求和，对某些会打印多次的用例可能重复计分（`tools/run_bench_cases.py:117-183`）。

## Trick / 陷阱五问速记表

| Trick/机制 | 省哪种硬件资源 | 代价与限制 | 数学/数值语义与精度影响 | 负优化/失效条件 | 所属层级 |
|---|---|---|---|---|---|
| FFT 64-thread/block + 8 元素/线程 + stride 66/72 SMEM 转置 | 64 threads 恰为 C500 一个 wave；padding 避免 bank conflict | block 仅 64 threads，每线程 8 个复数；shared 576 元素；无 twiddle 表 | 512 点 FFT，`ifft` 除 512；double 精度依赖 `exp_i` 的 cos/sin | 转置同步多；64 threads 在 1024-thread block 上限下 occupancy 受限；double shared 4.6KB | kernel/SMEM |
| FFT 计时合并 forward+inverse | 省一次单独计时循环代码 | `avg_time=total/passes` 把两个方向相加；吞吐减半 | 不改变 FFT 结果，只影响报表 | 任何调用 FFT benchmark 的 GB/s 都需除以 2 才是单方向 | host/计分 |
| gemmEx 列主序换参 | 复用 cuBLAS 列主序接口，不转置输入 | 参数顺序/lda 易错；int8 golden 用 float | `C=A×B` 行主序；fp16 `ComputeType=16F` 半精度累加 | fp16 比较用 `goldenfC` 未初始化；`cublasCreate` 未检查 | host/正确性 |
| testBlas config + `isEx/isSB` 分派 | 一套 benchmark 覆盖 FP16/BF16/I8/TF32/FP32 与 Ex/non-Ex/ batched | 12 字段读取 vs 11 字段；batched verify 不完整；BF16/I8/TF32 non-Ex exit(3) | `Time(us)` 与 `2mnk/1e9/µs*1000` 得 TFLOP/s；TF32 golden 是完整 FP32 | `init_type=1` rand 值可能超 half；`ldc>m` 漏元素 | host/计分 |
| matrixMulti `v16F32` 循环相关 | 每线程处理 16 元素，grid 2×32，无 shared | 不是矩阵乘；`N^3*2` 计分与语义错位；`ips` 单位模糊 | `sum[j]+=Σ_k a[k]*b[(j+k)%16]` 循环相关 | 任何把结果当 GEMM 的下游分析都失效 | kernel/语义 |
| attention 单 kernel 分三段 + atomicAdd | 代码简单，三阶段分别计时 | 单 float `atomicAdd` 串行化；无 max 减法；`d_query` 泄漏；流量低估 | softmax 未减 max，exp 可溢出；CPU/GPU 同错可能 PASS | 默认 n=65536,d=2048 接近 float 上限；小 d 时 kernel3 并行度低 | kernel/数值 |
| cooling 直接 Katz 冷却函数 | 一个 kernel 展示复杂 math | 负温/零温域错误；20 次 Newton；GB/s 指标不适配算力 | `1/sqrt(T)`, `exp(-c/T)`, `log(T)`；NaN 盲检 | T 范围含 0；NaN 比较 false；reference 同公式 | kernel/数值 |
| cross3 连续 3D 叉积 | 每线程连续读写 3 个元素，向量化友好 | 只测 cross3；`size_bytes` 低估 3×；fp64 不打印时间；`o_cpu` 泄漏 | 标准叉积，绝对误差 1e-3 | 流量计分偏低；只对 fp32 打印时间 | kernel/计分 |
| layout AoS 1 GiB | 每线程一棵树，代码极简 | 相邻 lane 相隔 64 KiB，非合并；1 GiB 输入超出 L2；host malloc 1 GiB | 整数累加，无浮点误差 | 带宽被非合并访存主导；输入规模受主机内存限制 | kernel/访存 |
| zeropoint 对称/零点公式 | 每线程独立处理，无同步 | 读 2 写 2 却按 1×计 MB/s；scale 单边校验；`min/max` 独立随机 | symmetric_qmin=-128/qmax=127；scale=(max-min)/254；零点中点/误差选择 | 单边误差通过；min>max 未定义但同实现 PASS | kernel/数值 |
| Memory sink 守卫 `tid > grid*block` | 意图阻止 DCE | 条件恒假；full 分配 26 GiB 但 footprint 832 MiB；single footprint 恰为 8 MiB L2 | 纯访存，无浮点 | 编译器可能消除 load；single 测 L2 而非 HBM；MiB/ms 标签 GB/s | kernel/计分 |

## 源码证据（固定 HEAD）

固定源码：`gpuBenchmark@c036397faf50b02173820f4ceba61771c473c181`。

| 文件 | 行段 | 说明 |
|---|---|---|
| `gpuBenchmark/benchmarks/common.mk:6-28` | 6-28 | 默认 nvcc/sm_80、`CC=cucc` 时 `-DMETAX_GPU_ARCH` |
| `gpuBenchmark/utils/cudaDeviceQuery.h:9-91` | 9-91 | `kWarpSize` 与 `CoreFrequency` 宏分支 |
| `gpuBenchmark/utils/gpu_timer.h:44-78` | 44-78 | `GpuTimer` 事件计时与 `stop_and_wait` |
| `gpuBenchmark/benchmarks/Compute/fft/fft1D_512.h:1-65` | 1-65 | 512 点 FFT、64-thread 映射、shared 转置 |
| `gpuBenchmark/benchmarks/Compute/fft/ifft1D_512.h:1-67` | 1-67 | IFFT 对应实现与 `/512` |
| `gpuBenchmark/benchmarks/Compute/fft/main.cu:125-215` | 125-215 | FFT 参数/计时/forward+inverse 双计 |
| `gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:27-114` | 27-114 | `cublas_gemm_ex` 类型映射与 `test_gemm` |
| `gpuBenchmark/benchmarks/Compute/gemmEx/main.cu:179-295` | 179-295 | golden 校验与 fp16 `goldenfC` bug |
| `gpuBenchmark/benchmarks/Compute/gemmEx/utils.h:7-66` | 7-66 | `performance()` 单位与 `fp16_to_fp32` |
| `gpuBenchmark/benchmarks/Compute/testBlas/testBlas.cu:33-261` | 33-261 | blasTest 基类、计时、verify、评分 |
| `gpuBenchmark/benchmarks/Compute/testBlas/testBlas.cu:281-486` | 281-486 | FP16/BF16/I8 分支与 RMSE |
| `gpuBenchmark/benchmarks/Compute/testBlas/testBlas.cu:488-686` | 488-686 | TF32/FP32、readlist、main |
| `gpuBenchmark/benchmarks/Compute/testBlas/config.txt:1-5` | 1-5 | 5 条 11 字段配置 |
| `gpuBenchmark/benchmarks/Compute/matrixMulti-f32/main.cu:13-145` | 13-145 | 循环相关 kernel、计分、verify |
| `gpuBenchmark/benchmarks/Op/attention/main.cu:10-195` | 10-195 | attention 三 kernel、计时、校验 |
| `gpuBenchmark/benchmarks/Op/cooling/main.cu:12-209` | 12-209 | Katz 冷却函数、T 范围、verify |
| `gpuBenchmark/benchmarks/Op/cross/main.cu:16-212` | 16-212 | cross3、计时、校验 |
| `gpuBenchmark/benchmarks/Op/layout/main.cu:34-160` | 34-160 | AoS 1 GiB、AoSKernel、计分 |
| `gpuBenchmark/benchmarks/Op/zeropoint/main.cu:12-174` | 12-174 | zero_point kernel、计分、单边校验 |
| `gpuBenchmark/benchmarks/Op/zeropoint/reference.h:1-63` | 1-63 | CPU reference 同公式 |
| `gpuBenchmark/benchmarks/Memory/global_load_full_block/main.cu:12-79` | 12-79 | full block footprint 与 sink 守卫 |
| `gpuBenchmark/benchmarks/Memory/global_load_single_block/main.cu:11-76` | 11-76 | single block 8 MiB footprint 与 sink |
| `gpuBenchmark/benchmarks/Algorithm/thrust_reduce/main.cu:12-91` | 12-91 | thrust reduce 计时与精确校验 |
| `gpuBenchmark/tools/run_bench_cases.py:23-183` | 23-183 | Benchmark 类、warmup/run、异常路径 |
| `gpuBenchmark/tools/run_bench_cases.py:275-343` | 275-343 | `mx-smi` GPU 名、Pool(20) 编译、结果 JSON |
| `gpuBenchmark/tools/bench_cases.yaml:1-355` | 1-355 | compute/op/memory/algorithm 用例参数与 regex |

## 未决问题与验证边界

1. **未编译、未上机**：本卡没有在 MACA 上编译 gpuBenchmark，也没有在 C500/C550/C600-U 上复跑；所有单位/缺陷均来自源码。特别是 `cudaDeviceQuery.h` 的 `CoreFrequency=1125` 与 C500 实际运行频率（文档 955 MHz / 观测 1125 MHz）的关系，需要 [C500 测量口径](../../../metax/hardware/guides/c500-measured-observations-and-methodology.md) 交叉核对。
2. **FFT 指标**：forward+inverse 双计是源码确定行为；若把 `total_time` 只除以 `2*passes`，单方向平均时间减半、GB/s 翻倍。FFT 的 `double` 默认编译（无 `-DSINGLE_PRECISION`）在 C500 上是否 burn/不稳定、`cos/sin` 的吞吐占比，需要实测。
3. **gemmEx fp16**：`goldenfC` 未初始化是否导致稳定 PASS/FAIL 取决于 `malloc` 内容；`ComputeType=16F` 是否与 MACA 的 `cublasGemmEx` 映射一致、是否支持 `CUBLAS_GEMM_DEFAULT` 的所有 algo，需查 MACA 头文件并实测。`cublasCreate` 未检查、`cublasDestroy` 缺失会导致多次运行资源累积。
4. **testBlas**：`config.txt` 第 12 字段问题当前因 `isSB=0` 不触发，但 batched 路径未经验证；`verify` 的 `CheckA/B/C` 用 float 而非目标精度，对 FP16/BF16/INT8 的 golden 语义需确认；`init_type=1` 未在 runner 使用，是否溢出 half 需另测。
5. **matrixMulti-f32**：`verifyResult` 与 kernel 同公式，无法证明 GEMM 正确；`N=1024`、`NUM_RUNS=1000`、`ips` 的 `2N^3/1000/avg_time` 单位需按 ms 换算；是否应改名/重写为真正 GEMM 需维护者决定。
6. **attention/cooling**：attention 默认 shape 是否真的溢出为 inf、CPU/GPU 是否同错 PASS，需在 C500 上打印 `exp_sum`/`dot` 极值确认；cooling 的 NaN 点数、`T=0` 是否落在采样点、`fabs` 盲检的实际 PASS 率需实测。
7. **cross/layout/zeropoint**：流量低估是静态公式可证的；实际带宽需按 3×（cross）、4×（zeropoint）、AoS 非合并（layout）修正后重算。zeropoint 的单边校验与 `min>max` 随机样本是否导致错误 PASS，需要构造用例验证。
8. **runner**：`Benchmark.warmup()` 的完整运行一次行为会 double 运行时间；异常分支 `res` 未初始化可能丢结果；`Pool(20)` 并行编译 20 个 make 进程在 C500 主机上可能争用 CPU/内存；`mx-smi` 输出 regex 只取第一个 GPU 名，多卡时无法区分。以上均未在 C500 上运行验证。
9. **C550/C600-U**：本卡平台写为 c500/c550/c600u 表示同属 gpuBenchmark 代码路径；源码没有针对 C550/C600-U 的宏/分支，实际 `kWarpSize`、`NumSM`、L2 与频率需按对应硬件卡重新校准。
