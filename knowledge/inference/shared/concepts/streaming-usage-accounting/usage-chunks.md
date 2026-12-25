---
type: Concept
title: OpenAI 兼容流式 usage 统计：开关、连续块与末尾汇总块
description: 说明流式响应中 include_usage/continuous_usage_stats 的触发、按选项索引聚合计数的规则与末尾空 choices usage 块语义；附 SGLang 实现。
tags:
- task.implementation
- task.integration
- topic.model_serving
- topic.architecture
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: usage-protocol
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/protocol.py#L209-L220
  locator: python/sglang/srt/entrypoints/openai/protocol.py#L209-L220
  role: implementation
- key: usage-should
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/utils.py#L250-L264
  locator: python/sglang/srt/entrypoints/openai/utils.py#L250-L264
  role: implementation
- key: usage-processor
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/usage_processor.py#L8-L123
  locator: python/sglang/srt/entrypoints/openai/usage_processor.py#L8-L123
  role: implementation
- key: usage-stream
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L1999-L2041
  locator: python/sglang/srt/entrypoints/openai/serving_chat.py#L1999-L2041
  role: implementation
- key: usage-chunks
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L884-L1017
  locator: python/sglang/srt/entrypoints/openai/serving_chat.py#L884-L1017
  role: implementation
- key: usage-final
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L2264-L2303
  locator: python/sglang/srt/entrypoints/openai/serving_chat.py#L2264-L2303
  role: implementation
- key: usage-response
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L2495-L2524
  locator: python/sglang/srt/entrypoints/openai/serving_chat.py#L2495-L2524
  role: implementation
- key: usage-tool-content
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L3141-L3151
  locator: python/sglang/srt/entrypoints/openai/serving_chat.py#L3141-L3151
  role: implementation
- key: usage-tool-call
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L3194-L3204
  locator: python/sglang/srt/entrypoints/openai/serving_chat.py#L3194-L3204
  role: implementation
aliases:
- 流式 usage 统计
- streaming-usage-accounting
- include_usage continuous_usage_stats
platforms:
- any
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: generic-design
  kind: code
  section: 通用设计
  scope:
    framework: none
    platforms: any
  evidence:
  - usage-protocol
  - usage-should
  note: OpenAI 兼容接口的 usage 对象包含 prompt_tokens/completion_tokens/total_tokens、prompt_tokens_details 与 reasoning_tokens；stream_options.include_usage 控制是否在流末尾发独立汇总块，continuous_usage_stats 控制每个内容块是否携带当前统计。
- id: trigger-flags
  kind: code
  section: 开关语义
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - usage-should
  note: 请求提供 stream_options 时 include_usage = stream_options.include_usage or 服务端默认值，continuous_usage_stats = bool(stream_options.continuous_usage_stats)；未提供 stream_options 时 include_usage 取服务端默认值且 continuous_usage_stats=False。
- id: aggregation
  kind: code
  section: 聚合规则
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - usage-processor
  note: prompt_tokens 与 cached_tokens 只统计每 prompt 的首个 choice（索引对 n_choices 取模为 0）；completion_tokens 与 reasoning_tokens 对所有 choice 求和；total_tokens = prompt_tokens + completion_tokens；cached 明细仅在 enable_cache_report 时出现，多模态 token 计数非零时才创建/附加到 prompt_tokens_details。
- id: continuous
  kind: code
  section: 连续 usage
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - usage-chunks
  - usage-tool-content
  - usage-tool-call
  note: continuous_usage_stats=True 时，reasoning、tool-call 与普通 content 的每个发出块都会用当前该 index 的 prompt/reasoning/completion token 数计算并附带 usage 字段（tool-call 流内 normal text 与 tool_calls 块分别附加）；未开启时 usage 为 None。未产生内容/logprobs 的空步不会强发空块。
- id: final-chunk
  kind: code
  section: 末尾 usage 块
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - usage-stream
  - usage-final
  note: 流式循环按 choice index 记录每步 meta_info 的 prompt/completion/reasoning/cached 与多模态计数；include_usage 为真时，在 finish_reason 等块之后发一个 choices=[] 的 ChatCompletionStreamResponse，usage 由 calculate_streaming_usage 汇总（多模态 token 按 idx % request.n == 0 统计），随后发送 [DONE]；stream 未开始时的 ValueError 会直接抛出，已开始则发 error SSE 再 [DONE]。
- id: nonstream
  kind: code
  section: 非流式 usage
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - usage-response
  note: 非流式响应用 calculate_response_usage(ret, n_choices=request.n, ...)，prompt/cached 仅按步长 n 取首个 choice，completion/reasoning 求和；多模态 token 同样按 stride n 聚合后附加。
---
# OpenAI 兼容流式 usage 统计：开关、连续块与末尾汇总块

## 通用设计

