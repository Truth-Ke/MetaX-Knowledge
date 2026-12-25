---
type: Interoperability
title: 将 CUDA C++ 内核迁移到 MACA
description: CUDA 兼容 C++ 能在 MACA 编译，但成功编译不等于移植；需处理 64-lane wave、MACA 内建、64 KiB 共享内存预算与被禁用的 NVIDIA PTX 路径。
tags:
- task.migration
- task.implementation
- task.validation
- topic.architecture
- topic.data_movement
- topic.compilation
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-22'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/migration/cuda-to-maca.md
  locator: wiki/migration/cuda-to-maca.md
- key: exp-c500-device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L1-L117
  locator: sources/experiments/exp-c500-device-query.md#L1-L117
- key: sdk-env
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md#L1-L80
- key: doc-mxmaca-language-compiler
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-mxmaca-language-compiler.md#L1-L34
  locator: sources/docs/metax-mxmaca-language-compiler.md#L1-L34
- key: doc-c500-architecture
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L1-L41
  locator: sources/docs/metax-c500-architecture.md#L1-L41
- key: doc-c500-hw-limitations
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-hw-limitations.md#L1-L31
  locator: sources/docs/metax-c500-hw-limitations.md#L1-L31
- key: repo-maca-samples-readme
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/maca-samples/readme.md#L1-L20
  locator: sources/repos/maca-samples/readme.md#L1-L20
- key: flashmla-traits
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/kernel-traits.md#L1-L25
  locator: sources/repos/flashmla/kernel-traits.md#L1-L25
- key: flashattn-traits
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashattn/kernel-traits.md#L1-L21
  locator: sources/repos/flashattn/kernel-traits.md#L1-L21
- key: gpubenchmark
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/gpuBenchmark/readme.md#L1-L31
  locator: sources/repos/gpuBenchmark/readme.md#L1-L31
- key: exp-gpubenchmark-matmul
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-gpubenchmark-matmul.md#L1-L29
  locator: sources/experiments/exp-c500-gpubenchmark-matmul.md#L1-L29
- key: public-mctlass-memory80
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L45-L53
  locator: include/mctlass/arch/memory_sm80.h#L45-L53; L191-L206
- key: public-mctlass-memory75
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm75.h#L85-L85
  locator: include/mctlass/arch/memory_sm75.h#L85-L85
- key: code-mcoplib-ptx
  role: constraint
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/dsv3_fused_a_gemm.cu#L75-L666
  locator: op/vllm/dsv3_fused_a_gemm.cu#L75-L666
- key: code-mcoplib-mla-headers
  role: primary
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/include/fused_mla_impl.cuh#L1-L4
  locator: op/sglang/include/fused_mla_impl.cuh#L1-L4; rms_norm.cuh#L1; rotary_emb.cuh#L1; bmm.cuh#L1; mma_common.cuh#L1
- key: code-mcoplib-builtins
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/Hgemm_common.cuh#L20-L90
  locator: op/vllm/quantization/gptq/Hgemm_common.cuh#L20-L90
- key: mooncake-maca-h
  role: implementation
  snapshot: mooncake-3e626f20
  resource: https://github.com/kvcache-ai/Mooncake/blob/3e626f202eeeabf6ee542f43f07e2e9b1f43068b/mooncake-transfer-engine/include/gpu_vendor/maca.h#L1-L167
  locator: mooncake-transfer-engine/include/gpu_vendor/maca.h#L1-L167
- key: mooncake-cuda-alike
  role: implementation
  snapshot: mooncake-3e626f20
  resource: https://github.com/kvcache-ai/Mooncake/blob/3e626f202eeeabf6ee542f43f07e2e9b1f43068b/mooncake-transfer-engine/include/cuda_alike.h#L15-L35
  locator: mooncake-transfer-engine/include/cuda_alike.h#L15-L35
- key: mooncake-maca-ops
  role: implementation
  snapshot: mooncake-3e626f20
  resource: https://github.com/kvcache-ai/Mooncake/blob/3e626f202eeeabf6ee542f43f07e2e9b1f43068b/mooncake-transfer-engine/include/transport/device/maca/maca_ops.cuh#L1-L43
  locator: mooncake-transfer-engine/include/transport/device/maca/maca_ops.cuh#L1-L43
