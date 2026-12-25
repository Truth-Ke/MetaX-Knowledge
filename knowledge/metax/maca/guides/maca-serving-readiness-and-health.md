---
type: Guide
title: MACA 服务就绪与健康检查：SGLang W8A8 量化启动测试、vLLM 与 mx-smi 探活
description: MetaX/MACA 服务就绪与健康检查工作流：覆盖 SGLang（t-step3）W8A8 量化启动测试（--quantization w8a8_int8、--tp-size 优先或 --tp、flag 终验、启动期 TP/内存峰值）、vLLM 可执行路径回退与 mx-smi 宿主机选卡、监听级端口复用、/v1/models 与 /health 探针、host/容器双探活裁决（SUCCESS/NEEDS_AGENT/FAILED，rc 0/10/11/12）、致命日志 8 词与 tail -120、300s 静止/1800s 闭环/2h 墙钟超时、MACA device/OOM/ioctl 重选卡特征、ServiceSpec 五字段 config_digest。启动测试只验证量化产物能拉起并 ready，不等同于 W4A8/W8A8 支持矩阵、精度评测或回答正确性；选路与配置示例的查阅入口见正文首屏。来源为本地内部 workflow 文档/脚本清单，不声明硬件实测；platforms c500/c550/c600u 是栈可移植分类，非逐 SKU 验证。
tags:
- task.validation
- task.debugging
- topic.model_serving
- topic.deployment
- topic.runtime
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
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
- key: ready-run
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/model-service-ready/scripts/run.py#L20-L53
- key: sglang-quant-scope
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-serve/references/sglang-serve.md#L1-L20
- key: sglang-quant-gate
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-serve/references/sglang-serve.md#L112-L130
- key: sglang-quant-pybin
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-serve/references/sglang-serve.md#L165-L165
- key: sglang-quant-flags
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-serve/references/sglang-serve.md#L192-L200
- key: manifest-obs
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
aliases:
- MACA 服务就绪
- mx-smi 选空闲卡
- /opt/conda/bin/vllm
- MACA device OOM
- ioctl create queue block timeout
- service-health-check 裁决
- maca-serving-readiness
- 服务健康检查 MACA
- SGLang W8A8 t-step3 serve 约束
- --tp-size 优先 W8A8
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: maca-select-and-path
  kind: doc
  section: MetaX 选卡与启动路径（mx-smi、vLLM 回退）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - serve-readiness
  - profiling-facts
  locator: metax_atomic_skills/skills/vllm-test-serve/references/serve-readiness.md#L7-L66; metax_atomic_skills/skills/vllm-profiling-serve/references/PROFILING_SERVE_FACTS.md#L25-L33
  note: vLLM 可执行路径先 docker exec which vllm，失败回退 ls /opt/conda/bin/vllm，仍不存在 VLLM_BIN_NOT_FOUND（FATAL）；文档注明该类镜像 which vllm 可能失败、实际常为 /opt/conda/bin/vllm，需按目标镜像复核。端口候选默认 8000..8005（指定 port 则跳过遍历），必须消费监听级/TCP bind 事实 (port,in_use,listener)，不得用 curl 判空闲；in_use=true 时若 GET /v1/models HTTP 200 且响应体含目标 model_path 视为同模型残留服务并复用（跳过选卡/启动），否则跳过该端口且不得 kill 他人进程；全占用且无同模型服务 ALL_PORTS_OCCUPIED（FATAL）。选卡在宿主机执行 mx-smi（容器内看不到全局占用），解析 Process 表选未出现的编号最小 N 张（N 为 --tensor-parallel-size，缺省 1），不足 INSUFFICIENT_GPUS（NEEDS_USER，不自动抢占）。启动用 docker exec -d，--host 0.0.0.0 配合 --network=host，日志固定 /tmp/vllm_serve.log；profiling-serve 容器内健康探测 curl http://127.0.0.1:<API_PORT>/health 返回 200 即就绪。以上是 MetaX 部署工作流规范/经验，非硬件实测。
