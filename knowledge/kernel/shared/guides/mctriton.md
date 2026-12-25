---
type: Guide
title: MACA 上的 mcTriton 指南
description: mcTriton 是 Triton 的 MACA 分支；区分布署 3.6 与小版本 3.0 分支，记录编译阶段、目标选项、流水线实现边界与 C500 实测样例。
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
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/languages/mctriton.md
  locator: wiki/languages/mctriton.md
- key: repo-mctriton-maca-backend
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctriton/maca-backend.md#L1-L30
  locator: sources/repos/mctriton/maca-backend.md#L1-L30
- key: code36-compiler
  role: implementation
  snapshot: practice-mctriton-eb5e9b9a
  resource: https://github.com/MetaX-MACA/mcTriton/blob/eb5e9b9a7c1f3ef644dca91aafadc961a46f3615/third_party/metax/backend/compiler.py#L111-L162
  locator: third_party/metax/backend/compiler.py#L111-L162; L241-L299; L449-L460
- key: code36-driver
  role: implementation
  snapshot: practice-mctriton-eb5e9b9a
  resource: https://github.com/MetaX-MACA/mcTriton/blob/eb5e9b9a7c1f3ef644dca91aafadc961a46f3615/third_party/metax/backend/driver.py#L105-L267
  locator: third_party/metax/backend/driver.py#L105-L267
- key: code36-pipeline-basic
  role: implementation
  snapshot: practice-mctriton-eb5e9b9a
  resource: https://github.com/MetaX-MACA/mcTriton/blob/eb5e9b9a7c1f3ef644dca91aafadc961a46f3615/third_party/metax/lib/TritonMETAXGPUTransforms/PipelineMACABasic.cpp#L1-L50
  locator: third_party/metax/lib/TritonMETAXGPUTransforms/PipelineMACABasic.cpp#L1-L50
- key: code36-async-stubs
  role: constraint
  snapshot: practice-mctriton-eb5e9b9a
  resource: https://github.com/MetaX-MACA/mcTriton/blob/eb5e9b9a7c1f3ef644dca91aafadc961a46f3615/third_party/metax/lib/TritonMETAXGPUTransforms/PipelineAsyncBase.cpp#L40-L47
  locator: PipelineAsyncBase.cpp#L40-L47; PipelineAsyncTN.cpp#L41-L48; PipelineAsyncTT.cpp#L37-L44; AddPtrOpt.cpp#L33-L40
- key: code30-compiler
  role: reference
  snapshot: practice-mctriton-7dd407c2
  resource: https://github.com/MetaX-MACA/mcTriton/blob/7dd407c26568fceaca44cb894138e5202d369805/third_party/metax/backend/compiler.py#L96-L142
  locator: third_party/metax/backend/compiler.py#L96-L142
- key: exp-mctriton
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-mctriton-vector-add-matmul.md#L1-L60
  locator: sources/experiments/exp-c500-mctriton-vector-add-matmul.md#L1-L60
- key: artifact-results
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/examples/mctriton/vector_add_matmul/results.txt#L1-L29
  locator: artifacts/examples/mctriton/vector_add_matmul/results.txt#L1-L29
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
- lang-mctriton
- mctriton
- triton-maca
- mctriton
- triton
- maca
- codegen
- lowering
- mma
- pipeline
- autotune
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: branch-axes
  kind: code
  section: 分支与版本轴
  scope:
    platforms:
    - c500
  evidence:
  - code36-compiler
  - code30-compiler
  - repo-mctriton-maca-backend
  note: 3.6 固定在 eb5e9b9a、3.0 固定在 7dd407c2；3.0 提交日期更晚但版本更旧，不能按日期排序。3.6 的 MACAOptions 无 extra_options 且 num_warps 仅要求 2 的幂；3.0 有 extra_options 且限制 num_warps<=16。
