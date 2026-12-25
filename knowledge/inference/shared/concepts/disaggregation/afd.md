---
type: Concept
title: Attention/FFN Disaggregation
description: Attention/FFN 分离（AFD）概念分析：A/F 并发与隐状态交接代价模型、decode 延迟受限与 prefill 带宽受限边界；明确固定 SGLang v0522 树未提供原生 AFD 运行时，仅列出最近合同/原语。
tags:
- task.design
- topic.parallelism
- topic.architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-decoupled-spec
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/disagg.py#L24-L53
  locator: python/sglang/srt/arg_groups/fields/disagg.py#L24-L53
  role: primary
- key: sglang-layer-boundary
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/layer_boundary/boundary.py#L1-L70
  locator: python/sglang/srt/layers/layer_boundary/boundary.py#L1-L70
  role: primary
- key: sglang-encoder-receiver
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/encoder/receiver.py#L1867-L1915
  locator: python/sglang/srt/disaggregation/encoder/receiver.py#L1867-L1915
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/disaggregation.py
  role: evidence
  locator: afd
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/disaggregation/afd.md
  locator: knowledge/generic/mechanisms/disaggregation/afd.md
  role: reference
aliases:
- mechanism.disaggregation.afd
- AFD
- attention-FFN split
- FFN disaggregation
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: afd-cost-model
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: afd
  note: A/F 并发模型、交接收益与 decode 延迟/prefill 带宽边界；算例由脚本断言。
- id: afd-nearest-primitives
  kind: code
  section: 机制与固定树中的最近原语
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-decoupled-spec
  - sglang-layer-boundary
  - sglang-encoder-receiver
  locator: fields/disagg.py:24-53; layer_boundary/boundary.py:1-70; encoder/receiver.py:1867-1915
  note: 固定树仅有解耦投机、层边界合同与编码器交接等最近原语；无 AFD 运行时声明。
- id: afd-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: afd
  note: RTT 主导、A/F 失衡、残差归属与缓冲显存是 AFD 失效边界。
---
## 问题与边界

AFD 指把每层（或若干层）注意力（Attention）与 FFN/MoE 计算拆到不同池/设备，通过隐状态交接串联。它只在 \(A\) 与 \(F\) 能在独立池并发且隐状态传输代价小于消除的空闲/等待时划算。本卡是**概念与边界分析**：在固定提交 `dab23465` 的 SGLang 树中未找到原生 AFD 运行时（没有 AFD 配置字段或每层隐藏态跨池运行实现），因此不声明框架支持；只引用最近的阶段边界合同、编码器交接与解耦投机作为可复用原语，并明确推荐不要把 AFD 当作已实现能力。

## 第一性原理与公式

设 token 批 \(T\)、隐藏维 \(h\)、每元素 \(d\) 字节，注意力代价 \(A(T,ctx,heads)\)、FFN 代价 \(F(T,h,experts)\)，单向传输时间 \(t_{send},t_{recv}\)（含固定 RTT 与字节/带宽）：

\[
T_{colocated}=A+F,\qquad T_{AFD}=\max(A+t_{send},F)+t_{recv}+\varepsilon
\]

单层隐状态字节 \(T\cdot h\cdot d\)，双向总流量约 \(2T h d\)。AFD 净收益

\[
\Delta=(A+F)-\left[\max(A+t_{send},F)+t_{recv}\right]
\]

要求 \(A\)、\(F\) 都足够大且可并发；若某侧远小于另一侧，并发后仍由大侧决定，AFD 只增加传输。对 decode（\(T\) 小），字节流量小但每层都付固定 RTT，**延迟受限**：当 \(t_{recv}\ge \min(A, F-t_{send})\) 时收益归零。对 prefill（\(T\) 大），字节项 \(2Thd/B\) 主导，**带宽受限**，需要高带宽互联与足够流水深度。切分位置还决定残差/layernorm 归属：切在残差加之前或之后会改变每个池的输入输出契约，必须与阶段合同一致。

## 数值算例

