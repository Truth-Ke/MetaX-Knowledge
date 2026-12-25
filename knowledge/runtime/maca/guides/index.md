# Runtime 指南

<!-- BEGIN MANAGED NAVIGATION -->
本页提供 Runtime 调用顺序总览与跨卡阅读路径；API 细节、返回码与反例以对应 API 卡和固定来源为准。

> 状态（含子目录）：稳定版（stable）1 张 · 草稿（draft）3 张 · 已废弃（deprecated）0 张。

## 主题导航

### 调用顺序与边界

#### 稳定版（stable）
- [MACA Runtime API 调用顺序与边界（C500，MACA 3.10.1.11）](runtime-api-overview.md)

### MACA Runtime 编程范式（maca-samples，draft）

#### 草稿（draft）
- [maca-samples 运行时惯用法：IPC 跨进程、Graph/Stream Capture、MCRTC 与多卡 MCCL/MPI 样例](maca-samples-runtime-ipc-graph-mcrtc-and-multigpu-idioms.md)

### 图捕获、内存池/VMM/IPC 与运行时机制

#### 草稿（draft）
- [mcGraph 捕获、重放、动态更新与跨流 fork/join：MACA 流捕获语义、图私有内存池与在线服务捕获陷阱](mcgraph-capture-replay-update-and-cross-stream.md)
- [MACA 内存池与 IPC：pinned/unified 主机内存、SOMA 流有序分配、VMM 预留映射、cumem 睡眠与 P2P 句柄](maca-memory-pool-vmm-pinned-unified-and-ipc.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [MACA 内存池与 IPC：pinned/unified 主机内存、SOMA 流有序分配、VMM 预留映射、cumem 睡眠与 P2P 句柄](maca-memory-pool-vmm-pinned-unified-and-ipc.md) — 固定源码审计 MACA 内存路径：maca-samples pinnedMemory/unifiedMemory/soma/asyncExec/simpleIPC/singleProcessMultiGpus/simpleMultiGpusProcess 的 API 序列与生命周期；mcPytorch CachingHostAllocator/CUDAMallocAsyncAllocator/ExpandableSegment/MemPool 的 pinned、SOMA、migrate 与 VMM 实现及 MACA 开关；vLLM-metax cumem_allocator.cpp/cumem.py/sleep_mode_backend 的 mcMemCreate/Export/Import/Map/Unmap/Release 与睡眠唤醒；SGLang peer_kv.py 单节点 VMM alias 与 dcp_peer_merge_maca.py IPC；mcoplib 的 mcIpcOpenMemHandle flag 差异与 close 跨进程死锁记录；列出边界、失败路径与未上机项；status draft。 (`runtime/maca/guides/maca-memory-pool-vmm-pinned-unified-and-ipc`, draft)
- [maca-samples 运行时惯用法：IPC 跨进程、Graph/Stream Capture、MCRTC 与多卡 MCCL/MPI 样例](maca-samples-runtime-ipc-graph-mcrtc-and-multigpu-idioms.md) — 固定源码 maca-samples@e6de14cc 的运行时 API 审计：0_Introduction 下 Graph 显式 API 与 stream capture、simpleIPC 的 mcIpcMemHandle/mcIpcEventHandle + 64 MiB 轮转、singleProcessMultiGpus 实际使用 MCCL 组通信、simpleMultiGpusProcess 的 MPI 进程仅作启动器且按流重置 errors、vectorAdd_mcrtc 的 bitcode 编译/模块加载及泄漏、asyncExec/asyncMemcpy/asyncMemset 的流有序分配器与非对齐 memset、profilerScope 的 mcProfilerStart/Stop 与 mcProfiler.json；列出每个样例的同步协议、边界与反例；status draft，源码核验、未上机。 (`runtime/maca/guides/maca-samples-runtime-ipc-graph-mcrtc-and-multigpu-idioms`, draft)
- [mcGraph 捕获、重放、动态更新与跨流 fork/join：MACA 流捕获语义、图私有内存池与在线服务捕获陷阱](mcgraph-capture-replay-update-and-cross-stream.md) — 基于固定源码的 mcGraph/MACA Graph 语义卡：maca-samples 的显式节点图与 mcStreamBeginCapture/EndCapture 跨流 fork/join、捕获模式严格性（global/thread_local/relaxed）、mcGraphInstantiate/mcGraphLaunch/mcGraphExecUpdate 边界、图私有内存池与捕获期延迟释放、mcPytorch CUDAGraph 的 MACA 环境开关与版本 workaround、vLLM-metax 解码重放/元数据图与编码器图捕获、SGLang 全套图 runner/glue graph/exec dedup 的禁用原因，以及主机同步、捕获内分配与冻结元数据缓冲区等在线服务陷阱；status draft，源码核验、未上机。 (`runtime/maca/guides/mcgraph-capture-replay-update-and-cross-stream`, draft)
- [MACA Runtime API 调用顺序与边界（C500，MACA 3.10.1.11）](runtime-api-overview.md) — 从设备查询与设置默认设备、内存分配/拷贝、流与事件依赖、内核启动到错误检查与释放的调用顺序；汇总安装头文件 3.10.1.11 的签名行段与哈希、固定 maca-samples 调用形态、C500 最小 smoke 观测及失败/反例。 (`runtime/maca/guides/runtime-api-overview`, stable)
<!-- END GENERATED INDEX -->
