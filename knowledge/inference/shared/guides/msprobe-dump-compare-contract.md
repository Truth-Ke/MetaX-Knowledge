---
type: Guide
title: msprobe 精度对比与 problem dump 工具契约（PrecisionDebugger / compare / CSV / RCA 配置冻结）
description: 把模型级精度 RCA 的数值证据链固化为契约：vLLM v1 离线推理如何用 msprobe PrecisionDebugger 生成 problem dump、SGLang online dump 的有限请求与回收、msprobe compare 的 -tp/-gp/-o 与 auto step 父目录语义、两套 compare 实现分叉、xlsx→CSV 与 Result 摘要字段、RCA 配置冻结 schema v2 与四类 verdict 优先级、证据归一化与保密边界。
tags:
- task.debugging
- task.validation
- topic.precision
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: offline-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-offline-precision-dump/SKILL.md#L95-L165
  role: primary
- key: offline-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-offline-precision-dump/references/offline-dump.md#L5-L78
  role: constraint
- key: offline-script-main
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-offline-precision-dump/scripts/run_offline_dump.py#L70-L142
  role: implementation
- key: offline-script-helpers
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-offline-precision-dump/scripts/run_offline_dump.py#L145-L230
  role: implementation
- key: online-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-online-problem-dump/SKILL.md#L15-L53
  role: primary
- key: online-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-online-problem-dump/scripts/run_online_dump.py#L35-L134
  role: implementation
- key: compare-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/msprobe-compare/SKILL.md#L87-L157
  role: primary
- key: compare-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/msprobe-compare/references/compare.md#L5-L53
  role: constraint
- key: compare-script-a
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/msprobe-compare/scripts/run_compare.py#L83-L162
  role: implementation
- key: compare-run-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-msprobe-compare-run/SKILL.md#L6-L57
  role: reference
- key: compare-run-usage
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-msprobe-compare-run/references/usage.md#L1-L23
  role: constraint
- key: compare-script-b
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-msprobe-compare-run/scripts/run_compare.py#L22-L110
  role: implementation
- key: csv-summary-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-compare-csv-summary/scripts/summarize_csv.py#L23-L70
  role: implementation
- key: evidence-compare-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-evidence-compare/scripts/compare_evidence.py#L18-L69
  role: implementation
- key: evidence-collect-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-runtime-evidence-collect/scripts/collect_evidence.py#L20-L96
  role: implementation
- key: freeze-config-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-rca-config-freeze/scripts/freeze_config.py#L18-L102
  role: implementation
- key: verdict-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-rca-verdict-classify/scripts/classify_verdict.py#L9-L49
  role: implementation
- key: verdict-usage
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-rca-verdict-classify/references/usage.md#L1-L9
  role: constraint
aliases:
- msprobe compare
- PrecisionDebugger
- problem dump
- vLLM offline precision dump
- SGLang online problem dump
- RCA config freeze
- COMPARE_COMPLETED_EVIDENCE_ONLY
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: offline-dump-doc
  kind: doc
  section: 离线 problem dump：冻结配置与 driver model 绑定
  scope:
    platforms: any
  evidence:
  - offline-skill
  - offline-ref
  locator: vllm-offline-precision-dump/SKILL.md#L95-L165; references/offline-dump.md#L5-L78
  note: 离线 dump 的冻结配置字段、执行顺序、driver model 绑定与保密边界来自 skill 与参考文档；仅契约，无真实运行产物。
- id: offline-dump-code
  kind: code
  section: 离线 problem dump：冻结配置与 driver model 绑定
  scope:
    platforms: any
  evidence:
  - offline-script-main
  - offline-script-helpers
  locator: run_offline_dump.py#L70-L142; run_offline_dump.py#L145-L230
  note: 脚本核对：环境变量、哈希校验、effective msprobe config 写 dump_path、debugger.start/stop/step、VQA 原子写与 manifest 字段；所有运行异常统一写 error_code=OFFLINE_DUMP_FAILED（与文档列出的 INVALID_CONFIG/HASH_MISMATCH 不一致），缺必需 CLI 路径在 try 前抛 ValueError。
- id: online-dump-doc
  kind: doc
  section: Online problem dump（SGLang server）契约
  scope:
    platforms: any
  evidence:
  - online-skill
  locator: sglang-online-problem-dump/SKILL.md#L15-L53
  note: one-shot online server、请求类型、输入输出与错误码契约；边界声明不校验 golden、不运行 compare、不裁决根因。
