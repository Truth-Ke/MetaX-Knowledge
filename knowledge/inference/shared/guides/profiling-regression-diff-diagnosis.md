---
type: Guide
title: Profiling 回归 diff 与诊断边界：类别/keyline 差异、n=1 噪声与可比性
description: 两版 trace 类别/keyline diff、config/kernel_regression/mixed 判定、n=1 噪声双证据、SGLang 可比性五字段与 rank 配对、keyline 自动调整/fallback 与脱敏、诊断 Fact/Inference/Recommendation 三层边界；固定来源静态整理，不声明设备支持或实测性能。
tags:
- task.debugging
- task.validation
- topic.performance
- topic.tooling
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-24'
sources:
- key: reg-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/profiling-regression-diff/SKILL.md#L104-L157
- key: reg-definition
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/profiling-regression-diff/SKILL.md#L15-L102
- key: reg-method
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/profiling-regression-diff/references/REGRESSION_METHOD.md#L1-L25
- key: sglang-compare-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-trace-regression-compare/SKILL.md#L8-L60
- key: sglang-compare-usage
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-trace-regression-compare/references/usage.md#L1-L17
- key: sglang-keyline-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-profiling-keyline-diff/SKILL.md#L8-L57
- key: keyline-aliases
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-profiling-keyline-diff/references/keyline-aliases.md#L1-L7
- key: diagnosis-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-profiling-diagnosis/SKILL.md#L8-L59
- key: diagnosis-rules
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-profiling-diagnosis/references/diagnosis-rules.md#L1-L13
aliases:
- profiling-regression-diff-diagnosis
- profiling-regression-diff
- 回归 diff 诊断
- keyline diff
- n=1 噪声
platforms:
- unknown
- any
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: regression-input-and-method
  kind: doc
  section: 输入 schema、阶段归组与类别 diff 方法
  scope:
    platforms: unknown
  evidence:
  - reg-definition
  - reg-skill
  - reg-method
  locator: metax_atomic_skills/skills/profiling-regression-diff/SKILL.md#L122-L133
  note: 输入是 good/bad 两版类别 JSON 与可选 server_keylines.log。类别 JSON 期望 schema 与 trace-category-analysis 的 json_out 一致：{results:[{trace, gpu_event_count, total_kernel_ms, gpu_busy_ms, gpu_idle_ms, gpu_busy_pct, gpu_idle_pct, category_table:[{category,gpu_time_ms,share_pct,calls,top_kernels}], largest_idle_gaps, uncategorized_top},...]}；生产者不输出 stage 字段，默认 stage_encoding=trace_path（按 results[].trace 路径中的 prefill|decode 关键词归组，无法识别的条目跳过并在 verdict_reason 注明，降级不中断），也可由调用方按阶段分别传单阶段 JSON。diff 步骤：逐阶段逐类别对比 gpu_time_ms/share_pct，坏版 share 上升 >= min_delta_share_pct（默认 3.0）记回退点并按差值降序排 regression_points；同时对比 gpu_busy_pct/gpu_idle_pct 与 largest_idle_gaps；keyline 逐行对比 serve 参数（--gpu-memory-utilization/--max-num-batched-tokens/--enable-chunked-prefill/--block-size 与调度参数）和自动调整/fallback 行（adjusted/falling back/disabled）。判定：配置基本一致而类别 GPU time 显著上升→kernel_regression（指明阶段+类别）；配置有实质差异且与回退相关→config；两者皆有→mixed；无明显单一回退点如实报 NO_CLEAR_REGRESSION，不强凑。所有数字逐字来自 JSON/日志，不追 commit/源码。
- id: n1-noise-double-evidence
  kind: doc
  section: n=1 噪声与双证据纪律
  scope:
    platforms: unknown
  evidence:
  - reg-method
  - reg-skill
  locator: metax_atomic_skills/skills/profiling-regression-diff/references/REGRESSION_METHOD.md#L12-L24
  note: 源仓文档记录 n=1 噪声坑（文档说法，未附原始 trace、未验证，本卡只作静态转述）：好/坏各只抓 1 次极小负载时，busy/idle% 容易被单次偶发调度空闲主导——一版单次出现 471ms 孤立 gap，把 busy% 从 74.3% 拉到 45.6%，但两版逐类别 kernel 耗时几乎一致（差 <1.3pp）。判定必须同时看类别级 kernel 耗时（更稳）与 busy/idle%（n=1 噪声大）两条证据；只有类别耗时同步显著变化时，busy/idle% 差异才可信。有条件时每版重复抓 >=3~5 次取中位数。数字纪律：所有数字逐字来自类别 JSON 与 server_keylines.log，禁止臆造或取整；定位不到明显回退点时应如实说明。
