---
type: Guide
title: 模型正确性验证阶梯：冒烟问答 / 语义判分 / CEval / 固定问答 sanity
description: 区分四种输出正确性验证口径的定位、输入输出、判分协议与误用边界：accuracy-smoke-collect 只采集并固化 agent 判定、accuracy-test-run 固定 6 题语义比对、ceval-accuracy-run 选择题正则提取与 accuracy 汇总、sglang-fixed-question-sanity-check 显式 rubric；同时记录 status 与 conclusion 分离、检查点续跑、禁止关键词判分，以及源内默认值/命名冲突。
tags:
- task.validation
- task.testing
- topic.precision
- topic.tooling
- task.lookup
- topic.model_serving
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: smoke-skill-intro
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/accuracy-smoke-collect/SKILL.md#L18-L19
  role: primary
- key: smoke-skill-exec
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/accuracy-smoke-collect/SKILL.md#L151-L196
  role: primary
- key: smoke-upstream
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/accuracy-smoke-collect/references/upstream-workflow.md#L22-L37
  role: reference
- key: smoke-script-cases
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/accuracy-smoke-collect/scripts/run_accuracy_smoke.py#L23-L105
  role: implementation
- key: smoke-script-extract
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/accuracy-smoke-collect/scripts/run_accuracy_smoke.py#L122-L151
  role: implementation
- key: smoke-script-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/accuracy-smoke-collect/scripts/run_accuracy_smoke.py#L154-L186
  role: implementation
- key: smoke-script-main
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/accuracy-smoke-collect/scripts/run_accuracy_smoke.py#L267-L285
  role: implementation
- key: smoke-parse-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/accuracy-smoke-collect/scripts/parse_accuracy_smoke_result.py#L13-L71
  role: implementation
- key: atr-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/accuracy-test-run/SKILL.md#L29-L92
  role: primary
- key: atr-ref
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/accuracy-test-run/references/accuracy-test-run.md#L11-L65
  role: constraint
- key: atr-cases
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/accuracy-test-run/references/ACCURACY_TEST_CASES.md#L16-L60
  role: reference
- key: atr-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/accuracy-test-run/scripts/run_accuracy_test.py#L58-L139
  role: implementation
- key: ceval-skill-intro
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/ceval-accuracy-run/SKILL.md#L16-L19
  role: primary
- key: ceval-skill-notes
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/ceval-accuracy-run/SKILL.md#L149-L153
  role: constraint
- key: ceval-upstream
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/ceval-accuracy-run/references/upstream-workflow.md#L7-L31
  role: reference
- key: ceval-script-helpers
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/ceval-accuracy-run/scripts/run_ceval_accuracy.py#L57-L112
  role: implementation
- key: ceval-script-run
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/ceval-accuracy-run/scripts/run_ceval_accuracy.py#L112-L184
  role: implementation
- key: ceval-script-emit
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/ceval-accuracy-run/scripts/run_ceval_accuracy.py#L187-L213
  role: implementation
- key: sanity-skill
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-fixed-question-sanity-check/SKILL.md#L12-L40
  role: primary
- key: sanity-contract
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-fixed-question-sanity-check/references/case-contract.md#L1-L9
  role: constraint
- key: plan-script
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/smoke-test/scripts/plan.py#L21-L125
  role: implementation
- key: api-smoke-doc
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/smoke-test/references/api-smoke-test.md#L16-L102
  role: reference
- key: acc-smoke-doc
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/smoke-test/references/accuracy-smoke-test.md#L28-L36
  role: reference
aliases:
- 正确性验证阶梯
- accuracy smoke
- accuracy-test-run
- ceval-accuracy-run
- fixed question sanity
- 固定问答 sanity
- 精度冒烟
platforms:
- unknown
claims:
- id: ladder-overview
  kind: doc
  section: 口径分层：从探活到固定问答 sanity
  scope:
    platforms: any
  evidence:
  - smoke-skill-intro
  - smoke-upstream
  - atr-skill
  - sanity-skill
  - sanity-contract
  - ceval-skill-intro
  locator: accuracy-smoke-collect/SKILL.md#L18-L19; references/upstream-workflow.md#L22-L37; accuracy-test-run/SKILL.md#L29-L92; sglang-fixed-question-sanity-check/SKILL.md#L12-L40; references/case-contract.md#L1-L9; ceval-accuracy-run/SKILL.md#L16-L19
  note: 四类口径定位与共同边界：status 与 conclusion 分离；固定问答 sanity 不得扩展为完整精度结论。
