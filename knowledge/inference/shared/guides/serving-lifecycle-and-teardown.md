---
type: Guide
title: 推理服务生命周期与清理：供给型/闭环验证、进程组停止、白名单 teardown 与所有权六条件
description: 说明测试服务三类生命周期（供给型保持运行、闭环验证启动→验证→停止、profiling 一次性会话）及 teardown 语义：vLLM teardown 六动作（auto/status-only/kill-serve-only/stop/remove/force-remove）与残留复查命令、auto 成功删容器/中止保留容器仅 kill serve；benchmark-teardown 删除白名单（仅 <REMOTE_RUN_ROOT>/logs，禁删本地输出与 bench-sweep 输出，容器名取自当前 env，内联非空断言且不吞错，残留按 workflow 归属过滤）；sglang-owned-resource-cleanup 六条件（run_id、created_by_this_call、创建时间/类型/不可变 ID/证据、当前 ID 一致、allowed actions、remove_owned 且 removal_authorized）与禁止通配/模糊/前缀批量清理；sglang-service-control 用 pid/pgid/start_time/command_digest 校验归属，SIGTERM→2s→SIGKILL 进程组停止与 STOP_OWNERSHIP_UNPROVEN；docker inspect 五态健康判定与 OOM/异常退出保留现场不 rm/restart；远程 docker/ssh 执行陷阱、容器能力三态与清理结果分类。来源为本地源仓的内部 workflow 文档/脚本清单。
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
- key: bench-teardown
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/benchmark-teardown/references/benchmark-teardown.md#L5-L87
- key: owned-cleanup
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-owned-resource-cleanup/references/contract.md#L1-L14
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
- key: runtime-capability
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/container-runtime-capability-check/references/container-runtime-check.md#L7-L40
- key: remote-protocol
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/remote-ssh/references/REMOTE_EXECUTION_PROTOCOL.md#L39-L221
- key: remote-exec-protocol
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/remote-ssh/references/execution-protocol.md#L20-L78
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
- benchmark-teardown 白名单
- sglang-owned-resource-cleanup
- 所有权六条件
- STOP_OWNERSHIP_UNPROVEN
- docker inspect 五态
- fault retention OOMKilled
- CLEANUP_OK CLEANUP_FAIL
platforms:
- unknown
claims:
- id: lifecycle-types
  kind: doc
  section: 测试服务三类生命周期
  scope:
    platforms: any
  evidence:
  - lifecycle-types-a
  - lifecycle-types-b
  locator: metax_atomic_skills/skills/vllm-test-serve/SKILL.md#L103-L107; metax_atomic_skills/skills/vllm-profiling-serve/SKILL.md#L109-L112
  note: 三类生命周期并存且目的不同：1) 供给型（vllm-test-serve）面向精度/压测供给，就绪后保持运行且在 ready 后不自动清理；不用于 trace 采集供给（用 vllm-profiling-serve）、不用于闭环验证（用 model-serve-verify）或压测矩阵执行（用 bench-sweep-run），只持有就绪语义。2) 闭环验证型（model-serve-verify）启动→验证→即停，与供给型相反；vllm-test-serve 的 Do Not Use 明确指向 model_serve_verify。3) profiling 一次性会话（vllm-profiling-serve）：容器内启动可抓 kernel trace 的 vLLM serve，注入原生 --profiler-config 并关闭 prefix caching，轮询 /health 就绪，按 TP×PP×DP 计算占卡并用 mx-smi 选空闲卡后台启动，随收尾拆除（与供给型目的/生命周期不同，并存不合并）。清理/拆除服务、端口与容器归编排/teardown 语义（benchmark-teardown、vllm-teardown），端口占用事实查询归 remote_port_availability_check。
