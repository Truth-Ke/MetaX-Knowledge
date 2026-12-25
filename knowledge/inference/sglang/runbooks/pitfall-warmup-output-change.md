---
type: Runbook
title: MX_ENABLE_WARMUP_OUTPUT 默认 True：fake-PD 首 token 改用真实采样并打印 warmup 日志
description: v0522 warmup 输出开关的双重作用：warmup 响应日志与 fake-PD handoff 首 token（真实采样 vs rid blake2b 确定性合成），以及诊断与回退。
tags:
- task.debugging
- topic.model_serving
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env-warmup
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
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/entrypoints/http_server.py#L2420-L2434
  locator: python/sglang/srt/entrypoints/http_server.py:2420-2434
  role: implementation
- key: decode-fake
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/decode.py#L2444-L2457
  locator: python/sglang/srt/disaggregation/decode.py:2444-2457
  role: implementation
- key: decode-handoff
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/decode.py#L2594-L2609
  locator: python/sglang/srt/disaggregation/decode.py:2594-2609
  role: implementation
- key: disagg-utils
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/utils.py#L52
  locator: python/sglang/srt/disaggregation/utils.py:52
  role: reference
- key: disagg-utils2
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/utils.py#L237-L241
  locator: python/sglang/srt/disaggregation/utils.py:237-241
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/pitfalls/pitfall-warmup-output-change.yaml
  locator: knowledge/metax/pitfalls/pitfall-warmup-output-change.yaml
  role: reference
aliases:
- pitfall-warmup-output-change
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
symptoms:
- fake-PD warmup 首 token 变为真实采样值、启动日志打印 warmup 返回文本；依赖确定性首 token 的回归/对比脚本漂移。
steps:
- 确认 MX_ENABLE_WARMUP_OUTPUT 值（默认 True）。
- 日志搜 warmup request returns 或 [DPn] warmup request returns。
- 对比 env=1/0 的 fake-PD 首 token：1 为真实采样 output_id[0]，0 为 rid blake2b 哈希。
- 确认是否为 fake transfer（bootstrap_host 2.2.2.2 或 bootstrap_host None+fake backend）。
exit_criteria:
- v0522 environ.py:749 默认 True，decode.py:2600-2609 分支与 http_server.py 日志分支核对通过。
- 设 MX_ENABLE_WARMUP_OUTPUT=0 后无 warmup 文本且 fake-PD 首 token 回到确定性值。
- 非 fake 请求首 token 行为不受影响。
rollback: 需要确定性 fake-PD 首 token 时设 MX_ENABLE_WARMUP_OUTPUT=0；只想去日志没有独立开关，需改代码解耦，不能混用旧分支假设。
claims:
- id: v0522-warmup-output
  kind: code
  section: 根因
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - env-warmup
  - http-pd
  - http-single
  - decode-fake
  - decode-handoff
  - disagg-utils
  - disagg-utils2
  note: 'MX_ENABLE_WARMUP_OUTPUT 默认 True（environ.py:749）。PD warmup 请求固定 sampling_params temperature=0.0、max_new_tokens=8、ignore_eos=True，bootstrap_host=FAKE_BOOTSTRAP_HOST("2.2.2.2")，bootstrap_room=dp_rank，input_ids=[10,11,12,13]；env 为真时读取响应并 logger.info("[DP{dp_rank}] warmup request returns: {text}")，否则只 read 不打印（http_server.py:2259-2281）；单机 warmup 同样在 env 真时记录 res.text（:2432-2433）。_is_fake_transfer(req) 判断 bootstrap_host=="2.2.2.2" 或 (bootstrap_host is None 且 backend=="fake")。decode handoff 对 fake transfer：env 为真时 committed_output_id=output_id[0].item()（真实采样），否则 _generate_fake_prefill_handoff_output_id(req)（blake2b(digest_size=8, person=b"fake-pd") 对 rid 哈希 % vocab_size）；非 fake transfer 一律用 output_id[0]。同一 env 同时控制日志与首 token 语义。'
  locator: python/sglang/srt/disaggregation/decode.py:2594-2609
- id: v0522-warmup-check
  kind: code
  section: 验证
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - env-warmup
  - http-pd
  - decode-handoff
  - disagg-utils2
  note: 核验：env 默认 True；PD warmup 日志格式 [DPn] warmup request returns:；单机 warmup request returns:；fake transfer 判定 FAKE_BOOTSTRAP_HOST="2.2.2.2"；env=0 时 fake-PD 首 token 为 rid blake2b 确定性值，非 fake 请求仍用 output_id[0]。当前没有只关日志但保留真实首 token 的独立开关。
  locator: python/sglang/srt/entrypoints/http_server.py:2259-2281
