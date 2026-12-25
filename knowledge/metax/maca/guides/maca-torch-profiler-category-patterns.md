---
type: Guide
title: Torch Profiler trace 离线分析（MACA-portable）：GPU 事件、语义类别表、busy/idle 与 idle gap
description: MetaX/MACA 侧 trace 类别分析规则：Chrome/Kineto trace 的 GPU 事件判定与 annotation 排除、14 类 MACA 语义类别模式（含 splitkv_combine 负向环视）、busy/idle/gap 计算、SGLangAggregate v2 的 manifest/stage/warmup 与证据质量规则；附手算示例、反例与源仓证据边界。
tags:
- task.optimization
- task.debugging
- task.validation
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: trace-skill-service
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/SKILL.md#L10-L71
  role: reference
- key: trace-skill-exec
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/SKILL.md#L88-L134
  role: reference
- key: category-facts
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/references/CATEGORY_FACTS.md#L1-L33
  role: reference
- key: trace-script-patterns
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L26-L50
  role: implementation
- key: trace-script-analyze
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L60-L171
  role: implementation
- key: trace-script-cli
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L174-L231
  role: implementation
- key: torch-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/torch-profiler-trace-analysis/SKILL.md#L1-L49
  role: reference
- key: torch-rules
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/torch-profiler-trace-analysis/references/analysis-rules.md#L1-L7
  role: reference
- key: torch-script
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/torch-profiler-trace-analysis/scripts/analyze_trace.py#L6-L44
  role: implementation
- key: sgl-skill
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-trace-category-aggregate/SKILL.md#L1-L64
  role: reference
- key: sgl-rules
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-trace-category-aggregate/references/kernel-and-marker-rules.md#L1-L9
  role: reference
- key: sgl-usage
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-trace-category-aggregate/references/usage.md#L1-L18
  role: reference
aliases:
- maca-torch-profiler-category-patterns
- MACA trace 类别表
- torch profiler busy idle idle gap
- SGLangTraceAggregate
- splitkv_combine trace 类别误伤
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: gpu-event-filter-and-annotation
  kind: code
  section: GPU 事件筛选与 annotation 排除
  scope:
    platforms:
    - c500
  evidence:
  - trace-script-patterns
  - trace-script-analyze
  - torch-rules
  - torch-script
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L60-L71
  note: analyze_trace_categories.py 的 GPU 事件判定：ph=X 且含 dur，排除 annotation/CPU 名称，并要求 cat 或 args 满足 kernel/stream/device 条件；具体正则与两版分析器差异见正文。
- id: category-priority-and-patterns
  kind: code
  section: 语义类别优先级与模式
  scope:
    platforms:
    - c500
  evidence:
  - category-facts
  - trace-script-patterns
  - sgl-rules
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L31-L45
  note: CATEGORY_PATTERNS 按固定优先级将 kernel 名归入 14 类 MACA 语义类别（含 comm_a2a 的 (?<!splitkv_)combine），未命中归 compute_other；类别名为 MACA backend 层模式，与框架无关。
- id: busy-idle-and-gap-math
  kind: code
  section: busy/idle、idle gap 与类别表计算
  scope:
    platforms:
    - c500
  evidence:
  - trace-script-analyze
  - trace-script-cli
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L82-L171
  note: busy/idle/gap 计算：合并 GPU 事件区间后求 busy、span、idle，按 gap_ms 阈值取前 10 个 gap，并按 min_share 生成类别与 top kernel 表；公式与手算例见正文。
- id: cli-errors-doc-vs-code
  kind: doc
  section: CLI、错误码与文档/实现差异
  scope:
    platforms:
    - c500
  evidence:
  - trace-skill-service
  - trace-skill-exec
  - trace-script-cli
  locator: metax_atomic_skills/skills/trace-category-analysis/SKILL.md#L10-L71
  note: CLI 参数、退出码与 SKILL 文档错误码的差异：脚本不输出结构化错误码字段，负数 top_kernels_per_cat 按 0 处理，json_out 写 {"results":[...]}；详见正文。
