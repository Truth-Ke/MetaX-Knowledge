---
type: Guide
title: 推理服务启动规划与配置绑定契约：extra_args/ServiceSpec digest、argv 重建与端口归属证明
description: 汇总 vllm-serve run.py 与 vllm/sglang plan.py 的启动/停止计划规则（action start/stop、launch_mode background/foreground、extra_args 禁覆盖基础旗标且不得重复、runtime_profile 需 engine/tool_version/supported_flags、served_model_id 解析、same-shell nohup/setsid 与进程组 stop）、model-service-ready 的 ServiceSpec/LaunchSpec 配置绑定（5 字段 engine/model_identity/endpoint/served_model_id/configuration 规范 JSON SHA-256、configuration 至少含 6 键（实现只检查存在性，不拒绝额外键）、重建 argv 比对与 reserved keys、/v1/models data[].id 含 expected_model 否则 MODEL_MISMATCH、/proc socket inode ∩ /proc/net/tcp{,6} LISTEN(0A) 端口归属证明、http/https 禁 userinfo、timeout 有限正数前置拒绝），以及闭环验证脚本的 vLLM serve 参数、/health 与 /v1/completions 探活要点。来源为本地内部文档/脚本清单。
tags:
- task.integration
- task.validation
- task.lookup
- topic.model_serving
- topic.deployment
- topic.runtime
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: vllm-run
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-serve/scripts/run.py#L13-L60
- key: vllm-plan
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-serve/scripts/plan.py#L28-L170
- key: sglang-plan
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-serve/scripts/plan.py#L42-L186
- key: sglang-skill
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-serve/SKILL.md#L53-L114
- key: ready-run
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/model-service-ready/scripts/run.py#L11-L81
- key: ready-exec
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/model-service-ready/references/execution.md#L1-L20
- key: verify-script
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/model-serve-verify/scripts/verify_model_serve.sh#L29-L177
- key: manifest-obs
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
aliases:
- service-config-binding-and-launch-contract
- 服务启动规划
- extra_args DUPLICATE_ARGUMENT
- runtime_profile PROFILE_UNKNOWN
- ServiceSpec config_digest
- LaunchSpec argv 重建
- /proc 端口归属证明
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: launch-plan-extra-args
  kind: code
  section: 启动计划、extra_args 与 runtime_profile
  scope:
    platforms: any
  evidence:
  - vllm-run
  - vllm-plan
  - sglang-plan
  - sglang-skill
  locator: metax_atomic_skills/skills/vllm-serve/scripts/run.py#L13-L60; metax_atomic_skills/skills/vllm-serve/scripts/plan.py#L28-L170; metax_atomic_skills/skills/sglang-serve/scripts/plan.py#L42-L186; metax_atomic_skills/skills/sglang-serve/SKILL.md#L53-L114
  note: vllm-serve/run.py：action 必须显式 start/stop，stop 需 pid_path；launch_mode 默认 background（legacy 归一为 background，其他非法）；plan 返回非 READY → INVALID_ARGUMENT；extra_args 可为 shlex 字符串或 str 列表，非 list[str] 报 Invalid extra_args；base_flags={'--port','--host','--model','--model-path','--tensor-parallel-size','--tp-size'} 不得出现在 extra_args（按 split('=')[0]，DUPLICATE_ARGUMENT），且所有以 -- 开头的 flag 不得重复；runtime_profile 可选，但仅 vllm-serve/scripts/run.py 中给出时必须 engine==vllm、tool_version 非空、supported_flags 为列表，且所有 extra -- flag 在 supported_flags 内，否则 PROFILE_UNKNOWN（该脚本 ENGINE='vllm'；SGLang SKILL.md schema 声明 runtime_profile.engine 常量为 sglang，具体见其 L68-L76，本卡未观测 sglang-serve/run.py 实现，不能套用 vLLM 规则）；foreground start 生成 argv（vllm run.py 的 ENGINE='vllm' 固定走 vLLM 分支，条件中的 sglang 分支只是遗留死分支）：vllm 为 [vllm_bin, 'serve', model, '--host', host, '--port', port, '--tensor-parallel-size', tp] + extra；SGLang 计划由 sglang-serve/scripts/plan.py 与 SKILL.md 定义，不据此脚本推断其 run.py 行为；normalized_configuration 由脚本构造为 6 字段 host/port/tensor_parallel_size/model_path/extra_args/executable；service_spec
    仅 foreground start 支持（否则 INVALID_ARGUMENT），校验 engine/model_identity/served_model_id/endpoint/configuration 与 plan 一致且 config_digest==digest(五字段) 否则 INVALID_ARGUMENT；输出 launch_spec argv/spec_digest=digest(argv)/config_digest/configuration/service_spec。vllm-serve/plan.py：model_path 必填，port 1..65535，tp>=1，默认 vllm_bin=/opt/conda/bin/vllm、log=/tmp/vllm-serve.log、pid=/tmp/vllm-serve.pid；_served_model_id 默认 model_path，扫描 extra_args 中 --served-model-name N（N 非空且不以 '-' 开头）与 --served-model-name=N，后写覆盖先写；start 用 nohup <bin> serve ... & echo $! > pid（serve_mode background-nohup），stop 单 PID kill/等待/kill -9/rm pid。sglang-serve/plan.py：默认 port 30000、python_bin=/opt/conda/bin/python3、log=/tmp/sglang-serve.log、pid=/tmp/sglang-serve.pid；start 用 nohup setsid <python> -m sglang.launch_server --model-path ... --host ... --port ... --tp-size ... & echo $! > pid（serve_mode background-nohup-setsid，health_endpoint /health），stop 对进程组 kill -TERM -- -$pid 轮询后 kill -KILL -- -$pid 并 rm pid，pid 文件缺失直接 exit 1。sglang-serve/SKILL.md
    声明 launch_mode enum background/foreground/legacy 默认 background，service_spec 必填六字段（含 config_digest）且仅 foreground start 支持，port 默认 30000，tensor_parallel_size>=1，timeout_seconds 默认 30。
