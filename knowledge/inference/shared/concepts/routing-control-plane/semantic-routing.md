---
type: Concept
title: 语义路由（Semantic Routing）
description: 按请求语义/难度/意图路由到不同模型/资源（如小模型优先、大模型兜底）；当前 pin 的 SGLang gateway 策略只按模型/worker 路由，未发现语义分类器实现。
tags:
- task.design
- task.validation
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_semantic-routing
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] semantic-routing
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### semantic-routing
- key: sg-policy-config
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/config/types.rs#L252-L324
  locator: sgl-model-gateway/src/config/types.rs:L252-L324
- key: sg-model-card-classifier
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/core/model_card.rs#L366-L380
  locator: sgl-model-gateway/src/core/model_card.rs:L366-L380
- key: sg-gateway-policy-names
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/sgl-model-gateway/src/config/types.rs#L339-L366
  locator: sgl-model-gateway/src/config/types.rs:L339-L366
- key: vllm-pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: sources/evidence/serving/pin_catalog.md:L316-L326
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/routing-control-plane/semantic-routing.md
  locator: knowledge/generic/mechanisms/routing-control-plane/semantic-routing.md
aliases:
- mechanism.routing-control-plane.semantic
- intent routing
- complexity routing
- model cascade routing
- 语义路由
- 模型级联路由
- Semantic Routing
- 语义路由（Semantic Routing）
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
  locator: derive_checks.py:check_semantic-routing
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_semantic-routing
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
  - sg-model-card-classifier
  - sg-gateway-policy-names
  locator: sgl-model-gateway/src/config/types.rs:L252-L324; sgl-model-gateway/src/core/model_card.rs:L366-L380; sgl-model-gateway/src/config/types.rs:L339-L366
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
  locator: pin_catalog.md:### semantic-routing
  note: 在 vLLM-metax pin 未找到对应插件实现；该 pin 仅含插件，不存在上游 core 对照断言。
gaps: []
---
## 第一性原理与推导

语义路由的典型形态是**模型级联/分类分流**：用轻量分类器或启发式判断请求难度/主题，简单请求走小模型（成本 `C_s`），难请求走大模型（成本 `C_l`），分类/检查成本 `C_chk`，误判/升级概率 `p`（忽略质量损失与重试差异）时：

`E[cost] = C_s + C_chk + p·C_l`。与总是大模型 `C_l` 比较，级联更省当且仅当 `p < (C_l - C_s - C_chk)/C_l`。

- 推导算例（与 `derive_checks.py` 一致）：`C_s=1, C_chk=0.5, C_l=10` → 平衡点 `p=(10-1.5)/10=0.85`；`p=0.3 → E=4.5 <10`；`p=0.9 → E=10.5 >10`（此时不如总用大模型）。注意该式忽略分类错误导致的质量损失/升级重试，质量约束会进一步收紧可行区。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang gateway 的 `policy` 配置字段与策略名列表面向“同一模型选择 worker/池”，枚举中无 semantic/intent 分类策略 （SGLang pin，`sgl-model-gateway/src/config/types.rs:L252-L324`） （SGLang pin，`sgl-model-gateway/src/config/types.rs:L339-L366`）；`model_card.rs` 中的 classifier 元数据是模型卡属性，不是语义路由器 （SGLang pin，`sgl-model-gateway/src/core/model_card.rs:L366-L380`）。
- **假设 [已核对-pin 审计]**：`pin_catalog.md` 对 SGLang gateway 与 vLLM-metax 插件的关键词审计未发现语义路由实现，非相关命中仅为注释中的 "semantics" 等词 （pin 审计 `sources/evidence/serving/pin_catalog.md`）。
- **反例（成本模型假设 p 已知/与质量无关）**：真实分类器有误判：把难请求分到小模型会降低答案质量或需重试（增加 `C_l`/风险）；把简单请求升级到大模型浪费成本。成本最优不等于质量/SLO 最优。
- **反例（模型异构与缓存/负载）**：级联需两套模型部署、tokenizer/模板/输出差异与容量规划；分布漂移会使 p 变化，分类器需监控。
- **反例（把路由键/模型名当语义路由）**：按 `model_id` 选择已配置 worker 只是请求路由；同一模型内按 prompt/路由键选 worker 也不改变模型能力或语义分类。
- **未验证边界**：本批未发现可引用的生产级语义路由器实现；算例为抽象成本，不提供分类器方案/阈值/模型选择。

