---
type: Concept
title: vLLM-MetaX 证据驱动的优化分流方法学：input contract、双 trace、shortlist gate、source_patch/kernel_deep 分流与三条 AC
description: 从所引来源材料的 vLLM-MetaX 单模型优化流程提炼可复用方法学（不依赖特定编排插件）：step0 三项必查与 workload 合法性、vllm_metax 命中路径速断与 PR fallback、trace 热点/adjacency 因果三分类与 shortlist 三 gate、SDK fused-op 速查、source_patch vs kernel_deep 分流、op_plan.json schema v5 与 hook_kind、clone/template scaffold 判定与 4 项 hard exit、dominant shape/sanity check/双基线、AC-MICRO/AC-E2E/AC-LOGIT 与 step9 事实汇总；来源为工作台约定，非 vLLM 官方 API，也无实测结果。
tags:
- task.optimization
- task.design
- topic.performance
- topic.runtime
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-loop-skill-principles
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/SKILL.md#L1-L45
- key: a4k-loop-skill-steps
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/SKILL.md#L68-L173
- key: a4k-loop-skill-scaffold-shape
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/SKILL.md#L216-L279
- key: a4k-loop-skill-plan-report
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/SKILL.md#L282-L378
- key: a4k-loop-step0
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step0-checklist-and-templates.md#L21-L77
- key: a4k-loop-step1
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step1-ideas-template.md#L8-L37
- key: a4k-loop-step3
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step3-shortlist-gate-and-templates.md#L20-L190
- key: a4k-loop-step3-template
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step3-shortlist-gate-and-templates.md#L194-L268
- key: a4k-loop-step5-core
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step5-kernel-deep-scaffold-runbook.md#L26-L100
- key: a4k-loop-step5-exit
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step5-kernel-deep-scaffold-runbook.md#L229-L238
- key: a4k-loop-step5-failures
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step5-kernel-deep-scaffold-runbook.md#L310-L318
- key: a4k-loop-step6
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step6-shape-capture-runbook.md#L44-L126
- key: a4k-loop-step6-microbench
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step6-shape-capture-runbook.md#L130-L217
- key: a4k-loop-step7
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step7-kernel-plan-per-target-template.md#L94-L213
- key: a4k-loop-step9
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step9-summary-templates.md#L1-L111
- key: a4k-loop-launch-checks
  role: supporting
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/rlcr-launch-runbook.md#L33-L50
aliases:
- vLLM-MetaX 优化分流
- optimization-loop-dispatch
- source_patch kernel_deep
- op_plan schema v5
- vllm_metax 命中路径速断
platforms:
- unknown
claims:
- id: vllm-metax-hit-path-and-pr-fallback
  kind: doc
  section: vllm_metax 命中路径速断与 PR fallback
  scope:
    platforms: unknown
  evidence:
  - a4k-loop-step1
  - a4k-loop-skill-principles
  - a4k-loop-skill-steps
  note: step1 在 profile 前收敛 3–5 个候选方向，不下结论。vllm_metax 命中路径速断顺序：① `vllm_metax/models/<family>.py` 是否存在，不存在则模型走上游通用通路（所有加速由通用 OOT/V1 接管，典型 dense 小模型）；② `vllm_metax/customized/ops/{layernorm,rotary_embedding,apply_rotary_embedding,activation}.py` 看 `forward_oot` 是 SDK fused 替换还是仅 `return self.forward_cuda(...)` 透传——透传是强可编辑入口；③ `vllm_metax/customized/layers/*.py` 看是否 override 本模型实际用的 layer；④ `vllm_metax/v1/attention/backends/*.py` + `v1/attention/ops/*.py`（backend/decode kernel 选择面，`python_dispatch` 合法入口）；⑤ `hotfix/*`、`patch/{quant_kernels,v1,triton_support,dp_fix,lora,...}/*` 只在前 4 项都不提供入口时再看。PR family fallback 顺序：(a) 同结构 dense/MoE family；(b) 同 family 不同子型号（VL/Omni/ASR/Reranker/Embedding）仅取共享底层 op 的 PR；(c) 共享底层 op family；显式标注 fallback 来源与原因。降权过滤：纯 bugfix/chore、单纯模型支持接入、loader/dtype 兼容、与本轮 workload 不匹配的主题（dense 排除 MoE/EP/EPLB；bf16 排除 quant；纯文本排除 VL/Omni/ASR；非 spec 排除 MTP/Eagle3；非 LoRA 排除 LoRA）。每个候选需双锚点（vllm_metax 可编辑信号 + PR 历史/通用经验）并打锚点强度：强=透传 OOT 或默认 backend + 同模型/同结构 dense 性能 PR；中=同 family
    不同子型号 PR 或较强通用主题；弱=仅通用经验。