aliases:
- migration-cuda-to-maca
- cuda-to-maca
- cuda-migration
- maca
- metax
- cuda-cpp
- mxcc
- porting
- migration
- wave64
- shared-memory
- builtin
- async-copy
- mma
- limitations
source_technology: CUDA C++ (nvcc, sm_80)
target_technology: MACA C++ (mxcc, xcore1000)
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: cuda-port-mapping
  kind: doc
  section: 代码差异总览
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - exp-c500-device-query
  - sdk-env
  - public-mctlass-memory80
  - public-mctlass-memory75
  - code-mcoplib-builtins
  locator: sources/experiments/exp-c500-device-query.md#L57-L117; include/mctlass/arch/memory_sm80.h#L45-L53
  note: 迁移需把 32-lane warp 改为 64-lane wave、用 __MACA_ARCH__ 守卫、替换 cp.async/ldmatrix/mma.sync；公开 mcTlass 证实 MACA_CP_ASYNC_ACTIVATED=0、_vmov_cp_async 与 MCTLASS_LDMATRIX_ACTIVATED=0；mcoplib 实际使用 __builtin_mxc_ldg_b*_bsm 与 __builtin_mxc_mma_16x16x16bf16。
- id: cuda-port-ptx-trap
  kind: code
  section: 编译差异与 PTX 陷阱
  scope:
    platforms:
    - c500
  evidence:
  - code-mcoplib-ptx
  - doc-mxmaca-language-compiler
  - old-wiki
  locator: op/vllm/dsv3_fused_a_gemm.cu#L75-L666
  note: mcoplib 的 dsv3_fused_a_gemm.cu 仍含 mma.sync/cp.async/mbarrier/griddepcontrol PTX；经 CUDA bridge 编译不等于原生 MACA 支持；mxcc 目标/记录要求见编译差异。
- id: cuda-port-status-and-perf
  kind: doc
  section: 正确性状态、性能状态与待确认项
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - repo-maca-samples-readme
  - flashmla-traits
  - flashattn-traits
  - gpubenchmark
  - exp-gpubenchmark-matmul
  note: 本记录中 CUDA→MACA 迁移没有已测加速比；C500 参考基线为 gpuBenchmark FP32 matmul 7.37 TFLOPS、只读 1558 GB/s、d2d 679/1358 GB/s（单机方法学限制）；64-lane shuffle/cp.async builtin/ldmatrix 替换等仍为 pending/source-reported。
- id: mcoplib-mla-extension-notes
  kind: code
  section: mcoplib 独立扩展注意事项
  scope:
    platforms:
    - c500
  evidence:
  - code-mcoplib-mla-headers
  locator: op/sglang/include/fused_mla_impl.cuh#L1-L4; rms_norm.cuh#L1; rotary_emb.cuh#L1; bmm.cuh#L1; mma_common.cuh#L1
  note: 在 mcoplib 39511c53，fused_mla_impl.cuh 包含 rms_norm.cuh、rotary_emb.cuh、bmm.cuh；rms_norm.cuh/rotary_emb.cuh/bmm.cuh 无 include guard，而 mma_common.cuh 以
- id: cuda-to-maca-runtime-symbol-map
  kind: code
  section: Runtime API 符号对照与差异
  scope:
    platforms:
    - c500
  evidence:
  - mooncake-maca-h
  - mooncake-cuda-alike
  - mooncake-maca-ops
  locator: mooncake-transfer-engine/include/gpu_vendor/maca.h#L1-L167; mooncake-transfer-engine/include/cuda_alike.h#L15-L35; mooncake-transfer-engine/include/transport/device/maca/maca_ops.cuh#L1-L43
  note: 固定 Mooncake@3e626f20 的 USE_MACA 消费者经 cuda_alike.h 包含 gpu_vendor/maca.h，后者包含 <mcr/maca.h>/<mcr/mc_runtime.h>/<mcr/mc_runtime_api.h> 并给出一批 CUDA Runtime/Driver 别名；该文件不含 cudaStreamAddCallback、cudaLaunchHostFunc、cudaLaunchKernel、cudaModuleLaunchKernel、cudaStreamBeginCapture/EndCapture、cudaMallocAsync/cudaFreeAsync 的别名；maca_ops.cuh 称 cu-bridge 不能可靠编译 CUDA 路径的 PTX acquire/release/barrier，改用 __threadfence_system() 与 volatile/__syncthreads 实现。
