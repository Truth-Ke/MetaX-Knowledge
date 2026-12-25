---
type: Concept
title: Inference Request Lifecycle
description: 推理请求从入口到流式输出的端到端生命周期：延迟可加分解、Little 定律、进程边界所有权不变量，以及 SGLang v0522 的入口/分词/调度/反分词源码定位与诊断边界。
tags:
- task.design
- topic.architecture
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: sglang-http
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L918-L975
  locator: python/sglang/srt/entrypoints/http_server.py#L918-L975
  role: primary
- key: sglang-tokenizer
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L896-L955
  locator: python/sglang/srt/managers/tokenizer_manager.py#L896-L955
  role: primary
- key: sglang-tokenize
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L1097-L1135
  locator: python/sglang/srt/managers/tokenizer_manager.py#L1097-L1135
  role: primary
- key: sglang-send
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L1769-L1805
  locator: python/sglang/srt/managers/tokenizer_manager.py#L1769-L1805
  role: primary
- key: sglang-scheduler
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L1941-L2010
  locator: python/sglang/srt/managers/scheduler.py#L1941-L2010
  role: primary
- key: sglang-detok
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/detokenizer_manager.py#L180-L190
  locator: python/sglang/srt/managers/detokenizer_manager.py#L180-L190
  role: primary
- key: sglang-stats
  snapshot: general-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/observability/req_time_stats.py#L485-L501
  locator: python/sglang/srt/observability/req_time_stats.py#L485-L501
  role: primary
- key: derivation
  resource: sources/evidence/general/scripts/fundamentals.py
  role: evidence
  locator: request_lifecycle
- key: legacy-wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/generic/concepts/inference-request-lifecycle.md
  locator: knowledge/generic/concepts/inference-request-lifecycle.md
  role: reference
aliases:
- mechanism.fundamentals.request-lifecycle
- request path
- end-to-end request path
- frontend-to-engine path
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: lifecycle-additive-little
  kind: doc
  section: 第一性原理与延迟分解
  scope:
    platforms:
    - any
  evidence:
  - derivation
  locator: request_lifecycle
  note: 端到端延迟可加分解与 Little 定律适用于任意请求式服务；数值算例由脚本断言。
- id: lifecycle-sglang-path
  kind: code
  section: SGLang 源码路径（v0522）
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-http
  - sglang-tokenizer
  - sglang-tokenize
  - sglang-send
  - sglang-scheduler
  - sglang-detok
  locator: http_server.py:918; tokenizer_manager.py:896-955,1097-1135,1769-1805; scheduler.py:1941-2010; detokenizer_manager.py:180-190
  note: 固定 dab23465 提交的入口、分词、派发、双调度循环与反分词路径存在并可定位。
- id: lifecycle-timing-metrics
  kind: code
  section: 失效模式与反例
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - sglang-stats
  - derivation
  locator: req_time_stats.py:485-501
  note: E2E 与 TPOT 定义决定 TTFT/TPOT 分离诊断；n_out<=1 时 TPOT 返回空，不伪造除零结果。
---
## 问题与边界

推理服务的端到端延迟由入口校验、聊天模板渲染、分词、跨进程 IPC、等待队列、预填充、逐 token 解码、反分词、后处理解析与网络回传共同决定。GPU 空闲而队列增长、TTFT 升高但 TPOT 正常、单次请求结束后显存仍上涨，这些现象往往不在模型前向内，而在生命周期中的某一阶段。本卡讨论**单请求状态机与进程边界**；批调度策略、KV 分配细节与指标定义分别由相关卡片展开。

## 第一性原理与延迟分解

端到端延迟可加分解（\(n_{out}\ge 1\)）：

\[
E2E = t_{ingress}+t_{render}+t_{tokenize}+t_{ipc\_in}+t_{queue}+t_{prefill}+(n_{out}-1)\,t_{step}+t_{detok}+t_{parse}+t_{ipc\_out}+t_{network}
\]

其中 \(t_{step}\) 是稳定解码步时间；当 \(n_{out}=1\) 时没有解码项。由此得到两条不变量：

1. **Little 定律**：\(L=\lambda W\)。在固定并发上限下，前端每多 20 ms 延迟就按比例占用更多在途请求槽；若入口把阻塞操作放进事件循环，延迟会转化为并发膨胀与排队。
2. **单一所有权**：提示 token id、请求元数据、KV 块、输出偏移在任一时刻只能有一个写者。跨进程传递消息时所有权必须显式移交；若两端各持一份可变引用，就会出现重复写、漏释放或乱序流式块。

一个常被忽略的阶段关系是：TTFT 只包含到首 token 为止的项（入口、渲染、分词、IPC、等待、预填充）；TPOT 只反映解码步及其后处理/I/O 是否拖慢流水。二者分别升高时，排查方向不同。

## 数值算例

设某请求分解为：入口+渲染+分词 18 ms，IPC 1 ms，等待 20 ms，预填充 120 ms，解码步 25 ms，输出 100 token（99 个解码步），反分词+解析+网络 16 ms。则：

- 首 token 延迟 \(TTFT=18+1+20+120=159\) ms；
- 端到端 \(E2E=159+99\times25+16=2650\) ms，其中解码占 2475 ms（93.4%）；
- 若该请求到达率 10 req/s，则由 Little 定律平均在途请求 \(L=10\times2.65=26.5\)；
- 若前端某阶段每请求增加 20 ms，在 10 req/s 下只增加 \(10\times0.02=0.2\) 个在途请求，却使每个请求的 E2E 固定增加 20 ms。前端延迟放大的是尾延迟与并发预算，不会改变已饱和的 GPU 步时间。

