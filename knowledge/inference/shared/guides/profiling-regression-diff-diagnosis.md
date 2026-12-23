---
type: Guide
title: Profiling 回归 diff 与诊断报告静态契约
description: 两版 trace 类别/keyline diff、n=1 噪声反例、SGLang 可比性/诊断/报告与采集状态机的固定来源静态契约。报告 schema 与固定章节名称是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。
tags:
- task.debugging
- task.validation
- topic.performance
- topic.tooling
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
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
- key: report-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-profiling-report/SKILL.md#L8-L59
- key: report-rules
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-profiling-report/references/report-rules.md#L1-L9
- key: profiler-recipe
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-profiling-capture-control/references/profiler-recipe.md#L1-L13
- key: state-machine
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-profiling-capture-control/references/state-machine.md#L1-L22
- key: evidence-schema
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-profiling-evidence-collect/references/evidence-schema.md#L1-L13
aliases:
- profiling-regression-diff-diagnosis
- profiling-regression-diff
- 回归 diff 诊断
- keyline diff
- n=1 噪声
- SGLangTraceRegressionComparison
- SGLangProfilingDiagnosis
platforms:
- unknown
- any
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
  note: 输入是 good/bad 两版类别 JSON 与可选 server_keylines.log。类别 JSON 期望 schema 与 trace-category-analysis 的 json_out 一致：{results:[{trace, gpu_event_count, total_kernel_ms, gpu_busy_ms, gpu_idle_ms, gpu_busy_pct, gpu_idle_pct, category_table:[{category,gpu_time_ms,share_pct,calls,top_kernels}], largest_idle_gaps, uncategorized_top},...]}；生产者不输出 stage 字段，默认 stage_encoding=trace_path（按 results[].trace 路径中的 prefill|decode 关键词归组，无法识别的条目跳过并在 verdict_reason 注明，降级不中断），也可由调用方按阶段分别传单阶段 JSON。diff 步骤：逐阶段逐类别对比 gpu_time_ms/share_pct，坏版 share 上升 >= min_delta_share_pct（默认 3.0）记回退点并按差值降序排 regression_points；同时对比 gpu_busy_pct/gpu_idle_pct 与 largest_idle_gaps；keyline 逐行对比 serve 参数（--gpu-memory-utilization/--max-num-batched-tokens/--enable-chunked-prefill/--block-size 与调度参数）和自动调整/fallback 行（adjusted/falling back/disabled）。判定：配置基本一致而类别 GPU time 显著上升→kernel_regression（指明阶段+类别）；配置有实质差异且与回退相关→config；两者皆有→mixed；无明显单一回退点如实报 NO_CLEAR_REGRESSION，不强凑。错误码 MISSING_GOOD_OR_BAD_BOTTLENECK、MISSING_KEYLINES（配置 diff 降级仍出结果）、NO_CLEAR_REGRESSION、INVALID_INPUT；所有数字逐字来自
    JSON/日志，不追 commit/源码。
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
  note: 'SGLang 回归比较输入为 good/bad 两份 SGLangTraceAggregate v2 与 comparability JSON，五个核心字段：same_model、same_dataset、same_runtime_fingerprint、same_capture_profile、same_profiler_recipe；任一为 false 返回 NOT_COMPARABLE。配对先按 (stage, dp_rank, tp_rank) 取交集，为每个 rank pair 求差再对 pair 取均值；rank 集不对称返回 PARTIAL 和 missing，不补零。largest_share_change 按 abs(delta_share_pct) 排序；gpu_time_ms_mean 仅作 diagnostic evidence，不能作为生产延迟或回退裁决。输出 schema SGLangTraceRegressionComparison v2，state∈{COMPARED,PARTIAL,NOT_COMPARABLE}，错误码 RESULT_NOT_FOUND、INVALID_RESULT、EMPTY_RESULT、INVALID_COMPARABILITY、OUTPUT_WRITE_ERROR。Keyline diff 以冻结的 runtime.argv 为参数事实主源，keyline 文件只补充运行期自动调整与 fallback；自动调整识别词包括 adjusted、adjusting、auto、chunked prefill、cuda graph、max bs、memory fraction；fallback 识别词包括 fallback、unavailable、disabled、instead of 以及通信/MoE 相关词；命中只形成可追溯事实，不等于根因。敏感键匹配 token、password/passwd、secret、api-key/api_key、access-key/access_key，argv 值与日志 key=value / key: value 中对应值统一脱敏为 <redacted>。Keyline diff 输出 schema SGLangProfilingKeylineDiff v1，state∈{COMPARED,PARTIAL}，错误码
    SOURCE_NOT_FOUND、INVALID_RUNTIME_SPEC、INVALID_KEYLINE_SOURCE、OUTPUT_WRITE_ERROR；只输出差异事实，不生成配置根因 verdict。'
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
  note: 诊断输出固定三层：Fact 直接来自 aggregate/comparison/keyline，数字必须带 evidence ref；Inference 使用 likely/consistent with 等非确定措辞并给 confidence；Recommendation 提出下一步验证，不承诺收益。一次调用只选 operation=bottleneck 或 regression，共享证据声明规则。bottleneck 按主导类别区分 compute/communication；证据 PARTIAL 或 compute_other 占主导时返回 INCONCLUSIVE。regression：存在参数/fallback 变化时可输出 configuration_change_likely；参数 fingerprint 相同且 trace share 变化时可输出 kernel_behavior_change_likely；证据冲突或不可比时降级。禁止：生产 latency/TTFT/TPOT/ITL 数字、commit 根因、固定 GPU busy 硬阈值证明、fuse/overlap 或收益保证。schema SGLangProfilingDiagnosis v1，state∈{COMPLETE,PARTIAL,INCONCLUSIVE}，错误码 INVALID_OPERATION、INSUFFICIENT_EVIDENCE、INVALID_DIAGNOSIS、UNSUPPORTED_CLAIM、OUTPUT_WRITE_ERROR。
