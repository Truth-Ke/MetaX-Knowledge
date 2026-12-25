---
type: Guide
title: mcTriton 全局硬约束与 64-lane warp（warp64）规则
description: '从 mcoplib/vLLM-metax/sglang/mcPytorch 固定源码提炼的 MACA Triton 设计期硬约束：64-lane warp 与 16-lane shuffle 子组、255 寄存器/线程、C500/C550 64 KiB 与 C600-U 128 KiB 共享内存及 num_stages/num_warps 封顶、xcore1000/xcore1008 arch==80 与 METAX C600-U 两套分派、tl.constexpr 与边界掩码、编译器硬限制（无 3D 批量 dot、无切片/constexpr[0]、fp8e4nv 不能作 tl.dot RHS、e2m1x2 指令无法加载、TMA 不支持）与 tl.dot 精度规则；status draft，未上机复测。'
tags:
- task.design
- task.optimization
- topic.hardware
- topic.compilation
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
- mctriton hard constraints guide
- maca triton warp64 rules
- c500 c600u triton shared memory cap
- mctriton constexpr dot precision rules
- maca triton compiler hard limits
sources:
- key: c600u-opt-hw
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L57-L90
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: reference
- key: c600u-opt-warps
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L140-L175
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: reference
- key: c600u-opt-limits
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L369-L382
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: constraint
- key: c600u-opt-pitfalls
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L466-L484
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: constraint
- key: c600u-opt-cheatsheet
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L428-L447
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md
  role: reference
- key: c500-opt-hw
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md#L16-L26
  locator: Skills/optimized-cuda-kernels/references/c500-optimization-guide.md
  role: reference
- key: c600-opt-hw
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md#L32-L57
  locator: Skills/optimized-cuda-kernels/references/c600-optimization-guide.md
  role: reference
- key: vllm-unified-smem
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/triton_unified_attention.py#L934-L999
  locator: vllm_metax/v1/attention/ops/triton_unified_attention.py
  role: implementation
- key: vllm-patch-chunk-delta
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py#L42-L54
  locator: vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py
  role: implementation
- key: vllm-patch-kda
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/kda.py#L16-L34
  locator: vllm_metax/patch/bugfix/triton_support/kda.py
  role: constraint
- key: vllm-patch-moe-lora
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py#L8-L64
  locator: vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py
  role: constraint
- key: mcoplib-quantize-warp
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quantize_k_cache.py#L52-L62
  locator: mcoplib/triton_quantize_k_cache.py
  role: implementation
- key: mcoplib-flash-block-smem
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_flash_attn_fwd_with_block_score.py#L204-L217
  locator: mcoplib/triton_flash_attn_fwd_with_block_score.py
  role: implementation
- key: sglang-moe-dot
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L597-L620
  locator: python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py
  role: implementation
- key: mcoplib-indexer-fp4
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py#L91-L102
  locator: mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py
  role: implementation
- key: vllm-unified-td
  snapshot: maca-deepdive-vllm-metax-2b99eff7
  resource: https://gitee.com/metax-maca/vLLM-metax/blob/2b99eff74caa80616ad5b9afd20502b34b194ed1/vllm_metax/v1/attention/ops/triton_unified_attention.py#L869-L884
  locator: vllm_metax/v1/attention/ops/triton_unified_attention.py
  role: constraint
- key: mcoplib-kda-arch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L80-L99
  locator: mcoplib/triton_kda.py
  role: implementation
- key: mcoplib-kda-config
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L223-L238
  locator: mcoplib/triton_kda.py
  role: implementation
- key: mcoplib-chunk-kda-arch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py#L54-L143
  locator: mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py
  role: implementation
- key: mcoplib-chunk-delta-arch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L37-L55
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
- key: mcoplib-tilelang-sched
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_sparse_attention.py#L1515-L1535
  locator: mcoplib/tilelang_sparse_attention.py
  role: supporting
- key: mcoplib-xcore-query
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py#L15-L38
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py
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
- key: mcpytorch-pointwise
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/_inductor/maca/triton_heuristics/pointwise.py#L37-L60
  locator: torch/_inductor/maca/triton_heuristics/pointwise.py
  role: implementation