- id: service-spec-digest
  kind: code
  section: ServiceSpec 五字段 config_digest 与 argv 重建
  scope:
    platforms: any
  evidence:
  - ready-run
  - ready-exec
  locator: metax_atomic_skills/skills/model-service-ready/scripts/run.py#L20-L53; metax_atomic_skills/skills/model-service-ready/references/execution.md#L11-L17
  note: ServiceSpec 五字段为 engine、model_identity、endpoint、served_model_id、configuration；config_digest=规范 JSON 这五项的 SHA-256（不包含 config_digest 自身）。model-service-ready ensure 要求 spec.config_digest/model_identity/configuration 非空、launch.argv 存在且 spec_digest==digest(launch.argv)、engine 属 vllm/sglang、config_digest==digest(五字段)（否则 CONFIG_UNPROVEN）、launch.configuration==spec.configuration 且 launch.service_spec==spec（否则 CONFIG_UNPROVEN）；configuration 必须为 dict 且含 executable/model_path/host/port/tensor_parallel_size/extra_args 六键（实际检查为 all(k in config ...)，只要求六键存在、允许额外键，不能推断精确只有六键），extra_args 为 list[str]，reserved={'--model','--model-path','--host','--port','--tensor-parallel-size','--tp-size'} 不得出现在 extra_args（否则 CONFIG_UNPROVEN）；逐项重建 argv：vllm 为 [executable,'serve',model_path,'--host',host,'--port',str(port),'--tensor-parallel-size',str(tp)]+extra；sglang 为 [executable,'-m','sglang.launch_server','--model-path',model_path,'--host',host,'--port',str(port),'--tp-size',str(tp)]+extra；要求 launch.argv==argv
    且 launch.config_digest==spec.config_digest，否则 CONFIG_UNPROVEN。ensure 复算业务摘要、命令摘要并重建 argv 拒绝额外 endpoint/model/digest 覆盖；timeout_seconds 默认 120 必须是非 bool 的 int/float 且有限为正，否则 INVALID_CONFIG（在网络访问与提交进程之前拒绝）。
