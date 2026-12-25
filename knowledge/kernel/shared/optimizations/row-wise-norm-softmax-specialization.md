---
type: Optimization
title: 行归一化/Softmax 特化：跨行 VPT、单遍双规约、单 CTA 快路与不均匀 lane 分配
description: 从 PPL/Torch 实现页拆出的通用半：VPT 是每线程处理 VPT 条独立 outer_row（不是 reduction 维粗化）；LayerNorm 单遍同时规约 sum(x)/sum(x²)（E[x²]-E[x]² 方差，标注均值≫方差时抵消注意与两遍 pass1 对照）；小 N 单 CTA/单 wave 快路（一个 block 覆盖整行→无跨 block 同步/无 global 中间写/寄存器内归约）；按 dim 特化的 warp softmax 与不均匀 lane 分配（非整除 dim 按线程分配不等负载并保证覆盖），以及 masked softmax 的 optional mask 路径；具体 C500/PPL/Torch 内核名、Host 阈值与 64-lane 算术见互链专属卡。
tags:
- task.optimization
- task.implementation
- topic.operators
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: norm-vpt
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L20-L52
- key: norm-fused-add
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L64-L94
- key: norm-host-dispatch
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L122-L145
- key: softmax-thread-impl
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L20-L63
- key: softmax-dim49
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L82-L112
- key: torch-layernorm-dispatch
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L19-L45
- key: torch-softmax-mask
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L101-L110
- key: evidence-manifest
  role: reference
  resource: sources/evidence/agent4kernel-operator/manifest.tsv
  observation: obs-agent4kernel-operator-manifest-20261221
  locator: sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
aliases:
- row-wise-norm-softmax-specialization
- 行归一化 Softmax 特化
- 不均匀 lane 分配
- 单遍双规约
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: vpt-two-semantics
  kind: doc
  section: VPT 的两种语义：跨独立行 vs 归约维并行
  scope:
    platforms:
    - any
  evidence:
  - softmax-thread-impl
  - norm-vpt
  locator: metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L20-L63; metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L20-L52
  note: SoftmaxThreadImpl_opt 中每线程声明 max_val_t[VPT]、sum_val_t[VPT]、val[VPT*reduce_size]；外层 j<VPT 循环对应 VPT 条独立 outer_line（每个 j 维护自己的 max/sum），内层 i<reduce_size 以 outer_stride 跨步（operator-softmax.md:28-43）——此时 VPT 是“每线程处理 VPT 条独立行”，不是 reduction 维粗化。LayerNorm LayernormForward_FP16_Mutiples_VPT 则用 inputLocal[VPT] 在线程内串行累加一条 normalize_shape 行的 VPT 个元素到 loc.x/loc.y（operator-normalization.md:20-39）——此时 VPT 是归约维上的每线程元素数。两者都叫 VPT，但改变的并行维度、寄存器占用与归约树不同；源 Softmax 片段 :40 的 copy_convert<VPT,...>(&input[index], &val[i * VPT]) 写入的是 VPT 元素块基址（val 声明为 VPT*reduce_size）；补 +j 反而越界，真实异常是它被放在 j 循环内重复调用且 index 未体现 j，属片段索引/循环不一致。
- id: single-pass-double-reduction-and-numeric-caution
  kind: doc
  section: 单遍双规约与数值抵消注意
  scope:
    platforms:
    - any
  evidence:
  - norm-vpt
  - norm-fused-add
  - norm-host-dispatch
  locator: metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L20-L52; metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L64-L94; metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L122-L145
  note: LayerNorm 示例在单遍循环里同时累加 loc.x=sum(x) 与 loc.y=sum(x²)，用 BlockDoubleReduceSum<float>(loc.x, loc.y) 一次规约两个统计量，再算 mu=loc.x/n、rsigma=rsqrt(loc.y/n - mu*mu + eps)（normalization.md:20-52）。源页另提供 pass1 2-pass 变体（第一遍计算 mean/variance，:122-145）。数值注意（由公式推导，非源页实测）：E[x²]-(E[x])² 在均值远大于方差、数值偏移大或长行时会有灾难性抵消，transformer 行内若有大常数偏置可能损失方差精度；对此应保留/选择 2-pass 或更高精度累加，并与 float64 参考比对。FusedAddLayerNorm 把 Add+LayerNorm 融合为双输出（normalized+residual），在寄存器内完成相加，源页称避免中间结果写回全局内存（:64-94）。
