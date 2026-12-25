---
type: Guide
title: mxcc 编译器与 MACA 目标
description: mxcc 是 MACA 设备编译驱动，接受 CUDA 兼容 C/C++ 与 .maca 源并生成 xcore 目标产物；记录已观察版本、用法、宏、检查手段与常见误区。
tags:
- task.implementation
- task.lookup
- topic.compilation
- topic.tooling
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/languages/mxcc.md
  locator: wiki/languages/mxcc.md
- key: sdk-env
  role: primary
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md#L1-L80
- key: mxcc-version
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/compile/sdk-3.8.2.6/mxcc-version.txt#L1-L4
  locator: artifacts/compile/sdk-3.8.2.6/mxcc-version.txt#L1-L4
- key: exp-c500-device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L57-L117
  locator: sources/experiments/exp-c500-device-query.md#L57-L117
- key: doc-mxmaca-language-compiler
  role: constraint
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-mxmaca-language-compiler.md#L1-L34
  locator: sources/docs/metax-mxmaca-language-compiler.md#L1-L34
- key: repo-maca-samples-readme
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/maca-samples/readme.md#L1-L20
  locator: sources/repos/maca-samples/readme.md#L1-L20
- key: repo-mcoplib-readme
  role: supporting
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mcoplib/README.md#L1-L27
  locator: sources/repos/mcoplib/README.md#L1-L27
- key: mcflashinfer-macro
  role: implementation
  snapshot: practice-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/include/flashinfer/attention/mla.cuh#L31-L39
  locator: include/flashinfer/attention/mla.cuh#L31-L39; prefill_utils.cuh#L107
- key: template-build
  role: example
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/mctlass-dense-gemm/README.md#L95-L118
  locator: artifacts/templates/mctlass-dense-gemm/README.md#L95-L118
aliases:
- lang-mxcc
- mxcc
- maca-compiler
- maca
- mxcc
- build
- compile-artifact
- codegen
- porting
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: observed-mxcc-env
  kind: doc
  section: 已观察环境
  scope:
    platforms:
    - c500
  evidence:
  - sdk-env
  - mxcc-version
  - exp-c500-device-query
  locator: artifacts/compile/sdk-3.8.2.6/mxcc-version.txt#L1-L4
  note: 本机记录为 mxcc 1.0.0 (890c70f3aa)、MACA 3.8.2.6、KMD 2.15.9、torch 2.10.0+metax3.8.2.2；C500 设备查询报告 compute capability 8.0（兼容号）。
- id: mxcc-usage-and-targets
  kind: code
  section: 基本用法与目标/宏
  scope:
    platforms:
    - c500
  evidence:
  - sdk-env
  - template-build
  - mcflashinfer-macro
  - repo-maca-samples-readme
  locator: artifacts/templates/mctlass-dense-gemm/README.md#L103-L118; include/flashinfer/attention/mla.cuh#L31-L39
  note: 本机样本/模板使用 mxcc -x maca --maca-path=/opt/maca；C500 目标为 xcore1000，McFlashInfer 按 __MACA_ARCH__ 值 1000/1500/1600 分支；记录准确命令、版本与 include 路径仍属调用方责任。
- id: mxcc-checks-and-pitfalls
  kind: doc
  section: 编译检查与常见误区
  scope:
    platforms:
    - c500
  evidence:
  - doc-mxmaca-language-compiler
  - old-wiki
  - sdk-env
  note: mxcc 不支持 -fsyntax-only/-dM、mctlass_ex.h 需 C++17、成功编译不等于正确/性能；记录文件中原有 LLVM 19.1.3 等细节属旧 Wiki 报告，未在目标工具链重新执行命令验证。
gaps: []
---
# mxcc 编译器与 MACA 目标

`mxcc` 是 MACA 设备编译驱动：接受 CUDA 兼容 C/C++ 与 `.maca` 源文件，面向 `xcore` 架构生成产物。本页记录已捕获的 3.8.2.6 环境、已验证命令形态、目标/宏映射、可用的编译检查手段与常见误区。所有版本与命令结论限定于固定环境；将在其他 SDK/驱动上迁移时需重新采集。

## 已观察环境

- `mxcc --version`：`mxcc version 1.0.0 (890c70f3aa)`，`Target: x86_64-unknown-linux-gnu`，`InstalledDir: /opt/maca-3.8.2/mxgpu_llvm/bin`（保存在 KernelWiki `artifacts/compile/sdk-3.8.2.6/mxcc-version.txt`）。
- MACA 3.8.2.6、KMD 2.15.9、torch `2.10.0+metax3.8.2.2`；本地样本/模板构建记录与这些版本一致。
- C500 `torch.cuda.get_device_properties(0)` 报告 compute capability **8.0**，是 MACA 兼容编号，不是 NVIDIA SM 8.0；wave size 为 64。
- 旧 Wiki 页面记录 LLVM 19.1.3 与 `/opt/maca` 安装路径；本卡的版本/路径陈述优先引用上述固定环境文件，未在目标工具链重新运行编译器验证 LLVM 版本。

