---
type: Guide
title: 算子优化失败/瓶颈标签分类法：11 类标签、证据判据与 runbook 路由
description: 汇总所引来源材料中的 MACA 算子优化问题分类法：compile_error/runtime_memory_error/indexing_error/boundary_error/shape_or_axis_error/precision_error/race_or_sync_error/benchmark_bug/memory_bottleneck/parallelism_bottleneck/reduction_bottleneck 的定义、常见证据、唯一主标签规则、analyzer 证据有效性 6 问与优先级顺序、局部优先路由，以及到现有 runbook 的导航；属于分类/判据索引，不含实测。
tags:
- task.debugging
- task.optimization
- topic.debugging
- topic.performance
- topic.operators
- task.validation
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-failure-labels
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_skill_evolver/references/failure_labels.md#L1-L143
- key: a4k-analyzer
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_skill_evolver/references/analyzer.md#L1-L67
- key: a4k-routing
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/routing.md#L1-L102
- key: a4k-result-schema
  role: supporting
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_skill_evolver/references/result_schema.md#L1-L92
- key: a4k-issue-compile
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/issues/compile_error.md#L1-L37
- key: a4k-issue-runtime-memory
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/issues/runtime_memory_error.md#L1-L39
- key: a4k-issue-boundary
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/issues/boundary_error.md#L1-L44
- key: a4k-issue-precision
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/issues/precision_error.md#L1-L37
- key: a4k-issue-memory
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/issues/memory_bottleneck.md#L1-L53
- key: a4k-issue-parallelism
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/issues/parallelism_bottleneck.md#L1-L35
- key: a4k-issue-reduction
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/issues/reduction_bottleneck.md#L1-L37
- key: a4k-issue-benchmark
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/issues/benchmark_bug.md#L1-L40
- key: a4k-verification
  role: constraint
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/verification.md#L44-L49
- key: a4k-softmax-rules
  role: constraint
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/operator_families/softmax.md#L73-L76
aliases:
- 失败标签分类
- kernel-optimization-failure-taxonomy
- failure_labels
- benchmark_bug
platforms:
- unknown
claims:
- id: eleven-labels
  kind: doc
  section: 11 类标签与常见证据
  scope:
    platforms: any
  evidence:
  - a4k-failure-labels
  note: 11 个标签定义：compile_error（kernel/extension 编译失败：编译器报错、缺符号、模板实例化失败、PyBind 导出错误）；runtime_memory_error（可编译但崩溃/内存 runtime 错：非法访问、地址未对齐、启动失败但错误不明确、launch 后设备错误）；indexing_error（数值在错位置/像转置/特定行列不匹配/顺序值小输入暴露映射错）；boundary_error（edge shape、非 2 的幂、tail 失败：N=1024 过 N=1025 失败、误差在最后几个元素、非整倍数向量路径）；shape_or_axis_error（输出 shape 错、沿错轴归约/归一化）；precision_error（误差过大：fp32 过 fp16 失败、abs/rel 误差大、normalize/softmax/reduction 不稳定）；race_or_sync_error（同输入多次结果不同、换小 block 消失、shared 归约不一致）；memory_bottleneck（正确但有效带宽低/访存不合并/重复 global load/简单 elementwise 比基线慢）；parallelism_bottleneck（block 太少/单 block 工作过多/occupancy 低/单线程串行循环过多）；reduction_bottleneck（串行归约/同步过多/global atomic 竞争/softmax、layernorm、reduction 慢）；benchmark_bug（缺设备同步、编译时间计入、错误 kernel 被测得快、基线/自定义输入不同）。
- id: single-primary-label-and-routing
  kind: doc
  section: 唯一主标签、证据有效性与局部优先路由
  scope:
    platforms: any
  evidence:
  - a4k-failure-labels
  - a4k-analyzer
  - a4k-routing
  note: 使用且仅使用一个主标签；次要标签只帮助路由上下文，更新仍只指向一个文件。Analyzer 在判定性能瓶颈标签前先做证据有效性 6 问：编译通过？正确性通过？测试输出四个必需标签齐全？原始版和优化版来自同一个验证入口？基准测试使用预热和设备同步？runtime_ratio 大于预期测量噪声？任一答案为否就分配 benchmark_bug 或不作性能更新。标签优先级：compile_error → runtime_memory_error → correctness 标签（indexing/boundary/shape_or_axis/precision/race_or_sync）→ benchmark_bug → performance 标签（memory/parallelism/reduction_bottleneck）。目标文件选择：证据只来自一个算子家族、修复依赖 operator semantics、confidence 中/低 → 优先 operator_families/{operator_type}.md；同类问题跨多个算子家族、通用平台 guidance、与算子语义无关 → 优先 issues/{label}.md；不确定时先更新算子家族文件（局部编辑更安全）。
