# 采样与结构化输出

<!-- BEGIN MANAGED NAVIGATION -->
本主题覆盖 logits 到 token 的采样过程与语法/模式约束的结构化输出。

> 状态（含子目录）：稳定版（stable）2 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 采样与结构化输出

#### 稳定版（stable）
- [采样（Sampling）](sampling.md)
- [结构化输出（Structured Output）](structured-output.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [采样（Sampling）](sampling.md) — 从 logits 经温度/top-k/top-p/min-p/贪心等变换得到概率分布并抽取下一 token；参数验证、批处理与后端核实现影响结果与可复现性。 (`inference/shared/concepts/sampling-structured-output/sampling`, stable)
- [结构化输出（Structured Output）](structured-output.md) — 用文法/JSON schema 约束解码，通过 token 位掩码屏蔽非法 token 并随接受 token 推进文法状态；编译、缓存与多字符 token 边界是核心约束。 (`inference/shared/concepts/sampling-structured-output/structured-output`, stable)
<!-- END GENERATED INDEX -->
