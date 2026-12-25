---
type: Capability
title: online C128 投机（0522）
description: online C128 在 OPT_USE_ONLINE_COMPRESS + 实验性 MTP/DSPARK env 下启用，ratio-128 ring 固定为 1，verify 上限 8（DSpark block-size<=7），ragged verify 通过 verify_lens/extend_start_loc 传入，commit 只提交接受前缀。
tags:
- task.lookup
- topic.speculative_decoding
- topic.kv_cache
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1676-L1679
  locator: python/sglang/srt/environ.py:1676-1679
  role: reference
- key: max-verify
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py#L19
  locator: python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py:19
  role: reference
- key: enabled
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py#L66-L78
  locator: python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py:66-78
  role: implementation
- key: verify
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py#L85-L110
  locator: python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py:85-110
  role: implementation
- key: commit
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py#L220-L261
  locator: python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py:220-261
  role: implementation
- key: num-verify
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py#L263-L276
  locator: python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py:263-276
  role: constraint
- key: pool-config
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L1278-L1316
  locator: python/sglang/srt/model_executor/pool_configurator.py:1278-1316
  role: constraint
- key: ring
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L56-L91
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:56-91
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-online-c128.yaml
  locator: knowledge/metax/capabilities/cap-online-c128.yaml
  role: reference
aliases:
- cap-online-c128
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: partially_supported
public_api:
- SGLANG_OPT_USE_ONLINE_COMPRESS
- SGLANG_EXPERIMENTAL_ONLINE_C128_MTP
- SGLANG_EXPERIMENTAL_ONLINE_C128_DSPARK
- SGLANG_DSV4_COMPRESS_STATE_DTYPE
- --speculative-dspark-block-size
constraints:
- OPT_USE_ONLINE_COMPRESS / EXPERIMENTAL_ONLINE_C128_MTP / DSPARK 默认 False；COMPRESS_STATE_DTYPE 默认 float32
- 投机启用需算法匹配对应 experimental env；draft worker 恒关闭
- ONLINE_C128_MAX_VERIFY_TOKENS=8；投机 max draft tokens 必须 0< <=8，DSpark block-size<=7
- ONLINE_C128 非 HIP 且 env 开启时 ring_size=1；投机但无 experimental 开关会 AssertionError
- verify_lens/extend_start_loc 来自 RaggedVerifyLayout；commit_pending 仅提交接受前缀
internal_implementation: OnlineC128MTPController 管理 enabled/verify/commit 上下文；get_compress_state_ring_size 将 online c128 ring 收敛为 1；pool_configurator 断言投机上限。
model_support: DSV4/DSV4.1 DSpark 与 experimental EAGLE MTP 路径
hardware_support: MACA C500/C550/C600U（_is_hip 时 ONLINE_C128 被关闭）（代码/配置路径，未实机验证）
performance: not measured
tests:
- test/registered/kernels/ops/attention/test_online_c128_spec_states.py
- test/registered/unit/model_executor/test_pool_configurator.py
source_paths:
- python/sglang/srt/environ.py:1676-1679
- python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py:19-276
- python/sglang/srt/model_executor/pool_configurator.py:1278-1316
- python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:56-91
claims:
- id: v0522-enable
  kind: code
  section: 开关、默认值与约束
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - enabled
  - env
  note: OnlineC128MTPController.enabled：SGLANG_OPT_USE_ONLINE_COMPRESS 为假直接 False；draft worker 返回 False；DSpark 需 SGLANG_EXPERIMENTAL_ONLINE_C128_DSPARK；其余算法需 SGLANG_EXPERIMENTAL_ONLINE_C128_MTP 且 is_eagle 且 mtp_enabled。两个 experimental env 与 OPT_USE_ONLINE_COMPRESS 默认均 False；SGLANG_DSV4_COMPRESS_STATE_DTYPE 默认 float32。
  locator: python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py:66-78
- id: v0522-verify-window
  kind: code
  section: 开关、默认值与约束
  scope:
    platforms:
    - c500
    - c550
    - c600u
    framework: sglang
    branch: v0522
  evidence:
  - max-verify
  - num-verify
  - pool-config
  note: ONLINE_C128_MAX_VERIFY_TOKENS=8。pool_configurator 在 OPT_USE_ONLINE_COMPRESS 开启时：非投机允许；投机仅允许 EAGLE+MTP 或 DSPARK+DSPARK env 的组合，要求 online_c128_mtp_max_draft_tokens>0 且 <=8，报错文案提示 DSpark --speculative-dspark-block-size<=7。_num_verify_tokens 只在 0<num_verify_tokens<=min(max_draft_tokens,8) 时返回该值，否则返回 0。
  locator: python/sglang/srt/model_executor/pool_configurator.py:1278-1316