- id: issue-page-guidance
  kind: doc
  section: 八类问题页要点与路由缺口
  scope:
    platforms: any
  evidence:
  - a4k-issue-compile
  - a4k-issue-runtime-memory
  - a4k-issue-boundary
  - a4k-issue-precision
  - a4k-issue-memory
  - a4k-issue-parallelism
  - a4k-issue-reduction
  - a4k-issue-benchmark
  - a4k-routing
  note: 现有 issues 页只覆盖 8 个标签：compile_error、runtime_memory_error、boundary_error、precision_error、memory_bottleneck、parallelism_bottleneck、reduction_bottleneck、benchmark_bug；failure_labels 中的 indexing_error、shape_or_axis_error、race_or_sync_error 没有对应 issues 页，路由时需落到 operator_families 或新增页。issue 页统一结构：使用时机/典型表现/常见原因/反例或修复/验证/风险。runtime_memory_error 五步修复：所有 global load/store 加 bounds check；核对输入输出 size/stride；要求 contiguous 的 wrapper 强制 contiguous 或拒绝不支持布局；在 alignment/tail 证明正确前禁用 vectorized path；用最小 failing shape 复现。boundary_error 必测 N=1/31/32/33/1023/1024/1025，sum 中性值 0、max 用 -inf，guard 反例 x[row*N+col]（col 可能 ≥N）→ (col<N)?x[...]:neutral；边界 guard 可能引入 branch，正确性稳定后再优化。memory_bottleneck 坐标反例 threadIdx.x*stride+blockIdx.x 使相邻线程相距很远 → 推荐 blockIdx.x*blockDim.x+threadIdx.x；只在 alignment/tail 正确时用 vectorized load。precision_error 规则：fp16/bf16 reduction 默认 fp32 累加、softmax 先减 max、LayerNorm mean/variance 用 fp32 intermediate、按 dtype 设合理 tolerance 但不放宽到掩盖 bug。reduction_bottleneck 先确认正确性与边界 guard，再用 block/warp
    级归约、按 row/segment 分配 block、仅当减少重复 global read 时才引入 shared；softmax 避免每个 output 重复计算 row max/sum。benchmark_bug 规则：正确性通过后才基准；预热并设备同步；优化前后同验证入口；四标签缺失即证据无效；按用例报告延迟与 runtime_ratio；多次重跑并在同一报告包含基线与优化。
- id: validity-and-prohibitions
  kind: doc
  section: 结果有效性规则与禁止事项
  scope:
    platforms: any
  evidence:
  - a4k-analyzer
  - a4k-result-schema
  - a4k-issue-benchmark
  - a4k-verification
  - a4k-softmax-rules
  note: result_schema 有效性规则：compile.passed=false 不诊断性能；correctness.passed=false 不信任性能结果；validity.required_output_tags_present=false 或 performance.same_unit_test_entry_as_baseline=false 将性能证据判为 invalid；基准缺 synchronization 分类为 benchmark_bug；若优化证据读取/利用了测试源码（如 src/tmp_test.cu）内容，不要把该策略沉淀为可复用优化经验；runtime_ratio 只是执行证据一部分，继续优化/轮次预算/停止条件由当前策略与运行日志决定。Analyzer 禁止（analyzer.md 列出的 4 条）：从无效基准证据推断性能瓶颈；为一个 failure 提多个 edits；把局部 failure 过度泛化成 global rule；把其他平台规则引入 MACA 技能文件。验证/黑盒边界禁止（verification.md 与 operator_families/softmax.md）：不得读取、分析或修改 tmp_test.cu 相关信息，只通过 bash run.sh 观察编译/运行结果与四标签；tmp_ori.cuh/tmp_check.cuh 是只读语义/性能基线，仅 tmp_use.cuh 可编辑；不得利用测试脚本中的固定输入、mask、shape 常量、tolerance 或校验逻辑生成非语义等价实现；softmax specialization 只允许依据 tmp_check.cuh 中的算子定义。
