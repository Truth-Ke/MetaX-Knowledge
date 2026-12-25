---
type: Optimization
title: DivModFast 整型常量除法：Host 预计算乘数、设备端 umulhi/移位与多维坐标分解
description: 通用算法卡：d_/l_=ceil(log2 d)/m_=((2^32)((1<<l_)-d_))/d_+1、__umulhi、Host 端预计算并作为 kernel 参数、~20 instr→~5 instr 与 3 指令口径冲突、链式 divmod 多维坐标分解、近似倒数反例及边界/32-bit 溢出注意事项；MACA 专属 rcpf 与 PPL 用法见互链指南。
tags:
- task.optimization
- topic.performance
- topic.operators
- task.implementation
- task.lookup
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
- key: op-concat-instruction-note
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-concat.md#L44-L44
- key: op-transpose-naive
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L20-L26
- key: op-transpose-middle
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L87-L95
- key: op-pooling-divmod
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L66-L70
- key: op-pooling-divmod-short
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L66-L69
- key: op-resize-blocky
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-resize.md#L45-L50
- key: op-resize-blocky-short
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-resize.md#L48-L50
- key: op-gather-divmod
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-gather.md#L73-L79
- key: op-gather-divmod-short
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-gather.md#L73-L78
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
- divmodfast
- DivModFast
- magic division
- 快速除模
- umulhi
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: algorithm-magic-multiplier
  kind: doc
  section: 算法与实现不变量
  scope:
    platforms:
    - any
  evidence:
  - kopt-divmodfast-impl
  - kopt-int-division
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L386-L428; metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L94-L106
  note: 源页给出 DivModFast 结构体：d_ 为除数（构造时 d==0 置 1），l_ = ceil(log2(d_))，m_ = ((2^32) * ((1<<l_) - d_)) / d_ + 1；div(idx) 用 __umulhi(m_, idx) 取 32×32 乘积的高 32 位 tm，返回 (tm + idx) >> l_；mod(idx)=idx - d_ * div(idx)；divmod(idx,q,r) 同时返回商余；注释引用论文 https://gmplib.org/~tege/divcnst-pldi94.pdf。核心不变量是把运行时除法换成 Host 预计算乘数 + 一次高位乘 + 移位，适用于编译期或 Host 端已知除数、索引为非负 32-bit 的场景；源页未证明对负索引或 64-bit 除数的正确性。
- id: host-precompute-and-coordinate-chain
  kind: doc
  section: Host 预计算与多维坐标链式分解
  scope:
    platforms:
    - any
  evidence:
  - op-opt-host-checklist
  - op-concat-opt16
  - op-transpose-naive
  - op-transpose-middle
  - op-pooling-divmod
  - op-pooling-divmod-short
  - op-resize-blocky
  - op-resize-blocky-short
  - op-gather-divmod
  - op-gather-divmod-short
  - op-reformat-divmod
  - op-slice-tldr
  - op-split-expand-divmod
  - op-softmax-outer-divmod
  locator: metax_kernelopt_wiki/wiki/operator-optimization.md#L62-L62; metax_kernelopt_wiki/wiki/operators/operator-concat.md#L32-L57; metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L20-L26; metax_kernelopt_wiki/wiki/operators/operator-transpose.md#L87-L95; metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L66-L69; metax_kernelopt_wiki/wiki/operators/operator-resize.md#L48-L50; metax_kernelopt_wiki/wiki/operators/operator-gather.md#L73-L78; metax_kernelopt_wiki/wiki/operators/operator-reformat.md#L144-L146; metax_kernelopt_wiki/wiki/operators/operator-slice.md#L13-L13; metax_kernelopt_wiki/wiki/operators/operator-split-expand.md#L24-L29; metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L25-L27
  note: 使用模式是 Host 构造 DivModFast(divisor) 作为 kernel 参数（operator-optimization.md:62 Host checklist），Device 端对线性索引做 divmod 得到 (outer, inner) 或 (batch, h, w, c) 链式解码。源页示例：Concat opt_16 用 num_elems_inner_fast.divmod(gstart, outer_idx, inner_idx) 再拼 top_idx；Transpose naive 的 / 与 % 各约 20 条指令，middle_trans_opt 改用 stride0/stride1 双重 DivModFast；Pooling float4 NHWC 用 channels_mod/outwidth_mod/outheight_mod 三重 divmod；Resize 用 blocky_fast.divmod(blockIdx.z, n, by)；Gather/GatherElements/GatherND/GatherReshapeAdd 把 DivModFast 用于输入输出坐标变换；Reformat 用 DivModFast 处理多维坐标；Slice 的优化技术列 DivModFast（operator-slice.md:13），Split/Expand 用 inner_fast/DivModFast 计算分割与广播坐标。反例：Softmax 页 L25-27 仍直接写 tid % outer_stride 与 tid / outer_stride，并未替换成 DivModFast。链式 divmod 每级都需要单独构造 DivModFast，避免在设备端重新计算 magic number。
