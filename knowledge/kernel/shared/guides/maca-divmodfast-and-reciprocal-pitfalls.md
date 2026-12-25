---
type: Guide
title: MACA DivModFast 与倒数近似陷阱：rcpf 精度反例、源内口径冲突与 PPL 线索
description: MetaX/MACA 专属部分：__builtin_mxc_rcpf 精度反例（110*rcpf(55)=1 而非 2）、DivModFast 精确整型对照、源仓“3 指令”与“~5 指令”口径冲突，以及 PPL 算子页的 DivModFast 线索位置与反例；通用算法、Host 预计算与逐算子片段见互链通用卡 divmodfast。
tags:
- task.optimization
- task.lookup
- topic.performance
- topic.operators
- task.implementation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: kopt-int-division
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L94-L106
- key: kopt-divmodfast-impl
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L386-L428
- key: summary-divmodfast-row
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L44-L44
- key: op-opt-host-checklist
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operator-optimization.md#L62-L62
- key: op-concat-opt16
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-concat.md#L32-L57
- key: op-transpose-naive
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L20-L26
- key: op-pooling-divmod
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L66-L70
- key: op-transpose-middle
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L87-L95
- key: op-resize-blocky
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-resize.md#L45-L50
- key: op-gather-divmod
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-gather.md#L73-L79
- key: op-gather-general
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-gather.md#L115-L119
- key: kopt-builtin-table
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L24-L24
- key: summary-builtins
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L72-L83
- key: op-reformat-divmod
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-reformat.md#L144-L146
- key: op-slice-tldr
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-slice.md#L13-L13
- key: op-split-expand-divmod
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-split-expand.md#L24-L29
- key: op-softmax-outer-divmod
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L25-L27
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- maca-divmodfast-and-reciprocal-pitfalls
- rcpf precision
- PPL DivModFast
- DivModFast 指令数
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: rcpf-reciprocal-precision-counterexample
  kind: doc
  section: rcpf 倒数近似精度反例与 DivModFast 精确性
  scope:
    platforms:
    - c500
  evidence:
  - kopt-divmodfast-impl
  - kopt-builtin-table
  - summary-builtins
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L386-L428; metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L24-L24; metax_kernelopt_wiki/wiki/SUMMARY.md#L72-L83
  note: 源页明确给出反例：用 `int oy = i * __builtin_mxc_rcpf(out_width)` 替代整数除法存在精度问题，例子写 `110 * rcpf(55) = 1` 而非 2；同页称 DivModFast 精确无误差（kernel-optimization.md:427）。`__builtin_mxc_rcpf` 在其他页被列为替代除法的单精度倒数内建（kernel-optimization.md:24、SUMMARY.md:76），因此不能把近似倒数用于要求精确整数商/余数的坐标解码；该反例具体数值与本仓运行均未复现，按源文档记录。
- id: divmodfast-formula-and-host-precompute
  kind: doc
  section: 算法、Host 预计算与设备端调用
  scope:
    platforms:
    - c500
  evidence:
  - kopt-divmodfast-impl
  - op-opt-host-checklist
  - op-concat-opt16
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L386-L428; metax_kernelopt_wiki/wiki/operator-optimization.md#L62-L62; metax_kernelopt_wiki/wiki/operators/operator-concat.md#L42-L46
  note: 通用字段公式（d_/l_/m_）、__umulhi 商余计算与 Host 预计算流程已在通用卡 divmodfast 详述，本卡不重复推导；MACA 源页补充的约定是 Host 端构造 DivModFast fm(w) 并作为 kernel 参数传入，Device 端调用 fm.divmod(idx,q,r)（kernel-optimization.md:423、operator-optimization.md:62）；Concat opt_16 的 num_elems_inner_fast.divmod(gstart, outer_idx, inner_idx) 是源页示例（operator-concat.md:42-46）。