## 基本用法与目标/宏

```bash
mxcc --version
mxcc -x maca --maca-path=/opt/maca kernel.maca -o kernel
mxcc -x maca --maca-path=/opt/maca -I include -std=c++17 kernel.cu -o kernel
```

- KernelWiki 记录 MACA samples 用 `make` 以 `-x maca --maca-path=/opt/maca` 编译，C500 目标为 `xcore1000`；`mcoplib` 构建加入 `$MACA_PATH/include` 并依赖 SDK 的 mctlass 头。
- 固定模板的实际命令（`artifacts/templates/mctlass-dense-gemm/README.md`）：`mxcc -x maca -std=c++17 -O2 -Wno-macro-redefined -I/opt/maca/include src/dense_gemm.cu -o build/dense_gemm --maca-path=/opt/maca -lmcruntime`。
- **目标与宏**：
  - `__MACA_ARCH__` 观察值：`1000/1008`（C500 家族）、`1500`（C600/xcore1500）、`1600`（C600U，见 mcoplib 的 C600 指南与 `vec_dtypes.cuh`）；McFlashInfer 在 `mla.cuh:31-39` 等处按 1000/1500 分支。
  - 旧 Wiki 记录 `xcore1500` 通过 `--offload-arch=xcore1500` 选择；C550 属 xcore1000 家族继承，但材料中没有 C550 专用目标字符串，需在 C550 主机确认。
  - 旧 Wiki 记录：在 `__MACA_ARCH__` 下 mcTlass 启用 `MCTLASS_ARCH_MMA_SM80_ENABLED` 与 `MCTLASS_ARCH_WMMA_ENABLED`；`SM70/SM75` 相关宏还要求 `__CUDACC_VER_MAJOR__`，而 mxcc 不定义它。`Sm80` 是模板标签，不是芯片身份。
- **便携代码守卫**：使用 `#if defined(__MACA_ARCH__)`；不要把 `__MACA__` 当后端宏（mcoplib/attention 仓库未使用），也不要把构建标志 `USE_MACA` 当设备宏。

## 编译检查与常见误区

- **检查产物**：保存准确命令、`mxcc --version`、include 路径与目标。旧 Wiki 记录 `mxcc` 不支持 `-fsyntax-only` 或 `-dM`，需要真实编译；这一行为未在目标工具链复核，若依赖请先在目标工具链验证。
- **语言标准**：旧 Wiki 记录 `mctlass_ex.h` 需要 `-std=c++17`，否则在 cute 处编译失败；模板命令均显式使用 `-std=c++17`。
- **资源报告**：旧 Wiki 记录编译器可给出寄存器/共享内存报告；MACA samples 观察 `vectorAdd` 为 6 MT/12 ST regs、0 shared，`sharedMemory` 为 48 MT/24 ST、2048 B shared、`staticMaxWarps/PEU: 8`。这是样本报告，不是普适资源上限。
- **工具名不可互换**：`cucc`、`mxcc`、`mxgpu_llvm` 相关但版本与职责不同，记录日志时必须写清楚。
- **反例**：
  - 编译成功不是正确性或性能结果；例如带 NVIDIA PTX 的路径能编译也不代表原生 MACA 语义。
  - `-arch=sm_80` 是 NVIDIA 习惯；MACA 构建使用 `--offload-arch=xcore1000`（或 `cucc` bridge），不要复用旧 Makefile 标志。
  - 二进制中嵌入的架构字符串需用 `mx-smi`/设备查询验证，不要凭文件名猜测芯片。

## 补充：CLI 选项与设备链接（补充卡）

当需要查阅 mxcc 的完整 CLI 选项矩阵、`-fgpu-rdc`/`--maca-link` 设备链接、寄存器上限、fast-math 默认值或模板构建配方时，跳转补充卡 [mxcc CLI 选项语义与设备链接](mxcc-cli-options-and-device-link.md)。该补充卡来自 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录的来源材料，未在目标工具链复跑；引用具体 flag 前仍需用 `mxcc -V`/`--help` 与真实编译核对。

## 参考与旧链接

- 旧 Wiki 页面：[mxcc](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/languages/mxcc.md)（`lang-mxcc`）
- 相关卡：[lang-mctlass](mctlass.md)、[lang-cuda-cpp-maca](cuda-cpp-maca.md)、[hw-compiler-targets](../../../metax/hardware/guides/compiler-targets.md)、[lang-tilelang-maca](tilelang-maca.md)、[build-reproducibility](../runbooks/build-reproducibility.md)
- 旧来源：`sdk-maca-3-8-2-6`、`exp-c500-device-query`、`doc-metax-mxmaca-language-compiler`、`repo-maca-samples-readme`、`repo-mcoplib-readme`
- 旧结构化字段：`reproducibility: snippet`、`confidence: verified`、`version_sensitive: vs-mxcc-1.0.0-target`；证据基础为已安装 mxcc/SDK 目标头与 C500 运行时查询，产品到目标映射部分为 source-reported，无 C550 主机。
