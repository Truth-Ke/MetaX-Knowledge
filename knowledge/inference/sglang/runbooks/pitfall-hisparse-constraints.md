---
type: Runbook
title: HiSparse 启动约束：模型/DSV4.1 门控、page-size 256、static verify 与 584/1024 行宽
description: v0522 HiSparse 启动校验：模型范围与 DSV4.1 拒绝、disable-radix-cache、线性投机/topk=1/adaptive、DSPARK static verify、V4 page-size 256、C4 584/1024 行宽。
tags:
- task.debugging
- topic.kv_cache
- topic.speculative_decoding
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: hisparse-hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/hisparse_hook.py#L80-L165
  locator: python/sglang/srt/arg_groups/hisparse_hook.py:80-165
  role: constraint
- key: hisparse-kernel
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/kvcache/hisparse.py#L280-L294
  locator: python/sglang/kernels/ops/kvcache/hisparse.py:280-294
  role: constraint
- key: env-ragged
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1471
  locator: python/sglang/srt/environ.py:1471
  role: reference
- key: v4-hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/deepseek_v4_hook.py#L278-L302
  locator: python/sglang/srt/arg_groups/deepseek_v4_hook.py:278-302
  role: constraint
- key: v4-model
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/model_overrides/deepseek_v4.py#L51-L61
  locator: python/sglang/srt/arg_groups/model_overrides/deepseek_v4.py:51-61
  role: constraint
- key: fields-memory
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/memory.py#L225
  locator: python/sglang/srt/arg_groups/fields/memory.py:225
  role: reference
- key: kv-layout
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/kv_layout.py#L29-L77
  locator: python/sglang/kernels/ops/attention/dsv4/kv_layout.py:29-77
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/pitfalls/pitfall-hisparse-constraints.yaml
  locator: knowledge/metax/pitfalls/pitfall-hisparse-constraints.yaml
  role: reference
aliases:
- pitfall-hisparse-constraints
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
symptoms:
- 按 HiSparse 配参数启动被拒：模型不支持、mixed chunk、topk/adaptive、DSPARK non-static、page-size 非 256 或 C4 行宽非 584/1024；DSV4.1 会明确报不支持 HiSparse。
steps:
- 先确认模型不是 deepseek_v41（v0522 DSV4.1 拒绝 HiSparse）。
- 逐条对照 hisparse_hook 的算法/topk/adaptive/static/page-size/disable-radix-cache 校验。
- 核对主 KV 行宽 584 或 1024，并查看报错来自哪个文件。
exit_criteria:
- 模型在 DSA/V4/MiniMax M3 范围且非 deepseek_v41。
- page_size=256（V4）、static verify、topk=1、非 adaptive、disable-radix-cache、无 mixed chunk。
- hisparse.py:292-293 接受 584/1024 行宽。
rollback: 按校验约束调整参数；DSV4.1 关闭 HiSparse；不要修改校验或把 608 行宽塞入 C4 传输。
claims:
- id: v0522-hisparse-gates
  kind: code
  section: 根因
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - hisparse-hook
  - hisparse-kernel
  - env-ragged
  - v4-hook
  - v4-model
  - fields-memory
  - kv-layout
  note: --enable-hisparse 默认 False；validate_hisparse：模型必须是 DSA（如 DeepSeek V3.2/GLM-5）、DeepSeek V4 或 MiniMax M3；要求 --disable-radix-cache；enable_mixed_chunk 拒绝；validate_hisparse_speculative：算法允许 EAGLE/EAGLE3（V4 加 DSPARK，非 V4 DSA 加 STANDALONE），topk 必须 1，拒绝 adaptive；DSPARK 要求 SGLANG_RAGGED_VERIFY_MODE=static（默认 static，environ.py:1471）；is_v4 的投机要求非 HIP/XPU 且 page_size==256；item_size_bytes 只允许 584（FP8 V4）或 1024（BF16）。v0522 DSV4.1 特性门控还直接拒绝 HiSparse（deepseek_v4_hook.py:284）；DSV4 model override 固定 page_size=256（NPU 128）。
  locator: python/sglang/srt/arg_groups/hisparse_hook.py:135-165
- id: v0522-hisparse-verify
  kind: code
  section: 验证
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - hisparse-hook
  - hisparse-kernel
  - env-ragged
  - v4-hook
  note: 验证检查：hisparse_hook.py:83-84 mixed chunk；:100-105 算法白名单；:106-113 topk=1/adaptive；:114-124 DSPARK static；:125-128 V4 投机非 HIP/XPU；:129-132 V4 page_size=256；:152-159 模型类与 disable_radix_cache；hisparse.py:292-293 584/1024；environ.py:1471 默认 static；deepseek_v4_hook.py:278-302 对 DSV4.1 拒绝 HiSparse。
  locator: python/sglang/kernels/ops/kvcache/hisparse.py:280-294
