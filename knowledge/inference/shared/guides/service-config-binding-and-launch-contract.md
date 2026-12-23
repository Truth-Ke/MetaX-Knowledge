---
type: Guide
title: 推理服务启动规划与配置绑定契约：extra_args/ServiceSpec digest、argv 重建与端口归属证明
description: 汇总 vllm-serve run.py 与 vllm/sglang plan.py 的启动/停止计划规则（action start/stop、launch_mode background/foreground、extra_args 禁覆盖基础旗标且不得重复、runtime_profile 需 engine/tool_version/supported_flags、served_model_id 解析、same-shell nohup/setsid 与进程组 stop）、model-service-ready 的 ServiceSpec/LaunchSpec 配置绑定（5 字段 engine/model_identity/endpoint/served_model_id/configuration 规范 JSON SHA-256、configuration 至少含 6 键（实现只检查存在性，不拒绝额外键）、ensure 重建 argv 比对与 reserved keys、/v1/models data[].id 含 expected_model 否则 MODEL_MISMATCH、/proc socket inode ∩ /proc/net/tcp{,6} LISTEN(0A) 端口归属证明、日志 domain+sha256+bytes 引用完整性、http/https 禁 userinfo、timeout 有限正数前置拒绝、超时保留 handle），以及 t-step3 SGLang 参考的通用端口选择 30000..30005 ss -ltnH、poller 状态机、300s possibly_stalled/1800s 决策、exit 137/-9+oom_kill_delta>0→CONTAINER_MEMORY_OOM 与原子 exitcode。来源为本地内部 workflow 文档/脚本清单。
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
- key: tstep3
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-serve/references/sglang-serve.md#L202-L352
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
- t-step3 poller CONTAINER_MEMORY_OOM
platforms:
- unknown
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
- id: ensure-health-logs
  kind: code
  section: ensure/health 探活、日志引用与端口归属证明
  scope:
    platforms: any
  evidence:
  - ready-run
  - ready-exec
  locator: metax_atomic_skills/skills/model-service-ready/scripts/run.py#L16-L81; metax_atomic_skills/skills/model-service-ready/references/execution.md#L1-L20
  note: endpoint 必须是 http/https 且含 hostname、不得含 username/password（否则 Invalid service endpoint）；health 由远端 python3 -c urllib 对 <endpoint>/v1/models 做 timeout 8 探测。logs/fetch-logs：log_ref.domain 的 kind==target.domain、connection_ref==target.connection_ref、container_id==target.container_id 否则 LOG_UNAVAILABLE；远端读取 path 计算 sha256/bytes/base64，要求与 log_ref.sha256/bytes 一致否则 LOG_UNAVAILABLE（日志变化须刷新引用）；fetch-logs 原子独占写 service-<sha256[:12]>.log；log_excerpt 只返回尾部 20000 字节并脱敏。health 可达时要求 data[].id 含 expected_model 否则 MODEL_MISMATCH（附 actual ids）；若存在 expected config_digest，还必须 handle.config_digest==expected 且 handle.target==target、observe job_state==RUNNING 且 process.spec_digest==handle.spec_digest（否则 CONFIG_UNPROVEN）；端口归属证明用远端 python 读 /proc/<pid>/fd 中 socket:[inode] 集合，与 /proc/net/tcp 与 /proc/net/tcp6 中本地端口匹配、状态 0A(LISTEN) 且 inode 属于该 PID 的记录求交，要求 owns_port 否则 CONFIG_UNPROVEN。不可达时：非 ensure 操作 SERVICE_TIMEOUT；ensure 若有 handle 先 observe 要求 job_state==RUNNING 否则 SERVICE_TIMEOUT（不重复启动）；无 handle 必须显式 remote_job_dir（否则
    INVALID_CONFIG），提交 handle name=serve-<config_digest[:16]> 并写 handle JSON，轮询 health 直至 timeout；状态离开 RUNNING/UNKNOWN/PREPARED 即停止等待；超时抛 SERVICE_TIMEOUT 并保留 process_handle 与原 job 可观察。execution.md：容器 exec -d、主机 user systemd-run；运行中日志变化需更新引用。限制：当前监听端口证据只检查记录的主 PID，子进程持有端口时可能保守拒绝；该限制尚待目标版本真实进程树验证，不应标记为完整服务集成通过。
