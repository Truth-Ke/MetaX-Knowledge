---
type: Guide
title: 分布式与通信：prefill delayer、MiniMax QKNorm、DeepEP 与 DCP（v0522）
description: v0522 的 prefill delayer 6 字段同步、MiniMax TP QKNorm 融合、DeepEP 包选择与 LL wire format、DCP 平台门控及 is_maca/is_cuda 判定。
tags:
- task.lookup
- topic.parallelism
- topic.runtime
- topic.architecture
status: stable
created_at: '2026-12-17'
updated_at: '2026-12-18'
sources:
- key: delayer-fields
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/schedule.py#L226-L262
  locator: python/sglang/srt/arg_groups/fields/schedule.py:226-262
  role: reference
- key: delayer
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
- key: env-nccl
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/environ.py#L668
  locator: python/sglang/srt/environ.py:668
  role: reference
- key: minimax
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/models/minimax_m2.py#L395-L485
  locator: python/sglang/srt/models/minimax_m2.py:395-485
  role: implementation
- key: allreduce
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/kernels/ops/communication/all_reduce.py#L249-L268
  locator: python/sglang/kernels/ops/communication/all_reduce.py:249-268
  role: implementation
- key: deepep-pkg
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L91-L104
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py:91-104
  role: implementation
- key: deepep-ll
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L892-L896
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py:892-896
  role: implementation
- key: deepep-wire
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L970-L1014
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py:970-1014
  role: implementation
- key: deepep-mnnvl
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/layers/moe/token_dispatcher/deepep.py#L300-L316
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py:300-316
  role: implementation
- key: dcp-field
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/fields/parallel.py#L52-L58
  locator: python/sglang/srt/arg_groups/fields/parallel.py:52-58
  role: reference
- key: dcp-default
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/arg_groups/overrides.py#L1526-L1549
  locator: python/sglang/srt/arg_groups/overrides.py:1526-1549
  role: implementation
- key: dcp-doc
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/parallel_state.py#L2594-L2597
  locator: python/sglang/srt/distributed/parallel_state.py:2594-2597
  role: constraint
- key: dcp-gate
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/distributed/parallel_state.py#L2663-L2676
  locator: python/sglang/srt/distributed/parallel_state.py:2663-2676
  role: constraint
- key: dcp-mask
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/model_executor/forward_batch_info.py#L1261-L1265
  locator: python/sglang/srt/model_executor/forward_batch_info.py:1261-1265
  role: constraint
- key: platform
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/utils/common.py#L157-L164
  locator: python/sglang/srt/utils/common.py:157-164
  role: implementation
- key: platform-maca
  snapshot: framework-sglang-dab23465
  resource: https://github.com/MetaX-MACA/sglang/blob/dab234654b0630d30c7041d0239154188b20c35c/python/sglang/srt/utils/common.py#L209-L210
  locator: python/sglang/srt/utils/common.py:209-210
  role: implementation
- key: wiki
  snapshot: sglang-wiki-1a77feb1
  resource: https://github.com/Truth-Ke/metax-sglang-wiki/blob/1a77feb1a959160f8504f8edd8885dd5ab0541fd/knowledge/metax/topics/distributed.md
  locator: knowledge/metax/topics/distributed.md
  role: reference
aliases:
- topic-maca-distributed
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
- id: v0522-prefill-delayer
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
  - delayer-fields
  - delayer
  - delayer-negotiate
  - delayer-gather
  - env-nccl
  note: prefill delayer CLI 默认 enable=False、max_delay_passes=30、token_usage_low_watermark/queue_min_ratio/max_delay_ms=None（max_delay_ms 代码兜底 5000ms）。构造要求 disable_overlap_schedule=False；默认用 CPU group，disable_overlap_schedule 或 SGLANG_NCCL_ALL_GATHER_IN_OVERLAP_SCHEDULER_SYNC_BATCH=True 时用 device group。每轮打包 6 字段（prefillable、token_watermark_force_allow、running_batch、max_prefill_bs、waiting_queue_len、queue_timeout_expired）为 (dp, attn_cp*attn_tp, 6) int64 buffer，all-gather 后取 tp0_info=buffer[:,0,:]。
  locator: python/sglang/srt/managers/prefill_delayer.py:77-381
- id: v0522-minimax-qknorm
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
  - minimax
  - allreduce
  note: MiniMaxM2QKRMSNorm 读裸 env SGLANG_USE_FUSED_PARALLEL_QKNORM；attn_tp_size>1 且 _is_cuda 且开关为真时申请 occupancy，成功注册 CustomAllReduceV2 才用 fused 路径；_get_comm 的 max_tokens=max(chunked_prefill_size 或 context_len, max_prefill_tokens)，max_size=ceil(8*max_tokens/512)*512，通信对象按层常驻 COMM_MAP；失败/disabed 回退 naive（TP all-reduce + RMSNorm）。
  locator: python/sglang/srt/models/minimax_m2.py:395-485
