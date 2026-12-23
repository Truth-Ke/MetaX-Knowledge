---
type: Guide
title: 算子迭代验收门禁与基准证据有效性：正确性优先、同入口、同步/预热、容差与拒绝规则
description: 从所引来源材料验证流程/接受策略/分析器/结果 schema 与两份模板汇总厂商无关的基准证据门禁：正确性通过前不做性能结论；原始与优化版本同入口、同输入、同用例集；预热与设备同步（比较逐迭代同步与成对 event 包循环的计时偏差）；四标签缺失/错误 kernel/不同 shape dtype/后验改输入判无效；tolerance 不得放宽掩盖系统性错误；重复运行查方差；单用例改善不泛化；报告含 pass/fail 与 rejected variants；不导入来源 runtime_ratio 分档阈值/轮次数。
tags:
- task.validation
- task.debugging
- topic.performance
- topic.tooling
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-gate-verification-flow
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/verification.md#L44-L49
- key: a4k-gate-verification-labels
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/verification.md#L72-L128
- key: a4k-gate-benchmark-bug
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/issues/benchmark_bug.md#L7-L40
- key: a4k-gate-operator-skill
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/SKILL.md#L285-L294
- key: a4k-gate-analyzer
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_skill_evolver/references/analyzer.md#L5-L30
- key: a4k-gate-acceptance-policy
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_skill_evolver/references/acceptance_policy.md#L5-L51
- key: a4k-gate-result-schema
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_skill_evolver/references/result_schema.md#L84-L92
- key: a4k-gate-vllm-compare
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L294-L342
- key: a4k-gate-vllm-timing
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: vllm_e2e/gemm/skills/gemm-gen-case/scripts/template/src/tmp_test.cu#L143-L171
- key: a4k-gate-ut-timing
  role: implementation
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L597-L644
- key: a4k-gate-precision-error
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/issues/precision_error.md#L22-L37
- key: a4k-gate-layernorm-precision
  role: reference
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/operator_families/layernorm.md#L59-L64
aliases:
- kernel-iteration-acceptance-gates
- 基准证据门禁
- benchmark 有效性
- runtime_ratio 验证
- rejected variants
platforms:
- unknown
claims:
- id: hard-correctness-same-entry-gates
  kind: doc
  section: 正确性优先、同入口同输入与硬拒绝条件
  scope:
    platforms: any
  evidence:
  - a4k-gate-verification-flow
  - a4k-gate-benchmark-bug
  - a4k-gate-acceptance-policy
  - a4k-gate-result-schema
  - a4k-gate-operator-skill
  note: 正确性未通过不得做性能测试/不得信任其 benchmark；acceptance_policy 的硬正确性门禁：任何已解决正确性用例失败、failing task 更差、编辑改变 operator semantics、编辑鼓励对错误 kernel 做基准测试 → 拒绝更新。基线一致性门禁：原始版本缺失、验证流程要求的四个输出标签缺失、原始版与优化版没有通过同一个验证入口运行、tmp_check/tmp_use 缺失、correctness failed、基准缺设备同步或预热、runtime_ratio 只在挑选出来的单个用例上变好 → 拒绝任何基于性能的更新。result_schema 规则：compile.passed=false 不诊断性能；correctness.passed=false 不信任性能结果；required_output_tags_present=false 或 same_unit_test_entry_as_baseline=false 判 invalid；缺 synchronization 分类为 benchmark_bug；读取/利用测试源码内容得到的优化策略不得沉淀为可复用经验；runtime_ratio 只是执行证据一部分。op skill 硬规则：正确性通过前绝不优化；不要修改公共函数接口除非规格允许；不新增不必要 include/不支持 intrinsic 不得强行引入；不要相信错误实现 benchmark；不要用不同性能用例做比较；没有实测证据不要声称有性能提升；用于保留/回退决策的版本必须可由 commit/日志回溯。