- id: report-contract
  kind: doc
  section: 报告契约与固定状态章节
  scope:
    platforms: unknown
    framework: sglang
  evidence:
  - report-skill
  - report-rules
  locator: metax_atomic_skills/skills/sglang-profiling-report/references/report-rules.md#L1-L9
  note: '报告权威路径只能是 RunLayout 给定的 results/profiling_report.md；调用一次只执行 generate 或 validate。固定状态章节：Capture State、Evidence State、Analysis State、Cleanup State。case1 包含 diagnosis；case2 额外包含两侧 capture identity、Comparability、Trace Difference、Keyline Difference 与 Regression Diagnosis。所有含数字的 Fact/Inference/Recommendation 行必须有 [evidence: ...]；Profiler caveat 必须明确时间与占比是 diagnostic evidence，不是生产 latency 或 benchmark verdict。PARTIAL 报告必须保留 missing stage/rank、issue code、preserved container 与 cleanup failure，不得写“完整成功”；禁止 commit 根因和未验证收益承诺。输出 schema SGLangProfilingReportResult v1，state∈{GENERATED,VALID}，report_state∈{COMPLETE,PARTIAL}；错误码 REPORT_INPUT_INVALID、REPORT_PATH_INVALID、REPORT_INVALID、OUTPUT_WRITE_ERROR；generate 只允许写 RunLayout 明确给出的 report_path，validate 只读。'
