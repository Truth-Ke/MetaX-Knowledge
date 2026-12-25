---
type: Concept
title: 流水线并行（Pipeline Parallelism）
description: 按层切分模型到 P 个 stage，用 M 个微批填充流水线；气泡、权重分片与跨 stage 激活传输决定效率。
tags:
- task.design
- topic.parallelism
- topic.data_movement
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_pipeline-parallelism
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] pipeline-parallelism
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### pipeline-parallelism
- key: sg-pp-loop
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_pp_mixin.py#L100-L147
  locator: python/sglang/srt/managers/scheduler_pp_mixin.py:L100-L147
- key: sg-pp-fields
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/parallel.py#L57-L83
  locator: python/sglang/srt/arg_groups/fields/parallel.py:L57-L83
- key: sg-validation-pp
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/validation_hook.py#L150-L210
  locator: python/sglang/srt/arg_groups/validation_hook.py:L150-L210
- key: vllm-pp-balance
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/performance/pp_batch_balance.py#L34-L91
  locator: vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L34-L91
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/pipeline-parallelism.md
  locator: knowledge/generic/mechanisms/parallelism/pipeline-parallelism.md
aliases:
- mechanism.parallelism.pp
- PP
- Pipeline Parallelism
- 流水线并行
- PP 流水线并行
- 流水线并行（Pipeline Parallelism）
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
  locator: derive_checks.py:check_pipeline-parallelism
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_pipeline-parallelism
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-pp-loop
  - sg-pp-fields
  - sg-validation-pp
  locator: python/sglang/srt/managers/scheduler_pp_mixin.py:L100-L147; python/sglang/srt/arg_groups/fields/parallel.py:L57-L83; python/sglang/srt/arg_groups/validation_hook.py:L150-L210
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-pp-balance
  - pin-audit
  locator: vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L34-L91
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

把模型按层切成 `P` 个 stage，每个 stage 持有约 `1/P` 权重；用 `M` 个微批轮流通过各 stage。理想等时 stage 的同步流水线总步数为 `M+P-1`，气泡占比 `(P-1)/(M+P-1)`。

- 推导算例（与 `derive_checks.py` 一致）：`P=4, M=8, 每 stage 时间 10 ms` → 气泡 `3/11 ≈ 27.27%`；理想无气泡 `80 ms`，流水线 `110 ms`，效率 `72.73%`；每 stage 权重约 1/4。增大 M 可降低气泡比例，但会增加在途激活显存与调度开销。
- 跨边界通信：每个微批在相邻 stage 间传激活（体积约 `T·h·b`，可含残差/隐藏状态）；P 越大，stage 数越多，p2p 次数/延迟与 pipeline 调度开销越高。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang PP event loop 采用异步 send + 同步 recv，并按流水线相位在 stage 间转发请求、proxy tensor 与输出；每个 microbatch 按 `pp_size` 跨 stage 推进 （SGLang pin，`python/sglang/srt/managers/scheduler_pp_mixin.py:L100-L147`）。
- **假设 [已核对-源码]**：SGLang 提供 `pp_size`、`pp_max_micro_batch_size`、`pp_async_batch_depth` 等配置；`pp_async_batch_depth` 可用于在末 stage 缓冲输出以重叠计算/CPU 处理 （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L57-L83`）。
- **假设 [已核对-源码]**：SGLang 在某 PP+speculative 场景仅允许 prefill 节点；`--min-free-slots-delay` 在 PP 下不支持（每 microbatch 可分配槽位受上限约束） （SGLang pin，`python/sglang/srt/arg_groups/validation_hook.py:L150-L210`）。
- **反例（stage 不等时）**：实际层耗时/嵌入/输出层不均，流水线节拍由最慢 stage 决定，气泡公式低估损失；负载均衡微批大小或重排层才可能改善。
- **反例（vLLM 插件限制）**：vLLM-metax 的 PP batch-balance patch 仅在 synchronous MRv2、DP=1、FCFS、PP>1、无 speculation 时启用，其他模式委托上游；且其目标是 `ceil(min(全局请求容量, 未完成请求)/PP)` 的软上限，超时请求可超过目标 （vLLM-metax pin，`vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L34-L91`）。
- **未验证边界**：不声明 PP 在 MetaX 上跨机/跨卡效率；p2p 带宽、微批大小与激活显存需实测。

## 机制与数据流

1. 模型按层分为 P 个 stage，各 stage 只加载/运行本段层，权重显存约 1/P（不含嵌入/头共享差异）。
2. scheduler 把请求切成微批，stage 0 执行前向并把中间激活/元数据发给 stage 1，依此类推。
3. 各 stage 以流水线相位重叠：当前微批计算与前后微批的 send/recv/proxy tensor 交错；最后 stage 产出 logits/采样并回传输出或由首 stage 采样（实现相关）。
4. 调度器跟踪 in-flight 微批/请求预算；失败/重排/背压需要跨 stage 协调。

## SGLang 实现证据（pin dab23465）

- `SchedulerPPMixin.event_loop_pp` 注释与实现：每 stage 同序运行、异步 send/同步 recv、转发请求/proxy/output，并支持 async batch depth 缓冲末 stage 输出 （SGLang pin，`python/sglang/srt/managers/scheduler_pp_mixin.py:L100-L147`）。
- PP 字段定义 `pp_size`、`pp_max_micro_batch_size`、`pp_async_batch_depth` （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L57-L83`）。
- `check_pipeline_parallel_compat` 与相关断言限制 PP 与 speculative（部分仅 prefill）及 `min_free_slots_delay` 等组合 （SGLang pin，`python/sglang/srt/arg_groups/validation_hook.py:L150-L210`）。
- 以上为 pin 源码；未运行 PP。

