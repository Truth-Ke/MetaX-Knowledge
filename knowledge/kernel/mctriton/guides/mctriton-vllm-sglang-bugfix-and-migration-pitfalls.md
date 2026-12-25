---
type: Guide
title: mcTriton 在 vLLM/SGLang 的缺陷补丁与迁移陷阱
description: '按 vLLM-metax patch/bugfix/triton_support 与 mcoplib/sglang 固定源码整理的 6 类真实缺陷：chunk_delta_h 共享内存超限只留 num_stages=1、KDA 不支持 32-warp 配置、MoE-LoRA 驱动上报 98304 与 Triton 65536 校验不一致、rejection_sample 1024 重采样块设备内存越界与四重 clamp、xcore1000 GLM5.3 KDA 分支隔离/workspace 复用、SGLang/vLLM 的 FP8 dot 提升、TMA 拒绝、decode attention BLOCK/num_stages 调低与 SWIGLUSTEP clamp 补丁；每条给出症状→根因→代码级修法；status draft，未上机复测。'
tags:
- task.debugging
- task.migration
- topic.debugging
- topic.runtime
- verify.unverified
status: draft
created_at: '2026-12-25'
updated_at: '2026-12-25'
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
aliases:
- vllm sglang triton bugfix pitfalls
- maca triton migration pitfalls
- chunk delta h num stages patch
- maca triton shared memory shmem fix
- xcore1000 kda patch isolation
sources:
- key: vllm-patch-init
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/__init__.py#L1-L17
  locator: vllm_metax/patch/bugfix/triton_support/__init__.py
  role: implementation
- key: vllm-chunk-delta-header
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py#L7-L14
  locator: vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py
  role: constraint
- key: vllm-chunk-delta-autotune
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py#L28-L54
  locator: vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py
  role: implementation
- key: vllm-chunk-delta-kernel
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py#L171-L188
  locator: vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py
  role: implementation
- key: vllm-kda-patch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/kda.py#L5-L34
  locator: vllm_metax/patch/bugfix/triton_support/kda.py
  role: implementation
- key: vllm-moe-lora-patch
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py#L5-L64
  locator: vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py
  role: implementation
- key: vllm-rejection-header
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/rejection_sample.py#L6-L32
  locator: vllm_metax/patch/bugfix/triton_support/rejection_sample.py
  role: constraint
- key: vllm-rejection-insert
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/rejection_sample.py#L48-L140
  locator: vllm_metax/patch/bugfix/triton_support/rejection_sample.py
  role: implementation
- key: vllm-rejection-resample
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/rejection_sample.py#L415-L483
  locator: vllm_metax/patch/bugfix/triton_support/rejection_sample.py
  role: implementation
- key: mcoplib-xcore-detect
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py#L15-L38
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py
  role: implementation
- key: mcoplib-xcore-kernel
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py#L40-L114
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py
  role: implementation
- key: mcoplib-xcore-workspace
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py#L117-L171
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py
  role: implementation
- key: mcoplib-parent-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_sigmoid_gating_delta_rule_update.py#L1143-L1180
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update.py
  role: implementation
- key: mcoplib-parent-workspace
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_sigmoid_gating_delta_rule_update.py#L1310-L1374
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update.py
  role: implementation
- key: sglang-moe-maca
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L597-L620
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: sglang-moe-flags
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L45-L60
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: vllm-unified-td
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/triton_unified_attention.py#L869-L884
  locator: vllm_metax/v1/attention/ops/triton_unified_attention.py
  role: constraint
- key: vllm-decode-attn
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/triton_decode_attention.py#L214-L285
  locator: vllm_metax/v1/attention/ops/triton_decode_attention.py
  role: implementation
- key: vllm-decode-grouped
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/triton_decode_attention.py#L478-L580
  locator: vllm_metax/v1/attention/ops/triton_decode_attention.py
  role: implementation
- key: vllm-triton-mla
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/backends/mla/triton_mla.py#L32-L58
  locator: vllm_metax/v1/attention/backends/mla/triton_mla.py
  role: implementation
