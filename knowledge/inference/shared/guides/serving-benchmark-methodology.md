---
type: Guide
title: 服务基准压测方法学：warmup/measurement、资格过滤、场景主指标与报告对账
description: 整理 SGLang/vLLM serving benchmark 的测量与判定口径：默认 1 次 warmup + 3 次 measurement（warmup 不入聚合、失败即停该 case）；仅 bench_status=SUCCESS 的 measurement 行参与聚合；资格门槛 request_success_rate>=min_success_rate（默认 0.60，按实参渲染）；7 场景固定主指标且禁止跨场景全局最优；报告按远端 Serving Benchmark Result 块数对账（期望 3×batch-count、幽灵候选/缺真值/空日志 FAIL、PARTIAL 退出码 3）；结果比较固定维度、单位/方向一致、零分母 null+gap；ONNX 预热/同步/partial samples 与吞吐公式；回归报告隔离单 run 后跑 parse_all_tasks.py 且 report.csv 权威；batched_test 证据分级、ModelZoo 对账/规范化/完整性、统一报告 verdict 与量化报告终态。来源为本地内部 workflow 规范/脚本清单。
tags:
- task.validation
- task.testing
- topic.performance
- topic.model_serving
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: sweep-csv
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/bench-sweep-run/references/bench-sweep-run.md#L122-L148
- key: summary-scenarios
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/benchmark-summary-build/references/benchmark-summary.md#L62-L112
- key: report-verify-doc
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/benchmark-report-render/references/REPORT_VERIFICATION.md#L6-L27
- key: report-verify-code
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/benchmark-report-render/scripts/verify_report.py#L66-L112
- key: result-compare
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/benchmark-result-compare/scripts/run.py#L10-L40
- key: onnx-policy
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-runtime-benchmark/references/measurement-policy.md#L3-L21
- key: onnx-benchmark
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/onnx-runtime-benchmark/scripts/benchmark.py#L59-L158
- key: regression-report
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-bench-regression-report/SKILL.md#L96-L144
- key: batched-data
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/batched-test-evidence-analyze/references/data-analysis.md#L5-L49
- key: batched-rules
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/batched-test-evidence-analyze/scripts/analyze_batched_test_evidence.py#L72-L90
- key: batched-infer
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/batched-test-evidence-analyze/scripts/analyze_batched_test_evidence.py#L258-L360
- key: batched-evidence-missing
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/batched-test-evidence-analyze/scripts/analyze_batched_test_evidence.py#L766-L787
- key: modelzoo-queue
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/modelzoo-result-reconcile/references/MODELZOO_QUEUE.md#L3-L35
- key: modelzoo-reconcile
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/modelzoo-result-reconcile/SKILL.md#L25-L81
- key: modelzoo-normalize
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/modelzoo-result-normalize/SKILL.md#L44-L49
- key: modelzoo-completeness
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/modelzoo-evidence-completeness/SKILL.md#L8-L47
- key: unified-reporting
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/unified-report-build/references/reporting.md#L5-L52
- key: unified-presummary
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/unified-report-build/references/pre-summary-review.md#L8-L40
- key: quant-report
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-quantization-report-generation/references/report-rules.md#L3-L8
- key: batched-launch
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/batched-test-launch/SKILL.md#L62-L130
- key: batched-dryrun
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/batched-test-dry-run/SKILL.md#L130-L177
- key: manifest-obs
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
aliases:
- serving benchmark methodology
- 服务基准压测方法学
- warmup 1 measurement 3
- min_success_rate
- Serving Benchmark Result 对账
- PARTIAL 退出码 3
- 场景主指标
- ModelZoo 对账
- batched_test 证据分级
platforms:
- unknown
claims:
- id: warmup-and-qualification
  kind: doc
  section: 测量轮次与资格过滤
  scope:
    platforms: any
  evidence:
  - sweep-csv
  - summary-scenarios
  locator: metax_atomic_skills/skills/bench-sweep-run/references/bench-sweep-run.md#L122-L148; metax_atomic_skills/skills/benchmark-summary-build/references/benchmark-summary.md#L78-L96
  note: 默认每 bench case 1 次 warmup + 3 次 measurement（progress CSV 每组 4 行）；脚本强制 warmup_runs>=0、measurement_runs>=1；warmup 失败 BENCH_CASE_STOP_AFTER_WARMUP_FAILURE 立即停止该 case，warmup 不入聚合；聚合仅计 run_role=measurement 且 bench_status=SUCCESS 的行；无成功 measurement 行时聚合行 NO_QUALIFIED_MEASUREMENTS/error_reason=no_successful_measurement_runs/均值 NA；失败行指标 NA，不得把 0 当性能；header-only CSV 不判成功；资格=SUCCESS 且 request_success_rate>=min_success_rate（默认 0.60 为输入参数，报告文本必须按实参回显，硬编码残留 THRESHOLD_TEXT_MISMATCH）。均为内部 workflow 规范，不是通用 benchmark 标准。
