---
type: Concept
title: KV Handoff
description: KV 交接：字节公式（MHA/MLA、TP 与副本因子）、握手/分配/提交/完成延迟分解与小提示 RTT 主导边界；SGLang v0522 KVPoll、bootstrap 发送页、元数据缓冲与完成/失败处理源码定位。
tags:
- task.design
- topic.data_movement
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-kvpoll
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/base/conn.py#L118-L130
  locator: python/sglang/srt/disaggregation/base/conn.py#L118-L130
  role: primary
- key: sglang-poll
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/base/conn.py#L209-L214
  locator: python/sglang/srt/disaggregation/base/conn.py#L209-L214
  role: primary
- key: sglang-recv-poll
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/base/conn.py#L282-L286
  locator: python/sglang/srt/disaggregation/base/conn.py#L282-L286
  role: primary
- key: sglang-status
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/common/conn.py#L552-L590
  locator: python/sglang/srt/disaggregation/common/conn.py#L552-L590
  role: primary
- key: sglang-prefill-send
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/prefill.py#L410-L430
  locator: python/sglang/srt/disaggregation/prefill.py#L410-L430
  role: primary
- key: sglang-prefill-inflight
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/prefill.py#L1108-L1160
  locator: python/sglang/srt/disaggregation/prefill.py#L1108-L1160
  role: primary
- key: sglang-prefill-fail
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/prefill.py#L1239-L1260
  locator: python/sglang/srt/disaggregation/prefill.py#L1239-L1260
  role: primary
- key: sglang-metadata
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/utils.py#L373-L380
  locator: python/sglang/srt/disaggregation/utils.py#L373-L380
  role: primary
- key: sglang-checksum
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/utils.py#L458-L476
  locator: python/sglang/srt/disaggregation/utils.py#L458-L476
  role: primary
- key: sglang-checksum-arg
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/disagg.py#L72-L77
  locator: python/sglang/srt/arg_groups/fields/disagg.py#L72-L77
  role: primary
- key: sglang-pp-consensus
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/pp_consensus_store.py#L46-L100
  locator: python/sglang/srt/disaggregation/pp_consensus_store.py#L46-L100
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/disaggregation.py
  role: evidence
  locator: kv_handoff
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/disaggregation/kv-handoff.md
  locator: knowledge/generic/mechanisms/disaggregation/kv-handoff.md
  role: reference
aliases:
- mechanism.disaggregation.kv-handoff
- KV transfer
- KV rendezvous
- bootstrap
- transfer completion
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: handoff-bytes-latency
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: kv_handoff
  note: MHA/MLA 交接字节公式与固定/字节延迟分解；数值由脚本断言。
- id: handoff-sglang-state
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-kvpoll
  - sglang-poll
  - sglang-recv-poll
  - sglang-status
  - sglang-prefill-send
  - sglang-prefill-inflight
  - sglang-prefill-fail
  locator: base/conn.py:118-130,209,282; common/conn.py:552-590; prefill.py:410-430,1108-1160,1239-1260
  note: KVPoll 状态机、状态聚合、发送页初始化与 inflight 完成/失败路径可定位。
- id: handoff-sglang-metadata
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-metadata
  - sglang-checksum
  - sglang-checksum-arg
  - sglang-pp-consensus
  - derivation
  locator: utils.py:373-380,458-476; fields/disagg.py:72-77; pp_consensus_store.py:46-100
  note: 首 token/logprobs 元数据、可选 Adler-32 校验与 PP 阶段共识存在；完成顺序与释放竞态是失效点。
---
## 问题与边界

KV 交接把预填充产生的 KV 从 prefill 传给 decode。对短提示，固定握手/分配/提交/完成项占主导；对长提示，字节传输项占主导。正确性要求双向 happens-before：所有字节对 decode 可见之后 decode 才能读；接收方完成确认之后 prefill 才能释放/复用页。缺少任一边界会造成读到旧/半写数据、死锁或过早回收。本卡推导字节与时延模型并定位 SGLang v0522 交接实现边界。

## 第一性原理与公式

对提示 \(P\) 个 token、\(L\) 层、每 rank \(H\) 个 KV 头、头维 \(D\)、每元素 \(b\) 字节、TP 宽度 \(T\)、KV 副本因子 \(r\)：

\[
KV_{bytes}^{MHA/GQA}= \frac{P\cdot L\cdot 2 H D b\cdot r}{T},\qquad
KV_{bytes}^{MLA}= \frac{P\cdot L\cdot (D_{kv}+D_{rope})\cdot b\cdot r}{T}
\]

（若按每 rank 分片；\(T\) 为注意力 TP 组宽，\(r\) 处理 MLA 跨 decode rank 复制。）交接延迟：

\[
T_{handoff}=T_{bootstrap}+T_{alloc}+T_{post}+\frac{KV_{bytes}}{B}+T_{complete}
\]

其中 bootstrap/complete 为往返 RTT，alloc 为目标页预留，post 为描述符提交。小 \(P\) 时 \(T_{bootstrap}+T_{alloc}+T_{post}+T_{complete}\) 主导；大 \(P\) 时字节项主导。优化分别对应：减少握手轮次/超时、预分配页、合并描述符请求；或降低字节（MLA/GQA/量化/前缀复用）。

