---
type: Guide
title: mcTlass 在消费者、热点分析与 profiler/trace 中的可观测名称
description: 仅依据源仓实际文件整理 mcTlass/mctlassEx 如何被 vLLM-MetaX 消费者、热点分析、profiler 后端正则、trace 类别与日志环境变量识别；明确源仓没有 mcTlass 头文件或实现，不声明 API、参数、内部实现、精度或性能。
tags:
- task.debugging
- task.optimization
- task.lookup
- topic.tooling
- topic.operators
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: class-hierarchy
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/vllm-metax-class-hierarchy.md#L1-L70
  role: reference
- key: fuse-overlap
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L366-L370
  role: reference
- key: step3-sdk
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step3-shortlist-gate-and-templates.md#L34-L43
  role: reference
- key: step3-antipattern
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step3-shortlist-gate-and-templates.md#L95-L104
  role: reference
- key: tag-backend-doc
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py#L16-L42
  role: reference
- key: tag-backend-rules
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py#L50-L95
  role: implementation
- key: tag-backend-summary
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py#L184-L193
  role: implementation
- key: getprofiler-dims
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L441-L470
  role: implementation
- key: getprofiler-kerneltypes
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/GetProfilerInfo_FromLargeFile_opt.py#L542-L546
  role: implementation
- key: enrich-hotspots-rules
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/enrich_hotspots.py#L355-L370
  role: implementation
- key: enrich-hotspots-dedup
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/enrich_hotspots.py#L429-L437
  role: implementation
- key: adjacency-boundary
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/analyze_trace_adjacency.py#L81-L94
  role: implementation
- key: category-facts
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/references/CATEGORY_FACTS.md#L1-L11
  role: reference
- key: trace-cat-script
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/trace-category-analysis/scripts/analyze_trace_categories.py#L31-L45
  role: implementation
- key: sglang-rules
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-trace-category-aggregate/references/kernel-and-marker-rules.md#L1-L9
  role: reference
- key: sglang-script
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-trace-category-aggregate/scripts/analyze_trace_categories.py#L22-L38
  role: implementation
- key: profile-run-sh
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: profile_gemmshape/run.sh#L1-L9
  role: constraint
- key: profiler-notes-comment
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/测试说明文档.md#L1-L2
  role: reference
- key: profiler-notes-mctlass
  resource: sources/evidence/agent4kernel-gemm/manifest.tsv
  observation: obs-agent4kernel-gemm-manifest-20261221
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/references/测试说明文档.md#L51-L59
  role: reference
aliases:
- mctlass-observable-names-in-consumers-and-profilers
- mcTlass profiler 识别名
- mctlassEx MacaGemm 正则
- MctlassScaledMMLinearKernel 如何识别
- MCTLASS_LOG_ENABLE MXLOG_LEVEL MCTLASSEX
platforms:
- c500
claims:
- id: consumer-linear-hook
  kind: doc
  section: 消费者侧：vLLM-MetaX 量化 Linear 中的命名
  scope:
    platforms:
    - c500
    framework: vllm
  evidence:
  - class-hierarchy
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/vllm-metax-class-hierarchy.md#L7-L70
  note: 源文档记录 W8A8 量化 Linear 中 MctlassScaledMMLinearKernel 作为 layer.scheme.kernel 挂点，其 apply_weights 调 ops.scaled_int8_quant 后进入 cutlass_scaled_mm；本卡只提取可观测类名、挂点与注册字典名。
- id: hotspot-and-shortlist-recognition
  kind: doc
  section: 热点分析与 shortlist 中的识别线索
  scope:
    platforms:
    - c500
  evidence:
  - fuse-overlap
  - step3-sdk
  - step3-antipattern
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/references/fuse-overlap-catalog.md#L366-L370
  note: fuse-overlap-catalog 与 step3 shortlist 文档把 MctlassScaledMMLinearKernel、mctlassEx.mctlassExHandleWrapper() 等列为 MetaX SDK fused-op 检索/人工核对线索，不等于已证明调用边或性能。
- id: profiler-backend-regex
  kind: code
  section: profiler 后端正则与类别匹配
  scope:
    platforms:
    - c500
  evidence:
  - tag-backend-doc
  - tag-backend-rules
  - tag-backend-summary
  - getprofiler-dims
  - getprofiler-kerneltypes
  locator: vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py#L50-L95
  note: tag_backend.py 按 mcblas__、mctlassEx（mctlass::Kernel|mctlassEx|MacaGemm）等有序规则分类；GetProfilerInfo 的 fusemoe/gemm 正则覆盖 mctlass 名称，但第二遍历复用遗留 name 变量，分类结果需复核。
