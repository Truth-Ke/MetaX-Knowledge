---
type: Guide
title: Serving 运行时故障排查：失败签名、阶段判定、显存趋势与修复验收
description: 面向 SGLang/vLLM 服务启动/推理/OOM/hang 故障的证据化排查流程：冻结镜像/模型/env/参数/workload 后在独立干净容器复现（单次执行，聚合最多三次）；从完整日志提取首个可信主失败（不取最后一行），按规则归一化时间戳/PID/端口/地址/UUID 并区分级联标签（注意 `extract_failure_signature.py` 的 pid/rank/port 归一化只去末位数字，签名可能碰撞或不稳定）；两套阶段枚举（14 阶段/7 阶段）与 watchdog 预算（MODEL_LOAD 1800s、其它 300s，严格大于或 >= 以对应脚本为准）；显存每 10s 采样，≥5 样本、去前 1/3 后单调且净增>1GiB 且>5% 基线才 SUSPECTED_LEAK；前后故障关系 SAME/MOVED_FORWARD/RELATED/DIFFERENT/UNSTABLE；配置修复 A/B/A/B 单变量因果实验 + 独立干净验收与回归 workload；热补丁仅改 candidate site-packages/sglang，FIXED 需目标签名消失+无新 fatal+两组 workload PASS+证据完整。来源为本地内部 workflow 契约清单。
tags:
- task.debugging
- task.validation
- topic.debugging
- topic.model_serving
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: signature-rules
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/signature-rules.md#L3-L9
- key: diagnosis-contract
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/diagnosis-contract.md#L1-L18
- key: memory-policy
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/memory-policy.md#L3-L9
- key: reproduction-contract
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/reproduction-contract.md#L3-L10
- key: extract-signature
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/scripts/extract_failure_signature.py#L11-L50
- key: classify-stage
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/scripts/classify_serve_stage.py#L8-L47
- key: analyze-memory
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/scripts/analyze_memory_samples.py#L7-L28
- key: aggregate-repro
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/scripts/aggregate_reproductions.py#L9-L23
- key: extract2
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-failure-signature-extraction/scripts/extract.py#L7-L50
- key: classify2
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-runtime-stage-classification/scripts/classify.py#L6-L40
- key: change-classify
  role: implementation
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-failure-change-classification/scripts/classify.py#L6-L29
- key: config-fix-contract
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-config-fix-verification/references/contract.md#L5-L23
- key: repair-contract
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-python-hotpatch-repair/references/repair-contract.md#L1-L10
- key: validation-contract
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-python-hotpatch-repair/references/validation-contract.md#L1-L11
- key: manifest-obs
  role: reference
  resource: sources/evidence/agent4kernel-serve/manifest.tsv
  observation: obs-agent4kernel-serve-manifest-20261221
  locator: sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
aliases:
- serving runtime failure triage
- SGLang 运行时故障排查
- 失败签名提取
- 阶段判定 watchdog 1800 300
- 显存趋势 SUSPECTED_LEAK
- 配置修复 A/B/A/B
- 热补丁 FIXED
- hang OOM triage
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: reproduction-signature
  kind: code
  section: 复现合同与主失败签名
  scope:
    platforms: any
  evidence:
  - reproduction-contract
  - signature-rules
  - extract-signature
  - extract2
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/reproduction-contract.md#L3-L10; metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/signature-rules.md#L3-L9; metax_atomic_skills/skills/sglang-runtime-error-diagnosis/scripts/extract_failure_signature.py#L11-L50; metax_atomic_skills/skills/sglang-failure-signature-extraction/scripts/extract.py#L7-L50
  note: 复现合同：原样保存镜像/模型/env/启动参数与可选原始错误，只允许补齐不改变语义的 host/port/model-path；每次复现用独立干净容器，完整日志与元数据写唯一 run 目录；验证容器设备、共享内存、memlock 和必要 JIT 工具后，才能把环境失败归因到 SGLang；同时监控日志增长、进程、端口与设备显存（MetaX 上为 mx-smi）；一次只执行一个 run，不自行重试三次、不改源码、不生成根因结论。签名规则：必须读完整日志选最早使后续观察失效的主失败，不取最后一行；记录异常类型/核心消息/首个框架帧/最深可行动帧/进程角色/rank/exit code/shape,dtype,参数名/底层错误码；归一化时间戳、PID、rank、端口、内存地址、临时路径、request ID、UUID；次级错误标 CASCADE_FAILURE/CLEANUP_NOISE/SECONDARY_RANK_FAILURE/USER_INTERRUPT/WATCHDOG_CONSEQUENCE。extract_failure_signature.py 用异常正则取首个非级联异常（级联模式 connection closed/broken pipe/peer closed/worker exited），取首个 sglang 框架帧，归一化为 stage|exception_type|normalized_message|filename|function；sglang-failure-signature-extraction/extract.py 将 worker died/connection reset/cleanup/broken pipe/cancelled 视为去噪，多个 Traceback 且多个可信失败返回 AMBIGUOUS_FAILURE，无异常时含 Traceback 标 TRUNCATED_EVIDENCE 否则 NO_CREDIBLE_FAILURE，有 sglang 帧 confidence=high 否则 medium。实现限制：extract_failure_signature.py 的 _normalize 对 pid/rank/port 用 lambda 取匹配串最后一个字符切分并拼 <n>，不是替换完整数字：rank=12
    与 rank=13 都变成 rank=1<n>，port=8000 变成 port=8<n>（若末位数字出现在键名中截断更早），不同 rank/端口可能折叠、不同位数又可能分裂；extract.py 的 normalize 处理 pid、/tmp 路径、host:port、地址、时间戳，但不对独立 rank 数字归一化。normalized_signature 只能作粗略归并键，不得当作唯一稳定标识；跨 run 匹配应人工核对原日志或先修正归一化。