- id: smoke-collect-doc
  kind: doc
  section: 参考问答采集：accuracy-smoke-collect
  scope:
    platforms: any
  evidence:
  - smoke-skill-exec
  - smoke-upstream
  locator: accuracy-smoke-collect/SKILL.md#L151-L196; references/upstream-workflow.md#L22-L37
  note: 只采集不判分、agent 审阅后再固化判定、画像覆盖语义来自 skill 与上游参考。
- id: smoke-collect-code
  kind: code
  section: 参考问答采集：accuracy-smoke-collect
  scope:
    platforms: any
  evidence:
  - smoke-script-cases
  - smoke-script-extract
  - smoke-script-run
  - smoke-script-main
  - smoke-parse-script
  locator: metax_atomic_skills/skills/accuracy-smoke-collect/scripts/run_accuracy_smoke.py#L23-L105; metax_atomic_skills/skills/accuracy-smoke-collect/scripts/run_accuracy_smoke.py#L122-L151; metax_atomic_skills/skills/accuracy-smoke-collect/scripts/run_accuracy_smoke.py#L154-L186; metax_atomic_skills/skills/accuracy-smoke-collect/scripts/run_accuracy_smoke.py#L267-L285; metax_atomic_skills/skills/accuracy-smoke-collect/scripts/parse_accuracy_smoke_result.py#L13-L71
  note: 默认用例/画像选择、strip_thinking、extract_status 枚举、coverage_status、agent_notes 与 service_model 空值 SKIPPED 均来自脚本。
- id: accuracy-test-doc
  kind: doc
  section: 语义判分：accuracy-test-run
  scope:
    platforms: any
  evidence:
  - atr-skill
  - atr-ref
  - atr-cases
  locator: accuracy-test-run/SKILL.md#L29-L92; references/accuracy-test-run.md#L11-L65; references/ACCURACY_TEST_CASES.md#L16-L60
  note: 6 题固定用例（不在本卡复制题面）、语义判分协议、status/conclusion 契约与续跑检查点来自 skill/参考。
- id: accuracy-test-code
  kind: code
  section: 语义判分：accuracy-test-run
  scope:
    platforms: any
  evidence:
  - atr-script
  locator: run_accuracy_test.py#L58-L139
  note: 请求参数（model=ACTIVE_MODEL_PATH、max_tokens=1024、temperature=0）、SSH+base64 执行、重试 3 次间隔 10s、raw.log 与 inference.json 落盘。
- id: ceval-doc
  kind: doc
  section: CEval 选择题评测：ceval-accuracy-run
  scope:
    platforms: any
  evidence:
  - ceval-skill-intro
  - ceval-skill-notes
  - ceval-upstream
  locator: metax_atomic_skills/skills/ceval-accuracy-run/SKILL.md#L16-L19; metax_atomic_skills/skills/ceval-accuracy-run/SKILL.md#L149-L153; metax_atomic_skills/skills/ceval-accuracy-run/references/upstream-workflow.md#L7-L31
  note: JSONL 契约、plan_only、选项提取顺序与 accuracy 公式来自 skill/上游参考。
- id: ceval-code
  kind: code
  section: CEval 选择题评测：ceval-accuracy-run
  scope:
    platforms: any
  evidence:
  - ceval-script-helpers
  - ceval-script-run
  - ceval-script-emit
  locator: metax_atomic_skills/skills/ceval-accuracy-run/scripts/run_ceval_accuracy.py#L57-L112; metax_atomic_skills/skills/ceval-accuracy-run/scripts/run_ceval_accuracy.py#L112-L184; metax_atomic_skills/skills/ceval-accuracy-run/scripts/run_ceval_accuracy.py#L187-L213
  note: 选项提取正则链、采样参数、线程池、单题异常容忍、产物命名与 stdout 字段来自脚本。
