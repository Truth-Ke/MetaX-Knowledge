---
type: Concept
title: Adapter Memory
description: 多租户 LoRA 适配器显存管理：槽位尺寸/最大 rank 放大公式、LRU/FIFO 驱逐、异步加载重叠与 SGLang v0522 内存池/驱逐/重叠装载源码定位。
tags:
- task.optimization
- topic.memory
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-mempool-init
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/mem_pool.py#L208-L245
  locator: python/sglang/srt/lora/mem_pool.py#L208-L245
  role: primary
- key: sglang-mempool-prepare
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/mem_pool.py#L782-L864
  locator: python/sglang/srt/lora/mem_pool.py#L782-L864
  role: primary
- key: sglang-eviction
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/eviction_policy.py#L47-L139
  locator: python/sglang/srt/lora/eviction_policy.py#L47-L139
  role: primary
- key: sglang-overlap
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/lora_overlap_loader.py#L37-L98
  locator: python/sglang/srt/lora/lora_overlap_loader.py#L37-L98
  role: primary
- key: sglang-lora-args
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/lora.py#L38-L70
  locator: python/sglang/srt/arg_groups/fields/lora.py#L38-L70
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/adapter.py
  role: evidence
  locator: adapter_memory
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/adapter-serving/adapter-memory.md
  locator: knowledge/generic/mechanisms/adapter-serving/adapter-memory.md
  role: reference
aliases:
- mechanism.adapter-serving.memory
- LoRA residency
- adapter cache
- LoRA eviction
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: adapter-mem-sizing
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: adapter_memory
  note: 单层/适配器/槽位池按最大 rank 预分配的字节公式与加载代价；数值算例由脚本断言。
- id: adapter-mem-sglang-pool
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-mempool-init
  - sglang-mempool-prepare
  - sglang-eviction
  - sglang-lora-args
  locator: mem_pool.py:208-245,782-864; eviction_policy.py:47-139; fields/lora.py:38-70
  note: 槽位池区分基座 None 与空槽；驱逐排除在用/pinned；LRU/FIFO 与槽位参数可配。
- id: adapter-mem-overlap
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-overlap
  - derivation
  locator: lora_overlap_loader.py:37-98
  note: 异步加载以事件同步并在消费流等待；槽位满/竞态/rank 尾部清零是主要失效点。
---
## 问题与边界

一个基座模型服务大量 LoRA 适配器时，全部驻留 GPU 会挤压 KV 容量，按请求现加载会把 H2D 拷贝与同步暴露在关键路径，驱逐错误适配器又会让下一请求变成 miss。常见症状：`max_loras`/`max_loras_per_batch` 增大后 KV 容量下降、某适配器首次使用 TTFT 尖峰、吞吐随适配器多样性抖动。本卡讨论显存驻留与驱逐策略；批内多适配器如何分段计算由异构批处理卡解释。

## 第一性原理与公式

对一个在 \(d_{in}\) 输入、\(d_{out}\) 输出上施加 rank \(r\) 的 LoRA，单个线性层增量矩阵内存（bf16 即 2 B）：

\[
Bytes_{layer}=r(d_{in}+d_{out})b
\]

若目标层集合有 \(M\) 个模块、跨 \(L\) 层，则单适配器约 \(L\cdot M\cdot r(d_{in}+d_{out})b\)。运行时槽位池按部署内**最大 rank** \(r_{max}\) 预分配：

\[
Bytes_{pool}=K_{slot}\cdot L\cdot M\cdot r_{max}(d_{in}+d_{out})b
\]

即使平均 rank 很小，只要存在一个高 rank 适配器，每个槽位都按 \(r_{max}\) 付费。这是 rank 异质性的主要隐性成本。

一次从宿主到设备的加载时间：
\[
t_{load}\approx\frac{Bytes_{adapter}}{BW_{H2D}}+t_{sync}
\]
若 \(t_{load}\) 不能与先前计算重叠，就加到该适配器首个请求的 TTFT；若能通过异步流在首个使用前完成，则只消耗设备带宽/显存，不暴露同步等待。

缓存目标：在 \(K_{slot}\) 固定下最大化命中率。对平稳且具时间局部性的请求分布，LRU 近似最优；对一次性扫描/循环模式，LRU 可能持续抖动，FIFO 或路由固定适配器可减轻。缺页代价 \(t_{load}\) 乘以期望 miss 率即为平均加载开销；只有在 \(miss\cdot t_{load}\) 低于为保容量而牺牲的 KV 并发收益时，减少槽位才划算。

## 数值算例

设 \(d_{in}=d_{out}=4096\)、\(r=16\)、bf16、每层 4 个目标模块、32 层：

- 单层：\(16\times(4096+4096)\times2=262144\) B=256 KiB；
- 单适配器：\(256\text{ KiB}\times4\times32=32\) MiB；
- 若 `max_loras_per_batch=8` 且部署有 rank-64 适配器，槽位按 64 预分配：\(8\times32\text{ MiB}\times(64/16)=1024\) MiB=1 GiB，是全部 rank-16 时的 4 倍；
- 假设 H2D 链路 25 GB/s，加载 32 MiB 约 1.342 ms；若 80% 请求命中 4 个热适配器、20% miss 且串行加载，平均追加约 \(0.2\times1.342=0.268\) ms（未细分到请求长度，仅示意）。
- 若总槽位从 8 降到 4 以换回 16 MiB×? 的 KV 容量（取决于 rank 与模块数），需比较新增 miss 的加载开销与 KV 并发带来的收益。

