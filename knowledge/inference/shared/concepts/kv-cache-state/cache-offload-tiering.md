---
type: Concept
title: KV Offload and Tiering
description: KV 分层卸载：HBM L1、主机内存 L2、远端存储 L3 的容量/带宽/重算代价权衡，写穿与回填策略、预取与命中路径；SGLang v0522 HiCache 层级与参数源码定位。
tags:
- task.design
- topic.kv_cache
- topic.memory
- topic.data_movement
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-hicache-readme
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/README.md#L23-L71
  locator: python/sglang/srt/mem_cache/README.md#L23-L71
  role: primary
- key: sglang-hicache-args
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/memory.py#L106-L144
  locator: python/sglang/srt/arg_groups/fields/memory.py#L106-L144
  role: primary
- key: sglang-hicache-prefetch
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/memory.py#L145-L192
  locator: python/sglang/srt/arg_groups/fields/memory.py#L145-L192
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/kv_cache.py
  role: evidence
  locator: cache_offload_tiering
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kv-cache-state/cache-offload-tiering.md
  locator: knowledge/generic/mechanisms/kv-cache-state/cache-offload-tiering.md
  role: reference
aliases:
- mechanism.kv-cache-state.offload
- HiCache
- hierarchical cache
- CPU offload
- L2/L3 cache
- KV tiering
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: offload-cost-model
  kind: doc
  section: 第一性原理与代价模型
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: cache_offload_tiering
  note: 重算 vs 搬运交叉带宽、写穿流量与分层命中率公式；算例由脚本断言。
- id: offload-sglang-tiers
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-hicache-readme
  - sglang-hicache-args
  - sglang-hicache-prefetch
  locator: mem_cache/README.md:23-71; fields/memory.py:106-144; fields/memory.py:145-192
  note: HiCache L1/L2/L3 说明、容量/写策略/IO 后端与预取参数可定位。
- id: offload-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: cache_offload_tiering
  note: 带宽不足、写穿放大、预取反噬、布局碎片与在途释放竞态。
---
## 问题与边界

长上下文与高并发使可复用前缀的 KV 超过 HBM 容量。分层缓存把热数据放在设备 HBM（L1），温数据放主机内存（L2），冷数据放远端存储（L3，如文件、对象存储或分布式 KV）。卸载并非免费：每次换入/换出消耗 PCIe/网络带宽，且可能阻塞解码步或占用拷贝引擎。本卡推导何时卸载优于重算、写穿/写回与预取的代价，并定位 SGLang v0522 HiCache 的层级和参数。

## 第一性原理与代价模型

设单 token KV 体积为 \(v_{tok}\)（MHA：\(2L H_{kv}D b\)；MLA 更小）。命中 L2/L3 能省去重算前缀 \(T\) token 的 \(2P_{model}T\) FLOPs，代价是搬运 \(T v_{tok}\) 字节：

\[
T_{recompute}=\frac{2P_{model}T}{F},\qquad
T_{move}=\frac{T v_{tok}}{BW},\qquad
BW_{cross}=\frac{v_{tok}F}{2P_{model}}
\]

只有 \(BW>BW_{cross}\)（且暴露延迟被掩盖）时搬运才划算。写穿（write-through）在生成新 token 时同步/异步把 KV 也写入 L2，保证 L2 立即可用但增加上行流量；写回（write-back）只在驱逐时写，省流量但增加驱逐延迟与脏页管理。选择性写穿只写可能复用的页，避免一次性请求污染 L2。预取（prefetch）在命中当前前缀之前异步加载下一段，用带宽换延迟；预取过多会挤占 L2 并造成无效流量。

容量约束近似：

\[
Cap_{L1}+Cap_{L2}+Cap_{L3}\ \text{覆盖工作集},\qquad
H_{total}=1-(1-H_{L1})(1-H_{L2})(1-H_{L3})
\]

## 数值算例

取 32 层、32 头、d=128、bf16：\(v_{tok}=2\times32\times32\times128\times2=524288\) B = 0.5 MiB/token。7B 模型（14B FLOPs/token）在 300 TFLOP/s 下重算单 token \(2\times14e9/300e12=93.33\ \mu s\)，对应交叉带宽 \(524288/93.33\mu s=5.617\) GB/s。有效带宽 20 GB/s 时搬运 1 GiB 需 53.69 ms；写穿 1024 个新 token 产生 512 MiB 上行，占 26.84 ms 带宽时间。设备池 1 GiB、`hicache_ratio=2` 时主机池 2 GiB。上述数值由 `kv_cache.py::cache_offload_tiering` 断言核对；它们只说明量级，真实写入是否与计算重叠决定暴露延迟。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 层级说明：`python/sglang/srt/mem_cache/README.md:23-71` 描述 L1 设备池（`device`）、L2 主机池（`pool_host`/`host`）与 L3 存储（`storage/`，含文件、NIXL、HF3FS、Mooncake 等实现）以及 `HostKVCache`、`HiCacheStorage` 的职责。
- 容量与开关：`python/sglang/srt/arg_groups/fields/memory.py:106-124` 定义 `hicache_ratio`、`hicache_size`、写策略 `write_back|write_through|write_through_selective`（默认 `write_through`）。
- IO 后端与主机内存布局：`fields/memory.py:125-144` 定义 `hicache_io_backend`（`direct`/`kernel` 及厂商扩展后端；具体枚举以固定版本源码为准）与 `hicache_mem_layout`（`layer_first`、`page_first`、`page_first_direct`、`page_first_kv_split`、`page_head` 等），影响拷贝实现与主机池布局连续性。
- 存储后端与预取：`fields/memory.py:145-192` 定义 `hicache_storage_backend`、预取策略与重试等参数；具体后端调度在 `mem_cache/hicache_storage.py` 等实现中。

## 失效模式与反例

- **带宽不足仍强行卸载**：PCIe/网络有效带宽低于 \(BW_{cross}\) 或拷贝与计算串行，命中恢复比重新预填充更慢。
- **写穿放大**：高并发短请求全量写穿，L2 带宽被一次性前缀占满，反而降低热前缀命中率；需选择性写穿或缩小写穿粒度。
- **预取反噬**：预取命中率低时浪费带宽并驱逐有用页；L2 容量小于工作集时抖动。
- **布局与拷贝碎片**：逐页小拷贝无法吃满 PCIe；`page_first` 类布局以连续大块传输换取更高有效带宽，但需要对应内核/拷贝路径支持。
- **一致性与在途引用**：请求释放时页仍被异步写回/预取读取会造成 use-after-free；需等待传输完成或按引用计数延迟释放。
- **L3 延迟长尾**：远端存储往返延迟远高于 HBM；同步等待 L3 会破坏 TPOT 稳定性，应只做后台预取或接受重算。

## 未验证项与限制

本卡未运行 HiCache 压测或带宽剖析，数值为解析推导；真实有效带宽、写策略调度细节以及各 L3 后端行为依赖具体硬件与配置。`mem_cache/README.md` 是源码内说明，具体类行号需在固定提交下查阅；不将任何后端可用性等同于 MetaX 硬件已验证。

## 相关概念

- [Prefix Cache and Radix Tree](prefix-cache.md)
- [Eviction and Admission](eviction-admission.md)
- [KV Transfer and Connector](kv-transfer-connector.md)
- [Paged KV Allocation](paged-kv-allocation.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kv-cache-state.cache-offload-tiering`（`knowledge/generic/mechanisms/kv-cache-state/cache-offload-tiering.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
