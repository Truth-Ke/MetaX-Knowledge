---
type: Guide
title: Kernel 优化精度防护：shape 覆盖、输入分布、NaN 来源、dtype 容差与 A/B 检查
description: 优化前后必须执行的正确性/精度守卫清单：对齐/非对齐/边界/大 shape/奇异 stride 覆盖，特殊输入分布，常见 NaN 与错位来源，分 dtype 误差策略，以及 scalar 参考→主路径→边界→特殊值→误差分布→才记录性能的流程；来源不提供具体 tolerance 数值，需按算子补充。
tags:
- task.validation
- task.debugging
- task.testing
- topic.precision
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: a4k-precision-guard
  role: primary
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/guide/precision-guard.md#L1-L75
- key: a4k-precision-pitfalls
  role: supporting
  resource: sources/evidence/agent4kernel-kernel/manifest.tsv
  observation: obs-agent4kernel-kernel-manifest-20261221
  locator: metax_kernelopt_wiki/wiki/ref/optimization-pitfalls.md#L34-L44
aliases:
- 精度防护
- precision-guard
- NaN 来源
- dtype tolerance
- 优化前后 A/B
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: guard-principles-and-matrix
  kind: doc
  section: 基本原则、shape 覆盖与输入分布
  scope:
    platforms: any
  evidence:
  - a4k-precision-guard
  note: 5 条基本原则：correctness first 再看性能；每个优化步骤保留 A/B 对照；shape、输入分布、dtype、编译选项必须可复现；不同 dtype 使用不同 tolerance，不共用一套误差阈值；性能提升不能以 silent wrong result 为代价。Shape 覆盖 5 类：对齐 shape（tile/vector width 整数倍，验主路径）、非对齐 shape（K/N/C 不是 tile 或 vector width 倍数，验尾块）、边界 shape（1×N、N×1、小 batch，验索引/guard）、大 shape（接近真实业务规模，验性能与溢出风险）、奇异 stride/layout（非连续、转置、padding，验地址计算）。输入分布 6 类：全 0；正负混合；极大/极小值；重复值（检查 tie-break）；NaN/Inf（按算子语义传播或过滤）；固定 seed 随机输入。来源材料未给出具体 tolerance 数值。
- id: nan-and-error-sources
  kind: doc
  section: 常见 NaN/错误来源与反例
  scope:
    platforms: any
  evidence:
  - a4k-precision-guard
  - a4k-precision-pitfalls
  note: 6 类常见现象→原因→检查方式：非对齐 shape 错→尾块 predicator 或边界判断错误→专门跑尾块 shape；部分输出随机→越界读或 shared memory 未初始化→初始化输出、加边界输入；C500 wave 内半数线程异常→shuffle mask 未覆盖 64 线程→检查 mask 宽度；向量化后元素错位→字节数与元素数理解错误→对比 scalar 版本；低精度误差突增→转换/舍入路径变化→按 dtype 设 tolerance；reduction 不稳定→初值/顺序/NaN 传播规则变化→固定输入并对比参考实现。pitfalls 补充正确性反例：padding 与异步搬运 layout 冲突（地址对但计算读错位）；32-bit shuffle mask 在 C500 wave=64 下部分线程未参与；向量化 load 元素数误判；尾块 predicator 不完整；shared memory 未初始化；低精度转换顺序改变导致误差突增。
- id: dtype-strategies-and-check-flow
  kind: doc
  section: dtype 误差策略与优化前后检查
  scope:
    platforms: any
  evidence:
  - a4k-precision-guard
  - a4k-precision-pitfalls
  note: dtype 策略：FP32 优先使用较严格的 absolute/relative tolerance；FP16/BF16 允许更大舍入误差，重点检查溢出、下溢和 NaN；INT8/INT4 检查 scale、zero point、饱和与打包顺序；FP8/BF8 必须明确格式、舍入、饱和与特殊值语义。优化前后检查 6 步：① 跑 scalar 或已知正确版本作 reference；② 跑主路径 shape；③ 跑非对齐与边界 shape；④ 跑特殊值输入；⑤ 比较输出误差分布而不只看最大误差；⑥ 性能数据只在 correctness 通过后记录。pitfalls 使用方式：先按现象定位条目→用“识别方式”做最小验证→只尝试一个修复方向→修改后同时跑性能与精度防护→不匹配时记录新反例。
