---
type: Concept
title: Combine
description: MoE combine：专家输出按路由权重加权求和、TOKEN_TOPK/EXPANDED 归约职责、no_combine/inplace 标志与中间流量、SBO combine 重叠与 SM 划分；SGLang v0522 combine 协议、DeepEPMoE 与 single_batch_overlap 源码定位。
tags:
- task.design
- topic.data_movement
- topic.operators
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-combine-base
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/base.py#L273-L315
  locator: python/sglang/srt/layers/moe/token_dispatcher/base.py#L273-L315
  role: primary
- key: sglang-combine-standard
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/standard.py#L66-L95
  locator: python/sglang/srt/layers/moe/token_dispatcher/standard.py#L66-L95
  role: primary
- key: sglang-combine-standard-cls
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/standard.py#L251-L263
  locator: python/sglang/srt/layers/moe/token_dispatcher/standard.py#L251-L263
  role: primary
- key: sglang-combine-deepep
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L175-L200
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L175-L200
  role: primary
- key: sglang-combine-epmoe
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/ep_moe/layer.py#L419-L443
  locator: python/sglang/srt/layers/moe/ep_moe/layer.py#L419-L443
  role: primary
- key: sglang-combine-runner-cfg
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/base.py#L38-L70
  locator: python/sglang/srt/layers/moe/moe_runner/base.py#L38-L70
  role: primary
- key: sglang-combine-triton
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/triton.py#L80-L118
  locator: python/sglang/srt/layers/moe/moe_runner/triton.py#L80-L118
  role: primary
- key: sglang-combine-overlap
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L63-L147
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py#L63-L147
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/moe.py
  role: evidence
  locator: combine
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/moe/combine.md
  locator: knowledge/generic/mechanisms/moe/combine.md
  role: reference
aliases:
- mechanism.moe.combine
- MoE Combine
- Weighted Sum
- Reverse All-to-All
- Finalize
- 合并
- 加权求和
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: combine-math
  kind: doc
  section: 第一性原理与语义
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: combine
  note: 加权归约、TOKEN_TOPK/EXPANDED 职责、权重施加位置与中间流量；算例由脚本断言。
- id: combine-sglang-api
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-combine-base
  - sglang-combine-standard
  - sglang-combine-standard-cls
  - sglang-combine-deepep
  - sglang-combine-epmoe
  - sglang-combine-runner-cfg
  - sglang-combine-triton
  locator: token_dispatcher/base.py:273-315; standard.py:66-95,251-263; deepep.py:175-200; ep_moe/layer.py:419-443; moe_runner/base.py:38-70; moe_runner/triton.py:80-118
  note: combine 协议、Standard/DeepEP 输入、DeepEPMoE 包装与 runner 标志可定位。
- id: combine-sglang-overlap
  kind: code
  section: 机制与 SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-combine-overlap
  locator: batch_overlap/single_batch_overlap.py:63-147
  note: CombineOverlapArgs、SM 划分与 MetaX C550/C500 分支可定位。
- id: combine-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: combine
  note: 重复加权、布局混淆、no_combine 漏归约、padding、inplace 竞态与 SM 失衡。
---
## 问题与边界

每个 token 的 \(k\) 个专家输出可能来自不同专家甚至不同 EP rank。combine 必须把结果送回原 token 所在 rank，按路由权重加权求和，并恢复 \([T,H]\) 顺序。若模型层已提前归约（TOKEN_TOPK）或 dispatcher 保留扩展行（EXPANDED），权重施加与求和由谁负责必须明确，否则会漏乘权重、重复乘权重或丢失路由。融合 reduce 可减少显存流量，但与 `no_combine`、`inplace` 及重叠执行存在接口约束。本卡推导加权归约与流量模型，并定位 SGLang v0522 combine 路径。

## 第一性原理与语义

对 token \(t\) 与路由 \(j\in[1,k]\)，专家输出 \(y_{t,j}\)、未归一化/归一化权重 \(w_{t,j}\)：

\[
y_t=\sum_{j=1}^{k} w_{t,j}\, y_{t,j}\quad(\text{若 } \texttt{routed\_scaling\_factor}\text{ 启用再整体缩放})
\]

