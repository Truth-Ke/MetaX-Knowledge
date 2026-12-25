---
type: Guide
title: 推理服务生命周期与清理：供给型/闭环验证、进程组停止与 docker OOM 五态
description: 说明推理服务三类生命周期（供给型保持运行、闭环验证启动→验证→停止、profiling 一次性会话）及 teardown 语义：vLLM teardown 六动作（auto/status-only/kill-serve-only/stop/remove/force-remove）与残留复查命令、auto 成功删容器/中止保留容器仅 kill serve；sglang-service-control 用 pid/pgid/start_time/command_digest 校验归属，SIGTERM→2s→SIGKILL 进程组停止与 STOP_OWNERSHIP_UNPROVEN，以及 vLLM/SGLang 单 PID 与进程组停止的不对称实现；docker inspect 五态健康判定与 OOM/异常退出保留现场不 rm/restart；容器内 mx-smi GPU 故障诊断。来源为本地源仓的内部文档/脚本清单。
tags:
- task.integration
- task.validation
- topic.deployment
- topic.model_serving
- topic.runtime
- task.debugging
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: teardown-facts
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-teardown/references/TEARDOWN_FACTS.md#L3-L32
- key: sglang-control-start
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-service-control/scripts/sglang_service_control.py#L88-L157
- key: sglang-control-stop
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-service-control/scripts/sglang_service_control.py#L350-L386
- key: lifecycle-types-a
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-test-serve/SKILL.md#L103-L107
- key: lifecycle-types-b
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-profiling-serve/SKILL.md#L109-L112
- key: container-readiness
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/performance-analysis-container-readiness/references/readiness-rules.md#L3-L8
- key: container-skill
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/SKILL.md#L122-L150
- key: verify-cleanup
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/model-serve-verify/scripts/verify_model_serve.sh#L154-L177
- key: vllm-stop-plan
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/vllm-serve/scripts/plan.py#L126-L131
- key: sglang-stop-plan
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-serve/scripts/plan.py#L138-L144
- key: fault-retain-health
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/references/fault-retention.md#L9-L33
- key: fault-retain-abort
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/references/fault-retention.md#L43-L60
- key: cleanup-doc-actions
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/references/cleanup.md#L7-L20
- key: cleanup-doc-residual
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/references/cleanup.md#L55-L70
- key: lifecycle-health
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L167-L192
- key: lifecycle-cleanup
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L320-L346
- key: lifecycle-faultgate
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L353-L365
- key: lifecycle-args
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L398-L398
- key: manifest-obs
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
aliases:
- serving-lifecycle-and-teardown
- vLLM teardown 六动作
- SGLang 进程组停止
- STOP_OWNERSHIP_UNPROVEN
- docker inspect 五态
- fault retention OOMKilled
- CLEANUP_OK CLEANUP_FAIL
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
claims:
- id: lifecycle-types
  kind: doc
  section: 推理服务三类生命周期
  scope:
    platforms: any
  evidence:
  - lifecycle-types-a
  - lifecycle-types-b
  locator: metax_atomic_skills/skills/vllm-test-serve/SKILL.md#L103-L107; metax_atomic_skills/skills/vllm-profiling-serve/SKILL.md#L109-L112
  note: 三类生命周期并存且目的不同：1) 供给型面向精度/压测供给，就绪后保持运行且在 ready 后不自动清理；2) 闭环验证型启动→验证→即停，生命周期与供给型相反；3) profiling 一次性会话在容器内启动带原生 --profiler-config 的 vLLM serve 并关闭 prefix caching，轮询 /health 就绪，按 TP×PP×DP 计算占卡并用 mx-smi 选空闲卡后台启动，随收尾拆除。三类目的与生命周期不同，并存不合并。
