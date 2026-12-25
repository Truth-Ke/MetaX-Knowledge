---
type: Concept
title: Communication/Compute Overlap
description: 通信与计算重叠：理想/真实重叠公式、SM 争用与事件交接代价、适用区间 K/C∈[0.5,2]；SGLang v0522 TBO/SBO 开关、SBO 变体条件与预填充传输源码定位。
tags:
- task.optimization
- topic.parallelism
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-overlap-args
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/exec_.py#L972-L984
  locator: python/sglang/srt/arg_groups/fields/exec_.py#L972-L984
  role: primary
- key: sglang-sbo-flags
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/single_batch_overlap.py#L29-L60
  locator: python/sglang/srt/batch_overlap/single_batch_overlap.py#L29-L60
  role: primary
- key: sglang-tbo-prep
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/batch_overlap/two_batch_overlap.py#L506-L560
  locator: python/sglang/srt/batch_overlap/two_batch_overlap.py#L506-L560
  role: primary
- key: sglang-prefill-send
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/prefill.py#L1028-L1031
  locator: python/sglang/srt/disaggregation/prefill.py#L1028-L1031
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/communication.py
  role: evidence
  locator: communication_overlap
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/communication/communication-overlap.md
  locator: knowledge/generic/mechanisms/communication/communication-overlap.md
  role: reference
aliases:
- mechanism.communication.overlap
- DBO
- TBO
- SBO
- dual batch overlap
- two batch overlap
- single batch overlap
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: overlap-model
  kind: doc
  section: 第一性原理与重叠模型
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: communication_overlap
  note: 理想/真实重叠公式、SM 争用与交接开销、适用带 K/C∈[0.5,2]；算例由脚本核对。
- id: overlap-sglang-flags
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-overlap-args
  - sglang-sbo-flags
  - sglang-tbo-prep
  locator: fields/exec_.py:972-984; single_batch_overlap.py:29-60; two_batch_overlap.py:506-560
  note: TBO/SBO 默认关闭，SBO 变体按后端/硬件条件选择，TBO 拆分有偏斜/草稿跳过条件。
- id: overlap-prefill-transfer
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-prefill-send
  - derivation
  locator: prefill.py:1028-1031
  note: 预填充发送与计时入口存在；重叠失效需检查流、隔离与交接开销。
---
## 问题与边界

重叠不是免费加速：把通信放到另一条流后，步时间是否下降取决于计算 \(C\) 与通信 \(K\) 的比例、集合通信是否占用 SM、以及流/事件同步本身的开销。若 \(K\gg C\)，通信仍是临界路径；若 \(C\gg K\)，重叠省下的时间很小。多微批重叠还要保证各微批 KV/激活/状态互不污染，并额外占用显存。本卡给出判据与边界，并定位 SGLang v0522 的 TBO/SBO 路径。

## 第一性原理与重叠模型

设单步计算 \(C\)、通信 \(K\)、SM/资源争用导致的计算减速因子 \(c_{sm}\)、交接开销 \(\varepsilon\)：

\[
T_{no}=C+K,\qquad T_{ideal}=\max(C,K)+\varepsilon,\qquad T_{real}=\max(C(1+c_{sm}),K)+\varepsilon
\]

- 重叠收益 \(S=T_{no}-T_{real}\)。当 \(K\ge C\) 时，\(S\le C\)；即使完美重叠，通信作为瓶颈仍使 \(T\ge K\)，应转而减少通信字节/轮数。
- 当 \(K=C\) 且理想重叠时，\(T=C\)，节省 \(C\)；但若 \(c_{sm}>0\)，真实时间为 \(C(1+c_{sm})\)，收益被压缩为 \(C(1-c_{sm})-\varepsilon\)。
- 交接本身由事件记录 + 流等待组成；在解码步粒度（数十 ms 或更小）下，微秒级事件与同步可能抵消小收益。
- 经验适用带：\(K/C\in[0.5,2]\) 且集合通信不饱和 SM。低于 0.5 收益小；高于 2 通信主导。

**双微批（TBO/DBO 类）**：把一批拆成两个子批，子批 A 的通信与子批 B 的计算交错；显存需同时容纳两份激活/工作区，KV 池也必须容纳两批请求的 token。若 token 分布过于偏斜，子批工作量失衡会使重叠收益下降，通常回退到两块拆分或关闭。

**单批内重叠（SBO 类）**：同一批内把 MoE dispatch/combine 或共享专家计算与另一条流重叠；是否支持取决于 MoE runner 后端与硬件代际，不同路径的共享专家调用位置不同，切换配置可能改变结果或导致崩溃。

## 数值算例

设 \(C=10\) ms、\(c_{sm}=0.15\)（假设值）：