- id: candidate-adjacency-sdk-shortlist
  kind: doc
  section: 候选三来源、SDK fused-op 速查与 shortlist gate
  scope:
    platforms: unknown
  evidence:
  - a4k-loop-step3
  - a4k-loop-skill-steps
  note: step2 拿 graph-on formal trace（baseline 禁止注入本轮新增 opt env，只用默认路径/开关；需要 op→kernel 映射时才补 graph-off `--enforce-eager` trace）。step3 候选三来源：trace 热点（triage_report 中 ≥1% decode share 的非主 GEMM kernel）；高频 adjacency（adjacency.json 中 ≥90% 邻接率且因果 ∈ {dataflow, scheduling_only}，含 memcpy 的 pair 必须做 correlation-id 反查）；step1 ideas 注入；按 dataflow 边/kernel 名 dedup。邻接分类：dataflow（B 输入确实由 A 输出产生，源码可指认，可作 shortlist 证据）；scheduling_only（同微流水线相邻发射无数据依赖，不能单独作 fuse 证据，可作观察）；runtime_internal（B 由 runtime/graph replay/allocator 产生，无 Python 可见 op，caller=`mcGraphLaunch`/`mcMemcpyAsync`，直接丢）。shortlist gate 三条件全过：① 有可测耗时（hotspot share 显著靠前，≥1% 起算）；② 因果不是 runtime_internal（user op 可达）；③ 有可改面（python / SDK 调用 / kernel / register_oot / graph 配置 / compile pass 任一入口）；不满足进 watchlist 并注明 fail 在哪条。SDK fused-op 速查命令示例：`nm -D --defined-only <.so> | c++filt | grep -E "rms_norm|silu|mul|quant|fp8|int8|fused_add|reshape_and_cache|rotary|moe"`（对象如 mcoplib/op.cpython-*.so），并看 mcoplib/custom_ops.py、mctlassEx.mctlassExHandleWrapper()、vllm_metax/.../_python_api_ops.py
    的 direct_register_custom_op；结构发现例：baseline `compilation_config.custom_ops=['none']` 关闭所有 OOT dispatch，source_patch target 需把 enable 当作 setup 前置。
- id: dispatch-branch-rule
  kind: doc
  section: source_patch 与 kernel_deep 分流规则
  scope:
    platforms: unknown
  evidence:
  - a4k-loop-step3
  - a4k-loop-skill-principles
  note: 'step3 同时回答做什么（trace-first shortlist）与走哪条路（branch）。source_patch：vllm-metax 源码改几行/一段即可落地（python 层 monkey-patch、调 backend metadata、改 `compilation_config.custom_ops` flag 让既有 SDK kernel 接管、register_oot 配合既有 kernel），git diff 几十行、零新写 kernel；kernel_deep：必须新写 kernel（CUDA/Triton 均算）并对 dominant shape 深度优化（vectorize/smem/launch bound），需 plugin scaffold + shape capture + micro-bench 快速迭代。边界：翻 flag 且 SDK 已 ship 该 op → source_patch；写新 kernel（任意大小/任意 CUDA 或 Triton）→ kernel_deep；现有 kernel 只换接入路径 → source_patch；唯一动作是翻 flag 但 SDK 无该 op（落回 PyTorch fallback）、写不出 git diff → 不构成 target，watchlist 标 `fail_on: dispatch_only`。每个 target 写一句 intervention_brief（改哪里 + 大致怎么改，≤2 句）；kernel_deep target 另补 kernel_deep_spec 半结构化 dispatch 字段。'
- id: op-plan-schema-v5
  kind: code
  section: op_plan.json schema v5 与 kernel_deep_spec
  scope:
    platforms: unknown
  evidence:
  - a4k-loop-step3
  - a4k-loop-step3-template
  - a4k-loop-skill-steps
  note: op_plan.json 是工作台约定，不是 vLLM 官方 API。schema_version 5；顶层含 round、model、baseline_metrics（如 self_cuda_total_ms、trace_file、compilation_custom_ops）、targets[]、watchlist[]、structural_findings[]。每个 target 保留 id/name/branch/evidence/intervention_brief/priority；branch ∈ {source_patch, kernel_deep}；kernel_deep 额外必填 kernel_deep_spec：hook_kind ∈ {register_oot, module_function_patch, enabled_flip_patch}；python_entry（module/target/patch_file，patch_file 相对插件根）；torch_op（name 固定 `my_vllm_opt::<op>`，mutates_args）；cuda_entry（kernel_name、launcher_symbol 与 cuda_loader.py 对齐）；base_impl_kind ∈ {functional, inplace}；shape_fields 只写字段名不写数值；scaffold_notes（clone 时删哪些旧 op 或 A+B 配对）。evidence_and_shortlist.md 是唯一手写 md，分节 A profiler triage 摘录、B adjacency 因果自检（含 memcpy caller 比例）、C SDK fused-op 命中、D candidate→shortlist、E shortlist+branch、F watchlist fail_on、G 结构性发现、H 本轮分支节奏；不要另写独立文档。
- id: scaffold-clone-template-and-hard-exits
  kind: code
  section: scaffold、clone/template 判定、shape capture 与 4 项 hard exit
  scope:
    platforms: unknown
  evidence:
  - a4k-loop-step5-core
  - a4k-loop-step5-exit
  - a4k-loop-step5-failures
  - a4k-loop-skill-scaffold-shape
  - a4k-loop-step6
  note: clone vs template 机器判定：在已知插件根（用户指定或项目历史目录）收集 `my_vllm_opt_*` 候选 P；OPS(P)=customized/ops 非 _template + patches 非 _template + csrc/fused_ops.cu 中 grep 到的 `launch_<name>`；M(P) 按 model_type/architectures 相同为 strong、同 family 关键词为 weak、否则 none；O(P)=|targets∩OPS(P)|/|targets|；按顺序：strong 且 O>=1.0 → clone；strong 且 O>=0.5 → clone+报告新增 op；weak 且 O>=0.5 → clone+warning；否则 template。Clone 清理先删 dispatch 文件，若 grep 到 `launch_<op>` 再删 fused_ops.cu 对应段；复用 SDK 的 op 本无 kernel 段。对每个 kernel_deep target：写 dispatch 接入文件（A 通道 register_oot / B 通道 module_function_patch/enabled_flip_patch，导出 register_oot_classes 或 register）；在单文件 csrc/fused_ops.cu 加 kernel+launcher（extern "C" 暴露 launcher，入参 void*，stream 由 Python 传，bf16 用 __maca_bfloat16/__maca_bfloat162，base 正确优先串行/单 warp）；kernel 内 `if (blockIdx.x == 0 && threadIdx.x == 0) printf("[CUDA KERNEL] ... shape_field=%d ...")` 供 shape capture；cuda_loader.py 用 `torch.library.custom_op(name, mutates_args=(...))` + register_fake，mutates_args 列就地写入张量否则 compile 可能消副作用。4
    项 hard exit：① libfused_ops.so 编出且 nm -D/c++filt 看到所有 launch_<name>；② smoke 输出每个 patch APPLIED；③ graph-on profile trace 每个 my_vllm_opt::<name> 至少出现 1 次；④ 1-prompt e2e 输出语义不退化（不是乱码/不报错）。常见 failure：trace 看不到 my_vllm_opt::<name> → dispatch 被静默 fallback（enabled()=False），加 B 通道 patch 强制 enabled()=True；trace 有 hit 但输出乱码 → base kernel 错，临时 fallback 隔离；nm 有符号但 ctypes segfault → argtypes 与 launcher 参数顺序不一致；cucc not found → PATH 加 /opt/maca/tools/cu-bridge/bin 或在 Makefile 写 CUCC；trace 文件空 → 目录权限或版本不支持 --profile。
