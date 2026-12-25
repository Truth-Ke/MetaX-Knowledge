---
type: Concept
title: GPU 显存规划（GPU Memory Planning）
description: 显存预算 = 设备容量 − 权重 − 激活峰值 − 图/工作池 − 预留 − headroom；剩余可分给 KV token 池，但容量值、KV 字节与各项开销需按模型/硬件实测核对。
tags:
- task.design
- task.validation
- topic.memory
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_gpu-memory-planning
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] gpu-memory-planning
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### gpu-memory-planning
- key: sg-mem-args
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L25-L39
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L25-L39
- key: sg-alloc-pool
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/model_runner.py#L953-L983
  locator: python/sglang/srt/model_executor/model_runner.py:L953-L983
- key: sg-post-capture
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/model_runner_components/kv_pool_runtime.py#L57-L189
  locator: python/sglang/srt/model_executor/model_runner_components/kv_pool_runtime.py:L57-L189
- key: vllm-kv-builder
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/core/kv_cache_config_builder.py#L9-L30
  locator: vllm_metax/v1/core/kv_cache_config_builder.py:L9-L30
- key: kw-hw-memory
  role: reference
  snapshot: serving-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/data/hardware-profiles.yaml#L81-L99
  locator: data/hardware-profiles.yaml:L81-L99
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/weight-memory/gpu-memory-planning.md
  locator: knowledge/generic/mechanisms/weight-memory/gpu-memory-planning.md
aliases:
- mechanism.weight-memory.planning
- memory budget
- KV cache sizing
- gpu memory utilization
- extensible KV cache
- 显存规划
- KV 显存预算
- GPU Memory Planning
- GPU 显存规划（GPU Memory Planning）
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: principle
  kind: doc
  section: 第一性原理与推导
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_gpu-memory-planning
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_gpu-memory-planning
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-mem-args
  - sg-alloc-pool
  - sg-post-capture
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L25-L39; python/sglang/srt/model_executor/model_runner.py:L953-L983; python/sglang/srt/model_executor/model_runner_components/kv_pool_runtime.py:L57-L189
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
  - pin-audit
  locator: vllm_metax/v1/core/kv_cache_config_builder.py:L9-L30
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
- id: kernelwiki-pin
  kind: doc
  section: 跨框架内核与硬件证据
  scope:
    platforms:
    - c500
  evidence:
  - kw-hw-memory
  locator: data/hardware-profiles.yaml:L81-L99
  note: KernelWiki 固定 pin 的硬件档案条目；保留源文件自身的 verified/pending 证据等级，不作性能外推。
gaps: []
---
## 第一性原理与推导

可用 KV 显存预算：`KV_budget = capacity − weights − activations_peak − graph_pools − reserved − headroom`；可容纳 token 数 `≈ floor(KV_budget / kv_bytes_per_token)`。

- 推导算例（与 `derive_checks.py` 一致）：设备容量取 KernelWiki C500 `c500-memory-capacity` runtime-query 值 `68,283,269,120 B = 63.5938 GiB`（仅该容量项经核验，不代表所有卡型）。假设权重 14 GiB、激活峰值 4 GiB、图/池 2 GiB、预留 1 GiB、headroom 5%×容量 = 3.18 GiB → KV 预算 `39.414 GiB`；假设 256 KiB/token → `161,440` token 容量；按 16 token/block → `10,090` blocks。任一项假设变化都会改变结果。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `mem_fraction_static` 为权重+KV 池设定静态显存占比，`max_total_tokens` 可覆盖/限制池大小 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L25-L39`）；`model_runner.py` 在加载模型前根据可用显存配置 KV 池分配器并得出 `max_total_num_tokens` （SGLang pin，`python/sglang/srt/model_executor/model_runner.py:L953-L983`）。
- **假设 [已核对-源码]**：KV pool runtime 在 CUDA graph 捕获后按剩余显存减去 headroom/MM/canary 等预算配置 KV；这体现“捕获后测量”而非仅按规格书相减 （SGLang pin，`python/sglang/srt/model_executor/model_runner_components/kv_pool_runtime.py:L57-L189`）。
- **假设 [已核对-源码]**：vLLM-metax `KVCacheConfigBuilder` 保持 PP 全局块几何、过滤出本地 tensor view （vLLM-metax pin，`vllm_metax/v1/core/kv_cache_config_builder.py:L9-L30`）。
- **假设 [已引用-KernelWiki]**：`hardware-profiles.yaml` 中 C500 `memory_capacity` 为 runtime-query/verified，可用于容量类算术；其它卡型/带宽项不能同类外推 （KernelWiki pin，`data/hardware-profiles.yaml:L81-L99`）。
- **反例（只按容量−权重）**：遗漏激活峰值（长序列/大 batch/视觉 token/投机 verify）、CUDA graph/workspace、通信缓冲、保留显存、碎片与 headroom 会 OOM 或实际池远小于预算。
- **反例（KV bytes/token 固定）**：KV 字节由层数、KV head 数（GQA/MQA）、head dim、dtype、量化、MLA/draft 池、并行切分决定；256 KiB 只是示例假设。量化 KV/轻量模型可能小很多，大模型/长上下文则可能高很多。
- **反例（GPU 标称容量=可用容量）**：驱动/其他上下文/ECC/显示占用与运行时预留会减少可用；KernelWiki 该条是特定 C500 运行时查询值，不应替代其他设备实测。
- **未验证边界**：只验证了容量条目来源；权重/激活/图/预留/headroom/KV-byte 均为假设；未运行真实模型测量 pool。

## 机制与数据流

1. 启动加载权重（可能并行分片/量化/CPU offload）；测量加载后可用显存/权重占用（见 weight-loading 卡）。
2. 捕获图/创建运行时缓冲后，按剩余显存减 headroom/MM/canary 等确定 KV 池大小（`mem_fraction_static`/`max_total_tokens` 可干预） （SGLang pin，`python/sglang/srt/model_executor/model_runner_components/kv_pool_runtime.py:L57-L189`） （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L25-L39`）。
3. 分配 KV 池/块；模型并行（TP/PP/DP）下按本地分片/PP 全局几何物化视图 （vLLM-metax pin，`vllm_metax/v1/core/kv_cache_config_builder.py:L9-L30`）。
4. 运行时按请求/KV 需求分配 block，触发撤回等背压（见 preemption 卡）；投机 draft 池另计（见 speculative-runtime 卡）。
5. 观测：加载后/图捕获后可用显存、实际 KV pool/max_total_num_tokens、OOM/撤回、KV 使用率与每 token 字节实测。

