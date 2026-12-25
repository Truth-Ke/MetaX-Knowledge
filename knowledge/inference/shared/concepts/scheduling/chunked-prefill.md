---
type: Concept
title: 分块预填充（Chunked Prefill）
description: 把长 prompt 的 prefill 切成固定大小 chunk 分多步执行，以降低单步激活/时延尖峰并允许与 decode 混合；不减少总 attention FLOPs，却增加跨块 KV 读取与调度开销。
tags:
- task.design
- task.optimization
- topic.performance
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_chunked-prefill
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] chunked-prefill
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### chunked-prefill
- key: sg-chunked-arg
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L50-L90
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L50-L90
- key: sg-chunked-state
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L3782-L3808
  locator: python/sglang/srt/managers/scheduler.py:L3782-L3808
- key: sg-prefill-plan
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L3959-L4016
  locator: python/sglang/srt/managers/scheduler.py:L3959-L4016
- key: sg-mixed-chunk-arg
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L200-L212
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L200-L212
- key: vllm-chunked-patch
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/int8_w8a8/mla_chunked_prefill.py#L3-L30
  locator: vllm_metax/patch/bugfix/int8_w8a8/mla_chunked_prefill.py:L3-L30
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/chunked-prefill.md
  locator: knowledge/generic/mechanisms/scheduling/chunked-prefill.md
aliases:
- mechanism.scheduling.chunked-prefill
- 分块预填充
- chunked prefill
- prompt chunking
- 分块 prefill
- Chunked Prefill
- 分块预填充（Chunked Prefill）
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
  locator: derive_checks.py:check_chunked-prefill
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_chunked-prefill
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-chunked-arg
  - sg-chunked-state
  - sg-prefill-plan
  - sg-mixed-chunk-arg
  locator: python/sglang/srt/arg_groups/fields/schedule.py:L50-L90; python/sglang/srt/managers/scheduler.py:L3782-L3808; python/sglang/srt/managers/scheduler.py:L3959-L4016
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-chunked-patch
  - pin-audit
  locator: vllm_metax/patch/bugfix/int8_w8a8/mla_chunked_prefill.py:L3-L30
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

长 prompt 一次 prefill 的 query 长度为 `S`，单步激活/工作区随 `S` 增长，且会让同批 decode 长时间无法插队。chunked prefill 按上限 `C` 把 prompt 拆成 `ceil(S/C)` 块，每步只处理一块（可再混入 decode token）。

- 推导算例（与 `derive_checks.py` 一致）：`S=32768, C=2048` → `16` 个 chunk；单步 query token 从 32768 降到 2048（16×），但因果注意力对总数仍为 `S(S+1)/2 = 536,887,296`——总计算量/跨块 KV 读取不因分块消失；每块仍要 attend 之前已写入的 KV。分块降低峰值激活/显存与单步时长，代价是更多步数、调度/同步开销与重复读历史 KV。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 调度字段 `chunked_prefill_size=-1` 禁用分块，`max_prefill_tokens` 限制单步 prefill token 预算 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L50-L90`）。
- **假设 [已核对-源码]**：分块请求状态跨步保存/延续，并在构建批次时与 running batch 容量协调（正在分块的请求被携带到后续步） （SGLang pin，`python/sglang/srt/managers/scheduler.py:L3782-L3808`） （SGLang pin，`python/sglang/srt/managers/scheduler.py:L3959-L4016`）；`enable_mixed_chunk` 允许在启用分块时把 prefill 与 decode 混在同批 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L200-L212`）。
- **假设 [已核对-源码]**：vLLM-metax 只对 MLA chunked-prefill 的 dtype 辅助函数打补丁，保留上游 chunk 划分/并行逻辑 （vLLM-metax pin，`vllm_metax/patch/bugfix/int8_w8a8/mla_chunked_prefill.py:L3-L30`）。
- **反例（chunk 越小越好）**：chunk 过小使步数/launch/调度开销上升，注意力对历史 KV 的重复读取与写回次数增加；若没有 decode 混批，只是把大 prefill 切成更多小步骤。
- **反例（混批无副作用）**：prefill chunk 与 decode 同批时，decode token 的 attention 仍需看到各自 KV，且 prefill 计算会占用本步预算，导致 decode 的 ITL/TPOT 抖动；chunk 大小是 TTFT 与 TPOT 的权衡。
- **反例（分块减少总 FLOPs）**：注意力跨块仍存在，`S(S+1)/2` 对不变；分块只改变执行形状/并发，不改变数学复杂度。
- **未验证边界**：未测 MetaX 上不同 chunk 大小的吞吐/延迟；未覆盖所有 attention 后端/DCP/量化路径与 chunk 的交互。

## 机制与数据流

1. 请求进入 scheduling；若 prompt 长度超过 chunk 上限，拆成 `ceil(S/C)` 块并保存进度（已处理 token 数/中间状态）。
2. 每步调度器在 token budget 内选择下一块；若启用 mixed chunk，可把 decode token 一并组成混合批。
3. 前向对当前块计算并写入 KV；后续块 attend 已完成的 KV。完成后进入正常 decode。
4. 可抢占/撤回/缓存（radix）与分块状态交互：撤回/重排需保存/重算分块进度（具体按实现）。
5. 观测：chunk 大小/步数、单步 prefill token、混批比例、TTFT/ITL、KV 读写与注意力耗时。