- id: health-and-port-proof
  kind: code
  section: ensure/health 探活与端口归属证明
  scope:
    platforms: any
  evidence:
  - ready-run
  - ready-exec
  locator: metax_atomic_skills/skills/model-service-ready/scripts/run.py#L16-L81; metax_atomic_skills/skills/model-service-ready/references/execution.md#L1-L20
  note: endpoint 必须是 http/https 且含 hostname、不得含 username/password（否则 Invalid service endpoint）；health 对 <endpoint>/v1/models 做 timeout 8 探测。可达时要求 data[].id 含 expected_model 否则 MODEL_MISMATCH（附 actual ids）；若存在 expected config_digest，还必须 handle.config_digest==expected 且 handle.target==target、observe job_state==RUNNING 且 process.spec_digest==handle.spec_digest（否则 CONFIG_UNPROVEN）。端口归属证明用读 /proc/<pid>/fd 中 socket:[inode] 集合，与 /proc/net/tcp 与 /proc/net/tcp6 中本地端口匹配、状态 0A(LISTEN) 且 inode 属于该 PID 的记录求交，要求 owns_port 否则 CONFIG_UNPROVEN。限制：当前监听端口证据只检查记录的主 PID，子进程持有端口时可能保守拒绝；该限制尚待目标版本真实进程树验证。
- id: verify-script-contract
  kind: code
  section: 闭环验证脚本的 vLLM 参数与探活要点
  scope:
    platforms: any
  evidence:
  - verify-script
  - ready-exec
  locator: metax_atomic_skills/skills/model-serve-verify/scripts/verify_model_serve.sh#L29-L177; metax_atomic_skills/skills/model-service-ready/references/execution.md#L1-L20
  note: 无子命令先报用法 exit 2；必需 env RUNTIME_MODE/RUNTIME_VALUE/MODEL_PATH/TP/PORT；默认 MAX_MODEL_LEN=32768、GPU_MEM_UTIL=0.9；SERVE_CMD 用 vllm serve '$MODEL_PATH' -tp '$TP' --max-model-len '$MAX_MODEL_LEN' --gpu-memory-utilization '$GPU_MEM_UTIL' --port '$PORT' $EXTRA_ARGS 后台启动。check 以 /health 返回 HTTP 200 判 READY（进程匹配用 serve .*--port $PORT 规避 cli 转发后 "vllm serve" 不连续），日志 grep Traceback 输出首 15 行（head 20）；test 向 /v1/completions POST {"prompt":"hello","max_tokens":8}，HTTP 200 且含 choices → INFER_OK；cleanup 输出 CLEANUP_OK/CLEANUP_FAIL 并单独写入 cleanup_status，不被推理成功掩盖，日志保留。
- id: scope-boundary
  kind: doc
  section: 证据与适用范围
  scope:
    platforms: any
  evidence:
  - manifest-obs
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 来源为本地只读工作区 metax_agent4kernel_all-master 的内部文档/脚本；manifest.tsv 只记录相对路径、原字节 SHA256 与行数。规则为内部启动/就绪契约（doc/code）而非 vLLM/SGLang 上游标准；端口归属证明依赖 Linux procfs（/proc/<pid>/fd、/proc/net/tcp{,6}），非 Linux 目标不适用；-tp 短选项、runtime_profile 可选、vllm stop 单 PID 无进程组、监听端口只查主 PID 等为源实现现状/限制，需按目标版本复核。README 仅为证据清单辅助说明，不是 source 原文或技术依据。
---
## 结论速览

- **配置绑定先看摘要与 argv 重建**：`ServiceSpec` 的 `config_digest` 绑定 `engine/model_identity/endpoint/served_model_id/configuration` 五字段；`ensure` 会复算摘要并按 `configuration` 重建 argv 逐项比对，任何覆盖 `--host/--port/--model/--model-path/--tensor-parallel-size/--tp-size` 或摘要不一致都会被拒绝。
- **就绪不等于配置正确**：`/v1/models` 命中模型名只证明模型列表；若要求配置证明，还需 `handle.config_digest`、进程摘要（`job_state==RUNNING`）与 `/proc` 端口归属证明（当前仅查记录的主 PID，子进程持端口可能保守拒绝）。
- **平台边界**：vLLM 配置绑定与通用端口归属规则来自内部文档/脚本；`vllm serve` 参数与探活契约只描述源脚本行为，不声明硬件实测或通用部署保证。

## 启动计划、extra_args 与 runtime_profile

