---
type: Concept
title: 采样（Sampling）
description: 从 logits 经温度/top-k/top-p/min-p/贪心等变换得到概率分布并抽取下一 token；参数验证、批处理与后端核实现影响结果与可复现性。
tags:
- task.implementation
- task.validation
- topic.model_serving
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_sampling
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] sampling
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### sampling
- key: sg-sampling-params
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_params.py#L115-L137
  locator: python/sglang/srt/sampling/sampling_params.py:L115-L137
- key: sg-sampling-greedy
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_params.py#L216-L238
  locator: python/sglang/srt/sampling/sampling_params.py:L216-L238
- key: sg-sampling-verify
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_params.py#L227-L264
  locator: python/sglang/srt/sampling/sampling_params.py:L227-L264
- key: sg-sampling-batch
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_batch_info.py#L49-L96
  locator: python/sglang/srt/sampling/sampling_batch_info.py:L49-L96
- key: vllm-gumbel-patch
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/enhancement/performance/gumbel_sample.py#L37-L82
  locator: vllm_metax/patch/enhancement/performance/gumbel_sample.py:L37-L82
- key: vllm-sampler-env
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/envs.py#L88-L98
  locator: vllm_metax/envs.py:L88-L98
- key: mc-gumbel-profile
  role: implementation
  snapshot: serving-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_gumbel_sample.py#L42-L79
  locator: mcoplib/triton_gumbel_sample.py:L42-L79
- key: obs-c500-sampling
  role: evidence
  observation: obs-c500-sglang-sampling-20261218
  resource: sources/observations/obs-c500-sglang-sampling-20261218.yaml
  locator: raw-output.txt
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/sampling-structured-output/sampling.md
  locator: knowledge/generic/mechanisms/sampling-structured-output/sampling.md
aliases:
- mechanism.sampling-structured-output.sampling
- Token Sampling
- Top-k
- Top-p
- Min-p
- Logits Processor
- Penalties
- FlashInfer Sampling
- Fused Sampler
- 采样
- SamplingParams
- Sampling
- 采样（Sampling）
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
  locator: derive_checks.py:check_sampling
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_sampling
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-sampling-params
  - sg-sampling-greedy
  - sg-sampling-verify
  - sg-sampling-batch
  locator: python/sglang/srt/sampling/sampling_params.py:L115-L137; python/sglang/srt/sampling/sampling_params.py:L216-L238; python/sglang/srt/sampling/sampling_params.py:L227-L264
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-gumbel-patch
  - vllm-sampler-env
  - pin-audit
  locator: vllm_metax/patch/enhancement/performance/gumbel_sample.py:L37-L82; vllm_metax/envs.py:L88-L98
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
- id: mcoplib-pin
  kind: code
  section: 跨框架内核与硬件证据
  scope:
    platforms: unknown
  evidence:
  - mc-gumbel-profile
  locator: mcoplib/triton_gumbel_sample.py:L42-L79
  note: mcoplib 固定 pin 的内核/辅证事实；不声明未测形状/硬件上的正确性或性能。
- id: c500-observation
  kind: experiment
  section: 实机观测证据（C500，单版本）
  scope:
    platforms:
    - c500
    framework: sglang
  evidence:
  - obs-c500-sampling
  locator: raw-output.txt
  note: 既有 C500 观测卡：仅单张 C500、已安装 SGLang 0.5.19+512ddff883 的所列 37 个参数用例与 5 个采样核输入；不外推。
gaps: []
---
## 第一性原理与推导

给定 logits `z` 与温度 `T`：`p_i = exp(z_i/T) / Σ_j exp(z_j/T)`（`T→0` 退化为贪心/argmax；SGLang 将贪心规范化为 `temperature=1.0, top_k=1`）。top_k 保留概率最高的 k 个 token；top_p（nucleus）按概率降序累计，保留最小前缀使其累计质量 `≥ p`，可再归一化；min_p 过滤相对最大概率过小的 token。

