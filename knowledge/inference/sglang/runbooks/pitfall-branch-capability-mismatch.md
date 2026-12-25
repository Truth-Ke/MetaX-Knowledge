---
type: Runbook
title: 按另一条分支的文档/开关配置：v0522 与 cr1 边界（v0522 核验）
description: 分支能力不匹配的症状与排查：v0522 固定源码的 torch/build 门限、env/index_cache/hook 判据，以及 cr1 旧记载未验证的边界。
tags:
- task.debugging
- task.migration
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: pyproject
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/pyproject.toml#L1-L9
  locator: python/pyproject.toml:1-9
  role: reference
- key: env-normal
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1074-L1078
  locator: python/sglang/srt/environ.py:1074-1078
  role: reference
- key: index-kind
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsv4/index_cache_kind.py#L14-L58
  locator: python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
  role: implementation
- key: spec-hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/speculative_hook.py#L606-L663
  locator: python/sglang/srt/arg_groups/speculative_hook.py:606-663
  role: constraint
- key: v4-hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L278-L331
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:278-331
  role: constraint
- key: hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L54-L67
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:54-67
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/pitfalls/pitfall-branch-capability-mismatch.yaml
  locator: knowledge/metax/pitfalls/pitfall-branch-capability-mismatch.yaml
  role: reference
aliases:
- pitfall-branch-capability-mismatch
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
symptoms:
- 按另一条分支的文档/开关配服务：参数被忽略、启动报未知参数、构建报 torch 版本不满足或行为不符；例如把 cr1 旧构建配置套到 v0522，或对 DSV4.1 开 v0522 拒绝的特性。
steps:
- 在目标分支用 git show <tip>:<path> 核验符号/env 是否存在，不查旧文档臆测。
- 核对 pyproject.toml:6 与 torch_build.py:15-16 的 torch 门限。
- 查启动日志确认 env 是否被读取，并检查 deepseek_v4_hook 的隐式默认/拒绝条件。
- 对照 differences/overview 的分支边界，不把 cr1 旧说法当 v0522 证据。
exit_criteria:
- v0522 pyproject.toml:6 为 torch==2.14.1，torch_build 支持 (2,11)..(2,14)。
- v0522 environ.py:1077 有 SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT，index_cache_kind.py 有 dsv4_index_cache_kind。
- 目标配置重启后不再出现未知参数、版本门限或特性门控 ValueError。
rollback: 以目标分支源码与卡为准，不混用另一分支 Dockerfile/wheel/env；部署 v0522 使用 v0522 构建配置。需要 cr1 行为时在含 5e6ce8f9 的仓库单独核验，不要从 v0522 反推。
claims:
- id: v0522-branch-symbols
  kind: code
  section: 根因
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - pyproject
  - env-normal
  - index-kind
  - spec-hook
  - v4-hook
  - hook
  note: v0522 固定源码中存在 SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT（environ.py:1077，默认 False）、dsv4_index_cache_kind()（index_cache_kind.py:14-58）、MACA+DSV4 fp8 自动开 JIT DeepGEMM（deepseek_v4_hook.py:54-67）、DSV4.1 特性门控（拒绝非 DSpark 投机/HiSparse/unified KV/two-batch overlap/PP>1，:278-302）与 DSpark PD 约束（:304-331）；build-system 声明 torch==2.14.1、torch_build 支持 (2,11)..(2,14)。本地 metax_sglang 不含 cr1 提交 5e6ce8f9，旧 Wiki 的 cr1 差异说法未核验，不能从 v0522 反推。
  locator: python/sglang/srt/environ.py:1074-1078
- id: v0522-branch-check
  kind: code
  section: 验证
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - pyproject
  - env-normal
  - index-kind
  - hook
  note: 核验方式：git show <target-tip>:<file> | grep；v0522 pyproject:6 为 torch==2.14.1；v0522 environ.py:1077 有 normal INT8 env；v0522 index_cache_kind.py 有 dsv4_index_cache_kind；v0522 hook 自动开 JIT DeepGEMM。旧 cr1 事项仅留在限制与迁移溯源。
  locator: python/pyproject.toml:6
