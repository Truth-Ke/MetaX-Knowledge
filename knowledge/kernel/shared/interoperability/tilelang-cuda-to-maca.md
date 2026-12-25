---
type: Interoperability
title: 将 TileLang CUDA 内核迁移到 MACA 目标
description: TileLang 在 MACA 上保留同一 Python tile DSL，但 target、64-lane warp、64 KiB 共享内存与 async-copy API 随版本变化；记录已验证 BF16 路径、三版本 API 边界与性能反例。
tags:
- task.migration
- task.implementation
- topic.compilation
- topic.operators
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/migration/tilelang-cuda-to-maca.md
  locator: wiki/migration/tilelang-cuda-to-maca.md
- key: repo-tilelang-metax-maca-backend
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tilelang-metax/maca-backend.md#L1-L23
  locator: sources/repos/tilelang-metax/maca-backend.md#L1-L23
- key: sdk-env
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md#L1-L80
- key: exp-c500-device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L57-L117
  locator: sources/experiments/exp-c500-device-query.md#L57-L117
- key: doc-compiler
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-mxmaca-language-compiler.md#L1-L34
  locator: sources/docs/metax-mxmaca-language-compiler.md#L1-L34
- key: exp-tilelang-gemm
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-tilelang-bf16-gemm.md#L1-L64
  locator: sources/experiments/exp-c500-tilelang-bf16-gemm.md#L1-L64
- key: artifact-readme
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/tilelang/bf16_gemm_512/README.md#L1-L27
  locator: artifacts/examples/tilelang/bf16_gemm_512/README.md#L1-L27
- key: repo-op-optimization-tilelang-build
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/op_optimization/tilelang-build.md#L1-L20
  locator: sources/repos/op_optimization/tilelang-build.md#L1-L20
- key: repo-tileops-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tileops-metax/README.md#L1-L30
  locator: sources/repos/tileops-metax/README.md#L1-L30
- key: tileops-local-pyproject
  role: constraint
  snapshot: practice-tileops-86be53a7
  resource: https://gitee.com/metax-maca/TileOPs-Metax/blob/86be53a72c12b8dedf31edee53683194bd7deaf2/pyproject.toml#L1-L20
  locator: pyproject.toml#L1-L20
aliases:
- migration-tilelang-cuda-to-maca
- tilelang-cuda-to-maca
- tilelang-migration
- tilelang
- maca
- lowering
- codegen
- pipeline
- async-copy
- mma
- gemm
- autotune
source_technology: TileLang CUDA target (ptx cp.async / TMA assumptions)
target_technology: TileLang MACA target (Target("maca"), xcore1000, 64-lane warp)
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: tilelang-target-diff
  kind: doc
  section: 目标与构建开关
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - repo-tilelang-metax-maca-backend
  - repo-op-optimization-tilelang-build
  - exp-c500-device-query
  note: MACA 目标注册为 64-lane warp、xcore1000、65536 B 共享内存/块、最大 1024 线程/块；构建需 USE_MACA=ON（dev 可由 CMake/SDK 路径解析），缺它历史报 Target kind "maca" is not defined；把 target="cuda" 改成 target="maca" 不是完整迁移。
- id: tilelang-async-api-generations
  kind: code
  section: Async-copy API（三代差异）
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - exp-tilelang-gemm
  - artifact-readme
  note: 旧 Wiki 记录 API 差异：安装 0.1.9+maca 与 pinned 0.1.11 的 T.maca_async_copy 需 barrier 参数，dev 0.1.15 为 barrierless；T.mxc_barrier_inst/T.mxc_arrive_gvmcnt 与 T.maca_mma 仅 dev；T.async_copy 只在 global->shared 同 dtype 时映射 memcpy_async 且不自动等待；本地约定仍未检出 tilelang-metax 源树，源码行级说法需回目标 pin 复查。
