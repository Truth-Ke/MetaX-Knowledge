---
type: Guide
title: MACA KV cache 几何与显存池（v0522）
description: v0522 主 KV 字节几何（584/608/1024 B/token）、index 行宽（132/256/68 B@128）、SWA/compress ring 与 PD 对齐、Engram host table 的 mmap/注册布局、HiSparse 与 HiCache 守卫。
tags:
- task.lookup
- topic.kv_cache
- topic.memory
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L19-L196
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:19-196
  role: implementation
- key: pool-bytes
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L337-L380
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:337-380
  role: implementation
- key: index
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L59-L65
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:59-65
  role: implementation
- key: ring
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L56-L178
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:56-178
  role: implementation
- key: engram
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L667-L742
  locator: python/sglang/srt/layers/engram.py:667-742
  role: implementation
- key: engram2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L830-L930
  locator: python/sglang/srt/layers/engram.py:830-930
  role: implementation
- key: v4-defaults
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/model_overrides/deepseek_v4.py#L51-L61
  locator: python/sglang/srt/arg_groups/model_overrides/deepseek_v4.py:51-61
  role: reference
- key: env-kv
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1641-L1661
  locator: python/sglang/srt/environ.py:1641-1661
  role: reference
- key: env-index
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1721-L1722
  locator: python/sglang/srt/environ.py:1721-1722
  role: reference
- key: hisparse
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/hisparse_hook.py#L87-L132
  locator: python/sglang/srt/arg_groups/hisparse_hook.py:87-132
  role: constraint
- key: hicache
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool_host.py#L348-L360
  locator: python/sglang/srt/mem_cache/memory_pool_host.py:348-360
  role: constraint
- key: pool-cfg
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L1190-L1215
  locator: python/sglang/srt/model_executor/pool_configurator.py:1190-1215
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/kv-memory.md
  locator: knowledge/metax/topics/kv-memory.md
  role: reference
aliases:
- topic-maca-kv-memory
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
scope:
  knowledge: mixed
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
claims:
- id: v0522-main-kv-geometry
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
  - layout
  - pool-bytes
  note: V4 layout：448 B FP8 NoPE + 64×2 B BF16 RoPE = 576 B data + 8 B scale = 584 B/token，page_align 576；INT8 为 576+32=608 B/token；BF16 为 1024 B/token 且不按 576 对齐。INT8/BF16 主 KV 只允许 V4；页字节对非 bf16 按 page_align 向上取整。池构造断言 448+64*2+scale_bytes 与页对齐。
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:163-196
- id: v0522-index-ring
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
  - index
  - ring
  note: index 行宽：FP4 head//2+head//32，bf16 head*2，其余 head+head//128*4（head=128→68/256/132 B）。SWA ring=sliding_window+max(local(spec?draft_tokens-1:0), peer(declared-1), 0)；compress ring ratio4 非投机 8/投机 16，ratio128 非 online 128/256、online c128 1；_effective_num_draft_tokens 取 max(local, peer)。
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:56-178
- id: v0522-engram-layout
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
  - engram
  - engram2
  - env-kv
  note: Engram host table 默认关闭，layout 默认 shared；shared 用跨 TP 共享 memfd（要求共享 PID namespace）并分配整表 n=num_embeddings，per_rank 匿名映射只分配 rows；两者 cudaHostRegister，MACA 经 cudaHostGetDevicePointer 解析设备地址；shared 走整表 engram_gather，per_rank 走行范围查找 + TP all-reduce。
  locator: python/sglang/srt/layers/engram.py:667-930
- id: v0522-page-size-hisparse
  kind: code
  section: 开关与默认值
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - v4-defaults
  - hisparse
  - env-kv
  - env-index
  note: DeepSeek-V4 override 默认把 page_size 设为 256（NPU 为 128）；SGLANG_DSV4_KV_LAYOUT 默认 "v4"，SGLANG_DSV4_UNIFIED_KV_FP8 默认 False，SGLANG_DSV4_INDEX_CACHE_TYPE/SGLANG_DSA_INDEX_CACHE_TYPE 默认 int8。HiSparse 启用需模型限 DSA/V4/MiniMax M3、--disable-radix-cache、线性投机 topk=1 禁 adaptive、V4 page-size 256、DSPARK static、C4 行宽 584/1024。
  locator: python/sglang/srt/arg_groups/model_overrides/deepseek_v4.py:51-61
- id: v0522-hicache-guard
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
  - hicache
  note: MACA + 非默认 HostTensorAllocator + page-first 时，池构造用 can_use_page_unified_load_back_jit_kernel(group_bytes=item_bytes) 校验，不满足则 RuntimeError；默认 HostTensorAllocator 不进入该强制检查。
  locator: python/sglang/srt/mem_cache/memory_pool_host.py:348-360
---
## 机制

显存预算主要由主 KV 字节、页对齐、index cache 行宽与 SWA/compress ring 额外槽位决定：

### 主 KV 几何（V4 layout）

- `KVLayout.V4`：`data_bytes=576`（448 FP8 NoPE + 64×2 BF16 RoPE）+ `scale_bytes=8`（7×ue8m0 + 1 pad）= **584 B/token**；`page_align=576`。
- INT8 复用 V4 data，`int8_scale_bytes=32` → **608 B/token**；BF16 为 `HEAD_DIM*2=1024 B/token`，bf16 页不向 576 对齐。
- `page_bytes(page_size)` 对 FP8/INT8 为 `ceil(page_size*bytes_per_token/576)*576`；`kv_cache_page_bytes()` 对 bf16 直接返回 `page_size*1024`。
- V41/V41_FP4/UNIFORM_FP8 布局也有各自 data/scale/align（512+16/256+32/512+0；512/256/512）。
- 池侧 `DeepSeekV4SingleKVPool.create_buffer()` 断言 V4 的字节公式与页对齐；bf16 建池要求 V4；预算侧 int8 + 非 V4 抛 `ValueError`。

