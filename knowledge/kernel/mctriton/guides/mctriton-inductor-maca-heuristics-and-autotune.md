---
type: Guide
title: mcTriton Inductor MACA 启发式与 Autotune 配置矩阵
description: 'mcPytorch torch/_inductor/maca/triton_heuristics 的 MACA 专用 pointwise/reduction/persistent 阈值表（bs=clamp(numel//128,256,2048)、MAX_R0_BLOCK=2048、MAX_PERSISTENT_BLOCK_NUMEL_MACA=8192、xblock∈{1,8,32,128}、warp=nel//(k*64) 封顶 16），叠加 mcoplib KDA/GLA/chunk-KDA、sglang Mamba SSD/DSV4 分桶与 MoE/INT8 组 GEMM 的 autotune 配置档位与裁剪规则；含 64-lane warp 接线、MACA_TORCH_COMPILE_CONF 开关与各内核默认配置表；status draft，未上机复测。'
tags:
- task.optimization
- task.design
- topic.compilation
- topic.performance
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
- mctriton inductor maca heuristics
- maca inductor pointwise reduction config
- mctriton autotune config matrix
- inductor maca persistent reduction cap
- maca triton autotune size bucket
sources:
- key: mcpytorch-pointwise
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/_inductor/maca/triton_heuristics/pointwise.py#L7-L75
  locator: torch/_inductor/maca/triton_heuristics/pointwise.py
  role: implementation
- key: mcpytorch-reduction
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/_inductor/maca/triton_heuristics/reduction.py#L6-L55
  locator: torch/_inductor/maca/triton_heuristics/reduction.py
  role: implementation
- key: mcpytorch-persistent
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/_inductor/maca/triton_heuristics/persistent.py#L6-L82
  locator: torch/_inductor/maca/triton_heuristics/persistent.py
  role: implementation
- key: mcpytorch-heuristics-init
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/_inductor/maca/triton_heuristics/__init__.py#L1-L3
  locator: torch/_inductor/maca/triton_heuristics/__init__.py
  role: implementation
- key: mcpytorch-hints
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/_inductor/runtime/hints.py#L105-L110
  locator: torch/_inductor/runtime/hints.py
  role: implementation
- key: mcpytorch-hints-warp
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/_inductor/runtime/hints.py#L176-L183
  locator: torch/_inductor/runtime/hints.py
  role: implementation
- key: mcpytorch-runtime-wiring
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/_inductor/runtime/triton_heuristics.py#L78-L82
  locator: torch/_inductor/runtime/triton_heuristics.py
  role: implementation
- key: mcpytorch-config-maca
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/_inductor/config_maca.py#L32-L55
  locator: torch/_inductor/config_maca.py
  role: implementation
- key: mcoplib-kda-configs
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L89-L99
  locator: mcoplib/triton_kda.py
  role: implementation
- key: mcoplib-kda-c500
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L223-L252
  locator: mcoplib/triton_kda.py
  role: implementation
- key: mcoplib-kda-gate
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L320-L327
  locator: mcoplib/triton_kda.py
  role: implementation
- key: mcoplib-kda-gate-c500
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L429-L458
  locator: mcoplib/triton_kda.py
  role: implementation
- key: mcoplib-chunk-kda-configs
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py#L109-L155
  locator: mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py
  role: implementation
- key: sglang-mamba-autotune
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/autotune.py#L12-L44
  locator: python/sglang/kernels/ops/mamba/triton_ops/autotune.py
  role: implementation
- key: sglang-ssd-bmm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_bmm.py#L18-L79
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_bmm.py
  role: implementation
- key: sglang-ssd-chunk-scan
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py#L21-L160
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py
  role: implementation
- key: sglang-ssd-chunk-state
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py#L21-L35
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py
  role: implementation
- key: sglang-ssd-chunk-state-main
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py#L128-L215
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py
  role: implementation
- key: sglang-ssd-state-passing
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py#L18-L32
  locator: python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py
  role: implementation
