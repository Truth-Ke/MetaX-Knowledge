---
type: Concept
title: Memory Hierarchy
description: 推理显存层级、KV/权重容量恒等式、页分配碎片与带宽/恢复重算边界；附 SGLang v0522 池容量计算与统一混合池开关的源码定位。
tags:
- task.design
- topic.memory
- topic.architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-model-runner
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/model_runner.py#L955-L975
  locator: python/sglang/srt/model_executor/model_runner.py#L955-L975
  role: primary
- key: sglang-pool-base
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L183-L221
  locator: python/sglang/srt/model_executor/pool_configurator.py#L183-L221
  role: primary
- key: sglang-pool-default
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L228-L275
  locator: python/sglang/srt/model_executor/pool_configurator.py#L228-L275
  role: primary
- key: sglang-cell-size
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L337-L380
  locator: python/sglang/srt/model_executor/pool_configurator.py#L337-L380
  role: primary
- key: sglang-pool-calc
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L641-L652
  locator: python/sglang/srt/model_executor/pool_configurator.py#L641-L652
  role: primary
- key: sglang-unified
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L842-L867
  locator: python/sglang/srt/model_executor/pool_configurator.py#L842-L867
  role: primary
- key: sglang-sched-args
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L27-L30
  locator: python/sglang/srt/arg_groups/fields/schedule.py#L27-L30
  role: primary
- key: sglang-mem-args
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/memory.py#L78-L85
  locator: python/sglang/srt/arg_groups/fields/memory.py#L78-L85
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/fundamentals.py
  role: evidence
  locator: memory_hierarchy
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/concepts/memory-hierarchy.md
  locator: knowledge/generic/concepts/memory-hierarchy.md
  role: reference
aliases:
- mechanism.fundamentals.memory-hierarchy
- GPU memory tiers
- HBM/SRAM/DRAM hierarchy
- KV memory budget
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: memory-capacity-bandwidth
  kind: doc
  section: 第一性原理与容量/带宽公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: memory_hierarchy
  note: KV 字节恒等式、页碎片、解码访存强度及恢复/重算盈亏平衡带宽；算例由脚本断言。
- id: memory-sglang-pool
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-model-runner
  - sglang-pool-base
  - sglang-pool-default
  - sglang-pool-calc
  - sglang-cell-size
  locator: model_runner.py:955-975; pool_configurator.py:183-221,337-380,641-652
  note: 池配置由 cell_size 与页对齐决定，SWA 池有启动期最小容量校验。
- id: memory-uniform-hybrid
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-unified
  - sglang-mem-args
  - derivation
  locator: pool_configurator.py:842-867; fields/memory.py:78-85
  note: 统一混合池需显式启用并满足后端约束；否则独立池容量不能互借。
---
## 问题与边界

"显存问题"至少有三类不同症状：启动即 OOM（权重、激活与图捕获占用超过预算）；并发远低于预期时 KV 耗尽（容量与页粒度）；上下文变长后解码变慢（KV 带宽而非容量）。推理引擎需要在 Hopper/任意 GPU 上统一规划：寄存器/共享内存 → L2 → HBM → 宿主 DRAM → 远端/NVMe 层级，并区分静态规划与动态分页。本卡给出容量与带宽恒等式及边界条件。

## 第一性原理与容量/带宽公式

层级由快到慢、由小到大：SM 寄存器与共享内存（内核 tile）、L2（跨 SM 共享）、HBM（权重、KV、激活、workspace、图池）、宿主 pinned DRAM（KV/权重暂存、IPC 缓冲）、远端或 NVMe（分层 KV）。关键容量：

\[
KV_{token}^{dense}=2\cdot L\cdot H_{kv}\cdot d_{head}\cdot b_{kv},\qquad
KV_{token}^{MLA}=L\cdot(d_{c}+d_{rope})\cdot b_{kv}
\]

\[
Weight_{bytes}=P\cdot b_w,\quad
Budget=W+KV_{pool}+Act+Workspace+Graph+Comm
\]

\[
N_{tokens}^{max}=\left\lfloor\frac{Budget_{avail}}{KV_{token}}\right\rfloor_{page}
\]

页分配引入内部碎片：若页大小 \(p\) 个 token、请求有效长度 \(s\)，最后一个页最多浪费 \(p-1\) 个 token，最坏比例 \((p-1)/s\)，平均约 \((p-1)/(2s)\)。当 \(s\ll p\) 时碎片不可忽略；长序列下可忽略。

解码步的 HBM 读取量近似：

\[
Read_{step}\approx P\cdot b_w+B\cdot S\cdot KV_{token}
\]

算术强度 \(AI=2PB/Read_{step}\)；若 \(AI\) 低于机器 ridge point（峰值 FLOPS / HBM 带宽），解码是访存受限而非算力受限。上下文 \(S\) 增长会推高 KV 读取项，放大带宽压力。

层级间搬移的盈亏平衡：重算 \(S\) 个 token 代价约 \(2PS/F\)，从某层恢复代价约 \(S\cdot KV_{token}/BW\)；恢复更优当且仅当：

\[
\frac{KV_{token}}{BW}<\frac{2P}{F}\iff BW>\frac{KV_{token}\cdot F}{2P}
\]

这说明只有当层间带宽超过阈值且前缀可复用时，卸载/分层缓存才划算；否则重算更快。

## 数值算例

取 GQA 模型：\(L=32,H_{kv}=8,d_{head}=128,b_{kv}=2\) B → \(KV_{token}=2\times32\times8\times128\times2=131072\) B=128 KiB/token。