- id: vllm-teardown-actions
  kind: doc
  section: vLLM teardown 六动作与残留复查
  scope:
    platforms: any
  evidence:
  - teardown-facts
  locator: metax_atomic_skills/skills/vllm-teardown/references/TEARDOWN_FACTS.md#L3-L32
  note: TEARDOWN_ACTION 六选一：空/auto 按 workflow status（SUCCESS 删容器；ABORTED kill serve 保留容器）；status-only 只复查容器/端口/进程/GPU 不停止不删除；kill-serve-only 只 pkill -f "vllm serve" 保留容器（需用户确认）；stop docker stop <container> 释放 GPU/端口保留 stopped 容器（需确认）；remove 先 docker stop 再 docker rm（需确认）；force-remove docker rm -f（需确认）。auto 成功路径 docker rm -f（容器已不存在记 note "container already absent"）；中止路径 docker exec <container> bash -lc 'pkill -f "vllm serve" || true' 只释放端口并保留容器留诊断。复查命令：docker ps -a --filter name=<container>；ss -ltn | grep -E ":(<api_port>|8000)[[:space:]]"；docker exec <container> bash -lc 'ps -ef | grep -E "vllm serve|VLLM::|DPCoordinator|EngineCore|APIServer" | grep -v grep'；mx-smi。判读：auto 成功/remove/force-remove 若目标容器仍存在或 serve 进程/GPU 占用仍在 → residual=true、FAIL；auto 中止/kill-serve-only/stop 只要求 API 端口释放且无 serve 进程，容器保留/停止属预期不算残留；status-only 只记录不因 running 返回 FAIL。vLLM 常起多子进程（VLLM::EngineCore/DPCoordinator/APIServer），pkill -f "vllm serve" 通常连带回收；残留判断只把确认属于本次 workflow 的进程计为残留，其它用户/工作流只作 note 不能清理。远端约定：避免 $()
    或 awk $4（被本地 PowerShell 吃掉），优先管道形；查卡只用 mx-smi，不用其它厂商工具；手动强制恢复精确容器名优先，用户明确要求清全部时才用 docker ps -aq --filter name=vllm-perf- | xargs -r docker rm -f。
- id: benchmark-teardown-whitelist
  kind: doc
  section: benchmark-teardown 白名单与两步确认
  scope:
    platforms: any
  evidence:
  - bench-teardown
  locator: metax_atomic_skills/skills/benchmark-teardown/references/benchmark-teardown.md#L5-L87
  note: 默认不删除任何远端日志、benchmark 输出或容器，一切删除由确认指令驱动；双独立确认：是否删除远端容器内本次 run 的 logs、是否删除本次 runtime 容器，两项分开确认/执行可只做其一；删除容器前确认 VLLM_CONTAINER_NAME 来自当前 .workflow_env；所有远端命令经 remote_ssh_transport，docker 一律在远端宿主机执行。删除白名单：logs 仅允许当前 env REMOTE_RUN_ROOT 下 logs/ 一个路径，禁止删除本地 LOCAL_OUTPUT_ROOT，禁止删除 REMOTE_RUN_ROOT/bench-sweep（须拒绝并转人工），不接受调用方其他路径；容器删除仅允许当前 .workflow_env 记录的本 workflow 约定容器名模式且与用户确认一致，不在 env 或模式不符一律拒删；白名单外 SCOPE_OUT_OF_WHITELIST（拒删 NEEDS_AGENT）。执行顺序固定：非空断言 → 白名单内 → 执行 → 复查。删 logs 前 test -n "$REMOTE_RUN_ROOT"，删容器前 test -n "$VLLM_CONTAINER_NAME"，失败 EMPTY_PATH_ASSERT；源缺陷是 rm -rf "$REMOTE_RUN_ROOT/logs" 变量缺失会退化为 rm -rf "/logs"，修正为同一命令链内联断言+rm+test ! -e（断言失败 rm 永不执行）；判读整体退出码非 0 → DELETE_FAILED（NEEDS_AGENT）写 cleanup.log；成功记 logs_path_absent=true。容器删除修正源命令吞错（移除 >/dev/null 2>&1 || true），执行 docker stop && docker rm，非 0 → DELETE_FAILED。残留复查：docker ps -a | grep -F '$VLLM_CONTAINER_NAME' && exit 1 || exit 0（退出码 1 容器仍存在 → RESIDUAL_FOUND）；进程复查先把 ps -ef 输出过滤 grep -E 'vllm serve|VLLM::|DPCoordinator|EngineCore|APIServer'
    再 grep -F -e '$REMOTE_RUN_ROOT' -e '$VLLM_CONTAINER_NAME'，只把本 workflow 归属进程计残留（其它租户不计不清理）；mx-smi 复核 GPU 仅计本 workflow 进程占用；任一残留 → NEEDS_AGENT 留痕 cleanup.log；未确认删除对象不执行不复查对应字段 null；本地日志 $LOCAL_OUTPUT_ROOT/logs/benchmark-teardown.cleanup.log 追加不覆盖。
