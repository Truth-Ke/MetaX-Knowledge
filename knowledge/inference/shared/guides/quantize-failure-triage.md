---
type: Guide
title: LLMC / LightCompress 量化失败 triage：预量化输入、架构不支持与 OOM(SIGKILL) 特征
description: 通用部分：LightCompress/transformers 量化失败分诊——错误词表与 PENDING 登记契约、ERR-001 架构不支持（FATAL，禁容器内升级 transformers）、ERR-002 预量化输入（FP8 转 BF16 后重入；AWQ/GPTQ FATAL）、ERR-003 exitcode -9/SIGKILL 或 rendezvous 60s 超时=内存耗尽、未知错误转人工；含处置闭环与反例。
tags:
- task.debugging
- task.validation
- topic.debugging
- topic.quantization
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: known-err1
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/error-kb/KNOWN_ERRORS.md#L14-L73
  role: reference
- key: known-err2
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/error-kb/KNOWN_ERRORS.md#L76-L191
  role: reference
- key: known-err3
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/error-kb/KNOWN_ERRORS.md#L195-L295
  role: reference
- key: pending-errors
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/error-kb/PENDING_ERRORS.md#L1-L43
  role: constraint
- key: kb-collection-note
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/error-kb/收编说明.md#L1-L17
  role: constraint
- key: quantize-run-fail
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/references/quantize-run.md#L76-L146
  role: constraint
- key: llmc-skill-exec
  resource: sources/evidence/agent4kernel-quant/manifest.tsv
  observation: obs-agent4kernel-quant-manifest-20261221
  locator: metax_atomic_skills/skills/llmc-quantize-run/SKILL.md#L143-L162
  role: primary
aliases:
- 量化失败分诊
- quantize failure triage
- ERR-001
- ERR-002
- ERR-003
- SIGKILL 量化
- 预量化输入
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: error-kb-contract
  kind: doc
  section: 错误词表与分诊顺序
  scope:
    platforms: any
  evidence:
  - kb-collection-note
  - pending-errors
  - quantize-run-fail
  - llmc-skill-exec
  locator: error-kb/收编说明.md#L1-L17; error-kb/PENDING_ERRORS.md#L1-L43; references/quantize-run.md#L76-L146; llmc-quantize-run/SKILL.md#L143-L162
  note: 词表只读/PENDING 登记格式/四处置闭环与匹配顺序来自收编说明、PENDING 模板与命令级参考。
- id: err-001-architecture
  kind: doc
  section: ERR-001：Transformers 不支持模型架构（FATAL）
  scope:
    platforms: any
  evidence:
  - known-err1
  locator: error-kb/KNOWN_ERRORS.md#L14-L73
  note: 错误特征、根因与处置流程来自 KNOWN_ERRORS ERR-001；错误特征要求 KeyError 与 does not recognize this architecture 两行顺序紧邻；示例日志中的镜像版本与具体模型架构名视为版本相关示例，未复制原始日志。
- id: err-002-prequantized
  kind: doc
  section: ERR-002：模型已预量化（按格式分流）
  scope:
    platforms: any
  evidence:
  - known-err2
  locator: error-kb/KNOWN_ERRORS.md#L76-L191
  note: FP8 与 AWQ/GPTQ 两类处置、config.json 预判字段与 c 系列跨步骤路由来自 KNOWN_ERRORS ERR-002；收编勘误明确由 llmc-quantize-run 返回 NEEDS_USER 路由。
- id: err-003-oom
  kind: doc
  section: ERR-003：SIGKILL 与 rendezvous 超时（内存不足，FATAL）
  scope:
    platforms: any
  evidence:
  - known-err3
  locator: error-kb/KNOWN_ERRORS.md#L195-L295
  note: 两种日志模式、根因解释、SSH 附带现象与内存估算经验式来自 KNOWN_ERRORS ERR-003；经验式不是测量值。
- id: unknown-and-counterexamples
  kind: doc
  section: 未知错误、PENDING 登记与反例
  scope:
    platforms: any
  evidence:
  - pending-errors
  - quantize-run-fail
  locator: error-kb/PENDING_ERRORS.md#L1-L43; references/quantize-run.md#L76-L146
  note: 未知错误 NEEDS_AGENT 处理、PENDING 模板与词表未覆盖禁猜处置来自源模板与参考。
