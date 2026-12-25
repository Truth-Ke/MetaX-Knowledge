---
type: Capability
title: DSpark 投机与 DeepEP（0522）
description: 0522 DSpark 的 draft 上下文、DP attention 约束、deepep_v2 禁止作 draft、gamma/verify 窗口解析以及独立词表开关与权重加载校验。
tags:
- task.lookup
- topic.speculative_decoding
- topic.runtime
- topic.parallelism
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: worker-context
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/dspark_components/dspark_worker_v2.py#L454-L461
  locator: python/sglang/srt/speculative/dspark_components/dspark_worker_v2.py:454-461
  role: implementation
- key: moe-defaults
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/utils.py#L447-L465
  locator: python/sglang/srt/layers/moe/utils.py:447-465
  role: implementation
- key: moe-init
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/utils.py#L480-L495
  locator: python/sglang/srt/layers/moe/utils.py:480-495
  role: implementation
- key: spec-contexts
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/utils.py#L983-L1018
  locator: python/sglang/srt/layers/moe/utils.py:983-1018
  role: implementation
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
  role: constraint
- key: dspark-config
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/speculative/dspark_components/dspark_config.py#L21
  locator: python/sglang/srt/speculative/dspark_components/dspark_config.py:21
  role: reference
- key: dspark-vocab
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v4_dspark.py#L854-L866
  locator: python/sglang/srt/models/deepseek_v4_dspark.py:854-866
  role: implementation
- key: dspark-assert
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/deepseek_v4_dspark.py#L1150-L1266
  locator: python/sglang/srt/models/deepseek_v4_dspark.py:1150-1266
  role: constraint
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L554-L556
  locator: python/sglang/srt/environ.py:554-556
  role: reference
- key: field-spec
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/spec.py#L78-L81
  locator: python/sglang/srt/arg_groups/fields/spec.py:78-81
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-dspark.yaml
  locator: knowledge/metax/capabilities/cap-dspark.yaml
  role: reference
aliases:
- cap-dspark
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- --moe-a2a-backend
- --speculative-moe-a2a-backend
- --speculative-dspark-block-size
- --speculative-num-draft-tokens
- --enable-dp-lm-head
- SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD
- SGLANG_DSPARK_KERNEL_SOFTMAX_TEMP
- SGLANG_RAGGED_VERIFY_MODE
constraints:
- DSpark 仅支持 cuda/npu 设备；pp_size>1 仅允许 PD prefill
- attn_dp_size>1 必须 --enable-dp-lm-head；目标 a2a 允许 none/deepep/megamoe/mori
- DP attention 下目标 backend 非 none 或开 prefill coordination 需 SGLANG_RAGGED_VERIFY_MODE=static；attn_cp_size>1 被拒；显式 speculative a2a 必须等于 target
- deepep_v2 不能作 draft backend（显式或继承均拒）
- gamma 解析：block-size → checkpoint block_size → gamma=7；verify window=gamma+1；与 --speculative-num-draft-tokens 不一致 ValueError
- SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD 默认 False；checkpoint 含独立词表权重但未开 env 或开 env 缺权重均报 ValueError
internal_implementation: draft 上下文临时切换 speculative runner/a2a 后端；_handle_dspark 校验设备、DP attention、PP 与 gamma；validate_deepep_v2_speculative_draft 拒绝 deepep_v2；deepseek_v4_dspark 加载独立词表权重。
model_support: DeepSeek-V4/V4.1 DSpark draft；0522 含 deepseek_v41 检查
hardware_support: MACA C500/C550/C600U（DeepEP 实现来自 mxmesh/deep_ep 包）；设备门限按代码为 cuda/npu（代码/配置路径，未实机验证）
performance: not measured
tests: []
source_paths:
- python/sglang/srt/speculative/dspark_components/dspark_worker_v2.py:454-461
- python/sglang/srt/layers/moe/utils.py:447-465
- python/sglang/srt/layers/moe/utils.py:480-495
- python/sglang/srt/arg_groups/moe_hook.py:548-562
- python/sglang/srt/arg_groups/speculative_hook.py:606-663
- python/sglang/srt/arg_groups/speculative_hook.py:722-780
- python/sglang/srt/models/deepseek_v4_dspark.py:1150-1266
- python/sglang/srt/environ.py:554-556
claims:
- id: v0522-draft-context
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
  - worker-context
  - moe-defaults
  - spec-contexts
  note: DSpark 的 _draft_context 在 ExitStack 内启用 draft_tp_context、speculative_moe_backend_context 与 speculative_moe_a2a_backend_context。draft 默认继承 target 的 runner/a2a 后端，但 target 为 flashinfer_megamoe 时 runner 默认 flashinfer_trtllm、a2a 默认 none；a2a context 会临时置 disable_fp4_allgather=True 与 speculative_context=True 并恢复原值。
  locator: python/sglang/srt/layers/moe/utils.py:447-1018