## 机制与数据流

若采用语义路由（框架外/上层实现，非本 pin 已核对实现）：

1. 接收请求，提取分类特征（文本/嵌入/规则/模型卡分类器元数据等）。
2. 分类器给难度/领域/风险打分，结合阈值决定走小模型/大模型/专用模型（可级联重试）。
3. 路由到目标模型池中的 worker；按成本/质量/SLO 观测并校准阈值。
4. 当前 pin 中可直接核对的是模型/worker 路由（见 request-routing 卡）与模型卡 classifier 字段，不是上述分类器链路 （SGLang pin，`sgl-model-gateway/src/core/model_card.rs:L366-L380`）。

## SGLang 实现证据（pin dab23465）

- gateway `policy` 类型与枚举仅含通用路由策略（random/round_robin/cache_aware/power_of_two/bucket/manual/consistent_hashing/prefix_hash），无语义策略 （SGLang pin，`sgl-model-gateway/src/config/types.rs:L252-L324`） （SGLang pin，`sgl-model-gateway/src/config/types.rs:L339-L366`）。
- `model_card.rs` 的 classifier 元数据属于模型卡描述，不控制请求语义路由 （SGLang pin，`sgl-model-gateway/src/core/model_card.rs:L366-L380`）。
- 以上是 pin 源码的“未发现”证据；不是断言所有 fork/上层网关都无此功能。

## vLLM-metax 实现证据（pin 2b99eff7）

- `pin_catalog.md` 的 pin 审计未发现语义路由器；插件主要提供模型/算子/平台适配与静态 PD proxy （pin 审计 `sources/evidence/serving/pin_catalog.md`）。
- 上游 vLLM 或外部网关是否另有语义路由不在本 pin；不推断。

## 配置与对照

- SGLang gateway 配置的 policy 选择与 worker 路由（见 request-routing 卡）；模型卡中的 classifier 字段不是运行时可切换的语义路由分类器。
- 若要在上层实现：需单独部署分类器/级联逻辑，定义成本、质量/SLO 门槛、降级与回退（超出本批源码证据范围）。
- 对照：request-routing 在固定模型池内按负载/缓存选 worker；semantic-routing 跨模型/难度选择执行路径；PD 路由是阶段级放置。

## 诊断与限制

- 本卡证据边界：只能证明 pin 中未发现语义路由器与 classifier 字段的用途；不能证明不存在其他组件/服务。
- 限制：成本平衡点算例忽略质量损失；不发明阈值、分类模型或性能收益；若需落地语义路由，应作为独立设计项并补实现证据/评测。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.routing-control-plane.semantic`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/routing-control-plane/semantic-routing.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `routing` / `control` / `plane` / `semantic`
- 旧结构化字段（历史）：`domain=routing-control-plane`；`family=semantic-routing`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P2`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/sgl-project/sglang/commit/6e8fe176be9cc0dbbebee3e87a841359f4fa5daa>
- <https://github.com/sgl-project/sglang/commit/4387a94cf218ba870474d7a2a40a632bc4975798>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `semantic-routing` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-policy-config`：SGLang `sgl-model-gateway/src/config/types.rs:L252-L324`（gateway routes workers for one model; no semantic/intent policy variant）。
- `sg-model-card-classifier`：SGLang `sgl-model-gateway/src/core/model_card.rs:L366-L380`（classifier metadata is model-card property, not semantic routing）。
- `sg-gateway-policy-names`：SGLang `sgl-model-gateway/src/config/types.rs:L339-L366`（exhaustive policy name list at pin）。
- `vllm-pin-audit`：`sources/evidence/serving/pin_catalog.md:L316-L326`（pin keyword audit shows no semantic routing implementation; matches are unrelated 'semantics' comments）。
