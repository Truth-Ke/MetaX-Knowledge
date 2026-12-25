---
type: Guide
title: 推理服务就绪判定与健康检查：端点口径、双探活、致命日志与超时契约
description: 汇总 vLLM/SGLang 推理服务的就绪与健康判定通用协议：/v1/models（含 model_path 匹配）与 /health、POST /v1/completions 冒烟按引擎×目的分工；host 直连+容器内双探活与裁决 SUCCESS/NEEDS_AGENT/FAILED（rc 0/10/11/12）；致命日志 8 词与代码 tail -120（参考文档“前 120 行”冲突，以代码为准）；300s 日志静止/1800s 阶段/2h 墙钟超时与轮询节奏；SGLang 进程组 SIGTERM→30s→SIGKILL 与 vLLM 单 PID 停止差异；model-serve-verify 启动/进程匹配/冒烟/清理；extra_args 禁覆盖基础旗标与 served_model_id 解析。来源为本地内部 workflow 规范/脚本清单。
tags:
- task.validation
- task.debugging
- topic.model_serving
- topic.deployment
- topic.runtime
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: serve-readiness
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-test-serve/references/serve-readiness.md#L7-L115
- key: health-skill
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/service-health-check/SKILL.md#L69-L138
- key: health-ref
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/service-health-check/references/health-check.md#L21-L68
- key: health-terms
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/service-health-check/scripts/health_check.py#L25-L34
- key: health-decide
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/service-health-check/scripts/health_check.py#L128-L151
- key: health-tail
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/service-health-check/scripts/health_check.py#L255-L263
- key: sglang-source
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-serve/references/source-v1.md#L7-L27
- key: sglang-exec
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-serve/references/execution.md#L3-L17
- key: profiling-facts
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-profiling-serve/references/PROFILING_SERVE_FACTS.md#L25-L33
- key: verify-run
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/model-serve-verify/references/verify-run.md#L16-L51
- key: ready-exec
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/model-service-ready/references/execution.md#L1-L20
- key: verify-script-head
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/model-serve-verify/scripts/verify_model_serve.sh#L29-L52
- key: verify-script-body
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/model-serve-verify/scripts/verify_model_serve.sh#L62-L177
- key: vllm-plan-id
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-serve/scripts/plan.py#L28-L39
- key: vllm-run-guards
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-serve/scripts/run.py#L21-L27
- key: manifest-obs
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
aliases:
- 推理服务就绪判定
- 健康检查端点
- /v1/models model_path
- 双探活裁决
- SUCCESS NEEDS_AGENT FAILED
- readiness timeout 300s
- 进程组停止
- model-serve-verify
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: endpoints-and-probes
  kind: doc
  section: 探针端点与就绪判据
  scope:
    platforms: any
  evidence:
  - serve-readiness
  - health-skill
  - sglang-source
  - profiling-facts
  - verify-run
  locator: metax_atomic_skills/skills/vllm-test-serve/references/serve-readiness.md#L68-L87; metax_atomic_skills/skills/service-health-check/SKILL.md#L69-L101; metax_atomic_skills/skills/sglang-serve/references/source-v1.md#L18-L18; metax_atomic_skills/skills/vllm-profiling-serve/references/PROFILING_SERVE_FACTS.md#L25-L30; metax_atomic_skills/skills/model-serve-verify/references/verify-run.md#L24-L41
  note: 端点按引擎与目的分工，不是统一规则：vLLM 就绪双条件为 GET /v1/models HTTP 200 且响应体包含 model_path（vllm-test-serve 还校验同模型复用）；service-health-check 探 GET /v1/models 并从 data[].id 取模型名；SGLang 就绪轮询 /health（2s 间隔）；vllm-profiling-serve 容器内 curl /health 200 即就绪（无 curl 退 python urllib）；model-serve-verify check 用 /health 200 判 READY 并 grep Traceback，test 用 POST /v1/completions {"prompt":"hello","max_tokens":8} 判 HTTP 200 且含 choices → INFER_OK（不校验生成文本内容）。evidence 接口还应核对配置绑定（config_digest/PID/端口归属）而非仅看 /v1/models。
