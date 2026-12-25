---
type: Concept
title: Tenant Isolation
description: 多租户适配器隔离：缓存键命名空间（adapter/lora_id、cache_salt）、槽位公平与饥饿排空、引用计数卸载竞态；SGLang v0522 源码定位与限制。
tags:
- task.design
- topic.kv_cache
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-req-extra
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L1133-L1141
  locator: python/sglang/srt/managers/schedule_batch.py#L1133-L1141
  role: primary
- key: sglang-registry
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/lora_registry.py#L65-L200
  locator: python/sglang/srt/lora/lora_registry.py#L65-L200
  role: primary
- key: sglang-drainer
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/lora/lora_drainer.py#L25-L60
  locator: python/sglang/srt/lora/lora_drainer.py#L25-L60
  role: primary
- key: sglang-admin
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L1117-L1118
  locator: python/sglang/srt/entrypoints/http_server.py#L1117-L1118
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/adapter.py
  role: evidence
  locator: tenant_isolation
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/adapter-serving/tenant-isolation.md
  locator: knowledge/generic/mechanisms/adapter-serving/tenant-isolation.md
  role: reference
aliases:
- mechanism.adapter-serving.isolation
- multi-tenant LoRA
- adapter fairness
- cache isolation
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: tenant-namespace-math
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: tenant_isolation
  note: 缓存键需包含所有受租户控制维度；加盐重算代价与公平槽位折中公式。
- id: tenant-sglang-keys
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-req-extra
  - sglang-registry
  locator: schedule_batch.py:1133-1141; lora_registry.py:65-200
  note: lora_id 拼入 extra_key、cache_salt 单列；注册表引用计数协调卸载。
- id: tenant-sglang-fairness
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-drainer
  - sglang-admin
  - derivation
  locator: lora_drainer.py:25-60; http_server.py:1117-1118
  note: 饥饿排空与管理鉴权存在，但不等于完整每租户配额/请求级授权。
---
## 问题与边界

多个租户共享同一基座与适配器池时，没有隔离会出现三类问题：租户 A 的提示命中租户 B 的前缀 KV 导致输出泄漏；某租户大量适配器把其他租户的适配器挤出批次槽位；一个租户的长生成/多请求让另一租户适配器等待饥饿。隔离同时是**缓存命名空间**问题与**调度公平**问题。本卡讨论键隔离、配额/槽位公平与生命周期竞态；跨租户鉴权与网络隔离不在推理机制范围内。

## 第一性原理与公式

**缓存键隔离**：前缀 KV 复用的正确性要求两个请求在以下所有影响 KV 的维度相同：token 序列、模型权重、适配器身份、多模态输入、租户/引擎命名空间盐（salt）。任一维度不同却共享键，就是正确性事故（信息泄漏或数值错误），不是性能问题。形式化地，缓存键
\[
K=f(tokens,\ model,\ adapter,\ mm,\ salt)
\]
必须对每个受租户控制的维度单射/抗碰撞。加盐使跨租户相同前缀的命中率从 \(h_{shared}\) 降到 \(h_{isolated}\)（通常接近 0，除非同租户内有重复），代价是重新计算前缀：

\[
\Delta Work = 2\cdot P\cdot H_{tokens}\ \text{FLOPs}
\]

若前缀被前缀缓存命中，未加盐时这些 token 的预填充被跳过；加盐后必须重算。只有当隔离合规要求高于算力节省，或租户内前缀复用的收益足以覆盖时，加盐才合理。

**公平调度**：在批槽位/适配器槽位固定时，静态额度 \(q_i\)（\(\sum q_i\le K\)）保护小租户，但当一个租户空闲时会浪费容量；工作守恒借用能提高利用率，但需要弹性回收或抢占机制，否则新到租户仍等待。最小吞吐最大化（max-min）要求按租户记账并限制单个租户占用的请求槽/适配器槽。

**驱逐公平**：全局 LRU 在偏斜流量下会被大租户的热适配器占满，导致小租户每次 miss。为每租户预留至少一个槽位可把小租户命中率从 0 提升到其租户内复用率，代价是大租户可用槽位减少。是否划算取决于流量比与加载代价。

## 数值算例

- 共享 1024-token 系统提示、7B 参数、\(F=300\) TFLOP/s：隔离加盐导致无法命中时，重算代价 \(2\times7e9\times1024=14.336\) TFLOPs，约 47.79 ms（理想算力口径）。这说明"默认共享前缀缓存"与"严格租户隔离"的取舍不可忽略。
- 批槽位 4 个：租户 A 有 5 个热适配器占 80% 流量，租户 B 有 1 个适配器占 20%。若全局 LRU 允许 A 占满 4 槽，B 每次请求都可能 miss（命中率 0）；预留 1 槽给 B 后 B 命中率 100%，A 可用 3 槽（示意覆盖 3/5 热适配器）。这是隔离换整体命中率的典型权衡。
- 若每租户固定配额 50/100 且仅 A 活跃，B 的 50 容量空闲，整体利用率上限 50%；工作守恒借用可接近 100%，但需处理 B 到达时的回收时延。