- id: maca-error-features
  kind: doc
  section: MACA 设备/OOM 错误特征与重选卡
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - serve-readiness
  locator: metax_atomic_skills/skills/vllm-test-serve/references/serve-readiness.md#L89-L115
  note: '日志错误分类：RuntimeError Worker failed with error ''PassManager::run failed''、EngineCore RuntimeError 伴 APIServer 退出、APIServer 日志末尾出现 sys.exit(main()) → ADAPTATION_FATAL（FATAL，立即停止轮询并拉取完整 serve 日志）；out of memory/OOM、device error/MACA device → OOM_OR_DEVICE_ERROR（NEEDS_AGENT，附日志末尾 100 行；OOM 或可通过加大 --tensor-parallel-size 解决，交人工判断不视为永久不可恢复）；Address already in use / bind: address already in use → SERVE_START_FAILED（FAIL 可重试，重走端口选择）；[mxkwCreateQueueBlock][Hint]ioctl create queue block timeout → GPU 被其他进程占用，按清理后回到选卡步骤重选卡重启且不计入 attempts。重试前只在目标容器内 pkill -f "vllm serve" 清理本 workflow 启动的 serve 进程并确认无残留；宿主机他人/其他工作流进程不得 kill；启动前先探测同模型是否已就绪避免双启动。以上特征来自内部文档记载的日志样例，不代表在任一 C5xx 机型上的实测复现。'
- id: health-verdict
  kind: code
  section: 双探活、致命日志与裁决
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - health-skill
  - health-ref
  - health-terms
  - health-decide
  - health-tail
  locator: metax_atomic_skills/skills/service-health-check/SKILL.md#L69-L138; metax_atomic_skills/skills/service-health-check/references/health-check.md#L21-L68; metax_atomic_skills/skills/service-health-check/scripts/health_check.py#L25-L34; metax_atomic_skills/skills/service-health-check/scripts/health_check.py#L128-L151; metax_atomic_skills/skills/service-health-check/scripts/health_check.py#L255-L263
  note: service-health-check 对 OpenAI-compatible 服务探 GET /v1/models（host 127.0.0.1:<port> timeout 10s，非 200 记录真实 code，网络异常 code=000；extract_model_id 取 data[].id），若容器运行再进容器用 python3 -c 探同端点；对日志尾部小写化匹配 FATAL_LOG_TERMS 8 词（traceback、no module named、hfvalidationerror、can't load the configuration、unrecognized arguments、address already in use、out of memory、runtimeerror）。decide_status 优先级：host_ok 且 served_model_name → SUCCESS/host_v1_models_ok rc0；container_ok 且 served_model_name → NEEDS_AGENT/container_ok_but_host_unreachable rc10；fatal_reason → FAILED/fatal_log:<term> rc11；否则 FAILED/host_error 或 container_error 或 v1_models_not_ready rc12；缺端口 SystemExit(1)。host 通过即 SUCCESS（即使容器未运行）；仅容器通是 host 侧网络/端口映射问题故 NEEDS_AGENT；证据快照写 REMOTE_WORK_DIR/logs/（result JSON、host/container body 快照、日志尾部）。代码 tail -120 读取日志末尾 120 行，参考文档文字写“日志前 120 行”与代码冲突，以代码 tail -120 为准；默认日志路径 /external/ai/infer_logs/<container_name>.log 为镜像环境事实，目标环境需复核。
- id: readiness-timeouts
  kind: doc
  section: 超时、轮询与进程组停止
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - serve-readiness
  - sglang-source
  - verify-run
  - profiling-facts
  locator: metax_atomic_skills/skills/vllm-test-serve/references/serve-readiness.md#L68-L115; metax_atomic_skills/skills/sglang-serve/references/source-v1.md#L7-L27; metax_atomic_skills/skills/model-serve-verify/references/verify-run.md#L16-L51; metax_atomic_skills/skills/vllm-profiling-serve/references/PROFILING_SERVE_FACTS.md#L25-L33
  note: vLLM 就绪判据为 HTTP 200 且 /v1/models 响应含 model_path（缺一不可）；首轮立即探，前 4 轮固定 15s，其后按日志内容 sleep（Loading weights/%/it/s 60s；Initializing/Starting/Building/Compiling 30s；日志有变化无可识别进度 45s；无变化 60s），每轮 tail -n 100 算哈希，哈希变化静止归零；日志连续静止累计 300s（STALE_TIMEOUT=300）未就绪 → READINESS_TIMEOUT（FAIL 可重试），墙上时钟上限 2h（timeout_ms 7200000）。SGLang 上游式就绪为轮询 /health 2s 至 timeout，停止语义为对进程组 SIGTERM→等 30s→SIGKILL（launch_server 会派生 scheduler/tokenizer 子进程，杀单 pid 有孤儿风险）；本 skill 规划器用 nohup setsid 并以 kill -TERM -- -$pid → 轮询 → kill -KILL -- -$pid 翻译进程组停止，默认端口 30000。model-serve-verify 每 60s check：health READY 进冒烟、TRACEBACK_FOUND 或 DEAD 失败、ALIVE+NOT_READY 继续，超过 1800s 判失败；冒烟 POST /v1/completions 返回 200 且含 choices 输出 INFER_OK；cleanup 的 CLEANUP_OK/CLEANUP_FAIL 单独记录，不被推理成功掩盖。profiling-serve 用 TP×PP×DP 计算占卡（EP 复用 world 不额外占卡），当前仅单卡 TP=1 有真机验证描述，多卡组合未验证。
