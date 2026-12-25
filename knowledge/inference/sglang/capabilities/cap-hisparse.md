---
type: Capability
title: HiSparse 分层稀疏注意力（0522 启动约束）
description: HiSparse 仅支持 DSA/DeepSeek V4/MiniMax M3，要求 --disable-radix-cache、线性投机（topk=1、禁 adaptive），V4 投机要求 page-size 256 且 DSPARK 要求 static verify；C4 行宽只接受 584/1024 B。
tags:
- task.lookup
- topic.attention
- topic.kv_cache
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: field-enable
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/memory.py#L225
  locator: python/sglang/srt/arg_groups/fields/memory.py:225
  role: reference
- key: field-page
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L139-L141
  locator: python/sglang/srt/arg_groups/fields/schedule.py:139-141
  role: reference
- key: env-ragged
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1471
  locator: python/sglang/srt/environ.py:1471
  role: reference
- key: hook-spec
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/hisparse_hook.py#L87-L132
  locator: python/sglang/srt/arg_groups/hisparse_hook.py:87-132
  role: constraint
- key: hook-validate
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/hisparse_hook.py#L135-L163
  locator: python/sglang/srt/arg_groups/hisparse_hook.py:135-163
  role: constraint
- key: kernel-item
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/hisparse.py#L286-L293
  locator: python/sglang/kernels/ops/kvcache/hisparse.py:286-293
  role: constraint
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-hisparse.yaml
  locator: knowledge/metax/capabilities/cap-hisparse.yaml
  role: reference
aliases:
- cap-hisparse
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- --enable-hisparse
- --page-size
- SGLANG_RAGGED_VERIFY_MODE
constraints:
- --enable-hisparse 默认 False；只支持 DSA / DeepSeek V4 / MiniMax M3
- 必须 --disable-radix-cache；不支持 --enable-mixed-chunk
- 投机只支持线性 EAGLE/EAGLE3（DSA 另 STANDALONE，V4 另 DSPARK）；要求 --speculative-eagle-topk 1 且禁 --speculative-adaptive
- DSPARK 要求 SGLANG_RAGGED_VERIFY_MODE=static（默认 static）；V4 投机要求 --page-size 256
- C4 传输行宽只接受 584 B（FP8 V4）或 1024 B（BF16）
internal_implementation: 启动期 validate_hisparse 校验模型/radix/mixed-chunk，validate_hisparse_speculative 校验算法、线性 topk、adaptive、DSPARK static、V4 page_size 与平台；C4 传输入口校验 584/1024 行宽。
model_support: DSA 模型、DeepSeek V4、MiniMax M3；投机算法限 EAGLE/EAGLE3/STANDALONE/DSPARK
hardware_support: 代码平台检查只排除 is_hip/is_xpu，MACA 分支放行；未在 MACA/C500/C550/C600U 实机验证
performance: not measured
tests:
- test/registered/unit/mem_cache/test_hisparse_slot_translation.py
- test/registered/unit/model_executor/test_hisparse_pool_configurator.py
source_paths:
- python/sglang/srt/arg_groups/fields/memory.py:225
- python/sglang/srt/arg_groups/fields/schedule.py:139-141
- python/sglang/srt/environ.py:1471
- python/sglang/srt/arg_groups/hisparse_hook.py:87-163
- python/sglang/kernels/ops/kvcache/hisparse.py:286-293
claims:
- id: v0522-enable-and-dtype
  kind: declaration
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - field-enable
  - field-page
  note: --enable-hisparse 默认 False；--page-size 默认 None（DSV4 投机时须显式 256）。
  locator: python/sglang/srt/arg_groups/fields/memory.py:225
- id: v0522-validation-model
  kind: code
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - hook-validate
  note: 启用 HiSparse 仅支持 DSA/DeepSeek V4/MiniMax M3；要求 --disable-radix-cache；不支持 --enable-mixed-chunk；其他 KV dtype 校验只对 DSA 路径执行。
  locator: python/sglang/srt/arg_groups/hisparse_hook.py:135-163
- id: v0522-validation-spec
  kind: code
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - hook-spec
  - env-ragged
  note: 投机路径支持线性 EAGLE/EAGLE3（DSA 另支持 STANDALONE，V4 另支持 DSPARK）；要求 --speculative-eagle-topk 1 且禁止 --speculative-adaptive；DSPARK 要求 SGLANG_RAGGED_VERIFY_MODE=static（默认 static）；V4 投机要求 --page-size 256，且平台检查只拒绝 is_hip/is_xpu（MACA 不在拒绝之列）。
  locator: python/sglang/srt/arg_groups/hisparse_hook.py:87-132
- id: v0522-item-width
  kind: code
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - kernel-item
  note: HiSparse C4 传输只接受 item_size_bytes 584（FP8 V4）或 1024（BF16）行，其他值抛 ValueError。
  locator: python/sglang/kernels/ops/kvcache/hisparse.py:286-293
---
## 机制

HiSparse（hierarchical sparse attention）在 0522 的启动校验与传输契约如下：

- 启用开关 `--enable-hisparse` 默认关闭；模型范围限定为 DSA（如 DeepSeek V3.2/GLM-5）、DeepSeek V4 与 MiniMax M3。
- 必须同时 `--disable-radix-cache`；当前不支持 `--enable-mixed-chunk`。
- 投机解码仅支持线性投机（EAGLE/EAGLE3）：DSA 支持 EAGLE/EAGLE3/STANDALONE，DeepSeek V4 支持 EAGLE/EAGLE3/DSPARK；要求 `--speculative-eagle-topk 1`，且 `--speculative-adaptive` 直接报错。
- DSPARK 必须保持 `SGLANG_RAGGED_VERIFY_MODE=static`（该 env 默认即 static）。
- DeepSeek V4 投机要求 `--page-size 256`（64 个 C4 槽）；V4 投机传输只拒绝 `is_hip`/`is_xpu` 平台，MACA 不在显式拒绝名单内。
- C4 行宽只接受 584 B（FP8 V4）或 1024 B（BF16），其他 `item_size_bytes` 在传输入口抛 `ValueError`。

## 开关、默认值与约束

- `--enable-hisparse` 默认 False（`fields/memory.py:225`）；`--page-size` 默认 None（`fields/schedule.py:139-141`）。
- `SGLANG_RAGGED_VERIFY_MODE` 默认 `static`（`environ.py:1471`）。
- 启动校验顺序：先装备忘模型/radix 约束，再校验投机组合（topk/adaptive/DSPARK static/page-size），DSA 路径还校验 KV dtype 与 DSA backend。
- 该路径在 MACA 上被平台发现判成 CUDA 类平台，因此 `is_hip`/`is_xpu` 检查不会拦 MACA；但这只是代码分支放行，不代表已在 MACA 实机验证。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 C500/C550/C600U 实机验证；性能未测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-hisparse`（`knowledge/metax/capabilities/cap-hisparse.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-dspark`、`upstream-metax-memory`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-hisparse`（`knowledge/metax/capabilities/cap-hisparse.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`mixed`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-spec](../guides/speculative.md) (`inference/sglang/guides/speculative`)
- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)
- [cap-dspark](cap-dspark.md) (`inference/sglang/capabilities/cap-dspark`)
- [pitfall-hisparse-constraints](../runbooks/pitfall-hisparse-constraints.md) (`inference/sglang/runbooks/pitfall-hisparse-constraints`)

### 旧来源

- `upstream-metax-dspark`
- `upstream-metax-memory`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: mixed
verified_at: '2026-11-26'
commit_refs:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_pinned:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_corpus: []
```
