---
type: Capability
title: MACA HiCache 主机内存 IO（0522）
description: 0522 HiCache 通过 SGLANG_HICACHE_USE_PIN_MEMORY 在 torch pinned 与 host-register 分配间选择；MACA 注册主机内存的设备指针经 get_device_accessible_ptr（缺失时回退 JIT host_pointer）；MACA + 非默认 allocator + page-first 强制 16B 对齐的 JIT load-back。
tags:
- task.lookup
- topic.kv_cache
- topic.memory
- topic.hardware
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env-pin
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L821
  locator: python/sglang/srt/environ.py:821
  role: reference
- key: field-hicache
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/memory.py#L98
  locator: python/sglang/srt/arg_groups/fields/memory.py:98
  role: reference
- key: alloc-host
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/pool_host/common.py#L331-L366
  locator: python/sglang/srt/mem_cache/pool_host/common.py:331-366
  role: implementation
- key: alloc-ptr
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/pool_host/common.py#L370-L438
  locator: python/sglang/srt/mem_cache/pool_host/common.py:370-438
  role: implementation
- key: host-pointer
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/memory/host_pointer.py#L20-L25
  locator: python/sglang/kernels/ops/memory/host_pointer.py:20-25
  role: implementation
- key: poolhost-jit
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool_host.py#L348-L360
  locator: python/sglang/srt/mem_cache/memory_pool_host.py:348-360
  role: constraint
- key: poolhost-state
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool_host.py#L920-L930
  locator: python/sglang/srt/mem_cache/memory_pool_host.py:920-930
  role: constraint
- key: hicache-pred
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/hicache.py#L531-L545
  locator: python/sglang/kernels/ops/kvcache/hicache.py:531-545
  role: constraint
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-hicache-maca.yaml
  locator: knowledge/metax/capabilities/cap-hicache-maca.yaml
  role: reference
aliases:
- cap-hicache-maca
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: internal_only
public_api:
- --enable-hierarchical-cache
- SGLANG_HICACHE_USE_PIN_MEMORY
constraints:
- --enable-hierarchical-cache 默认 False；SGLANG_HICACHE_USE_PIN_MEMORY 默认 False
- MACA 注册主机内存不能直接用 host VA 当 device VA；指针表走 get_device_accessible_ptr，缺失时 MACA 回退 JIT host_pointer
- MACA + 非默认 HostTensorAllocator + page-first 要求 group_bytes 为 16 的倍数，否则池构造 RuntimeError
- 默认 HostTensorAllocator 不进入该强制 JIT 检查
- 注册内存分块记录区间；销毁按记录区间 unregister
internal_implementation: ALLOC_MEMORY_FUNCS 默认工厂按 SGLANG_HICACHE_USE_PIN_MEMORY 选择 pinned 或 host_register；make_kernel_ptr_table 在注册内存 + cuda 设备上解析可访问指针；MACA page-first 非默认 allocator 强制 JIT load-back。
model_support: 所有使用 HiCache host pool 的模型（DSV4/DSA/通用 MLA/MHA）
hardware_support: MACA C500/C550/C600U；其它平台按各自 UVA/HIP 规则（代码/配置路径，未实机验证）
performance: not measured
tests:
- test/registered/hicache/test_hicache_variants.py
source_paths:
- python/sglang/srt/environ.py:821
- python/sglang/srt/mem_cache/pool_host/common.py:331-438
- python/sglang/srt/mem_cache/memory_pool_host.py:348-360
- python/sglang/srt/mem_cache/memory_pool_host.py:920-930
- python/sglang/kernels/ops/kvcache/hicache.py:531-545
claims:
- id: v0522-alloc-select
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
  - alloc-host
  - alloc-ptr
  - env-pin
  note: 0522 用 ALLOC_MEMORY_FUNCS 的默认工厂按 SGLANG_HICACHE_USE_PIN_MEMORY 选择 alloc_with_pin_memory（True）或 alloc_with_host_register（False，默认）；npu/musa/xpu 固定 pin_memory。host_register 走 allocator.allocate 后按需 cudaHostRegister，pin_memory 走 torch.empty(pin_memory=True)。
  locator: python/sglang/srt/mem_cache/pool_host/common.py:331-438
- id: v0522-device-ptr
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
  - alloc-ptr
  - host-pointer
  note: make_kernel_ptr_table 只在 host_memory_registered 且 device.type=="cuda" 时解析设备可访问指针：优先 sgl_kernel.kvcacheio.get_device_accessible_ptr；缺失且 is_maca() 时回退 JIT host_pointer.get_device_accessible_ptr；HIP 缺失直接 ImportError，其它平台警告并退回 raw host 地址。
  locator: python/sglang/srt/mem_cache/pool_host/common.py:370-428
