---
type: Concept
title: Model Cascade
description: 模型级联：两档成本/质量/升级概率公式、升级阈值与延迟可加边界、置信信号与副作用风险；明确固定 SGLang v0522 无内置级联路由器，仅有 /v1/decisions、/v1/systemone 与 logprob 等可组合原语。
tags:
- task.design
- topic.model_serving
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-decisions
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_decisions.py#L72-L100
  locator: python/sglang/srt/entrypoints/openai/serving_decisions.py#L72-L100
  role: primary
- key: sglang-decisions-check
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_decisions.py#L130-L145
  locator: python/sglang/srt/entrypoints/openai/serving_decisions.py#L130-L145
  role: primary
- key: sglang-http-decisions
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L1993-L2005
  locator: python/sglang/srt/entrypoints/http_server.py#L1993-L2005
  role: primary
- key: sglang-systemone
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L2115-L2120
  locator: python/sglang/srt/entrypoints/http_server.py#L2115-L2120
  role: primary
- key: sglang-clef
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L2410-L2415
  locator: python/sglang/srt/entrypoints/http_server.py#L2410-L2415
  role: primary
- key: sglang-logprob
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/io_struct.py#L230-L236
  locator: python/sglang/srt/managers/io_struct.py#L230-L236
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/input_multimodal.py
  role: evidence
  locator: model_cascade
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/input-reduction-adjacent/model-cascade.md
  locator: knowledge/generic/mechanisms/input-reduction-adjacent/model-cascade.md
  role: reference
aliases:
- mechanism.input-reduction-adjacent.model-cascade
- model routing
- escalation
- small-model-first
- confidence routing
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: cascade-cost-quality
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: model_cascade
  note: 两档级联成本/质量/升级率与延迟可加公式；算例由脚本断言。
- id: cascade-sglang-primitives
  kind: code
  section: 机制与原语边界（SGLang v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-decisions
  - sglang-decisions-check
  - sglang-http-decisions
  - sglang-systemone
  - sglang-clef
  - sglang-logprob
  locator: serving_decisions.py:72-100,130-145; http_server.py:1993,2115-2120,2410-2415; io_struct.py:230-236
  note: 引擎提供 decision 评分/SystemOne 路由与 logprob 信号，但无内置级联路由器。
- id: cascade-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: model_cascade
  note: 置信失准、升级抖动、重复副作用与尾延迟是边界。
---
## 问题与边界

模型级联让小模型先答、置信不足时升级到大模型。收益在于多数请求留在便宜档；风险是升级信号失准导致错误答案外泄或升级率过高反而更慢/更贵。级联必须处理：置信度/校验器校准、升级的附加延迟（已升级请求延迟为 \(T_s+T_{chk}+T_l\)）、工具/写操作副作用不能重复执行、以及跨模型路由与部署版本一致。固定提交 `dab23465` 的 SGLang 单引擎只服务一个模型，没有内置 model cascade 路由器；本卡给出判据并列出可组合的前端点/置信原语。

## 第一性原理与公式

两档级联：小模型成本 \(C_s\)、大模型成本 \(C_l\)、校验成本 \(C_{chk}\)、升级概率 \(p\)：

\[
E[cost]=C_s+C_{chk}+p\,C_l,\qquad E[quality]=(1-p)Q_s+p\,Q_l-R_{err}
\]

其中 \(R_{err}\) 为路由/验证错误惩罚。相对总是用大模型，级联在满足质量目标 \(Q^*\) 下更便宜的条件近似：

\[
p^* < \frac{C_l-C_{target}}{C_l-C_s+C_{chk}}
\]

质量约束反过来给出所需升级率：\(p\ge (Q^*-Q_s)/(Q_l-Q_s)\)（忽略路由错误项时）。若 \(Q_s\) 与 \(Q_l\) 差距小或 \(Q^*\) 接近 \(Q_l\)，需要几乎全部升级，级联无收益。延迟上，未升级请求为 \(T_s+T_{chk}\)，升级请求为 \(T_s+T_{chk}+T_l\)，因此升级路径比直接大模型更慢，必须在目标分布上同时看平均与 p99。

