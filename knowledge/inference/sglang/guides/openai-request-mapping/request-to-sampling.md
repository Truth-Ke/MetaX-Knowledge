---
type: Guide
title: OpenAI 请求到 SamplingParams：参数优先级、结构化输出与工具约束冲突
description: 基于固定 0522 源码说明 ChatCompletionRequest 的默认值、生成配置优先级、response_format 转换和工具约束冲突边界。
tags:
- task.integration
- task.implementation
- topic.model_serving
- topic.architecture
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: req-defaults
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/protocol.py#L998-L1022
  locator: python/sglang/srt/entrypoints/openai/protocol.py#L998-L1022
  role: implementation
- key: req-schema
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/protocol.py#L1090-L1119
  locator: python/sglang/srt/entrypoints/openai/protocol.py#L1090-L1119
  role: implementation
- key: req-to-sp
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/protocol.py#L1121-L1226
  locator: python/sglang/srt/entrypoints/openai/protocol.py#L1121-L1226
  role: implementation
- key: serve-defaults
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L307-L318
  locator: python/sglang/srt/entrypoints/openai/serving_chat.py#L307-L318
  role: implementation
- key: serve-call
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L1253-L1264
  locator: python/sglang/srt/entrypoints/openai/serving_chat.py#L1253-L1264
  role: implementation
- key: serve-validate
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L1031-L1100
  locator: python/sglang/srt/entrypoints/openai/serving_chat.py#L1031-L1100
  role: implementation
- key: serve-stream-validate
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L1233-L1249
  locator: python/sglang/srt/entrypoints/openai/serving_chat.py#L1233-L1249
  role: implementation
- key: req-fields
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/protocol.py#L865-L895
  locator: python/sglang/srt/entrypoints/openai/protocol.py#L865-L895
  role: implementation
aliases:
- OpenAI 请求映射
- sglang-openai-request-mapping
- chat request to sampling params
platforms:
- any
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: precedence
  kind: code
  section: 参数优先级
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - req-defaults
  - req-to-sp
  - serve-defaults
  - serve-call
  - req-fields
  note: 请求字段非 None 优先，其次模型 generation config，最后 OpenAI 默认（temperature=1、top_p=1、top_k=-1、min_p=0、repetition_penalty=1）；max_new_tokens 取 max_completion_tokens or max_tokens；presence_penalty/frequency_penalty 字段 float 默认 0.0，直接取请求字段、不经 get_param/model generation config 覆盖；默认生成配置来自 model_config.get_default_sampling_params。
- id: response-format
  kind: code
  section: 结构化输出映射
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - req-schema
  - req-to-sp
  note: set_json_schema 若已有 response_format.json_schema 则原样传递；否则把旧式 schema 包装为 {name,schema,strict}（name 取 title 或 Schema），并从 schema["properties"] 弹出 strict 以 bool(default) 生成 strict；json_object 映射为 {"type":"object"}；structural_tag 直接序列化；strict=false 仅在 renderer_handles_response_format 为真时跳过硬约束。
- id: tool-conflict
  kind: code
  section: 工具约束冲突
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - req-to-sp
  note: 已有 regex/ebnf/structural_tag/json_schema 且同时有工具约束时，tool_choice=required/指定工具且约束不是 full_assistant_ebnf 会 raise ValueError，否则只告警（包括 full_assistant_ebnf，也不会覆盖已有约束）；仅当此前没有输出约束时，full_assistant_ebnf 才写入 ebnf 并标记 ebnf_full_assistant=True。
- id: request-validation
  kind: code
  section: 请求校验边界
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - req-defaults
  - serve-validate
  - serve-stream-validate
  note: 未显式给 tool_choice 时，顶层 tools 未提供（None）且 messages 中没有 system/developer 级 tools 默认 none，否则 auto（显式 tools=[] 走 auto）；messages 为空、chat_template_kwargs["chat_template"] 未开信任、required/指定工具无工具、指定工具不存在、存在 message 级 tools 时有效工具集合重名、return_sampling_mask/return_flat_raw_output_top_logprobs 未带 return_meta_info、媒体校验失败、或工具 schema 经别名归一化后非法/嵌套过深返回请求错误；stream=true 时拒绝 return_prompt_token_ids、return_token_ids 与 return_meta_info。
---
# OpenAI 请求到 SamplingParams：参数优先级、结构化输出与工具约束冲突

## 参数优先级

