---
type: Guide
title: 证据驱动的推理优化循环方法学：输入合同、邻接因果、shortlist gate、source_patch/kernel_deep 分流与三条可机检 AC
description: 从所引来源材料的单模型优化流程抽取可脱离特定插件/容器复用的通用方法：输入合同与 workload 合法性检查、候选三来源与 adjacency 因果三分类、shortlist 三 gate、source_patch/kernel_deep 分流规则、三条独立可机检 AC（micro-bench、graph-on op 耗时、logit 等价）、dominant shape ≥80% 与 sanity check <10%、两套基线口径、scaffold 4 项 hard exit 与只汇总事实原则；不要求特定插件存在，不含实测结果。
tags:
- task.optimization
- task.design
- task.validation
- topic.performance
- topic.runtime
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-generic-skill-principles
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/SKILL.md#L13-L23
- key: a4k-generic-skill-steps
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/SKILL.md#L115-L173
- key: a4k-generic-step0
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step0-checklist-and-templates.md#L21-L77
- key: a4k-generic-step1
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step1-ideas-template.md#L21-L37
- key: a4k-generic-step3
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step3-shortlist-gate-and-templates.md#L20-L190
- key: a4k-generic-step5-core
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step5-kernel-deep-scaffold-runbook.md#L26-L62
- key: a4k-generic-step5-exit
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step5-kernel-deep-scaffold-runbook.md#L229-L238
- key: a4k-generic-step5-failures
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step5-kernel-deep-scaffold-runbook.md#L310-L318
- key: a4k-generic-step6
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step6-shape-capture-runbook.md#L44-L217
- key: a4k-generic-step7
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_opt_skill/skills/vllm-sota-humanize-loop/references/step7-kernel-plan-per-target-template.md#L94-L213
aliases:
- 证据驱动优化循环
- evidence-driven-optimization-loop
- adjacency 因果分类
- source_patch kernel_deep
- AC-MICRO AC-E2E AC-LOGIT
platforms:
- unknown
claims:
- id: input-contract-and-workload
  kind: doc
  section: 输入合同与 workload 合法性
  scope:
    platforms: any
  evidence:
  - a4k-generic-step0
  - a4k-generic-skill-principles
  note: step0 固定本轮输入、baseline 来源与 artifact 目录，做合同合法性校验；不合法写 BLOCKER 禁止进 profile 阶段。三项必查：① 源码 git 状态：HEAD 可解出、working tree 干净（无 tracked 修改或用户显式同意 reset）、自动迭代状态文件必须已 gitignore，记录 HEAD/tag/branch；② 容器已安装包版本与源码 HEAD 同源：版本字符串形如 `0.17.0+g14d1f8.dYYYYMMDD.maca...`，取 `g<hash>` 段与源码 HEAD 短 hash 比对，不相等说明容器跑旧版本，后续源码改动后必须 editable install/重装；③ CLI flag 全 hyphen 规范化：`--random_input-len`→`--random-input-len`、`--random_output-len`→`--random-output-len`、`--max_model_len`→`--max-model-len`、`--num_prompts`→`--num-prompts`、`--gpu_memory_utilization`→`--gpu-memory-utilization`；step2 失败再回退原拼写并更新 baseline_commands。Workload 合法性：`max_model_len >= input_len + output_len`；baseline 不含为本轮新增 patch 准备的 `VLLM_METAX_ENABLE_<NEW>` 等 opt env；graph 语义明确（formal 不含 `--enforce-eager`，mapping 含）；`gpu_memory_utilization` 典型 0.5–0.95；profiler 输出目录在 ARTIFACT_ROOT 下且可写。