- id: sglang-comparability-pairing
  kind: code
  section: SGLang 可比性、rank 配对与 keyline 差异
  scope:
    platforms: unknown
    framework: sglang
  evidence:
  - sglang-compare-skill
  - sglang-compare-usage
  - sglang-keyline-skill
  - keyline-aliases
  locator: metax_atomic_skills/skills/sglang-trace-regression-compare/references/usage.md#L1-L17
  note: 'SGLang 回归比较输入为 good/bad 两份 SGLangTraceAggregate v2 与 comparability JSON，五个核心字段：same_model、same_dataset、same_runtime_fingerprint、same_capture_profile、same_profiler_recipe；任一为 false 返回 NOT_COMPARABLE。配对先按 (stage, dp_rank, tp_rank) 取交集，为每个 rank pair 求差再对 pair 取均值；rank 集不对称返回 PARTIAL 和 missing，不补零。largest_share_change 按 abs(delta_share_pct) 排序；gpu_time_ms_mean 仅作 diagnostic evidence，不能作为生产延迟或回退裁决。Keyline diff 以冻结的 runtime.argv 为参数事实主源，keyline 文件只补充运行期自动调整与 fallback；自动调整识别词包括 adjusted、adjusting、auto、chunked prefill、cuda graph、max bs、memory fraction；fallback 识别词包括 fallback、unavailable、disabled、instead of 以及通信/MoE 相关词；命中只形成可追溯事实，不等于根因。敏感键匹配 token、password/passwd、secret、api-key/api_key、access-key/access_key，argv 值与日志 key=value / key: value 中对应值统一脱敏为 <redacted>；只输出差异事实，不生成配置根因 verdict。'
- id: diagnosis-layers
  kind: doc
  section: 诊断三层分层与禁止性规则
  scope:
    platforms: unknown
    framework: sglang
  evidence:
  - diagnosis-skill
  - diagnosis-rules
  locator: metax_atomic_skills/skills/sglang-profiling-diagnosis/references/diagnosis-rules.md#L1-L13
  note: 诊断输出固定三层：Fact 直接来自 aggregate/comparison/keyline，数字必须带 evidence ref；Inference 使用 likely/consistent with 等非确定措辞并给 confidence；Recommendation 提出下一步验证，不承诺收益。一次调用只选 operation=bottleneck 或 regression，共享证据声明规则。bottleneck 按主导类别区分 compute/communication；证据 PARTIAL 或 compute_other 占主导时返回 INCONCLUSIVE。regression：存在参数/fallback 变化时可输出 configuration_change_likely；参数 fingerprint 相同且 trace share 变化时可输出 kernel_behavior_change_likely；证据冲突或不可比时降级。禁止：生产 latency/TTFT/TPOT/ITL 数字、commit 根因、固定 GPU busy 硬阈值证明、fuse/overlap 或收益保证。
- id: regression-scope
  kind: doc
  section: 证据与适用边界
  scope:
    platforms: unknown
  evidence:
  - reg-method
  - reg-skill
  - sglang-compare-usage
  - diagnosis-rules
  locator: metax_atomic_skills/skills/profiling-regression-diff/references/REGRESSION_METHOD.md#L1-L25
  note: 本卡只整理固定源仓文档中的 trace 回归 diff 方法、n=1 噪声纪律、SGLang 可比性与配对、keyline 脱敏与诊断三层边界（静态整理，不声明设备支持、实测性能或可运行承诺）。来源为本地源仓；n=1 案例数值来自源仓文档文本；本卡未运行对比或诊断脚本。
---
# Profiling 回归 diff 与诊断边界

## 核心结论

