---
type: Optimization
title: 'DSA/Indexer KV 量化与 DCP 对等合并：mcoplib 的 DSV4 布局、Indexer K 三模式量化与 SGLang peer merge'
description: 'mcoplib@39511c53 与 sglang@1c1ca8ba 的 DSA/Indexer/decode-context-parallel 管线：triton_dsv4.py 的 Q RoPE+INT8（bf16 roundtrip、amax/127、以及 launcher:173 引用未定义符号 _fused_indexer_q_rope_int8_quant_ntoken_opt_kernel 的真实缺陷）；triton_dsv4_dequantize_k_cache_paged.py 的 448 fp8 nope + 64 bf16 rope + 7 ue8m0（补 8）布局与 1536 阈值 2D split；indexer K 的 k_norm→RoPE→FP8/MXFP4/INT8（MACA 不能加载 cvt.rn.satfinite.e2m1x2 kernel image 故默认软件打包，MCOP_INDEXER_K_FP4_ASM 可覆盖）；rope_quant_insert 的 584B/576B/512B 三布局与 num_warps=2/1 不一致；triton_pack_dcp_topk_candidates 的 tl.gather 行窗与 4KB/thread 私有内存约束；sglang dcp_peer_merge_maca.py 的四 rank 双缓冲 peer 合并、xcore1610 原生 barrier 与 MX_DSV4_DCP_PEER_MERGE 门控；并纠偏 triton_sglang_score_kernel.py 实为 Kimi-K3 AttnRes 而非 DSA 打分；status draft，无上机实测。'
tags:
- task.implementation
- task.optimization
- task.validation
- topic.kv_cache
- topic.quantization
- topic.attention
- topic.parallelism
- verify.unverified
status: draft
created_at: '2026-12-24'
updated_at: '2026-12-24'
sources:
- key: mcoplib-dsv4
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dsv4.py#L5-L218
  locator: mcoplib/triton_dsv4.py
  role: implementation
- key: mcoplib-dsv4-dequant
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_dsv4_dequantize_k_cache_paged.py#L7-L302
  locator: mcoplib/triton_dsv4_dequantize_k_cache_paged.py
  role: implementation
- key: mcoplib-indexer-k
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py#L1-L420
  locator: mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py
  role: implementation
- key: mcoplib-rope-insert
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_rope_quant_insert_kernel.py#L1-L347
  locator: mcoplib/triton_rope_quant_insert_kernel.py
  role: implementation
- key: mcoplib-pack-dcp
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_pack_dcp_topk_candidates.py#L1-L230
  locator: mcoplib/triton_pack_dcp_topk_candidates.py
  role: implementation
- key: mcoplib-score
  snapshot: maca-deepdive-mcoplib-39511c53
  resource: https://github.com/MetaX-MACA/mcoplib/blob/39511c53f37e309128284b5fd0097cbe3ee721de/mcoplib/triton_sglang_score_kernel.py#L1-L259
  locator: mcoplib/triton_sglang_score_kernel.py
  role: reference
- key: sglang-peer-merge
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py#L1-L169
  locator: python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py
  role: implementation
- key: sglang-peer-sync
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/kernels/jit/csrc/deepseek_v4/dcp_peer_sync_maca.cu#L1-L24
  locator: python/sglang/kernels/jit/csrc/deepseek_v4/dcp_peer_sync_maca.cu
  role: implementation
- key: sglang-comm
  snapshot: maca-deepdive-sglang-1c1ca8ba
  resource: https://github.com/MetaX-MACA/sglang/blob/1c1ca8ba367ba7ff3032870c30fd197926164d1f/python/sglang/srt/layers/dcp/comm.py#L85-L111
  locator: python/sglang/srt/layers/dcp/comm.py
  role: implementation
aliases:
- DSV4 indexer Q int8 quant
- triton_dsv4 undefined kernel
- DSV4 paged KV 448+64
- indexer K MXFP4 MACA
- MCOP_INDEXER_K_FP4_ASM
- rope_quant_insert 584B
- pack_dcp_topk_candidates
- triton_dsv4_indexer
- MX_DSV4_DCP_PEER_MERGE
- Kimi-K3 AttnRes score kernel
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: dsv4-q-int8-quant
  kind: code
  section: DSV4 索引器 Q 的 RoPE+INT8 量化管线
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-dsv4
  locator: mcoplib/mcoplib/triton_dsv4.py:5-218
  note: '_round_half_away_from_zero: where(x>=0, floor(x+0.5), ceil(x-0.5))；_quantize_int8 把 x/scale 四舍五入后 clamp [-127,127] 转 int8；kernel 常量 HALF_ROT_DIM=32、NOPE_DIM=64，index_q 按 [T,H,128] 读 nope 64 维与旋转 64 维（偶/奇半维交错）；cos/sin 从 cos_sin_ptr + pos*stride + half_offset(+32)，GPT-J 旋转 r_even=x_even*cos-x_odd*sin、r_odd=x_odd*cos+x_even*sin；旋转结果做 bf16 roundtrip（to(bfloat16).to(float32)）；amax=max(|x_nope|,|r_even|,|r_odd|) 跨 128 维，q_scale=where(amax>0, amax/127, 1.0)；weight_out=weight*q_scale*(softmax_scale*head_scale)；launcher 断言 H==64、D==128、cos_sin 末维 64，T<2048 用 grid=(cdiv(T,4),64)、BLOCK_T=4，否则 grid=(cdiv(T,2),64)、BLOCK_T=2，均 num_warps=1；**缺陷**：launcher:173 取 kernel=_fused_indexer_q_rope_int8_quant_ntoken_opt_kernel，而本文件仅定义 _fused_indexer_q_rope_int8_quant_ntoken_kernel（:22），调用即 NameError。'
- id: dsv4-paged-dequant
  kind: code
  section: DSV4 Paged KV 反量化：448+64 布局与分块 Split
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-dsv4-dequant
  locator: mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:9-302
  note: '每 token 448 fp8 nope + 64 bf16 rope（576 连续字节）+ 7 个 ue8m0 scale 补 8 字节；每页 [token nope+rope 区 P*576B][token scale 区 P*8B] 再补到 576 的倍数；常量 DIM_NOPE=448、DIM_ROPE=64、TILE_SIZE=64、NUM_SCALE_TILES=7、NOPE_ROPE_BYTES=576、PADDED_SCALE_PER_TOKEN=8；SMALL_SPLIT_MAX_TOKENS=1536（注释：2D tile-split 在 1024 token 实测快 10-16%，2048 打平，更大反而慢）；_nt_bucket 为 nearest-1024（(n+512)//1024，上限 64）作为 autotune key；1D kernel 15 个 config（T_TILE 1..64、num_warps 1..8）对 n>=1536 按 cdiv(n,T_TILE) 启动，每 program 一次 [T_TILE,8,64] fp8 tile load（tile 7 掩码）、一次 8 字节 scale load、exp2(scale-127) 按 scale 槽算一次、rope bf16 原样拷贝；2D split kernel 14 个 config，grid=(cdiv(n,T_TILE),8)，列 0..6 各算一个 64 宽 nope tile、列 7 处理 rope；补位 scale 字节可为垃圾但 tile 7 全掩码不写回。'
- id: indexer-k-store
  kind: code
  section: 索引器 K：k_norm、RoPE、FP8/MXFP4/INT8 与线性行主序
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-indexer-k
  locator: mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:1-420
  note: 'DSV4.1 indexer key 由主 compressor latent 派生：k=k_norm(wk(latent)) 后在第 j 个 group 首 token 位置（compressed_pos=(pos//cr)*cr）做 RoPE，再量化入 paged indexer K cache；只有 group 边界 token (pos+1)%cr==0 且 slot>=0 才写（COMPRESS_RATIO in (1,2)）；QUANT_MODE 0=per-token FP8（power-of-two scale exp2(ceil(log2(absmax/448)))，无 clamp，4 字节 fp32 scale）、1=MXFP4（32 元素一块：16 E2M1 字节 + 1 ue8m0；amax 下限 6*2^-126，ue8m0=clamp(ceil(log2(amax/6))+127,-127..127)）、2=per-token INT8（amax=max(|res|,1e-4)，inv=127/amax，magic 12582912.0 位加后减 0x4B400000 得 RNE，scale=amax/127 4 字节）；k_norm fp32 计算并 bf16 roundtrip；RoPE 前 64 对恒等（cos=1,sin=0）、后 64 维按表旋转，新偶奇值各做 bf16 roundtrip 后 tl.interleave；cos/sin 加载不加 mask（注释：C600-U 上加 mask 慢约 15%），依赖 caller 的位置表覆盖；_fp4_asm_default: MACA 的 triton 3.6.0/maca 3.8.x 无法加载含 cvt.rn.satfinite.e2m1x2 的 kernel image（load_binary 报 device kernel image is invalid），故 "metax" 在 torch.__version__ 时默认软件打包 _fp32x2_to_fp4x2_sw（结果与汇编路径 bit-identical），MCOP_INDEXER_K_FP4_ASM=1|0 可覆盖，_FP4_ASM_DEFAULT 在 import 时解析一次；价值区线性 row-major（注释：MACA gather reader 对所有 block size 选它，另一厂商的 16x16 预排/SHUFFLE 布局本 build 不提供）；TP=8(n>=2048)/4(n>=256)/1，num_warps=1，FP8_MAX=448，CS_ALIGNED=(cos_sin stride%64==0)。'
