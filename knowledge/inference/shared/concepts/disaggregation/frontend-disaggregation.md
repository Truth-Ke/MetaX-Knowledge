---
type: Concept
title: Frontend Disaggregation
description: 前端分离：render/tokenize 与 derender/parse 从引擎 CPU 剥离、token-in/token-out 契约与网络跳代价；SGLang v0522 tokenizer/detokenizer worker 参数、多 worker 路由与 skip_tokenizer_init 源码定位。
tags:
- task.design
- topic.architecture
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-serving-fields
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/serving.py#L50-L60
  locator: python/sglang/srt/arg_groups/fields/serving.py#L50-L60
  role: primary
- key: sglang-detok-router
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/engine.py#L1045-L1075
  locator: python/sglang/srt/entrypoints/engine.py#L1045-L1075
  role: primary
- key: sglang-http-workers
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L2556-L2612
  locator: python/sglang/srt/entrypoints/http_server.py#L2556-L2612
  role: primary
- key: sglang-skip-tok
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L2320-L2355
  locator: python/sglang/srt/entrypoints/http_server.py#L2320-L2355
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/disaggregation.py
  role: evidence
  locator: frontend_disaggregation
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/mechanisms/disaggregation/frontend-disaggregation.md
  locator: knowledge/generic/mechanisms/disaggregation/frontend-disaggregation.md
  role: reference
aliases:
- mechanism.disaggregation.frontend
- render tier
- derender tier
- token-in token-out
- CPU frontend
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: frontend-cpu-model
  kind: doc
  section: 第一性原理与公式
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: frontend_disaggregation
  note: CPU 利用率分解、token-in 契约与网络跳成本；算例由脚本断言。
- id: frontend-sglang-workers
  kind: code
  section: SGLang 源码定位（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-serving-fields
  - sglang-detok-router
  - sglang-http-workers
  - sglang-skip-tok
  locator: fields/serving.py:50-60; engine.py:1045-1075; http_server.py:2320-2355,2556-2612
  note: tokenizer/detokenizer worker 参数、多 detokenizer 路由、多 tokenizer HTTP worker 与 skip_tokenizer_init/input_ids 路径可定位。
- id: frontend-failure
  kind: doc
  section: 失效模式与反例
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: frontend_disaggregation
  note: 重复渲染/分词、参数不一致、低负载负收益与前端瓶颈是边界。
---
## 问题与边界

聊天模板渲染、分词、多模态预处理（render）与反分词、解析（derender）都在 CPU 上执行。高 QPS 或长提示/多模态下，这些 CPU 工作会推迟引擎调度与每步发射，表现为 GPU 空闲而队列增长。前端分离把 render/derender 放到独立 CPU 副本，引擎只接收 token 并返回 token。但接口必须是 **token-in / token-out**：若引擎再渲染或重分词，拆分只是复制工作并增加一次网络跳。本卡给出 CPU 预算模型、契约与 SGLang v0522 的前端 worker 与纯 token 模式定位。

## 第一性原理与公式

设单请求 render 代价 \(R\)、derender 代价 \(D\)、模型侧调度/发射 CPU 代价 \(S\)，到达率 \(\lambda\)：

- 同机：引擎相关 CPU 占比 \(\rho_{colocated}=\lambda(R+D+S)/C_{engine}\)。
- 前端分离：引擎 CPU 占比 \(\rho_{split}=\lambda S/C_{engine}\)，但每请求增加网络跳与序列化开销 \(t_{hop}\) 到 TTFT/E2E。

当 \(\rho_{colocated}\) 接近或超过 1 时，排队延迟使 GPU 步间出现气泡；前端分离通过把 \(R+D\) 移到可横向扩展的 CPU 池来恢复引擎余量。代价是 \(t_{hop}\) 固定增加与 token 序列化体积（提示 token id 列表 \(O(P)\)）。对短请求/低 QPS，\(\rho_{colocated}\ll1\)，拆分只增加跳数与运维复杂度，通常不划算。**token-in 契约**还要求输出模式/采样参数由前端显式传递，不能在引擎端重新套用不同的默认模板或参数导致前后端不一致。

## 数值算例

设 \(R=15\) ms、\(D=5\) ms、QPS \(\lambda=20\)：同机每 wall 秒需要 \(20\times20=400\) ms CPU 做 render/derender；若引擎可用于调度/发射的 CPU 预算为 500 ms/s，则占用率 80%，接近抖动区。分离后这 400 ms 移到前端池，引擎只保留调度，但每请求多一次往返网络跳示例 2 ms（输入+输出各 1 ms）。因此只有在引擎 CPU 排队延迟超过约 2 ms 时拆分才净赚；低 QPS 下 80% 占用变为例如 8% 就不值得。数值由 `disaggregation.py::frontend_disaggregation` 断言核对（假设参数）。