- id: tilelang-verified-boundaries
  kind: doc
  section: 运行时限制、正确性与性能状态
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - exp-tilelang-gemm
  - artifact-readme
  - sdk-env
  locator: sources/experiments/exp-c500-tilelang-bf16-gemm.md#L1-L64
  note: 仅安装 0.1.9+maca 的 BF16 512^3（64x64x64、128 线程、2 stage）在 C500 PASS：max_abs=0.125、median 0.0387 ms/6.944 TFLOPS，对比 torch 0.0223 ms/12.053 TFLOPS（0.576x）；基线 0 memcpy_async、2 个 __builtin_mxc_mma_16x16x16bf16；单 barrier 变体 PASS，alloc_maca_barrier(2) SIGFPE；pinned/dev 与 FP16/INT8/FP8/attention 未跑。
gaps: []
---
# 将 TileLang CUDA 内核迁移到 MACA 目标

TileLang 在 MACA 上保留同一套 Python tile DSL，但 target、warp 宽度、共享内存预算与 async-copy API 都是版本相关的。依赖 `ptx_cp_async`、TMA 或 32-lane warp 的 CUDA TileLang kernel 不会因为改一个字符串就变成 MACA kernel。本页记录已验证的 BF16 路径与安装 wheel、TileOPs pin、dev HEAD 间的 API 边界。注意本任务本地没有检出 `tilelang-metax` 源树；带源码行号的旧结论来自 KernelWiki 固定 wiki 快照，需在目标 pin 复查；本地可核对的是 TileOPs `pyproject.toml` 与归档实验日志。

## 原始实现（TileLang CUDA）与 MACA 目标

典型 CUDA TileLang GEMM 使用 `T.copy`、`T.Pipelined` 与 `T.gemm`；NVIDIA 后端可能把 `T.copy` 下沉为 `cp.async`，Hopper 以后可能用 TMA：

```python
import tilelang
import tilelang.language as T

@tilelang.jit(target="cuda", out_idx=[-1])
def matmul(M, N, K, block_M=64, block_N=64, block_K=64,
           dtype="bfloat16", accum_dtype="float", threads=128, num_stages=2):
    @T.prim_func
    def main(A: T.Tensor((M, K), dtype),
             B: T.Tensor((K, N), dtype),
             C: T.Tensor((M, N), dtype)):
        with T.Kernel(T.ceildiv(N, block_N), T.ceildiv(M, block_M),
                      threads=threads) as (bx, by):
            A_s = T.alloc_shared((block_M, block_K), dtype)
            B_s = T.alloc_shared((block_K, block_N), dtype)
            C_l = T.alloc_fragment((block_M, block_N), accum_dtype)
            T.clear(C_l)
            for k in T.Pipelined(T.ceildiv(K, block_K), num_stages=num_stages):
                T.copy(A[by * block_M, k * block_K], A_s)
                T.copy(B[k * block_K, bx * block_N], B_s)
                T.gemm(A_s, B_s, C_l)
            T.copy(C_l, C[by * block_M, bx * block_N])
    return main
```

MACA 目标写法：

```python
@tilelang.jit(target="maca", out_idx=[-1])   # 显式
# 或依赖自动检测（需 torch.version.hip is None 且找到 MACA SDK）
@tilelang.jit(out_idx=[-1])
```

旧 Wiki 记录的 target 注册串：

```text
maca -keys=maca,gpu -mcpu=xcore1000 -mtriple=mxc-metax-macahca -thread_warp_size=64
max_num_threads=1024, max_shared_memory_per_block=65536
```

已安装 0.1.9+maca 上测得的 BF16 GEMM 是同一 tile 程序自动检测到 MACA 后的结果，编译为原生 MACA MMA 而非 PTX。

## 目标与构建开关

```diff
- @tilelang.jit(target="cuda", out_idx=[-1])
+ @tilelang.jit(target="maca", out_idx=[-1])

- # nvcc backend; cp.async / TMA available
+ # TileLang built with USE_MACA=ON; mxcc -x maca --offload-arch=xcore1000
```

