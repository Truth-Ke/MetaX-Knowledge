---
type: Capability
title: MiniMax TP QKNorm 融合（0522）
description: MiniMaxM2QKRMSNorm 通过裸 env SGLANG_USE_FUSED_PARALLEL_QKNORM 在 attn_tp_size>1、is_cuda 与 CustomAllReduceV2 可用时启用融合 QK RMSNorm；否则回退 naive 的 TP all-reduce + RMSNorm。
tags:
- task.lookup
- topic.attention
- topic.parallelism
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: qknorm-enable
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/minimax_m2.py#L395-L426
  locator: python/sglang/srt/models/minimax_m2.py:395-426
  role: implementation
- key: qknorm-comm
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/minimax_m2.py#L427-L456
  locator: python/sglang/srt/models/minimax_m2.py:427-456
  role: implementation
- key: qknorm-forward
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/minimax_m2.py#L458-L485
  locator: python/sglang/srt/models/minimax_m2.py:458-485
  role: implementation
- key: allreduce-occupancy
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/communication/all_reduce.py#L249-L268
  locator: python/sglang/kernels/ops/communication/all_reduce.py:249-268
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/capabilities/cap-minimax-qknorm.yaml
  locator: knowledge/metax/capabilities/cap-minimax-qknorm.yaml
  role: reference
aliases:
- cap-minimax-qknorm
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
support_status: supported
public_api:
- SGLANG_USE_FUSED_PARALLEL_QKNORM
constraints:
- SGLANG_USE_FUSED_PARALLEL_QKNORM 为裸 env，未登记 environ.py
- 仅在 attn_tp_size>1、_is_cuda 且拿到有效 counter 时启用；否则回退 naive
- CustomAllReduceV2 通信对象按层存入 COMM_MAP，不释放
- max_tokens 取 chunked_prefill_size（或 context_len）与 max_prefill_tokens 的较大值，max_size 按 512 对齐
- comm.disabled 时返回 None 并回退 naive
internal_implementation: 构造时选择 fused/naive；_get_comm 创建 per-layer CustomAllReduceV2 并注册 JIT occupancy；fused 路径调用 JIT fused_parallel_qknorm。
model_support: MiniMax-M2 系（MiniMaxM2QKRMSNorm）；MiniMax-M3 的 fused_gemma_qknorm_rope 为另一条路径
hardware_support: MACA C500/C550/C600U（历史平台范围；需 torch.version.cuda 非 None 使 _is_cuda 为真；未实机确认）
performance: not measured
tests:
- test/registered/kernels/ops/communication/test_tp_qknorm.py
source_paths:
- python/sglang/srt/models/minimax_m2.py:395-456
- python/sglang/srt/models/minimax_m2.py:458-485
- python/sglang/kernels/ops/communication/all_reduce.py:249-268
claims:
- id: v0522-enable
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
  - qknorm-enable
  - qknorm-forward
  note: MiniMaxM2QKRMSNorm 用裸 get_bool_env_var("SGLANG_USE_FUSED_PARALLEL_QKNORM") 读取开关；仅在 attn_tp_size>1 且 _is_cuda 为真且开关为真时，尝试获取 occupancy 并调用 _get_comm；拿到非 None counter 才使用 fused 实现，否则保持 _forward_naive（TP all-reduce 后再归一化）。
  locator: python/sglang/srt/models/minimax_m2.py:395-426
- id: v0522-comm-buffer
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
  - qknorm-comm
  note: _get_comm 计算 max_tokens=max(chunked_prefill_size 或 context_len, max_prefill_tokens)，max_size=ceil(8*max_tokens/512)*512；创建 CustomAllReduceV2（pull=0，push=max_size，push_blocks=multi_processor_count*occupancy）；结果放入类级 COMM_MAP[counter] 常驻。comm.disabled 时返回 None。
  locator: python/sglang/srt/models/minimax_m2.py:427-456
- id: v0522-kernel-entry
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
  - allreduce-occupancy
  note: get_fused_parallel_qknorm_max_occupancy 调用 JIT 编译的 get_max_occupancy；fused_parallel_qknorm 按 q/k 形状与 world_size 启动 JIT 算子，一次完成跨 TP 方差归约与归一化。
  locator: python/sglang/kernels/ops/communication/all_reduce.py:249-268
---
## 机制

MiniMax-M2 系的 `MiniMaxM2QKRMSNorm` 在满足条件时把 Q/K RMSNorm 的跨 TP 方差归约与归一化融合成一次 CustomAllReduceV2 调用：

- 构造时读取裸 env `SGLANG_USE_FUSED_PARALLEL_QKNORM`（未登记 `environ.py`），并由 `_world_size = q_norm.attn_tp_size` 决定是否跨 rank。
- 仅当 `_world_size > 1 and _is_cuda and use_fused_norm` 时，调用 `get_fused_parallel_qknorm_max_occupancy(...)` 获取 occupancy，再 `MiniMaxM2QKRMSNorm._get_comm(device, occupancy)` 注册通信对象；`counter is not None` 才切换 `_forward_impl = _forward_fused`，否则使用 `_forward_naive`（先各 rank 求 sum_sq，再 `attn_tp_all_reduce`，最后应用 RMSNorm）。
- `_get_comm` 取 `max_tokens = max(chunked_prefill_size 或 context_len, max_prefill_tokens)`，构造 `CustomAllReduceV2`（pull size=0，push size 按 `ceil(8*max_tokens/512)*512`，push blocks = SM 数 × occupancy），把通信对象永久放入类级 `COMM_MAP[counter]`。
- 底层 JIT 模块在 `kernels/ops/communication/all_reduce.py` 封装 `get_max_occupancy` 与 `fused_parallel_qknorm`。

## 开关、默认值与约束

- `SGLANG_USE_FUSED_PARALLEL_QKNORM` 是裸 `get_bool_env_var`，启动前设置，不能通过 `envs.*.override` 修改。
- 该分支要求 `_is_cuda` 为真；MACA 上 `is_cuda()`/`torch.version.cuda` 实际值未实机确认，实际可用性还取决于 JIT occupancy 与 CustomAllReduceV2 初始化。
- 通信对象按层常驻 `COMM_MAP`，不随层销毁释放；`max_size` 由 chunked_prefill_size/context_len 推导，长上下文会放大 push 缓冲。
- 通信对象 `disabled` 时 `_get_comm` 返回 None，回退 naive 路径。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 限制

- C500/C550/C600U 上 `_is_cuda`/torch.version.cuda 实际值未实机确认；未在 MACA 实机验证融合 QKNorm 正确性/性能。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。


## 迁移溯源

- 旧 Wiki 卡：`cap-minimax-qknorm`（`knowledge/metax/capabilities/cap-minimax-qknorm.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-dist`
- 旧字段 `type`：`Capability`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`cap-minimax-qknorm`（`knowledge/metax/capabilities/cap-minimax-qknorm.yaml` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`capability`
- 旧字段 `status`：`supported`
- 旧字段 `knowledge_scope`：`metax`
- 旧字段 `verified_at`：`2026-11-26`

### 相关卡

- [topic-maca-distributed](../guides/distributed.md) (`inference/sglang/guides/distributed`)
- [topic-maca-attention](../guides/attention.md) (`inference/sglang/guides/attention`)
- [cap-prefill-delayer](cap-prefill-delayer.md) (`inference/sglang/capabilities/cap-prefill-delayer`)

### 旧来源

- `upstream-metax-dist`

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
