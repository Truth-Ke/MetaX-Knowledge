---
type: Concept
title: Communication Cost Model
description: 通信代价模型：集合通信与 KV 交接的延迟/字节/重叠建模、SGLang v0522 传输字节与速度指标记账复核（含状态/副本因子）及 staging 请求数优化。
tags:
- task.design
- topic.data_movement
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-base-conn
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/base/conn.py#L41-L48
  locator: python/sglang/srt/disaggregation/base/conn.py#L41-L48
  role: primary
- key: sglang-common-conn
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/common/conn.py#L2030-L2040
  locator: python/sglang/srt/disaggregation/common/conn.py#L2030-L2040
  role: primary
- key: sglang-replica
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/common/conn.py#L950-L972
  locator: python/sglang/srt/disaggregation/common/conn.py#L950-L972
  role: primary
- key: sglang-reqstats
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/req_time_stats.py#L963-L1005
  locator: python/sglang/srt/observability/req_time_stats.py#L963-L1005
  role: primary
- key: sglang-staging
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/common/staging_buffer.py#L1-L12
  locator: python/sglang/srt/disaggregation/common/staging_buffer.py#L1-L12
  role: primary
- key: sglang-dcp-pack
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/common/dcp_pack.py#L15-L37
  locator: python/sglang/srt/disaggregation/common/dcp_pack.py#L15-L37
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/fundamentals.py
  role: evidence
  locator: communication_cost_model
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/communication/communication-cost.md
  locator: knowledge/generic/mechanisms/communication/communication-cost.md
  role: reference
aliases:
- mechanism.communication.cost
- collective cost
- transfer cost
- bytes per token
- overlap ratio
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: ccm-handoff-overlap
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: communication_cost_model
  note: 交接字节/时间分解、重叠模型与请求数项推导；数值由脚本核对。
- id: ccm-sglang-accounting
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-base-conn
  - sglang-common-conn
  - sglang-replica
  - sglang-reqstats
  locator: base/conn.py:41-48; common/conn.py:950-972,2030-2040; req_time_stats.py:963-1005
  note: 字节记账包含 KV+状态并乘 MLA 副本因子；速度派生按 MiB/GiB 口径且缺项为 None。
- id: ccm-sglang-staging
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-staging
  - sglang-dcp-pack
  locator: staging_buffer.py:1-12; dcp_pack.py:15-37
  note: staging/DCP pack 降低 RDMA 请求数或整理目标连续块，不改变逻辑字节。
- id: ccm-failure-boundary
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  - sglang-reqstats
  locator: communication_cost_model; req_time_stats.py:963-1005
  note: 漏项、等待计入传输、排队/SM 争用与 K>=C 是模型失效边界。
---
## 问题与边界

改一个并行或传输开关前，需要判断某一步是计算受限还是通信受限。没有代价模型时，每次回退只能靠二分配置；有了模型才能先验判断哪个项主导、哪个杠杆能移动它。本卡关注**KV 交接（handoff）与集合通信的组合代价模型**，尤其字节记账口径与请求数（延迟）项；集合通信算法本身的字节/轮数细节另见通信概念卡。

## 第一性原理与公式

集合通信（组大小 \(N\)，消息 \(S\)，链路带宽 \(B\)，启动延迟 \(\alpha\)）：

\[
T_{collective}=\alpha\cdot rounds(N,algo)+\frac{bytes(N,algo,S)}{B}
\]

KV 交接（\(P\) 个索引/page 项，每项总长 \(L_{item}\)，副本因子 \(r\)，状态项 \(P_s,L_s\)）：

\[
Bytes_{kv}=(P\cdot L_{item}+P_s\cdot L_s)\cdot r
\]

\[
T_{handoff}=t_{alloc\_wait}+t_{post}+\frac{Bytes_{kv}}{B_{effective}}+t_{completion}
\]

其中 \(t_{alloc\_wait}\) 是等待对端/分配就绪，\(t_{post}\) 是描述符提交，\(B_{effective}\) 是扣除协议开销与排队后的实测有效带宽。注意两个常见建模错误：

1. 用链路线速替代 \(B_{effective}\)，并把缺失的辅助状态/副本因子忽略，导致预测偏乐观、报告速度偏高；
2. 把 \(t_{alloc\_wait}\) 并入传输项，误以为"传输变慢"而不是"等待分配"。

**重叠模型**：计算 \(C\)、通信 \(K\)，

\[
T_{step}=\begin{cases}
C+K & \text{无重叠}\\
\max(C,K)+\varepsilon & \text{理想重叠}\\
\max(C(1+c_{sm}),K)+\varepsilon & \text{实际重叠（SM 争用 }c_{sm}\text{）}
\end{cases}
\]

重叠比 \(K/C\)：\(\le0.5\) 时重叠收益有限；\(\approx1\) 时最多省近一半；\(\ge2\) 时通信始终是瓶颈，重叠不能把步时间压到 \(K\) 以下。

**请求数项**：相同字节下，批量提交比逐项提交少付固定延迟。如果每请求固定开销 \(\ell\)，逐 token×layer 发送的请求数 \(O(tokens\cdot layers)\) 与经 staging 合并后的 \(O(layers)\) 之间相差：

\[
\Delta T\approx (\text{requests}_{small}-\text{requests}_{staged})\cdot \ell
\]

字节项不变，减少的是延迟/提交项。

## 数值算例