- key: vllm-triton-moe
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py#L221-L247
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py
  role: implementation
- key: vllm-triton-moe-w4a16
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py#L907-L960
  locator: vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py
  role: implementation
claims:
- id: chunk-delta-shmem
  kind: code
  section: chunk_delta_h：共享内存超限的 num_stages 降级
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-chunk-delta-header
  - vllm-chunk-delta-autotune
  - vllm-chunk-delta-kernel
  locator: vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py#L42-L54
  note: 症状为 MACA 上共享内存超限；补丁替换 vllm.third_party.flash_linear_attention.ops.chunk_delta_h.chunk_gated_delta_rule_fwd_kernel_h_blockdim64，把 autotune 的 num_stages 固定为 [1]，BV 取 [32,64]、num_warps 取 [2,4]，key 为 H/K/V/BT；受影响版本 vLLM 0.32.0。
- id: kda-warp-cap
  kind: code
  section: kda：32 warp 配置不受支持
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-kda-patch
  locator: vllm_metax/patch/bugfix/triton_support/kda.py#L16-L34
  note: 上游 KDA gate autotune 含 32-warp 配置，MACA 无法运行；补丁把 NUM_WARPS_AUTOTUNE 限为 [2,4,8,16]，BT_LIST 保留 [32,64,128]，num_stages 保留 [2,3]，key 为 H/D，受影响版本 vLLM 0.32.0。
- id: moe-lora-shmem-report
  kind: code
  section: fused_moe_lora_shmem：共享内存上报值与 Triton 上限不一致
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-moe-lora-patch
  locator: vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py#L31-L64
  note: 症状为 profile_run 报 triton.runtime.errors.OutOfResources；根因是 get_max_shared_memory_bytes 读 opt-in 属性得 98304 字节，上游只在 <68KB 时降 num_stages，而 Triton 按 65536 校验；补丁替换 vllm.lora.ops.triton_ops.fused_moe_lora_op.get_max_shared_memory_bytes 返回 props.shared_memory_per_block（回退 64KiB）。
- id: rejection-resample
  kind: code
  section: rejection_sample：1024 重采样块触发设备内存越界与四重 clamp
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-rejection-header
  - vllm-rejection-insert
  - vllm-rejection-resample
  locator: vllm_metax/patch/bugfix/triton_support/rejection_sample.py#L415-L483
  note: 症状是 MTP 拒绝采样间歇性设备内存越界；补丁把 RESAMPLE_BLOCK_SIZE 从 1024 降到 512，并在 _insert_resampled_kernel 的 expanded_idx_mapping、temp、argmax block、sampled slot 四处插入 clamp，同时把 NaN max 映射为 -inf 并固定 num_warps=1。
- id: xcore1000-isolation
  kind: code
  section: xcore1000：KDA/GLM5.3 分支隔离与 workspace 复用
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mcoplib-xcore-detect
  - mcoplib-xcore-kernel
  - mcoplib-xcore-workspace
  - mcoplib-parent-dispatch
  - mcoplib-parent-workspace
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py#L15-L38
  note: 仅 xcore1000/xcore1008 走 C500 decode 路径：父模块用精确 shape/stride 契约选择 BV=16 与 num_warps=1，或用 workspace_base_kernels 单指针布局运行 GLM5.3 n1/n2 六步递推；其他架构保持 C600 策略层级。
- id: cross-framework-pitfalls
  kind: code
  section: 跨框架迁移陷阱：SGLang 与 vLLM 的 Triton 适配清单
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-moe-maca
  - sglang-moe-flags
  - vllm-unified-td
  - vllm-decode-attn
  - vllm-decode-grouped
  - vllm-triton-mla
  - vllm-triton-moe
  - vllm-triton-moe-w4a16
  locator: vllm_metax/v1/attention/ops/triton_decode_attention.py#L214-L285
  note: 需要用 IS_MACA 把 fp8e4nv dot 提升到 compute_type；MACA 拒绝 TMA（use_td=True 抛异常）；decode attention 把 BLOCK 降到 8/16、num_warps 降到 1、grouped 路径 num_stages=1 并传 scenario=mla；TritonMLA 因 shmem 受限改用该 decode 内核；vLLM TritonMoE 保留 SWIGLUSTEP clamp 默认 7.0 与 W4A16 仅 bf16 限制。
