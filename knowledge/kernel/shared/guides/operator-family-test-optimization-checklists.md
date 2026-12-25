---
type: Guide
title: MACA 算子族必测边界清单与 C500 优化提示：elementwise/layernorm/softmax/matmul/reduction
description: 从所引来源材料 maca_operator_skill 的五族参考页提炼跨族测试矩阵与正确性失败清单：每族必测输入（N=1/31/32/33/1023/1024/1025、大幅值、小方差、全等行、非 2 的幂尾部）、常见正确性失败、边界保护、归约中性值、fp32 accumulation、融合/mask 规则，以及源内模板冲突与到现有 operator/optimization/runbook 卡的导航；不含硬件实测，C500 硬件细节不重复收录。
tags:
- task.testing
- task.optimization
- task.validation
- topic.operators
- topic.precision
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-fam-elementwise
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/operator_families/elementwise.md#L1-L82
- key: a4k-fam-layernorm
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/operator_families/layernorm.md#L1-L89
- key: a4k-fam-softmax
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/operator_families/softmax.md#L1-L83
- key: a4k-fam-matmul
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/operator_families/matmul.md#L1-L72
- key: a4k-fam-reduction
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/operator_families/reduction.md#L1-L93
- key: a4k-fam-hardware-c500
  role: supporting
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/hardware/c500.md#L25-L64
- key: a4k-fam-routing
  role: supporting
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/routing.md#L88-L102
- key: a4k-fam-boundary-issue
  role: supporting
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca_operator_skill/references/issues/boundary_error.md#L26-L44
- key: a4k-fam-ut-templates
  role: supporting
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: maca_kernel_optimize_assistant/skills/maca-ut-builder/SKILL.md#L232-L536
aliases:
- operator-family-test-optimization-checklists
- 算子族必测清单
- 五族测试矩阵
- neutral value reduction
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
claims:
- id: five-family-test-inputs-and-failures
  kind: doc
  section: 五族必测输入与常见正确性失败
  scope:
    platforms: c500
  evidence:
  - a4k-fam-elementwise
  - a4k-fam-layernorm
  - a4k-fam-softmax
  - a4k-fam-matmul
  - a4k-fam-reduction
  note: 五族必测矩阵：elementwise 必测 total elements=1、小奇数 sizes、大 sizes、非 block size 整数倍、fp32、支持时 fp16、仅当规格要求时测试 broadcasting；layernorm 必测 B=1、N=1、N=31/32/33、N=1023/1024/1025、fp32、支持时 fp16、large B small N、small B large N、方差很小输入、数值幅度很大输入；softmax 必测 B=1、N=1、N=31/32/33、N=1023/1024/1025、fp32、支持时 fp16、较大正值和负值、所有元素完全相同的行；matmul 必测 M/N/K=1、奇数 dimensions、tile 邻近 15/16/17/31/32/33、non-square、fp32、支持时 fp16、large K、small M 或 small N；reduction 必测 reduction dim=1、31/32/33、1023/1024/1025、batch 小/归约维大、batch 大/归约维小、fp32、支持时 fp16/bf16、max/min 负值、sum/mean/variance 大幅值。常见正确性失败：elementwise flatten 错、tail 缺 bounds、需要 broadcast 却假设 strides 相同、写错 output index、integer overflow；layernorm 沿错 axis、mean/variance 用 fp16、假设 N 是 2 的幂、N>blockDim.x 或不能整除时缺 boundary check、gamma/beta 索引错、variance 精度不足、漏 eps；softmax 忘记 max subtraction、沿错 axis、假设 softmax dim 是 2 的幂、inactive max lane 用 0 而非 -inf、exp/sum 低精度、分母错；matmul 行列索引错、tile load/store 缺 guard、B row-major 索引错、tile 阶段间缺 syncthreads、fp16 累加；reduction 沿错 axis、output shape 错、假设 reduction
    size 2 的幂、inactive lane 缺边界、neutral 错、fp16 accumulation、block reduction 缺同步、多 block 写同 output 竞争。
