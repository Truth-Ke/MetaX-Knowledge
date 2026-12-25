---
type: Capability
title: INT8 主 KV cache（0522：几何、默认与模型门控）
description: 0522 将 --kv-cache-dtype int8 映射为 torch.int8；V4 INT8 主 KV 为 608 B/token（576 data + 32 scale），比 FP8 的 584 B 更大；DSA packed INT8 为 656 B/token；Kimi-K3/K3.1 各有独立约束。
tags:
- task.lookup
- topic.kv_cache
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: field-kv
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/model.py#L192-L218
  locator: python/sglang/srt/arg_groups/fields/model.py:192-218
  role: reference
- key: configure-dtype
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/kv_cache_dtype.py#L65-L68
  locator: python/sglang/srt/mem_cache/kv_cache_dtype.py:65-68
  role: implementation
- key: layout-int8
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L29-L45
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:29-45
  role: implementation
- key: layout-int8b
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L95-L114
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:95-114
  role: implementation
- key: pool-bytes
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L339-L380
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:339-380
  role: implementation
- key: dsa-override
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/overrides.py#L508-L533
  locator: python/sglang/srt/arg_groups/overrides.py:508-533
  role: constraint
- key: v4-override
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/overrides.py#L970-L994
  locator: python/sglang/srt/arg_groups/overrides.py:970-994
  role: implementation
- key: pool-int8-layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L1409-L1414
  locator: python/sglang/srt/model_executor/pool_configurator.py:1409-1414
  role: constraint
- key: dsa-layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsa/kv_cache_layout.py#L20-L42
  locator: python/sglang/kernels/ops/attention/dsa/kv_cache_layout.py:20-42
  role: implementation
- key: kimi-int8
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/kimi_k3_int8.py#L12-L41
  locator: python/sglang/kernels/ops/kvcache/kimi_k3_int8.py:12-41
  role: implementation
- key: kimi-k31
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/overrides.py#L790-L819
  locator: python/sglang/srt/arg_groups/overrides.py:790-819
  role: constraint
- key: kimi-k31-override
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/model_overrides/kimi_k3.py#L201-L210
  locator: python/sglang/srt/arg_groups/model_overrides/kimi_k3.py:201-210
  role: constraint
- key: kimi-k3-int8
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/model_overrides/kimi_k3.py#L52-L66
  locator: python/sglang/srt/arg_groups/model_overrides/kimi_k3.py:52-66
  role: constraint
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-int8-kv.yaml
  locator: knowledge/metax/capabilities/cap-int8-kv.yaml
  role: reference
aliases:
- cap-int8-kv
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: partially_supported
public_api:
- --kv-cache-dtype
constraints:
- INT8 主 KV 608 B/token 大于 FP8 584 B/token（scale 32 B vs 8 B）
- INT8/BF16 主 KV 只允许 V4 layout；非 V4 抛 ValueError
- DSV4 --kv-cache-dtype auto 解析为 fp8_e4m3（NPU 为 bfloat16）；允许 bf16/fp8_e4m3/int8
- DSA int8 主 KV 在 HIP 直接 ValueError；packed INT8 需 512+64 维度
- Kimi-K3.1 只接受 auto|fp8_e4m3，拒绝 hisparse、dcp>1、unified-memory
internal_implementation: configure_kv_cache_dtype 统一解析 dtype；V4 layout 与 kv_cache_bytes_per_token 决定字节几何；DSA/Kimi 各走自己的 packed INT8 布局与 override 校验。
model_support: DeepSeek-V4/V4.1 主 KV；0522 DSA（GLM/DeepSeek DSA）与 Kimi-K3 的 INT8 布局；Kimi-K3.1 仅 fp8_e4m3/auto
hardware_support: MACA C500/C550/C600U（未实机验证）
performance: not measured
tests:
- test/registered/unit/mem_cache/test_dsv4_int8_layout.py
- test/registered/kernels/ops/attention/test_dsv4_int8_cache.py
source_paths:
- python/sglang/srt/arg_groups/fields/model.py:192-218
- python/sglang/srt/mem_cache/kv_cache_dtype.py:65-68
- python/sglang/kernels/ops/attention/dsv4/kv_layout.py:29-45
- python/sglang/kernels/ops/attention/dsv4/kv_layout.py:95-114
- python/sglang/srt/arg_groups/overrides.py:508-533
- python/sglang/srt/arg_groups/overrides.py:790-819
- python/sglang/kernels/ops/kvcache/kimi_k3_int8.py:12-41
claims:
- id: v0522-dsv4-int8-geometry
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
  - field-kv
  - configure-dtype
  - layout-int8
  - layout-int8b
  - pool-bytes
  note: --kv-cache-dtype choices 含 int8；configure_kv_cache_dtype 把 int8 映射到 torch.int8。V4 layout 的 INT8 形态为 576 B data + 32 B scale = 608 B/token（FP8 为 576+8=584；BF16 为 1024）；INT8/BF16 主 KV 只允许 V4 layout，非 V4 抛 ValueError；int8 页仍按 576 B 对齐。池构造断言 448+64*2+scale_bytes 与页对齐公式。
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:95-114
- id: v0522-dsv4-dtype-default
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
  - v4-override
  note: DeepseekV4ForCausalLM 在 --kv-cache-dtype auto 时默认改为 fp8_e4m3（NPU 为 bfloat16）；允许 fp8_e4m3/bfloat16/int8，其他值 assert。
  locator: python/sglang/srt/arg_groups/overrides.py:970-994