数值由 `sources/evidence/general/scripts/fundamentals.py::request_lifecycle` 断言核对。

## 机制与不变量

典型生命周期为：HTTP 请求规范化 → 分词（可选动态批分词）→ 封装可序列化请求 → 通过 IPC 送往调度器 → 等待队列 → 批选择与 KV 分配 → 模型前向 → 采样 token id → 调度器回传 → 反分词增量累积 → 停止条件裁剪 → 解析与流式分块回传。关键机制包括：

- **背压而非阻塞**：入口与反分词进程不能因下游慢而阻塞引擎事件循环；队列深度与并发上限负责显式背压。
- **增量反分词**：保留已输出文本偏移，新 token 只解码并追加尚未发送的后缀；停止词命中时要处理跨块的残余匹配。
- **终态清理**：正常完成、客户端断连/abort、异常都必须释放请求状态与 KV 引用；"已派发"状态决定 abort 是取消还是丢弃。
- **重叠调度**：`event_loop_overlap` 在 GPU 执行上一批时准备下一批，但依赖单批结果的处理顺序与结果队列，不能把跨步共享可变状态未同步地暴露给两次调度。

## SGLang 源码路径（v0522）

以下行号均指固定提交 `dab234654b0630d30c7041d0239154188b20c35c`（`release/v0.5.22` 分支）的只读 `git show` 内容：

- HTTP 入口 `generate_request`：`python/sglang/srt/entrypoints/http_server.py:918` 起，受 `generate_request` 路由与流式响应处理控制。
- `TokenizerManager.generate_request` 做批参数归一化、优先级默认值、请求状态初始化，并在持锁路径中校验/解析 LoRA 后调用 `_tokenize_one_request` 与 `_send_one_request`：`python/sglang/srt/managers/tokenizer_manager.py:896-955`。
- 单请求分词 `_tokenize_one_request` 处理 `input_embeds`/`input_ids`/文本路径及多模态处理器展开：`python/sglang/srt/managers/tokenizer_manager.py:1097-1135`；动态批分词器类定义见 `python/sglang/srt/managers/async_dynamic_batch_tokenizer.py:17-33`。
- `_send_one_request` 在派发前处理多模态特征与位置嵌入传输、共享内存封装、派发并标记状态，失败路径取消准备中的传输：`python/sglang/srt/managers/tokenizer_manager.py:1769-1805`。
- 调度循环：`event_loop_normal`（处理完上一批再调度）与 `event_loop_overlap`（先准备下一批/处理上一批结果的重叠路径）见 `python/sglang/srt/managers/scheduler.py:1941-2010`。
- 反分词进程 `run_detokenizer_process` 与事件循环 `DetokenizerManager.event_loop`：`python/sglang/srt/managers/detokenizer_manager.py:180-190`、`python/sglang/srt/managers/detokenizer_manager.py:539`。
- 请求计时基类与 E2E/TPOT 计算：`python/sglang/srt/observability/req_time_stats.py:229-275`、`python/sglang/srt/observability/req_time_stats.py:485-501`。

源码中 `Req` 类定义位于 `python/sglang/srt/managers/schedule_batch.py:1003` 起，而不是旧 Wiki 草稿引用的独立 `req.py`；引用时应以固定提交实际路径为准。

## 失效模式与反例

- **GPU 空闲但请求排队**：优先查分词与 IPC，而非模型；观察到达至首步的时间差，以及分词队列深度。反例：认为"带宽足够"就忽略单条 token id 列表在多次边界拷贝上的 CPU 开销。
- **TTFT 高而 TPOT 正常**：预算集中在预填充与等待项（模板渲染、长提示分词、KV 恢复、分块预填充排队）。
- **TPOT 高而 TTFT 正常**：排查逐解码步的调度、采样、反分词与输出 IPC；批内长序列或通信暴露也会表现为 TPOT 抬升。
- **abort 后内存不降**：请求终态清理漏掉了调度器端或 KV 引用；不能把显存增长误判为缓存策略问题。
- **流式块重复/缺失**：反分词偏移或停止词跨块裁剪错误；需用字符级偏移而非 token 数盲切。

## 未验证项与限制

本卡只给出可加延迟模型与固定版本源码路径，不声明任何具体部署的 TTFT/TPOT 数值，也未运行端到端性能基准；不同实现（例如独立前端进程/多 worker 部署）会改变进程边界。旧 Wiki 草稿中的 vLLM 行号未在本地固定源码树中核验，故不作为本卡证据；边界与诊断结论仅以所列 SGLang 固定源码和算术推导为据。

## 相关概念

- [Chat Template and Tokenization](request-frontend/chat-template-tokenization.md)
- [Postprocess Parsing](request-frontend/postprocess-parsing.md)
- [CPU Scheduler Path](request-frontend/cpu-scheduler-path.md)
- [Prefill vs Decode](prefill-vs-decode.md)
- [Latency, Throughput, Goodput](latency-throughput-goodput.md)
- [Memory Hierarchy](memory-hierarchy.md)

## 迁移来源

- 旧 Wiki 卡片：`mechanism.fundamentals.request-lifecycle`（`knowledge/generic/concepts/inference-request-lifecycle.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`，仅作出处记录；本卡正文为基于固定源码与推导的新写中文综合）。