- id: torch-analysis-variant
  kind: code
  section: 简化分析器差异（torch-profiler-trace-analysis）
  scope:
    platforms:
    - c500
  evidence:
  - torch-skill
  - torch-rules
  - torch-script
  locator: metax_atomic_skills/skills/torch-profiler-trace-analysis/scripts/analyze_trace.py#L6-L44
  note: torch-profiler-trace-analysis 简化分析器：仅 6 类模式、无 splitkv 负向环视，输出 bottleneck candidate 与 limitations；解析失败输出 status=failed/退出码 2，且不覆盖已有 JSON。
- id: sglang-aggregate-v2
  kind: doc
  section: SGLangAggregate v2 规则
  scope:
    platforms:
    - c500
  evidence:
  - sgl-skill
  - sgl-rules
  - sgl-usage
  locator: metax_atomic_skills/skills/sglang-trace-category-aggregate/SKILL.md#L1-L64
  note: SGLangAggregate v2 证据质量规则：manifest 必填，stage 以 manifest 为准，marker 只核对，warmup 需至少两个整数 profiler_step，compute_other≥25% 记 HIGH_UNCATEGORIZED_SHARE，退出码 0/1/2/4。
- id: interpretation-redlines
  kind: doc
  section: 解读框架与红线
  scope:
    platforms:
    - c500
  evidence:
  - category-facts
  - trace-skill-exec
  - sgl-rules
  locator: metax_atomic_skills/skills/trace-category-analysis/references/CATEGORY_FACTS.md#L13-L33
  note: 解读框架与红线：Prefill 偏算力、Decode 偏访存；缺 C500/C600 规格时不设硬阈值，profiler 耗时只做占比/相对比较，剔除 warmup 伪影，展开 top kernel 名并检查 idle gap。
- id: scope-evidence-boundary
  kind: doc
  section: 适用范围与证据边界
  scope:
    platforms:
    - c500
  evidence:
  - category-facts
  - trace-script-patterns
  - sgl-rules
  locator: metax_atomic_skills/skills/trace-category-analysis/references/CATEGORY_FACTS.md#L1-L11
  note: 来源为 trace-category-analysis、torch-profiler-trace-analysis 与 sglang-trace-category-aggregate 的文档/脚本静态切片；源文只在真实 C500 trace 验证模式，本卡 scope 标为 c500，不外推其他型号，未运行脚本。
---
# Torch Profiler trace 离线分析（MACA-portable）：GPU 事件、语义类别表、busy/idle 与 idle gap

## 核心结论

- 本卡只整理离线 trace 解析规则：`trace-category-analysis`、`torch-profiler-trace-analysis` 与 `sglang-trace-category-aggregate` 三套脚本的 GPU 事件筛选、语义类别优先级、busy/idle/gap 计算与 SGLangAggregate v2 证据门。
- 主脚本 `analyze_trace_categories.py` 按 14 类有序正则归类（`comm_a2a` 的 `(?<!splitkv_)combine` 防 `flash_fwd_splitkv_combine` 误伤），未命中落 `compute_other`；`gpu_time_ms`/busy/idle/gap 是 profiler span 诊断值，不等于生产延迟。
- 源文只在真实 C500 trace 验证类别模式，本卡 scope 按 `c500` 记录；脚本未在设备上运行验证。需要把类别规则接入 trace-report/CSV 排障流程时跳转 [profiler-gemm-shape-and-trace-gates](../../../kernel/shared/runbooks/profiler-gemm-shape-and-trace-gates.md)，需要核对 vLLM-MetaX profiler CSV 时跳转 [vllm-gemm-op-profiling-csv](../../../inference/vllm/guides/vllm-gemm-op-profiling-csv.md)。

## 适用范围与证据边界