- `USE_MACA` 是构建系统 gate，不是设备代码宏。旧 Wiki 记录 dev 版本由 `cmake/BackendOptions.cmake`（ON/OFF 或 SDK 路径）解析，`cmake/FindMACA.cmake` 查找 `$MACA_PATH/lib/libmcruntime.so` 或 `/opt/maca/lib/libmcruntime.so`；TileOPs pin 版本为 ON/OFF 环境变量。
- 缺 `USE_MACA` 会出现历史失败 `Target kind "maca" is not defined`（`op_optimization` 历史记录，MACA 3.5.3.20 / TileLang `f1ca0fb9`，不是当前安装指南但仍是排障模式）；重试前清干净陈旧 build 目录。
- **Warp 与共享内存假设**：`thread_warp_size=64`，`num_warps = block_size / 64`（128 线程 = 2 warps）；旧 Wiki 记录 `src/maca/op/gemm.cc` 的 warp 划分要求 `M % 16 == 0`、`N % 16 == 0`；`max_shared_memory_per_block=65536`，64×64×64 BF16 kernel 两块 8192 B tile 双缓冲为 32768 B 可容纳，CUDA 上为 100+ KiB 设计的 tile 放不下。
- 稠密 `T.gemm` 路径用 64-lane MMA emitter；旧 Wiki 称其不假设 `ldmatrix` PTX，emitter 的 `ldmatrix_a/b` 是经 MACA index map 的向量化共享加载。不要加入 Hopper/Blackwell TMA、`wgmma`、`tcgen05` 假设。

## Async-copy API（三代差异）

旧 Wiki 记录的 API 版本表（安装 wheel / pinned / dev；本地未检出源树复核）：

| 接口 | 安装 `0.1.9+maca` | pinned `eeb2c9d` (0.1.11) | dev HEAD `d023287` (0.1.15) |
|---|---|---|---|
| `T.maca_async_copy` 签名 | `(src, dst, barrier, *, annotations)` | 同左 | `(src, dst, *, annotations)`（无 barrier） |
| `T.alloc_maca_barrier` / `T.maca_barrier_arrive_and_wait` | 有 | 有 | 有 |
| `T.mxc_barrier_inst` / `T.mxc_arrive_gvmcnt` | 无 | 无 | 有 |
| `T.maca_mma` | 无（用 `T.tvm_mfma`） | 无（用 `T.tvm_mfma`） | 有 |
| `TL_ENABLE_MACA_ASYNC_COPY_SWIZZLE_STRATEGY` | 无 | 无 | 有 |
| `T.async_copy` | 存在；MACA 映射未验证 | 存在；未验证 | 经 copy analysis 映射 `memcpy_async` |
| 生成 async 代码 | `mbar = memcpy_async<N>(...); barrier_arrive_and_wait(mbar)` | 同风格 | `memcpy_async<N>(dst, src[, pred])` + 独立 MXC wait |

- 不存在 `T.maca_memcpy_async`：`maca_memcpy_async` 是内部 TIR op `tl.maca_memcpy_async`，用户接口是 `T.maca_async_copy`。
- `T.async_copy` 的 docstring 仍描述 CUDA `ptx_cp_async`+commit；旧 Wiki 记录其在 MACA 上只对 global→shared 同 dtype copy 变成 `memcpy_async`，且**不自动加 wait**。
- 安装 wheel 上编译运行过的形式：

```python
bar = T.alloc_maca_barrier()
T.clear(C_l)
for k in T.serial(T.ceildiv(K, block_K)):
    T.maca_async_copy(A[by * block_M, k * block_K], A_s, bar)
    T.maca_barrier_arrive_and_wait(bar)      # 消费 A_s 前等待
    T.copy(B[k * block_K, bx * block_N], B_s)
    T.gemm(A_s, B_s, C_l)
```

- dev 形式（仅源码阅读，未运行）：

```python
T.maca_async_copy(A[by * block_M, k * block_K], A_s)  # 无 barrier 参数
T.mxc_arrive_gvmcnt(0)
T.mxc_barrier_inst()
```