- key: mcpytorch-persistent
  snapshot: maca-deepdive-mcpytorch-eda08b2f
  resource: https://gitee.com/metax-maca/mcPytorch/blob/eda08b2f4982b7009704c3d53bdcacfa402e74cb/torch/_inductor/maca/triton_heuristics/persistent.py#L33-L66
  locator: torch/_inductor/maca/triton_heuristics/persistent.py
  role: implementation
- key: mcoplib-kda-dot
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L171-L213
  locator: mcoplib/triton_kda.py
  role: implementation
- key: mcoplib-moe-combine-dot
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_moe_quant_group_gemm_combine.py#L155-L178
  locator: mcoplib/triton_moe_quant_group_gemm_combine.py
  role: implementation
- key: mcoplib-flash-block-static
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_flash_attn_fwd_with_block_score.py#L284-L290
  locator: mcoplib/triton_flash_attn_fwd_with_block_score.py
  role: implementation
- key: sglang-mamba-autotune
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/mamba/triton_ops/autotune.py#L19-L44
  locator: python/sglang/kernels/ops/mamba/triton_ops/autotune.py
  role: implementation
- key: mcoplib-dsv4-bucket
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dsv4_dequantize_k_cache_paged.py#L27-L32
  locator: mcoplib/triton_dsv4_dequantize_k_cache_paged.py
  role: implementation
claims:
- id: warp64-ledger
  kind: code
  section: 1. 64-lane warp、线程与寄存器账本
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - c600u-opt-hw
  - c600-opt-hw
  - c500-opt-hw
  - mcpytorch-hints
  - mcpytorch-hints-warp
  - mcoplib-quantize-warp
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L59-L69
  note: C500/C600-U warp 均为 64 线程（不是 32），shuffle 硬件子群 16 lane；C600-U 每 AP 4 PEU × 8 warp × 64 = 2048 线程、单线程 255 寄存器；mcPytorch 以 _NUM_THREADS_PER_WARP=64 与 DeviceProperties.warp_size 回退 64 对齐。
- id: smem-stage-caps
  kind: code
  section: 2. 共享内存 64 KiB vs 128 KiB 与 num_stages/num_warps 上限
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - c500-opt-hw
  - c600-opt-hw
  - vllm-unified-smem
  - vllm-patch-chunk-delta
  - vllm-patch-kda
  - vllm-patch-moe-lora
  - mcoplib-quantize-warp
  - mcoplib-flash-block-smem
  locator: vllm_metax/v1/attention/ops/triton_unified_attention.py#L934-L999
  note: C500 共享内存 64 KiB/SM、C600-U 128 KiB/AP；unified_attention 以 shared_memory_per_block<=64KiB 降为 num_stages=1，512 宽 bf16 head 在 BLOCK_M=16/TILE=32 下即使 stage=1 也需 80 KiB，TILE=16 需 48 KiB；chunk_delta_h 只保留 num_stages=[1]；MACA KDA 上限 num_warps=16（上游 32 不可用）；MoE-LoRA 实际 65536 字节而驱动上报 98304。
- id: compiler-limits
  kind: code
  section: 3. 编译器硬限制与规避写法
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - c600u-opt-limits
  - c600u-opt-pitfalls
  - mcoplib-indexer-fp4
  - sglang-moe-dot
  - vllm-unified-td
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L369-L382
  note: MACA triton 3.6.0/maca 3.8.2 上 3D 批量 tl.dot、t[0] 静态索引、Python 切片、变量 block_shape、list.append 均编译/launch 失败；cvt.rn.satfinite.e2m1x2 令 load_binary 报 device kernel image is invalid；fp8e4nv 不能作 tl.dot RHS；MACA 不支持 TMA，use_td=True 显式拒绝；cache_modifier 实测无效。
