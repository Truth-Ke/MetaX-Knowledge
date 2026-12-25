---
type: Concept
title: Prefill/Decode Disaggregation
description: Prefill/Decode 分离：两池代价模型、交接固定开销与干扰收益盈亏平衡、decode 准入策略；SGLang v0522 模式/策略字段、bootstrap 发送页计算与 inflight 队列源码定位。
tags:
- task.design
- topic.model_serving
- topic.parallelism
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-disagg-fields
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/disagg.py#L55-L83
  locator: python/sglang/srt/arg_groups/fields/disagg.py#L55-L83
  role: primary
- key: sglang-kvpoll
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/base/conn.py#L118-L130
  locator: python/sglang/srt/disaggregation/base/conn.py#L118-L130
  role: primary
- key: sglang-base-classes
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/base/conn.py#L126-L308
  locator: python/sglang/srt/disaggregation/base/conn.py#L126-L308
  role: primary
- key: sglang-prefill-bootstrap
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
- key: sglang-decode-prealloc
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/decode.py#L1470-L1525
  locator: python/sglang/srt/disaggregation/decode.py#L1470-L1525
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/disaggregation.py
  role: evidence
  locator: pd_disaggregation
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/disaggregation/pd-disaggregation.md
  locator: knowledge/generic/mechanisms/disaggregation/pd-disaggregation.md
  role: reference
aliases:
- mechanism.disaggregation.pd
- PD disaggregation
- P/D split
- disaggregated prefill
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: pd-cost-model
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: pd_disaggregation
  note: 交接时间与干扰盈亏平衡不等式；算例由脚本断言。
- id: pd-sglang-roles
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-disagg-fields
  - sglang-kvpoll
  - sglang-base-classes
  - sglang-prefill-bootstrap
  - sglang-prefill-inflight
  - sglang-prefill-fail
  - sglang-decode-prealloc
  locator: fields/disagg.py:55-83; base/conn.py:118-308; prefill.py:410-430,1108-1160,1239-1260; decode.py:1470-1525
  note: 角色/准入/后端字段、KVPoll 状态机、bootstrap 后缀页计算、inflight 轮询与 decode 准入预算可定位。
- id: pd-failure-boundary
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: pd_disaggregation
  note: 完成顺序、页过早释放、超时与负收益是主要边界。
---
## 问题与边界

Prefill/Decode（P/D）分离把预填充与解码放在独立实例池：预填充池按长提示高并行计算，解码池按稳定批量与低 TPOT 服务。分离不创造算力，只在"隔离收益超过交接代价"时提升 goodput。提示短、负载低或链路慢时，KV 交接与额外调度反而增加延迟；只有长提示、严格 ITL/TPOT SLO 或两阶段需要不同并行/显存配置时分离才可能划算。本卡给出代价平衡模型与 SGLang v0522 关键源码边界。

## 第一性原理与公式

设请求有 \(P\) 个提示 token、\(G\) 个输出 token、每 token KV 字节 \(K_b\)、交接链路有效带宽 \(B\)、固定握手/分配/完成开销 \(c_0\)：

\[
T_{handoff}\approx c_0+\frac{P\cdot K_b}{B}
\]

分离后解码池避免预填充争用。若混跑时每解码步的 TPOT 膨胀为 \(\delta\)（相对纯解码），则 \(G\) 步累计干扰代价约为 \(G\delta\)。分离盈亏平衡：

\[
G\cdot\delta > c_0+\frac{P K_b}{B}
\]

即 \(\delta > T_{handoff}/G\)。长提示使 KV 字节项增大，但使 prefill 计算在预填充池被并行/大块摊薄；长输出增大 \(G\)，使一次交接被更多解码步摊薄。若提示极短、输出极短或链路带宽低，交接项占主导，分离可能净亏。

**成本口径**：prefill 池成本约 \(P\) token 计算加 KV 写/传；decode 池成本约 \(G\) 步 KV 读取加每步一 token 计算；额外项是 \(P\) token 的 KV 交接与调度/元数据缓冲。池容量应分别按到达负载的 prefill token 吞吐与 decode 并发 token 数规划，而不是按请求数均分。

## 数值算例

设 \(P=2048\)、\(G=128\)、\(K_b=128\) KiB/token、\(B=50\) GB/s、固定开销 1 ms：KV 字节 \(2048\times128\text{ KiB}=256\) MiB；传输 5.369 ms，交接总计 6.369 ms。盈亏平衡每步 TPOT 膨胀 \(\delta^*=6.369\text{ ms}/128=49.76\text{ us}\)。若混跑导致每步多 2 ms，则 128 步累计 256 ms，远大于 6.4 ms 交接；反之若每步只多 20 us（累计 2.56 ms），分离不划算。参考预填充计算：7B 模型 \(2\times7e9\times2048=2.87\times10^{13}\) FLOPs，在假设 300 TFLOP/s 下约 95.6 ms（理想算力口径，仅示意量级）。数值由 `disaggregation.py::pd_disaggregation` 断言核对。

