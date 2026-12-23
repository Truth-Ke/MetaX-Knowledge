# 输入削减与相近优化

<!-- BEGIN MANAGED NAVIGATION -->
本主题覆盖在进入昂贵计算前减少输入工作量与复用结果的几种概念。

> 状态（含子目录）：稳定版（stable）3 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 输入缩减

#### 稳定版（stable）
- [Input Reduction](input-reduction.md)

### 语义缓存与模型级联

#### 稳定版（stable）
- [Semantic Cache](semantic-cache.md)
- [Model Cascade](model-cascade.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [Input Reduction](input-reduction.md) — 输入削减：prefill FLOPs/KV 随提示长度缩放、线性项与二次注意力项削减比、压缩成本与质量损失判据；SGLang v0522 allow_auto_truncate/validate_input_length 源码定位与缺失路径说明。 (`inference/shared/concepts/input-reduction-adjacent/input-reduction`, stable)
- [Model Cascade](model-cascade.md) — 模型级联：两档成本/质量/升级概率公式、升级阈值与延迟可加边界、置信信号与副作用风险；明确固定 SGLang v0522 无内置级联路由器，仅有 /v1/decisions、/v1/systemone 与 logprob 等可组合原语。 (`inference/shared/concepts/input-reduction-adjacent/model-cascade`, stable)
- [Semantic Cache](semantic-cache.md) — 语义缓存：命中率/查找成本/假阳性误差的净收益公式、与精确前缀 KV 缓存的区别与键命名空间；明确固定 SGLang v0522 树无内置语义/响应缓存，仅复用 extra_key/cache_salt 命名空间原语。 (`inference/shared/concepts/input-reduction-adjacent/semantic-cache`, stable)
<!-- END GENERATED INDEX -->