- id: sglang-quant-serve-constraints
  kind: doc
  section: SGLang-MetaX 量化测试 serve 约束（W8A8/TP/解释器/flag 终验）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-quant-scope
  - sglang-quant-gate
  - sglang-quant-pybin
  - sglang-quant-flags
  locator: metax_atomic_skills/skills/sglang-serve/references/sglang-serve.md#L1-L20; metax_atomic_skills/skills/sglang-serve/references/sglang-serve.md#L112-L130; metax_atomic_skills/skills/sglang-serve/references/sglang-serve.md#L165-L165; metax_atomic_skills/skills/sglang-serve/references/sglang-serve.md#L192-L200
  note: t-step3 在 t-step2 的 MACA 测试容器内启动 sglang.launch_server 验证 W8A8 量化产物能启动并 ready（不调用 /v1/chat/completions、不判回答内容，固定问答属于 t-step4）。硬闸：RUNTIME_PARAMETERS 必须含 --quantization w8a8_int8 与 --tp-size <N> 或 --tp <N>，提取 --tp-size/--tp 的值为 RUNTIME_TP_SIZE；优先 --tp-size，因为部分 SGLang MACA 镜像不接受 --tp；若用户只给 TENSOR_PARALLEL_SIZE=<N>，返回 NEEDS_USER 并提示追加 --quantization w8a8_int8 --tp-size <N> --trust-remote-code，已有其他 SGLang 参数只追加缺失片段不覆盖。TP 不是单调调参：过小可能单卡显存不足，过大可能因多 rank 同时加载/编译触发启动期 CPU/容器内存峰值甚至 SIGKILL（如 tp=2 单卡显存不足、tp=8 SIGKILL）；未获用户显式授权不得自行改写 RUNTIME_PARAMETERS，返回 NEEDS_AGENT/NEEDS_USER 与候选。失败归因前先用 tstep3_diagnose_log.py 分类，不得把 torch.cuda 字样直接解释为 MACA/W8A8 不兼容；不默认用 curl，health_probe.py 只负责 readiness，PID/exitcode/日志阶段/超时由 tstep3_poll.py 统一判断。解释器检查 docker exec <container> which python，失败回退检查 /opt/conda/bin/python，存在记 PY_BIN=/opt/conda/bin/python，否则 FATAL；不要在容器内 pip install sglang；import sglang 失败返回 FATAL 并检查镜像/Python 路径。flag 终验用目标镜像内 check_serve_flags.py --params '<RUNTIME_PARAMETERS>'：退出 0 且 unknown=[]
    才继续；非 0 返回 NEEDS_USER 展示 unknown flags；若 unknown 仅含 --tp 且当前没有 --tp-size，优先建议改为 --tp-size 后续跑。设备导出在启动命令同时 export CUDA_VISIBLE_DEVICES=<GPU_IDS> 与 export MACA_VISIBLE_DEVICES=<GPU_IDS>；端口/poller/300s/1800s/OOM/API_PORT 细节见 service-config-binding-and-launch-contract。平台边界：这是 MACA 上的 SGLang-MetaX 量化测试流程；c500/c550/c600u 为栈可移植分类，源文未逐 SKU 实测。
