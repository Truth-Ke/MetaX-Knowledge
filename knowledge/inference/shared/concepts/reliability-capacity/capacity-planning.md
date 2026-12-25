---
type: Concept
title: 容量规划（Capacity Planning）
description: 用负载×服务时间估副本/资源，再按内存预算与 PD 比例核对；需要留 headroom 并区分排队模型假设与实测校准。
tags:
- task.design
- task.validation
- topic.performance
- topic.model_serving
- topic.deployment
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_capacity-planning
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] capacity-planning
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### capacity-planning
- key: sg-memory-args
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L25-L43
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L25-L43
- key: sg-load-snapshot
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/load_snapshot.py#L190-L237
  locator: python/sglang/srt/managers/load_snapshot.py:L190-L237
- key: sg-alloc-pool
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/model_runner.py#L953-L985
  locator: python/sglang/srt/model_executor/model_runner.py:L953-L985
- key: vllm-kv-builder
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/core/kv_cache_config_builder.py#L9-L30
  locator: vllm_metax/v1/core/kv_cache_config_builder.py:L9-L30
- key: sg-schedule-limits
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L29-L55
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L29-L55
- key: vllm-platform-kv-builder
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/platform.py#L138-L146
  locator: vllm_metax/platform.py:L138-L146
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/reliability-capacity/capacity-planning.md
  locator: knowledge/generic/mechanisms/reliability-capacity/capacity-planning.md
aliases:
- mechanism.reliability-capacity.capacity
- autoscaling
- replica sizing
- P/D ratio
- goodput planning
- 容量估算
- 副本规划
- Capacity Planning
- 容量规划（Capacity Planning）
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
  locator: derive_checks.py:check_capacity-planning
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_capacity-planning
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-memory-args
  - sg-load-snapshot
  - sg-alloc-pool
  - sg-schedule-limits
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L25-L43; python/sglang/srt/managers/load_snapshot.py:L190-L237; python/sglang/srt/model_executor/model_runner.py:L953-L985
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-kv-builder
  - vllm-platform-kv-builder
  - pin-audit
  locator: vllm_metax/v1/core/kv_cache_config_builder.py:L9-L30; vllm_metax/platform.py:L138-L146
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

Little 定律与 Erlang 型容量估算：提供负载 `offered = λ·S`（请求/秒 × 平均服务时间秒，无量纲 Erlangs）。给定目标利用率 `u`，所需并行容量 `C ≈ offered/u`，副本数向上取整。PD 分离时分别按 prefill 与 decode 服务时间定容，并让两端吞吐匹配：`Np·rate_p = Nd·rate_d`。

- 推导算例（与 `derive_checks.py` 一致）：`λ=50 rps, S=0.15s` → offered=7.5 Erlangs；目标利用率 0.7 → `7.5/0.7=10.71 → 11` 个副本。PD 示例：`λ=20 rps`，prefill 服务 0.05s、decode 0.4s、headroom 0.8，则 `Np=ceil(20·0.05/0.8)=ceil(1.25)=2`，`Nd=ceil(20·0.4/0.8)=ceil(10)=10`，比例 2:10（需再与 KV/内存和网络核对）。
- 另一条硬约束是**内存**：KV token 容量 ≈ `floor(KV_budget / KV_bytes_per_token)`（见 gpu-memory-planning 卡）；吞吐定容后仍可能因上下文长/并发高而先耗尽内存。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 用 `mem_fraction_static` 为权重+KV 池设定静态显存比例，并可由 `max_total_tokens` 覆盖/限制 token 池大小 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L25-L43`）；`model_runner.py` 基于加载模型前可用显存配置 KV 池分配器 （SGLang pin，`python/sglang/srt/model_executor/model_runner.py:L953-L985`）。
- **假设 [已核对-源码]**：`load_snapshot.py` 采集加载/运行指标（如 token 用量、等待/运行等），供观测/自动缩放参考 （SGLang pin，`python/sglang/srt/managers/load_snapshot.py:L190-L237`）；它不等于容量证明。
- **假设 [已核对-源码]**：vLLM-metax 平台选用 `MetaX KVCacheConfigBuilder`；builder 注释说明保持 PP 全局块几何、再物化本地 tensor view （vLLM-metax pin，`vllm_metax/platform.py:L138-L146`） （vLLM-metax pin，`vllm_metax/v1/core/kv_cache_config_builder.py:L9-L30`）。
- **反例（Erlang 算术过于乐观/悲观）**：忽略请求长度分布/突发、SLO 尾延迟、冷启动与权重加载、PD 传输与 KV 不均衡、GPU 型号异构；`ceil(offered/u)` 只是起点，不是 SLA 保证。
- **反例（按请求数而非 token/内存定容）**：长上下文请求的 KV 占用可差一个数量级；相同 rps 下长 prompt 先使 KV 或 prefill 计算饱和。
- **未验证边界**：算例没有 MetaX 卡实测服务时间/带宽；不声明任何副本数/配置可满足特定 SLO。

## 机制与数据流

1. 采集业务指标：到达率、输入/输出长度分布、PD 比例、缓存命中、峰值突发、目标打点（TTFT/TPOT）。
2. 压测或单请求测量得到服务时间/吞吐曲线（含批处理效应），按内存与并发限制计算单副本容量。
3. 用 offered/u 或排队模型定副本，并做 PD 两端比例与网络/内存核对。
4. 部署时配置显存比例/KV token 上限/运行并发上限；通过 load snapshot/监控校准并调整 headroom。
5. 建立扩容/缩容与降级策略（队列/限流/PD 扩容）。

## SGLang 实现证据（pin dab23465）

- `mem_fraction_static` 与 `max_total_tokens` 的字段说明 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L25-L43`）；KV 池由 `model_runner` 按加载前可用显存配置 （SGLang pin，`python/sglang/srt/model_executor/model_runner.py:L953-L985`）。
- `load_snapshot.py` 提供加载指标用于容量/自动缩放观测 （SGLang pin，`python/sglang/srt/managers/load_snapshot.py:L190-L237`）。
- 以上是 pin 源码中的配置/观测接口；未验证其数值准确性。

