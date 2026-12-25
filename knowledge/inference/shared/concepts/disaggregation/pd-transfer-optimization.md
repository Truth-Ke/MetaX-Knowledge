---
type: Concept
title: P/D Transfer Optimization
description: P/D 传输优化：请求数项/字节项/散射聚集分解、staging 合并与小页请求计数、前缀增量传输；SGLang v0522 staging、decode 前缀与 prefill 后缀页计算、DCP pack 源码定位。
tags:
- task.optimization
- topic.data_movement
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-staging
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/common/staging_buffer.py#L1-L12
  locator: python/sglang/srt/disaggregation/common/staging_buffer.py#L1-L12
  role: primary
- key: sglang-decode-staging
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/decode.py#L440-L445
  locator: python/sglang/srt/disaggregation/decode.py#L440-L445
  role: primary
- key: sglang-decode-prefix
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/decode.py#L1470-L1525
  locator: python/sglang/srt/disaggregation/decode.py#L1470-L1525
  role: primary
- key: sglang-prefill-num-pages
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/prefill.py#L410-L430
  locator: python/sglang/srt/disaggregation/prefill.py#L410-L430
  role: primary
- key: sglang-dcp-pack
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/common/dcp_pack.py#L16-L37
  locator: python/sglang/srt/disaggregation/common/dcp_pack.py#L16-L37
  role: primary
- key: sglang-kvmetric
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/base/conn.py#L41-L48
  locator: python/sglang/srt/disaggregation/base/conn.py#L41-L48
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/disaggregation.py
  role: evidence
  locator: pd_transfer_optimization
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/disaggregation/pd-transfer-optimization.md
  locator: knowledge/generic/mechanisms/disaggregation/pd-transfer-optimization.md
  role: reference
aliases:
- mechanism.disaggregation.pd-transfer
- KV transfer optimization
- staging buffer
- RDMA KV
- chunked KV transfer
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: xfer-request-count
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: pd_transfer_optimization
  note: 请求数/字节/散射聚集/完成尾项分解与 staging/前缀复用效果；算例由脚本断言。
- id: xfer-sglang-path
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-staging
  - sglang-decode-staging
  - sglang-decode-prefix
  - sglang-prefill-num-pages
  - sglang-dcp-pack
  locator: staging_buffer.py:1-12; decode.py:440-445,1470-1525; prefill.py:410-430; dcp_pack.py:16-37
  note: staging opt-in 且对 MLA 有限制；前缀长度决定后缀页发送；DCP pack 校验页对齐。
- id: xfer-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  - sglang-kvmetric
  locator: pd_transfer_optimization; base/conn.py:41-48
  note: 请求数主导、staging 未触发/负收益、完成顺序与复用错误是边界。
---
## 问题与边界

P/D 交接慢时先分清三项：每请求固定 post/completion 开销乘请求数、字节/带宽项、以及生产/消费布局不一致导致的 scatter-gather。逐 token×layer 的小 RDMA 请求会使请求数项高达 \(O(tokens\cdot layers)\)；字节项由模型与 page 布局固定，只能通过 KV 量化或前缀复用/增量传输减少；布局不一致在异构 TP/head 切分时出现，staging 可把大量小拷贝合成批量但引入额外 GPU 核与搬运。本卡给出代价分解、数值边界与 SGLang v0522 实际路径。

## 第一性原理与公式

\[
T_{xfer}\approx t_{post}\cdot N_{req}+\frac{Bytes}{B}+T_{sg}+T_{complete}
\]

- **请求数项**：若逐 token×layer 发送，\(N_{req}\sim N_{tok}\cdot L\)；staging 将同层切片聚合成连续块，\(N_{req}\sim O(L)\) 或 \(O(1)\)，字节数不变，省下的是每请求固定 post/完成开销。
- **字节项**：仅由 KV dtype/量化、前缀是否复用改变。若解码端已持有前缀 \(H\)、仅需新后缀 \(N\)，发送字节比例 \(N/(H+N)\)；在 SGLang prefill 侧表现为 `decode_prefix_len` 决定 `num_pages = ceil((len(input)-decode_prefix_len)/page_size)`。
- **布局匹配**：异构 TP（prefill 与 decode 的 attn TP 不同）或 DCP 分片使同一页在不同 rank 的 head 切片散射；staging gather→bulk RDMA→decode scatter，或 DCP pack 把每 rank 切片整理成目标连续块。它们减少请求数/拷贝次数，不减少逻辑字节。
- **完成尾项**：最后页完成门槛决定 decode 能否开始；若只传整段，完成时间由全部页决定。可增量/分块发送时需协议支持边到边用，否则不降低首步等待。

## 数值算例

