---
type: Guide
title: 投机解码：DSpark、online C128、HiSparse 与 PD 约束（v0522）
description: v0522 的 DSpark 后端继承与 gamma 解析、DP/PP/CP 约束、独立词表、deepep_v2 禁用、online C128、HiSparse 与 PD ring 对齐。
tags:
- task.lookup
- topic.speculative_decoding
- topic.parallelism
- topic.runtime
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
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/utils.py#L447-L495
  locator: python/sglang/srt/layers/moe/utils.py:447-495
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
  role: implementation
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
- key: env-spec
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L554-L556
  locator: python/sglang/srt/environ.py:554-556
  role: reference
- key: env-online
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L1676-L1679
  locator: python/sglang/srt/environ.py:1676-1679
  role: reference
- key: online-enable
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py#L66-L110
  locator: python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py:66-110
  role: implementation
- key: online-commit
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py#L220-L276
  locator: python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py:220-276
  role: implementation
- key: online-pool
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/pool_configurator.py#L1278-L1316
  locator: python/sglang/srt/model_executor/pool_configurator.py:1278-1316
  role: implementation
- key: hisparse-spec
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/hisparse_hook.py#L87-L163
  locator: python/sglang/srt/arg_groups/hisparse_hook.py:87-163
  role: constraint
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
- key: fields-spec
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/spec.py#L78-L81
  locator: python/sglang/srt/arg_groups/fields/spec.py:78-81
  role: reference
- key: w4a8-masked
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/moe_runner/deep_gemm.py#L511-L657
  locator: python/sglang/srt/layers/moe/moe_runner/deep_gemm.py:511-657
  role: implementation
- key: deepep-spec
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L960-L982
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py:960-982
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/speculative.md
  locator: knowledge/metax/topics/speculative.md
  role: reference
aliases:
- topic-maca-spec
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
scope:
  knowledge: mixed
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
claims:
- id: v0522-dspark-defaults
  kind: code
  section: 开关与默认值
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
  - moe-hook
  - spec-hook
  - spec-gamma
  - dspark-config
  - fields-spec
  note: DSpark 支持 cuda/npu；attn_dp_size>1 需 --enable-dp-lm-head 且 target a2a backend 仅 none/deepep/megamoe/mori；target backend 非 none 或开 DP_SPEC_PREFILL_COORDINATION 时 SGLANG_RAGGED_VERIFY_MODE 必须 static（默认 static）；attn_cp_size>1 拒绝；显式 draft a2a 在 DP attention 下必须等于 target；pp_size>1 仅限 prefill disagg。gamma：--speculative-dspark-block-size→checkpoint block_size→仅当 num-draft-tokens 未设时默认 7；num-draft-tokens 必须等于 gamma+1 且>=2。
  locator: python/sglang/srt/arg_groups/speculative_hook.py:606-780
- id: v0522-dspark-vocab-context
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
  - dspark-vocab
  - dspark-assert
  - env-spec
  note: DSpark _draft_context 临时启用 draft_tp、speculative_moe_backend 与 speculative_moe_a2a_backend；draft 默认继承 target runner/a2a，target 为 flashinfer_megamoe 时 runner=flashinfer_trtllm、a2a=none；a2a context 临时设 disable_fp4_allgather=True、speculative_context=True。SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD 默认 False；开启时 draft 用自有 mtp.0.emb.tok_emb 与 mtp.<last>.head 并断言权重已加载；独立词表权重但 env 未开时 ValueError。SGLANG_DSPARK_KERNEL_SOFTMAX_TEMP 默认 triton。deepep_v2 不可作 draft backend。
  locator: python/sglang/srt/models/deepseek_v4_dspark.py:854-1266
- id: v0522-online-hisparse
  kind: code
  section: 机制
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - env-online
  - online-enable
  - online-commit
  - online-pool
  - hisparse-spec
  note: SGLANG_OPT_USE_ONLINE_COMPRESS 默认 False；online_c128_mtp.ONLINE_C128_MAX_VERIFY_TOKENS=8。enabled() 为：OPT 为假或 draft worker→False；DSpark 需 SGLANG_EXPERIMENTAL_ONLINE_C128_DSPARK；其余算法需 SGLANG_EXPERIMENTAL_ONLINE_C128_MTP 且 is_eagle 且 mtp_enabled。_num_verify_tokens 仅当 0<num<=min(max_draft_tokens,8) 返回值；pool_configurator 在 OPT 开启时要求投机只能是 none/EAGLE+MTP/DSpark env，且 draft tokens>0、<=8（DSpark 提示 block_size<=7）。SGLANG_DSV4_COMPRESS_STATE_DTYPE 默认 float32。--enable-hisparse 需显式定量 dtype，模型/投机校验在 hisparse_hook；SGLANG_RAGGED_VERIFY_MODE 默认 static。
  locator: python/sglang/kernels/ops/attention/dsv4/online_c128_mtp.py:66-110
