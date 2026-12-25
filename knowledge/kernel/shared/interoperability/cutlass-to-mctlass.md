---
type: Interoperability
title: 将 CUTLASS 2.x 内核迁移到 mcTlass
description: mcTlass 是 CUTLASS 2.x 派生而非全新模板设计；机械改名很小，危险在架构层——Sm80 只是模板标签、32/64-lane 混合、ldmatrix 与 cp.async 在 MACA 被关闭。
tags:
- task.migration
- task.implementation
- topic.operators
- topic.architecture
- topic.compilation
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/migration/cutlass-to-mctlass.md
  locator: wiki/migration/cutlass-to-mctlass.md
- key: repo-mctlass-readme-mx
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md#L1-L101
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
- key: public-mctlass-memory75
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm75.h#L85-L88
  locator: include/mctlass/arch/memory_sm75.h#L85-L88
- key: public-mctlass-memory80
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L44-L53
  locator: include/mctlass/arch/memory_sm80.h#L44-L53; L552-L570
- key: public-mctlass-h
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/mctlass.h#L189-L190
  locator: include/mctlass/mctlass.h#L189-L190
- key: vendor-mctlass-notimpl
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/mctlass/mctlass.h#L80-L92
  locator: 3rdparty/mcTlass/include/mctlass/mctlass.h#L80-L92
- key: vendor-mctlass-memory80
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/mctlass/arch/memory_sm80.h#L44-L46
  locator: 3rdparty/mcTlass/include/mctlass/arch/memory_sm80.h#L44-L46; L430-L452
- key: vendor-mctlass-memory
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/mctlass/arch/memory.h#L546-L602
  locator: 3rdparty/mcTlass/include/mctlass/arch/memory.h#L546-L602; L612-L672
- key: vendor-mctlass-barrier
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/mctlass/barrier.h#L62-L96
  locator: 3rdparty/mcTlass/include/mctlass/barrier.h#L62-L96
- key: mcflashinfer-pyproject
  role: constraint
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/pyproject.toml#L60-L60
  locator: pyproject.toml#L60
aliases:
- migration-cutlass-to-mctlass
- cutlass-to-mctlass
- cutlass-migration
- mctlass
- mctlass-base
- template-programming
- arch-tag
- tensorop-layout
- threadblock-mma
- warp-mma
- async-copy
- mma
- builtin
- porting
source_technology: NVIDIA CUTLASS 2.10.0 (cutlass::, Sm80)
target_technology: MetaX mcTlass 2.10.0 (mctlass::, Sm80 tag, xcore1000)
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: mechanical-rename-and-artifacts
  kind: code
  section: 机械改名与产物边界
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - repo-mctlass-readme-mx
  - public-mctlass-h
  - sdk-env
  - mcflashinfer-pyproject
  note: 公开 mcTlass 396 个头（~227,858 lines，无构建系统）与 SDK 3.8.2.6 的 652 文件不同；机械改名覆盖 include/namespace/macro/runtime 类型与 Sm80 标签；消费者可用 pyproject 映射 3rdparty/mcTlass 为 flashinfer.data.cutlass（McFlashInfer pyproject.toml:60），但这不是 NVIDIA CUTLASS 证据。
- id: disabled-primitives-and-vendor-traps
  kind: code
  section: 架构差异：ArchTag、32/64-lane 与禁用原语
  scope:
    platforms:
    - c500
  evidence:
  - public-mctlass-memory75
  - public-mctlass-memory80
  - public-mctlass-h
  - vendor-mctlass-notimpl
  - vendor-mctlass-memory80
  - vendor-mctlass-memory
  - vendor-mctlass-barrier
  locator: include/mctlass/arch/memory_sm75.h#L85-L88; 3rdparty/mcTlass/include/mctlass/arch/memory.h#L546-L602
  note: 公开/SDK/vendor 均确认 MCTLASS_LDMATRIX_ACTIVATED=0；公开 MACA_CP_ASYNC_ACTIVATED=0 且 _vmov_cp_async 存在；McFlashInfer vendored tree 的 MCTLASS_NOT_IMPLEMENTED 在 MACA 下是 printf+asm，shared_load/shared_store 是 printf-only stub，Barrier ld_acquire 返回 0、red_release 为空；mctlass.h NUM_THREADS_PER_WARP=32 与 64-lane 生产栈混用。
