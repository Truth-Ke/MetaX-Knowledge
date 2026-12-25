---
type: Guide
title: 精度回归排查：从输出异常到 problem dump、msprobe compare 与 verdict
description: 以症状为入口的模型级精度回归排查顺序：固定问答/CEval 口径与 status/conclusion 分离 → 配置冻结与证据归一化 → golden 元数据校验与 problem dump（离线/在线）及工件回收 → msprobe compare 与 CSV 摘要 → 保守 verdict、rank coverage 与有界摘要；含退出标准、回滚和实现分叉反例。
tags:
- task.debugging
- task.validation
- topic.precision
- topic.debugging
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
symptoms:
- 量化、格式转换或配置变更后，固定问答/CEval 指标下降或输出明显异常
- 同一模型在两次运行间 logits/生成结果出现差异，需要判断是模型、配置还是环境变化
steps:
- 用固定问答/CEval 确认现象并区分执行 status 与精度 conclusion
- 冻结 RCA 配置并做证据归一化/基线对比
- 校验 golden 元数据，生成 problem dump 并安全回收工件
- 用显式绝对路径 msprobe compare 比较 problem/golden，CSV 摘要只统计不推断根因
- 按证据链产出保守 verdict 与有界摘要，阻断即停止并保留现场
exit_criteria:
- 任一关键步骤 ABORTED/NEEDS_USER/NEEDS_AGENT（或按 render_summary 口径的 FAIL）时停止，输出 EVIDENCE_CHAIN_INTERRUPTED（仅 classify_verdict 同时返回 blocked_steps；render_summary 只返回 verdict 字符串）
- compare 成功也只输出 COMPARE_COMPLETED_EVIDENCE_ONLY（证据完成，不等于精度通过）
- 无 golden/被跳过时输出 COMPARE_NOT_RUN_NO_GOLDEN；其余未完成输出 WORKFLOW_INCOMPLETE
rollback: 恢复冻结配置中的模型/请求/服务参数与基线模型，清理本次容器与输出目录中的临时产物；不得删除或覆盖已冻结的原始证据与失败 attempt 日志。
sources:
- key: verdict-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-rca-verdict-classify/scripts/classify_verdict.py#L9-L49
  role: implementation
- key: freeze-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-rca-config-freeze/scripts/freeze_config.py#L18-L102
  role: implementation
- key: summary-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-rca-summary-report/scripts/render_summary.py#L23-L98
  role: implementation
- key: offline-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-offline-precision-dump/references/offline-dump.md#L45-L78
  role: constraint
- key: online-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-online-problem-dump/scripts/run_online_dump.py#L35-L134
  role: implementation
- key: compare-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/msprobe-compare/references/compare.md#L5-L53
  role: constraint
- key: csv-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-compare-csv-summary/scripts/summarize_csv.py#L23-L70
  role: implementation
- key: evidence-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-evidence-compare/scripts/compare_evidence.py#L18-L69
  role: implementation
- key: golden-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-golden-metadata-validate/SKILL.md#L6-L75
  role: primary
- key: recovery-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/precision-artifact-recovery/SKILL.md#L6-L46
  role: primary
- key: accuracy-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/accuracy-test-run/SKILL.md#L33-L92
  role: primary
- key: sanity-contract
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-fixed-question-sanity-check/references/case-contract.md#L1-L9
  role: constraint
aliases:
- 精度回归排查
- precision regression triage
- msprobe verdict
- EVIDENCE_CHAIN_INTERRUPTED
- COMPARE_NOT_RUN_NO_GOLDEN
- 精度 RCA
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: symptom-and-accuracy
  kind: doc
  section: 症状、口径与 status/conclusion 分离
  scope:
    platforms: any
  evidence:
  - accuracy-skill
  - sanity-contract
  locator: accuracy-test-run/SKILL.md#L33-L92; sglang-fixed-question-sanity-check/references/case-contract.md#L1-L9
  note: 固定问答语义判分、status 与 conclusion 分离、固定问答 sanity 的 RESPONSE_INVALID/FAIL/INCONCLUSIVE 规则来自源 skill 与合同。
- id: freeze-and-evidence
  kind: code
  section: 步骤一：冻结配置与校验证据
  scope:
    platforms: any
  evidence:
  - freeze-script
  - evidence-script
  locator: freeze_config.py#L18-L102; compare_evidence.py#L18-L69
  note: schema v2 冻结字段与 config_sha256 规则、证据投影的忽略/敏感键与日期后缀处理均来自脚本实现；freeze_config 对 prompt/msprobe 的 sha256 仅检查 len==64，不校验十六进制字符。
