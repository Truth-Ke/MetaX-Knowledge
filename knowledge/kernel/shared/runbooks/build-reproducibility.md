---
type: Runbook
title: 编译构建可复现性与基准证据溯源
description: 构建命令成功不等于得到同一二进制。记录固定源码、构建产物、编译器/参数、正确性与计时记录；说明 C500 KDA v20 同命令不同哈希的观测边界与回放政策。
tags:
- task.validation
- task.debugging
- topic.compilation
- topic.tooling
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-21'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/build-reproducibility.md
  locator: wiki/patterns/build-reproducibility.md
- key: improvement-plan
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/docs/kernelwiki-improvement-plan-2026-12.md#L55-L63
  locator: docs/kernelwiki-improvement-plan-2026-12.md#L55-L63
- key: compiler-notes
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/docs/metax-mxmaca-language-compiler.md#L1-L34
  locator: sources/docs/metax-mxmaca-language-compiler.md#L1-L34
aliases:
- pattern-build-reproducibility
- build-reproducibility
- reproducible-build
- binary-hash
- provenance
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- hash-mismatch
- stale-binary
- benchmark-provenance
steps:
- 记录源码 revision/生成源、编译器版本与参数、目标、链接库和实际使用的二进制 SHA256。
- 在独立构建目录重放；怀疑并发编译时在空闲环境重放并比较字节/节差异。
- 对选定二进制分别跑正确性与计时；在报告中标识该二进制及是否跳过/重放构建。
- 冻结 evaluator 时绑定实际 stage log、attempts 与工具版本；工具或评估器变更后重跑受影响比较。
exit_criteria:
- 关键构建输入与二进制哈希可追溯，且计时使用的正是已做正确性检查的产物。
- 若哈希不同，已定位差异字节/节并明确是否影响运行时等价；报告不把不同哈希等同同一产物。
rollback: 回退到上一次已验证哈希对应的构建产物并重新记录；不要继续引用未绑定二进制的计时结果。
claims:
- id: hash-observation
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
  evidence:
  - improvement-plan
  - old-wiki
  locator: docs/kernelwiki-improvement-plan-2026-12.md#L55-L63
  note: 改善计划记录：v20 处理 live stage log、冻结工具内容等；相同 cucc 命令生成不同哈希是 v20 mcTlass 观测，根因和适用工具链仍需探针验证（L55）。该记录仅说明单一 campaign 的观测，不是普遍不可复现结论。
- id: provenance-contract
  kind: doc
  section: 退出条件与回滚
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - old-wiki
  - compiler-notes
  locator: wiki/patterns/build-reproducibility.md; sources/docs/metax-mxmaca-language-compiler.md#L1-L34
  note: 旧 Wiki 要求把源码、构建产物、评估器、工作负载、计时方法和 A/A 噪声控制绑定，并记录跳过/重放/重试状态；MACA 编译器工具名 cucc/mxcc/mxgpu_llvm 需按版本核对，不能视为同义。
gaps: []
---
# 编译构建可复现性与基准证据溯源

## 症状与触发条件

- 同一源码和构建命令被多次执行，产物哈希不同；或者测试/计时的二进制无法与源码、参数关联。
- 计时结果长期漂移或互相矛盾，却无法判断是代码改动、陈旧可执行文件、并发编译还是测量环境差异。
- 对比实验前更换了工具/评估器但没有重跑，或 stage log/attempts 缺失，报告无法复核。

## 诊断证据与机制

- 一次成功编译只证明命令退出码为 0，不证明输出二进制字节一致。
- 旧 Wiki 改善计划记录（`docs/kernelwiki-improvement-plan-2026-12.md:55-63`）：相同 `cucc` 命令生成不同哈希是 KDA v20 的 mcTlass 观测，根因和适用工具链仍需探针验证。该观测限定于记录中的输入/主机/工具链，不能外推为“所有 MACA 构建都非确定”。
- 编译器工具名 `cucc`、`mxcc`、`mxgpu_llvm` 在材料中有关联但并非同义词，必须按版本核对（`sources/docs/metax-mxmaca-language-compiler.md:1-34`）。
- 正确性、性能与构建是三条证据链：只放一个哈希或一个平均值无法区分“源码改变”“二进制改变”“评估器/环境改变”。

## 处置步骤

1. **固定输入**：源码 commit、生成源（子模块/vendored 树）、编译器与驱动版本、编译参数、目标架构、链接库哈希。
2. **独立重放**：在全新构建目录重放，避免共享输出；若怀疑并发编译影响，空闲环境重放一次并记录是否复现同一哈希。
3. **差异定位**：哈希不一致时对比关键节/字节并记录；如果差异影响运行时，需重新做正确性+计时并引用实际二进制名称/哈希。
4. **复用政策**：耗时构建若复用已有产物，报告写明 rebuild 是 skipped、attempted 还是 reproduced；smoke test 可只核对编译命令/版本而不重编。
5. **冻结评估**：把构建、正确性、benchmark、stage log、attempts 一起归档；A/A 对照估计噪声，独立 FP32/参考实现验证正确性；工具或评估器变化后重跑受影响项。

## 退出条件与回滚

- 退出条件：报告能回答“用了哪个源码+工具链+二进制+评估器+workload+计时方法”，且正确性记录与计时记录绑定同一产物；哈希差异有明确处置。
- 回滚：回到上一次哈希已记录且通过正确性/性能门槛的产物；作废未绑定产物或评估器变化后的对比数据，不要手工改哈希声称复现。

## 反例与停止条件

- **反例：只比哈希判定运行时等价。** 不同哈希但字节差异在调试/元数据节时可能运行时等价；反之同哈希仍可能因环境/驱动不同性能不同。必须分别验证。
- **反例：省略失败的重试构建。** 只留最后成功产物会隐藏偶发/并发问题；attempts 应保留。
- **反例：编译时间算进 benchmark。** 源规则要求先 warmup、不把 JIT/编译计入计时。
- **停止条件：** 直到能指向实际被测二进制并说明其构建/重放状态，才允许报告性能数字。

## 补充：通用基准证据与验收门禁（补充卡）

当已能定位实际源码/二进制、需要判断某轮 benchmark 证据或正确性/性能验收是否可信时，跳转补充卡 [算子迭代验收门禁与基准证据有效性](../guides/kernel-iteration-acceptance-gates.md)（覆盖正确性优先、同入口同输入、预热/设备同步、容差边界、重复运行与 rejected variants）。该补充卡来自源仓材料（manifest.tsv 记录），不含实际性能测量，也不把来源项目的固定阈值/轮次当通用门槛。

## 参考与旧链接

- 旧 Wiki 页面：[build-reproducibility](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/build-reproducibility.md)（`pattern-build-reproducibility`，`confidence: source-reported`）
- 相关卡：[mxcc 指南](../guides/mxcc.md)、[metric/benchmark provenance 记录](../guides/mxcc.md)、`hw-compiler-targets`
- 旧来源：`sdk-maca-3-8-2-6`、`doc-metax-mxmaca-language-compiler`

## 旧链接保留

- [improvement record](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/docs/kernelwiki-improvement-plan-2026-12.md)
- [hw-compiler-targets](../../../metax/hardware/guides/compiler-targets.md)
