---
type: Runbook
title: Engram host table：v0522 shared memfd/PID namespace、per_rank 分片与 MACA 指针解析
description: v0522 Engram host table 启用后的启动/内存/指针故障排查：shared 需共享 PID namespace、per_rank 分配本 rank 行、cudaHostRegister/GetDevicePointer 与 huge page 提示。
tags:
- task.debugging
- topic.memory
- topic.deployment
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env-engram
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1652-L1661
  locator: python/sglang/srt/environ.py:1652-1661
  role: reference
- key: engram-ptr
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L620-L665
  locator: python/sglang/srt/layers/engram.py:620-665
  role: implementation
- key: engram-host
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L667-L737
  locator: python/sglang/srt/layers/engram.py:667-737
  role: implementation
- key: engram-load
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L739-L790
  locator: python/sglang/srt/layers/engram.py:739-790
  role: implementation
- key: engram-init
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L806-L871
  locator: python/sglang/srt/layers/engram.py:806-871
  role: implementation
- key: engram-fwd
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/engram.py#L873-L925
  locator: python/sglang/srt/layers/engram.py:873-925
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/pitfalls/pitfall-engram-shared-host-mem.yaml
  locator: knowledge/metax/pitfalls/pitfall-engram-shared-host-mem.yaml
  role: reference
aliases:
- pitfall-engram-shared-host-mem
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
symptoms:
- 开启 SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE=1 后启动失败（cannot open rank 0 memfd/PID namespace、cudaHostRegister/GetDevicePointer 错误），或 huge page warning 导致查找变慢；默认布局 shared。
steps:
- 确认 host table env 与 layout 实际值（默认关闭/shared）。
- 核对 TP ranks 是否共享 PID namespace，/proc/<pid>/fd 是否可见。
- 检索启动日志的 memfd、cudaHostRegister、GetDevicePointer、huge page 行；核对 LD_LIBRARY_PATH 含 /opt/maca/tools/cu-bridge/lib/。
- 对比 shared 与 per_rank 的主机内存/查找路径。
exit_criteria:
- v0522 engram.py:722-737 的 /proc memfd 打开成功或改用 per_rank。
- cudaHostRegister 与 cudaHostGetDevicePointer 无错误，或明确禁用 host table。
- engram.py:830-848 的 n（shared=num_embeddings，per_rank=rows）与日志内存一致。
rollback: TP ranks 不共享 PID namespace 时设 SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT=per_rank；否则修好 cu-bridge 库路径/锁定页配额；不需要 host table 时设 SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE=0。不要从旧分支记载推断 v0522 的内存行为。
claims:
- id: v0522-engram-host-layout
  kind: code
  section: 根因
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - env-engram
  - engram-host
  - engram-init
  note: SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE 默认 False；SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT 默认 shared。_HostTable：shared 由 rank0 memfd_create+ftruncate，broadcast(pid,fd) 后其他 rank open /proc/<pid>/fd/<fd>，失败抛 RuntimeError 提示 TP ranks must share a PID namespace；mmap MAP_SHARED；barrier 后 cudaHostRegister 整块内存。per_rank 用 MAP_PRIVATE|MAP_ANONYMOUS，并只分配 self.rows 行（shared 分配 num_embeddings 整表）；per_rank 还做 MADV_HUGEPAGE 与页缓存清理。两种布局都 cudaHostRegister。
  locator: python/sglang/srt/layers/engram.py:667-737
- id: v0522-engram-ptr-fwd
  kind: code
  section: 根因
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - engram-ptr
  - engram-fwd
  - engram-load
  - engram-init
  note: '_registered_device_ptr 在 MACA 走 cudaHostGetDevicePointer；失败提示 likely cause: MACA cu-bridge runtime not found，fix: export LD_LIBRARY_PATH=/opt/maca/tools/cu-bridge/lib/:$LD_LIBRARY_PATH。shared 布局 forward 直接对整表 engram_gather（无 lookup all-reduce）；per_rank 只查本 rank 拥有行并做 TP all-reduce。shared 下 finish_load 为 collective；host table 有主机内存不释放（进程生命周期）。'
  locator: python/sglang/srt/layers/engram.py:793-925
- id: v0522-engram-check
  kind: code
  section: 验证
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - env-engram
  - engram-host
  - engram-ptr
  - engram-init
  - engram-fwd
  note: v0522 核验点：environ.py:1654/1661 默认关闭与 shared；engram.py:722-737 共享 memfd/PID namespace；engram.py:684-720 MAP_SHARED/MAP_PRIVATE、cudaHostRegister、device_ptr；engram.py:832 shared n=num_embeddings vs per_rank n=self.rows；engram.py:880-906 shared engram_gather vs per_rank all-reduce。旧 Wiki 的 cr1 历史记载未在本地 5e6ce8f9 核验，仅作迁移溯源。
  locator: python/sglang/srt/layers/engram.py:830-871
---
## 症状

