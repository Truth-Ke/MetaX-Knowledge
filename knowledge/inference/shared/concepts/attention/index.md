# 注意力（Attention）

<!-- BEGIN MANAGED NAVIGATION -->
本主题从算法、架构到内核实现与数据布局梳理注意力机制；具体框架后端与硬件适配另见各技术栈指南。

> 状态（含子目录）：稳定版（stable）5 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 算法与架构

#### 稳定版（stable）
- [Attention Algorithms](attention-algorithms.md)
- [Attention Architectures](attention-architectures.md)

### 后端分派、内核与布局

#### 稳定版（stable）
- [Attention Backend Dispatch](attention-backend-dispatch.md)
- [Attention Kernel Families](attention-kernels.md)
- [Attention Data Layout](attention-data-layout.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [Attention Algorithms](attention-algorithms.md) — 注意力算法：online softmax 递推与 LSE 合并推导、decode 访存下界与 split-KV 部分输出权衡；SGLang v0522 Triton extend/decode 分块、split 计数与 merge_state 源码定位。 (`inference/shared/concepts/attention/attention-algorithms`, stable)
- [Attention Architectures](attention-architectures.md) — 注意力架构对比：MHA/GQA/MQA/MLA 的 KV 字节公式与读写强度、SWA/线性/稀疏注意力边界；SGLang v0522 RadixAttention、DeepSeek MLA、DSA 索引器与混合线性后端源码定位。 (`inference/shared/concepts/attention/attention-architectures`, stable)
- [Attention Backend Dispatch](attention-backend-dispatch.md) — 注意力后端分派：约束满足+优先级排序模型、校验维度与 head-dim 门控；SGLang v0522 注册表、MLA/非 MLA 类分叉、默认启发式与 prefill/decode 分离源码定位。 (`inference/shared/concepts/attention/attention-backend-dispatch`, stable)
- [Attention Data Layout](attention-data-layout.md) — 注意力 KV 数据布局：5D 逻辑张量与 NHD/HND/vectorized_5d 寻址公式、page/head 折叠与对齐约束、K/V 融合与请求表；SGLang v0522 池布局与 forward 元数据源码定位。 (`inference/shared/concepts/attention/attention-data-layout`, stable)
- [Attention Kernel Families](attention-kernels.md) — 注意力内核家族：阶段/寻址/并行切分/dtype 四维决策、prefill tile 与 decode split 几何、部分输出与 page 约束；SGLang v0522 Triton/FlashAttention/FlashInfer/FlashMLA/DSA/合并工具源码定位。 (`inference/shared/concepts/attention/attention-kernels`, stable)
<!-- END GENERATED INDEX -->