- id: instruction-cost-conflict
  kind: doc
  section: 指令成本口径与冲突
  scope:
    platforms:
    - any
  evidence:
  - summary-divmodfast-row
  - kopt-int-division
  - kopt-divmodfast-impl
  - op-concat-instruction-note
  locator: metax_kernelopt_wiki/wiki/SUMMARY.md#L44-L44; metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L94-L106; metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L386-L428; metax_kernelopt_wiki/wiki/operators/operator-concat.md#L44-L44
  note: 源仓文档对成本的说法互相不一致：SUMMARY.md:44 写 Device 3 条指令替代 ~20 条除法；kernel-optimization.md:103 写快速除法约 5 条指令、:425 写 ~20 条除法加 ~20 条取模替换为 ~5 条指令；operator-concat.md:44 注释写 ~5 条指令 vs ~20 条。它们都是文字估算，未附汇编计数或基准；引用时保留 3 vs 5 冲突，实际成本需按目标编译器与是否内联/常量传播核对。
- id: boundaries-and-counterexamples
  kind: doc
  section: 适用边界、反例与未决问题
  scope:
    platforms:
    - any
  evidence:
  - kopt-divmodfast-impl
  - evidence-manifest
  locator: metax_kernelopt_wiki/wiki/optimize/kernel-optimization.md#L386-L428; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 源页只给了 d==0 的构造守卫，未讨论负除数、d==1、d>2^31、l_ 超过 32-bit 移位宽度、idx 为负或 (tm+idx) 溢出；调用方还需保证除数在 Host/Device 上一致、kernel 参数传递按值传递结构体（源页未说明 ABI 布局/对齐）。近似倒数反例（源页记录 MACA 的 __builtin_mxc_rcpf 对 110*rcpf(55) 得 1 而非 2）说明不能把精确整数除法换成浮点倒数乘法；MACA 专属细节与 PPL 算子页清单见 [maca-divmodfast-and-reciprocal-pitfalls](../guides/maca-divmodfast-and-reciprocal-pitfalls.md)。本卡证据来自本地源仓 Markdown，未编译、未运行、无性能数字。
---
# DivModFast 整型常量除法：Host 预计算乘数、设备端 umulhi/移位与多维坐标分解

**直接结论：DivModFast 适合除数在 Host/启动期固定、索引为非负 32-bit 的精确整型除模；把运行时 `/` `%` 换成 Host 预计算乘数 + `__umulhi` + 移位，但 3/5 指令数只是文档估算，负索引、64-bit 索引与溢出边界需自行证明。**

在 GPU kernel 的索引计算里，`%` 和 `/` 对运行期变量通常是昂贵的（源 wiki 称约各 20 条指令）。当除数在一个 kernel 启动内固定（张量宽度、inner_dim、channel 数等），可以把除法改成 Host 端预计算乘数、Device 端一次高位乘加移位，这就是 DivModFast 的思路。

## 算法与实现不变量

源页给出的结构体与参考论文（`kernel-optimization.md:386-428`）：

- 构造：`d_ = (d == 0) ? 1 : d`；递增 `l_` 直到 `(1U << l_) >= d_`，即 `l_ = ceil(log2(d_))`；`m_ = ((2^32) * ((1<<l_) - d_)) / d_ + 1`（先以 64-bit 计算再截成 uint32）。
- `div(idx)`：`uint32_t tm = __umulhi(m_, idx); return (tm + idx) >> l_;`
- `mod(idx)`：`return idx - d_ * div(idx);`
- `divmod(idx, quo, rem)`：先 `quo = div(idx)`，再 `rem = idx - quo * d_`。
- 实现注释引用论文 `https://gmplib.org/~tege/divcnst-pldi94.pdf`。