- 推导算例（与 `derive_checks.py` 一致）：logits `[2,1,0]`。`T=1` → `[0.6652,0.2447,0.0900]`；`T=0.5` → `[0.8668,0.1173,0.0159]`（降温更尖锐）。对 `T=1` 概率取 `top_p=0.9`：保留索引 `[0,1]`，累计质量 `0.9099`，重归一化 `[0.7311,0.2689,0]`（其他 token 概率 0）。这展示温度与截断对支持集/分布的共同作用。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：`SamplingParams` 定义 temperature/top_k/top_p/min_p 等字段默认值；贪心归一化为 `temperature=1.0, top_k=1`，`top_k=-1` 转为 `TOP_K_ALL` （SGLang pin，`python/sglang/srt/sampling/sampling_params.py:L115-L137`） （SGLang pin，`python/sglang/srt/sampling/sampling_params.py:L216-L238`）；参数校验限制 temperature/min_p/top_k/top_p 合法范围 （SGLang pin，`python/sglang/srt/sampling/sampling_params.py:L227-L264`）。
- **假设 [已核对-源码]**：批采样信息 `sampling_batch_info.py` 按请求构造 greedy/top_p/top_k/min_p 等张量/标志，供采样内核批量执行 （SGLang pin，`python/sglang/srt/sampling/sampling_batch_info.py:L49-L96`）。
- **假设 [已核对-源码]**：vLLM-metax 的 Gumbel 采样补丁是条件启用（MCOPLIB 可用时），全贪心走 argmax 快路径，MCOPLIB 不可用时回退 （vLLM-metax pin，`vllm_metax/patch/enhancement/performance/gumbel_sample.py:L37-L82`）；FlashInfer 采样器环境默认 0（opt-in） （vLLM-metax pin，`vllm_metax/envs.py:L88-L98`）；mcoplib Triton Gumbel 在特定小 batch/CU 配置下切分词表执行 （mcoplib pin，`mcoplib/triton_gumbel_sample.py:L42-L79`）。
- **假设 [已核对-实机观测-有限范围]**：C500 已安装 SGLang（0.5.19 版本系列）观测覆盖 SamplingParams CPU 用例 37/37 通过及设备端 renorm 算子 5/5 通过，来自本地观测记录；它只验证该版本的有限用例，不等于所有模型/后端采样结果或性能 （既有 C500 观测 `sources/observations/obs-c500-sglang-sampling-20261218.yaml`）。
- **反例（概率顺序/tie 与浮点）**：top-p 截断在边界、tie 或浮点舍入下可能选不同支持集；不同 kernel/并行归约顺序会改变低概率 token 的顺序/结果；固定 seed 还需核对 RNG 实现/设备。
- **反例（T=0 不等于所有路径都走贪心）**：语义上贪心应 argmax，但若实现未触发相应 flags/后端快路径，或组合了 penalties/其他 transformation，需按源码/版本核对；本算例把贪心当 top_k=1。
- **反例（忽视 penalties/重复惩罚/grammar）**：logits processor/惩罚会先修改分布，top_p 等再作用；只按原始 logits 计算会不符。
- **未验证边界**：算例是 toy 分布；观测只覆盖 C500 单版本有限 CPU/算子用例，不验证 GPU 端完整采样语义/数值一致性；不声明吞吐。

## 机制与数据流

1. 模型输出 logits（可能经 grammar/logit processors/penalties 修改；结构化输出见 structured-output 卡）。
2. 构造 batched sampling 信息（温度、top_k/top_p/min_p、贪心标志）；按 request 参数组织张量。
3. 采样内核：温度缩放、过滤/截断、归一化/重归一化、随机采样（如 Gumbel/指数技巧）或 argmax；后端可能是原生/CUDA-like/MCOPLIB/FlashInfer，取决于配置与可用性。
4. 返回下一 token 与相关概率/停止判断；RNG/seed 管理影响可复现性。
5. 观测：采样参数生效、是否命中快路径/回退、固定 seed 回归、边界参数校验。

## SGLang 实现证据（pin dab23465）

- `SamplingParams` 字段默认、贪心规范化与参数校验 （SGLang pin，`python/sglang/srt/sampling/sampling_params.py:L115-L137`） （SGLang pin，`python/sglang/srt/sampling/sampling_params.py:L216-L238`） （SGLang pin，`python/sglang/srt/sampling/sampling_params.py:L227-L264`）。
- `SamplingBatchInfo` 的批采样标志/张量组织 （SGLang pin，`python/sglang/srt/sampling/sampling_batch_info.py:L49-L96`）。
- 以上为 pin 源码；具体数值结果依赖后端 kernel，本卡仅给独立数学算例。

## vLLM-metax 实现证据（pin 2b99eff7）

- Gumbel 采样补丁的条件启用、贪心 argmax 快路径与不可用回退 （vLLM-metax pin，`vllm_metax/patch/enhancement/performance/gumbel_sample.py:L37-L82`）。
- FlashInfer 采样器 opt-in 环境变量默认 0 （vLLM-metax pin，`vllm_metax/envs.py:L88-L98`）。
- 上游 vLLM 采样核心不在本 pin；不声明上游 sampler 行为。

## 跨框架内核与硬件证据