- id: dominant-shape-sanity-microbench
  kind: code
  section: dominant shape、sanity check、micro-bench 与双基线口径
  scope:
    platforms: unknown
  evidence:
  - a4k-loop-step6
  - a4k-loop-step6-microbench
  - a4k-loop-step7
  note: shape capture 的 workload 参数必须与 baseline formal profiling 完全一致（num_prompts 影响 decode batch size、input_len 影响 prefill shape）。dominant shape 定义为占比 ≥80% 的 1–3 个（典型 decode 主力 1 + prefill 1）；若 unique_shapes 很多且 top-3 合计 <80%，列出所有 ≥5% 的 shape 一并作覆盖目标。sanity check：`total_calls × baseline_us_per_call ≈ baseline_op_total_ms_in_trace`（误差 <10% 通过；>10% 常因 workload 未对齐、printf 被优化掉或 op 名对应不上）。micro-bench 默认参数 = dominant shape decode 主力（覆盖 ≥50%），warmup ≥10、iters ≥100；用 cudaEvent 包整个循环（不要每次 iter 同步）；输出末行 `<us_per_call:float> us/call ...` 方便 grep。双基线不可混用：`baseline_bench_us_per_call` 是 micro-bench 口径（base kernel 单次 us/call，AC-MICRO 基线）；`sanity_check.baseline_op_total_ms_in_trace` 是 trace 口径（graph-on baseline trace 该 op 总耗时，AC-E2E 基线）。step6 hard exit：每个 op 有 dominant.json 且 sanity passed=true、有 scripts/bench_<op>.py 且输出合规、dominant.json 写入 base kernel 实测 baseline_bench_us_per_call。
- id: ac-logit-path-boundaries-fact-summary
  kind: code
  section: 三条 AC、Path Boundaries、停止条件与 step9 事实汇总
  scope:
    platforms: unknown
  evidence:
  - a4k-loop-step7
  - a4k-loop-step9
  - a4k-loop-skill-plan-report
  note: 每个 kernel_deep target 一份 kernel_deep_draft_<target>.md；AC-MICRO：us/call ≤ baseline_bench_us_per_call × (1 - target_pct/100)，命令为 make -f csrc/Makefile → nm grep launch_<op> → python scripts/bench_<op>.py 解析 us/call；AC-E2E：graph-on profile 与 baseline 同 workload，candidate_total_us ≤ sanity_check.baseline_op_total_ms_in_trace × 1000 × (1 - target_e2e_pct/100) 且 trace 中 my_vllm_opt::<op> hit≥1（hit=0 说明 dispatch 静默回 fallback，回 scaffold 修）；AC-LOGIT：vllm-e2e-compare-report 数值等价在默认阈值内。三条全过才算 round 达成；任一不过进 STOP，不允许“差一点等价”放过。Path Boundaries：只允许改 csrc/fused_ops.cu 本 op 的 <op>_kernel + launch_<op> 段，允许新增 csrc/include/<op>_utils.cuh；禁止改其他 op 段、dispatch 接入文件、cuda_loader.py、Makefile（除非 build blocker）、新建 per-op .cu（Makefile 只编 fused_ops.cu，新建 .cu 不会进 .so）、任何 vLLM-MetaX 源码、切 git branch、改 baseline cmd/workload。Stop condition：2 轮无 micro-bench 改进（边际 <2%）、logit 不等价且无法 1 个动作回滚、AC-E2E hit=0、收益已达阈值 1.5 倍。step9 只做事实汇总：读 state.md 与 best_*，round_summary.json schema v3 只放事实字段（rlcr_reported_status 直接抄 COMPLETE/STOP、best.*_pct
    直接抄 best_result；不写 verdict/next_action/stop 猜测）；不读 round-*-prompt/summary 原始文件，只读 best_*。
- id: session-preconditions-and-source-boundaries
  kind: doc
  section: 环境前置、串行约束与来源边界
  scope:
    platforms: unknown
  evidence:
  - a4k-loop-launch-checks
  - a4k-loop-skill-principles
  - a4k-loop-step9
  note: 启动迭代前检查：源码 git 仓库干净（除 gitignore 的状态目录外无修改，至少有 1 个 commit）、无活跃迭代残留 state、base branch 存在（若提供）；同一源码树/同一容器同一时刻只能有一个优化迭代会话在跑，depth-first target 迭代须串行，上一个结束后再启动下一个；source_patch 分支一份 draft/plan/会话，kernel_deep 每 target 一份 draft/plan/会话。来源工作流依赖外部编排插件与个人容器/路径，本卡仅提炼方法/契约，不要求这些插件/路径存在；mcoplib 命令、cucc PATH 与 op_plan schema 是 vLLM-MetaX 工作台约定而不是 vLLM 官方 API；源文档无实测结果、无性能收益记录；全部证据来自所引来源材料文档/脚本。