- id: stage-budget
  kind: code
  section: 阶段判定与 watchdog 预算
  scope:
    platforms: any
  evidence:
  - signature-rules
  - classify-stage
  - classify2
  - reproduction-contract
  - diagnosis-contract
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/signature-rules.md#L9-L9; metax_atomic_skills/skills/sglang-runtime-error-diagnosis/scripts/classify_serve_stage.py#L8-L47; metax_atomic_skills/skills/sglang-runtime-stage-classification/scripts/classify.py#L6-L40; metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/reproduction-contract.md#L8-L8
  note: 两套阶段枚举并存需按来源区分：signature-rules 14 阶段为 PROCESS_BOOT、IMPORT、ARG_PARSE、MODEL_CONFIG、MODEL_LOAD、DISTRIBUTED_INIT、MEMORY_POOL、KV_CACHE、GRAPH_CAPTURE、WARMUP、SERVER_READY、REQUEST_EXECUTION、MEMORY_GROWTH、UNKNOWN；classify_serve_stage.py 用 STAGE_MARKERS 顺序 SERVER_READY→REQUEST_EXECUTION→WARMUP→GRAPH_CAPTURE→KV_CACHE→MEMORY_POOL→DISTRIBUTED_INIT→MODEL_CONFIG→MODEL_LOAD→ARG_PARSE→IMPORT→PROCESS_BOOT 首个命中，confidence=high，预算 MODEL_LOAD=1800 否则 300，SERVER_READY→READY、进程不在→PROCESS_EXITED、silence_seconds>=budget→DIAGNOSE_HANG、否则 WAIT。runtime-stage-classification/scripts/classify.py 用 REQUEST/ENDPOINT_READY/MODEL_LOAD/STARTUP/PRECHECK 标记，非零 exit_code 且 stage=ENDPOINT_READY 返回 confidence=conflicting、CONFLICTING_EVIDENCE、timed_out=false、预算 300；其他非零归 TERMINATED；timed_out 为 process_alive and silence_seconds > budget（严格大于）；未知阶段报 UNKNOWN_STAGE。复现合同同样约定 MODEL_LOAD 最长允许 1800 秒静默、其它阶段 300 秒。标记均为正则/子串启发式而非完整日志语法。