以上由 `adapter.py::tenant_isolation` 断言核对。

## 机制与实现要点

- **适配器身份注入缓存键**：请求级 `lora_id` 参与 `extra_key`（树/存储命名空间），`cache_salt` 单独字段同时命名树、存储与 KV 事件；只把 salt 存在日志而没进键不会隔离。
- **注册表引用计数**：派发时 `acquire` 适配器、完成时 `release`；卸载先 unregister 并 `wait_for_unload` 到计数为 0 才通知各 rank 释放，避免在途请求使用被卸载权重。管理接口与推理接口一般使用不同鉴权等级（管理密钥），但请求级适配器选择是否租户可见/可授权取决于上层网关。
- **饥饿排空（drain）**：跟踪每适配器等待请求数、最大等待时间、运行中最大剩余 token；当等待超阈值且批次适配器槽位满时，调度器可优先排空该适配器对应请求（允许一定调度容忍度），释放槽位给等待者。没有这类机制时，小租户适配器可能长期进不了批。
- **全局上限不是租户配额**：`max_loaded_loras` 等全局限制只保证总资源，不防止单一租户耗尽；需要每租户配额/限流或路由层隔离。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `Req.__init__` 当 `lora_id is not None` 时将其拼接到 `extra_key`；`cache_salt` 单独保存（可为 `None`）：`python/sglang/srt/managers/schedule_batch.py:1133-1141`。这给出适配器与 salt 两个独立命名维度。
- `LoRARegistry` 提供 `unregister`、`acquire`、`release`、`wait_for_unload`：`python/sglang/srt/lora/lora_registry.py:65-200`；用于卸载与在途请求的引用计数协调。
- `LoRADrainer` 与 `AdapterStats` 统计每适配器等待请求数、最大等待时长与运行中最大剩余 token，并以 `is_starving`（等待时间>阈值且等待数>0）与调度容忍度支持排空：`python/sglang/srt/lora/lora_drainer.py:25-60`。
- 管理接口鉴权：`http_server.py` 中相关端点检查 `admin_api_key`，缺失时返回专用缺失响应：`python/sglang/srt/entrypoints/http_server.py:1117-1118`。注意这是管理面保护，不等于请求级按租户授权适配器。

## 失效模式与反例

- **跨租户缓存命中/泄漏**：缓存键漏了适配器 id 或 salt；排查时对比请求的 `extra_key`/`cache_salt` 与 KV 事件记录，而不是只看 HTTP 头部。
- **小租户饥饿**：全局 LRU/全局 `max_loaded_loras` 无租户配额，或未启用排空/调度容忍度；观察每适配器等待时间分布。
- **卸载竞态**：请求仍在执行而管理端卸载适配器，未经过引用计数等待；应看到 `wait_for_unload` 阻塞直到计数归零。
- **加盐后吞吐下降**：跨租户共享前缀不再命中，重算量按上式增加；这是隔离的预期代价，不是缓存失效 bug。
- **静态配额浪费**：空闲租户额度不可借用时容量利用率下降；需要借用/回收到期策略。
- **把管理鉴权当租户隔离**：任何持有普通 API key 的客户端若能指定任意适配器名，仍可能越权使用他人适配器；租户到适配器的授权必须在路由/网关或上层准入实现。

## 未验证项与限制

本卡未测多租户压测或公平性指标，数值为公式推导。SGLang 固定树中的引用计数/排空机制只解决生命周期与调度公平的一部分；跨租户认证、每租户限流与配额策略在该树中并无完整证据，不应假定"支持多租户隔离"。旧 Wiki 引用的 `req.py` 路径在固定树中不存在（`Req` 实际在 `schedule_batch.py`），故以实际路径为准；vLLM 管理 API 细节未在本地固定源码核验。

## 相关概念

- [Adapter Memory](adapter-memory.md)
- [Heterogeneous Adapter Batching](heterogeneous-batching.md)
- [Prefix Cache and Radix Tree](../kv-cache-state/prefix-cache.md)
- [Cache State Metrics](../observability/cache-state-metrics.md)
- [Cache-Aware Routing](../routing-control-plane/cache-aware-routing.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.adapter-serving.isolation`（`knowledge/generic/mechanisms/adapter-serving/tenant-isolation.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
