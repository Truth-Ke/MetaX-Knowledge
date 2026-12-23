# 适配器服务（Adapter Serving）

<!-- BEGIN MANAGED NAVIGATION -->
本主题汇总多适配器服务场景下的显存占用、分布式部署、异构批处理与租户隔离概念。

> 状态（含子目录）：稳定版（stable）4 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 适配器资源与隔离

#### 稳定版（stable）
- [Adapter Memory](adapter-memory.md)
- [Tenant Isolation](tenant-isolation.md)

### 适配器并行与批处理

#### 稳定版（stable）
- [Distributed Adapter Serving](distributed-adapters.md)
- [Heterogeneous Adapter Batching](heterogeneous-batching.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [Adapter Memory](adapter-memory.md) — 多租户 LoRA 适配器显存管理：槽位尺寸/最大 rank 放大公式、LRU/FIFO 驱逐、异步加载重叠与 SGLang v0522 内存池/驱逐/重叠装载源码定位。 (`inference/shared/concepts/adapter-serving/adapter-memory`, stable)
- [Distributed Adapter Serving](distributed-adapters.md) — 分布式 LoRA 适配器放置：列/行并行切分规则、完全切分与副本的内存/通信折中、SGLang v0522 按有效 TP 组切分与 DP attention 限制源码定位。 (`inference/shared/concepts/adapter-serving/distributed-adapters`, stable)
- [Heterogeneous Adapter Batching](heterogeneous-batching.md) — 多 LoRA 异构批处理：分段 SGMV/CSGMV 的 token 重排、CSR 段边界与启动开销模型；SGLang v0522 批描述符、置换、分块分段实现定位。 (`inference/shared/concepts/adapter-serving/heterogeneous-batching`, stable)
- [Tenant Isolation](tenant-isolation.md) — 多租户适配器隔离：缓存键命名空间（adapter/lora_id、cache_salt）、槽位公平与饥饿排空、引用计数卸载竞态；SGLang v0522 源码定位与限制。 (`inference/shared/concepts/adapter-serving/tenant-isolation`, stable)
<!-- END GENERATED INDEX -->