- id: memory-trend
  kind: code
  section: 显存趋势策略
  scope:
    platforms: any
  evidence:
  - memory-policy
  - analyze-memory
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/memory-policy.md#L3-L9; metax_atomic_skills/skills/sglang-runtime-error-diagnosis/scripts/analyze_memory_samples.py#L7-L28
  note: 推荐每 10 秒采样并保存 timestamp、phase、device、used/total、进程状态和 OOM 证据；明确 OOM 时分类 OOM_OR_GROWTH_FAILURE；有效 used_gib 样本少于 5 → INSUFFICIENT_EVIDENCE；丢弃前 1/3 预热段（warm_index=max(1,len//3)，post=values[warm_index:]），以 post[0] 为基线，仅当 post 单调不减且净增长同时 >1.0 GiB 与 >基线 5% 才分类 SUSPECTED_LEAK，否则 STABLE；输出 sample_count/baseline_gib/peak_gib/end_gib/net_growth_gib/monotonic_after_warmup。该结果只说明显存趋势，不证明具体对象泄漏或根因。
- id: aggregate-change
  kind: code
  section: 聚合与前后故障关系
  scope:
    platforms: any
  evidence:
  - aggregate-repro
  - change-classify
  - diagnosis-contract
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/scripts/aggregate_reproductions.py#L9-L23; metax_atomic_skills/skills/sglang-failure-change-classification/scripts/classify.py#L6-L29; metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/diagnosis-contract.md#L3-L8
  note: 聚合（aggregate_runs）：runs 非空且每项有 status 否则 INVALID_INPUT；统计 FAILED 且带 signature 的签名；若 original_signature 出现在其中 → MATCH_ORIGINAL；否则某签名计数 >=2 → STABLE_NEW_FAILURE（target 为该签名，must_report_signature_mismatch=bool(original_signature)）；否则前三次全 SUCCESS（len>=3）→ NOT_REPRODUCED；否则 len>=3 → UNSTABLE；否则 REPRODUCE_AGAIN。前后关系（change classify）：输入需 signature/stage/stable 且证据不冲突，证据冲突 → CONFLICTING_EVIDENCE；任一侧不稳定 → UNSTABLE（重复复现）；缺签名 → INSUFFICIENT_EVIDENCE；签名与阶段都相同 → SAME（拒绝当前假设）；阶段按 PRECHECK<STARTUP<MODEL_LOAD<ENDPOINT_READY<REQUEST<TERMINATED 前进 → MOVED_FORWARD（分析更后阶段的新失败）；否则签名分段有交集 → RELATED，否则 DIFFERENT（重新诊断）。原始错误未出现时不得直接宣称修复；趋势/聚合不能单独证明根因。
- id: config-fix
  kind: doc
  section: 配置修复因果实验与验收
  scope:
    platforms: any
  evidence:
  - config-fix-contract
  locator: metax_atomic_skills/skills/sglang-config-fix-verification/references/contract.md#L5-L23
  note: 因果实验阶段只允许一个 SGLang 配置变量在 baseline_value/candidate_value 间变化；顺序 A1、B1、A2、B2，每轮新建带唯一 ownership 标记的专用资源；镜像 digest、模型指纹、硬件、原始 workload、超时、非目标参数和环境键必须一致；仅当两次 A 均稳定出现原故障、两次 B 均消除原故障且无环境漂移才返回 CONFIG_CAUSE_CONFIRMED；否则 REJECTED 或 INCONCLUSIVE 且不进入最终验收。最终验收阶段：新建独立干净资源证明无旧服务/旧 candidate/无法归属残留；实际加载配置指纹证明目标变量=candidate_value 且其他冻结条件不变；第一组 workload 覆盖原始故障路径，至少一组 regression workload 用不同但相关的输入（不能只是重复请求）；每组 workload 须同时满足输出正确、服务存活、模型信息一致、无 fatal 日志、未超时；任一失败/证据不完整/实际配置指纹不匹配时 verdict 不得为 ACCEPTED。系统级变量、驱动、daemon、宿主配置与服务器预存资源不在修改授权范围；不自动删除服务器预存资源。
- id: hotpatch
  kind: doc
  section: 热补丁修复与验证结论
  scope:
    platforms: any
  evidence:
  - repair-contract
  - validation-contract
  locator: metax_atomic_skills/skills/sglang-python-hotpatch-repair/references/repair-contract.md#L1-L10; metax_atomic_skills/skills/sglang-python-hotpatch-repair/references/validation-contract.md#L1-L11
  note: 热补丁须前驱诊断为 ROOT_CAUSE_IDENTIFIED 且含目标签名、根因、预期变化与证伪条件，否则 INVALID_DIAGNOSIS；先固干净安装副本并创建 immutable baseline 与唯一可编辑 candidate；一次只改一个可证伪假设的最小 Python 范围，每次尝试前快照、被否定后回滚，禁止叠加不可归因修改；预检 py_compile、import、candidate realpath 与修改范围，再做启动合同；低级错误不构成假设被支持；仅允许把专用容器中 site-packages/sglang 指向 candidate，禁止构建/替换 sglang_kernel，禁止修改二进制、驱动、runtime 与第三方包；使用原始环境与运行参数启动，诊断 workaround 须单独标记、不能支持原始条件下 FIXED；需达到实质性 SGLang 初始化或请求阶段才可下结论；验证结论枚举 SUPPORTED/REJECTED/MOVED_FORWARD/SAME_WITH_NEW_EVIDENCE/SAME_WITHOUT_NEW_EVIDENCE/INCONCLUSIVE；验收记录健康检查、请求总数、失败数、输出 token、服务存活与新增 fatal log，不得用运行时长替代完成条件。只有目标签名消失、无新增 fatal、两组 workload PASS 且证据完整才能返回 FIXED；否则 REJECTED/UNRESOLVED/OUT_OF_SCOPE；cleanup_status 不改变修复结论。
- id: diagnosis-outcomes
  kind: doc
  section: 诊断终态与报告边界
  scope:
    platforms: any
  evidence:
  - diagnosis-contract
  - reproduction-contract
  - manifest-obs
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/diagnosis-contract.md#L10-L18; metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/reproduction-contract.md#L9-L10; sources/evidence/agent4kernel-serve/manifest.tsv#L1-L91
  note: 诊断输出五类：ROOT_CAUSE_IDENTIFIED（根因证据充分，可进入热补丁修复）；CONFIG_CAUSE_CONFIRMED（单变量因果证据充分，无需源码修复）；NOT_REPRODUCED（三次干净运行成功，或三次漂移且如实分类）；UNRESOLVED（故障存在但证据不足以确认根因）；OUT_OF_SCOPE（已证明 SGLang Python 调用合同正确，故障位于驱动、二进制或其他范围外组件）。诊断 skill 不创建 candidate、不应用 patch、不修改配置掩盖原始故障；endpoint ready 后调用已有 smoke-test，不在本 skill 重实现接口冒烟；复现 skill 一次只执行一个 run、不自行重试三次、不改源码；服务 ready 后执行 model-info 与调用方指定验证负载，fake transfer 请求必须携带有效 bootstrap 字段。来源为本地只读工作区内部 workflow 契约，所列来源仅收录流程规范/脚本，未包含真实事故案例或硬件观测；阶段标记为启发式且可随版本扩展。
- id: symptoms
  kind: doc
  section: Symptoms（症状）
  scope:
    platforms: any
  evidence:
  - diagnosis-contract
  - signature-rules
  - memory-policy
  - config-fix-contract
  - repair-contract
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/diagnosis-contract.md#L1-L18; metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/signature-rules.md#L3-L9; metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/memory-policy.md#L3-L9
  note: 典型症状入口：启动/加载/推理阶段抛异常或进程退出（走复现+主失败签名+阶段判定）；日志静默无进展（watchdog 预算：MODEL_LOAD 1800s、其它 300s，区分 WAIT/DIAGNOSE_HANG/PROCESS_EXITED）；显存持续增长或 OOM（采样≥5、去前 1/3 单调且净增>1GiB+>5% 才 SUSPECTED_LEAK，趋势不证明根因）；endpoint ready 但非零退出或证据冲突（CONFLICTING_EVIDENCE）；配置怀疑（单变量 A/B/A/B）；Python 源码怀疑（仅在前驱 ROOT_CAUSE_IDENTIFIED 后才可热补丁）。以上为内部契约归纳，不替代真实日志取证。
- id: steps
  kind: doc
  section: Steps（步骤）
  scope:
    platforms: any
  evidence:
  - diagnosis-contract
  - reproduction-contract
  - repair-contract
  - config-fix-contract
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/diagnosis-contract.md#L3-L8; metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/reproduction-contract.md#L3-L10; metax_atomic_skills/skills/sglang-python-hotpatch-repair/references/repair-contract.md#L1-L10; metax_atomic_skills/skills/sglang-config-fix-verification/references/contract.md#L5-L23
  note: 1) 冻结镜像/模型/环境/启动参数与原始错误，按复现合同在独立干净容器运行一次复现并保留完整日志/元数据；2) 读完整日志提取首个可信主失败，按规则尝试归一化动态字段、区分级联标签（注意 extract_failure_signature.py 的 rank/端口归一化缺陷，签名只作粗略线索）；3) 按阶段标记与 watchdog 预算判断等待/超时/进程退出/证据冲突；4) 用 aggregate_reproductions.py 聚合必要重复运行（MATCH_ORIGINAL/STABLE_NEW_FAILURE/NOT_REPRODUCED/UNSTABLE/REPRODUCE_AGAIN）；5) 需要显存证据时按 10s 采样并按显存策略分类；6) 读 SGLang Python 源码/调用链/环境形成单一可证伪假设，记录预期变化与证伪条件；7) 按病因分流：配置变量→A/B/A/B 因果实验与独立验收；Python 源码→ROOT_CAUSE_IDENTIFIED 后进入热补丁 repair/validation 合同；范围外→OUT_OF_SCOPE；8) endpoint ready 后调用已有 smoke-test 做模型信息与指定验证负载。