- id: fixed-sanity
  kind: doc
  section: 固定问答 sanity：sglang-fixed-question-sanity-check
  scope:
    platforms: any
  evidence:
  - sanity-skill
  - sanity-contract
  locator: sglang-fixed-question-sanity-check/SKILL.md#L12-L40; references/case-contract.md#L1-L9
  note: 显式用例与 rubric、健康检查、RESPONSE_INVALID 与语义 FAIL/INCONCLUSIVE 区分及总体结论规则。
- id: api-smoke-doc
  kind: doc
  section: API 冒烟与测试计划默认值
  scope:
    platforms: any
  evidence:
  - api-smoke-doc
  - acc-smoke-doc
  locator: smoke-test/references/api-smoke-test.md#L16-L102; references/accuracy-smoke-test.md#L28-L36
  note: API 冒烟模板优先 chat、远程 JSON + --data-binary、max_tokens=64/temp=0.2/max-time=60；精度冒烟文档默认 6 题表与脚本细节存在命名/数量漂移。
- id: api-smoke-code
  kind: code
  section: API 冒烟与测试计划默认值
  scope:
    platforms: any
  evidence:
  - plan-script
  locator: smoke-test/scripts/plan.py#L21-L125
  note: plan() 默认 prompt Hello/max_tokens 16/temperature 0/timeout 30/api completions；校验 base_url、api、数值范围与 NEED_USER 错误码。
- id: scope-and-counterexamples
  kind: doc
  section: 口径选择、反例与源内冲突
  scope:
    platforms: any
  evidence:
  - atr-skill
  - ceval-skill-intro
  - acc-smoke-doc
  locator: accuracy-test-run/SKILL.md#L29-L92; ceval-accuracy-run/SKILL.md#L16-L19; references/accuracy-smoke-test.md#L28-L36
  note: 误用边界与源内默认值/命名冲突来自源文对照；无真实模型答案或精度数字。
gaps: []
---
> **直接结论**：本卡按“API 冒烟探活 → 参考问答采集 → 固定 6 题语义判分 → CEval 数字/固定问答 sanity”区分正确性口径；它们不能互相替代，且执行 `status` 与精度 `conclusion` 必须分开读。若指标下降后需要定位根因，跳转 [precision-regression-msprobe-triage](precision-regression-msprobe-triage.md)；若遇到量化/转换失败，跳转 [quantize-failure-triage](quantize-failure-triage.md)；若需要全量基准 profile 驱动评测，跳转 [ais-bench-evaluate-profile](ais-bench-evaluate-profile.md)。

## 口径分层：从探活到固定问答 sanity

四条互补链路解决不同问题，不能互相替代（`status` 是执行态，`conclusion` 是精度判读，必须分开消费）：

| 口径 | 入口 | 回答的问题 | 是否自动判分 |
| --- | --- | --- | --- |
| API 冒烟 | `smoke-test` 的 `plan.py` / API 模板 | 服务能否返回非空文本 | 否（检查 HTTP/JSON/choices/content） |
| 精度冒烟采集 | `accuracy-smoke-collect` | 固定参考问答的模型回答与异常证据 | **否**，固定输出 `NEEDS_AGENT_REVIEW`，由 agent 审阅后固化 |
| 固定问答语义测试 | `accuracy-test-run` | 6 题固定问题逐条语义 PASS/FAIL 与理由 | 语义判定规则固定，判分由 agent 执行；`status` 与 `conclusion` 分离 |
| CEval 选择题评测 | `ceval-accuracy-run` | 固定 JSONL 数据集的准确率数字与逐题证据 | 选项提取固定、`accuracy = correct / total` |
| 固定问答 sanity | `sglang-fixed-question-sanity-check` | 显式有限用例 + rubric 的基础正确性 | 结构化 PASS/FAIL/INCONCLUSIVE，必须声明只是 sanity |

共同原则：固定题集不得裁剪或偷偷换题；响应/提取异常与语义错误分开；任何报告只声明对应口径，不把冒烟或 sanity 当完整精度结论。（`accuracy-smoke-collect/SKILL.md#L18-L19`、`references/upstream-workflow.md#L22-L37`、`accuracy-test-run/SKILL.md#L29-L43`、`sglang-fixed-question-sanity-check/SKILL.md#L12-L40`）

## 参考问答采集：accuracy-smoke-collect