- id: cutlass-correctness-performance-status
  kind: doc
  section: 运行时限制与正确性、性能状态
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - exp-c500-device-query
  - flashmla-traits
  - flashattn-traits
  note: 本记录没有 mcTlass device::Gemm 端到端编译/运行或 benchmark（pending）；稀疏 MMA/int1/部分 int8 路径为
gaps: []
---
# 将 CUTLASS 2.x 内核迁移到 mcTlass

mcTlass 是 CUTLASS 2.x 的派生库，不是全新模板设计。机械移植部分（include 路径、namespace、runtime 类型）很小；危险在架构层：`Sm80` 是模板标签而非芯片身份，库内混用 32-lane 与 64-lane 线程模型，且 `ldmatrix` 与 `cp.async` 在 MACA 上被编译关闭。本页分开这些层次。术语：`verified`=有记录命令的编译/运行；`source-reported`=头文件/厂商证据无本地运行；`pending`=无编译或运行证据。

## 机械改名与产物边界

**机械改名面**（值来自旧 Wiki 对公开树的头文件分析）：

| CUTLASS 原始 | mcTlass 目标 | 备注 |
|---|---|---|
| `#include <cutlass/...>` | `#include <mctlass/...>` | 公开树 396 个头位于 `include/mctlass/` |
| `namespace cutlass` | `namespace mctlass` | 旧分析未发现残留 `cutlass`/`CUTLASS` token |
| `CUTLASS_*` 宏 | `MCTLASS_*` 宏 | 如 `MCTLASS_HOST_DEVICE`、`MCTLASS_DEVICE` |
| `cudaStream_t`、`cudaError_t`、`cudaFuncSetAttribute` | `mcStream_t`、`mcError_t`、`mcFuncSetAttribute` | MACA runtime 替换 |
| `<cutlass/cutlass.h>` 总头 | `<mctlass/mctlass.h>`（仅 runtime glue）到 GEMM 需 `<mctlass/gemm/device/gemm.h>` | `mctlass_ex.h` 需 C++17 |
| `cutlass::arch::Sm80` | `mctlass::arch::Sm80` | 标签仍表示“MACA tensor-op 路径”，不是 Ampere |

消费者 McFlashInfer 通过 `pyproject.toml:60` 把包 `flashinfer.data.cutlass` 指向 `3rdparty/mcTlass` 以复用构建路径；这是构建便利，不是 NVIDIA CUTLASS 存在或被调用的证据。

**产物边界：**

| 产物 | 内容 | 用途 |
|---|---|---|
| 公开 `MetaX-MACA/mcTlass` 分支 2.20.2，`3d125cdd` | 396 个头、约 227,858 行；无 CMake/examples/tests；README 写 “MCTLASS 2.10 - August 2022” | 模板结构与历史；非编译真源 |
| 已安装 SDK 3.8.2.6 `include/mctlass` | 旧审计记录 652 个 mctlass 文件（650 `.h` + 2 `.hpp`）加 `mctlassEx` 头；大量 MACA 专用文件 | 编译时真源（本任务本地无 SDK 头，仅有 header manifest） |
| 三个 attention consumer vendored `mctlass/` | 旧记录约 546–547 include 文件（475 `mctlass/` + 71 `cute/`），与公开 396 头差异大；是独立 fork | 消费者类型层；不能与公开/SDK 混用 |

公开树是 CUTLASS 2.10.0 谱系快照（2.10/2.11 边界），`version.h` 在旧审计中为 2.10.0；分支 `2.20.2` 是打包标签，不是更新的一代。393/396 公开头来自 NVIDIA CUTLASS 谱系；SDK 与公开树的详细差异见 [lang-mctlass](../guides/mctlass.md)。

## 架构差异：ArchTag、32/64-lane 与禁用原语

**ArchTag 不是芯片：** 公开树没有 `xcore` 标签；MACA 下 `Sm80` 被强制启用：

```cpp
#if defined(__MACA_ARCH__)
#define MCTLASS_ARCH_MMA_SM80_ENABLED
#include "__clang_maca_mma_functions.h"
#endif
```

