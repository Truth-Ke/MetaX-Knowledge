---
type: API
title: mcTriton kernel 与 Gluon API 参考：入口、布局原语与设备分派
description: '按 mcoplib/McFlashInfer 固定源码整理的 mcTriton API 参考：triton.language 与 triton.experimental.gluon 原语面（BlockedLayout/SliceLayout/constexpr/static_range/inline_asm_elementwise）、K 缓存量化/反量化公开入口与档位分派（2048/8192/16384/32768/65536/12288 与 C600-U 57/32/2048/8192）、xcore1000/xcore1008 与 METAX C600-U 探测方式、KDA/GLA 与 DSV4 入口签名、triton_utils 占位 API；status draft，未上机复测。'
tags:
- task.lookup
- task.implementation
- topic.operators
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
- mctriton gluon api reference
- mcoplib triton entrypoint catalog
- triton k cache gluon dispatch api
- gluon blockedlayout c500 c600u api
- mctriton kda dsv4 public api
sources:
- key: mcoplib-dequant-gluon
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dequantize_k_cache_gluon.py#L1-L110
  locator: mcoplib/triton_dequantize_k_cache_gluon.py
  role: implementation
- key: mcoplib-quant-gluon
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quantize_k_cache_gluon.py#L1-L73
  locator: mcoplib/triton_quantize_k_cache_gluon.py
  role: implementation
- key: mcoplib-dequant-c600u
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dequantize_k_cache_c600u.py#L1-L94
  locator: mcoplib/triton_dequantize_k_cache_c600u.py
  role: implementation
- key: mcoplib-quant-c600u
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quantize_k_cache_c600u.py#L1-L197
  locator: mcoplib/triton_quantize_k_cache_c600u.py
  role: implementation
- key: mcoplib-dequant-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dequantize_k_cache.py#L256-L332
  locator: mcoplib/triton_dequantize_k_cache.py
  role: implementation
- key: mcoplib-quant-dispatch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quantize_k_cache.py#L699-L751
  locator: mcoplib/triton_quantize_k_cache.py
  role: implementation
- key: mcoplib-quant-launch
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quantize_k_cache.py#L47-L63
  locator: mcoplib/triton_quantize_k_cache.py
  role: implementation
- key: mcoplib-kda-api
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L80-L100
  locator: mcoplib/triton_kda.py
  role: implementation
- key: mcoplib-kda-entry
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_kda.py#L255-L312
  locator: mcoplib/triton_kda.py
  role: implementation
- key: mcoplib-dsv4
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dsv4.py#L149-L218
  locator: mcoplib/triton_dsv4.py
  role: implementation
- key: mcoplib-xcore
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py#L15-L38
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py
  role: implementation
- key: mcoplib-triton-utils
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_utils/importing.py#L8-L91
  locator: mcoplib/triton_utils/importing.py
  role: header
- key: mcoplib-triton-utils-init
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_utils/__init__.py#L1-L14
  locator: mcoplib/triton_utils/__init__.py
  role: header
- key: mcfi-triton-init
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/triton/__init__.py#L1-L6
  locator: flashinfer/triton/__init__.py
  role: implementation
- key: mcfi-triton-utils
  snapshot: maca-deepdive-mcflashinfer-4d23f89f
  resource: https://github.com/MetaX-MACA/McFlashInfer/blob/4d23f89fab846c48f40dc096a90fcb2b3ea3e006/flashinfer/triton/utils.py#L1-L28
  locator: flashinfer/triton/utils.py
  role: implementation
