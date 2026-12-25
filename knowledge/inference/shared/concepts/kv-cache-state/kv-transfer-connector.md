---
type: Concept
title: KV Transfer and Connector
description: KV 传输与连接器：PD 分离下的传输状态机、发送/接收/管理器抽象、完成轮询与缓冲释放条件、带宽共享与流水重叠；SGLang v0522 disaggregation base conn 与 NIXL/Mooncake 后端及 connector 目录区分。
tags:
- task.design
- topic.kv_cache
- topic.data_movement
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-baseconn-metric
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/base/conn.py#L41-L48
  locator: python/sglang/srt/disaggregation/base/conn.py#L41-L48
  role: primary
- key: sglang-baseconn
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/base/conn.py#L118-L308
  locator: python/sglang/srt/disaggregation/base/conn.py#L118-L308
  role: primary
- key: sglang-nixl
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/nixl/conn.py#L432-L432
  locator: python/sglang/srt/disaggregation/nixl/conn.py#L432-L432
  role: primary
- key: sglang-nixl-sender
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/nixl/conn.py#L3282-L3282
  locator: python/sglang/srt/disaggregation/nixl/conn.py#L3282-L3282
  role: primary
- key: sglang-nixl-recv
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/nixl/conn.py#L3401-L3401
  locator: python/sglang/srt/disaggregation/nixl/conn.py#L3401-L3401
  role: primary
- key: sglang-mooncake
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/mooncake/conn.py#L243-L243
  locator: python/sglang/srt/disaggregation/mooncake/conn.py#L243-L243
  role: primary
- key: sglang-common-metrics
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/common/conn.py#L2030-L2040
  locator: python/sglang/srt/disaggregation/common/conn.py#L2030-L2040
  role: primary
- key: sglang-connector-init
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/connector/__init__.py#L19-L62
  locator: python/sglang/srt/connector/__init__.py#L19-L62
  role: primary
- key: sglang-base-connector
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/connector/base_connector.py#L13-L96
  locator: python/sglang/srt/connector/base_connector.py#L13-L96
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/kv_cache.py
  role: evidence
  locator: kv_transfer_connector
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/kv-cache-state/kv-transfer-connector.md
  locator: knowledge/generic/mechanisms/kv-cache-state/kv-transfer-connector.md
  role: reference
aliases:
- mechanism.kv-cache-state.transfer
- KV connector
- PD transfer
- NIXL
- Mooncake
- disaggregation transport
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: transfer-model
  kind: doc
  section: 第一性原理与状态机
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: kv_transfer_connector
  note: 引导-传输-确认状态机、带宽共享与轮询量化时延公式；算例由脚本断言。
- id: transfer-sglang-interface
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-baseconn-metric
  - sglang-baseconn
  - sglang-nixl
  - sglang-nixl-sender
  - sglang-nixl-recv
  - sglang-mooncake
  - sglang-common-metrics
  locator: disaggregation/base/conn.py:41-48,118-308; nixl/conn.py:432,3282,3401; mooncake/conn.py:243; common/conn.py:2030-2040
  note: KVTransferMetric、KVPoll 与 Manager/Sender/Receiver 抽象及 NIXL/Mooncake 类可定位。
- id: transfer-connector-dir
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-connector-init
  - sglang-base-connector
  locator: connector/__init__.py:19-62; connector/base_connector.py:13-96
  note: connector 目录的 FS/KV/INSTANCE 与 BaseConnector 属于远端加载抽象，需与 PD 传输区分。
- id: transfer-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: kv_transfer_connector
  note: 提前释放、失败泄漏、带宽争用、建链开销与布局/命名混淆。
---
## 问题与边界

预填充-解码（PD）分离把提示 KV 留在预填充 worker，后续 token 在解码 worker 生成，因此每请求需要把提示 KV 从 prefill 传到 decode。传输由连接器/后端（NIXL、Mooncake 等）完成，必须处理会话建立、元数据交换、分块传输、完成通知、失败重试与缓冲释放。另一个同名 "connector" 目录管理的是模型权重/文件远端加载（Redis/S3/远端实例/Azure），不要与 PD KV 传输层混淆。本卡从状态机与带宽模型推导传输延迟和正确性边界，并定位 SGLang v0522 接口。

## 第一性原理与状态机

一次传输涉及发送方（Sender）与接收方（Receiver）：

1. **引导/元数据**：双方通过 bootstrap 服务或带外通道交换地址、页表、层/块布局与非对称信息；
2. **传输**：按页/块/pool 注册内存，RDMA 或网络拷贝数据；可切成多 chunk 以利用流水；
3. **完成与释放**：接收端确认所有数据可见后才允许使用；发送端缓冲在所有未完成传输确认前不得复用。轮询 `poll()` 返回进行中/成功/失败等状态，失败必须 abort 并释放已分配目标页，否则泄漏。

