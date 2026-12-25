---
type: Capability
title: 语法编译缓存 LRU（0522）
description: BaseGrammarBackend 用 OrderedDict 做编译语法 LRU，默认上限 64，<=0 关闭上限回到无界；SGLANG_GRAMMAR_CACHE_MAX_ENTRIES 为裸 os.environ 读取，未登记 environ.py。
tags:
- task.lookup
- topic.runtime
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: grammar-init
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/base_grammar_backend.py#L206-L226
  locator: python/sglang/srt/constrained/base_grammar_backend.py:206-226
  role: implementation
- key: grammar-lru
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/base_grammar_backend.py#L299-L324
  locator: python/sglang/srt/constrained/base_grammar_backend.py:299-324
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-grammar-cache.yaml
  locator: knowledge/metax/capabilities/cap-grammar-cache.yaml
  role: reference
aliases:
- cap-grammar-cache
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- SGLANG_GRAMMAR_CACHE_MAX_ENTRIES
constraints:
- DEFAULT_CACHE_MAX_ENTRIES=64；<=0 表示不设上限，不是禁用缓存
- 裸 os.environ.get + int() 读取，未登记 environ.py，无法用 envs.*.override
- 每个编译语法持有按词表大小分配的 token 表；无界缓存会随 schema 数增长主机内存
- 只影响结构化输出请求
internal_implementation: BaseGrammarBackend 初始化 cache_max_entries 并维护 OrderedDict；命中 move_to_end，写入时超限从最旧淘汰，<=0 不淘汰。
model_support: 所有支持结构化输出（json_schema/regex/EBNF）的模型
hardware_support: 与平台无关（历史平台范围 C500/C550/C600U；代码/配置路径，未实机验证）
performance: not measured
tests: []
source_paths:
- python/sglang/srt/constrained/base_grammar_backend.py:206-226
- python/sglang/srt/constrained/base_grammar_backend.py:299-324
claims:
- id: v0522-lru-defaults
  kind: declaration
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - grammar-init
  note: DEFAULT_CACHE_MAX_ENTRIES=64；SGLANG_GRAMMAR_CACHE_MAX_ENTRIES 用裸 os.environ 读取并 int() 转换，未登记 environ.py；注释明确 <=0 表示取消上限（保持旧无界行为），并非禁用缓存；非整数值在构造期会 ValueError。
  locator: python/sglang/srt/constrained/base_grammar_backend.py:206-226
- id: v0522-lru-behavior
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
  - grammar-lru
  note: 编译语法缓存为 OrderedDict：命中 move_to_end；set_cache 后 move_to_end 并在上限 >0 时从最旧 popitem(last=False) 淘汰；reset 清空。
  locator: python/sglang/srt/constrained/base_grammar_backend.py:299-324
---
## 机制

0522 的语法后端对编译后的语法对象使用进程内 `OrderedDict` 做 LRU 缓存：

- 初始化时读取 `SGLANG_GRAMMAR_CACHE_MAX_ENTRIES`，默认值来自类常量 `DEFAULT_CACHE_MAX_ENTRIES = 64`。
- `get_cached_or_future_value()` 命中时 `move_to_end(key)` 并返回 `.copy()`；未命中提交到线程池编译。
- `set_cache()` 写入后 `move_to_end(key)`；仅当 `cache_max_entries > 0` 时，循环淘汰最旧条目（`popitem(last=False)`）。
- 注释说明淘汰必要性来自每个编译语法持有按词表大小分配的 token 表（大词表可达数百 MB）；上限 <= 0 表示关闭容量上限、回到无界缓存，不是禁用缓存。

## 开关、默认值与约束

- `SGLANG_GRAMMAR_CACHE_MAX_ENTRIES` 通过裸 `os.environ.get` 读取并 `int()` 转换（`base_grammar_backend.py:206-226`），未在 `environ.py` 注册，不能用 `envs.*.override()` 动态改。
- 值 `<=0`：无界缓存；值 `>0`：按条目数淘汰最旧编译语法。
- 非数字值会在语法后端构造阶段抛 `ValueError`。
- 只影响结构化输出请求的编译语法缓存，不改变普通文本请求路径；不同 schema 数增长时主机内存随缓存条目增长。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 MACA 实机验证；未运行内存/吞吐实测；大词表下单条语法的具体内存占用取决于模型 tokenizer。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-grammar-cache`（`knowledge/metax/capabilities/cap-grammar-cache.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-pd`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-grammar-cache`（`knowledge/metax/capabilities/cap-grammar-cache.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`mixed`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-pd-hicache](../guides/pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [topic-maca-serving](../guides/serving.md) (`inference/sglang/guides/serving`)
- [cap-mooncake-ssd](cap-mooncake-ssd.md) (`inference/sglang/capabilities/cap-mooncake-ssd`)

### 旧来源

- `upstream-metax-pd`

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