- id: arch-dispatch
  kind: code
  section: 4. xcore1000/xcore1008 与 c600u 分派规则
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-kda-arch
  - mcoplib-kda-config
  - mcoplib-chunk-kda-arch
  - mcoplib-chunk-delta-arch
  - mcoplib-tilelang-sched
  - mcoplib-xcore-query
  locator: mcoplib/triton_kda.py#L80-L99
  note: C500 家族用 backend=="maca" and arch==80 或 libmcruntime 的 ISA 属性拼出 xcore1000/xcore1008；C600-U 用 warp_size==64 且 shared_memory_per_block>=128KiB 或设备名精确等于 METAX C600-U；xcore 分支用单一 triton.Config 绕过 autotune 基准测试。
- id: constexpr-mask
  kind: code
  section: 5. tl.constexpr、循环展开与边界掩码
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - c600u-opt-warps
  - c600u-opt-limits
  - c600u-opt-cheatsheet
  - mcoplib-flash-block-static
  - sglang-mamba-autotune
  - mcoplib-dsv4-bucket
  locator: Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md#L159-L175
  note: 运行时 trip-count 循环无法展开/流水，静态量必须 constexpr；block_size 必须整除 BLOCK_SIZE_K（tl.static_assert）；varlen/尾块用 boundary_check 与 valid 掩码；autotune key 用最近 1024 取整档位而非裸 T；make_block_ptr 的 block_shape 必须字面量常量。
- id: dot-precision
  kind: code
  section: 6. tl.dot、累加器与数值精度规则
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-moe-dot
  - mcoplib-moe-combine-dot
  - mcoplib-kda-dot
  - c600u-opt-hw
  locator: sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py#L597-L620
  note: fp8e4nv 不能作 tl.dot 右操作数，MACA 上先把两端提升到 compute_type 再用 FP32 累加；int8×int8 用 out_dtype=tl.int32 走 INT8 张量核再转 fp32；bf16/fp16 输入先转 fp32 累加并在写回前转 dtype；fp32/TF32 dot 峰值约 34 TFLOP/s，bf16 约 270 TFLOP/s。
gaps:
- 未在本机验证 C550 设备名是否命中 METAX C500 前缀，亦未覆盖 C550 与 C600-U 的 128 KiB 以外的共享内存配置。
- 编译器硬限制来自参考文档中的实测表，缺少当前安装版本的独立编译复现。
- 未整理全部 triton_*.py 中 num_warps/num_stages 的实际取值分布，仅覆盖代表性内核。
---

## 结论与适用边界

本卡把散落在 `mcoplib`、`vLLM-metax`、`sglang` 与 `mcPytorch` 固定快照里的 MACA Triton 约束收敛为设计期检查表。每条结论都绑定可回查的源码或随仓参考文档行号；未在任何卡上执行编译或基准测试，`status: draft`、`verify.unverified`。

## 1. 64-lane warp、线程与寄存器账本