- id: config-digest-and-boundary
  kind: doc
  section: 配置绑定摘要与证据边界
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-exec
  - ready-exec
  - ready-run
  - sglang-source
  - manifest-obs
  locator: metax_atomic_skills/skills/sglang-serve/references/execution.md#L3-L17; metax_atomic_skills/skills/model-service-ready/references/execution.md#L1-L20; metax_atomic_skills/skills/model-service-ready/scripts/run.py#L20-L53; sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: ServiceSpec 的五个业务字段为 engine、model_identity、endpoint、served_model_id、configuration；config_digest 为这五项规范 JSON 的 SHA-256（不包含 config_digest 自身）；执行文档写 configuration 精确包含 host/port/tensor_parallel_size/model_path/extra_args/executable 六键，但实际 model-service-ready/scripts/run.py 的检查是 all(k in config for k in (...))，只要求六键存在、允许额外键（文档与实现存在措辞差异，配置绑定仍以 config_digest 与重建 argv 比对为准）；量化/DP/PP 等版本参数放入核对过的 extra_args 并保留顺序；没有配置证据时 config_digest=null，不得凭空补摘要。ready 的 /v1/models 只证明模型列表，配置一致还需 JobHandle、配置摘要、PID 起始时间与监听端口归属；当前监听端口证据只检查记录的主 PID，子进程持有端口时可能保守拒绝，该限制尚待目标版本真实进程树验证，不应标记为完整服务集成通过。/v1/models 探活、/health 探活、日志 grep 是不同 skill 的端点口径，应按引擎与目的分别使用而非统一规则。来源为本地只读工作区内部 workflow 文档/脚本，不声明硬件实测、性能或兼容性支持；README 仅为辅助说明，不作技术依据。
---
## 范围与配套卡导航（先读）

- **本卡覆盖**：SGLang（t-step3）在 MACA 测试容器内的 W8A8 量化启动测试与服务就绪/探活，以及 vLLM 的 `mx-smi` 选卡、路径回退、双探活、超时与 device/OOM 日志判定。这里的启动测试只说明 W8A8 量化产物能拉起并达到 ready，**不等同于支持矩阵、精度评测或回答正确性验证**。
- **问 W4A8/W8A8 量化、选路或兼容性时，先查以下入口**（本卡只做导航，不扩写其结论）：
  - SGLang v0522 的 W4A8/W8A8 机制、开关与限制：见 [MACA 量化：W4A8/W8A8、JIT DeepGEMM、fused quant 与 index cache（v0522）](../../../inference/sglang/guides/quantization.md)（分支与平台范围以该卡为准）；
  - 跨后端的量化兼容性判定：见 [量化运行时兼容性](../../../inference/shared/concepts/quantization/quant-runtime-compatibility.md)；
  - 具体配置示例与能力约束：W4A8 TP8+PD 推荐部署配方见 [DSV4.1-Flash W4A8 TP8 + PD 推荐部署](../../../inference/sglang/recipes/recipe-dsv4-w4a8-tp8-pd.md)，W8A8/W4A8 的 DeepEP low_latency 能力与后端约束见 [W8A8 DeepEP low_latency](../../../inference/sglang/capabilities/cap-w8a8-ll.md) 与 [W4A8 masked DeepEP low_latency](../../../inference/sglang/capabilities/cap-w4a8-ll.md)；W8A8 量化流水线与配置库存/注入命令见 [LightCompress / LLMC W8A8 量化流水线](../../../inference/shared/guides/llmc-lightcompress-w8a8-quantization.md)。

## 结论速览

- **先看栈与平台**：本卡面向 MACA 上的 vLLM/SGLang 服务栈（`c500/c550/c600u` 为栈可移植分类，非逐 SKU 实测）；选卡必须在宿主机跑 `mx-smi`，端口必须用监听事实而非 `curl` 000 判断。
- **就绪/健康是两套口径**：vLLM 就绪要 `/v1/models` 200 且含目标模型；通用 `service-health-check` 用 host/容器双探活 + 致命日志 8 词裁决（rc 0/10/11/12），代码 `tail -120` 与文档“前 120 行”冲突时以代码为准。
- **量化测试 serve 先过硬闸**：SGLang-MetaX t-step3 必须带 `--quantization w8a8_int8` 与 `--tp-size`/`--tp`，优先 `--tp-size`；TP 非单调，不得擅自改写参数或 `pip install sglang`，先做 flag 终验。
- **高风险命令仅解释语义**：容器内 `pkill -f` 清理、后台启动命令与 `docker rm -f` 类操作具有误杀/破坏风险，不应直接照抄执行；先确认容器与进程归属。配置绑定需结合 [ServiceSpec 与 argv 重建](../../../inference/shared/guides/service-config-binding-and-launch-contract.md)。

## MetaX 选卡与启动路径（mx-smi、vLLM 回退）

