---
type: Concept
title: 缓存感知路由（Cache-Aware Routing）
description: 网关用近似 radix/前缀匹配启发式判断哪个 worker 可能命中前缀 KV，配合队列负载平衡；它是基于文本匹配的启发式，不是读取真实 KV。
tags:
- task.design
- task.debugging
- topic.kv_cache
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_cache-aware-routing
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] cache-aware-routing
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### cache-aware-routing
- key: sg-cache-aware-doc
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/policies/cache_aware.rs#L1-L57
  locator: sgl-model-gateway/src/policies/cache_aware.rs:L1-L57
- key: sg-cache-aware-select
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/policies/cache_aware.rs#L398-L474
  locator: sgl-model-gateway/src/policies/cache_aware.rs:L398-L474
- key: sg-prefix-hash
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/policies/prefix_hash.rs#L1-L66
  locator: sgl-model-gateway/src/policies/prefix_hash.rs:L1-L66
- key: sg-gateway-pool-tag
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/policies/cache_aware.rs#L82-L106
  locator: sgl-model-gateway/src/policies/cache_aware.rs:L82-L106
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/routing-control-plane/cache-aware-routing.md
  locator: knowledge/generic/mechanisms/routing-control-plane/cache-aware-routing.md
aliases:
- mechanism.routing-control-plane.cache-aware
- prefix-affinity routing
- KV-aware routing
- cache locality routing
- reorg cache aware
- affinity balanced routing
- 缓存感知路由
- 前缀感知路由
- Cache-aware Routing
- 缓存感知路由（Cache-Aware Routing）
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: principle
  kind: doc
  section: 第一性原理与推导
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_cache-aware-routing
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_cache-aware-routing
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-cache-aware-doc
  - sg-cache-aware-select
  - sg-prefix-hash
  - sg-gateway-pool-tag
  locator: sgl-model-gateway/src/policies/cache_aware.rs:L1-L57; sgl-model-gateway/src/policies/cache_aware.rs:L398-L474; sgl-model-gateway/src/policies/prefix_hash.rs:L1-L66
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: doc
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - pin-audit
  locator: pin_catalog.md:### cache-aware-routing
  note: 在 vLLM-metax pin 未找到对应插件实现；该 pin 仅含插件，不存在上游 core 对照断言。
gaps: []
---
## 第一性原理与推导

前缀缓存命中率决定是否省掉重复 prefill：若两请求共享前缀 token，路由到同一 worker 可复用 KV。网关不认识底层 KV 内容，只能根据请求文本/前缀近似估计；同时要防止某 worker 队列过长。

- 匹配率启发式：`match_rate = matched_prefix_chars / input_chars`；若最佳匹配率 `> cache_threshold` 则路由到该 worker；否则/当负载失衡时选择最短队列/最小负载。
- 推导算例（与 `derive_checks.py` 一致）：prompt 1000 字符；w0/w1/w2/w3 匹配字符 800/0/200/0、负载均为 5。最佳 w0，`match_rate=0.8 > 0.5`，路由 w0。若负载示例 max=12、min=2：差 10>abs_thr 2 且 `12 > 2×1.5`，触发失衡判断，此时跳过前缀偏好转向 min-load（网关实际代码按最短队列/阈值决定）。注意算例仅说明策略算术，负载相等时不会因失衡切换。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang gateway `cache_aware.rs` 文档说明使用近似 radix tree 跟踪请求前缀，并配合最短队列/负载阈值平衡；这不是精确 KV 查询 （SGLang pin，`sgl-model-gateway/src/policies/cache_aware.rs:L1-L57`）。
- **假设 [已核对-源码]**：路由选择分支按 `match_rate > cache_threshold` 选最佳匹配，否则或失衡时回退到最短队列/最小负载 worker （SGLang pin，`sgl-model-gateway/src/policies/cache_aware.rs:L398-L474`）。
- **假设 [已核对-源码]**：prefix_hash 策略用 ring（O(log n) 查找）与 load_factor 过载回退；与 radix cache_aware 的 O(prefix_len) 行为不同 （SGLang pin，`sgl-model-gateway/src/policies/prefix_hash.rs:L1-L66`）。
- **假设 [已核对-源码]**：cache_aware 按 `(pool, model)` 维护独立树，避免 prefill/decode/regular 池互相驱逐树状态 （SGLang pin，`sgl-model-gateway/src/policies/cache_aware.rs:L82-L106`）。
- **反例（前缀相同不等于一定会命中）**：worker 可能已驱逐该前缀（radix/LRU 容量）、KV 长度/分块/量化/多模态 token 不一致，或文本字符匹配与实际 tokenizer token 边界不同；匹配率只是代理指标。
- **反例（过度粘性导致负载失衡）**：高缓存阈值把请求都发往热 worker，队列拉长；代码因此引入失衡切换，但阈值需调优。
- **反例（字符/哈希与 token 不对齐）**：字符前缀匹配对多字节/模板/多模态输入可能偏差；prefix_hash 基于文本/前缀哈希，同样不是 token 级 KV 命中保证。
- **未验证边界**：未测 MetaX 上 cache_aware 命中收益或跨 pool 路由；不声明缓存命中率/加速。

