---
type: Guide
title: Roofline 与性能指标解读：四阶段循环、手算 gap、Stall/Bank Conflict/Occupancy 边界与反例
description: metax_kernelopt_wiki 三篇来源的 Roofline 优化方法论与指标解释：Profile→Compute Gaps→Identify Bottleneck→Optimize 四阶段循环与一次一因素；AI/带宽利用率/Compute Gap/Bandwidth Gap/Roofline Ceiling/Roofline Gap 公式与示意手算（算力屋檐 vs 带宽屋檐）；AI 高低 + gap 分流表与判断模板；Stall 信号边界（issue-side，非逐 warp stall reason）、bank conflict 主/辅证据与 padding/swizzle/tile layout 处理、occupancy 归因与“低 occupancy 不一定坏”；性能与正确性反例表（__restrict__ 回退、ILP unroll、tile 过大、过度 barrier、atomic contention、warmup 污染、shuffle mask、尾块、精度顺序等）；同 shape/输入/编译 A/B、warmup、性能+正确性+精度验证纪律。
tags:
- task.optimization
- task.validation
- task.debugging
- topic.performance
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: roofline-scope
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/roofline-methodology.md#L1-L8
- key: roofline-loop
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/roofline-methodology.md#L9-L19
- key: roofline-formulas
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/roofline-methodology.md#L20-L34
- key: roofline-triage
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/roofline-methodology.md#L35-L45
- key: roofline-order
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/roofline-methodology.md#L46-L56
- key: roofline-verify
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/optimize/roofline-methodology.md#L57-L68
- key: metric-boundary
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/performance-metric-interpretation.md#L1-L17
- key: metric-roofline
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/performance-metric-interpretation.md#L18-L39
- key: metric-stall
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/performance-metric-interpretation.md#L40-L52
- key: metric-bank
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/performance-metric-interpretation.md#L53-L76
- key: metric-occupancy
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/performance-metric-interpretation.md#L77-L89
- key: metric-template
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/performance-metric-interpretation.md#L90-L98
- key: pitfalls-record
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/optimization-pitfalls.md#L7-L18
- key: pitfalls-perf
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/optimization-pitfalls.md#L19-L33
- key: pitfalls-correctness
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/optimization-pitfalls.md#L34-L46
- key: pitfalls-usage
  role: primary
  resource: sources/evidence/agent4kernel-trace/manifest.tsv
  observation: obs-agent4kernel-trace-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/optimization-pitfalls.md#L47-L54
aliases:
- roofline-and-metric-interpretation
- Roofline 指标解读
- compute gap
- bandwidth gap
- roofline gap
- stall 指标边界
- 优化踩坑库
platforms:
- c500
claims:
- id: four-stage-loop-and-order
  kind: doc
  section: 四阶段循环与优化顺序
  scope:
    platforms:
    - c500
  evidence:
  - roofline-scope
  - roofline-loop
  - roofline-order
  locator: metax_kernelopt_wiki/wiki/optimize/roofline-methodology.md#L9-L19
  note: Roofline 用于把 kernel 实测性能放在“算力上限”和“带宽上限”之间判断优化方向；适合做迭代决策，不替代源码、汇编和正确性检查。边界分工：工具采集流程另见 profiling-tools；指标含义和信号解释见 performance-metric-interpretation；本文只回答“拿到 Roofline 和指标后下一轮怎么选优化方向”。四阶段循环：(1) Profile：采集耗时、FLOPs、Bytes、Achieved Bandwidth、Roofline 位置和关键 stall；(2) Compute Gaps：计算 compute gap、bandwidth gap、roofline gap；(3) Identify Bottleneck：判断当前更像 compute-bound、memory-bound 还是 under-roof；(4) Optimize：选择一个最小可验证修改并重新采集同一 shape。每轮只改一个主要因素，多改动一起上会让收益和回退难以归因。优化顺序：1) 先修正确性和稳定性，避免在错误结果上优化；2) 先处理明显的 private memory、越界、同步错误和无效 launch；3) memory-bound 优先减少数据搬运，再考虑更复杂的 shared memory staging；4) compute-bound 先确认实际指令路径，再调整 tile、dtype 和循环结构；5) under-roof 优先查 stall、shared memory conflict 和 occupancy；6) 每轮记录 shape、输入分布、编译选项、耗时和关键指标。
