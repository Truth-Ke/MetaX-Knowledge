---
type: Guide
title: 参数扫描压测受控执行：run/poll 双 JSON、24/21 列 CSV、首组健康门禁与四项核查
description: 批量参数扫描压测的可靠执行契约：启动命令本地 timeout 必须 ≥600000ms 以防双状态窗口，启动必须带 --remote；run plan JSON 由启动脚本唯一写入（六必需字段 runner/remote_output_dir/remote_log_file/remote_exit_code_file/remote_summary_csv/remote_aggregate_summary_csv），poll JSON 独立文件禁止覆盖 run plan；--once 幂等快照轮询全量镜像重写详细 24 列 progress CSV 与 21 列聚合 CSV；每 case 默认 1 warmup + 3 measurement 共 4 行，仅成功 measurement 聚合，warmup 失败停 case，无成功行 NO_QUALIFIED_MEASUREMENTS；首组 serve 重试失败全局中止（FIRST_SERVE_GATE_FAILED，stage=first_serve_startup 只收证据），非首组仅记失败行；状态判定 exitcode→FATAL_PATTERNS→ERROR，退出码 0=SUCCESS/RUNNING、1=ERROR/TIMEOUT；重试前四项核查与检查点远端四类产物复验。来源为本地内部 workflow 文档/脚本清单。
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
- key: sweep-skill
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/bench-sweep-run/SKILL.md#L83-L130
- key: sweep-ref-start
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/bench-sweep-run/references/bench-sweep-run.md#L18-L110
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
- run plan JSON poll JSON
- 600000ms timeout
- 24 列 21 列 CSV
- FIRST_SERVE_GATE_FAILED
- 重试前四项核查
- 首组健康门禁
platforms:
- unknown
claims:
- id: launch-timeout-and-json
  kind: doc
  section: 启动超时、run/poll 双 JSON 与退出码
  scope:
    platforms: any
  evidence:
  - sweep-skill
  - sweep-ref-start
  locator: metax_atomic_skills/skills/bench-sweep-run/SKILL.md#L83-L130; metax_atomic_skills/skills/bench-sweep-run/references/bench-sweep-run.md#L16-L69
  note: 本地模式已移除，启动命令必须带 --remote（缺失 ValueError→ERROR）。本地 shell/tool timeout 必须显式 >=600000ms，禁用默认 120000ms（120s 可能在启动临界区中断，造成本地 result JSON 未写入但远端任务已启动的双状态窗口）；timeout 后不得立即重跑，先完成四项核查。启动退出码：result JSON status WAITING_ASYNC/DRY_RUN→进程退出码 0（仅表示远端 runner 已后台执行并写入 run plan JSON）；NEEDS_USER→2（GPU 超限/无可用 GPU，未启动负载）；其他 ERROR/异常→1（启动立即失败，不得置 WAITING_ASYNC，先读 result JSON 与日志摘要）。run plan JSON 路径 $LOCAL_OUTPUT_ROOT/step-results/vllm-auto-serving-benchmark/05-bench-sweep-run.result.json，由启动脚本唯一写入，轮询只读禁覆盖；检查点复用要求六字段齐：runner、remote_output_dir、remote_log_file、remote_exit_code_file、remote_summary_csv、remote_aggregate_summary_csv；启动成功回传远端产物与本地 CSV 路径，完整日志与 CSV 全文禁入 env。GPU_OVERCOMMIT（无可用 GPU 或某组 serve 实际用卡数超过 available_card_count）不启动任何负载并由用户释放/重选；INVALID_PLAN_INPUT 为 FATAL 不重试。
