---
type: Guide
title: mcTlass C++ 模板模型指南
description: mcTlass 是 MACA 的 CUTLASS 风格纯头文件模板库；公开 2.20.2 仓库与已安装 SDK 3.8.2.6（MCTLASS 2.10.0）是不同产物，记录头文件差异、构建边界、MACA 内建与失败模式。
tags:
- task.lookup
- task.implementation
- topic.architecture
- topic.operators
- topic.compilation
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/languages/mctlass.md
  locator: wiki/languages/mctlass.md
- key: repo-mctlass-readme-mx
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md#L1-L101
- key: sdk-env
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md#L1-L80
- key: header-manifest
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/header-manifest.sha256#L1-L653
  locator: sources/sdk/3.8.2.6/header-manifest.sha256#L1-L653
- key: exp-mctlass-mismatch
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md#L1-L56
  locator: sources/experiments/exp-c500-mctlass-base-gemm-mismatch.md#L1-L56
- key: doc-mcoplib-code-structure
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-code-structure.md#L1-L22
  locator: sources/docs/mcoplib-code-structure.md#L1-L22
- key: doc-c550-summary
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c550-product-summary.md#L1-L56
  locator: sources/docs/metax-c550-product-summary.md#L1-L56
- key: public-readme-mx
  role: primary
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/README_MX.md#L1-L42
  locator: README_MX.md#L1-L42
- key: public-matrix
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/matrix.h#L7828-L7848
  locator: include/mctlass/matrix.h#L7150-L14028
- key: public-memory-sm80
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/arch/memory_sm80.h#L45-L53
  locator: include/mctlass/arch/memory_sm80.h#L45-L53; L191-L206
- key: public-mma-multistage
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/gemm/threadblock/mma_multistage.h#L4488-L4707
  locator: include/mctlass/gemm/threadblock/mma_multistage.h#L3765-L4707
- key: public-mctlass-h
  role: implementation
  snapshot: practice-mctlass-3d125cdd
  resource: https://github.com/MetaX-MACA/mcTlass/blob/3d125cdd2ae265d6f76c5f5ac3d2cadcd2bfb47d/include/mctlass/mctlass.h#L189-L190
  locator: include/mctlass/mctlass.h#L189-L190
aliases:
- lang-mctlass
- mctlass
- mctlass-base
- mctlass-cpp
- maca
- mctlass
- template-programming
- api
- limitations
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: two-artifacts-lineage
  kind: code
  section: 两个产物，一条谱系
  scope:
    platforms:
    - c500
  evidence:
  - public-readme-mx
  - public-matrix
  - repo-mctlass-readme-mx
  - sdk-env
  - header-manifest
  note: 公开 mcTlass 3d125cdd 为 396 个头文件（无 version.h/frontend_op/构建系统，README_MX 写 MCTLASS 2.10）；SDK 3.8.2.6 header manifest 记录 653 个 mctlass+mctlassEx 头（652 mctlass 文件），version.h 为 2.10.0；公开 matrix.h 有 4 处 set_slice3x3 调用而仅声明 set_slice_3x3，首包含即解析失败。
- id: header-diff-record
  kind: doc
  section: 版本边界与头文件集合差异
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - repo-mctlass-readme-mx
  - public-readme-mx
  note: 旧 Wiki 2026-12-03 审计记录（SHA256 对比公开 396 与 SDK 652 文件）：396 公共路径、348 字节一致、48 不同（1 空白、16 诊断文本、31 语义）、256 SDK 专有；本任务本地无 /opt/maca SDK 头，无法重跑该 diff，范围限定为该固定证据记录与公开 clone 可核对部分。
- id: builtins-and-mma-failure
  kind: code
  section: MACA 内建、async copy 与 MMA 失效模式
  scope:
    platforms:
    - c500
  evidence:
  - public-memory-sm80
  - public-mma-multistage
  - old-wiki
  - exp-mctlass-mismatch
  - public-mctlass-h
  locator: include/mctlass/arch/memory_sm80.h#L45-L53; include/mctlass/matrix.h#L7828; mma_multistage.h#L3765-L4707
  note: 公开头文件确认 MACA_CP_ASYNC_ACTIVATED=0、_vmov_cp_async 与 14 处 arrive(64+3)（另 28 处 arrive(64)）；旧 Wiki 记录 SDK 改为 __builtin_mxc_ldg_b*_bsm_predicator、7 处改为 arrive(64)、含 __MACA_ARCH__==1000 守卫与空 operator() 特化；C500 Base device::Gemm 负向实验 max_abs=0.0554/rmse=0.0173，说明 Status::kSuccess 不代表计算正确。
