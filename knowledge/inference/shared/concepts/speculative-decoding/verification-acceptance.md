---
type: Concept
title: 验证与接受（Verification & Acceptance）
description: 投机解码用目标模型并行验证 draft token：扣留/接受采样满足目标分布（接受概率 Σmin(p,q)、拒绝后从残差重采样），树/块验证与数值实现有额外约束。
tags:
- task.implementation
- task.validation
- topic.speculative_decoding
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: derivation
  role: evidence
  resource: sources/evidence/serving/derive_checks.py
  locator: derive_checks.py:check_verification-acceptance
- key: results
  role: evidence
  resource: sources/evidence/serving/results.txt
  locator: results.txt:[OK] verification-acceptance
- key: pin-audit
  role: supporting
  resource: sources/evidence/serving/pin_catalog.md
  locator: pin_catalog.md:### verification-acceptance
- key: sg-verify-flags
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/spec.py#L107-L143
  locator: python/sglang/srt/arg_groups/fields/spec.py:L107-L143
- key: sg-verify-tree
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/eagle_utils.py#L383-L423
  locator: python/sglang/srt/speculative/eagle_utils.py:L383-L423
- key: sg-rejection-args
  role: implementation
  snapshot: serving-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/eagle_worker_v2.py#L246-L269
  locator: python/sglang/srt/speculative/eagle_worker_v2.py:L246-L269
- key: vllm-rejection-patch
  role: implementation
  snapshot: serving-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/rejection_sample.py#L1-L34
  locator: vllm_metax/patch/bugfix/triton_support/rejection_sample.py:L1-L34
- key: mc-spec-sampling
  role: implementation
  snapshot: serving-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/speculative/speculative_sampling.cu#L25-L71
  locator: op/sglang/csrc/speculative/speculative_sampling.cu:L25-L71
- key: wiki-provenance
  role: reference
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/speculative-decoding/verification-acceptance.md
  locator: knowledge/generic/mechanisms/speculative-decoding/verification-acceptance.md
aliases:
- mechanism.speculative-decoding.verify
- Speculative Verification
- Rejection Sampling
- Tree Verification
- Block Verification
- Acceptance Length
- 验证与接受
- Verification and Acceptance
- 验证与接受（Verification & Acceptance）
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
  locator: derive_checks.py:check_verification-acceptance
  note: 独立于具体框架的公式/边界推导；示例中的假设参数不代表任何 MetaX 卡型实测。
- id: applicability
  kind: doc
  section: 适用条件、反例与假设核验
  scope:
    platforms: any
  evidence:
  - derivation
  - results
  locator: derive_checks.py:check_verification-acceptance
  note: 适用条件与反例的解析核验；未在 MetaX 硬件上实测，不构成性能外推。
- id: sglang-pin
  kind: code
  section: SGLang 实现证据（pin dab23465）
  scope:
    platforms: unknown
    framework: sglang
    branch: v0522
  evidence:
  - sg-verify-flags
  - sg-verify-tree
  - sg-rejection-args
  locator: python/sglang/srt/arg_groups/fields/spec.py:L107-L143; python/sglang/srt/speculative/eagle_utils.py:L383-L423; python/sglang/srt/speculative/eagle_worker_v2.py:L246-L269
  note: 仅针对 SGLang MetaX fork 固定 pin dab23465 的源码事实；不声明 MetaX 硬件实测或其他分支/版本行为。
- id: vllm-pin
  kind: code
  section: vLLM-metax 实现证据（pin 2b99eff7）
  scope:
    platforms: unknown
    framework: vllm
    commit: 2b99eff74caa80616ad5b9afd20502b34b194ed1
  evidence:
  - vllm-rejection-patch
  - pin-audit
  locator: vllm_metax/patch/bugfix/triton_support/rejection_sample.py:L1-L34
  note: vLLM-metax pin 是硬件插件仓库（无上游 vllm/ core）；仅声明插件侧源码事实。
- id: mcoplib-pin
  kind: code
  section: 跨框架内核与硬件证据
  scope:
    platforms: unknown
  evidence:
  - mc-spec-sampling
  locator: op/sglang/csrc/speculative/speculative_sampling.cu:L25-L71
  note: mcoplib 固定 pin 的内核/辅证事实；不声明未测形状/硬件上的正确性或性能。
gaps: []
---
## 第一性原理与推导

单位置标准投机采样：draft 分布 `q`，目标分布 `p`。以概率 `min(1, p(x)/q(x))` 接受 draft 采样 token `x~q`；若拒绝，从残差分布 `r(v) ∝ max(p(v)-q(v), 0)` 重新采样一个 token。该过程输出边缘分布恰为 `p`（在分布/数值精确前提下）。接受概率 `= Σ_v min(p(v), q(v))`；残差质量 `= Σ_v max(p(v)-q(v),0)`。

