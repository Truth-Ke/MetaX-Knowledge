# 投机解码（Speculative Decoding）

<!-- BEGIN MANAGED NAVIGATION -->
本主题覆盖投机解码的草稿生成、目标模型验证、运行时集成与深度自适应。

> 状态（含子目录）：稳定版（stable）4 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 草稿与验证

#### 稳定版（stable）
- [草稿方法（Draft Methods）](draft-methods.md)
- [验证与接受（Verification & Acceptance）](verification-acceptance.md)

### 运行时集成与自适应

#### 稳定版（stable）
- [投机运行时（Speculative Runtime）](speculative-runtime.md)
- [自适应投机（Adaptive Speculation）](adaptive-speculation.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [自适应投机（Adaptive Speculation）](adaptive-speculation.md) — 按批大小/接受率动态调整候选 draft 步数 k；接受率、k 的边际收益递减与 verify 成本共同决定收益，且部分组合不受支持。 (`inference/shared/concepts/speculative-decoding/adaptive-speculation`, stable)
- [草稿方法（Draft Methods）](draft-methods.md) — 投机解码的 draft 生成方式（n-gram、EAGLE/EAGLE3、MTP、DFLASH、UNO、DSPARK、STANDALONE、FROZEN_KV_MTP 等）在训练、词表、树形/KV 成本与兼容性上不同。 (`inference/shared/concepts/speculative-decoding/draft-methods`, stable)
- [投机运行时（Speculative Runtime）](speculative-runtime.md) — 投机解码的运行期需要 draft KV/内存池、ragged verify 布局、图捕获形状与规划器（如 DSpark confidence/SPS）协同；draft 池占用与配置覆盖都会影响显存与正确性。 (`inference/shared/concepts/speculative-decoding/speculative-runtime`, stable)
- [验证与接受（Verification & Acceptance）](verification-acceptance.md) — 投机解码用目标模型并行验证 draft token：扣留/接受采样满足目标分布（接受概率 Σmin(p,q)、拒绝后从残差重采样），树/块验证与数值实现有额外约束。 (`inference/shared/concepts/speculative-decoding/verification-acceptance`, stable)
<!-- END GENERATED INDEX -->