- id: tstep3-poller
  kind: doc
  section: SGLang t-step3 端口、poller 与容器 OOM 归因
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - tstep3
  locator: metax_atomic_skills/skills/sglang-serve/references/sglang-serve.md#L202-L352
  note: 适用范围：MACA 上的 SGLang-MetaX 量化测试容器（使用 mx-smi 与 MACA/CUDA 双可见性变量）；c500/c550/c600u 为栈可移植分类，源文未逐 SKU 实测。端口候选固定 30000,30001,30002,30003,30004,30005，逐端口在宿主机执行 ss -ltnH 'sport = :<PORT>'（禁止远端 for port 循环，避免变量被本地 shell 提前展开；每次一条已替换字面量端口的命令）；输出为空端口空闲记 API_PORT；非空时用 docker exec container python health_probe.py --port --endpoint get_model_info --expect '<SERVE_MODEL_PATH>' 探测，退出 0 视为当前工作流残留服务并跳过选卡/启动直接 ready 终验，否则尝试下一个；全部占用且无当前模型服务 FATAL。选卡在宿主机 mx-smi，保存 attempt 日志，解析 Process 表选未出现的最小 RUNTIME_TP_SIZE 张 GPU 为 GPU_IDS；空闲 GPU 不足 NEEDS_AGENT 附 mx-smi 摘要，不把 --tp 改小绕过（W8A8 serve 的 TP 必须来自已确认 RUNTIME_PARAMETERS；MetaX 设备变量与选卡细节见 metax/maca/guides/maca-serving-readiness-and-health）。ENV_PARAMS 为空不插入；分号分隔 KEY=VAL 转多行 export KEY=VAL；不得把 ENV_PARAMS 明文写进 result/报告/命令预览，只记录 key 数量或脱敏 key 列表。新 attempt 用唯一远程目录 /tmp/sglang_quant_t-step3/attempt-<N>；若已有 job.pid 先调 poller，pid_alive=true、state_inconsistent=true 或缺退出证据时不得覆盖目录或重复启动。启动命令 docker exec -d container bash -lc 'echo $$ > job.pid; <exports>; export CUDA_VISIBLE_DEVICES=<GPU_IDS>;
    export MACA_VISIBLE_DEVICES=<GPU_IDS>; python -m sglang.launch_server --model-path <SERVE_MODEL_PATH> <RUNTIME_PARAMETERS> --host 0.0.0.0 --port <API_PORT> > job.log 2>&1; rc=$?; printf "%s\n" "$rc" > job.exitcode.tmp; mv job.exitcode.tmp job.exitcode; exit "$rc"'，远端 $$/$?/$rc 反斜杠保护；test -s job.pid 缺失只重试该有界检查，仍缺失 NEEDS_AGENT 不重复启动；立即写 .workflow_state.json WAITING_ASYNC 状态字段。每轮仅执行并消费一行有界 JSON poller（tstep3_poll.py --job-dir --port --expect），原样保存 poll.attempt-<N>.json 与 poll.json，总控不得自行组合 PID/exitcode/探针/日志重判；决策表：SUCCESS 拉 job.log 写成功 result 后跑 success gate；WAITING_ASYNC 按 next_poll_seconds 继续；FAIL+CONTAINER_MEMORY_OOM 保留日志与 oom_kill_delta 返回 RAISE_CONTAINER_MEMORY_OR_RECREATE（不得解释为 TP 太小或自动扩容）；FAIL+CLASSIFY_EXIT 拉日志后运行 tstep3_diagnose_log.py 不提前归因；NEEDS_AGENT 保留进程现场按 decision_required 请求决策；ERROR 保存 poller 输出。Init torch distributed begin 且 pid_alive=true 保持 WAITING_ASYNC；日志 300s 未变化只设 possibly_stalled=true；累计 1800s 仍未 ready 返回 KEEP_WAITING_OR_STOP_RETRY，先保存 poll JSON/完整日志/mx-smi 并用有界 ps
    -o pid,ppid,stat,etime,cmd -p <PID> --ppid <PID> 保存快照。Poller JSON 含容器 memory limit/current、oom_kill_baseline、oom_kill_count、oom_kill_delta；仅当退出码 137/-9 且本 attempt oom_kill_delta>0 才允许归因 CONTAINER_MEMORY_OOM，并立即请求用户选择，未经确认不 kill/不重启/不改 TP/不停止或删除容器；MISSING_EXIT_EVIDENCE 与状态冲突只写 NEEDS_AGENT 不生成具体根因。成功/失败/中止前先拉回容器内 serve 日志到本地 raw.attempt-<N>.log 与 raw.log；result 保留 attempts_detail 每项含 attempt/runtime_tp_size/gpu_ids/runtime_parameters/diagnosis_code/raw_log；写 SUCCESS 前本地运行 tstep3_success_gate.py --work-dir（退出 0 才允许写 SUCCESS 或保持 SKIPPED；校验 raw log ready marker，接受旧 raw probe marker 或 poll.json 中 ready=true/model_matched=true 的成功证据）；成功后追加 .workflow_env API_ENDPOINT=http://localhost:<API_PORT>、API_PORT、PY_BIN，下游必须显式使用该端口不得假设固定 30000。