- id: exit-criteria
  kind: doc
  section: Exit criteria（退出判据）
  scope:
    platforms: any
  evidence:
  - diagnosis-contract
  - config-fix-contract
  - validation-contract
  locator: metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/diagnosis-contract.md#L10-L16; metax_atomic_skills/skills/sglang-config-fix-verification/references/contract.md#L7-L17; metax_atomic_skills/skills/sglang-python-hotpatch-repair/references/validation-contract.md#L5-L11
  note: 诊断级退出：ROOT_CAUSE_IDENTIFIED / CONFIG_CAUSE_CONFIRMED / NOT_REPRODUCED / UNRESOLVED / OUT_OF_SCOPE。配置修复退出：仅两次 A 稳定复现+两次 B 稳定消除+无漂移 → CONFIG_CAUSE_CONFIRMED；最终验收需独立干净资源、配置指纹匹配目标变量、第一组 workload 覆盖原故障路径、至少一组回归 workload、每组输出正确/服务存活/模型信息一致/无 fatal/未超时，否则 verdict 不得为 ACCEPTED。热补丁退出：目标签名消失、无新增 fatal、两组 workload PASS 且证据完整 → FIXED；否则 REJECTED/UNRESOLVED/OUT_OF_SCOPE；验证一轮结论可为 SUPPORTED/REJECTED/MOVED_FORWARD/SAME_WITH_NEW_EVIDENCE/SAME_WITHOUT_NEW_EVIDENCE/INCONCLUSIVE；不得用运行时长替代完成条件。
- id: rollback
  kind: doc
  section: Rollback（回滚与清理）
  scope:
    platforms: any
  evidence:
  - repair-contract
  - reproduction-contract
  - config-fix-contract
  locator: metax_atomic_skills/skills/sglang-python-hotpatch-repair/references/repair-contract.md#L3-L5; metax_atomic_skills/skills/sglang-runtime-error-diagnosis/references/reproduction-contract.md#L5-L10; metax_atomic_skills/skills/sglang-config-fix-verification/references/contract.md#L19-L23
  note: 热补丁每次尝试前快照，假设被否定后回滚到 immutable baseline，禁止叠加不可归因修改；candidate 之外不触碰系统级变量、驱动、daemon、宿主配置与第三方包；复现/实验/验收资源使用 run_id 与 ownership 标记隔离，清理归还独立清理能力；不自动删除服务器预存资源；诊断/复现 skill 不改源码、不应用 patch。清理状态（cleanup_status）不改变技术结论（FIXED/ACCEPTED 等）。
---
## 结论速览

- **先保现场，再归因**：冻结镜像/模型/环境/启动参数，用独立干净容器一次只跑一个 run；读完整日志取最早的“主失败”，不取最后一行级联噪声。
- **签名与阶段都有边界**：阶段 marker 与 watchdog 预算（MODEL_LOAD 1800s、其它 300s）是启发式；`extract_failure_signature.py` 的 rank/端口归一化有末位数字缺陷，签名只可作粗略线索，不能当作唯一稳定键。
- **修复前先证明因果**：配置问题走 A/B/A/B 单变量实验；Python 源码热补丁必须有 `ROOT_CAUSE_IDENTIFIED` 前驱并只改专用容器 candidate；最终结论用五类诊断终态与两组 workload 证据收口，清理状态不改变技术结论。

