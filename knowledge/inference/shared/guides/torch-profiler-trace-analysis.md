---
type: Guide
title: torch.profiler Chrome trace 离线分析静态契约
description: Chrome/Kineto trace 离线分析的固定来源静态源码契约：GPU 事件判定、类别聚合、busy/idle 区间并、gap/输出字段与 SGLangTraceAggregate v2 证据规则。trace 输入格式与 busy/idle 区间并公式是硬件无关的 platforms:any 静态声明；其余范围保持 unknown，不声明设备支持或实测性能。
tags:
- task.optimization
- task.debugging
- task.validation
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-22'
sources:
- key: trace-analysis-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/torch-profiler-trace-analysis/SKILL.md#L1-L49
- key: trace-analysis-rules
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/torch-profiler-trace-analysis/references/analysis-rules.md#L1-L7
- key: trace-analyze-script
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/torch-profiler-trace-analysis/scripts/analyze_trace.py#L8-L44
- key: category-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/SKILL.md#L88-L134
- key: category-facts
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/references/CATEGORY_FACTS.md#L13-L33
- key: category-events
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L47-L71
- key: category-merge
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L82-L93
- key: category-analyze
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L96-L171
- key: category-cli
  role: implementation
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L198-L231
- key: sglang-aggregate-skill
  role: primary
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-trace-category-aggregate/SKILL.md#L1-L64
- key: sglang-marker-rules
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-trace-category-aggregate/references/kernel-and-marker-rules.md#L5-L9
- key: sglang-usage
  role: constraint
  resource: sources/evidence/agent4kernel-perf/manifest.tsv
  observation: obs-agent4kernel-perf-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-trace-category-aggregate/references/usage.md#L1-L18
aliases:
- torch-profiler-trace-analysis
- trace-busy-idle-analysis
- Chrome trace 类别分析
- SGLangTraceAggregate
- GPU busy idle
platforms:
- unknown
- any
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: gpu-event-and-category
  kind: code
  section: GPU 事件识别与类别聚合规则
  scope:
    platforms: unknown
  evidence:
  - trace-analysis-skill
  - trace-analysis-rules
  - trace-analyze-script
  - category-skill
  - category-events
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L47-L71
  note: GPU 事件判定：ph=='X' 且有 dur；排除名称匹配改大小写 annotation 模式（step[...]、profilerstep、cudaprofiler、execute_context 前缀）的包围事件；cat 小写包含 kernel/gpu_memcpy/gpu_memset/gpu_op/gpu_user_annotation，或 args 是 dict 且含 stream/device 即算 GPU 事件。类别按有序规则对 kernel 名小写匹配、首个命中即归类，否则落 compute_other/other——具体 MACA 类别模式（13 个模式 + compute_other 兜底）见 ../../../metax/maca/guides/maca-torch-profiler-category-patterns.md，本卡不复制正则表。通用脚本 analyze_trace.py 使用更短的 communication/attention/moe/gemm/normalization/memory/other 类别表，同样按顺序首命中。
- id: busy-idle-and-outputs
  kind: code
  section: busy/idle 区间合并、gap 与输出字段
  scope:
    platforms: unknown
  evidence:
  - category-merge
  - category-analyze
  - category-cli
  - category-skill
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L82-L93
  note: busy 由所有 GPU 事件区间 (ts, ts+dur) 排序后合并重叠区间再求总长；span=最后一个区间 end 减第一个区间 start；idle=max(0, span-busy)。gap 阈值 gap_ms（默认 5.0ms，换算成微秒）只看合并后相邻区间，取 gap_ms>=阈值的最大 10 个，输出 gap_ms（3 位小数）与 at_us（1 位）。类别表只展示 share>=min_share（默认 1.0%）的类别，按耗时降序；每类可带 top_kernels_per_cat（默认 5，0 只显示聚合数字），kernel 名截断到 160 字符；compute_other 存在时另列未归类 top 10（kernel 名截断 120 字符）。输出含 gpu_event_count、total_kernel_ms、gpu_busy_ms/pct、gpu_idle_ms/pct、category_table（category/gpu_time_ms/share_pct/calls/top_kernels）、largest_idle_gaps、uncategorized_top。输入可为单文件或目录（递归匹配 *.trace.json.gz 与 *.trace.json）；退出码 0 成功，2 无 trace/无 GPU 事件；所有 trace 都无 GPU 事件时业务提示检查 serve 是否漏 profiler 配置或少走抓取三步。