- **vLLM 可执行路径**：先 `docker exec <container_name> which vllm`；返回路径记 `VLLM_BIN`；失败时查 `/opt/conda/bin/vllm`：存在则 `VLLM_BIN=/opt/conda/bin/vllm`，不存在 → `VLLM_BIN_NOT_FOUND`（FATAL）。文档记录该类镜像中 `which vllm` 可能失败、实际路径常为 `/opt/conda/bin/vllm`，这是镜像环境经验，需在目标环境复核。
- **端口选择**：调用方指定 `port` 时只查该端口；否则按 `8000, 8001, 8002, 8003, 8004, 8005` 顺序。每个候选消费监听级/TCP bind 事实 `(port, in_use, listener)`：
  - `in_use=false` → 选定为 `API_PORT`；
  - `in_use=true` → `curl -s --max-time 5 http://localhost:<PORT>/v1/models`；**HTTP 200 且响应体包含目标 `model_path`** 说明是上次残留的同模型服务，记该端口并跳过选卡/启动直接进入就绪轮询；其他情况（模型不匹配、非 200、超时、拒绝）跳过该端口，**不得 kill 监听进程**；
  - 全部占用且无同模型服务 → `ALL_PORTS_OCCUPIED`（FATAL）。
  - **不得用 curl 判空闲**：vLLM 加载模型阶段已绑定端口但 HTTP 尚未响应，`curl --max-time 2` 返回 `000` 会误判空闲，随后新实例报 `Address already in use`。
- **选卡（宿主机 mx-smi）**：在宿主机（容器外）执行 `mx-smi`，读取底部 `Process` 表，选出未出现在 Process 表中的 GPU 编号，取编号最小的 N 张（N = `--tensor-parallel-size` 解析值，缺省 1），记 `GPU_IDS`；空闲卡数不足 N → `INSUFFICIENT_GPUS`（`NEEDS_USER`），展示完整 `mx-smi` 输出并暂停，询问等待释放或强制指定，不自动抢占。
- **启动**：`docker exec -d <container_name> bash -c "export CUDA_VISIBLE_DEVICES=<GPU_IDS>; <VLLM_BIN> serve <model_path> <serve_params> --host 0.0.0.0 --port <API_PORT> > /tmp/vllm_serve.log 2>&1"`；`--host 0.0.0.0` 配合容器 `--network=host` 使宿主机 `localhost:<API_PORT>` 可达。`--model/--host/--port` 由负责启动的 skill 注入，`serve_params` 若已携带这三项直接 `INVALID_INPUT`。
- **profiling 服务探测**：容器内有 curl 时 `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:<API_PORT>/health`，返回 200 即就绪；无 curl 退 python urllib。服务实际占卡 `RUNTIME_GPU_COUNT = TP × PP × DP`（未给时从参数解析 `--tensor-parallel-size/--tp`、`--pipeline-parallel-size/--pp`、`--data-parallel-size/--dp`，缺省各 1；EP 不额外占卡）；仅 TP=1 单卡组合有真机验证描述，多卡组合首次执行需如实回填。

**反例**：用 `curl` 返回 000 判端口空闲；在容器内跑 `mx-smi` 读全局占用；把已存在的同模型服务当新实例再启动；资源不足时把 TP 改小绕过。

## MACA 设备/OOM 错误特征与重选卡

| 日志特征 | 判定 | 动作 |
| --- | --- | --- |
| `RuntimeError: Worker failed with error 'PassManager::run failed'`；`EngineCore` 抛 `RuntimeError` 且伴随 `APIServer` 退出；`APIServer` 日志末尾出现 `sys.exit(main())` | `ADAPTATION_FATAL`（FATAL） | 立即停止轮询，拉取完整 `/tmp/vllm_serve.log` 作证据 |
| `out of memory` / `OOM`；`device error` / `MACA device` | `OOM_OR_DEVICE_ERROR`（NEEDS_AGENT） | 附日志末尾 100 行，暂停等待人工；OOM 或许可通过加大 `--tensor-parallel-size` 解决，不视为永久不可恢复 |
| `Address already in use` / `bind: address already in use` | `SERVE_START_FAILED`（FAIL 可重试） | 重新走端口选择 |
| `[mxkwCreateQueueBlock][Hint]ioctl create queue block timeout` | GPU 被其他进程占用（可恢复） | 清理残留 serve 后回到选卡步骤重选卡重启，不计入 attempts |