### index cache 行宽

- `get_dsv4_index_bytes_per_token(head_dim, use_fp4)`：FP4 `head//2+head//32`；bf16 `head*2`；其余 `head+head//128*4`。
- head=128 时：FP4 68 B、bf16 256 B、int8/fp8 132 B。`use_fp4_indexer` 与 bf16 storage 同时出现会在池构造抛 `ValueError`。

### SWA / compress ring 与 PD 对齐

- `get_swa_ring_size = sliding_window + max(local, peer, 0)`；投机 local 取 `speculative_num_draft_tokens-1`，peer 取 `declared-1`（`SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` 默认 5）。
- `get_compress_state_ring_size`：ratio4 非投机 8、投机 16；ratio128 非 online 非投机 128、投机 256；online c128（`SGLANG_OPT_USE_ONLINE_COMPRESS` 且非 HIP）固定 1。`_effective_num_draft_tokens()` 取 `max(local, declared)`。
- 两端 ring 不一致时 decode 会拒绝会话并报 `swa item length mismatch`；非投机 PD 需显式把 peer env 设 0。

### Engram host table

- `SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE` 默认 False，`SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT` 默认 `shared`。
- v0522 所有平台都走 mmap + cudaHostRegister；shared 用 rank0 创建的 memfd 并通过 `/proc/<pid>/fd` 其它 rank 打开（要求共享 PID namespace），分配 n=num_embeddings；per_rank 用匿名映射只分配 rows，并做大页 madvise/collapse。
- MACA 上注册后设备指针通过 `cudaHostGetDevicePointer` 解析；查询时 shared 走整表 `engram_gather`，per_rank 做行范围查找并 TP all-reduce。

### HiSparse 与 HiCache

- `--enable-hisparse` 默认 False；模型限 DSA/V4/MiniMax M3，必须 `--disable-radix-cache`，投机限线性 topk=1 且禁 adaptive；V4 投机要求 `--page-size 256`；DSPARK 要求 `SGLANG_RAGGED_VERIFY_MODE=static`；C4 行宽只接受 584/1024 B。
- DeepSeek-V4 默认 `page_size=256`（NPU 128）。MACA 非默认 HostTensorAllocator + page-first 要求 `group_bytes` 满足 JIT load-back（16B 对齐），否则池构造 `RuntimeError`；默认 HostTensorAllocator 不进入该检查。

## 开关与默认值

| 开关 | 默认 | 位置（v0522） |
|---|---|---|
| `--kv-cache-dtype` | auto（V4→fp8_e4m3，NPU→bfloat16） | `overrides.py:970-994` |
| `SGLANG_DSV4_KV_LAYOUT` | `v4` | `environ.py:1641` |
| `SGLANG_DSV4_UNIFIED_KV_FP8` | False | `environ.py:1650` |
| `SGLANG_DSV4_INDEX_CACHE_TYPE` | `int8` | `environ.py:1721` |
| `SGLANG_DSA_INDEX_CACHE_TYPE` | `int8` | `environ.py:1722` |
| `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` | 5 | `environ.py:733` |
| `SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE` | False | `environ.py:1654` |
| `SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT` | `shared` | `environ.py:1661` |
| `--enable-hisparse` | False | `fields/memory.py:225` |
| `SGLANG_OPT_USE_ONLINE_COMPRESS` | False | `environ.py:1676` |

## 限制与坑

- INT8 主 KV 608 B/token 比 FP8 584 B 更大；小页按 576 对齐后折算更高（page_size=2 → 1728/2=864 B/token）。
- BF16 页不按 576 对齐，按 fp8 页数估算 bf16 池会低估。
- FP4 indexer 只给 68 B/slot（head=128）；bf16 index 256 B；不要混用 index 与主 KV 字节口径。
- Engram shared 依赖共享 PID namespace，跨容器/独立 PID namespace 会打开 memfd 失败；默认 shared 也可能因未开 huge page 退化（代码 warning）。
- HiSparse 与 `--disable-radix-cache` 绑定；V4 投机 page-size 固定 256。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。
- 未在 MACA 实机验证显存占用/性能。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 迁移溯源

- 旧 Wiki 卡：`kv-memory`（`knowledge/metax/topics/kv-memory.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-memory`、`upstream-metax-pd`、`src-metax-docs`、`doc-main-guide`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-maca-kv-memory`（`knowledge/metax/topics/kv-memory.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-overview](overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-attention](attention.md) (`inference/sglang/guides/attention`)
- [topic-maca-quant](quantization.md) (`inference/sglang/guides/quantization`)
- [topic-maca-moe](maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [cap-kv-geometry](../capabilities/cap-kv-geometry.md) (`inference/sglang/capabilities/cap-kv-geometry`)
- [cap-int8-kv](../capabilities/cap-int8-kv.md) (`inference/sglang/capabilities/cap-int8-kv`)

### 旧来源

- `upstream-metax-memory`
- `upstream-metax-pd`
- `src-metax-docs`
- `doc-main-guide`

### 旧 Wiki 结构化字段

```yaml
scope:
  knowledge: mixed
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
confidence: verified
evidence_level: source_verified
verified_at: '2026-11-26'
```