- id: candidates-adjacency-shortlist
  kind: doc
  section: 候选三来源、邻接因果与 shortlist gate
  scope:
    platforms: any
  evidence:
  - a4k-generic-step3
  - a4k-generic-skill-steps
  note: 候选三来源合一：trace 热点（`triage_report.md` 中 ≥1% decode share 的非主 GEMM kernel）；高频 adjacency（`adjacency.json` 中 ≥90% 邻接率且因果 ∈ {dataflow, scheduling_only} 的 pair）；idea 池注入（step1 方向）。按 dataflow 边/kernel 名 dedup。邻接率是 CPU launch 顺序相邻概率，不等于数据依赖；每个高邻接 pair（尤其含 memcpy）必须三选一：dataflow（B 输入张量确实由 A 输出产生，源码可指认，可作 shortlist 证据）；scheduling_only（同微流水线相邻发射无数据依赖，不能单独作 fuse 证据，可作观察）；runtime_internal（B 由 runtime/graph replay/allocator 产生，无 Python 可见 op，caller=`mcGraphLaunch`/`mcMemcpyAsync`，直接丢进不进 shortlist）。涉及 memcpy 的 pair 要 correlation-id 反查，对到 mcGraphLaunch/mcMemcpyAsync/真实 user op 并记录 caller 比例。shortlist gate 三条全过：① 有可测耗时（hotspot share 显著靠前，≥1% 起算）；② 因果不是 runtime_internal（trace 中 user op 可达）；③ 有可改面（python 层 / SDK 调用 / kernel / register_oot / graph 配置 / compile pass 任一个有入口；纯 runtime/graph replay 无入口进 watchlist）；不满足进 watchlist 并注明 fail 在哪条。
- id: dispatch-rule
  kind: doc
  section: source_patch 与 kernel_deep 分流规则
  scope:
    platforms: any
  evidence:
  - a4k-generic-step3
  - a4k-generic-skill-principles
  note: 'source_patch：源码改几行/一段即可落地（python 层 monkey-patch 覆盖 op、调 backend metadata、改 `compilation_config.custom_ops` flag 让既有 SDK kernel 接管、register_oot 配合既有 kernel），git diff 几十行、零新写 kernel；kernel_deep：必须新写 kernel（任意大小，任意 CUDA/Triton 均算）并对 dominant shape 深度优化（vectorize/smem/launch bound），需 plugin scaffold + shape capture + micro-bench。边界：翻 flag 且 SDK 已 ship 该 op → source_patch；写新 kernel → kernel_deep；现有 kernel 存在只换接入路径 → source_patch；唯一动作是翻 flag 但 SDK 该 op 不存在（落回 PyTorch fallback）、写不出 git diff → 不构成 target，watchlist 标 `fail_on: dispatch_only`。每个 target 写一句 intervention_brief（改哪里 + 大致怎么改）；step3 只回答做什么+走哪条路，不在 shortlist 阶段写具体 hook/kernel 设计。'
- id: three-ac-and-two-baselines
  kind: doc
  section: 三条独立可机检 AC 与两套基线口径
  scope:
    platforms: any
  evidence:
  - a4k-generic-step7
  - a4k-generic-step6
  note: 三条 AC 各自独立可机检：AC-MICRO：micro-bench 的 us/call ≤ `baseline_bench_us_per_call × (1 - target_pct/100)`（测法：build、nm/符号检查、运行 bench 脚本解析 `<us_per_call> us/call`）；AC-E2E：graph-on candidate trace 该 op 总耗时 `candidate_total_us ≤ baseline_op_total_ms_in_trace × 1000 × (1 - target_e2e_pct/100)`，且额外硬条件 trace 中该 op 命中 ≥1 次（hit=0 说明 dispatch 静默回 fallback，应回 scaffold 修而不是迭代 kernel）；AC-LOGIT：对数/数值等价检查（e2e compare 工具 diff 在 reference 默认阈值内，失败立即回滚到上一档）。三条全部通过才算 target round 达成；任一不过进 STOP，不允许“差一点等价”放过。两套基线不可混：`baseline_bench_us_per_call` 来自 micro-bench（base kernel 单次 us/call，AC-MICRO 基线），`sanity_check.baseline_op_total_ms_in_trace` 来自 graph-on baseline trace 该 op 总耗时（AC-E2E 基线）；不要重算或用错口径。
