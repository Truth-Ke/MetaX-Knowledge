---
type: Concept
title: 自适应投机（Adaptive Speculation）
description: 按批大小/接受率动态调整候选 draft 步数 k；接受率、k 的边际收益递减与 verify 成本共同决定收益，且部分组合不受支持。
tags:
- task.optimization
- task.validation
- topic.speculative_decoding
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_adaptive-speculation
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] adaptive-speculation
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### adaptive-speculation
- key: sg-adaptive-config
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/adaptive_spec_params.py#L25-L62
  locator: python/sglang/srt/speculative/adaptive_spec_params.py:L25-L62
- key: sg-adaptive-class
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/adaptive_spec_params.py#L141-L185
  locator: python/sglang/srt/speculative/adaptive_spec_params.py:L141-L185
- key: sg-adaptive-gates
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/adaptive_spec_params.py#L53-L100
  locator: python/sglang/srt/speculative/adaptive_spec_params.py:L53-L100
- key: sg-adaptive-runtime
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler_components/internal_state.py#L168-L186
  locator: python/sglang/srt/managers/scheduler_components/internal_state.py:L168-L186
- key: vllm-adaptive-dspark
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/models/deepseek_v41/metax/dspark.py#L554-L576
  locator: vllm_metax/models/deepseek_v41/metax/dspark.py:L554-L576
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/speculative-decoding/adaptive-speculation.md
  locator: knowledge/generic/mechanisms/speculative-decoding/adaptive-speculation.md
aliases:
- mechanism.speculative-decoding.adaptive
- Dynamic Speculative Decoding
- Adaptive Draft Length
- Adaptive Verification
- Confidence Scheduling
- 自适应投机
- Adaptive Speculative Decoding
- Adaptive Speculation
- 自适应投机（Adaptive Speculation）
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
  locator: derive_checks.py:check_adaptive-speculation
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_adaptive-speculation
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-adaptive-config
  - sg-adaptive-class
  - sg-adaptive-gates
  - sg-adaptive-runtime
  locator: python/sglang/srt/speculative/adaptive_spec_params.py:L25-L62; python/sglang/srt/speculative/adaptive_spec_params.py:L141-L185; python/sglang/srt/speculative/adaptive_spec_params.py:L53-L100
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-adaptive-dspark
  - pin-audit
  locator: vllm_metax/models/deepseek_v41/metax/dspark.py:L554-L576
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
gaps: []
---
## 第一性原理与推导

假设每个 draft token 按位置被接受概率 `α`（简化常数），draft `k` 个时，期望接受草稿数 `E = Σ_{i=1..k} α^i = α(1-α^k)/(1-α)`，每步总产出（含目标模型保底 1 个）`1+E`。

- 推导算例（与 `derive_checks.py` 一致，`α=0.8`）：
  `k=0 → 1 token/step`；`k=1 → 1.8`；`k=3 → 2.952`；`k=5 → 3.6893`；`k=7 → 4.1611`。边际增益 `α^(k+1)` 递减，而 draft/verify 成本随 `k` 增长；最优 `k` 取决于 `α`、批大小（verify 并行/开销）与 draft 成本。
- 自适应控制：根据历史接受长度（如 EMA）或置信度估计选择 `k`；批大时投机收益/成本变化（pin 默认候选步随 batch 大小减少）。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang `adaptive_spec_params.py` 的默认候选步随 batch size 变化：BS1 `[1,3,5,7]`、BS8 `[0,1,3]`、BS32 `[0,1]`、BS64 `[0]`；EMA 接受长度控制器以 `round(ema_accept_len)+1` 估计目标步数 （SGLang pin，`python/sglang/srt/speculative/adaptive_spec_params.py:L25-L62`） （SGLang pin，`python/sglang/srt/speculative/adaptive_spec_params.py:L141-L185`）。
- **假设 [已核对-源码]**：自适应投机有明确不支持组合（非 EAGLE、topk≠1、DP attention、多层的 EAGLE、TBO、pdmux） （SGLang pin，`python/sglang/srt/speculative/adaptive_spec_params.py:L53-L100`）；运行时提供自适应/接受阈值更新处理器并重置接受统计 （SGLang pin，`python/sglang/srt/managers/scheduler_components/internal_state.py:L168-L186`）。
- **假设 [已核对-源码]**：vLLM-metax 的 DSpark 模型有 confidence head 输出逐位置接受概率并带自适应验证标志 （vLLM-metax pin，`vllm_metax/models/deepseek_v41/metax/dspark.py:L554-L576`）；这是 DSpark 路径的实现，不代表所有投机方法通用。
- **反例（常数 α 模型）**：真实接受率随位置、请求、上下文与 draft 质量变化；`k` 增长使 verify 张量/注意力与 draft 成本增长，未必能按 `α^k` 边际收益选择；批量大小也改变 GPU 利用/时延。
- **反例（自适应在所有配置可用）**：不支持组合（非 EAGLE/topk≠1/DP attention/多层 EAGLE/TBO/pdmux）下不能启用，必须按 gates 检测/回退。
- **反例（批越大干草越多）**：大 batch 下 draft 计算/verify 成本与目标并行度变化，默认候选步收敛到 0（BS64），说明自适应可能关闭投机而非始终获益。
- **未验证边界**：算例为常数 α 理论；未测 MetaX 上实际接受率/加速比；不发明自适应算法阈值或指标。