- id: timing-warmup-sync-and-bias
  kind: code
  section: 预热、设备同步、两种计时方式与报告字段
  scope:
    platforms: any
  evidence:
  - a4k-gate-benchmark-bug
  - a4k-gate-verification-labels
  - a4k-gate-vllm-timing
  - a4k-gate-vllm-compare
  - a4k-gate-ut-timing
  note: benchmark_bug 规则：只有正确性通过后才做基准测试；使用预热和设备同步；优化前后使用同一个验证入口；测试必须输出四个标签（时间前后、ratio、precision）；按用例报告延迟和 ratio；四标签不完整则性能证据无效；不要测 Python overhead 而误当 kernel 时间；不要比较不同 shape/dtype；不要在原始计时后修改测试输入。计时方式偏差需在报告说明：一份生成模板采用每迭代 `cudaEventRecord(start)`→launch→`cudaEventRecord(stop)`→`cudaEventSynchronize(stop)`→`cudaEventElapsedTime` 累加后求平均（每迭代同步会引入同步/launch gap 敏感度）；vLLM 模板采用一对 `mcEventRecord(start,stream)` 包住 repeat 循环、`mcEventRecord(stop,stream)` 后同步再 elapsed/repeat（并注意 use_beta 时计时用 beta_zero、计时后再用 beta_actual 跑一次比对）。两者不能直接混比。vLLM 模板报告字段：kThreshold=1e-2、NaN/Inf 置 max_diff=1000 并 break、统计 error_count/max_error_diff、打印 `max_diff (all N elems)`/`errors_above_threshold`/`error_rate`/`max_error_diff`、前 20 个 mismatch、result_is_right=(max_diff<threshold)；错误基准会误导后续优化，宁可拒绝本轮结果，也不要依据无效测量做决策。
- id: tolerance-variance-and-reporting
  kind: doc
  section: 容差不掩盖错误、重复运行与报告/拒绝记录
  scope:
    platforms: any
  evidence:
  - a4k-gate-precision-error
  - a4k-gate-layernorm-precision
  - a4k-gate-benchmark-bug
  - a4k-gate-analyzer
  - a4k-gate-acceptance-policy
  note: 容差：fp16/bf16 reduction 默认 fp32 accumulation；softmax 先减 max；LayerNorm mean/variance 用 fp32；按 dtype 设合理 tolerance，但不要放宽到掩盖真实 bug；过宽 tolerance 会隐藏错误，先修数值稳定性再调 tolerance；报告 max absolute error 与 max relative error；layernorm fp16 tolerance 可适度放宽但不要掩盖系统性错误。重复运行：多次重跑基准测试检查方差（benchmark_bug 症状含多次运行方差很高）；同一报告包含基线和优化结果；检查无正确性回归。analyzer 证据有效性 6 问：编译通过？正确性通过？四标签齐全？同一验证入口？使用预热和设备同步？runtime_ratio 大于预期噪声？任一否则归 benchmark_bug 或不做性能更新。接受策略：局部优先（较小编辑优于较宽编辑）；证据有限时优先算子家族而非全局规则；reference 瘦身门禁（不写个人路径/case/task ID/source log path，不写完整 Evidence/runtime 表/rejected variants 长段，把单次案例压缩为一两条短规则）；回归失败时拒绝候选、保留上一版本、把失败编辑存入拒绝记录。报告应包含是否达标与 rejected variants（来源 acceptance/skill 的交付字段：最佳正确版本、性能报告、ITERATIONS.md，含每轮目标/候选策略/编译结果/四标签/保留或回退原因、最终保留版本、rejected variants、验证命令、剩余风险）。
- id: acceptance-gates-source-boundaries
  kind: doc
  section: 适用边界与反例
  scope:
    platforms: any
  evidence:
  - a4k-gate-acceptance-policy
  - a4k-gate-verification-labels
  - a4k-gate-result-schema
  - a4k-gate-benchmark-bug
  note: 本卡从所引来源材料流程文档与模板抽取厂商无关的验收门禁；来源同时包含项目特定约定（如四个标签字面、opt_test 验证入口、runtime_ratio 分档阈值、9 轮迭代、质量 bound 等），这些阈值/轮次不作为通用门槛导入本卡。本卡也不含实际性能测量；正确性/性能结果需在目标环境按同一 harness 复现。反例：把 correctness=False 的 benchmark 当有效；原始版与优化版用不同入口/输入/shape/dtype 比较；缺预热或缺设备同步；只报告单次/单精心挑选 case 改善；为通过测试而放宽 tolerance；修改测试脚本或读取测试常量生成非语义等价实现；在 reference/知识卡写入完整日志路径或敏感信息。
---
**直接结论**：没有通过正确性检查的 benchmark 一律无效；性能结论必须来自同入口、同 workload/输入、四标签完整、预热并同步的重复测量，tolerance 不得放宽来掩盖系统性错误。与 [build-reproducibility](../runbooks/build-reproducibility.md) 的源码/二进制溯源、[precision-guard](precision-guard.md) 的精度检查互补：构建产物不可追溯时先看 build-reproducibility，数值误差异常时先看 precision-guard；需要具体计时/ratio 方向差异时跳转 [maca-standalone-ut-harness](maca-standalone-ut-harness.md)。