- id: online-dump-code
  kind: code
  section: Online problem dump（SGLang server）契约
  scope:
    platforms: any
  evidence:
  - online-script
  locator: run_online_dump.py#L35-L134
  note: 脚本核对：请求类型校验、绝对路径约束、GPU 选择（gpu_count 或 --tp-size*--pp-size，空闲显存阈值默认 1024 MiB，不足报 GPU_IDLE_INSUFFICIENT）、健康等待、每条 prompt 一次请求、响应计数一致、非空 dump 与 finally 停服。
- id: compare-contract-doc
  kind: doc
  section: msprobe compare：路径解析、命令与两种实现分叉
  scope:
    platforms: any
  evidence:
  - compare-skill
  - compare-ref
  - compare-run-skill
  - compare-run-usage
  locator: msprobe-compare/SKILL.md#L87-L157; references/compare.md#L5-L53; precision-msprobe-compare-run/SKILL.md#L6-L57; references/usage.md#L1-L23
  note: compare 命令、auto step 父目录、显式绝对 msprobe 与两套实现的文档契约；文档内部存在错误码与 CSV 转换行为分叉。
- id: compare-contract-code
  kind: code
  section: msprobe compare：路径解析、命令与两种实现分叉
  scope:
    platforms: any
  evidence:
  - compare-script-a
  - compare-script-b
  locator: msprobe-compare/scripts/run_compare.py#L83-L162; precision-msprobe-compare-run/scripts/run_compare.py#L22-L110
  note: 两套脚本实现核对：输入路径解析、manifest 上限、pandas/openpyxl xlsx→CSV 行为、按相对路径配对与 recover-raw 模式。
- id: csv-evidence-freeze
  kind: code
  section: CSV 摘要、证据归一化与配置冻结
  scope:
    platforms: any
  evidence:
  - csv-summary-script
  - evidence-compare-script
  - evidence-collect-script
  - freeze-config-script
  locator: summarize_csv.py#L23-L70; compare_evidence.py#L18-L69; collect_evidence.py#L20-L96; freeze_config.py#L18-L102
  note: 脚本核对：CSV Result 分布/非 pass 样本、证据字段投影与忽略/敏感键、rca.runtime-evidence.v1 与 prompt sha256、config freeze schema v2；comparison_csv 仅在提供 --comparison-csv 时写盘，freeze_config 对 sha256 仅检查 len==64 而不校验十六进制字符。
- id: verdict-contract
  kind: code
  section: verdict 分类：四类结论与实现分叉
  scope:
    platforms: any
  evidence:
  - verdict-script
  locator: classify_verdict.py#L9-L49
  note: 判定顺序与 CRITICAL 步骤/阻断状态来自脚本；另一实现 render_summary 对 FAIL 的判定差异见 precision-regression-msprobe-triage 卡。
- id: verdict-usage-doc
  kind: doc
  section: verdict 分类：四类结论与实现分叉
  scope:
    platforms: any
  evidence:
  - verdict-usage
  locator: references/usage.md#L1-L9
  note: 输入结构、阻断状态与退出码说明来自使用参考。
- id: scope-and-counters
  kind: doc
  section: 适用范围、反例与未决条件
  scope:
    platforms: any
  evidence:
  - compare-skill
  - offline-skill
  - online-skill
  locator: msprobe-compare/SKILL.md#L151-L157; vllm-offline-precision-dump/SKILL.md#L143-L151; sglang-online-problem-dump/SKILL.md#L49-L53
  note: 边界与反例来自源文；无真实 dump/compare 产物，msprobe 版本与 xlsx 行为可能变化。
gaps: []
---
> **直接结论**：本卡是精度 RCA 的工具契约：离线/在线 problem dump、msprobe compare（两套实现分叉）、CSV 摘要、证据归一化与配置冻结都只产出可审计证据和保守 verdict；`COMPARE_COMPLETED_EVIDENCE_ONLY` 不是精度 PASS。需要按症状组织排查步骤时跳转 [precision-regression-msprobe-triage](precision-regression-msprobe-triage.md)；需要选择 smoke/6 题/CEval/sanity 口径时跳转 [accuracy-verification-ladder](accuracy-verification-ladder.md)；需要误差来源原则时跳转 [数值质量](../concepts/quantization/numerical-quality.md)。