public_api:
- 'mcoplib.triton_utils: HAS_TRITON, triton, tl'
- 'mcoplib.triton_dequantize_k_cache: dequantize_k_cache_paged_optimized'
- 'mcoplib.triton_quantize_k_cache: quantize_k_cache_separate_optimized'
- 'mcoplib.triton_kda: chunk_gla_fwd_o_gk, kda_gate_chunk_cumsum, prepare_chunk_indices, chunk_gla_fwd_kernel_o, kda_gate_chunk_cumsum_vector_kernel'
- 'mcoplib.triton_dsv4: fused_indexer_q_rope_int8_quant'
- 'mcoplib.triton_fused_sigmoid_gating_delta_rule_update_xcore1000: get_xcore_arch, is_supported_xcore, glm53_flash_recurrent_kernel, glm53_flash_n2_recurrent_kernel, workspace_base_kernels'
- 'triton.experimental.gluon: gluon.jit'
- 'triton.experimental.gluon.language: BlockedLayout, SliceLayout, constexpr, program_id, arange, load, store, static_range, convert_layout, inline_asm_elementwise, fdiv, fma, where, max, min'
- 'triton.language: constexpr, make_block_ptr, dot, cumsum, exp2, sigmoid, inline_asm_elementwise, do_not_specialize'
- 'triton: jit, autotune, heuristics, Config'
- 'McFlashInfer.flashinfer.triton: pack_ragged_tensor, pad_ragged_tensor_to_multiple_of, cascade, sm_constraint_gemm'
- 'McFlashInfer.flashinfer.triton.utils: check_input, check_dim, check_shape, check_device'
claims:
- id: gluon-api-layout
  kind: code
  section: Gluon API 与 64-lane 布局契约
  scope:
    platforms:
    - c500
  evidence:
  - mcoplib-dequant-gluon
  - mcoplib-quant-gluon
  locator: mcoplib/triton_dequantize_k_cache_gluon.py#L21-L64
  note: Gluon 内核用 triton.experimental.gluon.jit 与 gl.constexpr 声明 BlockedLayout/SliceLayout；注释写明 4 rows x 2 groups x 8 lanes 与 2 rows x 4 groups x 8 lanes 都恰好占满 1 个 64-lane warp，dispatch 固定 num_warps=1。
- id: kcache-dispatch-thresholds
  kind: code
  section: K 缓存量化/反量化入口与档位分派
  scope:
    platforms:
    - c500
    - c600u
  evidence:
  - mcoplib-dequant-dispatch
  - mcoplib-quant-dispatch
  - mcoplib-quant-launch
  locator: mcoplib/triton_dequantize_k_cache.py#L262-L315
  note: dequantize_k_cache_paged_optimized 按 num_tokens/row_mask/device 在 2048/8192/12288/16384/32768 与 c600u 的 32768 档位间切换；quantize_k_cache_separate_optimized 在 C600-U 用 57/32/65/1024/2048/8192 档位，C500 用 64/4096/8192/32768 档位并优先 Gluon 全组内核。
- id: xcore-arch-detection
  kind: code
  section: xcore1000/xcore1008 与 c600u 设备分派 API
  scope:
    platforms:
    - c500
    - c550
  evidence:
  - mcoplib-xcore
  - mcoplib-kda-api
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py#L15-L38
  note: get_xcore_arch 通过 libmcruntime.so 的 mcExtDeviceGetAttribute 查询 ISA major/minor（属性 6/7）拼成 xcore{MMmm}，is_supported_xcore 只接受 xcore1000/xcore1008；triton_kda 等价门为 backend=="maca" and arch==80。
- id: tl-generic-api
  kind: code
  section: triton.language 通用 API 与入口签名
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-kda-entry
  - mcoplib-dsv4
  - mcfi-triton-init
  - mcfi-triton-utils
  locator: mcoplib/triton_kda.py#L255-L312
  note: triton_kda 暴露 chunk_gla_fwd_o_gk（B,T,H,D 校验、varlen 要求 B==1、power-of-two chunk_size）与 kda_gate_chunk_cumsum；triton_dsv4 暴露 fused_indexer_q_rope_int8_quant（H==64、D==128、cos_sin 末维 64，T<2048 用 BLOCK_T=4 否则 2，num_warps=1）。