- id: v0522-pagefirst-jit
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
  - poolhost-jit
  - poolhost-state
  - hicache-pred
  note: MACA + page-first + allocator 类型不是 HostTensorAllocator 时，host 与 state 池构造都要求 can_use_page_unified_load_back_jit_kernel(group_bytes=item_bytes/state_page_bytes) 成功，否则 RuntimeError；谓词对 group_bytes<=0 或 %16!=0 只打 warning 并返回 False，也捕获 JIT 加载异常。默认 HostTensorAllocator 不进入该强制检查。
  locator: python/sglang/srt/mem_cache/memory_pool_host.py:348-360
- id: v0522-enable-flag
  kind: declaration
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - field-hicache
  - env-pin
  note: --enable-hierarchical-cache 默认 False；SGLANG_HICACHE_USE_PIN_MEMORY 默认 False（默认走 host-register 分配）。
  locator: python/sglang/srt/arg_groups/fields/memory.py:98
---
## 机制

0522 的 HiCache 主机内存分配与 MACA 地址翻译由三段逻辑组成：

1. **分配器选择**：`ALLOC_MEMORY_FUNCS` 的默认工厂在 `SGLANG_HICACHE_USE_PIN_MEMORY=True` 时返回 `alloc_with_pin_memory`，否则返回 `alloc_with_host_register`（默认 False）；`npu`/`musa`/`xpu` 固定走 `alloc_with_pin_memory`。`alloc_with_host_register` 调 `allocator.allocate` 后按 `pin_memory` 执行 `_cuda_host_register`（按 `SGLANG_HICACHE_HOST_REGISTER_CHUNK_GB` 与粒度分块并记录注册区间）。
2. **MACA 设备可访问地址**：`make_kernel_ptr_table()` 仅在 `host_memory_registered` 且目标 device 类型为 `cuda` 时解析地址。先尝试 `sgl_kernel.kvcacheio.get_device_accessible_ptr`；在 MACA 上若缺失则回退到 JIT 模块 `kernels/ops/memory/host_pointer.py` 的 `get_device_accessible_ptr`；HIP 缺 op 会要求重建 sglang-kernel，其余平台只告警并使用 raw host 地址。
3. **page-first JIT load-back 守卫**：`is_maca() and type(self.allocator) is not HostTensorAllocator` 时，host 池与 state 池分别校验 `item_bytes` / `state_page_bytes` 能否满足 JIT load-back；谓词对 `group_bytes <= 0` 或 `% 16 != 0` 打 `Unsupported ...` warning 并返回 False，JIT 加载异常也返回 False，随后池构造抛 `RuntimeError("MACA V4 page-first pools require the JIT load-back kernel.")`。默认 `HostTensorAllocator` 不进入这段检查，仍可走原 wheel reader。

## 开关、默认值与约束

- `--enable-hierarchical-cache` 默认 False（`fields/memory.py:98`）。
- `SGLANG_HICACHE_USE_PIN_MEMORY` 默认 False；选择 host-register 还是 torch pinned 是全局进程决策，运行期改 env 不改变已选工厂。
- MACA 上注册主机内存的 host VA 不等于 device VA；只有走设备指针表（且 host memory registered）时才调用 `get_device_accessible_ptr`。
- MACA + 非默认 HostTensorAllocator + page-first 时，`group_bytes % 16 != 0` 会在池构造升级为启动期 `RuntimeError`；默认 allocator 不 raise。
- 注册分块区间记录在 buffer 属性上，销毁时只 unregister 本进程注册的区间；外部 pinned buffer 不应被误 unregister。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 C500/C550/C600U 实机执行；主机内存与带宽收益未测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-hicache-maca`（`knowledge/metax/capabilities/cap-hicache-maca.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-pd`、`upstream-metax-memory`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-hicache-maca`（`knowledge/metax/capabilities/cap-hicache-maca.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`internal_only`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-pd-hicache](../guides/pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [cap-mooncake-ssd](cap-mooncake-ssd.md) (`inference/sglang/capabilities/cap-mooncake-ssd`)
- [pitfall-hicache-group-bytes](../runbooks/pitfall-hicache-group-bytes.md) (`inference/sglang/runbooks/pitfall-hicache-group-bytes`)

### 旧来源

- `upstream-metax-pd`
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
