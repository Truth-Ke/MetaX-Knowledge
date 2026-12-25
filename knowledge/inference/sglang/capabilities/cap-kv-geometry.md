---
type: Capability
title: KV 与 index 字节几何（0522 公式）
description: 0522 的 KVLayout 与 kv_cache_bytes_per_token/kv_cache_page_bytes 计算主 KV 页宽：V4 FP8 584 B/token、INT8 608 B/token、BF16 1024 B/token；index 行宽 int8/fp8 132 B、bf16 256 B、fp4 68 B（head=128）。
tags:
- task.lookup
- topic.kv_cache
- topic.memory
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: layout-class
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L19-L45
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:19-45
  role: implementation
- key: layout-page
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L58-L77
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:58-77
  role: implementation
- key: layout-int8
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L95-L114
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:95-114
  role: implementation
- key: layout-bytes
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L163-L196
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:163-196
  role: implementation
- key: index-bytes
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L59-L65
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:59-65
  role: implementation
- key: pool-bytes
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L337-L380
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:337-380
  role: implementation
- key: pool-int8-layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L1398-L1414
  locator: python/sglang/srt/model_executor/pool_configurator.py:1398-1414
  role: constraint
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-kv-geometry.yaml
  locator: knowledge/metax/capabilities/cap-kv-geometry.yaml
  role: reference
aliases:
- cap-kv-geometry
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- --kv-cache-dtype
- SGLANG_DSV4_INDEX_CACHE_TYPE
constraints:
- V4：576 B data + 8 B scale = 584 B/token，页对齐 576 B
- INT8 主 KV 608 B/token > FP8 584 B/token；bf16 1024 B/token 且不按 576 对齐
- INT8/BF16 主 KV 只允许 V4 布局；非 V4 在公式或预算层抛 ValueError
- index 行宽：fp4=head//2+head//32（68 B@128）、bf16=head*2（256 B）、其余=head+head//128*4（132 B@128）
- FP4 indexer 与 bf16 storage 组合在池构造抛 ValueError
internal_implementation: KVLayout 枚举维护 data_bytes/scale_bytes/page_align；kv_cache_bytes_per_token 与 kv_cache_page_bytes 统一计算；池构造与预算分别断言。
model_support: DSV4/V4.1 主 KV 与 DSV4 index cache（head=128 示例）
hardware_support: 行宽公式与平台无关（MACA C500/C550/C600U 适用）（代码/配置路径，未实机验证）
performance: not measured
tests:
- test/registered/unit/mem_cache/test_dsv4_int8_layout.py
- test/registered/unit/model_executor/test_pool_configurator.py
source_paths:
- python/sglang/kernels/ops/attention/dsv4/kv_layout.py:19-45
- python/sglang/kernels/ops/attention/dsv4/kv_layout.py:58-77
- python/sglang/kernels/ops/attention/dsv4/kv_layout.py:95-114
- python/sglang/kernels/ops/attention/dsv4/kv_layout.py:163-196
- python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:59-65
- python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:337-380
claims:
- id: v0522-layout-table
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
  - layout-class
  - layout-bytes
  note: KVLayout 定义 data_bytes/scale_bytes/page_align：V4=576+8（page_align 576），V41=512+16（512），V41_FP4=256+32（256），UNIFORM_FP8=512+0（512）；bytes_per_token=data+scale。kv_cache_bytes_per_token 对 int8 只允许 V4（576+32=608），bf16 只允许 V4（HEAD_DIM*2=1024），其它非 V4 抛 ValueError。
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:19-196
- id: v0522-page-formula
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
  - layout-page
  - layout-bytes
  note: page_bytes(page_size)=ceil(page_size*bytes_per_token/page_align)*page_align；kv_cache_page_bytes 对 bf16 直接返回 page_size*1024 不对齐，其它 dtype 按 layout.page_align 向上对齐。
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:75-77
- id: v0522-pool-assert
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
  - pool-bytes
  - pool-int8-layout
  note: DeepSeekV4SingleKVPool 对 V4 断言 bytes_per_token == 448 + 64*2 + scale_bytes，并断言页字节按 576 向上取整；bf16 建池也断言 V4。pool_configurator 对 int8 非 V4 布局抛 ValueError("INT8 main KV requires V4 packed pages")。
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:355-380
- id: v0522-index-widths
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
  - index-bytes
  note: 指数缓存单 token 字节：use_fp4_indexer 为 head//2 + head//32；get_dsv4_index_cache_type()=="bf16" 为 head*2；其余为 head + head//128*4。head=128 时分别为 68/256/132 B。
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:59-65
---
## 机制