gaps: []
---
# 将 CUDA C++ 内核迁移到 MACA

CUDA 兼容 C++ 可以在 MACA 上编译，但 `mxcc` 编译成功不是移植完成。C500 的执行模型（64-lane wave）、内建指令集、64 KiB 共享内存预算以及被禁用的 NVIDIA PTX 路径同时影响正确性与性能。本页记录变化点、C500 已验证项、`pending` 项与反例。术语：`verified` = 有记录命令的编译/运行；`source-reported` = 头文件/厂商证据无本地运行；`pending` = 无编译或运行证据。

## 原始实现（CUDA）与目标形态（MACA）

典型 CUDA reduction/async-copy 代码假设 32-lane warp、NVIDIA `cp.async` 与 `-arch=sm_80`：

```cpp
// CUDA, nvcc -arch=sm_80
__global__ void reduce32(const float* __restrict__ x, float* out) {
  float v = x[blockIdx.x * blockDim.x + threadIdx.x];
  for (int off = 16; off > 0; off >>= 1)                 // 32-lane warp
    v += __shfl_down_sync(0xffffffffu, v, off);
  if ((threadIdx.x & 31) == 0) out[blockIdx.x] = v;
}
__device__ void stage(float* smem, const float* gmem) {
  __pipeline_memcpy_async(smem, gmem, 16);
  __pipeline_commit();
  __pipeline_wait_prior(0);
}
```

同一源码还可能出现 `ldmatrix`、`mma.sync`、`mbarrier` 与 inline PTX；这些是 NVIDIA ISA 契约，不是可移植语言特性。目标形态是由 `mxcc`（或 `cucc` bridge）为 C500 `xcore1000` 编译的兼容 C++：修改 wave 宽度、用 `__MACA_ARCH__` 守卫设备路径，并替换或验证每条 PTX 路径：

```cpp
// MACA, mxcc -x maca --offload-arch=xcore1000
__global__ void reduce64(const float* __restrict__ x, float* out) {
  float v = x[blockIdx.x * blockDim.x + threadIdx.x];
  for (int off = 32; off > 0; off >>= 1)                 // 64-lane wave
    v += __shfl_down_sync(0xffffffffffffffffULL, v, off);
  if ((threadIdx.x & 63) == 0) out[blockIdx.x] = v;
}
```

64-lane mask 形式是目标写法，但该 SDK 的 `__shfl_*_sync` 是否接受 64 位 mask 并生成正确 codegen 为 `pending`；在信任 block 归约前必须用 wave-reduction 单测验证。

## 代码差异总览

| 领域 | CUDA 原始 | MACA 目标 | 状态 |
|---|---|---|---|
| Warp/wave | 32 lane；mask `0xffffffff`；offset 16..1 | 64 lane；全 wave mask；offset 32..1；`threadIdx.x % 64` | wave size 实测；具体移植 `pending` |
| 设备守卫 | `#if defined(__CUDACC__)` | `#if defined(__MACA_ARCH__)`；值 1000/1008（C500 家族）、1500（C600/xcore1500）、1600（C600U） | `source-reported`（消费者源码可见） |
| 构建标志 | `-arch=sm_80`、`-gencode` | `--offload-arch=xcore1000`（或 xcore1500）；`-x maca` | 标志记录；逐核构建 `pending` |
| 共享内存 | NVIDIA 架构相关 | C500 每 AP 与每 block 65536 B | 设备查询 verified |
| Async copy | `cp.async` + commit/wait groups | mcTlass 的 GPU 路径关闭；使用 `__builtin_mxc_ldg_b*_bsm[_predicator]` + arrive/barrier | 公开头文件确认关闭；实际路径 `pending` |
| 矩阵加载 | `ldmatrix`/`ldmatrix.trans` | 公开 `MCTLASS_LDMATRIX_ACTIVATED 0`；经 layout map 共享加载 | 公开源码确认；替代正确性 `pending` |
| MMA | 32-lane `mma.sync.m16n8k16`、`wgmma`、TMA | 每 16×16 tile 64-thread wave；`__builtin_mxc_mma_16x16x16bf16`/`f16`/`tf32`/`i8`/`f64` | `source-reported` |
| Barrier | `__syncthreads`、`mbarrier` | `__syncthreads`；mcTlass 主循环用 `__builtin_mxc_arrive`+`__builtin_mxc_barrier` | `source-reported` |