- id: vllm-teardown-actions
  kind: doc
  section: vLLM teardown 六动作与残留复查
  scope:
    platforms: any
  evidence:
  - teardown-facts
  locator: metax_atomic_skills/skills/vllm-teardown/references/TEARDOWN_FACTS.md#L3-L32
  note: TEARDOWN_ACTION 六选一：空/auto 按运行结果（成功删容器；中止 kill serve 保留容器）；status-only 只复查容器/端口/进程/GPU 不停止不删除；kill-serve-only 只 pkill -f "vllm serve" 保留容器（需用户确认）；stop docker stop <container> 释放 GPU/端口保留 stopped 容器（需确认）；remove 先 docker stop 再 docker rm（需确认）；force-remove docker rm -f（需确认）。auto 成功路径 docker rm -f（容器已不存在记 note "container already absent"）；中止路径 docker exec <container> bash -lc 'pkill -f "vllm serve" || true' 只释放端口并保留容器留诊断。复查命令：docker ps -a --filter name=<container>；ss -ltn | grep -E ":(<api_port>|8000)[[:space:]]"；docker exec <container> bash -lc 'ps -ef | grep -E "vllm serve|VLLM::|DPCoordinator|EngineCore|APIServer" | grep -v grep'；mx-smi。判读：auto 成功/remove/force-remove 若目标容器仍存在或 serve 进程/GPU 占用仍在 → residual=true、FAIL；auto 中止/kill-serve-only/stop 只要求 API 端口释放且无 serve 进程，容器保留/停止属预期不算残留；status-only 只记录不因 running 返回 FAIL。vLLM 常起多子进程（VLLM::EngineCore/DPCoordinator/APIServer），pkill -f "vllm serve" 通常连带回收；残留判断只把确认属于本次服务的进程计为残留，其它用户进程只作 note 不能清理。远端约定：避免 $()
    或 awk $4（被本地 PowerShell 吃掉），优先管道形；查卡只用 mx-smi，不用其它厂商工具；手动强制恢复精确容器名优先，用户明确要求清全部时才用 docker ps -aq --filter name=vllm-perf- | xargs -r docker rm -f。
- id: sglang-service-control
  kind: code
  section: SGLang 服务控制归属与进程组停止
  scope:
    platforms: any
  evidence:
  - sglang-control-start
  - sglang-control-stop
  - sglang-stop-plan
  - vllm-stop-plan
  - verify-cleanup
  locator: metax_atomic_skills/skills/sglang-service-control/scripts/sglang_service_control.py#L88-L157; metax_atomic_skills/skills/sglang-service-control/scripts/sglang_service_control.py#L350-L386; metax_atomic_skills/skills/sglang-serve/scripts/plan.py#L138-L144; metax_atomic_skills/skills/vllm-serve/scripts/plan.py#L126-L131; metax_atomic_skills/skills/model-serve-verify/scripts/verify_model_serve.sh#L154-L177
  note: start_process 把 env 排序后与 argv 用 nohup setsid 启动，stdout/stderr 重定向且 </dev/null，`$!` 后最多 100 次循环确保 pgid==pid（失败 exit 1），从 /proc/$pid/stat 第 22 字段取 process_start_time，输出 PID/PGID/START；docker exec rc!=0 或解析失败 SUBMIT_FAILED。process_snapshot 用 ps -o stat= -p pid 判空/Z*/X* 为 ALIVE=0，否则 ALIVE=1 并取 /proc/pid/stat $22。terminate_process 对进程组 kill -TERM -- -pgid，sleep 2 后仍存活则 kill -KILL -- -pgid；rc!=0 STOP_INCOMPLETE。stop_service：handle workflow_id 不等于调用值 → STOP_OWNERSHIP_UNPROVEN；state==STOPPED 返回 stop_result=ALREADY_TERMINAL；用 launch cwd/argv/env_allowlist 重算 command_digest 与 handle 比对，不符 STOP_OWNERSHIP_UNPROVEN；快照已不存活则置 STOPPED/cleanup SUCCESS/ALREADY_TERMINAL；process_start_time 不一致 STOP_OWNERSHIP_UNPROVEN；终止后仍存活 → state STOP_INCOMPLETE、cleanup_status FAIL、raise STOP_INCOMPLETE；否则 STOPPED/SUCCESS/STOPPED。SGLang plan.py stop 同样用 kill -TERM -- -$pid 轮询后 kill -KILL -- -$pid 并 rm pid（pid 文件缺失 exit 非零，表示不是本 skill 启动的服务不碰）；vLLM plan.py stop 仅对单 PID `kill $pid` 等待后 `kill -9 $pid`（无进程组覆盖，是不对称实现现状）。verify_model_serve.sh
    cleanup 单独输出 CLEANUP_OK/CLEANUP_FAIL（image 模式 docker rm -f 成功或不存在 OK、存在删不掉 FAIL；container 模式 pkill -f 'serve .*--port $PORT' 成功 OK、之后仍 pgrep 到 FAIL、无匹配 OK），日志保留路径单独打印，清理结果不被推理成功掩盖。