## 正确性优先、同入口同输入与硬拒绝条件

本卡汇总所引来源材料验证/接受策略/结果 schema/分析器与模板中的**通用基准证据门禁**；与 [build-reproducibility](../runbooks/build-reproducibility.md) 的源码/二进制溯源和 [precision-guard](precision-guard.md) 的精度检查互为补充。

### 硬正确性门禁

若出现以下情况，拒绝任何优化/更新：

- 任何之前已解决的正确性用例失败；
- failing task 变得更差；
- 编辑改变了 operator semantics；
- 编辑鼓励对错误 kernel 做基准测试。

### 基线一致性门禁（性能更新必须全过）

- 原始版本（baseline）存在且可回溯；
- 验证流程要求的**四个输出标签**（time_before_opt、time_after_opt、runtime_ratio、precision）完整；
- 原始版本和优化版本通过**同一个验证入口**运行（同一目录/同一脚本入口）；
- 基线/优化文件（如 tmp_check/tmp_use）存在；
- correctness passed；
- 基准测试使用**预热与设备同步**；
- `runtime_ratio` 不是只在精心挑选的单个用例上变好（需覆盖约定用例集，不能只看一个）。

### 结果有效性规则

- `compile.passed == false` → 不诊断性能。
- `correctness.passed == false` → 不信任性能结果。
- `validity.required_output_tags_present == false` → 性能证据分类为 invalid。
- `performance.same_unit_test_entry_as_baseline == false` → 性能证据分类为 invalid。
- 基准缺 synchronization → 分类为 `benchmark_bug`。
- 若优化证据显示读取或利用了测试源码（如测试脚本/tmp_test.cu）内容，不将该策略沉淀为可复用优化经验。
- `runtime_ratio` 只是执行证据的一部分；是否继续优化、轮次预算和停止条件由当前策略与运行日志决定，不由结果 schema 定义固定阈值。

### 其它硬规则（来自算子 skill）

- 正确性通过前**绝不**优化。
- 不要修改公共函数接口，除非任务规格明确允许。
- 不要新增不必要的 include；不支持的 intrinsic 不得强行引入。
- 不要相信错误实现的 benchmark。
- 不要使用不同的性能用例做比较。
- 没有实测证据，不要声称有性能提升。
- 任何用于保留或回退决策的版本都必须可由提交记录和迭代日志回溯。

## 预热、设备同步、两种计时方式与报告字段

### benchmark_bug 规则

- 只有正确性通过后才做基准测试。
- 使用预热和设备同步。
- 优化前后使用**同一个验证入口**（同一目录/脚本）和同一用例集合。
- 测试必须输出四个标签（时间前后、ratio、precision）；**如果四个输出标签不完整，则将性能证据视为无效**。
- 按用例报告延迟和 ratio。
- 不要测量 Python overhead 而误当 kernel 时间；不要比较不同 shape/dtype；不要在原始计时后修改测试输入。
- 多次重新运行基准测试；同一报告中包含基线与优化结果；检查不存在正确性回归。
- 错误基准会误导后续优化：**宁可拒绝本轮结果，也不要依据无效测量做决策**。

### 两种计时实现与偏差

| 来源模板 | 计时方式 | 偏差/注意事项 |
|---|---|---|
| ut-builder 生成协议 / 19_ReLU 示例 | 每次迭代：`cudaEventRecord(start)`→launch→`cudaEventRecord(stop)`→`cudaEventSynchronize(stop)`→`cudaEventElapsedTime` 累加后 `/test_count` | 每迭代同步会串行化并包含 event/sync 开销；对 launch-bound 小 kernel 会放大测时；报告需注明 |
| vLLM GEMM 模板 | warmup 后 `mcStreamSynchronize(stream)`，一对 `mcEventRecord(start,stream)` 包住 repeat 循环，`mcEventRecord(stop,stream)` 后同步再 `mcEventElapsedTime/repeat` | 降低每迭代同步开销但可能隐藏尾延迟/launch gap；若 `use_beta=true`，计时阶段用 `beta_zero=0`，计时后再用真实 `beta_actual` 跑一次做精度比对 |
| gemm testgen 模板 | 一对 `cudaEventRecord(start)`/`stop` 包住 repeat 循环、`cudaDeviceSynchronize()` 后 elapsed/repeat | 详见 [maca-standalone-ut-harness](maca-standalone-ut-harness.md) 的时间单位/ratio 方向差异 |