- mcoplib `triton_gumbel_sample.py` 对词表分段/循环处理及小 batch/CU 配置分支 （mcoplib pin，`mcoplib/triton_gumbel_sample.py:L42-L79`）；这是采样内核实现变体存在差异的例子，不证明数值等价或性能。

## 实机观测证据（C500，单版本）

- 既有操作观测记录：C500 上已安装的 SGLang（0.5.19 系列）SamplingParams CPU 用例 37/37 通过、设备端 renorm 算子 5/5 通过；详见观测文件，仅作单卡单版本有限证据 （既有 C500 观测 `sources/observations/obs-c500-sglang-sampling-20261218.yaml`）。
- 本卡不把该观测外推到其他版本、模型、采样后端或吞吐结论。

## 配置与对照

- 常用参数：`temperature`、`top_k`、`top_p`、`min_p`、种子/惩罚等；`temperature=0`（或贪心标志）对应 argmax/`top_k=1`（见 （SGLang pin，`python/sglang/srt/sampling/sampling_params.py:L216-L238`））。
- 后端选择：SGLang 走其采样 kernel；vLLM-metax 侧有 Gumbel 补丁（MCOPLIB 条件）和默认关闭的 FlashInfer 采样器 opt-in （vLLM-metax pin，`vllm_metax/patch/enhancement/performance/gumbel_sample.py:L37-L82`） （vLLM-metax pin，`vllm_metax/envs.py:L88-L98`）。
- 复现实验：固定输入 logits、固定 seed，比较不同 batch 组成/后端/版本输出；注意浮点与 tie。

## 诊断与限制

- 症状：同参数不同请求结果差异/不可复现 → 检查温度/top_p 截断边界、penalties/grammar、后端 kernel、seed/RNG 与 batch 组成。
- 症状：采样路径未生效或性能异常 → 检查是否走贪心快路径/回退、MCOPLIB/FlashInfer 配置与实际版本。
- 限制：不把 C500 单版本有限观测外推到其他硬件/版本；不声明采样吞吐或无损等价。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.sampling-structured-output.sampling`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/sampling-structured-output/sampling.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `sampling` / `structured` / `output`
- 旧结构化字段（历史）：`domain=sampling-structured-output`；`family=sampling`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/7b6310c109135b1b4aba42ed363697987380fd10>
- <https://github.com/vllm-project/vllm/commit/852989f580820849113d67d13fd8053e279d0444>
- <https://github.com/vllm-project/vllm/commit/4e498b5e5c07480cfb8c046128f0ef8d9a60d8ef>
- <https://github.com/vllm-project/vllm/commit/5302d1fe40e6969b854e0ab288d34825653767c6>
- <https://github.com/sgl-project/sglang/commit/121824f3937cee4b2b5b259431da0cdaf967adb3>
- <https://github.com/sgl-project/sglang/commit/41652225d0e52cbbad63ffd7f052ac19806b027a>
- <https://github.com/sgl-project/sglang/commit/d643847f00977410474b72b4aa950a211199b859>
- <https://github.com/sgl-project/sglang/commit/46164314e5d61b9a3be08928239a50485f696ade>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `sampling` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-sampling-params`：SGLang `python/sglang/srt/sampling/sampling_params.py:L115-L137`（SamplingParams fields and defaults (temperature, top_k, min_p, top_p)）。
- `sg-sampling-greedy`：SGLang `python/sglang/srt/sampling/sampling_params.py:L216-L238`（greedy normalized to temperature=1.0/top_k=1; -1 top_k -> TOP_K_ALL）。
- `sg-sampling-verify`：SGLang `python/sglang/srt/sampling/sampling_params.py:L227-L264`（parameter validation ranges for temperature/min_p/top_k/top_p）。
- `sg-sampling-batch`：SGLang `python/sglang/srt/sampling/sampling_batch_info.py:L49-L96`（batched sampling tensors and flags: greedy/top_p/top_k/min_p）。
- `vllm-gumbel-patch`：vLLM-metax `vllm_metax/patch/enhancement/performance/gumbel_sample.py:L37-L82`（conditional MCOPLIB Gumbel sampler patch; all_greedy argmax fast path; fallback when MCOPLIB unavailable）。
- `vllm-sampler-env`：vLLM-metax `vllm_metax/envs.py:L88-L98`（FlashInfer sampler opt-in env default 0）。
- `mc-gumbel-profile`：mcoplib `mcoplib/triton_gumbel_sample.py:L42-L79`（sampler splits vocabulary for small batches / CU profiles）。
- `obs-c500-sampling`：既有观测 `sources/observations/obs-c500-sglang-sampling-20261218.yaml`（`raw-output.txt`）。