- id: dominant-shape-sanity-microbench-scaffold
  kind: doc
  section: dominant shape、sanity check、micro-bench 与 scaffold hard exits
  scope:
    platforms: any
  evidence:
  - a4k-generic-step6
  - a4k-generic-step5-core
  - a4k-generic-step5-exit
  - a4k-generic-step5-failures
  note: dominant shape 定义：占比 ≥80% 的 1–3 个（典型 decode 主力 1 + prefill 1）；若 unique_shapes 极多且 top-3 合计不到 80%，列出所有 ≥5% 的 shape 一并作覆盖目标；capture workload 必须与 baseline formal profiling 完全一致。Sanity check：`total_calls(from shape capture) × baseline_per_call_us(from trace) ≈ baseline_total_ms_for_op(from trace)`，误差 <10% 通过；>10% 常因 workload 未对齐、printf 被 host-side 优化掉一部分或 baseline op 名与 capture printf 名对不上。micro-bench：默认参数 = dominant shape decode 主力（覆盖 ≥50%），`cudaEvent` 包整个循环（不要每次 iter synchronize），warmup ≥10、iters ≥100，末行输出 `<us_per_call:float> us/call ...`；写完在 base kernel 上跑一次写回 baseline_bench_us_per_call。scaffold hard exit 4 项：① .so 编出且所有必要符号（launcher/launch_<name>）在 nm 可见；② smoke 输出每个 patch APPLIED；③ graph-on profile trace 每个 target op 至少命中 1 次；④ 1-prompt e2e 输出语义不退化（不是乱码、不报错）。任意一项不过必须修，不绕过进 shape/plan。常见 failure 抽象：trace 看不到目标 op = dispatch 被静默 fallback；trace 有 hit 但输出乱码 = base kernel 错，先临时 fallback 隔离；符号在但调用 segfault = argtypes/参数顺序不一致；工具命令找不到 = PATH/工具链；trace 为空 = 输出目录权限或 --profile 支持。
- id: fact-only-summary-and-boundaries
  kind: doc
  section: 事实汇总原则与适用边界
  scope:
    platforms: any
  evidence:
  - a4k-generic-skill-principles
  - a4k-generic-step7
  - a4k-generic-step3
  note: 来源流程总原则：用户的启动参数与 workload 是固定输入，本方法不调 runtime 参数；graph-on formal trace 是性能裁决主依据，PR 史/guide 只贡献候选灵感；确定性工作（scaffold/shape capture/draft 撰写/plan 生成）不进入迭代执行器；同一时刻只能有一个迭代在跑（同源码树/容器），多 target 串行；最终结果汇总只抄执行器/记录的事实状态与 best metrics，不做 verdict/next_action、不写推测 remaining bottlenecks。本卡把源工作流依赖的外部编排插件/个人容器/路径抽象掉：不要求任何特定插件、容器名或路径存在；op_plan schema/工作台字段不是 vLLM 官方 API；源文档不含实测 benchmark 结果。step1 通用化版仍要求候选对应到具体代码区域 + 性能 PR/经验主题；PR history 的 family fallback/降权清单与 SDK 速查留在 MetaX 配套卡 [optimization-loop-dispatch](../../vllm/concepts/optimization-loop-dispatch.md)。
