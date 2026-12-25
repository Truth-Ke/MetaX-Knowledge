---
type: Runbook
title: SBO 设备名白名单：首次 forward 才抛 ValueError（C550/C500）
description: v0522 SBO combine-down-GEMM 双流重叠的精确设备名白名单（MetaX C550/C500）、SboFlags 触发条件、forward 期报错与处理，以及两个 MX env 的区别。
tags:
- task.debugging
- topic.operators
- topic.parallelism
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sbo-flags
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L29-L55
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:29-55
  role: implementation
- key: sbo-check
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L82-L131
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:82-131
  role: implementation
- key: env-mx
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L744-L749
  locator: python/sglang/srt/environ.py:744-749
  role: reference
- key: fields-exec
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L970-L979
  locator: python/sglang/srt/arg_groups/fields/exec_.py:970-979
  role: reference
- key: sbo-flag-env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/utils.py#L492-L500
  locator: python/sglang/srt/layers/moe/utils.py:492-500
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/pitfalls/pitfall-sbo-device-whitelist.yaml
  locator: knowledge/metax/pitfalls/pitfall-sbo-device-whitelist.yaml
  role: reference
aliases:
- pitfall-sbo-device-whitelist
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
symptoms:
- '开启 SBO 后服务可启动，但首个 forward 抛 ValueError: Current sbo only support C550/C500；设备名非白名单精确字符串（C600U/OAM/vGPU 等）时出现。'
steps:
- 打印 torch.cuda.get_device_name(0) 原始字符串逐字比对白名单。
- 确认 --enable-single-batch-overlap 开启且 runner backend 满足 SboFlags 条件（deep_gemm 非 Blackwell 或 flashinfer_cutedsl）。
- 看报错栈是否在 compute_overlap_args；确认 MX_ENABLE_SBO_OVERLAP_DISPATCH/DSV4_SBO 并非此开关。
exit_criteria:
- v0522 single_batch_overlap.py:124-125 白名单与设备名逐字匹配，或关闭 SBO。
- 开启 SBO 后发请求不再出现首次 forward 的 ValueError。
- 未误改 MX_* 独立 env 指望绕过白名单。
rollback: 使用 C550/C500 或关闭 --enable-single-batch-overlap；不要在未验证 signal 布局/MIN_BLOCK_M=128 的情况下把其他设备名加入白名单。
claims:
- id: v0522-sbo-whitelist
  kind: code
  section: 根因
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sbo-flags
  - sbo-check
  - env-mx
  - fields-exec
  - sbo-flag-env
  note: SboFlags.enable_combine_down_gemm_two_stream_overlap()（single_batch_overlap.py:33-41）要求 is_sbo_enabled() 且（moe runner 为 flashinfer_cutedsl，或 deep_gemm 且非 Blackwell）。compute_overlap_args（:82-131）在启用该分支且非 Blackwell 时，:124-125 检查 torch.cuda.get_device_name(0) in ("MetaX C550","MetaX C500")，否则 raise ValueError("Current sbo only support C550/C500")；MACA 分支 MIN_BLOCK_M=128，combine_signal_size=num_local_experts*ceil(num_tokens_static/128)。异常发生在 forward 路径而非启动参数解析。--enable-single-batch-overlap 默认 False（fields/exec_.py:976-978）；MX_ENABLE_SBO_OVERLAP_DISPATCH 与 MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM 默认 False（environ.py:747-748），是独立 env。
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:116-131
- id: v0522-sbo-check
  kind: code
  section: 验证
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sbo-flags
  - sbo-check
  - env-mx
  note: 核验：打印 torch.cuda.get_device_name(0) 原始字符串逐字对比 ("MetaX C550", "MetaX C500")；确认 --enable-single-batch-overlap 开启且 runner backend 满足 cond；检查报错栈在 compute_overlap_args；C600U/OAM/vGPU 若设备名不同会触发；MX env 是独立 dispatch/DSV4 stream 开关，不要误改。
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:124-125
---
## 症状

开启 SBO combine-down-GEMM 双流重叠后服务能正常启动，但第一个 forward 才抛：

`ValueError: Current sbo only support C550/C500`

