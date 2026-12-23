---
type: Guide
title: trace-report kernel filter 与 usecase 拆分：args.name 精确匹配、tools.json 临时替换、per-kernel occurrence 与置信度公式
description: trace-report 单 kernel 采集与多 usecase 拆分机制：CYCLE_TRACE_SAMPLE_MODE A/B/C/D 与 CYCLE_TRACE_KERNEL_NAME/REPEAT/TOOLS_JSON 语义（只临时替换 cycleTrace.kernels；args.name mangled name，TR-COL-016 候选最多 8 个）、AP/PEU/DPC/DPG 范围与采集边界；mcProfiler per-kernel occurrence 发现/归一化（single vs multi occurrence、WORKGROUPS 校验、per-usecase-ref）；split-usecases 匹配与手算 wave/span 比例误差置信度阈值（high ≤0.05/≤0.15，medium OR ≤0.15/≤0.25）、signature 聚合、manifest/generated_reports、usecase 第 9 章质量门与反例。
tags:
- task.optimization
- task.debugging
- task.validation
- topic.tooling
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: options-cycle
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/12-cycle-trace-options.md#L10-L98
- key: collection-scope
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L166-L206
- key: collection-usecase
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L250-L262
- key: metric-scope
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/05-c500-metric-names.md#L18-L61
- key: report-scope
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/07-report-template.md#L59-L104
- key: llm-usecase
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/08-llm-followup-diagnosis.md#L16-L75
- key: usecase-doc
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/13-usecase-split.md#L1-L243
- key: usecase-code-a
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/usecase_split.py#L1-L205
- key: usecase-code-b
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/usecase_split.py#L205-L316
- key: usecase-code-c
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/usecase_split.py#L316-L671
- key: mcprof-kernel-code
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/mcprofiler_artifacts.py#L95-L150
- key: mcprof-normalize-code
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/mcprofiler_artifacts.py#L223-L365
- key: artifacts-scope-code
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/artifacts.py#L30-L82
- key: artifacts-manifest-code
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/artifacts.py#L162-L227
- key: parsers-filter-code
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/parsers.py#L17-L44
- key: parsers-tracer-code
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/parsers.py#L110-L159
- key: collect-kernel-check
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L705-L787
- key: collect-tools-json
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L267-L374
- key: collect-mcprofiler
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/collect_trace_profile.sh#L1428-L1560
- key: report-check-usecase
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/report_check.py#L136-L252
- key: errors-usecase
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/errors.py#L76-L91
- key: errors-col16
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L964-L993
- key: errors-usc
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L1099-L1126
- key: errors-rep7
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L1254-L1264
- key: skill-boundary
  role: reference
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/SKILL.md#L46-L54
- key: pipeline-split-args
  role: implementation
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_profile_pipeline.py#L83-L99
aliases:
- trace-report kernel filter
- trace-report kernel filter 与 usecase 拆分
- split-usecases
- mcprofiler_per_kernel
- TR-COL-016
- per-usecase-ref
platforms:
- c500
claims:
- id: kernel-filter-semantics
  kind: doc
  section: Kernel filter：参数语义与 tools.json
  scope:
    platforms:
    - c500
  evidence:
  - options-cycle
  - collection-scope
  - metric-scope
  - collect-kernel-check
  - collect-tools-json
  - errors-col16
  locator: metax_atomic_skills/skills/trace-report/references/12-cycle-trace-options.md#L26-L59
  note: CYCLE_TRACE_SAMPLE_MODE 对应 cycle-trace-ng --sample-mode：空不传、工具默认 A(all kernels)；A all；B blit kernels only；C custom kernel list 读取 CYCLE_TRACE_TOOLS_JSON 的 cycleTrace.kernels；D DIDT kernel only；B/D 是工具特定类别过滤，为缩小 JSON 不要盲用，优先 C。CYCLE_TRACE_KERNEL_NAME/REPEAT 只用于 C；设置 name 且 sample mode 空时脚本自动用 C。name 写入 cycleTrace.kernels[0].kernelName，必须来自 mcTracer、mcProfiler mtreg_occupancy 下方 name、报告或工具输出；必须是 mcTracer kernel event 的 args.name（mangled/internal），不能填顶层 demangled/display name 或算子简称/run 名/推测名。repeat 写入 kernels[0].repeat；name 已设且 repeat 空时脚本用 -1；repeat<0 不限 repetition，>=0 抽指定 repetition。CYCLE_TRACE_TOOLS_JSON 默认 /opt/maca/etc/tools.json。采集脚本只临时替换 cycleTrace.kernels 数组使其只有目标 kernel（不写入原始列表第二项及以后），cycleTrace 其他字段不重写，正常/失败/INT/TERM 退出从备份恢复，SIGKILL/宿主机崩溃需人工检查。运行 CycleTrace 前 verify_cycle_kernel_name_against_mctracer 校验 args.name：不匹配报 TR-COL-016，若只匹配 display/top-level name 有专门提示，候选最多列前 8 个，超过 8 个提示从 tracer_out.json traceEvents[].args.name 复制完整值；name 正确仍无硬件事件查 repeat 是否选到不存在的 repetition。name
    不匹配时工具仍可能输出 JSON，但只含 wave start/end、metadata 或空 category，MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU 事件为 0，pipeline 按无效 CycleTrace 处理，文件也不一定小。分析阶段从 mcTracer 选同名 args.name kernel event 作 launch/resource 字段来源，mcProfiler 自动用同一 name 执行 --kernelnames/--per-kernel。
