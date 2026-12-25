---
type: Concept
title: MoE Pipeline
description: MoE 流水线：dispatch→expert GEMM→combine 串行链、分阶段状态机、微批流水与 SBO/TBO 重叠及 SM 划分代价；SGLang v0522 DeepEPMoE、DeepEPDispatcher、single/two_batch_overlap 源码定位。
tags:
- task.design
- topic.parallelism
- topic.runtime
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-pipe-epmoe
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L358-L443
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py#L358-L443
  role: primary
- key: sglang-pipe-deepep
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L1148-L1309
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L1148-L1309
  role: primary
- key: sglang-pipe-base
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/base.py#L327-L380
  locator: python/sglang/srt/layers/moe/token_dispatcher/base.py#L327-L380
  role: primary
- key: sglang-pipe-sbo
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L63-L147
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py#L63-L147
  role: primary
- key: sglang-pipe-tbo
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/two_batch_overlap.py#L1153-L1225
  locator: python/sglang/srt/batch_overlap/two_batch_overlap.py#L1153-L1225
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/moe.py
  role: evidence
  locator: moe_pipeline
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/moe/moe-pipeline.md
  locator: knowledge/generic/mechanisms/moe/moe-pipeline.md
  role: reference
aliases:
- mechanism.moe.pipeline
- Dispatch Compute Combine Pipeline
- MoE Overlap
- SBO
- DBO
- TBO
- MegaMoE
- MoE 流水线
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: moe-pipeline-model
  kind: doc
  section: 第一性原理与时延模型
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: moe_pipeline
  note: 串行/微批流水时延与 SBO SM 划分代价；算例由脚本断言。
- id: moe-pipeline-sglang-stages
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-pipe-epmoe
  - sglang-pipe-deepep
  - sglang-pipe-base
  locator: ep_moe/layer.py:358-443; token_dispatcher/deepep.py:1148-1309; token_dispatcher/base.py:327-380
  note: 三阶段 forward_impl、DeepEP A/B 状态机与 BaseDispatcher 可定位。
- id: moe-pipeline-sglang-overlap
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-pipe-sbo
  - sglang-pipe-tbo
  locator: batch_overlap/single_batch_overlap.py:63-147; batch_overlap/two_batch_overlap.py:1153-1225
  note: SBO 重叠参数/SM 划分/MetaX 设备分支与 TBO 双内部 dispatcher 可定位。
- id: moe-pipeline-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: moe_pipeline
  note: 阶段乱序、微批过小、资源争用、后端/硬件条件与同步所有权。
---
## 问题与边界

MoE 层是通信-计算-通信串行链：dispatch（all-to-all/重排）、专家 GEMM、combine（回送/加权规约）。若每步都等前一步完成，通信引擎与计算引擎交替空闲，单层延迟为三段之和。重叠技术把不同阶段或不同微批的通信与计算并行：单批重叠（SBO）在 combine 与 down GEMM 等阶段之间划分 SM/流；两批重叠（TBO）用两个独立 dispatcher/微批填充分阶段气泡。重叠不是免费：SM 划分降低计算吞吐，流/事件同步与缓冲增加开销，且受后端与硬件支持约束。本卡推导流水收益上界与代价，并定位 SGLang v0522 实现。

## 第一性原理与时延模型

设全批一次 MoE 层的 dispatch、专家计算、combine 时间为 \(d,e,c\)。串行：

\[
T_{serial}=d+e+c
\]

将批切成 \(N\) 个微批，每段为 \(d/N,e/N,c/N\)。若通信与计算在不同引擎上完全重叠且计算为瓶颈（\(e\ge d,c\)），流水稳态总时延：

\[
T_{pipe}(N)\approx \frac{d}{N}+e+\frac{c}{N}
\]

\(N\) 增大时通信暴露部分趋近 \((d+c)/N\)，总时延下界接近 \(e\)；相对串行的理论加速上限 \((d+e+c)/e\)。但 \(N\) 过小填充/排空气泡大，\(N\) 过大每微批行数少、专家 GEMM 变 memory-bound（见专家计算 roofline），且状态机/同步开销增加，因此存在最优切分。

SBO 的 SM 划分：若设备总 SM 数为 \(S\)，预留 \(s_c\) 个给通信，则计算容量约 \((S-s_c)/S\)。重叠尾段（combine \(c\) 与 down GEMM \(g\)）的理想时间从 \(c+g\) 变为：