- id: roofline-formulas-worked-examples
  kind: doc
  section: 基本公式与手算示例
  scope:
    platforms:
    - c500
  evidence:
  - roofline-formulas
  - metric-roofline
  - roofline-verify
  locator: metax_kernelopt_wiki/wiki/optimize/roofline-methodology.md#L20-L34
  note: 公式（百分比展示时 gap ×100）：AI = FLOPs / Bytes；Bandwidth Utilization = Achieved Bandwidth / Peak Bandwidth；Compute Gap = 1 - Measured FLOPS / Peak FLOPS；Bandwidth Gap = 1 - Achieved Bandwidth / Peak Bandwidth；Roofline Ceiling = min(Peak FLOPS, AI * Peak Bandwidth)；Roofline Gap = 1 - Measured FLOPS / Roofline Ceiling。量纲：AI(FLOP/Byte) × Peak Bandwidth(Byte/s) = FLOP/s；Achieved Bandwidth = Bytes / 实测时间，Measured FLOPS = FLOPs / 实测时间。手算示例（示意数值、非实测；设 Peak FLOPS=80 TFLOP/s、Peak BW=2 TB/s）：(A) FLOPs=2.0e12、Bytes=2.0e9 → AI=1000 FLOP/B；Roofline Ceiling=min(80e12, 1000×2e12)=80e12 FLOP/s（算力屋檐）；Measured FLOPS=60e12 → 时间=2.0e12/60e12=0.03333 s，Achieved BW=2.0e9/0.03333=60 GB/s，Bandwidth Utilization=60e9/2e12=0.03；Compute Gap=1-60/80=0.25（25%），Bandwidth Gap=1-0.03=0.97（97%），Roofline Gap=1-60/80=0.25（25%）。AI 高且 Compute Gap 高、带宽远未饱和，按计算路径排查。(B) FLOPs=2.0e11、Bytes=8.0e9 → AI=25 FLOP/B；Roofline Ceiling=min(80e12, 25×2e12)=50e12 FLOP/s（带宽屋檐）；Measured FLOPS=20e12 → 时间=0.01 s，Achieved BW=8.0e9/0.01=800 GB/s，Bandwidth
    Utilization=800e9/2e12=0.40；Compute Gap=1-20/80=0.75（75%），Bandwidth Gap=1-0.40=0.60（60%），Roofline Gap=1-20/50=0.60（60%）。AI 低且 Bandwidth Gap 高 → 访存密集且带宽未吃满，查合并/向量化/重复读写/cache 命中。(C) 同 AI=25、屋檐 50e12，Measured FLOPS=45e12 → 时间=2.0e11/45e12≈0.004444 s，Achieved BW=8.0e9/0.004444≈1.8e12 B/s=1800 GB/s，Bandwidth Utilization=0.90，Bandwidth Gap=0.10，Compute Gap=1-45/80=0.4375，Roofline Gap=1-45/50=0.10；AI 低但带宽接近峰值 → 典型 memory-bound，优先减少 bytes 或提高数据复用。验证要求（同页）：同一 shape、同一输入分布、同一编译选项做 A/B；保留 warmup，统计稳定区间；同时检查性能、正确性和精度；只把可复现的收益写入经验库。