- id: boundary-guards-neutral-and-fp32
  kind: doc
  section: 边界规则、中性值、精度与融合/掩码规则
  scope:
    platforms: c500
  evidence:
  - a4k-fam-elementwise
  - a4k-fam-layernorm
  - a4k-fam-softmax
  - a4k-fam-reduction
  - a4k-fam-boundary-issue
  note: 边界与精度规则：elementwise 总元素可能超过 2^31-1 时用 int64_t/size_t；仅当 wrapper 强制 contiguous 才假设连续；相邻线程映射相邻地址；layernorm 对 X/gamma/beta 每次 load 必须 `col<N` 保护、不要假设 N<=blockDim.x、用 `for (col=threadIdx.x; col<N; col+=blockDim.x)`，fp16/bf16 的 sum/squared sum、mean/variance 用 fp32，只在写最终 output 时 cast，tolerance 适度放宽但不得掩盖系统性错误；softmax 始终减 row max，max 归约未参与 lane 用 -inf、sum 用 0，每次 global load 检查 col<N；reduction 中性值 sum/mean=0、max=-inf、min=+inf、product=1，每次 load 用 `idx<valid_size` 保护；fp16/bf16 输入默认 fp32 accumulation；boundary_error 页推荐 `(col<N)?x[row*N+col]:neutral`，必测 N=1/31/32/33/1023/1024/1025。组合/掩码规则：masked softmax/log-softmax 优先消除重复 row max、exp-sum 或中间 mask 写回，但保持输入依赖、mask 语义与数值稳定；只允许依据 `tmp_check.cuh` 算子定义做 specialization，不得从黑盒测试脚本推断固定输入/mask/shape 预生成输出；pooling/reduction→linear 固定组合优先评估单 kernel fusion 减少 per-call allocation、host 初始化拷贝、中间 global buffer 和额外 launch；reduction→concat/duplicate 组合优先让 producer 直接写重复输出位置，避免中间 buffer、D2D copy 与额外 launch，同时保持 axis/channel subset/输出布局语义。
- id: optimization-hints-and-template-conflicts
  kind: doc
  section: 优化方向、源内模板冲突与不重复收录的硬件提示
  scope:
    platforms: c500
  evidence:
  - a4k-fam-elementwise
  - a4k-fam-layernorm
  - a4k-fam-softmax
  - a4k-fam-matmul
  - a4k-fam-reduction
  - a4k-fam-hardware-c500
  - a4k-fam-routing
  - a4k-fam-ut-templates
  note: 五族优化方向（来源）：elementwise 1D grid-stride loop，512 threads/block、float4/half2、只读输入可评估 __ldg、104-SM grid 覆盖、对大规模连续 tensor 可选 capped grid-stride（如 104*32、104*64 候选，不假设 cap 越大越好）、融合简单链式操作；layernorm 小 N warp reduction、中等 N block reduction、按 hidden dim 调 block size、N 大且 contiguous/aligned 用向量化、避免不必要同步；softmax 小 N warp、中等 block、N 调 block、中间值尽量留寄存器、小固定 N 可特化；matmul shared-memory tiling、相邻线程映射相邻 output、coalesced load、按 target 调 tile、通用 matmul 手写通常比成熟库实现慢，只有 fusion/小固定 shape/非标准 layout 等特殊约束才优化 custom；reduction warp 内归约、shared 只用于 cross-warp partials、block 独占 output 时避免 global atomic、单 block 无法高效覆盖才 two-stage。源 c500.md 的硬件提示（64-lane warp、512 threads、104 SM、32 bank、2048 threads、64KB shared、shared 复用≥2 次、float4/half2）已在 KB 硬件/优化卡覆盖，本卡不重复抄录；其中寄存器口径与其它已核实来源冲突，不在本卡复述。**源内模板冲突**：ut-builder 生成模板的 elementwise 用 `int size`（与 >2^31 需 int64/size_t 规则不一致）；reduction 初值写 `-FLT_MAX`（与 max 中性值 -inf 规则不一致）；softmax 初值写 `-1e30f`（与 -inf 规则不一致）；这些模板只能作为起点，边界用例需按本卡规则修正。局部路由：问题只出现在一个家族/修复依赖语义/置信中低 → 优先改 operator family；跨家族/通用/与算子语义无关
    → 才提升到 issues 页；不确定时先改局部。