- 回归定位先回答两件事：**哪个阶段/类别变慢**、**变慢是配置差异还是 kernel 行为回退**。两版 trace 的类别级结果按阶段逐类 diff，配合启动配置 keyline diff 给出 `config`、`kernel_regression` 或 `mixed` 判定；定位不到明显回退点时如实给 `NO_CLEAR_REGRESSION`，不追 commit/源码。
- 类别 JSON 生产者不输出 `stage` 字段，阶段来自 trace 路径中的 `prefill|decode` 关键词或调用方按阶段分文件传入；无法识别阶段要跳过并在理由中注明。
- `busy/idle%` 在 n=1 小负载下噪声很大，必须与类别级 kernel 耗时**双证据一致**，有条件时每版重复 3–5 次取中位数；所有数字逐字来自输入，不臆造。
- SGLang 侧比较与诊断分层：可比性五字段任一 false 即 `NOT_COMPARABLE`，rank 集不对称返回 `PARTIAL` 且不补零；诊断固定 Fact/Inference/Recommendation 三层，禁止生产延迟/commit 根因/未验证收益。
- 何时跳转：若还没有两版类别 JSON，先按 [torch.profiler Chrome trace 离线分析](../../shared/guides/torch-profiler-trace-analysis.md) 聚合；若需要定位具体层/邻接热点而不是版本差异，转而看 [torch.profiler trace 三角分析流水线](../../shared/guides/torch-profiler-hotspot-pipeline-analysis.md)。

## 输入 schema、阶段归组与类别 diff 方法

- 输入（`profiling-regression-diff`）：
  - `good_version`、`bad_version`（tag 主段）；
  - `good_category_json`、`bad_category_json`：两版类别 JSON 路径，期望 schema 与 `trace-category-analysis` 的 `--json-out` 一致：
    `{"results": [{"trace", "gpu_event_count", "total_kernel_ms", "gpu_busy_ms", "gpu_idle_ms", "gpu_busy_pct", "gpu_idle_pct", "category_table": [{"category", "gpu_time_ms", "share_pct", "calls", "top_kernels"}], "largest_idle_gaps": [...], "uncategorized_top": [...]}, ...]}`；
  - `stage_encoding`（可选，默认 `trace_path`）：`results[].trace` 文件名/目录路径中的 `prefill|decode` 关键词归组；无法识别的条目跳过并在 `verdict_reason` 注明（降级不中断）；也可调用方为每个阶段分别传入 JSON；
  - `good_keylines_log`、`bad_keylines_log`（可选；缺失时配置 diff 降级但类别 diff 与判定继续）；
  - `min_delta_share_pct`（可选，默认 `3.0`）。
- 执行步骤：
  1. 校验两版 JSON 存在且有效；失败 `MISSING_GOOD_OR_BAD_BOTTLENECK`。
  2. 按 stage 归组，只有同一 stage 的条目互比。
  3. trace 类别 diff：逐阶段逐类别比较 `gpu_time_ms` 与 `share_pct`，坏版 `share_pct` 上升 ≥ `min_delta_share_pct`（默认 3.0 个百分点）判为回退点；同时比较 `gpu_busy_pct`/`gpu_idle_pct` 与 `largest_idle_gaps`；回退点按差值降序排行。
  4. 启动配置 diff：逐行比较两版 `server_keylines.log` 的 serve 参数 dump（`--gpu-memory-utilization`、`--max-num-batched-tokens`、`--enable-chunked-prefill`、`--block-size`、调度参数）与自动调整/fallback 行（`adjusted`/`falling back`/`disabled` 等）；缺失 keylines 时 `MISSING_KEYLINES` 降级并提示可补抓后重跑。
  5. 判定：
     - 某类别 GPU time 坏版显著上升、两版配置基本一致 → `kernel_regression`（指明阶段与类别）；
     - 配置有实质差异且与回退相关 → `config`；
     - 两者皆有 → `mixed`（并列并标主次）；
     - 定位不到明显单一回退点 → `NO_CLEAR_REGRESSION`（如实说明，不强凑）。
- 输出：`verdict`、`verdict_reason`、`regression_points`、`category_diff`、`gpu_util_diff`、`keyline_diff`、可选 `result_json`；数字逐字来自类别 JSON 与日志；错误码还包括 `INVALID_INPUT`。
- 边界：不追踪 commit/源码，不跑压测验证；配置覆盖验证不在本能力范围内。

## n=1 噪声与双证据纪律

