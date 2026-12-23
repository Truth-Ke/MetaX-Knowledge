---
type: Runbook
title: Profiler GEMM shape 与 trace 门的排障 runbook：CSV/正则、BLAS 日志、trace 类别与 trace-report 门
description: 从“profile CSV 为空/相位误判、gemm-only shape 缺失、trace 类别未归类、trace-report 采集/报告失败”入手的排查路径：采集铁律与配置、GetProfilerInfo/tag_backend/ProcessLog 缺陷、trace-category 阈值、trace-report TR 码与报告门、source-latency actionability 阈值；固定使用源仓原子技能副本，含退出条件与回滚。
tags:
- task.debugging
- task.validation
- topic.tooling
- topic.performance
- topic.operators
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
symptoms:
- profiler_OP_res1_tagged.csv 缺行、表头不符、backend=其他 过多或 phase 明显错位（例如 M=1024 的 prefill 被记成 decode）
- 只解析 gemm 的 config_profile_stdout.csv / tmp 输出为空、列错位或缺少 blasGemmEx/StridedBatchedEx 行
- trace 类别表 compute_other 占比高、GPU busy/idle 或 idle gap 不合理、flash_fwd_splitkv_combine 被归到通信类
- trace-report collect-run 失败并带 [TR-*] 码、CycleTrace JSON 无硬件事件、设为 CYCLE_TRACE_KERNEL_NAME 后指标全 0、报告缺少 scope marker
- 重复 profiling 结果与基线不一致，或不知道某次输出属于 online/offline/mapping 哪种配置
steps:
- 先核对采集配置：torch.compile 开、cudagraph 关（COMPILATION_CONFIG={"cudagraph_mode":"NONE"} + ENFORCE_EAGER=0，绝不用 --enforce-eager）；确认 online/offline 脚本共同 source 同一份 common_env.sh，主采集不开 MACA_LAUNCH_BLOCKING/MXLOG_LEVEL，五个 MACA/TRITON 环境变量与上线一致；注意 run_vllm_profile_dual.sh 的 --cuda-graph off 会加 --enforce-eager，若拿它的 off trace 当 mapping，不要与铁律 trace 混比
- 检查 trace 产物与 CSV：确认存在 *rank0*.pt.trace.json（不是另一个 trace），按需删除旧 profiler_OP_res1.csv 后重跑 allshape_script/ana_shape.sh；检查 10 列表头与 backend 分布，注意 summary 实际文件名 *_tagged_backend_summary.txt 与文档名不一致；对缺行/错类先看 tag_backend 规则顺序（flash_mla 在 flash_attn 前、mcblas__ 在 mctlassEx 前、flashinfer 核名不含 flashinfer），再查 GetProfilerInfo 的 gpu 名截断(88+"...")、phase 启发式(首输入 M>1024)、output dtype 分支 bug 与第二遍历 name 变量 bug
- 若需要 gemm-only 交叉验证：只在采集时开启 MACA_LAUNCH_BLOCKING=1 与 MXLOG_LEVEL=err,MCBLAS=info,MCBLASLT=info（MCTLASS_LOG_ENABLE/MCTLASSEX=debug 在源仓仅为注释模板，不是默认），用 profile_gemmshape/run.sh 或 gemmshape_script/ana_shape.sh 解析 profile_stdout.txt；检查 22 列输出，注意 marlin 段恒空、blasGemmEx 计数未含 MCBLASLT、-re 只合并相邻且无表头/只处理 gemmEx、-wb argparse bool 坑
- 离线 trace 类别分析：运行 trace-category-analysis/scripts/analyze_trace_categories.py（默认 gap_ms=5.0、min_share=1.0、top_kernels_per_cat=5），核对退出码 0/2、GPU 事件筛选（ph=X+dur、排除 annotation、cat/args 条件）与 top kernel 名；compute_other 高或存在未归类 top kernel 时补 CATEGORY_PATTERNS 再重跑；SGLang v2 需显式 manifest，stage 以 manifest 为准，warmup 仅在至少两个整数 args.profiler_step 时排除最早 step，否则 PARTIAL/UNRESOLVED
- trace-report 采集/报告：先从 cause_code/last_error_code/日志 tail 提取 [TR-*] 码，按 09-error-troubleshooting 低 token 方式精确读详情；遇到 CycleTrace kernel filter 名不匹配按 TR-COL-016 处理——CYCLE_TRACE_KERNEL_NAME 必须是 mcTracer kernel event 的 args.name（mangled/internal），不是顶层 name；配置 filter 后 REPORT 必须包含单 kernel scope markers；验证 CycleTrace 含硬件类别事件与必需产物齐全，不用 metadata-only/空事件下结论；source-latency 仅在 ENABLE_SOURCE_LATENCY=true 且 compile flags 一致时启用，按 mapped_cycle_share 70%/30% 判 actionability 高/中/低
- 记录固定副本与证据：本 runbook 使用 metax_atomic_skills/skills/trace-report/references/ 下的原子技能副本行号；不要混用顶层 trace-report/ 副本（顶层 09-error-troubleshooting.md 是 84 行表且无 TR-COL-016）。所有输出与失败日志标明 run 目录、tag、命令参数与是否改动配置；不要手工拼接部分产物
exit_criteria:
- 采集配置核对通过：可说明 compile/cudagraph/eager 开关、online 或 offline 路径与 common_env 负载一致，且未把注释状态环境变量当成默认
- CSV/trace 产物门通过：存在有效 rank0 trace 与 profiler_OP_res1_tagged.csv，10 列表头完整，必要的后端分类与 phase 已人工抽检（M=1024/长名截断已识别），或被明确标注为不适用
- gemm-only 路线（若使用）产出 22 列 CSV 且已说明 marlin 为空、-re/-wb/（LT）限制；至少与 trace 路线的 aten::mm/addmm 行做过交叉核对
- trace-category 输出退出码 0（或明确 PARTIAL/NO_GPU_EVENTS），category_table 已展开 top kernel 名；compute_other 占比达到 25% 时已标 HIGH_UNCATEGORIZED_SHARE 或补模式后重跑
- trace-report 必需原始产物、analysis/*.json、analysis/*.md、REPORT_<tag>.md 齐全；CycleTrace 有硬件类别事件；collection_manifest.invalid_required 为空；启用 kernel filter 时三个 scope markers 存在；source-latency 启用时 mapped_cycle_share 与 actionability 结论已记录
rollback: 仅撤销本次排障引入的临时改动：停止本次启动的服务/进程组（按端口或既有清理方式），取消本次 export 的 MACA_LAUNCH_BLOCKING/MXLOG_LEVEL/MCTLASS_LOG_* 等临时环境变量并恢复原配置；若改动过 CYCLE_TRACE_TOOLS_JSON/cycleTrace.kernels，先确认原 kernels 列表已按备份恢复（进程被 SIGKILL/崩溃时需人工检查恢复），必要时使用新的 run 目录重采而不复用半成品；不要修改受保护的 OP_EXEC_CMD/REMOTE_WORKDIR/CONTAINER_NAME/SERVER_* 配置，若误改先按原值恢复；不删除已有原始 trace，只清理本 run 的未校验半成品。
sources:
- key: profile-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/SKILL.md#L1-L44
  role: reference
- key: profile-manual
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/profiler_manual.md#L1-L88
  role: reference
- key: common-env
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/common_env.sh#L1-L90
  role: constraint
- key: test-notes
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/测试说明文档.md#L1-L95
  role: reference
- key: tag-backend
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py#L50-L204
  role: implementation
- key: getprofiler
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L298-L660
  role: implementation
- key: allshape-ana
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/ana_shape.sh#L1-L56
  role: implementation
- key: processlog
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/ProcessLog_GetSize.py#L24-L198
  role: implementation
- key: gemmshape-run
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/run.sh#L1-L9
  role: constraint
- key: gemmshape-ana
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/ana_shape.sh#L1-L1
  role: implementation
- key: gemmshape-readme
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/README.md#L1-L4
  role: reference
- key: profile-dual
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/run_vllm_profile_dual.sh#L1-L197
  role: implementation
- key: trace-cat-service
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/SKILL.md#L10-L71
  role: reference
- key: trace-cat-exec
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/SKILL.md#L88-L134
  role: reference
- key: trace-cat-facts
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/references/CATEGORY_FACTS.md#L1-L33
  role: reference
- key: trace-cat-patterns
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L26-L50
  role: implementation
- key: trace-cat-analyze
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L60-L231
  role: implementation
- key: sglang-rules
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-trace-category-aggregate/references/kernel-and-marker-rules.md#L1-L9
  role: reference
- key: tr09-usage
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L1-L20
  role: reference
- key: tr09-index
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L76-L92
  role: reference
- key: tr09-col016
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L964-L978
  role: reference
- key: tr12-kernel-filter
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/12-cycle-trace-options.md#L35-L58
  role: reference
- key: tr02-collection
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/02-collection.md#L166-L190
  role: reference
- key: tr-report-check
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/report_check.py#L208-L222
  role: implementation
- key: tr-render
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/render.py#L191-L216
  role: implementation
- key: tr-parsers-const
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/parsers.py#L13-L15
  role: implementation
- key: tr-parsers-roofline
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-report/references/trace_report/parsers.py#L449-L476
  role: implementation
- key: tr09-top-copy
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: trace-report/reference/09-error-troubleshooting.md#L1-L84
  role: reference
platforms:
- c500
claims:
- id: runbook-triage-entry
  kind: doc
  section: 适用症状与分流
  scope:
    platforms:
    - c500
  evidence:
  - test-notes
  - profile-manual
  - trace-cat-exec
  - tr09-usage
  - tr09-index
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L1-L20
  note: 本 runbook 覆盖三条链路：vLLM-MetaX profiler CSV/BLAS 日志、离线 trace 类别分析、trace-report 采集/报告门；先按 cause_code/日志 tail 提取 [TR-*] 并按标题精确定位详情。
- id: profiler-shape-and-csv-gates
  kind: code
  section: Step 1：采集配置与 trace→CSV 门
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - profile-skill
  - profile-manual
  - common-env
  - test-notes
  - tag-backend
  - getprofiler
  - allshape-ana
  - processlog
  - gemmshape-run
  - gemmshape-ana
  - gemmshape-readme
  - profile-dual
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py#L50-L204
  note: Step1 采集门：torch.compile 开、cudagraph 关，禁用 --enforce-eager；online/offline 共用 common_env 负载与五个 MACA/TRITON 变量；随后检查 rank0 trace、10 列 tagged CSV、tag_backend 正则顺序与 GetProfilerInfo/ProcessLog 缺陷。
- id: trace-category-gates
  kind: code
  section: Step 2：trace 类别与证据质量门
  scope:
    platforms:
    - c500
  evidence:
  - trace-cat-service
  - trace-cat-exec
  - trace-cat-facts
  - trace-cat-patterns
  - trace-cat-analyze
  - sglang-rules
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L60-L231
  note: Step2 trace 类别门：analyze_trace_categories.py 的 GPU 事件判定、14 类优先级、busy/idle/gap 计算及退出码/文档差异；SGLangAggregate v2 的 manifest/stage/warmup 证据门，compute_other≥25% 记 HIGH_UNCATEGORIZED_SHARE。
- id: trace-report-gates
  kind: code
  section: Step 3：trace-report 采集/报告门与 TR 码
  scope:
    platforms:
    - c500
  evidence:
  - tr09-usage
  - tr09-index
  - tr09-col016
  - tr12-kernel-filter
  - tr02-collection
  - tr-report-check
  - tr-render
  - tr-parsers-const
  - tr-parsers-roofline
  locator: metax_atomic_skills/skills/trace-report/references/09-error-troubleshooting.md#L964-L978
  note: Step3 trace-report 门（固定原子副本）：先查 09 的 TR 码索引，kernel filter 时 CYCLE_TRACE_KERNEL_NAME 必须等于 mcTracer args.name；报告需含三个 scope marker，source-latency actionability 按 mapped_cycle_share 70%/30% 分级。
- id: fixed-copy-and-boundary
  kind: doc
  section: 固定副本与证据边界
  scope:
    platforms:
    - c500
  evidence:
  - tr09-top-copy
  - tr09-col016
  - tr12-kernel-filter
  - tr-parsers-const
  - trace-cat-facts
  locator: trace-report/reference/09-error-troubleshooting.md#L1-L84
  note: 来源固定为 metax_atomic_skills/skills/trace-report/references/ 原子副本及 profile/trace-category 脚本切片的静态阅读；顶层 trace-report 09 行数与内容不同，不可混用；未运行脚本或采集 trace，不构成平台支持或实测结论。
---
# Profiler GEMM shape 与 trace 门的排障 runbook

## 核心结论

- 按症状分流：CSV 缺行/phase 误判/后端分类问题看 Step1；trace 类别与 SGLangAggregate 证据质量看 Step2；trace-report 的 `[TR-*]` 码、kernel filter 与报告门看 Step3。
- 采集铁律是 torch.compile 开、cudagraph 关且禁用 `--enforce-eager`；trace-report 固定使用 `metax_atomic_skills/skills/trace-report/references/` 原子副本，`CYCLE_TRACE_KERNEL_NAME` 必须等于 mcTracer `args.name`。
- 完成条件是各步产物、退出码与报告门通过；失败时只撤销本 run 临时改动并执行 rollback。需要 CSV 正则/公式细节时跳转 [vllm-gemm-op-profiling-csv](../../../inference/vllm/guides/vllm-gemm-op-profiling-csv.md)，需要 trace 类别细节时跳转 [maca-torch-profiler-category-patterns](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)。

## 适用症状与分流

先判断问题落在哪一段，再读对应步骤：

| 症状 | 优先检查 |
|---|---|
| `profiler_OP_res1_tagged.csv` 缺行、表头不符、`backend=其他` 过多、phase 明显错位 | Step 1：采集配置、trace 选择、`tag_backend` 正则顺序、`GetProfilerInfo` 缺陷 |
| gemm-only `config_profile_stdout.csv` 为空、行数/列错位 | Step 1 的 BLAS 日志路线与 `ProcessLog_GetSize` 限制 |
| trace 类别 `compute_other` 高、busy/idle/idle gap 异常、kernel 被误归通信类 | Step 2：`analyze_trace_categories` / SGLangAggregate v2 规则 |
| `trace-report` 的 `collect-run` 失败带 `[TR-*]`、CycleTrace 无硬件事件、kernel filter 后指标全 0、报告缺 scope marker | Step 3：`TR-COL-016`、采集范围、报告门与 source-latency actionability |

**源文档通用入口**（trace-report 原子副本 `09-error-troubleshooting.md:1-20`）：先从命令摘要的 `cause_code` / `last_error_code` / `last_stderr` / `log:` 路径提取具体 `[TR-*]` 码，再按标题精确读详情块（如 `rg -n "^## TR-COL-006$" -A 12 ...`）；同一失败同时含 `TR-WF-*` 阶段码和具体原因码时，先定位阶段码，再定位摘要/日志 tail 中最末的 `TR-COL-*`、`TR-ART-*`、`TR-ANA-*`、`TR-REP-*`、`TR-LLM-*`、`TR-USC-*` 或 `TR-SYNC-*`；不要因出现错误码就全文读 1281 行文档。若表内建议涉及 `OP_EXEC_CMD`、`REMOTE_WORKDIR`、`SERVER_*`、`CONTAINER_NAME`，只报告和验证，不擅自修改受保护配置。源测试说明还指出 online 为主路线、offline 只作补充，且 gemm-only 解析（`MACA_LAUNCH_BLOCKING=1` 与 `MXLOG_LEVEL=err,MCBLAS=info,MCBLASLT=info`）只作交叉验证；`trace-category-analysis` SKILL 明确抓取/起服务不属于该 skill，也不基于单次 trace 绝对耗时推断生产延迟。

## Step 1：采集配置与 trace→CSV 门

### 1.1 采集配置对照

- **铁律**：torch.compile 开、cudagraph 关——`COMPILATION_CONFIG='{"cudagraph_mode":"NONE"}'`、`ENFORCE_EAGER=0`；绝不用 `--enforce-eager`（否则连编译一起关，profile 到原生 `_C::` 核而非上线 triton 融合核）。
- 三个在线/离线脚本（`online_serve.sh`/`online_bench.sh`/`offline.sh`）必须共同 `source common_env.sh`，同一模型/负载/`COMPILATION_CONFIG`/`ENFORCE_EAGER`/profiler 配置/五个 MACA+TRITON 环境变量一致；默认 `INPUT_LEN=128, OUTPUT_LEN=256, NUM_PROMPTS=10, MAX_CONCURRENCY=NUM_PROMPTS, MAX_MODEL_LEN=16384, MAX_NUM_BATCHED_TOKENS=8192, GPU_MEM_UTIL=0.92, PORT=7013`。
- 主采集 `MACA_LAUNCH_BLOCKING=0`、`MXLOG_LEVEL` 注释掉（只在 gemm-only 路线开，开同步/日志会扭曲计时）。
- `测试说明文档.md` 要求抓 shape 时跑 random batch-size/输入长度、output 固定为 10（与默认 `OUTPUT_LEN=256` 不同）；在线默认、离线仅补充；脚本中的模型/容器路径为环境特定值，本卡未复制。
- **漂移警告**：`profile_gemmshape/run_vllm_profile_dual.sh` 默认负载是 `INPUT_LEN=1024, OUTPUT_LEN=512, NUM_PROMPTS=16, GPU_MEM_UTIL=0.6, MAX_MODEL_LEN=4096`，且 `--cuda-graph off` 会追加 `--enforce-eager`（与铁律字面冲突）；`profile_gemmshape/run.sh` 调它时用 `--cuda-graph on`。若拿该脚本 off 模式的 trace 做 mapping，要明确它关掉了编译、不是 step1 的目标配置；其 `--profiler-config` 还额外含 `torch_profiler_with_stack:false`。

### 1.2 trace 选择与 CSV/tag 检查

- `allshape_script/ana_shape.sh`：默认 `BASE_DIR` 为脚本父目录、glob `output_*_online/`；阶段1 若已有 `profiler_OP_res1.csv` 会跳过（重抓同目录后需先删它能强制重解析），否则选 `*rank0*.pt.trace.json` 跑 `GetProfilerInfo_FromLargeFile_opt.py`；阶段2 跑 `tag_backend.py`。
- 默认生成 summary 的实际文件名是 `*_tagged_backend_summary.txt`（`tag_backend.py:121`），而文档/`ana_shape.sh:56` 完成提示写 `_backend_summary.txt`；按实际文件名取或传 `--txt`。
- `tag_backend.py` 14 条规则顺序（完整正则见 [vllm-gemm-op-profiling-csv](../../../inference/vllm/guides/vllm-gemm-op-profiling-csv.md)）：`mcBLAS → mctlassEx → quant_gemm → moe → linear_attn(GDN) → flash_mla → flash_attn → flashinfer → triton → mcoplib(_C) → Memcpy → comm → torch/aten → 其他`；haystack 是 `gpu + " " + cpu`。
  - `flash_mla` 必须先于 `flash_attn`；`flashinfer` 规则不匹配字面 `"flashinfer"`；`mcblas__` 先于 `mctlassEx`；未命中一律 `其他`。
  - 无表头时按固定列位 `phase=0,cpu=1,gpu=2,count=5,dur=6` 解析；`len<=6` 的行跳过。
- `GetProfilerInfo_FromLargeFile_opt.py` 需重点排查的 bug/行为：
  - **phase**：`input_dims[0]` 为空→`"prefill or decode"`；否则 `input_dims[0][0] > 1024`→prefill，否则 decode；`M=1024` 的 prefill 步会误记 decode。
  - **名字截断**：`gpu_kernel_name` 恒为前 88 字符 + `"..."`，即使原串不足 88 也加省略号。
  - **dtype 字节 bug**：output 类型为 `signed char`/`float64` 分支误写 `input_data_size`，`output_data_size` 可能未定义，走到 `total_bytes` 抛 `UnboundLocalError`；例如 output_type 为 `"signed char"` 时。
  - **kernel_type 分类 bug**：第二遍历的 `re.findall(ker_pat, name, ...)` 用上一循环遗留的 `name` 而非 `gpu_kernel_name`，可能把 fusemoe/gemm 类别判错；抽检 CSV 的 `kernel_type` 相关行为时要回看原 trace。
  - **回退路径 bug**：`extract_kernels_from_large_file` 调用的 `process_kernel_object` 在赋值前引用 `name`（NameError）；JSON 修复链（`fix_json_common_issues` 行级补引号等）可能破坏奇数引号行，尽量使用可正常 `json.load` 的 trace。
  - `external_id > 0` 查 `cpu_op_list` 缺键会 KeyError；`external_id <= 0` 回落 `Unknown_` + 上一个 cpu op（无则 `"Unknow"`）。
- **手算公式核验**（BF16 `M=10,N=17920,K=1536,dur=52.63us`）：`flops=2*10*17920*1536=550,502,400`，`tflops≈550502400/(52.63*1e6)=10.46`；`bytes=(10*1536+1536*17920+10*17920)*2=55,439,360`，`bandwidth_gbs≈55439360/(52.63*1000)=1053.38`。与 CSV 值偏差大时先查 dtype/维度分支是否取错。

### 1.3 gemm-only BLAS 日志路线

- 仅在需要独立交叉验证 `aten::mm/addmm` 行时开启：采集环境 `MACA_LAUNCH_BLOCKING=1`、`MXLOG_LEVEL=err,MCBLAS=info,MCBLASLT=info`（`profile_gemmshape/run.sh:1-2` 实际导出）；`MCTLASS_LOG_ENABLE=ON`、`MXLOG_LEVEL=err,MCTLASSEX=debug` 在源仓是注释/HTML 模板（`profile_gemmshape/run.sh:3-4`、`测试说明文档.md:55-59`），**不是默认**。
- 流程：`profile_gemmshape/run.sh` 用 `run_vllm_profile_dual.sh --cuda-graph on --out-dir ./formal_graph2` 产 `profile_stdout.txt` → `ana_shape.sh`（单行调用 `ProcessLog_GetSize.py -mp "1_1024_512" -tp 1`）或 vendored `gemmshape_script/ana_shape.sh`（硬编码 `MP="1_1024_512"`、`TP="1"`，遍历 `output_*`）解析；输出 `config_profile_stdout.csv`（22 列）。
- `ProcessLog_GetSize.py` 注意：
  - 只匹配 `[MCBLAS(LT)?][I]mcblas` 或 `[MARLIN][I]`；`blasGemmEx` 取 15 字段、`blasGemmStridedBatchedEx` 取 19 字段，`uniq -c` 后按 shape 合并 ofcalls（默认全局按首次出现顺序）；非 batched 插 `ofcalls`、`batch=1` 与 3 个空 Stride 列对齐 22 列头。
  - **坑**：`marlin_gptq_gemm` 列表声明并写入但从未 append（Marlin 行空）；`blasGemmEx` 计数 grep 用 `\[MCBLAS\]` 不含 `(LT)?`，只有 MCBLASLT 前缀时可能漏计；`-re` 走 `handleLog_ori` 只合并相邻相同行、只处理 `blasGemmEx`、写 `config_ori_*.csv` 且**无表头**；`-wb` argparse `type=bool` 会把非空字符串当 True。
  - 样例 `tmp/config_profile_stdout.csv` / `profile_stdout_tmp.log` 仅格式证据，不代表完整运行。

## Step 2：trace 类别与证据质量门

`trace-category-analysis/scripts/analyze_trace_categories.py`（源文类别模式只在真实 C500 trace 验证，本卡平台 scope 按 `c500` 记录）：

- 命令：`--input <trace.json[.gz] 或目录> [--gap-ms 5.0] [--min-share 1.0] [--top-kernels-per-cat 5] [--json-out out.json]`；目录只匹配 `*.trace.json.gz` / `*.trace.json`；纯标准库、只读本地、不连服务。
- 退出码：0 成功；路径不存在/无 trace/所有 trace 无 GPU 事件返回 2（argparse 参数错误也为 2）。SKILL 文档的 `NO_TRACE_FOUND`/`NO_GPU_EVENTS`/`INVALID_INPUT`/`IO_FAIL` 在脚本里不输出结构化字段；负数 `--top-kernels-per-cat` 不会被拒绝（按 `<=0` 处理）；`timeout_ms=120000` 只存在于文档。
- GPU 事件：`ph=="X"` 且带 `dur`；排除名称匹配 `^\s*(step\[|profilerstep|cudaprofiler|execute_context)`；`cat` 含 `kernel/gpu_memcpy/gpu_memset/gpu_op/gpu_user_annotation` 或 `args` 含 `stream`/`device`。
- 类别按 14 条优先级正则（`comm_allreduce → comm_allgather → comm_reducescatter → comm_a2a(?<!splitkv_)combine → compute_moe → compute_attention_mla → compute_attention → compute_norm → compute_activation → compute_quant → compute_gemm(...|mcblas|mctlass) → compute_elementwise → memory_ops`，否则 `compute_other`）；`flash_fwd_splitkv_combine_kernel` 因负向环视不会被归 `comm_a2a`，应落 `compute_attention`。
- busy/idle/gap：合并 `(ts,ts+dur)` 区间；`busy=Σ合并区间`、`span=最后end−首start`、`idle=max(0,span−busy)`；gap 取相邻合并区间间隙 ≥ `gap_ms*1000us`，降序 top10；类别表过滤 `share>=min_share`，`top_kernels_per_cat>0` 附每类耗时前 N（名截 160 字符）；`compute_other` 额外列前 10 未归类 kernel（名截 120 字符）。
- 证据质量门：`SGLangTraceAggregate` schema_version=2 必须提供 manifest（entry 至少 `local_path,stage,tp_rank,dp_rank,sha256`）；stage 以 manifest 为准、marker 只核对（冲突 `STAGE_IDENTITY_CONFLICT/PARTIAL`）；warmup 仅在事件含至少两个整数 `args.profiler_step` 时排除最早 step，否则 `WARMUP_BOUNDARY_UNRESOLVED/PARTIAL`；`compute_other` ≥25% 记 `HIGH_UNCATEGORIZED_SHARE`；退出码 0=`ANALYZED`、1=`PARTIAL/NO_GPU_EVENTS`、2=输入错误、4=输出写入错误；`gpu_time_ms` 是 profiler span 诊断事实，不是生产延迟。
- 解读红线（CATEGORY_FACTS）：缺 C500/C600 规格，不下硬阈值；profiler 时间膨胀只做占比/相对；首迭代/layer0 warmup 伪影剔除；必须展开 top kernel 名（`flash_fwd_splitkv_combine` 曾被 `combine` 误伤）；idle gap 先排除批量请求拆成多次远程调用造成的秒级假 gap；`compute_other` 高时在 `CATEGORY_PATTERNS` 补模式而不是硬编映射。

## Step 3：trace-report 采集/报告门与 TR 码

本卡固定使用**原子技能副本** `metax_atomic_skills/skills/trace-report/references/`：

- **错误码索引**：`09-error-troubleshooting.md:76-92` 列 `TR-COL-001..017`（如 `TR-COL-006` CycleTrace primary DPC JSON 缺失/为空/无硬件事件/JSON 无效；`TR-COL-013` 必需采集阶段超时；`TR-COL-014` kernel-probe python plugin 加载失败；`TR-COL-015` plugin 内 objdump 路径不可用；`TR-COL-016` kernel filter 名不匹配；`TR-COL-017` mcTracer JSON 无效/缺 traceEvents/无 kernel launch event）。
- **TR-COL-016 处理**（`:964-978`、`12-cycle-trace-options.md:46-51`、`02-collection.md:174-177`）：
  - `CYCLE_TRACE_KERNEL_NAME` 必须填 mcTracer kernel event 的 `args.name`（mangled/internal name），**不要填**同 event 顶层 `name`（demangled/display name，通常形如 `void xxx(...)`）。
  - 名称不匹配时 `cycle-trace-ng` 仍可能输出 JSON，但只含 wave start/end、metadata 或空 category，硬件指令计数为 0；文件不一定很小。
  - 错误输出最多展示前 8 个候选 `args.name`；没有匹配时回到 `tracer_out.json` 的 `traceEvents[].args.name` 复制完整精确值；name 正确仍无硬件事件时检查 `CYCLE_TRACE_KERNEL_REPEAT` 是否选了不存在的 repetition。
- **采集范围门**：
  - `CYCLE_TRACE_SAMPLE_MODE` 空→默认 `A(all kernels)`；设 `CYCLE_TRACE_KERNEL_NAME` 且 sample mode 为空会自动用 `C`；
  - 设置 kernel filter 后只临时替换 `cycleTrace.kernels`，退出时恢复备份；保留原列表第二个或更多 entry 不参与单算子采集；`CYCLE_TRACE_TOOLS_JSON` 是目标环境全局配置，正常/失败/INT/TERM 会恢复，**SIGKILL/宿主机崩溃需人工检查恢复**；
  - `CYCLE_TRACE_KERNEL_REPEAT` 为空且 kernel name 已设置时脚本使用 `-1`；`repeat < 0` 表示不限 repetition，`repeat >= 0` 指定 repetition。
  - 切换 `CYCLE_TRACE_KERNEL_NAME` 会改变 scope：同一 run 目录旧的命令级 CycleTrace/mcProfiler/pipeline/report 默认不能复用，只有 mcTracer `tracer_out.json` 可复用；同名 kernel 多 occurrence 需 `split-usecases` 生成 per-usecase 报告。
- **报告门**（`trace_report/report_check.py:208-222`）：当 `metrics_all collection_scope.cycle_trace_kernel_filter_enabled` 为 true 时，报告必须包含三个 marker：`Performance scope: CycleTrace single-kernel filter enabled`、`CycleTrace target kernel: \`<kernel_name>\``、`Scope note:`，缺任一即 ValueError；`check_report` 还要求 `REPORT_<tag>.md`、`analysis/metrics_all_<tag>.json`、`analysis/metrics_key_<tag>.json`、`analysis/digest_<tag>.md` 存在且 manifest ok。
- **source-latency actionability**（`trace_report/render.py:191-216`）：没有 top source line → 仅作 coverage boundary，不得据此选源码编辑目标；`modeled_source_mapped_cycle_share_pct` ≥70% → `high`（可指导首个源码级编辑目标）；≥30% → `medium`（可排序候选源码行，但诊断方向仍看 aggregate metrics）；<30% → `low`（仅 localization hint，多数 modeled cycles 未映射到用户源码）。
- **指标派生门（阈值/公式来自原子 parsers.py）**：
  - 常量 `C500_AP_COUNT=104`、`C500_VL1_BYTES_PER_CYCLE_PER_AP=128`、`C500_L2C_BYTES_PER_CYCLE=4096`；
  - `peak_trans_tflops=MAX_Flops_base*16`、`peak_fma_tflops=*128`、`peak_mma_fp16_tflops=*2048`、`peak_int8_tflops=*4096`；
  - `vl1_peak_bandwidth_gbs=104*128*core_clk`、`l2c_peak_bandwidth_gbs=4096*core_clk`；`vl1_effective_bandwidth_gbs=case_flops*1000/case_VL1_I`（L2C 同理）；`vl1_usage_pct=pct(effective,peak)`；`hbm_usage_pct=pct(case_bandwith,MAX_Bandwith)`；
  - 手算例子：`core_clk=1.125` GHz 时 `vl1_peak=104*128*1.125=14976 GB/s`、`l2c_peak=4096*1.125=4608 GB/s`；`MAX_Flops_base=1.0` 时 `peak_fma=128 TFLOPS`、`peak_mma_fp16=2048 TFLOPS`（均为公式示例，不是本卡实测）。`derivation_note` 明确：峰值用 mcProfiler `MAX_Flops_base`、HBM usage 用 `MAX_Bandwith`，VL1/L2C usage 用 C500 架构常量与 `core_clk` 复现图例；gap 字段是经验 headroom，不是独立硬件计数器。

## 固定副本与证据边界

- 本卡固定引用原子技能副本路径 `metax_atomic_skills/skills/trace-report/references/`（`09-error-troubleshooting.md` 1281 行，含 `TR-COL-016` 详情；`12-cycle-trace-options.md`、`02-collection.md`、`trace_report/{report_check.py,render.py,parsers.py}`）。顶层 `trace-report/reference/09-error-troubleshooting.md` 是 84 行表且没有 `TR-COL-016`（已核对），两副本行号/内容不可混用；写卡引用 trace-report 时固定副本并记录 SHA-256/行段。
- 全部来源登记于 `sources/evidence/agent4kernel-gemm/manifest.tsv`（含 SHA-256 与逻辑行数）；未在 C500 上运行这些脚本或采集 trace/report；所有规则、阈值、bug 均为源仓文档/源码静态阅读结果，不构成硬件测量或平台支持结论。
- 源文档中的容器名、模型路径、工具绝对路径、账号/凭据等环境特定或敏感信息未复制；需要时在目标环境按实际路径确认。

## 相关卡与参考

- [vllm-gemm-op-profiling-csv](../../../inference/vllm/guides/vllm-gemm-op-profiling-csv.md)
- [maca-torch-profiler-category-patterns](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)
- [vllm-gemm-optimization-loop](../guides/vllm-gemm-optimization-loop.md)
- [gemm-kernel-harness-contract](../guides/gemm-kernel-harness-contract.md)
- [out-of-tree-gemm-plugin-writeback](../../../inference/vllm/guides/out-of-tree-gemm-plugin-writeback.md)
- [mctlass-observable-names-in-consumers-and-profilers](../../../kernel/mctlass/guides/mctlass-observable-names-in-consumers-and-profilers.md)
- 辅助说明（非源仓原文、未被 manifest 观测，不作为技术依据）：[sources/evidence/agent4kernel-gemm/README.md](../../../../sources/evidence/agent4kernel-gemm/README.md)
