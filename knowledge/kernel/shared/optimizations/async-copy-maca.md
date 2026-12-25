---
type: Optimization
title: MACA 上的异步 global-to-shared 拷贝
description: 多阶段主循环需要不占寄存器、不阻塞到数据真正使用时的 global→shared 传输；MACA 上并非 NVIDIA cp.async，存在公开/consumer 的 _vmov_cp_async 与 SDK builtin 两条路径及 arrive/barrier 链。
tags:
- task.optimization
- task.implementation
- task.debugging
- topic.data_movement
- topic.memory
- topic.compilation
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/async-copy-maca.md
  locator: wiki/techniques/async-copy-maca.md
- key: sdk-env
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md#L1-L80
- key: doc-gemm-optimization
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-gemm-optimization.md#L1-L22
  locator: sources/docs/metax-gemm-optimization.md#L1-L22
- key: doc-kernel-optimization
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L1-L28
  locator: sources/docs/metax-kernel-optimization.md#L1-L28
- key: c500-guide
  role: supporting
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L736-L949
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L736-L949
- key: public-mctlass-memory80
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L44-L53
  locator: include/mctlass/arch/memory_sm80.h#L44-L53; L417-L455; L552-L570
- key: public-mctlass-multistage
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L600-L645
  locator: include/mctlass/gemm/threadblock/mma_multistage.h#L600-L645
- key: code-mcoplib-builtins
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/quantization/gptq/Hgemm_common.cuh#L20-L90
  locator: op/vllm/quantization/gptq/Hgemm_common.cuh#L20-L90; kernel/utils.cuh#L146-L153
- key: vendor-cute-copy80
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/3rdparty/mcTlass/include/cute/arch/copy_sm80.hpp#L39-L41
  locator: 3rdparty/mcTlass/include/cute/arch/copy_sm80.hpp#L39-L41; L129-L152; L159-L181
- key: code-mcoplib-ptx
  role: constraint
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/dsv3_fused_a_gemm.cu#L75-L666
  locator: op/vllm/dsv3_fused_a_gemm.cu#L75-L666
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
- key: mcflashinfer-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcflashinfer/README.md#L1-L99
  locator: sources/repos/mcflashinfer/README.md#L1-L99
aliases:
- technique-async-copy-maca
- async-copy-maca
- async-copy
- async-dma
- software-pipeline
- double-buffering
- barrier
- shared-memory
- gemm
- attention
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- pipeline-stalls
- shared-memory-pressure
- runtime-error
- low-throughput
claims:
- id: async-copy-paths
  kind: code
  section: 两条路径与底层机制
  scope:
    platforms:
    - c500
  evidence:
  - public-mctlass-memory80
  - vendor-cute-copy80
  - code-mcoplib-builtins
  - sdk-env
  - old-wiki
  locator: include/mctlass/arch/memory_sm80.h#L44-L53; 3rdparty/mcTlass/include/cute/arch/copy_sm80.hpp#L39-L41
  note: 公开 mcTlass 在 __MACA_ARCH__ 下定义 MACA_CP_ASYNC_ACTIVATED=0、声明 _vmov_cp_async(asm llvm.mxc.cp.async.global.to.shared)，Builtin 路径通过它拷贝（Global 回退同步，cp_async_fence/wait 为空）；McFlashInfer vendored cute 在 copy_sm80.hpp:39 用 && 0 关闭 CUTE_ARCH_CP_ASYNC_SM80_ENABLED，MACA_CP_ASYNC_CACHEGLOBAL 调 _vmov_cp_async 而 arrive/barrier 被注释；SDK 3.8.2.6 记录改用 __builtin_mxc_ldg_b*_bsm_predicator，mcoplib 实际代码使用该 family 与 __builtin_mxc_arrive。
- id: async-copy-verification
  kind: doc
  section: 必须验证项与反例
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - public-mctlass-multistage
  - code-mcoplib-ptx
  - c500-guide
  - flashmla-traits
  note: 必须逐核验证发起线程/arrival 数、4/8/16B 粒度与对齐、swizzle 地址一致、barrier 范围、wait 位置与 stage 依赖、真实 overlap trace 及剩余 PTX 是否死代码；mcoplib dsv3_fused_a_gemm/Marlin/QServe 的原始 PTX 是独立路径，不代表 mcTlass PTX 开启；mctlass multistage 用 __builtin_mxc_arrive/barrier 替代 cp_async_wait。
- id: async-copy-chip-boundary
  kind: doc
  section: 适用芯片、形状与版本边界
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - old-wiki
  - sdk-env
  - mcflashinfer-readme
  - doc-kernel-optimization
  note: C500 路径基于公开/consumer _vmov_cp_async 与 mcoplib PTX；C600U 128 KiB/AP 属相邻芯片不可套 C500；C550 仅 xcore1000 家族继承、无运行；_vmov_cp_async 是编译器 ABI，SDK 3.8.2.6 记录无该符号，vendor 树与公开/SDK 不可混用。
gaps: []
---
# MACA 上的异步 global-to-shared 拷贝

## 问题