**两段式职责**（`accuracy-smoke-collect/SKILL.md#L18-L19`、`#L151-L196`）：

1. 采集：按画像选例 → 逐题 POST `/v1/chat/completions` → 提取回答（含 `</think>` 时只取最后一个之后）→ 写 `cases.jsonl` 与逐题 request/response 文件 → 固定输出 `ACCURACY_SMOKE_STATUS=NEEDS_AGENT_REVIEW`。**采集脚本没有判分逻辑**，防的是“脚本替 agent 判断对错”。
2. 固化：`parse_accuracy_smoke_result.py parse` 接收 `--agent-judgement`（`SUCCESS|FAIL|NEEDS_AGENT`）与 `--agent-reason`，合并 coverage 与自动派生的 `agent_notes` 写出最终 JSON。

脚本细节（`run_accuracy_smoke.py#L23-L105`、`#L122-L151`、`#L154-L186`、`#L267-L285`、`parse_accuracy_smoke_result.py#L13-L71`）：

- 画像集合：`basic`、`generation`、`moe`、`deepseek`、`kernel`、`vlm`；专项画像集合为 `{moe, deepseek, kernel, vlm}`。用例 `profiles` 与请求 profiles 有交集即选中；无交集回退到 `profiles` 含 `basic` 的用例。
- 内置 `DEFAULT_CASES` 共 7 条：6 条 `basic+generation` 问答（英/中混合，围绕华盛顿/巴黎/器官/上海经济/北京/人物）加 1 条 `generation-format`（profiles 含 `generation/kernel/moe/deepseek`）；默认 `validation_profiles=basic` 时选中 6 条。每条 `max_tokens` 默认 2048（用例字段优先；CLI `--max-tokens` 默认 128）。
- 请求参数：`model=service_model`、`messages=[{role:user, content: prompt}]`、`temperature` 默认 0、`timeout_seconds` 默认 60；`service_model` 为空 → 输出 `SKIPPED`、`coverage_status=NONE`、`total=0`、退出码 0（预期跳过，不是错误）。
- `strip_thinking`：`answer.lower().rfind("</think>")`，取最后标记之后并 strip；无标记则返回原回答 strip。
- `extract_status` 枚举：`ok`、`request_error`（连接异常）、`http_<code>`（非 2xx）、`invalid_json`、`missing_choices`、`invalid_choice`、`empty_content`；`http_code` 缺省记 `000`；非 ok 时保留 `raw_answer` 前 500 字符。
- `coverage_status`：`required = profiles ∩ SPECIALIZED_PROFILES`；若 `missing_profiles` 非空 → `PARTIAL`（附“未覆盖专项画像: ...”）；若 required 非空且 `selected_profile` 不在 required → `PARTIAL`（附“实际模型画像未覆盖: ...”）；否则 `FULL`。
- 标准输出含 `ACCURACY_SMOKE_STATUS/COVERAGE_STATUS/ACCURACY_SMOKE_TOTAL`、逐题 `ACCURACY_CASE_BEGIN/END` 块（CASE_ID/HTTP_CODE/EXTRACT_STATUS/PROMPT/REFERENCE_ANSWER/ANSWER）与产物路径。
- 解析脚本 `parse_accuracy_smoke_result.py`：从 cases.jsonl 再 strip thinking；自动 notes：HTTP_CODE != 200、EXTRACT_STATUS 存在且 != ok、空答案、答案含 `????`（疑似编码损坏）；`coverage_status == PARTIAL` 且 note 非空时追加 coverage note；无 cases 且未 `--allow-empty` 报错。**解析脚本会再次 strip thinking 并派生异常笔记，不自行给出语义结论。**
- 上游画像语义（`references/upstream-workflow.md#L22-L37`）：`basic` 只证明服务链路与 API 基础返回；`generation` 检查非空输出、finish reason 与字段完整；`moe`/`deepseek` 必须使用对应模型才算覆盖，没有模型就如实记录未覆盖、不伪装通过；`kernel` 需结合具体算子与模型路径判断，普通小模型不一定覆盖。服务启停不在本能力内。

## 语义判分：accuracy-test-run

**用例与请求**（`accuracy-test-run/SKILL.md#L29-L92`、`references/accuracy-test-run.md#L11-L65`、`scripts/run_accuracy_test.py#L58-L139`）：

