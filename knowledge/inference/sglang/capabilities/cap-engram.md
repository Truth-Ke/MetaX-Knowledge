---
type: Capability
title: Engram host table（0522 布局、注册与地址翻译）
description: 0522 在 SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE=1 时用 mmap 建 Engram host table：shared 为跨 TP 共享 memfd（要求共享 PID namespace），per_rank 为匿名映射；两者 cudaHostRegister，MACA 经 cudaHostGetDevicePointer 取设备地址。
tags:
- task.lookup
- topic.memory
- topic.runtime
- topic.precision
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1654-L1661
  locator: python/sglang/srt/environ.py:1654-1661
  role: constraint
- key: hosttable-ptr
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L634-L665
  locator: python/sglang/srt/layers/engram.py:634-665
  role: implementation
- key: hosttable-init
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L667-L720
  locator: python/sglang/srt/layers/engram.py:667-720
  role: implementation
- key: hosttable-fd
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L722-L742
  locator: python/sglang/srt/layers/engram.py:722-742
  role: implementation
- key: engram-init
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L830-L871
  locator: python/sglang/srt/layers/engram.py:830-871
  role: implementation
- key: engram-forward
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L873-L930
  locator: python/sglang/srt/layers/engram.py:873-930
  role: implementation
- key: engram-rotation
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L1052-L1076
  locator: python/sglang/srt/layers/engram.py:1052-1076
  role: constraint
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-engram.yaml
  locator: knowledge/metax/capabilities/cap-engram.yaml
  role: reference
aliases:
- cap-engram
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE
- SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT
constraints:
- SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE 默认 False；layout 默认 shared
- shared 布局经 memfd 共享，要求所有 TP rank 共享 PID namespace
- per_rank 布局为每 rank 匿名映射，只持有本 rank 行分片并走 TP all-reduce
- MACA 上注册主机内存的设备指针经 cudaHostGetDevicePointer 解析；缺少 cu-bridge 运行库会失败
- 配置 online_rotation 时必须 inverse=true 且 offline_fusions.engram_value=true
internal_implementation: host table 走 mmap + cudaHostRegister：shared 用 memfd 并由 /proc/<pid>/fd 跨 rank 打开，per_rank 用匿名映射；查表时 shared 一次 engram_gather，per_rank 按 row range 查找后 TP all-reduce。
model_support: DeepSeek-V4.1（deepseek_v41）Engram 表；W8A8 int8 量化配置可走 int8 表路径
hardware_support: MACA（需 cu-bridge 提供 cudaHostGetDevicePointer）；其它 CUDA/HIP 平台按各自 host 指针规则（代码/配置路径，未实机验证）
performance: not measured
tests: []
source_paths:
- python/sglang/srt/environ.py:1654-1661
- python/sglang/srt/layers/engram.py:634-742
- python/sglang/srt/layers/engram.py:830-930
- python/sglang/srt/layers/engram.py:1052-1076
claims:
- id: v0522-host-table-mechanism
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
  - hosttable-ptr
  - hosttable-init
  - hosttable-fd
  note: 0522 的 Engram host table 用 mmap 建表：shared 布局由 TP 组 rank0 创建 memfd 并广播 fd，其他 rank 经 /proc/<pid>/fd 打开（要求共享 PID namespace）；per_rank 用匿名私有映射。两者都在映射后调用 cudaHostRegister；MACA 上 device_ptr 经 cudaHostGetDevicePointer 取得。
  locator: python/sglang/srt/layers/engram.py:667-742
- id: v0522-layout-size-lookup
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
  - engram-init
  - engram-forward
  note: shared 的分配长度 n 为整表 num_embeddings，per_rank 为每 rank 的 rows；加载时每 rank 只写自己的 row_range。查表时 shared 走整表 engram_gather，无行范围/all-reduce；per_rank 走 _lookup/_owned_rows + TP all-reduce（或 DP sharded 路径）。
  locator: python/sglang/srt/layers/engram.py:830-930
- id: v0522-rotation-config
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
  - engram-rotation
  note: Engram 配置含 online_rotation 时，要求 inverse=true 且 online_rotation.offline_fusions.engram_value=true，否则构造期 ValueError；满足后 W8A8 int8 checkpoint 可选择 int8 表路径。
  locator: python/sglang/srt/layers/engram.py:1052-1076
- id: v0522-env-defaults
  kind: declaration
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - env
  note: SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE 默认 False；SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT 默认 shared，只接受 shared/per_rank（非法值在 _HostTable 构造时抛 ValueError）。
  locator: python/sglang/srt/environ.py:1654-1661
---
## 机制

0522 的 Engram host table 把 FP8/INT8 权重与 scale 放在主机内存，再以设备指针查表：

- **shared 布局**：组内 rank 0 用 `memfd_create` + `ftruncate` 创建共享对象并广播 fd，其余 rank 通过 `/proc/<pid>/fd/<fd>` 打开；因此 TP rank 必须共享 PID namespace，否则构造时报错。整表大小按 `num_embeddings` 分配，所有 rank 共同映射同一对象，查表调用整表 `engram_gather`，不做 TP all-reduce。
- **per_rank 布局**：每 rank 建立 `MAP_PRIVATE | MAP_ANONYMOUS` 映射，只装 `self.rows` 分片，并为 Linux huge page 做 `madvise`/`MADV_COLLAPSE`；查表只读本 rank 行段，再通过 TP all-reduce 合并（DP attention 下另有 DP sharded lookup）。
- **注册与地址**：两种布局都执行 `cudaHostRegister`；MACA 上注册后的 host 地址不能直接当设备地址使用，`_registered_device_ptr()` 调 `cudaHostGetDevicePointer`（缺少 cu-bridge 运行库会失败并提示设置 `LD_LIBRARY_PATH=/opt/maca/tools/cu-bridge/lib/`）；CUDA/HIP 各自按自身 UVA/映射规则返回指针。
- **online rotation**：配置了 `online_rotation` 的 Engram 模块要求 `inverse=true` 且 `offline_fusions.engram_value=true`，否则构造阶段直接 `ValueError`；`use_int8` 仅当量化配置名为 `w8a8_int8` 时为真。

## 开关、默认值与约束

- `SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE`：默认 `False`；只影响 host table 路径，不开启时表在设备显存。
- `SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT`：默认 `shared`；非法值在 `_HostTable.__init__` 抛 `ValueError`。
- shared 布局依赖 TP 组共享 PID namespace；per_rank 布局没有该限制，但每 rank 各自注册匿名内存。
- 表映射与 pin 注册在整个进程生命周期保留（不释放）；实际主机内存与 pinned 配额需按部署实测。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 C500/C550/C600U 实机执行；主机内存占用与性能未测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-engram`（`knowledge/metax/capabilities/cap-engram.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-memory`、`upstream-metax-quant`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-engram`（`knowledge/metax/capabilities/cap-engram.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [topic-maca-quant](../guides/quantization.md) (`inference/sglang/guides/quantization`)
- [cap-pd-peer-draft](cap-pd-peer-draft.md) (`inference/sglang/capabilities/cap-pd-peer-draft`)
- [pitfall-engram-shared-host-mem](../runbooks/pitfall-engram-shared-host-mem.md) (`inference/sglang/runbooks/pitfall-engram-shared-host-mem`)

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