- id: ap-peu-dpc-dpg-boundary
  kind: doc
  section: AP / PEU / DPC / DPG 与采集边界
  scope:
    platforms:
    - c500
  evidence:
  - options-cycle
  - metric-scope
  - report-scope
  - collection-scope
  locator: metax_atomic_skills/skills/trace-report/references/12-cycle-trace-options.md#L60-L78
  note: 'CYCLE_TRACE_TARGET_PEU -> --target-peu：PEU bitmap bitfield[3:0]，1=0001b 采 PEU0、3=0011b 采 PEU0/1、7=0111b 采 PEU0/1/2、15=1111b 采 4 条 PEU；工具 0=disable 会破坏标准报告硬件事件，标准 workflow 仅允许 1..15。CYCLE_TRACE_DPG_PAGE_NUM -> --dpg-page-num：DPG buffer 页数，单位 2M，工具默认 32=64M，必须正整数；trace 内容过多时经用户授权可增大。CYCLE_TRACE_TARGET_AP -> --target-ap：决定哪个 AP 的 INST token 被 dump，范围 0..15。CYCLE_TRACE_DPC_ID -> --dpc-id：可写单值或 0,1,2,3 无空格逗号列表，每 id 0..7；所有请求 DPC 的 artifacts/c-trace_output_dpc_*.json 都归档并属必需产物，但 metrics_all/digest/REPORT 只解析列表第一个 primary DPC（如 2,3 归档两个、只分析 2）。采集边界：C500 AP 数量大于小 shape kernel 的 workgroup 数时，workgroup 只落到部分 AP；若 --target-ap 指定的 AP 没有被分配到目标 workgroup，CycleTrace JSON 可能存在但无 MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU 硬件事件；这是采集边界不是可自动修复的参数错误，增大 shape 会增加 workgroup 数但改变被 profile 的 workload，必须由调用方/用户明确决定。设置 kernel name 后：REPORT 0 节须写 Performance scope、CycleTrace target kernel、repeat、sample mode、Scope note，以及 mcProfiler scope 说明；REPORT 质量门 TR-REP-006 要求 metrics_all collection_scope.cycle_trace_kernel_name
    非空且报告含 `Performance scope: CycleTrace single-kernel filter enabled`、`CycleTrace target kernel: `<name>``、`Scope note:`。切换 kernel name 会改变采集 scope：同 run 旧的命令级 CycleTrace/mcProfiler/pipeline 输出/report 默认不可复用，仅 mcTracer tracer_out.json 可作候选 kernel/launch 证据复用。'
- id: mcprofiler-per-kernel-occurrences
  kind: code
  section: mcProfiler per-kernel occurrence 归一化（代码行为）
  scope:
    platforms:
    - c500
  evidence:
  - mcprof-kernel-code
  - mcprof-normalize-code
  - collect-mcprofiler
  - artifacts-manifest-code
  - metric-scope
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/mcprofiler_artifacts.py#L223-L296
  note: 设置 CYCLE_TRACE_KERNEL_NAME 后采集脚本给 mcProfiler 加 `--kernelnames <name> --per-kernel`（同时清代理环境、NO_PROXY=*，端口 PROFILER_PORT）。normalize_per_kernel_output(source_dir, run_dir, kernel_name, require_mcprofiler)：先清旧 run_dir/mcprofiler_per_kernel 与旧标准 mcprofiler_report_* 及 *.png*；discover_per_kernel_occurrences 只按文件名后缀 `<prefix><kernel_name>_dumped_result.json`、`<kernel_name>.txt.json`、`<kernel_name>.txt.csv`、`<kernel_name>.txt` 分组（prefix 是内核名之前的前缀/序号），按 occurrence_index+prefix 排序并赋 occurrence_000、occurrence_001…；从 dumped JSON 取 WORKGROUPS/WAVES/Total Instructions/Total Cycles 标量，从 txt.csv/txt.json 找 linked PNG。状态：无 occurrence→missing；任一批 occurrence 缺 dumped JSON 或 txt JSON→incomplete；仅一个且完整→single-occurrence，把该 occurrence 的标准文件复制为 run_dir/mcprofiler_report_dumped.json、mcprofiler_report.txt.json 等（per_kernel 目录只留审计 manifest/引用），并删除该源目录 profiler_out；多个完整→multi-occurrence，每个 occurrence 完整文件与 PNG 归档到 run_dir/mcprofiler_per_kernel/occurrence_XXX/；require_mcprofiler=true 时 missing/incomplete 抛 RuntimeError（采集侧
    TR-COL-011），false 时只 warning + N/A。match_occurrences_to_launches：无 occurrence→unavailable/low；occurrence 数与 mcTracer target launch 数不等→ambiguous/low；逐个按顺序配对并要求 dumped WORKGROUPS 与 launch grid 乘积相等（两者均非零却不相等→ambiguous/low，并报 occurrence id、profiler WORKGROUPS、launch id、grid_product）；相等且非零→该对 confidence=high，否则 medium；全部 high→整体 high 否则 medium，status=matched。artifacts.py 按 per-kernel manifest 推导 mcprofiler_scope：single-occurrence→per-kernel，multi-occurrence→per-kernel-multiple-occurrences，否则 command-level；多 occurrence 时 REQUIRE_MCPROFILER=true 且 per_kernel_complete 为假（status!=multi-occurrence、count<=1 或 complete_count!=occurrence_count）则往 invalid_required 写入 "mcprofiler_per_kernel manifest is incomplete for multi-occurrence profiler scope"。
