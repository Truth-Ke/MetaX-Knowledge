---
type: Guide
title: MXMACA C++ 编程指南要点：assume/expect、launch_bounds、Warp Vote/Match、WMMA、Cooperative Groups、memcpy_async、内联汇编
description: 从所引来源材料的 MXMACA C++ 编程指南摘录 V03 提取性能相关语言特性：编译器提示内建、__launch_bounds__、#pragma unroll、64-lane shuffle/vote/match、wmma fragment 形状、Cooperative Groups、cg::memcpy_async、内联汇编、device 动态分配与性能注意事项；未在已安装 SDK 头或编译探针复核，范围限 C500。
tags:
- task.implementation
- task.lookup
- task.optimization
- topic.architecture
- topic.compilation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-cpp-guide-hints
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-programming-guide.md#L5-L48
- key: a4k-cpp-guide-launch-unroll
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-programming-guide.md#L51-L78
- key: a4k-cpp-guide-warp-wmma
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-programming-guide.md#L81-L135
- key: a4k-cpp-guide-cg-asm
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-programming-guide.md#L138-L191
- key: a4k-cpp-guide-perf-notes
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/arch/mxmaca-programming-guide.md#L193-L210
aliases:
- MXMACA C++ 编程指南
- mxmaca-programming-guide
- __launch_bounds__
- wmma fragment
- memcpy_async
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: compiler-hints-and-launch-bounds
  kind: doc
  section: 编译器提示、启动界限与循环展开
  scope:
    platforms: c500
  evidence:
  - a4k-cpp-guide-hints
  - a4k-cpp-guide-launch-unroll
  note: __builtin_assume_aligned(const void* exp, size_t align[, integral offset]) 让编译器假设指针对齐（例 __builtin_assume_aligned(ptr, 32) 或 (ptr,32,8) 表示 (char*)res-8 按 32 对齐）；__builtin_assume(bool) 假设表达式为真，运行时不成立则行为未定义；__builtin_expect(long exp, long c) 提供分支预测提示；__builtin_unreachable() 标记不可达路径。__launch_bounds__(maxThreadsPerBlock, minBlocksPerMultiProcessor) 让编译器由 maxThreadsPerBlock 派生寄存器上限以保证该数量线程可驻留多处理器，超限会降低寄存器使用（以更多 Local Memory 或指令为代价）提升 occupancy；minBlocksPerMultiProcessor 可选。`#pragma unroll` 完全展开（循环次数常量时）、`#pragma unroll 4` 展开因子 4、`#pragma unroll 1` 不展开；编译器默认展开小次数循环。
- id: warp64-shuffle-vote-match-wmma
  kind: doc
  section: 64-lane Warp 集合操作与 WMMA
  scope:
    platforms: c500
  evidence:
  - a4k-cpp-guide-warp-wmma
  note: C500 warp=64，C++ 指南提供 __shfl_sync(mask,var,srcLane,width)、__shfl_up_sync/down_sync/xor_sync（width 必须是 2 的幂且 ≤ warpSize(64)；width<warpSize 时 warp 分成子组独立操作），mask 为 64 位（示例 0xFFFFFFFFFFFFFFFF）。Warp Vote：__all_sync/__any_sync/__ballot_sync（返回 64 位掩码，第 N 位对应 predicate(N)）/__activemask()（返回活跃线程 64 位掩码）。Warp Match：__match_any_sync(mask,value) 返回同值线程掩码；__match_all_sync(mask,value,pred) 全部相同则 pred=true。Warp Matrix：wmma::fragment<matrix_a/matrix_b/accumulator,...>、wmma::load_matrix_sync、wmma::mma_sync(c,a,b,c)、wmma::store_matrix_sync；支持形状 16×16×16、32×8×16、8×32×16。
