---
type: Guide
title: 模型正确性验证阶梯：冒烟问答 / 语义判分 / CEval / 固定问答 sanity
description: 区分多种输出正确性验证口径的定位、输入输出与误用边界：API 冒烟只确认服务返回非空文本；参考问答采集只固化原始回答与异常证据、不自动判分；固定 6 题语义比对与 CEval 选择题准确率；固定问答 sanity 使用显式 rubric；同时记录 status 与 conclusion 分离、禁止关键词判分、有限用例边界，以及源内默认值/命名冲突。
tags:
- task.validation
- task.testing
- topic.precision
- topic.tooling
- task.lookup
- topic.model_serving
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-24'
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
vendor: shared
hardware_binding: hardware_agnostic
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
  note: 各类口径定位与共同边界：status 与 conclusion 分离；固定问答 sanity 不得扩展为完整精度结论；冒烟/采集不得替代语义或数据集精度评测。
- id: smoke-collect-doc
  kind: doc
  section: 参考问答采集：accuracy-smoke-collect
  scope:
    platforms: any
  evidence:
  - smoke-skill-exec
  - smoke-upstream
  locator: accuracy-smoke-collect/SKILL.md#L151-L196; references/upstream-workflow.md#L22-L37
  note: 参考问答采集只固化原始回答、提取异常与画像覆盖证据，不自动判分；最终判定由评审方依据固定证据给出。画像 basic/generation/moe/deepseek/kernel/vlm 有不同覆盖语义：moe/deepseek 必须使用对应模型才算覆盖，未覆盖如实记录。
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
  note: 固定 6 题用例（不在本卡复制题面）全部执行不跳过；语义判分协议：核心信息与参考答案一致为 PASS，明显事实错误/矛盾/无法回答为 FAIL，无法判定记歧义并禁猜；每条记录 PASS/FAIL 与一句话理由，禁止以输出含/缺关键词判分。status 与 conclusion 独立：status 表示执行/判分状态，conclusion 表示全部 PASS 或任一 FAIL；消费方必须读 conclusion，不得把 status=SUCCESS 当精度通过。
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
  note: 数据集 JSONL 每行必含 origin_prompt（题目+选项）与 gold（A/B/C/D 单选）；选项提取顺序固定，不在调用侧另写变体；与 gold 严格比对；limit=0 全量、limit>0 取前 N 条（不随机采样）；accuracy = correct / total（total=0 时为 0.0）；服务整体不可达时所有题带 error、accuracy=0.0 必须如实上报，不得伪报 PASS 或吞掉 error。
- id: fixed-sanity
  kind: doc
  section: 固定问答 sanity：sglang-fixed-question-sanity-check
  scope:
    platforms: any
  evidence:
  - sanity-skill
  - sanity-contract
  locator: sglang-fixed-question-sanity-check/SKILL.md#L12-L40; references/case-contract.md#L1-L9
  note: 用例与 rubric 必须显式提供（case_id、prompt、API 类型与 rubric；rubric 优先确定性期望值、必须包含/禁止包含内容或明确语义条件）；只发送有限请求，不得自动扩大数据集、并发或改写 rubric；空 choices/空内容/无法解析响应记 RESPONSE_INVALID（不是语义 FAIL）；明确违反 rubric 记 FAIL；rubric 无法支持判断记 INCONCLUSIVE；任一 FAIL 总体 FAIL，无 FAIL 但有 inconclusive 总体 INCONCLUSIVE，全通过才 PASS；输出必须声明只是固定问答 sanity。
- id: api-smoke-doc
  kind: doc
  section: API 冒烟：探活与非空文本
  scope:
    platforms: any
  evidence:
  - api-smoke-doc
  - acc-smoke-doc
  locator: smoke-test/references/api-smoke-test.md#L16-L102; references/accuracy-smoke-test.md#L28-L36
  note: API 冒烟只确认服务能生成非空文本，不能当精度结论；优先 /v1/chat/completions，只有明确 404 或服务文档确认仅支持 legacy completions 时才尝试 /v1/completions；中文 prompt/JSON 用远端 JSON 文件 + curl --data-binary 发送，避免多层 shell 转义丢失；解析 choices[0].message.content，失败回退 choices[0].text；非空内容判 SUCCESS，模型名错误、空输出、HTTP 405 均写入结果与日志。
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
  note: 误用边界与源内默认值/命名冲突来自源文对照；无真实模型答案或精度数字。源内存在不同入口默认值漂移（如 API 冒烟默认 completions 与文档优先 chat、精度冒烟文档 6 题与采集默认 7 题/选中 6 条），引用时必须注明版本与口径，不能混用。
gaps: []
---
> **直接结论**：本卡按“API 冒烟探活 → 参考问答采集 → 固定 6 题语义判分 → CEval 数字/固定问答 sanity”区分正确性口径；它们不能互相替代，且执行 `status` 与精度 `conclusion` 必须分开读。若指标下降后需要定位根因，跳转 [precision-regression-msprobe-triage](precision-regression-msprobe-triage.md)；若遇到量化/转换失败，跳转 [quantize-failure-triage](quantize-failure-triage.md)；若需要全量基准 profile 驱动评测，跳转 [ais-bench-evaluate-profile](ais-bench-evaluate-profile.md)。