- id: usecase-split-matching
  kind: doc
  section: Usecase 拆分：触发、匹配与置信度
  scope:
    platforms:
    - c500
  evidence:
  - usecase-doc
  - usecase-code-a
  - usecase-code-b
  - usecase-code-c
  - collection-usecase
  - llm-usecase
  - report-check-usecase
  - errors-usc
  - errors-rep7
  - skill-boundary
  - pipeline-split-args
  locator: metax_atomic_skills/skills/trace-report/references/13-usecase-split.md#L56-L140
  note: '触发：主报告 mcProfiler scope=per-kernel-multiple-occurrences 且目标 kernel 名非空时 collect-run 自动执行 split-usecases，写 <run-dir>/usecases/manifest_<tag>.json；agent 默认读最新 manifest 与 generated_reports，不主动重跑；手工入口用于离线 run 后处理、复查 manifest、调低 --min-confidence、排查匹配问题。CLI 参数（trace_profile_pipeline.py）：--run-dir 与 --tag 必填；--artifact-dir 默认 <run-dir>/artifacts；--cycle-dpc-id 默认环境 CYCLE_TRACE_DPC_ID 或 0；--require-mcprofiler true|false 默认 false；--skip-mcprofiler true|false 默认环境 SKIP_MCPROFILER 或 false（true 时 usecase mcprofiler_scope=skipped）；--min-confidence high|medium|low 默认 medium（非法报 TR-USC-002）；--write-ambiguous 默认 false，当前只在已形成可聚合 usecase 时继续写派生 artifacts/report，无 matches 或数量不匹配仍只写 manifest；--cycle-kernel-name 可选精确过滤（默认环境 CYCLE_TRACE_KERNEL_NAME 或空），sample-mode C 时须传同一 args.name，脚本不做短名/子串/相似匹配；--heuristic-bound-mode coarse|detailed 默认 coarse。匹配：extract_tracer_launches 只收 ph=X、args 含 grid/block/mem、args.name 非空且（若给过滤）完全相等的 launch；signature = kernel_name|grid=xXyXz|block=xXyXz|regs=…|smem=…|dsmem=…；CycleTrace
    按 timestamp 先大空洞粗分段，只有 1 粗段但期望多 launch 时再按事件内部最大空洞细化，过滤掉 hardware_event_count=0 段；launch 数与 segment 数不等→ambiguous/low + 原因，默认仅写 manifest；数量相等则按顺序配对，wave_error = _ratio_error(launch grid 乘积列表, Wave start 数列表)，span_error = _ratio_error(launch dur 列表, segment span 列表)，_ratio_error 定义为两组各自归一化后最大绝对差（列表长度不等/空/总和<=0 返回 1.0）；阈值：wave_error<=0.05 且 span_error<=0.15→high；否则 wave_error<=0.15 或 span_error<=0.25→medium；否则 low；confidence 低于 min_confidence 时 status=ambiguous（仅写 manifest）；literal matches 才生成报告。相同 signature 的多次 launch/segment 聚合为一个 usecase（launch_count、duration_sum/mean、span_sum/mean、category_counts/pcts、confidence 取组内最低），不同 signature 拆不同 usecase。示例（示意、非实测）：两次 launch grid 乘积 128/64、Wave start 120/68，和 192 vs 188，误差 max(|0.6667-0.6383|, |0.3333-0.3617|)=0.0284<=0.05；dur 100/40 vs span 96/44（和 140），误差 0.0286<=0.15 → high。若 wave 误差 0.10（<=0.15）而 span 误差 0.40（>0.25），仍是 medium（OR 条件）。mcProfiler occurrence 接入：读取 artifacts/mcprofiler_per_kernel/occurrence_*，要求 occurrence 数与 mcTracer 目标 launch
    数一致，按顺序候选并以 WORKGROUPS 与 grid 乘积校验；校验通过后每个 usecase 若只对应一个 occurrence，设置 mcprofiler_scope=per-usecase-ref，并在 usecase collection_manifest.json 写 mcprofiler_reference 指向父级 occurrence 的 mcprofiler_report_dumped.json/txt.json/txt/csv 与 PNG（不复制到 usecase 目录）；未匹配单 occurrence 时不复制父级命令级 mcprofiler_report_*，profiler 指标必须不可用或写 scope 边界。可信度：完全可信需 match_result.status=matched + confidence 达阈值 + launch/segment 数一致 + 无未匹配 + signature 区分用例 + 两个比例误差在阈值内 + 派生 manifest invalid_required 为空 + 基础 check-report 通过 + profiler 仅 per-usecase-ref 可作强证据。不完全可信场景：ambiguous/低于期望；数量不一致；同 name 下同 signature 实际 shape/语义不同（被聚合无法区分）；时间段重叠/长尾/分段不稳/误差偏大；sample-mode C 未传 --cycle-kernel-name 使候选混入未采 kernel；profiler 为命令级却用于强结论；mcprofiler_match_result 非 matched 或某 usecase match ambiguous；同 signature 聚合多个 occurrence 时 profiler 不能合并，只能写边界或单算子单用例重采。输出 <run-dir>/usecases/manifest_<tag>.json、index_<tag>.md、usecase_XXX/{artifacts/{tracer_out.json,c-trace_output_dpc_<primary>.json,collection_manifest.json},analysis/metrics_all_*.json/metrics_key_*.json/digest_*.md,REPORT_*.md}；派生
    tracer/cycle JSON 是过滤后的派生输入，须保留；usecase_XXX 与 occurrence_XXX 都是 0-based 但不同概念，映射以 manifest/index/report 的 Usecase mapping 为准；是否生成有效派生报告以最新 manifest generated_reports 为准，旧 usecase_* 目录不代表本次输出。Usecase LLM 诊断：split 不写第 9 章；最终交付依据 usecase 报告时，finalize-run 需 --diagnosis-file 父级 scope 诊断（只写 run-level scope/audit 与指向 usecase 报告）+ --diagnosis-dir 下 usecase_000.md 等；每个 generated usecase 第 9 章必须引用自身 ## 4. Diagnosis 中至少一个 HIGH/MEDIUM 诊断标题，否则 TR-REP-007；append-usecase-diagnosis 仅兼容调试，不处理父报告。指标边界：launch./cycle. 来自派生过滤文件；profiler. 只有 per-usecase-ref 对齐；per-kernel-unmatched 或 per-usecase-multiple-occurrences 可做 CycleTrace/mcTracer 排查但 profiler 非强证据；父级 source_latency_<tag>.* 是 aggregate，启用 source-latency 且生成 usecase reports 时 collect-run 在拆分后逐个运行 usecase source-latency 并刷新报告（输出 usecase_XXX/analysis/），任一失败 collect-run 非零；TR-USC-001 缺输入目录或 tracer_out.json+primary CycleTrace。'