- id: cooperative-groups-async-asm-dynamic
  kind: doc
  section: Cooperative Groups、memcpy_async、内联汇编与动态分配
  scope:
    platforms: c500
  evidence:
  - a4k-cpp-guide-cg-asm
  note: 'Cooperative Groups：cg::this_thread_block()（thread_block）、cg::this_grid()（grid_group）、tiled_partition（将 block 分 tile）、coalesced_group（由当前活跃线程创建显式组）；cg::sync(group) 提供比 __syncthreads() 更细粒度同步。cg::memcpy_async 示例：`auto dest = cg::memcpy_async(group, smem, global_ptr, sizeof(T) * n); ... cg::wait(dest);` 用于计算期间后台 Global↔Shared 拷贝。内联汇编示例 `asm volatile("add_u32 %0, %1, %2" : "=r"(result) : "r"(a), "r"(b));`，汇编中可直接使用 C500 ISA 指令如 ldg_b128、mma、barrier。Device 侧支持 malloc/free 动态分配，Per-Thread 与 Per-Thread-Block 两种模式；示例在 kernel 内 malloc(sizeof(int)*100) 后 free。'
- id: performance-notes-and-boundaries
  kind: doc
  section: 性能注意事项与来源边界
  scope:
    platforms: c500
  evidence:
  - a4k-cpp-guide-perf-notes
  - a4k-cpp-guide-warp-wmma
  note: 性能注意事项 7 条：每 kernel 寄存器越少，多处理器可驻留线程/block 越多→occupancy 越高；device 自动变量默认在寄存器但编译器可能放 Local Memory 导致瓶颈；__syncwarp() 可替代 __syncthreads() 做 warp 内同步、开销更低；全局/共享内存建议 16 字节对齐；kernel 边界有隐式状态无效化与潜在性能影响；主动用 __launch_bounds__ 帮助寄存器分配；C500 warp size=64，warp-sync 代码不可硬编码 32。来源为 PDF V03 摘录，未在已安装 SDK 头文件/编译探针复核；wmma 形状、cg::memcpy_async、device malloc/free、__syncwarp 语义需实机/头文件验证；本卡只覆盖来源明确提到的 C500，不推断 C550/C600U。
- id: common-misuses
  kind: doc
  section: 常见误用与反例
  scope:
    platforms: c500
  evidence:
  - a4k-cpp-guide-hints
  - a4k-cpp-guide-warp-wmma
  - a4k-cpp-guide-perf-notes
  note: 反例：__builtin_assume 传入运行时可能为假的表达式（来源明确说明行为未定义）；shuffle/vote 使用 32 位掩码或 width 非 2 的幂/大于 64（C500 warp=64 会漏线程或行为不符合预期）；把 __syncwarp() 与 __syncthreads() 混用（前者只同步 warp 内）；把自动变量/launch bounds 限制误认为必然提升性能（可能 spill 到 Local Memory 或以指令换寄存器）；在非 16 字节对齐地址上按最佳性能假设做宽访存；把来源 PDF 摘要当作已安装 SDK 已验证的 API 契约。
---
**直接结论**：把来源 PDF 摘录当性能语言特性线索，不要当作已安装 SDK 的 API 契约；C500 上 warp=64，shuffle/vote mask 必须覆盖 64 位，`__builtin_assume` 假值会触发未定义行为。使用 `wmma`、`cg::memcpy_async`、device `malloc/free` 或 `__syncwarp()` 前需用 SDK 头与编译探针核对；语言迁移对照跳转 [cuda-cpp-maca](cuda-cpp-maca.md)，SIMT/warp=64 硬件事实跳转 [maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)。

## 编译器提示、启动界限与循环展开

本卡摘录所引来源材料的 MXMACA C++ 编程指南 V03 中与性能相关的语言特性；原文声明完整 API 参考应查原始 PDF，且本卡未在已安装 SDK 头或编译探针上复核。

### 编译器优化提示函数

| 函数 | 语义（来源原文） | 示例/风险 |
|---|---|---|
| `__builtin_assume_aligned(const void *exp, size_t align)` / `(exp, align, <integral> offset)` | 让编译器假设指针至少按 `align` 字节对齐，帮助生成更优向量化访存 | `__builtin_assume_aligned(ptr, 32)`；`(ptr, 32, 8)` 表示 `(char*)res - 8` 按 32 字节对齐 |
| `__builtin_assume(bool exp)` | 让编译器假设布尔表达式为 true，消除分支并优化路径 | **运行时不成立则行为未定义** |
| `__builtin_expect(long exp, long c)` | 提示分支预测信息，指导代码布局 | 用于 likely/unlikely 分支 |
| `__builtin_unreachable()` | 告知编译器某路径不可达，消除死代码与控制流 | 不得给可达路径使用 |