- id: dual-probe-verdict
  kind: code
  section: 双探活裁决、致命日志与退出码
  scope:
    platforms: any
  evidence:
  - health-skill
  - health-ref
  - health-terms
  - health-decide
  - health-tail
  locator: metax_atomic_skills/skills/service-health-check/SKILL.md#L69-L138; metax_atomic_skills/skills/service-health-check/references/health-check.md#L21-L68; metax_atomic_skills/skills/service-health-check/scripts/health_check.py#L25-L34; metax_atomic_skills/skills/service-health-check/scripts/health_check.py#L128-L151; metax_atomic_skills/skills/service-health-check/scripts/health_check.py#L255-L263
  note: host 探 127.0.0.1:<port>/v1/models（timeout 10s；非 200 记真实 code，异常 code=000）；容器运行则进容器 python3 -c 探同端点（ok=returncode==0 and http_code=="200"）；日志尾部小写匹配 FATAL_LOG_TERMS 8 词（traceback、no module named、hfvalidationerror、can't load the configuration、unrecognized arguments、address already in use、out of memory、runtimeerror）。decide_status：host_ok&served_model_name→SUCCESS rc0；container_ok&served_model_name→NEEDS_AGENT rc10；fatal_reason→FAILED rc11；否则 FAILED rc12；缺 port SystemExit(1)。host 通过即 SUCCESS 即使容器未运行；仅容器通属 host 侧网络/端口映射问题；致命日志优先于通用探活失败。代码以 docker exec ... tail -120 读取末尾 120 行，参考文档“前 120 行”文字与代码冲突，以代码为准；证据快照写 REMOTE_WORK_DIR/logs/，无 REMOTE_WORK_DIR 跳过不影响判定。
- id: timeouts-and-stop
  kind: doc
  section: 超时契约、轮询节奏与进程组停止
  scope:
    platforms: any
  evidence:
  - serve-readiness
  - sglang-source
  - verify-run
  locator: metax_atomic_skills/skills/vllm-test-serve/references/serve-readiness.md#L78-L115; metax_atomic_skills/skills/sglang-serve/references/source-v1.md#L18-L27; metax_atomic_skills/skills/model-serve-verify/references/verify-run.md#L24-L45
  note: vLLM 就绪轮询首轮立即执行，前 4 轮固定 15s；其后按日志内容 sleep（Loading weights/%/it/s 60s；Initializing/Starting/Building/Compiling 30s；日志变化无可识别进度词 45s；无变化 60s）；每轮 tail -n 100 算哈希判活跃；日志连续静止累计 300s（STALE_TIMEOUT=300）且未就绪 → READINESS_TIMEOUT（FAIL 可重试），墙钟上限 2h（timeout_ms 7200000）。SGLang 上游就绪 /health 2s 轮询至 timeout；停止对进程组 SIGTERM→等 30s→SIGKILL（os.killpg），因为 launch_server 派生 scheduler/tokenizer 子进程；规划器用 nohup setsid 并以 kill -TERM -- -$pid 轮询再 kill -KILL -- -$pid、rm pid、默认端口 30000、默认 python_bin /opt/conda/bin/python3。model-serve-verify 每 60s check，ALIVE+NOT_READY 继续，超过 1800s 判失败；TRACEBACK_FOUND/DEAD 立即失败。