gaps: []
---
> **直接结论**：量化失败先按固定顺序匹配（GPU ioctl 超时 → `KNOWN_ERRORS` 条目 → `UNKNOWN_QUANT_ERROR`），只有命中明确的 `FAIL` 条目才在 `attempts≤3` 内重试；ERR-001 架构不支持与 ERR-003 SIGKILL/rendezvous 内存耗尽都是 FATAL，ERR-002 预量化按 FP8 转 BF16 路由或 AWQ/GPTQ 拒绝。需要容器执行、选卡与换卡操作细节时跳转 [maca-quantize-container-run](../../../metax/maca/guides/maca-quantize-container-run.md)；需要 FP8→BF16 转换契约时跳转 [fp8-bf16-conversion-deepseek](fp8-bf16-conversion-deepseek.md)；量化配置/校准与成功标志跳转 [llmc-lightcompress-w8a8-quantization](llmc-lightcompress-w8a8-quantization.md)。

## 错误词表与分诊顺序

`llmc-quantize-run` 使用人工维护的错误知识库（`references/error-kb/`）：`KNOWN_ERRORS.md` 只读由人工维护，Agent 不写入；遇到未收录的新报错时，Agent 在**运行工作区**的 `PENDING_ERRORS.md` 副本末尾追加 `PERR-<序号>` 条目，补全时间、工作流 ID、模型、量化镜像、算法/精度、错误特征原文（保留 `[rankN]:` 前缀且不截断 Traceback）与完整日志路径，**根本原因与处置建议留空**，由人工分析后补全并移入 `KNOWN_ERRORS.md`；收编基线件只读、不回写。（`收编说明.md#L5-L17`、`PENDING_ERRORS.md#L1-L43`）

每条 `KNOWN_ERRORS.md` 记录格式为：**错误特征**（日志匹配模式）→ **根本原因** → **处置方式**（`FATAL` / `FAIL` / `换卡重试` / `忽略继续`）。收编勘误（冲突时以勘误和 skill 契约为准）：

1. “换卡重试”必须经 `gpu_swap_count≤3` 记账，词表条目不得绕过计数（设备侧换卡流程见 [maca-quantize-container-run](../../../metax/maca/guides/maca-quantize-container-run.md)）。
2. ERR-002 的 FP8 处置属于编排级跨步骤路由：`llmc-quantize-run` 命中时返回 `NEEDS_USER`（`ERROR_KB_REROUTE`）并附条目号与路由建议，不在 skill 内自动跨步骤执行。
3. 原始日志路径引用如 `$WORK_DIR/q-step6_quantize.error.log` 在本流程中对应 attempt 级留档 `q-step6_quantize.error.attempt-<N>.log`（历次保留不覆盖）。

**失败匹配顺序（首中即止）**（`quantize-run-fail`、`llmc-skill-exec`）：

1. 日志出现 GPU ioctl 队列超时特征 → 换卡分支；
2. 逐条匹配 `KNOWN_ERRORS.md` 的 `### 错误特征` → 按条目处置；
3. 未命中任何条目 → `UNKNOWN_QUANT_ERROR`（NEEDS_AGENT，禁猜测处置）。

词表四处置闭环：`FATAL` → 按条目流程拉日志、写诊断后返回 `FATAL`（`ERROR_KB_FATAL_MATCH`）；`FAIL` → `QUANT_FAILED`（瞬时，计入 attempts，≤3 内重试，重试前必先终止旧进程并清理半成品）；`换卡重试` → 走换卡流程且必经 `gpu_swap_count` 记账；`忽略继续` → 只豁免条目显式列出的特征（如 `destroy_process_group() was not called`、`ProcessGroupNCCL ... barrier` 类清理/警告），不改变其他判定；含跨步骤路由（ERR-002 FP8）→ `NEEDS_USER` 附条目号与路由建议（转 [fp8-bf16-conversion-deepseek](fp8-bf16-conversion-deepseek.md)）。`llmc-quantize-run` 的终止判定顺序为：先查完整日志错误特征（成功标志之后出现同样判失败）→ 再确认 5 个成功标志 → 最后过产物完整性验证；三者全过才 `SUCCESS`。

## ERR-001：Transformers 不支持模型架构（FATAL）

- **处置方式**：FATAL — 返回用户，不重试，不换卡，**严禁在容器内 `pip install --upgrade transformers`**（容器环境保护原则禁止修改依赖）。
- **错误特征**：日志中**顺序紧邻**出现以下两行（`KNOWN_ERRORS.md#L18-L24`）：
  - `KeyError: '<model_type>'`
  - `ValueError: The checkpoint you are trying to load has model type \`<model_type>\` but Transformers does not recognize this architecture.`
  - 示例日志中 `<model_type>` 为某个具体 MoE 架构标识，并伴随 `transformers` 内部 `CONFIG_MAPPING[config_dict["model_type"]]` 的 Traceback；真正的判断依据是 `KeyError: '<type>'` 与 `ValueError: does not recognize this architecture` **顺序紧邻**出现，而非只匹配某个模型名或仅同时出现在日志任意位置。（`KNOWN_ERRORS.md#L14-L49`）