- id: verify-script-contract
  kind: code
  section: 闭环验证脚本要点
  scope:
    platforms: any
  evidence:
  - verify-script
  - ready-exec
  locator: metax_atomic_skills/skills/model-serve-verify/scripts/verify_model_serve.sh#L29-L177; metax_atomic_skills/skills/model-service-ready/references/execution.md#L1-L20
  note: 无子命令先报用法 exit 2；必需 env RUNTIME_MODE/RUNTIME_VALUE/MODEL_PATH/TP/PORT；默认 CONTAINER_NAME=vllm-verify-shard、LOG_FILE=$MODEL_PATH/.workflow_jobs/verify-run/server.log、MAX_MODEL_LEN=32768、GPU_MEM_UTIL=0.9；SERVE_CMD 用 vllm serve '$MODEL_PATH' -tp '$TP' --max-model-len '$MAX_MODEL_LEN' --gpu-memory-utilization '$GPU_MEM_UTIL' --port '$PORT' $EXTRA_ARGS > '$LOG_FILE' 2>&1；image 模式 docker rm -f 同名后 docker run -d --name ... --ipc=host -p PORT:PORT -v MODEL_PATH:MODEL_PATH $RUNTIME_EXTRA <image> bash -lc "$SERVE_CMD"（docker run -d rc=0 不代表 vLLM 正常）；container 模式先 mkdir/touch LOG_FILE 失败即 FATAL（模型目录是否挂载），再 docker exec -d（rc=0 不代表进程存活）；check 分模式：image 模式用 docker inspect 判断同名容器存在且 Status 非 exited（不跑 pgrep）；container 模式用 pgrep -f 'serve .*--port $PORT' 判存活（规避 cli 转发导致 "vllm serve" 不连续），probe_health 在 image 模式宿主机 curl、container 模式进容器 curl -s -m 5 /health 200 判 READY，日志 grep Traceback 输出首 15 行、head 20；test POST /v1/completions {"prompt":"hello","max_tokens":8} 判 HTTP 200 且含 choices → INFER_OK；cleanup
    输出 CLEANUP_OK/CLEANUP_FAIL 并单独写入 cleanup_status，不被推理成功掩盖；日志保留在 LOG_FILE。