- 源仓文档记录的反例（未附原始 trace，作为文档记载引用）：好/坏各只抓 1 次极小负载时，一版单次出现 **471ms 孤立 gap**，把 `busy%` 从 **74.3% 拉到 45.6%**，但两版逐类别 kernel 耗时几乎一致（差 **<1.3pp**）。这说明 `busy/idle%` 对单次偶发调度空闲非常敏感。
- 判定纪律：
  - 必须同时看**类别级 kernel 耗时**（相对稳定）与**busy/idle%**（n=1 噪声大）两条证据；
  - 只有类别耗时也同步显著变化时，busy/idle% 差异才可作为支持证据；
  - 有条件时每版重复抓 ≥3–5 次取中位数，再做版本比较；
  - `largest_idle_gaps` 的变化用于解释“idle 变多→调度/通信空泡增大”的假设，但不能单独定因；
  - 所有数字逐字来自类别 JSON 与 `server_keylines.log`，不取整、不臆造。

## SGLang 可比性、rank 配对与 keyline 差异

- **Comparability**（SGLangTraceRegressionComparison v2）：准备 good/bad 两份 `SGLangTraceAggregate` v2 与 comparability JSON：
  `{"same_model": true, "same_dataset": true, "same_runtime_fingerprint": true, "same_capture_profile": true, "same_profiler_recipe": true}`。
  任一核心字段为 false → `NOT_COMPARABLE`；不比较启动配置、不追 commit、不自动生成回退根因。
- **rank 配对**：先按 `(stage, dp_rank, tp_rank)` 取交集，对每个 rank pair 计算差异，再对 pair 取均值；rank 集不对称 → `PARTIAL` 并给出 `missing`，**不补零**。主变化依据为 share 与 busy/idle；`gpu_time_ms_mean` 仅保留为 diagnostic evidence，不能作为生产延迟或回退裁决。`largest_share_change` 按 `abs(delta_share_pct)` 排序。
- **Keyline diff**（SGLangProfilingKeylineDiff v1）：
  - 冻结的 `runtime.argv` 是参数事实主源；keyline 文件只补充运行期自动调整和 fallback；
  - 自动调整识别词：`adjusted`、`adjusting`、`auto`、`chunked prefill`、`cuda graph`、`max bs`、`memory fraction`；
  - fallback 识别词：`fallback`、`unavailable`、`disabled`、`instead of` 以及通信/MoE 相关词；命中只形成可追溯事实，不等于根因；
  - 脱敏：敏感键匹配 `token`、`password/passwd`、`secret`、`api-key/api_key`、`access-key/access_key`；argv 中的值替换为 `<redacted>`，日志中的 `key=value` 或 `key: value` 同样脱敏；
  - 只输出差异事实（参数变化、自动调整、fallback、缺失来源、敏感参数等），不生成配置根因 verdict。

## 诊断三层分层与禁止性规则

- 一次诊断调用只选 `operation=bottleneck` 或 `regression`，共享证据声明规则。
- 输出三层：
  - **Fact**：直接来自 aggregate/comparison/keyline，数字必须有 evidence ref；
  - **Inference**：使用 `likely`、`consistent with` 等非确定措辞，并给 confidence；
  - **Recommendation**：提出下一步验证，不承诺收益。
- `bottleneck`：根据主导类别区分 compute/communication；证据 `PARTIAL` 或 `compute_other` 占主导时返回 `INCONCLUSIVE`，不得强凑 verdict。
- `regression`：存在参数/fallback 变化时可输出 `configuration_change_likely`；参数 fingerprint 相同且 trace share 变化时可输出 `kernel_behavior_change_likely`；证据冲突或不可比时降级。
- 禁止性规则：输出生产 latency/TTFT/TPOT/ITL 数字、commit 根因、固定 GPU busy 硬阈值证明、fuse/overlap 结论或未验证收益承诺。

## 证据与适用边界

- 本卡只整理固定源仓文档中的两版 trace 回归 diff 方法、n=1 噪声纪律、SGLang comparability/keyline/诊断三层边界（静态契约；不声明设备支持、实测性能或可运行承诺）。
- 与类别解析/聚合卡的关系：类别 JSON 的字段来自 [torch.profiler Chrome trace 离线分析](../../shared/guides/torch-profiler-trace-analysis.md)；多 trace 热点分析见 [torch.profiler trace 三角分析流水线](../../shared/guides/torch-profiler-hotspot-pipeline-analysis.md)。
- 来源为本地源仓 `metax_agent4kernel_all-master`，文件哈希与路径见 `sources/evidence/agent4kernel-perf/manifest.tsv`；不复制源码或大表，不带本地绝对路径与敏感值。
- 本卡未运行对比或诊断脚本；471ms/74.3%→45.6% 等数值无原始 trace，仅为源仓文档记载。
- 本卡不声称任何硬件或平台支持。
