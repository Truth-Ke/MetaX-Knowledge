---
type: Recipe
title: HiCache + Mooncake SSD 落盘推荐配置（v0522 约束）
description: v0522 的 HiCache 主机内存分配、Mooncake SSD 目录隔离与 room TTL、bootstrap timeout、page-first JIT 对齐与 Engram 布局约束。
tags:
- task.lookup
- topic.kv_cache
- topic.deployment
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: fields-memory
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/memory.py#L98-L164
  locator: python/sglang/srt/arg_groups/fields/memory.py:98-164
  role: reference
- key: env-hicache
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L821
  locator: python/sglang/srt/environ.py:821
  role: reference
- key: alloc
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/pool_host/common.py#L24
  locator: python/sglang/srt/mem_cache/pool_host/common.py:24
  role: reference
- key: alloc2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/pool_host/common.py#L320-L327
  locator: python/sglang/srt/mem_cache/pool_host/common.py:320-327
  role: implementation
- key: alloc3
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/pool_host/common.py#L369-L438
  locator: python/sglang/srt/mem_cache/pool_host/common.py:369-438
  role: implementation
- key: host-pool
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
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/mooncake/conn.py#L2898-L2915
  locator: python/sglang/srt/disaggregation/mooncake/conn.py:2898-2915
  role: implementation
- key: mooncake-conn2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/mooncake/conn.py#L3024-L3036
  locator: python/sglang/srt/disaggregation/mooncake/conn.py:3024-3036
  role: constraint
- key: env-mooncake
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L859-L860
  locator: python/sglang/srt/environ.py:859-860
  role: reference
- key: env-disagg
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L712
  locator: python/sglang/srt/environ.py:712
  role: reference
- key: kv-layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L189-L196
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:189-196
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/recipes/recipe-hicache-mooncake.yaml
  locator: knowledge/metax/recipes/recipe-hicache-mooncake.yaml
  role: reference
aliases:
- recipe-hicache-mooncake
platforms:
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
scope:
  engine: sglang-maca
  branch: v0522
  model: 与模型无关（示例为 DSV4.1）
  hardware:
  - c550
  - c600u
support_status: unknown
constraints:
- 多 rank 共享同一 SSD 叶子目录会静默数据损坏（bucket id 进程内生成、重启扫描、O_CREAT|O_TRUNC）；v0522 只在 ssd_offload_path 非空且 storage_config 非 None 时自动追加 rank_{dp}_{tp}_{pp}_{attn_cp}。
- ROOM_TTL=60、ORPHAN_ROOM_TTL=600、MAX_PENDING_ROOMS=4096 为裸 os.environ，未登记 environ.py，无法 runtime override；超 4096 在建 room 拒绝新 room 并 warning，decode 端等 bootstrap timeout（默认 300s）才失败。
- MACA 注册主机内存 host VA 不等于 device VA：需经 get_device_accessible_ptr（优先 sgl_kernel.kvcacheio，MACA 缺 op 时 JIT host_pointer.py 回退）；PyTorch pinned buffer 通过 _sglang_cuda_host_registered_ranges=[] 标记避免误 unregister。
- MACA + 非默认 HostTensorAllocator + page-first 要求 group_bytes(item_bytes) % 16 == 0，否则池构造 RuntimeError；默认 HostTensorAllocator 不触发该限制。
- PD decode host 预留不足时会 retract 后接收页失败（prefill 成功、decode KV 写不下）；具体数值依赖负载，未实测。
- HiCache 默认关闭、page_first 为默认布局、host memory fraction 默认 0.8 受 cgroup/10GiB reserve 限制；本配方未实机验证。
claims:
- id: v0522-hicache-config
  kind: code
  section: 配置
  scope:
    platforms:
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - fields-memory
  - env-hicache
  - alloc
  - alloc2
  - alloc3
  - host-pool
  - hicache-kernel
  - kv-layout
  note: --enable-hierarchical-cache 默认 False；--hicache-mem-layout 默认 page_first；--hicache-storage-backend 可选 mooncake/file/...；--hicache-size 覆盖 --hicache-ratio；host memory mode 默认 cache；--hicache-ratio 未设时 cache 模式默认2.0、buffer_only 1.2、backup-only retract 0.2；hicache_host_memory_fraction 默认0.8（受 cgroup 限制，10GiB 预留）；write policy 默认 write_through；io backend 默认 kernel。SGLANG_HICACHE_USE_PIN_MEMORY 默认 False，ALLOC_MEMORY_FUNCS 按该 env 选择 pin_memory 或 host_register（npu/musa/xpu 固定 pinned）；注册内存经 get_device_accessible_ptr（MACA 缺 op 时 JIT host_pointer.py）取设备指针；PyTorch pin_memory 路径给 buffer 打 _sglang_cuda_host_registered_ranges=[] 标记，避免误 unregister。MACA 非默认 HostTensorAllocator + page-first 要求 group_bytes(item_bytes) 16 字节对齐，否则池构造 RuntimeError；kv_cache_page_bytes 对非 bf16 按 page_align 向上取整。
  locator: python/sglang/srt/arg_groups/fields/memory.py:98-164