- id: rope-quant-insert
  kind: code
  section: RoPE 量化写入：584B/576B/512B 三布局
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-rope-insert
  locator: mcoplib/mcoplib/triton_rope_quant_insert_kernel.py:1-347
  note: '按 cache dtype/末维选三布局：uint8 末维 584=paged fp8（576 value=448 nope fp8+128 rope bf16，8 scale=7 ue8m0(8x64 分组)+1 pad 置 0）；int8 末维 576=paged int8（512 value=448 nope 恒等+64 GPT-J 旋转后一起量化，64 scale=16 fp32 每 32 维一个）；bf16/fp8/int8 末维 512=plain [448|64]（bf16 恒等、fp8 用 per-tensor fp8_scale、int8 用 per-token 对称 RNE 写 quant_scale）；paged kernel 也对 group 边界 (pos+1)%cr==0 且 slot>=0 才写；int8 paged 用 tl.extra.cuda.libdevice.round(g*127/amax) 并 clamp；fp8 每组 64 维 amax 下限 1e-4、exponent=ceil(log2(amax/448))、encoded=clamp(exponent+127,0,254/255)（SANITIZE_CACHE_NANS 时 max=254），第 8 个 scale 字节写 0，rope 以 bf16 存 value 字节 [448:576]；BT 表: n<16→1；int8 paged n>=2048→4、>=256→2、否则 1；int8 plain >=256→4 否则 2；其它 bf16/fp8 >=2048→8、>=256→4、否则 2；**不一致**：docstring:244 与注释说 num_warps 固定为 1，但 paged 启动传 num_warps=2（:313）而 plain 传 num_warps=1（:346）；文件顶部固定为 False 的平台布尔常量（:5）传入 SANITIZE_CACHE_NANS（恒定关闭），且 _rope_quant_insert_kernel:65-66 注释提到 groups 14/15 为 provisional（未旋转）。'
- id: dcp-pack-and-peer-merge
  kind: code
  section: DCP 候选打包与四 rank 对等合并
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-pack-dcp
  - sglang-peer-merge
  - sglang-peer-sync
  - sglang-comm
  locator: mcoplib/mcoplib/triton_pack_dcp_topk_candidates.py:1-230
  note: 'pack_dcp_topk_candidates 语义: packed[row,col,0]=valid?logits[row,min(safe+row_start,num_cols-1)]:-inf，packed[row,col,1]=valid? (safe//ci)*(ws*ci)+rank*ci+safe%ci : -1（float 存储）；6 项 C600U 优化: tl.interleave 一次合并写 [R,K,2]（PACKED_PAIR_CONTIG 时）、ROW_FITS（row_starts is None 且 num_cols<=BLOCK 且 topk<=BLOCK）时连续读整行 + tl.gather 寄存器挑分（注释 +19% dense，把 MACA 最弱的分散 gather 变流读）、EVEN_K 去 mask、tile-major grid 让相邻 tile 共享 L2 行、保留 stride 特化、每线程约 128B（注释 MACA 私有内存上限 4KB/thread，过大 tile 会 spill/trap）；_default_config: 行窗 BLOCK 从 256 翻倍到 >=max(num_cols,topk)、warps=max(1,BLOCK//1024) 且 rows<4096 时至少 4；分散回退按 topk%2048/1024/512→2048/1024/512 否则 256，warps=8；peer merge（dcp_peer_merge_maca.py，真实路径 python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py）: world_size==4、bf16、out (B<=64,64,512)、lse fp32 形状 out[:2]、sink.numel()==16、设备名含 "C600"、连续、非 graph capture 分配才启用；MacaRT 用 /opt/maca/lib/libmcruntime.so 把 cuda* 符号换成 mc*；每 rank 分配 1024+2*stride（stride 为 (t*2+n*4+255)//256*256 对齐），双缓冲 addr=base+1024+((ep+1)%2)*S，O bf16 写前 T*2 字节、L fp32 写 addr+T*2；_merge grid (B,16)，按 4 rank 循环取 l 做 max，sink 非有限或 +inf 时退 -inf 并令 denom 从 0 计、输出 0，最终写 OUT[(b*(H//4)+h)*D+d]；原生 barrier dcp_peer_sync_maca.cu: 仅 threadIdx.x==0 执行，epoch=local[0]+1，__threadfence_system 后把 epoch 写到 4 个 rank 的 p[16+rank*32]，再自旋至所有 local[16+i*32]>=epoch，10,000,000 次超时写 error[0]=epoch；launch_peer_ready<<<1,64>>> 返回 mcGetLastError；_native_library_path 用 mxcc -x maca --offload-arch=xcore1610 -O3 -fPIC -shared 编译，按 source+compiler sha256 前 20 hex 缓存（XDG_CACHE_HOME 或 ~/.cache/sglang/dcp_peer_merge），flock 串行；sglang/python/sglang/srt/layers/dcp/comm.py:95-100 受 allow_peer_merge 与 envs.MX_DSV4_DCP_PEER_MERGE.get() 门控，返回 None 时回退 prepare/finish_dcp_merge。'
- id: tricks-and-pitfalls
  kind: code
  section: 技巧与陷阱（Trick 五问）
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - mcoplib-dsv4
  - mcoplib-indexer-k
  - mcoplib-pack-dcp
  - sglang-peer-merge
  locator: mcoplib/mcoplib/triton_dsv4.py:173-176
  note: 'dsv4.py launcher 引用未定义符号是静态可证缺陷；MXFP4 软件打包是为绕过 MACA kernel image 装载失败；1536 是实测 split 拐点而 _nt_bucket 是 autotune key；peer merge 的失败/超时语义（disabled groups、error.item() 仅在非 capture 时检查、capture 中只复用已有 workspace）与 xcore1610 编译目标需上机核对。'
gaps:
- 未在 C500/C550/C600-U 上运行任何本卡 kernel；`mcoplib/mcoplib/triton_dsv4.py:173` 的未定义符号是静态阅读结论，未实际触发（若上游有 monkeypatch/绕行需核对调用方）。
- 路径 `dcp_peer_merge_maca.py` 标为 experimental C600 路径，未实测四 rank IPC、xcore1610 编译产物、peer_ready 自旋超时与 graph capture 行为；`MacaRT` 的 cuda*→mc* 符号映射在 libmcruntime.so 上的导出是否完整未验证。
- 文件 `triton_sglang_score_kernel.py` 的 fast 路径与 `AttnResidual`/`aggregate_stream` 只存在于 docstring，本文件不含实现；其 Triton score/combine 数值与 `_use_fast` 在 MACA 上的判定未测。
- 文件 `triton_rope_quant_insert_kernel.py` 的 paged num_warps=2 与 docstring 的 "固定 1" 矛盾，哪个是实测最优未从源码确认（注释只解释 num_warps=1 最优）。
- 文件 `triton_indexer_k_norm_rope_quant_store_kernel.py` 的 MXFP4 软件打包与汇编路径 bit-identical 只在 [-6,6] 值域声明（`_fp32_to_e2m1_nibble` 注释），未做全值域对拍。
---

# DSA/Indexer KV 量化与 DCP 对等合并：mcoplib 的 DSV4 布局、Indexer K 三模式量化与 SGLang peer merge

## 核心结论与范围