- id: golden-and-dump-doc
  kind: doc
  section: 步骤二：生成 problem dump 与安全回收
  scope:
    platforms: any
  evidence:
  - offline-ref
  - golden-skill
  - recovery-skill
  locator: offline-dump.md#L45-L78; precision-golden-metadata-validate/SKILL.md#L6-L75; precision-artifact-recovery/SKILL.md#L6-L46
  note: 离线 dump 执行顺序/保密边界、golden 元数据只读校验与工件安全回收契约；回收只返回元数据/SHA256。
- id: online-dump-code
  kind: code
  section: 步骤二：生成 problem dump 与安全回收
  scope:
    platforms: any
  evidence:
  - online-script
  locator: run_online_dump.py#L35-L134
  note: SGLang online dump 的 GPU 选择（gpu_count 或 --tp-size*--pp-size，空闲显存阈值默认 1024 MiB，不足报 GPU_IDLE_INSUFFICIENT）、请求计数、非空 dump、停服与错误码来自脚本实现。
- id: compare-contract-doc
  kind: doc
  section: 步骤三：msprobe compare 与 CSV 摘要
  scope:
    platforms: any
  evidence:
  - compare-ref
  locator: msprobe-compare/references/compare.md#L5-L53
  note: compare 命令、auto step 父目录语义与 manifest 边界来自参考文档。
- id: csv-summary-code
  kind: code
  section: 步骤三：msprobe compare 与 CSV 摘要
  scope:
    platforms: any
  evidence:
  - csv-script
  locator: summarize_csv.py#L23-L70
  note: CSV 摘要需 Result/result 列并输出分布与非 pass 样本，不推断根因。
- id: verdict-and-summary
  kind: code
  section: 步骤四：verdict、rank coverage 与有界摘要
  scope:
    platforms: any
  evidence:
  - verdict-script
  - summary-script
  locator: classify_verdict.py#L9-L49; render_summary.py#L23-L98
  note: 两套 verdict 实现的分叉（FAIL 是否阻断、COMPARE_NOT_RUN_NO_GOLDEN 触发条件）与 rank coverage 计算来自脚本对照；classify_verdict 返回 blocked_steps，render_summary.verdict 仅返回 verdict 字符串。
- id: exit-rollback
  kind: doc
  section: 退出标准、回滚与反例
  scope:
    platforms: any
  evidence:
  - recovery-skill
  - accuracy-skill
  - sanity-contract
  locator: precision-artifact-recovery/SKILL.md#L6-L46; accuracy-test-run/SKILL.md#L33-L92; references/case-contract.md#L1-L9
  note: 退出/回滚边界、证据保留与反例来自源契约；源仓无真实 dump/CSV 样本。
gaps: []
---
> **直接结论**：精度回归先确认固定问答/CEval 口径与 `status`/`conclusion` 分离，再冻结配置、生成与回收 problem dump、用绝对 msprobe 做 compare，最后由两套 verdict 实现之一给出保守结论；`COMPARE_COMPLETED_EVIDENCE_ONLY` 不等于精度 PASS。需要离线/在线 dump、compare 与证据冻结的完整工具契约时跳转 [msprobe-dump-compare-contract](msprobe-dump-compare-contract.md)；需要选验证口径时跳转 [accuracy-verification-ladder](accuracy-verification-ladder.md)；量化失败分诊跳转 [quantize-failure-triage](quantize-failure-triage.md)。

## 症状、口径与 status/conclusion 分离

**入口症状**：量化、FP8/格式转换、配置变更（并发、采样、服务参数）之后，固定问答或 CEval 指标下降、输出出现明显事实错误，或同一请求在不同运行间结果不一致。先区分两类问题：

1. **执行是否跑完（status）** 与 **模型答得对不对（conclusion）** 是独立字段。`accuracy-test-run` 的 `status` 可为 `SUCCESS`（推理+判分完成），而 `conclusion` 仍为 `FAIL`；汇总方必须读 `conclusion`，不得把 `status=SUCCESS` 当精度通过。（`accuracy-test-run/SKILL.md#L33-L43`、`#L89-L92`）
2. **快速 sanity 不等于完整精度结论**：`sglang-fixed-question-sanity-check` 要求每个 case 显式提供 `case_id`、prompt、API 类型和 rubric；先检查 endpoint 健康，再逐条发送有限请求。空 `choices`、空内容或无法解析的响应是 `RESPONSE_INVALID`，**不是语义 FAIL**；明确违反 rubric 为 FAIL，rubric 无法支持判断为 INCONCLUSIVE；任一 FAIL 使总体 FAIL，无 FAIL 但有 inconclusive 为 INCONCLUSIVE，全部通过才 PASS；输出必须声明这是固定问答 sanity，不得扩展为完整精度结论。（`sglang-fixed-question-sanity-check/references/case-contract.md#L1-L9`）