- id: v0522-pd-draft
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
  - ring-env
  - ring-fn
  - fields-spec
  - w4a8-masked
  - deepep-spec
  note: PD 两端用 max(local, SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS（默认5）) 推 ring；compress ratio4 8/16、ratio128 128/256/online1、SWA=sliding_window+max(local(spec?draft-1:0), peer-1,0)。投机 draft 若走 W4A8/W8A8 DeepGEMM 仍受 masked low_latency 与 dtype 门控；draft 的 DeepEP 收发在 speculative_context 下走独立 dispatch/quant 路径，env SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT 默认 False。
  locator: python/sglang/srt/mem_cache/deepseek_v4_memory_pool.py:68-178
---
## 机制

### DSpark draft 上下文与后端继承

- `_draft_context` 在 `ExitStack` 内启用 `draft_tp_context`、`speculative_moe_backend_context`、`speculative_moe_a2a_backend_context`。draft 默认继承 target 的 runner/a2a 后端；target 为 `flashinfer_megamoe` 时 draft runner 默认 `flashinfer_trtllm`、a2a 默认 `none`。
- a2a 上下文临时置 `disable_fp4_allgather=True` 与 `speculative_context=True`，退出时恢复原值。
- `validate_deepep_v2_speculative_draft`：显式 `--speculative-moe-a2a-backend deepep_v2`，或非 ngram 投机从 target 继承到 `deepep_v2`，都直接 `ValueError`。

### DSpark 约束

- 仅 cuda/npu 设备。
- `attn_dp_size>1`：必须 `--enable-dp-lm-head`；target 的 `moe_a2a_backend` 仅允许 `none/deepep/megamoe/mori`；若 target backend 非 `none` 或开启 `SGLANG_ENABLE_DP_SPEC_PREFILL_COORDINATION`，则要求 `SGLANG_RAGGED_VERIFY_MODE` 为 `static`（默认 `static`）。
- `attn_cp_size>1` 被拒；DP attention 下显式 draft a2a backend 必须等于 target 的 `moe_a2a_backend`；`pp_size>1` 仅允许 `disaggregation_mode=="prefill"`。
- gamma 解析顺序：`--speculative-dspark-block-size`（须为正）→ draft checkpoint `block_size` → 仅当 `--speculative-num-draft-tokens` 未设置时回落 `DEFAULT_DSPARK_GAMMA=7`。gamma 已知时 `verify_window=gamma+1`，显式 draft tokens 不等于 gamma+1 时 `ValueError`；最终 `speculative_num_draft_tokens` 必须 >=2。

### 独立 embed/lm_head 与温度

- `SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD` 默认 False；为 True 时 draft 用自己嵌入与 lm_head（checkpoint 名 `mtp.0.emb.tok_emb` 与 `mtp.<last>.head`），并断言 `embed_tokens`/`lm_head` 权重已加载。
- checkpoint 含独立词表权重但 env 未开时，vocab remap 路径抛 `ValueError`。
- `SGLANG_DSPARK_KERNEL_SOFTMAX_TEMP` 默认 `triton`。

### online C128 / HiSparse / PD