- **残留清理（仅限语义说明）**：适用 `SERVE_START_FAILED`/`READINESS_TIMEOUT` 每次重试启动前，以及上述 GPU 被占特征的重选卡重启前；源流程会在**目标容器内**按 `vllm serve` 模式终止本 workflow 的残留进程（`pkill -f` 属强制信号匹配，可能误杀同容器中命令行相似的其他进程，不应直接照抄执行；必须确认该容器专属于本次验证且进程归属明确），确认无残留后再走端口事实→选卡→启动。宿主机上他人或其他工作流的服务进程一律不触碰。
- **双启动防护**：启动前先探测同模型服务是否已就绪，已就绪直接复用返回。
- **证据边界**：这些日志特征是内部文档收录的样例与启发式分类（`doc`），不是完整 vLLM/MACA 日志语法，也没有给出在某个 C5xx 机型上的实测复现记录。

## 双探活、致命日志与裁决

`service-health-check` 面向"服务部署后健康验收"：探 `GET /v1/models` 确认服务对外报告可用模型，并扫描服务日志尾部致命词，裁决健康状况。

- **探活顺序**：先 host 探 `http://127.0.0.1:<port>/v1/models`（timeout 10s）：200 → `ok=True`，其他 HTTP 码记录真实 code，网络异常 `ok=False, code=000`；`extract_model_id` 从 body 的 `data[].id` 取 served 模型名。容器在运行（`docker ps --format {{.Names}}` 可查到）时，再 `docker exec` 进容器用 `python3 -c` 探 `HEALTH_PORT` 的 `/v1/models`，`ok = returncode==0 and http_code=="200"`。
- **致命日志扫描**：`FATAL_LOG_TERMS` 小写匹配 8 词：
  `traceback`、`no module named`、`hfvalidationerror`、`can't load the configuration`、`unrecognized arguments`、`address already in use`、`out of memory`、`runtimeerror`；命中返回 `fatal_log:<term>`。
- **裁决优先级**（`decide_status` 纯函数）：

  | 条件 | status / reason | 退出码 |
  | --- | --- | --- |
  | `host_ok and served_model_name` | `SUCCESS / host_v1_models_ok` | 0 |
  | `container_ok and served_model_name` | `NEEDS_AGENT / container_ok_but_host_unreachable` | 10 |
  | `fatal_reason` 非空 | `FAILED / fatal_log:<term>` | 11 |
  | 其他 | `FAILED / <host_error 或 container_error 或 v1_models_not_ready>` | 12 |

- **语义要点**：host 通过即 `SUCCESS`，即使容器未运行（host 直连进程或端口映射已就绪）；`container_ok_but_host_unreachable` 是 host 侧网关/转发/端口映射问题而非服务损坏，归 `NEEDS_AGENT`；隐藏崩溃的致命日志比通用探活失败更明确，`rc11` 优先于 `rc12`；缺 `PORT` 且容器 env 无法解析 → `MISSING_PORT`（SystemExit 1）。证据快照只写远端 `REMOTE_WORK_DIR/logs/`（`d-step10-health-check.result.json`、host/container body 快照、`d-step10-service-tail.log`），不外传服务日志全文。
- **来源冲突与镜像事实**：代码 `tail_service_log` 执行 `docker exec <container> bash -lc "tail -120 <log_path>"`，即**日志末尾 120 行**；参考文档写“日志前 120 行”，与代码冲突，**以代码 tail -120 为准**。未设置 `SERVICE_LOG` 时默认 `/external/ai/infer_logs/<container_name>.log`，这是镜像环境事实，目标环境需复核。`GET /v1/models`、`/health`、日志 grep 是不同 skill 的探针口径，应按引擎与目的区分（通用探针表见 `inference/shared/guides/serving-readiness-and-health`）。

**反例**：仅容器内可达就判 `SUCCESS`（应是 `NEEDS_AGENT`）；日志出现 `address already in use` 仍报成功；把参考文档“前 120 行”当作代码行为。

## 超时、轮询与进程组停止

