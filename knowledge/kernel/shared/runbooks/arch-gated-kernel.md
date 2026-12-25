---
type: Runbook
title: 架构门控内核与 MACA 拒绝路径
description: 排查 supported_archs、arch==89/90、__CUDA_ARCH__>=900 或文件名后缀把内核在 C500/C550(xcore1000) 上选掉的情形；给出确认门控、profiler 核对与停止条件。
tags:
- task.debugging
- task.optimization
- topic.architecture
- topic.compilation
- topic.debugging
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/arch-gated-kernel.md
  locator: wiki/patterns/arch-gated-kernel.md
- key: tileops-decode
  role: implementation
  snapshot: practice-tileops-86be53a7
  resource: https://gitee.com/metax-maca/TileOPs-Metax/blob/86be53a72c12b8dedf31edee53683194bd7deaf2/src/tileops/_kernels/attention/dsa/decode.py#L665
  locator: src/tileops/_kernels/attention/dsa/decode.py#L665, L781
- key: tileops-commit-955
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/955cdbc1adf5.md#L17-L35
  locator: sources/commits/tileops-metax/955cdbc1adf5.md#L17-L35
- key: tileops-commit-383
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/tileops-metax/38344c5b8f25.md#L17-L35
  locator: sources/commits/tileops-metax/38344c5b8f25.md#L17-L35
- key: flashattn-commit
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/flashattn/b04811c0e4c5.md#L1-L40
  locator: sources/commits/flashattn/b04811c0e4c5.md#L1-L40
- key: flashmla-commit
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/flashmla/d4d889febbf6.md#L1-L40
  locator: sources/commits/flashmla/d4d889febbf6.md#L1-L40
- key: mcoplib-dsv3
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/sglang/csrc/gemm/dsv3_fused_a_gemm.cu#L34
  locator: op/sglang/csrc/gemm/dsv3_fused_a_gemm.cu#L34, L66, L75, L96
- key: device-query
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/experiments/exp-c500-device-query.md#L11-L35
  locator: sources/experiments/exp-c500-device-query.md#L11-L35
aliases:
- pattern-arch-gated-kernel
- arch-gated-kernel
- supported_archs
- xcore1000
- maca-refusal
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- arch-gated-no-effect
- unsupported_arch
- silent-fallback
steps:
- 先找选择谓词：supported_archs、is_maca()、arch == 89/90、__CUDA_ARCH__、文件名后缀与 CMake/setup 目标。
- 用 profiler/trace 确认实际启动的 kernel 名与启动次数；无 kernel 不等于成功。
- 核对文件是否进入构建目标；比较目标架构（C500/C550=xcore1000，C600U=xcore1500/2.0，不能混用）。
- 门控路径改写时先在目标芯片做一次性 probe，记录选中的 kernel 与输出。
exit_criteria:
- 实际运行的 kernel 名与预期一致，且有性能/正确性证据。
- 若设备不支持该路径，明确返回错误或文档化回退，不把门控掉的旧数据当加速。
rollback: 回退到目标架构已验证的 kernel；不要修改失败芯片数据来匹配加速比。
claims:
- id: gate-sites
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - tileops-decode
  - mcoplib-dsv3
  - tileops-commit-383
  - device-query
  locator: dsa/decode.py#L665, L781; dsv3_fused_a_gemm.cu#L34; commits/tileops-metax/38344c5b8f25.md#L17-L35; exp-c500-device-query.md#L11-L35
  note: 本地 TileOPs 86be53a7 的 dsa/decode.py 用 supported_archs=[80,86,89,90] 与 [90] 标注路径；本地 mcoplib 39511c53 的 dsv3_fused_a_gemm.cu 多处用 __CUDA_ARCH__>=900 包住 PTX；旧 Wiki 提交记录注明 38344c5b8f25 为 SM89-only GDN prefill；C500 运行时查询为 104 AP、wave 64。
- id: refusal-records
  kind: doc
  section: 反例与停止条件
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - old-wiki
  - tileops-commit-955
  - flashattn-commit
  - flashmla-commit
  locator: wiki/patterns/arch-gated-kernel.md; commits/flashattn/b04811c0e4c5.md#L1-L40; commits/flashmla/d4d889febbf6.md#L1-L40
  note: 旧 Wiki 记录 TileOPs 955cdbc1adf5 的 MACA warp-specialized 路径因 mbarrier 不支持而拒绝且只注册 gemm_maca、flashattn b04811c0e4c5 的 dense hdim512 打印后不启动、FlashMLA xcore1500 dense decode 仅 blockM=64；这些来自固定提交记录，本仓未重跑。
gaps: []
---
# 架构门控内核与 MACA 拒绝路径

## 症状与触发条件