- id: precision-guard-boundaries
  kind: doc
  section: 适用边界与相关卡
  scope:
    platforms: any
  evidence:
  - a4k-precision-guard
  - a4k-precision-pitfalls
  note: 来源是通用优化流程/反例文档，没有具体 tolerance 数值、硬件测量或新算子公式；tolerance 必须按目标算子、dtype、输入量级与实现路径补齐并写入测试 spec。C500 的 wave=64、32-lane 假设、向量化边界等属于环境特化，已有专门 runbook 承载；本卡只保留通用检查框架并链接这些卡。pitfalls 条目只作排查入口，是否命中仍需源码、汇编、性能指标与 A/B 测试。
---
**直接结论**：任何向量化、重排、异步搬运或低精度转换都要同时通过 shape/输入分布/NaN 检查与 A/B 误差分布比较，correctness 通过前不记录性能；本卡不给具体 tolerance 数值，需按算子与方法补齐。输入幅值与累加长度耦合案例跳转 [kernel-test-tolerance-and-data-domain](kernel-test-tolerance-and-data-domain.md)；基准/验收证据门禁跳转 [kernel-iteration-acceptance-gates](kernel-iteration-acceptance-gates.md)；C500 wave=64 mask/边界反例跳转 [wave64-partial-mask](../runbooks/wave64-partial-mask.md) 与 [vector-access-boundary-fault](../runbooks/vector-access-boundary-fault.md)。

## 基本原则、shape 覆盖与输入分布

性能优化必须与正确性、精度验证绑定：向量化、重排、异步搬运、低精度转换与 shared memory tiling 都可能改变边界行为。

### 五条基本原则

1. **correctness first**，再看性能。
2. 每个优化步骤保留 A/B 对照。
3. shape、输入分布、dtype、编译选项必须可复现。
4. 不同 dtype 使用不同 tolerance，不共用一套误差阈值。
5. 性能提升不能以 silent wrong result 为代价。

### Shape 覆盖（5 类）

| 类型 | 示例 | 目的 |
|---|---|---|
| 对齐 shape | tile/vector width 的整数倍 | 验证主路径 |
| 非对齐 shape | K/N/C 不是 tile 或 vector width 倍数 | 验证尾块 |
| 边界 shape | 1×N、N×1、小 batch | 验证索引和 guard |
| 大 shape | 接近真实业务规模 | 验证性能和溢出风险 |
| 奇异 stride/layout | 非连续、转置、padding | 验证地址计算 |

### 输入分布（6 类）

- 全 0。
- 正负混合。
- 极大值 / 极小值。
- 重复值，用于检查 tie-break。
- NaN / Inf，按算子语义决定传播或过滤。
- 随机输入，固定 seed。

## 常见 NaN/错误来源与反例

| 现象 | 常见原因 | 检查方式 |
|---|---|---|
| 非对齐 shape 错 | 尾块 predicator 或边界判断错误 | 专门跑尾块 shape |
| 部分输出随机 | 越界读或 shared memory 未初始化 | 初始化输出、加边界输入 |
| C500 wave 内半数线程异常 | shuffle mask 未覆盖 64 线程 | 检查 mask 宽度 |
| 向量化后元素错位 | 字节数和元素数理解错误 | 对比 scalar 版本 |
| 低精度误差突增 | 转换/舍入路径变化 | 按 dtype 设置 tolerance |
| reduction 不稳定 | 初值、顺序、NaN 传播规则变化 | 固定输入并对比参考实现 |