- id: filter-edge-and-failures
  kind: doc
  section: 反例与停止条件
  scope:
    platforms:
    - c500
  evidence:
  - collection-scope
  - collection-usecase
  - metric-scope
  - options-cycle
  - usecase-doc
  - usecase-code-b
  - mcprof-normalize-code
  - collect-kernel-check
  - report-check-usecase
  - parsers-tracer-code
  locator: metax_atomic_skills/skills/trace-report/references/13-usecase-split.md#L94-L141
  note: 失败/反例清单：(1) 填顶层 display name 或短名：TR-COL-016 直接失败或 hardware events=0；用 traceEvents[].args.name 完整 mangled/internal 值，候选 >8 时回原 JSON 复制。(2) 用 sample mode B/D 缩 JSON：可能采不到目标 kernel；应优先 C + 精确 name + repeat。(3) --target-ap 落到未被分配的 AP 或 workgroup<AP 数：JSON 存在但无硬件事件；不要改 workload shape/AP 猜修，按采集边界报告或经用户同意重设计，small-workgroup recovery 只重复 trace-only 命令，聚合 instruction/span 不是单次 latency。(4) 多 DPC：只归档不止一个但只分析第一个；期望全 DPC 指标时不要误读 primary。(5) sample-mode C 只采一个 kernel，但手工 split 未传同一 --cycle-kernel-name：mcTracer 候选混入未采 kernel，数量/顺序失配；传同一精确 name。(6) 同 kernel name 同 signature 多次运行被聚合：无法区分实际不同输入 shape/语义，只能写“同 signature 聚合”边界或单用例重采。(7) launch 数≠segment 数或没有 hardware segment：match_result=ambiguous，只写 manifest；--write-ambiguous 也不能在没有 matches 时强行生成报告。(8) mcProfiler occurrence 缺文件→incomplete；REQUIRE_MCPROFILER=true 硬失败，false 只 N/A；occurrence 数≠launch 数或 WORKGROUPS≠grid 乘积→ambiguous，派生报告不能把 profiler 当强证据；同 signature 配多个 occurrence 不会自动合成，只能单算子单用例重采。(9) 父级命令级 mcprofiler_report_* 不得当单 usecase 数据；只有 collection_manifest.mcprofiler_reference
    指向的 per-usecase-ref occurrence 文件可作完全对齐 profiler 数据。(10) 父级 aggregate source_latency 不得当单 usecase 源码热点；需要有 usecase_XXX/analysis/source_latency_*，缺失写边界。(11) 主报告仍是 run-level scope/audit artifact，不能替代 generated usecase 报告给最终优化决策；缺 usecase 第 9 章或未引用自身 HIGH/MEDIUM 诊断返回 TR-REP-007，按 finalize-run 补诊断而不是重采。(12) kernel filter 启用但 metrics_all cycle_trace_kernel_name 空或 REPORT 缺 Performance scope/target kernel/Scope note 标记→TR-REP-006。
gaps: []
---
## 直接结论

- 单 kernel 采集关键在 `args.name`（mangled/internal）精确匹配、sample mode C 与只临时替换 `cycleTrace.kernels` 的 tools.json；无硬件事件时先区分 name 不匹配、AP 未覆盖 workgroup 与 mcProfiler occurrence 边界。
- 拆分置信度由 launch/segment 数量与归一化 wave/span 比例误差决定（high ≤0.05/≤0.15；medium 为 ≤0.15 或 ≤0.25）；父报告是 scope/audit，单 usecase 决策看 `generated_reports`，profiler 只在 `per-usecase-ref` 时可作强证据。
- 需要看具体错误码或手工拆分的 CLI 参数时跳转 [trace-report-troubleshooting](../../../kernel/shared/runbooks/trace-report-troubleshooting.md)；需要查 source-latency 逐用例归因时看 [trace-report-source-latency-attribution](trace-report-source-latency-attribution.md)。

## Kernel filter：参数语义与 tools.json

标准采集统一经 `trace_report_env.py collect-run`，不直接调用 `cycle-trace-ng`。`CYCLE_TRACE_SAMPLE_MODE` 对应 `--sample-mode`：

| 值 | 工具含义 | 使用建议 |
|---|---|---|
| 空 | 不传 `--sample-mode`，工具默认 `A` | 标准全量诊断默认 |
| `A` | all kernels，采集所有 kernel | 与空值等价；需要显式固定时用 |
| `B` | blit kernels only | 仅用户明确要 blit 类别过滤时用；可能采不到目标 kernel |
| `C` | custom kernel list，读取 `CYCLE_TRACE_TOOLS_JSON` 的 `cycleTrace.kernels` | JSON 过大或只需目标 kernel 时优先用 |
| `D` | DIDT kernel only | 仅用户明确要 DIDT 类别过滤时用 |

**Kernel filter 三参数**（只用于 sample mode `C`；设置 `CYCLE_TRACE_KERNEL_NAME` 且 mode 为空时脚本自动用 `C`）：

| 配置 | 写入位置/默认 | 约束 |
|---|---|---|
| `CYCLE_TRACE_KERNEL_NAME` | `cycleTrace.kernels[0].kernelName` | 必须是真实 kernel 名（mcTracer、mcProfiler `mtreg_occupancy` 下方 name、报告或工具输出）；必须是 mcTracer kernel event 的 **`args.name`（mangled/internal）**，不能是同一 event 顶层 `name`（demangled/display）或算子简称、run 目录名、手写推测名 |
| `CYCLE_TRACE_KERNEL_REPEAT` | `cycleTrace.kernels[0].repeat`；name 已设且为空时脚本用 `-1` | `<0` 不限 repetition；`>=0` 抽指定 repetition |
| `CYCLE_TRACE_TOOLS_JSON` | 目标环境 tools.json，默认 `/opt/maca/etc/tools.json` | 目标环境全局配置，必须可按备份恢复 |

**tools.json 替换与恢复**：采集脚本只临时替换 `cycleTrace.kernels` 数组，使本次 sample-mode C 采集期间列表中只有目标 kernel（不会把原始列表第二个及以后 entry 带进本次采集，其他 `cycleTrace` 字段不重写）；正常退出、失败退出、INT/TERM 时从备份恢复。**SIGKILL 或宿主机崩溃不会恢复，需人工检查**。备份/更新/校验失败报 TR-COL-004。