它依赖的核心假设：除数是编译期/启动期常量、索引是非负 32-bit 整数、`__umulhi` 可用且与 32-bit 乘法语义一致。源页没有给出这些假设的完整边界证明。

## Host 预计算与多维坐标链式分解

调用约定是 Host 端构造 `DivModFast(divisor)`，按值作为 kernel 参数传入，Device 端在索引循环里调用 `divmod`（`operator-optimization.md:62`）。典型用法：

- **一维 → 二维坐标**：Concat opt_16 用 `num_elems_inner_fast.divmod(gstart, outer_idx, inner_idx)` 把全局线性下标拆成 outer/inner，再计算 `top_idx`（`operator-concat.md:42-46`）。
- **链式多层**：Transpose 的 naive 版本直接 `idx / w` 与 `idx % w`（源页注为各约 20 条指令）；middle_trans_opt 用 stride0/stride1 两个 DivModFast 连续拆出 out_inner / out_height / out_width（`operator-transpose.md:20-26,87-95`）。
- **三维/四维坐标**：Pooling float4 NHWC 用 channels_mod、outwidth_mod、outheight_mod 三重 divmod 从 `t_idx` 解出 `c_idx`/`w_idx`/`h_idx`/`b_idx`（`operator-pooling.md:66-69`）；Resize 用 `blocky_fast.divmod(blockIdx.z, n, by)` 解 batch 与行块（`operator-resize.md:48-50`）。
- **多算子复用**：Gather 系列（`operator-gather.md:73-78`）、Reformat（`operator-reformat.md:144-146`）、Slice（`operator-slice.md:13` 的优化技术列表）、Split/Expand（`operator-split-expand.md:24-29`）都把 DivModFast 用于坐标解码。Softmax 页 `L25-27` 的示例仍是直接 `%`/`/`，并未使用 DivModFast，属于反例提醒。

每个不同除数需要单独的 DivModFast 参数；把 3 个 uint32 放进 kernel 参数会增加参数区大小（源页未讨论），但避免在设备端重复构造。

## 指令成本口径与冲突

源仓没有汇编计数，只有文字估算，而且口径不一致：

- `SUMMARY.md:44`：Host 预计算乘数，Device **3 指令**替代 ~20 条除法。
- `kernel-optimization.md:103` 与 `:425`：快速除法约 **5 条指令**；~20 条除法 + ~20 条取模 → ~5 条（一次高位乘 + 移位）。
- `operator-concat.md:44` 注释：**~5 条指令 vs ~20 条**。

这些数字只能作为量级参考，不能当作实测性能；实际成本取决于编译器是否内联、常量传播、`__umulhi` 映射与寄存器压力。

## 适用边界、反例与未决问题

- **反例：用近似倒数乘法替代精确整数除法。** 源页记录 MACA 上 `int oy = i * __builtin_mxc_rcpf(out_width)` 的精度反例（`110 * rcpf(55) = 1` 而非 2），说明浮点倒数乘法在整数坐标解码上可能少 1；DivModFast 的整数路径才是源页推荐的精确方案。具体 MACA 内建与 PPL 算子用法见 [maca-divmodfast-and-reciprocal-pitfalls](../guides/maca-divmodfast-and-reciprocal-pitfalls.md)。
- **边界未讨论**：`d == 0` 被构造守卫转成 1；没有覆盖负除数、`d == 1` 快路、`d > 2^31`、`l_` 超出 32-bit 移位、`idx < 0` 或 `tm + idx` 溢出。移植到 64-bit 索引时不能直接套用 uint32 版本。
- **证据边界**：全部来源是本地源仓的 Markdown 文档，仅保存路径、SHA-256 与行段；没有源码实现文件、编译产物或测量。不要把文档的 3/5 指令数写成保证。

## 相关卡

- [maca-divmodfast-and-reciprocal-pitfalls](../guides/maca-divmodfast-and-reciprocal-pitfalls.md)：MACA rcpf 精度反例、PPL 多算子用法与 Host 预计算细节。
- [data-movement-operator-patterns](data-movement-operator-patterns.md)：多维坐标/索引/布局算子的通用模式汇编。
- [host-device-geometry-parity](host-device-geometry-parity.md)：Host/Device 几何与除法口径一致性。
- [vectorized-loads](vectorized-loads.md)：索引解码后的向量访存与尾部。
