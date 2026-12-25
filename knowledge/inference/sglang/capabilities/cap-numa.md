---
type: Capability
title: NUMA 自动绑核（0522 MACA 分支）
description: 0522 的 numa_utils 增加 MACA 自动探测：_query_numa_node_for_maca 通过 pymxsml.mxsml.mxSmlGetNodeAffinity 查询 GPU 亲和节点；缺失 pymxsml 或 MXSMLError 时 warning 并返回空。--numa-node 显式列表优先，SGLANG_AUTO_NUMA_BIND 默认 True。
tags:
- task.lookup
- topic.hardware
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: field-numa
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/device.py#L80-L83
  locator: python/sglang/srt/arg_groups/fields/device.py:80-83
  role: reference
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1616
  locator: python/sglang/srt/environ.py:1616
  role: reference
- key: query
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/utils/numa_utils.py#L128-L170
  locator: python/sglang/srt/utils/numa_utils.py:128-170
  role: implementation
- key: dispatch
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/utils/numa_utils.py#L406-L420
  locator: python/sglang/srt/utils/numa_utils.py:406-420
  role: implementation
- key: maca
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/utils/numa_utils.py#L464-L496
  locator: python/sglang/srt/utils/numa_utils.py:464-496
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-numa.yaml
  locator: knowledge/metax/capabilities/cap-numa.yaml
  role: reference
aliases:
- cap-numa
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: partially_supported
public_api:
- --numa-node
- SGLANG_AUTO_NUMA_BIND
constraints:
- --numa-node 默认 None；显式列表优先于自动探测
- SGLANG_AUTO_NUMA_BIND 默认 True；关闭后返回 None
- MACA 自动探测依赖 pymxsml.mxsml；缺包或 MXSMLError warning 并返回空列表
- 多节点结果只取第一个并告警
internal_implementation: numa_utils.get_numa_node_if_available 优先显式值，再按 AUTO_NUMA_BIND 与权限调用平台查询；_query_numa_node_for_gpu 分派 XPU/MACA/NVML；MACA 用 mxSmlGetNodeAffinity 位图解码。
model_support: 所有模型；MACA 自动探测为 0522 代码分支
hardware_support: MACA C500/C550/C600U（v0522 代码存在；未实机验证查询返回值）
performance: not measured
tests: []
source_paths:
- python/sglang/srt/arg_groups/fields/device.py:80-83
- python/sglang/srt/environ.py:1616
- python/sglang/srt/utils/numa_utils.py:128-170
- python/sglang/srt/utils/numa_utils.py:406-420
- python/sglang/srt/utils/numa_utils.py:464-496
claims:
- id: v0522-explicit-auto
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
  - field-numa
  - env
  - query
  note: get_numa_node_if_available：若 --numa-node 提供列表则直接返回 server_args.numa_node[gpu_id]；否则若 SGLANG_AUTO_NUMA_BIND=False 返回 None；再检查 NUMA 可用性与权限后调用 _query_numa_node_for_gpu，空列表返回 None，多节点只取第一个并 warning。
  locator: python/sglang/srt/utils/numa_utils.py:128-170
- id: v0522-maca-query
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
  - dispatch
  - maca
  note: _query_numa_node_for_gpu 按平台分派 xpu/maca/nvml；_query_numa_node_for_maca 导入 pymxsml.mxsml，调用 mxSmlInit 与 mxSmlGetNodeAffinity(device_id, node_set_size)，把返回位图解码为 NUMA 节点列表并记录日志。pymxsml 缺失或 MXSMLError 时 warning 并返回空列表。
  locator: python/sglang/srt/utils/numa_utils.py:406-496
- id: v0522-env-defaults
  kind: declaration
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - field-numa
  - env
  note: --numa-node 默认 None（逐子进程列表）；SGLANG_AUTO_NUMA_BIND 默认 True。
  locator: python/sglang/srt/environ.py:1616
---
## 机制

- 入口 `get_numa_node_if_available(server_args, gpu_id, cpu_only_ok=False)`：
  1. `server_args.numa_node is not None` 时直接返回 `server_args.numa_node[gpu_id]`，跳过自动探测。
  2. `SGLANG_AUTO_NUMA_BIND` 为 False 时返回 None。
  3. 满足 `_is_numa_available(require_mempolicy=not cpu_only_ok)` 时调用 `_query_numa_node_for_gpu(gpu_id)`；空结果返回 None；多节点只取第一个并记录 warning。
- `_query_numa_node_for_gpu()` 先判 XPU，再判 MACA，否则按 NVML 路径查询。
- MACA 分支 `_query_numa_node_for_maca(device_id)`：
  - 动态 import `pymxsml.mxsml`；`ModuleNotFoundError` 时 warning 并返回空列表（静默退化）。
  - 调 `mxsml.mxSmlInit()`，按 `/sys/devices/system/node/node[0-9]*` 统计节点数，用 `ctypes.sizeof(c_ulong)*8` 计算位图字宽，调用 `mxsml.mxSmlGetNodeAffinity(device_id, node_set_size)` 并解析位图。
  - 成功时记录 `NUMA node binding ON...`；捕获 `mxsml.MXSMLError` 时 warning 并返回空列表。

## 开关、默认值与约束

- `--numa-node` 默认 None（`fields/device.py:80-83`）；显式列表按子进程下标覆盖自动探测。
- `SGLANG_AUTO_NUMA_BIND` 默认 True（`environ.py:1616`）。
- 自动绑定还要求通过 NUMA 权限检查；无权限时 `_is_numa_available` 走 warning/False 路径（`numa_utils.py:395-403`）。
- pymxsml 缺失或 MXSML 报错只告警返回空，调用方回退为不绑定。

## 限制

- 未在 C500/C550/C600U 实机验证 pymxsml 返回值与绑核效果。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-numa`（`knowledge/metax/capabilities/cap-numa.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-misc`、`upstream-metax-dist`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-numa`（`knowledge/metax/capabilities/cap-numa.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`partially_supported`
- 旧字段 `knowledge_scope`：`branch`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-platform](../guides/platform.md) (`inference/sglang/guides/platform`)
- [topic-maca-serving](../guides/serving.md) (`inference/sglang/guides/serving`)
- [cap-prefill-delayer](cap-prefill-delayer.md) (`inference/sglang/capabilities/cap-prefill-delayer`)
- [pitfall-branch-capability-mismatch](../runbooks/pitfall-branch-capability-mismatch.md) (`inference/sglang/runbooks/pitfall-branch-capability-mismatch`)

### 旧来源

- `upstream-metax-misc`
- `upstream-metax-dist`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: branch
verified_at: '2026-11-26'
commit_refs:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_pinned:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_corpus: []
```