- id: container-health-five-states
  kind: code
  section: 容器五态健康判定与故障现场保留
  scope:
    platforms: any
  evidence:
  - container-readiness
  - container-skill
  - fault-retain-health
  - fault-retain-abort
  - cleanup-doc-actions
  - cleanup-doc-residual
  - lifecycle-health
  - lifecycle-cleanup
  - lifecycle-faultgate
  - lifecycle-args
  locator: metax_atomic_skills/skills/performance-analysis-container-readiness/references/readiness-rules.md#L3-L8; metax_atomic_skills/skills/metax-container-lifecycle/SKILL.md#L122-L150; metax_atomic_skills/skills/metax-container-lifecycle/references/fault-retention.md#L9-L33; metax_atomic_skills/skills/metax-container-lifecycle/references/fault-retention.md#L43-L60; metax_atomic_skills/skills/metax-container-lifecycle/references/cleanup.md#L7-L20; metax_atomic_skills/skills/metax-container-lifecycle/references/cleanup.md#L55-L70; metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L167-L192; metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L320-L346; metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L353-L365; metax_atomic_skills/skills/metax-container-lifecycle/scripts/container_lifecycle.py#L398-L398
  note: '容器准入/故障五态（docker inspect 读 State.Status/Running/ExitCode/OOMKilled/Error）：OOMKilled(OOMKilled=true)→采集日志 abort 保留；AbnormalExit(Running=false 且 ExitCode!=0)→采集日志 abort；Stopped(Running=false 且 ExitCode=0)→可 docker start 继续；Running→继续；StateError(State.Error 非空)→采集 abort。readiness-rules：运行中只执行约定 readiness checks；不存在只在 creation 完整且授权时创建后重新 inspect；停止且 ExitCode=0 未 OOM 可启动一次后复查；OOMKilled=true 或 ExitCode!=0 只采集 inspect 与最后 50 行日志立即中断保留现场；任何分支都不允许 docker rm/container rm 或故障容器 restart。fault-retention 证据命令 docker logs --tail 50 <name>；容器内 GPU 发现 docker exec <name> mx-smi -L，若含 "not available" 再 mx-smi --show-unavailable-reason；故障返回结构化 {ok:false, abort:true, container_name, error:"ABORT: ...", container_health, container_logs_tail}，容器保留不执行 docker rm；设计取向是失败时保留现场优先于资源回收；ABORTED 路径保留容器只 kill serve 释放端口/GPU。cleanup.md TEARDOWN_ACTION 六选一表列 status-only/kill-serve-only/stop/remove/force-remove（交互默认不得设破坏性 action，删除类需显式确认），默认自动模式 SUCCESS→docker rm -f、ABORTED→保留容器仅 kill serve；残留复查 docker ps -a/docker
    exec ps/ss -ltn/mx-smi，删除路径有残留 FAIL，保留路径只要求端口与 serve 释放（容器保留/停止属预期），serve 进程只计本次工作流（容器名/API_PORT/模型路径）。脚本实现差异：container_lifecycle.py parse_health 按 | 切 5 段，failure_reason 依次 OOMKilled/AbnormalExit(code=N)/Stopped/StateError；_fault_gate 只在 OOMKilled 或 AbnormalExit 前缀时触发 cmd_fault_retain（Stopped/StateError 不触发）；cmd_cleanup 支持 status-only/kill-serve-only/auto-abort/stop/remove/force-remove，residual 仅在 container_removed 为真时用 docker ps 输出是否含 name 判定；argparse --teardown-action 默认 force-remove 且 choices 含 auto-abort（与 cleanup.md 六选一表未列 auto-abort、交互默认不设破坏性 action 存在差异，使用时须显式传 action）。'
- id: metax-container-gpu-fault
  kind: doc
  section: MetaX 容器故障 GPU 诊断
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - fault-retain-health
  - cleanup-doc-residual
  locator: metax_atomic_skills/skills/metax-container-lifecycle/references/fault-retention.md#L24-L33; metax_atomic_skills/skills/metax-container-lifecycle/references/cleanup.md#L55-L63
  note: 故障证据采集在容器内执行 docker exec <container_name> mx-smi -L 发现 GPU，若输出存在 "not available" 再执行一次全局诊断 docker exec <container_name> mx-smi --show-unavailable-reason；残留复查时 mx-smi 只用于查显存，且宿主机查卡只用 mx-smi（不用其他厂商工具）；serve 进程过滤只计属于本次工作流（按容器名/API_PORT/模型路径）的进程，其他用户进程只作 note 不能清理。以上为 MetaX 内部容器工作流约定/命令样例，不声明特定 MACA 驱动版本行为或硬件实测。