- id: metric-interpretation-and-triage
  kind: doc
  section: 指标解读与分流策略
  scope:
    platforms:
    - c500
  evidence:
  - metric-boundary
  - metric-roofline
  - metric-template
  - roofline-triage
  locator: metax_kernelopt_wiki/wiki/ref/performance-metric-interpretation.md#L9-L17
  note: 指标解释使用边界：单个指标只提供信号，不能独立证明根因；解释必须结合 kernel 类型、shape、源码、汇编和优化前后 A/B 对比；mcProfiler stall layout 是 issue-side 统计信号，不等同于逐 warp stall reason（不能当完整 warp 级 stall 归因）；Roofline 判断回答“理论上限在哪里”和“离上限有多远”，不直接给出唯一代码修改。Roofline 解读：AI 低且 Bandwidth Gap 高 → 访存密集且带宽未吃满，查访存合并、向量化、重复读写、cache 命中；AI 低但带宽已接近峰值 → 典型 memory-bound，优先减少 bytes 或提高数据复用；AI 高但 Compute Gap 高 → 计算路径未吃满，查 MMA/MTE 使用、指令 mix、依赖链、occupancy；Roofline Gap 高 → 理论上限内仍有空间，查 stall、bank conflict、同步、tail effect。方法论分流：Memory-bound（AI 低、带宽上限限制性能）→ 减少 bytes、合并访存、向量化、提高 cache 命中、增加数据复用；Compute-bound（AI 高、计算峰值限制性能）→ 检查 MMA/MTE 路径、减少类型转换、展开热循环、提高指令吞吐；Under-roof（离当前屋檐远）→ 查 occupancy、stall、bank conflict、同步、依赖链、tail effect；Mixed（多个信号同时明显）→ 先处理最小、风险最低且证据最强的瓶颈。判断模板：慢且带宽低 → 非合并访问/重复读写/并行度不足，优先查 global load/store、cache hit、grid/block；慢且 shared efficiency 低 → bank conflict，查 shared layout、padding、swizzle；慢且 compute gap 高 → 计算路径未吃满，查指令 mix、MMA/MTE、数据类型；慢且 NOP/issue bubble 高 → 依赖链或延迟隐藏不足，查 load/compute 重排、double buffering、occupancy；优化后性能涨但结果错 → 边界、精度或同步问题。
- id: stall-bank-conflict-occupancy
  kind: doc
  section: Stall、Bank Conflict 与 Occupancy 边界
  scope:
    platforms:
    - c500
  evidence:
  - metric-stall
  - metric-bank
  - metric-occupancy
  locator: metax_kernelopt_wiki/wiki/ref/performance-metric-interpretation.md#L53-L76
  note: Stall 信号：VLS pipeline stall 高 → vector load/store 或 memory path 压力，需结合 bandwidth、cache hit rate、global bytes；WSM/BSM/shared 相关 stall 高 → shared-memory issue pressure 偏高，但不能单独证明 bank conflict；VALU stall 高 → vector compute path、依赖链或类型转换压力，需结合计算指令占比和源码热路径；NOP 或 issue bubble 高 → 延迟隐藏不足、同步、依赖链或 occupancy 不足，需结合 IPC、active wave 和 timeline。Shared memory / bank conflict：主证据是 shared memory access efficiency 明显低于预期、average conflict cycles per instruction 明显升高、kernel 确实存在 shared memory load/store；辅助证据是 WSM/BSM/shared 相关 stall 高、Cycle Trace 中 shared-memory 指令占比高、shared load/store 指令数量明显增加、shared memory footprint 影响 occupancy。判断 bank conflict 优先看 shared memory access efficiency 和 conflict cycles，WSM/BSM/shared stall 只是辅助信号。常见处理：padding（在冲突维度增加偏移）、swizzle（用 XOR 或重排打散 bank 映射）、调整 tile layout（分离搬运布局和计算布局）、减少无必要的 shared memory 往返。Occupancy 反映每个 AP 上能同时驻留的 wave/block 数量；低 occupancy 可能来自：block size 太小不能填满 PEU、mtreg/streg 使用量过高、shared memory footprint 过大、grid 数量不足或 tail effect 明显。低 occupancy 不一定是坏事：若
    kernel 已接近 Roofline 上限，继续提高 occupancy 可能没有收益；若同时存在 long-latency stall 或 issue bubble，occupancy 才更可能是有效优化方向。
