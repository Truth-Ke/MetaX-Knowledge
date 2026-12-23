# 池化与重排（Pooling & Reranking）

<!-- BEGIN MANAGED NAVIGATION -->
本主题区分非生成式模型的服务形态与池化语义。

> 状态（含子目录）：稳定版（stable）2 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 非生成式服务与池化

#### 稳定版（stable）
- [非生成式服务（Non-generation Serving）](non-generation-serving.md)
- [池化（Pooling）](pooling.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [非生成式服务（Non-generation Serving）](non-generation-serving.md) — 嵌入、分类、打分与重排只做一次前向、输出向量或标量，不走自回归 decode；但请求路径、池化和 KV 使用仍取决于实现配置。 (`inference/shared/concepts/pooling-reranking/non-generation-serving`, stable)
- [池化（Pooling）](pooling.md) — 引擎持有扁平 [总token, hidden] 激活，池化层按变长序列切段取 LAST/CLS/MEAN 并可选归一化、维度截断与多位置/稀疏读出。 (`inference/shared/concepts/pooling-reranking/pooling`, stable)
<!-- END GENERATED INDEX -->