- id: workflow-counterexamples
  kind: doc
  section: 常见反模式与停止条件
  scope:
    platforms: unknown
  evidence:
  - a4k-loop-step3
  - a4k-loop-step5-failures
  - a4k-loop-step7
  note: step3 反模式：把 A→B=N% 当“中间一定有 layout/copy 修复”（先做因果分类）；把 Memcpy HtoA 当可编辑目标但不做 correlation-id 反查；shortlist 只写一条 target/watchlist 一句话压下去；检查 fused op 只看 vLLM upstream 不看 MetaX SDK；candidate pool 退化成 step1 idea_pool 过滤结果（trace 热点/adjacency 必须独立扫）；shortlist 阶段就写 monkey-patch/新写 kernel 结论；把“启用某 dispatch flag”当 target（写不出 git diff 应进 watchlist）；写独立文档而不是 evidence_and_shortlist 小节。step5 failure 表中“smoke 不报错但 trace 看不到 my_vllm_opt::<name>”是静默 fallback，不是性能问题；“trace 有 hit 但乱码”先回退到 PyTorch fallback 隔离 dispatch 与 kernel；“nm 有符号但 segfault”先核对 ctypes argtypes。step7 风险：micro-bench 提速但 e2e 反退化（prefill shape 路径退化/命中率下降）、dtype pack 后边界不齐、smem 超限导致 launch fail/静默 fallback、launch_bounds 导致 register spill 反慢；无实测证据不得声称提升。
---
**直接结论**：本卡适用于 vLLM-MetaX/mcoplib 工作台：先按 step1 命中路径与 PR fallback 收敛候选，按 step3 三 gate 与 `source_patch`/`kernel_deep` 分流，再以 4 项 scaffold hard exit 与三条 AC 裁决；`op_plan.json`、字段和命令是工作台约定，不是 vLLM 官方 API，也不代表 C500/C550/C600U 已支持或已测得收益。若不在该工作台、需要跨框架通用方法，跳转 [evidence-driven-optimization-loop](../../shared/guides/evidence-driven-optimization-loop.md)；若已有优化结果需要判断基准/验收证据是否可信，跳转 [kernel-iteration-acceptance-gates](../../../kernel/shared/guides/kernel-iteration-acceptance-gates.md)；查询上游 PR 方向先例时跳转 [optimization-direction-catalog](../../models/concepts/optimization-direction-catalog.md)。

## vllm_metax 命中路径速断与 PR fallback

本卡从所引来源材料的 vLLM-MetaX 单模型优化流程资料提炼“证据驱动优化分流方法学”。它适用于 vLLM-MetaX/mcoplib 工作台，但不是 vLLM 官方 API，也不包含实测结果。

### step1：先判 case 类与源码命中路径（不下结论）

1. 按模型优化指南判 case 类（decode tput / prefill / W8A8 / MoE / multi-modal 等）。
2. **vllm_metax 命中路径速断（按顺序扫，前一项不解释再下一项）**：
   1. `vllm_metax/models/<family>.py` 是否存在；不存在 → 模型走上游通用通路，所有加速由通用 OOT/V1 接管（典型 dense 小模型）。
   2. `vllm_metax/customized/ops/{layernorm,rotary_embedding,apply_rotary_embedding,activation}.py`：看 `forward_oot` 是 SDK fused 替换，还是仅 `return self.forward_cuda(...)` 透传；**透传是强可编辑入口**。
   3. `vllm_metax/customized/layers/*.py`：是否已 override 本模型实际用的 layer。
   4. `vllm_metax/v1/attention/backends/*.py` + `v1/attention/ops/*.py`：backend/decode kernel 选择面（`python_dispatch` 合法入口）。
   5. `vllm_metax/hotfix/*`、`vllm_metax/patch/{quant_kernels,v1,triton_support,dp_fix,lora,...}/*`：只在前 4 项都不提供入口时再看。
3. 到 `model-pr-optimization-history/vllm/<family>/` 浏览历史 PR，优先脚本批量过滤（如 `model-pr-optimization-history/scripts/query.py --framework vllm --experience "<family-or-related>" --limit 6` 或 `--model <slug> --paths-only`）。
4. **PR family fallback**（exact family 不存在时，显式写明来源与原因）：
   - (a) 同结构 dense / 同结构 MoE family（如某 dense 小模型 fallback 到同结构 dense family）；
   - (b) 同 family 不同子型号（VL / Omni / ASR / Reranker / Embedding），仅取与当前 dense decode 共享底层 op 的 PR；
   - (c) 共享底层 op family。
5. **降权过滤**（仅在显著改变性能路径时保留）：纯 bugfix/chore；单纯模型支持接入；loader/dtype 兼容；**与本轮 workload 不匹配的主题**（dense 排除 MoE/EP/EPLB；bf16 排除 quant；纯文本排除 VL/Omni/ASR；非 spec decode 排除 MTP/Eagle3；非 LoRA 排除 LoRA）。
6. 合并源码判读 + PR 主题，收敛到 3–5 个候选，每个候选必须满足**双锚点**：
   - (a) vllm_metax 中可编辑的具体信号（透传 OOT / 默认 backend / 已存在但未启用的 patch 面）；
   - (b) PR 历史或通用经验锚点（同结构性能 PR / 同 family 性能 PR / 通用主题）。