- id: hotspot-blackbox-and-dedup
  kind: code
  section: 热点脚本中的黑盒边界与去重
  scope:
    platforms:
    - c500
  evidence:
  - enrich-hotspots-rules
  - enrich-hotspots-dedup
  - adjacency-boundary
  locator: vllm_opt_skill/skills/vllm-baseline-hotspot-analysis/scripts/enrich_hotspots.py#L355-L370
  note: enrich_hotspots.py 将含 mctlass/MacaGemm 的 kernel 标为黑盒、字节估算为 0；analyze_trace_adjacency.py 将其归为 _mctlass_ 边界节点，含义是工具边界，不是内部实现或性能结论。
- id: trace-category-identification
  kind: code
  section: trace 类别中的 mctlass 前缀
  scope:
    platforms:
    - c500
  evidence:
  - category-facts
  - trace-cat-script
  - sglang-rules
  - sglang-script
  locator: metax_atomic_skills/skills/trace-category-analysis/references/CATEGORY_FACTS.md#L3-L11
  note: trace 类别正则把含 mctlass/mcblas 的 kernel 名归为 compute_gemm（sglang-trace-category-aggregate 副本的 comm_a2a 无 splitkv 负向环视）；类别只由名称正则产生，本卡 scope 按 C500 记录。
- id: log-env-comments-vs-defaults
  kind: config
  section: 日志环境变量的注释与模板状态
  scope:
    platforms:
    - c500
  evidence:
  - profile-run-sh
  - profiler-notes-comment
  - profiler-notes-mctlass
  locator: profile_gemmshape/run.sh#L1-L4
  note: profile_gemmshape/run.sh 第 1-2 行实际导出 MACA_LAUNCH_BLOCKING=1 与 MCBLAS 日志级别；MCTLASS_LOG_ENABLE=ON 与 MXLOG_LEVEL=err,MCTLASSEX=debug 在 run.sh 和测试说明文档中均为注释/HTML 模板条目，不是启用默认值。
- id: observable-boundary
  kind: doc
  section: 证据边界与不声明事项
  scope:
    platforms:
    - c500
  evidence:
  - class-hierarchy
  - tag-backend-doc
  - category-facts
  - profile-run-sh
  - profiler-notes-mctlass
  locator: vllm_opt_skill/skills/vllm-custom-op-integration/references/vllm-metax-class-hierarchy.md#L1-L70; vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py#L16-L42; metax_atomic_skills/skills/trace-category-analysis/references/CATEGORY_FACTS.md#L1-L11; profile_gemmshape/run.sh#L1-L9; vllm_e2e/gemm/skills/vllm-profiler-csv/references/测试说明文档.md#L51-L59
  note: 源文件只提供消费者类名/挂点、热点脚本、profiler 正则、trace 类别与日志注释；源仓无 mcTlass 头文件或实现，本卡不声明 API、精度或性能。
---
# mcTlass 在消费者、热点分析与 profiler/trace 中的可观测名称

## 核心结论

- 源仓没有 mcTlass 头文件或实现；本卡只整理 mcTlass/mctlassEx 在消费者类链、热点脚本、profiler 正则、trace 类别与日志注释中的**可观测名称**，正则命中只是分类线索，不代表真实调用边、API 或性能。
- 消费者侧挂点是 `layer.scheme.kernel = MctlassScaledMMLinearKernel`；`tag_backend` 前两条规则把 `mcblas__` 与 `mctlass::Kernel|mctlassEx|MacaGemm` 分别归为 `mcBLAS`/`mctlassEx`；`GetProfilerInfo` 的 `fusemoe`/`gemm` 正则与热点脚本的 `_mctlass_` 黑盒边界也按名称匹配。
- 需要从可观测名称回到完整 W8A8 类链/挂点选择时跳转 [vllm-metax-w8a8-linear-class-hierarchy](../../../inference/vllm/guides/vllm-metax-w8a8-linear-class-hierarchy.md)；需要核对 profiler CSV 与 trace 类别实现细节时跳转 [vllm-gemm-op-profiling-csv](../../../inference/vllm/guides/vllm-gemm-op-profiling-csv.md) 与 [maca-torch-profiler-category-patterns](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)。