- C500 参考表写 `Warp Size = 64`、`Max Threads/Block = 1024 = 32 warps`、`Max Threads/SM = 2048 = 64 warps`、`Shared Memory = 64KB/SM`、`Registers = 256 per thread max`（`mcoplib/Skills/optimized-cuda-kernels/references/c500-optimization-guide.md:16-26`）。
- C600-U 参考表写 warp 为 64 线程、shuffle 硬件子群 16 lane、每 AP 4 PEU × 8 warp、单线程最大 255 寄存器；Triton 优化指南写 64 AP，而另一份 C600-U 指南写物理 32 AP、设备 `multiProcessorCount` 报 28（两份文档口径不一致，grid 计算应以实际设备属性为准）（`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:59-69`，`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:32-37`）。后一份指南还给出单 AP 共享内存 128 KB、L1 32 KB、L2 2 MB，并强调 `block 必须是 warp(64) 的整数倍`（`mcoplib/Skills/optimized-cuda-kernels/references/c600-optimization-guide.md:32-57`）。
- `num_warps` 的换算底色是 64：每线程元素数 = `BLOCK_H / (num_warps × 64)`，纯流式算子要顶到每线程 ≥32 B，实测 `BLOCK_H=1024, bf16` 时 `num_warps=1`（64 线程）达约 1553 GB/s，而默认 `num_warps=4`（256 线程）仅约 820 GB/s（`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:140-157`）。但同一文档明确限定：含 `tl.dot` + 掩码 scatter 的混合算子 `num_warps=1` 会饿死发射，最优常在 4。
- 框架侧把这个常数写死：mcPytorch `hints.py` 中 `_NUM_THREADS_PER_WARP = 32 if not USE_MACA else 64`（`mcPytorch/torch/_inductor/runtime/hints.py:105-110`），`DeviceProperties.warp_size` 在 maca 默认回退 64（`mcPytorch/torch/_inductor/runtime/hints.py:176-183`）；Inductor 的 MACA 启发式直接用 `nel // (4 * 64)` 与 `nel // (8 * 64)` 算 warp 数（`mcPytorch/torch/_inductor/maca/triton_heuristics/persistent.py:47-49`）。
- mcoplib 量化代码给出同一事实的注释依据：C500 每个 Triton warp 64 lane，单 warp 覆盖 128 值规约，故单 token 路径 `num_warps=1`（`mcoplib/mcoplib/triton_quantize_k_cache.py:52-57`）；Gluon 内核也以 64-lane 布局注释直接约束 `num_warps=1`（`mcoplib/mcoplib/triton_dequantize_k_cache_gluon.py:29-33`）。

## 2. 共享内存 64 KiB vs 128 KiB 与 num_stages/num_warps 上限

| 芯片/场景 | 共享内存/限制 | 代码中的硬约束 | 证据 |
|-----------|---------------|----------------|------|
| C500/C550 | 64 KiB/SM（参考表） | unified_attention 在 `shared_memory_per_block <= 64*1024` 时把 `num_stages` 从 2 降到 1 | `vLLM-metax/vllm_metax/v1/attention/ops/triton_unified_attention.py:934-946` |
| C500 | 512 宽 bf16 head 在 `BLOCK_M=16, TILE_SIZE=32` 下即使 `num_stages=1` 需 80 KiB；`TILE_SIZE=16` 需 48 KiB | 触发时把 prefill/decode TILE 都裁到 16；FP8 Q 要求 `TILE_SIZE >= 32` | `vLLM-metax/vllm_metax/v1/attention/ops/triton_unified_attention.py:993-999` |
| C500/C600-U | chunk delta-h 单 stage | autotune 配置只保留 `num_stages=[1]`，`BV` 取 32/64、`num_warps` 取 2/4 | `vLLM-metax/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py:42-54` |
| MACA | KDA 不支持上游 32 warp | `NUM_WARPS_AUTOTUNE = [2, 4, 8, 16]`、`BT_LIST_AUTOTUNE = [32, 64, 128]`、`num_stages in [2, 3]` | `vLLM-metax/vllm_metax/patch/bugfix/triton_support/kda.py:16-34` |
| MACA | 驱动上报 98304 B，但 Triton 按 65536 B 校验 | MoE-LoRA 只在 `get_max_shared_memory_bytes < 68KB` 时降 stage，因此补丁把该函数改为读 `props.shared_memory_per_block`，回退 64 KiB | `vLLM-metax/vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py:8-28`，`vLLM-metax/vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py:49-64` |
| C600-U | 128 KiB/AP | split-KV 调优调度要求 `warp_size == 64`、`max_threads_per_block >= 256`、`shared_memory_per_block >= 128*1024` | `mcoplib/mcoplib/tilelang_sparse_attention.py:1515-1535` |
| C500/C600-U | 公开量化入口限制 | `num_warps` 只允许 `(1, 2, 4)`，`block_m` 只允许 `(1,2,4,8,16,32,64)` | `mcoplib/mcoplib/triton_quantize_k_cache.py:713-716` |
| 64 KiB 假设 | block-score 内核单配置 `num_warps=2, num_stages=3` | 注释写小 sub-tile 降低 K/V 共享内存、提升 64KB-smem/SM 占用率；`num_stages=1` 才保证 ≤64KB | `mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:204-217` |