- id: small-n-single-cta-fastpath
  kind: doc
  section: 小 N 单 CTA / 单 wave 快路
  scope:
    platforms:
    - any
  evidence:
  - torch-layernorm-dispatch
  - norm-host-dispatch
  locator: metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L19-L45; metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L122-L145
  note: Torch/PPL LayerNorm 实现按行长度 N 选择多版本：极小 N 专用版本、不需要 mean/rstd 时跳过统计量输出、小 N 单 CTA/单 wave 快路、否则通用多 Block 版本（torch-normalization-softmax.md:19-45；normalization.md:122-145）。源页把单 CTA/单 wave 快路描述为一个 CTA 覆盖整行，因此不需要多 Block 同步、免去把中间统计量写到全局内存、归约在寄存器内完成（torch-normalization-softmax.md:40-45）。复用该模式时需确认整行能装进一个 block 的寄存器/shared 与线程上限，超过单 CTA 容量必须回退多 block；源页没有给出 CTA 资源阈值的推导。具体内核名与 Host 阈值见专属卡 vpt-row-norm-softmax-dispatch。
- id: dim-specialized-warp-softmax-uneven-lanes
  kind: doc
  section: 按维度特化的 warp Softmax 与不均匀 lane 分配
  scope:
    platforms:
    - any
  evidence:
  - softmax-dim49
  - torch-softmax-mask
  locator: metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L82-L112; metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L101-L110
  note: Torch Softmax 按维度特化：dim=32 float32、dim=49 half/bhalf、dim=64 half、dim=128 float32 与任意维度 double（operator-softmax.md:104-112；torch-normalization-softmax.md:94-112 列 softmax_warp_forward_dim_32_float32、dim_49_half_bhalf、softmax_warp_forward_double 等）。warp softmax 每个 warp 处理一个实例，非整除维度按线程分配不等元素数，并用连续区间/前缀和保证覆盖且不重叠；负载布局依赖 warp/组宽度、每线程迭代数与每 warp 实例数。源页 dim=49 在 64-lane 下的具体常量与不均衡分配算术见专属卡 vpt-row-norm-softmax-dispatch / torch-adapted-kernel-families，不在本通用卡重复。源页还显示 double 变体带 element_count 与 const bool* mask=nullptr 的 optional mask 参数（torch-normalization-softmax.md:107-109）。
- id: applicability-and-failure-modes
  kind: doc
  section: 适用范围、反例与验证
  scope:
    platforms:
    - any
  evidence:
  - norm-vpt
  - softmax-thread-impl
  - torch-layernorm-dispatch
  - softmax-dim49
  - evidence-manifest
  locator: metax_kernelopt_wiki/wiki/operators/operator-normalization.md#L20-L52; metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L20-L63; metax_kernelopt_wiki/wiki/torch/torch-normalization-softmax.md#L19-L45; metax_kernelopt_wiki/wiki/operators/operator-softmax.md#L82-L112; sources/evidence/agent4kernel-operator/manifest.tsv#L1-L52
  note: 适用：行长度中小、行间独立的 LayerNorm/RMSNorm/Softmax 一类模式；单遍双规约要求行均值/方差在数值上可接受或配合 2-pass；单 CTA 快路要求整行资源可放入一个 block；不均匀 lane 分配要求索引映射覆盖且仅覆盖 0..dim-1。反例/风险：(1) 把 VPT 当成归约维粗化会导致负载分布或寄存器预算判断错误；(2) 均值远大于方差时单遍 E[x²]-E[x]² 可能精度不足；(3) 不均匀分配若漏算末尾元素或交错重叠，会造成越界/NaN；(4) 源片段是节选，softmax:40 的 copy_convert<VPT> 被放在 j 循环内重复调用且 index 未体现 j（写入目标 &val[i*VPT] 是元素块基址，不应补 +j），不能直接当可编译实现；(5) 源文件未覆盖空行、全 -inf/NaN 输入、mask 全 false 的 Softmax 退化、可变行长度等边界。建议用 FP32 参考覆盖 N=255/256/257/1023/1024/1025、dim=31/32/33/49/64/65/128，并对 Roofline/数值误差分别验证。本卡仅文档证据，未运行。