- key: mcoplib-dsv4-configs
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dsv4_dequantize_k_cache_paged.py#L21-L32
  locator: mcoplib/triton_dsv4_dequantize_k_cache_paged.py
  role: implementation
- key: mcoplib-dsv4-autotune
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dsv4_dequantize_k_cache_paged.py#L111-L130
  locator: mcoplib/triton_dsv4_dequantize_k_cache_paged.py
  role: implementation
- key: mcoplib-dsv4-split
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dsv4_dequantize_k_cache_paged.py#L216-L234
  locator: mcoplib/triton_dsv4_dequantize_k_cache_paged.py
  role: implementation
- key: mcoplib-flash-score-autotune
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_flash_attn_fwd_with_block_score.py#L204-L224
  locator: mcoplib/triton_flash_attn_fwd_with_block_score.py
  role: implementation
- key: mcoplib-flash-topk-autotune
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_flash_attn_fwd_with_block_score.py#L469-L480
  locator: mcoplib/triton_flash_attn_fwd_with_block_score.py
  role: implementation
- key: mcoplib-moe-combine-config
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_moe_quant_group_gemm_combine.py#L211-L266
  locator: mcoplib/triton_moe_quant_group_gemm_combine.py
  role: implementation
- key: mcoplib-moe-wrapper
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_moe.py#L1211-L1347
  locator: mcoplib/triton_fused_moe.py
  role: implementation
- key: mcoplib-moe-sum
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_moe.py#L1804-L1837
  locator: mcoplib/triton_fused_moe.py
  role: implementation
