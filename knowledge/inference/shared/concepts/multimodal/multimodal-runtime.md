---
type: Concept
title: Multimodal Runtime
description: 多模态运行时：编码器/预填充/解码拆分的步时间模型、嵌入交接成本与占位符拼接契约；SGLang v0522 多模态数据结构、编码器 bootstrap/接收器、MMEncoder 与 EncoderScheduler 源码定位。
tags:
- task.design
- topic.model_architecture
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-mm-item
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L362-L400
  locator: python/sglang/srt/managers/schedule_batch.py#L362-L400
  role: primary
- key: sglang-mm-out
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/schedule_batch.py#L572-L615
  locator: python/sglang/srt/managers/schedule_batch.py#L572-L615
  role: primary
- key: sglang-mm-embed
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/mm_utils.py#L409-L467
  locator: python/sglang/srt/managers/mm_utils.py#L409-L467
  role: primary
- key: sglang-tm-init
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L795-L825
  locator: python/sglang/srt/managers/tokenizer_manager.py#L795-L825
  role: primary
- key: sglang-tm-mm
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L1175-L1225
  locator: python/sglang/srt/managers/tokenizer_manager.py#L1175-L1225
  role: primary
- key: sglang-encoder
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/encoder/server.py#L535-L560
  locator: python/sglang/srt/disaggregation/encoder/server.py#L535-L560
  role: primary
- key: sglang-enc-sched
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/encoder/runtime.py#L144-L230
  locator: python/sglang/srt/disaggregation/encoder/runtime.py#L144-L230
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/input_multimodal.py
  role: evidence
  locator: multimodal_runtime
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/multimodal/multimodal-runtime.md
  locator: knowledge/generic/mechanisms/multimodal/multimodal-runtime.md
  role: reference
aliases:
- mechanism.multimodal.runtime
- multimodal scheduling
- encoder-prefill-decode
- EPD
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: mm-runtime-model
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: multimodal_runtime
  note: 编码器/预填充/解码步时间、嵌入字节与交接成本、占位符契约；算例由脚本断言。
- id: mm-sglang-items
  kind: code
  section: 机制与数据契约（SGLang v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-mm-item
  - sglang-mm-out
  - sglang-mm-embed
  - sglang-tm-init
  - sglang-tm-mm
  locator: schedule_batch.py:362-400,572-615; mm_utils.py:409-467; tokenizer_manager.py:795-825,1175-1225
  note: 多模态数据项、嵌入 scatter 与 language-only 远端/本地回退分支可定位。
- id: mm-sglang-encoder
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-encoder
  - sglang-enc-sched
  - derivation
  locator: encoder/server.py:535-560; encoder/runtime.py:144-230
  note: MMEncoder 与 EncoderScheduler 批处理存在；长度不匹配/缓存身份/回退率是边界。
---
## 问题与边界

多模态请求先由视觉/音频编码器把媒体转成嵌入 token，再与文本 token 一起预填充与解码。单体引擎中编码器工作与 LLM 预填充/解码争用设备或串行，步时间受各阶段叠加影响；把编码器分离到独立池可让两阶段并行，但引入嵌入交接、第二故障域与缓存一致性（消费方必须知道哪些嵌入/哈希已存在）。本卡给出步时间与交接模型、占位符数据契约，并定位固定版本 SGLang 的多模态运行时。

## 第一性原理与公式

设单请求编码器工作量 \(E\)、LLM 预填充 \(P\)、解码 \(D\)。单体批步时间近似：

\[
T_{mono}\approx \max(E+P,\ D)\quad(\text{或编码器串行时的 }E+P)
\]

分离后编码器池耗时 \(E/R_{enc}\)（并行度/批处理），LLM 池为 \(P+D\)；当 \(E/R_{enc}+T_{transfer}(E_{emb})<E/R_{llm}\) 或分离使编码器/LLM 并行且负载均衡时划算。嵌入大小：

\[
EmbBytes=E_{tokens}\cdot h\cdot b
\]

通常远小于原始媒体字节，因此传输相对重新编码便宜；但若媒体小、请求少或编码器与 LLM 必须共享同一模型（如联合端到端多模态模型），分离无收益且有额外 RTT 与运维成本。正确性要求：消费者占位符数量与编码器输出 token 数严格匹配（在拼接处失败而非静默截断）；缓存键包含模型与处理器指纹及版本，否则升级后复用陈旧嵌入。

## 数值算例