- **布局职责**：`RoutewiseLayout.TOKEN_TOPK` 下接收侧输出形状 \([T,K,H]\) 与权重 \([T,K]\)，由模型层 finalize 归约成 \([T,H]\)，dispatcher combine 只做通信/回送；`EXPANDED` 下输出 \([R,H]\) 与每行权重 \([R]\)，模型层保持行位置，dispatcher combine 负责把有效路由映射回原 token 并求和（跳过 padding/无效行）。
- **权重施加位置**：可在输入应用（`apply_router_weight_on_input`）、在专家 GEMM 内融合乘权重/归约，或由独立 combine 内核完成；三者必须只选一种，避免重复缩放。
- **流量模型**：扩展路由缓冲 \([T,k,H]\) 大小为 \(TkHb\)，最终输出 \([T,H]\) 为 \(THb\)。未融合实现可能写回加权扩展缓冲再由求和内核读取，产生额外中间读写；融合 mul-sum 只读扩展缓冲并写最终输出。组合通信量约与扩展行数成正比，跨 rank 比例近似 \((EP-1)/EP\)。
- **no_combine**：runner 不做最终降维/求和，返回按路由组织、可供调用方后续归约的结果；调用方必须自己施加权重并规约，且不应与依赖已归约输出的接口混用。

## 数值算例

\(k=2\)，两路输出 \(h_1=[1,-2,3,0.5]\)、\(h_2=[0.5,4,-1,2.5]\)，权重 \(w_1=0.6,w_2=0.4\)，则 \(y=[0.8,0.4,1.4,1.3]\)。\(T=64,K=2,H=4096\)、bf16 时扩展缓冲 1 MiB、最终输出 0.5 MiB。按中间物化流量计：未融合（写/读扩展中间 + 最终写）约 \(2\times1+0.5=2.5\) MiB，融合 mul-sum 约 \(1+0.5=1.5\) MiB，比值约 1.67。由 `moe.py::combine` 断言核对；真实流量还含 topk ids/weights 与跨 rank 通信。

## 机制与 SGLang 源码定位（v0522）

固定提交 `dab23465`：

- **协议与职责**：`python/sglang/srt/layers/moe/token_dispatcher/base.py:273-315` 定义 `CombineInputFormat`、`RoutewiseLayout` 与 `RoutewiseCombineInput`（hidden_states、topk_weights、routewise_layout），注释明确 TOKEN_TOPK 由模型 finalization 归约、EXPANDED 由 combine 映射求和。
- **Standard combine**：`token_dispatcher/standard.py:66-95` 的 `StandardCombineInput` 只持 hidden states；`:251-263` 的 `StandardDispatcher.combine` 直接返回 hidden states，仅在 FlashInfer CUTLASS FP4 all-gather 路径做 `reduce_scatterv`。
- **DeepEP combine 与包装**：`token_dispatcher/deepep.py:175-200` 定义 `DeepEPNormalCombineInput`/`DeepEPLLCombineInput`（hidden_states、topk_ids、topk_weights）；`layers/moe/ep_moe/layer.py:419-443` 在 `run_moe_core` 末尾用对应输入包装输出并在 `combine` 调 dispatcher。
- **Runner 标志**：`moe_runner/base.py:38-70` 中 `MoeRunnerConfig` 有 `no_combine`、`inplace`、`apply_router_weight_on_input`、`routed_scaling_factor`；`moe_runner/triton.py:80-118` 的 `TritonRunnerCore.run` 把这些标志传入 fused experts。
- **重叠参数**：`batch_overlap/single_batch_overlap.py:63-147` 定义 `CombineOverlapArgs`（overlap、stream、wait_event、num_sms、signal、block_m、threshold）与 `DownGemmOverlapArgs`，`compute_overlap_args` 计算通信/计算 SM 划分；非 Blackwell 默认通信 3 SM，且在 MetaX C550/C500 设备分支用 int32 signal（block_m 最小 128），其他设备触发检查错误。

## 失效模式与反例

- **重复施加权重**：`apply_router_weight_on_input` 或 runner 已乘权重，模型层 finalize 又乘一次；输出尺度变成平方。
- **TOKEN_TOPK/EXPANDED 混淆**：错误假设对端已归约或未归约，导致形状不匹配或丢弃路由。
- **no_combine 后忘归约**：返回扩展/未加权结果直接送入下一层，产生错误形状与数值。
- **padding/无效路由未跳过**：`-1` 行或 masked padding 行进入加权求和，污染 token 输出。
- **inplace 覆盖输入**：`inplace=True` 复用缓冲区时与异步通信/重叠读取竞争；需要确认后端同步与缓冲所有权。
- **重叠 SM 划分失衡**：通信 SM 过少拖慢 combine，过多则降低计算吞吐；硬件/后端路径不满足时可能不受支持或报错。

## 未验证项与限制

本卡未运行 combine 内核或重叠实验；流量算例是简化中间物化模型，未含网络通信与同步开销。`single_batch_overlap` 中的设备名检查属于固定提交源码事实，不代表本工作区验证了 MetaX 设备上的性能或正确性。

## 相关概念

- [Token Dispatch](token-dispatch.md)
- [Expert Compute](expert-compute.md)
- [MoE Pipeline](moe-pipeline.md)
- [Router and Expert Selection](router-expert-selection.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.moe.combine`（`knowledge/generic/mechanisms/moe/combine.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