---
# 行归一化/Softmax 特化：跨行 VPT、单遍双规约、单 CTA 快路与不均匀 lane 分配

**直接结论：行归一化/Softmax 通用特化可归纳为三点——区分 VPT 的跨行与归约维语义、用单遍双规约/单 CTA 快路减少访存与同步、在非整除 dim 上用覆盖且不重叠的不均匀 lane 分配；具体 Host 阈值、内核名与 64-lane 算术查专属卡，不要把某平台的常数当普适规则。**

本卡是通用算法卡，从本地源仓的 PPL/Torch 归一化与 Softmax 页中抽出可跨实现复用的算法模式；具体的 PPL/Torch 内核名、Host 阈值与 64-lane 分配算术见 MetaX 专属卡 [vpt-row-norm-softmax-dispatch](vpt-row-norm-softmax-dispatch.md) 与 [torch-adapted-kernel-families](../guides/torch-adapted-kernel-families.md)。所有来源为文档节选，未编译/未实测。

## VPT 的两种语义：跨独立行 vs 归约维并行

“VPT（Vector Per Thread / 每线程元素数）”在两类算子中含义不同：

- **Softmax：VPT 条独立行。** 每线程持有 `max_val_t[VPT]`、`sum_val_t[VPT]` 和 `val[VPT*reduce_size]`，外层循环 `j<VPT` 对应 VPT 条互不相关的 `outer_line`，内层 `i<reduce_size` 沿 `outer_stride` 跨步读取同一归约维。VPT 增加的是每线程同时处理的实例数，不是单行归约长度。
- **LayerNorm：归约维上的 VPT 个元素。** 每线程持有 `inputLocal[VPT]`，在线程串行循环里把一条行的 VPT 个元素累加到本地 `sum(x)`/`sum(x²)`，再参与 block 规约。VPT 增加的是每条线程沿归约维分担的元素数。

两者都提高每线程工作量、减少线程数，但会改变不同的并行度、寄存器占用与归约树。写代码或做 occupancy 分析时必须先明确使用哪一种语义；Softmax 源片段 `operator-softmax.md:40` 的 `copy_convert<VPT, T, compute_t>(&input[index], &val[i * VPT])` 写入的是 VPT 元素块基址（`val` 声明为 `VPT*reduce_size`），补 `+j` 会越界；真实异常是它被放在 `j` 循环内重复调用且 `index` 未体现 `j`，只能当作不可编译的节选示意。

## 单遍双规约与数值抵消注意

LayerNorm 示例在单遍循环中同时累计 `sum(x)` 和 `sum(x²)`，通过一次 `BlockDoubleReduceSum` 同时规约两个量，再计算：

- `mu = sum(x) / n`
- `rsigma = rsqrt(sum(x²)/n - mu² + eps)`