## 数值算例

取 \(P=4096,L=32,H=8,D=128,b=2,T=4,r=1\)：MHA KV 字节 \(4096\times32\times2\times8\times128\times2/4=134{,}217{,}728\) B=128 MiB/rank；MLA 存 \(512+64\) 维时 \(4096\times32\times576\times2/4=37{,}748{,}736\) B=36 MiB/rank（约为 MHA 的 28.1%）。假设固定项 bootstrap 2 ms+alloc 0.5 ms+post 0.2 ms+complete 0.5 ms=3.2 ms、\(B=40\) GB/s：128 MiB 传输 3.355 ms，总计 6.555 ms。若提示缩到 \(P=128\)，字节 4 MiB、传输 0.105 ms，总计 3.305 ms，固定项占 96.83%——短提示再省字节也难降交接延迟。数值由 `disaggregation.py::kv_handoff` 断言核对。

## 机制与正确性边界

- **状态机**：交接以轮询状态推进（Failed/WaitingForInput/Transferring/Success 等）；decode 预分配队列必须等 Success（所有页可见）才把请求移入运行批，不能以首个字节到达为完成。
- **元数据交接**：prefill 把首采样 token 与 logprobs 经元数据缓冲传给 decode，避免 decode 重采样首 token 造成不一致；缓冲宽度由配置上限控制，超出需报错而非截断。
- **校验可选**：可在 prefill 对发送页计算 Adler-32、decode 校验；失配中止请求。注意 decode 侧 radix cache 复用的已缓存前缀不在校验范围（因未重新传输），需知该边界。
- **完成与释放**：prefill 发送器将请求放入 inflight 队列轮询；全部 Success 后才算交接完成并可释放；解码端消费完/确认后释放远端页。失败为终态：记录失败、释放请求并 abort，不自动重试同一传输。
- **PP 预填充**：多阶段预填充通过共识存储汇总各阶段成功，而非单 barrier；阶段间发送需等该阶段前向完成。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `KVPoll` 状态值（Failed=0、WaitingForInput=2、Transferring=3、Success=4）与 sender/receiver `poll()` 抽象：`python/sglang/srt/disaggregation/base/conn.py:118-130`、`python/sglang/srt/disaggregation/base/conn.py:209`、`python/sglang/srt/disaggregation/base/conn.py:282`。
- 状态聚合同步 `check_status`/`update_status`（成功态取 max，失败置 Failed 并通知 bootstrap）：`python/sglang/srt/disaggregation/common/conn.py:552-590`。
- prefill 就绪后读取 `decode_prefix_len`、计算发送页数并初始化 sender：`python/sglang/srt/disaggregation/prefill.py:410-430`；inflight 轮询与失败处理：`python/sglang/srt/disaggregation/prefill.py:1108-1160`、`python/sglang/srt/disaggregation/prefill.py:1239-1260`。
- 元数据缓冲含 `max_top_logprobs_num`（默认 128）与可选校验：`python/sglang/srt/disaggregation/utils.py:373-380`、`python/sglang/srt/disaggregation/utils.py:458-476`；校验开关：`python/sglang/srt/arg_groups/fields/disagg.py:72-77`。
- `PPConsensusStore` 用于 PP 预填充阶段成功共识：`python/sglang/srt/disaggregation/pp_consensus_store.py:46-100`。

## 失效模式与反例

- **decode 产出垃圾**：完成顺序错误——未等 Success/全部页即读，或页布局/校验失配；检查完成 gate 与 checksum。
- **prefill 页过早释放**：超时释放与慢接收竞态；检查完成确认、延迟释放与超时参数。
- **首 token 不一致**：元数据缓冲缺失/宽度不足导致 decode 重采样或截断；核对 top-logprobs 容量与错误路径。
- **短提示交接延迟高**：固定 RTT/分配项主导，优化字节无收益；应减少握手/预分配或合并房间。
- **失败重试死循环**：传输失败被当瞬态反复重试；固定树中 inflight 失败为终态并 abort。
- **PP 预填充卡住**：阶段共识未达成（某阶段未完成或消息畸形被丢弃）；检查 consensus store 日志与各阶段前向。

## 未验证项与限制

本卡未运行 PD 传输或校验测试，所有数值为假设参数推导；不同传输后端（Mooncake/NIXL 等）与 PP/MLA/DCP 组合的行为可能不同。旧 Wiki 中 vLLM 租约/心跳等行号未在本地固定源码核验，不纳入证据。

## 相关概念

- [Paged KV Allocation](../kv-cache-state/paged-kv-allocation.md)
- [Prefill/Decode Disaggregation](pd-disaggregation.md)
- [KV Transfer and Connector](../kv-cache-state/kv-transfer-connector.md)
- [P/D Transfer Optimization](pd-transfer-optimization.md)
- [Communication Metrics](../observability/communication-metrics.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.disaggregation.kv-handoff`（`knowledge/generic/mechanisms/disaggregation/kv-handoff.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