## Symptoms（症状）

- **启动/加载/推理异常**：进程抛异常、Traceback、非零退出或 endpoint ready 后退出——进入复现 + 完整日志主失败提取 + 阶段判定流程。
- **日志静默或 hang**：日志长时间无增长且 API 未就绪——用阶段标记与 watchdog 预算判断是 `WAIT`、`DIAGNOSE_HANG` 还是 `PROCESS_EXITED`（`MODEL_LOAD` 1800s，其它阶段 300s）。
- **显存异常**：显存持续上升或 OOM——按显存策略滚动采样分析；趋势只能给出 `SUSPECTED_LEAK`/`STABLE`/`INSUFFICIENT_EVIDENCE`/`OOM_OR_GROWTH_FAILURE`，不能证明具体对象泄漏或根因。
- **证据冲突**：阶段已 `ENDPOINT_READY` 但进程以非零退出，或签名关系与稳定性证据矛盾——标 `CONFLICTING_EVIDENCE`，先解决观测冲突。
- **怀疑配置或源码**：配置变量差异 → A/B/A/B 单变量因果实验；怀疑 SGLang Python 源码 → 必须前驱诊断为 `ROOT_CAUSE_IDENTIFIED` 才能进入热补丁。

## 复现合同与主失败签名

- **复现合同**：
  - 原样保存镜像、模型、环境变量、启动参数与可选原始错误；只允许补齐不改变语义的 `host`/`port`/`model-path`。
  - 每次复现使用独立干净容器，完整日志与元数据写入唯一 run 目录。
  - 验证容器设备、共享内存、memlock 和必要 JIT 工具后，才能把环境失败归因到 SGLang。
  - 同时监控日志增长、进程、端口与设备显存（MetaX 上为 `mx-smi`，见 `metax/maca/guides/maca-serving-readiness-and-health`）；`MODEL_LOAD` 最长允许 **1800 秒**静默，其它阶段 **300 秒**。
  - 服务 ready 后执行 model-info 与调用方指定的验证负载；fake transfer 请求必须携带有效 bootstrap 字段。
  - 本 skill 一次只执行一个 run，不自行重试三次，不修改源码，不生成根因结论。
- **签名规则**：必须读取完整日志，选择**最早使后续观察失效的主失败**，不取最后一行。记录异常类型、核心消息、首个框架帧、最深可行动帧、进程角色、rank、exit code、shape/dtype/参数名及底层错误码；归一化时间戳、PID、rank、端口、内存地址、临时路径、request ID、UUID；次级错误标为 `CASCADE_FAILURE`、`CLEANUP_NOISE`、`SECONDARY_RANK_FAILURE`、`USER_INTERRUPT` 或 `WATCHDOG_CONSEQUENCE`。
- **脚本实现口径**（`extract_failure_signature.py` / `sglang-failure-signature-extraction/extract.py`）：
  - `extract_failure_signature.py`：异常正则 `\b([A-Za-z_][\w.]*(?:Error|Exception)):\s*(.+)$`；级联模式匹配 `connection closed|broken pipe|peer closed|worker exited`，取首个非级联异常；取首个 `sglang` 路径的 `File ... line ... in ...` 作为首个框架帧（脚本中 `deepest_actionable_frame` 暂同首个帧，`process_role=unknown`、`rank=None`）；尝试归一化时间戳、`pid/rank/port`、`0x` 地址、UUID；签名拼为 `stage|exception_type|normalized_message|filename|function`。**缺陷提示**：`_normalize` 中 `pid/rank/port` 的替换 lambda 取匹配串最后一个字符切分后拼 `<n>`，只去掉末位数字而非替换完整数值——`rank=12` 与 `rank=13` 都变成 `rank=1<n>`，`port=8000` 变成 `port=8<n>`（若末位数字也出现在键名中会截断更早字段），因此不同 rank/端口可能折叠、不同位数又可能分裂；签名只能当粗略归并键，不能保证稳定唯一，跨 run 匹配前应核对原日志或先修正归一化。
  - `sglang-failure-signature-extraction/extract.py`（源 key `extract2`）：噪声词 `worker died`、`connection reset`、`cleanup`、`broken pipe`、`cancelled` 从可信失败过滤；`Traceback (most recent call last)` 出现多于 1 次且可信失败多于 1 个 → `AMBIGUOUS_FAILURE`；无异常匹配时含 Traceback 标 `TRUNCATED_EVIDENCE`，否则 `NO_CREDIBLE_FAILURE`；有 sglang 帧 `confidence=high`，否则 `medium`；其 `normalize` 对 `pid`、`/tmp` 路径、`host:port`、地址与时间戳做占位替换，但不对独立 rank 数字归一化，跨脚本签名仍不可直接互比。

**反例**：只取日志最后一行异常（常是 cleanup/broken pipe 级联噪声）；把时间戳/PID/地址计入签名导致同一故障无法匹配；误信 `normalized_signature` 能唯一稳定区分 rank=12/rank=13 或端口；未验证设备/JIT 就把环境问题归因到 SGLang。