- id: instruction-count-discrepancy
  kind: doc
  section: 3 指令 vs ~5 指令口径冲突
  scope:
    platforms:
    - c500
  evidence:
  - summary-divmodfast-row
  - kopt-int-division
  - kopt-divmodfast-impl
  - op-concat-opt16
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L44-L44; metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L94-L106; metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L386-L428; metax_kernelopt_wiki/wiki/operators/operator-concat.md#L32-L57
  note: 同一源仓内口径不一致：SUMMARY.md:44 写“Host 预计算乘数, Device 3 指令替代 ~20 条除法”；kernel-optimization.md:103 写快速除法约 5 条指令、:425 写“将 ~20 条除法和 ~20 条取模指令替换为 ~5 条指令（一次高位乘 + 移位）”；operator-concat.md:44 注释写“~5条指令 vs ~20条”。这些是文档估算而非对目标编译器的汇编计数；实际指令数依赖编译器、是否有 `__umulhi` 折叠及参数寄存器/常量传递，引用时需保留 3 vs 5 的冲突并以生成的汇编复核。
- id: ppl-operator-multidim-usages
  kind: doc
  section: PPL 算子中的多维坐标用法
  scope:
    platforms:
    - c500
  evidence:
  - op-concat-opt16
  - op-transpose-naive
  - op-transpose-middle
  - op-pooling-divmod
  - op-resize-blocky
  - op-gather-divmod
  - op-gather-general
  - op-reformat-divmod
  - op-slice-tldr
  - op-split-expand-divmod
  - op-softmax-outer-divmod
  locator: metax_kernelopt_wiki/wiki/operators/operator-concat.md#L32-L57; metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L20-L26; metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L87-L95; metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L66-L70; metax_kernelopt_wiki/wiki/operators/operator-resize.md#L45-L50; metax_kernelopt_wiki/wiki/operators/operator-gather.md#L73-L79; metax_kernelopt_wiki/wiki/operators/operator-gather.md#L115-L119; metax_kernelopt_wiki/wiki/operators/operator-reformat.md#L144-L146; metax_kernelopt_wiki/wiki/operators/operator-slice.md#L13-L13; metax_kernelopt_wiki/wiki/operators/operator-split-expand.md#L24-L29; metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L25-L27
  note: PPL 算子页把 DivModFast 用于多维坐标拆解（Concat/Transpose/Pooling/Resize/Gather/Reformat/Slice/Split-Expand），逐算子片段已在通用卡 divmodfast 汇总，本卡不复述。两处需特别注意的源页定位：(1) Slice 的 DivModFast 出现在优化技术列表 operator-slice.md:13（tl;dr :3 无此词）；(2) Softmax 页 operator-softmax.md:25-27 仍直接写 tid % outer_stride 与 tid / outer_stride，并未改用 DivModFast，不能当作已替换除模的证据。
- id: scope-boundary-and-unverified
  kind: doc
  section: 证据与适用边界
  scope:
    platforms:
    - c500
  evidence:
  - kopt-divmodfast-impl
  - evidence-manifest
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L386-L428; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 源页只给出内联实现片段与文字说明，没有编译产物、汇编或 C500 运行结果；构造函数的 `l_` 循环 `(1U << l_) >= d_` 隐含 d_ 需落在 32-bit 移位可表示范围，源页只处理了 d==0 的守卫，未讨论负除数、d=1 的专门快速路径、d>2^31 及 `idx*d` 溢出的边界；`__umulhi(m_, idx)` 的签名与 32-bit 索引假设也未在源页验证。本卡证据来自本地源仓 Markdown，未编译未运行；引用其 PPL 算子名或指令数前需要回查目标实现与生成汇编。
---
# MACA DivModFast 与倒数近似陷阱：rcpf 精度反例、源内口径冲突与 PPL 线索

**直接结论：MACA 上不要用 `__builtin_mxc_rcpf` 做需要精确整数商的坐标除法（源页反例 `110 * rcpf(55)=1` 而非 2）；DivModFast 的精确性来自整数乘高位移位，但通用算法、Host 预计算与逐算子 PPL 片段以 [divmodfast](../optimizations/divmodfast.md) 为准，本卡只保留 rcpf 反例、源内口径冲突与易误读的源页位置。**

本卡是 MetaX/MACA 侧的补充，与通用卡 [divmodfast](../optimizations/divmodfast.md) 分工：本卡记录源页的 rcpf 精度反例、MACA 源页内的指令数口径冲突和 PPL 页定位提示；通用公式、Host 预计算链式 divmod、逐算子代码片段与 32-bit 边界分析见通用卡。

## rcpf 倒数近似精度反例与 DivModFast 精确性