- 推导算例（与 `derive_checks.py` 一致）：`p=[0.5,0.3,0.2]`，`q=[0.7,0.2,0.1]` → 接受概率 `min=0.5+0.2+0.1=0.8`；残差 `[0,0.1,0.1]`，质量 0.2，归一化 `[0,0.5,0.5]`。若拒绝，则从后两个 token 各 50% 采样，补偿 draft 对 token0 的过量。

## 适用条件、反例与假设核验

- **假设 [已核对-源码]**：SGLang 投机字段含接受阈值、rejection sampling 与 block verification 开关（说明需 topk=1 等约束） （SGLang pin，`python/sglang/srt/arg_groups/fields/spec.py:L107-L143`）；EAGLE greedy 树验证 kernel 分派并更新 `accept_index`/`accept_token_num` （SGLang pin，`python/sglang/srt/speculative/eagle_utils.py:L383-L423`）；rejection sampling 要求 draft/target 兼容（配置/头等） （SGLang pin，`python/sglang/srt/speculative/eagle_worker_v2.py:L246-L269`）。
- **假设 [已核对-源码]**：vLLM-metax 的 rejection sampler 补丁把 MACA resample block size 上限设为 512，并含四处 clamp workaround；补丁注释明确数值正确性尚未建立 （vLLM-metax pin，`vllm_metax/patch/bugfix/triton_support/rejection_sample.py:L1-L34`）。
- **假设 [已核对-源码]**：mcoplib `speculative_sampling.cu` 实现 tree speculative sampling target-only kernel（含 thresholds/probs 输入） （mcoplib pin，`op/sglang/csrc/speculative/speculative_sampling.cu:L25-L71`）。
- **反例（拒绝采样分布恒等于目标）**：仅当 draft/target 分布定义在同一词表/采样变换（温度/top_p/top_k/惩罚/grammar）下、随机数独立且实现无偏时成立；量化/过滤/平局/浮点舍入与不同 sampling params 会破坏或不完全等价。
- **反例（greedy/tree 验证适用同一公式）**：贪心验证通常按目标 argmax 匹配/前缀接受，不是概率拒绝式；树/块验证有树结构接受规则与多位置依赖，不能用单位置公式直接推导；需按 kernel/实现验证。
- **反例（补丁数值正确性已保证）**：上述 vLLM-metax rejection 补丁注释明确“numerical correctness not established”，只能作为实现/限制证据，不能当作正确性证明。
- **未验证边界**：未在 MetaX 上验证 kernel 正确性/接受率；未独立证明树/块验证分布等价；不改写/补偿补丁数值问题。

## 机制与数据流

1. Draft 提出候选 token/树/块；目标模型一次前向计算各位置目标分布（或 greedy logits）。
2. 验证器逐位置比较 draft/target：概率式用 `min(1,p/q)` 接受或残差重采样；贪心/树式按匹配与树规则接受前缀/分支并确定 bonus token。
3. 接受状态写入结果/KV（`accept_index`/`accept_token_num`），拒绝位置丢弃后续候选并修正采样；必要时回滚 draft 状态（如 grammar，见 structured-output 卡）。
4. 统计接受数/接受率；通知 planner/自适应控制器。
5. 观测：接受概率/接受长度、拒绝重采样、tree/block 验证正确性、补丁/后端警告与数值一致性回归。

## SGLang 实现证据（pin dab23465）

- 验证开关/接受阈值/rejection sampling/block verify 约束 （SGLang pin，`python/sglang/srt/arg_groups/fields/spec.py:L107-L143`）。
- 树验证 kernel 接受索引/数量更新 （SGLang pin，`python/sglang/srt/speculative/eagle_utils.py:L383-L423`）；rejection sampling 兼容性要求 （SGLang pin，`python/sglang/srt/speculative/eagle_worker_v2.py:L246-L269`）。
- 以上为 pin 源码；未跑验证数值测试。

## vLLM-metax 实现证据（pin 2b99eff7）

- MACA rejection sampler 补丁：resample block size 上限 512、四处 clamp、注释声明数值正确性未建立 （vLLM-metax pin，`vllm_metax/patch/bugfix/triton_support/rejection_sample.py:L1-L34`）。
- 上游 vLLM 通用验证器/采样器不在本 pin；不声明其算法细节。

## 跨框架内核与硬件证据

- mcoplib `speculative_sampling.cu` 的 tree speculative sampling target-only kernel 接收 thresholds/probs 参数 （mcoplib pin，`op/sglang/csrc/speculative/speculative_sampling.cu:L25-L71`）；只说明存在该内核实现，不证明在 MetaX 上无偏/高效。

