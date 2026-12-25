---
type: Concept
title: Communication Cost
description: 通信代价基础：集合通信延迟/字节项、环 all-reduce 与消息大小交叉点、Little 定律与 TP 扩展的临界路径；附 SGLang v0522 all-reduce 分派条件源码定位。
tags:
- task.design
- topic.parallelism
- topic.performance
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-parallel-state
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/parallel_state.py#L694-L810
  locator: python/sglang/srt/distributed/parallel_state.py#L694-L810
  role: primary
- key: sglang-comm-op
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/communication_op.py#L23-L26
  locator: python/sglang/srt/distributed/communication_op.py#L23-L26
  role: primary
- key: sglang-custom-ar
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/device_communicators/custom_all_reduce.py#L260-L282
  locator: python/sglang/srt/distributed/device_communicators/custom_all_reduce.py#L260-L282
  role: primary
- key: sglang-mscclpp
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/device_communicators/pymscclpp.py#L1139-L1158
  locator: python/sglang/srt/distributed/device_communicators/pymscclpp.py#L1139-L1158
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/fundamentals.py
  role: evidence
  locator: communication_cost_top
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/concepts/communication-cost.md
  locator: knowledge/generic/concepts/communication-cost.md
  role: reference
aliases:
- mechanism.fundamentals.communication-cost
- collective cost model
- all-reduce bytes
- interconnect cost
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: commcost-ring-crossover
  kind: doc
  section: 第一性原理与公式推导
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: communication_cost_top
  note: 环集合通信延迟/字节项、消息交叉点与临界路径推导；数值算例由脚本断言。
- id: commcost-sglang-dispatch
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-parallel-state
  - sglang-comm-op
  - sglang-custom-ar
  - sglang-mscclpp
  locator: parallel_state.py:694-810; custom_all_reduce.py:260-282; pymscclpp.py:1139-1158
  note: all-reduce 后端分派受连续性、对齐、世界大小、dtype 与图阶段等条件门控，不满足时回退。
- id: commcost-failure-boundary
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  - sglang-custom-ar
  locator: communication_cost_top; custom_all_reduce.py:260-282
  note: K>=C、SM 争用、对齐/拓扑回退与字节漏计是模型失效的边界。
---
## 问题与边界

把张量并行从 1 张卡扩到 2 张或 8 张卡，常见现象是：每 token 计算量按 \(N\) 下降，但解码 TPOT 反而变差，或吞吐在 SM 空闲时仍平台化。原因是每层末尾的集合通信延迟在解码小批次时暴露在临界路径上。本卡建立"延迟项 + 字节项"的一阶通信代价模型、消息大小交叉点与重叠修正；不声明任何真实互联的带宽/延迟数值。

## 第一性原理与公式推导

设集合通信组大小 \(N\)，每 rank 消息大小 \(S\) 字节，单链路有效带宽 \(B\)，单次消息启动延迟 \(\alpha\)。环（ring）算法：

- **Ring all-reduce**：每 rank 发送/接收 \(2(N-1)/N\cdot S\) 字节，步数 \(2(N-1)\)：
\[
T_{AR}^{ring}\approx 2(N-1)\alpha+\frac{2(N-1)}{N}\frac{S}{B}
\]
- **Ring all-gather 或 reduce-scatter**：\(\frac{N-1}{N}S\) 字节、\(N-1\) 步。
- **All-to-all（满 bisection 网络）**：每 rank 收发约 \(\frac{N-1}{N}S\)，步数 \(N-1\)。
- **树/递归倍增**：轮数 \(O(\log N)\)，带宽项在根处集中；小消息受 \(\alpha\) 支配时更优，大消息带宽受限时可能不如环。

**延迟/字节交叉点**：令两项相等得
\[
S^*=\frac{\alpha\cdot rounds}{bytes\_coeff/B}
\]
当 \(S<S^*\)，启动延迟占主导，优化方向是减少轮数（one-shot/two-shot、tree、融合）；当 \(S>S^*\)，带宽占主导，优化方向是减少每轮字节（更优算法、压缩、避免冗余复制）。

**临界路径**：Transformer 每层典型有两次 all-reduce（注意力输出投影后与 MLP 下投影后）。若每层计算 \(C_{layer}\)、单次集合通信 \(T_{AR}\)，解码步满足
\[
T_{step}\ge L\cdot\max(C_{layer},2T_{AR})^{(\text{完美重叠})}\quad\text{或}\quad L\cdot(C_{layer}+2T_{AR})^{(\text{无重叠})}
\]
在 \(N\) 增大时 \(C_{layer}\propto 1/N\)，而 \(T_{AR}\) 至少含 \(2(N-1)\alpha\) 的延迟项不随 \(S/N\) 缩小；存在临界 \(N\) 使继续扩 TP 不再提速。

**拓扑与排队修正**：跨节点组的 \(B\) 取最慢跳，且每跳增加延迟；多请求共享 NIC/集合通信时有效带宽被并发分摊，额外项是排队延迟而非传输时间。SM 参与的集合通信内核还会占用计算资源：若计算减速因子 \(c_{sm}\)，重叠后为 \(\max(C(1+c_{sm}),K)\)。