gaps: []
---
# mcTlass C++ 模板模型指南

mcTlass 是 CUTLASS 形状的纯头文件 C++ 模板库，是 MCTlassEx 之下的 Base 层。关键前提：**公开仓库与已安装 SDK 不是同一份代码**，且互不为严格超集；`arch::Sm80` 是模板标签，不是 MetaX 芯片身份。本页以本地可核对的公开 `MetaX-MACA/mcTlass@3d125cdd` 源码以及 KernelWiki 固定快照中的 SDK 3.8.2.6 头文件审计记录为证据。注意：本任务环境未挂载 `/opt/maca` SDK 头文件，凡标为 SDK 行号的结论来自 2026-12-03 旧 Wiki 审计记录（可从 old-wiki 追溯），未在本地重新打开 SDK 头；公开 clone 可验证的部分已用固定 pin 行号引用。

## 两个产物，一条谱系

| 产物 | 内容 | 用途 |
|---|---|---|
| 公开 `MetaX-MACA/mcTlass` 分支 2.20.2（`3d125cdd`） | 396 个 `.h`；无 `version.h`、无 `frontend_op/`、无构建系统；`README_MX.md` 写 “MCTLASS 2.10” | 结构/历史参考；非编译真源 |
| 已安装 SDK `/opt/maca/include/mctlass`（MACA 3.8.2.6） | header manifest 记录 653 个 mctlass+mctlassEx 头（旧审计：652 个 mctlass 文件、`version.h=2.10.0`、256 个 SDK 专有文件） | 编译时真源（本任务本地无副本，仅 manifest/审计记录） |
| 消费者 vendored `mctlass/`（FlashMLA `b246af1`、flashattn `8f27984`、McFlashInfer `4d23f89`） | 475 mctlass + 71 cute 头；CuTe 层是 SDK 派生副本；是独立产物类，不是公开 2.20.2 的拷贝 | 消费者类型层，不能与公开/SDK 混用 include 根 |
| 已安装 Python `mctlassEx 0.1.1+metax3.8.2.2torch2.10` | 六个模块 + 两个 `.so`（`ScaledGEMM`、`FusedMoeGemm` 等） | 第三条版本轴 |

公开树的 Python 包/头文件数量与 SDK 不可混称；`README_MX` 记录的公开 pin 与 KernelWiki 的 `sources/repos/mctlass/README_MX.md` 一致。旧 Wiki 记录：公开树源自 NVIDIA CUTLASS 2.10.0 修改版，SDK 也携带 `mma_tensor_op_tile_precompute_iterator.h` 且大幅扩展。

## 版本边界与头文件集合差异

**分支 2.20.2 与 SDK MCTLASS 2.10.0 是不同版本轴**：前者含 Base 谱系与本地编辑，不是 SDK 的更新版本，也不是发行号。`mxcc -I$MACA_PATH/include` 会把所有 `#include <mctlass/...>` 解析到 SDK；`version.h` 回答 2.10.0，即使源码树检出了 2.20.2。

旧 Wiki 2026-12-03 审计（SHA256 对比公开 396 与 SDK 652 文件，完整 48 文件 diff 表保留在 old-wiki 页面）：

