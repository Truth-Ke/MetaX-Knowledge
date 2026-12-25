---
type: Optimization
title: 'MACA 上的 TileLang 与 Triton/Gluon DSL：mcoplib 的 PASS_CONFIGS、AP 分档、Split-KV 调度与 K Cache 量化'
description: 'mcoplib@39511c53 的 TileLang/Triton/Gluon 算子深挖：mcExtDeviceGetAttribute ISA 查询（attrs 6/7→xcore1000/xcore1008，失败即关闭）；TileLang PASS_CONFIGS（TL_DISABLE_WARP_SPECIALIZED、TL_DISABLE_TMA_LOWER、TL_PTXAS_REGISTER_USAGE_LEVEL=10、TL_DISABLE_VECTORIZE_256）；MHC post/pre 的 28 vs 32 AP 分档与令牌阈值；fp8_paged_mqa_logits 的 8448 字节页布局（B=64,D=128,H=64）；sparse attention 的 72KiB stage2/128KiB smem 门控与 split 33/22/6/2/11 调度表；GLM FP8 K cache 量化/反量化的 C500/C600U 名称门控、Gluon 64-lane 布局、0x3B124925=1/448 倒数与 24576-32768 magic 舍入；block-score attention 的单一 autotune 配置与 gumbel 噪声偏移；status draft，无上机实测。'
tags:
- task.implementation
- task.optimization
- task.validation
- topic.attention
- topic.quantization
- topic.performance
- topic.tooling
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mcoplib-isa-sigmoid
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py#L15-L37
  locator: mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py
  role: implementation
- key: mcoplib-isa-chunk
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_chunk_delta_h.py#L38-L60
  locator: mcoplib/triton_sglang_chunk_delta_h.py
  role: implementation
- key: mcoplib-isa-conv
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_causal_conv1d_fwd.py#L11-L20
  locator: mcoplib/triton_causal_conv1d_fwd.py
  role: implementation
- key: mcoplib-mhc-post
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_mhc_post.py#L11-L202
  locator: mcoplib/tilelang_mhc_post.py
  role: implementation
- key: mcoplib-mhc-pre
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_mhc_pre.py#L15-L457
  locator: mcoplib/tilelang_mhc_pre.py
  role: implementation
- key: mcoplib-fp8-logits
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_fp8_paged_mqa_logits_kernel.py#L36-L223
  locator: mcoplib/tilelang_fp8_paged_mqa_logits_kernel.py
  role: implementation
- key: mcoplib-sparse-pass
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_sparse_attention.py#L41-L49
  locator: mcoplib/tilelang_sparse_attention.py
  role: constraint
- key: mcoplib-sparse-sched
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/tilelang_sparse_attention.py#L1497-L1652
  locator: mcoplib/tilelang_sparse_attention.py
  role: implementation
- key: mcoplib-quant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quantize_k_cache.py#L39-L752
  locator: mcoplib/triton_quantize_k_cache.py
  role: implementation
- key: mcoplib-quant-c600u
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quantize_k_cache_c600u.py#L7-L150
  locator: mcoplib/triton_quantize_k_cache_c600u.py
  role: implementation
- key: mcoplib-quant-gluon
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_quantize_k_cache_gluon.py#L7-L70
  locator: mcoplib/triton_quantize_k_cache_gluon.py
  role: implementation
- key: mcoplib-dequant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dequantize_k_cache.py#L33-L335
  locator: mcoplib/triton_dequantize_k_cache.py
  role: implementation
- key: mcoplib-dequant-c600u
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dequantize_k_cache_c600u.py#L7-L48
  locator: mcoplib/triton_dequantize_k_cache_c600u.py
  role: implementation
- key: mcoplib-dequant-gluon
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dequantize_k_cache_gluon.py#L7-L90
  locator: mcoplib/triton_dequantize_k_cache_gluon.py
  role: implementation
- key: mcoplib-block-score
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_flash_attn_fwd_with_block_score.py#L204-L752
  locator: mcoplib/triton_flash_attn_fwd_with_block_score.py
  role: implementation
aliases:
- mcoplib TileLang PASS_CONFIGS
- TL_PTXAS_REGISTER_USAGE_LEVEL MACA
- mcExtDeviceGetAttribute xcore
- tilelang_mhc_post AP 分档
- tilelang_sparse_attention splitkv
- triton_quantize_k_cache c600u
- Gluon k cache 量化
- fp8_paged_mqa_logits 8448
- block score attention gumbel
- mcoplib Triton MACA
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: isa-device-attr
  kind: code
  section: 运行时 ISA 门控与设备属性查询
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-isa-sigmoid
  - mcoplib-isa-chunk
  - mcoplib-isa-conv
  locator: mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:15-37
  note: 'get_xcore_arch 仅在 Triton 当前 target backend=="maca" 时继续；从 os.environ.get("MACA_PATH","/opt/maca") 拼 lib/libmcruntime.so，经 ctypes 调 mcExtDeviceGetAttribute(attr, device_index)，attr=6 取 IsaMajorVersion、attr=7 取 IsaMinorVersion，格式化为 f"xcore{major:02d}{minor:02d}"；任何 OSError/AttributeError/RuntimeError 返回 None（fail closed）；is_supported_xcore 仅接受 ("xcore1000","xcore1008")；mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:38-60 同构；mcoplib/mcoplib/triton_causal_conv1d_fwd.py:11-20 用 backend=="maca" 且 arch==80 判代际；其余文件（quantize/dequantize K cache）按设备名 METAX C500 / METAX C600-U 门控。'
- id: tilelang-pass-config
  kind: code
  section: TileLang PASS_CONFIGS 与 AP 分档
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-mhc-post
  - mcoplib-mhc-pre
  - mcoplib-sparse-pass
  - mcoplib-fp8-logits
  locator: mcoplib/mcoplib/tilelang_mhc_post.py:11-18
  note: '三个 TileLang 文件共同关闭 warp specialization 与 TMA lower：TL_DISABLE_WARP_SPECIALIZED=True、TL_DISABLE_TMA_LOWER=True；mhc_post PASS_CONFIGS 另设 TL_PTXAS_REGISTER_USAGE_LEVEL=10；mhc_pre PASS_CONFIGS 设 TL_DISABLE_VECTORIZE_256=True（不含 DISABLE_TMA_LOWER）；fp8_paged_mqa_logits 与 sparse_attention 按 tilelang 版本择一设置 TL_DISABLE_FAST_MATH=True 或 TL_ENABLE_FAST_MATH=False（v0.1.7.post1 后前者弃用），两种 fp8_paged_mqa_logits 还加 TL_DISABLE_SAFE_MEMORY_ACCESS=True；sparse_attention/fp8_logits 导入运行时后端布尔量与 fp8 变体判断，本卡只沿 MACA 路径读。'
- id: mhc-ap-tiers
  kind: code
  section: TileLang MHC、FP8 Paged MQA Logits 与 Block-Score Attention
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-mhc-post
  - mcoplib-mhc-pre
  - mcoplib-fp8-logits
  - mcoplib-block-score
  locator: mcoplib/mcoplib/tilelang_mhc_post.py:17-202
  note: 'C600U_AP_COUNT=28、C600UL_AP_COUNT=32；_get_device_ap_count 读 torch.cuda.get_device_properties(...).multi_processor_count 并 lru_cache；_select_mhc_post_config: ap_count!=32 用 C600U 表（hidden 4096: <=13→(128,128), <=28→(256,512), <=52→(128,256), else (64,512)；hidden 7168: <=3→(128,128), <=31→(128,256), else (256,1792)；其他 hidden <=56→(128,512) else (64,512)），ap_count==32 用 C600UL 表（7168→(256,1792)，其他 (64,512)）；_use_mhc_post_baseline 仅在 ap==32 且 num_tokens<128(hidden=4096)/64(其他) 时用每 token 一个 block 的 baseline；mhc_pre use_cuda_specialization 要求 _default_op.mhc_pre_big_fuse_out 存在、hidden∈(4096,7168)、mhc_mult=4、n_splits∈(16,64)、eps=1e-6、post_mult=2.0、sinkhorn_repeat=20，否则走 TileLang（hidden_block_size=512、sinkhorn_unroll_factor=19、mix_lanes_per_value=4 if n_splits==64 else 2、residual_use_shared=not(32<=num_tokens<=280)）。另：fp8_paged_mqa_logits_kernel: 断言 D==128、H%4==0、D%4==0；BLOCK_BYTES=B*(D+4)=8448（B=64）、SCALE_OFFSET=B*D=8192；每页 kvcache_u8[page,0:8192] view (64,128) FP8 与 [page,8192:8448] view (64,) FP32 尺度；T.gemm(k_smem, q_smem, logits, transpose_B=True, clear_accum=clean_logits)，relu*weight (logits= max(logits,0)*weight)，reduce_sum dim=1 后乘 k_scale；wrapper 断言 head_dim==128、block_size==64、clean_logits==False、q 形状 (B,1,H,128)、k_cache (C,block,1,head_dim+4)；NUM_CU=256、split_kv=max(1,min(max_seq_len//block_size, 256//batch_size))；block-score attention 单一 autotune 配置 BLOCK_SIZE_Q=64, BLOCK_SIZE_K=32, num_warps=2, num_stages=3（注释：BSQ32 慢一倍）；kernel 提供 use_gumbel_topk 分支，local_seed=(pid_h|(pid_b<<7)|(gumbel_seed<<19))、noise_offset=(off_q<<13)|(i//block_size)、noise=clamp(tl.rand,1e-9,1-1e-9)、score+=-log(-log(noise))*1.4426950409；但 wrapper 固定传 use_gumbel_topk=False；docstring 提到的 flash_prefill_with_gqa_share_sparse 在本 752 行文件内不存在（只有 flash_prefill_with_topk_index）。'