## 阶段判定与 watchdog 预算

两套阶段枚举并存，引用时须声明来源：

- **14 阶段枚举**（`signature-rules.md`）：`PROCESS_BOOT`、`IMPORT`、`ARG_PARSE`、`MODEL_CONFIG`、`MODEL_LOAD`、`DISTRIBUTED_INIT`、`MEMORY_POOL`、`KV_CACHE`、`GRAPH_CAPTURE`、`WARMUP`、`SERVER_READY`、`REQUEST_EXECUTION`、`MEMORY_GROWTH`、`UNKNOWN`。
- **`classify_serve_stage.py`**：按 `STAGE_MARKERS` 顺序做首个匹配——`SERVER_READY` → `REQUEST_EXECUTION` → `WARMUP` → `GRAPH_CAPTURE` → `KV_CACHE` → `MEMORY_POOL` → `DISTRIBUTED_INIT` → `MODEL_CONFIG` → `MODEL_LOAD` → `ARG_PARSE` → `IMPORT` → `PROCESS_BOOT`；命中即 `confidence=high`，否则 `UNKNOWN/low`。预算 `MODEL_LOAD=1800s`，其它 300s。决策顺序：`SERVER_READY` → `READY`；进程不在 → `PROCESS_EXITED`；`silence_seconds >= budget` → `DIAGNOSE_HANG`；否则 `WAIT`。
- **`sglang-runtime-stage-classification/scripts/classify.py`**：标记顺序 `REQUEST`（`POST /v1/`、`request received`、`generate request`）→ `ENDPOINT_READY`（`server is ready`、`uvicorn running`、`application startup complete`）→ `MODEL_LOAD` → `STARTUP` → `PRECHECK`（每个阶段内取最靠后的命中）；非零 `exit_code` 且阶段为 `ENDPOINT_READY` → `confidence=conflicting`、`errors=[CONFLICTING_EVIDENCE]`、预算 300、`timed_out=false`；其他非零 `exit_code` 把阶段改写为 `TERMINATED`（`marker=exit_code=N`）；预算 `MODEL_LOAD=1800` 否则 300；`timed_out = bool(process_alive and silence_seconds > budget)`（**严格大于**）；阶段 `UNKNOWN` 记 `UNKNOWN_STAGE`。
- **复现合同预算**：`MODEL_LOAD` 最长允许 1800 秒静默，其它阶段 300 秒。

**反例**：把 `silence_seconds == 300` 按 `>` 脚本判为未超时却在文档写超时（两套脚本 `>=` 与 `>` 语义不同，须按所用脚本/合同判定）；未识别日志阶段时直接判 hang；把 `EndPoint ready` 但非零退出误报为正常 READY。

## 显存趋势策略

- 推荐每 10 秒采样，保存 `timestamp`、`phase`、`device`、`used/total`、进程状态和 OOM 证据。
- **分类**：
  - 明确 OOM → `OOM_OR_GROWTH_FAILURE`；
  - 有效 `used_gib` 样本 `< 5` → `INSUFFICIENT_EVIDENCE`；
  - 丢弃预热前 1/3（`warm_index = max(1, len(values)//3)`，`post = values[warm_index:]`），以 `post[0]` 为基线；
  - `net = post[-1] - baseline`；要求 `post` 单调不减（`all(right >= left)`）**且** `net > 1.0 GiB` **且** `net > baseline * 0.05` → `SUSPECTED_LEAK`；
  - 其它 → `STABLE`。
- 输出含 `sample_count`、`baseline_gib`、`peak_gib`、`end_gib`、`net_growth_gib`、`monotonic_after_warmup`。
- **边界**：该结果只说明趋势，不证明具体对象泄漏、不含根因结论；预算/采样间隔是规范推荐值，需要在目标环境实际采集。

**反例**：只看到一次显存峰值上升就判泄漏；样本不足 5 个仍下 `SUSPECTED_LEAK`；把预热阶段增长算入净增长；把 `STABLE` 当作"没有泄漏"的证明。

## 聚合与前后故障关系

- **`aggregate_reproductions.py::aggregate_runs`**：输入 `runs` 非空且每项含 `status`，否则 `INVALID_INPUT`。取 `status == "FAILED"` 且带 `signature` 的签名列表：
  - `original_signature` 在列表中 → `MATCH_ORIGINAL`；
  - 否则最高频签名计数 `>= 2` → `STABLE_NEW_FAILURE`（`must_report_signature_mismatch = bool(original_signature)`）；
  - 否则 `len(runs) >= 3` 且前三次全 `SUCCESS` → `NOT_REPRODUCED`；
  - 否则 `len(runs) >= 3` → `UNSTABLE`；
  - 否则 → `REPRODUCE_AGAIN`。
  - 原始错误未出现时不得直接宣称修复。
