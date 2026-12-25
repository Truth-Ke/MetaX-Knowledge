---
type: Runbook
title: HiCache page-first：MACA 非默认 allocator 的 group_bytes % 16 守卫
description: MACA + 非默认 HostTensorAllocator + page-first 时 group_bytes 不满足 16 字节对齐导致池构造 RuntimeError 的根因、计算与修复。
tags:
- task.debugging
- topic.kv_cache
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: host-pool
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/memory_pool_host.py#L348-L360
  locator: python/sglang/srt/mem_cache/memory_pool_host.py:348-360
  role: constraint
- key: hicache-kernel
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/hicache.py#L531-L545
  locator: python/sglang/kernels/ops/kvcache/hicache.py:531-545
  role: implementation
- key: kv-layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L189-L196
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:189-196
  role: implementation
- key: kv-layout2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L29-L77
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:29-77
  role: reference
- key: fields-memory
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/memory.py#L132-L144
  locator: python/sglang/srt/arg_groups/fields/memory.py:132-144
  role: reference
- key: env-hicache
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L821
  locator: python/sglang/srt/environ.py:821
  role: reference
- key: alloc
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/pool_host/common.py#L431-L438
  locator: python/sglang/srt/mem_cache/pool_host/common.py:431-438
  role: implementation
- key: alloc2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/pool_host/common.py#L24
  locator: python/sglang/srt/mem_cache/pool_host/common.py:24
  role: reference
- key: alloc3
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/pool_host/common.py#L320-L327
  locator: python/sglang/srt/mem_cache/pool_host/common.py:320-327
  role: implementation
- key: model-override
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/model_overrides/deepseek_v4.py#L43-L64
  locator: python/sglang/srt/arg_groups/model_overrides/deepseek_v4.py:43-64
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/pitfalls/pitfall-hicache-group-bytes.yaml
  locator: knowledge/metax/pitfalls/pitfall-hicache-group-bytes.yaml
  role: reference
aliases:
- pitfall-hicache-group-bytes
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
symptoms:
- 'MACA 非默认 HostTensorAllocator + page-first 启动出现 Unsupported group_bytes warning，随后 RuntimeError: MACA V4 page-first pools require the JIT load-back kernel。'
steps:
- 日志检索 Unsupported group_bytes 与 RuntimeError 是否成对。
- 确认 allocator 是否为默认 HostTensorAllocator（默认不触发）及 layout 是否 page_first。
- 用 kv_cache_page_bytes(layout,dtype,page_size) 计算整页 item_bytes 并检查 %16；不要用每 token 字节代替。
- 按实际 DSV4 page_size=256（NPU 128）与 dtype 核算。
exit_criteria:
- 整页 group_bytes(item_bytes) % 16 == 0，或改用默认 HostTensorAllocator/兼容 layout。
- 启动不再出现 warning+RuntimeError，page-first JIT load-back 被选中。
- v0522 memory_pool_host.py:351-360 与 hicache.py:531-539 分支核对通过。
rollback: 对齐 group_bytes（调整 page_size/dtype/layout）或换默认 HostTensorAllocator/非 page-first 布局；自定义 allocator 走 get_device_accessible_ptr 与 host-register 标记。不要只删 warning/raise。
claims:
- id: v0522-group-bytes-gate
  kind: code
  section: 根因
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - host-pool
  - hicache-kernel
  - kv-layout
  - fields-memory
  - env-hicache
  - alloc
  note: memory_pool_host.py:351-360：is_maca() 且 type(allocator) 不是 HostTensorAllocator 时，强制 _use_page_first_load_jit = can_use_page_unified_load_back_jit_kernel(group_bytes=self.item_bytes)，False 则 RuntimeError("MACA V4 page-first pools require the JIT load-back kernel.")。hicache.py:531-539 对 group_bytes<=0 或 %16!=0 打 warning "Unsupported group_bytes = ..." 并返回 False。--hicache-mem-layout 默认 page_first；SGLANG_HICACHE_USE_PIN_MEMORY 默认 False（ALLOC_MEMORY_FUNCS 默认 alloc_with_host_register；npu/musa/xpu 固定 pinned）；默认 allocator 是 HostTensorAllocator，不走强制 JIT 分支。kv_cache_page_bytes 对非 bf16 按 page_align 向上取整（V4 align=576）。
  locator: python/sglang/srt/mem_cache/memory_pool_host.py:348-360
- id: v0522-group-bytes-check
  kind: code
  section: 验证
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - kv-layout
  - kv-layout2
  - model-override
  - alloc2
  - alloc3
  note: DSV4 model override 因平台设 page_size=256（NPU 128）；V4 fp8 584 B/token、int8 608 B/token、bf16 1024 B/token；kv_cache_page_bytes 计算页宽并按 576 对齐（V4）。自定义 allocator 需走 host-register 路径；PyTorch 自有 pinned buffer 通过 _sglang_cuda_host_registered_ranges=[] 标记（common.py:24,320-327）。
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:189-196
---
## 症状