## 数值算例

设 \(C_s=20\) ms、\(C_l=200\) ms、\(C_{chk}=2\) ms、升级率 \(p=0.10\)：\(E[cost]=20+2+0.1\times200=42\) ms，远低于 200 ms；若小模型质量 \(Q_s=0.80\)、大模型 \(Q_l=0.98\)，则 \(E[quality]=0.9\times0.80+0.1\times0.98=0.818\)。若要达到 \(Q^*=0.95\)，需 \(p=(0.95-0.80)/(0.98-0.80)=0.833\)，成本 \(22+0.833\times200=188.7\) ms（接近大模型）且升级请求延迟 \(20+2+200=222\) ms 高于直接大模型。按成本 42 ms 为目标的成本交叉阈值 \(p^*=(200-42)/(200-20+2)=0.868\)。数值由 `input_multimodal.py::model_cascade` 断言核对（忽略路由错误与网络开销）。

## 机制与原语边界（SGLang v0522）

固定树无内置级联路由器；可作为外部级联组件的前端原语：

- `/v1/decisions`：对选择/打分/是-否类问题按候选评分作答而不生成，需要普通生成模型+聊天模板即可，但拒绝 decision 专用 checkpoint：`python/sglang/srt/entrypoints/openai/serving_decisions.py:72-100`、`python/sglang/srt/entrypoints/openai/serving_decisions.py:130-145`；路由定义 `v1_decisions_request`：`python/sglang/srt/entrypoints/http_server.py:1993` 起。
- `/v1/systemone` 服务 decision/pointer-head checkpoint，可作为非生成式分类档：`python/sglang/srt/entrypoints/http_server.py:2115-2120`；Clef/decision checkpoint 仅经该路由验证与暴露：`python/sglang/srt/entrypoints/http_server.py:2410-2415`。
- 生成档置信信号：`return_logprob` 与 `top_logprobs_num` 暴露逐 token 对数概率/局部候选分布，供阈值策略使用：`python/sglang/srt/managers/io_struct.py:230-236`。
- 这些是**可组合原语**，不是级联运行时：路由、阈值校准、升级重试、缓存与身份一致性需在外部代理/网关实现。

## 失效模式与反例

- **置信失准**：小模型高置信地答错（过度自信）；需在标注集按任务校准阈值并报告可靠性曲线，不能只用原始 logprob。
- **升级抖动/成本倒挂**：\(p\to1\) 时级联比总是大模型更贵且更慢；按任务类别预路由或对该类禁用级联。
- **副作用重复**：小模型已执行工具调用/写入后再升级导致重复副作用；升级应发生在副作用之前或使用幂等键。
- **附加延迟破坏尾 SLO**：升级请求串行执行小档+校验+大档；若 p99 SLO 严格，直接大模型可能更好。
- **多模型版本/提示不一致**：小大模型的聊天模板/工具 schema 不同造成输出不可比；冻结模板与版本并纳入评测。
- **误以为引擎内置级联**：固定树单引擎单模型，无跨模型路由；需在网关实现并监控升级率/成本。

## 未验证项与限制

本卡未运行级联实验，无实测质量/延迟；数值为解析推导。固定树只确认上述前端原语存在，不构成级联实现或质量保证；路由错误项 \(R_{err}\) 在实际中难以估计，需业务评测。

## 相关概念

- [Input Reduction](input-reduction.md)
- [Semantic Cache](semantic-cache.md)
- [Request Routing](../routing-control-plane/request-routing.md)
- [Latency, Throughput, Goodput](../latency-throughput-goodput.md)
- [Structured Output](../sampling-structured-output/structured-output.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.input-reduction-adjacent.model-cascade`（`knowledge/generic/mechanisms/input-reduction-adjacent/model-cascade.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为概念重写并确认固定树无内置级联）。