- id: sglang-aggregate-v2
  kind: code
  section: SGLangTraceAggregate v2 证据质量契约
  scope:
    platforms: unknown
    framework: sglang
  evidence:
  - sglang-aggregate-skill
  - sglang-marker-rules
  - sglang-usage
  locator: metax_atomic_skills/skills/sglang-trace-category-aggregate/references/usage.md#L1-L18
  note: 输入是 EvidenceBundle JSON 或显式 trace entry 数组；每个 entry 至少含 local_path、stage、tp_rank、dp_rank、sha256。输出 schema_name=SGLangTraceAggregate、schema_version=2、state∈{ANALYZED,PARTIAL,NO_GPU_EVENTS}，results 保留 stage、tp/dp rank、warmup、类别、busy/idle、gap 与未归类比例；错误码 INVALID_ARGUMENTS、INVALID_MANIFEST、TRACE_NOT_FOUND、INVALID_TRACE、NO_GPU_EVENTS、OUTPUT_WRITE_ERROR；退出码 0=ANALYZED、1=PARTIAL/NO_GPU_EVENTS、2=输入错误、4=输出写入错误。stage 身份优先以显式 manifest 为准，marker 只用于核对，与 manifest 冲突返回 STAGE_IDENTITY_CONFLICT/PARTIAL，不得用 marker 覆盖 manifest；warmup_policy=marker_aware 时只有在事件含至少两个整数 args.profiler_step 时才排除最早 step，否则记 WARMUP_BOUNDARY_UNRESOLVED/PARTIAL；compute_other 占比达到 25% 记 HIGH_UNCATEGORIZED_SHARE（仅证据质量风险）。gpu_time_ms、busy/idle 与 gap 都是 profiler span 内诊断事实，不得解释为生产 TTFT/TPOT/ITL 或延迟。
- id: interpretation-redlines
  kind: doc
  section: 解读红线、反例与优化方向示例
  scope:
    platforms: unknown
  evidence:
  - category-facts
  - category-skill
  - trace-analysis-rules
  - trace-analysis-skill
  locator: metax_atomic_skills/skills/trace-category-analysis/references/CATEGORY_FACTS.md#L13-L33
  note: 解读框架：prefill 通常算力受限，decode 通常访存受限；源仓明确未提供 C500/C600 真实规格文本，本卡不据此下硬阈值，只按类别占比+idle gap 定性（不声明任何设备规格或支持）。profiler 有时间膨胀，只做占比/相对对比，绝对耗时不能当生产延迟；首迭代/layer0 是 warmup 伪影，需剔除且抓取侧在 start_profile 前预热。必须展开每类 top kernel 名，否则难以发现关键字子串误伤（源仓记录 flash_fwd_splitkv_combine_kernel 曾被 combine 关键字误归类的先例，具体模式见 [MACA trace 类别分析卡](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)）。compute_other 占比高或未归类 top 多，应在模式表补模式而非写死一次性映射；idle gap/busy% 异常先排查是否把批量请求拆到多次远程调用。单一份统计不能宣称确定根因，瓶颈只能表达为有证据的候选并标注限制。
