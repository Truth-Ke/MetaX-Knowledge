---
type: Guide
title: Serving 压测命令矩阵与参数预设：sglang.bench_serving / vllm bench serve 与 12/16 组负载网格
description: 两引擎压测命令形态与参数口径：SGLang 矩阵 skill 用 python3 -m sglang.bench_serving --backend sglang + --dataset-name random-ids（避免会隐式下载 ShareGPT 的 random），plan 默认 --request-rate 5；bench-serving-run 脚本则用 --dataset-name random + 显式 --dataset-path，二者差异单独标注；vLLM 用 vllm bench serve --backend openai --ignore-eos --metric-percentiles 95,99；单配置必填字段与 tp_size<=可见卡数校验、visible_devices 逗号分隔；bench_default 12 组/bench_high 16 组（高并发 128/128，num_prompts=max_concurrency×5）与 106 模型映射快照（91 default/15 high，内部快照非规范）；匹配链 exact→去组织前缀→NEEDS_USER，默认预设不自动回退；CLI capability scan（--help=all 解析 options/option_names/aliases 三要素非空）；三个覆盖文件与 command_patch set/unset/unset-all 语义、FORBIDDEN={host,port,model} 双向拦截、served-model-name 允许、补丁 sha256 指纹与 PATCH_FINGERPRINT_MISMATCH、canonical 参数归一化。来源为本地内部文档/脚本/JSON 清单。
tags:
- task.lookup
- task.validation
- topic.model_serving
- topic.performance
- topic.tooling
- task.testing
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: run-bench-serving
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/bench-serving-run/scripts/run_bench_serving.py#L14-L45
- key: sglang-matrix
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-serving-benchmark/references/command-matrix.md#L5-L11
- key: sglang-plan
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-serving-benchmark/scripts/plan.py#L7-L38
- key: vllm-matrix
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-serving-benchmark/references/command-matrix.md#L5-L10
- key: vllm-plan
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-serving-benchmark/scripts/plan.py#L7-L26
- key: sglang-norm
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-serving-benchmark/scripts/normalize_config.py#L6-L22
- key: vllm-norm
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-serving-benchmark/scripts/normalize_config.py#L6-L22
- key: resolve-ref
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/bench-params-resolve/references/bench-params-resolve.md#L18-L136
- key: bench-default
  role: constraint
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/bench-params-resolve/references/configs/bench_default.json#L1-L74
- key: bench-high
  role: constraint
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/bench-params-resolve/references/configs/bench_high.json#L1-L98
- key: model-mapping
  role: constraint
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/bench-params-resolve/references/configs/model_bench_params_mapping.json#L1-L110
- key: command-plan-ref
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/benchmark-command-plan/references/command-plan.md#L5-L62
- key: param-utils
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/benchmark-command-plan/scripts/vllm_param_utils.py#L13-L227
- key: capability-scan
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-cli-capability-scan/SKILL.md#L80-L86
- key: command-plan-skill
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/benchmark-command-plan/SKILL.md#L16-L115
- key: template-readme
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/benchmark-command-plan/references/user-inputs-template-README.md#L7-L70
- key: apply-patch
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/benchmark-command-plan/scripts/apply_command_patch.py#L80-L160
- key: manifest-obs
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
aliases:
- serving-benchmark-commands-and-params
- SGLang bench_serving 命令
- vllm bench serve 命令
- random-ids ShareGPT
- bench_default bench_high 12 16
- 106 模型映射
- command_patch set unset
- FORBIDDEN_PARAM_KEYS
- CLI capability scan
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: engine-commands
  kind: code
  section: 两引擎压测命令形态与差异
  scope:
    platforms: any
  evidence:
  - run-bench-serving
  - sglang-matrix
  - sglang-plan
  - vllm-matrix
  - vllm-plan
  - sglang-norm
  - vllm-norm
  locator: metax_atomic_skills/skills/sglang-serving-benchmark/references/command-matrix.md#L5-L11; metax_atomic_skills/skills/vllm-serving-benchmark/references/command-matrix.md#L5-L10; metax_atomic_skills/skills/sglang-serving-benchmark/scripts/plan.py#L7-L38; metax_atomic_skills/skills/vllm-serving-benchmark/scripts/plan.py#L7-L26; metax_atomic_skills/skills/bench-serving-run/scripts/run_bench_serving.py#L14-L45; metax_atomic_skills/skills/sglang-serving-benchmark/scripts/normalize_config.py#L6-L22; metax_atomic_skills/skills/vllm-serving-benchmark/scripts/normalize_config.py#L6-L22
  note: SGLang 命令矩阵固定入口 python3 -m sglang.bench_serving --backend sglang，合成 token 用 --dataset-name random-ids（不要用会隐式下载 ShareGPT 的 random，目标环境可能无外网），必须经 SSH 在既有远端容器内执行且与启动 SGLang 服务的容器一致，执行前检查容器状态/sglang 包/endpoint，一次命令对应一个 configuration_id，多配置逐组执行并保留失败行，skill 不传 --profile 也不设 SGLANG_TORCH_PROFILER_DIR。sglang-serving-benchmark/scripts/plan.py 组装 --host/--port/--dataset-name random-ids/--random-input-len/--random-output-len/--num-prompts/--max-concurrency/--request-rate（argparse 默认 5），外层 docker exec <container> bash -lc，health_check 为 curl /health || /v1/models，expected_metrics 含 throughput/ttft/tpot/e2e_latency/input_tokens/output_tokens。注意差异：bench-serving-run/scripts/run_bench_serving.py 用 --backend args.backend --dataset-name random --random-range-ratio 1.0 --dataset-path args.dataset_path --num-prompts batch*multiplier --max-concurrency batch --port resolve_port（默认 SERVICE_PORT 或 30000）--tag profile --output-file，与矩阵 skill 的 random-ids 口径不同，复用前需按版本/脚本确认是否显式提供数据集路径。vLLM 命令矩阵固定入口 vllm bench
    serve，同样经 SSH 在既有远端容器内执行、一次命令对应一个 configuration_id、保留失败行、不传 --profile；vllm-serving-benchmark/scripts/plan.py 组装 vllm bench serve --backend openai --host --port --model --dataset-name random --random-input-len --random-output-len --num-prompts --max-concurrency --ignore-eos --metric-percentiles 95,99，外层 docker exec + bash -lc。normalize_config：FIELDS 为 model_path/tp_size/input_len/output_len/num_prompts/max_concurrency/request_rate(sglang)/port/visible_devices；configuration_id 缺省 sglang-1 或 vllm-1；缺字段进 questions（need_clarification）；visible_devices 按逗号切分，若给出设备且 tp_size 为 int 大于设备数 → errors INVALID_INPUT failed；plan 校验 input/output/num_prompts/max_concurrency >0、port>0、sglang request_rate>=0，否则 INVALID_INPUT（exit 2）。