- id: pitfalls-performance-correctness
  kind: doc
  section: 优化反例：性能与正确性
  scope:
    platforms:
    - c500
  evidence:
  - pitfalls-record
  - pitfalls-perf
  - pitfalls-correctness
  - pitfalls-usage
  locator: metax_kernelopt_wiki/wiki/ref/optimization-pitfalls.md#L19-L46
  note: 踩坑库只作排查入口，是否命中必须结合源码、汇编、性能指标和 A/B 测试；记录格式为现象/风险/识别方式/修复方向/适用范围。性能反例：加 `__restrict__` 后性能回退 → 编译器调度或别名假设变化导致退化，识别=A/B benchmark+汇编对比，修复=回退保留稳定版本，常见于指针多、访存复杂 kernel；ILP unroll 无收益 → memory/controller 已饱和，展开只增寄存器压力，识别=bandwidth/stall/寄存器变化，修复=优先减少访存或提高复用，常见于 memory-bound kernel；shared memory 向量宽度过大 → WSM/BSM pressure 上升或 occupancy 下降，识别=shared 指令/stall/occupancy，修复=降低向量宽度或调整 tile，常见于 tiling/staging；tile 过大 → shared footprint 过大、常驻 wave 下降，识别=static shared bytes/occupancy，修复=缩小 tile 或减少 stage，常见于 GEMM/transpose/reduce；过度 barrier → pipeline bubble 增加、异步搬运无法覆盖计算，识别=timeline/stall/总耗时，修复=移动或合并 barrier，常见于 shared memory 优化；重复 global load → bandwidth 被重复读写消耗，识别=global bytes/load 指令数，修复=cache/WSM staging 或融合 pass，常见于多 pass 算子；atomic contention → 序列化导致吞吐下降，识别=atomic 指令/热点地址，修复=分层归约、私有化后合并，常见于 reduce/scatter；warmup 污染 benchmark → 首次 launch 慢导致误判，识别=多轮耗时分布，修复=丢弃 warmup、固定统计窗口，所有 benchmark。正确性反例：padding 与异步搬运 layout 冲突 → 搬运地址正确但计算读取错位，识别=非对齐 shape/shared layout 检查，修复=分离搬运布局和计算布局，常见于 shared tiling；32-bit
    shuffle mask → C500 wave=64 下部分线程未参与，识别=边界 shape/半 wave 对比，修复=使用覆盖 64 线程的 mask，常见于 reduce/softmax；向量化 load 元素数误判 → 只读到部分元素或读错类型，识别=scalar/vector A/B，修复=按字节数重新核对打包，常见于 bf16/int8/fp8；尾块 predicator 不完整 → 越界读写或漏写输出，识别=非整数倍 shape，修复=补齐边界判断和默认值，常见于 GEMM/transpose/copy；shared memory 未初始化 → 输出随机或 NaN，识别=初始化 shared/固定输入，修复=明确填充恒等元，常见于 reduce/pooling；低精度转换顺序改变 → 误差突然放大，识别=dtype-specific tolerance，修复=固定转换路径和舍入语义，常见于 fp16/bf16/fp8。使用方式：按现象定位候选条目 → 用“识别方式”做最小验证 → 只尝试一个修复方向 → 修改后同时跑性能和精度防护 → 条目不匹配时记录新反例。
- id: verification-and-evidence-discipline
  kind: doc
  section: 验证要求与证据纪律
  scope:
    platforms:
    - c500
  evidence:
  - roofline-verify
  - metric-boundary
  - pitfalls-usage
  - roofline-loop
  locator: metax_kernelopt_wiki/wiki/optimize/roofline-methodology.md#L57-L68
  note: 每轮优化验证：同一 shape、同一输入分布、同一编译选项做 A/B；保留 warmup 并统计稳定区间；同时检查性能、正确性和精度；只把可复现的收益写入经验库。结合指标使用边界：单指标只提供信号不能独立证明根因，必须结合 kernel 类型、shape、源码、汇编和优化前后 A/B；Roofline 只回答理论上限与差距，不直接给唯一代码修改；踩坑条目需按识别方式最小验证、一次只试一个修复方向，并在修改后同时跑性能和精度防护。每轮只改一个主要因素并记录 shape、输入分布、编译选项、耗时和关键指标，避免多改动叠加导致收益/回退不可归因。所有手算/公式结果均为 doc 级说明，不作为实测性能结论。