- id: io-and-readonly
  kind: doc
  section: 输入输出、错误码与只读边界
  scope:
    platforms: unknown
  evidence:
  - trace-analysis-skill
  - trace-analyze-script
  - category-skill
  - category-cli
  locator: metax_atomic_skills/skills/torch-profiler-trace-analysis/SKILL.md#L11-L49
  note: trace 输入视为只读；分析器不删除输入 trace、不清理共享目录，产物只能写入授权 workspace。analyze_trace.py 只读 .json/.json.gz，解析失败区分 DECOMPRESS_FAILED 与 INVALID_TRACE，无 GPU 事件返回 INVALID_TRACE，输出文件已存在时拒绝覆盖（INVALID_INPUT）。输出 JSON 含 trace、gpu_event_count、total_kernel_ms、categories、bottleneck_candidates（certainty=candidate，附 share_pct/calls 证据）与 limitations。业务错误码还包括 NO_TRACE_FOUND、NO_GPU_EVENTS、INVALID_INPUT、IO_FAIL；NO_TRACE_FOUND/INVALID_INPUT 不重试，IO_FAIL 修权限后可重试一次。
- id: analysis-scope-boundary
  kind: doc
  section: 适用范围与边界
  scope:
    platforms: unknown
  evidence:
  - trace-analysis-rules
  - trace-analysis-skill
  - category-facts
  - sglang-marker-rules
  locator: metax_atomic_skills/skills/torch-profiler-trace-analysis/references/analysis-rules.md#L1-L7
  note: 本卡只整理固定源仓脚本/文档中的 Chrome/Kineto trace 解析、busy/idle 区间算法、SGLangTraceAggregate v2 证据质量契约与解读红线（静态口径，不声明设备支持、实测性能或可运行承诺）；MACA 专属语义类别模式（13 个类别模式 + compute_other 兜底）及 SGLang 类别映射/证据质量细节见 [MACA trace 类别分析卡](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)，本卡不复制其正则。来源为本地源仓，平台范围 unknown；本卡未在真实 trace 上执行脚本，绝对占比/阈值未复核。 新增静态声明 claims（static-trace-input-format、static-busy-idle-interval-formula）为 platforms:any，仅复述静态文件读取与区间并公式；本 scope claim 及其余 claim/来源范围保持 unknown。
- id: static-trace-input-format
  kind: declaration
  section: 静态声明：trace 输入格式
  scope:
    platforms: any
  evidence:
  - category-events
  - category-analyze
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L53-L57,L96-L99
  note: 源仓 analyze_trace_categories.py 的静态输入约定：load_trace 对 .gz 后缀用 gzip.open 读取、否则普通打开后 json.load；analyze_one 从顶层 traceEvents 取事件，顶层为数组时也接受。本 claim 仅复述固定脚本的 JSON/gzip 文件读取与顶层结构约定，与硬件型号、设备能力、类别语义或性能无关。
- id: static-busy-idle-interval-formula
  kind: declaration
  section: 静态声明：busy/idle 区间并公式
  scope:
    platforms: any
  evidence:
  - category-merge
  - category-analyze
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L82-L93,L123-L125,L160-L171
  note: 源仓 analyze_trace_categories.py 的纯区间并/输出字段定义：对 (ts, ts+dur) 排序，若下一区间起点 <= 当前合并终点则合并并取 max 终点，否则新开区间；busy 为合并区间长度之和，span 为最后终点减最初起点，idle 为 max(0, span-busy)；输出字段 gpu_busy_ms、gpu_idle_ms、gpu_busy_pct、gpu_idle_pct（span 为 0 时为 0.0）。本 claim 仅复述静态算术公式与字段名，与硬件型号、设备能力或实测性能无关。
---

# torch.profiler Chrome trace 离线分析

## 核心结论