7. 打锚点强度：**强** = 透传 OOT 或默认 backend + 同模型/同结构 dense 性能 PR；**中** = (a) + 同 family 不同子型号性能 PR 或较强通用主题；**弱** = (a) + 仅通用经验无具体 PR。

`ideas.md` 还要显式列出至少 6 类已排除方向（quant、MoE/EP/EPLB、多模态、MTP/Eagle3、LoRA、DP/跨节点等）及占位 env 0 命中记录；候选不下结论，交给 step3。

## 候选三来源、SDK fused-op 速查与 shortlist gate

### step2 前置：formal trace 与 mapping trace

- baseline 中**禁止注入本轮新增的 opt env**；只使用真实基线已有默认路径/开关。
- graph-on formal trace 是性能裁决主依据；需要 op→kernel 映射时补 graph-off `--enforce-eager` mapping trace。
- 校验 trace 完整（`rank*.pt.trace.json` 存在且大小合理）；step0 标 blocker 不允许跳过。

### 候选三来源

- **trace 热点**：`triage_report.md` 中 ≥1% decode share 的非主 GEMM kernel。
- **高频 adjacency**：`adjacency.json` 中 ≥90% 邻接率且因果 ∈ `{dataflow, scheduling_only}` 的 pair；涉及 memcpy 的 pair 必须做 **correlation-id 反查**，对到 `mcGraphLaunch`/`mcMemcpyAsync`/真实 user op。
- **step1 ideas**：`ideas/ideas.md` 注入的方向。
- 按 dataflow 边 / kernel 名 dedup；不要把 candidate pool 退化成 idea_pool 的过滤结果——trace 热点/adjacency 必须独立扫，即使空也要在 evidence 文档写“空”。

### adjacency 因果三分类

| 类别 | 判别 | shortlist 处理 |
|---|---|---|
| `dataflow` | B 的输入张量确实由 A 的输出产生（源码可指认） | 可作为 shortlist 证据 |
| `scheduling_only` | 同微流水线相邻发射，无数据依赖 | 不能单独作为 fuse 证据；可作观察 |
| `runtime_internal` | B 由 runtime / graph replay / allocator 产生，无 Python 可见 op（caller=`mcGraphLaunch`/`mcMemcpyAsync`） | **直接丢**，不进 shortlist |

### SDK fused-op 速查

至少检查：

```bash
nm -D --defined-only mcoplib/op.cpython-*.so | c++filt \
  | grep -E "rms_norm|silu|mul|quant|fp8|int8|fused_add|reshape_and_cache|rotary|moe"
```

同时 grep `mcoplib/custom_ops.py`、`mctlassEx.mctlassExHandleWrapper()`、`vllm_metax/.../_python_api_ops.py` 的 `direct_register_custom_op`。对 shortlist 每条 target 标一句 `sdk_op_hit`（命中哪个 fused op 或“无”）。

### shortlist gate（三条全过）

1. **有可测耗时**（hotspot share 显著靠前，≥1% 起算）。
2. **因果不是 `runtime_internal`**（trace 中是 user op 可达）。
3. **有可改面**（python 层 / SDK 调用 / kernel / register_oot / graph 配置 / compile pass 任一个有入口；纯 runtime/graph replay 没入口直接 watchlist）。

不满足 → watchlist，注明 fail 在哪条。**结构性发现示例**：baseline `compilation_config.custom_ops=['none']` 关闭所有 OOT dispatch，任何 source_patch target 都要把 enable 当作 setup 前置。

## source_patch 与 kernel_deep 分流规则

| branch | 含义 | 典型动作 |
|---|---|---|
| `source_patch` | vllm-metax 源码里改几行/一段就能落地 | python 层 monkey-patch 覆盖 op、调 backend metadata、改 `compilation_config.custom_ops` flag 让既有 SDK kernel 接管、`register_oot` 配合既有 kernel——git diff 几十行，**零新写 kernel** |
| `kernel_deep` | 必须新写 kernel（CUDA/Triton 均算）并对 dominant shape 深度优化 | mcoplib/vllm 都没有现成可用 kernel，热点足够大值得起 plugin scaffold + shape capture + 在单文件 `csrc/fused_ops.cu` 新增 op kernel（或 `triton/<op>.py`）+ 迭代 vectorize/smem/launch bound |

边界情况：

- 翻 flag 让 mcoplib 接管 + SDK 已 ship 该 op（注册到 `torch.ops._C` 或 mcoplib python 命名空间）→ **source_patch**。
- 写新 kernel（任意大小，任意 CUDA 或 Triton）→ **kernel_deep**。
- 现有 kernel 已存在，只是要换接入路径 → **source_patch**。
- 唯一动作是翻 flag 但 SDK 该 op 不存在（落回 PyTorch fallback）、写不出 git diff → **不构成 target**，watchlist 标 `fail_on: dispatch_only`。

每个 target 写一句 `intervention_brief`（改哪里 + 大致怎么改，≤2 句），供后续 draft 展开为 AC-X。

## op_plan.json schema v5 与 kernel_deep_spec

`op_plan.json` 是工作台约定，不是 vLLM 官方 API。`schema_version` 为 5：

- 顶层：`round`、`model`、`baseline_metrics`（如 `self_cuda_total_ms`、`trace_file`、`compilation_custom_ops`）、`targets[]`、`watchlist[]`、`structural_findings[]`。
- 每个 target：`id`、`name`、`branch`、`evidence`（如 `hotspot_share_decode`、`hotspot_kernels`、`adjacency_kind`、`adjacency_evidence`、`sdk_op_hit`）、`intervention_brief`、`priority`；`branch=="kernel_deep"` 额外必填 `kernel_deep_spec`。
- `kernel_deep_spec` 最低字段：
  - `hook_kind`: `register_oot` / `module_function_patch` / `enabled_flip_patch`
  - `python_entry`: `module` / `target` / `patch_file`（相对插件根，避免 scaffold 猜文件名）
  - `torch_op`: `name` 固定 `my_vllm_opt::<op>`，`mutates_args`
  - `cuda_entry`: `kernel_name` / `launcher_symbol`（与 `cuda_loader.py` 注册点对齐，用于 `nm` 验证）
  - `base_impl_kind`: `functional` / `inplace`
  - `shape_fields`: 只写字段名，不写数值（数值由 shape capture 填）
  - `scaffold_notes`: 一句说明 clone 参考插件时删哪些旧 op，或该 target 需要 A+B 配对。