## vLLM-metax 实现证据（pin 2b99eff7）

- 插件平台选择 `MetaX KVCacheConfigBuilder`，在保持 PP 全局块几何的同时物化本地视图 （vLLM-metax pin，`vllm_metax/platform.py:L138-L146`） （vLLM-metax pin，`vllm_metax/v1/core/kv_cache_config_builder.py:L9-L30`）。
- 上游 vLLM 调度/容量核心不在本 pin；不声明上游指标或自动扩缩容实现。

## 配置与对照

- SGLang：`--mem-fraction-static`、`--max-total-tokens`、`--max-running-requests`、`--max-queued-requests`（见 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L29-L55`））、chunked prefill 等相关参数需联合评估。
- vLLM-metax：KV 配置构建由插件平台选择；容量字段仍由上游配置体系驱动（不在本 pin 源码范围）。
- 对照：吞吐容量（rps/token/s）与内存容量（KV tokens）是两个独立约束；容量规划同时取两者与尾延迟/headroom 的最小值。

## 诊断与限制

- 症状：GPU 利用率高但吞吐不达预期 → 区分 compute-bound（prefill/大 batch）与 KV 容量/撤回（见 admission-backpressure 卡）。
- 症状：扩副本后仍超时 → 检查 PD 上下游是否匹配、队列/超时、模型加载冷启动与网络存储瓶颈。
- 限制：算例忽略分布/突发与异构；不含 MetaX 硬件性能参数；不提供任何 SLO 承诺。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.reliability-capacity.capacity`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/reliability-capacity/capacity-planning.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `reliability` / `capacity`
- 旧结构化字段（历史）：`domain=reliability-capacity`；`family=capacity-planning`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P2`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/860da3dafdbb1e24a6aef821b4ca7bceeb9b87d8>
- <https://github.com/vllm-project/vllm/commit/e97c3cb303f9ba54ed1c73b14f880760cfdfd344>
- <https://github.com/vllm-project/vllm/commit/ebb9cc5f2b26d73222c08e42b32fcf59e831386c>
- <https://github.com/vllm-project/vllm/commit/dafbef15a1c879c64ebb99427917e4ca8d5bca1e>
- <https://github.com/sgl-project/sglang/commit/3e0df54d9b1a6be2b78243ebde149bfefb872efd>
- <https://github.com/sgl-project/sglang/commit/97ba99067dc1915771edc96972a8dbd08dc21148>
- <https://github.com/sgl-project/sglang/commit/8702b3b3b82c772b790b38e0284e7b05c6738aca>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `capacity-planning` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-memory-args`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L25-L43`（mem_fraction_static and max_total_tokens）。
- `sg-load-snapshot`：SGLang `python/sglang/srt/managers/load_snapshot.py:L190-L237`（load metrics used for sizing/autoscaling observation）。
- `sg-alloc-pool`：SGLang `python/sglang/srt/model_executor/model_runner.py:L953-L985`（KV pool allocator configured from pre-model-load memory）。
- `vllm-kv-builder`：vLLM-metax `vllm_metax/v1/core/kv_cache_config_builder.py:L9-L30`（plugin keeps PP-global geometry while materializing local tensor views）。
- `sg-schedule-limits`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L29-L55`（engine-side max_running/max_queued_requests）。
- `vllm-platform-kv-builder`：vLLM-metax `vllm_metax/platform.py:L138-L146`（platform selects MetaX KVCacheConfigBuilder）。