- 默认用例集为固定 6 题（中英文混合；题面与参考答案在 `references/ACCURACY_TEST_CASES.md`，全部执行不跳过；本卡不复制题集内容）。`question_set_path` 可给自定义同构用例集。
- 推理经远端 SSH 以“数据 base64 + 代码 base64”双层编码执行，禁止把用例文本直接 f-string 内插（中文弯引号会导致 SyntaxError）；`curl` 以参数列表传给 `subprocess`，避免 shell 解析。`model` 字段取磁盘 `model_path`（vLLM 以路径为模型 ID）；`max_tokens=1024`、`temperature=0`，单请求超时 120s；脚本内 `MAX_RETRIES=3`、`RETRY_DELAY=10` 秒，返回最后一次结果。
- 每条请求的完整响应记入 `raw.log`（`=== Case <id> ===` 分隔，不截断；脚本在采集结束时统一写出）；推理完成后写 `inference.json`（含 `started_at/completed_at/active_model_path/cases`，`actual_output` 完整不截断）。

**判分协议**（`references/accuracy-test-run.md#L31-L51`）：

- PASS：核心信息与参考答案一致；允许表达不同与适当补充；不得有事实错误。
- FAIL：明显事实错误、与参考答案矛盾、或完全无法回答。
- 歧义（无法判定）：`JUDGMENT_AMBIGUOUS`（NEEDS_AGENT），附完整问答与比对分析，禁猜。
- 每条记录 `judge_result`（PASS|FAIL）+ 一句话 `judge_reason`；**禁止以输出含/缺某关键词决定 PASS**（语义比对，不是字符串匹配）。
- `status` 与 `conclusion` 独立：`status` 取 `SUCCESS`（推理+判分完成，无论结论）/ `FAIL`（推理失败可重试）/ `FATAL`（硬故障或超 3 次）/ `NEEDS_AGENT`（判分待续）；`conclusion` 取 `PASS`（全部用例 PASS）/ `FAIL`（任一 FAIL）。消费方必须读 `conclusion`，不得把 `status=SUCCESS` 当精度通过。
- 续跑：`inference.json` 完整则跳过推理直接判分；推理完整但判分缺失 → `JUDGMENT_PENDING`（NEEDS_AGENT，禁重复调用 API）；重复消耗 GPU 的重跑需用户确认；尝试上限 3 次（超限 `INFERENCE_HARD_FAILURE`/FATAL）。

## CEval 选择题评测：ceval-accuracy-run

**契约与执行**（`ceval-accuracy-run/SKILL.md#L16-L19`、`#L149-L153`、`references/upstream-workflow.md#L7-L31`、`scripts/run_ceval_accuracy.py#L57-L112`、`#L112-L184`、`#L187-L213`）：