- id: v0522-mooncake-ssd-ttl
  kind: code
  section: 配置
  scope:
    platforms:
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - mooncake-store
  - mooncake-conn
  - mooncake-conn2
  - env-mooncake
  - env-disagg
  note: MOONCAKE_ENABLE_SSD_OFFLOAD 默认 False；MOONCAKE_OFFLOAD_FILE_STORAGE_PATH 默认 None；ssd_offload_path 非空且 storage_config 非 None 时追加 rank_{dp}_{tp}_{pp}_{attn_cp} 子目录并 makedirs（注释警告共享目录会因 bucket id 进程生成、重启扫描和 O_CREAT|O_TRUNC 静默截断其他 rank bucket）。ROOM_TTL 默认60、ORPHAN_ROOM_TTL 默认600、MAX_PENDING_ROOMS 默认4096 均为裸 os.environ；短 TTL 只清 Failed/无状态房间，长 TTL 兜底僵尸房间；transfer_infos 超4096拒绝新 room并 warning；SGLANG_DISAGGREGATION_BOOTSTRAP_TIMEOUT 默认300。
  locator: python/sglang/srt/disaggregation/mooncake/conn.py:2898-2915
- id: v0522-hicache-limits
  kind: code
  section: 限制
  scope:
    platforms:
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - mooncake-store
  - mooncake-conn2
  - env-mooncake
  - env-disagg
  - host-pool
  - hicache-kernel
  - alloc3
  note: 限制：共享 SSD 叶子目录会静默损坏；short TTL 只清 Failed/无状态 room，ORPHAN_ROOM_TTL 600s 外仍需关注单次传输超时；超 4096 在建 room 拒绝新 room，decode 端等 bootstrap timeout 300s 才失败；TTL/上限是裸 env 无法 runtime override；MACA 主机注册内存 host VA 不等于 device VA，需 get_device_accessible_ptr（缺失 op 时 JIT 回退）；自定义 allocator 的 group_bytes 不满足 16 对齐时启动 RuntimeError；未实测，support_status unknown。
  locator: python/sglang/srt/mem_cache/memory_pool_host.py:348-360
---
## 工作负载

前缀复用与 KV 多级缓存：host KV 作为二级缓存（HiCache），Mooncake 作为存储后端与 SSD L3 落盘；PD decode 端还需为一次 retract + 一个接收页预留 host 空间。**本页未在实机验证**。

## 拓扑

- `layout`：单机多 rank 或多机 PD 均可；所有 rank 可共享同一 SSD 挂载根目录，但每个 rank 的最终叶子目录必须互不相同。
- `storage`：Mooncake 分布式存储；SSD 根目录由 `MOONCAKE_OFFLOAD_FILE_STORAGE_PATH` 指定；v0522 在 `ssd_offload_path` 非空且 `storage_config` 非 None 时自动追加 `rank_{dp}_{tp}_{pp}_{attn_cp}`。