## SGLang 实现证据（pin dab23465）

- `mem_fraction_static`/`max_total_tokens` 字段 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L25-L39`）；加载前显存→KV 分配器 （SGLang pin，`python/sglang/srt/model_executor/model_runner.py:L953-L983`）；图捕获后预算扣减逻辑 （SGLang pin，`python/sglang/srt/model_executor/model_runner_components/kv_pool_runtime.py:L57-L189`）。
- 以上为 pin 源码；算例中的预算数不是其运行时实测。

## vLLM-metax 实现证据（pin 2b99eff7）

- 插件 `KVCacheConfigBuilder` 保持 PP 全局块几何并生成本地视图 （vLLM-metax pin，`vllm_metax/v1/core/kv_cache_config_builder.py:L9-L30`）；平台选择该 builder（见 capacity-planning 卡）。
- 上游 vLLM 显存预算/KV 管理器不在本 pin；不声明其算法。

## 跨框架内核与硬件证据

- KernelWiki C500 内存容量条目为 runtime-query/verified，用于算例的容量输入并保留来源分级 （KernelWiki pin，`data/hardware-profiles.yaml:L81-L99`）；不把该值泛化到 C550/C600U 或其他设备。
- 未引用 pending 的带宽/其他未验证参数。

## 配置与对照

- SGLang：`--mem-fraction-static` 决定静态显存比例；`--max-total-tokens` 覆盖/限制 token 池；上下文长度/并发/chunk/prefill 预算影响激活与 KV 需求 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L25-L39`）。
- 对照：静态分数切分简单但依赖经验；capture 后测量更贴近实际图/workspace；量化权重/KV 减少占用但需 kernel 兼容与精度验证。
- 规划清单：实测 weights、工作峰值、图池、reserved/headroom、每 token KV 字节（含并行/量化/draft），再反推并发/上下文上限。

## 诊断与限制

- 症状：启动后池小于预期/OOM → 查图捕获后预算、mem_fraction_static/max_total_tokens、激活峰值、碎片/保留与 KV 量化/布局。
- 症状：运行中频繁撤回 → 池不足或并发/上下文过长；结合 capacity-planning 与 preemption 卡调整。
- 限制：算例除 C500 容量来源外均为假设；不声明任何硬件上的可服务并发、支持或性能。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.weight-memory.planning`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/weight-memory/gpu-memory-planning.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `weight` / `memory` / `planning`
- 旧结构化字段（历史）：`domain=weight-memory`；`family=memory-planning`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/ebb9cc5f2b26d73222c08e42b32fcf59e831386c>
- <https://github.com/vllm-project/vllm/commit/e97c3cb303f9ba54ed1c73b14f880760cfdfd344>
- <https://github.com/vllm-project/vllm/commit/860da3dafdbb1e24a6aef821b4ca7bceeb9b87d8>
- <https://github.com/vllm-project/vllm/commit/dd08385536adb5a750ab51b7b9406adbf4aec14d>
- <https://github.com/sgl-project/sglang/commit/d6cf2908ce5bd4b24843c165194972257cc97dcc>
- <https://github.com/sgl-project/sglang/commit/0c065671c94c17851f691da1551e3cab8bd99a13>
- <https://github.com/sgl-project/sglang/commit/08315c56df3886d8d584f2766712018402c4f585>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `gpu-memory-planning` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-mem-args`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L25-L39`（static memory fraction for weights + KV pool）。
- `sg-alloc-pool`：SGLang `python/sglang/srt/model_executor/model_runner.py:L953-L983`（KV pool configured from pre-model-load memory; max_total_num_tokens result）。
- `sg-post-capture`：SGLang `python/sglang/srt/model_executor/model_runner_components/kv_pool_runtime.py:L57-L189`（post-capture free memory minus headroom/MM/canary budgets feeds KV config）。
- `vllm-kv-builder`：vLLM-metax `vllm_metax/v1/core/kv_cache_config_builder.py:L9-L30`（plugin keeps global block sizing but filters local tensor views）。
- `kw-hw-memory`：KernelWiki `data/hardware-profiles.yaml:L81-L99`（C500 memory capacity runtime-query value; verified）。

## 配套查阅（草稿）

- 当你要在部署前做权重显存容量与 TP 整除性的准入预检时，查阅配套卡 [服务启动前显存与 TP 预检](../../guides/serving-vram-tp-precheck.md)。
- 当你要把显存预算落到 MetaX/vLLM 启动参数，核对保守 `gpu_memory_utilization` 常量、1024 单位归一化、复制前约束与 `max_model_len` 默认值/算例时，查阅配套卡 [MetaX 服务参数推导 companion](../../../vllm/guides/serve-params-proposal.md)；若要阅读符号化推导流程与选组/复验/exit 码口径，查阅 [vLLM 服务参数推导](../../guides/vllm-serve-params-planning.md)。