## 配置与对照

- SGLang：accept threshold、rejection sampling 开关、block verification 开关（注意 topk=1 等前置条件）、draft/target 兼容配置（见 （SGLang pin，`python/sglang/srt/arg_groups/fields/spec.py:L107-L143`） （SGLang pin，`python/sglang/srt/speculative/eagle_worker_v2.py:L246-L269`））。
- 对照：贪心验证（argmax/树）vs 概率拒绝采样（需分布对齐）；单位置 vs 树/块验证；GPU 端补丁/clamp 可能影响精度，需独立测试。
- 数值回归应覆盖：相同 draft/target 分布、边界概率/tie、block 大小边界、树形接受序列、不同 dtype/内核。

## 诊断与限制

- 症状：投机输出分布偏差/不稳定 → 查 rejection/verify 内核补丁、sampling params 与词表/温度一致性、draft/target 兼容、树/块逻辑与回滚。
- 症状：长序列/某 block 大小异常 → 检查 resample block 上限/对齐与补丁约束。
- 限制：不声明 MetaX 上验证正确性或性能；补丁数值正确性明确未建立；算例只证单位置标准恒等式。

## 相关卡片

- 本卡无旧内链；相关通用主题见正文各节的机制、对照与跨卡引用。

## 旧卡溯源与保留链接

- 旧 Wiki 卡片：`mechanism.speculative-decoding.verify`（`https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/speculative-decoding/verification-acceptance.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧标签（历史，受控标签见本卡 tags）：`mechanism` / `speculative` / `decoding` / `verify`
- 旧结构化字段（历史）：`domain=speculative-decoding`；`family=verification`；`frameworks=`；`phases=`；`bottlenecks=`；`scope=`；`model_patterns=`；`priority=P0`；`confidence=verified`；`verified_at='2026-12-03'`
- 旧来源 pin（历史链接，仅保留）：`https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3 (primary)`；`https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad (primary)`
- 旧 Wiki 仅保留溯源指针（`wiki-provenance`, role=reference）；本卡未复制旧 Wiki 正文，技术结论来自独立推导与固定源码。

### 旧外部参考链接（仅保留，不作为本卡证据）
- <https://github.com/vllm-project/vllm/commit/c77181e534597f7347fc03b7d26600fb3cea9981>
- <https://github.com/vllm-project/vllm/commit/0f49f3a77245f0f97f0c85f247ab93639981479a>
- <https://github.com/vllm-project/vllm/commit/db808b39614384a0349378268a46a1a0feabcec3>
- <https://github.com/sgl-project/sglang/commit/f42ec350b431d0305d34d6c70ea45fdfcd29dcad>
- <https://github.com/sgl-project/sglang/commit/57826a62ea082624c414e8adcef61bfb578dddc7>
- <https://github.com/sgl-project/sglang/commit/b954e9cf3dad048d8c198d622320c3a44f3ef2a9>
- <https://github.com/sgl-project/sglang/commit/6a7eb7f2b66b1c2f2b0082826de2f3020176acbd>
- <https://github.com/sgl-project/sglang/commit/6565c03ff9823003c458762ccc70aee448bdbd5b>
- <https://github.com/vllm-project/vllm/commit/df7c5d91e8dc1d2c28991ee4cb08d13908b36cb3>
- <https://github.com/sgl-project/sglang/commit/49c9d75462ff8b7192c20f117bbd861d4dffd3ad>

### 本卡来源定位

- `derivation` / `results`：`sources/evidence/serving/derive_checks.py` check `verification-acceptance` 与 `results.txt`。
- `pin-audit`：`sources/evidence/serving/pin_catalog.md`（vLLM-metax 插件 pin 关键词审计）。
- `sg-verify-flags`：SGLang `python/sglang/srt/arg_groups/fields/spec.py:L107-L143`（accept thresholds, rejection sampling and block verification switches (topk=1)）。
- `sg-verify-tree`：SGLang `python/sglang/srt/speculative/eagle_utils.py:L383-L423`（greedy tree verification kernel dispatch; mutable accept_index/accept_token_num）。
- `sg-rejection-args`：SGLang `python/sglang/srt/speculative/eagle_worker_v2.py:L246-L269`（rejection sampling requires draft/target compatibility）。
- `vllm-rejection-patch`：vLLM-metax `vllm_metax/patch/bugfix/triton_support/rejection_sample.py:L1-L34`（MACA caps resample block size at 512; four-clamp workaround; numerical correctness not established）。
- `mc-spec-sampling`：mcoplib `op/sglang/csrc/speculative/speculative_sampling.cu:L25-L71`（tree speculative sampling target-only kernel with thresholds and probs）。