---
## 症状

fake-PD warmup 的首 token 是真实采样值，不是旧基线的确定性合成值；启动日志里会打印每个 DP rank 或单机 warmup 的返回文本。依赖 warmup 首 token 复现性的对比/回归脚本会漂移。

## 环境

```yaml
frameworks:
- sglang-maca
hardware:
- maca
branches:
- v0522
```

## 根因

- `MX_ENABLE_WARMUP_OUTPUT` 默认 True（`environ.py:749`），同时控制两件事：
  1. **日志**：PD warmup（`http_server.py:2259-2281`）固定请求 `temperature=0.0`、`max_new_tokens=8`、`ignore_eos=True`、`bootstrap_host=FAKE_BOOTSTRAP_HOST("2.2.2.2")`、`bootstrap_room=dp_rank`、`input_ids=[10,11,12,13]`；env 为真时读取响应并记录 `[DP{dp_rank}] warmup request returns: {text}`。单机 warmup（`:2432-2433`）记录 `warmup request returns: {res.text}`。
  2. **fake-PD handoff 首 token 语义**：`_is_fake_transfer(req)`（`disaggregation/utils.py:237-241`）判断 `bootstrap_host == "2.2.2.2"`（`FAKE_BOOTSTRAP_HOST`，`utils.py:52`）或 `bootstrap_host is None && transfer_backend == "fake"`。decode handoff（`decode.py:2600-2609`）在 fake transfer 且 env 为真时取 `output_id[0].item()`（真实采样）；env 为假时才调用 `_generate_fake_prefill_handoff_output_id`（`:2444-2457`），用 `blake2b(rid, digest_size=8, person=b"fake-pd") % vocab_size` 生成确定性 token。非 fake 请求始终用 `output_id[0]`。
- 由于日志与首 token 共用同一个 env，无法只关日志而保留真实采样首 token（需改代码解耦）。

## 诊断步骤

1. 确认进程内 `MX_ENABLE_WARMUP_OUTPUT` 值（默认 True）。
2. 启动日志搜 `warmup request returns:`（单机）或 `[DPn] warmup request returns:`（PD）。
3. 对同一 fake-PD 请求对比 `MX_ENABLE_WARMUP_OUTPUT=1` 与 `=0` 的首 token：1 为真实采样，0 为 rid 的 blake2b 哈希值。
4. 确认请求是否为 fake transfer（`bootstrap_host=="2.2.2.2"` 或 `bootstrap_host is None && backend=="fake"`）；普通 PD 请求不受 fake handoff 分支影响（仍用 output_id[0]）。

## 修复

- 需要旧基线的确定性 fake-PD 首 token 时显式设 `MX_ENABLE_WARMUP_OUTPUT=0`。
- 只想去掉日志、保留真实首 token：没有单独开关；需在本地代码中把两处 env 读取解耦（本卡不提供代码修改）。
- 对比脚本可固定 env 值并在基线中记录；普通非 fake 请求无需调整。

## 验证

- 设置 `MX_ENABLE_WARMUP_OUTPUT=0` 后启动日志不再打印 warmup 返回文本，fake-PD 首 token 回到 `blake2b(rid, person="fake-pd") % vocab_size` 的确定性值。
- 源码核对：`environ.py:749`、`http_server.py:2259-2281,2420-2434`、`decode.py:2444-2457,2594-2609`、`disaggregation/utils.py:52,237-241`。

## 影响版本

- v0522（`dab23465`）

## 限制

- 未在 GPU 实测首 token/日志行为；由 v0522 源码推导。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`pitfall-warmup-output-change`（`knowledge/metax/pitfalls/pitfall-warmup-output-change.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Runbook`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`pitfall-warmup-output-change`（`knowledge/metax/pitfalls/pitfall-warmup-output-change.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`pitfall`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-serving](../guides/serving.md) (`inference/sglang/guides/serving`)
- [topic-maca-pd-hicache](../guides/pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [topic-maca-deploy-checklist](../guides/deploy-checklist.md) (`inference/sglang/guides/deploy-checklist`)

### 旧来源

- `doc-main-guide`
- `src-metax-docs`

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