- id: scenario-metrics
  kind: doc
  section: 七场景主指标与禁止跨场景择优
  scope:
    platforms: any
  evidence:
  - summary-scenarios
  locator: metax_atomic_skills/skills/benchmark-summary-build/references/benchmark-summary.md#L62-L96
  note: 按 input_length/output_length/max_concurrency 分 7 场景并各固定主指标：短问答低并发 mean_ttft_ms 越小越好；短问答高并发 request_throughput 越大越好；长上下文读取 mean_ttft_ms 越小越好；长输出生成 output_token_throughput 越大越好；长上下文长输出 total_token_throughput 越大越好；混合高并发 request_throughput 越大越好；均衡服务 total_token_throughput 越大越好。禁止跨场景挑一个全局最优组合；失败行仍计入场景覆盖统计但不得作为推荐；摘要 JSON 是报告唯一数据来源；复用 summary 前须做新鲜度比对（mtime 与 CSV 行数/哈希），仅验存在性不足；模板占位符按 <[A-Z][A-Z0-9_]*> 复检，残留 PLACEHOLDER_RESIDUE。
- id: report-reconcile
  kind: code
  section: 报告结构对账与 PARTIAL 语义
  scope:
    platforms: any
  evidence:
  - report-verify-doc
  - report-verify-code
  locator: metax_atomic_skills/skills/benchmark-report-render/references/REPORT_VERIFICATION.md#L6-L27; metax_atomic_skills/skills/benchmark-report-render/scripts/verify_report.py#L66-L112
  note: 远端 bench.log 的 "============ Serving Benchmark Result ============" 完整块数为唯一真值（缺失/无块记 0，不得用场景开始标记充数）；期望负载点=3×batch-count；报告出现的配置编号必须属于 result.json candidate_id（幽灵候选 FAIL）；缺真值/空日志/result scenarios 数与远端块数不符均 FAIL（退出码 2）；块数不等于期望返回 PARTIAL（退出码 3）；0=PASS、1=ERROR；脚本只做结构对账，指标数值仍须逐项对照原始日志，不能由 PASS 推断质量达标。
- id: result-compare
  kind: code
  section: 结果比较固定维度与方向口径
  scope:
    platforms: any
  evidence:
  - result-compare
  locator: metax_atomic_skills/skills/benchmark-result-compare/scripts/run.py#L10-L40
  note: 请求顶层 require 必须同时提供非空 results、metrics 与 varying_dimensions（缺一即输入校验失败，varying_dimensions 不允许为空）；至少 2 个过滤后 run 且 run_id 唯一；固定维度 mode/tool_version/model_identity/dataset_identity/sample_count 加 configuration.* 中两 run 出现的全部键，只有显式 varying_dimensions 允许不同，其余不一致记 fixed_dimension_mismatches 且 pair 不 comparable；completeness!=complete 也记不可比；指标须存在且 unit/direction 与请求一致否则 gap METRIC_MISSING_OR_UNIT_DIRECTION_MISMATCH；difference=candidate-baseline；ratio 在 baseline==0 时为 null 并记 ZERO_DENOMINATOR；improvement=difference×(higher 为 +1、lower 为 -1)，neutral 不给 improvement。
- id: onnx-measurement
  kind: code
  section: ONNX 基准预热、同步与部分样本
  scope:
    platforms: any
  evidence:
  - onnx-policy
  - onnx-benchmark
  locator: metax_atomic_skills/skills/onnx-runtime-benchmark/references/measurement-policy.md#L3-L21; metax_atomic_skills/skills/onnx-runtime-benchmark/scripts/benchmark.py#L59-L158
  note: 推理前校验 inputs 必须是非空命名对象，否则 INPUT_MISMATCH；warmup_runs>=0、runs>0、batch_size>0 且均为非 bool 整数，否则 INVALID_ITERATIONS；sync_policy 仅 none/before-after，否则 INVALID_INPUT；warmup 使用与 measurement 相同的命名输入和同步策略但不进入 samples_ms；异步加速器仅在 before-after+显式 synchronizer 下计时，none 只适用于主机返回已包围完成工作；缺 synchronizer 的 before-after 是 INVALID_INPUT；provider evidence 分 requested/available/selected 三份，请求的 provider 必须同时可用且被选中，CPU 回退不得标为加速器性能；失败时保留 partial samples_ms/sample_count 但 latency/throughput 摘要为 null（status FAILED）；吞吐=batch_size*1000/mean_ms（mean>0 否则 null），latency 输出 min/max/mean/median/p90/p95（线性插值分位），prompt 不以仓库报告值估算。
- id: regression-report
  kind: doc
  section: 回归报告隔离与 report.csv 权威
  scope:
    platforms: any
  evidence:
  - regression-report
  locator: metax_atomic_skills/skills/vllm-bench-regression-report/SKILL.md#L96-L144
  note: perf/perf+infer 模式下先按 remote_run_dir 建仅含一个 <YYYYMMDD_HHMM> 子目录的隔离解析根（PARSE_ROOT，符号链接或拷贝），再运行 parse_all_tasks.py --res-dir/--device-type/--threshold；RESULT_ROOT 含多个历史 run 时禁止直接对其执行；report.csv 是权威回退报告，必须由原脚本生成，不得用手动读 summary.csv 替代回退判定；脚本写入隔离链接目标时 report_csv 指向原 run，写入拷贝时须回写 <remote_run_dir>/report.csv 并记录来源；stdout/stderr 落 logs/parse-report.log（含 Execute succefully 汇总行）；外部 MySQL 基线需确认 REMOTE_DB_URL 已被受控补丁修补；bench_tasks_result 缺失 FAIL，无法定位本次 run NEEDS_AGENT。