- id: model-serve-verify-script
  kind: code
  section: model-serve-verify 脚本：启动形态、进程匹配、冒烟与清理
  scope:
    platforms: any
  evidence:
  - verify-script-head
  - verify-script-body
  - verify-run
  locator: metax_atomic_skills/skills/model-serve-verify/scripts/verify_model_serve.sh#L29-L52; metax_atomic_skills/skills/model-serve-verify/scripts/verify_model_serve.sh#L62-L177; metax_atomic_skills/skills/model-serve-verify/references/verify-run.md#L16-L51
  note: 无子命令先报用法并 exit 2（避免 require 先报缺 env 掩盖用法错误）；必需 env RUNTIME_MODE/RUNTIME_VALUE/MODEL_PATH/TP/PORT；默认 CONTAINER_NAME=vllm-verify-shard、LOG_FILE=$MODEL_PATH/.workflow_jobs/verify-run/server.log、MAX_MODEL_LEN=32768、GPU_MEM_UTIL=0.9；SERVE_CMD=vllm serve $MODEL_PATH -tp $TP --max-model-len 32768 --gpu-memory-utilization 0.9 --port $PORT。image 模式先 docker rm -f 同名容器，再 docker run -d --name ... --ipc=host -p PORT:PORT -v MODEL_PATH:MODEL_PATH $RUNTIME_EXTRA <image> bash -lc "$SERVE_CMD"，并提示 docker run -d rc=0 不代表服务正常；container 模式先 mkdir -p/touch LOG_FILE 失败即 FATAL（模型目录未挂载），再 docker exec -d（rc=0 不代表进程存活）。check 分模式：image 模式用 docker inspect 判断同名容器存在且 Status 非 exited（不跑 pgrep）；container 模式用 pgrep -f 'serve .*--port $PORT' 判 ALIVE（规避 cli 转发导致 "vllm serve" 不连续），probe_health 在 image 模式宿主机 curl、container 模式进容器 curl -s -m 5 /health 200 判 READY；日志 grep Traceback 打印 m1-A15、head 20；test 在对应命名空间 POST /v1/completions，HTTP 200 且含 choices 输出 INFER_OK；cleanup image 模式 docker rm -f（存在但删不掉判 CLEANUP_FAIL，不存在或已删
    CLEANUP_OK），container 模式 pkill -f 'serve .*--port $PORT' 后仍 pgrep 到则 CLEANUP_FAIL，日志保留并输出 CLEANUP_OK/CLEANUP_FAIL 单独披露。
- id: launch-flags-and-model-id
  kind: code
  section: 启动参数约束与 served_model_id 解析
  scope:
    platforms: any
  evidence:
  - vllm-plan-id
  - vllm-run-guards
  - sglang-exec
  - ready-exec
  locator: metax_atomic_skills/skills/vllm-serve/scripts/plan.py#L28-L39; metax_atomic_skills/skills/vllm-serve/scripts/run.py#L21-L27; metax_atomic_skills/skills/sglang-serve/references/execution.md#L3-L17; metax_atomic_skills/skills/model-service-ready/references/execution.md#L1-L20
  note: vLLM extra_args 不得包含 --port/--host/--model/--model-path/--tensor-parallel-size/--tp-size（否则 DUPLICATE_ARGUMENT，防止静默覆盖顶层字段），不得重复 -- flag（DUPLICATE_ARGUMENT）；给定 runtime_profile 时必须含 engine、tool_version、supported_flags 且所有 extra -- flag 在 supported_flags 内，否则 PROFILE_UNKNOWN。launch_mode 支持 background/foreground（legacy 归一为 background），service_spec 仅 foreground start 支持（INVALID_ARGUMENT）；_served_model_id 默认 model_path，依次扫描 --served-model-name N（N 非 "-" 开头）与 --served-model-name=N，后写覆盖先写。model-service-ready 要求 ServiceSpec 五字段（engine/model_identity/endpoint/served_model_id/configuration）的规范 JSON SHA-256 为 config_digest，configuration 文档写精确含 host/port/tensor_parallel_size/model_path/extra_args/executable，但 run.py 实际检查 all(k in config ...) 只要求六键存在、允许额外键；ensure 复算摘要并逐项重建 argv 比较，拒绝覆盖 endpoint/model/digest，非法 timeout_seconds 在网络与提交之前拒绝。
