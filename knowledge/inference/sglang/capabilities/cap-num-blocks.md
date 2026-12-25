---
type: Capability
title: W4A8 masked GEMM 的 num_blocks 来源（0522）
description: 0522 没有 MX_MASKED_INT8_INT4_GEMM_NUM_BLOCKS；W4A8/W8A8 masked SBO 使用 compute_overlap_args 计算的 num_sms 作为 num_blocks，并固定 block_m=128。
tags:
- task.lookup
- topic.operators
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: overlap-compute
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L82-L141
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:82-141
  role: implementation
- key: w4a8-sbo
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L619-L655
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:619-655
  role: implementation
- key: w8a8-entry
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py#L154-L214
  locator: python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:154-214
  role: implementation
- key: env-mx
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L744-L754
  locator: python/sglang/srt/environ.py:744-754
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-num-blocks.yaml
  locator: knowledge/metax/capabilities/cap-num-blocks.yaml
  role: reference
aliases:
- cap-num-blocks
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: unknown
public_api:
- SGLANG_DEEPEP_LL_COMBINE_SEND_NUM_SMS
constraints:
- 0522 未定义 MX_MASKED_INT8_INT4_GEMM_NUM_BLOCKS
- num_blocks=down_gemm_overlap_args.num_sms = SM 数 - 通信 SM 数
- 通信 SM 数默认非 Blackwell=3、Blackwell=32，可由 SGLANG_DEEPEP_LL_COMBINE_SEND_NUM_SMS 覆盖
- SBO 分支传 signal + single_batch_overlap=True + num_blocks；block_m=128
- 非 overlap 路径不传 signal/num_blocks，走普通 grouped GEMM
internal_implementation: SBO compute_overlap_args 算 compute_num_sms；W4A8 masked 与 W8A8 entrypoint 的 MaskedGroupedGEMM 调用使用该值作为 num_blocks，并固定 block_m=128。
model_support: MACA W4A8/W8A8 masked MoE（DeepSeek-V4 Flash 等）
hardware_support: MACA C500/C550（SBO device whitelist）；C600U 不在白名单（代码/配置路径，未实机验证）
performance: 提交口径未复核；未测
tests: []
source_paths:
- python/sglang/srt/batch_overlap/single_batch_overlap.py:82-141
- python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:619-655
- python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:154-214
- python/sglang/srt/environ.py:744-754
claims:
- id: v0522-overlap-num-sms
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
  - overlap-compute
  note: compute_overlap_args 用 multi_processor_count 减去 communicate_num_sms 得 compute_num_sms；communicate_num_sms 在未设 SGLANG_DEEPEP_LL_COMBINE_SEND_NUM_SMS 时非 Blackwell 为 3（Blackwell 32），并写入 DownGemmOverlapArgs.num_sms。
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py:82-141
- id: v0522-w4a8-num-blocks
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
  note: W4A8 masked down-GEMM 进入 SBO 分支时调用 mctlassEx MaskedGroupedGEMM，带 signal=down_gemm_overlap_args.signal、single_batch_overlap=True、num_blocks=down_gemm_overlap_args.num_sms，并设 meta_overlap_args block_m=128、threshold=ceil(output_width/128)。
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:619-655
- id: v0522-w8a8-entry-overlap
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
  - w8a8-entry
  note: grouped_gemm_nt_int8int8bf16_masked 在 overlap_args 非 None 时走 mctlassEx MaskedGroupedGEMM，传 signal/single_batch_overlap=True/num_blocks=overlap_args.num_sms，返回 (kernel_m=128, threshold=ceil(n/max_block_n))；overlap_args 为 None 时走 deep_gemm.m_grouped_gemm_int8_int8_bf16_nt_masked。
  locator: python/sglang/srt/layers/deep_gemm_wrapper/entrypoint.py:154-214
- id: v0522-env-absence
  kind: declaration
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - env-mx
  note: 0522 的 MX_* env 段（environ.py:744-754）中没有 MX_MASKED_INT8_INT4_GEMM_NUM_BLOCKS；该变量在 0522 源码树无读取点，num_blocks 来自 compute_overlap_args 的 num_sms。
  locator: python/sglang/srt/environ.py:744-754
---
## 机制

0522 中 W4A8 masked GEMM 的 `num_blocks` 不由独立 env 覆盖，而来自 SBO 重叠参数：

- `compute_overlap_args()` 取 `total_num_sms = torch.cuda.get_device_properties("cuda").multi_processor_count`，通信 SM 数 `communicate_num_sms` 默认：非 Blackwell 为 3，Blackwell 为 32；若设置了 `SGLANG_DEEPEP_LL_COMBINE_SEND_NUM_SMS` 则取该值。`compute_num_sms = total_num_sms - communicate_num_sms` 并放入 `DownGemmOverlapArgs.num_sms`。
- W4A8 masked down-GEMM 在 SBO 分支调用 `MaskedGroupedGEMM(... signal=down_gemm_overlap_args.signal, single_batch_overlap=True, num_blocks=down_gemm_overlap_args.num_sms)`，并设置 `meta_overlap_args["block_m"]=128`、`threshold=ceil(output_width/128)`。
- W8A8 的 `grouped_gemm_nt_int8int8bf16_masked()` 在传入 `overlap_args` 时同样调用 mctlassEx `MaskedGroupedGEMM`，使用 `num_blocks=overlap_args.num_sms`，返回 `kernel_m=128` 与 `threshold=ceil(n/max_block_n)`；无 overlap_args 时走 `deep_gemm.m_grouped_gemm_int8_int8_bf16_nt_masked`。
- 0522 的 `environ.py:744-754` 定义的是 MX 融合/对齐/SBO/warmup/MX_OPT 等变量，**没有** `MX_MASKED_INT8_INT4_GEMM_NUM_BLOCKS`，全树也无该名称读取点。

## 开关、默认值与约束

- 0522 没有 `MX_MASKED_INT8_INT4_GEMM_NUM_BLOCKS`；不要在 0522 配置该 env。
- `num_blocks` 由 SM 数推导，并受 `SGLANG_DEEPEP_LL_COMBINE_SEND_NUM_SMS` 与 Blackwell 默认值影响。
- 只有进入 SBO combine-down-GEMM 分支/overlap 路径才使用 `signal`/`single_batch_overlap`/`num_blocks`；非 overlap 调用走普通 masked grouped GEMM。
- block 尺寸在 W4A8 down-GEMM 与 W8A8 entrypoint 都返回/写入 128，host 侧 combine_signal 尺寸也按 `MIN_BLOCK_M=128` 计算（`single_batch_overlap.py:127-132`）；改一处会导致布局不匹配。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在设备上测 grid 覆盖收益。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-num-blocks`（`knowledge/metax/capabilities/cap-num-blocks.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-quant`、`upstream-metax-moe`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-num-blocks`（`knowledge/metax/capabilities/cap-num-blocks.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-quant](../guides/quantization.md) (`inference/sglang/guides/quantization`)
- [topic-maca-moe](../guides/maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [cap-w4a8-ll](cap-w4a8-ll.md) (`inference/sglang/capabilities/cap-w4a8-ll`)
- [cap-sbo-overlap](cap-sbo-overlap.md) (`inference/sglang/capabilities/cap-sbo-overlap`)

### 旧来源

- `upstream-metax-quant`
- `upstream-metax-moe`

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