## 口径分层：从探活到固定问答 sanity

几条互补链路解决不同问题，不能互相替代（`status` 是执行态，`conclusion` 是精度判读，必须分开消费）：

| 口径 | 入口 | 回答的问题 | 是否自动判分 |
| --- | --- | --- | --- |
| API 冒烟 | `smoke-test` API 模板 | 服务能否返回非空文本 | 否（检查 HTTP/JSON/choices/content） |
| 精度冒烟采集 | `accuracy-smoke-collect` | 固定参考问答的模型回答与异常证据 | **否**，只固化原始回答与异常证据，由评审方审阅判定 |
| 固定问答语义测试 | `accuracy-test-run` | 6 题固定问题逐条语义 PASS/FAIL 与理由 | 语义判定规则固定，由评审方按规则执行；`status` 与 `conclusion` 分离 |
| CEval 选择题评测 | `ceval-accuracy-run` | 固定 JSONL 数据集的准确率数字与逐题证据 | 选项提取固定、`accuracy = correct / total` |
| 固定问答 sanity | `sglang-fixed-question-sanity-check` | 显式有限用例 + rubric 的基础正确性 | 结构化 PASS/FAIL/INCONCLUSIVE，必须声明只是 sanity |

共同原则：固定题集不得裁剪或偷偷换题；响应/提取异常与语义错误分开；任何报告只声明对应口径，不把冒烟或 sanity 当完整精度结论。（`accuracy-smoke-collect/SKILL.md#L18-L19`、`references/upstream-workflow.md#L22-L37`、`accuracy-test-run/SKILL.md#L29-L43`、`sglang-fixed-question-sanity-check/SKILL.md#L12-L40`）

## 参考问答采集：accuracy-smoke-collect

- **两段式职责**（`accuracy-smoke-collect/SKILL.md#L18-L19`、`#L151-L196`）：采集阶段按画像选例并逐题请求 `/v1/chat/completions`，记录原始回答、提取异常与请求/响应证据，**采集脚本没有判分逻辑**，不得自动输出 PASS/FAIL；判定阶段再根据固定证据给出最终结论。
- **画像覆盖**（`references/upstream-workflow.md#L22-L37`）：`basic` 只证明服务链路与 API 基础返回；`generation` 检查非空输出、finish reason 与字段完整；`moe`/`deepseek` 必须使用对应模型才算覆盖，没有模型就如实记录未覆盖、不伪装通过；`kernel` 需结合具体算子与模型路径判断，普通小模型不一定覆盖。覆盖不足时标 `PARTIAL` 并列出未覆盖画像；服务启停不在本能力内。
- **异常字段**：`extract_status` 区分 request_error、非 2xx（`http_<code>`）、`invalid_json`、`missing_choices`、`invalid_choice`、`empty_content`；`strip_thinking` 只取最后一个 `</think>` 之后的文本；解析阶段派生异常笔记但不给语义结论。

## 语义判分：accuracy-test-run

- **用例与请求**（`accuracy-test-run/SKILL.md#L29-L92`、`references/accuracy-test-run.md#L11-L65`）：默认用例集为固定 6 题（中英文混合；本卡不复制题集内容），全部执行不跳过；`question_set_path` 可给自定义同构用例集。`max_tokens=1024`、`temperature=0`，完整响应记入 `raw.log`（不截断）并写 `inference.json`（`actual_output` 完整保留）。
- **判分协议**（`references/accuracy-test-run.md#L31-L51`）：
  - PASS：核心信息与参考答案一致；允许表达不同与适当补充；不得有事实错误。
  - FAIL：明显事实错误、与参考答案矛盾、或完全无法回答。
  - 歧义（无法判定）：单独记待判状态，附完整问答与比对分析，**禁猜**。
  - 每条记录 `judge_result`（PASS|FAIL）+ 一句话 `judge_reason`；**禁止以输出含/缺某关键词决定 PASS**（语义比对，不是字符串匹配）。
  - `status` 与 `conclusion` 独立：`status` 表示推理/判分执行状态，`conclusion` 取 `PASS`（全部用例 PASS）或 `FAIL`（任一 FAIL）。消费方必须读 `conclusion`，不得把 `status=SUCCESS` 当精度通过。
  - 续跑：已有完整推理结果时可不重复调用 API，直接进入判分；判分缺失单独标记，避免无意义重复消耗 GPU。

## CEval 选择题评测：ceval-accuracy-run

