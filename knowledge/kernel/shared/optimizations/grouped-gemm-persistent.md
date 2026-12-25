---
type: Optimization
title: Persistent grouped GEMM：概念、元数据接口与接线现状
description: 界定 persistent grouped GEMM 的概念、mcoplib 元数据/接口绑定和 TileOPs 当前 SM90-only 接线现状；固定快照无可构建测试的 MACA persistent grouped GEMM，本卡仅作结构与接口证据，不声称实现或加速。
tags:
- task.optimization
- task.design
- topic.operators
- topic.performance
- topic.parallelism
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/grouped-gemm-persistent.md
  locator: wiki/techniques/grouped-gemm-persistent.md
- key: repo-tileops-readme
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tileops-metax/README.md#L20-L27
  locator: sources/repos/tileops-metax/README.md#L20-L27
- key: doc-gemm-optimization
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-gemm-optimization.md#L1-L22
  locator: sources/docs/metax-gemm-optimization.md#L1-L22
- key: repo-mcoplib-readme
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcoplib/README.md#L1-L27
  locator: sources/repos/mcoplib/README.md#L1-L27
- key: doc-mcoplib-gemm-tn-configure
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-gemm-tn-configure.md#L1-L30
  locator: sources/docs/mcoplib-gemm-tn-configure.md#L1-L30
- key: code-mcoplib-grouped-int8
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu#L52-L79
  locator: op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu#L52-L79
- key: commit-mcoplib-39511c53
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/39511c53f37e.md#L1-L30
  locator: sources/commits/mcoplib/39511c53f37e.md#L1-L30
- key: flashmla-traits
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/kernel-traits.md#L1-L25
  locator: sources/repos/flashmla/kernel-traits.md#L1-L25
- key: code-tileops-grouped-persistent
  role: implementation
  snapshot: practice-tileops-86be53a7
  resource: https://gitee.com/metax-maca/TileOPs-Metax/blob/86be53a72c12b8dedf31edee53683194bd7deaf2/src/tileops/_kernels/gemm/grouped/persistent.py#L17-L50
  locator: src/tileops/_kernels/gemm/grouped/persistent.py#L17-L50
- key: code-tileops-grouped-registry
  role: implementation
  snapshot: practice-tileops-86be53a7
  resource: https://gitee.com/metax-maca/TileOPs-Metax/blob/86be53a72c12b8dedf31edee53683194bd7deaf2/src/tileops/_ops/gemm/grouped_gemm.py#L42-L47
  locator: src/tileops/_ops/gemm/grouped_gemm.py#L42-L47
aliases:
- technique-grouped-gemm-persistent
- grouped-gemm-persistent
- grouped-gemm
- persistent-kernels
- tile-scheduling
- load-balancing
- moe
platforms:
- c500
- c550
vendor: metax
hardware_binding: vendor_specific
claims:
- id: grouped-gemm-metadata-contract
  kind: code
  section: 元数据锚点与概念形状
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - code-mcoplib-grouped-int8
  - commit-mcoplib-39511c53
  - doc-mcoplib-gemm-tn-configure
  locator: op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu#L52-L79
  note: 本地 mcoplib 39511c53 的 grouped_gemm_mctlass_kernel_int8（L52-79）绑定 seg_indptr/weight_indices/m_num_tiles_indptr 与 scale 指针，并用 GemmUniversalMode::kGroupedContiguous 调 mctlassContiguousGroupedGemmOp；get_block_size_m（L45-50）调 get_blocksize_m。片段是 contiguous grouped GEMM 的接口/元数据绑定，不含 persistent tile scheduler。配套文档记录该 .cu 没有 CMake/setup 构建引用（unbuilt，source-reported）；commit 39511c53 摘要提到该文件重加 DEBUG_TRACE/DEBUG_DUMP include。