- id: v0522-dp-constraints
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
  - spec-hook
  note: DSpark 只支持 cuda/npu 设备。attn_dp_size>1 时必须 --enable-dp-lm-head，目标 a2a backend 仅允许 none/deepep/megamoe/mori；目标 backend 非 none 或开启 SGLANG_ENABLE_DP_SPEC_PREFILL_COORDINATION 时要求 SGLANG_RAGGED_VERIFY_MODE=static；attn_cp_size>1 被拒；显式 --speculative-moe-a2a-backend 在 DP attention 下必须等于 target 的 moe_a2a_backend。pp_size>1 仅允许 disaggregation_mode=="prefill"。
  locator: python/sglang/srt/arg_groups/speculative_hook.py:606-663
- id: v0522-deepep-v2-draft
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
  - moe-hook
  note: validate_deepep_v2_speculative_draft 拒绝 deepep_v2 作为投机 draft backend：显式设置，或非 ngram 投机算法从 target 的 moe_a2a_backend 继承到 deepep_v2 时都抛 ValueError。
  locator: python/sglang/srt/arg_groups/moe_hook.py:548-562
- id: v0522-gamma-resolution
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
  - spec-gamma
  - dspark-config
  - field-spec
  note: DSpark gamma 解析顺序：--speculative-dspark-block-size（须为正）→ draft checkpoint 的 block_size → 仅当 --speculative-num-draft-tokens 也未设置时回落 DEFAULT_DSPARK_GAMMA=7。gamma 已知时 verify_window=gamma+1，若 --speculative-num-draft-tokens 显式值不等于 gamma+1 则 ValueError，否则声明为 verify_window；speculative_num_draft_tokens 最终必须 >=2。
  locator: python/sglang/srt/arg_groups/speculative_hook.py:722-780
- id: v0522-separate-vocab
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
  - dspark-vocab
  - dspark-assert
  - env
  note: SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD 默认 False；为 True 时 draft 使用自己嵌入与 lm_head 权重（checkpoint 名 mtp.0.emb.tok_emb 与 mtp.<last>.head），并断言 embed_tokens/lm_head 权重已加载。若 checkpoint 含独立词表权重但 env 未开，vocab remap 路径抛 ValueError。SGLANG_DSPARK_KERNEL_SOFTMAX_TEMP 默认 triton。
  locator: python/sglang/srt/models/deepseek_v4_dspark.py:854-1266
---
## 机制