gaps:
- 未在目标卡上复现 OutOfResources、设备内存越界与 32-warp 失败，症状描述来自补丁头注释。
- 未覆盖 vllm_metax/patch/bugfix 下其他子目录（非 triton_support）的补丁。
- chunk_delta_h 补丁的 config 列表针对 vLLM 0.32.0 固定版本，后续上游可能改为按共享内存动态推导。
---

## 结论与适用边界

本卡只记录固定快照中已经落地的代码级补丁与迁移适配，按“症状 → 根因 → 修法”组织。vLLM-metax 的补丁通过 `vllm_metax/patch/utils.patch(target_module, attr)` 在插件初始化时导入 `triton_support/__init__.py` 生效（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/__init__.py:1-17`）。所有结论来自源码与头注释，`status: draft`、`verify.unverified`。

## chunk_delta_h：共享内存超限的 num_stages 降级

- **症状**：在 MACA 上运行 `chunk_gated_delta_rule_fwd_kernel_h_blockdim64` 触发共享内存超限（头注释 `Reduce Triton num_stages in chunk_delta_h kernels to stay within MACA shared-memory limits`，`vLLM-metax/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py:7-14`）。
- **根因**：上游 autotune 配置允许 `num_stages` 取更大的值，按 MACA 共享内存预算算会超限；受影响版本标为 vLLM 0.32.0，移除条件写为“上游 autotune 在 MACA 限制内选配置”。
- **修法**（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py:28-54`）：用 `@patch("vllm.third_party.flash_linear_attention.ops.chunk_delta_h", "chunk_gated_delta_rule_fwd_kernel_h_blockdim64")` 整体替换内核，保留 `triton.heuristics` 的 `USE_G`/`USE_GK`/`USE_INITIAL_STATE`/`STORE_FINAL_STATE`/`SAVE_NEW_VALUE`/`IS_VARLEN`，autotune 配置改为：

```python
configs=[
    triton.Config({"BV": BV}, num_warps=num_warps, num_stages=num_stages)
    for num_warps in [2, 4]
    for num_stages in [1]
    for BV in [32, 64]
]
```

- **实现要点**：内核用 `b_h1..b_h4` 四段 FP32 状态（按 K>64/128/192 条件展开），`b_v = tl.dot(b_w, tl.trans(b_h1).to(b_w.dtype))` 累加后减去 V，再用 `tl.trans(tl.dot(b_k, b_v))` 更新状态（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py:171-188`）。T 参数加 `do_not_specialize=["T"]`，在 `IS_VARLEN` 下从 `cu_seqlens` 和 `chunk_offsets` 重建 `bos/eos/NT`。

## kda：32 warp 配置不受支持

- **症状**：KDA gate 内核在 MACA 上编译/运行失败；源码注释直写 `Maca can't work with nw up to 32`（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/kda.py:18-22`）。
- **根因**：上游 `kda_gate_fwd_kernel` 的 `NUM_WARPS_AUTOTUNE` 含 32；MACA 的 block 上限为 1024 线程 = 64 lane × 16 warp，32 warp 直接越界。
- **修法**（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/kda.py:16-34`）：`NUM_WARPS_AUTOTUNE = [2, 4, 8, 16]`，`BT_LIST_AUTOTUNE = [32, 64, 128]`，`num_stages in [2, 3]`；`@patch` 目标为 `vllm.third_party.flash_linear_attention.ops.kda.kda_gate_fwd_kernel`。
- **内核逻辑**：`b_a = tl.exp(tl.load(A + i_h))`；`USE_LOWER_BOUND` 时 `b_y = lower_bound * tl.sigmoid(b_a * b_g)`，否则 `g_scaled = b_g * beta`，超过 `threshold` 走线性段，其余用 `(1/beta) * log(1 + exp(g_scaled))` 计算 softplus 后乘 `-b_a`（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/kda.py:55-85`）。