- id: generic-counterexamples
  kind: doc
  section: 反模式与停止条件
  scope:
    platforms: any
  evidence:
  - a4k-generic-step3
  - a4k-generic-step7
  - a4k-generic-step5-failures
  note: 反模式：把 A→B=N% 当“中间一定有 layout/copy 修复”（先做因果分类）；把 Memcpy HtoA 当可编辑目标但不做 correlation-id 反查；shortlist 只写一条 target、watchlist 一句话压下去没说明 fail 在哪条；只看 upstream 不看 SDK/已有 fused op（或反过来）；把 candidate pool 退化成 idea_pool 过滤结果；shortlist 阶段就写 monkey-patch/新写 kernel 结论；把“启用某 dispatch flag”当 target（写不出 git diff 应进 watchlist）；写多个独立证据文档而不是统一 evidence 文档；把 micro-bench 提速当 e2e 收益；把单 target 特化结论外推到其他 shape/dtype/模型；在 AC-E2E hit=0 时继续优化 kernel 而不修 dispatch。停止条件（来源 step7）：2 轮无 micro-bench 改进（边际 <2%）；logit 不等价且无法一个动作回滚；命中验证失败（hit=0）；收益已达 AC 阈值 1.5 倍。风险：prefill shape 退化导致 micro 提速但 e2e 反退化；dtype pack 后边界不齐（非 2 倍数、num_tokens=1）；smem 超限导致 launch fail/静默 fallback；编译期未报错的 launch_bounds 导致 register spill 反慢。
---
**直接结论**：先固定输入合同与 workload，用 graph-on formal trace 作性能裁决，再按 shortlist 三 gate 与 `source_patch`/`kernel_deep` 分流；`kernel_deep` 必须三条 AC 全过且 trace 命中≥1，任一不过即 STOP。本卡是跨框架通用方法（不绑定特定插件/容器、不含实测）；在 vLLM-MetaX 工作台需要命中路径、SDK 速查或 op_plan 字段时，跳转配套卡 [optimization-loop-dispatch](../../vllm/concepts/optimization-loop-dispatch.md)。

## 输入合同与 workload 合法性

本卡从所引来源材料的单模型优化流程中抽取**与具体插件/容器解耦的通用方法学**。它不要求某个外部编排器存在，也不含实测结果；MetaX/vllm_metax 特定的命中路径、SDK 速查与 op_plan schema 见 配套卡 [optimization-loop-dispatch](../../vllm/concepts/optimization-loop-dispatch.md)。

### step0：先固定输入与合同

来源把用户的启动参数与 workload 当作**固定输入**，本方法不调整 runtime 参数。step0 输出 input contract 与 run manifest，缺必填项或合同不合法立即写 BLOCKER，禁止进入 profiling 阶段。

### 三项必查

1. **源码 git 状态**
   ```bash
   git rev-parse HEAD
   git status --short --branch
   git clean -fdn
   ```
   - 必须无 tracked 修改（`git status --short` 空），或用户显式同意 reset 到某 ref。
   - 自动迭代状态文件必须在 `.gitignore`（否则可能被误提交）。
   - 记录 HEAD commit 与 tag/branch 名；不干净又未获同意 → blocker。

2. **容器已安装包版本与源码 commit 同源**
   - 版本字符串形如 `0.17.0+g14d1f8.dYYYYMMDD.maca...`，读取 `g<hash>` 段。
   - 若 `g<hash>` ≠ 源码 HEAD 短 hash → 容器跑的不是源码当前 commit；后续源码改动后必须 editable install/重装，否则 import 还是旧版本。
   - 判定结果记入 Baseline source-of-truth。

3. **CLI flag 拼写规范化**（全 hyphen）

| 用户写法 | 规范化为 |
|---|---|
| `--random_input-len` | `--random-input-len` |
| `--random_output-len` | `--random-output-len` |
| `--max_model_len` | `--max-model-len` |
| `--num_prompts` | `--num-prompts` |
| `--gpu_memory_utilization` | `--gpu-memory-utilization` |

若规范化后的 invocation 失败，再回退原拼写并更新 baseline_commands。

### Workload 合同合法性

| 检查项 | 通过条件 |
|---|---|
| `max_model_len` 与 IO 长度 | `max_model_len >= input_len + output_len` |
| baseline env | 不含为本轮新增 patch 准备的 `VLLM_METAX_ENABLE_<NEW>` 等 opt env |
| graph 语义 | 命令是否含 `--enforce-eager` 必须明确（formal=未含；mapping=含） |
| 显存 | `gpu_memory_utilization` 在合理范围（典型 0.5–0.95） |
| profiler 输出目录 | `${OUT_DIR}` 在 `ARTIFACT_ROOT` 下且可写 |

