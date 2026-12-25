---
type: Guide
title: SGLang /generate 流式响应、断连兜底取消与控制接口边界
description: 按固定 0522 源码说明 /generate 的流式 SSE 契约、客户端断连后的后台 abort 任务、abort 去重以及缓存/暂停/显存控制接口边界。
tags:
- task.implementation
- task.integration
- task.debugging
- topic.model_serving
- topic.architecture
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: gen-route
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L912-L975
  locator: python/sglang/srt/entrypoints/http_server.py#L912-L975
  role: implementation
- key: abort-http
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L1687-L1697
  locator: python/sglang/srt/entrypoints/http_server.py#L1687-L1697
  role: implementation
- key: flush-http
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L1010-L1025
  locator: python/sglang/srt/entrypoints/http_server.py#L1010-L1025
  role: implementation
- key: mem-http
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L1541-L1562
  locator: python/sglang/srt/entrypoints/http_server.py#L1541-L1562
  role: implementation
- key: pause-http
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L1765-L1788
  locator: python/sglang/srt/entrypoints/http_server.py#L1765-L1788
  role: implementation
- key: abort-task
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L2425-L2436
  locator: python/sglang/srt/managers/tokenizer_manager.py#L2425-L2436
  role: implementation
- key: abort-fn
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L2240-L2264
  locator: python/sglang/srt/managers/tokenizer_manager.py#L2240-L2264
  role: implementation
- key: pause-fn
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L2266-L2285
  locator: python/sglang/srt/managers/tokenizer_manager.py#L2266-L2285
  role: implementation
aliases:
- SGLang generate 流式与取消
- sglang-generate-stream-abort
- generate SSE disconnect abort
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: stream-contract
  kind: code
  section: 流式响应契约
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - gen-route
  note: '/generate 先做 generate_contract_error 请求体契约检查（失败 400），可选 header overrides；stream=true 时每项输出 data: JSON\n\n，ValueError 且非断连时发 invalid_request_error 帧（code 取 e.status_code 或 400，retryable=false），正常/错误路径末尾发 [DONE]；断连路径直接 return，不发错误帧也不发 [DONE]。'
- id: disconnect-abort
  kind: code
  section: 断连与取消
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - gen-route
  - abort-task
  - abort-fn
  - abort-http
  note: StreamingResponse 挂 background=create_abort_task；任务在响应结束后 sleep 2 秒再对仍在 rid_to_state 的 rid 调 abort_request（兼容单请求与批量 rid）；/abort_request 调 tokenizer_manager.abort_request。
- id: abort-dedup
  kind: code
  section: 取消去重
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - abort-fn
  note: rid 为空且 abort_all=false 时只告警并忽略；单 rid 若 state.abort_sent 已置位则跳过；单 tokenizer worker 下未知 rid 直接返回；派发 AbortReq 抛异常时重置 abort_sent 并重抛；启用 metrics 时记录 aborted 计数。
- id: control-boundaries
  kind: code
  section: 控制接口边界
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - flush-http
  - mem-http
  - pause-http
  - pause-fn
  note: /flush_cache 成功返回 200 并在成功消息中提示有 running/waiting 请求时不会执行，失败返回 400（ret.message 或默认失败文案）；release/resume_memory_occupation 转发给 tokenizer_manager；pause_generation 置 is_pause，mode=abort 时循环 abort_all 直到 model_update_lock 释放；continue_generation 清 is_pause 并 notify_all。
---
# SGLang /generate 流式响应、断连兜底取消与控制接口边界

## 流式响应契约

`/generate` 同时接受 POST/PUT。处理前先调用 `generate_contract_error(await request.json())` 做请求体契约检查，非空则返回 400；然后在 `SGLANG_ENABLE_REQUEST_HEADER_OVERRIDES` 开启时应用 header overrides（[http_server.py:912-933](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L912-L933)）。`stream=true` 时生成器对 `tokenizer_manager.generate_request` 的每一项输出 `data: <json>\n\n`；捕获 `ValueError` 时，如果客户端已断开（`await request.is_disconnected()`）只记日志并 `return`（上游已中止，不发送错误帧，也不走到末尾的 `[DONE]`）；否则发送 `{"error":{"message":...,"type":"invalid_request_error","code":getattr(e,"status_code",400),"retryable":false}}` 事件，随后正常/错误路径都会发送 `data: [DONE]\n\n`。响应为 `text/event-stream`，并挂载 `background=create_abort_task(obj)`（[http_server.py:934-966](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L934-L966)）。非流式分支只取 `generate_request(...).__anext__()` 首个结果并 `orjson_response`，`ValueError` 转 `_create_error_response`（[http_server.py:967-975](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L967-L975)）。

## 断连与取消

`create_abort_task` 构造 FastAPI `BackgroundTasks`：任务先 `await asyncio.sleep(2)`，再遍历单请求的 `[obj.rid]` 或批量 `obj.rid`，若 rid 仍在 `self.rid_to_state` 中就调用 `abort_request(rid)`（[tokenizer_manager.py:2425-2436](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L2425-L2436)）。`/abort_request` 是薄包装，调用 `tokenizer_manager.abort_request(rid=obj.rid, abort_all=obj.abort_all)` 并返回 200，异常转错误响应（[http_server.py:1687-1697](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L1687-L1697)）。注意后台任务在响应结束后才运行，其 2 秒延迟 + `rid_to_state` 存在性检查是兜底语义，不等同于在生成器内部立刻取消。

## 取消去重

`abort_request(rid="", abort_all=False)` 在非 abort_all 且 rid 为空时直接告警返回（因为空 rid 会在 scheduler 侧前缀匹配所有请求）；非 abort_all 时查 `rid_to_state`：若已有状态且 `abort_sent` 已为真则跳过，否则置真；若没有状态且 `tokenizer_worker_num == 1` 直接返回。随后构造 `AbortReq` 派发给 scheduler；派发抛异常时把 `abort_sent` 复位并重抛；启用 metrics 时记录一次 aborted 计数（[tokenizer_manager.py:2240-2264](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L2240-L2264)）。

## 控制接口边界

`/flush_cache` 调 `tokenizer_manager.flush_cache(timeout_s=timeout)`，成功返回 200 并提示“有 running/waiting 请求时不会执行”，失败返回 400（[http_server.py:1010-1025](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L1010-L1025)）。`/release_memory_occupation` 与 `/resume_memory_occupation` 把请求体转发给 tokenizer_manager 并转换异常（[http_server.py:1541-1562](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L1541-L1562)）。`/pause_generation` 与 `/continue_generation` 调用 tokenizer_manager：暂停先置 `is_pause=True`，`mode != "abort"` 时把请求转给 scheduler，`mode == "abort"` 时循环调用 `abort_request(abort_all=True)` 并检查 `model_update_lock`，未加锁即退出，否则休眠 1 秒后重试；继续则清 `is_pause`、派发请求并 `notify_all()`（[http_server.py:1765-1788](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L1765-L1788)、[tokenizer_manager.py:2266-2285](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/tokenizer_manager.py#L2266-L2285)）。

## 边界

- 仅静态核对 dab23465；未做真实客户端断连与 HTTP 超时测试。
- 未追踪 /release_memory_occupation 的底层显存释放实现与超时重试细节。

## 相关卡

- [流式 usage 统计](../../../shared/concepts/streaming-usage-accounting/usage-chunks.md)
- [服务与启动指南](../serving.md)
- [OpenAI 请求映射](../openai-request-mapping/request-to-sampling.md)
