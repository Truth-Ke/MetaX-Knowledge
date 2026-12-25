---
type: Guide
title: 'MACA compiler targets: mxcc, __MACA_ARCH__ and xcore device images'
description: MACA 编译目标四个独立轴：SDK/编译器版本、--offload-arch 设备镜像、__MACA_ARCH__ 预处理分支、运行时设备属性；明确 xcore1000/1500/1600 映射、C600U 冲突与 compute capability 8.0 不等于 SM 8.0，并加入 mcoplib@39511c53 的 C600-U 软件证据（设备名门控、四 target 集合、AP 报告口径冲突）。
tags:
- task.lookup
- task.debugging
- topic.compilation
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-22'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/compiler-targets.md#L1-L390
  locator: wiki/hardware/compiler-targets.md
  role: reference
- key: mcoplib-cmake
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/CMakeLists.txt#L1-L640
  locator: CMakeLists.txt
  role: implementation
- key: mcoplib-c600u-routing
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/moe_init_routing_v4.cu#L1-L2074
  locator: op/moe_init_routing_v4.cu
  role: implementation
- key: mcoplib-scale-quant
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/scale_dynamic_quant.cu#L1-L717
  locator: op/scale_dynamic_quant.cu
  role: implementation
- key: mcoplib-c600-guide
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L1-L1264
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: mcoplib-c600u-triton
  snapshot: hardware-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L1-L685
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: reference
- key: exp-c500-device-query
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L1-L117
  locator: sources/experiments/exp-c500-device-query.md
  role: evidence
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: doc-metax-mxmaca-language-compiler
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-mxmaca-language-compiler.md#L1-L34
  locator: sources/docs/metax-mxmaca-language-compiler.md
  role: reference
- key: doc-mcoplib-build-summary
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-build-summary.md#L1-L18
  locator: sources/docs/mcoplib-build-summary.md
  role: reference
- key: doc-mcoplib-c500-optimization-guide
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-c500-optimization-guide.md#L1-L25
  locator: sources/docs/mcoplib-c500-optimization-guide.md
  role: reference
- key: doc-metax-public-release-notes
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-public-release-notes.md#L1-L22
  locator: sources/docs/metax-public-release-notes.md
  role: reference
- key: repo-mctlass-readme-mx
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/mctlass/README_MX.md#L1-L101
  locator: sources/repos/mctlass/README_MX.md
  role: reference
- key: repo-flashmla-kernel-traits
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/kernel-traits.md#L1-L25
  locator: sources/repos/flashmla/kernel-traits.md
  role: reference
- key: repo-flashattn-kernel-traits
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashattn/kernel-traits.md#L1-L21
  locator: sources/repos/flashattn/kernel-traits.md
  role: reference
- key: repo-flashmla-readme
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/repos/flashmla/README.md#L1-L106
  locator: sources/repos/flashmla/README.md
  role: reference
- key: doc-metax-c550-profile
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-c550-profile.md#L1-L37
  locator: sources/docs/metax-c550-profile.md
  role: reference
- key: doc-mcoplib-operator-manual
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-operator-manual.md#L1-L33
  locator: sources/docs/mcoplib-operator-manual.md
  role: reference
- key: doc-mcoplib-c600-optimization-guide
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/mcoplib-c600-optimization-guide.md#L1-L20
  locator: sources/docs/mcoplib-c600-optimization-guide.md
  role: reference
- key: doc-metax-gemm-optimization
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-gemm-optimization.md#L1-L22
  locator: sources/docs/metax-gemm-optimization.md
  role: reference
aliases:
- hw-compiler-targets
- mxcc target
- xcore1000
- xcore1500
- MACA_ARCH
- compute capability 8.0
- MACA device image
- codegen
- version
- sdk-header
- MetaX C600-U 是哪个编译 target
- C600-U 编译 target
- xcore1600
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: compiler-four-axes
  kind: doc
  section: 核心结论
  scope:
    platforms:
    - c500
    - c550
    - c600u
    sdk: 3.8.2.6
  evidence:
  - wiki
  - sdk-maca-3-8-2-6
  - doc-metax-mxmaca-language-compiler
  locator: wiki/hardware/compiler-targets.md#L23-L36
  note: 编译目标分为 SDK 版本、--offload-arch、__MACA_ARCH__ 预处理宏、运行时设备属性四个轴；compute capability 8.0 是 MACA 兼容号，不是 xcore1000 或 SM 8.0。
- id: compiler-target-map
  kind: code
  section: 适用条件与反例
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - wiki
  - doc-mcoplib-build-summary
  - doc-mcoplib-c500-optimization-guide
  - doc-mcoplib-c600-optimization-guide
  - doc-metax-public-release-notes
  locator: wiki/hardware/compiler-targets.md#L23-L36
  note: C500=xcore1000（另有 xcore1008）、C600=xcore1500、C550 无独立 target 属 xcore1000 family-inherited；C600U 的 xcore1500/xcore1600 冲突未消解；-arch=sm_80 只是 cu-bridge 兼容级别。mcoplib@39511c53 CMakeLists.txt:307 实际发出 xcore1000/xcore1008/xcore1500/xcore1600 四目标。
- id: compiler-conflicts
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
    sdk: 3.8.2.6
  evidence:
  - wiki
  - repo-mctlass-readme-mx
  - repo-flashmla-kernel-traits
  - repo-flashattn-kernel-traits
  locator: wiki/hardware/compiler-targets.md#L37-L80
  note: 映射多来自消费者构建文件/注释（source-reported），xcore1089/xcore1501 仅陈旧文本已否定；未重新执行 mxcc 探针，C600U/C550 无主机验证。C600U 的 mcoplib 软件设备名门控与 AP 报告 32/64 vs mpc 28 冲突见 compiler-c600u-software-evidence。
