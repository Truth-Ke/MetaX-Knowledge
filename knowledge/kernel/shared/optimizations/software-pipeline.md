---
type: Optimization
title: 软件流水与多阶段主循环
description: 用多个缓冲 stage 让数据搬运与计算重叠；MACA 上机制不是 NVIDIA cp.async，需核对生成代码中的 MACA 内建、arrive/barrier 配对与真实 wait。
tags:
- task.optimization
- topic.data_movement
- topic.architecture
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/software-pipeline.md
  locator: wiki/techniques/software-pipeline.md
- key: sdk-env
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md#L1-L80
- key: doc-c500-architecture
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L1-L41
  locator: sources/docs/metax-c500-architecture.md#L1-L41
- key: doc-gemm-optimization
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-gemm-optimization.md#L1-L22
  locator: sources/docs/metax-gemm-optimization.md#L1-L22
- key: c500-guide
  role: primary
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L736-L949
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L736-L949
- key: mctlass-multistage
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L491-L645
  locator: include/mctlass/gemm/threadblock/mma_multistage.h#L491-L645
- key: flashmla-traits
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/kernel-traits.md#L1-L25
  locator: sources/repos/flashmla/kernel-traits.md#L1-L25
- key: tilelang-backend
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tilelang-metax/maca-backend.md#L1-L23
  locator: sources/repos/tilelang-metax/maca-backend.md#L1-L23
aliases:
- technique-software-pipeline
- software-pipeline
- multistage
- double-buffering
- async-copy
- tile-scheduling
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: pipeline-concept
  kind: code
  section: 概念与 MACA 形态
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - mctlass-multistage
  - flashmla-traits
  note: 软件流水用 kStages 个共享内存缓冲让 load(k+1) 与 compute(k) 重叠；mcTlass MmaMultistage 用 smem_write/read_stage_idx 环形索引与 kStages 负偏移复位，FlashMLA dense MLA 按 tile 选择 1/2 stage；TileLang 的 num_stages 与 mcTriton num_stages 下沉机制不同。
- id: pipeline-verification
  kind: doc
  section: 验证清单与反例
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - sdk-env
  - c500-guide
  - doc-gemm-optimization
  note: 必须确认生成码真的有 __builtin_mxc_ldg_b*_bsm/memcpy_async、真实 arrive(64+N)+barrier 配对与 tracer/A-B overlap；cp_async_fence/wait 在 MACA_CP_ASYNC_ACTIVATED=0 时为空操作；C500 每 AP 64 KiB 共享内存限制 stage 数，指南另给 dsv3_fused_a_gemm/marlin/QServe 三个双缓冲案例（source-reported）。
gaps: []
---
# 软件流水与多阶段主循环

软件流水（software pipelining）通过多个缓冲 stage 让数据搬运与计算重叠。**MACA 上的机制不是 NVIDIA `cp.async`**：内建路径与 wait/barrier 细节见 [technique-async-copy-maca](async-copy-maca.md)。

## 概念与 MACA 形态

```text
stage 0: load tile 0
stage 1: load tile 1 | compute tile 0
stage 2: load tile 2 | compute tile 1
...
```

- **mcTlass**：`MmaMultistage<..., Stages>`。公开 `include/mctlass/gemm/threadblock/mma_multistage.h:491-645` 可见 `smem_write_stage_idx = Base::kStages - 1`、`smem_read_stage_idx` 递增，以及写满时用 `-Base::kStages` 负偏移把 iterator 绕回环首；prologue 预填充 `kStages - 1` 个 stage，主循环条件 `gemm_k_iterations > (-Base::kStages + 1)` 保证最后 `kStages - 1` 轮只排空不发起新加载。该公开头文件同时是 `Mctlass` 2.20.2 谱系，SDK 3.8.2.6 有独立实现与不同 arrive 计数（见 [lang-mctlass](../guides/mctlass.md)），不要混用行号。
- **TileLang**：`T.Pipelined(..., num_stages=N)`；`num_stages` 的 lowering 由 TileLang-Metax 的 MACA pipeline 实现，不等于 mcTlass 或 mcTriton 行为。
- **mcTriton**：`num_stages` 加 `pipeline` 模式；3.6 pin 上只有 `basic` 有真实 `PipelineMACABasic`，`cpasync` 系列 pass 是空 stub（见 [lang-mctriton](../guides/mctriton.md)）。