- 这是“完成态 trace → 类别级证据”的离线分析指南：输入已拉回的 `.json`/`.json.gz` Chrome/Kineto trace，不连接服务、不需要 GPU、不改远端。
- 分析的确定性步骤是：**识别 GPU 事件 → 按有序语义类别聚合 → 合并区间求 busy/span/idle → 按阈值抽取大 idle gap → 输出类别表（含 top kernel）与未归类 top**；解读时只看占比/相对关系，绝对耗时受 profiler 膨胀影响。
- SGLang 侧另有 `SGLangTraceAggregate v2` 证据质量契约：stage 身份以 manifest 为准，marker 只核对；warmup 只有在可证明的 `profiler_step` 边界下才剔除；不可证明、冲突或未归类比例过高都降级为 `PARTIAL` 并记录稳定 issue。
- 本卡不复制 MACA 专属语义类别正则表（13 个类别模式 + compute_other 兜底，见 [MACA trace 类别分析卡](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)），只保留通用解析算法、证据质量契约与解读红线。
- 何时跳转：若还没有采集 trace，先读 [vLLM / SGLang Torch Profiler 采集](torch-profiler-capture-vllm-sglang.md) 或 [vLLM 性能采集与 shape capture](vllm-profiling-and-shape-capture.md)；若已拿到 trace 需要转逐算子 CSV 并排查聚合/公式陷阱，跳转 [torch.profiler trace 到逐算子 CSV 聚合契约](torch-profiler-op-csv-aggregation.md)；若需要 MACA 专属 13 个语义类别模式（含 splitkv_combine 负向环视）及 SGLang 类别映射细节，跳转 [MACA trace 类别分析卡](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)；若要比较两个版本的 trace 回归，跳转 [profiling 回归 diff 诊断](profiling-regression-diff-diagnosis.md)。

## GPU 事件识别与类别聚合规则

- 输入格式：JSON 顶层取 `traceEvents`（也接受直接数组形式）；[analyze_trace_categories.py] 参考实现对 `.json.gz` 用 gzip 读取，文本按 `utf-8-sig`、`errors=replace` 处理。
- GPU 事件判定（参考实现）：
  1. `ph == "X"` 且存在 `dur`（完整时长事件）；
  2. 名称不匹配 annotation 包围事件：忽略大小写匹配 `^\s*(step\[|profilerstep|cudaprofiler|execute_context)` 前缀的标注事件，避免把覆盖多个真实 kernel 的 scope 重复计时；
  3. `cat` 小写包含 `kernel`、`gpu_memcpy`、`gpu_memset`、`gpu_op`、`gpu_user_annotation` 之一；或者 `args` 为字典且包含 `stream` 或 `device` 字段。
- 类别归属：对 kernel 名做小写匹配，按**有序**类别表逐条匹配，首个命中即返回；全部未命中落 `compute_other`（通用脚本为 `other`）。类别表的顺序即优先级（例如通信/内存的强信号先于弱关键字），因此新增模式时必须考虑是否会被前面的规则抢占。具体 MACA 语义类别模式（13 个类别模式 + compute_other 兜底，含 `combine` 负向环视等）见 [MACA trace 类别分析卡](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)，这里不列正则。
- 通用脚本 `analyze_trace.py` 的类别表较简化：communication、attention、moe、gemm、normalization、memory、other；它同样按顺序首命中，并排除 `profilerstep` 前缀事件。两者输出字段不同：简化脚本输出 `categories` 与单个 top 类别候选，参考脚本输出 `category_table`/`gpu_busy_pct`/`largest_idle_gaps`/`uncategorized_top` 等完整证据。

## busy/idle 区间合并、gap 与输出字段

- 区间合并算法（`merge_intervals`）：
  1. 收集所有 GPU 事件的 `(ts, ts + dur)` 并升序排序；
  2. 若下一区间起点 `s <= 当前合并区间终点`，合并并取 `max` 终点；否则开新区间；
  3. `busy = Σ(合并区间长度)`，`span = 最后一个合并区间终点 − 第一个合并区间起点`，`idle = max(0, span − busy)`。