**最小 async-copy 替换（说明机械改名为何失败）：**

```cpp
// CUDA: asynchronous, hardware-managed commit/wait
__pipeline_memcpy_async(&smem[i], &gmem[i], 16);
__pipeline_commit();
__pipeline_wait_prior(0);

// Installed SDK 3.8.2.6, generic CacheOperation::Always path (old-wiki header audit):
// MACA_CP_ASYNC_ACTIVATED == 0, so the cp.async asm is compiled out and the
// fallback is a synchronous element copy.
smem[i] = gmem[i];
// __syncthreads() before the first read

// Installed SDK 3.8.2.6, CacheOperation::Global/Builtin path (old-wiki audit):
// __builtin_mxc_ldg_b{32,64,128}_bsm[_predicator](dst_smem, src_gmem, ...);
// __builtin_mxc_arrive_gvmcnt(0);
// __builtin_mxc_barrier();

// Public MetaX-MACA/mcTlass 2.20.2 (fixed clone, NOT the installed SDK):
// MACA_CP_ASYNC_ACTIVATED 0 (memory_sm80.h:45) and cp_async<..., Builtin>
// calls `_vmov_cp_async` (asm symbol at :52-53, call at :197), not a synchronous copy.
```

注意：同步 fallback 是旧 Wiki 记录的已安装 SDK 通用 `CacheOperation::Always` 特化行为，不要把所有公开 mcTlass copy 都标成同步；公开头文件的 `_vmov_cp_async` 已由固定 clone 核对（`arch/memory_sm80.h:45-53,197`）。内建签名与 arrival count 是 ABI 细节，不是语言文档：检查实际 SDK 头并记录精确调用，不要从别的 kernel 抄计数。参见 `technique-async-copy-maca` 的 wait/barrier 链。

## 编译差异与 PTX 陷阱

- **驱动**：用 `mxcc` 替代 `nvcc`；本机环境为 `mxcc 1.0.0 (890c70f3aa)`、MACA 3.8.2.6（旧 Wiki 另记 LLVM 19.1.3，未在本地重跑）。`cucc` bridge 接受 CUDA 形态源码，但 `cucc`/`mxcc`/`mxgpu_llvm` 名称与职责不同，必须记录编译二进制者。
- **目标标志**：不要复用 `-arch=sm_80`；C500 用 `--offload-arch=xcore1000`。C500 torch 报告 compute capability 8.0，是 MACA 兼容号，不是 NVIDIA SM 8.0 特性等价。
- **设备宏**：设备代码用 `__MACA_ARCH__`；`USE_MACA` 是构建标志。`__MACA__` 仅在部分 mcTlass host/device 宏管道中出现（`defined(__MACA__) && defined(__clang__)`），不是通用后端标记，mcoplib/attention 设备分支未使用，别用它守卫设备代码。
- **PTX 与 NVRTC**：PTX/NVRTC 支持有限。能经 CUDA bridge 编译的 inline PTX 块不是原生 MACA 支持证明。`mcoplib/op/vllm/dsv3_fused_a_gemm.cu` 仍含 `mma.sync`（L75）、`cp.async`（L94）、`mbarrier`（L127 起）、`griddepcontrol`（L335/L666），应视为独立编译路径并逐条验证。
- **无快速语法门**：旧记录 `mxcc 1.0.0` 不提供 `-fsyntax-only`/`-dM`，需真实编译；成功编译仍不是正确性结果。
- **产物留存**：保存 `mxcc --version`、目标、include 路径与完整命令，随性能数字一起记录；mcTlass 的编译真源是 SDK header manifest，不是公开仓库。