## vLLM-metax 实现证据（pin 2b99eff7）

- `_PPBatchBalance` patch 包装上游 `Scheduler.schedule`：目标是 `max(1, ceil(active/pp_size))`（active=min(max_num_running_reqs, unfinished)），对 decode 行做软上限并保留 in-flight 计数与 prefill 预算，超时（defer 达 pp_size 次）后放行以免饥饿 （vLLM-metax pin，`vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L34-L91`）。
- 插件还通过 `parallel_state.py` 关闭 PP 路径的 all-gather 优化以规避 MACA 陷阱（见 parallelism-composition 卡）。
- 上游 vLLM PP 调度/执行核心不在本 pin；不对其源码行号断言。

## 配置与对照

- SGLang：`pp_size`、`pp_max_micro_batch_size`、`pp_async_batch_depth` （SGLang pin，`python/sglang/srt/arg_groups/fields/parallel.py:L57-L83`）；校验 `(tp_size*pp_size) % nnodes == 0` 及 PP 兼容性 （SGLang pin，`python/sglang/srt/arg_groups/validation_hook.py:L150-L210`）。
- vLLM-metax PP 平衡开关由环境/配置生效条件限定（FCFS、DP=1、synchronous MRv2、PP>1、无 spec） （vLLM-metax pin，`vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L34-L91`）。
- 对照：TP 切单层矩阵（每步 collective）；PP 切层集合（点对点激活传递）；DP 复制副本（请求级）；EP 切专家。

## 诊断与限制

- 症状：增加 P 后吞吐不升 → 检查气泡占比（M 是否足够）、stage 是否不均衡、p2p 是否跨慢链路、是否触发 PP 不兼容开关。
- 症状：PP 下延迟抖动/饥饿 → 检查微批上限、async depth、调度器 PP 平衡补丁是否生效及其启用条件。
- 限制：气泡公式为等时理想模型；不声明 MetaX 实测 PP 收益或最大可用 P。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.parallelism.pp`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/parallelism/pipeline-parallelism.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `parallelism` / `pp`
- 旧结构化字段（历史）：`domain=parallelism`；`family=pipeline-parallel`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/c5832d2ae9431a1672d547c232ec46b1a9051ff0>
- <https://github.com/vllm-project/vllm/commit/e15f20258b4448999eee5c133577bf86bf1693a2>
- <https://github.com/vllm-project/vllm/commit/ce896d69cc80bfd8393d457629cfbc3a9427979d>
- <https://github.com/vllm-project/vllm/commit/d92a765211e4b898c2b0c605926a02f4bee5b3de>
- <https://github.com/vllm-project/vllm/commit/1e88e384a2a67c03c7bfb66f37b732bfa1181589>
- <https://github.com/vllm-project/vllm/commit/663daccfb9e1f39f9f9f93034bf87bc709d91c06>
- <https://github.com/sgl-project/sglang/commit/11383cec3c08e7912c4398838e33eafe529e1732>
- <https://github.com/sgl-project/sglang/commit/c01b2ee0940a6395f929523d0eadbaee60800e92>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `pipeline-parallelism` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-pp-loop`：SGLang `python/sglang/srt/managers/scheduler_pp_mixin.py:L100-L147`（PP stage loop: async send/sync recv, microbatch pipeline, proxy tensors）。
- `sg-pp-fields`：SGLang `python/sglang/srt/arg_groups/fields/parallel.py:L57-L83`（pp_size, pp_max_micro_batch_size, pp_async_batch_depth）。
- `sg-validation-pp`：SGLang `python/sglang/srt/arg_groups/validation_hook.py:L150-L210`（PP compatibility checks (spec only prefill in some cases; min_free_slots_delay unsupported)）。
- `vllm-pp-balance`：vLLM-metax `vllm_metax/patch/enhancement/performance/pp_batch_balance.py:L34-L91`（plugin balances synchronous MRv2 PP decode batches to ceil(active/PP)）。
