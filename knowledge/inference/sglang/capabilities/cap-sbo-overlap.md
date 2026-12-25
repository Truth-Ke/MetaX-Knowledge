---
type: Capability
title: SBO dispatch/combine 重叠（0522）
description: SBO combine-down-GEMM 重叠需 --enable-single-batch-overlap 与 deep_gemm/cutedsl 后端；MACA 上仅设备名 MetaX C550/MetaX C500 通过白名单，否则首次 forward ValueError；block_m=128 与 num_blocks 由 overlap 参数统一。
tags:
- task.lookup
- topic.parallelism
- topic.performance
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L747-L748
  locator: python/sglang/srt/environ.py:747-748
  role: reference
- key: field-sbo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L976-L978
  locator: python/sglang/srt/arg_groups/fields/exec_.py:976-978
  role: reference
- key: sbo-flags
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L29-L141
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:29-141
  role: constraint
- key: w4a8-sbo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L619-L655
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:619-655
  role: implementation
- key: entry-overlap
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py#L154-L214
  locator: python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:154-214
  role: implementation
- key: dsv2-sbo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v2.py#L1496-L1515
  locator: python/sglang/srt/models/deepseek_v2.py:1496-1515
  role: implementation
- key: dsv4-stream
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v4.py#L4007-L4016
  locator: python/sglang/srt/models/deepseek_v4.py:4007-4016
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-sbo-overlap.yaml
  locator: knowledge/metax/capabilities/cap-sbo-overlap.yaml
  role: reference
aliases:
- cap-sbo-overlap
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: partially_supported
public_api:
- MX_ENABLE_SBO_OVERLAP_DISPATCH
- MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM
- --enable-single-batch-overlap
- SGLANG_DEEPEP_LL_COMBINE_SEND_NUM_SMS
constraints:
- 两个 MX SBO env 默认 False；--enable-single-batch-overlap 默认 False
- combine-down-GEMM 需 is_sbo_enabled 且 (flashinfer_cutedsl 或 deep_gemm 非 Blackwell)
- 非 Blackwell 设备名白名单仅 ("MetaX C550","MetaX C500")，不匹配在首次 forward 抛 ValueError
- block_m=128 在 W4A8 down-GEMM、host combine_signal 尺寸与 W8A8 entrypoint 三处一致
- MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM 仅在 _is_cuda 且 is_sbo_enabled 时创建 moe_alt_stream
internal_implementation: SboFlags 决定是否启用；compute_overlap_args 计算 num_sms、block_m 与 signal 并做设备名白名单；W4A8/W8A8 调用 masked GEMM 传 overlap 参数；模型侧按 MX env 开关流重叠。
model_support: DeepSeek-V2/V4 系列 W4A8/W8A8 masked MoE；combine-down-GEMM 白名单仅 C550/C500
hardware_support: MACA C500/C550（设备名白名单）；C600U/OAM/vGPU 名称不在白名单，未验证
performance: 提交口径未复核；未测
tests: []
source_paths:
- python/sglang/srt/environ.py:747-748
- python/sglang/srt/batch_overlap/single_batch_overlap.py:29-141
- python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:619-655
- python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:154-214
- python/sglang/srt/models/deepseek_v2.py:1496-1515
- python/sglang/srt/models/deepseek_v4.py:4007-4016
claims:
- id: v0522-flags-gate
  kind: code
  section: 开关、默认值与约束
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - env
  - field-sbo
  - sbo-flags
  note: --enable-single-batch-overlap 默认 False；MX_ENABLE_SBO_OVERLAP_DISPATCH 与 MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM 默认 False。SboFlags.enable_combine_down_gemm_two_stream_overlap 需要 is_sbo_enabled() 且 (flashinfer_cutedsl 或 (deep_gemm 且非 Blackwell))。
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:29-141
- id: v0522-device-whitelist
  kind: code
  section: 开关、默认值与约束
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - sbo-flags
  note: compute_overlap_args 在非 Blackwell 的 combine-down-GEMM 分支检查 torch.cuda.get_device_name(0) 必须属于 ("MetaX C550","MetaX C500")，否则 raise ValueError("Current sbo only support C550/C500")；MIN_BLOCK_M=128，combine_signal_size=num_local_experts*ceil(num_tokens_static/128)；num_sms=SM 数-通信 SM 数。
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:82-141
- id: v0522-w4a8-overlap
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - w4a8-sbo
  - entry-overlap
  note: W4A8 masked down-GEMM 在 SBO 分支传 signal、single_batch_overlap=True、num_blocks=down_gemm_overlap_args.num_sms，并设 block_m=128、threshold=ceil(output_width/128)；W8A8 entrypoint 的 overlap 分支调用 mctlassEx MaskedGroupedGEMM 返回 kernel_m=128 与 threshold。
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:619-655
- id: v0522-model-streams
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - dsv2-sbo
  - dsv4-stream
  note: DeepSeek-V2 forward_deepep 的 sbo_overlap_dispatch_flag 由 SboFlags.enable_dispatch_shared_one_stream_overlap() 或 MX_ENABLE_SBO_OVERLAP_DISPATCH 决定（非 nextn）；DeepSeek-V4 在 _is_cuda 且 is_sbo_enabled 且 MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM 时创建独立 moe_alt_stream。
  locator: python/sglang/srt/models/deepseek_v2.py:1496-1515
