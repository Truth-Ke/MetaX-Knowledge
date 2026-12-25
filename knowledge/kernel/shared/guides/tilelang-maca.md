---
type: Guide
title: MACA 上的 TileLang 指南
description: TileLang 是 Python tile DSL 路线，独立于 mcTlass 与 Triton；区分布署 wheel、TileLang-Metax 源树与 TileOPs 锁定的多个版本，记录构建、内建与已测样例边界。
tags:
- task.lookup
- task.implementation
- topic.compilation
- topic.tooling
- topic.architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/languages/tilelang-maca.md
  locator: wiki/languages/tilelang-maca.md
- key: repo-tilelang-metax-maca-backend
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/tilelang-metax/maca-backend.md#L1-L23
  locator: sources/repos/tilelang-metax/maca-backend.md#L1-L23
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
- key: repo-op-optimization-tilelang-build
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/op_optimization/tilelang-build.md#L1-L20
  locator: sources/repos/op_optimization/tilelang-build.md#L1-L20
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
- key: artifact-run-bf16
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/tilelang/bf16_gemm_512/run_bf16.log
  locator: artifacts/examples/tilelang/bf16_gemm_512/run_bf16.log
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
aliases:
- lang-tilelang-maca
- tilelang-maca
- tilelang
- tileops
- maca
- build
- codegen
- pipeline
- async-copy
- mma
- autotune
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: tilelang-version-axes
  kind: doc
  section: 必须区分的三个版本轴
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - repo-tileops-readme
  - tileops-local-pyproject
  - repo-op-optimization-tilelang-build
  locator: pyproject.toml#L1-L20; sources/repos/tileops-metax/README.md#L1-L30
  note: 已安装 0.1.9+maca、TileLang-Metax d0232872（旧 Wiki 标 0.1.15）与 TileOPs 锁定版本不可合并；本地 TileOPs 86be53a7 的 pyproject 现写 tilelang==0.1.15/torch>=2.14，而 KernelWiki 快照 91622187 记录的是 tilelang==0.1.12/torch 2.13，显示 pin 漂移。
- id: tilelang-intrinsics-boundary
  kind: code
  section: 目标、构建与内建（版本敏感）
  scope:
    platforms:
    - c500
  evidence:
  - old-wiki
  - repo-tilelang-metax-maca-backend
  - repo-op-optimization-tilelang-build
  locator: wiki/languages/tilelang-maca.md
  note: 旧 Wiki 固定快照记录 TileLang-Metax d0232872 的目标注册/构建/内建与死代码路径（T.async_copy、T.maca_async_copy 参数版本差异、T.gemm 经宏发射 __builtin_mxc_mma_16x16x16bf16、warpgroup/set_max_nreg 定义 assert(false)、gemm_sp.h 未被实际使用）；本地未检出 tilelang-metax 源树，行号/源码阅读证据须回旧快照与目标 pin 复查。
- id: tilelang-c500-example
  kind: doc
  section: C500 实测样例与边界
  scope:
    platforms:
    - c500
  evidence:
  - exp-tilelang-gemm
  - artifact-readme
  - artifact-run-bf16
  - exp-c500-device-query
  locator: artifacts/examples/tilelang/bf16_gemm_512/README.md#L1-L27
  note: 已安装 0.1.9+maca 在 C500 上跑 BF16 512^3：cold compile+JIT 4.86-5.11 s、max_abs=0.125、median 0.0387 ms/6.944 TFLOPS，torch 0.0223 ms/12.053 TFLOPS；生成 0 memcpy_async 与 2 个 __builtin_mxc_mma_16x16x16bf16；单形状/单 wheel，非性能峰值；双 barrier 变体 SIGFPE。
gaps: []
---
# MACA 上的 TileLang 指南

