---
type: Guide
title: AISBench 评测运行与结果契约：版本钉死 runtime_profile、隔离输出与结果完整性校验
description: 依据匹配版本的 AISBench 配置执行一次精度/性能评测或收集已有结果：runtime_profile 冻结且与已安装工具版本相等、evidence_refs 可读、accuracy=all/performance=perf 双模式、运行规格必填项与隔离输出目录、结果身份过滤与完整性校验、PLANNED/SUCCEEDED 不等同精度、collect 不重评测以及错误码边界。
tags:
- task.validation
- task.testing
- task.lookup
- topic.performance
- topic.precision
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-24'
sources:
- key: ais-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/ais-bench-evaluate/SKILL.md#L38-L356
  role: primary
- key: ais-exec-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/ais-bench-evaluate/references/execution.md#L1-L9
  role: constraint
aliases:
- AISBench evaluate
- ais-bench-evaluate
- runtime_profile
- BenchmarkRunSpec
- RESULT_PARTIAL
- benchmark_run
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: profile-doc-contract
  kind: doc
  section: runtime_profile 冻结与版本钉死
  scope:
    platforms: any
  evidence:
  - ais-skill
  - ais-exec-ref
  locator: ais-bench-evaluate/SKILL.md#L38-L356; references/execution.md#L1-L9
  note: runtime_profile 的配置映射、结果 schema、证据引用、命令模板、模式映射与包名字段定义及 PLANNED 语义来自 SKILL 契约与执行参考；已安装工具版本必须等于 profile 的 tool_version，未知或不匹配一律拒绝；mode_mapping 中 accuracy 必须为 all、performance 必须为 perf。
- id: runspec-doc
  kind: doc
  section: 运行规格与隔离输出
  scope:
    platforms: any
  evidence:
  - ais-skill
  - ais-exec-ref
  locator: ais-bench-evaluate/SKILL.md#L38-L356; references/execution.md#L1-L9
  note: operation=accuracy/performance/collect 的必填项、BenchmarkRunSpec 字段与 effects 来自 SKILL schema；run_spec 必须覆盖端点、服务模型标识、模型/数据集身份、数据集路径、样本数、并发与适配器等必填维度且数值为正整数；已有 run 不得重启，应使用 collect 检查其 record；执行时须使用隔离输出目录并显式选择 mode。
- id: collect-doc
  kind: doc
  section: 结果收集、身份过滤与完整性
  scope:
    platforms: any
  evidence:
  - ais-skill
  - ais-exec-ref
  locator: ais-bench-evaluate/SKILL.md#L38-L356; references/execution.md#L1-L9
  note: collect 不重新评测、未知版本拒绝、多结果不猜匹配与 artifact 契约来自文档。按 identity_columns 过滤结果行（配置过严可能把全部行滤掉并误报缺失）；缺失或非数值指标记 METRIC_MISSING/INVALID_VALUE；无结果行记 RESULT_MISSING，多行记 RESULT_MISMATCH；仅 exit_code==0 且无缺失时为 complete，否则 partial；run 未 SUCCEEDED 或存在缺失时结果状态降为 FAILED（RESULT_MISSING/RESULT_PARTIAL）。
- id: scope-and-counterexamples
  kind: doc
  section: 适用范围、反例与未决条件
  scope:
    platforms: any
  evidence:
  - ais-skill
  - ais-exec-ref
  locator: ais-bench-evaluate/SKILL.md#L38-L356; references/execution.md#L1-L9
  note: 授权/重试/凭据与真实执行证据边界来自 skill 尾部与执行参考；无具体阈值或实测数值。反例：不校验已安装包版本或混用 accuracy/performance 模式；把 PLANNED 输出或 status=SUCCEEDED 当精度通过；run 失败或因身份过滤缺指标时仍当完整成功；collect 试图重新评测或改写原失败状态；缺 unit/direction 的指标被静默接受；日志未脱敏。
