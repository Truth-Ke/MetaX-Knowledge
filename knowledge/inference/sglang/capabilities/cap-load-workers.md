---
type: Capability
title: 权重加载线程数（0522 DeepSeek loader）
description: SGLANG_LOAD_MODEL_WORKERS 默认 4，限制 DeepSeek 公共 loader 与 DeepSeek-V4 loader 的 ThreadPoolExecutor 并发；<=0 传 None 回退执行器默认并发，不是串行。
tags:
- task.lookup
- topic.runtime
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L329
  locator: python/sglang/srt/environ.py:329
  role: reference
- key: loader
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_common/deepseek_weight_loader.py#L266-L268
  locator: python/sglang/srt/models/deepseek_common/deepseek_weight_loader.py:266-268
  role: implementation
- key: v4-loader
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v4.py#L5302-L5304
  locator: python/sglang/srt/models/deepseek_v4.py:5302-5304
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-load-workers.yaml
  locator: knowledge/metax/capabilities/cap-load-workers.yaml
  role: reference
aliases:
- cap-load-workers
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- SGLANG_LOAD_MODEL_WORKERS
constraints:
- 默认 4；只覆盖两个 DeepSeek loader
- <=0 传 None 回退 Python 执行器默认并发；串行需设 1
- 每个 rank 各自建线程池，无上限校验
internal_implementation: 两处 loader 读取 env，正值作为 ThreadPoolExecutor(max_workers=...)，否则 None。
model_support: DeepSeek-V2/V3 公共 loader 与 DeepSeek-V4 loader
hardware_support: 与平台无关（MACA C500/C550/C600U）（代码/配置路径，未实机验证）
performance: not measured
tests: []
source_paths:
- python/sglang/srt/environ.py:329
- python/sglang/srt/models/deepseek_common/deepseek_weight_loader.py:266-268
- python/sglang/srt/models/deepseek_v4.py:5302-5304
claims:
- id: v0522-worker-config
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
  - env
  - loader
  - v4-loader
  note: SGLANG_LOAD_MODEL_WORKERS 默认 4；两处 DeepSeek loader 都读 env，值 >0 作为 ThreadPoolExecutor(max_workers=...) 上限，<=0 传 None 走 Python 执行器默认并发。
  locator: python/sglang/srt/models/deepseek_common/deepseek_weight_loader.py:266-268
- id: v0522-scope-warning
  kind: declaration
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - env
  note: 该 env 只在两个 DeepSeek loader 中被读取；每个 TP/PP 进程各建一个池；没有上限校验；0 不是串行。
  locator: python/sglang/srt/environ.py:329
---
## 机制

0522 在 DeepSeek 的公共权重加载器与 DeepSeek-V4 专用加载器中都读取 `SGLANG_LOAD_MODEL_WORKERS`：

- 公共 loader：`load_model_workers = envs.SGLANG_LOAD_MODEL_WORKERS.get(); max_workers = load_model_workers if load_model_workers > 0 else None; ThreadPoolExecutor(max_workers=max_workers)`。
- DeepSeek-V4 loader 使用同一段逻辑（`deepseek_v4.py:5302-5304`）。
- env 默认值 4；正整数限制并发加载线程数；0 或负数传入 `None`，回退到 Python `ThreadPoolExecutor` 的默认并发（实现定义，通常与 CPU 数相关），不是串行。
- 未在 env registry 之外另加开关；模型加载以外路径不读取该值。

## 开关、默认值与约束

- `SGLANG_LOAD_MODEL_WORKERS` 默认 4；只影响上述两个 DeepSeek loader。
- 要串行应显式设 1，不能依赖 0。
- 每个 TP/PP rank 各建一个线程池，集群总线程数约为进程数 × 设置值；无上限校验，过大值可能加剧共享存储/页缓存竞争。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 C500/C550/C600U 实机验证；未实测加载时间或硬件并行度。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-load-workers`（`knowledge/metax/capabilities/cap-load-workers.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-server`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-load-workers`（`knowledge/metax/capabilities/cap-load-workers.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-serving](../guides/serving.md) (`inference/sglang/guides/serving`)
- [topic-maca-build](../guides/build.md) (`inference/sglang/guides/build`)

### 旧来源

- `upstream-metax-server`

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
