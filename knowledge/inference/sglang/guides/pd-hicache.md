---
type: Guide
title: PD 分离与 HiCache：ring、MACA 主机内存、Mooncake 与 Engram（v0522）
description: v0522 的 PD ring 对齐、HiCache 主机内存分配与设备地址解析、Mooncake SSD 目录隔离与 room TTL、语法缓存 LRU、Engram host table 布局。
tags:
- task.lookup
- topic.kv_cache
- topic.deployment
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: ring
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L56-L178
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:56-178
  role: implementation
- key: alloc
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/pool_host/common.py#L331-L438
  locator: python/sglang/srt/mem_cache/pool_host/common.py:331-438
  role: implementation
- key: host-pointer
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/memory/host_pointer.py#L20-L25
  locator: python/sglang/kernels/ops/memory/host_pointer.py:20-25
  role: implementation
- key: poolhost
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool_host.py#L348-L360
  locator: python/sglang/srt/mem_cache/memory_pool_host.py:348-360
  role: constraint
- key: hicache-kernel
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/hicache.py#L531-L545
  locator: python/sglang/kernels/ops/kvcache/hicache.py:531-545
  role: constraint
- key: mooncake-store
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/storage/mooncake_store/mooncake_store.py#L508-L527
  locator: python/sglang/srt/mem_cache/storage/mooncake_store/mooncake_store.py:508-527
  role: implementation
- key: mooncake-conn
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/mooncake/conn.py#L2898-L2945
  locator: python/sglang/srt/disaggregation/mooncake/conn.py:2898-2945
  role: implementation
- key: mooncake-reject
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/mooncake/conn.py#L3024-L3036
  locator: python/sglang/srt/disaggregation/mooncake/conn.py:3024-3036
  role: implementation
- key: env-disagg
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L712-L733
  locator: python/sglang/srt/environ.py:712-733
  role: reference
- key: grammar
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/base_grammar_backend.py#L206-L226
  locator: python/sglang/srt/constrained/base_grammar_backend.py:206-226
  role: implementation
- key: grammar2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/base_grammar_backend.py#L299-L324
  locator: python/sglang/srt/constrained/base_grammar_backend.py:299-324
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
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/pd-hicache.md
  locator: knowledge/metax/topics/pd-hicache.md
  role: reference
aliases:
- topic-maca-pd-hicache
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
- id: v0522-pd-ring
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
  - ring
  note: PD 两端必须同形：_effective_num_draft_tokens=max(local, declared peer)；compress ring ratio4 8/16、ratio128 128/256、online c128 1；SWA ring=sliding_window+max(local(spec?draft_tokens-1:0), declared-1, 0)。SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS 默认 5，非投机 PD 应显式设 0。
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:56-178
- id: v0522-hicache-host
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
  - alloc
  - host-pointer
  - poolhost
  - hicache-kernel
  note: HiCache 分配由 ALLOC_MEMORY_FUNCS 默认工厂按 SGLANG_HICACHE_USE_PIN_MEMORY 选择 pinned 或 host_register（默认 False 走 host_register）；注册内存的设备地址通过 get_device_accessible_ptr 解析，MACA 缺 op 时回退 JIT host_pointer.py。MACA + 非默认 HostTensorAllocator + page-first 要求 group_bytes 16 对齐的 JIT load-back，否则池构造 RuntimeError；默认 HostTensorAllocator 不触发。
  locator: python/sglang/srt/mem_cache/pool_host/common.py:331-438
- id: v0522-mooncake-ssd-ttl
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
  - mooncake-store
  - mooncake-conn
  - mooncake-reject
  - env-disagg
  note: MooncakeStore 在 ssd_offload_path 非空且 storage_config 非 None 时追加 rank_{dp}_{tp}_{pp}_{attn_cp} 子目录；注释说明共享目录会因 O_CREAT|O_TRUNC 与重启扫描静默截断 bucket。PD Mooncake 连接层的 ROOM_TTL/ORPHAN_ROOM_TTL/MAX_PENDING_ROOMS 用裸 os.environ 读取（默认 60/600/4096）；room 同时入短/长 TTL 堆，sweep 仅清 Failed/无状态房间，超 4096 在建 room 拒绝新房间并 warning；bootstrap timeout 默认 300s（environ.py:712）。
  locator: python/sglang/srt/disaggregation/mooncake/conn.py:2898-3036