`optimization-pitfalls.md` 的常见正确性反例（只作排查入口，命中仍需源码/汇编/指标/A-B 验证）：

- **padding 与异步搬运 layout 冲突**：搬运地址正确但计算读取错位 → 在非对齐 shape/shared layout 检查 → 分离搬运布局和计算布局。
- **32-bit shuffle mask**：C500 wave=64 下部分线程未参与 → 用边界 shape、半 wave 对比 → 使用覆盖 64 线程的 mask（见 [wave64-partial-mask](../runbooks/wave64-partial-mask.md) 与 [warp-lane-assumption](../runbooks/warp-lane-assumption.md)）。
- **向量化 load 元素数误判**：只读到部分元素或读错类型 → scalar/vector A/B → 按字节数重新核对打包（bf16/int8/fp8）。
- **尾块 predicator 不完整**：越界读写或漏写输出 → 补齐边界判断和默认值（见 [vector-access-boundary-fault](../runbooks/vector-access-boundary-fault.md)）。
- **shared memory 未初始化**：输出随机或 NaN → 初始化 shared、固定输入 → 明确填充恒等元。
- **低精度转换顺序改变**：误差突然放大 → dtype-specific tolerance → 固定转换路径和舍入语义。

## dtype 误差策略与优化前后检查

### 按 dtype 的误差策略

- **FP32**：优先使用较严格的 absolute / relative tolerance。
- **FP16 / BF16**：允许更大舍入误差，重点检查溢出、下溢和 NaN。
- **INT8 / INT4**：检查 scale、zero point、饱和和打包顺序。
- **FP8 / BF8**：必须明确格式、舍入、饱和和特殊值语义。

> 来源材料未给出具体 tolerance 数值；不同算子、累加长度与输入幅值需要不同阈值，应按算子补齐（数据和容差耦合实例见 [kernel-test-tolerance-and-data-domain](kernel-test-tolerance-and-data-domain.md)）。

### 优化前后检查 6 步

1. 跑 scalar 或已知正确版本作为 reference。
2. 跑主路径 shape。
3. 跑非对齐与边界 shape。
4. 跑特殊值输入。
5. 比较输出误差分布，而不只看最大误差。
6. 性能数据只在 correctness 通过后记录。

`optimization-pitfalls.md` 使用方式：先按现象定位可能条目 → 用“识别方式”做最小验证 → 只尝试一个修复方向 → 修改后同时跑性能和精度防护 → 条目不匹配时记录新的反例。

## 适用边界与相关卡

- 本卡是通用精度验证框架；来源是所引来源材料的优化流程与反例文档，**不含硬件实测、具体 tolerance 阈值或新算子公式**。tolerance 需按目标算子、dtype、输入幅值与累加长度在测试 spec 中明确。
- C500 相关特化（wave=64 mask、向量化错位、边界 predicator）已由专门 runbook 承载，本卡只做链接：
  - [silent-wrong-answer](../runbooks/silent-wrong-answer.md)
  - [wave64-partial-mask](../runbooks/wave64-partial-mask.md)
  - [warp-lane-assumption](../runbooks/warp-lane-assumption.md)
  - [vector-access-boundary-fault](../runbooks/vector-access-boundary-fault.md)
  - [vectorized-loads](../optimizations/vectorized-loads.md)
  - [数值质量](../../../inference/shared/concepts/quantization/numerical-quality.md)
- **反例：只看最大误差**。`max_diff` 可能只暴露一个离群点，也可能被宽 tolerance 掩盖系统性偏移；来源要求比较误差分布并在 correctness 通过后才记录性能。
- **反例：用 tolerance 掩盖真实 bug**。宽 tolerance 会让系统性错误或 NaN 传播看起来“通过”；应先修数值稳定性/索引/边界，再按 dtype 设合理阈值。
- **来源**：本卡通过 `sources/evidence/agent4kernel-kernel/manifest.tsv` 记录相对路径/SHA256/行数，不复制源仓大表或源码。