## 机制与边界

- **角色与准入**：节点以 `prefill`/`decode` 模式运行；decode 准入策略 `early` 在 prefill 完成前预留 KV 槽，`prefill_complete` 等最终 prefill 结果到达后再在 decode 准入，避免长预填充长期占住 decode 槽（文档口径，不保证总吞吐提升）。两角色策略需一致。
- **传输后端抽象**：`BaseKVManager`/`BaseKVSender`/`BaseKVReceiver` 抽象传输；默认 Mooncake，NIXL 为备选，`fake` 仅测试，`mooncake_tcp` 无 RDMA 回退。
- **Bootstrap 与元数据**：prefill 注册到 bootstrap，decode 查询对端 rank 与 room；元数据缓冲携带首 token 与 logprobs，decode 不重采样首 token；可选 Adler-32 KV 校验（失配中止请求）。
- **完成语义**：decode 必须等到所有页可见（Success）后才能进入运行批；prefill 必须等接收方确认完成再释放页，否则慢接收方读到已回收 KV。传输失败是终态并 abort，不自动重试同一传输。
- **预填充流水**：PP 预填充下每阶段就绪通过 consensus store 汇聚，而非单一全局 barrier；中间 chunk 只在其前向完成后发送。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- PD 参数：`disaggregation_mode`（null/prefill/decode）、`disaggregation_decode_allocation_policy`（early/prefill_complete，要求两端一致）、`disaggregation_transfer_backend`（默认 mooncake）、`disaggregation_enable_kv_checksum`（默认 False，Adler-32）：`python/sglang/srt/arg_groups/fields/disagg.py:55-77`；bootstrap 端口与 IB 设备：`python/sglang/srt/arg_groups/fields/disagg.py:78-83`。
- 传输状态机 `KVPoll`（Failed=0、WaitingForInput=2、Transferring=3、Success=4）及 `BaseKVManager`/`BaseKVSender`/`BaseKVReceiver`/`BaseKVBootstrapServer` 抽象：`python/sglang/srt/disaggregation/base/conn.py:118-130`、`python/sglang/srt/disaggregation/base/conn.py:126-308`。
- prefill bootstrap 就绪后读取 `decode_prefix_len`，计算需发送页数（只发后缀页）并初始化 sender：`python/sglang/srt/disaggregation/prefill.py:410-430`。
- prefill inflight 队列轮询 sender poll，Success 后才结束并释放：`python/sglang/srt/disaggregation/prefill.py:1108-1160`；失败处理 `handle_inflight_transfer_failure`：`python/sglang/srt/disaggregation/prefill.py:1239-1260`。
- decode prealloc 队列在匹配前缀（可选 decode radix cache）后确定 `prefix_len` 与 `total_prefix_len` 并做准入预算：`python/sglang/srt/disaggregation/decode.py:1470-1525`。

## 失效模式与反例

- **decode 永不调度/卡在等待远端 KV**：检查 sender/receiver `poll` 状态、prefill 传输完成与 bootstrap 超时（环境默认超时参数存在）；不要只查 decode 调度循环。
- **decode 读到垃圾**：完成顺序错误（未等全部页 Success 就消费）或布局/校验未开；启用 KV checksum 并与未分离结果对比。
- **prefill 页过早释放**：超时释放与慢接收方竞态；检查完成确认与延迟释放路径。
- **高负载 bootstrap 超时**：预填充队列过深或 bootstrap 处理阻塞；缩短队列/提高超时或减少并发房间。
- **分离后 TTFT/TPOT 反而变差**：\(\delta\) 未超过平衡阈值，或链路带宽低使 \(P K_b/B\) 主导；先按上式估算再启用。
- **角色切换后状态异常**：运行时 prefill↔decode 切换会重建角色专用结构（KV 池角色无关、不重分配），需确认新角色元数据/队列已正确重建。

## 未验证项与限制

本卡示例为假设参数推导，未运行 PD 部署基准，不声明任何吞吐加速比或具体链路性能。decode 准入策略的文档口径不等于本卡验证收益；vLLM 行号未在本地固定源码核验，不纳入证据。不同传输后端（Mooncake/NIXL/MORI）行为与限制可能不同。

## 相关概念

- [KV Handoff](kv-handoff.md)
- [P/D Transfer Optimization](pd-transfer-optimization.md)
- [P/D Routing](../routing-control-plane/pd-routing.md)
- [Continuous Batching](../scheduling/continuous-batching.md)
- [Chunked Prefill](../scheduling/chunked-prefill.md)
- [End-to-End Metrics](../observability/end-to-end-metrics.md)
- [Multi-turn P/D](multiturn-pd.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.disaggregation.pd`（`knowledge/generic/mechanisms/disaggregation/pd-disaggregation.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