**运行前校验（TR-COL-016）**：`verify_cycle_kernel_name_against_mctracer` 在运行 CycleTrace 前读 `$run_dir/tracer_out.json`（缺失回退 `artifacts/tracer_out.json`），从 ph=X 且 args 含 grid/block/mem 的事件收集 `(args.name, 顶层 name)` 对；请求值必须精确等于某个 `args.name`：

- 只匹配到 display/top-level name 时额外提示 `current value matches mcTracer display name/top-level name only; use args.name for cycleTrace.kernels[].kernelName`。
- 不匹配时打印 `candidate mcTracer args.name values:`，**最多列前 8 个**（每行 `- <args.name> # display name: <display>`）；候选超过 8 个提示去 `tracer_out.json traceEvents[].args.name` 复制完整精确值。
- 名称正确但仍无硬件事件时，检查 `CYCLE_TRACE_KERNEL_REPEAT` 是否选了不存在的 repetition。

**不匹配的后果**：`cycle-trace-ng` 仍可能输出 JSON，但只含 wave start/end、metadata 或空 category，MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU 硬件事件为 0；pipeline 按无效 CycleTrace 处理，文件不一定小。

采集范围一旦设置 kernel filter：CycleTrace 指标、mcTracer launch/resource 字段（分析阶段只选同名 `args.name` 的 kernel event）和 mcProfiler（自动 `--kernelnames <name> --per-kernel`）都收敛到目标 kernel。最终 `REPORT_<tag>.md` 的 0 节应展示 target kernel、repeat、sample mode、scope note 和 mcProfiler scope 说明；报告质量门 TR-REP-006 要求 `metrics_all.collection_scope.cycle_trace_kernel_name` 非空且报告含：

```text
Performance scope: CycleTrace single-kernel filter enabled
CycleTrace target kernel: `<name>`
Scope note:
```

切换 `CYCLE_TRACE_KERNEL_NAME` 会改变采集 scope：同一 run 目录旧的命令级 CycleTrace、mcProfiler、pipeline 输出和 report 默认不能复用；**只有 mcTracer `tracer_out.json`** 可作为候选 kernel 和 launch 证据复用。

## AP / PEU / DPC / DPG 与采集边界

| trace-report 配置 | 工具参数 | 语义 | 约束 |
|---|---|---|---|
| `CYCLE_TRACE_TARGET_PEU` | `--target-peu` | PEU bitmap，bitfield `[3:0]`：1=0001b 采 PEU0；3=0011b 采 PEU0/1；7=0111b 采 PEU0/1/2；15=1111b 采 4 条 PEU | 标准 workflow `1..15`；工具的 `0`=disable 会破坏报告所需硬件事件，不允许 |
| `CYCLE_TRACE_DPG_PAGE_NUM` | `--dpg-page-num` | DPG buffer 页数，单位 2M；工具默认 32=64M | 正整数；trace 内容多时经用户授权可增大 |
| `CYCLE_TRACE_TARGET_AP` | `--target-ap` | 目标 AP，决定哪个 AP 的 INST token 被 dump | `0..15` |
| `CYCLE_TRACE_DPC_ID` | `--dpc-id` | 目标 DPC，可单值或 `0,1,2,3` 无空格逗号列表 | 每 id `0..7`；所有请求 DPC 文件都归档，分析只用列表第一个 primary |

**多 DPC 语义**：`CYCLE_TRACE_DPC_ID: "2,3"` 归档 `c-trace_output_dpc_2.json` 和 `c-trace_output_dpc_3.json`，两者都是必需产物，但 `metrics_all`、digest 和 `REPORT_<tag>.md` 只解析 primary `2`；报告列出归档文件并声明只分析 primary。

**采集边界（不是参数错误）**：C500 AP 数量大于某些小 shape kernel 的 workgroup 数时，workgroup 只落到部分 AP。若 `--target-ap` 指定的 AP 没有被分配到目标 workgroup，CycleTrace JSON 可能存在但无 MTE/STE/MMA/BSM/GLOBAL/ARRIVE/LDU 硬件事件。trace-report 不能自动修复；增大输入 shape 会增加 workgroup 数但改变被 profile 的 workload，必须由调用方或用户明确决定。Small-workgroup recovery 重复 trace 只增加该次命令内目标 kernel 的 launch 次数，不改变单次 launch 的 grid/block/workgroup_count；聚合 instruction/span 是采样证据，不是单次 latency。

## mcProfiler per-kernel occurrence 归一化（代码行为）

设置 `CYCLE_TRACE_KERNEL_NAME` 后，采集脚本以 `--kernelnames <name> --per-kernel` 调用 mcProfiler（并清除代理环境、设 `NO_PROXY=*`、使用 `PROFILER_PORT`）。随后 `trace_report/mcprofiler_artifacts.py normalize` 处理输出目录：

1. **清理旧标准产物**：删除旧 `run_dir/mcprofiler_per_kernel/`、旧标准 `mcprofiler_report_dumped.json`/`mcprofiler_report.txt.json`/`mcprofiler_report.txt`/`mcprofiler_report.txt.csv` 以及 run_dir 下 `*.png*`。
2. **发现 occurrence**：只按文件名后缀匹配 `<prefix><kernel_name>_dumped_result.json`、`<kernel_name>.txt.json`、`<kernel_name>.txt.csv`、`<kernel_name>.txt`（prefix 是 kernel 名之前的序号/前缀，不匹配通用 `report_*`）；按数值 prefix/名称排序后编号 `occurrence_000`、`occurrence_001`…；从 dumped JSON 提取 `WORKGROUPS`、`WAVES`、`Total Instructions`、`Total Cycles`，从 txt.csv/txt.json 找关联 PNG。
3. **状态机**：