## fused_moe_lora_shmem：共享内存上报值与 Triton 上限不一致

- **症状**：Qwen3-MoE 等开启 LoRA 跑 `profile_run` 时抛 `triton.runtime.errors.OutOfResources`（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py:8-16`）。
- **根因**：`_run_fused_moe_lora_one_shot` 只在 `get_max_shared_memory_bytes(device.index) < 68KB` 时把 `num_stages` 从 3 降到 2；该 helper 读 `_custom_ops.get_max_shared_memory_per_block_device_attribute`，在 MACA 返回驱动 opt-in 值 98304 字节，而 Triton 按真实每 block 上限 65536 字节校验，降 stage 分支永不触发（`fused_moe_lora_shmem.py:31-38`）。
- **修法**（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py:49-64`）：在 `vllm.lora.ops.triton_ops.fused_moe_lora_op` 模块上用 `@patch` 替换 `get_max_shared_memory_bytes`，优先返回 `torch.cuda.get_device_properties(gpu).shared_memory_per_block`，属性不可读时回退 `_MACA_MAX_SHARED_MEMORY_BYTES = 64 * 1024`。
- **迁移注意**：补丁只在目标模块属性层替换；安装器按对象身份同步同名导出，可能同时修正其他已加载 `vllm*` 模块中导入的同一 helper，因此不要把 `current_platform` 替换为返回 `is_cuda_alike()=True` 的替身对象（v0.29 旧做法在 v0.30 会扩散到无关调用方，`fused_moe_lora_shmem.py:17-23`）。受影响版本 vLLM 0.30.0。

## rejection_sample：1024 重采样块触发设备内存越界与四重 clamp