- id: poll-snapshot-and-status
  kind: doc
  section: 快照轮询、状态判定顺序与退出码
  scope:
    platforms: any
  evidence:
  - sweep-skill
  - sweep-ref-start
  locator: metax_atomic_skills/skills/bench-sweep-run/SKILL.md#L96-L115; metax_atomic_skills/skills/bench-sweep-run/references/bench-sweep-run.md#L71-L120
  note: 轮询必须 --once（读一次远端状态、全量镜像重写本地 CSV、写 poll JSON、打印短摘要后立即退出），禁止一个 shell 进程内持续轮询；--interval-seconds 900 在 --once 下只打印 next_poll_seconds=900 提醒，脚本不 sleep；本地 timeout 覆盖一次远端拉取即可（建议 120000–300000ms）。poll 结果写独立文件 05-bench-sweep-poll.result.json，严禁把 poll --result-json 指向 05-bench-sweep-run.result.json（一旦覆盖 run plan，后续只能同步 progress CSV 无法同步 summary CSV；补救是后续 poll 显式传 --remote-output-dir/--remote-aggregate-csv/--remote-log-file/--remote-exit-code-file 不依赖 run plan 推断）。状态判定顺序：默认 RUNNING；远端 status JSON 的 status 覆盖之；exitcode 文件已有内容时末行 0→SUCCESS、非 0→ERROR（优先级最高）；否则日志命中 FATAL_PATTERNS→ERROR；快照过程任何异常→status=ERROR 附 error 字段（写 poll JSON 后退出）。轮询退出码：SUCCESS/RUNNING→0；ERROR/TIMEOUT→1；TIMEOUT 仅出现在连续轮询模式（非 --once 且设 deadline），--once 快照状态只有 RUNNING/SUCCESS/ERROR。快照同步失败（poll status=ERROR）可直接幂等重试同一 --once 命令，不碰 run plan JSON。
- id: csv-columns-and-warmup
  kind: doc
  section: 24/21 列 CSV 契约与 warmup/measurement
  scope:
    platforms: any
  evidence:
  - sweep-ref-csv
  locator: metax_atomic_skills/skills/bench-sweep-run/references/bench-sweep-run.md#L122-L148
  note: bench-sweep-progress.csv 逐次明细 24 列：bench_case_id、run_role、run_index、warmup_runs、measurement_runs、model、tp、pp、dp、max_concurrency、num_prompts、bench_status、error_reason、successful_requests、request_success_rate、input_length、output_length、request_throughput、output_token_throughput、total_token_throughput、mean_ttft_ms、mean_tpot_ms、p99_tpot_ms、command；run_role 为 warmup/measurement，run_index 在各自角色内从 1 递增。bench-sweep-summary.csv 聚合 21 列：bench_case_id、model、tp、pp、dp、max_concurrency、num_prompts、input_length、output_length、bench_status、error_reason、measurement_runs、successful_measurement_runs、request_success_rate_avg、request_throughput_avg、output_token_throughput_avg、total_token_throughput_avg、mean_ttft_ms_avg、mean_tpot_ms_avg、p99_tpot_ms_avg、command。本地两份 CSV 每次快照按远端全量镜像重写（w 模式整写并按字段键去重），不手工追加编辑。默认 --warmup-runs 1 --measurement-runs 3：每 case 依次 1 次 warmup + 3 次 measurement，progress CSV 每组 4 行；iter_bench_case_runs 强制 warmup_runs>=0、measurement_runs>=1；warmup 不参与聚合，聚合只计 run_role=measurement 且 bench_status=SUCCESS；warmup
    失败 BENCH_CASE_STOP_AFTER_WARMUP_FAILURE 立即停止该 case；无成功 measurement 行 → 聚合行 bench_status=NO_QUALIFIED_MEASUREMENTS、error_reason=no_successful_measurement_runs、均值列 NA；SUCCESS 判定需有效数据行，header-only CSV 不判成功（NO_VALID_RESULT_ROWS）；失败行指标 NA 不得把 0 当性能；聚合均值仅对成功 measurement 行计算（跳过 NA/空值），无有效值输出 NA。