- **vLLM 就绪判定**（`vllm-test-serve` 语义）：
  - 就绪判据双条件：`curl -s http://localhost:<API_PORT>/v1/models` HTTP 200 **且** `grep -F "<model_path>"` 有匹配；其他情况继续轮询。
  - 轮询节奏：首轮立即执行不预 sleep；前 4 轮（`FAST_ROUNDS=4`）固定 15s；此后按日志内容决定：权重加载进度（`Loading weights`、`%`、`it/s`）60s；初始化词（`Initializing`、`Starting`、`Building`、`Compiling`）30s；日志变化但无可识别进度词 45s；日志无变化 60s。允许 15–120s 调整，原则是日志越活跃等待越长再探。
  - 日志活跃性：每轮 `docker exec <container> tail -n 100 /tmp/vllm_serve.log` 计算哈希；变化则静止秒数归零，不变则累加本轮 sleep。
  - **超时契约**：日志连续静止累计 300s（`STALE_TIMEOUT=300`）且 API 未就绪 → `READINESS_TIMEOUT`（FAIL 可重试）；墙上时钟上限 2h（`timeout_ms: 7200000`，对应编排 10min–2h 预期），静止 300s 会先触发。
- **SGLang 停止语义**：上游 `stop_server` 对 server 进程组 `SIGTERM` → 等 30s → `SIGKILL`（`os.killpg`）；因为 `launch_server` 派生 scheduler/tokenizer 等子进程，杀单 pid 有孤儿风险。规划器的 shell 等价物是 `nohup setsid ... & echo $! > pid`（`$!` 即 session leader pid/pgid）与 `kill -TERM -- -$pid` → 轮询 → `kill -KILL -- -$pid` → `rm pid`；默认端口改为 30000，默认 `python_bin` `/opt/conda/bin/python3`；`/health` 2s 间隔轮询至 timeout。planner-only 只生成命令，不执行进程。
- **model-serve-verify 闭环**：启动后要求 `ALIVE` 且无 `FATAL`（如 container 模式容器内无法写日志 → FAIL）；每 60s `check`：`health: READY` 进冒烟、`TRACEBACK_FOUND` / `DEAD` → FAIL、`ALIVE`+`NOT_READY` 继续，超过 **1800s**（30min）→ FAIL；冒烟 `POST /v1/completions {"prompt":"hello","max_tokens":8}` 返回 HTTP 200 且响应含 `choices` → `INFER_OK`（不校验生成文本内容）；清理输出 `CLEANUP_OK`/`CLEANUP_FAIL` 单独记入 `cleanup_status`，失败不得被推理成功掩盖。
- **profiling-serve**：容器内 curl `/health` 200 即就绪（无 curl 退 python urllib）；实际占卡 `TP×PP×DP`，EP 不额外占卡。

**反例**：日志持续 `Loading weights` 时因 300s 总时长未到却主动放弃；用单 pid 停止 SGLang 留下 scheduler 子进程；探活只验 HTTP 200 不验响应含目标模型；把 `CLEANUP_FAIL` 掩盖为成功。

## SGLang-MetaX 量化测试 serve 约束（W8A8/TP/解释器/flag 终验）

本节来自 `sglang-serve.md` 的 t-step3 量化测试流程；它只验证 W8A8 量化产物能启动并 ready，不调用 `/v1/chat/completions`、不判断回答内容（固定问答属于 t-step4）。端口/poller/300s/1800s/OOM/API_PORT 细节见 [启动规划与配置绑定](../../../inference/shared/guides/service-config-binding-and-launch-contract.md)。

