---
type: Concept
title: 请求路由（Request Routing）
description: 网关在多个 worker/副本间选择目标：round-robin、random、power-of-two、prefix_hash、cache_aware、bucket 等，策略、负载指标与健康检查共同决定效果。
tags:
- task.design
- task.lookup
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_request-routing
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] request-routing
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### request-routing
- key: sg-policy-config
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/config/types.rs#L252-L316
  locator: sgl-model-gateway/src/config/types.rs:L252-L316
- key: sg-round-robin
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/policies/round_robin.rs#L28-L58
  locator: sgl-model-gateway/src/policies/round_robin.rs:L28-L58
- key: sg-power-of-two
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/policies/power_of_two.rs#L55-L129
  locator: sgl-model-gateway/src/policies/power_of_two.rs:L55-L129
- key: sg-prefix-hash-load
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/policies/prefix_hash.rs#L115-L131
  locator: sgl-model-gateway/src/policies/prefix_hash.rs:L115-L131
- key: vllm-pd-proxy-pools
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/distributed/pd_proxy.py#L2-L12
  locator: vllm_metax/distributed/pd_proxy.py:L2-L12
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/routing-control-plane/request-routing.md
  locator: knowledge/generic/mechanisms/routing-control-plane/request-routing.md
aliases:
- mechanism.routing-control-plane.request
- load balancing
- worker selection
- replica selection
- reorg routing
- bucket-first routing
- power-of-two routing
- P2
- 请求路由
- 负载均衡策略
- Request Routing
- 请求路由（Request Routing）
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
  locator: derive_checks.py:check_request-routing
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_request-routing
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-policy-config
  - sg-round-robin
  - sg-power-of-two
  - sg-prefix-hash-load
  locator: sgl-model-gateway/src/config/types.rs:L252-L316; sgl-model-gateway/src/policies/round_robin.rs:L28-L58; sgl-model-gateway/src/policies/power_of_two.rs:L55-L129
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-pd-proxy-pools
  - pin-audit
  locator: vllm_metax/distributed/pd_proxy.py:L2-L12
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

无状态请求路由的目标是在容量/健康约束下均衡负载并尽量保持亲和性（缓存、会话、PD KV）。常用策略：

- Round-robin：计数器 `mod N_healthy`，严格轮转但可能把请求发到队列长/缓存冷的 worker。
- Power-of-two choices：随机抽两个不同 worker，比较当前负载选较低者；以有限采样获得接近最小负载的效果，负载函数/采样独立影响结果。
- Prefix-hash：按前缀哈希映射 ring；过载判断 `load <= ((total+1)/N)·load_factor`，不满足则回退到其他策略（如最少负载）。
- 推导算例（与 `derive_checks.py` 一致）：worker 负载 `[10,2,8,0]`，加入 1 个在途请求时均值 `(20+1)/4=5.25`；`load_factor=1.25` → 阈值 `6.5625`，超阈值 worker 为 `[0,2]`（即负载 10、8 的 worker 不满足负载条件，需回退/规避）。P2 示例若抽到 worker0/2，则选 `min(10,8)=8`。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang gateway policy 配置枚举包含 random、round_robin、cache_aware、power_of_two、bucket、manual、consistent_hashing、prefix_hash 等 （SGLang pin，`sgl-model-gateway/src/config/types.rs:L252-L316`）；round-robin 用原子计数器对健康 worker 数取模 （SGLang pin，`sgl-model-gateway/src/policies/round_robin.rs:L28-L58`）。
- **假设 [已核对-源码]**：power_of_two 采样两个不同 worker 并选负载较低者，负载指标来自环境/配置且带 fallback （SGLang pin，`sgl-model-gateway/src/policies/power_of_two.rs:L55-L129`）。
- **假设 [已核对-源码]**：prefix_hash 的负载阈值公式为 `((total+1)/N)*load_factor` （SGLang pin，`sgl-model-gateway/src/policies/prefix_hash.rs:L115-L131`）。
- **假设 [已核对-源码]**：vLLM-metax PD proxy 使用静态独立 round-robin 池（不是通用网关策略） （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L2-L12`）。
- **反例（负载指标不匹配/陈旧）**：P2/prefix_hash 依赖 worker 队列/运行负载指标；若指标上报延迟、统计口径不同（请求数 vs token/KV），路由会把请求发到实际过载的 worker；示例中“overloaded”只是按该公式的算术结果。
- **反例（P2 的随机性与亲和性）**：P2 不保证最均匀，也不保留前缀/会话亲和性；对 prefix cache/有状态 worker 可能增加重算或状态错配。
- **反例（round-robin 把坏 worker 算入/健康检查滞后）**：只对 healthy worker 取模，但健康状态更新有滞后；请求可能到达刚失败/退出的 worker，需要客户端重试/代理策略。
- **未验证边界**：未测各策略在 MetaX 上的尾延迟或缓存收益；不把示例排序当基准。

## 机制与数据流

1. 网关维护 worker 列表与健康状态、负载指标（队列/运行请求/自定义）；接收请求与模型/路由键。
2. 按配置策略选 worker：round-robin 轮转；P2 随机两选一；prefix_hash 环查找 + 负载门限回退；bucket 按字符数；cache_aware 按近似前缀等。
3. 转发请求；记录健康/负载反馈（响应时间/队列/错误）供后续选择。
4. 对 PD/有状态路径，另有亲和性约束（见 pd-routing 卡）；对缓存亲和，prefix_hash/cache_aware 提供启发式。
5. 观测：各 worker 请求分布、队列、错误率、路由策略命中/回退；按策略调参。

## SGLang 实现证据（pin dab23465）

- gateway policy 枚举与配置结构 （SGLang pin，`sgl-model-gateway/src/config/types.rs:L252-L316`）。
- round-robin 原子计数器实现 （SGLang pin，`sgl-model-gateway/src/policies/round_robin.rs:L28-L58`）。
- power_of_two 双采样与负载选择、prefix_hash 负载阈值公式 （SGLang pin，`sgl-model-gateway/src/policies/power_of_two.rs:L55-L129`） （SGLang pin，`sgl-model-gateway/src/policies/prefix_hash.rs:L115-L131`）。
- 以上为 pin 源码；未运行网关压测。

## vLLM-metax 实现证据（pin 2b99eff7）

- `distributed/pd_proxy.py` 的静态独立 round-robin 池 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L2-L12`）。
- 通用网关/路由策略不在本 pin 源码（属 SGLang gateway/上游组件）；不声明插件实现这些策略。