- id: first-serve-gate-and-errors
  kind: doc
  section: 首组健康门禁、错误码与重试四项核查
  scope:
    platforms: any
  evidence:
  - sweep-skill
  - sweep-ref-csv
  locator: metax_atomic_skills/skills/bench-sweep-run/SKILL.md#L83-L116; metax_atomic_skills/skills/bench-sweep-run/references/bench-sweep-run.md#L150-L191
  note: 第一组 serve_params 是全局健康门禁：第一组 vllm serve 在 --max-serve-retries 3 重试后仍无法 ready → runner 停止整个 benchmark matrix，status JSON 记 stage=first_serve_startup 与 first_serve_failure 诊断；诊断证据集为进程、端口、/v1/models API、serve 日志 tail、首个真实错误附近片段，脚本只收集证据不硬编码根因分类；归因方向（非穷举）含参数非法、TP/attention heads 不整除、模型/tokenizer/config 问题、显存不足、分布式 worker 初始化失败、量化/LoRA 等特性冲突。非首组 serve 失败仅记单组失败行不触发全局中止；runner 退出前清理本 workflow 相关 vLLM/worker 残留，final_cleanup.cleanup_ok=false 须提醒用户；矩阵内 serve 就绪判定语义消费 vllm_test_serve。重试前四项核查：1) 远端运行目录状态（bench-sweep/ 与 step-results/ 产物是否已在写）；2) runner 进程是否存活；3) 05-bench-sweep-run.exitcode 是否已写；4) 运行日志尾部是否仍在推进；四项确认无运行中 runner 才允许重新提交（快照同步失败例外可直接幂等重试同一 --once）。SKIPPED 检查点复用复验：run plan JSON 存在且六字段齐；本地 progress/summary CSV 存在且 header 符合 24/21 列契约；远端四类产物存在性复验（remote_summary_csv/remote_aggregate_summary_csv/remote_log_file/remote_exit_code_file）；任一失败 → REMOTE_ARTIFACTS_MISSING，不复用旧检查点转完整重新执行。其他错误：SUBMIT_LAUNCH_FAILED（启动立即失败 FAIL 可重试）、LAUNCH_TIMEOUT_WINDOW（受控重试前核查）、REMOTE_BENCH_FAILED（exitcode 非 0/致命特征/容器内
    vllm 不可用/结构无法解析 → NEEDS_AGENT）、ASYNC_JOB_UNRESOLVED（状态不明/卡死/硬超时 NEEDS_AGENT）、POLL_TIMEOUT（连续轮询超 deadline，NEEDS_AGENT）。
- id: scope-boundary
  kind: doc
  section: 证据与适用范围
  scope:
    platforms: any
  evidence:
  - manifest-obs
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 来源为本地只读工作区 metax_agent4kernel_all-master 的内部 workflow 规范；manifest.tsv 只记录相对路径、原字节 SHA256 与行数。CSV 列名/JSON 字段/退出码是内部 workflow 执行契约而非通用工具标准，跨 workflow 复用需重映射；与 inference/shared/guides/serving-benchmark-methodology 分两层：本卡聚焦执行可靠性（超时窗口、双 JSON、状态判定、首组门禁、重试核查），方法学卡聚焦测量轮次/资格/场景/对账口径。
---
## 结论速览

- **启动与轮询是两套产物**：启动脚本唯一写 run plan JSON（含六必需字段）；poll 必须写独立 poll JSON，绝不能覆盖 run plan。启动本地 timeout 至少 600000ms，轮询必须 `--once`。
- **状态判定有固定优先级**：exitcode 末行（0→SUCCESS，非 0→ERROR）优先于日志致命特征；`--once` 只有 RUNNING/SUCCESS/ERROR；首组 serve 重试失败会全局中止矩阵，非首组只记单组失败行。
- **重跑前先核查**：任何重试/重提交前先确认远端无运行中 runner 并核查四项；SKIPPED 复用要复查六字段、24/21 列 header 与远端四类产物，缺一即重跑。
- **何时跳转**：执行完成后的测量/对账口径见[压测方法学](serving-benchmark-methodology.md)；命令与参数快照见[压测命令与参数预设](serving-benchmark-commands-and-params.md)。

## 启动超时、run/poll 双 JSON 与退出码

- **启动命令前提**：本地模式已移除，启动必须带 `--remote`（缺失 `ValueError` → ERROR）。本地 shell/tool timeout 必须显式 **≥ 600000ms**：默认 120000ms 可能在启动临界区中断，造成"本地 result JSON 未写入但远端任务已启动"的双状态窗口；timeout 后不得立即重跑，先完成四项核查。
- **启动退出码**（`run_bench_sweep.py`）：

  | result JSON status | 进程退出码 | 语义 |
  | --- | --- | --- |
  | `WAITING_ASYNC` / `DRY_RUN` | 0 | 提交成功——仅表示远端 runner 已后台执行并写入 run plan JSON |
  | `NEEDS_USER` | 2 | GPU 超限/无可用 GPU，未启动负载 |
  | 其他（ERROR/异常） | 1 | 启动立即失败；不得置 `WAITING_ASYNC`，先读 result JSON 与日志摘要 |