---
## 机制

- **总开关**：`--enable-single-batch-overlap` 默认 False（`fields/exec_.py:976-978`）。`SboFlags.enable_combine_down_gemm_two_stream_overlap()` 在 `is_sbo_enabled()` 为真且（`flashinfer_cutedsl` 后端 或（`deep_gemm` 且非 Blackwell））时为真。
- **combine-down-GEMM 重叠**：`compute_overlap_args()` 计算通信 SM 数（默认非 Blackwell 3、Blackwell 32，可由 `SGLANG_DEEPEP_LL_COMBINE_SEND_NUM_SMS` 覆盖），`compute_num_sms = total SM - communicate_num_sms`。非 Blackwell 分支要求 `torch.cuda.get_device_name(0) in ("MetaX C550","MetaX C500")`，否则首次 forward 抛 `ValueError("Current sbo only support C550/C500")`；同时计算 `MIN_BLOCK_M=128`、`combine_signal_size = num_local_experts * ceil(num_tokens_static/128)` 并分配 int32 signal。
- **W4A8 down-GEMM**：`_run_masked_int8_int4_gemm` 在 `down_gemm_overlap_args` 存在时记录 start_event，调用 mctlassEx `MaskedGroupedGEMM` 并传 `signal`、`single_batch_overlap=True`、`num_blocks=down_gemm_overlap_args.num_sms`，设置 `meta_overlap_args["block_m"]=128` 与 `threshold=ceil(output_width/128)`。
- **W8A8 entrypoint**：`grouped_gemm_nt_int8int8bf16_masked()` 在传入 `overlap_args` 时调用 `MaskedGroupedGEMM` 传 signal/single_batch_overlap/num_blocks，返回 `kernel_m=128` 与 `threshold=ceil(n/max_block_n)`。
- **模型侧流**：DeepSeek-V2 `forward_deepep` 的 `sbo_overlap_dispatch_flag` 由 `SboFlags.enable_dispatch_shared_one_stream_overlap()` 或 `MX_ENABLE_SBO_OVERLAP_DISPATCH` 决定；DeepSeek-V4 在 `_is_cuda && is_sbo_enabled() && MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM` 时创建 `moe_alt_stream`。

## 开关、默认值与约束

- `MX_ENABLE_SBO_OVERLAP_DISPATCH`、`MX_ENABLE_DSV4_SBO_MOE_SEPARATE_STREAM` 默认 False（`environ.py:747-748`）；`--enable-single-batch-overlap` 默认 False。
- 设备名白名单为精确字符串 `("MetaX C550", "MetaX C500")`；C600U、OAM、vGPU 等不在名单会在首次走到该 forward 路径时抛 `ValueError`，不是启动期校验。
- `block_m=128` 在 W4A8 down-GEMM（`deep_gemm.py:651`）、host 侧 combine_signal 尺寸（`single_batch_overlap.py:126`）与 W8A8 entrypoint（`entrypoint.py:212`）三处一致；`CombineOverlapArgs.block_m` 默认 64（`single_batch_overlap.py:71`）。
- SBO combine-down-GEMM 路径只在非 Blackwell 走 MACA 白名单分支；Blackwell 路径使用 uint32 signal。
- 依赖 masked layout 与 DeepEP low_latency 的 W4A8/W8A8 路径；normal 路径不走该 masked overlap 分支。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 C500/C550 实机验证 SBO 性能与正确性；C600U 不在设备名白名单。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-sbo-overlap`（`knowledge/metax/capabilities/cap-sbo-overlap.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-quant`、`upstream-metax-moe`、`upstream-metax-dist`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-sbo-overlap`（`knowledge/metax/capabilities/cap-sbo-overlap.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`partially_supported`
- 旧字段 `knowledge_scope`：`mixed`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-moe](../guides/maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [topic-maca-quant](../guides/quantization.md) (`inference/sglang/guides/quantization`)
- [cap-w4a8-ll](cap-w4a8-ll.md) (`inference/sglang/capabilities/cap-w4a8-ll`)
- [cap-num-blocks](cap-num-blocks.md) (`inference/sglang/capabilities/cap-num-blocks`)
- [pitfall-sbo-device-whitelist](../runbooks/pitfall-sbo-device-whitelist.md) (`inference/sglang/runbooks/pitfall-sbo-device-whitelist`)

### 旧来源

- `upstream-metax-quant`
- `upstream-metax-moe`
- `upstream-metax-dist`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: mixed
verified_at: '2026-11-26'
commit_refs:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
- https://github.com/MetaX-MACA/sglang/commit/e6589236535e9bea340bc84a3371b47971a63d98
- https://github.com/MetaX-MACA/sglang/commit/9d9913570703880bd3c52c4ebbd6afed67122ebb
- https://github.com/MetaX-MACA/sglang/commit/189f9b8c04b35abe8f4e9c5e6f75c1b6653271b4
commit_refs_pinned:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
- https://github.com/MetaX-MACA/sglang/commit/e6589236535e9bea340bc84a3371b47971a63d98
- https://github.com/MetaX-MACA/sglang/commit/9d9913570703880bd3c52c4ebbd6afed67122ebb
commit_refs_corpus:
- https://github.com/MetaX-MACA/sglang/commit/189f9b8c04b35abe8f4e9c5e6f75c1b6653271b4
```
