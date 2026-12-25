---
type: Operator
title: Standalone direct Conv2d stencil
description: 独立 direct Conv2d stencil：NCHW FP32 3x3、stride=1/dilation=1/groups=1/padding=1、必需 bias 的契约，shared tile + one-cell halo、barrier/边界检查策略与 C500 历史模板证据边界。
tags:
- task.implementation
- task.validation
- topic.operators
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: wiki
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/stencil-conv.md#L1-L48
  locator: wiki/kernels/stencil-conv.md
  role: reference
- key: sdk-maca-3-8-2-6
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/sources/sdk/3.8.2.6/environment.md#L1-L80
  locator: sources/sdk/3.8.2.6/environment.md
  role: constraint
- key: stencil-artifact
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-stencil-conv/README.md#L1-L29
  locator: artifacts/templates/standalone-stencil-conv/README.md
  role: example
- key: stencil-replay
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-stencil-conv/replay-c500/benchmark.json#L1-L534
  locator: artifacts/templates/standalone-stencil-conv/replay-c500/benchmark.json
  role: evidence
- key: stencil-correctness
  snapshot: kernel-kernelwiki-738a1268
  resource: https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-stencil-conv/replay-c500/correctness.json#L1-L152
  locator: artifacts/templates/standalone-stencil-conv/replay-c500/correctness.json
  role: evidence
aliases:
- kernel-stencil-conv
platforms:
- c500
vendor: metax
hardware_binding: vendor_specific
contracts:
- id: conv2d-direct-nchw-3x3
  operator: conv2d
  match:
    layout: NCHW
    dtype: fp32
    stride: 1
    dilation: 1
    groups: 1
    padding: 1
    bias: required
  pending:
  - input_shape
  - output_tile
  boundary: Contiguous FP32 only. The measured instance has 3x3 weights, stride 1, dilation 1 and groups 1.
  semantics: NCHW 3x3 cross-correlation, FP32 accumulation, bias, and zero padding.
  fields:
    reference: Shift the input for each weight tap, sum input channels, and add bias.
  evidence:
  - wiki
variants: []
claims:
- id: contract-conv2d-direct-nchw-3x3
  kind: code
  section: 契约与变体核对
  scope:
    platforms:
    - c500
  evidence:
  - wiki
  - stencil-artifact
  - stencil-replay
  locator: wiki/kernels/stencil-conv.md#L19
  note: 契约 conv2d-direct-nchw-3x3：NCHW FP32、3x3、stride1/dilation1/groups1/padding1、bias required，FP32 累加；参考逐 tap 平移+channel sum+bias；pending input_shape/output_tile；无注册 variants。
- id: stencil-artifact-boundary
  kind: doc
  section: 证据与验证边界
  scope:
    platforms:
    - c500
  evidence:
  - wiki
  - stencil-artifact
  - stencil-replay
  - stencil-correctness
  locator: artifacts/templates/standalone-stencil-conv/replay-c500/benchmark.json
  note: 旧 Wiki 记录 Round-8 C500 重建模板通过独立参考/KDA evidence check，主 workload 测 8.36× 相对 task scalar SIMT baseline；为历史 artifact 记录（未在本仓重跑），C550 未验证，不外推性能、无 preferred。
---
# Standalone direct Conv2d stencil

## 核心结论

- 契约 `conv2d-direct-nchw-3x3`：contiguous FP32、NCHW、3x3 cross-correlation、stride=1、dilation=1、groups=1、padding=1、bias required；FP32 累加，参考为逐 tap 平移输入、对 input channels 求和再加 bias。
- 策略：tile 输出空间平面，协作加载 output tile + 1-cell halo 到 shared memory；越界 load 填零，尾 tile 的 output store 需 guard；所有线程到达 tile barrier 后才由有效线程消费 shared tile；复用相邻输出输入值，FP32 channel sum 后加 bias。
- 待确认契约项：input_shape、output_tile；variants=[]（旧 Wiki 模板不是注册 variant）。
- 测试边界：必须覆盖 border 输出和非 tile 尺寸倍数；使用非对称 weights 与非零 bias 以便分别暴露翻转 filter、缺 padding、漏 bias。旧 Wiki 记录 Round-8 `conv2d-3x3-fp32/run_001` 在 C500 上重建模板，通过独立参考与 KDA benchmark evidence check，并在主 workload 相对 task scalar SIMT baseline 测到 8.36×；为历史 artifact，非本仓新观测。

