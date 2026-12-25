---
type: Concept
title: SGLang SamplingParams 构造归一化、校验范围与随机种子边界
description: 解析固定 0522 源码中 SamplingParams 的默认值、特殊归一化、verify 范围、停止条件限制与 sampling_seed 生效条件。
tags:
- task.implementation
- task.validation
- topic.model_serving
- topic.architecture
status: stable
created_at: '2026-12-18'
updated_at: '2026-12-18'
sources:
- key: sp-fields
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_params.py#L125-L227
  locator: python/sglang/srt/sampling/sampling_params.py#L125-L227
  role: implementation
- key: sp-verify
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_params.py#L229-L306
  locator: python/sglang/srt/sampling/sampling_params.py#L229-L306
  role: implementation
- key: sp-normalize
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_params.py#L308-L366
  locator: python/sglang/srt/sampling/sampling_params.py#L308-L366
  role: implementation
- key: sp-tokenizer-req
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_params.py#L369-L444
  locator: python/sglang/srt/sampling/sampling_params.py#L369-L444
  role: implementation
- key: sp-batch-seed
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_batch_info.py#L127-L172
  locator: python/sglang/srt/sampling/sampling_batch_info.py#L127-L172
  role: implementation
- key: sp-backend-seed
  snapshot: sglang-metax-dab23465-src
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/sampler.py#L431-L436
  locator: python/sglang/srt/layers/sampler.py#L431-L436
  role: implementation
aliases:
- SGLang SamplingParams 校验
- sglang-sampling-params
- sampling params normalization
platforms:
- unknown
vendor: shared
hardware_binding: hardware_agnostic
claims:
- id: post-init-normalization
  kind: code
  section: 构造归一化
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - sp-fields
  note: None 参数回填默认；is_normalized 已为真时直接返回；watermark 经 normalize_watermark_request 归一化；0<=temperature<1e-6 改写为 greedy（temperature=1, top_k=1）；top_k=-1 映射为 TOP_K_ALL；空语法字符串视为未设置；stop_token_ids 过滤 None 后空集合变 None。
- id: verify-ranges
  kind: code
  section: 校验范围
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - sp-verify
  note: verify 检查 beam_width（非 None 时）>=1、temperature 有限非负、0<top_p<=1、0<=min_p<=1、frequency/presence [-2,2]、repetition (0,2]、min_new_tokens>=0、max_new_tokens（非 None 时）>=0 且 min_new_tokens<=max_new_tokens、logit_bias 键在词表内、seed 为 int64 范围；四种语法约束只能设置一种；还以 strict=True 调 get_request_reasoning_end_token_ids(custom_params, vocab_size) 校验 reasoning end token。
- id: stop-normalization
  kind: code
  section: 停止条件归一化
  scope:
    framework: sglang
    branch: v0522
    platforms: any
  evidence:
  - sp-normalize
  - sp-tokenizer-req
  note: 最多 32 个 stop 字符串、32 个 stop_regex 且每个 UTF-8 不超过 256 字节；stop_str_max_len 用 tokenizer 编码长度或字符长度估计，regex 最大缓冲长度按模式上界估计；无 tokenizer 时 stop、stop_regex 或 min_new_tokens>0 直接报错；normalize 后清空 stop/stop_regex 别名。
- id: seed-effective
  kind: code
  section: 随机种子边界
  scope:
    framework: sglang
    branch: v0522
    platforms: unknown
  evidence:
  - sp-batch-seed
  - sp-backend-seed
  note: 只有 deterministic inference 开启时才把 sampling_seed 构造成张量（None 回填 42），否则为 None；flashinfer/intel_xpu 后端在非 simple 采样路径断言 sampling_seed 必须为 None。
---
# SGLang SamplingParams 构造归一化、校验范围与随机种子边界

## 构造归一化