`vllm-serve/scripts/run.py` 对计划与 extra_args 的校验（该脚本硬编码 `ENGINE='vllm'`；SGLang 计划规则来自 `sglang-serve/scripts/plan.py` 与 `sglang-serve/SKILL.md`，其 `run.py` 不在本卡证据清单内，不能由 vLLM 脚本推断其实现）：

- `action` 必须显式为 `start`/`stop`；`stop` 需 `pid_path`。
- `launch_mode` 默认 `background`；`legacy` 归一为 `background`，其他值非法；`foreground` start 才生成 `foreground_argv` 与 `normalized_configuration`。
- `extra_args` 可为字符串（`shlex.split`）或 `list[str]`，否则 `Invalid extra_args`。
- **禁止覆盖已声明字段**：`extra_args` 中若出现 `--port`、`--host`、`--model`、`--model-path`、`--tensor-parallel-size`、`--tp-size`（含 `--flag=value`，按 `split('=')[0]` 判定）→ `DUPLICATE_ARGUMENT`；所有以 `--` 开头的 flag 不得重复（同样 `DUPLICATE_ARGUMENT`）。
- **`runtime_profile`（可选）**：vLLM `run.py` 给出时必须满足 `engine == "vllm"`、非空 `tool_version`、`supported_flags` 为 list，且所有 extra `--` flag 都在 `supported_flags` 内，否则 `PROFILE_UNKNOWN`；SGLang `SKILL.md` schema 声明 `runtime_profile.engine` 常量为 `sglang`（L68-L76），其 `run.py` 未在观测清单内，不能把 `engine == "vllm"` 规则套到 SGLang。
- **foreground argv 构造**：
  - vLLM：`[vllm_bin, "serve", model, "--host", host, "--port", port, "--tensor-parallel-size", tp] + extra`
  - SGLang（来自 `sglang-serve/scripts/plan.py` 计划契约，不是 vLLM `run.py` 的生效分支）：`[python_bin, "-m", "sglang.launch_server", "--model-path", model, "--host", host, "--port", port, "--tp-size", tp] + extra`
- **`normalized_configuration` 构造为 6 字段**：`host`、`port`、`tensor_parallel_size`、`model_path`、`extra_args`、`executable`（由 vLLM `run.py` 生成的字典固定包含这 6 键）。
- **`service_spec` 绑定（仅 foreground start 支持）**：否则 `INVALID_ARGUMENT`；校验 `engine == ENGINE` 与非空 `model_identity`、`served_model_id`/`endpoint` 与 plan 一致、`configuration == normalized_configuration`、`config_digest == digest(engine/model_identity/endpoint/served_model_id/configuration)`，任一不符 `INVALID_ARGUMENT`。输出 `launch_spec = {argv, spec_digest: digest(argv), config_digest, configuration, service_spec}`。
- **`served_model_id` 解析**（vLLM `plan.py::_served_model_id`）：默认等于 `model_path`；顺序扫描 extra_args：`--served-model-name` 后一 token 非空且不以 `-` 开头取之；`--served-model-name=<v>` 取等号后内容；后写覆盖先写。
- **计划默认值**：
  - vLLM：`model_path` 必填；`port` 1..65535；`tensor_parallel_size >= 1`；默认 `vllm_bin=/opt/conda/bin/vllm`、`log_path=/tmp/vllm-serve.log`、`pid_path=/tmp/vllm-serve.pid`；start 命令 `nohup <vllm_bin> serve ... & echo $! > <pid>`（`serve_mode=background-nohup`，same-shell 使 `$!` 指向 serve 而非外层包装进程）；stop 仅对记录的单 PID `kill $pid`、等待超时后 `kill -9 $pid`、`rm -f pid`。
  - SGLang：默认 `port=30000`、`python_bin=/opt/conda/bin/python3`、`log_path=/tmp/sglang-serve.log`、`pid_path=/tmp/sglang-serve.pid`；start 命令 `nohup setsid <python> -m sglang.launch_server --model-path ... --host ... --port ... --tp-size ... & echo $! > <pid>`（`serve_mode=background-nohup-setsid`，`health_endpoint=http://127.0.0.1:<port>/health`）；stop 用 `kill -TERM -- -$pid` 轮询 → `kill -KILL -- -$pid` → `rm -f pid`；pid 文件缺失 `exit 1`（不是该启动计划记录的服务就不碰）。`sglang-serve/SKILL.md` 声明 `launch_mode` enum `background/foreground/legacy`（默认 background）、`port` 默认 30000、`tensor_parallel_size >= 1`、`timeout_seconds` 默认 30、`service_spec` 必填六字段且仅 foreground start 支持。