- id: capture-state-evidence
  kind: code
  section: 采集状态机、recipe 与证据清单
  scope:
    platforms: unknown
    framework: sglang
  evidence:
  - profiler-recipe
  - state-machine
  - evidence-schema
  locator: metax_atomic_skills/skills/sglang-profiling-capture-control/references/state-machine.md#L1-L22
  note: SGLang 默认 capture profile：prefill input length 15360、output length 8、prompts 2、concurrency 1；decode input length 64、output length 512、prompts 2、concurrency 1；watchdog 1800s。serve 必须在启动前注入来源事实规定的 profiler 环境，并把“已注入”作为观察证据，不从健康状态反推；prefill/decode 用不同远端目录，抓取前只清理当前 capture/current stage 旧文件；真实执行走 remote-ssh，镜像 ensure 走 docker-pull，长任务异步轮询；停止使用已记录 PGID 并核对进程命令；清理只处理带精确 workflow label 的容器，不删镜像、不扫描其它 workflow。状态机合法主链：CREATED → PREFLIGHT_READY → PREPARED → READY；READY → CAPTURING → READY/CAPTURED/PARTIAL；READY/CAPTURED/PARTIAL → STOPPED → CLEANED。status 只对账本 capture 的 container/process/health/task handle 和 stage 文件，不提交新任务；响应丢失时先 status；已有 RUNNING task handle 时不得重复 capture。Operation 证据：preflight 只读检查 SSH/路径/Docker/flags/GPU 数/端口；start 记录 PID/PGID/port/GPU/health/profiler env/runtime fingerprint；stop 需 authorized capture id + workflow/container/process 三项 ownership；cleanup 需 authorized capture id + workflow/container ownership + policy 结果。脚本输出的 operation_plan 是授权 harness 的动作边界，不表示已自动执行。证据清单
    entry kind 允许 trace、csv、serve_log、bench_log、keyline；trace/csv 必须显式 stage，trace 还必须有整数 dp_rank/tp_rank。representative 对每个 stage、每个 DP 取最小 TP，并要求两 stage 结果完全相同；否则不偷偷替换 rank，而是 PARTIAL + RANK_SELECTION_INCOMPLETE；all 保留全部合法 trace；CSV 始终按白名单全量复制；每个复制文件记录路径、rank、size 与 SHA256；Bundle 技术 state 只描述证据完整性，不修改 CaptureHandle。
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
  - report-rules
  locator: metax_atomic_skills/skills/profiling-regression-diff/references/REGRESSION_METHOD.md#L1-L25
  note: 本卡只整理固定源仓脚本/文档中的 trace 回归 diff 方法、n=1 噪声纪律、SGLang 可比性与配对、keyline 脱敏、诊断三层与报告/状态机契约（静态整理，不声明设备支持、实测性能或可运行承诺）。来源为本地源仓；n=1 案例数值与状态机/错误码均来自源仓文档文本；本卡未运行对比、诊断或报告脚本。 新增静态声明 claim（static-report-schema-interface）为 platforms:any，仅复述报告 schema 与固定章节名称；本 scope claim 及其余 claim/来源范围保持 unknown。
- id: static-report-schema-interface
  kind: declaration
  section: 静态声明：报告 schema 与固定章节
  scope:
    platforms: any
    framework: sglang
  evidence:
  - report-skill
  - report-rules
  locator: metax_atomic_skills/skills/sglang-profiling-report/SKILL.md#L10-L29; metax_atomic_skills/skills/sglang-profiling-report/references/report-rules.md#L3-L5
  note: 源仓 sglang-profiling-report 文档的静态 schema/章节约定：schema_name=SGLangProfilingReportResult、schema_version=1、operation 为 generate 或 validate、state 为 GENERATED 或 VALID、report_state 为 COMPLETE 或 PARTIAL；report-rules 固定权威路径 results/profiling_report.md、四个状态章节 Capture State、Evidence State、Analysis State、Cleanup State，以及 case1/case2 的章节集合。本 claim 仅复述固定文档的静态 schema、枚举与章节名称，与硬件型号、设备能力、运行验证或性能无关。
---

# Profiling 回归 diff 与诊断报告契约

## 核心结论