- id: scope-boundary
  kind: doc
  section: 证据与适用范围
  scope:
    platforms: any
  evidence:
  - manifest-obs
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 来源为本地只读工作区 metax_agent4kernel_all-master 的内部 workflow 规范与脚本快照；manifest.tsv 只记录相对路径、原字节 SHA256 与行数，不复制原文源码/大表。探针端点、超时契约与裁决规则是内部 workflow 规范而非 vLLM/SGLang 上游标准；/opt/conda 路径、默认日志路径、进程匹配正则等属实现/镜像现状，需按目标版本复核；无硬件实测或性能声明。
---
## 结论速览

- **先选对探针**：vLLM 就绪常要求 `/v1/models` 200 且响应含 `model_path`；SGLang/profiling 用 `/health`；闭环冒烟用 `POST /v1/completions` 并只验证 HTTP 200 + `choices`，不代表生成质量。
- **裁决有优先级**：host 探活通过即可 SUCCESS（rc0）；只有容器内通是 NEEDS_AGENT（rc10）；日志命中 8 个致命词优先于一般探活失败（rc11）；`tail -120` 以代码为准，不按文档“前 120 行”。
- **超时分三种**：日志静止 300s 触发 `READINESS_TIMEOUT`，墙钟上限 2h，闭环验证总超时 1800s；SGLang 停止要覆盖进程组，vLLM 当前单 PID 停止可能遗留子进程。
- **高风险脚本不直接照抄**：`verify_model_serve.sh` 的 `docker rm -f`、`--ipc=host`、`-v`、`pkill -f` 只作语义与风险说明；执行前确认容器名/路径归属与隔离环境。

## 探针端点与就绪判据

服务就绪与健康在 vLLM/SGLang 工作流中并非单一端点，应按**引擎 × 目的**分别使用：

| 引擎/场景 | 探针 | 判据 |
| --- | --- | --- |
| vLLM 启动就绪（`vllm-test-serve`） | `GET http://localhost:<API_PORT>/v1/models` | HTTP 200 **且** `grep -F "<model_path>"` 命中（双条件缺一不可）；端口已被占用时若 200 且响应含 `model_path` 视为同模型残留服务可复用 |
| 通用服务健康验收（`service-health-check`） | host `GET http://127.0.0.1:<port>/v1/models`（timeout 10s），辅以容器内同端点 | 200 取 `data[].id`；host 或容器可达性与模型名进入裁决（见下节） |
| SGLang 就绪 | 轮询 `http://<server_url>/health`，2s 间隔至 timeout | `/health` 成功；默认端口 30000 |
| vLLM profiling 服务 | 容器内 `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:<API_PORT>/health` | 返回 200 即就绪；无 curl 退 python urllib |
| 闭环验证（`model-serve-verify`） | `check` 探 `/health`（`curl -s -m 5`）；`test` 发 `POST /v1/completions` | `/health` 200 → `READY`；冒烟返回 HTTP 200 且含 `choices` → `INFER_OK`（不校验生成文本） |

- **与配置绑定的关系**：`/v1/models` 只证明模型列表；配置一致还需 ServiceSpec `config_digest`、进程句柄/PID 起始时间与监听端口归属（见[启动规划与配置绑定](service-config-binding-and-launch-contract.md)）。`GET /v1/models` 与 `/health` 不能互相替代，也不存在跨引擎统一探针；配置绑定与端口归属证明的完整规则见[启动规划与配置绑定](service-config-binding-and-launch-contract.md)。
- **双探活语义**：host 与容器内网络命名空间可能不同；host 不通而容器内通通常意味着端口映射/网关问题，不是服务本身损坏。

**反例**：只探 HTTP 200 不检查模型名/路径；SGLang 用 `/v1/models` 代替 `/health`；vLLM 加载期端口已 bind 但 HTTP 未响应时用 `curl` 超时误判空闲。

## 双探活裁决、致命日志与退出码

