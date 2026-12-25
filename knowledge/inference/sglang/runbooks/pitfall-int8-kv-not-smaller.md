---
type: Runbook
title: INT8 主 KV 608 B/token 比 FP8 584 B 更大（含页对齐放大）
description: v0522 KVLayout.V4 字节几何：FP8 584 B、INT8 608 B、BF16 1024 B、page_align 576 与小页放大；并区分 index cache 与 DSA/Kimi INT8。
tags:
- task.debugging
- topic.kv_cache
- topic.memory
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: kv-layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L29-L114
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:29-114
  role: reference
- key: kv-page
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L180-L196
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:180-196
  role: implementation
- key: mempool
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py#L355-L382
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:355-382
  role: implementation
- key: index-kind
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/attention/dsv4/index_cache_kind.py#L14-L58
  locator: python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
  role: implementation
- key: kimi
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/kimi_k3_int8.py#L12-L41
  locator: python/sglang/kernels/ops/kvcache/kimi_k3_int8.py:12-41
  role: implementation
- key: dsa-layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsa/kv_cache_layout.py#L20-L42
  locator: python/sglang/kernels/ops/attention/dsa/kv_cache_layout.py:20-42
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/pitfalls/pitfall-int8-kv-not-smaller.yaml
  locator: knowledge/metax/pitfalls/pitfall-int8-kv-not-smaller.yaml
  role: reference
aliases:
- pitfall-int8-kv-not-smaller
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
symptoms:
- 把主 KV 从 FP8 改成 INT8 后容量反而变小：V4 每 token 584→608 B，小页按 576 对齐后折算更高（如 page_size=2 为 864 B/token）。
steps:
- 按实际 layout/dtype/page_size 计算 kv_cache_page_bytes，而非只看每 token 字节。
- 对比 FP8 584 与 INT8 608 以及对齐放大值，检查 --max-total-tokens 与启动 KV 字节。
- 区分 index cache 132/68 B 与主 KV，以及 DSA/Kimi INT8 656 B 布局。
exit_criteria:
- kv_layout.py:29-114,189-196 与 deepseek_v4_memory_pool.py:355-380 字节公式核对通过。
- 同一 --max-total-tokens 下 INT8 池字节大于 FP8，预算按实际对齐值更新。
- index cache 收益与主 KV 分开核算。
rollback: 按实际对齐后的字节重算 KV 预算；不要假设 INT8 主 KV 更省，必要时改回 FP8 或减少并发/上下文。改 dtype 后用启动日志 KV Cache 字节复核。
claims:
- id: v0522-kv-bytes
  kind: code
  section: 根因
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - kv-layout
  - kv-page
  - mempool
  note: KVLayout.V4 data_bytes=576、scale_bytes(fp8)=8、bytes_per_token=584；int8_scale_bytes=32→int8_bytes_per_token=608；bf16_bytes_per_token=1024；page_align(V4)=576。kv_cache_page_bytes 对非 bf16 用 ceil_div(page_size*bytes_per_token, page_align)*page_align（page_bytes 同公式）。deepseek_v4_memory_pool assert V4 bytes_per_token == 448 + 64*2 + scale_bytes（fp8 8→584，int8 32→608），page padded 按 576 对齐。小页放大：page_size=2 int8 2*608=1216→ceil(1216/576)=3→1728 B/page→864 B/token。
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:29-114
- id: v0522-other-kv
  kind: code
  section: 验证
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - index-kind
  - kimi
  - dsa-layout
  note: 其它 KV/index 字节：DSA packed INT8 656 B/token；Kimi-K3 INT8 nope 528 B + rope 128 B（总 656 B，group_size 128）；index cache 行宽 int8/fp8 132 B、bf16 256 B、fp4 68 B；MACA 默认 SGLANG_DSV4_INDEX_CACHE_TYPE=int8。index 收益与主 KV 分开计算。
  locator: python/sglang/srt/layers/attention/dsv4/index_cache_kind.py:14-58