**反例**：在 `extra_args` 中写 `--port` 或重复 `--flag`；`runtime_profile` 未覆盖某个 extra flag 仍继续；`service_spec` 与 background 计划组合；以为 `--served-model-name` 先写生效（实际后写覆盖）。

## ServiceSpec 五字段 config_digest 与 argv 重建

- **五字段与摘要**：`ServiceSpec` 的业务字段为 `engine`、`model_identity`、`endpoint`、`served_model_id`、`configuration`；`config_digest` 是这五项规范 JSON 的 SHA-256（**不包含 `config_digest` 自身**）。
- **`ensure` 的绑定校验**（`model-service-ready/scripts/run.py`）：
  1. `spec.config_digest`、`spec.model_identity`、`spec.configuration` 必须非空，否则 `INVALID_CONFIG`；
  2. `launch.argv` 存在且 `launch.spec_digest == digest(launch.argv)`，`spec.engine in ("vllm","sglang")`，否则 `INVALID_CONFIG`；
  3. `spec.config_digest == digest({engine, model_identity, endpoint, served_model_id, configuration})`，否则 `CONFIG_UNPROVEN`；
  4. `launch.configuration == spec.configuration` 且 `launch.service_spec == spec`，否则 `CONFIG_UNPROVEN`；
  5. `configuration` 为 dict 且必须包含 `executable`、`model_path`、`host`、`port`、`tensor_parallel_size`、`extra_args` 六键（实际代码 `all(k in config for k in (...))` 只检查存在性、允许额外键，不能推断只含六键）；`extra_args` 为 `list[str]`；`reserved = {"--model","--model-path","--host","--port","--tensor-parallel-size","--tp-size"}` 不得出现在 `extra_args`（否则 `CONFIG_UNPROVEN`）；
  6. **逐项重建 argv 比对**：
     - vLLM：`[executable, "serve", model_path, "--host", host, "--port", str(port), "--tensor-parallel-size", str(tp)] + extra`
     - SGLang：`[executable, "-m", "sglang.launch_server", "--model-path", model_path, "--host", host, "--port", str(port), "--tp-size", str(tp)] + extra`
     要求 `launch.argv == argv`，且 `launch.config_digest == spec.config_digest`，否则 `CONFIG_UNPROVEN`。
- **overrides 拒绝**：`ensure` 的 `endpoint`/`model`/`expected_config_digest` 若与 ServiceSpec 不一致 → `CONFIG_UNPROVEN`；`timeout_seconds` 默认 120，必须是非 bool 的 int/float、有限且 >0，否则 `INVALID_CONFIG`，且在网络访问与提交进程之前拒绝。

**反例**：`config_digest` 只对 `configuration` 或包含自身摘要；`launch.argv` 与 `configuration` 参数一致就跳过重建比对；允许在 `extra_args` 里放 `--host` 绕过审核配置；把超时校验放到远端请求之后。

## ensure/health 探活与端口归属证明

- **endpoint 校验**：必须为 `http`/`https`、含 hostname，且不得含 username/password（否则 `Invalid service endpoint`）。health 对 `<endpoint>/v1/models` 做 timeout 8 探测。
- **health 判定**：
  - 可达时：`data[].id` 必须包含 `expected_model`，否则 `MODEL_MISMATCH`（附实际 ids）；
  - 若存在 `expected_config_digest`：还要求 `handle.config_digest == expected` 且 `handle.target == target`，`observe` 得到 `job_state == RUNNING` 且 `process.spec_digest == handle.spec_digest`，否则 `CONFIG_UNPROVEN`（"模型列表正确"不等于"是该配置启动的进程"）；
  - **端口归属证明**：读取 `/proc/<pid>/fd` 中 `socket:[inode]` 集合，与 `/proc/net/tcp`、`/proc/net/tcp6` 中本地端口匹配、状态 `0A`（LISTEN）且 inode 属于该 PID 的记录求交；要求 `owns_port`，否则 `CONFIG_UNPROVEN`。