## 配置

| key | value | note（v0522） |
|---|---|---|
| `--enable-hierarchical-cache` | `True` | 默认 False（`fields/memory.py:98`）。 |
| `--hicache-storage-backend` | `mooncake` | 内置选项之一（`fields/memory.py:145-164`）。 |
| `--hicache-mem-layout` | `page_first` | 默认值（`fields/memory.py:132-144`）；MACA 非默认 HostTensorAllocator + page-first 需 16B 对齐的 JIT load-back。 |
| `--hicache-size` / `--hicache-ratio` | 按 host 容量设置 | `--hicache-size` 覆盖 ratio；ratio 未设时 cache 模式 2.0、buffer_only 1.2、backup-only retract 0.2；`--hicache-host-memory-fraction` 默认 0.8（受 cgroup 与 10GiB reserve 限制，`fields/memory.py:99-117`）。 |
| `--hicache-write-policy` | `write_through`（默认） | 可选 write_back/write_through/write_through_selective（`fields/memory.py:118-124`）。 |
| `SGLANG_HICACHE_USE_PIN_MEMORY` | `False`（默认） | False 走 `alloc_with_host_register`；True 走 PyTorch pin_memory；npu/musa/xpu 固定 pinned（`environ.py:821`、`pool_host/common.py:431-438`）。 |
| `MOONCAKE_ENABLE_SSD_OFFLOAD` | `1` | 默认 False（`environ.py:859`）。 |
| `MOONCAKE_OFFLOAD_FILE_STORAGE_PATH` | `/data/mooncake_ssd` | 默认 None（`environ.py:860`）；v0522 自动追加 `rank_{dp}_{tp}_{pp}_{attn_cp}`（当 storage_config 非 None），不同 rank 的最终叶子目录必须互不相同。 |
| `SGLANG_DISAGGREGATION_ROOM_TTL` | `60` | 短 TTL，只清 Failed/无状态房间；裸 `os.environ`（`mooncake/conn.py:2902-2903`）。 |
| `SGLANG_DISAGGREGATION_ORPHAN_ROOM_TTL` | `600` | 长 TTL，兜底长期滞留 Bootstrapping/WaitingForInput 的僵尸 room；裸 `os.environ`（`:2905-2906`）。 |
| `SGLANG_DISAGGREGATION_MAX_PENDING_ROOMS` | `4096` | 在建 room 上限；超限拒绝新 room 并 warning，decode 端仍需等 bootstrap timeout（`:2908-2909`、`:3026-3033`）。 |
| `SGLANG_DISAGGREGATION_BOOTSTRAP_TIMEOUT` | `300` | decode 端等待 bootstrap 的默认超时（`environ.py:712`）。 |
| item 对齐检查 | `group_bytes(item_bytes) % 16 == 0` | MACA 且 allocator 非 HostTensorAllocator + page-first 时 `memory_pool_host.py:351-360` 检查；不对齐先 warning 后池构造 RuntimeError（`hicache.py:531-539`）。默认 HostTensorAllocator 不触发该 RuntimeError。 |

## 基线

未实测基线：没有同配置的命中率、落盘带宽、TTFT/TPOT 实测；本页只记录 v0522 配置约束与失效模式。

## 结果

未实测；仅为配置记录。`support_status: unknown`。

## 限制