gaps: []
---
> **直接结论**：`ais-bench-evaluate` 只在 runtime_profile 字段齐全、已安装包版本等于 `tool_version`、`accuracy/performance` 模式映射正确且运行规格满足门禁时执行一次评测或收集已有结果；`PLANNED`/`SUCCEEDED` 等执行状态不等同任务精度。需要选择验证口径（冒烟/6 题/CEval/sanity）时跳转 [accuracy-verification-ladder](accuracy-verification-ladder.md)；需要 ONNX 工件 ABI/数值门禁时跳转 [onnx-output-compare-abi-contract](onnx-output-compare-abi-contract.md)；数值误差原则见 [数值质量](../concepts/quantization/numerical-quality.md)。

## runtime_profile 冻结与版本钉死

`ais-bench-evaluate` 以**匹配版本**的 runtime profile 驱动一次评测或结果收集：单次只完成一个 `operation`（`accuracy` | `performance` | `collect`），需要精度和性能时分别调用两次。（`ais-bench-evaluate/SKILL.md#L38-L356`、`references/execution.md#L1-L9`）

- `evidence_refs` 必须非空且每一项都可读；缺失或不可读 → `UNSUPPORTED_PROFILE`。
- 读取**当前已安装**的包版本：包未安装 → `UNSUPPORTED_PROFILE`；已安装版本与 `tool_version` 不相等 → `UNSUPPORTED_PROFILE`（附 `actual`）。**未知/不匹配版本一律拒绝，不猜测兼容。**
- `mode_mapping.accuracy` 必须为 `"all"`、`mode_mapping.performance` 必须为 `"perf"`，否则 `UNSUPPORTED_PROFILE`（完整精度与性能必须使用各自的 AIS 模式）。
- `config_template` 是 accuracy/performance 操作必需的本地模板引用（`collect` 不生成配置）；`runtime_profile` 定义为“来自真实安装版本的 CLI/配置/结果证据”，只描述字段与枚举，实际校验在运行前执行。
- 输出 `status` 枚举：`PLANNED`、`SUCCEEDED`、`NEEDS_INPUT`、`FAILED`、`RUNNING`；`PLANNED` 不代表执行成功；失败时 `error` 含 `code/message/details`，成功为 `null`；`artifacts[]` 每项含 `domain`、`path`、`sha256`、`bytes ≥ 0`、`role`、`run_id`；**不得伪造缺失的产物路径**。可能出现的 `UNKNOWN` 状态需由消费方兼容（文档-脚本枚举差异）。

## 运行规格与隔离输出

- `run_spec` 必填维度：`run_id`、`config_digest`、`endpoint`、`served_model_id`、`model_identity`、`dataset_identity`、`dataset_path`、`sample_count`、`concurrency`、`adapter`；缺任一 → `INVALID_CONFIG`。
- 负载参数：`concurrency` 与 `sample_count` 必须是正整数；`dataset_path` 必须在当前执行域存在，否则 `INVALID_CONFIG`。
- 不得重启已有 run；已有运行应使用 `collect` 检查其 record。
- 配置模板：`config_mapping` 的值集合必须覆盖 `endpoint`、`served_model_id`、`concurrency`、`dataset_path`、`adapter` 五项，否则 `INVALID_CONFIG`；模板占位符必须全部解析，不得残留未替换字段。
- 写入与 argv：创建 `work_dir/run_id`，渲染配置并创建 `output/` 目录；命令参数必须显式包含 `"--mode"`（不是 `--mode=...` 合并写法）和隔离输出目录 `output/`，否则 `UNSUPPORTED_PROFILE`。
- 执行：返回码 0 → `SUCCEEDED`、`exit_code=0`；非 0 → `FAILED`；超时 → `UNKNOWN` 并写 `error`；合并 stdout/stderr 经脱敏写入 `run.log` 并登记为 artifact，最后写 `run.json` 进入结果收集。

## 结果收集、身份过滤与完整性

**`collect(record, p)`**（`ais-bench-evaluate/SKILL.md#L356-L368`、`references/execution.md#L1-L9`）只读取已有运行与产物，不重新评测：