## 运行时限制（C500）与冲突口径

| 限制 | 值 | 证据 |
|---|---|---|
| AP/GPU | 104 | 设备查询 verified |
| Wave size | 64 threads | 设备查询 verified |
| 线程/AP、线程/block | 2048 / 1024 | 设备查询 verified |
| 共享内存 | 65536 B/AP 与 /block | 设备查询 verified |
| 寄存器 | 131072×32-bit/AP | 设备查询 verified |
| L2 | 8 MiB | 设备查询 verified |
| HBM 带宽 | 1843.2 GB/s 由时钟/位宽推算；实测只读 1558 GB/s | `inferred` + gpuBenchmark |
| 每 wave 寄存器上限 | 256 MTREG、104 STREG | `source-reported` |
| 4 PEU/AP、8 resident waves/PEU、32 banks×4 B | 微架构细节 | `source-reported` |

**冲突需保留**：
- 旧优化指南一处写“每 block 最大 16 KB 共享内存”，与运行时查询 65536 B 冲突；C500 使用运行时值，不要把 16 KiB 说法传播出去。
- HBM 在不同工作台文档中写作 1.2、1.55 与约 1.8 TB/s；时钟/位宽算术给出 1843.2 GB/s，但不是实测上限；roofline 应使用实测吞吐。
- Private Memory 虽在每线程地址空间却位于片外，spill 代价高；per-wave MTREG 上限是硬约束。占用率公式 `min(floor(2048/mtreg), floor(800/streg))` 只是 C550 家族继承起点，需在 C550 重测。

## 正确性状态、性能状态与待确认项

| 项目 | 状态 | 依据 |
|---|---|---|
| vectorAdd/sharedMemory/stream/asyncMemcpy 样本 | C500 `verified` | maca-samples 用 `-x maca --maca-path=/opt/maca` 编译，部分运行 |
| 64-lane reduction / shuffle mask | `pending` | 本记录无编译/运行；须验证 mask 变体 |
| `cp.async` → 内建替换 | `pending` | 仅头文件/源码证据；arrival count 对 ABI 敏感 |
| `ldmatrix` 替换 | `pending` | 公开 mcTlass 关闭该宏；fallback 共享加载正确性未测 |
| MMA 内建移植（`16x16x16bf16`） | `source-reported` | TileLang 发射、mcTlass 映射；逐核结果未重跑 |
| 使用 MACA atom 的 attention kernel | `source-reported` | FlashMLA/flashattn traits 在其 vendor 环境编译，未在此重跑 |

每个移植 kernel 必须覆盖全零、混合符号、极值、NaN/Inf、非对齐/尾部与异常 stride；cosine 相似度不足，需比较误差分布。

**性能状态：** 本记录**没有已测的 CUDA→MACA 迁移加速比**，不要声称。可用 C500 数据仅是基线而非移植结果：

| 测量 | C500 值 | 位置/限制 |
|---|---|---|
| FP32 matmul（gpuBenchmark） | 0.291439 ms，7.37 TFLOPS | `exp-c500-gpubenchmark-matmul`；库实现值，非峰值 |
| d2d memcpy | 679 GB/s 单向；1358 GB/s 读写 | `gpubenchmark`；推算 1843 GB/s 的 74% |
| 只读 global load | 1558 GB/s | 推算峰值的 84% |
| thrust_reduce i32 | 1464 GB/s | 单次方法学 |

gpuBenchmark 做 10 次 warmup 与 event 均值计时，建议锁频但未实现、未绑定设备；单次数值视为中等置信度。移植后应在同一主机、同形状、带 warmup/重复与完整编译记录重新基准。

## 适用性与待确认项