C600U、OAM/vGPU 设备名或任何 `torch.cuda.get_device_name(0)` 不等于 `"MetaX C550"`/`"MetaX C500"` 的卡都会触发（名称必须逐字匹配，含空格/后缀差异）。

## 环境

```yaml
frameworks:
- sglang-maca
hardware:
- maca
branches:
- v0522
```

## 根因

- 触发条件：`SboFlags.enable_combine_down_gemm_two_stream_overlap()`（`single_batch_overlap.py:33-41`）为真——`is_sbo_enabled()`（`--enable-single-batch-overlap`，默认 False，`fields/exec_.py:976-978`）且（moe runner 为 `flashinfer_cutedsl`，或 `deep_gemm` 且非 Blackwell）。
- `compute_overlap_args`（`:82-131`）在 `enable_combine_down_gemm_two_stream_overlap()` 分支内，非 Blackwell 时执行 `:124-125`：
  ```python
  if torch.cuda.get_device_name(0) not in ("MetaX C550", "MetaX C500"):
      raise ValueError("Current sbo only support C550/C500")
  ```
  随后 `MIN_BLOCK_M = 128`，`combine_signal_size = num_local_experts * ceil(num_tokens_static / 128)`。
- 该检查在 forward 执行路径中，不在启动参数校验阶段，所以服务可先启动成功。
- `MX_ENABLE_SBO_OVERLAP_DISPATCH` 与 `MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM`（`environ.py:747-748`，默认 False）是独立的沐曦 env，不是这个 combine-down 白名单开关；不要误改。
- Blackwell 分支走 `is_blackwell()` 的 uint32 combine_signal，不进入该设备名白名单。

## 诊断步骤

1. 打印 `torch.cuda.get_device_name(0)` 的原始字符串，与 `("MetaX C550", "MetaX C500")` 逐字比较（注意 OAM/vGPU/型号后缀）。
2. 确认 `--enable-single-batch-overlap` 是否开启，以及 `--moe-runner-backend` 是否为 `deep_gemm`（或 `flashinfer_cutedsl`）并满足 `SboFlags.enable_combine_down_gemm_two_stream_overlap()`。
3. 查看报错栈是否落在 `compute_overlap_args`（`single_batch_overlap.py:82-131`）而非启动参数解析。
4. 确认没有把 `MX_ENABLE_SBO_OVERLAP_DISPATCH`/`MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM` 当作此路径的开关。

## 修复

- 使用白名单内的 C550/C500；或关闭该重叠路径（不启用 SBO，即 `--enable-single-batch-overlap` 关闭/False）。
- 确需在其他卡型启用时，先验证 `MIN_BLOCK_M=128` 与 `combine_signal` 布局、mctlassEx/内核在该卡上正确，再考虑扩展白名单；不要只删校验。
- 注意 C550/C600U 硬件能力边界见 [hardware-c550.md](../guides/hardware-c550.md)、[hardware-c600u.md](../guides/hardware-c600u.md)，代码白名单不等于性能或正确性实测。

## 验证

- 目标卡上 `torch.cuda.get_device_name(0)` 与白名单逐字一致，或 SBO 关闭后首次 forward 不再抛 ValueError。
- 源码核对：`single_batch_overlap.py:29-55,82-131`、`fields/exec_.py:976-978`、`environ.py:747-748`。

## 影响版本

- v0522（`dab23465`）

## 限制

- 未在 C600U/OAM/vGPU 实机复现；硬件支持边界以硬件卡为准。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`pitfall-sbo-device-whitelist`（`knowledge/metax/pitfalls/pitfall-sbo-device-whitelist.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Runbook`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`pitfall-sbo-device-whitelist`（`knowledge/metax/pitfalls/pitfall-sbo-device-whitelist.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`pitfall`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-kernels](../guides/kernels.md) (`inference/sglang/guides/kernels`)
- [topic-maca-moe](../guides/maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [topic-maca-deploy-checklist](../guides/deploy-checklist.md) (`inference/sglang/guides/deploy-checklist`)

### 旧来源

- `doc-main-guide`
- `src-metax-docs`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: metax
verified_at: '2026-11-26'
commit_refs:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_pinned:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_corpus: []
```