多阶段主循环需要一种 global→shared 传输：不消耗寄存器、在数据真正被消费前不阻塞线程。NVIDIA 上用 `cp.async` 加 commit/wait groups；MACA 情况不同，直接移植常产生静默停顿或错误结果：NVIDIA PTX 路径在 mcTlass/CuTe MACA 分支被编译关闭，而单独的 MACA builtin（公开/consumer 树中的 `_vmov_cp_async` 与 arrive/barrier 内建）承担传输。本页区分这些路径与需要验证的契约。

## 两条路径与底层机制

| 路径 | MACA 分支状态 | 同步 |
|---|---|---|
| NVIDIA PTX `cp.async.cg.shared.global`/`commit_group`/`wait_group` | 在 mcTlass/CuTe MACA 分支被禁用 | wait_group 所在的包围代码被编译掉 |
| 公开/consumer mcTlass `_vmov_cp_async` | 公开头文件与 vendored consumer 树中活跃 | `__builtin_mxc_arrive_gvmcnt`/`__builtin_mxc_arrive` + `__builtin_mxc_barrier*` |
| 已安装 SDK 3.8.2.6 Builtin | 旧审计记录 `_vmov_cp_async` 不存在，用 `__builtin_mxc_ldg_b{32,64,128}_bsm[_predicator]` | pipeline 级 arrive/barrier；Builtin 调用自身不加同步 |

**公开头文件核对（固定 clone `3d125cdd`）：**
- `include/mctlass/arch/memory_sm80.h:44-45` 在 `__MACA_ARCH__` 下定义 `MACA_CP_ASYNC_ACTIVATED 0`（注释 “mctlass not support cp_async now”）。
- `:52-53` 声明 extern device 函数 `_vmov_cp_async(..., int32_t, int32_t) __asm("llvm.mxc.cp.async.global.to.shared")`（参数：shared dst 地址空间 3、global src 地址空间 1、0、字节数 4/8/16）。
- `:417-455` 的 `cp_async<SizeInBytes, CacheOperation::Builtin>`：`#if MACA_CP_ASYNC_ACTIVATED` 内的 PTX+16B `static_assert` 是死分支；实际编译 `#else` 调 `_vmov_cp_async(..., 0, SizeInBytes)`，**live 路径没有 size 断言**（`:456-468` 另有非 pred_guard 变体）。`cp_async_fence`/`cp_async_wait`（`:552-570`）为空。
- 公开 `gemm/threadblock/mma_multistage.h:600-645` 在 MACA `CacheOperation::Builtin` 路径用 `__builtin_mxc_arrive(64*64 + 128*10)` + `__builtin_mxc_barrier()`（其它路径按 `MacaSpecialTag` 决定 `__syncthreads`），并用负 offset 复位 stage ring。
- **McFlashInfer vendored CuTe（`3rdparty/mcTlass` at `4d23f89f`）**：`cute/arch/copy_sm80.hpp:39-41` 为 `#if defined(__MACA_ARCH__) && 0`，所以 `CUTE_ARCH_CP_ASYNC_SM80_ENABLED` 永不定义；`:129-152` 的 `MACA_CP_ASYNC_CACHEGLOBAL` 调 `_vmov_cp_async`（`:144-145`），而 `__builtin_mxc_arrive(64)`/`__builtin_mxc_barrier()` 被注释（`:146-147`）；`:159-181` 的 `cp_async_fence`/`cp_async_wait` 在 gate 关闭时为空操作。`SM80_CP_ASYNC_CACHEALWAYS/CACHEGLOBAL`（`:64-127`）在 MACA 分支退化为同步赋值。旧 Wiki 还记录 FlashMLA/flashattn vendor 树在 1500/1600 XCORE gate 上有差异（本任务未检出其对应 pin，保留为旧记录）。
- **当前消费者/SDK 路径**：mcoplib `op/vllm/quantization/gptq/Hgemm_common.cuh:20-80` 使用 `__builtin_mxc_ldg_b32/64/128[_bsm][_predicator]` 与 `__builtin_mxc_stg_b*_predicator`，`:86-90` 用 `__builtin_mxc_mma_16x16x16bf16`；`kernel/utils.cuh:146-153` 定义 `arrive_gvmcnt(num)=__builtin_mxc_arrive(64+num)`、`arrive_bsmcnt(num)=__builtin_mxc_arrive(4096+128*num)`、`barrier=__builtin_mxc_barrier_inst`、`barrier_all/bsm/inst=barrier_ex(0/1/2)`。旧 Wiki 记录 SDK `mctlass/maca_kernel_utils.hpp:6-7` 也有同样 arrive 定义；SDK 3.8.2.6 的 `/opt/maca/include/cute/arch/copy_sm80.hpp` 被旧审计记录为同步 store（本任务本地无 SDK，无法复核）。
- **consumer 完整链（旧 Wiki 源码阅读，flashattn `8f27984`）**：copy atom 只发 `_vmov_cp_async`；`flash::cp_async_wait<M>()` 调 `__builtin_mxc_arrive_gvmcnt(M)`；`flash::sync_threads()` 调 `__builtin_mxc_arrive_bsmcnt(0)` + `__builtin_mxc_barrier_ex(2)`；随后消费并旋转 ring。旧记录指出部分 backward kernel 直接调用 no-op `cute::cp_async_wait`（可能静默无等待），另有 hdim128 backward 用 MACA-aware wrapper；该 pin 源码未在本地复核，使用对应内核时必须重新审计。