- id: batched-test-evidence
  kind: code
  section: 批量测试证据分级与字段口径
  scope:
    platforms: any
  evidence:
  - batched-data
  - batched-rules
  - batched-infer
  - batched-evidence-missing
  - batched-launch
  - batched-dryrun
  locator: metax_atomic_skills/skills/batched-test-evidence-analyze/references/data-analysis.md#L5-L49; metax_atomic_skills/skills/batched-test-evidence-analyze/scripts/analyze_batched_test_evidence.py#L72-L90; metax_atomic_skills/skills/batched-test-evidence-analyze/scripts/analyze_batched_test_evidence.py#L258-L360; metax_atomic_skills/skills/batched-test-evidence-analyze/scripts/analyze_batched_test_evidence.py#L766-L787; metax_atomic_skills/skills/batched-test-launch/SKILL.md#L62-L130; metax_atomic_skills/skills/batched-test-dry-run/SKILL.md#L130-L177
  note: 证据分级（blocking=无法形成核心结论）：infer/perf+infer 的 inference_results.csv、perf/perf+infer 的 bench_tasks_result.csv 与 summary.csv/*__summary.csv 为 blocking；VQA Sample 日志（*_text_only_inference.log、*_single_image_inference.log）、report.csv、parse-report.log 为 degrading；evidence_dir 不存在时 return_code=FAIL 且分析脚本退出码 2；runtime_pass=Stage=="NORMAL_END" and not Reason；regression_pass 按 report.csv note=="pass" 计数；parallel_config 从 _tpN_ppN_dpN 归一为 tpNdpNppN；VQA Sample 全量保留，keyword_hit 仅在提供 case YAML 时为 true/false 否则 unknown；脚本失败走手动提取须写 manual_fallback_reason 且整体通常不高于 WARN；batched-test-launch 远端写 launch.command.txt/status.json/stdout.log/stderr.log/exitcode 且结果目录为 <result_root>/<YYYYMMDD_HHMM>，dry-run 选中数为 0 → NEEDS_USER，无法解析保留日志写 unknown 非失败；无 ML 栈宿主避免 host 模式（collect_env.py 硬依赖 torch，实测 UnboundLocalError version_str）。
- id: modelzoo-reconcile
  kind: doc
  section: ModelZoo 对账、规范化与完整性语义
  scope:
    platforms: any
  evidence:
  - modelzoo-queue
  - modelzoo-reconcile
  - modelzoo-normalize
  - modelzoo-completeness
  locator: metax_atomic_skills/skills/modelzoo-result-reconcile/references/MODELZOO_QUEUE.md#L3-L35; metax_atomic_skills/skills/modelzoo-result-reconcile/SKILL.md#L25-L81; metax_atomic_skills/skills/modelzoo-result-normalize/SKILL.md#L44-L49; metax_atomic_skills/skills/modelzoo-evidence-completeness/SKILL.md#L8-L47
  note: 以 run-plan expected_cases 为完整清单逐案匹配（模型目录/task/server ID/benchmark/输入输出长度/请求数/并发）；workload_status 枚举 PASS/PARTIAL/FAILED/INCONCLUSIVE，行状态 NOT_RUN/PASS/FAILED/INCONCLUSIVE；random PASS 必须同时 client status=pass、请求全部完成、Output token throughput/Mean TTFT(ms)/Mean TPOT(ms/token) 有效；占位行无效、缺失指标 null 显示 — 不填 0；重复同 case 标 INCONCLUSIVE 不挑最新/平均；计划外记录为异常整体不能 PASS；throughput 列必须 Output token throughput(tok/s) 非 Total；CEval/MMLU 保持原始单位不 ×100 不设阈值；只扫描本次 log 目录，平台终态由 allocator 确认（查询异常≠终态）；旧 schema 变化停止或 INCONCLUSIVE；normalize 未知字段入 raw_fields、不派生 verdict、每条证据含路径/行号/sha256；completeness 的 COMPLETE/INCOMPLETE/EXCLUDED 均 CLI 0 且不等于命令失败；脚本退出 0 只是报告生成成功不能解释为 workload PASS。
- id: unified-report-verdict
  kind: doc
  section: 统一报告 verdict 与禁止以路径替代数据
  scope:
    platforms: any
  evidence:
  - unified-reporting
  - unified-presummary
  - quant-report
  locator: metax_atomic_skills/skills/unified-report-build/references/reporting.md#L5-L52; metax_atomic_skills/skills/unified-report-build/references/pre-summary-review.md#L8-L40; metax_atomic_skills/skills/sglang-quantization-report-generation/references/report-rules.md#L3-L8
  note: verdict 四态 PASS/WARN/FAIL/BLOCKED；dry-run 模型选择成功且至少选中 1 个可判 PASS；禁止以路径替代数据（不得写"见 report.csv/详见附件/见日志"），证据路径须与具体指标同现，缺失写 not_available/缺失 并作为 WARN 数据缺口；blocking_missing_evidence 非空时结论通常不得高于 WARN；degrading 需说明降级字段与仍可靠结论；duplicate_candidates 提示可能混入历史 run；perf 必填 16 列（parallel_config、max_concurrency、num_prompts、random_input_len、random_output_len、dataset_name、request_throughput、output_throughput、total_token_throughput、mean_ttft_ms、p99_ttft_ms、mean_tpot_ms、p99_tpot_ms、mean_itl_ms、p99_itl_ms、duration）；预检要求 .workflow_env/.workflow_state.json 可读、每步 result.json、launch.py 日志、perf 的 bench_tasks_result.csv 与 report.csv、infer 的 inference_results.csv；量化报告终态 FAILED（必需步骤失败且无有效 W8A8 产物）/SKIPPED（输入已是可用 W8A8 且说明后续测试状态）/SUCCESS（有效产物且被要求加载/sanity/benchmark 全过）/PARTIAL（产物有效但加载/sanity/benchmark 任一失败、未完成或缺证据），报告须区分格式转换、量化、加载、固定问答、轻量性能与清理，固定问答≠完整精度评测。
- id: scope-boundary
  kind: doc
  section: 证据与适用范围
  scope:
    platforms: any
  evidence:
  - manifest-obs
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 来源为本地只读工作区 metax_agent4kernel_all-master 的内部 workflow 规范/脚本；只保存相对路径、SHA256、行数与行段，不复制源码或大表；规则不是 vLLM/SGLang 上游标准或硬件实测，跨 workflow 复用须重映射字段；所有脚本结论均须在目标环境复跑确认。指标定义（TTFT/TPOT/ITL/吞吐）见 inference/shared/concepts/observability/end-to-end-metrics，负载切分见 workload-dimensions，不在此重复。
---
## 结论速览

- **先过资格再谈性能**：每 case 默认 1 warmup + 3 measurement，只有 `bench_status=SUCCESS` 且 `request_success_rate >= min_success_rate` 的 measurement 行进入聚合；warmup、失败行与 NA 不能当性能，header-only CSV 不算成功。
- **只比自己场景的主指标**：7 个场景各有一个固定主指标，禁止跨场景挑“全局最优”；报告对账以远端 `Serving Benchmark Result` 块数为真值，块数不足是 `PARTIAL`（退出码 3），不是成功。
- **比较与测量各有关键前置**：结果比较必须显式提供非空 `varying_dimensions`，固定维度、单位和方向不一致都不可比；ONNX 基准的 `inputs` 错误码是 `INPUT_MISMATCH`，轮次/批量错误码才是 `INVALID_ITERATIONS`。
- **复用与删除都有陷阱**：旧 summary 要用 mtime/哈希判新鲜度；报告隔离时源示例的 `rm -rf` 仅作破坏性语义说明，不要直接执行。

## 测量轮次与资格过滤

- **每 case 轮次**：默认 `--warmup-runs 1 --measurement-runs 3`，依次执行 1 次 warmup（`run_role=warmup, run_index=1`）与 3 次 measurement（`run_role=measurement, run_index=1..3`），progress CSV 每组 4 行。脚本强制 `warmup_runs >= 0`、`measurement_runs >= 1`（违反抛 `ValueError`）。
- **warmup 失败即停**：warmup 失败记录 `BENCH_CASE_STOP_AFTER_WARMUP_FAILURE`，该 bench case 立即停止、不进入 measurement；warmup 不参与聚合。
- **有效性能行**：只有 `bench_status=SUCCESS` 的行是有效结果；失败行吞吐/延迟为 `NA`，不得把 `0` 当性能。SUCCESS 判定至少需要 summary CSV 一行 `bench_status=SUCCESS` 的聚合数据，header-only CSV 不判成功（`NO_VALID_RESULT_ROWS`）。
- **聚合规则**：聚合只统计 `run_role=measurement` 且 `bench_status=SUCCESS` 的行；均值跳过 NA/空值，无有效值输出 `NA`。某组没有任何成功 measurement 行时，聚合行写 `bench_status=NO_QUALIFIED_MEASUREMENTS`、`error_reason=no_successful_measurement_runs`。
- **资格门槛**：参与场景推荐的行必须同时满足 `bench_status == SUCCESS` 且 `request_success_rate >= min_success_rate`；`min_success_rate` 是输入参数（默认示例 0.60），报告"推荐条件"必须按其回显值渲染，硬编码 0.60 残留判 `THRESHOLD_TEXT_MISMATCH`（重渲染复检，持续不一致升级 `NEEDS_AGENT`）。不合格行分别按 `bench_status != SUCCESS` 与 `rate < 阈值` 计入 excluded，仍计入场景覆盖统计。

**反例**：只看 header 或只看 `status=SUCCESS` 的轮询状态就把空结果当有效性能；把失败行指标写成 `0`；把 warmup 延迟混入均值；某组只有失败 measurement 却仍输出推荐组合。

## 七场景主指标与禁止跨场景择优

| 场景 | 主指标 | 方向 |
| --- | --- | --- |
| 短问答低并发 | `mean_ttft_ms` | 越小越好 |
| 短问答高并发 | `request_throughput` | 越大越好 |
| 长上下文读取 | `mean_ttft_ms` | 越小越好 |
| 长输出生成 | `output_token_throughput` | 越大越好 |
| 长上下文长输出 | `total_token_throughput` | 越大越好 |
| 混合高并发 | `request_throughput` | 越大越好 |
| 均衡服务 | `total_token_throughput` | 越大越好 |

- 场景由 `input_length`、`output_length`、`max_concurrency` 划分；**禁止跨场景直接挑一个全局最优组合作为推荐**，每场景只在自己主指标上择优。推荐组合必须来自合格行（见上节）。
- 摘要 JSON 必备结构：`status`、`min_success_rate`（实参回显）、`qualified_row_count`、`excluded`、`scenario_coverage`、`scenario_recommendations[]`、`artifacts`。摘要 JSON 是报告填写唯一数据来源，不要重新拉远端大日志或把完整 CSV 贴进对话。
- **复用新鲜度**：已存在 `benchmark-summary.json`/`benchmark-summary.md` 时先比对 mtime（summary 不得早于两份 CSV）与内容指纹（CSV 行数/哈希），任一不满足即判陈旧并重新生成；仅验存在性不够，旧 summary 会与重生成的 CSV 脱钩。
- **模板复检**：模板占位符统一 `<UPPER_SNAKE>`；写后按 `<[A-Z][A-Z0-9_]*>` 匹配未填占位符，禁止按字面 `<PLACEHOLDER>` 匹配（该写法会恒空过）；残留判 `PLACEHOLDER_RESIDUE`，不得标 SUCCESS。

**反例**：用短问答低并发的 TTFT 冠军直接推荐给长输出生成场景；把 min_success_rate 写死为 0.60 而实际传入其他阈值；复用未做 mtime/哈希核对的旧摘要。

## 报告结构对账与 PARTIAL 语义

- **真值来源**：`sglang.bench_serving` 每个完成负载点输出一个 `============ Serving Benchmark Result ============` 块。由 Agent 读取本次远端 `bench.log` 统计完整结果块数，作为 `--remote-blocks` JSON 传入（如 `{"cand-00":9}`）；文件缺失或无结果块时记 `0`，不得用驱动脚本的场景开始标记充数。
- **对账规则**（`verify_report.py --mode inner`）：
  - 报告中出现的配置编号必须属于 `result.json` 的 `candidate_id`（默认 `cand-00`）；出现未运行的候选为幽灵候选 → FAIL。
  - `result.json` 的 `output.scenarios` 数必须等于远端结果块数；`--remote-blocks` 缺项（缺真值）或值为 0（空日志）→ FAIL。
  - 固定场景矩阵期望 `3 × batch-count` 个负载点；块数少于期望时返回 PARTIAL。
- **退出码**：`0`=PASS（结构自洽、负载点完成）；`2`=FAIL（未知配置、缺真值、空日志、行块不符）；`3`=PARTIAL（矩阵未跑满，保留已测与未测项并标明部分完成，不得报全部成功）；`1`=ERROR（用法/读取错误）。
- **边界**：脚本只检查结构；每个指标仍须逐项对照原始日志，不能从脚本 PASS 推断数值或质量目标已通过。

**反例**：把日志中驱动脚本打印的 `=== scenario start ===` 当结果块；报告里写入从未运行的候选；只看到脚本退出 0 就宣称吞吐/延迟达标。

## 结果比较固定维度与方向口径

- **输入约束**：请求顶层必须提供非空 `results`、`metrics` 与非空 `varying_dimensions`（缺一或 `varying_dimensions` 为空即顶层校验失败，不能省略该显式维度清单）；`run_id` 唯一，至少 2 个通过 `filters` 的 run，否则 `INSUFFICIENT_RESULTS`；缺指标或配置错误抛 `RESULT_INVALID`。
- **固定维度**：`mode`、`tool_version`、`model_identity`、`dataset_identity`、`sample_count`，以及在两个 run 的 `configuration` 键并集中出现的每个 `configuration.<k>`。只有显式列在 `varying_dimensions` 的维度允许不同；其余不同记入 `fixed_dimension_mismatches`，该 pair `comparable=false`。任一 run `completeness != complete` 也记不可比。
- **指标比较**：每个请求指标必须同时出现在两 run，且 `unit`、`direction` 与请求 spec 一致，否则写 gap `METRIC_MISSING_OR_UNIT_DIRECTION_MISMATCH` 且 pair 不可比。可比时：
  - `difference = candidate - baseline`；
  - `ratio = candidate / baseline`，但 `baseline == 0` 时 `ratio = null` 并记 gap `ZERO_DENOMINATOR`；
  - `improvement = difference × (direction == "higher" ? 1 : -1)`；`direction == "neutral"` 不计算 improvement（null）。
- **输出证据**：写 `comparison-<digest前缀>.json`，包含 runs（run_id/config_digest）、filters、excluded、varying_dimensions、pairs、gaps、raw_refs 与整体 comparable。

**反例**：把不同 `sample_count` 或不同 `tool_version` 的两个 run 直接比吞吐；单位从 tok/s 与 req/s 混用；baseline 为 0 时用 `inf` 或报错替代 null。

## ONNX 基准预热、同步与部分样本

- **输入校验**：`inputs` 必须是非空命名对象（名称为非空字符串），否则返回 `FAILED` 错误码 `INPUT_MISMATCH`；`warmup_runs >= 0`、`runs > 0`、`batch_size > 0` 且均为非 bool 整数，否则返回 `FAILED` 错误码 `INVALID_ITERATIONS`；`sync_policy` 仅 `none` 或 `before-after`（默认 `none`），其他值以及 `before-after` 缺少显式 synchronizer 均返回 `INVALID_INPUT`。
- **预热**：warmup 使用与测量相同的命名输入和同步策略，但绝不进入 `samples_ms` 或样本计数。
- **同步**：异步加速器需要 `before-after` 与显式 synchronizer；缺 synchronizer 属于输入错误（`INVALID_INPUT`），不得据此发布未同步计时。`none` 仅在主机返回已准确包围运行时完成工作时有效。
- **Provider 证据**：`requested`、`available`、`selected` 三份独立；每个请求的 provider 必须同时可用且被选中；不得把 CPU 回退标为加速器性能。provider 不可用返回 `PROVIDER_UNAVAILABLE`。
- **失败行为与公式**：只有全部测量轮成功才生成 `PASS` 摘要；失败时保留已有 `partial samples`（`samples_ms`、`sample_count`）和失败阶段（warmup/measured_run），但 `latency_ms`/`throughput_per_second` 为 null（结果 `FAILED`）。成功时：
  - 分位数用排序样本线性插值：`position=(n-1)*fraction`，单样本直接返回该值；
  - 延迟输出 `min/max/mean/median/p90/p95`；
  - `throughput_per_second = batch_size * 1000.0 / mean_ms`（`mean_ms > 0` 否则 null）；
  - 吞吐不采用仓库报告值，也不估算。

**反例**：异步设备上用 `none` 计时；把失败运行的部分样本均值当有效性能；把 CPUExecutionProvider 结果写成加速器性能。

## 回归报告隔离与 report.csv 权威

- **适用**：`perf` 或 `perf+infer` 模式生成本次运行的历史基线回退报告；`dry-run`/`infer` 不适用；`bench_tasks_result` 是必填输入，缺失 → FAIL（保留 benchmark 日志）。
- **先隔离本次 run**：`RESULT_ROOT` 常保留多个历史 `<YYYYMMDD_HHMM>` 目录；先按 `remote_run_dir` 定位本次 run（无法定位 → `NEEDS_AGENT`），创建隔离根目录 `PARSE_ROOT`，使其下只存在一个 `YYYYMMDD_HHMM` 子目录（符号链接或 `cp -a`）。源文档示例会先用 `rm -rf` 清理预先取名的 `PARSE_ROOT`，但 `rm -rf` 具破坏性（变量为空或路径写错会删除非目标目录），本卡不建议直接照抄；可用唯一后缀目录或先人工确认目录确属本次临时产物。隔离执行形态如下：
  ```bash
  RUN_NAME=$(basename "<REMOTE_RUN_DIR>")
  PARSE_ROOT="<REMOTE_WORK_DIR>/parse_report_input_<RUN_NAME>_<unique>"
  mkdir -p "$PARSE_ROOT"
  ln -s "<REMOTE_RUN_DIR>" "$PARSE_ROOT/$RUN_NAME" || cp -a "<REMOTE_RUN_DIR>" "$PARSE_ROOT/$RUN_NAME"
  python3 parse_all_tasks.py --res-dir "$PARSE_ROOT" --device-type <DEVICE_TYPE> --threshold <THRESHOLD>
  ```
- **权威与禁止替代**：必须调用原脚本 `parse_all_tasks.py` 生成 `report.csv`；禁止直接对含多历史 run 的 `ACTIVE_RESULT_ROOT` 调用，也**不得**用"多历史目录导致脚本失败，所以手动分析 summary.csv"作为结论；手动读 `summary.csv` 只能用于证据分析取证，不能代替历史基线回退判定。
- **产物整理**：脚本写入隔离链接目标时 `report_csv=<remote_run_dir>/report.csv`；写入拷贝时须把 `$PARSE_ROOT/$RUN_NAME/report.csv` 复制/回写到 `<remote_run_dir>/report.csv` 并记录来源。stdout/stderr 保存到 `logs/parse-report.log`（含 `Execute succefully: pass | run success | total` 与未通过任务表格）。
- **外部 MySQL 基线**：需确认受控补丁已修补 `parse_all_tasks.py` 的 `REMOTE_DB_URL`，否则脚本使用源码硬编码历史 DB。

**反例**：直接对多历史 run 根目录跑脚本得到混杂报告；脚本失败后手写 summary.csv 结论；只记录链接目标 report.csv 却未回写拷贝目录结果。

## 批量测试证据分级与字段口径

- **证据分级**（缺失含义：blocking 无法形成核心结论，degrading 降低参考价值并记数据缺口）：
  | 模式 | 证据 | 缺失级别 |
  | --- | --- | --- |
  | infer/perf+infer | `inference_results.csv` | blocking |
  | infer/perf+infer | VQA Sample 日志（`*_text_only_inference.log`、`*_single_image_inference.log`） | degrading |
  | perf/perf+infer | `bench_tasks_result.csv` | blocking |
  | perf/perf+infer | `summary.csv` / `*__summary.csv` | blocking |
  | perf/perf+infer | `report.csv` | degrading |
  | perf/perf+infer | `parse-report.log` / `*parse*report*.log` | degrading |
- **本地分析前提**：`analyze_batched_test_evidence.py` 只分析本地文件，执行前必须把远端证据回收到本地 `evidence_dir`；`evidence_dir` 不存在时返回 `return_code=FAIL`、`report_ready=false`、`manual_fallback_suggested=true` 且脚本退出码为 2。
- **Infer 口径**：`inference_results.csv` 字段 `Model/Correct Ratio/Stage/Reason/Model Path`；`runtime_pass = (Stage == "NORMAL_END") and (Reason 为空)`；`Correct Ratio` 统计平均/最低/最高；VQA Sample 全量保留（不得抽样或只取前 N 条），按模型名或归一化模型名归属，未归属样本单独列出；`keyword_hit` 仅在提供 case YAML 匹配时为 true/false，否则 unknown；`--require-keyword-cases` 时缺必要 case 文件记 `missing_required_keyword_case_files`。
- **Perf 口径**：`runtime_total/runtime_success/runtime_fail`；`regression_pass` 按 `report.csv` 的 `note == "pass"` 计数；`parallel_config` 从 `task_name` 或路径的 `_tpN_ppN_dpN` 归一为 `tpNdpNppN`（如 `tp4dp4pp4`）；每任务 metrics 统计 count/min/max/avg。
- **手动回退**：脚本因格式/编码失败进入手动提取模式时写 `manual_fallback_reason`，整体结论通常不高于 `WARN`；不得只保留部分 VQA 明细。
- **启动与产物**：`batched-test-launch` 在远端工作目录写 `launch.command.txt`、`launch.status.json`、`launch.stdout.log`、`launch.stderr.log`、`launch.exitcode`，结果目录为 `<result_root>/<YYYYMMDD_HHMM>`；`docker exec -d` rc=0 不代表服务正常；`batched-test-dry-run` 选中数为 0 → `NEEDS_USER`（`ZERO_SELECTED`），命令成功但无法解析选中数写 `unknown` 并保留完整日志（`UNPARSEABLE_COUNT` 不是失败）；无 ML 栈宿主避免 host 模式：实测 `collect_env.py` 硬依赖 torch，无 torch 宿主记录阶段崩溃 `UnboundLocalError: version_str`，应选 container 模式。

**反例**：把 `Stage != NORMAL_END` 但 `Correct Ratio` 有值的行算作运行通过；没有 case YAML 却把 keyword_hit 写成 false；脚本失败后只收集前若干条 VQA 样本并给 PASS。

## ModelZoo 对账、规范化与完整性语义

- **输入与流程**：读取本次 `run-plan.json` 与对应任务日志目录（`luwu_queue` 由 oneclick 执行，本流程只读产物、不追加压测）。优先在代码机运行 `summarize_modelzoo.py --plan <run-plan> --log-dir <log-dir> --terminal`；脚本退出 0 仅代表报告生成成功，**不能解释为 workload PASS**，必须读取 JSON 的 `workload_status`。
- **匹配清单**：以准备时 `expected_cases` 为完整清单，按模型目录、task、server ID、benchmark、输入输出长度、请求数、并发逐案匹配；只扫描本次 log 目录，不取 `LOG_ROOT` 中"最新"文件；平台终态由 allocator 确认，查询异常不等于终态。
- **状态语义**：整体 `workload_status` 枚举 `PASS/PARTIAL/FAILED/INCONCLUSIVE`；case 行状态 `NOT_RUN/PASS/FAILED/INCONCLUSIVE`。random 用例 PASS 必须同时满足：client `status=pass`、请求全部完成、`Output token throughput`/`Mean TTFT`/`Mean TPOT` 有效；任一不满足按失败原因区分 FAILED/NOT_RUN/INCONCLUSIVE。
- **指标与单位**：throughput 列使用 `Output token throughput (tok/s)`，不得误用 `Total token throughput`；`Mean TTFT` 单位 ms，`Mean TPOT` 单位 ms/token；P95/P99 仅附表保留，缺失尾延迟或 max 不推算；`CEval/MMLU` 保持原始 `Accuracy` 单位，不擅自 ×100、不设精度阈值。
- **反例/歧义**：CSV 占位行不是有效结果；失败指标为 `null`，表格显示 `—`，不填 0；同一 case 出现多份结果视为歧义 → `INCONCLUSIVE`，不挑最新、不平均；计划外客户端或 CSV 记录记入 `anomalies`，整体不能 PASS；平台结束、退出码 0、报告成功都不能单独证明 workload PASS；旧版 CSV 字段或进度结构变化时脚本停止或标 `INCONCLUSIVE`，不得为凑 PASS 填补指标。
- **证据与完整性**：`normalize` 把未知字段放入 `raw_fields`，不得由原始字段派生 keyword 命中、样本摘要或 verdict，性能行不得用 mean/min/max 聚合替代；每条记录包含源文件路径、CSV 行号与内容 sha256；`ModelZooEvidenceCompleteness` 的 `COMPLETE`/`INCOMPLETE`/`EXCLUDED` 均是执行成功的业务状态并返回 CLI 0，不等同命令失败、Runner 失败或 benchmark 失败；该能力只看证据完整性，不读 master exit code、不分析日志、不生成 benchmark verdict。

## 统一报告 verdict 与禁止以路径替代数据

- **verdict 四态**：`PASS`（请求运行完成且无运行失败；如请求回退分析也未发现回退）；`WARN`（运行完成但有非阻断问题，如可选报告缺失、上传失败、产物不完整或性能告警）；`FAIL`（benchmark/推理运行失败、关键任务失败或回退报告发现性能退化）；`BLOCKED`（预检查或必填输入阻止执行）。`dry-run` 在模型选择成功且至少选中 1 个模型时可判 `PASS`。
- **禁止路径替代数据**：报告不得用"见 report.csv/详见附件/见日志/see attachment"等路径或附件提示替代必填数据；证据路径列必须与具体指标值同时出现；指标缺失写 `not_available` 或 `缺失` 并作为 WARN 数据缺口，不补造。
- **缺口分级**：`blocking_missing_evidence` 非空时报告须逐条解释影响，结论通常不得高于 `WARN`；`degrading_missing_evidence` 非空时说明降级字段与仍可靠结论；`duplicate_candidates` 非空提示可能混入历史 run；已执行 infer/perf 但 `evidence-analysis.result.json` 缺失 → WARN 语句"测试结果取证未执行或结果缺失…"；必读资源未确认读取不得生成 PASS。
- **Perf 必填 16 列**：`parallel_config`、`max_concurrency`、`num_prompts`、`random_input_len`、`random_output_len`、`dataset_name`、`request_throughput`、`output_throughput`、`total_token_throughput`、`mean_ttft_ms`、`p99_ttft_ms`、`mean_tpot_ms`、`p99_tpot_ms`、`mean_itl_ms`、`p99_itl_ms`、`duration`。Infer 必填每模型 Correct Ratio（平均/最低/最高）、Stage、Reason、VQA Sample 明细数；`perf+infer` 需保留 infer 结论、VQA 明细、Perf 状态、回退状态、关键性能指标与数据缺口同视图矩阵。
- **预检自检**：`.workflow_env` 与 `.workflow_state.json` 存在且可读（否则 `STATE_UNREADABLE` ERROR）；每个已执行步骤有 `<step>.result.json`；存在 `launch.py` 日志；perf/perf+infer 必须有 `bench_tasks_result.csv` 与 `report.csv`（缺失记录回退分析未完成，不得声称"所有配置均通过回退分析"）；infer/perf+infer 必须有 `inference_results.csv`；本地 `artifacts/test-evidence/` 应有回收日志/CSV/parse 日志或诊断摘录；自检返回码 SUCCESS（recommended_verdict 可 PASS/WARN）、WARN（存在缺失产物但可生成报告）、ERROR（状态文件不可读）。
- **量化报告终态**：`FAILED`=量化必需步骤失败且没有有效 W8A8 产物；`SKIPPED`=输入已是可用 W8A8，量化按合同跳过（必须说明后续测试状态）；`SUCCESS`=有效 W8A8 产物存在且所有被要求执行的加载、sanity、benchmark 均通过；`PARTIAL`=W8A8 产物有效但加载/sanity/benchmark 任一失败、未完成或缺证据。报告必须区分格式转换、量化、加载、固定问答、轻量性能与清理；固定问答不是完整精度评测，单配置 benchmark 不是完整性能矩阵；密码、token、私有 registry 凭据与未授权内网信息必须脱敏。

**反例**：报告表格只写"见 report.csv"；把 blocking 缺口仍判 PASS；把 `SKIPPED` 量化写成测试通过；把固定问答通过写成完整精度达标。

## 证据与适用范围

- 本卡全部规则来自本地只读工作区 `metax_agent4kernel_all-master` 的内部 workflow 规范与脚本；`sources/evidence/agent4kernel-serve/manifest.tsv` 记录相对路径、原字节 SHA-256 与行数，不复制原文源码或大表。
- 内容按实际类别区分：`bench-sweep-run.md`、`benchmark-summary.md`、`REPORT_VERIFICATION.md`、`measurement-policy.md`、ModelZoo/unified-report 文档等为内部规范（`kind: doc`）；`verify_report.py`、`benchmark-result-compare/scripts/run.py`、`benchmark.py`、`analyze_batched_test_evidence.py` 为脚本实现事实（`kind: code`）。它们不是 vLLM/SGLang 上游标准，也不声明在 MetaX 或任何硬件上的实测性能。
- 这些规则是特定内部流水线的口径与字段约定；复用时应按自身流水线重映射字段名、脚本路径与退出码，不要把内部 24/21 列 CSV、`modelzoo`、`batched_test` 字段直接当作跨工具通用标准。
- 指标定义（TTFT/ITL/TPOT/吞吐/有效吞吐）见 [端到端指标](../concepts/observability/end-to-end-metrics.md)，负载切分见[负载维度](../concepts/observability/workload-dimensions.md)；需要选命令/参数网格时跳转到[压测命令与参数预设](serving-benchmark-commands-and-params.md)，需要受控执行（双 JSON、首组门禁、重试核查）时跳转到[参数扫描受控执行](benchmark-sweep-operations.md)，需要判断服务何时真正 ready 时跳转到[服务就绪与健康](serving-readiness-and-health.md)。
- 未运行上述脚本或流水线做端到端复现；仅对照固定行段静态整理。
