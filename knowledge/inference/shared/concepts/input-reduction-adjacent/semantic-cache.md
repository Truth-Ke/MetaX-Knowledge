---
type: Concept
title: Semantic Cache
description: 语义缓存：命中率/查找成本/假阳性误差的净收益公式、与精确前缀 KV 缓存的区别与键命名空间；明确固定 SGLang v0522 树无内置语义/响应缓存，仅复用 extra_key/cache_salt 命名空间原语。
tags:
- task.design
- topic.model_serving
- topic.kv_cache
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-radix-key
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L62-L145
  locator: python/sglang/srt/mem_cache/radix_cache.py#L62-L145
  role: primary
- key: sglang-match
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/radix_cache.py#L364-L400
  locator: python/sglang/srt/mem_cache/radix_cache.py#L364-L400
  role: primary
- key: sglang-policy
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_policy.py#L345-L390
  locator: python/sglang/srt/managers/schedule_policy.py#L345-L390
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/input_multimodal.py
  role: evidence
  locator: semantic_cache
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/input-reduction-adjacent/semantic-cache.md
  locator: knowledge/generic/mechanisms/input-reduction-adjacent/semantic-cache.md
  role: reference
aliases:
- mechanism.input-reduction-adjacent.semantic-cache
- response cache
- similarity cache
- embedding cache
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: semcache-net-model
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: semantic_cache
  note: 净收益公式含假阳性误差项与键隔离维度；算例由脚本断言。
- id: semcache-sglang-primitives
  kind: code
  section: 机制与原语边界（SGLang v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-radix-key
  - sglang-match
  - sglang-policy
  locator: radix_cache.py:62-145,364-400; schedule_policy.py:345-390
  note: 引擎仅提供 extra_key/cache_salt 精确前缀命名空间原语；无语义/响应缓存实现。
- id: semcache-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: semantic_cache
  note: 假阳性、陈旧键、跨租户与非幂等副作用是主要边界。
---
## 问题与边界

语义缓存对请求做嵌入相似度检索，命中则直接返回历史响应。相比精确前缀 KV 缓存，它绕过预填充**与**解码，节省更大，但代价是正确性风险：返回的响应可能属于语义相近而实际不同的问题。固定提交 `dab23465` 的 SGLang 树中无内置语义/响应缓存实现（无 `semantic_cache`/`response_cache` 存储、嵌入索引、阈值、TTL 或失效 API）；因此本卡给出净收益模型、键隔离要求与外部实现边界，不声明引擎内功能。

## 第一性原理与公式

设命中率 \(h\)、单次未命中引擎成本 \(C_{engine}\)、查找成本 \(C_{lookup}\)、假阳性率 \(h_{fp}\) 与单次错误代价 \(C_{error}\)：

\[
netSaving \approx h(C_{engine}-C_{lookup})-(1-h)C_{lookup}-h_{fp}C_{error}
\]

命中节省的是整请求计算（prefill+decode），而精确前缀缓存命中只省重复前缀的 prefill；因此同样长度下语义缓存潜在收益更大，但假阳性代价可能使净收益为负。缓存键/命名空间必须包含所有改变答案的维度：模型身份与版本、系统提示/模板哈希、采样相关参数（温度/停止词/工具定义）、租户、检索上下文/知识库版本；否则会返回陈旧或跨租户答案。阈值过高损失召回，阈值过低提高假阳性；应在带标注的复述/相似意图集上测精确率/召回与错误率。

## 数值算例

设 \(C_{engine}=200\) ms（prefill+decode）、\(C_{lookup}=5\) ms、\(h=0.30\)、\(C_{error}=10\) s（错误答案/重试代价）：无假阳性时净收益 \(0.3\times195-0.7\times5=58.5-3.5=55\) ms；若假阳性率 \(h_{fp}=0.005\)（0.5%），扣 \(0.005\times10000=50\) ms，净剩 5 ms；若 \(h_{fp}=0.02\)，扣 200 ms，净为 \(-145\) ms，缓存得不偿失。注意错误代价是单次但不可忽略，且需按业务后果估计。数值由 `input_multimodal.py::semantic_cache` 断言核对（假设参数）。

## 机制与原语边界（SGLang v0522）

固定提交 `dab23465` 中没有语义/响应缓存或嵌入索引；**外部代理/网关**需自行实现检索、阈值、TTL、失效与副作用控制。引擎提供可复用的隔离原语：

- `RadixKey` 携带 `extra_key` 与 `cache_salt`，操作要求两者匹配；不同 `extra_key` 的条目不会共享前缀节点（隔离 LoRA/适配器、salt、缓存版本等）：`python/sglang/srt/mem_cache/radix_cache.py:62-145`；`match_prefix` 按 token id 与可选 `extra_key` 匹配：`python/sglang/srt/mem_cache/radix_cache.py:364-400`。
- 调度策略把 `extra_key` 与 `cache_salt` 传入前缀匹配：`python/sglang/srt/managers/schedule_policy.py:345-390`。外部语义缓存可复用同一命名空间字段，而不是另造一套不一致的键。
- 精确前缀 KV 缓存命中仅跳过前缀 prefill；语义缓存若命中直接返回响应，跳过整个引擎执行。两者可叠加但职责不同：语义层通常位于路由/前端，前缀缓存位于引擎内部。

## 失效模式与反例

- **假阳性答案**：阈值过低或嵌入把不同意图折叠；提高阈值、加词法/元数据校验，并在标注集测错误率。
- **模型/提示变更后返回旧答案**：键漏了模型修订、模板哈希或知识库版本；部署即失效/版本化键。
- **跨租户泄漏**：共享索引无租户分区；使用每租户独立索引或把租户/盐纳入键。
- **命中未缓存但副作用重复**：缓存只对幂等读请求安全；带工具调用/写操作的响应不能直接复用或需幂等键。
- **把前缀缓存当语义缓存**：精确前缀命中不能返回不同后缀问题的答案；两者收益与风险模型不同。
- **误认为引擎已支持**：固定树无此功能；配置中不存在相关开关，需在外部代理实现并监控。

## 未验证项与限制

本卡未运行语义缓存实验，无实测精确率/召回或延迟；所有数值为假设参数。固定树无内置实现，外部嵌入模型、向量库与阈值选择均未在仓库中固定版本，不能宣称可复现的部署方案。

## 相关概念

- [Prefix Cache and Radix Tree](../kv-cache-state/prefix-cache.md)
- [Input Reduction](input-reduction.md)
- [Model Cascade](model-cascade.md)
- [Request Routing](../routing-control-plane/request-routing.md)
- [Cache State Metrics](../observability/cache-state-metrics.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.input-reduction-adjacent.semantic-cache`（`knowledge/generic/mechanisms/input-reduction-adjacent/semantic-cache.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为概念重写并确认固定树无内置语义缓存）。