设计含义：

1. 在 C500/C550 上默认从 `num_stages=1` 或 `2` 起算；大 head tile 必须按 `BLOCK_M × TILE_SIZE × head_dim × dtype_bytes × stages` 估算共享内存，不能只看 `num_stages` 数字。
2. `num_warps` 上限受 1024 threads/block 约束：64 lane 下最多 16 warp；上游 32 warp 配置在 MACA 直接不可用。
3. 若共享内存上报 API 返回 opt-in 属性（如 98304），不要直接用它对照 Triton 的 65536 校验门限；以实测 `props.shared_memory_per_block` 或实际 launch 上限为准。

## 3. 编译器硬限制与规避写法

`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:369-382` 给出 triton 3.6.0 / maca 3.8.2 上实测的硬限制：

| 写法 | 现象 | 规避 |
|------|------|------|
| 3D 批量 `tl.dot`（`[2,M,K]×[2,K,N]`） | launch 报 `memory size or pointer value too large to fit in 32 bit` | 沿 M 维拼 2D 单次 dot（join/reshape/split） |
| 静态索引 `t[0]` | 编译报 `unsupported tensor index: constexpr[0]` | `tl.split`、`tl.reshape`、`tl.permute` |
| Python 切片 `t[:, a:b]` | 编译报 `unsupported tensor index: <slice object>` | reshape/permute/mask |
| `make_block_ptr` 的 `block_shape` 存进变量 | 报 `Expected a list of constant integers in block_shape` | 字面量内联 `(BC, GH * K)` |
| 用 `num_stages` 让微 MMA 异步重叠 | ns=1..4 完全无差 | 放弃微 tile 异步幻想，靠 read-once 与合并 MMA |
| `@jit` 内 `list.append` / list 索引 | `'append' is not in list` | 标量/张量 `acc` 累加 |
| `tl.static_range` 建 list | 编译报错 | 只用它做展开 |

其他与芯片相关的硬限制与对应源码证据：