- id: tileops-grouped-status
  kind: code
  section: MACA 证据现状与陷阱
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - code-tileops-grouped-persistent
  - code-tileops-grouped-registry
  - repo-tileops-readme
  locator: src/tileops/_kernels/gemm/grouped/persistent.py#L17-L50; src/tileops/_ops/gemm/grouped_gemm.py#L42-L47; sources/repos/tileops-metax/README.md#L20-L27
  note: 本地 TileOps 86be53a7 中 GroupedGEMMPersistentKernel 的 docstring 明确是 SM90 GEMM template adapter、supported_archs=[90]（persistent.py L17-50），并在 _ops/gemm/grouped_gemm.py L44-47 注册为 grouped_gemm_persistent；这是 SM90 接线路径，不是 MACA 实现。旧 KernelWiki README（pin 9162218）曾把 grouped_gemm_persistent 列为 orphaned MACA 文件之一（L20-27），与当前 pin 不同，不能混为同一 wiring 事实。
- id: grouped-gemm-unverified
  kind: doc
  section: MACA 证据现状与陷阱
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - old-wiki
  - repo-tileops-readme
  - repo-mcoplib-readme
  - doc-gemm-optimization
  - doc-mcoplib-gemm-tn-configure
  - flashmla-traits
  locator: wiki/techniques/grouped-gemm-persistent.md; sources/docs/mcoplib-gemm-tn-configure.md#L24-L28; sources/repos/flashmla/kernel-traits.md
  note: 固定材料中没有已构建并测试的 MACA persistent grouped GEMM 或任何加速测量：mcoplib 对应 .cu 未构建，FlashMLA tile scheduler 是 decode 专用；本卡范围限定为概念、元数据/接口绑定与接线状态证据，不声称存在可运行 MACA persistent grouped GEMM 或性能收益。
gaps: []
---
# Persistent grouped GEMM：概念、元数据接口与接线现状

Grouped GEMM 运行许多小 GEMM（每个 expert/segment 一个）；persistent kernel 的概念是启动固定数量 block 并遍历 tile 调度，而不是为每个 segment 启动一个 grid。

**范围声明：** 本卡只记录 persistent grouped GEMM 的概念、已核实的接口/元数据绑定以及构建/接线状态；固定材料中没有可构建并测试的 MACA persistent grouped GEMM，**本卡不声称存在可运行的 MACA 实现或任何 speedup**。下述概念草图与边界是设计与审查参考，不是已测结果。

## 元数据锚点与概念形状

mcoplib 固定 pin `39511c53` 的 `op/sglang/csrc/moe/grouped_gemm_mctlass_int8_cuda.cu:52-79` 展示接口包装与元数据绑定：`get_block_size_m`（L45-50）调用 `get_blocksize_m`，`grouped_gemm_mctlass_kernel_int8` 把三个元数据数组绑定到 `mctlassContiguousGroupedGemmOp` 的 `kGroupedContiguous` 参数：

```cpp
auto seg_indptr_ptr = seg_indptr.data_ptr<int32_t>();
auto weight_indices_ptr = weight_indices.data_ptr<int32_t>();
auto m_num_tiles_indptr_ptr = m_num_tiles_indptr.data_ptr<int32_t>();
// ...
mctlassContiguousGroupedGemmOp mctlass_op;
typename mctlassContiguousGroupedGemmOp::Arguments arguments{
    mctlass::gemm::GemmUniversalMode::kGroupedContiguous,
    {scale_a_ptr, scale_b_ptr},
    {a_ptr, b_ptr, c_ptr, c_ptr, seg_indptr_ptr, weight_indices_ptr, m_num_tiles_indptr_ptr,
     batch_size, m, n, k, lda, ldb, ldc, ldc}
};
mctlass_op(arguments, NULL, stream);
```

该片段**只展示 contiguous grouped GEMM 的接口与元数据绑定，不含 persistent tile scheduler**。`doc-mcoplib-gemm-tn-configure.md:24-28` 记录：匹配的 `.cu` 文件存在但 inventory 未找到 CMake/setup 构建引用，在构建日志或测试证明前应标为 `source-reported`/unbuilt；commit `39511c53` 摘要也记录该提交给该文件重加了 `DEBUG_TRACE`/`DEBUG_DUMP` include。

概念结构（示意，非逐字）：

```text
seg_indptr[E+1]      // packed M 维中的 segment 边界
weight_indices[E]    // 每个 segment 使用哪个 B 权重
m_num_tiles_indptr   // 每个 segment 的 M tile 前缀和
for each persistent block:
    claim a global tile id
    map tile -> (segment, m_tile, n_tile)
    run the segment GEMM tile
```