## 离线 problem dump：冻结配置与 driver model 绑定

`vllm-offline-precision-dump` 在目标容器内做一次性 vLLM v1 离线推理：不启动 API server、不发 HTTP 请求、不改模型，只驱动 msprobe `PrecisionDebugger` 生成 problem dump 并保存逐条 VQA 记录。输入必须以**冻结配置**为唯一依据（避免临时重推），`run_config` 是闭集结构（`references/offline-dump.md#L5-L43`、`run_offline_dump.py#L153-L167`）：

- `input_prompts`: `{execution_path, sha256}`；`msprobe.config`: `{execution_path, sha256}`；`outputs.inference_vqa`: `{execution_path}`。
- `vllm`: `model`、`dtype`、`tensor_parallel_size`、`pipeline_parallel_size`、`data_parallel_size`、`gpu_memory_utilization`、`enforce_eager`、`trust_remote_code`。
- `sampling`: `temperature`、`top_p`、`max_tokens`、`seed`。
- 文档契约（`SKILL.md#L140-L145`、`offline-dump.md#L43-L66`）把必需字段缺失/非法记为 `INVALID_CONFIG`，把 prompt 与 msprobe 配置实际字节 SHA-256 与冻结值不符记为 `HASH_MISMATCH` 并拒绝执行；但脚本 `run()` 在 `run_offline_dump.py#L81-L142` 用一个 `except Exception` 捕获全部异常，统一写 `result.error_code: OFFLINE_DUMP_FAILED` + `error_type` + `failure_stage`（通过 `failure_stage` 如 `verify_frozen_inputs` 区分原因），**不会产出 `INVALID_CONFIG`/`HASH_MISMATCH` 这两个码**。消费方不能按文档错误码分支，需检查 `error_type`/`failure_stage`；另外正常执行缺少必需 CLI 路径时，`run()` 在进入 `try` 前抛 `ValueError`（`#L70-L73`），不会写结构化 result，文档列出的 `COMPARE_ARGUMENTS_INCOMPLETE` 在脚本中未实现。

脚本执行顺序与关键事实（`run_offline_dump.py#L70-L142`、`#L145-L230`）：

1. 读配置 → 解出冻结路径与哈希 → 校验 prompt 与 msprobe 配置字节哈希 → 读取 prompt（去空行后要求非空）。
2. 设环境变量 `VLLM_USE_V1=1`、`VLLM_ENABLE_V1_MULTIPROCESSING=0`、`TORCHDYNAMO_DISABLE=1`，保证 v1 单进程路径。
3. `seed_all(seed)`，创建 `dump_path`；从冻结 msprobe config 派生 effective config，把 `dump_path` 覆盖为冻结输出路径、其余字段原样保留，写到 status 同目录的 `effective-msprobe-config.json`。
4. `PrecisionDebugger(config_path=...)` → `LLM(...)` → `debugger.start(model=driver_model(llm))` → `llm.generate(prompts, SamplingParams(temperature, top_p, max_tokens))`，并在 `finally` 中 `debugger.stop()` / `debugger.step()`。
5. `driver_model` 优先调用 `llm.llm_engine._get_driver_model_for_cleanup()`；不可用时回退到 `llm.llm_engine.model_executor.driver_worker.model_runner.get_model()`。**仅绑定 driver model**，worker-level dump 不在本能力内。
6. 推理 VQA JSONL 逐行 `{index, prompt, outputs:[{index, text, finish_reason}]}`，先写 `.tmp` 再 `replace` 原子落盘；manifest 只列相对路径、大小、mtime，不复制 dump 内容。
7. 成功写 `{status: SUCCESS, started_at, completed_at, prompt_count, completion_count, dump_path, manifest_path, inference_vqa_path}`；异常写 `{status: FAILED, error_code: OFFLINE_DUMP_FAILED, error_type, failure_stage}`（`run_offline_dump.py#L123-L142`）。失败摘要只在生成开始前的 `initialize_llm` 阶段记录，经空白折叠并截断到 **512 字符**（`MAX_FAILURE_DETAIL_LENGTH = 512`；常量与阶段集合在脚本前部定义，参考文档也声明 `bounded failure_detail` 仅 `initialize_llm` 阶段、≤512 字符）。
8. **保密纪律**：prompt 与生成文本只写入 VQA JSONL，绝不打印或写入 status/result/summary；result 只含计数、路径与 failure_stage；raw dump 在容器内生成、由编排方回收，本 skill 不承担传输。