## 配置与对照

- SGLang gateway：选择 policy（random/round_robin/cache_aware/power_of_two/bucket/manual/consistent_hashing/prefix_hash），配置负载指标、load_factor、cache_threshold、bucket 参数、健康检查等 （SGLang pin，`sgl-model-gateway/src/config/types.rs:L252-L316`）。
- vLLM-metax：PD proxy 固定静态独立轮询池，无动态策略配置证据；需上层负载均衡器处理更复杂路由 （vLLM-metax pin，`vllm_metax/distributed/pd_proxy.py:L2-L12`）。
- 对照：无状态均衡选 round_robin/P2；前缀亲和选 cache_aware/prefix_hash/consistent_hashing；吞吐敏感 PD 选 bucket/亲和；跨策略选择应结合观测。

## 诊断与限制

- 症状：worker 间负载不均 → 核对负载指标来源/新鲜度、策略阈值与健康检查；P2/轮询无法感知未上报的 token 压力。
- 症状：缓存命中下降/尾延迟升 → 检查是否使用无亲和策略（round_robin/P2）或 prefix_hash 回退过频。
- 限制：不声明 MetaX 上策略性能/缓存命中；不把网关配置存在等同于所有策略都可用或最优。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.routing-control-plane.request`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/routing-control-plane/request-routing.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `routing` / `control` / `plane` / `request`
- 旧结构化字段（历史）：`domain=routing-control-plane`；`family=routing`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/657f2f301a431542a731719fa8c6326deacc317d>
- <https://github.com/vllm-project/vllm/commit/59a6b0411d1817c712728a17fa8c2e0cdb4cf1f9>
- <https://github.com/vllm-project/vllm/commit/c8dcc159214a20650451dcd64b226f56671763f1>
- <https://github.com/vllm-project/vllm/commit/7279374f9108652296a8f38b6f9c7f0585a0cda4>
- <https://github.com/vllm-project/vllm/commit/c68eb98b69f4863d94318fbe9dedf654be0c5945>
- <https://github.com/sgl-project/sglang/commit/6e8fe176be9cc0dbbebee3e87a841359f4fa5daa>
- <https://github.com/sgl-project/sglang/commit/009b31b0100d45629797261c5b61b3f8eaed5ad0>
- <https://github.com/sgl-project/sglang/commit/aedda8377e4521ec402192b3f3aaa9534175b544>
- <https://github.com/sgl-project/sglang/commit/a3abea35609eeeff7e165486dd614963af211161>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `request-routing` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-policy-config`：SGLang `sgl-model-gateway/src/config/types.rs:L252-L316`（gateway policy set: random/round_robin/cache_aware/power_of_two/bucket/manual/consistent_hashing/prefix_hash）。
- `sg-round-robin`：SGLang `sgl-model-gateway/src/policies/round_robin.rs:L28-L58`（atomic counter modulo healthy worker count）。
- `sg-power-of-two`：SGLang `sgl-model-gateway/src/policies/power_of_two.rs:L55-L129`（sample two distinct workers and choose lower load; metric env/fallback）。
- `sg-prefix-hash-load`：SGLang `sgl-model-gateway/src/policies/prefix_hash.rs:L115-L131`（load threshold = ((total+1)/N)*load_factor）。
- `vllm-pd-proxy-pools`：vLLM-metax `vllm_metax/distributed/pd_proxy.py:L2-L12`（vLLM-metax PD proxy uses static independent round-robin pools）。