- id: compile-chain-and-options
  kind: code
  section: 编译链与目标选项
  scope:
    platforms:
    - c500
  evidence:
  - code36-compiler
  - code36-driver
  - code36-pipeline-basic
  - code36-async-stubs
  locator: third_party/metax/backend/compiler.py#L111-L162,L241-L299,L449-L460; driver.py#L262-L267
  note: 阶段键为 ttir/ttgir/mlir/llir/mcfatbin；MACAOptions 默认 num_warps=4、num_stages=3、warp_size=64、pipeline=basic；launcher 线程数 64*num_warps；basic 走 PipelineMACABasic，cpasync 系列在 3.6 pin 上 AddPtrOpt/PipelineAsync* 的 runOnOperation 为空实现。
- id: c500-sanity-record
  kind: doc
  section: C500 实测样例与边界
  scope:
    platforms:
    - c500
  evidence:
  - exp-mctriton
  - artifact-results
  - exp-c500-device-query
  locator: artifacts/examples/mctriton/vector_add_matmul/results.txt#L1-L29
  note: 已安装 triton 3.6.0+metax3.8.2.2 在 C500 上：vector add(1<<20 fp32) median 0.02330 ms；256^3 fp16 matmul ns=2 median 0.01997 ms，输出含
gaps: []
---
# MACA 上的 mcTriton 指南

mcTriton 是 Triton 的 MACA 分支。已安装的 `triton 3.6.0+metax3.8.2.2` 是 2026-11-30 主机上的运行运行时；源码分支 `3.6` 与 `3.0` 是两条独立研究线。不要把 Triton/NVIDIA 语义直接套到 `pipeline` 名称或分支文档上。

## 分支与版本轴

| 线 | 提交 | 日期（旧 Wiki 记录） | 版本角色 |
|---|---|---|---|
| 3.6 | `eb5e9b9a` | 2026-05-21 | 主对照线与已安装 3.6.0+metax3.8.2.2 对应；本卡主要引用该提交 |
| 3.0 | `7dd407c2` | 2026-06-02 | 比较线；提交日期更晚但版本更旧，不能按日期排序 |

在固定源码中可核对到的差异：3.6 的 `MACAOptions`（`third_party/metax/backend/compiler.py:111-162`）没有 `extra_options`，只要求 `num_warps` 为 2 的幂；3.0 的同类选项（`compiler.py:96-142`）包含 `extra_options` 并限制 `num_warps <= 16`。3.0 树中还有 `PipelineMACA.cpp`、`PrefetchMACA.cpp`、`SharedToDotOperandMMAMACA.cpp`，而 3.6 使用 `PipelineMACABasic.cpp` 等新集合。

## 编译链与目标选项

`third_party/metax/backend/compiler.py:449-460` 在 3.6 注册五个阶段键：

```python
stages["ttir"] = lambda src, metadata: self.make_ttir(src, metadata, options)
stages["ttgir"] = lambda src, metadata: self.make_ttgir(src, metadata, options, capability)
stages["mlir"] = lambda src, metadata: self.make_mlir(src, metadata, options, capability)
stages["llir"] = lambda src, metadata: self.make_llir(src, metadata, options, capability)
stages["mcfatbin"] = lambda src, metadata: self.make_mcfatbin(src, metadata, options, capability)
```

这证明阶段键与顺序，但不单独证明每个 lowering 的内部行为或已安装 wheel 与源码完全一致。链路可概括为：

```text
Python Triton DSL -> TTIR -> TTGIR (MACA MMA encoding/layout/pipeline/prefetch)
  -> MLIR -> LLVM IR (llvm.mxc.mma.*) -> mcfatbin
```