- 回归定位先回答两件事：**哪个阶段/类别变慢**、**变慢是配置差异还是 kernel 行为回退**。两版 trace 的类别级结果按阶段逐类 diff，配合启动配置 keyline diff 给出 `config`、`kernel_regression` 或 `mixed` 判定；定位不到明显回退点时如实给 `NO_CLEAR_REGRESSION`，不追 commit/源码。
- 类别 JSON 生产者不输出 `stage` 字段，阶段来自 trace 路径中的 `prefill|decode` 关键词或调用方按阶段分文件传入；无法识别阶段要跳过并在理由中注明。
- `busy/idle%` 在 n=1 小负载下噪声很大，必须与类别级 kernel 耗时**双证据一致**，有条件时每版重复 3–5 次取中位数；所有数字逐字来自输入，不臆造。
- SGLang 侧把比较、keyline、诊断、报告拆成独立 schema：可比性五字段任一 false 即 `NOT_COMPARABLE`，rank 集不对称返回 `PARTIAL` 且不补零；诊断固定 Fact/Inference/Recommendation；报告固定路径与四个状态章节，PARTIAL 必须保留缺失项。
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
- **rank 配对**：先按 `(stage, dp_rank, tp_rank)` 取交集，对每个 rank pair 计算差异，再对 pair 取均值；rank 集不对称 → `PARTIAL` 并给出 `missing`，**不补零**。主变化依据为 share 与 busy/idle；`gpu_time_ms_mean` 仅保留为 diagnostic evidence，不能作为生产延迟或回退裁决。`largest_share_change` 按 `abs(delta_share_pct)` 排序。输出 `state ∈ {COMPARED, PARTIAL, NOT_COMPARABLE}`，错误码 `RESULT_NOT_FOUND`、`INVALID_RESULT`、`EMPTY_RESULT`、`INVALID_COMPARABILITY`、`OUTPUT_WRITE_ERROR`。
- **Keyline diff**（SGLangProfilingKeylineDiff v1）：
  - 冻结的 `runtime.argv` 是参数事实主源；keyline 文件只补充运行期自动调整和 fallback；
  - 自动调整识别词：`adjusted`、`adjusting`、`auto`、`chunked prefill`、`cuda graph`、`max bs`、`memory fraction`；
  - fallback 识别词：`fallback`、`unavailable`、`disabled`、`instead of` 以及通信/MoE 相关词；命中只形成可追溯事实，不等于根因；
  - 脱敏：敏感键匹配 `token`、`password/passwd`、`secret`、`api-key/api_key`、`access-key/access_key`；argv 中的值替换为 `<redacted>`，日志中的 `key=value` 或 `key: value` 同样脱敏；
  - 输出字段含 `schema_name`、`schema_version`、`state`（`COMPARED|PARTIAL`）、`runtime_fingerprint_equal`、`parameter_changes`、`automatic_adjustments`、`fallback_changes`、`same_parameters`、`missing_sources`、`sensitive_parameters`、`issues`；错误码 `SOURCE_NOT_FOUND`、`INVALID_RUNTIME_SPEC`、`INVALID_KEYLINE_SOURCE`、`OUTPUT_WRITE_ERROR`；只输出差异事实，不生成配置根因 verdict。

## 诊断三层分层与禁止性规则

- 一次诊断调用只选 `operation=bottleneck` 或 `regression`，共享证据声明规则。
- 输出三层（SGLangProfilingDiagnosis v1）：
  - **Fact**：直接来自 aggregate/comparison/keyline，数字必须有 evidence ref；
  - **Inference**：使用 `likely`、`consistent with` 等非确定措辞，并给 confidence；
  - **Recommendation**：提出下一步验证，不承诺收益。
- `bottleneck`：根据主导类别区分 compute/communication；证据 `PARTIAL` 或 `compute_other` 占主导时返回 `INCONCLUSIVE`，不得强凑 verdict。
- `regression`：存在参数/fallback 变化时可输出 `configuration_change_likely`；参数 fingerprint 相同且 trace share 变化时可输出 `kernel_behavior_change_likely`；证据冲突或不可比时降级。
- 禁止性规则：输出生产 latency/TTFT/TPOT/ITL 数字、commit 根因、固定 GPU busy 硬阈值证明、fuse/overlap 结论或未验证收益承诺。
- 输出字段：`schema_name`、`schema_version`、`operation`、`state ∈ {COMPLETE, PARTIAL, INCONCLUSIVE}`、`classification`、`facts`、`inferences`、`recommendations`、`limitations`、`issues`；错误码 `INVALID_OPERATION`、`INSUFFICIENT_EVIDENCE`、`INVALID_DIAGNOSIS`、`UNSUPPORTED_CLAIM`、`OUTPUT_WRITE_ERROR`。