- **探活细节**：host 探活 `GET http://127.0.0.1:<port>/v1/models`（timeout 10s）：200 → `ok=True`，其他 HTTP 码 `ok=False` 但记录真实 code，网络异常 `ok=False, code=000`；`extract_model_id` 从 body `data[].id` 取 served 模型名。容器在运行（`docker ps --format {{.Names}}`）时，进容器用 `python3 -c` 探同端点，解析 `HTTP_CODE=`、`BODY_BEGIN..END`、`ERROR=`，`ok = returncode==0 and http_code=="200"`。
- **致命日志扫描**：对日志尾部小写化匹配 `FATAL_LOG_TERMS` 8 词：`traceback`、`no module named`、`hfvalidationerror`、`can't load the configuration`、`unrecognized arguments`、`address already in use`、`out of memory`、`runtimeerror`；命中返回 `fatal_log:<term>`，否则空串。代码 `tail_service_log` 使用 `docker exec <container> bash -lc "tail -120 <log_path>"`，即**末尾 120 行**；参考文档文字写"日志前 120 行"，与代码冲突，**以代码为准**。未设 `SERVICE_LOG` 时默认 `/external/ai/infer_logs/<container_name>.log`（镜像环境事实，需按目标环境复核）。
- **裁决优先级**（`decide_status`）：

| 优先级 | 条件 | status / reason | 退出码 |
| --- | --- | --- | --- |
| 1 | `host_ok and served_model_name` | `SUCCESS / host_v1_models_ok` | 0 |
| 2 | `container_ok and served_model_name` | `NEEDS_AGENT / container_ok_but_host_unreachable` | 10 |
| 3 | `fatal_reason` 非空 | `FAILED / fatal_log:<term>` | 11 |
| 4 | 其他 | `FAILED / <host_error 或 container_error 或 v1_models_not_ready>` | 12 |

缺端口 `MISSING_PORT` 时 `SystemExit(1)`。host 通过即 `SUCCESS`，即使容器未运行；仅容器通是 host 侧网络/端口映射问题归 `NEEDS_AGENT`；隐藏崩溃的致命日志（rc11）优先于通用探活失败（rc12）。

- **证据落盘**：`REMOTE_WORK_DIR/logs/` 写 `d-step10-health-check.result.json`、`d-step10-host-v1-models.json`（非空才写）、`d-step10-container-v1-models.json`、`d-step10-service-tail.log`；无 `REMOTE_WORK_DIR` 跳过不影响判定；不外传服务日志全文。stdout `emit` 字段包括 `HEALTH_STATUS/HEALTH_REASON/SERVICE_URL/MODELS_URL/SERVED_MODEL_NAME/HOST_REACHABLE/HOST_HTTP_CODE/CONTAINER_RUNNING/CONTAINER_REACHABLE/CONTAINER_HTTP_CODE/HEALTH_RESULT_JSON`。

**反例**：把 `address already in use` 命中的日志判为 SUCCESS；只做 host 探活而在 host 不可达时直接 FAILED（容器可达应报 NEEDS_AGENT 交人工）；把参考文档的“前 120 行”当作实际扫描窗口。

## 超时契约、轮询节奏与进程组停止

- **vLLM 就绪轮询**（`vllm-test-serve`，契约值不得自行猜测或延长/缩短）：
  - 首轮立即执行不预 sleep；前 4 轮（`FAST_ROUNDS=4`）固定 15s；此后依据日志内容决定 sleep：权重加载进度（`Loading weights`、`%`、`it/s`）60s；初始化词（`Initializing`、`Starting`、`Building`、`Compiling`）30s；日志有变化但无可识别进度词 45s；日志无变化 60s。允许在 15–120s 范围调整，原则是日志越活跃等待越长再探。
  - 活跃性：每轮取容器日志末尾 100 行（`docker exec <container> tail -n 100 /tmp/vllm_serve.log`）计算哈希；变化则静止秒数归零，不变则累加本轮 sleep。
  - **300s 静止超时**：日志连续静止累计 300 秒（`STALE_TIMEOUT=300`）且 API 未就绪 → `READINESS_TIMEOUT`（FAIL 可重试）。
  - **墙钟上限**：2 小时（`timeout_ms: 7200000`，编排预期 10min–2h）；静止 300s 契约会先触发。