MACA + 非默认 HostTensorAllocator + `--hicache-mem-layout page_first` 时，若 `group_bytes`（= `item_bytes`，整页字节）不是 16 的倍数，启动日志先出现 `warning ... Unsupported group_bytes = ... for page-unified JIT load-back`，随后池构造抛：

`RuntimeError: MACA V4 page-first pools require the JIT load-back kernel.`

默认 HostTensorAllocator 不走这条强制 JIT 分支，因此默认配置一般不触发。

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

- `host-pool`（`python/sglang/srt/mem_cache/memory_pool_host.py:351-360`）：条件为 `is_maca() and type(self.allocator) is not HostTensorAllocator`，调用 `can_use_page_unified_load_back_jit_kernel(group_bytes=self.item_bytes)`；返回 False 就 raise `RuntimeError("MACA V4 page-first pools require the JIT load-back kernel.")`。
- `hicache.py:531-539`：`group_bytes <= 0 or group_bytes % 16 != 0` 时只打 warning 并返回 False；真正 raise 在池构造。
- `group_bytes` 取 `self.item_bytes`（整页 item 字节，不是每 token 字节）。对 DSV4：`model_overrides/deepseek_v4.py:51-61` 强制 `page_size=256`（NPU 128）；`kv_layout.py:29-77` 给 V4 行宽 FP8 584 B、INT8 608 B、BF16 1024 B，`kv_cache_page_bytes`（`:189-196`）按 `page_align=576` 向上取整。
- 默认 `HostTensorAllocator` 不触发强制检查；自定义 allocator（如共享内存/shm/特定后端 allocator）才触发。
- 默认 `--hicache-mem-layout` 为 `page_first`（`fields/memory.py:132-144`）；`SGLANG_HICACHE_USE_PIN_MEMORY` 默认 False，默认走 `alloc_with_host_register`（`environ.py:821`、`pool_host/common.py:431-438`）。

## 诊断步骤

1. 启动日志搜 `Unsupported group_bytes` 与 `MACA V4 page-first pools require the JIT load-back kernel` 是否成对出现。
2. 确认实际 layout 是否 `page_first`（`--hicache-mem-layout`，默认 page_first）及平台是否走 HiCache device kernels。
3. 确认 allocator 类型：默认 HostTensorAllocator 不走该分支；显式自定义 allocator 才检查。打印/查看实际 `item_bytes`。
4. 按实际 dtype、layout、page_size 计算整页字节：`kv_cache_page_bytes(layout, dtype, page_size)`（非 bf16 向上对齐到 576），确认 `%16==0`；不要拿每 token 字节（584/608/1024）直接当 `group_bytes`。
5. 计算示例（DSV4 page_size=256）：FP8 256×584=149504 → 向上对齐 576 得 149760（585 B/token 等效）；INT8 256×608=155648 → 156096（609.75 B/token）；BF16 256×1024=262144（1024 B/token），均为 16 的倍数。小页/自定义页要单独核算。

## 修复

- 让整页 `item_bytes`（group_bytes）满足 16 字节对齐：调整 page_size/dtype/layout，使 `kv_cache_page_bytes(...) % 16 == 0`。
- 或改用默认 `HostTensorAllocator`（不进入强制 JIT 分支），或把 `--hicache-mem-layout` 改为不走 page-first JIT 的兼容布局。
- 自定义 allocator + host-register 路径还需保证指针解析走 `get_device_accessible_ptr`（MACA 缺 op 时 JIT 回退）；PyTorch 自有 pinned buffer 用 `_sglang_cuda_host_registered_ranges=[]` 标记，避免误 unregister（`pool_host/common.py:24,320-327,369-438`）。
- 不要只调高日志级别或删 warning；池构造仍会 raise。

## 验证

- 修正后启动不再出现 `Unsupported group_bytes` warning 与 pool RuntimeError；日志确认 page-first JIT load-back 被选中（或走默认 allocator 分支）。
- 源码核对：`memory_pool_host.py:351-360`、`hicache.py:531-539`、`kv_layout.py:29-77,189-196`、`fields/memory.py:132-144`、`environ.py:821`。

## 影响版本

- v0522（`dab23465`）

## 限制

- 未在 GPU 上复现该 RuntimeError；默认 DSV4 256 页当前计算值为 16 对齐。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`pitfall-hicache-group-bytes`（`knowledge/metax/pitfalls/pitfall-hicache-group-bytes.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Runbook`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`pitfall-hicache-group-bytes`（`knowledge/metax/pitfalls/pitfall-hicache-group-bytes.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`pitfall`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-pd-hicache](../guides/pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [cap-hicache-maca](../capabilities/cap-hicache-maca.md) (`inference/sglang/capabilities/cap-hicache-maca`)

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