- **`sglang-failure-change-classification/scripts/classify.py`**：输入 `before`/`after` 必须含 `signature`、`stage`、`stable`：
  - `evidence_conflict` → `relation=None`，`CONFLICTING_EVIDENCE`；
  - 任一 `stable=false` → `UNSTABLE`（提示 repeat reproduction）；
  - 签名缺失 → `INSUFFICIENT_EVIDENCE`；
  - 签名与阶段都相同 → `SAME`（拒绝当前假设）；
  - 阶段在 `PRECHECK < STARTUP < MODEL_LOAD < ENDPOINT_READY < REQUEST < TERMINATED` 中 `after` 更靠后 → `MOVED_FORWARD`（分析更后阶段的新失败）；
  - 否则签名按 `|` 分段（除首段外）有交集 → `RELATED`（重新分析相关失败），无交集 → `DIFFERENT`（开始新诊断）。

**反例**：三次复现里只有两次相同新签名就判 `NOT_REPRODUCED`；把阶段前进后的新失败当 `SAME` 继续套旧假设；忽略 `must_report_signature_mismatch` 导致旧根因被错误继承；依赖有缺陷的末位数字归一化把不同 rank/端口误判为同一签名。

## 配置修复因果实验与验收

- **因果实验阶段**：
  1. 只允许一个 SGLang 配置变量在 `baseline_value` 与 `candidate_value` 之间变化；
  2. 顺序 `A1, B1, A2, B2`，每轮使用新建且带唯一 ownership 标记的专用资源；
  3. 镜像 digest、模型指纹、硬件、原始 workload、超时、非目标参数和环境键必须一致；
  4. 仅当两次 A 均稳定出现原故障、两次 B 均消除原故障且无环境漂移 → `CONFIG_CAUSE_CONFIRMED`；
  5. 因果关系未确认 → `REJECTED` 或 `INCONCLUSIVE`，不进入最终验收阶段。
- **最终验收阶段**：
  1. 新建独立干净资源，证明不存在旧服务、旧 candidate 配置和无法归属的同名残留；
  2. 实际加载的配置指纹必须证明目标变量等于 `candidate_value`，其他冻结条件不变；
  3. 第一组 workload 必须覆盖原始故障路径；至少一组 regression workload 使用不同但相关的输入，不能只是重复请求；
  4. 每组 workload 必须同时满足输出正确、服务存活、模型信息一致、无 fatal 日志、未超时；
  5. 任一 workload 失败、证据不完整或实际配置指纹不匹配，总体 `verdict` 不得为 `ACCEPTED`。
- **授权边界**：系统级变量、驱动、daemon、宿主配置和服务器预存资源不属于修改授权范围；实验与验收资源用 `run_id` 和 ownership 标记隔离；不自动删除服务器预存资源，清理交独立清理能力。

**反例**：同时改两个配置参数或用 A/B 只各跑一次就下因果结论；验收时复用原故障服务/旧 candidate 容器；第二组只重复发相同请求代替回归 workload；配置指纹与实际加载参数不一致仍判 ACCEPTED。

## 热补丁修复与验证结论

- **修复合同**：
  1. 前驱诊断必须是 `ROOT_CAUSE_IDENTIFIED` 且包含目标签名、根因、预期变化和证伪条件，否则 `INVALID_DIAGNOSIS`；
  2. 固化干净安装副本，创建 immutable baseline 与唯一可编辑 candidate；
  3. 一次只修改一个可证伪假设涉及的最小 Python 范围；每次尝试前快照，被否定后回滚，禁止叠加不可归因修改；
  4. 完成语法、import、candidate realpath 与修改范围预检，再用原始环境与参数验证；
  5. 最终验收在干净容器和原始条件下运行两组 workload；endpoint ready 后复用已有 smoke-test；
  6. 按报告规则校验证据、递归脱敏并生成中文报告与独立 patch。
- **验证合同**：
  - 一次只验证一个可证伪假设，输入含预期可观察变化与证伪条件；先过 `py_compile`、import、candidate realpath 和启动合同，低级错误不构成假设被支持；
  - 只允许把专用容器的 `site-packages/sglang` 指向 candidate；禁止构建或替换 `sglang_kernel`，禁止修改二进制、驱动、runtime 和第三方包；
  - 使用原始环境与运行参数启动；诊断 workaround 必须单独标记，不能支持原始条件下 `FIXED`；
  - 执行需达到实质性 SGLang 初始化或请求阶段才可形成结论；
  - 单轮验证结论枚举：`SUPPORTED`、`REJECTED`、`MOVED_FORWARD`、`SAME_WITH_NEW_EVIDENCE`、`SAME_WITHOUT_NEW_EVIDENCE`、`INCONCLUSIVE`；
  - 验收必须记录健康检查、请求总数、失败数、输出 token、服务存活与新增 fatal log，不得用运行时长替代完成条件。
- **最终状态**：只有目标签名消失、没有新增 fatal 错误、两组 workload PASS 且证据完整时才能返回 `FIXED`；否则返回 `REJECTED`、`UNRESOLVED` 或 `OUT_OF_SCOPE`；`cleanup_status` 不改变修复结论。

**反例**：没有 `ROOT_CAUSE_IDENTIFIED` 就改源码；一次改多处并叠加修改；用未标记的 workaround 宣布 `FIXED`；只跑一组 workload 或未记录新增 fatal 日志；用服务存活时长替代请求/健康检查证据。

## 诊断终态与报告边界