芯片选择在外部：`--offload-arch=xcore1000` 或 `xcore1500`。`mctlass::arch::Sm80` 只选 MACA tensor-op 模板族，不能说明是 C500/C550/C600；头文件名或 kernel 名不是芯片证据。

**32/64-lane 混合模型**：硬件 wave 已变为 64 线程，但并非所有 CUTLASS 原语都转换：

- 64-lane 侧：`warp::WarpSize<OpClassTensorOp>::value = 64`、`kThreadCount = 64 * WarpCount`、`lane_idx = threadIdx.x % 64`。
- 32-lane 残留：公开 `mctlass.h:189` 的 `NUM_THREADS_PER_WARP = 32`；`MmaTensorOp::kThreadCount = 32`（旧记录）；共享内存 thread map 常把一个 64-thread wave 建模为两个 32-lane 半区；旧记录称 10 个 kernel 类仍按 `32 * WarpCount` 启动线程（含 `gemm_batched`、`gemm_splitk_parallel`、`sparse_gemm` 与两个 conv kernel）。
- 反例：把 `% 32`、`0xffffffff` mask 或 32-element shuffle 带入 warp 级代码，可能只算半个 wave 或得到错误 fragment。

**被禁用的 `ldmatrix` 与 `cp.async`**：

```cpp
// include/mctlass/arch/memory_sm75.h:85,88
#define MCTLASS_LDMATRIX_ACTIVATED 0
#define MCTLASS_LDMATRIX_SUPPORTED 0

// include/mctlass/arch/memory_sm80.h:44-45
#if defined(__MACA_ARCH__) //mctlass not support cp_async now
  #define MACA_CP_ASYNC_ACTIVATED 0
#endif
```

- `arch::ldsm<>` 在公开头中受 `#if defined(MCTLASS_LDMATRIX_ACTIVATED)` 包围（关闭），否则走 `MCTLASS_NOT_IMPLEMENTED` 回退；kernel 到达此处不会真正加载矩阵 fragment。
- 公开 `arch::cp_async<Size,...>` 的 `CacheOperation::Always` 回退为同步 `*dst = *src` 或零填；`cp_async_fence()`/`cp_async_wait<N>()` 为空（公开 `memory_sm80.h:552-570`）；基于它们的 pipeline 即使源码看起来异步，实际是同步。
- `MmaMultistage` 用 `__builtin_mxc_arrive`/`__builtin_mxc_barrier` 与硬编码 arrival count 替代 cp.async pipeline，部分路径使用 `__builtin_mxc_load_global_async128` 寄存器暂存（旧记录）。

**Vendored-tree 陷阱**（以下在本地固定 McFlashInfer `3rdparty/mcTlass@4d23f89f` 重新核对；FlashMLA/flashattn 具体行号来自旧 Wiki 源码阅读，本任务未检出其对应 pin）：

- **`MCTLASS_NOT_IMPLEMENTED()` 在 MACA 下是 printf + `asm(";maca not implemented;\n")`**（`3rdparty/mcTlass/include/mctlass/mctlass.h:80-92` 的 `__MACA_ARCH__` 分支），不是 SDK 的 `assert(0)`；因此“未实现”回退会打印并继续（前提是 MXCC 接受该 asm 为语句，这是未决编译问题）。不要把它当断言。
- `arch/memory_sm80.h:44-46` 强制 `CUDA_CP_ASYNC_ACTIVATED 0`；`cp_async`/`cp_async_zfill` 退化为同步 copy，`cp_async_fence`/`cp_async_wait` 为空（`:430-452`）；`cp_async_nan<16,...>` 调 `MCTLASS_NOT_IMPLEMENTED`（`:187-219` 等）。
- `arch/memory.h` 的 `shared_load<2/4/8/16>`（`:546-602`）与 `shared_store`（`:612-672`）是 printf-only stub：asm 在 `#if 0` 内，既不读也不写目标，调用者得到陈旧共享数据而非错误。
- `mctlass::Barrier` 在 MACA 下不工作：`ld_acquire` 返回 0、`red_release` 为空（`barrier.h:62-96`），因此 `wait_lt`/`wait_eq` 可能永久自旋，`arrive_inc` 不递增。
- 旧 Wiki 记录 FlashMLA/flashattn 两个 vendor 树在 69 文件切片 61/69 字节一致，唯一行为差异是 flashattn `numeric_conversion.h` 对 `__MACA_ARCH__ == 1600` 开放 fast bf16 转换。
- **实用规则**：用活跃的 MACA 原语替换 `cp_async`/`ldsm`；不要依赖 `Barrier`/`Semaphore` 做排序。