- id: v0522-grammar-engram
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
  - grammar
  - grammar2
  - engram
  - engram2
  note: 语法缓存默认上限 64，OrderedDict LRU，<=0 关闭上限；SGLANG_GRAMMAR_CACHE_MAX_ENTRIES 为裸 os.environ 读取。Engram host table 默认关闭；shared 用跨 TP 共享 memfd（要求共享 PID namespace）分配整表，per_rank 匿名映射只分配 rows；两者 cudaHostRegister 后 MACA 经 cudaHostGetDevicePointer 取设备指针；shared 走整表 engram_gather，per_rank 行走范围查找 + TP all-reduce。
  locator: python/sglang/srt/layers/engram.py:667-930
---
## 机制

1. **PD 两端 ring 必须同形**：`_effective_num_draft_tokens()` 取 `max(local speculative_num_draft_tokens, declared peer)`；compress ring ratio 4 非投机 8/投机 16，ratio 128 非 online 128/256、online c128 1；SWA ring = `sliding_window + max(local(spec?draft_tokens-1:0), declared-1, 0)`。`SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` 默认 5，非投机 PD 必须显式设 0；否则 decode 端报 `swa item length mismatch`。
2. **MACA HiCache 主机内存**：v0522 用 `SGLANG_HICACHE_USE_PIN_MEMORY` 在 `alloc_with_pin_memory` 与 `alloc_with_host_register` 间选择（默认 False→host_register；npu/musa/xpu 固定 pinned）。`make_kernel_ptr_table()` 对注册的 cuda 主机内存调用 `get_device_accessible_ptr`：优先 `sgl_kernel.kvcacheio`，MACA 缺失时回退 JIT `kernels/ops/memory/host_pointer.py`。MACA + 非默认 HostTensorAllocator + page-first 要求 `group_bytes` 满足 16B 对齐的 JIT load-back，否则 host/state 池构造抛 `RuntimeError`；默认 HostTensorAllocator 不进入该强制检查。
3. **Mooncake SSD 目录隔离**：`ssd_offload_path` 非空时，若 `storage_config` 非 None 则拼 `rank_{dp}_{tp}_{pp}_{attn_cp}` 并 makedirs；注释说明共享目录会让 bucket id/重启扫描/O_CREAT|O_TRUNC 造成静默截断。目录名不含节点号，跨节点共享需外层隔离。
4. **Mooncake room TTL**：`SGLANG_DISAGGREGATION_ROOM_TTL`（默认 60）、`SGLANG_DISAGGREGATION_ORPHAN_ROOM_TTL`（默认 600）、`SGLANG_DISAGGREGATION_MAX_PENDING_ROOMS`（默认 4096）均为裸 `os.environ`；`record_room_active` 同时压入两种 TTL 项；sweep 只清 Failed/无状态房间；超过 4096 在建 room 拒绝新房间并 warning，decode 端等 `SGLANG_DISAGGREGATION_BOOTSTRAP_TIMEOUT`（默认 300s）。
5. **语法缓存 LRU**：`BaseGrammarBackend.DEFAULT_CACHE_MAX_ENTRIES=64`，`SGLANG_GRAMMAR_CACHE_MAX_ENTRIES` 裸 os.environ 读取，<=0 无界；`get_cached_or_future_value` 命中 move_to_end，`set_cache` 超限 popitem(last=False)。
6. **Engram host table（v0522）**：默认关闭；shared 用 rank0 memfd 经 `/proc/<pid>/fd` 共享（要求 TP 共享 PID namespace），分配整表 num_embeddings；per_rank 匿名私有映射只分配 rows；两者 cudaHostRegister，MACA 经 cudaHostGetDevicePointer 取设备指针；shared 走整表 engram_gather，per_rank 行范围查找 + TP all-reduce。

