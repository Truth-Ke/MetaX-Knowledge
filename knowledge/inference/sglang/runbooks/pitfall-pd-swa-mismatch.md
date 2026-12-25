---
type: Runbook
title: PD peer draft 数不等于 gamma+1：SWA/state item length mismatch
description: v0522 PD prefill/decode ring 不一致（默认 peer draft=5）导致的 SWA/state stride mismatch 根因、ring 公式、诊断与修复，含 online C128 和 DSV4.1 PD 约束。
tags:
- task.debugging
- topic.kv_cache
- topic.parallelism
- topic.speculative_decoding
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: ring-env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L726-L733
  locator: python/sglang/srt/environ.py:726-733
  role: reference
- key: ring-fn
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L68-L178
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:68-178
  role: implementation
- key: mooncake-conn
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/disaggregation/mooncake/conn.py#L803-L889
  locator: python/sglang/srt/disaggregation/mooncake/conn.py:803-889
  role: implementation
- key: fields-spec
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/spec.py#L78-L81
  locator: python/sglang/srt/arg_groups/fields/spec.py:78-81
  role: reference
- key: spec-gamma
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/speculative_hook.py#L722-L780
  locator: python/sglang/srt/arg_groups/speculative_hook.py:722-780
  role: implementation
- key: v4-hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L304-L331
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:304-331
  role: constraint
- key: env-online
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1676-L1679
  locator: python/sglang/srt/environ.py:1676-1679
  role: reference
- key: online-pool
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L1278-L1316
  locator: python/sglang/srt/model_executor/pool_configurator.py:1278-1316
  role: constraint
- key: env-disagg
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L712
  locator: python/sglang/srt/environ.py:712
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/pitfalls/pitfall-pd-swa-mismatch.yaml
  locator: knowledge/metax/pitfalls/pitfall-pd-swa-mismatch.yaml
  role: reference
aliases:
- pitfall-pd-swa-mismatch
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
symptoms:
- PD 建链后会话被拒，报 SWA/state item length mismatch for paired/positional entries；常见于 P 端未设 SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS（默认 5）与 decode 的 num-draft-tokens 不匹配。
steps:
- 打印两端生效 draft 数（prefill _pd_peer_num_draft_tokens/_effective_num_draft_tokens，decode --speculative-num-draft-tokens）。
- 确认 P 端 env 是否被设置：非投机应 0，gamma=5 应 6，默认 gamma=7 应 8。
- 核对 gamma 解析与 --speculative-num-draft-tokens=gamma+1 校验。
- 检查 online C128 开关/上限 8 与 DSV4.1 static verify/Mooncake/NIXL/DCP=1/decode CP=1。
- 看报错是 paired 还是 positional entry，检查两端 block size 与 KV 布局。
exit_criteria:
- v0522 environ.py:733 默认 5；deepseek_v4_memory_pool.py:68-178 公式核对通过。
- P/D 两端 effective draft 数与 ring 宽度一致，重启后不再报 item length mismatch。
- DSV4.1 约束与 online C128 条件满足。
rollback: P 端把 SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS 设为 decode 的 --speculative-num-draft-tokens（gamma=5→6、gamma=7→8；非投机 0），P/D 一起重启；online C128 需对应 experimental env 且 draft<=8。
claims:
- id: v0522-pd-peer-ring
  kind: code
  section: 根因
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - ring-env
  - ring-fn
  - mooncake-conn
  - fields-spec
  - spec-gamma
  - v4-hook
  - env-online
  - online-pool
  note: SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS 默认 5（environ.py:733）。_pd_peer_num_draft_tokens()：declared<=0→0；非 prefill mode→0；否则 declared；_effective_num_draft_tokens=max(local spec num_draft_tokens or 0, declared)。get_compress_state_ring_size：ratio2 非投机2/投机 pow2>=2+drafts；ratio4 非投机8/投机16；ratio128 online_c128=1（投机需 experimental MTP/DSPARK env 否则 AssertionError），非 online 非投机128/投机256。get_swa_ring_size=sliding_window+max(local(spec?num_draft-1:0), peer(declared-1), 0)。Mooncake _state_stride_mismatch 比较 item_lens：不一致返回 "{state_type} item length mismatch for paired entries src[i]=... dst[j]=..." 或 positional entry 报错（conn.py:803-889）。因此 P 端默认5既不对应非投机0，也不对应 gamma+1（5→6，7→8）；P 端未显式设置时按投机环分配，与 decode 不匹配。
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:68-178
- id: v0522-pd-extra-gates
  kind: code
  section: 验证
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - spec-gamma
  - v4-hook
  - online-pool
  - env-disagg
  note: gamma 解析（speculative_hook.py:722-780）：显式 block-size→checkpoint block_size→仅 num-draft-tokens 未设时默认7；num-draft-tokens 必须=gamma+1 且>=2。DSV4.1 DSpark PD 要求 static verify、transfer backend mooncake/nixl、dcp_size==1、decode CP=1；prefill CP 仅 enable_prefill_cp+interleave（deepseek_v4_hook.py:304-331）。online C128 上限8验证 tokens，pool_configurator 要求投机只能是 EAGLE+MTP 或 DSpark env 且 draft tokens 1..8（DSpark block_size<=7）；bootstrap timeout 默认300s（environ.py:712）。
  locator: python/sglang/srt/arg_groups/speculative_hook.py:722-780