设 \(E=80\) ms、\(P=120\) ms、\(D=20\) ms：单体串行步时间 \(E+P=200\) ms（并行使 \(\max(E+P,D)=200\) ms）；分离后 LLM 池 \(P+D=140\) ms，若编码器池能并行处理则整体由负载较大侧决定。嵌入交接示例 1024 个嵌入 token、隐藏 4096、bf16：\(1024\times4096\times2=8\) MiB；假设 25 GB/s 传输 0.336 ms 加 1 ms RTT 共约 1.336 ms，远小于编码器 80 ms，说明平衡负载下交接不是主要成本。若消费端占位符为 1024 而编码器输出 1000，拼接必须报错。数值由 `input_multimodal.py::multimodal_runtime` 断言核对（假设参数）。

## 机制与数据契约（SGLang v0522）

固定提交 `dab23465`：

- 多模态数据项 `MultimodalDataItem` 表示单个媒体输入（一图、一视频或一音频），含 modality、format、feature、precomputed_embeddings、model_specific_data 等；`MultimodalProcessorOutput` 汇总 `mm_items` 与各模态 token/起止 id：`python/sglang/srt/managers/schedule_batch.py:362-400`、`python/sglang/srt/managers/schedule_batch.py:572-615`。
- 嵌入 scatter/填充：`embed_mm_inputs` 按 `Modality` 分派嵌入函数并把嵌入写入占位符位置（`mm_utils.py` 含 padding pattern 与 `_scatter_mm_embedding`）：`python/sglang/srt/managers/mm_utils.py:409-467`。
- language-only 模式初始化：TokenizerManager 创建 `EncoderBootstrapServer` 与共享可变 `encoder_urls` 列表（预填静态 `--encoder-urls`，动态注册追加/移除），并创建 `mm_receiver`：`python/sglang/srt/managers/tokenizer_manager.py:795-825`。
- 请求处理分支：`language_only` 且后端为 `zmq_to_tokenizer` 时等待 `mm_receiver.recv_mm_data`；无嵌入时记录告警并回退本地 `mm_processor.process_mm_data_async`；`zmq_to_scheduler`/`mooncake` 且未派发编码器（如单图）时也可本地预处理：`python/sglang/srt/managers/tokenizer_manager.py:1175-1225`。
- `MMEncoder` 在编码器角色内以独立分布式世界运行（初始化读取 `encoder_transfer_backend` 决定 mooncake/ZMQ）：`python/sglang/srt/disaggregation/encoder/server.py:535-560`；`EncoderScheduler` 合并并发 `/encode` 请求、按 `max_batch_size` 取批并按模态分组：`python/sglang/srt/disaggregation/encoder/runtime.py:144-230`。

## 失效模式与反例

- **编码器池空闲但 TTFT 高**：自适应分派关闭或请求都是单图走本地；检查 EPD dispatch 指标与路由条件，而不是只调编码器批大小。
- **嵌入长度不匹配**：占位符数量与编码器输出不一致；必须在拼接处显式报错，不能截断或补零。
- **模型/处理器升级后复用旧嵌入**：缓存身份键漏了处理器指纹或版本；部署时失效缓存。
- **缓存 miss 风暴**：重启/淘汰后大量请求同时落到编码器；需预热或限流，而非只扩编码器。
- **language-only 回退本地导致行为不一致**：接收超时/未派发时本地处理，产生告警；监控回退率避免误以为始终走远端编码器。
- **多模态 token 预算失控**：高分辨率/视频展开大量 token 挤占上下文与 KV；应在预处理阶段限制分辨率/帧数或使用 token 压缩（如冗余帧剪枝），并核对总 token 上限。

## 未验证项与限制

本卡未运行多模态端到端基准，数值为假设参数推导；不同模型处理器（图像/视频/音频/联合模型）的展开规则与窗口不同。旧 Wiki 引用的 `modality.py` 在固定树不存在（`Modality` 在其他模块），`mm_utils` 行号也有漂移；以本卡固定提交定位为准。源码头提及的特定模型 DP/批策略未逐项验证。

## 相关概念

- [Audio Serving](audio-serving.md)
- [Multimodal Preprocess](../request-frontend/multimodal-preprocess.md)
- [Encoder-Prefill-Decode Disaggregation](../disaggregation/epd.md)
- [Attention Architectures](../attention/attention-architectures.md)
- [Prefix Cache and Radix Tree](../kv-cache-state/prefix-cache.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.multimodal.runtime`（`knowledge/generic/mechanisms/multimodal/multimodal-runtime.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