- id: checklist-boundaries
  kind: doc
  section: 来源边界与相关卡
  scope:
    platforms: c500
  evidence:
  - a4k-fam-elementwise
  - a4k-fam-layernorm
  - a4k-fam-softmax
  - a4k-fam-matmul
  - a4k-fam-reduction
  - a4k-fam-hardware-c500
  note: 来源是 maca_operator_skill 的五族参考页与 routing/issue 文档，偏通用 GPU 风格 checklist，doc-only、无 C500 实测；部分规则与现有 operator/optimization/runbook 卡重叠。本卡只提供跨族必测矩阵/失败清单/中性值/融合规则与冲突提示，不重复现有卡正文，也不把来源中的项目流程阈值当硬件结论。与现有卡：operators/{elementwise,layernorm,rmsnorm,dense-gemm,reduction-scan,activation}、runbooks/{silent-wrong-answer,vector-access-boundary-fault,warp-lane-assumption,wave64-partial-mask,reduction-bottleneck}、optimizations/{vectorized-loads,shared-memory-tiling,occupancy-tuning}、[kernel-test-tolerance-and-data-domain](kernel-test-tolerance-and-data-domain.md)、[precision-guard](precision-guard.md)。
---
**直接结论**：按五族必测矩阵覆盖边界/分布与常见失败，先按规则页修正 ut-builder 模板中的 `int size`、`-FLT_MAX`、`-1e30f` 等冲突，再做优化与性能判断；本卡不含 C500 实测。查硬件细节与现有算子/优化卡时跳转 [c500](../../../metax/hardware/guides/c500.md) 与 [memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)；数值/容差设计跳转 [kernel-test-tolerance-and-data-domain](kernel-test-tolerance-and-data-domain.md)，失败标签路由跳转 [kernel-optimization-failure-taxonomy](kernel-optimization-failure-taxonomy.md)。

## 五族必测输入与常见正确性失败

本卡汇总所引来源材料 `maca_operator_skill/references/operator_families/` 五族清单，用作测试设计与失败分类的 cross-family checklist。来源是 doc 规则（部分偏通用 GPU 风格），无 C500 实测；C500 硬件细节已在现有硬件/优化卡覆盖，本卡不重复收录。

| 族 | 必测输入 | 常见正确性失败 |
|---|---|---|
| elementwise | total elements=1；小奇数 sizes；大 sizes；非 block size 整数倍；fp32；支持时测试 fp16；仅当规格要求时测试 broadcasting | linear index→tensor dims flatten 错；tail 缺 bounds check；需要 broadcast 时假设 strides 相同；写错 output index；index 计算 integer overflow |
| layernorm | B=1；N=1；N=31/32/33；N=1023/1024/1025；fp32；支持时 fp16；large B small N；small B large N；方差很小输入；数值幅度很大输入 | 沿错 axis reduction；mean/variance 用 fp16 accumulation；假设 N 是 2 的幂；N>blockDim.x 或不能整除时缺 boundary checks；gamma/beta 索引错；variance 精度不足；忘记 `sqrt(var+eps)` 的 eps |
| softmax | B=1；N=1；N=31/32/33；N=1023/1024/1025；fp32；支持时 fp16；较大正值和负值；所有元素完全相同的行 | 忘记 max subtraction；沿错 axis；假设 softmax dimension 是 2 的幂；inactive max lanes 用 0 而非 -inf；exp/sum 低精度；normalization denominator 错 |
| matmul | M/N/K=1；奇数 dimensions；tile 附近 15/16/17/31/32/33；non-square；fp32；支持时 fp16；large K；small M 或 small N | 行列索引映射错；忘记保护 tile loads/stores；row-major layout 混淆导致 B indexing 错；tile 阶段间缺 `__syncthreads()`；用 fp16 累加 fp16 |
| reduction | reduction dim=1、31/32/33、1023/1024/1025；batch 小/归约维大；batch 大/归约维小；fp32；支持时 fp16/bf16；max/min 用 negative values；sum/mean/variance 用大幅值输入 | 沿错 axis；output shape 错；假设 reduction size 是 2 的幂；inactive lane 缺边界；neutral element 错；fp16 accumulation；block reduction 缺 synchronization；多 block 写同一 output 竞争 |

## 边界规则、中性值、精度与融合/掩码规则

### 边界与数值规则