## 开关与默认值

| 开关 | 默认 | 位置（v0522） |
|---|---|---|
| `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` | 5 | `environ.py:733` |
| `SGLANG_HICACHE_USE_PIN_MEMORY` | False | `environ.py:821` |
| `--hicache-mem-layout` | `page_first` | `fields/memory.py:144` |
| `MOONCAKE_ENABLE_SSD_OFFLOAD` | False | `environ.py:859` |
| `MOONCAKE_OFFLOAD_FILE_STORAGE_PATH` | None | `environ.py:860` |
| `SGLANG_DISAGGREGATION_ROOM_TTL` | 60（裸 env） | `mooncake/conn.py:2903` |
| `SGLANG_DISAGGREGATION_ORPHAN_ROOM_TTL` | 600（裸 env） | `:2906` |
| `SGLANG_DISAGGREGATION_MAX_PENDING_ROOMS` | 4096（裸 env） | `:2909` |
| `SGLANG_DISAGGREGATION_BOOTSTRAP_TIMEOUT` | 300 | `environ.py:712` |
| `SGLANG_DISAGGREGATION_FORCE_QUERY_PREFILL_DP_RANK` | False | `environ.py:724` |
| `SGLANG_GRAMMAR_CACHE_MAX_ENTRIES` | 64（裸 env） | `base_grammar_backend.py:211-221` |
| `SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE` | False | `environ.py:1654` |
| `SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT` | `shared` | `environ.py:1661` |

## 限制与坑

- PD peer 默认 5 既不等于 gamma=5 的 6，也不等于 gamma=7 的 8；非投机 PD 需显式 0。
- MACA page-first + 非默认 HostTensorAllocator：`group_bytes % 16 != 0` 先 warning（`hicache.py:531-539`）再由池构造 RuntimeError；默认 allocator 不 raise。
- Mooncake 共享 SSD 目录是静默数据损坏；`storage_config` 为空时不会自动拼 rank 子目录。
- short TTL 只清 Failed/无状态 room；ORPHAN_ROOM_TTL 600s 外还需注意单次传输超时风险；TTL 环境变量未登记 environ.py，不能用 `envs.*.override`。
- Engram shared 布局要求共享 PID namespace；跨 PID namespace 会打开 memfd 失败。
- 未在 MACA 实机运行；主机内存/落盘性能未测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 迁移溯源

- 旧 Wiki 卡：`pd-hicache`（`knowledge/metax/topics/pd-hicache.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-pd`、`upstream-metax-memory`、`upstream-metax-dspark`、`upstream-metax-server`、`src-metax-docs`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-maca-pd-hicache`（`knowledge/metax/topics/pd-hicache.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-overview](overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-spec](speculative.md) (`inference/sglang/guides/speculative`)
- [topic-maca-serving](serving.md) (`inference/sglang/guides/serving`)
- [pitfall-hicache-group-bytes](../runbooks/pitfall-hicache-group-bytes.md) (`inference/sglang/runbooks/pitfall-hicache-group-bytes`)
- [pitfall-mooncake-shared-dir](../runbooks/pitfall-mooncake-shared-dir.md) (`inference/sglang/runbooks/pitfall-mooncake-shared-dir`)
- [pitfall-pd-swa-mismatch](../runbooks/pitfall-pd-swa-mismatch.md) (`inference/sglang/runbooks/pitfall-pd-swa-mismatch`)
- [cap-pd-peer-draft](../capabilities/cap-pd-peer-draft.md) (`inference/sglang/capabilities/cap-pd-peer-draft`)
- [cap-hicache-maca](../capabilities/cap-hicache-maca.md) (`inference/sglang/capabilities/cap-hicache-maca`)
- [cap-mooncake-ssd](../capabilities/cap-mooncake-ssd.md) (`inference/sglang/capabilities/cap-mooncake-ssd`)

### 旧来源

- `upstream-metax-pd`
- `upstream-metax-memory`
- `upstream-metax-dspark`
- `upstream-metax-server`
- `src-metax-docs`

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