- id: v0522-deepep-pkg-wire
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
  - deepep-pkg
  - deepep-ll
  - deepep-wire
  - deepep-mnnvl
  note: check_deepep_package() 先查 distribution("mxmesh")，否则 distribution("deep_ep")，都缺抛 FileNotFoundError。LL dispatcher 在 mxmesh 时置 enable_mxmesh=True。_dispatch_core：per_token_quant_int8_pack 为真时调用 per_token_quant_int8_pack 并 use_fp8=False；否则按 bf16_dispatch/flashinfer_cutedsl/NPU/deep_gemm+env 决定 need_bf16_dispatch，无需 BF16 时 use_fp8=True；非 MACA 且 use_fp8 时才带 round_scale/use_ue8m0（为 ENABLE_JIT_DEEPGEMM 且 BLACKWELL）。MACA 的 buffer_kwargs 不传 allow_mnnvl。
  locator: python/sglang/srt/layers/moe/token_dispatcher/deepep.py:91-1014
- id: v0522-dcp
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
  - dcp-field
  - dcp-default
  - dcp-doc
  - dcp-gate
  - dcp-mask
  note: --decode-context-parallel-size（别名 --dcp-size）默认 1；dcp_comm_backend 默认：dcp_size<=1 为 ag_rs；>1 时满足 is_fi_a2a_supported 选 fi_a2a，CUDA/HIP/XPU 选 a2a，否则 ag_rs。parallel_state 文档仍写当前仅 AMD HIP；代码 gate 在 decode_context_parallel_size>1 时允许 is_hip/is_cuda/_is_npu/_is_xpu，并要求 tp_size 可整除 dcp_size；forward_batch_info 只在 attn_dcp_size>1 且 is_hip() 时设置 dcp_kv_mask。
  locator: python/sglang/srt/arg_groups/overrides.py:1526-1549
- id: v0522-platform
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
  - platform
  - platform-maca
  note: is_cuda() 检查 torch.cuda.is_available() and torch.version.cuda is not None；is_cuda_alike() 再并 is_hip()；is_maca() 检查 "metax" in torch.__version__。is_hip() 在 MACA 为假；is_cuda() 是否成立取决于 torch.version.cuda，需在 MACA 主机核对。
  locator: python/sglang/srt/utils/common.py:157-210
---
## 机制

1. **prefill delayer**：6 字段状态（`prefillable`、`token_watermark_force_allow`、`running_batch`、`max_prefill_bs`、`waiting_queue_len`、`queue_timeout_expired`）打包进 `(dp_size_dim, attn_cp_size*attn_tp_size, 6)` int64 buffer，all-gather 后取 `tp0_info = buffer[:, 0, :]` 作为全局视图。构造阶段断言 `disable_overlap_schedule` 为 False；默认 CPU/gloo group，关闭 overlap 或 `SGLANG_NCCL_ALL_GATHER_IN_OVERLAP_SCHEDULER_SYNC_BATCH=True` 才走 device group。token 触发仅在水位非 None 时生效，queue 触发为 opt-in，`max_delay_ms` 缺省 5000ms。
2. **MiniMax TP QKNorm**：`MiniMaxM2QKRMSNorm` 通过裸 env `SGLANG_USE_FUSED_PARALLEL_QKNORM` 启用；条件为 `attn_tp_size>1 and _is_cuda and use_fused_norm` 且 `_get_comm` 成功注册 `CustomAllReduceV2`。`max_tokens` 取 `max(chunked_prefill_size 或 context_len, max_prefill_tokens)`，`max_size=ceil(8*max_tokens/512)*512`；通信对象按层存入类级 `COMM_MAP`，不释放。`comm.disabled` 时返回 None 并回退 naive（TP all-reduce + RMSNorm）。
3. **DeepEP 包与线格式**：`check_deepep_package()` 先找 `mxmesh` distribution，再找 `deep_ep`，都无则 `FileNotFoundError`。LL dispatcher 在 `mxmesh` 时 `enable_mxmesh=True`。`_dispatch_core`：`per_token_quant_int8_pack` 分支做 INT8 pack 并关 `use_fp8`；否则 `bf16_dispatch`/`flashinfer_cutedsl`/NPU/`deep_gemm + SGLANG_DEEPEP_BF16_DISPATCH` 决定 `need_bf16_dispatch`，不需要时 `use_fp8=True`；`round_scale/use_ue8m0` 只在非 MACA 且 use_fp8 时传入（且要求 JIT+BLACKWELL）。MACA 的 Buffer 创建不传 `allow_mnnvl`。
4. **DCP**：`--decode-context-parallel-size`（别名 `--dcp-size`）默认 1。`dcp_comm_backend` 未设时：dcp_size<=1→`ag_rs`；>1 满足 `is_fi_a2a_supported`→`fi_a2a`，CUDA/HIP/XPU→`a2a`，否则 `ag_rs`。`parallel_state.py` docstring 仍写“目前仅 AMD HIP”，代码平台 gate 允许 `is_hip/is_cuda/_is_npu/_is_xpu` 并要求 `tp_size % dcp_size == 0`；`forward_batch_info` 仅在 `attn_dcp_size>1 and is_hip()` 时设置 `dcp_kv_mask`。因此 MACA 上 DCP 不能按 HIP 行为假设，需实测。
5. **平台判定**：`is_cuda()` 看 `torch.cuda.is_available()` 与 `torch.version.cuda is not None`；`is_maca()` 只看 `"metax" in torch.__version__`。MACA 上 `is_hip()` 为假；`is_cuda()` 是否成立取决于 `torch.version.cuda`，需实机打印确认。

