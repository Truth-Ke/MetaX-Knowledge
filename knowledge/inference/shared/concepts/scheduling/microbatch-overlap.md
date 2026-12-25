---
type: Concept
title: 微批重叠（Microbatch Overlap）
description: 把 batch/序列拆成两块（two-batch overlap / TBO）或让 CPU 调度与 GPU 执行重叠，以隐藏调度/通信；受依赖、拆分导致的注意力/序列边界与同步限制。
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
  locator: derive_checks.py:check_microbatch-overlap
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] microbatch-overlap
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### microbatch-overlap
- key: sg-event-loop-overlap
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L1974-L2031
  locator: python/sglang/srt/managers/scheduler.py:L1974-L2031
- key: sg-two-batch
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/two_batch_overlap.py#L79-L121
  locator: python/sglang/srt/batch_overlap/two_batch_overlap.py:L79-L121
- key: sg-tbo-threshold
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/two_batch_overlap.py#L100-L134
  locator: python/sglang/srt/batch_overlap/two_batch_overlap.py:L100-L134
- key: sg-overlap-arg
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L185-L205
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L185-L205
- key: vllm-dbo-sm-control
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/dbo.py#L1-L41
  locator: vllm_metax/patch/enhancement/dbo.py:L1-L41
- key: vllm-async-output
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/MRV2/model_runner.py#L1-L24
  locator: vllm_metax/patch/enhancement/MRV2/model_runner.py:L1-L24
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/microbatch-overlap.md
  locator: knowledge/generic/mechanisms/scheduling/microbatch-overlap.md
aliases:
- mechanism.scheduling.microbatch
- async scheduling
- dual batch overlap
- DBO
- TBO
- SBO
- overlap scheduler
- 微批重叠
- TBO/DBO
- Microbatch and Overlap
- 微批重叠（Microbatch Overlap）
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
  locator: derive_checks.py:check_microbatch-overlap
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_microbatch-overlap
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
  - sg-two-batch
  - sg-tbo-threshold
  - sg-overlap-arg
  locator: python/sglang/srt/managers/scheduler.py:L1974-L2031; python/sglang/srt/batch_overlap/two_batch_overlap.py:L79-L121; python/sglang/srt/batch_overlap/two_batch_overlap.py:L100-L134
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
  locator: vllm_metax/patch/enhancement/dbo.py:L1-L41; vllm_metax/patch/enhancement/MRV2/model_runner.py:L1-L24
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

资源/阶段可并行时，总时间由串行求和变为取最大。对调度时间 `C` 与 GPU 时间 `G`：同步 `N(C+G)`，重叠稳定态近似 `N·max(C,G)`；两批流水填充-排空为 `C+max(C,G)+G`。

- 推导算例（与 `derive_checks.py` 一致）：`C=2ms, G=5ms, N=4`。同步 `4×7=28ms`；完全重叠稳定态 `4×5=20ms`（加速 1.4）；两批流水含首尾 `2+5+5=12ms` vs 同步两步 `14ms`。若 `C>G`，重叠后瓶颈变为 CPU，加速消失。TBO 则把一批拆成两块以重叠不同资源（如计算与通信/不同 kernel），拆分本身可能切断序列（见条件）。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `event_loop_overlap` 在 GPU 执行当前批时处理上一批结果/准备下一批 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L1974-L2031`）；调度字段含禁用 overlap 与 `num_continuous_decode_steps` 等开关 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L185-L205`）。
- **假设 [已核对-源码]**：SGLang TBO（`two_batch_overlap.py`）把 batch/序列拆成两块以重叠执行，拆分可能切断一个序列；是否拆分由 token 分布/阈值触发 （SGLang pin，`python/sglang/srt/batch_overlap/two_batch_overlap.py:L79-L121`） （SGLang pin，`python/sglang/srt/batch_overlap/two_batch_overlap.py:L100-L134`）。
- **假设 [已核对-源码]**：vLLM-metax DBO 补丁仅放宽类似 CUDA 断言以初始化 DBO SM 资源控制，重叠算法来自上游 （vLLM-metax pin，`vllm_metax/patch/enhancement/dbo.py:L1-L41`）；MRv2 补丁按条件默认禁用额外 async output copy stream （vLLM-metax pin，`vllm_metax/patch/enhancement/MRV2/model_runner.py:L1-L24`）。
- **反例（依赖阻止重叠）**：采样结果、停止判断、下一批决策依赖当前 GPU 输出时必须同步等待；TBO 若两块间存在 attention/通信依赖或 KV 写入顺序要求，重叠受限于依赖图。
- **反例（拆分序列的副作用）**：TBO 切断序列会改变注意力可见性/需要跨块通信或边界处理；实现必须保证数学等价（不能简单切两半独立算）。
- **反例（小批/阈值以下）**：小 batch 拆分两块增加 kernel launch/调度/同步开销，可能慢于不拆；阈值/形状选择关键。
- **未验证边界**：两资源模型是理想化算例；未测 MetaX 上 overlap scheduling/TBO/DBO 的真实加速或兼容性；不同模型/attention 后端/TBO 支持条件不同。

## 机制与数据流

1. **调度重叠（CPU/GPU）**：CPU 在 GPU 运行当前批时准备下一批/处理上批结果，通过事件/队列确保依赖与结果生命周期。
2. **Two-batch overlap（批内拆分）**：将当前批/序列拆成两 sub-batch/块，按依赖把不同子块的计算/通信排程到不同资源流/引擎，最后合并结果；可能需特殊 attention/通信处理。
3. **DBO/平台补丁**：SM 资源控制初始化与输出复制流条件开关影响可用重叠路径。
4. 观测：GPU 空泡/时间线、CPU 调度与 GPU 时长对比、通信/计算重叠度、TBO 拆分命中与正确性回归。

