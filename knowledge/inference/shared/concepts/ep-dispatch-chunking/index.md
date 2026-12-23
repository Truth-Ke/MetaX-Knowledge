# ep-dispatch-chunking

<!-- BEGIN MANAGED NAVIGATION -->
本目录尚未在导航注册表中登记，以下条目由生成器按卡片元数据自动汇总；可在 `governance/registries/navigation.yaml` 补充中文标题、导语与主题分组。

> 状态（含子目录）：稳定版（stable）1 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 目录直属卡片

#### 稳定版（stable）
- [有界 DeepEP dispatch/combine 分块：空 rank 参与、共享专家只算一次](chunked-deepep.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [有界 DeepEP dispatch/combine 分块：空 rank 参与、共享专家只算一次](chunked-deepep.md) — 把超长 MoE token 维按固定 chunk 切块调用 DeepEP，所有 EP rank 发相同次数集合通信，空 rank 用 1-token 占位；共享专家只在首块计算，结果按原切片回填；附 vLLM-MetaX 实现。 (`inference/shared/concepts/ep-dispatch-chunking/chunked-deepep`, stable)
<!-- END GENERATED INDEX -->
