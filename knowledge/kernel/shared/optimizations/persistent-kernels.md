---
type: Optimization
title: Persistent kernel 与 tile 调度
description: C500 有 104 AP，tile 数非 104 倍数或成本不均时产生尾部；persistent kernel 启动固定 resident grid 从调度器拉取 work，记录 wave 算术、调度形态、occupancy/deadlock 约束与失败案例。
tags:
- task.optimization
- task.design
- topic.parallelism
- topic.performance
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/persistent-kernels.md
  locator: wiki/techniques/persistent-kernels.md
- key: exp-c500-device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L57-L117
  locator: sources/experiments/exp-c500-device-query.md#L57-L117
- key: doc-c500-architecture
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c500-architecture.md#L1-L41
  locator: sources/docs/metax-c500-architecture.md#L1-L41
- key: doc-kernel-optimization
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-kernel-optimization.md#L1-L28
  locator: sources/docs/metax-kernel-optimization.md#L1-L28
- key: code-mcoplib-topk
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/topk.cu#L114-L150
  locator: op/vllm/topk.cu#L114-L150; op/vllm/persistent_topk.cuh#L842
- key: code-flashmla-metadata
  role: implementation
  snapshot: practice-mcflashmla-82c9f1bb
  resource: https://github.com/MetaX-MACA/mcFlashMLA/blob/82c9f1bbda344cef2d17c67e3f4de14b235e4959/csrc/instantiations/flash_fwd_mla_metadata.cu#L47-L75
  locator: csrc/instantiations/flash_fwd_mla_metadata.cu#L47-L75
- key: repo-tileops-readme
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tileops-metax/README.md#L1-L30
  locator: sources/repos/tileops-metax/README.md#L1-L30
- key: repo-mcoplib-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcoplib/README.md#L1-L27
  locator: sources/repos/mcoplib/README.md#L1-L27
- key: repo-flashmla-readme
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/README.md
  locator: sources/repos/flashmla/README.md
aliases:
- technique-persistent-kernels
- persistent-kernels
- persistent-kernel
- tile-scheduling
- grouped-gemm-persistent
- load-balancing
- occupancy-tuning
- gemm
- moe
- reduction
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- wave-tail
- launch-bound
- low-occupancy
- atomic-contention
claims:
- id: persistent-mechanism
  kind: code
  section: 机制：wave 算术、调度形态与 MACA 实现
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - exp-c500-device-query
  - doc-c500-architecture
  - doc-kernel-optimization
  - code-flashmla-metadata
  - code-mcoplib-topk
  note: C500 运行时查询确认 104 AP、wave 64、2048 threads/AP；旧架构文档补充 4 PEU/AP、8 resident waves/PEU（source-reported）。grid n block 在一个 block/AP 时占 ceil(n/104) waves；调度形态含静态分区、global atomic counter、metadata-driven parts（FlashMLA metadata 用 ceil_div(total_num_blocks,num_sm_parts)+fixed_overhead）；mcoplib persistent_topk 按 occupancy 查询设 grid=num_sms*occupancy 并在 occupancy==1 保留 headroom 防死锁。
- id: persistent-failures
  kind: doc
  section: 适用芯片、失败案例与版本边界
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - old-wiki
  - repo-tileops-readme
  - repo-mcoplib-readme
  - repo-flashmla-readme
  - code-mcoplib-topk
  note: TileOPs GroupedGEMMPersistentMACAKernel 与 MoE grouped persistent 在快照中 orphaned（仅 gemm_maca/argreduce_maca/streaming_load_maca wired）；mcoplib ReLU 104-block persistent 比值 0.472 劣于 8192-block 全覆盖 0.455（source-reported，小 kernel claim 开销）；C600U AP 数来源冲突（28/32/物理计数未定）不得硬编码 104；C550 104 AP 为家族继承无运行。
gaps: []
---
# Persistent kernel 与 tile 调度

## 问题