- id: scope-boundary
  kind: doc
  section: 证据与适用范围
  scope:
    platforms: any
  evidence:
  - manifest-obs
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 来源为本地源仓 metax_agent4kernel_all-master 的内部运维契约（doc/code）；manifest.tsv 只记录相对路径、原字节 SHA256 与行数。命令中的容器命名/路径/端口约定、默认 force-remove、auto-abort 与文档表差异均为内部实现现状，需按实际部署改写与显式确认；代码与文档冲突处（auto-abort、residual 判定、cleanup 默认值）按实际脚本行为并保留差异；无目标集群实测或通用 K8s 生命周期保证。
---
## 结论速览

- **先分清三种生命周期**：供给型就绪后保持运行；闭环验证验证后即停；profiling 是一次性会话。清理归 teardown，不要把供给型服务当一次性会话，也不要让验证后服务悬空。
- **删除必须可证明归属**：`vLLM teardown` 六动作中删除/强删类必须先获确认；SGLang 进程组停止需用 pid/pgid/start_time/command_digest 校验归属，禁止通配/模糊/前缀批量删除。
- **故障现场优先保留**：OOMKilled/异常退出只采日志与 inspect 后中止，不 `restart`、不删除容器；容器五态与脚本默认 `force-remove`/`auto-abort` 差异以源码事实标明，需显式指定 teardown action。
- **高风险命令只解释语义**：`rm -rf`、`docker rm -f`、批量 `xargs docker rm -f`、`pkill -f` 等在本卡只作风险与保护语义说明，不推荐直接复制执行。

## 推理服务三类生命周期

| 类型 | 生命周期 | 边界 |
| --- | --- | --- |
| 供给型 | 启动 → 就绪 → 保持运行；就绪后不自动清理 | 面向精度/压测供给，只持有就绪语义 |
| 闭环验证型 | 启动 → 验证/冒烟 → 停止（保留日志） | 生命周期与供给型相反；`CLEANUP_OK`/`CLEANUP_FAIL` 单独披露 |
| profiling 一次性会话 | 容器内启动带原生 `--profiler-config` 的 vLLM serve（关闭 prefix caching）→ 轮询 `/health` → 采集 → 随收尾拆除 | 按 `TP×PP×DP` 计算占卡、用 `mx-smi` 选空闲卡后台启动；目的与生命周期不同于供给型，二者并存不合并 |

**反例**：为抓 trace 用供给型服务而不注入 `--profiler-config`/不关闭 prefix caching；闭环验证后忘记清理留下运行服务；把 profiling 一次性会话当长期供给服务。

## vLLM teardown 六动作与残留复查

| `TEARDOWN_ACTION` | 行为 | 需用户明确确认 |
| --- | --- | --- |
| 空 / `auto` | 按运行结果：成功删容器；中止 kill serve 保留容器 | 自动模式下不额外询问 |
| `status-only` | 只复查容器/端口/进程/GPU，不停止、不删除 | 否 |
| `kill-serve-only` | 只 kill `vllm serve` 进程（`pkill -f "vllm serve"`），保留容器 | 是 |
| `stop` | `docker stop <container>`，释放 GPU/端口，保留 stopped 容器 | 是 |
| `remove` | 先 `docker stop` 再 `docker rm`，删除容器 | 是 |
| `force-remove` | `docker rm -f`，强制删除 running/stopped 容器 | 是 |

- **auto 两条路径（含强制删除/终止操作，只解释语义与风险）**：
  - 成功（整体 `SUCCESS`）：对目标容器执行强制删除（`docker rm -f`）拆容器释放 GPU；容器已不存在则记 `note="container already absent"`。该动作会连带停止并删除容器，必须先确认容器名属于本 workflow，不可当作通用清理命令直接执行；
  - 中止（整体 `ABORTED`）：只在目标容器内匹配并终止 `vllm serve` 进程（`pkill -f` 可能误杀命令行相似进程，需确认归属），**保留容器**留诊断；容器已不在则忽略 pkill 失败并记 note。