- 数据集 JSONL 每行必含 `origin_prompt`（题目+选项）与 `gold`（A/B/C/D 单选）；`test_jsonl` 解析顺序：显式参数 → `<work_dir>/.workflow_env` 的 `CEVAL_TEST_JSONL` → `<work_dir>/datasets/ceval_val_cmcc.jsonl`。`model` 必填（`--model` 或 `CEVAL_MODEL_PATH`），缺失以非零退出；缺失数据集同样非零退出。
- `plan_only` 发送 0 个请求，只统计题目数并产出 `ceval_status=PLANNED`、`accuracy=null`、`correct=null`（写出日志与 summary；退出码 0）。
- 真实执行：`/v1/chat/completions`，采样参数固定 **`temperature=0.6`、`top_p=0.7`、`max_tokens=15000`**；响应先 `extract_after_think`（按 `</think>` 分割取最后一段 strip）。
- 选项提取 `first_option_postprocess` 固定顺序，不在调用侧重写：先 `re.sub(r"([a-zA-Z])\s+([a-zA-Z])", r"\1\2", text)` 合并被空白隔开的字母；字符清洗只保留中文、`A-D/a-d` 与指定中英文标点（其余替换为空格）；依次匹配 4 条正则——① `(?<![a-zA-Z])(?:答案|正确选项)[为是：:]\s*([ABCD])(?![a-zA-Z])`，② `\boxed{([ABCD])}`，③ 括号包裹（`()[]〔〕【】《》〈〉「」`），④ 句末标点（`。！？；;`）后跟选项、可选“选项”；全部未命中则从清洗文本**末尾倒序**找第一个 A-D 字符；仍无返回空串。
- 与 `gold` 严格比对；`limit=0` 全量，`limit>0` 取前 N 条（不随机采样）；`ThreadPoolExecutor(max_workers=batch_size)`（默认 4）并发；单题异常不中断整体，该题记 `correct=false`、`output=""`、`labels=""` 并附 `error`。结果按 index 排序。
- `accuracy = correct / total`（`total=0` 时为 `0.0`）；逐题结果写 `ceval-<profile>-<commit>-bs<batch_size>.json`（含 origin_prompt/output/labels/golden/correct/error）；summary 与 log 写 JSON；stdout 输出 `CEVAL_STATUS/TOTAL/LIMIT/CORRECT/ACCURACY(6 位小数)/RESULT_JSON/SUMMARY_JSON`（PLANNED 时 CORRECT/ACCURACY 为空串）。
- 默认 `profile=glm`（可用环境变量或 `--profile` 覆盖）；单请求超时默认 600s；结果文件较大时由调用方治理。服务整体不可达时所有题带 error、`accuracy=0.0`，必须如实上报，不得伪报 PASS 或吞掉 error。
- 上游编排参考（非本能力职责）：每合入 10 个 commit 触发一次 GLM 画像 CEval，默认截断 100 条；每 100 个 commit 全量；触发时机与是否合入的决策不在本能力内。

## 固定问答 sanity：sglang-fixed-question-sanity-check

- 用例与 rubric 必须显式提供：每个 case 至少含 `case_id`、prompt、API 类型和 rubric；rubric 优先使用确定性期望值、必须包含/禁止包含内容或明确语义条件。执行前先检查 endpoint 健康，再逐条发送**有限**请求；不得自动扩大数据集、并发或改写 rubric。（`SKILL.md#L12-L40`、`references/case-contract.md#L1-L9`）
- 判定规则：空 `choices`、空内容或无法解析的响应 → `RESPONSE_INVALID`（**不是语义 FAIL**）；明确违反 rubric → FAIL；rubric 无法支持判断 → `INCONCLUSIVE`（错误码 `JUDGMENT_INCONCLUSIVE`）。总体：任一 FAIL → `FAIL`；无 FAIL 但存在 inconclusive → `INCONCLUSIVE`；全部通过才 `PASS`。输出必须声明这是固定问答 sanity，不得扩展为完整精度结论。
- 错误码：`INVALID_INPUT`（endpoint/模型/用例/rubric 无效）、`ENDPOINT_UNHEALTHY`（执行前健康检查失败）、`REQUEST_FAILED`、`RESPONSE_INVALID`、`JUDGMENT_INCONCLUSIVE`、`EVIDENCE_INCOMPLETE`；`timeout_ms=600000`；默认不重试生成请求，明确网络瞬断最多重试一次并保留两次证据；凭据和敏感内容必须脱敏。

## API 冒烟与测试计划默认值

**`smoke-test/scripts/plan.py`（计划生成，不实际执行）**（`plan.py#L21-L125`）：

- 函数 `plan(base_url, model, prompt="Hello", max_tokens=16, temperature=0, timeout_seconds=30, api="completions", verify_alive=True)`；参数非法返回 `status: NEED_USER`（源码拼写，非 `NEEDS_USER`）与错误码 `MISSING_ARGUMENT`、`INVALID_API`、`INVALID_BASE_URL`（必须 `http://` 或 `https://`）、`INVALID_TIMEOUT`（整数 ≥1）、`INVALID_MAX_TOKENS`（整数 ≥1）、`INVALID_TEMPERATURE`（[0,2] 浮点）。
- `api=chat`：payload `{model, messages:[{role:user, content:prompt}], max_tokens, temperature}`，路径 `/v1/chat/completions`，输出判定键 `assistant_content_present`；`api=completions`：payload `{model, prompt, max_tokens, temperature}`，路径 `/v1/completions`，判定键 `text_present`。
- 生成 `curl -sf --max-time <timeout>` POST 命令；`checks` 含 `require_http_2xx/require_json_object/require_choices/require_output_text`；`passed_criteria=[f"{api}_http_2xx", "json_object", "choices_present", output_key]`；`verify_alive=true` 追加 `GET /v1/models` 的 alive 检查与 `service_alive` 条件。