- id: scope-boundary
  kind: doc
  section: 证据与适用范围
  scope:
    platforms: any
  evidence:
  - manifest-obs
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 来源为本地只读工作区 metax_agent4kernel_all-master 的内部 workflow 文档/脚本；manifest.tsv 只记录相对路径、原字节 SHA256 与行数。规则为内部启动/就绪契约（doc/code）而非 vLLM/SGLang 上游标准；端口归属证明依赖 Linux procfs（/proc/<pid>/fd、/proc/net/tcp{,6}），非 Linux 目标不适用；-tp 短选项、runtime_profile 可选、vllm stop 单 PID 无进程组、监听端口只查主 PID 等为源实现现状/限制，需按目标版本复核；t-step3 端口/轮询规则出自 SGLang-MetaX 量化 workflow 参考文档（本卡证据清单只含参考文档，未把 helper 脚本列为观测来源），MetaX 专属 SGLang 量化启动约束与选卡细节见 metax/maca/guides/maca-serving-readiness-and-health。README 仅为证据清单辅助说明，不是 source 原文或技术依据。
---
## 结论速览

- **配置绑定先看摘要与 argv 重建**：`ServiceSpec` 的 `config_digest` 绑定 `engine/model_identity/endpoint/served_model_id/configuration` 五字段；`ensure` 会复算摘要并按 `configuration` 重建 argv 逐项比对，任何覆盖 `--host/--port/--model/--model-path/--tensor-parallel-size/--tp-size` 或摘要不一致都会被拒绝。
- **就绪不等于配置正确**：`/v1/models` 命中模型名只证明模型列表；若要求配置证明，还需 `handle.config_digest`、进程摘要（`job_state==RUNNING`）与 `/proc` 端口归属证明（当前仅查记录的主 PID，子进程持端口可能保守拒绝）。
- **高风险示例只作语义说明**：下文 `verify_model_serve.sh` 的 `docker rm -f`/`--ipc=host`/`-v` 与 t-step3 的后台启动命令是源脚本行为，含强制删容器、共享宿主 IPC 命名空间和绑定挂载等风险，不应直接照抄执行；先确认专用测试环境、容器名与路径归属。
- **平台边界**：vLLM 配置绑定与通用 port/poller 规则来自内部 workflow；t-step3 部分仅适用于 MACA 上的 SGLang-MetaX 量化测试栈，`c500/c550/c600u` 为栈级分类而非逐 SKU 实测。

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
  - vLLM：`model_path` 必填；`port` 1..65535；`tensor_parallel_size >= 1`；默认 `vllm_bin=/opt/conda/bin/vllm`、`log_path=/tmp/vllm-serve.log`、`pid_path=/tmp/vllm-serve.pid`；start 命令 `nohup <vllm_bin> serve ... & echo $! > <pid>`（`serve_mode=background-nohup`，same-shell 使 `$!` 指向 serve 而非 SSH/docker exec）；stop 仅对记录的单 PID `kill $pid`、等待超时后 `kill -9 $pid`、`rm -f pid`。
  - SGLang：默认 `port=30000`、`python_bin=/opt/conda/bin/python3`、`log_path=/tmp/sglang-serve.log`、`pid_path=/tmp/sglang-serve.pid`；start 命令 `nohup setsid <python> -m sglang.launch_server --model-path ... --host ... --port ... --tp-size ... & echo $! > <pid>`（`serve_mode=background-nohup-setsid`，`health_endpoint=http://127.0.0.1:<port>/health`）；stop 用 `kill -TERM -- -$pid` 轮询 → `kill -KILL -- -$pid` → `rm -f pid`；pid 文件缺失 `exit 1`（不是本 skill 启动的服务就不碰）。`sglang-serve/SKILL.md` 声明 `launch_mode` enum `background/foreground/legacy`（默认 background）、`port` 默认 30000、`tensor_parallel_size >= 1`、`timeout_seconds` 默认 30、`service_spec` 必填六字段且仅 foreground start 支持。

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

## ensure/health 探活、日志引用与端口归属证明