- **根本原因**：量化容器内 `transformers` 版本过旧，尚未内置对该模型架构的支持。虽然日志自身会建议升级 `transformers`，但容器环境保护原则禁止在容器内修改依赖。
- **处置流程**（`KNOWN_ERRORS.md#L51-L72`）：
  1. 立即停止，不重试、不换卡，严禁升级容器内 `transformers`。
  2. 拉取完整容器日志到 attempt 级本地错误日志。
  3. 在 `result.json` 的 `error` 字段写入：架构不支持错误（含 `<model_type>`）、从日志提取的 `ValueError` 原文一行、量化镜像名、建议（更换包含更新版 `transformers` 的量化镜像，或确认官方镜像已支持后以 `WORKFLOW_ID` 续跑）。
  4. 返回 `FATAL`，终止工作流。
- **无害提示（不要误判）**：`ProcessGroupNCCL` 的 `using GPU 0 to perform barrier` 警告、tokenizer regex 警告、进程异常退出后的 `destroy_process_group() was not called` 清理警告均可忽略；只有 `KeyError` + `does not recognize this architecture` 两行顺序紧邻的组合才是本条目判据。

## ERR-002：模型已预量化（按格式分流）

- **处置方式**：FP8 → 转 c 系列步骤把 FP8 转换为 BF16 后重新量化（不直接 FATAL）；AWQ / GPTQ / 其他整数量化 → FATAL，返回用户，不重试，不换卡。
- **覆盖场景**：下载到的模型本身已经是量化版本；LightCompress 需要 BF16/FP16 浮点权重作为量化输入，而该模型权重已被量化存储。FP8 可通过转换恢复为 BF16 继续量化；AWQ/GPTQ 等没有对应转换路径。（`KNOWN_ERRORS.md#L76-L92`）
- **错误特征（任意一行）**：
  - FP8 模型加载时提示算力门限不足（日志含 `ValueError: FP8 quantized models is only supported on GPUs with compute capability >= 8.9 ... actual = ...`）；
  - `ImportError: Loading an AWQ quantized model requires auto-awq library`；
  - `ImportError: Loading a GPTQ quantized model requires ...`；
  - `ValueError: The model you are trying to load is ... quantized with ...`。
- **量化前预判**（读取原始模型 `config.json`，`#L94-L118`）：
  - `quantization_config` 字段存在通常说明模型已预量化；关注子字段 `quant_type` / `quant_method`（量化格式；可量化模型应不存在该字段/块）与 `bits`。示例 `"quantization_config": {"quant_type": "fp8", ...}` → 已量化，不可直接作为量化输入。
  - `torch_dtype` 字段：`"bfloat16"` 或 `"float16"` 为浮点权重，可以量化；`"float8_e4m3fn"` 等 fp8 类型为已量化存储，不可直接量化；其他整数类型需结合 `quantization_config` 判断。若无 `quantization_config` 且 dtype 为浮点，则作为标准基础模型可量化。
- **处置流程**（`#L157-L191`）：
  - **FP8**：停止当前量化，不重试、不换卡；拉取完整日志；转入 c 系列：`c-step0` 检测模型格式确认为 FP8 → `c-step1` 拉取转换镜像 → `c-step2` 启动转换容器 → `c-step3` 执行 FP8→BF16 转换产出转换后模型路径；随后以转换后的 BF16 模型为输入**从 q-step4 重新开始**量化工作流。在 `llmc-quantize-run` 中仅返回 `NEEDS_USER` 与路由建议，不内部转换。
  - **AWQ/GPTQ/其他整数量化**：立即停止，不重试、不换卡、不修改容器文件；拉取完整日志；`result.json.error` 写模型路径、量化格式(`quant_type/quant_method` 与 `torch_dtype`)、日志原文一行与建议（提供对应 BF16/FP16 基础模型版本），返回 `FATAL`。
  - 提示：正常路径在量化前预检即应拦截预量化模型并路由；仅当用户绕过预检强制继续时，量化进程才会产生上述日志并由本条目命中。
- **无害提示**：`torch_dtype is deprecated` 提示、`destroy_process_group() was not called`、`ChildFailedError` 属退出后清理/提示日志，不影响判断。

## ERR-003：SIGKILL 与 rendezvous 超时（内存不足，FATAL）