这样可以只读输入一遍，但方差公式 `E[x²] - E[x]²` 在均值远大于方差、数值偏移很大或行很长时存在灾难性抵消风险（这是由公式推导的数值注意，不是源页测量结论）。源页同时提供 `pass1` 2-pass 变体（第一遍先算 mean/variance）作为对照；在偏移敏感数据上应使用 2-pass、更高精度累加或与 float64 参考比较。FusedAddLayerNorm 则把 Add+LayerNorm 融合为双输出，在寄存器内完成 `input_0 + input_1`，避免中间结果写回全局内存（源页描述，代码段为伪代码）。

## 小 N 单 CTA / 单 wave 快路

源实现按行长度 N 选择多版本：极小 N 专用版本、不需要 mean/rstd 输出时跳过的版本、小 N 单 CTA/单 wave 快路，以及通用多 Block 版本；Host 分发顺序、具体内核名与阈值见专属卡 [vpt-row-norm-softmax-dispatch](vpt-row-norm-softmax-dispatch.md)。

单 CTA/单 wave 快路的要点是：一个 block/CTA 覆盖整行，因此无需多 Block 同步、免去把中间统计量写回全局内存、归约在寄存器内完成（源页描述）。复用前提是整行能放入一个 block 的线程/寄存器/shared 资源；源页没有给出 CTA 容量推导，超出容量必须回退多 Block 方案。阈值属于源实现选择而非普适硬件常数，移植时应按目标资源上限重新标定。

## 按维度特化的 warp Softmax 与不均匀 lane 分配

当 `dim` 不能整除 warp/组宽度时，硬按固定 `ceil(dim/width)` 会产生空转或越界，源实现用“不均匀负载分配”：

- 按维度特化（如 `dim=32/49/64/128`），另有任意维度的 double 变体，带 `element_count` 和可选 `mask` 指针（默认 `nullptr`——即 masked softmax 的 optional mask 路径）。
- **通用模式**：把元素分成若干固定宽度的线程组，按连续区间或前缀和映射给组内线程，使每线程拿 `floor(dim/S)` 或 `ceil(dim/S)` 个元素，并保证覆盖 `[0, dim)` 且互不重叠；映射随 warp/组宽度、每线程迭代数与每 warp 实例数变化。
- 源页把 `dim=49` 交给 64-lane 特化并给出具体常量与不均衡分配；该 MACA/64-lane 算术与每线程布局保留在专属卡 [vpt-row-norm-softmax-dispatch](vpt-row-norm-softmax-dispatch.md) 与 [torch-adapted-kernel-families](../guides/torch-adapted-kernel-families.md)，不是所有 warp 宽度的固定规则。

## 适用范围、反例与验证

- **适合**：行间独立、行长度中小（可单 CTA 或单 warp 处理）的 LayerNorm/RMSNorm/Softmax。
- **反例**：
  1. 把 Softmax 的跨行 VPT 当作归约维粗化，会错误估算每线程寄存器与负载分布；
  2. 均值≫方差或大偏移数据上用单遍 `E[x²]-E[x]²` 未做数值校验；
  3. 不均匀分配漏元素/重复元素导致越界或 NaN；
  4. 整行装不进单个 CTA 仍强行 `wave1`；
  5. masked softmax 忽略 mask 全 false/全 -inf 分支。
- **验证建议**：覆盖 `N = 255/256/257/1023/1024/1025`、`dim = 31/32/33/49/64/65/128`；对 1-pass 与 2-pass 在偏移/长行输入上对比 float64 参考；检查越界哨兵与 NaN 行。
- 本卡来源为本地源仓 Markdown，只有路径、SHA-256 与行段；无编译/实测。

## 相关卡

- [vpt-row-norm-softmax-dispatch](vpt-row-norm-softmax-dispatch.md)：PPL/Torch 内核名、Host 阈值与 64-lane 分配算术。
- [layernorm](../operators/layernorm.md)、[rmsnorm](../operators/rmsnorm.md)、[wave-reduction](wave-reduction.md)、[reduction-bottleneck](../runbooks/reduction-bottleneck.md)。