**未决问题**：`_vmov_cp_async` 是否需要独立 commit/arrive 步骤、`gvmcnt` 是否是正确的跟踪计数器，现有材料未证明；no-op fence 不等于无需 commit。

## 必须验证项与反例

不要因为“能编译”就复制 MACA async-copy kernel。逐核验证：
- 发起线程集合与每 stage 的 arrival 数；transfer 粒度与自然对齐（4/8/16 B，优先 16 B；注意公开 live Builtin 路径无 size 断言，调用方必须自行保证）。
- 共享目标地址与 swizzled compute layout 一致；barrier 计数/范围与所有消费者能否到达；wait 放在首次读取前（过早失去 overlap，过晚读未完成数据）；buffer 生命周期与 stage 依赖（消费前不可覆盖）。
- stage 循环真正 overlap（cycle trace 或计数器），而非仅发射 builtin；剩余 `cp.async.commit_group`/`wait_group` 在 MACA 分支是否死代码；目标 SDK 的 `_vmov_cp_async` ABI 是否仍为 `(smem, gmem, 0, bytes)`。
- **反例**：依赖 `cp.async.wait_group`（已编译掉→无生产者/无等待）；每小 copy 一个 barrier 或 barrier scope 过宽造成气泡；copy 未反映 swizzle/padding 预测；未等所有消费者读完就复用 stage（小测试可能通过，大规模 race 失败）；从别处抄 arrive/barrier 字面量（ABI/内核特定，未验证）。
- **mcoplib 原始 PTX 是独立路径**：`op/vllm/dsv3_fused_a_gemm.cu` 含 `mma.sync`/`cp.async`/`mbarrier`/`griddepcontrol`（L75/L94/L127/L335/L666），C500 指南 `c500-optimization-guide.md:736-949` 把 dsv3/Marlin W4A16/QServe W4A8 作为双缓冲案例（source-reported，经 cucc），这不代表 mcTlass PTX 路径已启用，也不能在无 build log 时假定可复现。

## 适用芯片、形状与版本边界

| 芯片 | 证据 | 边界 |
|---|---|---|
| C500 | 公开/consumer `_vmov_cp_async` 路径；mcoplib raw PTX 案例 | 每核核对 wait/barrier 计数；64 KiB/AP 共享内存约束 stage |
| C600U | xcore1500 consumer 代码；128 KiB 共享上限 | 不复用 C500 stage 数；xcore1500/1600 与 C600/C600U 映射仍未决 |
| C550 | 家族继承 C500 xcore1000 异步路径；无 C550 运行 | 不把 xcore1600 映射到 C550；仅起点，需验证 wait/barrier 计数 |

- **适合**：至少两 stage 的 GEMM/attention 主循环、16 B 对齐全局行、共享 tile 被 MMA 读取。
- **不适合**：单 stage kernel、复杂共享置换的 transpose、arrive/barrier 开销主导的极小传输。
- **版本**：`_vmov_cp_async` 是编译器 builtin ABI 而非纯头 helper；公开 mcTlass 3d125cdd 是历史 Base 快照，bundled consumer 与已安装 SDK 3.8.2.6 才是编译真源。旧审计记录 SDK 3.8.2.6 无 `_vmov_cp_async`、采用 `ldg_b*_bsm`；vendor 树大小与 CuTe 副本略有差异（McFlashInfer 固定为 547 文件，见 `mcflashinfer-readme`），换 SDK/bundle 后要重查 header manifest 并编译代表 kernel。C550 无运行。

## 源仓补充证据

本地源仓的 10 参 predicator 用法、`cp_async_fenc` 空宏、模板 arrive 宏/操作数顺序、`ptx.h` 同步 stub 与 raw Example 2 告警另见补充卡 [maca-async-copy-predicator-and-template-stubs](maca-async-copy-predicator-and-template-stubs.md)；本卡原有公共来源与 claims 保持不变。

## 参考与旧链接

- 旧 Wiki 页面：[async-copy-maca](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/async-copy-maca.md)（`technique-async-copy-maca`）
- 相关卡：[technique-software-pipeline](software-pipeline.md)、[technique-double-buffering](double-buffering.md)、[technique-shared-memory-tiling](shared-memory-tiling.md)、[technique-swizzling](swizzling.md)、[lang-mctlass](../guides/mctlass.md)
- 旧来源：`repo-mctlass-readme-mx`、`sdk-maca-3-8-2-6`、`doc-metax-gemm-optimization`、`doc-metax-kernel-optimization`、`doc-mcoplib-c500-optimization-guide`、`repo-flashattn-kernel-traits`、`repo-flashmla-kernel-traits`、`repo-mcflashinfer-readme`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`、`symptoms: [pipeline-stalls, shared-memory-pressure, runtime-error, low-throughput]`

## 旧链接保留

- [technique-vectorized-loads](vectorized-loads.md)