任一不通过 → 顶部写 `## BLOCKER`，禁止进下一步。step2 只跑 baseline FORMAL（graph-on）与可选 MAPPING（加 `--enforce-eager`）命令，禁止注入本轮新增 opt env。

## 候选三来源、邻接因果与 shortlist gate

### 候选三来源合一

- **trace 热点**：`triage_report.md` 中 ≥1% decode share 的非主 GEMM kernel。
- **高频 adjacency**：`adjacency.json` 中 ≥90% 邻接率且因果 ∈ `{dataflow, scheduling_only}` 的 pair。
- **idea 池**：step1 注入的方向（每个候选需对应具体代码区域 + PR/经验锚点，不能泛列）。

按 dataflow 边 / kernel 名 dedup；不要用 idea_pool 过滤结果代替 trace 热点/adjacency 的独立扫描。

### adjacency 因果三分类

邻接率是 **CPU launch 顺序的相邻概率**，不等于数据依赖。每个高邻接 pair（尤其含 memcpy）必须三选一：

| 类别 | 判别 | shortlist 处理 |
|---|---|---|
| `dataflow` | B 的输入张量确实由 A 的输出产生（源码可指认） | 可作为 shortlist 证据 |
| `scheduling_only` | 同微流水线相邻发射，无数据依赖 | 不能单独作为 fuse 证据；可作观察 |
| `runtime_internal` | B 由 runtime / graph replay / allocator 产生，无 Python 可见 op（caller=`mcGraphLaunch`/`mcMemcpyAsync`） | **直接丢**，不进 shortlist |

涉及 memcpy 的 pair 要做 **correlation-id 反查**，把每个 memcpy 事件对到 `mcGraphLaunch`/`mcMemcpyAsync`/真实 user op，并记录 caller 比例。

### shortlist gate（三条全过）

1. **有可测耗时**（hotspot share 显著靠前，≥1% 起算）。
2. **因果不是 `runtime_internal`**（trace 中是 user op 可达）。
3. **有可改面**（python 层 / SDK 调用 / kernel / register_oot / graph 配置 / compile pass 任一个有入口；纯 runtime/graph replay 没入口直接 watchlist）。

不满足 → watchlist，注明 fail 在哪条。

## source_patch 与 kernel_deep 分流规则

| branch | 含义 | 典型动作 |
|---|---|---|
| **`source_patch`** | 源码里改几行/一段就能落地 | python 层 monkey-patch 覆盖 op、调 backend metadata、改 `compilation_config.custom_ops` flag 让既有 SDK kernel 接管、`register_oot` 配合既有 kernel——git diff 几十行，**零新写 kernel** |
| **`kernel_deep`** | 必须新写 kernel（任意大小，任意 CUDA 或 Triton 均算）并对 dominant shape 深度优化 | plugin scaffold + shape capture + 在单文件 `csrc/fused_ops.cu` 新增 op kernel（或 `triton/<op>.py`）+ 迭代 vectorize/smem/launch bound |

边界情况：

- 翻 flag 让 SDK/mcoplib 接管 + SDK 已 ship 该 op（注册到 `torch.ops._C` 或 python 命名空间）→ **source_patch**。
- 写新 kernel（任意大小，任意 CUDA 或 Triton）→ **kernel_deep**。
- 现有 kernel 已存在，只是要换接入路径 → **source_patch**。
- 唯一动作是翻 flag 但 SDK 该 op 不存在（落回 PyTorch fallback）、写不出 git diff → **不构成 target**，watchlist 标 `fail_on: dispatch_only`。

每个 target 写一句 `intervention_brief`（改哪里 + 大致怎么改）；step3 只回答“做什么 + 走哪条路”，不在 shortlist 阶段展开实现 taxonomy。