**共享内存预算**：每个 stage 需要 `A_tile + B_tile` 共享内存。C500 每 AP 64 KiB（运行时查询）；FlashMLA traits 记录 xcore1000 共享内存上限 64 KiB、xcore1500 为 128 KiB，并按 tile 选择 `Num_Stages=1/2`。3 stage 的 128×32 A + 32×128 B half tile 已占用大部分预算，增加 stage 前先算清占用率与 tile 大小。

## 验证清单与反例

1. **拷贝真的异步吗？** 查生成代码中的 `__builtin_mxc_ldg_b*_bsm[_predicator]`（或 TileLang `memcpy_async`），而不是只看 `stages` 参数。公开 mcTlass 的 `MACA_CP_ASYNC_ACTIVATED=0`，`cp_async` 会退化为同步 copy；依赖 `cp_async_fence`/`cp_async_wait` 做正确性等待是 bug。
2. **是否有真实 wait/arrive 配对？** SDK 路径使用 `__builtin_mxc_arrive(64+N)` 与 `__builtin_mxc_barrier_inst()`/barrier；arrival count 是 ABI 细节，必须与目标树/内核一致，不能从别处抄数。
3. **真的 overlap 吗？** 用 mcTracer/CycleTrace 或同形状 A/B 对比确认；只有 prologue 预取第一轮、随后被 barrier 串行的代码不是流水线。
4. **stage 数是否伤 occupancy 超过收益？** C500 每 AP 64 KiB 与每 wave 寄存器上限共同限制驻留；小 kernel 上增大 `num_stages` 可能抬高寄存器压力、降低 occupancy。

**证据与来源报告**：C500 指南 `c500-optimization-guide.md:736-949` 记录三个双缓冲/异步流水案例——`dsv3_fused_a_gemm`（Hopper 风格 mbarrier 环）、Marlin W4A16（`cp.async.commit_group`/`wait_group` 原始 PTX，4 stage）与 QServe W4A8（`__pipeline_*` 与寄存器 ping-pong）；这些是 source-reported 指南案例，且后两者使用 NVIDIA 风格 PTX 路径，不等于原生 MACA builtin 行为。gpuBenchmark 的 d2d 读写 1358 GB/s、只读 1558 GB/s 只给带宽包络；低于包络可能是 compute-bound 或 barrier-bound，**不能仅凭一个吞吐数字推断 overlap**。

**反例：**
- 把 `num_stages` 在 mcTlass/TileLang/mcTriton 间直接对比或照抄。
- 小形状/单次加载 kernel 加多 stage，收益被共享内存占用与寄存器压力吃掉。
- 认为 `MmaMultistage` 任何特化都有效：SDK 中主模板可能是 no-op，只有部分特化实现（见 [lang-mctlass](../guides/mctlass.md)）。

## 参考与旧链接

- 旧 Wiki 页面：[software-pipeline](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/software-pipeline.md)（`technique-software-pipeline`）
- 相关卡：[technique-double-buffering](double-buffering.md)、[technique-async-copy-maca](async-copy-maca.md)、[technique-shared-memory-tiling](shared-memory-tiling.md)、[technique-occupancy-tuning](occupancy-tuning.md)
- 旧来源：`sdk-maca-3-8-2-6`、`doc-metax-c500-architecture`、`doc-metax-gemm-optimization`、`repo-flashmla-kernel-traits`、`repo-tilelang-metax-maca-backend`

## 旧链接保留

- [api-mctlass-threadblock-mma](../../mctlass/apis/mctlass-threadblock-mma.md)
- [pattern-pipeline-stalls](../runbooks/pipeline-stalls.md)