- **endpoint 校验**：必须为 `http`/`https`、含 hostname，且不得含 username/password（否则 `Invalid service endpoint`）。health 用远端 `python3 -c` urllib 对 `<endpoint>/v1/models` 做 timeout 8 探测。
- **日志引用（logs/fetch-logs）**：
  - `log_ref.domain` 必须满足 `kind == target.domain`、`connection_ref == target.connection_ref`、`container_id == target.container_id`，否则 `LOG_UNAVAILABLE`；
  - 远端读取 `path` 计算 `sha256`/`bytes`/base64，要求与 `log_ref.sha256`/`bytes` 一致，否则 `LOG_UNAVAILABLE`（日志变化必须先刷新引用再读）；
  - `fetch-logs` 以独占方式原子写 `output_dir/service-<sha256[:12]>.log`；
  - `log_excerpt` 只返回尾部 20000 字节并脱敏；运行中日志变化需更新引用（`execution.md`）。
- **health 判定**：
  - 可达时：`data[].id` 必须包含 `expected_model`，否则 `MODEL_MISMATCH`（附实际 ids）；
  - 若存在 `expected_config_digest`：还要求 `handle.config_digest == expected` 且 `handle.target == target`，`observe` 得到 `job_state == RUNNING` 且 `process.spec_digest == handle.spec_digest`，否则 `CONFIG_UNPROVEN`（"模型列表正确"不等于"是该配置启动的进程"）；
  - **端口归属证明**：远端 python 读取 `/proc/<pid>/fd` 中 `socket:[inode]` 集合，与 `/proc/net/tcp`、`/proc/net/tcp6` 中本地端口匹配、状态 `0A`（LISTEN）且 inode 属于该 PID 的记录求交；要求 `owns_port`，否则 `CONFIG_UNPROVEN`。
- **ensure 启动与超时**：
  - 不可达时非 `ensure` 操作返回 `SERVICE_TIMEOUT`；
  - `ensure` 有 `handle`：先 `observe`，要求 `job_state == RUNNING`，否则 `SERVICE_TIMEOUT`（不重复启动，先检查再决定）；
  - `ensure` 无 `handle`：必须显式提供 `remote_job_dir`（否则 `INVALID_CONFIG`），提交 handle `name="serve-"+config_digest[:16]` 并写 `work/service-<config_digest[:16]>.json`；容器内用 `exec -d`，主机构建 `user systemd-run`（`execution.md`）；
  - 轮询 `health` 直至 `deadline`；`observe` 的 `job_state` 离开 `RUNNING`/`UNKNOWN`/`PREPARED` 即停止等待；sleep `min(2, remaining)`；超时抛 `SERVICE_TIMEOUT` 并保留 `process_handle` 与原 job 可观察（不重复启动）。
- **已知限制**：当前监听端口证据只检查记录的主 PID；子进程持有端口时可能保守拒绝。该限制尚待目标版本真实进程树验证，不应标记为完整服务集成通过。

**反例**：只看 `/v1/models` 模型名一致就判配置一致；日志被更新后仍用旧 sha256 引用读数；只查端口在监听不证明属于记录的 PID；超时后重新提交导致双实例；子进程持端口时把保守拒绝当服务故障。

## SGLang t-step3 端口、poller 与容器 OOM 归因

该部分来自 SGLang 量化测试服务参考文档（`doc`；本卡证据清单只含参考文档，不把未收录的 helper 脚本当作已观测实现）。它面向 MACA 上的 SGLang-MetaX 量化测试栈（依赖 `mx-smi`、`CUDA_VISIBLE_DEVICES` 与 `MACA_VISIBLE_DEVICES`），`c500/c550/c600u` 是栈可移植分类而非逐 SKU 实测：