## 证据边界与不声明事项

本卡只回答：**在源仓能看到的消费者、热点脚本、profiler、trace 分类器和日志模板里，mcTlass / mctlassEx 以什么名称/正则出现，以及命中后会被归为什么。** 所有来源是 `metax_agent4kernel_all-master` 中的文本/脚本切片（见 `sources/evidence/agent4kernel-gemm/manifest.tsv`）。

明确不声明：

- 不声明 mcTlass API 签名、模板参数、内部实现、架构映射、精度或性能；源仓这些文件没有 mcTlass 头文件/实现。
- 不把正则命中当作真实调用边或“某 kernel 正在执行”的证明；`tag_backend` / `GetProfilerInfo` 只是按名字分类。
- 不把注释掉的日志环境变量当作默认生效值；源文件自身也把它们放在注释/HTML 模板中。

## 消费者侧：vLLM-MetaX 量化 Linear 中的命名

源仓参考文档 `vllm-metax-class-hierarchy.md`（`:7-70`）记录：

- 调用链：`RowParallelLinear / MergedColumnParallelLinear` → `.quant_method` (`CompressedTensorsLinearMethod.apply`) → `.scheme` (`CompressedTensorsW8A8Int8.apply_weights`) → `.scheme.kernel` (`MctlassScaledMMLinearKernel.apply_weights`) → `ops.scaled_int8_quant(x)` → `cutlass_scaled_mm(...)`。
- `._get_layer_params(layer)` 返回 `(weight_q, weight_s, input_s, input_zp, azp_adj)`。
- 注册形态：`scaled_mm.py` 中 `_POSSIBLE_INT8_KERNELS = {PlatformEnum.OOT: [MctlassScaledMMLinearKernel]}`，赋给 `vllm.model_executor.kernels.linear._POSSIBLE_INT8_KERNELS`；`init_int8_linear_kernel()` 遍历并选第一个 `can_implement()` 为 `True` 的 kernel。

**边界**：这是 70 行参考文档的描述，没有给出 `scaled_mm.py` 路径/commit、`can_implement()` 条件或类定义；不要从类名反推 mcTlass 的 GEMM 调用契约。W8A8 类的完整挂点整理见 [vllm-metax-w8a8-linear-class-hierarchy](../../../inference/vllm/guides/vllm-metax-w8a8-linear-class-hierarchy.md)。

## 热点分析与 shortlist 中的识别线索

- **SDK fused-op 清单**：`fuse-overlap-catalog.md:366-370` 把“MetaX SDK fused-op inventory (mcoplib / mctlassEx)”列为在 MetaX 后端声明“没有 INT8 fused hook”前的必查项（REQUIRED）；命令模板包含对 `mcoplib` 的 `.so` 导出符号/源码搜索，以及 `rg ... MctlassScaledMMLinearKernel "$VLLM_METAX_SRC"`。这里的 `MctlassScaledMMLinearKernel` 是搜索关键词，不是 mcoplib/mctlassEx 符号名。
- **shortlist evidence tag**：`step3-shortlist-gate-and-templates.md:34-43` 要求看 `mcoplib/op.cpython-*.so` 导出符号、`mcoplib/custom_ops.py`、`mctlassEx.mctlassExHandleWrapper()`、`vllm_metax/.../_python_api_ops.py` 的 `direct_register_custom_op`，并对每条 target 标 `sdk_op_hit`（命中哪个 fused op 或“无”）。
- **反模式**：同文件 `:100`（范围 `:95-104`）明确批评“检查是否有 fused op 可用”时只看 vLLM upstream、没看 MetaX SDK（mcoplib / mctlassEx）。

**用法提示**：这些是人工/脚本检索线索，用来避免漏查 SDK 能力；命中后仍需在目标环境确认符号可调用与数据类型/shape 契约。

## profiler 后端正则与类别匹配

### `tag_backend.py`（vLLM profiler CSV 后处理）

`vllm_e2e/gemm/skills/vllm-profiler-csv/scripts/profiler/template/allshape_script/tag_backend.py`：