- id: v0522-dsa-int8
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
  - dsa-override
  - dsa-layout
  note: 0522 的 DSA override 已接受 bfloat16/fp8_e4m3/int8，但 int8 在 HIP 上直接 ValueError；DSA packed INT8 行与 512+64 FP8 ABI 对齐为 656 B/token（512 NoPE + 4×4 B FP32 scale + 64×2 B BF16 RoPE），并校验 dim_nope=512、dim_rope=64。
  locator: python/sglang/srt/arg_groups/overrides.py:508-533
- id: v0522-kimi-int8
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
  - kimi-int8
  - kimi-k3-int8
  note: Kimi-K3 INT8 路径要求 nope 512、rope 64 的 BF16 输入，group_size 固定 128；输出 nope_part 528 B（512 int8 + 16 B fp32 scale）与 rope_part 128 B，共 656 B/token。Kimi-K3 override 在 kv_cache_dtype==int8 时拒绝 dcp_size>1，未指定 attention backend 时选择 Triton prefill/decode。
  locator: python/sglang/kernels/ops/kvcache/kimi_k3_int8.py:12-41
- id: v0522-kimi-k31-constraints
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
  - kimi-k31
  - kimi-k31-override
  note: Kimi-K3.1 只接受 --kv-cache-dtype auto|fp8_e4m3；--enable-hisparse 直接 ValueError；model override 拒绝 dcp_size>1 与 --enable-unified-memory；DSA backend 固定 flashmla_kv（HIP 为 triton）。
  locator: python/sglang/srt/arg_groups/overrides.py:790-819
- id: v0522-int8-not-smaller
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
  - layout-int8
  - layout-int8b
  - pool-int8-layout
  note: INT8 主 KV（608 B/token）比 FP8（584 B/token）更大，因为 scale 从 8 B（含 1 B pad）涨到 32 B；预算侧非 V4 的 int8 布局直接 ValueError。
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:95-106
---
## 机制

- **DSV4/DSV4.1 主 KV**：`configure_kv_cache_dtype` 将 `--kv-cache-dtype int8` 解析为 `torch.int8`。V4 layout 固定 448 B FP8 NoPE + 64×2 B BF16 RoPE = 576 B data；INT8 只更换 scale 区（32 B），合计 608 B/token，页宽仍按 576 B 对齐。BF16 主 KV 为 1024 B/token 且不对齐页宽。INT8/BF16 都只允许 V4 layout，其他 layout 在公式层抛 `ValueError`，预算侧 `pool_configurator` 也拒绝非 v4 的 int8 页。
- **默认 dtype**：`DeepseekV4ForCausalLM` 在 `--kv-cache-dtype auto` 时改为 `fp8_e4m3`；NPU 用 `bfloat16`；允许 `fp8_e4m3`/`bfloat16`/`int8`。
- **DSA（GLM/DeepSeek DSA）**：0522 的 DSA override 允许 `bfloat16`、`fp8_e4m3`、`int8`，但 `int8` 在 HIP 直接报错。packed INT8 布局为 512 B NoPE + 4×4 B FP32 scale + 64×2 B BF16 RoPE = 656 B/token，并要求 `kv_lora_rank=512, qk_rope_head_dim=64`。
- **Kimi-K3**：`quantize_k_cache_int8_separate` 要求 BF16 的 512/64 维度输入且 `group_size=128`，nope_part 528 B（512 int8 + 16 B FP32 scale）加 rope_part 128 B，共 656 B/token。Kimi-K3 override 在 int8 KV 下拒绝 DCP，并在未指定 attention backend 时选择 Triton prefill/decode。
- **Kimi-K3.1**：只允许 `--kv-cache-dtype auto|fp8_e4m3`，拒绝 `--enable-hisparse`、`--dcp-size>1` 与 `--enable-unified-memory`；DSA backend 固定 `flashmla_kv`（HIP 为 `triton`）。

## 开关、默认值与约束

- `--kv-cache-dtype` 默认 `auto`（V4 家族解析为 fp8_e4m3，NPU 为 bfloat16；choices 含 int8/bfloat16/fp8_e4m3 等）。
- INT8 主 KV 比 FP8 大 24 B/token（608 vs 584），不能按名字当作省显存；小页对齐后折算会更高。
- INT8/BF16 主 KV 只允许 V4 layout；DSA packed INT8 只接受 512+64 维度。
- HIP 上 DSA INT8 主 KV 直接 `ValueError`；Kimi-K3.1 的 KV dtype 和特性限制独立于 DSA override。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 C500/C550/C600U 实机验证 INT8 精度或性能。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-int8-kv`（`knowledge/metax/capabilities/cap-int8-kv.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-quant`、`upstream-metax-memory`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-int8-kv`（`knowledge/metax/capabilities/cap-int8-kv.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`partially_supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [topic-maca-quant](../guides/quantization.md) (`inference/sglang/guides/quantization`)
- [cap-kv-geometry](cap-kv-geometry.md) (`inference/sglang/capabilities/cap-kv-geometry`)
- [cap-index-cache](cap-index-cache.md) (`inference/sglang/capabilities/cap-index-cache`)
- [pitfall-int8-kv-not-smaller](../runbooks/pitfall-int8-kv-not-smaller.md) (`inference/sglang/runbooks/pitfall-int8-kv-not-smaller`)
- [pitfall-branch-capability-mismatch](../runbooks/pitfall-branch-capability-mismatch.md) (`inference/sglang/runbooks/pitfall-branch-capability-mismatch`)

### 旧来源

- `upstream-metax-quant`
- `upstream-metax-memory`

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