- **端口探测**：候选固定 `30000, 30001, 30002, 30003, 30004, 30005`；逐端口在宿主机执行 `ss -ltnH 'sport = :<PORT>'`（禁止远端 `for port in ...` 循环，避免 `$port` 被本地 shell 提前展开；每次只发一条已替换为字面量端口的命令）。输出为空 → 端口空闲记 `API_PORT`；输出非空 → `docker exec <container> <PY_BIN> /tmp/health_probe.py --port <PORT> --endpoint get_model_info --expect '<SERVE_MODEL_PATH>'`，退出 0 视为当前工作流残留服务并跳过选卡/启动直接进入 ready 终验，否则尝试下一个端口；全部占用且无当前模型服务 → `FATAL`。
- **选卡**：宿主机 `mx-smi`（保存 attempt 日志与稳定副本），解析 `Process` 表选未出现在进程表中的最小 `RUNTIME_TP_SIZE` 张 GPU 为 `GPU_IDS`；空闲 GPU 不足 → `NEEDS_AGENT` 附 `mx-smi` 摘要，不把 `--tp` 改小绕过（W8A8 serve 的 TP 必须来自已确认的 `RUNTIME_PARAMETERS`）。MetaX 设备变量/双可见性导出与选卡细节见 [MACA 服务就绪与健康检查](../../../metax/maca/guides/maca-serving-readiness-and-health.md) 的 SGLang-MetaX 量化测试 serve 约束与选卡章节。
- **可续跑 serve job**：
  - `ENV_PARAMS` 为空不插入；为分号分隔 `KEY=VAL` 时转多行 `export KEY=VAL`；不得把 `ENV_PARAMS` 明文写进 result.json、报告或命令预览，只记录 key 数量或脱敏 key 列表；
  - 每次新 attempt 用唯一目录 `/tmp/sglang_quant_t-step3/attempt-<N>`；若目录已有 `job.pid`，先调 poller；`pid_alive=true`、`state_inconsistent=true` 或缺失退出证据时不得覆盖目录或重复启动，续跑或按 `decision_required` 请求处理；
  - 启动（`docker exec -d` 包装 shell）：
    ```bash
    echo $$ > <REMOTE_JOB_DIR>/job.pid;
    <ENV_PARAMS_EXPORTS>
    export CUDA_VISIBLE_DEVICES=<GPU_IDS>
    export MACA_VISIBLE_DEVICES=<GPU_IDS>
    <PY_BIN> -m sglang.launch_server --model-path <SERVE_MODEL_PATH> <RUNTIME_PARAMETERS> --host 0.0.0.0 --port <API_PORT> > <REMOTE_JOB_DIR>/job.log 2>&1;
    rc=$?; printf "%s\n" "$rc" > <REMOTE_JOB_DIR>/job.exitcode.tmp; mv <REMOTE_JOB_DIR>/job.exitcode.tmp <REMOTE_JOB_DIR>/job.exitcode; exit "$rc"
    ```
    远端 `$$`、`$?`、`$rc` 必须反斜杠保护不被本地 shell 展开；`test -s job.pid` 首次检查失败只重试该有界检查，仍缺失返回 `NEEDS_AGENT`，不重复启动；启动后立即写 `.workflow_state.json`（`WAITING_ASYNC`、`attempts`、`api_port`、`remote_log`、`remote_container`、`remote_job_dir`、`attempt`、`started_at`、`completed_at: null` 等）。
- **单一 poller**：每轮执行并消费一行有界 JSON（`tstep3_poll.py --job-dir <REMOTE_JOB_DIR> --port <API_PORT> --expect '<SERVE_MODEL_PATH>'`），原样保存 `poll.attempt-<N>.json` 与稳定副本 `poll.json`；总控只按 poller 输出，不得自行组合 PID、exitcode、探针失败或日志内容重判：

| `workflow_status` | 动作 |
| --- | --- |
| `SUCCESS` | 拉取 `job.log`，写成功 result 后运行 success gate |
| `WAITING_ASYNC` | 写回 poller 摘要，按 `next_poll_seconds` 继续 |
| `FAIL` + `CONTAINER_MEMORY_OOM` | 保留日志与 `oom_kill_delta`，返回 `RAISE_CONTAINER_MEMORY_OR_RECREATE`；不得解释为 TP 太小或自动扩容 |
| `FAIL` + `CLASSIFY_EXIT` | 拉取日志后运行 `tstep3_diagnose_log.py`，不得提前归因 |
| `NEEDS_AGENT` | 保留进程和现场，按 `decision_required` 请求决策 |
| `ERROR` | 返回 `ERROR` 并保存 poller 输出 |