## 三条独立可机检 AC 与两套基线口径

每个 `kernel_deep` target 写独立 draft，包含 Run Context、Target Shape（直接粘贴 dominant 数组）、Goal、三条 AC、Path Boundaries、候选优化方向（按预期收益排序，每条标具体动作 + 收益来源 + numerical 风险）、Build/Test 命令骨架、Stop/Risk。

### AC-MICRO（micro-bench 提速）

- 改目标 kernel 段后：build → 符号检查（如 `nm -D --defined-only ... | c++filt | grep launch_<op>`）→ 运行 `bench_<op>.py` 解析 `<X.YZ> us/call ...`。
- 通过阈值：`us/call ≤ baseline_bench_us_per_call × (1 - target_pct/100)`。
- 不过进 STOP，不得提报这一轮。

### AC-E2E（graph-on profile 总耗时下降）

- 重跑 graph-on profile，workload 与 baseline 完全一致；解析 trace 中目标 op 总耗时与调用次数。
- 通过阈值：`candidate_total_us ≤ baseline_op_total_ms_in_trace × 1000 × (1 - target_e2e_pct/100)`。
- **额外硬条件**：trace 中目标 op 至少命中 1 次（hit=0 说明 dispatch 静默回 fallback，应回 scaffold 修，不在迭代中绕过）。
- 不过进 STOP。

### AC-LOGIT（数值等价）

- 用 e2e compare 工具做 logit/数值等价检查，diff 在 reference 默认阈值内。
- 失败立即回滚 kernel 改动到上一档并进 STOP。

**三条 AC 全部通过才算本 target round 达成；任何一条不过进 STOP，不允许“差一点等价”放过。**

### 两套基线口径不可混用

- `baseline_bench_us_per_call`：micro-bench 口径（base kernel 单次 us/call）→ **AC-MICRO** 基线。
- `sanity_check.baseline_op_total_ms_in_trace`：trace 口径（该 op 在 graph-on baseline trace 的总耗时）→ **AC-E2E** 基线。

## dominant shape、sanity check、micro-bench 与 scaffold hard exits

### dominant shape

- 定义：占比 ≥80% 的 **1–3 个**（典型 decode 主力 1 个 + prefill 1 个）。
- 若 unique_shapes 极多、top-3 合计不到 80%，列出所有 ≥5% 的 shape 一并作为覆盖目标。
- shape capture 的 workload 参数（`input-len`/`output-len`/`num-prompts`）必须与 baseline formal profiling **完全一致**；`num_prompts` 决定 decode batch size，`input_len` 决定 prefill shape。

### sanity check（强制）

```text
total_calls(from shape capture stdout) × baseline_us_per_call(from baseline trace)
  ≈ baseline_total_ms_for_this_op(from baseline trace)
# 误差 <10% 视为通过
```

误差 >10% 通常意味着：workload 参数没和 baseline 对齐（最常见）、printf 被 host-side 优化掉一部分（罕见）、baseline trace 中 op 名与 capture printf 的 name 对不上。

### micro-bench 契约

- 默认参数 = dominant shape 的 decode 主力（覆盖 ≥50%）；若 prefill shape 也在 dominant，加开关切第二档默认。
- 用 cudaEvent 包整个循环，**不要**每次 iter 前后同步；warmup ≥10、iters ≥100，避免一次性 launch 噪声。
- 输出末行必须为 `<us_per_call:float> us/call ...` 方便 grep 解析；在 base kernel 上跑一次，把数值写入 `baseline_bench_us_per_call`。

### scaffold hard exits（4 项全过才进 shape/plan）

| 检查 | 通过条件 |
|---|---|
| 1 `.so` 编出且符号齐 | 所有 target 对应 launcher 符号（`launch_<name>`）出现 |
| 2 smoke 全 APPLIED | 每个 target 对应 patch 行都出现 |
| 3 graph-on profile 命中 | trace 中每个 `my_vllm_opt::<name>` 至少出现 1 次 |
| 4 1-prompt e2e 语义不退化 | 输出合理，不是乱码、不报错 |