- 本卡整理源仓 `metax_atomic_skills/skills/` 中三份离线 trace 分析 skill（`trace-category-analysis`、`torch-profiler-trace-analysis`、`sglang-trace-category-aggregate`）的**解析规则、类别表与证据质量门**；不采集 trace、不启动服务、不连接 GPU/远端。
- 类别名是 MACA backend 层的命名模式（`mccl` / `mcblas` / `mctlass` / `coplib` 等），与 trace 由 SGLang 还是 vLLM 产出无关；源文只声明“已在真实 C500 trace 上验证”，未提供其他型号的 trace 验证记录，也没有硬件规格阈值或性能结论；本卡平台 scope 按 `c500` 记录，不外推其他型号。
- 本卡使用 `sources/evidence/agent4kernel-gemm/manifest.tsv` 登记的相对路径与行段。不复制脚本源码，只记录规则、参数、公式与例子。

## GPU 事件筛选与 annotation 排除

主脚本 `trace-category-analysis/scripts/analyze_trace_categories.py` 的 `is_gpu_event`（源码 `:47-71`）：

1. 只接受 `ph == "X"` 且带 `dur` 的事件。
2. 名称匹配 `^\s*(step\[|profilerstep|cudaprofiler|execute_context)`（忽略大小写）的 annotation 直接排除，避免把包住多个 kernel 的 profiler scope 重复计时。
3. 分类条件（任一成立）：`cat` 小写后包含 `kernel` / `gpu_memcpy` / `gpu_memset` / `gpu_op` / `gpu_user_annotation`；或 `args` 是 dict 且含 `stream` 或 `device` 键。

**反例/差异**：简化版 `torch-profiler-trace-analysis/scripts/analyze_trace.py` 的事件判定是 `cat` 含 `kernel`/`gpu` 或 `args` 含 `stream`/`device`，且只排除 `name.lower().startswith("profilerstep")`。因此同一个 `cat="gpu_memcpy"` 事件两版都会收，但 `cat="UserAnnotation"`/`ProfilerStep#1`/`ExecuteContext` 等 annotation 的排除范围不同；混用两套结果前要说明用的哪一个脚本。

## 语义类别优先级与模式

分类按 `CATEGORY_PATTERNS` 自上而下、命中即返回；未命中落 `compute_other`（源码 `:31-45,74-79`）。完整顺序：

1. `comm_allreduce` — `all[_-]?reduce|allreduce|cross_device_reduce`
2. `comm_allgather` — `all[_-]?gather|allgather`
3. `comm_reducescatter` — `reduce[_-]?scatter|reducescatter`
4. `comm_a2a` — `all[_-]?to[_-]?all|alltoall|\ba2a\b|dispatch|(?<!splitkv_)combine`
5. `compute_moe` — `moe|expert|grouped[_-]?gemm|fused[_-]?expert|router|topk|_reduce_grouped|routing`
6. `compute_attention_mla` — `mla|multi.?latent|flashmla|flash[_-]?mla`
7. `compute_attention` — `attn|attention|flash|fmha|paged|softmax|_fwd_kernel|rope|rotary`
8. `compute_norm` — `rms[_-]?norm|layer[_-]?norm|\bnorm\b|rmsnorm`
9. `compute_activation` — `silu|gelu|swiglu|geglu|act_and_mul|activation`
10. `compute_quant` — `quant|dequant|cast_to_fp8|cast_to_int8`
11. `compute_gemm` — `gemm|gemv|matmul|\bmm\b|cutlass|cublas|nvjet|addmm|linear|tinygemm|_matmul|mcblas|mctlass`
12. `compute_elementwise` — `elementwise|\badd\b|\bmul\b|cast|direct_copy`
13. `memory_ops` — `memcpy|memset|\bcopy_\b`

**手算归类例子**（均按小写名称与顺序匹配）：