KV 与 index 字节几何由布局枚举和公式函数统一计算：

- **主 KV 布局**（`KVLayout`）：每 token 字节 = `data_bytes + scale_bytes`。V4 为 448 B FP8 NoPE + 64×2 B BF16 RoPE = 576 B data，加 8 B scale（7×ue8m0 + 1 B pad）= 584 B/token，页对齐单位 576 B。INT8 复用 V4 data，但 scale 为 32 B，得到 608 B/token；BF16 为 `HEAD_DIM*2 = 1024` B/token。V41、V41_FP4 与 TRT-LLM UNIFORM_FP8 也各有自己的 data/scale/对齐值（528/288/512 B 及 512/256/512 对齐）。
- **页对齐**：`KVLayout.page_bytes()` 按 `ceil(page_size * bytes_per_token / page_align) * page_align` 计算，bf16 例外（`kv_cache_page_bytes` 直接返回 `page_size * 1024`，不向 576 对齐）。小页时 FP8/INT8 的对齐 padding 会抬高每 token 折算值。
- **池侧断言**：`DeepSeekV4SingleKVPool.get_bytes_per_token()` 对 V4 断言 `448 + 64*2 + scale_bytes`；`create_buffer()` 进一步断言页字节等于按 576 向上取整的结果。bf16 建池要求 V4；预算侧对 `int8` + 非 V4 布局抛 `ValueError`。
- **index 行宽**：`get_dsv4_indexer_bytes_per_token(head_dim, use_fp4_indexer)`：FP4 为 `head//2 + head//32`（64 B payload + 4 B scale/32 值，head=128 → 68 B）；bf16 为 `head*2`（256 B）；其余（int8/fp8）为 `head + head//128*4`（head=128 → 132 B）。

## 开关、默认值与约束

- `--kv-cache-dtype` 默认 auto（V4 家族在 override 中解析为 fp8_e4m3）；int8/bf16 只允许 V4 布局，其他布局在公式或预算层抛 `ValueError`。
- `SGLANG_DSV4_INDEX_CACHE_TYPE` 默认 int8；index 行宽随所选格式变化；FP4 indexer 与 bf16 storage 组合会被池构造拒绝。
- **反例**：INT8 主 KV（608 B/token）比 FP8（584 B/token）更大，scale 区是 FP8 的 4 倍；小页对齐后折算值更高（如 page_size=2 时 2×608=1216 向上取整到 1728，折合 864 B/token）。
- 不能把每 token 字节直接当页级 `group_bytes`；HiCache/JIT 检查使用整页 item_bytes。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在设备上实测显存占用或吞吐。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-kv-geometry`（`knowledge/metax/capabilities/cap-kv-geometry.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-memory`、`upstream-metax-quant`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-kv-geometry`（`knowledge/metax/capabilities/cap-kv-geometry.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [cap-int8-kv](cap-int8-kv.md) (`inference/sglang/capabilities/cap-int8-kv`)
- [cap-index-cache](cap-index-cache.md) (`inference/sglang/capabilities/cap-index-cache`)
- [cap-swa-ring](cap-swa-ring.md) (`inference/sglang/capabilities/cap-swa-ring`)
- [pitfall-int8-kv-not-smaller](../runbooks/pitfall-int8-kv-not-smaller.md) (`inference/sglang/runbooks/pitfall-int8-kv-not-smaller`)

### 旧来源

- `upstream-metax-memory`
- `upstream-metax-quant`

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