- **run plan JSON**：路径 `$LOCAL_OUTPUT_ROOT/step-results/vllm-auto-serving-benchmark/05-bench-sweep-run.result.json`，由启动脚本**唯一写入**，轮询只读、禁覆盖。必填六字段：`runner`、`remote_output_dir`、`remote_log_file`、`remote_exit_code_file`、`remote_summary_csv`、`remote_aggregate_summary_csv`。启动成功后远端产物与本地 CSV 路径回传编排（如 `REMOTE_RUN_BASE/REMOTE_RUN_ROOT/REMOTE_BENCH_OUTPUT_DIR/REMOTE_BENCH_LOG/REMOTE_BENCH_EXIT_CODE/BENCH_SWEEP_PROGRESS_CSV/BENCH_SWEEP_SUMMARY_CSV`）；**完整日志与 CSV 全文禁入 env**。
- **错误语义**：`GPU_OVERCOMMIT`（无可用 GPU 或某组 serve 实际用卡数超过 `available_card_count`）不启动任何负载，需用户释放/重选后重入（退出码 2）；`INVALID_PLAN_INPUT`（command_plan/serve_params/bench_params 缺失或结构/禁参/运行时路径校验失败）为永久 FATAL，对同一输入重试无意义；`SUBMIT_LAUNCH_FAILED`（启动阶段 runner 立即失败，退出码 1）可重试但重试前做四项核查。

**反例**：用默认 120s timeout 启动矩阵导致双状态窗口后直接重跑（可能双启动）；把启动退出 0 当压测已经成功；检查点复用只检查 run plan 文件存在而不核六字段。

## 快照轮询、状态判定顺序与退出码

- **`--once` 幂等快照**：读一次远端状态、全量镜像重写本地 CSV、写 poll JSON、打印短摘要后立即退出；禁止在一个 shell 进程里持续轮询。`--interval-seconds 900` 在 `--once` 下只打印 `next_poll_seconds=900` 提醒，脚本本身不 sleep；每次轮询是新的短命令，会话中断后从 `WAITING_ASYNC` 续接同一条命令，不重复提交。本地 timeout 覆盖一次远端拉取即可，建议 120000–300000ms；等待节奏由外层（remote_async_job 契约）承担。轮询脚本不用远端 `python3 -c` 内联脚本，通过短命令读远端 summary.csv/aggregate-summary.csv/status JSON/exitcode/日志尾。
- **poll JSON 独立**：写入 `$LOCAL_OUTPUT_ROOT/step-results/vllm-auto-serving-benchmark/05-bench-sweep-poll.result.json`。**严禁**把 poll 的 `--result-json` 指向 `05-bench-sweep-run.result.json`：该文件保存 run plan；一旦被覆盖，后续轮询只能同步 progress CSV、无法同步 summary CSV。补救：后续 poll 显式传 `--remote-output-dir`/`--remote-aggregate-csv`/`--remote-log-file`/`--remote-exit-code-file`，不依赖 run plan 自动推断。
- **状态判定顺序**（`poll_bench_sweep.py`）：
  1. 默认 `RUNNING`；远端 status JSON 的 `status` 字段覆盖之；
  2. `exitcode` 文件已有内容：末行 `0` → `SUCCESS`，非 0 → `ERROR`（**优先级最高**）；
  3. 否则日志命中致命特征（`FATAL_PATTERNS`）→ `ERROR`；
  4. 快照过程任何异常 → `status=ERROR` 附 `error` 字段（写 poll JSON 后退出）。