Decode：\(T=8,h=4096,\text{bf16}\) → 单层隐状态 \(8\times4096\times2=65536\) B=64 KiB；假设 100 GB/s 链路单程字节时间 0.655 us。设 \(A=0.1\) ms、\(F=0.2\) ms：同机 0.3 ms；若每程固定交接 5 us（总 RTT 10 us），AFD \(\max(0.105,0.2)+0.005=0.205\) ms，表面节省；但若每程固定为 100 us（总 RTT 200 us），AFD \(\max(0.2,0.2)+0.1=0.3\) ms，与同机持平。可见 decode 是否收益几乎由每层 RTT 与较小侧计算量决定，而非带宽。Prefill：\(T=2048\) 时单层隐状态 16 MiB，100 GB/s 下单向传输 0.1678 ms，必须与长预填充计算/高带宽互联对比。数值由 `disaggregation.py::afd` 断言核对。

## 机制与固定树中的最近原语

固定提交 `dab23465` 中没有原生 AFD 运行时入口；相关但不同层次的能力：

- **解耦投机引擎**：`decoupled_spec_*` 字段把 drafter 与 verifier 拆为独立引擎，用 ZMQ IPC 连接——是引擎级拆分，不是注意力/FFN 逐层拆分：`python/sglang/srt/arg_groups/fields/disagg.py:24-53`。
- **层边界合同**：`layer_boundary` 模块声明每阶段产生与需要的输入/输出（注意力/FFN 输入、残差、TP/CP 移动等），是 AFD 切分可复用的词汇与变换描述，但不是跨进程 AFD 调度器：`python/sglang/srt/layers/layer_boundary/boundary.py:1-70`。
- **编码器交接**：EPD 把编码器嵌入跨进程交给语言模型，是隐藏态式交接的最近传输路径，但发生在编码器/语言模型边界而非每层：`python/sglang/srt/disaggregation/encoder/receiver.py:1867-1915`。
- **流水并行**：PP 在同一引擎内按层切分流水阶段，阶段间按微批调度；它是 AFD 的对照而非替代（PP 阶段间仍需激活传输，但通常同一并行作业内并用集合通信/NCCL 路径）。

## 失效模式与反例

- **把 AFD 当受支持功能**：固定树无原生 AFD 配置/运行时；若基于连接器 API 自建每层交接，必须先测每层 RTT 与 A/F 比。
- **注意力池空闲、FFN 池饱和**：\(A/F\) 本身失衡，AFD 不能修复不平衡切分，只会让一侧等待。
- **残差/layernorm 错位**：切分点在残差加之前/之后决定归约与归一化归属；契约不清会出现数值错误。
- **小 \(A\) 或小 \(F\)**：较小侧远小于交接固定延迟，重叠无收益；decode 尤其如此。
- **显存不降反升**：两个池同时持有隐状态缓冲与流水在途张量；需计入缓冲与通信注册内存。

## 未验证项与限制

本卡为概念/设计分析，未运行 AFD 原型，也不声明任何框架（SGLang/vLLM 或 MACA）已有 AFD 支持。固定树检索到的最近原语（解耦投机、layer_boundary、EPD 交接、PP）不等价于 AFD 运行时；若后续实现 AFD，需要新的跨池调度、残差/归一化契约与高带宽低延迟互联验证。建议保持 draft 概念卡，不作为部署能力引用。

## 相关概念

- [Pipeline Parallelism](../parallelism/pipeline-parallelism.md)
- [Expert Parallelism](../parallelism/expert-parallelism.md)
- [KV Handoff](kv-handoff.md)
- [Communication/Compute Overlap](../communication/communication-overlap.md)
- [Attention Architectures](../attention/attention-architectures.md)
- [MoE Pipeline](../moe/moe-pipeline.md)
- [Communication Metrics](../observability/communication-metrics.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.disaggregation.afd`（`knowledge/generic/mechanisms/disaggregation/afd.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为概念重写并明确固定树无原生 AFD 运行时）。
