---
type: Concept
title: Encoder-Prefill-Decode Disaggregation
description: Encoder-Prefill-Decode 分离：嵌入交接字节/时延与编码器收益边界、动态发现/自适应分派；SGLang v0522 encoder_only/language_only、传输后端、MMEncoder/MMReceiver 源码定位。
tags:
- task.design
- topic.model_serving
- topic.model_architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-epd-fields
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/disagg.py#L129-L166
  locator: python/sglang/srt/arg_groups/fields/disagg.py#L129-L166
  role: primary
- key: sglang-encoder-server
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/encoder/server.py#L535-L560
  locator: python/sglang/srt/disaggregation/encoder/server.py#L535-L560
  role: primary
- key: sglang-encode-request
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/encoder/server.py#L2286-L2300
  locator: python/sglang/srt/disaggregation/encoder/server.py#L2286-L2300
  role: primary
- key: sglang-receiver-base
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/encoder/receiver.py#L1867-L1915
  locator: python/sglang/srt/disaggregation/encoder/receiver.py#L1867-L1915
  role: primary
- key: sglang-receiver-http
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/encoder/receiver.py#L2671-L2700
  locator: python/sglang/srt/disaggregation/encoder/receiver.py#L2671-L2700
  role: primary
- key: sglang-receiver-grpc
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/encoder/receiver.py#L2804-L2830
  locator: python/sglang/srt/disaggregation/encoder/receiver.py#L2804-L2830
  role: primary
- key: sglang-grpc
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/encoder/grpc_server.py#L102-L170
  locator: python/sglang/srt/disaggregation/encoder/grpc_server.py#L102-L170
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/disaggregation.py
  role: evidence
  locator: epd
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/disaggregation/epd.md
  locator: knowledge/generic/mechanisms/disaggregation/epd.md
  role: reference
aliases:
- mechanism.disaggregation.epd
- EPD
- disaggregated encoder
- EC transfer
- encoder disaggregation
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: epd-cost-model
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: epd
  note: 嵌入字节/交接时延与 EPD 收益边界；算例由脚本断言。
- id: epd-sglang-roles
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-epd-fields
  - sglang-encoder-server
  - sglang-encode-request
  - sglang-receiver-base
  - sglang-receiver-http
  - sglang-receiver-grpc
  - sglang-grpc
  locator: fields/disagg.py:129-166; encoder/server.py:535-560,2286-2300; encoder/receiver.py:1867-1915,2671-2700,2804-2830; encoder/grpc_server.py:102-170
  note: encoder-only/language-only 参数、MMEncoder 与按后端分派的 MMReceiver 路径可定位。
- id: epd-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: epd
  note: 重复编码、TCP 回退、文本干扰与 RTT 主导是边界。
---
## 问题与边界

多模态请求的编码器（视觉/音频塔）产出嵌入 token 再进入语言模型预填充与解码。EPD 将编码器独立为 `encoder-only` 角色、语言模型为 `language-only`+预填充/解码，适合编码器计算突发、编码器与 LLM 需要不同并行度、或嵌入可跨请求复用的场景。若嵌入交接（字节/带宽 + 固定 RTT）超过编码器独立带来的收益，或媒体很小、RTT 主导，EPD 反而增加 TTFT。本卡推导收益边界并定位 SGLang v0522 实现。

## 第一性原理与公式

设媒体经编码器产生 \(E\) 个嵌入 token、隐藏维 \(h\)、每元素 \(d\) 字节：

\[
EmbBytes=E\cdot h\cdot d,\qquad T_{handoff}=T_{rtt}+\frac{EmbBytes}{B}
\]

对比同机部署：若编码器在 LLM 同进程会抢占资源/串行阻塞，则独立后 LLM 侧收益约等于被移除的编码器时段；EPD 净收益大致为

\[
\Delta \approx T_{encoder\_saved}-T_{handoff}-T_{dup}
\]

其中 \(T_{dup}\) 是重复预处理/哈希计算或未命中缓存的代价。\(E\) 随分辨率/帧数/音频时长增大；高分辨率图像或视频使嵌入字节与传输项迅速上升，而编码器计算也上升——需要按实际 \(E\) 与编码器 FLOPs 比较；小媒体时 \(T_{rtt}\) 固定项主导，独立化往往不划算。若启用嵌入缓存（按预处理/媒体哈希复用），命中时跳过编码器与传输，收益结构改变。

## 数值算例

取 \(E=1024,h=4096,\text{bf16}\)（\(d=2\)）：嵌入字节 \(1024\times4096\times2=8\) MiB；假设 25 GB/s 传输 0.3355 ms，加 1 ms RTT 约 1.3355 ms。若独立编码器消除同机 40 ms 阻塞且无重复预处理，净收益显著；若媒体仅 \(E=64\)（512 KiB），传输 0.021 ms +1 ms RTT ≈1.021 ms，此时任何小于约 1 ms 的编码器节省都会被 RTT 吞掉。由 `disaggregation.py::epd` 断言核对（假设参数，非实测）。