- **症状**：MTP 投机解码的拒绝采样在 MACA 上间歇性触发 device-side memory violation（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/rejection_sample.py:10-13`）。
- **根因**：上游 `RESAMPLE_BLOCK_SIZE=1024` 在 MACA 上不稳定；同时 `_insert_resampled_kernel` 的索引/长度可能越界，历史问题 MC3-15766 需要四个 clamp 兜底。
- **修法**：
  1. 重采样块改为 `RESAMPLE_BLOCK_SIZE = 512`（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/rejection_sample.py:415-419`），并替换 `vllm.v1.worker.gpu.spec_decode.rejection_sampler_utils.rejection_sample` 与 `_insert_resampled_kernel`（`rejection_sample.py:48-57`、`rejection_sample.py:142-176`）。
  2. `_insert_resampled_kernel` 用 heuristics 注入 `num_logits`（来自 `expanded_idx_mapping_ptr.numel()`）与 `max_num_reqs`（来自 `temp_ptr.shape[0]`），对四处做 clamp：`resample_token_idx` 夹到 `[0, max(num_logits-1,0)]` 后再查 `expanded_idx_mapping`；`req_state_idx` 夹到 `[0, max(max_num_reqs-1,0)]` 后再查 `temp`；`resampled_max_block_idx` 夹到 `[0, max(resample_num_blocks-1,0)]`；`num_sampled` 夹到 `[0, max(sampled_stride-1,0)]`（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/rejection_sample.py:89-139`）。
  3. `resampled_local_max` 中的 NaN 先映射为 `-inf` 再 `tl.argmax`，避免 NaN 让 argmax 返回 padded 区越界索引（`rejection_sample.py:114-122`）。
  4. `_insert_resampled_kernel` 以 `num_warps=1` 启动，因为内核原地读改写 `num_sampled`，多 warp 可能先观察到自增再读旧索引（`rejection_sample.py:467-483`）。
- **版本边界**：头注释标注历史复现为 vLLM 0.29.0/0.30.0，源码与启动契约在 v0.34.0（`62d4bc3c7e33b1b6c906e233e6af2d3506c482ca`）复核；不构成 GPU 数值正确性证明。

## xcore1000：KDA/GLM5.3 分支隔离与 workspace 复用

- **设计目标**：把 GLM5.3-flash 候选限制在 MACA xcore1000/xcore1008；原内核与其他平台分派保留在父模块，架构探测按逻辑设备缓存并 fail-closed（`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:1-5`）。
- **探测**：`get_xcore_arch(device_index)` 仅在 `triton.runtime.driver.active.get_current_target().backend == "maca"` 时加载 `libmcruntime.so`（路径由 `MACA_PATH` 覆盖），调用 `mcExtDeviceGetAttribute` 读属性 6/7 拼 `xcore{MMmm}`；任何 `OSError/AttributeError/RuntimeError` 都返回 `None`；`is_supported_xcore` 只认 `xcore1000`/`xcore1008`（`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:15-38`）。
- **内核契约**：`glm53_flash_recurrent_kernel` 以 `[128, 128]` FP32 状态块工作，`for step in tl.range(0, 6, loop_unroll_factor=UNROLL)` 执行固定 6 步；`PRECOMPUTED=True` 时直接读 `gate_decay`/`beta_values`/`q_inv_norm`/`k_inv_norm`，否则在核内计算 `decay = tl.exp(-5.0 * tl.sigmoid(A * (raw_a + bias)))`、`beta = tl.sigmoid(b)` 与 Q/K 的 L2 归一化；`PROJECT_BEFORE_UPDATE` 区分先投影再更新与先更新再投影（`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:40-97`）。`glm53_flash_n2_recurrent_kernel` 固定 `BV=32, PRECOMPUTED=True, UNROLL=1`（`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:99-114`）。
- **workspace 复用**：`workspace_base_kernels(precompute, n1_recurrent, n2_recurrent)` 返回两个 `@triton.jit` 包装器，用 `TOKENS * 64 * 128` 与 `TOKENS * 64` 计算编译期偏移，在同一块 FP32 workspace 上切分 `gate_decay`、`beta_values`、`q_inv_norm`、`k_inv_norm`，不创建 tensor view（`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:117-171`）。
- **父模块门控**：`use_c500_decode_bv16` 要求 `auto_strategy`、`B==1`、`T==N`、`K==V==128`、`is_kda`、`use_qk_l2norm_in_kernel`、`lower_bound==-5.0`、`softplus_beta==1.0`、`softplus_threshold==20.0`、`initial_state_source.dtype==float32`、Q/K/V 为 bf16，并匹配两组精确 shape/stride 契约之一（`T==8,H==HV==8` 的 `(307,8,128,128)` 或 `H==HV==64,T∈{1,2,4,8}` 的 `(9,64,128,128)/(64,64,128,128)`），再要求 `q.device.type=="cuda"` 与 `is_supported_xcore`；命中后 `opt_bv=16`、`opt_num_warps=1`（`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update.py:1143-1180`，`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update.py:1331-1333`）。`use_xcore_workspace` 要求 `auto_strategy` 且命中 n1/n2 static6 递推、`lower_bound==-5.0` 与 `is_supported_xcore`；命中后用 `workspace_base_kernels` 启动 precompute（`num_warps=1, num_stages=1`）与 recurrent（`num_warps=4, num_stages=1`），网格分别为 `(all_tokens, HV)` 与 `(N*HV, 8 if n1 else 4)`（`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update.py:1310-1374`）。
- **迁移含义**：升级 GPU 或更换 ISA 时 `is_supported_xcore` 返回 False，自动回退父模块的 C600 策略层级；不要在通用路径里删除或放宽这些精确 shape 契约。

## 跨框架迁移陷阱：SGLang 与 vLLM 的 Triton 适配清单

| 陷阱 | 症状/触发条件 | 代码级修法 | 证据 |
|------|---------------|------------|------|
| FP8 直接作 `tl.dot` RHS | 编译失败或结果异常 | `IS_MACA` 为真时 `a.to(compute_type)`、`b.to(compute_type)` 后再 `tl.dot`；block-wise 与 per-tensor 两处都要改 | `sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:597-620` |
| TMA tensor descriptor | `use_td=True` 直接抛 `NotImplementedError`，提示 MACA 不支持 TMA | 保持 `use_td=False`，走指针 load/store；`USE_TD_QO` 也被禁用 | `vLLM-metax/vllm_metax/v1/attention/ops/triton_unified_attention.py:869-884` |
| decode attention 共享内存 | 大 head/BLOCK 超限 | `is_maca_` 硬编码 True；单头路径 `BLOCK` 64→8、`kv_group_num!=1` 时 `num_warps` 4→1；grouped 路径 `BLOCK` 32→16、`num_stages` 2→1、`num_warps=4` 并传 `extra_kargs={"scenario":"mla"}` | `vLLM-metax/vllm_metax/v1/attention/ops/triton_decode_attention.py:43`，`vLLM-metax/vllm_metax/v1/attention/ops/triton_decode_attention.py:229-245`，`vLLM-metax/vllm_metax/v1/attention/ops/triton_decode_attention.py:514-573` |
| MLA 后端共享内存 | 上游 Triton MLA 的 shmem 限制 | `triton_mla.py` 直接 import `vllm_metax.v1.attention.ops.triton_decode_attention.decode_attention_fwd`；batch invariance 时强制 `num_kv_splits=1`，否则按 `_compute_num_kv_splits` 算 2 的幂并受 `sm_count*2` 封顶 | `vLLM-metax/vllm_metax/v1/attention/backends/mla/triton_mla.py:32-36`，`vLLM-metax/vllm_metax/v1/attention/backends/mla/triton_mla.py:52-58` |
| MoE 激活 clamp 丢失 | 上游 `apply_moe_activation` 丢弃 `activation_config.clamp_limit`（SWIGLUSTEP 默认 7.0） | 本地先判 `SILU + clamp_limit` 走 `swiglu_limit_func`；`SWIGLUSTEP` 显式调用 `swiglustep_and_mul(output, input, float(limit))`，limit 为空时取 7.0 | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:221-247` |
| W4A16 与 mctlass 路由 | mctlass W4A16 要求 BF16 与自身 token block | `use_mctlass = use_int4_w4a16 and MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE and hidden_states.dtype==bfloat16 and block_shape is not None and block_shape[1] > 0`；并调用 `maybe_override_stage_block_size_m` 改写 staged config 的 `BLOCK_SIZE_M` | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:907-940` |
| `filter_expert` 误关 | `filter_expert=False` 且 `expert_ids` 含 `-1` 会 kernel trap | 仅在存在 EP remap 时可能产生 `-1`，因此 `filter_expert = expert_map is not None` | `vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:446-449`，`vLLM-metax/vllm_metax/model_executor/layers/fused_moe/experts/triton_moe.py:929-932` |
| SGLang mctlassEx 直通 | MACA 默认启用 `ENABLE_MCTLASS_FUSED_MOE_PYTHON_API=1` 时走 `mctlassEx.FusedMoeGEMM` | `enable_mctlass_fused_moe_python_api = _is_maca and env=="1"`；`invoke_fused_moe_kernel` 前段按 `use_int8_w8a8`/`use_fp8_w8a8` 调 `gemm(...)`，并把 block-wise scale 转置成 `m-major`/`n-major` | `sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:58`，`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:979-1015` |

## 反例与缺口

- 反例 1：把 `num_warps=32` 写回 KDA autotune，在 MACA 上直接越过 1024 threads/block 上限。
- 反例 2：用 `shared_memory_per_block_optin` 的 98304 值比较 68KB 阈值，永远不降 stage，profile_run 必现 `OutOfResources`。
- 反例 3：以为 `IS_MACA` 的 FP8 提升只在一个分支生效——块量化与逐张量量化两条路径各自都有 `tl.dot`。
- 缺口见 frontmatter `gaps`：未在目标卡复现，且只覆盖 `triton_support/` 五个补丁文件。