`accuracy-test-run` 的判分与防重复要点（`SKILL.md#L73-L92`）：

- 默认使用固定 6 题双语问题集（全部执行，不跳过；不在本卡复制题集内容），通过语义比对参考答案判定：PASS=核心信息一致（允许表达差异与适当补充、无事实错误）；FAIL=明显事实错误/与参考答案矛盾/完全无法回答；歧义 → `JUDGMENT_AMBIGUOUS`（NEEDS_AGENT，附完整问答与比对分析，禁猜）。
- 禁止用“输出是否包含某关键词”判分；每条记录 `judge_result` + 一句话 `judge_reason`。
- 推理结果写 `inference.json` 检查点，续跑跳过已完成用例；推理完整而判分缺失 = `JUDGMENT_PENDING`（NEEDS_AGENT，禁重复调用 API）；`raw.log` 逐条保留完整响应不截断；请求 `max_tokens=1024`、`temperature=0`、单请求超时 120s；尝试上限 3 次。
- 完整精度阶梯（smoke 采集/CEval/固定问答 sanity）见 [accuracy-verification-ladder](accuracy-verification-ladder.md)。

## 步骤一：冻结配置与校验证据

在改动任何复现参数前先冻结配置并留存可比较证据：

- **配置冻结 schema v2**（`precision-rca-config-freeze/scripts/freeze_config.py#L18-L102`）：必填 `model`、`request_kind`（`completions`|`chat_completions`）、`server_host`、`server_port`（正整数，拒绝 bool）、`launch_args`（字符串，可空）、`sampling`（对象）；prompt 来源必须恰好一个（`prompt`/`prompt_file`/`prompt_container_path` 或 `prompt_source`，后者含 `kind`∈`inline|local_file|container_file`、非空 `path_or_ref`、长度为 64 的 `sha256` 字符串，脚本仅检查 `len == 64` 不验证十六进制字符）；可选 `msprobe`（存在时 `config_path`/`task`/`level` 非空、`sha256` 长度为 64 的字符串（同样仅长度检查）、`selectors` 对象）与 `paths`（每项 `domain`∈`LOCAL|REMOTE_HOST|CONTAINER`、非空 `path`）。冻结输出 `schema_version: 2`，`config_sha256` 为紧凑 canonical JSON 的 SHA-256。
- **证据比较/归一化**（`precision-evidence-compare/scripts/compare_evidence.py#L18-L69`）：比较前忽略 `captured_at`、`updated_at`、`hostname`、`workspace_path`、`local_path`；排除 `password`、`token`、`secret`、`credential`、`private_key`、`prompt`；父键为 `sglang`/`sglang-kernel`/`revision`/`ref`/`version` 的字符串去掉 `.d\d{8}` 日期后缀；输出 `MATCH|MISMATCH`、投影哈希与差异路径列表。
- **golden 元数据只读校验**（`precision-golden-metadata-validate/SKILL.md#L6-L75`）：`path` 必须是本地绝对目录且含至少一个非 symlink 常规文件；`output` 必须位于 golden 目录之外；最多产出 256 条 `entries` 元数据（`entries_truncated` 标识截断）；不读取/复制 raw dump 正文、不跟随符号链接。错误码：`GOLDEN_PATH_NOT_ABSOLUTE`、`GOLDEN_NOT_DIRECTORY`、`GOLDEN_EMPTY`、`GOLDEN_READ_ERROR`、`OUTPUT_INSIDE_GOLDEN`、`OUTPUT_WRITE_ERROR`。**目录有效不等于 golden 数值正确。**

## 步骤二：生成 problem dump 与安全回收