C500 有 104 个 AP，每 AP 4 个 PEU、每 PEU 最多 8 个 resident wave（AP/wave/threads 运行时查询；PEU/waves 来自架构文档 source-reported）。启动 105 个等大 threadblock 会得到一整 wave 加一个 straggler：第二个 wave 只有一个 block 的工作而 103 个 AP 闲置。只要 tile 数不是 104 倍数、tile 成本不均（grouped GEMM 的专家 M 不同）或小负载被 per-tile launch 支配，尾部都会出现。Persistent kernel 启动固定 grid 保持驻留并从调度器拉 work，让硬件看到稳定 tile 流而非 wave 形状突发。

## 机制：wave 算术、调度形态与 MACA 实现

- 运行时查询：104 AP/GPU、wave=64、2048 threads/AP、65536 B shared/AP、131072 regs/AP（`exp-c500-device-query`）；4 PEU/AP、8 resident waves/PEU 为架构文档 source-reported。
- 在一个 block/AP 时，`n` 个等大 block 占 `ceil(n/104)` waves；104 倍数避免部分末 wave。但**wave 倍数必要不充分**：若每 AP 可驻留 2 blocks，有用倍数为 208；实际驻留由共享内存/寄存器限制决定。旧优化指南一处写 104 倍数、另一处残留 108（A100）；以运行时/架构页的 104 为准。
- **调度形态**：
  1. **静态 tile 分区**：每 CTA 预计算连续范围，最便宜但 tile 成本变化时差。
  2. **Global atomic counter**：每 CTA 用 `atomicAdd(counter,1)` 领取下一 tile；均衡可变成本 tile，但每 tile 一个 atomic，且需每次 launch 重置 workspace counter。
  3. **Metadata-driven parts**：小 setup kernel 计算均衡调度并写全局内存，主 kernel 按 part id 索引；FlashMLA MLA decode 采用此法。

**FlashMLA metadata（固定 mcFlashMLA `82c9f1bb`，`csrc/instantiations/flash_fwd_mla_metadata.cu:47-75` 已核对）**：读序列长度、算每序列 KV block 数，按 `num_sm_parts` 计算每 part payload `ceil_div(total_num_blocks, num_sm_parts) + fixed_overhead_num_blocks`，打包 `tile_scheduler_metadata` 与 `num_splits`；同一 metadata 驱动 split-KV combine。主 kernel 虽为普通 grid launch，但工作按 AP 数预分区，属 persistent 风格调度。metadata 布局（`TileSchedulerMetaDataSize`、`num_splits_ptr`）是 metadata/main/combine 共享的内部 ABI，三者必须来自同一 commit。

**TileOPs `GroupedGEMMPersistentMACAKernel`**：旧记录为显式 persistent 形式（`sm_count` CTAs、每 CTA 循环 `max_iters`、global counter 领 flat tile id、shared prefix sum + 二分映射 `(expert,m_tile,n_tile)`），默认 `block_m=64, block_n=128, block_k=64, num_stages=1, threads=256`（64 KiB MACA 共享预算迫使浅流水）。但 KernelWiki `sources/repos/tileops-metax/README.md` 把它与 MoE grouped persistent 列为 orphaned（未接线 live registry）；本地 TileOPs clone `86be53a7` 也无该文件，只能作 source-only 结构参考。

**Occupancy 与 deadlock**：persistent grid 不得超过设备可驻留 block 数。mcoplib `op/vllm/topk.cu:114-150` 查询实际 kernel 实例的 occupancy，grid = `num_sms * occupancy`，并在 occupancy==1 或 `headroom` 计算中保留 CTA（注释明确 occupancy==1 是最易死锁情形）；`persistent_topk.cuh:842` 定义 `persistent_topk_kernel`。Atomic-counter persistent kernel 若某 CTA 等待只有非驻留 CTA 能产出的 work 会死锁；不要把跨 CTA 依赖放进 claim loop，或把 grid 限制在 resident 容量内。

