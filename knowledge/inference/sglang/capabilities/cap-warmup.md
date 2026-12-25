---
type: Capability
title: warmup 输出与 fake-PD 首 token 开关（0522）
description: MX_ENABLE_WARMUP_OUTPUT 默认 True：控制 warmup 响应日志打印，以及 fake-transfer warmup 首 token 取真实采样 output_id[0] 还是 request id 的 blake2b 合成值（2.2.2.2 fake bootstrap）。
tags:
- task.lookup
- topic.deployment
- topic.model_serving
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L749
  locator: python/sglang/srt/environ.py:749
  role: reference
- key: http-pd
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L2259-L2281
  locator: python/sglang/srt/entrypoints/http_server.py:2259-2281
  role: implementation
- key: http-single
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L2421-L2434
  locator: python/sglang/srt/entrypoints/http_server.py:2421-2434
  role: implementation
- key: decode-fake
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/decode.py#L2444-L2457
  locator: python/sglang/srt/disaggregation/decode.py:2444-2457
  role: implementation
- key: decode-handoff
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/decode.py#L2600-L2609
  locator: python/sglang/srt/disaggregation/decode.py:2600-2609
  role: implementation
- key: fake-utils
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/utils.py#L52
  locator: python/sglang/srt/disaggregation/utils.py:52
  role: reference
- key: fake-fn
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/utils.py#L237-L241
  locator: python/sglang/srt/disaggregation/utils.py:237-241
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-warmup.yaml
  locator: knowledge/metax/capabilities/cap-warmup.yaml
  role: reference
aliases:
- cap-warmup
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- MX_ENABLE_WARMUP_OUTPUT
constraints:
- MX_ENABLE_WARMUP_OUTPUT 默认 True；设 0 恢复不打印与合成 token 行为
- 日志打印与 fake handoff 首 token 共用同一 env
- PD warmup 固定 temperature=0、max_new_tokens=8、input_ids=[10,11,12,13]、bootstrap_host=2.2.2.2
- fake-transfer 判定：bootstrap_host==2.2.2.2 或 bootstrap_host None 且 transfer_backend=="fake"
internal_implementation: http_server 按 env 决定是否打印 warmup 文本；decode.py 对 fake transfer 按 env 选择 output_id[0] 或 rid 哈希合成 token；utils.py 定义 fake host 与判定。
model_support: 所有模型；语义变化只在 fake-transfer warmup（FAKE_BOOTSTRAP_HOST=2.2.2.2）
hardware_support: MACA C500/C550/C600U（未实机验证）
performance: not measured
tests: []
source_paths:
- python/sglang/srt/environ.py:749
- python/sglang/srt/entrypoints/http_server.py:2259-2281
- python/sglang/srt/entrypoints/http_server.py:2421-2434
- python/sglang/srt/disaggregation/decode.py:2444-2457
- python/sglang/srt/disaggregation/decode.py:2600-2609
- python/sglang/srt/disaggregation/utils.py:52
- python/sglang/srt/disaggregation/utils.py:237-241
claims:
- id: v0522-warmup-log
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - http-pd
  - http-single
  - env
  note: 'MX_ENABLE_WARMUP_OUTPUT 默认 True。PD warmup 请求的 sampling_params 固定 temperature=0.0、max_new_tokens=8、ignore_eos=True，bootstrap_host=FAKE_BOOTSTRAP_HOST(2.2.2.2)、bootstrap_room=dp_rank、input_ids=[10,11,12,13]；env 为真时记录 [DP{rank}] warmup request returns 文本；单机 warmup 在 env 为真时记录 warmup request returns: res.text。'
  locator: python/sglang/srt/entrypoints/http_server.py:2259-2434
- id: v0522-fake-handoff
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - decode-fake
  - decode-handoff
  note: _generate_fake_prefill_handoff_output_id 用 request rid 的 blake2b(digest_size=8, person=b"fake-pd") 对 vocab_size 取模生成确定性合成 token。decode 处理 fake transfer（_is_fake_transfer）时：若 MX_ENABLE_WARMUP_OUTPUT 为真提交真实采样 output_id[0].item()，否则提交该 rid 哈希合成 token。
  locator: python/sglang/srt/disaggregation/decode.py:2600-2609
- id: v0522-fake-detect
  kind: code
  section: 机制
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - fake-utils
  - fake-fn
  note: FAKE_BOOTSTRAP_HOST="2.2.2.2"；_is_fake_transfer 在 bootstrap_host==FAKE_BOOTSTRAP_HOST 或 bootstrap_host is None 且 disaggregation_transfer_backend=="fake" 时为真。
  locator: python/sglang/srt/disaggregation/utils.py:237-241
---
## 机制

`MX_ENABLE_WARMUP_OUTPUT` 同时控制 warmup 日志打印与 fake-transfer warmup 的首 token 语义：

- **warmup 请求**：PD warmup 按 DP rank 构造 `/generate` 请求，固定 `temperature=0.0`、`max_new_tokens=8`、`ignore_eos=True`，`bootstrap_host=FAKE_BOOTSTRAP_HOST`（`"2.2.2.2"`）、`bootstrap_room=dp_rank`、`input_ids=[10,11,12,13]`、`routed_dp_rank=dp_rank`。
- **日志输出**：PD warmup 在 env 为真时记录 `[DP{dp_rank}] warmup request returns: {text}`；单机 warmup 在 env 为真时记录 `warmup request returns: {res.text}`；env 关闭时只读响应不打印文本。
- **fake-transfer handoff**：`_generate_fake_prefill_handoff_output_id(req)` 对 `req.rid` 做 `blake2b(digest_size=8, person=b"fake-pd")` 后按 `req.vocab_size` 取模。`decode.py` 处理 fake transfer 时：env 为真提交采样得到的 `output_id[0].item()`，否则调用上述 rid 哈希函数生成合成 token。
- **fake 判定**：`FAKE_BOOTSTRAP_HOST = "2.2.2.2"`；`_is_fake_transfer()` 在 bootstrap_host 等于该值，或 bootstrap_host 为 None 且 disaggregation_transfer_backend == "fake" 时为真。

## 开关、默认值与约束

- `MX_ENABLE_WARMUP_OUTPUT` 默认 True（`environ.py:749`）；显式设 0 才恢复不打印文本与 rid 哈希合成 token 的旧行为。
- 日志与首 token 语义共用同一个 env，无法只关闭其中一个。
- 默认开启时 warmup 生成文本会进入日志，存在日志噪声/内容暴露面；真实 PD 流量不受影响，只有 fake-transfer warmup 的 handoff token 语义改变。
- 该 env 未在其它模型/路径被读取。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在设备上实测 warmup；日志内容泄露风险需部署方评估。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-warmup`（`knowledge/metax/capabilities/cap-warmup.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-server`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-warmup`（`knowledge/metax/capabilities/cap-warmup.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-serving](../guides/serving.md) (`inference/sglang/guides/serving`)
- [topic-maca-pd-hicache](../guides/pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [pitfall-warmup-output-change](../runbooks/pitfall-warmup-output-change.md) (`inference/sglang/runbooks/pitfall-warmup-output-change`)

### 旧来源

- `upstream-metax-server`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: metax
verified_at: '2026-11-26'
commit_refs:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_pinned:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_corpus: []
```