- **已知限制**：当前监听端口证据只检查记录的主 PID；子进程持有端口时可能保守拒绝。该限制尚待目标版本真实进程树验证，不应标记为完整服务集成通过。

**反例**：只看 `/v1/models` 模型名一致就判配置一致；只查端口在监听不证明属于记录的 PID；子进程持端口时把保守拒绝当服务故障。

## 闭环验证脚本的 vLLM 参数与探活要点

`verify_model_serve.sh`（`code`）是 `start|check|test|cleanup` 四命令闭环（完整脚本细节见[服务就绪判定与健康检查](serving-readiness-and-health.md)，此处只列与配置绑定相关的要点）：

- 无子命令先打印用法并 `exit 2`（避免未设 env 时 `require` 先报 FATAL 掩盖用法错误）；必需 `RUNTIME_MODE`/`RUNTIME_VALUE`/`MODEL_PATH`/`TP`/`PORT`；默认 `MAX_MODEL_LEN=32768`、`GPU_MEM_UTIL=0.9`；
- 服务命令 `vllm serve '$MODEL_PATH' -tp '$TP' --max-model-len '$MAX_MODEL_LEN' --gpu-memory-utilization '$GPU_MEM_UTIL' --port '$PORT' $EXTRA_ARGS` 后台启动；
- `check` 以 `/health` 返回 HTTP 200 判 `READY`（进程匹配用 `pgrep -f 'serve .*--port $PORT'` 规避 cli 转发后 `"vllm serve"` 不连续）；日志 `grep Traceback` 输出首 15 行（`head 20`）；
- `test` 向 `/v1/completions` POST `{"prompt":"hello","max_tokens":8}`，HTTP 200 且含 `"choices"` → `INFER_OK`；`cleanup` 输出 `CLEANUP_OK`/`CLEANUP_FAIL`，调用方写入 `cleanup_status`，失败不得被推理成功掩盖，日志保留。

**反例**：用 `pgrep -f "vllm serve"` 匹配不到经 cli 转发的进程；把后台启动成功当服务已启动；cleanup 失败被推理成功掩盖。

## 证据与适用范围

- 来源为本地只读工作区 `metax_agent4kernel_all-master` 的内部文档与脚本；`sources/evidence/agent4kernel-serve/manifest.tsv` 只记录相对路径、原字节 SHA-256 与行数，不复制原文源码/大表。
- 类别划分：`sglang-serve/SKILL.md`、`references/execution.md` 为内部规范/参考（`doc`）；`vllm-serve/scripts/{run,plan}.py`、`sglang-serve/scripts/plan.py`、`model-service-ready/scripts/run.py`、`model-serve-verify/scripts/verify_model_serve.sh` 为脚本实现事实（`code`）。
- 约束边界：规则为内部启动/就绪契约，不是 vLLM/SGLang 上游标准；端口归属证明依赖 Linux procfs（`/proc/<pid>/fd`、`/proc/net/tcp{,6}`），非 Linux 目标不适用；`-tp` 短选项、`runtime_profile` 可选、`vllm stop` 单 PID 无进程组、监听端口只查主 PID 等为源实现现状/限制，需按目标版本复核；无目标环境实测或性能声明。
- 相关卡片：需要判断探针端点、双探活裁决或超时语义时跳转到[服务就绪判定与健康检查](serving-readiness-and-health.md)；需要拆解 teardown 六动作、进程组停止与残留复查时跳转到[服务生命周期与清理](serving-lifecycle-and-teardown.md)；需要推导 `gpu_memory_utilization`、TP/PP/DP 候选与 `max_model_len` 时跳转到[vLLM 服务参数推导](vllm-serve-params-planning.md)（MetaX 默认常量见 [MetaX companion](../../vllm/guides/serve-params-proposal.md)）；MACA 专属选卡、`mx-smi` 与双可见性变量见 [MACA 服务就绪与健康检查](../../../metax/maca/guides/maca-serving-readiness-and-health.md)。