**MACA 实现要点**：
- 启动 `sm_count` 或 `sm_count * occupancy` 个 CTA（`multiProcessorCount` 在 MetaX 上是 AP 数）；workspace `int32` counter 每次 launch 置 0；每 CTA 迭代一次 `atomicAdd(..., return_prev=True)`，claim 不放在内层循环。
- 每组 tile offset 一次预计算进 shared memory，不要每 tile 重算前缀和。
- 循环上界 `max_iters = ceil(total_tiles / grid) + slack`；无界 `while (tile < total)` 仅在每个 CTA 都能观察到最终 counter 值时正确。
- grouped GEMM 的 tile→expert 映射必须确定且与 claim 顺序无关；输出不能依赖哪个 CTA 赢得 tile。
- decode attention 可在每 batch 用 metadata kernel 一次算好均衡 parts 与 split 数。

## 适用芯片、失败案例与版本边界

| 芯片 | AP 数 | 证据 |
|---|---|---|
| C500 | 104 | 运行时查询；架构页 |
| C600U | 不同来源报告 28 或 32；物理 AP 数未解 | C600 指南/清单；不得硬编码 104 |
| C550 | 104（family-inherited）；无 C550 运行 | 初始 grid 用，需 C550 查询确认 |

适合：可变专家 M 的 grouped GEMM/MoE、序列长度不等的长 decode batch、多行 top-k/sampling、tile 数大但非 AP 倍数的 kernel。不适合：每 AP 单个大 tile 无循环、launch 已比 claim loop 更短的极小逐元素负载、tile 间有严格跨 tile 依赖的 kernel。

**成功（source-reported 或代码级）**：
- FlashMLA metadata 调度的 KV block 在 `num_sm_parts` 间均衡并在同 pass 计算 split 数，dense MLA 测试与 benchmark 使用。
- mcoplib persistent top-k 查询 occupancy 并按 resident 容量定 grid，是阻塞 persistent kernel 的安全模式。
- 变专家 M 的 grouped GEMM 是 persistent 的典型收益场景（避免每专家尾部并摊销 launch）。

**失败/反例：**
- mcoplib ReLU 案例（旧 Wiki source-reported）：104-block persistent grid 比值 0.472，差于 8192-block 全覆盖 grid 的 0.455；对简单逐元素 kernel，每迭代 claim 与并行度下降成本超过省下的 launch。
- grid 超过可驻留 CTA 数 + 阻塞 claim loop 会 deadlock 或串行化。
- 单全局 counter 每 tile 一个 atomic 在 tile 很小时成为 hot spot；可批量 claim 或 per-AP 队列。
- 假设每个 CTA 都能看到最终 counter 值会提前退出；必须显式 bound loop。
- 在 C600U 硬编码 104 错误（AP 数来源冲突）；从 runtime 或 per-chip 表读取。
- TileOPs persistent 文件在 pin `91622187` orphaned，后续快照才可能导出；FlashMLA metadata ABI 需同 commit；C550 无 persistent 运行证据。

## 参考与旧链接

- 旧 Wiki 页面：[persistent-kernels](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/persistent-kernels.md)（`technique-persistent-kernels`）
- 相关卡：[technique-load-balancing](load-balancing.md)、[technique-tail-effect](tail-effect.md)、[technique-grouped-gemm-persistent](grouped-gemm-persistent.md)、[technique-wave-filling-tiles](wave-filling-tiles.md)、[pattern-wave-tail](../runbooks/wave-tail.md)
- 旧来源：`repo-tileops-readme`、`repo-mcoplib-readme`、`doc-metax-kernel-optimization`、`doc-metax-c500-architecture`、`exp-c500-device-query`、`repo-flashmla-readme`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`、`symptoms: [wave-tail, launch-bound, low-occupancy, atomic-contention]`

## 旧链接保留

- [technique-split-k](split-k.md)
- [technique-wave-reduction](wave-reduction.md)
- [technique-double-buffering](double-buffering.md)
- [technique-epilogue-fusion](epilogue-fusion.md)