- **残留复查**（两条路径都做）：
  ```bash
  docker ps -a --filter name=<container>
  ss -ltn | grep -E ":(<api_port>|8000)[[:space:]]" || true
  docker exec <container> bash -lc 'ps -ef | grep -E "vllm serve|VLLM::|DPCoordinator|EngineCore|APIServer" | grep -v grep' || true
  mx-smi
  ```
  - auto 成功 / `remove` / `force-remove`：目标容器仍存在，或 serve 进程/GPU 占用仍存在 → `residual=true`、`FAIL`；
  - auto 中止 / `kill-serve-only` / `stop`：只要求 API 端口释放、serve 进程无；容器保留/停止属预期，不算残留；
  - `status-only`：只记录，不因容器 running 返回 FAIL；
  - vLLM 常起多个子进程（`VLLM::EngineCore`/`DPCoordinator`/`APIServer`），`pkill -f "vllm serve"` 通常连带回收；残留判断只把确认属于本次 workflow 的进程计为残留，其它用户/其他 workflow 只作 note 提醒、不能清理。
- **远端约定**：避免依赖 `$()` 命令替换或 `awk $4`（会被本地 PowerShell 吃掉），优先管道形；查卡只用 `mx-smi`，禁用其他厂商工具；手动强制恢复路径优先精确容器名。源文档提到仅当用户明确要求“清全部”时才使用按名称前缀批量强制删除（`docker ps -aq` + `xargs docker rm -f`）；这会删除所有匹配前缀的容器、可能误删其他任务/租户实例，属高风险批量破坏操作，本卡不建议直接执行或作为默认清理路径。

**反例**：ABORTED 时也 `docker rm -f` 销毁诊断现场；非本 workflow 的 vLLM 进程计入残留并清理；`status-only` 因容器 running 判 FAIL；残留复查漏掉 EngineCore/DPCoordinator 子进程。

## SGLang 服务控制归属与进程组停止

- **启动身份记录**（`sglang_service_control.py::start_process`）：env 按 key 排序拼入命令，`nohup setsid <argv> > stdout_log 2> stderr_log < /dev/null &`；`pid=$!` 后最多 100 次循环读取 `ps -o pgid= -p "$pid"` 直到 `pgid == pid`（失败 `exit 1`）；从 `/proc/$pid/stat` 第 22 字段取启动时间；输出 `PID/PGID/START`，解析失败 `SUBMIT_FAILED`。
- **快照**（`process_snapshot`）：`ps -o stat= -p <pid>`；状态为空或 `Z*`/`X*` → `ALIVE=0`，否则 `ALIVE=1` 并取 `/proc/<pid>/stat` 第 22 字段 `START`；docker exec 失败视为 `alive:false`。
- **终止**（`terminate_process`）：`kill -TERM -- -<pgid>`，`sleep 2` 后仍存活则 `kill -KILL -- -<pgid>`；命令非 0 → `STOP_INCOMPLETE`。
- **停止归属校验**（`stop_service`）：
  1. `handle.workflow_id != 调用值` → `STOP_OWNERSHIP_UNPROVEN`；
  2. `handle.state == STOPPED` → `stop_result=ALREADY_TERMINAL` 直接返回；
  3. 用 `launch.cwd`、`launch.argv`、`launch.env_allowlist` 重算 `command_digest` 与 handle 比对，不符 → `STOP_OWNERSHIP_UNPROVEN`；
  4. 快照已不存活 → 置 `STOPPED`、`cleanup_status=SUCCESS`、`ALREADY_TERMINAL` 写回 handle；
  5. `process_start_time` 与 handle 不一致 → `STOP_OWNERSHIP_UNPROVEN`（防 PID 复用）；
  6. 终止进程组后再次快照，仍存活 → `state=STOP_INCOMPLETE`、`cleanup_status=FAIL`、抛 `STOP_INCOMPLETE`；否则 `STOPPED`/`SUCCESS`/`STOPPED` 写回 handle。