- “新优化”后延迟不变或更慢，profiler 中看不到预期 kernel 名，或仍是回退实现。
- 出现 unsupported_arch/拒绝信息，或者 API 正常返回但输出未更新。
- 同一次调用在 H200 等架构上工作，在 MACA 上无变化；文件存在且能 import，但未进入构建或运行选择表。
- 典型门控形式：`supported_archs=[...]`、`arch == 89/90`、`__CUDA_ARCH__ >= 900`、文件名/目录后缀、CMake/setup.py 目标列表。

## 诊断证据与机制

| 案例 | 门控/机制 | 证据 |
|---|---|---|
| TileOPs DSA decode 等路径 | 本地 `src/tileops/_kernels/attention/dsa/decode.py:665` 列出 `supported_archs=[80,86,89,90]`，`:781` 列出 `[90]` | 固定快照 `86be53a7`，源码选择表 |
| TileOPs GDN/chunk-prefill | 旧提交记录：SM89-only，C500/C550 不可用 | `commit-tileops-metax-38344c5b8f25`（`#L17-L35`） |
| TileOPs 目标键控 | 旧提交记录：目标键控修复覆盖非 MACA target，后续才加入 maca 分支；不能把修复泛化到所有 op | `commit-tileops-metax-955cdbc1adf5`（`#L17-L35`） |
| mcoplib Hopper PTX | `op/sglang/csrc/gemm/dsv3_fused_a_gemm.cu:34` 起多处 `#if defined(__CUDA_ARCH__) && __CUDA_ARCH__ >= 900` 包住 PTX inline asm | 本地固定源码 `39511c53`；这是源码事实，不代表该 kernel 在 C500 可运行 |
| flashattn xcore1500 | 旧提交记录显示新增 xcore1500 codegen 与 C550 调优表（表未编译，CMake 只构建 xcore1000/xcore1500）；旧 Wiki 记录 dense hdim512 分支打印并 return 不启动 | `commit-flashattn-b04811c0e4c5`；未在本仓重跑 |
| FlashMLA xcore1500 | 旧提交记录标题为 MACA 实现更新；旧 Wiki 记录 xcore1500 dense decode 仅 blockM=64，xcore1000 有 16/32/64 | `commit-flashmla-d4d889febbf6`；本仓仅能核实 `82c9f1bb` 的文件布局 |

C500 运行时查询（`exp-c500-device-query.md:11-35`）为 104 AP、wave 64、65536 B shared/AP、1024 threads/block；C550 为家族继承，无独立测量。C600U（xcore1500/2.0）的数值与源码分支不可当作 C500/C550 行为。

## 处置步骤

1. 在入口、选择表、编译宏、构建清单四处定位门控；区分“编译进来但运行时不选”“未编译”和“运行时拒绝”。
2. 用 mcTracer/评测记录实际 kernel 名与启动次数；对比预期 kernel 名。
3. 确认目标芯片映射：先按 `exp-c500-device-query`/目标设备实际查询；不要用 108 SM 或 32-lane warp 的 CUDA 假设。
4. 若路径被门控掉，优先选用目标已有实现（如 xcore1000 kernel）；需要移植时先在目标芯片运行最小 probe，再谈性能。

## 退出条件与回滚

- 退出条件：目标芯片上观测到预期 kernel 启动，且正确性通过；若拒绝路径应明确报错，不得把回退路径计时当作新 kernel 收益。
- 回滚：恢复此前已验证的目标实现；不要为了让测试通过而修改架构门控绕过实际不支持的指令。

## 反例与停止条件

- **反例：用错芯片的加速数字。** SM89/SM90/Hopper、xcore1500/C600 的对比或带宽数字不可外推到 C500/C550。
- **反例：文件已 import 即认为已运行。** 需要 profiler 启动记录与数值检查；`Status::kSuccess` 或无异常不构成证据。
- **反例：把 1600 当 C550。** xcore1600 与 C600 家族的对应关系在本地树中未解决，不从厂商门控推断 C550 支持。
- **停止条件：** 只要无法确认实际运行 kernel 与目标架构匹配，就停在“门控未解决”，不得归因加速或回退。

## 参考与旧链接

- 旧 Wiki 页面：[arch-gated-kernel](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/arch-gated-kernel.md)（`pattern-arch-gated-kernel`，`confidence: source-reported`）
- 相关卡：[silent-no-launch](silent-no-launch.md)、[mctlass 指南](../guides/mctlass.md)、[kernel-dense-gemm](../operators/dense-gemm.md)、[kernel-flash-attention](../operators/flash-attention.md)、[kernel-moe](../operators/moe.md)
- 旧来源：`commit-tileops-metax-955cdbc1adf5`、`commit-tileops-metax-38344c5b8f25`、`commit-flashattn-b04811c0e4c5`、`commit-flashmla-d4d889febbf6`、`exp-c500-device-query`

## 旧链接保留

- [hw-compiler-targets](../../../metax/hardware/guides/compiler-targets.md)