TileLang 是 Python tile DSL 路线，独立于 mcTlass 与 Triton：它有自己的 target 注册、codegen、layout 代数与运行时。本页区分三个不能合并的版本来源，记录构建路径、版本敏感的内建与已记录的 C500 样例。注意：本仓本地材料没有检出 `tilelang-metax` 源树；涉及 `d0232872` 源码行的细节来自旧 Wiki 固定快照的源码阅读记录，需在目标 pin 上复查；本地可核对的是 TileOPs 的 `pyproject.toml` 与 KernelWiki 归档实验/日志。

## 必须区分的三个版本轴

| 版本来源 | 标识 | 说明 |
|---|---|---|
| 本机安装 wheel `0.1.9+maca` | `/opt/conda/.../tilelang`（旧记录） | 较老 layout，无 `tilelang/maca` 包，缺少部分 async 内建；已做一次 C500 BF16 GEMM 实验 |
| TileLang-Metax `dev` `0.1.15` | 旧 Wiki 记录 pin `d0232872` | 当前较新源树，含 `tilelang/maca` 包；本任务本地无 clone |
| TileOPs 锁定版本 | 旧 Wiki 记录 `0.1.11`/`eeb2c9d0` 与 `pyproject 0.1.12`；本地 clone `86be53a7` 的 `pyproject.toml:10-11` 为 `torch>=2.14.0,<2.15.0`、`tilelang==0.1.15` | KernelWiki 快照与本地 clone 已不同；wheel、submodule SHA 与 `pyproject` pin 是三个独立事实，不能互相替代 |

## 目标、构建与内建（版本敏感）

- **目标**：`@tilelang.jit(target="maca")`；target kind `maca` 由 `src/maca/runtime/maca_target_kind.cc` 注册（旧 Wiki 记录 `xcore1000`、warp 64）。在已安装 `0.1.9+maca` 上 `Target("maca")` 可用并打印 MACA 目标串。
- **构建**：`USE_MACA=ON`（或 SDK 路径）位于 `cmake/BackendOptions.cmake`、`cmake/FindMACA.cmake`、`src/maca/CMakeLists.txt`；通过 `tilelang/contrib/mxcc.py` 调用 `mxcc`。历史失败模式（`op_optimization` 记录，MACA 3.5.3.20/TileLang `f1ca0fb9`）：缺 `USE_MACA` 会报 `Target kind "maca" is not defined`，陈旧 build dir 会引发 ninja 错误；该记录不是当前安装指南，但“清 build dir、确认 USE_MACA”仍是排障起点。
- **内建与 API（旧 Wiki 对 `d0232872` 的源码阅读记录，需复查行号）**：
  - `T.async_copy` 经 copy analysis 映射到 MACA `memcpy_async`；内部 op 为 `tl.maca_memcpy_async`，不存在 `T.maca_memcpy_async` 或 `T.allc_maca_barrer`。
  - `T.maca_async_copy` 在 dev 版本无 barrier 参数，但在 pinned/安装版本要求 barrier 位置参数；`T.alloc_maca_barrier`、`T.maca_barrier_arrive_and_wait` 各版本都有；`T.mxc_barrier_inst`/`T.mxc_arrive_gvmcnt` 为 dev-only。
  - `T.gemm` 在稠密 tile 上经 macro emitter 发出 `__builtin_mxc_mma_16x16x16bf16`，不一定走 `src/tl_templates/maca/gemm.h` 的 `gemm_ss`。
  - `tl.warpgroup_arrive/commit_batch/wait` 与 `tl.set_max_nreg` 在 `codegen_maca.cc` 被发射为 `tl::warpgroup_*` / `tl::warpgroup_reg_alloc|dealloc`，但对应模板定义位于 `src/tl_templates/maca/intrin.h:60-78,130-136` 且全部是 `assert(false)`；`tl.no_set_max_nreg` 被作为 no-op 丢弃。因此 warp-specialized/register-hint IR 没有 MACA 实现：断言或（NDEBUG 下）静默空操作；默认 dense `T.gemm` 是否触发该路径属源码阅读结论，需按运行时验证。
  - **warp 宽度不一致**：旧记录中 `canonical_warp_idx_sync` 在 64-lane wave 下使用 32-bit shuffle mask（`__shfl_sync(0xffffffff, ...)`），而 `tl_shuffle_elect` 使用 `UINT64_MAX`；本任务无硬件运行判定哪个 helper 正确，使用前需测试。
  - **`gemm_sp.h` 死路径**：旧记录称 C++ 稀疏 GEMM 模板 `src/tl_templates/maca/gemm_sp.h` 包含 SDK 的 `default_mma_core_sparse_sm80.h` 并假设 32-lane（`threadIdx.x / 32`、`% 32`），且受未设置的 `enable_sparse_gemm_{false}` 门控，不参与实际 `T.gemm_sp`；实际 `T.gemm_sp` 经 `maca.GemmSPMMA` 的 macro 发射 `__builtin_mxc_mma_*`。该结论同样是源码阅读，未经运行时验证。