- id: compiler-c600u-software-evidence
  kind: code
  section: C600-U 软件证据与 AP 报告口径
  scope:
    platforms:
    - c600u
  evidence:
  - mcoplib-cmake
  - mcoplib-c600u-routing
  - mcoplib-scale-quant
  - mcoplib-c600-guide
  - mcoplib-c600u-triton
  - wiki
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L24-L50
  note: mcoplib@39511c53 在 USE_MACA 下按 props->warpSize==64 && name=="MetaX C600-U" 门控 inverse sort/MXFP4/BF16/Float4_e2m1fn_x2 分派（op/moe_init_routing_v4.cu:155-162,1857-1871,1892-1898）；CMakeLists.txt:307 同时发 xcore1000/xcore1008/xcore1500/xcore1600；scale_dynamic_quant.cu:67-87 以 __MACA_ARCH__>=1600&&<1700 门控 fp8 pack 并注 arch1600=C600-U，c600 guide:1019 称 C600=__MACA_ARCH__==1600，与旧 Wiki registry c600u xcore1500 冲突；AP 报告口径 c600 guide:32 称物理 32 AP/mpc 28，:467 称物理 64/mpc 28，triton guide:65 称 64 AP；这些是软件/文档证据非主机实测，不能外推 C550 或当 C600=C600-U。
---
# MACA compiler targets: mxcc, __MACA_ARCH__ and xcore device images

## 核心结论

- 编译时必须区分四个轴：SDK/编译器发布（如 MACA 3.8.2.6、mxcc 1.0.0）、`--offload-arch=xcoreNNNN` 设备镜像、预处理宏 `__MACA_ARCH__`、运行时设备属性（104 AP、wave 64、compute capability 8.0）；它们相关但不可互换。
- C500 对应 xcore1000（另有 xcore1008 同属 C500 分支的代码注释记录）；C600 对应 xcore1500；C550 按 xcore1000 family-inherited；C600U 存在 xcore1500 注册表与 xcore1600 mcoplib 注释/构建的冲突，未消解。
- compute capability 8.0 是 MACA 兼容号，不是 xcore1000 目标，也不是 NVIDIA SM 8.0；FlashMLA 按 `major*100+minor` 期望 1000/1500，而 torch 报 8.0，两个 API 的版本轴不同。
- `-arch=sm_80` 是 cu-bridge 接受的 CUDA 兼容级别，不是 MACA 设备镜像；mcoplib CMake 实际发出 xcore1000/xcore1008/xcore1500/xcore1600 四个 offload target。
- xcore1089、xcore1501 只出现在陈旧 README/CLAUDE 文本，没有任何 CMake/setup 目标使用，应视为已否定构建目标。
- 固定公开源码 mcoplib@39511c53 证明 C600-U 的软件设备名字符串为 `MetaX C600-U`（需 `warpSize==64`），构建命令同时发出 xcore1000/xcore1008/xcore1500/xcore1600 四镜像，且 `__MACA_ARCH__>=1600 && <1700` 门控 FP8 pack；但 registry 的 xcore1500 与 mcoplib 的 xcore1600 冲突仍未消解，不能写成唯一 target。

## 按问题选读