gaps: []
---
## 直接结论

- Roofline 用于定位方向与迭代：先算 AI、带宽利用率与 compute/bandwidth/roofline gap，再用 Roofline Ceiling/Gap 判断 memory-bound、compute-bound、under-roof 或 mixed；每轮只改一个主要因素并做同 shape A/B。
- 单指标不能证明根因，stall layout 是 issue-side 统计信号；bank conflict 以 shared access efficiency 与 conflict cycles 为主证据，低 occupancy 在接近上限时不一定有害；所有手算数值均为示意、非实测。
- 需要核对字段/阈值来源时跳转 [c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)；需要从症状做分诊时跳转 [profiling-bottleneck-triage](../runbooks/profiling-bottleneck-triage.md)。

## 四阶段循环与优化顺序

Roofline 用于把 kernel 的实测性能放到“算力上限”和“带宽上限”之间，判断优化方向；它适合做**迭代决策**，不能替代源码、汇编和正确性检查。边界分工：工具采集流程见 [profiling-toolchain](profiling-toolchain.md)；指标含义与信号解释由下方章节展开；本卡回答“拿到 Roofline 和指标后下一轮怎么选优化方向”。

| 阶段 | 要产出什么 |
|---|---|
| 1. Profile | 采集耗时、FLOPs、Bytes、Achieved Bandwidth、Roofline 位置和关键 stall |
| 2. Compute Gaps | 计算 Compute Gap、Bandwidth Gap、Roofline Gap |
| 3. Identify Bottleneck | 判断当前更像 compute-bound、memory-bound 还是 under-roof |
| 4. Optimize | 选择一个最小可验证修改，重新采集同一 shape |

**每轮只改一个主要因素**：多个修改一起上会让收益和回退都难以归因。

优化顺序（源文档建议）：

1. 先修正确性和稳定性，避免在错误结果上优化。
2. 先处理明显的 private memory、越界、同步错误和无效 launch。
3. memory-bound 优先减少数据搬运，再考虑更复杂的 shared memory staging。
4. compute-bound 先确认实际指令路径，再调整 tile、dtype 和循环结构。
5. under-roof 优先查 stall、shared memory conflict 和 occupancy。
6. 每轮记录 shape、输入分布、编译选项、耗时和关键指标。

## 基本公式与手算示例

```text
AI = FLOPs / Bytes
Bandwidth Utilization = Achieved Bandwidth / Peak Bandwidth
Compute Gap = 1 - Measured FLOPS / Peak FLOPS
Bandwidth Gap = 1 - Achieved Bandwidth / Peak Bandwidth
Roofline Ceiling = min(Peak FLOPS, AI * Peak Bandwidth)
Roofline Gap = 1 - Measured FLOPS / Roofline Ceiling
```

百分比展示时把 gap 乘以 100。量纲检查：`AI（FLOP/Byte）× Peak Bandwidth（Byte/s）= FLOP/s`，与 `Peak FLOPS` 同量纲；`Achieved Bandwidth = Bytes / 实测时间`，`Measured FLOPS = FLOPs / 实测时间`。

**手算示例（示意数值，非实测）**：设 `Peak FLOPS = 80 TFLOP/s = 80e12 FLOP/s`，`Peak Bandwidth = 2 TB/s = 2e12 B/s`。