## 报告契约与固定状态章节

- 权威路径只能是 RunLayout 给定的 `results/profiling_report.md`（错误路径返回 `REPORT_PATH_INVALID`）；一次调用只执行 `generate` 或 `validate`；generate 只允许写该 report_path，validate 只读报告。
- 固定状态章节：**Capture State**、**Evidence State**、**Analysis State**、**Cleanup State**。报告必须分开呈现 capture 技术状态、evidence 完整性、analysis 结论与 cleanup 状态。
- case1 包含 diagnosis；case2 额外包含两侧 capture identity、Comparability、Trace Difference、Keyline Difference 与 Regression Diagnosis。
- 数字引用纪律：所有含数字的 Fact/Inference/Recommendation 行必须有 `[evidence: ...]`；Profiler caveat 必须明确时间与占比是 diagnostic evidence，不是生产 latency 或 benchmark verdict。
- PARTIAL 报告必须保留缺失 stage/rank、issue code、preserved container 与 cleanup failure，不得写“完整成功”；禁止 commit 根因和未验证收益承诺。
- 输出 schema SGLangProfilingReportResult v1：`state ∈ {GENERATED, VALID}`，generate 时返回 `report_state ∈ {COMPLETE, PARTIAL}`；错误码 `REPORT_INPUT_INVALID`、`REPORT_PATH_INVALID`、`REPORT_INVALID`、`OUTPUT_WRITE_ERROR`。

## 采集状态机、recipe 与证据清单

- 默认 capture profile（SGLang profiling capture-control）：
  - prefill：input length 15360，output length 8，prompts 2，concurrency 1；
  - decode：input length 64，output length 512，prompts 2，concurrency 1；
  - watchdog：1800 seconds。
- Serve 必须在启动前注入来源事实规定的 profiler 环境，并把“已注入”作为观察证据，不得从健康状态反推；prefill/decode 使用不同远端目录，抓取前只清理当前 capture/current stage 的旧文件；真实执行走 `remote-ssh`，镜像 ensure 走 `docker-pull`，长任务遵循异步轮询；命令中不得内嵌 SSH 密码、registry 密码、token 或完整 `ENV_PARAMS`。
- 停止使用已记录 PGID 并同时核对进程命令；清理只处理带精确 workflow label 的容器，不删除镜像或扫描其它 workflow。
- 状态机合法主链：
  - `CREATED → PREFLIGHT_READY → PREPARED → READY`
  - `READY → CAPTURING → READY/CAPTURED/PARTIAL`
  - `READY/CAPTURED/PARTIAL → STOPPED → CLEANED`
- `status` 只对账本 capture 的 container、process、health、task handle 和 stage 文件，不提交新任务；响应丢失时先 status；已有 `RUNNING` task handle 时不得重复 capture。
- Operation 与证据：
  - `preflight`：SSH、路径、Docker、flags、GPU count、port 只读检查；
  - `prepare`：image ready、container id、workflow label match；
  - `start`：PID/PGID、port、GPU、health、profiler env、runtime fingerprint；
  - `capture`：单 stage task state 与 owned remote files；
  - `stop`：authorized capture id + workflow/container/process 三项 ownership；
  - `cleanup`：authorized capture id + workflow/container ownership + policy 结果；
  - 脚本输出 `operation_plan` 是授权 harness 的动作边界，不表示动作已自动执行。