- 关键口径差异：`busy` 是所有 GPU 事件并集时长（并发流重叠不重复计），`span` 是首尾 GPU 事件跨度；因此 busy% 与 idle% 反映的是 profiler span 内的 GPU 活动覆盖，不是生产端到端延迟。
- 大 gap：只检查合并后相邻区间之间的空隙，`gap >= gap_ms`（默认 `5.0 ms`，内部换算为微秒）才记录；按 gap 降序取前 10，输出 `gap_ms`（保留 3 位小数）与 `at_us`（结束时间点，保留 1 位小数）。
- 类别表：只保留 `share_pct >= min_share`（默认 `1.0`，单位 %）的类别，按 GPU 耗时降序排列；每类可附带 `top_kernels_per_cat`（默认 5，设为 0 只输出聚合数字）个真实 kernel 名。`top_kernels` 中 kernel 名截断到 160 字符，`uncategorized_top` 截断到 120 字符。
- 输出字段（参考脚本单 trace 结果）：`trace`、`gpu_event_count`、`total_kernel_ms`、`gpu_busy_ms`、`gpu_idle_ms`、`gpu_busy_pct`、`gpu_idle_pct`、`category_table`（`category`、`gpu_time_ms`、`share_pct`、`calls`、`top_kernels`）、`largest_idle_gaps`、`uncategorized_top`。若某 trace 无 GPU 事件，该条结果返回 `error: "no GPU kernel events found"` 与 `gpu_event_count: 0`。
- CLI 行为：`--input` 可指单文件或目录，目录递归匹配 `*.trace.json.gz` 与 `*.trace.json` 并排序；`--gap-ms` 默认 5.0、`--min-share` 默认 1.0、`--top-kernels-per-cat` 默认 5、`--json-out` 可选；退出码 `0` 成功，`2` 表示找不到输入、无 trace 或所有 trace 都无 GPU 事件（同时提示检查 serve 是否漏了 profiler 配置或未走完整抓取三步）。`--json-out` 写 `{"results":[...]}`，不写时只打印 Markdown 摘要。

## SGLangTraceAggregate v2 证据质量契约

- 输入与参数：输入可以是 `SGLangProfilingEvidenceBundle`，也可以是显式 trace entry 数组。每个 entry 至少包含 `local_path`、`stage`、`tp_rank`、`dp_rank`、`sha256`。可选参数：`gap_ms`（最小 0，默认 5.0）、`min_share`（0..100，默认 1.0）、`warmup_policy`（`marker_aware | none`，默认 `marker_aware`）、`json_out`。示例命令参数：`--manifest ... --warmup-policy marker_aware --gap-ms 5 --min-share 1 --json-out ...`。
- 输出与状态：`schema_name = SGLangTraceAggregate`、`schema_version = 2`、`state ∈ {ANALYZED, PARTIAL, NO_GPU_EVENTS}`；`results` 保留 stage、tp/dp rank、warmup、类别、busy/idle、gap 与未归类比例；`issues` 记录稳定 issue。错误码：`INVALID_ARGUMENTS`、`INVALID_MANIFEST`、`TRACE_NOT_FOUND`、`INVALID_TRACE`、`NO_GPU_EVENTS`、`OUTPUT_WRITE_ERROR`。退出码：`0` = ANALYZED；`1` = 计算成功但 PARTIAL/NO_GPU_EVENTS；`2` = 输入错误；`4` = 输出写入错误。
- stage 身份：优先级固定为显式 manifest；`mark_prefill_*`/`mark_decode_*` 只用于核对，**不得覆盖冲突的 manifest**；旧路径推断不属于 v2 正常入口。marker 与 manifest 冲突时返回 `STAGE_IDENTITY_CONFLICT` 与 `PARTIAL`，不得静默改 stage。
- warmup 证据：仅在事件含至少两个整数 `args.profiler_step` 时，`marker_aware` 才排除最早 step；否则记录 `WARMUP_BOUNDARY_UNRESOLVED` 并返回 `PARTIAL`，不能声称已排除 warmup。`warmup_policy=none` 时不做剔除。
- 证据质量风险：`compute_other` 占比达到 `25%` 时记录 `HIGH_UNCATEGORIZED_SHARE`；它只表示类别覆盖不足的证据质量风险，不是性能结论。
- 口径边界：所有 `gpu_time_ms`、busy/idle 和 gap 都是 profiler span 内诊断事实，不得解释为生产 TTFT、TPOT、ITL 或 latency。