`ChatCompletionRequest._DEFAULT_SAMPLING_PARAMS` 定义 OpenAI 默认值：temperature 1.0、top_p 1.0、top_k -1、min_p 0.0、repetition_penalty 1.0（[protocol.py:998-1005](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/protocol.py#L998-L1005)）。`to_sampling_params` 的 `get_param` 按“用户值非 None → model_generation_config → OpenAI 默认”解析；`max_new_tokens` 写成 `self.max_completion_tokens or self.max_tokens`，`min_new_tokens` 取 `min_tokens`，`sampling_seed` 取 `seed`，presence/frequency penalty 直接取请求字段，字段 float 默认 0.0，不经 `get_param` 或模型 generation config 覆盖（[protocol.py:1121-1172](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/protocol.py#L1121-L1172)、[protocol.py:865-895](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/protocol.py#L865-L895)）。serving 侧在初始化时从 `model_config.get_default_sampling_params()` 读取模型生成配置，并在处理请求时把它传给 `to_sampling_params`（[serving_chat.py:307-318](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L307-L318)、[serving_chat.py:1253-1264](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L1253-L1264)）。边界：`max_completion_tokens=0` 因使用 `or` 会回落到 `max_tokens`。

## 结构化输出映射

请求模型校验 `set_json_schema` 若已存在 `response_format.json_schema` 则直接沿用；否则把旧式 `response_format={"type":"json_schema","schema":...}` 包装为 `json_schema={name,schema,strict}`，`name` 取 schema 的 `title`（缺省 `Schema`），并从 `schema["properties"]` 弹出 `strict` 项以 `bool(item.default)` 生成 strict（[protocol.py:1090-1119](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/protocol.py#L1090-L1119)）。`to_sampling_params` 中：`json_schema` 类型且 `strict is not False`（或 renderer 不处理 response_format）时写入 `sampling_params["json_schema"]`；`json_object` 写入 `{"type": "object"}`；`structural_tag` 写入结构标签 JSON（[protocol.py:1174-1189](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/protocol.py#L1174-L1189)）。当前仅 `kimi_k3` 编码路径把 `renderer_handles_response_format=True` 传入（[serving_chat.py:1256-1260](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L1256-L1260)）。

## 工具约束冲突

若 sampling_params 已含 `regex/ebnf/structural_tag/json_schema` 之一且同时有 `tool_call_constraint`：当约束类型不是 `full_assistant_ebnf` 且 `tool_choice` 为 `required` 或指定工具对象时，抛 `ValueError`（两类输出约束不能同时满足）；其他情况只记录 "Constrained decoding is not compatible with tool calls." 警告（若已有输出约束且约束类型为 `full_assistant_ebnf`，只告警、不覆盖已有约束）。若此前没有输出约束，则按约束类型写入 `structural_tag`、`json_schema`、`ebnf`（`full_assistant_ebnf` 置 `ebnf_full_assistant=True`）或直接写入对应键（[protocol.py:1191-1226](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/protocol.py#L1191-L1226)）。

## 请求校验边界

`set_tool_choice_default` 在 `tool_choice` 未提供时：若顶层 `tools` 未提供（`None`）且 messages 中没有 system/developer 级 tools，则默认 `"none"`，否则 `"auto"`（显式 `tools=[]` 不是 `None`，走 `"auto"`）（[protocol.py:1012-1022](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/protocol.py#L1012-L1022)）。`_validate_request` 拒绝空 messages、未开 `--trust-request-chat-template` 且 `chat_template_kwargs["chat_template"]` 存在、`return_sampling_mask`/`return_flat_raw_output_top_logprobs` 未带 `return_meta_info`、媒体校验失败、`required` 或指定工具却无可用工具、指定工具不在有效工具中、存在 system/developer message 级 tools 时有效工具集合中的工具名重复，以及工具参数 schema 在别名归一化后非法或嵌套过深（RecursionError）（[serving_chat.py:1031-1100](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L1031-L1100)）。`stream=true` 时还会拒绝 `return_prompt_token_ids`、`return_token_ids` 与 `return_meta_info`，要求改 `stream=false`（[serving_chat.py:1233-1249](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/openai/serving_chat.py#L1233-L1249)）。

## 边界

- 仅静态核对 dab23465；未运行 OpenAI 客户端，chat template 渲染与 tool parser 细节未验证。
- strict=false 的 renderer 条件仅对 kimi_k3 编码路径设置，其他模型行为需复核。

## 相关卡

- [SamplingParams 校验](../../concepts/sampling-params/params-normalization.md)
- [流式 usage 统计](../../../shared/concepts/streaming-usage-accounting/usage-chunks.md)
- [后处理与解析](../../../shared/concepts/request-frontend/postprocess-parsing.md)