- **API 稳定性**：dev-only API 在安装 wheel 上可能因缺 `PassConfigKey` 失败；旧记录提示 `src/maca/op/gemm.cc` 的 FP8 路径是 fatal-path TODO，不要假定可用；安装 wheel 的确切 git SHA 未知，必须记录 wheel 版本。

## C500 实测样例与边界

归档 KernelWiki 实验（`artifacts/examples/tilelang/bf16_gemm_512/`，2026-11-30，C500，MACA 3.8.2.6，torch 2.10.0+metax3.8.2.2，已安装 TileLang `0.1.9+maca`）：BF16 `M=N=K=512`，blocks 64/64/64，128 线程。

- cold cache 编译+JIT：原始 5.11 s，复跑 4.86 s；warm cache 约 1.7 s，不可与 cold 直接比较。
- 正确性：`assert_close(2e-2)` PASS，`max_abs_err=0.125`，`max_rel_err=1.10e-3`。注意脚本打印的 `max_rel_err` 是 `max_abs / max|ref|`，不是逐元素最大相对误差。
- 性能：median `0.0387 ms` = `6.944 TFLOPS`；同日 torch.matmul `0.0223 ms` = `12.053 TFLOPS`，该形状下 TileLang 为 `0.576×`。
- 生成核：0 个 `memcpy_async`、2 个 `__builtin_mxc_mma_16x16x16bf16`；显式单 barrier `maca_async_copy` 变体 PASS 并发射 1 个 `memcpy_async`；`alloc_maca_barrier(2)` + `bar[0]/bar[1]` 在 `LegalizeVectorizedLoop` 确定性崩溃（SIGFPE）。
- **反例/边界**：单形状、单 wheel、单主机；不是 TileLang 通用性能结论，也没有验证 dev/pinned 版本。warm/cold cache 混比、单次运行或把输出指标当逐元素相对误差都会误判。

## 参考与旧链接

- 旧 Wiki 页面：[tilelang-maca](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/languages/tilelang-maca.md)（`lang-tilelang-maca`）
- 相关卡：[lang-mctlass](mctlass.md)、[lang-mctriton](mctriton.md)、[technique-async-copy-maca](../optimizations/async-copy-maca.md)、[kernel-grouped-gemm](../operators/grouped-gemm.md)、[kernel-moe](../operators/moe.md)
- 旧来源：`repo-tilelang-metax-maca-backend`、`repo-tileops-readme`、`sdk-maca-3-8-2-6`、`exp-c500-device-query`、`repo-op-optimization-tilelang-build`、`exp-c500-tilelang-bf16-gemm`
- 旧结构化字段：`reproducibility: snippet`、`confidence: verified`、`version_sensitive: vs-tilelang-0.1.9-maca`；证据基础为 pinned TileLang-MACA 源树、已安装 wheel 与一次 C500 实验，0.1.11/0.1.15 行为旧 Wiki 未验证，本任务亦未在本地重跑。