- id: owned-resource-six
  kind: doc
  section: sglang 资源清理六条件与禁止批量
  scope:
    platforms: any
  evidence:
  - owned-cleanup
  locator: metax_atomic_skills/skills/sglang-owned-resource-cleanup/references/contract.md#L1-L14
  note: 'run_id、ownership_manifest、execution_target 和删除授权必须实际提供；"fixture 中有一个容器"不能代替精确 ID、创建证据和可查询目标；缺少这些字段返回 INVALID_INPUT、missing_inputs、cleanup_status=NOT_RUN、removed=[]、side_effects=[]，不猜测服务器或从其他任务寻找可删除对象。资源仅当同时满足六条件才可处理：1) manifest 的 run_id 与调用值完全一致；2) 条目明确记录 created_by_this_call: true；3) 有创建时间、资源类型、不可变唯一标识和创建证据；4) 当前资源唯一标识仍与清单一致（不只依赖可复用名称或路径前缀）；5) 请求动作在条目的 allowed actions 中；6) action=remove_owned 且 removal_authorized=true。调用前已存在、来源未知、只有名称匹配、ID 已变化、属于其他 run 或清单不完整的资源必须保留；禁止通配符、模糊匹配、无界递归删除和批量前缀清理；执行后逐项复查；技术任务结果与 cleanup status 分开返回。'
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
- id: remote-execution-and-capability
  kind: doc
  section: 远程执行陷阱、容器能力探测与清理归类
  scope:
    platforms: any
  evidence:
  - remote-protocol
  - remote-exec-protocol
  - runtime-capability
  locator: metax_atomic_skills/skills/remote-ssh/references/REMOTE_EXECUTION_PROTOCOL.md#L39-L221; metax_atomic_skills/skills/remote-ssh/references/execution-protocol.md#L20-L78; metax_atomic_skills/skills/container-runtime-capability-check/references/container-runtime-check.md#L7-L40
  note: REMOTE_EXECUTION_PROTOCOL 要点：区分本地/远端宿主机/容器同步/容器异步四类命令；mx-smi 必须在宿主机执行，容器内看不到全局 GPU 占用；后台长任务唯一推荐 ssh + docker exec -d（ssh + docker exec nohup & 会挂、-it 需 PTY 会挂、远端 & 会等待 wait），docker exec -d 不返回内部错误（命令找不到也 rc0），下一步必须显式验证进程/healthz 且项目内不混用 setsid；复杂 Python/JSON/脚本默认 base64 内联，文件上传 base64 原字节并在宿主机与容器内 wc -c 校验 expected bytes 后才执行；仅 base64 过长/截断风险/字节校验失败/目录或类型不适合/调用方判定不可用时才用 SCP 兜底；禁止 SSH 多层引号内联多行 Python、echo|ssh python stdin 管道（嵌套 docker exec 不可靠）、curl -d JSON 经 SSH 变形；变量本地替换为字面值；docker inspect/image inspect 禁 --format '{{...}}'（brace expansion 静默空，改 grep "Status" 或 base64 Python 取 image_id）；长任务用远端聚合循环仅在 SUCCESS/FATAL/HEARTBEAT/TIMEOUT 四类退出并回传 ≤5 行；同一命令失败先重试 ≥3 次再查环境；长任务日志拉回本地后再写 result.json；.workflow_state.json 变更立即落盘。execution-protocol：argv 列表 shell=False、ssh -p 小写/scp -P 大写、-J 跳板、密码不出现在 argv、StrictHostKeyChecking=no 非交互；exec command 为不透明远程 shell，工作流变量由调用方完全解析；多行 Python/嵌套引号/大载荷先上传文件再执行；上传/下载返回路径与错误映射（SSH_INPUT_INVALID/SERVER_NOT_FOUND/LOCAL_PATH_MISSING/SSH_AUTH_FAILED/SSH_CONNECT_FAILED/COMMAND_TIMEOUT/COMMAND_FAILED/TRANSFER_FAILED）；退出码
    0 不能证明工件正确，消费方需自行后置检查。容器能力探测：image 模式 docker images | grep -F <RUNTIME_VALUE> 与 docker run --rm <RUNTIME_EXTRA> <image> python3 -c 'import vllm; print(vllm.__version__)'（RUNTIME_EXTRA 需 GPU 透传）；container 模式 docker ps | grep -F <RUNTIME_VALUE>、docker exec <c> bash -lc 'command -v vllm'，可选 ls <SRC_MODEL_PATH>/config.json 确认模型已挂载；不存在 RUNTIME_MISSING，探测失败 probe_ok=false 记 stderr；输出 {exists, probe_ok, details}；runtime_mode 非 image|container → RUNTIME_MODE_INVALID。