---
## 症状

PD 分离下 prefill 与 decode 建链后会话被拒，报类似 `SWA item length mismatch for paired entries src[i]=... dst[j]=...` 或 `SWA item length mismatch for positional entry ...: prefill=... decode=...`（具体 `state_type` 前缀按传输状态类型）；请求失败而非进程崩溃。该结论由代码路径推导，未在 GPU 上复测。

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

- **默认 5 的陷阱**：`SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` 默认 5（`environ.py:733`）。`_pd_peer_num_draft_tokens()`（`deepseek_v4_memory_pool.py:94-119`）在 `declared<=0` 或非 prefill 模式返回 0，否则返回 `declared`；`_effective_num_draft_tokens()`（`:122-130`）取 `max(local spec num_draft_tokens or 0, declared)`。因此 PD prefill 未显式设置时拿到 5：
  - 非投机 decode（local=0，decode 端 peer=0）需要 P 端 `declared=0`，默认 5 会让 P 端按投机环分配。
  - DSpark gamma=5 需要 decode `--speculative-num-draft-tokens=6`，P 端必须设 `declared=6`；默认 5 使 SWA peer slack 为 `5-1=4` 而不是 `6-1=5`。
  - 默认 gamma=7（仅当 block-size 与 num-draft-tokens 都未设置时）需要 `declared=8`。
- **ring 公式**（`:68-91,172-178`）：
  - compress ratio 2：非投机 2；投机 `1 << (num_draft_tokens+1).bit_length()`（≥2+drafts 的 2 次幂）。
  - ratio 4：非投机 8，投机 16。
  - ratio 128：online c128（`SGLANG_OPT_USE_ONLINE_COMPRESS`）返回 1（投机需 `SGLANG_EXPERIMENTAL_ONLINE_C128_MTP` 或 `..._DSPARK`，否则 AssertionError）；非 online 非投机 128、投机 256。
  - SWA：`sliding_window + max(local(spec?draft_tokens-1:0), declared-1, 0)`。
- **报错路径**：Mooncake `_state_stride_mismatch`（`conn.py:803-889`）按 `dst_ptr + dst_index * src_item_len` 寻址，比较 paired/positional entry 长度；不等即返回 mismatch 字符串，会话被拒。
- **相关约束**：DSV4.1 DSpark PD 要求 static verify、Mooncake/NIXL、DCP=1、decode CP=1（prefill CP 仅 `--enable-prefill-cp --cp-strategy interleave`，`deepseek_v4_hook.py:304-331`）；online C128 投机最多 8 个 verify tokens，DSpark block_size<=7（`pool_configurator.py:1278-1316`）。

## 诊断步骤

1. 打印两端生效的 draft 数：prefill 看 `_pd_peer_num_draft_tokens()` / `_effective_num_draft_tokens()`；decode 看 `--speculative-num-draft-tokens`。
2. 检查 P 端 `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` 是否设置（默认 5，不等于 decode 期望）；非投机 PD 是否显式 0。
3. 对照 gamma：`--speculative-dspark-block-size`、checkpoint `block_size`、是否显式 `--speculative-num-draft-tokens`；验证 num-draft 是否等于 gamma+1 且 >=2。
4. 检查是否开启 online C128（`SGLANG_OPT_USE_ONLINE_COMPRESS` + experimental env）及 draft tokens<=8。
5. 看报错是 paired 还是 positional entry（`conn.py:856-889`），都指向 ring/state 宽度不一致；同时检查 DSV4.1 PD 约束是否满足。
6. 确认 P/D 两端同一 block size 与 target/draft KV 布局（DP attention 场景）。

## 修复

- 在 PD prefill 节点显式设置 `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` 等于 decode 的 `--speculative-num-draft-tokens`：DSpark gamma=5 设 6，默认 gamma=7 设 8；**非投机 PD 必须显式设 0**。
- 确认 decode 的 `--speculative-num-draft-tokens` 与 gamma+1 一致；若两者都没设，DSpark 会回落默认 gamma=7（verify=8）。
- 开启 online C128 时同时设置对应 experimental env，且 draft tokens 1..8（DSpark block_size<=7）。
- 修改后 prefill 与 decode 两侧一起重启，让 ring 预算与分配同时生效。

## 验证

- 两端生效 draft 数一致；重启后 PD 会话不再被 `_state_stride_mismatch` 拒绝。
- v0522 源码核对：`environ.py:733` 默认 5；`deepseek_v4_memory_pool.py:68-178` 公式；`conn.py:803-889` 报错；`speculative_hook.py:722-780` gamma；`deepseek_v4_hook.py:304-331` PD 约束。
- 本次为源码核对，未在 GPU 复测该报错。

## 影响版本

- v0522（`dab23465`）

## 限制

- 未在 GPU 复现该报错；由 v0522 代码路径推导。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`pitfall-pd-swa-mismatch`（`knowledge/metax/pitfalls/pitfall-pd-swa-mismatch.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Runbook`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`pitfall-pd-swa-mismatch`（`knowledge/metax/pitfalls/pitfall-pd-swa-mismatch.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`pitfall`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-pd-hicache](../guides/pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [topic-maca-spec](../guides/speculative.md) (`inference/sglang/guides/speculative`)
- [cap-pd-peer-draft](../capabilities/cap-pd-peer-draft.md) (`inference/sglang/capabilities/cap-pd-peer-draft`)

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