- **draft 上下文**：`dspark_worker_v2._draft_context()` 在 ExitStack 内进入 `draft_tp_context(...)`、`speculative_moe_backend_context()` 与 `speculative_moe_a2a_backend_context()`。`initialize_moe_config()` 让 draft 的 runner/a2a 后端默认继承 target；唯一特例是 target 为 `flashinfer_megamoe`（draft runner 默认 `flashinfer_trtllm`、a2a 默认 `none`）。a2a 上下文在 draft 期间强制 `disable_fp4_allgather=True` 与 `speculative_context=True`。
- **DP attention**：`attn_dp_size > 1` 时要求 `--enable-dp-lm-head`；目标 a2a backend 只允许 `none`/`deepep`/`megamoe`/`mori`；目标 backend 非 `none` 或开启 `SGLANG_ENABLE_DP_SPEC_PREFILL_COORDINATION` 时要求 `SGLANG_RAGGED_VERIFY_MODE=static`；拒绝 `attn_cp_size > 1`；显式 `--speculative-moe-a2a-backend` 必须与 target 的 `moe_a2a_backend` 相同。
- **流水线与设备**：DSpark 只支持 cuda/npu 设备；`pp_size != 1` 时仅 `disaggregation_mode == "prefill"` 允许，其它情况 `ValueError`。
- **draft backend 校验**：`validate_deepep_v2_speculative_draft` 拒绝 `deepep_v2`（显式设置，或非 ngram 投机从 target 继承）。
- **gamma 与 verify 窗口**：`--speculative-dspark-block-size` 优先；否则读 draft checkpoint 的 block_size；若两者及 `--speculative-num-draft-tokens` 都未给，默认 gamma=7。gamma 已知时 verify_window=gamma+1，与显式 `--speculative-num-draft-tokens` 不一致直接 `ValueError`；最终 `speculative_num_draft_tokens` 必须 >=2。
- **独立词表**：`SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD=True` 时 draft 使用 `embed_tokens`/`lm_head` 自有权重（映射自 `mtp.0.emb.tok_emb`、`mtp.<last>.head`，`.scale` 映射为 `weight_scale_inv`），加载后断言两者已加载；checkpoint 含这些权重但 env 关闭时抛 `ValueError`。注意该文件在 0522 中存在重复定义的 `_assert_embed_and_lmhead_loaded`/`_remap_dspark_vocab_weight_name` 方法（后定义覆盖前定义），修改时需留意。

## 开关、默认值与约束

- `SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD` 默认 False；`SGLANG_DSPARK_KERNEL_SOFTMAX_TEMP` 默认 `triton`（`environ.py:554-556`）。
- `--speculative-moe-a2a-backend` 的“必须等于 target”约束只出现在 `attn_dp_size > 1` 分支；非 DP 时走继承/显式值逻辑。
- `deepep_v2` 不能作为 draft backend；显式设置或继承都不行。
- DSpark DP attention 下目标 a2a 选择范围是 `none/deepep/megamoe/mori`，不是只允许 deepep。
- `SGLANG_RAGGED_VERIFY_MODE` 在目标 backend 非 none 或开 prefill coordination 时必须是 `static`。
- `--speculative-dspark-block-size` 必须 >0；gamma 与 `--speculative-num-draft-tokens` 必须一致为 gamma+1。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在 MACA 实机验证 DSpark；性能未测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-dspark`（`knowledge/metax/capabilities/cap-dspark.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-dspark`、`upstream-metax-moe`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-dspark`（`knowledge/metax/capabilities/cap-dspark.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-spec](../guides/speculative.md) (`inference/sglang/guides/speculative`)
- [topic-maca-moe](../guides/maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [cap-deepep-normal](deepep-normal-contract.md) (`inference/sglang/capabilities/deepep-normal-contract`)；[cap-deepep-normal](normal-int8-flag.md) (`inference/sglang/capabilities/normal-int8-flag`)
- [cap-online-c128](cap-online-c128.md) (`inference/sglang/capabilities/cap-online-c128`)
- [cap-pd-peer-draft](cap-pd-peer-draft.md) (`inference/sglang/capabilities/cap-pd-peer-draft`)
- [pitfall-dspark-deepep-v2](../runbooks/pitfall-dspark-deepep-v2.md) (`inference/sglang/runbooks/pitfall-dspark-deepep-v2`)

### 旧来源

- `upstream-metax-dspark`
- `upstream-metax-moe`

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