**为什么考虑 persistent（设计动机，不是性能实测）**：避免大量小 segment 的 launch 开销；即使单 segment 很小也有机会填充 C500 的 104 AP（运行时查询 wave 64、104 AP）；可对 tile 排序/排队以平衡专家工作量。代价是 tile 调度与元数据 pass 本身需要正确且计入延迟。

## MACA 证据现状与陷阱

- **TileOPs 当前 pin（86be53a7）**：本地 `src/tileops/_kernels/gemm/grouped/persistent.py:17-50` 的 `GroupedGEMMPersistentKernel` docstring 明确写着 “`GroupedGEMMFwdOp`'s NT / NN / TN / TT on the SM90 GEMM template”，且 `supported_archs: list[int] = [90]`（L34）；`src/tileops/_ops/gemm/grouped_gemm.py:42-47` 将其注册为 `"grouped_gemm_persistent"`。这是 **SM90 接线路径**，不是 MACA persistent grouped GEMM，也不能在 C500/C550 上运行。
- **KernelWiki 旧库存（pin 9162218）**：`sources/repos/tileops-metax/README.md:20-27` 记录只有 3 个 MACA 文件接线、11 个 MACA 文件（含 grouped_gemm_persistent）为 orphaned，并称 live MACA 策略主要是 `is_maca()` 分支、64-lane warp、64 KiB smem、无 cp.async/TMA/mbarrier。该库存与当前 pin 的 SM90 重写不是同一 wiring 事实，仅作历史边界。
- **mcoplib**：`grouped_gemm_mctlass_int8_cuda.cu` 的真实接口调用见上；配套 `doc-mcoplib-gemm-tn-configure` 的 masked grouped 配置（CTA 128×128×256、warp 64×64×256、instr 16×16×16）是单一配置且对应 `.cu` 未构建，不能当作已验证 universal optimum。
- **FlashMLA**：tile scheduler 是 decode 专用，不是通用 grouped GEMM（旧 Wiki/固定 traits 摘要）。
- **MACA 原语边界**：C500 运行时查询确认 104 AP、wave 64、64 KiB shared/AP（`exp-c500-device-query.md:11-51,57-117`）；是否采用 persistent/工作队列、是否用 atomic 取 tile 都只是待实现验证的设计选择，本卡没有 C500 原子队列或 persistent grouped GEMM 的实测数据。

**陷阱/反例（实现时必须验证，不是已观测失败）：**
- 元数据 pass 必须正确：错误的 `m_num_tiles_indptr` 可静默跳过或重复 tile；长度 0 的 segment/padding 专家仍须正确处理。
- tile 顺序影响 L2 复用；朴素 persistent 循环可能损失 locality。
- 元数据 pass 成本包含 kernel launch 与全局内存流量，须计入算子级计时。
- 旧 Wiki 提醒 `get_blocksize_m` 对不支持的 segment 形状可能返回 `-1`，调用方需检查；C500 上 atomic 成本/队列竞争需另测。

**结论边界：** 现有材料证明的是概念、mcoplib 的元数据/接口形态、TileOPs 当前 SM90 接线以及旧库存中的 orphaned 状态；它们**不证明** MACA persistent grouped GEMM 已实现、可构建或更快。若后续获得 live 实现与端到端测试，应新增实测证据，而不是把本卡的结构证据当性能结论。

## 参考与旧链接

- 旧 Wiki 页面：[grouped-gemm-persistent](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/techniques/grouped-gemm-persistent.md)（`technique-grouped-gemm-persistent`）
- 相关卡：[technique-persistent-kernels](persistent-kernels.md)、[technique-load-balancing](load-balancing.md)、[technique-tail-effect](tail-effect.md)、[kernel-grouped-gemm](../operators/grouped-gemm.md)、[kernel-moe](../operators/moe.md)
- 旧来源：`repo-tileops-readme`、`doc-metax-gemm-optimization`、`repo-mcoplib-readme`、`doc-mcoplib-gemm-tn-configure`、`repo-flashmla-kernel-traits`
- 旧结构化字段：`confidence: source-reported`、`reproducibility: snippet`