## 开关与默认值

| 开关 | 默认 | 作用/位置（v0522） |
|---|---|---|
| `--enable-prefill-delayer` | False | `fields/schedule.py:226-228` |
| `--prefill-delayer-max-delay-passes` | 30 | `:229-232` |
| `--prefill-delayer-token-usage-low-watermark` | None | `:233-235` |
| `--prefill-delayer-queue-min-ratio` | None | `:244-253` |
| `--prefill-delayer-max-delay-ms` | None（兜底 5000ms） | `:254-262`、`prefill_delayer.py:92-94` |
| `SGLANG_NCCL_ALL_GATHER_IN_OVERLAP_SCHEDULER_SYNC_BATCH` | False | `environ.py:668` |
| `--decode-context-parallel-size` / `--dcp-size` | 1 | `fields/parallel.py:52-58` |
| `--dcp-comm-backend` | None→按平台 | `overrides.py:1526-1549` |
| `SGLANG_DEEPEP_MODE_NORMAL_USE_INT8_QUANT` | False | 仅 0522 声明 `environ.py:1077` |
| `SGLANG_DEEPEP_BF16_DISPATCH` | False | `environ.py:1335` |

## 限制与坑

- delayer 的 6 字段 buffer 是 DP-major；`tp0_info=buffer[:,0,:]` 依赖 DP 组内 rank 排布，改动 attn_cp/attn_tp/DP 拓扑最容易出错；默认 gloo 同步开销未测。
- QKNorm 是裸 env，不能用 `envs.*.override`；通信对象每层常驻不释放；长上下文增大 push 缓冲。
- DeepEP 包缺失是 `FileNotFoundError`；`mxmesh` 存在时优先使用。MACA 不启用 MNNVL。
- DCP 的平台 gate 含 `is_cuda`（MACA 上是否满足需实机确认 torch.version.cuda），且 `dcp_kv_mask` 只在 HIP 设置，不能把 HIP 行为直接套 MACA。
- MACA 上 `is_cuda`/`torch.version.cuda` 实际值未实机确认；不要用 `is_cuda()` 推断仅 NVIDIA。
- 未在 MACA 实机运行；同步开销与吞吐收益未测。
- 旧 Wiki 的 cr1（`5e6ce8f9`）历史记载未在本地核验，仅作迁移溯源；本卡不对 cr1 作断言。

## 分支与证据边界

- 以上按 0522（`dab23465`）固定源码核对。

## 迁移溯源

- 旧 Wiki 卡：`distributed`（`knowledge/metax/topics/distributed.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）；仅作迁移溯源与旧链接保留，本卡正文由固定一手来源独立重写。
- 旧来源 key：`upstream-metax-dist`、`upstream-metax-misc`、`upstream-metax-build`、`upstream-metax-pd`、`src-metax-docs`
- 旧字段 `type`：`Guide`

### 旧 Wiki 迁移记录（原迁移元数据）

- 旧 Wiki 卡片：`topic-maca-distributed`（`knowledge/metax/topics/distributed.md` @ `1a77feb1a959160f8504f8edd8885dd5ab0541fd`）
- 旧字段 `type`：`topic`
- 旧字段 `verified_at`：`2026-11-26`
- 旧字段 `confidence`：`verified`

### 相关卡

- [topic-maca-overview](overview.md) (`inference/sglang/guides/overview`)
- [topic-maca-spec](speculative.md) (`inference/sglang/guides/speculative`)
- [topic-maca-deploy-checklist](deploy-checklist.md) (`inference/sglang/guides/deploy-checklist`)
- [pitfall-sbo-device-whitelist](../runbooks/pitfall-sbo-device-whitelist.md) (`inference/sglang/runbooks/pitfall-sbo-device-whitelist`)
- [pitfall-branch-capability-mismatch](../runbooks/pitfall-branch-capability-mismatch.md) (`inference/sglang/runbooks/pitfall-branch-capability-mismatch`)

### 旧来源

- `upstream-metax-dist`
- `upstream-metax-misc`
- `upstream-metax-build`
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