- Evidence inventory：
  - 允许 entry `kind`：`trace`、`csv`、`serve_log`、`bench_log`、`keyline`；
  - trace/csv 必须显式 `stage`；trace 还必须有整数 `dp_rank`/`tp_rank`；
  - 真实传输后 entry 至少包含路径、stage/rank、size、SHA256 等字段（如 `kind`、`stage`、`dp_rank`、`tp_rank`、`remote_path`、`source_path`、`sha256`）；
  - `representative` 对每个 stage、每个 DP 选择最小 TP，并要求两 stage 结果完全相同；否则不偷偷替换 rank，而是 `PARTIAL` + `RANK_SELECTION_INCOMPLETE`；`all` 保留全部合法 trace；CSV 始终按白名单全量复制；
  - Bundle 的技术 state 只描述证据完整性，不修改 CaptureHandle；每个复制文件记录路径、rank、size 与 SHA256。

## 静态声明：报告 schema 与固定章节

源仓 `sglang-profiling-report/SKILL.md`（L10-29）定义静态输出 schema：`schema_name=SGLangProfilingReportResult`、`schema_version=1`、`operation ∈ {generate, validate}`、`state ∈ {GENERATED, VALID}`、`report_state ∈ {COMPLETE, PARTIAL}`；`report-rules.md`（L3-5）固定权威路径 `results/profiling_report.md`、四个状态章节 `Capture State`、`Evidence State`、`Analysis State`、`Cleanup State` 及 case1/case2 章节要求。该声明只复述文档静态 schema 与章节名称，与硬件、运行验证、报告内容正确性或性能无关。

## 证据与适用边界

- 平台范围分层：静态声明 claim static-report-schema-interface 为 platforms:any（仅复述固定文档的报告 schema、状态枚举与章节名称，与硬件无关）；本卡其余 claim 与来源范围保持 platforms:unknown，不声明设备支持、实测结果或可运行性。


- 本卡只整理固定源仓脚本/文档中的两版 trace 回归 diff 方法与 SGLang profiling 域的 comparability/keyline/diagnosis/report/capture 状态机契约（静态契约；claim scope 的 platforms 保持 `unknown`，SGLang 相关 claim 另标 `framework: sglang`；不声明设备支持、实测性能或可运行承诺）。
- 与类别解析/聚合卡的关系：类别 JSON 的字段来自 [torch.profiler Chrome trace 离线分析](../../shared/guides/torch-profiler-trace-analysis.md)；多 trace 热点分析见 [torch.profiler trace 三角分析流水线](../../shared/guides/torch-profiler-hotspot-pipeline-analysis.md)。
- 来源为本地源仓 `metax_agent4kernel_all-master`，文件哈希与路径见 `sources/evidence/agent4kernel-perf/manifest.tsv`；不复制源码或大表，不带本地绝对路径与敏感值。
- 本卡未运行对比、诊断、报告或采集脚本；471ms/74.3%→45.6% 等数值无原始 trace，仅为源仓文档记载；状态机与证据清单为契约规则，未在真机复现。

### 静态分析边界与未验证项

- 口径：本卡只整理固定源仓脚本/文档中的工具流程、契约规则、版本文本与来源缺失边界（静态阅读）；未执行 diff、诊断、报告或采集脚本，不声明任何设备支持、实测性能或可运行承诺；平台适用范围保持 `unknown`。
- 471ms 孤立 gap、busy 74.3%→45.6%、<1.3pp 等示例数字只来自源仓文档记载，源仓未提供对应原始 trace/log，无法核对数值来源；本卡不作实测事实。
- SGLang comparability 五字段、keyline 别名/脱敏与诊断/报告 schema 仅来自源仓 skill 与契约文档；源仓未提供真实 SGLang run 产物或对应失败复现记录，本卡仅按契约文本记录。
- 状态机、recipe 与证据清单多数是源仓契约/流程脚本规则；本卡只做静态阅读，未执行采集、远端操作或清理，未在真实环境验证。
- 本卡不声称任何硬件或平台支持。