时延模型：设数据量 \(D\)、有效带宽 \(BW\)、建链/元数据开销 \(T_s\)、轮询间隔 \(\Delta\)：

\[
T_{raw}=T_s+\frac{D}{BW},\qquad
T_{obs}=\Delta\left\lceil\frac{T_{raw}}{\Delta}\right\rceil
\]

\(N\) 个连接共享同一 \(BW\) 时，每连接有效带宽约 \(BW/N\)，单请求延迟线性放大（忽略拥塞控制与协议开销）。分块流水可把首块到达后即可开始的接收端处理与后续传输重叠，但必须保证块边界与页布局对齐。

## 数值算例

64 token × 0.5 MiB/token = 32 MiB KV，有效 RDMA 带宽 50 GB/s：纯数据传输 \(32\text{ MiB}/50\text{ GB/s}=0.671\) ms；建链 0.2 ms 后总 0.871 ms，若每 0.05 ms 轮询一次，观测完成在 0.9 ms。8 个并发传输共享 50 GB/s 时单请求约 5.369 ms。切成 4 个 8 MiB chunk 时单块传输 0.168 ms，可与计算重叠以隐藏大部分暴露延迟（假设接收端可在首块后启动）。由 `kv_cache.py::kv_transfer_connector` 断言核对。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 传输接口与指标：`python/sglang/srt/disaggregation/base/conn.py:41-48` 定义 `KVTransferMetric`；`:118-308` 定义 `KVPoll` 状态枚举、`BaseKVManager`、`BaseKVSender`、`BaseKVReceiver` 与 `BaseKVBootstrapServer`，包含 `poll`、`init`、`send_metadata`、`clear`、`abort` 等抽象方法，以及接收端对目标缓冲可安全释放/中止的条件说明。
- 后端实现：`disaggregation/nixl/conn.py` 中 `NixlKVManager`（:432）、`NixlKVSender`（:3282）、`NixlKVReceiver`（:3401）；`disaggregation/mooncake/conn.py` 中 `MooncakeKVManager`（:243）、`MooncakeKVSender`（:3236）、`MooncakeKVReceiver`（:3356）。它们实现上述基类各自的元数据/传输/轮询逻辑。
- 传输指标路径：`disaggregation/common/conn.py:2030-2040` 附近记录传输指标；具体字段与上报路径以固定提交为准。
- 远端 connector 目录区分：`python/sglang/srt/connector/__init__.py:19-62` 的 `ConnectorType`（FS/KV/INSTANCE）与 `create_remote_connector` 处理 Redis/S3/RemoteInstance/Azure Blob 等 URL；`connector/base_connector.py:13-30` 为 `BaseConnector`，`:75-96` 为 `BaseKVConnector`。这是权重/文件/会话级远端加载抽象，不是 PD KV 传输后端。

## 失效模式与反例

- **提前释放缓冲**：只凭 poll 超时或单次轮询判断发送缓冲可复用，而接收端尚未确认可见；基类注释明确轮询/超时本身不足以证明可复用。
- **失败泄漏**：传输失败或 abort 时未释放已分配的接收页/槽位，长期运行后空闲页耗尽。
- **带宽争用未建模**：多请求并发 PD 传输共享网卡，按单请求带宽估算 TTFT 会严重偏乐观。
- **建链/小包瓶颈**：小 KV 请求下 \(T_s\) 与轮询粒度占比高；固定开销可能超过数据时间。
- **布局不匹配**：发送与接收页大小、层布局或数据类型不一致导致错误数据或需要重排拷贝。
- **混淆 connector**：把 `connector/` 的权重加载 URL 连接器当成 PD 传输后端配置，导致参数无效。

## 未验证项与限制

本卡未运行 RDMA/NIXL/Mooncake 实际传输或故障注入；带宽、建链和轮询参数是假设值。NIXL 与 Mooncake 后端仅在固定提交下确认类存在，其具体协议与可用性依赖外部库和硬件环境，不作 MetaX 支持声明。

## 相关概念

- [KV Handoff](../disaggregation/kv-handoff.md)
- [PD Disaggregation](../disaggregation/pd-disaggregation.md)
- [KV Lifecycle](kv-lifecycle.md)
- [Cache Offload and Tiering](cache-offload-tiering.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.kv-cache-state.kv-transfer-connector`（`knowledge/generic/mechanisms/kv-cache-state/kv-transfer-connector.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
