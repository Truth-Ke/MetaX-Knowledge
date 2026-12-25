---
type: Runbook
title: Mooncake SSD offload 共享叶子目录：O_CREAT|O_TRUNC 静默截断 bucket
description: v0522 MooncakeStore SSD 目录隔离：storage_config 非 None 才自动拼 rank 子目录，共享目录的静默截断根因、跨节点命名缺口与排查修复。
tags:
- task.debugging
- topic.kv_cache
- topic.data_movement
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: mooncake-store
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/storage/mooncake_store/mooncake_store.py#L505-L530
  locator: python/sglang/srt/mem_cache/storage/mooncake_store/mooncake_store.py:505-530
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
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L855-L861
  locator: python/sglang/srt/environ.py:855-861
  role: reference
- key: fields-memory
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/memory.py#L145-L164
  locator: python/sglang/srt/arg_groups/fields/memory.py:145-164
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/pitfalls/pitfall-mooncake-shared-dir.yaml
  locator: knowledge/metax/pitfalls/pitfall-mooncake-shared-dir.yaml
  role: reference
aliases:
- pitfall-mooncake-shared-dir
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
symptoms:
- 多 rank/跨节点共用 SSD offload 叶子目录时服务运行但缓存内容错乱、重启命中旧数据、输出异常且无报错；独立目录正常。
steps:
- 检查 ssd_offload_path 是否被多 rank/多节点共用，storage_config 是否为 None。
- 查看目录下是否每 rank 有 rank_{dp}_{tp}_{pp}_{attn_cp} 子目录，是否跨进程写同一目录。
- 跨节点确认根路径是否带节点标识。
- 对比单 rank 与共享目录的输出/命中内容，并检查 Rejecting bootstrap room 日志。
exit_criteria:
- v0522 mooncake_store.py:511-527 的条件满足：storage_config 非 None 且 rank 子目录存在。
- 每进程/节点叶子目录唯一，无跨进程写同一目录。
- 输出与缓存内容在重启与多 rank 并发下无异常。
rollback: 保留自动 rank 子目录或在根路径加入节点前缀；确保 MOONCAKE_ENABLE_SSD_OFFLOAD=1 与路径配置正确；不要删除分目录逻辑或共用旧共享目录。
claims:
- id: v0522-mooncake-subdir
  kind: code
  section: 根因
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - mooncake-store
  - env-mooncake
  - fields-memory
  note: MooncakeStore setup（mooncake_store.py:508-527）：enable_ssd_offload 时设 enable_ssd_offload=True；若 config.ssd_offload_path is not None 则进入；仅当 storage_config is not None 时追加 rank_{dp_rank}_{tp_rank}_{pp_rank}_{attn_cp_rank} 子目录，然后 makedirs(exist_ok=True) 并写 setup_kwargs["ssd_offload_path"]。注释说明每 rank 各嵌入 Mooncake client；共享 offload 目录会静默损坏：bucket id 每进程生成、重启从同一目录启动扫描恢复、bucket 文件以 O_CREAT|O_TRUNC 打开，同名文件会截断其他 rank bucket。MOONCAKE_ENABLE_SSD_OFFLOAD 默认 False、MOONCAKE_OFFLOAD_FILE_STORAGE_PATH 默认 None（environ.py:859-860）。
  locator: python/sglang/srt/mem_cache/storage/mooncake_store/mooncake_store.py:508-527
- id: v0522-mooncake-ttl
  kind: code
  section: 诊断步骤
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - mooncake-conn
  - mooncake-conn2
  note: 相关机制：ROOM_TTL 默认60、ORPHAN_ROOM_TTL 默认600、MAX_PENDING_ROOMS 默认4096 为裸 os.environ（conn.py:2902-2909）；短 TTL 只清 Failed/无状态房间，长 TTL 兜底僵尸房间；transfer_infos>=max_pending 时拒绝 bootstrap room 并 warning（:3026-3033）。共享/错误目录导致的数据损坏不会报错，需按独立目录验证。
  locator: python/sglang/srt/disaggregation/mooncake/conn.py:2898-2915
