# KV Cache 与状态管理

<!-- BEGIN MANAGED NAVIGATION -->
本主题覆盖 KV Cache 与循环状态的完整生命周期：分配与淘汰、前缀复用、布局与量化、混合状态，以及卸载分层和跨节点传输。

> 状态（含子目录）：稳定版（stable）10 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 生命周期、分页分配与前缀复用

#### 稳定版（stable）
- [Request KV Lifecycle](kv-lifecycle.md)
- [Paged KV Allocation](paged-kv-allocation.md)
- [Prefix Cache and Radix Tree](prefix-cache.md)
- [Eviction and Admission](eviction-admission.md)

### 布局、量化与混合/循环状态

#### 稳定版（stable）
- [KV Layout and Addressing](kv-layout-addressing.md)
- [KV Quantization](kv-quantization.md)
- [Hybrid KV and Recurrent State](hybrid-state.md)
- [Recurrent State Pool](recurrent-state-pool.md)

### 卸载分层与传输连接器

#### 稳定版（stable）
- [KV Offload and Tiering](cache-offload-tiering.md)
- [KV Transfer and Connector](kv-transfer-connector.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [KV Offload and Tiering](cache-offload-tiering.md) — KV 分层卸载：HBM L1、主机内存 L2、远端存储 L3 的容量/带宽/重算代价权衡，写穿与回填策略、预取与命中路径；SGLang v0522 HiCache 层级与参数源码定位。 (`inference/shared/concepts/kv-cache-state/cache-offload-tiering`, stable)
- [Eviction and Admission](eviction-admission.md) — KV 驱逐与准入：LRU/LFU/FIFO/MRU/FILO/priority/TLRU/SLRU 优先级语义、锁引用与可驱逐叶节点、低水位准入与容量守恒；SGLang v0522 evict_policy 与 radix_cache evict 源码定位。 (`inference/shared/concepts/kv-cache-state/eviction-admission`, stable)
- [Hybrid KV and Recurrent State](hybrid-state.md) — 混合模型缓存状态：全注意力 KV、滑动窗口 SWA 与 Mamba/线性注意力状态在统一前缀树中的组件化存储、按组件驱逐与写时复制；SGLang v0522 UnifiedRadixCache 与树组件源码定位。 (`inference/shared/concepts/kv-cache-state/hybrid-state`, stable)
- [KV Layout and Addressing](kv-layout-addressing.md) — KV 布局与寻址：逻辑 [L,B,H,N,C] 与 NHD/HND 地址、页连续性/连续段与块表寻址；SGLang v0522 layout 选择、索引翻译空间与 transfer 索引翻译源码定位。 (`inference/shared/concepts/kv-cache-state/kv-layout-addressing`, stable)
- [Request KV Lifecycle](kv-lifecycle.md) — 请求 KV 生命周期：页引用计数/容量守恒/先写后读与复用不变量、抢占重算与主机恢复代价；SGLang v0522 ReqKvInfo、release_kv_cache、请求槽池与批量释放源码定位。 (`inference/shared/concepts/kv-cache-state/kv-lifecycle`, stable)
- [KV Quantization](kv-quantization.md) — KV 量化：BF16/FP8/FP4 字节与 scale 开销、量化粒度与舍入误差、上下文误差累积边界；SGLang v0522 kv_cache_dtype 解析、量化缓冲与 FP4/MXFP8 池源码定位。 (`inference/shared/concepts/kv-cache-state/kv-quantization`, stable)
- [KV Transfer and Connector](kv-transfer-connector.md) — KV 传输与连接器：PD 分离下的传输状态机、发送/接收/管理器抽象、完成轮询与缓冲释放条件、带宽共享与流水重叠；SGLang v0522 disaggregation base conn 与 NIXL/Mooncake 后端及 connector 目录区分。 (`inference/shared/concepts/kv-cache-state/kv-transfer-connector`, stable)
- [Paged KV Allocation](paged-kv-allocation.md) — 分页 KV 分配：连续预留 vs 分页容量、尾部碎片与块表间接寻址；SGLang v0522 PagedTokenToKVPoolAllocator、页对齐分配、请求槽写入与分配接口源码定位。 (`inference/shared/concepts/kv-cache-state/paged-kv-allocation`, stable)
- [Prefix Cache and Radix Tree](prefix-cache.md) — 前缀缓存与基数树：精确 token 前缀命中条件、节省计算/KV 与哈希碰撞/命名空间风险；SGLang v0522 RadixKey/RadixCache match_prefix/insert/evict/lock_ref 源码定位。 (`inference/shared/concepts/kv-cache-state/prefix-cache`, stable)
- [Recurrent State Pool](recurrent-state-pool.md) — 循环状态池：Mamba2/GDN/KDA 的每请求固定大小槽位、槽 0 保留、int8 检查点池与写时复制恢复、容量与重算代价；SGLang v0522 MambaPool、MambaCheckpointPool、MambaSlotAllocator 源码定位。 (`inference/shared/concepts/kv-cache-state/recurrent-state-pool`, stable)
<!-- END GENERATED INDEX -->