## 机制与数据流

1. 网关接收请求并提取输入文本/前缀（多模态/特殊模板需遵循实现规则）。
2. cache_aware 在按 `(pool, model)` 分离的近似 radix tree 中查找最长匹配，估算 `match_rate`。
3. 结合全局/各 worker 队列负载与失衡阈值：若失衡，优先最小负载；否则若 `match_rate > cache_threshold` 选最佳匹配 worker；否则选最短队列/回退策略。
4. 请求进入所选 worker 的引擎调度与 radix prefix cache；实际是否命中由引擎内部缓存状态决定。
5. 观测：网关路由分布、估算匹配率、worker 队列负载、引擎 prefix cache 命中/重算。

## SGLang 实现证据（pin dab23465）

- `policies/cache_aware.rs` 文档与树结构（近似 radix tree + 负载阈值） （SGLang pin，`sgl-model-gateway/src/policies/cache_aware.rs:L1-L57`）。
- 选择分支中的失衡/匹配率判断 （SGLang pin，`sgl-model-gateway/src/policies/cache_aware.rs:L398-L474`）。
- 按 `(pool, model)` 隔离树状态 （SGLang pin，`sgl-model-gateway/src/policies/cache_aware.rs:L82-L106`）；prefix_hash 的 ring/load_factor 路径对照 （SGLang pin，`sgl-model-gateway/src/policies/prefix_hash.rs:L1-L66`）。
- 以上为 pin 源码；未运行网关。

## vLLM-metax 实现证据（pin 2b99eff7）

- `pin_catalog.md` 审计：插件源码没有 cache-aware/前缀路由策略（仅模型/算子/平台补丁与 PD proxy 静态池）；网关/路由属 SGLang gateway 与本 pin 之外的上游 vLLM 组件。
- 不把该缺失解释为“缓存路由无效”。

## 配置与对照

- SGLang gateway 策略配置支持 `cache_aware` 等（policy 枚举见 request-routing 卡）；cache_aware 相关可调参数包括 cache_threshold、负载失衡 abs/rel 阈值与最短队列策略（字段在 gateway config/policy，见 （SGLang pin，`sgl-model-gateway/src/policies/cache_aware.rs:L1-L57`））。
- 对照：round_robin/power_of_two 不感知前缀但更易均衡；prefix_hash 哈希一致性 + 过载回退；cache_aware 以近似前缀树换更高命中但依赖字符/树估计。
- 与 prefix cache 关系：路由只能提高“同 worker 命中概率”；实际 prefix cache 淘汰/分块与请求内容决定命中。

## 诊断与限制

- 症状：估算匹配率高但引擎命中低 → 检查树是否被淘汰、`(pool,model)` 分池、tokenizer/模板/多模态是否改变前缀；查引擎命中指标。
- 症状：worker 负载严重不均 → 检查失衡阈值/cache_threshold 与队列指标，避免过度粘性。
- 限制：不声明 MetaX 上的命中率/吞吐收益；不把字符匹配当 KV 精确保证。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.routing-control-plane.cache-aware`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/routing-control-plane/cache-aware-routing.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `routing` / `control` / `plane` / `cache` / `aware`
- 旧结构化字段（历史）：`domain=routing-control-plane`；`family=cache-affinity`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/0be6d05b5ea92dae61cd83f26fea05a48d227802>
- <https://github.com/vllm-project/vllm/commit/765872e7ed5b6f372f0898a67e48d3365fa28139>
- <https://github.com/vllm-project/vllm/commit/77073c77bc2006eb80ea6d5128f076f5e6c6f54f>
- <https://github.com/sgl-project/sglang/commit/6e8fe176be9cc0dbbebee3e87a841359f4fa5daa>
- <https://github.com/sgl-project/sglang/commit/fcb080bd4007d88c76fd901a07248066b460684a>
- <https://github.com/sgl-project/sglang/commit/eabb11a4c15ae90531deb33bf23616d59c032589>
- <https://github.com/sgl-project/sglang/commit/06bfee965f3135e183d716323b37fe6956dfc43e>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `cache-aware-routing` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-cache-aware-doc`：SGLang `sgl-model-gateway/src/policies/cache_aware.rs:L1-L57`（approximate radix tree + shortest-queue balance thresholds）。
- `sg-cache-aware-select`：SGLang `sgl-model-gateway/src/policies/cache_aware.rs:L398-L474`（imbalance switch and prefix match_rate > cache_threshold routing）。
- `sg-prefix-hash`：SGLang `sgl-model-gateway/src/policies/prefix_hash.rs:L1-L66`（prefix hash ring with load_factor overload fallback; O(log n) vs radix O(prefix_len)）。
- `sg-gateway-pool-tag`：SGLang `sgl-model-gateway/src/policies/cache_aware.rs:L82-L106`（separate trees per (pool, model) so prefill/decode/regular pools do not evict each other）。