调用方式为 `python scripts/run_offline_dump.py --run-config ... --status-path ... --result-path ... --manifest-path ... --dump-path ...`；detached 调度前可用 `--initialize-status` 只创建 `SUBMITTED` 状态标记。GPU 空闲检测与 `CUDA_VISIBLE_DEVICES` 注入由编排方负责。（`vllm-offline-precision-dump/SKILL.md#L95-L165`）

## Online problem dump（SGLang server）契约

`sglang-online-problem-dump` 面向需要按冻结的 SGLang online server 配置发送复现请求并回收 problem dump 与 VQA 证据的场景（`SKILL.md#L15-L53`）：

- 输入：`model`、`request_kind`（`completions` | `chat_completions`）、`prompt_path`、`problem_dump_path`、`inference_vqa_path`（后两者必须绝对路径）、可选 `gpu_count`、`gpu_idle_memory_mib`（默认 1024）。
- 脚本流程（`run_online_dump.py#L35-L134`）：校验请求类型（否则 `INVALID_REQUEST_KIND`）、prompt 文件存在且非空（`PROMPT_NOT_FOUND`/`PROMPT_EMPTY`）、路径为绝对（`OUTPUT_PATH_INVALID`）；按 `gpu_count`（未给则 `--tp-size` × `--pp-size`，缺省各 1）确定所需 GPU 数，并以空闲显存 ≥ `gpu_idle_memory_mib`（默认 1024）选择，不足报 `GPU_IDLE_INSUFFICIENT`；启动一次性 server（`python3 -m sglang.launch_server --model ... --host 127.0.0.1 --port 30000 <launch_args>`，并设 `CUDA_VISIBLE_DEVICES`）；等待健康检查；对每条 prompt 发送一次请求，响应数量必须与 prompt 数一致（否则 `INFERENCE_RESULT_COUNT_MISMATCH`）。
- 请求形态：`chat_completions` 必须使用 OpenAI 兼容 `messages=[{"role":"user","content":...}]`；completions 用 `prompt` 字段；响应文本取 `choices[0].text` 或 `choices[0].message.content`，`finish_reason` 缺省记 `unknown`。
- dump 成功前必须确认服务 ready、请求完成、服务可停止且 dump **非空**（`file_count > 0` 且 `total_size_bytes > 0`，否则 `PROBLEM_DUMP_EMPTY`）；写入 dump 目录 `manifest.json`；finally 中停止 server。返回含 `selected_gpu_ids`、`prompt_count`、`server_ready`、`server_stopped`、`dump_file_count`。
- 边界：不校验 golden、不运行 compare、不裁决根因；长任务提交/轮询复用上层异步契约；超时 1,800,000 ms。

## msprobe compare：路径解析、命令与两种实现分叉

**公共命令契约**（`msprobe-compare/SKILL.md#L87-L157`、`references/compare.md#L5-L53`）：

```text
<msprobe> compare -tp <problem_compare_path> -gp <golden_compare_path> -o <output_dir> [options...]
```

- 只使用调用方采集并保存的**绝对 msprobe 可执行路径**；不得用 `sys.executable`、PATH 搜索、`python -m msprobe` 或固定 conda 路径推断（否则可能对比到错误版本）。
- **auto 语义**：compare 输入是含 `rank*/dump.json` 的 **step 父目录**（如 `step0/rank0/dump.json` 的 `step0`）。解析规则：若给定路径是文件，必须名为 `dump.json`（为兼容仍接受，但会缩小比较范围、漏掉模块级差异）；若目录直接含 `rank*/dump.json` 则直接用；否则递归查找 `dump.json` 收集 step 父目录，**恰好一个**才接受，否则 `INVALID_INPUT_PATH`/`COMPARE_RUNNER_FAILED`。
- `options_json` 必须是 JSON 字符串数组（如 `["--verbose"]`），追加到命令尾部；执行以 `output_dir` 为 cwd，`check=False`，由返回码判定成败。

**实现 A（`msprobe-compare/scripts/run_compare.py#L83-L162`）**：