### Launch Bounds

```cpp
__global__ void
__launch_bounds__(maxThreadsPerBlock, minBlocksPerMultiProcessor)
MyKernel(...)
{
    ...
}
```

- `maxThreadsPerBlock`：每个 Block 最大线程数；编译器据此派生寄存器使用上限，确保该数量线程可驻留在多处理器上。
- `minBlocksPerMultiProcessor`（可选）：期望驻留在每个多处理器上的最小 Block 数量。
- 当寄存器使用超过上限时，编译器会降低寄存器使用，代价是更多 Local Memory 或指令，从而提升 Occupancy。

### 循环展开

```cpp
#pragma unroll          // 完全展开（循环次数为常量时）
#pragma unroll 4        // 展开因子 4
#pragma unroll 1        // 不展开
```

编译器默认展开小次数循环；`#pragma unroll` 可指示展开任意循环；常量循环完全展开可消除循环开销并启用更多指令级优化。

## 64-lane Warp 集合操作与 WMMA

### Warp Shuffle

| 函数 | 说明 |
|---|---|
| `__shfl_sync(mask, var, srcLane, width)` | 从 srcLane 取 var 广播 |
| `__shfl_up_sync(mask, var, delta, width)` | 从 laneID - delta 取值 |
| `__shfl_down_sync(mask, var, delta, width)` | 从 laneID + delta 取值 |
| `__shfl_xor_sync(mask, var, laneMask, width)` | 从 laneID ^ laneMask 取值 |

- `width` 必须是 2 的幂且 `≤ warpSize`（C500 为 64）；若 `width < warpSize`，Warp 被拆成独立操作的子组。
- `mask` 指定参与线程；C500 使用 64 位掩码（示例 `0xFFFFFFFFFFFFFFFF`）。

### Warp Vote / Match

| 函数 | 说明 |
|---|---|
| `__all_sync(mask, predicate)` | 所有参与线程 predicate 非零则返回非零 |
| `__any_sync(mask, predicate)` | 任一参与线程 predicate 非零则返回非零 |
| `__ballot_sync(mask, predicate)` | 返回 64 位掩码，第 N 位 = predicate(N) |
| `__activemask()` | 返回当前 Warp 活跃线程的 64 位掩码 |
| `__match_any_sync(mask, value)` | 返回 Warp 内具有相同 value 的线程掩码 |
| `__match_all_sync(mask, value, pred)` | 所有线程 value 相同则 pred 设为 true |

### WMMA

```cpp
wmma::fragment<wmma::matrix_a, 16, 16, 16, half, wmma::row_major> a_frag;
wmma::fragment<wmma::matrix_b, 16, 16, 16, half, wmma::col_major> b_frag;
wmma::fragment<wmma::accumulator, 16, 16, 16, float> c_frag;
wmma::load_matrix_sync(a_frag, A_ptr, lda);
wmma::load_matrix_sync(b_frag, B_ptr, ldb);
wmma::mma_sync(c_frag, a_frag, b_frag, c_frag);
wmma::store_matrix_sync(C_ptr, c_frag, ldc, wmma::mem_row_major);
```

来源列出的支持矩阵形状：16×16×16、32×8×16、8×32×16。API 语义以来源摘要为准，使用前建议用已安装 SDK 头文件核对模板参数与 layout 约束。

## Cooperative Groups、memcpy_async、内联汇编与动态分配

### Cooperative Groups

| 组类型 | 粒度 | 说明 |
|---|---|---|
| `thread_block` | Block | 隐式组，`cg::this_thread_block()` |
| `grid_group` | Grid | 隐式组，`cg::this_grid()` |
| `tiled_partition` | Warp/SubWarp | 将 Block 分割为 Tile |
| `coalesced_group` | 任意 | 从当前活跃线程创建显式组 |