\[
T_{tail}\approx\max\left(c,\frac{g}{(S-s_c)/S}\right)
\]

需同时考虑通信与计算争用内存带宽、同步信号与事件等待。

## 数值算例

设 \(d=0.2\) ms、\(e=0.5\) ms、\(c=0.2\) ms，串行 0.9 ms；切 2 微批理想流水 \(T=(0.2+0.2)/2+0.5=0.7\) ms，节省 22.2%，理论上限 \((0.9)/0.5=1.8\times\)。SBO 示例：总 SM=132、默认留 3 个给通信，计算容量 129/132≈97.7%；若 combine 0.2 ms 与 down GEMM 0.25 ms 串行需 0.45 ms，理想重叠后约 \(\max(0.2,0.25/0.9773)=0.2558\) ms。由 `moe.py::moe_pipeline` 断言核对；这些数字忽略启动、同步、带宽争用与 kernel 低效。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- **三阶段显式流水**：`python/sglang/srt/layers/moe/ep_moe/layer.py:358-443` 的 `DeepEPMoE.forward_impl` 依次调用 `dispatcher.dispatch` → `run_moe_core` → `dispatcher.combine`；`run_moe_core` 按 dispatch 输出格式选 `forward_normal` 并包装 combine 输入。
- **阶段状态机与 A/B 拆分**：`token_dispatcher/deepep.py:1148-1309` 的 `DeepEPDispatcher` 定义 `_Stage`（INITIAL、AFTER_DISPATCH_A、AFTER_DISPATCH_B、AFTER_COMBINE_A），`dispatch_a/dispatch_b` 与 `combine_a/combine_b` 通过 `_update_stage` 断言顺序；`_get_impl` 按 extend 批解析 normal/low-latency 模式。分发器基类 `token_dispatcher/base.py:327-380` 提供 dispatch/combine 抽象与 pre/post hooks、overlap_args 槽位。
- **单批重叠（SBO）**：`batch_overlap/single_batch_overlap.py:63-147` 定义 `CombineOverlapArgs` 与 `DownGemmOverlapArgs`；`compute_overlap_args` 计算通信/计算 SM 数（非 Blackwell 默认通信 3 SM，Blackwell 32 SM），在 MetaX C550/C500 设备分支使用 int32 signal 且最小 block_m=128，其他设备在该分支会抛出 ValueError。
- **两批重叠（TBO）**：`batch_overlap/two_batch_overlap.py:1153-1225` 的 `MaybeTboDeepEPDispatcher` 在启用 TBO 时创建 2 个内部 dispatcher（支持 DeepEP、Mooncake、Mori、Nixl、Pplx 等后端），按 `tbo_subbatch_index` 选择内部实现，并把 quant/overlap 参数同步给所有内部 dispatcher。

## 失效模式与反例

- **阶段乱序/缺失**：绕过 `dispatch_a/b` 或 combine 顺序调用会被 `_Stage` 断言拦截；自定义封装需保持状态机顺序。
- **微批过小**：计算从 compute-bound 退化到 memory-bound，流水节省被专家权重重复加载抵消。
- **重叠资源争用**：通信占用 SM 与显存带宽降低 GEMM 吞吐，实际时间可能高于 \(\max\) 理想公式；需调 SM 数与块大小。
- **后端不支持/硬件条件不满足**：重叠依赖特定 dispatcher 与设备；如 SBO 的 MetaX 分支只认 C550/C500 设备名，其他设备直接报错；阻塞式后端无 A2A 可重叠。
- **同步/缓冲所有权错误**：异步流/事件等待缺失或缓冲提前复用，产生数据竞争；`inplace` 与重叠同用需特别核对。
- **把峰值/理想公式外推**：忽略启动延迟、尾批与网络拥塞，实测收益低于理论上界。

## 未验证项与限制

本卡未运行 SBO/TBO 或重叠 benchmark；数值公式为理想化模型。固定提交中重叠路径有硬件/后端分支与限制，本卡仅记录源码可见条件，不声称任何 MetaX 设备已验证或达到某性能数字。

## 相关概念

- [Token Dispatch](token-dispatch.md)
- [Expert Compute](expert-compute.md)
- [Combine](combine.md)
- [Expert Load Balance](expert-load-balance.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.moe.moe-pipeline`（`knowledge/generic/mechanisms/moe/moe-pipeline.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