- **五种诊断输出**：
  - `ROOT_CAUSE_IDENTIFIED`：根因证据充分，可进入热补丁修复；
  - `CONFIG_CAUSE_CONFIRMED`：单变量因果证据充分，无需源码修复；
  - `NOT_REPRODUCED`：三次干净运行成功，或三次漂移且如实分类；
  - `UNRESOLVED`：故障存在但现有证据不足以确认根因；
  - `OUT_OF_SCOPE`：已证明 SGLang Python 调用合同正确，故障位于驱动、二进制或其他范围外组件。
- **报告与行为约束**：诊断 skill 不创建 candidate、不应用 patch、不修改配置来掩盖原始故障；endpoint ready 后调用已有 smoke-test，不在本 skill 内重实现接口冒烟；读取 SGLang Python 源码、调用链和运行环境形成单一可证伪假设，并记录预期变化与证伪条件；需要显存证据时按显存策略分析，趋势不能单独证明对象泄漏或根因。
- **证据边界**：来源为本地只读工作区 `metax_agent4kernel_all-master` 的内部 workflow 契约；所列来源仅收录流程规范/脚本，未包含真实事故案例、真机原始日志或硬件观测；阶段 marker 是正则/子串启发式而非完整 SGLang/vLLM 日志语法，需随版本扩展；本卡保留 Symptoms/Steps/Exit criteria/Rollback 小节。
- **相关卡片**：想先理解可用性/MTTR/KV 重算等更上层的故障恢复概念时跳转到公开卡[故障恢复](../concepts/reliability-capacity/failure-recovery.md)；需要判断服务是否已 ready 还是此阶段日志只是正常等待时跳转到[服务就绪与健康](serving-readiness-and-health.md)；需要先做权重显存与 TP 整除性预检时跳转到[显存与 TP 预检](serving-vram-tp-precheck.md)；MetaX/MACA 的 mx-smi 与 device/OOM 特征见 [MACA 服务就绪与健康检查](../../../metax/maca/guides/maca-serving-readiness-and-health.md)。

## Steps（步骤）

1. 冻结镜像/模型/环境/启动参数与原始错误，按复现合同在独立干净容器运行一次复现并保存完整日志/元数据。
2. 读取完整日志，提取首个可信主失败（不取最后一行），按规则尝试归一化动态字段并区分级联标签；注意当前脚本对 rank/端口的归一化缺陷，签名只作粗略归并线索，不保证稳定唯一。
3. 按阶段标记与 watchdog 预算判定 `WAIT`/`DIAGNOSE_HANG`/`PROCESS_EXITED`/`CONFLICTING_EVIDENCE`（见阶段判定与 watchdog 预算）。
4. 用 `aggregate_reproductions.py` 聚合必要重复运行，区分 `MATCH_ORIGINAL`/`STABLE_NEW_FAILURE`/`NOT_REPRODUCED`/`UNSTABLE`/`REPRODUCE_AGAIN`；需要时用变化分类比较修复前后故障关系。
5. 显存疑似泄漏或 OOM 时按 10s 采样并按显存策略分类；趋势仅作线索。
6. 阅读 SGLang Python 源码、调用链与运行环境，形成单一可证伪假设并写明预期变化/证伪条件。
7. 按病因分流：配置变量 → A/B/A/B 因果实验与独立干净资源验收；Python 源码 → `ROOT_CAUSE_IDENTIFIED` 后进入热补丁 repair/validation 合同；范围外 → `OUT_OF_SCOPE`。
8. endpoint ready 后调用已有 smoke-test 执行 model-info 与指定验证负载。

## Exit criteria（退出判据）

- **诊断**：`ROOT_CAUSE_IDENTIFIED`、`CONFIG_CAUSE_CONFIRMED`、`NOT_REPRODUCED`、`UNRESOLVED` 或 `OUT_OF_SCOPE`（按诊断合同五类之一收口）。
- **配置修复**：因果实验仅两次 A 稳定复现 + 两次 B 稳定消除 + 无环境漂移 → `CONFIG_CAUSE_CONFIRMED`；最终验收需独立干净资源、配置指纹匹配 `candidate_value`、第一组覆盖原故障路径、至少一组回归 workload、每组输出正确/服务存活/模型信息一致/无 fatal/未超时；任一不满足 verdict 不得为 `ACCEPTED`。
- **热补丁**：目标签名消失、无新增 fatal、两组 workload PASS 且证据完整 → `FIXED`；否则 `REJECTED`/`UNRESOLVED`/`OUT_OF_SCOPE`。单轮验证结论为 `SUPPORTED`/`REJECTED`/`MOVED_FORWARD`/`SAME_WITH_NEW_EVIDENCE`/`SAME_WITHOUT_NEW_EVIDENCE`/`INCONCLUSIVE`；验收记录健康检查、请求总数、失败数、输出 token、服务存活与新增 fatal log，不得用运行时长替代。

## Rollback（回滚与清理）

- 热补丁每次尝试前快照，被否定后回滚到 immutable baseline；禁止叠加不可归因修改。
- 仅将专用容器 `site-packages/sglang` 指向 candidate；不触碰系统级变量、驱动、daemon、宿主配置与第三方包。
- 复现、实验、验收资源用 `run_id` 与 ownership 标记隔离；本次创建资源交独立清理能力处理，不自动删除服务器预存资源。
- 诊断/复现 skill 不改源码、不应用 patch；清理状态 `cleanup_status` 不改变技术结论（如 `FIXED`/`ACCEPTED`）。
