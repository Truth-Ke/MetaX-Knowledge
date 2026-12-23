---
type: Guide
title: AISBench 评测运行与结果契约：版本钉死 runtime_profile、模板实例化、隔离输出与结果 schema 校验
description: 依据匹配版本的 AISBench 配置执行一次精度/性能评测或收集已有结果：runtime_profile 八键与 importlib.metadata 版本相等、evidence_refs 可读、accuracy=all/performance=perf 双模式、config_template {{token}} repr 替换与必需映射、argv_template {config_path}/{work_dir}/{mode} 必须含 --mode 与隔离输出目录、run_id 正则与 RUN_EXISTS、结果 glob 相对路径/防 symlink 逃逸、identity_columns 过滤、指标单位方向校验、completeness 与 RESULT_MISSING/RESULT_MISMATCH。
tags:
- task.validation
- task.testing
- task.lookup
- topic.performance
- topic.precision
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: ais-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/ais-bench-evaluate/SKILL.md#L38-L356
  role: primary
- key: ais-run-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/ais-bench-evaluate/scripts/run.py#L9-L82
  role: implementation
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
  note: runtime_profile 的 evidence_refs/config_template/config_mapping/argv_template/mode_mapping/result_schema 定义与 PLANNED 语义来自 SKILL 契约与执行参考。
- id: profile-code-check
  kind: code
  section: runtime_profile 冻结与版本钉死
  scope:
    platforms: any
  evidence:
  - ais-run-script
  locator: ais-bench-evaluate/scripts/run.py#L9-L17
  note: profile_check 的八键齐全、evidence_refs 非空可读、importlib.metadata 版本相等与 mode_mapping all/perf 检查来自脚本。
- id: runspec-doc
  kind: doc
  section: run_spec 与配置模板实例化
  scope:
    platforms: any
  evidence:
  - ais-skill
  locator: ais-bench-evaluate/SKILL.md#L38-L356
  note: operation=accuracy/performance/collect 的必填项、BenchmarkRunSpec 字段与 effects 来自 SKILL schema。
- id: runspec-code
  kind: code
  section: run_spec 与配置模板实例化
  scope:
    platforms: any
  evidence:
  - ais-run-script
  locator: ais-bench-evaluate/scripts/run.py#L50-L77
  note: run_spec 必填/正整数/目录存在、run_id 正则、RUN_EXISTS、{{token}} repr 替换、argv 模式与隔离输出检查、manifest/run.json、超时写 status=UNKNOWN（SKILL 枚举未列出）来自脚本。
- id: collect-code
  kind: code
  section: 结果收集、身份过滤与完整性
  scope:
    platforms: any
  evidence:
  - ais-run-script
  locator: ais-bench-evaluate/scripts/run.py#L19-L48
  note: manifest profile/tool_version 血缘校验、glob 相对/防 symlink、csv/json rows_path、identity_columns 静默跳过、METRIC_MISSING/INVALID_VALUE、completeness 与 RESULT_MISMATCH 来自脚本。
- id: collect-doc
  kind: doc
  section: 结果收集、身份过滤与完整性
  scope:
    platforms: any
  evidence:
  - ais-skill
  - ais-exec-ref
  locator: ais-bench-evaluate/SKILL.md#L38-L356; references/execution.md#L1-L9
  note: collect 不重新评测、未知版本拒绝、多结果不猜匹配与 artifact 契约来自文档。
- id: scope-and-counterexamples
  kind: doc
  section: 适用范围、反例与未决条件
  scope:
    platforms: any
  evidence:
  - ais-skill
  - ais-exec-ref
  locator: ais-bench-evaluate/SKILL.md#L38-L356; references/execution.md#L1-L9
  note: 授权/重试/凭据与真实执行证据边界来自 skill 尾部与执行参考；无具体阈值或实测数值。