- id: c600u-gluon-entry
  kind: code
  section: C600-U 专用 Gluon 内核与入口
  scope:
    platforms:
    - c600u
  evidence:
  - mcoplib-dequant-c600u
  - mcoplib-quant-c600u
  - mcoplib-quant-dispatch
  locator: mcoplib/triton_quantize_k_cache_c600u.py#L8-L62
  note: C600-U 分支由设备名完全等于 METAX C600-U 判定，使用 2-row/2-group/16-lane 布局、倒数常量 0x3B124925，decode 路径保留 scale=0 且用 IEEE 舍入，与多 token 路径语义不同。
- id: triton-utils-placeholder
  kind: code
  section: triton_utils 依赖探测与占位 API
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-triton-utils
  - mcoplib-triton-utils-init
  locator: mcoplib/triton_utils/importing.py#L8-L91
  note: HAS_TRITON 通过 find_spec 与 active driver 数为 1 探测；不可用时 triton/tl 退化为 TritonPlaceholder/TritonLanguagePlaceholder（仅保留 jit/autotune/heuristics/Config 与少量 dtype 属性）。
gaps:
- 未核对 mcoplib 中所有 triton_*.py 的公开符号，仅覆盖 K 缓存、KDA/GLA、DSV4 与 xcore1000 相关入口。
- Gluon 内核的 num_warps/num_stages 约束来自分发器实参，缺少 MACA 编译器前端对实验性 Gluon API 的完整支持矩阵。
- 缺少各入口在 c550 上的独立实测或设备名分派证据（c550 可能落入 C500 前缀或通用分支，需上机确认）。
---

## 结论与适用边界

本卡只描述 `mcoplib/mcoplib` 与 `McFlashInfer/flashinfer/triton` 中固定快照可直接读到的 Triton/Gluon 入口与分派 API。所有行号来自 `maca-deepdive-mcoplib-39511c53` 与 `maca-deepdive-mcflashinfer-4d23f89f`；未在任何卡上实测性能或数值，`status: draft`、`verify.unverified`。

## Gluon API 与 64-lane 布局契约

`triton.experimental.gluon` 以两个模块暴露：`gluon`（`@gluon.jit`）与 `gl`（`triton.experimental.gluon.language`，提供 `constexpr`、`BlockedLayout`、`SliceLayout`、`program_id`、`arange`、`load`、`store`、`static_range`、`convert_layout`、`inline_asm_elementwise`、`fdiv`、`fma`、`where`、`max`、`min` 等）。反量化 Gluon 内核把布局显式写成 64-lane 归属：`mcoplib/mcoplib/triton_dequantize_k_cache_gluon.py:29-33` 用 `BlockedLayout([1, 1, 8], [4, 2, 8], [1, 1, 1], [2, 1, 0])` 覆盖 4 行 × 2 组 × 8 列；`mcoplib/mcoplib/triton_dequantize_k_cache_gluon.py:74-75` 与 `:120-121` 用 `BlockedLayout([1, 1, 16], [2, 4, 8], [1, 1, 1], [2, 1, 0])` 覆盖 2 行 × 4 组 × 8 列，注释明确写明等于一个物理 64-lane warp。量化 Gluon 内核 `mcoplib/mcoplib/triton_quantize_k_cache_gluon.py:33-37` 用 `[1, 1, 16] × [4, 4, 4]` 使 4 行 × 4 组 × 4 规约 lane 落在 64 lane 上，并在 `mcoplib/mcoplib/triton_quantize_k_cache_gluon.py:47-51` 用 `gl.inline_asm_elementwise("rcp_f32 $0, $1", ...)` 复现 `max_abs * rcp(448)` 的舍入路径。反量化端的 E4M3FN 软件解码在 `mcoplib/mcoplib/triton_dequantize_k_cache_gluon.py:7-18`。