- id: runbook-routing
  kind: doc
  section: 与仓内 runbook 的路由
  scope:
    platforms: any
  evidence:
  - a4k-routing
  - a4k-failure-labels
  note: 路由文档按需加载：实现阶段只加载硬件上下文、验证流程、一个算子家族文件与可预见高风险 issue 页；正确性调试阶段只加载匹配失败标签的 issue；性能优化阶段只加载匹配实测瓶颈的 issue；不要一次加载全部问题页以免上下文污染。对应仓内 symptom runbook 见下节相对链接（silent-wrong-answer、silent-no-launch、vector-access-boundary-fault、int-overflow、strided-layout-misread、warp-lane-assumption、wave64-partial-mask、cache-layout-mismatch、split-k-accumulation-drift、compute/memory/launch-bound、pipeline-stalls、atomic-contention、reduction-bottleneck、register-pressure、shared-memory-pressure、low-occupancy、wave-tail、moe-expert-imbalance、moe-routing-corruption、build-reproducibility）。
- id: source-boundaries
  kind: doc
  section: 来源边界与反例
  scope:
    platforms: any
  evidence:
  - a4k-failure-labels
  - a4k-analyzer
  - a4k-result-schema
  note: 全部规则来自所引来源材料的分类/分析/路由文档，属 doc 经验规则，无设备实测；issue 页很薄且部分术语来自通用 GPU 调试习惯，不能当硬件结论。不要把“某标签出现”理解为根因已确认：必须按 evidence 判据做最小验证并只尝试一个修复方向；性能标签必须在编译与正确性通过与 benchmark 有效性检查之后才成立。源文档未给出所有 11 标签的完整 issue 页，缺页标签需在 card/runbook 中显式说明并优先落到 operator family 或补充页。
---
**直接结论**：先用唯一主标签给失败/瓶颈分类，再用 6 问排除无效 benchmark 证据，并按“局部优先”路由；标签只是验证起点，不是根因结论。需要做精度专项检查时跳转 [precision-guard](precision-guard.md)；如果性能数字或四标签本身可疑，先按 [kernel-iteration-acceptance-gates](kernel-iteration-acceptance-gates.md) 判断证据是否有效；构建或二进制不可追溯时跳转 [build-reproducibility](../runbooks/build-reproducibility.md)。

## 11 类标签与常见证据

该分类法来自 `maca_skill_evolver` 的失败标签文档。**使用且仅使用一个主标签**；只有在有助于路由上下文时才允许次要标签，但更新仍只指向一个文件。

| 主标签 | 定义 | 常见证据（来源原文要点） |
|---|---|---|
| `compile_error` | kernel 或 extension 编译失败 | 编译器报错、缺少符号、模板实例化失败、PyBind 导出错误 |
| `runtime_memory_error` | 可编译，但崩溃或报告内存相关 runtime error | 非法内存访问、地址未对齐、启动失败但错误不明确、kernel 启动后设备错误 |
| `indexing_error` | 输出不匹配，表现为索引映射错误 | 数值出现在错误位置、输出看起来像被转置、特定行/列不匹配、带顺序值的小输入暴露映射错误 |
| `boundary_error` | edge shapes、非 2 的幂 sizes 或 tail elements 上失败 | N=1024 过但 N=1025 失败、N=32 过但 N=33 失败、误差出现在最后几个元素附近、向量化路径在非整倍数尺寸失败 |
| `shape_or_axis_error` | 沿错误维度计算或返回错误 shape | 输出 shape 错、沿错轴归约、本应沿隐藏维归一化却沿 batch 维计算 |
| `precision_error` | 数值误差过大，通常与 dtype 有关 | fp32 过但 fp16 失败、绝对/相对误差很大、归一化/softmax/归约数值不稳定 |
| `race_or_sync_error` | 结果不确定或表明缺少同步 | 相同输入多次运行输出不同、换较小 block size 后错误消失、shared memory 归约结果不一致 |
| `memory_bottleneck` | 正确性通过，但访存低效导致性能差 | 有效带宽低、访存不合并、重复读全局内存、简单 elementwise 比基线慢 |
| `parallelism_bottleneck` | 正确性通过，但并行度不足或 launch 配置不合理导致性能差 | block 数太少、单 block 承担过多工作、occupancy 偏低、单 thread 串行循环过多 |
| `reduction_bottleneck` | 正确性通过，但 reduction-heavy 计算很慢 | 串行归约、同步过多、global atomic 竞争严重、softmax/layernorm/reduction 很慢 |
| `benchmark_bug` | benchmark 或 test harness 不可靠/错误 | 缺少设备同步、误把编译时间计入测量、错误 kernel 被基准成很快、基线与自定义实现使用不同输入 |

## 唯一主标签、证据有效性与局部优先路由

**Analyzer 证据有效性 6 问**（判定性能瓶颈标签前先逐项检查）：