常见 failure 抽象：

- trace 看不到目标 op → dispatch 被 fallback 静默接管（`Xxx.enabled()` 返回 False 让上游走 native 路径）→ 加 patch 强制启用（若框架支持）。
- trace 有 hit 但输出乱码 → base kernel 错（dtype 转换/stride/bound check）→ 临时走 PyTorch fallback 确认 dispatch 链路后再修 kernel。
- 符号在但调用 segfault → argtypes 与 launcher 参数不一致 → 严格对齐 `c_void_p/c_float/c_int` 顺序。
- 编译工具找不到 → PATH/工具链；trace 为空 → 输出目录权限或版本不支持 `--profile`。

## 事实汇总原则与适用边界

- **总原则**：用户启动参数与 workload 固定；graph-on formal trace 是性能裁决主依据；PR 史/guide 只贡献候选灵感；确定性工作（scaffold/shape capture/draft/plan）不进入优化迭代执行器；同一时刻只能有一个迭代在跑（同源码树/容器），多 target 串行；汇总只抄执行器/记录的事实状态与 best metrics，不写 `verdict`/`next_action`/推测 remaining bottlenecks。
- **去依赖化**：源流程依赖外部编排插件与个人容器/路径；本卡仅提炼方法，不要求这些插件/容器/路径存在。`op_plan.json` schema 与工作台字段是来源约定，不是 vLLM 官方 API；源文档不含实测 benchmark 结果或收益记录。
- **与 MetaX companion 的关系**：MetaX/vllm_metax 特定的命中路径速断、SDK fused-op 速查、op_plan schema v5、clone/template 判定等见 [optimization-loop-dispatch](../../vllm/concepts/optimization-loop-dispatch.md)；本卡只保留可跨框架复用的输入合同/因果/分流/AC/dominant/sanity/事实汇总方法。

## 反模式与停止条件

- **把邻接率当数据依赖**：`A→B = N%` 必须先做因果分类；`runtime_internal` 直接丢。
- **Memcpy 不做 correlation-id 反查**：把 `Memcpy HtoA`/`DtoD` 直接当可编辑目标，常追到 runtime/graph replay。
- **把 enable flag 当 target**：唯一动作是翻 flag 但写不出 git diff（SDK 无该 op）→ 只能进 watchlist `fail_on: dispatch_only`。
- **shortlist 阶段就写实现结论**：shortlist 只回答做什么 + 走哪条路；具体 hook/kernel 设计留给 branch 的 draft。
- **只写一条 target 或 watchlist 一句话压下去**：必须分别写 fail 在哪条 gate；证据文档即使为空也要写“空”。
- **只检查 upstream 不看 SDK/已有 fused op（或反过来）**：会漏掉已 ship 的既有 op，或把名字存在误当本轮命中。
- **跳过 hard exit**：trace 中 hit=0 时 shape capture 的 printf 不会触发；先修 dispatch，不要用 0 行 capture 写 dominant shape。
- **把 micro-bench 提速当 e2e 收益**：必须同时通过 AC-MICRO、AC-E2E 与 AC-LOGIT，并记录 rejected variants。
- **无实测证据声称提升**：来源不含实测结果；没有在目标环境的命令/输出证据不得写收益数字。
- **停止条件（来源 step7）**：2 轮无 micro-bench 改进（边际 <2%）；logit 不等价且无法一个动作回滚；命中验证失败（hit=0）；收益已达 AC 阈值 1.5 倍。
- **风险**：prefill shape 退化导致 micro 提速但 e2e 反退化；dtype pack 后边界不齐（非 2 倍数、num_tokens=1 等）；smem 超限导致 launch fail/静默 fallback；编译期未报错的 `__launch_bounds__` 导致 register spill 反而变慢。
- **来源**：本卡通过 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录相对路径/SHA256/行数，不复制源仓大表或源码。