---
## 症状

把主 KV 从 FP8 改成 INT8 以为能省显存，实际 V4 布局每 token 从 584 B 涨到 608 B（scale 从 8 B 涨到 32 B）；小页按 576 B 对齐后折算进一步增大：如 `page_size=2` 时 INT8 2×608=1216 B 向上对齐到 3×576=1728 B，折合 864 B/token，KV 池可容纳 token 数反而下降。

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

- `KVLayout.V4`（`kv_layout.py:19-77`）：`data_bytes=576`、FP8 `scale_bytes=8` → 584 B/token；`int8_scale_bytes=32` → `int8_bytes_per_token=608`；BF16 为 `HEAD_DIM*2=1024`；`page_align=576`。
- `kv_cache_page_bytes`（`kv_layout.py:189-196`）与 `KVLayout.page_bytes`（`:75-77`）对非 bf16 页宽按 576 向上取整：`ceil_div(page_size * bytes_per_token, 576) * 576`。
- `deepseek_v4_memory_pool.py:371-380` 断言 V4 行宽为 `448 + 64*2 + scale_bytes`（FP8=584，INT8=608），并将整页宽按 576 对齐。
- 小页示例：INT8 `page_size=2` → 1216 B/页 → 1728 B/页 → 864 B/token；FP8 `page_size=2` → 1168 B/页 → 1728 B/页 → 864 B/token（小页对齐同样会放大）。大页（DSV4 默认 256）下 INT8 156096 B/页（609.75 B/token）仍大于 FP8 149760 B/页（585 B/token）。
- 不要与 index cache 混淆：index 行 int8/fp8 132 B、bf16 256 B、fp4 68 B；MACA 默认 index int8 为 132 B/slot，与主 KV 无关（`index_cache_kind.py:14-58`）。
- 其它 KV：DSA packed INT8 656 B/token（`dsa/kv_cache_layout.py:20-42`）；Kimi-K3 INT8 nope 528 B + rope 128 B（`kimi_k3_int8.py:12-41`），也不比 FP8 主 KV 小。

## 诊断步骤

1. 用实际 `layout, dtype, page_size` 调 `kv_cache_page_bytes` 或套公式计算整页字节，不要只记 `data_bytes` 或每 token 字节。
2. 对比 FP8 584 B 与 INT8 608 B，以及小页对齐后的折算值；检查 `--max-total-tokens` 与启动日志的 KV 池字节。
3. 确认是否把 index cache 的收益（int8 132 vs fp4 68）误当成主 KV 收益。
4. 若模型是 DSA / Kimi-K3，分别核对 656 B/token 的布局，不要套 V4 584/608。

## 修复

- 容量规划按实际 dtype 与 page_size 对齐后的值重算 KV 池与 `--max-total-tokens`；V4 主 KV 想省显存优先用 FP8（584 B）或 BF16（1024 B，若精度需要），不要假设 INT8 更小。
- INT8 主 KV 适合有明确精度/内核需求时使用（如 C550 FP8 attention/KV 未验证场景下结合具体内核选择），但必须按 608 B（或对齐后值）预算。
- 修改后用启动日志的 KV Cache 字节数复核。

## 验证

- `kv_layout.py:29-77,95-114,189-196` 与 `deepseek_v4_memory_pool.py:355-380` 的字节断言一致。
- 同一 `--max-total-tokens`/page_size 下 INT8 池字节大于 FP8；小页对齐示例可手算复核。

## 影响版本

- v0522（`dab23465`）

## 限制

- 未在 GPU 上测实际容量；仅源码字节计算。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`pitfall-int8-kv-not-smaller`（`knowledge/metax/pitfalls/pitfall-int8-kv-not-smaller.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Runbook`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`pitfall-int8-kv-not-smaller`（`knowledge/metax/pitfalls/pitfall-int8-kv-not-smaller.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`pitfall`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [topic-maca-quant](../guides/quantization.md) (`inference/sglang/guides/quantization`)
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