- **离线 vLLM v1 dump 绑定**（`vllm-offline-precision-dump/references/offline-dump.md#L45-L78`）：冻结配置先校验 prompt 与 msprobe 配置字节 SHA-256；设 `VLLM_USE_V1=1`、`VLLM_ENABLE_V1_MULTIPROCESSING=0`、`TORCHDYNAMO_DISABLE=1`；由冻结 msprobe config 派生 effective config 只覆盖 `dump_path`；`driver_model` 优先 `llm.llm_engine._get_driver_model_for_cleanup()`，回退 `model_executor.driver_worker.model_runner.get_model()`；`debugger.start(model=driver_model(llm))` → `llm.generate` → finally `stop()/step()`；prompt 与生成文本只落 VQA JSONL，不打印、不写入 status/result/summary；raw dump 在容器内生成，由编排方回收。完整字段见 [msprobe-dump-compare-contract](msprobe-dump-compare-contract.md)。
- **SGLang online dump**（`sglang-online-problem-dump/scripts/run_online_dump.py#L35-L134`）：按 `gpu_count` 或 `--tp-size` × `--pp-size` 计算所需 GPU 数、空闲显存 ≥ `gpu_idle_memory_mib`（默认 1024）选卡，不足报 `GPU_IDLE_INSUFFICIENT`；启动一次性 server 并等健康检查；`chat_completions` 必须使用 `messages`，`completions` 用 `prompt`；每条 prompt 一次请求且响应数量必须一致（`INFERENCE_RESULT_COUNT_MISMATCH`）；dump 必须非空（`PROBLEM_DUMP_EMPTY`）；写 VQA 与 dump `manifest.json`；finally 停止 server；`server_ready`/`server_stopped`/`dump_file_count` 回传。
- **工件安全回收**（`precision-artifact-recovery/SKILL.md#L6-L46`）：从已传输的本地目录或 zip/tar 归档向**空的** `output` 展开；拒绝绝对路径/路径穿越归档成员、symlink 与不支持成员（`RECOVERY_ARCHIVE_INVALID`）；拒绝超出文件数/总字节数上限（`RECOVERY_LIMIT_EXCEEDED`）；结果为空报 `RECOVERY_EMPTY`；输出非空报 `RECOVERY_OUTPUT_NOT_EMPTY`；只返回 `schema_version/status/source/local_root/manifest/security` 元数据（文件数量、大小、相对路径、SHA-256），**不返回 raw 内容**；不负责 SSH/SCP、容器命令或 compare。

## 步骤三：msprobe compare 与 CSV 摘要

- `msprobe compare` 命令为 `<msprobe> compare -tp <problem> -gp <golden> -o <output_dir> [options...]`（`msprobe-compare/references/compare.md#L5-L53`）：
  - `auto` 模式要求输入为含 `rank*/dump.json` 的 **step 父目录**；直接传叶子 `dump.json` 会缩小比较范围、漏掉模块级差异；目录中存在多个 step 父目录时须由调用方解析清楚（本参考的 `resolve_compare_input_path` 要求恰好一个，否则失败）。
  - 必须使用采集并保存的绝对 msprobe 路径；`options_json` 为 JSON 字符串数组；manifest 限制文件清单/CSV/XLSX 报告与文本快照数量，不复制 raw dump。
  - 两套实现（pandas 全量转 CSV vs openpyxl 仅导出含 `Result`/`result` 列 sheet）的行为与错误码分叉见 [msprobe-dump-compare-contract](msprobe-dump-compare-contract.md)。
- **CSV 摘要**（`precision-compare-csv-summary/scripts/summarize_csv.py#L23-L70`）：CSV 必须包含 `Result` 或 `result` 列（否则 `INVALID_CSV_SCHEMA`）；空文件 `CSV_EMPTY`；输出 `row_count`、`result_counts`（空值记 `UNKNOWN`）与最多 10 条 `non_pass_samples`（取 `name|NPU Name|Bench Name`、`Max Diff|Max diff`、`Mean Diff|Mean diff`）。**摘要只给分布和非 pass 样本，不推断根因。** 退出码：0 成功、2 schema 错误、3 文件缺失/读取错误、4 输出写失败。

## 步骤四：verdict、rank coverage 与有界摘要

**两套 verdict 实现必须并列核对**（`classify_verdict.py#L9-L49` vs `render_summary.py#L23-L38`）：

| 维度 | `precision-rca-verdict-classify/scripts/classify_verdict.py` | `precision-rca-summary-report/scripts/render_summary.py` |
| --- | --- | --- |
| CRITICAL 步骤 | 7 个：step1-remote-precheck、step2-source-build-handoff、step3-rca-run-config、step3-pre-inference-evidence、step4-problem-dump、step5-golden-validate、step6-msprobe-compare | 同 7 个 |
| 阻断 `status` | 仅 `ABORTED`、`NEEDS_USER`、`NEEDS_AGENT` → `EVIDENCE_CHAIN_INTERRUPTED` | `FAIL`、`ABORTED`、`NEEDS_USER`、`NEEDS_AGENT` → `EVIDENCE_CHAIN_INTERRUPTED` |
| compare 成功 | `step6-msprobe-compare == SUCCESS` → `COMPARE_COMPLETED_EVIDENCE_ONLY` | 同 |
| 无 golden | `step5-golden-validate == SKIPPED` **或** `step6-msprobe-compare == SKIPPED` → `COMPARE_NOT_RUN_NO_GOLDEN` | 仅 `step5-golden-validate == SKIPPED` → `COMPARE_NOT_RUN_NO_GOLDEN` |
| 其他 | `WORKFLOW_INCOMPLETE` | `WORKFLOW_INCOMPLETE` |