- id: sparse-splitkv-schedule
  kind: code
  section: TileLang Sparse Attention 分档与 Split-KV 调度
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-sparse-sched
  locator: mcoplib/mcoplib/tilelang_sparse_attention.py:1497-1652
  note: '_SPLITKV_STAGE2_SHARED_MEMORY_BYTES=72*1024、_SPLITKV_DECODE_MAX_QUERY_TOKENS=128；_select_splitkv_num_stages 按 shared_memory_per_block>=72KiB 选 2 否则 1，查询失败保守取 0→1；_supports_tuned_splitkv_schedule 要求 warp_size==64、max_threads_per_block>=256、shared_memory_per_block>=128KiB（不看产品名）；_select_splitkv_schedule 默认 split=11(decode)/2(prefill)、combine_heads=min(16,heads)，仅当 heads∈(4,8,16,32,64)、dim==512、tail==0、topk==2112 且 tuned 支持时覆盖：heads<=16→stages=1 且 decode split=33(qlen==1)/22、combine_heads=1；heads==32/64 且 decode qlen==1→split=22(heads=32)/11、combine_heads=1；qlen>=16→split=6 若 qlen<=63(heads32)/32(heads64) 否则 2；prefill 保持 split=2（为限制大 S 临时缓冲）。'
- id: kcache-quant-dequant-dispatch
  kind: code
  section: Triton K Cache 量化与反量化分派
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-quant
  - mcoplib-quant-c600u
  - mcoplib-quant-gluon
  - mcoplib-dequant
  - mcoplib-dequant-c600u
  - mcoplib-dequant-gluon
  locator: mcoplib/mcoplib/triton_quantize_k_cache.py:39-752
  note: '布局常量 DIM_NOPE=512、DIM_ROPE=64、GROUP_SIZE=128、NUM_NOPE_GROUPS=4、NOPE_PART_BYTES=512+4*4=528、ROPE_PART_BYTES=64*2=128；_single_token_num_warps: 设备名以 "METAX C500" 开头→1 否则 4（注释 C500 每 Triton warp 64 lane）；_is_c600u 要求设备名恰为 "METAX C600-U"；量化 dispatch：C600U 下 <=64 走 decode_four_group(57-64)/decode_inline(32-56)/single_token_c600u_raw(<32)，65..2047 走 group_c600u（1024..2047 先走 all_groups_c600u），2048..8191 与 >=8192 走 all_groups_c600u；非 C600U 下 <=64 走 single_token，C500 且 4096<n<=32768 走 all_groups(block_m=2,warps=1)，>=8192 走 all_groups，其余 multi_token；all_groups 在 num_tokens>32768 且 block_m=4/warps=1 且 64-lane 时选 Gluon，否则通用 kernel，MAGIC_FP8=24576<=n<=32768、BOUNDED_FP8=64-lane；反量化 dispatch：C500 且 masked 且 n>=2048→Gluon masked（>=8192 adaptive，>=16384+int32 prefetch）；C500 无 mask 且 n>=8192→rows(block4)/gluon rows2(n<65536,block2)/gluon(n>=12288)；C600U 无 mask 且 n>=32768→c600u rows2，out.data_ptr()%256==0 时 pairtiles(block4)；通用 kernel EXACT_DECODE=1024<=n、无 mask、C500。'
- id: tricks-and-pitfalls
  kind: code
  section: 技巧与陷阱（Trick 五问）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-mhc-post
  - mcoplib-sparse-sched
  - mcoplib-quant-c600u
  - mcoplib-dequant-gluon
  locator: mcoplib/mcoplib/triton_quantize_k_cache_c600u.py:33-41
  note: 'AP 分档按 !=32 判 C600U 而非精确 ==28；72KiB/128KiB 两个 smem 阈值决定 stages 与 tuned split；0x3B124925 位模式为 1/448，C600U Gluon 用最大绝对值乘该倒数以匹配保留的 TL lowering；Gluon 用 64-lane 显式 BlockedLayout（[1,1,16],[4,4,4] 等）与 gl.inline_asm_elementwise("rcp_f32 $0, $1")；e4m3→fp32 用整数位拼装+FMA 精确处理 subnormal 与 NaN 0x7f。'
gaps:
- 未在 C500/C550/C600-U 上运行 TileLang/Triton/Gluon 各 kernel，未测 AP 分档拐点（mhc_post 的 token 阈值）与 split 调度表是否来自实测；仅能引用源码注释与表值。
- 设备属性 `torch.cuda.get_device_properties().multi_processor_count` 在 C600-U 上报告 28 或 32 直接决定是否走 C600UL 表；与 [c600u-software-evidence](../../../metax/hardware/guides/c600u-software-evidence.md) 的 28/32 AP 争议一致，需上机确认。
---
# MACA 上的 TileLang 与 Triton/Gluon DSL：mcoplib 的 PASS_CONFIGS、AP 分档、Split-KV 调度与 K Cache 量化

## 核心结论与范围