- **处置方式**：FATAL — 返回用户，不重试，不换卡。
- **错误特征（两种模式，任一命中）**（`KNOWN_ERRORS.md#L195-L226`）：
  - **模式 A（SIGKILL，无 Python Traceback）**：三要素同时出现——`exitcode: -9`（`failed (exitcode: -9)` 与 `Root Cause` 中的 `exitcode : -9`）、traceback 仅显示 `Signal 9 (SIGKILL) received by PID ...`、`error_file: <N/A>`。
  - **模式 B（分布式 rendezvous 超时）**：`[c10d] The hostname of the client socket cannot be retrieved. err=-3`（前序日志）＋向子进程发送 `SIGTERM` 的提示＋`torch.distributed.DistStoreError: wait timeout after 60000ms, keys: /torch.rendezvous.<ID>`＋`torch.distributed.elastic.rendezvous.api.RendezvousConnectionError: The connection to the C10d store has failed.`。
  - 两种模式均出现在最后一个成功处理的块之后，崩溃点通常在模型后半段（内存峰值区域）。
- **根本原因**：当前版本量化需要将模型全部加载到内存，大型/多专家 MoE 模型内存占用极高；物理内存耗尽时，模式 A 由 Linux OOM Killer 直接发 `SIGKILL`（来不及产生 Traceback，`error_file` 为 `<N/A>`）；模式 B 是内存压力导致进程响应迟缓，分布式握手在 60 秒内未完成，框架向子进程发 `SIGTERM` 终止，`hostname cannot be retrieved` 是内存压力下网络栈响应异常的前兆。两者本质都是内存耗尽，只是 OS 与框架的响应顺序不同。
- **附带现象**：内存占满时服务器可能同时出现 SSH 无法登录（新进程无法创建），量化进程被杀死或终止后通常自动恢复。
- **处置流程**（`#L276-L294`）：
  1. 立即停止，不重试、不换卡；确认服务器 SSH 是否恢复（SIGKILL 后内存释放通常自动恢复）。
  2. 拉取完整容器日志到本地错误日志。
  3. `result.json.error` 写入：内存不足错误（处理到第 `<N>/<TOTAL>` 块时被系统强制终止，`SIGKILL`、`exitcode -9`）、模型名、内存需求超出服务器可用上限、附带 SSH 可能短暂不可登录的现象、建议在内存更充裕的服务器上重跑或确认最低内存规格。
  4. 返回 `FATAL`，终止工作流。
- **估算经验式（anecdote，不是测量）**：模型参数量（GB）× 2（BF16）+ 量化中间激活值开销（通常与模型等量级）；实际内存需求随模型结构、块处理实现与峰值行为变化。SIGKILL 由 OS 发出，不存在通过改配置或重试解决的可能；崩溃在模型后半段不代表前几块处理有问题。

## 未知错误、PENDING 登记与反例

- **未知错误处理**（`UNKNOWN_QUANT_ERROR`，NEEDS_AGENT）：
  1. 立即停止，不重试、不换卡；
  2. 拉取全量日志到错误 attempt 文件（历次保留不覆盖）；
  3. `result.json` 的 `error` 字段写 2-3 句错误摘要；
  4. 按模板在运行工作区 `error_kb/PENDING_ERRORS.md` 末尾追加 `PERR-<序号>` 条目（**根本原因与处置建议留空**，序号自增不覆盖；收编基线件只读不回写）；
  5. 回传错误摘要、日志路径与 `WORKFLOW_ID` 续跑指引。**禁止猜测处置继续执行。**
- **反例清单**：
  1. 仅凭日志里出现“`KeyError`”或某个模型名就判 ERR-001，未核对 `does not recognize this architecture` 两行顺序紧邻的组合，或顺手在容器里升级 `transformers`。
  2. 把预量化模型当普通模型硬跑：FP8 未先转 BF16；AWQ/GPTQ 仍重试/换卡；未先读 `config.json` 的 `quantization_config`/`torch_dtype`。
  3. 把 ERR-003 的 SIGKILL/rendezvous 超时当“可重试瞬时故障”消费 attempts 或换卡，而根因是物理内存耗尽；或把 `destroy_process_group() was not called` 这类清理警告当致命错误阻断成功。
  4. 词表未命中时自行套用相近条目处置；或直接改写收编的 `KNOWN_ERRORS.md`/基线 `PENDING_ERRORS.md` 而不是运行工作区副本。
  5. 行号/日志路径引用过期：收编说明指出原始日志路径形态需映射到 attempt 级文件名；词表“换卡重试”绕过 `gpu_swap_count≤3` 计数。
- **未决条件**：错误特征与镜像版本/框架版本相关（示例日志含特定模型架构与版本），必须按完整日志特征匹配而非版本无关的关键词；ERR-003 的内存估算式是经验值而非实测；源仓无修复后的验证结果或量化产物。
- 相关卡：[llmc-lightcompress-w8a8-quantization](llmc-lightcompress-w8a8-quantization.md)、[maca-quantize-container-run](../../../metax/maca/guides/maca-quantize-container-run.md)、[fp8-bf16-conversion-deepseek](fp8-bf16-conversion-deepseek.md)、[model-format-detect-and-prep](model-format-detect-and-prep.md)。