调用方只通过 `kernel[grid]` 传入 `num_warps=1, num_stages=1`，不存在 Gluon 自动调参路径。`mcoplib/mcoplib/triton_dequantize_k_cache_gluon.py:43-52` 用 `gl.static_range(0, 2)` 两份 chunk 降低 FP32 活跃区间；`mcoplib/mcoplib/triton_dequantize_k_cache_gluon.py:53-63` 在 `DIM_ROPE > 0` 时把 64 维 RoPE 写到输出偏移 512。

## K 缓存量化/反量化入口与档位分派

公开入口只有两个：`dequantize_k_cache_paged_optimized` 与 `quantize_k_cache_separate_optimized`，常量均为 `DIM_NOPE=512`、`DIM_ROPE=64`、`GROUP_SIZE=128`、`NUM_GROUPS=4`、`NOPE_PART_BYTES=528`（`mcoplib/mcoplib/triton_dequantize_k_cache.py:33-37`，`mcoplib/mcoplib/triton_quantize_k_cache.py:39-44`）。

- 反量化入口 `mcoplib/mcoplib/triton_dequantize_k_cache.py:174-200` 接受 `[M, ..., 528|656]` 的 `float8_e4m3fn` 缓存、int32/int64 物理行号与可选 `row_mask`，输出 `[M, 1, 512+rope_dim]` BF16。
- 反量化分派（`mcoplib/mcoplib/triton_dequantize_k_cache.py:262-315`）：`row_mask` 存在且 `num_tokens >= 2048` 且设备名以 `METAX C500` 开头时走 Gluon masked 内核，`>= 8192` 切到 adaptive，`>= 16384` 且索引 int32 切到 prefetch；无 mask 且 `>= 8192` 时，`< 65536` 走 Gluon rows2，否则 `>= 12288` 走 Gluon 4-row 内核；C600-U 且 `num_tokens >= 32768` 走 `_dequantize_k_cache_c600u_rows2_kernel`，输出指针 256 字节对齐时升级到 pairtiles（block_m=4）；否则回退通用 `_dequantize_k_cache_paged_optimized_kernel`（C500 且 `>= 1024` 时 `EXACT_DECODE=True`）。
- 量化入口 `mcoplib/mcoplib/triton_quantize_k_cache.py:706-712` 接受 `[N, 512]`/`[N, 1, 512]` 与 `[N, 64]`/`[N, 1, 64]` BF16，返回 `[N, 1, 528]` uint8（512 FP8 字节 + 4 个 FP32 scale）与 `[N, 1, 128]` uint8（64 个 BF16 RoPE 字节）。`block_m` 只允许 `(1, 2, 4, 8, 16, 32, 64)`，`num_warps` 只允许 `(1, 2, 4)`（`mcoplib/mcoplib/triton_quantize_k_cache.py:713-716`）。
- 量化分派（`mcoplib/mcoplib/triton_quantize_k_cache.py:721-750`）：C600-U 在 `num_tokens <= 64` 时按 `>= 57` 选 four-group decode、`>= 32` 选 inline decode、否则 single-token raw；`1024 <= n < 2048` 与 `n >= 8192` 走 all-groups C600-U，`65 <= n < 2048` 走 group C600-U，`2048 <= n < 8192` 优先 C600-U；C500 侧 `n <= 64` 走 single-token，`4096 < n <= 32768` 走 all-groups block_m=2/num_warps=1，`n >= 8192` 走 all-groups，其余走 multi-token。`_launch_all_groups` 在 `num_tokens > 32768` 且 `block_m==4 and num_warps==1` 且设备 C500（`_single_token_num_warps == 1`）时切到 `_quantize_k_cache_gluon_kernel`（`mcoplib/mcoplib/triton_quantize_k_cache.py:557-594`）。