| kernel 名（小写） | 命中规则 | 类别 | 说明 |
|---|---|---|---|
| `flash_fwd_splitkv_combine_kernel` | `comm_a2a` 的 `combine` 带负向环视 `(?<!splitkv_)` 失败；随后 `flash` 命中 `compute_attention` | `compute_attention` | 若不加负向环视会被误归 `comm_a2a`（CATEGORY_FACTS 明确记录的历史误伤） |
| `mctlass__w8a8_scaled_mm` | `compute_quant` 要求名称含 `quant`，本例不命中；`compute_gemm` 命中 `mctlass` 与 `gemm` | `compute_gemm` | `mctlass` 前缀落入 GEMM |
| `b16gemvt_kernel` | `compute_gemm` 命中 `gemv` | `compute_gemm` | decode batch=1 时 GEMM 退化为 GEMV 的先例 |
| `fused_moe_kernel` | `compute_moe` 命中 `moe` | `compute_moe` | 优先于后续类别 |
| `silu_and_mul_quant` | `compute_activation` 命中 `silu`，早于 `compute_quant` | `compute_activation` | 说明顺序决定边界 |
| `all_reduce_sum` | `comm_allreduce` 命中 `all_reduce` | `comm_allreduce` | 通信优先 |

**注意**：`compute_gemm` 同时包含 `mcblas` / `mctlass` 等 MACA 名称，也保留 `cublas` / `cutlass` 等来自既有脚本的正则分支；本卡不据此推断实际调用哪条后端，只描述分类器命中结果。SGLangAggregate 的类别 token 说明（`sgl-rules :3`）同样列出 `mccl`/`mcblas`/`mctlass` 等 MACA token，引用时以各脚本自身正则为准。

## busy/idle、idle gap 与类别表计算

计算逻辑（源码 `:82-171`）与参数（`:198-231`）：

- 对每个 GPU 事件取 `(ts, ts + dur)`（单位 us），排序后合并重叠/相邻区间（`s <= 当前 end` 即合并）。
- `busy_us = Σ 合并区间长度`；`span_us = 最后合并区间 end − 第一个合并区间 start`；`idle_us = max(0, span_us − busy_us)`。
- `gpu_busy_pct = 100 × busy_us / span_us`、`gpu_idle_pct = 100 × idle_us / span_us`（`span_us == 0` 时都输出 0.0）。
- **手算例子**：三个 GPU 事件 `[0,10] us`、`[5,15] us`、`[20,25] us` → 合并为 `[0,15]`、`[20,25]`；`busy=20 us`，`span=25 us`，`idle=5 us`，busy 80.0%、idle 20.0%。相邻合并区间的间隙只有 `20−15=5 us = 0.005 ms`，低于默认 `gap_ms=5.0`（5000 us），因此 `largest_idle_gaps` 为空；若把阈值设为 `--gap-ms 0.005` 才会记录 `gap_ms=0.005 @ at_us=15.0`。
- `largest_idle_gaps` 只统计相邻合并区间间隙 `>= gap_ms*1000` us 的项，按 gap 从大到小取前 10。
- 类别表只列 `100 × 类别耗时 / total_kernel_us >= min_share`（默认 `1.0%`），按耗时降序；每类带 `gpu_time_ms`、`share_pct`（1 位小数）、`calls` 与 `top_kernels`（`top_kernels_per_cat` 默认 5，>0 时生效，kernel 名截断到 160 字符）。
- `compute_other` 有耗时时输出 `uncategorized_top`：该类中耗时前 10 的 kernel 名（截断 120 字符）与调用次数，用于回补 `CATEGORY_PATTERNS`。

## CLI、错误码与文档/实现差异

- 输入：单个 `.json` / `.json.gz` trace 或目录；目录只递归匹配 `*.trace.json.gz` 与 `*.trace.json`。
- 默认参数：`--gap-ms 5.0`、`--min-share 1.0`、`--top-kernels-per-cat 5`、`--json-out` 可选；脚本只用 Python 标准库（`gzip/json/re/sys/pathlib/argparse`），不依赖 GPU/网络。
- 退出码：正常返回 0；路径不存在、目录无匹配 trace、或所有 trace 都没有 GPU 事件返回 2；参数解析错误由 argparse 返回 2。`--json-out` 写入结构化 `{"results":[...]}`（即使全无 GPU 事件也写）。
- **文档与实现差异**：SKILL 的 Service Definition 列了 `NO_TRACE_FOUND` / `NO_GPU_EVENTS` / `INVALID_INPUT` / `IO_FAIL` 错误码与 `INVALID_INPUT` 对负数 `top_kernels_per_cat` 的拒绝，但脚本只会打印错误文本并返回 2，并不输出结构化 `errors` 字段；负数 `top_kernels_per_cat` 会被当作 `<=0` 处理（不列 top kernels），不会报错；`IO_FAIL` 没有专门捕获。依赖这些错误码做自动判定的调用方应以脚本实现为准或先修脚本，不要按 SKILL 文档假定。`SKILL` 还写 timeout_ms=120000，但脚本本身没有超时控制，超时由外部执行器负责。