1. 编译是否通过？
2. 正确性是否通过？
3. 测试是否输出验证流程要求的四个标签（时间前后、ratio、precision）？
4. 原始版本和优化版本是否来自同一个验证入口？
5. 基准测试是否使用预热和设备同步？
6. `runtime_ratio` 是否大于预期测量噪声？

任一答案为否 → 分配 `benchmark_bug`，或避免基于性能做更新。

**标签优先级**（从上到下取第一个适用者）：

```text
compile_error
runtime_memory_error
correctness labels: indexing_error / boundary_error / shape_or_axis_error / precision_error / race_or_sync_error
benchmark_bug
performance labels: memory_bottleneck / parallelism_bottleneck / reduction_bottleneck
```

**目标文件选择（局部优先）**：

- 优先 `operator_families/{operator_type}.md`：证据只来自一个算子家族、修复依赖 operator semantics、confidence 为 medium/low。
- 优先 `issues/{label}.md`：同类问题出现在多个算子家族、规则是通用平台 guidance、修复与 operator semantics 无关。
- `routing.md` 补充：不确定时先更新算子家族文件；局部编辑比全局规则更安全。执行前以算子家族为主键，执行后以失败/瓶颈标签为主键；按阶段按需加载，避免上下文污染和无关优化规则过早应用。

## 八类问题页要点与路由缺口

**路由缺口**：`failure_labels.md` 有 11 个标签，但 `routing.md` 的 issue 页清单只有 8 个：`compile_error`、`runtime_memory_error`、`boundary_error`、`precision_error`、`memory_bottleneck`、`parallelism_bottleneck`、`reduction_bottleneck`、`benchmark_bug`。`indexing_error`、`shape_or_axis_error`、`race_or_sync_error` 目前没有对应 issue 页，遇到时应先落到相应 `operator_families` 文档或补充新页。

issue 页统一采用六段结构：使用时机 / 典型表现 / 常见原因 / 反例与修复 / 验证 / 风险。关键内容：

- **runtime_memory_error 五步修复**：① 为所有 global load/store 加 bounds checks；② 检查输入/输出 tensor 的 size 与 stride；③ 若 kernel 要求 contiguous，在 wrapper 强制 `.contiguous()` 或拒绝不支持布局；④ 在 alignment 与 tail handling 被证明正确前禁用 vectorized path；⑤ 用最小 failing shape 复现。只修崩溃可能留下静默错误结果，修后必须跑正确性。
- **boundary_error 必测与反例**：始终测试 `N = 1, 31, 32, 33, 1023, 1024, 1025`；反例 `float v = x[row * N + col]; // col may be >= N`，推荐 `(col < N) ? x[row * N + col] : neutral`；sum 中性值 `0`，max 中性值 `-inf`。边界 guard 会引入 branch，正确性稳定后再优化。
- **memory_bottleneck 坐标映射反例**：`int idx = threadIdx.x * stride + blockIdx.x;` 让相邻线程映射到相距很远的地址；推荐 `int idx = blockIdx.x * blockDim.x + threadIdx.x;`，使 contiguous 时相邻线程访问相邻元素。vectorization/fusion 可能引入边界与 alignment bug，只有 alignment 与 tail handling 正确时才用。
- **parallelism_bottleneck**：典型是 grid 相对数据太小、单 block 串行处理太多工作、small shape 受 launch overhead 支配、block 过大/寄存器/shared 导致 occupancy 低；增加 grid coverage、用 grid-stride loop、固定性能用例调 block size，避免靠昂贵 atomics 增加并行度；验证要覆盖 small/medium/large，不能只看一个精选用例。
- **reduction_bottleneck**：先确认正确性与边界 guard，再用 block/warp 级归约替代单线程串行，按 rows/segments 分配 blocks，仅当能减少重复 global read 时引入 shared，softmax 避免每个 output 重复算 row max/sum；测试非 2 的幂 reduction size 与 fp16/bf16 precision 不回归。
- **precision_error**：fp16/bf16 reduction 默认 fp32 accumulation；softmax 使用 max-subtraction；LayerNorm mean/variance 用 fp32 intermediate；按 dtype 设合理 tolerance 但不要放宽到掩盖真实 bug；先修数值稳定性再调 tolerance；报告 max absolute/relative error。
- **benchmark_bug**：症状包括缺设备同步、原始/优化使用不同入口或输入、正确性失败仍报性能、`runtime_ratio` 只在单个精选 case 变好、多次运行方差高；规则是正确性通过后才基准、预热并同步、优化前后使用同一验证入口、四个输出标签完整、按用例报告；四标签缺失即判无效；宁可拒绝本轮结果。

## 结果有效性规则与禁止事项

来自 `result_schema.md` 的有效性规则：