- **等待与超时**：`Init torch distributed begin` 且 `pid_alive=true` 必须保持 `WAITING_ASYNC`；日志 300 秒未变化只设 `possibly_stalled=true`；累计 1800 秒仍未 ready 返回 `KEEP_WAITING_OR_STOP_RETRY`；此时先保存 poller JSON、完整日志、`mx-smi`，并用有界命令保存 PID/直接子进程快照 `ps -o pid,ppid,stat,etime,cmd -p <PID> --ppid <PID>`。
- **容器内存 OOM 归因**：poller JSON 包含容器 memory limit/current、`oom_kill_baseline`、`oom_kill_count`、`oom_kill_delta`；**只有退出码为 137/-9 且本 attempt 的 `oom_kill_delta > 0`** 才允许归因 `CONTAINER_MEMORY_OOM`；Agent 必须立即请求用户选择，未经确认不 kill、不重启、不改 TP、不停止或删除容器；`MISSING_EXIT_EVIDENCE` 与状态冲突只能写 `NEEDS_AGENT`，不得生成具体根因。
- **日志与结果**：成功、失败或中止前都必须先把容器内 serve 日志拉回本地 `raw.attempt-<N>.log` 与稳定 `raw.log`（大日志用 remote-ssh/scp wrapper 复制；只需摘要时可保留有界 `tail -n 2000`，但成功结果 `raw_log` 仍指向本地日志文件）；result 保留结构化 `attempts_detail`，每项至少含 `attempt`、`runtime_tp_size`、`gpu_ids`、`runtime_parameters`、`diagnosis_code`、`raw_log`。写 `SUCCESS` 前运行本地 `tstep3_success_gate.py --work-dir "$WORK_DIR"`，退出码 0 才允许写 `SUCCESS` 或保持 `SKIPPED`（gate 校验 raw log ready marker，接受旧 raw probe marker 或 poll.json 中 `ready=true`、`model_matched=true` 的成功证据）；成功后追加 `.workflow_env`：`API_ENDPOINT=http://localhost:<API_PORT>`、`API_PORT=<API_PORT>`、`PY_BIN=<PY_BIN>`；`API_PORT` 为整数值，下游必须显式使用不得假设固定 30000。

**反例**：远端 `for port` 循环变量被本地展开；已有 `job.pid` 时直接覆盖目录重启；把 exit 137 一律归因为 TP 太小或容器 OOM（需 `oom_kill_delta>0`）；再用假 `curl` 结果重判 poller 已给出的状态；把 ENV_PARAMS 明文写进结果/预览；未过 success gate 就写 SUCCESS。

## 闭环验证脚本要点

`verify_model_serve.sh`（`code`）是 `start|check|test|cleanup` 四命令闭环（完整脚本细节见[服务就绪判定与健康检查](serving-readiness-and-health.md)，此处只列与配置绑定相关的要点）：

