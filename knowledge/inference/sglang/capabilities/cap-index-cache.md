---
type: Capability
title: DSV4/DSA index cache 选择与行宽（0522）
description: 0522 的 DSV4 index cache 由字符串解析器与 dsv4_index_cache_kind() 枚举共同决定，两者边界不同；DSA IndexerKPool 按 SGLANG_DSA_INDEX_CACHE_TYPE 选 int8/fp8；默认值由 overrides 按模型与量化配置推断。
tags:
- task.lookup
- topic.kv_cache
- topic.precision
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1721-L1722
  locator: python/sglang/srt/environ.py:1721-1722
  role: reference
- key: str-resolver
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/dsv4_index_cache.py#L10-L25
  locator: python/sglang/srt/mem_cache/dsv4_index_cache.py:10-25
  role: implementation
- key: dsa-default
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/overrides.py#L536-L555
  locator: python/sglang/srt/arg_groups/overrides.py:536-555
  role: implementation
- key: v4-default
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/overrides.py#L997-L1026
  locator: python/sglang/srt/arg_groups/overrides.py:997-1026
  role: implementation
- key: kind-enum
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsv4/index_cache_kind.py#L14-L58
  locator: python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
  role: implementation
- key: dsa-pool
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsa/dsa_indexer_kpool.py#L72-L78
  locator: python/sglang/srt/layers/attention/dsa/dsa_indexer_kpool.py:72-78
  role: implementation
- key: dsa-pool-dtype
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsa/dsa_indexer_kpool.py#L247-L265
  locator: python/sglang/srt/layers/attention/dsa/dsa_indexer_kpool.py:247-265
  role: implementation
- key: index-bytes
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L59-L65
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:59-65
  role: implementation
- key: index-bf16-fp4
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L652-L662
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:652-662
  role: constraint
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-index-cache.yaml
  locator: knowledge/metax/capabilities/cap-index-cache.yaml
  role: reference
aliases:
- cap-index-cache
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- SGLANG_DSV4_INDEX_CACHE_TYPE
- SGLANG_DSA_INDEX_CACHE_TYPE
constraints:
- 两个独立 env，默认均为 int8：SGLANG_DSV4_INDEX_CACHE_TYPE 与 SGLANG_DSA_INDEX_CACHE_TYPE
- get_dsv4_index_cache_type() 非 MACA 恒 fp8；dsv4_index_cache_kind() 则把非 MACA int8/bf16/其它值落到 FP4
- DSV4 fp8 checkpoint 默认推断：deepseek_v41→fp4、deepseek_v4→fp8；其它 model_type 抛 NotImplementedError
- DSA IndexerKPool 只支持 fp8/int8；bf16 与 FP4 indexer 组合在池构造抛 ValueError
- dsv4_index_cache_kind() 结果进程内缓存
internal_implementation: 字符串解析器供池预算/索引读写；枚举解析器 dsv4_index_cache_kind() 缓存进程级 kind；overrides 按 quant_method 与 model_type 写默认 env；DSA 池按 raw/real dtype 校验。
model_support: DSV4/V4.1 与 DeepSeek 家族 DSA 模型（含 GLM DSA）；Kimi-K3 主 KV 另有独立实现
hardware_support: MACA C500/C550/C600U；非 MACA 的解析器与低 ratio force_fp4 仍直接读 env（代码/配置路径，未实机验证）
performance: not measured
tests:
- test/registered/unit/mem_cache/test_dsv4_index_cache.py
- test/registered/unit/layers/test_dsv4_nonpaged_indexer.py
source_paths:
- python/sglang/srt/environ.py:1721-1722
- python/sglang/srt/mem_cache/dsv4_index_cache.py:10-25
- python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
- python/sglang/srt/arg_groups/overrides.py:536-555
- python/sglang/srt/arg_groups/overrides.py:997-1026
- python/sglang/srt/layers/attention/dsa/dsa_indexer_kpool.py:72-78
- python/sglang/srt/layers/attention/dsa/dsa_indexer_kpool.py:247-265
claims:
- id: v0522-dsv4-string-resolver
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
  - str-resolver
  note: get_dsv4_index_cache_type()：非 MACA 恒返回 fp8；MACA 读 SGLANG_DSV4_INDEX_CACHE_TYPE，bfloat16 归一为 bf16，只接受 int8/fp8/bf16/fp4，其他值 ValueError；storage dtype 映射 int8→int8、fp8/fp4→uint8、bf16→bfloat16。
  locator: python/sglang/srt/mem_cache/dsv4_index_cache.py:10-25
- id: v0522-kind-resolver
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
  - kind-enum
  - index-bytes
  - index-bf16-fp4
  note: dsv4_index_cache_kind() 带 functools.cache：仅 fp8 返回 FP8、MACA+int8 返回 INT8，其余（包括非 MACA int8、bf16、fp4）返回 FP4。slot_bytes 对 FP4 为 head//2 + head//32，其余为 head + head//128*4；buffer_dtype 仅 INT8 用 int8，其余 uint8。use_fp4_indexer 与 bf16 storage 同时出现会在池构造抛 ValueError。
  locator: python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