| 量 | 例 A（算力屋檐） | 例 B（带宽屋檐、带宽未吃满） | 例 C（带宽屋檐、接近峰值） |
|---|---:|---:|---:|
| FLOPs | `2.0e12`（2 TFLOP） | `2.0e11` | `2.0e11` |
| Bytes | `2.0e9`（2 GB） | `8.0e9`（8 GB） | `8.0e9`（8 GB） |
| `AI = FLOPs / Bytes` | `1000 FLOP/B` | `25 FLOP/B` | `25 FLOP/B` |
| `Roofline Ceiling = min(Peak FLOPS, AI × Peak BW)` | `min(80e12, 1000×2e12)=80e12 FLOP/s`（算力屋檐） | `min(80e12, 25×2e12)=50e12 FLOP/s`（带宽屋檐） | `50e12 FLOP/s`（带宽屋檐） |
| Measured FLOPS | `60e12` | `20e12` | `45e12` |
| 实测时间 `FLOPs / Measured FLOPS` | `0.03333 s` | `0.01 s` | `≈0.004444 s` |
| Achieved Bandwidth `Bytes / 时间` | `60 GB/s` | `800 GB/s` | `≈1800 GB/s` |
| Bandwidth Utilization | `60e9 / 2e12 = 0.03`（3%） | `800e9 / 2e12 = 0.40`（40%） | `0.90`（90%） |
| Compute Gap | `1 - 60/80 = 0.25`（25%） | `1 - 20/80 = 0.75`（75%） | `1 - 45/80 = 0.4375`（43.75%） |
| Bandwidth Gap | `1 - 0.03 = 0.97`（97%） | `1 - 0.40 = 0.60`（60%） | `1 - 0.90 = 0.10`（10%） |
| Roofline Gap | `1 - 60/80 = 0.25`（25%） | `1 - 20/50 = 0.60`（60%） | `1 - 45/50 = 0.10`（10%） |
| 解读 | AI 高、Compute Gap 高但带宽远未饱和：计算路径未吃满，查 MMA/MTE 使用、指令 mix、依赖链、occupancy | AI 低且 Bandwidth Gap 高：访存密集且带宽未吃满，查合并/向量化/重复读写/cache 命中 | AI 低但带宽已接近峰值：典型 memory-bound，优先减少 bytes 或提高数据复用 |

> 注意区分两种“AI 低”：例 B 不是典型 memory-bound 已吃满峰值，而是带宽利用率只有 40% 的**未吃满访存**；例 C 才是带宽接近上限的典型 memory-bound。两者的首要动作不同。

## 指标解读与分流策略

### 使用边界

- 单个指标只提供**信号**，不能独立证明根因。
- 指标解释必须结合 kernel 类型、shape、源码、汇编和优化前后 A/B 对比。
- stall layout 是 **issue-side 统计信号**，不等同于逐 warp stall reason，不能当作完整 warp 级 stall 归因。
- Roofline 判断回答“理论上限在哪里”和“离上限有多远”，**不直接给出唯一代码修改**。

### Roofline 解读与分流

| 现象 | 常见解释 | 下一步 |
|---|---|---|
| AI 低且 Bandwidth Gap 高 | 访存密集且带宽未吃满 | 查访存合并、向量化、重复读写、cache 命中 |
| AI 低但带宽已接近峰值 | 典型 memory-bound | 优先减少 bytes 或提高数据复用 |
| AI 高但 Compute Gap 高 | 计算路径未吃满 | 查 MMA/MTE 使用、指令 mix、依赖链、occupancy |
| Roofline Gap 高 | 理论上限内仍有空间 | 查 stall、bank conflict、同步、tail effect |

| 分流类别 | 判断 | 常见原因 | 优先动作 |
|---|---|---|---|
| Memory-bound | AI 低，带宽上限限制性能 | 数据搬运多、带宽受限 | 减少 bytes、合并访存、向量化、提高 cache 命中、增加数据复用 |
| Compute-bound | AI 高，计算峰值限制性能 | 计算峰值受限 | 检查 MMA/MTE 路径、减少类型转换、展开热循环、提高指令吞吐 |
| Under-roof | 离当前屋檐远 | 执行效率问题而非屋檐本身 | 查 occupancy、stall、bank conflict、同步、依赖链、tail effect |
| Mixed | 多个信号同时明显 | 多瓶颈叠加 | 先处理最小、风险最低且证据最强的瓶颈 |