- id: params-grid-and-mapping
  kind: config
  section: 参数预设网格与模型映射快照
  scope:
    platforms: any
  evidence:
  - resolve-ref
  - bench-default
  - bench-high
  - model-mapping
  locator: metax_atomic_skills/skills/bench-params-resolve/references/configs/bench_default.json#L1-L74; metax_atomic_skills/skills/bench-params-resolve/references/configs/bench_high.json#L1-L98; metax_atomic_skills/skills/bench-params-resolve/references/configs/model_bench_params_mapping.json#L1-L110; metax_atomic_skills/skills/bench-params-resolve/references/bench-params-resolve.md#L18-L120
  note: bench_default.json 共 12 组：并发 1/16/32/64 各配 (random_input_len,random_output_len)=(128,128)、(2048,2048)、(3072,1024)，num_prompts 固定=max_concurrency×5（5/80/160/320）。bench_high.json 共 16 组：前 12 组同上，再追加并发 128/256/512/1024 且长度均为 (128,128)、num_prompts=640/1280/2560/5120。model_bench_params_mapping.json 共 106 条映射（经实际清点为 91 条 bench_default + 15 条 bench_high），值为 configs/ 短路径（如 configs/bench_default.json），不写完整仓库前缀；这是内部快照非规范，随模型库演进而过期。匹配链（按序）：1) 用户覆盖 USER_INPUT_ROOT/bench_params.json 直属文件存在即直用跳过模型匹配（template 永不参与执行），仍按覆盖校验后复制并记 source_type=user_override/source_sha256；2) 精确匹配 model_to_bench_params；3) 规范化名匹配（去组织前缀：反斜杠→斜杠、去尾斜杠、取末段，例 MiniMax/MiniMax-M2.7-W8A8→MiniMax-M2.7-W8A8）→ exact_after_org_prefix_removed；4) 无匹配 → NEEDS_USER 单一状态并附候选（绝不映射 NEEDS_AGENT/ERROR）。bench_default 不是自动 fallback：仅当映射精确匹配指向它、用户显式提供覆盖、或 NEEDS_USER 后用户明确确认"使用默认 bench params"三者之一成立才可用；用户未明确选择前不得复制内置 bench params 到 params/。候选选择先双向子串匹配（大小写不敏感）再 difflib.get_close_matches(n=2, cutoff=0.3) 去重最多 2 个；续跑需用户确认完整 model name。出口：0 成功；2
    无匹配 NEEDS_USER；1 资产缺失/结构错误/覆盖含 unsupported 或 forbidden 参数/capability 不可读 → FATAL。param_set_count=list 元素数（默认 12/高并发 16/覆盖为实际长度），param_keys=各元素 key 并集（内置两文件均为 max_concurrency/num_prompts/random_input_len/random_output_len 4 键）；候选 JSON 载体：传 --output 以 result JSON 为准，否则 stdout JSON；Outdated 目录不得入参数库索引（同名条目如 DeepSeek-R1-Distill-Llama-70B 在 DeepSeek/ 与 Outdated/ 下并存，不排除会多匹配）；成功只向 env 追加 BENCH_PARAMS=<路径>，不写 JSON 全文。