- **elementwise**：total element 数可能超过 `2^31-1` 时用 `int64_t`/`size_t`；只有 wrapper 强制 contiguous inputs 时才假设连续；相邻线程映射相邻地址；第一版保持简单正确。
- **layernorm**：每次加载 `X[row,col]`、`gamma[col]`、`beta[col]` 都必须用 `col < N` 保护；不要假设 `N <= blockDim.x`；用 `for (int col = threadIdx.x; col < N; col += blockDim.x)` 处理多列；fp16/bf16 的 sum、squared sum、mean、variance 用 fp32；只在写最终 output 时 cast；fp16 tolerance 可适度放宽，但不要用 tolerance 掩盖系统性错误。
- **softmax**：不要假设 softmax dimension 是 2 的幂；max 归约未参与 lane 用 `-inf` 中性值，sum 归约用 `0`；每次 global load 用 `col < N` 检查；始终减去 row max；fp16/bf16 input 使用 fp32 intermediates。
- **reduction**：先识别 reduction axis 与 output shape；fp16/bf16 默认 fp32 accumulation；每次 global load 做边界检查；未参与 lane 的中性值：`sum/mean: 0`、`max: -inf`、`min: +inf`、`product: 1`；每次 load 用 `idx < valid_size` 保护。
- **boundary_error issue 页**：反例 `float v = x[row*N+col]; // col may be >= N`；推荐 `(col < N) ? x[row*N+col] : neutral`；sum 用 0、max 用 -inf；必测 `N = 1, 31, 32, 33, 1023, 1024, 1025`；边界 guard 引入 branch，正确性稳定后再优化。

### 组合/掩码 softmax 与组合算子

- **masked softmax / log-softmax**：优先消除重复的 row max、exp-sum 或中间 mask 写回，但必须保持输入依赖、mask 语义与数值稳定规则。
- **只依据语义 specialization**：只允许依据 `tmp_check.cuh` 中的算子定义做 specialization；**不得从黑盒测试脚本推断固定输入、mask 或 shape 常量来预生成输出**。
- **pooling/reduction → linear**：固定语义组合优先评估单 kernel fusion，减少 per-call allocation、host 初始化拷贝、中间 global buffer 和额外 launch；只允许利用 `tmp_check.cuh` 中真实存在的常量/生成逻辑，不能从测试脚本推断数据规律。
- **reduction → concat/duplicate**：优先让 producer 直接写入重复输出位置，避免中间 buffer、device-to-device copy 和额外 launch；必须保持 `tmp_check.cuh` 中的 axis、channel subset 与输出布局语义。

## 优化方向、源内模板冲突与不重复收录的硬件提示

### 五族优化方向（来源）

- **elementwise**：1D grid-stride loop；512 threads/block、float4/half2、只读输入可评估 `__ldg()`、104-SM grid 覆盖作为候选（每次只评估一个方向）；对大规模连续 elementwise 可按全量元素直接发射数万 blocks 时优先实测 capped grid-stride（如 `104*32`、`104*64` 候选），**不要假设 cap 越大越好**；layout 允许时连续线性访问；融合简单链式操作。
- **layernorm**：small N 用 warp-level reduction；moderate N 用 block-level reduction；按 hidden dimension 调 block size；N 大、contiguous 且 aligned 时用 vectorized loads；避免不必要 synchronization；按 64-lane warp 重新检查 reduction/shared partials。
- **softmax**：small N warp-level；moderate N block-level；按 N 调 block size；intermediate 尽量留寄存器；重复任务可考虑 small fixed N 特化路径；按 64-lane warp 检查 reduction/broadcast/mask（不要沿用写死 32-lane 模板）。
- **matmul**：shared-memory tiling；相邻线程映射相邻 output；coalesced loads；按 target 调 tile size；结合 shared memory 32-bank conflict、寄存器压力与 occupancy 实测，必要时 padding；**实用规则：通用 matmul 手写简单 kernel 通常比成熟库实现慢，只有存在 fusion、小固定 shape 或非标准 layout 等特殊约束时才优化 custom matmul**。
- **reduction**：每个 warp 内 warp-level reduction；shared memory 只用于 cross-warp partials；按 reduction dimension 调 block size；一个 block 可独占 output 时避免 global atomics；只有一个 block 无法高效覆盖 reduction 时才用 two-stage；优先 shuffle/shared partials，避免 hot path global atomic。

### 不重复收录的 C500 硬件提示