- 文件头注释（`:16-42`）列出后端判定依据，其中 `mctlassEx` 行标注 `mctlass::Kernel<...MacaGemm> / mctlassEx_w8a8_scaled_mm — W8A8/量化 GEMM（mcTlass）`。
- `RULES`（`:50-87`）按顺序匹配，前两条为 `mcBLAS`（`mcblas__|mcblas::DevDstElementwiseAdd|b16gemv`）与 `mctlassEx`（`mctlass::Kernel|mctlassEx|MacaGemm`，忽略大小写）；`classify(gpu_name, cpu_name)`（`:90-95`）在 `f"{gpu_name} {cpu_name}"` 中搜索，未命中返回 `其他`。
- 输出说明（`:184-193`）再次写明 `mctlass/MacaGemm->mctlassEx`，并提醒 `phase` 来自首输入 `M>1024` 的启发式（M=1024 的 prefill 步骤会被误记 decode）。

**手算匹配例子**（按 `classify` 顺序）：

| 输入 GPU 名 / CPU 名 | 命中规则 | 输出 backend |
|---|---|---|
| `void mctlass::Kernel<... MacaGemm ...>` + `aten::mm` | `mctlass::Kernel` 命中第 2 条 | `mctlassEx` |
| `some_kernel` + `mctlassEx_w8a8_scaled_mm` | `mctlassEx` 命中第 2 条 | `mctlassEx` |
| `mcblas__Mck_bf16gemm_tn_128x64x256...` + `aten::mm` | `mcblas__` 命中第 1 条 | `mcBLAS` |
| `MacaGemmUniversal_kernel` + `aten::mm` | `MacaGemm` 命中第 2 条 | `mctlassEx` |
| `foo_kernel` + `bar_op` | 无命中 | `其他` |

注意：`mcblas__` 排在最前，所以同时含 `mcblas__` 与 `mctlass` 的名字会先归 `mcBLAS`；`quant_gemm`/`moe` 等规则排在其后，不要期望它们截获上述名字。

### `GetProfilerInfo_FromLargeFile_opt.py`

- `kerneltype_list`（`:542-546`）按顺序匹配：先 `fusemoe`（`.*mctlass.*Kernel.*gemm.*MacaGemmMoe`，注释写明 must before "gemm"），再 `gemm`（`mcblas__.*gemm.*`、`mcblas__.*gemv.*`、`.*mctlass.*Kernel.*gemm.*MacaGemmUniversal`）；未命中为 `Unknown`。这里只把命中这些名字的 kernel 归到 `fusemoe`/`gemm` 类别，用于后续 FLOPs/带宽估算。
- GEMM 维度分支（`:441-470`）：当 `kernel_type` 含 `gemm` 时，`cpu_kernel_name` 含 `_C::cutlass_scaled_mm` 或 `mctlassEx_w8a8_scaled_mm` 的行取 `input_dims[1]` 为 MK、`input_dims[2]` 为 KN，`input_type[1]` 为输入类型、`input_type[0]` 为输出类型（与 `aten::mm` 的 `[0],[1]` 取法不同）。
- **静态疑点**：第二遍遍历（`:601-649`）用 `name` 去匹配 `kerneltype_list`，而 `name` 是上一遍遍历（`:554-595`）遗留的最后一个事件名，不是当前 `gpu_kernel_name`；分类可能漏/错，引用该脚本的输出时需复核。另 `:416` 会把所有 `gpu_kernel_name` 截成前 88 字符加 `...`（即使原串更短），下游用名称反查时要看原 trace。

## 热点脚本中的黑盒边界与去重

- `enrich_hotspots.py` 的 `KERNEL_BYTES_RULES`（`:355-370`）把含子串 `mctlass` 或 `MacaGemm` 的 kernel 标为 `black_box: True`，描述为 `MACA GEMM (black box)`；`estimate_bytes_per_call` 对其返回 `(0, desc, True)`，即不估算字节/排名。相邻规则 `mcblas_`、`flash_fwd` 等同样列为 black box。
- 同脚本 `CUDA_KERNEL_PATTERNS`（`:429-437`）含 `void mctlass::`，用于 parent/child wrapper 去重时偏好保留信息量更高的 GPU kernel 名。
- `analyze_trace_adjacency.py`（`:81-94`）把名称含 `mctlass` 或 `MacaGemm` 的节点归为 `_mctlass_`（黑盒边界，不作为可编辑目标），同时 `flash_fwd_splitkv_combine` → `_flash_combine_`、`mcblas_` → `_mcblas_`、`execute_context_` → `_cuda_graph_`。

**反例**：不要把 `enrich_hotspots` 的黑盒排除理解为“mcTlass 不受关注”；它只是字节估算与邻接目标的边界处理。反过来，也不要用 `_mctlass_` 邻接标签证明两个 op 之间有真实数据依赖。

