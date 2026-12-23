# 通信（Communication）

<!-- BEGIN MANAGED NAVIGATION -->
本主题覆盖并行切分产生的通信原语、集合算法与互连瓶颈，以及通信和计算重叠的建模方式。

> 状态（含子目录）：稳定版（stable）5 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 原语、集合算法与互连

#### 稳定版（stable）
- [Communication Primitives](communication-primitives.md)
- [Collective Algorithms](collective-algorithms.md)
- [Interconnect and Network](interconnect-network.md)

### 通信代价与计算重叠

#### 稳定版（stable）
- [Communication Cost Model](communication-cost.md)
- [Communication/Compute Overlap](communication-overlap.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [Collective Algorithms](collective-algorithms.md) — 集合通信算法组合：ring/tree/one-shot/two-shot 的轮数、每 rank 字节与消息大小交叉点；SGLang v0522 custom AR v2、MSCCL++ 调优配置与分派条件源码定位。 (`inference/shared/concepts/communication/collective-algorithms`, stable)
- [Communication Cost Model](communication-cost.md) — 通信代价模型：集合通信与 KV 交接的延迟/字节/重叠建模、SGLang v0522 传输字节与速度指标记账复核（含状态/副本因子）及 staging 请求数优化。 (`inference/shared/concepts/communication/communication-cost`, stable)
- [Communication/Compute Overlap](communication-overlap.md) — 通信与计算重叠：理想/真实重叠公式、SM 争用与事件交接代价、适用区间 K/C∈[0.5,2]；SGLang v0522 TBO/SBO 开关、SBO 变体条件与预填充传输源码定位。 (`inference/shared/concepts/communication/communication-overlap`, stable)
- [Communication Primitives](communication-primitives.md) — 集合通信原语表：all-reduce/reduce-scatter/all-gather/broadcast/all-to-all/send-recv 的字节与轮数、时间下界；SGLang v0522 coordinator 分派与 all-to-all/all-gather 实际路径修正。 (`inference/shared/concepts/communication/communication-primitives`, stable)
- [Interconnect and Network](interconnect-network.md) — 互连与网络代价：路径瓶颈带宽、逐跳延迟、GPUDirect 与主机中转差值、P2P 非传递性与拓扑对算法选择；SGLang v0522 P2P/NVLink 探测、PCIe-IPC 与 Mooncake 传输源码定位。 (`inference/shared/concepts/communication/interconnect-network`, stable)
<!-- END GENERATED INDEX -->
