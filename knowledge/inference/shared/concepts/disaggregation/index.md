# 解耦部署（Disaggregation）

<!-- BEGIN MANAGED NAVIGATION -->
本主题梳理预填充与解码分离及其 KV 交接、传输优化、多轮与多阶段服务，以及注意力和 FFN、编码器等解耦形态。

> 状态（含子目录）：稳定版（stable）8 张 · 草稿（draft）0 张 · 已废弃（deprecated）0 张。

## 主题导航

### P/D 分离与 KV 交接

#### 稳定版（stable）
- [Prefill/Decode Disaggregation](pd-disaggregation.md)
- [KV Handoff](kv-handoff.md)
- [P/D Transfer Optimization](pd-transfer-optimization.md)

### 多轮、多阶段与前端解耦

#### 稳定版（stable）
- [Multi-turn P/D](multiturn-pd.md)
- [Multi-stage Serving](multistage-serving.md)
- [Frontend Disaggregation](frontend-disaggregation.md)

### 层内与模态解耦

#### 稳定版（stable）
- [Attention/FFN Disaggregation](afd.md)
- [Encoder-Prefill-Decode Disaggregation](epd.md)
<!-- END MANAGED NAVIGATION -->

<!-- BEGIN GENERATED INDEX -->
## 子目录

- （无）

## 直属知识卡

- [Attention/FFN Disaggregation](afd.md) — Attention/FFN 分离（AFD）概念分析：A/F 并发与隐状态交接代价模型、decode 延迟受限与 prefill 带宽受限边界；明确固定 SGLang v0522 树未提供原生 AFD 运行时，仅列出最近合同/原语。 (`inference/shared/concepts/disaggregation/afd`, stable)
- [Encoder-Prefill-Decode Disaggregation](epd.md) — Encoder-Prefill-Decode 分离：嵌入交接字节/时延与编码器收益边界、动态发现/自适应分派；SGLang v0522 encoder_only/language_only、传输后端、MMEncoder/MMReceiver 源码定位。 (`inference/shared/concepts/disaggregation/epd`, stable)
- [Frontend Disaggregation](frontend-disaggregation.md) — 前端分离：render/tokenize 与 derender/parse 从引擎 CPU 剥离、token-in/token-out 契约与网络跳代价；SGLang v0522 tokenizer/detokenizer worker 参数、多 worker 路由与 skip_tokenizer_init 源码定位。 (`inference/shared/concepts/disaggregation/frontend-disaggregation`, stable)
- [KV Handoff](kv-handoff.md) — KV 交接：字节公式（MHA/MLA、TP 与副本因子）、握手/分配/提交/完成延迟分解与小提示 RTT 主导边界；SGLang v0522 KVPoll、bootstrap 发送页、元数据缓冲与完成/失败处理源码定位。 (`inference/shared/concepts/disaggregation/kv-handoff`, stable)
- [Multi-stage Serving](multistage-serving.md) — 多阶段服务：串行/流水吞吐公式、单请求延迟不降边界与阶段瓶颈/显存拆分；SGLang v0522 扩散分离角色（server/encoder/denoiser/decoder）、启动校验与协调器快慢路径源码定位。 (`inference/shared/concepts/disaggregation/multistage-serving`, stable)
- [Multi-turn P/D](multiturn-pd.md) — 多轮 P/D：历史复用收益 H/(H+N)、保留/回传/共享缓存三种路径与失效边界；SGLang v0522 decode radix cache、增量后缀发送、offload 与角色切换源码定位。 (`inference/shared/concepts/disaggregation/multiturn-pd`, stable)
- [Prefill/Decode Disaggregation](pd-disaggregation.md) — Prefill/Decode 分离：两池代价模型、交接固定开销与干扰收益盈亏平衡、decode 准入策略；SGLang v0522 模式/策略字段、bootstrap 发送页计算与 inflight 队列源码定位。 (`inference/shared/concepts/disaggregation/pd-disaggregation`, stable)
- [P/D Transfer Optimization](pd-transfer-optimization.md) — P/D 传输优化：请求数项/字节项/散射聚集分解、staging 合并与小页请求计数、前缀增量传输；SGLang v0522 staging、decode 前缀与 prefill 后缀页计算、DCP pack 源码定位。 (`inference/shared/concepts/disaggregation/pd-transfer-optimization`, stable)
<!-- END GENERATED INDEX -->