- 缺 result/manifest/problem/golden/output_dir/options/msprobe 任一 → `COMPARE_ARGUMENTS_INCOMPLETE`；`initialize_status` 只写 `SUBMITTED`。
- 解析两侧输入到 step 父目录；校验 msprobe 为存在的绝对路径；构造 `[msprobe, "compare", "-tp", ..., "-gp", ..., "-o", ..., *options]` 执行。
- returncode 为 0 时调用 `convert_excel_reports`：遍历 `*.xlsx`，用 pandas `ExcelFile` 逐 sheet 写同名 `.csv`（多 sheet 加 `--NN` 后缀，`index=False`）。
- manifest 边界：文件清单上限 256（超出置 `files_truncated=true`）；`csv_reports`/`xlsx_reports` 各上限 256；文本快照仅 ≤128 KiB 的 `.csv`/`.json`/`.txt`/`.md`/`.html`，最多 8 份，CSV 快照额外上限 32 份；不复制 raw dump、不内嵌完整 compare 内容。
- result 记录 `status SUCCESS/FAILED`、`return_code`、`problem_compare_path`、`golden_compare_path`、`output_dir`、`manifest_path`；`returncode != 0` 也是正常返回 `FAILED` 并记录 return_code，而非异常。

**实现 B（`precision-msprobe-compare-run/scripts/run_compare.py#L22-L110`、`SKILL.md#L6-L57`、`references/usage.md#L1-L23`）**：

- compare 模式要求 `--problem`、`--golden`、`--msprobe`；msprobe 必须是绝对路径且可执行（`os.access(..., X_OK)`），否则 `MSPROBE_EXECUTABLE_INVALID`。
- 两侧各自 `rglob("dump.json")` 建立相对路径映射，取交集配对；无共同相对路径 → `DUMP_PAIR_MISSING`；多对时逐对输出到 `raw/<相对父目录>`，单对直接输出到 `raw/`；任一 pair 返回非零 → `COMPARE_FAILED`。
- 先把 `raw/**/*.csv` 按相对路径复制到 `csv-reports/`（避免嵌套同名覆盖）；**若没有任何 CSV**，则用 openpyxl（`read_only=True, data_only=True`）遍历 `*.xlsx`：只导出表头含 `Result` 或 `result` 列的 sheet，写到 `csv-reports/<原相对路径>/<stem>.sheet-<N>.csv`，不删除也不改写原 XLSX；缺少 openpyxl → `XLSX_CONVERSION_UNAVAILABLE`；仍无 CSV → `COMPARE_CSV_MISSING`。`--convert-xlsx` 则把已收集 CSV 再写回同名 `.xlsx`。
- manifest 含 `output_dir`、`file_count`、`csv_reports`、`missing_problem`、`missing_golden`；result 含 `pair_count`、`missing_problem`/`missing_golden`、`raw_dir`、`csv_reports`、`options`、`xlsx_converted`。
- `--recover-raw` 只对已回收的原生报告目录做本地格式恢复：输出目录必须为空（否则 `OUTPUT_NOT_EMPTY`），拒绝同时提供比较参数或 options，返回 `mode=REPORT_RECOVERY_ONLY`；**不能据此改写原失败 workflow 为成功**。

**两套文档/实现的分叉（必须并列，不能混用）**：

1. 路径粒度：实现 A 解析为单个 step 父目录并直接传 `-tp/-gp`；实现 B 按 `dump.json` 相对路径匹配多对，逐对调用 compare。
2. XLSX/CSV 行为：`msprobe-compare/references/compare.md` 声称 pandas 缺失时跳过转换、不阻断；但实现 A 在存在 `*.xlsx` 时直接 `import pandas`，ImportError 会落入异常分支返回 `COMPARE_RUNNER_FAILED`，且 pandas `read_excel` 异常同样整体失败。实现 B 使用 openpyxl 只导出含 `Result`/`result` 列 sheet，缺少依赖或无可导出 CSV 时有专用错误码。
3. 错误码映射：`msprobe-compare/SKILL.md` 列出 `INVALID_OPTIONS`、`INVALID_INPUT_PATH`、`MSPROBE_EXECUTABLE_INVALID`，而 `compare.md` 的失败映射与脚本实现把 options 解析失败、输入路径解析失败、msprobe 校验失败统一归为 `COMPARE_RUNNER_FAILED`（脚本 except 分支仅写该码）。
4. compare 成功但无 CSV 时，文档要求由调用方视作证据缺口上报；实现 B 直接以 `COMPARE_CSV_MISSING` 失败，实现 A 可返回成功且 `csv_reports` 为空。