gaps: []
---
> **直接结论**：`ais-bench-evaluate` 只在 runtime_profile 字段齐全、已安装包版本等于 `tool_version`、`accuracy/performance` 模式映射正确且模板/argv 满足门禁时执行一次评测或收集已有结果；`PLANNED`/`SUCCEEDED` 等执行状态不等同任务精度。需要选择验证口径（冒烟/6 题/CEval/sanity）时跳转 [accuracy-verification-ladder](accuracy-verification-ladder.md)；需要 ONNX 工件 ABI/数值门禁时跳转 [onnx-output-compare-abi-contract](onnx-output-compare-abi-contract.md)；数值误差原则见 [数值质量](../concepts/quantization/numerical-quality.md)。

## runtime_profile 冻结与版本钉死

`ais-bench-evaluate` 以**匹配版本**的 runtime profile 驱动一次评测或结果收集：单次只完成一个 `operation`（`accuracy` | `performance` | `collect`），需要精度和性能时由 Workflow 分别调用两次。（`ais-bench-evaluate/SKILL.md#L38-L356`、`references/execution.md#L1-L9`）

**runtime_profile 冻结字段**（`run.py#L9-L17`）：

```python
require(all(k in p for k in (
    'profile_id', 'tool_version', 'config_mapping', 'result_schema',
    'evidence_refs', 'argv_template', 'mode_mapping', 'package_name',
)), 'UNSUPPORTED_PROFILE', ...)
```

- `evidence_refs` 必须非空且每一项都可由 `read_artifact` 读取；缺失或不可读 → `UNSUPPORTED_PROFILE`。
- 用 `importlib.metadata.version(package_name)` 读取**当前已安装**的包版本：包未安装 → `UNSUPPORTED_PROFILE`（`Profiled benchmark package is not installed`）；已安装版本与 `tool_version` 不相等 → `UNSUPPORTED_PROFILE`（`Installed tool version differs from the profile`，附 `actual`）。**未知/不匹配版本一律拒绝，不猜测兼容。**
- `mode_mapping.accuracy` 必须为 `"all"`、`mode_mapping.performance` 必须为 `"perf"`，否则 `UNSUPPORTED_PROFILE`（完整精度与性能必须使用各自的 AIS 模式）。
- `config_template` 是 accuracy/performance 操作必需的本地模板 ArtifactRef（`collect` 不生成配置）；`runtime_profile` 在 SKILL 中被定义为“来自真实安装版本的 CLI/配置/结果证据”（`description`），SKILL 层只描述字段与 enum，脚本层负责实际校验。
- 输出 `status` 枚举：`PLANNED`、`SUCCEEDED`、`NEEDS_INPUT`、`FAILED`、`RUNNING`；`PLANNED` 不代表执行成功；失败时 `error` 含 `code/message/details`，成功为 `null`；`artifacts[]` 每项含 `domain{kind: local|ssh|container, connection_ref?, container_id?}`、`path`、`sha256`（64 位十六进制）、`bytes ≥ 0`、`role`、`run_id`；**不得伪造缺失的产物路径**。SKILL 的该枚举未列出 `UNKNOWN`，而脚本超时分支会写 `status=UNKNOWN`（`run.py#L75-L76`，见下节步骤 8），消费方需兼容这一文档-脚本差异。

## run_spec 与配置模板实例化

`run.py#L50-L77` 对 `accuracy`/`performance` 的校验与实例化顺序：