注意：两者对 **`FAIL` 是否中断证据链**、**step6 SKIPPED 是否算无 golden** 的判断不同；若流程中出现 FAIL，不能假设两工具结论一致。`render_summary.py` 的 `verdict()` 只返回 verdict 字符串，**不返回 `blocked_steps`**（`blocked_steps` 仅由 `classify_verdict.py#L42-L44` 输出）；摘要报告中的 `gaps` 来自状态不在 `SUCCESS`/`SKIPPED` 的步骤，而不是阻断步骤清单。`classify_verdict` 的 `state.steps` 必须是非空对象，输入不合法退出码 2、输入不可读 3、输出写失败 4。

**摘要报告**（`render_summary.py#L23-L98`）：

- `world_size` 由 `launch_args` 中的 `--tp-size` 与 `--pp-size` 相乘得到（缺省各按 1）；`rank_coverage`：若环境变量 `MSPROBE_RANKS` 存在，解析为排序整数集合，等于 `range(world_size)` 才判 `FULL`，否则 `PARTIAL`；未提供时使用 `MSPROBE_RANK_COVERAGE`（默认 `UNSPECIFIED`）并给出 `expected`。
- `build_summary` 生成 `schema_version: rca.summary.v1`，含 `verdict`、`workflow_id`、`model`、`world_size`、`rank_coverage`、`evidence`（输出中键名含 path 或以 `/` 开头的字符串路径）、`gaps`（状态不在 `SUCCESS`/`SKIPPED` 的步骤）、`csv_summaries`。
- `render` 输出有界 Markdown 报告；当 verdict 为 `COMPARE_NOT_RUN_NO_GOLDEN` 时写入“未完成数值差异定位：未提供 golden dump。”；`Evidence Boundary` 声明只引用结构化状态、路径和有界 CSV 摘要，**不内嵌 prompt、raw dump、完整 compare 内容或凭据**。

## 退出标准、回滚与反例

- **退出标准**：任一 CRITICAL 步骤被阻断（`ABORTED`/`NEEDS_USER`/`NEEDS_AGENT`，以及按 `render_summary` 口径的 `FAIL`）→ 立即停止推进，输出 `EVIDENCE_CHAIN_INTERRUPTED`（仅 `classify_verdict` 同时返回 `blocked_steps`；`render_summary` 只返回 verdict 字符串，不提供 `blocked_steps`），保留现场与已冻结证据；`COMPARE_COMPLETED_EVIDENCE_ONLY` 仅表示对比证据完成，仍需人工/上层解读差异，不等同精度 PASS；缺少 golden 或被跳过时输出 `COMPARE_NOT_RUN_NO_GOLDEN`，不得伪造通过。
- **回滚**：恢复冻结配置中的模型/请求/服务参数与基线模型，清理本次容器与输出目录中的临时产物；不删除、覆盖已冻结证据、attempt 日志或原始 dump（回收工具只读 source、只写空 output）。
- **反例清单**：
  1. 用 `status=SUCCESS` 或 `COMPARE_COMPLETED_EVIDENCE_ONLY` 宣称精度达标；忽略 `classify_verdict` 与 `render_summary` 对 FAIL 的分叉。
  2. 把叶子 `dump.json` 传给 `msprobe compare`；或用 PATH/conda 推断 msprobe 而不是用采集到的绝对路径。
  3. 把 golden 目录“存在且非空”当作数值正确；或用开销/耗时/关键词代替语义判分。
  4. 把 `RESPONSE_INVALID` 当作模型语义 FAIL（应区分响应/结构异常与答案错误）；或把固定问答 sanity 的 PASS 扩展成完整精度结论。
  5. 回收时使用非空输出目录、接受路径穿越/symlink 归档成员，或把原始 dump 内容写进摘要/报告。
  6. 证据比较未剔除易变/敏感字段，导致主机名、路径、prompt 泄漏或假 MISMATCH。
- **未决条件**：源仓全部为契约与脚本级证据，无真实 dump/compare/CSV 样本；`world_size` 仅推导 `--tp-size * --pp-size`，未覆盖其他并行参数。
- 相关卡：[msprobe-dump-compare-contract](msprobe-dump-compare-contract.md)、[accuracy-verification-ladder](accuracy-verification-ladder.md)、[数值质量](../concepts/quantization/numerical-quality.md)。