## SGLang 实现证据（pin dab23465）

- `chunked_prefill_size`/`max_prefill_tokens` 字段 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L50-L90`）。
- 调度器跨步携带 chunked 请求及 prefill 批次构建逻辑 （SGLang pin，`python/sglang/srt/managers/scheduler.py:L3782-L3808`） （SGLang pin，`python/sglang/srt/managers/scheduler.py:L3959-L4016`）。
- mixed chunk 开关字段 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L200-L212`）。
- 以上为 pin 源码；未跑分块性能实验。

## vLLM-metax 实现证据（pin 2b99eff7）

- `patch/bugfix/int8_w8a8/mla_chunked_prefill.py` 仅修补 dtype 辅助函数，保留上游 MLA chunked prefill/并行逻辑 （vLLM-metax pin，`vllm_metax/patch/bugfix/int8_w8a8/mla_chunked_prefill.py:L3-L30`）。
- 上游 vLLM chunked prefill 调度核心不在本 pin；不声明其具体实现或默认值。

## 配置与对照

- SGLang：`--chunked-prefill-size`（-1 禁用）、`--max-prefill-tokens`、`--enable-mixed-chunk`（见字段说明 （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L50-L90`） （SGLang pin，`python/sglang/srt/arg_groups/fields/schedule.py:L200-L212`））；与调度策略、prefill 预算/预算保守度联合调优。
- 对照：不分块 prefill 峰值高但步骤少；分块 + mixed chunk 降 TTFT 峰值/改善 decode 响应性但可能拉长总完成时间；PD 分离把 prefill 独立池化（见 pd-routing 卡）。
- 评估：同时看 TTFT 分布、ITL/TPOT、吞吐与激活峰值；检查跨块 attention 与 KV 读写成本。

## 诊断与限制

- 症状：长 prompt 阻塞 decode/TPOT 抖动 → 检查是否未分块或 chunk 过大、mixed chunk 是否开启与预算分配。
- 症状：分块后总时延反而变差 → chunk 太小导致步骤/同步/重复读 KV 开销；或 attention kernel 对小块效率低。
- 限制：不声明 chunk 大小的最佳值或 MetaX 硬件加速比；算例只证复杂度不变与形状变化。

## 相关卡片

以下为旧卡保留的内链（原目标路径不变；其中属于本批的卡片已重写，其余以库内现状为准）：
- [Continuous Batching](continuous-batching.md)
- [Prefix Cache](../kv-cache-state/prefix-cache.md)
- [Paged KV Allocation](../kv-cache-state/paged-kv-allocation.md)
- [Microbatch Overlap](microbatch-overlap.md)
- [End-to-end Metrics](../observability/end-to-end-metrics.md)
- [Preemption](preemption.md)

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.scheduling.chunked-prefill`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/scheduling/chunked-prefill.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `scheduling` / `chunked` / `prefill`
- 旧结构化字段（历史）：`domain=scheduling`；`family=chunked-prefill`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。
- 旧内链保留于上方“相关卡片”节（目标路径不变，以旧 Wiki 迁移链接为准）。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/082ab86f5ff5b36d138fb614cb72d1cf6b2c37fa>
- <https://github.com/vllm-project/vllm/commit/c64b15cde583c7dd3cbb906b30164131a030d6b4>
- <https://github.com/vllm-project/vllm/commit/6697a7dd30ceebbe69a9d37e4012d11d40f79685>
- <https://github.com/vllm-project/vllm/commit/947bd30e0be185a6b5f7bc3d19db402475a219e8>
- <https://github.com/vllm-project/vllm/commit/b389f03ff6f6aa02f3f1c15ca0893a5262b227d7>
- <https://github.com/vllm-project/vllm/commit/d8d95998dcb261229369eaae28c4413268ea803d>
- <https://github.com/sgl-project/sglang/commit/fcf43983d947ed7fbc1fd6d518c7a5c5c12b5f1d>
- <https://github.com/sgl-project/sglang/commit/465253ef5224a717bbdaccb48cefcd479f88e45b>
- <https://github.com/sgl-project/sglang/commit/a522c8a4b61bc110ff7c109e71164711be668bdd>
- <https://github.com/sgl-project/sglang/commit/d0dc5dd17e24f42ea0b0b0136be3e4deaf3b6700>
- <https://github.com/sgl-project/sglang/commit/b959096ecfac779048a1926eeda2f6cd173becf3>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `chunked-prefill` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-chunked-arg`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L50-L90`（chunked_prefill_size=-1 disables; max_prefill_tokens）。
- `sg-chunked-state`：SGLang `python/sglang/srt/managers/scheduler.py:L3782-L3808`（chunked request carried across steps and excluded/merged with running batch）。
- `sg-prefill-plan`：SGLang `python/sglang/srt/managers/scheduler.py:L3959-L4016`（prefill batch construction uses running batch capacity and chunked request state）。
- `sg-mixed-chunk-arg`：SGLang `python/sglang/srt/arg_groups/fields/schedule.py:L200-L212`（mixing prefill and decode in a batch when chunked prefill is enabled）。
- `vllm-chunked-patch`：vLLM-metax `vllm_metax/patch/bugfix/int8_w8a8/mla_chunked_prefill.py:L3-L30`（plugin preserves upstream MLA chunking/parallelism; only dtype helper patched）。