- **轮询退出码**：`SUCCESS`/`RUNNING` → 0；`ERROR`/`TIMEOUT` → 1。`TIMEOUT` 仅出现在连续轮询模式（非 `--once` 且设置 deadline）；`--once` 快照状态只有 `RUNNING/SUCCESS/ERROR`，不产生 `TIMEOUT`。快照同步失败（poll status=ERROR）是幂等短命令，可直接重试同一 `--once` 命令，不碰 run plan JSON。
- **错误处置**：`REMOTE_BENCH_FAILED`（exitcode 文件非 0、日志致命特征、容器内 vllm 不可用或结果结构无法解析）→ NEEDS_AGENT，读 `last_log_lines` 与远端 status JSON 说明原因；`ASYNC_JOB_UNRESOLVED`（RUNNING+PID 意外消失、job 目录丢失、日志长期不变、超硬超时无终态）→ NEEDS_AGENT，消费 remote_async_job 契约；`POLL_TIMEOUT`（连续轮询超 deadline）→ NEEDS_AGENT；确认无运行 runner 前不重启。

**反例**：把轮询写成常驻循环占一个 SSH 会话；poll 覆盖 run plan JSON 导致后续无法同步 summary CSV；忽略 exitcode 文件而只看日志关键字；`--once` 状态里出现 TIMEOUT 假设。

## 24/21 列 CSV 契约与 warmup/measurement

- **`bench-sweep-progress.csv`（逐次明细，24 列）**：
  `bench_case_id, run_role, run_index, warmup_runs, measurement_runs, model, tp, pp, dp, max_concurrency, num_prompts, bench_status, error_reason, successful_requests, request_success_rate, input_length, output_length, request_throughput, output_token_throughput, total_token_throughput, mean_ttft_ms, mean_tpot_ms, p99_tpot_ms, command`
  `run_role` 为 `warmup` 或 `measurement`；`run_index` 在各自角色内从 1 递增。
- **`bench-sweep-summary.csv`（聚合，21 列）**：
  `bench_case_id, model, tp, pp, dp, max_concurrency, num_prompts, input_length, output_length, bench_status, error_reason, measurement_runs, successful_measurement_runs, request_success_rate_avg, request_throughput_avg, output_token_throughput_avg, total_token_throughput_avg, mean_ttft_ms_avg, mean_tpot_ms_avg, p99_tpot_ms_avg, command`
- **镜像重写**：本地两份 CSV 每次快照按远端全量镜像重写（`write_csv` 以 `w` 模式整写并按字段键去重）；远端 summary.csv 随矩阵推进累积行，本地不手工追加编辑。
- **warmup + measurement 关系**：
  - 默认 `--warmup-runs 1 --measurement-runs 3`：每 bench case 1 次 warmup（`run_role=warmup, run_index=1`）+ 3 次 measurement（`run_index=1..3`），progress CSV 每组 4 行；
  - `iter_bench_case_runs` 强制 `warmup_runs >= 0`（<0 抛 `ValueError`）、`measurement_runs >= 1`（<1 抛 `ValueError`）；
  - warmup 不参与聚合统计；聚合只计 `run_role=measurement` 且 `bench_status=SUCCESS` 的行；
  - warmup 失败 → `BENCH_CASE_STOP_AFTER_WARMUP_FAILURE`：该 bench case 立即停止，不进入 measurement；
  - 某组无成功 measurement 行 → 聚合行 `bench_status=NO_QUALIFIED_MEASUREMENTS`、`error_reason=no_successful_measurement_runs`、均值列 NA。
- **结果判读**：只有 `bench_status=SUCCESS` 的行是有效性能结果；失败行指标为 `NA`，不得把 `0` 当真实性能；SUCCESS 判定需有效数据行（summary CSV 至少一行 `bench_status=SUCCESS` 聚合数据），header-only CSV 不判成功（`NO_VALID_RESULT_ROWS`）；聚合均值仅对成功 measurement 行计算（跳过 NA/空值），无有效值输出 NA。

**反例**：把 warmup 行算进均值或把失败行 0 当吞吐；某组只有失败 measurement 仍写 SUCCESS；手工往本地 CSV 追加行导致与远端镜像不一致；忽略 header 契约复用旧检查点。

## 首组健康门禁、错误码与重试四项核查

