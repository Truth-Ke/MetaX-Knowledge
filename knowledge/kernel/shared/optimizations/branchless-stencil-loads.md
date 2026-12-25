---
type: Optimization
title: 池化/边界访问的无条件 Load：用恒等值填充消除条件 load 与分支
description: Max Pooling 边缘判断改为恒等值替换：用中心点值填充越界采样位置，循环内全部无条件 load + max，配合模板几何特化与 restricted/no_edge 快路；记录适用边界（仅 max/min 类，avg 需排除越界点）、源文档自述未系统对比和无实测性能数字。
tags:
- task.optimization
- topic.performance
- topic.operators
- task.implementation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: pooling-center-pad
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L17-L46
- key: pooling-kernel-note
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L51-L87
- key: pooling-variants
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L90-L121
- key: pooling-conditions
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L117-L121
- key: pooling-common
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L185-L206
- key: pooling-avg-boundary
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L204-L206
- key: pooling-max-avg-diff
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L76-L87
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- branchless-pooling-load
- branchless-stencil-loads
- 无条件 load 池化
- 中心值填充边界
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: identity-padding-max-load
  kind: doc
  section: 核心模式：恒等值填充消除条件 load
  scope:
    platforms:
    - any
  evidence:
  - pooling-center-pad
  - pooling-kernel-note
  - pooling-max-avg-diff
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L17-L46; metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L51-L87
  note: 源 wiki 在 Max Pooling 页称“消除条件 Load”是“最重要、效果最显著”的优化（operator-pooling.md:19）；优化前在采样循环内先算边界谓词，再用条件表达式决定读采样点还是填最小值，文档称这会阻止编译器重排指令（:21-31）；优化后利用 max 的恒等性，把边缘/越界位置用中心点数据替代，循环内变成无条件 load + max（:34-46）。float4 NHWC 示例中输出初值为 HALF_MIN，center_h/center_w 用 clamp(in+1, 0, H-1/W-1) 计算（:76-87）。这是文档与内联片段陈述，不是编译产物或实测结论。
- id: geometry-specialization-and-conditions
  kind: doc
  section: 模板特化与前提条件
  scope:
    platforms:
    - any
  evidence:
  - pooling-variants
  - pooling-conditions
  - pooling-common
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L90-L121; metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L185-L206
  note: 源页对常见 kernel_size/stride/padding 组合做模板特化并显式实例化 <3,3,1,1,1,1>、<3,3,2,2,0,0>、<2,2,2,2,0,0> 等（:92-104），称特化后循环可完全展开并消除 if-else；使用条件表把 restricted=true 限定为“核中心一定在采样范围内”，此时才可用无条件 Load（:113）；当 kernel_size=2、stride=2、output_size*2==input_size、padding=0 时无边缘处理，可去掉全部边界判断并用向量化整行读写（:119-121）。Host 端计算 quad（核宽高是否相同）、no_edge（核滑动是否出现边缘采样）、restricted（核中心是否一定在采样范围内）来选 kernel（:200）；TI 模式面向小图、每线程处理一个 Tile，TL 面向大图、每线程处理一行（:193-200）。
- id: avg-boundary-and-evidence-gap
  kind: doc
  section: 适用边界、反例与证据缺口
  scope:
    platforms:
    - any
  evidence:
  - pooling-common
  - pooling-avg-boundary
  - pooling-center-pad
  - evidence-manifest
  locator: metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L185-L206; metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L204-L206; metax_kernelopt_wiki/wiki/operators/operator-pooling.md#L17-L46; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 该恒等替换只对 max/min 等有恒等元且越界点不改变结果的归约成立；Average Pooling 需排除越界点或对越界点做掩码/计除数，不能把越界位置直接换成中心值（否则污染均值）。源页 Avg 部分改用 DivModFast、Shared Memory、float4/uint64 与 3×3 stride=1 特化 *inv_9（:131-155），未使用中心值填充模式。源文档自述 Max 倾向 Shared Memory、Avg 倾向线程效率，两者优劣未做系统对比（:204-206）；源页没有汇编、编译产物或实测性能数字，“编译器可交错 lds/max/arrive”（:46）只是文档说法，不能作为跨平台性能承诺。本地证据为本地源仓哈希/行段清单，未编译、未在设备运行。
---
# 池化/边界访问的无条件 Load：用恒等值填充消除条件 load 与分支

**直接结论：无条件 load + 中心值填充在源页只对 max pooling 成立；泛化到 min/max 归约要么用恒等元，要么保证替代值在采样窗口内。avg 必须排除越界点或调整分母，卷积必须保持 zero-padding 语义，不能混用 clamp 值。**

## 核心模式：恒等值填充消除条件 load