## 数值算例

设 bf16 激活 hidden=4096，单 token 消息 \(S=4096\times2=8192\) B，TP=8，假设（仅供算例的）链路 \(B=200\) GB/s、\(\alpha=2\) us：

- Ring all-reduce：步数 \(2(8-1)=14\)，每 rank 字节 \(2\times7/8\times8192=14336\) B；
\[
T=14\times2\text{ us}+14336/200\text{ GB/s}=28.0717\text{ us}
\]
- 交叉点 \(S^*=2\text{ us}\times14\times200\text{ GB/s}/(1.75)=3.20\) MB。8192 B 远小于交叉点，延迟项 28 us 占 99.7%；把消息翻倍到 16384 B，\(T=28.1434\) us，仅增 0.0717 us。
- 每层 2 次 all-reduce 得 56.1434 us；32 层仅这一项理想相加为 1.7966 ms。若 TP 从 8 降到 1，计算变慢但这一通信项消失——这正是小 batch 解码扩展 TP 失效的机制。
- Little 定律：8 req/s、平均在途 2.5 s → 20 个并发请求；并发提高会加长共享链路排队。

以上由 `fundamentals.py::communication_cost_top` 断言核对。参数是假设值，不代表任何具体 GPU/NVLink/InfiniBand 规格。

## 机制与优化杠杆

- 减少轮数：小消息用 one-shot/two-shot、树或对称内存直写；大消息用环或两级层次算法。
- 减少字节：融合 all-reduce+norm/量化、避免额外 HBM 拷贝、压缩通信、把 KV/量化数据按实际传输格式计数。
- 降低暴露：把通信与计算重叠；但若 \(K\ge C\)，通信本身成为瓶颈，重叠无法把步时间压到 \(K\) 以下。
- 按规模/拓扑门控：运行时在多种后端间分派；任何分派表都必须把对齐、连续性、dtype、世界大小、图捕获阶段等保护条件计入。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- `GroupCoordinator.all_reduce` 统一分派：world_size=1 直接返回；CPU 走共享内存 allreduce 或 `torch.distributed`；编译器跟踪态下对 FlashInfer/自定义算子采用不透明 custom op，避免对符号维度 guard 导致重复编译；非编译路径按 PyMscclpp、custom AR、对称内存、FlashInfer、outplace/inplace 等条件选择。`python/sglang/srt/distributed/parallel_state.py:694-810`。
- 对外入口 `tensor_model_parallel_all_reduce` 只是薄封装，策略在 `GroupCoordinator`：`python/sglang/srt/distributed/communication_op.py:23-26`。
- 传统 `CustomAllreduce.should_custom_ar` 要求：未禁用、输入字节数为 16 的倍数、弱连续、world_size=2 或全 NVLink、且大小不超过 `max_size`；不满足时回退。`python/sglang/srt/distributed/device_communicators/custom_all_reduce.py:260-282`。
- `PyMscclppCommunicator.should_mscclpp_allreduce` 要求：支持的世界大小、弱连续、约简为 SUM、存在匹配字节大小的调优配置且支持该 dtype，并且不处于分段 CUDA graph 的编译/捕获/重放或 torch.compile warmup 阶段。`python/sglang/srt/distributed/device_communicators/pymscclpp.py:1139-1158`。

这些条件解释了常见现象：形状/对齐不满足时不会报错而是静默回退到另一后端，性能表现因此改变。

## 失效模式与反例

- **TP=2 比 TP=1 更慢（小 batch）**：通信延迟暴露；先比较消息大小与交叉点 \(S^*\)，再看是否退回到较慢的默认集合通信。
- **自定义 all-reduce 未启用**：dtype 不支持、字节非 16 对齐、张量非弱连续、非全 NVLink 且 world_size>2、或大小超 `max_size` 都会使 `should_custom_ar` 返回 False。
- **启用新后端后挂起**：图捕获/分段编译阶段、跨节点组或不支持的约简类型可能走了未覆盖路径；核对上述 guard。
- **重叠未提速**：计算 \(K/C\)；若 \(K\ge C\) 则通信仍是临界项，或集合通信占用 SM 使计算变慢（\(c_{sm}\) 项），需实测验证而非假设完美重叠。
- **带宽项算错**：只按有效载荷字节计算会漏掉副本因子、填充、状态/辅助数据；跨节点时用单链路峰值带宽会高估。

## 未验证项与限制

所有数值为示例推导，未在真实设备测集合通信延迟或 SM 争用；交叉点与临界 \(N\) 依赖实际拓扑、消息形状、算法与并发队列，应由现场微基准标定。旧 Wiki 中 vLLM 实现引用未在本地固定源码核验，本卡不作为证据。

## 相关概念

- [Communication Primitives](communication/communication-primitives.md)
- [Collective Algorithms](communication/collective-algorithms.md)
- [Interconnect and Network](communication/interconnect-network.md)
- [Communication Metrics](observability/communication-metrics.md)
- [Communication/Compute Overlap](communication/communication-overlap.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.fundamentals.communication-cost`（`knowledge/generic/concepts/communication-cost.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
