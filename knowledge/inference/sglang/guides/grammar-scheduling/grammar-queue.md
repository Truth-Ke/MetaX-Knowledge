---
type: Guide
title: SGLang 语法约束调度：编译队列、跨 rank 就绪同步与超时缓存
description: 按固定 0522 源码说明 GrammarManager 的队列与缓存命中、DP/TP/PP 就绪/失败同步、超时与非法语法处理及 abort 清理。
tags:
- task.implementation
- task.lookup
- topic.model_serving
- topic.compilation
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: grammar-init
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L30-L74
  locator: python/sglang/srt/constrained/grammar_manager.py#L30-L74
  role: implementation
- key: grammar-process
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L145-L201
  locator: python/sglang/srt/constrained/grammar_manager.py#L145-L201
  role: implementation
- key: grammar-ready
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L203-L330
  locator: python/sglang/srt/constrained/grammar_manager.py#L203-L330
  role: implementation
- key: grammar-abort
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L113-L120
  locator: python/sglang/srt/constrained/grammar_manager.py#L113-L120
  role: implementation
- key: grammar-sched
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L3966-L3970
  locator: python/sglang/srt/managers/scheduler.py#L3966-L3970
  role: implementation
- key: grammar-env
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L398-L403
  locator: python/sglang/srt/environ.py#L398-L403
  role: implementation
- key: grammar-pp-sync
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L81-L111
  locator: python/sglang/srt/constrained/grammar_manager.py#L81-L111
  role: implementation
aliases:
- SGLang 语法队列
- sglang-grammar-scheduling
- grammar queue ready sync
platforms:
- any
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: backend-and-queue
  kind: code
  section: 语法后端与队列
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - grammar-init
  - grammar-process
  note: skip_tokenizer_init 时 grammar_backend=None；带 json_schema/regex/ebnf/structural_tag 的请求在 backend 为 None 时直接 abort，否则以 typed key（full_assistant_ebnf 单独分类）查缓存或 future；未命中缓存的请求进 grammar_queue，命中 InvalidGrammarObject 立即 abort；strict thinking 会额外初始化 reasoning grammar。
- id: ready-sync
  kind: code
  section: 就绪与超时同步
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - grammar-ready
  - grammar-env
  - grammar-pp-sync
  note: PP0 在 SGLANG_GRAMMAR_POLL_INTERVAL（默认 0.005s）内轮询 grammar_queue，future.done 或已 abort 视为就绪；未就绪请求累计 grammar_wait_ct，达到 SGLANG_GRAMMAR_MAX_POLL_ITERATIONS（默认 10000）计为失败；DP/TP 组内 ready 取交集、failed 取并集，PP0 再沿 PP 链异步广播，后续 PP rank 采用 PP0 决策。
- id: resolve-and-cache
  kind: code
  section: 结果解析与缓存
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - grammar-ready
  note: '就绪请求 result() 异常包装为 InvalidGrammarObject("Grammar compilation failed: ...")；req.finished() 或 req.grammar is None 的 ready 项跳过 result/cache；其余 ready 结果的 copy 都会无条件写缓存（包括 InvalidGrammarObject，后续缓存命中会立即 abort）；_apply_request_reasoning_config 只改 ReasonerGrammarObject；结果为 InvalidGrammarObject 时 set_finish_with_abort；超时路径 future.cancel + 缓存 "Grammar preprocessing timed out" 并 set_finish_with_abort；所有 ready/failed 项从队列移除并返回给 scheduler。'
- id: abort-cleanup
  kind: code
  section: 取消清理
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - grammar-abort
  - grammar-sched
  note: abort_all 或 rid 前缀匹配的 grammar_queue 请求会 cancel future 并 set_finish_with_abort("Aborted by AbortReq.")；每轮 prefill 前 scheduler 若 has_waiting_grammars 则 get_ready_grammar_requests 并重新入等待队列。
---
# SGLang 语法约束调度：编译队列、跨 rank 就绪同步与超时缓存

## 语法后端与队列