| 要解决的问题 | 页内定位 |
|---|---|
| SDK/mxcc、`--offload-arch`、`__MACA_ARCH__`、运行时属性四个轴怎么分？ | [核心结论](#核心结论)、[Target-selection mechanisms](#target-selection-mechanisms) |
| C500/C550/C600/C600U 对应哪个 xcore 镜像与宏值？ | [Product-to-target mapping](#product-to-target-mapping)、[`__MACA_ARCH__` values seen in code](#__maca_arch__-values-seen-in-code) |
| compute capability 8.0 与 SM 8.0、`-arch=sm_80` 怎么区别？ | [Compute capability is not SM 8.0](#compute-capability-is-not-sm-80)、[`-arch=sm_80` versus `--offload-arch`](#-archsm_80-versus---offload-arch) |
| C600-U 的设备名、四 target 构建、AP 报告证据与冲突？ | [C600-U 软件证据与 AP 报告口径](#c600-u-软件证据与-ap-报告口径)、[Open questions](#open-questions)、[Conflict table](#conflict-table) |
| 消费者/vendored 树的编译门控与未消解问题？ | [Vendored-tree compiler gates (consumer snapshots)](#vendored-tree-compiler-gates-consumer-snapshots) |
| C500/C550 差异、约束与 SDK/编译器要求？ | [C500/C550 Differences](#c500c550-differences)、[Compiler and SDK Requirements](#compiler-and-sdk-requirements)、[Memory/Execution Constraints](#memoryexecution-constraints) |
| 证据等级、反例与源仓补充？ | [证据与验证边界](#证据与验证边界)、[适用条件与反例](#适用条件与反例)、[源仓补充](#源仓补充) |

## C600-U 软件证据与 AP 报告口径

以下全部来自固定公开来源 mcoplib@39511c53（快照 `hardware-mcoplib-39511c53`）与旧 Wiki 固定快照；它们是**软件/文档证据**，不是 C600-U 主机测量，也不把 C600 与 C600-U 按名称视为等价。

| 证据主题 | 固定 locator | 事实 | 能证明 / 不能证明 |
|---|---|---|---|
| 软件设备名门控 | `op/moe_init_routing_v4.cu:155-162`（`:159` 为 `props->warpSize == 64 && strcmp(props->name, "MetaX C600-U") == 0` 比较行；`:1857-1871` 的 `Float4_e2m1fn_x2` 的 `fp4_rows2`、BF16 `bf16_tokens2`；`:1892-1898` 的 mode 3/9/5 `mx_subgroups`/`fp8_warp_groups` 仅检查 device name） | mcoplib 软件分派期待运行时设备名精确为 `MetaX C600-U`；“MetaX C600-U”不是平台枚举或编译 target 字符串 | 证明消费者代码门控的设备名与 warpSize 条件；不证明 ISA/容量/性能；也不能证明其他仓库使用同一字符串 |
| 构建 target 集合 | `CMakeLists.txt:307`（`target_compile_options(_C ... --offload-arch=xcore1000 --offload-arch=xcore1008 --offload-arch=xcore1500 --offload-arch=xcore1600)`；同类列表还出现在 `:394,435,523,605,634`） | 单个 mcoplib 构建目标同时发射 4 个 xcore 设备镜像 | 证明构建系统覆盖四个设备镜像；不建立 C600-U 与其中某一个镜像的一一映射 |
| arch 宏与 registry 冲突 | `op/scale_dynamic_quant.cu:67-87`（注释 “arch 1600 = C600-U”，`#if defined(__MACA_ARCH__) && (__MACA_ARCH__ >= 1600) && (__MACA_ARCH__ < 1700)` 下调用 `__builtin_mxc_cvt_pk4_f32tof8`）；`Skills/.../c600-optimization-guide.md:1019`（“C600 是 `__MACA_ARCH__==1600`”）；旧 Wiki `wiki/hardware/compiler-targets.md` 记录 registry 写 c600u→xcore1500 | 源码注释/指南指向 1600 区间（C600-U/C600），注册表仍写 xcore1500；C600 在旧 Wiki 映射 xcore1500/1500 | 证明冲突真实存在且未消解；不能写死 xcore1500 或 xcore1600；不得据此认定 C550 或 C600=C600-U |
| AP 报告口径（同一份 C600-U CUDA 指南内部也冲突） | `Skills/.../c600-optimization-guide.md:32`（“物理 **32 个 AP**，但设备 multiProcessorCount **报 28**”）；`:467`（“AP（≈SM）物理 64，设备报 mpc=28”）；`Skills/.../c600u_triton_kernel_optimize.md:65`（“计算单元 64 AP，每 AP 4 PEU、8 warp/PEU，≤2048 thread/AP”） | 文档对 C600-U 物理 AP 数给出 32 与 64 两种说法，设备 `mpc` 在两处指南均写 28（grid 按实测 mpc 走）；Triton 指南写 64 AP | 说明 C600-U 的 AP 报告口径不可直接与 C500 104 AP 对比；文档均为 source-reported，未在 C600-U 主机验证；不能把 32/64/28 任一数字当已核定硬件属性 |
| C600-U 资源/指南值（仅软件指南口径） | `c600-optimization-guide.md:26,32-48,465-477`；`c600u_triton_kernel_optimize.md:61-78` | 只支持 sm_80 及以下；warp 64、shuffle 硬件子组 16 lane；shared 128 KB/AP（Triton 写 128 KB/SM）、L1 32 KB、L2 2 MB、寄存器 64K 32-bit/AP 且单线程最大 255；CUDA 指南写 HBM datasheet 3.4-4.0 TB/s 为双 die、单 die 墙 ~1.3-1.4 TB/s，Triton 指南给单 die ~1.3-1.5 TB/s 与实测 ~1474 GB/s 只读 | 只能作为 C600-U 软件指南/案例上下文；与 C500/C550 的 64 KiB shared、131072×32-bit 寄存器、8 MiB L2、104 AP 明显不同；不得外推到 C550，也未经本仓 C600-U 复测 |
| 编译兼容标签 | `c600-optimization-guide.md:420-429`（cu-bridge env）、`:436`（`cucc -std=c++17 -arch=sm_80 -O3 ...`） | C600-U 指南使用 cu-bridge 环境与 `-arch=sm_80` | 与旧 Wiki 的“sm_80 是 CUDA 兼容级别，不是设备镜像”一致；不是 `--offload-arch` 或 xcore target 证据 |

- 相关独立卡：[hardware-c600u（sglang 侧材料边界与代码门控）](../../../inference/sglang/guides/hardware-c600u.md)、[c600u-software-evidence](c600u-software-evidence.md)、[metax-hardware-model-lookup](metax-hardware-model-lookup.md)。C550/C500 请按 [c500](c500.md) / [c550](c550.md) 与 [maca-execution-model](maca-execution-model.md) 阅读，不要使用 C600-U 数值。

## 适用条件与反例

- 不要把 torch 的 `major/minor=8.0` 直接提供给 MACA arch switch；需查询目标设备属性或使用已构建的 xcore 镜像。
- C550 没有单独 offload target；C550 代码按 xcore1000 构建只是 family-inherited，需在 C550 目标确认。
- C600U 的 target 存在未解决冲突（xcore1500 vs xcore1600）；在冲突消解和 C600U 编译/运行验证前不得写死 xcore1500 或 xcore1600。
- 单个 `__MACA_ARCH__` 预处理分支不能替代 offload target；多架构构建需配合 ARCH_SWITCH 或分文件目标。

## 契约与变体核对

- 本卡无 contracts/variants 条目；接口/版本范围见核心结论与证据边界，历史行级引用见下方固定旧 Wiki 技术参考。

## 证据与验证边界

- 旧 Wiki 固定文档 `wiki/hardware/compiler-targets.md` 与 `sources/docs/metax-mxmaca-language-compiler.md`、`mcoplib-build-summary.md`、`metax-public-release-notes.md` 记录产品-目标映射与构建证据；映射无官方表，多为 source-reported。
- C500 运行时 compute capability 8.0 来自 `sources/experiments/exp-c500-device-query.md`；SDK 3.8.2.6 的 mxcc/版本来自 `sources/sdk/3.8.2.6/environment.md`。
- mcoplib `CMakeLists.txt` 的四目标与 `__MACA_ARCH__ == 1000/1500/1600` 用例在旧 Wiki 文档中有行级引用；本卡未重新编译或探测设备属性。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/hardware/compiler-targets.md#L1-L390)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：C600U 的 offload target（xcore1500 vs xcore1600）冲突未消解，无 C600U 主机验证；C550 无独立 offload target、无 C550 主机验证；本卡未在本仓重新执行 mxcc 预处理/编译探针；`__MACA_ARCH__` 与产品映射多为旧 Wiki source-reported；`mcGetCurrentDeviceProperties().major/minor` 的确切值未在旧运行时查询中记录，需目标机验证。

## 详细技术参考（固定旧 Wiki 快照）

## Overview

"Which chip am I compiling for?" has four separate answers in MACA:

| Axis | Example | What it controls |
|---|---|---|
| SDK / compiler release | MACA 3.8.2.6, mxcc 1.0.0 (890c70f3aa) | available language features and builtins |
| Offload device image | `--offload-arch=xcore1000` | which device code image is emitted |
| Preprocessor architecture | `__MACA_ARCH__ == 1000` | which `#if` branch is compiled |
| Runtime device properties | 104 AP, wave 64, compute capability 8.0 | dispatch and occupancy at run time |

These axes are related but not interchangeable. In particular, compute capability
`8.0` is a MACA compatibility number, not the `xcore1000` target and not NVIDIA SM 8.0.

## Hardware Model

### Product-to-target mapping

No vendor table maps product names to `--offload-arch` strings. The table below is
reconstructed from consumer build files and code comments; every row is
source-reported unless marked otherwise.

| Product | `--offload-arch` | `__MACA_ARCH__` | Evidence | Status |
|---|---|---|---|---|
| C500 | `xcore1000` | 1000 | FlashMLA `enum Arch { xcore1000 = 1000, xcore1500 = 1500 }`; mcoplib comments call 1000/1008 the C500 device branch; build files compile xcore1000 kernels for C500 projects | source-reported, strongly corroborated |
| C500 alternate image | `xcore1008` | 1008 | mcoplib `op/chunk_gated_delta_rule_fwd_h_native.cu:44-50` and `op/mhc_pre_big_fuse_kernel.cuh:345-348` say xcore1000/xcore1008 are both C500 | source-reported |
| C600 | `xcore1500` | 1500 | mcoplib CV CMake maps `BUILD_MACA_PLATFORM=C600` to `--offload-arch=xcore1500`; FlashMLA/flashattn compile xcore1500 kernels and their READMEs claim C500/C600 | source-reported; no C600 runtime on this host |
| C600-U | `xcore1500` (registry) or `xcore1600` (mcoplib build) | 1600 per mcoplib comment | `data/chip-capabilities.yaml` says xcore1500 for c600u; `mcoplib/op/scale_dynamic_quant.cu:67-79` says "arch 1600 = C600-U"; mcoplib CMake emits xcore1600 | **conflict**, unresolved |
| C550 | `xcore1000` (family-inherited) | 1000 (xcore1000) | C500/C550 both use xcore1000; no separate C550 offload-arch target appears in FlashMLA, flashattn, mcTlass or mcoplib build files. flashattn's `tuning_table_mxc550.cpp`/`Platform.MXC550` is a C550-named codegen artifact; it does not establish an offload target. | family-inherited; tuning table source-reported |
| `xcore1089`, `xcore1501` | none | none | Appear only in stale README/CLAUDE text; no CMake or setup target uses them | refuted as build targets |

### `__MACA_ARCH__` values seen in code

| Value | Meaning | Evidence | Status |
|---|---|---|---|
| 1000 | C500 / xcore1000 | FlashMLA `Arch` enum; mcoplib xcore1000 branch; consumer `#if __MACA_ARCH__ == 1000` | source-reported |
| 1008 | C500 alternate device image | mcoplib comment "Both xcore1000 and xcore1008 belong to the C500 device branch" | source-reported |
| 1500 | xcore1500 / C600 | FlashMLA/flashattn `#if __MACA_ARCH__ == 1500`; mcoplib CV CMake C600 -> xcore1500 | source-reported |
| 1600 | C600-U per mcoplib comment | `mcoplib/op/scale_dynamic_quant.cu:67-79`; `doc-mcoplib-c600-optimization-guide` L1019 | source-reported, conflicts with C600U -> xcore1500 |
| 800 | not a device image | Would be `major*100+minor` for a torch compute-capability 8.0 reading | do not use as a target |

### Compute capability is not SM 8.0

The runtime device query reports compute capability `8.0` for C500
(`exp-c500-device-query`). The MCTlass public headers still define NVIDIA-derived
`Sm50`..`Sm86` tags with `kMinComputeCapability` values
(`mcTlass/include/mctlass/arch/arch.h:67-90`), and `Sm80` means 80 in that table.
These are **template policy tags**, not MACA chip IDs.

FlashMLA does not dispatch on `Sm80`. It reads MACA device properties and computes
`arch = major * 100 + minor` (`FlashMLA/csrc/flash_api/flash_api.cpp:115,292,368`) before
`ARCH_SWITCH` selects `Arch::xcore1000` (1000) or `Arch::xcore1500` (1500). The code
therefore expects the MACA property call to yield 1000/1500, while torch reports the
CUDA-compatibility number 8.0. The two APIs expose different version axes; do not
feed torch's `major/minor` into a MACA arch switch. The exact population of
`mcGetCurrentDeviceProperties().major/minor` is not recorded by the runtime query and
must be checked on the target.

## Supported Instructions/APIs

### Target-selection mechanisms

| Mechanism | Example | Notes |
|---|---|---|
| Offload arch | `--offload-arch=xcore1000` | Emits a device image per target. mcoplib emits all four: xcore1000, xcore1008, xcore1500, xcore1600 (`CMakeLists.txt:307`). |
| Per-file target | `_xcore1000.cu` compiled with `--offload-arch=xcore1000`, `_xcore1500.cu` with `--offload-arch=xcore1500` | FlashMLA setup.py Ninja rules; flashattn static xcore kernel targets |
| Preprocessor guard | `#if defined(__MACA_ARCH__) && (__MACA_ARCH__ == 1000)` | Selects code inside a translation unit; not a replacement for the offload target |
| Project switch | `FLASHATTN_BUILD_PROJECTS` = C500 or C600 | Consumer build front-end; maps to xcore1000/xcore1500 in those repos |
| CUDA compatibility level | `-arch=sm_80` | Accepted by the cu-bridge; not the same axis as `--offload-arch=xcore1000` |

Build flag snippet from mcoplib `CMakeLists.txt:307` (exact device-image list):

```bash
--offload-arch=xcore1000 --offload-arch=xcore1008 \
--offload-arch=xcore1500 --offload-arch=xcore1600
```

Guard snippet used by consumer kernels:

```cpp
#if defined(__MACA_ARCH__) && (__MACA_ARCH__ == 1000)
    // xcore1000 device image: C500 (source-reported mapping)
#elif defined(__MACA_ARCH__) && (__MACA_ARCH__ == 1500)
    // xcore1500 device image: C600 per consumer build mapping (source-reported)
    // C500/C550 use xcore1000, not this branch.
#elif defined(__MACA_ARCH__) && (__MACA_ARCH__ == 1600)
    // C600-U per mcoplib comment; conflicts with the xcore1500 C600U registry entry
#endif
```

### `-arch=sm_80` versus `--offload-arch`

| Observation | Source | Interpretation |
|---|---|---|
| C500 guide compiles with `cucc -std=c++17 -arch=sm_80 -O3 ...` | `doc-mcoplib-c500-optimization-guide`, L520 | CUDA-compatibility level accepted by the bridge; not the MACA device image |
| mcoplib builds with `--offload-arch=xcore1000/xcore1008/xcore1500/xcore1600` | `mcoplib/CMakeLists.txt:307` | Actual MACA device images |
| FlashMLA and flashattn also emit `-gencode arch=compute_80,code=sm_80` and `compute_90/sm_90` | consumer `setup.py`/`CMakeLists.txt` | cu-bridge compatibility; not a second MACA device path |
| flashattn's `kernel_traits_sm90.h` includes an unavailable `cutlass/cutlass.h` | Pin `8f27984`; `flashattn/csrc/flash_attn/flash_kernel/kernel_traits/kernel_traits_sm90.h:9-11` (the `repo-flashattn-kernel-traits` source page points at `kernel_traits.h`, not this file) | NVIDIA path, not used by xcore kernels |

An agent must not conclude "C500 = sm_80" from `-arch=sm_80`, and must not conclude
"the build has an SM90 path" from `-gencode sm_90` emitted for bridge compatibility.

## Vendored-tree compiler gates (consumer snapshots)

FlashMLA and flashattn each vendor a `csrc/mctlass` copy that includes the
`cute/` layer. The gate locators below are consumer-tree lines; the SDK copy
is compared separately and no SDK line numbers are substituted. These gates
are the code-level counterpart of the `-gencode sm_90` caveat above: bridge
gencode and a vendored SM90 header do not mean an enabled gate.

| Tree label | Pin | Vendored root |
|---|---|---|
| FlashMLA | `b246af19465084b1a97d4de480c3ea0c1b356e4c` (2026-07-06) | `csrc/mctlass/include/`; 71-file `cute/` tree |
| flashattn | repo `8f279843ce18cb5c1c9e695267e28060d0b6273c` (2026-05-20); `csrc/mctlass` content `b04811c0e4c50d54044716accebe35f2a10fdbf5` (ancestor of HEAD) | `csrc/mctlass/include/`; 71-file `cute/` tree |

Except for the compile probe below, findings are header reads at those pins;
each cited file was re-opened for this page. "Verified" means the cited line or
probe output was read, not that the gate was executed on a device.

**Compile-probe baseline (mxcc 1.0.0 only).** A compile-only probe (no device
run) used mxcc 1.0.0 (`890c70f3aa`), C++17, with include roots set to the
McFlashInfer `3rdparty/mcTlass` vendor tree (pin
`4d23f89fab846c48f40dc096a90fcb2b3ea3e006`) plus `SDK-3.8.2.6/compiler/include`.
In xcore1000 device mode the compiler defines `__MACA_ARCH__` only. Host-only
mode defines none of `__MACA_ARCH__`, `__CUDA_ARCH__` or
`__CUDACC_VER_MAJOR__`; neither mode defines the last two. Do not generalize
this result to other mxcc versions.

**SDK baseline.** `SDK-3.8.2.6/include/cute` (the installed MACA 3.8.2.6 tree)
carries the same 71 relative paths. It is byte-identical to the FlashMLA copy
for 60/71 paths and to the flashattn and McFlashInfer copies for 62/71. In
particular `arch/copy_sm90.hpp`, `arch/cluster_sm90.hpp`, `arch/mma_sm90.hpp`
and `atom/copy_atom.hpp` are byte-identical to the SDK headers, so the
dead-SM90 gate findings are not consumer-only. The consumer-only pieces in
the facts below are the
`CUTE_MACA_XCORE1000_ENABLED`/`CUTE_MACA_XCORE1500_ENABLED` macros in
`config.hpp` and `mctlass/arch/barrier.h` (absent from
`SDK-3.8.2.6/include/mctlass/arch/`); the SM90 kernel/builder and depthwise
files cited in points 4 and 6 are likewise absent from the SDK tree. Consumer
`config.hpp` also drops the SDK's `_NVHPC_CUDA` arms. `path:line` locators
throughout this section are the consumer-tree lines; do not substitute SDK
line numbers.

1. **XCORE macros — verified.** FlashMLA defines
   `CUTE_MACA_XCORE1000_ENABLED` only when `__MACA_ARCH__ == 1000` and
   `CUTE_MACA_XCORE1500_ENABLED` only when `__MACA_ARCH__ == 1500`
   (`FlashMLA csrc/mctlass/include/cute/config.hpp:60-66`). flashattn defines
   the 1000 macro the same way but widens XCORE1500 to
   `__MACA_ARCH__ == 1500 || __MACA_ARCH__ == 1600`
   (`flashattn csrc/mctlass/include/cute/config.hpp:60-66`; the 1600 arm is
   line 64). No C550-specific macro exists in either cute tree: neither
   71-file tree contains the token `550` at all. `XCORE1500` is a macro name
   here, not evidence that `__MACA_ARCH__ == 1600` is an xcore1500 device
   image.

2. **`MACA_ARCH_LDS_TRANS_ENABLED` — verified cross-tree difference.**
   FlashMLA enables it only for `__MACA_ARCH__ == 1500`
   (`FlashMLA csrc/mctlass/include/cute/arch/copy_sm80.hpp:41-43`);
   flashattn enables it for `1500 || 1600`
   (`flashattn csrc/mctlass/include/cute/arch/copy_sm80.hpp:43-45`). This is
   the same 1600 arm as the config macro: one cross-tree difference, two
   headers.

3. **Dead SM90 gates and their fallbacks — verified.** In both trees the
   SM90 enable macros are commented out or forced off: STSM/TMA
   (`cute/arch/copy_sm90.hpp:38-41`), cluster and elect-one
   (`cute/arch/cluster_sm90.hpp:36-43`), SM90 MMA
   (`cute/arch/mma_sm90.hpp:39-41`), and the TMA copy-atom traits behind
   `#if 0` (`cute/atom/copy_atom.hpp:696-705`). STSM/TMA and SM90 MMA call
   sites fall back to `CUTE_RUNTIME_ASSERT`, which on MACA is
   `assert(0 && x);__brkpt()` (`cute/config.hpp:130-134`; the macro is two
   statements, so under `NDEBUG` `__brkpt()` still fires). The cluster
   fallbacks are mixed: `cluster_arrive_relaxed()`, `cluster_arrive()`,
   `cluster_wait()` and `cluster_sync()` call `CUTE_RUNTIME_ASSERT` outside
   the gate (`cute/arch/cluster_sm90.hpp:52,61,70,80`), so they trap on MACA.
   The remaining fallbacks do not trap: `cluster_grid_dims()` -> `gridDim`,
   `cluster_id_in_grid()` -> `blockIdx`, `block_id_in_cluster()` -> `{0,0,0}`,
   `cluster_shape()` -> `{1,1,1}`, `elect_one_sync()` ->
   `(threadIdx.x % 64) == 0`, `elect_one_leader_sync()` -> `{same, 0}`, and
   `store_shared_remote()` is a no-op
   (`:93-95,112-114,131-133,145-147,193-194,223-224,233-241`; this header is
   byte-identical in both trees). A separate case is `cp_async_fence()` /
   `cp_async_wait<N>()`: their bodies
   are guarded only by the never-defined `CUTE_ARCH_CP_ASYNC_SM80_ENABLED`, so
   they are silent no-ops
   (`FlashMLA csrc/mctlass/include/cute/arch/copy_sm80.hpp:146-171`;
   `flashattn csrc/mctlass/include/cute/arch/copy_sm80.hpp:163-193`). A
   consumer reaching STSM/TMA traps via `__brkpt()`; one reaching fence/wait
   gets neither synchronization nor a diagnostic.

4. **Four SM90 TMA kernels gate on `__MACA_ARCH_FEAT_SM90_ALL` — verified
   code, compiler support open.** Each FlashMLA kernel body starts with
   `#if !defined(__MACA_ARCH_FEAT_SM90_ALL)` and rejects only a TiledMma atom
   with `size<0>(AtomShape_MNK) == 64` (print + return; other atom shapes
   continue):
   `mctlass/gemm/kernel/sm90_gemm_tma.hpp:226-231`,
   `sm90_gemm_tma_warpspecialized.hpp:234-239`,
   `sm90_gemm_tma_warpspecialized_cooperative.hpp:254-259`,
   `sm90_gemm_tma_warpspecialized_pingpong.hpp:262-267` (all under
   `FlashMLA csrc/mctlass/include/`). The FlashMLA tree contains no `#define`
   of that macro (four uses only) and no `#include` naming any of the four
   kernel files: `mctlass/gemm/kernel/gemm_universal.hpp:68` includes only
   `sm70_gemm.hpp`. flashattn still carries the four includes but comments
   them out with `// TODO(qili)`
   (`flashattn csrc/mctlass/include/mctlass/gemm/kernel/gemm_universal.hpp:69-73`).
   Whether mxcc predefines `__MACA_ARCH_FEAT_SM90_ALL` is open — the probe
   above did not test it. Do not claim these kernels execute on MACA.

5. **mctlass cluster/mbarrier gate — verified header; off under the probed
   compiler.** `mctlass/arch/barrier.h` is byte-identical in both trees. It
   enables `NamedBarrier` `bar.sync`/`bar.arrive` and the `ClusterBarrier`
   cluster/mbarrier PTX (`mapa.shared::cluster`, `mbarrier.arrive`,
   `mbarrier.ival`) only under
   `#if defined(__CUDA_ARCH__) && __CUDA_ARCH__ >= 900 && (__CUDACC_VER_MAJOR__ >= 12)`
   (`barrier.h:45-49`; bodies at `:86-99` and `:251-297`). For mxcc 1.0.0 the
   probe shows this condition is false in xcore1000 device mode (neither
   `__CUDA_ARCH__` nor `__CUDACC_VER_MAJOR__` is defined), so the bodies are
   empty; the `#elif defined(__CUDA_ARCH__)` `brkpt` arm is not taken either.
   The header has no MACA branch; nothing in it provides an SM90
   cluster/mbarrier pipeline on MACA. Do not read the vendored CUTLASS-style
   cluster code as MACA SM90 support.

6. **mxcc-predefine consequences — verified compile probe (mxcc 1.0.0
   only).** With `__CUDACC_VER_MAJOR__` undefined, the vendored SM90 gemm
   collective builder compiles out: `MCTLASS_SM90_COLLECTIVE_BUILDER_SUPPORTED`
   is defined only under `#if (__CUDACC_VER_MAJOR__ >= 12)`
   (`mctlass/gemm/collective/builders/sm90_gmma_builder.inl:40-41`), so an
   instantiated builder specialization fails the
   `static_assert(dependent_false<ElementA> == 0, "Unsupported Toolkit for SM90 Collective Builder")`
   (`:435-437`; also `:529-531`, `:623-625`, `:708-710`, `:793-795`).
   Include wiring does not disable it:
   `mctlass/gemm/collective/collective_builder.hpp:81` actively includes
   `builders/sm90_gmma_builder.inl` in all three vendor trees, and
   McFlashInfer's `include/flashinfer/cutlass_utils.cuh:25` includes that
   gemm builder directly (I2a2 records the TU failing for unrelated missing
   headers, so no successful build follows). The commented builder include is
   the epilogue one: `mctlass/epilogue/collective/collective_builder.hpp:76`
   comments `builders/sm90_builder.inl`, which would otherwise route to the
   gemm builder via `builders/sm90_builder.inl:39`. With `__CUDA_ARCH__`
   undefined, any
   `__CUDA_ARCH__`-gated fast path is dead as well; for example
   `mctlass/conv/thread/depthwise_mma.h:120` selects an `__hfma2` half2 path
   only under `__CUDA_ARCH__ >= 600`, so MACA takes the scalar loop at
   `:131-134` (silent fallback; the audit found no consumer repo using this
   conv path). Both files are byte-identical across the McFlashInfer,
   FlashMLA and flashattn vendor trees. This does not settle
   `__MACA_ARCH_FEAT_SM90_ALL`, which the probe did not test.

### Open questions

- **1600 arm: removed or never validated?** FlashMLA `b246af19` (2026-07-06)
  is the newer tree, yet it narrows both gates to 1500; flashattn content
  `b04811c` (2026-05-20) keeps the 1600 arm. The audit cannot determine
  whether 1600 support was deliberately removed or never validated. The 1600
  arm is **not** C550 coverage: C550 is `xcore1000`/`__MACA_ARCH__ == 1000`
  in the mapping above, while 1600 is C600-U per the mcoplib comment (itself
  unresolved against xcore1500). Do not use either cute gate to claim C550 or
  C600-U support.
- **`__MACA_ARCH_FEAT_SM90_ALL`:** is it a compiler-predefined macro in mxcc?
  The 1.0.0 probe did not test it (it reported only `__MACA_ARCH__`,
  `__CUDA_ARCH__` and `__CUDACC_VER_MAJOR__`). Needs a predefine dump or build
  record; until then the four kernels are header-level print-and-return
  stubs.
- **`__CUDA_ARCH__` / `__CUDACC_VER_MAJOR__` under other mxcc versions:** the
  1.0.0 probe shows neither is defined, so the barrier gate and every
  `__CUDA_ARCH__` fast path are off there. Other versions were not probed.
  Even if a compiler supplied values satisfying the gate, the bodies are
  NVIDIA PTX; backend acceptance is unverified.

These gates refine code reachability only; the device-image mapping and
C500/C550 rows above are unchanged.

## Memory/Execution Constraints

| Constraint | Consequence | Evidence |
|---|---|---|
| Compute capability 8.0 | Compatibility level only; do not assume NVIDIA SM80 features such as `cvt.rn.bf16.f32` or `cp.async` group semantics | `exp-c500-device-query`; `doc-metax-gemm-optimization` |
| `Sm80` ArchTag | Selects a template policy, not a chip; `kMinComputeCapability = 80` is a CUDA number | `mcTlass/include/mctlass/arch/arch.h:82-86` |
| `__MACA_ARCH__` 1000 | C500 device branch; 1008 is also C500 | mcoplib comments; FlashMLA `Arch` enum |
| `__MACA_ARCH__` 1500 | xcore1500/C600 source-reported; not C550 | mcoplib CV CMake; FlashMLA/flashattn guards |
| `__MACA_ARCH__` 1600 | C600-U per mcoplib; unresolved against xcore1500 | mcoplib code and C600 guide |
| C550 | `xcore1000` family-inherited (same XCORE 1.0); no C550-specific target string found | family-inherited; confirm with a C550 build |

### Conflict table

| Topic | Claim A | Claim B | Assessment |
|---|---|---|---|
| C600-U target | `xcore1500` / `__MACA_ARCH__` 1500 (chip-capabilities registry, source-reported) | `__MACA_ARCH__ == 1600` = C600-U (mcoplib comment and C600 guide); mcoplib emits xcore1600 | Likely two product variants or an unmerged mapping, not a transcription error. Unresolved; do not use either for C550. |
| Stale target strings | `xcore1089`, `xcore1501` in README/CLAUDE text | Build files emit xcore1000, xcore1008, xcore1500, xcore1600 | No build target uses 1089/1501. Treat as stale documentation. |
| Runtime arch source | torch compute capability 8.0 | FlashMLA computes `major*100+minor` and expects 1000/1500 | Different APIs/axes. Verify `mcGetCurrentDeviceProperties()` on target; never reuse torch's 8.0 as an arch switch. |
| CUDA level vs device image | `-arch=sm_80` in the C500 guide | `--offload-arch=xcore1000` in mcoplib | Both appear in real builds but control different things. xcore1000 is the MACA image. |

## C500/C550 Differences

| Property | C500 | C550 | Rule |
|---|---|---|---|
| Device image | `xcore1000`; alternate `xcore1008` | `xcore1000` (family-inherited) | Starting target for C550; confirm with a C550 build. |
| `__MACA_ARCH__` | 1000 (1008 alternate) | 1000 (xcore1000) | No C550-specific branch exists in collected code; xcore1500/1600 are C600/C600U. |
| Compute capability | 8.0, runtime-verified | 8.0 (family-inherited) | Confirm with a C550 device query. |
| Verified compiler stack | MACA 3.8.2.6, mxcc 1.0.0, KMD 2.15.9 | not present on host | C550 must be verified separately. |
| API support strings | mcoplib manual lists C500/C550 | manual lists C550 | API-level claim only; not a compile-target fact. |

## Compiler and SDK Requirements

| Item | Verified value | Evidence |
|---|---|---|
| MACA SDK | 3.8.2.6 | `sdk-maca-3-8-2-6`; `exp-c500-device-query` |
| Compiler | mxcc 1.0.0 (890c70f3aa) | same |
| Driver / KMD | 2.15.9 | same |
| Torch | 2.10.0+metax3.8.2.2 | same |
| MCTlassEx package | 0.1.1+metax3.8.2.2torch2.10 | `sdk-maca-3-8-2-6` |
| TileLang | 0.1.9+maca | `sdk-maca-3-8-2-6` |
| Triton | 3.6.0+metax3.8.2.2 | `sdk-maca-3-8-2-6` |
| Public release notes | 3.10.x exists publicly | `doc-metax-public-release-notes`; not evidence for the local 3.8.2.6 install |

Tool names are related but not synonyms:

- `mxcc` is the MACA compiler driver reported by `mxcc --version`.
- `cucc` is the CUDA-bridge driver used by many consumer builds; its version is not
  recorded in the SDK page.
- `mxgpu_llvm` is a toolchain path/backend (`$MACA_PATH/mxgpu_llvm`), not a driver version.

Verification commands before trusting a target claim:

```bash
mxcc --version        # mxcc version 1.0.0 (890c70f3aa) on the verified host
mx-smi --show-version # driver/KMD and device names
```

## Evidence

| Source ID | Exact path or locator | Supports |
|---|---|---|
| `exp-c500-device-query` | `sources/experiments/exp-c500-device-query.md`, results table | compute capability 8.0, MACA 3.8.2.6, mxcc 1.0.0, KMD 2.15.9, torch 2.10.0+metax3.8.2.2 |
| `sdk-maca-3-8-2-6` | `sources/sdk/3.8.2.6/environment.md`; `sources/sdk/3.8.2.6/header-manifest.sha256` | SDK/compiler/driver/torch/mctlassEx/TileLang/Triton versions |
| `doc-metax-mxmaca-language-compiler` | `old-source:metax_agent4kernel/metax_kernelopt_wiki/wiki/arch/mxmaca-language-compiler.md` | `mxcc` flow, `__MACA_ARCH__`, CUDA-compatible language model, limited PTX/NVRTC |
| `doc-mcoplib-build-summary` | `sources/docs/mcoplib-build-summary.md`; `mcoplib/CMakeLists.txt:307` | `--offload-arch` device-image list and build flags |
| `doc-mcoplib-c500-optimization-guide` | `mcoplib-39511c53/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:520` | `-arch=sm_80` compile line, CUDA-compatibility axis |
| `doc-metax-public-release-notes` | `sources/docs/metax-public-release-notes.md` | public 3.10.x releases are not the local 3.8.2.6 install |
| `repo-flashmla-kernel-traits` | `sources/repos/flashmla/kernel-traits.md`; `old-source:FlashMLA-b246af19/csrc/utils/arch.h`; `FlashMLA/csrc/flash_api/flash_api.cpp:115,292,368`; `FlashMLA/setup.py` | `Arch::xcore1000 = 1000`, `xcore1500 = 1500`, runtime `major*100+minor`, per-file xcore build rules and bridge gencode |
| `repo-flashattn-kernel-traits` | `sources/repos/flashattn/kernel-traits.md`; `flashattn/CMakeLists.txt`; `flashattn/setup.py` | `__MACA_ARCH__ == 1000/1500` guards; xcore static targets; bridge gencode; Sm90 header is NVIDIA-only |
| `repo-mctlass-readme-mx` | `sources/repos/mctlass/README_MX.md`; `public-mcTlass-3d125cdd/include/mctlass/arch/arch.h:67-90` | Sm50..Sm86 ArchTags and kMinComputeCapability values |
| `repo-flashmla-readme` | `sources/repos/flashmla/README.md` | FlashMLA README claims C500/C600 chips |
| `doc-metax-c550-profile` | `sources/docs/metax-c550-profile.md`, "计算约束" | C550 compile target not listed; verify on site |
| `doc-mcoplib-operator-manual` | `sources/docs/mcoplib-operator-manual.md` | API-level C500/C550 support strings, not target evidence |
| Build/code locators, not source pages | `mcoplib-39511c53/op/cv/CMakeLists.txt:51-54` (C600 -> xcore1500); `mcoplib/op/chunk_gated_delta_rule_fwd_h_native.cu:44-50` (1000/1008 = C500); `mcoplib/op/scale_dynamic_quant.cu:67-85` (1600 = C600-U); `mcoplib/op/mhc_pre_big_fuse_kernel.cuh:345-348` (C500 images); `mcoplib/README.md:70` and `mcoplib/CLAUDE.md:55` (stale xcore1089/xcore1501 text); `mcoplib/CMakeLists.txt:307` (actual offload-arch list) | product-to-target reconstruction, stale-target refutation, conflicts |
| Vendored consumer trees (deep3 F5/A5/F2/I2a2) | FlashMLA `csrc/mctlass/include/` @ `b246af19`; flashattn `csrc/mctlass/include/` @ `8f27984` (content `b04811c`); per-claim `path:line` in "Vendored-tree compiler gates" | XCORE gate differences, SM90 stub fallbacks, mctlass barrier gate |
| Compile probe (local mxcc 1.0.0, 2026-12-03) | `mxcc -x maca` probes against the installed SDK; raw log not retained | mxcc 1.0.0 `xcore1000` device mode defines only `__MACA_ARCH__`; SM90 builder static_assert; depthwise half2 scalar fallback |

## Related Techniques

Target selection is a prerequisite for cross-compilation,
architecture-specific kernel dispatch, and build-flag audits. Related technique pages:
`technique-software-pipeline`, `technique-async-copy-maca`,
`technique-double-buffering`, and `technique-occupancy-tuning`. The main rule for
agents is to keep the four axes separate and to verify the actual device property
call on the target rather than inferring from compute capability or an ArchTag.

## Related Kernels

Target guards appear in these kernel pages:

- FlashMLA xcore1000/xcore1500 dense, sparse and split-KV MLA kernels
  (`repo-flashmla-kernel-traits`).
- flashattn xcore1000/xcore1500 forward, split-KV and backward kernels
  (`repo-flashattn-kernel-traits`).
- mcoplib per-architecture kernels and C500-image compaction
  (`doc-mcoplib-build-summary`; mcoplib code locators above).

## 相关卡与参考

- [hw-c500](c500.md)
- [hw-c550](c550.md)
- [hw-maca-execution-model](maca-execution-model.md)
- [hw-memory-hierarchy](memory-hierarchy.md)
- [hw-matrix-compute](matrix-compute.md)
- [hw-c500-gemm-hardware-envelope](c500-gemm-hardware-envelope.md)
- [hw-c600u-software-evidence](c600u-software-evidence.md)
- [hw-metax-hardware-model-lookup](metax-hardware-model-lookup.md)
- 旧 Wiki 固定来源：`wiki/hardware/compiler-targets.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, metax, xcore, xcore-1000, xcore-1500, hardware, build, codegen, version, sdk-header, limitations。

## 源仓补充

需要查源仓可证的 SKU 键归一化、`kernel_build.py` 默认 `--cucc-targets xcore1000,xcore1500` 与 `cudaDeviceQuery.h` 注释时，跳到 [metax-sku-target-and-threshold-differences](metax-sku-target-and-threshold-differences.md)、[metax-hardware-overview-and-support-matrix](metax-hardware-overview-and-support-matrix.md) 与 [hardware-conflict-register-and-verification-plan](hardware-conflict-register-and-verification-plan.md)。本卡保留公开来源结论；不由源仓补造 `__MACA_ARCH__` 或 C600-U target。