- 无子命令先打印用法并 `exit 2`（避免未设 env 时 `require` 先报 FATAL 掩盖用法错误）；必需 `RUNTIME_MODE`/`RUNTIME_VALUE`/`MODEL_PATH`/`TP`/`PORT`；默认 `CONTAINER_NAME=vllm-verify-shard`、`LOG_FILE=$MODEL_PATH/.workflow_jobs/verify-run/server.log`、`MAX_MODEL_LEN=32768`、`GPU_MEM_UTIL=0.9`；
- 服务命令 `vllm serve '$MODEL_PATH' -tp '$TP' --max-model-len '$MAX_MODEL_LEN' --gpu-memory-utilization '$GPU_MEM_UTIL' --port '$PORT' $EXTRA_ARGS > '$LOG_FILE' 2>&1`；
- `image` 模式脚本会先对同名容器执行 `docker rm -f`（强制停止并删除同名容器，具破坏性；直接运行前须确认该名称专属本次验证且不是其他服务），再用 `--ipc=host`（共享宿主 IPC 命名空间、降低隔离）、端口映射与 `-v <MODEL_PATH>:<MODEL_PATH>`（把宿主模型目录绑定挂载进容器）启动验证容器；这些是源脚本行为与风险点，不应直接照抄执行，只在受控测试环境核对容器名/路径后使用。`docker run -d` rc=0 不代表 vLLM 正常；`container` 模式先 `mkdir -p`/`touch LOG_FILE` 失败即 `FATAL`（模型目录挂载问题），再 `docker exec -d`（rc=0 不代表进程存活）；
- `check` 分模式：`image` 模式用 `docker inspect` 检查同名容器存在且 `"Status"` 非 `"exited"`（不跑 `pgrep`）；`container` 模式在容器内用 `pgrep -f 'serve .*--port $PORT'` 匹配进程（规避 cli 转发后 `"vllm serve"` 不连续）；`probe_health` 在 image 模式宿主机 curl、container 模式进容器 curl `-s -m 5` `/health`，200 判 `READY`；日志 `grep Traceback` 输出首 15 行（`head 20`）；
- `test` 在对应命名空间 `POST /v1/completions`（`{"prompt":"hello","max_tokens":8}`），HTTP 200 且含 `"choices"` → `INFER_OK`；`cleanup` 输出 `CLEANUP_OK`/`CLEANUP_FAIL`，调用方写入 `cleanup_status`，失败不得被推理成功掩盖，日志保留在 `LOG_FILE`。

**反例**：用 `pgrep -f "vllm serve"` 匹配不到经 cli 转发的进程；container 模式不预先 touch 日志导致定位不清；把 `docker exec -d` rc=0 当服务已启动；cleanup 失败被推理成功掩盖。

## 证据与适用范围

- 来源为本地只读工作区 `metax_agent4kernel_all-master` 的内部 workflow 文档与脚本；`sources/evidence/agent4kernel-serve/manifest.tsv` 只记录相对路径、原字节 SHA-256 与行数，不复制原文源码/大表。
- 类别划分：`sglang-serve/SKILL.md`、`references/execution.md`、`references/sglang-serve.md` 为内部规范/参考（`doc`）；`vllm-serve/scripts/{run,plan}.py`、`sglang-serve/scripts/plan.py`、`model-service-ready/scripts/run.py`、`model-serve-verify/scripts/verify_model_serve.sh` 为脚本实现事实（`code`）。
- 约束边界：规则为内部启动/就绪契约，不是 vLLM/SGLang 上游标准；端口归属证明依赖 Linux procfs（`/proc/<pid>/fd`、`/proc/net/tcp{,6}`），非 Linux 目标不适用；`-tp` 短选项、`runtime_profile` 可选、`vllm stop` 单 PID 无进程组、监听端口只查主 PID 等为源实现现状/限制，需按目标版本复核；t-step3 端口/轮询规则出自 SGLang-MetaX 量化 workflow 参考文档（本卡证据清单只含参考文档，未把 helper 脚本列为观测来源），MetaX 专属 SGLang 量化启动约束与选卡细节见 [MACA 服务就绪与健康检查](../../../metax/maca/guides/maca-serving-readiness-and-health.md)；无目标环境实测或性能声明。
- 相关卡片：需要判断探针端点、双探活裁决或超时语义时跳转到[服务就绪判定与健康检查](serving-readiness-and-health.md)；需要拆解 teardown 六动作、进程组停止与残留复查时跳转到[服务生命周期与清理](serving-lifecycle-and-teardown.md)；需要推导 `gpu_memory_utilization`、TP/PP/DP 候选与 `max_model_len` 时跳转到[vLLM 服务参数推导](vllm-serve-params-planning.md)（MetaX 默认常量见 [MetaX companion](../../vllm/guides/serve-params-proposal.md)）；MACA 专属选卡、`mx-smi` 与双可见性变量见 [MACA 服务就绪与健康检查](../../../metax/maca/guides/maca-serving-readiness-and-health.md)。