- **目标/启动**：C500 用 `GPUTarget('maca', arch=80, warp_size=64)`（旧 Wiki 记录）；3.6 `driver.py:262-267` 的 launcher 以 `mcModuleLaunchKernel(..., 64*num_warps, 1, 1, ...)` 启动，线程数固定由 64 乘 `num_warps`。
- **MACAOptions（3.6 固定源码）**：`num_warps=4`（必须为 2 的幂）、`num_ctas=1`、`num_stages=3`、`warp_size=64`（声明值；lowering 中 `add_convert_to_ttgpuir(..., opt.num_warps, 64, ...)` 也硬编码 64）、`pipeline="basic"`、`scenario=""`（`;` 分隔）、`pipeline_load_num=-1`、`inner_stages` 长度必须为 2；输出扩展名 `mcfatbin`。
- **流水线实现边界**：`pipeline="basic"` 调用 `add_pipeline_maca`，对应真实实现的 `PipelineMACABasic.cpp`；`cpasync`/`cpasync-mixed` 分支调用 `AddPtrOpt` 与 `PipelineAsyncTN/TT/Base`，但在 3.6 pin 上这四个文件的 `runOnOperation()` 都是立即 `return` 的空实现（`AddPtrOpt.cpp:33`、`PipelineAsyncBase.cpp:40` 等），因此不能假设选择 `cpasync` 就生成异步拷贝流水线。`pipeline` 为空时回退到标准 Triton pipeline。
- **选项解析**：`scenario` 会被解析为多个开关（如 `unprefetch`、`fullstage`、`storeCoalesce`、`reduceSmemUsage`）；`inner_stages` 长度不是 2 时断言失败。

## C500 实测样例与边界

归档 KernelWiki 实验（2026-11-30，C500，MACA 3.8.2.6，torch 2.10.0+metax3.8.2.2，已安装 `triton 3.6.0+metax3.8.2.2`）：

- vector add，`1<<20` FP32：与参考精确一致（max diff 0），median `0.02330 ms`。
- `256³` FP16 matmul：`max_abs=0.03125`（seed 依赖；100 seed 扫描为 0.0078125–0.0625），mean rel 约 `6e-7` 是截断指标；artifact `results.txt` 记录 `num_stages=2` median `0.01997 ms`、默认 `num_stages=3` median `0.01894 ms`（旧实验页写的 `0.02022 ms` 是较早记录，二者都仅指该次运行）。
- TTGIR 出现 `#ttg.maca_mma<{versionMajor=2, warpsPerCTA=[2,2], elementsMNK=[1,1,4], ...}>`；LLIR 出现 `llvm.mxc.mma.f32.16x16x16f16` 调用；产物键 `ttir/ttgir/mlir/llir/mcfatbin`。
- `do_bench` 在该构建默认返回 **mean**，上面的 median 是用 `return_mode='median'` 重测的。

这些是单形状、单构建、单主机的正确性/延迟 sanity，不是峰值性能或跨形状结论。

## 差异与陷阱

- 3.6 树中存在 `PipelineMACABasic`、`OptimizeSmemUsage`、`ChangeTransOpGraph` 以及 scan/histogram/memory/fp4 lowering；`third_party/triton_dist/maca_tests` 下有 MACA 测试，但核心 `test/` 与 `python/test/unit` 未覆盖 MACA 专属行为（旧 Wiki 记录 `is_maca()` 存在但未使用）。
- 旧 Wiki 记录已安装 wheel 的后端是 3.6 之后的小补丁（新增 `xcore1500/xcore1600` 的 capability 86/89 路径）；C500（capability 80）不触发这些路径，且该补丁未由本仓源码重新核对。
- 不要把 `pipeline="cpasync"` 的名字当作 NVIDIA PTX `cp.async` 语义；在 3.6 pin 上相关 pass 是空 stub。
- 分支 3.0 的文档与 pass 集合不是 3.6 的能力说明；不要跨分支复用文件行号或结论。

## 参考与旧链接

- 旧 Wiki 页面：[mctriton](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/languages/mctriton.md)（`lang-mctriton`）
- 相关卡：[lang-tilelang-maca](tilelang-maca.md)、[lang-cuda-cpp-maca](cuda-cpp-maca.md)、[technique-software-pipeline](../optimizations/software-pipeline.md)、[kernel-quantization](../operators/quantization.md)
- 旧来源：`repo-mctriton-maca-backend`、`sdk-maca-3-8-2-6`、`exp-c500-device-query`、`doc-metax-public-release-notes`、`exp-c500-mctriton-vector-add-matmul`
- 旧结构化字段：`reproducibility: snippet`、`confidence: verified`；3.6 源码树、已安装 wheel 版本与一次 C500 vector-add/matmul 实验为主要证据，autotune 与流水线声明在旧 Wiki 中属源码阅读。