**API 冒烟文档模板**（`smoke-test/references/api-smoke-test.md#L16-L102`）：

- 目标只是确认服务能生成非空文本；**优先 `/v1/chat/completions`**，只有明确 404 或服务文档确认只支持 legacy completions 时才尝试 `/v1/completions`。
- 必须用远端 JSON 文件 + `curl -X POST --data-binary @file`，不得把中文 prompt/JSON 直接塞进一行 `curl -d "..."`（经过 PowerShell/SSH/远端 shell 多层转义后 `-d` 可能丢失，服务收到 GET）。
- 模板参数：`messages=[{"role":"user","content":"你好，请简单介绍一下你自己。"}]`、`max_tokens=64`、`temperature=0.2`、`--max-time 60`；解析 `choices[0].message.content`，失败回退 `choices[0].text`；非空内容输出 `API_SMOKE_STATUS=SUCCESS` 且 `API_SMOKE_REASON=non_empty_content`；判据为 `HTTP_CODE=200` 且 `API_SMOKE_STATUS=SUCCESS`。模型名错误、空输出、HTTP 405 均写入 result 与日志。

## 口径选择、反例与源内冲突

- **选型**：只探活 → API 冒烟；需要参考问答证据且要 agent 语义审阅 → accuracy-smoke-collect；需要固定 6 题 PASS/FAIL 与理由 → accuracy-test-run；需要固定选择题数据集 accuracy 数字 → ceval-accuracy-run；需要带显式 rubric 的有限 sanity → sglang-fixed-question-sanity-check。数值误差来源与量化原理跳转 [数值质量](../concepts/quantization/numerical-quality.md)；全量基准（accuracy/performance）的 profile 驱动契约跳转 [ais-bench-evaluate-profile](ais-bench-evaluate-profile.md)。
- **反例**：
  1. 用关键词判分替代语义比对；把 `status=SUCCESS` 当 `conclusion=PASS`；判分缺失时重复调用推理 API。
  2. 把 `RESPONSE_INVALID`（空 choices/空内容/解析失败）误判为模型答错；或用 `accuracy-smoke-collect` 的脚本自动输出 PASS/FAIL。
  3. 专项画像（moe/deepseek/kernel/vlm）没跑对应模型却报 `FULL`；把 `basic` 冒烟通过当成覆盖所有架构。
  4. CEval 调用侧自行重写选项提取、对 `limit>0` 做随机采样、或服务不可达时伪报 accuracy。
  5. 把 `sample_count`/固定题集随意增删却称为同一基准；在容器内用 `pip` 改变被测环境后再评测。
- **源内冲突与漂移（引用时必须注明版本/口径）**：
  1. `smoke-test/scripts/plan.py` 默认 `api=completions`，而 `references/api-smoke-test.md` 要求优先 `chat/completions` 且用 `--data-binary` 模板；两者默认值不同。
  2. `references/accuracy-smoke-test.md` 只列 6 条默认用例、写 `ACCURACY_TOTAL=6` 且提到 `parse_accuracy_result.py`；`accuracy-smoke-collect` 的脚本 `DEFAULT_CASES` 实际有 7 条（basic 画像选中 6 条）、字段名为 `ACCURACY_SMOKE_TOTAL`、解析脚本名为 `parse_accuracy_smoke_result.py`。
  3. CLI 默认 `--max-tokens 128` 与用例内 `max_tokens=2048`、文档“max_tokens 固定 2048”并存；实际请求取用例字段优先于 CLI。
  4. `accuracy-test-run` 的 `SKILL.md` 描述脚本与参考同构，但脚本顶部要求 agent 手动替换 `API_ENDPOINT`/`ACTIVE_MODEL_PATH`/`WORK_DIR`/`SSH_SCRIPT` 四个变量；不可直接当无参 CLI 运行。
- **未决条件**：源仓无真实模型回答、评测分数或耗时数据；内部题集与评测资产仅保留来源定位（本卡不复制）。