### 报告字段与模板

vLLM 模板比较段（`exec_mode==0`）给出的报告字段可作为通用参考：

- `kThreshold = 1e-2`（模板阈值，不是推荐通用容差）。
- 逐元素 `diff = abs(C_blas - C_wmma)`；NaN/Inf 将 `max_diff` 置 `1000`、`error_count++` 并 break；diff>threshold 计 error_count、更新 `max_error_diff`、打印前 20 个 mismatch。
- 打印 `max_diff (all N elems): ..., errors_above_<threshold>: ...`、`error_rate: %.4f%%`、`max_error_diff (above threshold)`。
- `result_is_right = (max_diff < threshold)`。
- 单 kernel 模式（`exec_mode != 0`）跳过比较并把 `result_is_right=false`（避免把未运行的一边误判）。

来源报告/验收交付还要求公开 pass/fail、保留策略、rejected variants、验证命令与剩余风险（具体项目报告模板字段不必原样套用，但信息应可回溯）。

## 容差不掩盖错误、重复运行与报告/拒绝记录

### 容差与数值稳定性

- fp16/bf16 reduction 默认使用 fp32 accumulation；softmax 使用 max-subtraction；LayerNorm mean/variance 使用 fp32 intermediate。
- 按 dtype 设置合理 tolerance，但**不要放宽到掩盖真实 bug**；过宽 tolerance 会隐藏错误；先修数值稳定性，再调 tolerance。
- 报告 max absolute error 与 max relative error。
- LayerNorm 来源补充：fp16 tolerance 可适度放宽，但不要用 tolerance 掩盖系统性错误。

### 分析器证据有效性 6 问

判定性能瓶颈标签前先检查：① 编译是否通过？② 正确性是否通过？③ 四个输出标签是否齐全？④ 原始/优化是否同一验证入口？⑤ 基准是否使用预热和设备同步？⑥ `runtime_ratio` 是否大于预期测量噪声？任一答案为否 → 分配 `benchmark_bug` 或避免基于性能的更新。

### 接受策略与局部优先

- 优先较小编辑而不是较宽编辑；证据有限时优先选择算子家族编辑，而不是全局问题规则编辑。
- Reference 瘦身门禁：拒绝写入个人路径、case id、task id 或 source log path；拒绝写入完整 Evidence 段落、runtime 表或完整 rejected variants；拒绝为单次案例新增长段落（应压缩为一到两条短规则）；拒绝把外部案例库检索职责转移到 reference 文本。
- 回归失败时：拒绝候选技能、保留上一版本、把失败编辑存入拒绝记录。
- 迭代报告/日志应覆盖：实际读取的参考文件与原因、每轮目标/候选策略/编译结果/四个输出标签/保留或回退原因、对应提交记录、最终保留版本、rejected variants、验证命令、剩余风险。

## 适用边界与反例

- **适用边界**：本卡从所引来源材料流程文档与模板抽取厂商无关的门禁；来源中的项目特定约定（四标签字面、`opt_test` 验证入口、`runtime_ratio` 分档阈值、9 轮迭代、某些 bound）**不作为通用性能门槛**导入。来源材料不含实际性能测量或硬件观测；所有结果需在目标环境用同一 harness 复现。
- **反例：correctness=False 就报告性能**：即使计时数字好看也无效；先修正确性。
- **反例：不同入口/输入/shape/dtype 比较**：原始版和优化版必须同入口、同 workload、同输入；禁止事后只改测试输入或换 dtype 再比。
- **反例：缺预热/缺设备同步**：首次 launch 冷启动与异步未完成会让 ratio 失真；基准必须预热并同步（按所选计时方式）。
- **反例：把单用例改善当通用收益**：只在精心挑选的一个 case 变好不构成通用优化；需完整用例集和重复运行方差检查。
- **反例：为过测试放宽 tolerance 或修改测试脚本**：属于掩盖系统性错误/作弊，必须拒绝；优化仅允许改候选实现，不利用测试脚本的固定输入/tolerance 生成非语义等价实现。
- **反例：读取/利用测试源码内容沉淀经验**：result_schema 明确禁止把这种策略当可复用优化经验。
- **来源**：本卡通过 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录相对路径/SHA256/行数，不复制源仓大表或源码。
