---
type: Capability
title: prefill delayer 6 字段与 TP 同步（0522）
description: 0522 prefill delayer 在 overlap 调度下每轮 all-gather 6 个状态字段并按 tp0 行决策；支持 token 水位与 opt-in queue 触发，max_delay_ms 缺省 5000ms；NCCL 同步由环境变量或关 overlap 触发。
tags:
- task.lookup
- topic.model_serving
- topic.parallelism
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: field-delayer
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L226-L262
  locator: python/sglang/srt/arg_groups/fields/schedule.py:226-262
  role: reference
- key: delayer-init
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/prefill_delayer.py#L77-L142
  locator: python/sglang/srt/managers/prefill_delayer.py:77-142
  role: implementation
- key: delayer-negotiate
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/prefill_delayer.py#L166-L201
  locator: python/sglang/srt/managers/prefill_delayer.py:166-201
  role: implementation
- key: delayer-gather
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/managers/prefill_delayer.py#L354-L381
  locator: python/sglang/srt/managers/prefill_delayer.py:354-381
  role: implementation
- key: env
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L668
  locator: python/sglang/srt/environ.py:668
  role: reference
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-prefill-delayer.yaml
  locator: knowledge/metax/capabilities/cap-prefill-delayer.yaml
  role: reference
aliases:
- cap-prefill-delayer
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- --enable-prefill-delayer
- --prefill-delayer-token-usage-low-watermark
- --prefill-delayer-max-delay-passes
- --prefill-delayer-queue-min-ratio
- --prefill-delayer-max-delay-ms
- SGLANG_NCCL_ALL_GATHER_IN_OVERLAP_SCHEDULER_SYNC_BATCH
constraints:
- 必须开启 overlap 调度（assert not disable_overlap_schedule）
- 默认 False；max-delay-passes 默认 30；watermark/queue-min-ratio/max-delay-ms 默认 None；max-delay-ms 代码兜底 5000ms
- token 触发需 watermark 非 None；queue 触发需 queue-min-ratio 非 None
- buffer 形状 (dp_size_dim, attn_cp_size*attn_tp_size, 6)，tp0_info=buffer[:,0,:] 依赖 DP-major 排布
- 0522 无 --prefill-delayer-min-tokens 字段
internal_implementation: PrefillDelayer 构造选择 gloo/CPU 或 NCCL device group；每轮打包 6 字段 all_gather，纯函数计算全局状态；队列触发 opt-in 并用 5000ms 兜底。
model_support: 所有 DP-attention 部署（DeepSeek 系为主）
hardware_support: MACA C500/C550/C600U（未实机验证）
performance: not measured
tests:
- test/registered/unit/managers/test_prefill_delayer_gather.py
- test/registered/unit/managers/test_prefill_delayer_high_watermark.py
source_paths:
- python/sglang/srt/arg_groups/fields/schedule.py:226-262
- python/sglang/srt/managers/prefill_delayer.py:77-142
- python/sglang/srt/managers/prefill_delayer.py:166-201
- python/sglang/srt/managers/prefill_delayer.py:354-381
- python/sglang/srt/environ.py:668
claims:
- id: v0522-fields
  kind: declaration
  section: 开关、默认值与约束
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - field-delayer
  - delayer-init
  - env
  note: --enable-prefill-delayer 默认 False；--prefill-delayer-max-delay-passes 默认 30；--prefill-delayer-token-usage-low-watermark 默认 None；--prefill-delayer-queue-min-ratio 默认 None；--prefill-delayer-max-delay-ms 默认 None，代码在 None 时用 5000.0ms 兜底；queue trigger 仅在 queue_min_ratio 非 None 时启用。SGLANG_NCCL_ALL_GATHER_IN_OVERLAP_SCHEDULER_SYNC_BATCH 默认 False。
  locator: python/sglang/srt/arg_groups/fields/schedule.py:226-262
- id: v0522-sync-topology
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
  - delayer-init
  - delayer-gather
  note: PrefillDelayer 构造末尾 assert disable_overlap_schedule 为 False；代码虽写 use_nccl = disable_overlap_schedule or env SGLANG_NCCL_ALL_GATHER_IN_OVERLAP_SCHEDULER_SYNC_BATCH.get()，但启用时前者必须 False，因此实际由该 env 决定用 NCCL device group，否则 CPU/gloo group。信息缓冲形状 (dp_size_dim, attn_cp_size*attn_tp_size, 6)，6 个字段为 prefillable、token_watermark_force_allow、running_batch、max_prefill_bs、waiting_queue_len、queue_timeout_expired；all_gather 后取 buffer[:,0,:]。
  locator: python/sglang/srt/managers/prefill_delayer.py:77-142
