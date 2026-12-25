---
type: Capability
title: Mooncake SSD 每 rank 私有子目录（0522）
description: MooncakeStore 在 ssd_offload_path 下按 storage_config 追加 rank_{dp}_{tp}_{pp}_{attn_cp} 子目录并创建；storage_config 为空时不追加。共享目录会因 O_CREAT|O_TRUNC 与重启扫描导致静默 bucket 截断。
tags:
- task.lookup
- topic.deployment
- topic.memory
- topic.debugging
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: store-path
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/storage/mooncake_store/mooncake_store.py#L508-L527
  locator: python/sglang/srt/mem_cache/storage/mooncake_store/mooncake_store.py:508-527
  role: implementation
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L859-L860
  locator: python/sglang/srt/environ.py:859-860
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-mooncake-ssd.yaml
  locator: knowledge/metax/capabilities/cap-mooncake-ssd.yaml
  role: reference
aliases:
- cap-mooncake-ssd
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- MOONCAKE_ENABLE_SSD_OFFLOAD
- MOONCAKE_OFFLOAD_FILE_STORAGE_PATH
constraints:
- 每 rank 需要独立叶子目录；共享目录会静默截断 bucket
- 只有 storage_config 非 None 时才自动追加 rank 子目录
- 目录名不含节点号，跨节点需外层按节点隔离
- MOONCAKE_ENABLE_SSD_OFFLOAD 默认 False；MOONCAKE_OFFLOAD_FILE_STORAGE_PATH 默认 None
internal_implementation: MooncakeStore 在 ssd_offload_path 非空时按 storage_config 拼 rank 子目录并 makedirs；setup_kwargs 传入 enable_ssd_offload 与 ssd_offload_path。
model_support: PD/HiCache 的 Mooncake SSD offload，模型无关
hardware_support: MACA C500/C550/C600U（未实机验证）
performance: not measured
tests:
- test/registered/unit/mem_cache/test_mooncake_ssd_offload_path.py
source_paths:
- python/sglang/srt/mem_cache/storage/mooncake_store/mooncake_store.py:508-527
- python/sglang/srt/environ.py:859-860
claims:
- id: v0522-rank-subdir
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
  - store-path
  note: MooncakeStore 的 ssd_offload_path 非空时：仅当 storage_config 非 None，才在根目录后追加 rank_{dp_rank}_{tp_rank}_{pp_rank}_{attn_cp_rank} 子目录并 os.makedirs(exist_ok=True)。注释说明共享目录会静默损坏：bucket id 每进程生成、重启从同一目录扫描恢复、bucket 文件以 O_CREAT|O_TRUNC 打开，重名会截断他 rank 的 bucket。
  locator: python/sglang/srt/mem_cache/storage/mooncake_store/mooncake_store.py:508-527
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
  note: MOONCAKE_ENABLE_SSD_OFFLOAD 默认 False；MOONCAKE_OFFLOAD_FILE_STORAGE_PATH 默认 None。
  locator: python/sglang/srt/environ.py:859-860
---
## 机制

MooncakeStore 初始化时根据 `config.ssd_offload_path` 与 `storage_config` 决定 SSD offload 目录：

- `config.enable_ssd_offload` 为真时传 `enable_ssd_offload=True`。
- 当 `ssd_offload_path is not None` 时：若 `storage_config is not None`，路径变为 `<root>/rank_{dp_rank}_{tp_rank}_{pp_rank}_{attn_cp_rank}`；随后 `os.makedirs(path, exist_ok=True)` 并写入 `setup_kwargs["ssd_offload_path"]`。
- 代码注释明确激活根因：每个 rank 各自持有 Mooncake client 与 bucket id，重启后从同一目录扫描恢复，bucket 文件以 `O_CREAT|O_TRUNC` 打开；多 rank 共享同一目录时文件名冲突会静默截断别的 rank 的 bucket。
- 若调用方没有提供 `storage_config`，代码不会追加 rank 子目录，直接使用 `ssd_offload_path`；调用方必须保证这时路径仍按 rank 隔离。

## 开关、默认值与约束

- `MOONCAKE_ENABLE_SSD_OFFLOAD` 默认 False；`MOONCAKE_OFFLOAD_FILE_STORAGE_PATH` 默认 None（`environ.py:859-860`）。
- 每 rank 必须落到不同的最终叶子目录；只配置同一个根目录而缺少 `storage_config` 时不会自动隔离。
- 目录命名只包含 dp/tp/pp/attn_cp rank，不含节点号；跨节点共享存储时需在根路径额外按节点隔离。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在设备上实测落盘吞吐/容量。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-mooncake-ssd`（`knowledge/metax/capabilities/cap-mooncake-ssd.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-pd`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-mooncake-ssd`（`knowledge/metax/capabilities/cap-mooncake-ssd.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-pd-hicache](../guides/pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [cap-hicache-maca](cap-hicache-maca.md) (`inference/sglang/capabilities/cap-hicache-maca`)
- [pitfall-mooncake-shared-dir](../runbooks/pitfall-mooncake-shared-dir.md) (`inference/sglang/runbooks/pitfall-mooncake-shared-dir`)

### 旧来源

- `upstream-metax-pd`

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