设备判定是字符串匹配而非 arch 查询：`_is_c500` 为 `name.upper().startswith("METAX C500")`（`mcoplib/mcoplib/triton_dequantize_k_cache.py:104-106`），`_is_c600u` 为 `name.upper() == "METAX C600-U"`（`mcoplib/mcoplib/triton_dequantize_k_cache.py:110-111`，`mcoplib/mcoplib/triton_quantize_k_cache.py:60-62`）；`_single_token_num_warps` 在 C500 返回 1、其他返回 4，并注明 C500 的 Triton warp 为 64 lane，单 warp 即可覆盖 128 值规约（`mcoplib/mcoplib/triton_quantize_k_cache.py:52-57`）。

## xcore1000/xcore1008 与 c600u 设备分派 API

`xcore1000` 分支提供三个 API：`get_xcore_arch(device_index)`、`is_supported_xcore(device_index)` 与 `workspace_base_kernels(precompute, n1_recurrent, n2_recurrent)`。前两者在 `mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:15-38`：只有 `triton.runtime.driver.active.get_current_target().backend == "maca"` 时才加载 `libmcruntime.so`，用 `mcExtDeviceGetAttribute` 读取属性 6（ISA major）与属性 7（ISA minor）拼出 `xcore{major:02d}{minor:02d}`；支持集合硬编码为 `("xcore1000", "xcore1008")`。`workspace_base_kernels` 在 `mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:117-171` 把预计算与递推内核绑定到单个 workspace 指针，按 `TOKENS == 6` 选择 n1 或 n2 内核，通过编译期偏移划分 `gate_decay`、`beta_values`、`q_inv_norm`、`k_inv_norm` 区段。内核本体 `mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:40-114` 提供 `glm53_flash_recurrent_kernel` 与 `glm53_flash_n2_recurrent_kernel`（BV=32、PRECOMPUTED=True、UNROLL=1）。

`triton_kda.py` 使用更轻量的编译期门：`mcoplib/mcoplib/triton_kda.py:80-86` 令 `_IS_XCORE1000_OR_1008 = (backend == "maca" and arch == 80)`，异常时 fail-closed 为 `False`。基于该门提供静态配置 API：`_chunk_gla_c500_config(T,H,K,V,BT)` 在 `(K,V,BT)!=(128,128,64)` 时返回 `None`，否则按 `H` 与 `T` 给出 `BK/BV/num_warps/num_stages`（`mcoplib/mcoplib/triton_kda.py:223-238`）；`_kda_gate_c500_config(T,H,S,BT)` 在 `(S,BT)==(128,64)` 时按 `H` 与 `T` 给出 `BS/num_warps/num_stages`（`mcoplib/mcoplib/triton_kda.py:429-444`）。未命中静态表时回退 `triton.autotune` 版本；门块大小在 C500 为 `(16, 32)`、其他平台为 `(32, 64)`（`mcoplib/mcoplib/triton_kda.py:322-327`）。

## triton.language 通用 API 与入口签名

`triton_kda.py` 的两个公开入口：

- `chunk_gla_fwd_o_gk(q, v, g, A, h, o, scale, cu_seqlens=None, chunk_size=64, chunk_indices=None, _use_c500_optimized=True)`：校验 `q/v/g` 为 4D `[B,T,H,D]`，varlen 且 `B != 1` 抛 `ValueError`，`chunk_indices` 由 `prepare_chunk_indices(cu_seqlens, BT)` 生成，grid 为 `(cdiv(V, BV), NT, B*H)`，命中 C500 静态表时直接调用未 autotune 的 `_chunk_gla_fwd_kernel_o`（`mcoplib/mcoplib/triton_kda.py:255-312`）。内核用 `tl.make_block_ptr` + `tl.dot` + `tl.exp2`，`@triton.jit(do_not_specialize=["T"])` 固定 T 不参与特化（`mcoplib/mcoplib/triton_kda.py:102-121`）。
- `kda_gate_chunk_cumsum(g, A_log, chunk_size, scale=None, dt_bias=None, cu_seqlens=None, output_dtype=torch.float, chunk_indices=None, lower_bound=None, _use_c500_optimized=True)`：要求 `g` 4D `[B,T,H,S]`、`chunk_size` 为 2 的幂，使用 `tl.cumsum(gate, axis=0)`；无下界时 `gate = -exp(a_log) * softplus(values)`，有下界时 `gate = lower_bound * sigmoid(exp(a_log) * values)`（`mcoplib/mcoplib/triton_kda.py:315-410`，`mcoplib/mcoplib/triton_kda.py:461-526`）。
- `triton_kda.__all__` 导出 `RCP_LN2`、`chunk_gla_fwd_kernel_o`、`chunk_gla_fwd_o_gk`、`kda_gate_chunk_cumsum_vector_kernel`、`kda_gate_chunk_cumsum`、`prepare_chunk_indices`（`mcoplib/mcoplib/triton_kda.py:529-536`）。