- id: user-overrides-and-patch
  kind: doc
  section: 覆盖文件、command_patch 与补丁指纹
  scope:
    platforms: any
  evidence:
  - template-readme
  - command-plan-ref
  - command-plan-skill
  - param-utils
  - apply-patch
  locator: metax_atomic_skills/skills/benchmark-command-plan/references/user-inputs-template-README.md#L7-L70; metax_atomic_skills/skills/benchmark-command-plan/references/command-plan.md#L5-L62; metax_atomic_skills/skills/benchmark-command-plan/SKILL.md#L16-L115; metax_atomic_skills/skills/benchmark-command-plan/scripts/vllm_param_utils.py#L13-L227; metax_atomic_skills/skills/benchmark-command-plan/scripts/apply_command_patch.py#L80-L160
  note: 三个独立覆盖文件：serve_params.json 替换自动生成 serve params（不再生成候选/不再询问组合）；bench_params.json 替换模型匹配结果；command_patch.json 对过滤后的 serve_cmd/bench_cmd 做局部修改（未写到参数沿用基础计划）；可只提供其一或多个；template/ 目录只作参考永不参与执行；直接粘贴 JSON 时 Agent 先向用户展示拟写文件名与内容，确认后写入。参数支持性依据为 capability JSON（当前 vllm serve / vllm bench serve 各自的能力文件，存 params/vllm_serve_params.json 与 vllm_bench_serve_params.json）：serve_params 只能用 vllm serve 支持参数，bench_params 只能用 vllm bench serve 支持参数，command_patch serve.set/unset 与 bench.set/unset 同理；参数可写长名或 --kebab 形式，脚本按 capability 归一化为 canonical；不支持参数直接报错停止（NEEDS_USER），不静默删除/猜测替代；host/port/model 是 workflow 管理保留参数，不允许用户设置或显式删除。command-plan：模型路径必须远端 Linux 绝对路径（以 / 开头），发现 C:、反斜杠、/Program Files/Git/、/c/、/mnt/c/ 污染 → NEEDS_AGENT 停止不生成计划；filter_report removed_count>0 → NEEDS_USER 列出被移除 serve/bench 参数、对应值与原因，确认后不得对同一 filter_report 重复询问；unset 支持 "all"/["all"]（先删除 base command 继承的全部 option 再应用 set）；FORBIDDEN_PARAM_KEYS={"host","port","model"} 为单一事实源，set 与 unset 双向拦截且与 capability 校验同层（validate_unset_keys 同一遍历先判 FORBIDDEN
    再 resolve），命中拒绝整个补丁不部分应用 → NEEDS_USER；served-model-name 允许补丁；先预览后应用；应用成功 command_patch_report 记录 source、source_sha256 与 serve/bench set/unset 明细；serve_cmd_text/bench_cmd_text 必须与分词 argv 经 shlex.join 一致；补丁 sha256（NOT_CONFIGURED 记 null）写入检查点，SKIPPED 复用必须重算比对，不一致 PATCH_FINGERPRINT_MISMATCH 作废旧计划重跑，capability JSON 路径变化也不得复用。vllm_param_utils：normalize_key 去前导 '-'、去 'no-' 前缀、'-'→'_'；CapabilityIndex.resolve 走 key_candidates（原名/--x/去 no-/normalized）；OptionSpec.supports_false_flag 在 metavar 非 None 时恒 True，否则检查 --no-<canonical> 是否在 names；normalize_param_object 先判 forbidden 再 resolve，False 值但对应 spec 不支持 false flag 记 unsupported；ParamValidationError 同时携带 unsupported/forbidden；copy_normalized_param_list 返回 source_sha256/param_set_count/param_keys；filter 与 patch 必须共用 vllm_param_utils.CapabilityIndex 唯一解析实现（filter 内置解析仅收编原文，不作第二口径）。apply_command_patch：command_head_len 仅接受 vllm serve 或 vllm bench serve 三 token 头，否则 ValueError；remove_option 仅在 token 不含 '='、spec 带值且下一 token 非 option 时连值删除；append_option
    对 bool false 写 --no-<canonical>；parse_unset 解析字符串/list；validate_unset_keys 输出 (spec.key, names, takes_value)。