- `watchlist` 条目：`id`、`fail_on`（如 `runtime_internal` / `dispatch_only`）、`note`。
- `evidence_and_shortlist.md` 是 step3 唯一手写 md，分节：A profiler triage 摘录、B adjacency 因果自检（含 memcpy 各 caller 比例）、C SDK fused-op 命中、D candidate→shortlist、E shortlist 详情+branch、F watchlist、G 结构性发现、H 本轮分支节奏。**不要**另写 `adjacency_causality.md`/`metax_sdk_fused_ops.md`/`candidate_pool.md`/`dispatch_decision.md` 等独立文档。

## scaffold、clone/template 判定、shape capture 与 4 项 hard exit

### clone vs template 硬判定

1. 在已知插件根（用户配置的技能目录、用户在 step0 显式给出的路径、项目内历史插件根等）收集 `my_vllm_opt_*` 候选 P。
2. 对每个候选 P：
   - 读 `P/pyproject.toml` 的项目元信息（family hint）。
   - 列文件求并集得到 `OPS(P)`：`P/my_vllm_opt/customized/ops/*.py`（非 `_template` 文件名→一个 op）；`P/my_vllm_opt/patches/*.py`（非 `_template`→一个 patch）；`P/csrc/fused_ops.cu` grep `launch_<name>`（每个→一个 kernel）。
3. 判定模型家族匹配 `M(P)`：同 `model_type` + 同 `architectures` → `strong`；同 model family 关键词 → `weak`；否则 `none`。
4. 判定 op 覆盖率 `O(P) = |kernel_deep_targets ∩ OPS(P)| / |kernel_deep_targets|`。
5. 决策按顺序命中即停：
   - 存在 P 满足 `strong` 且 `O(P) >= 1.0` → clone P（本轮所有 op 都已 ship）；
   - `strong` 且 `O(P) >= 0.5` → clone P + 报告需新增 op 列表；
   - `weak` 且 `O(P) >= 0.5` → clone P + warning（family 仅 weak match，需小心 hook 点）；
   - 否则 → template。

决策必须落到 `scaffold_log.md` 顶部（候选列表、每个 P 的 M/O/OPS、最终决策、命中规则）。Clone 清理步骤：先删不需要 op 的 dispatch 接入文件；若 clone 源中确有自写 kernel（grep 到 `launch_<op>`）再从单文件 `csrc/fused_ops.cu` 删对应 kernel+launcher 段；复用 SDK 的 op 本无 kernel 段，删 dispatch 文件即可。Template 使用 `vllm-custom-op-integration/template` 并改包名/entry point、`pip install -e .`。

### 每个 kernel_deep target 的 4 件事

1. **dispatch 接入文件**：`register_oot` 走 A 通道（`my_vllm_opt/<python_entry.patch_file>`，导出 `register_oot_classes(_our_oot)`）；`module_function_patch` 或 `enabled_flip_patch` 走 B 通道（导出 `register()`）。
2. **单文件 `csrc/fused_ops.cu` base kernel+launcher**：不新建 `.cu`；`extern "C"` 暴露 launcher；入参全 `void*`，stream 从 Python 传；bf16 用 `__maca_bfloat16`/`__maca_bfloat162`；base 正确优先（一遍内存读写、单 warp、串行 reduce；RMSNorm 一 block 一行、SiluAndMul 一 block 一行、RoPE 一 block 一 (token,head)）。
3. **kernel 入口加 printf（为 shape capture）**：

```cpp
template <int BS>
__launch_bounds__(BS)
__global__ void <name>_kernel(<args>) {
    if (blockIdx.x == 0 && threadIdx.x == 0) {
        printf("[CUDA KERNEL] <name>_kernel launched: <shape_field1>=%d ...\n", ...);
    }
    // kernel body
}
```

字段必须覆盖 micro-bench 复现一次调用所需全部参数（不含 weight tensor）；如 RMSNorm `num_tokens hidden_size eps`、SiluAndMul `num_tokens d`、RoPE `num_tokens num_heads head_dim`。

4. **`cuda_loader.py` 注册 torch op**：按 `kernel_deep_spec` 的 `torch_op.name`、`mutates_args`、`base_impl_kind`：

```python
_lib.<launcher_symbol>.argtypes = [ctypes.c_void_p, ...]
_lib.<launcher_symbol>.restype = None

@torch.library.custom_op("<torch_op.name>", mutates_args=(...))
def <name>(x: torch.Tensor, ...) -> torch.Tensor:
    ...
@<name>.register_fake
def _<name>_fake(x, ...):
    return torch.empty_like(x)
```

`mutates_args` 必须列出就地写入张量（如 RMSNorm 的 residual/某些情况下的 x），否则 torch.compile 会消掉副作用。

### 编译、smoke 与 4 项 hard exit

```bash
make -f csrc/Makefile
nm -D --defined-only my_vllm_opt/libfused_ops.so | c++filt | grep launch_
bash scripts/smoke_test.sh     # stderr 期望各 patch APPLIED
# 1-prompt graph-on e2e sanity + 精简 graph-on profile grep my_vllm_opt::<name> count >=1
```