| Kernel 类型 | 建议 |
|---|---|
| Elementwise、reduction、transpose、normalization | 改 wave 宽度与 mask 后验证；是较好候选，但在测试前为 `pending` |
| 使用 MMA 的 GEMM/attention | 走 mcTlass/TileLang/mcTriton 重建，不要手搬 `mma.sync`；`pending` |
| 使用 `cp.async` 的流水 | 换成 MACA 内建路径与显式 wait；测试前 `pending` |
| 依赖 TMA、`wgmma`、`ldmatrix`、`mbarrier` | 非源码兼容移植，需重设计数据搬运 |
| 依赖 inline PTX | 逐块重新编译验证或改用内建；`pending` |

**生产前待确认：** (1) 编译运行 64-lane reduction 并记录可用的 shuffle mask；(2) 用 `__builtin_mxc_ldg_b128_bsm` 编译一个 stage 并用 cycle trace 证明 copy/compute overlap；(3) 对一个 tile 确认 `ldmatrix` 替代产生相同 fragment；(4) 在与移植相同的主机重跑 gpuBenchmark 内存与 FP32 matmul，记录 median 而非单次。

## mcoplib 独立扩展注意事项

在 mcoplib 固定 pin `39511c53f37e309128284b5fd0097cbe3ee721de` 核实（`op/sglang/include/`）：

- `fused_mla_impl.cuh:1-3` 包含 `rms_norm.cuh`、`rotary_emb.cuh`、`bmm.cuh`；`bmm.cuh:1` 包含 `mma_common.cuh`。
- `rms_norm.cuh`、`rotary_emb.cuh`、`bmm.cuh` 顶部没有 `#pragma once`/include guard；`mma_common.cuh:1` 有 `#pragma once`（旧 Wiki 曾称它也无 guard，实际无问题）。因此每个翻译单元只 include `fused_mla_impl.cuh` 一次，避免重复定义。
- 旧记录还提示：在 `torch.utils.cpp_extension.load` 默认 module 模式下，即使分发使用 `TORCH_LIBRARY` 也需提供 `PYBIND11_MODULE` 入口；若 KDA 构建日志目录同时包含 runner 与哈希，后续验证/基准阶段应保留这些文件。该次构建记录不在本知识库中；MLA overflow 实验是独立结果。

## Runtime API 符号对照与差异

Runtime 声明与行为以本仓 Runtime 入口为准：[Runtime API 调用顺序](../../../runtime/maca/guides/runtime-api-overview.md)、[设备管理](../../../runtime/maca/apis/device-management.md)、[内存管理](../../../runtime/maca/apis/memory-management.md)、[Stream](../../../runtime/maca/apis/stream.md)、[Event](../../../runtime/maca/apis/event.md)、[内核启动](../../../runtime/maca/apis/launch.md)、[流回调与错误通知](../../../runtime/maca/apis/stream-callback.md) 与 [C500 端到端 smoke](../../../runtime/maca/examples/device-stream-copy-event-smoke.md)。本节只补**固定消费者** `kvcache-ai/Mooncake@3e626f202eeeabf6ee542f43f07e2e9b1f43068b` 中 `USE_MACA` 分支的符号对应与可核验差异。

**直接结论**：该固定消费者覆盖设备/内存/流/事件/同步与错误状态等常用别名，但没有启动、流回调/主机函数、图捕获和流序分配别名；已有别名中也有名称相似但目标不同的映射（如 RDMA/VMM 属性）。迁移时应按 `maca.h` 和本仓 Runtime 卡逐项核对，不要把整张表当作可直接全局替换的保证。

**包含与头文件差异**（`mooncake-transfer-engine/include/cuda_alike.h:15-16`；`gpu_vendor/maca.h:3-6`）：

- CUDA 分支包含 `<cuda.h>` / `<cuda_runtime.h>`；MACA 分支包含 `gpu_vendor/maca.h`，其再包含 `<mcr/maca.h>`、`<mcr/mc_runtime.h>`、`<mcr/mc_runtime_api.h>`（MACA 运行时构建还提供 `MCdevice`/`MCdeviceptr`/`MCcontext`/`MCmodule`/`MCstream`/`MCevent` 等驱动层 typedef，见 `mcr/maca.h:5-19`）。
- `cuda_alike.h:31-35` 的 `#if` 仅在未定义 `USE_HIP`、`USE_MUSA`、`USE_MLU`、`USE_UBSHMEM`、`USE_MACA`、`USE_SUNRISE`、`USE_SUPA` 时成立，该默认/CUDA 分支把 `GPU_PREFIX` 设为 `"cuda:"`（未列入排除条件的 `USE_HYGON`/`USE_COREX` 分支也会进入此条件）；MACA 分支使用 `maca.h:9` 的 `"maca:"`（`cuda_alike.h:15-16` 包含 `gpu_vendor/maca.h`）。因此“设备字符串仍显示 cuda”与“运行时使用 MACA 前缀”可能在不同层同时出现，判断归属要看编译宏与头文件。