来源 `hardware/c500.md` 列出的 C500 提示（warp=64、512 threads/block、104 SM、32 banks×4B、2048 threads、64KB shared、`__ldg`、`float4`/`half2`、shared 复用至少 2 次、避免 hot path global atomic 等）已在知识仓现有硬件与优化卡中覆盖，本卡不重复抄录，也不把其中与其他来源冲突的寄存器口径带入；需要时参考 [c500](../../../metax/hardware/guides/c500.md)、[maca-execution-model](../../../metax/hardware/guides/maca-execution-model.md)、[memory-hierarchy](../../../metax/hardware/guides/memory-hierarchy.md)、[shared-memory-tiling](../optimizations/shared-memory-tiling.md)、[occupancy-tuning](../optimizations/occupancy-tuning.md)。

### 源内模板冲突（必须按本卡规则修正）

| 模板位置 | 模板写法 | 冲突/风险 |
|---|---|---|
| ut-builder elementwise 模板（SKILL 第 232-536 行） | `<op>_kernel_ori(..., int size)` | 总元素可能 >2^31-1；规则要求 `int64_t`/`size_t` |
| ut-builder reduction 模板 | 初值 `-FLT_MAX`（max） | 中性值规则要求 `-inf`；`-FLT_MAX` 对全负/极值/NaN 语义可能与 `-inf` 不同 |
| ut-builder softmax 模板 | `float max_val = -1e30f;` | 中性值规则要求 `-inf`；极大负数输入下 `-1e30f` 可能高于真实 max |
| ut-builder 模板 | `tmp_ori.cuh` 与 `tmp_use.cuh` 初始相同 | 仅作起点，不能证明优化正确性 |

这些是来源生成模板与来源规则页之间的内部不一致；写测试/实现时以边界规则与数值测试为准，不要把模板初值当规范。

### 局部优先路由

`routing.md`：问题只出现在一个算子家族、证据基于一两个任务、修复依赖算子语义 → 优先更新 `operator_families/`；同类问题跨多个算子家族、修复显然通用、与算子语义无关 → 优先 `issues/`；不确定时先改算子家族文件（局部编辑比全局规则更安全）。

## 来源边界与相关卡

- **来源与证据**：来自所引来源材料 `maca_operator_skill` 的五族参考页、hardware/c500.md、routing.md、issues/boundary_error.md 与 ut-builder 模板；全部为 doc/模板静态文本，**没有 C500 实测、没有性能收益或精度数值验证**。
- **与现有卡重叠**：本卡只做跨族必测矩阵/失败清单/中性值/融合规则/冲突提示，不复制现有卡正文：
  - 算子卡：[elementwise](../operators/elementwise.md)、[layernorm](../operators/layernorm.md)、[rmsnorm](../operators/rmsnorm.md)、[dense-gemm](../operators/dense-gemm.md)、[reduction-scan](../operators/reduction-scan.md)、[activation](../operators/activation.md)。
  - 排障卡：[silent-wrong-answer](../runbooks/silent-wrong-answer.md)、[vector-access-boundary-fault](../runbooks/vector-access-boundary-fault.md)、[warp-lane-assumption](../runbooks/warp-lane-assumption.md)、[wave64-partial-mask](../runbooks/wave64-partial-mask.md)、[reduction-bottleneck](../runbooks/reduction-bottleneck.md)。
  - 优化/测试卡：[vectorized-loads](../optimizations/vectorized-loads.md)、[shared-memory-tiling](../optimizations/shared-memory-tiling.md)、[occupancy-tuning](../optimizations/occupancy-tuning.md)、[kernel-test-tolerance-and-data-domain](kernel-test-tolerance-and-data-domain.md)、[precision-guard](precision-guard.md)、[kernel-optimization-failure-taxonomy](kernel-optimization-failure-taxonomy.md)。
- **反例：把必测矩阵当完整测试集**。矩阵只列关键边界/分布点；真实业务 shape、dtype 组合、stride 布局与广播模式仍需按算子契约补充。
- **反例：用 template 初值掩盖边界错误**。ut-builder reduction/softmax 的 `-FLT_MAX`/`-1e30f` 会掩盖全负数/极大负值的 max 错误；应按 `-inf` 规则测试。
- **来源**：本卡通过 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录相对路径/SHA256/行数，不复制源仓大表或源码。