## 机制与边界

- **角色**：`--encoder-only` 跑编码器；`--language-only` 跑 LLM 并从 `--encoder-urls` 取嵌入；两者独立进程/节点。注意 `--language-model-only` 是跳过编码器且拒绝多模态请求的独立模式，**不是** EPD。
- **传输后端**：`encoder_transfer_backend=auto` 按模型/TP 解析（旧 Wiki 记载 Kimi-K3/K3.1 且 TP>1 时选 `zmq_to_tokenizer`，否则 `zmq_to_scheduler`）；`mooncake` 为 GPU-to-GPU 传输路径（源码头另注明特定 XPU 用 Level-Zero IPC）。嵌入可在 tokenizer 或 scheduler 侧接收，取决于后端。
- **动态发现**：`--encoder-bootstrap-port`（默认 8997）在 language-only 的 tokenizer manager 中托管 `EncoderBootstrapServer`；编码器启动时用 `--encoder-register-urls` 注册 URL，接收方看到动态增长的列表，无需重启即可扩缩编码器。
- **自适应分派**：开启后多图请求送到编码器，单图请求本地处理，避免为小负载付出交接固定成本。
- **全局缓存**：编码器侧可启用嵌入全局缓存（如 Mooncake 支持），把相同媒体/哈希的嵌入跨请求复用；未命中仍走正常编码+传输。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- EPD 参数：`encoder_only`、`language_only`（含 `language_model_only` 区别说明）、`encoder_transfer_backend`、`encoder_urls`、`encoder_bootstrap_port`、`encoder_register_urls`、`enable_adaptive_dispatch_to_encoder`：`python/sglang/srt/arg_groups/fields/disagg.py:129-166`。
- 编码器 `MMEncoder`（初始化读取 `encoder_transfer_backend`，决定是否 mooncake）：`python/sglang/srt/disaggregation/encoder/server.py:535-560`；`encode_request` 入口：`python/sglang/srt/disaggregation/encoder/server.py:2286-2300`。
- 接收侧 `MMReceiverBase` 依据后端选择 ZMQ/HTTP/gRPC 路径，并持有动态 `encode_urls`（来自 bootstrap server 或静态快照）：`python/sglang/srt/disaggregation/encoder/receiver.py:1867-1915`；HTTP/gRPC 子类：`python/sglang/srt/disaggregation/encoder/receiver.py:2671-2700`、`python/sglang/srt/disaggregation/encoder/receiver.py:2804-2830`。
- gRPC 编码器服务按后端分支返回 mooncake / `zmq_to_scheduler` / `zmq_to_tokenizer` 响应：`python/sglang/srt/disaggregation/encoder/grpc_server.py:102-170`。

## 失效模式与反例

- **消费端仍重算编码器**：媒体哈希/预处理路径不一致导致缓存或去重未命中；核对 `mm_hash` 生成与请求刀模一致。
- **嵌入传输走 TCP 而非 RDMA**：后端选择或 NIC 映射错误；检查 `encoder_transfer_backend` 与设备配置。
- **编码器突发拖高纯文本 TTFT**：文本请求未绕过编码器或代理未按模态路由；检查自适应分派与路由。
- **小媒体/低负载开 EPD 变慢**：RTT 与交接开销超过编码器隔离收益；按上式估算并考虑同机回收/本地编码。
- **动态发现列表陈旧**：编码器注册/注销未同步到接收方（`encode_urls` 共享列表需由 bootstrap 维护）；检查注册 URL 与生命周期。
- **误把 language-model-only 当 EPD**：该模式不加载编码器并拒绝多模态；EPD 需 language-only 且配置 encoder-urls。

## 未验证项与限制

本卡未运行 EPD 部署或 gRPC/Mooncake 传输测试，数值为假设参数推导。源码头提到的特定模型/硬件传输分支未在本卡逐项验证；vLLM 行号未在本地固定源码核验，不纳入证据。

## 相关概念

- [Prefill/Decode Disaggregation](pd-disaggregation.md)
- [Multimodal Preprocess](../request-frontend/multimodal-preprocess.md)
- [Vision Serving](../multimodal/vision-serving.md)
- [KV Handoff](kv-handoff.md)
- [Multimodal Runtime](../multimodal/multimodal-runtime.md)
- [End-to-End Metrics](../observability/end-to-end-metrics.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.disaggregation.epd`（`knowledge/generic/mechanisms/disaggregation/epd.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