`SamplingParams.__post_init__` 在 `is_normalized` 已为真时直接返回；否则把传入的 `None` 当成“使用默认值”（例如 temperature→1.0、top_p→1.0、top_k→-1、min_p→0.0），归一化 `watermark`，随后做两类特殊归一化：`0 <= temperature < 1e-6` 改成 greedy 语义（`temperature=1.0, top_k=1`）；`top_k == -1` 改成 `TOP_K_ALL`（整词表，值为 `1<<30`）。空字符串的 `json_schema/regex/ebnf/structural_tag` 被视为未设置；`stop_token_ids` 先转 int 并去掉 `None`，空集合变 `None`（[sampling_params.py:168-227](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_params.py#L168-L227)）。

## 校验范围

`verify(vocab_size)` 的校验范围如下（[sampling_params.py:229-306](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_params.py#L229-L306)）：

- `beam_width` 非 `None` 时 `>= 1`；`temperature` 为有限非负数；`0 < top_p <= 1`；`0 <= min_p <= 1`。
- `top_k < 1 or top_k == -1` 抛错；注意构造后 `-1` 已被归一化为 `TOP_K_ALL`，因此正常路径下看到的是 `top_k >= 1`。
- `frequency_penalty`、`presence_penalty` 在 `[-2, 2]`；`repetition_penalty` 在 `(0, 2]`。
- `min_new_tokens >= 0`；`max_new_tokens` 非 `None` 时要求 `max_new_tokens >= 0` 且 `min_new_tokens <= max_new_tokens`；`logit_bias` 键必须在 `[0, vocab_size)`；`sampling_seed` 必须是 `[-2**63, 2**63-1]` 内的 int。
- `json_schema`、`regex`、`ebnf`、`structural_tag` 最多只能设置一个；还会以 `strict=True` 校验 `custom_params` 中的 reasoning end token id（`get_request_reasoning_end_token_ids`）。

## 停止条件归一化

`normalize(tokenizer)` 把字符串/正则 stop 转成列表并限制规模：最多 32 个 stop 字符串；最多 32 个 stop_regex，且每个正则的 UTF-8 字节数不超过 256（[sampling_params.py:308-366](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_params.py#L308-L366)）。`stop_str_max_len` 在 tokenizer 存在时按编码后的 token 数估计，否则按字符数；`stop_regex_max_len` 用正则最大匹配长度上界，无界重复被记为 `MAX_LEN = 2**30`（[sampling_params.py:369-414](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_params.py#L369-L414)）。当 `skip_tokenizer_init=True`（tokenizer 为 None）时，`stop`、`stop_regex` 或 `min_new_tokens > 0` 会直接抛 `ValueError`，因为这些特性需要 tokenizer 解码或取 EOS id；成功后清空 API 别名 `stop/stop_regex` 并设置 `is_normalized=True`（[sampling_params.py:417-444](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_params.py#L417-L444)）。

## 随机种子边界

`SamplingBatchInfo.from_schedule_batch` 只在 `enable_deterministic_inference` 为真时创建 `sampling_seed` 张量：请求未指定时回填 42，否则使用请求的 seed；未开启确定性推理时整个字段为 `None`（[sampling_batch_info.py:127-172](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/sampling/sampling_batch_info.py#L127-L172)）。在非 simple 的 flashinfer/intel_xpu 采样路径中会断言 `sampling_seed is None`，否则报 "Sampling seed is not supported"（[sampler.py:431-436](https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/sampler.py#L431-L436)）。

## 边界

- 仅静态核对 dab23465；未运行采样，不同 sampling_backend 的 seed 支持未逐一验证。
- 未展开 regex 最大长度估计和 tokenizer 编码边界的所有正则语法。

## 相关卡

- [OpenAI 请求到 SamplingParams 的映射](../../guides/openai-request-mapping/request-to-sampling.md)
- [Logit 惩罚器的加法与乘法顺序](../../../shared/concepts/logit-penalties/penalty-order.md)
- [采样](../../../shared/concepts/sampling-structured-output/sampling.md)