---
## 症状

多个 rank（或跨节点）共用一个 SSD offload 叶子目录时，服务能启动运行但缓存内容错乱、重启后命中旧数据、输出异常，全程常无报错；单 rank 或每 rank 独立目录正常。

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

- v0522 `mooncake_store.py:511-527`：当 `ssd_offload_path` 非空时，若 `storage_config is not None` 才把目录拼成 `rank_{dp}_{tp}_{pp}_{attn_cp}` 子目录并 `makedirs`；否则（`storage_config` 为 None）直接使用配置的 `ssd_offload_path`。
- 注释明确记录：每个 rank 嵌入自己的 Mooncake client；共享一个 offload 目录会静默损坏数据——bucket id 每进程生成、重启后从同一目录启动扫描恢复、bucket 文件以 `O_CREAT|O_TRUNC` 打开，文件名碰撞会截断其他 rank 的 bucket。
- 目录名只含 rank 分量，不含节点标识：跨节点共享存储时，不同节点的同名 rank 仍可能落到同一叶子目录。
- 相关：`MOONCAKE_ENABLE_SSD_OFFLOAD` 默认 False、`MOONCAKE_OFFLOAD_FILE_STORAGE_PATH` 默认 None（`environ.py:859-860`）；Mooncake room TTL/在建上限为裸 `os.environ`（`conn.py:2902-2909`），超限拒绝 room 并 warning（`:3026-3033`）。

## 诊断步骤

1. 检查 Mooncake 配置的 `ssd_offload_path`（`--hicache-storage-backend-extra-config` 或 `MOONCAKE_OFFLOAD_FILE_STORAGE_PATH`）是否被多 rank/多节点共用，以及 `storage_config` 是否为 None（None 时不会自动拼 rank 子目录）。
2. 启动后看 `<ssd_offload_path>` 下是否存在 `rank_{dp}_{tp}_{pp}_{attn_cp}` 子目录；检查同一子目录是否被两个进程写过。
3. 跨节点部署时确认根路径是否按节点区分（例如 `$HOSTNAME/...` 或独立挂载点）；现有命名不含节点号。
4. 对比单 rank 独占目录与共享目录的缓存命中内容/输出，确认是数据损坏而非算子问题。
5. 同时检查日志是否有 `Rejecting bootstrap room ...`（room 上限）或 Mooncake 连接/落盘错误。

## 修复

- 保持每 rank 独立叶子目录：让 `storage_config` 非 None 以启用自动 `rank_...` 子目录，或手工配置每 rank 独立路径；跨节点共享时在根路径加入节点标识（如 `$HOSTNAME/...`）。
- 启用 SSD offload 时设 `MOONCAKE_ENABLE_SSD_OFFLOAD=1` 与正确的 `MOONCAKE_OFFLOAD_FILE_STORAGE_PATH`；不要删除/绕过 `:519-526` 的分目录逻辑。
- 若怀疑旧数据损坏，清理对应 rank 的独立目录（按运维流程）后重启；共享目录无法安全原地复用。

## 验证

- 启动后 `ls <ssd_offload_path>` 能看到每 rank（及每节点前缀）独立子目录，且无跨进程写同一叶子目录。
- v0522 源码核对：`mooncake_store.py:508-527` 条件与命名；`environ.py:859-860` 默认值。

## 影响版本

- v0522（`dab23465`）

## 限制

- 未在真实 Mooncake/SSD 集群复现损坏；跨节点命名风险按代码注释推导。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`pitfall-mooncake-shared-dir`（`knowledge/metax/pitfalls/pitfall-mooncake-shared-dir.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Runbook`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`pitfall-mooncake-shared-dir`（`knowledge/metax/pitfalls/pitfall-mooncake-shared-dir.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`pitfall`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-pd-hicache](../guides/pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [cap-mooncake-ssd](../capabilities/cap-mooncake-ssd.md) (`inference/sglang/capabilities/cap-mooncake-ssd`)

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