- **SGLang 停止语义**：上游 `stop_server` 对 server 进程组 `SIGTERM` → 等待 30s → `SIGKILL`（`os.killpg`）；因为 `launch_server` 派生 scheduler/tokenizer 等子进程，杀单 pid 有孤儿风险。规划器的 shell 实现：`nohup setsid <python> -m sglang.launch_server ... & echo $! > pid`（`$!` 即 session leader pid/pgid），停止命令 `pid=$(cat pid) || exit 1; kill -TERM -- -$pid; 轮询; kill -KILL -- -$pid; rm -f pid`；pid 文件缺失直接非零退出（不是本 skill 启动的服务就不碰）。默认端口 30000、默认 `python_bin` `/opt/conda/bin/python3`；planner-only 只生成命令，不启动/不轮询。
- **vLLM 停止形态差异**：`vllm-serve` 的 start 用 `nohup <vllm_bin> serve ... & echo $! > pid`，stop 只对记录的单 PID `kill $pid` 等待后 `kill -9`；不像 SGLang 那样覆盖子进程组。该不对称是源实现现状而非保证：若 vLLM 派生独立子进程，单 PID 停止可能遗留子进程，需要结合 teardown 残留复查。
- **model-serve-verify 轮询**：每 60s `check`：`health: READY` 进入冒烟；`TRACEBACK_FOUND`（加载/启动失败）或 `DEAD`（进程/容器退出）→ FAIL；`ALIVE` + `NOT_READY` 继续等 60s；超过 **1800s**（30min）→ FAIL。冒烟 `INFER_OK`/`INFER_FAIL` 后执行 cleanup，`CLEANUP_OK`/`CLEANUP_FAIL` 写 `cleanup_status`，失败不得被推理成功掩盖。

**反例**：日志持续刷新 `Loading weights` 时仍按 300s 静止超时误杀；只杀 SGLang 主 pid 留下 scheduler/tokenizer 子进程；container 模式 `docker exec -d` 返回 0 就认为服务已启动（需 check 验证）；把 cleanup 失败吞掉只报告推理成功。

## model-serve-verify 脚本：启动形态、进程匹配、冒烟与清理

`verify_model_serve.sh` 是 `start|check|test|cleanup` 四子命令的闭环验证脚本，证据为脚本实现（`code`）：

- **参数与默认值**：无子命令先打印用法并 `exit 2`（避免未设 env 时 `require` 先报 FATAL 掩盖用法错误）；必需环境变量：`RUNTIME_MODE`（`image|container`）、`RUNTIME_VALUE`、`MODEL_PATH`、`TP`、`PORT`。默认 `CONTAINER_NAME=vllm-verify-shard`、`LOG_FILE=$MODEL_PATH/.workflow_jobs/verify-run/server.log`、`MAX_MODEL_LEN=32768`、`GPU_MEM_UTIL=0.9`、`EXTRA_ARGS`/`RUNTIME_EXTRA` 空。服务命令：
  ```bash
  vllm serve '$MODEL_PATH' -tp '$TP' --max-model-len '$MAX_MODEL_LEN' --gpu-memory-utilization '$GPU_MEM_UTIL' --port '$PORT' $EXTRA_ARGS > '$LOG_FILE' 2>&1
  ```
  注意这里使用短选项 `-tp`，且注释说明 `--port` 会留在进程 argv 中（经 cli 转发 `"vllm serve"` 可能不连续）。