### 通用判断模板

| 现象 | 可能原因 | 优先检查 |
|---|---|---|
| 慢且带宽低 | 非合并访问、重复读写、并行度不足 | global load/store、cache hit、grid/block |
| 慢且 shared efficiency 低 | bank conflict | shared layout、padding、swizzle |
| 慢且 compute gap 高 | 计算路径未吃满 | 指令 mix、MMA/MTE、数据类型 |
| 慢且 NOP/issue bubble 高 | 依赖链或延迟隐藏不足 | load/compute 重排、double buffering、occupancy |
| 优化后性能涨但结果错 | 边界、精度或同步问题 | 精度防护与边界检查 |

## Stall、Bank Conflict 与 Occupancy 边界

### Stall 信号

| 信号 | 常见含义 | 注意事项 |
|---|---|---|
| VLS pipeline stall 高 | vector load/store 或 memory path 压力 | 需结合 bandwidth、cache hit rate、global bytes |
| WSM/BSM/shared 相关 stall 高 | shared-memory issue pressure 偏高 | **不能单独证明 bank conflict** |
| VALU stall 高 | vector compute path、依赖链或类型转换压力 | 需结合计算指令占比和源码热路径 |
| NOP 或 issue bubble 高 | 延迟隐藏不足、同步、依赖链或 occupancy 不足 | 需结合 IPC、active wave 和 timeline |

### Shared Memory / Bank Conflict

- **主证据**：shared memory access efficiency 明显低于预期；average conflict cycles per instruction 明显升高；kernel 确实存在 shared memory load/store。
- **辅助证据**：WSM/BSM/shared 相关 stall 高；Cycle Trace 中 shared-memory 指令占比高；shared memory load/store 指令数量明显增加；shared memory footprint 影响 occupancy。
- 判断 bank conflict 应**优先看 shared memory access efficiency 和 conflict cycles**；WSM/BSM/shared stall 只是辅助信号。
- 常见处理：padding（在冲突维度上增加偏移）；swizzle（用 XOR 或重排方式打散 bank 映射）；调整 tile layout（分离搬运布局和计算布局）；减少无必要的 shared memory 往返。

### Occupancy

Occupancy 反映每个 AP 上能同时驻留的 wave/block 数量。低 occupancy 可能来自：

- block size 太小，不能填满 PEU；
- mtreg/streg 使用量过高；
- shared memory footprint 过大；
- grid 数量不足或 tail effect 明显。

**低 occupancy 不一定是坏事**：若 kernel 已接近 Roofline 上限，继续提高 occupancy 可能没有收益；若同时存在 long-latency stall 或 issue bubble，occupancy 才更可能是有效优化方向。另注意占用字段为 0 或互相矛盾时应按“不可用/数据边界”处理，不能当作“低占用”结论（详见 [c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)）。

## 优化反例：性能与正确性

踩坑条目只作为排查入口，具体是否命中仍需结合源码、汇编、性能指标和 A/B 测试；每条包含现象、风险、识别方式、修复方向和适用范围。

### 常见性能反例

| 现象 | 风险 | 识别方式 | 修复方向 | 适用范围 |
|---|---|---|---|---|
| 添加 `__restrict__` 后性能回退 | 编译器调度或别名假设变化导致退化 | A/B benchmark + 汇编对比 | 回退该修改，保留稳定版本 | 指针多、访存复杂 kernel |
| ILP unroll 无收益 | memory/controller 已饱和，展开只增加寄存器压力 | bandwidth、stall、寄存器变化 | 优先减少访存或提高复用 | memory-bound kernel |
| shared memory 向量宽度过大 | WSM/BSM pressure 上升或 occupancy 下降 | shared 指令、stall、occupancy | 降低向量宽度或调整 tile | tiling / staging |
| tile 过大 | shared memory footprint 过大，常驻 wave 下降 | static shared bytes、occupancy | 缩小 tile 或减少 stage | GEMM、transpose、reduce |
| 过度 barrier | pipeline bubble 增加，异步搬运无法覆盖计算 | timeline、stall、总耗时 | 移动或合并 barrier | shared memory 优化 |
| 重复 global load | bandwidth 被重复读写消耗 | global bytes、load 指令数 | cache/WSM staging 或融合 pass | 多 pass 算子 |
| atomic contention | 序列化导致吞吐下降 | atomic 指令、热点地址 | 分层归约、私有化后合并 | reduce、scatter |
| warmup 污染 benchmark | 首次 launch 慢导致误判 | 多轮耗时分布 | 丢弃 warmup，固定统计窗口 | 所有 benchmark |