- id: capability-scan
  kind: doc
  section: CLI 能力扫描与 envelope 校验
  scope:
    platforms: any
  evidence:
  - capability-scan
  locator: metax_atomic_skills/skills/vllm-cli-capability-scan/SKILL.md#L80-L86
  note: 经 remote_ssh_transport 执行：docker inspect 确认容器运行态 → docker exec <container> bash -lc 'command -v vllm' 定位 VLLM_BIN（无结果 VLLM_CLI_MISSING/FATAL）→ 采集 <VLLM_BIN> serve --help=all 与 <VLLM_BIN> bench serve --help=all；由 collect_vllm_cli_capabilities.py 在内存完成解析，原始 help 不打印进上下文、不默认落盘；产出两个参数 JSON，每份必须 options 非空 list、option_names 非空 list、aliases 非空 object——三要素任一为空即 HELP_PARSE_FAILED（附片段转 NEEDS_AGENT，禁静默空产出）；脚本从 repo root 执行或传绝对路径，Windows/PowerShell 先设 PYTHONIOENCODING=utf-8（避免 result JSON 编码错误），--save-raw-help 仅排查时显式追加；成功校验为 result.status==SUCCESS 且两个 artifacts 文件存在且三要素非空，失败保留脚本写出的 result.json 不手动覆盖；产出登记 SERVE_AVAILABLE_PARAMS/BENCH_AVAILABLE_PARAMS/VLLM_BIN/VLLM_RUNTIME_PATH（=/opt/conda/bin），本 skill 只产出事实。capability JSON 是参数支持性判定唯一依据，不支持参数报 NEEDS_USER 不静默删除。
- id: scope-boundary
  kind: doc
  section: 证据与适用范围
  scope:
    platforms: any
  evidence:
  - manifest-obs
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 来源为本地只读工作区 metax_agent4kernel_all-master 的内部文档/脚本/JSON 预设；manifest.tsv 只记录相对路径、原字节 SHA256 与行数。按来源类别区分 doc（命令矩阵/适配参考）、code（plan/normalize/run_bench_serving/vllm_param_utils/apply_command_patch）与 config（bench_default/bench_high/model_bench_params_mapping）；12/16 组网格与 106 条模型映射为内部快照非规范且会过期；random-ids 与 random+--dataset-path 的差异按实际 skill/脚本版本复核；不联网、无硬件实测或性能声明。
---
## 结论速览

- **命令入口与默认值先分清**：`sglang.bench_serving` 命令矩阵用 `--dataset-name random-ids`，`bench-serving-run` 则用 `random` + 显式 `--dataset-path`；vLLM 用 `vllm bench serve --backend openai --ignore-eos --metric-percentiles 95,99`。SGLang plan 的 `--request-rate` 默认 5，输入检查失败走 `INVALID_INPUT`。
- **模型映射与覆盖文件不能想当然**：106 条映射与 12/16 组网格是内部快照，无匹配必须 `NEEDS_USER`，不得自动回退 `bench_default`；`command_patch` 对 `host/port/model` 双向拦截，补丁或 capability 路径变化后必须重算指纹并重跑。
- **何时跳转**：命令选好之后，测量资格/结果比较口径看[压测方法学](serving-benchmark-methodology.md)；实际受控执行看[参数扫描受控执行](benchmark-sweep-operations.md)；参数推导看[通用规划](vllm-serve-params-planning.md)与[MetaX companion](../../vllm/guides/serve-params-proposal.md)。