| 检查 | 通过条件 |
|---|---|
| 1 `.so` 编出且符号齐 | 每个 kernel_deep target 的 `launch_<name>` 都出现 |
| 2 smoke 全 APPLIED | 每个 target 对应 patch 行都出现 |
| 3 graph-on profile 命中 | trace 中每个 `my_vllm_opt::<name>` 至少 1 次 |
| 4 1-prompt e2e 语义不退化 | 输出合理，不是乱码/不报错 |

任意一项不过 → 修，不要绕过进 shape capture（没真正被调到的 kernel 上 printf 是 0 行）。

### 常见 failure mode 与修法

| 症状 | 可能原因 | 修法 |
|---|---|---|
| smoke 不报错但 trace 看不到 `my_vllm_opt::<name>` | dispatch 被 fallback 静默接管：`Xxx.enabled()` 返回 False 让上游走 forward_native | 给该 op 加 B 通道 patch 强制 `enabled()=True` |
| trace 有 `my_vllm_opt::<name>` 但 e2e 乱码 | base kernel 错（dtype 转换/stride/bound check） | 临时把 forward_oot 改走 PyTorch fallback 确认 dispatch 链路后再修 kernel |
| `nm` 有符号但 ctypes segfault | argtypes 与 `.cu` launcher 参数不一致 | 严格对齐 `ctypes.c_void_p`/`c_float`/`c_int` 顺序 |
| `make` 报 `cucc: command not found` | 容器 PATH 无 MACA tools | `export PATH=/opt/maca/tools/cu-bridge/bin:$PATH` 或 Makefile 顶部写 CUCC 路径 |
| graph-on profile trace 为空 | 输出目录权限或 `vllm bench` 没识别 profile flag | 检查目录可写；确认版本支持 `--profile` |

## dominant shape、sanity check、micro-bench 与双基线口径

- shape capture 的 workload 参数（`--input-len`/`--output-len`/`--num-prompts`）必须与 baseline formal profiling **完全一致**；`num_prompts` 决定 decode batch size，`input_len` 决定 prefill shape。
- **dominant shape**：占比 ≥80% 的 1–3 个（典型 decode 主力 1 + prefill 1）。若 unique_shapes 很多且 top-3 加起来不到 80%，列出所有 ≥5% 的 shape 一并作为覆盖目标。
- **sanity check（强制）**：

```text
total_calls(from shape capture stdout) × baseline_us_per_call(from baseline trace)
  ≈ baseline_total_ms_for_this_op(from baseline trace)   # 误差 <10% 通过
```

误差 >10% 常见原因：workload 参数没和 baseline 对齐（最常见）、printf 被 host-side 优化掉一部分、baseline trace 里 op 名与 capture printf 名对不上。

- 写入 `<op>_dominant.json` 的字段：`op`、`workload{input_len,output_len,num_prompts}`、`total_calls`、`dominant[]`（含 `share`、`stage`）、`coverage_share`、`baseline_bench_us_per_call`、`sanity_check{passed,baseline_op_total_ms_in_trace,expected_total_ms,error_pct}`。
- **micro-bench 契约**：`<kernel_deep_project_dir>/scripts/bench_<op>.py`，默认参数 = dominant shape；warmup ≥10、iters ≥100；`cudaEvent` 包整个循环，**不要**每次 iter 前后 sync；输出末行 `<us_per_call:float> us/call ...`。写完在 step5 base kernel 上跑一次，把末行 us/call 写入 `baseline_bench_us_per_call`。
- **两套基线口径不可混用**：
  - `baseline_bench_us_per_call` — micro-bench 口径（base kernel 单次 us/call），step7 **AC-MICRO** 基线。
  - `sanity_check.baseline_op_total_ms_in_trace` — trace 口径（该 op 在 graph-on baseline trace 的总耗时），step7 **AC-E2E** 基线。
- step6 hard exit：每个 op 有 `<op>_dominant.json` 且 `dominant` 非空；每个 `sanity_check.passed=true`；每个 op 有 `scripts/bench_<op>.py` 且能跑通输出 us/call；`baseline_bench_us_per_call` 已写入。任意不过不要绕过进 step7。

## 三条 AC、Path Boundaries、停止条件与 step9 事实汇总

### Per-target draft 与三条独立 AC

每个 `kernel_deep_target` 一份 `kernel_deep_draft_<target>.md`，自包含运行上下文（源码/插件目录/容器/模型路径/artifact root、baseline workload、baseline 三项数值 `total_ms`/`per_call_us`/`total_calls`、可复制命令骨架、dominant 数组、AC-X、Path Boundaries、优化方向、停止条件）。三条 AC：

- **AC-MICRO（micro-bench 提速）**：改 `csrc/fused_ops.cu` 本 op 的 `<op>_kernel` + `launch_<op>` 段；测法：`make -f csrc/Makefile` → `nm -D --defined-only my_vllm_opt/libfused_ops.so | c++filt | grep launch_<op>` → `python scripts/bench_<op>.py` 解析 `<X.YZ> us/call`；阈值：`us/call ≤ baseline_bench_us_per_call × (1 - target_pct/100)`。
- **AC-E2E（graph-on profile 总耗时下降）**：重跑与 baseline 完全一致的 graph-on profile；解析 trace 中 `my_vllm_opt::<op>` 总耗时；阈值：`candidate_total_us ≤ sanity_check.baseline_op_total_ms_in_trace × 1000 × (1 - target_e2e_pct/100)`，且 trace 中 `my_vllm_opt::<op>` 至少出现 1 次（hit=0 说明 dispatch 静默回 fallback，回 step5 修，不在优化迭代内绕过）。
- **AC-LOGIT（数值等价）**：`vllm-e2e-compare-report` 的 diff 在 reference 默认阈值内；不过立刻回滚 kernel 改动到上一档。