## CSV 摘要、证据归一化与配置冻结

**CSV Result 摘要（`precision-compare-csv-summary/scripts/summarize_csv.py#L23-L70`）**：输入 CSV 必须含 `Result` 或 `result` 列（否则 `INVALID_CSV_SCHEMA`）；空文件 `CSV_EMPTY`；输出 `{status: OK, path, row_count, result_counts（按 Result 值计数，空值记 UNKNOWN）, non_pass_samples（result 非 pass 最多 10 条，字段 name/result/max_diff/mean_diff，依次取列名 name|NPU Name|Bench Name、Max Diff|Max diff、Mean Diff|Mean diff）}`。多 CSV 摘要合并计数、总行数，非 pass 样本只保留前 10 条。退出码：0 成功、2 schema 错误、3 文件缺失/读取错误、4 输出写失败。**摘要只呈现分布与非 pass 样本，不推断根因。**

**证据归一化（`precision-evidence-compare/scripts/compare_evidence.py#L18-L69`）**：比较两个 JSON 对象时先做 `project`：

- 忽略字段：`captured_at`、`updated_at`、`hostname`、`workspace_path`、`local_path`。
- 敏感/隐私键不进入投影：`password`、`token`、`secret`、`credential`、`private_key`、`prompt`（大小写不敏感）。
- 字符串值在父键为 `sglang`、`sglang-kernel`、`revision`、`ref`、`version` 时去掉 `.d\d{8}` 形式的日期后缀。
- 递归排序字典后比较；返回 `status MATCH|MISMATCH`、`current_sha256`/`baseline_sha256`（投影后 canonical JSON 的 SHA-256）与 `differences` 路径列表；输入不是对象报 `INVALID_EVIDENCE`。

**运行时证据采集（`precision-runtime-evidence-collect/scripts/collect_evidence.py#L20-L96`）**：生成 `schema_version: rca.runtime-evidence.v1`：

- `environment`/`source`/`run` 去除易变字段 `timestamp`、`collected_at`、`host`、`hostname`、`workflow_id`、`path`、`execution_path` 与敏感键 `password`、`passwd`、`token`、`secret`、`private_key`、`credential`。
- `input` 只保存 `prompt_sha256`、`prompt_bytes`、`request_kind`（**不保存 prompt 字节**）；`model` 保存归一化 config 摘要与 `path_ref`。
- 提供 baseline 时按扁平字段逐项比较并给出 `comparison_status`（`MATCH`/`MISMATCH`）；只有同时提供 `--comparison-csv` 才把 CSV（列 `comparison_task, field, status, baseline_value, current_value`）写入磁盘并在 `comparison_csv` 记录路径，未提供该参数时为 `null`；无 baseline 为 `SKIPPED_NO_BASELINE` 且不输出 `comparison_csv` 键（`collect_evidence.py#L85-L89`）。

**RCA 配置冻结 schema v2（`precision-rca-config-freeze/scripts/freeze_config.py#L18-L102`）**：

- 必填字段：`model`、`request_kind`、`server_host`、`server_port`、`launch_args`、`sampling`；`request_kind` 只能是 `completions` 或 `chat_completions`；`server_port` 必须是正整数（拒绝 bool）；`model`/`server_host` 非空字符串；`launch_args` 必须是字符串（可为空）。
- `prompt` 来源必须**恰好一个**：`prompt`、`prompt_file`、`prompt_container_path` 或嵌套 `prompt_source`（`kind` ∈ `inline|local_file|container_file`、非空 `path_or_ref`、长度为 64 的 `sha256` 字符串）；否则 `PROMPT_SOURCE_EXCLUSIVITY`/`INVALID_PROMPT_SOURCE`。脚本仅检查 `isinstance(digest, str) and len(digest) == 64`，**不验证是否十六进制字符**。
- `msprobe` 可选；存在时要求 `config_path`、`task`、`level` 非空，`sha256` 为长度为 64 的字符串（同样仅长度检查），`selectors` 为对象。
- `paths` 可选；每项 `{domain, path}`，`domain` 只能是 `LOCAL|REMOTE_HOST|CONTAINER`，`path` 非空。
- 冻结结果复制配置、`sort_keys=True`，写入 `schema_version: 2` 与 `config_sha256 = sha256(紧凑 canonical JSON)`；`write_json` 写缩进结果。CLI 退出码 0 成功、2 配置错误/JSON 非法、3 读失败、4 输出写失败。