## 简化分析器差异（torch-profiler-trace-analysis）

- 该 skill 的脚本 `analyze_trace.py` 只有 6 个类别：`communication`、`attention`、`moe`、`gemm`、`normalization`、`memory`（正则 `:6`），没有 `compute_quant`/`compute_activation`/`compute_elementwise` 等细分，也没有 `splitkv_combine` 负向环视。
- 它把最大类别作为 `bottleneck_candidates`（`certainty: "candidate"`），并固定输出 `limitations: ["category share alone does not prove root cause"]`；SKILL 明确“只能把统计支持的现象表达为候选，不得由单一占比直接宣称确定根因”，且输出 `status` 为 `succeeded` / `failed`，写结果前若 `--output` 文件已存在则报 `INVALID_INPUT`，不覆盖已有产物；解析失败或无 GPU 事件时抛 `INVALID_TRACE`/`DECOMPRESS_FAILED`，最终 `status=failed` 并以退出码 2 结束。
- **适用边界**：需要按 MACA 语义类别细分（norm/activation/quant/elementwise、`splitkv_combine` 防误伤）或 SGLang v2 manifest 质量门时，用 `trace-category-analysis` 或 `sglang-trace-category-aggregate`；只需要粗 6 类快速视图或已有候选 JSON 约定时，才用简化脚本。不要把两者的输出 schema、类别名和错误码混用。

## SGLangAggregate v2 规则

`sglang-trace-category-aggregate`（`SKILL.md`、`kernel-and-marker-rules.md`、`usage.md`）：

- 输出顶层：`schema_name=SGLangTraceAggregate`、`schema_version=2`、`state ∈ {ANALYZED, PARTIAL, NO_GPU_EVENTS}`、`results`、`issues`。
- 输入必须是 `SGLangProfilingEvidenceBundle` 或显式 trace entry 数组；每个 entry 至少含 `local_path`、`stage`、`tp_rank`、`dp_rank`、`sha256`（示例占位见 usage `:5-7`，实际路径是调用者输入，不是本卡内容）。
- **Stage 身份**：显式 manifest 优先级最高；`mark_prefill_*` / `mark_decode_*` 只用于核对，marker 与 manifest 冲突时返回 `PARTIAL` 和 `STAGE_IDENTITY_CONFLICT`，不得静默改 stage，也不得用旧路径推断替代 v2 正常入口。
- **Warmup**：`warmup_policy=marker_aware`（默认）只有在事件含至少两个整数 `args.profiler_step` 时才排除最早 step；否则返回 `WARMUP_BOUNDARY_UNRESOLVED` / `UNRESOLVED`，不静默切分、不声称已排除。
- **证据质量**：`compute_other` 占比达到 `25%` 记 `HIGH_UNCATEGORIZED_SHARE`，它只是证据质量风险，不是硬件/性能结论。
- **时间口径**：所有 `gpu_time_ms`、busy/idle 和 gap 都是 profiler span 内的诊断事实，不得解释为生产 TTFT、TPOT、ITL 或 latency。
- 退出码（usage `:20`）：0=`ANALYZED`，1=计算成功但 `PARTIAL`/`NO_GPU_EVENTS`，2=输入错误，4=输出写入错误。参数范围：`gap_ms >= 0`（默认 5.0），`min_share ∈ [0,100]`（默认 1.0），`warmup_policy ∈ {marker_aware, none}`。