## 两引擎压测命令形态与差异

- **SGLang（命令矩阵 skill）**：入口固定 `python3 -m sglang.bench_serving --backend sglang`；合成 token 压测使用 **`--dataset-name random-ids`**，不要使用会隐式下载 ShareGPT 的 `random`（目标环境可能无外网）；必须通过 SSH 在既有远端容器内执行，容器与启动 SGLang 服务的容器一致；执行前检查容器状态、`sglang` 包与服务 endpoint；一次命令对应一个 `configuration_id`，多配置逐组执行并保留失败行；本 skill 不传 `--profile`，也不设置 `SGLANG_TORCH_PROFILER_DIR`（profiler 采集归专门的 profiler skill）；正式结果保留配置、脱敏命令、原始产物、解析指标与执行状态。
- **SGLang（plan.py）**：组装参数 `--host --port --dataset-name random-ids --random-input-len --random-output-len --num-prompts --max-concurrency --request-rate`（argparse 默认 **5**）；外层 `docker exec <container> bash -lc <command>`；`health_check` 为 `curl -fsS http://host:port/health || curl -fsS http://host:port/v1/models`；`expected_metrics` 含 throughput/ttft/tpot/e2e_latency/input_tokens/output_tokens。校验 `input_len/output_len/num_prompts/max_concurrency > 0`、`port > 0`、`request_rate >= 0`，违反 `ValueError("INVALID_INPUT")`（exit 2）。
- **SGLang（bench-serving-run 脚本差异）**：`run_bench_serving.py` 构造 `python -m sglang.bench_serving --backend <backend> --dataset-name random --random-input-len ... --random-output-len ... --random-range-ratio 1.0 --dataset-path <dataset_path> --num-prompts batch*num_prompt_multiplier --max-concurrency batch --port <resolve_port(默认 SERVICE_PORT 或 30000)> --tag <profile> --output-file <output>`。它与矩阵 skill 的 `random-ids` 口径**不同**：前者显式要求 `--dataset-path`，是否隐式下载取决于版本实现；复用前按目标版本/脚本确认。
- **vLLM（命令矩阵 skill）**：入口固定 `vllm bench serve`；同样通过 SSH 在既有远端容器内执行、与启动 vLLM 服务的容器一致、执行前检查容器状态/`vllm` 包/endpoint、一次命令对应一个 `configuration_id`、保留失败行、不传 `--profile`。
- **vLLM（plan.py）**：组装 `vllm bench serve --backend openai --host ... --port ... --model ... --dataset-name random --random-input-len ... --random-output-len ... --num-prompts ... --max-concurrency ... --ignore-eos --metric-percentiles 95,99`；外层 `docker exec <container> bash -lc`。
- **配置归一化（sglang/vllm `normalize_config.py`）**：
  - `FIELDS`：`model_path`、`tp_size`、`input_len`、`output_len`、`num_prompts`、`max_concurrency`、`request_rate`（SGLang 版）、`port`、`visible_devices`；
  - `configuration_id` 缺省 `sglang-1` / `vllm-1`；缺字段写入 `questions`（`status=need_clarification`）；
  - `visible_devices` 按逗号切分非空项；若给出设备且 `tp_size` 为 int 且 `tp_size > len(devices)` → `errors` 记 `INVALID_INPUT`（`status=failed`）。

**反例**：SGLang 用 `random` 又不提供 `--dataset-path` 导致隐式外网下载失败；把压测客户端跑在非服务容器；一次命令塞多个配置且丢掉失败行；忽略 `tp_size > 可见卡数` 直接启动。

## 参数预设网格与模型映射快照

| 预设 | 组数 | 并发 | (input, output) 长度 | num_prompts |
| --- | --- | --- | --- | --- |
| `bench_default.json` | 12 | 1, 16, 32, 64 | 每组配 (128,128)、(2048,2048)、(3072,1024) | `max_concurrency × 5` = 5/80/160/320 |
| `bench_high.json` | 16 | 前 12 组同 default，再追加 128, 256, 512, 1024 | 追加组均为 (128,128) | 追加组 640/1280/2560/5120 |