同步：`cg::sync(group)` 提供更细粒度同步控制，可替代 `__syncthreads()`。

### memcpy_async

```cpp
auto dest = cg::memcpy_async(group, smem, global_ptr, sizeof(T) * n);
// ... 计算独立工作 ...
cg::wait(dest);
```

来源说明其用于在计算期间后台进行 Global ↔ Shared Memory 数据传输；但 API 确切签名与支持范围未对 SDK 头核对。

### 内联汇编与动态 Global 内存

```asm
asm volatile("add_u32 %0, %1, %2" : "=r"(result) : "r"(a), "r"(b));
```

汇编中可直接使用 C500 ISA 指令，如 `ldg_b128`、`mma`、`barrier`。Device 侧支持动态内存分配（示例在 `__global__` 内 `malloc(sizeof(int) * 100)` 后 `free`），来源说明支持 Per-Thread 与 Per-Thread-Block 分配模式。

## 性能注意事项与来源边界

1. 每个 Kernel 使用寄存器越少，多处理器可驻留的 Thread/Block 越多 → 提升 Occupancy。
2. Device 侧自动变量默认放在寄存器，但编译器可能放入 Local Memory（显存），造成性能瓶颈。
3. `__syncwarp()` 可替代 `__syncthreads()` 用于 Warp 内同步，开销更低。
4. 全局和共享内存建议按 **16 字节对齐** 以获得最佳性能。
5. Kernel 边界带来隐式状态无效化和潜在性能影响。
6. 使用 `__launch_bounds__` 主动帮助编译器优化寄存器分配。
7. C500 上 Warp Size 为 64，编写 Warp-Synchronize 代码时不可硬编码为 32。

**来源与验证边界**：

- 来源是所引来源材料的 markdown 摘录，自述提取自 `曦云系列_通用计算 GPU_MXMACAC++编程指南_CN_V03.pdf`；本卡没有原始 PDF 或 SDK 头文件交叉核对，也没有编译/实机探针。
- 其中 C500 warp=64、16 字节对齐、warp shuffle/vote 的 64 位掩码等是来源针对 C500 的陈述；不要把本卡外推到 C550/C600U 或未列出的产品，也不要把 PDF 摘要当成已安装 SDK 的完整 API 契约。
- 与其他卡的关系：C++ 语言迁移与执行模型见 [cuda-cpp-maca](cuda-cpp-maca.md)；SIMT/warp=64 的硬件事实见 [maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)；内建函数目录见 [maca-builtins](maca-builtins.md)。

## 常见误用与反例

- **对齐假设不等于实际对齐**：`__builtin_assume_aligned` 只提供编译器假设，若实际指针对齐不满足，生成的宽访存可能错位或越界；应像 [vector-access-boundary-fault](../runbooks/vector-access-boundary-fault.md) 一样在尾部/未对齐路径准备 fallback。
- **`__builtin_assume` 不是运行时检查**：表达式为假时行为未定义，不能用来替代输入验证或边界 guard。
- **warp 掩码不是默认 32 位**：C500 warp=64，shuffle/vote 的 mask 必须覆盖 64 个 lane；沿用 32 位掩码或把 `width` 设为非 2 的幂会破坏同步/归约语义，参见 [warp-lane-assumption](../runbooks/warp-lane-assumption.md) 与 [wave64-partial-mask](../runbooks/wave64-partial-mask.md)。
- **同步范围混淆**：`__syncwarp()` 只保证 warp 内同步，不能替代跨 warp 的 block-level barrier；`cg::sync(group)` 的 group 粒度同样是契约的一部分。
- **`__launch_bounds__` 可能反效果**：强制寄存器上限会让编译器把值 spill 到 Local Memory 或增加指令；应先用编译报告/性能测试验证，而不是把它当作无条件加速开关。
- **未核对 SDK 就把来源示例当可编译代码**：`cg::memcpy_async` 的返回类型/参数、`wmma` 支持形状、device `malloc/free` 的分配模式都需在目标 SDK 头/探针上确认；来源明确标注未做该核对。

**来源**：卡片通过 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录相对路径/SHA256/行数，不复制源仓大表或源码。