- 字节记账：KV 索引 2048、每索引 KV 项总长 64 KiB；状态索引 256、每索引 4 KiB；MLA 副本因子 2 →
\[
Bytes=(2048\times65536+256\times4096)\times2=270{,}532{,}608\text{ B}=258\text{ MiB}
\]
  若漏掉状态项和副本因子，只报 128 MiB，会错估一半。
- 交接时间：假设 alloc 0.8 ms、post 0.2 ms、completion 0.1 ms、\(B_{eff}=40\) GB/s → 传输 6.7633 ms、总 7.8633 ms。按 SGLang 速度口径 `(total_mb/1024)/t_xfer` 得 37.25 GB/s（实为 GiB/s 量纲刻度，见源码）。
- 重叠：\(C=10\) ms、\(K=4\) ms（比值 0.4），无重叠 14 ms，理想重叠 10 ms；若 \(c_{sm}=0.15\)，实际为 \(\max(11.5,4)=11.5\) ms，只省 2.5 ms。若 \(K=16\) ms，实际为 \(\max(11.5,16)=16\) ms，通信仍是临界项。
- 请求数：128 token×32 层逐项发送为 4096 个请求；staging 合并为 32 个。每请求 1 us 固定开销时节省 \((4096-32)\times1\text{ us}=4.064\) ms，而字节数不变。

以上由 `fundamentals.py::communication_cost_model` 断言核对。

## 机制与实现口径

一个可用的代价模型由 `(primitive, algorithm, N, S, topology) → (bytes, rounds)` 表与各链路的 \((B,\alpha)\) 标定组成，并在两处使用：运行期按大小/拓扑门控选择后端；观测层按请求报告测量字节与延迟以反推 \(B_{effective}\)。模型只在与传输层相同的字节计数口径下才有预测力：必须计入 KV 与辅助状态、副本因子、填充、每层 item 长度之和。运行期派生速度指标是校准量，不是基准结论。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `KVTransferMetric` 含 `transfer_latency_s`、`alloc_latency_s`、`transfer_total_bytes`，均可为 `None` 表示后端无法隔离该项：`python/sglang/srt/disaggregation/base/conn.py:41-48`。
- `get_transfer_metric` 计算 `total_bytes = transfer_num_kv_indices * kv_item_lens_sum + transfer_num_state_indices * state_item_lens_sum`，再乘 `get_kv_replica_factor()`；注释明确 MHA 副本因子固定 1，只有 MLA 复制使其 >1：`python/sglang/srt/disaggregation/common/conn.py:2030-2040`，副本因子解析见 `python/sglang/srt/disaggregation/common/conn.py:950-972`。
- `compute_and_observe_kv_transfer_metrics`：若后端未给延迟则用 `completion_time - prefill_transfer_queue_entry_time`（只捕获最后一块）；`total_mb=bytes/1024^2`，`speed_gb_s=(total_mb/1024)/transfer_latency_s`，仅在延迟>0 时计算，并按 `enable_metrics` 上报：`python/sglang/srt/observability/req_time_stats.py:963-1005`。这里的命名 `speed_gb_s` 实际按 1024 进制换算。
- staging 缓冲模块说明异构 TP 下逐 token RDMA 产生 \(O(tokens\cdot layers)\) 小请求，staging 将分散头切片聚合成连续显存以批量 RDMA，把请求数降到 \(O(layers)\) 或 \(O(1)\)；由环境变量启用：`python/sglang/srt/disaggregation/common/staging_buffer.py:1-12`。
- DCP packing 计算 pack 缓冲字节并校验 page 对齐/最小长度，将每 rank 切片合并为连续目标块：`python/sglang/srt/disaggregation/common/dcp_pack.py:15-37`。

## 失效模式与反例

- **报告速度远低于链路规格**：先核对字节是否漏了状态项/MLA 副本因子，或延迟是否包含了 `alloc_latency_s` 等待；缺项或混项都会扭曲 `speed_gb_s`。
- **步时间比模型慢**：检查多请求共享 NIC/集合通信的排队、以及 SM 参与的集合通信造成的计算减速；单链路公式不自动成立。
- **重叠没省时间**：计算 \(K/C\)；\(K\ge C\) 或 \(c_{sm}\) 较大时收益被压缩。
- **staging 无收益**：当 prefill 与 decode TP 大小相同或请求数本来就少时，请求数项不占主导，staging 只是额外搬运；判断前先算请求数差与每请求固定延迟。
- **模型不适用**：每步字节随投机解码/变长批显著变化的工作负载，必须逐步重新评估，不能用一次标定覆盖。

## 未验证项与限制

本卡示例参数为假设值，不代表任何互联或设备实测；未运行 PD 交接或 staging 性能测试，不引用或外推旧文档中的吞吐倍数。vLLM 连接器指标与 NIXL 行号未在本地固定源码核验，故不纳入证据；跨版本实现可能改变字段命名与公式。

## 相关概念

- [Communication/Compute Overlap](communication-overlap.md)
- [Communication Primitives](communication-primitives.md)
- [Collective Algorithms](collective-algorithms.md)
- [Interconnect and Network](interconnect-network.md)
- [Communication Metrics](../observability/communication-metrics.md)
- [P/D Transfer Optimization](../disaggregation/pd-transfer-optimization.md)
- [Latency, Throughput, Goodput](../latency-throughput-goodput.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.communication.cost`（`knowledge/generic/mechanisms/communication/communication-cost.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合，旧性能倍数未沿用）。