- **模型映射快照**：`model_bench_params_mapping.json` 的 `model_to_bench_params` 共 **106** 条（实际清点 91 条指向 `configs/bench_default.json`、15 条指向 `configs/bench_high.json`）；映射值为 `configs/` 开头的短路径，展开基准是收编资产目录。**这是内部快照非规范**，随模型库演进会过期，引用时需核对当前映射文件；源内未注明快照日期，本卡按 2026-12-21 整理并以 `manifest.tsv` 的文件 SHA-256 固定该快照。
- **匹配链（`bench-params-resolve`，按序判定）**：
  1. **用户覆盖直用（最高优先）**：`USER_INPUT_ROOT/bench_params.json` 直属文件存在即直用，跳过模型匹配（`template/bench_params.json` 仅是模板，永不参与执行）；直用≠免检，仍校验支持性与禁用参数后复制并记 `source_type=user_override`、`source_sha256`；
  2. **精确匹配**：`MODEL_NAME` 完全等于映射 key → `match_type=exact`；
  3. **规范化名匹配**：去组织名前缀（`\`→`/`、去尾 `/`、取末段，如 `MiniMax/MiniMax-M2.7-W8A8` → `MiniMax-M2.7-W8A8`）后再精确匹配 → `exact_after_org_prefix_removed`（确定性精确匹配可自动继续）；
  4. **无匹配** → `NEEDS_USER`（单一状态）并附 `candidate_model_names`（绝不产出 `NEEDS_AGENT`/`ERROR`）；候选选取先双向子串匹配（大小写不敏感），再 `difflib.get_close_matches(n=2, cutoff=0.3)`，去重最多 2 个；续跑需用户确认的**完整 model name** 替换 `--model-name`；
  5. **`bench_default.json` 不是自动 fallback**：仅当 ① 映射精确匹配本就指向它、② 用户显式提供覆盖 bench params、③ `NEEDS_USER` 后用户明确确认"使用默认 bench params"三者之一成立才可用；用户未明确选择前不得复制任何内置 bench params 到 `params/`。
- **结果与退出码**：`0` 成功（已解析复制 `params/bench_params.json`）；`2` 无匹配 → `NEEDS_USER`（附候选，绝不映射 NEEDS_AGENT/ERROR）；`1` 资产缺失/结构错误/覆盖含不支持或禁用参数/capability JSON 不可读 → `FATAL`。`param_set_count` = list 元素数（默认 12、高并发 16、覆盖实际长度）；`param_keys` = 各元素 key 并集（两个内置文件均为 `max_concurrency/num_prompts/random_input_len/random_output_len` 4 键）。候选载体：传 `--output` 时以 result JSON 为准，未传时以 stdout JSON 为准，两者结构相同。成功只向 env 追加 `BENCH_PARAMS=<LOCAL_OUTPUT_ROOT>/params/bench_params.json`（只写路径，不写 JSON 全文）。
- **Outdated 排除**：从参数库构建的模型索引/候选搜索必须排除 `Outdated/` 目录；同名条目（如 `DeepSeek-R1-Distill-Llama-70B` 同时存在于 `DeepSeek/` 与 `Outdated/`）不排除会造成多匹配歧义。源文档另有内部清点数字未在本地资产复核，不在此引用。

**反例**：模型无映射时自动回退 `bench_default.json`；把 `param_set_count` 当 key 集合大小；忽略 `Outdated/` 同名条目；只按模糊候选自动继续而不需用户确认完整模型名。

## 覆盖文件、command_patch 与补丁指纹

- **三个覆盖文件**（位于 run 级 `user-inputs/` 直属文件；`template/` 只作参考永不参与执行）：

  | 文件 | 作用 | 覆盖方式 |
  | --- | --- | --- |
  | `serve_params.json` | 替换自动生成 serve params | 不再生成 TP/PP/DP 候选、不再询问组合 |
  | `bench_params.json` | 替换模型名到 bench params 映射结果 | 不再按 `MODEL_NAME` 自动匹配 |
  | `command_patch.json` | 对 capability filter 后的 `serve_cmd`/`bench_cmd` 局部修改 | 未写到的参数沿用基础计划；serve/bench 各自 `set`/`unset` |

  三者互相独立，可只提供一个或多个；用户直接粘贴 JSON 内容时，Agent 必须先判断属于哪个文件、展示拟写文件名与 JSON 内容给用户确认，确认后才写入内部目录（大文件优先附件）。
- **capability 校验**：workflow 先在目标 runtime 容器采集 `--help=all` 生成 `params/vllm_serve_params.json` 与 `params/vllm_bench_serve_params.json`；`serve_params.json` 只能用当前 `vllm serve` 支持参数，`bench_params.json` 只能用当前 `vllm bench serve` 支持参数，`command_patch.json` 中 `serve.set/unset` 只能用 `vllm serve` 支持参数、`bench.set/unset` 只能用 `vllm bench serve` 支持参数；参数可写长名或 `--kebab` 形式，脚本按 capability 归一化为 canonical；不支持参数直接报错停止（不静默删除/不猜替代）；`host`/`port`/`model` 是保留参数，不允许设置或显式删除。
- **command-plan 生成与校验**：
  - 模型路径必须是远端 Linux 绝对路径（以 `/` 开头），不得含 `C:`、反斜杠、`/Program Files/Git/`、`/c/`、`/mnt/c/`；发现污染 → `NEEDS_AGENT` 停止，不生成命令计划；
  - `filter_report`：`removed_count == 0` 继续；`removed_count > 0` → `NEEDS_USER`，列出被移除的 serve/bench 参数、对应值与原因，确认后继续且不得对同一 `filter_report` 重复询问；禁止静默吞掉被过滤参数；
  - `command_patch` 语义：对 `serve_cmd`/`bench_cmd` 做 partial patch；`unset` 支持 `"all"` 或 `["all"]`（先删除 base command 继承的全部 option，再应用 `set`）；
  - **FORBIDDEN 双向拦截**：`FORBIDDEN_PARAM_KEYS = {"host", "port", "model"}`（`vllm_param_utils.py:13` 单一事实源）；set 与 unset 双向拦截、与 capability 校验同层执行（`validate_unset_keys` 同一遍历先判 FORBIDDEN 再做 capability resolve，`ParamValidationError` 同时携带 `unsupported` 与 `forbidden`）；命中 → 拒绝整个补丁、不部分应用 → `NEEDS_USER`；`served-model-name` 不属禁令，允许补丁（不改变实际模型路径）；
  - 不支持参数（capability JSON 之外）→ 直接报错停止（`NEEDS_USER`）；
  - 受控应用：先向用户预览拟 set/unset 的参数与拦截结论，确认后才改写；应用成功 `command_patch_report` 记录 `source`、`source_sha256` 与 serve/bench set/unset 明细；
  - 应用后校验：`serve_cmd_text` 与 `serve_cmd` 一致、`bench_cmd_text` 与 `bench_cmd` 一致（`shlex.join(argv)`）；serve 模型路径与 bench `--model` 等于确认的远端 Linux 绝对路径；`filter_report` 记录能力 JSON 路径；应用补丁时 `command_patch_report` 明细完整；
  - **补丁指纹**：应用（或确认 `NOT_CONFIGURED`）后，把 `command_patch` 的 sha256（未配置记 null）写入检查点；SKIPPED 复用必须重算 sha256 并与检查点比对，不一致 → `PATCH_FINGERPRINT_MISMATCH`（作废旧计划重新执行）；能力 JSON 路径变化同样不得复用旧计划。
- **`vllm_param_utils.py` 归一化要点**：`normalize_key` 去前导 `-`、若以 `no-` 开头去掉 `no-`、`-`→`_`；`CapabilityIndex.resolve` 走 `key_candidates`（原名、`--x`、去 `no-`、normalized 等候选）；`OptionSpec.supports_false_flag()` 在 `metavar is not None` 时恒 True，否则看 `--no-<canonical>` 是否在 names；`normalize_param_object` 先判 forbidden 再 resolve，遇到 `value is False` 且 spec 不支持 false flag 记 unsupported；`copy_normalized_param_list` 返回 `source_sha256`、`param_set_count`、`param_keys`。filter 与 patch 必须共用 `vllm_param_utils.CapabilityIndex` 作为库内唯一解析实现（收编的 `filter_command_plan.py` 自带解析仅为原文，不得作第二口径）。
- **`apply_command_patch.py` 解析细节**：`command_head_len` 只接受 `vllm serve`（3 token 头）或 `vllm bench serve`（3 token 头），否则 `ValueError`；`remove_option` 仅在 token 不含 `=`、spec 带值（`metavar is not None`）且下一 token 不是 option 时连值删除；`append_option` 对 bool false 写 `--no-<canonical>`；`parse_unset` 支持 `None`/string/`list`；`validate_unset_keys` 返回 `(spec.key, names, takes_value)` 列表。

**反例**：只拦截 `set` 不拦截 `unset` 的 `host/port/model`；命中 FORBIDDEN 仍部分应用补丁里的其他项；把 `.opencode/...` 旧默认路径当唯一补丁口径导致恒 `NOT_CONFIGURED`；filter 与 patch 各用一套解析器；改了补丁但检查点不重算指纹继续复用旧计划；把 `metavar` 非 None 理解为可写布尔 false 而另造判读。

## CLI 能力扫描与 envelope 校验

- **远端采集**：经 `remote_ssh_transport` 执行：`docker inspect` 确认容器运行态 → `docker exec <container> bash -lc 'command -v vllm'` 定位 `VLLM_BIN`（无结果 `VLLM_CLI_MISSING`/FATAL）→ 采集 `<VLLM_BIN> serve --help=all` 与 `<VLLM_BIN> bench serve --help=all`。
- **解析与校验**：由 `collect_vllm_cli_capabilities.py` 在内存完成；原始 help 不打印进上下文、不默认落盘；产出两个参数 JSON，每份必须满足 **options 非空 list、option_names 非空 list、aliases 非空 object**——三要素任一为空即 `HELP_PARSE_FAILED`（附片段转 `NEEDS_AGENT`，禁止静默空产出）。
- **调用约定**：从 repo root 执行或传绝对路径；Windows/PowerShell 先设 `PYTHONIOENCODING=utf-8`（避免 result JSON 的 GBK/CP936 编码错误）；`--save-raw-help` 仅在排查时显式追加。成功校验：`result.status == SUCCESS` 且两个 artifacts 文件存在且三要素非空；失败时保留脚本写出的 result.json，不手动覆盖。
- **产出登记**：`SERVE_AVAILABLE_PARAMS`、`BENCH_AVAILABLE_PARAMS`、`VLLM_BIN`、`VLLM_RUNTIME_PATH`（=/opt/conda/bin）供编排写入 env——本 skill 只产出事实；capability JSON 是参数支持性判定与 FORBIDDEN 校验之外的唯一依据，不支持的参数报错 `NEEDS_USER`，不静默删除。

**反例**：把 `--help=all` 原文整段打印进上下文；解析出空 options 仍产出"成功"；失败后手写覆盖 result.json；未确认容器运行态就采集 help。

## 证据与适用范围

- 来源为本地只读工作区 `metax_agent4kernel_all-master` 的内部文档、脚本与 JSON 预设；`sources/evidence/agent4kernel-serve/manifest.tsv` 只记录相对路径、原字节 SHA-256 与行数，不复制原文源码/大表。
- 类别划分：命令矩阵/适配参考、`bench-params-resolve.md`、`command-plan.md`、`user-inputs-template-README.md`、`vllm-cli-capability-scan/SKILL.md`、`benchmark-command-plan/SKILL.md` 为内部规范（`doc`）；`plan.py`、`normalize_config.py`、`run_bench_serving.py`、`vllm_param_utils.py`、`apply_command_patch.py` 为脚本实现（`code`）；`bench_default.json`、`bench_high.json`、`model_bench_params_mapping.json` 为参数预设（`config`）。
- 12/16 组网格与 106 条模型映射是内部快照**非规范**且会随模型库演进过期；`random-ids` 与 `random+--dataset-path` 的差异在来源中并存，复用前须按实际版本/脚本复核；`tp_size<=可见卡数`、`supports_false_flag`（metavar 非 None 恒 True）等为源实现现状，不保证跨版本一致；无联网、无硬件实测或性能声明。
- 相关卡片：需要理解 warmup、资格过滤、7 场景主指标或结果比较时跳转到[压测方法学](serving-benchmark-methodology.md)；需要执行受控扫描（24/21 列 CSV、首组健康门禁）时跳转到[参数扫描受控执行](benchmark-sweep-operations.md)；需要推导 `gpu_memory_utilization`/TP/PP/DP/`max_model_len` 或 MetaX 默认常量时跳转到[vLLM 服务参数推导](vllm-serve-params-planning.md)与[MetaX companion](../../vllm/guides/serve-params-proposal.md)；负载维度与指标定义见[负载维度](../concepts/observability/workload-dimensions.md)与[端到端指标](../concepts/observability/end-to-end-metrics.md)。