- **plan 级停止与不对称**：`sglang-serve/scripts/plan.py` 的 stop 命令先 `pid=$(cat pid) || exit 1`，再 `kill -TERM -- -$pid` 轮询超时后 `kill -KILL -- -$pid` 并 `rm -f pid`（pid 文件缺失直接非零退出，说明不是本 skill 启动的服务就不碰）；`vllm-serve/scripts/plan.py` 的 stop 仅对记录的单 PID `kill $pid` 等待后 `kill -9 $pid`，**没有进程组覆盖**，若 vLLM 派生独立子进程可能遗留，需要结合 teardown 残留复查（这是源实现现状而非保证）。
- **闭环验证清理（仅语义说明）**：`verify_model_serve.sh cleanup` 单独输出 `CLEANUP_OK`/`CLEANUP_FAIL`（image 模式对同名容器执行强制删除：成功或容器本不存在 OK、容器存在但删不掉 FAIL；container 模式按 `serve .*--port $PORT` 终止匹配进程：成功 OK、之后仍 `pgrep` 到 FAIL、无匹配 OK）；`docker rm -f` 与 `pkill -f` 都可能影响同主机/同容器中的其他对象，须先确认容器名与端口归属，不应直接照抄执行。日志保留路径单独打印；调用方写入 `cleanup_status`，不得被推理成功掩盖。

**反例**：只校验 PID 不校验启动时间与命令摘要；直接 `kill -9 <pid>` 而不清理整个 SGLang 进程组；把 `STOP_INCOMPLETE` 报成 `STOPPED`；vLLM 单 PID 停止后不做残留复查；cleanup 失败但总体报 SUCCESS。

## 容器五态健康判定与故障现场保留

- **准入/健康五态**（`docker inspect` 读取 `State.Status`、`State.Running`、`State.ExitCode`、`State.OOMKilled`、`State.Error`）：

| 故障类型 | 条件 | 处理 |
| --- | --- | --- |
| `OOMKilled` | `OOMKilled=true` | 采集日志 → abort（保留现场） |
| `AbnormalExit` | `Running=false` 且 `ExitCode!=0` | 采集日志 → abort（保留现场） |
| `Stopped` | `Running=false` 且 `ExitCode=0` | 正常停止 → `docker start` 继续 |
| `Running` | `Running=true` | 正常，继续 |
| `StateError` | `State.Error` 非空 | 采集 → abort |

- **readiness 规则**：先用 `docker inspect` 取 `Running`、`ExitCode`、`OOMKilled`、镜像和创建时间；运行中只执行约定 readiness checks；不存在只在 `creation` 完整且授权时创建后重新 inspect 与检查；停止且 `ExitCode=0` 且未 OOM 可启动一次后复查；`OOMKilled=true` 或 `ExitCode!=0` 只采集 inspect 和最后 50 行日志，立即中断并保留现场；**任何分支都不允许 `docker rm`、`docker container rm` 或故障容器 restart**。
- **故障证据与返回**：
  - `docker logs --tail 50 <container_name> 2>&1`；
  - 容器内 GPU 发现：`docker exec <container_name> mx-smi -L`；若存在 `"not available"`，再执行 `docker exec <container_name> mx-smi --show-unavailable-reason`；
  - 故障时返回结构化结果且**容器保留（不执行 docker rm）**：`{"ok": false, "abort": true, "container_name": "...", "error": "ABORT: <failure_detail>", "container_health": {"status": ..., "is_running": false, "exit_code": 137, "oom_killed": true, "failure_reason": "OOMKilled"}, "container_logs_tail": "..."}`；
  - 设计取向：失败时保留现场优先于资源回收，等待上层决定修复后复用或确认清理；
  - 中止路径（整体 ABORTED）：保留容器，只 kill 容器内推理 serve 进程释放端口/GPU。