- **FP8 不能直接作 `tl.dot` RHS**：sglang `fused_moe_kernel` 在 `IS_MACA` 为真且走 FP8 时，先 `a.to(compute_type)`、`b.to(compute_type)` 再 `tl.dot`，注释明确写 `MetaX Triton does not support fp8e4nv as tl.dot's RHS`（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:597-620`）。
- **E2M1 转换指令无法加载**：`cvt.rn.satfinite.e2m1x2` 会让 MACA 在 `load_binary` 报 `device kernel image is invalid`，因此 indexer MXFP4 打包在 `"metax" in torch.__version__.lower()` 时默认切到逐位等价的软件实现 `_fp32x2_to_fp4x2_sw`，并保留 `MCOP_INDEXER_K_FP4_ASM=1|0` 覆盖开关（`mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:91-102`）。
- **TMA / tensor descriptor 不支持**：`unified_attention` 在 `use_td=True` 时直接抛 `NotImplementedError`，提示 `make_tensor_descriptor no support , case not support tma on maca; use use_td=False`（`vLLM-metax/vllm_metax/v1/attention/ops/triton_unified_attention.py:869-884`）。
- **`cache_modifier` 无效**：`.cg`/`.cs` 在 MACA 上实测 ±0；寄存器溢出悬崖在 `TT=32/nw=1` 时 `32×512/64 = 256 > 255` 触发 spill，带宽崩到 157–339 GB/s（`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:466-484`）。

## 4. xcore1000/xcore1008 与 c600u 分派规则

MACA 上没有单一、全局统一的架构探测 API，源码中至少存在三类互不等价的判定，设计期必须明确选哪一类：

1. **Triton target arch 判定**：`mcoplib/mcoplib/triton_kda.py:80-86` 与 `mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:54-63` 用 `triton.runtime.driver.active.get_current_target()`，当 `backend == "maca" and arch == 80` 时认定为 xcore1000/xcore1008（C500 家族）；异常时 fail-closed 为 `False`。`triton_causal_conv1d_fwd.py:11-20` 同样使用该判定。
2. **MACA runtime ISA 属性判定**：`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:37-55` 与 `mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:15-38` 在 `backend == "maca"` 时用 ctypes 调 `mcExtDeviceGetAttribute` 读取 ISA major/minor（属性 6/7），拼成 `xcore1000`/`xcore1008` 字符串；查询失败返回 `None`（fail-closed）。
3. **CUDA 风格设备名判定**：`mcoplib/mcoplib/triton_dequantize_k_cache.py:104-111` 以 `METAX C500` 前缀识别 C500、以 `METAX C600-U` 精确匹配识别 C600-U；`mcoplib/mcoplib/triton_quantize_k_cache.py:52-62` 用同一名称判定单 token warp 数（C500 → 1，否则 4）与 C600-U 分支。
4. **资源属性判定**：`mcoplib/mcoplib/tilelang_sparse_attention.py:1515-1535` 用 `warp_size == 64`、`max_threads_per_block >= 256`、`shared_memory_per_block >= 128*1024` 匹配调优调度，不依赖产品名。

分派对配置的影响：

- C500 专用静态配置在 `mcoplib/mcoplib/triton_kda.py:223-238`：`(K,V,BT)=(128,128,64)` 且 `H=8, T>=1024` 用 `BK=64, BV=128, num_warps=4, num_stages=4`；`H=8, T<=BT` 用 `BV=32, num_warps=8`；`H=8/64` 其余用 `BV=64, num_warps=4, num_stages=3`。
- `triton_chunk_kda_fwd_kernel_inter_solve_fused.py` 在 xcore1000/1008 上把 autotune 列表缩成单个 `triton.Config({"BK": 32, "BV": 64, "pipeline": "cpasync", "scenario": "unroll"}, num_warps=2, num_stages=4)`，注释说明单配置绕过 Autotuner 的运行时基准测试（`mcoplib/mcoplib/triton_chunk_kda_fwd_kernel_inter_solve_fused.py:109-143`）。
- `triton_sglang_chunk_delta_h.py` 对 C500 与 C600-U 使用相反调参：H=12/T=8192/N=4 只在 C500 走 fused K=128/BV=32 路径，代码注释写明 C600-U 在该路径回退，因此和未实测设备一起保留通用 BV=64（具体分支与 `_is_metax_c500` 守卫见 `mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:875-894`）。

## 5. tl.constexpr、循环展开与边界掩码

- **一切静态量 constexpr 化**：维度、行数、循环边界、tile 尺寸都应声明为 `tl.constexpr`；运行时 trip-count 会让每次 `tl.load` 串行等待累加，无法展开或软件流水（`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:159-175`）。`_combine_kernel` 仅此一项在 `nvb=2` 时从 600 提到 820 GB/s。
- **`make_block_ptr` 的边界与掩码**：`tl.load(block_ptr, boundary_check=(0, 1))` 配合 `valid`/`mask` 处理 varlen 与尾块；`v_block` 等分支用 `tl.where(causal_mask, a_block, 0.0)` 后再做 dot（`mcoplib/mcoplib/triton_kda.py:171-213`）。
- **跨 tile 整除约束用 static_assert**：block-score 内核要求 `block_size % BLOCK_SIZE_K == 0`，并用 `SUB_TILES_PER_BLOCK = block_size // BLOCK_SIZE_K` 做 `tl.static_range`（`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:284-290`）。`make_block_ptr` 的 `block_shape` 必须字面量常量，不能先存中间变量（`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:369-382`）。
- **规格参数用 `do_not_specialize` 冻结**：`@triton.jit(do_not_specialize=["T"])` 让运行时长 T 不参与重编译特化（`mcoplib/mcoplib/triton_kda.py:102-121`）。
- **autotune 裁剪与 key 档位**：mamba `prune_oversized_tiles` 把超过被切维度 2 幂上界的 tile 配置裁掉，并至少保留最小 footprint 配置（`sglang/python/sglang/kernels/ops/mamba/triton_ops/autotune.py:19-44`）；DSV4 分页反量化用最近 1024 取整并封顶 64 的 `_nt_bucket` 作为 autotune key，避免粗桶首遇定调（`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:27-32`）。
- **纯流式 warp 方向**：纯流式从 `num_warps=1` 起扫；混合 dot/scatter 从 `num_warps=4` 起扫；参考表把 `tl.constexpr`、mask、fp32 累加、read-once、stacked dot 列为速查项（`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:428-447`）。