- dev 示例 `examples/gemm/example_gemm_with_maca_async_copy.py` 在安装 wheel 上会以 `AttributeError: type object 'PassConfigKey' has no attribute 'TL_ENABLE_MACA_ASYNC_COPY_SWIZZLE_STRATEGY'` 失败；不是跨版本可移植示例。
- **版本 pin 漂移提醒**：旧 Wiki 记录 TileOPs 采用 `eeb2c9d`（0.1.11）且 KernelWiki 抓取时 `pyproject` 写 `tilelang==0.1.12`/torch 2.13；本地 TileOPs clone `86be53a7` 的 `pyproject.toml:10-11` 已改为 `torch>=2.14.0,<2.15.0`、`tilelang==0.1.15`。任何编译结果都必须带 wheel/pin 身份；三棵树相差数千文件，旧记录 MACA 子树在 pin 与 dev 间就有 47 文件 / 6776 行插入。

## 编译差异

| 项目 | CUDA 路线 | MACA 路线 |
|---|---|---|
| 编译器 | nvcc/NVRTC | 经 `tilelang/contrib/mxcc.py` 调用 `mxcc`；`mxcc -x maca` |
| 构建标志 | `USE_CUDA` | `USE_MACA=ON`（dev: ON/OFF 或 SDK 路径）；`src/maca/CMakeLists.txt` |
| 目标 | `Target("cuda")`，sm_80/sm_90 | `Target("maca")`，`mcpu=xcore1000`，`mtriple=mxc-metax-macahca` |
| 设备输出 | cubin/fatbin | `mcbin`；`target.build.tilelang_maca` |
| Include | CUDA/CUTLASS | `$MACA_PATH/include`、`tl_templates/maca/*` |
| 编译标志 | `-arch=sm_*` | `--offload-arch=xcore1000`；不要传 `-arch=sm_80` |
| 运行时 | CUDA driver API | `device_api.maca`、`profiling.timer.maca`（mcEvent） |

旧 Wiki 还记录一个 dev 树源码观察（未运行）：`tilelang/language/__init__.py` 使用 `if check_maca_availability:`（函数对象而非调用）而非 `check_maca_availability()`，在包含该模块的树里可能无条件选择 MACA dialect；视为待确认源码问题。

## 运行时限制、正确性与性能状态

| 限制 | 值 | 范围 |
|---|---|---|
| Warp size | 64 | target 注册；C500 运行查询 |
| 共享内存/块 | 65536 B | target 注册；C500 运行查询 |
| 最大线程/块 | 1024 | target 注册 |
| MMA tile | 16×16/atom；emitter `M_DIM=N_DIM=16` | MACA 稠密路径（旧记录） |
| M/N 可整除 | `M%16==0`、`N%16==0` | 旧记录 `src/maca/op/gemm.cc` |
| BF16 K atom | 16 | dtype 分发 |
| FP8 K atom | 32（若实现） | fatal-path TODO；未验证 |
| INT8 K atom | xcore1000-1499 为 16；xcore1500-1699 为 32 | 旧记录 emitter |

安装 wheel 的生成 BF16 kernel 使用 `__launch_bounds__(128, 1)`、128 线程、共享缓冲按 `(k & 1) * 4096` 双缓冲、`uint4` 加载与 `__syncthreads()`（旧 Wiki 源码阅读）。

**C500 实测（安装 0.1.9+maca，单一形状 M=N=K=512）：**

| 检查 | 结果 |
|---|---|
| 编译+JIT wall time | 原始 5.11 s（复跑 4.86 s；warm cache ~1.7 s 不可直接比较） |
| dtype/形状 | BF16 输出 (512,512) |
| max_abs_err | 0.125 |
| mean_abs_err | 3.4672e-06 |
| max_rel_err | 1.1013e-03（脚本指标为 max_abs/max\|ref\|，非逐元素最大相对误差） |
| `assert_close(rtol=2e-2, atol=2e-2)` | PASS |
| 生成 MMA | 2× `__builtin_mxc_mma_16x16x16bf16` |
| 基线 async copy | 0 `memcpy_async`，0 `barrier_arrive_and_wait` |
| 单 barrier 显式变体 | PASS；1 `memcpy_async`，max_abs_err 0.125 |
| `alloc_maca_barrier(2)` + `bar[0]/bar[1]` | 编译器 SIGFPE（旧记录 exit 136，core dump） |