---
## 症状

按 HiSparse 文档随手配参数时启动被拒，可能报：

- `--enable-hisparse does not support --enable-mixed-chunk yet.`
- `HiSparse requires linear speculation; use --speculative-eagle-topk 1.` 或 `--speculative-adaptive is unsupported`
- `HiSparse DSPARK requires fixed verify width; set SGLANG_RAGGED_VERIFY_MODE=static.`
- `HiSparse DeepSeek V4 speculation requires --page-size 256 (64 C4 slots).`
- `--enable-hisparse is only supported for DSA ... DeepSeek V4, and MiniMax M3 now.` / `currently requires --disable-radix-cache`
- `C4 transfers require FP8 V4 (584B) or BF16 (1024B) rows.`
- 若模型是 DeepSeek-V4.1：`DeepSeek-V4.1 does not support HiSparse yet`（v0522 明确拒绝）。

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

- **模型与缓存**：`validate_hisparse`（`hisparse_hook.py:135-163`）要求模型为 DSA（DeepSeek V3.2/GLM-5）、DeepSeek V4 或 MiniMax M3，且必须 `--disable-radix-cache`；`--enable-mixed-chunk` 拒绝（`:83-84`）。`--enable-hisparse` 默认 False（`fields/memory.py:225`）。
- **DSV4.1 直接不支持**：`validate_deepseek_v41_features` 把 HiSparse 列为 unsupported（`deepseek_v4_hook.py:278-302`），模型为 `deepseek_v41` 时启动即拒绝。
- **投机约束**：`validate_hisparse_speculative`（`hisparse_hook.py:87-132`）允许 EAGLE/EAGLE3（V4 加 DSPARK；非 V4 DSA 加 STANDALONE），要求 `speculative_eagle_topk==1`、拒绝 `--speculative-adaptive`；DSPARK 要求 `SGLANG_RAGGED_VERIFY_MODE=static`（默认 static，`environ.py:1471`）；V4 投机拒绝 HIP/XPU，且要求 `page_size==256`。
- **页大小与行宽**：DSV4 model override 固定 `page_size=256`（NPU 128，`deepseek_v4.py:51-61`）；`hisparse.py:292-293` 只允许 C4 传输行宽 584（FP8 V4）或 1024（BF16）；V4 的 FP8 行宽 584、BF16 行宽 1024 见 `kv_layout.py:29-77`（INT8 608 不在白名单）。

## 诊断步骤

1. 核对模型类型：`deepseek_v41` 在 v0522 直接不支持 HiSparse，不要按 HiSparse 文档配置。
2. 逐条对照 `hisparse_hook.py`：mixed chunk（:83-84）、算法白名单（:94-105）、topk/adaptive（:106-113）、DSPARK static（:114-124）、V4 平台（:125-128）、page_size=256（:129-132）、模型类与 disable-radix-cache（:152-159）。
3. 核对主 KV dtype/行宽：FP8 V4 584 B 或 BF16 1024 B；INT8 608 B 不在 C4 传输白名单。
4. 查看报错来自 `hisparse_hook.py`、`hisparse.py` 还是 `deepseek_v4_hook.py`，区分模型不支持、参数组合与传输行宽。

## 修复

- DSV4.1：不要启用 HiSparse；如必须使用 HiSparse，改用受支持的模型/分支（需另行验证）。
- DSA / V4 / MiniMax M3：设置 `--page-size 256`（V4；DSV4 默认已 256）、`SGLANG_RAGGED_VERIFY_MODE=static`（DSPARK）、`--disable-radix-cache`、`--speculative-eagle-topk 1`、关闭 adaptive；主 KV 使用 FP8 V4（584 B）或 BF16（1024 B）。
- 不要混用 `--enable-mixed-chunk` 与 HiSparse。

## 验证

- 启动不再出现对应 ValueError/断言；模型类型不是 `deepseek_v41`。
- 源码核对：`hisparse_hook.py:80-163`、`hisparse.py:280-294`、`environ.py:1471`、`deepseek_v4_hook.py:278-302`、`deepseek_v4.py:51-61`。

## 影响版本

- v0522（`dab23465`）

## 限制

- 未在 GPU 上复测 HiSparse；DSV4.1 是否未来支持以新版本源码为准。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`pitfall-hisparse-constraints`（`knowledge/metax/pitfalls/pitfall-hisparse-constraints.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Runbook`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`pitfall-hisparse-constraints`（`knowledge/metax/pitfalls/pitfall-hisparse-constraints.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`pitfall`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-attention](../guides/attention.md) (`inference/sglang/guides/attention`)
- [topic-maca-spec](../guides/speculative.md) (`inference/sglang/guides/speculative`)
- [topic-maca-kv-memory](../guides/kv-memory.md) (`inference/sglang/guides/kv-memory`)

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