- `SGLANG_OPT_USE_ONLINE_COMPRESS` 默认 False；`online_c128_mtp.ONLINE_C128_MAX_VERIFY_TOKENS=8`。`OnlineC128MTPController.enabled()`：OPT 为假或当前是 draft worker 返回 False；DSpark 需 `SGLANG_EXPERIMENTAL_ONLINE_C128_DSPARK`；其余算法需 `SGLANG_EXPERIMENTAL_ONLINE_C128_MTP` 且 `is_eagle()` 且 `mtp_enabled`。`_num_verify_tokens()` 仅在 `0<num_verify_tokens<=min(max_draft_tokens,8)` 时返回该值，否则 0。`pool_configurator` 要求投机只能是 none、EAGLE+MTP（MTP env）或 DSpark（DSPARK env），且 `speculative_num_draft_tokens` 1..8（DSpark 报错提示 `--speculative-dspark-block-size<=7`）；online 模式下 ratio 128 ring=1。
- HiSparse：`--enable-hisparse` 需要显式量化 dtype；hook 校验模型与投机组合，`SGLANG_RAGGED_VERIFY_MODE` 默认 `static`（`environ.py:1471`），启用 HiSparse 时按 hook 约束检查。
- PD：`SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` 默认 5；`_effective_num_draft_tokens = max(local, declared)`；compress ring ratio4 8/16，ratio128 128/256（online c128=1），SWA ring = `sliding_window + max(local(spec?draft-1:0), declared-1, 0)`。非投机 PD 必须显式设 0。
- 投机 draft 若使用 masked W4A8/W8A8 DeepGEMM，仍受 `maca + deepep + low_latency` 与 dtype 门控；draft 的 DeepEP 路径在 `speculative_context=True` 下独立处理 dispatch/量化，`SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT` 默认 False。

## 开关与默认值

| 开关 | 默认 | 位置（v0522） |
|---|---|---|
| `--speculative-dspark-block-size` | 由 checkpoint 或 7 推导 | `speculative_hook.py:722-780` |
| `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` | 5 | `environ.py:733` |
| `SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD` | False | `environ.py:554` |
| `SGLANG_DSPARK_KERNEL_SOFTMAX_TEMP` | `triton` | `environ.py:554-556` |
| `SGLANG_OPT_USE_ONLINE_COMPRESS` | False | `environ.py:1676` |
| `SGLANG_EXPERIMENTAL_ONLINE_C128_MTP` | False | `environ.py:1677` |
| `SGLANG_EXPERIMENTAL_ONLINE_C128_DSPARK` | False | `environ.py:1678` |
| `SGLANG_DSV4_COMPRESS_STATE_DTYPE` | `float32` | `environ.py:1679` |
| `SGLANG_RAGGED_VERIFY_MODE` | `static` | `environ.py:1471` |
| `SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT` | False | `environ.py:1077` |
| `--enable-hisparse` | False | `fields/memory.py:225` |

## 限制与坑

- `SGLANG_PD_PEER_SPECULATIVE_NUM_DRAFT_TOKENS` 默认 5 不等于 gamma+1（gamma=5→6，gamma=7→8）；非投机 PD 必须显式 0。
- 独立词表权重但忘开 `SGLANG_DSPARK_SEPARATE_EMBED_AND_LMHEAD` 会在 vocab remap 抛 ValueError。
- DP attention 下 draft a2a 必须等于 target；显式指定其他值会被拒。
- `deepep_v2` 不能作为投机 draft backend（即使只是从 target 继承）。
- online C128 最多 8 个 verify tokens，投机只支持 EAGLE+MTP 或 DSpark + 对应 experimental env；DSpark block_size>7 会触发 pool_configurator 断言。HiSparse 是实验/特定模型路径；平台支持未验证（unknown），需在目标硬件验证。
- 未在 MACA 实机运行；投机接受率/吞吐未测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 迁移溯源

- 旧 Wiki 卡：`speculative`（`knowledge/metax/topics/speculative.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-dspark`、`upstream-metax-memory`、`upstream-metax-quant`、`upstream-metax-pd`、`src-metax-docs`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-maca-spec`（`knowledge/metax/topics/speculative.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-overview](overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-pd-hicache](pd-hicache.md) (`inference/sglang/guides/pd-hicache`)
- [topic-maca-distributed](distributed.md) (`inference/sglang/guides/distributed`)
- [pitfall-pd-swa-mismatch](../runbooks/pitfall-pd-swa-mismatch.md) (`inference/sglang/runbooks/pitfall-pd-swa-mismatch`)
- [cap-pd-peer-draft](../capabilities/cap-pd-peer-draft.md) (`inference/sglang/capabilities/cap-pd-peer-draft`)

### 旧来源

- `upstream-metax-dspark`
- `upstream-metax-memory`
- `upstream-metax-quant`
- `upstream-metax-pd`
- `src-metax-docs`

### 旧 Wiki 结构化字段

```yaml
scope:
  knowledge: mixed
  engine: sglang-maca
  backends:
  - maca
  hardware:
  - c500
  - c550
  - c600u
confidence: verified
evidence_level: source_verified
verified_at: '2026-11-26'
```