## verdict 分类：四类结论与实现分叉

`precision-rca-verdict-classify/scripts/classify_verdict.py#L9-L49` 根据 state 的 `steps` 产出保守结论（`references/usage.md#L1-L9`）：

- 输入 `steps` 必须是非空对象，每个步骤项是对象且可选 `status` 为字符串；否则 `INVALID_STATE`/`MISSING_STEPS`。
- CRITICAL 步骤（7 个）：`step1-remote-precheck`、`step2-source-build-handoff`、`step3-rca-run-config`、`step3-pre-inference-evidence`、`step4-problem-dump`、`step5-golden-validate`、`step6-msprobe-compare`。
- 判定顺序：
  1. 任一 CRITICAL 步骤 `status` 为 `ABORTED`、`NEEDS_USER` 或 `NEEDS_AGENT` → `EVIDENCE_CHAIN_INTERRUPTED`，返回 `blocked_steps` 列表；
  2. 否则若 `step6-msprobe-compare` 为 `SUCCESS` → `COMPARE_COMPLETED_EVIDENCE_ONLY`（**仅表示对比完成、证据已收齐，不是精度 PASS 结论**）；
  3. 否则若 `step5-golden-validate` 为 `SKIPPED` 或 `step6-msprobe-compare` 为 `SKIPPED` → `COMPARE_NOT_RUN_NO_GOLDEN`；
  4. 否则 → `WORKFLOW_INCOMPLETE`。
- 退出码：0 成功、2 state 结构不合法、3 输入不存在/不可读、4 输出写失败。

**实现分叉提示**：本卡的 `classify_verdict.py` **不把 `FAIL` 列入阻断状态**；同一批源仓中另有摘要报告实现采用不同的阻断/无 golden 判据，完整对照见 [precision-regression-msprobe-triage](precision-regression-msprobe-triage.md)。两者不能互相替代。

## 适用范围、反例与未决条件

- **适用**：已有运行中的推理服务/容器与 golden dump，需要冻结证据链、生成 problem dump、执行 msprobe compare 并把输出收拢为可审计证据与保守 verdict 的流程。**不适用**：需要自动判定“模型精度是否达标”的裁决（本链路只产出证据与 `COMPARE_COMPLETED_EVIDENCE_ONLY` 等状态），或需要跨机传输 raw dump 的编排（由上层负责）。
- **反例清单**：
  1. 给 compare 传叶子 `dump.json`（兼容但缩小范围，漏掉模块级差异）；或输入目录含多个 step 父目录却自行挑一个。
  2. 用 `python -m msprobe`、PATH 搜索或固定 conda 路径替代采集到的绝对 msprobe 路径。
  3. 用 `status=SUCCESS` 或 `COMPARE_COMPLETED_EVIDENCE_ONLY` 直接宣称模型精度通过；把 `FAIL` 在 classify 与 render_summary 之间的差异忽略掉。
  4. 把 pandas/openpyxl 的 xlsx 转换差异当同一实现；假设 compare 成功一定产出 CSV；把含 prompt/凭据的原始对象直接写入 summary。
  5. 将 prompt 内容打印或写入 status/result；或把冻结配置的 sha256 校验当作可选项。
  6. `--recover-raw` 时复用非空目录或携带比较参数，或把 `REPORT_RECOVERY_ONLY` 结果改写原失败状态。
- **未决条件**：源仓无真实 dump/compare/CSV 样本与数值对比结果，全部为契约与脚本级证据；msprobe 版本相关的 xlsx 行为、driver model 内部路径（`_get_driver_model_for_cleanup` 等）可能随版本变化。
- 相关卡：[precision-regression-msprobe-triage](precision-regression-msprobe-triage.md)、[accuracy-verification-ladder](accuracy-verification-ladder.md)、[数值质量](../concepts/quantization/numerical-quality.md)。