边界访问的池化/归约内核里，内层循环同时承担坐标谓词判断、条件访存和归约。对 max/min 这类具有恒等元（`-inf`/`+inf` 或类型最小值）的归约，如果越界采样点不改变结果，可以把它们替换为归约恒等元，或（仅当该值本就在合法采样窗口内、不会改变归约结果时）替换为窗口内样本（例如 max pooling 的中心点值），从而把条件访存变成无条件访存。

源 wiki 的 Max Pooling 页把它描述为：

- **优化前**：每个采样点计算 `xx/yy` 是否在有效范围内，再用三目表达式选择 load 还是 `min_val`。文档称谓词让编译器难以重排 load 与 max 指令。
- **优化后**：用 max 的恒等性把边缘/越界点替换为中心点值，循环内全部变成无条件的 load + max。float4 NHWC 示例里输出累加器初值为 `HALF_MIN`（N 个 half 槽位），中心坐标由 `center_h = clamp(in_h + 1, 0, in_height - 1)`、`center_w = clamp(in_w + 1, 0, in_width - 1)` 给出，然后 kernel_size 循环内只做 `load` 与 `max`。

这种模式的本质是把“控制依赖的访存”变成“数据依赖的归约”：谓词不再控制 load 是否执行，越界地址被映射到一个合法读取位置。**边界语义必须与参考实现逐元素一致**：源页只证明 max pooling 用窗口内中心点替换（中心点本在采样窗口内，不改变 max）；不能把它外推到一般 stencil/卷积/滤波并随意用边界 clamp 值填充——卷积要保留零填充语义，avg 需排除越界点或调整分母，带权/sum 归约需保持其恒等元或参考填充。

## 模板特化与前提条件

无条件访问只是收益的前提之一，要让编译器真正展开和排布指令，几何参数需要编译期可见：

- 模板参数化 `kernel_h/kernel_w/stride_h/stride_w/pad_h/pad_w`，常见组合显式实例化，例如 `<3,3,1,1,1,1>`、`<3,3,2,2,0,0>`、`<2,2,2,2,0,0>`。源页称特化后循环可完全展开并消除大量 if-else 分支。
- `restricted=true` 的语义是“核中心一定在采样范围内”，这是源页用中心点填充/无条件 load 的前提；若核中心本身可能越界，需先按参考语义确定填充值（恒等元或零填充等），不能直接套用中心值。
- 无边缘特化条件：`kernel_size=2 && stride=2 && output_size*2 == input_size && padding=0`，此时不存在边缘处理，可以去掉所有边界 if-else 并对整行做向量化读写。
- Host 端根据形状计算 `quad`（核宽高是否相同）、`no_edge`、`restricted` 选择 kernel；大图用 TL（每线程一行）、小图用 TI（每线程一个 Tile）。

## 适用边界、反例与证据缺口

- **只适用于 max/min 类归约，且替代值必须合法。** 对 max/min，归约恒等元不会改变结果；中心点填充只有在中心点本就在采样窗口内时才不改变结果（源页 max pooling 即如此）。对 Average Pooling，越界点必须排除在分母之外或在累加前清零，直接把越界点替换成中心值会污染均值；源页 Avg 走的是 DivModFast、Shared Memory、向量化和 3×3 stride=1 的 `*inv_9` 路线，不是中心值填充。卷积若需要零填充，必须保留 zero-padding 语义，不能用边界 clamp 值或中心值替代。
- **源文档没有给出对比测量。** Max 偏 Shared Memory、Avg 偏线程效率的结论，源文档自己写明“两种方法的优劣未做系统对比实验”（`operator-pooling.md:206`）；也没有汇编或实测产物。“编译器将 lds/max/arrive 交替发射”是文档描述，不是本仓验证。
- **反例：把无条件 load 用在 avg、conv 或带权 stencil 上而不保持填充语义。** avg 的 padding 值、卷积的 zero padding、带权 stencil 的对应边界规则都必须与参考实现一致，否则结果错误；非对齐的 float4 NHWC 路径还需单独处理对齐/尾部，可结合 [vectorized-loads](vectorized-loads.md) 的对齐与尾部规则检查。
- 若要把边界处理思路迁移到卷积/其他 stencil，先核对 [stencil-conv](../operators/stencil-conv.md) 的 padding/边界契约，再决定是否能改为无条件 load；本卡不证明源页模式适用于卷积。
- **证据边界**：本卡来自本地源仓 `metax_kernelopt_wiki` 的 Markdown 文档，仅记录相对路径、SHA-256 与行段；未编译、未在 C500 运行。文档中的 “最重要/效果最显著” 是来源主观陈述，不可当作性能声明。

## 相关卡

- [vector-access-boundary-fault](../runbooks/vector-access-boundary-fault.md)：越界/非对齐向量访问的正确性排障。
- [stride-and-empty-state-contract](stride-and-empty-state-contract.md)：stride/空张量语义契约。
- [vectorized-loads](vectorized-loads.md)：向量宽度、对齐与尾部。
- [stencil-conv](../operators/stencil-conv.md)：stencil/卷积算子契约。