1. `run_spec` 必填 10 键：`run_id`、`config_digest`、`endpoint`、`served_model_id`、`model_identity`、`dataset_identity`、`dataset_path`、`sample_count`、`concurrency`、`adapter`；缺任一 → `INVALID_CONFIG`（附 `required` 列表）。
2. 负载参数：`concurrency` 与 `sample_count` 必须是正整数；`dataset_path` 必须在当前执行域存在，否则 `INVALID_CONFIG`（`Dataset is absent in this execution domain`）。
3. `run_id` 必须匹配正则 `[A-Za-z0-9][A-Za-z0-9_.-]{0,100}`（首字符字母数字，后续最多 100 个字母数字/下划线/点/连字符）；运行根目录 `work_dir/run_id` 已存在 → `RUN_EXISTS`（**不得重启已有 run，应使用 `collect` 检查其 record**）。
4. 配置模板：读取 `config_template` 文本；`config_mapping` 的值集合必须覆盖 `endpoint`、`served_model_id`、`concurrency`、`dataset_path`、`adapter` 五项，否则 `INVALID_CONFIG`（`Profile omits mandatory workload mappings`）。
5. 模板替换：对 `config_mapping` 每个 `token → path`，要求模板中至少出现 `{{token}}` 标记（否则 `UNSUPPORTED_PROFILE`），把标记替换为 `repr(dimension(spec, path))`（`dimension` 按点路径从 `run_spec` 取值，`repr` 保留 Python 字面量类型，如字符串带引号、整数不带）；全部替换后若仍残留 `{{` → `INVALID_CONFIG`（`Unresolved configuration template field`）。
6. 写入与 argv：创建 `work_dir/run_id`，把渲染后的模板原子写为 `config.py`，创建 `output/` 目录；对 `argv_template` 每个元素替换 `{config_path}`、`{work_dir}`（指向 `output/`）与 `{mode}`（取 `mode_mapping[op]`）；随后断言：`argv` 中至少一个参数包含 `str(output)` 路径字符串，且 **`argv` 列表中存在元素严格等于 `"--mode"`**（不是 `--mode=...` 合并写法），否则 `UNSUPPORTED_PROFILE`（`CLI must explicitly select mode and isolated output directory`）。
7. manifest/run.json：manifest schema_version `"2.0"`，含 `run_spec`、`operation`、`profile_id`、`tool_version`、`config_ref`（ais-config artifact）、`output_dir`、`argv`、`started_at`；`run.json` schema_version `"2.0"` 初始 `status=RUNNING`、`exit_code=null`、`argv_digest`。
8. 执行：`command(argv, timeout=q.get("timeout_seconds", 3600), check=False)`；返回码 0 → `status=SUCCEEDED`、`exit_code=0`；非 0 → `status=FAILED`、`exit_code=<rc>`；超时（`Failure` 且 `code=TIMEOUT`）→ `status=UNKNOWN`（该值不在 SKILL 输出枚举中）并写 `error`，非超时 Failure → `FAILED`；合并 stdout/stderr 经 `redact()` 写到 `run.log` 并登记为 `ais-log` artifact；最后写 `run.json`，进入结果收集。

## 结果收集、身份过滤与完整性

**`collect(record, p)`**（`run.py#L19-L48`；`ais-bench-evaluate/SKILL.md#L356-L368`、`references/execution.md#L1-L9`）只读取已有运行与产物，不重新评测：

1. 读取 `run_record.manifest` 指向的 manifest JSON，取 `run_spec`；要求 `manifest.profile_id == p.profile_id` 且 `manifest.tool_version == p.tool_version`，否则 `RESULT_MISMATCH`（`Run/profile lineage differs`）；读取 `manifest.config_ref` 以确保配置 artifact 存在可读。
2. 结果定位：`root = Path(manifest["output_dir"]).resolve()`；`schema.glob` 必须为相对模式且不含 `..`（否则 `INVALID_CONFIG`）；`files = sorted(root.glob(pattern))`。每个结果文件 `resolve()` 后必须仍在 `root` 内，否则 `RESULT_MISMATCH`（`Result symlink escapes the run directory`）；每个文件登记为 `ais-raw-result` artifact。
3. 行读取：`schema.format == "csv"` 用 `csv.DictReader`（`delimiter` 默认 `,`）；`"json"` 用 `json.loads`，按 `rows_path` 逐层取键，结果不是 list 时包成单元素列表；其他格式 → `UNSUPPORTED_PROFILE`。
4. **身份过滤**：对 `schema.identity_columns` 的每个 `列名 → run_spec 点路径`，仅保留 `str(v.get(列)) == str(dimension(spec, 路径))` 的行；**不匹配的行被静默 `continue` 跳过**——若 identity_columns 配置过严，可能把全部行滤掉并误报 `RESULT_MISSING`。
5. 指标读取：对 `schema.metrics` 每项，若存在 `m.mode` 且不等于 `manifest.operation` 则跳过；列缺失或值为 `""`/`None` → 追加 `missing` 项（`METRIC_MISSING`）；`float()` 失败 → `missing` 项（`INVALID_VALUE`）；成功则收集 `{name, value, unit, direction}`；没有任何 metric 的行被跳过。
6. 每行结果固定 schema：`schema_version: "2.0"`、`run_id`、`config_digest`、`mode=manifest.operation`、`tool_version`、`tool_profile`、`model_identity`、`dataset_identity`、`sample_count`、`configuration`、`metrics`、`raw_refs`、`completeness`（`record.exit_code == 0` 且本次收集无 `missing` 时为 `"complete"`，否则 `"partial"`），并调用 `validate_result`（结果 schema 要求单位/方向等字段，否则 `RESULT_INVALID`/`RESULT_INCOMPLETE`）。
7. 行数约束：无任何结果行 → 追加 `missing` 项 `{reason: RESULT_MISSING, glob: pattern}`；**多于 1 行 → `RESULT_MISMATCH`**（`Multiple matching result rows; refine identity_columns or split runs`），不得把多行伪装成单次运行。
8. 外层返回：`success(run=record, results=rows, missing=missing)` 并附 `artifacts`；若 `record.status != "SUCCEEDED"` 或 `missing` 非空 → 把结果 `status` 覆盖为 `FAILED`，`error.code` 在无结果行时为 `RESULT_MISSING`，否则为 `RESULT_PARTIAL`，message 为 `Formal complete result is not established; inspect original run`。