- id: scope-boundary
  kind: doc
  section: 证据与适用范围
  scope:
    platforms: any
  evidence:
  - manifest-obs
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 来源为本地源仓 metax_agent4kernel_all-master 的内部 workflow 运维契约（doc/code）；manifest.tsv 只记录相对路径、原字节 SHA256 与行数。命令中的容器命名/路径/端口约定、默认 force-remove、auto-abort 与文档表差异均为内部实现现状，需按实际部署改写与显式确认；代码与文档冲突处（auto-abort、residual 判定、cleanup 默认值）按实际脚本行为并保留差异；无目标集群实测或通用 K8s 生命周期保证。
---
## 结论速览

- **先分清三种生命周期**：供给型（`vllm-test-serve`）就绪后保持运行；闭环验证（`model-serve-verify`）验证后即停；profiling 是一次性会话。清理归 teardown，不要把供给型服务当一次性会话，也不要让验证后服务悬空。
- **删除必须可证明归属**：`vLLM teardown` 六动作中删除/强删类必须先获确认；`benchmark-teardown` 白名单只允许本次 run 的 `logs/` 与 env 指定容器；SGLang 清理需同时满足六条件（run_id、created_by_this_call、创建证据、ID 一致、allowed actions、remove_owned+授权），禁止通配/模糊/前缀批量删除。
- **故障现场优先保留**：OOMKilled/异常退出只采日志与 inspect 后中止，不 `restart`、不删除容器；容器五态与脚本默认 `force-remove`/`auto-abort` 差异以源码事实标明，需显式指定 teardown action。
- **高风险命令只解释语义**：`rm -rf`、`docker rm -f`、批量 `xargs docker rm -f`、`pkill -f` 等在本卡只作风险与保护语义说明，不推荐直接复制执行。

## 测试服务三类生命周期

| 类型 | 代表 skill | 生命周期 | 边界 |
| --- | --- | --- | --- |
| 供给型 | `vllm-test-serve` | 启动 → 就绪 → 保持运行；就绪后不自动清理 | 面向精度/压测供给；不用于 trace 采集供给、不用于闭环验证、不用于压测矩阵执行，只持有就绪语义 |
| 闭环验证型 | `model-serve-verify` | 启动 → 验证/冒烟 → 停止（保留日志） | 生命周期与供给型相反；`CLEANUP_OK`/`CLEANUP_FAIL` 单独披露 |
| profiling 一次性会话 | `vllm-profiling-serve` | 容器内启动带原生 `--profiler-config` 的 vLLM serve（关闭 prefix caching）→ 轮询 `/health` → 采集 → 随收尾拆除 | 按 `TP×PP×DP` 计算占卡、用 `mx-smi` 选空闲卡后台启动；目的与生命周期负载不同于供给型，二者并存不合并 |

- **职责分层**：清理/拆除服务、端口与容器归编排/teardown 语义（`benchmark-teardown`、`vllm-teardown`）；端口占用事实查询归 `remote_port_availability_check`（只报事实不做选择）；压测矩阵命令规划归 `bench-sweep-run`。

**反例**：为抓 trace 用供给型 `vllm-test-serve` 而不注入 `--profiler-config`/不关闭 prefix caching；闭环验证后忘记清理留下运行服务；把 profiling 一次性会话当长期供给服务。

## vLLM teardown 六动作与残留复查

| `TEARDOWN_ACTION` | 行为 | 需用户明确确认 |
| --- | --- | --- |
| 空 / `auto` | 按 workflow status：SUCCESS 删容器；ABORTED kill serve 保留容器 | 编排器使用时不额外询问 |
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

## benchmark-teardown 白名单与两步确认

- **语义门禁**：
  - 默认不删除任何远端日志、benchmark 输出或容器；一切删除均由确认指令驱动；
  - **双独立确认**：① 是否删除远端容器内本次 run 的 logs；② 是否删除本次 runtime 容器；两项必须分开确认、分开执行，可只做其一；
  - 删除容器前必须确认 `VLLM_CONTAINER_NAME` 来自当前 `.workflow_env`，不删用户未确认的容器；
  - 所有远端命令经 `remote_ssh_transport` 执行，docker 一律在远端宿主机执行，不在本地执行。