本卡覆盖 `mcoplib@39511c53` 中不依赖 mctlass/TileLang 高阶模板、以 TileLang 或 Triton（含 Triton Gluon 实验方言）实现的 MACA 算子：ISA 探测、MHC post/pre、FP8 paged MQA logits、稀疏注意力、GLM FP8 MLA K cache 量化/反量化、block-score attention。相关卡见 [maca-contraction-gemm-moe-sparse-pipelines](maca-contraction-gemm-moe-sparse-pipelines.md)、[mcoplib-fused-moe-quant-gemm-and-mhc-kernels](mcoplib-fused-moe-quant-gemm-and-mhc-kernels.md)、[cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。

- **ISA 查询走 MACA 运行时库**：`get_xcore_arch` 从 `MACA_PATH`（默认 `/opt/maca`）加载 `lib/libmcruntime.so`，用 ctypes 调 `mcExtDeviceGetAttribute` 的 attr 6/7（major/minor），失败即返回 `None`；受支持集合只有 `("xcore1000","xcore1008")`。
- **TileLang 统一关闭 warp specialization 与 TMA lowering**：`TL_DISABLE_WARP_SPECIALIZED: True`、`TL_DISABLE_TMA_LOWER: True` 出现在 MHC post/pre、sparse attention、fp8 paged MQA logits 的 `PASS_CONFIGS`；MHC post 与 pre 另设 `TL_PTXAS_REGISTER_USAGE_LEVEL: 10`。
- **AP 分档是显式的 28 vs 32**：`C600U_AP_COUNT=28`、`C600UL_AP_COUNT=32`；`_select_mhc_post_config` 与 `_use_mhc_post_baseline` 以 `ap_count != 32` 选 C600U 表，仅 `==32` 选 C600UL 表。AP 数来自 `multi_processor_count`。
- **K cache 的量化/反量化用设备名门控**：`METAX C500` 前缀与 `METAX C600-U` 精确名分别触发 C500/C600U 的 Triton 或 Gluon kernel；`_single_token_num_warps` 在 C500 上返回 1（64-lane warp）。
- **Gluon 是显式 64-lane 所有权**：`triton_quantize_k_cache_gluon.py`/`_c600u.py` 与反量化 Gluon 文件都用 `gl.BlockedLayout` 把 4 行 × 4 组 × 4 归约 lane = 64 物理 lane 写死，反映 MACA 的 wave-64。

## 运行时 ISA 门控与设备属性查询

### `get_xcore_arch` 与 `is_supported_xcore`

`mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:15-37`：

```python
@lru_cache(maxsize=None)
def get_xcore_arch(device_index: int):
    try:
        if triton.runtime.driver.active.get_current_target().backend != "maca":
            return None
        library = ctypes.CDLL(os.path.join(
            os.environ.get("MACA_PATH", "/opt/maca"), "lib", "libmcruntime.so"))
        query = library.mcExtDeviceGetAttribute
        query.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_int]
        query.restype = ctypes.c_int
        # mcExtDeviceAttributeIsaMajorVersion / IsaMinorVersion, MACA runtime API.
        major, minor = ctypes.c_int(), ctypes.c_int()
        if query(ctypes.byref(major), 6, device_index) != 0:
            return None
        if query(ctypes.byref(minor), 7, device_index) != 0:
            return None
        return f"xcore{major.value:02d}{minor.value:02d}"
    except (OSError, AttributeError, RuntimeError):
        return None

def is_supported_xcore(device_index: int) -> bool:
    return get_xcore_arch(device_index) in ("xcore1000", "xcore1008")
```

- **属性号**：`6` 是 `IsaMajorVersion`，`7` 是 `IsaMinorVersion`；`major=10, minor=0` 格式化为 `"xcore1000"`（`f"{major:02d}{minor:02d}"`）。注意 `xcore1500` 会格式化为 `xcore1500`（major=15），不在支持集合内。
- **失败即关闭**：非 MACA backend、`CDLL` 失败、符号缺失、属性查询返回非 0 都返回 `None`；`is_supported_xcore` 只对 `xcore1000`/`xcore1008` 为真，因此 xcore1500 或未知设备回退到父模块的通用 kernel，而不是误用 xcore1000 专用 kernel。
- **同类实现**：`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:38-60` 是同一套 `libmcruntime.so` + `mcExtDeviceGetAttribute` 查询（同 attrs 6/7，支持集合一致）；`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:11-20` 走另一条路：`triton.runtime.driver.active.get_current_target().backend == "maca"` 且 `arch == 80`（target arch 字段而非运行时属性）。
- **设备名门控的算子**：`mcoplib/mcoplib/triton_quantize_k_cache.py:52-62` 的 `_single_token_num_warps`/`_is_c600u` 与 `mcoplib/mcoplib/triton_dequantize_k_cache.py:104-111` 的 `_is_c500`/`_is_c600u` 都不查 ISA，而查 `torch.cuda.get_device_properties(...).name`（大写）：`startswith("METAX C500")` 与 `== "METAX C600-U"`。因此它们在设备改名或别名 SKU 下会静默落到通用路径。
- **ISA 分派是运行时决策，不是编译期宏**：`mcExtDeviceGetAttribute` 经 ctypes 在 Python 首次调用时懒加载，结果用 `lru_cache` 缓存；这避免了给每个 ISA 编译不同扩展，但每次进程启动多一次 CDLL/属性查询（可忽略）。

### 其它运行时探测

- `mcoplib/mcoplib/tilelang_sparse_attention.py:1501-1534` 用 `torch.cuda.get_device_properties()` 的 `shared_memory_per_block`、`warp_size`、`max_threads_per_block` 作调度门控，而**不看产品名**（注释明确“Match the measured warp layout and block resources, not product names”），并用 `lru_cache` 缓存 `_supports_tuned_splitkv_schedule(device)`。
- `mcoplib/mcoplib/tilelang_mhc_post.py:112-128` 用 `multi_processor_count` 缓存 AP 数（`lru_cache`）。AP 数在 C600-U 上存在 28 与 32 两种报告（见 [c600u-software-evidence](../../../metax/hardware/guides/c600u-software-evidence.md)），直接决定走 `C600U_AP_COUNT` 还是 `C600UL_AP_COUNT` 表，属于**运行时数据依赖**而非静态产品判定。

## TileLang PASS_CONFIGS 与 AP 分档

### PASS_CONFIGS 对照

| 文件 | `TL_DISABLE_WARP_SPECIALIZED` | `TL_DISABLE_TMA_LOWER` | `TL_PTXAS_REGISTER_USAGE_LEVEL` | 其它 |
|---|---|---|---|---|
| `mcoplib/mcoplib/tilelang_mhc_post.py:11-15` | `True` | `True` | `10` | — |
| `mcoplib/mcoplib/tilelang_mhc_pre.py:15-19` | `True` | 未设 | `10` | `TL_DISABLE_VECTORIZE_256: True` |
| `mcoplib/mcoplib/tilelang_fp8_paged_mqa_logits_kernel.py:36-44,119-124` | `True` | `True` | 未设 | 版本相关 fast-math 开关；`TL_DISABLE_SAFE_MEMORY_ACCESS: True`（仅 kernel 内层 jit） |
| `mcoplib/mcoplib/tilelang_sparse_attention.py:41-49` | `True` | `True` | 未设 | 版本相关 fast-math 开关 |

- **关闭 warp specialization 与 TMA lower 的原因（源码未给解释，只给事实）**：TileLang 的 warp-specialized 流水与 TMA 降级面向支持对应硬件特性的目标；MACA 上这些 pass 被显式跳过，改用普通 `T.Pipelined(num_stages=...)` 与显式 shared/fragment 分配。`TL_PTXAS_REGISTER_USAGE_LEVEL: 10` 是寄存器分配力度参数（TileLang 透传给后端编译器），MHC post/pre 设 10（最高档），其它 TileLang 文件未设。
- **fast-math 开关的版本兼容**：`mcoplib/mcoplib/tilelang_sparse_attention.py:45-49` 与 `mcoplib/mcoplib/tilelang_fp8_paged_mqa_logits_kernel.py:40-44` 先看 `hasattr(PassConfigKey, "TL_DISABLE_FAST_MATH")`，有则设 `True`，否则看 `TL_ENABLE_FAST_MATH` 设 `False`（注释：`TL_DISABLE_FAST_MATH has deprecated in v0.1.7.post1 tilelang`）。即语义都是“关闭 fast math”，兼容新旧 pass 键名。
- **`_legalize_result_idx` 补丁**：两个 TileLang 文件在 import 时给 `BaseKernelAdapter._legalize_result_idx` 打补丁，把 `result_idx` 列表复制一份再交给原函数（`mcoplib/mcoplib/tilelang_fp8_paged_mqa_logits_kernel.py:14-34`、`mcoplib/mcoplib/tilelang_sparse_attention.py:19-39`），避免 `@tilelang.jit` 工厂编译多个参数个数不同的 prim_func 时第二个编译看到已转换的下标而 `IndexError`。这是 TileLang 库侧 bug 的进程内 workaround，不是 MACA 硬件约束。

### MHC post 的 AP 分档与 token 阈值

`mcoplib/mcoplib/tilelang_mhc_post.py:17-18,130-169`：

```
C600U_AP_COUNT  = 28
C600UL_AP_COUNT = 32

_select_mhc_post_config(hidden, num_tokens, ap_count):
  if ap_count != 32:                       # C600U 表
    if hidden == 4096:
      num_tokens <= 13 -> (threads=128, h_blk=128)
      <= 28            -> (256, 512)
      <= 52            -> (128, 256)
      else             -> (64, 512)
    if hidden == 7168:
      <= 3  -> (128, 128)
      <= 31 -> (128, 256)
      else  -> (256, 1792)
    # 未调 hidden 沿用 C600U 原策略
    <= 56 -> (128, 512) ; else (64, 512)
  else:                                    # C600UL 表
    hidden == 7168 -> (256, 1792)
    else           -> (64, 512)

_use_mhc_post_baseline(ap_count, hidden, num_tokens):
  if ap_count != 32: return False
  token_limit = 128 if hidden == 4096 else 64
  return num_tokens < token_limit
```

- **两个 kernel**：`mhc_post_tilelang_baseline`（`mcoplib/mcoplib/tilelang_mhc_post.py:21-64`，grid `n`，每 token 一个 block，`for i0_h in T.Pipelined(ceildiv(h, h_blk), num_stages=2)`，`h_blk=gcd(hidden, 1024)`，`n_thr=128`）与 `mhc_post_tilelang_split_hidden`（`:67-110`，grid `(n, ceildiv(h, h_blk))`，沿 hidden 切 block 提高 grid 并行，默认 `h_blk=512`）。两者都做 `x[i_hco, i1_h] = c[i_hco]*d[i1_h] + Σ_{i_hci} a[i_hci,i_hco]*b[i_hci,i1_h]`（`a` 为 `[hc,hc]` fp32、`b/d/x` 为 bf16）。
- **C600UL 下小 token 走 baseline**：`_use_mhc_post_baseline` 仅当 `ap_count == 32` 时生效；hidden=4096 且 `num_tokens < 128`、或其它 hidden 且 `< 64` 时，用每 token 一个 block 的 baseline（注释：“Use one block/token below the measured C600UL crossover”）。这意味着 32 AP 设备的 split_hidden kernel 在小 batch 时 grid 并行度不足，退回单 block/token 反而更快（这是源码注释所称的 measured crossover，本卡未复测）。
- **C600U 下永不走 baseline**：`ap_count != 32`（包括 28 AP 的 C600U 以及非 28/32 的设备）直接返回 False，全部走 split_hidden，并使用上表 `C600U` 表的 `(threads, h_blk)`。注意 `ap_count` 不是 28 也不是 32 的设备（如 C500 的 AP 数）也会落入 `!=32` 分支、使用 C600U 表——代码没有单独为 C500 定义表，属于“非 C600UL 即 C600U 策略”的二分。
- **`_select_mhc_post_config` 返回的是 `(threads, h_blk)`**；`mhc_post_split_hidden` 的参数顺序为 `(a, b, c, d, x, hc, hidden, n_thr, h_blk)`（`:68-70`），调用处 `mcoplib/mcoplib/tilelang_mhc_post.py:191-201` 传 `(comb_res_mix, residual, post_layer_mix.squeeze(-1), x, out, hc, hidden, threads, h_blk)`。

### MHC pre 的 CUDA 特化 gate 与 TileLang fallback

`mcoplib/mcoplib/tilelang_mhc_pre.py:22-40,402-457`：

- `mhc_pre_tilelang_optimized(hidden_size, rms_eps, mhc_pre_eps, mhc_sinkhorn_eps, mhc_post_mult_value, sinkhorn_repeat, n_splits=1, mhc_mult=4, hidden_block_size=512, num_stages=1, sinkhorn_unroll_factor=19, rms_lanes=8, mix_lanes_per_value=2, residual_use_shared=True, use_norm=False, norm_eps=1e-6)`；`@tilelang.jit(pass_configs=PASS_CONFIGS)`；`mhc_mult3 = mhc_mult*(2+mhc_mult)`（`:42`）；`hidden_block = math.gcd(hidden_block_size, hidden_size)`（`:43`）；`mhc_pre_big_fuse_kernel` 以 `T.Kernel(num_tokens, threads=128)` 启动（`:57`），`rms_shared = T.alloc_shared(8, fp32)`（`:58`）、`mix_shared = T.alloc_shared(mhc_mult3 * mix_lanes_per_value, fp32)`（`:59-60`）。
- **特化优先**：`use_cuda_specialization`（`:402-414`）要求 `_default_op is not None` 且 `hasattr(_default_op, "mhc_pre_big_fuse_out")`、`norm_weight is None`、`hidden_size in (4096, 7168)`、`mhc_mult == 4`、`n_splits in (16, 64)`、`rms_eps == 1e-6`、`mhc_pre_eps == 1e-6`、`mhc_sinkhorn_eps == 1e-6`、`mhc_post_mult_value == 2.0`、`sinkhorn_repeat == 20`；全部满足才调 `_default_op.mhc_pre_big_fuse_out(...)`（`:415-431`），否则走 TileLang kernel（`:432-457`）。即 TileLang 是**回退实现**，与默认 CUDA 扩展二选一，不是叠加。
- **TileLang 启动参数**（`:441-456`）：`n_splits=n_splits`、`mhc_mult=mhc_mult`、`hidden_block_size=512`、`num_stages=1`、`sinkhorn_unroll_factor=19`、`mix_lanes_per_value = 4 if n_splits == 64 else 2`、`residual_use_shared = not (32 <= num_tokens <= 280)`、`use_norm=use_norm`、`norm_eps=1e-6 if norm_eps is None else float(norm_eps)`。`residual_use_shared` 在中等 token 区间（32..280）关闭，其余开：中等 batch 下把 residual 放 shared 可能压缩 occupancy/容量，源码未给方程。

## TileLang MHC、FP8 Paged MQA Logits 与 Block-Score Attention

### `tilelang_fp8_paged_mqa_logits_kernel.py`

**页布局**（`:107-117`）：

```
B = block_size (断言 64)
D = head_dim (=128)
H = num_heads (=64)
BLOCK_BYTES  = B * (D + 4) = 64 * 132 = 8448
SCALE_OFFSET = B * D       = 8192
```

- 每页 `kvcache_u8[page]` 是 8448 个 uint8：前 8192 字节是 64×128 的 FP8 数据（`T.view(..., (B, D), FP8)`），后 256 字节是 64 个 FP32 尺度（`T.view((B,), FP32)`）。尺度紧跟数据，页大小 8448 不是 2 的幂；`kvcache_u8: T.Tensor[(C, BLOCK_BYTES), UINT8]`。
- 磁盘/显存中 `kvcache_fp8` 的外形断言为 `(C, block_size, 1, head_dim + 4)`（`:203`），即每页每 token 132 字节（128 FP8 + 4 字节 FP32 scale）；wrapper 直接 `view(-1, block_size * (head_dim + 4))`（`:221`）。
- **kernel 结构**（`:125-183`）：grid `T.Kernel(N * SK)`，`bx = bxs % N`、`pid_split = bxs // N`；`seq_len = seq_lens[bx]`、`np_total = ceildiv(seq_len, B)`、`stride = ceildiv(np_total, SK)`、`i_start = pid_split*stride`、`n_iters = max(0, min(stride, np_total - i_start))`；Q 以 `(H, D)` FP8 放 shared `q_smem`，`weight[bx,:]` 放 `q_s_frag`；循环 `for j in T.Pipelined(n_iters, num_stages=2)`，逐页 `T.copy` 数据与 scale，`T.gemm(k_smem, q_smem, logits, transpose_A=False, transpose_B=True, clear_accum=clear_accum)`，然后 `logits[j2,h] = max(logits[j2,h], 0.0) * q_s_frag[h]`，`reduce_sum(logits, dim=1)` 后乘 `k_s_frag[j2]`，写到 `o[bx, i*B]`。
- **wrapper 约束**（`:187-222`）：`assert head_dim == 128`、`assert block_size == 64`、`q_fp8.shape == (batch, 1, num_heads, head_dim)`、`kvcache_fp8.shape[1:] == (block_size, 1, head_dim + 4)`、`weight.shape == (batch, num_heads)`、`seq_lens.shape == (batch,)`、`page_table.shape[0] == batch`；`assert clean_logits == False`（调用方必须让 kernel 在累加前清 `logits`，因为 `clear_accum=clean_logits`）；输出 `logits` 形状 `(batch_size, max_seq_len)` fp32，初始化为空未清零（`new_empty`），由 kernel 逐块写满有效区间。
- **split_kv 推导**（`:211-212`）：`NUM_CU = 256`（硬编码，非设备查询）；`split_kv = max(1, min(max_seq_len // block_size, NUM_CU // batch_size))`。batch 大时 `NUM_CU // batch_size` 变小，split 降低；batch 1 且长序列时 split 上限为 `NUM_CU`。注意这是“按 256 CU 目标”的静态启发式，若设备 CU 不是 256 或 C600-U 的 28/32 AP 语义不同，需要重新评估（`NUM_CU=256` 与 `multi_processor_count` 无关）。
- **`_pick_inner_iter`**（`:75-89`）：`max_it = int(seq * ni / (cu * block_per_cu))`，从 `ni` 起不断折半找最大满足 `it <= max_it` 且 `ni % it == 0` 的 `inner_iter`（不在上面的 MQA logits kernel 内，属同文件其它 sparse attention 辅助函数；`lru_cache(maxsize=8)`）。

### Block-score attention（`triton_flash_attn_fwd_with_block_score.py`）

- **文件定位**（docstring `:1-12`）：独立 prefill 稀疏注意力 kernel（bf16/fp16，无 fp8、无 sglang 依赖），分两步：Step 1 `flash_prefill_with_topk_index` 用 index head 给每个 KV block 打分并选 top-k block（kernel 内 bitonic top-k），可选同时产出 index-head attention 输出；Step 3 `flash_prefill_with_gqa_share_sparse` 只用选中的 top-k block 做 main head attention。**注意**：本 752 行固定文件里只实现了 `flash_prefill_with_topk_index`（`grep` 无 `flash_prefill_with_gqa_share_sparse` 定义），docstring 的 Step 3 名称与实现不同步，不能据此引用该函数。
- **autotune**（`:204-223`）：只有**一个**配置 `triton.Config({"BLOCK_SIZE_Q": 64, "BLOCK_SIZE_K": 32}, num_warps=2, num_stages=3)`；key 为 `qk_head_dim, v_head_dim, block_size, use_gumbel_topk`。注释（`:206-213`）解释：`BLOCK_SIZE_K` 是 K/V 子块，`block_size` 由 `SUB_TILES_PER_BLOCK = block_size // BLOCK_SIZE_K` 个子块处理；小 K 子块→小 smem→64KB smem/SM 上的高 occupancy；16 是 bf16 mma K 维下限，32 是较大值；`num_stages=1` 能塞进 ≤64KB，更大的 stage 在超限处被剪掉；注意“BSQ=32 提高 occupancy（18% vs 6%）但 Step1 是计算受限（~16 TFLOPS），Q tile 减半损失的算术强度超过 occupancy 收益——实测 BSQ32 慢一倍，故不纳入。BSQ64 BSK32 最优”。
- **kernel 行为**（`:226-465`）：以 `block_size` 为 bsk 块列，`SINGLE_TILE` 分支算单块；`SCORE_TYPE == "max"` 取 `blk_score_max`，`"lse"` 取 `blk_lse_m + log2(blk_lse_s)` 并把全掩码块的 NaN 夹成 `-inf`（`:436-442`）；`use_gumbel_topk` 时 `local_seed = (pid_h | (pid_b << 7) | (gumbel_seed << 19)).to(int32)`、`noise_offset = (off_q << 13) | (i // block_size)`、`noise = clamp(tl.rand(local_seed, offset=noise_offset), 1e-9, 1-1e-9)`、`noise = -log(-log(noise)) * 1.4426950409`（即 log2 域的 Gumbel 噪声）、`score += noise`（`:443-449`）。**但 wrapper 调用处**（`:699-700`）位置参数是 `sm_scale, False, 1`，`use_gumbel_topk=False`、`gumbel_seed=1`，因此该分支在 `flash_prefill_with_topk_index` 路径上不启用；若外部直接调用 kernel 需自行传 `use_gumbel_topk=True`。`noise_offset` 用 `off_q << 13`（Q 位置占高位）与 `i // block_size`（block 列占低 13 位）拼，保证 (q, block) 组合的随机流互不重叠。
- **top-k 提取**（`:468-601`）：`_topk_index_kernel` 的 `BLOCK_SIZE_T = next_power_of_2(topk)`（heuristic），5 个 autotune 配置（`BLOCK_SIZE_K` 256/128/64，`num_warps` 8/4/2，`num_stages` 2/3），key=`topk`，`assert BLOCK_SIZE_K > BLOCK_SIZE_T`；grid `(max_seqblock_q, batch_size, num_heads)`；`topk_mask = arange(BLOCK_SIZE_T) < min(topk, valid_blocks)`；`topk_idx` 以 `-1` 填充、0-based block id。
- **wrapper 契约**（`:605-752`）：`assert score_type in ("max","lse")`；`q.dtype in (bf16, fp16)`；`k_cache.dtype == q.dtype`；`cu_seqlens.dtype == int32`；`qk_head_dim <= 256 and v_head_dim <= 256`；`init_blocks + local_blocks <= topk`；`sm_scale = qk_head_dim**-0.5` 若未给；`score` 初始化为 `(num_heads, max_seqblock_k, total_q)` 的 `-inf` fp32；返回 `(o, topk_idx)`，`topk_idx` 形状 `[num_heads, all_seqblock_q, topk]`。`disable_index_value=True` 时 `o=None` 且 `v_head_dim` 用 `qk_head_dim` 占位（不加载 V）。`sink` 形状 `(num_heads, qk_head_dim)`，可为 None。

## TileLang Sparse Attention 分档与 Split-KV 调度

### 两个共享内存常量与 stages 选择

`mcoplib/mcoplib/tilelang_sparse_attention.py:1497-1514`：

```
_SPLITKV_STAGE2_SHARED_MEMORY_BYTES = 72 * 1024
_SPLITKV_DECODE_MAX_QUERY_TOKENS    = 128

_select_splitkv_num_stages():
    shared_memory_limit = get_device_properties(current_device()).shared_memory_per_block
    # AttributeError/RuntimeError/TypeError/ValueError -> shared_memory_limit = 0
    num_stages = 2 if shared_memory_limit >= 72*1024 else 1
    return num_stages, shared_memory_limit
```

- `num_stages=2` 的 stage-2 共享内存需求为 72 KiB；设备报告不足（或查询失败取 0）时降为 1 stage。查询失败保守取 1 是为了不 OOM。
- `_SPLITKV_DECODE_MAX_QUERY_TOKENS = 128` 在文件内定义，`sparse_attention_fwd_kernel_v1_splitkv_decode` 的其实参 `query_len` 默认 1；只有该值被上层用来判 decode 模式（`_select_splitkv_schedule` 的 `mode` 参数），`128` 是 decode 的 query token 上限语义标记。

### tuned 调度门控

`mcoplib/mcoplib/tilelang_sparse_attention.py:1517-1534`：

```python
@lru_cache(maxsize=16)
def _supports_tuned_splitkv_schedule(device):
    if device is None: return False
    try:
        p = torch.cuda.get_device_properties(device)
        return (p.warp_size == 64
                and p.max_threads_per_block >= 256
                and p.shared_memory_per_block >= 128 * 1024)
    except (AttributeError, RuntimeError, TypeError, ValueError):
        return False
```

- 门控**不按产品名**，只看 `warp_size==64`（64-lane wave）、`max_threads_per_block>=256`、`shared_memory_per_block>=128KiB`。C500/C550 若 smem 上限低于 128 KiB 或不满足线程数，则退回默认调度；C600-U 满足时启用 tuned 表。注释强调“AP count affects occupancy, but is not a kernel validity constraint”，即 AP 数不参与这里的分档。
- 门控失败时 `_select_splitkv_schedule` 仍返回默认 `split=11`（decode）或 `2`（prefill）、`combine_heads=min(16,heads)`、`num_stages` 由 72KiB 判定。

### 调度表

`mcoplib/mcoplib/tilelang_sparse_attention.py:1536-1561`：

```
stages, shared_memory_limit = _select_splitkv_num_stages()
split = 11 if mode == "decode" else 2
combine_heads = min(16, heads)

if heads in (4, 8, 16, 32, 64) and dim == 512 and tail == 0 and topk == 2112
   and _supports_tuned_splitkv_schedule(device):
    if heads <= 16:
        stages = 1                      # 16-head tile favors one stage on C600-U
        if mode == "decode":
            split = 33 if query_len == 1 else 22
            combine_heads = 1
    elif mode == "decode":
        if query_len == 1:
            split = 22 if heads == 32 else 11
            combine_heads = 1
        elif query_len >= 16:
            six_split_max_s = 63 if heads == 32 else 32
            split = 6 if query_len <= six_split_max_s else 2
    # prefill keeps split = 2
```

展开为表（tuned 生效，`dim==512, tail==0, topk==2112`）：

| heads | mode | query_len | num_stages | split_kv | combine_heads |
|---|---|---|---|---|---|
| 4/8/16 | decode | 1 | 1 | 33 | 1 |
| 4/8/16 | decode | >1 | 1 | 22 | 1 |
| 4/8/16 | prefill | 任意 | 1 | 2 | min(16, heads)=heads |
| 32 | decode | 1 | 2（或 72KiB 判定） | 22 | 1 |
| 32 | decode | 2..15 | 2 | 11 | min(16,32)=16 |
| 32 | decode | 16..63 | 2 | 6 | 16 |
| 32 | decode | >=64 | 2 | 2 | 16 |
| 64 | decode | 1 | 2 | 11 | 1 |
| 64 | decode | 2..15 | 2 | 11 | 16 |
| 64 | decode | 16..32 | 2 | 6 | 16 |
| 64 | decode | >=33 | 2 | 2 | 16 |
| 32/64 | prefill | 任意 | 按 72KiB | 2 | 16 |

- **关键点**：`heads<=16` 时强制 `stages=1`（注释“16-head tile favors one pipeline stage on C600-U”）；`combine_heads=1` 只在 `decode && query_len==1`（以及 heads<=16 decode 所有 qlen）出现，配合更大的 split 摊薄 combine 一次处理的 head 数；`query_len>=16` 后 `split` 从 11 降到 6 再到 2（`S=64` 左右再降），注释说“As S grows, query blocks provide parallelism and fewer KV splits reduce partial buffers”，且 H32 在 S=33 附近需要更多 KV 并行避免回归，故 `six_split_max_s = 63 (H32) / 32 (H64)`。
- **调度值通过 `sparse_attention_fwd_kernel_v1_splitkv` 的 `split_kv`/`combine_heads_per_block` 参数传入**（`:1589-1604,1629-1644`），`block_I=32` 固定；decode 与 prefill 分别在 `sparse_attention_fwd_kernel_v1_splitkv_decode`（默认 `query_len=1`）与 `_prefill`（默认 `query_len=129`）入口调用。`isinstance(kernel, _SparseAttentionV1SplitKV)` 时把 `selected_num_stages`、`device_shared_memory_per_block` 挂到 kernel 对象并打日志（`:1605-1611,1645-1651`），否则记录 `decode-v1-fallback`/`decode-generic-fallback` 等模式。
- **未在 tuned 条件内的形状**（如 `topk != 2112`、`dim != 512`、`tail != 0`、`heads` 不在集合、设备 smem 不足 128KiB）全部用 `split=11`（decode）/`2`（prefill）与 `combine_heads=min(16, heads)` 的默认值，并单独按 72KiB 选 `stages`；这类通用回退无实测调参证据。

## Triton K Cache 量化与反量化分派

### 布局与设备门控

`mcoplib/mcoplib/triton_quantize_k_cache.py:39-62`：

| 常量/函数 | 值 | 说明 |
|---|---|---|
| `DIM_NOPE` / `DIM_ROPE` | 512 / 64 | GLM-4.2 MLA K cache 两段维度 |
| `GROUP_SIZE` / `NUM_NOPE_GROUPS` | 128 / 4 | 每 128 维 nope 一个 FP32 尺度 |
| `NOPE_PART_BYTES` | `512 + 4*4 = 528` | 512 FP8 + 4 个 FP32 scale |
| `ROPE_PART_BYTES` | `64 * 2 = 128` | 64 个 bf16 原样存字节 |
| `_single_token_num_warps(device)` | `1 if name.upper().startswith("METAX C500") else 4` | 注释：C500 每 Triton warp 64 lane，一个 warp 覆盖 128 值归约 |
| `_is_c600u(device)` | `name.upper() == "METAX C600-U"` | 精确名匹配 |

- 输出布局：`nope` 缓冲 `[N, 1, 528]` uint8（512 FP8 + 4×FP32 尺度），`rope` 缓冲 `[N, 1, 128]` uint8（64 bf16）；`quantize_k_cache_separate_optimized` 的 docstring `:706-712` 明确该布局与输入 `[N,512]/[N,64]`（或其 `[N,1,D]` 视图）契约，`tile_size` 必须等于 `GROUP_SIZE=128`（`:692-695`）。
- **FP8 舍入的两条手写路径**：`_bounded_fp8_e4m3`（`mcoplib/mcoplib/triton_quantize_k_cache.py:65-75`）按整数位拆分 normal（`(magnitude + 0x7FFFF + ((magnitude>>20)&1)) >> 20 - 960`）与 subnormal（`(abs+16384.0).to(int32)-0x46800000`），再 `where(magnitude < 0x3C800000, subnormal, normal)`；`_bounded_fp8_e4m3_magic`（`:78-85`）用 magic 加法把 FP32 舍入位对齐到 E4M3 指数：`magic_bits = max(bits & 0x7F800000, 0x3C800000) + 0x0A000000`，`rounded = ((abs(v)+magic_bits.to(f32)).to(i32) & 0x7FFFFF) + (magic_bits>>20) - 1128`。`MAGIC_FP8` 只在 `24576 <= num_tokens <= 32768` 时启用（`mcoplib/mcoplib/triton_quantize_k_cache.py:592`），即中层 prefill 用更快的 magic 路径；小/大 token 用普通整数舍入。`BOUNDED_FP8 = block_m <= 4 and _single_token_num_warps(...) == 1`（`:552,591`）仅在 C500 64-lane 且 block_m<=4 时启用“已 clamp 值”路径。
- **量化分派（`quantize_k_cache_separate_optimized`, `:699-750`）**：

```
if _is_c600u(device):
  block_m is None and num_warps is None and num_tokens <= 64:
      57 <= n <= 64 -> _launch_decode_four_group_c600u   (grid (n, 2), num_warps=1)
      32 <= n <= 56 -> _launch_decode_inline_c600u       (grid (n, 3), num_warps=1)
      n < 32        -> _launch_single_token_c600u_raw
  1024 <= n < 2048 -> _launch_all_groups_c600u           (grid (cdiv(n,4),), BLOCK_M=4, num_warps=1)
  65   <= n < 2048 -> _launch_group_c600u                (grid (cdiv(n,4), NUM_NOPE_GROUPS), num_warps=1)
  2048 <= n < 8192 -> _launch_all_groups_c600u (若 c600u kernel 为 None 则 _launch_all_groups block_m=4, warps=1)
  n >= 8192        -> _launch_all_groups_c600u
# 非 C600U 回退
n <= 64 -> _launch_single_token
_single_token_num_warps == 1 and 4096 < n <= 32768 -> _launch_all_groups(block_m=2, num_warps=1)   # C500
n >= 8192 -> _launch_all_groups
else -> _launch_multi_token(block_m, num_warps)
```

- **`_launch_all_groups` 内部再选 Gluon**（`:557-594`）：若 `num_tokens > 32768` 且 `_quantize_k_cache_gluon_kernel is not None` 且 `block_m==4` 且 `num_warps==1` 且 `_single_token_num_warps(...)==1`（C500 64-lane），用 Gluon；否则通用 `_quantize_k_cache_all_groups_kernel`。即 **Gluon 量化仅用于 C500 且 >32768 token 的大 prefill**。`MAGIC_FP8=24576 <= num_tokens <= 32768` 与 `BOUNDED_FP8=64-lane` 作为 constexpr 传入。GPU grid 为 `(cdiv(n, block_m),)`。
- **C600U Gluon kernel**（`mcoplib/mcoplib/triton_quantize_k_cache_c600u.py:7-49`）：`layout = gl.BlockedLayout([1,1,16],[4,4,4],[1,1,1],[2,1,0])`（4 行 × 4 组 × 4 归约 lane = 64 物理 lane）；`maximum = gl.max(gl.abs(values), axis=2)`；`reciprocal = gl.full((BLOCK_M, NUM_GROUPS), 0x3B124925, gl.int32, ...).to(gl.float32, bitcast=True)`（**0x3B124925 的 fp32 值即 1/448**）；`scales = where(maximum > 0, maximum * reciprocal, 1.0)`；`quantized = clamp(values * (1.0/scales), FP8_MIN, FP8_MAX).to(fp8)`。注释（`:32-33,90`）说这是为了匹配“retained C600-U TL lowering”的 `max_abs / 448` 舍入路径：Gluon 的直接除法 `maximum / 448` 舍入不同，故改为乘位模式精确的 `0x3B124925` 倒数。
- **C600U decode inline kernel**（`:118-150`）：`gl.fdiv(maximum, FP8_MAX, ieee_rounding=True)` 与 `gl.fdiv(1.0, scales, ieee_rounding=True)` 用 IEEE 正确舍入除法；注释（`:135-136`）“Decode retains scale=0 for a zero group, unlike the multi-token path”，即 decode inline 路径在 `maximum==0` 时尺度为 0，而多 token 路径为 1.0——**零组尺度语义不同**，下游需注意；且把 `fp8` 编码为零时按输入符号位保留（`:142-144`），`bits = where((bits & 0x7F)==0, sign, bits)` 处理负零的符号。
- **C600U group kernel**（`:64-115`）：layout `[1,8],[4,16]`，`RAW_OUTPUT=True` 时把 `output_nope_s_ptr` 重解释为 `output_nope_q_ptr + 4*GROUP_SIZE` 处的 fp32，rope 只在 `group == 0` 时由第 0 组写（`if group == 0`），避免 4 个组重复写 rope。
- **C500 Gluon 量化 kernel**（`mcoplib/mcoplib/triton_quantize_k_cache_gluon.py:7-70`）：同 `[1,1,16],[4,4,4]` 64-lane layout；`_bounded_fp8_e4m3_gluon`（`:8-18`）同 magic 舍入；倒数用 `gl.inline_asm_elementwise("rcp_f32 $0, $1", constraints="=r,r", args=[denominator], dtype=gl.float32, is_pure=True, pack=1)` 对 `FP8_MAX` 做硬件倒数再乘（注释“Match the retained Triton lowering: hardware rcp(448), then multiply”），而非除法；`inverse = 1.0 / scales` 再量化。

### 反量化（`triton_dequantize_k_cache.py`）

- 契约（docstring `:182-200`）：`dequantize_k_cache_paged_optimized(quant_k_cache, page_table_1_flattened, group_size=128, row_mask=None, *, out=None)`；cache 行 528 或 656 字节（`656 = 528 + 128` 带 rope），输出 `[M, 1, 512 + dim_rope]` bf16；`page_table_1_flattened` 是物化行号（可重复、乱序），长度 M 决定输出长度；`row_mask` 为 0 的行跳过读写（`out=` 时保留原值，新分配时未定义）；`out` 必须连续、同设备、形状精确且与输入不共享存储；cache 行 stride 与 `data_ptr()` 须 4 字节对齐（`:220-221`）；索引 dtype 只允许 int32/int64（`:226-227`）。
- **通用 paged kernel**（`:40-101`）：`EXACT_DECODE=True` 时先把 FP8 字节 `load` 成 uint8，再用 `_e4m3_to_fp32_fma`（`:114-125`）位拼装解码（`normal = ((magnitude<<20)+(120<<23)).to(f32)`、`subnormal = fma(normal, 2.0, -0.015625)`、`magnitude<8` 选 subnormal、`magnitude==0x7f` 置 NaN `0x7fc00000|sign`），否则直接 `load(...).to(tl.float32)`；scale 按 `offsets // GROUP_SIZE` 索引；rope 在 `DIM_NOPE` 偏移处原样搬 bf16。
- **反量化分派**（`:262-331`）：

```
n >= 2048 and row_mask is not None and _is_c500:
    gluon_masked (BLOCK_M=2, warps=1, stages=1)                  # grid (cdiv(n,2),)
      n >= 8192  -> gluon_masked_adaptive
      n >= 16384 and indices.dtype == int32 -> gluon_masked_prefetch
n >= 8192 and row_mask is None and _is_c500:
    rows kernel block_m=4
      n < 65536  and gluon_rows2 exists -> gluon_rows2 block_m=2
      n >= 12288 and gluon exists       -> gluon block_m=4
n >= 32768 and row_mask is None and _is_c600u:
    c600u_rows2 block_m=2
      out.data_ptr() % 256 == 0 and pairtiles exists -> c600u_pairtiles block_m=4
else:
    generic kernel grid (n,), num_warps=1, num_stages=1,
    EXACT_DECODE = n >= 1024 and row_mask is None and _is_c500
```

- 注意 `_is_c500` 要求设备名 `startswith("METAX C500")`、`_is_c600u` 要求 `== "METAX C600-U"`；两个分支都先看 `row_mask` 是否为空。`out.data_ptr() % 256 == 0` 的 pairtiles 条件来自注释“Both two-row output widths are multiples of 256 bytes”（两行输出跨度 512+rope 字节），用于 256B 对齐的成对 tile 存储。
- **Gluon 反量化 kernel**（`mcoplib/mcoplib/triton_dequantize_k_cache_gluon.py:7-90`）：`gluon`（C500 四行，`BLOCK_M=4`）layout `[1,1,8],[4,2,8]`（4 行 × 2 组 lane × 8 列 lane = 64 lane，注释 `:29`）；`_e4m3_to_fp32_gluon`（`:8-18`）与 Triton 版 `_e4m3_to_fp32_fma` 同构（`normal = ((magnitude<<20)+(120<<23))`、`subnormal = gl.fma(normal, 2.0, -0.015625)`、`magnitude<8`、`0x7f→NaN`）；`masked` kernel layout `[1,1,16],[2,4,8]`（2 行 × 4 组 × 8 列 = 64 lane），先 `gl.sum(active)` 若为 0 直接 `return` 整块跳过（`:82-83`）；两次 `for chunk in gl.static_range(0,2)` 每次处理 2 个组，缩短 FP32 live range（注释 `:42`）。
- **C600U 反量化 Gluon**（`mcoplib/mcoplib/triton_dequantize_k_cache_c600u.py:7-48`）：`rows2` kernel layout `[1,1,8],[2,2,16]`（2 行 × 2 组 × 16 lane）；`for chunk in gl.static_range(0,2)` 每次取 2 组，`quantized * scales` 输出；rope 单独 layout `[1,2],[2,32]`；`DIM_ROPE > 0` 时偏移 `+512` 写回。pairtiles kernel（`:51-93`）按 4 行成对处理（未在 50 行内展开，本卡未逐行核对）。

### 其它常量与契约

- `mcoplib/mcoplib/triton_dequantize_k_cache.py:33-37` 与量化文件一致：`DIM_NOPE=512`、`DIM_ROPE=64`、`GROUP_SIZE=128`、`NUM_GROUPS=4`、`NOPE_PART_BYTES=528`。
- `mcoplib/mcoplib/triton_quantize_k_cache.py:662-696` 的输入校验：`k_nope` 须 `[N,512]` 或 `[N,1,512]`，`k_rope` 须 `[N,64]` 或 `[N,1,64]`，两者 token 数一致、同设备、CUDA tensor、均 bf16，`tile_size == 128`；通过后 `contiguous()`。
- **`block_m`/`num_warps` 显式覆盖**：`quantize_k_cache_separate_optimized` 允许外部传 `block_m in (1,2,4,8,16,32,64)` 与 `num_warps in (1,2,4)`（`:713-716`）；但**只有当两者都为 None 时才走上面的 C600U/C500 自动分派**（各分支条件都带 `block_m is None and num_warps is None`），显式传入时落到 `_launch_multi_token(k_nope, k_rope, block_m, num_warps)`（`:750`）。

## 技巧与陷阱（Trick 五问）

| 技巧 | ① 收益 | ② 代价 | ③ 数学/精度 | ④ 何时变负 | ⑤ 作用层级 |
|---|---|---|---|---|---|
| `mcExtDeviceGetAttribute` 运行时 ISA 探测（attrs 6/7，`xcore%02d%02d`，fail-closed） | 单一扩展按 ISA 分派，无需每架构编译；未知/失败回退通用 kernel | 每设备一次 ctypes CDLL/属性查询（缓存后忽略）；依赖 `MACA_PATH` 与 `libmcruntime.so` 布局；异常静默返回 `None` 可能把本应支持的设备降级 | ISA 代号字符串精确匹配 `("xcore1000","xcore1008")`；xcore1500 不在集合 | 环境未设 `MACA_PATH` 或安装路径不同 → 全部回退；`major/minor` 报告异常（如 10/8）不在集合则不用专用 kernel | host（模块导入/首次调用） |
| TileLang `TL_DISABLE_WARP_SPECIALIZED` + `TL_DISABLE_TMA_LOWER` + `TL_PTXAS_REGISTER_USAGE_LEVEL=10` | 避开 MACA 上不生效/不正确的 warp-specialized 与 TMA 降级 pass；寄存器分配力度 10 与 MHC 手写布局匹配 | 放弃硬件异步 TMA 与 warp specialization；`TL_DISABLE_TMA_LOWER` 在 MHC pre 中**未设**（只 post 设），两文件并不完全一致 | 不改变数值，只影响 lowering 与寄存器分配；`TL_DISABLE_VECTORIZE_256`（pre）关闭 256-bit 向量化 | 对支持 TMA 的新硬件会浪费带宽；`TL_PTXAS_REGISTER_USAGE_LEVEL=10` 过激可能降 occupancy 或溢出（未实测）；版本差异使 fast-math 键名需 hasattr 兼容 | 编译 pass |
| MHC post 的 AP 28/32 分档与 32 AP 小 token baseline | 按 28 vs 32 AP 选择不同 `(threads,h_blk)`；32 AP 小 batch 用单 block/token 避免 split grid 并行度不足 | AP 数来自 `multi_processor_count`，C600-U 上 28/32 报告不一致会导致走错表；`!=32` 把所有非 32 归为 C600U 表（无 C500 专表） | 两个 kernel 同为 `x = c*d + a@b` 的 fp32 累加，bf16 读写；不同 `(threads,h_blk)` 改变并行切分，不改变数学 | C600-U 报 32 时用 C600UL 表；hidden 不在 4096/7168 时 C600U 用回退 `(128,512)/(64,512)` 未调参；token 阈值是测量值，输入分布变化或 batch 边界附近可能翻转 | host（配置选择）+ TileLang kernel |
| MHC pre 的 CUDA 特化 gate + TileLang fallback | 常见训练/推理形状走 `_default_op.mhc_pre_big_fuse_out`；不满足时仍可用 TileLang | 双实现维护；特化条件 8 个全部相等才触发（eps 精确 `== 1e-6`，post_mult `== 2.0`，sinkhorn_repeat `== 20`），浮点参数改一点就 fallback | TileLang kernel 以 128 线程、num_stages=1、hidden_block=512、sinkhorn_unroll_factor=19、mix_lanes 4(n_splits=64)/2、residual_use_shared 在 32..280 关闭；epilogue 需与主实现对齐 | `n_splits` 不是 16/64、hidden 不是 4096/7168、`norm_weight` 非 None → fallback 到 TileLang（性能可能显著不同）；`32<=num_tokens<=280` 关 shared 是启发式，无方程 | host（gate）+ TileLang kernel |
| `fp8_paged_mqa_logits` 的 8448 字节页 + `NUM_CU=256` 静态 split | 页内 128 FP8 + 4 FP32 scale 紧凑；`split_kv` 按 `256//batch` 给长序列并行 | 页大小 8448 非对齐 2 的幂；`NUM_CU=256` 硬编码与设备无关；`clean_logits=False` 要求外部保证清零 | `T.gemm` 后 `max(logits,0)*weight`（ReLU 型逐 token 加权），`reduce_sum` 后乘 `k_scale`；scale 与数据同页读取 | 设备 CU 数不是 256 或 AP 数不等于 256 时 split 过/不足；`head_dim!=128`、`block_size!=64` 直接断言失败；`clean_logits=True` 也会断言失败 | TileLang kernel + host |
| sparse attention 的 72KiB/128KiB smem 门控 + tuned split 表（仅 topk=2112,dim=512,tail=0） | 按实际 `warp_size==64/max_threads>=256/smem>=128KiB` 启用调参表；decode 大 query 降到 split 2 减少部分缓冲 | tuned 表只覆盖 `heads∈(4,8,16,32,64), topk=2112, dim=512, tail=0`；其它形状走默认 `split=11/2`；`heads<=16` 强制 stage 1 | split 改变部分缓冲归约与 `combine_heads`，但 attention 数学不变（softmax 归约跨 split 用 lse 合并）；`_SPLITKV_STAGE2_SHARED_MEMORY_BYTES=72KiB` | 设备 smem <128KiB 或不支持 warp_size 64（若存在）→ 调参表不生效；非 2112 topk 的稀疏模型退回默认 split，可能不是最优；`query_len>=16` 后 `split=2` 在 H32 的 S=33..63/six_split_max_s 边界附近注释提到有回归风险 | host（调度选择）+ TileLang kernel |
| K cache 量化的设备名门控 + Gluon 64-lane + `0x3B124925` 倒数 | C500/C600U 分别用显式 64-lane layout；用位精确 `1/448` 倒数匹配保留 TL lowering 舍入；decode inline 用 `fdiv(..., ieee_rounding=True)` | 设备名精确匹配（`METAX C500` 前缀、`METAX C600-U` 全等）；Gluon 仅 C500 >32768 token 与 C600U 特定分支；`_single_token_num_warps` 非 C500 默认 4 | `0x3B124925` fp32 = 1/448；多 token 路径零组 scale=1.0、decode inline 零组 scale=0；`_bounded_fp8_e4m3_magic` 用指数对齐 magic 加法，只对 `24576<=n<=32768` | 非 C500 设备 `_single_token_num_warps=4`（如果实际是 64-lane 的非 C500 SKU，会走 4-warp 慢路径）；C600-U 名字变体（如空格/后缀）导致 `_is_c600u` 假；decode inline 零组 scale=0 与多 token 的 1.0 不一致，混用两条路径会产生不同量化值 | host + Triton/Gluon kernel |
| 反量化的 `EXACT_DECODE` FMA 与 Gluon masked 早退 | `_e4m3_to_fp32_fma` 用整数拼装处理 subnormal 与 NaN，避免依赖 FP8 转换指令；masked 全 0 时 `gl.sum(active)==0` 整块 return | 仅在 `n>=2048 & masked & C500`、`n>=8192 & 无 mask & C500`、`n>=32768 & 无 mask & C600U` 等阈值分派；通用 kernel `EXACT_DECODE` 要求 `n>=1024` 且 C500 且无 mask | subnormal = `fma(normal, 2.0, -0.015625)` 精确；`0x7f` 映射 NaN；scale 按 `offsets//128` 广播 | C550 等未匹配 C500/C600U 名称的设备全部走通用 kernel 的普通 FP8 `load().to(f32)` 路径（依赖硬件转换指令的精度，可能与本文件手写 FMA 的舍入不同）；`out.data_ptr()%256!=0` 时 C600U 退回 rows2 block=2 | kernel + host |
| block-score attention 单一 autotune 配置 + gumbel 噪声偏移 | 固定 `BSQ=64,BSK=32,warps=2,stages=3`（注释称 BSQ32 慢一倍）；`noise_offset=(off_q<<13)|(i//block_size)` 让 (q,block) 噪声互不重叠 | 不搜索其他配置（无真实 autotune）；`use_gumbel_topk` 分支在 wrapper 中固定 False；`flash_prefill_with_gqa_share_sparse` 名字只存在于 docstring | Gumbel 噪声 `-log(-log(u))*1.4426950409` 是 log2 域；`u` clamp `[1e-9, 1-1e-9]` 防 `log(0)`；`score_type=="lse"` 时 NaN 夹成 `-inf` | 设备 smem 很小（如 64KB）时 `num_stages=3` 可能超限（注释说更大 stages 在超限处被剪，但该配置本身是 3）；wrapper 未暴露 `use_gumbel_topk=True`，直接按函数签名调用不会启用 Gumbel；docstring 的 Step 3 在本文件不存在 | kernel（autotune）+ host |

## 纠偏与适用边界

1. **`TL_PTXAS_REGISTER_USAGE_LEVEL` 是 TileLang 透传的寄存器分配力度参数，不是 MACA 硬件寄存器数**：值为 10 仅说明配置档位，不能推断实际每线程寄存器数或 occupancy；本卡未做寄存器计数或上机测量。
2. **`C600U_AP_COUNT=28` 与 `C600UL_AP_COUNT=32` 只是两个常量名与两张表**：`_select_mhc_post_config` 用 `ap_count != 32` 做二分，并未验证 `ap_count==28`；若设备报告 28 以外的值（如 C500 的 32 或 64），会按“非 C600UL 即 C600U 表”处理。不要据此宣称 C500 使用 C600U 调参就是正确配置。
3. **`tilelang_fp8_paged_mqa_logits_kernel.py` 的 `NUM_CU = 256` 与 `split_kv` 是静态启发式**：不看设备 CU/AP 数，也不看 `multi_processor_count`。在 C600-U 32 AP（或 28 AP）上 `NUM_CU // batch_size` 的语义与硬件并行度不一致；此外 `clean_logits` 被 `assert clean_logits == False` 强制为 False，调用方不能传 True。
4. **block-score attention 的 docstring 与实现不同步**：docstring `:8-9` 说 Step 3 是 `flash_prefill_with_gqa_share_sparse`，但文件 753 行内只有 `flash_prefill_with_topk_index`；`use_gumbel_topk` 只在 kernel 签名与分支里，wrapper 固定传 `False`（且 `gumbel_seed=1`）。不要把 docstring 的 Step 3 当作已实现调用入口。
5. **C600-U 量化的零组尺度语义**：decode inline C600U kernel 在 `maximum==0` 时 `scales = fdiv(0, 448) = 0`（注释明说“Decode retains scale=0 for a zero group, unlike the multi-token path”），而多 token 路径 `where(maximum > 0, maximum*reciprocal, 1.0)` 为 1.0。下游反量化对 0 尺度乘 0 得到 0，数值上可能一致，但 scale 值本身不同；若对 scale 做统计/比较须区分路径。
6. **`_is_c600u` 是精确字符串相等**：`torch.cuda.get_device_name(device).upper() == "METAX C600-U"`（量化）与 `get_device_properties(device).name.upper() == "METAX C600-U"`（反量化）；任何名称变体（如带空格、后缀或大小写差异）都会得到 `False`。`_is_c500` 用 `startswith("METAX C500")`，两者口径不同。
7. **Gluon 的 64-lane 布局是显式物理假设**：量化/反量化 Gluon 文件的 `BlockedLayout` 的线程维乘积都是 64（如 `[4,4,4]`、`[2,4,8]`、`[4,2,8]`、`[2,2,16]`、`[4,16]` 等），`triton_quantize_k_cache_c600u.py` 与 `triton_quantize_k_cache_gluon.py` 文件头分别写“Explicit warp64 ownership for C600-U”与“Explicit C500 lane ownership”。在非 64-lane 后端上这些布局不成立。
8. **`triton_quantize_k_cache.py` 的 `_fp8_dtype()` 恒返回 `torch.float8_e4m3fn`**（`mcoplib/mcoplib/triton_quantize_k_cache.py:47-49`），不按后端切换 FP8 变体；`tilelang_fp8_paged_mqa_logits_kernel.py` 与 `tilelang_sparse_attention.py` 则有 `_is_fp8_fnuz` 的变体选择（本卡只沿 MACA 默认 `e4m3fn` 路径，不展开另一变体）。
9. **`causal_conv1d` 的 `arch==80` 门控与 `mcExtDeviceGetAttribute` 的 `xcore` 命名不是同一套**：前者读 Triton target 的 `arch` 字段（注释/实现 `mcoplib/mcoplib/triton_causal_conv1d_fwd.py:11-20`），后者读运行时属性并格式化为 `xcore%02d%02d`；两者对“代际 10.0”的表示不同（80 vs xcore1000），不能互相换算或混用判断。

## 源码证据（固定 HEAD）

| 仓库 | 快照 | 40-char HEAD | 关键路径与行段 |
|---|---|---|---|
| `mcoplib` | `maca-deepdive-mcoplib-39511c53` | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_fused_sigmoid_gating_delta_rule_update_xcore1000.py:15-37`；`mcoplib/mcoplib/triton_sglang_chunk_delta_h.py:38-60`；`mcoplib/mcoplib/triton_causal_conv1d_fwd.py:11-20`；`mcoplib/mcoplib/tilelang_mhc_post.py:11-202`；`mcoplib/mcoplib/tilelang_mhc_pre.py:15-60,402-457`；`mcoplib/mcoplib/tilelang_fp8_paged_mqa_logits_kernel.py:36-44,95-223`；`mcoplib/mcoplib/tilelang_sparse_attention.py:41-49,1497-1652`；`mcoplib/mcoplib/triton_quantize_k_cache.py:39-95,557-752`；`mcoplib/mcoplib/triton_quantize_k_cache_c600u.py:7-150`；`mcoplib/mcoplib/triton_quantize_k_cache_gluon.py:7-70`；`mcoplib/mcoplib/triton_dequantize_k_cache.py:33-135,174-335`；`mcoplib/mcoplib/triton_dequantize_k_cache_c600u.py:7-48`；`mcoplib/mcoplib/triton_dequantize_k_cache_gluon.py:7-90`；`mcoplib/mcoplib/triton_flash_attn_fwd_with_block_score.py:204-223,226-465,468-601,605-752` |

## 未决问题与验证边界

- **未上机验证**：MHC post 的 AP 28/32 分档与 token 阈值（`<=13/28/52`、`<=3/31`、`baseline <128/<64`）、sparse attention 的 split 33/22/6/2/11 表、fp8 paged MQA logits 的 `NUM_CU=256` 与 `split_kv` 都只是源码常量/启发式，注释称 measured 但本卡未获得测量脚本或数据。
- **AP 报告值**：C600-U 的 `multi_processor_count` 是 28 还是 32 需上机确认（见 [c600u-software-evidence](../../../metax/hardware/guides/c600u-software-evidence.md)）；它直接决定 `tilelang_mhc_post.py` 走 C600U 还是 C600UL 表，也影响 `tilelang_mhc_pre.py` 的 `n_splits`/`mix_lanes_per_value` 分支。C500 的 AP 数若恰好为 32，会误入 C600UL 表（代码未按产品名区分）。
- **Gluon 的实际可用性**：`triton.experimental.gluon` 是实验方言，导入失败时模块用 `try/except ImportError` 把 kernel 置 `None`，分派会跳过 Gluon 分支；本卡未测当前 mcTriton 版本下这些 Gluon kernel 是否可编译/运行。`gl.inline_asm_elementwise("rcp_f32 $0, $1", ...)` 的汇编语法在 MACA 编译器上的实际支持未验证。
- **`triton_flash_attn_fwd_with_block_score.py`**：docstring 的 `flash_prefill_with_gqa_share_sparse` 不存在；`use_gumbel_topk=True` 只有 kernel 分支没有 wrapper；`_topk_index_kernel` 的 bitonic top-k 只读到函数签名与前段（`:468-530`），完整 bitonic 实现与边界（`init_blocks`/`local_blocks` 掩码）未逐行核对。
- **反量化 pairtiles**：`mcoplib/mcoplib/triton_dequantize_k_cache_c600u.py:51-93` 的 pairtiles kernel 未逐行读；`out.data_ptr() % 256 == 0` 的对齐条件只从注释推断用途，未做越界/正确性核对。
- **关联卡**：[mcoplib-fused-moe-quant-gemm-and-mhc-kernels](mcoplib-fused-moe-quant-gemm-and-mhc-kernels.md)、[maca-contraction-gemm-moe-sparse-pipelines](maca-contraction-gemm-moe-sparse-pipelines.md)、[cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)、[c500-vector-unit](../../../metax/hardware/guides/c500-vector-unit.md)、[c600u-software-evidence](../../../metax/hardware/guides/c600u-software-evidence.md)、[mcflashinfer-planner-cascade-and-mla-cooperative](mcflashinfer-planner-cascade-and-mla-cooperative.md)。