- 请求数：2048 token×32 层逐项发送=65536 个请求；staging 合并为 32 个（每层一块）。若每请求固定开销 1 us，仅请求数项差 \((65536-32)\times1\text{ us}=65.504\) ms，**字节数完全相同**。这也解释为何带宽远低线速时先数请求数。
- 前缀复用：历史 \(H=3072\)、新后缀 \(N=1024\)，发送占比 \(1024/4096=25\%\)；对 128 MiB 全量 KV，假设 40 GB/s 传输从 3.355 ms 降到 0.839 ms（另加固定 RTT/分配项）。
- staging 触发边界：仅在 prefill 与 decode 的 TP 大小不同且后端支持时启用；相同 TP 自动跳过，若强行启用只是多一次搬运/核开销。数值由 `disaggregation.py::pd_transfer_optimization` 断言核对。

## 机制与实现边界

- **staging 启用条件**：环境变量 `SGLANG_DISAGG_STAGING_BUFFER` 打开；目标任务为异构 TP、非 MLA 模型（decode 侧源码对 MLA 有显式提示/限制）。staging 缓冲在 GPU 上聚合 KV 头切片再批量 RDMA，并在 decode 侧散射到页。
- **增量/前缀传输**：decode 先匹配并锁定可复用前缀，向 prefill 声明 `decode_prefix_len`；prefill 只发送后缀页。decode radix cache 与 HiCache/offload 组合时，L1 设备命中与 L2/L3 的差异由 `prefix_len`/`total_prefix_len` 区分，未在设备的区间后续由 HiCache 回填。
- **DCP pack**：跨越 DCP 分片时把每 rank 切片打包为 decode 连续块；要求 page 对齐、每 `kv_item_len` 至少一页，否则构造期报错。
- **PP 预填充**：中间 chunk 必须在其前向完成后才发送，否则发送读到未写完的 KV。
- **传输后端差异**：Mooncake 默认，支持批量页拷贝与不同页/头切片发送器；NIXL 等路径支持页分片所有权，优化生效条件需按所选用后端核对。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- staging 模块说明：异构 TP 下逐 token RDMA 产生 \(O(tokens\cdot layers)\) 小请求，staging 聚合成连续显存以批量 RDMA，将请求数降至 \(O(layers)\) 或 \(O(1)\)；由 `SGLANG_DISAGG_STAGING_BUFFER=1` 启用：`python/sglang/srt/disaggregation/common/staging_buffer.py:1-12`。decode 侧读取该环境变量并对 MLA 给出限制：`python/sglang/srt/disaggregation/decode.py:440-445`。
- decode 前缀匹配与 `prefix_len`/`total_prefix_len` 决定传给 prefill 的 `decode_prefix_len`：`python/sglang/srt/disaggregation/decode.py:1470-1525`。
- prefill 按 `decode_prefix_len` 计算需发送页数（只发后缀）：`python/sglang/srt/disaggregation/prefill.py:410-430`。
- DCP pack 缓冲字节计算与对齐/最小页校验：`python/sglang/srt/disaggregation/common/dcp_pack.py:16-37`。
- 传输统计字段（请求数与字节/延迟）见 `KVTransferMetric`：`python/sglang/srt/disaggregation/base/conn.py:41-48`。

## 失效模式与反例

- **传输带宽远低于线速**：多数是请求数问题（逐 token 切片）而非链路；用 staging 或批量化，且检查请求数指标而非只看字节。
- **staging 未生效**：TP 相同被自动旁路、后端不是支持路径、或 MLA 模型触发限制；确认 prefill/decode attn TP 不同且开关打开。
- **字节没降但延迟升**：staging 增加 gather/scatter 核开销且请求数本来已低（批大/层少）；应按请求数差×固定开销与新增核开销对比。
- **PP 下传输读到旧数据**：中间 chunk 在其前向完成前被发送；修复/检查发送时机。
- **前缀复用后输出错误**：复用的 token 前缀并非逐 token 相同（模板/系统提示变化）或校验未覆盖缓存前缀；检查前缀匹配与校验范围。
- **DCP pack 启动报错**：`kv_item_len` 未页对齐或小于 page_size；按构造期校验修正布局/页大小。

## 未验证项与限制

本卡未运行传输/staging 基准，数值为假设参数推导；不引用或外推旧文档中的吞吐倍数（文档缺完整测量元组）。不同后端（Mooncake/NIXL/ROCm/NPU）的批量化与分片能力不同；未在本地固定源码核验的 vLLM 路径不作为证据。

## 相关概念

- [KV Handoff](kv-handoff.md)
- [Interconnect and Network](../communication/interconnect-network.md)
- [KV Layout and Addressing](../kv-cache-state/kv-layout-addressing.md)
- [Communication Metrics](../observability/communication-metrics.md)
- [KV Quantization](../kv-cache-state/kv-quantization.md)
- [Prefill/Decode Disaggregation](pd-disaggregation.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.disaggregation.pd-transfer`（`knowledge/generic/mechanisms/disaggregation/pd-transfer-optimization.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
