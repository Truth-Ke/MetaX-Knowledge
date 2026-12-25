---
type: Runbook
title: deepep_v2 不能作 draft 后端；DP attention 下显式 draft 后端必须等于 target
description: DSpark deepep_v2 draft 拒绝与 draft/target a2a 不一致的报错、根因和修复；基于 v0522 固定源码。
tags:
- task.debugging
- topic.speculative_decoding
- topic.parallelism
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: moe-hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/moe_hook.py#L548-L562
  locator: python/sglang/srt/arg_groups/moe_hook.py:548-562
  role: constraint
- key: spec-hook
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/speculative_hook.py#L606-L663
  locator: python/sglang/srt/arg_groups/speculative_hook.py:606-663
  role: constraint
- key: spec-gamma
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/speculative_hook.py#L722-L780
  locator: python/sglang/srt/arg_groups/speculative_hook.py:722-780
  role: implementation
- key: fields-spec
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/spec.py#L78-L81
  locator: python/sglang/srt/arg_groups/fields/spec.py:78-81
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/pitfalls/pitfall-dspark-deepep-v2.yaml
  locator: knowledge/metax/pitfalls/pitfall-dspark-deepep-v2.yaml
  role: reference
aliases:
- pitfall-dspark-deepep-v2
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
symptoms:
- 'DSpark 启动报 ValueError: DeepEP v2 MoE is not validated as a speculative draft backend；或 DP attention 下报 DSpark ignores --speculative-moe-a2a-backend ... must match target。'
steps:
- 按报错文本区分 moe_hook 的 deepep_v2 拒绝与 speculative_hook 的 draft/target mismatch。
- 核对 --moe-a2a-backend、--speculative-moe-a2a-backend 与 --speculative-algorithm（非 ngram 会继承 target）。
- 核对 DP attention 的 --enable-dp-lm-head、static verify、CP/PP 约束。
exit_criteria:
- 启动不再命中 moe_hook.py:558-562 的 deepep_v2 draft 拒绝。
- DP attention 下显式 draft 后端等于 target，speculative_hook.py:647-656 不再报错。
- 启动日志确认 DSpark 使用预期 backend。
rollback: draft 不使用 deepep_v2；选用 deepep/none（或 DP 允许的 megamoe/mori），DP attention 下显式 draft 值与 target 一致，或删除显式 draft backend 让继承生效。
claims:
- id: v0522-deepep-v2-reject
  kind: code
  section: 根因
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - moe-hook
  - spec-hook
  note: validate_deepep_v2_speculative_draft：若显式 speculative_moe_a2a_backend=="deepep_v2"，或未显式设置且 speculative_algorithm 非 ngram 时继承的 target moe_a2a_backend=="deepep_v2"，抛 ValueError("DeepEP v2 MoE is not validated as a speculative draft backend. Select another --speculative-moe-a2a-backend.")。DSpark attn_dp_size>1 时（非 NPU）target moe_a2a_backend 仅允许 none/deepep/megamoe/mori；显式 speculative_moe_a2a_backend 必须等于 target，否则 ValueError。
  locator: python/sglang/srt/arg_groups/moe_hook.py:548-562
- id: v0522-dspark-others
  kind: code
  section: 验证
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - spec-hook
  - spec-gamma
  - fields-spec
  note: DSpark 仅支持 cuda/npu；attn_dp_size>1 需 enable_dp_lm_head、ragged verify static（当 target backend != none 或开启 DP spec prefill coordination）、attn_cp_size<=1、pp_size==1（除非 disaggregation_mode==prefill）；gamma 解析与 num-draft-tokens=gamma+1 校验见 speculative_hook.py:722-780。
  locator: python/sglang/srt/arg_groups/speculative_hook.py:606-663
---
## 症状

DSpark + `deepep_v2` 配置启动即报 `ValueError: DeepEP v2 MoE is not validated as a speculative draft backend. Select another --speculative-moe-a2a-backend.`；或显式 `--speculative-moe-a2a-backend` 与 target 的 `--moe-a2a-backend` 不同被拒：`DSpark ignores --speculative-moe-a2a-backend; with dp attention it must match the target moe_a2a_backend=...`。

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

- `validate_deepep_v2_speculative_draft()`（`moe_hook.py:548-562`）同时检查显式与继承的 draft 后端：显式 `--speculative-moe-a2a-backend deepep_v2` 被拒；未显式设置时，非 ngram 投机算法会把 target 的 `moe_a2a_backend` 当 draft 后端，若 target 是 `deepep_v2` 也被拒。
- `_handle_dspark()`（`speculative_hook.py:606-663`）在 `attn_dp_size>1` 且非 NPU 时限制 target `moe_a2a_backend` 只能是 `none/deepep/megamoe/mori`，并要求显式 `speculative_moe_a2a_backend` 等于 target（`:647-656`）；`deepep_v2` 不在允许列表中。
- 其他 DSpark 启动校验也可能叠加：仅 cuda/npu、需 `--enable-dp-lm-head`、DP attention + 非 none target 或 prefill coordination 时 `SGLANG_RAGGED_VERIFY_MODE=static`、`attn_cp_size>1` 拒绝、`pp_size>1` 仅 PD prefill。

## 诊断步骤

1. 查看完整 ValueError 文本：来自 `moe_hook.py:559-562` 说明是 deepep_v2 draft 禁用；来自 `speculative_hook.py:652-656` 说明 draft/target 不一致。
2. 确认 `--moe-a2a-backend` 与是否显式设置了 `--speculative-moe-a2a-backend`（用 `grep`/参数快照，不凭记忆）。
3. 检查 `--speculative-algorithm` 是否为非 ngram（DSpark/EAGLE）：是非 ngram 时未显式 draft backend 会继承 target 的 backend。
4. 检查 DP attention 相关参数：`attn_dp_size`、`--enable-dp-lm-head`、`SGLANG_RAGGED_VERIFY_MODE`（默认 static）、`attn_cp_size`、`pp_size`。

## 修复

- draft 后端不要用 `deepep_v2`；选择 `deepep`、`none` 或（DP attention 允许的）`megamoe`/`mori` 等已验证后端。
- DP attention 下若显式设置 `--speculative-moe-a2a-backend`，必须与 target `--moe-a2a-backend` 相同；非 DP 情况下也建议不显式指定，让 draft 继承 target，除非目标组合已验证。
- 改完参数后重启并检查不再出现上述 ValueError。

## 验证

- `moe_hook.py:558-562` 的拒绝分支不再命中；`speculative_hook.py:647-656` 不再报 mismatch。
- 启动日志确认 DSpark 使用预期 draft backend，且 DP attention/verify/CP/PP 约束满足。
- 本卡验证基于 v0522 源码核对；未在 GPU 上启动服务复测。

## 影响版本

- v0522（`dab23465`）

## 限制

- 本卡结论基于固定源码/快照核对，未在 C500/C550/C600U 实机运行或进行性能/精度复测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`pitfall-dspark-deepep-v2`（`knowledge/metax/pitfalls/pitfall-dspark-deepep-v2.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`doc-main-guide`、`src-metax-docs`
- 旧字段 `type`：`Runbook`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`pitfall-dspark-deepep-v2`（`knowledge/metax/pitfalls/pitfall-dspark-deepep-v2.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`pitfall`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-spec](../guides/speculative.md) (`inference/sglang/guides/speculative`)
- [topic-maca-moe](../guides/maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [topic-maca-distributed](../guides/distributed.md) (`inference/sglang/guides/distributed`)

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
