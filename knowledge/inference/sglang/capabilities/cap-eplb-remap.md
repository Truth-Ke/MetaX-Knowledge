---
type: Capability
title: EPLB 重映射（0522 基线）
description: 0522 的 EPLB 重映射门控、topk 逻辑到物理映射算法分派与 DeepEP 前处理（stable sort + searchsorted）；0522 无 eplb_remap_fused.py / SGLANG_EPLB_FUSED_REMAP。
tags:
- task.lookup
- topic.operators
- topic.runtime
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: topk-enabled
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/topk.py#L1694-L1711
  locator: python/sglang/srt/layers/moe/topk.py:1694-1711
  role: implementation
- key: topk-post
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/topk.py#L1771-L1777
  locator: python/sglang/srt/layers/moe/topk.py:1771-1777
  role: implementation
- key: dispatch-static
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/eplb/expert_location_dispatch.py#L83-L111
  locator: python/sglang/srt/eplb/expert_location_dispatch.py:83-111
  role: implementation
- key: expert-map
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/eplb/expert_location.py#L669-L672
  locator: python/sglang/srt/eplb/expert_location.py:669-672
  role: implementation
- key: deepep-preprocess
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/moe/ep_moe_kernels.py#L213-L223
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py:213-223
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-eplb-remap.yaml
  locator: knowledge/metax/capabilities/cap-eplb-remap.yaml
  role: reference
aliases:
- cap-eplb-remap
platforms:
- unknown
vendor: metax
hardware_binding: vendor_specific
support_status: unknown
public_api: []
constraints:
- 0522 无 SGLANG_EPLB_FUSED_REMAP / eplb_remap_fused.py
- 0522 重映射由 _eplb_remap_enabled() 门控：enable_eplb / init_expert_location!=trivial / ep_num_redundant_experts>0
- topk_ids_logical_to_physical 按 static/dynamic/fake/lp 分派，未知算法 NotImplementedError
- DeepEP 重排前处理使用 torch.sort(stable=True) + torch.searchsorted
internal_implementation: topk 后处理先逻辑→物理映射再遮蔽 padded 行；static 查 partial map；DeepEP preprocess 用 stable sort/searchsorted 与 Triton src2dst kernel。
model_support: 走 _biased_grouped_topk_postprocess / topk_ids_logical_to_physical 的 MoE 模型
hardware_support: 框架通用（未在 MACA 实机验证）
performance: not measured
tests: []
source_paths:
- python/sglang/srt/layers/moe/topk.py:1694-1711
- python/sglang/srt/layers/moe/topk.py:1771-1777
- python/sglang/srt/eplb/expert_location_dispatch.py:83-111
- python/sglang/srt/eplb/expert_location.py:669-672
- python/sglang/kernels/ops/moe/ep_moe_kernels.py:213-223
claims:
- id: v0522-absence
  kind: code
  section: 分支与证据边界
  scope:
    platforms:
    - unknown
    framework: sglang
    branch: v0522
  evidence:
  - topk-enabled
  - deepep-preprocess
  note: 在 0522（dab23465）源码树中不存在 srt/eplb/eplb_remap_fused.py，也没有 SGLANG_EPLB_FUSED_REMAP 的读取点；DeepEP 重排前处理仍用 torch.sort(stable=True) + torch.searchsorted 计算 seg_indptr，再用 deepep_compute_src2dst_triton_kernel 建 src2dst。
  locator: python/sglang/kernels/ops/moe/ep_moe_kernels.py:213-223
- id: v0522-remap-gate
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
  - topk-enabled
  - topk-post
  note: _eplb_remap_enabled() 在 server args 未发布或 enable_eplb/init_expert_location!=trivial/ep_num_redundant_experts 均为假时返回 False；_biased_grouped_topk_postprocess 调 topk_ids_logical_to_physical 后再 _mask_topk_ids_padded_region 把 padded 行置 -1。
  locator: python/sglang/srt/layers/moe/topk.py:1694-1777
- id: v0522-dispatch-algorithms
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
  - dispatch-static
  - expert-map
  note: topk_ids_logical_to_physical 按 ep_dispatch_algorithm 分派：none/缺 info 原样返回；static 用 partial_logical_to_rank_dispatch_physical_map 查表并转 topk dtype；dynamic/fake 与 lp 走各自概率/映射路径；未知算法 NotImplementedError。映射表由 expert_location 构建，dtype 继承输入映射张量。
  locator: python/sglang/srt/eplb/expert_location_dispatch.py:83-111
---
## 机制

0522 实现为通用 EPLB 重映射逻辑；代码树中不存在 `eplb_remap_fused.py` / `SGLANG_EPLB_FUSED_REMAP`：

- **何时重映射**：`_eplb_remap_enabled()` 先探测 server args 是否已发布（未发布时直接 False）；否则仅当 `enable_eplb`、`init_expert_location != "trivial"` 或 `ep_num_redundant_experts > 0` 时有真实映射。
- **重映射与 mask**：`_biased_grouped_topk_postprocess()` 先调用 `topk_ids_logical_to_physical(topk_ids, expert_location_dispatch_info)`，再对 padded 区域 `_mask_topk_ids_padded_region()`（padded 值由上层传入/默认 -1）。此顺序保证 padded 行在映射后仍被覆盖为 -1，而不是依赖映射表末尾行为。
- **按算法分派**：`topk_ids_logical_to_physical()` 在 info 为 None 时返回原值；`ep_dispatch_algorithm=="static"` 用 `partial_logical_to_rank_dispatch_physical_map[topk_ids]` 并转回 topk dtype；`dynamic`/`fake` 与 `lp` 走各自路径；未知算法抛 `NotImplementedError`。
- **DeepEP 重排前处理**：`deepep_run_moe_deep_preprocess()` 使用 `torch.sort(topk_ids.view(-1), stable=True)`、`torch.searchsorted` 与 Triton `deepep_compute_src2dst_triton_kernel` 构造重排和 `src2dst`。

## 开关、默认值与约束

- 0522 源码树中没有 `SGLANG_EPLB_FUSED_REMAP` 或 `srt/eplb/eplb_remap_fused.py`；若配置中引用该 env，在 0522 不会生效。
- 重映射是否需要执行由 `_eplb_remap_enabled()` 决定；trivial 初始布局且 EPLB 关闭时跳过。
- static 算法的映射表由 `compute_logical_to_rank_dispatch_physical_map` 构建，dtype 跟随映射张量（不是固定写死 int32 的新融合路径）。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- 未在设备上实测性能。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-eplb-remap`（`knowledge/metax/capabilities/cap-eplb-remap.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-moe`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-eplb-remap`（`knowledge/metax/capabilities/cap-eplb-remap.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-moe](../guides/maca-moe-dispatch.md) (`inference/sglang/guides/maca-moe-dispatch`)
- [cap-deepep-normal](deepep-normal-contract.md) (`inference/sglang/capabilities/deepep-normal-contract`)；[cap-deepep-normal](normal-int8-flag.md) (`inference/sglang/capabilities/normal-int8-flag`)

### 旧来源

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
