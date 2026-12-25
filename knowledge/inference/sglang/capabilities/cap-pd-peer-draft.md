---
type: Capability
title: PD peer draft 数声明（0522）
description: SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS 默认 5，用于 PD prefill 声明 decode 的 draft 数；_pd_peer_num_draft_tokens 仅在 prefill 使用声明值，SWA ring 按 sliding_window+max(local,declared-1,0) 计算，必须与 decode 的 gamma+1 一致。
tags:
- task.lookup
- topic.kv_cache
- topic.deployment
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L726-L733
  locator: python/sglang/srt/environ.py:726-733
  role: reference
- key: peer-fn
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L68-L138
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:68-138
  role: implementation
- key: swa-ring
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L172-L178
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:172-178
  role: implementation
- key: gamma
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/speculative_hook.py#L737-L776
  locator: python/sglang/srt/arg_groups/speculative_hook.py:737-776
  role: constraint
- key: dspark-gamma
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/dspark_components/dspark_config.py#L21
  locator: python/sglang/srt/speculative/dspark_components/dspark_config.py:21
  role: reference
- key: fields-spec
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/spec.py#L78-L81
  locator: python/sglang/srt/arg_groups/fields/spec.py:78-81
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-pd-peer-draft.yaml
  locator: knowledge/metax/capabilities/cap-pd-peer-draft.yaml
  role: reference
aliases:
- cap-pd-peer-draft
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS
- --speculative-num-draft-tokens
- --speculative-dspark-block-size
constraints:
- env 默认 5（docstring 的 unset 返回 0 与代码默认不一致）
- 非投机 PD 必须显式设 0；PD prefill 声明值必须等于 decode 的 --speculative-num-draft-tokens（gamma+1）
- 只影响 PD prefill；非 PD 与 decode 返回 0
- SWA ring=sliding_window+max(local, declared-1, 0)；compress ring 取 max(local, declared)
- gamma 解析：block-size → checkpoint block_size → gamma=7（仅当 num-draft-tokens 也未设）
internal_implementation: _pd_peer_num_draft_tokens 读取 env 并判断 disaggregation_mode；_effective_num_draft_tokens 取 max；get_swa_ring_size/get_compress_state_ring_size 映射实际 ring 宽度。
model_support: DSV4/V4.1 的 PD 分离 + 投机（DSpark/EAGLE）
hardware_support: MACA C500/C550/C600U（未实机验证）
performance: not measured
tests: []
source_paths:
- python/sglang/srt/environ.py:726-733
- python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:68-178
- python/sglang/srt/arg_groups/speculative_hook.py:737-776
- python/sglang/srt/arg_groups/fields/spec.py:78-81
claims:
- id: v0522-peer-fn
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
  - env
  - peer-fn
  note: SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS 默认 5（EnvInt(5)）。_pd_peer_num_draft_tokens 读取 declared=int(env 或 0)：<=0 返回 0；尝试读取 disaggregation_mode，若不是 prefill 返回 0；disagg bag 尚未发布时异常兜底返回 declared；若为 prefill 返回 declared。注意 docstring 写 unset 返回 0，但 env 默认是 5，因此实际默认声明值为 5。
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:68-138
- id: v0522-ring-formulas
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
  - peer-fn
  - swa-ring
  note: _effective_num_draft_tokens = max(local speculative_num_draft_tokens 或 0, declared peer)。get_swa_ring_size = sliding_window + max(local(投机时 draft_tokens-1 else 0), declared-1, 0)。resolve_compress_state_ring_size 用 effective 值；c4 非投机 8/投机 16，c128 非 online 128/256，online c128 1。
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:122-178
- id: v0522-gamma-window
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
  - gamma
  - dspark-gamma
  - fields-spec
  note: --speculative-dspark-block-size 定义 gamma，verify window=gamma+1（并设置 --speculative-num-draft-tokens）；未显式 block-size 时读 draft checkpoint，只有两项都未设才回落默认 gamma=7。因此 peer 声明值应等于 decode 的 --speculative-num-draft-tokens（gamma+1），非投机 PD 应显式设 0。
  locator: python/sglang/srt/arg_groups/speculative_hook.py:737-776
---
## 机制

PD prefill 节点不加载 draft 模型，但 c4/c128 compress-state ring 与 SWA ring 的形状必须与 decode 端一致，否则 PD 会话会因 item length mismatch 被拒。

- `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS`（默认 5）声明 decode peer 的 draft token 数。
- `_pd_peer_num_draft_tokens()`：`declared = int(env 或 0)`；`declared <= 0` 返回 0；若 `get_disagg().disaggregation_mode != "prefill"` 返回 0；若 disagg bag 尚未发布（异常）则信任显式声明返回 `declared`；否则返回 `declared`。
- `_effective_num_draft_tokens()` 取 `max(local speculative_num_draft_tokens 或 0, declared)`。
- `get_swa_ring_size(sliding_window, is_speculative)` 为 `sliding_window + max(local, declared - 1, 0)`，其中 local 在投机时为 `speculative_num_draft_tokens - 1`，否则 0。
- `get_compress_state_ring_size(ratio, effective)`：ratio 4 非投机 8、投机 16；ratio 128 非 online 非投机 128、投机 256；online c128 为 1；ratio 2 按 2 的幂取 `1 << (drafts+1).bit_length()`。
- gamma 与 verify 窗口：`--speculative-dspark-block-size` 优先；否则读 draft checkpoint block_size；若两者和 `--speculative-num-draft-tokens` 都未设才默认 gamma=7；`speculative_num_draft_tokens = gamma + 1`。

## 开关、默认值与约束

- **默认值陷阱**：`SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` 的 env 默认是 5，而函数 docstring 写 unset 返回 0；实际未设置时 declared=5。非投机 PD 必须显式设 0，否则 prefill 仍按 peer=5 加宽 ring。
- 必须等于 decode 的 `--speculative-num-draft-tokens`（= gamma+1）：gamma=5 → 6；gamma=7 → 8。
- 默认 5 会造成 SWA ring 少槽：decode=6 时 peer 取 4 对 local 5；decode=8 时 4 对 7；代码注释指出会报 `swa item length mismatch`。
- 该声明只影响 PD prefill 的形状预算；非 PD 与 decode 返回 0。
- 典型 gamma 解析：`--speculative-dspark-block-size` > checkpoint block_size > DEFAULT_DSPARK_GAMMA=7（且仅在 `--speculative-num-draft-tokens` 也未设置时）。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 GPU 上实测 swa item length mismatch 报错路径。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-pd-peer-draft`（`knowledge/metax/capabilities/cap-pd-peer-draft.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-dspark`、`upstream-metax-pd`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-pd-peer-draft`（`knowledge/metax/capabilities/cap-pd-peer-draft.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-pd-hicache](../guides/pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [topic-maca-spec](../guides/speculative.md) (`inference/sglang/guides/speculative`)
- [cap-swa-ring](cap-swa-ring.md) (`inference/sglang/capabilities/cap-swa-ring`)
- [cap-dspark](cap-dspark.md) (`inference/sglang/capabilities/cap-dspark`)
- [pitfall-pd-swa-mismatch](../runbooks/pitfall-pd-swa-mismatch.md) (`inference/sglang/runbooks/pitfall-pd-swa-mismatch`)

### 旧来源

- `upstream-metax-dspark`
- `upstream-metax-pd`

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