- id: v0522-v4-defaults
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
  - v4-default
  - env
  note: SGLANG_DSV4_INDEX_CACHE_TYPE 默认 int8。未显式设置时：无 quantization_config 且 compression_config.format=="int-quantized" → 设 int8；quantization_config.quant_method=="fp8" 时按 _DSV4_INDEX_CACHE_DTYPES 推断（deepseek_v41→fp4、deepseek_v4→fp8），未知 model_type 抛 NotImplementedError。
  locator: python/sglang/srt/arg_groups/overrides.py:997-1026
- id: v0522-dsa-selector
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
  - dsa-default
  - dsa-pool
  - dsa-pool-dtype
  note: SGLANG_DSA_INDEX_CACHE_TYPE 默认 int8。_dsa_index_cache_dtype_default 只对 _DEEPSEEK_FAMILY_ARCHS 且 is_deepseek_dsa 生效；env 已显式设置则不改；w8a8_int8 → int8，其余 → fp8。IndexerKPool 只接受 fp8（raw uint8 / real float8_e4m3fn）与 int8（raw int8 / real int8），其他值 NotImplementedError，并断言 buffer dtype 与配置一致。
  locator: python/sglang/srt/arg_groups/overrides.py:536-555
---
## 机制

0522 的 index cache 选择有两条路径，容易混用：

- **DSV4 主路径**：
  - `get_dsv4_index_cache_type()` 供池预算与索引读写使用：非 MACA 固定 `fp8`；MACA 读 `SGLANG_DSV4_INDEX_CACHE_TYPE`（`int8`/`fp8`/`bf16`/`fp4`，`bfloat16` 作为别名），存储 dtype 分别映射 int8、uint8、bfloat16、uint8。
  - `dsv4_index_cache_kind()` 是新枚举解析器，带 `functools.cache`，进程首次调用后固定：只有 `fp8` 映射 FP8、MACA+`int8` 映射 INT8，**其余值都落到 FP4**（因此非 MACA 的 int8、bf16 在此解析器下也会得到 FP4；与字符串解析器的语义并不完全一致，排查时要看调用点）。
  - 行宽由 `get_dsv4_indexer_bytes_per_token()` 计算：FP4 为 `head//2 + head//32`（head=128 时 68 B），bf16 为 `head*2`（256 B），int8/fp8 为 `head + head//128*4`（132 B）。索引池拒绝 `use_fp4_indexer=True` 与 bf16 storage 的组合。
- **DSA 索引池路径**：`IndexerKPool` 按 `SGLANG_DSA_INDEX_CACHE_TYPE` 只支持 `fp8`/`int8` 两套 raw/real dtype；`_dsa_index_cache_dtype_default` 对 DeepSeek 家族 DSA 模型按量化配置设置默认值（w8a8_int8 → int8，否则 fp8），显式设置 env 优先。

## 开关、默认值与约束

- `SGLANG_DSV4_INDEX_CACHE_TYPE` 默认 `int8`；`SGLANG_DSA_INDEX_CACHE_TYPE` 默认 `int8`（`environ.py:1721-1722`）。
- DSV4 默认推断：未显式设置时，int-quantized 且无 quantization_config → int8；fp8 checkpoint → deepseek_v41 为 fp4、deepseek_v4 为 fp8；其他 model_type 在 fp8 checkpoint 下抛 `NotImplementedError`。
- DSA 默认推断只在 `_DEEPSEEK_FAMILY_ARCHS` 且 `is_deepseek_dsa` 时运行。
- 两个 env 并存、各管一条路径；设置错变量不会起作用。
- 非 MACA 上 `get_dsv4_index_cache_type()` 返回 fp8，但 `dsv4_index_cache_kind()` 会把非 MACA 的 int8 解析成 FP4，两处不能互相替代。
- `dsv4_index_cache_kind()` 结果进程内缓存，运行期修改 env 需重启进程。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 C500/C550/C600U 实机验证索引精度与性能。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-index-cache`（`knowledge/metax/capabilities/cap-index-cache.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-quant`、`upstream-metax-memory`、`upstream-metax-attn`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-index-cache`（`knowledge/metax/capabilities/cap-index-cache.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`mixed`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [topic-maca-quant](../guides/quantization.md) (`inference/sglang/guides/quantization`)
- [cap-kv-geometry](cap-kv-geometry.md) (`inference/sglang/capabilities/cap-kv-geometry`)
- [cap-int8-kv](cap-int8-kv.md) (`inference/sglang/capabilities/cap-int8-kv`)

### 旧来源

- `upstream-metax-quant`
- `upstream-metax-memory`
- `upstream-metax-attn`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: mixed
verified_at: '2026-11-26'
commit_refs:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_pinned:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_corpus: []
```
