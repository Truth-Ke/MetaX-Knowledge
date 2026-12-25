---
type: Guide
title: 服务基准压测方法学：warmup/measurement、资格过滤、场景主指标与结果比较
description: 整理 SGLang/vLLM serving benchmark 的测量与判定口径：默认 1 次 warmup + 3 次 measurement（warmup 不入聚合、失败即停该 case）；仅 bench_status=SUCCESS 的 measurement 行参与聚合；资格门槛 request_success_rate>=min_success_rate（默认 0.60）；7 场景固定主指标且禁止跨场景全局最优；结果比较固定维度、单位/方向一致、零分母 null+gap；ONNX 预热/同步/partial samples 与吞吐公式。来源为本地内部规范/脚本清单。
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
- 场景主指标
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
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
  note: 默认每 bench case 1 次 warmup + 3 次 measurement（progress CSV 每组 4 行）；脚本强制 warmup_runs>=0、measurement_runs>=1；warmup 失败 BENCH_CASE_STOP_AFTER_WARMUP_FAILURE 立即停止该 case，warmup 不入聚合；聚合仅计 run_role=measurement 且 bench_status=SUCCESS 的行；无成功 measurement 行时聚合行 NO_QUALIFIED_MEASUREMENTS/error_reason=no_successful_measurement_runs/均值 NA；失败行指标 NA，不得把 0 当性能；header-only CSV 不判成功；资格=SUCCESS 且 request_success_rate>=min_success_rate（默认 0.60 为输入参数，按实际传入值判定）。均为内部规范，不是通用 benchmark 标准。
- id: scenario-metrics
  kind: doc
  section: 七场景主指标与禁止跨场景择优
  scope:
    platforms: any
  evidence:
  - summary-scenarios
  locator: metax_atomic_skills/skills/benchmark-summary-build/references/benchmark-summary.md#L62-L96
  note: 按 input_length/output_length/max_concurrency 分 7 场景并各固定主指标：短问答低并发 mean_ttft_ms 越小越好；短问答高并发 request_throughput 越大越好；长上下文读取 mean_ttft_ms 越小越好；长输出生成 output_token_throughput 越大越好；长上下文长输出 total_token_throughput 越大越好；混合高并发 request_throughput 越大越好；均衡服务 total_token_throughput 越大越好。禁止跨场景挑一个全局最优组合；失败行仍计入场景覆盖统计但不得作为推荐。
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
- id: scope-boundary
  kind: doc
  section: 证据与适用范围
  scope:
    platforms: any
  evidence:
  - manifest-obs
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 来源为本地只读工作区 metax_agent4kernel_all-master 的内部规范/脚本；只保存相对路径、SHA256、行数与行段，不复制源码或大表；规则不是 vLLM/SGLang 上游标准或硬件实测，跨工具/流水线复用须重映射字段；所有脚本结论均须在目标环境复跑确认。指标定义（TTFT/TPOT/ITL/吞吐）见 inference/shared/concepts/observability/end-to-end-metrics，负载切分见 workload-dimensions，不在此重复。
---
## 结论速览

- **先过资格再谈性能**：每 case 默认 1 warmup + 3 measurement，只有 `bench_status=SUCCESS` 且 `request_success_rate >= min_success_rate` 的 measurement 行进入聚合；warmup、失败行与 NA 不能当性能，header-only CSV 不算成功。
- **只比自己场景的主指标**：7 个场景各有一个固定主指标，禁止跨场景挑“全局最优”。
- **比较与测量各有关键前置**：结果比较必须显式提供非空 `varying_dimensions`，固定维度、单位和方向不一致都不可比；ONNX 基准的 `inputs` 错误码是 `INPUT_MISMATCH`，轮次/批量错误码才是 `INVALID_ITERATIONS`。

## 测量轮次与资格过滤

- **每 case 轮次**：默认 `--warmup-runs 1 --measurement-runs 3`，依次执行 1 次 warmup（`run_role=warmup, run_index=1`）与 3 次 measurement（`run_role=measurement, run_index=1..3`），progress CSV 每组 4 行。脚本强制 `warmup_runs >= 0`、`measurement_runs >= 1`（违反抛 `ValueError`）。
- **warmup 失败即停**：warmup 失败记录 `BENCH_CASE_STOP_AFTER_WARMUP_FAILURE`，该 bench case 立即停止、不进入 measurement；warmup 不参与聚合。
- **有效性能行**：只有 `bench_status=SUCCESS` 的行是有效结果；失败行吞吐/延迟为 `NA`，不得把 `0` 当性能。SUCCESS 判定至少需要 summary CSV 一行 `bench_status=SUCCESS` 的聚合数据，header-only CSV 不判成功（`NO_VALID_RESULT_ROWS`）。
- **聚合规则**：聚合只统计 `run_role=measurement` 且 `bench_status=SUCCESS` 的行；均值跳过 NA/空值，无有效值输出 `NA`。某组没有任何成功 measurement 行时，聚合行写 `bench_status=NO_QUALIFIED_MEASUREMENTS`、`error_reason=no_successful_measurement_runs`。
- **资格门槛**：参与场景推荐的行必须同时满足 `bench_status == SUCCESS` 且 `request_success_rate >= min_success_rate`；`min_success_rate` 是输入参数（默认示例 0.60），不得硬编码 0.60。不合格行分别按 `bench_status != SUCCESS` 与 `rate < 阈值` 计入 excluded，仍计入场景覆盖统计。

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

**反例**：用短问答低并发的 TTFT 冠军直接推荐给长输出生成场景；把 min_success_rate 写死为 0.60 而实际传入其他阈值。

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

## 证据与适用范围

- 本卡全部规则来自本地只读工作区 `metax_agent4kernel_all-master` 的内部规范与脚本；`sources/evidence/agent4kernel-serve/manifest.tsv` 记录相对路径、原字节 SHA-256 与行数，不复制原文源码或大表。
- 内容按实际类别区分：`bench-sweep-run.md`、`benchmark-summary.md`、`measurement-policy.md` 等为内部规范（`kind: doc`）；`benchmark-result-compare/scripts/run.py`、`benchmark.py` 为脚本实现事实（`kind: code`）。它们不是 vLLM/SGLang 上游标准，也不声明在 MetaX 或任何硬件上的实测性能。
- 这些规则是特定内部流水线的口径与字段约定；复用时应按自身流水线重映射字段名、脚本路径与退出码，不要把内部 24/21 列 CSV 字段直接当作跨工具通用标准。
- 指标定义（TTFT/ITL/TPOT/吞吐/有效吞吐）见 [端到端指标](../concepts/observability/end-to-end-metrics.md)，负载切分见[负载维度](../concepts/observability/workload-dimensions.md)；需要选命令/参数网格时跳转到[压测命令与参数预设](serving-benchmark-commands-and-params.md)，需要扫描压测执行契约（24/21 列 CSV、首组门禁）时跳转到[参数扫描压测执行](benchmark-sweep-operations.md)，需要判断服务何时真正 ready 时跳转到[服务就绪与健康](serving-readiness-and-health.md)。
- 未运行上述脚本或流水线做端到端复现；仅对照固定行段静态整理。