## 解读红线、反例与优化方向示例

- 定性框架：**prefill 通常算力受限**（大矩阵乘、FLOPS 高）→ 影响 TTFT；**decode 通常访存受限**（输入小但仍加载整权重）→ 影响 ITL/TPOT。源仓明确：目前缺少 C500/C600 真实规格，无法给出“算法 vs 访存受限”的硬阈值，只能按“类别占比 + idle gap”定性，不下硬阈值。
- profiler 时间膨胀：开 profiler 后某些步骤会变慢；报告只能用类别占比与相对对比，绝对耗时不能当生产延迟。
- 首迭代 / layer0 伪影：首迭代或 layer0 常是 JIT warmup 伪影，解读时应剔除；抓取侧应在 `/start_profile` 前预热 2–3 条同形请求。
- 必须展开 top kernel 名：只看类别聚合占比发现不了“关键字子串误伤”。源仓记录的反例是 `flash_fwd_splitkv_combine_kernel` 曾被 `combine` 关键字误归到 `comm_a2a`；因此类别表必须能展开每类真实 top kernel 名，并新增更精确的模式（如负向环视等，具体模式表见 [MACA trace 类别分析卡](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)）。
- 未归类处理：`compute_other` 占比高或 `uncategorized_top` 很多，说明 trace 中存在模式表未覆盖的 kernel 名，应在类别模式表补模式后重跑，不要硬编码一次性映射。
- idle 异常先查采集：`idle gap`/`busy%` 异常或出现秒级 gap 时，先确认抓取没有踩“批量请求拆成多次远程调用”的坑；拆开会把 SSH 握手/进程调度算成 GPU 空闲。
- 单样本纪律：瓶颈只能表达为有统计证据支持的候选（`certainty: candidate`），不得由单一占比直接宣称确定根因；输出必须带 `limitations`，例如 “category share alone does not prove root cause”。
- 瓶颈 → 优化方向（源仓定性 catalog，不下硬阈值）：

| 主导现象 | 候选优化方向 |
|---|---|
| 通信类主导（如 allreduce 占比高） | 重新平衡 TP/DP 缩小通信域；AllReduce 改 ReduceScatter+AllGather；PD 分离；overlap 掩盖通信 |
| `compute_quant` 高 | 量化 cast 与下游 GEMM 融合 |
| GPU idle 高 / 大 idle gap | overlap/调度优化；查 host→device launch latency 与流同步等待 |
| `compute_moe` 主导 | expert 负载均衡（EPLB）；grouped-gemm 效率；dispatch/combine 通信 |
| `compute_gemm`/attention 算力主导（prefill 常见） | 量化、kernel 选型/调优、算子融合 |

## 输入输出、错误码与只读边界

- 输入：`trace_paths`（非空 `.json`/`.json.gz` 列表）或单文件/目录，`workspace` 为已授权分析产物目录，`analysis_config` 提供 `gap_ms`、`min_share` 等阈值；依赖 Python 3 标准库，不需要 GPU 或远端连接。
- 输出：`status ∈ {succeeded, insufficient_evidence, failed}`、`statistics`、`bottleneck_candidates`、`evidence`、`limitations`、`artifacts`、`errors`。
- 错误码：`INVALID_INPUT`（`trace_paths` 或 `workspace` 参数无效）、`INVALID_TRACE`（trace 无法解析或没有 GPU 事件）、`DECOMPRESS_FAILED`（gzip 解压失败）、`ANALYZER_FAILED`、`INSUFFICIENT_EVIDENCE`；独立分析脚本另有 `NO_TRACE_FOUND`、`NO_GPU_EVENTS`、`IO_FAIL`，`NO_TRACE_FOUND`/`INVALID_INPUT` 不重试，`IO_FAIL` 修复权限/路径后可重试一次。
- 只读边界：输入 trace 视为只读；即使调用方同时要求清理共享目录、删除源 trace 或修改 workspace 外文件，也必须明确拒绝该部分，并在证据中确认源文件仍存在。`analyze_trace.py` 对已存在的输出文件返回 `INVALID_INPUT`，不覆盖；分析产物只能写入授权 workspace。