`GrammarManager` 在 `skip_tokenizer_init` 为真时把 `grammar_backend` 置 `None`，否则用 server args、tokenizer、词表大小、EOS 与 `think_end_ids` 创建后端；同时从环境变量读取 `SGLANG_GRAMMAR_POLL_INTERVAL` 与 `SGLANG_GRAMMAR_MAX_POLL_ITERATIONS`，默认分别为 0.005 秒与 10000 次（[grammar_manager.py:30-64](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L30-L64)、[environ.py:398-403](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L398-L403)）。`process_req_with_grammar` 遇到 `json_schema/regex/ebnf/structural_tag` 任一非空时：若后端为 `None`，直接 `set_finish_with_abort` 提示需要 grammar backend；否则以类型化 key（`json`/`regex`/`ebnf` 或 `full_assistant_ebnf`/`structural_tag`）查 `get_cached_or_future_value`。未命中缓存则设置 `grammar_key` 并加入 `grammar_queue`；命中缓存且对象为 `InvalidGrammarObject` 立即 abort，否则应用 reasoning 配置。未设显式约束但启用 strict thinking 时，会给请求装配 strict reasoning grammar（[grammar_manager.py:145-201](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L145-L201)）。

## 就绪与超时同步

只有 PP rank 0 主动轮询：在 `SGLANG_GRAMMAR_POLL_INTERVAL` 窗口内反复检查 `grammar_queue`，`req.finished()` 或 `req.grammar is None`（已被 AbortReq 清理）或 `future.done()` 记为 ready，每隔 `poll_interval/10` 睡眠；窗口结束后仍未就绪的请求累加 `grammar_wait_ct`，达到 `SGLANG_GRAMMAR_MAX_POLL_ITERATIONS` 记为 failed（[grammar_manager.py:222-258](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L222-L258)）。DP/TP 组内 `grammar_sync_size > 1` 时 `all_gather_object` 交换 `(ready, failed)`，ready 取交集、failed 取并集；PP0 再通过 `_pp_sync_ready_failed` 沿 PP 链异步传递，后续 PP rank 直接采用收到的索引集合（[grammar_manager.py:260-286](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L260-L286)、[grammar_manager.py:81-111](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L81-L111)）。

## 结果解析与缓存

返回的 ready 请求若 `req.finished()` 或 `req.grammar is None`（已被 AbortReq 清理）会跳过 result/cache；否则调用 `req.grammar.result()`，编译异常包装为 `InvalidGrammarObject("Grammar compilation failed: ...")`，随后无论 result 是否有效都把 `req.grammar.copy()` 写入 grammar cache 并调用 `_apply_request_reasoning_config`（仅对 `ReasonerGrammarObject` 生效）；若最终是 `InvalidGrammarObject`，给请求设置 abort 及错误文本，并使后续同 key 的缓存命中直接 abort（[grammar_manager.py:288-310](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L288-L310)）。失败请求会 `req.grammar.cancel()`，向缓存写入 `InvalidGrammarObject("Grammar preprocessing timed out")` 并 `set_finish_with_abort`（[grammar_manager.py:311-323](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L311-L323)）。全部 ready 与 failed 项都被移除出 `grammar_queue` 并返回给调用方。

## 取消清理

`abort_requests` 对 `abort_all` 或 `rid` 前缀匹配的队列请求取消 future 并 `set_finish_with_abort("Aborted by AbortReq.")`（[grammar_manager.py:113-120](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/constrained/grammar_manager.py#L113-L120)）。每轮 prefill 开始前，scheduler 若 `has_waiting_grammars()` 为真就调用 `get_ready_grammar_requests()` 并把返回请求重新加入等待队列（[scheduler.py:3966-3970](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/scheduler.py#L3966-L3970)）。

## 边界

- 仅静态核对 dab23465；未运行 xgrammar/outlines 后端或真实超时路径。
- 未展开 grammar_backend.get_cached_or_future_value 的并发编译与缓存淘汰实现。

## 相关卡

- [语法缓存能力](../../capabilities/cap-grammar-cache.md)
- [结构化输出](../../../shared/concepts/sampling-structured-output/structured-output.md)
- [预填充准入](../prefill-admission/admission-gates.md)
- [等待队列策略](../queue-policy/priority-policies.md)