## 解读框架与红线

- 解释框架（CATEGORY_FACTS）：**Prefill = 算力受限**（大矩阵乘、FLOPS 高，关注 TTFT）；**Decode = 访存受限**（输入小但仍加载整权重，关注 ITL/TPOT）。因源文明确缺 C500/C600 真实规格，判定“算法受限还是访存受限”不下硬阈值，只用类别占比 + idle gap 定性；三要素是算力/显存/带宽。
- **量化例**：若某个 trace 中 `compute_gemm` 占 60%、`compute_attention` 占 20%，`compute_other` 占 5%，则先看 GEMM/attention 类内 top kernel 名和 calls，再决定是否细化 kernel 选型；若 `compute_other` 达到或超过 25%，应按 SGLang v2 标 `HIGH_UNCATEGORIZED_SHARE` 并先补模式再解读，而不是拿未归类比例直接下结论。
- **红线（SKILL 与 CATEGORY_FACTS）**：profiler 时间膨胀 → 只报占比/相对对比，绝对耗时不作生产延迟；首迭代/layer0 的 JIT warmup 伪影应剔除（抓取侧应在 `/start_profile` 前预热）；必须展开每类 top kernel 名，避免只看聚合占比漏掉关键字子串误伤；idle gap/busy% 需先确认抓取没有把批量请求拆成多次远程调用而产生秒级假 gap；`compute_other` 高时补 `CATEGORY_PATTERNS` 而非硬编一次性映射。
- 瓶颈→候选方向（定性，不设硬阈值）：`comm_allreduce` 高 → TP/DP 再平衡、AllReduce→ReduceScatter+AllGather、PD 分离、overlap；`compute_quant` 高 → 量化 cast 与下游 GEMM 融合；GPU idle 高/大 gap → overlap/调度、查 host→device launch latency 与流同步等待；`compute_moe` 主导 → EPLB、grouped-gemm 效率、dispatch/combine 通信；`compute_gemm`/attention 算力主导（prefill 常见）→ 量化、kernel 选型/调优、算子融合。以上均来自源文档的定性 catalog，不是本卡实测收益。

## 证据与验证边界

- 来源文件与行段均在 `sources/evidence/agent4kernel-gemm/manifest.tsv`：`trace-category-analysis/{SKILL.md,CATEGORY_FACTS.md,scripts/analyze_trace_categories.py}`；`torch-profiler-trace-analysis/{SKILL.md,references/analysis-rules.md,scripts/analyze_trace.py}`；`sglang-trace-category-aggregate/{SKILL.md,references/kernel-and-marker-rules.md,references/usage.md}`。
- 未复制脚本源码，只整理规则并给出手算示例。
- 未运行：没有在 C500 上运行这三个脚本，也没有用真实 trace 复算；所有结论为离线 trace 解析代码/文档静态事实，不构成硬件能力或性能支持。`trace-category-analysis` 的源仓技能描述提到“D13：脚本为全库唯一维护点、同源副本不回流”，但本卡不展开跨仓维护治理。

## 相关卡与参考

- [mctlass-observable-names-in-consumers-and-profilers](../../../kernel/mctlass/guides/mctlass-observable-names-in-consumers-and-profilers.md)
- [vllm-gemm-op-profiling-csv](../../../inference/vllm/guides/vllm-gemm-op-profiling-csv.md)
- [profiler-gemm-shape-and-trace-gates](../../../kernel/shared/runbooks/profiler-gemm-shape-and-trace-gates.md)
- [vllm-metax-w8a8-linear-class-hierarchy](../../../inference/vllm/guides/vllm-metax-w8a8-linear-class-hierarchy.md)
- [gpu-kernel-metrics](../../../inference/shared/concepts/observability/gpu-kernel-metrics.md)
- 辅助说明（非源仓原文、未被 manifest 观测，不作为技术依据）：[sources/evidence/agent4kernel-gemm/README.md](../../../../sources/evidence/agent4kernel-gemm/README.md)