- **首组健康门禁**：
  - 第一组 `serve_params` 是全局健康门禁：第一组 `vllm serve` 在 `--max-serve-retries 3` 重试后仍无法 ready → runner 停止整个 benchmark matrix，远端 status JSON 记 `stage=first_serve_startup` 与 `first_serve_failure` 诊断；
  - 诊断证据集：进程、端口、`/v1/models` API、serve 日志 tail、首个真实错误附近片段；脚本只收集证据，**不硬编码根因分类**；
  - 归因方向（供判读，非穷举）：参数非法、TP/attention heads 不整除、模型/tokenizer/config 问题、显存不足、分布式 worker 初始化失败、量化/LoRA 等特性冲突；
  - `FIRST_SERVE_GATE_FAILED` → NEEDS_AGENT：读证据判读最可能原因并归因进 attribution，告知用户"benchmark 已全局中止及原因"；确认远端无运行 runner 前禁止启动新矩阵；`final_cleanup.cleanup_ok=false` 同时提醒残留进程；
  - 非首组 serve 失败仅记单组失败行，不触发全局中止；runner 退出前清理本 workflow 相关 vLLM/worker 残留进程；矩阵内 serve 的 ready 判定语义消费 `vllm_test_serve`。
- **重试前四项核查**：任何重试/重提交前必须依次核查，确认无正在运行的 benchmark：
  1. 远端运行目录状态（`bench-sweep/` 与 `step-results/` 产物是否已在写）；
  2. runner 进程是否存活；
  3. `05-bench-sweep-run.exitcode` 是否已写（矩阵是否已达终态）；
  4. 运行日志尾部是否仍在推进。
  四项确认无运行中 runner 才允许重新提交；例外：快照同步失败（poll status=ERROR）可直接幂等重试同一 `--once` 命令，不碰 run plan JSON。
- **检查点复用复验（SKIPPED 前）**：
  1. run plan JSON 存在且六必需字段齐（`runner/remote_output_dir/remote_log_file/remote_exit_code_file/remote_summary_csv/remote_aggregate_summary_csv`）；
  2. 本地 progress/summary 两份 CSV 存在且 header 符合上述列契约；
  3. 远端四类产物存在性复验（`remote_summary_csv`、`remote_aggregate_summary_csv`、`remote_log_file`、`remote_exit_code_file` 在远端仍存在）。
  任一失败 → 不复用旧检查点，转完整重新执行（`REMOTE_ARTIFACTS_MISSING`）。
- **其他错误码**：`SUBMIT_LAUNCH_FAILED`（FAIL 可重试，重试前四项核查）；`LAUNCH_TIMEOUT_WINDOW`（双状态窗口受控重试，先核查）；`SNAPSHOT_SYNC_FAILED`（FAIL 可重试同一 `--once`）；`REMOTE_BENCH_FAILED`、`ASYNC_JOB_UNRESOLVED`、`POLL_TIMEOUT` 归 NEEDS_AGENT；`NO_VALID_RESULT_ROWS`（快照判 SUCCESS 但 summary 仅 header/无有效数据行）NEEDS_AGENT。错误归档按 attempt 编号保留不覆盖。

**反例**：首组 serve 失败仍继续跑完整矩阵；非首组失败就全局中止；重试前不核查远端 runner 就再提交；把首组门禁失败只归因成"参数问题"而不附诊断证据；检查点 SKIPPED 不复查远端四类产物。

## 证据与适用范围

- 来源为本地只读工作区 `metax_agent4kernel_all-master` 的内部 workflow 规范；`sources/evidence/agent4kernel-serve/manifest.tsv` 只记录相对路径、原字节 SHA-256 与行数，不复制原文源码/大表。
- 类别：`bench-sweep-run/SKILL.md` 与 `references/bench-sweep-run.md` 为内部 workflow 执行规范（`doc`）；24/21 列 CSV、run/poll JSON 字段、错误码与退出码是内部实现约定，**不是通用工具标准**，跨 workflow 复用需重映射字段。
- 本卡聚焦**执行可靠性**（启动超时窗口、双 JSON、快照轮询、首组门禁、重试核查）；需要判断 warmup/资格过滤/七场景主指标/报告对账/结果比较时跳转到[压测方法学](serving-benchmark-methodology.md)；需要选压测命令与参数网格时跳转到[压测命令与参数预设](serving-benchmark-commands-and-params.md)；需要确认服务何时真正 ready 时跳转到[服务就绪判定与健康检查](serving-readiness-and-health.md)。