## 6. tl.dot、累加器与数值精度规则

- **FP8 输入提升**：`IS_MACA` 为真时，`use_fp8_w8a8` 的 block-wise 与 per-tensor 两条路径都先把 `a`、`b` 转到 `compute_type`（bf16/fp16），再做 `tl.dot`，FP32 累加与 scale 乘法保持原样（`sglang/python/sglang/kernels/ops/moe/fused_moe_triton_kernels.py:597-620`）。这是迁移时最容易漏掉的一处：NVIDIA 上可用的 `tl.dot(fp8, fp8)` 在 MACA 上不可用。
- **INT8 张量核累加**：`tl.zeros((BLOCK_SIZE_M, BLOCK_SIZE_N), dtype=tl.int32)` 与 `tl.dot(a, w, out_dtype=tl.int32)` 显式要求 `int8 × int8 -> int32`，随后 `acc.to(tl.float32)` 再乘 `per_token_scale * router_weight * experts_scale`（`mcoplib/mcoplib/triton_moe_quant_group_gemm_combine.py:155-178`）。权重直接按 `[K, N]` 载入布局，避免循环内 `tl.trans` 与共享内存转置。
- **bf16/fp16 的 FP32 累加**：GLA 输出核 `output = tl.zeros([BT, BV], dtype=tl.float32)`，块读入后按 `q.dtype` 转回，两个 `tl.dot` 分别累加，最后 `output.to(o_block_ptr.dtype.element_ty)` 写回（`mcoplib/mcoplib/triton_kda.py:171-213`）；chunk delta-h 把 `b_h1..4` 保持 FP32，`b_v` 转成 `k.dtype.element_ty` 后 `tl.trans(tl.dot(b_k, b_v))` 累加回状态（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/chunk_delta_h.py:171-188`）。
- **TF32 与 bf16 取舍**：C600-U 参考表写 bf16 Tensor Core 约 270 TFLOP/s、fp32/TF32 dot 约 34 TFLOP/s，真 fp32 dot 是 3-pass 模拟，需 `allow_tf32=True` 才走硬件（`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:66-69`）；GLA 内核在因果块上显式传 `allow_tf32=False`（`mcoplib/mcoplib/triton_kda.py:205-213`），而参考文档在微 tile gather+MMA 上建议先试 `allow_tf32=True`。
- **写回类型显式化**：`tl.store(..., boundary_check=(0,1))` 前统一 `.to(o_block_ptr.dtype.element_ty)`（`mcoplib/mcoplib/triton_kda.py:209-213`），避免隐式类型提升改变 bf16 舍入。

## 反例与缺口

- 反例 1：在 C500 上按上游习惯用 `num_stages=3` 跑大 head attention，未估算 80 KiB 共享内存需求，会在 launch 阶段超限（对应 `vLLM-metax/vllm_metax/v1/attention/ops/triton_unified_attention.py:993-999` 的注释）。
- 反例 2：用驱动 opt-in 上报的 98304 字节做 stage 判断，实际 Triton 按 65536 校验，导致上游降 stage 分支永不触发并在 `profile_run` 报 `OutOfResources`（`vLLM-metax/vllm_metax/patch/bugfix/triton_support/fused_moe_lora_shmem.py:8-28`）。
- 反例 3：把 `t[0]`、Python 切片或 3D 批量 dot 写进内核，在 NVIDIA 可过但在 MACA 编译/launch 直接失败（`mcoplib/Skills/optimized-cuda-kernels/references/c600u_triton_kernel_optimize.md:369-382`）。
- 缺口：c550 的独立设备名与共享内存上限未在源码中显式出现；参考文档的实测数据未在本机复测。
