---
type: Concept
title: Multi-turn P/D
description: 多轮 P/D：历史复用收益 H/(H+N)、保留/回传/共享缓存三种路径与失效边界；SGLang v0522 decode radix cache、增量后缀发送、offload 与角色切换源码定位。
tags:
- task.design
- topic.model_serving
- topic.kv_cache
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-multiturn-fields
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/disagg.py#L85-L119
  locator: python/sglang/srt/arg_groups/fields/disagg.py#L85-L119
  role: primary
- key: sglang-decode-prefix
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/decode.py#L1470-L1525
  locator: python/sglang/srt/disaggregation/decode.py#L1470-L1525
  role: primary
- key: sglang-transfer-queue
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/decode.py#L2460-L2520
  locator: python/sglang/srt/disaggregation/decode.py#L2460-L2520
  role: primary
- key: sglang-prefill-suffix
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/prefill.py#L410-L430
  locator: python/sglang/srt/disaggregation/prefill.py#L410-L430
  role: primary
- key: sglang-offload
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/decode_kvcache_offload_manager.py#L46-L120
  locator: python/sglang/srt/disaggregation/decode_kvcache_offload_manager.py#L46-L120
  role: primary
- key: sglang-role-switch
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/role_switch.py#L1-L20
  locator: python/sglang/srt/disaggregation/role_switch.py#L1-L20
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/disaggregation.py
  role: evidence
  locator: multiturn_pd
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/disaggregation/multiturn-pd.md
  locator: knowledge/generic/mechanisms/disaggregation/multiturn-pd.md
  role: reference
aliases:
- mechanism.disaggregation.multiturn
- stateful P/D
- bidirectional KV
- conversation-aware PD
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: multiturn-reuse-math
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: multiturn_pd
  note: 命中比例 H/(H+N)、复用收益与最小历史长度边界；算例由脚本断言。
- id: multiturn-sglang-prefix
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-multiturn-fields
  - sglang-decode-prefix
  - sglang-transfer-queue
  - sglang-prefill-suffix
  locator: fields/disagg.py:85-119; decode.py:1470-1525,2460-2520; prefill.py:410-430
  note: decode 侧前缀匹配区分 L1 与承诺前缀，prefill 只发后缀；radix/offload 开关及兼容限制在字段说明。
- id: multiturn-offload-role
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-offload
  - sglang-role-switch
  - derivation
  locator: decode_kvcache_offload_manager.py:46-120; role_switch.py:1-20
  note: decode KV 异步卸载与角色切换存在；前缀不一致、路由缺失与校验范围是边界。
---
## 问题与边界

多轮对话第 \(n\) 轮包含历史 \(H\) 与新 token \(N\)。无复用时每轮重算并重传全部 \(H+N\)；复用时只处理新增 \(N\) 并复用已有 KV。收益比例 \(H/(H+N)\)，但前提是 token 前缀逐字节一致（系统提示、聊天模板、工具定义变化都会使命中归零）且持有 KV 的一方能在下一轮路由到请求。若 \(H\) 很小，固定交接/握手开销可能大于节省的计算。本卡给出收益模型、三种实现路径与 SGLang v0522 相关源码边界。

## 第一性原理与公式

无复用与复用（假设历史 KV 完整命中）对比：

\[
Work_{no}=f(H+N),\qquad Work_{reuse}=f(N)+T_{handoff}(N)
\]

其中 prefill 计算 \(f(x)\approx 2P_{model}x/F\)（理想算力口径），交接只传后缀页约 \(N\cdot K_b/B\) 加固定项。节省的字节/计算比例为：

\[
hit=\frac{H}{H+N}
\]

复用更优当且仅当节省计算 \(2P_{model}H/F\) 大于交接固定开销加路由/查找开销。由此存在最小有效历史长度 \(H^*\)；很小 \(H\) 的多轮请求复用无益甚至更慢。

三种实现：
1. **decode 保留 KV（缓存亲和路由）**：下一轮路由到同一 decode 副本，decode 直接复用本地前缀（或本地完成整轮），无需回传；若必须经 prefill，则 prefill 只算/发送后缀。
2. **双向回传**：decode 把上一轮 KV 传回 prefill（或 prefill 拉取），prefill 只算 \(N\) 再传回；代价是双向传输，适合前缀复用率高且 prefill/decode 必须分离的场景。
3. **共享缓存**：host/远端缓存保存前缀，任一池可加载；代价为分层缓存带宽与管理复杂度。

## 数值算例