1. 读取 run manifest 的 `run_spec`；要求 `manifest.profile_id == p.profile_id` 且 `manifest.tool_version == p.tool_version`，否则 `RESULT_MISMATCH`（`Run/profile lineage differs`）；确认配置 artifact 存在可读。
2. 结果定位：结果文件必须在本次 run 的输出目录内；越界或跟随异常路径 → `RESULT_MISMATCH`；每个文件登记为 raw-result artifact。
3. 行读取：按 schema 声明的格式（csv/json）读取；其他格式 → `UNSUPPORTED_PROFILE`。
4. **身份过滤**：对 `identity_columns` 的每个 `列名 → run_spec 点路径`，仅保留值相等的行；**不匹配的行被静默跳过**——若 `identity_columns` 配置过严，可能把全部行滤掉并误报 `RESULT_MISSING`。
5. 指标读取：对 `metrics` 每项，若存在 `mode` 且不等于 operation 则跳过；列缺失或值为 `""`/`None` → 追加 `METRIC_MISSING`；`float()` 失败 → `INVALID_VALUE`；成功则收集 `{name, value, unit, direction}`。
6. 每行结果固定 schema：`schema_version: "2.0"`、`run_id`、`config_digest`、`mode`、`tool_version`、`tool_profile`、`model_identity`、`dataset_identity`、`sample_count`、`configuration`、`metrics`、`raw_refs`、`completeness`（`record.exit_code == 0` 且本次收集无 `missing` 时为 `"complete"`，否则 `"partial"`），并校验单位/方向字段。
7. 行数约束：无任何结果行 → 追加 `RESULT_MISSING`；**多于 1 行 → `RESULT_MISMATCH`**，不得把多行伪装成单次运行。
8. 外层返回：把结果 `status` 置为失败（`record.status != "SUCCEEDED"` 或 `missing` 非空时）：无结果行为 `RESULT_MISSING`，否则 `RESULT_PARTIAL`，message 为 `Formal complete result is not established; inspect original run`。

## 适用范围、反例与未决条件

- **适用**：已有可用模型服务、数据集与匹配版本的 AISBench 安装，需要按冻结 profile 驱动一次精度/性能评测或审计已有运行结果。**不适用**：多配置对比与报告生成（另行处理）、需要自动重试写操作、或在缺少 profile/版本证据时“先跑再说”。
- **授权/重试/凭据边界**：读操作与写操作分别按 operation 授权；不隐式重试写操作，只读轮询有上限，状态不明先查已有运行；凭据仅由运行时环境或受保护配置引用提供，临时代码、运行状态和产物写任务工作区，保存输入、工具调用、结构化结果与实际产物摘要。
- **错误码速查**（SKILL `errors`）：`ARTIFACT_MISMATCH`、`ARTIFACT_MISSING`、`COMMAND_FAILED`、`CONNECTION_MISSING`、`DEPENDENCY_MISSING`、`DIMENSION_MISSING`、`INVALID_CONFIG`、`INVALID_INPUT`、`IO_ERROR`、`RESULT_INCOMPLETE`、`RESULT_INVALID`、`RESULT_MISMATCH`、`RESULT_MISSING`、`TIMEOUT`、`UNSUPPORTED_PROFILE`。
- **反例清单**：
  1. 只检查 profile 字段齐全、不校验已安装包版本与 `tool_version` 相等；或在 `mode_mapping` 中把 accuracy/performance 混用模式。
  2. 模板占位符漏映射或残留未替换标记；把命令写成 `--mode=perf` 而不含独立 `"--mode"` 参数；CLI 未显式包含隔离输出目录。
  3. `run_record.status` 非 `SUCCEEDED` 或有 missing 时仍把结果当完整成功；`PLANNED` 输出被当成执行成功。
  4. `identity_columns` 写错导致所有行被静默跳过、误报缺失；结果文件指向 run 目录外；多个结果文件被当成一次运行。
  5. `collect` 试图重新评测或改写原失败状态；缺 `unit`/`direction` 的指标被静默接受；日志未脱敏。
- **未决条件**：源仓只给出 profile 驱动契约与执行实现（依赖同版本执行 SDK），没有具体 AISBench CLI/config 格式、阈值、耗时或实测结果；AISBench 具体命令随版本变化，应按 profile 驱动而不写死命令示例。
- 相关卡：[accuracy-verification-ladder](accuracy-verification-ladder.md)、[数值质量](../concepts/quantization/numerical-quality.md)、[onnx-output-compare-abi-contract](onnx-output-compare-abi-contract.md)。