`kernel-optimization.md:427` 写着替换方案 `int oy = i * __builtin_mxc_rcpf(out_width)` 存在精度问题，源页举的例子是 `110 * rcpf(55)` 得到 `1` 而不是 `2`。`__builtin_mxc_rcpf` 是单精度倒数内建（源页把 `x / (1 + exp(-x))` 一类浮点式计算中的除法换成绩效更好的 rcpf），它不保证整数除法的精确商。

- **反例**：把 `idx / width` 或 `idx / 55` 改成 `idx * rcpf(width)` 在边界值上可能少 1，进而让坐标 `(h,w)`、`batch` 或偏移算错；即使误差只在少数值出现，也会造成越界或静默错位。
- **对照**：DivModFast 使用整数乘高 32 位和移位，源页称其精确无误差（此结论来自文档，未在目标编译器运行验证）。
- 该反例的具体数值未在本仓复现；不要把“rcpf 精度差”泛化成所有 rcpf 用途，但在需要精确整除/取模的索引与坐标解码中应使用整数算法或先验证舍入边界。

## 算法、Host 预计算与设备端调用

通用字段公式（`d_`、`l_ = ceil(log2(d_))`、`m_ = ((2^32) * ((1<<l_) - d_)) / d_ + 1`）、`__umulhi` 商余计算和链式 divmod 示例见 [divmodfast](../optimizations/divmodfast.md)，本卡不重复推导。MACA 源页补充的约定与证据边界：

- Host checklist 要求把预计算的 `DivModFast` 实例按值作为 kernel 参数传入（`operator-optimization.md:62`）；
- 源页说明结构体与内联片段来自 `kernel-optimization.md:386-428`，并称 DivModFast 精确无误差；这是静态文档片段，非本仓编译/运行结果；
- 结构体字段、`divmod` 调用和 Concat opt_16 示例的逐行代码请跳转通用卡，避免两卡维护重复推导。

## 3 指令 vs ~5 指令口径冲突

源仓对 DivModFast 成本给出两种不一致的文档口径：

- `SUMMARY.md:44` 写“Host 预计算乘数，Device **3 指令**替代 ~20 条除法”；
- `kernel-optimization.md:103` 写快速除法 **~5 条指令**，`:425` 写“~20 条除法和 ~20 条取模替换为 ~5 条指令（一次高位乘 + 移位）”；`operator-concat.md:44` 注释也写“~5 条指令 vs ~20 条”。

这些数字是文字估算，没有汇编计数或基准；通用卡已并列对照 3/5 冲突，本卡只提醒在 MACA 相关引用中保留该冲突并以目标编译器生成汇编核对，不能把 3 或 5 写成实测保证。

## PPL 算子中的多维坐标用法

PPL 算子页（Concat/Transpose/Pooling/Resize/Gather/Reformat/Slice/Split-Expand）把同一“Host 预计算 + Device 链式 divmod”模式用于多维坐标拆解；逐算子代码片段与细节已在通用卡 [divmodfast](../optimizations/divmodfast.md) 汇总，本卡不复述。两个容易误读的源页位置：

- Slice 的 DivModFast 出现在优化技术列表 `operator-slice.md:13`（tl;dr `:3` 没有这个词）；
- `operator-softmax.md:25-27` 的示例仍直接写 `tid % outer_stride` 与 `tid / outer_stride`，并未改用 DivModFast，不能当作已替换除模的证据。

## 证据与适用边界

- 本卡来自本地源仓 `metax_kernelopt_wiki` 的 Markdown 页，只有相对路径、SHA-256 和行段；没有 PPL kernel 源码文件、编译产物、汇编或设备测量。
- **边界**：源页只处理 `d == 0` 的守卫，未讨论负除数、`d == 1` 的专门快路、`d > 2^31`、`idx` 为负或乘加溢出；`(1U << l_)` 的移位宽度与 `__umulhi` 的 32-bit 假设需按目标编译器和数据类型复核（完整分析见通用卡边界小节）。
- **未验证**：rcpf 反例的具体数值、3 vs 5 指令数、各 PPL 算子的实际性能均未在本仓复现。
- 需要通用公式、Host 预计算步骤、逐算子 PPL 代码位置或 32-bit 边界分析时，跳到 [divmodfast](../optimizations/divmodfast.md)；需要 MACA 32-lane/64-lane 归约反例时见 [maca-wave-reduce-and-32lane-counterexamples](maca-wave-reduce-and-32lane-counterexamples.md)。