## 适用条件与反例

- 只适用于契约限定的 NCHW FP32 3x3/s1/d1/g1/padding1/bias 路径；其它 dtype/layout/kernel size、stride/dilation/groups 或 optional bias 不在该契约内。
- shared tile 的 halo 与尾 tile 必须分别 guard；缺少全线程 barrier 或越界 load 不填零、输出 store guard 会静默错。
- 不要把 conv2d-direct stencil 与 mcTlass implicit-GEMM conv 库混用；两者接口/布局/实现不同（见 mctlass-conv）。
- C500-only；8.36× 是旧模板特定主 workload 相对 task baseline 的历史结果，不外推其它 shape/硬件，不选 preferred。

## 契约与变体核对

| contract | operator | match / pending / boundary | 说明 |
|---|---|---|---|
| `conv2d-direct-nchw-3x3` | `conv2d` | `match={"bias": "required", "dilation": 1, "dtype": "fp32", "groups": 1, "layout": "NCHW", "padding": 1, "stride": 1}`; `pending=['input_shape', 'output_tile']`; boundary=Contiguous FP32 only. The measured instance has 3x3 weights, stride 1, dilation 1 and groups 1. | NCHW 3x3 cross-correlation, FP32 accumulation, bias, and zero padding. |

## 证据与验证边界

- 旧 Wiki `wiki/kernels/stencil-conv.md` 与 `artifacts/templates/standalone-stencil-conv/README.md`、`replay-c500/benchmark.json`、`replay-c500/correctness.json` 记录 C500 模板重建/验证与 8.36× 主 workload 比较（固定旧 Wiki 快照，本仓未重跑）。
- 契约与边界来自旧 Wiki 结构化字段；无本地源码 variant 文件可哈希核对。
- 旧 Wiki 固定来源：[wiki/...](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/wiki/kernels/stencil-conv.md#L1-L48)（旧结构化字段归档于该固定文件的 frontmatter，本卡不复制原始镜像）。
- 范围与验证边界：无注册 variants；未在本仓编译/运行 direct Conv2d stencil；input_shape、output_tile pending 未清；border/非 tile 倍数/非对称权重测试未在本仓重跑；C550 无验证；8.36× 为旧模板特定 workload 历史结果，不外推、不作为当前性能声明。

## 详细技术参考（固定旧 Wiki 快照）

Tile the output spatial plane. Cooperatively load the output tile plus its
one-cell halo into shared memory. Use zero for out-of-range loads and guard output
stores on tail tiles. Every thread reaches the tile barrier before valid threads
consume the tile. Reuse input values across neighboring outputs and include the
bias after the FP32 channel sum.

Test a border output and a non-multiple of the tile dimensions. Use asymmetric
weights and nonzero bias so a flipped filter, missing padding, or omitted bias
fails independently. Round-8 `conv2d-3x3-fp32/run_001` measured the tiled path
against the task's scalar SIMT baseline. See [archetype](../examples/kernel-archetypes.md#stencil-and-direct-convolution).

## Worked template

The [FP32 NCHW 3x3 template](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-stencil-conv/README.md)
was rebuilt on C500, passed the independent reference and KDA benchmark
evidence check, and measured 8.36× on its main workload against its task
baseline. See the [replay record](https://github.com/Truth-Ke/MetaX-KernelWiki/blob/738a12684143734c19ebe749b4ee0990f82470ff/artifacts/templates/standalone-stencil-conv/replay-c500/benchmark.json).

## 相关卡与参考

- [template-kernel-archetypes](../examples/kernel-archetypes.md)
- [technique-shared-memory-tiling](../optimizations/shared-memory-tiling.md)
- [api-mctlass-conv](../../mctlass/apis/mctlass-conv.md)
- 旧 Wiki 固定来源：`wiki/kernels/stencil-conv.md` @ `738a12684143734c19ebe749b4ee0990f82470ff`（固定快照 `kernel-kernelwiki-738a1268`）。
- 旧检索标签（保留以便检索）：maca, shared-memory-tiling, cuda-cpp。