**`_vmov_cp_async` 与 `__builtin_mxc_ldg_b*_bsm` 是两代接口，不可混用：**

| 路径 | 位置 | 形式 | 激活条件 |
|---|---|---|---|
| `_vmov_cp_async` | 公开 mcTlass `arch/memory_sm80.h:52-53`（asm 标签 `llvm.mxc.cp.async.global.to.shared`） | extern device 函数，参数 `(shared dst, global src, 0, bytes)` | 仅 `CacheOperation::Builtin`；旧审计称 SDK 无此声明 |
| `__builtin_mxc_ldg_b32/b64/b128_bsm[_predicator]` | 已安装 SDK 头与更新的 consumer/CuTe fork（mcoplib `Hgemm_common.cuh` 实际使用） | 编译器 builtin，global→shared 可选 predicate | 当前消费者活跃路径；TileLang `memcpy_async` 下沉目标 |

针对公开 2.10 写的 `_vmov_cp_async` 代码不能直接指向 SDK（需切到 builtin family，编译检查 `pending`）；两种形式都不会自动等待，需要配合 `__builtin_mxc_arrive_gvmcnt`/barrier 并核对目标 SDK 的签名与 arrival count（`pending`）。

## 编译差异

- **头根**：`$MACA_PATH/include` 提供 `<mctlass/...>` 与 CuTe 路径；公开 clone 只有 `include/mctlass/`。
- **编译器**：`mxcc -x maca -std=c++17`；`mctlass_ex.h` 无 C++17 失败；本机记录 mxcc 1.0.0 (890c70f3aa)、MACA 3.8.2.6。
- **目标**：C500 用 `--offload-arch=xcore1000`，xcore1500 用 `xcore1500`；不要用 `-arch=sm_80`。
- **消费者 flags 不可移植**：FlashMLA/flashattn 的 `-mllvm -metaxgpu-*`（如 `-metaxgpu-mmasched=true`、`-metaxgpu-disable-bsm-offset=0`）需匹配 SDK/编译器版本，否则 `pending`。
- **无构建面**：公开 mcTlass 无 CMake/Makefile/examples/tests；只有消费者构建证据，属于消费者而非库。
- **无快速语法门**：旧记录 mxcc 1.0.0 无 `-fsyntax-only`/`-dM`，需真实编译并记录。

## 运行时限制与正确性、性能状态

| 限制 | 值 | 范围 |
|---|---|---|
| Wave size | 64 threads | C500 运行查询 |
| 共享内存 | 64 KiB/AP 与 /block | C500 运行查询 |
| 动态 smem 上限（FlashMLA） | xcore1000 64 KiB，xcore1500 128 KiB | consumer 策略（source-reported） |
| AP 数 | 104 | C500 运行查询 |
| 线程/block | 1024 | C500 运行查询 |
| MMA 几何 | 每 16×16 tile 一个 64-thread wave | source-reported |
| 剩余舞台数 | 不超过 64 KiB 预算 | McFlashInfer grouped GEMM 在 smem≥147968 B 时选 4 stage，否则 2（旧记录）；C500 默认 128×256×64 多 stage f16 tile 放不下 |

**正确性状态：**

| 项目 | 状态 | 依据 |
|---|---|---|
| 公开树编译并运行 GEMM | `pending` | 本记录未尝试，且无构建文件 |
| SDK `device::Gemm` 编译/运行 | `pending` / 已知负向实验 | 旧记录无端到端成功；C500 Base `device::Gemm` 负向实验见 [lang-mctlass](../guides/mctlass.md) |
| FlashMLA/flashattn attention kernel | `source-reported` | vendor 标志与 traits 在树内，本任务未重跑 |
| f16 `GemmShape<16,8,16>` | `source-reported` 风险 | 调 16×16×16 builtin 且只复制 `results[0..3]` |
| 稀疏 MMA / int1 / binary / 26 个 int8/int4/binary `Mma` 体 | 不可用 | 旧记录为 `#if 0` 禁用；Sm70 MMA 仍发 NVIDIA `mma.sync.m8n8k4.*` |