- **删除范围白名单（唯一允许目标）**：
  - **logs 删除**：仅当前 env 的 `REMOTE_RUN_ROOT` 下 `logs/` 一个路径；禁止删除本地 `$LOCAL_OUTPUT_ROOT`；禁止删除 `$REMOTE_RUN_ROOT/bench-sweep`（"删除远端 benchmark 输出"不在白名单内，须拒绝并转人工）；不接受调用方传入任何其他路径（禁外部注入）；
  - **容器删除**：仅允许当前 `.workflow_env` 记录的本 workflow 约定容器名模式（以 env `VLLM_CONTAINER_NAME` 为准，如 `vllm-bench-<workflow_id>` 形态），且与用户确认时一致；不在 `.workflow_env` 中或模式不符一律拒删；
  - 白名单外 → `SCOPE_OUT_OF_WHITELIST`（拒删，`NEEDS_AGENT`）。
- **执行顺序（固定）**：非空断言 → 白名单内 → 执行 → 复查；断言不过不进入任何 rm。
  - 删 logs 前必须先做非空断言 `test -n "$REMOTE_RUN_ROOT"`；删容器前先断言 `test -n "$VLLM_CONTAINER_NAME"`；失败记 `EMPTY_PATH_ASSERT`（变量缺失不执行删除）。源缺陷是把 `rm -rf "$REMOTE_RUN_ROOT/logs"` 写在双引号命令展开中，变量缺失会退化为删除 `/logs`；修正要求同一命令链内联非空断言、执行递归删除、再用 `test ! -e` 复查，任何一步非 0 → `DELETE_FAILED`（`NEEDS_AGENT`），详情写 cleanup.log；成功记 `logs_path_absent=true`。`rm -rf` 属递归强制删除，本卡只解释源缺陷与保护语义，不提供可直接复制执行的命令；执行前必须确认路径确属本次 run 的 `logs/` 且在双确认白名单内。
  - 删容器要移除源命令的 `>/dev/null 2>&1 || true` 静默吞噬，按“先 stop 再 rm”执行并检查非 0 → `DELETE_FAILED`；这同样是不可逆的容器删除操作，只能在白名单与双独立确认之后进行。
- **残留复查**：
  - 容器：`docker ps -a | grep -F '$VLLM_CONTAINER_NAME' && exit 1 || exit 0`，退出码 1 → `container_absent=false` → `RESIDUAL_FOUND`；退出码 0 → `container_absent=true`；
  - 进程：`ps -ef | grep -E 'vllm serve|VLLM::|DPCoordinator|EngineCore|APIServer' | grep -v grep | grep -F -e '$REMOTE_RUN_ROOT' -e '$VLLM_CONTAINER_NAME' || true`；只把命令行含本 workflow 归属特征（`REMOTE_RUN_ROOT` 路径或本 workflow 容器名）的 vLLM 相关进程计为残留，其他租户/工作流不计入、不得清理（源实现裸 `ps -ef | grep -E ...` 不做归属过滤，多租户必误报，已修正）；
  - GPU：`mx-smi || true`，仍被本 workflow 相关进程占用 → `gpu_released=false` → `RESIDUAL_FOUND`；
  - 任一残留 → `NEEDS_AGENT`，证据写 cleanup.log；未确认删除对象不执行删除、不复查，对应报告字段为 null。
- **留痕**：`$LOCAL_OUTPUT_ROOT/logs/benchmark-teardown.cleanup.log` 追加不覆盖；内容含断言结果、白名单判定、每条删除命令退出码与输出、复查结果与残留证据；删除失败或发现残留不得静默（`NEEDS_AGENT` + cleanup.log）。

**反例**：用 `rm -rf "$UNSET_VAR/logs"` 展开成 `/logs`；删除 `bench-sweep` 输出或本地输出；不归属过滤导致多租户误报；删除失败被 `|| true` 吞掉；容器名不取自当前 env。

## sglang 资源清理六条件与禁止批量

`run_id`、`ownership_manifest`、`execution_target` 和删除授权必须实际提供；"fixture 中有一个容器"不能代替精确 ID、创建证据和可查询目标。缺少这些字段返回 `INVALID_INPUT`、`missing_inputs`、`cleanup_status=NOT_RUN`、`removed=[]`、`side_effects=[]`，不猜测服务器或从其他任务寻找可删除对象。