以上由 `adapter.py::adapter_memory` 断言核对。

## 机制与不变量

- **设备槽位池 vs 宿主注册表**：设备侧保留有限个可复用槽位；宿主侧按适配器 id 保存权重，是否设独立上限取决于实现。激活时将 A/B 因子写入槽位缓冲；小 rank 适配器必须清零或按 rank 间隔布局处理尾部，否则复用槽位会混入旧权重。
- **基座请求不是空槽**：基座（无适配器）是一个合法驻留身份，使用独立标记（如 `None`/哨兵）而不要把空槽当作基座；否则 eviction 与批映射会错位。
- **驱逐候选约束**：当前批次正在使用的适配器不能被驱逐；pinned 适配器也不能驱逐。池满时若候选只剩 pinned/在用，必须报错/拒绝而非默默覆盖。
- **确定性槽位分配**：张量并行各 rank 必须把同一适配器映射到相同槽位索引，否则同一 token 在不同 rank 使用不同适配器，输出分裂。批量准备时按稳定顺序排序适配器 id 是实现跨 rank 一致的常用方法。
- **异步重叠加载**：在独立流上发起 H2D，记录事件；完成后在消费流等待事件并纳入可用集合。加载中或已完成的适配器必须被 `validate` 计入容量，避免刚载完就被兄弟加载驱逐。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `LoRAMemoryPool` 为每个目标模块维护 A/B 缓冲列表与 `uid_to_buffer_id`、`buffer_id_to_uid`；空槽用 `EMPTY_SLOT` 哨兵，注释特别说明 `None` 是合法 uid（基座），不能当空槽：`python/sglang/srt/lora/mem_pool.py:208-245`。
- `prepare_lora_batch` 在当前池中安排适配器、跳过 pinned、优先空槽，池满时在排除在用与 pinned 后按策略驱逐；找不到槽位时抛错提示 active/pinned 数需小于 `max_loras_per_batch`：`python/sglang/srt/lora/mem_pool.py:782-864`。
- 驱逐策略实现（LRU/FIFO 选择）：`python/sglang/srt/lora/eviction_policy.py:47-139`。
- 异步重叠加载器 `try_overlap_load_lora`：先 draining 已完成事件，检查 LOADING/LOADED/NOT_LOADED 状态，在加载流上抓取新适配器并记录事件；完成后在消费流 `wait_event` 才删除待加载记录：`python/sglang/srt/lora/lora_overlap_loader.py:37-98`。
- 参数：`enable_lora_overlap_loading`、`max_lora_rank`（未指定时可由 `--lora-paths` 推断）、`max_loaded_loras`（要求 ≥`max_loras_per_batch`）、`max_loras_per_batch`（默认 8，含基座请求）、`lora_eviction_policy`（`lru`/`fifo`）：`python/sglang/srt/arg_groups/fields/lora.py:38-70`。

## 失效模式与反例

- **"No available buffer slots"**：并发适配器工作集超过 `max_loras_per_batch`，或 pinned 适配器占满槽位；提高槽位会占用 KV 显存，需绑定容量规划。
- **首次使用 TTFT 尖峰**：适配器未在宿主缓存或未开启重叠加载；预热/异步加载可隐藏，但不能隐藏"同一步必须立即使用且尚未加载完"的依赖。
- **GPU 显存随适配器总数线性增长**：实际是 `max_lora_rank`/per-batch 槽位过大，不是宿主注册表本身；检查是否被单个高 rank 适配器放大。
- **槽位复用后输出错误**：小 rank 适配器尾部未清零或使用旧权重；尤其发生在先载入高 rank、后载入低 rank 到同一槽位时。
- **pinned 适配器导致饥饿/报错**：pinned 不可驱逐是有意语义；但 pinned 数接近槽位数会让其他请求无法准入，这不是驱逐策略 bug。
- **异步加载竞态**：未在消费流插入 event 等待就读缓冲，或把 LOADING 中的适配器当可用；源码通过状态检查与事件同步避免。

## 未验证项与限制

本卡不声明 SGLang 文档中任何延迟加速百分比，也未跑多适配器基准；数值为参数化推导。vLLM 的 LoRA 模型管理器行号未在本地固定源码核验，不纳入证据；不同版本/后端的槽位与对齐细节可能不同。

## 相关概念

- [Heterogeneous Adapter Batching](heterogeneous-batching.md)
- [Distributed Adapter Serving](distributed-adapters.md)
- [Tenant Isolation](tenant-isolation.md)
- [GPU Memory Planning](../weight-memory/gpu-memory-planning.md)
- [Cache State Metrics](../observability/cache-state-metrics.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.adapter-serving.memory`（`knowledge/generic/mechanisms/adapter-serving/adapter-memory.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