v0522 下启用 Engram host table（`SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE=1`，默认 False）并保持默认 `shared` 布局时，可能出现：

- 启动失败：`engram host table: cannot open rank 0's memfd through /proc; the TP ranks must share a PID namespace`（TP ranks 不在同一 PID namespace/容器隔离）。
- `cudaHostRegister(...) failed` 或 `cudaHostGetDevicePointer failed`，并提示 MACA cu-bridge runtime 未找到。
- 日志警告 huge page 不可用（`transparent_hugepage/shmem_enabled` 或 `enabled` 非预期），查找性能可能明显下降。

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

- **布局与内存量**：`SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT` 默认 `shared`（`environ.py:1661`）。`EngramEmbedding._init_host_table`（`engram.py:830-848`）在 shared 下 `n=num_embeddings`（整表），per_rank 下 `n=self.rows`（本 TP rank 的行）。
- **shared 依赖共享 PID namespace**：`_HostTable.__init__` 的 `_open_shared_fd`（`:722-737`）由 group rank0 `memfd_create` + `ftruncate`，广播 `(pid, fd)`，其他 rank `os.open(f"/proc/{pid}/fd/{owner_fd}", O_RDWR)`；不同 PID namespace 下 `/proc/<pid>` 不可见，直接 RuntimeError。
- **注册与指针**：shared 用 `mmap MAP_SHARED`、per_rank 用 `MAP_PRIVATE|MAP_ANONYMOUS`；两者都调用 `cudaHostRegister`（`:717-720`）。MACA 上 `_registered_device_ptr` 调 `cudaHostGetDevicePointer`，失败提示导出 `LD_LIBRARY_PATH=/opt/maca/tools/cu-bridge/lib/`（`:620-664`）。
- **查找路径**：shared forward 直接整表 `engram_gather`，不做 lookup all-reduce（`:880-892`）；per_rank forward `_lookup/_owned_rows` 只查本 rank 分片并 `tensor_model_parallel_all_reduce`（`:908-925`）。
- **大页提示**：`_HostTable` 在映射后 `madvise(MADV_HUGEPAGE)`；shared 受 `shmem_enabled` 影响，per_rank 受 `enabled` 影响。不可用时只 warning，但查找可能变慢。

## 诊断步骤

1. 确认 `SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE` 与 `SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT` 实际值（默认关闭/`shared`）。
2. 检查 TP ranks 是否共享 PID namespace：对比各 rank 容器/进程的 `/proc/self/ns/pid` 或能否访问 rank0 `/proc/<pid>/fd`。
3. 在启动日志搜 `cannot open rank 0's memfd`、`cudaHostRegister`、`cudaHostGetDevicePointer`、`huge page` 相关行；检查 `LD_LIBRARY_PATH` 是否包含 `/opt/maca/tools/cu-bridge/lib/`。
4. 对比 shared 与 per_rank 的实际主机内存/RSS：shared 是多进程映射同一 memfd（整表共享），per_rank 每 rank 只分配自己的 rows 分片。
5. 若需进一步确认 host table 是否启用，可临时设 `SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE=0` 对比启动/内存表现。

## 修复

- TP ranks 不共享 PID namespace（多容器/多节点）：使用 `SGLANG_DSV41_ENGRAM_HOST_TABLE_LAYOUT=per_rank`，每 rank 私有匿名映射本 rank 分片并 all-reduce；或让所有 TP ranks 共享同一 PID namespace 后再用 shared。
- MACA 指针解析失败：按报错提示设置 `LD_LIBRARY_PATH=/opt/maca/tools/cu-bridge/lib/:$LD_LIBRARY_PATH`，并确认 MACA 运行库可见。
- cudaHostRegister 失败：核对内存限额/锁定页配额与 buffer 大小。
- 不启用 host table 时保持 `SGLANG_ENABLE_DSV41_ENGRAM_HOST_TABLE=0`（默认），使用设备分片。

## 验证

- v0522 源码核对：`environ.py:1654,1661` 默认关闭/shared；`engram.py:722-737` memfd/PID namespace；`engram.py:684-720` mmap/HostRegister/device_ptr；`engram.py:830-848` shared 整表 vs per_rank rows；`engram.py:880-906` 查找路径。
- 修复后启动不再出现 memfd/PID namespace 或 cu-bridge RuntimeError；若仍打印 huge page warning，确认是否接受性能风险。

## 影响版本

- v0522（`dab23465`）

## 限制

- 未在 GPU 实测 host table 内存/查找性能；未复现错误。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`pitfall-engram-shared-host-mem`（`knowledge/metax/pitfalls/pitfall-engram-shared-host-mem.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Runbook`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`pitfall-engram-shared-host-mem`（`knowledge/metax/pitfalls/pitfall-engram-shared-host-mem.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`pitfall`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [topic-maca-moe](../guides/maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [topic-maca-deploy-checklist](../guides/deploy-checklist.md) (`inference/sglang/guides/deploy-checklist`)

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