`triton_dsv4.py` 公开单一入口 `fused_indexer_q_rope_int8_quant(positions, index_q, cos_sin_cache, index_weights, softmax_scale, head_scale, num_warps)`（`mcoplib/mcoplib/triton_dsv4.py:149-218`）。它硬编码 `HALF_ROT_DIM=32`、`NOPE_DIM=64`，输入 `index_q` 形状 `[T,H,D]` 且断言 `H==64`、`D==128`、`cos_sin_cache.shape[-1]==64`；`T < 2048` 用 `grid=(cdiv(T,4),H)`、`BLOCK_T=4`，否则 `BLOCK_T=2`，两次都 `num_warps=1`。内核 `_fused_indexer_q_rope_int8_quant_ntoken_kernel` 用 `_round_half_away_from_zero` 与 `tl.floor/tl.ceil` 实现半远离零舍入，把权重输出为 `weight * q_scale * (softmax_scale * head_scale)`（`mcoplib/mcoplib/triton_dsv4.py:5-14`，`mcoplib/mcoplib/triton_dsv4.py:134-146`）。

McFlashInfer 的 Triton 包在 `McFlashInfer/flashinfer/triton/__init__.py:1-6` 只做模块再导出（`cascade`、`sm_constraint_gemm`，以及 `format_conversion` 的 `pack_ragged_tensor`/`pad_ragged_tensor_to_multiple_of`）；`McFlashInfer/flashinfer/triton/utils.py:12-28` 提供 `check_input`、`check_dim`、`check_shape`、`check_device` 四个断言辅助函数，不做调度。

## C600-U 专用 Gluon 内核与入口

`triton_dequantize_k_cache_c600u.py` 暴露两个 `@gluon.jit` 内核：`_dequantize_k_cache_c600u_rows2_kernel` 与 `_dequantize_k_cache_c600u_pairtiles_kernel`，布局均为 `BlockedLayout([1, 1, 8], [2, 2, 16], [1, 1, 1], [2, 1, 0])`（2 行 × 2 组 × 16 lane，分两个 chunk 消费 4 组），pairtiles 版本用 `gl.static_range(0, 2)` 顺序消费两对行，避免一次展开 4 行（`mcoplib/mcoplib/triton_dequantize_k_cache_c600u.py:15-47`，`mcoplib/mcoplib/triton_dequantize_k_cache_c600u.py:58-93`）。C600-U 反量化直接读取 `gl.float8e4nv` 指针并 `.to(gl.float32)`，与 C500 Gluon 的手工 E4M3 解码不同。