取 \(H=3072,N=512\)：命中比例 \(3072/3584=85.71\%\)，仅需发送/计算 \(512/3584=14.29\%\)。7B 模型、假设 300 TFLOP/s：全量 prefill 计算 \(2\times7e9\times3584/300e12=167.25\) ms；仅后缀 \(=23.89\) ms，节省 143.36 ms。交接示例（固定 1.8 ms + 512 token×128 KiB /40 GB/s =1.678 ms）共约 3.478 ms，远小于节省。反例：若 \(H=64\)，节省仅 \(2\times7e9\times64/300e12=2.987\) ms，小于约 3.5 ms 固定交接，复用反而亏损。数值由 `disaggregation.py::multiturn_pd` 断言核对。

## 机制与边界

- **decode 侧前缀缓存**：decode 匹配并锁定可复用前缀，之后向 prefill 只请求后缀页（`decode_prefix_len` 语义）；可选的 decode radix cache 为 opt-in，且与 HiSparse、fake 传输后端与多数投机算法不兼容（固定源码字段说明）。
- **L1/L2/L3 分层**：`prefix_len` 表示设备上已命中（L1），`total_prefix_len` 表示承诺给 prefill 的完整前缀（含 host/storage 命中），两者之间缺口由 HiCache 回填；若混淆两者会出现重复传输或缺失页。
- **前缀校验边界**：若启用 KV checksum，decode 侧 radix cache 已复用的前缀未被重新传输，校验只覆盖 prefill 本次发送的页；不要把校验当作对缓存前缀的全量正确性证明。
- **decode KV offload**：可把保留 KV 异步卸载到 host/远端存储并在下一轮回填；retraction 备份策略（cpu_tensor/host_pool/none）决定被抢占请求的 KV 保留或 503 中止。
- **会话路由在引擎之外**：引擎暴露前缀长度与缓存状态，会话亲和/缓存感知路由由 router/proxy 实现；缺少 `conversation_id` 或路由不一致则无法复用。
- **角色切换**：支持运行时 prefill↔decode 切换（KV 池角色无关，重建角色专用结构），用于 KV 持有者排空或会话重放置。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- decode radix cache 开关（与 HiSparse/投机/fake 不兼容）、decode offload 开关、retraction 备份策略：`python/sglang/srt/arg_groups/fields/disagg.py:85-119`。
- decode 前缀匹配与 `prefix_len`/`total_prefix_len`/`decode_prefix_len` 传递：`python/sglang/srt/disaggregation/decode.py:1470-1525`；传输队列提交时保存校验值：`python/sglang/srt/disaggregation/decode.py:2460-2520`。
- prefill 按 `decode_prefix_len` 只发送后缀页：`python/sglang/srt/disaggregation/prefill.py:410-430`。
- `DecodeKVCacheOffloadManager` 类定义：`python/sglang/srt/disaggregation/decode_kvcache_offload_manager.py:46-120`。
- 运行时角色切换说明（KV 池不重分配，仅拆建角色专用结构）：`python/sglang/srt/disaggregation/role_switch.py:1-20`。

## 失效模式与反例

- **缓存永不命中**：下一轮 token 前缀与上一轮不完全一致（系统提示/模板/工具 schema 变化）；比较实际 token id 前缀而非仅 prompt 字符串。
- **代理未复用**：缺少 conversation/session 路由键，或缓存项被驱逐；检查 router 亲和与 decode 缓存淘汰。
- **decode 缓存显存泄漏**：保留 KV 未按租约/过期驱逐；监控缓存占用与驱逐。
- **复用后输出错误**：前缀实际不同或 L1/L2/L3 承诺区间理解错误；核对 `prefix_len` vs `total_prefix_len` 与回填状态。
- **小历史复用变慢**：节省计算小于固定交接/查找开销；按上式设最小复用历史阈值。
- **校验通过仍错**：校验只覆盖新发送后缀，缓存前缀未被重新验证；对强正确性要求需额外一致性检查。

## 未验证项与限制

本卡未运行多轮基准，示例为假设参数；三种实现（decode 保留、双向回传、共享缓存）在固定树中的支持程度不同，不能假定全部可用。旧 Wiki 中 vLLM 行号未在本地固定源码核验；router 侧会话亲和未在本卡验证。

## 相关概念

- [Prefill/Decode Disaggregation](pd-disaggregation.md)
- [KV Handoff](kv-handoff.md)
- [Prefix Cache and Radix Tree](../kv-cache-state/prefix-cache.md)
- [Cache-Aware Routing](../routing-control-plane/cache-aware-routing.md)
- [Cache State Metrics](../observability/cache-state-metrics.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.disaggregation.multiturn`（`knowledge/generic/mechanisms/disaggregation/multiturn-pd.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