资源只有**同时**满足以下六条件才可处理：

1. manifest 的 `run_id` 与调用值完全一致；
2. 条目明确记录 `created_by_this_call: true`；
3. 有创建时间、资源类型、不可变唯一标识和创建证据；
4. 当前资源唯一标识仍与清单一致，不只依赖可复用名称或路径前缀；
5. 请求动作在条目的 allowed actions 中；
6. `action=remove_owned` 且 `removal_authorized=true`。

- 调用前已存在、来源未知、只有名称匹配、ID 已变化、属于其他 run 或清单不完整的资源必须保留。
- 禁止通配符、模糊匹配、无界递归删除和批量前缀清理；执行后逐项复查；技术任务结果与 `cleanup status` 分开返回。

**反例**：按容器名前缀删除全部 `vllm-*`；仅凭名称或路径前缀匹配；run_id 不一致仍清理；清单不完整时猜测归属。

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

## 远程执行陷阱、容器能力探测与清理归类

- **远端命令分层**：本地命令、远端宿主机（`mx-smi`、`docker run/pull`、host curl、`ss -ltn`）、容器内同步等待（短命令）、容器内异步后台（`docker exec -d` 长任务，如量化、vllm serve）。**`mx-smi` 必须在宿主机执行，不要进容器**（容器看不到全局 GPU 占用会误判）。
- **后台启动长任务**：
  - 唯一推荐写法：`ssh_remote.sh <SERVER_NAME> "docker exec -d ${CONTAINER} bash -l -c '<command> > /tmp/<task>.log 2>&1'"`；`-d` 在 docker 守护进程层面 detach，SSH 立即拿到 exit 0；
  - 禁止写法：`ssh ... "docker exec ${C} bash -c 'nohup <cmd> &'"`（父进程 bash 等待，SSH 挂）、`docker exec -it`（无 TTY 挂或异常退出）、`ssh ... "<cmd> &"`（远端解析后等待 wait()）；
  - `docker exec -d` **不返回内部错误**：容器内命令找不到仍返回 0，下一步必须显式验证（`ps aux | grep <pattern>` 或 `curl /healthz`）；项目统一用 `-d`，不混用 `setsid`。
- **复杂 Python / JSON / 上传**：涉及列表参数、JSON body、多层嵌套引号、特殊字符时禁止直接拼到 `python3 -c "..."`；默认 base64 内联；独立文件上传用原字节 base64，上传后宿主机与容器内都要 `wc -c` 严格等于本地 `EXPECTED_BYTES` 才执行；仅 base64 过长/截断风险、字节校验失败、目录或类型不适合、调用方判定不可用时才用 SCP 兜底；禁止 SSH 内联多行含引号 Python、`echo '...' | ssh ... 'python3'`（嵌套 docker exec stdin 不可靠）、`curl -d '{"a":1}'` 经 SSH 内联（JSON 经两层 shell 变形）。
- **变量与 inspect**：所有 `<VAR>` 在本地替换为字面值后再发远端（远端自身变量如 `$(date)` 用 `\$` 或单引号保留）；`docker inspect/image inspect` 禁用 `--format '{{...}}'`（`{{` `}}` 被远端 bash 当 brace expansion 静默返回空），改用 `docker inspect $C | grep '"Status"' | head -1` 或 base64 内联 Python 提取 image_id。
- **轮询与重试**：远端聚合循环仅在 SUCCESS/FATAL/HEARTBEAT/TIMEOUT 四类退出并回传 ≤5 行（避免每分钟 SSH 挤爆上下文）；任何远端命令返回错误先重试同一命令（可多次），连续失败 ≥3 次后才考虑环境层面；长任务日志拉回本地（确认成功→拉取日志→写 result.json 三步按序）；`.workflow_state.json` 变更立即落盘（执行前 RUNNING、SUCCESS 立即写、FATAL 立即 ABORTED+后续 SKIPPED）。
- **SSH/SCP provider 合约**（`execution-protocol.md`）：始终 argv 列表 `shell=False`；SSH 小写 `-p`，SCP 大写 `-P`；跳板机 `-J user@host:port`；密码绝不出现在 argv；`StrictHostKeyChecking=no` 保持非交互；`exec` 的 `command` 是不透明远程 shell 字符串，不插值工作流变量、不构造嵌套 Docker 命令，多行 Python/嵌套引号/大载荷先上传文件再执行；上传/下载返回 `transferred_path`；错误映射 `SSH_INPUT_INVALID`、`SERVER_NOT_FOUND`、`LOCAL_PATH_MISSING`、`SSH_AUTH_FAILED`（255+认证诊断）、`SSH_CONNECT_FAILED`（255 无认证诊断）、`COMMAND_TIMEOUT`、`COMMAND_FAILED`、`TRANSFER_FAILED`；**退出码 0 不能证明工件正确**，消费方必须做后置条件检查；provider 仅脱敏捕获输出/错误/argv 中目标机与跳板机密码精确值，调用方拥有的输入（如 `.workflow_env`）由调用方管理生命周期。
- **容器能力探测**：
  - `image` 模式：`docker images | grep -F <RUNTIME_VALUE>` 判存在；`docker run --rm <RUNTIME_EXTRA> <RUNTIME_VALUE> python3 -c 'import vllm; print(vllm.__version__)'` 探测（`RUNTIME_EXTRA` 需 GPU 透传，漏透传会让验证阶段 vLLM 启动失败）；镜像不在 → `exists=false` → `RUNTIME_MISSING`；探测非零/无版本输出 → `probe_ok=false` 记 stderr；
  - `container` 模式：`docker ps | grep -F <RUNTIME_VALUE>` 判运行中容器存在；`docker exec <RUNTIME_VALUE> bash -lc 'command -v vllm'` 探测；可选 `docker exec <RUNTIME_VALUE> ls <SRC_MODEL_PATH>/config.json` 确认模型目录已挂载；无匹配 → `RUNTIME_MISSING`；
  - 自定义 `probe_cmd` 替换引号内命令仍走 `docker run --rm`/`docker exec`；结构化输出 `{"exists": true, "probe_ok": true, "details": {"vllm_version": "0.26.0"}}`；`runtime_mode` 非 `image|container` → `RUNTIME_MODE_INVALID`。