- id: v0522-ring-size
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
  - ring
  note: ONLINE_C128 = not _is_hip and SGLANG_OPT_USE_ONLINE_COMPRESS.get()。get_compress_state_ring_size 对 compress_ratio==128 且 ONLINE_C128 时返回 1；若投机且 MTP/DSPARK experimental 都未开则 AssertionError。非 online 时 c4 ring 非投机 8/投机 16，c128 非投机 128/投机 256；compress_ratio 2 非投机 2、投机按 >=2+drafts 的 2 次幂。
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:56-91
- id: v0522-verify-commit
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
  - verify
  - commit
  note: begin_verify 在 ragged_layout 存在时把 verify_lens/extend_start_loc 复制到 backend 缓冲区并保存 detach 后的请求索引/序列长度；commit_pending 对每层调用 JIT commit_pending，传 seq_lens、req_pool_indices、req_to_token、pending_seq_lens、main_state、state_slot_offset 与请求槽数，完成后 clear 上下文。
  locator: python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py:85-261
---
## 机制

online C128 把 ratio-128 压缩状态从原始 token ring 改为一请求一份状态（ring_size=1），投机解码时按共享的 verify 参数提交接受前缀：

- **启用门控**：`OnlineC128MTPController.enabled()` 要求 `SGLANG_OPT_USE_ONLINE_COMPRESS=True` 且非 draft worker；DSpark 还需 `SGLANG_EXPERIMENTAL_ONLINE_C128_DSPARK=True`；其它投机需 `SGLANG_EXPERIMENTAL_ONLINE_C128_MTP=True` 且算法为 EAGLE 且 `mtp_enabled`。不打开的投机算法会被池配置断言拒绝。
- **verify 上限**：Python 侧 `ONLINE_C128_MAX_VERIFY_TOKENS=8`；池配置要求投机时 `online_c128_mtp_max_draft_tokens` 在 `(0, 8]` 内，报错提示 DSpark 的 `--speculative-dspark-block-size <= 7`。`_num_verify_tokens()` 同时 clamp 到 `min(max_draft_tokens, 8)`，超出则返回 0。
- **ragged verify 与提交**：`begin_verify()` 从 `RaggedVerifyLayout` 复制 `verify_lens` / `extend_start_loc` 到 backend buffer 并保存请求索引和 seq_lens；`commit_pending()` 逐层调 JIT 的 `commit_pending` 传入 `seq_lens`、`req_pool_indices`、`req_to_token`、pending seq lens、状态槽偏移与请求槽数，结束后 clear。
- **ring 尺寸**：`get_compress_state_ring_size(128, ...)` 在 `ONLINE_C128=True` 时返回 1；c4/c128 常规投机 ring 为 16/256、非投机 8/128；ratio 2 按 2 的幂向上取整。
- **状态 dtype**：`SGLANG_DSV4_COMPRESS_STATE_DTYPE` 默认 `float32`。

## 开关、默认值与约束

- `SGLANG_OPT_USE_ONLINE_COMPRESS`、`SGLANG_EXPERIMENTAL_ONLINE_C128_MTP`、`SGLANG_EXPERIMENTAL_ONLINE_C128_DSPARK` 默认均 False；`SGLANG_DSV4_COMPRESS_STATE_DTYPE` 默认 `float32`（`environ.py:1676-1679`）。
- 只开 `SGLANG_OPT_USE_ONLINE_COMPRESS` 不给投机放行：投机还必须有对应 experimental env 与算法匹配。
- verify 上限 8 在 Python 常量与 pool config 断言中体现，超限时 `_num_verify_tokens` 返回 0。
- draft worker 恒关闭 online C128。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 MACA 实机验证 online C128 正确性/性能。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-online-c128`（`knowledge/metax/capabilities/cap-online-c128.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-dspark`、`upstream-metax-memory`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-online-c128`（`knowledge/metax/capabilities/cap-online-c128.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`partially_supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-spec](../guides/speculative.md) (`inference/sglang/guides/speculative`)
- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [cap-dspark](cap-dspark.md) (`inference/sglang/capabilities/cap-dspark`)
- [cap-swa-ring](cap-swa-ring.md) (`inference/sglang/capabilities/cap-swa-ring`)

### 旧来源

- `upstream-metax-dspark`
- `upstream-metax-memory`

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