## trace 类别中的 mctlass 前缀

- `trace-category-analysis/references/CATEGORY_FACTS.md:1-11`：语义类别表把 `compute_gemm` 定义为“含 gemv；mcblas/mctlass 前缀”，并声明表内模式已在真实 C500 trace 上验证；源文未对其他型号单独验证，本卡平台 scope 按 `c500` 记录。
- `trace-category-analysis/scripts/analyze_trace_categories.py:31-45`：`CATEGORY_PATTERNS` 的 `compute_gemm` 正则含 `gemm|gemv|matmul|\bmm\b|cutlass|cublas|nvjet|addmm|linear|tinygemm|_matmul|mcblas|mctlass`。
- `sglang-trace-category-aggregate/references/kernel-and-marker-rules.md:1-9`：稳定类别包括 communication/MoE/attention/MLA/norm/activation/quant/GEMM/elementwise/memory/`compute_other`，MACA token 重点覆盖 `mccl`、`mcblas`、`mctlass`、quant/dequant、grouped GEMM 与 fallback kernel 名称。
- `sglang-trace-category-aggregate/scripts/analyze_trace_categories.py:22-38`：`compute_gemm` 正则含 `...|mcblas|mctlass`（该副本 `comm_a2a` 的 combine 无负向环视，与 trace-category-analysis 不同）。

**例子**：名字 `snake_mctlass_kernel` 没有 `gemm` 字样，但因正则包含 `mctlass` 仍会命中 `compute_gemm`；名字 `mcblas__Mck_bf16gemm...` 会被 `gemm`/`mcblas` 命中；若名字同时含 `quant` 且顺序在 `compute_gemm` 之前的 `compute_quant`（`quant|dequant|...`）会先命中 `compute_quant`——例如 `mctlass_quant_gemm` 实际按 `compute_quant` 命中（`quant` 子串），不会被归到 `compute_gemm`。这是正则顺序的直接结果，不是对算子语义的判断。

## 日志环境变量的注释与模板状态

- `profile_gemmshape/run.sh:1-4`：
  - 第 1 行实际导出 `MACA_LAUNCH_BLOCKING=1`；
  - 第 2 行实际导出 `MXLOG_LEVEL=err,MCBLAS=info,MCBLASLT=info`；
  - 第 3 行 `# export MCTLASS_LOG_ENABLE=ON`；
  - 第 4 行 `# export MXLOG_LEVEL=err,MCTLASSEX=debug    【tlass Gemm】`。
- `vllm_e2e/gemm/skills/vllm-profiler-csv/references/测试说明文档.md:1-2,51-59`：第 1 行是 HTML 注释开始 `<!--`，第 55-59 行在同一注释块内列出 `mctlassEx: export MCTLASS_LOG_ENABLE=ON`、`export MXLOG_LEVEL=err,MCTLASSEX=debug`，59 行以 `-->` 结束。同文档 `:61-95` 的正式说明只要求 `MACA_LAUNCH_BLOCKING=1` 与 `MXLOG_LEVEL=err,MCBLAS=info,MCBLASLT=info` 用于 gemm-only shape 路线。

**结论/反例**：`MCTLASS_LOG_ENABLE=ON` 与 `MXLOG_LEVEL=err,MCTLASSEX=debug` 在源仓中是**注释/模板条目**，不是已启用的默认值；不要把它们写成“采集必开”或“已经实测打印 tlass 日志”。需要启用时应在目标环境单独确认日志通道与性能影响。

## 相关卡与参考

- [vllm-metax-w8a8-linear-class-hierarchy](../../../inference/vllm/guides/vllm-metax-w8a8-linear-class-hierarchy.md)
- [maca-torch-profiler-category-patterns](../../../metax/maca/guides/maca-torch-profiler-category-patterns.md)
- [vllm-gemm-op-profiling-csv](../../../inference/vllm/guides/vllm-gemm-op-profiling-csv.md)
- [interface-selection-build](interface-selection-build.md)
- [success-but-wrong-output](success-but-wrong-output.md)
- [grouped-metadata](grouped-metadata.md)
- [mctlass-arch-mma](../apis/mctlass-arch-mma.md)
- 辅助说明（非源仓原文、未被 manifest 观测，不作为技术依据）：[sources/evidence/agent4kernel-gemm/README.md](../../../../sources/evidence/agent4kernel-gemm/README.md)