- **start**：
  - `image`（仅解释脚本行为与风险，不推荐直接照抄）：脚本会先对同名容器执行 `docker rm -f`（强制停止并删除同名容器，具破坏性；若名称被其他服务占用会误删，执行前必须确认 `CONTAINER_NAME` 专属本次验证），再以 `--ipc=host`（共享宿主 IPC 命名空间、降低隔离性）、端口映射与 `-v "$MODEL_PATH:$MODEL_PATH"`（把宿主模型目录绑定挂载进容器）启动镜像，附加 `$RUNTIME_EXTRA`；这些参数只适合受控测试主机，且 `docker run -d` rc=0 不代表 vLLM 正常，仍需 check。
  - `container`：先 `docker exec "$RUNTIME_VALUE" bash -lc "mkdir -p '$(dirname "$LOG_FILE")' && touch '$LOG_FILE'"`，失败即 `FATAL` 提示模型目录是否挂载进容器；然后 `docker exec -d "$RUNTIME_VALUE" bash -lc "$SERVE_CMD"`；rc=0 不代表进程存活。
- **check**：
  - 存活：image 模式 `docker inspect` 存在且 Status 非 `exited` 输出 `ALIVE`，否则 `DEAD`；container 模式 `pgrep -f 'serve .*--port $PORT'` 命中输出 `ALIVE`（按 `--port <PORT>` 匹配规避 cli 转发导致的进程名不连续）。
  - 就绪：`probe_health` 在 image 模式宿主机执行 `curl -s -m 5 -o /dev/null -w '%{http_code}' http://localhost:$PORT/health`，container 模式 `docker exec` 进容器执行同 curl；`200` → `READY`，否则 `NOT_READY(<code>)`。
  - 失败特征：日志存在且 `grep -q "Traceback"` → 输出 `TRACEBACK_FOUND:` 并用 `grep -m 1 -A 15`、`head -20` 展示；最后 `tail -n 5` 日志尾部（日志未生成时打印提示）。
- **test**：在能访问服务的位置发 `POST /v1/completions`（`curl -s -m 120`，body `{"prompt":"hello","max_tokens":8}`；container 模式由内层 bash 单引号保护 JSON body 以免经多层 shell 变形）；`HTTP_CODE:200` 且响应含 `"choices"` → `INFER_OK` 并提取首个 `"text"`，否则 `INFER_FAIL（http_code=...）`。
- **cleanup**（清理动作具破坏性，仅解释语义）：image 模式会对同名容器执行 `docker rm -f`（强制删除本身或已停容器；成功或容器本不存在 → `CLEANUP_OK`，容器存在但删不掉 → `FATAL` + `CLEANUP_FAIL`）；container 模式在容器内用 `pkill -f 'serve .*--port $PORT'` 终止匹配进程（`pkill -f` 可能误杀命令行相似进程，必须先确认容器与端口归属；成功 → `CLEANUP_OK`，失败后仍 `pgrep` 到 → `FATAL` + `CLEANUP_FAIL`，无匹配进程 → `CLEANUP_OK`）；最后打印日志保留路径。清理结果不被推理成功掩盖，也不应直接照抄为通用清理命令。

**反例**：用 `pgrep -f "vllm serve"` 匹配进程（cli 转发后 argv 可能不连续而漏检）；container 模式不预先 touch 日志导致启动后失败却定位不清；把 `docker run -d`/`docker exec -d` 的 rc=0 当健康；cleanup 静默吞错。

## 启动参数约束与 served_model_id 解析