- 多 rank 共享同一 SSD 叶子目录会静默数据损坏：bucket id 每进程生成、重启后从同一目录扫描恢复、bucket 文件以 `O_CREAT|O_TRUNC` 打开，同名文件会截断其他 rank 的 bucket（`mooncake_store.py:511-526` 注释）。依赖自动 rank 子目录时注意 `storage_config` 不能为 None。
- 短 `ROOM_TTL=60` 只清 Failed/无状态房间；活跃/僵尸房间靠 `ORPHAN_ROOM_TTL=600` 兜底，单次传输超过 600s 有被中途清理风险；`request_status` 条目与 room 生命周期需结合监控。
- 超过 `MAX_PENDING_ROOMS=4096` 在建 room 会拒绝新 room 并 warning，decode 端仍要等 `SGLANG_DISAGGREGATION_BOOTSTRAP_TIMEOUT=300` 才失败；room TTL/上限为裸 `os.environ`，未登记 environ.py，无法用 runtime override，排障时直接看进程环境。
- v0522 MACA 注册主机内存的 host VA 不等于 device VA：`get_device_accessible_ptr` 优先用 `sgl_kernel.kvcacheio`，缺失时仅在 MACA 回退 JIT `host_pointer.py`；自定义 allocator 必须走该指针解析；PyTorch 自有 pinned buffer 通过 `_sglang_cuda_host_registered_ranges=[]` 标记避免误 unregister（`pool_host/common.py:24,320-327,369-438`）。
- Master/worker 的 item 字节若不能满足 16 字节对齐，页级 JIT load-back 会在池构造期 RuntimeError；默认 HostTensorAllocator 不触发此检查，但自定义 allocator/layout 需先核对 `group_bytes` 与 `kv_cache_page_bytes`（非 bf16 按 `page_align` 向上取整，`kv_layout.py:189-196`）。
- PD decode 的 host 预留不足时会发生 retract 后再接收页失败（prefill 成功、decode KV 写不下）；旧 Wiki 建议 `--hicache-size` 覆盖一次 retract + 一个接收页，但该数值口径未从源码或实测证实。
- 未在 MACA 实机验证；命中率、落盘带宽、延迟未测。
- `platforms` 沿用历史范围 c550/c600u（仅表示历史范围），C550/C600U 均无主机验证。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。

## 备注

- 日志监控：`Rejecting bootstrap room ...` warning、Mooncake 客户端连接/落盘错误、room 数量随时间增长。
- 主机侧监控：每 rank host KV 与 pinned 内存用量；若同时启用 Engram host table，注意 v0522 shared 布局为跨 TP 整表共享（需共享 PID namespace）、per_rank 为每 rank 仅本 rank 行；默认关闭。
- 启动自检：确认实际 `--hicache-mem-layout`、allocator 类型与 `item_bytes`；非默认 allocator + page-first 时若不是 16 的倍数，启动期直接 RuntimeError，而非运行中退化。
- 相关排障：[pitfall-mooncake-shared-dir.md](../runbooks/pitfall-mooncake-shared-dir.md)、[pitfall-hicache-group-bytes.md](../runbooks/pitfall-hicache-group-bytes.md)。


## 迁移溯源

- 旧 Wiki `scope`（迁移前）：`branch=cr1`、`model=与模型无关（示例为 DSV4.1）`、`hardware=['c550', 'c600u']`、`engine=sglang-maca`；本卡 `scope.branch` 已更新为 `v0522`，旧 cr1 分支记录未在本地 `5e6ce8f9` 核验。
- 旧 Wiki 卡：`recipe-hicache-mooncake`（`knowledge/metax/recipes/recipe-hicache-mooncake.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-pd`、`upstream-metax-memory`、`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Recipe`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`recipe-hicache-mooncake`（`knowledge/metax/recipes/recipe-hicache-mooncake.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`recipe`
- 旧字段 `status`：`recommended`
- 旧字段 `knowledge_scope`：`mixed`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [recipe-dsv4-w4a8-tp8-pd](recipe-dsv4-w4a8-tp8-pd.md) (`inference/sglang/recipes/recipe-dsv4-w4a8-tp8-pd`)
- [recipe-dspark-pd](recipe-dspark-pd.md) (`inference/sglang/recipes/recipe-dspark-pd`)
- [topic-maca-pd-hicache](../guides/pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)

### 旧来源

- `upstream-metax-pd`
- `upstream-metax-memory`
- `doc-main-guide`
- `src-metax-docs`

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