| 状态 | 条件 | 行为 |
|---|---|---|
| `missing` | 无匹配 occurrence | manifest 记录；`REQUIRE_MCPROFILER=true` 抛错（采集侧 TR-COL-011），否则 warning + N/A |
| `incomplete` | 任一 occurrence 缺 dumped JSON 或 txt JSON | 同上按 `require_mcprofiler` 决定硬失败或 warning |
| `single-occurrence` | 只有一个 occurrence 且完整 | 把该 occurrence 标准文件复制为 `run_dir/mcprofiler_report_*`，`per_kernel` 仅留审计 manifest/引用；删除源 profiler_out |
| `multi-occurrence` | 多个 occurrence 且全部完整 | 每个 occurrence 完整文件与 PNG 归档到 `run_dir/mcprofiler_per_kernel/occurrence_XXX/`；标准 `mcprofiler_report_*` 故意缺省，供 `split-usecases` 使用 |

4. **occurrence 与 launch 匹配**（`match_occurrences_to_launches`）：无 occurrence → `unavailable/low`；occurrence 数与 mcTracer 目标 launch 数不等 → `ambiguous/low`（原因含两计数）；数量一致则按顺序配对并要求 dumped `WORKGROUPS` 与 launch `grid.x*grid.y*grid.z` 相等（两者均非零但不相等 → `ambiguous/low`，原因列出 occurrence id、profiler 值、launch id、grid_product）；相等且非零 → 该对 `high`，否则 `medium`；全部 high 才整体 `high`，否则 `medium`。
5. **scope 推导**（`artifacts.py`）：per-kernel manifest `single-occurrence` → `mcprofiler_scope=per-kernel`；`multi-occurrence` → `per-kernel-multiple-occurrences`；否则 `command-level`。当 scope 为 `per-kernel-multiple-occurrences` 且 `REQUIRE_MCPROFILER=true` 时，若 per-kernel manifest 不是完整 multi-occurrence（status 不符、occurrence_count<=1 或 complete_count!=occurrence_count），`collection_manifest.json.invalid_required` 会加入 `mcprofiler_per_kernel manifest is incomplete for multi-occurrence profiler scope`，阻断高置信诊断。

## Usecase 拆分：触发、匹配与置信度

### 何时触发/手工执行

- `collect-run` 在主报告进入 `mcProfiler scope=per-kernel-multiple-occurrences` 且目标 kernel 名非空时自动执行 `split-usecases`，输出 `<run-dir>/usecases/manifest_<tag>.json`，日志在 `logs/split-usecases.log`。
- Agent 默认读最新 manifest 和 `generated_reports`，不主动重跑。仅以下情况手工跑 `trace_profile_pipeline.py split-usecases`：离线 `run` 后处理要补生成；复查 manifest/ambiguous 原因；调 `--min-confidence`；排查 launch/segment/occurrence 对齐。
- 参数（`trace_profile_pipeline.py split-usecases`）：`--run-dir` 与 `--tag` 必填；`--artifact-dir` 默认 `<run-dir>/artifacts`；`--cycle-dpc-id` 默认环境 `CYCLE_TRACE_DPC_ID` 或 `0`；`--require-mcprofiler true|false` 默认 `false`；`--skip-mcprofiler true|false` 默认环境 `SKIP_MCPROFILER` 或 `false`（`true` 时派生 usecase 的 `mcprofiler_scope=skipped`）；`--min-confidence high|medium|low` 默认 `medium`（非法报 TR-USC-002）；`--write-ambiguous true|false` 默认 `false`（只在已形成可聚合 usecase 时允许继续写派生报告；launch/segment 数量不匹配或无 matches 仍只写 manifest）；`--cycle-kernel-name` 默认环境 `CYCLE_TRACE_KERNEL_NAME` 或空（可选精确过滤；sample-mode C 时**必须传同一个 `args.name`**，脚本不做短名/子串/相似匹配）；`--heuristic-bound-mode coarse|detailed` 默认 `coarse`。
- 缺少输入目录或 `tracer_out.json`/primary CycleTrace 报 TR-USC-001；不会从 run 根目录 raw JSON 自动拼接。

### 匹配逻辑（手算口径）

1. 从 `tracer_out.json` 提 launch：`ph=="X"`、`args` 含 `grid/block/mem`、`args.name` 非空，且若传 `--cycle-kernel-name` 则**完全相等**。
2. Signature（用途 grouping）：`kernel_name|grid=xXyXz|block=xXyXz|regs=<n>|smem=<n>|dsmem=<n>`；相同 signature 的多次 launch/segment 聚合为一个 usecase（保留 launch_count、duration_sum/mean、span_sum/mean、各类别事件计数与占比，confidence 取组内最低），不同 signature 拆成不同 usecase。
3. CycleTrace 分段：先按 timestamp 大时间空洞粗分段；若只有一个粗段但 mcTracer 期望多个 launch，再按硬件事件内部最大时间空洞细分；过滤 hardware_event_count=0 的段。
4. 要求 launch 数 == hardware segment 数；不等立即 `ambiguous/low`（原因 `launch count (N) does not match segment count (M)`），默认只写 manifest。
5. 数量相等则按顺序配对，并计算两个比例误差：

```text
wave_error = max_i | wgs_i / sum(wgs) - waves_i / sum(waves) |
span_error = max_i | dur_i / sum(dur) - spans_i / sum(spans) |
```

   `_ratio_error` 在列表长度不等、空、任一组总和 <=0 时返回 `1.0`。

6. 置信度阈值（代码 `match_launches_to_segments`）：

| 条件（按顺序） | confidence |
|---|---|
| `wave_error <= 0.05` 且 `span_error <= 0.15` | `high` |
| 否则 `wave_error <= 0.15` **或** `span_error <= 0.25` | `medium` |
| 否则 | `low` |

   `CONFIDENCE_ORDER = {low:0, medium:1, high:2}`；仅当 `confidence >= min_confidence` 时 `status=matched` 并写入 matches，否则 `status=ambiguous`。

**手算例（示意数字，非实测）**：两次 launch，`grid` 乘积分别为 128、64（和 192）；两个 CycleTrace segment 的 `Wave start` 数为 120、68（和 188）。