- \(K=4\) ms：无重叠 14 ms；真实重叠 \(\max(11.5,4)=11.5\) ms，只省 2.5 ms（理想省 4 ms）。
- \(K=10\) ms：无重叠 20 ms；真实 11.5 ms，省 8.5 ms；若交接事件 2×3 us=6 us，净省约 8.494 ms。
- \(K=20\) ms：无重叠 30 ms；真实 \(\max(11.5,20)=20\) ms，省 10 ms；通信仍是临界路径，把 \(K\) 降到 10 ms 才能再省 8.5 ms。
- 适用带 \(K/C\in[0.5,2]\Rightarrow K\in[5,20]\) ms。低于 5 ms 收益有限，高于 20 ms 应优先改算法/字节。

以上由 `communication.py::communication_overlap` 断言核对。

## 机制与实现要点

- **正确的流语义**：通信必须在独立流/工作线程上真正启动，计算流只等待必要事件；仅调用"异步 API"不等于重叠。交接需记录事件并在消费流等待。
- **子批隔离**：双微批需各自的请求/KV/状态视图，避免跨微批读写同一中间缓冲；投机解码、DCP、注意力布局等会改变该契约，启用前要核对其兼容性。
- **偏斜与回退**：按 token 分布阈值决定是否两批重叠或退回两块/单批；阈值逻辑与图捕获路径耦合。
- **SBO 变体**：非 Blackwell 与 Blackwell 上共享专家与 dispatch/combine 的重叠方式不同（单流随 dispatch vs 双流随 combine），且可能有环境变量把共享专家移出 SBO；诊断时必须先确认实际激活的变体。
- **预填充-传输重叠**：分离部署中，预填充下一块计算可与上一块 KV 发送并行；传输队列按调度步轮询，需保证完成通知/失败处理不阻塞调度主循环。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `enable_two_batch_overlap`、`enable_single_batch_overlap` 默认 False；`tbo_token_distribution_threshold` 默认 0.48，用于决定两批重叠还是两块重叠（0 禁用两块）：`python/sglang/srt/arg_groups/fields/exec_.py:972-984`。
- `SboFlags` 按后端与硬件选择重叠变体：`enable_dispatch_shared_one_stream_overlap` 仅非 Blackwell；`enable_combine_shared_two_stream_overlap` 在未启用单流且未设置 `SGLANG_BLACKWELL_OVERLAP_SHARED_EXPERTS_OUTSIDE_SBO` 时启用；`enable_combine_down_gemm_two_stream_overlap` 依赖 cutedsl 或非 Blackwell deep_gemm：`python/sglang/srt/batch_overlap/single_batch_overlap.py:29-60`。
- `TboForwardBatchPreparer.prepare` 在 `tbo_split_seq_index` 为空或草稿 worker 时直接跳过；否则计算子批 token 数并准备拆分，必要时走两块拆分：`python/sglang/srt/batch_overlap/two_batch_overlap.py:506-560`。
- 预填充侧 `send_kv_chunk` 与传输计时/发送器队列：`python/sglang/srt/disaggregation/prefill.py:1028-1031`、`python/sglang/srt/disaggregation/prefill.py:1209-1213`。

## 失效模式与反例

- **步时间≈C+K**：检查通信是否真的在独立流启动、计算线程是否让出、事件等待是否放在关键路径；只标记 async 而没有流并行不会重叠。
- **启用后结果漂移**：微批间 KV/状态/中间缓冲隔离被破坏；优先核对投机解码、DCP 与注意力后端的组合约束。
- **SBO 配置变化后崩溃/专家行错误**：实际激活的变体随硬件/后端改变；检查单流/双流开关与共享专家位置环境变量。
- **小收益或负收益**：\(K/C\) 不在适用带，或交接事件开销大于节省；应回退到改算法/减少字节。
- **显存 OOM**：双微批需要双份激活与更大 KV 驻留；在显存紧张时重叠可能得不偿失。

## 未验证项与限制

本卡未运行 TBO/SBO 性能测试，也未引用旧 Wiki 中无硬件/配置条件的百分比；算例参数为假设值。SGLang 的 TBO/SBO 具体收益依赖模型、MoE 后端、硬件代际与批形状，不能外推。

## 相关概念

- [Collective Algorithms](collective-algorithms.md)
- [Interconnect and Network](interconnect-network.md)
- [Microbatch Overlap](../scheduling/microbatch-overlap.md)
- [Chunked Prefill](../scheduling/chunked-prefill.md)
- [Communication Metrics](../observability/communication-metrics.md)
- [Pipeline Parallelism](../parallelism/pipeline-parallelism.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.communication.overlap`（`knowledge/generic/mechanisms/communication/communication-overlap.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