- 上下文 8192 → 单请求 KV=1 GiB；若 KV 池可用 24 GiB，则最多 196608 个 token、约 24 个 8192-长并发请求。
- 页大小 16 token：100 token 请求最坏浪费 15/100=15%，平均 7.5%；8192 token 请求最坏仅 15/8192=0.183%，因此小页对短请求重要。
- 解码读取：7B bf16 权重 14 GB；批 16、上下文 4096 的 KV 读取 \(16\times4096\times128\text{ KiB}=8.59\) GB，每步总读取 22.59 GB；每步算力 \(2\times7e9\times16=2.24e11\) FLOPs → \(AI\approx9.92\) FLOP/B，远低于 300 TFLOP/s÷2 TB/s=150 的 ridge point，故访存受限。
- 恢复 vs 重算：以 \(F=300\) TFLOP/s、\(KV_{token}=128\) KiB 计算，平衡带宽 \(BW^*=2.8087\) GB/s；在 25 GB/s 链路上恢复 1 token 约 5.243 us，重算约 46.67 us，恢复占优；若链路带宽低于 2.81 GB/s（或前缀不可复用），重算更优。

以上由 `fundamentals.py::memory_hierarchy` 断言核对。

## 机制与边界

- **静态规划 + 动态分页**：启动时扣除权重、峰值激活、图捕获与通信缓冲，将剩余预算换算为固定 token/页数；运行时按请求从空闲池分配、映射逻辑位置到物理槽，结束/抢占/驱逐时归还。
- **分层扩展**：HBM 之外的缓存保留可复用前缀副本；是否命中不仅看容量，还要看恢复传输是否与计算重叠、链路是否达到上述平衡带宽。
- **混合池的容量割裂**：全注意力与滑动窗口/Mamba 状态若独立分池，某一池空闲不能借给另一池；统一内存模式用共享字节预算动态切分，但需后端支持。
- **模型追加项**：投机解码草稿、索引器（indexer）、多模态/混合层都会改 `cell_size`；容量估算必须把每 token 每层所有池相加，不能只算主 KV。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `ModelRunner.alloc_memory_pool` 调用 KV 配置器，保存 `max_total_num_tokens`、`max_running_requests`、请求槽池与 KV 池/分配器：`python/sglang/srt/model_executor/model_runner.py:955-975`。
- `MemoryPoolConfigurator` 基类定义可用字节与页参数接口，并有 SWA 池最小可行性校验（`sliding_window_size + page_size >= swa_tokens` 时拒绝启动而非空转）：`python/sglang/srt/model_executor/pool_configurator.py:183-221`。
- `DefaultPoolConfigurator.__init__` 计算 `_cell_size = _compute_cell_size(...)` 并计入固定 scratch 开销；`_compute_cell_size` 按 MLA/MHA、层数、KV dtype、attention TP/DCP 等推导每 token 字节：`python/sglang/srt/model_executor/pool_configurator.py:228-275`、`python/sglang/srt/model_executor/pool_configurator.py:337-380`。
- 标准池 `calculate_pool_sizes`：先扣 `_fixed_overhead_bytes`，再 `available_bytes // cell_size` 并向下对齐页：`python/sglang/srt/model_executor/pool_configurator.py:641-652`。
- 统一混合池通过 `_max_unified_full_tokens` 搜索能同时容纳全注意力与 SWA 的页容量：`python/sglang/srt/model_executor/pool_configurator.py:842-867`。
- 参数语义：`mem_fraction_static`（静态内存比例，OOM 时可调小）：`python/sglang/srt/arg_groups/fields/schedule.py:27-30`；`enable_unified_memory`（用单一字节缓冲动态切分混合子池，需 stride-aware attention/linear-attention/Mamba 后端并校验 PD/投机配置）：`python/sglang/srt/arg_groups/fields/memory.py:78-85`。

## 失效模式与反例

- **启动 OOM**：权重+激活+图池已超预算；调小 `mem_fraction_static` 只降低请求预算，不能凭空增加余量，应减图捕获/批 token 上限或换量化权重。
- **低并发 KV OOM**：核对 `KV_token` 是否漏算层/头/索引器/草稿，页大小与混合池是否割裂；不要把"权重装得下"误当"KV 装得下"。
- **上下文变长吞吐下降**：解码从权重受限转向 KV 带宽受限；只增容量不解决带宽，需减活跃 token、量化 KV 或优化访存。
- **高带宽链路假设错误**：跨节点/PCIe 链路低于盈亏平衡带宽时，卸载恢复比重算慢；命中缓存却更慢是合理反例，不是 bug。
- **页碎片反例**：短请求高并发下，16-token 页最坏浪费 15%，若长请求估算忽略了短请求混合负载会高估可承载并发。

## 未验证项与限制

数值均为解析算例，不对应任何已测硬件的容量或带宽；实际 `cell_size` 受 dtype、MLA 布局、并行策略与实现开销影响，应以固定版本源码与实测 profile 为准。本卡未给出任何性能加速比，也不声明特定 MACA 芯片的 HBM 规格。

## 相关概念

- [Paged KV Allocation](kv-cache-state/paged-kv-allocation.md)
- [Request KV Lifecycle](kv-cache-state/kv-lifecycle.md)
- [Prefix Cache and Radix Tree](kv-cache-state/prefix-cache.md)
- [KV Offload and Tiering](kv-cache-state/cache-offload-tiering.md)
- [GPU Memory Planning](weight-memory/gpu-memory-planning.md)
- [Latency, Throughput, Goodput](latency-throughput-goodput.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.fundamentals.memory-hierarchy`（`knowledge/generic/concepts/memory-hierarchy.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