三条 AC **全部通过**才算本 target round 达成；任一不过进 STOP，不允许“差一点等价”放过。

### Path Boundaries

- **允许修改**：`<kernel_deep_project_dir>/csrc/fused_ops.cu` 仅本 op 的 `<op>_kernel` + `launch_<op>` 段；新增 `<kernel_deep_project_dir>/csrc/include/<op>_utils.cuh`（由 fused_ops.cu include）。
- **禁止修改**：fused_ops.cu 里其他 op 的段（可能已被前序 target 优化）、dispatch 接入文件、`cuda_loader.py`、`csrc/Makefile`（除非 step5 编译/链接 flag 有 blocker）、新建 per-op `.cu`（Makefile 只编 `fused_ops.cu`，新建 `.cu` 不会进 `.so`，改动会被静默忽略）、任何 vLLM-MetaX 源码。
- **禁止动作**：切换 git branch（迭代要求 working branch 全程不变）；修改 baseline cmd/workload 参数（AC-E2E 必须用 baseline 同 workload）。

### Stop condition 与优化方向记录

- 每轮候选方向需映射到具体动作 + 预期收益来源 + numerical 风险（如 bf16 packed load/store、warp-shuffle reduction、`__launch_bounds__(256,4)`、2 rows/block、epilogue 4x packed 等）；候选不必全做，不通过的方向记入 rejected。
- 停止条件：2 轮无 micro-bench 改进（边际 <2%）；出现 logit 不等价且无法 1 个动作回滚修复；AC-E2E hit=0；收益已达三条 AC 阈值的 1.5 倍。
- 风险：micro-bench 提速但 e2e 反退化（未触发的 prefill shape 路径退化 / dispatch 命中率下降）；dtype pack 后边界不齐（d 非 2 倍数、num_tokens=1 等）；smem 用量超上限导致 launch fail/静默 fallback；`__launch_bounds__` 导致 register spill 反而变慢。

### step9 事实汇总（只抄事实，不下 verdict）

- 输入只读 state.md、`best_summary*.md`、`best_result*.json`、`op_plan.json`；不读 per-round 原始文件（best_* 已是编排器挑出的最佳记录）。
- `round_summary.json` schema v3：只放事实字段；`rlcr_reported_status` 直接抄 `state.md` 最终 marker；`stop_reason_from_rlcr` 直接抄；`best.*_pct` 直接抄 `best_result*.json`；不写 `next_action`、不写 `verdict`/`won`/`no_win`、不写 `suggested follow-ups`、不写推测的 remaining bottlenecks。
- `campaign_status.md` 每轮追加事实节；`final_report.md` 只描述事实与 artifact 索引。没有实测时不得编造数值。

## 环境前置、串行约束与来源边界

- 每次启动优化迭代前检查：① 源码是 git 仓库且至少有 1 个 commit，工作树干净（除 gitignored 的状态文件）；② 无活跃迭代残留 state（检查迭代状态目录下不应存在未结束的 state）；③ base branch 可用（若使用）。
- 同一源码树/同一容器同一时刻只能有一个优化迭代会话在跑；kernel_deep 多 target 必须**串行**（上一个 state 完成 + best 已落到 rounds 后才启动下一个），且 source_patch 迭代未结束前不能启动 kernel_deep 迭代；source_patch 分支一份 draft、一份 plan、一次会话；kernel_deep 每 target 各一份 draft/plan/会话。
- **来源边界**：源工作流把执行/评审交给外部编排插件并含个人容器/路径；本卡仅提炼方法与契约，不要求任何特定插件、容器名或本地路径存在；来源材料中的个人路径、容器名与敏感字段未记入卡片。`mcoplib nm` 命令、cucc PATH、vllm_metax 路径与 `op_plan.json` schema 是工作台约定，不是 vLLM 官方 API；源文档没有实测 benchmark 结果与收益记录；所有 locator 指向所引来源材料。

## 常见反模式与停止条件

- **把邻接率当数据依赖**：`A→B = N%` 是 CPU launch 顺序相邻概率，不等于数据依赖；必须先做因果分类（dataflow/scheduling_only/runtime_internal）。
- **Memcpy 不做 correlation-id 反查**：把 `Memcpy HtoA`/`DtoD` 直接当可编辑目标，常会追到 runtime/graph replay。
- **把 enable flag 当 target**：唯一动作是翻 flag 但写不出 git diff（SDK 无该 op）→ 只能进 watchlist `fail_on: dispatch_only`，不是性能目标。
- **shortlist 阶段就写实现结论**：shortlist 只回答“做什么 + 走哪条路”；具体 hook/kernel 设计留给 branch 的 draft。
- **只写一条 target 或 watchlist 一句话压下去**：必须分别写 fail 在哪条 gate；证据文档即使为空也要写“空”。
- **检查 fused op 只看 upstream 不看 MetaX SDK**：会漏掉 mcoplib/mctlassEx 已 ship 的 fused op；反过来也不要把 SDK 名字存在当成本轮已命中。
- **跳过 hard exit**：trace 里没有 `my_vllm_opt::<name>` 时 shape capture 的 printf 不会 fire；先修 dispatch 链路，不要用 0 行 capture 写 dominant shape。
- **在迭代执行器外做正式试验当本轮结果**：源流程规定迭代执行器唯一；本卡不提供绕过该原则的方法。
- **无实测证据声称提升**：micro-bench 结果不代表 e2e；必须同时过 AC-MICRO、AC-E2E 与 AC-LOGIT，且保留 rejected variants。
