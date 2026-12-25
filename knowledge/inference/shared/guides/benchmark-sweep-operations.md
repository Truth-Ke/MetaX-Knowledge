---
type: Guide
title: 参数扫描压测执行契约：24/21 列 CSV、warmup/measurement 与首组健康门禁
description: 批量参数扫描压测的数据与门禁契约：progress CSV 24 列与 summary CSV 21 列（run_role/run_index、NA 语义）、每 case 默认 1 warmup + 3 measurement、warmup 失败停止该 case、仅成功 measurement 聚合、无成功行 NO_QUALIFIED_MEASUREMENTS、header-only 不判成功；首组 serve 重试失败全局中止（只收集诊断证据不硬编码根因）、非首组仅记单组失败行、GPU 超限不启动负载。来源为本地内部文档/脚本清单。
tags:
- task.validation
- task.testing
- topic.performance
- topic.model_serving
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-24'
sources:
- key: sweep-skill
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/bench-sweep-run/SKILL.md#L83-L130
- key: sweep-ref-csv
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/bench-sweep-run/references/bench-sweep-run.md#L122-L191
- key: manifest-obs
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
aliases:
- benchmark-sweep-operations
- 参数扫描压测执行
- 24 列 21 列 CSV
- FIRST_SERVE_GATE_FAILED
- 首组健康门禁
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: csv-columns-and-warmup
  kind: doc
  section: 24/21 列 CSV 契约与 warmup/measurement
  scope:
    platforms: any
  evidence:
  - sweep-ref-csv
  locator: metax_atomic_skills/skills/bench-sweep-run/references/bench-sweep-run.md#L122-L148
  note: bench-sweep-progress.csv 逐次明细 24 列：bench_case_id、run_role、run_index、warmup_runs、measurement_runs、model、tp、pp、dp、max_concurrency、num_prompts、bench_status、error_reason、successful_requests、request_success_rate、input_length、output_length、request_throughput、output_token_throughput、total_token_throughput、mean_ttft_ms、mean_tpot_ms、p99_tpot_ms、command；run_role 为 warmup/measurement，run_index 在各自角色内从 1 递增。bench-sweep-summary.csv 聚合 21 列：bench_case_id、model、tp、pp、dp、max_concurrency、num_prompts、input_length、output_length、bench_status、error_reason、measurement_runs、successful_measurement_runs、request_success_rate_avg、request_throughput_avg、output_token_throughput_avg、total_token_throughput_avg、mean_ttft_ms_avg、mean_tpot_ms_avg、p99_tpot_ms_avg、command。本地两份 CSV 每次同步按远端全量镜像重写（w 模式整写并按字段键去重），不手工追加编辑。默认 --warmup-runs 1 --measurement-runs 3：每 case 依次 1 次 warmup + 3 次 measurement，progress CSV 每组 4 行；iter_bench_case_runs 强制 warmup_runs>=0、measurement_runs>=1；warmup 不参与聚合，聚合只计 run_role=measurement 且 bench_status=SUCCESS；warmup 失败 BENCH_CASE_STOP_AFTER_WARMUP_FAILURE 立即停止该 case；无成功 measurement 行 → 聚合行 bench_status=NO_QUALIFIED_MEASUREMENTS、error_reason=no_successful_measurement_runs、均值列 NA；SUCCESS 判定需有效数据行，header-only CSV 不判成功（NO_VALID_RESULT_ROWS）；失败行指标 NA 不得把 0 当性能；聚合均值仅对成功 measurement 行计算（跳过 NA/空值），无有效值输出 NA。
- id: first-serve-gate-and-errors
  kind: doc
  section: 首组健康门禁与错误归因
  scope:
    platforms: any
  evidence:
  - sweep-skill
  - sweep-ref-csv
  locator: metax_atomic_skills/skills/bench-sweep-run/SKILL.md#L83-L116; metax_atomic_skills/skills/bench-sweep-run/references/bench-sweep-run.md#L150-L191
  note: 第一组 serve_params 是全局健康门禁：第一组 vllm serve 在 --max-serve-retries 3 重试后仍无法 ready → 停止整个 benchmark matrix，并记录首组 serve 启动阶段的失败诊断；诊断证据集为进程、端口、/v1/models API、serve 日志 tail、首个真实错误附近片段，脚本只收集证据不硬编码根因分类；归因方向（非穷举）含参数非法、TP/attention heads 不整除、模型/tokenizer/config 问题、显存不足、分布式 worker 初始化失败、量化/LoRA 等特性冲突。非首组 serve 失败仅记单组失败行不触发全局中止；中止后需确认远端无残留 vLLM/worker 进程再启动新矩阵。GPU_OVERCOMMIT（无可用 GPU 或某组 serve 实际用卡数超过 available_card_count）不启动任何负载，需释放/重选后重入。
- id: scope-boundary
  kind: doc
  section: 证据与适用范围
  scope:
    platforms: any
  evidence:
  - manifest-obs
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 来源为本地只读工作区 metax_agent4kernel_all-master 的内部执行规范；manifest.tsv 只记录相对路径、原字节 SHA256 与行数。CSV 列名与字段是内部执行契约而非通用工具标准，跨工具/流水线复用需重映射；与 inference/shared/guides/serving-benchmark-methodology 分两层：本卡聚焦扫描压测的 CSV 行语义与首组健康门禁，方法学卡聚焦测量轮次/资格/场景/结果比较口径。
---
## 结论速览