`UsageInfo` 字段定义 `prompt_tokens`、`total_tokens`、`completion_tokens`、可选 `prompt_tokens_details` 与 `reasoning_tokens`；`StreamOptions` 定义 `include_usage=False` 与 `continuous_usage_stats=False`（[protocol.py:209-220](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/protocol.py#L209-L220)）。一般约定是：普通流式响应默认不含 usage；需要统计时由请求的 `stream_options.include_usage` 在流末尾追加一个独立 usage 块（通常 `choices=[]`），而 `continuous_usage_stats` 让每个内容块都带上“截至当前”的累计计数。

## 开关语义

`should_include_usage(stream_options, stream_response_default_include_usage)` 返回 `(include_usage, continuous_usage_stats)`：若传入 `stream_options`，`include_usage = stream_options.include_usage or 服务端默认值`，`continuous_usage_stats = bool(stream_options.continuous_usage_stats)`；若未传 `stream_options`，则 `include_usage` 等于服务端默认值，`continuous_usage_stats` 为 False（[utils.py:250-264](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/utils.py#L250-L264)）。

## 聚合规则

`UsageProcessor.calculate_token_usage` 生成 `UsageInfo`：`total_tokens = prompt_tokens + completion_tokens`，`reasoning_tokens` 作为独立字段上报（不再加进 total）；若提供 `cached_tokens`（已是 `PromptTokensDetails`）则沿用，出现 image/audio/video token 且非零时按需创建 `PromptTokensDetails` 并填入计数，纯文本且无 cache report 时保持 `prompt_tokens_details=None`（[usage_processor.py:92-123](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/usage_processor.py#L92-L123)）。多 choice 情形下，`calculate_response_usage` 与 `calculate_streaming_usage` 都把 `completion_tokens` 与 `reasoning_tokens` 对所有 choice 求和，而 `prompt_tokens` 与 `cached_tokens` 只统计 `index % n_choices == 0` 的首个 choice，因为输入 prompt 对同 prompt 的多个采样只应计一次；`enable_cache_report` 为假时 cached details 为 None（[usage_processor.py:12-89](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/usage_processor.py#L12-L89)）。

## 连续 usage

流式生成时 `_generate_stream_content` 在 `continuous_usage_stats=True` 时，每发出 reasoning 文本块、tool-call 块或普通 content 块，都用 `UsageProcessor.calculate_token_usage(prompt_tokens=..., reasoning_tokens=..., completion_tokens=..., cached_tokens=self._continuous_usage_cached_details(content)).model_dump()` 生成 usage 并附在该块；tool-call 流中的 normal text 与 tool_calls 块分别在 `_process_tool_call_stream` 内以同样方式附加 usage（[serving_chat.py:3141-3151](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L3141-L3151)、[serving_chat.py:3194-3204](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L3194-L3204)）；未开启时 `usage=None`。当 parser 消费了 delta 而没有内容时，只有仍剩 logprobs 要 flush 且启用了 parser 才会发一个带 logprobs/usage 的空内容块（[serving_chat.py:884-1017](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L884-L1017)）。

## 末尾 usage 块

主循环逐项接收 `tokenizer_manager.generate_request` 输出，按 `content.get("index", 0)` 记录每步的 prompt/completion/reasoning/cached/hidden/routed/cached_details/spec/多模态 token 映射；stream 初始化时调用 `should_include_usage`（[serving_chat.py:1999-2041](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L1999-L2041)）。生成结束后发送每个 index 的 finish_reason 块（有工具调用且自然 stop 时改 `"tool_calls"`）。若 `include_usage` 为真：多模态 token 按 `idx % request.n == 0` 累加，再调用 `UsageProcessor.calculate_streaming_usage(...)` 汇总，构造 `ChatCompletionStreamResponse(..., choices=[], model=request.model, usage=usage)` 并发送 `data: ...\n\n`；最后所有路径（非 stream_started 抛错除外）发送 `data: [DONE]\n\n`。若 `ValueError` 在流开始后出现，则先发 error SSE 再发 `[DONE]`（[serving_chat.py:2264-2303](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L2264-L2303)）。

## 非流式 usage

非流式 `_build_chat_response` 对多模态 token 按 `range(0, len(ret), request.n)` 每个 prompt 只取首个 choice，再调 `UsageProcessor.calculate_response_usage(ret, n_choices=request.n, enable_cache_report=..., image_tokens=..., audio_tokens=..., video_tokens=...)`；规则与流式一致（completion/reasoning 全部求和，prompt/cached 按 stride n）（[serving_chat.py:2495-2524](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L2495-L2524)）。

## 边界

- 仅静态核对 SGLang dab23465；未用真实客户端验证 SDK 对 choices=[] usage 块、continuous_usage_stats 与 [DONE] 顺序的解析。
- 其他 OpenAI 兼容实现可能不发送末尾独立 usage 块或对多 choice 采用不同聚合，未做跨框架比对。

## 相关卡

- [SGLang /generate 流式与取消](../../../sglang/guides/generate-stream-abort/generate-cancel.md)
- [OpenAI 请求映射](../../../sglang/guides/openai-request-mapping/request-to-sampling.md)
- [后处理与解析](../request-frontend/postprocess-parsing.md)
