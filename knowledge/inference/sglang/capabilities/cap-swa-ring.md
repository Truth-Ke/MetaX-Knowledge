---
type: Capability
title: SWA/compress ring 尺寸与 PD 对齐（0522）
description: get_compress_state_ring_size 按压缩比与 draft 数定 ring：c4 8/16、c128 128/256、online c128=1；SWA ring = sliding_window + max(local, peer-1, 0)；copy_packed_tokens 对 bf16 按元素宽度处理。
tags:
- task.lookup
- topic.kv_cache
- topic.attention
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: ring
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L56-L91
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:56-91
  role: implementation
- key: peer
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L94-L138
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:94-138
  role: implementation
- key: swa
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L172-L178
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:172-178
  role: implementation
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1676-L1679
  locator: python/sglang/srt/environ.py:1676-1679
  role: reference
- key: window
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/dsv41_request_window.py#L126-L153
  locator: python/sglang/srt/mem_cache/dsv41_request_window.py:126-153
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-swa-ring.yaml
  locator: knowledge/metax/capabilities/cap-swa-ring.yaml
  role: reference
aliases:
- cap-swa-ring
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- --speculative-num-draft-tokens
- SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS
- SGLANG_OPT_USE_ONLINE_COMPRESS
constraints:
- c4 ring 非投机 8/投机 16；c128 非 online 128/256；online c128=1
- online c128 投机需 MTP 或 DSPARK experimental env
- SWA ring=sliding_window+max(local, peer-1, 0)；两端必须逐字节一致
- 非投机 PD 必须显式把 SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS 设 0
- bf16 replay 拷贝按元素宽度（shape//page_size）而非 layout 字节宽处理
internal_implementation: get_compress_state_ring_size 与 get_swa_ring_size 计算 ring 宽度；_effective_num_draft_tokens 合并 local 与 peer 声明；copy_packed_tokens 按 dtype 与 element_size 处理 bf16/量化布局。
model_support: DSV4/V4.1 的 c4/c128 压缩状态与 SWA 窗口；DSpark/EAGLE 共用 ring
hardware_support: MACA C500/C550/C600U（未实机验证）
performance: not measured
tests: []
source_paths:
- python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:56-91
- python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:94-138
- python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:172-178
- python/sglang/srt/environ.py:1676-1679
- python/sglang/srt/mem_cache/dsv41_request_window.py:126-153
claims:
- id: v0522-ring-formula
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
  note: get_compress_state_ring_size(compress_ratio, num_draft_tokens)：ratio 4 非投机 8、投机 16；ratio 128 非 online 非投机 128、投机 256；ONLINE_C128（非 HIP 且 SGLANG_OPT_USE_ONLINE_COMPRESS 开启）时 ratio 128 固定 1（投机需 MTP/DSPARK experimental 开关，否则 AssertionError）；ratio 2 非投机 2、投机按 >=2+drafts 的 2 的幂。
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:56-91
- id: v0522-swa-pd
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
  - peer
  - swa
  note: '_effective_num_draft_tokens = max(local_spec_num_draft_tokens, declared_peer)；get_swa_ring_size = sliding_window + max(local(spec? draft_tokens-1 : 0), declared-1, 0)；_pd_peer_num_draft_tokens 仅在 PD prefill 且声明值 >0 时生效，非 PD 返回 0。'
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:94-178
- id: v0522-bf16-copy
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
  - window
  note: copy_packed_tokens 按 src.element_size() 换算元素宽度；当 src.dtype==torch.bfloat16 时用 src.shape[1]//page_size 作为 data_width 且 scale_width=0，否则按 layout.data_bytes/scale_bytes 除以元素大小。
  locator: python/sglang/srt/mem_cache/dsv41_request_window.py:126-153
- id: v0522-env-defaults
  kind: declaration
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - env
  note: SGLANG_OPT_USE_ONLINE_COMPRESS、SGLANG_EXPERIMENTAL_ONLINE_C128_MTP、SGLANG_EXPERIMENTAL_ONLINE_C128_DSPARK 默认 False；SGLANG_DSV4_COMPRESS_STATE_DTYPE 默认 float32。
  locator: python/sglang/srt/environ.py:1676-1679
---
## 机制

- **compress state ring**：`get_compress_state_ring_size(compress_ratio, num_draft_tokens)`：
  - `compress_ratio == 4`：非投机 8，投机 16；
  - `compress_ratio == 128`：`ONLINE_C128`（`not is_hip and SGLANG_OPT_USE_ONLINE_COMPRESS`）时为 1，但投机时必须开启 MTP 或 DSpark experimental env 否则 `AssertionError`；非 online 非投机 128、投机 256；
  - `compress_ratio == 2`：非投机 2；投机为不小于 `2 + drafts` 的 2 的幂。
- **SWA ring**：`get_swa_ring_size(sliding_window, is_speculative)` 返回 `sliding_window + max(local, declared_peer - 1, 0)`；`local` 在投机时取 `speculative_num_draft_tokens - 1`，否则 0。`_effective_num_draft_tokens()` 对 compress ring 取 `max(local speculative_num_draft_tokens, declared peer)`。
- **PD peer 声明**：`SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` 默认 5；仅在 PD prefill 且声明值 >0 时生效；非 PD/decode 返回 0。两端形状不一致会触发 PD 传输的 `swa item length mismatch`。
- **bf16 replay 拷贝**：`copy_packed_tokens()` 按 `src.element_size()` 换算宽度；`src.dtype is torch.bfloat16` 时 `data_width=src.shape[1]//page_size` 且 `scale_width=0`，其余按 `layout.data_bytes/scale_bytes` 除以元素大小。这样 bf16 池按元素索引而不是量化字节布局处理。

## 开关、默认值与约束

- `SGLANG_OPT_USE_ONLINE_COMPRESS`、`SGLANG_EXPERIMENTAL_ONLINE_C128_MTP`、`SGLANG_EXPERIMENTAL_ONLINE_C128_DSPARK` 默认 False；`SGLANG_DSV4_COMPRESS_STATE_DTYPE` 默认 float32。
- online c128 需 `SGLANG_OPT_USE_ONLINE_COMPRESS=1`；投机则还要对应 MTP/DSPARK 实验开关。
- 非投机 PD 应把 `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` 显式设 0，否则默认 5 会改变 prefill 的 SWA/compress ring。
- ring 形状必须与 decode 端一致；否则传输按 `dst_ptr + dst_index * src_item_len` 寻址时会报 item length mismatch。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 GPU 上复测 ring mismatch；性能未测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-swa-ring`（`knowledge/metax/capabilities/cap-swa-ring.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-memory`、`upstream-metax-dspark`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-swa-ring`（`knowledge/metax/capabilities/cap-swa-ring.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [topic-maca-spec](../guides/speculative.md) (`inference/sglang/guides/speculative`)
- [cap-pd-peer-draft](cap-pd-peer-draft.md) (`inference/sglang/capabilities/cap-pd-peer-draft`)
- [cap-online-c128](cap-online-c128.md) (`inference/sglang/capabilities/cap-online-c128`)
- [cap-kv-geometry](cap-kv-geometry.md) (`inference/sglang/capabilities/cap-kv-geometry`)
- [pitfall-pd-swa-mismatch](../runbooks/pitfall-pd-swa-mismatch.md) (`inference/sglang/runbooks/pitfall-pd-swa-mismatch`)

### 旧来源

- `upstream-metax-memory`
- `upstream-metax-dspark`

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