- **CSV 是唯一结果口径**：progress CSV 记录逐次 warmup/measurement 明细，summary CSV 只聚合成功的 measurement 行；失败行指标为 NA，不得当 0。
- **首组 serve 是全局健康门禁**：第一组 serve 重试后仍无法 ready 会中止整个矩阵，非首组失败只记单组失败行；GPU 超限不启动负载。
- **何时跳转**：测量/对账口径见[压测方法学](serving-benchmark-methodology.md)；命令与参数快照见[压测命令与参数预设](serving-benchmark-commands-and-params.md)；服务就绪判定见[服务就绪判定与健康检查](serving-readiness-and-health.md)。

## 24/21 列 CSV 契约与 warmup/measurement

- **`bench-sweep-progress.csv`（逐次明细，24 列）**：
  `bench_case_id, run_role, run_index, warmup_runs, measurement_runs, model, tp, pp, dp, max_concurrency, num_prompts, bench_status, error_reason, successful_requests, request_success_rate, input_length, output_length, request_throughput, output_token_throughput, total_token_throughput, mean_ttft_ms, mean_tpot_ms, p99_tpot_ms, command`
  `run_role` 为 `warmup` 或 `measurement`；`run_index` 在各自角色内从 1 递增。
- **`bench-sweep-summary.csv`（聚合，21 列）**：
  `bench_case_id, model, tp, pp, dp, max_concurrency, num_prompts, input_length, output_length, bench_status, error_reason, measurement_runs, successful_measurement_runs, request_success_rate_avg, request_throughput_avg, output_token_throughput_avg, total_token_throughput_avg, mean_ttft_ms_avg, mean_tpot_ms_avg, p99_tpot_ms_avg, command`
- **镜像重写**：本地两份 CSV 每次同步按远端全量镜像重写（`write_csv` 以 `w` 模式整写并按字段键去重）；远端 summary.csv 随矩阵推进累积行，本地不手工追加编辑。
- **warmup + measurement 关系**：
  - 默认 `--warmup-runs 1 --measurement-runs 3`：每 bench case 1 次 warmup（`run_role=warmup, run_index=1`）+ 3 次 measurement（`run_index=1..3`），progress CSV 每组 4 行；
  - `iter_bench_case_runs` 强制 `warmup_runs >= 0`（<0 抛 `ValueError`）、`measurement_runs >= 1`（<1 抛 `ValueError`）；
  - warmup 不参与聚合统计；聚合只计 `run_role=measurement` 且 `bench_status=SUCCESS` 的行；
  - warmup 失败 → `BENCH_CASE_STOP_AFTER_WARMUP_FAILURE`：该 bench case 立即停止，不进入 measurement；
  - 某组无成功 measurement 行 → 聚合行 `bench_status=NO_QUALIFIED_MEASUREMENTS`、`error_reason=no_successful_measurement_runs`、均值列 NA。
- **结果判读**：只有 `bench_status=SUCCESS` 的行是有效性能结果；失败行指标为 `NA`，不得把 `0` 当真实性能；SUCCESS 判定需有效数据行（summary CSV 至少一行 `bench_status=SUCCESS` 聚合数据），header-only CSV 不判成功（`NO_VALID_RESULT_ROWS`）；聚合均值仅对成功 measurement 行计算（跳过 NA/空值），无有效值输出 NA。

**反例**：把 warmup 行算进均值或把失败行 0 当吞吐；某组只有失败 measurement 仍写 SUCCESS；手工往本地 CSV 追加行导致与远端镜像不一致；忽略 header 契约。

## 首组健康门禁与错误归因

- **首组健康门禁**：
  - 第一组 `serve_params` 是全局健康门禁：第一组 `vllm serve` 在 `--max-serve-retries 3` 重试后仍无法 ready → 停止整个 benchmark matrix，并记录首组 serve 启动阶段的失败诊断；
  - 诊断证据集：进程、端口、`/v1/models` API、serve 日志 tail、首个真实错误附近片段；脚本只收集证据，**不硬编码根因分类**；
  - 归因方向（供判读，非穷举）：参数非法、TP/attention heads 不整除、模型/tokenizer/config 问题、显存不足、分布式 worker 初始化失败、量化/LoRA 等特性冲突；
  - `FIRST_SERVE_GATE_FAILED`：读证据判读最可能原因，确认 benchmark 已全局中止及原因；确认远端无残留 vLLM/worker 进程前禁止启动新矩阵；
  - 非首组 serve 失败仅记单组失败行，不触发全局中止。
- **GPU 超限**：`GPU_OVERCOMMIT`（无可用 GPU 或某组 serve 实际用卡数超过 `available_card_count`）不启动任何负载，需用户释放/重选后重入。

**反例**：首组 serve 失败仍继续跑完整矩阵；非首组失败就全局中止；把首组门禁失败只归因成“参数问题”而不附诊断证据。

## 证据与适用范围

- 来源为本地只读工作区 `metax_agent4kernel_all-master` 的内部执行规范；`sources/evidence/agent4kernel-serve/manifest.tsv` 只记录相对路径、原字节 SHA-256 与行数，不复制原文源码/大表。
- 类别：`bench-sweep-run/SKILL.md` 与 `references/bench-sweep-run.md` 为内部执行规范（`doc`）；24/21 列 CSV、字段与错误码是内部实现约定，**不是通用工具标准**，跨工具/流水线复用需重映射字段。
- 本卡聚焦扫描压测的 **CSV 行语义与首组健康门禁**；需要判断 warmup/资格过滤/七场景主指标/结果比较时跳转到[压测方法学](serving-benchmark-methodology.md)；需要选压测命令与参数网格时跳转到[压测命令与参数预设](serving-benchmark-commands-and-params.md)；需要确认服务何时真正 ready 时跳转到[服务就绪判定与健康检查](serving-readiness-and-health.md)。