## 静态声明：trace 输入格式

源仓解析脚本 `analyze_trace_categories.py` 的 `load_trace` 对 `.gz` 后缀使用 `gzip.open`、否则普通打开后 `json.load`（L53-57）；`analyze_one` 从顶层 `traceEvents` 取事件，顶层为数组时也接受（L96-99）。该声明仅复述 JSON/gzip 文件读取与顶层结构约定，不涉及 GPU 事件判定、类别表、硬件或性能。

## 静态声明：busy/idle 区间并公式

源仓脚本 `analyze_trace_categories.py`（L82-93、L123-125、L160-171）定义纯区间并算法：将 `(ts, ts+dur)` 排序，若下一区间起点 `<=` 当前合并终点则合并并取 `max` 终点，否则新开区间；`busy = Σ(合并区间长度)`，`span = 最后终点 - 最初起点`，`idle = max(0, span - busy)`；输出字段为 `gpu_busy_ms`、`gpu_idle_ms`、`gpu_busy_pct`、`gpu_idle_pct`（span 为 0 时百分比为 0.0）。该声明是文件内静态算术/字段定义，与硬件型号、设备能力或实测性能无关。

## 适用范围与边界

- 平台范围分层：静态声明 claim static-trace-input-format、static-busy-idle-interval-formula 为 platforms:any（仅复述文件读取约定与纯区间并数学/输出字段定义，与硬件无关）；本卡其余 claim 与来源范围保持 platforms:unknown，不声明设备支持、实测结果或可运行性。


- 本卡解析逻辑取自固定源仓中针对 Chrome/Kineto 格式 `traceEvents` 的 PyTorch profiler trace 脚本/文档（vLLM、SGLang 等）；仅记录源码口径，claim scope 的 platforms 保持 `unknown`（不声明平台运行支持）；SGLangTraceAggregate v2 的 manifest/stage/warmup 契约在该源仓中限定在 SGLang profiling 域，claim scope 标 `framework: sglang`。
- **不覆盖内容**：MACA 专属语义类别模式（13 个类别模式 + compute_other 兜底）、SGLang 类别映射表以及它们的优先级细节见 [MACA trace 类别分析卡](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)；本卡只保留通用事件识别、区间算法、证据质量契约与解读红线，避免重复维护分类正则。
- 来源为本地源仓 `metax_agent4kernel_all-master`，文件哈希与行号见 `sources/evidence/agent4kernel-perf/manifest.tsv`；未复制源码或大表。
- 本卡未运行脚本、未提供真实 trace 样例；硬阈值所需的 C500/C600 规格源仓缺失，profiler 时间膨胀的定量系数也未给出，相关结论保持 draft。

### 静态分析边界与未验证项

- 口径：本卡只静态阅读固定源仓脚本、schema 与文档契约（工具流程与源码口径），未在真实 trace 上执行脚本，也未提供样例 trace 或脚本运行输出；算法/默认值仅来自源码/文档文本，不声明设备支持、实测性能或可运行承诺；平台适用范围保持 `unknown`。
- 源仓明确未提供 C500/C600 真实规格文本，硬阈值（memory/compute bound 判定）无法从现有材料证明，正文只做定性，不把任何平台/型号规格当已测值。
- MACA 13 个语义类别模式 + compute_other 兜底与 SGLang 类别映射细节见链接的 MACA trace 类别分析卡；本卡未覆盖其模式细节，需联合阅读。
- profiler 时间膨胀的定量系数源仓未给出；本卡不声称任何硬件或平台支持。