## 适用范围、反例与未决条件

- **适用**：已有可用模型服务、数据集与匹配版本的 AISBench 安装，需要按冻结 profile 驱动一次精度/性能评测或审计已有运行结果。**不适用**：多配置对比与报告生成（另行处理）、需要自动重试写操作、或在缺少 profile/版本证据时“先跑再说”。
- **授权/重试/凭据边界**：读操作与写操作分别按 operation 授权（用户明确的动作、目标和范围可作为授权依据，不额外增加通用 `confirmed` 布尔门禁）；不隐式重试写操作，只读轮询有上限，状态不明先查已有运行；凭据仅由运行时环境或受保护配置引用提供，临时代码、运行状态和产物写任务工作区，保存输入、工具调用、结构化结果与实际产物摘要。
- **错误码速查**（SKILL `errors`）：`ARTIFACT_MISMATCH`、`ARTIFACT_MISSING`、`COMMAND_FAILED`、`CONNECTION_MISSING`、`DEPENDENCY_MISSING`、`DIMENSION_MISSING`、`INVALID_CONFIG`、`INVALID_INPUT`、`IO_ERROR`、`RESULT_INCOMPLETE`、`RESULT_INVALID`、`RESULT_MISMATCH`、`RESULT_MISSING`、`RUN_EXISTS`、`TIMEOUT`、`UNSUPPORTED_PROFILE`。
- **反例清单**：
  1. 只检查 profile 字段齐全、不校验已安装包版本与 `tool_version` 相等；或在 `mode_mapping` 中把 accuracy/performance 混用模式。
  2. 模板 `{{token}}` 漏映射或残留未替换标记；把 `argv` 写成 `--mode=perf` 而不含独立 `"--mode"` 元素；CLI 未显式包含隔离输出目录。
  3. `run_record.status` 非 `SUCCEEDED` 或有 missing 时仍把结果当完整成功；`PLANNED` 输出被当成执行成功。
  4. `identity_columns` 写错导致所有行被静默跳过、误报缺失；结果 glob 指向 run 目录外或跟随 symlink；多个结果文件被当成一次运行。
  5. `collect` 试图重新评测或改写原失败工作流状态；缺 `unit`/`direction` 的指标被静默接受；日志未脱敏。
- **未决条件**：源仓只给出 profile 驱动契约与 `run.py` 实现（依赖同版本 `_runtime_helpers` 执行 SDK），没有具体 AISBench CLI/config 格式、阈值、耗时或实测结果；AISBench 具体命令随版本变化，应按 profile 驱动而不写死命令示例。
- 相关卡：[accuracy-verification-ladder](accuracy-verification-ladder.md)、[数值质量](../concepts/quantization/numerical-quality.md)、[onnx-output-compare-abi-contract](onnx-output-compare-abi-contract.md)。