half-MMA 调度方法（`frontHalfMma`、`laterHalfMma` 等 6 个）存在的原因是硬件 MMA 为 16×16 而 CUTLASS 形状常为 16×8；这是最高风险的 silent wrong result 区域。lane mask、`% 32` 与 shuffle 改动属于正确性改动，不是风格调整。

**性能状态**：本记录**没有 mcTlass `device::Gemm` 实测 benchmark**，不要声称迁移带来加速。常被混淆的两个测量属于其他路径：
- TileLang 0.1.9+maca BF16 512³：0.0387 ms = 6.944 TFLOPS，对比 torch 0.0223 ms = 12.053 TFLOPS（C500）；该路径发 `__builtin_mxc_mma_16x16x16bf16`、不走 mcTlass `gemm_ss`。
- gpuBenchmark FP32 matmul：0.291439 ms = 7.37 TFLOPS（C500）；不同 dtype/库/形状，不可比。

移植后需按精确配置（dtype、layout、M/N/K、tile、stages、epilogue）做带 warmup/重复的基准，并记录 mxcc、SDK、driver 与选中的 kernel 实例化。

## 适用性与生产前待确认

| 场景 | 建议 |
|---|---|
| 稠密 f16/bf16 GEMM，显式 `GemmShape<16,16,16>`，tile 适配 64 KiB | 支撑最好路径；编译/运行 `pending` |
| 稠密 GEMM 用 CUTLASS 默认 `16x8x16` | 意图经 half-MMA 桥接编译；正确性风险高；`pending` |
| INT8 GEMM | 检查 `#if 0` 集合与 SDK 的 i8 特化；若干形状不可用；`pending` |
| 稀疏 / int1 / binary GEMM | 不支持 |
| Conv / reduction / transform | 存在但大多未改；逐模块验证 `pending` |
| xcore1500 专用特性（LDS transpose） | 只在较新 bundled CuTe fork，不在公开 2.10 |

**待确认：** (1) 用 SDK 3.8.2.6 `-std=c++17 --offload-arch=xcore1000` 编译一个 `device::Gemm` 并对 CPU/torch 参考运行；(2) 用非平凡 K 循环验证 f16 `16x8x16` 截断结果行为；(3) 替换端口中的 `cp_async`/`ldsm` 并确认等待链；(4) 确认配置真正选中的 `MmaMultistage` 特化已实现（多个形状是 stub/禁用）；(5) 记录形状与 stage 的基准前，不作性能声明。

## 参考与旧链接

- 旧 Wiki 页面：[cutlass-to-mctlass](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/migration/cutlass-to-mctlass.md)（`migration-cutlass-to-mctlass`）
- 相关卡：[lang-mctlass](../guides/mctlass.md)、[api-mctlass-device-gemm](../../mctlass/apis/mctlass-device-gemm.md)、[api-mctlass-arch-mma](../../mctlass/apis/mctlass-arch-mma.md)、[api-mctlass-threadblock-mma](../../mctlass/apis/mctlass-threadblock-mma.md)、[technique-async-copy-maca](../optimizations/async-copy-maca.md)、[hw-c500](../../../metax/hardware/guides/c500.md)、[migration-cuda-to-maca](cuda-to-maca.md)、[migration-tilelang-cuda-to-maca](tilelang-cuda-to-maca.md)
- 旧来源：`repo-mctlass-readme-mx`、`sdk-maca-3-8-2-6`、`repo-flashmla-kernel-traits`、`repo-flashattn-kernel-traits`、`exp-c500-device-query`、`doc-metax-mxmaca-language-compiler`
- 结构化字段（溯源）：`confidence: source-reported`、`reproducibility: snippet`、`prerequisites`：CUTLASS 2.x 源码或具体 GEMM 配置（dtype/layout/tile）、`$MACA_PATH/include` 的 MACA SDK 头与可用 mxcc、同形状正确性参考。
