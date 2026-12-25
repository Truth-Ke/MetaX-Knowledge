---
type: Concept
title: CPU 调度路径（CPU Scheduler Path）
description: 每步调度器在 CPU 做收批/状态更新/组批/结果处理，再提交 GPU；overlap 调度可把 CPU 工作与上一批 GPU 执行重叠，但受同步与依赖约束。
tags:
- task.design
- task.optimization
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_cpu-scheduler-path
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] cpu-scheduler-path
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### cpu-scheduler-path
- key: sg-event-loop-overlap
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L1974-L2031
  locator: python/sglang/srt/managers/scheduler.py:L1974-L2031
- key: sg-overlap-arg
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L185-L201
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L185-L201
- key: sg-stage-categories
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/scheduler_stage_metrics.py#L29-L59
  locator: python/sglang/srt/observability/scheduler_stage_metrics.py:L29-L59
- key: vllm-dbo-sm-control
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/dbo.py#L1-L43
  locator: vllm_metax/patch/enhancement/dbo.py:L1-L43
- key: vllm-async-output
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/MRV2/model_runner.py#L1-L26
  locator: vllm_metax/patch/enhancement/MRV2/model_runner.py:L1-L26
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/request-frontend/cpu-scheduler-path.md
  locator: knowledge/generic/mechanisms/request-frontend/cpu-scheduler-path.md
aliases:
- mechanism.request-frontend.cpu-path
- scheduler overhead
- async scheduling
- overlap scheduling
- CPU-bound serving
- 调度器 CPU 路径
- Overlap 调度
- CPU Scheduler Critical Path
- CPU 调度路径（CPU Scheduler Path）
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
  locator: derive_checks.py:check_cpu-scheduler-path
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_cpu-scheduler-path
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-event-loop-overlap
  - sg-overlap-arg
  - sg-stage-categories
  locator: python/sglang/srt/managers/scheduler.py:L1974-L2031; python/sglang/srt/arg_groups/fields/schedule.py:L185-L201; python/sglang/srt/observability/scheduler_stage_metrics.py:L29-L59
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-dbo-sm-control
  - vllm-async-output
  - pin-audit
  locator: vllm_metax/patch/enhancement/dbo.py:L1-L43; vllm_metax/patch/enhancement/MRV2/model_runner.py:L1-L26
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

把单步分成 CPU 调度/提交时间 `C` 与 GPU 执行时间 `G`。同步模式下每步耗时 `C+G`，多步 `N(C+G)`。若将当前批 CPU 处理与上一批 GPU 计算重叠，稳定态约 `N·max(C,G)`（忽略填充/排空与同步）；两批流水填充-排空为 `C+max(C,G)+G`。

- 推导算例（与 `derive_checks.py` 一致）：`C=2ms, G=5ms`。同步每步 7ms；2 步 14ms；overlap 稳定态 2×max=10ms，加速比 1.4；两批流水线含首尾为 `2+5+5=12ms`。若 `C>G`，overlap 后瓶颈转为 CPU，收益消失；若采样/输出复制需要等待 GPU，实际重叠会打折扣。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `event_loop_overlap` 将当前 batch 结果入队、处理上一批结果，在下一批 GPU 运行期间推进 CPU 侧工作 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L1974-L2031`）。
- **假设 [已核对-源码]**：调度字段提供禁用 overlap 调度的开关及 `num_continuous_decode_steps` 等折中（连续解码步数减少调度/通信频率但可能影响交互与混合） （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L185-L201`）。
- **假设 [已核对-源码]**：SGLang 调度阶段指标把 CPU 阶段分为 recv/process/get_next_batch/run_batch/process_result 等计时，用于定位 CPU 瓶颈 （SGLang pin，`python/sglang/srt/observability/scheduler_stage_metrics.py:L29-L59`）。
- **假设 [已核对-源码]**：vLLM-metax DBO 补丁仅放宽类似 CUDA 断言以让 DBO SM 资源控制可初始化，overlap 算法仍属上游 （vLLM-metax pin，`vllm_metax/patch/enhancement/dbo.py:L1-L43`）；MRv2 补丁在条件满足时禁用额外 async output copy stream （vLLM-metax pin，`vllm_metax/patch/enhancement/MRV2/model_runner.py:L1-L26`）。
- **反例（依赖链阻塞）**：采样结果/停止判断/下一批构造依赖当前 GPU 输出（如需要采样 token 才能决定下一批）时，CPU 必须等待同步点；overlap 只能隐藏独立部分，不能无限隐藏。
- **反例（GPU 很快或小批）**：`G` 小时 CPU 调度/launch/Python 开销占主导，增加 GPU 算子优化无效；应减少调度频率/用图捕获/批处理。
- **未验证边界**：算例不含 Python/GIL、ZMQ、序列化、CUDA graph 重放/同步、采样同步与真实 CPU 核数；未测 MetaX 平台实际 C/G。

## 机制与数据流