- **vLLM extra_args 禁覆盖基础旗标**：`vllm-serve/scripts/run.py` 拒绝 `extra_args` 中出现 `--port`、`--host`、`--model`、`--model-path`、`--tensor-parallel-size`、`--tp-size`（含 `--flag=value` 形式，按 `split('=')[0]` 判定）→ `DUPLICATE_ARGUMENT`；同时检查所有以 `--` 开头的 flag 不得重复。给定 `runtime_profile` 时必须具备 `engine == "vllm"`、非空 `tool_version` 与列表 `supported_flags`，且所有 extra `--` flag 都在 `supported_flags` 内，否则 `PROFILE_UNKNOWN`。
- **launch_mode 与 ServiceSpec**：`launch_mode` 取 `background`/`foreground`（`legacy` 归一为 `background`，其他非法）；`service_spec` 仅 `foreground` 的 start 计划支持，否则 `INVALID_ARGUMENT`。foreground 会生成 `foreground_argv`、`normalized_configuration` 与 `launch_spec`（`argv`、`spec_digest=digest(argv)`、`config_digest`、`configuration`、`service_spec`）。
- **served_model_id**：`vllm-serve/scripts/plan.py::_served_model_id` 默认等于 `model_path`；依次扫描 `extra_args`：遇到 `--served-model-name` 且下一个 token 非空且不以 `-` 开头则取之；遇到 `--served-model-name=<value>` 取等号后内容；**后写覆盖先写**。vLLM 默认 base endpoint `http://127.0.0.1:8000`、`vllm_bin=/opt/conda/bin/vllm`、日志 `/tmp/vllm-serve.log`、pid `/tmp/vllm-serve.pid`。
- **SGLang 侧**：`foreground` 计划的 `normalized_configuration` 由规划器构造为 `host`、`port`、`tensor_parallel_size`、`model_path`、`extra_args`、`executable` 六键（`model-service-ready` 的 ensure 只检查这六键存在、允许额外键）；量化、DP/PP 等版本参数放入经核对的 `extra_args` 并保留顺序；没有配置证据时 `config_digest=null`。
- **model-service-ready 的配置绑定**：`ServiceSpec` 五字段 `engine`、`model_identity`、`endpoint`、`served_model_id`、`configuration` 的规范 JSON SHA-256 为 `config_digest`（不含 `config_digest` 自身）；`ensure` 复算业务摘要与命令摘要并逐项重建 argv 比较，拒绝额外 `endpoint`/`model`/`digest` 覆盖；`timeout_seconds` 必须为有限正数且在网络访问/提交进程前拒绝；`ensure` 无 handle 时需显式 `remote_job_dir`，超时保留 handle 便于观察，不重复启动。

**反例**：在 `extra_args` 里再写 `--port` 试图改端口；同时写两处 `--served-model-name` 却以为先写生效；`service_spec` 配合 background 计划；自定义 endpoint/model 覆盖已审核 ServiceSpec。

## 证据与适用范围

- 本卡来源为本地只读工作区 `metax_agent4kernel_all-master` 的内部 workflow 规范与脚本快照；`sources/evidence/agent4kernel-serve/manifest.tsv` 只记录相对路径、原字节 SHA-256 与行数，不复制原文源码或大表。
- 类别区分：`serve-readiness.md`、`health-check.md`、`source-v1.md`、`execution.md`、`verify-run.md`、`PROFILING_SERVE_FACTS.md` 为内部规范/参考（`doc`）；`health_check.py`、`verify_model_serve.sh`、`vllm-serve/scripts/{plan,run}.py` 为脚本实现事实（`code`）。
- 端点、裁决、超时与进程停止规则是内部 workflow 协议，不等同于 vLLM/SGLang 上游标准；`/opt/conda` 默认路径、默认日志路径、`-tp` 短选项与单 PID 停止均为源实现/镜像现状，需按目标版本复核。无硬件实测、性能或跨平台支持声明。
- 相关卡片：需要 MetaX 选卡、`mx-smi`、MACA device/OOM 日志特征与 SGLang 量化测试约束时跳转到 [MACA 服务就绪与健康检查](../../../metax/maca/guides/maca-serving-readiness-and-health.md)；需要启动计划、`ServiceSpec`/argv 重建与端口归属证明时跳转到[启动规划与配置绑定](service-config-binding-and-launch-contract.md)；需要 teardown 六动作、进程组停止与残留复查时跳转到[服务生命周期与清理](serving-lifecycle-and-teardown.md)；需要故障复现/阶段判定/修复验收时跳转到[运行时故障排查](serving-runtime-failure-triage.md)。