## 机制与边界

- **进程边界**：SGLang 即使单 worker 也把 tokenizer manager 与 detokenizer manager 放在独立于调度器 TP worker 的进程；多个 tokenizer worker 共享对调度器的 ZMQ 输入，多 detokenizer worker 各持私有 IPC 套接字并由 `MultiDetokenizerRouter` 从原 IPC 名分发。这允许前端重启/扩展而不重载权重，但不自动等于跨节点 CPU 池。
- **纯 token 模式**：`--skip-tokenizer-init` 跳过初始化 tokenizer，请求必须带 `input_ids`；HTTP `/generate` 支持 `input_ids` 输入，多模态特征可经共享内存传给 tokenizer worker。输出侧可由服务端返回 token id 由前端反分词（需检查 `output_mode` 等设置），确保引擎不重复渲染/分词。
- **参数一致性**：render 与 generate 对采样参数、停止条件或模板版本必须一致；否则前后端各自理解语义会造成截断/解析差异。
- **路由层**：独立 Rust gateway（sgl-router）属于请求路由层，不等同于引擎内 tokenizer/detokenizer 拆分；两者可叠加但职责不同。
- **容量规划**：前端池按 \(R+D\) CPU 秒/请求与序列化带宽扩容；引擎池按 GPU 与调度 CPU 规划。两侧解耦后需监控跳数延迟与前端队列。

## SGLang 源码定位（v0522）

固定提交 `dab23465`：

- 服务参数 `tokenizer_worker_num`（默认 1）、`detokenizer_worker_num`（默认 1）、`skip_tokenizer_init`（默认 False）：`python/sglang/srt/arg_groups/fields/serving.py:50-60`。
- 多 detokenizer worker：当 `detokenizer_worker_num>1` 时每个 worker 私有 IPC 套接字，由 `MultiDetokenizerRouter` 持有原 IPC 名并分发；单 worker 时为单进程监听：`python/sglang/srt/entrypoints/engine.py:1045-1075`。
- 多 tokenizer worker 的 HTTP 启动：单 worker 用嵌入式 Granian，>1 时以 `workers=tokenizer_worker_num` 启动并共享调度器输入：`python/sglang/srt/entrypoints/http_server.py:2556-2612`。
- 纯 token/跳过 tokenizer 的请求处理分支：`python/sglang/srt/entrypoints/http_server.py:2320-2355`。

## 失效模式与反例

- **拆分后引擎 CPU 仍饱和**：引擎仍在渲染/分词或重复套模板；确认接收 `input_ids`、开启 `skip_tokenizer_init` 且输出侧由前端处理。
- **前后端采样参数不一致**：如温度/停止词/模板只在 render 设置而 generate 未透传；检查参数透传与版本一致性。
- **短请求/低 QPS 拆分变慢**：网络跳与序列化开销大于省下的 CPU；按利用率模型评估后再切分。
- **前端队列成为新瓶颈**：CPU 池未按提示长度/多模态预处理成本扩容；监控前端排队而非只看 GPU。
- **多 detokenizer 输出乱序/丢失**：路由分发与请求 rid 映射错误；检查 MultiDetokenizerRouter 与 IPC 套接字映射。
- **把 gateway 当引擎内前端拆分**：sgl-router 只做路由，不消除引擎内 tokenizer 工作；需要分别配置。

## 未验证项与限制

本卡未运行前端 CPU profile 或吞吐测试，数值示例为假设值。固定树未显示跨节点 scale-out render/derender 的完整协议（旧 Wiki 提到的 vLLM scale_out 路径未在本地核验）；因此不声称 SGLang 具备独立 render/derender 服务完整实现，只确认其前端 worker 进程化与纯 token 入口。

## 相关概念

- [Request Routing](../routing-control-plane/request-routing.md)
- [CPU Scheduler Path](../request-frontend/cpu-scheduler-path.md)
- [Chat Template and Tokenization](../request-frontend/chat-template-tokenization.md)
- [Postprocess Parsing](../request-frontend/postprocess-parsing.md)
- [End-to-End Metrics](../observability/end-to-end-metrics.md)
- [Multimodal Preprocess](../request-frontend/multimodal-preprocess.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.disaggregation.frontend`（`knowledge/generic/mechanisms/disaggregation/frontend-disaggregation.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`；本卡为基于固定源码与推导的新写综合）。