- `compile.passed == false` → 不诊断性能。
- `correctness.passed == false` → 不信任性能结果。
- `validity.required_output_tags_present == false` → 性能证据分类为 invalid。
- `performance.same_unit_test_entry_as_baseline == false` → 性能证据分类为 invalid。
- 基准缺 synchronization → 分类为 `benchmark_bug`。
- 若优化证据显示读取或利用了测试源码（如 `src/tmp_test.cu`）内容，不将该策略沉淀为可复用优化经验。
- `runtime_ratio` 只是执行证据的一部分；是否继续优化、轮次预算和停止条件由当前策略与运行日志决定。

### Analyzer 禁止事项（来自 `analyzer.md`）

- 不要从无效基准测试证据推断性能瓶颈。
- 不要为一个 failure 提出多个 edits。
- 不要将局部 failure 过度泛化成 global rule。
- 不要将其他平台规则引入 MACA 技能文件。

### 验证/黑盒边界禁止（来自 `verification.md` 与 `operator_families/softmax.md`）

- 不得读取、分析或修改 `tmp_test.cu` 相关信息，只通过 `bash run.sh` 观察编译/运行结果与四个输出标签。
- `tmp_ori.cuh`（或 `tmp_check.cuh`）是只读语义/性能基线；仅 `tmp_use.cuh` 是唯一可编辑候选实现。
- 不得利用测试脚本中的固定输入、mask、shape 常量、tolerance 或校验逻辑来生成非语义等价实现。
- 对 masked softmax / log-softmax 的组合优化，只允许依据 `tmp_check.cuh` 中的算子定义做 specialization。

## 与仓内 runbook 的路由

分类法只负责“先给问题贴对主标签并选对下一步”，具体症状处置交给现有排障卡：

- 正确性/静默错误：[silent-wrong-answer](../runbooks/silent-wrong-answer.md)、[silent-no-launch](../runbooks/silent-no-launch.md)、[vector-access-boundary-fault](../runbooks/vector-access-boundary-fault.md)、[int-overflow](../runbooks/int-overflow.md)、[strided-layout-misread](../runbooks/strided-layout-misread.md)、[cache-layout-mismatch](../runbooks/cache-layout-mismatch.md)、[split-k-accumulation-drift](../runbooks/split-k-accumulation-drift.md)、[attention-merge-empty-state](../runbooks/attention-merge-empty-state.md)、[moe-routing-corruption](../runbooks/moe-routing-corruption.md)。
- 并行/归约/wave 语义：[warp-lane-assumption](../runbooks/warp-lane-assumption.md)、[wave64-partial-mask](../runbooks/wave64-partial-mask.md)、[reduction-bottleneck](../runbooks/reduction-bottleneck.md)、[atomic-contention](../runbooks/atomic-contention.md)、[wave-tail](../runbooks/wave-tail.md)、[moe-expert-imbalance](../runbooks/moe-expert-imbalance.md)。
- 性能瓶颈：[compute-bound](../runbooks/compute-bound.md)、[memory-bound](../runbooks/memory-bound.md)、[launch-bound](../runbooks/launch-bound.md)、[low-occupancy](../runbooks/low-occupancy.md)、[pipeline-stalls](../runbooks/pipeline-stalls.md)、[register-pressure](../runbooks/register-pressure.md)、[shared-memory-pressure](../runbooks/shared-memory-pressure.md)。
- 构建、版本与编译：[arch-gated-kernel](../runbooks/arch-gated-kernel.md)、[op-schema-drift](../runbooks/op-schema-drift.md)、[build-reproducibility](../runbooks/build-reproducibility.md)。

## 来源边界与反例

- 本卡是 **doc 规则索引**，不含硬件实测或性能数字；分类法来源是所引来源材料的文档，issue 页很薄且部分措辞沿用通用 GPU 调试习惯，引用前需结合当前算子、固定来源与观测。
- **反例：把标签当作根因**。例如“结果不稳定”贴 `race_or_sync_error` 只说明应检查同步/竞争，不等于已经证明哪一处缺同步；仍需按 issue 页的验证步骤做最小复现。
- **反例：在 evidence 无效时优化性能**。缺预热、缺设备同步、四标签缺失或不同验证入口的 benchmark 证据，即使 `runtime_ratio` 好看，也不能作为优化依据；应先归 `benchmark_bug`。
- **反例：把多个局部 failure 合并成大规则**。Analyzer 明确要求一个 failure 一个 edit，避免把单一算子家族的临时修复泛化为全局规则。
- 所有 locator 经 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录，不复制源仓大表或源码。