- 公共相对路径 396 个；仅公开 0 个；仅 SDK 256 个（含全部 `frontend_op/`、`library/`、`util/`、`float8.h`、`version.h`、Maca device/kernel/threadblock/epilogue 特化与 `mctlassEx` 前端）。
- 字节一致 348；不同 48（1 个仅空白：`gemm/kernel/gemm_grouped.h`；16 个诊断/注释文本；31 个代码/API/行为差异）。
- 31 个语义差异的主要分组（SDK 行号来自旧审计记录，公开行号可在固定 clone 核对）：
  1. **async copy**：公开 `arch/memory_sm80.h:45` 定义 `MACA_CP_ASYNC_ACTIVATED 0`，`_vmov_cp_async` 在 `:52-53` 声明并在 `:197` 等调用；SDK 移除该符号，改为 `__builtin_mxc_ldg_b32/64/128_bsm_predicator`，且在某分支加 `static_assert(SizeInBytes == 4/8/16)`。SDK 是否在 false predicate 下零填充 `cp_async_zfill` 仅从头文件不能证明，是待验证风险。
  2. **`__MACA_ARCH__ == 1000` 守卫**：SDK 在 `arch/mma_sm80.h` 7 处 f32/int8 MMA 语句块外加 `__MACA_ARCH__ == 1000`；在 1500/1600/1501 上块消失但特化仍匹配，成为无计算的 compile-time no-op。
  3. **空特化**：SDK 若干 `mma_sm80.h` 特化（含 BF16/F16/E4M3）`operator()` 为空；S8×S4 走 `assert(0)`；它们可编译启动却不计算。
  4. **Maca 64-thread 生产栈**：SDK 新增 `DefaultMacaThreadMapTensorOp`（`kWarpSize=64`）、`OutputTileOptimalMacaThreadMap`、`TensorOpMacaPolicy`、`FragmentIteratorMacaTensorOp`、`DefaultMacaEpilogueTensorOp` 与双路径 f64 GEMM 支持；公开树没有这些。
  5. **int32 16×16×32 lane 映射、量化 scale 枚举、新 epilogue 激活、`FragmentSource`、`maca_multiplies`/`NumericLoading`、`GemmUniversalMode` 新增枚举、int8→half 与 f32→bf16 打包转换**：均为 SDK 侧新增或扩展，公开树不同或缺失。
  6. **barrier 计数**：公开 `gemm/threadblock/mma_multistage.h` 有 14 处 `__builtin_mxc_arrive(64 + 3)`（L3765-L3989 共 7 处、L4488-L4707 共 7 处）及 28 处 `arrive(64)`；旧审计记录 SDK 把第二组 7 处改为 `arrive(64)`，另 7 处保留 `64+3`。到达计数不匹配属于挂起/数据损坏类问题，两个版本不能混用。
  7. **缩略/拼写差异**：SDK 在 `matrix.h` 4 处调用改成 `set_slice_3x3`；公开 `bfloat16.h:156` 调 `__1int2bfloat16_rn`（SDK 为 `__int2bfloat16_rn`）；SDK 新增 `float8.h` 与 `v4i using` 形式。

## 公开树的可构建性边界

公开 2.20.2 **include-closed 但不 buildable**：

- `include/mctlass/matrix.h:7828, :7848, :14008, :14028` 调用 `m.set_slice3x3({...})`，但只声明 `set_slice_3x3`（`:7150, :8440, :11441, :12862`）。调用在解释模板体时非依赖查找，直接 include 就报 4 个 `no member named 'set_slice3x3'`。
- `matrix.h` 被 `quaternion.h`、`core_io.h` 传递包含；`functional.h` 又被 35 个公开头包含，因此多数 epilogue/reduction/conv/gemm-kernel 头无法从公开树编译。
- 公开树的 7 个差异 utility 头并不是更新版（`functional.h` 2380 行 vs SDK 3393；缺 SDK 的 NumericArrayConverter/int8→half 等）；只有 `matrix.h` 的改名属于公开回归、SDK 已修。
- 公开树仍有效用于：32 个字节一致 utility 头、9 个 `layout/*` 头、25 个公共 transform 路径以及结构/行号阅读（“36? 核对”）；对 48 个不同头不要复用公开行号。
- **可编译不等于正确**：旧审计记录 SDK 能编译 `matrix.h`，但 `at()` 为列优先、一元负号返回 0、非方形 `from_diagonal`/`diagonal` 错或越界、`cross()` y 分量错、subbyte 数组/TensorRef 契约不安全、tfloat32 limits 归零、`Semaphore`/`uint128_t` 与名称不符；这些缺陷公开树同样存在。构建成功或 `Status::kSuccess` 不是数学正确性证明。

## MACA 内建、async copy 与 MMA 失效模式