1. 同步路径：接收/处理请求 → 选批/更新状态 → 提交 GPU 前向 → 等待/取回输出 → 采样 → 后处理/回包；循环。
2. overlap 路径：CPU 在 GPU 执行当前批时准备下一批/处理上一批结果，以双缓冲/事件同步保证依赖；需要管理结果队列与 batch 生命周期。
3. 阶段计时：记录 recv/process/get_next_batch/run_batch/process_result 等 CPU 耗时与 GPU 时间，找最大项。
4. 特殊路径：连续解码多步、DBO/SM 资源控制、异步输出流复制受平台/补丁条件约束。

## SGLang 实现证据（pin dab23465）

- overlap event loop 的队列/处理顺序 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L1974-L2031`）。
- `disable_overlap_schedule`/`num_continuous_decode_steps` 字段说明 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L185-L201`）。
- `scheduler_stage_metrics.py` 的阶段计时分类 （SGLang pin，`python/sglang/srt/observability/scheduler_stage_metrics.py:L29-L59`）。
- 以上为 pin 源码；未剖析 MetaX CPU 开销。

## vLLM-metax 实现证据（pin 2b99eff7）

- `patch/enhancement/dbo.py` 放宽断言使 DBO SM 控制初始化，注释说明 overlap 算法来自上游 （vLLM-metax pin，`vllm_metax/patch/enhancement/dbo.py:L1-L43`）。
- MRv2 `model_runner.py` 条件包装禁用额外 async output copy stream （vLLM-metax pin，`vllm_metax/patch/enhancement/MRV2/model_runner.py:L1-L26`）。
- 上游 vLLM CPU scheduler/overlap 核心不在本 pin；不声明上游全部机制。

## 配置与对照

- SGLang：`--disable-overlap-schedule`（是否启用 overlap）、`--num-continuous-decode-steps` 等（字段见 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L185-L201`））；chunked prefill/TBO 也会影响调度路径（见对应卡）。
- vLLM-metax：DBO SM 控制/异步输出流补丁受条件开关控制（见 （vLLM-metax pin，`vllm_metax/patch/enhancement/dbo.py:L1-L43`） （vLLM-metax pin，`vllm_metax/patch/enhancement/MRV2/model_runner.py:L1-L26`））；不提供通用“CPU 加速”参数。
- 对照：overlap scheduling（隐藏 CPU 调度）与 two-batch overlap（在单批内重叠计算/通信）层次不同，见 microbatch-overlap 卡。

## 诊断与限制

- 症状：GPU 利用率低且每步间隔大 → 看阶段计时/CPU profiler；若 CPU 阶段主导，考虑减少每 token 调度频率、合并步骤或优化 Python/序列化。
- 症状：开启 overlap 后延迟/结果异常 → 检查异步结果生命周期、流/依赖同步与平台补丁路径。
- 限制：两阶段算例是理想模型；不声明具体加速比或 MetaX 平台兼容性。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [inference-request-lifecycle](../inference-request-lifecycle.md)
- [continuous-batching](../scheduling/continuous-batching.md)
- [microbatch-overlap](../scheduling/microbatch-overlap.md)
- [cuda-graph](../graph-compile/cuda-graph.md)
- [gpu-kernel-metrics](../observability/gpu-kernel-metrics.md)
- [distributed-scheduling](../scheduling/distributed-scheduling.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.request-frontend.cpu-path`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/request-frontend/cpu-scheduler-path.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `request` / `frontend` / `cpu` / `path`
- 旧结构化字段（历史）：`domain=request-frontend`；`family=cpu-path`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-02'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/949de0581ae886c12dfc9b10910f4123b60847d5>
- <https://github.com/vllm-project/vllm/commit/4c38b653af940bdd8e70e1e92d9ce7b114facb02>
- <https://github.com/vllm-project/vllm/commit/2f4a9759014e9294b4402aeae0fc25c11b47fc7d>
- <https://github.com/vllm-project/vllm/commit/cd0de48d0883ecb8e1ef350a99baa0c158f58e82>
- <https://github.com/sgl-project/sglang/commit/b0d8a0361b76ffb9f3c79f817d2ce50913f345f3>
- <https://github.com/sgl-project/sglang/commit/d51a1e5d971892d2406441bbdd3d78a9f1c100e6>
- <https://github.com/sgl-project/sglang/commit/4a4dad1cf119ba48627419d0689afbf1378d260d>
- <https://github.com/sgl-project/sglang/commit/fd7743e0e1725f9f24844e6f3446fcf0f9ade815>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `cpu-scheduler-path` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-event-loop-overlap`：SGLang `python/sglang/srt/managers/scheduler.py:L1974-L2031`（overlap loop queues current batch result and processes previous batch）。
- `sg-overlap-arg`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L185-L201`（disable overlap scheduler; num_continuous_decode_steps tradeoff）。
- `sg-stage-categories`：SGLang `python/sglang/srt/observability/scheduler_stage_metrics.py:L29-L59`（CPU scheduler stages timed: recv/process/get_next_batch/run_batch/process_result）。
- `vllm-dbo-sm-control`：vLLM-metax `vllm_metax/patch/enhancement/dbo.py:L1-L43`（plugin relaxes CUDA-like check so DBO SM control can initialize; overlap algorithm upstream）。
- `vllm-async-output`：vLLM-metax `vllm_metax/patch/enhancement/MRV2/model_runner.py:L1-L26`（conditional wrapper disables extra async output copy stream）。