## 机制与数据流

1. 启动/配置：选择投机算法与自适应开关；检查 gates（EAGLE、topk=1、无 DP attention/多层 EAGLE/TBO/pdmux 等）。
2. 运行时收集接受统计（接受长度 EMA、请求/批特征）；控制器选择下一步候选 draft 步数 `k`（按 batch size 默认表 + EMA 调整）。
3. draft/verify 循环按 `k` 生成候选并验证；更新接受统计；必要时重置统计/调整阈值。
4. 与调度/图捕获/DP attention 等交互受支持条件约束；不支持时按实现回退/拒绝。
5. 观测：接受率/接受长度、每步产出 token、draft/verify 耗时、自适应选择的 `k`、回退与兼容性警告。

## SGLang 实现证据（pin dab23465）

- 按 batch size 的候选步默认表、EMA 控制器目标步数、unsupported gates 与运行时更新处理器 （SGLang pin，`python/sglang/srt/speculative/adaptive_spec_params.py:L25-L62`） （SGLang pin，`python/sglang/srt/speculative/adaptive_spec_params.py:L141-L185`） （SGLang pin，`python/sglang/srt/speculative/adaptive_spec_params.py:L53-L100`） （SGLang pin，`python/sglang/srt/managers/scheduler_components/internal_state.py:L168-L186`）。
- 以上为 pin 源码；未运行自适应投机。

## vLLM-metax 实现证据（pin 2b99eff7）

- `models/deepseek_v41/metax/dspark.py` 的 DSpark confidence head 逐位置接受概率与自适应验证标志 （vLLM-metax pin，`vllm_metax/models/deepseek_v41/metax/dspark.py:L554-L576`）。
- 上游 vLLM 通用自适应投机/验证器不在本 pin；不声明其策略。

## 配置与对照

- SGLang：投机算法选择、自适应参数/候选步（按 batch size 默认表）、接受阈值/统计重置；启用前核对 gates （SGLang pin，`python/sglang/srt/speculative/adaptive_spec_params.py:L53-L100`）。
- 对照：固定 `k` 简单但无法适应接受率/批大小；自适应按估计动态调 `k`；DSpark confidence-based verification 是另一实现路径（见 draft-methods/verification-acceptance 卡）。
- 评估：看接受率/预期产出、verify 成本、批大小与延迟/吞吐；不要只看峰值 `k`。

## 诊断与限制

- 症状：自适应未生效/回退 → 检查是否命中 unsupported 组合（非 EAGLE/topk≠1/DP attention/多层 EAGLE/TBO/pdmux）或未满足 gates。
- 症状：`k` 大但吞吐不升 → 接受率低/verify 成本高/批大小变化；查接受统计与各阶段耗时。
- 限制：不声明 MetaX 上投机加速比或最优 `k`；常数 α 模型不等于真实分布；不发明未核对的自适应规则。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.speculative-decoding.adaptive`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/speculative-decoding/adaptive-speculation.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `speculative` / `decoding` / `adaptive`
- 旧结构化字段（历史）：`domain=speculative-decoding`；`family=adaptive-speculation`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P1`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/4ef4492e9b7a5a7ba295da783d456d45db5eb9d6>
- <https://github.com/vllm-project/vllm/commit/e3dc02e56ca6fe836e77d469d34ea2498d1b8f67>
- <https://github.com/vllm-project/vllm/commit/44e70e086ad6ae6a0726d3d830c9c8eee5db884b>
- <https://github.com/vllm-project/vllm/commit/7f7a32cfec0f1bc5b73c37200b86631523a1ea8f>
- <https://github.com/vllm-project/vllm/commit/80ac42b811ffea9dd8f2d2b1ea67beab5e20f7cf>
- <https://github.com/sgl-project/sglang/commit/3600a9ac5f3225c58e3381708c0359be7f9580a9>
- <https://github.com/sgl-project/sglang/commit/e068355831fe9c9433a4fb5e742906cf2cdb225f>
- <https://github.com/sgl-project/sglang/commit/e11c9583e68eac806b6a9fa1057023c72ac184c3>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `adaptive-speculation` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-adaptive-config`：SGLang `python/sglang/srt/speculative/adaptive_spec_params.py:L25-L62`（adaptive candidate steps depend on batch size: BS1 [1,3,5,7], BS8 [0,1,3], BS32 [0,1], BS64 [0]）。
- `sg-adaptive-class`：SGLang `python/sglang/srt/speculative/adaptive_spec_params.py:L141-L185`（EMA acceptance-length controller: target_steps ~ round(ema_accept_len)+1）。
- `sg-adaptive-gates`：SGLang `python/sglang/srt/speculative/adaptive_spec_params.py:L53-L100`（unsupported combinations: non-EAGLE, topk!=1, DP attention, multi-layer EAGLE, TBO, pdmux）。
- `sg-adaptive-runtime`：SGLang `python/sglang/srt/managers/scheduler_components/internal_state.py:L168-L186`（runtime update handlers for adaptive/acceptance thresholds and reset of accept stats）。
- `vllm-adaptive-dspark`：vLLM-metax `vllm_metax/models/deepseek_v41/metax/dspark.py:L554-L576`（DSpark confidence head produces per-position acceptance probability; adaptive verification flag）。