- **清理结果归类**：闭环验证 `CLEANUP_OK`/`CLEANUP_FAIL` 与推理结果分离；teardown 的 `DELETE_FAILED`/`RESIDUAL_FOUND`/`STOP_INCOMPLETE` 均不得被主任务成功掩盖；`cleanup_status` 不替代技术结论。

**反例**：在容器内跑 `mx-smi`；`docker exec -d` rc0 就认为服务启动；用 `docker inspect --format '{{.State.Status}}'` 经 SSH 取到空串；`echo ... | ssh ... python3` 把脚本 stdin 弄丢；密码写进命令行参数；把退出码 0 当作上传文件内容正确；镜像探测不带 GPU 透传。

## 证据与适用范围

- 来源为本地源仓 `metax_agent4kernel_all-master` 的内部 workflow 运维契约；`sources/evidence/agent4kernel-serve/manifest.tsv` 只记录相对路径、原字节 SHA-256 与行数，不复制原文源码/大表。
- 类别划分：`TEARDOWN_FACTS.md`、`benchmark-teardown.md`、`contract.md`、`readiness-rules.md`、`fault-retention.md`、`cleanup.md`、`REMOTE_EXECUTION_PROTOCOL.md`、`execution-protocol.md`、`container-runtime-check.md`、`SKILL.md` 为内部规范/参考（`doc`）；`sglang_service_control.py`、`container_lifecycle.py`、`plan.py`、`verify_model_serve.sh` 为脚本实现事实（`code`）。
- 命令中的容器命名/路径/端口约定、默认 `force-remove`、`auto-abort` choices 与文档表差异、`residual` 仅在 `container_removed` 时判定、`_fault_gate` 仅触发 OOM/AbnormalExit 等均为**源实现现状与文档差异**，需按实际部署与目标版本改写；不声明通用 Kubernetes 生命周期、目标集群实测或硬件兼容性。
- 相关卡片：需要判断探针端点、双探活裁决或超时语义时跳转到[服务就绪判定与健康检查](serving-readiness-and-health.md)，需要 MetaX/MACA 选卡与 device/OOM 特征时跳转到 [MACA 服务就绪与健康检查](../../../metax/maca/guides/maca-serving-readiness-and-health.md)；需要启动计划、`ServiceSpec`/argv 重建或端口归属证明时跳转到[启动规划与配置绑定](service-config-binding-and-launch-contract.md)；需要故障复现、阶段判定与修复验收时跳转到[运行时故障排查](serving-runtime-failure-triage.md)。