### 常见正确性反例

| 现象 | 风险 | 识别方式 | 修复方向 | 适用范围 |
|---|---|---|---|---|
| padding 与异步搬运 layout 冲突 | 搬运地址正确但计算读取错位 | 非对齐 shape、shared layout 检查 | 分离搬运布局和计算布局 | shared tiling |
| 32-bit shuffle mask | C500 wave=64 下部分线程未参与 | 边界 shape、半 wave 对比 | 使用覆盖 64 线程的 mask | reduce、softmax |
| 向量化 load 元素数误判 | 只读到部分元素或读错类型 | scalar/vector A/B | 按字节数重新核对打包 | bf16/int8/fp8 |
| 尾块 predicator 不完整 | 越界读写或漏写输出 | 非整数倍 shape | 补齐边界判断和默认值 | GEMM、transpose、copy |
| shared memory 未初始化 | 输出随机或 NaN | 初始化 shared、固定输入 | 明确填充恒等元 | reduce、pooling |
| 低精度转换顺序改变 | 误差突然放大 | dtype-specific tolerance | 固定转换路径和舍入语义 | fp16/bf16/fp8 |

### 使用方式

1. 先根据现象定位可能条目。
2. 用“识别方式”做最小验证。
3. 只尝试一个修复方向。
4. 修改后同时跑性能和精度防护。
5. 若条目不匹配，记录新的反例，避免下次重复排查。

## 验证要求与证据纪律

- 同一 shape、同一输入分布、同一编译选项做 A/B。
- 保留 warmup，统计稳定区间。
- 同时检查性能、正确性和精度。
- 只把可复现的收益写入经验库。
- 每轮只改一个主要因素，并记录 shape、输入分布、编译选项、耗时和关键指标。
- 单个指标只提供信号，不能独立证明根因；任何 Roofline 或 stall 结论都要有源码/汇编/A-B 证据支撑；本卡所有公式示例为示意数值，非实测结论。

## 相关卡

**何时跳转**：当你要把 Roofline/bank conflict 解释映射到具体 trace-report 字段或排障步骤时，先看 [c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md) 与 [profiling-bottleneck-triage](../runbooks/profiling-bottleneck-triage.md)。其余相关主题见下方。

- 算术强度与 Roofline 概念：[roofline-and-arithmetic-intensity](../../../inference/shared/concepts/roofline-and-arithmetic-intensity.md)
- 服务侧指标地图：[gpu-kernel-metrics](../../../inference/shared/concepts/observability/gpu-kernel-metrics.md)、[diagnosis-maps](../../../inference/shared/concepts/observability/diagnosis-maps.md)
- C500 profiler 指标与文档冲突：[c500-profiler-metrics](../../../metax/maca/guides/c500-profiler-metrics.md)
- 工具链入口：[profiling-toolchain](profiling-toolchain.md)
- 瓶颈分诊：[profiling-bottleneck-triage](../runbooks/profiling-bottleneck-triage.md)
- 阶段计时分析：[stage-timing-analysis](stage-timing-analysis.md)
- C500 GEMM 硬件包络：[c500-gemm-hardware-envelope](../../../metax/hardware/guides/c500-gemm-hardware-envelope.md)
- 报告证据契约：[profiling-report-evidence-contract](profiling-report-evidence-contract.md)
