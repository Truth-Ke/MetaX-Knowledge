---
type: Runbook
title: 算子 Schema 漂移：wheel、HEAD 与框架调用不一致
description: 安装 wheel、固定源码 HEAD 与框架调用方的算子签名、参数默认值或命名空间不同，造成 AttributeError/arity 错误或静默派发另一实现；给出 schema 查询、版本核对与源码证据。
tags:
- task.debugging
- task.integration
- topic.compilation
- topic.runtime
- topic.tooling
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: old-wiki
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/op-schema-drift.md
  locator: wiki/patterns/op-schema-drift.md
- key: torch-bindings
  role: implementation
  snapshot: practice-mcoplib-39511c53
  resource: https://gitee.com/metax-maca/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/op/vllm/torch_bindings.cpp#L920-L930
  locator: op/vllm/torch_bindings.cpp#L920-L930, L996
- key: commit-395
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/39511c53f37e.md#L1-L40
  locator: sources/commits/mcoplib/39511c53f37e.md#L1-L40
- key: commit-f325
  role: reference
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/f325795aac1e.md#L1-L40
  locator: sources/commits/mcoplib/f325795aac1e.md#L1-L40
- key: commit-220
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/2205956f0ae1.md#L25-L43
  locator: sources/commits/mcoplib/2205956f0ae1.md#L25-L43
- key: commit-6bc
  role: evidence
  snapshot: practice-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/commits/mcoplib/6bc236b5d939.md#L25-L43
  locator: sources/commits/mcoplib/6bc236b5d939.md#L25-L43
aliases:
- pattern-op-schema-drift
- op-schema-drift
- torch-ops-schema
- abi-drift
- wheel-head
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
symptoms:
- attribute-error
- arity-mismatch
- undefined-symbol
- silent-dispatch-change
steps:
- 调用前打印实际 schema（如 torch.ops._C.<op>.default._schema 与 _moe_C/sgl_kernel 命名空间），比较参数个数、名称、默认值。
- 核对 wheel 的 GIT_COMMIT/构建版本与源码 HEAD，确认安装的不是另一个分支或旧 wheel。
- 断言命名空间而不只是 op 名；构建/链接错误时对比头文件声明默认值、类型与定义及调用方。
- 把精确 schema 记录到实验页，不在 binding 不匹配时继续调 kernel 数值。
exit_criteria:
- 实际调用的命名空间、schema、dtype/默认值与目标源码/调用方一致，或已显式适配。
- 相关实验记录含 wheel/源码版本与 schema 快照。
rollback: 回退到与调用方 schema 匹配的 wheel/源码组合；若无法匹配，先修绑定层，不改 kernel 数学。
claims:
- id: schema-sites
  kind: code
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - torch-bindings
  - commit-395
  - old-wiki
  locator: op/vllm/torch_bindings.cpp#L920-L930, L996; wiki/patterns/op-schema-drift.md
  note: 本地 mcoplib 39511c53 torch_bindings 在 STABLE_TORCH_LIBRARY_FRAGMENT(_C, ops) 下注册 gptq_gemm(Tensor a, Tensor b_q_weight, Tensor b_q_gptq_qzeros, Tensor b_gptq_scales, bool use_exllama, bool use_v2_format, int bit)（7 参数），并注册 fp32_router_gemm 在 _C 片段（L996）。旧 Wiki 记录安装 wheel 暴露 11 参数 gptq_gemm 且 fp32_router_gemm 易被误认为在 _moe_C；需以实际 wheel schema 对比。
- id: historical-drift
  kind: doc
  section: 诊断证据与机制
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - commit-f325
  - commit-220
  - commit-6bc
  - old-wiki
  locator: wiki/patterns/op-schema-drift.md; commits/mcoplib/2205956f0ae1.md#L25-L43; commits/mcoplib/6bc236b5d939.md#L25-L43
  note: 旧 Wiki 记录：router_gemm_bf16_fp32 在 ee58aea 移除后旧调用者 AttributeError；moe_align_block_size 新增 ignore_invalid_expert（本地 39511c53 签名可见该 bool）；提交 2205956f0ae1（fix undefined symbol，改 common_extension.cc 与 sgl_kernel_ops.h）记录声明与定义默认值不一致导致 import 失败；6bc236b5d939（fix for build fail，改 cache_kernels_fused.cu）为 include 漂移。具体旧 wheel schema 未在本仓复核。
gaps: []
---
# 算子 Schema 漂移：wheel、HEAD 与框架调用不一致