本卡覆盖 DeepSeek Sparse Attention（DSA）相关索引器/KV 量化与 decode context parallel（DCP）管线：`mcoplib@39511c53` 的 `triton_dsv4.py`（索引器 Q RoPE+INT8）、`triton_dsv4_dequantize_k_cache_paged.py`（DSV4 paged KV 反量化）、`triton_indexer_k_norm_rope_quant_store_kernel.py`（索引器 K 的 k_norm+RoPE+量化+分页写）、`triton_rope_quant_insert_kernel.py`（压缩 KV 写入，三布局）、`triton_pack_dcp_topk_candidates.py`（DCP 候选打包）、`triton_sglang_score_kernel.py`（**实为 Kimi-K3 AttnRes，不是 DSA 打分**，见纠偏）；`sglang@1c1ca8ba` 的 `dcp_peer_merge_maca.py`、`dcp_peer_sync_maca.cu` 与 `comm.py` 集成点。关联卡见 [maca-attention-mla-pipelines-and-scheduling](maca-attention-mla-pipelines-and-scheduling.md)、[mcflashmla-sparse-dcp-and-metadata-scheduling](mcflashmla-sparse-dcp-and-metadata-scheduling.md)、[cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。

- **三个 DSV4 布局并存**：DSV4 paged KV 反量化布局是 `448 fp8 nope + 64 bf16 rope = 576 字节 + 7 个 ue8m0 补到 8 字节`（`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:9-19`）；`rope_quant_insert` 的 paged fp8 是 `448 fp8 + 128 rope bf16 = 576 字节 + 8 scale`（共 584 字节/行，`mcoplib/mcoplib/triton_rope_quant_insert_kernel.py:36-38`），paged int8 是 `512 value + 64 scale = 576 字节/行`（`:39-42`）；plain 是 512 宽。三者不能混用。
- **MACA 不能加载含 `cvt.rn.satfinite.e2m1x2` 的 kernel image**：`mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:91-102` 的 `_fp4_asm_default` 在 `metax` 版 torch 下默认走软件打包 `_fp32x2_to_fp4x2_sw`（与汇编路径 bit-identical），可用 `MCOP_INDEXER_K_FP4_ASM=1|0` 覆盖；该选择在 import 时解析一次（`:105-108`）。这是本仓对 MACA 编译器能力最明确的源码级限制声明。
- **DSA 索引器 Q 量化有真实缺陷**：`mcoplib/mcoplib/triton_dsv4.py:173` 写 `kernel = _fused_indexer_q_rope_int8_quant_ntoken_opt_kernel`，但本文件只定义 `_fused_indexer_q_rope_int8_quant_ntoken_kernel`（`:22`）；按静态阅读，调用 `fused_indexer_q_rope_int8_quant` 会抛 `NameError`，除非调用方另做注入（本仓未见）。
- **DCP 有两条不同机制**：`triton_pack_dcp_topk_candidates.py` 把本 rank 的 top-k 候选与全局 token id 打包成 `[R,K,2]` fp32，用 row-window `tl.gather` 与 `tl.interleave` 在 C600U 上避开分散 gather；`dcp_peer_merge_maca.py` 是**实验性 C600 四 rank**合并路径，通过 `libmcruntime.so` 的 IPC 句柄与 `mxcc --offload-arch=xcore1610` 编译的原生 `peer_ready` 自旋 barrier 直接读 peer 的 O/LSE，受 `MX_DSV4_DCP_PEER_MERGE` 环境门控。
- **`triton_sglang_score_kernel.py` 名字误导**：它是 Kimi-K3 Attention Residual 的 score/combine（`_score_kernel`/`_combine_kernel`/`_mix_fused`），不是 DeepSeek DSA indexer 打分；且 docstring 提到的 `AttnResidual`、`aggregate_stream_torch` 与若干旧兼容路径在 259 行固定文件中不存在。

## DSV4 索引器 Q 的 RoPE+INT8 量化管线

`mcoplib/mcoplib/triton_dsv4.py`（共 218 行）：

### Kernel 行为（`:21-146`）

```
HALF_ROT_DIM = 32, NOPE_DIM = 64    # 128 维 = 64 nope + 64 rope（32 对）
tok_offsets = token_block * BLOCK_T + arange(BLOCK_T)   # token_block=program_id(0), head_idx=program_id(1)
pos = load(pos_ptr + tok_offsets)
cos = load(cos_sin_ptr + pos*stride + half_offset)       # [T,32]
sin = load(cos_sin_ptr + pos*stride + half_offset + 32)
x_nope = load(index_q[tok, head, 0:64])
x_even = load(index_q[tok, head, 64 + 2*half_offset])
x_odd  = load(index_q[tok, head, 64 + 2*half_offset + 1])
r_even = x_even*cos - x_odd*sin
r_odd  = x_odd*cos + x_even*sin
r_even = r_even.to(bfloat16).to(float32)                 # bf16 roundtrip
r_odd  = r_odd.to(bfloat16).to(float32)
amax = max(max|abs(x_nope)|, max|abs(r_even)|, max|abs(r_odd)|)   # axis=1，跨 128 维
q_scale = where(amax > 0, amax / 127.0, 1.0)
store out[0:64]     = _quantize_int8(x_nope, q_scale)
store out[64+2i]    = _quantize_int8(r_even, q_scale)
store out[64+2i+1]  = _quantize_int8(r_odd, q_scale)
weight_out = weight * q_scale * weights_scale             # weights_scale = softmax_scale * head_scale
```

- **量化舍入**（`:5-14`）：`_round_half_away_from_zero(x) = where(x>=0, floor(x+0.5), ceil(x-0.5))`；`_quantize_int8` 先除 scale 再四舍五入，随后 `clamp(-127, 127)` 转 int8。注意这是**四舍五入远离零**（round-half-away-from-zero），不是 RNE；与 indexer K 的 magic-number RNE（见下文）和 rope_quant_insert 的 `libdevice.round` 都不保证逐位一致。
- **bf16 roundtrip 的位置**：`r_even/r_odd` 在 int8 量化前被截到 bf16 再回 fp32（`:98-99`），且 **amax 是对 roundtrip 后的值求**（`:101-104`）。因此 q_scale 与量化输入都是 bf16 精度，和“先量化 fp32”不同；`x_nope` 未做 bf16 roundtrip。
- **scale 写入**：`q_scale` 只在 `weight_out` 中乘回（`weight * q_scale * weights_scale`），kernel 没有单独存 q_scale 的缓冲——因为 `weights_scale` 预先乘了 `softmax_scale * head_scale`，反量化时用调整后的 `index_weights_out` 即可还原；调用方不能假设有一个可读的 per-token q_scale 张量。
- **`weights_scale` 的计算**（`:171`）：`float(softmax_scale * head_scale)`，以 Python float 传入 constexpr/参数 `weights_scale: tl.constexpr`——即 softmax_scale/head_scale 变化会触发重新编译（kernel 签名把它声明为 constexpr）。

### Launcher 与缺陷（`:149-218`）

- **形状断言**（`:163-166`）：`assert H == 64`、`assert D == 128`、`assert cos_sin_cache.shape[-1] == 64`；输入先 `contiguous()`；`index_q_int8 = empty_like(index_q, dtype=int8)`、`index_weights_out = empty_like(index_weights, dtype=float32)`。
- **网格选择**（`:174-215`）：`T < 2048` → `grid=(cdiv(T,4), H)`、`BLOCK_T=4`；`T >= 2048` → `grid=(cdiv(T,2), H)`、`BLOCK_T=2`；两者 `num_warps=1`。即小 T 用更宽 token tile（4），大 T 降为 2 以提高 grid 数；注释未在本文件解释阈值来源。
- **缺陷（静态可证）**：`:173` 的 `kernel = _fused_indexer_q_rope_int8_quant_ntoken_opt_kernel` 在本文件、以及 `mcoplib/mcoplib/` 命名下没有定义；实际定义名为 `_fused_indexer_q_rope_int8_quant_ntoken_kernel`（`:22`）。调用该 launcher 会在索引 kernel 时抛 `NameError: name '_fused_indexer_q_rope_int8_quant_ntoken_opt_kernel' is not defined`。若线上运行正常，可能调用方做了符号注入或使用了不同版本的该模块（本卡只对固定 HEAD 负责）。
- **输出契约**：`fused_indexer_q_rope_int8_quant` 返回 `(index_q_int8, index_weights_out)`；`index_q` 的 stride 通过参数传入（非假定连续，但入口做了 `contiguous()`）；`positions` 须为每个 token 的位置，`cos_sin_cache` 为 GPT-J 布局（前 32 cos、后 32 sin，`cos_sin_stride` 参数）。

## DSV4 Paged KV 反量化：448+64 布局与分块 Split

`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py`（302 行）。

### 布局与常量（`:9-32`）

```
# v4 KV cache layout:
#   per-token: 448 fp8 nope + 64 bf16 rope (= 576 contiguous bytes) +
#              7 ue8m0 scales padded to 8 bytes.
#   per-page:  [token 0..P-1 nope+rope (P*576 bytes)] [token 0..P-1 scale (P*8 bytes)]
#              padded up to a multiple of 576.
DIM_NOPE = 448
DIM_ROPE = 64
TILE_SIZE = 64                       # one nope scale tile
NUM_SCALE_TILES = DIM_NOPE // TILE_SIZE   # 7
NOPE_ROPE_BYTES = DIM_NOPE + DIM_ROPE * 2 # 576
PADDED_SCALE_PER_TOKEN = NUM_SCALE_TILES + 1  # 8

SMALL_SPLIT_MAX_TOKENS = 1536
```

- **页内两段**：每页先放 `P * 576` 字节的 nope+rope 数据，再放 `P * 8` 字节的 scale（7 个 ue8m0 + 1 个补位），整页再 pad 到 576 的倍数；`s_offset_bytes = page_size * NOPE_ROPE_BYTES`（`:62`）给出 scale 区起始。注意每 token 的数据区是 576 字节（448 fp8 + 64×2 rope bf16），而 scale 区是 8 字节（7 有效 + 1 补位）；**不要**把 448+64 与 576 混为“448+128”：rope 是 **64 个 bf16**（128 字节）存成 576 字节里的后 128 字节。
- **`_nt_bucket(num_tokens)`**（`:27-32`）：`min((num_tokens + 512) // 1024, 64)`，即最近 1024 取整并封顶 64，用作 autotune 的 `NT_BUCKET` key；注释说明 DSV4 serving 常见 ~3500 与 ~8024 token，按桶调参避免每个精确值重调。
- **`SMALL_SPLIT_MAX_TOKENS = 1536`**（`:21-24` 注释）：2D tile-split kernel 在 1024 token 时实测快 10-16%，2048 打平，更大因 per-program setup 占优而变慢；因此 `<1536` 用 split，`>=1536` 用 1D token-block kernel。1536 是介于 1024 与 2048 之间的折中阈值，不是精确的实测拐点（注释给的是 2048 break-even）。
- **入口**（`:35-108`）：`dequantize_k_cache_paged(quant_k_cache, page_table_1_flattened, page_size, out=None)`；`quant_k_cache` 须连续，`page_table_1_flattened` dtype int32/int64；`quant_k_cache_u8 = quant_k_cache.view(torch.uint8)`；对同一底层字节建三种视图 `buf_fp8 = view(float8_e4m3fn).reshape(-1)`、`buf_bf16 = view(bfloat16).reshape(-1)`、`buf_uint8 = reshape(-1)`（`:64-67`）；`out` 形状 `(num_tokens,1,512)` bf16，可传 `out=` 切片（kernel 用 `out.stride(0)`，`:47-49`）。`num_tokens==0` 直接返回。
- **grid**：`<1536` → `(cdiv(n, T_TILE), 8)` 启动 `_dequantize_k_cache_paged_kernel_split`（`:80-85`）；否则 `(cdiv(n, T_TILE),)` 启动 `_dequantize_k_cache_paged_kernel`（`:86-88`）。

### 1D token-block kernel（`:111-213`）

- **autotune**：15 个配置，`T_TILE ∈ {1,2,4,8,16,32,64}`，`num_warps ∈ {1,2,4,8}`（`:111-130`），key=`["NT_BUCKET"]`。
- **每 program 端到端反量化 `T_TILE` 个连续 token**（`:152-158` 注释）：`locs = page_table[token_ids]`（int64）；`page_byte_base = (locs // PAGE_SIZE) * BYTES_PER_PAGE`；`data_base = page_byte_base + (locs % PAGE_SIZE) * NOPE_ROPE_BYTES`；`scale_base = page_byte_base + S_OFFSET_BYTES + (locs % PAGE_SIZE) * PADDED_SCALE_PER_TOKEN`。
- **scale 读取与 exp2**（`:170-179`）：每 token 一次连续 8 字节 load（`buf_uint8`），`scale_pow2 = exp2(scale_u8.float32 - 127.0)`；注释说明第 8 个 pad 字节可能是垃圾（exp2 甚至可为 inf），但 tile 7 处处被 mask 掉，不会被存储。
- **nope tiles**（`:181-200`）：`tiles = arange(0,8)`、`cols = arange(0,64)`、`tile_ok = (tiles < 7)`；一次 `[T_TILE,8,64]` fp8 load 转 fp32，乘 `scale_pow2[:, :, None]` 转 bf16 存储；tile 7 被 mask 掉。注释（`:154-156`）说 token 数据 64B 对齐让每个 lane 向量化，`exp2` 每 scale 槽只算一次（不是每输出 lane 一次），保持每线程流量 >= 32B。
- **rope 尾部**（`:202-213`）：`rope_offs = arange(0, 64)`；按 `buf_bf16` 指针 `((data_base + 448) // 2)` 计算 bf16 偏移（因为 `buf_bf16` 是 bf16 视图，元素索引为字节/2），load 64 个 bf16 原样写到 `output + out_row + 448`。**没有对 rope 做量化/缩放**，149 个字节以外的 448 nope 才乘 ue8m0 scale。

### 2D split kernel（`:216-302`）

- **autotune**：14 个配置，`T_TILE ∈ {1,2,4,8,16,32,64}`，`num_warps ∈ {1,2,4}`（`:216-234`），key=`["NT_BUCKET"]`。
- **grid**：`(cdiv(n, T_TILE), 8)`；`part = program_id(1)`。`part < 7` 时只算第 `part` 个 64 宽 nope tile：只读该 tile 对应的单个 scale 字节（`:273-289`），`scale_pow2 = exp2(scale_u8 - 127)`，load `[T_TILE,64]` fp8，乘 scale 写回；`part == 7` 时处理 rope 尾（`:290-302`）。
- **为什么 2D 更快**（注释 `:256-261`）：小 batch 时按 token-block 的 1D grid 并行度不足；2D 把每 token 工作拆成 8 个 program，program 数 ×8 填满空闲线程槽；每个 nope program 只读自己的 ue8m0 scale 字节，scale 行在 8 个列 program 间保持 L2 热。代价是同一 token 的 `page_table` 与 `locs` 被 8 个 program 重复计算。

## 索引器 K：k_norm、RoPE、FP8/MXFP4/INT8 与线性行主序

`mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py`（420 行）。

### 语义（docstring `:1-23`）

- DSV4.1 的 index key 从**主 compressor latent** 派生：`k = k_norm(wk(latent))`，在 group 首 token 位置做 RoPE（`compressed_pos = (positions // compress_ratio) * compress_ratio`，`:271`），再 MXFP4/FP8/INT8 量化进 paged indexer K cache；`wk(latent)` 的 GEMM 在 torch 侧，本 kernel 融合剩余 `k_norm → RoPE → quant → paged store`。
- 与旧 v4.0 不同：**没有** compressor state cache 的 per-token pooling；latent 已代表整组，因此只有 group 边界 token `(position + 1) % compress_ratio == 0` 产生 key（`:11-13,254-256`）。`compress_ratio` 只允许 1 或 2（`:153`）。
- 三种量化模式（`QUANT_MODE` constexpr，`:15-22,80-83`）：`0` per-token FP8（e4m3，单个 fp32 2 的幂 scale），`1` MXFP4（每字节 2 个 E2M1 nibble + 每 32 元素 1 个 ue8m0），`2` per-token INT8（整个 128 维头一个块、单个 fp32 scale `amax/127`，4 字节 scale 存在值区之后的 scale 区）。

### Launcher 契约（`:111-219`）

| 项 | 值/断言 |
|---|---|
| 输入 | `k_pre` `[num_tokens,128]` bf16 且 `stride(1)==1`；`positions` int64；`cos_sin_cache` GPT-J（前半 cos 后半 sin）且 `stride(-1)==1`；`rms_norm_weight` `[128]`；`k_cache` uint8 paged `[num_blocks, block_size, row_bytes]` 且 `stride(-1)==1`；`kv_slot_mapping` `[num_tokens]`，`-1` 跳过；`rms_norm_eps` |
| 断言 | `num_tokens <= k_pre.shape[0]`、`<= positions.numel()`；`compress_ratio in (1,2)`；`not (use_int8_cache and use_fp4_cache)`（互斥）；`num_tokens==0` 直接返回 |
| token_stride / scale_dim | int8：`token_stride=128, scale_dim=4`；fp4：`token_stride=64, scale_dim=4`（128/32）；fp8：`token_stride=128, scale_dim=4` |
| TP 选择 | `num_tokens >= 2048 → TP=8`；`>= 256 → TP=4`；否则 `TP=1`（`:185-190`，注释：C600-U 64 lane/warp 下保持每线程 >=32 字节 `k_pre`，小 batch 用 1 token/program 保持 grid 宽度） |
| 其余 launch 参数 | `HEAD_SIZE=128`、`ROPE_HEAD_DIM=64`、`COMPRESS_RATIO`、`TOKEN_STRIDE`、`SCALE_DIM`、`KV_BLOCK_STRIDE=k_cache.stride(0)`、`FP8_MAX=448.0`、`QUANT_MODE`、`FP4_ASM=_FP4_ASM_DEFAULT`、`CS_ALIGNED=(cos_sin_cache.stride(0)%64==0)`、`TP`、`num_warps=1` |

- **价值区布局是线性行主序**（注释 `:176-180`）：`k_cache` 每 block 内值区在前、scale 区在后（docstring `:135-140`）：token `s` of block `b` 的值在 `b*stride0 + s*token_stride`，scale 在 `b*stride0 + block_size*token_stride + s*scale_dim`；`val_ptr`/`scale_ptr` 计算见 `:320-329`。注释明确“MACA gather reader (`cp_gather_indexer_k_quant_cache_triton`) 对所有 block size 选线性行主序；另一厂商的 16x16 预排（SHUFFLE）布局本 build 不提供”。因此任何按 16x16 预排假设写的消费端在该 build 上不成立。
- **`_fp4_asm_default`**（`:91-102`）：若环境变量 `MCOP_INDEXER_K_FP4_ASM` 存在，按其是否 `"1"` 决定；否则 `return "metax" not in torch.__version__.lower()`——**只有 torch 版本串含 "metax" 才用软件打包**；注释说 MACA（triton 3.6.0 / maca 3.8.x）连含 `cvt.rn.satfinite.e2m1x2` 的 kernel image 都无法加载，`load_binary` 报 `"device kernel image is invalid"`。`_FP4_ASM_DEFAULT = _fp4_asm_default()` 在 import 时解析（`:105-108`），注释解释 launcher 在每步 decode 的关键路径上，逐次检测可测出 host 开销。

### Kernel 计算（`:222-420`）

- **token block 与掩码**（`:247-256`）：`tok = pid*TP + arange(TP)`，`tok_valid = tok < num_tokens`；`slots = load(kv_slot_mapping[tok], mask=tok_valid, other=-1)`；`positions = load(positions[tok], mask=tok_valid, other=0)`；`active = tok_valid & (slots >= 0) & ((positions+1)%cr == 0)`。注意 `positions` 的 load 有 mask（越界 token 读 0），但后面 `compressed_pos` 用 `positions` 全向量算；对 `tok_valid` 为假的 lane，`positions=0` 会被用于地址计算但 `active` 为假、所有 store 被掩码（且 cos/sin load 不加 mask，见下）。
- **cos/sin 不加 mask**（`:263-283`）：`compressed_pos = (positions // cr) * cr`；`off = compressed_pos * cos_sin_stride`；`CS_ALIGNED` 时 `off = tl.multiple_of(off, 64)`；两次 32 宽 load（`c_raw` 取 `off + 0..31`，`s_raw` 取 `off + 32..63`）**无 mask**，注释说“mask 会为每个元素加一次 select，在 C600-U 上实测慢约 15%；被跳过 lane 的垃圾会被 store 的 active mask 过滤；caller 必须保证 in-range token 的位置都被表覆盖，越界 token 位置读 0 也是合法位置（表覆盖 0）”。因此 `cos_sin_cache` 至少要覆盖 `compressed_pos` 的范围（含 0），否则越界 lane 也可能越界读表——这是**依赖 caller 契约的未掩码读**。
- **k_norm**（`:285-296`）：`rms_w = load(rms_norm_weight[0:128]).to(fp32)`；`k = load(k_pre[tok, 0:128], mask=active)` fp32；`variance = sum(k*k)/128`；`k = (k * rsqrt(variance + eps) * rms_w).to(bfloat16).to(float32)`——RMSNorm 结果做 **bf16 roundtrip**，与参考模型一致。
- **GPT-J RoPE**（`:298-318`）：`even, odd = tl.split(tl.reshape(k, (TP, 64, 2)))`（`tl.split` 拆最后一维的偶/奇索引）；构造 `cos_all`/`sin_all`：**前 64 对（索引 0..63）的 cos=1、sin=0（恒等），后 64 对（索引 64..127，即 64 个 rope 维）用加载的 c_raw/s_raw**——通过 `tl.join(ones_v, c_raw)` + `tl.permute` 拼成 `[TP,128]` 再 reshape；`new_even = even*cos_all - odd*sin_all`、`new_odd = odd*cos_all + even*sin_all`；`new_even/new_odd` 各做 bf16 roundtrip；`result = tl.interleave(new_even, new_odd)` 还原 `[TP,128]` 交替顺序。常量拼接让整个变换无 gather/select。
- **MXFP4 分支**（`:331-371`）：`N_QUANT_BLOCKS = 128//32 = 4`、`HALF_BLOCK = 16`；`even_2d/odd_2d` reshape 为 `(TP,4,16)`；`amax = max(max|even_2d|, max|odd_2d|, axis=2)`，下限 `6.0 * 2**-126`；`log2_ratio = clamp(ceil(log2(amax / 6.0)), -127, 127)`；`inv_scale = exp2(-log2_ratio)`；`ue8m0 = (log2_ratio + 127).to(uint8)`；`FP4_ASM` 为真用 `_fp32x2_to_fp4x2`（内联汇编 `cvt.rn.satfinite.e2m1x2.f32 tmp, $1, $2` 再 `cvt.u32.u8`，注意 `$1` 是高 nibble、`$2` 是低 nibble），否则 `_fp32x2_to_fp4x2_sw`（`_fp32_to_e2m1_nibble` 按边界 `[0.25,0.75,1.25,1.75,2.5,3.5,5.0]` 的 `tl.where` 链实现 RNE，注释称在 `[-6,6]` 上与汇编 bit-identical）；`packed_flat = reshape(packed, (TP,64))` 写入 value（`TOKEN_STRIDE=64`）、`ue8m0` 写入 scale（`SCALE_DIM=4`）。
- **FP8 分支**（`:372-395`）：`INV_FP8_MAX = 1/448`；`absmax = max(max|result|, 1e-4)`；`exponent = ceil(log2(absmax * INV_FP8_MAX))`；`inv_scale = exp2(-exponent)`——注释说明 `inv_scale` 是精确 2 的幂，乘积精确且 `|result*inv_scale| <= 448` 由构造保证，**无需 clamp**；`x_uint8 = (result*inv_scale).to(float8e4nv).to(uint8, bitcast)`；`scale_bits = exp2(exponent).to(uint32, bitcast)` 按 4 字节小端拆 `(scale_bits >> (8*arange(4))) & 0xFF` 写入 scale。
- **INT8 分支**（`:396-420`）：`amax = max(max|result|, 1e-4)`；`inv_scale = 127.0 / amax`；`qf = result * inv_scale`；`qi = (qf + 12582912.0).to(uint32, bitcast) - 0x4B400000`（`_RNE_MAGIC=12582912.0=1.5*2**23`、`_RNE_MAGIC_BITS=0x4B400000`）；`q = qi.to(int8)`；`codes = q.to(uint8, bitcast)`；`scale_bits = (amax/127.0).to(uint32, bitcast)` 拆 4 字节写入 scale（`:407-410`）。注释（`:401-403`）说对 `|qf| < 2**22`（此处恒成立）该位法恢复补码。
- **显著差异**：INT8/FP8 是 `scale = amax/127` 或 `2^exponent`（正 scale），不同于 `triton_dsv4.py` 的 `amax/127` 且 bf16 roundtrip 输入；FP8 用 2 的幂 scale 而非 amax/448（ross 舍入误差不同），MXFP4 的 ue8m0 是 `2^ceil(log2(amax/6))` 而非 `amax/6`。

## RoPE 量化写入：584B/576B/512B 三布局

`mcoplib/mcoplib/triton_rope_quant_insert_kernel.py`（347 行）。

### 三布局（docstring `:29-42,223-246`）

| cache | 末维 | 每 token 字节 | 组成 |
|---|---|---|---|
| `uint8` paged fp8 | 584 | 584 | 576 value（448 nope fp8 + 128 rope bf16）+ 8 scale（7 个 UE8M0，每 8×64 组一个，覆盖 448 nope 维；第 8 个 pad 写 0） |
| `int8` paged int8 | 576 | 576 | 512 value（完整 GPT-J 旋转行量化：448 nope 恒等 + 64 rope 旋转，一起量化）+ 64 scale（16 个 fp32，每 32 维一个；groups 0..13 来自 noPE、14..15 来自旋转尾） |
| `bfloat16` / `float8_e4m3fn` / `int8` plain | 512 | — | `[448 NoPE | 64 RoPE]`；bf16 恒等、fp8 用 per-tensor `fp8_scale`、int8 用 per-token 对称 RNE 且把 per-token scale 写入 `quant_scale`（`[num_tokens]` fp32） |

- **paged 结构**（`:113-114, 62-64`）：值区在前、scale 区在后：`values = page + slot_in*576`、`scales = page + CACHE_BLOCK*576 + slot_in*8`（fp8）；int8 是 `slot_in*512`、`CACHE_BLOCK*512 + slot_in*64`（`:63-64`）。即同一 page 的 scale 区从 `CACHE_BLOCK * value_bytes` 开始。
- **分派**（`:263-266, 294-347`）：`is_paged = (dtype==uint8) or (dtype==int8 and shape[-1] in (576,584))`；`is_int8 = dtype==int8`。**注意** plain fp8 是 `float8_e4m3fn`（不是 uint8），plain int8 末维 512 因此不与 paged int8 混淆（`:294-295`）。paged 时 `quant_type = FP8 if dtype==uint8 else INT8` 并断言末维 584/576；plain 时按 dtype 选 FP8/INT8/BF16 并断言末维 512。
- **`BT`（每 program token 数）**（`:268-290`）：

```
def _bt(n, int8, paged):
  if n < 16: return 1
  if int8:
    if paged:
      if n >= 2048: return 4
      if n >= 256:  return 2
      return 1
    return 4 if n >= 256 else 2
  # bf16 / fp8
  if n >= 2048: return 8
  if n >= 256:  return 4
  return 2
```

- **为什么 int8 的 BT 更小**（注释 `:256-262, 274-277`）：每多一行多 512 个 live fp32 寄存器；paged int8 的 per-token 全行 reduction + `libdevice.round` 在 BT=4 达寄存器峰值（实测 443 GB/s），过 BT=4 就 spill（BT=8=343 GB/s、BT=16=204 GB/s），小 T 保持窄；C600-U 每线程 255 寄存器。bf16/fp8 是合并流式读写，容忍更宽 tile（BT=8）。
- **paged kernel 逻辑**（`:13-131`）：`valid = m & (slot >= 0) & ((position+1)%COMPRESS_RATIO == 0)`——同样只在 group 边界写；`cos_sin` 偏移用 `position // COMPRESS_RATIO * COMPRESS_RATIO`（group 首 token 位置，`:78,104`）；fp8 分支对前 448 维按 `(BT,8,64)` reshape 求每 64 维 amax 下限 1e-4，`exponent=ceil(log2(amax/448))`，`scaled = quant * exp2(-exponent)`（精确 2 的幂），`clamp(-448,448).to(float8e4nv)`；`max_encoded = 254 if SANITIZE_CACHE_NANS else 255`，`encoded = clamp(exponent+127, 0, max_encoded)` 写 7 个字节，第 8 字节写 0（`:122-128`）；rope 尾 64 维做 GPT-J 旋转后在 fp8 模式以 bf16 存到 value 字节 `[448:576]`（`:129-131`）。int8 分支把整行 reshape `(BT,16,32)`，`amaxN` 下限 1e-4、`scaleN=amaxN/127`，`qN = tl.extra.cuda.libdevice.round(g16 * 127/amaxN)`、clamp `[-127,127]` 转 int8 写 448 字节（groups 0..13），rope 尾 64 维 GPT-J 旋转后单独 `(BT,2,32)` 量化写 64 字节（groups 14/15），16 个 fp32 scale 连续写到 scale 区（`:61-97`）。
- **plain kernel 逻辑**（`:134-210`）：int8 分支把整行 512 维（nope 恒等 + rope 旋转）一起求 amax、`scale=amax/127`、`libdevice.round`、clamp、写 512 int8，per-token scale 写 `quant_scale[rows]`（`:175-190`）；fp8 分支用 per-tensor `fp8_scale` 的倒数（`inv = 1.0 / load(fp8_scale)`）缩放 448 nope + 64 rope 并转 `float8e4nv`（`:200-205`）；bf16 分支把 nope 原样 bf16、rope 旋转后 bf16 写回（`:206-210`）。plain int8 用 `pair = arange(0,256) - 224`、`tl.maximum(pair, 0)` 使前 224 对（448 维）cos=1、sin=0，后 32 对（64 维）旋转（`:179-183`）——与 paged fp8 的“前 64 对恒等、后 64 对旋转”在维度切分上不同（448/64 切分）。
- **`SANITIZE_CACHE_NANS` 恒关闭**：文件顶部有一个固定为 `False` 的布尔常量（`:5`，其它厂商平台开关），launcher 启动时把它作为 `SANITIZE_CACHE_NANS` 传入（`:310`），因此 `rot = where(rot==rot, rot, 0)` 的 NaN 清洗分支（`:82-83,108-109`）在本固定 HEAD 恒不启用。
- **矛盾点（必须注意）**：docstring `:244-246` 说 `num_warps` 固定为 1（“extra warps only add store-unit contention (measured monotonic slowdown)”），注释 `:261-262` 重申“num_warps=1 is optimal everywhere”；但 paged 启动实际传 `num_warps=2`（`:313`），plain 启动传 `num_warps=1`（`:346`）。即 **paged 路径实际是 2 warps**，与文档冲突；本卡只记录该事实，不推断哪个更优（需上机 A/B）。
- **`COS_STRIDE`/`CACHE_STRIDE`/`CACHE_BLOCK`**：`CACHE_BLOCK = kv_cache.shape[1]`（每 page 行数），`CACHE_STRIDE = kv_cache.stride(0)`，`COS_STRIDE = cos_sin_cache.stride(0)`；`COMPRESS_RATIO in (1,2)` 断言；`latent` 须 `[N,512]` bf16 且连续；`num_tokens <= min(latent.shape[0], positions.numel())`。

## DCP 候选打包与四 rank 对等合并

### `pack_dcp_topk_candidates`（`mcoplib/mcoplib/triton_pack_dcp_topk_candidates.py`）

- **语义**（`:7-16`）：对每个候选 `(row, col)`，`col < topk`：`local_idx = topk_indices[row,col]`（int32，`-1` 填充）；`valid = local_idx >= 0`；`safe = max(local_idx,0)`；`score_col = min(safe + row_start(row), num_cols - 1)`；`score = valid ? logits[row,score_col] : -inf`；`global_id = valid ? (safe // ci) * (ws * ci) + rank * ci + safe % ci : -1`；`packed[row,col,0]=score`（fp32）、`packed[row,col,1]=float(global_id)`（fp32）。这是 DCP 稀疏索引器合并的 `[R,K,2]` 打包，与 `vLLM 0.30.0` 的参考 kernel bit-compatible（`:2-5`）。
- **六项 C600U 优化**（`:18-37`）：（1）`PACKED_PAIR_CONTIG`（`packed.stride(2)==1` 且 `stride(1)==2`）时用 `tl.interleave(score, global_id)` 一次合并写，取代参考的两次 stride-2 fp32 store（不能向量化）；（2）`ROW_FITS` 行窗 gather：`row_starts is None` 且 `num_cols <= BLOCK` 且 `topk <= BLOCK` 时一次连续读整行 `logits[row, 0:BLOCK]`，再用 `tl.gather(row_vals, gidx, 0)` 在寄存器级挑分——注释把 MACA 最弱的分散 gather 变成“纯流读 + 寄存器 shuffle”，dense 形状 +19%；（3）`EVEN_K`（`topk % BLOCK == 0`，生产 topk ∈ {512,1024,2048}）时省去尾部 mask；（4）tile-major grid：`grid=(cdiv(topk,BLOCK), num_rows)`，同一行的 tile 在 launch 顺序上相邻，共享该行 logits 的 L2 行；（5）保留 stride 参数以利用 Triton 默认特化（单位 stride 折叠、可整除提示向量化），参考 kernel 则关闭特化以限制重编译；（6）launch 配置让行窗约保持 128B/thread（注释：MACA 私有内存上限 4KB/thread，更大 tile 会 spill 并 trap）。
- **配置**（`:147-171`）：行窗路径（`not has_row_starts and num_cols <= 8192 and topk <= 8192`）`block=256` 翻倍直到 `>= max(num_cols, topk)`；`warps = max(1, block//1024)`，`num_rows < 4096` 时 `warps = max(warps, 4)`。分散回退按 `topk % 2048/1024/512` 选 `BLOCK=2048/1024/512`，否则 256，`num_warps=8`（注释：每线程 8 候选、8 warps）。
- **wrapper**（`:174-230`）：`num_rows==0 or topk==0` 直接返回；`row_starts is None` 时把 `topk_indices` 作为哑指针传入（保持 kernel 签名统一）；`ROW_FITS` 与 `PACKED_PAIR_CONTIG` 是 constexpr，形状/布局变化触发重编译；`EVEN_K = (topk % block_size == 0)`。注意 `ROW_FITS` 的写法隐含 `row_start==0`（无 varlen），因此 varlen 打包行永远走分散路径。

### `dcp_peer_merge_maca.py`（`sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py`）

> 路径说明：`sglang@1c1ca8ba` 中该文件的实际路径为 `python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py`（169 行），其 docstring `:1` 标注“Experimental MACA C600 peer merge; disabled unless explicitly requested”。

- **门控与上限**（`:6-9,131-169`）：`_MAX_ROWS=64`、`_MAX_WORKSPACES_PER_GROUP=8`、`_MAX_BYTES_PER_GROUP=64*1024*1024`（原始 IPC 分配在 torch 缓存分配器之外，必须限额）。`try_peer_merge(out,lse,group,sink,output_dtype)` 仅当以下全部成立才继续：`group.world_size == 4`、`out.dtype == bf16`、`output_dtype == bf16`、`out.ndim==3`、`0 < out.shape[0] <= 64`、`tuple(out.shape[1:])==(64,512)`、`lse.dtype==fp32`、`tuple(lse.shape)==tuple(out.shape[:2])`、`sink is not None and sink.numel()==16`、`'C600' in torch.cuda.get_device_name(out.device)`；否则返回 `None`（调用方回退）。还要求 `out`/`lse` 连续。`sglang/python/sglang/srt/layers/dcp/comm.py:85-100` 的门控是 `allow_peer_merge and envs.MX_DSV4_DCP_PEER_MERGE.get()`，返回 `None` 时走 `prepare_dcp_merge`/`finish_dcp_merge` 的标准 merge 路径。
- **graph capture 与失败处理**（`:143-164`）：`key=(id(group), shape, device)`；缓存命中直接复用；未命中时若 `torch.cuda.is_current_stream_capturing()` 则返回 `None`（**捕获期间绝不分配或跑 CPU collective**，已存在的 workspace 保留以便已捕获指针有效）。首次创建前用 `dist.all_gather_object` 在所有 rank 上汇总 `eligible`（`len(owned) < 8` 且总字节 `+ needed <= 64 MiB`；`needed = 1024 + 2*((out.numel()*2 + lse.numel()*4 + 255)//256)*256`），任一 rank 不满足则把 `group_key` 加入 `_DISABLED_GROUPS` 并返回 `None`；`PeerMerge` 构造抛 `_PeerWorkspaceUnavailable` 时也禁用该 group 并打 warning。`__call__` 后若非 capture 且 `workspace.error.item()` 非零则抛 `RuntimeError('DCP peer synchronization timed out')`——capture 期间不读 error（避免同步）。
- **MacaRT 符号映射**（`:14-28`）：继承 SGLang 的 `CudaRTLibrary`，`__init__` 打开 `/opt/maca/lib/libmcruntime.so`，遍历 `exported_functions`，把每个 `cuda*` 名字替换为 `mc*`（`spec.name.replace('cuda','mc',1)`）取符号；`cudaIpcGetMemHandle`/`cudaIpcOpenMemHandle` 的 argtypes 用自定义 `MacaHandle`（`ctypes.c_uint64*10`）与 `c_void_p`/`c_uint` 修正。close 时调 `mcIpcCloseMemHandle`（`:101-103`）。即 MACA 运行时以 `mc*` 名导出相同语义的 IPC 接口。
- **workspace 布局**（`:56-98`）：`assert self.h==64 and self.d==512 and out.is_contiguous() and lse.is_contiguous()`；`t = out.numel()`、`n = lse.numel()`；`stride = ((t*2 + n*4 + 255)//256)*256`（向上 256 字节对齐）；`allocation_bytes = 1024 + 2*stride`（1024 字节头部 + 两份缓冲）。分配 `table`（4 个 int64 指针）、`error`（1 个 int32）、`result`（`(B,16,512)` bf16，`H//4=16` 个头 per rank）与 `cudaMalloc(allocation_bytes)` 并 `cudaMemset` 清零；任何 rank 分配失败时用 `all_gather_object` 收集后统一释放并抛 `_PeerWorkspaceUnavailable`。成功后 `cudaIpcGetMemHandle` 交换 4 个 handle，`cudaIpcOpenMemHandle` 打开 peer 指针组成 `table`；`args=(rank, stride, t, n, 1024)`；预热 `_pack` 与 `_merge`（`warmup`）与原生 `launch_peer_ready`。
- **`_pack` kernel**（`:31-37`）：`base = load(P + R)`（`P` 是 table，`R=rank` 给出本 rank 的 base 指针）；`ep = load(base, volatile=True)` 读 epoch（int32）；`addr = base + 1024 + ((ep + 1) % 2) * S`（**写到下一 epoch 的双缓冲槽**）；`i = program_id(0)*K + arange(0,K)`；把 `O[i]`（bf16，`i<T` mask）写 `addr`、把 `L[i]`（fp32，`i<N` mask）写 `addr + T*2`。grid `(cdiv(t, 1024),)`，`K` 是 `1024`（`:88,95` 的 `grid=(cdiv(self.t,1024),)` 与 `_pack.warmup(..., grid=(triton.cdiv(self.t,1024),))` 对应 `K` 由 Triton grid 推导，非显式传参——实际 `K` 是通过 `tl.program_id` 块宽与 `grid` 配合，本卡只确认 grid 与双缓冲偏移）。
- **`_merge` kernel**（`:38-55`）：`b=program_id(0)`、`h=program_id(1)`（`H=64`，grid `(b,16)`，每 program 处理 `H//4=16` 个头中的一个与 `D=512` 全宽）、`d=arange(0,D)`；本 rank epoch `ep` 决定 `slot = ep % 2`；`sink = load(SINK+h)`（fp32），`bad = (sink!=sink) | (sink==+inf)`（NaN 或 +inf 视为无效），初始 `m = where(bad, -inf, sink)`；对 4 个 rank 循环（`tl.static_range(4)`）读 `L` 的 `(b*H + R*(H//4) + h)` 位置（第 `R` 个 rank 的第 `h` 个头），非有限值夹成 `-inf`，`m = max(m, l)`；然后 `m = where(m == -inf, 0, m)`；`denom = where(bad, 0, exp(sink - m))`，再循环 4 个 rank：`w = exp(l - m)`、`denom += w`、`v = load(O 的 (b*H+R*(H//4)+h)*D + d)`（bf16→fp32），非有限夹 0，`acc += v*w`；输出 `result = where(bad, 0, acc / where(denom>0, denom, 1))` 写到 `OUT[(b*(H//4) + h)*D + d]`。注意输出布局把 64 头重排为 `16`（`H//4`）组——每个 rank 的 `_merge` 只负责自己那 16 个头，但输出索引 `b*(H//4)+h` **没有加上 `R*(H//4)`**：即每个 rank 的输出张量 `(B,16,512)` 都写到同一局部位置，由各 rank 分别负责 `h` 属于自己的头吗？——实际 `h` 是 `program_id(1)` 取 `0..15`，而读取 `l`/`v` 时用 `R*(H//4)+h` 遍历 4 个 rank 的 16 个头，因此每个 program 合并的是“全局第 `h` 个头在 4 个 rank 的分片”，输出 `result[b, h]` 是该全局头的合并结果；`h` 遍历 `0..15` 只覆盖 16 个头，**不是 64 个**。这是本文件按 16 头（`H//4`）组织输出而 `out.shape[1]=64`、`sink.numel()==16` 的约定：`try_peer_merge` 的 `sink.numel()==16` 与 `_merge` grid `(b,16)` 暗示它只合并 16 个头（或调用方把每个 rank 的局部头重新编号为 0..15）。**这是一个需要上机核对的语义不确定点**：本卡只确认 `result` 形状 `(b,16,512)`、`grid=(b,16)`、`sink` 长 16，无法从注释确定与 64 头输出的映射。
- **原生 `peer_ready`**（`sglang/python/sglang/kernels/jit/csrc/deepseek_v4/dcp_peer_sync_maca.cu:1-24`）：只 `threadIdx.x == 0` 执行；`local = (volatile int*)table[rank]`；`epoch = local[0] + 1`；`__threadfence_system()` 后把 `epoch` 写到 4 个 rank 的 `p[16 + rank*32]`；`local[0] = epoch`；再做 `__threadfence_system()`；自旋 `count < 10000000` 直到所有 `local[16 + i*32] >= epoch`，循环内每轮 `__threadfence_system()`；结束时若 `count == 10000000` 则 `error[0] = epoch`。`launch_peer_ready(table, rank, error, stream)` 以 `peer_ready<<<1,64,0,(mcStream_t)stream>>>` 启动并返回 `mcGetLastError()`。注意 flags 在每 rank 的 `16 + rank*32` 偏移（`int` 索引；table 的 `base+1024` 区域之前 1024 字节头部里有 epoch 与 flags），`table` 是 4 个 int64 指针数组。
- **原生库编译**（`:106-127`）：源码 `sglang/python/sglang/kernels/jit/csrc/deepseek_v4/dcp_peer_sync_maca.cu`（相对 `dcp_peer_merge_maca.py` 上两级 + `sglang/python/sglang/kernels/jit/csrc/deepseek_v4/dcp_peer_sync_maca.cu`），编译器固定 `/opt/maca/mxgpu_llvm/bin/mxcc`；命令 `mxcc -x maca --offload-arch=xcore1610 -O3 -fPIC -shared <src> -I/opt/maca/include -L/opt/maca/lib -lmcruntime -o <tmp>`；缓存键 `sha256(source_bytes + str(compiler.resolve()).encode()).hexdigest()[:20]`，缓存目录 `XDG_CACHE_HOME` 或 `~/.cache/sglang/dcp_peer_merge/<digest>`，`fcntl.flock(build.lock, LOCK_EX)` 串行编译，`os.replace` 原子落盘。**注意 `--offload-arch=xcore1610`**：这是 xcore16 代际目标，与本卡其它 xcore1000/xcore1500 目录不同，且注释称“Compile the validated C600 barrier once, before any graph capture”；xcore1610 与 C600 的对应关系需以设备实测为准。

## 技巧与陷阱（Trick 五问）

| 技巧 | ① 收益 | ② 代价 | ③ 数学/精度 | ④ 何时变负 | ⑤ 作用层级 |
|---|---|---|---|---|---|
| DSV4 索引器 Q：融合 RoPE + INT8 量化 + weight 缩放（单 kernel） | 一次读 `index_q`、一次写 `int8`，省去中间 fp32 张量；`weights_out` 吸收 `q_scale*softmax_scale*head_scale` | `H` 固定 64、`D` 固定 128、`cos_sin` 末维 64；`weights_scale` 是 constexpr（换 scale 要重编译）；**launcher:173 引用未定义符号**导致 `NameError` | 四舍五入远离零 `_round_half_away_from_zero`；旋转后 bf16 roundtrip 再求 amax、`q_scale=amax/127`；`weight_out=weight*q_scale*(softmax_scale*head_scale)` | T<2048 用 BLOCK_T=4、大 T 用 2（grid 变宽但每 program 工作减半）；一旦调用即 `NameError`（除非外部注入） | kernel + host |
| DSV4 paged 反量化：448 fp8+64 bf16 rope+7 ue8m0（补 8），1536 token 阈值 2D split | 1D 路径一次 8 字节 scale load、按 scale 槽 exp2 一次、tile 7 掩码；小 batch 2D 8 列 × token 块把程序数 ×8（1024 token 实测 +10-16%） | 2D 重复计算 page_table/locs 8 次；页内与页间两段式布局、每页 pad 到 576 倍数；autotune 15/14 个配置 + NT_BUCKET key | `exp2(scale_u8 - 127)` = 2^(ue8m0-127)；rope 原样 bf16；pad 字节可为垃圾但被 mask | 1536 是 1024 与 2048 break-even 的折中（注释实测在 1024 快、2048 平、更大慢）；若 num_tokens 恰好跨桶边界（如 1536）会触发 autotune 重选/重调；page 数据未按 64B 对齐时向量化假设失效 | kernel + host |
| Indexer K：k_norm+RoPE+FP8/MXFP4/INT8+paged store 融合；MACA 软件 MXFP4 打包 | 单 kernel 完成 4 步；FP8 用 2 的幂 scale 保证无 clamp；MXFP4 软件 `_fp32_to_e2m1_nibble` 绕开 MACA 无法加载 `cvt.rn.satfinite.e2m1x2` kernel image；`_FP4_ASM_DEFAULT` import 时解析一次避免每步 host 开销 | 仅 group 边界写；cos/sin **不加 mask**（注释 C600-U 慢 15%，依赖位置表覆盖 0 与全部 compressed_pos）；`FP4_ASM` 是 constexpr，环境变量在 import 后改无效（需重启进程或改 `_FP4_ASM_DEFAULT`）；TP 仅 1/4/8、num_warps=1 | INT8 magic `+12582912.0` 后位减 `0x4B400000` 得 RNE；MXFP4 ue8m0=`clamp(ceil(log2(amax/6)),-127,127)`+127，amax 下限 `6*2^-126`，软件 nibble 边界 `[0.25,0.75,1.25,1.75,2.5,3.5,5.0]`（注释称 [-6,6] 与汇编 bit-identical）；FP8 `scale=2^ceil(log2(absmax/448))`，absmax 下限 1e-4 | 若 `torch.__version__` 不含 "metax" 而实际在 MACA 上跑，`FP4_ASM` 默认 True，会在 `load_binary` 报 device kernel image invalid（除非设 `MCOP_INDEXER_K_FP4_ASM=0`）；位置表未覆盖 `compressed_pos` 时无 mask 读会越界；`compress_ratio` 只能 1/2 | kernel + host（import 期决策） |
| rope_quant_insert：BT 表 + 三布局统一 launcher | 按 dtype/末维自动选 paged/plain；int8 用 `libdevice.round` RNE；fp8 用 `exp2(-exponent)` 精确 2 的幂；int8 paged 把 groups 14/15 留给旋转尾 | docstring 说 `num_warps=1` 但 paged 实际 `num_warps=2`；顶部平台布尔常量恒为 False 使 NaN sanitize 恒关；BT 由寄存器压力决定（paged int8 BT<=4）；只支持 cr∈{1,2} | fp8 每 8×64 组一个 ue8m0；int8 每 32 维一个 fp32 scale（16 个）；plain int8 整行 512 一个 scale；`libdevice.round` 为 RNE | paged int8 BT=8 起 spill（注释实测 343→204 GB/s）；plain fp8 只有 per-tensor `fp8_scale`（不是 per-group）；`SANITIZE_CACHE_NANS` 关闭时 NaN 输入会写进 cache（`rot == rot` 分支不执行） | kernel + host |
| DCP 候选打包：`tl.interleave` 合并写 + `ROW_FITS` 行窗 `tl.gather` | 一次合并写 `[R,K,2]`；行窗把分散 gather 变流读 + 寄存器 gather（dense +19%）；EVEN_K 去 mask；tile-major 提升 L2 复用 | 仅当 `PACKED_PAIR_CONTIG`/`ROW_FITS` 条件成立；行窗要求 `row_starts is None`、`num_cols<=BLOCK`、`topk<=BLOCK`；`_default_config` 的 `block` 翻倍到 >=8192 时 warps 随 block 增；注释 MACA 私有内存上限 4KB/thread（约 128B/thread 窗口） | `global_id=(safe//ci)*(ws*ci)+rank*ci+safe%ci`；无效候选 `score=-inf`、`global_id=-1`（转 fp32）；`tl.gather(row_vals, gidx, 0)` 与分散读语义一致（`gidx` clamp 到 `num_cols-1`） | 行窗 `BLOCK` 过大时寄存器/私有内存溢出（注释说 spill 并 trap）；`topk` 不是 512/1024/2048 倍数时分散回退 BLOCK=256、warps=8；`row_starts` 非空（varlen）永远走分散 gather，失去 +19% 收益 | kernel + host |
| C600 四 rank peer merge：IPC 双缓冲 + 原生 `peer_ready` 自旋 + `_merge` 单 kernel | 绕过 NCCL/RDMA：每 rank 直接读 4 个 peer 的 O/LSE 做在线 softmax 合并，一次 launch；双缓冲（`(ep+1)%2`）避免写读竞争；仅 4×16 头输出 | experimental；需 world_size==4、bf16、B<=64、H=64、D=512、lse fp32、sink 16、设备名含 "C600"；原始 `cudaMalloc` 在 torch 分配器外，8 workspace/64MiB 限额；编译固定 `mxcc --offload-arch=xcore1610`；不在 graph capture 内分配/集合通信 | `m=max(sink,l_0..l_3)`，`denom=exp(sink-m)+Σexp(l_i-m)`，`acc=Σv_i exp(l_i-m)`，非有限 sink/值退化为 0；`_merge` 仅 16 个头（`H//4`）写在 `(b,16,512)` 输出——与 64 头 `out` 的映射需核对 | 任何 rank 分配失败/超限 → 全组禁用回退标准 merge；capture 时首次见形状返回 None；`error[0]` 仅在非 capture 时检查，capture 期间超时会被吞掉；`--offload-arch=xcore1610` 若不在目标设备支持集合会编译/运行失败；文档路径与 assignment 不一致（实际 `kernels/ops/attention/`） | host + Triton + 原生 CUDA-like kernel |

## 纠偏与适用边界

1. **`triton_sglang_score_kernel.py` 不是 DSA indexer 打分**：该文件（`mcoplib/mcoplib/triton_sglang_score_kernel.py`，259 行）的头部注释是“Kimi-K3 Attention Residual: snapshot bank + aggregation”（`:1-17`），实际定义 `_score_kernel`（`:68-138`，autotune 15 个 `BLOCK_H`/`num_warps` 配置，key=`NVB`，每 token 一个 CTA，`[MAXR,BLOCK_H]` 寄存器 tile 复用 `cw`）、`_combine_kernel`（`:140-195`，softmax over `NVB+1` 行，`NVB` constexpr 展开循环）、`_mix_fused`（`:197-259`，`_BLOCK_H=1024`、`_MAX_ROWS=16`、score grid `(T,)`、combine grid `(T, H//1024)`、`num_warps=4`）。常量 `_SCORE_BLOCK_H=256`（`:30`）注释写“C600-U tuned: NW=2, BH=256”，但 `_mix_fused` 调 `_score_kernel` 时未传 `BLOCK_H`（由 autotune 选）；`_score_kernel` 的 docstring 说明原始 `(token,row)` 网格每行重读 `cw[H]` 成为 L2 瓶颈（bf16 行可到 ~1.2 TB/s，加 fp32 `cw` 减半），因此改成每 token 一个 CTA、每 BLOCK_H 块只 load 一次 `cw` 复用给所有行。`AttnResidual` 类、`aggregate_stream_torch`、fast TMA 内核与非 MACA 路径在本固定文件内均**不存在**；`_use_fast`（`:37-46`）以 `torch.cuda.get_device_capability()[0] >= 10 and hidden_size == 7168` 判 fast，但 fast kernel 不在本文件——在 MACA 上这个判定可能为真（major==10）却无 fast kernel，需要调用方另找实现。不要把本文件当作 DSA 打分/索引器 kernel；也不能把其 docstring 的其它后端描述当作 MACA 能力。
2. **`mcoplib/mcoplib/triton_dsv4.py:173` 是未定义符号**：`kernel = _fused_indexer_q_rope_int8_quant_ntoken_opt_kernel` 与定义名 `_fused_indexer_q_rope_int8_quant_ntoken_kernel`（`:22`）不一致；这是静态可证的 `NameError`，不是“opt 变体被隐藏定义”。若需要运行该路径，必须先把 launcher 指向已定义 kernel（或恢复缺失的 opt kernel）。
3. **三套“DSV4/MLA”字节布局不可互换**：
   - `triton_dsv4_dequantize_k_cache_paged.py`：448 fp8 + 64 bf16 rope = 576 数据字节 + **7** 个 ue8m0 补 **8** 字节 scale；页内 `[P*576 数据][P*8 scale]` pad 到 576 倍数。
   - `triton_rope_quant_insert_kernel.py` paged fp8（uint8 末维 **584**）：576 value（448 nope fp8 + 128 rope bf16）+ **8** scale 字节（7 有效 + 1 pad 写 0）。
   - 同文件 paged int8（int8 末维 **576**）：512 value + 64 scale（16 fp32）；plain 末维 **512**。
   - `triton_indexer_k_norm_rope_quant_store_kernel.py`：索引器 K 自己的 values-then-scales 布局（FP8 128 值 + 4 scale；MXFP4 64 值 + 4 scale；INT8 128 值 + 4 scale），与 KV cache 的 584/576/512 都不是同一格式。**同名“576”在 DSV4 KV（448+64 bf16）与 paged int8（512+64 scale）之间含义不同。**
4. **MACA 的 MXFP4 决定性事实**：`_fp4_asm_default` 返回 `"metax" not in torch.__version__.lower()`；MACA 上 `cvt.rn.satfinite.e2m1x2` 会让 kernel image 加载失败（`load_binary` 报 `device kernel image is invalid`，`:94-98` 注释）。这是“编译器/运行时不能加载该指令”的限制声明，不是“指令结果不同”；软件打包 `_fp32_to_e2m1_nibble` 的 bit-identical 只在 `[-6,6]` 声明（`:51-66` 注释）。`FP4_ASM` 是 constexpr，环境变量必须在 import 前设置；import 后修改 `os.environ` 不会生效（`_FP4_ASM_DEFAULT` 已缓存，`:105-108`）。
5. **DCP peer merge 的 `_merge` 头数不确定**：`_merge` grid `(b,16)`、输出 `result (b,16,512)`、`sink.numel()==16`、`PeerMerge` 断言 `self.h==64` 但 `result` 只分配 `(b,16,512)`；`_merge` 里 `h` 只取 `0..15`，读 L/O 的 `(b*H + R*(H//4) + h)*D` 偏移（`H=64, H//4=16`），即把 4 个 rank 各自的第 `h` 个头合并到输出的第 `h` 个头。这看起来是“每 rank 负责 16 个全局头”的约定，但 `out.shape[1]==64` 的 64 个头如何映射到这 16 个头，源码没有注释；**不要据此断言 64 头完整合并**。另外 `_merge` 的 `for i in tl.static_range(4)` 硬编码 4 rank，与 `group.world_size==4` 一致。
6. **`_pack`/`_merge` 的 `K` 与 `T`/`N` 语义**：`PeerMerge.args=(rank, stride, t, n, 1024)`，顺序对应 `_pack(P,O,L,R,S,T,N,K)` 的 `R,S,T,N,K`；`T=t=out.numel()`（bf16 元素数）、`N=n=lse.numel()`（fp32 元素数）；`_pack` 写 `addr` 的 bf16 区 `i<T` 与 `addr+T*2` 的 fp32 区 `i<N`；`stride` 按 `t*2 + n*4` 对齐到 256 字节，因此 lse 区不会越过下一槽。`_merge` 读 `addr + T*2 + b*H + R*(H//4) + h`（fp32 索引）与 `base + (b*H + R*(H//4) + h)*D + d`（bf16 索引）——`R` 在 `_merge` 里是 `R: tl.constexpr` 参数（rank），但在 `tl.static_range(4)` 循环中变量名 `i` 与常量 `R` 同时存在：`:46,51` 的 `base=tl.load(P+i)` 用循环变量 `i` 访问 table[i]（第 i 个 rank 的基址），偏移里用 `R*(H//4)` 是**本 rank 的 rank 值**（不是循环变量 `i`）！这意味着 `_merge` 读的是每个 rank 的第 `R` 个头（本 rank 对应的头），而非第 `i` 个头——若每个 rank 只负责自己的头段（`R*(H//4)`），则每个 rank 的 program 只合并同一个全局头 `R*(H//4)+h` 并在本地输出第 `h` 位。**这是与上条“每 rank 16 头”理解不同的第二种读法**，源码未注释清楚，必须上机或用小例子验证 `_merge` 的索引语义后才能引用其输出布局。本卡只按字面记录表达式，不给出结论。
7. **`dcp_peer_merge_maca.py` 的路径与启用条件**：实际路径为 `python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py`（不是 `ops/sglang/attention/` 下的路径；实际为 `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py`）；集成在 `sglang/python/sglang/srt/layers/dcp/comm.py:85-111` 的 `cp_lse_ag_out_rs_mha_fused` 中，仅 `allow_peer_merge and envs.MX_DSV4_DCP_PEER_MERGE.get()` 时尝试，默认关闭。原生库编译使用 `mxcc -x maca --offload-arch=xcore1610`（`:123`），且 `MacaRT` 把 `cuda*` 符号映射到 `mc*`（`:23-28`）；这两点说明该路径依赖 `/opt/maca` 的运行时与编译器布局，非通用 CUDA 兼容层可直接复现。
8. **`dcp_peer_merge_maca.py` 的超时语义**：`peer_ready` 自旋 `10,000,000` 次后写 `error[0] = epoch`；`try_peer_merge` 只在 `not capturing and workspace.error.item()` 时抛 `RuntimeError('DCP peer synchronization timed out')`（`:168`）。因此在 CUDA graph capture 内发生的超时不会抛异常，只会推进 epoch 并继续；下一次非 capture 调用才会看到非零 error。`error` 只写不回零，一次超时后该 workspace 永久 `error != 0`（直到重建 workspace），这点需上层知晓。

## 源码证据（固定 HEAD）

| 仓库 | 快照 | 40-char HEAD | 关键路径与行段 |
|---|---|---|---|
| `mcoplib` | `maca-deepdive-mcoplib-39511c53` | `39511c53f37e309128284b5fd0097cbe3ee721de` | `mcoplib/mcoplib/triton_dsv4.py:5-218`；`mcoplib/mcoplib/triton_dsv4_dequantize_k_cache_paged.py:9-32,35-108,111-213,216-302`；`mcoplib/mcoplib/triton_indexer_k_norm_rope_quant_store_kernel.py:1-23,32-108,111-219,222-420`；`mcoplib/mcoplib/triton_rope_quant_insert_kernel.py:5-10,13-131,134-210,213-347`；`mcoplib/mcoplib/triton_pack_dcp_topk_candidates.py:1-37,46-144,147-171,174-230`；`mcoplib/mcoplib/triton_sglang_score_kernel.py:1-46,68-138,140-195,197-259` |
| `sglang` | `maca-deepdive-sglang-1c1ca8ba` | `1c1ca8ba367ba7ff3032870c30fd197926164d1f` | `sglang/python/sglang/kernels/ops/attention/dcp_peer_merge_maca.py:1-169`；`sglang/python/sglang/kernels/jit/csrc/deepseek_v4/dcp_peer_sync_maca.cu:1-24`；`sglang/python/sglang/srt/layers/dcp/comm.py:85-111` |

## 未决问题与验证边界

- **未上机验证**：本卡所有 kernel 均未在 C500/C550/C600-U 上运行；`mcoplib/mcoplib/triton_dsv4.py:173` 的 `NameError` 是静态阅读结论，若上游有符号注入/别名需核对调用方。`triton_dsv4_dequantize_k_cache_paged.py` 的 1536 阈值与 `_nt_bucket` 的 autotune 桶从注释的“1024 实测 +10-16%、2048 打平”推断，未独立复测。
- **DSV4 Q / Indexer K / rope_quant_insert 的数值对拍**：dsv4 Q 的 `round-half-away-from-zero` 与 bf16 roundtrip、indexer K 的 magic RNE、rope_quant_insert 的 `libdevice.round` 三者舍入规则不同；未做同输入对拍以确认是否都在容差内。MXFP4 软件打包与汇编路径的 bit-identical 只在 `[-6,6]` 声明，未做全值域核对。
- **DCP peer merge**：`_merge` 中 `R`（本 rank）与循环变量 `i`（peer 索引）在偏移表达式中的组合（`base` 用 `table[i]`、偏移用 `R*(H//4)`）导致“每 rank 合并哪个头段”有两种读法（见纠偏 5/6），本卡未定论；`(b,16,512)` 输出与 64 头 `out` 的完整映射、`--offload-arch=xcore1610` 与 C600 设备支持、四 rank IPC 打开/关闭与 graph capture 行为均未实测。`MacaRT` 的 `cuda*→mc*` 符号映射在 `/opt/maca/lib/libmcruntime.so` 的实际导出名需上机验证（尤其 `mcIpcGetMemHandle`/`mcIpcOpenMemHandle`/`mcIpcCloseMemHandle` 的参数类型）。
- **`triton_sglang_score_kernel.py`**：`_score_kernel`/`_combine_kernel` 的数值与 `_use_fast`（major>=10 且 H=7168）在 MACA 上的行为未测；文件不含 `AttnResidual` 类与 fast/另一后端实现，无法从本仓固定快照确认完整调用链。
- **关联卡**：[maca-attention-mla-pipelines-and-scheduling](maca-attention-mla-pipelines-and-scheduling.md)、[mcflashmla-sparse-dcp-and-metadata-scheduling](mcflashmla-sparse-dcp-and-metadata-scheduling.md)、[mcflashinfer-planner-cascade-and-mla-cooperative](mcflashinfer-planner-cascade-and-mla-cooperative.md)、[mcoplib-triton-and-tilelang-dsl-on-maca](mcoplib-triton-and-tilelang-dsl-on-maca.md)、[cross-chip-arch-constraints-and-macro-dispatch](../../../metax/hardware/guides/cross-chip-arch-constraints-and-macro-dispatch.md)。