- id: v0522-triggers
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
  - delayer-negotiate
  note: token_watermark_force_allow 仅在 token_usage_low_watermark 非 None 且 token_usage < watermark 时为真；queue_timeout_expired 仅在 queue trigger 启用、有 prev_state 且 elapsed ms >= max_delay_ms 时为真。
  locator: python/sglang/srt/managers/prefill_delayer.py:166-201
---
## 机制

0522 的 prefill delayer 在 DP-attention 下按每轮同步的全局状态决定是否延迟 prefill：

- **CLI 字段**：`--enable-prefill-delayer`（False）、`--prefill-delayer-max-delay-passes`（30）、`--prefill-delayer-token-usage-low-watermark`（None）、`--prefill-delayer-queue-min-ratio`（None）、`--prefill-delayer-max-delay-ms`（None；代码兜底 5000ms，且仅 queue trigger 使用）。
- **构造约束**：构造时断言 `disable_overlap_schedule` 为 False。代码用 `disable_overlap_schedule or SGLANG_NCCL_ALL_GATHER_IN_OVERLAP_SCHEDULER_SYNC_BATCH` 决定是否走 device group；但构造末尾 assert `disable_overlap_schedule` 必须为 False，因此启用 delayer 时实际只能靠该 env 切到 NCCL device group，否则用 CPU gloo group。
- **6 字段同步**：全局缓冲形状 `(dp_size_dim, attn_cp_size * attn_tp_size, 6)`，每轮打包 `prefillable`、`token_watermark_force_allow`、`running_batch`、`max_prefill_bs`、`waiting_queue_len`、`queue_timeout_expired`；`all_gather_single` 后取 `tp0_info = buffer[:, 0, :]` 作为每个 DP 组视图（依赖 DP-major rank 排布）。
- **触发条件**：token 水位触发仅当 low watermark 非 None 且 `token_usage < watermark`；队列触发仅在 `queue_min_ratio` 被显式设置时启用；`queue_timeout_expired` 用 `max_delay_ms`（默认 5000ms）检查等待时间。

## 开关、默认值与约束

- `--enable-prefill-delayer` 默认 False；`--prefill-delayer-max-delay-passes` 默认 30；`--prefill-delayer-token-usage-low-watermark`/`--prefill-delayer-queue-min-ratio`/`--prefill-delayer-max-delay-ms` 默认 None。
- `--prefill-delayer-max-delay-ms` 仅 queue trigger 生效，None 时按 5000ms 兜底。
- `SGLANG_NCCL_ALL_GATHER_IN_OVERLAP_SCHEDULER_SYNC_BATCH` 默认 False；因 delayer 要求 overlap 调度开启，实际只有该 env 为真时走 NCCL device group。
- buffer 为 DP-major 布局；修改 attn_cp/attn_tp/DP 拓扑时，`tp0_info = buffer[:, 0, :]` 假设最容易出错。
- 使用 delayer 必须先保证 overlap 调度开启，否则构造断言失败。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未实机测同步开销/延迟收益。
- 本卡结论基于固定源码/快照核对，未在 C500/C550/C600U 实机运行或进行性能/精度复测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-prefill-delayer`（`knowledge/metax/capabilities/cap-prefill-delayer.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-dist`、`upstream-metax-server`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-prefill-delayer`（`knowledge/metax/capabilities/cap-prefill-delayer.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-distributed](../guides/distributed.md) (`inference/sglang/guides/distributed`)
- [topic-maca-serving](../guides/serving.md) (`inference/sglang/guides/serving`)
- [cap-numa](cap-numa.md) (`inference/sglang/capabilities/cap-numa`)

### 旧来源

- `upstream-metax-dist`
- `upstream-metax-server`

### 旧 Wiki 结构化字段

```yaml
knowledge_scope: metax
verified_at: '2026-11-26'
commit_refs:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
- https://github.com/MetaX-MACA/sglang/commit/9bb9049094bafc7abb2150c3a98fd63bc5f146e6
commit_refs_pinned:
- https://github.com/MetaX-MACA/sglang/commit/5e6ce8f91a491df888b9fe07d4339f534c1bfd5e
commit_refs_corpus:
- https://github.com/MetaX-MACA/sglang/commit/9bb9049094bafc7abb2150c3a98fd63bc5f146e6
```
