# MoE 专家混合（MoE）

<!-- BEGIN MANAGED NAVIGATION -->
本主题按 MoE 层的执行顺序汇总路由、分派、专家计算、合并以及负载均衡与流水线概念。

> 状态（含子目录）：稳定版（stable）6 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### 路由与 Token 分派

#### 稳定版（stable）
- [Router and Expert Selection](router-expert-selection.md)
- [Token Dispatch](token-dispatch.md)

### 专家计算与结果合并

#### 稳定版（stable）
- [Expert Compute](expert-compute.md)
- [Combine](combine.md)

### 流水线与专家负载均衡

#### 稳定版（stable）
- [MoE Pipeline](moe-pipeline.md)
- [Expert Load Balance](expert-load-balance.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [Combine](combine.md) — MoE combine：专家输出按路由权重加权求和、TOKEN_TOPK/EXPANDED 归约职责、no_combine/inplace 标志与中间流量、SBO combine 重叠与 SM 划分；SGLang v0522 combine 协议、DeepEPMoE 与 single_batch_overlap 源码定位。 (`inference/shared/concepts/moe/combine`, stable)
- [Expert Compute](expert-compute.md) — MoE 专家计算：分组/掩码 GEMM 布局、门控 FFN 的 FLOPs/权重字节与 roofline 拐点、专家负载偏斜放大；SGLang v0522 MoeRunner/TritonRunnerCore/DeepEPMoE 源码定位。 (`inference/shared/concepts/moe/expert-compute`, stable)
- [Expert Load Balance](expert-load-balance.md) — 专家负载均衡：逻辑/物理专家映射、冗余副本、EPLB 分块重排与阈值触发、记录窗口约束；SGLang v0522 ExpertLocationMetadata、EPLBManager、ExpertLocationUpdater 与参数源码定位。 (`inference/shared/concepts/moe/expert-load-balance`, stable)
- [MoE Pipeline](moe-pipeline.md) — MoE 流水线：dispatch→expert GEMM→combine 串行链、分阶段状态机、微批流水与 SBO/TBO 重叠及 SM 划分代价；SGLang v0522 DeepEPMoE、DeepEPDispatcher、single/two_batch_overlap 源码定位。 (`inference/shared/concepts/moe/moe-pipeline`, stable)
- [Router and Expert Selection](router-expert-selection.md) — MoE 路由与专家选择：softmax/sigmoid、分组 top-k、correction bias 仅用于选择、重归一化与共享专家列，TopKConfig 与 Standard/Bypassed/Packed 输出格式；SGLang v0522 topk.py 源码定位。 (`inference/shared/concepts/moe/router-expert-selection`, stable)
- [Token Dispatch](token-dispatch.md) — MoE token 分发：扩展路由布局、对齐上界、EP 跨 rank all-to-all 流量、-1 丢弃哨兵与本地专家映射；SGLang v0522 StandardDispatcher/DeepEP 输出与 BaseDispatcher 源码定位。 (`inference/shared/concepts/moe/token-dispatch`, stable)
<!-- END GENERATED INDEX -->