---
## 症状

按另一条分支的文档/开关配服务：参数被静默忽略、启动报未知参数、构建报 torch 版本不满足，或行为与文档不符。典型场景：把另一分支的历史构建配置套到 v0522；在缺少 `dsv4_index_cache_kind()` 的分支按 0522 的 index cache 规则配置；把 0522 的 `SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT` 配到没有注册该 env 的分支；或对 DSV4.1 开启 v0522 明确拒绝的 HiSparse/非 DSpark 投机。

## 环境

```yaml
frameworks:
- sglang-maca
hardware:
- maca
branches:
- v0522 (verified)
- cr1 (5e6ce8f9, unverified locally)
```

## 根因

- v0522 注册了 `SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT = EnvBool(False)`（`environ.py:1077`），并有 `dsv4_index_cache_kind()`（`index_cache_kind.py:14-58`）；是否存在于目标分支必须直接 `git show` 检查，不能假设另一分支是超集。
- v0522 的 DSV4.1 特性门控还会在启动期直接拒绝 HiSparse、非 DSpark 投机、unified KV、two-batch overlap、PP>1（`deepseek_v4_hook.py:278-302`）；这些是常见的分支配置误用来源。

## 诊断步骤

1. 在目标分支确认符号/env 是否存在：`git show <tip>:python/sglang/srt/... | grep -n <name>`，不要只查当前工作区或旧文档。
2. 核对代码版本：`git rev-parse <tip>` 与 `python/pyproject.toml:6`、`torch_build.py:15-16`；构建报错先确认镜像 torch 与分支门限。
3. 启动日志/参数解析里确认 env 是否被读取；未注册的 env 不会出现在 `environ.py` 与运行时参数快照中。
4. 若行为不符，按模型类型检查 v0522 hook（如 `deepseek_v4_hook.py:54-67,278-331`）是否有隐式默认或拒绝条件。
5. 对照 [differences.md](../guides/differences.md) 与 [overview.md](../guides/overview.md) 的分支边界；不要把 cr1 旧说法当 v0522 证据。

## 修复

以目标分支的源码与卡为准，不混用另一分支的 Dockerfile/wheel/环境变量。部署 v0522 时就按 v0522 构建（torch==2.14.1、tch 0.24.0、rust 1.92）与门控配置；需要 cr1 行为时必须有 cr1 提交/文档并单独核验，不能在 v0522 上假设等价。

## 验证

- v0522 源码确认：`pyproject.toml:6` 为 `torch==2.14.1`；`environ.py:1077` 有 normal INT8 env；`index_cache_kind.py:14-58` 有 `dsv4_index_cache_kind()`；`deepseek_v4_hook.py:54-67` 自动开 JIT DeepGEMM。
- 修正配置后重启，不再出现未知参数/torch 版本门限/特性门控 ValueError。
- cr1 的旧差异不在本卡验证范围内；需要时在有 `5e6ce8f9` 的仓库复核。

## 影响版本

- v0522（`dab23465`）已验证

## 限制

- 未在真实 GPU 集群复现启动错误。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`pitfall-branch-capability-mismatch`（`knowledge/metax/pitfalls/pitfall-branch-capability-mismatch.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Runbook`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`pitfall-branch-capability-mismatch`（`knowledge/metax/pitfalls/pitfall-branch-capability-mismatch.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`pitfall`
- 旧字段 `knowledge_scope`：`branch`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-overview](../guides/overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-differences](../guides/differences.md) (`inference/sglang/guides/differences`)
- [topic-maca-build](../guides/build.md) (`inference/sglang/guides/build`)
- [topic-maca-deploy-checklist](../guides/deploy-checklist.md) (`inference/sglang/guides/deploy-checklist`)

### 旧来源

- `doc-main-guide`
- `src-metax-docs`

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