- **cleanup（正常结束路径才用）**：`cleanup.md` 的 `TEARDOWN_ACTION` 六选一表列出 `status-only`、`kill-serve-only`、`stop`、`remove`、`force-remove`（交互型工作流默认不得设破坏性 action，删除类动作须用户显式确认；其中 `force-remove`/自动成功路径的 `docker rm -f` 与 `kill` 类操作都具破坏性，只作语义说明，不应直接执行）；默认自动模式整体 `SUCCESS` 会强制删除容器，整体 `ABORTED` 保留容器只终止 serve 释放端口。残留复查 `docker ps -a --filter name=<name>`、`ss -ltn | grep -E ":<API_PORT>[[:space:]]"`、`docker exec <name> ps/pgrep`、`mx-smi`；删除路径（auto 成功/remove/force-remove）目标容器仍存在或 serve/GPU 占用仍在 → `residual=true`、`FAIL`；保留路径（auto 中止/kill-serve-only/stop）只要求端口与 serve 进程已释放，容器保留/停止属预期不算残留；serve 进程只计属于本次工作流（容器名/API_PORT/模型路径）的进程，其它用户进程只作 note 不能清理；输出含 `teardown_action`、`container_removed`、`container_stopped` 等字段。
- **脚本实现现状与文档差异**（`container_lifecycle.py`）：
  - `parse_health` 按 `|` 切 5 段（不足 5 段返回 `inspect_error`），`failure_reason` 判定顺序：`OOMKilled` → `AbnormalExit(code=N)` → `Stopped` → `StateError`；`healthy = is_running and not is_oom`；
  - `_fault_gate` 只对 `failure_reason == "OOMKilled"` 或前缀 `AbnormalExit` 触发 `cmd_fault_retain` 并 `abort=true`，`Stopped`/`StateError` 不触发该故障保留分支；
  - `cmd_cleanup` 支持 `status-only`、`kill-serve-only`/`auto-abort`、`stop`、`remove`、`force-remove`；`residual` **仅在 `container_removed` 为真时**用 `docker ps -a` 输出是否含 name 判定；
  - argparse `--teardown-action` 默认 `force-remove`，choices 含 `auto-abort`——而 `cleanup.md` 六选一表未列 `auto-abort` 且声明交互式默认不得设破坏性 action。两处为源实现与文档差异，调用时应显式传 `teardown_action` 并保留差异说明。

**反例**：OOM/异常退出后自动 restart 或 `docker rm` 毁掉现场；把 Stopped(exit 0) 当故障保留；只采 inspect 不采最后 50 行日志；根据文档表假设 `auto-abort` 不存在，或假设默认 action 安全（脚本默认 `force-remove`）；删除路径不复查容器残留。

## MetaX 容器故障 GPU 诊断

- 故障证据采集在容器内执行 `docker exec <container_name> mx-smi -L` 发现 GPU；若输出存在 `"not available"`，再执行一次全局诊断 `docker exec <container_name> mx-smi --show-unavailable-reason`。
- 残留复查时 `mx-smi` 只用于查显存；**宿主机查卡只用 `mx-smi`**，不使用其他厂商工具。
- serve 进程过滤只计属于本次工作流（按容器名/API_PORT/模型路径）的进程，其他用户进程只作 note，不能清理。
- 以上为 MetaX 内部容器工作流约定与命令样例，不声明特定 MACA 驱动版本行为、GPU 可用性原因分类或硬件实测。

## 证据与适用范围

- 来源为本地源仓 `metax_agent4kernel_all-master` 的内部运维契约；`sources/evidence/agent4kernel-serve/manifest.tsv` 只记录相对路径、原字节 SHA-256 与行数，不复制原文源码/大表。
- 类别划分：`TEARDOWN_FACTS.md`、`readiness-rules.md`、`fault-retention.md`、`cleanup.md`、`SKILL.md` 为内部规范/参考（`doc`）；`sglang_service_control.py`、`container_lifecycle.py`、`plan.py`、`verify_model_serve.sh` 为脚本实现事实（`code`）。
- 命令中的容器命名/路径/端口约定、默认 `force-remove`、`auto-abort` choices 与文档表差异、`residual` 仅在 `container_removed` 时判定、`_fault_gate` 仅触发 OOM/AbnormalExit 等均为**源实现现状与文档差异**，需按实际部署与目标版本改写；不声明通用 Kubernetes 生命周期、目标集群实测或硬件兼容性。
- 相关卡片：需要判断探针端点、双探活裁决或超时语义时跳转到[服务就绪判定与健康检查](serving-readiness-and-health.md)，需要 MetaX/MACA 选卡与 device/OOM 特征时跳转到 [MACA 服务就绪与健康检查](../../../metax/maca/guides/maca-serving-readiness-and-health.md)；需要启动计划、`ServiceSpec`/argv 重建或端口归属证明时跳转到[启动规划与配置绑定](service-config-binding-and-launch-contract.md)；需要故障复现、阶段判定与修复验收时跳转到[运行时故障排查](serving-runtime-failure-triage.md)。