**性能（同形状，100 次 event 计时 median）：** TileLang kernel `0.0387 ms`（min 0.0371）= `6.944 TFLOPS`；`torch.matmul` `0.0223 ms` = `12.053 TFLOPS`；TileLang/torch = `0.576x`，即 TileLang **更慢**。该 512 立方形状小且受 launch 限制，不是稳态 GEMM 判决；没有 dev/pin benchmark；gpuBenchmark FP32 matmul 0.291439 ms / 7.37 TFLOPS 是不同 dtype/库/形状，不可比。

**不能推出的结论：**
- pinned `eeb2c9d` 与 dev HEAD 未编译/运行，其编译、codegen、性能均 `pending`。
- FP16、FP8、INT8、TF32、FP64、稀疏、grouped、MoE、attention 未在 MACA 运行，`pending`；FP8 源码存在矛盾（旧记录 `AllowMacaMMA` 接受 e4m3/e5m2，而 `FatalMacaFp8MmaUnavailable` 称架构无 FP8 MMA，可能编译后 trap），视为未验证。
- 自动 pipeline `memcpy_async`（`tl.enable_async_copy`、`IsPipelineManagedMemcpyAsyncCopy`）未测试；实测 kernel 使用同步拷贝。基线是同步 `uint4` + `__syncthreads()`，正确但无重叠；源码“看起来 pipelined”不是 MACA copy/compute overlap 证据。
- 多 barrier async copy 在 0.1.9+maca 上不支持/未测；FP8 只在 SDK 文档确认指令后再测。

## 适用性与生产前待确认

| 场景 | 建议 |
|---|---|
| BF16 稠密 GEMM，64×64×64 tile，128 线程，2 stage | 在安装 0.1.9+maca 上验证正确；性能受形状限制 |
| 更大/autotune GEMM | 源码支持；测量与共享内存预算检查 `pending` |
| 显式单 barrier async copy | 已验证；使用安装/pin 版本带 barrier 参数签名 |
| dev-only `T.mxc_*` / barrierless API | 需 dev build；`pending` |
| FP8 / INT8 / TF32 / FP64 | `pending`；FP8 矛盾且可能不可用 |
| Attention / MLA / MoE / grouped GEMM | 有示例但未在 MACA 运行；`pending` |
| 依赖 TMA 或 `wgmma` 的 CUDA kernel | 不可移植；需为 MACA MMA/copy 路径重设计 |

**待确认：** (1) 构建/安装已知 SHA 的 TileLang 并记录 wheel/源码身份；(2) 对更大 BF16 GEMM（如 4096 立方与 decode 形状）带 warmup/重复与完整编译记录做 sweep；(3) 运行 dev async pipeline（`T.mxc_arrive_gvmcnt`/`T.mxc_barrier_inst`）并用 trace 证明 overlap；(4) 测 FP16/INT8 `T.gemm`，仅在 SDK 文档确认指令后测 FP8；(5) 复测多 barrier 分配（0.1.9+maca 下编译器崩溃）。

## 参考与旧链接

- 旧 Wiki 页面：[tilelang-cuda-to-maca](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/migration/tilelang-cuda-to-maca.md)（`migration-tilelang-cuda-to-maca`）
- 相关卡：[lang-tilelang-maca](../guides/tilelang-maca.md)、[lang-mctlass](../guides/mctlass.md)、[technique-async-copy-maca](../optimizations/async-copy-maca.md)、[kernel-flash-attention](../operators/flash-attention.md)、[hw-c500](../../../metax/hardware/guides/c500.md)、[migration-cuda-to-maca](cuda-to-maca.md)、[migration-cutlass-to-mctlass](cutlass-to-mctlass.md)
- 旧来源：`repo-tilelang-metax-maca-backend`、`sdk-maca-3-8-2-6`、`exp-c500-device-query`、`doc-metax-mxmaca-language-compiler`
- 结构化字段（溯源）：`confidence: source-reported`、`reproducibility: snippet`、`prerequisites`：MACA SDK 可用，TileLang 以 USE_MACA=ON 构建或使用安装的 0.1.9+maca wheel；记录精确 TileLang 版本（安装 wheel、pinned gitlink 或 dev HEAD 不同）；具备 torch 参考与固定形状用于正确性。