- **W8A8 参数硬闸**：`RUNTIME_PARAMETERS` 必须包含 `--quantization w8a8_int8`，以及 `--tp-size <N>` 或 `--tp <N>`；解析出的 TP 记作 `RUNTIME_TP_SIZE`。优先 `--tp-size`，因为部分 SGLang MACA 镜像不接受 `--tp`。若用户只提供 `TENSOR_PARALLEL_SIZE=<N>`，返回 `NEEDS_USER` 并提示追加缺失片段（如 `--quantization w8a8_int8 --tp-size <N> --trust-remote-code`），已有其他 SGLang 参数只追加缺失项、不覆盖。
- **TP 不是单调调参**：TP 过小可能单卡显存不足，TP 过大可能放大启动期 CPU/容器内存峰值（例如 `tp=2` 单卡显存不足、`tp=8` 因多 rank 同时加载/编译触发 SIGKILL）。未获用户显式授权，不得自行改写 `RUNTIME_PARAMETERS`；返回 `NEEDS_AGENT`/`NEEDS_USER` 并给出候选，由用户决定。
- **日志与探针边界**：失败归因前先用 `tstep3_diagnose_log.py` 分类，不能把 `torch.cuda` 字样直接解释为 MACA/W8A8 不兼容；不默认使用 `curl`，`health_probe.py` 只负责 readiness，PID、exitcode、日志阶段和超时统一由 `tstep3_poll.py` 判断。
- **解释器与依赖**：先 `docker exec <container> which python`；失败回退检查 `/opt/conda/bin/python`，存在则记 `PY_BIN=/opt/conda/bin/python`，否则 `FATAL`。不要在容器内 `pip install sglang`；`import sglang` 失败返回 `FATAL` 并先检查镜像或 Python 路径。
- **flag 终验**：把 `check_serve_flags.py` 传入目标容器后，对 `RUNTIME_PARAMETERS` 执行终验（`--params`）；退出码 0 且 `unknown=[]` 才继续；非 0 返回 `NEEDS_USER` 并展示 unknown flags。若 unknown 仅包含 `--tp` 且当前没有 `--tp-size`，优先建议改为 `--tp-size <N>` 后续跑；若使用 base64 传输 helper，必须校验字节数与本地一致（推荐用受控文件传输）。
- **设备可见性**：t-step3 启动命令同时导出 `CUDA_VISIBLE_DEVICES=<GPU_IDS>` 与 `MACA_VISIBLE_DEVICES=<GPU_IDS>`，该命令是源流程形状，执行前须核对容器/选卡归属，不应在多租户环境直接照抄。
- **平台边界**：上述规则面向 MACA 上的 SGLang-MetaX 量化测试容器；`c500/c550/c600u` 是栈可移植分类，源文未提供逐 SKU 实测或兼容性保证。

## 配置绑定摘要与证据边界

- **ServiceSpec 与 config_digest**：`foreground` 计划取得 `normalized_configuration` 后，用 `engine`、`model_identity`、`endpoint`、`served_model_id`、`configuration` 五个字段构造 ServiceSpec；`config_digest` 是这五项规范 JSON 对象的 SHA-256（不含 `config_digest` 自身）。执行文档写 `configuration` 精确包含 `host/port/tensor_parallel_size/model_path/extra_args/executable`，但实际 `model-service-ready/scripts/run.py` 只检查这六键存在（`all(k in config ...)`）、允许额外键；不要依赖“精确六键”推断，绑定仍以 `config_digest` 与重建 argv 比对为准。量化、DP/PP 等版本参数放入核对过的 `extra_args` 并保留完整顺序。没有提供配置证据时 `config_digest=null`，不能凭空补一个摘要交给就绪检查。该绑定证明参数一致，不证明目标引擎实际版本或服务已经启动。
- **就绪与配置的差别**：`/v1/models` 只证明模型列表；配置一致还需要 JobHandle、配置摘要、PID 起始时间与监听端口归属（与 `service-config-binding-and-launch-contract` 的端口归属证明衔接）。当前监听端口证据只检查记录的主 PID，子进程持有端口时可能保守拒绝；此限制尚待目标版本真实进程树验证，不应标记为完整服务集成通过。
- **端点口径不统一是事实**：`/v1/models`（含 `model_path`/模型名匹配）、`/health`（SGLang/profiling）、日志 grep（`Traceback`）在不同 skill 中按引擎与目的分工，不应抽象成一条统一规则；通用部分见 `inference/shared/guides/serving-readiness-and-health`。
- **证据边界**：本卡来源为本地只读工作区 `metax_agent4kernel_all-master` 的内部 workflow 文档与脚本；`sources/evidence/agent4kernel-serve/manifest.tsv` 只记录相对路径、原字节 SHA-256 与行数；同目录 README 仅为辅助清单说明，不作为技术依据。`/opt/conda/bin/vllm`、默认日志路径 `/external/ai/infer_logs/<name>.log` 等为镜像/环境经验事实需目标环境复核；不声明在 C500/C550/C600U 上的实测结果、性能或兼容性支持。
- **相关卡片**：需要通用探针端点、双探活裁决或超时协议时跳转到[服务就绪判定与健康检查](../../../inference/shared/guides/serving-readiness-and-health.md)；需要启动计划、`ServiceSpec`/argv 重建或 t-step3 端口/poller/OOM 细节时跳转到[启动规划与配置绑定](../../../inference/shared/guides/service-config-binding-and-launch-contract.md)；需要故障复现、签名、阶段预算与修复验收时跳转到[运行时故障排查](../../../inference/shared/guides/serving-runtime-failure-triage.md)；需要 v0522 通用 SGLang warmup/健康检查/加载器等上游事实时跳转到公开卡[服务与启动（v0522）](../../../inference/sglang/guides/serving.md)。