- **公开头文件核对**：`arch/memory_sm80.h:45-53` 确实定义 `MACA_CP_ASYNC_ACTIVATED 0` 与 `_vmov_cp_async` extern asm（`llvm.mxc.cp.async.global.to.shared`）；`gemm/threadblock/mma_multistage.h` 的 arrive 计数如上。
- **SDK 头文件审计（旧 Wiki 记录）**：SDK 无 `_vmov_cp_async` 声明，改用 `__builtin_mxc_ldg_b*_bsm_predicator`；`MacaMmaTensorOp::operator()` 在 SDK 为空、主 `MacaMmaMultistage` 是 no-op，只有特定 i8/W8A16/W4A16 特化；`__MACA_ARCH__==1000` 守卫外无计算。
- **C500 负向实验**（`exp-c500-mctlass-base-gemm-mismatch`，2026-11-30，C500）：`mctlass::gemm::device::Gemm<half, RowMajor, ..., OpClassTensorOp, Sm80, 128x128x32, 64x64x32, 16x8x16>` 编译并启动，`can_implement=0`、launch=0，但 C[0,0] 匹配而 C[1,1] 等不匹配，`max_abs=0.0554`、`rmse=0.0173`；`-O2/-O3` 下构造函数段错误，只能 `-O0`。解释为可能选中未实现/部分特化（根因未用反汇编证明），不要把它当 Base 参考实现。
- **Mix-include 陷阱**：公开优先 `-I` 会让 SDK 专有头 `frontend_op/*`/`maca_*` 从 SDK 解析、其共同 include 却解析到公开树；公开树缺少 SDK 新增的 Maca policy/默认参数/枚举，混合构建无厂商支持，预期失败。
- **`mctlass.h` 只是 runtime glue**（`mc_runtime_types.h`、`mc_runtime_api.h`、`assert.h`），不声明 `mctlass::gemm`/`half_t`；最小 GEMM include 应使用 `<mctlass/gemm/device/gemm.h>`。旧审计记录 `mctlass_ex.h` 需要 `-std=c++17`；`maca_mma.h` 非自包含（需 `functional.h`+`gemm/gemm.h`+`maca_mma.h` 顺序）。
- **模板 warp 与硬件 wave 不同**：公开 `mctlass.h:189` 定义 `NUM_THREADS_PER_WARP = 32`，SDK 的 Maca epilogue 默认硬编码 64；C500 硬件 wave 为 64。不要因为模板常量 32 就假设硬件 32-lane。
- **`cp_async_zfill`**：公开树在 false predicate 分支显式写零；SDK 记录改为 predicated builtin 且无显式零填充代码，是否为 OOB K 尾部正确零填充需实测。

## 构建事实与使用规则

- Include 路径指向 `$MACA_PATH/include`（mcoplib 的 CMake 缺少它会 fatal error），这是 SDK 根，不是公开 checkout；参见 `doc-mcoplib-code-structure`。
- 本机记录 mxcc 1.0.0 (890c70f3aa)、MACA 3.8.2.6、C500 compute capability 8.0；C550/C600U 未在本卡独立编译或运行；C550 属同 XCORE 1.0 家族（家族继承起点，不是测量）。
- 规则：
  1. 永远不要把公开头行号粘贴进 SDK 构建；仅在 348 个字节一致头上行号通用，其他头用 `grep -n '<symbol>' /opt/maca/include/mctlass/<path>` 在真实树定位。
  2. 不要把公开 `_vmov_cp_async`、`set_slice3x3`、`__1int2bfloat16_rn` 片段复制到 SDK 代码；这些拼写无 SDK 定义。
  3. 用真实编译（mxcc 不支持 `-fsyntax-only`/`-dM`，旧记录）；先在目标树确认所选特化非空实现。
  4. 不将 `Status::kSuccess`、编译通过或 `Sm80` 标签当正确性/芯片身份证据。

## 参考与旧链接

- 旧 Wiki 页面：[mctlass](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/languages/mctlass.md)（`lang-mctlass`）；完整 48 文件 diff 与逐模块行级审计保留在该固定页面。
- 相关卡：[api-mctlass-device-gemm](../../mctlass/apis/mctlass-device-gemm.md)、[api-mctlass-threadblock-mma](../../mctlass/apis/mctlass-threadblock-mma.md)、[api-mctlass-warp-mma](../../mctlass/apis/mctlass-warp-mma.md)、[api-mctlass-arch-mma](../../mctlass/apis/mctlass-arch-mma.md)、[api-mctlass-public-core](../../mctlass/apis/mctlass-public-core.md)、[api-mctlass-public-transform](../../mctlass/apis/mctlass-public-transform.md)、[lang-mxcc](mxcc.md)、[kernel-grouped-gemm](../operators/grouped-gemm.md)
- 旧来源：`sdk-maca-3-8-2-6`、`repo-mctlass-readme-mx`、`doc-mcoplib-code-structure`、`doc-metax-mxmaca-language-compiler`、`doc-metax-c550-product-summary`、`repo-flashmla-kernel-traits`、`exp-c500-mctlass-base-gemm-mismatch`
- 旧结构化字段：`reproducibility: snippet`、`confidence: verified`、`version_sensitive: vs-mctlass-2.20.2-xcore1`；证据基础为 SDK 3.8.2.6 头文件审计 + 公开 2.20.2 SHA256 对比 + C500 Base GEMM 负向实验，不声称偏好任何实现。