- **契约**（`ceval-accuracy-run/SKILL.md#L16-L19`、`#L149-L153`、`references/upstream-workflow.md#L7-L31`）：数据集 JSONL 每行必含 `origin_prompt`（题目+选项）与 `gold`（A/B/C/D 单选）；`model` 必填，缺失以非零退出；缺失数据集同样非零退出。
- **执行与判分**：请求 `/v1/chat/completions`，采样参数固定 **`temperature=0.6`、`top_p=0.7`、`max_tokens=15000`**；响应先按 `</think>` 分割取最后一段。选项提取顺序固定，不在调用侧另写变体；与 `gold` 严格比对；`limit=0` 全量，`limit>0` 取前 N 条（不随机采样）；单题异常不中断整体，该题记 `correct=false` 并附 `error`。
- **汇总**：`accuracy = correct / total`（`total=0` 时为 `0.0`）；逐题结果含 origin_prompt/output/labels/golden/correct/error；默认 `profile=glm`；单请求超时默认 600s；服务整体不可达时所有题带 error、`accuracy=0.0`，必须如实上报，不得伪报 PASS 或吞掉 error。

## 固定问答 sanity：sglang-fixed-question-sanity-check

- 用例与 rubric 必须显式提供：每个 case 至少含 `case_id`、prompt、API 类型和 rubric；rubric 优先使用确定性期望值、必须包含/禁止包含内容或明确语义条件。执行前先检查 endpoint 健康，再逐条发送**有限**请求；不得自动扩大数据集、并发或改写 rubric。（`SKILL.md#L12-L40`、`references/case-contract.md#L1-L9`）
- 判定规则：空 `choices`、空内容或无法解析的响应 → `RESPONSE_INVALID`（**不是语义 FAIL**）；明确违反 rubric → FAIL；rubric 无法支持判断 → `INCONCLUSIVE`。总体：任一 FAIL → `FAIL`；无 FAIL 但存在 inconclusive → `INCONCLUSIVE`；全部通过才 `PASS`。输出必须声明这是固定问答 sanity，不得扩展为完整精度结论。
- 边界：凭据和敏感内容必须脱敏；默认不重试生成请求，明确网络瞬断最多重试一次并保留两次证据。

## API 冒烟：探活与非空文本

- 目标只是确认服务能生成非空文本；**优先 `/v1/chat/completions`**，只有明确 404 或服务文档确认只支持 legacy completions 时才尝试 `/v1/completions`。（`smoke-test/references/api-smoke-test.md#L16-L102`）
- 必须用远端 JSON 文件 + `curl -X POST --data-binary @file`，不得把中文 prompt/JSON 直接塞进一行 `curl -d "..."`（经过多层 shell 转义后可能丢失）。
- 模板参数：`messages=[{"role":"user","content":"你好，请简单介绍一下你自己。"}]`、`max_tokens=64`、`temperature=0.2`、`--max-time 60`；解析 `choices[0].message.content`，失败回退 `choices[0].text`；非空内容输出 `API_SMOKE_STATUS=SUCCESS` 且 `API_SMOKE_REASON=non_empty_content`；判据为 `HTTP_CODE=200` 且 `API_SMOKE_STATUS=SUCCESS`。模型名错误、空输出、HTTP 405 均写入结果与日志。
- API 冒烟结果不能当作精度结论；精度冒烟文档默认 6 题与采集脚本默认 7 题（basic 画像选中 6 条）存在命名/数量漂移，引用时必须注明版本/口径。

## 口径选择、反例与源内冲突

- **选型**：只探活 → API 冒烟；需要参考问答证据且要语义审阅 → accuracy-smoke-collect；需要固定 6 题 PASS/FAIL 与理由 → accuracy-test-run；需要固定选择题数据集 accuracy 数字 → ceval-accuracy-run；需要带显式 rubric 的有限 sanity → sglang-fixed-question-sanity-check。数值误差来源与量化原理跳转 [数值质量](../concepts/quantization/numerical-quality.md)；全量基准（accuracy/performance）的 profile 驱动契约跳转 [ais-bench-evaluate-profile](ais-bench-evaluate-profile.md)。
- **反例**：
  1. 用关键词判分替代语义比对；把 `status=SUCCESS` 当 `conclusion=PASS`；判分缺失时重复调用推理 API。
  2. 把 `RESPONSE_INVALID`（空 choices/空内容/解析失败）误判为模型答错；或用采集脚本自动输出 PASS/FAIL。
  3. 专项画像（moe/deepseek/kernel/vlm）没跑对应模型却报 `FULL`；把 `basic` 冒烟通过当成覆盖所有架构。
  4. CEval 调用侧自行重写选项提取、对 `limit>0` 做随机采样、或服务不可达时伪报 accuracy。
  5. 把 `sample_count`/固定题集随意增删却称为同一基准；在容器内用 `pip` 改变被测环境后再评测。
- **源内冲突与漂移（引用时必须注明版本/口径）**：API 冒烟默认入口（completions vs chat）与精度冒烟题数/脚本命名在不同来源中不一致；`accuracy-test-run` 脚本顶部要求替换环境变量，不可直接当无参 CLI 运行。
- **未决条件**：源仓无真实模型回答、评测分数或耗时数据；内部题集与评测资产仅保留来源定位（本卡不复制）。