## SGLang 实现证据（pin dab23465）

- overlap event loop 的队列/处理顺序 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L1974-L2031`） 与开关字段 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L185-L205`）。
- TBO 拆分逻辑（可切序列）与 token 分布阈值触发 （SGLang pin，`python/sglang/srt/batch_overlap/two_batch_overlap.py:L79-L121`） （SGLang pin，`python/sglang/srt/batch_overlap/two_batch_overlap.py:L100-L134`）。
- 以上为 pin 源码；未做时间线剖析。

## vLLM-metax 实现证据（pin 2b99eff7）

- `patch/enhancement/dbo.py` 仅放松 DBO SM 控制初始化断言，算法在上游 （vLLM-metax pin，`vllm_metax/patch/enhancement/dbo.py:L1-L41`）。
- MRv2 `model_runner.py` 条件禁用额外 async output copy stream （vLLM-metax pin，`vllm_metax/patch/enhancement/MRV2/model_runner.py:L1-L24`）。
- 上游 vLLM overlap/TBO 核心不在本 pin；不声明其支持范围。

## 配置与对照

- SGLang：overlap 调度开关/连续 decode 步数、TBO 开关/阈值（字段/源码见 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L185-L205`） （SGLang pin，`python/sglang/srt/batch_overlap/two_batch_overlap.py:L100-L134`））；与 chunked prefill、投机解码、DP attention 等可能互斥（见各卡/源码条件）。
- vLLM-metax：DBO/异步输出流补丁受条件开关约束（见 （vLLM-metax pin，`vllm_metax/patch/enhancement/dbo.py:L1-L41`） （vLLM-metax pin，`vllm_metax/patch/enhancement/MRV2/model_runner.py:L1-L24`））。
- 对照：overlap scheduling 隐藏 CPU 调度；TBO 隐藏批内计算/通信；microbatch 拆分可能改变序列/KV 布局，需数学正确性验证。

## 诊断与限制

- 症状：开启 overlap 后吞吐未升 → 看 `C` 与 `G` 谁主导、是否存在采样同步点、GPU 是否本已空闲等待数据。
- 症状：TBO/DBO 结果错误或性能异常 → 检查拆分是否切序列、attention/通信依赖、阈值、平台补丁条件与图/流同步。
- 限制：不声明 MetaX 上 overlap/TBO/DBO 的收益与兼容性；算例忽略依赖/同步/开销。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [Continuous Batching](continuous-batching.md)
- [CUDA Graph](../graph-compile/cuda-graph.md)
- [Communication/Compute Overlap](../communication/communication-overlap.md)
- [Chunked Prefill](chunked-prefill.md)
- [GPU and Kernel Metrics](../observability/gpu-kernel-metrics.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.scheduling.microbatch`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/microbatch-overlap.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `scheduling` / `microbatch`
- 旧结构化字段（历史）：`domain=scheduling`；`family=microbatch`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/d4d309409f2396e68e4b5a67ede194913502388b>
- <https://github.com/vllm-project/vllm/commit/949de0581ae886c12dfc9b10910f4123b60847d5>
- <https://github.com/vllm-project/vllm/commit/249e652909228b61bba2c409ca5ae6c84d236783>
- <https://github.com/vllm-project/vllm/commit/c50901f3b96418c600d4dc20188360cd7a7b1145>
- <https://github.com/vllm-project/vllm/commit/567939953b7a9cb0ded6bf0bb21a76917b8fed97>
- <https://github.com/vllm-project/vllm/commit/3f41d102c5b8636f7206a5fd5949dd8ae0b30a0d>
- <https://github.com/vllm-project/vllm/commit/aac1b2a4f36e742c1f55bcb34ca9aaa5e6e02592>
- <https://github.com/sgl-project/sglang/commit/9116b2896fb9b6ae8510f48ce5f12f012b64483f>
- <https://github.com/sgl-project/sglang/commit/163b97012707d712e141e7ee486b72e2b0d8e60d>
- <https://github.com/sgl-project/sglang/commit/106d2930a6c57fb2ad8960c149a4f256f822f3f9>
- <https://github.com/sgl-project/sglang/commit/8e1988b746f7ee3072ea2b0199efb01d8273c2eb>
- <https://github.com/sgl-project/sglang/commit/9cd6616c24c41a6e7b28d1d50be7363a5b0b330f>
- <https://github.com/sgl-project/sglang/commit/deaa7f14634e66800ae6949acd46a3c51415918f>
- <https://github.com/sgl-project/sglang/commit/b2402ccad63a2f5313f770d46156676ff20ae30e>
- <https://github.com/vllm-project/vllm/commit/711edaf0d089a15df5fa2b99248c516e53929bd2>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `microbatch-overlap` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-event-loop-overlap`：SGLang `python/sglang/srt/managers/scheduler.py:L1974-L2031`（queues batch result and processes previous batch while current forward runs）。
- `sg-two-batch`：SGLang `python/sglang/srt/batch_overlap/two_batch_overlap.py:L79-L121`（TBO splits batch/sequence into two chunks for overlap; split can cut a sequence）。
- `sg-tbo-threshold`：SGLang `python/sglang/srt/batch_overlap/two_batch_overlap.py:L100-L134`（two-chunk split triggered by token distribution threshold）。
- `sg-overlap-arg`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L185-L205`（overlap scheduling switch and continuous decode steps）。
- `vllm-dbo-sm-control`：vLLM-metax `vllm_metax/patch/enhancement/dbo.py:L1-L41`（plugin relaxes CUDA-like assertion for DBO SM resource control only）。
- `vllm-async-output`：vLLM-metax `vllm_metax/patch/enhancement/MRV2/model_runner.py:L1-L24`（plugin default disables extra async output copy stream）。