- key: sglang-moe-sum
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L1467-L1502
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
claims:
- id: pointwise-heuristic
  kind: code
  section: Pointwise 启发式（maca_pointwise）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcpytorch-pointwise
  - mcpytorch-config-maca
  locator: torch/_inductor/maca/triton_heuristics/pointwise.py#L30-L70
  note: USE_MACA 且未设 disable_maca_triton_heuristics、size_hints 仅 1 维且启用 pointwise autotune 时，bs=max(256,min(numel//128,2048))，生成 bs(nw=256 元素)、bs//2(nw=64)、2bs(nw=64) 三配置加 hinted_configs，并以 HeuristicType.POINTWISE 缓存。
- id: reduction-persistent-heuristic
  kind: code
  section: Reduction 与 Persistent 启发式（maca_reduction / maca_persistent）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcpytorch-reduction
  - mcpytorch-persistent
  locator: torch/_inductor/maca/triton_heuristics/persistent.py#L33-L78
  note: 仅处理 ReductionHint.INNER 且无 y 维；reduction 用 MAX_R0_BLOCK=2048、xblock=1、rnumel 在 [256,2048) 时取真实值，补 num_warps=4/8；persistent 用 MAX_PERSISTENT_BLOCK_NUMEL_MACA=8192、xblock∈{1,8,32,128}，按 nel//(4*64) 与 nel//(8*64) 算 warp（1..16），并移除 Rn_BLOCK。
- id: inductor-wiring
  kind: code
  section: Inductor 64-lane 记账与接线
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcpytorch-hints
  - mcpytorch-hints-warp
  - mcpytorch-runtime-wiring
  - mcpytorch-config-maca
  - mcpytorch-heuristics-init
  locator: torch/_inductor/runtime/hints.py#L105-L110
  note: _NUM_THREADS_PER_WARP=64（USE_MACA）且 DeviceProperties.warp_size 在 maca 回退 64；triton_heuristics.py 导入并装饰 maca_pointwise/maca_reduction/maca_persistent；config_maca.py 提供 disable_maca_triton_heuristics=0 与 MACA_TORCH_COMPILE_CONF 解析。
- id: kda-gla-configs
  kind: code
  section: KDA/GLA 静态配置与 autotune 空间
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mcoplib-kda-configs
  - mcoplib-kda-c500
  - mcoplib-kda-gate
  - mcoplib-kda-gate-c500
  - mcoplib-chunk-kda-configs
  locator: mcoplib/triton_kda.py#L89-L99
  note: _CHUNK_GLA_CONFIGS 为 BK(32,64)×BV(64,128)×num_warps(2,4,8)×num_stages(2,3,4)=36 组；C500 xcore1000/1008 上按 H/T 命中零 spill 静态表；gate 配置在 C500 用 BS(16,32)、其他平台用 BS(32,64)；chunk-KDA 在 xcore 上缩成单 Config BK32/BV64/nw2/ns4 以绕过运行时基准。
- id: mamba-dsv4-autotune
  kind: code
  section: Mamba SSD、DSV4 与通用 autotune 裁剪
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-mamba-autotune
  - sglang-ssd-bmm
  - sglang-ssd-chunk-scan
  - sglang-ssd-chunk-state
  - sglang-ssd-chunk-state-main
  - sglang-ssd-state-passing
  - mcoplib-dsv4-configs
  - mcoplib-dsv4-autotune
  - mcoplib-dsv4-split
  - mcoplib-flash-score-autotune
  - mcoplib-flash-topk-autotune
  locator: python/sglang/kernels/ops/mamba/triton_ops/autotune.py#L19-L44
  note: Mamba SSD 配置覆盖 TILE 32..128、BLOCK_SIZE_H 2..64、BLOCK_SIZE 64..2048，统一用 prune_oversized_tiles 按被切维度 2 幂上界裁剪；DSV4 用最近 1024 取整封顶 64 的 NT_BUCKET，主内核 15 配置、split 内核 14 配置，SMALL_SPLIT_MAX_TOKENS=1536；block-score 单配置 BSQ64/BSK32/nw2/ns3，topk 5 配置 BLOCK_SIZE_K 64..256。
- id: moe-gemm-configs
  kind: code
  section: MoE 与组 GEMM 调参档位（含 C600-U）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-moe-combine-config
  - mcoplib-moe-wrapper
  - mcoplib-moe-sum
  - sglang-moe-sum
  locator: mcoplib/triton_moe_quant_group_gemm_combine.py#L211-L266
  note: INT8 组 GEMM+combine 的 DEFAULT_CONFIG 为 BLOCK_SIZE_M=128、BLOCK_SIZE_N=256、BLOCK_SIZE_K=128、num_warps=8、num_stages=2（注释标定 C600-U hidden=1536/new_hidden=4096/M~640）；MoE Python wrapper 用 **kwargs 透传 BLOCK_SIZE_*/GROUP_SIZE_M/SPLIT_K/num_warps/num_stages；moe_sum_reduce 固定 BLOCK_M=1、BLOCK_DIM=2048、NUM_STAGE=1、num_warps=16。
gaps:
- 未核对 mcPytorch 中其他 Inductor 后端（mm/bmm 模板、coordinate_descent_tuner）的 MACA 改动是否还有额外阈值。
- 阈值表来自源码默认路径，未在 C500/C550/C600-U 上实测 autotune 胜出配置。
- 未覆盖 mcoplib 中所有 triton.Config 列表（如 score/fused gate 的完整组合）。
---

## 结论与适用边界

本卡把 MACA 的 Triton 配置来源分成两类：mcPytorch Inductor 的启发式包装函数（决定生成哪些配置）与各算子模块自带的 `@triton.autotune` 配置/裁剪函数（决定实测哪些配置）。源码版本固定为 `maca-deepdive-mcpytorch-eda08b2f`、`maca-deepdive-mcoplib-39511c53`、`maca-deepdive-sglang-1c1ca8ba`；结论均为静态阅读，`status: draft`、`verify.unverified`。

## Pointwise 启发式（maca_pointwise）

`pointwise` 包装器只在以下条件同时满足时接管（`mcPytorch/torch/_inductor/maca/triton_heuristics/pointwise.py:30-36`）：`USE_MACA` 为真、`cfg.maca.disable_maca_triton_heuristics` 为 0、`size_hints` 只有 1 个维度、且 `inductor_meta` 的 `autotune_pointwise`（默认 True）或 `max_autotune`/`max_autotune_pointwise` 打开。否则原样调用上游 `original_func`（`mcPytorch/torch/_inductor/maca/triton_heuristics/pointwise.py:71-74`）。

配置生成（`mcPytorch/torch/_inductor/maca/triton_heuristics/pointwise.py:37-60`）：

- `numel = prod(size_hints.values())`
- `bs = max(256, min(numel // 128, 2048))`
- 三组基础配置：`triton_config(size_hints, bs, num_elements_per_warp=256)`、`(size_hints, bs // 2, num_elements_per_warp=64)`、`(size_hints, bs * 2, num_elements_per_warp=64)`；其中 `num_elements_per_warp` 只是计算 `num_warps` 的建议值，会被其他上限修正。
- 追加 `autotune_hints_to_configs(inductor_meta.get("autotune_hints", set()), size_hints, bs, triton_meta["device"])`。
- 最终经 `cached_autotune(..., heuristic_type=HeuristicType.POINTWISE)` 返回，空配置直接抛 `NotImplementedError`。

阈值速查：小 shape 下限 `bs=256`（`numel <= 32768` 时 `numel//128 <= 256`）；大 shape 上限 `bs=2048`（`numel >= 262144`）；`bs*2` 最大可到 4096。

## Reduction 与 Persistent 启发式（maca_reduction / maca_persistent）

两者都只处理 `ReductionHint.INNER` 且 `size_hints` 不含 `"y"`（即不处理 3D），并受 `USE_MACA` 与 `cfg.maca.disable_maca_triton_heuristics` 门控。

**`maca_reduction`**（`mcPytorch/torch/_inductor/maca/triton_heuristics/reduction.py:26-51`）：

- 触发条件额外要求 `inductor_meta` 未设 `max_autotune` / `max_autotune_pointwise`（与 persistent 不同）。
- `rnumel = get_total_reduction_numel(size_hints)`，`MAX_R0_BLOCK = 2048`。
- `contiguous_config = triton_config_reduction(size_hints, 1, min(rnumel, MAX_R0_BLOCK), register_intensive=True)`。
- `maca_config_1/2` 的 rblock 取 `rnumel if 256 <= rnumel < MAX_R0_BLOCK else MAX_R0_BLOCK`，`num_warps` 分别为 4 与 8，同样 `register_intensive=True`。
- 返回顺序固定为 `[contiguous, nw4, nw8]`。

**`maca_persistent`**（`mcPytorch/torch/_inductor/maca/triton_heuristics/persistent.py:25-81`）：

- `MAX_PERSISTENT_BLOCK_NUMEL_MACA = 8192`。
- 枚举 `xblock in (1, 8, 32, 128)`，仅当 `xblock == 1` 或 (`nel = rnumel * xblock <= 8192` 且 `xblock <= xnumel`) 时加入配置（`persistent.py:33-45`）。
- 每个 `xblock` 先加一条 `triton_config_reduction(size_hints, xblock, rnumel, register_intensive=True)`；若未开启 `coordinate_descent_tuning`，再计算 `num_warps_4 = max(1, min(nel // (4 * 64), 16))` 与 `num_warps_8 = max(1, min(nel // (8 * 64), 16))` 各生成一条配置，二者相等时只保留前者（`persistent.py:46-66`）。这里的 `64` 就是 MACA warp 宽度。
- 所有配置移除 `prefix_is_reduction(prefix)` 对应的 `Rn_BLOCK`（persistent reduction 不需要），随后若 `autotune_pointwise` / `max_autotune` / `max_autotune_pointwise` 全关闭，则只保留首条 `configs[:1]`（`persistent.py:68-78`）。

| 启发式 | 触发 hint | 维度上限 | rblock / xblock | warp 计算 | 证据 |
|--------|-----------|----------|-----------------|-----------|------|
| pointwise | 1D + autotune | bs 256..2048 | bs, bs/2, 2bs | num_elements_per_warp 256/64/64 | `mcPytorch/torch/_inductor/maca/triton_heuristics/pointwise.py:37-60` |
| reduction | INNER + 无 y + 非 max_autotune | R0 2048 | xblock=1；rnumel∈[256,2048) 取 rnumel | 4 / 8 | `mcPytorch/torch/_inductor/maca/triton_heuristics/reduction.py:33-51` |
| persistent | INNER + 无 y | nel 8192 | xblock 1/8/32/128；rnumel 全量 | max(1,min(nel//(4×64),16)) 等 | `mcPytorch/torch/_inductor/maca/triton_heuristics/persistent.py:33-66` |

## Inductor 64-lane 记账与接线

- `mcPytorch/torch/_inductor/runtime/hints.py:105-110`：`_NUM_THREADS_PER_WARP = 32 if not USE_MACA else 64`。
- `mcPytorch/torch/_inductor/runtime/hints.py:176-183`：`DeviceProperties.warp_size` 在 `device_type != "cpu"` 时取设备属性，缺省值在 `device_type == "maca"` 下为 64。
- `mcPytorch/torch/_inductor/maca/triton_heuristics/__init__.py:1-3` 只导出 `maca_persistent`、`maca_pointwise`、`maca_reduction`。
- `mcPytorch/torch/_inductor/runtime/triton_heuristics.py:78-82` 导入这三个包装器；同一文件在 `pointwise`、`_reduction_configs`、`_persistent_reduction_configs` 定义处分别装饰 `@maca_pointwise`、`@maca_reduction`、`@maca_persistent`（`mcPytorch/torch/_inductor/runtime/triton_heuristics.py:2620`、`:2820`、`:3279`）。
- 开关集中在 `mcPytorch/torch/_inductor/config_maca.py:32-39`：`class maca` 下只有 `enable_maca_triton_mm = 0` 与 `disable_maca_triton_heuristics = 0`；`:41-87` 解析 `MACA_TORCH_COMPILE_CONF=namespace.key:value,...`，支持把带点键写到对应 namespace（如 `maca.disable_maca_triton_heuristics:1`），未知键仅告警不报错。

## KDA/GLA 静态配置与 autotune 空间

**GLA 输出核**（`mcoplib/mcoplib/triton_kda.py:89-99`，`mcoplib/mcoplib/triton_kda.py:216-220`）：

- `_CHUNK_GLA_CONFIGS` 为 `BK in (32, 64)` × `BV in (64, 128)` × `num_warps in (2, 4, 8)` × `num_stages in (2, 3, 4)`，共 36 组；autotune key 为 `["BT", "IS_VARLEN"]`。
- C500 静态配置 `_chunk_gla_c500_config` 只对 `(K,V,BT)=(128,128,64)` 生效（`mcoplib/mcoplib/triton_kda.py:223-238`）：

| 形状 | BK | BV | num_warps | num_stages |
|------|----|----|-----------|------------|
| H=8, T>=1024 | 64 | 128 | 4 | 4 |
| H=8, T<=BT | 64 | 32 | 8 | 4 |
| H=8 其他 | 64 | 64 | 4 | 3 |
| H=64 | 64 | 64 | 4 | 3 |

- `_chunk_gla_c500_baseline_config` 在 `H in (8, 64)` 时固定 `BK=64, BV=64, num_warps=4, num_stages=3`，用于复现外部基线（`mcoplib/mcoplib/triton_kda.py:241-252`）。

**KDA gate 累加和核**：

- 无 xcore 时 `_GATE_BLOCK_SIZES = (32, 64)`（上游高共享内存搜索空间）；xcore1000/1008 时收窄为 `(16, 32)`（`mcoplib/mcoplib/triton_kda.py:320-327`），`num_warps in (2, 4, 8)`，key 为 `["H", "S", "BT", "IS_VARLEN"]`。
- C500 静态表（`mcoplib/mcoplib/triton_kda.py:429-444`）：`(S,BT)==(128,64)` 时，`H=8, T>=1024 → BS=64, nw=2, ns=3`；`H=8 → BS=16, nw=8, ns=3`；`H=64, T==1 → BS=16, nw=1, ns=4`；`H=64 → BS=16, nw=2, ns=3`。

**chunk-KDA fused inter-solve 核**（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:109-155`）：

- 默认 4 组配置，全部 `num_warps=1, num_stages=4`：`(BK,BV,pipeline,scenario)` = `(32,128)`、`(32,16)`、`(64,64)`、`(64,32)`，均带 `cpasync`/`unroll`。
- xcore1000/1008 只保留 `triton.Config({"BK": 32, "BV": 64, "pipeline": "cpasync", "scenario": "unroll"}, num_warps=2, num_stages=4)`，注释写明单配置绕过 Triton Autotuner 的运行时基准；key 为 `["H", "K", "BC", "V", "FUSE_RECOMPUTE", "FUSE_DIAGONAL"]`。
- Autotune 缓存开关 `autotune_cache_kwargs` 仅在 `triton.autotune` 签名含 `cache_results` 时传入，由环境变量 `FLA_CACHE_RESULTS`（默认 `"1"`）控制（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:10-19`）。

## Mamba SSD、DSV4 与通用 autotune 裁剪

**通用裁剪**（`sglang/python/sglang/kernels/ops/mamba/triton_ops/autotune.py:12-44`）：

- `prune_oversized_tiles(tiled_dims)` 返回 `early_config_prune` 回调；对每个 `BLOCK_SIZE_*`，cap 为对应维度参数的最小值的 `next_power_of_2`，且不小于当前候选配置的最小 block（`cap = max(cap, min(c.kwargs[block] for c in configs))`）。
- 只保留所有 block 都 `<= cap` 的配置；若全被裁掉则返回 footprint 最小（`_tile_footprint` 为所有 block 乘积、num_stages、num_warps 三元组）的单条配置。
- `autotune_cache_kwargs` 直接复用 `sglang.kernels.ops.attention.fla.utils.autotune_cache_kwargs`。

**Mamba SSD 配置矩阵**：

| 内核 | 配置规模 | 维度范围 | num_warps / num_stages | key | 裁剪维度 |
|------|----------|----------|------------------------|-----|----------|
| `_chunk_cumsum_fwd_kernel` | 6 | `BLOCK_SIZE_H` 2..64 | 未显式设置（默认） | chunk_size, nheads | `BLOCK_SIZE_H ← nheads` |
| `_chunk_state_fwd_kernel` | 14 | M 32..128, N 32..256, K 32..64 | nw 2/4/8；ns 2..5 | hdim, dstate, chunk_size | M←hdim, N←dstate, K←chunk_size |
| `_state_passing_fwd_kernel` | 6 | `BLOCK_SIZE` 64..2048 | 未显式设置 | dim | `BLOCK_SIZE ← dim` |
| `_chunk_scan_fwd_kernel` | 23 | M 32..128, N 32..256, K 32..64 | nw 2/4/8；ns 1..5 | chunk_size, hdim, dstate, IS_CAUSAL | M←chunk_size, N←hdim, K←chunk_size |
| `_bmm_chunk_fwd_kernel` | 9 | M 32..128, N 32..256, K 32..64 | nw 2/4/8；ns 3..5 | chunk_size, K, IS_CAUSAL | M/N←chunk_size, K←K |

证据：`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:21-35`、`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_state.py:128-215`、`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_state_passing.py:18-32`、`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_chunk_scan.py:21-160`、`sglang/python/sglang/kernels/ops/mamba/triton_ops/ssd_bmm.py:18-79`。

**DSV4 分页反量化**：

- `_nt_bucket(num_tokens) = min((num_tokens + 512) // 1024, 64)`，即最近 1024 取整并封顶 64（`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:27-32`）。
- `SMALL_SPLIT_MAX_TOKENS = 1536`：小于该 token 数走 2D grid `(cdiv(num_tokens, T_TILE), 8)` 的 split 内核（8 列 = 7 个 nope tile + rope），否则走 1D grid 的整 token 内核；注释给实测 break-even 在 2048，1024 附近 +10–16%（`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:21-24`，`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:80-88`）。
- 主内核 15 配置：`T_TILE` ∈ {1,2,4,8}@nw1、{2,4,8,16,32}@nw2、{8,16,32}@nw4、{16,32,64}@nw8；split 内核 14 配置：`T_TILE` ∈ {1,2,4,8,16,32,64}@nw1、{4,8,16,32}@nw2、{16,32,64}@nw4。两者 key 均为 `["NT_BUCKET"]`（`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:111-130`，`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:216-234`）。

**Sparse prefill block-score / top-k**：

- block-score 内核：heuristics 推 `BLOCK_SIZE_KD`/`BLOCK_SIZE_VD`/`HAS_SINK`；autotune 只有单配置 `BLOCK_SIZE_Q=64, BLOCK_SIZE_K=32, num_warps=2, num_stages=3`，注释说明 BSQ=32 虽提高占用（18% vs 6%）但该步 compute-bound，实测慢一倍；key 为 `qk_head_dim, v_head_dim, block_size, use_gumbel_topk`（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:197-224`）。
- top-k 内核：heuristics 推 `BLOCK_SIZE_T = next_power_of_2(topk)`；5 配置 `(BLOCK_SIZE_K, num_warps, num_stages)` = `(256,8,2)`、`(256,4,2)`、`(128,4,2)`、`(128,4,3)`、`(64,2,2)`；key 仅 `["topk"]`（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:469-480`）。

## MoE 与组 GEMM 调参档位（含 C600-U）

- **INT8 分组 GEMM + combine**：`DEFAULT_CONFIG` 固定 `BLOCK_SIZE_M=128`、`BLOCK_SIZE_N=256`、`BLOCK_SIZE_K=128`、`num_warps=8`、`num_stages=2`；注释标定其最佳场景为 C600-U、`hidden=1536`、`new_hidden=4096`、每专家 `M≈640`（`mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py:211-219`）。grid 为 `(num_experts_per_rank, cdiv(max_expert_tokens, block_m), cdiv(new_hidden_size, block_n))`，`group_gemm_combine` 允许 `config` 覆盖默认值（`mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py:222-266`）。
- **mcoplib MoE Python wrapper**：`fused_moe_triton_kernel` 与 `fused_moe_triton_kernel_gptq_awq` 不做校验，把 `**kwargs`（`BLOCK_SIZE_M/N/K`、`GROUP_SIZE_M`、`SPLIT_K`、`num_warps`、`num_stages` 等）直接转发给 `fused_moe_kernel[grid]`（`mcoplib/mcoplib/triton_fused_moe.py:1211-1347`）。`swap_ab` 仅在 SM90 且 `BLOCK_SIZE_M < 64`、`BLOCK_SIZE_N >= 64` 时启用，MACA 上恒为 False（`mcoplib/mcoplib/triton_fused_moe.py:56-65`）；`should_enable_swap_ab` 依赖 `torch.cuda.get_device_capability()[0] >= 9`（`mcoplib/mcoplib/triton_fused_moe.py:28-40`）。
- **MoE sum reduce**：mcoplib 与 sglang 两份实现都是 `BLOCK_M=1`、`BLOCK_DIM=2048`、`NUM_STAGE=1`、`num_warps=16`；sglang 版本在支持 PDL 时追加 `USE_GDC=True, launch_pdl=True`（`mcoplib/mcoplib/triton_fused_moe.py:1804-1837`，`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:1467-1502`）。注意这是 MACA 16 warp 上限内的满配，不能照搬上游更大的 warp 值。

## 反例与缺口

- 反例 1：persistent reduction 若不按 `nel // (k*64)` 重新估 warp，而直接沿用上游按 32 lane 算出的 `num_warps`，会得到 2 倍线程数并抢占寄存器/共享内存。
- 反例 2：xcore1000/1008 上仍向 `chunk_kda` 注入多组 autotune 配置会引入无意义的运行时基准；源码用单配置显式绕过（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:138-143`）。
- 反例 3：DSV4 用裸 `num_tokens` 作 autotune key 会在每个新 token 数上重调；源码用最近 1024 档位封顶 64（`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:27-32`）。
- 缺口：未覆盖 mcPytorch 其他 Inductor 调优路径（mm/bmm 模板、coordinate descent tuner）的 MACA 专属分支，也未上机复核各配置的实际胜出项。