**该固定消费者映射的 Runtime 符号**（`gpu_vendor/maca.h:14-166`）：

| CUDA 名称 | MACA 名称 | 备注/差异 |
|---|---|---|
| `cudaGetDeviceCount` / `cudaGetDevice` / `cudaSetDevice` | `mcGetDeviceCount` / `mcGetDevice` / `mcSetDevice` | 同名参数语义；见 [设备管理](../../../runtime/maca/apis/device-management.md) |
| `cudaDeviceGetAttribute` / `cudaDevAttrMultiProcessorCount` | `mcDeviceGetAttribute` / `mcDeviceAttributeMultiProcessorCount` | 属性枚举前缀为 `mcDeviceAttribute*`（不是 `mcDevAttr*`） |
| `cudaDeviceSynchronize` | `mcDeviceSynchronize` | 返回码为 `mcError_t` |
| `cudaMalloc` / `cudaFree` | `mcMalloc` / `mcFree` | 字节单位；见 [内存管理](../../../runtime/maca/apis/memory-management.md) |
| `cudaHostAlloc` / `cudaMallocHost` | `mcMallocHost` | CUDA 的 `cudaHostAlloc` 在 MACA 统一到 `mcMallocHost`；`cudaHostAllocDefault/Mapped/Portable/WriteCombined` 映射到 `mcMallocHost*` |
| `cudaMemcpy` / `cudaMemcpyAsync` / `cudaMemset` / `cudaMemsetAsync` | `mcMemcpy` / `mcMemcpyAsync` / `mcMemset` / `mcMemsetAsync` | `cudaMemcpyKind` 与 `cudaMemcpy*` 方向枚举逐项映射到 `mcMemcpy*` |
| `cudaStreamCreate` / `WithFlags` / `Destroy` / `Query` / `Synchronize` / `WaitEvent` / `NonBlocking` / `PerThread` | `mcStreamCreate` / `mcStreamCreateWithFlags` / `mcStreamDestroy` / `mcStreamQuery` / `mcStreamSynchronize` / `mcStreamWaitEvent` / `mcStreamNonBlocking` / `mcStreamPerThread` | 见 [Stream](../../../runtime/maca/apis/stream.md) |
| `cudaEventCreate` / `WithFlags` / `Destroy` / `Record` / `Query` / `Synchronize` / `ElapsedTime` / `DisableTiming` | `mcEventCreate` / `mcEventCreateWithFlags` / `mcEventDestroy` / `mcEventRecord` / `mcEventQuery` / `mcEventSynchronize` / `mcEventElapsedTime` / `mcEventDisableTiming` | 见 [Event](../../../runtime/maca/apis/event.md) |
| `cudaGetLastError` / `cudaGetErrorString` / `cudaError_t` / `cudaSuccess` | `mcGetLastError` / `mcGetErrorString` / `mcError_t` / `mcSuccess` | `mcGetLastError` 读取即清零、`mcPeekAtLastError` 读取不清零；固定消费者 `maca.h:75-166` 未把 `cudaPeekAtLastError` 映射到 `mcPeekAtLastError`（CUDA 运行时本身有 `cudaPeekAtLastError`）；见 [流回调与错误通知](../../../runtime/maca/apis/stream-callback.md) |
| `cudaFuncAttributes` / `cudaFuncGetAttributes` | `mcFuncAttributes` / `mcFuncGetAttributes` | `maca.h:144-153` 以 C++ 内联模板包装函数指针重载 |
| `cudaHostGetDevicePointer` | `mcHostGetDevicePointer` | `maca.h:155-165` 以 C++ 内联模板包装 |
| `cuDeviceGet` / `cuDeviceGetAttribute` / `cuGetErrorString` / `cuMem*` 系列 | `mcDeviceGet` / `mcDeviceGetAttribute` / 内联 `cuGetErrorString`→`mcGetErrorString` / `mcMem*` | 驱动层映射在 `maca.h:14-73`；`cuGetErrorString` 固定返回 `CUDA_SUCCESS`（即 `mcSuccess`），调用方需用 `err_str` 输出判断 |