- wave 归一化误差：`|128/192 - 120/188| = |0.6667 - 0.6383| = 0.0284`；第二项对称也是 `0.0284` → `wave_error = 0.0284 <= 0.05`。
- launch `dur` 为 100、40（和 140），segment `span` 为 96、44（和 140）：误差 `|0.7143-0.6857|=0.0286` → `span_error = 0.0286 <= 0.15`。
- 结论：`high`。若 `wave_error=0.10`（<=0.15）而 `span_error=0.40`（>0.25），因为 medium 是 **OR** 条件，仍判 `medium`；默认 `--min-confidence medium` 会生成报告，但正式诊断建议优先 `high`。
- 若 `wave_error=0.06`（>0.05）且 `span_error=0.20`（<=0.25），也是 `medium`（high 要求两者同时满足）。

### mcProfiler occurrence 接入

- 仅当 `artifacts/mcprofiler_per_kernel/` 存在且 occurrence 完整（JSON/TXT/CSV/PNG）时读取；`mcProfiler.json.conditions.kernelnames` 由采集阶段保证来自同一 `CYCLE_TRACE_KERNEL_NAME`。
- occurrence 数必须与 mcTracer 目标 launch 数一致；occurrence 顺序仅作候选，必须再用 mcProfiler `WORKGROUPS` 与 `grid.x*grid.y*grid.z` 校验。
- 通过后每个 usecase 若只对应一个 occurrence，设置 `mcprofiler_scope=per-usecase-ref`，在其 `collection_manifest.json` 写 `mcprofiler_reference`，指向父级 `artifacts/mcprofiler_per_kernel/occurrence_*` 的 `mcprofiler_report_dumped.json`、`mcprofiler_report.txt.json`、`mcprofiler_report.txt`、`mcprofiler_report.txt.csv` 与对应 PNG；**文件不复制到 usecase 目录**，父级 occurrence 是唯一审计源。
- 若没有匹配到单个 per-usecase occurrence，绝不把父级命令级 `mcprofiler_report_*` 复制到 usecase；`profiler.*` 必须不可用或写 `per-kernel-unmatched` / `per-usecase-multiple-occurrences` 边界。
- `REQUIRE_MCPROFILER=true` 对派生报告表示原始采集需要 mcProfiler，不表示每个 usecase 必须有两个标准 JSON；只有 `mcprofiler_scope=per-usecase-ref` 时，被引用 JSON 缺失/不可解析才是派生报告错误。
- 单 occurrence 主报告路径中 `mcprofiler_per_kernel/occurrence_000/` 可能只留 manifest；此时无需拆分，主 artifacts 标准 `mcprofiler_report_*` 与 PNG 已对齐。

### 输出与审计

```text
<run-dir>/usecases/
├── manifest_<tag>.json
├── index_<tag>.md
└── usecase_000/
    ├── artifacts/
    │   ├── tracer_out.json
    │   ├── c-trace_output_dpc_<primary>.json
    │   └── collection_manifest.json       # mcprofiler_reference 指向父级 occurrence
    ├── analysis/
    │   ├── metrics_all_<tag>_usecase_000.json
    │   ├── metrics_key_<tag>_usecase_000.json
    │   └── digest_<tag>_usecase_000.md
    └── REPORT_<tag>_usecase_000.md
```

- `manifest_<tag>.json` 是匹配审计入口（launches、segments、match_result、mcprofiler_match_result、usecases、generated_reports）；`index_<tag>.md` 汇总 usecase_id、matched occurrence、launch/segment id 与报告路径。
- `usecase_XXX` 是按 signature 聚合的用例编号，`occurrence_XXX` 是 mcProfiler per-kernel occurrence 编号；两者都是 0-based 但**不是同一概念**，映射以 manifest/index/report 的 `Usecase mapping` 为准。
- `usecase_XXX/artifacts/tracer_out.json` 与 `c-trace_output_dpc_<primary>.json` 是过滤后的派生输入（非父级原文件副本），必须保留。
- 判断本次是否生成有效派生报告，只看最新 manifest 的 `generated_reports`；目录里遗留的旧 `usecase_*` 报告不代表本次有效输出。
- 单 usecase 报告复用标准模板，usecase id、confidence、matched ids 与聚合关系以 manifest 为准。

### Usecase LLM 诊断与质量门

- `split-usecases` 只生成基础报告，不写 `## 9. LLM Follow-up Diagnosis`。
- 最终交付依据为 usecase 报告时，用统一入口：

```bash
python3 references/trace_report_env.py --config "$ACTIVE_CONFIG" finalize-run \
  --run-dir "$PROFILE_RUN_DIR" \
  --diagnosis-file <parent-scope-diagnosis.md> \
  --diagnosis-dir <local-diagnosis-dir>
```

  `<local-diagnosis-dir>/usecase_000.md`、`usecase_001.md`… 按 usecase id 命名。`finalize-run` 先追加父级 scope 诊断，再逐个向 generated report 追加第 9 章并执行完整 check-report。
- 父级第 9 章是 **run-level scope/audit 诊断**：只写采集完成度、kernel filter、usecase 拆分、manifest/generated reports、aggregate 指标边界与最终应查看哪些 usecase 报告；不能把父级 aggregate 指标写成某个单 case 的优化结论，也不能替代 usecase 报告。
- 每个 usecase 第 9 章必须至少引用自身 `## 4. Diagnosis` 中一个 `HIGH:` 或 `MEDIUM:` 诊断标题（不区分大小写子串匹配），给出优化方向、置信边界和验证期望；只写“需要对比其他 usecase”或“作为 regression guard”不合格。缺失或不引用自身诊断 → TR-REP-007（`report_check._require_usecase_reports_llm`）。
- 兼容入口 `append-usecase-diagnosis` 只追加 usecase 第 9 章，不处理父报告、不重跑 source-latency，不代表完整 workflow。

### 指标边界与 source-latency