## 症状与触发条件

- `expected at most N arguments but received M`、缺少 `torch.ops.*`、`AttributeError: '_C' has no attribute ...`。
- 头文件声明与定义默认值/类型不一致导致 undefined symbol 或 import 失败；include 路径漂移导致构建失败。
- 算子重新注册/新默认格式后数值改变，或同一名字落到了不同命名空间/实现。

## 诊断证据与机制

| 案例 | 机制 | 证据 |
|---|---|---|
| `gptq_gemm` | 本地 39511c53 `torch_bindings.cpp:920-930` 在 `_C` 注册 7 参数 schema（含 `use_v2_format`、`bit`）；旧 Wiki 记录已安装 wheel 仍为 11 参数（含 `b_g_idx`、`group_size`、`perm_space`、`temp_space`、`dtype_bf16`） | 本地源码固定参数；wheel 差异来自旧记录，需 `print` schema 核实 |
| `fp32_router_gemm` | 本地 `torch_bindings.cpp:996` 在 `_C` 片段注册 `fp32_router_gemm(Tensor! output, Tensor mat_a, Tensor mat_b) -> ()`，不在 `_moe_C` | 源码位置直接可核对命名空间 |
| 已移除/新增 op | 旧 Wiki 记录 `router_gemm_bf16_fp32` 移除后 AttributeError；`moe_align_block_size` 新增 `ignore_invalid_expert`（本地 `op/sglang/csrc/moe/moe_align_kernel.cu:33,326-335` 参数可见） | 提交 `f325795aac1e` 记录 597 路径改动与大范围 op 移除；本地源码验证新参数存在 |
| 声明/定义不一致 | 提交 `2205956f0ae1` 标题 fixfor undefined sysmbol，改 `op/sglang/csrc/common_extension.cc`、`op/sglang/include/sgl_kernel_ops.h`；旧 Wiki 记录声明缺少 `float eps=1e-06` | 提交记录；具体 diff 未本地复核 |
| Include 漂移 | 提交 `6bc236b5d939` 标题 fix for build fail，改 `op/vllm/cache_kernels_fused.cu` | 提交记录 |

## 处置步骤

1. 在问题环境打印真实 schema：如 `torch.ops._C.gptq_gemm.default._schema`、`torch.ops._C.fp32_router_gemm.default._schema`、`torch.ops._moe_C.<op>.default._schema`，记录参数名、个数、默认值与返回类型。
2. 查 `torch.__version__`、mcoplib wheel 版本/`GIT_COMMIT`、源码 commit 与构建日志；确认是否同一个树/分支。
3. 对比调用方传参：positional vs keyword、dtype、默认值；核对命名空间是否 `_C`、`_moe_C` 或 `sgl_kernel`。
4. 编译/链接失败时，把声明与定义的默认参数、include 路径、宏开关并排比较；先修复绑定/构建，再恢复数值测试。

## 退出条件与回滚

- 退出条件：live schema 与目标源码/调用方一致（或调用方已完成适配），且问题实验页记录了 wheel/源码版本与 schema 文本。
- 回滚：退回与框架调用方匹配的 wheel+源码组合；不要通过 monkey-patch 参数顺序掩盖 schema 差异。

## 反例与停止条件

- **反例：把 AttributeError/arity 当 kernel bug。** Binding 未命中时 kernel 根本没被调用；先修 schema。
- **反例：只按 op 名不按命名空间断言。** `_C` 与 `_moe_C` 同名/近名会误导；必须取完整 schema。
- **反例：wheel 版本号相同即认为内容相同。** 记录 `GIT_COMMIT` 与构建信息，不只看版本字符串。
- **停止条件：** schema/namespace/wheel revision 未对齐前，停止做数值归因与性能比较。

## 参考与旧链接

- 旧 Wiki 页面：[op-schema-drift](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/patterns/op-schema-drift.md)（`pattern-op-schema-drift`，`confidence: source-reported`）
- 相关卡：[silent-wrong-answer](silent-wrong-answer.md)、[fine-grained-quantization](../optimizations/fine-grained-quantization.md)、[build-reproducibility](build-reproducibility.md)、[mctlass 指南](../guides/mctlass.md)

## 旧链接保留

- [kernel-moe](../operators/moe.md)
- [kernel-quantization](../operators/quantization.md)
- [kernel-paged-attention](../operators/paged-attention.md)
- [pattern-silent-no-launch](silent-no-launch.md)