`triton_quantize_k_cache_c600u.py` 暴露五个 `@gluon.jit` 内核：`_quantize_k_cache_c600u_kernel`（多 token，grid `cdiv(num_tokens, 4)`）、`_quantize_k_cache_group_c600u_kernel`（按 group 2D grid，支持 `RAW_OUTPUT` 重解释指针）、`_quantize_k_cache_decode_inline_c600u_kernel`（grid `(num_tokens, 3)`，block 0/1 处理两个 group，block 2 处理 RoPE）、`_quantize_k_cache_decode_four_group_c600u_kernel`（grid `(num_tokens, 2)`）以及上述；共用的 scale 倒数通过 `gl.full(..., 0x3B124925, gl.int32).to(gl.float32, bitcast=True)` 复现本设备保留的 `mul_f32` 路径（`mcoplib/mcoplib/triton_quantize_k_cache_c600u.py:8-62`，`mcoplib/mcoplib/triton_quantize_k_cache_c600u.py:64-115`，`mcoplib/mcoplib/triton_quantize_k_cache_c600u.py:118-156`）。decode 路径的注释明确写出两点：零组保留 `scale=0`（与多 token 路径不同），以及用 `gl.fdiv(..., ieee_rounding=True)` 做正确舍入除法；随后用符号位恢复逻辑修复 `FMA(+0)` 抹掉的负零（`mcoplib/mcoplib/triton_quantize_k_cache_c600u.py:135-148`）。

## triton_utils 依赖探测与占位 API

`mcoplib/mcoplib/triton_utils/__init__.py:4-14` 只导出 `HAS_TRITON`、`triton`、`tl`。`mcoplib/mcoplib/triton_utils/importing.py:8-56` 先以 `find_spec("triton")` 或 `find_spec("pytorch-triton-xpu")` 判定安装，再要求 `triton.backends` 中恰好有 1 个 active driver；分布式环境 `CUDA_VISIBLE_DEVICES` 为空串时允许 0 driver 暂存。探测失败时 `triton` 替换为 `TritonPlaceholder`（保留 `__version__="3.3.0"` 与 `jit/autotune/heuristics/Config` 的恒等装饰器），`tl` 替换为 `TritonLanguagePlaceholder`（仅暴露 `constexpr`、`dtype`、`int64`、`int32`）（`mcoplib/mcoplib/triton_utils/importing.py:63-91`）。产品模块因此统一 `from .triton_utils import HAS_TRITON, tl, triton` 并在入口检查 `HAS_TRITON`（如 `mcoplib/mcoplib/triton_dequantize_k_cache.py:201-202`）。

## 入口签名速查

| 符号 | 位置 | 关键约束 |
|------|------|----------|
| `dequantize_k_cache_paged_optimized` | `mcoplib/mcoplib/triton_dequantize_k_cache.py:174-200` | 行宽 528/656 字节；索引 int32/int64 连续 1D；`out` 必须独立存储 |
| `quantize_k_cache_separate_optimized` | `mcoplib/mcoplib/triton_quantize_k_cache.py:699-751` | `tile_size==128`；`block_m` 取值受限；`num_warps in (1,2,4)` |
| `chunk_gla_fwd_o_gk` | `mcoplib/mcoplib/triton_kda.py:255-312` | 4D `[B,T,H,D]`；varlen 需 `B==1` |
| `kda_gate_chunk_cumsum` | `mcoplib/mcoplib/triton_kda.py:461-526` | `chunk_size` 必须为 2 的幂 |
| `fused_indexer_q_rope_int8_quant` | `mcoplib/mcoplib/triton_dsv4.py:149-218` | `H==64`、`D==128`、cos/sin 末维 64 |
| `get_xcore_arch` / `is_supported_xcore` | `mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:15-38` | 仅 xcore1000/xcore1008 为真；查询失败返回 `None` |

## 反例与缺口

- 不要用 `triton.__version__` 代替 ISA 探测：K 缓存用设备名前缀，KDA/GLA 用 `arch == 80`，xcore1000 用 `mcExtDeviceGetAttribute`，三套判定并不等价。
- 不要把 C600-U decode 的 scale 语义套到多 token 路径：`mcoplib/mcoplib/triton_quantize_k_cache_c600u.py:135-138` 明确写出 decode 保留 `scale=0`，多 token 路径用 `where(maximum > 0)`。
- 缺口见 frontmatter `gaps`：未覆盖 c550 独立实测与全部 Triton 模块的公开符号。