- `launch.*` 来自派生 tracer 中保留的匹配 launch；聚合多次 launch 时代表该 signature 形态，聚合次数与 duration 汇总看 manifest。
- `cycle.*` 来自派生 CycleTrace 对应 segment 硬件事件；同 usecase 多次执行合并事件。
- `profiler.*` 只有匹配到该 usecase 的 per-usecase occurrence 才可作完全对齐数据；`per-kernel-unmatched` 或 `per-usecase-multiple-occurrences` 时只可作 CycleTrace/mcTracer 排查，profiler 需单算子单用例重采。
- 父级 `analysis/source_latency_<tag>.*` 是 aggregate source-line attribution，多 usecase 时可能混合；启用 source-latency 且 `split-usecases` 生成 usecase reports 时，`collect-run` 在拆分后对每个派生 usecase CycleTrace 运行 `source-latency`，输出到 `usecases/usecase_XXX/analysis/` 并刷新该 usecase 报告；任一失败 `collect-run` 返回非 0（阶段码 TR-WF-009/010）。只有 per-usecase source-latency 产物才能作为单 usecase 源码行 edit target；缺失时写边界，不把父级结果当单 usecase 热点。
- 父级 `REPORT_<tag>.md` 保留为 run-level scope/audit artifact；单 kernel 单 case 优化决策以 generated usecase 报告为准。

## 反例与停止条件

1. **用顶层 display name 或短名作 `CYCLE_TRACE_KERNEL_NAME`**：TR-COL-016 直接失败，或工具输出只有 wave/metadata、硬件事件为 0。用 `traceEvents[].args.name` 完整 mangled/internal 值；候选被截断到 8 个时回原 `tracer_out.json` 复制。
2. **为缩小 JSON 用 sample mode B 或 D**：工具特定 blit/DIDT 过滤可能采不到目标 kernel；应优先 `C` + 精确 name + repeat。
3. **`--target-ap` 落到未分配 AP / 小 shape workgroup 太少**：JSON 存在但无硬件事件。这是采集边界，不是可自动修复的参数错误；不要通过修改 workload shape 绕过（会改变被 profile 对象），需调用方/用户明确决定。Small-workgroup recovery 只重复 trace-only 命令，聚合 instruction/span 不能写成单次 kernel latency。
4. **多 DPC 只分析第一个**：`CYCLE_TRACE_DPC_ID: "2,3"` 归档两个但指标只来自 `2`；不要把 primary 指标当全 DPC 平均。
5. **sample-mode C 采一个 kernel，手工 split 未传 `--cycle-kernel-name`**：mcTracer 候选包含未被 CycleTrace 采集的其他 kernel，数量/顺序失配。传同一精确 `args.name`；若全为同一 kernel 多次出现才会进入多 occurrence。
6. **同 kernel name 同 signature 实际输入 shape/语义不同**：脚本按 signature 聚合为一个 usecase，无法区分各次；报告只能写“同 signature 聚合”层面，要区分需在 workload 层让每次 shape/资源不同或重采单用例。
7. **launch 数≠segment 数或没有 hardware segment**：`match_result=ambiguous`，默认只写 manifest；`--write-ambiguous true` 也不能把没有 matches 的 ambiguous 强行变成报告。需要低置信 ordered candidate 时显式 `--min-confidence low`。
8. **mcProfiler 绑定失败**：occurrence 缺文件 → `incomplete`；`REQUIRE_MCPROFILER=true` 硬失败（TR-COL-011），false 只 N/A。occurrence 数≠launch 数或 `WORKGROUPS`≠grid 乘积 → ambiguous，派生报告不能把 profiler 当强证据；同 signature 聚合多个 occurrence 时脚本不合并 profiler，只能写边界或单算子单用例重采。
9. **把父级命令级 `mcprofiler_report_*` 当单 usecase 数据**：禁止。只有 `collection_manifest.json.mcprofiler_reference` 指向的 `per-usecase-ref` occurrence 文件是完全对齐 profiler 数据；否则 profiler 只能是命令级旁证或不可用边界。
10. **把父级 aggregate source-latency 当单 usecase 源码热点**：禁止；检查 `usecases/usecase_XXX/analysis/source_latency_*`，缺失写边界，不拿父级结果替代。
11. **用父级报告给最终优化决策 / 缺 usecase 第 9 章**：父级是 run-level scope/audit；缺 usecase 诊断或未引用自身 HIGH/MEDIUM 诊断 → TR-REP-007，按 `finalize-run --diagnosis-file ... --diagnosis-dir ...` 补诊断，**不要重采**。
12. **kernel filter 启用但报告缺 scope 标记**：`metrics_all.collection_scope.cycle_trace_kernel_name` 为空或 REPORT 缺 `Performance scope: CycleTrace single-kernel filter enabled`、`CycleTrace target kernel: \`<name>\``、`Scope note:` → TR-REP-006。

## 相关卡

**何时跳转**：当 `split-usecases` 报错或需要手工拆分参数说明时，跳到 [trace-report-troubleshooting](../../../kernel/shared/runbooks/trace-report-troubleshooting.md)；当 usecase 报告需要源码行归因边界时，跳到 [trace-report-source-latency-attribution](trace-report-source-latency-attribution.md)。其余相关主题见下方。

- 错误码与排错流程：[trace-report-troubleshooting](../../../kernel/shared/runbooks/trace-report-troubleshooting.md)
- 指标字典与 C500 字段：[c500-profiler-metrics](c500-profiler-metrics.md)
- source-latency 归因：[trace-report-source-latency-attribution](trace-report-source-latency-attribution.md)
- pydpg bulk：[cycle-trace-pydpg-bulk](cycle-trace-pydpg-bulk.md)
- 工具链入口：[profiling-toolchain](../../../kernel/shared/guides/profiling-toolchain.md)
- 通用报告证据契约：[profiling-report-evidence-contract](../../../kernel/shared/guides/profiling-report-evidence-contract.md)
- 前门分诊：[profiling-bottleneck-triage](../../../kernel/shared/runbooks/profiling-bottleneck-triage.md)
