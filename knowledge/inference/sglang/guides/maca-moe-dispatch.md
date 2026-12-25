---
type: Guide
title: MACA MoE 分派与 DeepEP normal 指南（v0522 断言）
description: SGLang MACA MoE 的三条 GEMM 通道、DeepEP normal/LL 约束与证据边界。
tags:
- task.lookup
- topic.parallelism
- topic.quantization
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: layer-0522
  snapshot: sglang-metax-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L445-L513
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py:445-513
  role: reference
- key: kernels-0522
  snapshot: sglang-metax-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L2981-L3013
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py:2981-3013
  role: reference
- key: layer-cr1
  snapshot: sglang-metax-5e6ce8f9
  resource: https://github.com/MetaX-MACA/sglang/blob/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e/python/sglang/srt/layers/moe/ep_moe/layer.py#L442-L510
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py:442-510
  role: reference
- key: kernels-cr1
  snapshot: sglang-metax-5e6ce8f9
  resource: https://github.com/MetaX-MACA/sglang/blob/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L3041-L3074
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py:3041-3074
  role: reference
aliases:
- topic-maca-moe
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: unknown
claims:
- id: v0522-normal-w4a8
  kind: code
  section: MoE 分派
  scope:
    framework: sglang
    branch: v0522
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - layer-0522
  - kernels-0522
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py:445-513
  note: normal int4 W4A8 经 forward_normal 走 ContinuousGroupedGEMM；LL W4A8 是另一条 masked kernel，不能混用。
- id: cr1-normal-w4a8
  kind: code
  section: MoE 分派
  scope:
    framework: sglang
    branch: cr1
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - layer-cr1
  - kernels-cr1
  note: cr1 固定提交 5e6ce8f9 经 GitHub 文件接口核对 normal W4A8 经 forward_normal/ContinuousGroupedGEMM（layer.py:442-510，ep_moe_kernels.py:3041-3074）；本地克隆仍缺提交，非维护者批准或实机验证。
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py:442-510
---
## MoE 分派

MACA MoE 有三条通道：masked mctlassEx（low_latency）、连续 `ContinuousGroupedGEMM`（normal）与 Triton 回退。详见 [DeepEP normal 契约](../capabilities/deepep-normal-contract.md) 与 [0522 INT8 开关声明](../capabilities/normal-int8-flag.md)。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- cr1 固定提交 5e6ce8f9 的源码经远程文件接口核对（reviewed bounds 442-510、3041-3074），本地克隆缺该提交；不构成维护者批准，也不证明设备执行。
- 未提供部署包与 profiler；C550/C600U 未实机验证，结论停在代码/接口层。