**该固定消费者中未出现的别名（不要把“未出现”当作“不存在”，也不要在迁移中假设可直接替换）**：

- `cudaStreamAddCallback`、`cudaLaunchHostFunc`、`cudaLaunchKernel`、`cudaModuleLaunchKernel`、`cudaStreamBeginCapture`、`cudaStreamEndCapture`、`cudaMallocAsync`、`cudaFreeAsync` 在 `mooncake-transfer-engine/include/gpu_vendor/maca.h` 中均无别名（grep 计数为 0）。其中流回调/主机函数/错误状态边界见 [流回调与错误通知](../../../runtime/maca/apis/stream-callback.md)，启动控制见 [内核启动](../../../runtime/maca/apis/launch.md)。
- `maca.h:53-54` 把 `CU_DEVICE_ATTRIBUTE_GPU_DIRECT_RDMA_WITH_CUDA_VMM_SUPPORTED` 映射到 `mcDeviceAttributeHandleTypePosixFileDescriptorSupported`（与第 65-66 行 `CU_DEVICE_ATTRIBUTE_DMA_BUF_SUPPORTED` 同一目标属性），名称并非字面对应；涉及 RDMA/VMM 能力查询时应回查 SDK 头文件而非依赖该别名。
- `maca_ops.cuh:1-5` 的注释明确：“MACA's cu-bridge compiler accepts CUDA-like intrinsics, but does not reliably compile the PTX acquire/release/barrier instructions used by the CUDA path.” 该固定消费者因此用 `__threadfence_system()` + `volatile` 指针读写、`atomicAdd` + `__threadfence_system()` 与 `__syncthreads()` 实现 acquire/release/线程同步，而不是搬运 PTX；这与上文“编译差异与 PTX 陷阱”一致，但只是该消费者自身的选择，不是对所有 kernel 的通用结论。

**来源与边界**：以上仅绑定 `Mooncake@3e626f202eeeabf6ee542f43f07e2e9b1f43068b` 的三份文件（快照 `mooncake-3e626f20`，Apache-2.0）；Runtime API 的签名、返回码与 C500 实机行为分别见 Runtime 各卡，不在本节重复声明。

## 参考与旧链接

- 旧 Wiki 页面：[cuda-to-maca](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/migration/cuda-to-maca.md)（`migration-cuda-to-maca`）
- 相关卡：[lang-cuda-cpp-maca](../guides/cuda-cpp-maca.md)、[lang-mxcc](../guides/mxcc.md)、[lang-mctlass](../guides/mctlass.md)、[hw-c500](../../../metax/hardware/guides/c500.md)、[hw-maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)、[technique-async-copy-maca](../optimizations/async-copy-maca.md)、[technique-wave-reduction](../optimizations/wave-reduction.md)、[migration-cutlass-to-mctlass](cutlass-to-mctlass.md)、[migration-tilelang-cuda-to-maca](tilelang-cuda-to-maca.md)
- 旧来源：`exp-c500-device-query`、`sdk-maca-3-8-2-6`、`doc-metax-mxmaca-language-compiler`、`doc-metax-c500-architecture`、`doc-metax-c500-hw-limitations`、`repo-maca-samples-readme`、`repo-flashmla-kernel-traits`、`repo-flashattn-kernel-traits`
- 结构化字段（溯源）：`confidence: source-reported`、`reproducibility: snippet`、`prerequisites`：具备 MACA 3.8.2.6 + mxcc 1.0.0 的 C500 主机（或记录自身证据的新 SDK）、拥有 CUDA 源码而非仅 cubin、移植前固定正确性参考与 benchmark 形状。
